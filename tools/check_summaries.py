# -*- coding: utf-8 -*-
"""هر خلاصه را با متن منتشرشدهٔ همان فصل می‌سنجد: نقل‌ها، عددها، نام‌ها، واژه‌های ممنوع، درازا."""
import json, re, sys, glob, os
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nf = lambda t: re.sub(r"[\u064b-\u0652]", "", t.replace("ي", "ی").replace("ك", "ک"))
ne = lambda t: t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
BAD_FA = ["این فصل", "در ادامه می‌بینیم", "شاهد", "شواهد", "عینک", "صداها", " کی ", " کِی ", "—", "–", " - ", "فصل ", "سیامک", "نویسندهٔ کتاب"]
NUMFA = "صفر یک دو سه چهار پنج شش هفت هشت نه ده بیست سی چهل پنجاه شصت هفتاد هشتاد نود صد دویست هزار میلیون".split()
NUMEN = "one two three four five six seven eight nine ten twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million".split()
STRUCT_FA = {"سه", "چهار", "دو", "یک", "پنج"}   # شمار نگرش‌ها و «یک میز»: جدا سنجیده می‌شود
fails = 0; n = 0; mx = 0
def fail(*a):
    global fails; fails += 1; print("FAIL", *a)
for v in range(1, 11):
    d = json.load(open(f"{R}/tools/app2/summaries_v{v:02d}.json", encoding="utf-8"))
    chs = sorted(k[:-3] for k in os.listdir(f"{R}/docs/text/v{v:02d}") if re.match(r"c\d\d\.md$", k))
    if sorted(d) != chs: fail(v, "keys", sorted(set(chs) ^ set(d)))
    for k in chs:
        fa, en = d[k]; n += 1
        tf = nf(open(f"{R}/docs/text/v{v:02d}/{k}.md", encoding="utf-8").read())
        te = ne(open(f"{R}/docs/en/text/v{v:02d}/{k}.md", encoding="utf-8").read())
        mx = max(mx, len(fa))
        if len(fa) > 235: fail(v, k, "len", len(fa))
        for b in BAD_FA:
            if b in fa: fail(v, k, "word", repr(b))
        if re.search(r"\bthis chapter\b|\bwe will see\b|—|–", en): fail(v, k, "en word")
        qs = re.findall(r"«([^»]+)»", fa)
        for q in qs:
            if nf(q) not in tf: fail(v, k, "fa quote", q)
        qe = re.findall(r"“([^”]+)”", en)
        for q in qe:
            q2 = ne(q).rstrip(",.")
            if q2 not in te and q2.lower() not in te.lower(): fail(v, k, "en quote", q)
        if len(qs) != len(qe): fail(v, k, "quote count", len(qs), len(qe))
        rest = re.sub(r"«[^»]+»", " ", fa)
        for w in re.findall(r"[۰-۹0-9]+", rest):
            if w not in tf: fail(v, k, "fa digit", w)
        for w in re.findall(r"[\u0600-\u06FF\u200c]+", rest):
            if nf(w) in NUMFA and nf(w) not in STRUCT_FA and not re.search(r"(?<![\u0600-\u06FF])" + nf(w) + r"(?![\u0600-\u06FF])", tf): fail(v, k, "fa number", w)
        reste = re.sub(r"“[^”]+”", " ", en)
        for w in re.findall(r"[A-Za-z']+|\d+", ne(reste)):
            if (w.lower() in NUMEN and w.lower() not in ("one", "two", "three", "four", "five")) or w.isdigit():
                if not re.search(r"\b" + w + r"\b", te, re.I): fail(v, k, "en number", w)
        # نام خاص انگلیسی: هر واژهٔ با حرف بزرگ که اول جمله نیست
        for m in re.finditer(r"(?<![.?!:]\s)(?<!^)\b([A-Z][a-z]+)\b", ne(reste)):
            if m[1] in ("I", "God") : continue
            if not re.search(r"\b" + m[1], te): fail(v, k, "en name", m[1])
        # نام خاص فارسی: فهرست دستی نام‌هایی که در خلاصه‌ها آمده
        for nm in ["فروید", "میترا", "کریسمس", "اسلام", "ایرانی", "یهودی", "مسیحی", "مسلمان", "دایناسور", "هوش مصنوعی", "سرمایه‌داری", "سوسیالیسم", "زلزله", "تورم", "اعتیاد", "آگاهی", "مادربزرگ", "سوپ", "هواپیما", "تلویزیون", "رئیس", "بلندگو", "زغال", "گِل", "قرص خالی", "فلسفه", "سرباز", "دیده‌بان", "آریایی", "عمامه", "چربی", "قند", "ترازو", "شکارچی", "خانه‌دار", "انقلاب"]:
            if nm in rest and nf(nm) not in tf: fail(v, k, "fa name", nm)
        # شمار نگرش‌ها: «سه …» باید با شمار نقل‌های بعدش بخواند
        m = re.search(r"(سه|چهار) (نگرش|جواب|جملهٔ)", fa)
        if m:
            want = 3 if m[1] == "سه" else 4
            after = len(re.findall(r"«", fa[m.start():])) or len(qs)
            if after != want and len(qs) != want: fail(v, k, "count word", m[0], after)
print("summaries", n, "longest fa", mx, "failures", fails)
