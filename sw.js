/* 한 번 연 페이지와 저장한 일정을 인터넷 없이 보여 준다. */
var V = 'opening-9c164e6a', KEEP = 'opening-keep', CORE = ["/", "/offline.html", "/my.html", "/calendar.html", "/assets/style.css?v=29e12993", "/assets/app.js?v=8101cd79", "/assets/data.js?v=1d570824", "/assets/art.svg", "/assets/fonts/gowun-700.woff2", "/assets/fonts/pre-400.woff2", "/assets/fonts/pre-700.woff2"];
self.addEventListener('install', function (e) { e.waitUntil(caches.open(V).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); })); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return x.indexOf('opening-') === 0 && x !== V && x !== KEEP; }).map(function (x) { return caches.delete(x); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('message', function (e) { if (e.data && e.data.keep) e.waitUntil(caches.open(KEEP).then(function (c) { return c.add(e.data.keep); }).catch(function () {})); });
self.addEventListener('fetch', function (e) {
  var r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  if (r.mode === 'navigate') { e.respondWith(fetch(r).then(function (p) { if (p.ok) { var c = p.clone(); caches.open(V).then(function (x) { x.put(r, c); }); } return p; }).catch(function () { return caches.match(r, { ignoreSearch: true }).then(function (m) { return m || caches.match('/offline.html'); }); })); return; }
  e.respondWith(caches.match(r).then(function (m) { return m || fetch(r).then(function (p) { if (p.ok) { var c = p.clone(); caches.open(V).then(function (x) { x.put(r, c); }); } return p; }); }));
});
