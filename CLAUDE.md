# CLAUDE.md

Token-lean rules for every Claude session in this repo. The full system is in `editing-os/`.

- Answer in bullets. No recap of the request, no closing summary of what you just did.
- Read files in the ranges you need (grep first). Don't open whole folders such as `site/media`, `logs`, or rendered output.
- Show diffs or changed lines only. Don't reprint whole files.
- No confirmation needed (owner's standing instruction): do the work, including paid generation and posting, under the run-once rule below.
- **Run every paid or publishing call exactly once.** Before it, check the same output doesn't already exist (the tool's recent generations/projects/jobs, the platform's posts, the repo's `*_posted.json` and logs). After a timeout or error, check the job's status or the platform first. Run again only when it confirms nothing was made or charged. Record what ran (id, link) in your reply or the hand-off ticket.
- One task per session. For a long task, end with a hand-off ticket (format: `editing-os/knowledge/job-ticket.md`).
- Video and editing work follows the desks in `editing-os/desks/` and the style in `editing-os/knowledge/style-bible.md`.
