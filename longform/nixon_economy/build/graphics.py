"""Motion graphics, maps, text cards and archive placeholders for every storyboard shot (07_motion_graphics_plan.md).

    from graphics import render_shot      # used by assemble.py
    python longform/nixon_economy/build/graphics.py MG04 6 CH5 "test"   # one test clip

Everything is drawn with Pillow at 1920x1080, 25 fps, piped to ffmpeg. House look: navy ground, slate grid,
gold for the dollar/gold series, red-orange for inflation, Oswald / Inter / Courier Prime, light grain + vignette.
"""
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = ROOT / "longform" / "fonts"
W, H, FPS = 1920, 1080, 25
# v3 palette "1970s film": deep teal-black, faded teal, cream paper, burnt amber, rust, sage (names kept for the drawers)
NAVY, NAVY2, SLATE, WHITE = (17, 34, 36), (28, 70, 72), (176, 192, 180), (241, 231, 210)
GOLD, RED, GREEN, MUTED = (228, 138, 44), (196, 70, 42), (92, 168, 146), (138, 146, 134)
DATA = json.loads((HERE / "data" / "series.json").read_text())


def F(name, size):
    files = {"oswald": "Oswald[wght].ttf", "inter": "Inter[opsz,wght].ttf", "courier": "CourierPrime-Regular.ttf", "courierb": "CourierPrime-Bold.ttf"}
    f = ImageFont.truetype(str(FONTS / files[name]), size)
    if name in ("oswald", "inter"):
        try:
            f.set_variation_by_axes([700] if name == "oswald" else [32, 600])
        except Exception:
            pass
    return f


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


