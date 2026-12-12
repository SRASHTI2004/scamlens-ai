// Network-first with cache fallback so the page and the offline rules engine keep working if the local server stops.
// API calls are never cached. No message text is ever stored by this worker.
const CACHE = "scamlens-v1";
const SHELL = [
  "/", "/index.html", "/favicon.svg", "/css/styles.css",
  "/js/app.js", "/js/engine.js", "/js/i18n.js", "/js/render.js",
  "/shared/rules.json", "/data/samples.json", "/data/simulations.json", "/data/eval_summary.json",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.startsWith("/api/")) return;
  e.respondWith(
    fetch(e.request).then((r) => {
      if (r.ok) { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copy)); }
      return r;
    }).catch(() => caches.match(e.request)),
  );
});
