"""وارسی فهرست تلفظ روی همهٔ متن فارسی کتاب (ده جلد و شش کتاب «نفس دوم»).

  python3 tools/tts/check_lexicon.py            گزارش: هر هم‌نگاره چند بار با کدام خوانش، برخوردها، گرفتن‌های ناخواسته
  python3 tools/tts/check_lexicon.py --list گل   همهٔ جاهای یک کلمه با جمله و خوانش نهایی
  python3 tools/tts/check_lexicon.py --cost      هزینه: چند تکه و چند حرف دوباره ساخته می‌شود، و گران‌ترین قاعده‌ها
  --lexicon فایل دیگر (مثلاً با lexicon-optional.tsv یکی شده)   --also فایلی که به فهرست اصلی اضافه شود

اگر برخورد، گرفتن ناخواسته یا شمار ناجور پیدا شود با کد ۱ تمام می‌شود.
"""
import argparse, collections, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_audio as M

LET, EDGE = M.LET, M.EDGE
MARKS = "\u064B-\u0652\u0670"
SUFFIX = re.compile(r"^(?:ِ|ٔ|ی|یی|ای|ها|های|هایی|هایش|هایشان|ان|ش|م|ت|شان|مان|تان|ند|اند|یم|ید|ست|تر|ترین|ترند|یان|هاست|گی|انه|ستان)?$")

def read_rules(path):
    rules = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#") and "\t" in line:
            a, b = line.split("\t", 1); rules.append((a.strip(), b.strip()))
    return rules

def kind(a):
    return "strict" if a.startswith("||") else "word" if a.startswith("|") else "phrase" if " " in a else "sub"

def pattern(a):
    k = kind(a)
    if k == "strict": return re.compile(M._edged(a[2:]))
    if k == "word": return re.compile(f"(?<![{LET}])" + re.escape(a[1:]) + f"(?![{LET}])")
    if k == "phrase": return re.compile(M._edged(a))
    return re.compile(re.escape(a))

def strip(x): return re.sub(f"[{MARKS}]", "", x)

