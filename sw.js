// Bump VERSION whenever any file changes so players get the update.
const VERSION = 'rhythm-cat-v3.6.0';
const SONGS = ['pawsup', 'neon', 'moon', 'shadow', 'boss', 'golden'];
const MIXES = ['standtall', 'dancer', 'mysound']; // one mixed file each, no voice stem
const TOWN = ['b-boutique', 'b-hats', 'b-concert', 'b-salon', 'b-gearshop', 'b-house', 'b-petshop', 'b-townhall', 'b-sparkle', 'b-radio', 'tree', 'lamp', 'fount', 'sky', 'ground']; // town art from tools/town-art
const FILES = [
  './',
  'index.html',
  'items.js',
  'manifest.webmanifest',
  'icons/icon-180.png',
  'icons/icon-192.png',
  'icons/icon-512.png',
  'fonts/fredoka-latin-500-normal.woff2',
  'fonts/fredoka-latin-700-normal.woff2',
  'fonts/fredoka-latin-ext-500-normal.woff2',
  'fonts/fredoka-latin-ext-700-normal.woff2',
  ...SONGS.flatMap(s => [`songs/${s}-music.mp3`, `songs/${s}-voice.mp3`]),
  ...MIXES.map(s => `songs/${s}.mp3`),
  'town/town.json',
  ...TOWN.map(s => `town/${s}.webp`),
];

self.addEventListener('install', e => {
  // cache: 'reload' skips the browser's HTTP cache so an update never stores old files under the new version.
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then(hit => {
      if (hit) return hit;
      return fetch(req).then(res => {
        if (res.ok && res.status === 200) {
          const copy = res.clone();
          caches.open(VERSION).then(c => c.put(req, copy));
        }
        return res;
      }).catch(() => req.mode === 'navigate' ? caches.match('index.html') : Response.error());
    })
  );
});
