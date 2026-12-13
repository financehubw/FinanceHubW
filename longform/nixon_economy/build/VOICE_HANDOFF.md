# Voice handoff: final narration (no voice approved yet)

The current cut uses the **free local Kokoro voice (am_michael, 0.95×)** as a scratch voice. Nothing has been spent.

| Item | Path |
|---|---|
| Script (source of truth) | `production/04_full_script.md` |
| Lines to record, in order: `id<TAB>text` (303 lines, ~20,600 chars, 3,300 words) | `build/voice_lines.tsv` |
| Scratch timings (beats, sentences, chapters, archival slots) | `build/out/vo/timings.json` |
| Scratch captions | `build/out/vo/captions.srt` |
| Generator (Chatterbox or ElevenLabs) | `build/voice_final.py` |
| 3-min A/B test (cold open + ch.1) | `build/voice_test.py` |

Timing is rebuilt from the new audio, so a slower or faster voice is fine: gaps, captions, chapters and the edit all follow it.

## Option A: Chatterbox (free, MIT)
1. Run the A/B test first: `python voice_test.py` on a GPU (laptop or Kaggle T4 with Internet on). Score both voices for clarity, pacing, tone and artifacts.
2. If Chatterbox wins: `python voice_final.py chatterbox`. That's about 303 lines, roughly 15–25 min on a T4.
3. Copy `out/vo/final/` back into `build/out/vo/final/`.
4. Note: every Chatterbox output carries Resemble's inaudible PerTh watermark. Disclose the voice as AI on YouTube.

## Option B: ElevenLabs (paid; needs Kabir's yes)
- It needs about **20,600 characters**. The account is on the Free tier with 6,829 left, which isn't enough. Starter (30k a month) or higher is needed, and the commercial-use terms require a paid plan anyway.
- Shortlisted voice: "Logan - Cinematic Documentary Narrator" (library voice, American male). Add it to "My Voices" and copy its voice ID.
- `ELEVENLABS_API_KEY=… ELEVEN_VOICE_ID=… python voice_final.py elevenlabs`. It shows the character count and waits for you to type YES. It stops at the first error; running it again resumes and never bills a line twice.

## Then (either option)
```
VO_EXT=out/vo/final python vo.py            # new narration.wav, timings.json, captions.srt
rm -f out/shots/*.mp4 out/shots/*.src        # the timing changed, so every shot re-cuts
python assemble.py --jobs 4 --name=nixon_master_final   # keep A01_OFFSET set if footage/A01 exists
```
Proofread the new `captions.srt` for names (Connally, Bretton Woods, Smithsonian) and numbers.
