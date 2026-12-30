import { Journal, capacity } from "./store.js";
import { uuid, stamp, wall, today, size, MiB, digest, check, pack, parts, itemTypes } from "./day.js";
import { matches, transmit } from "./transfer.js";

const $ = (id) => document.getElementById(id);
const store = new Journal();
const urls = [];
let recorder,
  sending,
  selected,
  editing,
  offer,
  operating = false,
  fix,
  gpsEnabled = false;
const bytes = (n) => (n >= MiB ? (n / MiB).toFixed(1) + " MiB" : n.toLocaleString("cs-CZ") + " B");
const notice = (text) => {
  $("notice").textContent = text;
};
const current = () => store.snapshot(selected, $("date").value || today());
const kinds = { audio: "Hlas", text: "Poznámka", photo: "Foto", video: "Video" };
const ext = { jpeg: "jpg", quicktime: "mov", "x-m4v": "m4v" };
const title = (x) =>
  kinds[x.kind] + " · " + (x.origin === "photo_picker" ? "z Fotek" : wall(x).slice(11, 16));
const countLabel = (n) => n + (n === 1 ? " položka" : n >= 2 && n <= 4 ? " položky" : " položek");
const caption = (d) =>
  d.trip.name + " · " + d.day.date + " · " + countLabel(d.items.length) + " · " + bytes(size(d.items));
function element(tag, parent, text = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  parent.append(el);
  return el;
}
function button(parent, text, fn) {
  const el = element("button", parent, text);
  el.onclick = fn;
  return el;
}
function objectURL(blob) {
  const url = URL.createObjectURL(blob);
  urls.push(url);
  return url;
}
function error(e) {
  notice(
    e.name === "QuotaExceededError"
      ? "Došlo místo. Exportuj uložené dny. Nový zápis není potvrzen."
      : e.name === "NotAllowedError"
        ? "Přístup nebyl povolen. Zkontroluj oprávnění záznamníku."
        : e instanceof TypeError
          ? "Akci se nepodařilo dokončit. Zkontroluj spojení nebo soubor."
          : e.message,
  );
}
async function run(fn) {
  if (operating) return;
  operating = true;
  $("actions").disabled = true;
  for (const id of ["options", "newTrip", "today", "date", "trip", "export", "send", "film"])
    $(id).disabled = true;
  notice("");
  try {
    await fn();
  } catch (e) {
    error(e);
  } finally {
    operating = false;
    await render();
  }
}

