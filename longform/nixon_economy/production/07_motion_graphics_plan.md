# 07 · Motion graphics plan

## System
- **Fonts:** Oswald (titles, big numbers), Inter (labels), Courier Prime (documents, recreated headlines, quotes). (style-bible §2 long-form)
- **Palette:** navy `#0A1A33` ground, slate `#9FB3CC` axes/grid, white text, gold `#F2B233` = the dollar/gold series, green `#18C98B` = good/rising-is-good, red-orange `#FA5B3C` = inflation/loss. Max 2 data colors per chart.
- **Build order on every chart:** axis (0.5 s) → line draws (1.5–3 s, ease-in-out) → one callout dot + label → hold ≥3 s after the narrator says the number.
- **Source line** bottom-left on every data graphic, Inter 18 px, 70% white: "Source: BLS CPI-U, annual average".
- **Tooling (free):** the repo's Remotion/HyperFrames pipelines (`motion/`, `longform/hyperframes`) or After Effects if owned. Data CSVs are pulled from FRED at build time and stored in `longform/nixon_economy/data/`.

## Inventory
| ID | Ch | Graphic | Data (series / fact row) | Duration | Notes |
|---|---|---|---|---|---|
| MG01 | 1–2 | $35 ⇄ 1 oz token | row 3 | 6 s ×2 | Reused at the CH8 reprise |
| MG02 | 2 | Coat-check analogy (flat illustration, 3 panels) | — | 20 s | Ticket = $35, coat = 1 oz; the last panel has an empty rack |
| MG03 | 2 | Foreign dollar claims vs US gold, 1950–1971 | rows 6, 8 (Treasury Bulletin; Bordo & Eichengreen) | 12 s | Crossing point ~1960 circled |
| MG04 | 3,5,8 | CPI inflation 1960–1982 (annual) | FRED CPIAUCSL, row 11 | 4 uses, 8–12 s | Progressive reveal: to 1970, then 1972, then 1974, then 1980 |
| MG05 | 3,5 | Unemployment 1968–1976 | FRED UNRATE, row 13 | 8 s ×2 | Recession shading (NBER, row 12) |
| MG06 | 3 | US merchandise trade balance 1960–1975 | Census, row 14 | 8 s | The zero line emphasized |
| MG07 | 3 | US gold stock bars ~$25bn → ~$10bn | row 6 | 8 s | Match-cut with 3D-01 |
| MG08 | 4 | Price tags with a frost overlay; Phase I–IV timeline bar | row 20 | 10 s + 8 s | The frost is subtle, a realistic texture |
| MG09 | 4,6 | Dow: Aug 16 1971 bar; then 1971–1974 nominal + CPI-deflated | row 23, 38 | 6 s, 14 s | Real line in muted gold |
| MG10 | 7 | USD/JPY 360 → 308 → ~265 | row 24, 27; FRED EXJPUS | 8 s | Step chart |
| MG11 | 6 | Interest-rate / bond-price seesaw | — | 8 s | Explanatory, no data |
| MG12 | 6 | Tape-reel waveform + M1 growth 1970–1973 | FRED M1SL (YoY), row 39 | 12 s | Paraphrased tape caption, not a fake quote |
| MG13 | 6 | Free-market gold $35 → ~$180 (1974) → $850 (Jan 1980) | LBMA, row 41 | 10 s | Log scale toggled with an on-screen label |
| MG14 | 7 | USD share of global FX reserves | IMF COFER (1999+) | 8 s | Date range labeled clearly |
| MG15 | 8 | Purchasing power of $1 since 1971 | BLS CPI, computed at build | 8 s | A bill shrinks; the exact figure from current CPI |
| MG16 | 9 | FOR / AGAINST scales + policy scorecard table | 04 Appendix A | 40 s | One row at a time |
| MAP01 | 2 | Bretton Woods chain (currencies → $ → gold) | row 4 | 15 s | Natural Earth (PD) basemap |
| MAP02 | 3 | Germany/Japan export arrows to US ports | — | 8 s | Arrow thickness illustrative: label "illustrative" |
| MAP03 | 4 | Tariff wall + 10% | row 19 | 6 s | |
| MAP04 | 4 | 1972 Electoral College fill | row 28 | 6 s | 49 states + MA/DC unfilled |
| MAP05 | 5 | Oil routes cut; $3 → $12 | row 35 | 10 s | |
| MAP06 | 7 | Petrodollar recycling loop | row 46 | 12 s | Gulf → London/NY → Latin America |
| TXT01 | 3 | Recreated headlines (Courier Prime) | rows 15–17 | 3×3 s | Never imitate a real masthead |
| TXT02 | 4 | Connally quote card | row 26 | 5 s | Attribution + date |
| TXT03 | 8 | Definition: fiat money | — | 4 s | |
| DEF | all | Definition lower-thirds (convertibility, inflation, stagflation, trade deficit, controls, devaluation, float, fiat) | — | 3–4 s each | One template |
| LT | all | Lower thirds for people (name, role, year) | — | 3 s | |
| CH | all | Chapter cards: number + title, Oswald 900 | — | 2.5 s | Silence or a single low hit |
