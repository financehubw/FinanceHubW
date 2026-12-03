"""Sound design for the long-form documentaries: every effect is synthesised here from noise and tones, so there is
nothing to license. place() turns the scene list into timed hits; build() renders them into one stereo track."""
import re

import numpy as np

SR = 48000
_R = np.random.default_rng(5)


def _t(d): return np.arange(int(d * SR)) / SR
def _env(n, a, r): e = np.ones(n); a, r = int(a * SR), int(r * SR); e[:a] = np.linspace(0, 1, max(a, 1))[:a]; e[-r:] *= np.linspace(1, 0, r) ** 2; return e


def _bandnoise(d, lo, hi):
    """White noise swept from lo to hi Hz (log), via a cheap one-pole band filter per sample block."""
    n = int(d * SR); x = _R.standard_normal(n); out = np.zeros(n); f = np.geomspace(lo, hi, n)
    yl = yh = 0.0
    for k in range(0, n, 256):
        c = f[k]; al = np.exp(-2 * np.pi * c * 1.6 / SR); ah = np.exp(-2 * np.pi * c / 1.6 / SR)
        seg = x[k:k + 256]; o = np.empty_like(seg)
        for j, v in enumerate(seg):
            yl = al * yl + (1 - al) * v; yh = ah * yh + (1 - ah) * v; o[j] = yl - yh
        out[k:k + 256] = o
    return out / (np.abs(out).max() + 1e-9)


def whoosh(d=0.7, up=True):
    w = _bandnoise(d, 300, 5000) if up else _bandnoise(d, 5000, 300)
    t = np.linspace(0, 1, len(w)); return w * np.sin(np.pi * t) ** 2 * 0.8


def whip(): return whoosh(0.28, False) * 1.1
def sub_drop(d=1.6): t = _t(d); return np.sin(2 * np.pi * np.cumsum(np.geomspace(90, 28, len(t))) / SR) * np.exp(-t * 2.2)


def impact():
    t = _t(1.8); body = np.sin(2 * np.pi * np.cumsum(np.geomspace(140, 40, len(t))) / SR) * np.exp(-t * 4)
    crack = _R.standard_normal(len(t)) * np.exp(-t * 30) * 0.5
    tail = np.convolve(_R.standard_normal(len(t)) * np.exp(-t * 3), np.ones(40) / 40, "same") * 0.15
    return np.tanh((body + crack + tail) * 1.6)


def braam(d=3.2):
    t = _t(d); s = np.zeros_like(t)
    for f, a in [(55, 1), (55 * 1.5, .5), (110, .6), (165, .3), (220, .2)]:
        s += a * np.sign(np.sin(2 * np.pi * f * t * (1 + 0.003 * np.sin(2 * np.pi * 5 * t))))
    s = np.convolve(s, np.ones(24) / 24, "same")
    return np.tanh(s * 0.6) * _env(len(t), 0.04, d * 0.8) * 0.7


def riser(d=2.2):
    t = _t(d); tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(200, 1400, len(t))) / SR) * 0.3
    return (tone + _bandnoise(d, 400, 7000) * 0.6) * (t / d) ** 2.2


def reverse_cymbal(d=1.8):
    t = _t(d); n = _R.standard_normal(len(t)); n = n - np.convolve(n, np.ones(6) / 6, "same")
    return (n * np.exp(-t * 3))[::-1] * 0.6


def heartbeat(d=4.0):
    t = _t(d); s = np.zeros_like(t)
    for b in np.arange(0, d, 0.95):
        for o, a in ((0, 1), (0.26, .65)):
            k = int((b + o) * SR); m = min(len(t) - k, int(0.25 * SR))
            if m > 0: tt = np.arange(m) / SR; s[k:k + m] += a * np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 22)
    return s * 1.4


def clock(d=4.0):
    t = _t(d); s = np.zeros_like(t)
    for k, b in enumerate(np.arange(0, d, 0.5)):
        i = int(b * SR); m = int(0.03 * SR); tt = np.arange(min(m, len(t) - i)) / SR
        s[i:i + len(tt)] += np.sin(2 * np.pi * (2600 if k % 2 else 2200) * tt) * np.exp(-tt * 260) * 0.5
    return s


def paper(d=0.6):
    n = _bandnoise(d, 1500, 4000) * (0.5 + 0.5 * np.abs(np.sin(np.linspace(0, 9, int(d * SR)))))
    return n * _env(len(n), 0.03, 0.2) * 0.5


def scribble(d=0.9):
    n = _bandnoise(d, 2500, 6000); t = np.linspace(0, d, len(n))
    return n * (0.3 + 0.7 * (np.sin(2 * np.pi * 7 * t) > 0)) * _env(len(n), 0.02, 0.1) * 0.35


