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
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, gaussian_filter1d, shift as ndshift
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

# ---------- ۴. دو قفسهٔ «نفس دوم»: تاج بلند، همان تاجِ قفسهٔ اول (پایهٔ بخش ۵) ----------
# برگ کوچکِ پایین راست، که فقط قفسهٔ اول داشت، به هر دو می‌رود؛ انگلیسی به جای ساقه‌های بیضی خودش همان ساقه و برگ‌های سه قفسهٔ دیگر را می‌گیرد و «Second Wind» با همان دستور و همان بلندی «Deep Breath» کنده می‌شود.
def poly(P): return cv2.fillPoly(np.zeros((HH, WW), np.uint8), [np.array(P)], 1) > 0
sprig = poly([[537, 226], [541, 214], [545, 186], [566, 178], [579, 188], [574, 206], [556, 222]])
second_fa = borrow(reg["second-fa"], fa, sprig, wood(reg["second-fa"]) & wood(fa)); bare = borrow(fa2, fa, sprig, wood(fa2) & wood(fa))
TALL = os.environ.get("TALL") == "1"

# ---------- ۵. تاج کوتاه و فانوس ----------
# قفسهٔ دوم زیر قفسهٔ اول می‌ایستد: تاجش تیری کوتاه و صاف است و چراغش فانوس مشبک قفسهٔ قدیم (shelf-src/lantern.webp). هیچ نقش تازه‌ای ساخته نمی‌شود:
# ابزار بالا = لبهٔ بیرونی تاج بلند، بازشده روی خط راست؛ ابزار پایین = ابزار سر ستون‌ها، ادامه‌داده؛ تخته = چوب پشت نام؛ شاخه و گل و نام = همان‌ها، چرخیده و یکنواخت کوچک‌شده.
# ستون‌ها، کتاب‌ها و پایه دست نمی‌خورند. تاج بلند پیشین: TALL=1 python3 tools/app2_en/make_shelf.py پوشه
YT, YB, Y0 = 246, 394, 224; COR = 27                   # سر و ته تیر، برش بالای عکس (مضرب ۱۶، هم‌تراز با خانه‌های webp)، بلندی ابزار بالا
def wmask(im): return im[..., 0] > im[..., 2] + 12
def samp(im, x, y): return cv2.remap(im.astype(np.float32), np.float32(x), np.float32(y), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float64)
def low2(im, v, a, b):                                # مثل low، ولی جای خالی بزرگ را با محوی پهن‌تر پر می‌کند
    c = np.clip(gf(v.astype(float), a) * 2.5, 0, 1)[..., None]; c = c * c * (3 - 2 * c); return low(im, v, a) * c + low(im, v, b) * (1 - c)
def g1(a, s, ax): return gaussian_filter1d(a, s, axis=ax, mode="nearest")
def unroll(t):                                        # ابزار لبهٔ بیرونی تاج بلند، بازشده روی خط راست: (ردیف، طول)
    x = np.arange(48, 890); m = wmask(gf(t, (.6, .6, 0))); top = m.argmax(0)[x].astype(float); segs = []
    for a, b in ((172, 268), (300, 440), (496, 636), (668, 764)):
        xs = np.arange(a, b); ys = g1(top[xs - 48], 5, 0); L = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]; s = np.arange(0, L[-1], 1.)
        px, py = np.interp(s, L, xs), np.interp(s, L, ys); dx, dy = g1(np.gradient(px), 6, 0), g1(np.gradient(py), 6, 0); q = np.hypot(dx, dy); nx, ny = -dy / q, dx / q; r = np.arange(COR)[:, None] - .5
        S = samp(t, px + r * nx, py + r * ny); off = np.zeros(len(s))
        for _ in range(3):                            # ردیف‌ها دقیق روی هم: موج ریز خط لبه گرفته می‌شود
            ref = g1(S, 25, 1).mean(-1); c = np.arange(-2.5, 2.6, .25); E = np.stack([np.abs(samp(t, px + (r + off + q_) * nx, py + (r + off + q_) * ny).mean(-1) - ref)[1:].mean(0) for q_ in c]); off = off + g1(c[g1(E, 3, 1).argmin(0)], 3, 0); S = samp(t, px + (r + off) * nx, py + (r + off) * ny)
        segs.append((S, np.abs(dy / dx)))
    return segs
