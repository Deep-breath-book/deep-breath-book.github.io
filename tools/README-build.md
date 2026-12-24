# ساخت سایت ده‌جلدی

1. متن همهٔ جلدها را در پوشه‌ای با ساختار `v01/start.md`، `v01/c01.md`… `v10/end.md` بگذار (از سایت آرتیفکت، `text/vXX/*.md`).
2. `python3 tools/build_all.py <پوشهٔ متن> netlify-original <خروجی>` — جلد ۱ با لایهٔ الکترونیکی‌اش از `netlify-original` می‌آید؛ جلد ۲ تا ۱۰ از متن ساخته می‌شوند.
3. خروجی همان است که به Netlify می‌رود (کل سایت را جایگزین می‌کند).
4. برای گیت‌هاب: `python3 tools/to_github.py <خروجی> docs`، بعد commit و push.

فایل‌های اپ چندجلدی در `tools/app/` هستند و روی نسخهٔ `netlify-original` نوشته می‌شوند.

## طرح تازه (۲۱ دسامبر ۲۰۲۶)
- بعد از قدم ۲: `python3 tools/build_app2.py <پوشهٔ متن> <خروجی>`. صفحهٔ اول، `data/book2/` و نقشهٔ تکه‌های صدا را می‌سازد. **بی این قدم، طرح قدیم برمی‌گردد.**
- منبع طرح: `tools/app2/` (index.html، player.js، table.webp (table.jpg فقط برای صفحه‌های مانده در حافظهٔ مرورگر؛ پاکش نکن)، sources.json، gloss.json، seats_v01.json).
- خوانندهٔ قدیم در `/app/r.html` مانده تا نشانی‌های قبلی کار کنند.
- فرم بازخورد: فرم Netlify به اسم `feedback`.

## نفس دوم (۲۳ دسامبر ۲۰۲۶)
- متن: `src-second/sNN/{fa,en}/*.md` و `sources.json`. ساخت: `python3 tools/second/build_second.py`. فقط اضافه می‌کند؛ فایل‌های ده جلد را عوض نمی‌کند.
- بعد از هر ساخت کامل ده جلد دوباره اجرا شود. `patch_page.py` یک بار اجرا شده و تغییرش در `tools/app2` هست.
- کتابی که در `src-second` نیست، با لمس هنوز «به‌زودی» نشان می‌دهد. صدا: هنوز نه؛ «گوش کن» برای s01 تا s06 پنهان است (`i>9`).

### صدا: هر بار یک جلد و یک زبان
چند ساخت هم‌زمان به سقف درخواست گیت‌هاب می‌خورد (۲۳ دسامبر ۲۰۲۶: هشت صدای ساخته‌شده از دست رفت). بعدی را فقط وقتی شروع کنید که قبلی در `refs/audio/<lang>-<vol>` باشد. فایل‌های هر ساخت ۱۴ روز در artifact همان اجرا (`mp3-<vol>`) می‌ماند.

## ساخت کامل: آنچه باید بدانی
ساخت از صفر حالا همان `docs/` را می‌دهد که در مخزن است (آزمایش‌شده، بی هیچ تفاوت). ولی `to_github.py` اول کل `docs/` را پاک می‌کند، و `build_en2.py` و `build_second.py` فقط در `docs/` همین مخزن می‌نویسند. پس **همیشه در یک کپی بساز، مقایسه کن، بعد فقط فایل‌های لازم را بیاور.**

```
R=$(pwd); T=$(mktemp -d)
cp -r tools netlify-original src-en src-second docs $T/ && cd $T
cp -r docs/text _text                 # متن فارسی ده جلد: docs/text/vXX/*.md همان منبع است
python3 tools/build_all.py _text netlify-original _out
python3 tools/build_app2.py _text _out
python3 tools/to_github.py _out docs
python3 tools/build_en2.py
python3 tools/second/build_second.py
diff -rq docs $R/docs                 # باید فقط همان چیزی را نشان بدهد که خودت عوض کرده‌ای
```
ترتیب را عوض نکن؛ هر قدم روی خروجی قدم قبل کار می‌کند.