let paint = 0;
async function render() {
  const revision = ++paint;
  for (const id of ["actions", "options", "newTrip", "today", "date", "trip", "send", "film", "export"])
    $(id).disabled = true;
  const b = store.book,
    d = current(),
    receipt = b.receipts[d.day.id];
  const pending = b.days.flatMap((day) => day.items.slice(b.receipts[day.day.id]?.count || 0));
  $("trip").replaceChildren(...b.trips.map((t) => new Option(t.name, t.id, false, t.id === selected.id)));
  $("queue").textContent = "Neodesláno celkem · " + countLabel(pending.length) + " · " + bytes(size(pending));
  $("total").textContent = countLabel(d.items.length) + " · " + bytes(size(d.items));
  $("send").textContent = b.job ? "Pokračovat" : "Odeslat na Mac";
  $("film").hidden =
    !matches(receipt, d) || !!receipt?.closed || !d.items.some((x) => ["photo", "video"].includes(x.kind));
  const partial = d.items.some((x) => x.partial);
  const missingDuration = d.items.some((x) => x.kind === "video" && !x.duration);
  $("receipt").textContent = b.job
    ? "Čeká · " + caption(b.job.day) + ". Nové záznamy počkají na další dávku."
    : matches(receipt, d)
      ? "Ověřeno na Macu · samostatná záloha nepotvrzena." +
        (receipt.closed
          ? " Den uzavřen pro film."
          : partial
            ? " Den nelze uzavřít pro film kvůli neúplné nahrávce."
            : missingDuration
              ? " Pro film chybí ověřená délka videa."
              : "")
      : receipt
        ? "Doplněno po odeslání. Nové záznamy jsou zatím v telefonu."
        : d.items.length
          ? "V telefonu · před cestou domů si ulož kopii dne."
          : "";
  $("days").replaceChildren();
  for (const day of b.days
    .filter((x) => x.trip.id === selected.id)
    .sort((a, b) => b.day.date.localeCompare(a.day.date))) {
    const n = day.items.length - (b.receipts[day.day.id]?.count || 0);
    const el = button(
      $("days"),
      day.day.date.slice(5).split("-").reverse().join(". ") + (n ? " · " + n : " ✓"),
      () =>
        run(() => {
          $("date").value = day.day.date;
        }),
    );
    el.setAttribute("aria-current", String(day.day.id === d.day.id));
  }
  urls.splice(0).forEach((url) => URL.revokeObjectURL(url));
  const line = document.createDocumentFragment();
  if (b.draft) button(line, "Dopsat uložený koncept", () => compose(b.draft.parent, b.draft));
  if (b.audio) button(line, "Obnovit přerušenou nahrávku", () => run(() => saveAudio(true)));
  if (!d.items.length) element("p", line, "Zatím prázdný den. Začni fotkou nebo komentářem.");
  const roots = d.items.filter((i) => !i.parent).reverse();
  for (const x of roots) {
    const row = element("article", line);
    await show(row, x, x === roots[0]);
    for (const child of d.items.filter((c) => c.parent === x.id)) {
      const box = element("div", row);
      box.className = "comment";
      await show(box, child, x === roots[0]);
    }
    const bar = element("div", row);
    bar.className = "row";
    button(bar, "＋ Namluvit", () => record(x.id));
    button(bar, "＋ Napsat", () => compose(x.id));
  }
  const free = await capacity();
  if (revision !== paint) return;
  $("timeline").replaceChildren(line);
  for (const id of ["actions", "options", "newTrip", "today", "date", "trip"]) $(id).disabled = operating;
  $("export").disabled = !d.items.length || operating;
  $("send").disabled = operating || !!sending || (!b.job && (!d.items.length || matches(receipt, d)));
  $("film").disabled = operating || !!sending || !!b.job || partial || missingDuration;
  $("space").textContent =
    free === null
      ? "Volné místo nelze zjistit"
      : (free < 2048 * MiB ? "Málo místa · exportuj den · " : "Volná kvóta ≈ ") +
        (free / 1024 / MiB).toFixed(1) +
        " GiB";
}

async function show(row, x, eager) {
  element("strong", row, title(x));
  element("small", row, " · " + bytes(x.bytes) + (x.location ? " · poloha" : ""));
  if (x.partial) element("p", row, "Obnovená část · konec může chybět");
  if (x.text) return element("p", row, x.text);
  const load = async () => {
    try {
      const file = await store.read(x);
      const el = element(x.kind === "photo" ? "img" : x.kind, row);
      el.alt = title(x);
      el.controls = el.playsInline = true;
      el.preload = "metadata";
      el.onerror = () => element("p", row, "Tento náhled nelze přehrát. Originál lze exportovat.");
      el.src = objectURL(file);
    } catch {
      element("p", row, "Soubor se nepodařilo načíst. Ověř kopii dne.");
    }
  };
  if (eager && (store.book.files[x.id]?.opfs || x.bytes <= 64 * MiB)) await load();
  else
    button(row, "Zobrazit", (e) => {
      e.currentTarget.hidden = true;
      load();
    });
}

