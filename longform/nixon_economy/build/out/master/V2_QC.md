# V2 review master: verification (2026-12-13)

**Still a REVIEW CUT, not publish-ready:** 51 archival placeholders remain, the voice is the Kokoro scratch voice, and FRED data is not yet refreshed.

| Check | Result |
|---|---|
| File | `longform/nixon_economy/build/out/master/nixon_master_v2_review.mp4` (2,104,555,789 B), captions `nixon_master_v2_review.srt` |
| SHA-256 | see `SHA256SUMS_v2.txt` |
| Runtime | 1437.6 s = 23:57.6 (same as v1; narration unchanged) |
| Loudness | −14.6 LUFS integrated, LRA 1.7 LU |
| True peak | **−1.2 dBTP** (v1: −0.3). Limiter: loudnorm TP −1.5 + alimiter 0.79 |
| Captions | identical to v1 (same narration and timings); last cue ends 23:55.7, inside the runtime. Graphic swaps and the limiter change no timing |
| Graphic swaps | A13 ×9 → MAP02, A15 ×5 → MAP05 (approved free backups); placeholders 65 → 51 |
| Also fixed | arrow glyphs ("UP"/"DOWN"); generic headline-card text |
| Preserved v1 masters | `sha256sum -c SHA256SUMS.txt`: nixon_master.mp4 OK, nixon_master_release.mp4 OK (untouched) |
| Placeholders covered by `build/fetch_list.csv` | 51/51 (11 assets, none missing) |
| `fetch_assets.py` | `todo` lists 16 rows; `files` with no URLs runs as a no-op (no downloads attempted) |
| Footage drop test (scratch copy) | a still in `footage/A10/` → shot E125 re-rendered automatically, 6.20 s = slot length |
| Voice swap test (scratch copy) | 303 external line files → `VO_EXT=… vo.py` rebuilt narration, timings and captions (305 sentences, 0 missing ids); `assemble.py --plan` re-cut to the new length with 0 gaps. No manual retiming |
| Overwrite guard | `assemble.py --name=nixon_master` refuses to run |
| Burned-in subtitles (Nixon address) | All 8 A01 shots (E001, E064–E070) checked on frame: placeholder slates, no subtitles. Clean WHCA source + reject rule added to pack 17 |
