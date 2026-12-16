// Offline support. Online, every file comes from the network (revalidated, so a new version shows on the next
// open) and the copy is kept for offline use; offline, the kept copy is served.
// Bump VERSION when the app changes: the version label in the app's footer shows which one is running.
const VERSION = 'trainer-v13';
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png'].concat(['sessions.json']);

self.addEventListener('install', e => {
  // cache: 'reload' skips the browser's HTTP cache, so the new version never stores an older page
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL.map(u => new Request(u, {cache: 'reload'})))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // fonts and anything else external go straight to the network
  const key = req.mode === 'navigate' ? new Request(new URL('./', location.href)) : req;
  e.respondWith((req.mode === 'navigate' ? fetch(req.url, {cache: 'no-cache', credentials: 'same-origin'}) : fetch(req, {cache: 'no-cache'})).then(res => {
    if (res.ok){ const copy = res.clone(); caches.open(VERSION).then(c => c.put(key, copy)); }
    return res;
  }).catch(async () => (await caches.match(key, {ignoreSearch: true})) || (await caches.match(req, {ignoreSearch: true})) || Response.error()));
});
