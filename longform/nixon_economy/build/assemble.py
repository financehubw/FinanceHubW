"""Assemble the Nixon documentary from the timed narration, the storyboard rules, graphics and 3D clips.

    python longform/nixon_economy/build/assemble.py            # all shots (cached), then the master
    python longform/nixon_economy/build/assemble.py --plan     # write the real-time shot list only

Inputs : out/vo/timings.json + narration.wav (vo.py), out/3d/*.mp4 (scenes3d.py), graphics.py, data/series.json
Outputs: out/shots/*.mp4, out/edl.csv (real-time edit decision list), out/music_bed.wav,
         out/master/nixon_master.mp4 (+ .srt). Archive shots are placeholder slates until PD footage is dropped
         into footage/<asset_id>/ (any .mp4 there is used automatically, in order).
"""
import csv
import json
import os
import math
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "production" / "tools"))
import graphics as G  # noqa: E402
from visual_map import K, FALLBACK  # noqa: E402

OUT = HERE / "out"; SHOTS = OUT / "shots"; MASTER = OUT / "master"; FOOT = HERE / "footage"
for p in (SHOTS, MASTER, FOOT):
    p.mkdir(parents=True, exist_ok=True)
TIM = json.loads((OUT / "vo" / "timings.json").read_text())
SHOT_LEN = 6.5
CHAPTER_NAMES = {"CH1": "Sunday Night, August 15, 1971", "CH2": "The Promise of $35 Gold", "CH3": "The Crisis Nixon Inherited",
                 "CH4": "The Nixon Shock", "CH5": "Life Under the Freeze", "CH6": "Markets on a Rollercoaster",
                 "CH7": "The World Lets Go", "CH8": "The Long Shadow", "CH9": "Rescue or Mistake? The Verdict"}
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "25"]


