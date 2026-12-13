"""Rebuild the timed script, storyboard and chapter list, then run consistency checks.

    python longform/nixon_economy/production/tools/build.py

1. Retimes every **m:ss** marker in 04_full_script.md from the narration (145 wpm + pauses).
2. Rebuilds 05_storyboard.csv: one row per ~6.5 s, each mapped to an asset in 08 / MG in 07 / 3D in 06.
3. Writes chapters.txt (YouTube chapter list) from the chapter headers.
4. Checks: runtime 20–30 min, no ⚠ left in the script, every [src n] exists in 03,
   every storyboard asset_ref exists in 06/07/08, every chapter has shots, 3D share 15–25%.
"""
import csv, re, sys, collections
from pathlib import Path

D = Path(__file__).resolve().parents[1]
WPM, SHOT = 145, 6.5
EXTRA = 75          # archival breathing room + end screen added in the edit (s), see 10_editing_blueprint.md

def fmt(x, dec=False):
    return f"{int(x // 60)}:{x % 60:04.1f}" if dec else f"{int(x // 60)}:{int(x % 60):02d}"

# ---------------------------------------------------------------- 1. retime
src = (D / "04_full_script.md").read_text()
a, b = src.index("### CH1"), src.index("---\n\n## Appendix A")
T, out, chapters, beats, cur = 0.0, [], [], [], None
for line in src[a:b].split("\n"):
    if line.startswith("### CH"):
        cur = line
        chapters.append([line, T]); out.append(line); continue
    m = re.match(r"\*\*[\d:]+\*\*", line)
    spoken = re.sub(r"\*\*[\d:]+\*\*", "", re.sub(r"\[[^\]]*\]", "", line))
    words = 0 if line.startswith("#") else len(spoken.split())
    if m:
        line = line.replace(m.group(0), f"**{fmt(T)}**", 1)
        beats.append({"t": T, "ch": re.match(r"### (CH\d)", cur).group(1), "text": spoken.strip(), "raw": line})
    elif beats and line.strip() and not line.startswith("#"):
        beats[-1]["text"] += " " + spoken.strip(); beats[-1]["raw"] += " " + line
    out.append(line)
    T += words / WPM * 60 + line.count("...") * 0.4 + (0.25 if words else 0)
    T += 1.3 * line.count("[SILENCE]") + (8 if "ARCHIVAL" in line else 0) + (3 if "TITLE CARD" in line else 0)
END = T
body = "\n".join(out)
for i, (h, st) in enumerate(chapters):
    en = chapters[i + 1][1] if i + 1 < len(chapters) else END
    nh = re.sub(r"— [\d:]+–[\d:]+", f"— {fmt(st)}–{fmt(en)}", h)
    nw = sum(len(x["text"].split()) for x in beats if x["ch"] == h[4:7])
    nh = re.sub(r"\(≈\d+ words\)", f"(≈{nw} words)", nh)
    body = body.replace(h, nh, 1)
(D / "04_full_script.md").write_text(src[:a] + body + src[b:])

# ---------------------------------------------------------------- 2. storyboard
sys.path.insert(0, str(Path(__file__).resolve().parent))
from visual_map import K, FALLBACK  # noqa: E402
rows, sid = [], 0
for i, bt in enumerate(beats):
    t0, t1 = bt["t"], beats[i + 1]["t"] if i + 1 < len(beats) else END
    probe = bt["raw"]
    hit = next((k for k in K if re.search(k[0], probe)), None)
    first = (hit[1], hit[2], hit[3]) if hit else FALLBACK[bt["ch"]]
    alt = (hit[5], hit[4], hit[6]) if hit else FALLBACK[bt["ch"]]
    n = max(1, round((t1 - t0) / SHOT)); seg = (t1 - t0) / n; w = bt["text"].split()
    for j in range(n):
        sid += 1
        ty, vis, ref = first if j % 2 == 0 else alt
        rows.append([f"S{sid:03d}", fmt(t0 + j * seg, 1), fmt(t0 + (j + 1) * seg, 1), bt["ch"],
                     " ".join(w[j * len(w) // n:(j + 1) * len(w) // n]), ty, vis, ref])
with open(D / "05_storyboard.csv", "w", newline="") as f:
    cw = csv.writer(f); cw.writerow(["shot", "tc_in", "tc_out", "chapter", "vo_excerpt", "type", "visual", "asset_ref"]); cw.writerows(rows)

# ---------------------------------------------------------------- 3. chapters
names = {"CH1": "Sunday Night, August 15, 1971", "CH2": "The Promise of $35 Gold", "CH3": "The Crisis Nixon Inherited",
         "CH4": "The Nixon Shock", "CH5": "Life Under the Freeze", "CH6": "Markets on a Rollercoaster",
         "CH7": "The World Lets Go", "CH8": "The Long Shadow", "CH9": "Rescue or Mistake? The Verdict"}
(D / "chapters.txt").write_text("\n".join(f"{fmt(st)} {names[h[4:7]]}" for h, st in chapters) + "\n")

# ---------------------------------------------------------------- 4. checks
fails = []
final = END + EXTRA
if not 20 * 60 <= final <= 30 * 60: fails.append(f"runtime {fmt(final)} outside 20–30 min")
txt = (D / "04_full_script.md").read_text()
if "⚠" in txt[txt.index("### CH1"):txt.index("## Appendix A")]: fails.append("⚠ left in script")
facts = {r["id"]: r for r in csv.DictReader(open(D / "03_fact_check_table.csv"))}
for n in set(re.findall(r"\d+", " ".join(re.findall(r"\[src ([\d, ]+)\]", txt)))):
    if n not in facts: fails.append(f"[src {n}] missing from 03")
    elif facts[n]["status"] not in ("SOURCED",): fails.append(f"[src {n}] status {facts[n]['status']}")
known = {r["asset_id"] for r in csv.DictReader(open(D / "08_asset_manifest.csv"))}
mg = (D / "07_motion_graphics_plan.md").read_text(); td = (D / "06_3d_scene_prompts.md").read_text()
known |= set(re.findall(r"\| (MG\d+|MAP\d+|TXT\d+|DEF|LT|CH) \|", mg))
known |= {f"3D{m}" for m in re.findall(r"## 3D-(\d+)", td)}
for r in rows:
    if r[7] not in known: fails.append(f"{r[0]} asset {r[7]} not defined")
c = collections.Counter(r[5] for r in rows); share = c["3D"] / len(rows)
if not .15 <= share <= .25: fails.append(f"3D share {share:.0%}")
for ch in names:
    if not any(r[3] == ch for r in rows): fails.append(f"{ch} has no shots")
print(f"VO {fmt(END)} · final ≈ {fmt(final)} · {len(rows)} shots · {dict(c)} · 3D {share:.0%}")
print("CHECKS:", "PASS" if not fails else "FAIL\n  " + "\n  ".join(sorted(set(fails))))
sys.exit(1 if fails else 0)
