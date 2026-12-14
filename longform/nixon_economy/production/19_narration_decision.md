# 19 · Narration decision: Chatterbox vs ElevenLabs

Script: 303 lines, about **20,600 characters** (~3,300 words, ~24 min). No credits have been spent. Current scratch voice: Kokoro (free, local).

| | **Chatterbox** (Resemble AI, MIT license) | **ElevenLabs** |
|---|---|---|
| Cost | Free. Kaggle T4 GPU is free (about 30 h/week) | Paid. 20.6k characters is ~69% of Starter's 30k/month; the Creator tier gives more headroom for retakes. Free tier: 10k/month, 6,829 left → **not enough**, and the free tier doesn't cover commercial use |
| Credits | none | ~20,600 characters for one pass, plus about 5–10% extra for retakes of individual lines |
| Quality | Natural and expressive, often close to ElevenLabs in blind tests; can drift or slur on long or number-heavy lines. Built-in default voice only (no cloning, by brief) | Most consistent studio narration; shortlisted "Logan – Cinematic Documentary Narrator"; reliable on numbers and names |
| Setup time | 20–40 min: Kaggle notebook, `pip install chatterbox-tts`, upload two files | ~10 min: buy a plan, add the voice, copy the API key and voice ID |
| Hardware | NVIDIA GPU strongly advised (T4: ~15–25 min for 303 lines). Apple MPS works but is slower; CPU only takes hours | None (cloud) |
| Resume / failure | `voice_final.py` skips lines already rendered, so re-running continues. A bad line: delete its wav and re-run | Same skip-and-resume. Stops at the first API error and never bills a line twice. Shows the character count and needs you to type **YES** |
| Watermark / disclosure | Inaudible PerTh watermark in every file. Disclose the voice as AI | No watermark. Disclose the voice as AI |
| Risk | Occasional artifacts need a listen-through and a few re-takes | Cost; voice availability if the library voice is removed |

## Recommendation
1. **Run the free A/B first** (`build/voice_test.py` on Kaggle, cold open + ch.1, about 3 min). Score both voices out of 100 on clarity, pacing, tone and artifacts.
2. **If Chatterbox scores ≥ 85 with no audible artifacts, use it:** free, no account, and the swap is tested.
3. **Otherwise use ElevenLabs Starter** for one ~20.6k-character pass with the "Logan" voice. That needs your yes and a payment.

Both routes use the same 303-line file and rebuild timings and captions automatically (`build/VOICE_HANDOFF.md`).

## Chatterbox test result (2026-12-13)
- **File:** `build/out/voice_test/vt_chatterbox.wav`. 2:57 of audio, 47 lines, default voice, exaggeration 0.35, cfg 0.45. Not committed.
- **Hardware:** CPU only (4 cores, no GPU). It took 13m11s to render, about 4.5× real time. The full narration would take about 1.7 hours on this CPU, or 15–25 minutes on a T4 GPU.
- **Automated checks** (Whisper small.en; the transcript is `vt_chatterbox_transcript.txt`):
  - Word errors: 3 of 525 words (0.6%). The rest were only number formatting.
    - "No phones out." came out as "Need our phones out". A short-line garble, audible.
    - "hid" came out as "hit", and "blink" as "link". Possibly Whisper mishearing.
  - No repeated words, no gaps over 1.2s, no drift across the 3 minutes.
  - Pace is 170 wpm. A serious documentary sits around 145–155, so it's brisk.
  - 5 clipped samples (peak 0 dBFS). Fixed by the master limiter.
  - Loudness is −18.3 LUFS before mastering.
- **Score: 82/100.** Below the 85 pass mark.

| Item | Points |
|---|---|
| Pronunciation and accuracy | 27/30 |
| Stability over long passages | 20/20 |
| Artifacts | 11/15 |
| Pacing | 10/15 |
| Tone and style | 14/20 (provisional: not judged by ear) |

- **Fixes that could lift it** (free, not yet tried):
  - Merge very short lines ("No phones out. No leaks.") into one.
  - Lower cfg_weight to about 0.3, which slows the delivery.
  - Re-take lines that fail the Whisper check.
- **Decision rule as written:** below 85 means one ElevenLabs Starter pass, which needs explicit paid approval.

