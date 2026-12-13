# 06 · 3D scene prompts (prompts only: nothing generated)

Target: **~20% of shots** (45/222 in 05). The house look is **"documentary realism"**:
- Physically based materials, lit by real light: tungsten, overcast daylight, fluorescent.
- 35–50 mm lens, f/2.8–4, slow dolly or slider moves only. No whip pans, no orbit spins.
- Film grain 3–5%, slight halation, a 1970s Kodak-like color grade (warm mids, muted greens).
- Nothing glossy, no lens-flare showreel, no floating particles, no "AI sheen", no stylized cartoon faces.

**Honesty rule:** any reconstructed scene gets a small "Reconstruction" tag, bottom-left, for 2 s on first appearance.

**Tool route:**
- Preferred (free): Blender (`longform/blender/` exists in the repo), with CC0 assets from Poly Haven and ambientCG.
- Optional paid AI video: only on Kabir's GO, after a quoteOnly price check. Never AI-generate real people's faces.

**Human figures:** silhouettes, hands, backs of heads, or out-of-focus only. Never a synthetic Nixon.

---

## 3D-01 · Fort Knox / gold vault (CH2, ~40 s, 7 shots)
- **Blender build:**
  - Reinforced-concrete vault corridor, steel shelving, about 400 standard 400-oz bars with slight imperfections and stamped serials (fictional).
  - Light: cold overhead fluorescent tubes, one flickering faintly.
  - Camera: a slow 0.3 m/s dolly down the aisle, then a rack focus from a bar to a ledger card reading "1949".
- **Shots:**
  1. Wide down the aisle.
  2. A hand in a cotton glove lifts a bar.
  3. Macro of a stamped bar face.
  4. A ledger page.
  5. A pull-back where the shelves visibly thin, repeated as a match-cut at 6:30 in CH3 ("$10bn").
- **AI-video prompt (optional, if approved):**
  > "Slow dolly through a 1950s U.S. government gold vault, concrete walls, steel shelves stacked with standard gold bullion bars, cold fluorescent light, 35mm lens, shallow depth of field, subtle film grain, documentary realism, no people, no text, no logos."
- **Avoid:** a shiny cartoon gold pile, Scrooge-style coins, dramatic god rays.

## 3D-02 · Dollar-flow globe (CH7, ~75 s split into 4 uses)
- **Build:**
  - A matte Earth: a NASA Blue Marble texture (public domain), desaturated 60%, at night with city lights (NASA Black Marble, PD).
  - Thin gold "threads" (emissive curves) link New York to London, Frankfurt, Tokyo, Riyadh and Zurich.
  - The thread width equals the flow size; values are labeled in the MG pass, not in 3D.
- **States:**
  - (a) 1960s: steady threads.
  - (b) Aug 1971: the threads stutter.
  - (c) Mar 1973: the threads become variable-width and jittery (floating).
  - (d) 1974: Riyadh threads thicken, then flow to banks and on to Latin America (petrodollars).
- **AI prompt (optional):**
  > "Realistic night-side Earth from orbit, desaturated, thin golden light lines arcing between New York, London, Frankfurt and Tokyo, slow rotation, cinematic, restrained, no text."

## 3D-03 · The gold window closes (CH4, ~35 s)
- **Build:**
  - A marble-and-brass Treasury teller window, 1960s; a brass grille shutter.
  - A foreign banker's hand (suit cuff, no face) slides a stack of dollar bills through.
  - The shutter descends; a heavy, muffled clunk, timed to the speech line "suspend temporarily".
- **Final frame:** dollars left on the counter, a gold bar out of focus behind the grille.
- **Avoid:** a cartoon "CLOSED" sign; keep it literal and quiet.

## 3D-04 · Bretton Woods breaking (CH7/CH8 timeline, ~45 s)
- **Build:**
  - A tabletop model in a dark archive room: a brass chain whose links are labeled with engraved plates (DM, ¥, £, FF, $). The $ link is bolted to a gold ingot.
  - 1971: the $–gold bolt shears.
  - 1973: the remaining links drift apart on separate threads, each swaying.
- Then a cut to the timeline strip: 1944 → 1971 → 1973 → 1976 → 1979 → 1980, as engraved brass markers on a long dark table. The camera slider moves along it.
- **Lighting:** a single practical desk lamp plus soft fill.

## 3D-05 · 1970s household costs (CH5, ~60 s across the chapter)
- **Build:**
  - A modest kitchen: Formica counter, avocado-green fridge, a wall calendar.
  - On the table: a grocery receipt, a gas-station receipt, a rent check, a bank passbook, a Sunday paper.
  - All prices come from fact rows 30–32 and BLS average-price data. The 1971 / 1973 / 1974 versions are identical sets with the paper props swapped.
- **Moves:**
  - The calendar page flips a year forward.
  - Match-cuts across years on the same framing.
  - The receipt total increases in a cut, not a morph.
  - The fridge door opens on emptier meat shelves (1973).
- **People:** an out-of-focus figure at the sink only.
- **Avoid:** nostalgic over-saturation; this should feel like a document.

## 3D-06 · The 1971 address reconstruction (CH1 + CH9, ~40 s)
- **Build A (living room):**
  - A wood-paneled den with a CRT console TV. A family seen from behind, in silhouette.
  - The TV screen plays the **real** NARA archival speech footage, composited in. The 3D never fakes Nixon.
  - CH9 reprise: the same room, empty and dim. The TV clicks off.
- **Build B (Oval Office approximation, wide only):**
  - The desk, flags and curtains at a distance, an empty chair, a camera rig with tally light in the foreground.
  - Used for the "three days at Camp David → broadcast" transition. No human figure at the desk.
- Tag "Reconstruction".

### Render settings (Blender Cycles)
1920×1080 (4K if time allows), 24 fps, 128–256 samples with denoise, Filmic/AgX "Medium Low Contrast", then a grain pass in the edit. Export ProRes 422 or PNG sequences to `longform/nixon_economy/renders/3d/`.
