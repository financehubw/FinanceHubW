# 18 · Final client handoff: from review cut to final master

> ⚠ **V2 (`build/out/master/nixon_master_v2_review.mp4`) is REVIEW-ONLY.** 51 footage shots are still black placeholder slates, the voice is a free scratch voice, and the chart data is unrefreshed. Do not upload it. It becomes a final master only after every step below.

All Nixon rendering is **paused** until you supply the footage, data, figures and narration decision. Nothing has been published, uploaded or paid for.
All paths below are relative to `longform/nixon_economy/build/`. Details and backup sources: `production/17_client_download_pack.md`.

## 1. Download the 11 footage groups (51 shots)
Before you save anything, check each item's page says *public domain* / *no known restrictions*, and that the picture has **no burned-in subtitles, captions, logos or watermarks**. Stills: JPG/TIFF, largest size (≥ 2000 px). Video: MP4, 1080p if available. Files in a folder are used in name order.

| # | Group | Shots | Save as | Where to get it |
|---|---|---|---|---|
| 1 | A18 street / supermarket 1970s | 13 | `footage/A18/01_supermarket_555652.jpg`, then `02_…jpg` to `05_…jpg` (extra DOCUMERICA frames) | NARA 555652; DOCUMERICA search |
| 2 | A06 official portraits | 10 | `footage/A06/01_connally.jpg`, `02_burns.jpg`, `03_shultz.jpg`, `04_mccracken.jpg`, `05_volcker.jpg` | Treasury / Fed / NARA official portraits |
| 3 | A01 Nixon address, 15 Aug 1971 (full speech) | 7 + 2 sync slots | `footage/A01/01_address_19710815.mp4` | NARA WHCA original or Nixon Library AV. **Not archive.org** (a copy there has burned-in Spanish subtitles) |
| 4 | A02 Camp David / Marine One 1971 | 5 | `footage/A02/01_campdavid.jpg` (+ `02_…` optional) | NARA White House Photo Office |
| 5 | A03 Bretton Woods 1944 | 4 | `footage/A03/01_brettonwoods.jpg` | NARA (avoid IMF-copyright copies) |
| 6 | A16 Federal Reserve building | 3 | `footage/A16/01_fed.jpg` | HABS / Library of Congress |
| 7 | A10 1973 gas shortage | 3 | `footage/A10/01_gas_548170.jpg` | NARA 548170 |
| 8 | A05 LBJ / Vietnam | 2 | `footage/A05/01_lbj.jpg` (+ `02_vietnam.jpg`) | NARA / LBJ Library |
| 9 | A11 NYSE floor | 2 | `footage/A11/01_nyse.jpg` | LOC U.S. News & World Report collection |
| 10 | A08 grain 1972 | 1 | `footage/A08/01_grain.jpg` | NARA / USDA |
| 11 | A12 office / typing pool | 1 | `footage/A12/01_office.jpg` | LOC U.S. News & World Report collection |
| + | Thumbnail A portrait | — | `footage/thumb/nixon.jpg` (≥ 1500 px tall, head and shoulders) | Official White House / NARA portrait |

Shortcut: paste each item's direct download link into the `direct_url` column of `fetch_list.csv`, then run `python fetch_assets.py files`. It saves to these paths and logs every credit in `footage/credits.csv`. `python fetch_assets.py todo` shows what's still missing.

## 2. Line up the Nixon speech (A01_OFFSET)
1. Open `footage/A01/01_address_19710815.mp4` in any player.
2. Find the second where Nixon starts: *"I have directed Secretary Connally to suspend temporarily the convertibility of the dollar into gold"* (NX12 in `nixon_speech_clips.csv`).
3. `A01_OFFSET = that time − 582.85`. Example: the line starts at 9:39.4 (579.4 s), so `export A01_OFFSET=-3.45`.
4. The editor cuts the picture there and lays Nixon's own voice under both sync slots (0:00 and 6:58). Check both slots by ear in the final render.

## 3. Chart data
- `python fetch_assets.py fred` refreshes CPIAUCNS, UNRATE, M1SL and EXJPUS from FRED (trade is manual), plus the 1971-dollar value.
- By hand in `data/series.json` (set `"verified": true` for each), using the sources in pack 17:
  - `gold_stock` (US gold stock 1949–71, $bn);
  - `gold_price` (London price, annual average 1968–75);
  - `fx_usd_share` (IMF COFER, 1999–2024).
- The charts redraw automatically on the next render.

## 4. Thumbnail
`python thumbnails.py` writes `out/thumbs/thumb_A_35_gone.png` once `footage/thumb/nixon.jpg` exists.

## 5. Narration
Decide first: `production/19_narration_decision.md`. Then:
```
python voice_final.py chatterbox        # or: python voice_final.py elevenlabs   (paid; asks you to type YES)
VO_EXT=out/vo/final python vo.py         # rebuilds narration, timings and captions from the new voice
rm -f out/shots/*.mp4 out/shots/*.src    # the timing changed, so every shot re-cuts
```

## 6. Render the final master
```
export A01_OFFSET=<from step 2> && python fetch_assets.py fred && python fetch_assets.py files && python thumbnails.py && python assemble.py --jobs 4 --name=nixon_master_final
```
Output: `out/master/nixon_master_final.mp4` + `nixon_master_final.srt`. The preserved `nixon_master*.mp4` files are never overwritten.

## 7. Final QC before asking for upload approval
- [ ] `python fetch_assets.py todo` prints nothing for footage rows, and no "ARCHIVE · A##" slate is left. Scrub through the whole film.
- [ ] Loudness: `ffmpeg -i out/master/nixon_master_final.mp4 -af ebur128=peak=true -f null -` should show about −14 LUFS and a true peak of −1.0 dBTP or lower.
- [ ] Captions: proofread names and numbers. The last cue must end before the video does.
- [ ] Sync slots: Nixon's voice and lips match at 0:00 and 6:58.
- [ ] Sources: every row in `footage/credits.csv` has a license, and the description lists the sources.
- [ ] Runtime: update the chapter timecodes in the description from `out/vo/timings.json`.
- [ ] Then ask for a separate upload approval. The Shorts' `[LINK]` gets the real URL only after the flagship is live.
