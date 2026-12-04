# Style Bible: FinanceHubW (uploaded to every desk's Project knowledge)

Built from the repo. Each section names the source file it came from, so you can check it.

## §1 Channel
- **FinanceHubW**: "Money, explained in under a minute." Finance explainers, money history, Fed Watch, same-day news.
- Tone: calm, confident documentary narrator. Not hype, not an announcer. (`social/VOICE_DIRECTION.md`)
- Platforms: YouTube (@FinanceHubW), Instagram, Facebook, X, website.
- Formats: Shorts (9:16), 10-second loops, real-footage history clips, Fed Watch, The Daily slides,
  Learn carousels, weekly 16:9 long video with chapters. (`README.md`)

## §2 Brand
- **Logo / brand marks** (`brand/*.svg`): green `#18C98B` (deep `#0FA870`), gold `#F2B233`,
  navy `#0F2B55` / `#0A1A33`, slate `#9FB3CC`, white. Font: **Poppins**.
- **Shorts palette** (`social/shorts_factory.py`): paper `#E9E1D2`, ink `#181614`, muted `#6E665C`,
  gold highlight `#F2B233`, card `#FAF8F3`.
- **Shorts fonts** (`motion/fonts`): Fraunces 900 (big numbers, years), Archivo 800 (bold labels), Archivo 600 (sub-labels).
- **Long-form fonts** (`longform/fonts`): Oswald (titles), Inter (body), Courier Prime (documents/typewriter).
- **Magazine (The Weekly / The Daily)**: source is the "FinanceHubW Weekly — Magazine Directions" canvas
  (Instagram carousel page, 20 slides) and `magazine/daily_template`. The two agree.
  - Fonts: **Bodoni Moda** 900 (headlines, big numbers; italic for the key word) + **Schibsted Grotesk** (body 500–600, labels 700).
  - Ground `#141311` near-black, text `#FFFFFF`, muted `#C9C6C0`, rule grey `#474742`.
  - Number blocks: red-orange `#FA5B3C` (dark text), blue `#2F5BFF` (white text), pink `#FF3D8B` (dark text). Deep red `#B4280E` for falls.
  - Format: 1080×1350 (4:5), 64–72 px margins. Cover = full-bleed photo, white "The Weekly" masthead box,
    huge italic Bodoni headline, one-line standfirst, `@FINANCEHUBW` + SWIPE →.
  - Every slide: footer `NEXT: <teaser> →` · `@FINANCEHUBW · NN / 20`, plus a white progress bar along the bottom edge (width = slide/20).
  - Photo credit line on any slide that has a photo (e.g. "File photo: … / ESA–NASA").
  - Labels are uppercase with 0.14em tracking.
  - Retired directions (don't use): A Ledger (Instrument Serif, gold), B Ticker, C Poster.
- Assets: `brand/` (logo, icon, profile, YouTube banner, X header).

## §3 Edit style
- Shorts: 9:16, under 60 s. Loops have no fade, so the end must cut back seamlessly into the start.
- Hook in under 2 s, landing on a number or a twist. One idea per line, ~12 words max.
- **Captions**: word-timed (Whisper). 3 words per group on voiced Shorts, 4 on real-footage clips.
  Break at pauses. Highlight one key word per line (marked `*word*` in scripts).
- Real-footage clips: fixed newsroom template, end on a live "today" figure, source credited on screen.
- Data Shorts: live prices fetched at render time (Yahoo Finance, FRED). Exact figures on screen.
- AI Producer preset: `<set after the first good cut>`

## §4 Audio (`social/VOICE_DIRECTION.md`, `social/shorts_factory.py`)
- ElevenLabs voice: **Brian** `nPczCjzI2devNBz1zQrb` (deep, calm narrator). Model `eleven_turbo_v2_5`.
  Fallback: Microsoft `en-US-AndrewNeural`.
- Speak numbers the way people say them ("half a percent"), rounded in speech, exact on screen.
- Written pauses: `...` = 0.4 s breath before a reveal. A line break = a 0.25 s gap.
- Stress one word per line. Drop the pitch at the end of statements. The last line is quiet and slower.
- Music: synthesized pad that FinanceHubW owns outright (`motion/sound.py`). The bed sits 18–20 dB under the voice
  and ducks another 4 dB under words.
- Loudness: **-14 LUFS**, true peak -1.5 dB.

## §5 Packaging (`social/publish.py`)
- YouTube title: ≤90 characters + ` #Shorts`. Searchable first line in the description, a subscribe line,
  and **3 hashtags only** (`#shorts` + 2).
- Instagram/Facebook: 3–5 niche hashtags.
- Every description credits the footage source.
- Thumbnails/covers: a single striking figure or moment
  (e.g. "Gold at $33 an ounce in 1933", "$500 a month to $1 million").

## §6 Never
- Never post a number that hasn't been checked. A story needs 2 independent outlets or an official source, and one FAIL from a fact-checker blocks the post.
- Never use footage that isn't public-domain or openly licensed. Never download from YouTube. Photos come from Pixabay only.
- Never clone a famous creator's voice. Never leave AI narration undisclosed (label it in captions plus YouTube's altered-content setting).
- No hype or announcer delivery, no exclamation on the last line.
- No duplicate posts. Max one Instagram feed post every 2 hours.
