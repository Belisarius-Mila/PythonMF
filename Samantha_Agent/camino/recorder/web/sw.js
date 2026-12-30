// A release has its own static shell. No journal, credentials, responses from the receiver or media.
const cacheName = "camino-recorder-shell-1";
const shell = [
  "./",
  "app.webmanifest",
  "icon.svg",
  "apple-touch-icon.png",
  "screen.css",
  "app.js",
  "day.js",
  "store.js",
  "transfer.js",
  "sha256.js",
];
const assets = new Set(shell.map((file) => new URL(file, self.registration.scope).href));
self.addEventListener("install", (e) =>
  e.waitUntil(caches.open(cacheName).then((cache) => cache.addAll(shell))),
);
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || !assets.has(e.request.url)) return;
  e.respondWith(
    caches.open(cacheName).then(async (cache) => (await cache.match(e.request)) || fetch(e.request)),
  );
});
self.addEventListener("message", (e) => {
  if (e.data === "check")
    e.waitUntil(
      caches.open(cacheName).then(async (cache) => {
        const complete = (await Promise.all(shell.map((path) => cache.match(path)))).every(Boolean);
        e.ports[0].postMessage(complete);
      }),
    );
});