function locate() {
  if (!gpsEnabled || !navigator.geolocation) return;
  navigator.geolocation.getCurrentPosition(
    (p) => {
      if (gpsEnabled)
        fix = {
          latitude: p.coords.latitude,
          longitude: p.coords.longitude,
          horizontal_accuracy_m: p.coords.accuracy,
          measured_at_utc_ms: Math.floor(p.timestamp),
        };
    },
    () => notice("Poloha není dostupná. Záznam pokračuje bez ní."),
    { maximumAge: 120000, timeout: 6000 },
  );
}
function item(kind, parent, origin, time = stamp()) {
  const age = time.at - fix?.measured_at_utc_ms;
  return {
    id: uuid(),
    kind,
    parent,
    origin,
    ...time,
    location: gpsEnabled && origin !== "photo_picker" && age >= 0 && age <= 120000 ? fix : null,
    duration: null,
    partial: false,
    text: null,
  };
}
async function duration(file) {
  const el = document.createElement(file.type.startsWith("video") ? "video" : "audio");
  const url = URL.createObjectURL(file);
  try {
    return await new Promise((resolve) => {
      const timeout = setTimeout(() => resolve(null), 6000);
      el.preload = "metadata";
      el.onloadedmetadata = el.onerror = () => {
        clearTimeout(timeout);
        resolve(
          Number.isFinite(el.duration) && el.duration > 0
            ? Math.max(1, Math.round(el.duration * 1000))
            : null,
        );
      };
      el.src = url;
    });
  } finally {
    URL.revokeObjectURL(url);
  }
}
async function add(day, x, file, source = file) {
  await capacity(source instanceof Blob ? file.size : 0);
  const d = structuredClone(store.snapshot(day.trip, day.day.date));
  x = { ...x, order: (d.items.at(-1)?.order || 0) + 1, bytes: file.size, sha256: await digest(file) };
  if (["video", "audio"].includes(x.kind)) x.duration = await duration(file);
  d.items.push(x);
  await store.publish(d, new Map([[x.id, source]]));
  selected = d.trip;
  $("date").value = d.day.date;
  notice("Uloženo v telefonu · " + title(x) + (x.partial ? " · konec může chybět" : ""));
}
for (const [id, input] of [
  ["photo", "imageFile"],
  ["video", "videoFile"],
  ["picker", "gallery"],
]) {
  $(id).onclick = () => {
    if (id !== "picker") locate();
    $(input).click();
  };
  $(input).onchange = () =>
    run(async () => {
      const files = [...$(input).files],
        time = stamp();
      $(input).value = "";
      for (const [i, file] of files.entries()) {
        notice("Ukládám a kontroluji " + (i + 1) + " z " + files.length);
        const mime = file.type.split(";")[0].toLowerCase();
        const kind = mime.startsWith("video/") ? "video" : "photo";
        check(itemTypes[kind].test(mime), "Nepodporovaný formát. Originál ponech ve Fotkách.");
        const x = item(kind, null, id === "picker" ? "photo_picker" : "camera", time);
        x.mime = mime;
        await add(id === "picker" ? current() : store.snapshot(selected, wall(x).slice(0, 10)), x, file);
      }
    });
}

function compose(parent, draft) {
  if (store.book.draft && !draft) return notice("Nejdřív dopiš koncept na časové ose.");
  locate();
  const day = parent ? current() : store.snapshot(selected, today());
  editing = draft || { id: uuid(), trip: day.trip, day: day.day, parent, content: "", time: stamp() };
  $("writing").textContent = (editing.parent ? "K okamžiku" : "Poznámka") + " · " + editing.day.date;
  $("note").value = editing.content;
  $("compose").showModal();
  $("note").focus();
}
$("text").onclick = () => compose(null);
$("note").oninput = () => {
  const saved = { ...editing, content: $("note").value };
  store
    .change((b) => {
      b.draft = saved.content ? saved : null;
    })
    .catch(error);
};
$("save").onclick = () => {
  if (!$("note").value.trim()) return;
  const x = item("text", editing.parent, "typed", editing.time);
  x.id = editing.id;
  x.text = $("note").value;
  x.mime = "text/plain";
  $("compose").close();
  run(() => add(editing, x, new Blob([x.text], { type: x.mime })));
};
$("compose").onclose = async () => {
  await store.serial;
  if (!operating) await render();
};

