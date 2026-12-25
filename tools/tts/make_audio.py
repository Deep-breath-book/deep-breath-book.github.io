"""ساخت صدای کتاب «نفس عمیق» با Azure Speech، تکه به تکه.

هر تکهٔ docs/text/vXX/<بخش>/pNN.md یک فایل MP3 می‌شود. برای هر تکه یک اثر انگشت
(متن + صدا + سرعت + فهرست تلفظ) در tools/tts/manifest.json نگه داشته می‌شود؛
اگر عوض نشده باشد، دوباره ساخته نمی‌شود. فایل‌ها در Release گیت‌هاب هر جلد می‌روند.

کلید فقط از متغیر محیطی AZURE_SPEECH_KEY خوانده می‌شود (GitHub Secret) و هیچ‌جا چاپ نمی‌شود.
"""
import argparse, hashlib, json, os, pathlib, re, subprocess, sys, time, urllib.request, urllib.error
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parents[2]
TEXT = ROOT / "docs" / "text"
OUT = ROOT / "audio_out"
MANDIR = ROOT / "tools" / "tts" / "manifest"
LEXICON = ROOT / "tools" / "tts" / "lexicon.tsv"
REGION = os.environ.get("AZURE_SPEECH_REGION", "eastus")
VOICES = {"farid": "fa-IR-FaridNeural", "dilara": "fa-IR-DilaraNeural",
          "andrew": "en-US-AndrewMultilingualNeural", "brian": "en-US-BrianMultilingualNeural", "ava": "en-US-AvaMultilingualNeural"}
LANG = "fa"  # با --lang en متن از docs/en/text و فهرست از tools/tts/manifest_en می‌آید
FORMAT = "audio-24khz-48kbitrate-mono-mp3"
MAX_CHARS = 2500
PARA_BREAK = "750ms"   # مکث میان بندها
SENT_BREAK = "350ms"   # مکث میان جمله‌ها
STYLE = "v3-quotes"  # با هر تغییر شیوهٔ خواندن عوض شود تا همه دوباره ساخته شوند  # هر درخواست؛ تکه‌های بلندتر چند تکه می‌شوند و پشت هم چسبانده می‌شوند

