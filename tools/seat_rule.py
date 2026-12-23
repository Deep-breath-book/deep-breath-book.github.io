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
