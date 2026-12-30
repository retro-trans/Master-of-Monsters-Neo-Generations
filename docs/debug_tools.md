# Debugging the Saturn translation

Use the Japanese T-6301G V1.003 source, English build 0.1.2 and the Japanese 1.01 IPL. Ymir headless runs muted, with temporary backup RAM. The controller uses standard input for this process only. It pauses between commands. No desktop input or changes to another emulator are necessary.

## Reproduce

Run from the project root with the installed ymir-ai controller.

```powershell
$play = Join-Path $HOME '.codex\skills\ymir-ai\scripts\play.py'
$bios = Join-Path $env:APPDATA 'StrikerX3\Ymir\roms\ipl\Bios Saturn 1.01 (J) [!].bin'
$image = (Get-Item work/output/Monsters-0.1.2.cue).FullName
py -3.11 -B -u $play --bios $bios --replay tools/battle.txt $image
```

Use master.txt for the selection prompt, route.txt for the opening, battle.txt for the first map, save-load.txt for the save and reload sequence, profiles.txt for the Summoner biography or weapons.txt for the weapons chart after saving and loading. Replay one route per fresh boot. The log and frame captures go into the session directory. Use tap C to confirm, tap B to back out, tap A to open the player menu, and step 120 to let a screen settle. Use debug regs for CPU state, save before_menu for a local checkpoint and quit to detach. Never load a checkpoint across builds.

On the first map use A, Left, C to open Charts. Down once then C opens Base Stats. Select the Summoner with C and use Down to scroll her profile. From Charts choose Weapons to check eight-character attack names. A, Down, C opens the Save and Load choice. A, Right, C opens the animation options.

## Record inspection

```powershell
python tools/check.py "Choose your Master"
python tools/check.py OPEN.MES:0050e
python tools/check.py A.BIN:5c8f0
python tools/check.py "raised by Gaia"
python tools/check.py
```

Search by stable ID, source substring, English text or compact label. The inspector reads from the output BIN, expands message dictionaries and renders font tiles into work/source. Eight-pixel fields are checked as ASCII. The last command verifies sector changes, audio hashes, glyph indices, line counts, page margins and source fingerprints, then writes docs/records.json. The profile offsets in that report refer to the rebuilt file.

## Constraints

The IP header loads A.BIN at 0x06008000. The build edits its constant data only. No code, pointers or work RAM are injected. Avoid live writes to the two CPUs, backup RAM, CD buffers and VDP memory. No safe scratch location or live reload hook has been established. Use an offline rebuild and fresh boot. The controller supplies input, capture and pause directly.

The font consists of 16 by 16 one-bit tiles, two bytes per scanline. English is laid out proportionally during the build and split into tiles in KANJI.FON. Profiles use two eight-pixel characters per tile. The original renderer still advances 16 pixels. The frame at 3890 in the first story test exposed a 32-pixel left crop. OPEN and END now reserve two blank tiles and allow 256 pixels of text per line. The profile box shows three rows of up to 36 letters. The weapons chart shows eight letters even when the resource stores sixteen.

MES begins with a little-endian dictionary end offset. Index bytes start at 0x80. Literal pairs lower the first Shift JIS byte by 0x20. Page text now points into the new tile artwork. Only dictionary contents and text fields change, preserving command offsets, timing and branch targets. In the English file % separates engine rows, | separates story paragraphs, ~ separates choices, and # introduces digits overwritten by the game. Profiles use three-digit keys and CRLF delimiters. Their order and file extent stay fixed while individual records move. MONST.TBL names occupy quoted sixteen-byte fields. Its Japanese class codes and developer header remain intact for the game parser.

HUD strings use the optional short field. The engine stopped at the first embedded space during the weapons test, even within a 16-byte buffer. The builder now enforces a single uninterrupted label, followed by padding. To validate a changed label, check the actual result with tools/weapons.txt, then press C to switch to attack values.
