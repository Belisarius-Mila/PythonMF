import { sha256 } from "./sha256.js";

export const MiB = 1024 ** 2,
  CHUNK = 8 * MiB;
const PART = 64 * MiB;
const encoder = new TextEncoder();
const decode = new TextDecoder("utf-8", { fatal: true });
const idPattern = /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/;
const hex = (data) => Array.from(data, (b) => b.toString(16).padStart(2, "0")).join("");
export const hash = (data) => hex(sha256(typeof data === "string" ? encoder.encode(data) : data));
export const uuid = () => crypto.randomUUID();
export const size = (items) => items.reduce((sum, item) => sum + item.bytes, 0);
export const stamp = (date = new Date()) => ({
  at: date.getTime(),
  offset: -date.getTimezoneOffset(),
  zone: Intl.DateTimeFormat().resolvedOptions().timeZone || null,
});
export const wall = (t) => new Date(t.at + t.offset * 60000).toISOString().slice(0, 19);
export const today = () => wall(stamp()).slice(0, 10);
export const itemTypes = {
  photo: /^image\/(jpeg|png|heic|heif|webp)$/,
  video: /^video\/(mp4|quicktime|webm|x-m4v)$/,
  audio: /^audio\/(mp4|webm|ogg|aac|x-m4a)$/,
  text: /^text\/plain$/,
};

export function check(ok, message = "Obsah dne nesouhlasí. Zkontroluj všechny části.") {
  if (!ok) throw new Error(message);
}

export async function digest(file, signal) {
  const sha = sha256.create();
  for (let i = 0; i < file.size; i += CHUNK) {
    signal?.throwIfAborted();
    sha.update(new Uint8Array(await file.slice(i, i + CHUNK).arrayBuffer()));
  }
  return hex(sha.digest());
}

function fields(data, keys) {
  check(
    data && typeof data === "object" && Object.keys(data).sort().join() === keys.split(" ").sort().join(),
  );
}
export function validate(day) {
  fields(day, "version trip day items");
  fields(day.trip, "id name");
  fields(day.day, "id date");
  const { trip, items } = day;
  const validId = (id) => typeof id === "string" && idPattern.test(id);
  check(day.version === 1 && validId(trip.id) && validId(day.day.id) && trip.id !== day.day.id);
  check(typeof trip.name === "string" && trip.name.trim() && trip.name.length <= 100);
  check(
    /^\d{4}-\d\d-\d\d$/.test(day.day.date) &&
      new Date(day.day.date).toISOString().slice(0, 10) === day.day.date,
  );
  check(Array.isArray(items) && items.length > 0 && items.length <= 4096);
  const roots = new Set(),
    ids = new Set([trip.id, day.day.id]);
  let order = 0;
  for (const x of items) {
    fields(x, "id order parent kind at offset zone location origin mime bytes sha256 duration partial text");
    check(validId(x.id) && !ids.has(x.id) && Number.isSafeInteger(x.order) && x.order > order);
    ids.add(x.id);
    order = x.order;
    check(Number.isSafeInteger(x.at) && x.at > 0 && Number.isInteger(x.offset) && Math.abs(x.offset) <= 840);
    check(x.zone === null || (typeof x.zone === "string" && x.zone.trim() && x.zone.length <= 100));
    check(
      typeof x.kind === "string" &&
        typeof x.mime === "string" &&
        Object.hasOwn(itemTypes, x.kind) &&
        itemTypes[x.kind].test(x.mime),
    );
    check(x.parent === null || (roots.has(x.parent) && ["audio", "text"].includes(x.kind)));
    if (!x.parent) roots.add(x.id);
    check(["camera", "photo_picker", "recording", "typed"].includes(x.origin));
    check(x.origin === "photo_picker" || x.parent || wall(x).slice(0, 10) === day.day.date);
    check(typeof x.partial === "boolean" && (!x.partial || x.kind === "audio"));
    check(
      (x.kind === "text") === (x.origin === "typed") && (x.kind === "audio") === (x.origin === "recording"),
    );
    check(
      Number.isSafeInteger(x.bytes) &&
        x.bytes > 0 &&
        x.bytes <= 256 * 1024 * MiB &&
        /^[a-f0-9]{64}$/.test(x.sha256),
    );
    check(
      x.duration === null ||
        (["audio", "video"].includes(x.kind) && Number.isSafeInteger(x.duration) && x.duration > 0),
    );
    if (x.kind === "text") {
      check(typeof x.text === "string" && x.text.trim() && x.text.length <= 20000);
      check(x.bytes === encoder.encode(x.text).length && hash(x.text) === x.sha256);
    } else check(x.text === null);
    if (x.location !== null) {
      const p = x.location;
      fields(p, "latitude longitude measured_at_utc_ms horizontal_accuracy_m");
      check(
        x.origin !== "photo_picker" &&
          Object.values(p).every(Number.isFinite) &&
          Math.abs(p.latitude) <= 90 &&
          Math.abs(p.longitude) <= 180 &&
          p.horizontal_accuracy_m >= 0 &&
          Number.isSafeInteger(p.measured_at_utc_ms) &&
          x.at - p.measured_at_utc_ms >= 0 &&
          x.at - p.measured_at_utc_ms <= 120000,
      );
    }
  }
  check(encoder.encode(JSON.stringify(day)).length <= 4 * MiB, "Seznam dne je příliš dlouhý.");
  return day;
}

