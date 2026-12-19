# Nixon flagship — handoff (v3, 2026-12-19)

## Where it stands
- **Film:** "The Night Nixon Broke the Dollar (1971)", 22:04, 1080p. Rendered and QC-passed. **Not uploaded.**
- **Master:** `build/out/master/nixon_master_final_v3.mp4` (3.91 GB). SHA-256 `2fe62a7f2a9be07537b1823c04b4786ae3641163bdbdbe335be4c3cd5a2ecf1e`.
- **Saved copy:** sent to the client in chat as 15 lossless parts, `nixon_v3_master_00.mp4` … `_14.mp4` (cut with `-c copy`, no re-encode), plus `nixon_master_final_v3.srt`. Checksums: `build/out/master/save_v3/SHA256SUMS_parts.txt`.
- **Rejoin into the original master** (put all 15 parts in one folder, then run there):
  ```
  for f in nixon_v3_master_*.mp4; do echo "file '$f'"; done > list.txt
  ffmpeg -f concat -safe 0 -i list.txt -c copy nixon_master_final_v3.mp4
  ```
  Tested here: rejoined file runs 22:04.0 at −14.0 LUFS.

## Done so far
- **Research and script:** 9-chapter script with a fact-check table. Key figures verified from primary sources: gold stock (ERP 1972 B-92), 1971 trade deficit −$2,268M (ERP 1976 B-89), 1972 inflation 3.3% (FRED CPI), dollar reserve share 71% → 58% (IMF COFER). Gold price is medium-confidence.
- **Archive visuals:** 74 public-domain stills (National Archives, EPA DOCUMERICA, Library of Congress). Each has its rights check logged in `21_asset_acquisition.csv` and `credits.csv`. Ken Burns motion, grain and vignette are applied throughout.
- **Narration:** free Kokoro am_onyx voice, 310 lines, each Whisper-checked. Chatterbox and ElevenLabs were rejected ($0 budget).
- **Nixon address:** quote cards in both slots (0:00 and 6:28). No cleared official recording is available yet.
- **v2 upgrade:** half as many repetitive cards, sound design (drone, shutter clicks, whooshes, room tone), no static holds over about 5.5 s.
- **v3:** competitor comparison (doc 25) and 1970s film palette. A new hook ("quiet Sunday evening", "twelve cents") and a "what it means for you" payoff.
- **Mix:** −14.0 LUFS, true peak −1.0 dBTP. Captions are in sync.
- **Packaging:**
  - Thumbnails A, B and C are in `build/out/thumbs/`. A uses the National Archives portrait (ID 66394332).
  - YouTube metadata (titles, description, sources, credits, AI-voice disclosure, tags, pinned comment) is in doc 26.
  - Chapters are in `chapters.txt`; the end screen is 21:49–22:04.
- **Shorts:** 3 Nixon Shorts are ready and unpublished. Use `nixon_freeze_1971_v2.mp4`, which has the 3.3% fix. Fill in `[LINK]` once the flagship is live.

## Still open (needs the owner)
1. **Upload to YouTube:** needs explicit approval. Use doc 26 and pick one of the three thumbnails.
2. **GitHub release `longform`:** still public. Make it a draft.
3. **Optional upgrades past about 85/100:**
   - a human narrator;
   - the WHCA-4582 speech tape from the Nixon Library, with rights confirmed (see doc 23).

## Rules that still apply
$0 budget. No paid assets. Don't touch the posting queue. Never push video or image files to the public repo.