def plan():
    beats = TIM["beats"]; rows = []
    arch = TIM["archival"]
    for i, b in enumerate(beats):
        t0, t1 = b["start"], b["end"]
        if t1 - t0 < 0.3:
            continue
        probe = b["text"] + (" ARCHIVAL" if any(t0 - 0.01 <= a["start"] < t1 for a in arch) else "")
        hit = next((k for k in K if re.search(k[0], probe)), None)
        ch = b["ch"] if b["ch"] != "END" else "CH9"
        first = (hit[1], hit[2], hit[3]) if hit else FALLBACK[ch]
        alt = (hit[5], hit[4], hit[6]) if hit else FALLBACK[ch]
        if b["ch"] == "END":
            first = alt = ("3D", "Night globe, end screen (3D-02)", "3D02")
        n = max(1, round((t1 - t0) / SHOT_LEN)); seg = (t1 - t0) / n
        for j in range(n):
            ty, vis, ref = first if j % 2 == 0 else alt
            rows.append({"shot": f"E{len(rows) + 1:03d}", "start": round(t0 + j * seg, 3), "end": round(t0 + (j + 1) * seg, 3),
                         "chapter": ch, "type": ty, "visual": vis, "asset": ref, "excerpt": b["text"][:160]})
    # close the small pauses between beats so picture never drifts ahead of the voice
    for a, b in zip(rows, rows[1:]):
        a["end"] = b["start"]
    # snap the very end to the narration length
    rows[-1]["end"] = TIM["duration"]
    upgrade_pass(rows)
    with open(OUT / "edl.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows


# v2 upgrade: repeated text cards and over-used graphics give way to real archival stills from the chapter's pool
STYLE = "v2"
GRADE = "vignette=angle=PI/5:mode=forward,noise=c0s=7:c0f=t+u,eq=contrast=1.04:saturation=0.93:gamma=0.98,format=yuv420p"
POOL = {"CH1": ["A02", "A06"], "CH2": ["A03", "A11", "A06"], "CH3": ["A18", "A06", "A05"], "CH4": ["A06", "A02"],
        "CH5": ["A18", "A12", "A06"], "CH6": ["A11", "A18", "A12"], "CH7": ["A06", "A11", "A19"], "CH8": ["A10", "A19", "A18", "A11"], "CH9": ["A06", "A11", "A18"]}
CAP = {"TXT": 1, "DEF": 1, "MG": 3, "MAP": 2, "3D": 8}


def upgrade_pass(rows):
    seen = {}
    for r in rows:
        if r["type"] == "TXT" and r["asset"] == "A01":
            r["asset"] = "QBLK"
    for r in rows:
        if r["chapter"] == "CH9" and r["start"] > TIM["duration"] - 20:
            continue
        kind = "DEF" if r["asset"] == "DEF" else r["type"]
        if kind not in CAP or r["asset"] in ("QA01", "A01"):
            continue
        key = (r["asset"], r["visual"]) if kind in ("TXT", "DEF") else r["asset"]
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > CAP[kind]:
            pool = [f for f in POOL.get(r["chapter"], []) if (FOOT / f).exists() and any(policy(x)["class"] in ("full", "crop") for x in (FOOT / f).iterdir())]
            if pool:   # spread reuse: the folder whose stills have been seen least, per still
                n = lambda f: sum(x["asset"] == f for x in rows if x["type"] == "ARC") / max(1, sum(policy(y)["class"] in ("full", "crop") for y in (FOOT / f).iterdir()))
                r.update(type="ARC", asset=min(pool, key=n), visual="Archival still (v2 upgrade)")


CLIPS3D = {"3D01": ["vault_aisle", "bar_macro"], "3D02": ["globe_steady", "globe_float"], "3D03": ["window"], "3D04": ["chain"],
           "3D05": ["kitchen_1971", "kitchen_1974"], "3D06": ["livingroom"]}


def clip_for(row, k):
    v = row["visual"] + " " + row["excerpt"]
    a = row["asset"]
    if a == "3D01": name = "bar_macro" if re.search(r"macro|Gloved|stamped|raking|Gold bar", v) else "vault_aisle"
    elif a == "3D02": name = "globe_float" if re.search(r"stutter|jitter|float|Riyadh|snap|thicken", v) else "globe_steady"
    elif a == "3D05": name = "kitchen_1974" if re.search(r"1974|jumps|ticks|thin|empt|fridge|forward", v) else "kitchen_1971"
    else: name = CLIPS3D[a][0]
    return OUT / "3d" / f"{name}.mp4"


# Nixon address sync slots: the Connally line, 582.85 s into the reference copy timed in the archived 17-min cut
# (nixon_speech_clips.csv NX..). A clean WHCA/Nixon Library copy may start earlier/later: set A01_OFFSET (seconds)
# so that A01_REF + A01_OFFSET is where "I have directed Secretary Connally..." begins in YOUR file.
A01_REF = 582.85
A01_OFFSET = float(os.environ.get("A01_OFFSET", "0"))
GFX_SUB = {"A13": "MAP02", "A15": "MAP05", "A01": "QA01", "A12": "QA12"}   # approved free backups (08/15): these slates become graphics
NAME = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--name=")), "nixon_master_final")
assert NAME not in ("nixon_master", "nixon_master_release", "nixon_master_share"), "never overwrite the preserved review masters"


import csv as _csv
POLICY = {r["file"]: r for r in _csv.DictReader(open(HERE / "data" / "still_policy.csv"))} if (HERE / "data" / "still_policy.csv").exists() else {}


def policy(f):
    return POLICY.get(f"{f.parent.name}/{f.name}", {"class": "full", "label": ""})


def insert_card(src, label, out):
    """Low-res archival still: shown at native size (never upscaled) as a framed card on navy, with its date label."""
    im = Image.open(src).convert("RGB"); s = min(1.0, 900 / im.height, 1500 / im.width)
    if s < 1: im = im.resize((round(im.width * s), round(im.height * s)))
    c = Image.new("RGB", (1920, 1080), (10, 26, 51)); x, y = (1920 - im.width) // 2, (1000 - im.height) // 2
    ImageDraw.Draw(c).rectangle((x - 8, y - 8, x + im.width + 7, y + im.height + 7), fill=(235, 230, 220)); c.paste(im, (x, y))
    if label: ImageDraw.Draw(c).text((x, y + im.height + 22), label, font=G.F("inter", 30), fill=G.GOLD)
    c.save(out); return out


def footage_for(asset, k):
    d = FOOT / asset
    files = sorted(f for f in d.iterdir() if f.suffix.lower() in (".mp4", ".mov", ".jpg", ".jpeg", ".png", ".tif")) if d.exists() else []
    files = [f for f in files if policy(f)["class"] != "reject" and "27580115" not in f.name]
    good = [f for f in files if policy(f)["class"] in ("full", "crop")]
    files = good or files
    return files[k % len(files)] if files else None


def overlay_png(row, first_in_chapter):
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im); used = False
    if first_in_chapter and row["chapter"] in CHAPTER_NAMES and row["start"] > 1:
        n = int(row["chapter"][2:])
        d.rectangle((80, 820, 1100, 980), fill=(10, 26, 51, 215))
        d.text((110, 840), f"CHAPTER {n}", font=G.F("inter", 30), fill=G.GOLD)
        d.text((110, 880), CHAPTER_NAMES[row["chapter"]].upper(), font=G.F("oswald", 60), fill=G.WHITE); used = True
    if row["asset"] == "3D06" or "Reconstruction" in row["visual"]:
        d.text((60, 1020), "RECONSTRUCTION", font=G.F("inter", 26), fill=(230, 225, 215, 200)); used = True
    return im if used else None


