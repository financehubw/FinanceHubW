"""Animated documentary renderer: every frame moves, nothing sits like a slide.

    python longform/animate.py cboi

Per scene:
  * background: an AI scene picture split into foreground and background with a depth model
    (Depth Anything V2 Small, free on CPU). The two layers move at different speeds, so the camera
    seems to travel through the scene (the 2.5D parallax look of faceless documentary channels).
  * motion graphics on top: headings and points slide in one by one in time with the narration, big numbers
    count up, chart bars grow, timeline entries draw in.
  * film grain, a light flicker and a vignette on every frame; a soft fade between scenes; an ambient music bed.
Voice, subtitles, chapters, description and thumbnail come from render.py.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render as R  # noqa: E402

W, H, FPS = R.W, R.H, R.FPS
OS = 1.12                       # background pictures are kept 12% larger than the frame so the camera can move


# ------------------------------------------------------------------ layered overlays
def canvas():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def chrome(chapter: str) -> Image.Image:
    img, d = canvas()
    d.rectangle((0, 0, W, 8), fill=R.AMBER)
    if chapter:
        R.text(d, (90, 60), chapter.upper(), R.font(R.SEMI, 30), R.MUTED)
    f = R.font(R.BOLD, 30)
    R.text(d, (W - 90 - R.tlen(d, "FINANCEHUBW", f), 60), "FINANCEHUBW", f, R.AMBER)
    return img


def L_title(a, b=""):
    out = []
    img, d = canvas()
    if a.lower().startswith("chapter"):
        R.text(d, (W / 2, 360), a.upper(), R.font(R.SEMI, 56), R.AMBER, True)
        out.append(img)
        img, d = canvas()
        f, ls = R.fit(d, b, R.SERIF, 1500, 2, 140)
        y = 460
        for l in ls:
            R.text(d, (W / 2, y), l, f, R.WHITE, True); y += f.size + 18
        out.append(img)
    else:
        f, ls = R.fit(d, a, R.SERIF, 1600, 2, 150)
        y = 320
        for l in ls:
            R.text(d, (W / 2, y), l, f, R.WHITE, True); y += f.size + 16
        d.rectangle((W / 2 - 120, y + 30, W / 2 + 120, y + 38), fill=R.AMBER)
        out.append(img)
        if b:
            img, d = canvas()
            R.text(d, (W / 2, y + 80), b, R.font(R.SEMI, 54), R.MUTED, True)
            out.append(img)
    return out


def L_card(head, *lines):
    out = []
    img, d = canvas()
    f, hl = R.fit(d, head, R.SERIF, 1500, 2, 100)
    n = len(lines)
    size = 54 if n <= 2 else 48 if n == 3 else 44 if n == 4 else 40
    lf = R.font(R.SEMI, size)
    wrapped = [R.wrap(d, line, lf, 1300) for line in lines]
    total = len(hl) * (f.size + 12) + 100 + sum(len(w) * (size + 12) + 26 for w in wrapped)
    y = max(170, H - total - 120)          # sits low-left like a documentary lower third, picture above it
    for l in hl:
        R.text(d, (110, y), l, f, R.WHITE); y += f.size + 12
    d.rectangle((110, y + 18, 230, y + 26), fill=R.AMBER)
    out.append(img)
    y += 80
    for i, ls in enumerate(wrapped):
        img, d = canvas()
        d.ellipse((115, y + size * 0.35, 115 + size * 0.42, y + size * 0.35 + size * 0.42), fill=R.AMBER)
        for l in ls:
            R.text(d, (175, y), l, lf, (235, 238, 245)); y += size + 12
        y += 26
        out.append(img)
    return out


def L_quote(q, src):
    out = []
    img, d = canvas()
    R.text(d, (130, 200), "“", R.font(R.SERIF, 260), R.AMBER)
    out.append(img)
    img, d = canvas()
    f, ls = R.fit(d, q, R.SERIF, 1580, 4, 88)
    y = 390
    for l in ls:
        R.text(d, (190, y), l, f, R.WHITE); y += f.size + 20
    out.append(img)
    img, d = canvas()
    R.text(d, (190, y + 40), "— " + src, R.font(R.SEMI, 40), R.MUTED)
    out.append(img)
    return out


def L_timeline(*items):
    pairs = list(zip(items[::2], items[1::2]))
    y0, step = 200, min(160, 760 // max(1, len(pairs)))
    out = []
    for i, (yr, ev) in enumerate(pairs):
        img, d = canvas()
        y = y0 + i * step
        if i:
            d.rectangle((300, y - step + 48, 306, y + 18), fill=(90, 100, 125))
        d.ellipse((288, y + 18, 318, y + 48), fill=R.AMBER)
        R.text(d, (110, y + 6), yr, R.font(R.BOLD, 52), R.AMBER)
        f, ls = R.fit(d, ev, R.SEMI, 1380, 2, 48)
        yy = y + 8
        for l in ls:
            R.text(d, (360, yy), l, f, R.WHITE); yy += f.size + 8
        out.append(img)
    return out


NUM = re.compile(r"^(\D*?)(\d[\d,]*(?:\.\d+)?)(\D*)$")


def stat_layer(big, shown=None):
    img, d = canvas()
    s = shown if shown is not None else big
    f, ls = R.fit(d, big, R.BOLD, 1700, 1, 230, 90)
    R.text(d, (W / 2, 300), s, f, R.AMBER, True)
    return img, f.size


def L_stat_rest(big, label, note=""):
    _, fs = stat_layer(big)
    out = []
    img, d = canvas()
    lf, ll = R.fit(d, label, R.SEMI, 1500, 2, 64)
    y = 340 + fs
    for l in ll:
        R.text(d, (W / 2, y), l, lf, R.WHITE, True); y += lf.size + 12
    out.append(img)
    if note:
        img, d = canvas()
        R.text(d, (W / 2, y + 40), note, R.font(R.SEMI, 38), R.MUTED, True)
        out.append(img)
    return out


def chart_layer(title, labels, values, unit, note, p):
    """The chart with every bar grown to fraction p of its value."""
    vals = ",".join(str(float(v) * p) for v in values.split(","))
    R.ART[0], R.LAYOUT[0] = None, "blur"
    img = R.v_chart("", title, labels, vals, unit, note).convert("RGBA")
    # v_chart paints a background; keep only what differs from it (the chart itself)
    bg = R.art_bg().convert("RGBA")
    a = np.asarray(img).astype(np.int16); b = np.asarray(bg).astype(np.int16)
    mask = (np.abs(a - b).sum(axis=2) > 18).astype(np.uint8) * 255
    out = np.asarray(img).copy(); out[..., 3] = mask
    return Image.fromarray(out)


# ------------------------------------------------------------------ background with depth parallax
_DEPTH = [None]


def depth_split(art: Image.Image):
    """(background RGB, foreground RGB, foreground alpha) at OS x frame size, all uint8 numpy."""
    import cv2
    bw, bh = int(W * OS), int(H * OS)
    rgb = np.asarray(art.convert("RGB").resize((bw, bh), Image.LANCZOS))
    try:
        if _DEPTH[0] is None:
            from transformers import pipeline
            _DEPTH[0] = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
        dep = np.asarray(_DEPTH[0](art.convert("RGB").resize((768, 432)))["depth"].resize((bw, bh))).astype(np.float32)
        dep = (dep - dep.min()) / max(1e-6, dep.max() - dep.min())
        thr = np.percentile(dep, 62)
        alpha = np.clip((dep - thr) / 0.08, 0, 1)
        alpha = cv2.GaussianBlur(alpha, (0, 0), 6)
        hole = cv2.dilate((alpha > 0.15).astype(np.uint8) * 255, np.ones((41, 41), np.uint8))
        small = cv2.resize(rgb, (bw // 3, bh // 3))
        filled = cv2.inpaint(small, cv2.resize(hole, (bw // 3, bh // 3)), 9, cv2.INPAINT_TELEA)
        filled = cv2.resize(filled, (bw, bh))
        hm = (cv2.GaussianBlur(hole, (0, 0), 8).astype(np.float32) / 255)[..., None]
        bg = (rgb * (1 - hm) + filled * hm).astype(np.uint8)
        return bg, rgb, (alpha * 255).astype(np.uint8)
    except Exception as e:
        print("  depth unavailable, single-layer camera:", e)
        return rgb, rgb, np.zeros((bh, bw), np.uint8)


def shade_for(layout: str) -> np.ndarray:
    x = np.linspace(0, 1, W)[None, :]
    y = np.linspace(0, 1, H)[:, None]
    if layout == "left":
        dark = np.clip(1.25 - x / 0.75, 0, 1) * 0.85 + 0 * y
        dark = np.maximum(dark, np.clip((y - 0.55) / 0.45, 0, 1) * 0.55)
    elif layout == "blur":
        dark = np.full((H, W), 0.72)
    else:
        dark = np.maximum(0.25, 1 - np.abs(y - 0.47) / 0.62) * 0.75 + 0 * x
    vig = np.clip(((x - 0.5) ** 2 + (y - 0.5) ** 2) * 1.6, 0, 0.45)
    keep = (1 - dark) * (1 - vig) * 0.92
    return keep.astype(np.float32)[..., None]


def ease(t):
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 3


# ------------------------------------------------------------------ one scene
def render_scene(job: dict) -> str:
    import cv2
    i, kind, args, chapter, dur, out = job["i"], job["kind"], job["args"], job["chapter"], job["dur"], job["out"]
    work = Path(job["work"])
    art_p = work / f"{i:03}_art.jpg"
    layout = "blur" if kind == "chart" else "left" if kind in ("card", "timeline") else "center"
    if art_p.exists():
        art = Image.open(art_p)
        if layout == "blur":
            from PIL import ImageFilter
            art = art.filter(ImageFilter.GaussianBlur(18))
        bg, fg, fa = depth_split(art) if layout != "blur" else (*[np.asarray(art.convert("RGB").resize((int(W * OS), int(H * OS))))] * 2, np.zeros((int(H * OS), int(W * OS)), np.uint8))
    else:
        base = np.asarray(R.art_bg().resize((int(W * OS), int(H * OS))))
        bg, fg, fa = base, base, np.zeros(base.shape[:2], np.uint8)
    shade = shade_for(layout)
    rng = np.random.default_rng(i)
    grain = [rng.normal(0, 7, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
    grain = [cv2.resize(g, (W, H))[..., None] for g in grain]

    # overlay layers and their start times
    chrome_l = np.asarray(chrome(chapter)).astype(np.float32) / 255
    if kind == "title":
        layers = L_title(*args)
    elif kind == "card":
        layers = L_card(*args)
    elif kind == "quote":
        layers = L_quote(*args)
    elif kind == "timeline":
        layers = L_timeline(*args)
    elif kind == "stat":
        layers = L_stat_rest(*args)
    else:
        layers = []
    n = max(1, len(layers))
    span = min(max(dur * 0.55, 1.0), 1.4 * n + 0.6)
    starts = [0.25 + k * (span / n) for k in range(len(layers))]
    if kind == "stat":
        starts = [1.5 + k * 0.6 for k in range(len(layers))]
    L = [np.asarray(l).astype(np.float32) / 255 for l in layers]

    stat_cache, chart_cache = {}, {}
    m_big = NUM.match(args[0]) if kind == "stat" else None
    if m_big and re.search(r"\d", m_big.group(3)):
        m_big = None
    move = i % 4
    frames = int(dur * FPS) + 1
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", job["mp3"], "-filter_complex",
                             f"[1:a]apad=pad_dur=2,atrim=0:{dur:.3f},aresample=48000[a]", "-map", "0:v", "-map", "[a]",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    bw, bh = bg.shape[1], bg.shape[0]
    for fno in range(frames):
        t = fno / FPS
        p = t / max(dur, 0.1)
        sp = 0.5 - 0.5 * math.cos(math.pi * p)         # smooth camera progress
        if move == 0:   z, dx, dy = 1.0 + 0.05 * sp, 0.0, 0.0
        elif move == 1: z, dx, dy = 1.05 - 0.05 * sp, 0.0, 0.0
        elif move == 2: z, dx, dy = 1.02, -0.5 + sp, 0.0
        else:           z, dx, dy = 1.02, 0.5 - sp, -0.2 + 0.4 * sp
        def warp(img, zz, ddx, ddy, flags=cv2.INTER_LINEAR):
            s = (W / bw) * OS * zz / OS * 1.0
            s = zz * W / (bw / OS)
            tx = (W - bw * s) / 2 + ddx * (bw * s - W) * 0.45
            ty = (H - bh * s) / 2 + ddy * (bh * s - H) * 0.45
            M = np.float32([[s, 0, tx], [0, s, ty]])
            return cv2.warpAffine(img, M, (W, H), flags=flags, borderMode=cv2.BORDER_REFLECT)
        b = warp(bg, z, dx, dy).astype(np.float32)
        if fa.any():
            zf = 1 + (z - 1) * 2.2 + 0.02
            f_ = warp(fg, zf, dx * 1.8, dy * 1.8).astype(np.float32)
            a_ = (warp(fa, zf, dx * 1.8, dy * 1.8).astype(np.float32) / 255)[..., None]
            b = b * (1 - a_) + f_ * a_
        flick = 1 + 0.025 * math.sin(t * 7.3 + i) * math.sin(t * 2.1)
        frame = b * shade * flick + grain[fno % 6]
        if kind == "chart":
            q = round(ease(t / 2.2) * 24) / 24
            if q not in chart_cache:
                chart_cache[q] = np.asarray(chart_layer(*args[:4], args[4] if len(args) > 4 else "", max(q, 0.001))).astype(np.float32) / 255
            ov = chart_cache[q]
            frame = frame * (1 - ov[..., 3:]) + ov[..., :3] * 255 * ov[..., 3:]
        if kind == "stat":
            if m_big:
                pre, num, suf = m_big.groups()
                val = float(num.replace(",", "")); dec = len(num.split(".")[1]) if "." in num else 0
                cur = val * ease(t / 1.4)
                shown = f"{pre}{cur:,.{dec}f}{suf}" if "," in num else f"{pre}{cur:.{dec}f}{suf}"
            else:
                shown = args[0]
            if shown not in stat_cache:
                stat_cache[shown] = np.asarray(stat_layer(args[0], shown)[0]).astype(np.float32) / 255
            ov = stat_cache[shown]
            a0 = ease(t / 0.4)
            frame = frame * (1 - ov[..., 3:] * a0) + ov[..., :3] * 255 * ov[..., 3:] * a0
        for k, ov in enumerate(L):
            e = ease((t - starts[k]) / 0.7)
            if e <= 0:
                continue
            off = int((1 - e) * 40)
            if off:
                ov = np.roll(ov, off, axis=0); ov[:off] = 0
            a_ = ov[..., 3:] * e
            frame = frame * (1 - a_) + ov[..., :3] * 255 * a_
        frame = frame * (1 - chrome_l[..., 3:]) + chrome_l[..., :3] * 255 * chrome_l[..., 3:]
        fade = min(1.0, t / 0.35, (dur - t) / 0.35)
        if fade < 1:
            frame = frame * max(fade, 0)
        proc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait()
    return out


# ------------------------------------------------------------------ whole film
def main(name: str):
    import asyncio
    from concurrent.futures import ThreadPoolExecutor
    spec = importlib.util.spec_from_file_location("script", R.ROOT / "longform" / name / "script.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    out = R.ROOT / "longform" / "out"; work = out / f"{name}_work"
    work.mkdir(parents=True, exist_ok=True)
    art = getattr(mod, "ART", None)
    if art:   # fetch all pictures in parallel while the voice is being made
        pool = ThreadPoolExecutor(4)
        futs = [pool.submit(R.fetch_art, f"{art[i]}, {mod.STYLE}", 1000 + i, work / f"{i:03}_art.jpg")
                for i in range(len(mod.SCENES))]
    jobs, chapter, chapters, t0, cues = [], "", [], 0.0, []
    for i, (vis, say) in enumerate(mod.SCENES):
        kind, *args = vis.split("|")
        if kind == "title" and args[0].lower().startswith("chapter"):
            chapter = f"{args[0]} · {args[1]}"; chapters.append((t0, args[1]))
        elif kind == "title" and not chapters:
            chapters.append((0.0, "Intro"))
        mp3 = work / f"{i:03}.mp3"; js = work / f"{i:03}.json"
        if not (mp3.exists() and js.exists()):
            try:
                words = R.speak_kokoro(say, mp3)
            except Exception as e:
                print("kokoro failed, edge-tts:", e)
                words = asyncio.run(R.speak(say, mp3))
            js.write_text(json.dumps(words))
        words = json.loads(js.read_text())
        dur = R.dur(mp3) + (1.0 if kind == "title" else 0.6)
        jobs.append({"i": i, "kind": kind, "args": args, "chapter": chapter if kind != "title" else "", "dur": dur,
                     "mp3": str(mp3), "out": str(work / f"{i:03}.mp4"), "work": str(work)})
        group = []
        for w in words:
            group.append(w)
            if len(group) >= 8 or w["w"].endswith((".", "?", "!")):
                cues.append((t0 + group[0]["t"], t0 + group[-1]["t"] + group[-1]["d"], " ".join(g["w"] for g in group))); group = []
        if group:
            cues.append((t0 + group[0]["t"], t0 + group[-1]["t"] + group[-1]["d"], " ".join(g["w"] for g in group)))
        t0 += dur
        print(f"voice {i + 1}/{len(mod.SCENES)}  {t0 / 60:.1f} min", flush=True)
    if art:
        got = sum(1 for f in futs if f.result() is not None)
        print(f"pictures: {got}/{len(futs)}", flush=True)
    # depth model is loaded once per worker; two workers use both CPU cores
    with ProcessPoolExecutor(2) as ex:
        for k, o in enumerate(ex.map(render_scene, jobs)):
            print(f"scene {k + 1}/{len(jobs)} rendered", flush=True)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{Path(j['out']).name}'\n" for j in jobs))
    joined = work / "joined.mp4"; final = out / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(joined)], check=True, cwd=work)
    drone = ("aevalsrc='0.5*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.05*t))+0.35*sin(2*PI*82.41*t)*(0.6+0.4*sin(2*PI*0.031*t))"
             "+0.25*sin(2*PI*110*t)*(0.5+0.5*sin(2*PI*0.023*t))+0.12*sin(2*PI*164.81*t)*(0.5+0.5*sin(2*PI*0.017*t))'"
             f":s=48000:d={t0 + 1:.0f},lowpass=f=700,aecho=0.8:0.7:900:0.35,volume=0.05,afade=t=in:d=4,"
             f"afade=t=out:st={max(0, t0 - 6):.1f}:d=6")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(joined), "-f", "lavfi", "-i", drone, "-filter_complex",
                    "[1:a]aformat=channel_layouts=stereo[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(final)], check=True)
    (out / f"{name}.srt").write_text("".join(f"{k + 1}\n{R.srt_time(a)} --> {R.srt_time(b)}\n{t}\n\n"
                                             for k, (a, b, t) in enumerate(cues)), encoding="utf-8")
    stamp = lambda t: f"{int(t // 60)}:{int(t % 60):02}"
    desc = (f"{mod.TITLE}\n\nThe full story of India's first fully Indian-owned bank: how it was founded in 1911, "
            "nationalised in 1969, and how it ended up with record losses, five years of RBI restrictions, fraud cases "
            "and repeated fines. Every claim is sourced below; allegations are labelled as allegations.\n\nChapters\n"
            + "\n".join(f"{stamp(t)} {c}" for t, c in chapters) + "\n\nSources\n" + "\n".join(mod.SOURCES)
            + "\n\nThis video is for education and information only, not financial advice. If anything here is wrong, "
              "tell us in the comments and we will correct it.\n\n#CentralBankOfIndia #Banking #IndianEconomy #RBI")
    (out / f"{name}_description.txt").write_text(desc, encoding="utf-8")
    R.thumb(mod, out / f"{name}_thumb.jpg", work / "000_art.jpg")
    print("done", final, f"{t0 / 60:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1])
