# ساخت سایت ده‌جلدی

1. متن همهٔ جلدها را در پوشه‌ای با ساختار `v01/start.md`، `v01/c01.md`… `v10/end.md` بگذار (از سایت آرتیفکت، `text/vXX/*.md`).
2. `python3 tools/build_all.py <پوشهٔ متن> netlify-original <خروجی>` — جلد ۱ با لایهٔ الکترونیکی‌اش از `netlify-original` می‌آید؛ جلد ۲ تا ۱۰ از متن ساخته می‌شوند.
3. خروجی همان است که به Netlify می‌رود (کل سایت را جایگزین می‌کند).
4. برای گیت‌هاب: `python3 tools/to_github.py <خروجی> docs`، بعد commit و push.

فایل‌های اپ چندجلدی در `tools/app/` هستند و روی نسخهٔ `netlify-original` نوشته می‌شوند.

## طرح تازه (۲۱ دسامبر ۲۰۲۶)
- بعد از قدم ۲: `python3 tools/build_app2.py <پوشهٔ متن> <خروجی>`. صفحهٔ اول، `data/book2/` و نقشهٔ تکه‌های صدا را می‌سازد. **بی این قدم، طرح قدیم برمی‌گردد.**
- منبع طرح: `tools/app2/` (index.html، player.js، table.jpg، sources.json، gloss.json، seats_v01.json).
- خوانندهٔ قدیم در `/app/r.html` مانده تا نشانی‌های قبلی کار کنند.
- فرم بازخورد: فرم Netlify به اسم `feedback`.

## نفس دوم (۲۳ دسامبر ۲۰۲۶)
- متن: `src-second/sNN/{fa,en}/*.md` و `sources.json`. ساخت: `python3 tools/second/build_second.py`. فقط اضافه می‌کند؛ فایل‌های ده جلد را عوض نمی‌کند.
- بعد از هر ساخت کامل ده جلد دوباره اجرا شود. `patch_page.py` یک بار اجرا شده و تغییرش در `tools/app2` هست.
- کتابی که در `src-second` نیست، با لمس هنوز «به‌زودی» نشان می‌دهد. صدا: هنوز نه؛ «گوش کن» برای s01 تا s06 پنهان است (`i>9`).
