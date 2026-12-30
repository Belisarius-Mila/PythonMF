import { CHUNK, MiB, check, digest, hash, uuid, validate, unpack } from "./day.js";

const spaceError = "Málo místa. Nejdřív exportuj uložené dny a uvolni místo mimo Camino.";
export async function capacity(bytes = 0) {
  const info = await navigator.storage?.estimate?.().catch(() => null);
  const free = info?.quota - info?.usage;
  if (bytes && Number.isFinite(free)) check(free >= bytes + 512 * MiB, spaceError);
  return Number.isFinite(free) ? free : null;
}

function request(r) {
  return new Promise((resolve, reject) => {
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(r.error);
  });
}
function commit(tx) {
  return new Promise((resolve, reject) => {
    tx.oncomplete = resolve;
    tx.onabort = () => reject(tx.error || new Error("Zápis se nedokončil."));
  });
}

export class Journal {
  async open() {
    const opening = indexedDB.open("camino-recorder-v1", 1);
    opening.onupgradeneeded = () => {
      for (const name of ["book", "blocks"]) opening.result.createObjectStore(name);
    };
    this.db = await request(opening);
    this.root = await navigator.storage?.getDirectory?.().catch(() => null);
    this.opfs = !!(this.root && globalThis.FileSystemFileHandle?.prototype.createWritable);
    this.serial = Promise.resolve();
    this.book = (await this.get("root")) || {
      device: uuid(),
      trips: [{ id: uuid(), name: "Zkušební cesta" }],
      days: [],
      files: {},
      pending: {},
      receipts: {},
      job: null,
    };
    await this.change(() => {});
    return this;
  }

  get(key, name = "book") {
    return request(this.db.transaction(name).objectStore(name).get(key));
  }

  // Serialise foreground capture, audio checkpoints and acknowledgements. Publish only after commit.
  change(edit, block = null) {
    const pending = this.serial.then(async () => {
      const next = structuredClone(this.book);
      edit(next);
      const tx = this.db.transaction(block ? ["book", "blocks"] : ["book"], "readwrite", {
        durability: "strict",
      });
      tx.objectStore("book").put(next, "root");
      if (block) tx.objectStore("blocks").add(block.bytes, block.key);
      await commit(tx);
      this.book = next;
    });
    this.serial = pending.catch(() => {});
    return pending;
  }

  snapshot(trip, date) {
    return (
      this.book.days.find((d) => d.trip.id === trip.id && d.day.date === date) || {
        version: 1,
        trip,
        day: { id: uuid(), date },
        items: [],
      }
    );
  }

  async read(x, start = 0, end = x.bytes, ref = this.book.files[x.id]) {
    check(ref && start >= 0 && end <= x.bytes, "Médium v telefonu chybí.");
    if (ref.opfs) {
      const f = await (await this.root.getFileHandle(ref.key)).getFile();
      check(f.size === x.bytes);
      return f.slice(start, end, x.mime);
    }
    const chunks = [];
    let offset = 0;
    for (let i = 0; i < ref.lengths.length && offset < end; ++i) {
      const n = ref.lengths[i];
      if (offset + n > start) {
        const bytes = await this.get([ref.key, i], "blocks");
        check(bytes?.byteLength === n);
        chunks.push(bytes.slice(Math.max(start - offset, 0), Math.min(end - offset, n)));
      }
      offset += n;
    }
    const blob = new Blob(chunks, { type: x.mime });
    check(blob.size === end - start);
    return blob;
  }

  async verify(x, ref = this.book.files[x.id], signal) {
    if (x.kind === "text") return check(hash(x.text) === x.sha256);
    check(ref, "Chybí místní soubor.");
    if (ref?.opfs) {
      check((await digest(await this.read(x, 0, x.bytes, ref), signal)) === x.sha256);
    } else {
      const { sha256 } = await import("./sha256.js");
      const sha = sha256.create();
      let n = 0;
      for (let i = 0; i < ref.lengths.length; i++) {
        signal?.throwIfAborted();
        const part = await this.get([ref.key, i], "blocks");
        check(part?.byteLength === ref.lengths[i]);
        sha.update(new Uint8Array(part));
        n += part.byteLength;
      }
      check(
        n === x.bytes &&
          Array.from(sha.digest(), (b) => b.toString(16).padStart(2, "0")).join("") === x.sha256,
      );
    }
  }

  async audit(day, signal) {
    validate(day);
    for (const x of day.items) await this.verify(x, undefined, signal);
  }

  async write(x, file, ref) {
    check(file.size === x.bytes);
    const target = ref.opfs
      ? await (await this.root.getFileHandle(ref.key, { create: true })).createWritable()
      : null;
    try {
      for (let i = 0; i < x.bytes; i += CHUNK) {
        const bytes = await file.slice(i, i + CHUNK).arrayBuffer();
        if (target) await target.write(bytes);
        else {
          const tx = this.db.transaction("blocks", "readwrite", { durability: "strict" });
          tx.objectStore("blocks").add(bytes, [ref.key, i / CHUNK]);
          await commit(tx);
        }
      }
      if (target) await target.close();
    } catch (e) {
      if (target) await target.abort().catch(() => {});
      throw e;
    }
    await this.verify(x, ref);
  }

