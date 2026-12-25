# -*- coding: utf-8 -*-
"""کدام عنوان در متن فصل، یک «صندلی» (نگرش) دور میز است. build_app2.py و build_en2.py هر دو از همین استفاده می‌کنند.

قاعده: عنوان سطح دو (##) که سراسر یک نقل‌قول باشد: با « شروع و با » تمام شود.
عنوانی که فقط با « شروع می‌شود و بعدش ادامه دارد (مثل «هست» یعنی چه؟) سؤالِ یک بخش است، نه نگرش.
استثنا: app2/seat_skip.json، عنوان‌هایی که سراسر نقل‌قول‌اند ولی بخش مقدمه‌اند، نه یکی از نگرش‌های دور میز.
"""
import json, os
SKIP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app2", "seat_skip.json"), encoding="utf-8"))

def seat_idx(vv, key, b):
    """b: بندهای فارسی فصل، [[نوع, متن], …]. شمارهٔ بندهایی را برمی‌گرداند که صندلی‌اند."""
    skip = SKIP.get(vv, {}).get(key, [])
    heads = [s for tg, s in b if tg == "h2"]
    for s in skip: assert s in heads, ("seat_skip.json: این عنوان دیگر در متن نیست", vv, key, s)
    return [i for i, (tg, s) in enumerate(b) if tg == "h2" and s.startswith("«") and s.endswith("»") and s not in skip]


# ---------------------------------------------------------------- خلاصهٔ کارت نگرش
# قاعده: کلمه به کلمه از متن همان بخش، به ترتیب:
#   ۱. جملهٔ پررنگ همان بخش، از جمله‌ای که خود نگرش را می‌گوید («این نگرش …» یا «این حرف …») تا آخر؛ جمله‌های پیش از آن جواب سؤالی‌اند که در کارت نیست.
#   ۲. اگر چنین جمله‌ای نبود: حرف خود طرفدار آن نگرش («کسی که … شاید بگوید: «…»»)، چند جملهٔ اول، در گیومه.
# حرف ربط سرِ جمله («با این همه،»، «پس»، «Even so,») که به جملهٔ پیشین برمی‌گردد نمی‌آید.
# استثنا: app2/seat_sum.json. جمع‌بندی «همه دور یک میز» منبع این خلاصه نیست، چون آنجا نگرش‌ها با هم حرف می‌زنند و جمله‌ها جواب همدیگرند.
import re
SUM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app2", "seat_sum.json"), encoding="utf-8"))
_flat = lambda s: re.sub(r"\s+", " ", s.replace("*", "")).strip()
_LEAD = re.compile(r"^(?:با این همه، |پس |ولی |اما |و |Even so, |So |But |And )")
_VIEW = (re.compile("این نگرش"), re.compile("این حرف"))
BUDGET = 260   # درازای خلاصهٔ گزینهٔ ۲ (حرف فارسی)؛ انگلیسی به نسبت همان تکه

def _sents(s):
    """جمله‌های یک بند؛ داخل گیومه نمی‌برد."""
    out, st, d = [], 0, 0
    for i, ch in enumerate(s):
        if ch in "«“(": d += 1
        elif ch in "»”)": d -= 1
        elif ch == '"': d = 0 if d else 1
        if s[i + 1:i + 2] == " " and d == 0 and re.search(r"[.؟!?…][»”\")’']*$", s[st:i + 1]): out.append(s[st:i + 1].strip()); st = i + 1
    return out + [s[st:].strip()]

def _tidy(s, q):
    s = _LEAD.sub("", s) if not q else s
    s = s[0].upper() + s[1:]
    return q[0] + s + q[1] if q else s

def _speech(s):
    """حرف داخل گیومهٔ بیرونی یک بند، با خود گیومه‌ها."""
    m = re.search(r"[«“\"](.+)[»”\"]$", s)
    return m[1], (("«", "»") if "«" in s[:m.start(1)] else ("“", "”"))

def _cut(b, i, a, z, who):
    """تکه‌ای از یک بند همان بخش، از کلمه‌های a تا آخر کلمه‌های z (خالی: تا آخر بند)."""
    for tg, s in b[i + 1:]:
        if tg == "h2": break
        s = _flat(s); p = s.find(a)
        if p < 0: continue
        e = s.find(z, p) + len(z) if z else len(s); assert e >= p + len(z), ("seat_sum.json: پایان تکه پیدا نشد", who, z)
        t = s[p:e]; inq = s[:p].count("«") + s[:p].count("“") - s[:p].count("»") - s[:p].count("”") > 0 or s[:p].count('"') % 2 == 1
        if inq and not z: t = re.sub(r"[»”\"]$", "", t)
        return _tidy(t, (("«", "»") if "«" in s else ("“", "”")) if inq else None)
    raise AssertionError(("seat_sum.json: این تکه دیگر در متن نیست", who, a))

def seat_sum(vv, key, k, F, i, E=None):
    """خلاصهٔ صندلی k. F: بندهای فارسی فصل، i: شمارهٔ عنوان صندلی. E: بندهای انگلیسی (اگر خلاصهٔ انگلیسی می‌خواهی)؛ انتخاب همیشه از روی فارسی است."""
    who = (vv, key, k); o = SUM.get(vv, {}).get(key, {}).get(str(k))
    if isinstance(o, dict): a, z = o["en" if E else "fa"]; return _cut(E or F, i, a, z, who)
    end = next((n for n in range(i + 1, len(F)) if F[n][0] == "h2"), len(F))
    n = next(n for n in range(i + 1, end) if F[n][0] == "p" and re.match(r"\*\*.*\*\*$", F[n][1]))
    fs = _sents(_flat(F[n][1]))
    j = None if o == "quote" else next((x for rx in _VIEW for x, s in enumerate(fs) if rx.search(s)), None)
    if j is not None:
        if not E: return _tidy(" ".join(fs[j:]), None)
        es = _sents(_flat(E[n][1]))
        if len(es) != len(fs): j = next((x for x, s in enumerate(es) if re.search(r"\b(?:this|the)\b[\w ]* view\b", s, re.I)), None); assert j is not None, ("seat_sum.json لازم است", who, es)
        return _tidy(" ".join(es[j:]), None)
    n = next((n for n in range(i + 1, end) if re.search(r"^کسی که [^«]*شاید (?:بگوید|توضیح بدهد): «.*»$", F[n][1])), None); assert n, ("seat_sum.json لازم است", who)
    ft, q = _speech(_flat(F[n][1])); fs = _sents(ft); m = 1
    while m < len(fs) and len(" ".join(fs[:m + 1])) <= BUDGET: m += 1
    if not E: return _tidy(" ".join(fs[:m]), q)
    et, q = _speech(_flat(E[n][1])); es = _sents(et)
    if len(es) != len(fs):   # همان نسبت از حرف
        r = len(" ".join(fs[:m])) / len(ft); m = min(range(1, len(es) + 1), key=lambda x: abs(len(" ".join(es[:x])) / len(et) - r))
    return _tidy(" ".join(es[:m]), q)
