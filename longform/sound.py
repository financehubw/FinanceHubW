"""Stereo sound design for the documentaries (10/10 plan, step 3). Everything is synthesised: nothing to license.

design(jobs, total, path) renders one stereo track = act score + per-chapter room beds + characterful stamps,
with designed silences. edit.py mixes it under the voice instead of the old music + ambience + eerie beds.
"""
import re

import numpy as np
import wave

SR = 48000
R = np.random.default_rng(11)


def t_(d): return np.arange(int(d * SR)) / SR


def noise(d, lo=None, hi=None, brown=False):
    x = R.standard_normal(int(d * SR))
    if brown:
        x = np.cumsum(x); x -= np.convolve(x, np.ones(4801) / 4801, "same"); x /= np.abs(x).max() + 1e-9
    if lo or hi:
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
        X[(f < (lo or 0)) | (f > (hi or SR))] = 0; x = np.fft.irfft(X, len(x))
    return x / (np.abs(x).max() + 1e-9)


def env(n, a, r):
    e = np.ones(n); a, r = max(int(a * SR), 1), max(int(r * SR), 1)
    e[:a] = np.linspace(0, 1, a)[:n]; e[-r:] *= np.linspace(1, 0, min(r, n)) ** 2; return e


def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))


def reverb(x, rt, wet=0.35, damp=4000):
    """Cheap convolution reverb: exponentially decaying filtered noise IR (rt = RT60 in s)."""
    ir = noise(rt) * np.exp(-6.9 * t_(rt) / rt); ir = lowpass(ir, damp); ir /= np.sqrt((ir ** 2).sum()) + 1e-9
    n = len(x) + len(ir); w = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]
    return (1 - wet) * x + wet * w * 0.6


def pan(x, p):  # p in -1..1, constant power
    a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def wide(x):  # decorrelated stereo for beds
    return np.stack([x, np.roll(x, int(0.013 * SR)) * 0.95 + R.standard_normal(len(x)) * 1e-4], 1)


# ---------- score: one state per act ----------
def pluck(f, d=1.4):  # harpsichord-ish: bright decaying harmonics
    t = t_(d); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + k * 1.5)) / k for k in range(1, 9)) * 0.5


def score_act1(d):  # harpsichord + upright bass, genteel, slow
    out = np.zeros(int(d * SR)); prog = [(146.8, 220.0, 293.7), (130.8, 196.0, 261.6), (110.0, 164.8, 220.0), (123.5, 185.0, 246.9)]
    beat = 0.75; k = 0; t = 0.0
    while t < d - 2:
        ch = prog[(k // 8) % 4]; i = int(t * SR)
        note = ch[k % 3] * (2 if k % 4 == 3 else 1); p = pluck(note); out[i:i + len(p)] += p[:len(out) - i] * 0.35
        if k % 4 == 0:
            b = np.sin(2 * np.pi * ch[0] / 2 * t_(1.6)) * np.exp(-t_(1.6) * 2.5); out[i:i + len(b)] += b[:len(out) - i] * 0.5
        t += beat; k += 1
    return reverb(lowpass(out, 6000), 1.2, 0.25)


def score_act2(d):  # one held low string with portamento + barely-audible detuned sine
    t = t_(d); f = 73.4 * (1 + 0.03 * np.sin(2 * np.pi * t / 23))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 7)) * (0.8 + 0.2 * np.sin(2 * np.pi * 5.2 * t))
    return lowpass(s, 1400) * 0.25 + np.sin(2 * np.pi * 441.7 * t) * 0.012 * env(len(t), 4, 4)


def score_act3(d):  # the score leaves: sub drone + transformer hum + machine room
    t = t_(d)
    return (np.sin(2 * np.pi * 40 * t) * 0.35 + np.sin(2 * np.pi * 50 * t) * 0.06 + np.sin(2 * np.pi * 100 * t) * 0.03
            + lowpass(noise(d, brown=True), 300) * 0.15) * env(len(t), 3, 3)


