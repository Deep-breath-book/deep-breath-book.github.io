/* نفس عمیق — ابزارهای مشترک: حافظهٔ جا، صدا، عدد فارسی */
(function () {
  var KEY = 'nafas-v1';
  var mem = { pos: null, done: {}, fs: 19 };
  try { var s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && typeof s === 'object') { mem.pos = s.pos || null; mem.done = s.done || {}; mem.fs = s.fs || 19; } } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) {} }
  function fa(n) { return String(n).replace(/[0-9]/g, function (d) { return '۰۱۲۳۴۵۶۷۸۹'[d]; }); }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function toast(t) {
    var x = document.querySelector('.toast') || document.body.appendChild(el('div', 'toast'));
    x.textContent = t; x.classList.add('on'); clearTimeout(x._t); x._t = setTimeout(function () { x.classList.remove('on'); }, 1800);
  }
  function copy(t) {
    function fb() { var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); } catch (e) {} a.remove(); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).catch(fb); else fb();
    toast('کپی شد ✓');
  }

  /* اتاق نفس: صدای آرام، ساخته‌شده با کد (بی فایل صوتی) */
  var ctx = null, master = null, on = false;
  function build() {
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false;
    ctx = new AC(); master = ctx.createGain(); master.gain.value = 0; master.connect(ctx.destination);
    var len = ctx.sampleRate * 4, buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0), last = 0;
    for (var i = 0; i < len; i++) { var w = Math.random() * 2 - 1; last = (last + 0.02 * w) / 1.02; d[i] = last * 3.2; }
    var src = ctx.createBufferSource(); src.buffer = buf; src.loop = true;
    var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 520;
    var air = ctx.createGain(); air.gain.value = 0.16;
    var lfo = ctx.createOscillator(); lfo.frequency.value = 0.125; /* هر نفس هشت ثانیه */
    var depth = ctx.createGain(); depth.gain.value = 0.11; lfo.connect(depth); depth.connect(air.gain);
    var fd = ctx.createGain(); fd.gain.value = 260; lfo.connect(fd); fd.connect(lp.frequency);
    src.connect(lp); lp.connect(air); air.connect(master);
    [[110, 0.035], [164.8, 0.02], [220, 0.012]].forEach(function (p) {
      var o = ctx.createOscillator(); o.type = 'sine'; o.frequency.value = p[0]; var g = ctx.createGain(); g.gain.value = p[1]; o.connect(g); g.connect(master); o.start();
    });
    src.start(); lfo.start(); return true;
  }
  function sound(want) {
    if (want === undefined) want = !on;
    if (want && !ctx && !build()) { toast('این مرورگر صدا نمی‌سازد'); return false; }
    if (!ctx) return false;
    if (want && ctx.state === 'suspended') ctx.resume();
    master.gain.cancelScheduledValues(ctx.currentTime);
    master.gain.linearRampToValueAtTime(want ? 0.9 : 0, ctx.currentTime + (want ? 2.5 : 0.8));
    on = want; return on;
  }
  window.Nafas = { mem: mem, save: save, fa: fa, el: el, toast: toast, copy: copy, sound: sound, soundOn: function () { return on; } };
  if ('serviceWorker' in navigator) { window.addEventListener('load', function () { navigator.serviceWorker.register('/nafas-amigh/app/sw.js', { scope: '/nafas-amigh/app/' }).catch(function () {}); }); }
})();
