# -*- coding: utf-8 -*-
"""سایت انگلیسی کامل (متن، داده، راهنمای هوش مصنوعی و طرح) را در docs/en می‌سازد.

usage: python3 tools/build_en2.py
ورودی: src-en/vXX/*.md (متن انگلیسی، بند به بند جفت متن فارسی)، docs/data/book2 (دادهٔ فارسی، برای مرز تکه‌ها)، tools/app2 و tools/app2_en.
بعد از هر build_all.py + build_app2.py + to_github.py باید دوباره اجرا شود، چون docs از نو ساخته می‌شود.
"""
import json, os, re, sys, hashlib, shutil, glob
from seat_rule import seat_idx, seat_sum
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC, FA, OUT = f"{ROOT}/src-en", f"{ROOT}/docs/data/book2", f"{ROOT}/docs/en"
A2, AE = f"{HERE}/app2", f"{HERE}/app2_en"
sys.path.insert(0, AE)
BASE = "https://deepbreathbook.com/en"
NAMES = ["Inhale", "Three Lenses", "The Black Box", "The Depths Within", "The Red Line", "Exhale", "The Human Hive", "The Chess of Power", "Give and Take", "A Speck in the Galaxy"]
TOPICS = ["foundations: how to think", "science, history and philosophy as ways of knowing", "my own mind", "God and the religions; where I came from and where I am going", "ethics and meaning", "women, men and family", "society", "politics and greater Iran", "economics", "nature"]
J = lambda p: json.load(open(p, encoding="utf-8"))
flat = lambda s: re.sub(r"\s+", " ", s.replace("*", "")).strip()
keep = {}
if os.path.isdir(OUT): shutil.rmtree(OUT)
D = f"{OUT}/data/book2"; os.makedirs(D); os.makedirs(f"{OUT}/img")
def W(name, o): json.dump(o, open(f"{D}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
def T(path, s):
    os.makedirs(os.path.dirname(f"{OUT}/{path}"), exist_ok=True); open(f"{OUT}/{path}", "w", encoding="utf-8").write(s)
def parse(path):
    raw = [l.strip() for l in open(path, encoding="utf-8").read().split("\n") if l.strip()]
    b = []
    for l in raw[1:]:
        m = re.match(r"(#{2,3}) (.*)$", l)
        b.append(["h3" if len(m[1]) == 3 else "h2", m[2]] if m else ["li", l[2:]] if re.match(r"[-•] ", l) else ["p", l])
    return raw[0][2:], b
MD = {"h2": "## ", "h3": "### ", "li": "- "}
md = lambda bs: "\n\n".join(MD.get(k, "") + t for k, t in bs)
import en_extra as X   # نوشته‌های جدای جلد ۱، دربارهٔ نویسنده، منبع‌ها
LINE = "─" * 16
toc, search, texts, cat = [], [], {}, []
for v in range(1, 11):
    vv = "v%02d" % v; fa = J(f"{FA}/{vv}.json"); vol, tv, rows = [], [], []
    for ci, f in enumerate(fa):
        key = f["k"]; t, b = parse(f"{SRC}/{vv}/{key}.md")
        assert len(b) == len(f["b"]) and all(x[0] == y[0] for x, y in zip(b, f["b"])), (vv, key)
        full = md(b)
        m = re.search(r"\*\*This is the main question: ?(.+?)\*\*", full, re.S)
        if key[0] == "c": assert m, (vv, key)
        q = flat(m[1]) if m else next(flat(x[1]) for x in b if x[0] == "p")
        q = q[0].upper() + q[1:]
        c = dict(k=key, t=t, q=q, b=b, a=f["a"])
        if f.get("x"): c["x"] = [dict(k=x["k"], **X.EXTRA[key][i]) for i, x in enumerate(f["x"])]
        vol.append(c); seats = []
        if key[0] == "c":
            idx = seat_idx(vv, key, f["b"])   # همان قاعدهٔ فارسی، روی بندهای فارسی
            for k, i in enumerate(idx):
                if v > 1: seats.append([b[i][1], seat_sum(vv, key, k, f["b"], i, b)]); continue   # جلد ۱: نخستین جملهٔ پررنگ، جفت نوشتهٔ seats_v01.json
                near = []
                for tg, s in b[i + 1:]:
                    if tg != "p": break
                    near.append(s)
                sm = next((flat(z) for s in near[:4] for z in re.findall(r"\*\*(.+?)\*\*", s)), flat(near[0]))
                seats.append([b[i][1], sm])
            if v == 1:
                L = X.SEATS1[key]; assert len(L) == len(seats), (key, [s[0] for s in seats])
                seats = [s + [l] for s, l in zip(seats, L)]
            elif os.path.exists(f"{A2}/seatnames_{vv}.json"):   # جلد ۲ تا ۱۰: همان فایل نام‌های فارسی، ستون دوم
                L = J(f"{A2}/seatnames_{vv}.json").get(key)
                if L:
                    assert len(L) == len(seats), (vv, key, len(L), len(seats))
                    seats = [s + [l[1]] for s, l in zip(seats, L)]
        tv.append([t, q, seats])
        search += [[v, ci, i, flat(s)] for i, (tg, s) in enumerate(b) if tg == "p" and len(s) > 20]
        texts[v, ci] = b
        # متن ساده، تکه به تکه، برای هوش مصنوعی و صدا
        lab = "Opening" if key == "start" else "Ending" if key == "end" else f"Chapter {int(key[1:])}: {t}"
        a = f["a"] + [len(b)]; n = len(f["a"])
        T(f"text/{vv}/{key}.md", f"# Deep Breath, Volume {v} ({NAMES[v-1]}), {lab}\n\n# {t}\n\n{full}\n")
        for k in range(n):
            head = f"[Host guide · these lines are not book text] Signature of this piece: 🌬️ Deep Breath · Volume {v} ({NAMES[v-1]}) · {lab} · piece {k+1} of {n}"
            seg = md(b[a[k]:a[k+1]])
            if k == 0: seg = f"# {t}\n\n{seg}"
            nx = (f"{BASE}/text/{vv}/{key}/p{k+2:02d}.md" if k + 1 < n else f"{BASE}/text/{vv}/{fa[ci+1]['k']}/p01.md" if ci + 1 < len(fa) else f"{BASE}/text/v{v+1:02d}/start/p01.md" if v < 10 else "")
            tail = f"[Host guide · not book text] Next piece: {nx}" if nx else "[Host guide · not book text] This was the last piece of the ten volumes."
            T(f"text/{vv}/{key}/p{k+1:02d}.md", f"{head}\n{LINE}\n📖 Book text (word for word):\n\n{seg}\n\n{LINE}\n{tail}\n")
        rows.append((lab, n, key)); cat.append(dict(v=v, key=key, title=t, pieces=n, first=f"{BASE}/text/{vv}/{key}/p01.md", full=f"{BASE}/text/{vv}/{key}.md", html=f"{BASE}/read/{vv}/{key}.html"))
    toc.append(tv); W(vv, vol)
    T(f"text/{vv}/index.md", f"# Deep Breath, Volume {v}: {NAMES[v-1]}. Contents and file addresses\n\n[Host guide] Subject: {TOPICS[v-1]}. Later pieces follow the same pattern: p02.md, p03.md and so on. Full hosting guide: {BASE}/llms.txt\n\n" +
      "\n".join(f"- {l}: {n} pieces. First piece: {BASE}/text/{vv}/{k}/p01.md . Full file: {BASE}/text/{vv}/{k}.md" for l, n, k in rows) + "\n")
gloss, lost = [], []
for g in J(f"{FA}/gloss.json"):
    s = texts[g[3], g[4]][g[5]][1]; m = re.search(re.escape(g[1]), s, re.I)
    if not m: lost.append(g[1]); continue
    sn = next((z for z in re.split(r"(?<=[.?!])[\"”]?\s+(?=[A-Z\"“])", flat(s)) if m[0].lower() in z.lower()), flat(s)); gloss.append([m[0], g[0], sn, *g[3:6]])
W("toc", toc); W("gloss", gloss); W("search", search); [W(f"search-v{v:02d}", [r for r in search if r[0] == v]) for v in range(1, 11)]; W("sources", X.sources(J(f"{FA}/sources.json"))); W("about", dict(about=X.ABOUT))
import summ_data; summ_data.write(A2, W, toc, 1)   # خلاصهٔ فصل‌ها و راهنمای شروع، ستون انگلیسی
T("catalog.json", json.dumps(cat, ensure_ascii=False))
print("text ok", sum(c["pieces"] for c in cat), "pieces; gloss", len(gloss), "lost", lost, "seats", [sum(len(c[2]) for c in t) for t in toc])
# نقشهٔ سایت فارسی (که to_github از نو ساخته) دو نشانی انگلیسی را هم دارد
p = f"{ROOT}/docs/sitemap.xml"; x = open(p, encoding="utf-8").read(); u = "".join(f"<url><loc>{BASE}{z}</loc></url>\n" for z in ("/", "/llms.txt"))
if u not in x: assert "</urlset>" in x; open(p, "w", encoding="utf-8").write(x.replace("</urlset>", u + "</urlset>"))
if os.path.exists(f"{AE}/page.py"):
    import page; page.build(A2, AE, OUT, D, NAMES, TOPICS, toc, cat, BASE)
