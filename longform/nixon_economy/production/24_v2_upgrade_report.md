# v2 upgrade pass: report (Nixon flagship, "The Night Nixon Broke the Dollar")

**Status, 2026-12-15:** the upgrade is built and tested on a 60-second clip (story time 5:28–6:28). The full 21:38 v2 master is **not rendered**; it waits for your go-ahead. Nothing was uploaded or paid for.

## 1. Archival visuals

| | v1 (delivered master) | v2 edit |
|---|---|---|
| Shots | 198 | 253 |
| Shots showing a real archive photo | about 37 | 140, drawn from 74 photos (each used at most 5 times) |
| Graphic cards (motion graphics + text + maps) | 101 | 51 (halved) |
| 3D shots | 42 | 43 |
| Average shot length | 6.56 s | 5.13 s |
| Shots longer than 6.5 s | 91 | 1 (the 9.3 s cold-open quote card, which moves throughout) |

### Archive photos added in this pass
Every photo's rights were checked on its catalog record before download. Nothing was upscaled with AI. Links, sizes, rights notes, backups and shot IDs are in `21_asset_acquisition.csv`.

**Nixon White House Photo Office rolls** (National Archives, Nixon Library):
- **Rights:** U.S. government work; NARA use "Unrestricted".
- **WHPO-7015, 7016, 7017, 7019:** the Camp David weekend, Aug 13–15, 1971, including Nixon and Connally and the advisers at the table.
- **WHPO-7021:** Nixon in the Oval Office on Aug 15, 1971, the address night. This is also the photo beside the address quote cards.
- **WHPO-7023:** Nixon with photographers after the broadcast.
- **WHPO-7029, 7030, 7031:** Aug 16, 1971: Nixon arrives at the State Department, and the briefing on the new economic policy.
- **Frame size:** frames are cut from contact sheets at about 1,020–1,550 px each, so they're shown full screen at up to about 1.9× ordinary resampling.

**Library of Congress** (rights advisory "No known restrictions on publication"):
- **Markets:** NYSE floor 1969 (2) and 1978 (2); NYSE floor 1955 (2, too small for full screen, so shown only as small labelled insets).
- **Washington:** Federal Reserve Building 1941 (hand-cropped to the photo; print border and mount removed).
- **Gas and shopping, 1974:** gas line; gas station signs; cars lining up for gasoline; gas ration coupons being printed; Safeway checkout; Midtown Manhattan.
- **1971 people and places:** Connally before the Senate Banking Committee; the Eisenhower dollar presentation at the White House; a department store; drawing the Consumer Price Index chart at the BLS; Willy Brandt at the White House.
- **1974 politics:** State of the Union, Jan 1974; Nixon signs an energy bill.
- **Earlier context:** President Johnson with Rusk and McNamara, 1965; U.S. Gold Depository, Fort Knox, 1939 (cropped to the photo).
- **Rejected and deleted:** a 1967 protest photo whose sign attacks the President by name (neutrality).

**EPA DOCUMERICA** (National Archives Record Group 412):
- **Rights:** U.S. government work; NARA use "Unrestricted".
- **Gasoline:** gas line, Portland, Oregon, Dec 1973; odd-even gas rationing, Portland, Feb 1974.
- **Inflation protest:** senior citizens' march against inflation and unemployment, Chicago, Oct 1973 (2 frames). One is cropped to the "JOBS FOR ALL / STOP INFLATION" sign, leaving out a partisan sign.
- **Shopping:** supermarket, Washington, D.C., July 1974 (2); window shopping, Manhattan, May 1973; street shopping, Lower Manhattan, May 1973.
- **Trade:** cars on the docks, Baltimore, May 1973; containers, Port of Newark, Mar 1974; logs loaded for export to Japan, Columbia River, May 1973; a container ship docking, Baltimore, Apr 1973.

### How the editor places photos
- **Tags:** each photo has a year and subject keywords (`build/data/still_tags.csv`), plus a use class and an on-screen label (`build/data/still_policy.csv`).
- **Matching:** photos are matched to each narration line by whole-word keywords.
- **No photo from the future:** a photo is never newer than the year the narration has reached, which is read from the script itself (for example "nineteen seventy-three").
  - One year's grace is allowed only when the photo shows exactly what the line describes. Example: 1974 gas lines under the late-1973 embargo lines.
- **Event photos stay with their event:** the Camp David, address-night and Aug 16 briefing frames appear only under lines about 1971–72, unless a line names their subject.
- **Repeats:** no photo repeats within 75 s, never back to back, and none is used more than 5 times.
- **Labels:** every full-screen photo carries a small place-and-date label, so an older photo is never passed off as the moment being described.

