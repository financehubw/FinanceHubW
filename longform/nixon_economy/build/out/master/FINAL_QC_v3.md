# Nixon flagship v3 — final QC (not published)

- Master: `out/master/nixon_master_final_v3.mp4` (3.91 GB, 1920×1080, 22:04.0). Not in Git.
- SHA-256: see `SHA256SUMS_v3.txt` (master 2fe62a7f…2ecf1e).
- Loudness: −14.0 LUFS integrated, true peak −1.0 dBTP.
- Captions: `nixon_master_final_v3.srt` identical to `out/vo/captions.srt`; last cue ends 22:01.81.
- Placeholders: none. E078 "QBLK" is the intended black date card ("August 15, 1971 · 9:00 p.m. Eastern"), checked on frame.
- Static holds > 5.5 s: one, 17:41.8–17:47.4 (definition card "Interest rate", 5.6 s). Accepted.
- Shots: 257 (ARC 163, 3D 43, MG 32, TXT 12, MAP 7).
- Address slots: quote cards at 0:00–0:08 and 6:28–6:36 (A01_OFFSET unset).
- New v3 lines: cold-open "quiet Sunday evening", "twelve cents" line, "what it means for you" section. All 7 passed Whisper QC.
- Palette: 1970s film (teal-black, cream, burnt amber, rust, sage). Thumbnails A/B/C recoloured.
- Chapters: `production/chapters.txt`. End screen 21:49–22:04.
- Review copy: `nixon_v3_review_part1.mp4` (0:00–11:02) + `part2` (11:02–22:04), re-encoded 1080p.
  Join: `printf "file 'nixon_v3_review_part1.mp4'\nfile 'nixon_v3_review_part2.mp4'\n" > l.txt && ffmpeg -f concat -safe 0 -i l.txt -c copy joined.mp4`