def render(job):
    i, row, first_in_chapter, k = job
    out = SHOTS / f"{row['shot']}.mp4"
    # re-render a cached shot when its source changes (e.g. footage dropped into footage/<asset>/)
    fsrc = footage_for(row["asset"], k) if row["type"] == "ARC" else None
    key = str(fsrc) if fsrc else ("gfx:" + GFX_SUB[row["asset"]] if row["type"] == "ARC" and row["asset"] in GFX_SUB else "default")
    if row["type"] in ("MG", "MAP"):   # charts redraw when the data file changes (after fetch_assets.py fred)
        import hashlib
        key = "data:" + hashlib.sha1((HERE / "data" / "series.json").read_bytes()).hexdigest()[:10]
    key = STYLE + ":" + key
    keyf = out.with_suffix(".src")
    if out.exists() and out.stat().st_size > 0 and (keyf.read_text() if keyf.exists() else "default") == key:
        return str(out)
    dur = row["end"] - row["start"]
    tmp = out.with_suffix(".tmp.mp4")
    src = None
    if row["type"] == "3D":
        src = clip_for(row, k)
    if row["type"] == "ARC" or (row["asset"].startswith("A") and row["asset"][1:].isdigit()):
        src = footage_for(row["asset"], k)
    if src is None and row["type"] == "ARC" and row["asset"] in GFX_SUB:
        G.render_shot(tmp, GFX_SUB[row["asset"]], row["chapter"], row["visual"], row["excerpt"], dur, k)
    elif src is not None and Path(src).suffix.lower() in (".jpg", ".jpeg", ".png", ".tif"):
        pol = policy(Path(src))
        if pol["class"] == "insert":
            src = insert_card(src, pol["label"], out.with_suffix(".card.png"))
        n = max(1, round(dur * 25))   # still photo: slow push-in, letterboxed onto navy
        if pol["class"] == "insert":
            base = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0A1A33"
        else:   # full/crop: fill the frame (no letterbox), then a Ken Burns move that varies shot to shot
            base = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
        mv = [("1.04+0.08*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
              ("1.12", "(iw-iw/zoom)*on/{n}", "ih/2-(ih/zoom/2)"),
              ("1.12-0.08*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
              ("1.12", "(iw-iw/zoom)*(1-on/{n})", "(ih-ih/zoom)*0.4")][k % 4]
        z, x, y = (s.format(n=n) for s in mv)
        vf = f"{base},scale=3840:2160,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1920x1080:fps=25,format=yuv420p"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(src), "-t", f"{dur:.3f}", "-vf", vf, "-an", *ENC, str(tmp)], check=True)
        if pol["class"] != "insert" and pol.get("label"):
            lab = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.rectangle((48, 1000, 60 + 15 * len(pol["label"]), 1048), fill=(10, 26, 51, 170))
            ld.text((60, 1008), pol["label"], font=G.F("inter", 28), fill=G.WHITE)
            lp = out.with_suffix(".lab.png"); lab.save(lp); t2 = out.with_suffix(".t2.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-i", str(lp), "-filter_complex", "[0][1]overlay", *ENC, str(t2)], check=True)
            t2.replace(tmp); lp.unlink()
    elif src is not None and row["asset"] == "A01" and src.suffix.lower() in (".mp4", ".mov") and slot_for(row):
        sl = slot_for(row)   # sync slot: cut the speech at the exact line, picture only (sound is laid by sync_track)
        off = max(0.0, A01_REF + A01_OFFSET + (row["start"] - sl["start"]))
        vf = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=25,format=yuv420p"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{off:.3f}", "-i", str(src), "-t", f"{dur:.3f}", "-vf", vf, "-an", *ENC, str(tmp)], check=True)
    elif src is not None and Path(src).exists():
        length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                      capture_output=True, text=True).stdout or 8)
        off = (k * 2.3) % max(0.1, length - min(dur, length) - 0.05) if length > dur else 0
        speed = min(1.0, length / dur) if length < dur else 1.0
        z = 1.0 + 0.05 * (k % 3)
        vf = f"setpts={1 / speed:.4f}*PTS,scale={int(1920 * z)}:{int(1080 * z)},crop=1920:1080,fps=25,format=yuv420p"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{off:.2f}", "-i", str(src), "-t", f"{dur:.3f}", "-vf", vf, "-an", *ENC, str(tmp)], check=True)
    else:
        G.render_shot(tmp, row["asset"], row["chapter"], row["visual"], row["excerpt"], dur, k)
    if row["type"] in ("MG", "MAP", "TXT") or (row["type"] == "ARC" and src is None):
        t3 = out.with_suffix(".t3.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-vf",
                        f"scale=w='trunc(1920*(1+0.045*t/{dur:.2f})/2)*2':h='trunc(1080*(1+0.045*t/{dur:.2f})/2)*2':eval=frame,crop=1920:1080,setsar=1", *ENC, str(t3)], check=True)
        t3.replace(tmp)
    ov = overlay_png(row, first_in_chapter)
    if ov is not None:
        png = out.with_suffix(".png"); ov.save(png)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-i", str(png), "-filter_complex",
                        "[0][1]overlay=enable='between(t,0,3.5)'", *ENC, str(out)], check=True)
        tmp.unlink(); png.unlink()
    else:
        tmp.rename(out)
    keyf.write_text(key)
    return str(out)


