"""ساخت قاعده‌های هم‌نگاره‌ها (کلمه‌های هم‌شکل) برای lexicon.tsv از روی تصمیم‌های decisions.py.

اجرا:  python3 tools/tts/lexdev/build_rules.py
کار:   برای هر هم‌نگاره همهٔ جاهایش را در متن کتاب پیدا می‌کند، خوانش هر جا را از decisions.py می‌گیرد،
       و کوتاه‌ترین عبارتی را می‌سازد که فقط همان خوانش را بگیرد. خروجی:
       tools/tts/lexicon.tsv (سرآغاز + classA.tsv + قاعده‌های ساخته‌شده) و tools/tts/homographs.tsv.
"""
import re, sys, pathlib, collections
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import make_audio as M

LET, EDGE = M.LET, M.EDGE
P = [(pid, M.book_text(f.read_text(encoding="utf-8"))) for vol, pid, f in M.pieces([])]
D = {}
PUN = r"】(?:[.،؛؟!»:…]| و (?!زن)| که | یا نمرد)"
OPT = {}
exec((HERE / "decisions.py").read_text(encoding="utf-8"))
for _w in OPT:                      # در فهرست اصلی پیش‌فرض ندارند؛ فقط خوانش‌های دیگرشان قاعده می‌گیرد
    assert D[_w][0] == OPT[_w]; D[_w] = (None, D[_w][1])

def occs(word):
    pat = re.compile(f"(?<![{LET}])" + re.escape(word) + f"(?![{LET}])")
    return [(pi, m.start(), m.end()) for pi, (pid, t) in enumerate(P) for m in pat.finditer(t)]

def classify(word):
    default, rules = D[word]
    crules = [(r, re.compile(x)) for r, x in rules]
    out = []
    for pi, s, e in occs(word):
        t = P[pi][1]
        line = t[max(0, s-30):s].replace("\n", "⏎") + "【" + word + "】" + t[e:e+30].replace("\n", "⏎")
        rd = default
        for r, c in crules:
            if c.search(line): rd = r; break
        out.append((pi, s, e, rd))
    return out

DEC = {}                      # (piece, start) -> (word, reading)
BYW = collections.defaultdict(list)
for w in D:
    for pi, s, e, rd in classify(w):
        DEC[(pi, s)] = (w, e, rd); BYW[w].append((pi, s, e, rd))

TOK = re.compile(r"\S+")
PUNCT = "«»\"'()[]‹›.،؛:؟!…"
def tokens_around(pi, s, e):
    """توکن‌های همان خط، و شمارهٔ توکنی که این جا در آن است."""
    t = P[pi][1]
    ls = t.rfind("\n", 0, s) + 1; le = t.find("\n", e); le = len(t) if le < 0 else le
    toks = [(ls + m.start(), ls + m.end()) for m in TOK.finditer(t[ls:le])]
    k = next(i for i, (a, b) in enumerate(toks) if a <= s and e <= b)
    return toks, k

def trim(t, a, b, left=True, right=True):
    while left and a < b and t[a] in PUNCT: a += 1
    while right and b > a and t[b-1] in PUNCT: b -= 1
    return a, b

def windows(pi, s, e):
    t = P[pi][1]; toks, k = tokens_around(pi, s, e)
    def span(i, j, keep_right=False):
        if i < 0 or j >= len(toks): return None
        a, b = toks[i][0], toks[j][1]
        a, b = trim(t, a, b, True, not keep_right)
        if keep_right:      # فقط نشانهٔ چسبیده به خود کلمه بماند، نه گیومهٔ بعدش
            b = toks[j][0] + len(t[toks[j][0]:toks[j][1]].rstrip("«»\"'()[]‹›"))
        return (a, b) if a <= s and e <= b else None
    ta, tb = trim(t, *toks[k])
    cands = []
    if (ta, tb) != (s, e): cands.append((ta, tb))                    # خود کلمهٔ مرکب (می‌مرد)
    for i, j, kr in [(k-1, k, False), (k, k+1, False), (k-1, k, True), (k, k, True), (k-1, k+1, False), (k-2, k, False),
                     (k, k+2, False), (k-2, k, True), (k-2, k+1, False), (k-1, k+2, False), (k-3, k, False), (k-3, k, True), (k-3, k+1, False), (k-2, k+2, False)]:
        sp = span(i, j, kr)
        if sp and sp not in cands and sp != (s, e): cands.append(sp)
    return cands

def edged(key): return re.compile(M._edged(key))
_mcache = {}
def matches(key):
    if key not in _mcache:
        r = edged(key); _mcache[key] = [(pi, m.start()) for pi, (pid, t) in enumerate(P) for m in r.finditer(t)]
    return _mcache[key]