def score_clock(d):  # Ch6: no music, a clock tape-loop slightly out of sync
    out = np.zeros(int(d * SR)); tk = noise(0.03, 2000, 7000) * np.exp(-t_(0.03) * 140)
    t = 0.0; k = 0
    while t < d:
        i = int(t * SR); out[i:i + len(tk)] += tk[:len(out) - i] * (0.12 if k % 2 else 0.09); t += 1.0 + 0.013 * np.sin(k / 3); k += 1
    return reverb(out, 1.8, 0.5)


def score_piano(d):  # one piano, single notes, wide reverb, never resolving (ends on the 2nd)
    out = np.zeros(int(d * SR)); notes = [329.6, 293.7, 246.9, 293.7, 220.0, 246.9, 329.6, 370.0]
    t = 1.0; k = 0
    while t < d - 3:
        f = notes[k % len(notes)]; n = t_(4.5)
        p = sum(np.sin(2 * np.pi * f * h * n) * np.exp(-n * (0.9 + h * .6)) / h ** 1.5 for h in range(1, 6))
        i = int(t * SR); out[i:i + len(p)] += p[:len(out) - i] * 0.22; t += 3.2; k += 1
    return reverb(out, 3.5, 0.55)


# ---------- room beds ----------
def bed_hall(d):  # 1911 banking hall: fan, murmur, tram bell, pigeons, 2.2 s marble tail
    x = lowpass(noise(d, brown=True), 600) * 0.25 + noise(d, 300, 1800) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * t_(d) / 7))
    for s in np.arange(5, d, 17):
        i = int(s * SR); b = sum(np.sin(2 * np.pi * f * t_(1.5)) for f in (1180, 2360)) * np.exp(-t_(1.5) * 3) * 0.06
        x[i:i + len(b)] += b[:len(x) - i]
    return reverb(x, 2.2, 0.4)


def bed_counting(d):  # typewriter + adding machine + coins
    x = lowpass(noise(d, brown=True), 500) * 0.15
    for s in np.cumsum(R.uniform(0.09, 0.5, int(d * 4))):
        if s >= d - .1: break
        i = int(s * SR); c = noise(0.02, 1500, 6000) * np.exp(-t_(0.02) * 200) * 0.12; x[i:i + len(c)] += c
    return reverb(x, 0.9, 0.3)


def bed_rain(d):  # London: rain on glass, distant Tube rumble
    t = t_(d); x = noise(d, 2000, 9000) * 0.12 + lowpass(noise(d, brown=True), 120) * 0.25 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 41) ** 8)
    return lowpass(x, 7000)


def bed_office(d):  # regulator office: aircon + fluorescent ballast buzz, dead room (0.4 s)
    t = t_(d); return reverb(noise(d, 200, 2500) * 0.06 + np.sin(2 * np.pi * 120 * t) * 0.02 + np.sin(2 * np.pi * 240 * t) * 0.008, 0.4, 0.15)


def bed_cage(d):  # the ambience narrows: low-pass sweep from open to closed over the chapter
    x = bed_office(d) + lowpass(noise(d, brown=True), 800) * 0.2
    n = len(x); out = np.zeros(n); seg = SR
    for a in range(0, n, seg):
        fc = 6000 * (1 - a / n) ** 2 + 250; out[a:a + seg] = lowpass(x[a:a + seg], fc)
    return reverb(out, 0.8, 0.3)


def bed_recovery(d):  # empty hall, a fan, chair scrapes, near silence; 1.8 s
    t = t_(d); x = noise(d, 100, 900) * 0.04 * (1 + 0.15 * np.sin(2 * np.pi * 4 * t))
    for s in np.arange(9, d, 23):
        i = int(s * SR); sc = noise(0.5, 300, 2500) * np.sin(np.pi * t_(0.5) / 0.5) * 0.08; x[i:i + len(sc)] += sc[:len(x) - i]
    return reverb(x, 1.8, 0.5)


