(function () {
  var N = window.Nafas, el = N.el;
  function toast(t) { var x = document.querySelector('.toast') || document.body.appendChild(el('div', 'toast')); x.textContent = t; x.classList.add('on'); clearTimeout(x._t); x._t = setTimeout(function () { x.classList.remove('on'); }, 1800); }
  var orb = document.getElementById('orb'), orbtxt = document.getElementById('orbtxt'), phase = 0;
  setInterval(function () { if (N.soundOn()) { phase = 1 - phase; orbtxt.textContent = phase ? 'Out' : 'In'; } }, 4000);
  orb.addEventListener('click', function () {
    var on = N.sound(); orb.setAttribute('aria-pressed', on ? 'true' : 'false'); orbtxt.textContent = on ? 'In' : 'Tap'; phase = 0;
    toast(on ? 'Breath room on 🌬️' : 'Breath room off');
  });
  fetch('/en.json').then(function (r) { return r.json(); }).then(function (D) {
    var q = encodeURIComponent;
    function gpt(m) { return 'https://chatgpt.com/?q=' + q(m) + '&hints=search'; }
    function cld(m) { return 'https://claude.ai/new?q=' + q(m); }
    document.getElementById('pen').textContent = D.p_en;
    document.getElementById('gpt').href = gpt(D.p_en);
    document.getElementById('cld').href = cld(D.p_en);
    document.getElementById('cp').addEventListener('click', function () {
      var t = D.p_en; function fb() { var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); } catch (e) {} a.remove(); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).catch(fb); else fb(); toast('Copied ✓');
    });
    var chs = D.units.filter(function (u) { return u.num > 0; });
    var table = document.getElementById('table'), card = document.getElementById('card'), seats = [];
    function show(u) {
      seats.forEach(function (s) { s.setAttribute('aria-pressed', s._u === u ? 'true' : 'false'); });
      document.documentElement.style.setProperty('--h', u.hue);
      card.textContent = '';
      card.appendChild(el('p', 'k', 'Chapter ' + u.num + ' of ' + chs.length));
      card.appendChild(el('h3', '', u.title));
      card.appendChild(el('p', 'q', u.teaser));
      card.appendChild(el('p', 'small m', u.n + ' pieces · about ' + u.min + ' minutes'));
      var msg = 'I\'d like to read the book "Deep Breath" (نفس عمیق) with you, in English, starting at Chapter ' + u.num + ' ("' + u.title + '"). Please open this guide and host me the way it describes: ' + D.en_base + '/llms.txt — then start from this piece: ' + u.first;
      var st = el('div', 'stack');
      var a = el('a', 'btn tone', '▶️ Read this chapter with ChatGPT'); a.href = gpt(msg); st.appendChild(a);
      var b = el('a', 'btn ghost', '▶️ Read it with Claude'); b.href = cld(msg); st.appendChild(b);
      var c = el('a', 'chip wide', 'Persian original · متن فارسی'); c.href = D.fa_base + '/app/r#' + u.key + '/1'; st.appendChild(c);
      card.appendChild(st);
    }
    chs.forEach(function (u, i) {
      var b = el('button', 'seat', String(u.num)); b.type = 'button'; b._u = u;
      b.style.setProperty('--a', (i * 360 / chs.length) + 'deg'); b.style.setProperty('--sh', u.hue);
      b.setAttribute('aria-label', 'Chapter ' + u.num + ': ' + u.title); b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () { show(u); }); table.appendChild(b); seats.push(b);
    });
    show(chs[0]);
  }).catch(function () { document.getElementById('card').textContent = 'The chapter list did not load. Please refresh.'; });
})();
