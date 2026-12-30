const test = require("node:test");
const assert = require("node:assert/strict");
const { createHash, randomUUID } = require("node:crypto");
const { readFileSync } = require("node:fs");
const vm = require("node:vm");
const core = import("../camino/recorder/web/day.js");
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");

function sample() {
  const text = "Žlutá značka 🌄";
  return {
    version: 1,
    trip: { id: randomUUID(), name: "Test" },
    day: { id: randomUUID(), date: "2026-12-30" },
    items: [
      {
        id: randomUUID(),
        order: 1,
        parent: null,
        kind: "text",
        text,
        mime: "text/plain",
        origin: "typed",
        partial: false,
        at: 1798632000000,
        zone: "Europe/Prague",
        offset: 60,
        location: null,
        bytes: Buffer.byteLength(text),
        sha256: sha(text),
        duration: null,
      },
    ],
  };
}

test("Czech text retained exactly, unexpected privacy keys and broken links refused", async () => {
  const { pack, unpack, validate, wall } = await core;
  const d = sample();
  assert.equal(wall(d.items[0]), "2026-12-30T13:00:00");
  assert.deepEqual((await unpack([await pack(d, 0)])).day, d);
  for (const change of [
    { hidden: true },
    { privacy: "owner_only" },
    { text: "jiný" },
    { parent: randomUUID() },
    { order: 0 },
    { offset: 1200 },
  ]) {
    const altered = structuredClone(d);
    Object.assign(altered.items[0], change);
    assert.throws(() => validate(altered));
  }
});

test("bounded multi-part export checks full bytes, completeness, duplicate and mixed parts", async () => {
  const { pack, parts, MiB, unpack, digest } = await core;
  const d = sample(),
    bytes = Buffer.alloc(64 * MiB + 17, 42);
  bytes[bytes.length - 1] = 1;
  const f = new Blob([bytes]);
  const x = {
    ...d.items[0],
    kind: "video",
    origin: "camera",
    text: null,
    mime: "video/quicktime",
    bytes: f.size,
    sha256: sha(bytes),
  };
  d.items = [x];
  assert.equal(await digest(f), x.sha256);
  assert.equal(parts(d), 2);
  const read = (item, a, b) => f.slice(a, b);
  const a = await pack(d, 0, read),
    b = await pack(d, 1, read);
  await assert.rejects(unpack([a]));
  await assert.rejects(unpack([b, b]));
  const other = structuredClone(d);
  other.trip.id = randomUUID();
  await assert.rejects(unpack([a, await pack(other, 1, read)]));
  await assert.rejects(unpack([a, new Blob([b.slice(0, -1), "x"])]));
  const result = await unpack([b, a]);
  assert.deepEqual(result.day, d);
  assert.equal(result.sources.get(x.id).size, f.size);
});

test("reserve blocks a new write but leaves inspection and export available", async () => {
  const { capacity } = await import("../camino/recorder/web/store.js");
  Object.defineProperty(navigator, "storage", {
    configurable: true,
    value: { estimate: async () => ({ quota: 12345, usage: 12344 }) },
  });
  assert.equal(await capacity(), 1);
  await assert.rejects(capacity(2), /Málo místa/);
});

test("only exact static resources use offline cache, never credentials or media", () => {
  const handlers = {};
  const base = "https://test.lab.ts.net:8445/camino-record/";
  vm.runInNewContext(readFileSync("camino/recorder/web/sw.js", "utf8"), {
    URL,
    self: {
      registration: { scope: base },
      addEventListener: (name, fn) => {
        handlers[name] = fn;
      },
    },
  });
  for (const suffix of [
    "api/identity",
    "api/batch/id",
    "../viewer/",
    "?token=x",
    "app.js?private=1",
    "../media/test",
  ]) {
    handlers.fetch({
      request: { method: "GET", url: new URL(suffix, base).href },
      respondWith: () => assert.fail(),
    });
  }
});

test("Cockpit removes invalid and stale recorder links", () => {
  const source = readFileSync("app/frontend/cockpit/app.js", "utf8");
  const code = source.slice(
    source.indexOf("    function renderCaminoRecorderLink("),
    source.indexOf("    function renderCaminoViewerLink("),
  );
  const link = {
    classList: {
      toggle: (key, value) => {
        link.hidden = value;
      },
    },
    setAttribute: (k, v) => {
      link.href = v;
    },
    removeAttribute: () => {
      link.href = "";
    },
  };
  const render = vm.runInNewContext(code + ";renderCaminoRecorderLink", {
    document: { getElementById: () => link },
  });
  const url = "https://test.lab.ts.net:8445/camino-record/";
  for (const input of [
    "https://example.com/",
    url + "?token=x",
    url.replace(":8445", ":8443"),
    url.replace(":8445", ":8444"),
    url + "\n",
    undefined,
    "javascript:alert(1)",
  ]) {
    render(url);
    assert.equal(link.href, url);
    render(input);
    assert(link.hidden && !link.href);
  }
});
