const V = 'sakina-v8';
const SHELL = ['./', 'index.html', 'css/style.css?v=8', 'js/data.js?v=8', 'js/app.js?v=8', 'manifest.webmanifest', 'icons/icon.svg', 'icons/icon-192.png', 'fonts/warsh.woff2'];
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || /everyayah\.com|mp3quran\.net/.test(u.hostname)) return;
  if (/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) {
    // fonts: cache-first
    e.respondWith(caches.open(V).then(async c => (await c.match(e.request)) ||
      fetch(e.request).then(r => { c.put(e.request, r.clone()); return r; })));
  } else if (u.origin === location.origin) {
    // app: network-first, offline fallback to cache
    e.respondWith(fetch(e.request).then(r => {
      if (r.ok) caches.open(V).then(c => c.put(e.request, r.clone()));
      return r;
    }).catch(() => caches.match(e.request, { ignoreSearch: false }).then(h => h || caches.match('index.html'))));
  }
});