def book_text(md):
    """فقط متن کتاب، بی راهنمای میزبان و بی نشانه‌های مارک‌داون."""
    m = re.search(r"📖[^\n]*\n(.*?)\n─{5,}", md, re.S)
    body = m.group(1) if m else md
    body = re.sub(r"^\[(?:راهنمای میزبان|Host guide)[^\n]*\n?", "", body, flags=re.M)
    body = re.sub(r"^#+\s*(.+)$", r"\n§\1\n", body, flags=re.M)
    body = re.sub(r"\*\*|__|\*", "", body)
    body = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", body)
    body = re.sub(r"^[-•]\s+", "", body, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", body).strip()

def lexicon():
    rules = []
    if LEXICON.exists():
        for line in LEXICON.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#") and "\t" in line:
                a, b = line.split("\t", 1)
                rules.append((a.strip(), b.strip()))
    return rules

# حرف‌ها و اِعراب فارسی و عربی؛ نشانه‌های ، ؛ ؟ و رقم‌ها عمداً بیرون‌اند تا «کج،» و «کج؟» هم کلمهٔ کامل حساب شوند.
LET = "\u0620-\u065F\u066E-\u06D3\u06D5\u06FA-\u06FF\u0670"
EDGE = LET + "\u200cA-Za-z"   # لبهٔ سخت: نیم‌فاصله و حرف لاتین هم جزو کلمه است
_LEXC = {}

def _edged(key):
    """الگوی «همین متن، ولی نه وسط کلمه‌ای بلندتر» (لبه‌ای که نشانه‌گذاری باشد آزاد است)."""
    pre = f"(?<![{EDGE}])" if re.match(f"[{EDGE}]", key[0]) else ""
    post = f"(?![{EDGE}])" if re.match(f"[{EDGE}]", key[-1]) else ""
    return pre + re.escape(key) + post

def _compile(rules):
    """قاعده‌ها را یک بار آماده می‌کند: اول عبارت‌ها (بلندتر جلوتر، همه در یک گذر)، بعد کلمه‌ها به ترتیب فایل."""
    phrases = {a: b for a, b in rules if " " in a and not a.startswith("|")}
    ph = None
    if phrases:
        keys = sorted(phrases, key=lambda k: (-len(k), k))
        ph = (re.compile("|".join(_edged(k) for k in keys)), phrases)
    words = []
    for a, b in rules:
        if a.startswith("||"):    # کلمهٔ کامل، و نه چسبیده با نیم‌فاصله به چیزی (دی، نه دی‌ان‌ای)
            words.append((re.compile(_edged(a[2:])), b))
        elif a.startswith("|"):   # فقط خود کلمه، نه وقتی بخشی از کلمهٔ دیگر است (کج، نه کجا)؛ نیم‌فاصله مرز است
            words.append((re.compile(f"(?<![{LET}])" + re.escape(a[1:]) + f"(?![{LET}])"), b))
        elif " " not in a:
            words.append((a, b))
    return ph, words

def apply_lex(text, rules):
    key = id(rules)
    if key not in _LEXC or _LEXC[key][0] is not rules:
        _LEXC[key] = (rules, _compile(rules))
    ph, words = _LEXC[key][1]
    if ph:  # قاعده‌های بافتی: عبارت دو تا چند کلمه‌ای، عیناً مثل متن
        text = ph[0].sub(lambda m: ph[1][m.group(0)], text)
    for a, b in words:
        text = a.sub(lambda m, b=b: b, text) if hasattr(a, "sub") else text.replace(a, b)
    return text

def speakable(text):
    """آماده کردن متن برای گوش: نام‌های لاتین داخل پرانتز (که فارسی‌شان پیش از آن آمده) حذف،
    سه‌نقطه و خط فاصله و / (مرز دو مصراع) به مکث تبدیل."""
    for _ in range(3):
        text = re.sub(r"\s*\([^()]*[A-Za-z][^()]*\)", "", text)
    text = text.replace("DNA", "دی‌اِن‌اِی")
    text = re.sub(r"\s/\s", "، ", text)  # در این کتاب «/» مرز دو مصراع شعر است؛ مکث، نه «یا»
    return text

def speakable_en(text):
    """متن انگلیسی برای گوش: سال تنها داخل پرانتز حذف، / به or."""
    text = re.sub(r"\s*\((?:\d{3,4}(?:[–-]\d{2,4})?)\)", "", text)
    return re.sub(r"\s/\s", " or ", text)

def ssml_marks(x):
    """مکث‌های داخل بند، بعد از escape: پایان نقل‌قول، دونقطه، سه‌نقطه، خط فاصله."""
    if LANG == "en":
        x = re.sub(r"(\.\.\.|…)", r'<break time="400ms"/>', x)
        x = re.sub(r":\s", r':<break time="250ms"/> ', x)
        return re.sub(r"\s?[—–]\s", r'<break time="250ms"/> ', x)
    x = re.sub(r"([؟?!.])»(?=\s*\S)", r'\1»<break time="550ms"/>', x)
    x = re.sub(r"»([:،])", r'»\1<break time="300ms"/>', x)
    x = re.sub(r":\s", r':<break time="350ms"/> ', x)
    x = re.sub(r"(\.\.\.|…)", r'<break time="450ms"/>', x)
    x = re.sub(r"\s[—–]\s", r'<break time="300ms"/> ', x)
    return x

def XL(): return "en-US" if LANG == "en" else "fa-IR"

def chunks(text):
    paras, cur, out = text.split("\n\n"), "", []
    for p in paras:
        if len(cur) + len(p) + 2 > MAX_CHARS and cur:
            out.append(cur); cur = ""
        while len(p) > MAX_CHARS:
            cut = p.rfind(". " if LANG == "en" else "، ", 0, MAX_CHARS)
            cut = cut if cut > 500 else MAX_CHARS
            out.append(p[:cut]); p = p[cut:]
        cur = (cur + "\n\n" + p) if cur else p
    if cur: out.append(cur)
    return out

def synth(text, voice, rate):
    key = os.environ["AZURE_SPEECH_KEY"]
    parts = []
    for x in [y.strip() for y in text.split("\n\n") if y.strip()]:
        if x.startswith("§"):  # عنوان: مکث بلند پیش و پس از آن
            parts.append(f'<break time="900ms"/><p>{ssml_marks(escape(x[1:].strip()))}</p><break time="1300ms"/>')
        else:
            parts.append(f'<p>{ssml_marks(escape(x))}</p><break time="{PARA_BREAK}"/>')
    ssml = (f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="{XL()}">'
            f'<voice name="{VOICES[voice]}"><mstts:silence type="Sentenceboundary" value="{SENT_BREAK}"/>'
            f'<prosody rate="{rate}">{"".join(parts)}</prosody></voice></speak>')
    req = urllib.request.Request(f"https://{REGION}.tts.speech.microsoft.com/cognitiveservices/v1",
        data=ssml.encode("utf-8"), method="POST", headers={
            "Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": FORMAT, "User-Agent": "nafas-amigh-audio"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 4:
                time.sleep(5 * (attempt + 1)); continue
            raise SystemExit(f"Azure خطا داد: {e.code}")
    raise SystemExit("Azure جواب نداد")

def pieces(only):
    for f in sorted(TEXT.glob("[vs][0-9][0-9]/*/p[0-9][0-9].md")):
        vol, part, p = f.parts[-3], f.parts[-2], f.stem
        pid = f"{vol}-{part}-{p}"
        if only and not any(pid.startswith(o) for o in only):
            continue
        yield vol, pid, f

# ───── خودآزمایی فهرست تلفظ:  python3 tools/tts/make_audio.py --selftest ─────
_OLD_RULES = [("هوس", "هَوَس"), ("خلأ", "خَلَأ"), ("|کج", "کَج"), ("|مفت", "مُفت")]

def _legacy_spoken(text):
    """متن گفتاری به روش پیش از قاعده‌های بافتی (چهار قاعدهٔ قدیمی و «/» = «یا»)، برای مقایسه."""
    for a, b in _OLD_RULES:
        if a.startswith("|"):
            text = re.sub(r"(?<![\u0600-\u06FF])" + re.escape(a[1:]) + r"(?![\u0600-\u06FF])", b, text)
        else:
            text = text.replace(a, b)
    for _ in range(3):
        text = re.sub(r"\s*\([^()]*[A-Za-z][^()]*\)", "", text)
    text = text.replace("DNA", "دی‌اِن‌اِی")
    return re.sub(r"\s/\s", " یا ", text)

def selftest():
    ok = True
    def check(name, got, want):
        nonlocal ok
        good = got == want; ok = ok and good
        print(("✓ " if good else "✗ ") + name + ("" if good else f"\n    شد:   {got}\n    باید: {want}"))
    old = list(_OLD_RULES)
    # ۱) قاعده‌های قدیمی مثل قبل
    check("قاعده‌های قدیمی مثل قبل", apply_lex("هوس کرد. خلأ بود. کج نشست و کجا رفت؟ مفت نیست، مفتی هم نیست.", old),
          "هَوَس کرد. خَلَأ بود. کَج نشست و کجا رفت؟ مُفت نیست، مفتی هم نیست.")
    check("کلمهٔ کامل پیش از ، و ؟ هم می‌گیرد (ایراد قدیمی)", apply_lex("کج، کج؟ کج‌تر. کجا", old), "کَج، کَج؟ کَج‌تر. کجا")
    # ۲) قاعدهٔ بافتی بر قاعدهٔ کلمه‌ای مقدم است
    r = [("|مرد", "مَرد"), ("پدرم مرد", "پدرم مُرد"), ("پدرم مرد خوبی", "پدرم مَردِ خوبی")]
    check("قاعدهٔ بافتی جلوتر از قاعدهٔ کلمه", apply_lex("پدرم مرد. آن مرد آمد.", r), "پدرم مُرد. آن مَرد آمد.")
    check("عبارت بلندتر جلوتر از کوتاه‌تر", apply_lex("پدرم مرد خوبی بود.", r), "پدرم مَردِ خوبی بود.")
    check("نشانه‌گذاری کنار عبارت مانع نیست", apply_lex("«پدرم مرد،» گفت.", r), "«پدرم مُرد،» گفت.")
    # ۳) هیچ قاعده‌ای وسط کلمهٔ بلندتر نمی‌گیرد
    r = [("|کرم", "کِرم"), ("در گل", "در گِل"), ("||دی", "دِی")]
    check("«کرم» در «مکرم» و «کرمان» نمی‌گیرد", apply_lex("مکرم از کرمان کرم آورد", r), "مکرم از کرمان کِرم آورد")
    check("عبارت وسط کلمه نمی‌گیرد", apply_lex("مادر گل خرید؛ در گل‌ها گشت؛ در گلدان؛ در گل ماند.", r), "مادر گل خرید؛ در گل‌ها گشت؛ در گلدان؛ در گِل ماند.")
    check("«||» با نیم‌فاصله نمی‌گیرد", apply_lex("دی آمد. دی‌ان‌ای. دیروز.", r), "دِی آمد. دی‌ان‌ای. دیروز.")
    check("«/» میان دو مصراع مکث است، نه «یا»", speakable("توانا بود هر که دانا بود / ز دانش دل پیر برنا بود"), "توانا بود هر که دانا بود، ز دانش دل پیر برنا بود")
    # ۴) همهٔ کتاب: تکه‌ای که هیچ کلیدی ندارد باید بایت به بایت مثل قبل بماند
    rules = lexicon()
    keys = [a.lstrip("|") for a, b in rules]
    same = changed = wrong = 0; chars = 0
    for vol, pid, f in pieces([]):
        t = book_text(f.read_text(encoding="utf-8"))
        new, was = speakable(apply_lex(t, rules)), _legacy_spoken(t)
        if new == was: same += 1; continue
        changed += 1; chars += len(new)
        if not (any(k in t for k in keys) or re.search(r"\s/\s", t) or re.search(r"(?:کج|مفت)[،؛؟]", t)):
            wrong += 1; print("✗ بی هیچ کلیدی عوض شده:", pid)
    ok = ok and wrong == 0
    print(("✓ " if wrong == 0 else "✗ ") + f"همهٔ کتاب: {same} تکه بایت به بایت مثل قبل، {changed} تکه عوض‌شده ({chars} حرف)، {wrong} تکه بی‌دلیل عوض‌شده")
    print("خودآزمایی درست بود." if ok else "خودآزمایی ایراد دارد.")
    return 0 if ok else 1

def main():
    global LANG, TEXT, MANDIR
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    ap = argparse.ArgumentParser()
    ap.add_argument("--voices", default="farid")
    ap.add_argument("--rate", default="-5%")
    ap.add_argument("--only", default="", help="مثلاً v01-c01-p01 یا v01")
    ap.add_argument("--max-chars", type=int, default=600000, help="سقف حرف در این اجرا")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--lang", default="fa", choices=["fa", "en"])
    a = ap.parse_args()
    if a.lang == "en":
        LANG, TEXT, MANDIR = "en", ROOT / "docs" / "en" / "text", ROOT / "tools" / "tts" / "manifest_en"
    voices = [v.strip() for v in a.voices.split(",") if v.strip()]
    only = [o.strip() for o in a.only.split(",") if o.strip()]
    rules = lexicon()
    man = {}
    for mf in MANDIR.glob("*.json"):
        man.update(json.loads(mf.read_text(encoding="utf-8")))
    OUT.mkdir(exist_ok=True)
    spent = made = skipped = 0
    for vol, pid, f in pieces(only):
        text = book_text(f.read_text(encoding="utf-8")); text = speakable_en(text) if LANG == "en" else speakable(apply_lex(text, rules))
        for v in voices:
            k = f"{pid}-{v}"
            h = hashlib.sha256(f"{text}|{v}|{a.rate}|{FORMAT}|{STYLE}|{PARA_BREAK}|{SENT_BREAK}".encode()).hexdigest()[:16]
            if man.get(k, {}).get("h") == h:
                skipped += 1; continue
            if spent + len(text) > a.max_chars:
                print(f"به سقف این اجرا رسیدیم ({spent} حرف). بقیه در اجرای بعد."); break
            if a.dry:
                spent += len(text); made += 1; continue
            try:
                audio = b"".join(synth(c, v, a.rate) for c in chunks(text))
            except (SystemExit, OSError) as e:  # مثلاً تمام شدن اعتبار: آنچه ساخته شده بماند و ثبت شود
                print(f"⛔ ایستاد در {k}: {e}"); break
            name = f"{k}.mp3"
            (OUT / vol).mkdir(exist_ok=True)
            (OUT / vol / name).write_bytes(audio)
            man[k] = {"h": h, "vol": vol, "file": name, "chars": len(text), "bytes": len(audio)}
            spent += len(text); made += 1
            print(f"✓ {name} ({len(text)} حرف)")
        else:
            continue
        break
    if not a.dry:
        MANDIR.mkdir(exist_ok=True)
        for vol in sorted({x["vol"] for x in man.values()}):
            part = {k: x for k, x in man.items() if x["vol"] == vol}
            (MANDIR / f"{vol}.json").write_text(json.dumps(part, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    print(f"ساخته شد: {made} · بی‌تغییر: {skipped} · حرف مصرف‌شده: {spent}")

if __name__ == "__main__":
    main()
