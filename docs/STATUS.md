# Lantern Sea: build status

This file tracks what works, what is still being built, and the known weaknesses
that reviewers should look at. It is a work in progress, not a final report.

## Exit criteria (the game is done only when all hold)
- Completable from New Game to the credits in the emulator, with no softlocks.
- Multi-hour: 8-15 hours for a first playthrough.
- Every area has its own art and music; no placeholder assets or text remain.
- Save/load works in bsnes (accuracy core) as well as snes9x.
- Independent review rounds (play, art, music, story, balance, bugs) find only minor nits.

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

## Chapter 2: the Dry Flats and Port Gallow (first pass, built Dec 13)
- Three new tilesets: `seabed` (cracked mud, wet sand, salt pans, the shell-grit
  Varrin trail with no encounters, island plateaus with two-cell tide-line
  cliffs and Gull Cave's mouth, tide pools, the Mawline trench, kelp beds,
  coral, spires, a fishing smack, a whale's ribcage, a dead lantern buoy, the
  Halvard on her side), `port` (granite quays with tide-stained faces, rings
  and ladders, paving and cobbles, brick-and-tar warehouses, whitewashed houses
  with ochre pantiles, the inn and chandlery with signboards, the
  harbourmaster's tower with its stopped clock, market stalls, the Admiralty
  notice board, a beached brig, Osk's boat the Gristle) and `wreck` (listing
  deck planks, hull mass with bulkhead faces, breaches pouring sand, portholes,
  bilge water, holes in the deck, the cargo boom, light shafts, stamped crates).
- Maps: `flats` (80x56), `gallow` (48x38, save allowed) with `gallow_inn`,
  `gallow_shop`, `gallow_office`, `gristle`; `wreck_1`, `wreck_2` (dark, capstan
  swings the boom across a hole), `wreck_hold` (dark, boss). Leaving Gull Cave
  now walks out onto the flats.
- Story: first sight of the sea floor; the Admiralty lamp notice and an unnamed
  lieutenant (Tamsin's cameo); Durrow sends Mira to Osk; Osk joins to find Teo;
  the fouled-anchor crates; the Bilge Queen; Teo carried back; Osk admits his
  clan once sank cargo with that stamp; the Varrin stepping stones over the
  Mawline. Crossing east walks on to the Sunken Abbey (Chapter 3).
- Party joins: companions join at a set level (`JOIN_LEVEL` in gamedata.py:
  Osk 6), fully healed.
- Enemies hand-composed (tools/art/painted_ch2.py): Mudskipper, Sand Ray, Ship
  Rat, Sea Louse, Barnacle Lurker, the Bilge Queen coiled round the mast stump;
  Flats Crab, Skua, Stranded Eel and Dune Slime are recolours of Chapter 1
  drawings. New `hold` battle backdrop (ribs sweeping across a listing hull,
  stamped crates, a light shaft from a breach). Flats use the old `flats`
  backdrop.
- Songs: flats (D dorian 3/4: flute over guitar), port (D major 6/8 shanty:
  reed, pizzicato, snare), wreck (C minor: cello drone, creeping strings,
  timpani heartbeat, dripping bells). New SFX `rumble`.
- Lantern shrines (heal + save) in the Halvard: the breach room and before the hold.
- `tools/emu/play_ch2.py` continues from the end of Chapter 1 (state saved by
  play_ch1.py) and plays to the end of Chapter 2. Last run: L6 -> L10, 29
  fights, 5 inn rests, Bilge Queen beaten at L9/L9, Mawline crossed.
- Balance (balance.py + the playthrough): flats are survivable solo at L6 on
  the trail and comfortable for two at L7; the Halvard at L8-9; Bilge Queen
  86% at L7 and 96% at L8 for two (simulator, no Mend).

## Chapter 3: the Sunken Abbey (first pass, built Dec 13)
- New tileset `abbey` (tools/art/ts_abbey.py): limestone flags with puddles,
  silt drifts, the cloister's dead sea-grass, belfry boards, the red nave
  runner; stone mass with two-cell faces carrying lancet glass (blue, red,
  green), round arches (doors), the Lady of the Tides in niches, plaques, a
  rose window and the chained great doors; slate roofs, an eave course, ashlar
  facade and the belfry spire for the court; pillars, pews, altar, lectern,
  candlestands (lit and capped), tombs, urns, skulls, a holy-water stoup, the
  Admiralty snuffer racks, three bells (Mother, Sister, Daughter), bell ropes,
  Tidewife tents, camp fire, brazier, drying racks, shell totems. Glass sits in
  stone faces via `pal_fix` (each 8x8 block moved into one palette).
- Maps (tools/maps/ch3.py): `abbey_court` (the Tidewife camp, save allowed),
  `abbey_cloister`, `abbey_nave`, `abbey_belfry`, `abbey_crypt` (dark). The
  interiors are `encall`.
- Story (assets/scripts/ch3.evt): Mother Sallow and the Tidewives welcome the
  dry sea; Sister Wren (from Brindle) says Hob came with the Abbess; the
  chained doors carry the fouled-anchor lock; the Abbess's daybook (Admiralty
  crates in the crypt, the bells answer the Clock); entranced acolytes in the
  nave; the Tide Hymn on the lectern gives the bell order; ringing Mother,
  Daughter, Sister drains the crypt (a wrong order clashes and wakes a fight);
  the snuffer store with the Admiralty seal; the Bellwraith; the Abbess's
  dying words ("Veil remembers what the bells forgot", Hob went on through
  the sea-gate to Veil); back in the court Osk commits to the journey and Wren
  sends them up the pilgrim road to Veil (Chapter 4). Sister Wren offers the
  road again later. Hob's own lamps are the heal/save shrines.
