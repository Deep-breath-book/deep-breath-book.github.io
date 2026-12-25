# -*- coding: utf-8 -*-
"""صفحه‌های سادهٔ انگلیسی: docs/en/read/<جلد>/<فصل>.html، جفت صفحه‌های فارسی docs/read. build_second.py صدایش می‌زند، پیش از seo.py.

متن از همان فایل‌هایی می‌آید که خود سایت انگلیسی نشان می‌دهد (docs/en/data/book2/vNN.json و sNN.json). رنگ و اندازه‌ها از قالب صفحهٔ فارسی است؛ فقط قلم و جهت فرق دارد.
"""
import glob, html, json, os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
esc = lambda s: html.escape(s, quote=False)
def inl(s):   # همان قاعدهٔ inl در tools/app2/index.html؛ حرف فارسی میان متن نشان زبان می‌گیرد
    s = re.sub(r"\*(.+?)\*", r"\1", re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(s)))
    return re.sub(r"[\u0600-\u06FF\u200c]+", lambda m: f'<span lang="fa">{m[0]}</span>', s)
FONTS = "".join(f'@font-face{{font-family:{n};src:url(/en/img/{f}.woff2) format("woff2");font-weight:{w};font-display:swap}}\n' for n, f, w in (('"EB Garamond"', "garamond", "400 800"), ("Cormorant", "cormorant", "300 700"), ("Inter", "inter", "100 900")))
LTR = """body{font-family:"EB Garamond",Georgia,serif;font-size:19px;line-height:1.62}
.book h1{font-family:Cormorant,Georgia,serif;font-weight:700;line-height:1.15;margin:.15em 0 .7em}
.book h2{font-family:Cormorant,Georgia,serif;font-size:1.5rem;line-height:1.25}.book h3{font-size:1.15rem;line-height:1.35}
.top,.lk,.kicker,.pn,.foot{font-family:Inter,"Segoe UI",sans-serif}.top{gap:1rem}.top span{text-align:end}.kicker{font-size:.9rem}.pn{font-size:.95rem;line-height:1.5}.pn a+a{text-align:end}
.lk{max-width:42rem;margin:.6rem auto 0;padding:0 1.25rem;display:flex;justify-content:space-between;gap:1rem;font-size:.9rem}
.top a{white-space:nowrap}.lk a{position:relative;display:inline-flex;align-items:center;min-height:44px;min-width:44px;font-weight:700}.lk a[lang=fa]{justify-content:flex-end;font-family:Tahoma,sans-serif}
"""
FALK = """.lk{max-width:42rem;margin:.6rem auto 0;padding:0 1.25rem;display:flex;justify-content:space-between;gap:1rem;font-size:.9rem}
.lk a{position:relative;display:inline-flex;align-items:center;min-height:44px;min-width:44px;font-weight:700}.lk a[lang=en]{justify-content:flex-end}.book em{font-style:normal;font-weight:700}
"""   # صفحهٔ فارسی: همان دو پیوند بالای صفحهٔ انگلیسی
def fa_links(D, sid, key, i):
    p = f"{D}/read/{sid}/{key}.html"; t = open(p, encoding="utf-8").read()
    if '<nav class="lk"' in t: return   # ساخت دوباره روی همان docs
    if FALK not in t: t = t.replace("</style>\n</head>", FALK + "</style>\n</head>", 1)
    nav = f'<nav class="lk" aria-label="این فصل در جاهای دیگر"><a href="/#{sid[0]}{int(sid[1:])}-r{i}">در کتاب باز کن</a><a href="/en/read/{sid}/{key}.html" lang="en" hreflang="en">English</a></nav>\n'
    t, k = re.subn(r"(</header>\n)(<main)", lambda m: m[1] + nav + m[2], t, count=1); assert k == 1 and FALK in t, p
    open(p, "w", encoding="utf-8").write(t)
def run(D):
    NAMES = json.loads(re.search(r"^NAMES = (\[.*\])$", open(f"{HERE}/build_en2.py", encoding="utf-8").read(), re.M)[1])
    css = re.findall(r"<style>(.*?)</style>", open(f"{D}/read/v02/c01.html", encoding="utf-8").read(), re.S)[1].replace(FALK, "")
    title2 = {r["book"]: r["book_title"] for r in json.load(open(f"{D}/en/catalog.json", encoding="utf-8")) if "book" in r}
    sids = [os.path.basename(p)[:-5] for d in "vs" for p in sorted(glob.glob(f"{D}/en/data/book2/{d}[0-9][0-9].json"))]
    vols = {s: json.load(open(f"{D}/en/data/book2/{s}.json", encoding="utf-8")) for s in sids}
    seq = {"v": [(s, i) for s in sids if s[0] == "v" for i in range(len(vols[s]))]}   # ده جلد پشت هم‌اند؛ هر کتاب نفس دوم جداست
    seq.update({s: [(s, i) for i in range(len(vols[s]))] for s in sids if s[0] == "s"})
    shutil.rmtree(f"{D}/en/read", ignore_errors=True); n = 0
    for L in seq.values():
        for j, (s, i) in enumerate(L):
            c = vols[s][i]; key = c["k"]; k = int(s[1:])
            assert os.path.exists(f"{D}/read/{s}/{key}.html"), (s, key)   # جفت فارسی
            series, book = ("Deep Breath", f"Volume {k} · {NAMES[k-1]}") if s[0] == "v" else ("Second Wind", title2[s])
            lab = "Opening" if key == "start" else "Ending" if key == "end" else f"Chapter {int(key[1:])}"
            def link(x, f):
                t = vols[x[0]][x[1]]; nm = t["t"] if x[0] == s else f"Volume {int(x[0][1:])}, {t['t']}"
                return f'<a href="/en/read/{x[0]}/{t["k"]}.html">{f % esc(nm)}</a>'
            nav = (link(L[j-1], "← Previous: %s") if j else "<span></span>") + (link(L[j+1], "Next: %s →") if j + 1 < len(L) else "<span></span>")
            assert {t for t, _ in c["b"]} <= {"p", "h2", "h3"}, (s, key)
            body = "\n".join(f"<{t}>{inl(x)}</{t}>" for t, x in c["b"])
            os.makedirs(f"{D}/en/read/{s}", exist_ok=True)
            open(f"{D}/en/read/{s}/{key}.html", "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(c['t'])} — {series}</title>
<meta name="description" content="">
<link rel="alternate" type="text/plain" href="/en/llms.txt" title="Guide for AI assistants">
<style>{FONTS}</style>
<style>{css}{LTR}</style>
</head>
<body>
<header class="top"><a href="/en/">🌬️ {series}</a><span>{esc(book)}</span></header>
<nav class="lk" aria-label="This chapter elsewhere"><a href="/en/#{s[0]}{k}-r{i}">Open in the book</a><a href="/read/{s}/{key}.html" lang="fa" hreflang="fa">فارسی</a></nav>
<main class="book">
<p class="kicker">{lab}</p>
<h1>{inl(c['t'])}</h1>
{body}
<nav class="pn" aria-label="Previous and next chapter">{nav}</nav>
</main>
<footer class="foot"><a href="/en/">Contents</a></footer>
</body>
</html>
"""); n += 1
            fa_links(D, s, key, i)
    print("en read pages", n)