# ------------------------------------------------------------------ music
def music_bed(total, path, rows=None):
    sr = 48000; t = np.arange(int(total * sr)) / sr
    out = np.zeros_like(t)
    chords = {"CH1": [55, 82.4, 130.8], "CH2": [65.4, 98, 164.8], "CH3": [55, 82.4, 130.8], "CH4": [49, 73.4, 116.5],
              "CH5": [58.3, 87.3, 138.6], "CH6": [55, 82.4, 123.5], "CH7": [61.7, 92.5, 146.8], "CH8": [55, 82.4, 130.8], "CH9": [65.4, 98, 155.6], "END": [65.4, 98, 164.8]}
    marks = sorted(TIM["chapters"].items(), key=lambda kv: kv[1]) + [("_", total)]
    for (ch, st), (_, en) in zip(marks, marks[1:]):
        a, b = int(st * sr), int(en * sr); seg = t[a:b] - st
        sig = sum(np.sin(2 * math.pi * f * seg + 0.3 * np.sin(2 * math.pi * 0.07 * seg)) / (i + 1) for i, f in enumerate(chords.get(ch, chords["CH1"])))
        sig *= 0.6 + 0.4 * np.sin(2 * math.pi * 0.05 * seg) ** 2
        if ch in ("CH3", "CH4", "CH6"):
            sig += 0.5 * np.sin(2 * math.pi * 41.2 * seg) * (np.sin(2 * math.pi * 1.0 * seg) > 0.6)
        fade = np.minimum(1, np.minimum(seg / 2.0, (en - st - seg) / 2.0))
        out[a:b] += sig * fade
    for a in TIM["archival"]:                       # music out under the archival soundbite
        i0, i1 = int(a["start"] * sr), int(a["end"] * sr); out[i0:i1] *= 0.0
    out = out / np.abs(out).max() * 0.25
    out = out + sound_design(total, sr, rows)
    sf.write(path, np.stack([out, out], 1).astype(np.float32), sr)


