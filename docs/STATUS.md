# Lantern Sea: build status

This file tracks what works, what is still being built, and the known weaknesses
that reviewers should look at. It is a work in progress, not a final report.

## Working (verified in snes9x via scripted runs; save/load also in bsnes)
- Toolchain: 65816/SPC700 assembler (40 unit tests), BRR codec, graphics converters,
  MML music compiler, event script compiler, map compiler, data compiler.
- Sound driver with synthesized instrument set; SFX. Songs: title theme, battle,
  boss, victory, game over (plus a test song).
- Field engine: map loading, metatiles with auto-tiling, scrolling, player walking,
  NPC movement, sign and NPC dialogue, yes/no choices, random encounters.
- Battle engine: 4-member party vs up to 4 enemies, Fight/Arts/Item/Guard/Run,
  targeting, turn order, elemental weakness, status effects, enemy AI scripts,
  victory XP/gold/drops, level-ups and new arts, defeat -> game over.
- 62 enemy pictures, 13 battle backdrops, battle effect sprites.
- Field menu: party overview with portraits, Items (use on party), Arts (field
  healing), Equip with stat preview, Status, Order, Save (where the map allows).
- Save/load: 3 files in battery SRAM with checksums; file screen shows party,
  level, location and play time. Lantern-shrine "save" script command.
- Shops (buy/sell with quantity), inns.
- Title screen (dusk lighthouse art, logo, animated palette), New Game / Continue,
  game over screen with Continue.

## Not started
- Story content: 8 chapters of maps, tilesets, scripts and music (8-15 h target).
  Only a test village exists (it has temporary test hooks: shop, inn, save, battle).
- Ending and credits.

## Known weaknesses
- Village grass tile repeats in an obvious pattern.
- Many enemies face the viewer instead of the party; humanoid enemies (soldiers,
  proctors) have flat, featureless faces; the Hermit King's shell reads poorly.
- Party battle sprites reuse the field walk frames (no attack, hurt or KO poses yet).
- Balance has not been simulated yet.
- Menu text rows are dense (8x8 font, rows adjacent in places).
- The title screen's lighthouse beam is faint.
- Play time does not count during battles.
