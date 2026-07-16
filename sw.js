// Offline support: precache the app shell, then network-first with cache
// fallback so updates are picked up whenever the student is online.

const CACHE = "wordpet-v3";

const ASSETS = [
  "./",
  "./index.html",
  "./styles.css",
  "./manifest.webmanifest",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/apple-touch-icon.png",
  "./js/core/clock.js",
  "./js/core/kst.js",
  "./js/core/rng.js",
  "./js/core/events.js",
  "./js/core/store.js",
  "./js/core/save.js",
  "./js/core/i18n.js",
  "./js/game/state.js",
  "./js/game/pet.js",
  "./js/game/srs.js",
  "./js/game/deck.js",
  "./js/game/rewards.js",
  "./js/game/items.js",
  "./js/game/economy.js",
  "./js/game/content.js",
  "./js/game/session.js",
  "./js/content/m1-u1.js",
  "./js/content/m1-u2.js",
  "./js/ui/app.js",
  "./js/ui/sprites.js",
  "./js/ui/petview.js",
  "./js/ui/audio.js",
  "./js/ui/fx.js",
  "./js/ui/screens/home.js",
  "./js/ui/screens/review.js",
  "./js/ui/screens/collection.js",
  "./js/ui/screens/gacha.js",
  "./js/ui/screens/settings.js",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  e.respondWith(
    fetch(e.request)
      .then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy)).catch(() => {});
        return res;
      })
      .catch(() => caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || caches.match("./index.html"))),
  );
});
