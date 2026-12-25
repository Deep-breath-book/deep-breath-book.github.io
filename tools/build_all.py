# -*- coding: utf-8 -*-
"""Build the full 10-volume Nafas Amigh site.

usage: python3 build_all.py <src: folder with v01..v10/*.md> <base site: netlify-original> <out>

Volume 1 files (text chunks with extras, about, read pages, data) are taken from the
base site as they are; only its last chunk gets a link to volume 2. Volumes 2-10 are
built from the source texts with the same chunking rule as the original build.py.
"""
import os, re, sys, json, shutil, html

SRC, BASESITE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
BASE = "https://nafas-amigh.netlify.app"
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
fa = lambda n: str(n).translate(FA)
wc = lambda s: len(s.split())
SEP = "────────────────"
TOPIC = {1: "پایه‌ها (خودشناسی، نگرش، احساس و منطق، دانستن، کلمه‌ها، استدلال)", 2: "علم، تاریخ، باستان‌شناسی",
         3: "ذهن و روان", 4: "خدا و دین", 5: "اخلاق", 6: "زن و مرد، رابطه", 7: "جامعه و هویت",
         8: "سیاست", 9: "اقتصاد", 10: "جهان و حیات"}

if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(BASESITE, OUT)

# ---------- load all volumes ----------
vols = {}
for v in range(1, 11):
    d = os.path.join(SRC, "v%02d" % v)
    keys = ["start"] + sorted(k[:-3] for k in os.listdir(d) if re.match(r"c\d\d\.md$", k)) + ["end"]
    units = []
    for key in keys:
        raw = open(os.path.join(d, key + ".md"), encoding="utf-8").read().replace("\r\n", "\n").strip() + "\n"
        first = raw.split("\n", 1)[0]
        m = re.match(r"# نفس عمیق — جلد (\S+) \((.+?)\) — (.*)$", first)
        assert m and int(m.group(1).translate(EN)) == v, (v, key, first)
        vname = m.group(2).strip()
        label = m.group(3).strip()
        title = label.split(": ", 1)[1] if ": " in label else label
        body = raw.split("\n", 1)[1].strip()
        blocks = [b.strip() for b in re.split(r"\n\s*\n", body) if b.strip()]
        num = 0 if key == "start" else 99 if key == "end" else int(key[1:])
        units.append(dict(key=key, num=num, label=label, title=title, raw=raw, blocks=blocks))
    if v == 1: vname = "دَم"
    vols[v] = dict(v=v, name=vname, units=units)


def split_parts(blocks):  # same rule as the original build.py
    parts, cur, n = [], [], 0
    for b in blocks:
        w = wc(b); is_h = b.startswith("#")
        only_heads = all(x.startswith("#") for x in cur)
        if cur and not only_heads:
            if (is_h and n >= 330) or (n + w > 720 and n >= 300):
                parts.append(cur); cur, n = [], 0
        cur.append(b); n += w
    if cur: parts.append(cur)
    for i in range(len(parts) - 1):
        while parts[i] and parts[i][-1].startswith("#"):
            parts[i + 1].insert(0, parts[i].pop())
    parts = [p for p in parts if p]
    if len(parts) > 1 and sum(wc(b) for b in parts[-1]) < 170:
        parts[-2].extend(parts.pop())
    return parts


def vdir(v): return "v%02d" % v
def purl(v, key, i): return f"{BASE}/text/{vdir(v)}/{key}/p{i+1:02d}.md"


for v, V in vols.items():
    for u in V["units"]:
        if v == 1:
            u["n"] = len(json.load(open(f"{OUT}/data/v01/{u['key']}.json", encoding="utf-8"))["parts"])
        else:
            u["parts"] = split_parts(u["blocks"])
            assert [b for p in u["parts"] for b in p] == u["blocks"], (v, u["key"])
            u["n"] = len(u["parts"])
        mm = re.search(r"\*\*سؤال اصلی همین است: (.+?)\*\*", u["raw"])
        u["teaser"] = mm.group(1).strip() if mm else ("پیش از شروع، یک نفس عمیق." if u["key"] == "start" else "ابزارهای این جلد، یک‌جا.")

