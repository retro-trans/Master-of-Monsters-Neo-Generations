# English release 0.8.0

## Source and scope

One Japanese Sega Saturn CD, T-6301G V1.003. The 828 ISO files are listed with payload offsets and sizes in files.json. Track and CUE hashes are in source.json. The source is the user's image, without an independent reference dump. Audio tracks 02 through 14 are exact copies.

## Translation coverage

The extractor identified 1,152 text records. Of those, 1,132 have English entries. The other 20 are 18 existing NOW LOADING messages, the blank END.MES page at 013d7 and a spacing field in A.BIN. The independent readback report in records.json lists each original ID, source hash, destination offset, length and output hash. Graphics are counted separately.

| Resource | English records | Content |
|---|---:|---|
| A.BIN | 746 | 344 weapons and spells, 141 units, 101 compact fields, 59 system messages, 57 items, 44 menu rows or blocks |
| MONST.TBL | 140 | Unit names for the HUD and saved data |
| UNTIKU.TBL | 140 | Scrollable biographies and monster lore |
| OPEN.MES | 35 | Six openings |
| END.MES | 33 | Six conclusions |
| START.MES | 14 | Memory and storage warnings, choices and startup |
| RESET.MES | 3 | Master selection prompts |
| STAFF.MES | 21 | Staff roles and title, with personal names retained in Japanese |

The separate graphic pass replaces 52 labels across 13 indexed images and one RGB555 strip. See work/ui/labels.json for rectangles and work/ui/tables.png for a preview.

| Story | Opening pages | Ending pages |
|---|---:|---:|
| Summoner | 5 | 6 |
| Fortuner | 3 | 4 |
| Warlock | 6 | 6 |
| Necromancer | 6 | 7 |
| Shadow Master | 8 | 6 |
| Justice | 7 | 4 |

The 68 story pages were read in sequence, checked for speaker and context, edited, and proofread. All 140 profiles were read. The lore text is condensed to fit six rows. Some weapon and unit names use short forms in the eight-letter HUD. Full names are in the glossary and English JSON. Single-letter attack attributes, unusual proper names, and the name Snoi remain provisional. The five attribute labels at A.BIN 5fac8 through 5fad8 warrant checking against combat effects.

## Remaining verification

The menu image survey covered the principal indexed tables, map and save panels, title fonts and sampled opening video frames. No dialogue was apparent in the sampled video. MAIN.256 includes an original kana glyph sheet. MONST.TBL retains parser tokens and comments. The animation DAT files, map packs, uncommon debug paths and video frames have not had an exhaustive visual review. The graphics inventory does not prove that all possible Japanese text has been found.

Hardware testing is pending. All changes remain within the original sectors and file sizes. The builder reconstructs Mode 1 EDC and both ECC products and first reproduces each original edited sector exactly. No executable instructions, disc addresses, track lengths or audio change. Reused font slots, the repacked biography offsets and save compatibility with the Japanese build are the primary risks. Use a separate backup RAM image when testing. No emulator state is needed to play.



## Playtest coverage

Build 0.1.0 passed a fresh, silent Ymir headless boot with a Japanese 1.01 IPL. Replay tools/verified.txt from frame zero. The Summoner route reached the first battle map at frame 9760. An ordinary internal save appeared as DATA00SYSRAM with SUMMONER LV01 on the load screen. Loading it returned to the map at frame 11345. The weapons chart showed RPLMACE and JUDGMENT at frame 11725. Base Stats led to the profile at frame 12425, and Down revealed its final line by frame 12745. Captures are kept locally. The opening, chart menu and animation switches were also inspected during development.

The local playtest covers the next two builds. VS 00 and 18 ended in victory on 0.1.1. VS 12 ended in victory on 0.1.2. All seven charts, the editor, settings and both map and battle storage were exercised across the run. The final build corrected all four tracked text and layout defects.

Five other openings, endings, staff roll, most profiles, later campaign events, cartridge RAM and low-space prompts remain unverified in play. No full campaign or physical Saturn test was completed. The v0.8.0 track matches the tested 0.1.2 track byte for byte. A VS save briefly showed SCENARIO while writing. The completed slot showed VERSUS and loaded correctly.
