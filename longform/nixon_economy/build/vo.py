"""Free scratch narration (Kokoro, local, no key, no credits) + exact timings + captions.

    python longform/nixon_economy/build/vo.py

Reads production/04_full_script.md. Writes build/out/vo/:
  narration.wav   48 kHz mono, archival gaps + pauses built in
  timings.json    every beat and sentence with real start/end seconds, chapter starts, archival slots
  captions.srt    sentence captions, ≤2 lines of ≤42 characters
The final narration (ElevenLabs "Brian") replaces narration.wav after approval; re-running vo.py with
VO_ENGINE=file VO_FILE=<path-per-sentence dir> is not needed: the assembly reads timings.json, so record
Brian per sentence with the same ids (sentences[].id) and run this script with VO_DIR set to reuse the timing logic.
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
PROD = HERE.parent / "production"
OUT = HERE / "out" / "vo"; OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
VOICE, SPEED = os.environ.get("KOKORO_VOICE", "am_michael"), 0.95
CTA = ("If you want to see how the inflation of the nineteen-seventies was finally broken, watch this next. "
       "And subscribe: we explain how money really works, one decision at a time.")
ARCHIVAL_S, TITLE_S, SILENCE_S, BEAT_GAP, SENT_GAP = 8.0, 3.0, 1.3, 0.35, 0.18
# v4 editor pass: breathing room after the lines that land a point, a longer beat after questions and short punch
# lines, and a soft inhale before each new paragraph, so the read is not one even machine rhythm.
LAND = ("suspend", "gold window", "Nothing leaked", "It is not", "nobody could", "twenty-seven years",
        "seven-eighths", "twelve cents", "backed by nothing but trust", "Rescue or mistake", "who keeps the next one")


def gap_after(text):
    words = len(text.split())
    g = SENT_GAP
    if text.rstrip().endswith("?"):
        g += 0.45
    if words <= 6:
        g += 0.35
    if any(k.lower() in text.lower() for k in LAND):
        g += 0.9
    return g


def breath(rng):
    """A quiet inhale: band-limited noise with a soft rise and fall, about 0.32 s, well under the voice."""
    from scipy.signal import butter, sosfilt
    n = int(0.32 * SR); t = np.arange(n) / n
    w = sosfilt(butter(2, [500, 2600], "bandpass", fs=SR, output="sos"), rng.standard_normal(n))
    w = w / (np.abs(w).max() + 1e-9) * np.sin(np.pi * t) ** 1.5
    return (w * 10 ** (-34 / 20)).astype(np.float32)


def clean(s):
    s = re.sub(r"\*\*[\d:]+\*\*", "", s)
    s = re.sub(r"\[[^\]]*\]", "", s)
    s = s.replace("*", "")
    return re.sub(r"\s+", " ", s).strip()


def parse():
    md = (PROD / "04_full_script.md").read_text()
    body = md[md.index("### CH1"):md.index("---\n\n## Appendix A")]
    events, ch = [], None
    for line in body.split("\n"):
        if line.startswith("### CH"):
            ch = re.match(r"### (CH\d)", line).group(1); events.append(("chapter", ch)); continue
        if not line.strip() or line.startswith("#"):
            continue
        if re.match(r"\*\*[\d:]+\*\*", line):
            events.append(("beat", ch))
        if "ARCHIVAL" in line:
            q = re.search(r'"([^"]+)"', line); events.append(("archival", q.group(1) if q else "archival"))
        if "TITLE CARD" in line:
            events.append(("title", ""))
        t = clean(line)
        if t and re.search(r"[A-Za-z]", t):
            for s in re.split(r"(?<=[.?!])\s+(?=[A-Z\"'])", t):
                if s.strip():
                    events.append(("say", s.strip()))
        if "[SILENCE]" in line or "SILENCE]" in line:
            events.append(("silence", ""))
    events += [("chapter", "END"), ("beat", "END"), ("say", CTA)]
    return events


def line_id(text):
    import hashlib
    return hashlib.sha1(text.encode()).hexdigest()[:12]


def export_lines(path):
    """Every narrated sentence once, in order: id<TAB>text. Final-voice tools read this."""
    seen, rows = set(), []
    for kind, val in parse():
        if kind == "say" and val not in seen:
            seen.add(val); rows.append(f"{line_id(val)}\t{val}")
    Path(path).write_text("\n".join(rows) + "\n"); print(len(rows), "lines ->", path)


def tts():
    from kokoro_onnx import Kokoro
    home = Path.home() / ".cache" / "kokoro"
    k = Kokoro(str(home / "kokoro-v1.0.onnx"), str(home / "voices-v1.0.bin"))
    cache = OUT / "cache"; cache.mkdir(exist_ok=True)
    import hashlib
    ext = Path(os.environ["VO_EXT"]) if os.environ.get("VO_EXT") else None   # final voice: one wav per line, named by line_id()
    def say(text):
        if ext is not None:
            f = ext / f"{line_id(text)}.wav"
            if not f.exists():
                raise SystemExit(f"missing final-voice line {f.name}: {text[:60]}")
            import soundfile as sf
            a, sr = sf.read(str(f), dtype="float32", always_2d=True); a = a.mean(1)
            if sr != SR:
                idx = np.round(np.arange(0, len(a), sr / SR)).astype(int); a = a[idx[idx < len(a)]]
            nz = np.where(np.abs(a) > 0.01)[0]
            return a[max(nz[0] - 480, 0): nz[-1] + 960] if len(nz) else a
        key = cache / (hashlib.sha1(f"{VOICE}{SPEED}{text}".encode()).hexdigest()[:16] + ".npy")
        if key.exists():
            return np.load(key)
        a = _say(text); np.save(key, a); return a
    def _say(text):
        a, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
        idx = np.round(np.arange(0, len(a), sr / SR)).astype(int); idx = idx[idx < len(a)]
        a = a[idx].astype(np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]            # trim leading/trailing silence
        return a[max(nz[0] - 480, 0): nz[-1] + 960] if len(nz) else a
    return say


def main():
    say = tts()
    audio, t = [], 0.0
    beats, sents, chapters, slots = [], [], {}, []
    rng = np.random.default_rng(1971); new_par = True
    def pad(sec):
        nonlocal t
        audio.append(np.zeros(int(sec * SR), np.float32)); t += sec
    for kind, val in parse():
        if kind == "chapter":
            chapters[val] = round(t, 2)
        elif kind == "beat":
            if beats:
                beats[-1]["end"] = round(t, 2)
            if sents:
                pad(BEAT_GAP)
            new_par = True
            beats.append({"id": len(beats), "ch": val, "start": round(t, 2), "text": ""})
        elif kind == "archival":
            slots.append({"start": round(t, 2), "end": round(t + ARCHIVAL_S, 2), "quote": val, "asset": "A01"})
            pad(ARCHIVAL_S)
        elif kind == "title":
            pad(TITLE_S)
        elif kind == "silence":
            pad(SILENCE_S)
        else:
            a = say(val)
            if new_par and sents:   # inhale in the pause before a new paragraph
                b = breath(rng); audio.append(b); t += len(b) / SR; pad(0.06)
            new_par = False
            sents.append({"id": f"s{len(sents):03d}", "beat": beats[-1]["id"], "start": round(t, 2), "end": round(t + len(a) / SR, 2), "text": val})
            beats[-1]["text"] = (beats[-1]["text"] + " " + val).strip()
            audio.append(a); t += len(a) / SR
            pad(gap_after(val))
            print(f"{t:7.1f}s {val[:70]}", flush=True)
    pad(2.0)
    beats[-1]["end"] = round(t, 2)
    wav = np.concatenate(audio)
    wav = wav / max(1e-6, np.abs(wav).max()) * 0.89
    sf.write(OUT / "narration.wav", wav, SR)
    json.dump({"voice": (f"ext:{os.environ['VO_EXT']}" if os.environ.get("VO_EXT") else f"kokoro:{VOICE}@{SPEED}"), "duration": round(t, 2), "chapters": chapters, "beats": beats,
               "sentences": sents, "archival": slots}, open(OUT / "timings.json", "w"), indent=1)
    srt(sents, slots)
    print("duration", round(t, 1))


def wrap(text, width=42):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def ts(x):
    h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def srt(sents, slots):
    cues = [(s["start"], s["end"], s["text"]) for s in sents] + [(a["start"], a["end"], f'[NIXON, AUG 15, 1971] "{a["quote"]}"') for a in slots]
    out, n = [], 0
    for st, en, tx in sorted(cues):
        lines = wrap(tx)
        chunks = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        dur = (en - st) / len(chunks)
        for j, c in enumerate(chunks):
            n += 1
            out.append(f"{n}\n{ts(st + j * dur)} --> {ts(st + (j + 1) * dur)}\n" + "\n".join(c) + "\n")
    (OUT / "captions.srt").write_text("\n".join(out))


if __name__ == "__main__":
    export_lines(sys.argv[2]) if sys.argv[1:2] == ["--export-lines"] else main()
