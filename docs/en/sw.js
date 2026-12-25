var C = 'dben-9640bbb7';
var mine = function (u) { return u.origin === location.origin && (u.pathname.indexOf('/en/') === 0 || u.pathname.indexOf('/app/') === 0); };
var put = function (r, res) { if (res && res.status === 200) { var cp = res.clone(); return caches.open(C).then(function (c) { return c.put(r, cp); }).catch(function () {}); } };
self.addEventListener('install', function (e) { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k.indexOf('dben-') === 0 && k !== C; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  var r = e.request; if (r.method !== 'GET') return;
  var u = new URL(r.url); if (!mine(u)) return;
  e.respondWith(fetch(r).then(function (res) { var p = put(r, res); if (p) e.waitUntil(p); return res; })
    .catch(function () { return caches.open(C).then(function (c) { return c.match(r, { ignoreSearch: true }); }).then(function (m) { return m || Response.error(); }); }));
});
self.addEventListener('message', function (e) {
  var l = e.data && e.data.keep; if (!Array.isArray(l)) return;
  e.waitUntil(Promise.all(l.map(function (s) { var u = new URL(s, location.origin); if (!mine(u)) return; return fetch(u.href).then(function (res) { return put(u.href, res); }).catch(function () {}); })));
});