_grain = [Image.fromarray((np.random.default_rng(i).normal(0, 9, (H // 2, W // 2)) + 128).clip(0, 255).astype(np.uint8)).resize((W, H)) for i in range(6)]
_grain_rgb = [g.convert("RGB") for g in _grain]
_vig = None


def finish(im, f):
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _vig = Image.fromarray((255 * (1 - 0.55 * np.clip(r - 0.55, 0, 1))).astype(np.uint8))
    im = Image.composite(im, Image.new("RGB", (W, H), (0, 0, 0)), _vig)
    return Image.blend(im, _grain_rgb[f % 6], 0.06)


def ground():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    for i in range(0, H, 4):
        c = tuple(int(NAVY[k] + (NAVY2[k] - NAVY[k]) * (1 - abs(i - H / 2) / (H / 2)) * 0.5) for k in range(3))
        d.line((0, i, W, i), fill=c, width=4)
    return im


def source(d, text):
    d.text((80, H - 70), f"Source: {text}", font=F("inter", 22), fill=MUTED)


def writer(path, dur):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(path)],
                            stdin=subprocess.PIPE)


def run(path, dur, draw):
    n = max(1, int(round(dur * FPS))); p = writer(path, dur)
    for f in range(n):
        im = draw(f / FPS, dur)
        p.stdin.write(finish(im, f).tobytes())
    p.stdin.close(); p.wait()


# ------------------------------------------------------------------ chart helpers
def line_chart(series, years, title, unit, src, color=RED, callout=None, ymax=None, ymin=0, step=False, note=None, label_fmt="{:.1f}"):
    xs = [y for y in sorted(series, key=float) if years[0] <= float(y) <= years[1]]
    vals = [series[x] for x in xs]
    ymax = ymax or max(vals) * 1.25
    L, R, T, B = 200, W - 160, 250, H - 170
    def px(i): return L + (R - L) * (float(xs[i]) - float(xs[0])) / max(1e-6, float(xs[-1]) - float(xs[0]))
    def py(v): return B - (B - T) * (v - ymin) / (ymax - ymin)
    base = ground(); d = ImageDraw.Draw(base)
    d.text((80, 90), title.upper(), font=F("oswald", 62), fill=WHITE)
    d.text((82, 170), unit, font=F("inter", 28), fill=SLATE)
    for k in range(5):
        v = ymin + (ymax - ymin) * k / 4; y = py(v)
        d.line((L, y, R, y), fill=(40, 60, 92), width=2)
        d.text((L - 20, y), label_fmt.format(v).rstrip("0").rstrip(".") if "." in label_fmt.format(v) else label_fmt.format(v), font=F("inter", 24), fill=SLATE, anchor="rm")
    if ymin < 0:
        d.line((L, py(0), R, py(0)), fill=WHITE, width=3)
    lab = [i for i in range(len(xs)) if i == 0 or i == len(xs) - 1 or len(xs) < 9 or i % max(1, len(xs) // 6) == 0]
    for i in lab:
        d.text((px(i), B + 30), xs[i][:4], font=F("inter", 24), fill=SLATE, anchor="mm")
    source(d, src)
    def draw(t, dur):
        im = base.copy(); dd = ImageDraw.Draw(im)
        prog = ease((t - 0.4) / max(1.2, min(3.0, dur * 0.45)))
        upto = prog * (len(xs) - 1)
        pts = []
        for i in range(len(xs)):
            if i <= upto:
                pts.append((px(i), py(vals[i])))
        if upto < len(xs) - 1 and int(upto) + 1 < len(xs):
            i = int(upto); fr = upto - i
            pts.append((px(i) + (px(i + 1) - px(i)) * fr, py(vals[i] + (vals[i + 1] - vals[i]) * fr)))
        if step:
            sp = []
            for k, p in enumerate(pts):
                if k:
                    sp.append((p[0], sp[-1][1]))
                sp.append(p)
            pts = sp
        if len(pts) > 1:
            dd.line(pts, fill=color, width=7, joint="curve")
        if callout and prog >= 1:
            k = xs.index(callout[0]) if callout[0] in xs else len(xs) - 1
            a = ease((t - 0.4 - max(1.2, min(3.0, dur * 0.45))) / 0.5)
            x, y = px(k), py(vals[k])
            r = 14 * a
            dd.ellipse((x - r, y - r, x + r, y + r), fill=color)
            if a > 0.3:
                dd.text((x + (30 if x < W - 500 else -30), y - 40), callout[1], font=F("oswald", 64), fill=WHITE, anchor="ls" if x < W - 500 else "rs")
        if note:
            dd.text((R, T - 40), note, font=F("inter", 24), fill=SLATE, anchor="rs")
        return im
    return draw


def card(lines, sub=None, style="title", kicker=None):
    """Typographic card. style: title | headline | quote | definition | callout"""
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        a = ease(t / 0.6)
        if style == "headline":
            pw, ph = 1500, 640; x0, y0 = (W - pw) // 2, (H - ph) // 2 + int(30 * (1 - a))
            paper = Image.new("RGB", (pw, ph), (232, 226, 210)); pd = ImageDraw.Draw(paper)
            pd.rectangle((0, 0, pw, 90), fill=(40, 38, 36))
            pd.text((pw // 2, 45), "RECREATED HEADLINE", font=F("courierb", 34), fill=(232, 226, 210), anchor="mm")
            y = 150
            for ln in lines:
                pd.text((pw // 2, y), ln, font=F("oswald", 76), fill=(24, 22, 20), anchor="mt"); y += 104
            if sub:
                pd.text((pw // 2, ph - 80), sub, font=F("courier", 40), fill=(70, 66, 60), anchor="mm")
            paper = paper.rotate(-1.2, expand=True, fillcolor=NAVY)
            im.paste(paper, (x0 - 10, y0 - 10))
            return im
        if style == "quote":
            d.text((160, 220), "“", font=F("oswald", 260), fill=GOLD)
            y = 380
            for ln in lines:
                d.text((260, y), ln, font=F("courierb", 74), fill=WHITE); y += 100
            if sub:
                d.text((260, y + 40), sub, font=F("inter", 34), fill=SLATE)
            return im
        if style == "definition":
            d.text((160, 330), (kicker or "DEFINITION").upper(), font=F("inter", 34), fill=GOLD)
            d.text((160, 380), lines[0], font=F("oswald", 110), fill=WHITE)
            y = 540
            for ln in lines[1:]:
                d.text((160, y), ln, font=F("inter", 46), fill=SLATE); y += 64
            d.line((160, 520, 160 + int(900 * a), 520), fill=GOLD, width=5)
            return im
        if kicker:
            d.text((W // 2, 330), kicker.upper(), font=F("inter", 34), fill=GOLD, anchor="mm")
        y = H // 2 - 60 * (len(lines) - 1)
        for ln in lines:
            d.text((W // 2, y + int(20 * (1 - a))), ln, font=F("oswald", 130 if style == "callout" else 96), fill=WHITE, anchor="mm"); y += 140
        if sub:
            d.text((W // 2, y + 10), sub, font=F("inter", 40), fill=SLATE, anchor="mm")
        return im
    return draw


def wrap(text, n):
    out, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > n and cur:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


# ------------------------------------------------------------------ maps
_geo = None


def world(box, size=(W, H)):
    """box = lon0, lat0, lon1, lat1. Returns (image, projector)."""
    global _geo
    if _geo is None:
        _geo = json.loads((ROOT / "longform" / "ne_countries.geojson").read_text())
    lon0, lat0, lon1, lat1 = box
    def pj(lon, lat): return ((lon - lon0) / (lon1 - lon0) * size[0], (lat1 - lat) / (lat1 - lat0) * size[1])
    im = ground(); d = ImageDraw.Draw(im)
    for f in _geo["features"]:
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        name = f["properties"].get("ADMIN") or f["properties"].get("NAME") or ""
        for poly in polys:
            pts = [pj(*c[:2]) for c in poly[0]]
            d.polygon(pts, fill=(28, 50, 82), outline=(60, 86, 122))
    return im, pj


def highlight(im, pj, names, color):
    d = ImageDraw.Draw(im)
    for f in _geo["features"]:
        nm = f["properties"].get("ADMIN") or f["properties"].get("NAME") or ""
        if nm in names:
            g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                d.polygon([pj(*c[:2]) for c in poly[0]], fill=color)


def arc(d, a, b, prog, color, width=6, lift=0.25):
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - lift * math.hypot(x1 - x0, y1 - y0)
    pts = []
    for i in range(int(40 * prog) + 1):
        t = i / 40; pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1))
    if len(pts) > 1:
        d.line(pts, fill=color, width=width, joint="curve")
    if prog >= 1:
        d.ellipse((x1 - 9, y1 - 9, x1 + 9, y1 + 9), fill=color)


C = {"New York": (-74, 40.7), "London": (-0.1, 51.5), "Frankfurt": (8.7, 50.1), "Tokyo": (139.7, 35.7), "Riyadh": (46.7, 24.7),
     "Paris": (2.35, 48.85), "Mexico City": (-99.1, 19.4), "Sao Paulo": (-46.6, -23.5), "Washington": (-77, 38.9), "Detroit": (-83, 42.3),
     "Los Angeles": (-118.2, 34), "Wolfsburg": (10.8, 52.4), "Nagoya": (136.9, 35.2), "Buenos Aires": (-58.4, -34.6)}


def map_shot(kind, excerpt):
    if kind == "MAP01":
        base, pj = world((-125, 5, 150, 68)); title = "THE BRETTON WOODS CHAIN"
        nodes = [("London", "£", (-40, -50)), ("Paris", "FF", (-50, 45)), ("Frankfurt", "DM", (55, -30)), ("Tokyo", "¥", (0, -45))]
        def draw(t, dur):
            im = base.copy(); d = ImageDraw.Draw(im)
            d.text((80, 80), title, font=F("oswald", 60), fill=WHITE)
            ny = pj(*C["New York"])
            for i, (c, sym, off) in enumerate(nodes):
                arc(d, pj(*C[c]), ny, ease((t - 0.3 - i * 0.35) / 1.0), SLATE, 5)
                x, y = pj(*C[c]); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=WHITE)
                d.text((x + off[0], y + off[1]), sym, font=F("oswald", 50), fill=WHITE, anchor="mm")
            x, y = ny
            d.text((x, y - 46), "$", font=F("oswald", 64), fill=GOLD, anchor="mm")
            a = ease((t - 2.2) / 0.6)
            if a > 0:
                d.rounded_rectangle((x - 140, y + 40, x + 140, y + 120), 12, fill=GOLD)
                d.text((x, y + 80), "$35 = 1 oz", font=F("oswald", 46), fill=NAVY, anchor="mm")
            d.text((80, H - 120), "Each currency fixed to the dollar; the dollar fixed to gold (1944–1971)", font=F("inter", 30), fill=SLATE)
            return im
        return draw
    if kind == "MAP02":
        base, pj = world((-130, 10, 160, 65))
        highlight(base, pj, {"Germany", "Japan"}, (70, 92, 128))
        def draw(t, dur):
            im = base.copy(); d = ImageDraw.Draw(im)
            d.text((80, 80), "EXPORTS FLOOD INTO AMERICA", font=F("oswald", 60), fill=WHITE)
            for i, (a, b) in enumerate([("Wolfsburg", "New York"), ("Nagoya", "Los Angeles"), ("Frankfurt", "Detroit")]):
                arc(d, pj(*C[a]), pj(*C[b]), ease((t - 0.3 - i * 0.4) / 1.4), RED, 6)
            d.text((80, H - 120), "Illustrative routes · cars, steel, electronics, late 1960s–1971", font=F("inter", 28), fill=SLATE)
            return im
        return draw
    if kind == "MAP03":
        base, pj = world((-135, 15, -55, 55)); highlight(base, pj, {"United States of America", "United States"}, (40, 66, 104))
        def draw(t, dur):
            im = base.copy(); d = ImageDraw.Draw(im)
            a = ease((t - 0.3) / 1.2)
            x0, y0 = pj(-76, 46); x1, y1 = pj(-80, 26)
            d.line((x0 + 20, y0, x1 + 20, y1), fill=GOLD, width=int(4 + 18 * a))
            x0, y0 = pj(-124, 48); x1, y1 = pj(-117, 32)
            d.line((x0 - 20, y0, x1 - 20, y1), fill=GOLD, width=int(4 + 18 * a))
            d.text((W // 2, 150), "10% SURCHARGE ON IMPORTS", font=F("oswald", 80), fill=WHITE, anchor="mm")
            d.text((W // 2, 230), "Announced Aug 15, 1971 · dropped after the Smithsonian deal, Dec 1971", font=F("inter", 32), fill=SLATE, anchor="mm")
            return im
        return draw
    if kind == "MAP04":
        base, pj = world((-128, 22, -64, 52)); highlight(base, pj, {"United States of America", "United States"}, (40, 66, 104))
        def draw(t, dur):
            im = base.copy(); d = ImageDraw.Draw(im)
            n = int(49 * ease((t - 0.2) / 1.6))
            d.text((W - 120, 170), f"{n}", font=F("oswald", 220), fill=GOLD, anchor="rt")
            d.text((W - 120, 420), "OF 50 STATES", font=F("oswald", 60), fill=WHITE, anchor="rt")
            d.text((W - 120, 500), "Nixon re-elected, Nov 1972 · 60.7% of the vote", font=F("inter", 30), fill=SLATE, anchor="rt")
            source(d, "National Archives, 1972 Electoral College results")
            return im
        return draw
    if kind == "MAP05":
        base, pj = world((-100, 0, 70, 62))
        highlight(base, pj, {"Saudi Arabia", "Kuwait", "Iraq", "United Arab Emirates", "Qatar", "Libya", "Algeria"}, (92, 74, 40))
        def draw(t, dur):
            im = base.copy(); d = ImageDraw.Draw(im)
            a = ease((t - 0.2) / 1.2)
            arc(d, pj(*C["Riyadh"]), pj(*C["New York"]), a, (200, 170, 120), 6)
            if t > 1.8:
                x, y = pj(-20, 38); d.line((x - 40, y - 40, x + 40, y + 40), fill=RED, width=12); d.line((x - 40, y + 40, x + 40, y - 40), fill=RED, width=12)
            v = 3 + 9 * ease((t - 2.2) / 1.6)
            d.text((W - 120, 140), f"${v:0.0f}", font=F("oswald", 200), fill=GOLD, anchor="rt")
            d.text((W - 120, 360), "PER BARREL", font=F("oswald", 50), fill=WHITE, anchor="rt")
            d.text((W - 120, 430), "Crude ≈ $3 → ≈ $12, Oct 1973 – early 1974", font=F("inter", 30), fill=SLATE, anchor="rt")
            source(d, "U.S. Office of the Historian; EIA")
            return im
        return draw
    if kind == "MAP06":
        base, pj = world((-110, -45, 70, 62))
        def draw(t, dur):
            im = base.copy(); d = ImageDraw.Draw(im)
            d.text((80, 80), "PETRODOLLAR RECYCLING", font=F("oswald", 60), fill=WHITE)
            steps = [("Riyadh", "London"), ("London", "New York"), ("New York", "Mexico City"), ("New York", "Sao Paulo"), ("London", "Buenos Aires")]
            for i, (a, b) in enumerate(steps):
                arc(d, pj(*C[a]), pj(*C[b]), ease((t - 0.3 - i * 0.5) / 1.0), GOLD, 5)
            for nm in ("Riyadh", "London", "New York", "Mexico City", "Sao Paulo", "Buenos Aires"):
                x, y = pj(*C[nm]); d.text((x + 14, y + 10), nm, font=F("inter", 24), fill=WHITE)
            d.text((80, H - 120), "Oil revenue → Western banks → loans to developing countries → 1982 debt crisis", font=F("inter", 30), fill=SLATE)
            return im
        return draw


# ------------------------------------------------------------------ special graphics
def mg01():
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        a = ease(t / 0.8); b = ease((t - 0.9) / 0.8)
        d.ellipse((W // 2 - 620, H // 2 - 170, W // 2 - 280, H // 2 + 170), outline=SLATE, width=6)
        d.text((W // 2 - 450, H // 2), "$35", font=F("oswald", 150), fill=WHITE, anchor="mm")
        d.text((W // 2, H // 2), "⇄" if False else "=", font=F("oswald", 150), fill=SLATE, anchor="mm")
        if b > 0:
            x = W // 2 + 450
            d.rounded_rectangle((x - 200 * b, H // 2 - 90, x + 200 * b, H // 2 + 90), 16, fill=GOLD)
            if b > 0.6:
                d.text((x, H // 2), "1 OZ", font=F("oswald", 110), fill=NAVY, anchor="mm")
        d.text((W // 2, H - 220), "Official gold price, 1934–1971", font=F("inter", 36), fill=SLATE, anchor="mm")
        return im
    return draw


COAT = [("THE TICKET", "A central bank hands in $35..."), ("THE COAT", "...and America hands back 1 ounce of gold"), ("THE CATCH", "More tickets than coats on the rack")]


def mg02(k):
    title, sub = COAT[k % 3]
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        d.rectangle((300, 260, 1620, 300), fill=(60, 80, 110))
        coats = 7 if k % 3 < 2 else 2
        for i in range(7):
            x = 400 + i * 180
            d.line((x, 300, x, 360), fill=SLATE, width=4)
            if i < coats:
                d.polygon([(x - 60, 360), (x + 60, 360), (x + 80, 640), (x - 80, 640)], fill=GOLD if i % 2 == 0 else (200, 150, 50))
        tickets = 4 if k % 3 < 2 else 14
        for i in range(int(tickets * ease(t / 1.2))):
            x, y = 320 + (i % 7) * 190, 700 + (i // 7) * 110
            d.rounded_rectangle((x, y, x + 150, y + 80), 8, fill=WHITE); d.text((x + 75, y + 40), "$35", font=F("oswald", 40), fill=NAVY, anchor="mm")
        d.text((W // 2, 130), title, font=F("oswald", 80), fill=WHITE, anchor="mm")
        d.text((W // 2, 200), sub, font=F("inter", 36), fill=SLATE, anchor="mm")
        return im
    return draw


def mg03():
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        L, R, T, B = 200, W - 200, 260, H - 200
        d.text((80, 90), "MORE DOLLARS THAN GOLD", font=F("oswald", 62), fill=WHITE)
        d.text((82, 170), "Schematic: foreign dollar claims vs U.S. gold reserves, 1950–1971", font=F("inter", 28), fill=SLATE)
        p = ease((t - 0.3) / 2.2)
        n = int(60 * p)
        g = [(L + (R - L) * i / 60, T + 120 + (B - T - 160) * (i / 60) ** 1.1) for i in range(n + 1)]
        c = [(L + (R - L) * i / 60, B - 40 - (B - T - 200) * (i / 60) ** 1.6) for i in range(n + 1)]
        if len(g) > 1:
            d.line(g, fill=GOLD, width=7); d.line(c, fill=RED, width=7)
        d.text((L, B + 30), "1950", font=F("inter", 26), fill=SLATE); d.text((R, B + 30), "1971", font=F("inter", 26), fill=SLATE, anchor="ra")
        if p >= 1:
            d.text((R + 10, g[-1][1]), "U.S. gold", font=F("inter", 30), fill=GOLD, anchor="rb")
            d.text((R + 10, c[-1][1] - 10), "Foreign dollar claims", font=F("inter", 30), fill=RED, anchor="rb")
            x = L + (R - L) * 0.47
            d.ellipse((x - 40, (T + B) / 2 - 40, x + 40, (T + B) / 2 + 40), outline=WHITE, width=4)
            d.text((x, (T + B) / 2 + 70), "c. 1960", font=F("oswald", 44), fill=WHITE, anchor="mt")
        source(d, "Triffin (1960); Bordo & Eichengreen (1993) · schematic, not to scale")
        return im
    return draw


def mg07():
    vals = DATA["gold_stock"]["data"]
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        d.text((80, 90), "AMERICA'S GOLD STOCK", font=F("oswald", 62), fill=WHITE)
        d.text((82, 170), "$ billions at the official price", font=F("inter", 28), fill=SLATE)
        ks = list(vals); bw = 180
        for i, k in enumerate(ks):
            a = ease((t - 0.2 - i * 0.25) / 0.6); h = vals[k] / 26 * 600 * a
            x = 260 + i * 260
            d.rectangle((x, H - 220 - h, x + bw, H - 220), fill=GOLD)
            d.text((x + bw / 2, H - 190), k, font=F("inter", 28), fill=SLATE, anchor="mt")
            if a > 0.9:
                d.text((x + bw / 2, H - 240 - h), f"${vals[k]:.0f}bn", font=F("oswald", 44), fill=WHITE, anchor="mb")
        source(d, "U.S. Treasury monetary gold stock (approx.; verify)")
        return im
    return draw


def mg08(phase_bar):
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        if phase_bar:
            d.text((80, 90), "FOUR PHASES OF CONTROL", font=F("oswald", 62), fill=WHITE)
            ph = [("PHASE I", "Aug–Nov 1971", "90-day freeze"), ("PHASE II", "Nov 1971–Jan 1973", "Pay Board, Price Commission"),
                  ("PHASE III", "Jan–Jun 1973", "Looser rules"), ("FREEZE II", "Jun–Aug 1973", "60-day freeze"), ("PHASE IV", "Aug 1973–Apr 1974", "Controls expire")]
            for i, (a, b, c) in enumerate(ph):
                al = ease((t - 0.2 - i * 0.35) / 0.5)
                if al <= 0:
                    continue
                x = 110 + i * 350
                d.rounded_rectangle((x, 420, x + 320, 640), 12, fill=(30, 56, 96) if "FREEZE" not in a and a != "PHASE I" else (70, 110, 150))
                d.text((x + 160, 470), a, font=F("oswald", 46), fill=WHITE, anchor="mm")
                d.text((x + 160, 540), b, font=F("inter", 26), fill=SLATE, anchor="mm")
                d.text((x + 160, 590), c, font=F("inter", 24), fill=SLATE, anchor="mm")
            source(d, "Rockoff, Drastic Measures (1984); Federal Reserve History")
            return im
        frost = ease((t - 0.6) / 1.2)
        for i, (item, price) in enumerate([("BREAD", "25¢"), ("MILK", "59¢"), ("RENT", "$140"), ("WAGES", "$3.36/hr")]):
            x = 180 + i * 410
            d.polygon([(x, 380), (x + 300, 380), (x + 330, 520), (x + 300, 660), (x, 660)], fill=(236, 230, 214))
            d.ellipse((x + 260, 505, x + 290, 535), fill=NAVY)
            d.text((x + 150, 450), item, font=F("oswald", 50), fill=(40, 38, 36), anchor="mm")
            d.text((x + 150, 560), price, font=F("oswald", 70), fill=(40, 38, 36), anchor="mm")
            if frost > 0:
                ov = Image.new("RGBA", (330, 280), (200, 225, 245, int(120 * frost)))
                im.paste(Image.new("RGB", (330, 280), (210, 230, 248)), (x, 380), ov)
        d.text((W // 2, 170), "FROZEN", font=F("oswald", 120), fill=WHITE, anchor="mm")
        d.text((W // 2, 270), "Wages and prices, Aug 15, 1971 · 90 days", font=F("inter", 36), fill=SLATE, anchor="mm")
        d.text((W // 2, H - 150), "Illustrative 1971 prices", font=F("inter", 24), fill=MUTED, anchor="mm")
        return im
    return draw


def mg09(excerpt):
    pts = DATA["dow"]["points"]
    if re.search(r"thirty-three|Monday|jumped", excerpt):
        def draw(t, dur):
            im = ground(); d = ImageDraw.Draw(im)
            d.text((80, 90), "MONDAY, AUG 16, 1971", font=F("oswald", 62), fill=WHITE)
            a = ease((t - 0.3) / 1.0)
            d.rectangle((W // 2 - 140, 760 - 420 * a, W // 2 + 140, 760), fill=GREEN)
            d.text((W // 2, 740 - 420 * a), f"+{32.93 * a:.2f}", font=F("oswald", 110), fill=WHITE, anchor="mb")
            d.text((W // 2, 820), "Dow Jones Industrial Average · close 888.95 (+3.85%)", font=F("inter", 34), fill=SLATE, anchor="mm")
            d.text((W // 2, 880), "Biggest one-day point gain to that date · record NYSE volume", font=F("inter", 30), fill=SLATE, anchor="mm")
            source(d, "Dow Jones historical data; Nixon Library, Aug 16 1971")
            return im
        return draw
    import datetime as _dt
    def dy(s):
        d = _dt.date.fromisoformat(s); return f"{d.year + (d.timetuple().tm_yday - 1) / 365:.4f}"
    series = {dy(p[0]): p[1] for p in pts}
    return line_chart(series, (1971, 1975), "The Dow, 1971–1974", "Index points, selected closes", "Dow Jones historical data", GOLD,
                      (dy("1974-12-06"), "577.60  (−45%)"), ymax=1200, ymin=400, label_fmt="{:.0f}")


def mg11():
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        ang = 0.22 * ease((t - 0.5) / 1.2)
        cx, cy, L = W // 2, 640, 620
        d.polygon([(cx - 60, cy + 120), (cx + 60, cy + 120), (cx, cy)], fill=SLATE)
        x0, y0 = cx - L * math.cos(ang), cy - L * math.sin(ang) * -1
        x1, y1 = cx + L * math.cos(ang), cy - L * math.sin(ang)
        d.line((x0, y0, x1, y1), fill=WHITE, width=12)
        d.text((x1, y1 - 40), "INTEREST RATES UP", font=F("oswald", 56), fill=RED, anchor="mb")
        d.text((x0, y0 - 40), "BOND PRICES DOWN", font=F("oswald", 56), fill=GOLD, anchor="mb")
        d.text((W // 2, 180), "WHEN INFLATION IS EXPECTED", font=F("oswald", 70), fill=WHITE, anchor="mm")
        d.text((W // 2, 260), "lenders demand more, and existing bonds lose value", font=F("inter", 34), fill=SLATE, anchor="mm")
        return im
    return draw


def mg12():
    base_draw = line_chart(DATA["m1"]["data"], (1969, 1973), "Money supply growth", "M1, % change per year (approx.; verify on FRED)",
                           "Federal Reserve (M1); Abrams, JEP 2006", GOLD, ("1972", "≈9% in 1972"), ymax=11)
    def draw(t, dur):
        im = base_draw(t, dur); d = ImageDraw.Draw(im)
        for i in range(120):
            h = 30 * abs(math.sin(i * 0.7 + t * 6)) * (0.4 + 0.6 * abs(math.sin(i * 0.13)))
            d.line((1300 + i * 4, 210 - h, 1300 + i * 4, 210 + h), fill=SLATE, width=2)
        d.text((1540, 270), "THE NIXON TAPES (paraphrased)", font=F("inter", 22), fill=MUTED, anchor="mm")
        return im
    return draw


def mg15():
    v = DATA["purchasing_power_cents"]["value"]
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        s = 1 - (1 - v / 100) * ease((t - 0.5) / 2.0)
        bw, bh = int(900 * s), int(380 * s)
        d.rounded_rectangle((W // 2 - bw // 2, 520 - bh // 2, W // 2 + bw // 2, 520 + bh // 2), 12, fill=(120, 150, 110))
        d.text((W // 2, 520), "$1", font=F("oswald", max(30, int(220 * s))), fill=(235, 240, 225), anchor="mm")
        d.text((W // 2, 150), "A 1971 DOLLAR TODAY", font=F("oswald", 70), fill=WHITE, anchor="mm")
        if t > 2.6:
            d.text((W // 2, 860), f"buys about {v}¢ of what it did then", font=F("oswald", 64), fill=GOLD, anchor="mm")
        source(d, "BLS CPI-U, 1971 vs latest (recompute at final render)")
        return im
    return draw


def mg16(visual, excerpt):
    v = visual.lower()
    if "gained" in v:
        cols = (("WHO GAINED", ["Borrowers with fixed-rate loans", "Owners of houses, land, gold", "Exporters (cheaper dollar)"]),
                ("WHO PAID", ["Savers and pensioners", "Workers whose raises lagged", "Foreign holders of dollars"]))
    elif "critics" in v or "lecterns" in v or "split-screen" in v:
        cols = (("CRITICS", ["Easier to run deficits", "Dollar lost most of its value", "Discipline rests on officials"]),
                ("DEFENDERS", ["Gold deepened the Depression", "Floating rates absorb shocks", "Low inflation 1990s–2020"]))
    elif "not only" in v or "montage" in v:
        cols = (("ALSO TO BLAME", ["War spending", "1973 and 1979 oil shocks", "Poor harvests, 1972–73"]),
                ("", ["Federal Reserve judgment", "Global demand boom", "A system already broken"]))
    else:
        cols = (("THE CASE FOR", ["The gold promise was already broken", "Floating had serious advocates", "Leverage won a realignment"]),
                ("THE CASE AGAINST", ["Controls caused shortages", "Fed pressed before an election", "Inflation burst out in 1974"]))
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        for c, (head, items) in enumerate(cols):
            x = 160 + c * 840
            d.text((x, 200), head, font=F("oswald", 70), fill=GOLD if c == 0 else RED)
            for i, it in enumerate(items):
                a = ease((t - 0.4 - (c * 3 + i) * 0.35) / 0.4)
                if a > 0:
                    d.text((x + int(30 * (1 - a)), 340 + i * 110), "— " + it, font=F("inter", 44), fill=WHITE)
        d.line((W // 2, 200, W // 2, 760), fill=(50, 70, 100), width=3)
        return im
    return draw


def archive_slot(asset, visual, excerpt):
    """Placeholder for public-domain footage not reachable from the build machine. Swap for the real clip (08 manifest)."""
    rnd = random.Random(asset + visual)
    base = Image.new("RGB", (W, H), (22, 20, 18))
    arr = np.asarray(base).astype(np.int16) + np.random.default_rng(rnd.randint(0, 9999)).normal(0, 14, (H, W, 1)).astype(np.int16)
    base = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    def draw(t, dur):
        im = base.copy(); d = ImageDraw.Draw(im)
        d.rectangle((70, 70, W - 70, H - 70), outline=(90, 84, 74), width=3)
        d.text((120, 120), f"ARCHIVE · {asset}", font=F("courierb", 46), fill=(214, 204, 186))
        y = 220
        for ln in wrap(visual, 52):
            d.text((120, y), ln, font=F("oswald", 70), fill=(236, 228, 212)); y += 92
        d.text((120, H - 200), "Placeholder: insert public-domain footage per 08_asset_manifest.csv", font=F("courier", 34), fill=(150, 142, 128))
        if (int(t * 2) % 2) == 0:
            d.ellipse((W - 170, 120, W - 140, 150), fill=(190, 40, 30))
        return im
    return draw


# ------------------------------------------------------------------ text-card content
DEFS = [(r"convertibility|gold window|private citizens", "Convertibility", ["The right to swap a currency", "for gold at a fixed price."]),
        (r"stagflation", "Stagflation", ["Rising prices and weak growth", "or rising unemployment, together."]),
        (r"trade deficit", "Trade deficit", ["A country buys more from abroad", "than it sells."]),
        (r"[Ff]iat", "Fiat money", ["Money backed by law and trust,", "not by gold or any commodity."]),
        (r"interest|borrowing|Bond", "Interest rate", ["The price of borrowing money."]),
        (r"float", "Floating rate", ["A currency's value set daily", "by buyers and sellers."]),
        (r"inflation", "Inflation", ["The slow loss of what", "a dollar can buy."]),
        (r"controls|freeze", "Wage and price controls", ["The government, not the market,", "decides how much pay and prices may rise."])]
HEADS = [(r"mark", ["WEST GERMANY LETS", "THE MARK FLOAT"], "May 1971"),
         (r"subcommittee", ["“ACTION NOW TO STRENGTHEN", "THE U.S. DOLLAR”"], "Congressional subcommittee report · Aug 6, 1971"),
         (r"Britain", ["BRITAIN REPORTEDLY SEEKS", "COVER FOR ITS DOLLARS"], "August 1971"),
         (r"Gold Pool|sixty-eight|pool", ["LONDON GOLD POOL", "COLLAPSES"], "March 1968"),
         (r"devalued again|forty-two|Within weeks", ["DOLLAR DEVALUED AGAIN:", "GOLD $42.22"], "February 12, 1973"),
         (r"commission|Firms|file", ["PRICE RISES MUST BE", "FILED WITH WASHINGTON"], "Phase II · 1972"),
         (r"thirty-three|1933|Ordinary", ["PRIVATE GOLD HOARDING", "PROHIBITED"], "Executive Order 6102 · 1933")]
CALLOUTS = [(r"14 months|fourteen", ["14 MONTHS"], "How long the Smithsonian deal lasted"),
            (r"Calendar to Nov|election was fifteen", ["NOV 1972"], "Election day, 15 months away"),
            (r"[Tt]ax", ["TAX CUTS"], "Car excise tax repealed · investment tax credit"),
            (r"[Ss]urvey|reaction", ["BROAD SUPPORT"], "Contemporary surveys, 1971 · TIME"),
            (r"[Mm]ortgage|[Gg]asoline|[Ss]avings|ladder", ["1971"], "Mortgage ≈7.5% · gasoline ≈36¢ · passbook savings capped ≈5%")]


def pick(table, *texts):
    s = " ".join(texts)
    for row in table:
        if re.search(row[0], s):
            return row
    return None


# ------------------------------------------------------------------ dispatcher
# Aug 15 1971 address, verbatim (Public Papers of the Presidents 1971, p.886-891; American Presidency Project)
ADDRESS = [
    ("gold", ["I have directed Secretary Connally", "to suspend temporarily the", "convertibility of the dollar", "into gold or other reserve assets …"]),
    ("freeze", ["I am today ordering a freeze", "on all prices and wages", "throughout the United States", "for a period of 90 days."]),
    ("surcharge", ["I am today imposing an additional tax", "of 10 percent on goods imported", "into the United States."]),
    ("dollar", ["We must protect the position", "of the American dollar as a pillar", "of monetary stability", "around the world."]),
]


def address_card(excerpt, idx=0):
    """A01 fallback (approved): the President's exact words beside a real photo of that night (NARA WHPO-7021)."""
    ex = (excerpt or "").lower()
    keys = [("gold window", "gold"), ("gold run", "gold"), ("freeze", "freeze"), ("surcharge", "surcharge"), ("import", "surcharge")]
    key = next((v for k, v in keys if k in ex), ADDRESS[idx % len(ADDRESS)][0])
    if idx >= 3:   # later slots in the same passage: move through the address instead of repeating one line
        key = ["dollar", "surcharge", "freeze"][(idx - 3) % 3]
    lines = dict(ADDRESS)[key]
    # v2: the real address night beside the words: Nixon at the Oval Office desk, Aug 15, 1971 (NARA WHPO-7021, unrestricted)
    frames = sorted((HERE / "footage" / "A21").glob("whpo_7021_f*.jpg"))
    photo = Image.open(frames[idx % len(frames)]).convert("RGB") if frames else None
    if photo is not None:
        s = 900 / photo.height; photo = photo.resize((round(photo.width * s), 900), Image.LANCZOS)
    def draw(t, dur):
        im = ground(); d = ImageDraw.Draw(im)
        if photo is not None:
            z = 1 + 0.05 * t / max(dur, 0.1)   # slow push-in on the photo only; the words stay still and legible
            cw, ch = round(photo.width / z), round(photo.height / z)
            ph = photo.crop(((photo.width - cw) // 2, (photo.height - ch) // 2, (photo.width - cw) // 2 + cw, (photo.height - ch) // 2 + ch)).resize(photo.size)
            d.rectangle((112, 82, 128 + ph.width, 98 + ph.height), fill=(235, 230, 220)); im.paste(ph, (120, 90))
        x0 = 140 + (photo.width if photo is not None else 0) + 90
        d.text((x0 - 20, 140), "\u201c", font=F("oswald", 200), fill=GOLD)
        size = 46
        while size > 30 and max(d.textlength(ln, font=F("courierb", size)) for ln in lines) > W - x0 - 70:
            size -= 2
        y = 330
        for ln in lines:
            d.text((x0, y), ln, font=F("courierb", size), fill=WHITE); y += round(size * 1.43)
        d.text((x0, y + 36), "President Richard Nixon", font=F("inter", 32), fill=GOLD)
        d.text((x0, y + 80), "Address to the Nation · August 15, 1971", font=F("inter", 30), fill=GOLD)
        if photo is not None:
            d.text((120, 1010), "Photo: Nixon prepares the televised address, Oval Office, Aug 15, 1971 · National Archives (WHPO-7021)", font=F("inter", 22), fill=SLATE)
        return im
    return draw


def drawer(asset, chapter, visual, excerpt, idx=0):
    cpi = DATA["cpi"]["data"]
    if asset == "MG01": return mg01()
    if asset == "MG02": return mg02(idx)
    if asset == "MG03": return mg03()
    if asset == "MG04":
        if chapter == "CH3": return line_chart(cpi, (1960, 1970), "Inflation", "Consumer prices, % change per year", "BLS CPI-U", RED, ("1970", "5.7%"), ymax=8)
        if chapter == "CH8": return line_chart(cpi, (1960, 1982), "Inflation", "Consumer prices, % change per year", "BLS CPI-U (annual; Mar 1980 peak 14.8% y/y)", RED, ("1980", "13.5%"), ymax=16)
        if chapter == "CH4": return line_chart(cpi, (1966, 1973), "Inflation", "Consumer prices, % change per year", "BLS CPI-U (FRED CPIAUCNS)", RED, ("1972", "3.3%"), ymax=8)
        return line_chart(cpi, (1966, 1976), "Inflation", "Consumer prices, % change per year", "BLS CPI-U", RED, ("1974", "11.0%"), ymax=12)
    if asset == "MG05":
        return line_chart(DATA["unrate"]["data"], (1968, 1976), "Unemployment", "% of the labor force, annual average", "BLS; NBER recession dates",
                          SLATE, ("1975", "8.5% (May: 9.0%)") if chapter in ("CH5", "CH6") else ("1971", "5.9%"), ymax=10)
    if asset == "MG06":
        return line_chart(DATA["trade"]["data"], (1960, 1974), "U.S. trade balance", "Merchandise, $ billions", "Economic Report of the President 1976, Table B-89", GOLD,
                          ("1971", "First deficit since 1893"), ymax=10, ymin=-8)
    if asset == "MG07": return mg07()
    if asset == "MG08": return mg08("Phase" in visual or "bar ends" in visual)
    if asset == "MG09": return mg09(excerpt)
    if asset == "MG10":
        return line_chart(DATA["usdjpy"]["data"], (1949, 1975), "Yen per dollar", "Fixed at 360 from 1949", "Bank of Japan; FRED EXJPUS (1973–75 approx.)",
                          GOLD, ("1972", "308"), ymax=400, ymin=200, step=True, label_fmt="{:.0f}")
    if asset == "MG11": return mg11()
    if asset == "MG12": return mg12()
    if asset == "MG13":
        return line_chart(DATA["gold_price"]["data"], (1968, 1980), "Gold, free market", "$ per ounce, annual average (Jan 1980 peak $850)",
                          "London market annual avg (LBMA compilations)", GOLD, ("1974", "≈$159 (1974 avg)"), ymax=700, label_fmt="{:.0f}")
    if asset == "MG14":
        return line_chart(DATA["fx_usd_share"]["data"], (1999, 2024), "The dollar's share of world reserves", "% of allocated FX reserves",
                          "IMF COFER (1999, 2020, 2024)", GOLD, ("2024", "57.8%"), ymax=100, label_fmt="{:.0f}")
    if asset == "MG15": return mg15()
    if asset == "MG16": return mg16(visual, excerpt)
    if asset.startswith("MAP"): return map_shot(asset, excerpt)
    if asset == "QA01": return address_card(excerpt, idx)
    if asset == "QBLK":   # the hard cut to black: one beat of silence-on-screen
        def blk(t, dur):
            im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
            if t > 0.8:
                d.text((W // 2, H // 2), "August 15, 1971  ·  9:00 p.m. Eastern", font=F("inter", 34), fill=(200, 196, 186), anchor="mm")
            return im
        return blk
    if asset == "QA12":
        return card(["PRICE COMMISSION", "PAY BOARD"], "Phase II, 1971–73: firms needed approval to raise prices", "callout")
    if asset == "TXT02":
        return card(["The dollar is our currency,", "but it's your problem."], "John Connally, U.S. Treasury Secretary · G10 meeting, Rome, 1971", "quote")
    if asset == "TXT03":
        return card(["Fiat money", "Money backed by law and trust,", "not by gold or any commodity."], style="definition", kicker="Definition")
    if asset == "DEF":
        row = pick(DEFS, visual, excerpt) or DEFS[-2]
        return card([row[1]] + row[2], style="definition", kicker="Definition")
    if asset == "TXT01":
        row = pick(HEADS, excerpt, visual)
        if row:
            return card(row[1], row[2], "headline")
        return card(wrap(visual.upper(), 26)[:2], None, "headline")
    if asset == "LT":
        row = pick(CALLOUTS, visual, excerpt)
        if row:
            return card(row[1], row[2], "callout")
        return card([visual.split("(")[0].strip().upper()[:24]], None, "callout")
    return None


def render_shot(path, asset, chapter, visual, excerpt, dur, idx=0):
    d = drawer(asset, chapter, visual, excerpt, idx)
    if d is None:
        d = archive_slot(asset, visual, excerpt)
    run(path, dur, d)


if __name__ == "__main__":
    a = sys.argv[1:]
    render_shot(HERE / "out" / f"test_{a[0]}.mp4", a[0], a[2] if len(a) > 2 else "CH5", a[3] if len(a) > 3 else "", a[3] if len(a) > 3 else "", float(a[1]) if len(a) > 1 else 5)