- Enemies hand-composed (tools/art/painted_ch3.py): Acolyte, Bell Imp, Drowned
  Monk, Barnacle Knight, the Bellwraith wearing the great bell; Abbey Rat and
  Abbey Jelly are recolours. Enemy pictures now spill into banks `$A6-A7`.
- Songs: camp (G mixolydian 6/8 lullaby: flute, harp, pad, hand drum), abbey
  (D minor 3/4: choir hymn over organ, cello, a tolling bell), crypt (very slow
  D minor: distant choir, cello, timpani heartbeat, dripping bell). New SFX
  `bell`. New shop `abbey` (Tidewife trader).
- `tools/emu/play_ch3.py` (shared helpers in `tools/emu/playkit.py`) continues
  from the end of Chapter 2. Last run: L10 -> L14, 28 fights, Bellwraith beaten
  at L13 with Osk on 9 HP and no tonics left; about 10 min of scripted play.
- Balance: abbey groups 66-86% HP left per fight for two at L11 (simulator);
  Bellwraith about 80% at L13 with 4 tonics (simulator).

## Chapter 4: Veil and the Archive Tower (first pass, built Dec 13)
- New tileset `veil` (tools/art/ts_veil.py): pale setts, checkered marble with
  gold inlay, parquet and a blue reading-room carpet; lawns with gravel edges;
  the dry canals (mud bed, last puddles, pale stone kerbs) and their bridges;
  marble mass with two-cell faces carrying sash windows (dark, lit, ivied),
  panelled doors, a shop door with a hanging sign, archways, Academy banners,
  brass plaques, the studded Academy gate, star charts; inside the tower the
  faces are mahogany bookcases (three kinds, one with a rolling ladder),
  catalogue drawers and the Index Engine's gear works (some glowing); slate
  roofs with ridges, dormers (dark and lit), chimneys and dentilled eaves; the
  Academy's gilded dome; street lamps, lime trees, the fountain, the First
  Archivist's statue, market stalls, benches, planters, a wanted board, a
  signpost, bollards; reading tables, chairs, desks, lamps (lit and dark),
  globes, book carts and piles, scattered pages, ink spills, gear piles, an
  iron grille, the orrery and the chained ledger of the Index.
- Maps (tools/maps/ch4.py): `veil` (48x46, save allowed: the Academy front,
  the Lantern Square, Canal Street, the south terraces, the Sea Lane, the sea
  wall and the quay steps down to the pilgrim road), `veil_inn` (the
  Lamplighter's Rest), `veil_study` (Solenne), `archive_1` the Stacks,
  `archive_2` the Reading Room, `archive_3` the Orrery Gallery, `archive_top`
  the Index (dark). Archive floors are `encall`.
- Story (assets/scripts/ch4.evt): arrival by the pilgrim road; Pell runs into
  the party with his rescued pages and the Proctors' whistles (hide him: the
  choice repeats until yes); the Proctor at the inn door, Osk's fleas, Pell
  explains (marines took Hob from the Academy steps; the lanterns wind the
  Clock) and joins; the wanted poster; Solenne's garden door; Solenne (the
  Index Engine has "filed" two Proctors; Ambry burns books on Admiralty
  orders) gives the Archive Pass; Proctor-General Ambry in the Stacks (Hob is
  at Fort Corvane); the Reading Room lamps lit in the order of the day (east,
  south, west, north; a wrong lamp puts them all out and wakes brass owls)
  open the grille; the catalogue chain points to the fourth case from the
  west (the Moon), which swings open; the Index Engine; the Codex (the Warden
  is wound by five lanterns and, unwound, will feed on living light) and
  Corvane's dispatch; Solenne's farewell and a temporary "End of Chapter 4".
