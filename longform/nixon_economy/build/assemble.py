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
import zlib
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "production" / "tools"))
import graphics as G  # noqa: E402
from visual_map import K, FALLBACK  # noqa: E402

OUT = HERE / "out"; SHOTS = OUT / "shots"; MASTER = OUT / "master"; FOOT = HERE / "footage"
for p in (SHOTS, MASTER, FOOT):
    p.mkdir(parents=True, exist_ok=True)
TIM = json.loads((OUT / "vo" / "timings.json").read_text())
SHOT_LEN = 6.5
MAX_SHOT = 6.0   # v2 pacing: a new picture at least every 6 s (every shot also moves: push-in, pan or animation)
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
        n = max(1, math.ceil((t1 - t0) / MAX_SHOT - 0.05)) if b["text"].strip() else 1   # the President's own words: one unbroken shot
        seg = (t1 - t0) / n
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
    pick_sources(rows)
    preview = any(a.startswith(("--test", "--plan")) for a in sys.argv)   # previews never touch the delivered EDL
    with open(OUT / ("edl_preview.csv" if preview else "edl.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows


# v2 upgrade: repeated text cards and over-used graphics give way to real archival stills from the chapter's pool
STYLE = "v2"
GRADE = "vignette=angle=PI/5:mode=forward,noise=c0s=7:c0f=t+u,eq=contrast=1.04:saturation=0.93:gamma=0.98,format=yuv420p"
POOL = {"CH1": ["A21", "A20", "A06"], "CH2": ["A03", "A23", "A11"], "CH3": ["A05", "A23", "A18", "A06", "A11", "A12"], "CH4": ["A20", "A21", "A06"],
        "CH5": ["A22", "A18", "A12", "A10"], "CH6": ["A11", "A18", "A16", "A12", "A24"], "CH7": ["A06", "A11", "A19", "A24"], "CH8": ["A19", "A18", "A11", "A16"],
        "CH9": ["A21", "A20", "A11", "A18", "A06"]}
# latest photo year each chapter may show: no picture from after the moment the story is in
CH_MAX = {"CH1": 1971, "CH2": 1966, "CH3": 1971, "CH4": 1971, "CH5": 1971, "CH6": 1971, "CH7": 1971, "CH8": 1980, "CH9": 2100}   # where each chapter starts; story_years() moves it on
CAP = {"TXT": 1, "DEF": 1, "MG": 3, "MAP": 1, "3D": 8}
CAP_ASSET = {"MAP01": 2}   # the Bretton Woods chain map builds over two shots
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_ONES = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
_YEAR = re.compile(r"\b(?:nineteen[\s-]+(" + "|".join(_TENS) + r")(?:[\s-]+(" + "|".join(_ONES) + r"))?|(19[4-9]\d))\b", re.I)


def story_years(rows):
    """The latest year each shot may show: the chapter's era (CH_MAX), or later once the narration itself has reached a
    later year in that chapter ("In June nineteen seventy-three ...", "By nineteen seventy-five ..."). A photo never
    post-dates the moment the story is in."""
    out, cur = {}, {}
    for r in rows:
        ch = r["chapter"]; y = cur.get(ch, CH_MAX.get(ch, 2100))
        for m in _YEAR.finditer(r["excerpt"] or ""):
            y = max(y, int(m.group(3)) if m.group(3) else 1900 + _TENS[m.group(1).lower()] + _ONES.get((m.group(2) or "").lower(), 0))
        cur[ch] = y; out[r["shot"]] = y
    return out


def upgrade_pass(rows):
    seen = {}; ylim = story_years(rows)
    for r in rows:
        if r["type"] == "TXT" and r["asset"] == "A01":
            r["asset"] = "QBLK"
    blk = next((r["start"] for r in rows if r["asset"] == "QBLK" and r["chapter"] == "CH4"), None)
    for r in rows:
        if blk and r["asset"] == "A01" and r["chapter"] == "CH4" and r["start"] < blk and slot_for(r) is None:
            r.update(asset="A20", visual="Camp David weekend, Aug 13-15, 1971 (v2)")
    for r in rows:
        if r["chapter"] == "CH9" and r["start"] > TIM["duration"] - 20:
            continue
        kind = "DEF" if r["asset"] == "DEF" else r["type"]
        if kind not in CAP or r["asset"] in ("QA01", "A01", "QBLK"):
            continue
        key = (r["asset"], r["visual"]) if kind in ("TXT", "DEF") else r["asset"]
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > CAP_ASSET.get(r["asset"], CAP[kind]):
            pool = [f for f in POOL.get(r["chapter"], []) if (FOOT / f).exists() and any(policy(x)["class"] in ("full", "crop") for x in (FOOT / f).iterdir())]
            era = [x for x in stills() if x.parent.name in pool and policy(x)["class"] != "insert" and year(x) <= ylim[r["shot"]]]
            if len(era) < 4:    # too few period photos (1944-66): the gold-vault 3D scene instead of repeating them
                r.update(type="3D", asset="3D01", visual="Gold vault / bars (3D01), v2 upgrade")
            else:   # spread reuse: the folder whose stills have been seen least, per still
                n = lambda f: sum(x["asset"] == f for x in rows if x["type"] == "ARC") / max(1, sum(policy(y)["class"] in ("full", "crop") for y in (FOOT / f).iterdir()))
                r.update(type="ARC", asset=min(pool, key=n), visual="Archival still (v2 upgrade)")


TAGS = {r["file"]: r for r in csv.DictReader(open(HERE / "data" / "still_tags.csv"))} if (HERE / "data" / "still_tags.csv").exists() else {}


def year(f):
    return int(TAGS.get(f"{f.parent.name}/{f.name}", {}).get("year") or 0)


def stills():
    """Every usable archival still: curated, rights-checked, not a contact sheet, not rejected."""
    out = []
    for d in sorted(FOOT.iterdir()):
        if not d.is_dir() or not re.fullmatch(r"A\d\d", d.name) or d.name == "A01":
            continue
        for f in sorted(d.iterdir()):
            key = f"{d.name}/{f.name}"
            if f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".tif") or re.search(r"_d?cs\.", f.name):
                continue
            if f.name.startswith("whpo_") and key not in POLICY:   # contact-sheet frames: only the curated ones
                continue
            if policy(f)["class"] in ("full", "crop", "insert"):
                out.append(f)
    return out


_WORDS = {}


def _word(w):
    if w not in _WORDS:
        _WORDS[w] = re.compile(r"\b" + re.escape(w) + r"(?:s|es)?\b")
    return _WORDS[w]


def pick_sources(rows):
    """v2: choose each archival still by what the narration says (data/still_tags.csv), the chapter's era (never a photo
    from after the moment the story is in) and how recently it was shown. Written to the EDL 'source' column."""
    files = stills(); last = {}; uses = {}; chap = {}; prev = ""; ylim = story_years(rows)
    for r in rows:
        r.setdefault("source", "")
    for r in rows:
        if r["type"] != "ARC" or not re.fullmatch(r"A\d\d", r["asset"]) or r["asset"] == "A01":
            continue
        own = FOOT / r["asset"]
        if r["asset"] in GFX_SUB and not any(f.parent == own for f in files):
            continue   # approved graphic backup (maps, cards) stays
        ex = (r["excerpt"] + " " + r["visual"]).lower(); ch = r["chapter"]; best = None
        for f in files:
            key = f"{f.parent.name}/{f.name}"; tg = TAGS.get(key, {})
            hits = sum(1 for w in (tg.get("tags") or "").split("|") if w and _word(w).search(ex))   # whole words: "mark" is not "market"
            infolder, inpool = f.parent == own, f.parent.name in POOL.get(ch, [])
            if not (infolder or inpool or hits >= 2) or (year(f) and year(f) > ylim[r["shot"]] + (hits >= 2)):   # a year's grace only when the photo shows what the line describes (the winter 1973-74 gas lines)
                continue
            if f.parent.name in ("A20", "A21", "A22") and hits < 2 and ylim[r["shot"]] > 1972 and ch != "CH9":
                continue   # the Aug 15-16, 1971 rolls only where the line is about those days, the story is still in 1971-72, or the verdict
            sc = 2 * infolder + 1 * inpool + 4 * min(3, hits) - 2.5 * (policy(f)["class"] == "insert") - 1.5 * uses.get(key, 0)
            sc -= 2 * (hits == 0 and not infolder)                          # a photo that matches the line beats a fresh one that does not
            sc -= 12 * (r["start"] - last.get(key, -999) < 75)             # never the same photo twice within 75 s
            sc -= 0.6 * chap.get((ch, f.parent.name), 0)                    # spread a chapter across its sources
            if prev and key.startswith("A2") and prev.rsplit("_f", 1)[0] == key.rsplit("_f", 1)[0]:
                sc -= 2   # not two frames of one roll back to back
            sc += (zlib.crc32(f"{r['shot']}{key}".encode()) % 100) / 1000   # stable tie-break
            if best is None or sc > best[0]:
                best = (sc, key)
        if best:
            k_ = best[1]; r["source"] = k_; uses[k_] = uses.get(k_, 0) + 1; last[k_] = r["start"]; prev = k_
            chap[(ch, k_.split("/")[0])] = chap.get((ch, k_.split("/")[0]), 0) + 1


def border_box(g):
    """Pixels to trim from each side (l, t, r, b): bands of plain paper margin (>= 232) or film rebate (<= 40) that are
    even across the picture (low spread), plus the short grey ramps between them. Dark or bright picture content has
    texture or fades in, so it is not mistaken for a border."""
    h, w = g.shape; mid_r, mid_c = g[int(h * .2):int(h * .8)], g[:, int(w * .2):int(w * .8)]   # profiles across the picture, not the margins
    def edge(prof, sd):
        lim, ramp, i, end = int(len(prof) * 0.08), max(12, int(len(prof) * 0.006)), 0, 0
        while i < lim:
            if (prof[i] >= 232 or prof[i] <= 40) and sd[i] < 12:
                i += 1; end = i
            elif end and i - end < ramp:
                i += 1
            else:
                break
        if not end: return 0
        j = min(len(prof), end + 2 * ramp)   # a real border ends in a clear step into the picture; dark or bright picture content fades
        if np.abs(prof[end:j] - prof[end - 1]).max() < 25 and sd[end:j].max() < sd[end - 1] + 15: return 0
        return end + 3 + int(len(prof) * 0.004)
    rm, rs, cm, cs = mid_c.mean(1), mid_c.std(1), mid_r.mean(0), mid_r.std(0)
    return edge(cm, cs), edge(rm, rs), edge(cm[::-1], cs[::-1]), edge(rm[::-1], rs[::-1])


def prep_still(src, out_png, focus=0.5, fill=False):
    """Trim film rebate / scanner borders; landscape (and any still classed "crop") fills the frame, cropped around focus_y;
    other portrait and square photos are shown whole on a blurred, darkened copy of themselves. Ordinary resampling only:
    no AI upscaling."""
    im = Image.open(src).convert("RGB"); g = np.asarray(im.convert("L"), dtype=np.float32)
    l, t, r, b = border_box(g)
    im = im.crop((l, t, im.width - r, im.height - b))
    if im.width / im.height < 1.3 and not fill:
        s = max(1920 / im.width, 1080 / im.height); bg = im.resize((round(im.width * s), round(im.height * s)))
        bg = bg.crop(((bg.width - 1920) // 2, (bg.height - 1080) // 2, (bg.width - 1920) // 2 + 1920, (bg.height - 1080) // 2 + 1080))
        bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(30)), Image.new("RGB", (1920, 1080), (17, 34, 36)), 0.55)
        s = 1000 / im.height; fg = im.resize((round(im.width * s), 1000), Image.LANCZOS); x = (1920 - fg.width) // 2
        ImageDraw.Draw(bg).rectangle((x - 6, 34, x + fg.width + 5, 1045), fill=(235, 230, 220)); bg.paste(fg, (x, 40))
        bg.save(out_png); return out_png, True
    s = max(1920 / im.width, 1080 / im.height); im = im.resize((max(1920, round(im.width * s)), max(1080, round(im.height * s))), Image.LANCZOS)
    y = int((im.height - 1080) * focus); x = (im.width - 1920) // 2
    im.crop((x, y, x + 1920, y + 1080)).save(out_png); return out_png, False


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
    c = Image.new("RGB", (1920, 1080), (17, 34, 36)); x, y = (1920 - im.width) // 2, (1000 - im.height) // 2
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
        d.rectangle((80, 820, 1100, 980), fill=(17, 34, 36, 215))
        d.text((110, 840), f"CHAPTER {n}", font=G.F("inter", 30), fill=G.GOLD)
        d.text((110, 880), CHAPTER_NAMES[row["chapter"]].upper(), font=G.F("oswald", 60), fill=G.WHITE); used = True
    if row["asset"] == "3D06" or "Reconstruction" in row["visual"]:
        d.text((60, 1020), "RECONSTRUCTION", font=G.F("inter", 26), fill=(230, 225, 215, 200)); used = True
    return im if used else None


def render(job):
    i, row, first_in_chapter, k = job
    out = SHOTS / f"{row['shot']}.mp4"
    # re-render a cached shot when its source changes (e.g. footage dropped into footage/<asset>/)
    fsrc = (FOOT / row["source"]) if row.get("source") else (footage_for(row["asset"], k) if row["type"] == "ARC" else None)
    key = str(fsrc) if fsrc else ("gfx:" + GFX_SUB[row["asset"]] if row["type"] == "ARC" and row["asset"] in GFX_SUB else "default")
    if row["type"] in ("MG", "MAP"):   # charts redraw when the data file changes (after fetch_assets.py fred)
        import hashlib
        key = "data:" + hashlib.sha1((HERE / "data" / "series.json").read_bytes()).hexdigest()[:10]
    import hashlib, inspect
    # only the code that draws a shot invalidates it (an audio or picker edit does not); the still's label, class and
    # focus point are part of the shot too, so a change in still_policy.csv or still_tags.csv re-renders it
    code = hashlib.sha1((HERE / "graphics.py").read_bytes() + "".join(inspect.getsource(f) for f in (render, prep_still, border_box, insert_card, footage_for)).encode()).hexdigest()[:8]
    look = ""
    if fsrc and fsrc.suffix.lower() in (".jpg", ".jpeg", ".png", ".tif"):
        look = repr((policy(fsrc), TAGS.get(f"{fsrc.parent.name}/{fsrc.name}", {}).get("focus_y", "")))
    spec = "|".join([row["type"], row["asset"], row["visual"], row["excerpt"], f"{row['end'] - row['start']:.3f}", str(k), str(first_in_chapter), code, look])
    key = STYLE + ":" + key + ":" + hashlib.sha1(spec.encode()).hexdigest()[:12]   # a cached shot is reused only if identical
    keyf = out.with_suffix(".src")
    if out.exists() and out.stat().st_size > 0 and (keyf.read_text() if keyf.exists() else "default") == key:
        return str(out)
    dur = row["end"] - row["start"]
    tmp = out.with_suffix(".tmp.mp4")
    src = None
    if row["type"] == "3D":
        src = clip_for(row, k)
    if row["type"] == "ARC" or (row["asset"].startswith("A") and row["asset"][1:].isdigit()):
        src = (FOOT / row["source"]) if row.get("source") else footage_for(row["asset"], k)
    if src is None and row["type"] == "ARC" and row["asset"] in GFX_SUB:
        G.render_shot(tmp, GFX_SUB[row["asset"]], row["chapter"], row["visual"], row["excerpt"], dur, k)
    elif src is not None and Path(src).suffix.lower() in (".jpg", ".jpeg", ".png", ".tif"):
        pol = policy(Path(src))
        if pol["class"] == "insert":
            src = insert_card(src, pol["label"], out.with_suffix(".card.png"))
        n = max(1, round(dur * 25))   # still photo: slow push-in, letterboxed onto navy
        pillar = False
        if pol["class"] == "insert":
            base = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x112224"
        else:   # full/crop: borders trimmed, framed (portraits whole on a blurred fill), then a Ken Burns move
            fy = float(TAGS.get(f"{Path(src).parent.name}/{Path(src).name}", {}).get("focus_y") or 0.5)
            src, pillar = prep_still(src, out.with_suffix(".still.png"), fy, fill=pol["class"] == "crop")
            base = "scale=1920:1080"
        # v4: an editor's mix of moves instead of one repeating cycle. Picked from a hash of the shot id so neighbours
        # differ without a visible pattern: slow push, pull-out, lateral pans, a detail push on the photo's focus,
        # and on short shots a near-hold with a slight drift (a still that breathes rather than a template zoom).
        fyv = min(0.8, max(0.2, locals().get("fy", 0.45)))
        moves = [("1.04+0.08*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
                 ("1.14-0.10*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
                 ("1.12", "(iw-iw/zoom)*on/{n}", "(ih-ih/zoom)*0.5"),
                 ("1.12", "(iw-iw/zoom)*(1-on/{n})", "(ih-ih/zoom)*0.4"),
                 ("1.22+0.14*on/{n}", "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*{fyv:.2f}"),
                 ("1.03", "(iw-iw/zoom)*(0.45+0.1*on/{n})", "ih/2-(ih/zoom/2)")]
        hsh = zlib.crc32(row["shot"].encode())
        pick = (5 if dur < 3.5 else hsh % 5) if not pillar else (0, 1)[hsh % 2]
        mv = moves[pick]
        z, x, y = (s.format(n=n) for s in mv)
        vf = f"{base},scale=3840:2160,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1920x1080:fps=25,format=yuv420p"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(src), "-t", f"{dur:.3f}", "-vf", vf, "-an", *ENC, str(tmp)], check=True)
        if str(src).endswith(".still.png"):
            Path(src).unlink()
        if pol["class"] != "insert" and pol.get("label"):
            lab = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.rectangle((48, 1000, 60 + 15 * len(pol["label"]), 1048), fill=(17, 34, 36, 170))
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
        if row["asset"] == "A01":   # the address tape also holds network commentary: stay inside the address, after the Connally
            off = min(max(0.0, length - dur - 0.05), A01_REF + A01_OFFSET + 12 + 8.5 * k)   # line, and keep the 4:3 picture's shape
            vf = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=25,format=yuv420p"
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
    fx, trans = sound_design(total, sr, rows)
    out = out + trans / 0.55   # chapter whooshes ride the music bed, so they duck under the voice and never mask a word
    sf.write(path, np.stack([out, out], 1).astype(np.float32), sr)
    sf.write(str(path).replace("music_bed", "sfx_stem"), np.stack([fx, fx], 1).astype(np.float32), sr)   # NOT ducked


def sound_design(total, sr, rows=None):
    """Procedural (royalty-free) documentary atmosphere on its own stem: room tone; a tension drone (low fifth, a beating
    minor second in the mid range, filtered air) under the secret Camp David weekend that cuts dead at the hard cut to
    black before the address; a mechanical shutter tick on each archival photo cut; a swish in the silence before
    each chapter and a low thump on the cut.
    Levels are peak dBFS before the final loudness pass."""
    from scipy.signal import butter, sosfilt
    db = lambda x: 10 ** (x / 20)
    norm = lambda x: x / (np.abs(x).max() + 1e-12)
    bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "bandpass", fs=sr, output="sos"), x)
    rng = np.random.default_rng(1971)
    n = int(total * sr); out = np.zeros(n)
    w = rng.standard_normal(n); room = sosfilt(butter(2, 400, "lowpass", fs=sr, output="sos"), w)
    out += db(-52) * norm(room)                                                    # room tone
    beats = TIM["beats"]
    d1 = next((r["start"] for r in (rows or []) if r["asset"] == "QBLK"), None)   # the hard cut to black before the address
    near = [b["start"] for b in beats if "Camp David" in b["text"] and (d1 is None or b["start"] < d1)]
    d0 = (near[-1] if near else TIM["chapters"].get("CH4", 0)) - 1.0   # the weekend itself (Aug 13), not the cold open's mention
    d1 = d1 if d1 is not None else d0 + 60
    a, z = int(max(0, d0) * sr), int(min(total, d1) * sr)
    if z - a > sr:
        seg = np.arange(z - a) / sr
        env = np.minimum(1, seg / 5.0) * np.minimum(1, (seg[-1] - seg) / 0.25)      # 5 s swell in, 0.25 s cut out
        swell = 0.75 + 0.25 * np.sin(2 * math.pi * 0.06 * seg)
        low = np.sin(2 * math.pi * 55.0 * seg) + 0.6 * np.sin(2 * math.pi * 82.4 * seg) + 0.4 * np.sin(2 * math.pi * 55.4 * seg)
        mid = 0.35 * (np.sin(2 * math.pi * 220.0 * seg) + np.sin(2 * math.pi * 233.1 * seg)) * (0.6 + 0.4 * np.sin(2 * math.pi * 0.2 * seg))
        air = 0.5 * norm(bp(rng.standard_normal(z - a), 300, 900)) * (0.5 + 0.5 * np.sin(2 * math.pi * 0.045 * seg) ** 2)
        out[a:z] += db(-27) * norm(low + mid + air) * env * swell
    def place(sig, at, gain):
        i = int(at * sr); j = min(n, i + len(sig))
        if 0 <= i < n:
            out[i:j] += gain * sig[:j - i]
    k = int(0.08 * sr); tt = np.arange(k) / sr
    tick = bp(rng.standard_normal(k), 1500, 7000) * np.exp(-tt / 0.0025)
    shut = tick.copy(); o = int(0.045 * sr); shut[o:] += 0.6 * tick[:k - o]           # open ... close
    shut = norm(shut)
    for r in (rows or []):
        if r["type"] == "ARC" and r["start"] > 0.5 and (r.get("source") or "").lower().endswith((".jpg", ".png", ".jpeg", ".tif")):
            place(shut, r["start"], db(-28))
    # Chapter transitions. The swish lives only in the silence between the chapter's last word and the next line
    # (about 0.55 s): a longer sweep laid over the last word masked it ("Nixon Shock" was heard as "Nixon Shop").
    # A low sub thump (below 120 Hz, under every consonant band) marks the cut and may ring under the next line.
    vo, vsr = sf.read(str(OUT / "vo" / "narration.wav"), dtype="float32")
    vo = vo.mean(1) if vo.ndim > 1 else vo
    hop = int(0.01 * vsr); fr = len(vo) // hop
    lev = 20 * np.log10(np.sqrt((vo[:fr * hop].reshape(fr, hop) ** 2).mean(1)) + 1e-9)
    quiet = lev < lev.max() - 45
    trans = np.zeros(n)
    for ch, st in TIM["chapters"].items():
        if st <= 2:
            continue
        k0 = k1 = min(fr - 1, int(st * 100))
        while k0 > 0 and quiet[k0]: k0 -= 1
        while k1 < fr - 1 and quiet[k1]: k1 += 1
        g0, g1 = (k0 + 1) / 100 + 0.03, k1 / 100 - 0.03                            # the silent gap, 30 ms clear of speech
        m = int(max(0.2, g1 - g0) * sr); tt = np.arange(m) / sr
        noise = rng.standard_normal(m); lo_ = bp(noise, 250, 900); hi_ = bp(noise, 1200, 4000)
        sweep = (1 - tt / tt[-1]) * lo_ + (tt / tt[-1]) * hi_
        swish = norm(sweep) * np.sin(np.pi * tt / tt[-1]) ** 2
        i = int(g0 * sr); j = min(n, i + m); trans[i:j] += db(-21) * swish[:j - i]
        q = int(0.9 * sr); tq = np.arange(q) / sr
        thump = np.sin(2 * math.pi * (62 * tq - 9 * tq ** 2)) * np.exp(-tq / 0.22) * np.minimum(1, tq / 0.004)
        i = int(st * sr); j = min(n, i + q); trans[i:j] += db(-20) * thump[:j - i]
    # v4: natural sound under the archive (procedural, royalty-free), chosen from what the photo shows, laid as
    # J/L cuts: it starts 0.4 s before the picture and tails 0.3 s past it, so sound leads the eye instead of
    # switching on with the cut.
    def amb(kind, m):
        tt = np.arange(m) / sr
        if kind == "street":
            x = sosfilt(butter(2, 350, "lowpass", fs=sr, output="sos"), rng.standard_normal(m)) + 0.6 * bp(rng.standard_normal(m), 600, 1400) * 0.2
            x = norm(x) * (0.7 + 0.3 * np.sin(2 * math.pi * 0.11 * tt + rng.uniform(0, 6)))
        elif kind == "crowd":
            x = np.zeros(m)
            for _ in range(6):
                v = bp(rng.standard_normal(m), rng.uniform(250, 500), rng.uniform(1800, 3000))
                x += norm(v) * (0.5 + 0.5 * np.sin(2 * math.pi * rng.uniform(2.5, 5.5) * tt + rng.uniform(0, 6))) ** 2
            x = norm(x)
        elif kind == "office":
            x = 0.25 * norm(bp(rng.standard_normal(m), 200, 1500))
            kk = int(0.03 * sr); tk = np.arange(kk) / sr
            clk = bp(rng.standard_normal(kk), 1200, 5000) * np.exp(-tk / 0.004)
            tpos = 0.0
            while tpos < m / sr - 0.05:
                tpos += rng.exponential(0.16) + 0.05
                i = int(tpos * sr)
                if i + kk < m:
                    x[i:i + kk] += 0.8 * norm(clk) * rng.uniform(0.6, 1.0)
            x = norm(x)
        else:   # engines idling (gas lines, traffic queues)
            x = np.sin(2 * math.pi * 33 * tt) + 0.5 * np.sin(2 * math.pi * 66 * tt + 1) + 0.6 * norm(sosfilt(butter(2, 180, "lowpass", fs=sr, output="sos"), rng.standard_normal(m)))
            x = norm(x) * (0.8 + 0.2 * np.sin(2 * math.pi * 1.7 * tt))
        return x
    KEYS = [("engine", ("gas line", "gas station", "gasoline", "fuel", "queue")),
            ("crowd", ("exchange", "trading", "floor", "crowd", "protest", "supermarket", "store", "shopp", "market")),
            ("office", ("office", "typing", "typewriter", "newsroom", "desk", "meeting", "cabinet", "commission")),
            ("street", ("street", "city", "traffic", "cars ", "town", "downtown"))]
    for r in (rows or []):
        if r["type"] != "ARC":
            continue
        txt = (r.get("visual", "") + " " + r.get("excerpt", "") + " " + (r.get("source") or "")).lower()
        kind = next((kk for kk, words in KEYS if any(re.search(r"\b" + re.escape(w), txt) for w in words)), None)
        if not kind or (d1 is not None and d0 - 1 <= r["start"] <= d1):   # keep the Camp David weekend to the drone
            continue
        s0, s1 = max(0.0, float(r["start"]) - 0.4), min(total, float(r["end"]) + 0.3)
        m = int((s1 - s0) * sr)
        if m < sr // 2:
            continue
        tt = np.arange(m) / sr
        env = np.minimum(1, tt / 0.4) * np.minimum(1, (tt[-1] - tt) / 0.3)
        place(amb(kind, m) * env, s0, db(-40))
    return out, trans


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


