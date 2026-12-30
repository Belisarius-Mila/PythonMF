import { CHUNK, check, hash, uuid, size } from "./day.js";

const messages = {
  writer_mismatch: "Archiv patří jinému zapisovateli. Vazbu jsem nezměnil.",
  unauthorized: "Zkontroluj kód vlastníka zkušebního Macu.",
  different_archive: "Změnil se archiv nebo jeho verze. Přenos zastaven.",
  incomplete: "Mac zatím nemá všechny ověřené části.",
  conflict: "Uložená verze se liší. Je třeba zkontrolovat dávku na Macu.",
  invalid: "Mac odmítl obsah dne. Záznamy zůstávají v telefonu.",
  damaged: "Nesouhlasí uložené médium nebo jeho otisk. Den není ověřený.",
};
export const matches = (receipt, day) => receipt && receipt.day === hash(JSON.stringify(day));

export async function transmit(store, day, token, closing, signal, report) {
  check(!document.hidden && token, "Nech záznamník otevřený a zadej kód vlastníka.");
  const network = async (path, method = "GET", body, headers = {}, mayMiss = false) => {
    check(!document.hidden && !signal.aborted, "Přenos pozastaven.");
    const r = await fetch("./api/" + path, {
      signal,
      method,
      body,
      credentials: "omit",
      cache: "no-store",
      redirect: "error",
      referrerPolicy: "no-referrer",
      headers: { Authorization: "Bearer " + token, ...headers },
    });
    const data = await r.json();
    if (mayMiss && r.status === 404 && data.error === "absent") return null;
    check(r.ok, messages[data.error] || "Mac nepotvrdil příjem. Zkus pokračovat později.");
    return data;
  };
  if (!store.book.job && !closing) {
    await store.change((b) => {
      b.job = { id: uuid(), day };
    });
  }
  const receipt = store.book.receipts[day.day.id];
  const sameDay = (draft) => draft?.trip.id === day.trip.id && draft.day.date === day.day.date;
  if (closing)
    check(
      !store.book.job &&
        matches(receipt, day) &&
        !sameDay(store.book.audio) &&
        !sameDay(store.book.draft) &&
        !Object.values(store.book.pending).some((entry) => sameDay(entry.day)) &&
        !day.items.some((x) => x.partial),
      "Nejdřív dokonči všechny záznamy a přenos dne.",
    );
  const { id } = closing ? receipt : store.book.job;
  const path = "batch/" + id;
  report("Čeká · Kontroluji místní soubory");
  await store.audit(day, signal);
  const identity = await network("identity");
  const { server, epoch } = identity;
  check(server && epoch && identity.protocol === "camino-lab-1");
  if (store.book.server)
    check(server === store.book.server && epoch === store.book.epoch, messages.different_archive);
  else
    await store.change((b) => {
      b.server = server;
      b.epoch = epoch;
    });
  const body = JSON.stringify({ device: store.book.device, server, epoch, manifest: day });
  const fingerprint = hash(body);
  const bound = (data) => {
    check(
      data.id === id && data.fingerprint === fingerprint && data.server === server && data.epoch === epoch,
      messages.conflict,
    );
    return data;
  };
  // Always reconcile by stable ID first, including after a lost final response.
  let current = await network(path, "GET", undefined, {}, true);
  if (!current && !closing)
    current = await network(path, "PUT", body, { "Content-Type": "application/json" });
  check(current, messages.different_archive);
  bound(current);
  const headers = { "X-Camino-Manifest": fingerprint };
  if (current.state !== "verified") {
    check(!closing && current.state === "waiting" && current.chunk === CHUNK);
    let remaining = 0;
    const items = day.items.filter((x) => x.kind !== "text");
    const length = (item, i) => Math.min(CHUNK, item.bytes - CHUNK * i);
    for (const x of items) {
      const missing = current.missing[x.id];
      check(Array.isArray(missing));
      for (const i of missing) {
        check(Number.isInteger(i) && i >= 0 && i * CHUNK < x.bytes);
        remaining += length(x, i);
      }
    }
    const total = size(day.items);
    for (const x of items) {
      for (const i of current.missing[x.id]) {
        report("Odesílám", 1 - remaining / total);
        const part = await store.read(x, i * CHUNK, i * CHUNK + length(x, i));
        const sha = hash(new Uint8Array(await part.arrayBuffer()));
        const ack = await network(path + "/" + x.id + "/" + i, "PUT", part, {
          ...headers,
          "X-Chunk-SHA256": sha,
        });
        check(ack.sha256 === sha && ack.index === i && ack.asset === x.id);
        remaining -= part.size;
      }
    }
    report("Ověřuji na Macu", 1);
    current = bound(await network(path + "/verify", "POST", undefined, headers));
  }
  check(
    current.state === "verified" && current.count === day.items.length && current.bytes === size(day.items),
    messages.incomplete,
  );
  if (closing && !current.closed) {
    report("Uzavírám den pro film");
    current = bound(await network(path + "/close", "POST", undefined, headers));
  }
  if (closing) check(current.closed?.state === "closed" && current.closed.day_id === day.day.id);
  await store.change((b) => {
    b.receipts[day.day.id] = {
      id,
      day: hash(JSON.stringify(day)),
      fingerprint,
      count: day.items.length,
      bytes: current.bytes,
      closed: current.closed,
    };
    if (!closing) b.job = null;
  });
}