- Pell joins at level 14 (`JOIN_LEVEL`; Tamsin moved to 18) with an Ash Rod and
  a Scholar Robe. Shops `veil` (apothecary stall) and `veil_arms` (outfitter).
- Enemies hand-composed (tools/art/painted_ch4.py): Inkling, Book Moth,
  Proctor, Brass Owl (a key in its back), Folio Golem (a reading lamp in its
  chest), the Index Engine (a cabinet of drawers with an open chest of gears
  and a lamp-glass eye); Proctor-General Ambry is a crimson recolour of the
  Proctor. Ambry's fight is a three-body boss formation.
- Songs: veil (F major waltz: reed over harp arpeggios, pizzicato, strings,
  marimba answers in the minor section), archive (A minor: ticking marimba
  ostinato, woodblock, string bed, a flute that loses its place, cello).
- New sprite palettes: Proctors (slate greatcoats) and Solenne (white hair,
  green robe); Mother Sallow got her grey hood (palette 14). New `crypt`
  battle backdrop (candle-dark vault with burial niches) for the crypt.
- `tools/emu/play_ch4.py` continues from the end of Chapter 3 (Pell has just
  joined). Last run: L14 -> L19, 31 fights, Ambry beaten at L14 (Mira went
  down), puzzles solved, Index Engine beaten at L19 with no tonics left; about
  3.4 min of scripted play (text skipped).

## Not started
- Chapters 5-8 (maps, tilesets, scripts and music).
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
- Field bodies: adult, child (shorter, big head), broad and stooped builds with
  beards, coats, aprons, shawls, canes; 14 sprite palettes picked per map (Hob,
  Rhee, Corvane, elders, sailors, children get their own); 32x32 menu portraits.
- Lighting with colour math: Gull Cave floors 2-3 are dark with a flickering
  lantern circle around Mira (HDMA window on WH0/WH1 + subtractive fixed
  colour); the prologue is tinted to night (per-channel fixed colour).
- Battle menus in the variable-width font (round 2 m8): the command box has
  9-px rows with a cursor glyph and room below "Run"; the arts and item lists
  show 5 rows with right-aligned LP costs and counts. Cursor moves repaint
  without waiting for vblank, so no input is lost. (The battle BG1 shadow moved
  to $7E6800: it overlapped the end of the 512-metatile table.)
- Chapter 1 enemies hand-composed (tools/art/painted_ch1.py): Shore Crab with
  an open crusher claw, Gull Raider stooping with swept wings, Brine Slime with
  a swallowed shell, Cave Bat with scalloped membranes, Glow Jelly lit from
  inside, Tide Eel rearing from a pool. 48-64 px, clean shading bands,
  selective outlines, readable eyes. Later chapters' enemies get the same
  treatment as each chapter is built (their sculpt versions are placeholders).
- Title: logo moved down 8 px, a stronger lamp beam that starts narrow at the
  lens and widens, the moon's reflection tapered (no wider than the moon at
  the horizon), the headland as three rock planes with moonlit lips and
  fissures, "Press Start" in the variable-width font with a shadow, pulsing
  instead of blinking. Title art lives in banks $84-$85.
- Game over: a 32x48 brass ship's lantern with a guttering flame lighting its
  glass; the two lines in the variable-width font, centred, gold and grey.
- Battle: a d-pad held from the field no longer moves the command cursor.
Graphics round 1 is complete except for the later chapters' enemies (each
chapter's enemies are hand-composed when that chapter is built).

## Review round 2 fixes (docs/reviews/round2-ch1.md, branch claude/project-thread-ujr9kb)
- C1: target choice survived MsgHide; `tools/emu/test_battle_target.py` heals Mira
  in a real boss fight and checks battle HP.
- C2: the drained seabed in Brindle harbour has encounters (crabs, gulls,
  slimes, L1-3); about 8 fights take Mira from level 1 to 3. Cave floor 1 has
  its own gentler group (no jellies or eels).
- M1: dialogue boxes break at sentence ends, lines inside a box are balanced,
  and the build fails if a box would hold a stranded fragment.