async function saveAudio(partial) {
  const a = store.book.audio;
  const blob = await store.audioFile();
  if (!blob.size) {
    await store.change((b) => {
      b.audio = null;
    });
    throw new Error("Chybí celý první úsek. Mikrofon zůstal vypnutý.");
  }
  await add(a, { ...a.item, partial }, blob, a.ref);
}
function stop(partial = true) {
  if (!recorder) return;
  if (!partial) recorder.explicitStop = true;
  recorder.partial ||= partial;
  if (recorder.state !== "inactive") recorder.stop();
  recorder.stream.getTracks().forEach((t) => t.stop());
}
function record(parent) {
  if (store.book.audio) return notice("Nejdřív obnov předchozí nahrávku.");
  locate();
  run(async () => {
    check(window.MediaRecorder && navigator.mediaDevices, "Nahrávání zde není podporované.");
    await capacity(MiB);
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    try {
      check(!document.hidden, "Mikrofon je vypnutý. Zkus to znovu.");
      const type = ["audio/mp4", "audio/webm", "audio/ogg"].find((t) => MediaRecorder.isTypeSupported(t));
      check(type, "Chybí podporovaný zvukový formát.");
      const mic = new MediaRecorder(stream, { mimeType: type });
      const x = item("audio", parent, "recording");
      x.mime = type;
      const d = parent ? current() : store.snapshot(selected, wall(x).slice(0, 10));
      await store.change((b) => {
        b.audio = { trip: d.trip, day: d.day, item: x, ref: { key: uuid(), lengths: [] }, hashes: [] };
      });
      let writes = Promise.resolve(),
        failure;
      mic.ondataavailable = (e) => {
        if (e.data.size)
          writes = writes
            .then(() => {
              if (!failure) return store.checkpoint(e.data);
            })
            .catch((err) => {
              failure = err;
              stop();
            });
      };
      mic.onerror = () => stop();
      for (const track of stream.getTracks()) track.onmute = track.onended = () => stop();
      const done = new Promise((resolve) => {
        mic.onstop = resolve;
      });
      check(!document.hidden, "Nahrávání přerušeno.");
      recorder = mic;
      mic.start(2000);
      $("timer").textContent = "0 s";
      $("mic").showModal();
      const timer = setInterval(() => {
        $("timer").textContent = Math.floor((Date.now() - x.at) / 1000) + " s";
      }, 500);
      await done;
      clearInterval(timer);
      $("mic").close();
      await writes;
      await saveAudio(!mic.explicitStop || !!mic.partial || !!failure);
    } finally {
      recorder = null;
      stream.getTracks().forEach((t) => t.stop());
    }
  });
}
$("mic").oncancel = (e) => {
  e.preventDefault();
  stop();
};
$("stop").onclick = () => stop(false);
$("audio").onclick = () => record(null);
navigator.mediaDevices?.addEventListener("devicechange", () => stop());
function pause() {
  stop();
  sending?.abort();
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden) pause();
});
window.addEventListener("pagehide", pause);
$("pause").onclick = pause;

function download(parent, file) {
  const link = element("a", parent, "Uložit do Souborů · " + bytes(file.size));
  link.className = "link";
  link.href = objectURL(file);
  link.download = file.name;
  if (navigator.canShare?.({ files: [file] }))
    button(parent, "Sdílet", async () => {
      try {
        await navigator.share({ files: [file] });
        $("exportStatus").textContent = "Předáno ke sdílení. Ověř uložení v cíli.";
      } catch {
        $("exportStatus").textContent = "Sdílení nebylo potvrzeno.";
      }
    });
}
$("export").onclick = async () => {
  const d = current();
  $("parts").replaceChildren();
  $("share").replaceChildren();
  $("exportStatus").textContent = "Ověřuji obsah dne…";
  $("exporter").showModal();
  const prepare = (parent, label, fn) =>
    button(parent, label, async (e) => {
      const el = e.currentTarget;
      el.disabled = true;
      try {
        download(el.parentNode.insertBefore(document.createElement("section"), el.nextSibling), await fn());
      } catch (err) {
        $("exportStatus").textContent = err.message;
        el.disabled = false;
      }
    });
  try {
    await store.audit(d);
    $("exportStatus").textContent = caption(d);
    for (let i = 0; i < parts(d); i++)
      prepare($("parts"), "Připravit část " + (i + 1) + " z " + parts(d), () =>
        pack(d, i, store.read.bind(store)),
      );
    for (const x of d.items.filter((x) => ["photo", "video"].includes(x.kind))) {
      const suffix = x.mime.split("/")[1];
      prepare(
        $("share"),
        title(x) + " · " + bytes(x.bytes),
        async () =>
          new File([await store.read(x)], "Camino-" + x.id + "." + (ext[suffix] || suffix), { type: x.mime }),
      );
    }
  } catch (e) {
    $("exportStatus").textContent = e.message;
  }
};
$("restore").onclick = () => $("packages").click();
$("packages").onchange = () =>
  run(async () => {
    $("settings").close();
    const files = [...$("packages").files];
    $("packages").value = "";
    notice("Kontroluji části exportu…");
    const { day, count } = await store.restore(files);
    selected = day.trip;
    $("date").value = day.day.date;
    notice("Obnoveno · " + count + " nových položek.");
  });

