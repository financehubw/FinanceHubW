# Nixon flagship: master handoff (REVIEW CUT, not for publishing)

**Not preserved off-container.** GitHub refused release creation for this session (HTTP 403), and no video may go into git. These files exist ONLY in the cloud container until Kabir downloads them.

| File (in `longform/nixon_economy/build/out/master/`) | Bytes | Runtime | Loudness | SHA-256 |
|---|---|---|---|---|
| nixon_master.mp4 (1920×1080, 25 fps, H.264 + AAC) | 2,101,864,358 | 23:57.6 | −14.5 LUFS integrated, −0.3 dBFS sample peak | f7e9959f865e0a1acf7f2cdd0acf4ec4c5cce2abd138d8010e182828e1e9542d |
| nixon_master_release.mp4 (same picture, 6 Mb/s) | 551,508,079 | 23:57.6 | same audio | a34c3d2dc4ddd9c8a2f2d7b1cc4a9240dcbda32cad513b249b0ac56e1340d6ef |
| nixon_master.srt (captions, also in git) | 35,144 | — | — | — |

Checksums: `SHA256SUMS.txt` (same folder, in git).

## Download (do this before the session goes idle and the container is recycled)
1. Open this session in the Claude app or claude.ai/code.
2. Easiest: ask Claude in this session to "send nixon_master_release.mp4" with SendUserFile, then download it from the file card. Do the same for nixon_master.mp4 if the app accepts 2 GB.
3. Alternative: create a **draft** release yourself on github.com (Releases → Draft a new release, keep it as a draft). Then, in this session, run `gh release upload <tag> longform/nixon_economy/build/out/master/nixon_master_release.mp4`. This only works if your own token allows it; this session's token was refused.
4. Verify after download: `shasum -a 256 nixon_master*.mp4` must match the table above.

Do not delete, overwrite or re-encode these files; make separately named copies only.