def bed_street(d):  # the city today: traffic, the odd horn, a temple bell
    x = lowpass(noise(d, brown=True), 900) * 0.3 + noise(d, 500, 3000) * 0.03
    for s in np.arange(6, d, 19):
        i = int(s * SR); h = np.sign(np.sin(2 * np.pi * 420 * t_(0.35))) * env(int(.35 * SR), .02, .1) * 0.03; x[i:i + len(h)] += lowpass(h, 2500)[:len(x) - i]
    for s in np.arange(14, d, 31):
        i = int(s * SR); b = sum(np.sin(2 * np.pi * f * t_(3)) / k for k, f in enumerate((660, 1667, 2420), 1)) * np.exp(-t_(3) * 1.2) * 0.05
        x[i:i + len(b)] += b[:len(x) - i]
    return x


# ---------- stamps: six characters ----------
def stamp(kind):
    t = t_(2.0)
    if kind == "convicted":
        s = np.sin(2 * np.pi * 90 * t) * np.exp(-t * 6) + noise(2, 80, 3000) * np.exp(-t * 25) * 0.8 + noise(2, 1000, 6000) * np.exp(-t * 40) * .3
        return reverb(s, 2.0, 0.4)
    if kind == "acquitted":
        return noise(.25, 600, 3000) * np.exp(-t_(.25) * 30) * 0.5 + np.sin(2 * np.pi * 330 * t_(.25)) * np.exp(-t_(.25) * 25) * .2
    if kind == "lifted":
        u = t_(1.0); return noise(1.0, 800, 6000) * np.sin(np.pi * u) ** 2 * 0.3 + np.sin(2 * np.pi * np.cumsum(np.linspace(60, 160, len(u))) / SR) * np.exp(-u * 3) * .3
    if kind == "penalty":
        tap = noise(.05, 1500, 5000) * np.exp(-t_(.05) * 90) * .5; o = np.zeros(int(.12 * SR)); k = int(.06 * SR)
        o[:len(tap)] += tap; o[k:k + len(tap)] += tap; return o
    if kind == "liquidated":
        s = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 3) + lowpass(noise(2), 700) * np.exp(-t * 4) * .5; return reverb(s, 1.6, .5)
    if kind == "restricted":
        u = t_(1.2); hiss = noise(1.2, 3000, 9000) * np.exp(-u * 4) * .25
        clamp = np.zeros(len(u)); c = (np.sin(2 * np.pi * 1900 * t_(.4)) + np.sin(2 * np.pi * 2730 * t_(.4))) * np.exp(-t_(.4) * 12) * .3
        clamp[int(.25 * SR):int(.25 * SR) + len(c)] += c; return hiss + clamp + np.sin(2 * np.pi * 55 * u) * np.exp(-u * 5) * .4
    return np.zeros(10)


STAMPS = [(r"Verdict|convicted|imprisonment", "convicted"), (r"Acquitted|acquits|discharged|'no evidence'", "acquitted"),
          (r"lifts PCA", "lifted"), (r"penalt|\bfine[sd]?\b|in RBI fines", "penalty"), (r"liquidation|collapse", "liquidated"),
          (r"Prompt Corrective Action|What PCA means", "restricted")]

BEDS = {1: bed_hall, 2: bed_counting, 3: bed_rain, 4: bed_office, 5: bed_cage, 6: bed_recovery, 7: bed_street, 8: bed_street}
SCORE = {0: score_act3, 1: score_act1, 2: score_act1, 3: score_act2, 4: score_act2, 5: score_act3, 6: score_clock, 7: score_piano, 8: score_piano}