MIXFC = ("aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][sc];[1:a]volume=0.55[bed];"
         "[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[ducked];[2:a]aformat=sample_rates=48000:channel_layouts=stereo[fx];"
         "[vo][ducked][fx]amix=inputs=3:duration=first:normalize=0[a]")


def mix_audio(inputs, out_wav, t0=None, d=None, sync=None):
    """narration (+ the President's own voice when present) over the ducked music bed and the un-ducked effects stem."""
    cut = ["-ss", f"{t0:.3f}", "-t", f"{d:.3f}"] if t0 is not None else []
    args = [x for f in inputs for x in (*cut, "-i", str(f))] + ([*cut, "-i", str(sync)] if sync else [])
    pre = "[0:a][3:a]amix=inputs=2:duration=first:normalize=0," if sync else "[0:a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", pre + MIXFC, "-map", "[a]", "-c:a", "pcm_f32le", "-ar", "48000", str(out_wav)], check=True)


def loudnorm_mux(mix_wav, video, out_mp4, br="192k"):
    """Two-pass EBU R128 to -14 LUFS integrated, a true-peak-safe limiter at 4x rate, then measured after AAC encoding;
    if the result is more than 0.1 LU off, the second pass is repeated with the target corrected by the error."""
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mix_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1]); target = -14.0
    for _ in range(3):
        ln = (f"loudnorm=I={target:.2f}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(mix_wav), "-filter_complex",
                        f"[1:a]aresample=192000,{ln},alimiter=limit=0.80:level=false,aresample=48000[a]", "-map", "0:v", "-map", "[a]",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", br, "-ar", "48000", "-movflags", "+faststart", "-shortest", str(out_mp4)], check=True)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out_mp4), "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        i_, tp = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
        if abs(i_ + 14.0) <= 0.1:
            break
        target += -14.0 - i_
    print(f"{Path(out_mp4).name}: {i_} LUFS integrated, true peak {tp} dBTP", flush=True)
    return i_, tp


def master(rows):
    lst = OUT / "concat.txt"
    lst.write_text("".join(f"file '{SHOTS / (r['shot'] + '.mp4')}'\n" for r in rows))
    video = OUT / "video_only.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", GRADE, *ENC, str(video)], check=True)
    bed = OUT / "music_bed.wav"; music_bed(TIM["duration"], bed, rows)
    mp4 = MASTER / f"{NAME}.mp4"
    sync = sync_track()
    mix = OUT / "mix.wav"
    mix_audio([OUT / "vo" / "narration.wav", bed, OUT / "sfx_stem.wav"], mix, sync=sync)
    loudnorm_mux(mix, video, mp4)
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
        mp4 = MASTER / f"test_upgrade_v2_{int(d)}s.mp4"; mix = OUT / "test_mix.wav"
        mix_audio([OUT / "vo" / "narration.wav", bed, OUT / "sfx_stem.wav"], mix, t0, d, sync=sync_track())   # the President's voice too, once footage/A01 exists
        loudnorm_mux(mix, vid, mp4, "256k")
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
