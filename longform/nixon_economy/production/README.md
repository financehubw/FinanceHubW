# Nixon documentary: production package

## Release status (decided 2026-12-13)
- **The 25-min flagship, "The Night Nixon Broke the Dollar (1971)", is the only Nixon long-form release.**
- **The 3 Shorts point only to the flagship, and only once it is published.** `[LINK]` stays until it has a real YouTube URL.
- **The 17-min cut (branch `claude/project-thread-db8cni`) is archived:** it overlaps materially with the flagship. Only its Nixon clip timings were reused (`build/nixon_speech_clips.csv`); its rendered video is not.
- **V2 (`build/out/master/nixon_master_v2_review.mp4`) is a review cut, not publish-ready,** until the archival footage (pack 17), the FRED data refresh and the final narration are done.
- Nothing is uploaded or published without Kabir's separate authorization.


"The Night Nixon Broke the Dollar (1971)" · 16:9 · ≈21:38 with final am_onyx voice; 23:58 in the rendered review cut; was estimated ≈25:32) · English, US audience

| File | What |
|---|---|
| 01_project_brief.md | Goal, audience, rules, constraints |
| 02_research_dossier.md | Timeline, policy matrix, interpretive camps, bibliography |
| 03_fact_check_table.csv | 53 claims, value, source, status |
| 04_full_script.md | Record-ready narration with timestamps + scorecard + end screen |
| 05_storyboard.csv | 222 shots, timecodes, VO, visual, asset |
| 06_3d_scene_prompts.md | 6 realistic 3D scenes (Blender specs + optional AI prompts) |
| 07_motion_graphics_plan.md | 28 graphics/maps with data sources |
| 08_asset_manifest.csv | Assets: source, license, check, use, backup |
| 09_titles_thumbnails.md | 10 titles, 5 thumbnails, scored |
| 10_editing_blueprint.md | Timeline, rhythm, audio, captions, delivery |
| 11_final_quality_check.md | QC + client report |
| 12_seo_metadata_endscreen.md | Description, tags, end screen, pinned comment |
| chapters.txt | Generated chapter list |
| tools/build.py | Retime → storyboard → chapters → checks |

Music & sound per chapter: `../package.md` §7. The rest of `../package.md` is superseded by this folder.
- 13_broll_picks.csv — public-domain picks per archival shot
- 14_shorts_packaging.md — 3 Shorts: titles, descriptions, hashtags, pinned comments, end screens, CTAs (scored)
- 15_placeholder_replacement.csv — plan for the 65 archival slates
- 16_final_edit_checklist.md — review cut → publish-ready
- 17_client_download_pack.md — blocked footage/FRED/portrait: URLs, formats, paths, shot IDs, backups, resume command
- 18_final_client_handoff.md — download/placement checklist, A01_OFFSET, commands, final QC
- 19_narration_decision.md — Chatterbox vs ElevenLabs (no credits spent)
- 20_longform_release_audit.md — public "longform" release audit (nothing changed)