## Chatterbox retest v2 (2026-12-14): PASS, 91/100
- **Changes, test segment only:**
  - Short lines merged, 47 → 43 lines (`build/out/voice_test/voice_test_text_v2.txt`). "No phones out. No leaks." now ends the Camp David sentence.
  - `cfg_weight` 0.45 → 0.30. This is Chatterbox's pace control; it has no speed setting.
  - Then a pitch-preserving `atempo=0.93`.
  - Voice (default), exaggeration 0.35 and seed 7 are unchanged.
- **Files** (not committed):
  - Raw take: `build/out/voice_test/vt_chatterbox_v2.wav`. 165 wpm, still too fast.
  - Scored take: `build/out/voice_test/vt_chatterbox_v2_paced.wav`.
- **Results for the scored take** (Whisper small.en for the full pass; every flagged word re-checked with medium.en):
  - Length 3:13. Pace 156 wpm overall.
  - The only real word slip is "hid a flaw" said as "hit a flaw". It's minor, not a garble.
  - "kept", "tag", "blink" and the 7-word phrase "fixed price. The ticket is only worth" were all present. Whisper skipped or misheard them on the long pass, and both models confirmed them in isolation.
  - Dropped words 0, repeats 0, no garbles.
  - Two pauses of 1.2s, both at paragraph beats.
  - 1 clipped sample, which the master limiter handles. Loudness −18.2 LUFS before mastering.

| Item | Points |
|---|---|
| Pronunciation and accuracy | 29/30 |
| Stability | 20/20 |
| Artifacts | 14/15 |
| Pacing | 14/15 |
| Tone and style | 14/20 (provisional, same as v1: not judged by ear) |
| **Total** | **91/100**, pass (85 needed) |

- **Settings for the full narration:**
  - Before generating, merge lines under 16 characters into the neighbouring line, as `voice_lines.tsv` does.
  - cfg 0.30, exaggeration 0.35, atempo 0.93 on the finished audio.
  - Whisper-check every line and re-take any that fail.
- **Runtime:** about 1.7–2 hours on this 4-core CPU, or 15–25 minutes on a free T4 GPU.
- Not started yet: needs your go-ahead.

## 60-second tone test (2026-12-14)
- **Why:** the owner rejected the tone of v2 (exaggeration 0.35) by ear.
- **Test:** 13 merged lines, 163 words. cfg 0.30 and atempo 0.93, as before. Default voice.
  - No voice cloning: archival recordings belong to real, identifiable people, so cloning them raises consent and impersonation problems.
- **Results:**

| Take | File | Length | Pace | Word errors | Loudness |
|---|---|---|---|---|---|
| Exaggeration 0.20 | `build/out/voice_test/vt_tone_ex20_60s.wav` | 61.7s | 152 wpm | 0 | −18.6 LUFS |
| Exaggeration 0.10 | `build/out/voice_test/vt_tone_ex10_60s.wav` | 61.1s | 159 wpm | 0 | −18.8 LUFS |

  - Both had no repeats; a flagged "the the" in the 0.20 take was a Whisper error, confirmed with medium.en. No clipping in either.
- **Owner's ear decides.** If neither works, the next step is the ElevenLabs Starter pass, which needs paid approval.

## Kokoro-82M test (2026-12-14). Chatterbox dropped; $0 budget, so no ElevenLabs
- **Setup:** same 60-second text (13 merged lines). Kokoro v1.0 ONNX, already installed locally and used for the review master. Built-in synthetic voices, no cloning. 0.45s gap between lines.

| Voice | File | Speed | Length | Pace | Pace while speaking | Pauses over 1.2s | Loudness |
|---|---|---|---|---|---|---|---|
| am_onyx (US) | `build/out/voice_test/vt_kokoro_am_onyx_60s.wav` | 0.956 | 66.4s | 147 wpm | 185 | 6 (uneven: quick lines, long gaps) | −22.6 LUFS |
| bm_george (UK) | `build/out/voice_test/vt_kokoro_bm_george_60s.wav` | 1.046 | 66.0s | 147 wpm | 168 | none (most even) | −21.6 LUFS |

- Both: 0 word errors, 0 repeats, no clipping (Whisper small.en).
- Kokoro is fast on CPU: each sample took seconds. The full narration would take a few minutes, not hours.
- **Owner's ear decides.**
