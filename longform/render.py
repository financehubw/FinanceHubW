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
import tempfile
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


ART: list = [None]        # current scene's background picture (set per scene by main)
LAYOUT = ["left"]          # left: dark gradient behind left-side text; center: vignette; blur: chart backdrop


def art_bg() -> Image.Image:
    from PIL import ImageEnhance, ImageFilter
    if ART[0] is None:
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        for i in range(H):
            a = max(0, 1 - abs(i - H * 0.35) / (H * 0.9))
            d.line([(0, i), (W, i)], fill=tuple(int(BG[k] + (PANEL[k] - BG[k]) * a) for k in range(3)))
        return img
    img = ART[0].convert("RGB").resize((W, H))
    if LAYOUT[0] == "blur":
        return ImageEnhance.Brightness(img.filter(ImageFilter.GaussianBlur(28))).enhance(0.28)
    img = ImageEnhance.Brightness(img).enhance(0.8)
    shade = Image.new("L", (W, H))
    sd = ImageDraw.Draw(shade)
    if LAYOUT[0] == "left":       # dark on the left where the text sits, the picture shows on the right
        for x in range(W):
            sd.line([(x, 0), (x, H)], fill=int(235 * max(0.0, min(1.0, 1.25 - x / (W * 0.75)))))
    else:                         # centre text: dark band through the middle, picture at the edges
        for y in range(H):
            sd.line([(0, y), (W, y)], fill=int(205 * max(0.25, 1 - abs(y - H * 0.47) / (H * 0.62))))
    dark = Image.new("RGB", (W, H), (6, 9, 18))
    return Image.composite(dark, img, shade)


def base(chapter: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = art_bg()
    d = ImageDraw.Draw(img)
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


_KP = [None]
KOKORO_VOICE = "bm_george"        # deep British documentary narrator (Kokoro-82M, Apache-2.0, free on CPU)


def speak_kokoro(say: str, mp3: Path) -> list[dict]:
    import numpy as np
    import soundfile as sf
    sys.path.insert(0, str(ROOT / "social"))
    from shorts_factory import _kokoro_join
    if _KP[0] is None:
        from kokoro import KPipeline
        _KP[0] = KPipeline(lang_code="b", repo_id="hexgrad/Kokoro-82M")
    return _kokoro_join(_KP[0](say, voice=KOKORO_VOICE, speed=1.0), mp3, np, sf)


_CB = [None]


def _deep_reference() -> str:
    """A deep, steady male reference voice for Chatterbox to speak in: ~15 s from Kokoro's 'bm_george' voice
    (Apache-2.0, open weights). Same text and voice every time, so every part of the film gets the same narrator."""
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline
    import os
    voice = os.environ.get("NARRATOR_VOICE", "bm_george")      # a film can pick its narrator (script NARRATOR)
    ref = Path(tempfile.gettempdir()) / f"narrator_ref_{voice}.wav"
    if not ref.exists():
        line = ("This is a story about money, power, and the people who were trusted with both. "
                "It begins in Bombay, more than a hundred years ago, with a young clerk and a simple idea. "
                "What happened next would take a century to unfold.") if voice == "bm_george" else (
                "This is a story about money, power, and the people who were trusted with both. "
                "It begins with a simple promise, made a long time ago, by people who meant to keep it. "
                "What happened next would take decades to unfold.")
        pipe = KPipeline(lang_code="a" if voice.startswith("a") else "b")
        chunks = [np.asarray(a) for _, _, a in pipe(line, voice=voice, speed=1.0)]
        sf.write(str(ref), np.concatenate(chunks), 24000)
    return str(ref)


def speak_chatterbox(say: str, mp3: Path) -> list[dict]:
    """Human-sounding narration with Chatterbox (Resemble AI, MIT licence, open weights, runs on CPU).
    Sentence by sentence with natural, varied pauses; word times are spread over each sentence by length
    (close enough for subtitles); then a light broadcast master (high-pass, gentle compression, loudness)."""
    import random as _r
    import re as _re
    import numpy as np
    import soundfile as sf
    import torch
    if _CB[0] is None:
        from chatterbox.tts import ChatterboxTTS
        torch.manual_seed(11)
        _CB[0] = ChatterboxTTS.from_pretrained(device="cpu")
        _CB.append(_deep_reference())
    m = _CB[0]
    sents = [x.strip() for x in _re.split(r"(?<=[.!?])\s+", say.strip()) if x.strip()]
    rnd = _r.Random(len(say))
    audio, words, off = [], [], 0.0
    for k, s_ in enumerate(sents):
        torch.manual_seed(11 + k)
        a = m.generate(s_, audio_prompt_path=_CB[1], exaggeration=0.4, cfg_weight=0.4).squeeze().numpy()
        nz = np.where(np.abs(a) > 0.01)[0]                       # trim the model's leading/trailing silence
        if len(nz):
            a = a[max(0, nz[0] - 800): nz[-1] + 1600]
        dur = len(a) / m.sr
        toks = s_.split(); tot = sum(len(t) + 1 for t in toks) or 1; t = 0.05
        for tk in toks:
            d = dur * 0.94 * (len(tk) + 1) / tot
            w = tk.strip(".,!?;:\"'")
            if w:
                words.append({"t": off + t, "d": max(0.05, d * 0.9), "w": w})
            t += d
        gap = rnd.uniform(0.18, 0.34) if k < len(sents) - 1 else 0.15
        audio += [a, np.zeros(int(gap * m.sr), dtype=a.dtype)]
        off += dur + gap
    wav = mp3.with_suffix(".cb.wav"); sf.write(str(wav), np.concatenate(audio), m.sr)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af",
                    "atempo=1.08,highpass=f=60,equalizer=f=140:t=q:w=1.1:g=3,equalizer=f=3500:t=q:w=1.5:g=-1.5,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200,loudnorm=I=-16:TP=-1.5:LRA=9",
                    "-ar", "44100", "-b:a", "192k", str(mp3)], check=True)
    wav.unlink(missing_ok=True)
    for w in words:                     # the master speeds speech up 8% (atempo=1.08): keep subtitles in step
        w["t"] /= 1.08; w["d"] /= 1.08
    return words