function confirmBatch(closing) {
  const d = store.book.job?.day || current();
  offer = { day: d, closing };
  $("intent").textContent = closing
    ? "Uzavřít úplný den pro film?"
    : store.book.job
      ? "Pokračovat v přenosu?"
      : "Odeslat na Mac?";
  $("batch").textContent =
    caption(d) + (closing ? " Potvrzuji, že je den úplný." : " Již přijatá média se neposílají znovu.");
  $("confirm").showModal();
}
$("confirm").onclose = () => {
  $("token").value = "";
};
$("send").onclick = () => confirmBatch(false);
$("film").onclick = () => confirmBatch(true);
$("go").onclick = async () => {
  const token = $("token").value;
  const { day, closing } = offer;
  $("confirm").close();
  sending = new AbortController();
  $("progress").hidden = false;
  $("send").disabled = $("film").disabled = true;
  if (closing) {
    for (const id of ["actions", "options", "newTrip", "today", "date", "trip", "export"])
      $(id).disabled = true;
  }
  const report = (msg, value) => {
    $("phase").textContent = msg + (value == null ? "" : " · " + Math.floor(value * 100) + " %");
    if (value == null) $("meter").removeAttribute("value");
    else $("meter").value = value;
  };
  try {
    await transmit(store, day, token, closing, sending.signal, report);
    notice(
      closing
        ? "Den uzavřen pro Film Camino."
        : "Ověřeno na Macu · " + caption(day) + ". Záloha je samostatná.",
    );
  } catch (e) {
    if (e.name === "AbortError" || e instanceof TypeError)
      notice("Pozastaveno. Při pokračování ověřím příjem podle ID dávky.");
    else error(e);
  } finally {
    sending = null;
    $("progress").hidden = true;
    if (closing) for (const id of ["options", "newTrip", "today", "date", "trip"]) $(id).disabled = false;
    if (!operating) await render();
  }
};

$("newTrip").onclick = () =>
  run(async () => {
    const name = prompt("Název nové cesty. Pro Janu zůstane vypnutá.")?.trim();
    if (!name) return;
    check(name.length <= 100, "Zkrať prosím název na 100 znaků.");
    const trip = { id: uuid(), name };
    await store.change((b) => {
      b.trips.push(trip);
      b.selected = trip.id;
    });
    selected = trip;
    $("date").value = today();
  });
$("trip").onchange = () =>
  run(async () => {
    selected = store.book.trips.find((t) => t.id === $("trip").value);
    await store.change((b) => {
      b.selected = selected.id;
    });
  });
$("today").onclick = () =>
  run(() => {
    $("date").value = today();
  });
$("date").onchange = () =>
  run(() => {
    if (!$("date").value) $("date").value = today();
  });
$("gps").onchange = () => {
  gpsEnabled = $("gps").checked;
  fix = null;
  locate();
};
async function storageInfo() {
  $("tripCode").textContent = selected.id;
  const persisted = await navigator.storage?.persisted?.();
  $("storage").textContent =
    (store.opfs ? "OPFS + IndexedDB" : "IndexedDB") +
    " · trvalé uložení " +
    (persisted ? "povoleno" : "nepotvrzeno");
}
$("options").onclick = () => {
  $("settings").showModal();
  storageInfo();
};
$("persist").onclick = async () => {
  await navigator.storage?.persist?.().catch(() => false);
  await storageInfo();
};
for (const el of document.querySelectorAll("[data-close]")) el.onclick = () => el.closest("dialog").close();

async function offline() {
  $("offline").textContent = "Bez sítě neověřeno";
  await navigator.serviceWorker.register("./sw.js", { scope: "./" });
  const worker = (await navigator.serviceWorker.ready).active;
  const channel = new MessageChannel();
  channel.port1.onmessage = (e) => {
    if (e.data) $("offline").textContent = "Rozhraní připravené bez sítě";
  };
  worker.postMessage("check", [channel.port2]);
}
async function start(lock) {
  check(lock, "Camino je otevřené v jiné kartě. Používej jen jednu.");
  await store.open();
  const incomplete = await store.recover();
  selected = store.book.trips.find((t) => t.id === store.book.selected) || store.book.trips[0];
  for (const el of controls) el.disabled = false;
  $("date").value = today();
  notice(
    incomplete
      ? "Nedokončené zápisy · " + incomplete + ". Zkontroluj originály a exportuj uložený obsah."
      : store.book.audio
        ? "Přerušená nahrávka. Obnov ji na časové ose. Mikrofon je vypnutý."
        : "",
  );
  await render();
  offline().catch(() => {});
  await new Promise((resolve) => window.addEventListener("pagehide", resolve, { once: true }));
}
window.addEventListener("pageshow", (e) => {
  if (e.persisted) location.reload();
});
const controls = document.querySelectorAll("main button,header button,main input,main select");
for (const el of controls) el.disabled = true;
if (navigator.locks) navigator.locks.request("camino-writer", { ifAvailable: true }, start).catch(error);
else notice("Tento prohlížeč neumí zajistit jediného zapisovatele.");
