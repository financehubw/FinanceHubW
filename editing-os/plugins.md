# Plugins and connectors: add, keep, cut

## Add (searched in your plugin directory)
| Plugin | Why | Saves tokens how |
|---|---|---|
| **Canva** (partner plugin) | Adds `canva-thumbnail-maker`, `canva-resize-for-social-media` and `canva-brand-check` skills on top of the Canva connector you already have | Skills load on demand, so no long thumbnail prompts in every chat |
| **YouTube Transcriber** (MSApps) | Free caption extraction for reference videos, no API key | Grab the reference transcript once and save it to knowledge, not into chat |
| **token-usage** (Claude Code / Cowork only) | Shows per-skill and per-agent token spend | Only useful if you move heavy jobs to Claude Code. It doesn't work in claude.ai chat |

Skip *AI YouTube OS* (Korean-only workflow) and *Abracadabrax* (separate paid credits; Canva covers thumbnails).

## Keep (your core stack)
- **AI Producer by OpusClip**: cut, captions, B-roll, SFX, export. Your main editor.
- **HyperFrames**: motion graphics and title cards.
- **ElevenLabs**: narration (check the remaining characters first).
- **Canva**: thumbnails, brand kit.
- **vidIQ**: titles, SEO, thumbnail scoring.
- **Typefully**: posting the clips and threads.
- **Remotion / video-shotcraft / animation-studio plugins**: only in the Motion desk.

## Cut or park (overlap, so you pay twice in tool definitions)
| Overlap | Keep | Turn off in editing desks |
|---|---|---|
| 3 YouTube data tools | **vidIQ** (does research and publishing) | TubeLab, TubeAlfred (turn one on only for deep outlier research) |
| 2 OpusClip connectors | **AI Producer** | OpusClip (needs a Pro plan for API access anyway) |
| Motion: HyperFrames vs Remotion vs Figma | **HyperFrames** in chat | Figma, Gamma (unless you're doing a deck) |
| Higgsfield | read-only in this connector, can't generate | Off |
| Vercel, Supabase, Render, v0, WalkMyPlan, Gmail, Calendar, Flourish, Mobbin, bio-research, legal, engineering, data | Not editing tools | Off in all 6 desks |
