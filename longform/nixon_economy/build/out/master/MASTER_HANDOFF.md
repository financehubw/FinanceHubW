# Nixon flagship: master handoff

> ⚠ **REVIEW CUT, NOT PUBLISH-READY.** 51 shots are still placeholder slates (black cards reading "ARCHIVE · A##"), the narration is a free scratch voice (Kokoro), chart data is approximate, and the audio peak is −0.3 dBFS (target ≤ −1 dBTP). Do not upload this to YouTube.

Title: *The Night Nixon Broke the Dollar (1971)*. Built 2026-12-13 on branch `claude/festive-volta-cln05m`.

## Files
Folder: `longform/nixon_economy/build/out/master/` (in the cloud container at `/home/user/FinanceHubW/longform/nixon_economy/build/out/master/`)

| File | Bytes | Runtime | Video | Audio | Where it is saved |
|---|---|---|---|---|---|
| `nixon_master.mp4` | 2,101,864,358 (2.0 GiB) | 23:57.6 (1437.6 s) | 1920×1080, 25 fps, H.264 | AAC 192 kb/s 48 kHz, **−14.5 LUFS** integrated, −0.3 dBFS peak | **container only** |
| `nixon_master_release.mp4` | 551,508,079 (526 MiB) | 23:57.6 | same, 6 Mb/s | same | **container only** |
| `nixon_master_share.mp4` | 427,150,851 (407 MiB) | 23:57.6 | same, 4 Mb/s | same | container only (exactly equals part0 + part1 joined) |
| `nixon_master_share_part0.mp4` | 198,886,500 | 0:00.0 → 12:03.5 | 4 Mb/s | same | container + **delivered in chat** |
| `nixon_master_share_part1.mp4` | 228,265,782 | 12:03.5 → 23:57.6 | 4 Mb/s | same | container + **delivered in chat** |
| `nixon_master.srt` | 35,144 | captions | — | — | container + git + delivered in chat |
| `MASTER_HANDOFF.md`, `SHA256SUMS.txt` | — | — | — | — | container + git |

## SHA-256
```
f7e9959f865e0a1acf7f2cdd0acf4ec4c5cce2abd138d8010e182828e1e9542d  nixon_master.mp4
a34c3d2dc4ddd9c8a2f2d7b1cc4a9240dcbda32cad513b249b0ac56e1340d6ef  nixon_master_release.mp4
725de7b42a5a90c67994dae9f6b67ee43ad5065bc0aa3811005e7605d93d19c2  nixon_master_share.mp4
8af95f49e996f89618ce1bce340944f8e29c65fe0b946641b1d7f4e3dc6c5022  nixon_master_share_part0.mp4
890ccc9228c2e0d61dd03cc30cca5adc0a1f9345b303fffd4b1a69311e6cd6df  nixon_master_share_part1.mp4
```
All verified OK on 2026-12-13 15:15 UTC (`sha256sum -c SHA256SUMS.txt`).

## A. Save the full `master` folder (do this first; the container is deleted when the session idles)
The full master (2 GB) is too big for the chat (400 MiB limit), and this session can't create GitHub releases. Use **one** of these:
1. **Your own computer, via Claude Code:** on your Mac/PC run `claude --resume` (or open this session in the Claude desktop app), attach a local folder, and ask: *"copy longform/nixon_economy/build/out/master/ to my computer"*.
2. **Hidden GitHub draft release (you create it):** on github.com → financehubw → Releases → *Draft a new release*, tag `nixon-master-review-1`, **Save draft** (don't publish). Then ask this session to run
   `gh release upload nixon-master-review-1 longform/nixon_economy/build/out/master/nixon_master.mp4 longform/nixon_economy/build/out/master/nixon_master_release.mp4`
   (draft assets are capped at 2 GiB each; the 2.0 GiB master fits by 45 MB). Drafts are visible only to repo collaborators.
3. **Your own cloud storage:** give this session a pre-signed upload URL (S3/R2/GCS; those hosts are reachable from here) and ask it to `curl --upload-file` each file.

Then check on your machine: `shasum -a 256 nixon_master*.mp4` must match the list above.

## B. Join the two chat parts (no re-encode)
Download both cards from the chat into one folder, then:
```
printf "file 'nixon_master_share_part0.mp4'\nfile 'nixon_master_share_part1.mp4'\n" > parts.txt
ffmpeg -f concat -safe 0 -i parts.txt -c copy nixon_master_share.mp4
```
Tested here: the result is 1437.6 s, 35,940 frames (18,087 + 17,853), and decodes with no errors. Both parts start on a keyframe, so the split at 12:03.5 is clean.
Optional check: `shasum -a 256 nixon_master_share.mp4`. It may differ from the hash above only in its container header; the frame count and length are what matter.

Do not delete, overwrite or re-encode the files above. Make separately named copies only.
