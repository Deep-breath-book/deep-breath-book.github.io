# ساخت سایت ده‌جلدی

1. متن همهٔ جلدها را در پوشه‌ای با ساختار `v01/start.md`، `v01/c01.md`… `v10/end.md` بگذار (از سایت آرتیفکت، `text/vXX/*.md`).
2. `python3 tools/build_all.py <پوشهٔ متن> netlify-original <خروجی>` — جلد ۱ با لایهٔ الکترونیکی‌اش از `netlify-original` می‌آید؛ جلد ۲ تا ۱۰ از متن ساخته می‌شوند.
3. خروجی همان است که به Netlify می‌رود (کل سایت را جایگزین می‌کند).
4. برای گیت‌هاب: `python3 tools/to_github.py <خروجی> docs`، بعد commit و push.

فایل‌های اپ چندجلدی در `tools/app/` هستند و روی نسخهٔ `netlify-original` نوشته می‌شوند.
