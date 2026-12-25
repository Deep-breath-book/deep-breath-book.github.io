# -*- coding: utf-8 -*-
"""طرح تازهٔ سایت (کتاب نفیس) را روی خروجی build_all.py می‌گذارد.

usage: python3 tools/build_app2.py <src: v01..v10/*.md> <out: خروجی build_all.py>
می‌سازد: data/book2/{v01..v10,toc,gloss,search,search-v01..v10,sources,about}.json، app/table.webp (و table.jpg برای صفحه‌های مانده در حافظهٔ مرورگر)، صفحهٔ اول و app/index.html.
خوانندهٔ قدیم در app/r.html می‌ماند تا نشانی‌های قبلی کار کنند.
"""
import json, os, re, sys, hashlib, shutil
from seat_rule import seat_idx
SRC, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); A2 = os.path.join(HERE, "app2")
D = f"{OUT}/data/book2"; os.makedirs(D, exist_ok=True)
J = lambda p: json.load(open(p, encoding="utf-8"))
def W(name, o): json.dump(o, open(f"{D}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
flat = lambda s: re.sub(r"\s+", " ", s.replace("*", "")).strip()
seats1 = J(f"{A2}/seats_v01.json")           # خلاصه و نام صندلی‌های جلد ۱ (نوشتهٔ جدا)
# نام کوتاه صندلی‌های جلد ۲ تا ۱۰: {"c01": [["فارسی", "English"], …]}، به ترتیب نگرش‌ها در متن. فصلی که نباشد بی‌نام می‌ماند.
names = {v: J(p) for v in range(2, 11) for p in [f"{A2}/seatnames_v{v:02d}.json"] if os.path.exists(p)}
toc, search, texts = [], [], {}
for v in range(1, 11):
    vv = "v%02d" % v; d = f"{SRC}/{vv}"
    keys = ["start"] + sorted(k[:-3] for k in os.listdir(d) if re.match(r"c\d\d\.md$", k)) + ["end"]
    vol, tv = [], []
    for ci, key in enumerate(keys):
        raw = open(f"{d}/{key}.md", encoding="utf-8").read().replace("\r\n", "\n").strip()
        body = raw.split("\n", 1)[1]
        items = [l.strip() for l in body.split("\n") if l.strip()]
        title, b = None, []
        for l in items:
            m = re.match(r"(#{1,3}) (.*)$", l)
            if m and len(m[1]) == 1 and title is None and not b: title = m[2]; continue
            if m: b.append(["h3" if len(m[1]) == 3 else "h2", m[2]])
            elif re.match(r"[-•] ", l): b.append(["li", l[2:]])
            else: b.append(["p", l])
        t = "آغاز جلد" if key == "start" else title
        mm = re.search(r"\*\*سؤال اصلی همین است: (.+?)\*\*", raw)
        q = mm[1].strip() if mm else next(flat(x[1]) for x in b if x[0] == "p")
        # آغاز هر تکهٔ صدا: اولین بند همان تکه در متن
        parts = J(f"{OUT}/data/{vv}/{key}.json")["parts"]
        a, pos, x = [], 0, []
        for pi, p in enumerate(parts):
            if pi == 0: a.append(0)
            else:
                want = flat(p["b"][0][1])[:60]
                hit = next((i for i in range(pos, len(b)) if flat(b[i][1])[:60] == want or want.startswith(flat(b[i][1])) and len(b[i][1]) > 20), None)
                assert hit is not None, (vv, key, pi, want)
                a.append(hit); pos = hit
            x += [dict(k=i["k"], t=i["t"], x=i["x"], s=i.get("s", "")) for i in (p.get("x") or []) if i["k"] in ("ex", "mem")]
        c = dict(k=key, t=t, q=q, b=b, a=a)
        if x: c["x"] = x
        vol.append(c)
        seats = []
        if key[0] == "c":
            if v == 1: seats = seats1[key]
            else:
                for i in seat_idx(vv, key, b):   # فقط عنوان‌هایی که نگرش‌اند، نه سؤالِ یک بخش
                    sm = ""
                    for tg2, s2 in b[i + 1:]:
                        if tg2 != "p": break
                        if s2.startswith("**") and s2.endswith("**"): sm = flat(s2); break
                    seats.append([b[i][1], sm])
                assert seats and all(z[1] for z in seats), (vv, key, seats)
                nm = names.get(v, {}).get(key)
                if nm:
                    assert len(nm) == len(seats), (vv, key, len(nm), len(seats))
                    seats = [z + [n[0]] for z, n in zip(seats, nm)]
        tv.append([t, q, seats])
        search += [[v, ci, i, flat(s)] for i, (tg, s) in enumerate(b) if tg == "p" and len(s) > 20]
        texts[v, ci] = b
    toc.append(tv); W(vv, vol)
def term(t, ctx):
    """واژه همان است که درست پیش از پرانتز انگلیسی آمده؛ سرِ جمله («به این می‌گویند …»، «به آن …») جزو واژه نیست."""
    t = re.sub(r"^.*(?:می‌گویند|به آن|به این)\s+", "", t)
    assert re.search(r"(?:^|[\s«])" + re.escape(t) + r"»? ?\(", ctx), (t, ctx)
    return t
gloss, lost = [], []
for g in J(f"{A2}/gloss.json"):
    b = texts[g[3], g[4]]; ctx = flat(g[2])
    hit = next((i for i, x in enumerate(b) if ctx in flat(x[1])), None)
    if hit is None: lost.append(g[0]); continue
    gloss.append([term(g[0], ctx)] + g[1:5] + [hit] + g[6:])   # ستون هفتم gloss.json (۱): فقط در جلد خودش خط می‌گیرد («لنگر» جاهای دیگر لنگر کشتی است)
W("toc", toc); W("gloss", gloss); W("search", search); W("sources", J(f"{A2}/sources.json"))
for v in range(1, 11): W(f"search-v{v:02d}", [r for r in search if r[0] == v])   # جست‌وجوی سبک: هر جلد یک فایل. search.json برای صفحه‌های قدیمیِ در حافظه می‌ماند
W("about", dict(about=J(f"{OUT}/data/v01/index.json")["about"]))
import summ_data; summ_data.write(A2, W, toc, 0)   # خلاصهٔ فصل‌ها و «از کجا شروع کنم؟»: sum-vNN.json و start.json
ver = hashlib.sha256(b"".join(open(f"{D}/{f}", "rb").read() for f in sorted(os.listdir(D)))).hexdigest()[:8]
h = open(f"{A2}/index.html", encoding="utf-8").read().replace("__PLAYER__", open(f"{A2}/player.js", encoding="utf-8").read()).replace("__VER__", ver)
assert "__" not in re.sub(r"__proto__", "", h) or not re.search(r"__[A-Z]+__", h)
for f in ("index.html", "app/index.html"): open(f"{OUT}/{f}", "w", encoding="utf-8").write(h)
for t in ("table.webp", "table.jpg"): shutil.copyfile(f"{A2}/{t}", f"{OUT}/app/{t}")   # jpg: فقط برای صفحه‌های کهنهٔ مانده در حافظهٔ مرورگر
shutil.copytree(f"{A2}/img", f"{OUT}/app/img", dirs_exist_ok=True)   # تصویرها، قلم و موسیقی طرح تازه
shutil.copytree(f"{A2}/fonts", f"{OUT}/app/fonts", dirs_exist_ok=True)   # وزیرمتن و نسخ صفحهٔ فارسی، با مجوزشان
p = f"{OUT}/app/manifest.webmanifest"; m = J(p); m["background_color"] = m["theme_color"] = "#0c111c"
for i in m["icons"]: i["src"] = i["src"].split("?")[0] + ("?v=3" if "icon-192" in i["src"] else "?v=2")   # نشان تازه (۲۲ دسامبر)؛ ?v=2 تا نشان قدیمی از حافظهٔ مرورگر نیاید
json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False)
for f in ("sw.js", "app/sw.js"): shutil.copyfile(f"{A2}/sw.js", f"{OUT}/{f}")   # /app/sw.js برای نصب‌های قدیمی
os.makedirs(f"{OUT}/netlify/edge-functions", exist_ok=True); shutil.copyfile(f"{A2}/edge/audio.js", f"{OUT}/netlify/edge-functions/audio.js")
print("book2 ok", ver, "seats", [sum(len(c[2]) for c in t) for t in toc], "search", len(search), "gloss", len(gloss), "lost", lost)