def fetch_art(prompt: str, seed: int, path: Path) -> Image.Image | None:
    """Free AI picture from Pollinations (FLUX, no key). None if it fails: the scene falls back to the plain backdrop."""
    import time
    import urllib.parse
    import urllib.request
    if path.exists() and path.stat().st_size > 20_000:
        return Image.open(path)
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
           + f"?width=1920&height=1080&nologo=true&seed={seed}&model=flux")
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "FinanceHubW/1.0"})
            data = urllib.request.urlopen(req, timeout=180).read()
            if len(data) > 20_000:
                path.write_bytes(data)
                return Image.open(path)
        except Exception as e:
            print("  art retry", attempt + 1, e)
        time.sleep(8 * (attempt + 1))
    return None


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
        art = getattr(mod, "ART", None)
        ART[0] = fetch_art(f"{art[i]}, {mod.STYLE}", 1000 + i, work / f"{i:03}_art.jpg") if art else None
        LAYOUT[0] = "blur" if kind == "chart" else "left" if kind in ("card", "timeline") else "center"
        KINDS[kind](chapter, *args).save(png)
        if not mp3.exists():
            words = None
            try:
                words = speak_kokoro(say, mp3)
            except Exception as e:
                print("kokoro failed, using edge-tts:", e)
                for attempt in range(4):
                    try:
                        words = asyncio.run(speak(say, mp3)); break
                    except Exception as e2:      # flaky network: retry
                        print("tts retry", i, e2)
            (work / f"{i:03}.json").write_text(json.dumps(words))
        words = json.loads((work / f"{i:03}.json").read_text())
        hold = 0.9 if kind == "title" else 0.5
        d = dur(mp3) + hold
        n = int(d * FPS) + 1
        # documentary camera: alternate slow push-in, pull-out and drifts so no two cuts move the same way
        moves = [("1+0.06*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
                 ("1.06-0.06*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
                 ("1.07", "(iw-iw/zoom)*on/{n}", "ih/2-(ih/zoom/2)"),
                 ("1.07", "(iw-iw/zoom)*(1-on/{n})", "ih/2-(ih/zoom/2)")]
        z, x, y = (m.format(n=n) for m in moves[i % 4])
        vf = (f"scale=2304:1296,zoompan=z='{z}':x='{x}':y='{y}'"
              f":d={n}:s={W}x{H}:fps={FPS},fade=t=in:d=0.25,format=yuv420p")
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
    joined = work / "joined.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(joined)], check=True, cwd=work)
    # music bed: a slow, dark ambient drone synthesised here (no licences, no Content ID), ducked under the voice
    drone = ("aevalsrc='0.5*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.05*t))+0.35*sin(2*PI*82.41*t)*(0.6+0.4*sin(2*PI*0.031*t))"
             "+0.25*sin(2*PI*110*t)*(0.5+0.5*sin(2*PI*0.023*t))+0.12*sin(2*PI*164.81*t)*(0.5+0.5*sin(2*PI*0.017*t))'"
             f":s=48000:d={t0 + 1:.0f},lowpass=f=700,aecho=0.8:0.7:900:0.35,volume=0.05,afade=t=in:d=4,"
             f"afade=t=out:st={max(0, t0 - 6):.1f}:d=6")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(joined), "-f", "lavfi", "-i", drone,
                    "-filter_complex", "[1:a]aformat=channel_layouts=stereo[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(final)], check=True)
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
    thumb(mod, out / f"{name}_thumb.jpg", work / "000_art.jpg")
    print("done", final, f"{t0 / 60:.1f} min")


def thumb(mod, path: Path, art: Path | None = None):
    img = Image.new("RGB", (1280, 720), BG)
    if art and art.exists():
        ART[0], LAYOUT[0] = Image.open(art), "left"
        img = art_bg().resize((1280, 720))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 22, 720), fill=AMBER)
    text(d, (70, 70), "CENTRAL BANK", font(BOLD, 112), WHITE)
    text(d, (70, 190), "OF INDIA", font(BOLD, 112), WHITE)
    text(d, (70, 360), "₹6,430 CRORE", font(BOLD, 118), AMBER)
    text(d, (70, 495), "LOST IN ONE YEAR", font(BOLD, 74), WHITE)
    text(d, (70, 620), "The rise, the fall and the scandals", font(SEMI, 40), MUTED)
    img.save(path, quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
