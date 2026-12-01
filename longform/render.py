"""Render a long-form documentary from a script module (longform/<name>/script.py) to a 1080p MP4.

    python longform/render.py cboi            # -> longform/out/cboi.mp4, .srt, thumbnail.jpg, description.txt

Voice: edge-tts (free Microsoft neural voice, word timings for subtitles). Visuals: one designed card per scene,
drawn with Pillow (charts with matplotlib), with a slow push-in so the frame never sits dead still.
"""
from __future__ import annotations

import asyncio
import importlib.util
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "motion" / "fonts"
W, H, FPS = 1920, 1080, 25
VOICE = "en-IN-PrabhatNeural"          # Indian English: says Pochkhanawala, lakh and crore properly
BG, PANEL = (10, 14, 26), (20, 27, 46)
AMBER, WHITE, MUTED, RED, GREEN = (255, 184, 28), (240, 242, 247), (150, 160, 182), (235, 87, 87), (80, 200, 120)
FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"   # has ₹ → ≈, which the brand fonts lack
SYMBOLS = set("₹→≈")
_F: dict = {}


def font(name: str, size: int):
    key = (name, size)
    if key not in _F:
        _F[key] = ImageFont.truetype(str(FONTS / name) if not name.startswith("/") else name, size)
    return _F[key]


BOLD, SEMI, SERIF = "archivo-latin-800-normal.ttf", "archivo-latin-600-normal.ttf", "fraunces-latin-900-normal.ttf"


def runs(text: str):
    cur, sym = "", None
    for ch in text:
        s = ch in SYMBOLS
        if sym is not None and s != sym:
            yield cur, sym; cur = ""
        cur += ch; sym = s
    if cur:
        yield cur, bool(sym)


def tlen(d, text, f):
    fb = font(FALLBACK, f.size)
    return sum(d.textlength(r, font=fb if s else f) for r, s in runs(text))


def text(d, xy, s, f, fill, anchor_center=False):
    x, y = xy
    if anchor_center:
        x -= tlen(d, s, f) / 2
    fb = font(FALLBACK, int(f.size * 0.92))
    for r, sym in runs(s):
        ff = fb if sym else f
        d.text((x, y + (f.size - ff.size) * 0.55 if sym else y), r, font=ff, fill=fill)
        x += d.textlength(r, font=ff)


def wrap(d, s, f, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tlen(d, t, f) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, s, name, width, max_lines, start, low=34):
    size = start
    while size > low:
        f = font(name, size)
        ls = wrap(d, s, f, width)
        if len(ls) <= max_lines:
            return f, ls
        size -= 4
    f = font(name, low)
    return f, wrap(d, s, f, width)[:max_lines]