def align(t, o):
    """جای هر حرف متن خام در خروجی، اگر فقط اِعراب اضافه شده باشد؛ وگرنه None."""
    i = j = 0; mp = {}
    while i < len(t):
        mp[i] = j
        if j < len(o) and o[j] == t[i]: i += 1; j += 1
        elif j < len(o) and re.match(f"[{MARKS}]", o[j]): j += 1
        else: return None
    while j < len(o) and re.match(f"[{MARKS}]", o[j]): j += 1
    mp[len(t)] = j
    return mp if j == len(o) else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", default=str(M.LEXICON)); ap.add_argument("--also", default="")
    ap.add_argument("--list", default=""); ap.add_argument("--cost", action="store_true")
    a = ap.parse_args()
    rules = read_rules(pathlib.Path(a.lexicon))
    if a.also: rules = rules + read_rules(pathlib.Path(a.also))   # مثل وقتی که خط‌هایش به آخر فهرست اصلی برده شود
    P = [(pid, M.book_text(f.read_text(encoding="utf-8"))) for vol, pid, f in M.pieces([])]
    respell = [(x, y) for x, y in rules if strip(y) != strip(x.lstrip("|"))]
    pure = [r for r in rules if r not in respell]
    errors = []

    # ۱) خروجی هر تکه و هم‌ترازی با متن خام
    OUT, MAP = [], []
    for pid, t in P:
        o = M.apply_lex(t, pure); mp = align(t, o)
        if mp is None: errors.append(f"در {pid} چیزی جز اِعراب عوض شده است.")
        OUT.append(o); MAP.append(mp)

    def reading(pi, s, e):
        mp = MAP[pi]; return OUT[pi][mp[s]:mp[e]] if mp else P[pi][1][s:e]

    if a.list:
        w = a.list; pat = re.compile(f"(?<![{LET}])" + re.escape(w) + f"(?![{LET}])")
        for pi, (pid, t) in enumerate(P):
            for m in pat.finditer(t):
                s0 = max(t.rfind("\n", 0, m.start()), t.rfind(". ", 0, m.start())) + 1
                e0 = min([x for x in (t.find("\n", m.end()), t.find(". ", m.end()) + 1) if x > 0] or [len(t)])
                print(f"{reading(pi, m.start(), m.end())}\t{pid}\t{t[s0:e0].strip()}")
        return 0

    # ۲) هم‌نگاره‌ها: شمار هر خوانش و مقایسه با تصمیم‌ها
    print("══ هم‌نگاره‌ها (کلمه · پیش‌فرض فرض‌شده برای صدا · شمار هر خوانش؛ «-» یعنی بی‌اِعراب مانده) ══")
    tot = collections.Counter(); nh = 0
    for line in (HERE / "homographs.tsv").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"): continue
        w, default, exp, opt = (line.split("\t") + [""])[:4]; nh += 1
        want = dict(x.split("=") for x in exp.split()); want = {k: int(v) for k, v in want.items()}
        if a.also and opt and "-" in want:          # با فهرست اختیاری، جاهای بی‌اِعراب خوانش اختیاری می‌گیرند
            want[opt] = want.get(opt, 0) + want.pop("-")
        pat = re.compile(f"(?<![{LET}])" + re.escape(w) + f"(?![{LET}])")
        got = collections.Counter()
        for pi, (pid, t) in enumerate(P):
            for m in pat.finditer(t):
                r = reading(pi, m.start(), m.end())
                if a.also and r.endswith("\u0650") and r[:-1] == opt: r = opt     # کسرهٔ اضافهٔ اختیاری همان خوانش است
                got["-" if r == w else r] += 1
        for k, v in got.items(): tot["بی‌اِعراب" if k == "-" else "اِعراب‌دار"] += v
        flag = "" if dict(got) == want else "   ✗ با تصمیم‌ها نمی‌خواند: باید " + exp
        if flag: errors.append(f"«{w}»: شمار خوانش‌ها با homographs.tsv نمی‌خواند.")
        print(f"{w}\t{default}\t" + " ".join(f"{k}={v}" for k, v in sorted(got.items())) + flag)
    print(f"جمع: {nh} هم‌نگاره، {sum(tot.values())} جا؛ {tot['اِعراب‌دار']} جا اِعراب گرفته، {tot['بی‌اِعراب']} جا به خوانش پیش‌فرض صدا سپرده شده.")

    # ۳) برخورد قاعده‌های بافتی: دو عبارت روی هم که یکی اجرا نشده و نتیجه‌اش فرق می‌کرد
    phrases = [(x, y, pattern(x)) for x, y in pure if kind(x) == "phrase"]
    nconf = 0; fired = collections.Counter()
    big = re.compile("|".join(M._edged(k) for k in sorted((x for x, _, _ in phrases), key=lambda k: (-len(k), k)))) if phrases else None
    for pi, (pid, t) in enumerate(P):
        if not big: break
        spans = [(m.start(), m.end()) for m in big.finditer(t)]
        for m in big.finditer(t): fired[m.group(0)] += 1
        for x, y, pat in phrases:
            if x not in t: continue
            for m in pat.finditer(t):
                if (m.start(), m.end()) in spans: continue
                if MAP[pi] and OUT[pi][MAP[pi][m.start()]:MAP[pi][m.end()]] != y:
                    # اجرا نشده و خروجی هم آن چیزی نیست که این قاعده می‌خواست
                    part = OUT[pi][MAP[pi][m.start()]:MAP[pi][m.end()]]
                    if strip(part) == strip(y) and any(c1 != c2 for c1, c2 in [(part, y)]):
                        nconf += 1; errors.append(f"برخورد در {pid}: «{x}» می‌خواست «{y}» ولی شد «{part}».")
    print(f"\n══ برخورد قاعده‌ها: {nconf} ══")

    # ۴) دو نشانه روی هم (یعنی دو قاعده روی یک کلمه) و قاعده‌های بی‌اثر
    dbl = 0
    for pi, o in enumerate(OUT):
        for m in re.finditer(f"[^\\s]*[\u064E\u064F\u0650\u0652]{{2,}}[^\\s]*", o):
            dbl += 1; errors.append(f"دو نشانه روی یک حرف در {P[pi][0]}: «{m.group(0)}»")
    ALL = "\n".join(t for _, t in P)
    dead = [x for x, y in rules if not (fired[x] if kind(x) == "phrase" and (x, y) in pure else pattern(x).search(ALL))]
    print(f"══ دو نشانه روی یک حرف: {dbl} · قاعدهٔ بی‌اثر: {len(dead)} ══")
    for x in dead: print("  بی‌اثر:", x)
    if dead: errors.append(f"{len(dead)} قاعده در متن هیچ‌جا نمی‌گیرد.")

    # ۵) گرفتن ناخواسته: قاعدهٔ بی «|» که وسط کلمهٔ بلندتر گرفته
    print("══ قاعده‌های بی «|» درون کلمهٔ بلندتر ══")
    nun = 0
    for x, y in rules:
        if kind(x) != "sub": continue
        hosts = collections.Counter()
        for m in re.finditer(re.escape(x), ALL):
            s, e = m.start(), m.end()
            while s > 0 and re.match(f"[{LET}]", ALL[s-1]): s -= 1
            while e < len(ALL) and re.match(f"[{LET}]", ALL[e]): e += 1
            pre, post = ALL[s:m.start()], ALL[m.end():e]
            if (pre and not x.startswith("ال")) or not SUFFIX.match(post): hosts[ALL[s:e]] += 1
        ok_hosts = {"اسکیزوفرنیِ"}
        bad = {h: n for h, n in hosts.items() if h not in ok_hosts}
        if bad:
            nun += len(bad); errors.append(f"«{x}» درون کلمهٔ دیگری گرفته: " + "، ".join(bad))
            print(f"  ✗ {x}: " + "، ".join(f"{h} ({n})" for h, n in bad.items()))
    print(f"گرفتن ناخواسته: {nun}")

    # ۶) قاعده‌هایی که املا را عوض می‌کنند (باید فقط حرف لاتین و حروف مقطعه باشد)
    print("══ قاعده‌هایی که جز اِعراب، املا را هم عوض می‌کنند ══")
    for x, y in respell:
        n = len(pattern(x).findall(ALL)); okr = bool(re.search("[A-Za-z]", x)) or x.lstrip("|") in ("طه", "دی‌ان‌ای")
        print(f"  {'✓' if okr else '✗'} {x} ← {y} ({n} جا)")
        if not okr: errors.append(f"«{x}» املا را عوض می‌کند و در فهرست مجاز نیست.")

    if a.cost:
        cost(P, rules)
        if not a.also: tiers(P, rules)
    print("\n" + ("نتیجه: بی برخورد و بی گرفتن ناخواسته." if not errors else f"نتیجه: {len(errors)} ایراد:"))
    for x in errors[:60]: print("  ✗", x)
    return 1 if errors else 0

