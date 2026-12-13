# 20 · Audit: the "longform" GitHub release (audit by another session, 2026-12-13; nothing changed)

**Status: published and PUBLIC** on the public repo `financehubw/financehubw`. 27 files, about 2.1 GB:
- `nixon.mp4` (1,136 MB) + `.srt`, description, thumbnail. This is the **archived 17-min Nixon cut**: it should not stay public.
- `cboi.mp4` (955 MB) + `.srt`, description, thumbnail.
- 18 caption translations for cboi (~1 MB in all).
- `narration_sample.mp3`.

**What depends on it**
- `longform.yml` uploads renders to it, and **creates a public release if none exists**.
- `yt_long.yml` downloads from it.
- No site page, Vercel build or other script uses it.

**Effect of switching it to draft**
- All 27 files, and any links already shared, become private (visible to repo collaborators only).
- Both workflows should keep working with their token, but this is untested.
- **Risk:** if `longform.yml` can't see the draft, it creates a new **public** release. Before switching, change its create command to make a draft as well (e.g. `gh release create … --draft`).

**Decision needed (Kabir):** whether to switch the release to draft, remove `nixon.mp4` (the archived cut) from it, and patch `longform.yml`. This session can't change releases, and none of these changes have been made.