def shutter():
    t = _t(0.18); c = _R.standard_normal(len(t)) * np.exp(-t * 90)
    c[int(0.07 * SR):] += _R.standard_normal(len(t) - int(0.07 * SR)) * np.exp(-t[:len(t) - int(0.07 * SR)] * 120)
    return c * 0.6


def typing(d=1.6):
    s = np.zeros(int(d * SR)); rnd = np.random.default_rng(2); b = 0.0
    while b < d - 0.05:
        i = int(b * SR); tt = np.arange(int(0.02 * SR)) / SR
        s[i:i + len(tt)] += rnd.standard_normal(len(tt)) * np.exp(-tt * 300) * rnd.uniform(.25, .5); b += rnd.uniform(.06, .16)
    return s


def glitch(d=0.5):
    n = _R.standard_normal(int(d * SR)); gate = np.repeat(_R.random(int(d * 40)) > 0.45, SR // 40)[:len(n)]
    n[:len(gate)] *= gate; return np.round(n * 4) / 4 * 0.35


def ding():
    t = _t(1.4); return sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1320, 1), (2640, .3), (3960, .12))) * np.exp(-t * 4) * 0.35


def cash_register(): return np.concatenate([shutter() * .6, np.zeros(int(.05 * SR)), ding()])


def thunder(d=3.0):
    t = _t(d); n = np.convolve(_R.standard_normal(len(t)), np.ones(120) / 120, "same") * 6
    return np.tanh((_R.standard_normal(len(t)) * np.exp(-t * 25) * .6 + n * np.exp(-t * 1.2))) * 0.8


def glass(): t = _t(1.2); return (_R.standard_normal(len(t)) * np.exp(-t * 6) - 0) * 0.3 + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 7) * .08 for f in (3100, 4700, 6200))
def tape_stop(d=0.8): t = _t(d); return np.sin(2 * np.pi * np.cumsum(np.linspace(220, 20, len(t))) / SR) * (1 - t / d) * 0.4


FX = {"whoosh": lambda: whoosh(), "whoosh_down": lambda: whoosh(0.7, False), "whip": whip, "sub": sub_drop,
      "impact": impact, "braam": braam, "riser": riser, "revcym": reverse_cymbal, "heartbeat": heartbeat,
      "clock": clock, "paper": paper, "scribble": scribble, "shutter": shutter, "typing": typing, "glitch": glitch,
      "ding": ding, "cash": cash_register, "thunder": thunder, "glass": glass, "tapestop": tape_stop}
GAIN = {"whoosh": .6, "whoosh_down": .55, "whip": .6, "sub": .6, "impact": .55, "braam": .45, "riser": .5, "revcym": .45,
        "heartbeat": .5, "clock": .25, "paper": .45, "scribble": .35, "shutter": .4, "typing": .3, "glitch": .3,
        "ding": .3, "cash": .35, "thunder": .4, "glass": .35, "tapestop": .4}

GRIM = re.compile(r"arrest|jail|imprison|convict|charge-sheet|fraud|forg|collapse|liquidat|rigorous", re.I)


def place(jobs):
    """(time, effect) hits for a serious documentary: punctuation, never comedy."""
    hits, t, k = [], 0.0, 0
    for j in jobs:
        kind, args, dur, text = j["kind"], j["args"], j["dur"], " ".join(j["args"])
        if kind == "title":
            hits += [(t - 2.2, "riser"), (t - 1.8, "revcym"), (t, "braam" if "chapter" in args[0].lower() else "impact"), (t, "sub")]
        elif kind == "stat":
            hits += [(t - 0.15, "whip"), (t + 0.05, "impact"), (t + 0.05, "sub")]
            if re.search(r"profit", text, re.I): hits.append((t + 1.4, "cash"))
        elif kind == "chart":
            hits += [(t, "whoosh"), (t + 0.3, "clock")]
        elif kind == "timeline":
            hits += [(t, "whoosh"), (t + 0.4, "clock")]
        elif kind == "quote":
            hits += [(t, "whoosh_down"), (t + 0.2, "heartbeat")]
        else:
            hits.append((t, ["whoosh", "whip", "whoosh_down"][k % 3])); k += 1
        if j.get("doc") is not None or j.get("news"):
            sp = dur * 0.45 if kind in ("stat", "chart") else 0.0
            hits += [(t + sp + 0.15, "paper"), (t + sp + 1.2, "scribble")]
            if j.get("doc"): hits.append((t + sp + max(1.6, min(2.6, dur * 0.45)), "impact"))
        if j.get("archive"): hits.append((t + 0.1, "shutter"))
        if kind == "card" and GRIM.search(text): hits.append((t + 0.3, "heartbeat"))
        if re.search(r"Sources on screen|^Sources$", args[0]): hits.append((t + 0.2, "typing"))
        if re.search(r"divergence|hid|unauthorised", text, re.I): hits.append((t + 0.1, "glitch"))
        if re.search(r"verdict|acquit|discharg|Supreme Court", text, re.I): hits.append((t + 0.6, "thunder"))
        t += dur
    return [(max(0.0, a), b) for a, b in hits]


