# 11 · Final quality check + client report

## Release status (decided 2026-12-13)
- **The 25-min flagship, "The Night Nixon Broke the Dollar (1971)", is the only Nixon long-form release.**
- **The 3 Shorts point only to the flagship, and only once it is published.** `[LINK]` stays until it has a real YouTube URL.
- **The 17-min cut (branch `claude/project-thread-db8cni`) is archived:** it overlaps materially with the flagship. Only its Nixon clip timings were reused (`build/nixon_speech_clips.csv`); its rendered video is not.
- **V2 (`build/out/master/nixon_master_v2_review.mp4`) is a review cut, not publish-ready,** until the archival footage (pack 17), the FRED data refresh and the final narration are done.
- Nothing is uploaded or published without Kabir's separate authorization.


## A. QC checklist (run `python tools/build.py`: it must print CHECKS: PASS)
**Accuracy**
- [x] 53 claims in 03: 52 SOURCED, 1 CUT (row 40, product relabeling, removed from the script). No ⚠ left in the script (checked automatically).
- [x] Every `[src n]` in the script resolves to a SOURCED row (checked automatically).
- [x] UK $3bn request (17), 1973 chicks (34), Dow record (23), Tokyo/BoJ (25), gasoline (31), the Reuss report (16), poll wording (22): sourced, with the script wording matched to what the source supports.
- [x] No invented quotes; the household is a labeled composite; the tapes are paraphrased.
- [ ] Word-check the speech soundbite against the American Presidency Project transcript at edit time (needs the downloaded clip).

**Neutrality**
- [x] Every move scored: purpose, outcome, gain, cost, who gained, who paid (04 Appendix A).
- [x] "What Nixon did NOT do" covered in CH3, CH7 and CH8; interpretations attributed.
- [x] The verdict gives both cases equal weight plus the attributed mainstream view.

**Timing and craft**
- [x] Narration 24:17 + edit room + end screen ≈ 25:32 planned; rendered 23:58, inside 20–30 min.
- [x] Script timestamps, chapter headers, chapters.txt and the 10 blueprint all come from one build.
- [x] 222 storyboard shots at ~6.5 s; every chapter has shots; every asset_ref exists in 06/07/08 (checked automatically). No generic placeholder shots.
- [x] 3D = 46 shots (21%), within the 15–25% target.
- [x] Every 3D sequence (3D-01 to 3D-06) has a Blender build spec; 3D-01/02 also have an optional AI-video prompt.
- [x] Silence markers before the reveals.

**Packaging**
- [x] 10 titles and 5 thumbnails scored (09); description, tags, chapters rule, end screen and pinned comment (12).

**Rights**
- [x] Every asset in 08 has a source, license, use and backup. Paid items are flagged, each with a free backup.
- [x] Paid assets A04/A09/A11/A14/A15 replaced by free backups (08). Only paid item left: A25 ElevenLabs (scratch Kokoro used meanwhile).
- [x] 13_broll_picks.csv: 33 generic archival shots mapped to PD sources (2 IDs confirmed; rest = named LOC/NARA collection search, verify item rights on download).
- [x] Title "The Night Nixon Broke the Dollar (1971)" reserved for this flagship; 16-min cut retitled by other session.
- [ ] At download: confirm each NARA/LOC item's rights statement and log the URL (external, needs the files).
- [ ] AI narration disclosed (the description text is ready; set the YouTube altered-content toggle at upload).

## B. Client report

**Chosen title:** *The Night Nixon Broke the Dollar (1971)*, 86/100. It's short, concrete and dated, and it mirrors the cold open's first line and the three Short teasers. "Broke" refers to the dollar's link to gold, which the video states outright. Thumbnail A ("$35 → GONE", a real Nixon photo plus a cracked gold bar), 84/100. A/B test against "Why Your Dollar Stopped Being Backed by Gold".

**Runtime:** **23:58** as rendered (V1/V2, Kokoro scratch voice; planning estimate was ≈ 25:32) (narration 24:17 at 145 wpm + archival breathing room + 15 s end screen), inside the 20–30 min brief.

**Conclusion the film reaches:** closing the gold window was close to inevitable. The system had more dollar claims than gold since about 1960, and floating rates had serious advocates. The avoidable mistakes were the wage-price controls, which caused shortages and stored up inflation that burst in 1974, and the election-year pressure on the Fed. Nixon didn't cause the oil shock or all of the 1970s inflation. He changed who keeps the dollar's promise: from a metal to people.

**3 key facts:**
1. 15 Aug 1971: Nixon suspended dollar–gold convertibility at $35/oz (in place since 1934), added a 10% import surcharge, and froze wages and prices for 90 days. (Fed History; American Presidency Project)
2. Inflation fell to 3.2% in 1972, then reached 11.0% in 1974 after the controls ended and the oil shock hit. (BLS)
3. The Dow rose 32.93 points the day after the speech, then fell about 45% from Jan 1973 to Dec 1974. (Dow Jones historical)

**Assets that need paid licensing (or the free backup):**
- A04 British Pathé, London gold market 1968
- A09/A11 news-agency photos of meat counters and the NYSE (use DOCUMERICA or the LOC first)
- A14 CME futures pit 1972
- A15 OPEC Vienna 1973 (AP/Getty)
- A25 ElevenLabs narration (credits)

Everything else is public domain (NARA, Nixon Library, NASA, LOC, USDA), CC0, owned, or free data.

**Ready vs left**
| Ready (in repo) | Left to do |
|---|---|
| Brief, dossier, fact table (52 sourced, 1 cut) | Word-check the speech clip at edit |
| Full script, retimed, with the policy scorecard | VO record (free voice, or ElevenLabs on GO) |
| 222-shot storyboard, no placeholders | Editor's eye pass on auto-mapped visuals |
| 3D prompts (6 scenes, Blender-first) | Build and render the 3D in Blender |
| Motion-graphics plan (28 items) | Pull FRED/BLS data; build the MGs |
| Asset manifest (26 lines, licenses + backups) | Download and log the PD assets; license or skip the paid ones |
| 10 titles / 5 thumbnails, scored | Make thumbnails A and B; set up the A/B test |
| Editing blueprint; SEO/end screen (12); build + checks script | Assemble, mix to −14 LUFS, captions |
| 3 teaser Shorts scripted | Render the Shorts (free voice on a machine with open network) |
| — | Decide how this relates to the parallel 16-min cut |
| — | Kabir's GO for any paid step, upload and posting |
