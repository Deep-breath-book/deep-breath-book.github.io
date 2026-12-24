"""قفسهٔ اول انگلیسی (img/shelf-en.webp) از روی همان قفسهٔ فارسی؛ فقط نوشته‌ها عوض می‌شوند. هیچ نقش تازه‌ای ساخته نمی‌شود.

اجرا: python3 tools/app2_en/make_shelf.py [پوشهٔ خروجی؛ بی آن، سر جای خودشان]      نیاز: opencv-python، numpy، scipy، Pillow، fonttools+brotli، و cwebp
ورودی‌ها (shelf-src/): نسخهٔ پرکیفیت سه قفسه، پیش از سبک‌کردن در کامیت 72771a7.
 ۱. تاج: «نفس عمیق» برداشته می‌شود. چوبِ پشت آن از دو قفسهٔ «نفس دوم» می‌آید که همان تخته را بی این نوشته دارند (جابه‌جایی کمتر از دو پیکسل: W).
 ۲. «Deep Breath» با EB Garamond (هم‌خانوادهٔ حروف Second Wind). رنگ، لبه و سایهٔ حروف حدسی نیست: رابطهٔ «شکل حرف → رنگ» از خود «نفس عمیق» همین عکس یاد گرفته می‌شود.
 ۳. نام فارسی عطف‌ها و «جلد یکم…» پاک، جای کتاب‌ها چپ‌به‌راست (جلد ۱ سمت چپ)، بعد نام انگلیسی.
"""
import os, subprocess, sys, tempfile
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, shift as ndshift
H = os.path.dirname(os.path.abspath(__file__)); S0 = os.path.join(H, "..", "app2", "img"); TMP = tempfile.mkdtemp(); rng = np.random.default_rng(7)
N = ["Inhale", "Three Lenses", "The Black Box", "The Depths\nWithin", "The Red Line", "Exhale", "The Human\nHive", "The Chess\nof Power", "Give and Take", "A Speck in\nthe Galaxy"]
O = "One Two Three Four Five Six Seven Eight Nine Ten".split()
def load(n): return np.asarray(Image.open(f"{H}/shelf-src/{n}.webp").convert("RGB")).astype(np.float64)
def font(n, z, w):
    p = f"{TMP}/{n}.ttf"
    if not os.path.exists(p): f = TTFont(f"{H}/img/{n}.woff2"); f.flavor = None; f.save(p)
    f = ImageFont.truetype(p, z); f.set_variation_by_axes([w]); return f

# ---------- برداشتن نوشته ----------
def low(im, valid, sig=11):                        # روشنایی نرم تخته، فقط از پیکسل‌های بی‌نوشته
    w = gf(valid.astype(float), sig) + 1e-9; return np.stack([gf(im[..., k] * valid, sig) / w for k in range(3)], -1)
def mix(im, new, mask): a = np.clip(gf(dil(mask, 2).astype(float), 1.2), 0, 1)[..., None]; return im * (1 - a) + new * a
def borrow(im, src, mask, valid): return mix(im, src + low(im - src, valid & ~dil(mask, 3)), mask)     # بافت از src، روشنایی از im
def grain(im, valid, mask, sig, lsig=11, amp=.85):                 # بی منبع: روشنایی اطراف + نویز هم‌اندازهٔ بافت اطراف
    v = valid & ~dil(mask, 2); hp = im - gf(im, (3, 3, 0)); s = np.std(hp[v], 0); m = hp[v].mean(1).std(); n = gf(rng.normal(size=mask.shape), sig); n = n / n.std() * m * amp
    return mix(im, low(im, v, lsig) + n[..., None] * (s / s.mean()), mask)
def dil(m, r): return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0
def comps(im, thr, box, pick):                   # تکه‌های روشن (حرف‌ها) درون box که pick قبولشان دارد
    x0, y0, x1, y1 = box; m = im[y0:y1, x0:x1, 0] > thr; k, l, s, c = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4); o = np.zeros(im.shape[:2], bool)
    for i in range(1, k):
        if pick(s[i], c[i]): o[y0:y1, x0:x1] |= l == i
    return o

