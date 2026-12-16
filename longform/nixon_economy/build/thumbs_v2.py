"""Thumbnails B and C (A/B/C test against thumb_A). 1280x720, public-domain sources only.
B: colour Oval Office photo (NARA 66394308), tight emotional crop, dramatic grade, 3-word text.
C: split concept: colour Nixon | cracking gold bar (own 3D render) with a hot split, curiosity text."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
import thumbnails as T

HERE = Path(__file__).resolve().parent
SRC = HERE / "footage" / "thumb" / "backup_oval_office_66394308.jpg"
W, H = T.W, T.H


def grade(im, warm=1.0):
    im = ImageEnhance.Contrast(im).enhance(1.35)
    im = ImageEnhance.Color(im).enhance(1.25)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.06 * warm))); b = b.point(lambda v: int(v * 0.9))
    return Image.merge("RGB", (r, g, b))


def vignette(im, strength=0.75):
    m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
    w, h = im.size
    d.ellipse((-w * 0.15, -h * 0.25, w * 1.15, h * 1.25), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(w // 8))
    dark = ImageEnhance.Brightness(im).enhance(1 - strength)
    return Image.composite(im, dark, m)


def nixon_crop(w, h, face_x=0.36, face_y=0.42, scale=1.0):
    src = Image.open(SRC).convert("RGB")
    fx, fy = 1270, 880                      # face centre in the 2928x2061 original
    cw = int(1500 * scale); ch = int(cw * h / w)
    x0 = int(fx - face_x * cw); y0 = int(fy - face_y * ch)
    return src.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.LANCZOS)


def thumb_b():
    im = vignette(grade(nixon_crop(W, H, 0.30, 0.42, 1.0)), 0.7)
    # dark gradient for the text side
    g = Image.new("L", (W, H)); gd = ImageDraw.Draw(g)
    for x in range(W):
        gd.line((x, 0, x, H), fill=int(max(0, min(235, (x - 560) * 0.6))))
    im = Image.composite(Image.new("RGB", (W, H), T.INK), im, g)
    d = ImageDraw.Draw(im)
    # 3 words that don't repeat the title; no date on screen (the photo is from 1972)
    T.stroke_text(d, (1225, 150), "NO MORE", T.oswald(150), T.WHITE, "ra", 7)
    T.stroke_text(d, (1225, 330), "GOLD", T.oswald(250), T.GOLD, "ra", 9)
    return im


def crack(im, x0, y0, x1, y1, seed=7):
    rnd = random.Random(seed); pts = [(x0, y0)]
    n = 14
    for i in range(1, n):
        t = i / n; pts.append((x0 + (x1 - x0) * t + rnd.uniform(-26, 26), y0 + (y1 - y0) * t + rnd.uniform(-14, 14)))
    pts.append((x1, y1))
    glow = Image.new("RGB", im.size, (0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.line(pts, fill=(255, 120, 20), width=34); glow = glow.filter(ImageFilter.GaussianBlur(18))
    im = Image.blend(im, Image.eval(Image.merge("RGB", [Image.eval(c, lambda v: v) for c in im.split()]), lambda v: v), 0)
    from PIL import ImageChops
    im = ImageChops.add(im, glow)
    d = ImageDraw.Draw(im)
    d.line(pts, fill=(20, 8, 2), width=9); d.line(pts, fill=(255, 210, 120), width=3)
    for i in range(3, n, 3):   # side fractures
        x, y = pts[i]; a = rnd.uniform(-1.2, 1.2); L = rnd.uniform(40, 90)
        d.line((x, y, x + L * math.cos(a), y + L * math.sin(a) + 30), fill=(20, 8, 2), width=4)
    return im


def thumb_c():
    im = Image.new("RGB", (W, H), T.NAVY)
    left = vignette(grade(nixon_crop(620, H, 0.50, 0.38, 0.55)), 0.55)
    im.paste(left, (0, 0))
    sharp = HERE / "out" / "3d" / "bar_macro_sharp.png"   # deep-focus render of our own 3D bar (no depth-of-field blur)
    bar = (Image.open(sharp) if sharp.exists() else T.bar_image()).convert("RGB")
    bar = ImageOps.fit(bar, (680, H), Image.LANCZOS)
    bar = ImageEnhance.Contrast(bar).enhance(1.25); bar = ImageEnhance.Color(bar).enhance(1.3)
    bar = crack(bar, 120, 330, 560, 715)
    im.paste(bar, (600, 0))
    d = ImageDraw.Draw(im)
    for i in range(14):   # torn seam between the halves
        y = i * 52; d.polygon([(600, y), (616, y + 26), (600, y + 52)], fill=T.NAVY)
    d.line((604, 0, 604, H), fill=T.GOLD, width=4)
    # teal-black title band so the amber STOPPED doesn't sit on the gold bar
    band = Image.new("RGB", (W - 620, 330), T.NAVY); im.paste(Image.blend(im.crop((620, 30, W, 360)), band, 0.82), (620, 30)); d = ImageDraw.Draw(im)
    T.stroke_text(d, (945, 50), "WHY GOLD", T.oswald(122), T.WHITE, "ma", 7)
    T.stroke_text(d, (945, 185), "STOPPED", T.oswald(150), T.GOLD, "ma", 8)
    T.stroke_text(d, (1225, 610), "1971", T.oswald(80), T.WHITE, "ra", 5)   # the event's year, on the bar side, not on the 1972 photo
    return im


if __name__ == "__main__":
    b = thumb_b(); b.save(T.OUT / "thumb_B_no_more_gold.png")
    c = thumb_c(); c.save(T.OUT / "thumb_C_why_gold_stopped.png")
    a = Image.open(T.OUT / "thumb_A_35_gone.png").convert("RGB")
    # top: desktop size; bottom: phone search-result size (246x138), to check the words still read
    sheet = Image.new("RGB", (W * 3 // 2 + 40, H // 2 + 60 + 138 + 70), (30, 30, 30)); sd = ImageDraw.Draw(sheet)
    for i, (n, x) in enumerate((("A", a), ("B", b), ("C", c))):
        x0 = 10 + i * (W // 2 + 10)
        sheet.paste(x.resize((W // 2, H // 2), Image.LANCZOS), (x0, 50)); sd.text((x0, 12), f"Thumbnail {n}", font=T.oswald(30), fill=(240, 240, 240))
        sheet.paste(x.resize((246, 138), Image.LANCZOS), (x0, H // 2 + 100)); sd.text((x0 + 256, H // 2 + 100), "phone size", font=T.oswald(22), fill=(170, 170, 170))
    sheet.save(T.OUT / "thumbs_ABC_side_by_side.png"); print("ok")
