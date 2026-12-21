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

  fetch('/Nafas-amigh/data/v01/index.json').then(function (r) { return r.json(); }).then(function (D) {
    var q = encodeURIComponent;
    document.getElementById('pfa').textContent = D.p_fa;
    document.getElementById('gpt').href = 'https://chatgpt.com/?q=' + q(D.p_fa) + '&hints=search';
    document.getElementById('cld').href = 'https://claude.ai/new?q=' + q(D.p_fa);
    document.getElementById('gpte').href = 'https://chatgpt.com/?q=' + q(D.p_en) + '&hints=search';
    document.getElementById('clde').href = 'https://claude.ai/new?q=' + q(D.p_en);
    document.getElementById('cp').addEventListener('click', function () { N.copy(D.p_fa); });

    var units = D.units, chs = units.filter(function (u) { return u.num > 0; });
    var byKey = {}; units.forEach(function (u) { byKey[u.key] = u; });
    function doneOf(u) { return Math.min(u.n, mem.done[u.key] || 0); }
    var total = 0, read = 0; units.forEach(function (u) { total += u.n; read += doneOf(u); });
    if (read) document.getElementById('tprog').textContent = fa(Math.round(read * 100 / total)) + '٪ خوانده‌ای';

    var go = document.getElementById('go');
    if (mem.pos && byKey[mem.pos.k]) {
      var pu = byKey[mem.pos.k];
      go.textContent = '▶️ ادامه بده: ' + pu.label.split(':')[0] + '، تکهٔ ' + fa(mem.pos.i + 1);
      go.href = '/Nafas-amigh/app/r.html#' + pu.key + '/' + (mem.pos.i + 1);
    } else { go.href = '/Nafas-amigh/app/r.html#start/1'; }

    var table = document.getElementById('table'), card = document.getElementById('card'), seats = [];
    function show(u) {
      seats.forEach(function (s) { s.setAttribute('aria-pressed', s._u === u ? 'true' : 'false'); });
      document.documentElement.style.setProperty('--h', u.hue);
      card.textContent = '';
      card.appendChild(el('p', 'k', u.label.split(':')[0] + ' از ' + fa(chs.length)));
      card.appendChild(el('h3', '', u.title));
      card.appendChild(el('p', 'q', u.teaser));
      var d = doneOf(u);
      card.appendChild(el('p', 'small m', fa(u.n) + ' تکه · حدود ' + fa(u.min) + ' دقیقه' + (d ? ' · ' + fa(d) + ' تکه خوانده‌ای' : '')));
      var bar = el('div', 'bar'), bi = el('i'); bar.appendChild(bi); card.appendChild(bar);
      requestAnimationFrame(function () { bi.style.width = (d * 100 / u.n) + '%'; });
      var next = d >= u.n ? 1 : d + 1;
      var a = el('a', 'btn tone', d >= u.n ? '↺ دوباره بخوان' : d ? '▶️ ادامهٔ این فصل' : '▶️ این فصل را بخوان');
      a.href = '/Nafas-amigh/app/r.html#' + u.key + '/' + next; card.appendChild(a);
    }
    chs.forEach(function (u, i) {
      var b = el('button', 'seat' + (doneOf(u) >= u.n ? ' done' : ''), fa(u.num));
      b.type = 'button'; b._u = u; b.style.setProperty('--a', (i * 360 / chs.length) + 'deg'); b.style.setProperty('--sh', u.hue);
      b.setAttribute('aria-label', u.label); b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () { show(u); });
      table.appendChild(b); seats.push(b);
    });
    var first = (mem.pos && byKey[mem.pos.k] && byKey[mem.pos.k].num > 0) ? byKey[mem.pos.k] : chs[0];
    show(first);
  }).catch(function () { document.getElementById('card').textContent = 'فهرست باز نشد. صفحه را تازه کن.'; });
})();
