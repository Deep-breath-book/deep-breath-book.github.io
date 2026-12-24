"""جلدهای سایت انگلیسی: نام انگلیسی روی همان نقش‌ها. نیاز: قلم Cormorant به شکل ttf (آرگومان ۱). قفسه (img/shelf-en.webp) اینجا ساخته نمی‌شود: make_shelf.py."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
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
o = Image.new("RGB", (5 * 300, 2 * 400))
for i in range(10): o.paste(Image.open(f"{H}/img/cover-{i+1:02d}.webp").resize((300, 400)), (i % 5 * 300, i // 5 * 400))
o.save("/tmp/cov_en.jpg")
