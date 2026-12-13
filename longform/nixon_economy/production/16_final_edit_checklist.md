# 16 · Final-edit checklist (review cut → publish-ready)

Review cut: 220 shots, of which **65 are archival placeholder slates** (plan: `15_placeholder_replacement.csv`).
- 14 stay graphics or 3D (A13, A15). Change the slate to the graphic in `graphics.py`/`assemble.py`.
- 23 need real footage from the sources in `13_broll_picks.csv` (A18, A10, A11, A12, A16, A08).
- 28 need real footage AND have no source in 13: A06 portraits (10), A01 Nixon address (7), A02 Camp David (5), A03 Bretton Woods (4), A05 Vietnam/LBJ (2). Take their source from the 08 manifest; the Nixon Library and NARA are public domain.

## 1. Footage replacement
- [ ] Download each item and save it to `build/footage/<asset>/` (mp4, or a jpg turned into an mp4 with a slow push-in).
- [ ] Record each item in `build/footage/credits.csv`: id, title, URL, license, date pulled.
- [ ] Delete the matching `build/out/shots/E###.mp4` files and re-run `python build/assemble.py`. The editor picks up the footage.
## 2. Source checks
- [ ] Open every item's page and confirm "no known restrictions" or public domain. Drop any item with a © or third-party credit line.
- [ ] Match the Nixon address quote word for word against the Nixon Library transcript.
- [ ] Label reconstructions on screen (the 3D06 tag is already on).
## 3. FRED chart refresh
- [ ] Re-pull every series marked `verified:false` in `build/data/series.json` (trade, gold_stock, usdjpy, m1, gold_price, fx_usd_share, purchasing_power_cents) from FRED/BLS, then re-render the MG shots.
## 4. Thumbnail
- [ ] Get a public-domain Nixon portrait (official White House/NARA) and put it in the portrait slot of `thumb_A_35_gone_LAYOUT.png` (`build/thumbnails.py`).
## 5. Captions
- [ ] Re-run `build/vo.py` with the final voice; it regenerates the captions and timings. Then proofread names and numbers in the SRT.
## 6. Audio review
- [ ] Final voice: ElevenLabs (paid plan) or Chatterbox after the A/B test.
- [ ] Listen through: mispronunciations (Connally, Bretton, Smithsonian), music ducking under the archival sync sound, no clipping.
- [ ] Target −14 LUFS integrated, true peak ≤ −1 dBTP. The review cut's −0.3 dBFS sample peak must be fixed; add a limiter.
## 7. Export
- [ ] 1920×1080, 25 fps, H.264 High, CRF 18 or 12–16 Mb/s, yuv420p, AAC 320 kb/s 48 kHz, `+faststart`.
- [ ] Chapter timecodes from `build/out/vo/timings.json` go in the description (first chapter at 0:00).
- [ ] Upload only after Kabir's yes; turn on the YouTube altered/synthetic-content setting for the 3D reconstructions and AI voice.

## Still-image audit (2026-12-13)
- `build/data/still_policy.csv` controls use. `assemble.py` enforces it:
  - `reject` files are never picked.
  - `insert` files render at native size as a framed, dated card on navy. No AI upscaling, and no scaling beyond the 6% push-in.
- Full-screen: A18 supermarket, A03 Mount Washington Hotel, A08 grain, A02/01 Camp David (Dec 1971, E186 only).
- Crop only: A02/02 Camp David (portrait), A16 Fed building (portrait).
- Insert only: A02/03, A05 LBJ, A06 Connally and the two Cabinet photos, A10 gas x2, A11 NYSE x2.
- Do not use:
  - A06 Volcker, a 1979 photo.
  - The NARA thumbnail portrait, 508px.
- Still blocked:
  - A01 video: transcript quote cards over Camp David.
  - Vietnam 1968: map plus spending graphic, or the LBJ card only.
  - A12 office: a 3D desk render or a graphic card.
  - Solo Burns or McCracken: name cards over the Cabinet inserts.
  - Thumbnail portrait: get the Commons file by hand.
- [ ] Before the final render, spot-check every insert shot. The label must be legible and the date correct.
- [x] Thumbnail portrait: `footage/thumb/nixon.jpg` = NARA 66394332 (4246x5363, Unrestricted). Test thumbnails built 2026-12-13.
- [ ] The only Short to publish is the freeze Short V2, `build/out/shorts/nixon_freeze_1971_v2.mp4`, with 3.3%. The `site/media/shorts/nixon_freeze_1971.mp4` copy (3.2%) is outdated: do not publish it.