# ---------- ۱. تاج ----------
fa = load("shelf-fa"); HH, WW = fa.shape[:2]
W = {"second-fa": [[1.0004852, .0025245610, -1.4215648], [.00017373679, .99540359, .80861104]], "second-en": [[1.0009356, .0024166210, -1.7258731], [.00016590666, .99531662, .79326564]]}
reg = {k: cv2.warpAffine(load(k), np.array(v), (WW, HH), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE) for k, v in W.items()}
CB = (280, 60, 680, 260); seeds = {"fa": [(305, 49), (280, 57), (128, 103), (121, 68), (238, 111), (142, 130)], "second-fa": [(301, 52), (276, 54), (99, 97), (167, 95), (138, 99), (236, 114)]}
def near(L): return lambda s, c: s[4] > 40 and any(abs(c[0] - x) < 3 and abs(c[1] - y) < 3 for x, y in L)
T = comps(fa, 135, CB, near(seeds["fa"])); T2 = comps(reg["second-fa"], 135, CB, near(seeds["second-fa"]))
T3 = comps(reg["second-en"], 135, CB, lambda s, c: 90 < c[1] < 114 and 60 < c[0] < 330 and s[4] > 100 or (abs(c[0] - 272) < 3 and abs(c[1] - 85) < 3))
def halo(m, r=8): d = dil(m, r); return d | np.roll(d, 3, 0) | np.roll(d, 6, 0)    # سایه پایین حرف بلندتر است
panel = cv2.fillPoly(np.zeros((HH, WW), np.uint8), [np.array([[334, 170], [340, 118], [372, 102], [440, 108], [468, 92], [500, 108], [575, 100], [596, 130], [594, 158], [548, 176], [520, 210], [415, 210], [360, 200]])], 1) > 0
def wood(im): return panel & ~dil(im[..., 0] > 112, 3)               # تختهٔ خالی: نه نوشته، نه ساقه
en2 = grain(reg["second-en"], wood(reg["second-en"]), halo(T3), (4, .7))          # فقط زیر Second Wind؛ بقیه چوب واقعی است
fa2 = borrow(reg["second-fa"], en2, halo(T2), wood(reg["second-fa"]) & wood(en2))
tip = np.zeros((HH, WW), bool); tip[88:114, 570:592] = True      # نوک ساقه‌ای که زیر نقطهٔ نون مانده بود
plate = borrow(fa, fa2, halo(T) | tip, wood(fa) & wood(fa2))

