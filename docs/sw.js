const CACHE_NAME = "aggro-shell-v20";
const SHELL_ASSETS = [
  "./",
  "./index.html",
  "./styles.css",
  "./app.js",
  "./manifest.json",
  "./icon-180.png",
  "./icon-192.png",
  "./icon-512.png",
  "./assets/minimap_742.png",
  "./assets/wards/obs_rad.png",
  "./assets/wards/obs_dire.png",
  "./assets/wards/sen_rad.png",
  "./assets/wards/sen_dire.png",
  "./assets/attrs/str.png",
  "./assets/attrs/agi.png",
  "./assets/attrs/int.png",
  "./assets/attrs/uni.png",
  "./assets/roles/pos1.svg",
  "./assets/roles/pos2.svg",
  "./assets/roles/pos3.svg",
  "./assets/roles/pos4.svg",
  "./assets/roles/pos5.svg",
  "./assets/aghs/none.png",
  "./assets/aghs/scepter_only.png",
  "./assets/aghs/shard_only.png",
  "./assets/aghs/both.png",
  "./assets/tournaments/dreamleague.png",
  "./assets/tournaments/blast_slam.png",
  "./assets/tournaments/1win.png",
  "./assets/tournaments/fissure.png",
  "./assets/tournaments/pgl_wallachia.png",
  "./assets/tournaments/ti.png",
  "./assets/tournaments/ewc.png",
  "./assets/tournaments/esl_one.png",
  "./assets/tournaments/clavision.png",
  "./assets/tournaments/betboom.png",
  "./assets/tournaments/riyadh.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL_ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (url.pathname.includes("/data/") || url.hostname.includes("opendota.com")) {
    event.respondWith(
      fetch(event.request).catch(() => caches.match(event.request))
    );
    return;
  }
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request))
  );
});
