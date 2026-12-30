# Editing the English translation

Follow the [build steps](../README.md#translate-it) to extract your own disc. The source catalog in work/source/records.json is local. Match its IDs to the English file. Never commit the extracted Japanese script.

1. Check meaning against the source and the surrounding pages. Verify who is speaking, the target of each command and any battle condition.
2. Edit for clarity and voice. The Summoner speaks gently to her mother. The Necromancer is blunt and independent. The Warlock addresses Gaia as a teacher before revealing their family tie. Justice speaks formally. The Shadow Master's human host sounds uncertain and the mask imperious. Fortuner is wry until her last vision.
3. Proofread the final text. Preserve paragraph breaks marked by a vertical bar. The repeated phrase across the page break in Justice's ending appears once in English.
4. Use ASCII for English entries. Check short names in the actual HUD. Weapon names can stop at a space or after eight characters. Inspect the Evolution list separately from the detail panel.
5. Run the English export, build and readback commands in the README. Compare rendered text with the game, including the last line of scrolling profiles. Review the staged diff before committing.

The [debugging guide](debug_tools.md) covers record searches and emulator controls. Record the build version and testing limits in the [changelog](CHANGELOG.md).
