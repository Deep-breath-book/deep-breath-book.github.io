(function () {
  var N = window.Nafas, fa = N.fa, el = N.el, mem = N.mem;
  var orb = document.getElementById('orb'), orbtxt = document.getElementById('orbtxt');
  var phase = 0;
  setInterval(function () { if (N.soundOn()) { phase = 1 - phase; orbtxt.textContent = phase ? 'بازدم' : 'دَم'; } }, 4000);
  orb.addEventListener('click', function () {
    var on = N.sound(); orb.setAttribute('aria-pressed', on ? 'true' : 'false');
    orbtxt.textContent = on ? 'دَم' : 'لمس کن'; phase = 0;
    N.toast(on ? 'اتاق نفس روشن شد 🌬️' : 'اتاق نفس خاموش شد');
  });

  function vd(v) { return 'v' + (v < 10 ? '0' : '') + v; }
  /* نشانی خواننده: جلد ۱ همان شکل قدیم (#c01/2)، بقیه با جلد (#v02/c01/2) */
  function rlink(v, k, i) { return '/Nafas-amigh/app/r.html#' + (v > 1 ? vd(v) + '/' : '') + k + '/' + i; }
  function dkey(v, k) { return v > 1 ? vd(v) + '/' + k : k; }
  var cache = {};
  function loadVol(v) {
    if (cache[v]) return Promise.resolve(cache[v]);
    return fetch('/Nafas-amigh/data/' + vd(v) + '/index.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { cache[v] = j; return j; });
  }

  fetch('/Nafas-amigh/data/book.json').then(function (r) { return r.json(); }).then(function (B) {
    var q = encodeURIComponent;
    document.getElementById('pfa').textContent = B.p_fa;
    document.getElementById('gpt').href = 'https://chatgpt.com/?q=' + q(B.p_fa) + '&hints=search';
    document.getElementById('cld').href = 'https://claude.ai/new?q=' + q(B.p_fa);
    document.getElementById('gpte').href = 'https://chatgpt.com/?q=' + q(B.p_en) + '&hints=search';
    document.getElementById('clde').href = 'https://claude.ai/new?q=' + q(B.p_en);
    document.getElementById('cp').addEventListener('click', function () { N.copy(B.p_fa); });

    var posV = mem.pos ? (mem.pos.v || 1) : 0;
    var go = document.getElementById('go');
    go.href = rlink(1, 'start', 1);
    if (mem.pos) {
      loadVol(posV).then(function (D) {
        var pu = null; D.units.forEach(function (u) { if (u.key === mem.pos.k) pu = u; });
        if (!pu) return;
        go.textContent = '▶️ ادامه بده: ' + (posV > 1 ? 'جلد ' + fa(posV) + '، ' : '') + pu.label.split(':')[0] + '، تکهٔ ' + fa(mem.pos.i + 1);
        go.href = rlink(posV, pu.key, mem.pos.i + 1);
      }).catch(function () {});
    }

    var vols = document.getElementById('vols'), vbtn = [];
    B.volumes.forEach(function (V) {
      var b = el('button', 'chip', fa(V.v) + ' · ' + V.name); b.type = 'button'; b._v = V.v;
      b.setAttribute('aria-pressed', 'false'); b.setAttribute('aria-label', 'جلد ' + fa(V.v) + ': ' + V.name);
      b.addEventListener('click', function () { pick(V.v, true); });
      vols.appendChild(b); vbtn.push(b);
    });

    var table = document.getElementById('table'), card = document.getElementById('card'), seats = [];
    function pick(v, user) {
      vbtn.forEach(function (b) { b.setAttribute('aria-pressed', b._v === v ? 'true' : 'false'); if (b._v === v && user) b.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' }); });
      mem.vol = v; N.save();
      var V = B.volumes[v - 1];
      document.getElementById('dv').textContent = 'جلد ' + fa(v);
      document.getElementById('dn').textContent = V.name;
      document.getElementById('vsub').textContent = 'جلد ' + fa(v) + ' · ' + V.name + ' · ' + V.topic + '. هر صندلی یک فصل است. یکی را لمس کن.';
      document.getElementById('es').href = rlink(v, 'start', 1);
      document.getElementById('ee').href = rlink(v, 'end', 1);
      loadVol(v).then(function (D) { draw(v, D); }).catch(function () { card.textContent = 'فهرست این جلد باز نشد. صفحه را تازه کن.'; });
    }

    function draw(v, D) {
      var units = D.units, chs = units.filter(function (u) { return u.num > 0 && u.key !== 'end'; });
      function doneOf(u) { return Math.min(u.n, mem.done[dkey(v, u.key)] || 0); }
      var total = 0, read = 0; units.forEach(function (u) { total += u.n; read += doneOf(u); });
      document.getElementById('tprog').textContent = read ? fa(Math.round(read * 100 / total)) + '٪ خوانده‌ای' : '';
      seats.forEach(function (s) { s.remove(); }); seats = [];
      table.classList.toggle('many', chs.length > 12);
      function show(u) {
        seats.forEach(function (s) { s.setAttribute('aria-pressed', s._u === u ? 'true' : 'false'); });
        document.documentElement.style.setProperty('--h', u.hue);
        card.textContent = '';
        card.appendChild(el('p', 'k', 'جلد ' + fa(v) + ' · ' + u.label.split(':')[0] + ' از ' + fa(chs.length)));
        card.appendChild(el('h3', '', u.title));
        card.appendChild(el('p', 'q', u.teaser));
        var d = doneOf(u);
        card.appendChild(el('p', 'small m', fa(u.n) + ' تکه · حدود ' + fa(u.min) + ' دقیقه' + (d ? ' · ' + fa(d) + ' تکه خوانده‌ای' : '')));
        var bar = el('div', 'bar'), bi = el('i'); bar.appendChild(bi); card.appendChild(bar);
        requestAnimationFrame(function () { bi.style.width = (d * 100 / u.n) + '%'; });
        var next = d >= u.n ? 1 : d + 1;
        var a = el('a', 'btn tone', d >= u.n ? '↺ دوباره بخوان' : d ? '▶️ ادامهٔ این فصل' : '▶️ این فصل را بخوان');
        a.href = rlink(v, u.key, next); card.appendChild(a);
      }
      chs.forEach(function (u, i) {
        var b = el('button', 'seat' + (doneOf(u) >= u.n ? ' done' : ''), fa(u.num));
        b.type = 'button'; b._u = u; b.style.setProperty('--a', (i * 360 / chs.length) + 'deg'); b.style.setProperty('--sh', u.hue);
        b.setAttribute('aria-label', u.label); b.setAttribute('aria-pressed', 'false');
        b.addEventListener('click', function () { show(u); });
        table.appendChild(b); seats.push(b);
      });
      var first = chs[0];
      if (mem.pos && (mem.pos.v || 1) === v) chs.forEach(function (u) { if (u.key === mem.pos.k) first = u; });
      show(first);
    }

    pick(mem.vol || posV || 1, false);
  }).catch(function () { document.getElementById('card').textContent = 'فهرست باز نشد. صفحه را تازه کن.'; });
})();
