/* Aroma Atlas offline support.
   The app page, icons and the barcode reader are kept so the app opens with no signal; your shelf itself
   is already saved on the phone by the app. API calls always go to the server when there is a connection. */
const V = "aa-2026.12.14.1";
const SHELL = ["/", "/manifest.webmanifest", "/icon-192.png", "/icon-512.png", "/apple-touch-icon.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(V).then(c => Promise.all(SHELL.map(u => c.add(u).catch(() => null)))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

async function networkFirst(req, key) {
  const c = await caches.open(V);
  try {
    const r = await fetch(req);
    if (r && r.ok) c.put(key || req, r.clone());
    return r;
  } catch (err) {
    const hit = await c.match(key || req);
    if (hit) return hit;
    throw err;
  }
}
async function cacheFirst(req) {
  const c = await caches.open(V);
  const hit = await c.match(req);
  if (hit) return hit;
  const r = await fetch(req);
  if (r && (r.ok || r.type === "opaque")) c.put(req, r.clone());
  return r;
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {
    if (req.mode === "navigate" || url.pathname === "/") return e.respondWith(networkFirst(req, "/"));
    if (url.pathname === "/api/db" || url.pathname === "/api/layering") return e.respondWith(networkFirst(req));
    if (SHELL.includes(url.pathname)) return e.respondWith(cacheFirst(req));
    return;                                   // everything else (your shelf, friends, lookups) is always live
  }
  if (url.hostname === "cdn.jsdelivr.net" || url.hostname === "fastly.jsdelivr.net") return e.respondWith(cacheFirst(req));
  if (url.hostname === "api.open-meteo.com") return e.respondWith(networkFirst(req));
});