def sound_design(total, sr, rows=None):
    """Procedural (royalty-free) documentary atmosphere: room tone, a low tension drone under the secret Camp David
    weekend (CH4 opening), soft shutter clicks on archival still cuts, whoosh + riser into each chapter."""
    rng = np.random.default_rng(1971)
    n = int(total * sr); out = np.zeros(n)
    w = rng.standard_normal(n); b = np.cumsum(w); b -= np.convolve(b, np.ones(4800) / 4800, "same")   # brown-ish
    out += 0.0025 * b / (np.abs(b).max() + 1e-9)                                                       # room tone ~ -52 dBFS
    t = np.arange(n) / sr
    ch4 = TIM["chapters"].get("CH4", 0); ch5 = TIM["chapters"].get("CH5", ch4 + 120)
    a, z = int(max(0, ch4 - 2) * sr), int(min(ch5, ch4 + 150) * sr)
    seg = t[a:z] - t[a]; env = np.minimum(1, np.minimum(seg / 6, (seg[-1] - seg) / 6))
    drone = (np.sin(2 * math.pi * 36.7 * seg) + 0.6 * np.sin(2 * math.pi * 55.1 * seg + 0.4 * np.sin(2 * math.pi * 0.11 * seg))
             + 0.25 * np.sin(2 * math.pi * 110.0 * seg) * (0.5 + 0.5 * np.sin(2 * math.pi * 0.05 * seg)))
    out[a:z] += 0.05 * drone * env
    def place(sig, at, gain):
        i = int(at * sr); j = min(n, i + len(sig))
        if 0 <= i < n: out[i:j] += gain * sig[:j - i]
    k = int(0.09 * sr); click = rng.standard_normal(k) * np.exp(-np.arange(k) / (0.006 * sr))
    click[int(0.035 * sr):] += rng.standard_normal(k - int(0.035 * sr)) * 0.6 * np.exp(-np.arange(k - int(0.035 * sr)) / (0.01 * sr))
    click = np.diff(click, prepend=0)                     # high-passed shutter/projector tick
    for r in (rows or []):
        if r["type"] == "ARC" and r["start"] > 0.5:
            place(click, r["start"], 0.035)
    m = int(1.6 * sr); s = np.arange(m) / sr
    noise = rng.standard_normal(m); sweep = np.convolve(noise, np.ones(24) / 24, "same")
    whoosh = sweep * np.sin(np.pi * s / s[-1]) ** 2
    riser = np.sin(2 * math.pi * (180 * s + 140 * s ** 2)) * (s / s[-1]) ** 2 * 0.3
    for ch, st in TIM["chapters"].items():
        if st > 2:
            place(whoosh + riser, st - 1.2, 0.06)
    return out


def slot_for(row):
    for a in TIM["archival"]:
        if row["start"] < a["end"] and row["end"] > a["start"]:
            return a
    return None


