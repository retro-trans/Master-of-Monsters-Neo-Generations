# Changelog

## 0.8.0

- First English release for Japanese Sega Saturn T-6301G V1.003. Apply the full delta to the original raw Track 01. The CUE and 13 audio tracks stay unchanged.
- Rebuilt and verified the same English track as 0.1.2. Added Retro Trans Automatic registration for the original BIN.
- Known issue. During a VS save, the preview briefly showed SCENARIO. The completed VERSUS slot loaded correctly. Campaign completion and physical hardware testing remain open.

## 0.1.2

- Translated all 15 terrain headers in the shared Movement and Terrain DEF strip. Preserved the icons and the original 16-bit image dimensions.
- Matched the Evolution list to the ICEGIGAS detail panel so the name fits within the border.
- Made the patch tool select the build recorded in docs/build.json. Verified a clean xdelta round trip and 224 changed sectors against the Japanese track.
- Rechecked map panels, editor cursor and both chart fixes after a cold boot. Saved and reloaded VS 12 and reached Red victory on turn 8.

## 0.1.1

- Corrected the load and save map palettes and the editor CURSOR spelling. Verified the change in Map, VS and Edit modes and restored an edited map from internal memory.
- Cleared VS 00 and 18. Found a name overlapping the Evolution border and untranslated chart headings during the menu review.

## 0.1.0

- Added a repeatable Mode 1 extractor, English importer, offline record viewer, coverage check and xdelta round trip.
- Translated all six opening and ending scripts, memory prompts, unit profiles, battle and system strings, and credit headings. Added a shared English glossary and short HUD names.
- Added a build-time proportional font, packed profile glyphs and English headings in 13 menu images. Corrected the opening's left scroll margin and the eight-letter weapon display.
- Added headless Ymir routes for the Summoner, chart inspection and an ordinary save and load.
- Local test build only. Hardware, complete campaigns and the other five playable routes still need playtesting.
