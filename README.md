# Master of Monsters Neo Generations — translation project

An English fan translation of the Japanese Sega Saturn game **Master of Monsters Neo Generations**. The tools support the original **T-6301G V1.003** disc.

## Contribute

Help us proofread the six story routes and test battles, menus and saves. We especially need reports from later campaign maps and real Saturn hardware.

Share feedback on [Retro Trans Discord](https://discord.gg/nZBZfTDfCP). Include the build number, your Master, the map and turn, and a screenshot or the steps that led to the problem. Please keep game files out of reports.

## Play it

**No patch has been published yet.** Test build **0.1.2** covers the six openings and endings, unit profiles, combat text, menus and storage prompts. You can build it locally from your own disc using the instructions below.

### Apply

| Supported input | Locally generated patch |
| --- | --- |
| Japanese Saturn T-6301G V1.003, original raw Track 01, 63,346,416 bytes | `Monsters-0.1.2.xdelta` |

If you built the game locally, load `work/output/Monsters-0.1.2.cue`. It already points to the English track and 13 unchanged audio tracks.

To apply a locally generated delta separately, run the following in PowerShell from the project root. Use an empty destination and the original split BIN/CUE set named in [the source manifest](docs/source.json).

```powershell
$track = 'Master of Monsters - Neo Generations (Japan) (Track 01).bin'
New-Item -ItemType Directory -Path work/output/play
Copy-Item *.cue work/output/play/
Get-ChildItem *.bin -Exclude $track | Copy-Item -Destination work/output/play/
xdelta3 -d -s $track work/output/Monsters-0.1.2.xdelta "work/output/play/$track"
Get-FileHash "work/output/play/$track" -Algorithm SHA256
```

Check the result below, then open the copied CUE. Merged images and 2,048-byte ISO files are unsupported. Keep a separate backup RAM image while testing. Compatibility with Japanese saves is unverified.

| File | SHA-256 |
| --- | --- |
| Original Track 01 | `4f77526b1da7ba01816f1d1e0792926b9e82ecc03d6fbd4ea9f189ab29589fed` |
| English Track 01 | `7872bff67e6451c5fc98838b076d58c382ab5af8e800939f1be7525c32129c35` |
| Test delta 0.1.2 | `9862394af2e2adfecfb24d8a3384063703ba53ccb7d544019a78547de4829adb` |

## Check the translation

After building, search the patched track by phrase or record ID.

```powershell
python tools/check.py "Choose your Master"
```

The inspector prints the English entry and its ID, `RESET.MES:00df4`, and renders the font tiles to `work/source/RESET.MES-00df4.png`. Compare the preview with the text in game. See the [debugging guide](docs/debug_tools.md) for review routes and display limits.

## Translate it

Install the prerequisites below and place the original CUE and 14 BIN files at the repository root. Run all commands from there.

```powershell
python tools/source.py
python tools/catalog.py
```

Edit [game.en.json](work/translation/en/game.en.json). Keep each record ID and source hash intact. Use `en` for the full translation and `short` for compact labels where present. Check names against the [glossary](work/glossary/terms.json) and follow the [editing guide](docs/editing.md).

```powershell
python tools/strip_jp.py
python tools/build.py
python tools/check.py
```

## What is here

| Path | Purpose |
| --- | --- |
| [tools](tools/) | Disc extraction, text packing, patching, verification and emulator input routes |
| [work/translation/en](work/translation/en/) | English text and compact labels |
| [work/glossary](work/glossary/) | Name and terminology reference |
| [UI labels](work/ui/labels.json) | Graphic caption positions and dimensions |
| [Coverage](docs/coverage.md) | Record counts, playtest results and remaining risks |
| [Build manifest](docs/build.json) | Track fingerprint and changed sectors |

## Using these tools

Use Windows, Python 3 with assertions enabled, Pillow 10.4.0 and Windows Arial Bold. Install Pillow with `python -m pip install Pillow==10.4.0`. Put xdelta3 on PATH for patch creation and application.

Run `python tools/build.py --dry-run` to check text fit before rebuilding. After verification, `python tools/patch.py xdelta3.exe` creates the Track 01 delta and decodes it against the original to verify an exact match.

## Do not sell this

This is a fan translation. Please do not sell the patch or bundle it with a game image. Players supply their own copy of the game.

## Credits

- **pow** — project lead
- OpenAI Codex assisted with translation, editing, tool development and emulator testing.
- The build uses Arial Bold, Python and Pillow. Patch verification uses xdelta3. Playtesting used Ymir.

## Status

Build 0.1.2 has English entries for 1,132 identified records and 52 graphic labels. The other 20 records are existing English messages or spacing. Staff names retain their original Japanese spelling. All 68 story pages received an editorial pass. Human proofreading remains open.

Testing reached the Summoner's first campaign battle and cleared VS maps 00, 18 and 12 across two builds. All seven charts, the map editor and internal save/load were exercised. Full campaigns, endings and physical hardware still need testing. See the [changelog](docs/CHANGELOG.md).