def sync_track():
    """The President's own voice under each archival slot, from footage/A01 (None until that footage exists)."""
    src = footage_for("A01", 0)
    if src is None or src.suffix.lower() not in (".mp4", ".mov"):
        return None
    sr = 48000; full = np.zeros(int(TIM["duration"] * sr) + sr, np.float32)
    for a in TIM["archival"]:
        n = int((a["end"] - a["start"]) * sr)
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{A01_REF + A01_OFFSET:.3f}", "-i", str(src), "-t", f"{a['end'] - a['start']:.3f}",
                              "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        seg = np.frombuffer(raw, np.float32)[:n].copy()
        fade = min(len(seg), int(0.05 * sr)); seg[:fade] *= np.linspace(0, 1, fade); seg[len(seg) - fade:] *= np.linspace(1, 0, fade)
        i = int(a["start"] * sr); full[i:i + len(seg)] += seg
    path = OUT / "sync_nixon.wav"; import soundfile as sf; sf.write(str(path), full, sr); return path


def master(rows):
    lst = OUT / "concat.txt"
    lst.write_text("".join(f"file '{SHOTS / (r['shot'] + '.mp4')}'\n" for r in rows))
    video = OUT / "video_only.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", GRADE, *ENC, str(video)], check=True)
    bed = OUT / "music_bed.wav"; music_bed(TIM["duration"], bed, rows)
    mp4 = MASTER / f"{NAME}.mp4"
    sync = sync_track()
    pre = "[1:a][3:a]amix=inputs=2:duration=first:normalize=0," if sync else "[1:a]"
    fc = (pre + "aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0,asplit=2[vo][sc];"
          "[2:a]volume=0.55[bed];[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[ducked];"
          "[vo][ducked]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79:level=false:attack=2:release=50,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(OUT / "vo" / "narration.wav"), "-i", str(bed),
                    *(["-i", str(sync)] if sync else []), "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", str(mp4)], check=True)
    (MASTER / f"{NAME}.srt").write_text((OUT / "vo" / "captions.srt").read_text())
    return mp4


def main():
    rows = plan()
    if "--plan" in sys.argv:
        print(len(rows), "shots"); return
    test = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--test=")), None)   # --test=START,DUR : short QC clip only
    if test:
        t0, d = map(float, test.split(","))
        sel = [r for r in rows if r["end"] > t0 and r["start"] < t0 + d]
    seen, jobs, counter = set(), [], {}
    if test:
        for i, r in enumerate(rows):
            first = r["chapter"] not in seen; seen.add(r["chapter"])
            counter[r["asset"]] = counter.get(r["asset"], -1) + 1
            if r in sel:
                jobs.append((i, r, first, counter[r["asset"]]))
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(render, jobs))
        lst = OUT / "test_concat.txt"; lst.write_text("".join(f"file '{SHOTS / (r['shot'] + '.mp4')}'\n" for r in sel))
        vid = OUT / "test_video.mp4"; off = t0 - sel[0]["start"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-ss", f"{off:.3f}", "-t", f"{d:.3f}", "-vf", GRADE, *ENC, str(vid)], check=True)
        bed = OUT / "music_bed.wav"; music_bed(TIM["duration"], bed, rows)
        mp4 = MASTER / f"test_upgrade_{int(d)}s.mp4"
        fc = ("[1:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][sc];[2:a]volume=0.55[bed];"
              "[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[ducked];"
              "[vo][ducked]amix=inputs=2:duration=first:normalize=0,aresample=192000,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.80:level=false,aresample=48000[a]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", str(OUT / "vo" / "narration.wav"),
                        "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", str(bed), "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(mp4)], check=True)
        print("test:", mp4); return
    for i, r in enumerate(rows):
        first = r["chapter"] not in seen; seen.add(r["chapter"])
        counter[r["asset"]] = counter.get(r["asset"], -1) + 1
        jobs.append((i, r, first, counter[r["asset"]]))
    with ProcessPoolExecutor(int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3) as ex:
        for n, p in enumerate(ex.map(render, jobs)):
            if n % 20 == 0:
                print(f"{n}/{len(jobs)} {Path(p).name}", flush=True)
    print("master:", master(rows))


if __name__ == "__main__":
    main()
