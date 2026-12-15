# Real Aug 15, 1971 address footage: handoff (v2)

**Status, checked 2026-12-15:** no official archive offers the broadcast as a free download.
- **National Archives catalog:** the address video isn't digitized.
- **Nixon Library almanac (Aug 15, 1971):** lists no video of the address.
- **Nixon Foundation copy on YouTube (ye4uRvkAPhA):** not used. It's a private foundation upload, YouTube's terms forbid downloading it, and it may carry a logo.

**Where the tape is:** the Nixon Library's White House Communications Agency (WHCA) Videotape Collection holds it as item **WHCA-4582**.
- **Title:** "President Nixon Address to the Nation Outlining a New Economic Policy: 'The Challenge of Peace.' (8/15/1971)".
- **What's on it:** an off-air recording with NBC commentary, ABC commentary featuring Paul McCracken, and CBS commentary.
- **Runtime and format:** 01:03:54, from 2-inch Quad videotape.
- **Copy:** the finding aid says "DVD reference copy available".
- **Finding aid:** https://www.nixonlibrary.gov/sites/default/files/2020-02/nixon-library-whca-video-complete-20200211.pdf (entry WHCA-4582, footer page 876).

## The one step: email the Nixon Library

Send this to nixonreference@nara.gov, or call (714) 983-9120:

> **Subject:** Copy request: WHCA-4582, President Nixon's address of August 15, 1971
>
> Hello. I would like a digital copy (MP4 or similar) of the DVD reference copy of WHCA-4582, "President Nixon Address to the Nation Outlining a New Economic Policy: 'The Challenge of Peace'" (8/15/1971), from the White House Communications Agency Videotape Collection. I only need the President's address, not the network commentary. Could you please tell me:
> (1) any fee, before you process the order; and
> (2) whether the Library knows of any copyright restriction on the address picture and sound (for example, if it is the networks' pool feed)?
> It is for an educational YouTube documentary. Thank you.

**Fees:** reproduction fees may apply. Whether to pay is your call; nothing has been spent.

## Use it only if the rights are clear

- **The President's words** are a public U.S. government work.
- **The tape** is an off-air network recording: the commentary belongs to the networks, and the address picture may be the networks' pool feed.
- **If the Library confirms no known restriction on the address portion:** use it.
- **If it is network material, or the rights stay unclear:** keep the quote cards (the current v2 edit), per your rule "Obtain the clean Nixon address only from an official archival source; otherwise retain transcript quote cards".

## Where to put the file

`longform/nixon_economy/build/footage/A01/nixon_address_19710815.mp4`
- MP4 or MOV.
- No trimming needed: the network commentary can stay in the file. The editor only takes picture and sound from the address itself, measured from the Connally line.

## Optional 40-second check (a short test clip, not the master)

Run from `build/`. Set `S` to the second in your file where Nixon begins "I have directed Secretary Connally":
```
S=<seconds>; A01_OFFSET=$(python3 -c "print($S-582.85)") python3 assemble.py --test=370,40
```
Then watch `out/master/test_upgrade_v2_40s.mp4`. You should see, in order:
1. Nixon on camera for "Part one: close the gold window".
2. His own voice for the Connally line.
3. The 9 p.m. black card while his line finishes.
4. More of the address on screen under the narration.

## The one command: full v2 master

Run this only after you approve the full render. Run from `build/`, with the same `S`:
```
S=<seconds>; A01_OFFSET=$(python3 -c "print($S-582.85)") python3 assemble.py --jobs 4 --name=nixon_master_final_v2
```

**What changes, automatically**

| Shot | Film time | Now | With the tape |
|---|---|---|---|
| E001 | 0:00–0:09 | quote card | Nixon on camera; his own voice for the Connally line (0:00–0:08) |
| E076 | 6:16–6:21 | quote card | Nixon on camera; his voice starts at 6:18.6 |
| E077 | 6:21–6:27 | black "August 15, 1971 · 9:00 p.m. Eastern" card | unchanged; his line finishes over it (ends 6:26.6) |
| E078–E080 | 6:27–6:45 | quote cards | the address continuing (from 12 s after the Connally line), under the narration, no network audio |

- **Picture shape:** the 4:3 picture is kept, framed on black. It is never stretched.
- **Cache:** nothing needs deleting. Those shots re-render because their source changes.
- **To undo:** remove the file and the quote cards come back.
- **Tested 2026-12-15** with a synthetic, timestamped test tape (deleted afterwards). Every slot showed the expected tape second to within 0.03 s, and the voice played only from 6:18.6 to 6:26.6.

## Address facts, checked against Public Papers 1971 (FRASER nixcha71.pdf)

- Delivered at 9 p.m. in the Oval Office and broadcast live on radio and television.
- All four on-screen quotes (gold window, price and wage freeze, 10% import surcharge, the dollar as "a pillar of monetary stability") are verbatim.
