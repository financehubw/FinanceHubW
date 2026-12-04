# CLAUDE.md

Token-lean rules for every Claude session in this repo. The full system is in `editing-os/`.

- Answer in bullets. No recap of the request, no closing summary of what you just did.
- Read files in the ranges you need (grep first). Don't open whole folders such as `site/media`, `logs`, or rendered output.
- Show diffs or changed lines only. Don't reprint whole files.
- Plan → wait for "GO" before anything that spends credits or publishes: ElevenLabs, image/video generation, posting, workflow dispatch.
- Never re-run a paid generation to retry. Fix the input and run once.
- One task per session. For a long task, end with a hand-off ticket (format: `editing-os/knowledge/job-ticket.md`).
- Video and editing work follows the desks in `editing-os/desks/` and the style in `editing-os/knowledge/style-bible.md`.
