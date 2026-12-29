// Keeps the page files available offline. API answers and uploads are never cached (they can hold private data).
const CACHE = "audit-shell-1.7.1";
const SHELL = ["/", "/capture.html", "/js/app.js", "/js/capture.js", "/css/app.css", "/favicon.svg", "/manifest.webmanifest",
  "/vendor/leaflet.css", "/vendor/leaflet.js", "/vendor/chart.umd.js", "/icons/icon-192.png"];
self.addEventListener("install", e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(
  caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || !SHELL.includes(url.pathname)) return;
  e.respondWith(fetch(e.request).then(res => {
    if (res.ok) { const copy = res.clone(); e.waitUntil(caches.open(CACHE).then(c => c.put(url.pathname, copy))); }
    return res;
  }).catch(() => caches.match(url.pathname)));
});
