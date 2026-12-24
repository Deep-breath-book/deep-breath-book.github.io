# -*- coding: utf-8 -*-
"""پیدا شدن و هم‌رسانی: عنوان، شرح، نشانی اصلی، کارت شبکه‌ها، دادهٔ ساختاریافته و sitemap.

آخرین قدم ساخت است و build_second.py خودش صدایش می‌زند (seo.run). همه‌چیز از خود متن و فهرست کتاب می‌آید؛ ادعای تازه‌ای نوشته نمی‌شود.
تاریخ‌های sitemap در tools/lastmod.json است، چون پوشهٔ موقت ساخت گیت ندارد. بعد از عوض کردن متن (و commit): python3 tools/seo.py --dates
"""
import html, json, os, re, subprocess, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
B = "https://deepbreathbook.com"; IMG = {"fa": f"{B}/app/img/share-fa-1.jpg", "en": f"{B}/app/img/share-en-1.jpg"}
AUTHOR = {"fa": {"@type": "Person", "name": "سیامک (سیا)"}, "en": {"@type": "Person", "name": "Siamak (Sia)"}}   # همان نامی که سایت زیر «نوشتهٔ …» نشان می‌دهد
rd = lambda p: open(p, encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
plain = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
def cut(s, n=150):   # تا آخر آخرین کلمه‌ای که جا می‌شود
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(" ،,؛;:.") + "…"
def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"

def read_page(p, url):   # صفحهٔ سادهٔ فارسی (/read/) یا جفت انگلیسی‌اش (/en/read/)
    t = rd(p); sid = p.split("/")[-2]; key = os.path.basename(p)[:-5]; lg = "en" if "/en/read/" in url else "fa"; root = B + ("/en" if lg == "en" else "")
    twin = {"fa": f"{B}/read/{sid}/{key}.html", "en": f"{B}/en/read/{sid}/{key}.html"}
    h1 = plain(re.search(r"<h1>(.*?)</h1>", t, re.S)[1]); head = plain(re.search(r'<header class="top">.*?<span>(.*?)</span></header>', t, re.S)[1])
    body = re.sub(r'<p class="kicker">.*?</p>|<nav.*?</nav>', "", re.search(r"<main.*?</main>", t, re.S)[0], flags=re.S)
    text = " ".join(plain(x) for x in re.findall(r"<p>(.*?)</p>", body, re.S)[:6])
    if lg == "en":
        no = int(sid[1:]); Q = f"“{head}”"
        if sid[0] == "v":
            name = head.split(" · ", 1)[1]; vol = f"Volume {no}"; book = f"{vol}: {name}"; series = {"@type": "BookSeries", "name": "Deep Breath", "url": B + "/en/"}
            title = f"Opening of {book} — Deep Breath" if key == "start" else f"{h1} (ending of {vol}) — Deep Breath, {name}" if key == "end" else f"{h1} — Deep Breath, {book}"
            lead = f"Opening of {vol}, {name}" if key == "start" else h1
        else:
            name = head; series = {"@type": "BookSeries", "name": "Second Wind"}
            title = f"Opening of {Q} — Second Wind" if key == "start" else f"{h1} — Second Wind, {Q}"; lead = f"Opening of {Q}" if key == "start" else h1
        part = {"@type": "Book", "name": name, "position": no}
    elif sid[0] == "v":
        vol, name = head.split(" · ", 1); book = f"{vol}: {name}"; series = {"@type": "BookSeries", "name": "نفس عمیق", "url": B + "/"}
        title = f"آغاز {book} — نفس عمیق" if key == "start" else f"{h1} (پایان {vol}) — نفس عمیق، {name}" if key == "end" else f"{h1} — نفس عمیق، {book}"
        lead = f"آغاز {vol}، {name}" if key == "start" else h1
        part = {"@type": "Book", "name": name, "position": int(sid[1:])}
    else:
        book = head; series = {"@type": "BookSeries", "name": "نفس دوم"}
        title = f"آغاز کتاب «{book}» — نفس دوم" if key == "start" else f"{h1} — نفس دوم، «{book}»"
        lead = f"آغاز کتاب «{book}»" if key == "start" else h1
        part = {"@type": "Book", "name": book, "position": int(sid[1:])}
    sep = " " if lead.rstrip("”")[-1] in "؟!.?" else ": "; desc = cut(lead + sep + text)
    part.update(url=f"{root}/read/{sid}/start.html", inLanguage=lg, author=AUTHOR[lg], isPartOf=series)
    o = {"@context": "https://schema.org", "@type": "Chapter", "name": lead if key == "start" else h1, "headline": h1, "description": desc, "inLanguage": lg, "url": url, "isAccessibleForFree": True, "image": IMG[lg], "author": AUTHOR[lg], "isPartOf": part}
    if key[0] == "c": o["position"] = int(key[1:])
    e = lambda s: html.escape(s, quote=True)
    tags = (f'<link rel="canonical" href="{url}">\n<link rel="alternate" hreflang="fa" href="{twin["fa"]}">\n<link rel="alternate" hreflang="en" href="{twin["en"]}">\n<meta property="og:type" content="article"><meta property="og:site_name" content="{"Deep Breath" if lg == "en" else "نفس عمیق"}"><meta property="og:locale" content="{"en_US" if lg == "en" else "fa_IR"}"><meta property="og:url" content="{url}">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{IMG[lg]}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{IMG[lg]}">\n{ld(o)}\n')
    t, k = re.subn(r"<title>.*?</title>\n<meta name=\"description\" content=\"[^\"]*\">\n", lambda m: f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc)}">\n{tags}', t, count=1, flags=re.S); assert k == 1, p
    wr(p, t); return title, desc

