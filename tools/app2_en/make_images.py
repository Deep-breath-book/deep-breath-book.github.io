"""جلدها و قفسهٔ سایت انگلیسی: نام انگلیسی روی همان نقش‌ها. نیاز: قلم Cormorant به شکل ttf (آرگومان ۱)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
F = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "..", "app2", "img")
N = ["Inhale", "Three Lenses", "The Black Box", "The Depths Within", "The Red Line", "Exhale", "The Human Hive", "The Chess of Power", "Give and Take", "A Speck in the Galaxy"]
O = ["Volume One", "Volume Two", "Volume Three", "Volume Four", "Volume Five", "Volume Six", "Volume Seven", "Volume Eight", "Volume Nine", "Volume Ten"]
def font(z):
    f = ImageFont.truetype(F, z); f.set_variation_by_axes([700]); return f
def gold(size, box, mask):
    g = Image.new("RGB", size); d = ImageDraw.Draw(g); y0, y1 = box
    for y in range(size[1]):
        t = min(1, max(0, (y - y0) / max(1, y1 - y0))); d.line([(0, y), (size[0], y)], fill=(int(251 - 46 * t), int(231 - 73 * t), int(173 - 101 * t)))
    return g
def put(im, text, cx, cy, mw, mh, z):
    lines = text.split("\n")
    while True:
        f = font(z); bb = [f.getbbox(l) for l in lines]; w = max(b[2] - b[0] for b in bb); lh = z * .92; h = lh * len(lines)
        if w <= mw and h <= mh or z < 9: break
        z -= 1
    m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m); y = cy - h / 2
    for l, b in zip(lines, bb): d.text((cx - (b[2] - b[0]) / 2 - b[0], y + lh / 2), l, font=f, fill=255, anchor="lm"); y += lh
    sh = m.filter(ImageFilter.GaussianBlur(2)); im.paste(Image.new("RGB", im.size, (20, 10, 0)), (1, 2), sh.point(lambda v: int(v * .85)))
    im.paste(gold(im.size, (cy - h / 2, cy + h / 2), m), (0, 0), m); return z
for i in range(10):
    im = Image.open(f"{S}/cover-{i+1:02d}.webp").convert("RGB"); W, HH = im.size
    t = N[i] if len(N[i]) < 14 else {"The Depths Within": "The Depths\nWithin", "The Human Hive": "The Human\nHive", "The Chess of Power": "The Chess\nof Power", "A Speck in the Galaxy": "A Speck in\nthe Galaxy"}.get(N[i], N[i])
    put(im, t, W / 2, .121 * HH, .33 * W, .064 * HH, 52); put(im, O[i], W / 2, .835 * HH, .2 * W, .05 * HH, 26)
    im.save(f"{H}/img/cover-{i+1:02d}.webp", "WEBP", quality=84, method=6)
im = ImageOps.mirror(Image.open(f"{S}/shelf-04.webp").convert("RGB")); W, HH = im.size
for i in range(10):
    cx = 253 + 109.3 * (i % 5); cy = 662 if i < 5 else 1173
    # نام عمودی، از بالا به پایین؛ نام‌های بلند دو خط
    two = {"The Depths Within": "The Depths\nWithin", "The Human Hive": "The Human\nHive", "The Chess of Power": "The Chess\nof Power", "A Speck in the Galaxy": "A Speck in\nthe Galaxy"}
    ls = two.get(N[i], N[i]).split("\n"); L = Image.new("L", (250, 80), 0); z = 34 if len(ls) == 1 else 28
    while max(font(z).getbbox(t)[2] for t in ls) > 134: z -= 1
    f = font(z); lh = z * .86; d = ImageDraw.Draw(L)
    for k, t in enumerate(ls): d.text((125, 40 + (k - (len(ls) - 1) / 2) * lh), t, font=f, fill=255, anchor="mm")
    L = L.rotate(-90, expand=True)
    m = Image.new("L", im.size, 0); m.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)))
    im.paste(Image.new("RGB", im.size, (15, 8, 0)), (1, 2), m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: int(v * .9)))
    im.paste(Image.new("RGB", im.size, (243, 214, 140)), (0, 0), m)
im.save(f"{H}/img/shelf-en.webp", "WEBP", quality=75, method=6)  # 24 Dec: lighter; the shipped file was re-encoded with cwebp -q 75 -sharp_yuv; im.save("/tmp/shelf_en.jpg")
o = Image.new("RGB", (5 * 300, 2 * 400))
for i in range(10): o.paste(Image.open(f"{H}/img/cover-{i+1:02d}.webp").resize((300, 400)), (i % 5 * 300, i // 5 * 400))
o.save("/tmp/cov_en.jpg")