def base(chapter: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i in range(H):     # soft vertical glow
        a = max(0, 1 - abs(i - H * 0.35) / (H * 0.9))
        d.line([(0, i), (W, i)], fill=tuple(int(BG[k] + (PANEL[k] - BG[k]) * a) for k in range(3)))
    d.rectangle((0, 0, W, 8), fill=AMBER)
    if chapter:
        text(d, (90, 60), chapter.upper(), font(SEMI, 30), MUTED)
    text(d, (W - 90 - tlen(d, "FINANCEHUBW", font(BOLD, 30)), 60), "FINANCEHUBW", font(BOLD, 30), AMBER)
    return img, d


def v_title(chapter, a, b=""):
    img, d = base("")
    if a.lower().startswith("chapter"):
        text(d, (W / 2, 330), a.upper(), font(SEMI, 56), AMBER, True)
        f, ls = fit(d, b, SERIF, 1500, 2, 140)
        y = 430
        for l in ls:
            text(d, (W / 2, y), l, f, WHITE, True); y += f.size + 18
    else:
        f, ls = fit(d, a, SERIF, 1600, 2, 150)
        y = 300
        for l in ls:
            text(d, (W / 2, y), l, f, WHITE, True); y += f.size + 16
        d.rectangle((W / 2 - 120, y + 30, W / 2 + 120, y + 38), fill=AMBER)
        if b:
            text(d, (W / 2, y + 80), b, font(SEMI, 54), MUTED, True)
    return img


def v_card(chapter, head, *lines):
    img, d = base(chapter)
    f, hl = fit(d, head, SERIF, 1700, 2, 104)
    n = len(lines)
    size = 58 if n <= 2 else 52 if n == 3 else 46 if n == 4 else 42
    lf = font(SEMI, size)
    wrapped = [wrap(d, line, lf, 1580) for line in lines]
    total = len(hl) * (f.size + 12) + 110 + sum(len(w) * (size + 14) + 30 for w in wrapped)
    y = max(150, (H - total) // 2 + 20)
    for l in hl:
        text(d, (110, y), l, f, WHITE); y += f.size + 12
    d.rectangle((110, y + 22, 230, y + 30), fill=AMBER)
    y += 90
    for i, ls in enumerate(wrapped):
        d.ellipse((115, y + size * 0.35, 115 + size * 0.42, y + size * 0.35 + size * 0.42), fill=AMBER)
        for l in ls:
            text(d, (180, y), l, lf, WHITE if i == 0 or n <= 2 else (215, 220, 232)); y += size + 14
        y += 30
    return img


def v_stat(chapter, big, label, note=""):
    img, d = base(chapter)
    f, ls = fit(d, big, BOLD, 1700, 1, 230, 90)
    text(d, (W / 2, 290), ls[0], f, AMBER, True)
    lf, ll = fit(d, label, SEMI, 1500, 2, 64)
    y = 330 + f.size
    for l in ll:
        text(d, (W / 2, y), l, lf, WHITE, True); y += lf.size + 12
    if note:
        text(d, (W / 2, y + 40), note, font(SEMI, 38), MUTED, True)
    return img


def v_quote(chapter, q, src):
    img, d = base(chapter)
    text(d, (130, 170), "“", font(SERIF, 260), AMBER)
    f, ls = fit(d, q.strip("'‘’"), SERIF, 1580, 4, 88)
    y = 360
    for l in ls:
        text(d, (190, y), l, f, WHITE); y += f.size + 20
    text(d, (190, y + 40), "— " + src, font(SEMI, 40), MUTED)
    return img


def v_timeline(chapter, *items):
    img, d = base(chapter)
    pairs = list(zip(items[::2], items[1::2]))
    y0, step = 190, min(160, 760 // max(1, len(pairs)))
    d.rectangle((300, y0 + 20, 306, y0 + step * (len(pairs) - 1) + 40), fill=(60, 70, 95))
    for i, (yr, ev) in enumerate(pairs):
        y = y0 + i * step
        d.ellipse((288, y + 18, 318, y + 48), fill=AMBER)
        text(d, (110, y + 6), yr, font(BOLD, 52), AMBER)
        f, ls = fit(d, ev, SEMI, 1380, 2, 48)
        yy = y + 8
        for l in ls:
            text(d, (360, yy), l, f, WHITE); yy += f.size + 8
    return img


def v_chart(chapter, title, labels, values, unit, note=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties
    fb, fs = FontProperties(fname=str(FONTS / BOLD), size=17), FontProperties(fname=str(FONTS / SEMI), size=18)
    labels = labels.split(","); vals = [float(v) for v in values.split(",")]
    img, d = base(chapter)
    f, tl = fit(d, title, SERIF, 1700, 1, 76)
    text(d, (110, 150), tl[0], f, WHITE)
    fig = plt.figure(figsize=(17.2, 7.0), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.07, 0.14, 0.91, 0.8]); ax.set_facecolor("none")
    cols = ["#%02x%02x%02x" % (RED if v < 0 else AMBER) for v in vals]
    bars = ax.bar(labels, vals, color=cols, width=0.62)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + (max(map(abs, vals)) * (0.025 if v >= 0 else -0.025)),
                f"{v:,.0f}", ha="center", va="bottom" if v >= 0 else "top", color="#f0f2f7", fontproperties=fb)
    ax.axhline(0, color="#8a94ab", lw=1.2)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(colors="#c8cede", labelsize=18, length=0)
    ax.set_yticks([])
    for t in ax.get_xticklabels():
        t.set_fontproperties(fs)
    lo, hi = min(0, min(vals)), max(0, max(vals))
    pad = (hi - lo) * 0.12
    ax.set_ylim(lo - (pad if lo < 0 else 0), hi + pad)
    buf = io.BytesIO(); fig.savefig(buf, format="png", transparent=True); plt.close(fig)
    ch = Image.open(buf).convert("RGBA")
    img.paste(ch, (60, 250), ch)
    if note:
        text(d, (110, 990), note, font(SEMI, 30), MUTED)
    return img


KINDS = {"title": v_title, "card": v_card, "stat": v_stat, "quote": v_quote, "timeline": v_timeline,
         "chart": v_chart}


async def speak(say: str, mp3: Path) -> list[dict]:
    import edge_tts
    words = []
    com = edge_tts.Communicate(say, VOICE, rate="+0%", boundary="WordBoundary")
    with open(mp3, "wb") as fh:
        async for c in com.stream():
            if c["type"] == "audio":
                fh.write(c["data"])
            elif c["type"] == "WordBoundary":
                words.append({"t": c["offset"] / 1e7, "d": c["duration"] / 1e7, "w": c["text"]})
    return words


def dur(p: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(p)], capture_output=True, text=True).stdout.strip())


