# Token Playbook — ranked by savings

## Tier 1 · biggest wins
1. **Connector diet.** Every enabled connector's tool list is sent with every message.
   Turn on only what the desk needs (`knowledge/connector-matrix.md`). Never leave
   Vercel, Supabase, Render, WalkMyPlan, Gmail, Calendar, or the bio-research/legal plugins on in editing chats.
2. **One job per chat, short chats.** Cost grows with chat length. When a chat passes about 20
   messages, or the reply gets slow, type `HANDOFF` and the desk writes a ticket. Start a new chat with it.
3. **Right model per desk.** Sonnet for routing, metadata, captions, and posting. Opus only
   for the script and edit decisions. Haiku is fine for renaming or reformatting.
4. **Never paste transcripts or scripts into chat.** Keep them in Project knowledge, Drive,
   or AI Producer. Refer to them by name and timestamp: "tighten 02:10–03:40".

## Tier 2 · steady wins
5. **Say it once.** Style, fonts, colours, caption look, and voice ID go in `style-bible.md`
   (Project knowledge) and AI Producer `save_editing_preset`. After that, say "use preset DOC-A".
6. **Changes only.** Ask for edits as a list, not a full rewrite: `CHANGES ONLY: ...`.
7. **Edit, don't append.** A wrong reply? Edit your earlier message (pencil icon) instead
   of sending "no, I meant...". The bad branch drops out of the chat.
8. **Batch.** Put three related asks in one message instead of three round trips.
9. **Ask before you run.** For credit-burning tools (ElevenLabs, image/video generation),
   desks first show the plan with a cost estimate. Approve it once and they run it once. Before any paid call they check that the output doesn't already exist. After a timeout they check status instead of re-running.

## Tier 3 · polish
10. **Terse replies.** Desks answer in bullets, with no recap of what you just said.
11. **Skills over pasted prompts.** Turn a long recurring instruction into a custom skill
    (Settings → Capabilities → Skills). Only its one-line description loads until it's needed.
12. **Memory, not reminders.** Let claude.ai memory hold stable facts (channel names, niche).

## Magic words (all desks understand these)
| You type | Desk does |
|---|---|
| `HANDOFF` | Writes a Job Ticket for a fresh chat, then stops |
| `CHANGES ONLY` | Returns a list of edits, not a full rewrite |
| `PLAN` | Shows the steps and cost estimate, runs nothing |
| `GO` | Runs the approved plan |
| `RETURN` | Writes the ≤80-token Return Note for the Front Desk |
