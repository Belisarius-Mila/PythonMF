"use strict";
const assert = require("node:assert/strict");
require("../app/frontend/cockpit/library_reader.js");
const reader = globalThis.LibraryReader;
const address = "https://example.test/a/#cast-%C4%8Dty%C5%99i";
const old = {source_type: "url", source_url: address, canonical_url: "https://example.test/a/", id: "x y"};
assert.equal(reader.source(old), address);
assert.equal(reader.source({source_url: "javascript:alert(1)", canonical_url: address}), address);
assert.equal(reader.source({source_url: "https://u:pass@example.test"}), "");
assert.equal(reader.source({source_url: "file:///tmp/no"}), "");

function field() {
  const events = {};
  return {
    value: "", files: [], hidden: true, disabled: false, classList: {toggle() {}},
    addEventListener(name, callback) { events[name] = callback; },
    fire(name, event) { return events[name](event); },
    removeAttribute(key) { delete this[key]; },
    focus() {}, scrollIntoView() {}
  };
}
const fields = {};
const get = key => fields[key] ||= field();
const saved = [], visited = [], requests = [];
const document = {getElementById: name => get(name.slice("library".length))};
const mode = reader.create({
  document, save: data => saved.push(data), open: (...args) => visited.push(args),
  post: (path, data) => new Promise(resolve => requests.push({path, data, resolve}))
});
const result = {ok: true, title: "Test", url: address, markup: "<article>Test</article>", text: "Test", images: 1, missing: 2, links: 3};
const paste = () => get("ReaderPaste").fire("paste", {
  clipboardData: {getData: kind => kind === "text/html" ? "<h1>Test</h1><script>x()</script>" : "Test"},
  preventDefault() {}
});
const tick = () => new Promise(resolve => setImmediate(resolve));
async function run() {
  mode.show(old);
  assert.equal(get("ReadingView").href, "/library/read?id=x%20y");
  mode.show({...old, category: "books"});
  assert.equal(get("ReadingView").hidden, true);
  assert.equal(get("ReadingView").href, undefined);
  const url = get("ArchiveUrlInput");
  url.value = address;
  get("VisitArticleBtn").fire("click");
  assert.deepEqual(visited[0], [address, "_blank", "noopener,noreferrer"]);
  assert.equal(requests.length, 0);
  const firstPreview = mode.enter();
  assert.deepEqual(requests[0].data, {reader: "safari", url: address});
  await mode.enter();
  assert.equal(requests.length, 1);
  requests.shift().resolve({ok: false, message: "Vlož obsah ručně."});
  await firstPreview;
  assert.equal(get("ReaderManual").open, true);
  assert.equal(get("ReaderPreview").hidden, true);
  const automatic = get("ArchiveBtn").fire("click");
  assert.deepEqual(requests[0].data, {reader: "safari", url: address});
  requests.shift().resolve(result);
  await automatic;
  assert.equal(get("ReaderManual").open, false);
  assert.equal(get("ReaderPreview").hidden, false);
  assert.equal(saved.length, 0);
  paste();
  assert.equal(requests[0].data.reader, "preview");
  assert.equal(requests[0].path, "/api/library/archive");
  assert.match(requests[0].data.markup, /<h1>/);
  url.value += "b";
  url.fire("input");
  requests[0].resolve(result);
  await tick();
  assert.equal(get("ReaderPreview").hidden, true);
  get("ReaderSaveBtn").fire("click");
  assert.equal(saved.length, 0);
  url.value = address;
  paste();
  requests[1].resolve(result);
  await tick();
  assert.match(get("ReaderStats").textContent, /Chybějící fotografie: 2/);
  assert.match(get("ReaderExcerpt").srcdoc, /<article>Test/);
  assert.doesNotMatch(get("ReaderExcerpt").srcdoc, /<script>/);
  assert.equal(saved.length, 0);
  get("ReaderNewTitle").value = "Vlastní název";
  get("ReaderSaveBtn").fire("click");
  assert.deepEqual(saved, [{reader: "save", title: "Vlastní název", markup: result.markup}]);
  get("ReaderPaste").value = "Vlastní text";
  get("ReaderPaste").fire("input");
  get("ReaderSaveBtn").fire("click");
  assert.equal(saved.length, 1);
  const pending = mode.prepare();
  assert.equal(requests[2].data.plain, "Vlastní text");
  assert.equal(requests[2].data.markup, undefined);
  requests[2].resolve({ok: false, message: "Chybí text"});
  await pending;
  assert.equal(get("ArchiveStatus").textContent, "Chybí text");
  mode.reset();
  url.value = "";
  globalThis.FileReader = class {
    readAsDataURL() { this.result = "data:application/x-webarchive;base64,QQ=="; this.onload(); }
  };
  get("ReaderFile").files = [{size: 1}];
  get("ReaderFile").fire("change");
  await tick();
  assert.equal(requests[3].data.webarchive, "QQ==");
  requests[3].resolve(result);
  await tick();
  assert.equal(url.value, address);
  paste();
  await tick();
  assert.equal(requests[4].data.webarchive, "QQ==");
  assert.match(requests[4].data.markup, /<h1>/);
  requests[4].resolve(result);
  await tick();
  mode.lock(true);
  get("ReaderSaveBtn").fire("click");
  assert.equal(saved.length, 1);
  assert.equal(get("ArchiveBtn").disabled, true);
  mode.lock(false);
  mode.reset();
  assert.equal(get("ReaderPreview").hidden, true);
  assert.equal(get("ReaderExcerpt").srcdoc, undefined);
}
run().catch(error => { console.error(error); process.exitCode = 1; });