# ---------- ۲. دستور کنده‌کاری ----------
S = 6
def up(a): return cv2.resize(a, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
def feats(hi, box):                               # hi: ماسک بزرگ‌شدهٔ حرف (S برابر) در box
    sd = (edt(hi) - edt(~hi)) / S; sd = gf(sd, S * .2); gy, gx = np.gradient(sd); q = np.hypot(gx, gy) + 1e-6; gx, gy = gx / q, gy / q
    dn = lambda a: cv2.resize(a.astype(np.float64), None, fx=1 / S, fy=1 / S, interpolation=cv2.INTER_AREA)
    d = np.clip(dn(sd), -10, 5); cx, cy = dn(gx), dn(gy); cov = dn(hi.astype(np.float64))
    R = [np.exp(-((d - t) / .36) ** 2) for t in np.arange(-10, 5.1, .5)]; F = []
    for r in R: F += [r, r * cx, r * cy, r * cx * cy, r * (cx * cx - cy * cy)]
    F += [cov]
    for dy in range(-10, 5, 2):
        for dx in range(-6, 7, 3): F.append(ndshift(gf(cov, 1.3), (-dy, -dx), order=1))
    return np.stack(F, -1), cov, d
x0, y0, x1, y1 = CB; sub = (slice(y0, y1), slice(x0, x1))
lum = fa[sub][..., 0]; soft = np.where(dil(T, 2)[sub], lum, 60.); hiT = up(soft) > 132
X, cT, dT = feats(hiT, CB); Y = fa[sub] - plate[sub]; use = halo(T, 9)[sub] & ~(dil(fa[..., 0] > 135, 3) & ~halo(T, 4))[sub]
Xu, Yu = X[use], Y[use]; coef = np.linalg.solve(Xu.T @ Xu + .15 * np.eye(Xu.shape[1]), Xu.T @ Yu)
res = Yu - Xu @ coef; face = (dT > 2.2)[sub if dT.shape == fa.shape[:2] else slice(None)]
facestd = np.std((Y - X @ coef)[dT > 2.2], 0)
print("recipe residual rms:", np.sqrt((res ** 2).mean()).round(2), "face grain:", facestd.round(2))
def engrave(base, text, cx, baseline, cap, width, w=700, fat=0):
    x0, y0, x1, y1 = CB; f = font("garamond", 60 * S, w); m = Image.new("L", (6000, 900), 0); ImageDraw.Draw(m).text((300, 600), text, font=f, fill=255, anchor="ls"); a = np.asarray(m) > 127
    ch = Image.new("L", (900, 900), 0); ImageDraw.Draw(ch).text((100, 600), "D", font=f, fill=255, anchor="ls"); capn = 600 - ch.getbbox()[1]
    xs = np.nonzero(a.any(0))[0]; l, r = xs[0], xs[-1] + 1; ky = cap * S / capn; kx = width * S / (r - l)
    M = np.array([[kx, 0, (cx - x0 - width / 2) * S - l * kx], [0, ky, (baseline - y0) * S - 600 * ky]])
    hi = cv2.warpAffine(np.asarray(m).astype(np.float32), M, ((x1 - x0) * S, (y1 - y0) * S), flags=cv2.INTER_AREA) > 127
    if fat: hi = (edt(hi) - edt(~hi)) / S > -fat
    hi = gf(hi.astype(np.float64), S * .3) > .5     # گوشه‌ها کمی نرم، مثل ابزار
    X, cov, d = feats(hi, CB); D = X @ coef; n = gf(rng.normal(size=cov.shape), (1.6, .8)); D += (n / n.std() * cov)[..., None] * facestd * .35
    D *= np.clip((d + 10) / 3, 0, 1)[..., None]; o = base.copy(); o[sub] += D; return o
crown = engrave(plate, "Deep Breath", 464.5, 174.5, 42, 229, 700, .3)
if os.environ.get("DBG"):
    sv = lambda n, a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[sub]).resize((1600, 800), 3).save(f"/tmp/w/{n}.png"); sv("d_plate", plate); sv("d_crown", crown); sv("d_fa", fa)
    chk = plate.copy(); chk[sub] += X @ coef; sv("d_self", chk)

# ---------- ۳. کتاب‌ها ----------
CX = [[218.5, 344.5, 468, 593, 717.5], [219.5, 345.5, 468.5, 594, 717]]; CY = [735, 1213]; o = crown
def box(x0, y0, x1, y1): m = np.zeros((HH, WW), bool); m[int(y0):int(y1), int(x0):int(x1)] = True; return m
c7 = CX[1][3]; ys = slice(1250, 1304); xs = np.arange(int(c7) + 5, int(c7) + 40); o[ys, xs[0]:xs[-1] + 1] = o[ys][:, 1186 - xs]   # سرکش «کندوی» از قاب بیرون زده بود: قابِ آینه‌ای همان عطف
for r in (0, 1):
    for cx in CX[r]:
        q = box(cx - 31, CY[r] - 58, cx + 30, CY[r] + 55) | box(cx - 19, CY[r] - 74, cx + 20, CY[r] + 72); lv = o[..., 0]; med = np.median(o[q], 0)
        t = q & ((o - med).max(-1) > 34) & (lv > 90); t = dil(t, 3); t = (t | np.roll(t, 2, 0)) & q
        o = np.where(q[..., None], grain(o, q, t, (1, 1), 7, .5), o)
for y0, y1, a, b in ((959, 981, 160, 780), (1440, 1461, 160, 780)):           # «جلد یکم…» روی تخته
    q = box(a, y0 - 3, b, y1 + 3); t = box(a, y0, b, y1) & (o[..., 0] > 165) & (o[..., 1] > 120); t = dil(t, 4) & box(a, y0, b, y1)
    o = np.where(q[..., None], grain(o, q, t, (.6, 5), (.8, 16), .6), o)
