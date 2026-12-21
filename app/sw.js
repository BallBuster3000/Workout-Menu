/* Workout Menu service worker: the app works offline. A new version takes over at once (skipWaiting + clients.claim)
   and the app reloads itself when it is safe to (DESIGN.md 4r).
   Bump VERSION with every release so phones fetch the new files. */
const VERSION = 'wm-1.12.1';
const IMAGES = ["./img/ab-wheel.svg", "./img/arm-circles.svg", "./img/band-pull-apart.svg", "./img/barbell-row.svg", "./img/bear-crawl.svg", "./img/bench-press.svg", "./img/bent-over-rear-delt-raise.svg", "./img/bicep-curl.svg", "./img/bicycle-crunch.svg", "./img/bird-dog.svg", "./img/bodyweight-squat.svg", "./img/bulgarian-split-squat.svg", "./img/burpee.svg", "./img/cat-cow-stretch.svg", "./img/chest-supported-row.svg", "./img/childs-pose.svg", "./img/chin-up.svg", "./img/close-grip-lat-pulldown.svg", "./img/copenhagen-plank.svg", "./img/cross-body-shoulder-stretch.svg", "./img/cycling.svg", "./img/dead-bug.svg", "./img/decline-push-up.svg", "./img/diamond-push-up.svg", "./img/doorway-chest-stretch.svg", "./img/dumbbell-bench-press.svg", "./img/dumbbell-overhead-tricep-extension.svg", "./img/dumbbell-romanian-deadlift.svg", "./img/dumbbell-skull-crusher.svg", "./img/elliptical.svg", "./img/face-pull.svg", "./img/farmer-carry.svg", "./img/front-squat.svg", "./img/glute-bridge.svg", "./img/goblet-squat.svg", "./img/hammer-curl.svg", "./img/hamstring-stretch.svg", "./img/hanging-knee-raise.svg", "./img/high-knees.svg", "./img/hip-thrust.svg", "./img/hollow-body-hold.svg", "./img/incline-dumbbell-curl.svg", "./img/incline-dumbbell-press.svg", "./img/incline-push-up.svg", "./img/jump-squat.svg", "./img/kb-american-swing.svg", "./img/kb-clean.svg", "./img/kb-high-pull.svg", "./img/kb-push-press.svg", "./img/kb-row.svg", "./img/kb-swing.svg", "./img/kb-thruster.svg", "./img/kettlebell-swing.svg", "./img/kneeling-hip-flexor-stretch.svg", "./img/landmine-press.svg", "./img/lat-pulldown.svg", "./img/lateral-lunge.svg", "./img/lateral-raise.svg", "./img/lateral-shuffle.svg", "./img/leg-swings-stretch.svg", "./img/mountain-climber.svg", "./img/one-arm-dumbbell-row.svg", "./img/pike-push-up.svg", "./img/plank-shoulder-tap.svg", "./img/plank.svg", "./img/prone-y-raise.svg", "./img/pull-up.svg", "./img/push-press.svg", "./img/push-up.svg", "./img/reverse-lunge.svg", "./img/romanian-deadlift.svg", "./img/rowing.svg", "./img/running.svg", "./img/russian-twist.svg", "./img/seated-dumbbell-press.svg", "./img/side-plank.svg", "./img/single-leg-glute-bridge.svg", "./img/single-leg-romanian-deadlift.svg", "./img/skater-hop.svg", "./img/squat.svg", "./img/stair-climber.svg", "./img/standing-dumbbell-press.svg", "./img/standing-quad-stretch.svg", "./img/step-up.svg", "./img/superman-hold.svg", "./img/superman.svg", "./img/trap-bar-deadlift.svg", "./img/tricep-kickback.svg", "./img/walking-lunge.svg", "./img/walking.svg", "./img/wall-calf-stretch.svg", "./img/wall-push-up.svg", "./img/wall-sit.svg", "./img/worlds-greatest-stretch.svg"];
const APP = ["./css/app.css", "./js/boot.js", "./js/config.js", "./js/engine.js", "./js/events.js", "./js/figures.js", "./js/gestures.js", "./js/native.js", "./js/onboarding.js", "./js/progress.js", "./js/recommend.js", "./js/sheets.js", "./js/state.js", "./js/sync.js", "./js/timer.js", "./js/views.js", "./js/workouts.js"];
const FILES = ['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png', './icons/maskable-512.png', './icons/apple-touch-icon.png'];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(VERSION).then(cache => cache.addAll(FILES.concat(APP, IMAGES))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

/* Pages, styles and app code: network first, so a new version arrives whole and the page never
   runs with code from another version; the saved copy when offline.
   Icons, the manifest and illustrations: the saved copy first. */
self.addEventListener('fetch', event => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req)
        .then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put('./index.html', copy)); return res; })
        .catch(() => caches.match('./index.html'))
    );
    return;
  }
  if (/\/(js|css)\/[^/]+\.(js|css)$/.test(url.pathname)) {
    event.respondWith(
      fetch(req)
        .then(res => { if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); } return res; })
        .catch(() => caches.match(req, { ignoreSearch: true }))
    );
    return;
  }
  event.respondWith(caches.match(req).then(hit => hit || fetch(req)));
});