def cost(P, rules):
    """چند تکه و چند حرف دوباره ساخته می‌شود (نسبت به روش قبلی با چهار قاعده)، و سهم هر قاعده."""
    man = {}
    for mf in M.MANDIR.glob("*.json"): man.update(json.loads(mf.read_text(encoding="utf-8")))
    new = {pid: M.speakable(M.apply_lex(t, rules)) for pid, t in P}
    old = {pid: M._legacy_spoken(t) for pid, t in P}
    ch = [pid for pid, t in P if new[pid] != old[pid]]
    def tell(name, sel):
        ids = [p for p, _ in P if sel(p)]; c = [p for p in ids if p in ch]
        have = [p for p in c if f"{p}-farid" in man]
        print(f"  {name}: {len(c)} تکه از {len(ids)} · {sum(len(new[p]) for p in c):,} حرف از {sum(len(new[p]) for p in ids):,}"
              f" · از این‌ها {len(have)} تکه ({sum(len(new[p]) for p in have):,} حرف) الان صدا دارند")
    print("\n══ هزینهٔ دوباره‌سازی اگر این فهرست پذیرفته شود ══")
    tell("ده جلد", lambda p: p.startswith("v")); tell("نفس دوم", lambda p: p.startswith("s")); tell("همه", lambda p: True)
    # سهم هر قاعده: تکه‌هایی که کلیدش در متن خامشان هست
    per = {}
    for x, y in rules:
        pat = re.compile(M._edged(x)) if " " in x and not x.startswith("|") else None
        if pat is None:
            k = x.lstrip("|")
            pat = re.compile(M._edged(k)) if x.startswith("||") else re.compile(f"(?<![{LET}])" + re.escape(k) + f"(?![{LET}])") if x.startswith("|") else re.compile(re.escape(k))
        per[x] = {pid for pid, t in P if pid in set(ch) and pat.search(t)}
    L = {pid: len(new[pid]) for pid, _ in P}
    cnt = collections.Counter(p for s in per.values() for p in s)
    rows = sorted(((sum(L[p] for p in s), len(s), sum(L[p] for p in s if cnt[p] == 1), x) for x, s in per.items()), reverse=True)
    total = sum(L[p] for p in ch)
    top = set().union(*[per[x] for *_, x in rows[:20]])
    print(f"  بیست قاعدهٔ گران با هم {len(top)} تکه و {sum(L[p] for p in top):,} حرف را می‌گیرند ({100*sum(L[p] for p in top)/max(total,1):.0f}٪ کل).")
    rest = set().union(*[per[x] for *_, x in rows[20:]]) if len(rows) > 20 else set()
    print(f"  بی آن بیست قاعده: {len(rest)} تکه و {sum(L[p] for p in rest):,} حرف.")
    print("  گران‌ترین‌ها (حرف · تکه · حرفی که فقط به خاطر همین قاعده ساخته می‌شود · قاعده):")
    for c, n, u, x in rows[:30]: print(f"   {c:>9,} · {n:>4} · {u:>8,} · {x}")

