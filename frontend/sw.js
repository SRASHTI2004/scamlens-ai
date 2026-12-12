// The static shell contains no analysis input. API requests always bypass this worker.
const SCOPE = self.registration.scope;
const CACHE_PREFIX = 'scamlens-' + SCOPE + '-';
const CACHE = CACHE_PREFIX + 'v2';
const SHELL = [
  './', 'index.html', 'favicon.svg', 'css/styles.css',
  'js/app.js', 'js/engine.js', 'js/i18n.js', 'js/render.js',
  'shared/rules.json', 'data/samples.json', 'data/simulations.json', 'data/eval_summary.json',
].map((path) => new URL(path, SCOPE).href);

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys().then((keys) => Promise.all(keys
    .filter((key) => (SCOPE === new URL('/', SCOPE).href && key === 'scamlens-v1') || (key.startsWith(CACHE_PREFIX) && key !== CACHE))
    .map((key) => caches.delete(key)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET' || !request.url.startsWith(SCOPE)) return;
  const url = new URL(request.url);
  url.search = '';
  const key = url.href;
  if (!SHELL.includes(key)) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const response = await fetch(request);
      if (response.ok) await cache.put(key, response.clone()).catch(() => {});
      return response;
    } catch {
      return (await cache.match(key)) ?? Response.error();
    }
  })());
});
