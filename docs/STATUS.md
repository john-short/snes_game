# Lantern Sea: build status

This file tracks what works, what is still being built, and the known weaknesses
that reviewers should look at. It is a work in progress, not a final report.

## Working (verified in snes9x via scripted runs)
- Toolchain: 65816/SPC700 assembler (39 unit tests), BRR codec, graphics converters,
  MML music compiler, event script compiler, map compiler, data compiler.
- Sound driver with synthesized instrument set; SFX.
- Field engine: map loading, metatiles with auto-tiling, scrolling, player walking,
  NPC movement, sign and NPC dialogue, yes/no choices.
- Enemy art pipeline: 62 enemy pictures (sculpt renderer), converted to tiles.

## In progress
- Battle engine (bank $82): setup, command menus, targeting, turn order,
  damage, AI, victory, level-ups. Code written; still being brought up.

## Not started
- Battle backdrops, battle effect sprites, battle/boss/victory music.
- Field menu (items, equipment, arts, status), shops, inns, save/load to SRAM.
- Title screen, game over, ending and credits.
- All story content: 8 chapters of maps, tilesets, scripts, music.
- Length target is 8-15 hours. The design doc still says 4-6 and needs updating.

## Known weaknesses
- Village grass tile repeats in an obvious pattern.
- Many enemies face the viewer instead of the party; humanoid enemies (soldiers,
  proctors) have flat, featureless faces; the Hermit King's shell reads poorly.
- Party battle sprites reuse the field walk frames (no attack, hurt or KO poses yet).
- Balance has not been simulated yet.
