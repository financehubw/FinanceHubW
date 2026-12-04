# Editing OS — a front desk plus specialist desks for video editing in Claude chat

A token-lean way to run your whole editing pipeline in claude.ai. You get
**one Front Desk** that plans and routes jobs, and **five specialist desks**,
each a separate Claude Project with only the connectors it needs turned on.

```
                ┌───────────────────────┐
  you ───────▶  │  FRONT DESK (Sonnet)  │  every connector OFF · plans only
                │  writes a Job Ticket  │
                └──────────┬────────────┘
                           │  ~150-token ticket (you copy and paste it)
   ┌───────────┬───────────┼────────────┬──────────────┐
   ▼           ▼           ▼            ▼              ▼
 SCRIPT      CUT         MOTION       AUDIO        PACKAGE
 research,   AI Producer HyperFrames  ElevenLabs   vidIQ, Canva,
 narration   (OpusClip)  Canva        voice/music  Typefully
   └───────────┴─────── each returns a ≤80-token RETURN NOTE ──┘
                           ▼
                 Front Desk updates the Job Board
```

## Why this saves tokens (and doesn't cost quality)

| Leak | What it costs | The fix in this system |
|---|---|---|
| ~20 connectors on in every chat | Their tool definitions ride along on **every message**. Vercel and ElevenLabs alone are 200+ tools each. | Each desk turns on 1–3 connectors. The Front Desk turns on none. |
| One mega-chat per video | Each new message re-reads the whole chat, so message 40 costs ~40× message 1. | One job per chat. When a chat gets long, ask for a hand-off ticket and start a fresh one. |
| Re-explaining your style every time | 500–2,000 tokens per chat | Write it once in `style-bible.md` as Project knowledge, plus saved AI Producer presets. |
| Opus for everything | The priciest model even for "rename this" | Sonnet runs the Front Desk and routine work. Opus is only for creative calls (script, cut decisions). |
| "Rewrite the whole script" | The full output again every round | Ask for changes only, as a list of edits. Edit your earlier message instead of stacking corrections. |
| Pasting whole transcripts | 10k–40k tokens | Let AI Producer hold the transcript and ask for time ranges only. |

Full rules: [`token-playbook.md`](token-playbook.md).

## Setup (about 15 minutes, once)

1. **claude.ai → Projects → New project**, six times. Name them:
   `00 Front Desk`, `01 Script`, `02 Cut`, `03 Motion`, `04 Audio`, `05 Package`.
2. In each project, paste the matching `desks/*.md` file into **Project instructions**.
3. Upload to **Project knowledge** in every project:
   `knowledge/style-bible.md` (fill it in first) and `knowledge/job-ticket.md`.
   Upload `knowledge/job-board.md` to the Front Desk only.
4. Turn connectors on or off per desk using [`knowledge/connector-matrix.md`](knowledge/connector-matrix.md)
   (in a chat, open the tools menu and toggle each one).
5. Pick each project's default model: Front Desk and Package use **Sonnet**,
   Script and Cut use **Opus**, Motion and Audio use **Sonnet**.

## Daily loop

1. Open **Front Desk** and type what you want in one line, for example
   *"10-min CBoI documentary, narration's done, need cut + captions + thumbnail"*.
2. It replies with numbered **Job Tickets**. Paste ticket 1 into a **new chat** in the named desk.
3. The desk does the work and ends with a **Return Note** (≤80 tokens).
   Paste the note back into the Front Desk. It updates the board and hands you the next ticket.
4. When the job ships, the Front Desk gives you a one-line board update to paste into `job-board.md`.

See [`plugins.md`](plugins.md) for what to add, what to cut, and the duplicates you're paying for.
