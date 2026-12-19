const CACHE = "tm-v4";
const SHELL = ["/offline", "/static/css/app.css", "/static/js/app.js", "/static/icons/icon.svg", "/static/icons/icon-192.png", "/static/vendor/fonts.css", "/static/vendor/icons.css", "/static/vendor/tabler-subset.woff2"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  if (req.mode === "navigate") { e.respondWith(fetch(req).catch(() => caches.match("/offline"))); return; }
  if (new URL(req.url).pathname.startsWith("/static/")) {
    e.respondWith(caches.match(req).then((hit) => hit || fetch(req).then((res) => { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); return res; })));
  }
});
