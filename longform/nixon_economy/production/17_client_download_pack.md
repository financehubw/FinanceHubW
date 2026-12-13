# 17 · Client download pack (items this container's network blocks)

Fetch these on an open network and drop them at the exact path, then run the resume command at the bottom. Every footage row maps to shot IDs in `15_placeholder_replacement.csv` (EDL ids `E###`). Downloads are logged automatically to `build/footage/credits.csv`.
⚠ **Direct links:** only A18 #1 and A10 have exact item pages (NARA NAID 555652, 548170). The rest are catalog searches: pick one item, check its rights line, and paste its download link into `direct_url` in `build/fetch_list.csv` (or just save the file at the target path).

## Footage and photos

| Asset | Replaces shots | What | Source URL | Format | License | Save as (under `build/`) | Backup source |
|---|---|---|---|---|---|---|---|
| A18 | E024, E041, E043, E045, E047, E072, E081, E091, E093, E096, E125, E130, E132 | Grocery shopping, Washington DC supermarket (DOCUMERICA 412-DA-13200) | https://catalog.archives.gov/id/555652 | JPG/TIFF, largest available (≥2000 px long side) | Public domain (EPA DOCUMERICA) | `footage/A18/01_supermarket_555652.jpg` | Library of Congress U.S. News coll. street/store frames (loc.gov, co=usnwr) |
| A18 | (extra frames, same shots) | More 1970s street/store frames: search DOCUMERICA 'supermarket' 'shopping' 'street' 1972-74 (add 3-5) | https://catalog.archives.gov/search?q=documerica%20supermarket | JPG/TIFF, largest available (≥2000 px long side) | Public domain (DOCUMERICA; check each) | `footage/A18/02_documerica.jpg` | Library of Congress U.S. News coll. street/store frames (loc.gov, co=usnwr) |
| A10 | E118, E119, E120 | Portland-area service station with gasoline-shortage signs, Jun 1973 | https://catalog.archives.gov/id/548170 | JPG/TIFF, largest available (≥2000 px long side) | Public domain; NARA use: Unrestricted | `footage/A10/01_gas_548170.jpg` | DocsTeach 'Odd-Even Plan Reduced Lines…' (NARA EPA photo, Feb 1974) |
| A11 | E135, E201 | NYSE trading floor (U.S. News & World Report coll.; prefer 1970s frame) | https://www.loc.gov/pictures/search/?q=stock%20exchange&co=usnwr | JPG/TIFF, largest available (≥2000 px long side) | U.S. News dedicated rights to public; check item | `footage/A11/01_nyse.jpg` | Prelinger Archives business films marked PD (archive.org) |
| A12 | E145 | 1970s office / typing pool (U.S. News & World Report coll.) | https://www.loc.gov/pictures/search/?q=office%20workers&co=usnwr | JPG/TIFF, largest available (≥2000 px long side) | As A11 | `footage/A12/01_office.jpg` | Prelinger Archives office films (PD-marked) |
| A16 | E100, E200, E218 | Federal Reserve Eccles Building exterior (HABS/LOC) | https://www.loc.gov/pictures/search/?q=Federal%20Reserve%20Board%20Building | JPG/TIFF, largest available (≥2000 px long side) | HABS = public domain | `footage/A16/01_fed.jpg` | Federal Reserve Board photo gallery (federalreserve.gov, US gov) |
| A08 | E109 | USDA grain elevator / grain export, early 1970s | https://catalog.archives.gov/search?q=grain%20elevator%201972 | JPG/TIFF, largest available (≥2000 px long side) | Public domain (USDA/NARA) | `footage/A08/01_grain.jpg` | USDA National Agricultural Library photo collection |
| A01 | E001, E064, E065, E066, E068, E069, E070 | Nixon Address to the Nation, 15 Aug 1971 (video; trim to quoted lines) | https://catalog.archives.gov/search?q=Nixon%20address%20new%20economic%20policy%201971 | MP4 H.264 ≥1280×720 (1080p preferred), original audio | Public domain (WHCA/NARA) | `footage/A01/01_address_19710815.mp4` | Nixon Library YouTube/AV page for the 15 Aug 1971 address (WHCA, PD) |
| A02 | E007, E009, E032, E059, E186 | Camp David / Marine One, Nixon White House Photo Office, 1971 | https://catalog.archives.gov/search?q=Camp%20David%201971%20Nixon | JPG/TIFF, largest available (≥2000 px long side) | Public domain (WHPO) | `footage/A02/01_campdavid.jpg` | Nixon Library photo search 'Camp David' |
| A03 | E010, E012, E165, E167 | Bretton Woods conference, Mount Washington Hotel, July 1944 | https://catalog.archives.gov/search?q=Bretton%20Woods%20conference%201944 | JPG/TIFF, largest available (≥2000 px long side) | Public domain (US gov) — avoid IMF-copyright copies | `footage/A03/01_brettonwoods.jpg` | IMF Archives photos (use only if no-© copy; else keep MAP01 graphic) |
| A05 | E035, E037 | Vietnam 1968 (DoD) and LBJ Medicare signing 1965 (LBJ Library) | https://catalog.archives.gov/search?q=Johnson%20signs%20Medicare%201965 | JPG/TIFF, largest available (≥2000 px long side) | Public domain | `footage/A05/01_lbj.jpg` | LBJ Library photo archive (PD White House photos) |
| A06 | E033, E055, E061, E062, E063, E088, E089, E140, E141, E142 | Official portraits in VO order: Connally, Burns, Shultz, McCracken, Volcker (name files 01_..05_) | https://www.federalreserve.gov/aboutthefed/bios/board/default.htm | JPG/TIFF, largest available (≥2000 px long side) | Official US gov portraits = public domain; check each credit line | `footage/A06/01_connally.jpg` | Wikimedia Commons official portraits (check each is a US-gov work) |
| THUMB | thumbnail A | Nixon official portrait, 1971 (White House/NARA) | https://commons.wikimedia.org/wiki/File:Richard_Nixon_presidential_portrait.jpg | JPG, ≥1500 px tall, head-and-shoulders | US federal work = public domain (verify on page) | `footage/thumb/nixon.jpg` | Nixon Library official photo (WHPO) |

