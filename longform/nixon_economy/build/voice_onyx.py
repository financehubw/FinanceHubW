"""Free final narration: Kokoro am_onyx, one wav per line in out/vo/onyx/<line_id>.wav, Whisper-checked.

    python voice_onyx.py            # generate missing lines, QC every line, auto-retake failures
    VO_EXT=out/vo/onyx python vo.py # then build narration.wav / timings / captions (not run by this script)

Pacing: speed 0.92 (slower than the 0.956 test) and pauses inside a line capped at 0.45 s,
so lines don't rush and the gaps between lines come only from vo.py (0.18 s / beat 0.53 s).
QC: Whisper small.en per line; number words and digits are ignored (Whisper writes 1971 for
'nineteen seventy-one'); any other inserted, dropped or changed word is a failure. Failures are
re-taken at other speeds and with '...' read as a comma, up to 4 takes; the best take is kept and
any line still failing is listed in out/vo/onyx/qc.tsv.
"""
import csv, re, sys
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "vo" / "onyx"; OUT.mkdir(parents=True, exist_ok=True)
VOICE, SPEED, SR = "am_onyx", 0.92, 24000
TAKES = [(0.92, False), (0.90, True), (0.94, True), (0.88, True)]   # (speed, '...' -> ',')
NUMW = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
           "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million "
           "billion trillion percent and point first second third fourth fifth sixth tenth twentieth "
           "thirties forties fifties sixties seventies eighties nineties hundreds".split())
SPELL = {"advisors": "advisers", "us": "u s", "ok": "okay", "mr": "mister"}


def norm(t):
    t = t.lower().replace("-", " ").replace("%", " percent ").replace("u.s.", "u s").replace("’", "'")
    w = re.sub(r"[^a-z0-9' ]", " ", t).split()
    w = " ".join(SPELL.get(x, x) for x in w).split()
    return [x for x in w if not re.search(r"\d", x) and x.rstrip("s") not in NUMW and x not in NUMW]


def squeeze(a, cap=0.45, thr=0.008):
    """Cap every pause inside the line at `cap` seconds and trim the ends."""
    env = np.convolve(np.abs(a), np.ones(240) / 240, mode="same")
    quiet = env < thr; out, i, n = [], 0, len(a)
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]:
            j += 1
        seg = a[i:j]
        if quiet[i] and (j - i) > cap * SR and 0 < i and j < n:
            seg = np.concatenate([seg[: int(cap * SR / 2)], seg[-int(cap * SR / 2):]])
        out.append(seg); i = j
    a = np.concatenate(out); nz = np.where(np.abs(a) > 0.01)[0]
    return a[max(nz[0] - 240, 0): nz[-1] + 480] if len(nz) else a


def main():
    from kokoro_onnx import Kokoro
    from faster_whisper import WhisperModel
    home = Path.home() / ".cache" / "kokoro"
    k = Kokoro(str(home / "kokoro-v1.0.onnx"), str(home / "voices-v1.0.bin"))
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    rows = [l.rstrip("\n").split("\t", 1) for l in open(HERE / "voice_lines.tsv") if l.strip()]
    if len(sys.argv) > 1: rows = rows[: int(sys.argv[1])]

    def check(a, text):
        a16 = a[np.round(np.arange(0, len(a), SR / 16000)).astype(int).clip(0, len(a) - 1)]
        hyp = " ".join(s.text for s in asr.transcribe(a16, beam_size=5, language="en")[0])
        r, h = norm(text), norm(hyp)
        if "$" in hyp or "¢" in hyp:   # Whisper writes "$35" for "thirty-five dollars"
            r = [x for x in r if x not in ("dollar", "dollars", "cents")]; h = [x for x in h if x not in ("dollar", "dollars", "cents")]
        import difflib
        bad = sum(max(b - a_, d - c) for op, a_, b, c, d in
                  difflib.SequenceMatcher(None, r, h, autojunk=False).get_opcodes() if op != "equal")
        return bad, hyp

    qc = []
    for n, (lid, text) in enumerate(rows, 1):
        f = OUT / f"{lid}.wav"; best = None
        if f.exists():
            a, _ = sf.read(f, dtype="float32"); bad, hyp = check(a, text); best = (bad, hyp, a, "cached")
        for sp, comma in ([] if best and best[0] == 0 else TAKES):
            t = text.replace("...", ",") if comma else text
            a, _ = k.create(t, voice=VOICE, speed=sp, lang="en-us"); a = squeeze(a.astype(np.float32))
            bad, hyp = check(a, text)
            if best is None or bad < best[0]: best = (bad, hyp, a, f"speed {sp}{' comma' if comma else ''}")
            if bad == 0: break
        sf.write(f, best[2], SR)
        qc.append({"n": n, "id": lid, "errors": best[0], "take": best[3], "sec": round(len(best[2]) / SR, 2),
                   "wps": round(len(text.split()) / max(0.1, len(best[2]) / SR), 2), "text": text, "heard": best[1].strip()})
        print(f"{n:3}/{len(rows)} err={best[0]} {best[3]:<14} {text[:60]}", flush=True)
    with open(OUT / "qc.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(qc[0]), delimiter="\t"); w.writeheader(); w.writerows(qc)
    fails = [q for q in qc if q["errors"]]
    print(f"DONE lines={len(qc)} failing={len(fails)}"); [print("FAIL", q["id"], q["text"], "| heard:", q["heard"]) for q in fails]


if __name__ == "__main__":
    main()
