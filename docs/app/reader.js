(function () {
  var N = window.Nafas, fa = N.fa, el = N.el, mem = N.mem;
  var $ = function (id) { return document.getElementById(id); };
  var D = null, cache = {}, cur = null, idx = 0;
  var root = document.documentElement;
  var SIZES = [17, 19, 21, 24];
  function applyFs() { root.style.setProperty('--fs', mem.fs + 'px'); }
  applyFs();
  $('fsz').addEventListener('click', function () {
    var i = SIZES.indexOf(mem.fs); mem.fs = SIZES[(i + 1) % SIZES.length]; applyFs(); N.save(); N.toast('اندازهٔ نوشته: ' + fa(SIZES.indexOf(mem.fs) + 1) + ' از ' + fa(SIZES.length));
  });
  $('snd').addEventListener('click', function () {
    var on = N.sound(); $('snd').setAttribute('aria-pressed', on ? 'true' : 'false'); N.toast(on ? 'اتاق نفس روشن شد 🌬️' : 'اتاق نفس خاموش شد');
  });

  /* پردهٔ نفس: یک بار در هر نشست */
  (function () {
    var veil = $('veil'), seen = false;
    try { seen = sessionStorage.getItem('nafas-breath') === '1'; } catch (e) {}
    if (seen) return;
    veil.hidden = false;
    var say = $('vsay'), hint = $('vhint'), go = $('vgo'), timers = [];
    function close() { timers.forEach(clearTimeout); veil.classList.add('out'); try { sessionStorage.setItem('nafas-breath', '1'); } catch (e) {} setTimeout(function () { veil.hidden = true; }, 650); }
    function at(ms, f) { timers.push(setTimeout(f, ms)); }
    at(1400, function () { say.textContent = 'دَم…'; hint.textContent = 'چهار ثانیه، آرام'; veil.classList.add('in'); });
    at(5400, function () { say.textContent = 'بازدم…'; veil.classList.remove('in'); });
    at(9400, function () { say.textContent = 'رسیدیم.'; hint.textContent = 'اینجا هر نگرشی صندلی دارد؛ صندلی تو هم.'; go.hidden = false; $('vskip').hidden = true; });
    go.addEventListener('click', close); $('vskip').addEventListener('click', close);
  })();

  function parseHash() {
    var m = /^#([a-z0-9]+)(?:\/(\d+))?$/.exec(location.hash || '');
    if (m) return { k: m[1], i: Math.max(0, (parseInt(m[2] || '1', 10) || 1) - 1) };
    if (mem.pos) return { k: mem.pos.k, i: mem.pos.i };
    return { k: 'start', i: 0 };
  }
  function unitMeta(k) { for (var i = 0; i < D.units.length; i++) if (D.units[i].key === k) return D.units[i]; return null; }
  function nextUnit(k) { for (var i = 0; i < D.units.length - 1; i++) if (D.units[i].key === k) return D.units[i + 1]; return null; }
  function load(k) {
    if (cache[k]) return Promise.resolve(cache[k]);
    return fetch('/Nafas-amigh/data/v01/' + k + '.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { cache[k] = j; return j; });
  }
  function rich(node, text) {
    var parts = text.split(/\*\*(.+?)\*\*/g);
    for (var i = 0; i < parts.length; i++) { if (!parts[i]) continue; if (i % 2) node.appendChild(el('strong', '', parts[i])); else node.appendChild(document.createTextNode(parts[i])); }
    return node;
  }
  function go(k, i, replace) {
    var h = '#' + k + '/' + (i + 1);
    if (replace) history.replaceState(null, '', h); else history.pushState(null, '', h);
    render();
  }
  window.addEventListener('popstate', render);
  window.addEventListener('hashchange', render);

  function render() {
    var p = parseHash(), meta = unitMeta(p.k);
    if (!meta) { p = { k: 'start', i: 0 }; meta = unitMeta('start'); }
    load(p.k).then(function (U) {
      cur = U; idx = Math.min(p.i, U.parts.length - 1);
      var part = U.parts[idx], n = U.parts.length;
      root.style.setProperty('--h', meta.hue);
      document.title = U.title + ' — نفس عمیق';
      $('ttl').textContent = U.label;
      $('cnt').textContent = fa(idx + 1) + ' از ' + fa(n);
      $('prog').style.width = ((idx + 1) * 100 / n) + '%';
      var dots = $('dots'); dots.textContent = '';
      for (var d = 0; d < n; d++) dots.appendChild(el('i', d < idx ? 'on' : d === idx ? 'now' : ''));

      var art = el('article', 'piece'); art.id = 'piece';
      if (idx === 0) art.appendChild(el('p', 'kick', 'جلد ۱ · دَم · ' + U.label.split(':')[0]));
      part.b.forEach(function (b) {
        if (b[0] === 'h1') art.appendChild(rich(el(idx === 0 && !art.querySelector('h1') ? 'h1' : 'h2'), b[1]));
        else if (b[0] === 'h2') art.appendChild(rich(el('h2'), b[1]));
        else if (b[0] === 'h3') art.appendChild(rich(el('h3'), b[1]));
        else { var pe = rich(el('p'), b[1]); if (/^\*\*[^]*\*\*$/.test(b[1].trim())) { pe.className = 'key'; } art.appendChild(pe); }
      });
      $('piece').replaceWith(art);
      $('xtra').textContent = '';
      actions(U, meta, part, n);
      mem.pos = { k: U.key, i: idx }; mem.done[U.key] = Math.max(mem.done[U.key] || 0, idx + 1); N.save();
      window.scrollTo(0, 0);
      var nu = idx + 1 < n ? null : nextUnit(U.key); if (nu) load(nu.key).catch(function () {});
    }).catch(function () {
      $('piece').textContent = ''; $('piece').appendChild(el('p', '', 'این تکه باز نشد. اینترنت را ببین و دوباره امتحان کن.'));
      var b = el('button', 'btn', 'دوباره'); b.type = 'button'; b.addEventListener('click', render); $('acts').textContent = ''; $('acts').appendChild(b);
    });
  }

  function showExtra(x, btn) {
    var box = el('div', 'extra');
    box.appendChild(el('p', 'lab', x.k === 'mem' ? '🌿 از خاطرات نویسنده 😄' : x.k === 'about' ? '🌿 دربارهٔ نویسنده' : '➕ مثال بیشتر · ' + x.t));
    x.x.split(/\n\n+/).forEach(function (t) { box.appendChild(el('p', '', t)); });
    if (x.s) box.appendChild(el('p', 'src', 'منبع: ' + x.s));
    $('xtra').appendChild(box); btn.remove();
    box.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  function actions(U, meta, part, n) {
    var A = $('acts'); A.textContent = '';
    var last = idx + 1 >= n, nu = last ? nextUnit(U.key) : null;
    if (last) {
      var dn = el('div', 'done');
      dn.appendChild(el('h3', '', nu ? '✓ «' + U.title + '» تمام شد' : '✓ جلد ۱ تمام شد'));
      dn.appendChild(el('p', 'small', nu ? 'بعدی: ' + nu.label : 'جلدهای بعد در راه‌اند. پیش از باور، پیش از انکار، یک نفس عمیق.'));
      A.appendChild(dn);
    }
    var main = el('button', 'btn tone', last ? (nu ? '▶️ برویم سراغ «' + nu.title + '»' : '🪑 برگشت به میز') : '▶️ تکهٔ بعد');
    main.type = 'button';
    main.addEventListener('click', function () { if (!last) go(U.key, idx + 1); else if (nu) go(nu.key, 0); else location.href = '/Nafas-amigh/app/#miz'; });
    A.appendChild(main);

    var chips = el('div', 'chips');
    part.x.forEach(function (x) {
      var b = el('button', 'chip', x.k === 'mem' ? '🌿 ماجرایی از نویسنده' : '➕ یک مثال دیگر'); b.type = 'button';
      b.addEventListener('click', function () { showExtra(x, b); }); chips.appendChild(b);
    });
    if (last && !nu && D.about) {
      var ab = el('button', 'chip', '🌿 دربارهٔ نویسنده'); ab.type = 'button';
      ab.addEventListener('click', function () { showExtra({ k: 'about', x: D.about }, ab); }); chips.appendChild(ab);
    }
    var ai = el('button', 'chip', '💬 با هوش مصنوعی حرف بزنم'); ai.type = 'button';
    ai.addEventListener('click', function () { openSheet(U, part); }); chips.appendChild(ai);
    var tb = el('a', 'chip', '🪑 میز'); tb.href = '/Nafas-amigh/app/#miz'; chips.appendChild(tb);
    if (chips.children.length % 2) chips.lastChild.classList.add('wide');
    A.appendChild(chips);
    if (idx > 0) { var pv = el('button', 'prev', 'تکهٔ قبل'); pv.type = 'button'; pv.addEventListener('click', function () { go(U.key, idx - 1); }); A.appendChild(pv); }
  }

  var sheet = $('sheet');
  function openSheet(U, part) {
    var msg = 'دارم کتاب «نفس عمیق» را می‌خوانم و می‌خواهم دربارهٔ همین تکه با تو حرف بزنم. لطفاً اول راهنما را باز کن و طبق آن میزبان من شو: ' + D.base + '/Nafas-amigh/llms.txt — بعد این تکه را باز کن: ' + part.u + ' (' + U.label + '، تکهٔ ' + fa(idx + 1) + '). من این تکه را خوانده‌ام؛ از من بپرس نظرم چیست.';
    var q = encodeURIComponent(msg);
    $('sgpt').href = 'https://chatgpt.com/?q=' + q + '&hints=search';
    $('scld').href = 'https://claude.ai/new?q=' + q;
    $('scp').onclick = function () { N.copy(msg); };
    sheet.classList.add('on'); $('sgpt').focus();
  }
  function closeSheet() { sheet.classList.remove('on'); }
  $('scl').addEventListener('click', closeSheet);
  sheet.addEventListener('click', function (e) { if (e.target === sheet) closeSheet(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeSheet(); });

  fetch('/Nafas-amigh/data/v01/index.json').then(function (r) { return r.json(); }).then(function (j) { D = j; render(); })
    .catch(function () { $('piece').textContent = 'کتاب باز نشد. صفحه را تازه کن.'; });
})();