// Each part repeats the complete manifest. Offsets refer to concatenated media in item order.
const media = (day) => day.items.filter((x) => x.kind !== "text");
export const parts = (day) => Math.max(1, Math.ceil(size(media(day)) / PART));

export async function pack(day, index, read) {
  validate(day);
  check(Number.isInteger(index) && index >= 0 && index < parts(day));
  const manifest = JSON.stringify(day);
  const start = index * PART;
  const data = [];
  let pos = 0;
  for (const x of media(day)) {
    if (pos + x.bytes > start && pos < start + PART) {
      data.push(await read(x, Math.max(0, start - pos), Math.min(x.bytes, start + PART - pos)));
    }
    pos += x.bytes;
  }
  const header = encoder.encode(
    JSON.stringify({ format: "camino-day-1", index, manifest: day, sha256: hash(manifest) }),
  );
  const length = new DataView(new ArrayBuffer(4));
  length.setUint32(0, header.length);
  const file = new File(
    [length, header, ...data],
    "Camino-" +
      day.day.date +
      "-" +
      hash(manifest).slice(0, 8) +
      "-" +
      (index + 1) +
      "-z-" +
      parts(day) +
      ".camino",
    { type: "application/octet-stream" },
  );
  check(file.size === header.length + 4 + Math.min(PART, pos - start));
  return file;
}

export async function unpack(files) {
  const blocks = new Map();
  let day, fingerprint;
  for (const f of files) {
    const n = new DataView(await f.slice(0, 4).arrayBuffer()).getUint32(0);
    check(n > 0 && n < 5 * MiB && n <= f.size - 4);
    const h = JSON.parse(decode.decode(await f.slice(4, 4 + n).arrayBuffer()));
    check(h.format === "camino-day-1" && h.sha256 === hash(JSON.stringify(h.manifest)));
    if (!day) {
      day = validate(h.manifest);
      fingerprint = h.sha256;
    }
    check(
      fingerprint === h.sha256 &&
        Number.isInteger(h.index) &&
        h.index >= 0 &&
        h.index < parts(day) &&
        !blocks.has(h.index),
    );
    const payload = f.slice(4 + n);
    check(payload.size === Math.min(PART, size(media(day)) - h.index * PART));
    blocks.set(h.index, payload);
  }
  check(day && blocks.size === parts(day), "Vyber všechny části jednoho exportu najednou.");
  const sources = new Map();
  let offset = 0;
  for (const x of media(day)) {
    const slices = [];
    let left = x.bytes;
    while (left) {
      const i = offset % PART,
        take = Math.min(left, PART - i);
      slices.push(blocks.get(Math.floor(offset / PART)).slice(i, i + take));
      offset += take;
      left -= take;
    }
    const file = new Blob(slices, { type: x.mime });
    check(
      file.size === x.bytes && (await digest(file)) === x.sha256,
      "Poškozené médium v exportu. Obnova zastavena.",
    );
    sources.set(x.id, file);
  }
  return { day, sources };
}
