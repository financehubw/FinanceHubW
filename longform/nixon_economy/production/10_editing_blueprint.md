# 10 · Editing blueprint

## Timeline
- 1920×1080, 24 fps (archival is often 29.97: conform, don't speed-ramp speech), Rec.709.
- **Tracks:** V1 archival/3D · V2 MG/maps · V3 text/lower thirds/source lines · A1 VO · A2 archival sync audio · A3 music bed · A4 SFX/room tone.
- **Runtime:** VO 24:16 (retimed in 04) + archival breathing room ~1:00 + CTA 0:15 ≈ **25:30 final**.

## Chapter rhythm (shots from 05)
| Ch | VO in–out | Shots | Avg shot | Notes |
|---|---|---|---|---|
| 1 Cold open | 0:00–1:14 | ~11 | 5–6 s | First frame is Nixon's real face and voice, no logo, no music for 6 s; title card at ~0:32 |
| 2 Bretton Woods | 1:14–3:54 | ~25 | 6.5 s | 3D vault hold 10 s; MG03 hold 12 s |
| 3 Crisis | 3:54–6:44 | ~26 | 6.5 s | Three "pressures" as on-screen numbered labels (1/2/3) |
| 4 Shock | 6:44–10:41 | ~36 | 6.5 s | Speech soundbite at ~7:15, music out; 3D window close synced to "suspend" |
| 5 Household | 10:41–13:55 | ~30 | 6.5 s | Gas-line hold 8–10 s with sync ambience and no VO |
| 6 Markets | 13:55–17:04 | ~29 | 6.5 s | Dow chart 14 s hold |
| 7 World | 17:04–20:17 | ~30 | 6.5 s | Globe states (a)–(d) |
| 8 Long shadow | 20:17–22:46 | ~22 | 6.5 s | Volcker callback: the Camp David portrait return |
| 9 Verdict | 22:46–24:16 | ~13 | 7 s | Scorecard one row at a time; final silence 1.5 s, then the TV clicks off |

## Retention devices (placed)
- **Open loops:**
  - 0:27 the core question (paid off at 22:46).
  - 6:44 "remember that name: Volcker" (paid off at ~20:40).
  - 10:41 "pressure was building" (paid off in CH5–6).
- **Pattern interrupts every ~60–90 s:** a chapter card, a silence, a soundbite, a map or a 3D switch.
- **Mid-roll-safe gaps** (if monetized): after 6:44, 13:55, 20:17 (chapter starts).

## Audio
- VO −16 LUFS short-term; final mix **−14 LUFS integrated, −1.5 dBTP** (style-bible §4).
- Bed −18 to −20 dB under VO; sidechain duck −4 dB; out completely for `[SILENCE]` markers and the speech soundbites.
- Archival speech: a light high-pass at 120 Hz, de-hiss, no fake vinyl crackle.
- Per-chapter cues and SFX: see `package.md` §7. All SFX are CC0 (manifest A24).

## Text on screen
- Every spoken statistic appears exactly (row-level from 03), with its source line.
- "Reconstruction" tag on every 3D-06 shot.
- "Historians debate" / "According to the Nixon tapes" labels on interpretive beats (rows 39, 42, 45, 53).

## Captions and delivery
- Closed captions: the VO script as an SRT (word-timed from the TTS timestamps); burned-in captions off for long form.
- Description: the chapter list (new timestamps from 04), sources (top 10 rows of 03), footage credits from 08, AI-voice disclosure.
- End screen 15 s: the Volcker/inflation video + subscribe.
- Deliverables: the master MP4 (H.264 high, 16 Mbps), ProRes archive, SRT, thumbnail PNG ×2 (A, B for testing).

## Pipeline mapping (desks)
01 SCRIPT ✔ (this package) → 04 AUDIO (VO, needs a GO if ElevenLabs) → 02 CUT (assembly from 05) → 03 MOTION (07 list) → 3D (Blender, 06) → 05 PACKAGE (09).
