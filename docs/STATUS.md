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
- Chapter 1, Brindle Isle (about 45-75 min): prologue, Mira's house, the village
  (48x40, inn, shop, chapel, two houses, harbour), the dead lighthouse (3 floors),
  Gull Cave (3 floors, lantern shrine with heal + save, random encounters) and the
  Hermit King's den (boss, Hob's Journal). Songs: village, home, lighthouse, cave.
  Played start to the cave mouth in snes9x with tools/emu/nav.py; the boss was
  checked with a test build (LS_LEVEL) and balanced with tools/data/balance.py.

## Not started
- Chapters 2-8 (maps, tilesets, scripts and music). Leaving Gull Cave shows a
  temporary "End of Chapter 1" line until the world map exists.
- Ending and credits.

## Testing tools
- `LS_START=map,x,y,dir python3 tools/build.py` starts a new game anywhere;
  `LS_LEVEL=n` starts every character at level n. Both are for test builds only:
  a plain build starts at the prologue at level 1.
- `tools/maps/reach.py` (run by the build) fails the build when a warp, trigger,
  chest, sign or NPC cannot be reached from where the player enters a map.
- `tools/data/balance.py` simulates battles with the ROM's formulas (win rate, HP
  left, rounds, tonics) per encounter group and level; `--attack-only` matches
  A-mashing. Chapter 1 targets: Brindle at L1-3, Gull Cave at L3-5 (each fight
  costs a solo Mira 25-50% HP), Hermit King at L4-5 (97-100% with Mend/tonics,
  about 12-14 rounds; A-mashing without healing loses).
- `tools/emu/nav.py`: BFS walker for scripted playtests (goto, talk, finish).

## Testing hooks (test village; no longer reachable from New Game)
- Random encounters: the tall-grass patch west of the start (rows 12-13) uses the
  `brindle` encounter group; a battle starts every 12-31 steps on it. To force one
  from a script, write `enc_counter` = 1 before a step.
- Scripted battle: the sparring partner one tile south-east of the start (21,11)
  starts the crab + gull fight. The elder (shop), child (inn + battle) and sign
  (save) are the other hooks.
- Party poses can be checked in `build/battle_party_preview.png` (all 4 x 10 frames).

## Review round 1 fixes (docs/reviews/round1-core.md)
- C1: target cursor now points at the enemy's middle (and at allies), the command
  cursor is hidden while choosing, and the target's name shows in the message bar.
- M1: losing goes straight from the battle fade to the game-over screen.
- M2: new 32x32 battle sprites for the four heroes (idle, ready, wind-up, strike,
  cast, hurt, KO, victory, guard, kneeling at low HP), formation moved onto the
  sand with wider spacing; the active member shows the ready pose and a marker.
- M3: gold HP/LP headers, active member's name in gold with an arrow, "48/48"
  without the gap, left box hidden outside command input (ground shows through).
- M4: "<enemy> attacks!" for normal attacks, 8x12 outlined digits that bounce,
  hit members shake and flash red, HP updates on the hit, enemies flash white and
  dissolve top-down when defeated.
- M5: HDMA window gradient (all BG3 windows), 16 px rows in item/arts/equip/shop
  lists, brighter grey for unavailable entries, "No items." style empty lists,
  blank row between shop description and owned count.
- M6: continue arrow shows from the first frame (3/4 duty blink). The leading
  space after a page break was not reproducible in the current build (the string
  data has no leading space); story scripts break pages by hand with `\p`.
- Minors: inn messages fit, "Everyone is well rested." (no charge) and
  "HP and LP fully restored." after a rest; title menu moved off the moon's
  reflection, "Press Start" single-spaced, brighter grey; intro text "X appears!",
  "X and Y appear!" or "Enemies appear!"; mosaic battle transition; level-up shows
  stat gains; Run is one party-wide attempt; game-over screen has a guttering
  lantern; calmer grass and a real well; no band under the file-select windows.

## Graphics revision round 1 (docs/reviews/graphics-r1.md), in progress
Done:
- Map compiler: overlay objects stand on the auto-tiled ground around them (no
  seams); upper terrains (forest canopy, cave ceiling); two-cell cliff/wall
  faces with cast shade at their feet; pictures (multi-cell objects); up to 512
  metatiles per map (engine keeps a second, high-byte map plane). Every map is
  rendered to build/maps_png/ on each build.
- Battle staging: enemies stand in depth rows on the floor with ground shadows
  (flyers hover over small ones); party spaced on the sand.
- Proportional font (VWF) for dialogue and battle messages; speaker name in gold
  on its own line; framed windows with brass studs; bobbing gold arrow.
- Tile animation service: palette cycles (sea waves and foam, pool shimmer,
  hearth flames, stars, lens glass, hoard glints) and tile-frame animations.
- Brindle redrawn from a new village tileset: six house kits plus chapel,
  lighthouse on a raised headland with a two-cell cliff and steps, forest
  masses, oaks and pines, bent roads and a cobbled square, harbour of wet sand
  with tide pools, stranded hulls, props and a foam-edged animated sea.
- Interiors rebuilt: three-row back walls, four wall kits (plaster/timber,
  panelling, whitewash, stone), contact shadows, long-board floors, every home
  dressed for who lives there (hearth, herbs, nets, rods, loom, bar with taps,
  shop shelves, altar, stained glass, pews), round lighthouse rooms, lamp room
  with night panes, the great lens and a brass rail.
- Gull Cave rebuilt: teal sea-cave palette, near-black ceiling mass, two-cell
  wall faces with lit lips and barnacles, soft tide pools with shimmer, sand and
  damp floor variety, driftwood, kelp, bottles and lantern junk; the Hermit
  King's hoard is a 48x32 set piece in the den.
- Hermit King hand-drawn (whelk shell with bottle, bell, cracked lantern; one
  huge crusher claw; eyestalks; jointed legs); new sea-cave and den backdrops.
Still to do in this round: field sprite bodies and named characters, menu
portraits, colour-math lighting (cave darkness, light shafts), enemy art pass
(fewer recolours, larger enemies), title/prologue/game-over polish, battle menu
font.

## Known weaknesses
- Many enemies face the viewer instead of the party; humanoid enemies (soldiers,
  proctors) have flat, featureless faces.
- Balance is simulated for Chapter 1 only. Mira is solo for the whole chapter,
  so cave fights hurt; reviewers should judge whether it feels too punishing.
- Battle command and status windows still use the fixed 8x8 font.
- Caves are not darkened yet (colour math lighting is still to come).
- Chapter 1 songs have only been checked by compile metrics, not by ear.
- Status box rows in battle are still 8 px apart (the box has room for a header
  plus 4 rows only).
- Window gradient is screen-wide (top windows lighter than bottom ones), not per
  window.
- Enemies don't lunge when attacking (they are on BG1); they flash instead.
- The title screen's lighthouse beam is faint.
- Play time does not count during battles.