# ---------- text chunks for volumes 2..10 ----------
for v in range(2, 11):
    V = vols[v]
    order = [(u, i) for u in V["units"] for i in range(u["n"])]
    for idx, (u, i) in enumerate(order):
        sig = f"🌬️ نفس عمیق · جلد {fa(v)} ({V['name']}) · {u['label']} · تکهٔ {fa(i+1)} از {fa(u['n'])}"
        out = [f"[راهنمای میزبان · این چند خط متن کتاب نیست] امضای این تکه: {sig}", SEP, "📖 متن کتاب (عیناً):", ""]
        out.append("\n\n".join(u["parts"][i]))
        out += ["", SEP]
        if idx + 1 < len(order):
            nu, ni = order[idx + 1]
            if nu is u:
                out.append(f"[راهنمای میزبان · متن کتاب نیست] تکهٔ بعد: {purl(v, nu['key'], ni)}")
            else:
                out.append(f"[راهنمای میزبان · متن کتاب نیست] این آخرین تکهٔ «{u['label']}» بود. بعدی «{nu['label']}» است: {purl(v, nu['key'], ni)}")
        elif v < 10:
            out.append(f"[راهنمای میزبان · متن کتاب نیست] این آخرین تکهٔ جلد {fa(v)} ({V['name']}) بود. جلد بعد «جلد {fa(v+1)}: {vols[v+1]['name']}» است و از اینجا شروع می‌شود: {purl(v+1, 'start', 0)} — به خواننده تبریک بگو، نشانک بده، و بپرس ادامه بدهد یا مکث کند. اگر خواست، پیام بازخورد برای نویسنده بساز.")
        else:
            out.append("[راهنمای میزبان · متن کتاب نیست] این آخرین تکهٔ آخرین جلد بود. کتاب «نفس عمیق» همین‌جا تمام می‌شود. به خواننده تبریک بگو، و اگر خواست پیام بازخورد برای نویسنده بساز.")
        d = f"{OUT}/text/{vdir(v)}/{u['key']}"; os.makedirs(d, exist_ok=True)
        open(f"{d}/p{i+1:02d}.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    for u in V["units"]:
        open(f"{OUT}/text/{vdir(v)}/{u['key']}.md", "w", encoding="utf-8").write(u["raw"])

# volume 1: last chunk now points to volume 2
lastp = f"{OUT}/text/v01/end/p{vols[1]['units'][-1]['n']:02d}.md"
t = open(lastp, encoding="utf-8").read()
old = "این آخرین تکهٔ جلد ۱ بود. جلدهای بعد هنوز منتشر نشده‌اند. به خواننده تبریک بگو، نشانک بده، و اگر خواست پیام بازخورد برای نویسنده بساز."
assert old in t
t = t.replace(old, f"این آخرین تکهٔ جلد ۱ (دَم) بود. جلد بعد «جلد ۲: {vols[2]['name']}» است و از اینجا شروع می‌شود: {purl(2, 'start', 0)} — به خواننده تبریک بگو، نشانک بده، و بپرس ادامه بدهد یا مکث کند. اگر خواست، پیام بازخورد برای نویسنده بساز.")
open(lastp, "w", encoding="utf-8").write(t)

# per-volume index files for AI hosts
for v, V in vols.items():
    L = [f"# نفس عمیق — جلد {fa(v)}: {V['name']} — فهرست و نشانی فایل‌ها", "",
         f"[راهنمای میزبان] موضوع این جلد: {TOPIC[v]}. هر ردیف: اسم، تعداد تکه‌ها، نشانی تکهٔ اول، و فایل کامل (فقط اگر تکه باز نشد). تکه‌های بعد همان الگو را دارند: p02.md، p03.md و همین‌طور تا آخر. راهنمای کامل میزبانی: {BASE}/llms.txt", ""]
    for u in V["units"]:
        L.append(f"- {u['label']} — {fa(u['n'])} تکه — تکهٔ اول: {purl(v, u['key'], 0)} — فایل کامل: {BASE}/text/{vdir(v)}/{u['key']}.md")
    open(f"{OUT}/text/{vdir(v)}/index.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

# ---------- reader data ----------
def tag(b):
    m = re.match(r"(#{1,3}) (.*)$", b, re.S)
    return ["h%d" % len(m.group(1)), m.group(2)] if m else ["p", b]

idx1 = json.load(open(f"{OUT}/data/v01/index.json", encoding="utf-8"))
P_FA, P_EN = idx1["p_fa"], idx1["p_en"]
for v in range(2, 11):
    V = vols[v]; os.makedirs(f"{OUT}/data/{vdir(v)}", exist_ok=True)
    chs = [u for u in V["units"] if u["key"].startswith("c")]
    meta = []
    for u in V["units"]:
        hue = 168 if u["key"] == "start" else 150 if u["key"] == "end" else (28 + (u["num"] - 1) * 137 + v * 11) % 360
        meta.append(dict(key=u["key"], num=u["num"], label=u["label"], title=u["title"], teaser=u["teaser"],
                         n=u["n"], min=max(1, round(wc(u["raw"]) / 150)), hue=hue))
        parts = [dict(b=[tag(b) for b in p], x=[], u=purl(v, u["key"], i)) for i, p in enumerate(u["parts"])]
        json.dump(dict(key=u["key"], label=u["label"], title=u["title"], parts=parts),
                  open(f"{OUT}/data/{vdir(v)}/{u['key']}.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(dict(base=BASE, volume=v, name=V["name"], p_fa=P_FA, p_en=P_EN, units=meta),
              open(f"{OUT}/data/{vdir(v)}/index.json", "w", encoding="utf-8"), ensure_ascii=False)
for m in idx1["units"]:  # keep end/start teasers of v01 as they are; record numbering for v01 end
    if m["key"] == "end" and m.get("num", 0) != 99: pass
book = dict(base=BASE, p_fa=P_FA, p_en=P_EN, volumes=[dict(v=v, name=V["name"], topic=TOPIC[v],
            chapters=sum(1 for u in V["units"] if u["key"].startswith("c")),
            parts=sum(u["n"] for u in V["units"])) for v, V in vols.items()])
json.dump(book, open(f"{OUT}/data/book.json", "w", encoding="utf-8"), ensure_ascii=False)

# ---------- catalog ----------
cat = json.load(open(f"{OUT}/catalog.json", encoding="utf-8"))
v1 = cat["volumes"][0]
cat["volumes"] = [v1]
for v in range(2, 11):
    V = vols[v]
    cat["volumes"].append(dict(volume=v, name=V["name"], ready=True, index=f"{BASE}/text/{vdir(v)}/index.md", units=[
        dict(key=u["key"], label=u["label"], title=u["title"], words=wc(u["raw"]),
             full=f"{BASE}/text/{vdir(v)}/{u['key']}.md", html=f"{BASE}/read/{vdir(v)}/{u['key']}.html",
             parts=[purl(v, u["key"], i) for i in range(u["n"])]) for u in V["units"]]))
v1["index"] = f"{BASE}/text/v01/index.md"
cat["status"] = "منتشر شده"
json.dump(cat, open(f"{OUT}/catalog.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- llms.txt ----------
ll = open(f"{OUT}/llms.txt", encoding="utf-8").read()
def rep(a, b):
    global ll
    assert a in ll, a[:60]
    ll = ll.replace(a, b)
rep("Volume 1 is complete. Volumes 2 to 10 are not published yet. Tell the reader this once, briefly.",
    "All 10 volumes are published.")
rep("۴. یک بار بگو این نسخهٔ آزمایشی است و فعلاً جلد ۱ آماده است.", "۴. هر ده جلد آماده است.")
rep("Status: test edition (نسخهٔ آزمایشی), written", "Status: written")
rep("بگو آن جلد هنوز منتشر نشده و فعلاً فقط جلد ۱ آماده است.", "بگو جای کاملش کدام جلد است و اگر خواست، همان‌جا را باز کن (فهرست هر جلد پایین آمده).")
for v in range(2, 11):
    ll = re.sub(r"(- جلد %s — [^\n]*?) ⏳" % re.escape(fa(v)), r"\1 ✅ آماده", ll)
assert "⏳" not in ll.split("## فهرست جلد ۱")[0]
rep("ده جلد در برنامه است:", "ده جلد، همه آماده:")
head, _, tail = ll.partition("## فهرست جلد ۱ و نشانی فایل‌ها")
tail_lines = tail.split("\n")
sec = ["## فهرست همهٔ جلدها", "",
       f"برای شروع از اول کتاب، این را باز کن: {purl(1, 'start', 0)}", "",
       "هر جلد یک فایل فهرست دارد، با اسم همهٔ فصل‌ها، تعداد تکه‌ها و نشانی تکهٔ اول هر کدام. وقتی خواننده جلد یا فصلی را خواست، اول فهرست همان جلد را باز کن. آخرین تکهٔ هر جلد هم نشانی آغاز جلد بعد را دارد.", ""]
for v, V in vols.items():
    nch = sum(1 for u in V["units"] if u["key"].startswith("c"))
    sec.append(f"- جلد {fa(v)} — {V['name']} ({TOPIC[v]}) — {fa(nch)} فصل — آغاز جلد: {purl(v, 'start', 0)} — فهرست جلد: {BASE}/text/{vdir(v)}/index.md")
sec += ["", "## فهرست جلد ۱ و نشانی فایل‌ها"]
ll = head + "\n".join(sec) + "\n".join(tail_lines)
open(f"{OUT}/llms.txt", "w", encoding="utf-8").write(ll)

# ---------- simple read pages ----------
tpl = open(f"{OUT}/read/v01/c01.html", encoding="utf-8").read()
HEAD = tpl.split("<body>")[0] + "<body>\n"
def inline(s):
    s = html.escape(s, quote=False)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s))
def md2html(blocks):
    o = []
    for b in blocks:
        m = re.match(r"(#{1,3}) (.*)$", b, re.S)
        if m: lvl = len(m.group(1)) + 1; o.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
        else: o.append("<p>" + inline(b).replace("\n", "<br>") + "</p>")
    return "\n".join(o)
seq = [(v, u) for v in range(1, 11) for u in vols[v]["units"]]
for k, (v, u) in enumerate(seq):
    if v == 1:   # برچسب قدیم «نسخهٔ آزمایشی» در همهٔ صفحه‌های جلد ۱ در netlify-original مانده
        p = f"{OUT}/read/v01/{u['key']}.html"; t = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(t.replace('<footer class="foot">نسخهٔ آزمایشی · ', '<footer class="foot">'))
        if u["key"] != "end": continue
    prev = seq[k - 1] if k else None; nxt = seq[k + 1] if k + 1 < len(seq) else None
    def lk(x, arrow_next):
        xv, xu = x
        nm = xu["title"] if xv == v else f"جلد {fa(xv)}، {xu['title']}"
        return (f"<a href='/read/{vdir(xv)}/{xu['key']}.html'>بعدی: {html.escape(nm)} ←</a>" if arrow_next
                else f"<a href='/read/{vdir(xv)}/{xu['key']}.html'>→ قبلی: {html.escape(nm)}</a>")
    nav = '<nav class="pn">' + (lk(nxt, True) if nxt else "<span></span>") + (lk(prev, False) if prev else "<span></span>") + "</nav>"
    if v == 1:  # only refresh the nav of volume 1's last page
        p = f"{OUT}/read/v01/end.html"; t = open(p, encoding="utf-8").read()
        t = re.sub(r'<nav class="pn">.*?</nav>', nav, t, flags=re.S); open(p, "w", encoding="utf-8").write(t)
        continue
    body = f"""<header class="top"><a href="/">🌬️ نفس عمیق</a><span>جلد {fa(v)} · {html.escape(vols[v]['name'])}</span></header>
<main class="book">
<p class="kicker">{html.escape(u['label'].split(':')[0])}</p>
{md2html(u['blocks'])}
{nav}
</main>
<footer class="foot"><a href="/">فهرست</a></footer>
</body>
</html>
"""
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(u['title'])} — نفس عمیق</title>", HEAD)
    os.makedirs(f"{OUT}/read/{vdir(v)}", exist_ok=True)
    open(f"{OUT}/read/{vdir(v)}/{u['key']}.html", "w", encoding="utf-8").write(head + body)

# ---------- sitemap, headers ----------
urls = [f"{BASE}/", f"{BASE}/llms.txt"] + [f"{BASE}/read/{vdir(v)}/{u['key']}.html" for v, u in seq]
open(f"{OUT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{x}</loc></url>\n" for x in urls) + "</urlset>\n")
open(f"{OUT}/_headers", "w").write("""/*
  Access-Control-Allow-Origin: *
  X-Content-Type-Options: nosniff
/llms.txt
  Content-Type: text/plain; charset=utf-8
  Cache-Control: public, max-age=300
/text/*
  Content-Type: text/plain; charset=utf-8
  Cache-Control: public, max-age=300
/catalog.json
  Content-Type: application/json; charset=utf-8
  Cache-Control: public, max-age=300
/data/*
  Cache-Control: public, max-age=300
""")

for v, V in vols.items():
    print("v%02d" % v, V["name"], "units", len(V["units"]), "parts", sum(u["n"] for u in V["units"]))
print("total parts", sum(u["n"] for V in vols.values() for u in V["units"]))

# ---------- app files (multi-volume versions) ----------
APPSRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app")
for f in os.listdir(APPSRC):
    shutil.copyfile(os.path.join(APPSRC, f), f"{OUT}/app/{f}")
shutil.copyfile(f"{OUT}/app/index.html", f"{OUT}/index.html")

# ---------- قلم‌ها: از خود سایت (/app/fonts/)، نه از jsdelivr. فایل‌ها را build_app2.py می‌گذارد ----------
OLDF = re.compile(r'<link rel="preconnect" href="https://cdn\.jsdelivr\.net">\n<link href="https://cdn\.jsdelivr\.net/npm/vazirmatn[^>]*>\n')
face = lambda w: f'@font-face{{font-family:Vazirmatn;src:url(/app/fonts/vazirmatn-{w}.woff2) format("woff2");font-weight:{w};font-display:swap}}\n'
for d, _, fs in os.walk(OUT):
    for f in fs:
        if not f.endswith(".html"): continue
        p = os.path.join(d, f); t = open(p, encoding="utf-8").read()
        ws = (400, 700, 800, 900) if os.path.relpath(p, OUT).startswith("app") else (400, 700, 800)   # خوانندهٔ قدیم وزن ۹۰۰ هم دارد
        t, k = OLDF.subn("<style>" + "".join(map(face, ws)) + "</style>\n", t); assert k == 1 and "jsdelivr" not in t, p
        t = re.sub(r"""(href=(['"]))(/read/v\d\d/\w+)\2""", lambda m: m[1] + m[3] + (".html" if os.path.exists(f"{OUT}{m[3]}.html") else "") + m[2], t)   # جلد ۱ در netlify-original: پیوندها با .html، تا به مسیریابی میزبان وابسته نباشند
        if os.path.relpath(p, OUT).startswith("read"):   # عنوان فصل h1 و زیرعنوان‌ها h2 و h3 (شکلشان همان می‌ماند)؛ جای لمس پیوندهای کوچک ۴۴ پیکسل
            up = lambda m: m[1] + str(int(m[2]) - 1) + m[3]
            t = re.sub(r"(\.book h)([234])(\{)", up, t)
            t = re.sub(r'<main class="book">.*?</main>', lambda m: re.sub(r"(</?h)([234])(>)", up, m[0]), t, flags=re.S)
            t = t.replace("</style>\n</head>", ".top a,.foot a{position:relative}.top a::after,.foot a::after{content:\"\";position:absolute;inset:-14px -6px}\n</style>\n</head>").replace('<nav class="pn">', '<nav class="pn" aria-label="فصل بعد و قبل">')
            a, b = t.split("<h1>", 1); t = a + "<h1>" + re.sub(r"<h1>(.*?)</h1>", r'<h2 class="t">\1</h2>', b)   # پایان جلد سه عنوان بزرگ دارد: اولی h1، بقیه h2 با همان شکل
            t = t.replace(".book h1{", ".book h1,.book h2.t{").replace("inset:-14px -6px}\n", "inset:-14px -6px}\n.book h2.t{padding-top:0;border-top:0}\n")
            assert t.count("<h1>") == 1 and "inset:-14px" in t, p
        open(p, "w", encoding="utf-8").write(t)