چه چیزی از کجا می‌آید (شش جایی که قبلاً با دست در `docs/` درست شده بود و ساخت خرابش می‌کرد):
- **`docs/app/img/`** (تصویر، قلم، موسیقی): از `tools/app2/img/`، با `build_app2.py`. فایل تازه را آنجا بگذار، نه در `docs/`.
- **عکس چهار قفسه**: قفسهٔ اول (`shelf-06.webp` و `img/shelf-en.webp`) تاج بلند دارد. قفسهٔ دوم (`second-fa.webp` و `second-en.webp`، ۹۴۱×۱۴۴۸) زیر آن می‌ایستد: تاجش تیری کوتاه و صاف است و چراغش فانوس مشبک قفسهٔ قدیم. هر سه از `tools/app2_en/make_shelf.py` می‌آیند (منبع: `tools/app2_en/shelf-src/`). تاج بلند پیشین: `TALL=1 python3 tools/app2_en/make_shelf.py پوشه`؛ اگر برگشت، در `tools/app2/index.html` بلندی عکس (۱۶۷۲)، ماسک `.sh2` و درصدهای `hot2` هم باید برگردد. جای لمس کتاب‌ها در دو زبان یکی است.
- **`docs/app/fonts/`** (وزیرمتن ۳۰۰، ۴۰۰، ۷۰۰، ۸۰۰ و نسخ ۴۰۰، ۶۰۰، ۷۰۰ صفحهٔ فارسی، با متن مجوز OFL): از `tools/app2/fonts/`، با `build_app2.py`. صفحهٔ فارسی دیگر از گوگل قلم نمی‌گیرد. فایل‌ها فقط حرف‌های لازم را دارند (فارسی و عربی، نیم‌فاصله، عددها، لاتین، نشانه‌ها). اگر حرف تازه‌ای لازم شد، فهرست را در `tools/make_fonts.sh` عوض کن و از بسته‌های npm به نام `@expo-google-fonts/vazirmatn` (0.4.1) و `@expo-google-fonts/noto-naskh-arabic` (0.4.5) دوباره بساز. وزن تازه را در سه جا بنویس: `@font-face` و فهرست `keep` در `tools/app2/index.html`، و شمارهٔ ۷ در `tools/app2_en/page.py` (انگلیسی این قلم‌ها را برمی‌دارد). نستعلیق هنوز `img/nq700.woff2` است.
- **نشانی‌های `/en/` در `sitemap.xml`**: `build_en2.py` اضافه می‌کند. ردیف‌های نفس دوم را `build_second.py`.
- **`?v=2` کنار نشان‌ها (icon)**: در `tools/app/r.html`، `tools/app2/index.html`، `tools/app2/player.js` و (برای manifest) در `build_app2.py`. نشان را که عوض کردی، عدد را در هر چهار جا بالا ببر. manifest انگلیسی در `tools/app2_en/page.py` است.
- **«نسخهٔ آزمایشی» در `read/v01/`**: در `netlify-original` هنوز هست؛ `build_all.py` از هر دوازده صفحه برمی‌دارد.
- **شمارهٔ کلمه‌ها در `catalog.json`**: از روی متن شمرده می‌شود. اگر متن فصلی را با دست در `docs/text` عوض کردی، `catalog.json` هم باید از ساخت بیاید، وگرنه عدد کهنه می‌ماند.
- **صفحهٔ انگلیسی `docs/en/index.html`**: فقط از `tools/app2/index.html` + `tools/app2_en/ui.tsv` + `page.py` ساخته می‌شود. **هیچ‌وقت `docs/en/index.html` را با دست وصله نکن**؛ هر جملهٔ فارسی تازه در طرح، یک ردیف در `ui.tsv` می‌خواهد. ته خروجی `build_en2.py` باید بگوید `Persian left in page: 0`.

چیزهایی که عمداً همین‌طور می‌مانند:
- جست‌وجو: صفحه فایل‌های جدای هر جلد را می‌خواند (`data/book2/search-v01.json` … `search-v10.json` و `search-s01.json` …، فارسی و `/en/`)، به ترتیب جلد، و با سی نتیجه می‌ایستد. `search.json` و `search2.json` هنوز ساخته می‌شوند، فقط برای صفحه‌های قدیمی که در حافظهٔ مرورگر مانده‌اند؛ پاکشان نکن. ردیف‌ها و ترتیبشان در هر دو یکی است.
- شمارهٔ نسخهٔ داده (`?v=…` در صفحه‌ها و `dben-…` در `en/sw.js`) از روی خود داده حساب می‌شود؛ با هر تغییر `data/book2` عوض می‌شود و باید همراهش بیاید.
- `build_en2.py` می‌نویسد `ui strings not found: […]` (پنج ردیف کهنه در `ui.tsv` که دیگر در طرح نیستند) و `lost ['fallacy']` (یک واژه‌نامه که در متن انگلیسی پیدا نمی‌شود). هر دو از قبل بوده و بی‌ضررند. اگر ردیف تازه‌ای به این فهرست اضافه شد، همان را درست کن.
- `patch_page.py` یک بار اجرا شده؛ دوباره لازم نیست (می‌نویسد `already`).
- صدا جزو این ساخت نیست (در `refs/audio/…`، با workflow جدا).
- صندلی‌های دور میز: قاعده در `tools/seat_rule.py`، استثناها در `tools/app2/seat_skip.json`، نام‌ها در `tools/app2/seatnames_vXX.json`.
