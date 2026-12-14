# Nixon flagship: final master QC

Master: `build/out/master/nixon_master_final.mp4` (1,894,871,028 bytes, H.264 1920x1080 25 fps, AAC 320k). Not uploaded.

| Check | Result |
|---|---|
| Runtime | 21:38.000 (1298.0 s), matches narration |
| Loudness | -14.0 LUFS integrated, LRA 3.3 LU (two-pass loudnorm + limiter) |
| True peak | -1.4 dBTP (limit <= -1) |
| Captions | `nixon_master_final.srt` identical to `out/vo/captions.srt`; last cue ends 21:35.89 |
| Placeholder slates | 0 of 55 archival shots (37 footage, 18 approved graphics) |
| A01 address slots (E001 E057 E058 E060 E061 E062) | Verbatim quote cards (Public Papers 1971) over blurred Camp David still, NARA 34929664, labelled Dec 1971 |
| A12 office (E129) | Price Commission / Pay Board card |
| Chapters | Re-timed from rendered EDL: CH4 5:52, CH5 9:36, CH7 15:12 (others unchanged) |
| End screen | 21:23-21:38 |
| Review copy | `nixon_master_final_review_part1.mp4` 0:00-10:49, `part2` 10:49-21:38, 228 / 231 MiB, 1080p |
| Freeze Short | `build/out/shorts/nixon_freeze_1971_v2.mp4` shows 3.3%; only publish candidate. All three Nixon Shorts keep `[LINK]` / youtube_id null until the flagship is live |

Join review parts: `ffmpeg -f concat -safe 0 -i <(printf "file '%s'\n" $PWD/nixon_master_final_review_part1.mp4 $PWD/nixon_master_final_review_part2.mp4) -c copy review_full.mp4`

Checksums: `SHA256SUMS_final.txt`.

Remaining approval: YouTube upload (separate explicit go). Housekeeping on your side: switch the `longform` GitHub release to draft (still public at last check).