### Look and pacing
- **Motion:** every still has a slow push-in or pan, built at 4K and finished at 1080p.
- **Grade:** one documentary grade on every shot: vignette, fine film grain, a slight contrast lift and slightly reduced saturation.
- **Framing:**
  - Portrait photos are shown whole on a blurred, darkened copy of themselves.
  - Print margins and film borders are trimmed automatically. The trimmer now checks for a sharp step into the picture, so dark curtains and suits are no longer cut off.
- **Pacing:** in the test clip, no shot holds still for more than 5.5 s. The full-film check runs after the full render.

## 2. Sound design
All effects are generated in code, so they're royalty-free. They sit on their own stem, and the music still ducks under the narration. Levels below are peak, before the final loudness pass.

| Element | Where | Level |
|---|---|---|
| Room tone | whole film | −52 dBFS |
| Tension drone (low fifth, a beating minor second, filtered air) | the Camp David weekend only: 5:41 to the hard cut to black at 6:21, where it cuts dead | −27 dBFS |
| Camera-shutter click | each archive photo cut | −28 dBFS |
| Chapter transition: swish | in the ~0.55 s silence before each chapter | −21 dBFS |
| Chapter transition: low thump | on the chapter cut | −20 dBFS |

**Two fixes during testing:**
- The first transition design was a 1.6 s whoosh. It covered the chapter's last word ("Nixon Shock" was heard as "Nixon Shop"), so it now sits only in the silence.
- The drone keyed off the cold open's first mention of Camp David, which would have run it from 0:34 to 6:21. It is now limited to the weekend itself.

## 3. Thumbnails (A/B/C test set)
- **A, "$35 GONE":** the National Archives black-and-white portrait (Jan 1973) beside a gold bar. Already approved.
- **B, "NO MORE GOLD":** a tight, colour-graded crop of Nixon on the phone in the Oval Office (National Archives 66394308, 1972).
- **C, "WHY GOLD STOPPED":** the same colour photo on the left and a glowing, cracking 3D gold bar marked 1971 on the right.
- **Files:** `build/out/thumbs/` (`thumbs_ABC_side_by_side.png`, plus each at 1280×720).
- **Note:** B and C use a 1972 photo, and C's "1971" is the story date, not the photo's date.

## 4. Real speech footage
See `23_speech_footage_handoff.md`. Summary:
- **Source:** the tape is WHCA-4582 at the Nixon Library. A DVD reference copy is available on request by email.
- **Condition:** use it only if the Library confirms there's no copyright restriction on the address portion.
- **Swap:** one command, tested with a synthetic tape.

## 5. QC of the 60-second test clip (`build/out/master/test_upgrade_v2_60s.mp4`)
- **Loudness:** −14.0 LUFS integrated; true peak −1.7 dBTP.
- **Motion:** no static holds over 5.5 s (median picture change per second 4.77).
- **Speech (Whisper):**
  - Every narration word is heard and "Nixon shock" is correct.
  - The only differences are number formatting ("1972"), the spelling "Connelly", and the clip's first and last seconds.
- **Picture:** checked on a contact sheet. The Fed building fills the frame with no print border, and the quote cards and the 9 p.m. black card are correct.
- **Review copy:** the chat copy is `test_upgrade_v2_60s_review.mp4`, at 10 Mbps, about YouTube's own 1080p rate.

## 6. Limits that remain
- **Trading floors:** no rights-clear 1971–74 trading-floor photos were found. Those lines use NYSE photos from 1969 and 1978, plus two small 1955 insets, each labelled with its year.
- **Chapter 2 (1944–66):** still leans on the 3D gold-vault scenes and maps, because few rights-clear photos of that period turned up.
- **Graphics that stay:** 14 shots stay map graphics (Bank of England / Bundesbank 9, OPEC 5), and 5 stay address quote cards until the tape is cleared.
- **Library of Congress search:** unreliable from this environment, so the 1970s street and store finds lean on DOCUMERICA.
- **Unused option:** WHPO-7022 has three small frames (about 860 px) of a TV crew filming Nixon in the Oval Office, usable only as an inset.

## 7. To render the full v2 master (after your go-ahead)
Run from `build/`:
```
python3 assemble.py --jobs 4 --name=nixon_master_final_v2
```
- **If the cleared tape arrives first:** use the command in doc 23 instead.
- **What's kept:** the v1 masters and their checksums are untouched.
