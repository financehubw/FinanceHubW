# Final render readiness (2026-12-14)

## Narration: done, passed QC
- **Voice:** Kokoro-82M `am_onyx`, a built-in synthetic voice. Free, local, no cloning. Disclose it on YouTube as an AI voice.
- **Settings:** speed 0.92. Pauses inside a line are capped at 0.45 s. Between lines it uses vo.py's own gaps: 0.18 s, or 0.53 s at a new beat.
- **Lines:** 303/303 per-line files in `build/out/vo/onyx/`, made by `build/voice_onyx.py`.
- **Assembled with** `VO_EXT=out/vo/onyx python vo.py`:
  - `build/out/vo/narration.wav`: 21:38.1, −23.5 LUFS and −0.9 dBFS peak before mastering (the master path normalises to −14 LUFS).
  - `timings.json` and `captions.srt`: rebuilt.
- **Pace:** 154 wpm overall, 169 wpm within lines. The 60-second test was 185 within lines.
- **Long pauses:** only four between-line pauses exceed 0.8 s, and all are scripted: two [SILENCE] beats (1.8 s), the title card (3.5 s) and the August 15 quote-card slot (8.5 s). No pause inside a line exceeds 0.8 s.
- **QC:**
  1. Every line was checked by Whisper small.en and auto-retaken on failure.
  2. Every remaining flag was re-checked with medium.en.
  3. All 48 short lines (under 30 characters) were checked in context with medium.en.
  4. The whole file was checked with small.en: 3,001 words, no repeats. The remaining differences are number formatting only, plus spellings Whisper chooses ("Connelly", "undersecretary", "re-election", "may be", "medal", "Voelker"). Each flagged word was confirmed correct in isolation with medium.en ("leaked", "surcharge", "hedge").
- **Fixes:**

| Line | Problem | Fix |
|---|---|---|
| "would be pegged" | Said as "will" | Respelled for the voice only ("would, be pegged") |
| "the design hid a flaw" | Said as "hit" | Respelled for the voice only ("hid, a flaw") |
| "Investors loved" | Said as "love" | Respelled for the voice only ("loved, the package") |
| "And the dollar?" | Weak "and" | Phoneme input |
| "The strongest case against:" | Heard as "again" | Re-voiced as "...against." |
| "No leaks." | The voice cannot say "leaks" in any spelling or phonemes | **Script changed to "Nothing leaked."** (script 04, package, storyboard) |
| "It isn't." | Garbled in every take | **Script changed to "It is not."** (same places) |

  The respelled and re-voiced lines change only the audio; the captions keep the script text.
- **Previous takes:** the scratch am_michael narration is in `build/out/vo_michael_scratch/` and the replaced takes are in `build/out/vo/onyx_retired/`. No audio is committed.

## Runtime and metadata
- Final runtime ≈ **21:38**, within the 20–30 min brief. The review cut was 23:58 with the slower scratch voice.
- `production/chapters.txt` now uses the new narration timecodes:
  - 0:00 Sunday Night, August 15, 1971
  - 1:03 The Promise of $35 Gold
  - 3:21 The Crisis Nixon Inherited
  - 5:51 The Nixon Shock
  - 9:35 Life Under the Freeze
  - 12:32 Markets on a Rollercoaster
  - 15:11 The World Lets Go
  - 18:01 The Long Shadow
  - 20:10 Rescue or Mistake? The Verdict

  Re-check them against the final render.
- End screen ≈ 21:23–21:38, updated in doc 12.

## Unchanged and in place
- A01_OFFSET is unset. The address slots are quote cards.
- Verified chart data: CPI, unemployment, M1, yen, trade from ERP 1976 B-89, gold stock from ERP 1972 B-92, and the IMF dollar share.
- The gold price stays at medium confidence, and the script says "above one hundred eighty dollars".
- The still-use policy, insert cards, rejected stills and graphic/3D fallbacks are unchanged.
- Thumbnail A uses National Archives portrait 66394332.

## To render (not started; needs the owner's go)
```
cd longform/nixon_economy/build
rm -f out/shots/*.mp4 out/shots/*.src     # timing changed, so every shot re-cuts
python assemble.py --jobs 4 --name=nixon_master_final
```
After rendering:
- Proofread `out/master/nixon_master_final.srt`.
- Confirm the chapter in-points.
- QC loudness (−14 LUFS, −1.5 dBTP).
- Upload needs a separate approval.