- M2: each cave floor has its own idea: Tide Pools (warm palette, daylight
  shafts, gull nests, a wrecked rowboat, Father's dropped oil can), Flooded
  Hall (dark; a sluice wheel on the east ledge drains the cut blocking the way
  south), The Depths (violet, dark).
- M3: the prologue is a night scene on the headland: the lamp burns gold, turns
  blue, lightning flashes, and it goes out. The journal has its own sprite.
- M4: script pass: Hob's note no longer knows other lamps died; the blue flame is
  foreshadowed for five nights; the crates were toppled by the thrum; the inn is
  free for Mira; Mira fears the worst at the journal, then finds the claw tip
  Father pried off; the journal adds the iron cap stamped with a fouled anchor.
- M5: boss theme is 32 bars with four sections (~58 s); village and home gained
  16-bar B sections; the MML compiler fails if channels drift apart.
- M6: game over offers Try Again (restart at the entrance of the current map
  with the state from when you entered, healed), Continue (skipped without a
  save) and To Title. The lighthouse storeroom has a keepers' shrine (heal+save).
- M7: Wynn stands aside for good once Mira has the note. M8: reach.py only
  accepts chests from an adjacent cell.
- Minors: banked hearth, Ada and Nell have their own bodies, no sea in the
  drained harbour, Mira wakes in bed, battle messages read "Mira: Tonic".
- `tools/emu/play_ch1.py`: New Game to the end of the chapter at normal settings
  (level 1, no overrides). The scripted player uses Glimmer/Mend/Tonics, rests
  at the inn and shrines and retreats when hurt. Last run: 28 fights, seabed
  L1->3 in 9 fights, floor 1 to L4, sluice solved, Hermit King beaten at L5
  (ends L6), journal read, cave mouth reached. Fight-only play cannot clear the
  cave at L3-4 (matches the reviewer's A-mash result): Arts are needed.
- Balance changes from real play: Cave Bat attack 0.85x and Screech 1 in 7,
  Brine Slime attack 0.8x, Bubble Jet power 22, Tide Eel 1.0x HP/attack. The
  floor 2 shrine moved to the hub (it sat behind the sluice puzzle) and floor 3
  has a shrine at the top and one before the den.

## Osk as Varrin wolf-folk (design change, DESIGN.md section 3)
- Field sheet: wolf head (pointed ears, pale muzzle, amber eyes) and a grey
  tail with a pale tip in all three facings (tools/art/chars.py wolf_head,
  wolf_tail; `head='wolf'` in a sheet spec). Palette 1 is now his fur palette.
- Battle frames (and so the menu portrait): wolf head, ears flat in hurt/KO,
  tail lashes up on strike and victory, tucks when hurt or weak.
- Not seen in the emulator yet: Osk joins in chapter 2. Preview images only.
- Credits rule recorded in DESIGN.md 6b (entirely AI-generated, Claude first,
  no human named); applies when the credits roll is built.

## Known weaknesses
- Chapter 4 first pass, not yet reviewed: Veil's roofscape is large and plain
  in the corners; the gallery and the Index are sparse; the reading tables are
  one cell; the Proctor and Ambry face left-ish with small faces; the sea road
  between the abbey and Veil is only a warp (no map); songs checked by
  compile only.
- Length: the scripted run of Chapters 1-4 is about 23 minutes of play with
  all text skipped. Real players read and explore, but the game is still far
  under the 8-15 hour target; later chapters and optional content must carry
  more.
- Chapter 3 first pass, not yet reviewed: bells in the belfry are small; the court is large
  for what's in it; the cloister garden is flat green; random fights can
  happen in the bell chamber after the boss; songs checked by compile only.
- Chapter 2 first pass, not yet reviewed: the flats are big and open (check
  pacing); tide pools are lobed now but still stair-stepped on the 16 px grid;
  the Bilge Queen's mast stump is flat; the Skua recolour keeps light wing
  undersides; songs checked by compile only. (Fixed in polish pass: hold
  backdrop bilge sits behind the party, Gallow cobbles are staggered setts, the
  Sand Ray is a raised-wing disc with an arched barb, island tops carry gorse,
  thrift, lichen rocks and cairns, wet sand has soft dithered edges.)
- The party walks as Mira alone on the field (no followers).
- Many enemies face the viewer instead of the party; humanoid enemies (soldiers,
  proctors) have flat, featureless faces.
- balance.py assumes full HP every fight, so it reads easier than chained real
  play; trust the emulator playthrough. Balance is simulated for Chapter 1 only. Mira is solo for the whole chapter,
  so cave fights hurt; reviewers should judge whether it feels too punishing.
- Battle command and status windows still use the fixed 8x8 font.
- The dark-cave light circle has a hard (ragged) edge: one window gives two light levels.
- The drained cut on floor 2 becomes square damp patches (no edge tiles).
- Chapter 1 songs have only been checked by compile metrics, not by ear.
- Status box rows in battle are still 8 px apart (the box has room for a header
  plus 4 rows only).
- Window gradient is screen-wide (top windows lighter than bottom ones), not per
  window.
- Enemies don't lunge when attacking (they are on BG1); they flash instead.
- The title screen's lighthouse beam is faint.
- Play time does not count during battles.
