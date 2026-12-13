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
# (regex, type, visual, asset, alt visual, alt type, alt asset)
K = [
 (r"ARCHIVAL", "ARC", "REAL: Nixon at desk, 15 Aug 1971 address (sync sound)", "A01", "Hard cut to black", "TXT", "A01"),
 (r"Camp David", "ARC", "Camp David gate / Marine One lifting off", "A02", "Reconstruction: empty Oval-style desk, camera rig tally light (3D-06B)", "3D", "3D06"),
 (r"Sunday night|nobody could|Ever\.", "3D", "1971 living room, CRT shows the real speech (3D-06A)", "3D06", "Gold bar fades behind a TV glow", "3D", "3D01"),
 (r"thirty-five dollars|ounce", "MG", "$35 ⇄ 1 oz token (MG01)", "MG01", "Gold bar macro, stamped face (3D-01)", "3D", "3D01"),
 (r"Bretton Woods|New Hampshire|forty-four", "ARC", "Mount Washington Hotel, 1944 delegates", "A03", "Bretton Woods chain map builds (MAP01)", "MAP", "MAP01"),
 (r"chain|pegged", "MAP", "Currencies → $ → gold chain (MAP01)", "MAP01", "Brass chain model, $ link bolted to an ingot (3D-04)", "3D", "3D04"),
 (r"coat", "MG", "Coat-check analogy panel (MG02)", "MG02", "Coat-check analogy, next panel (MG02)", "MG", "MG02"),
 (r"convertibility|gold window|private citizens", "TXT", "Definition card: convertibility (DEF)", "DEF", "1933 gold-surrender notice, recreated", "TXT", "TXT01"),
 (r"official gold|seventy percent|held the coats", "3D", "Vault aisle dolly (3D-01)", "3D01", "Gloved hand lifts a bar (3D-01)", "3D", "3D01"),
 (r"worked\. Europe|rebuilt|Trade boomed", "ARC", "1950s European reconstruction / ports", "A18", "Trade-route map pulses (MAP02)", "MAP", "MAP02"),
 (r"Triffin|tickets", "MG", "Dollar claims vs US gold crossing lines (MG03)", "MG03", "Coat rack thinning (MG02)", "MG", "MG02"),
 (r"Gold Pool|sixty-eight", "TXT", "Recreated headline: 'Gold pool ends' (TXT01)", "TXT01", "Vault: an empty shelf bay (3D-01)", "3D", "3D01"),
 (r"January nineteen sixty-nine|took office|blink", "ARC", "Nixon inauguration, 20 Jan 1969", "A02", "Slow push on official portrait", "ARC", "A06"),
 (r"Vietnam|Great Society", "ARC", "Vietnam DoD film | LBJ signing (split)", "A05", "Federal spending bars (MG04 variant)", "MG", "MG04"),
 (r"stagflation", "TXT", "Definition card: stagflation", "DEF", "CPI and unemployment lines together (MG04+MG05)", "MG", "MG05"),
 (r"[Uu]nemployment|jobs disappearing|scarce", "MG", "Unemployment line + recession shading (MG05)", "MG05", "1970 unemployment office queue", "ARC", "A18"),
 (r"Germany and Japan|cars, steel", "MAP", "Export arrows into US ports (MAP02)", "MAP02", "Imported cars on a 1970 dock", "ARC", "A18"),
 (r"trade deficit|eighteen ninety-three", "MG", "Trade balance below zero, 1971 (MG06)", "MG06", "Definition card: trade deficit", "TXT", "DEF"),
 (r"mark|subcommittee|Britain", "TXT", "Recreated headline cards (TXT01)", "TXT01", "Bank of England / Bundesbank exterior still", "ARC", "A13"),
 (r"gold stock|ten billion", "MG", "Gold stock bars $25bn → $10bn (MG07)", "MG07", "Vault shelves thinning, match cut (3D-01)", "3D", "3D01"),
 (r"lost the nineteen-sixty|election was fifteen", "ARC", "Nixon 1968 campaign still", "A06", "Calendar to Nov 1972 (MG)", "MG", "LT"),
 (r"Connally|Burns|Shultz|Volcker|Remember", "ARC", "Official portraits row (A06)", "A06", "Volcker portrait held, name lower third", "ARC", "A06"),
 (r"close the gold window|shuts|window", "3D", "Teller window shutter descends (3D-03)", "3D03", "Dollars left on the counter (3D-03)", "3D", "3D03"),
 (r"surcharge|leverage", "MAP", "Tariff wall rises, 10% (MAP03)", "MAP03", "Imported goods on a 1971 store shelf", "ARC", "A18"),
 (r"freeze|controls|Phase", "MG", "Price tags under frost; Phase I–IV bar (MG08)", "MG08", "Kitchen table: price tags frosted at 1971 (3D-05)", "3D", "3D05"),
 (r"OPA|price-control office", "ARC", "Young Nixon, OPA era still", "A06", "WWII ration book still", "ARC", "A12"),
 (r"tax cuts", "ARC", "1971 car showroom", "A18", "Tax-cut callout card", "TXT", "LT"),
 (r"surveys|reaction", "ARC", "1971 street scenes, public reaction (PD)", "A18", "Survey callout card (TXT)", "TXT", "LT"),
 (r"Dow|stock market|Wall Street|record trading", "MG", "Dow one-day bar / 1971–74 line (MG09)", "MG09", "NYSE floor early 1970s", "ARC", "A11"),
 (r"Japan|yen|Tokyo", "MG", "USD/JPY 360 → 308 (MG10)", "MG10", "Globe: Tokyo thread thins (3D-02b)", "3D", "3D02"),
 (r"Rome|your problem", "TXT", "Connally quote card (TXT02)", "TXT02", "Connally portrait push-in", "ARC", "A06"),
 (r"Smithsonian|significant monetary", "ARC", "Nixon at the Smithsonian, 18 Dec 1971", "A07", "Smithsonian Castle exterior", "ARC", "A07"),
 (r"fourteen months", "TXT", "Countdown card: 14 months", "LT", "Calendar pages flip", "MG", "LT"),
 (r"landslide|forty-nine", "MAP", "1972 electoral map fills (MAP04)", "MAP04", "1972 victory-night still", "ARC", "A06"),
 (r"scoreboard|underneath the calm", "3D", "Vault lights dim one by one (3D-01)", "3D01", "Fed building exterior", "ARC", "A16"),
 (r"household|composite|paycheck is frozen|relief", "3D", "1970s kitchen, 1971 props (3D-05)", "3D05", "Calendar page: 1971 (3D-05)", "3D", "3D05"),
 (r"Mortgage|Gasoline|Savings|savings", "3D", "Receipts and passbook on the table (3D-05)", "3D05", "Price ladder card (TXT)", "TXT", "LT"),
 (r"real costs|Feed grain|produces less", "ARC", "Feedlot / grain trucks, 1972", "A08", "Cost vs capped price lines (MG08)", "MG", "MG08"),
 (r"grain|Soviet|harvest", "ARC", "Grain ships, 1972", "A08", "Grain price line (MG)", "MG", "MG04"),
 (r"Ranchers|Meat|chicks|shelf|Shortages", "ARC", "Empty meat counters, 1973 (DOCUMERICA)", "A09", "Fridge opens on thin shelves (3D-05)", "3D", "3D05"),
 (r"oil|Arab|crude", "MAP", "Oil route cut; $3 → $12 (MAP05)", "MAP05", "OPEC 1973 still / backup map", "ARC", "A15"),
 (r"Lines|rationed|license plate", "ARC", "1973–74 gas lines, odd-even signs", "A10", "Gas-station closed sign", "ARC", "A10"),
 (r"expire|rushing out", "MG", "Phase bar ends; CPI jumps (MG08→MG04)", "MG04", "Receipt total jumps (3D-05)", "3D", "3D05"),
 (r"eleven percent|inflation|[Pp]rices", "MG", "CPI inflation line, callout (MG04)", "MG04", "Receipt total ticks up a year (3D-05)", "3D", "3D05"),
 (r"benefited|paid", "MG", "Gained / Paid two-column card (MG16 style)", "MG16", "Fixed-income retiree, out-of-focus (A18)", "ARC", "A18"),
 (r"interest rates|Bond|borrowing", "MG", "Rates/bond seesaw (MG11)", "MG11", "Definition card: interest rate", "TXT", "DEF"),
 (r"tapes|money supply|money flowing", "MG", "Tape waveform + M1 growth (MG12)", "MG12", "Tape reels turning", "ARC", "A17"),
 (r"planning|commission|Capital|uncertainty", "ARC", "1970s office paperwork", "A12", "Price Commission filing, recreated", "TXT", "TXT01"),
 (r"exporters|farm exports|import costs", "ARC", "Port of New Orleans grain loading", "A08", "Dollar index falls (MG)", "MG", "MG10"),
 (r"gold itself|Gold traded|nothing held|own gold", "MG", "Free-market gold $35 → $180 (MG13)", "MG13", "Gold bar under a raking light, price stamp (3D-01)", "3D", "3D01"),
 (r"central banks|reserves, their savings|promise of gold", "3D", "Night globe, steady gold threads (3D-02a)", "3D02", "Threads stutter (3D-02b)", "3D", "3D02"),
 (r"Europe|divided|exporting its inflation", "ARC", "European finance ministers, 1971", "A13", "Globe: Frankfurt/Paris threads stutter (3D-02b)", "3D", "3D02"),
 (r"devalued again|forty-two", "TXT", "Card: 12 Feb 1973 · $42.22", "TXT01", "Brass chain strains (3D-04)", "3D", "3D04"),
 (r"float|stopped trying|Jamaica|over\.", "3D", "Chain link shears; currencies drift (3D-04)", "3D04", "Threads turn jittery (3D-02c)", "3D", "3D02"),
 (r"petrodollar|deposited|lent onward|Riyadh|oil exporters|Oil was priced", "MAP", "Petrodollar loop (MAP06)", "MAP06", "Riyadh threads thicken (3D-02d)", "3D", "3D02"),
 (r"hedge|swing|new markets", "ARC", "Currency futures pit, 1972", "A14", "Globe: jittery floating threads (3D-02c)", "3D", "3D02"),
 (r"freedoms|own economy|Capital could", "MAP", "Capital-flow map grows (MAP06 variant)", "MAP06", "Modern trading floor (A11 backup)", "ARC", "A11"),
 (r"stayed at the center|alternative|kept using", "MG", "USD share of FX reserves (MG14)", "MG14", "Night globe, threads thick again (3D-02)", "3D", "3D02"),
 (r"second oil shock|fifteen percent", "MG", "CPI to 14.8%, Mar 1980 (MG04)", "MG04", "1979 gas line", "ARC", "A10"),
 (r"twenty percent|recession|discipline", "ARC", "Volcker sworn in, Aug 1979", "A16", "Fed funds rate to 20% (MG)", "MG", "MG04"),
 (r"[Ff]iat", "TXT", "Definition card: fiat money (TXT03)", "TXT03", "Timeline strip: 1944 → 1971 → 1973 (3D-04)", "3D", "3D04"),
 (r"purchasing power|debt", "MG", "$1 purchasing power since 1971 (MG15)", "MG15", "Federal debt line (MG)", "MG", "MG15"),
 (r"Critics|Defenders|evidence|judgment", "MG", "Critics / Defenders lecterns (MG16)", "MG16", "Split-screen text cards", "TXT", "MG16"),
 (r"did not|co-caus|several|part\.", "MG", "'Not only Nixon' cause stack: war, oil, harvests, Fed (MG16)", "MG16", "Montage: oil, grain, Fed", "ARC", "A08"),
 (r"who keeps|central bankers|people", "ARC", "Montage: Fed, ECB, BoJ buildings", "A16", "Trading screens", "ARC", "A11"),
 (r"case \*for\*|case \*against\*|strongest|Most economic historians", "MG", "Policy scorecard row (MG16 / 04 App. A)", "MG16", "Scales tip (MG16)", "MG", "MG16"),
 (r"Money feels|It's a promise|rewritten|next one", "3D", "Living room reprise, TV clicks off (3D-06A)", "3D06", "Final frame of the speech, slow zoom", "ARC", "A01"),
 (r"save the|break it|rescue|mistake", "3D", "1971 living room, slow push on the TV (3D-06A)", "3D06", "Gold bar under the TV glow (3D-01)", "3D", "3D01"),
 (r"argument today|crypto", "ARC", "Modern Fed press conference (PD Fed video)", "A16", "Gold and crypto ticker card", "MG", "MG13"),
]
FALLBACK = {"CH1": ("3D", "1971 living room (3D-06A)", "3D06"), "CH2": ("3D", "Vault (3D-01)", "3D01"),
            "CH3": ("ARC", "Period street B-roll, 1970", "A18"), "CH4": ("ARC", "Nixon 1971 archival", "A01"),
            "CH5": ("3D", "1970s kitchen (3D-05)", "3D05"), "CH6": ("ARC", "NYSE floor", "A11"),
            "CH7": ("3D", "Night globe (3D-02)", "3D02"), "CH8": ("3D", "Timeline strip (3D-04)", "3D04"),
            "CH9": ("3D", "Living room (3D-06A)", "3D06")}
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