def tiers(P, rules):
    """هزینهٔ پله‌پله: اگر فقط بخشی از فهرست پذیرفته شود."""
    old = {pid: M._legacy_spoken(t) for pid, t in P}
    def n(rs):
        c = [(pid, M.speakable(M.apply_lex(t, rs))) for pid, t in P]
        c = [(pid, x) for pid, x in c if x != old[pid]]
        return f"{len(c)} تکه · {sum(len(x) for _, x in c):,} حرف"
    base = [r for r in rules if r[0] in ("|هوس", "|هوسش", "خلأ", "|کج", "|مفت")]
    ctxr = [r for r in rules if (" " in r[0] and not r[0].startswith("|")) or "\u200c" in r[0]]
    lines = (HERE / "homographs.tsv").read_text(encoding="utf-8").splitlines()
    dflt = {("|" + l.split("\t")[0]) for l in lines if l and not l.startswith("#")} | {("||" + l.split("\t")[0]) for l in lines if l and not l.startswith("#")}
    dfl = [r for r in rules if r[0] in dflt]
    rest = [r for r in rules if r not in base and r not in ctxr and r not in dfl]
    print("\n══ هزینهٔ پله‌پله (نسبت به صدای فعلی) ══")
    print("  فقط اصلاح‌های برنامه (مکث شعر، «کج،») با همان چهار قاعده:", n(base))
    print("  + قاعده‌های بافتی و کلمه‌های مرکب (خوانشِ غیرپیش‌فرض):", n(ctxr + base))
    print("  + کلمه‌های تک‌خوانش (بخش ۴):", n(ctxr + rest + base))
    print("  + خوانش پیش‌فرض هم‌نگاره‌ها (کل فهرست اصلی):", n(rules))

if __name__ == "__main__":
    raise SystemExit(main())