  async publish(day, sources) {
    validate(day);
    const old = this.book.days.find((d) => d.day.id === day.day.id);
    const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
    const existing = this.book.trips.find((t) => t.id === day.trip.id);
    check(!existing || same(existing, day.trip));
    const known = new Set();
    for (const d of this.book.days) {
      if (d === old) continue;
      check(
        d.trip.id !== day.trip.id || d.day.date !== day.day.date,
        "Tento den má jinou identitu. Obnov ho do prázdného úložiště.",
      );
      for (const x of d.items) known.add(x.id);
    }
    check(!day.items.some((x) => known.has(x.id)));
    if (old) {
      check(same(old.trip, day.trip) && same(old.day, day.day));
      check(
        old.items.slice(0, day.items.length).every((x, i) => same(x, day.items[i])),
        "Odlišné verze dne. Nic jsem nepřepsal.",
      );
      if (old.items.length >= day.items.length) {
        await this.audit(day);
        return 0;
      }
    }
    const fresh = day.items.slice(old?.items.length || 0);
    const refs = {};
    let needed = 0;
    for (const x of fresh) {
      if (x.kind === "text") continue;
      const source = sources.get(x.id);
      if (source instanceof Blob) {
        needed += x.bytes;
        const lengths = Array.from({ length: Math.ceil(x.bytes / CHUNK) }, (_, i) =>
          Math.min(CHUNK, x.bytes - i * CHUNK),
        );
        refs[x.id] = { key: uuid(), opfs: this.opfs, lengths };
      } else {
        check(source && source.key === this.book.audio?.ref.key);
        refs[x.id] = source;
      }
    }
    await capacity(needed);
    const key = uuid();
    await this.change((b) => {
      b.pending[key] = { day, refs };
    });
    for (const x of fresh) {
      const source = sources.get(x.id);
      if (x.kind !== "text" && source instanceof Blob) await this.write(x, source, refs[x.id]);
      else await this.verify(x, refs[x.id]);
    }
    await this.finish(key);
    return fresh.length;
  }

  async finish(key) {
    const expected = this.book.pending[key];
    await this.change((b) => {
      const { day, refs } = b.pending[key];
      const index = b.days.findIndex((d) => d.day.id === day.day.id);
      if (index >= 0) {
        const prev = b.days[index];
        check(prev.items.every((x, i) => JSON.stringify(x) === JSON.stringify(day.items[i])));
        b.days[index] = day;
      } else b.days.push(day);
      if (!b.trips.some((t) => t.id === day.trip.id)) b.trips.push(day.trip);
      Object.assign(b.files, refs);
      if (b.audio && day.items.some((x) => x.id === b.audio.item.id)) b.audio = null;
      if (b.draft && day.items.some((x) => x.id === b.draft.id && x.text === b.draft.content)) b.draft = null;
      delete b.pending[key];
    });
    const saved = await this.get("root");
    check(saved.days.some((d) => JSON.stringify(d) === JSON.stringify(expected.day)));
    for (const [id, ref] of Object.entries(expected.refs)) check(saved.files[id]?.key === ref.key);
  }

  async recover() {
    let incomplete = 0;
    for (const [key, { day, refs }] of Object.entries(this.book.pending)) {
      try {
        validate(day);
        for (const x of day.items) await this.verify(x, refs[x.id] || this.book.files[x.id]);
        await this.finish(key);
      } catch {
        incomplete++;
      }
    }
    return incomplete;
  }

  async restore(files) {
    const { day, sources } = await unpack(files);
    if (this.book.days.some((d) => d.day.id === day.day.id)) {
      await this.audit(this.book.days.find((d) => d.day.id === day.day.id));
    }
    const count = await this.publish(day, sources);
    return { day, count };
  }

  async checkpoint(blob) {
    const bytes = await blob.arrayBuffer();
    const ref = this.book.audio.ref;
    await this.change(
      (b) => {
        b.audio.ref.lengths.push(bytes.byteLength);
        b.audio.hashes.push(hash(new Uint8Array(bytes)));
      },
      { key: [ref.key, ref.lengths.length], bytes },
    );
  }

  async audioFile() {
    const { ref, item, hashes } = this.book.audio;
    const blocks = [];
    for (let i = 0; i < ref.lengths.length; i++) {
      const bytes = await this.get([ref.key, i], "blocks");
      check(bytes && hash(new Uint8Array(bytes)) === hashes[i]);
      blocks.push(bytes);
    }
    return new Blob(blocks, { type: item.mime });
  }
}
