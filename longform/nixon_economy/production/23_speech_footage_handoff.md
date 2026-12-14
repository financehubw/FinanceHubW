# Real Aug 15, 1971 address footage: handoff

**Status:** no official archive offers this broadcast as a free download (checked 2026-12-14).
- NARA catalog: the address video is not digitized.
- Nixon Library almanac (Aug 15, 1971): lists White House tape audio, not the broadcast video.
- Nixon Foundation copy (YouTube ye4uRvkAPhA): private foundation upload. YouTube's terms forbid downloading it, and it may carry a logo. Not used.

**One step (free):** email nixonreference@nara.gov:
> "Please send a digital copy of the White House Communications Agency (WHCA) video recording of President Nixon's Address to the Nation, 'The Challenge of Peace', Aug 15, 1971, 9:00 p.m., Oval Office."

Reproduction fees may apply; that's your decision.

**Drop the file at:** `longform/nixon_economy/build/footage/A01/nixon_address_19710815.mp4`

**Swap all six quote-card slots** (E001 E057 E058 E060 E061 E062) with the real picture and sound, in one command. Run it from `build/`, setting `S` to the second in your file where Nixon says "I have directed Secretary Connally":
```
S=<seconds>; for s in E001 E057 E058 E060 E061 E062; do rm -f out/shots/$s.*; done; A01_OFFSET=$(python3 -c "print($S-582.85)") python3 assemble.py --jobs 4 --name=nixon_master_final_v2
```
The quote cards come back automatically if the file is removed.

**Address facts checked against Public Papers 1971 (FRASER nixcha71.pdf):**
- Delivered at 9 p.m. in the Oval Office, broadcast live on radio and television.
- All four on-screen quotes are verbatim.
