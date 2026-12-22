/* نفس عمیق: اول شبکه، اگر نبود از حافظه. هر جلدی که یک بار باز شود، بعد بی‌اینترنت هم خوانده می‌شود.
   نسخهٔ انگلیسی (/en/) سرویس خودش را دارد؛ به حافظهٔ آن دست نزن. */
var C = 'nafas-off1';
var key = function (u) { return u.origin + (u.pathname === '/index.html' || u.pathname === '/app/' || u.pathname === '/app/index.html' ? '/' : u.pathname); };
var mine = function (u) { return u.origin === location.origin && (u.pathname === '/' || u.pathname === '/index.html' || u.pathname.indexOf('/app/') === 0 || u.pathname.indexOf('/data/') === 0); };
var put = function (u, res) { if (res && res.status === 200) { var cp = res.clone(); return caches.open(C).then(function (c) { return c.put(key(u), cp); }).catch(function () {}); } };
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k.indexOf('nafas-') === 0 && k !== C; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  var r = e.request; if (r.method !== 'GET') return;
  var u = new URL(r.url); if (!mine(u)) return;
  e.respondWith(fetch(r).then(function (res) { var p = put(u, res); if (p) e.waitUntil(p); return res; })
    .catch(function () { return caches.open(C).then(function (c) { return c.match(key(u)); }).then(function (m) { return m || Response.error(); }); }));
});
/* صفحه، فایل‌هایی را که پیش از آماده شدن این سرویس گرفته، می‌فرستد تا نگه داشته شوند */
self.addEventListener('message', function (e) {
  var l = e.data && e.data.keep; if (!Array.isArray(l)) return;
  e.waitUntil(Promise.all(l.map(function (s) { var u = new URL(s, location.origin); if (!mine(u)) return; return fetch(u.href).then(function (res) { return put(u, res); }).catch(function () {}); })));
});
