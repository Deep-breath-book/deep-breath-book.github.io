# -*- coding: utf-8 -*-
"""صفحهٔ سایت انگلیسی را از روی همان طرح فارسی (tools/app2) می‌سازد: ترجمهٔ رابط، چپ‌به‌راست، قلم و تصویر انگلیسی."""
import re, os, json, shutil, hashlib
AR = re.compile(r"[\u0600-\u06FF]")
VOICE = "andrew"
def build(A2, AE, OUT, D, NAMES, TOPICS, toc, cat, BASE):
    h = open(f"{A2}/index.html", encoding="utf-8").read().replace("__PLAYER__", open(f"{A2}/player.js", encoding="utf-8").read())
    h = re.sub(r"/\*(?:(?!\*/).)*?[\u0600-\u06FF](?:(?!\*/).)*?\*/", "", h, flags=re.S)
    a, b = h.index("function coverSVG_old("), h.index("const LS={get"); h = h[:a] + h[b:]       # طرح قدیم جلد، بی‌استفاده
    a, b = h.index("const MODES={"), h.index("function windOn()"); h = h[:a] + "let NB=null;var stopMusic,startMusic;\n" + h[b:]   # موسیقی ساختگی قدیم، بی‌استفاده
    a = h.index("const U=["); b = h.index("/", a) if False else h.index("const ORD=", a)
    dur = json.load(open(f"{AE}/minutes.json"))
    def hrs(m): x = round(m / 30) / 2; return ("about %g hours" % x)
    V = [[n, t[0].upper() + t[1:], len(toc[i]) - 2, hrs(dur[i]), 0] for i, (n, t) in enumerate(zip(NAMES, TOPICS))]
    h = h[:a] + "const fa=n=>String(n);\nconst V=" + json.dumps(V, ensure_ascii=False) + ";\nconst ORD=[1,2,3,4,5,6,7,8,9,10];" + h[h.index("\n", b):]
    def rep(x, y, n=None):
        nonlocal h
        assert x in h, ("missing", x[:90]); assert n is None or h.count(x) == n, (x[:60], h.count(x)); h = h.replace(x, y)
    h, k = re.subn(r"\.replace\(/[^/\n]*[\u0600-\u06FF][^/\n]*/g,'[^']*'\)", "", h); print("normalizers dropped:", k)
    rep("const norm=t=>t.", "const norm=t=>t.replace(/[\u2018\u2019]/g,\"'\").replace(/[\u201C\u201D]/g,'\"').", 1)   # جست‌وجوی انگلیسی: آپاستروف و گیومهٔ خمیده و صاف یکی حساب شوند
    rep("new URLSearchParams(new FormData(f)).toString()", "(d=>{d.set('where',[d.get('where'),'English site'].filter(Boolean).join(' · '));return new URLSearchParams(d).toString()})(new FormData(f))", 1)   # نویسنده بداند از کدام زبان آمده؛ خانهٔ «کجای کتاب» خالی می‌ماند تا راهنمایش دیده شود
    miss = []
    for l in open(f"{AE}/ui.tsv", encoding="utf-8"):
        if "\t" not in l: continue
        x, y = l.rstrip("\n").split("\t"); 
        if x not in h: miss.append(x); continue
        h = h.replace(x, y)
    if miss: print("ui strings not found:", miss)
    rep("' first results':' results'", "' first results':n===1?' result':' results'", 1); rep("fa(n)+' results'+'. '", "fa(n)+(n===1?' result':' results')+'. '", 1)   # «1 result»
    rep("fa(n)+(n>=30?' first results':n===1?' result':' results')", "(n>=30?'First '+fa(n)+' results':fa(n)+(n===1?' result':' results'))", 1)
    h = h.replace("__HOURS__", str(round(sum(dur) / 60)))
    # زبان، جهت، نشانی‌ها
    rep('<html lang="fa" dir="rtl">', '<html lang="en" dir="ltr">')
    rep('<link rel="canonical" href="https://deepbreathbook.com/">', '<link rel="canonical" href="https://deepbreathbook.com/en/">', 1); rep('og:url" content="https://deepbreathbook.com/"', 'og:url" content="https://deepbreathbook.com/en/"', 1)
    rep('og:locale" content="fa_IR"', 'og:locale" content="en_US"', 1); rep('og:locale:alternate" content="en_US"', 'og:locale:alternate" content="fa_IR"', 1)
    h = re.sub(r'<nav class="note"[^>]*>.*?</nav>', '<nav class="note" aria-label="Language"><a href="/" lang="fa" hreflang="fa" style="color:var(--gold2)">فارسی</a></nav>', h, count=1)
    rep('<p class="small en" lang="en"', '<p class="small en" lang="fa"', 1); rep("b.lastChild.lang='en'", "b.lastChild.lang='fa'", 1)   # در صفحهٔ انگلیسی، برابر هر واژه فارسی است
    rep("https://deepbreathbook.com/app/img/share-fa-1.jpg", "https://deepbreathbook.com/app/img/share-en-1.jpg")
    rep("https://nafas-amigh.netlify.app/llms.txt", f"{BASE}/llms.txt")
    rep("/data/book2/", "/en/data/book2/"); rep('href="/llms.txt"', 'href="/en/llms.txt"'); rep("/read/v01/start.html", "/en/read/v01/start.html")
    rep("/app/manifest.webmanifest", "/en/manifest.webmanifest"); rep("'/sw.js',{scope:'/'}", "'/en/sw.js',{scope:'/en/'}"); rep("postMessage({keep:['/',", "postMessage({keep:['/en/',", 1)
    rep("/app/img/second-fa.webp", "/app/img/second-en.webp"); rep("+'-fa.webp'", "+'-en.webp'"); rep("second-${i-9}-fa.webp", "second-${i-9}-en.webp", 1)
    rep("/app/img/shelf-06.webp", "/en/img/shelf-en.webp"); rep("/app/img/cvt-", "/en/img/cover-")
    h = h.replace("'nafas-", "'dben-").replace("startsWith('nafas')", "startsWith('dben')").replace("NAFAS1:", "DEEPBREATH1:").replace("slice(7)", "slice(12)")
    rep("https://nafas-amigh'+'.netlify.app", "https://nafas-amigh'+'.netlify.app"); rep("'fbDraft'", "'dben-fbDraft'", 3)   # پیش‌نویس نظر هر زبان جدا
    # صدا
    rep("-farid.mp3'", f"-{VOICE}.mp3'"); rep("refs/audio/fa-", "refs/audio/en-"); rep("AUB+'audio-'+vv", "AUB+'audio-en-'+vv", 1)
    # جهت ورق زدن
    rep("turn(dx>0?1:-1)", "turn(dx<0?1:-1)", 1); rep("if(e.key==='ArrowLeft')turn(1);if(e.key==='ArrowRight')turn(-1)", "if(e.key==='ArrowRight')turn(1);if(e.key==='ArrowLeft')turn(-1)", 1)
    rep("turn(x<w*.3?1:-1)", "turn(x<w*.3?-1:1)", 1); rep("drawPage(d>0?'l':'r')", "drawPage(d>0?'r':'l')", 1); rep("drawPage('l')", "drawPage('r')", 1)
    rep("const col=4-i%5,top=i<5;", "const col=i%5,top=i<5;", 1)
    rep("lh:'2.05'", "lh:'1.62'"); rep("var(--lh,2.05)", "var(--lh,1.62)")
    rep("localeCompare(b[0],'fa')", "localeCompare(b[0],'en')"); rep("linear-gradient(to left,var(--line)", "linear-gradient(to right,var(--line)")
    h, k = re.subn(r'@font-face\{[^}]*url\(/app/fonts/[^}]*\}\n', "", h); assert k == 7, k   # قلم‌های فارسی (tools/app2/fonts)؛ انگلیسی قلم خودش را دارد
    rep('"/app/fonts/vazirmatn-700.woff2"', '"/en/img/inter.woff2"', 1); rep('"/app/fonts/vazirmatn-400.woff2"', '"/en/img/inter.woff2"', 1); rep('"/app/fonts/naskh-400.woff2"', '"/en/img/garamond.woff2"', 1)   # پیش‌بارگذاری قلم در بالای صفحه
    h, k = re.subn(r",'/app/fonts/[^']*'", "", h); assert k == 7, k
    h = re.sub(r'@font-face\{font-family:"Noto Nastaliq Urdu"[^}]*\}', '@font-face{font-family:Cormorant;src:url(/en/img/cormorant.woff2) format("woff2");font-weight:300 700;font-display:swap}@font-face{font-family:"EB Garamond";src:url(/en/img/garamond.woff2) format("woff2");font-weight:400 800;font-display:swap}@font-face{font-family:Inter;src:url(/en/img/inter.woff2) format("woff2");font-weight:100 900;font-display:swap}', h)
    for x in ('"Noto Nastaliq Urdu","Noto Naskh Arabic",serif', '"Noto Nastaliq Urdu",serif'): h = h.replace(x, 'Cormorant,"EB Garamond",Georgia,serif')
    h = h.replace('"Noto Naskh Arabic","Vazirmatn",serif', '"EB Garamond",Georgia,serif').replace('"Noto Naskh Arabic",Vazirmatn,serif', '"EB Garamond",Georgia,serif').replace('"Noto Naskh Arabic"', '"EB Garamond",Georgia').replace("'Noto Naskh Arabic'", "'EB Garamond',Georgia").replace("Vazirmatn", "Inter")
    h = h.replace("</head>", "<style>\n" + open(f"{AE}/ltr.css", encoding="utf-8").read() + "</style>\n</head>", 1)
    h = h.replace('<html lang="en" dir="ltr">', '<html lang="en" dir="ltr">', 1)
    # سبک‌های چپ‌به‌راست باید بعد از سبک‌های داخل بدنه بیایند
    css = h[h.index("<style>\n/* LTR"):h.index("</head>")]; h = h.replace(css, ""); h = h.replace('<audio id="au"', css + '<audio id="au"', 1)
    body = re.sub(r'<a href="/" lang="fa"[^>]*>فارسی</a>', "", h)
    left = sorted({m for m in re.findall(r"[^\n<>'\"`]{0,30}[\u0600-\u06FF][^\n<>'\"`]{0,50}", body)})
    print("Persian left in page:", len(left)); [print("   ", x) for x in left[:60]]
    ver = hashlib.sha256(b"".join(open(f"{D}/{f}", "rb").read() for f in sorted(os.listdir(D)))).hexdigest()[:8]
    h = h.replace("__VER__", ver); m = re.search(r"__[A-Z]+__", h); assert not m, m
    open(f"{OUT}/index.html", "w", encoding="utf-8").write(h)
    for f in os.listdir(f"{AE}/img"): shutil.copyfile(f"{AE}/img/{f}", f"{OUT}/img/{f}")
    json.dump({"name": "Deep Breath", "short_name": "Deep Breath", "description": "Rival views at one table", "lang": "en", "dir": "ltr", "start_url": "/en/", "scope": "/en/", "display": "standalone", "background_color": "#0c111c", "theme_color": "#0c111c",
      "icons": [{"src": "/app/icon-192.png?v=3", "sizes": "192x192", "type": "image/png"}, {"src": "/app/icon-512.png?v=2", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}, open(f"{OUT}/manifest.webmanifest", "w"), ensure_ascii=False)
    open(f"{OUT}/sw.js", "w", encoding="utf-8").write(open(f"{AE}/sw.js", encoding="utf-8").read().replace("__VER__", ver))
    g = open(f"{AE}/llms.txt", encoding="utf-8").read()
    rows = []
    for v in range(1, 11):
        rows.append(f"## Volume {v}: {NAMES[v-1]} ({TOPICS[v-1]})\n")
        for c in [c for c in cat if c["v"] == v]:
            lab = "Opening" if c["key"] == "start" else f"Ending: {c['title']}" if c["key"] == "end" else f"Chapter {int(c['key'][1:])}: {c['title']}"
            rows.append(f"- {lab} — {c['pieces']} pieces — first piece: {c['first']}")
        rows.append("")
    open(f"{OUT}/llms.txt", "w", encoding="utf-8").write(g.replace("{{CONTENTS}}", "\n".join(rows)))
    T = lambda p, x: open(f"{OUT}/text/v01/{p}", "w", encoding="utf-8").write(x)
    import en_extra as X
    T("about.md", "# About the author\n\n" + X.ABOUT + "\n")
    N = {"c%02d" % i: i for i in range(1, 11)}
    T("extras.md", "# More examples, Volume 1\n\nSet aside to keep the main text light. Offer them only when the reader asks.\n\n" + "\n\n".join(f"## Chapter {N[k]}: {x['t']}\n\n{x['x']}\n\nSource: {x['s'] or 'none given'}" for k, L in X.EXTRA.items() for x in L if x["t"] not in ("The bees", "Following", "The motorcycle")) + "\n")
    T("memories.md", "# From the author's memories, Volume 1\n\nShort, playful stories the narrator tells about the author. Offer them only when the reader asks.\n\n" + "\n\n".join(f"## Chapter {N[k]}: {x['t']}\n\n{x['x']}" for k, L in X.EXTRA.items() for x in L if x["t"] in ("The bees", "Following", "The motorcycle")) + "\n")