def run(segs, n, F=22):                               # رگه‌ها (نسبت به نیم‌رخ) پشت هم، با محوشدن در هم؛ کشیده نمی‌شود
    out = None
    for S in segs:
        l_ = S.mean(-1, keepdims=True); R = np.clip((l_ + 12) / (g1(l_, 16, 1) + 12), .75, 1.3); R = g1(R, 1.4, 1)[:, 6:-6]
        if out is None: out = R; continue
        w = np.linspace(0, 1, F)[None, :, None]; out = np.concatenate([out[:, :-F], out[:, -F:] * (1 - w) + R[:, :F] * w, R[:, F:]], 1)
    while out.shape[1] < n:
        R = out[:, ::-1]; w = np.linspace(0, 1, F)[None, :, None]; out = np.concatenate([out[:, :-F], out[:, -F:] * (1 - w) + R[:, :F] * w, R[:, F:]], 1)
    return out[:, :n]
def poly1(P): return cv2.fillPoly(np.zeros((HH, WW), np.uint8), [np.array(P, np.int32)], 1) > 0
VL = [[92, 350], [96, 330], [112, 296], [128, 262], [150, 248], [170, 240], [178, 240], [186, 228], [196, 220], [212, 216], [228, 219], [231, 228], [240, 236], [243, 226], [262, 224], [284, 220], [297, 212], [306, 208], [314, 214], [316, 220], [324, 218], [330, 222], [326, 240], [300, 252], [292, 276], [272, 276], [256, 292], [234, 292], [212, 292], [196, 304], [172, 318], [158, 338], [146, 360], [134, 369], [106, 366], [82, 362], [82, 346]]
FL = [[203, 192], [246, 165], [276, 154], [304, 166], [312, 190], [304, 216], [276, 223], [250, 212], [236, 207], [206, 210]]
def carve(t, P, ang, sc, src, dst, B, shade):          # یک تکه نقش: برش، چرخش و کوچک‌شدن یکنواخت، نشاندن روی تختهٔ تازه با سایهٔ خودش
    pm = poly1(P); ex = np.maximum(gf(t, (.5, .5, 0)) - low(t, (t[..., 0] < 112) & wmask(t), 9), 0); br = (ex[..., 0] > 42) & (ex[..., 1] > TG) & pm & ~np.any([poly1(p) for p in SPOT], 0); br = cv2.morphologyEx(br.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0; br = comps_big(br, 14, pm & ~cv2.erode(pm.astype(np.uint8), np.ones((3, 3))).astype(bool)); v = (t[..., 0] < 112) & wmask(t)
    lo = low(t, v & ~dil(br, 3), 9); a = gf(dil(br, 4).astype(float), 1.3) * gf(dil(pm, 3).astype(float), 1); a = np.clip(a, 0, 1)
    M = cv2.getRotationMatrix2D(src, ang, sc); M[:, 2] += np.array(dst) - np.array(src); wa = lambda z: cv2.warpAffine(z, M, (WW, HH), flags=cv2.INTER_AREA if sc < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    hi = gf(dil(br, 1).astype(float), .7)[..., None]; d0 = t - lo; d = wa(d0 * hi + np.minimum(d0, 0) * (1 - hi)); A = np.clip(wa(a), 0, 1)[..., None]; f = np.clip(shade, 0, 1)[..., None]
    return B * (1 - A) + (lowB * f + d * (.35 + .65 * f)) * A
TG = 42; SPOT = [[[749, 246], [762, 246], [762, 266], [752, 262]], [[805, 265], [814, 265], [813, 280], [806, 283]], [[722, 219], [735, 219], [734, 227], [725, 231]]]    # لکه‌های روشن تخته، نه نقش
def comps_big(m, n, rim):                             # تکه‌های ابزار که به لبهٔ برش چسبیده‌اند دور ریخته می‌شوند
    k, l, s, c = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8); return np.isin(l, [i for i in range(1, k) if s[i][4] >= n and (s[i][4] > 700 or not (rim & (l == i)).any())])
def flat(t, plate, D, sc, cx, cy, dcx, dcy):
    global lowB
    yy, xx = np.mgrid[0:HH, 0:WW].astype(float); o = t.copy()
    # زمینهٔ سرمه‌ای
    nv = ~dil((t.max(-1) > 48) | (t[..., 0] > t[..., 2]), 4) & ((xx < 60) | (xx > 875) | (yy < 330)); bg = low2(t, nv, 26, 130); bg[:60] = bg[60]
    # تخته: چوبِ بی‌نوشتهٔ پشت نام، آینه‌وار دنبال هم
    T0 = plate[112:192, 372:538]; T0 = T0 / (gf(T0, (14, 14, 0)) + 1); T0 = np.clip(T0, .75, 1.3); tw = T0.shape[1]; th = T0.shape[0]
    ix = (np.arange(WW) - 372) % (2 * tw); ix = np.where(ix >= tw, 2 * tw - 1 - ix, ix); iy = (np.arange(HH) - (YT + COR)) % (2 * th); iy = np.where(iy >= th, 2 * th - 1 - iy, iy)
    base = np.array([82., 38., 19.]); lowB = np.broadcast_to(base, (HH, WW, 3)); top, bot = YT + COR, 371
    sh = 1 - .62 * np.exp(-np.clip(yy - top, 0, 99) / 6.5) - .22 * np.exp(-np.clip(bot - yy, 0, 99) / 3.5); xl, xr = 67., 868.
    e = np.minimum(xx - xl, xr - xx); sh = sh * (1 - .5 * np.exp(-np.clip(e, 0, 99) / 5)); B = base * T0[iy][:, ix] * np.clip(sh, 0, 1)[..., None]
    for P, a, s, sp, dp in CARVE(t): B = carve(t, P, a, s, sp, dp, B, sh)
    M = np.array([[sc, 0, dcx - sc * cx], [0, sc, dcy - sc * cy]]); B += cv2.warpAffine(D, M, (WW, HH), flags=cv2.INTER_AREA)
    def put(o, im, a): a = np.clip(a, 0, 1)[..., None]; return o * (1 - a) + im * a
    o = put(o, bg, (yy < 371).astype(float) * 1.); o = put(o, B, np.clip(e + .5, 0, 1) * ((yy >= top - 2) & (yy < 372)))
    o = put(o, bg, gf(((yy >= 371) & (yy < 384) & ((xx < 67) | (xx > 868)) & (t[..., 0] < 46) & ((xx < 62) | (xx > 873) | (yy < 377))).astype(float), .6))
    # دیوار پشت: چراغ برداشته، روشنایی تازه، فانوس
    o = lantern(o, t, xx, yy)
    # ابزار پایین: همان ابزار سر ستون‌ها، یکسره
    segs = unroll(t); R = run([s for s, _ in segs], 900)
    pl, pr = t[371:YB, 112:142].mean(1), t[371:YB, 797:825].mean(1); n = YB - 371; xs = np.arange(118, 818); w = ((xs - 118) / 699.)[None, :, None]
    prof = pl[:, None] * (1 - w) + pr[:, None] * w; Rb = R[2:2 + n, ::-1][:, 60:60 + len(xs)]; strip = prof * (1 + (Rb - 1) * .8)
    a = np.clip(np.minimum(xs - 118, 817 - xs) / 22., 0, 1)[None, :, None]; o[371:YB, 118:818] = o[371:YB, 118:818] * (1 - a) + strip * a
    # ابزار بالا: نیم‌رخ لبهٔ بیرونی تاج بلند
    P = np.mean([np.average(s, axis=1, weights=np.exp(-(k / .5) ** 2)) for s, k in segs], 0); C = P[:, None] * R[:, 20:20 + 860]
    r = np.arange(COR); ov = np.interp(r, [0, 3, 8, 13, 16, 19, 23, 26], [4, 0, 1.5, 7, 9, 8, 12, 16]); xc0, xc1 = 48., 887.
    for j in r:
        x = np.arange(WW, dtype=float); L, Rr = xc0 + ov[j], xc1 - ov[j]; e2 = np.minimum(x - L, Rr - x); al = np.clip(e2 + .5, 0, 1)[:, None]; sd = (1 - .55 * np.exp(-np.clip(e2, 0, 99) / 3.5))[:, None]
        row = np.zeros((WW, 3)); row[40:900] = C[j]; y = YT + j; o[y] = o[y] * (1 - al) + row * sd * al
    return o[Y0:]
def CARVE(t):
    mir = lambda P: [[935 - x, y] for x, y in P]
    L = [(VL, -27, .92, (200, 290), (193, 331)), (FL, 0, .92, (276, 193), (328, 321))]
    return L + [(mir(P), -a, s, (935 - p[0], p[1]), (935 - d[0], d[1])) for P, a, s, p, d in L]
LS, LT, LC = .78, 172, 469.6                          # بزرگی فانوس، ردیفی از عکس کهنه که پشت تیر می‌رود، محور
def matte(im):
    x0, y0, x1, y1 = 380, 140, 562, 420; k = 4; c = cv2.resize(im[y0:y1, x0:x1].astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    R = np.array([[480, 30], [535, 30], [545, 16], [560, 27], [585, 27], [600, 25], [618, 27], [640, 31], [655, 45], [678, 74], [688, 87], [702, 88], [718, 84], [730, 74], [745, 78], [770, 95], [790, 130], [800, 142], [815, 163], [840, 200], [880, 224], [925, 233], [960, 226], [990, 206], [1020, 172], [1045, 128], [1060, 105], [1080, 98], [1095, 84], [1110, 68], [1125, 52], [1135, 41], [1150, 42], [1165, 37], [1178, 24], [1186, 15], [1200, 20], [1215, 23], [1228, 17], [1240, 7], [1246, 0]], float)
    h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; r = np.interp(yy[:, 0], (R[:, 0] - 430) / 3 * k, R[:, 1] / 3 * k, right=-99)[:, None]; dx = np.abs(xx - (LC - x0) * k)
    s = r - dx; band = np.interp(yy[:, 0] / k + y0, [195, 215, 260, 265], [2, 6, 6, 6])[:, None]
    g = np.where(s > band, 1, np.where(s < -band, 0, np.where(s > 0, 3, 2))).astype(np.uint8)
    cv2.setRNGSeed(1); cv2.grabCut(np.clip(c, 0, 255).astype(np.uint8), g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    m = ((g == 1) | (g == 3)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = gf(m.astype(float), 4) > .56
    a = np.zeros(im.shape[:2]); a[y0:y1, x0:x1] = cv2.resize(gf(m.astype(np.float64), 1.4), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); return a
def lantern(o, t, xx, yy):
    old = np.asarray(Image.open(f"{H}/shelf-src/lantern.webp").convert("RGB")).astype(np.float64); al = matte(old)
    old = np.pad(old, ((0, HH - old.shape[0]), (0, 0), (0, 0)), mode="edge"); al = np.pad(al, ((0, HH - al.shape[0]), (0, 0)))
    X0, X1, Yb = 163, 772, 611
    lamp = dil(poly1([[455, 246], [481, 246], [481, 290], [502, 335], [548, 372], [562, 402], [550, 430], [512, 452], [484, 472], [484, 508], [452, 508], [452, 472], [422, 452], [386, 430], [374, 402], [386, 372], [432, 335], [455, 290]]), 9)
    reg_ = np.zeros((HH, WW), bool); reg_[393:Yb, X0:X1] = True; v = np.zeros((HH, WW), bool); v[400:606, X0 + 6:X1 - 6] = True; v &= ~lamp
    F = low2(t, v, 12, 34); G = (t + 3) / (low(t, v, 5) + 3)
    G[~v] = 1; sx = slice(370, 566); src = G[510:600, sx]; k = np.arange(393, 510); j = (509 - k) % 180; j = np.where(j >= 90, 179 - j, j); fill = src[j]
    m = gf(dil(lamp, 3).astype(float), 1.5)[393:510, sx, None]; G[393:510, sx] = G[393:510, sx] * (1 - m) + fill * m
    # روشنایی: همان هالهٔ چراغ پیشین، پایین‌تر و به اندازهٔ فانوس
    F2 = samp(F, 467 + (xx - 467) / .92, np.clip(yy - 48, 404, 604)); wx = np.clip(1 - (np.abs(xx - 467) - 190) / 95, 0, 1); wx = wx * wx * (3 - 2 * wx)
    f = (F * (1 - wx[..., None]) + F2 * wx[..., None]); foot = np.interp(yy, [585, 611], [1, .55]); wall = (f * foot[..., None] ** wx[..., None] + 3) * G - 3
    wall *= (1 - .5 * np.exp(-((xx - 467) / 75) ** 2) * np.exp(-(np.clip(yy - 394, 0, 999) / 42) ** 2))[..., None] * ((1 - .6 * np.exp(-np.clip(yy - 394, 0, 999) / 11)) * (.5 + .5 * np.clip((yy - 394) / 85, 0, 1) ** .8))[..., None]
    e = np.clip(np.minimum(xx - X0, X1 - xx) / 26, 0, 1) * np.clip((Yb - yy) / 6, 0, 1) * (yy >= 393); up_ = np.clip((430 - yy) / 30, 0, 1); e = np.maximum(e, np.clip(np.minimum(xx - X0 + 12, X1 + 12 - xx) / 12, 0, 1) * up_ * (yy >= 393)); e = e * e * (3 - 2 * e)
    o = o * (1 - e[..., None]) + wall * e[..., None]
    M = np.array([[LS, 0, 467 - LS * LC], [0, LS, 393 - LS * LT]]); w = lambda z: cv2.warpAffine(z, M, (WW, HH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    cv = al > .97; near_ = low(old, cv, 1.2); old = np.where(cv[..., None], old, near_)      # رنگ لبه از خود فانوس، نه از دیوار کهنه
    A = np.clip(w(al), 0, 1) * (yy >= 393); im = w(old) * (1 - .6 * np.exp(-np.clip(yy - 394, 0, 999) / 9))[..., None]
    return o * (1 - A[..., None]) + im * A[..., None]

yy_, xx_ = np.mgrid[0:HH, 0:WW]; T_KEEP = gf((dil(T2, 8) & ~(((xx_ > 566) & (yy_ < 116) | (yy_ > 206) & (xx_ > 440)) & ~dil(T2, 2))).astype(float), .7)[..., None]    # فقط حرف و سایه‌اش، نه ساقه‌های کنارش
en_txt = engrave(bare, "Second Wind", 465.5, 174.5, 42, 233, 700, .3)
for k, new, m, D, sc, c in (("second-fa", second_fa, dil(sprig, 4), (reg["second-fa"] - fa2) * T_KEEP, .76, (472, 158)), ("second-en", en_txt if TALL else bare, box(312, 82, 628, 226), en_txt - bare, .80, (465.5, 155))):
    A = np.array(W[k]); back = lambda a: cv2.warpAffine(a, A, (WW, HH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); a = np.clip(back(gf(m.astype(float), 1.5)), 0, 1)[..., None]
    t = load(k) * (1 - a) + back(new) * a
    if not TALL: t = flat(t, bare, D, sc, *c, 467, 320)
    save(Image.fromarray(np.clip(t + .5, 0, 255).astype(np.uint8)), k + ".webp", S0)