def readings_in(pi, a, b):
    """خوانش تصمیم‌گرفته‌شدهٔ هر هم‌نگاره در این تکه از متن، با جای نسبی."""
    out = []
    for w in D:
        for m in re.finditer(f"(?<![{LET}])" + re.escape(w) + f"(?![{LET}])", P[pi][1][max(0, a-1):b+1]):
            st = max(0, a-1) + m.start()
            if st >= a and st + len(w) <= b and (pi, st) in DEC:
                out.append((st - a, w, DEC[(pi, st)][2]))
    return sorted(out)

def replacement(key, rds):
    out, last = "", 0
    for off, w, rd in rds:
        out += key[last:off] + (rd if rd else w); last = off + len(w)
    return out + key[last:]

# 1) پیش‌فرض هر کلمه: «|» معمولی، یا «||» (سخت) اگر جایی با نیم‌فاصله باید دست‌نخورده بماند
default_rules, need = [], []       # need: جاهایی که قاعدهٔ بافتی می‌خواهند
STRICT = {}
for w, (default, _) in D.items():
    lst = BYW[w]
    strict = default is not None and any(rd is None for *_, rd in lst)
    STRICT[w] = strict
    if default is not None:
        default_rules.append((("||" if strict else "|") + w, default))
    for pi, s, e, rd in lst:
        t = P[pi][1]
        glued = t[s-1:s] == "\u200c" or t[e:e+1] == "\u200c"
        if default is None:
            if rd is not None: need.append((w, pi, s, e, rd))
        elif strict:
            if glued and rd is not None: need.append((w, pi, s, e, rd))
            elif not glued and rd != default:
                if rd is None: raise SystemExit(f"«{w}» بی‌نیم‌فاصله باید دست‌نخورده بماند ولی پیش‌فرض دارد: {P[pi][0]}")
                need.append((w, pi, s, e, rd))
        elif rd != default: need.append((w, pi, s, e, rd))

# 2) برای هر جا کوتاه‌ترین عبارتِ بی‌خطر
ctx = {}                      # key -> replacement
unresolved = []
def choose(w, pi, s, e, rd, banned=()):
    t = P[pi][1]
    for a, b in windows(pi, s, e):
        key = t[a:b]
        if key in banned or "\n" in key: continue
        ref = readings_in(pi, a, b)
        if all(readings_in(qi, qs, qs + len(key)) == ref for qi, qs in matches(key)):
            rep = replacement(key, ref)
            if rep != key or True: return key, rep
    return None
covered = {}
for item in sorted(need, key=lambda x: (x[0], x[1], x[2])):
    w, pi, s, e, rd = item
    if any(k in ctx and qi == pi and qs <= s < qs + len(k) for k in covered.get((pi, s), [])): continue
    got = choose(w, pi, s, e, rd)
    if not got: unresolved.append(item); continue
    key, rep = got
    ctx[key] = rep
    for qi, qs in matches(key):
        for off, ww, r in readings_in(qi, qs, qs + len(key)):
            covered.setdefault((qi, qs + off), []).append(key)

def lex_rules():
    rules = []
    for line in (HERE / "classA.tsv").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#") and "\t" in line:
            a, b = line.split("\t", 1); rules.append((a.strip(), b.strip()))
    single = [(("||" + k), v) for k, v in ctx.items() if " " not in k]
    phrase = [(k, v) for k, v in ctx.items() if " " in k]
    return phrase + single + default_rules + rules, phrase, single

def simulate():
    """با خود make_audio.apply_lex اجرا می‌کند و هر جا را با تصمیم می‌سنجد."""
    rules, *_ = lex_rules(); bad = []
    for w in D:
        allowed = {r for *_, r in BYW[w]}
        res = collections.defaultdict(list)
    out = {}
    for pi, (pid, t) in enumerate(P):
        out[pi] = M.apply_lex(t, rules)
    return out

MARKS = re.compile("[\u064B-\u0652\u0670\u0654]")
def align_check():
    """خروجی را با متن خام هم‌تراز می‌کند (فقط اِعراب اضافه شده) و خوانش هر هم‌نگاره را بیرون می‌کشد."""
    rules, *_ = lex_rules(); bad = []
    for pi, (pid, t) in enumerate(P):
        o = M.apply_lex(t, rules)
        # نگاشت جای خام -> جای خروجی، با فرض اینکه فقط نشانه اضافه شده
        i = j = 0; mp = {}
        while i < len(t):
            mp[i] = j
            if j < len(o) and o[j] == t[i]: i += 1; j += 1
            elif j < len(o) and (MARKS.match(o[j])): j += 1
            else: mp = None; break
        if mp is None: continue          # تکه‌ای که املایش هم عوض شده (طه، C، ...)؛ جدا بررسی می‌شود
        mp[len(t)] = len(o)
        for (qi, s), (w, e, rd) in DEC.items():
            if qi != pi: continue
            got = o[mp[s]:mp[e]]
            want = rd if rd else w
            if got != want: bad.append((w, pi, s, e, rd, got))
    return bad

