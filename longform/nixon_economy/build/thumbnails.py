"""Thumbnails (09_titles_thumbnails.md), 1280x720.

    python longform/nixon_economy/build/thumbnails.py

A  "$35 → GONE": the publish version needs a public-domain Nixon portrait at footage/thumb/nixon.jpg
   (NARA White House Photo Office). Without it, a LAYOUT version with a marked photo slot is written.
E  "NO MORE GOLD": complete now, no person needed (3D gold-bar still).
Both use Oswald 900-style type, gold #F2B233 on navy #0A1A33, text clear of the bottom-right timestamp box.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out" / "thumbs"; OUT.mkdir(parents=True, exist_ok=True)
STILL = HERE / "out" / "3d" / "bar_macro_still.png"
FONT = ROOT / "longform" / "fonts" / "Oswald[wght].ttf"
W, H = 1280, 720
# 1970s film palette (matches graphics.py)
GOLD, NAVY, WHITE = (228, 138, 44), (17, 34, 36), (241, 231, 210)
NAVY2, RED, INK = (28, 70, 72), (196, 70, 42), (8, 17, 18)


def oswald(size):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_axes([700])
    except Exception:
        pass
    return f


def stroke_text(d, xy, text, font, fill, anchor="la", stroke=5):
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)


def bar_image():
    if not STILL.exists():
        subprocess.run([sys.executable, str(HERE / "scenes3d.py"), "still", "bar_macro", "150", "96"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Image.open(STILL).convert("RGB")


def crack(im, box):
    """A thin bright crack of light across the bar."""
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box
    pts = [(x0, (y0 + y1) // 2)]
    import random
    r = random.Random(3)
    for i in range(1, 9):
        pts.append((x0 + (x1 - x0) * i / 8, (y0 + y1) / 2 + r.randint(-40, 40)))
    glow = Image.new("L", im.size, 0); gd = ImageDraw.Draw(glow); gd.line(pts, fill=255, width=16)
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    im.paste(Image.new("RGB", im.size, (255, 236, 180)), (0, 0), glow)
    d.line(pts, fill=(255, 250, 235), width=4)


def thumb_e():
    bar = bar_image().resize((W, H))
    bar = ImageEnhance.Brightness(bar).enhance(0.8)
    im = Image.blend(Image.new("RGB", (W, H), NAVY), bar, 0.85)
    d = ImageDraw.Draw(im)
    stroke_text(d, (60, 50), "NO MORE", oswald(150), WHITE)
    stroke_text(d, (60, 210), "GOLD", oswald(190), GOLD)
    stroke_text(d, (66, 430), "1971", oswald(70), WHITE, stroke=3)
    im.save(OUT / "thumb_E_no_more_gold.png")


def thumb_a():
    im = Image.new("RGB", (W, H), NAVY)
    bar = bar_image().resize((900, 506)).crop((140, 60, 900, 506))
    bar = ImageEnhance.Brightness(bar).enhance(0.9)
    im.paste(bar, (W - bar.width, H - bar.height - 40))
    photo = ROOT / "longform" / "nixon_economy" / "build" / "footage" / "thumb" / "nixon.jpg"
    if photo.exists():
        p = Image.open(photo).convert("L").convert("RGB")
        p = p.resize((int(p.width * H / p.height), H)); cx = p.width // 2; im.paste(p.crop((max(0, cx - 300), 0, max(0, cx - 300) + min(p.width, 600), H)), (0, 0))   # centre the face
        name = "thumb_A_35_gone.png"
    else:
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 600, H), fill=(28, 34, 44))
        d.ellipse((170, 110, 430, 400), fill=(48, 56, 70)); d.rectangle((110, 380, 490, H), fill=(48, 56, 70))
        d.text((300, 600), "NIXON PORTRAIT SLOT", font=oswald(40), fill=(150, 160, 176), anchor="mm")
        d.text((300, 650), "NARA White House Photo Office (PD)", font=oswald(24), fill=(120, 130, 146), anchor="mm")
        name = "thumb_A_35_gone_LAYOUT.png"
    d = ImageDraw.Draw(im)
    stroke_text(d, (640, 40), "$35", oswald(220), GOLD)
    d.line((630, 210, 1010, 170), fill=INK, width=34)   # dark keyline so the rust strike separates from the amber
    d.line((630, 210, 1010, 170), fill=RED, width=22)
    stroke_text(d, (650, 290), "GONE", oswald(150), WHITE)
    im.save(OUT / name)


if __name__ == "__main__":
    thumb_e(); thumb_a(); print(sorted(p.name for p in OUT.iterdir()))
