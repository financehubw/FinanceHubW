"""Turn one Daily edition (site/media/daily/YYYY-MM-DD/01.jpg ...) into a vertical news Short.

Each 4:5 slide sits in the middle of a 9:16 frame over a blurred, darkened copy of itself,
with a slow push-in, soft crossfades and the FinanceHubW mark at the bottom. The music bed is
synthesized here (no samples), so the channel owns the audio outright. No voice.

    python social/daily_short.py 2026-10-09        -> build/daily-2026-10-09.mp4
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "motion"))
import sound  # noqa: E402

W, H, FPS = 1080, 1920, 30
HOLD, FADE = 4.6, 0.5           # seconds each slide is on screen, crossfade length
COVER_HOLD = 3.2                # the cover is the hook; keep it short


def frame(slide: Path, out: Path) -> None:
    img = Image.open(slide).convert("RGB")
    bg = img.resize((int(H * img.width / img.height), H)).crop((0, 0, W, H)) \
        if img.width / img.height < W / H else img.resize((W, int(W * img.height / img.width)))
    bg = bg.resize((W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.22)
    fg = img.resize((W, int(W * img.height / img.width)), Image.LANCZOS)
    y = (H - fg.height) // 2 - 40
    bg.paste(fg, (0, y))
    icon = ROOT / "brand" / "financehubw-icon.png"
    if icon.exists():
        m = Image.open(icon).convert("RGBA")
        m.thumbnail((96, 96))
        bg.paste(m, ((W - m.width) // 2, H - 230), m)
    bg.save(out, quality=95)


def music(seconds: float, out: Path, hits=()) -> None:
    """Dark tense pulse (owned outright, synthesized): a low A drone, a dissonant high cluster, filtered-noise air,
    and a 92 bpm heartbeat kick. Optional `hits` (seconds) add a deep sub impact on the big numbers."""
    sr = sound.SR
    n = int(seconds * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(7)
    drone = 0.30 * np.sin(2 * np.pi * 55 * t) + 0.18 * np.sin(2 * np.pi * 55.4 * t) + 0.10 * np.sin(2 * np.pi * 110.3 * t)
    drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
    cluster = 0.035 * (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 932.3 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t))
    air = rng.standard_normal(n)
    k = 400                                                         # cheap low-pass: moving average
    air = np.convolve(air, np.ones(k) / k, mode="same") * 0.9 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t))
    mix = drone + cluster + air
    beat = 60 / 92
    kick_len = int(0.35 * sr)
    kt = np.arange(kick_len) / sr
    kick = np.sin(2 * np.pi * (48 + 60 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 9)
    for b0 in np.arange(0.0, seconds, beat):
        for off, g in ((0.0, 0.55), (0.18, 0.30)):                   # lub-dub heartbeat
            a = int((b0 + off) * sr)
            seg = kick[: max(0, min(kick_len, n - a))] * g
            mix[a:a + len(seg)] += seg
    sub_len = int(1.6 * sr)
    st_ = np.arange(sub_len) / sr
    sub = np.sin(2 * np.pi * (38 + 40 * np.exp(-st_ * 6)) * st_) * np.exp(-st_ * 2.2)
    for h in hits:
        a = int(h * sr)
        seg = sub[: max(0, min(sub_len, n - a))] * 1.1
        mix[a:a + len(seg)] += seg
    fade = np.minimum(1, t / 0.6) * np.minimum(1, (seconds - t) / 1.5)
    mix *= fade
    st = np.stack([mix, mix], 1)
    wavfile.write(out, sr, (st / max(1e-6, np.abs(st).max()) * 0.8 * 32767).astype(np.int16))


def build(date: str) -> Path:
    folder = ROOT / "site" / "media" / "daily" / date
    slides = sorted(folder.glob("[0-9][0-9].jpg"))
    if not slides:
        sys.exit(f"no slides in {folder}")
    out = ROOT / "build" / f"daily-{date}.mp4"
    out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        holds = [COVER_HOLD] + [HOLD] * (len(slides) - 1)
        args, filt = [], []
        for i, s in enumerate(slides):
            f = td / f"{i:02d}.jpg"
            frame(s, f)
            d = holds[i] + FADE
            args += ["-loop", "1", "-t", f"{d:.2f}", "-i", str(f)]
            n = int(d * FPS)
            filt.append(f"[{i}:v]scale=1188:-1,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':"
                        f"y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},setsar=1[v{i}]")
        last, off = "v0", 0.0
        for i in range(1, len(slides)):
            off += holds[i - 1]
            filt.append(f"[{last}][v{i}]xfade=transition=fade:duration={FADE}:offset={off:.2f}[x{i}]")
            last = f"x{i}"
        total = sum(holds) + FADE
        wav = td / "m.wav"
        music(total, wav)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *args, "-i", str(wav),
               "-filter_complex", ";".join(filt) + f";[{len(slides)}:a]loudnorm=I=-16:TP=-1.5[a]",
               "-map", f"[{last}]", "-map", "[a]", "-t", f"{total:.2f}",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
               "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
    return out


if __name__ == "__main__":
    print(build(sys.argv[1]))
