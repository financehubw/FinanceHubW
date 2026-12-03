"""Turn the creator's own narration recordings into the per-scene voice files the film is built from.

    python longform/tools/ingest_voice.py <film> <out_dir> rec1.m4a rec2.m4a ...

Record in order, any number of files (one per chapter is easiest). Mistakes are fine: stop, pause, re-read the
sentence. For every sentence the LAST clean take is kept and everything else (retakes, coughs, dead air) is cut.
Writes <out_dir>/NNN.mp3 + NNN.json (word timings) for every scene, the same files the AI voice stage makes,
plus report.txt listing any sentence that could not be found so it can be re-recorded."""
import difflib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
CLEAN = ("highpass=f=75,lowpass=f=15000,afftdn=nr=14:nf=-42:tn=1,deesser=i=0.35,"
         "equalizer=f=180:t=q:w=1.0:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,"
         "acompressor=threshold=-20dB:ratio=3.5:attack=8:release=180:makeup=3,loudnorm=I=-16:TP=-1.5:LRA=9")


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def sentences(text):
    return [s for s in re.split(r"(?<=[.?!])\s+", text.strip()) if s]


def transcribe(wav):
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(wav), word_timestamps=True, vad_filter=True, beam_size=5)
    return [{"w": w.word.strip(), "n": norm(w.word), "t": w.start, "e": w.end} for s in segs for w in s.words if norm(w.word)]


def find_takes(tw, sent, start):
    """Every place at or after `start` where the transcript reads like this sentence (fuzzy)."""
    toks = [norm(x) for x in sent.split() if norm(x)]
    L = len(toks); out = []
    if not L:
        return out
    for p in range(start, max(start, len(tw) - max(1, L // 2)) + 1):
        win = [x["n"] for x in tw[p:p + L + 3]]
        sm = difflib.SequenceMatcher(None, toks, win, autojunk=False)
        if sm.ratio() > 0.72 and tw[p]["n"] and (toks[0][:3] == tw[p]["n"][:3] or toks[1:2] and toks[1][:3] == tw[p]["n"][:3]):
            blocks = [b for b in sm.get_matching_blocks() if b.size]
            end = p + blocks[-1].b + blocks[-1].size - 1
            out.append((p, end, sm.ratio()))
    groups = []                                   # overlapping windows are the same take: keep its best fit
    for t in out:
        if groups and t[0] - groups[-1][-1][0] < max(2, L // 2):
            groups[-1].append(t)
        else:
            groups.append([t])
    return [max(g, key=lambda t: t[2]) for g in groups]


def main(film, out_dir, files):
    spec = importlib.util.spec_from_file_location("s", ROOT / film / "script.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    raw = out / "_all.wav"; lst = out / "_list.txt"
    lst.write_text("".join(f"file '{Path(f).resolve()}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-ac", "1", "-ar", str(SR),
                    "-af", CLEAN, str(raw)], check=True)
    tw = transcribe(raw); print("transcribed words:", len(tw))
    cursor, report = 0, []
    all_s = [(i, s) for i, (_, say) in enumerate(mod.SCENES) for s in sentences(say)]
    picks = {}
    for k, (i, s) in enumerate(all_s):
        takes = find_takes(tw, s, cursor)
        if not takes:
            report.append(f"scene {i}: NOT FOUND: {s}"); continue
        nxt = find_takes(tw, all_s[k + 1][1], cursor) if k + 1 < len(all_s) else []
        limit = min((t[0] for t in nxt if t[0] > takes[0][0]), default=len(tw))
        ok = [t for t in takes if t[0] < limit] or takes[:1]
        best = max(ok, key=lambda t: (t[2] > 0.85, t[0]))          # the last clean take before the next sentence
        picks.setdefault(i, []).append(best); cursor = best[1] + 1
    for i, (_, say) in enumerate(mod.SCENES):
        mp3, js = out / f"{i:03}.mp3", out / f"{i:03}.json"
        segs = picks.get(i, [])
        if not segs:
            continue
        parts, words, t = [], [], 0.0
        for a, b, _ in segs:
            s0, s1 = max(0, tw[a]["t"] - 0.08), tw[b]["e"] + 0.12
            pf = out / f"_p{i:03}_{len(parts)}.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{s0:.3f}", "-to", f"{s1:.3f}", "-i", str(raw),
                            "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", str(pf)], check=True)
            for x in tw[a:b + 1]:
                words.append({"t": round(t + x["t"] - s0, 3), "d": round(x["e"] - x["t"], 3), "w": x["w"]})
            parts.append(pf); t += (s1 - s0) + 0.28
        gap = out / "_gap.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.28", str(gap)], check=True)
        cl = out / f"_c{i:03}.txt"; cl.write_text("".join(f"file '{p.resolve()}'\nfile '{gap.resolve()}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(cl), "-c:a", "libmp3lame", "-q:a", "2",
                        str(mp3)], check=True)
        js.write_text(json.dumps(words))
    for f in out.glob("_*"):
        f.unlink()
    missing = [i for i in range(len(mod.SCENES)) if not (out / f"{i:03}.mp3").exists()]
    (out / "report.txt").write_text("\n".join(report + [f"scenes with no audio: {missing}"]))
    print("\n".join(report[-20:]), "\nscenes with no audio:", missing)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