src = o.copy()
for r, (y0, y1) in enumerate(((532, 951), (1008, 1431))):    # جلد ۱ سمت چپ: جای ستون‌ها عوض می‌شود، بی آینه‌کردن
    for i in range(5):
        d = CX[r][i]; g = CX[r][4 - i]; k = int(round(g - d)); x0_, x1_ = int(d - 61.5), int(d + 62.5); a = np.zeros((HH, WW)); a[y0:y1, x0_:x1_] = 1; a = gf(a, (1.2, .8))[..., None]
        o = o * (1 - a) + np.roll(src, -k, 1) * a
im = Image.fromarray(np.clip(o + .5, 0, 255).astype(np.uint8))
def stamp(L, cx, cy, col=(243, 214, 140)):                   # همان رنگ و سایهٔ عطف‌های پیشین
    m = Image.new("L", im.size, 0); m.paste(L, (round(cx - L.width / 2), round(cy - L.height / 2)))
    im.paste(Image.new("RGB", im.size, (15, 8, 0)), (1, 2), m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: int(v * .9))); im.paste(Image.new("RGB", im.size, col), (0, 0), m)
for i in range(10):
    ls = N[i].split("\n"); L = Image.new("L", (250, 80), 0); z = 36 if len(ls) == 1 else 30
    while max(font("cormorant", z, 700).getbbox(t)[2] for t in ls) > 134: z -= 1
    f = font("cormorant", z, 700); d = ImageDraw.Draw(L)
    for k, t in enumerate(ls): d.text((125, 40 + (k - (len(ls) - 1) / 2) * z * .86), t, font=f, fill=255, anchor="mm")
    x = CX[i // 5][i % 5]; stamp(L.rotate(-90, expand=True), x, CY[i // 5])
    L = Image.new("L", (160, 40), 0); ImageDraw.Draw(L).text((80, 20), "Volume " + O[i], font=font("cormorant", 19.5, 700), fill=255, anchor="mm"); stamp(L, x, (968, 1447)[i // 5])
def save(im, name, home):
    out = os.path.join(sys.argv[1] if len(sys.argv) > 1 else home, name); im.save(f"{TMP}/o.png"); subprocess.run(["cwebp", "-quiet", "-q", "75", "-sharp_yuv", f"{TMP}/o.png", "-o", out], check=True); print(out, im.size, os.path.getsize(out))
save(im, "shelf-en.webp", f"{H}/img")

# ---------- ۴. دو قفسهٔ «نفس دوم»: همان تاجِ قفسهٔ اول ----------
# برگ کوچکِ پایین راست، که فقط قفسهٔ اول داشت، به هر دو می‌رود؛ انگلیسی به جای ساقه‌های بیضی خودش همان ساقه و برگ‌های سه قفسهٔ دیگر را می‌گیرد و «Second Wind» با همان دستور و همان بلندی «Deep Breath» کنده می‌شود.
def poly(P): return cv2.fillPoly(np.zeros((HH, WW), np.uint8), [np.array(P)], 1) > 0
sprig = poly([[537, 226], [541, 214], [545, 186], [566, 178], [579, 188], [574, 206], [556, 222]])
second_fa = borrow(reg["second-fa"], fa, sprig, wood(reg["second-fa"]) & wood(fa)); bare = borrow(fa2, fa, sprig, wood(fa2) & wood(fa))
for k, new, m in (("second-fa", second_fa, dil(sprig, 4)), ("second-en", engrave(bare, "Second Wind", 465.5, 174.5, 42, 233, 700, .3), box(312, 82, 628, 226))):
    A = np.array(W[k]); back = lambda a: cv2.warpAffine(a, A, (WW, HH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); a = np.clip(back(gf(m.astype(float), 1.5)), 0, 1)[..., None]
    save(Image.fromarray(np.clip(load(k) * (1 - a) + back(new) * a + .5, 0, 255).astype(np.uint8)), k + ".webp", S0)
