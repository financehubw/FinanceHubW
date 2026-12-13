# 14 · Nixon Shorts packaging (3 teasers → flagship)

Flagship: **The Night Nixon Broke the Dollar (1971)**, 25:32. Every Short points to it. Paste its URL in place of `[LINK]` once it's live; until then the Shorts stay unposted.
Scores are /100 against: hook in the first 2 s, specific numbers, neutral tone, a clear reason to click through to the long video.

| | (a) Gold window | (b) Wage–price freeze | (c) Pressure on the Fed |
|---|---|---|---|
| Script | `social/shorts_scripts/nixon_shock_1971.json` | `…/nixon_freeze_1971.json` | `…/nixon_burns_1972.json` |
| Render | **BLOCKED**: needs the live gold price (Yahoo Finance is refused by this container's network) | `site/media/shorts/nixon_freeze_1971.mp4` (33.4 s, free Kokoro voice) | `site/media/shorts/nixon_burns_1972.mp4` (30.1 s, free Kokoro voice) |

## (a) Dollar-to-gold conversion ends
- **Title (88):** The Night Nixon Cut the Dollar Loose From Gold
- **Description (84):** On August 15, 1971, Nixon stopped foreign governments swapping dollars for gold at $35 an ounce. The full story of what came next, and who paid for it, is in our 25-minute documentary: [LINK]
- **Hashtags (80):** #Nixon #GoldStandard #History #Economics #Shorts
- **Pinned comment (82):** Was closing the gold window a rescue or a mistake? We look at both sides in the full documentary 👉 [LINK]
- **End screen / last card (85):** "FULL STORY ↓ The Night Nixon Broke the Dollar"
- **CTA (84):** "Watch the full 25-minute story: link above."

## (b) Wage and price freeze
- **Title (87):** When Nixon Froze Every Price in America
- **Description (83):** In 1971 the U.S. froze wages and prices for 90 days. Inflation dipped, then hit about 11% in 1974. How it happened, step by step: [LINK]
- **Hashtags (78):** #Nixon #Inflation #PriceControls #History #Shorts
- **Pinned comment (81):** Would a price freeze work today? Here's what happened the last time America tried one 👉 [LINK]
- **End screen (84):** "FULL STORY ↓ The Night Nixon Broke the Dollar"
- **CTA (83):** "The full story is in the documentary linked above."

## (c) Pressure on the Fed
- **Title (86):** The President Who Leaned on the Fed Before an Election
- **Description (84):** White House tapes record Nixon pressing Fed Chair Arthur Burns for easier money before 1972. Historians still debate how much it mattered. Full documentary: [LINK]
- **Hashtags (79):** #Nixon #FederalReserve #Inflation #History #Shorts
- **Pinned comment (82):** Should presidents have any say over interest rates? The full documentary looks at the 1972 case 👉 [LINK]
- **End screen (84):** "FULL STORY ↓ The Night Nixon Broke the Dollar"
- **CTA (83):** "See the whole story in the linked documentary."

## Before posting (owner's yes required)
- Swap `[LINK]` for the flagship URL, and set the Short's "Related video" to the flagship.
- Re-render (b) and (c) with the final voice if it changes from Kokoro.
- Render (a) on a machine that can reach Yahoo Finance: `python social/shorts_factory.py nixon_shock_1971`. It fills in today's gold price.
- Fill each script's `related_long_video.youtube_id`.