def design(jobs, total, path, hits_path):
    """Writes the ducked bed (score + rooms, gated) to path and the never-ducked hits (stamps, subs) to hits_path."""
    n = int(total * SR) + SR
    score, beds, fx = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros((n, 2))
    gate = np.ones(n)  # designed silences / dips applied to score + beds (never to stamps)
    # chapter spans
    spans, ch, t, start = [], 0, 0.0, 0.0
    marks = []
    for j in jobs:
        a = "|".join(map(str, j["args"])) if isinstance(j["args"], (list, tuple)) else str(j["args"])
        if j["kind"] == "title" and a.startswith("Chapter"):
            spans.append((ch, start, t)); ch = int(re.search(r"\d+", a).group()); start = t
        marks.append((t, j, a)); t += j["dur"]
    spans.append((ch, start, t))
    for c, a, b in spans:
        d = b - a
        if d < 1: continue
        i = int(a * SR); f = int(1.5 * SR)
        for buf, src, g in ((score, SCORE.get(c, score_act3)(d), 0.5), (beds, BEDS.get(c, bed_office)(d) if c else bed_office(d) * .5, 0.45)):
            src = src[:len(buf) - i] * env(len(src[:len(buf) - i]), 1.5, 1.5) * g
            buf[i:i + len(src)] += wide(src)
    # cold open: room tone only, one sub drop when the number lands
    co = spans[0][2]; gate[:int(min(co, 999) * SR)] *= 0.0 if co else 1
    sub = np.sin(2 * np.pi * np.cumsum(np.geomspace(70, 28, int(2.5 * SR))) / SR) * np.exp(-t_(2.5) * 1.5) * 0.9
    _d0 = getattr(jobs[0], 'get', lambda *_: 0)('sdelay') or 0; k0 = int((_d0 + .2) * SR)
    fx[k0:k0 + len(sub)] += pan(sub, 0)
    for t0, j, a in marks:
        d = j["dur"]
        if j["kind"] == "card" or j["kind"] == "quote":
            for pat, kind in STAMPS:
                if re.search(pat, a, re.I):
                    at = t0 + 0.6; s = stamp(kind); i = int(at * SR)
                    gate[max(0, i - int(.3 * SR)):i] *= np.linspace(1, .25, i - max(0, i - int(.3 * SR)))  # 0.3 s dip before
                    rec = int(.8 * SR); gate[i:i + rec] *= np.linspace(.25, 1, len(gate[i:i + rec]))
                    fx[i:i + len(s)] += pan(s, 0.1)[:n - i] * 0.9
                    if kind == "acquitted":  # Act I release: 2 s of room tone only
                        gate[i:i + 2 * SR] *= 0.0; gate[i + 2 * SR:i + 3 * SR] *= np.linspace(0, 1, SR)
                    break
        if j["kind"] == "stat":  # every landed figure: low sub + one bowed note
            i = int((t0 + .5) * SR); s = np.sin(2 * np.pi * np.cumsum(np.geomspace(60, 30, int(1.5 * SR))) / SR) * np.exp(-t_(1.5) * 2) * .6
            bow = score_act2(3.0)[:3 * SR] * env(3 * SR, .6, 1.5) * .8
            fx[i:i + len(s)] += pan(s, 0)[:n - i]; fx[i:i + len(bow)] += wide(bow)[:n - i]
            if "1.44 lakh crore" in a:  # 1.2 s of nothing after the number
                k = int((t0 + 2.0) * SR); gate[k:k + int(1.2 * SR)] = 0; gate[k + int(1.2 * SR):k + int(2.2 * SR)] *= np.linspace(0, 1, SR)
        if j["kind"] == "title" and "Chapter 1" in a:  # the only pure 'time' sound: a lobby clock, ~15 s
            i = int(t0 * SR); tk = noise(.04, 1500, 5000) * np.exp(-t_(.04) * 120) * .15
            for s in range(15):
                k = i + s * SR; fx[k:k + len(tk)] += pan(tk, -0.6)[:n - k]
    # room tone everywhere: silence is never digital zero
    room = lowpass(noise(n / SR, brown=True), 700) * 0.02
    bed = (score + beds) * gate[:, None] + wide(room)
    for buf, p in ((bed, path), (fx, hits_path)):
        x = (np.clip(buf / max(1.0, np.abs(buf).max() / 0.9), -1, 1) * 32767).astype("<i2")
        with wave.open(str(p), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    return path, hits_path
