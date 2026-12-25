# -*- coding: utf-8 -*-
"""خلاصهٔ فصل‌ها و راهنمای «از کجا شروع کنم؟».

منبع: tools/app2/summaries_vNN.json ({"c01": ["فارسی", "English"], …}) و tools/app2/start.json ([["پرسش فارسی", "English question", جلد, فصل], …]).
می‌سازد: data/book2/sum-vNN.json (هر جلد یک فایل کوچک، هم‌ردیف toc همان جلد؛ آغاز و پایان خالی‌اند) و data/book2/start.json.
صفحه خلاصه را فقط وقتی می‌گیرد که فهرست همان جلد باز شود، و راهنما را وقتی که خودش باز شود؛ بار اول صفحه سنگین نمی‌شود.
build_app2.py با ستون ۰ (فارسی) و build_en2.py با ستون ۱ (انگلیسی) صدایش می‌زنند.
"""
import json, os
def write(A2, W, toc, col):
    J = lambda p: json.load(open(p, encoding="utf-8"))
    S = {v: J(f"{A2}/summaries_v{v:02d}.json") for v in range(1, 11)}
    for v in range(1, 11):
        n = len(toc[v - 1]) - 2
        assert sorted(S[v]) == ["c%02d" % k for k in range(1, n + 1)], ("summaries", v)
        W(f"sum-v{v:02d}", [""] + [S[v]["c%02d" % k][col] for k in range(1, n + 1)] + [""])
    W("start", [[d[col], d[2], d[3], toc[d[2] - 1][d[3]][0], S[d[2]]["c%02d" % d[3]][col]] for d in J(f"{A2}/start.json")])