### ⚠ A01 Nixon address (15 Aug 1971): clean source only
- **Reject** any copy with burned-in subtitles, captions, logos or watermarks. An archive.org copy carries burned-in Spanish subtitles: **do not use archive.org copies of this speech**.
- Use the White House Communications Agency (WHCA) original via the National Archives catalog (search: https://catalog.archives.gov/search?q=WHCA%20Nixon%20address%20August%2015%201971) or the Richard Nixon Presidential Library audiovisual collection (https://www.nixonlibrary.gov/audiovisual). US federal work, public domain.
- Check before you drop it in: scrub the whole clip and confirm the lower third is clean. Then save it as `build/footage/A01/01_address_19710815.mp4`.
- Affects shots E001, E064–E070. In the V2 these are all placeholder slates, so V2 contains no subtitled footage (checked 2026-12-13).

### Nixon speech clips (timings reused from the archived 17-min cut; its video is not reused)
- All 13 Nixon soundbites are listed in `build/nixon_speech_clips.csv` (NX01–NX13): reference in/out seconds, the words, and how the flagship uses each one.
- The flagship plays **NX12**, "I have directed Secretary Connally to suspend temporarily the convertibility of the dollar into gold", in both sync slots: 0:00 (shots E001) and 6:58 (E066–E067). The other 12 are alternates.
- **One download covers every clip:** the full address as one file, from a clean WHCA/NARA or Nixon Library copy (rules above), saved as `build/footage/A01/01_address_19710815.mp4`.
- The reference timings come from a copy whose picture we rejected. Line them up: find where "I have directed Secretary Connally…" starts in your clean file, then set `A01_OFFSET = that time − 582.85` (e.g. `export A01_OFFSET=-3.2`) before `assemble.py`. The editor cuts the picture at that second and lays the President's own audio under both slots. Tested with a synthetic file: it cut at 582 s, with audio only inside the slots.
- Check each line word for word against the official transcript (American Presidency Project or the Nixon Library).

Already replaced locally (no download needed): **A13** (9 shots) → MAP02 graphic, **A15** (5 shots) → MAP05 graphic, both approved free backups.

## FRED / chart data

Run `python fetch_assets.py fred` (it writes `build/data/series.json`, sets verified:true, and pulls from `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>`).

| Chart series | FRED ID | Direct CSV | Used by |
|---|---|---|---|
| CPI inflation % | CPIAUCNS | https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS | MG02/MG07 inflation charts |
| Unemployment % | UNRATE | https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATE | MG unemployment chart |
| M1 growth % | M1SL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=M1SL | MG Fed/money chart (ch.6) |
| Yen per dollar | EXJPUS | https://fred.stlouisfed.org/graph/fredgraph.csv?id=EXJPUS | MG floating-rates chart (ch.7) |
| Trade balance (merchandise, $bn) | manual (no FRED goods-only series before 1992; NETEXP includes services) | Economic Report of the President 1976, FRASER | MG trade-deficit chart; FRED fetched 2026-12-13 |
| 1971 dollar today (cents) | CPIAUCNS | https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS | closing purchasing-power card |

Not on FRED (edit `build/data/series.json` by hand, then set `verified: true`):

- **gold_stock**: US monetary gold stock, $bn at official price, 1949-71. Source: https://fraser.stlouisfed.org/title/banking-monetary-statistics-1941-1970-41 (PD/fact)
- **gold_price**: London gold price annual avg 1968-75. Source: https://www.gold.org/goldhub/data/gold-prices (Facts; cite LBMA/WGC)
- **fx_usd_share**: USD share of allocated FX reserves 1999-2024. Source: https://data.imf.org/?sk=E6A5F467-C14B-4AA8-9F6D-5A09EC4E62A4 (IMF data terms (facts; cite))

After a FRED refresh the chart shots redraw automatically (each one is keyed to the data file).

## Resume (one line, from `longform/nixon_economy/build/`)

```
export A01_OFFSET=<seconds, see A01 section> && python fetch_assets.py fred && python fetch_assets.py files && python thumbnails.py && python assemble.py --jobs 4 --name=nixon_master_final
```
Shots whose source changed re-render automatically; the original `nixon_master*.mp4` files are never overwritten.

## Rights research, 2026-12-13 (web search; downloads blocked from the cloud container)
**Download status: 0 assets downloaded.** This container's network refuses catalog.archives.gov, loc.gov, commons.wikimedia.org, nixonlibrary.gov and fred.stlouisfed.org. The National Archives' own S3 bucket (`NARAprodstorage`) refuses anonymous listing, and no exact file keys are published, so nothing was guessed or substituted. Every item below must be fetched on an open network.

| Group | Finding | Rights verdict | Action |
|---|---|---|---|
| A06 official portraits | Treasury's "official portrait" of Connally is a **1976 oil painting by Everett Kinstler**; the Treasury curator page says "All rights reserved". The Commons copy is tagged PD-USGov, but that is **not reliable for a privately painted portrait**. The same applies to painted Fed/Treasury portraits | ❌ Reject painted portraits | Use **U.S.-government photographs** instead: White House Photo Office (Nixon Library) or official Federal Reserve Board photos of Burns, Connally, Shultz, McCracken and Volcker. If none is clearly PD, use name cards (TXT) |
| A03 Bretton Woods | NARA-credited Office of War Information photos (World Bank exhibit credits OWI/NARA; IMF Archives lists a "NARA collection"). Library of Congress Detroit Publishing photo of the Mount Washington Hotel (pre-1925, PD). Bridgeman, Getty/Hulton and LIFE copies are commercial | ✅ OWI/NARA or LOC Detroit Publishing only | Get the OWI item from catalog.archives.gov; backup: LOC Detroit Publishing hotel exterior; final fallback: MAP01 graphic |
| A01 Nixon address | Full text: American Presidency Project and FRASER (Public Papers 1971). No NARA catalog video item surfaced in search. The Nixon Foundation embeds a YouTube copy (third-party upload; may carry logos) | ⚠ Speech is a federal work (PD), but **the copy must be clean** | Request/download the WHCA recording from the Nixon Library AV unit or NARA catalog. Don't use YouTube or archive.org copies. If no clean copy: keep the 2 sync slots as an audio-free quote card (TXT) with the transcript line |
| A18 / A10 DOCUMERICA | NARA 555652 (supermarket) and 548170 (Portland gas station, 1973; "Unrestricted") | ✅ PD (EPA, federal) | Download from the catalog pages. NARA notes the colours may be shifted |
| A11 / A12 LOC U.S. News & World Report | The collection's rights were dedicated to the public by the publisher; individual items can still carry restrictions | ✅ per item | Check each item's rights line |
| A16 Fed building | LOC HABS drawings/photos of the Eccles Building | ✅ HABS = PD | — |
| A02 Camp David, A05 LBJ/Vietnam, A08 grain | White House Photo Office, LBJ Library, DoD and USDA photos are federal works | ✅ PD if credited to a federal photographer | Avoid AP/UPI-credited prints held in the same archives |

### Sources for the three hand-entered figures
- **U.S. monetary gold stock, 1949–71:** Federal Reserve, *Banking and Monetary Statistics 1941–1970* (FRASER, fraser.stlouisfed.org/title/41), "Gold stock" tables; cross-check with the Treasury Bulletin.
- **Official gold price:** $35.00/oz (Gold Reserve Act 1934 → Aug 1971); $38.00 (Smithsonian Agreement, Dec 1971; Par Value Modification Act 1972); $42.22 (Feb 1973; Par Value Modification Act 1973). Primary sources are the statutes; the dossier (02) and fact table (03) already cite them. The free-market London price comes from LBMA/World Gold Council (gold.org Goldhub, annual averages).
- **USD share of allocated FX reserves:** IMF COFER (data.imf.org, "Currency Composition of Official Foreign Exchange Reserves"), annual Q4 values 1999–2024.

### FRED series (blocked here; run `python fetch_assets.py fred` on an open network)
CPIAUCNS, UNRATE, M1SL, EXJPUS. Trade is manual (see table). Direct CSVs: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>`.

## Acquisition run 2026-12-13
- What was downloaded, rights, resolution, blocked items and fallbacks: `21_asset_acquisition.csv`. Per-file credits: `build/footage/credits.csv`.
- FRED was refreshed on 2026-12-13 (CPIAUCNS, UNRATE, M1SL, EXJPUS, verified). CPI 1972 = 3.3%, so the script and docs were corrected from 3.2%.
- Manual figures in `build/data/series.json` (now verified, see fact rows M1–M3):
  - gold_stock: Federal Reserve "Banking and Monetary Statistics 1941–1970" (FRASER), plus the Treasury Bulletin for 1971.
  - gold_price: LBMA / World Gold Council annual averages (gold.org).
  - fx_usd_share: IMF COFER (data.imf.org).
- Usage class for each still is in `build/data/still_policy.csv` and `21_asset_acquisition.csv`. Manual figures were verified 2026-12-13: fact rows M1–M3.