def srt_time(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int((s % 1) * 1000):03}"


def main(name: str):
    spec = importlib.util.spec_from_file_location("script", ROOT / "longform" / name / "script.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    out = ROOT / "longform" / "out"; work = out / f"{name}_work"
    work.mkdir(parents=True, exist_ok=True)
    chapter, clips, cues, chapters, t0 = "", [], [], [], 0.0
    for i, (vis, say) in enumerate(mod.SCENES):
        kind, *args = vis.split("|")
        if kind == "title" and args[0].lower().startswith("chapter"):
            chapter = f"{args[0]} · {args[1]}"
            chapters.append((t0, args[1]))
        elif kind == "title" and not chapters:
            chapters.append((0.0, "Intro"))
        png, mp3, mp4 = work / f"{i:03}.png", work / f"{i:03}.mp3", work / f"{i:03}.mp4"
        KINDS[kind](chapter, *args).save(png)
        if not mp3.exists():
            for attempt in range(4):
                try:
                    words = asyncio.run(speak(say, mp3)); break
                except Exception as e:      # flaky network: retry
                    print("tts retry", i, e)
            (work / f"{i:03}.json").write_text(json.dumps(words))
        words = json.loads((work / f"{i:03}.json").read_text())
        hold = 0.9 if kind == "title" else 0.5
        d = dur(mp3) + hold
        n = int(d * FPS) + 1
        # slow push-in: 0 -> 4% over the scene
        vf = (f"scale=2304:1296,zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={n}:s={W}x{H}:fps={FPS},format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(png), "-i", str(mp3),
                        "-filter_complex", f"[0:v]{vf}[v];[1:a]apad=pad_dur={hold},aresample=48000[a]",
                        "-map", "[v]", "-map", "[a]", "-t", f"{d:.3f}", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "20", "-c:a", "aac", "-b:a", "160k", str(mp4)], check=True)
        clips.append(mp4)
        group = []          # subtitles: ~8 words per line
        for w in words:
            group.append(w)
            if len(group) >= 8 or w["w"].endswith((".", "?", "!")):
                cues.append((t0 + group[0]["t"], t0 + group[-1]["t"] + group[-1]["d"], " ".join(g["w"] for g in group)))
                group = []
        if group:
            cues.append((t0 + group[0]["t"], t0 + group[-1]["t"] + group[-1]["d"], " ".join(g["w"] for g in group)))
        t0 += dur(mp4)
        print(f"scene {i + 1}/{len(mod.SCENES)}  {t0 / 60:.1f} min", flush=True)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
    final = out / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(final)], check=True, cwd=work)
    (out / f"{name}.srt").write_text("".join(f"{k + 1}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n"
                                             for k, (a, b, t) in enumerate(cues)), encoding="utf-8")
    stamp = lambda t: f"{int(t // 60)}:{int(t % 60):02}"
    desc = (f"{mod.TITLE}\n\nThe full story of India's first fully Indian-owned bank: how it was founded in 1911, "
            "nationalised in 1969, and how it ended up with record losses, five years of RBI restrictions, fraud cases "
            "and repeated fines. Every claim is sourced below; allegations are labelled as allegations.\n\nChapters\n"
            + "\n".join(f"{stamp(t)} {c}" for t, c in chapters) + "\n\nSources\n" + "\n".join(mod.SOURCES)
            + "\n\nThis video is for education and information only, not financial advice. If anything here is wrong, "
              "tell us in the comments and we will correct it.\n\n#CentralBankOfIndia #Banking #IndianEconomy #RBI")
    (out / f"{name}_description.txt").write_text(desc, encoding="utf-8")
    thumb(mod, out / f"{name}_thumb.jpg")
    print("done", final, f"{t0 / 60:.1f} min")


def thumb(mod, path: Path):
    img = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1280, 720), fill=BG)
    d.rectangle((0, 0, 22, 720), fill=AMBER)
    text(d, (70, 70), "CENTRAL BANK", font(BOLD, 112), WHITE)
    text(d, (70, 190), "OF INDIA", font(BOLD, 112), WHITE)
    text(d, (70, 360), "₹6,430 CRORE", font(BOLD, 118), AMBER)
    text(d, (70, 495), "LOST IN ONE YEAR", font(BOLD, 74), WHITE)
    text(d, (70, 620), "The rise, the fall and the scandals", font(SEMI, 40), MUTED)
    img.save(path, quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