def home(D, lang):
    cat = json.load(open(f"{D}/catalog.json", encoding="utf-8")); U = B + ("/" if lang == "fa" else "/en/")
    if lang == "fa":
        vols = [(v["volume"], v["name"]) for v in cat["volumes"]]; sw = {r["book"]: r["book_title"] for r in cat["second_wind"]}
        link = lambda s: f"{B}/read/{s}/start.html"; N, N2 = "نفس عمیق", "نفس دوم"
    else:
        NAMES = json.loads(re.search(r'^NAMES = (\[.*\])$', rd(f"{HERE}/build_en2.py"), re.M)[1])   # همان فهرست نام جلدها
        vols = list(enumerate(NAMES, 1)); sw = {r["book"]: r["book_title"] for r in json.load(open(f"{D}/en/catalog.json", encoding="utf-8")) if "book" in r}
        link = lambda s: f"{B}/en/read/{s}/start.html"; N, N2 = "Deep Breath", "Second Wind"
    base = {"inLanguage": lang, "author": AUTHOR[lang], "isAccessibleForFree": True}
    ser = lambda i, n, L: {"@type": "BookSeries", "@id": U + "#" + i, "name": n, "url": U, "image": IMG[lang], **base, "hasPart": [{"@type": "Book", "name": x, "position": k, "url": link(s), **base} for s, k, x in L]}
    G = [ser("book", N, [("v%02d" % k, k, x) for k, x in vols]), ser("second", N2, [(s, int(s[1:]), x) for s, x in sorted(sw.items())])]
    if lang == "en":
        for g, i in zip(G, ("book", "second")): g["translationOfWork"] = {"@id": f"{B}/#{i}"}
    s = ld({"@context": "https://schema.org", "@graph": G})
    for f in (("index.html", "app/index.html") if lang == "fa" else ("en/index.html",)):
        t = rd(f"{D}/{f}"); assert t.count("<!--LD-->") == 1, f; wr(f"{D}/{f}", t.replace("<!--LD-->", s))

def pages(D): return ["/", "/en/", "/llms.txt", "/en/llms.txt"] + ["/" + os.path.relpath(p, D) for r in ("read", "en/read") for d in ("v", "s") for s in sorted(glob.glob(f"{D}/{r}/{d}*")) for p in sorted(glob.glob(s + "/*.html"), key=lambda x: (x.endswith("end.html"), not x.endswith("start.html"), x))]
def run(D):
    seen = {}
    for u in pages(D):
        if "/read/" in u:
            r = read_page(D + u, B + u)
            for x in r: assert x not in seen, ("تکراری", u, seen[x], x); seen[x] = u
    home(D, "fa"); home(D, "en")
    L = json.load(open(f"{HERE}/lastmod.json")); miss = [u for u in pages(D) if u not in L]
    if miss: print("lastmod ندارد (python3 tools/seo.py --dates):", miss)
    wr(f"{D}/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{B}{u}</loc>" + (f"<lastmod>{L[u]}</lastmod>" if u in L else "") + "</url>\n" for u in pages(D)) + "</urlset>\n")
    print("seo ok", len(seen) // 2, "read pages,", len(pages(D)), "addresses in sitemap")

def dates():   # آخرین تغییر خود متن (نه قالب صفحه) از گیت
    def d(*p): return subprocess.check_output(["git", "log", "-1", "--format=%cs", "--", *p], cwd=ROOT, text=True).strip()
    o = {}
    for u in pages(f"{ROOT}/docs"):
        m = re.match(r"(/en)?/read/((.)\d\d)/(\w+)\.html", u); en = m and m[1]
        o[u] = d(f"{'src-en' if en else 'docs/text'}/{m[2]}/{m[4]}.md") if m and m[3] == "v" else d(f"src-second/{m[2]}/{'en' if en else 'fa'}/{m[4]}.md") if m else d(*{"/": ["tools/app2"], "/en/": ["tools/app2", "tools/app2_en"], "/llms.txt": ["docs/llms.txt"], "/en/llms.txt": ["docs/en/llms.txt"]}[u])
    json.dump({k: v for k, v in o.items() if v}, open(f"{HERE}/lastmod.json", "w"), indent=0); print(len(o), "dates")
if __name__ == "__main__":
    if sys.argv[1:] == ["--dates"]: dates()
    else: sys.exit(__doc__)