# Real recordings (BigSoundBank, royalty-free CC0-like licence, not in Content ID) beat synthesis for foley and hits;
# risers, reverse cymbals and braams stay synthesised (the library has none).
LIBRARY = ["whoosh", "whip", "sub", "impact", "heartbeat", "clock", "paper", "scribble", "shutter", "typing", "glitch",
           "cash", "thunder", "glass", "tapestop"]


def _library(name, libdir):
    import os
    import urllib.request
    import wave
    if not libdir or name not in LIBRARY:
        return None
    f = os.path.join(libdir, name + ".wav")
    if not os.path.exists(f):
        try:
            os.makedirs(libdir, exist_ok=True)
            repo = os.environ.get("GITHUB_REPOSITORY", "financehubw/FinanceHubW")
            urllib.request.urlretrieve(f"https://github.com/{repo}/releases/download/sfx/{name}.wav", f)
        except Exception as e:
            print("  sfx library missing:", name, e); return None
    with wave.open(f) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        if w.getnchannels() == 2: a = a[::2]
    return a * 0.8


def build(hits, total, path, libdir=None):
    import wave
    out = np.zeros(int((total + 4) * SR)); cache = {}
    for at, name in hits:
        if name not in cache:
            lib = _library(name, libdir)
            cache[name] = (lib if lib is not None else FX[name]()) * GAIN[name]
        s = cache[name]; i = int(at * SR); m = min(len(s), len(out) - i)
        if m > 0: out[i:i + m] += s[:m]
    out = np.tanh(out * 0.9)[:int(total * SR)]
    pcm = (np.stack([out, out], 1) * 32000).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return path


AMBIENCE = [(r"Chapter 1\b|Bank for Indians|Government Takes", "amb_city"), (r"London", "amb_rain"),
            (r"Bad Loan|Leash|Regulator|For Sale", "amb_office"), (r"The Cases|Who Didn't Pay", "amb_court")]


def ambience(chapters, total, path, libdir):
    """Quiet room/location beds under each chapter (city, rain, office, court), crossfaded, around -38 dB under the voice."""
    import wave
    out = np.zeros(int((total + 1) * SR))
    marks = [(t, next((a for pat, a in AMBIENCE if re.search(pat, name)), "amb_room")) for t, name in chapters] or [(0.0, "amb_room")]
    for k, (a, name) in enumerate(marks):
        b = marks[k + 1][0] if k + 1 < len(marks) else total
        lib = _library_any(name, libdir)
        if lib is None or len(lib) < SR:
            continue
        n = int((b - a + 2) * SR); bed = np.tile(lib, n // len(lib) + 1)[:n]
        fade = int(2 * SR); env = np.ones(n); env[:fade] = np.linspace(0, 1, fade); env[-fade:] = np.linspace(1, 0, fade)
        i = max(0, int((a - 1) * SR)); m = min(n, len(out) - i)
        out[i:i + m] += (bed * env)[:m] * 0.22
    pcm = (np.stack([out, out], 1)[:int(total * SR)] * 32000).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return path


def _library_any(name, libdir):
    LIBRARY.append(name) if name not in LIBRARY else None
    return _library(name, libdir)


def eerie_bed(total, chapters, path):
    """A faint unsettling layer under the score: a low beating tritone drone, cold wind, and a slow glassy shimmer
    that rises in the darker chapters. Felt more than heard, the 'chills' layer."""
    import wave
    n = int(total * SR); t = np.arange(n) / SR
    drone = (np.sin(2 * np.pi * 41.2 * t) + 0.7 * np.sin(2 * np.pi * 58.3 * t) + 0.35 * np.sin(2 * np.pi * 82.9 * t)) * 0.33
    wind = np.convolve(_R.standard_normal(n), np.ones(400) / 400, "same") * 6
    wind *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 23.0) ** 2
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * t / 17.0)
    shimmer = (np.sin(2 * np.pi * 1244.5 * t) + 0.6 * np.sin(2 * np.pi * 1760 * t + 0.4) + 0.3 * np.sin(2 * np.pi * 2489 * t)) * 0.05 * lfo ** 3
    bed = drone * 0.5 + wind * 0.35 + shimmer
    level = np.full(n, 0.5)
    for k, (a, name) in enumerate(chapters):
        b = chapters[k + 1][0] if k + 1 < len(chapters) else total
        if re.search(r"Bad Loan|Didn't Pay|Cases|Regulator|London|Intro", name):
            level[int(a * SR):int(b * SR)] = 1.0
    level = np.convolve(level, np.ones(SR * 3) / (SR * 3), "same")        # 3 s glides between chapter moods
    bed = np.tanh(bed * level * 0.9) * 0.06
    pcm = (np.stack([bed, bed * 0.97], 1) * 32000).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return path