for rnd in range(6):
    bad = align_check()
    if not bad: break
    for w, pi, s, e, rd, got in bad:
        t = P[pi][1]
        banned = set(covered.get((pi, s), []))
        # عبارت بزرگ‌تری که خودش برنده شود
        for a, b in sorted(windows(pi, s, e), key=lambda x: -(x[1]-x[0])):
            key = t[a:b]
            if key in ctx or "\n" in key: continue
            ref = readings_in(pi, a, b)
            if all(readings_in(qi, qs, qs + len(key)) == ref for qi, qs in matches(key)):
                ctx[key] = replacement(key, ref); break
bad = align_check()
# قاعده‌هایی که زیر سایهٔ قاعده‌ای دیگر هیچ‌وقت اجرا نمی‌شوند دور ریخته می‌شوند (اگر نتیجه همان بماند)
if not bad:
    keys = sorted((k for k in ctx if " " in k), key=lambda k: (-len(k), k))
    big = re.compile("|".join(M._edged(k) for k in keys)); fired = set()
    for pid, t in P: fired.update(m.group(0) for m in big.finditer(t))
    idle = [k for k in keys if k not in fired]; saved = {k: ctx.pop(k) for k in idle}
    if align_check(): ctx.update(saved)
    bad = align_check()

rules, phrase, single = lex_rules()
head = (HERE / "header.txt").read_text(encoding="utf-8")
body = (HERE / "classA.tsv").read_text(encoding="utf-8")
with open(HERE.parent / "lexicon.tsv", "w", encoding="utf-8") as f:
    f.write(head)
    f.write("\n# ───── بخش ۱: قاعده‌های بافتی هم‌نگاره‌ها (ساختهٔ lexdev/build_rules.py؛ دستی عوض نشود) ─────\n")
    for k, v in sorted(phrase): f.write(f"{k}\t{v}\n")
    f.write("\n# ───── بخش ۲: کلمه‌های مرکبِ هم‌نگاره‌ها (ساخته‌شده) ─────\n")
    for k, v in sorted(single): f.write(f"{k}\t{v}\n")
    f.write("\n# ───── بخش ۳: خوانش پیش‌فرض هم‌نگاره‌ها (ساخته‌شده) ─────\n")
    for k, v in default_rules: f.write(f"{k}\t{v}\n")
    f.write("\n" + body)
with open(HERE.parent / "homographs.tsv", "w", encoding="utf-8") as f:
    f.write("# هم‌نگاره‌ها: کلمه، خوانش پیش‌فرضی که می‌نویسیم (- یعنی به صدا می‌سپاریم)، شمار هر خوانش در متن طبق تصمیم‌ها، و پیش‌فرضِ اختیاری (lexicon-optional.tsv).\n# این فایل را lexdev/build_rules.py می‌سازد و check_lexicon.py با آن می‌سنجد.\n")
    for w, (default, _) in D.items():
        c = collections.Counter((rd if rd else "-") for *_, rd in BYW[w])
        f.write(f"{w}\t{default or '-'}\t" + " ".join(f"{k}={v}" for k, v in sorted(c.items())) + f"\t{OPT.get(w, '')}\n")
with open(HERE.parent / "lexicon-optional.tsv", "w", encoding="utf-8") as f:
    f.write((HERE / "optional-head.txt").read_text(encoding="utf-8"))
    for w, r in OPT.items(): f.write(f"|{w}\t{r}\n")
print(f"هم‌نگاره: {len(D)} · جا: {len(DEC)} · قاعدهٔ بافتی: {len(phrase)} · مرکب: {len(single)} · پیش‌فرض: {len(default_rules)} · حل‌نشده: {len(unresolved)} · ناهمخوان: {len(bad)}")
for x in unresolved[:20]: print("حل‌نشده", x[0], P[x[1]][0], P[x[1]][1][max(0,x[2]-25):x[3]+25].replace("\n","⏎"))
for w, pi, s, e, rd, got in bad[:30]: print("ناهمخوان", w, P[pi][0], rd, got, P[pi][1][max(0,s-25):e+25].replace("\n","⏎"))
