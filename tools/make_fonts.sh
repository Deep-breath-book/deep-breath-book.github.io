#!/bin/sh
# قلم‌های صفحهٔ فارسی: از فایل کامل TTF فقط حرف‌های لازم را نگه می‌دارد (fonttools و brotli لازم است).
# مصرف: sh make.sh <پوشهٔ @expo-google-fonts/vazirmatn> <پوشهٔ @expo-google-fonts/noto-naskh-arabic> <خروجی>
set -e
U="U+0020-007E,U+00A0-00FF,U+0100-0107,U+0141-0142,U+0600-0603,U+060B-060C,U+061B,U+061F-063A,U+0640-0655,U+0660-066D,U+0670-0671,U+067E,U+0686,U+0698,U+06A9,U+06AF,U+06C0,U+06CC,U+06D4-06D5,U+06F0-06F9,U+200C-200F,U+2010-2015,U+2018-201E,U+2022,U+2026,U+2039-203A,U+2212"
sub(){ pyftsubset "$1" --unicodes="$U" --layout-features+=tnum,lnum,pnum --no-hinting --flavor=woff2 --output-file="$2"; }
sub "$1/300Light/Vazirmatn_300Light.ttf" "$3/vazirmatn-300.woff2"
sub "$1/400Regular/Vazirmatn_400Regular.ttf" "$3/vazirmatn-400.woff2"
sub "$1/700Bold/Vazirmatn_700Bold.ttf" "$3/vazirmatn-700.woff2"
sub "$1/800ExtraBold/Vazirmatn_800ExtraBold.ttf" "$3/vazirmatn-800.woff2"
sub "$1/900Black/Vazirmatn_900Black.ttf" "$3/vazirmatn-900.woff2"
sub "$2/400Regular/NotoNaskhArabic_400Regular.ttf" "$3/naskh-400.woff2"
sub "$2/600SemiBold/NotoNaskhArabic_600SemiBold.ttf" "$3/naskh-600.woff2"
sub "$2/700Bold/NotoNaskhArabic_700Bold.ttf" "$3/naskh-700.woff2"
