# Lantern Sea: build status

This file tracks what works, what is still being built, and the known weaknesses
that reviewers should look at. It is a work in progress, not a final report.

## Exit criteria (the game is done only when all hold)
- Completable from New Game to the credits in the emulator, with no softlocks.
- Multi-hour: 8-15 hours for a first playthrough.
- Every area has its own art and music; no placeholder assets or text remain.
- Save/load works in bsnes (accuracy core) as well as snes9x.
- Independent review rounds (play, art, music, story, balance, bugs) find only minor nits.

## Playtest p04 battle fixes (Dec 17; ONBOARDING.md "p04")
- Victory panel and level-up cards wait for A/B (they closed on a timer as the jingle ended).
- Command memory per member for the fight: command row (not Run), Art / item, foe (`BTM_*` at `$7EA648`, battle.inc).
  Bots move list cursors with `Play.list_to(row)` (absolute rows; GOTCHAS "Testing traps").
- Target bar: foe name, level, HP and "X: Look"; Look (X/Y/Select) shows `EnemyLook` (enemy_look.py) via BtSay (r16: in a 4-line page, see below).
- Arts/items: Glimmer 30 (with the p04 room fixes); Ship Rats gnaw a Firecracker under half HP; Queen weak fire+light, HP 5.6; Barnacle
  Lurker weak light+storm; Hermit King HP 2.3 (the stronger Glimmer made him easier); Beacon/Brace: magic x3/4 on heroes;
  enemy Tidal Rush FX `tidal_e`. boss_balance --human -n 40: Queen 100% 53/16 (dev 90% 50/18), Hermit King 100% 56/39.
- Round 2: found weaknesses on the Look bar (`KNOWN` $7EA680, SRAM slot +$6FC "KN" + 128 bytes, outside the
  checksum; NewGameState clears it); armour (`resist='phys'`, bit 6: plain physical hits halved); hold L = auto
  battle (`BtAutoCommand`); Skirmish theme for fights 6+ levels under the party (`BtEasyFight`, `EASY_LV`).
- FX review r16 fixes: the target bar drops max HP, level, HP, then "X: Look" in turn until it fits 224 px (long
  names drew a blank bar; r17: keep the Look hint); the Look page is a 4-line box (name, "Weak: .. Resists: ..", two observed lines, `LOOK_BUF`,
  `SAY_TALL`) with the caption hidden; "Auto" shows in the command box while L is held (`BtAutoTag`). r17: unknown fields read "unknown", the command list is redrawn as soon as Look closes.

## Main build, Dec 15 (towers art r4 share)
- Mire fog (light.asm): the rolling fog banks are one even veil now (FogProfile flat 1); they read as full-width
  olive stripes. The lit ring is only a breath paler than the clear centre, and the thick-fog backdrop FOG_C0 is one
  soft step above it, so the three regions no longer read as hard stepped rings. The square dither patches are
  painted art (towers thread).
- Veil Lantern: the diagonal gold cables are gone from every floor (ts_tower_lantern `cables`), and the beams are
  wider (BEAM_W 4) and near-white (shafts.py BRIGHT 6). A true bright core needs a third window: the two windows
  already carry two beams per line.

## Main build, Dec 15 (coordinator asks)
- The Regulator fight reached in play drew the field's tiles and no boss when it began during the Deep Clock's tick
  (HDMA ch7 into INIDISP undid forced blank, so the battle's VRAM uploads were lost). HwPause now stops the tick
  (GOTCHAS "The Deep Clock").
- Veil Lantern floor 4 (the Four Lights) is a new layout: two crystals are lit on arrival, and the way to the last two
  runs through the mirror that lights the north-west one. Turning it costs a light, the next mirror adds nothing, and
  only the third lights the last two; the fourth mirror is already right. Flip-keep-or-undo fails in every order
  (Ch6 play r2 P2-6).

## Ch7 play + script review r2 fixes (main build share, Dec 15; milestones/ch7-play-r2/ch7-play-r2.md)
- Corvane has a second phase: formation flag `lamp` (FORMATS FormationTable). At half HP he lights the stern lamp
  (two message lines, once): weak to light from then on, +25% attack. Bot win rate 75% (20 seeds, L43); the economy
  thread owns the numbers. The battle FX thread can add a flare on the lamp message (`RULE_LIT` bit in `bt_rule`).
- Hold: the marines are Mattock and Varley, formation `drowned_watch` (own E() entries at the end of ENEMIES, the
  drowned marine art), they stand at the rim of the lantern light from the ladder's foot, and Tamsin/Osk/Pell are cast.
- Sluice: Pell's line that explained the last lever step is cut; the slabs "lift, and settle" show it.
- Staging: the party no longer stands in one column at the duel, the gun deck arrival or the mouth arrival
  (explicit cells); the sutler is hidden during the mouth arrival.
- After the camp, the steps back south to the dark Meridian say "The ladder's gone" and step you back (c7_ladder_gone).
- Dialogue and shrine items went to the story thread; the cold hearth, inboard guns and the Meridian pan to the art and
  staging threads.

## Whole-game play review r1 fixes (main build share, Dec 15; milestones/whole-game-play-r1/report.md)
- First play measured at about 13.1 h (10.3-15.0): the length criterion is met (docs/RC_CHECKLIST.md).
- Gale Rock has a shrine inside: a signal lantern on the gallery (gale_gallery 28,11, q6_gallery_lamp: heal + save) before the Roc.
- The Skerry, Gale and Mire relight scenes end by taking the party out to their isle (fadeout + warp), like the Lantern and
  the Rime: no walking every floor back down. play_ch6 / play_ch6_mire wait for the isle instead of walking.
- Map flag `early` (4096): no random fights once CH6_END is set. Gull Cave 1-3 and the den have it, so Chapter 7's walk
  back through them at L40 is quiet (gull_4 keeps its Gate fights).
- Fort Corvane's cells: the guards' brazier (fort_cells_1 20,13, f5_brazier) heals and saves, so the first fort save is no
  longer 30+ minutes in.
- CONTENT.md has the measured chapter minutes and level bands.
- Chapter 1 pacing (the review counted ~60 fights in the first hour): the six Chapter 1 enemies give twice the XP
  (enemies.py xp=2.0) and the Brindle seabed and Gull Cave 1-3 are `encrare`. play_ch1 now fights 19 times (was 57),
  meets the Hermit King at L5 and leaves at L6, with or without its levelling loops.

## Working (verified in snes9x via scripted runs; save/load also in bsnes)
- Toolchain: 65816/SPC700 assembler (40 unit tests), BRR codec, graphics converters,
  MML music compiler, event script compiler, map compiler, data compiler.
- Sound driver (two resident songs, SFX voice lending, fixed-rate vibrato, slides, noise, echo FIR) with a
  29-instrument synthesized set; 38 SFX. 31 songs plus a test song
  (`assets/audio/songs/`; key and lead table in docs/CONTENT.md): title, home, village, lighthouse, cave,
  flats, port, inn (the Gallow inn), osk (Osk's theme), wreck, camp, abbey, crypt, road (the pilgrim road),
  veil, veilinn (the Veil inn), solenne (her study), archive, sorrow, mystery (night prologue), battle, boss,
  bellwraith, victory, game over; Chapter 5: shoals (the night crossing), fort (Fort Corvane), corvane
  (the Admiral's theme, the interview), tamsin (Tamsin's leitmotif, her rescue), keeper (the Keeper's Song,
  the title melody's first full arrangement, the oubliette), argus (the Argus boss).
  Field loops run 50-116 s; the battle loop is 50 s.
  `tools/audio/song_report.py` renders and measures them (levels, brightness, width, holes, spectrograms).
- Field engine: map loading, metatiles with auto-tiling, scrolling, player walking,
  NPC movement, sign and NPC dialogue, yes/no choices, random encounters.
- Battle engine: 4-member party vs up to 4 enemies, Fight/Arts/Item/Guard/Run,
  targeting, turn order, elemental weakness, status effects, enemy AI scripts,
  victory XP/gold/drops, level-ups and new arts, defeat -> game over.
- 71 enemy pictures in the ROM (40 hand-composed, 31 sculpt placeholders for Chapters 6-8; 45 hand-composed drawings exist, 5 Chapter 5 ones wait for their enemies), 21 battle backdrops (14 painted: 3 palettes, HDMA sky, parallax; 7 old one-palette ones for Chapters 6-8), battle effect sprites.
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

## Dialogue portraits (engine, Dec 14)
- Engine in place: a page whose speaker has a portrait shows a 48x48 face at the left of the box (src/field/face.asm,
  bank `$F7`), and its text wraps beside it. Source art is PNG drop-in (`assets/portraits/`, PIPELINES "A portrait").
- **No portrait art yet.** The first painted set (procedural, then flat planes) was rejected by John (Osk read as
  wonky and heavy); a new thread is redoing the art from scratch. Until then `faces.txt` is empty and no face shows.
- Not done yet: menu portraits (main menu/status 48x48 cells), hero expressions.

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
  play_ch1.py) and plays to the end of Chapter 2. Runs vary: 24-29 fights and
  3-6 inn rests. The script still grinds near Gallow to L7 before the Halvard.
  Last run (revision 1): L6 -> L10, 26 fights, 3 inns, Bilge Queen beaten at L9.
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
  from the end of Chapter 2. Since revision 1 it does NOT grind: it walks the
  route once (every room, both optional rooms). Last run: L10 -> L15, 40
  fights, Bellwraith beaten at L14 with Mira on 83/202, Osk on 91/280.
  (Round-1 reviewer runs of the old build: 2 wins in 4 at L13.)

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
- Maps (tools/maps/ch4.py): `veil` (48x23, save allowed: the Academy front and
  the Lantern Square; Dec 14 redraw) and `veil_quay` (48x24: Canal Street, the
  south terraces, the Sea Lane, the sea wall and the quay steps down to the
  pilgrim road), `veil_inn` (the
  Lamplighter's Rest), `veil_study` (Solenne), `archive_1` the Stacks,
  `archive_2` the Reading Room, `archive_3` the Orrery Gallery, `archive_top`
  the Index (dark). Archive floors are `encall`. The Archive rooms were redrawn
  as painted round rooms (see "Archive Tower redraw").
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
- Pell joins at level 16 (`JOIN_LEVEL`; Tamsin's is 20) with an Ash Rod and
  a Scholar Robe. Shops `veil` (apothecary stall) and `veil_arms` (outfitter).
- Enemies hand-composed (tools/art/painted_ch4.py): Inkling, Book Moth,
  Proctor, Brass Owl (a key in its back), Folio Golem (a reading lamp in its
  chest), the Index Engine (a cabinet of drawers with an open chest of gears
  and a lamp-glass eye); Proctor-General Ambry is a crimson recolour of the
  Proctor. Ambry's fight is Ambry plus one Proctor (was two; trimmed after story revision 1 found it a coin flip).
- Songs: veil (F major waltz: reed over harp arpeggios, pizzicato, strings,
  marimba answers in the minor section), archive (A minor: ticking marimba
  ostinato, woodblock, string bed, a flute that loses its place, cello).
- New sprite palettes: Proctors (slate greatcoats) and Solenne (white hair,
  green robe); Mother Sallow got her grey hood (palette 14). New `crypt`
  battle backdrop (candle-dark vault with burial niches) for the crypt.
- Revision 1 (same lessons as the Ch2-3 review): the `pilgrim_road` map
  (36x72, seabed tileset, encall, group `road`) now joins the abbey's sea-gate
  to Veil's quay: a broken causeway on drowned piers, Hob's chalk-marked
  milestones (the second says "M. ACADEMY. ASK FOR S."), an old pilgrim who
  saw Hob pass, a shelter lamp, chests in a keeled barge and a whale's ribs.
  New recoloured enemies Mire Ray, Silt Louse, Pilgrim Shade, Reef Knight
  (L15-16; `hue_shift` in painted_ch4.py). Two archive side rooms:
  `archive_pulp` off the Stacks (the pulping engine, the condemnation ledger
  that lists the Keepers' Lamp Tables, a guarded fight `pulpers`, a lamp,
  Prism Staff, Starwater) and `archive_lost` off the Gallery (dark, quiet:
  Hob's short note to Mira and his Keeper Blade; since story revision 1 the
  long letter is handed over by Solenne at the end). Pell joins at L16 (Tamsin's JOIN_LEVEL moved to 20). Songs
  archive and veil have B/C sections.
- `tools/emu/play_ch4.py` continues from the end of Chapter 3 (the south end
  of the pilgrim road). It walks the road, meets Pell, and plays the archive
  with no grinding: last run L15 -> L20, 29 fights, Ambry at L16, Index Engine
  beaten at L19 with Osk on 47 HP and Pell on 9.

## Chapter 5: the Shoals and Fort Corvane (first pass, built Dec 13)
- Story per PLAN_CH5-8.md section 4, ~6,700 words in `assets/scripts/ch5.evt` (flag ledger and day ledger in its
  header). Solenne's send-off replaces the old "End of Chapter 4" line and walks the party out onto the Shoals
  (the study offers the trip again if the scene is skipped; after `CH4_END` the east half of Veil's quay steps also walks to the Shoals, script `v4_south`). Ends at the sea-gate with a temporary
  "End of Chapter 5" line (flag `CH5_END`).
- Maps (`tools/maps/ch5.py`): `shoals` (60x46, night: the Admiralty marker road on the old causeway, the
  beached cutter *Kestrel* with Tamsin's name on her rail, a whale, a halfway keeper's lamp, a picket, 4 chests)
  and 14 fort rooms painted whole by `tools/art/ts_fort.py` (the Archive approach: 3/4-view faces, rims and
  masses, cells unique only where needed, one tileset per one to three rooms in banks `$D0-$DC`): `fort_gate`,
  `fort_yard` (hub), `fort_cells_1`, `fort_kennels`, `fort_cells_2` (the oubliette), `fort_chartroom`,
  `fort_barracks`, `fort_armoury`, `fort_signal_1/2/top`, `fort_keep_1`, `fort_keep_2` (Corvane's quarters),
  `fort_seagate`. Opened doors are painted alternates (`alts`), copied in with `copytile` from hidden cells.
- Scenes: the capture at the gate (Vash takes Mira's lantern; Osk and Pell `leave`), Mira alone in the cell,
  the interview in irons (Corvane to Hob's face: the dying stars, "A dry sea can be crossed. A dark sky cannot
  be relit.", Liss's pin; Hob cuts him off), Tamsin opens the cell and confesses the flame guards and night 0
  (joins at the party's level), Osk in the kennels (silent at Tamsin; they settle it at her bunk), Pell burns the Gate page,
  the keeper's portrait (young Corvane beside a keeper of the Rime Light), Vash on the stair (Cell Key, the
  lantern back), the oubliette (Hob and Mira's first real scene: the Abbess's message, Liss Tolle, the Rime
  Light), the Argus (Hob takes the beam meant for Mira; she walks the broken beam to the turret lever), Durrow's men at the sea-gate
  (Teo talked).
- Puzzles: the signal flags (roster code in the barracks, code book in the chart room, five halyards in the
  signal tower; a wrong hoist calls a patrol and changes the code), the keep portcullis, the Cell Key grate.
- Hardware: **the Argus is a Mode 7 boss** (battle/bt_mode7.asm, art tools/art/m7_argus.py): the lens on the
  Mode 7 plane over a BGMODE split (HDMA ch1: Mode 1 for the top message band, Mode 7 to line 160, Mode 1 with the windows below),
  turning a full eased turn every 512 frames, breathing, zoom punch when it acts, three shutters whose hit
  flash and death fade come free from the enemy palette code, and a topple (spin, shrink, drop) when the lens
  dies. **The yard searchlight** (field/beam.asm): an HDMA window wedge sweeps the night yard and shows it in
  true colours; caught out of shadow (the cell north of you solid) = a patrol fight, and the sweep speeds up.
- Enemies (L20-24): Shoal Ray, Brine Louse, Coral Knight, Shoal Shark, Marine, Watch Hound, Gun Drone, Marine
  Captain, Signal Bosun; bosses Commodore Vash (L23) and the Argus (L24, with three Argus Shutters). Items:
  Argus Prism (charm), Naval Pistol and Officer Coat in the armoury.
- Test: `tools/emu/play_ch5.py` chains from ch4_end.state (now saved on the Shoals) and plays to `CH5_END`.
  Last run (review r1 fixes): Ch5 L23 -> L26, 19 fights, no grind; Tamsin patches the party up (`heal`) after
  the lever. Chain scripted play time 29.7 min (Ch5 3.8 min: fewer fights since the yard went quiet).
- Not done yet (next pass): guard sight cones in the cells and barracks (guards fight only when spoken to), Hob
  as a walking follower (he appears in scenes only), the mid-fight Hob cutscene (it plays before the Argus fight),
  party talk and camps, the 75-minute length,
  Pell's burnt-fingers weaker Spark, the optional *Kestrel* interior and side quest, an Argus turret prop on the
  yard map, Mode 7 floor under the lens.
- Shoals redraw (ch5-r2 item 2, Dec 14): own tileset `seabed_shoals` (the road set plus the Flats' slanted
  faces and rim cells, dune-coloured plateau tops, `causeway_s1/s2` edge pieces, the 8x3 `kestrel` picture, `ts.night`).
  The fort's rock and both reefs are one authored coast each (ch2.coast_rows: flat, 2:1 and 1:2 runs with
  slope_faces / rim_slopes), the causeway is one continuous 2-wide road of straight, 2:1 and 1:2 runs
  (mapkit.slope_run t='causeway'), the south-west channel has 1:2 banks (mapkit.river) with a sandbar on the
  inside of its bend, props cluster round the landmarks. Cells other code uses are constants in ch5.py:
  `KESTREL` (8,17), `KESTREL_HATCH` (11,19, the one walkable cell, for the cabin warp), `SHRINE` (44,32).
  Follow-up: the causeway is `ts_seabed.broken_slab_tex` (two courses of uneven slabs per 16 px, lifted, sunk
  and cracked, mud in opened joints) with 14 lost slabs and 12 fallen ones along the road (ch5.py); the dune tops are
  `dune_tex` (1:2 wind ripples, crest and lee at the palette's ends, so they survive the night tint).
  Open: the causeway texture still repeats every 16 px on long straight runs.

## Economy fix pass (economy review r1 P1, Dec 14; project files milestones/economy-fix/)
What changed and why: docs/ECONOMY.md.
- XP gap scale in `BtGainXp` (full XP to +2 over the formation's average enemy level, then 80/55/35/20/10%).
- Enemy levels: Archive, fort and the Veil Lantern +2, the abbey and the Shoals +1, the pilgrim road unchanged; Ch3-5 bosses unchanged.
- Shops: `kestrel` (Tamsin's sea chest, Ch5), `hask` (the smith, Ch6), `veil_late` (after IA_DONE), `gate_camp`
  (Ch7 list; the main builder places the sutler). Tier 5 and 6 gear, Deep Tonic, Sea Salve; Tide Draught 900 and
  Starwater 3,000 for sale; Keeper Blade and Prism Staff out of the Veil outfitter, Harpoon out of Gallow.
- Bug: `OpShop` lost its shop id in `TextClose`, so every shop sold Brindle's stock. Fixed (GOTCHAS).
- Unique Ch6 boss drops (Cinder Scale, Reed Ring, Aurora Staff, Rime Heart); Remedy/Lamp Oil drops cut; Storm Jar
  is storm (item element in ItemTable p2). Ch6 bosses, the Argus and Prime Lens retuned; Bell Imp kept at L9 (the
  Bell Imp pair wiped the never-shops run at 10); the Hoarfrost 900 HP (was 1,219, ~11 Mends; rime-r1).
- Chain bots shop (`Play.buy`), wear charms and cast Lighthouse; `PLAY_NOBUY=1` runs a player who never shops.
- Verified (merged with dev 5697757: buyer chain Ch1 to the end of Ch7, 305 fights, 0 lost): party levels at
  chapter ends 7 / 10 / 15 / 22 / 27 / 37 / 39 (Lantern) / 41 (Rime) / 42 (Ch7) (was 11 / 16 / 23 / 27 / 37 / 39 / 41
  through the Rime). The Bellwraith wins 20/20 seeded replays with the shopping bot (avg 40% party HP lost); gold at the Rime 11.7k for the buyer, 36k for the
  never-shops run (was 30k with nothing to buy). Boss replays from saved states (10-30 RNG seeds each, party HP
  lost): Index Engine 17%, Vash 26%, Argus 29%, Matron 23-40%, Roc 31-42%, Mire Mother 23-39%, Prime Lens 19-31%
  (before: Matron, Mire Mother and Prime Lens left the party fuller).
- Boss pass (Dec 15): more HP for the Index Engine, Vash, Argus, Roc, Mire Mother, Prime Lens and Orme; every boss
  wins 100% over 20 seeds (`boss_balance.py`), median HP left 55-86%. Raising boss attack only added random wipes
  with the healing bot, so fights got longer rather than spikier. Table in docs/ECONOMY.md "Boss tuning".
- Boss round 2 (Dec 15): `boss_balance.py --human` (heals late, few items) is the tuning policy; Bilge Queen,
  Proctor-General, Argus buffed, Warden face HP +9% (a revive op now runs between arms and face); every boss 100% over 20 seeds, most leave 38-66% HP. Gate camp
  sells a Gunner Coat for Tamsin instead of the Sea Carbine (weaker than Corvane's gift). docs/ECONOMY.md round 2.
- Open: one Rime trash fight cost the buyer 68% HP (the Rime thread owns those formations); new Arts for L36-44,
  a Rime shrine, Ch8 enemy levels 43-47, Ch7 boss gear (suggested Keeper Ring and Tidewarden), shop-screen stat
  change (UI thread).

## Deep Clock art fix r1 (Dec 14, ch8 art review r1 4/10; shots milestones/ch8-art-fix-r1/)
- The Clock's own kit (ts_clock.py, PIPELINES.md): riveted plate floors with treads, runner and cast shadows;
  machine/pipes/works walls; the machinery seen down the pit; gears with depth and turning teeth; 14 distinct
  keeper statues in the Hall; Mira's well drawn dark; palettes that darken and desaturate room by room; cycled
  conduit pulse, gear teeth and flames.
- Showcase (clockfx.asm, bank $EB, ARCHITECTURE.md "The Deep Clock"): real swinging pendulums (move `swing`: a
  32x32 bob on a rod to the top of the screen, +-36 degrees), the tick shudder (HDMA ch7), Mira's lantern draining
  the light from the wells/crown/heart (colour math, fades live), Mode 7 clock face data (m7_clock.py, lit + dark).
- Battle backdrops painted: `clock` (escapement, gear train), `clock_conduit` (pendulum shaft, used by the
  pendulum, Hall and wells groups), `heart` (the face in perspective, group `heart_quiet` for the heart map).
- Art fix r2 (review r2 6/10, milestones/ch8-art-r2): pendulum pivot fixed in the world on a bracket (L 112, 42 deg),
  tick is a brightness band (no BG2 tear), gear teeth really cycle, conduit backdrop bob moved off the party and
  greyer (S 0.26), Hall niche wall, machinery above the escapement/Hall walls, crown desaturated, dim CLK_DIM 3.
- Art fix r2b: heart face with all twelve numerals and hour bars; `heart` backdrop redrawn as the whole dial in
  perspective (numerals, ring, hands); escapement works wall 384 px with a governor and a gauge. Warden size/idle
  passed to the sprite and Ch8 build threads.
- Art fix r2c: plate floors greyed (`_grey_plates`, ground slots 2-7/13-14 of brass/ember/ember_low 45% to grey).
  Floor saturation on screen: escapement 0.17, gears 0.22, pendulum 0.14, keepers 0.20, wells 0.19, crown 0.17,
  heart 0.30 (was 0.28-0.36; STYLE_GUIDE ground budget 0.35).
- Art fix r3 (review r3 7.5/10, milestones/ch8-art-r3): `clock` backdrop floor greyed (battle floor S 0.16 vs field
  0.20-0.22), great floor wheels turn, `M7ClockGlowHdma` (floor glow behind the Warden's face; the build thread
  points HDMA ch2 at it), speed-1 pendulums swing at half rate, pivot girder, crown dims one level less, tick
  band 12/10/12, solid statue shadows, wells wall `shaft`. Open: Orla's song picture (sprite thread's redraw).
- Art r9 fixes (review 7.3, milestones/ch8-art-r9/): the Warden's face phase shows the wall on lines 0-39 when
  no message is up; the heart's lamp stands sit on the XII/III/VI/IX axes and light in the ending (three, then
  Orla's at twelve) with warm pools; the party and Orla stand beside them; Hall statues lose their shadow
  boxes (contact shadows); the escapement's west pit holds the escape wheel and anchor (won its blind A/B 3/3).
  r9 leftovers (blind A/B 3/3 each): a brass beat plate (the swing's protractor) on each pendulum ledge; the
  crown dims the full CLK_DIM level. The wells' kept lamp (a save shrine) stays lit when cold, like the crown's.
  Open: pendulum rods (an ink edge both sides tied in A/B, not shipped), sung bloom (battle FX), Mira's chair pose
  (staging).
- Art r8 fixes (review 7.2, milestones/ch8-art-r8/; blind A/B per fix, only clear winners shipped): keepers
  redrawn with their own poses and relics, clean stone ramps (the checker was the cast shadow darkening the
  stone), teal rim and verdigris; Hall far works lifted; heart lamp stands bigger and in view, 2 px numerals,
  engraved inner field; crown floor radial inlay; the Warden's arms rise from a collar with pistons and chains
  in the `heart` backdrop; the face phase wall reaches above the face, staggered. Lost the A/B and stay as in
  r7: wheel spoke cycle, escapement floor/pits, pendulum rods. Open: wells cold dim leaves bright brass.
- Art r7 fixes (review 7.0, milestones/ch8-art-r7/): the Warden's face phase has the works' wall round the face
  in the Mode 7 plane (iron panels, gear trains), the face no longer turns and its punch is a quarter; wheel
  spokes step every 7 frames with a dim trail behind the bright set; two crown-wheel pits and light bands in the
  escapement. r7 P2s: heart face redrawn (sunburst, minute track, chair halo, heavier hands, VI clear), statues
  lean, solid statue shadows, axle housings on the great wheels. Open: the Tick mosaic over the face (battle FX).
- Art r6 fixes (review 6.9, milestones/ch8-art-r6/): `clock_well` backdrop repainted as the well itself (brass
  dial rim, teal water, brass-banded wall, gears above); wheel spokes turn as four 15-degree sets with no dark
  frame; kept lamps' pools 88x44 and the lantern-down dim is cold (per-channel subtract); bob lit as metal, 2 px
  rods; floor grates, hatches and bob-path grooves in the escapement, shaft and wells corridor; the Warden's
  Mode 7 face 0.85x with a halved Tick punch, and a two-gear train behind it. The r6 "overlapping wheels" were
  two screenshots side by side on the sheet. P2s: the Hall's wall has bronze bands and wheels, bronze-bound
  plinths, relics on slabs; the Regulator's field prop is a 64x80 governor. Open: the Regulator's battle sprite
  size (sprite thread).
- Art r5 fixes (the Regulator-in-play bug, tick HDMA into battle, is the main build's fix): wells map group `well_quiet` so the
  solo fights show `clock_well` (now with the floor dial and light from above), Pell's key plate instead of chalk
  digits, a gear rim behind the Warden's face, lamp pools, Mira's well shaded. Open: heart reveal text boxes over
  the face (build thread), the Regulator field prop's size.
- Art r4 P2s: plate variants, wall-foot shadows, quieter shaft grilles, tall back-row statues, crown medallion,
  third regular backdrop `clock_well` (wells' solo fights), bolder Mode 7 numerals, grey `clock` wall band. The
  kept lamps stay lit when Mira's lantern is down (they are Orla's; OBJ palettes 0-3 take no colour math anyway).
- Art r4 fixes: shaft camera keeps each bob's arc on screen, bob floor shadows, wheel spokes turn with the rim,
  Warden glow ~0.22 luma at the floor line and `M7ClockRingHdma` gold floor ring (build thread wires ch3).
- Play r2 Hall/wells: each statue drawn to its plaque, a keeper's relic by every plinth (Edda's sou'wester, the
  Gale Rock anchor board, Tobiah's log, the Varrin oar, Liss's red mitten, the Veil books, Odile's basket, Maren's
  buoy, Pip's cap, the Colls' one lamp, Hob's fish basket, Bran's bundle, the mason's chisel at the empty plinth);
  wells 48 px and each its companion's (flooded, chalked dial lock, sealed grate, dark with an empty hook).
- Pendulums are live `swing` actors (build thread); ledge 1's bob is speed 1 (`speed 1 1` in p8_init: half rate, the
  teaching ledge; play_ch8 times it over 512 frames); BtM7Init points ch2 at `M7ClockGlowHdma` for flag 4. The Warden fight shows the painted Mode 7 face
  (`F('warden', m7='clock')`). The Hall's four memories use the hw `memory` flashback (mosaic + sepia).
- Art r10 fixes (review 7.0; blind A/B each, all won): the face phase's plane is the dark of the works (near-black
  in three value bands, two fluted iron pillars with brass bands, the face hung on two chains, a meshing gear train,
  wider/brighter floor ring R18 G11 B3); the face is the heart's dark gold, cracked crystal with a glint, thick hands,
  hub glow; the heart backdrop has the Warden's trunk (dark iron drum, red core, shoulder sockets) behind the arms;
  the finale steps the dial warmer per lit lamp (`tint warm1/2/3`), a bell `ring` on "And the Deep Clock turns",
  bottom box for Orla's lamp beat, Osk/Tamsin inside their lamps. Still open: the VI stand sits ~24 px right of VI
  (column 16 rows 23-27 are the walk to the chair).
- Art r11 fixes (review 7.3; blind A/B): the finale's lamps light one by one (alts `lit_iii`, `lit_vi`, `lit_ix`, then
  `lit4`), each with a warm step (`tint warm1-4`, R:G falling toward lantern gold, XII the biggest), the text box
  closed and the camera on the whole dial (`pan 16 18`); on the turn the minute hand jumps to XII (alt `turned`:
  `face_decal(minute=-90)`, only the cells that differ), the `ring` shear is gone. The Warden face's cracks and hub
  burn red (colours 26-28, slot 0); the face phase's gears sit on drive shafts, the chains hang from a beam, the floor
  has receding plate seams (plates transparent so the ring shows). Won: lamps 3/3, turn 3/3, caption 3/3, face 3/3.
  Arms socket collars/conduits tied 1/1/1 (not shipped). Heart alt cells: 58 of 64.
- Art r11 P2s (blind A/B): the wells' void shows the works below (`pit_deep` + `pit_lift`, `pit_stagger`: each 128 px
  band shifted and every other one mirrored, so the repeat doesn't line up), won 3/3 twice; the stone ramp (palette 4
  of `conduit`) is cooler and lighter so the Hall's statues read off the floor, won 2/3 twice. The stagger lost 1/3 in
  the gear pit, so only the wells use it. Open: plate-grid floors, frieze glyph repeat, sung (battle FX).
- Art r12 fixes: the pendulum shaft's garbled tiles (tick HDMA running through the warp) fixed by `ClockTickOff` in
  FadeOut/FieldEnterMap + HDMAEN off for the load (probe: shaft clean 1/60/600 frames after entry). Finale: Tick, Tock
  and the caption in the bottom box (XII lamp and Orla stay visible), then the turn with no box: both hands land on
  XII as one hand (`face_decal(minute=-90, hour=-90)`, alt 62/64 cells), bell + shake, held 2 s. The Warden face's
  rim is a gear's toothed ring, no winding crown. A/B: Tick 3/3, turned 2/3, caption 2/3, rim 3/3.
- Art r13 fixes (review 7.4, milestones/ch8-art-r13/): the turn moves first, the caption after. Two bell beats, each a
  short white glint (`fadewhite 2`/`whitein 10`) over the swap: alt `tick` (minute hand jumps to XI), then `turned`
  (one full-length hand at XII drawn over the XII lamp's post). DrawMetatileNow now sends 2 cells a frame (ring
  `mt_buf`; 4 overran vblank in the gear pit), so a 16-cell swap takes 8 frames, all under the glint. Orla stands at 17,15, off the XII line; the
  shake is gone (it moved the floor but not the sprites). The Warden face has a red slit-pupil eye in the hub. Orla's
  arm lines name the arms' tools (wheel, claw, hook, blade). Stand pools are 34x12. A/B: face 3/3, turned 3/3,
  turn sequence 3/3 (white glint shortened after a 1/3 loss); caption 1/3 (by design: the hands have already moved).
- Art r31 fixes (review 8.0, milestones/ch8-art-r31/; A/B milestones/ch8-art-fix-r31/ab/): no one-step seam by
  the XII lamp as the bloom ramps (2/3): BloomTab's palette 7 copies (ring bit 7) start from their dial colour's saved
  value; the closing fade takes every bright colour to amber, not just the dial's (FadeEmberPale's second pass covers
  BG colours outside BloomTab via BloomSkip, and blue drops 2 a step while over half the green): 2x sheet 3/3, 3x sheet
  1/3, brightest hand pixels hue 23-25 -> 31-36. Not changed: hour hand edge notches, Hall statue variety (the Hall
  tileset is at 1024 tiles).
- Art r32 remaining items (A/B milestones/ch8-art-fix-r32/ab/): the hour hand's edges step cleanly (2/3): each strip
  row shifts by a whole pixel and the strip rows step by exactly the strips' slope, so no jog at strip joints and no
  width wobble. Battle backdrops (all 3/3): the escapement's top third is the movement's iron frame (cross plate,
  brass-capped pillars), the anchor on a cock under the plate, the wheel whole under it, a hanging lamp as the warm
  light's source; the gear pit stands on iron grating over the pit's glow (grate_floor, a plate deck down the middle);
  the shaft/Hall/wells ledge is worn stone flags with damp teal glints (stone_floor). Not changed: the pendulum rod over
  the wall (three earlier tries lost: 4 px rod, ink edge, stop at the wall), Hall statue variety (Hall at 1024 tiles).
- Art r33 (review r32 7.9, milestones/ch8-art-r32/; A/B milestones/ch8-art-fix-r33/ab/): the closing fade keeps the
  minute hand's pale edge amber (FadeEmberPale pass 2 drops blue 2 a step while 4 blue > green, so pale colours end
  near the gold's blue/green; edge sat 0.17 -> 0.67 at the same step; 3x sheet 3/3, 1x 0/3, subtle at 1x); the minute
  tip tapers 1-2-3 px under its point (no bridge on the tip's third row) 3/3; the hour spade turns about a point 8 px
  below the hub, so at rest it stands 2 px further off the minute hand at XII (2/3). Lost: Escapement light pools with
  mottle off (1/3: the plates' tone variation read better than the pools; clock_esc has 22 tiles free with mottle).
- Art r38b/r39 (reviews r38 7.8 + r39 7.9; A/B milestones/ch8-art-fix-r39/ab/): Orla's release opens out of her
  heart: an oval colour window (`win` shape W_OVAL, battle_fx.py) grows over 24 frames and the BG1-onto-housing
  blend is only on inside it, so the housing comes up from the middle out instead of switching in one frame (3/3 at
  2x and 1x; the oval's frames run at about 30 fps, so the dissolve ends ~18 frames later; its first rows show the
  seat rail as a bright bar, noted by all 3). Battle entry: the NMI steps the fade-in (BT_AFADE) while the status rows
  render, so the text comes up with its window partway through the fade, black about 10 frames (3/3). The Keepers'
  Hall statues are warm limestone (own dressing `conduit_h`), not blue-grey (3/3 at 1x and 2x). Not done: crowded
  arms (each arm is a 4-tile column of one joined mantle; wider spacing needs 5-tile columns, about 170 more BG
  tiles, or a mantle redesign).
- Art r38 (review r38 7.8, milestones/ch8-art-r38/; A/B milestones/ch8-art-fix-r38/ab/): boss battle entry
  holds black about 8 frames, not 16 (3/3): the song starts and the status rows draw after the fade-in (BtInit
  draws only the empty window; its canvas tiles are pre-filled with the $FF blank), the fade-in starts at
  brightness 4, and the heart's burn goes bronze, not crimson. Sung verses warm the room at half strength over
  20-28 frames instead of popping (3/3); the lit lamp has a 5x5 halo one step behind its 3x3 core (3/3). Lost:
  release as a line-dither cross-fade (read as a scanline glitch, 0/3; the r37 bloom stays) and a hotter orange
  blade heat (read pinker, 0/3). Open: the status text comes in a frame after the window (all 3 judges noted it).
- Art r37 (review r37 7.8, milestones/ch8-art-r37/; A/B milestones/ch8-art-fix-r37/ab/): Orla's release blooms
  to 92% pale gold over 8 frames before the additive blend switches on (BG1-only add), so the housing comes up out
  of her light instead of popping in at half (3/3), and the afterglow fades gold, amber, red-brown, black with no
  olive (3/3); the Claw and Blade Arms die with `bd_brass` (heat tint, gilt splinters and cogs) instead of ice
  shards (3/3); the arms' mantle is lighter and warmer with plate bevels and a gilt top edge (3/3 on the retry;
  the bevels alone tied); wind-ups are bigger (wheel lift 16, claw rears higher, hook hauled up to the crane, blade
  tilted further back; 3/3 on the retry). The seat-line "band" is the housing's brass rail seen through her.
- Art r36 (review r35 7.9, milestones/ch8-art-r35/; A/B milestones/ch8-art-fix-r36/ab/): the heart fade's dark
  tail (brightness under 6) trims green above 5/8 of red (PaleT2) and drops the dial colours' blue, so the lines
  end amber-brown instead of khaki (2/3); the lamp flame core is half a step wider (amber-gold to pale gold, still
  10 frames a step), between r34's toggle and r35's static (2/3). Lost: a full step wider at 8 frames (read as a
  blink, 0/3) and green-only tail trimming (left blue, read rose-brown, 0/3).
- Art r35 (review r34 8.1, milestones/ch8-art-r34/; A/B milestones/ch8-art-fix-r35/ab/): the heart fade's tail
  is a table (FadeTailF, util.asm): 7 frames a step, 8 at brightness 2 and 1, so the last steps fade instead of
  dropping 8-2-4 to black (6/6 judge votes; an even-ease try with shorter dark steps split 2/3 each way and was not
  shipped); the lamp flame cycle's colours sit closer (amber-gold, gold, pale gold) and step every 10 frames, not 7,
  so the core breathes instead of toggling (3/3 at 4x; 2x too small to call). The right-edge white star in Orla's
  release (f13984-14040) is Mira's battle cast pose (the light in her raised hand), not a clockfx sprite.
- Art r34 (review r33 7.6, milestones/ch8-art-r33/; A/B milestones/ch8-art-fix-r34/ab/): lit lamp glass is fixed
  colours (deep orange rim P(5,14), warm gold LBR[3]); only the 3x3 flame core runs the LFL cycle, so the glass no
  longer flashes the cycle's white in the hold (3/3); the slow heart fade's three darkest steps take 3 frames, not 7
  (FadeOut), so it spends less time in muddy brown (2/3; one judge read it as a slightly quick end). The finale dark
  tile by the XII lamp is intermittent (2 of 5 played-in runs, at the bloom), next to tw_clock_heart_lit4's cells;
  staging added a settle + repeat call (their PR); not reproduced by the reviewer.
- Art r30 room nits (A/B milestones/ch8-art-fix-r30b/ab/): the Hall gets three light pools along the runner's south
  edge and a staggered pit below (3/3; plate mottle off to fit 1024 tiles, pools cost ~25 tiles each); the Crown gets
  the staggered patchwork plates and a light pool on the medallion (3/3). Not changed: pendulum rope (sprite rods,
  lost three times), Escapement one-frame wedge (not reproduced).
- Art r30 fixes (review 8.1, milestones/ch8-art-r30/; A/B milestones/ch8-art-fix-r30/ab/): the Escapement and
  Gears backdrops are redrawn apart (3/3): `clock` shows the escape wheel's saw teeth, the anchor and its pallets
  over the panel wall; `clock_gears` has no gears in the sky, only chains and weights, the great wheels turning below
  the bridge lit from the pit. The flat block right of the XII lamp head in the bloom is gone (2/3, 1 tie): the lamp
  is 1 px up, and heart tiles with 1-2 stray pixels of another palette keep their own (ts_clock.pure_tiles). Lost
  or split, not shipped: true-line patterns for the run's -22/-26 rests (0/3), warmer fade for the hand's pale edge
  (1-1-1). Not changed: room nits.
- Art r29 fixes (review 8.1, milestones/ch8-art-r29/; A/B milestones/ch8-art-fix-r29/ab/): no dark 8x8 notches
  by the XII lamp in the bloom (3/3): the lamp moved 1 px right off a dial tile, and BloomTab is generated from the
  tileset palette, so palette 7's copies of the dial colours always bloom; the run's pulse lattice ramps in (2/3, 1
  tie); the gear pit fights have their own backdrop, `clock_gears` (bridge rail, great wheels, a wheel set in the
  floor; 3/3), in bank `$FD`. Not changed: room nits (Escapement wedge, pendulum rope, Hall frieze, Crown floor).
- Art r28 fixes (review 8.0, milestones/ch8-art-r28/; A/B milestones/ch8-art-fix-r28/ab/): the first step after
  XII is one clean tick (in-between frames near XII hold, 3/3); the minute hand's white edge fades amber with the
  dial, not grey-olive (3/3). "Fade steps repeat" was 6-frame sampling of the even 7-frame steps.
- Art r27 leftovers (A/B milestones/ch8-art-fix-r27b/ab/): the dial holds back from Tock (BLOOM_TOCK 4 -> 2) so
  the bloom is the first big light (3/3); the Hall (clock_keepers) floor gets the long staggered patchwork plates
  (3/3). Lost: the same plates in the Wells (0/3). Not changed: pulse steps (1/3), pendulum rods (4 px, ink edge
  and stop-at-wall all lost or tied before).
- Art r27 fixes (review 7.9, milestones/ch8-art-r27/; A/B milestones/ch8-art-fix-r27/ab/): the run's first step
  has no thick in-between frame (beat frames near XII round to drawn leans, 3/3); the hour hand loses its navy
  edge notches (3/3); the fade's pale gold lines go amber, not khaki (FadeEmberPale: brightened 3/3, 1x split,
  khaki pixels mid-fade -65 to -80%).
- Art r26 fixes (review 7.8, milestones/ch8-art-r26/; A/B sheets milestones/ch8-art-fix-r26/ab/): the minute hand
  is one material at every lean (gold, one white lit edge; 3/3 at 3x and 2x, a toss-up at 1x) with a straight
  -22 tip; the heart's boss-entry burn closes through red to maroon, no olive ring (3/3). Lost: a grey-wall ember
  in the fade tail (0/3, the greys went olive). Open: 26 black frames at that entry are BtInit's load (backdrop
  unpack 9 f, enemies 3, status 5, music 3); the unlit wall plate by the II lamp (its CGRAM colour not found).
- Art r25 fixes (review 7.8, milestones/ch8-art-r25/; A/B sheets milestones/ch8-art-fix-r25/): the centre disc's
  turn pulse warms toward ember amber, not khaki (3/3); the fade runs 112 frames and blue drops two a time, so the
  tail stays amber-brown with no plum or grey step (3/3 at 1x and brightened). A 2 px first lean lost 0/3 (dashes).
  Then the run skips the near-vertical leans: it holds XII a beat and steps straight to -18 (RunMin), 3/3.
- Art r24 fixes (review 7.6, milestones/ch8-art-r24/; A/B sheets milestones/ch8-art-fix-r24/): hand-drawn
  near-vertical minute strips with a 4 px bridge at each jog and a symmetric point (3/3); the turn pulse eases up and
  down a step every 2 frames (3/3); the fade tail warms the dark ground and the sprites too, so nothing drifts khaki
  or grey (3/3). Breathing to the fade (HOLD_END 150) lost 1/3, not shipped.
- Art r23 fixes (review 7.7, milestones/ch8-art-r23/; A/B sheets milestones/ch8-art-fix-r23/): minute hand's white
  core down the middle so jogs shift the whole line (2/3); turn pulses dimmer and kept off the outer ring, so the
  bloom is the first full-dial light (2/3); the fade dims the whole dial together, gold -> amber -> black (3/3; the
  breath now ends before it and FadeEmber spares dark colours); the bloom's start warms through ember, not olive (3/3).
- Art r22 fixes (review 7.3, milestones/ch8-art-r22/; A/B sheets milestones/ch8-art-fix-r22/): the hold breathes
  only in the hub's glow, every 8 frames (3/3; was a whole-dial strobe); the minute hand starts 16 px out so it meets
  the hub ring at rest (3/3); true-line strips on the run's rests 0/-6/-12/-18 (2/3); the heart's boss tear burns
  crimson, not gold (3/3); beat pulses ease up in ember amber (2/3); Tick at 33 (clear of the hour stem).
  Open: sung figure spokes (sprite thread), Lens Flare whites (battle FX).
- Art r21 fixes (review 7.4, milestones/ch8-art-r21/; A/B sheets milestones/ch8-art-fix-r21/, all 3/3): the hands
  never share an axis (hour hand rests at 15, the minute hand passes it at Tock, the hour reaches XII on the last
  minute as the dial blooms; r20's slot removed, which also ends the black sheath and the first-lean kink); the beats
  stay dim and fall back so the bloom is the first big light; ~3 s hold; 96-frame fade that cools the bloom colours
  to ember brown (no olive). Open: Lens Flare white frames (battle FX), wheel arm edge/hook edge (sprite thread).
- Art r20 fixes (review 8.0 raw, milestones/ch8-art-r20/; A/B sheets milestones/ch8-art-fix-r20/): the upright
  hour hand is slotted (dark slot, peach rim) so the minute hand lies in it at Tock (A/B 3/3); each run minute steps
  the dial's light up with a bigger pulse (2/3); the end hold breathes, bands of light running out ring by ring (2/3),
  floor raised to 11 after two judges called the dim phase brown. A round glint flare lost 0/3 (the star stays).
  Open: Hook arm against the dark backdrop (sprite thread), arm deaths full white (battle FX), 1 px snap jog.
- Art r19 fixes (review 7.2, milestones/ch8-art-r19/; A/B sheets milestones/ch8-art-fix-r19/): the dial stays dark
  until Tick (lamp tint steps removed), then blooms ring by ring (8 frames apart) to amber with a near-white gold
  centre on the last minute, holds ~4 s and fades over 64 frames; near-XII tips are true-line tiles; glints only on
  Tick/Tock, on the point; heart backdrop drum under the arms' new vent (x 64). A/B: payoff 2/3, line 3/3, glint 3/3.
  A light copper hour hand lost in game (0/3) and was not shipped: two hands at 1x is still open.
- Art r18 fixes (review 7.3, milestones/ch8-art-r18/; A/B sheets milestones/ch8-art-fix-r18/): the ending pays off,
  the dial blooms gold from the hub to the rim on Tock and the run (palette lerp, HandBloom) and holds lit before the
  fade; the minute hand steps evenly near XII (true-line tiles); the r17 rim sparks (stray "+" on XII) are gone and
  the tip glint sits just past the point in gold only; the spade is wider with a bronze rim. P2: Osk's protest mark
  is "!" (the anger mark read as a stray X), no lone dark plates in the clock floors, the heart backdrop's drum
  sits over the arms' new vent (x 72). A/B: payoff 3/3, glint 3/3, line 2/3, XII 2/3.
- Art r17 fixes (review 6.9, milestones/ch8-art-r17/; A/B sheets milestones/ch8-art-fix-r17/): the minute hand is
  whole in "turns" (the lamp-box skip that cut it short is gone; the XII lamp moved 64 px right, Orla to 21,15), the
  hour hand is a maroon spade with a wide shaft so two hands read at XII, Tick and Tock share one snap with no
  overshoot, and each beat at XII sends a spark round the hour bars. A/B: XII 3/3, whole hand 3/3, beats 3/3 (second
  try, after widening the shaft and darkening the body), turn 2/3. Open: hands from the start of the finale dialogue,
  entry blacks.
- Art r16 fixes (review 7.4, milestones/ch8-art-r16/; A/B sheets milestones/ch8-art-fix-r16/): the minute hand is one
  clean line at every lean (each segment has its own slope and meets the next exactly), Tick and Tock are the same
  two-frame snap with an overshoot, the hour hand is broader and darker (maroon with bronze edges, 60% of the minute
  hand) so two hands read at XII, and on "turns" both hands go on to I (the hour hand 10 degrees) with Orla moved to
  20,15 out of their path and a held beat before the fade. A/B 3/3 on all four (beats, XII, turn, line). The final
  fade's red/olive steps are INIDISP brightness truncating very dark 5-bit colours (not a bug). Open: entry blacks.
- Art r15 fixes (review 6.9, milestones/ch8-art-r15/; shots milestones/ch8-art-fix-r15/): both heart clock hands
  are sprites all the time (clockfx `HandFrame`; the dial is painted without hands), one style throughout. Tick and
  Tock are two beats (a 9-frame move with overshoot and settle, a glint at the tip, then a hold), the hour hand moves
  on the same beats, and on "And the Deep Clock turns" (`CK_RUN`) the hands keep going a minute at a time. At XII:
  a broad dark-bronze hour wedge with an open loop, visible on both sides of a thin bright-gold minute hand that
  stops inside the chapter ring. The Crown has four cold lamp stands round the medallion. A/B: finale 2/3, hands
  at XII 3/3, Crown 3/3; warm Wells stone lost 0/3 and the tick wave on each beat read as a glitch (both dropped).
  Arms and Orla's sung form: sprite thread. Open: entry black hold, face-phase arena/wrecks, gear tiling, rod,
  ordinary-fight backdrop variant, heart corridor, Wells props.
- Art r14 fixes (review 7.0, milestones/ch8-art-r14/): the turn is seen. The minute hand is a sprite (clockfx
  `HandFrame`, flags CK_HAND/CK_TICK/CK_TOCK) that sweeps XI -> half way on Tick -> XII on Tock, 30 frames a beat,
  landing on the bell; no white-outs (so no dark dip, no unflashed Tamsin). At XII: the hour hand a short thick
  wedge, the minute hand long and thin; the XII lamp stands beside its axis (18,14). Warden face: bigger eye with a
  red bloom, tarnished dial, a dark red-lit floor with a thin gold rim (RING inner 94x9). The arms line says they
  drop into the dark. Arms renamed Wheel/Claw/Hook/Blade Arm (Orla's tools). Boss entry burn dims amber (green 5/8,
  blue 1/4). A/B: turn 2/3, face 3/3. Open: boss-entry black hold (BtInit load time), Hall, Crown, gear background
  tiling, pendulum rod, `fadewhite` leaves OBJ palettes 0-3 (Tamsin) unflashed in other scenes.
- Art r13 P2s: boss battle entries (FxTear) burn lantern gold instead of white (no grey screen) and hide the
  sprites from frame 8; the dark-map mosaic entry hides them from frame 4 (A/B 3/3). Escapement and gear pit floors
  use long staggered 64x32 plates in a three-tone patchwork (`plates` spec key; A/B 3/3 and 2/3). The Warden face's
  floor seams run full width (cut ends read as torn rows). Fixed a PR 148 bug: copying 4 cells a frame overran vblank
  in the gear pit and turned the backdrop green; now 2. Open: the pendulum rod over the lower wall (stopping the rod
  at the first wall left the bobs floating on stubs: the walls stand one cell above the bobs).

## Early-game art r1 fixes (Dec 14, milestones/early-art-fix-r1/)
- Prologue: its own tileset `headland` (ts_village.build_village(name='headland'): no houses, the night baked
  into the palettes), map flag `storm` (rain and lightning), a grass spur over open sea; the pale hill box is gone.
- Brindle's drained bay: tileset `village` lost the open sea (Brindle has none) and tpool_c; palette 5 is the
  seabed's (`BAY`): a 64-px wet-mud block (`bay64_tex`, the Flats crack network, soft damp seams) laid as
  `bay<x%4><y%4>` by ch1.bay_ground, props on it as combo metatiles `bay..+<prop>`, dull grey-blue rain
  pools on the block's 4-cell phase, a granite quay wall face (`quay_f0/f1/fl/fr`, weed fringe, tide mark),
  the pier on pilings (`pierp`), hulls with shadows, wrack instead of square kelp. Fisher Tam stands on the
  mud at 18,25 (the quay face is solid).
- Mode 7 world map: a designed pixel-art tile kit (PIPELINES world map) instead of k-means over an airbrushed
  painting; KS 136 and the camera 256 px back (1:1 at the yacht, was 2x); distance haze capped so the
  horizon is not white.
- Interiors: ts_interior styles (`STYLE`: Brindle whitewash, Gallow brick and tar, Veil plaster and arched
  windows), rugs `rug_b` (striped) and `rug_c` (medallion), a stone threshold doorway. Only Brindle's set is
  built so far; `interior_port`/`interior_veil` go into build_tilesets once tile compression frees banks.
- Veil city: roofs in three materials (ch4 `ROOF_MAT`: slate, clay pantiles `roofr*`/`eaver`, copper
  `roofc*`/`eavec`), the south terraces split into separate houses, the roofscape broken into houses of
  mixed material, the east of the square no longer mirrors the west, the dome on a drum with a lantern.
- Flats: the lone salt pan moved off the trail (12,25).
- Style r1 additions (batch 2): no dither fills (artkit.cheq, a 2-step checker band, replaces Bayer in
  ts_interior/ts_village/ts_veil and the world-map haze edge; window light is a solid patch with a checker
  rim); the prologue night is violet (tileset.storm_night_colour) on a wet-shingle shore; the abbey shafts
  fall down-right from west windows (nave: the west chapel's red window; scriptorium: the west lancet);
  abbey_up's wood (scriptorium, belfry) pulled to <0.35 saturation (ts_abbey.WOOD_CALM). Interior floors
  are painted board fields (ts_interior.board_field, 64x32, cells `fw<x%4><y%2>`/`fd..`, shade `fws..`,
  window light `fwl..`, props as combos `fw..+<prop>`), laid automatically by mapkit.floor_field in
  Map.write; props on rugs stay overlays (mapc puts the rug under them). Tolle House keeps a keeper's
  stores (oil cans, wick rope, a spare lens wheel).
- Early-art r2 follow-up (Dec 14, the 5-6 areas): room exits are a doorway with jambs, a worn sill and
  the lane outside in daylight (was a flat pale panel); Brindle boards warmer; stone floors are a painted
  flagstone field (`flag_field`, cells `fs..`, mapkit.floor_field); Brindle's roads curve (ch1.lane,
  Catmull-Rom through waypoints), the plaza is a larger ellipse with rounder cobble corners, the headland
  cliff swings round instead of a box, `clouds` on Brindle; the chapel has flagstones and a morning shaft,
  the lighthouse rooms slit-window shafts (shafts.py); Gallow's paving is one tone (wear is moss only, no
  two-tone patches) and buildings drop a shadow on the street below (`quay_sht`, `cobble_sht`); the
  Halvard's decks differ (`wreck_tar`: gun deck and cabin, tarred planks; `wreck_wet`: the flooded decks and
  hold, sodden planks fore-and-aft; painted whole since Dec 15, see below); the lantern ring's edge wobbles in 2-3 line runs
  instead of per-line jags (read as scanlines); the pilgrim causeway is a smooth curve and its props sit
  in clusters. Open: Gull Cave wet/dry floor and taller north faces; Brindle house shadows still cell
  rectangles (the village tileset is at 1013/1024 tiles); the plaza edge still steps at cell corners.
- Gull Cave floor and colours (Dec 15): floor 1 (`cave_tide`) is sea-lit teal stone, not mossy olive, so it
  sits with its `cave` battle backdrop (render warmth now equal to floors 2-3, which match it); driftwood,
  shells and bone keep their own hues. Floors 1-3 get wet and dry ground (ch1.floor_zones): painted damp
  hollows within 4 cells of water, painted dry shelves (`dry_a/b/c`, ts_cave) away from it, each with a
  one-cell floor margin so wall shapes don't change. Open: taller north faces (would cost a walkable row).
- Early-art re-check (Dec 15, in-game shots in project files milestones/early-art-fix-r1/recheck/): flagstone
  floors (chapel, lighthouse) mostly one tone (dark slabs read as holes); the lighthouse's east shaft is short
  so its foot stays on the floor; Gallow paving has few light or dark slabs (they latticed at 16 px); Halvard
  decks lose the per-tile light ramp (16-px bands) and the flooded decks' planks run fore-and-aft, so the
  lantern ring's dim band no longer reads as scanlines. Then (Dec 15): the pilgrim causeway is straight and 1:2
  runs of a 2-cell road with slanted edge pieces (mapkit.slope_run; seabed_road now has the causeway slope
  pieces), and Brindle's plaza is an octagon (clean 45-degree corners) with a one-cell worn earth rim, so
  neither steps at cell corners. Open: Gull Cave north faces.
- Early-art r4 fixes (Dec 15, review milestones/early-art-r4/): Brindle bay ground is wet blue-grey silt with
  ripple marks (ts_brindle.bay_tex, 32-px periodic; was the Flats crack block greyed), puddles of 1-3 merged lobes
  with a dark wet rim, solid contact shadows under the beached hulls, a winding deep-water bank. Pilgrim road has
  its own ground (ts_seabed ROAD_RECOLOUR: grey-olive packed earth, the crack network faded to seams, kelp ramps
  as heather), heath props instead of coral, one continuous causeway (sunk stretches break one lane only),
  stumps in short runs. Gull 2-3 use the new map flag `dim` (ambient light past the lantern, walls read).
  `clouds` dropped from Brindle and the road (blobs read as dirt). Second batch: Brindle square lamps on the
  kerb at the lane mouths + a fish seller's cart and baskets (village 1015/1024 tiles), Fisher/Weaver house
  tables on rugs mid-room, chapel shaft from the stained window, gull_4 shelves lobed, prologue spur tip runs
  off the screen. Open: Brindle tree wall (no tile budget), Gull 1 wall chunks; Halvard holds could take `dim`.
- Early-art r5 fixes (Dec 15, milestones/early-art-r5/): Brindle bay mud warm brown-grey (silt ramp) with worm
  casts, grit and sheen, ripples only on the low-water band, `pool` ramp for muddy puddles with a thin soft rim,
  hulls seated by `mudlip()` (bay 920/1024 tiles); square lamps halved; lh_base and house_b furnished mid-room.
  Gull: `dim` maps get a 50% line-dither ring between the circles; cave_deep on the sea ramp (no violet floor);
  gull_1 `no_face_stubs` opens one-cell wall faces. Pilgrim road: own ground `heath64_tex` (packed earth, grass
  fields, heather clumps with bloom, gorse, tussocks; palette 1 WET/SALT/GRIT slots are heath colours on
  seabed_road), posts as fence lines, a waymark cairn per screen. Open: Brindle grass variety, causeway kerb.
- Brindle redraw (Dec 15, early-art r3: Brindle top 6, chapel 6; "split and paint whole like Veil"): the
  village and its bay are painted at pixel level on one 48x40-cell scene (tools/art/ts_brindle.py, subclass of
  ts_veil_city.Veil with the vc_kit cutter) and cut at a new sea wall into two maps with a tileset each:
  `brindle` (48x23: woods, the headland with a rock face and its stair, the lighthouse, the cottages round a
  rounded-rectangle square of setts with a kerb, earth lanes; 1001 tiles, 449 cells) and `brindle_bay` (48x17,
  y = village y - 20: the wall's granite face, the beach with its wrack line, the stone jetty with bollards
  and the harbour bell, the pier, wet silt (the old bay64 crack block recoloured), scattered pools, four
  different boats; 815 tiles). Three stairs through the wall (x 6, 19-20, 40, row 22) are the warps both
  ways. Every door cell is where it was, so interiors, scripts and bots keep their numbers; the bay's NPCs
  moved by -20 rows, the dock `brindle` lands on the pier (brindle_bay 20,12), the memorial stone is at
  37,7 (ending: the stone is the `e8_ep_stone` sign on `ep_brindle`, which starts at the Tolle door 7,8). Tileset `village` is no longer built (ts_village still makes
  `headland`). Woods are cell-aligned masses whose straight edges carry leaf clumps in a 32-px rhythm;
  lanes are straight runs at 0, 1:2 and 90 degrees with a 16-px periodic wobble (budget: see GOTCHAS).
  Shots: project files milestones/early-art-fix-r1/brindle/ (before/, after/).
- Early-art r3 P1 (Dec 15): lightning peaks at +7 of 31 (+56 on the top screen; storm.asm StormFlash, script
  `flash`), and the script flash adds to BG1/BG2/OBJ/backdrop only, so the dialogue box (BG3) never washes
  out; the prologue spur's shore falls at 45 degrees (sea diagonal pieces), not in cell-stepped boxes.
  Room exits get a worn coir mat in the floor's own tones (the blue mat with gold bars read as a UI marker);
  flagstone floors (`flag_field`: chapel, lighthouse) are ashlar, stones of mixed widths and heights on a
  4-px grid, not brick courses.
  World map: Mode 7's off-plane character 0 is one flat colour, so the haze band between HORIZON and
  SKY_LINES (sampled with the sky matrix, one texel per column) no longer draws a comb of 1-px streaks.
- Early-art r2 P1 fixes (Dec 14): rain and lightning keep running while a script holds the field
  (ScriptFrame calls StormTick); the script `flash` is half white (COLDATA 16, was 31); the prologue's
  storm night keeps half the saturation (tower red, pine green) over a sea-green sea, with grass running
  straight to the surf (the one-cell shingle ring stacked into boxes); world map: the rim is open sea, so
  Mode 7 repeats sea past the edge (no void near Gallow), the fog covers the lines from HORIZON (the raw
  sea band at 40-48) and is strong enough that deep sea + fog meets the sky's last line (HAZE), no glints
  on deep water (grain far off). Veil city and the inns' furniture plans moved to the "Redraw Veil city"
  thread.
- Gallow's rooms are painted whole since Dec 15 (tools/art/ts_gallow_rooms.py, tilesets `gallow_rooms`: inn and
  chandlery, `gallow_rooms_b`: office and the Gristle; the plans stay in ch2.gallow_room_maps on the
  `interior_port` kit, whose furniture is stamped on the upper layer). Veil (`interior_veil`: inn, study) rooms
  have their own tilesets, rugs and window light.
- Veil city redraw (Dec 14, thread "Redraw Veil city"; early-art r2 rated it 5): the whole city is painted
  at pixel level (tools/art/vc_kit.py kit, tools/art/ts_veil_city.py textures and building parts,
  tools/art/veil_layout.py the plan) and cut at the Little Canal into two maps with a tileset each: `veil`
  (48x23: the Academy with its dome and portico, Solenne's walled garden, the roofscapes, the Lantern Square
  with the statue, lawn, dry fountain, three stalls, the inn and the bookbinder) and `veil_quay` (48x24:
  the canal and lock, Canal Street, the south houses and the copper-roofed guild hall, Sea Lane under the
  washing, the sea wall and the fish quay with its steps). Bridges at x 4, 23-24 and 43 warp between them.
  Animated pigeons, washing, chimney smoke and the fountain frog; lamp flames colour-cycle. Nine NPCs north
  (new: the bookseller, the lamplighter), six south (new: the net-mender, the child under the washing).
  The arrival scene and the Ch6 siege arrival now play on the quays (`vq_init` -> `l6_quay_init`); each map
  has its own siege props (`l6_siege_props` north, `l6_quay_props` south); the yacht docks at veil_quay
  23,21. Budget: north 1019 tiles / 428 cells, quays 990 / 427 (+12 animated cells each).
  Early-art r3 notes (r3 scored the redraw 7.5): a setts apron round the fountain with the processional
  slabs stopping at it (gate to apron, apron to bridge), rounder tree canopies (a ring of clumps), warm grey
  pier and quay stone (`ston` ramp on the parchment key), and a furnished Solenne's study (plaster and timber,
  five bookcases, desk under a wall lamp, chart table, rug). A kerb or cut corners on the apron cost 7-12
  tiles, so it is a plain cell-aligned square.
  Early-art r4 notes (r4: north 7.5, quay 6.5, rooms 7; Dec 15): standing water (`cwat` ramp, 5-bit
  safe) in a channel down the canal with wet silt either side (the boat floats; the plate-cracked mud read as
  paving), in the fountain basin, and in the harbour past the quay (silt strip under the sea wall, the fish
  quay runs on to its face as a pier); bollards on the sea-wall coping 11 cells apart (one phase of the
  22 px block bond, so one cell each) with the two boats tied off to them; the hall-to-bridge processional
  slabs are two staggered files (`axis_slabs`) instead of the slab texture cut mid-block. Waterline glints
  repeat every 16 px (a `% 7` pattern cost 14 tiles a row). Budget: north 1023 + void = 1024 (full; the
  ochre house lost a window box), quays 1022. Not done for lack of tiles: plaza variety, lower-left fill.
  Rooms: the inn's second bed is on the lower floor with a nightstand, wardrobe, trunk and Pell's cider
  barrel (Pell stands at 9,8); the study rug is 3x3 at 5,5 with no shelf, dresser, table or mat beside it.
  Early-art r5 notes (r5: north 7.5, quay 7, rooms 7.5): the sea laps the sea-wall foot (wet dark stone
  below the high-water mark, no weed band or silt bank), the canal water fills its bed wall to wall, the fish
  quay is its own 32x16 granite in stretcher bond (`quay_tex`; the shared 16 px block texture read as
  stripes), the pier's sides show in the water, the Sea Lane washing hangs on a dark rope. Quays 1006 tiles.
  North untouched (full): plaza flags still one 32 px pattern.
- The Halvard (Ch2, six decks) painted whole with the town kit (Dec 15, tools/art/ts_halvard.py, plans in
  halvard_plan.py; early-art r3 rated it 6): world-periodic planks with one tone per board length (no
  blotches), two-cell bulkheads with beam lip, strakes, ribs every 32 px, trenails and a tar line (weed and
  barnacles at the waterline on the flooded decks), bulkhead rims on side and south walls, a dark hull mass
  without stripes, organic sand drifts and bilge pools, ragged holes with splintered rims, a continuous
  dithered daylight band, round brass portholes and square lit gun ports. Props are the ts_wreck pictures.
  Budget: wreck 349, wreck_tar 273, wreck_wet 667 tiles. The boom puzzle still copies the spar cell 14,18.
  Early-art r5 (Halvard 6): wreck_2, wreck_flood and wreck_hold take the `dim` flag (walls read past the
  lantern); pool waterlines are one soft colour (a dotted shimmer ring showed outside the light); the gun
  deck's cargo lies in four tapering heaps with strays instead of one row along the wall; its deck is warm
  again (its ramp was called 'tar', and ts_brindle's later `add_ramps` 'tar' greyed it: now 'htar').
  Budget: wreck 353, wreck_tar 281, wreck_wet 528.
- The three inns have their own plans: Brindle (hearth with fireside chairs mid-wall, beds along the west
  wall, Rhee's bar in the east corner), Gallow (one long bar on the west half, hearth east, two trestles
  with benches), Veil (bookcases on the back wall, reading table, one bed in the east corner and one on the lower
  floor by the barrels, Corran's desk by the door). Veil's two rooms (inn, study) have a dressed-stone wall frame instead of the dark void box
  (ts_interior style 'veil': ashlar wall tops, lit inner lip; Dec 15). Doorways show a sill, the open door leaf and the lit street paving; the mat cell carries a
  light spill fanning in from the door.
- Gallow town redraw (Dec 15, thread "Redraw Gallow town to Veil's standard"; early-art r3 rated it 6): painted
  whole with the Veil kit (tools/art/ts_gallow_town.py, tools/art/gallow_layout.py) on its own tileset and
  split at the harbour wall: `gallow` (48x26: the high street of eight different buildings in lime, brick,
  tarred board and ashlar with plinths, eaves and cast shadows; Ropewalk Lane's steps; the sett market square
  with the pump, two stalls and the notice board; the net yard with its shed, net frame and tree; the boatyard
  terrace with a hull on trestles behind a retaining wall; the quay with the crane, bollards, lamps and a wet
  band; the top of the harbour wall) and `gallow_harbour` (48x16, painted too since early-art r4:
  tools/art/ts_gallow_harbour.py, tileset `gallow_harbour`, which replaced the old `port` tileset). Stairs x 8 and 24 join them. Quay r2 (Dec 15): two hauled-out
  rowing boats (one on a timber slipway down to the ladder), crates, barrels, a net heap, lobster pots, coils,
  an irregular tide line with wrack; the bollard gull went to pay for the tiles (1006 of 1024). The rooms
  are painted too: the inn's tarred wainscot and smoky plaster under oak posts, the chandlery's limewash
  over brick, the office's ashlar over oak panels, the Gristle's planking; window pools, hearth glow, lamp
  haloes, a coir mat in the door's daylight, woven rugs, contact shadows. Not yet reviewed.
- Gallow r4 fixes (Dec 15, early-art r4: town 6.5, harbour 6, rooms 7): no boats on the dry upper quay; warm `wset`
  setts fill the square up to the shopfronts, the quay is cool `qgr` slabs; wet setts and a drain round the pump (no
  pasted ellipse); kerbed straight-edged yards; creels on the east terrace. The harbour is painted whole: its top
  four rows are the town's quay and wall copied, then 64-px tidal mud with ripple marks, a tide channel in from the
  south edge into a pool with wet sheen and weed along its banks, the brig Merrow redrawn side-on and clear of
  the wall, a bigger Gristle (6x4, a hatch a person fits through), the launch with slim marines at hero scale,
  a rowing boat, a boat keel-up, a wreck's ribs, the capsized smack, nets/pots/coils in clusters, chains slack
  from the wall rings, gulls (853 tiles). Rooms: each room's door light differs (inn short and soft, shop broad
  and bright, office slanting, cabin a crack), the cabin floor is calmer, the office has a compass rose in the
  flags and a chart table instead of cargo, and the corners no longer share one crate/barrel/wheel set.
- Gallow r5 fixes (Dec 15, early-art r5: town 6.5, harbour 7, rooms 7.5): the town is one sett paving (the
  street's cobble patches went, so no cobble/sett seams), 30% calmer setts, a granite ring round the pump and a
  gutter through the square (both on the mid layer, so the setts under them stay periodic), granite soldier
  courses on the square's sides, kerbs between the street and the yards, granite fleck on the quay slabs
  (town 1020/1024 tiles: no room for stains). Harbour: rows 0-3 are one wall face under a coping, a wider wet
  band by the channel, rills draining to it, keel ruts to the rowing boat (1020/1024). Gristle: boards 8 px
  (6 px boards on a 64-px texture left a dark band), a step lighter.
- Open: wall depth in rooms,
  Brindle scale (style r1 S16).

## Tower identities and field/battle match (style review r1 S3/S4, Dec 14, milestones/towers-r1/)
- The four tower interiors are no longer one cobble room in four tints. Each has its own walls, floor,
  palette and props, taken from its battle backdrop:
  - Skerry Light (dressing `skerry_tower`; the isle keeps `skerry`): warm red-brown basalt flags, ring walls of
    upright basalt columns (`columns`), arched windows glowing with forge light (`ember_window`), ember-lit
    joints round the lava (`emberflags` zones) and round the Matron's dais.
  - Mire Light: walls of reed bundles lashed with rope over the old stone foot, black with wet up to a weed
    tide line (`reedbound`); drowned moss-furred columns in the bog (`drowned`). In play the Mire is mostly
    seen through its fog: its colours are the main build's (light.asm FOG_*).
  - Veil Lantern: by night, as its battle: polished indigo marble with glass-teal veins, glass walls (night
    panes in brass mullions over a marble plinth, `glass`) instead of limestone and barred windows; the battle
    backdrop's floor and walls use the same marble.
  - Rime Light: frost-glazed granite under a snow cap with icicles and rime feathers (`icewall`), big
    frost-grey flags (`rimeflags`) with sheets of re-frozen glaze (`glaze` zones) on rime_1 and rime_2;
    rime_3 gets the walls (its ice sheet and pillars are the build thread's).
- Backdrops repainted to show the field's place and time: Archive (a pale stone drum with tall windows,
  low curved bookcases, pale terrazzo with gold rings, as archive_1..3), fort casemate (cooler stone, a
  bluer night; the after-signal dawn is a grey-violet first light, not a warm dusk), Shoals (a moonlit night,
  lighter and greyer). In-game mean luma/saturation field vs battle now within 0.12 for Skerry, Lantern,
  Rime, fort, Shoals and Archive (milestones/towers-r1/pairs.png). The Mire's gap is its pale fog.
- Chapter 7 field art (towers r1 follow-up, milestones/towers-r1/ch7/): the Drowned Stair, causeway and sluice
  hall have sea-glass walls (`seapane`) in place of the Mire's brick and moon windows, gull_4 has wet tide-rock
  walls (`tiderock`); the held water is calmer and greyer and its flecks no longer read as a starfield; drowned
  verdigris columns stand in the water. The `seabed` battle backdrop is now that sluice hall (it was an open
  sunlit seabed). gull_4 fights have their own `gate_cave` backdrop (the drained deep: black-grey rock, the old tide
  line, a cut arch with the Gate's glow; in game dL 0.00 dS -0.03).
- Field/battle sweep (Dec 14, milestones/towers-r1/sweep/): all 49 maps with random fights captured in game against
  their backdrop. archive_2 (boarded reading room, ring rug) now fights on `archive_read` (bdscenes.archive(read=True);
  group `archive_read`), was 0.27 off the pale drum. Open, other owners: gull_1 (mossy green cave vs the sunlit-mouth
  `cave`, dS +0.19, early-art thread); abbey_crypt measured S 0.90 green in a hask-boot warp (flood state wrong; recheck
  from a real Ch3 save); fort_cells_2/fort_kennels can't be warp-captured (an entry scene plays). Borderline 0.11-0.13:
  ossuary, scriptorium, brindle, fort_signal, shoals, clock_escapement.
- Meridian (Ch7 M2 art pass, review milestones/ch7-m2-art-r1): `meridian` battle backdrop (bdscenes_ch7.meridian:
  oak deck strakes, a listing bulwark with guns run out, mainmast and shrouds, the Gate's sea-glass hall behind,
  caustics, warm lamp glow upper left) for group `meridian`; `meridian_qd` (quarter=True: the great lamp in its
  brass cage above the wheel, strong warm glow) for `meridian_quiet` = gate_meridian_top (battery, Corvane's duel).
  Field: gate_ship wood to the style guide's warm-wood ramp (sat ~0.35), `deck_tex` (4 px strakes, darker-wood seams,
  no ink nail dots), a hatch coaming for the round grate, the wheel by the lamp (flat pieces: walk grid unchanged),
  no moon windows. gate_mouth: `campfire_piece` (palette 5, flames cycle), three bedrolls, `clock_gate` wall
  feature (48 px Clockwright arch with a geared keystone and the Gate's green light) for the way into the Deep Clock.
  A painted hull side under the south rail was tried and dropped (gate_ship 987 -> 1139 tiles; stepped, it read as
  stairs). Still open from the review: hull shape with bow/stern (needs room in the map), the HDMA list, a lamp glow
  pool in the field (colour math), battery showcase #10 (engine), the camp's warm glow on actors.
- Meridian round 2: the quarterdeck lamp throws a warm pool on the deck (shafts.py `lamp()` entry for
  MAP_GATE_MERIDIAN_TOP, BRIGHT 2). Showcase #10: the `cannon` FX (Long Guns, fort guns) is now a broadside: warm
  cone-window add, a per-line BG1 shock ripple (`wave`), quake, a short white flash, smoke (battle_fx.py, data only).
  The HDMA list was not done: the only free field channel (7) can shear BG1 alone (write-twice HOFS), which would
  tear the deck's BG2 props and drift sprites off the walk grid; the battle backdrops show the list instead.
- Meridian hull (towers r1, agreed with the main build): gate_meridian_1 grew 8 cells west for an ogive bow
  (every x in its ch7.py entries, the sluice warp into it, the quarterdeck's warp back and play_ch7's gun-deck
  cells moved +8); gate_meridian_top grew 8 cells east for a square stern (no shift). Hull outlines are pixel
  polygons (`_hull`, spec key `hullmask`) and the rail follows them; the old ellipse cells are a subset (walkable
  as before, the bow/stern add deck). gate_ship is split: `gate_qd` holds the quarterdeck (one room each, so both
  stay under 1024 tiles).
- Abbey crypt rechecked from a real Ch3 run (milestones/towers-r1/sweep/crypt_real_ch3.png): the green S 0.90 was
  the warp boot's flood state. In play the crypt's lantern circle is grey-green stone, L 0.34 S 0.19; the `crypt`
  backdrop (L 0.17) gets the same lantern lift in the middle of the stage (now 0.24, contrast kept).
- Ch7 art review r2 fixes (Dec 15, milestones/ch7-art-r2/): the camp at the Gate's mouth is a ragged rock throat
  (`ledge` face, boulders) with the fire lit: its tiles are kept wholly in palette 5 by the room's `hearth` rect
  (a mixed tile fell into the unify palette and the flames went grey), a warm shafts.py pool, flat bedrolls with
  kit bags, darker warmer stone (DRESS['gate_mouth'], L 0.37). Gun deck: `bulwark` 9 px with stanchions and lit lip,
  `ports` behind the guns, `hullside` (wale, lower ports, weed waterline, shadow), `mast` foot and `shrouds`, shot
  racks. Quarterdeck: a 34 px wheel on its post, `taffrail`, a west `ladders` entry. Lamp pools have a ragged
  2-line edge (shafts.pool). Open from r2: broadside flash (battle FX thread), boss scale, Key Light direction,
  stair caustic, sluice props, the deck backdrops' repeated window wall.
- Art review r3 P2 (Dec 15): the camp floor is `granite_tex` (even grey, fine flecks; the clockstone checker
  repeated loudly), a cook pot and driftwood by the fire inside a wider `hearth`, bedrolls as plaid blankets with
  pillow and kit bag; Rime's `rimeflags` are big rectangular flags (32 px period, rime joints, frost cracks), not
  Voronoi cobble; the Drowned Stair's landings and the Rime keeper's study (rime_2) are squared rooms (gate_lo
  1013 -> 707 tiles); sluice chains end in ring-bolts; the quarterdeck wheel is darker; the cracked pane is teal.
- Meridian backdrops (battle FX r5 P2-5, Dec 15): the cracked pane's impact sits low in the pane (y 47, 20 px
  strands), below the battle caption box (screen rows 1-4), which used to hide it every turn.
- Mire sunken boards (art r4, Dec 15): the drowned runs are dark planks a shade of deep water with a few edge
  glints, not dithered glint dots (under the fog they read as square dither patches, a render bug).
- Art r4 P2 (Dec 15, milestones/ch7-towers-art-r4/): Gale barracks and lamp room on planks, the wind hall on worn
  flags (the floors were the walls' brick); the camp's hearth ring is bigger, the kit bags are knapsacks, a tarp and
  wet-rock scree patches break up the throat floor; the hold's wall is the hull's own oak strakes and frames
  (`hullribs`, tileset gate_hold has its own timber wall palette); a cold lava seam is dark set rock with a few red
  hair cracks, channels end in round caps; Lantern marble is 32 px two-tone slabs with joints, veins and glints
  (lantern_hi 1017/1024 tiles); the caustic is fainter (it lies on stone landings too). Still open: one set piece
  per tower top, sluice/stair water detail, meridian_hold backdrop grain, Lantern beams and tracks (main build).
- Art r3 P2 tail (Dec 15): Gale's wind bands are a few long white gust strokes with a curled head and a broken
  tail (they read as water ripples), period 96 px; skerry_1 is an octagonal lava hall (`_octagon` round the old
  ellipse, so every floor cell stays floor). With gale_1 square (puzzle redesign) and Mire/Rime/stair squared,
  each tower now has a room that isn't the oval drum.
- Ch7 play r2 P2-4/P2-5 art (Dec 15): the camp hearth is laid cold (stone ring, grey ash, charred logs, no steam on
  the pot, no lamp pool), so the scripted `fire` actor is the only flame; three long guns (`cannon_w`, muzzle west)
  stand inboard at the stern ladder's foot on the gun deck, south of rows 13-15 so the lane to the battery stays open.
- Art review r3 fixes (Dec 15, milestones/ch7-towers-art-r3/): the Meridian's hold fights on its own `meridian_hold`
  backdrop (group `hold_quiet`); Skerry lava channels are drawn wholly in palette 5 (core, ember, deep red, crust,
  crust islands, warm dithered banks; a mixed tile went to the unify palette and read as a flat yellow ribbon);
  Rime glaze zones are organic blobs off the walls, the seal an icicle curtain, the ice sheet's sheen soft noise (no
  diagonal stripes); Lantern halls get a dark marble border band and an inlaid compass star (`compass_decal`);
  backdrops: Gale's top is an open storm loggia, the Mire tower is broken off at the top, the Rime hung with
  icicles and drifted with snow, so the four Ch6 drums no longer read as one recoloured room.
- Ch7 art r2 leftovers (Dec 15): the stair's `caustic` draws its own 24 thin drifting ripples (shafts.CAUSTIC,
  `CausticSet` in light.asm) instead of the cloud plates; the sluice's pads are rectangular lock platforms on the
  16 px grid with a ledge face, lever chains to the walls, sunk slabs and weed (gate_hi 1019 -> 772 tiles); the deck
  backdrops' glass wall varies by bay (cracked pane, weed, silt, a dimmed pane; the quarterdeck sees it half a bay along).
- Borderline backdrops graded (Dec 15): `backdrops.GRADE` scales luma/saturation and adds warmth per scene
  (beach, abbey, fort and its dawn, shoals). In game, battle minus field is now within 0.10 in luma and saturation
  for the abbey halls, Brindle/beach, fort cells/signal and the shoals. The Ch8 clock_escapement is left to the Ch8 art thread.

## Gale Rock art pass (Dec 14)
- `gale_isle`: the station is a block on a basalt islet in the storm sea (gatehouse front, wings set back, two
  round turrets, slate roofs; rock-lip coast with surf; the boat hauled up, the signal mast, stores under a
  tarp, oil casks). `gale_gallery`: a ledge round the tower with merlons and a 40 px drop to the sea, the chest
  in a lookout bay. `gale_1` (weather desk, stores, fitter's bench; the draught rows 15-17 kept clear),
  `gale_2` (stove with its pipe, navy-blanket bunks, mess table, oilskins, a bucket under a leak), `gale_top`
  (oil casks, log desk, wick spools; rows 19-22 kept clear for the roc and Corvane's walk). gale_top has its
  own tileset now; gale_out is at 1002/1024 tiles.

## Fort interiors dressed (ch5-r2 item 4, Dec 14)
- Every indoor fort room is furnished with painted pieces (`ts_fort` `dress`, `tools/art/fort_dress.py`), with
  contact shadows painted as one union, and none is mirrored any more. Keep hall: a long table off-centre west
  (plates, candlesticks, a chart pinned by a dagger, a spilled goblet, a chair knocked over), four big portraits
  (the burning ship, the telescope, the keeper and the officer, the dog), a 48-px hearth with a worn rug, an
  armchair and the dog's basket, the guards' card game, braziers, globe and lectern; the navy runner is gone.
  Corvane's quarters: the star-chart wall, the sea table on a worn rug with two chairs facing across it, his
  desk, the stove with its pipe up the wall, his cot, globe, telescope, coat stand. Barracks: full-size bunks in
  uneven rows (sleepers, rumpled, stripped; the letter, dice, boots and lamp bunks), lockers, kit bags, the mess
  table, a card table, Tamsin's squared officer's bunk. Chart room: the five towers ringed on the sea table,
  the code-book desk, drafting table, chart rolls. Armoury: powder kegs, a gun half cleaned, shot piles, a rack
  missing a musket, a crate of new muskets in straw, the bench. Signal tower: flags / planks / a riveted iron
  deck, a workbench, flag bins and the signal book, the log desk. Cells, kennels, oubliette: beds, straw,
  trough, the kennel-master's block, chain stakes, the guards' tables.
- Tilesets now one per dressed room: fort_keep, fort_admiral (keep_2), fort_quarters (chart room),
  fort_barracks, fort_armoury, fort_cells, fort_kennels, fort_tower (signal 1-2), fort_tower_top (tileset banks now reach $DD with seabed_shoals; $DE-$DF are the last free ones before the Mode 7 bank $E0).
- Not done: palette-cycled light pools (the `glow` is a floor lighten), the yard/gate/sea-gate (Ch5 fix thread).

## Chapter 6 part 1: the sand-yacht, the Skerry Light, Gale Rock (first pass, built Dec 14)
- Story per PLAN_CH5-8.md section 4 (tier 1), ~9,000 words in `assets/scripts/ch6.evt` (flags in its header).
  The Ch5 sea-gate now carries the party home (`warp tolle_2f`); `h_wake` runs `s6_tolle_init` once `CH5_END`
  is set: Hob in bed, the tower lens, the keeper's cost. Teo (Brindle beach, `b6_teo`) teaches the Gristle and
  boards it; Gallow's Varrin shipwright (`g6_shipwright`) is the second boarding point.
- **The world map** (field/world.asm, tools/art/m7world.py; ARCHITECTURE "The sand-yacht world map"): Mode 7
  perspective from per-heading HDMA tables, sky gradient and haze, landmark billboards (towers light up when lit),
  basins whose tide rises a step as each tower is lit, region encounter groups (`skerries`, `squall`, ...), docks
  with an A prompt. Song `SONG_YACHT`.
- **Hask** (painted, `hask`): the Varrin stilt town; the elders' scene (Tamsin's confession to them; two elders
  sail along). Song `SONG_VARRIN`. Outdoor redraw (Dec 14): stilt houses (plank fronts over stilts, thatched roofs
  from above) on dry coral, the reef bank behind the town an organic ridge of coral heads (PIPELINES outdoor kit).
  Open: boardwalks still straight, no tidepools or rocks (tile budget 1011/1024).
- **The Skerry Light** (5 painted rooms, tools/art/ts_tower.py `skerry`): lava channels and steam jets worked by
  valve wheels (room alternates copied in with `copytile`, re-applied by each floor's init). Puzzle redesign
  (Dec 15, ch6-play-r2 "tier 1 one-press puzzles"): floor 1 teaches one wheel; floor 2 is a switch-back (wheel B past
  the cold east channel shuts the stair's steam, then wheel A swaps the lava: order matters); floor 3 has three jets
  and a heat seam every wheel flips hot/cold (the north wheel must be last). Every wheel turns back
  (docs/DESIGN.md "4b. Tower puzzles"), the carved name steps, a Varrin shrine lamp (rest and save) on every floor,
  the Cinder Matron (L26) nesting in the lens, the relighting (`SONG_RELIT`, `SKERRY_LIT`; the reef tide rises).
  The isle (Dec 14): an organic basalt isle ringed by column crags (hexagonal heads from above), the tower's round
  fire-coral foot, five steam vents, a winding flagstone climb. Open: the isle floor is wide and plain (964/1024 tiles).
  Floors furnished (Ch6 art review P2 4-5, Dec 14): basalt flag floors, fire coral, slag heaps, pipe runs to the
  valves, steam vents, crusted lava with floes, real carved treads on skerry_3; the lamp room holds the coral-wrapped
  lens (`great_lamp('coral')`), Gale's lamp room the clear Fresnel lens; the reed lamp for the Mire is in ts_tower
  for the main thread to place. skerry_top got its own tileset `skerry_lamp` (first-fit
  bank packing found it room). Tiles: skerry_in 734, skerry_mid 846, skerry_hi 651, skerry_lamp 625, gale_top 621 of 1024.
  Bombard is now a painted sledge-mounted swivel gun (`sledgegun:iron`, painted_ch6.bombard), not the Gun Drone.
  World-map edge (review P1 3): off the plane now repeats the rim's haze tile below the horizon (HDMA ch6
  M7SEL). Gale departures still launch facing east: facing south or west costs the turn, and the bot then loses
  Interlude A's tide race (creep rate 7), so the race has under a second of margin. Shots milestones/ch6-art-r2/.
- **Gale Rock Station** (5 painted rooms, `gale` dressing): map flag `storm` (rain sprites + lightning flashes,
  field/storm.asm) on the isle and gallery; the sentry, the private and the sergeant can each be talked down
  (`G6_TALK1-3`, wrong choice = a fight; the sergeant needs the sealed order from the order book); a rest-and-save lamp by the barracks stove; the wind hall
  (redesigned Dec 15: two draughts, each with its own vane lever, one on a pillar in the wind; a step into a
  draught slides you to the next cask or wall, `q6_gust_hi/lo`; 4 throws, solver-checked, DESIGN "4b. Tower puzzles"); the
  Tempest Roc (L28); Corvane arrives by launch and shows Mira a star going out through the station telescope.
- Levels in code (Ch6 review fixes, Dec 14): Skerry trash L26-27 (Magma Crab, Salamander 26; Coral Golem 27), the
  Cinder Matron L28 (3.0x HP, ATK 1.1) with a Salamander; Gale trash L27-28 (Storm Gull, Volt Jelly 27; Gale Harpy, Station
  Marine 28), Station Sergeant L29, the Tempest Roc L30 (4x HP) with a Storm Gull; world basins L24-26. balance.py,
  party of four with 4 tonics: Matron 96% at L28 (~59% HP left; the emulator is harsher: 3.7x with two Salamanders and 3.3x with one both wiped the bot), Roc 99% at L29 (~52% left); trash ~92-98%
  HP left, so each boss is now the hardest fight of its tower.
  World-map fights every 250-760 px sailed (`W_ENC_MIN` in world.asm). The counter is reset each time the yacht sails out, so a leg between docks off the shell lanes usually meets one fight (ch6-play-r3).
- Test: `tools/emu/play_ch6.py` chains from ch5_end.state and plays to both towers lit (`build/ch6_end.state`).
- Known weak spots (first pass): the world-map terrain is k-means chars and reads blocky up close; the Gale
  gallery reads as a room, not a ledge over the sea (no parapet or drop); the lava and wind bands are still
  straight runs; Hob is not talkable as a spawned actor (signs on his bed instead); the Leviathan's Ribs,
  Interlude A/B, tier 2 (Mire Light, Veil Lantern) and the Rime Light are built (sections below).

## Chapter 6: the Veil Lantern (tier 2, first pass, built Dec 14)
- The Veil under siege after Interlude A (`L6_ARRIVED`, `L6_SIEGE`, gated `IA_DONE`): Sable frigate shelling, barricades,
  the gate scene with Solenne. Dock `lantern` in m7world DOCKS (veil_quay 23,21).
- 4 marble floors + the lamp room (tools/art/ts_tower_lantern.py: tilesets `lantern_lo/hi/lamp`; maps
  tools/maps/ch6_lantern.py; script assets/scripts/ch6_lantern.evt, ~2,500 words). Showcase #12: light beams.
- Puzzles: turn brass mirrors (flags), prisms split the beam, receivers lit open the gate. Every mirror state is
  traced at build time; generated scripts `l6_mir_*`, `l6_eval_*`, `l6_sync_*`, `tw_lantern_*`. Solutions unique.
- Proctor Fenwick, Ambry on floor 3 (Pell refuses the fellowship), the Prime Lens (L34) in the lamp room, Solenne,
  Pell and Mira relight it (`VEIL_LIT`, `LANTERN_MAST`); outside, Captain Orme's frigate party (L33) lifts the siege.
- Test: tools/emu/play_ch6_lantern.py (`play_lantern(p)`, `leave_veil(p)`; chains from ch6_end.state).
- Not done: beam colour per tower, mirrors are tile swaps (no turning animation).
- Balance (Dec 14, review r1): the party arrives at L36 on a clean chain. Glass packs 99-100% win in balance.py at L36
  (Mirror Knight L32, Prism Ray 1 in 5; Prism Wisp L31), a shrine on floor 2, Prime Lens 2.2x HP ~84%, one Reflection.
  Puzzles keep a decoy mirror at its right setting (floors 2-4); ch6_lantern.check_puzzle fails the build unless exactly
  one state lights every receiver and, from three mirrors, it is not 'turn every mirror once'. Lamp room: lantern_top is
  h 30 (rows 0-8 hide the lit lens; toggle 'lens', tw_lantern_top_lens1 at the relight). Siege props: fire/rubble sprites
  (actors 13-15, l6_siege_props). Chain fixes elsewhere: flats7 is one Sand Ray (two wiped solo Mira in Ch2), road5 two enemies,
  Thunderclap 80 -> 55 (two Volt Jellies wiped a full L29 party at Gale Rock). The relighting heals before the frigate.

## Chapter 6: Interlude B and the Rime Light (first pass, built Dec 14)
- **Interlude B** (assets/scripts/ch6_interlude_b.evt, prefix `b6_`, ~2,300 words). Any boarding once `MIRE_LIT` and
  `VEIL_LIT` both burn sets `IB_READY` (the generated `w6_sail_*` scripts, m7world.check_docks), which opens dock
  `shelf` (world 424,214) to `shelf_edge` (painted whole in ts_tower_rime, tileset `rime_shelf`: the ice cliff of the shelf, the *Tern* on
  her runners, the picket's tents and fire).
  Beach triggers run `b6_tern`, because a warp in a map's init script never fires: the *Tern*'s picket under Wick Aldous,
  talked down by name with the Kestrel's crew list (`KESTREL_LOG` -> `IB_TALKED`) or fought (`kestrel_crew`: two
  Kestrel Hands L38 + the Bosun L39); the Meridian is anchored across the Seabed Gate; Tamsin reads Corvane's letter
  to Imogen aloud; Hannah Rook gives the way over the ice. Then the Brindle morning (`b6_home`, called from
  `s6_tolle_init`): Mira has slept round the clock and half again (the party is healed), Hob up with a stick, the third verse; `IB_DONE` opens dock `rime`.
- **The Rime Light** (assets/scripts/ch6_rime.evt, prefix `r6_`, ~3,300 words; tools/art/ts_tower_rime.py, tilesets
  `rime_out/in/mid/glass/hi` (+ `rime_shelf`); maps in tools/maps/ch6.py `rime()`). The yacht sails on ice with the lantern mast (`w_mast`,
  `W_ICE_MAX` in world.asm). Isle (the station house with Mira's mitten), floor 1 (two braziers thaw the ice wall:
  alt `thaw`), floor 2 (Liss's coat, bunk and log; the ice seal lets the keeper through: alt `open`, Osk, Pell and
  Tamsin leave), the mirror floor (`rime_glass`: the ice shows the hall as Liss kept it, a red runner under the ice;
  `GLASS_PATH` in ts_tower_rime is the safe way, every other ice cell has an `r6_thin` trigger that cracks and drops
  Mira back to the stair foot), the gallery (`rime_3`: one sheet of sliding ice, `MT_ICE` cells, eight pillars; the
  route is 11 slides, checked dead-end free; shrines on the dry entry flags and the stair landing), the lamp room alone (`rime_solo`: one Snow Wisp or Hoar Hare at a time, L36), the
  Hoarfrost (L40, undead, resists light/frost/water: Mend cast on it burns it; Left on the ally cursor jumps to the
  foes while a living undead one is out, bt_menu.asm `BtUndeadFoe`), Liss's book (the last verse), the relighting
  (`RIME_LIT`), the five lights, the Seabed Gate opening under Brindle, `CH6_END`, home to `tolle_2f` (3,6).
- Balance (emulator, test start at L40 solo): the Hoarfrost took ~11 Mends at 1,219 HP (now 900 HP, economy pass), Mira ends at ~60% HP; the solo foes
  ~99% in balance.py with ~60% HP left. Rime trash (Ice Wisp 38, MAG 1.15 since three of them wiped a healed L41 party in the chain; Frost Hare 38; Rime Seal, Rime Walker 39) for the party of four.
- Test: tools/emu/play_ch6_rime.py (`play_rime(p)`, `play_tower(p)`; chains from ch6_lantern.state, saves
  build/ch6_rime.state). The bot casts Mend on the Hoarfrost (playkit battle policy, formation `hoarfrost`), walks
  `GLASS_PATH` and slides `ICE_ROUTE`. `LS_IB_FIGHT=1` clears `KESTREL_LOG` first so the *Tern*'s picket is fought
  (saves no state).
- Review r1 fixes (milestones/rime-r1): the ice closes over the rime_glass stair behind Mira until `RIME_LIT`
  (`r6_down` triggers on row 22, the rime_2 stair lands her on row 21), so she can't walk out alone; shelf_edge uses
  group `shelf_quiet` (no random fights, the rimeshelf backdrop for the *Tern* fight); the lamp room has the frosted
  great lens (`frozen_lamp`) and the keeper's chair, and the Hoarfrost sits in it as a field actor (sprite sheet
  `hoarfrost`, palette 27) that turns before the fight and is gone after; rime_top has its own tileset `rime_lamp`.
- The Hoarfrost (rime-r1 P2 #9, #21): no longer resists light, so Radiance is a second answer beside Mend on the
  foe (the tip says so); battle picture recoloured frost white over ice blue with the cold glow where the face should be.
- Party on screen (rime-r1 P2 #7): Osk, Tamsin and Pell are spawned as actors 7-9 for the Tern's hail (they walk up
  the sand with Mira), the camp by the fire, the arrival on the Rime isle and the ice seal (Osk's boot caught; the three
  stay behind the ice as NPCs).
- Open: Hannah Rook's walk to the tower ("I'll tell you about her on the way") is only promised; the frozen sea round
  the isle reads as water; the mirror floor's reflection is painted (no BG2/colour-math layer yet); the shelf camera
  opens on the snow south of the camp (the cliff shows once the party walks north).

## Chapter 8: the Deep Clock (first pass, building; docs/CH8_ENDING.md)
- **Rooms** (tools/art/ts_clock.py, seven tilesets `clock_esc/gear/pend/hall/well/top/face`; maps tools/maps/ch8.py,
  script assets/scripts/ch8.evt, ~7,000 words): the escapement (three winders: each turn swings the escapement one
  beat, the sun doors and the moon doors take turns; alts `tick`/`tock`), the gears (three gears over a pit, one
  winder, two pawls; alts `a_ns`..`c_ew`, `pa_*`, `pb_*`; flags `GR_A/B/C` = that spoke lies E-W; the worked
  solution needs both pawls and two walks back), the pendulum shaft (bob ledges: `bob` NPCs with `pace_h+watch`,
  the Regulator), the Hall of Keepers (memories in order with `tint sepia`: Orla, Tobiah, Liss, Hob and verse 1, then
  the empty plinth opens the shutter: alt `open`), the light wells (the dial sends one hero alone to their well, one
  fight on the way, then `w8_rejoin` puts the party back in order: Mira, Osk, Pell, Tamsin; alt `lift`), the crown
  (shrine, last talk, the keepers' cache: wall cupboard at (14-15,9), `n8_cache`, shop `clock_cache` from economy r2), the heart (Orla in the chair, `battle warden`; h8_start puts the box at the bottom,
  pans to row 21 and stages the party behind Mira so Orla stays on screen while she speaks: play review r2 P1).
- **Encounters** (enemies.py, tuned in the emulator): Gear Sentinel, Clock Wisp 41; Pendulum, Hollow Keeper 42; Light
  Eater 43 (xp 0.55; magic mults ~0.9 and no Dirge: at the old mults one Starve Light did ~390 to everyone and the
  first fight wiped a L41 party). Kept lamps (shrines) at the escapement stair, the gears' west island, the top of the
  shaft and the foot of its last ramp. The bobs swing (move `swing`, field/clockfx.asm); a catch (the party on the bob's ledge rows within 18 px) is a Pendulum fight, then `p8_bobN` puts the party in that ledge's wall niche, out of the sweep. play_ch8 hops niche to niche, timing each hop from one recorded swing (`pendulum()`). The Regulator (L43
  boss, `engine_boss:governor`, weak storm). The wells' strays (Stray Wisp, Stray Cog, Lost Keeper, L40) are made
  for one hero.
  Painted art for all of them: tools/art/painted_ch8.py (sprite thread). Groups `clock`, `clock_solo`, `clock_quiet`.
- **The Warden** (`h8_start`, M2): three fights back to back. Phase 1 `warden_arms`: the four arms (brass, frost,
  iron, glass; one weakness each; since Ch8 art r11 all drawn in one material, iron with red-glowing joints, told
  apart by their tools; since r13 the four pictures stand side by side and each paints its stretch of one hunched iron
  mantle with the core's red vent, shoulders and roots into the drum, so they read as one creature: fixed `pos`), won when three fall (formation rule `win=3`, was 2 until whole-game play r1). Phase 2 `warden`: the face, won at a
  quarter HP (`stop`), HP x2.64 (economy thread), Rewind back at weight 1; below half it strikes (Pendulum, Last Light; Tick dropped). Then `heal` and phase 3 `warden_song`: Orla alone, every
  other hero's turn skipped, Mira's only command is **Sing**; each verse is a page of BtSay text and the next
  `keeper_vN` song, and the fourth frees Orla (ghost fade). All three are `quiet` (no victory screen). Each arm and
  boss can say a last line (`E(..., last=)`).
- **Ending** (assets/scripts/ending.evt, M2): e8_after (the party at the lamps), e8_chair, the night (ep_night), the
  morning in Brindle's lamp room, then the epilogue round the sea: Gallow, Hask, the abbey, the pilgrim road, Veil,
  Fort Corvane (`tint night`), the Admiralty roof (`sky 7 fade`), Tolle House, Brindle, dusk; then `ending` runs the
  credits (src/menu/credits.asm, pages from assets/scripts/credits.txt by tools/credits.py, song `credits`) and the
  clear save: A saves the journey with GAME_CLEAR to a file in Mira's room (the Warden waits again), B goes to the
  title. The ep_* maps are copies of the real maps made by tools/maps/ch8_end.py (no NPCs, warps or encounters).
- **Sprites**: orla, robed (Clockwrights), hollow, liss (palettes 28-31), bob (a prop).
- Test: tools/emu/play_ch8.py, exit 0 (Dec 14, M2): the chapter, the Warden's three phases, every ending map, the
  credits and the clear save in File 1. `CH8_FROM=heart` starts at the heart's door (about 4 minutes). Standalone until Chapter 7's way down exists: New Game, the party set to L41 with
  tier-6 gear (a fixture, not a save), warp to the escapement. It reads collision live from WRAM (`live_grid`) so
  copytiled doors, spokes and pawls are seen, and saves build/ch8.state at the crown.
- Chains from build/ch7.state (the gate_mouth north arch) when it matches the ROM; the full chain passes Ch1 to the
  credits (Dec 14). The pendulum shaft has half the random fights (map flag encrare).
- The Warden's phase 2 is a Mode 7 battle on a clock face (formation flag 4; the painted face from
  tools/art/m7_clock.py). The arms were softened ~15% (Dec 15)
  after dev's battle changes made the bot lose them at L44.
  The face starts dark and turns gold over two seconds (`BtM7Wake`, the art thread's `M7ClockSteps`; Dec 15).
- Open: what a cleared file offers beyond replaying the Warden; the playthrough review r1 fixes
  (milestones/ch8-play-r1).

## Chapter 6: Interlude A, the tide comes back (first pass, built Dec 14)
- Script assets/scripts/ch6_interlude.evt (~2,300 words; flags IA_* in its header). Starts when the party boards at
  the Skerry or Gale landing with both tier 1 towers lit (`a6_board_*` wrap the sail scripts): Osk reads the tide
  running for the Sump; `IA_RACE`.
- The race (world map): the Sump's first tide step comes in cell by cell, deepest first, while you sail
  (`WorldCreep`, ARCHITECTURE world map), music `tidal`; dock at the abbey (only during the race). The tide takes
  ~29 s of sailing (fights pause it; the bot needs ~19 s). Lost (every cell in first): `IA_SLOW`, the Gristle is put
  ashore at Gale Rock by force (dock `race_lost`), `a6_race_lost` says so, and boarding starts the race again.
- The flooding precinct (review fixes, Dec 14): the Ch3 court, cloister and nave, each with the flood rising from
  below the south edge (ops `rise` / `ifwet`, FORMATS), `tidal` playing, no random fights while it rises. The court:
  rouse three sisters still in the camp before the cloister arch lets you through (`a6_arch`); the cloister: find
  Bel hiding in the east walk before the church door (`a6_cl_door`); one cache per map, lost if the water gets
  there first (the court's now sits high on the west side). Novice Ama follows the party (FollowerTable). The Ch3
  court people hide from `IA_STARTED`.
- The chancel: the Tidewives gathered on the chancel and the water held two steps below it (`flood 14`); Sallow and
  Wren argue (sets up the Mire Light); the Gristle floats, just; `IA_DONE` keeps the Sump's
  first step in and opens the Mire dock. The world map now reads `FLOAT_HULL` (water sails at speed 56).
- Gale Rock's dock now opens on `SKERRY_LIT` (story review r1 P1 5: the towers were written Skerry-first). The
  storm gallery has no random fights now (`gale_quiet`): the bot was wiped there walking back to the stove lamp.
- Open: the precinct water is a straight horizontal line (the flood effect), no splash or wade sound; the race has no
  on-screen timer; the court's south gate still warps to the Ch2 flats; roused sisters show again if you go back
  down to the court during the race. Length: the precinct now takes ~4-6 min (was ~2).

## Hardware showcase r1 (presentation review r1, part 3; milestones/hw-showcase-r1/, Dec 14)
- Field hardware-effects engine on free HDMA ch5-7 (field/hwfx.asm): lamp flare (window star + per-line colour
  add, breathing), sea swell (BG2 H-scroll per line), letterbox (TM per line, text still shows), aurora curtains
  (two window ribbons, per-line colour), flashback filter (mosaic + sepia).
- Prologue: rain and lightning now run through the scene, the storm sea heaves under the headland, the lamp's warm
  flare turns cold blue and dies when the lamp goes out.
- Ch4 finale: the Codex reading plays over the book's Mode 7 sea chart (field/hwchart.asm): it turns as the
  passages are read, the five towers light, a chain of lamps runs to the Clock under Brindle, then all go dark
  and the chart reddens as the camera closes on the Clock. Text stays readable via a BGMODE split.
- Ch6 finale: aurora over the Rime isle, letterbox on the arrival, Liss's log read as a sepia flashback.
- Battle re-review r2 fixes: Lighthouse/Radiance/Prism/Glare light shapes visible on pale backdrops, Hermit King
  sink keeps its colours, hue-true whitening, Riptide wash capped, damage numbers 40 frames.
- Open: the flare is a flat-coloured star (no radial falloff across a line); aurora only on rime_isle; Mire fog
  banks thinning floor by floor not yet done; letterbox used only at the Rime arrival so far.

## Battle FX r1 (presentation review r1, battle part; milestones/battle-fx-r1/, Dec 14)
- Every Art has its own effect (27 party Arts, enemy Arts, items): HDMA window shapes (Glimmer column, Radiance rays,
  Lighthouse beam), colour-math tints with ramps, mosaic, per-line wave, quake, palette cycling, 61 particle
  templates over 25 new effect sprites. Per-hero hit sparks, enemy claw/bite sparks, crit burst + freeze + gold number.
- Deaths: the black-strip row erase is gone; enemies whiten and dissolve bottom-up by scanline with dust. Bosses have
  scripted deaths: sink (Hermit King, Bilge Queen, Mire Mother), burn (Cinder Matron), shatter (Hoarfrost, Prime Lens,
  Warden), ghost (Bellwraith, Proctor-General), blown (Tempest Roc), generic machine/soldier explosion (others).
- Battle entry: iris onto the leader (normal), torn shear + mosaic + white burn (bosses); world map and dark maps keep
  the mosaic fade. Boss intro letterbox + quake. Victory sparkles on the party before the results text.
- Victory results panel (r1b): EXP/gold count-up, drop, party rows with level and EXP to next, a page per level-up
  with stat gains and new Arts (replaces the message-bar sequence).
- Open: Mode 7 Argus keeps its
  own effects plus particles (no ch6 shapes there). Waves (Riptide, Maelstrom, ghost/blown deaths) and the
  boss sink now reach BG1 per line through bt_motion's EmBuild.

## UI review r1 fixes (milestones/ui-r1, fixes and shots in milestones/ui-fix-r1, Dec 14)
- P1-1 title: New Game / Continue / Options and the credits are VWF canvases; the credits are two light-grey lines
  10 px apart at rows 24-26, the menu items 16 px apart at rows 17-21. Nothing overlaps.
- P1-2 battle status: names in the VWF (`BtDrawNames`), HP `cur/max` 4 digits each from col 17, LP at 27-29,
  ailment letter at col 30. "Tamsin 355/355" has room.
- P1-3 status screen: rows 16 px apart in the header (name + Lv, title, HP / Exp, LP / Next), stats and equipment
  every other row, a 48x48 face cell; L/R order fixed (P2-14).
- P1-4 shops: only joined members who can use a piece of gear, gold when it raises their stat total, white when
  equal, grey when lower; "Owned 15" spacing (P2-15); the quantity popup sits over the price column (P2-13 part).
- P1-5 saving over a used file asks "Overwrite File n?  Yes  No".
- P1-6 Options (field menu and title): Message speed (Instant / Fast = old speed / Normal / Slow), Battle speed
  (message pauses x0.5 / x1 / x1.5), Sound Stereo / Mono (new driver command `$07`), Window colour (Blue, Teal,
  Plum, Slate, Umber; live). Saved in SRAM `$70:1800`, apart from the files. Checked in bsnes (persists over reset).
- P2-7 (part): VWF now on the title, the field Yes/No box and the battle names (round 2: everywhere, below).
- P2-8 (part): main menu, status and equip have a blank row between groups; equip compare is "129 > 115" with
  spaces. Battle status and the battle Arts/Item lists still use 8 px rows (no tile rows to spare).
- P2-9: the window gradient's top is darker (white text 7:1, was 3.9:1), so the battle Arts/Item windows read.
- P2-10: main menu fits 4 members (6 rows each, LP off the frame), Options command, map name in its own strip.
- P2-12: key items are listed after everything else in Items.
- Round 2: P2-7 done: field menus, shops, the file screen, Options and the inn box draw their text in the VWF
  from a tile pool (`MvPrintStr`; numbers stay fixed-width). P2-13: the Items/Arts target picker is narrower
  (cols 14-31), item and Art names stay visible. P2-16: the battle Arts/Item lists show the description of the
  entry under the cursor in a strip under the list. P3-20: the battle status shows icons for poison, sleep,
  swallowed and KO. The inn's "HP and LP fully restored" box is VWF (P3-19).
- Open: overscan (P2-17):
  windows still start at row 0, but no text sits on row 0 or row 27, only window frames, so all text is inside
  the 8 px safe margin; one portrait source (P2-11, portraits thread); the shop window join (P3-18): stacked windows
  now share one border row/column (shop, description windows) instead of doubled frames.
- Round 3 (Dec 14): battle VRAM relayout: the BG3 map moves to `$5400` in battle, freeing 128 BG3 tiles; the
  status window is rows 19-27 (top edge y 152) with a gold HP/LP header and the members 12 px apart on one VWF
  canvas (cursor for the active member, ailment icons as VWF glyphs); the command box grows to 6x7 with 11 px
  rows. Party feet 92/113/134/152 (the last on the window edge), the Argus Mode 7 band ends at line 151 and
  `FX_STAGE_BOT` is 152. Main menu: Fallen / Poison show in place of the level (the line under the name touched
  the name and HP). Title: a dusk gradient (HDMA COLDATA subtract, halved on the credit band) so the menu and
  credits read over the sea and the moon's reflection. File screen: a 3-line list (File n, Chapter n, time) and a
  detail panel for the selected file: chapter title, the four party faces (dialogue portraits), names and levels,
  location, time and gold. The chapter comes from story flags (`FsChapFlags`: arrival or the previous end).
- Round 2 tests: chain Ch1 to Rime exit 0 on the branch merged with dev 0fb9653 (levels 6/11/16/23/28/36/38/40);
  pytest 44 passed; bsnes shows the VWF menus correctly.
- Tests: chain Ch1-6 exit 0 on the merged ROM; bsnes: options persist over a reset, save to an empty file, the
  overwrite prompt (No keeps, Yes writes), load after a reset.
- Round 4 (Dec 15): battle menu stalls: the status window and command box are cached and repaint only what
  changed (tap stall histogram 3-7 frame runs gone: 13x3, 3x5, 3x7 before, none after). Save files carry meta
  (FORMATS.md): version, chapter, build stamp, location; saves from other builds show "Older save"/"Older build".
  UI review r2 P1s: cancelling a battle list keeps the command cursor on Arts/Item; battle lists appear whole
  (rows, cursor, description) on frame ~10 after A instead of in three steps up to frame ~17; B back to the
  command box redraws on the next frame (was 8 blank frames).
  UI review r2 P2s (Dec 15): Blind/Silence icons and two ailments shown (white: no free BG3 palette to tint);
  battle Item list scroll arrows; Mode 7 Arts description strip; one hero picture (the 48x48 faces) on the main
  menu, pickers, Arts and Status; menu numbers, gold, time and the battle HP/LP header in the VWF.
  Overscan (P2-17, Dec 15): every window frame is inside cols 1-30 / rows 1-26 on every screen (field menus,
  shop, file screen, Options, battle message/list/victory/command/status; ARCHITECTURE "TV-safe layout"). The
  battle status rows are 10 px apart and the command rows 9 px (the bottom frame row moved up). The shop
  Quantity box no longer erases the list frame. Play time now counts in battles (NMI clock). The "ab attacks!"
  report was a cropped review sheet, not a game bug: every enemy name prints whole (longest + " attacks!" fits
  the 224 px bar). Ailment icons stay white (an OBJ overlay needs OBJ tiles and a palette the FX thread uses).
  UI review r3 (7.5/10, milestones/ui-r3) fixes (Dec 15): P1 list latency: VwfPutChar rewritten (one pass, shift
  table, same pixels), VwfClear by DMA, 160-tile NMI upload: Item list open 18 -> 8 frames, Arts 10 -> 6, scroll
  15 -> 6 with no torn frame. P2: equip Lck row off the frame; empty command window during actions and at battle
  start (no hole); save detail "Chapter n: title"; Options help on one line and a gap under each label; the list
  window ends at y 71 and the description strip is cols 1-19, so the heroes (heads y 95+, x 148+ after the battle
  party respacing) and their turn markers (y 82+, x 164+) stay visible (8 item/Art descriptions shortened to fit
  136 px). Then (Dec 15): the shop shows each joined member's change in the sum of the six stats for the
  highlighted gear ("Mira +5", gold up, grey down, "=" same; packed left to right on row 4) and "Owned" counts
  copies worn; HP/LP read "171/279" in battle and menus ("/max" as one VWF run, VwfPrintNum X|$8000 =
  left-aligned); counts are "x13" in every list; the menu cursor is filled like the title/battle one; the main
  menu clock moves while the menu is open (MnClockTick). Open (BG3 8 px grid limits): picker faces touch and
  the location wrap has no leading; ailment icons untinted; row-152 hero shadow (battle party thread).
  UI review r4 (7.0/10, milestones/ui-r4) fixes (Dec 15): Order marks the first pick with a gold cursor and starts
  the white one on the next member; the game-over menu is a VWF canvas like the title menu (tiles 100-149); the
  shop has a panel under the list (rows 21-26, list 6 rows) with the stat that changes most per member ("Mira Atk
  +14", gold up, grey down, "same", "worn") and "Owned n" a row under the description; Try Again no longer
  replays an arrival scene (the map-entry checkpoint is taken again after the init script unless it warps);
  equip stat labels at col 18 (3-digit values cut "Mag"/"Res"); list scroll markers are
  triangles (font list_up/list_down, $74/$75) in menus and battle; battle HP slash flush; "Exp" in the victory
  panel. Open from r4: overwrite still starts on Yes (the chain bots save to File 1 with A taps),
  field menu opens in stages, victory label colour / 8 px rows, battle list 9 px rows,
  file list row 3 against the frame, picker spacing, P3s.
  Battle FX r5 UI items (Dec 15): battle lists hold their windows back (bg3_dirty cleared after DrawWindow) until
  the text is uploaded, so frame and text appear together (Arts whole on f7, nothing empty before); the Blind
  icon is a shut eye (the struck eye read as a stray glyph); the Deep Clock floor clock drops numerals that sit
  under the battle windows ("IX" peeked out below them as "1x"), and the Mode 7 face spaces unlike letters 2 px.
  Battle FX r8 (Dec 15): battle ailments are tags, a solid 7x7 block with the letter cut out (P poison, Z sleep,
  B blind, S silence; KO skull, swallow jaws), font.py VWF_BADGE: the small pictures read as garbage to 3/3. Battle FX r9: LP and the tags 3 px left
  (LP ends x 145, tags at 148/157) so the second tag keeps a gap from the frame.
  Options help lines shortened to fit the box (tests/test_ui_text.py checks every one, <= 212 px).

## Battle party redraw: painted heroes (style review r1 S1, milestones/battle-party-r1, Dec 14)
- The four heroes are painted to the style guide (lit volumes, 3-tone hue-shifted ramps, light upper left, rim,
  selective outline) at about 40 px (3 heads) in 48x48 frames, 11 poses each (idle breath added; BtMemberPose
  alternates it with idle every 32 frames, phase by slot). Each has its own silhouette: Mira's cutlass and
  ponytail, Osk's wolf head, digitigrade legs, tail (lashes on strike/victory, tucks when hurt, ears flatten),
  Pell's academy robe, spiky hair and sea-glass wand, Tamsin's cutaway jacket, epaulettes, white breeches, pistol.
- Own battle palettes (`BATTLE_PAL`), tinted 20% toward each backdrop's key colour at build time (`BattlePartyTint`).
- Party columns at x 186/224 (Osk's tail stays 10 px inside the screen in every pose) and rows about 21 px apart (feet 94, 116, 138, 158) so same-column figures don't touch.
- Human enemies re-painted to at most 1.35x a hero (54 px); human bosses (Vash, the Proctor-General, Captain Orme)
  to 60 px (`painted.HUMAN_HEIGHT`).
- Menu fix: every big menu portrait showed Mira's frame in the other heroes' colours (`MnSetPortraitBig` dropped the
  char id). The menu now shows a 32x32 bust of each painted hero until the portraits thread's faces replace it.
- Ch7-8 humans (painted_ch7b/ch8) measured after the merge: all within the cap except the deck captain ('captain:marine', 64 px), now scaled to 60.
- Rig rebuild (milestones/battle-party-r1/rig): the frames now come from the shared rig tool (tools/art/rig/,
  PIPELINES.md "Rig tool"): one skeleton per hero with fixed bone lengths, 8x cel render, reduce, cleanup, stamps,
  hand edits. Osk's head is the portraits' wolf armature. Fresh-eyes read: 6.6 vs 5.8 for the direct painter. Raised
  hands and weapons moved off the faces (wind-up behind the head, cast at chest height, guard lower), weak pose bows
  the head.
- Battle party r2 (milestones/battle-party-r2): KO lies stretched on its side with the face showing; cast = open
  front palm with a glow (`glow`), the weapon raised in the back hand (`wb`); hurt = whole body thrown back, a foot
  off the ground; guard = weapon crosswise, lower; ready lower and wider than idle; Tamsin's pistol is an L
  (7 px barrel, grip) with a muzzle flash on the shot (`flash`); Pell's wand 3x3 crystal and a strike trail;
  Osk's tail shorter and low, his oilskin mustard, fur shadow bluer. Fresh-eyes reads 6 -> 6.5 against "the
  best of the era".
- Battle party r2d: Tamsin's coat is a darker, greyer naval navy (`#121626 #2c3550 #5a6684`, white collar, brass
  buttons) against Mira's sea-blue, decided for battle, field and portrait together (ART_STYLE.md section 2 "Hero
  colour identities"; field palette 3 and the portrait are owned by the sprite and portrait threads, told Dec 15).
  Hurt reads by silhouette: torso and head thrown back, back arm flung up behind, weapon hand dropped with the
  blade trailing down, front arm below the chin (at chest height it crossed the 3/4 face). Open: no hand edits.
- Battle party r3 (milestones/battle-party-r3): blind review before 6/6/6. Attack animation: wind-up hold, smear arc
  (Osk speed lines, Tamsin snap-aim), impact, follow-through (Tamsin recoil and smoke), frames 11-13 in `$F1`;
  per-hero victory with a two-beat pump; solid 2 px blades (diagonal offsets made a ladder), dark-wood harpoon, 9 px
  steel pistol; Tamsin's hair and coat light up a step; dark backdrops lift the outline (`scene_palette`). The
  engine's ground shadows (`BtDrawShadows`) were already there; offline sheets now draw them. Open: KO poses share
  one template; hurt still reads small to reviewers.
- Battle party r4 acting pass (milestones/battle-party-r4): hurt throws both arms back (the forward arm read as an
  attack); KO collapses onto the forearms with the head hung and the weapon dropped (was a flat slab); brows and
  mouths per pose (angry / pain / happy, grit / shout / smile); Tamsin's coat shows a pale lining, brass hem and
  lighter lapels; Osk's KO lies lower (propped, he read as a resting dog).
- Battle party r5 (milestones/battle-party-r5): Tamsin's hair and skin a step lighter (coat as agreed; ART_STYLE 2);
  Osk's harpoon dark red with an amber edge, warm dark trousers, tail shorter and curling up; smears are wedges
  from the hand; per-hero victory beat 2 and per-hero cast poses; Tamsin's wind-up cocked by the shoulder, a 7 px
  muzzle flash.
- Battle party r6 (milestones/battle-party-r6): party slots re-laid as one staggered line (x 172-238, feet
  134-152) so no feet sit on heads and no hero hides under the Arts list or victory panel (battle FX review r3 P1s
  6-7); smears are thin unlined crescents traced by the weapon tip.
- Battle party r6b (blind r6 6/6.5/6): solid tapered crescent smears, victory beat 2 hops 3 px, Pell's cast = wand
  raised high, Tamsin's cast = open palm with a light (pistol lowered), a 7 px pistol with a grip, Tamsin's brow and
  eyes in slate, Osk's victory harpoon behind his head.
- Battle party r6c (sprite review r3 P1-3): slots 24 px apart (x 166-238); hurt/KO frames kept within centre+15 so
  the rightmost hero no longer recoils off screen. Damage-number anchoring and the hurt flash went to the battle FX thread.
- Battle party r7 (coordinator): Tamsin's coat mid #364268 + rim light on both edges; slots 26 px apart (x 160-238);
  Osk's thrust frame lunges with one tapered wake (the two speed lines read as a fork); Tamsin's wind-up crouches
  back with the pistol by her ear and the off hand sighting.
- Battle party r8: Tamsin's crimson sash (palette 15; her near-white highlight folds into the breeches white);
  per-hero hurt (Osk doubles over, Pell thrown back clutching the wand, Tamsin bent with a hand to her side) and
  KO (Pell sat down hard, Tamsin flat on her back); solid battle ground shadows.
  Distinct builds and faces (battle_rig.human_head kind: Mira long face/pointed chin, Pell round head and 2 px
  shorter, Tamsin square jaw, 1 px taller, broader shoulders); victory beat 2 tucks the knees in the hop; Osk's
  victory raises a fist with the harpoon planted behind him. r8c: Pell's and Tamsin's own KOs reverted (blind r8:
  Pell's sit read as resting, Tamsin's back-lying KO as a heap); Osk's cast pose 4 restored (a comment had swallowed it).
- Battle party r9 (key frames): Osk's attack = harpoon drawn back level, lunging thrust, full-extension strike, tip-
  dropping follow-through; Tamsin's = crouch with the pistol by the ear, sweep down with an arc, leaning shot with a
  bigger flash, whole-body recoil with one connected smoke plume; Tamsin's hair raised and swept back so brow and
  eyes show; cloth fold clusters (battle_rig.folds) on Mira, Pell and Tamsin; a knuckle highlight on front fists.
  Blind r9 7/6/6 (milestones/battle-party-r9/review/r9.md).
- Battle party r10 (r9 review fixes): Tamsin's smoke sits on the real muzzle (7 px, was 4 px past it and read as a
  stray square) and drifts back, her recoil arm is clear of the face, victory 7 has no smoke; Osk's wind-up draws
  the harpoon right back past the hip with the body coiled; his victory beat 2 hoists the harpoon high behind the
  head (was a near copy of the planted beat; keep the frame top >= 3 px after HOP); Mira's follow-through carries
  the blade on near level (pointing down read as sheathing).
- Battle party r10b: on dark backdrops (key luma < 70) scene_palette lifts every hero body colour on a gamma
  curve (battle_party.DARK_GAMMA, now 0.72) before the outline lift; party_backdrop_check body contrast +17 on den,
  cave, fort, gate_cave, clock_conduit (blind r9: Tamsin's navy and Osk sank on dark stages).
  Blind r10 6/7/6 (milestones/battle-party-r10/review/r10.md). All three: Tamsin's pistol smear read as a
  hatchet/pistol-whip, so her pose 11 is now the arm snapping out to aim (no smear); Osk's wind-up crouches 2 px
  deeper; his follow-through keeps the shaft level (a dropped tip read as tripping); DARK_GAMMA 0.8 -> 0.72.
- Battle party r11 (coordinator: change method). A hand paint-over Mira prototype lost two blind A/Bs 1-2
  (milestones/battle-party-proto/review/ab.md). Then four targeted asks, each A/B tested by 3 fresh readers,
  all won 3-0 and shipped (milestones/battle-party-r11/review/r11.md): filled bright smear sweep (battle_rig
  arc, thick = 0.6 x weapon length at the blade); overshooting follow-throughs; hurt = thrown back, chin up, face
  clear; weak = one knee down, head hung, weapon planted; Mira's cast = palm out with the light, blade held back.
  The pose overrides live in battle_party.R11 by ask (R11_ON lists the shipped ones), so a loser drops whole.
- Battle party r12 (same method, milestones/battle-party-r12/review/r12.md). Shipped:
  - Osk's wake 6.5 px wide with a light core, and Tamsin's speed lines (`lines` flag on pose 11): 3-0.
  - Pain faces in hurt (tilt 0.15) and Tamsin's flung arm: 2-1.
  - Tamsin's weak frame with her face clear: 3-0.
  - A cast light with a 3x3 core, a ring and 5 px rays (glow_post): 3-0, clearly.
- Battle party r13 (same method, all won 3-0, milestones/battle-party-r13/review/r13.md):
  - Osk's wake is three speed streaks trailing back along the shaft.
  - The cast light takes each hero's colour, and Pell's sits at his wand tip.
  - Hurt adds sweat drops (`sweat` flag, sweat_post).
  - Hurt weapons are knocked off the enemy line.
  - `R11_OFF=ask,...` builds the frames without an ask, for A/B sheets only.
- Battle party r14 (same method, all won, milestones/battle-party-r14/review/r14.md):
  - Osk's attack is a harpoon arc: coiled low, unwinding, then thrust up through the strike (ask `oskatk`, 3-0 clearly).
  - Tamsin draws from the hip and has a heavier 10 px pistol (`tamatk` plus the `pistol` flag, battle_rig.PISTOL_LEN), 3-0.
  - Big victories: Osk punches from a crouch, then leaps with the harpoon up; Tamsin holds the pistol down, smoking,
    then raises it in a jump (`vic`, 3-0).
  - A back-light rim two ramp steps up on the back edge of Tamsin and Mira (`rim` flag, rim_light back2), 2-0-1.
  - Still flagged: legs frozen through Osk's and Tamsin's attacks, first victory beats read hunched, and dark boots
    sink on dark stages.
- Battle party r15: Tamsin's pistol is 8 px and at idle she carries it raised at the chest (`grip` ask and the `short`
  flag), won 2-1 (milestones/battle-party-r15). The 10 px pistol held low read as a sword at real size. Still flagged:
  the motion frame's speed lines read as a cutlass swipe, and the gun is hidden in the wind-up.
- A 3D full-body rig prototype of Tamsin (ray-cast volumes, IK) lost an in-game A/B 3-0 and was not kept in the repo
  (milestones/battle-party-3d/review/ab.md, scripts/).
- Argus/Glass `lag:` warnings are not the party: Argus lag 20 normal, 16 with party uploads off, 20 with no party
  drawn (boss_balance A/B, ROM patched in place); passed to the battle FX thread.
- Osk's field profile is as deep as his front is broad (`FIELD['osk']['depth']`), his back-view head as wide.
- Field heroes from the rig (milestones/battle-party-r1/field): `field_rig.py` builds all 9 frames of the four;
  a fresh-eyes compare shipped the rig only where it won (Osk up/left: snout and ears from the wolf armature; Pell
  down/left: robe outline, strap, eyes clear). Mira and Tamsin stay on fieldcast letters (B scored 5 and 4 vs 7).
  Open: Osk's rig profile is slimmer than his broad front; the rig's step frames move the feet too little.

## Field cast r1 (milestones/field-cast-r1, Dec 14)
- Every field person redrawn by `tools/art/fieldcast.py` to the style guide: about 2.4 heads (10-row head, legs
  16-22), full ink outline, one light from the upper left via a lighting pass (shade on right rims and lower-right
  undersides, hair light on the upper-left crown), hue-shifted palette steps (`fieldcast.palette`).
- Heroes 0-3 use the battle party's ramps; named NPCs their portrait colours (Teo's red knit cap, Vash's skin and
  grey beard, Sallow's blue-grey hood, Ama dark-skinned in a white veil (palette 32), Ilse's wimple, Corvane grey
  under the bicorne, Ambry crimson = canon). Captain Durrow (33) and Wick Aldous (34) have their own sheets (were
  `officer`). Ch8's orla/robed/hollow/liss keep palettes 28-31 in the new kit.
- Pose frames (emotes.py) read `fieldcast.HEAD_ROWS`/`WAIST_ROW`; checked on all 12 pose sheets and in k_abbess.
- Chain Ch1-7 passes on the field cast commit. Open: child and stooped bodies are still small templates; no per-NPC
  faces beyond hair, hats and beards.
- r2: right-facing frames are relit, not mirrored (`RightFrame`, 3 frames a sheet in bank `$87`); Lieutenant Brask
  has his own sheet (palette 35: grizzled, crossbelt, moustache; was `officer`); Orla carries a lit hand lamp
  (`lamp` extra).
- r3 (Dec 15, portrait sweep: every faces.txt speaker next to its field sheet): Hob's brown leather coat; Tamsin's
  darker, greyer navy (ART_STYLE 2, so she separates from Mira); Sallow a mauve hood, Orla a teal keeper's coat,
  the Tidewives a teal hood (portrait). Senn, Ash, Tobiah, Sergeant Brannock, Captain Orme and Hannah had shared
  `varrin_elder2`/`elder`/`officer`/`fishwife`; they now have their own sheets (palettes 36-41), and Durrow's
  Ch5 sea-gate spawn uses `durrow`. Open: generic villagers still share palettes 4-5.
- r4 (sprite review r2, Dec 15): Osk and Pell are fieldcast in all four facings (the `field_rig` profiles mixed two
  body systems) and get relit right frames; Osk's coat is the portrait's brown oilskin; Wick broad, grey and
  bearded; Ash ash-brown in oxblood; Liss hair up and broader (an adult, not a Mira recolour); Nell (42) and the
  village women (43) have their own palettes; the 'lie' pose squeezes the head so the body length reads.
  Enemies: four Warden arms with their own tools (gear, icicle claw, hook, blade), Trench Crab domed with eye
  stalks, Stray Cog one-armed, Lost Keeper a raised lit lantern and torn hem, Tempest Roc fingered primaries with
  lit edges, Drowned Marine kelp and barnacles; enemy lunge 15 px (was 10). Open: hero hurt flash (battle party
  thread).
- r5 (Dec 15): a lone enemy 11+ tiles wide stands left of centre, right edge at most x=136 (`datac.LARGE_W`/
  `LARGE_RIGHT`), so Hermit King, Bilge Queen, Bellwraith, Mire Mother, Index Engine, Hoarfrost and the Warden's
  song phase keep 28 px clear of the party column. Ch7-8 pass: Light Eater raises a mouthed pseudopod, the
  Pendulum has a gridiron rod and a woken clock face on its bob.
- r6 (Ch8 art r2): the Warden pictures are 116x137 (`painted_ch8._warden_picture`, the chair re-painted at 1.1)
  with a case pendulum below the chair that swings (bt_motion pendulum mode, ~10 px at the bob). Orla's song phase
  has its own picture, `warden_boss:song` (wrists clamped, cables from the dial into her, kept lights crowding);
  `warden_boss:clock` (the Warden, eyes open) is built but unused until a formation takes it (Ch8 builder).
- r7 (Ch7 art r2 P2-6): the Long Gun is `navalgun:long` (a four-truck naval carriage; the Ch6 Bombard keeps the
  sledge), the Gun Captain is drawn at 54 px (1.35x; `captain:marine`), Corvane keeps the 60 px human-boss
  allowance, and `meridian_guns` places the Captain between the two guns (pos override) instead of on gun 2.
- r8 (portrait costume pass, Dec 15): Proctor Fenwick has his own sheet (`fenwick`, palette 44 plum, spectacles;
  lantern_1 and the ending), Brannock a red sash (`sash` is now 2 px wide), Tamsin's hair and skin one step lighter
  to match battle. Vash keeps epaulettes and buttons: a gold sash between them read as a 'Z' at 16 px. Orla's song
  picture: a four-value robe with folds, lit brass hair, a warm rim from the dial (Ch8 art r3).
- r9: Pell's hair is `swept` (portrait r9: windswept, off the brow) and Ambry's cap `capback` (pushed back, hair
  showing). The Meridian's gun crews stand by the battery (`gun_captain` palette 45, two `gunner`s palette 46,
  actors 5-7 on gate_meridian_1), and the Hoarfrost has sit/kneel/armsup/hurt poses, both for cutscene staging.
  Sprite bank `$A7` added. The play_ch8 "lag in warden_song" was the meter, not the game: it now counts only taps
  made while `bt_on` (bt_mcur stays set after a battle).

## Sprite review r4 fixes (milestones/sprites-r4, Dec 15)
- P1-1/2: every hero dashes out of the line to the strike mark (`BT_STRIKE_X`) before the swing, holds the coil 7
  frames and the strike 10, and walks back; hero FX at the caster follow `b_offx`, so Tamsin's muzzle flash is in
  front of the party, not on the hero beside her. The swing frames themselves are still the rig's (not hand-drawn).
- P1-3: the Hoarfrost's field sheet is drawn by hand (`tools/art/hoarfrost_field.py`): peaked hood with a dark
  opening and two eyes, coat to the ground, the lantern; `pose 10 sit` seats it in the keeper's chair, back turned.
- P1-4: human bosses (`painted.SWAY`) sway above the hips and lean into their attacks (`bt_motion` mode 3). They
  still have one picture each: no extra frames.
- P2-6: Corvane's battle picture has grey hair like his portrait.
- P2-6: Fenwick's field sprite wears a flat dark cap (`flatcap`) and spectacles (`specs`). Durrow's field sheet
  already has the portrait's grey beard and black cap (checked).
- P2-7: damage numbers sit over each hero's own head (battle FX r6 made the same change and its version is the one kept).
- P2-9: a soft 16 px gutter left of `datac.PARTY_ZONE` in the packing score (gutter pixels 21k -> 5k over all
  formations), lone large bosses right edge 15 tiles, Warden arms a tile further left (`WARDEN_ARM_TX`).
- Open: lie emote (Mira/Tamsin/Pell: a 16x24 cell is too short for a lying body; tries read worse), party slot
  spread (3 px moved 19 more formations into the party zone: reverted), lone 16-tile bosses touch the gutter.
- Ch8 art r15 P1s: each Warden arm carries the tool it is named for, big enough to read at the tip (Wheel = spoked
  brass wheel, Claw = three rimed talons, Hook = brass J hook, Blade = long blade with a brass guard), brass collars
  at the joints and its own posture; collars still sit on the heart drum sockets (Blade Arm pos (13,6): taller, same
  bottom). Orla's sung form has a face (brows, closed lashed eyes, open singing mouth) and a dark outline, and warms
  from icy blue toward lamp-lit cream over the four Sing turns (`enemy_gfx.VERSE_PALS`: 4 extra palettes after hers,
  `BtEnemyPalPtr` adds `bt_verse*32` for `EGFX_ORLA_SONG`; `BtActSing` reloads the palette after each verse).
- Ch8 art r16 P1: the arms' body is dark aged bronze (readers saw steel blue), the tools a brighter gold on top.
- Ch8 art r17 + sprite review r5 P2-5 (four identical necks at 1x; brass camouflage in the brass room): each arm has
  its own build and a tool about twice the size, the Wheel Arm a piston under a 21 px wheel, the Claw Arm a crouched
  elbow with three steel talons fanned open, the Hook Arm a crane mast and jib with the hook on a chain, the Blade
  Arm a steel sword standing tallest. The body is a step darker; steel (cool) is only on talons and blade; the red
  veins are down to a rivet every 12 px. Canvas 24 x 104 (`_ARM_H`); pos [(4,8),(7,10),(10,9),(13,6)], same columns.
- Ch8 art r18 (one small clump at 1x): the arms stand 32 px apart on 4-tile columns (`WARDEN_ARM_TX` 1/5/9/13,
  x 8-135), limbs and tools ~1.4x, each limb its own material (copper Wheel, rimed steel Claw with pale talons,
  gunmetal Hook crane, violet glass Blade) over the shared dark mantle (vent at x 72), double ink outline. Canvas
  32 x 112; pos [(1,7),(5,7),(9,7),(13,4)]. The `anger` emote is a bubble with a four-corner vein (the bare X read
  as a stray mark).
- Ch8 art r19 P2 (the arms crowd Mira): the arms moved one tile left (`WARDEN_ARM_TX` 0/4/8/12, x 0-127, mantle and vent
  centred at x 64), same 32 px spacing; pos [(0,7),(4,7),(8,7),(12,4)].
- Ch8 art r20: the Blade Arm stands upright 3 px further from Mira (root x 9 in its column, centred guard: its lean
  toward her read as crowding); the Hook Arm is pale gunmetal (the dark one sank into the backdrop).

## Sprite review r6 fixes (milestones/sprites-review-r6, Dec 16)
- P1 (bosses didn't act): an enemy using an Art blinks twice (b_flash 16), coils and thrusts (`BtEnemyLunge`: boss
  8 px back, 6-frame hold, +22; others 4 / +16), the Art starts at the peak and it eases back (`BtEnemyBack`) while
  the Art plays (Mode 7 bosses excepted). In `EmBuild` the lunging enemy (bt_cur, b_offx != 0) owns its scanlines
  first (`EmActor`), so a Warden arm named in the caption moves (its neighbours on those lines move with it: one
  BG1 scroll per line) and blinks. Face/pendulum poses are the battle FX thread's (bt_mode7).
- P2: Tamsin fires from `BT_SHOOT_X` (136, just in front of Mira), not point-blank into the enemy.
- P2: Orla's song face has peaceful closed lids and a small singing mouth (no dark brows, lashes or ring: read as
  a scream mask); `VERSE_PALS` turns the hue the long way, blue -> lavender -> rose -> lamp gold (a straight blend
  passed through grey).
- P2: the Warden arms' shared back is higher and thicker over the core (`_mantle_y` 116 + 0.006 dX^2); Hook pos (8,6).
- P2: the Rime keeper's chair is its own prop (`keeper_chair`, palette 27, actor 15 in r6_top_init and when the
  Hoarfrost rises), so it stays when the Hoarfrost stands.
- P2: `lie` is drawn by hand in profile (emotes.HUMAN_LIE: boots left, face up at the right, hair on the floor).
- Open: late-game palette swaps (knights, wisps, keepers, louses), hound field sheet.

## Sprite review r7 fixes (milestones/sprites-r7, Dec 16)
- P1: a boss whose picture shares scanlines with another living enemy (the Warden arms, side by side) no longer
  lunges (one BG1 scroll per line dragged its neighbours): it blinks twice and holds the beat (`BtSharesLines` in
  `BtEnemyLunge`). Plain attacks use the same `BtEnemyLunge`/`BtEnemyBack` as Arts, so "Warden attacks!" gets the
  same tell. Minor enemies still lunge (a neighbour jostles a few px).
- P1: the Hoarfrost's seated frame is hood and shoulders only (hoarfrost_field `sit()`, no chair of its own), so the
  `keeper_chair` prop is the one chair seen; on rising he steps down one tile off it instead of a second chair
  being spawned.
- P2: Tamsin dashes to `BT_SHOOT_X` at 16 px a frame and heroes walk back at 12, so nobody lingers across Mira.
- P2: Orla's verse palettes go cold blue -> pale neutral -> straw -> lamp gold (two RGB blends), no pink step.
- Ch8 art r23: the Warden arms moved a tile right (`WARDEN_ARM_TX` 1/5/9/13, x 8-135, mantle crown `_ARM_MID` 72;
  warden_arms pos to match), so the Wheel Arm clears the screen edge; wheel and claw fan stay inside their own 4
  columns, leaving a gap between arms. The sung Orla's dial hands hang behind her body and her two cables run from
  the dial's sides to the wrist clamps (hands and head cables read as spokes through her face); her chest has no
  cold grey chevron.
- P1: Corvane has drawn attack frames: a wind-up (leaning back, sword raised over his shoulder) and a lunge (arm and
  blade at full stretch), swapped in during his coil and thrust (painted.POSES, `BtEnemyPose`; FORMATS.md "Enemy
  attack poses").
- P2: the sung Orla stands a tile further from the left edge (warden_song pos (3, 2)); the dark pillar there hid
  her arms. Field colours follow the portraits: Rhee's rust shawl covers her shoulders and chest (fieldcast
  'shawl'), Orme's cap is black (palette 40 trousers), Novice Ama's veil is pale grey (palette 32).
- Ch8 art r24: Orla's verse palettes are four hand-picked steps (ice, pale dawn, straw, lamp gold; the blended
  middle was a dead grey), the sung dress keeps two soft folds (the dark iron folds read as bars), her closed lids
  are softer, and the Blade Arm's tip ends 8 px lower, clear of the message window. (r24's arms/hands frames were
  from a build without PR 214: a fresh build of 961986c2 has the arms at x 8 and no hands over her.)
- Corvane's scale was measured in game: about 48 px to Mira's 33 (1.45x), inside the 1.5x boss allowance.
- Open: the Warden face pose and Orla's '+' sparkles (battle FX thread), overlap/edge crops, boss scale, portrait colours, late-enemy reuse.
- Ch8 art r22: in Orla's sung picture the cables run from the dial rim to her shoulders outside her silhouette and
  the stopped hands rise behind her head (two cables and the minute hand crossed her face like cracked glass).


## Ch8 art r32 sprite fixes (milestones/ch8-art-r32, Dec 17)
- Sung face: the r31 open eyes lost the blind A/B 1-2, so the r30 features are back (closed lids with lashes, dark
  brows, far cheek and jaw shade, chin and nose shade, the open mouth) in r31's skin colours that warm per verse; the
  sung dial is darker pewter (`#788294`), so her pale skin no longer sits on a pale dial.
- Wheel Arm limb is ivory enamel (the copper sank into the bronze gears). The release is the battle FX thread's
  (mosaic down after the erase).

## Ch8 art r31 sprite fixes (milestones/ch8-art-r31, Dec 16)
- Sung Orla's face redrawn (third round of "flat mask"): her skin has its own colours (palette 9 shade, 10 mid; the
  clamps and pendulum keep to iron 8 and 11 when sung) that enemy_gfx VERSE_PALS warm with the gown, cool and pale
  at verse 0 to lamp-lit at verse 4; open raised eyes with whites (13) and dark irises under a lid line, brows, a
  shaded far cheek and jaw, an open mouth; the sung dial is a mid pewter (`#9ca6b8`), darker than her skin.
- Release (`bd_release`): as the lights leave her she dims toward the housing's dark brown (paltint 10,6,3 over
  70 frames), the mosaic gathers her into blocks, and she is erased at t=100, after every glint has ended (t=94).
- Wheel Arm: wheel at cx 18, R 10, 3 px clear of the screen's left edge.

## Ch8 art r30 sprite fixes (milestones/ch8-art-r30, Dec 16)
- Sung Orla: the sung dial face is cool pewter (`#c4ccd8`), so her warm gold face and the warming robe stand off it
  (the face read as a mask in the halo's hue); darker brows, a wider open mouth.
- Release (`bd_release`): she melts into blocks of light (BG1 mosaic to 12 over 24 frames; she is the only enemy
  left) and is erased at full mosaic, so the throne goes with her (the line shred read as a raster tear); a softer
  wash (4,2,0) so the finale bloom stays the first big light; the release glints end before the erase.
- Hook swings back less and the Claw's talons stop at x 23: 10 px between them.

## Sprite review r10 fixes (milestones/sprites-r10, Dec 16)
- P1: the kneel is a real kneel, 6 px lower than standing (emotes `KNEEL_DROP`), and the party (Mira, Osk, Pell,
  Tamsin) has up and side kneel frames: `pose X kneel` picks by the actor's facing (stage.asm StPose,
  `KneelDirFrame`). So Mira kneeling by Orla's chair shows her back, on one knee. NPC kneels stay down view (the
  sprite banks are full).
- P1: the Wheel Arm winds up (the piston crouches 9 px and the wheel turns back against its spin), then drives up.
- P2: the sung Orla's hair is dark bronze, so her gold face stands apart from it.
- Open: Hoarfrost chair, Corvane spark/flash (battle FX), large bosses near the party, late palette swaps.

## Ch8 art r29 sprite fixes (milestones/ch8-art-r29, Dec 16)
- Hook Arm limb is verdigris bronze (grey gunmetal blended into the grey pillar behind it).
- Sung Orla's head is drawn 1.3x about the chin (the_warden `T`/`S`/`L` helpers), so the face is ~17 px tall at 1x,
  with a lash under each lid and a lit lip line.
- Her release (`bd_release`) dissolves her upward over 32 frames (`shred 32 2`) before the erase (it was a hard
  cut), and its glints (`release_spk`) start lower on her robe. Arms are still within x 8-129 (PARTY_ZONE).

## Ch8 art r28 sprite fixes (milestones/ch8-art-r28, Dec 16)
- Sung Orla: the face has form (far cheek and jaw shaded, lit cheek, a fringe on the brow, a lock framing the far
  side, lashes), the dial's 3/4/8/9 o'clock ticks are left out behind her, the kept lights live 18 frames (one
  floated alone above XII) (the release tint is the battle FX thread's warm 6,3,0).
- Warden arms: 5-7 px gaps between every limb (the hook hangs 4 px further in and swings inside its own columns,
  the Blade Arm stands at sx 11 with a narrower guard, the Claw's talons stop at x 25).

## Kneel pose with legs and feet (John's playtest via staging, Dec 16)
- emotes `kneel` (every sheet that kneels: the party, Vash, Brannock, Wick, Hannah, Hoarfrost) keeps the belt, one
  row of coat tails, then the standing frame's knees (turned out a pixel), boots, ink and shadow on the same ground
  rows, 3 px lower. The old frame kept two leg rows, dropped the boots and floated a pixel, so Mira's feet vanished.

## Ch8 art r27 sprite fixes (milestones/ch8-art-r27, Dec 16)
- Sung verses: sing2/sing3 swell the whole stage softly (no `W_COLUMN` window, which drew a hard-edged box through
  Orla's face); the kept lights are a new pale gold `LIGHT` shape rising from her chest and head (the `EMBER`'s red
  pixel read as specks on her dress).
- Warden arms: the Hook is red-hot iron (gold vanished on the gold gears), the Claw's talons stop 3 px sooner, and the
  backdrop's left piston rod is iron (the bright gold rod read as a sliver of the Wheel Arm left behind).

## Ch8 art r26 sprite fixes (milestones/ch8-art-r26, Dec 16)
- Sung Orla: a dark brass edge round her head, a pale gold face, dark lids, brows and mouth (it had little contrast
  on the cream dial); no kept-light specks on the dress and no cables (they read as noise and cage bars); the four
  folded legs are dark brass when sung, not navy.
- The verse glow is softer (sing3 peak 11,9,4, sing4 8,6,2 then 11,8,3) and Orla's release (`bd_release`) lifts the
  stage 7,6,4 and lerps her palette over 160 frames, so she is ~40% gold when erased and keeps her face and dress
  (it was a flat white-yellow shape).
- Wheel Arm: copper teeth, a dark iron rim and bright brass spokes, so it stands off the gold gears behind it.
- Open: the arms are still within x 8-135 (PARTY_ZONE limits spreading them).

## Sprite review r9 fixes (milestones/sprites-r9, Dec 16)
- P1: an arm's hit flash whitens only its own limb colours (`EnemyFlashFrom`, enemy_gfx `FLASH_FROM`: the arms
  start at palette index 5, so the shared dark mantle and vent no longer grey into a see-through box).
- P1: the arms' attacks reach the party: the Wheel throws a cog ring, the Claw rakes three frost shards and the Hook
  swings its bob to the target (`EnemyHitTable` pairs gfx id -> FX_HIT_WHEEL/CLAW/HOOK in battle_fx). A posed enemy
  now holds its strike pose until the hit effect ends, then eases back (`BtCastAnim`), so the hit lands while the
  arm is still out. The Hook's three poses differ (chain drawn to the eye at rest / swung back / thrown up).
- P2: knockback is 3 px back and 2 px down (min(3, b_hit/4)), so a hit hero no longer covers the one behind.
  Tamsin shoots straight from her place (no forward strike step).
- P2: the middle song verses are cream and straw instead of khaki (VERSE 2/3).
- Open: chair look while fading in, muzzle flash on Osk, MISS after the hit flash (battle FX), late reuse.

## Sprite review r8 fixes (milestones/sprites-r8 + Ch8 art r25, Dec 16)
- P1: each Warden arm acts with drawn poses inside its own columns (painted_ch8 `_warden_arm(kind, pose)`): the
  wheel turns and its piston drives, the claw rears and rakes, the hook swings back and up, the sword tilts back
  and cuts. Pose tiles reuse the base picture's (enemy_gfx), so the four arms and their eight poses fit in 298
  tiles. warden_arms `bottom=18` makes datac align every picture's bottom row (the Blade Arm had floated a tile
  after PR 220).
- P1: a hit hero is knocked back 6 px and eases home over the 16-frame hurt (`BtDrawMember`, b_hit / 2).
- P1: the Hoarfrost stays seated until it rises (no turn that stood it on the chair), its seated frame shows the
  hood, ice hands on the armrests and the lantern, and it steps off the chair while "rises out of the chair" shows
  (`walk 10 down1`).
- P2: Corvane holds the thrust 6 frames and eases back 3 px a frame (`BtEnemyBack` for posed enemies). Tamsin fires
  from her own place (no dash: every dash crossed Mira; `BT_SHOOT_X` removed).
- P2: the sung Orla's face is painted in colours the verses don't touch (cream, pale gold, a brass edge), with
  2-pixel lids and a small round mouth; no hair strands over it and no dark seams on the robe (r25: blood drips).

## Sprite review r5 fixes (milestones/sprites-review-r5, Dec 16)
- P1-1: the dash ends 30 px in front of Mira's slot (`BT_STRIKE_X` 116, was 150 inside her slot), and the hero out of
  the line is drawn first in OAM (`BtDrawSprites`), so runners pass over the heroes instead of merging with them.
- P1-2: bosses (BF_BOSS) coil 8 px with a 6-frame hold and thrust to +22 px (SWAY bosses lean with it); the return
  is 5 px a frame. The Warden face's attack pose is the battle FX thread's (bt_mode7.asm).
- P2-4: Hoarfrost field face = a cold blue glow and two bright eyes in a dark hood opening, no brown scarf band; the
  chair back is a wide solid panel with a top rail and finials (the slats read as a ladder).
- P2-6: Tamsin's field hair is silver-grey like her portrait (palette 3 hair #8e8ab0).
- Passed on: Pell's orange hurt frame (battle FX hurt tint), Warden face pose (battle FX). Open: lie emote, NPC
  emotes, late-game palette swaps.

## Sprite review r1 fixes (milestones/sprites-r1, fixes in milestones/sprites-fix-r1, Dec 14)
- P1-1: the 12 Ch6 tower enemies that were sculpt placeholders (Magma Crab, Salamander, Coral Golem, Storm Gull,
  Volt Jelly, Gale Harpy, Prism Wisp/Reflection, Glass Golem, Mirror Knight, Bog Toad, Mire Leech, Peat Shambler)
  are painted in `tools/art/painted_ch6b.py`, and so is the Rime frost trio (Ice Wisp and Rime Walker are rimed
  recolours of the Prism Wisp and Mirror Knight, the Rime Seal is new). Still sculpt and not reachable: seabed and
  clock groups, Admiral Corvane, the Warden (Ch7-8 builders).
- P1-2: battle party in a 2-column checker (`PartyPosX` 186/224, feet 92/113/134/152 since the UI round 3 relayout); step-forward 14 px.
- P1-3: skirts and coats walk on 3 frames (`chars._hem_step`), all grown-ups bob 1 px (`chars.bob`).
- P1-4: Teo has a diver's mask and his own build (not Pell's sheet), Wren a white veil (not Sallow's hood), Ada and
  Nell no longer clone villagers, Hask's Varrin wear brown/silver/dark/grizzled fur and their own clothes.
- P2-5 (part): a 2 px mouth on every down frame; hooded eyes moved in from the hood. P2-8 (part): Proctor-General
  redrawn at 66x88 (was the Proctor recoloured), Captain Orme has his own picture (`captain:orme`).
- Part 2 (Dec 14): battle weapons 2 px wide; a real stoop (head sunk and forward, hump); Vash's beard open at the
  mouth; Ambry a black scholar's cap and crimson coat (palette 26); the hound's front view is a dog (drop ears,
  muzzle); the Index Engine redrawn as a 3/4-view brass cabinet (104x100) and the Bilge Queen reared in an arch;
  enemy motion (P3-10): breathing, hover bob, attack lunge and hit shake via HDMA ch3 (bt_motion.asm).
- Ch7-8 pictures (Dec 14): the seabed four, Admiral Corvane (human cap), the five clock enemies, three light-well
  strays, the Regulator, the Warden (Orla in the keeper's chair) and her four arms painted (painted_ch7b.py,
  painted_ch8.py); P3-11: the rays redrawn as kites seen from above (sand/mire/night follow), knights' barnacles
  as crusts. Open: emote frames (P2-6) and portraits (P2-7) are the portraits thread's. The Folio Golem's stripes are fixed (field cast r1): standing spines with tooled bands and uneven tops in three shelves, flat stacks with ruled page blocks for legs.
  Enemy gfx banks ~90% full before Ch8's new keys (governor, strays, arms add ~9.5 KB).

## Chapter 6 story review r1 fixes (milestones/ch6-story-r1, Dec 14)
- P1 1-6 in ch6.evt: the shards went to the Meridian, went dark aboard and were sent back under seal (Tamsin; the
  Gale order matches); the Hask confession now matches Ch2 and canon C3/M5 (coin for rowing the snuffer crates, the
  chart sold to Hob in the spring, Corvane's warning); the fortnight (the Meridian aground on a mud bar, Hob's bed
  scene); Corvane says why he is at Gale Rock and "twice in a month"; Gale gated on SKERRY_LIT; "forty in nineteen
  years".
- P2/P3: Hob has a line after GALE_LIT (the stars); Hask elders each speak for themselves, Maro and Senn away until
  the Skerry relight (`ELDERS_AWAY`); the lashed door explained; Tamsin's Brindle wording; Skerry relight fades in;
  "Father" not "Hob"; Private Ash renamed Pike; Master Quine; Tamsin's line after the order goes wrong; Mira notices
  Corvane's repeated line; the debug `w6_tower_flags` script removed. Mire items (P1 7, P3 15/16/21) are with the
  Mire Light's builder.

## Chapter 7: the Seabed Gate, milestone 2 (first pass, built Dec 14)
- Rooms (ts_tower_gate.py; tilesets `gate_ship`, `gate_mouth`): `gate_meridian_1` (the gun deck: an oak ellipse in
  the held sea, rails, six cannons run out north, the gangway from the sluice halls' north door) and
  `gate_meridian_top` (the quarterdeck, the great lamp `lamp_decal('mire')`), both on the `gate_ship` dress (planks
  through `TF.FLOORS['peat']`, rail ring from `ship=True`, gangway gap from `gaps`); `gate_mouth` (two islands, the
  camp fire, kitbags; the north arch warps to clock_escapement 3,12).
- Script (ch7.evt `c7_deck_init`..`c7_sutler`): Lieutenant Brask stands his marines down (two answers, G7_DECK); the
  stern battery (formation `meridian_guns`: two Long Guns + a Gun Captain, drops Keeper Ring) at the stern ladder;
  Corvane's duel (L41, `corvane`, song corvane_duel, drops Tidewarden), then the Key Light: he gives Tamsin his
  pistols (`give corvane_arms`) and asks her to hand Imogen the letter herself, opens the lamp into the Gate's mouth
  (lightbeam, fadewhite) and stays with his ship. He learns that starving the thing made it hungrier; he does not
  say why the Gate was sealed (Ch8 canon). The camp at the mouth (whole party, the longest camp), shrine, sutler
  (`shop gate_camp`), C7_END.
- Enemies: `meridian` group (Meridian Marine, Deck Captain, Meridian Bosun, L38-39) on the gun deck.
- Test: play_ch7.py runs `play_meridian` after the sluice halls and saves build/ch7.state (for play_ch8);
  `LS_CH7_M2=1 python3 tools/emu/play_ch7.py` runs milestone 2 alone from a New Game fixture at L40 (play_ch8's set-up).
  Standalone: 5 fights, battery and Corvane won, party leaves at L41; ~12 min with reading.
- Play review r1 fixes (milestones/ch7-play-r1/, Dec 15): the sluice halls and the gun deck are `encrare` (half the
  fights: the chain met Corvane at L44, now near L41); the gun deck goes `calm` once Brask stands the crew down
  (G7_DECK, also on re-entry); the battery (Long Gun 1.7x HP, Gun Captain 2.1x) and Corvane (3.5x HP, 1.35x
  strength) are harder, measured with boss_balance over 12 seeds; the sluice's north walk now runs from the west
  island and rises only with Lock shut and Turn back (G7_SN = L3 and not L2), so 1-2-3 in order leaves the party on
  the east island and they must cross back and undo Turn. The halls are padded by 5 rows (ch7.py SLUICE_PAD); two
  drowned columns and the scum patch went to fit the extra slab tiles in gate_hi's 1,024.
- The hold and more chests (play review r1 P2, Dec 15): the gun deck's grate (26-27,14, script c7_hatch, after Brask
  stands the crew down) drops into the Meridian's hold (map gate_meridian_hold, painted room `gate_meridian_hold`,
  tileset gate_hold, `dark`). Mattock and Varley, the two marines Ibbs names on the causeway (c7_marine now speaks as
  Ibbs), stand drowned in the hold; talking to them is a gate3 fight, then the coats scene (G7_HOLD). Chapter chests
  went from three to six: smelling salts x3 on the gun deck (13,17), Starwater in the hold (20,13), tide draught x2 on
  the Lock island (28, 17+pad). The bot does not visit the hold.
- Not done: the guns as showcase #10 (gun ports as sprite targets; the battery is the bombard picture for now);
  Corvane's half-HP lamp phase; the optional reliquary; a listing deck. (The deck backdrops `meridian`
  and `meridian_qd`, the hull redraw (bow and stern ends) and play_ch8 chaining from ch7.state are done.)

## Chapter 7: the Seabed Gate, milestone 1 (first pass, built Dec 14)
- Opening: `c7_home` (assets/scripts/ch7.evt), called from s6_tolle_init after `b6_home` once CH6_END is set (the
  Ch6 builder adds the call): the tide surged and went out further; the Meridian has gone down into the Gate's basin.
- The way down: a crack in the Hermit King's den (gull_boss 17,13, `c7_crack`), open once CH6_END is set.
- Rooms (tools/art/ts_tower_gate.py, tilesets `gate_cave/lo/mid/hi`; maps tools/maps/ch7.py): gull_4 (the drained
  deep, wet rock, shrine, chest), gate_stair (the Drowned Stair, caustic light: showcase #13), gate_causeway (the
  Meridian's hull, a loyal marine Tamsin sends home, shrine), gate_sluice (three levers, two basins: Inflow, Turn,
  Lock; west walk = L1 and not L2, east = L1 and L2, north = L3; any lever undoes itself, no softlock).
- Enemies: the seabed set re-levelled to L38-40 (party arrives L39-41), new Caustic Ray (L39, sea-glass recolour of
  the Mire Ray, tools/art/painted_ch7.py); groups `gate`, `gate_cave`, `gate_quiet`.
- Test: tools/emu/play_ch7.py (chains from ch6_rime.state when play_ch6_rime.py exists; until then from
  ch6_lantern.state with CH6_END set by hand, sailing to Brindle). Ends at the gangway (C7_M1), saves ch7_m1.state.
- Not done in milestone 1 (milestone 2 above did the decks, guns, duel and camp): the Meridian's decks, the guns boss (showcase #10), Corvane's duel and his sacrifice, the
  gate_mouth camp, the optional reliquary; lever sprites don't show their state; the seabed backdrop is still the
  old one-palette picture; the Caustic Ray is not translucent yet. The stair, causeway and sluice play `gate` (audio thread, Dec 14); `meridian`, `meridian_guns` and `corvane_duel` are ready for M2.
- ROM space: the Rime and Gate tilesets didn't fit the tileset banks, so tiles are LZSS-compressed now (decoded at
  map load into `$7FC000`): 33 of 55 banks, about 780 KB free for Chapter 8. Mire lamp room: the reed-bound lens.
- Fixes in the same commit: copytile no longer draws off-screen cells into the wrapped tilemap (the Lantern's phantom
  portcullis and mirrors, review r2 P1); open water (`bog`) is SOLID, so the Mire's plain bog cells can't be walked
  on any more; the Lantern dock opens on MIRE_LIT (taking it first wiped at L32-33); fog maps hide distant chests and
  NPCs only while fog_lv > 0 (a fully lit Mire floor showed nothing). Seabed packs retuned (angler, eel, marine).
- Chain fixes (Dec 14): the sluice halls nearly wiped a L42 party, so the Angler, Marine and Caustic Ray are gentler
  (no more poison Sting), gate3 is two Marines, and there are two shrines: by the gangway (21,34) and on the Turn
  lever's island (4,25), which is cut off once the west walk sinks. Mira's long sleep before the Rime (b6_home) heals.
- Veil/Mire r2 (Dec 14): Mire fog steps per lamp, darker outside: 3 lamps out = FOG_C0D (deep), 2 = FOG_C0, 1 = thin,
  0 = clear (FogLift all 0). lantern_2 has four mirrors laid out by search so that turning mirrors one at a time,
  keeping only turns that light more, never solves it (veil r1 "trivial mirrors"); lantern_3 (two prisms) still has
  no such layout (a 4-mirror search found none); the Lantern bot rests at each floor's shrine.
- Banks: LZSS freed TS_BANKS' tail: `$FA-FB` are script spill (scriptc SPILL_BANKS), battle effects took
  `$FE` (so it left SPILL_BANKS). Art rules: docs/ART_STYLE.md (style review r1).

## Chapter 6: the Mire Light (tier 2, first pass, built Dec 14)
- Art review r1 fixes (Dec 14): the mire_2 sawtooth boards were an engine bug (mt_buf, GOTCHAS); boards two lamps
  share get a variant per lit set (`mix_*` alts, a flag tree in tw_mire_<n>_<g>); thick fog is a dark green-grey
  (FOG_C0, ch2 mode 2), thin adds nothing under the banks, thick 3/5 (`FogLift`); still NPCs with a script and
  chests farther than `FOG_SEE` (72 px) from Mira are not drawn on fog maps (lit marker posts and bog-lights are).
  Sallow's "every day this month" fixed. Still open: soft lantern edge, x-varied banks, the wall rim in fog, mud
  wallpaper, the lamp-room lamp (lamp_decal('mire') from the art thread).
- 5 painted rooms (tools/art/ts_tower_mire.py, five tilesets `mire_out/in/mid/hi/lamp`), maps tools/maps/ch6_mire.py,
  script assets/scripts/ch6_mire.evt (~3,000 words, flags in its header), dock `mire` in m7world DOCKS.
- The isle: the round tower stump standing in the bog, a causeway to the jetty, Sister Wren waiting, a shrine.
- Fog floors (map flag `fog`, showcase #11): three floors of black bog with boardwalks; three marker posts each
  (`m6_lamp_<n><g>`): lighting one raises its sunken boards and thins the fog (thick, thick, thin, clear). Bog-lights
  (moving lantern sprites) hang over false spurs; one spur ends in an ambush, one in a chest. Floor 2 is the
  feeding room (the well, the baskets: forty years of feeding the thing in the bog); floor 3 is Mother Sallow.
- The lamp room: the Mire Mother (L33, 3.2x HP, ~93-95% at party L32-34 in balance.py; the party arrives at L32-34 after Gale Rock) comes up through the cistern
  grate. New status `swallow` (ST_SWALLOW, enemy art Swallow): the member vanishes, can't be targeted, takes the
  poison tick each round, keeps acting; any fire hit on an enemy frees them. Sallow lights the lamp with Mira's
  hand on hers; MIRE_LIT, FLOAT_HULL (the yacht sails on water from then on).
- Mire enemies raised to L31-33 (Bog Toad, Mire Leech, Peat Shambler); group `mire_quiet` for the isle and lamp room.
- Test: tools/emu/play_ch6_mire.py (`play_mire(p)` for play_ch6.py; on its own it runs from ch6_end.state).
- Not done: the optional `mire_hollow`; a dedicated wisp sprite (bog-lights reuse the lantern sprite); Wren and
  Sallow's lines after the relight on the world map; the fog's lantern disc reads slightly darker than the misty
  ring around it (math is off inside the inner circle by design); bsnes check of the fog.

## Chapter 5 review r1 fixes (docs/reviews/ch5-r1.md, Dec 14)
- Fix 1, battle palette corruption (blue dots / green lines on fort backdrops with a party of four): the first
  frames after `BtInit` carry a long NMI, and an HDMA channel enabled late starts mid-frame and scribbles CGRAM.
  `StartBattle` now waits two frames under black and re-uploads the palette before `FadeIn`; `BtInit` also clears
  the window registers, MOSAIC and SETINI (GOTCHAS).
- Fix 2, Mode 7 banner: lines 0-31 (0-63 while a list is up) stay Mode 1, so "Enemies appear!", art, action
  (Beam Sweep) and target names show; the lens moved down to line 97 and the formation's positions with it.
- Fix 3, night tint: half ADD toward a deep blue-grey (c/2 + fixed/2) on BG1 BG2 OBJ, so detail survives and
  sprites in palettes 4-7 are tinted with the scene; after the signal the same maps use a paler dawn. The
  prologue (also `night`) gets the new look. Not done: light pools around lamps.
- Fix 4, story: five towers / five boatloads of marines (not twelve lamps); dawn is real (dawn tint after
  `SIGNAL_DONE`, "the last stars ... already paling" after the Argus); Hob crawls behind a gun carriage himself,
  so Osk fighting is right; Tamsin stands silent by the door at the interview; Hob heard about the Archive from
  the marines ("Vash talks most"); Vash says three nights.
- Fix 5, climax in play: the Argus fight now ends with `ARGUS_BROKEN`; the broken beam keeps sweeping and the
  player walks to the turret stair by the keep door (yard 22,9 / 25,9; the west and north walls are the safe
  route, the beam throws you back to the west wall if it catches you) and hauls the lever three times
  (`f5_lever`, `ARGUS_BEATEN`). Hob's wound is still staged before the fight (the mid-fight cutscene needs a
  battle-script hook).
- Fix 6, balance: `PartyJoin` raises a late joiner to the party's average level (`PartyCatchUp`); PLAN section 2
  re-banded (Ch5 L24-28, Ch6+ +4); Ch5 enemies' xp 0.55 -> 1.0 because fix 9 removed the yard's random fights;
  the Argus HP x3.0 -> x2.7.
- Fix 9/10: the yard is `fort_quiet` (the beam is the only source of yard fights); the beam holds still while a
  script runs and restarts from its left end after.
- Fix 8 (part): the blue compass rose is gone from the yard (an iron traverse ring) and the keep hall (a striped
  runner); Corvane's quarters get a small plain cloth, the barracks straw instead of a rug (the chart room keeps
  the Admiralty lattice rug); each halyard shows its flag folded on the cleat; the Argus lens has a crack, a soot
  streak, a maker's plate and two lost rivets so the turn reads. Not done: an Argus tower on the yard wall, pipe-like rims, room clutter, signal floors 2/top look alike.
- Fix 7 (part): four marines' bunks in the barracks tell night nought from below (letter, dice, Bryce's boots,
  a whittled lamp). SFX: bell for the alarm and the wrong hoist, fire for Pell's page, new `chain` (portcullis,
  lever) and `cannon` (the Meridian's gun). Still short of the 75-minute plan: see "Not done yet" above.
- Test: chain Ch1-5 passes (exit 0, after merging dev); play_ch5 L23 -> L26 in 19 fights with no grind, the Argus
  won with all four up. play_ch4 turns back to the shelter at 75% HP (was 65%): the road packs wiped the pair once
  the RNG shifted.

## Chapter 5 review r2 fixes (milestones/ch5-r2 in project files, Dec 14)

- Level-up: the stat gains are a second banner message after "X reached level N!" (they were fixed text on row 2,
  under the VWF line, so they overlapped in every battle).
- Night: the fort's outdoor tilesets (and the Shoals' new seabed_shoals) bake the night into their palettes
  (`ts.night`, ARCHITECTURE "Baked night"); the old half-add fog is gone there. Braziers and the Shoals shrine and
  Kestrel lamps throw warm pools (shafts.py `lamp()`); braziers burn with a taller flame. After the signal the
  baked maps get a small dawn lift.
- The Argus is drawn: a granite tower with a gallery, lantern house and the great lens, on the yard's north wall over
  the keep gate (`ts_fort.argus_tower`); the searchlight now sweeps from its lens (world 392,80).
- The lever: three held-A hauls (new script op `haul GAIN KICK`: a 14-cell bar fills while A is held and sinks when
  it isn't; every 32 held frames the engine jerks it back with a clank; the searchlight gutters more the further the
  lever comes; the third haul is the whole party). Afterwards the yard reloads at dawn with the beam off.
- Content: the Kestrel's cabin (side map `kestrel` through the beached cutter's hatch: a nest fight, the lamp Bryce
  keeps lit, her log with the six crew and their ports, flag `KESTREL_LOG` for the crew quest); Tamsin's bunk has
  three camp scenes (Osk; after Pell, the lamp table and the Kestrel, paid off if the log was read; after the
  signal tower, Mira and Tamsin on Brindle); party talk on the causeway and below the chart room; three watch
  hounds in the kennels (new field sprite, gone after the kennel fight); the marines wear the navy coat, black shako
  and white crossbelts (new field sprite `marine`); Bryce's boots line follows `S5_PICKET`; Vash stands behind his
  marines (formation `pos`).
- Split: the Shoals map redraw is done by the Flats/cave art thread, the fort interiors' furnishing by the archive
  art thread.
- Still open from r2: Hob's wound mid-fight (needs a battle-script hook).

## Chapter 5 review r2 fixes, part 2 (Dec 14)
- Guard sight cones (field/sight.asm, mapc `+watch`): the yard marines, the cell guards and the Shoals picket look
  up to 4 cells ahead in a cone (one cell wide at 2, two at 4); crates, guns and walls on the line hide the party.
  Spotted, the guard's script runs (a fight, the guard sent off), then 3 s grace. No visible cone: read a guard by
  which way it faces.
- Hob follows the party from the oubliette until the Argus scene (`FollowerTable`, a non-solid actor in the highest
  free slot that steps into the cell the player left). Talking to him: two short exchanges (`f5_hob_walk`, HOB_W1/2).
- The Argus turret: a colour-window silhouette (yoke arms with square capitals and trunnion pins, gallery, coursed
  drum) darkened out of the sky by HDMA ch3 under the Mode 7 lens. Beam Sweep and Lens Flare light a cone from the
  lens to the party instead of whitening the screen.
- The casemate backdrop has a dawn version (bdscenes `fort(dawn=True)`, backdrops `dawn_record`): after SIGNAL_DONE
  fort fights show a dawn sky with no stars (same tiles, refitted palette + sky table).
- Reading time: every play script now prints `reading:` (180 wpm + 1 s a box, counted from the text boxes the run
  actually shows) and the total carries through the chain. Chain on this build (scripted field time excludes battles):

  | Chapter | scripted | reading | with reading | fights |
  |---|---|---|---|---|
  | 1 | 7.0 | 8.7 | 15.7 | 53 |
  | 2 | 5.6 | 13.6 | 19.2 | 29 |
  | 3 | 6.2 | 16.9 | 23.1 | 52 |
  | 4 | 5.1 | 24.1 | 29.3 | 45 |
  | 5 | 4.0 | 49.6 | 53.6 | 26 |
  | Ch1-5 | 27.9 | 112.9 | 140.9 | 205 |

  Battles come on top (a human fight is roughly 30-60 s, so 200 fights add ~1.5-3 h). Ch5 is ~54 min plus 26
  fights (~15-25 min) against the plan's 75 min. Reading varies by a few minutes between runs (catches, retreats).

## Chapter 5 field art and the Ch6 shore maps (Ch5 r2 open art, Dec 14; shots milestones/ch5-field-art)
- Fort yard: pitched slate roofs on the barracks and armoury blocks (`ts_fort.gable_roof` decal; the flat roof read
  as an empty tray), a drill ground of straw men, a hand cart, stores under a tarp, the musket rack, a trough,
  sandbags. The parade square, the marines' beats (x14, x41, y16) and the gate lanes stay open.
- Fort gate: the two big mud ellipses (read as pits at night) are gone; puddles by the road, sandbagged posts at the
  bastions' feet, a cart at the gate, a tarp stack, a barrel.
- Seagate: a quay over the mud where the sea was (`quay_kerb` decal with steps down, floor kind `mud`), bollards, a
  boat on its side in the mud, a heaped net, the tide's last puddles.
  Dec 15 (ch5-6 field art r1 #16): a timber slipway down from the steps sinking into the mud, tide and wrack
  lines in short runs below the quay (inlays `slip`, `tide`), rust-dark mooring rings on the quay face. fort_sea
  is at 976/1024 tiles: every marked mud cell is unique, so keep basin detail in short runs.
- The Kestrel's cabin is painted (`ts_fort` room `kestrel`, tileset `fort_kestrel`): hull frames and strakes
  (wall kind `hull`), three brass ports, Tamsin's table and log, the sea chest, the cot, cargo shifted when she
  heeled, the nest in the straw, the moon down the hatch. Signs and triggers kept; the chest moved to (13, 8).
- The Shoals: the causeway's interior cells vary (`full@1..3`, `ts_seabed.broken_slab_var`), so straight runs no
  longer repeat every 16 px (the 2:1 slope pieces still use the one texture).
- Hask: square-cornered longhouses with gable thatch (x-periodic, so roofs share tiles), the round house under a
  thatch cone (`ts_tower.cone_roof`), tide pools, and shore props (`fishrack`, `netpoles`, `boat_up`, `reefhead`,
  `pots`, `baskets`; `SHORE_PROPS` in ts_fort, only in sets that name them).
- Skerry isle: fire coral at the crags' feet, the keepers' boat on the black sand, slag, a rope coil.
- Round 2 (Dec 15): Gale Rock's boulders and small stores became props (`boulder`, `boulder2`, `crate`, `keg`;
  ch6.py `place_props`), which freed ~50 tiles for slate gables on the wings and gatehouse and conical spires on the
  two turrets (`ts_tower.spire_roof`); gale_out 956 tiles. The Shoals causeway's 2:1 / 1:2 slope pieces have two
  slab variants each (`causeway_s2a@1`..), picked per cell by mapkit.slope_run; seabed_shoals 979 tiles. The keep
  hall's ladder-like runner was already replaced by the interiors pass (rug, long table).
- Not changed in round 1: Gale Rock (then at 1002 of 1024 tiles),
  the dressed fort interiors (archive thread), Corvane's quarters/barracks (already dressed).
- Tile budgets after this pass: fort_yard 993, fort_out 906, fort_sea 904, fort_kestrel 451, hask 1003,
  skerry_out 1008 (limit 1024).
- Round 3 (Ch6 re-check after art review r1): the Skerry and Rime isles' tower tops read as pits, so each now has
  a round shaft rising off the top of the map (`ts_tower.tower_shaft`, y-periodic, banded on Skerry, plain ice on
  Rime). Their rock inlays and small stores moved to props (boulder/boulder2/crate/keg via `place_props`), which
  freed the tiles: skerry_out 907, rime_out 968. The Rime mirror floor's remembered runner is narrower and set on
  the hall's own ice blue, so it reads as a carpet under the ice rather than a pipe. Checked in game and fine:
  Hask, Gale isle and interiors, shelf_edge, rime_top. World-map edge fixed earlier; Mire fog is the main build's.
- Round 4 (Ch5-6 field art review r1, milestones/ch56-field-art-r1/): fort night palettes use
  `tileset.grey_night_colour` (a third of the saturation, less blue): in-game S 0.43-0.49 -> 0.26-0.28. A 'worn'
  cobble floor (ts_fort.worn_tex) runs down the gate road's middle. The yard roofs' black slot was a paint_room bug
  (decal cells wholly over the mass fell back to the void piece; fixed for every painted room). The Kestrel cabin is
  `night` with a shafts lamp pool instead of `dark` (luma 0.06 -> 0.21). Lamp pools have a ragged 2-line rim.
  Isle shafts have styles: Skerry 'ember' (darker basalt, long blocks, glowing slits with a spill) plus two warm
  lamp pools on its ground; Rime 'rime' (frost crust, snow ledge and icicles every 16 px). Aurora windowing is the
  battle FX thread's (hwfx). The fort exterior goes to the Veil thread next (vc_kit painted-town method). World map ice (m7world): a ragged
  edge at two scales with floes, ice kit chars by var (pressure ridge, crack, drift) and drift fields as tone 2.
- Round 5 (review r1 P2s): Shoals 'silt' terrain (ts_seabed.silt_tex, quiet fill laid by ch5.shoals in open middles),
  bar_b removed and bar_a without its pale rim; Hask roof patches + smoke holes (ts_tower.thatch_patch/smoke_hole) and
  prop clusters (racks, nets, boats, pots) by the houses and across the south flats (hask 1022 tiles); Gale isle two
  more puddles (gale_out 978); the shelf's night is baked (ts_fort.NIGHT_FNS['rime_shelf'] = polar_night), so its
  snow matches the Rime isle; rime_glass ice laid as offset 32 px panes (pane_joints); the frozen lamp's frost in
  clusters with clear facets; world map reef edge wanders (rim noise), fewer ember specks, sand ramp desaturated.
- Ch6 play r2 P1-3: b6_tern heals the party first (the Lantern chain could reach the Tern crew fight with Pell KO'd).
- Ch6 play r2 P2-4: ice top speed 52 -> 40 and the first frame on ice brings the next world fight close (world.asm `w_cls`; ch6-play-r3: fights every 250-760 px everywhere off the lanes, no more ice doubling); P3-8: play_ch6's grind_world is gone (its points were water/lava; sailing near Hask docks the yacht).

## Chapter 5 art: enemies and backdrops (branch ch5-art)
- Enemies hand-composed (tools/art/painted_ch5.py): Marine (navy coat, white
  crossbelts, cocked hat, musket and bayonet at the charge), Marine Captain
  (red sash, gold epaulettes, sabre), Watch Hound (black mastiff, spiked collar,
  broken chain), Gun Drone (Clockwright brass globe, iron barrel, lamp eye,
  gimbal ring, clockwork rotor), Signal Bosun (flag pole and storm lantern),
  Shoal Shark (breaching dry mud), Commodore Vash (boss, 97 px: bald, bearded,
  boarding axe, pistol, Mira's lantern at his belt). Shoal Ray, Brine Louse and
  Coral Knight are night recolours of the Ch4 Mire Ray, Silt Louse and Reef
  Knight. Keys: `soldier:navy`, `soldier:red`, `hound:black`, `drone:iron`,
  `bosun:signal`, `shark:shoal`, `ray:night`, `louse:brine`, `knight:coral`,
  `soldier_boss:gold`. Enemy gfx still ends in `$A6` (about 25 KB used there
  once all ten are in enemies.py; `$A7` free).
- Backdrops: `fort` is now painted (a brick casemate at night: segmental arch onto
  the stars, the Argus tower and its beam, a 24-pounder on its carriage, a lit
  lantern bracket, powder kegs; 617 tiles). New `shoals` (last in ORDER/BACKDROPS):
  the dry seabed under a star band with dark gaps where stars went out, the
  fort's rock with its lit lens on the horizon and a faint beam, star pools,
  cracked mud, kelp and marker posts (493 tiles, outdoor). Backdrops now fill
  banks `$C0-$CE` of `$C0-$CF`: the next one or two may need more banks.

## Revision round 1: Chapters 2-3 (review /mnt/project-files/reviews/ch2-3-r1/)
- C2 Osk's battle colours: battle and menus load hero palettes 0-3 into OBJ slots 0-3.
- C1/M8 story: one chronology. The town below the abbey drowned 300 years
  ago; the abbey on its rock stood. A month ago Varrin boats brought sealed
  crates under a writ the Abbess signed (Osk's clan rowed them; he admits it
  in the crypt). Hob reached the abbey the night of day 1; Mira and Osk on day
  3. Ch1/Ch2 lines changed to match (Old Ennis, Wren, Teo, Osk at Durrow).
- C3 balance: lamps before every boss and in the belfry; acolytes are
  scene-only; the belfry has only its wrong-bell fights; poison ticks once a
  round at 1/16 max HP (an X clobber made it tick repeatedly); Weak is x3/4
  attack (was x1/2); no random fight on the step after a scripted one.
- M3 bell puzzle: four bells (great, treble, mid, cracked) rung from ropes;
  the hymn hints by voice ("deepest... brightest... the voice between"); the
  cracked bell is always wrong. M6: `belfry` backdrop; crypt floor wet flags.
- M7 sprites: the Abbess (grey and white, palette 17), Wren and a novice
  (sea-blue, palette 18). Bells are 1x2 to 3x3 pictures.
- M4/M5 length: the Halvard has three more decks (`wreck_gun`, `wreck_cabin`
  with the sealed manifest and the capstan bar, `wreck_flood`); the abbey has
  four more rooms (`abbey_chapter`, `abbey_scriptorium`, `abbey_refectory`,
  `abbey_ossuary`) plus the bell vault, with new key items (Ringer's Key,
  Capstan Bar), lore and chests. New enemies Sexton Beetle and 3-enemy
  formations (M9); acolytes purple, Abbey Rat dropped (M10).
- M1 dead air: the driver no longer cuts tied notes (Hold/Unhold). Renders
  show no silence. M2: abbey, crypt, wreck, flats, camp, port rewritten with
  intro and B/C sections; the wreck's second half is the Port Gallow shanty
  slowed into C minor. Field songs sit at -17.6 to -20 dBFS, battle -14, boss
  -13.9, so a fight is about +5 dB. The Bellwraith has its own theme (a 3/4
  danse macabre; the bells play the abbey's Tide Hymn). Formations can now name
  a song (`F(..., song=)`).
- m3 the Mawline crossing is marked by a Varrin cairn; the rest of the west bank
  points to it. m2 writing nits fixed.
- Still open from the review: the Bellwraith is small for a boss; the Bilge
  Queen's mast stump; enemies face the camera (m8); the inn has no quieter
  arrangement (m6, done after: `inn` song); play_ch2 still grinds before the Halvard (m5).

## Story revision round 1 (review docs/reviews/story-r1.md)
All in `assets/scripts/ch1-4.evt` plus the title line; canon follows PLAN_CH5-8.md 3.1.
- C1 timeline: one day ledger (CONTENT.md "Day ledger", and a header comment in each .evt). The sea drains over three
  nights. Mira sleeps in Gallow on day 1 (Osk: "we go at first light"); Teo went in "at first light"; Hob crosses the
  Mawline night 1, reaches the abbey day 2, Veil night 3, and is taken that night; Pell and the canalman say "two nights
  ago"; the pilgrim says "yesterday, or the day before"; the Proctors were filed "the night the lanterns failed";
  Mira reaches Veil "at dusk on the second day". The Abbess was in the water "a day and a night".
- C2 one rule: the five great towers wind the Clock; every keeper's lamp is a link in the chain (Codex, Solenne).
  Hob's letter no longer states a rule; Pell's pages are half a bell score (the Abbess's other half) instead.
- C3 the Mawline: Hob crossed with a Varrin chart from Mira's dresser (now missing); his chalk lantern is on the
  cairn; Osk: "Who sold a keeper our road?". Tidewives and the Gallow man paid Varrin a coin to be walked over.
- C4 the daybook: the night every lamp went dark at once; the nave; "Lady forgive me"; marines chained the doors by
  morning; Osk's crypt line no longer says three hundred years.
- C5 who capped the lamps: the inspectors' flame guards (Hob's logbook 3rd night, the journal, the daybook, the altar
  lamp, Ada's "little boats"). The lieutenant flinches at "Brindle" and, per Pell, led the marines at Veil.
- M1 Mira: the pin and the memorial stone (Liss Tolle, Rime Light), Rhee's line, "never let me past the lamp-room
  door", the song she can't finish (Halvard), "the keeper now" (Durrow), ringing the bells against everyone's word,
  the Abbess's verse and her promise, "a keeper gives her light; this thing takes it", Hob's letter from Solenne.
- M2 documents into scenes: Teo tells the manifest (the cabin ledger now has the page torn out); Solenne hands over
  Hob's letter and says what she thinks of it.
- M3: Fort Corvane is named once in Ch4 (the dispatch); Ambry says "the Admiral's guest"; Osk no longer repeats
  "The Admiral himself".
- M4 Corvane on screen: after Teo's rescue Durrow takes the party down to the dry harbour (gallow's init, flag CORVANE_MET): the Admiralty launch piled with collected lamps (painted in ts_gallow_harbour from ts_port.launch_scene). Restaged in art r3 (see "Art review r3: the Corvane quay scene").
- M5 Osk: answers Bessa ("Don't like not knowing"); "My elders took that coin" in the crypt; Wren's Varrin ferry.
- Minors: m2 "forty years" trimmed; m3 who calls Mira what; m4 "Father" only; m5 style sheet in CONTENT.md; m6 the
  filed Proctors climb out of the Engine; m7 the pilgrim sailed over the road; m8 the journal says Mawline; m9 Corin
  says the harbour lanterns were dragged off; m10 the journal follows the hum, not bells; m11 no "Tuesday"; m12 the
  Abbess's death and promise. New text has no mid-sentence box breaks.
- Title: "An AI-generated game. / Made by Claude (Anthropic)" (was "entirely"; changed Dec 13 for the CC0 instruments) under Press Start (DESIGN 6b). It sits on the
  rocks in the art; an outlined VWF version would read better (art pass).
- Still open: m1 the "End of Chapter 4" placeholder (until Ch5 links); M8 party talk (needs an engine command);
  the review's longer split boxes in old text (m13).
- Chain after this pass (merged with dev 12ec22a): play_ch1-4 all pass. play_ch2 now goes back to the breach lantern
  when a fight on the stair leaves someone under half HP. Balance after the merge: Ambry's formation is now Ambry plus one Proctor, with Ambry sturdier (HP 2.9x, atk 1.0, Glare less often); the sim gives 96% at L16, and play_ch4 wins it at L16 with no grind (the L18 grind is gone). The Bellwraith is softened to HP 2.8x (sim 98%) and the Pilgrim Shade on road3 hits less. The Index Engine lost once at full L20 after the audio merge (RNG drift), so it is softened to HP 3.9x, atk 1.0, and its phase 2 attacks more and Prism-Rays less; it now wins with 191/257, 355/355, 144/182 left. Last run Ch4 L16 -> L20, 30 fights, Index Engine at L20. balance.py rates the Engine far harder (20%) than the emulator does; trust the emulator.

## Whole-game audio review r4 fixes (Dec 15; milestones/audio-r4, 7.8/10)
- Song changes fade: `music X` to a different song fades the old one over 16 script frames (driver fade speed
  $FE, ~0.26 s); map and world-map loads use SpcSwitchSong (fades during the dark screen); the victory fanfare
  fades (SpcQuickOut) before the field song resumes.
- Menu SFX (cursor, confirm, cancel = SFX 0-2) don't duck the music; the duck is -6 dB. heal, magic, shimmer,
  revive, dark, encounter, hit raised to v127, coin redone (two pings).
- Brighter: title, mystery, osk, port, lighthouse, siege (bright layers up, basses trimmed).
- battle2.mml "Battle on the Drained Sea" (G minor, ~74 s): random battles once CH5_END is set (battle.asm).
- Open: bass balance across songs, fight songs near mono, regulator's 25 s loop, village guitar steps.

## Ch7 M2 / Warden / ending audio review r1 fixes (Dec 15; reviews/audio-ch7m2-ending-r1)
- Sing verses: keeper_v1 starts with only verse 1's voices; each Sing unmutes the next layer (SPC cmd `$08`,
  `#mute`), so no restart and no silence. Warden plays on between phases (`music warden` after `battle warden_arms`).
- `music fade` (1.3 s) before every scene change between songs in the ending, and the credits fade before the title.
- Zones: down-only hysteresis, so the violin's G#5-A5 reach the dark zone; mml.TOP checks the resolved zone.
- Slur `&` (driver `$F8`): warden clicks 3.5/min to 0. The tom sample's cut tail clicked every hit (meridian_guns'
  big clicks): faded. SFX: CANNON for broadside/cannon FX, SWING for the pendulum, SLASH for bladed enemies
  (BF_BLADE), longer swing, clash with a bell ring.
- Scenes: corvane after the duel, clash wait 40, new corvane_box for Imogen's roof; the gate song brighter.
- r2 (7.5/10, reviews/audio-ch7m2-ending-r2): roof fade; credits.mml plays once and ends on a fading tonic;
  no silent lead-ins on keeper_v1/v4 and corvane_box; keeper_v1 carries from the Sing fight into e8_after and
  fades before keeper_v4; the crown's door is a trigger (n8_heart) that fades the song before the warp, and
  clock_heart has no map song; slash/cannon louder, new `musket` SFX (Aim, Deadeye, Smoke Shot); `step` SFX
  removed (unused; the bank ends at $CFFF exactly); home brighter. Open: SLASH may still sit under corvane_duel
  (no bytes left for more), small clicks in meridian_guns and corvane_duel.
- Dec 15: the driver ducks the music -4 dB while a sound effect owns a voice (DuckTick: down in ~60 ms, back in
  ~0.25 s), so hits and guns read over loud fight songs. corvane_duel's trumpet phrases slurred (clicks 2.1/0.7 to
  1.4/0). Echo capped at EDL 3 (32 songs had 4): song slots moved to $D800/$E000, echo to $E800, giving the
  samples 2 KB of headroom (the bank had no waste: every instrument is used and no one-shot has a silent tail).

## Audio revision round 1 (docs/reviews/audio-r1.md), in progress
Fix order steps 1-6 done (re-review requested):
- C1: new original victory fanfare (main theme's opening shape in brass, I-IV-V-I, held tonic), then a 3/4
  waltz reprise of the main theme on the reed over pizzicato. ch7/8 left free for SFX.
- C2/M3: one-shots (bell, harp, guitar, marimba, pizz, timpani, music box) ring on cross-faded tail loops and
  fade under ADSR; `maxlen` now cuts after decimation; native notes moved to the middle of their range.
- C3: SFX borrow only the voices each song lends (`#sfxvoices`; boss lends hihat and bell, battle the hihat and
  second strings, Bellwraith the timpani) and the music note is keyed on again when the SFX ends.
- M1: `q8` on every pad, string, choir, organ and cello part; song_report lists holes of 200 ms+ as `dips`.
- M4: vibrato runs on the 5 ms timer (rate no longer follows tempo), has a delay, starts at its zero crossing;
  every `V` retuned to 5.5 Hz, +-11-23 cents.
- M5: echo FIR presets (soft, hall, deep) in the header, separate L/R echo volume (inverted on one side in the
  crypt, wreck and cave), echo buffer cleared at each song start, EDL bounded by mml.py.
- M2: instruments rebuilt with attacks (breath, bow, hammer, blat, key click) and longer loops with detuned
  movement; treble pre-emphasis. New: horn, fiddle, whistle, music box, woodblock, shaker, open hat, accordion.
- M6 (part): pans spread wider (width 0.14-0.26 -> 0.23-0.57); fight songs 2 dB down (peaks -2 dBFS).
- M7: two resident songs; the field song resumes after a battle (driver RESUME, verified with
  check_battle_audio.py). Volume slides (`w`) and pitch slides (`s`) exist; songs don't use them yet.
- play_ch1/ch2 made robust to RNG drift (ch1 levels to 4 on the seabed and retreats on low LP; ch2 heals before
  the sea-chest fight).
- SFX (step 7): 38 effects (was 12). Party hits `slash`, enemy hits `thud`, criticals `crit`, enemy deaths
  `dissolve`, arts by element (`ElemSfx` in bt_action.asm: shimmer, fire, frost, storm, water, dark; none =
  magic), `buff`/`debuff`/`status`/`revive`, `levelup`, `learn`, `encounter` (battle transition), `flee`, shop
  `coin` and `error`, `inn`, `save`, and `warp` on every door, stair and ladder (DoWarp). `claw`, `keyitem` and
  `puzzle` exist for the map scripts to use (Osk's attacks, Ringer's Key/Capstan Bar/Codex, puzzles solved).
- Composition pass (step 8, M9/M11/m1-m3): cave rewritten (C# minor, horn over a low choir and cello, music-box
  drips with pitch glides; no longer the battle's ostinato). Battle rewritten in E minor with its own hook,
  A/A'/B/bridge, loop 25 -> 50 s, alternating hi-hat accents and open hats. The main theme returns in home
  (music box, new section C), lighthouse (A minor, rewritten in 3/4) and sorrow (C minor). New cues: `sorrow`
  (k_abbess, al_letter), `mystery` (prologue map, was silent), `osk` (g_osk, from his name to the join),
  `solenne` (veil_study map), `veilinn` (veil_inn map: the Veil waltz hushed, so the scholars' inn no longer plays
  the Gallow shanty). Village and inn loop holes filled with pickups; gameover's A-natural fixed to A-flat. Key and
  lead table in CONTENT.md.
- Audio review r2 (reviews/audio-r2): M1 clicks fixed (driver early key-off incl. across ties, single KOFF
  write; crypt 8.5 -> 0.7 clicks/min, all songs 0-2.8 counting the old metric's false positives out). M2 harp,
  guitar and pizz rebuilt as additive plucks (C5 centroid harp 5.5 -> 1.3 kHz, guitar 8.3 -> 1.0 kHz). Veil's
  harshness was the reed in its top octave: down an octave (centroid 3.35 -> 1.6 kHz). song_report gains `lra`
  and `clk`. Next: CC0 recorded instruments (VSCO 2 CE; allowed Dec 13, credits amended), the 8 unused synth
  instruments, `w` dynamics (lra 0.5-2 dB in most songs), brighter crypt/wreck/lighthouse.
- CC0 recorded instruments (allowed Dec 13): 14 voices now come from VS Chamber Orchestra: Community Edition
  (CC0): piano, strings, cello, flute, reed (oboe), horn, brass (trumpet), fiddle (solo violin), harp, pizz,
  timpani, marimba, musicbox (glockenspiel), bell (tubular bell). tools/audio/import_cc0.py trims them into
  assets/audio/samples (SOURCES.md lists every file); tools/audio/recorded.py pitch-detects, retunes to an exact
  semitone and fits each into ARAM (rates and ranges: `python3 tools/audio/recorded.py`; samples end near $C496 of $C800). Synth voices
  remain for bass, square, choir, organ, drums, guitar, pad, whistle, woodblock, shaker, accordion. Title line is
  now "An AI-generated game." (DESIGN 6b).
- Brightness and dynamics pass (after the CC0 merge): song slots shrunk to 2 KB each and echo delay capped at 5
  (abbey/crypt 6 -> 5) to free 3.5 KB of ARAM, spent on higher storage rates for the lead recordings (strings,
  flute, brass, fiddle 17-21 kHz). Crypt and wreck brighter (centroid 356 -> 540, 415 -> 613 Hz: soft FIR instead of
  deep, glockenspiel drips, a creaking woodblock, lighter cello drones; crypt echo inversion 48/-40 -> 48/-24 for
  mono, r2 m3); a swelling violin harmonic in the lighthouse. Phrase dynamics (`w` slides per section) in boss,
  battle, village, port, title, archive, road, flats, home, abbey, veil, camp, crypt: loudness range 0.5-1.5 ->
  1.5-3.5 dB. Archive's "woodblock tock" is a woodblock (was a hi-hat); port gets an accordion on the off-beats and
  a shaker for its eighths. Recorded mixes stay darker than the synth ones (most songs under 1 % above 3 kHz).
- Audio review round 3 fixes (review /mnt/project-files/reviews/audio-r3/audio-r3.md, 6/10):
  - M4 clicks: the driver's key-off look-ahead (timer==1) now steps over commands (PeekLen table: volume,
    pan, loop restart, jump...) to find whether a note follows, so a note after a loop restart or a `v`/`w` no
    longer re-keys at full level. song_report's `clk` classifies each hard step by onset (an HF burst that ends
    within 2 ms) so it counts these; title/archive/home/camp/battle 0.7-4.2 -> 0 big clicks per minute.
  - M3 stretch: recordings re-picked nearer the middle of what each part plays (tools/audio/ranges.py prints
    each recorded instrument's used range against its sample and warns past -12/+19 semitones).
  - M2 warble: sustained recordings flatten their RMS envelope before the loop and loop a short span with only
    the last quarter cross-faded; loop flutter 3.5-5.5 dB -> 0.5-2.8 dB (`python3 tools/audio/recorded.py`).
  - M1 dark mixes: a solo violin doubles the tune (tools/audio/double_lead.py) in title, village, flats, inn,
    camp, archive, port, road, veil, home, lighthouse; mystery gets a violin lead and glockenspiel, osk a shaker
    and drones an octave up; pads and drones lowered. song_report flags a field song "DARK" under 1.5 % above
    3 kHz, or under a 700 Hz centroid without 3 % above 3 kHz; crypt, cave, gameover and sorrow opt out with a
    `; dark:` line. Every other field song passes.
  - M5 dynamics: new `#dyn` song directive (FORMATS/mml.py): song-wide swells into cadences and about -5 dB
    B sections. Loudness range sorrow 0.6 -> 6.4 dB, victory 0.8 -> 7.7, inn 0.9 -> 3.4, osk 1.3 -> 5.3,
    solenne 1.3 -> 4.2, battle 1.5 -> 4.1.
  - M7 SFX: warp (doors, stairs) +14 dB and 0.27 s (was -26 dBFS, 80 ms); status +10 dB (fiddle); beasts
    (enemy flag 4, BEAST_ARTS in enemies.py) play `claw` on their attack; key items (Hob's Journal, Capstan
    Bar, Ringer's Key, Archive Pass) play `keyitem`; the last archive lamp plays `puzzle`.
  - Credits: the title screen now reads "AI-made by Claude (Anthropic)" / "Instruments: VSCO 2 CE (CC0)";
    SOURCES.md and DESIGN 6b give the library's home page.
  - Minors: port/inn tune varied where it followed Korobeiniki for 8 intervals (m1); pad chorus detune lighter
    (m2, was a 12.7 dB beat at 12 Hz); Bellwraith peak -1.4 -> -2.4 dBFS (m4).
- After r3 (open items): the field song's fade-in after a battle worked but rose in about 0.3 s (it reads
  as a cut); now +2 per 5 ms tick, 0.64 s. Road 72 -> 100 bpm, flats 80 -> 108 bpm with a fiddle lead (flute
  doubles it), camp led by the fiddle. Signature textures: village guitar strums a jig (bass, chord tones),
  veil's harp plays the waltz (root, two chord tones), the inn's chords are a music box. Ambience beds from
  tools/audio/ambience.py: surf in the village, wind on the flats and the road (high-clock noise through the
  echo), fire crackle in camp (hi-hat sample at random pitches). Wreck lighter (cello/pad down, bells up).
- Veil review audio (milestones/veil-review, item 6): the bell is tuned and checked on its nominal partial
  (pitch.PITCH_PARTIAL; the harmonic fit had pulled it 27 c flat by ear). New songs `siege` (the Veil while
  L6_SIEGE, from l6_veil_init; `music veil` after the landing party) and `flood` (abbey court, cloister and nave
  inits while IA_RACE; `music abbey` once safe in the chancel). `music boss` before the Cinder Matron, the Tempest
  Roc and the Prime Lens is gone: their formations play tower_boss (it cut in 34 frames after `boss`).
- Flute fix (Dec 14; the owner heard the flute as "a drunk violin": a very rapid attack and a vibrato far too fast).
  Causes, measured in the emulator by the new tools/audio/sustain.py: every held wind and bowed note looped 66-100 ms of
  its recording, and what the loop caught of the player's swell came back every pass, a 2-3 dB tremolo at the loop
  rate (5-24 Hz, faster up the range); the flute recording had the player's vibrato in it and the songs stacked
  V30-47 (+-13-20 c at 5.5 Hz, from the first instant) on top; the flute spoke in 6 ms (ADSR attack 14). Fixes:
  recorded.level_loop flattens every loop round the seam (tremolo 2.9 -> 0.2-0.9 dB on flute, oboe, horn, trumpet,
  violin); the flute is three non-vibrato VSCO 2 CE recordings (sounding C5, A5, E6) as compile-time key zones
  (mml.ZONES: a song writes @flute and each note plays the nearest recording) with a 96 ms attack; oboe and horn
  attack 64 ms, cello 40 ms, choir 64 ms; tools/audio/vibcheck.py limits V on winds, bowed and voice (flute at most
  V22,6,30: +-9 c at 4.7 Hz after 150 ms) and softened 42 settings. ARAM: the echo buffer is now $E000-$FFFF (EDL at
  most 4; the eight songs at #echo 5 moved to 4), song slots $D000/$D800, samples up to $CFFF.
- Ch7 M2 and Ch8 finale audio check (Dec 14): a song-change log through the whole play_ch8 run shows the clock maps,
  the Regulator, the Warden's arms and face on `warden`, keeper_v1-v4 one per Sing, the ending on ep_night after a
  silence, the epilogue towns (port, varrin, abbey, road, veil, tamsin, home), keeper at dusk, then `credits` (about
  150 s of pages, then The End waits) and the title. New SFX: `swing` (a pendulum bob passing, before each p8_bob
  catch), `clash` (steel before the Corvane duel); the Meridian battery fires `cannon` twice. Room for them: the
  instrument table holds 56 and the SFX table 48 (driver.asm map; soundbank.py stops past either).
- Fight-song brightness and SFX levels (Dec 14, renders milestones/sfx-r1): regulator (pizz up an octave,
  woodblock o5, marimba tick, lighter bass and timpani) centroid 534 -> 674 Hz, meridian_guns (horn pad up an
  octave, hats up, kick, bass and timpani down) 503 -> 644 Hz; both in the boss band. SFX levelled on the A-weighted
  level `song_report.py --sfx` prints: hit (the snare at o4, an octave low: -35 dB) is a noise burst over a kick
  (-23); door, warp, thud get a noise brush (-22); error up an octave (-24); debuff on the trumpet (-25); chain a
  noise rattle (-23); claw, crit, dissolve, flee and storm down 2-3 dB (-19 to -20). All 40 sit at -17 to -29 dB
  A-weighted, UI -21 to -24, strikes -19 to -23, long chimes (heal, revive, coin) -27 to -29; none shrill or
  inaudible. Ambience: every `music none` in the scripts is a short stinger silence before a cue (fort gate,
  oubliette, Deep Clock doors), so no new beds; surf, wind and fire beds stay where they were (ambience.py).
- Ch7/8 music review r1 fixes (milestones/ch7-ch8-music-review, 7.5/10). P1, the violin shrill over G5 (39-46 %
  of the note above 4 kHz): a dark top zone `fiddle_hi` (same recording, harmonics 1-4 kept, 9 kHz storage, 1.1 KB),
  also used by strings and cello up there; now 10-16 %. Room: the driver tables moved down (arrays part 2 `$1100`,
  directory `$1200`, instruments `$1300`, SFX `$1480`, samples from `$1500`: +768 bytes) and the violin is stored at
  20 kHz (k8). The choir over G5 is a compile error (mml.TOP); corvane's high tune went to the flute. sustain.py holds
  A#5 and D6 too and gates on brightness. P2: meridian_guns' tom fill (16ths re-keyed at 168 bpm, 0.05 FS steps) is
  four falling quarter toms (big clicks 3.5 -> 1.4-2.1/min); regulator's bass q6 -> q8 and a marimba tick two octaves
  over the pizz (clicks 22.6 -> 4.2/min, >3 kHz 0.2 -> 1.0 %); meridian_guns' strings up an octave, kick and bass down
  (centroid 503 -> 567 Hz). Both are still under the review's 700 Hz aim. P3: meridian's bell takes F under the
  violin's A5 (was B-flat). Keying off two ticks early at fast tempi made clicks worse (GOTCHAS).
- Stretched recordings (audio r3 M2): ARAM has about 150 bytes left, so the new zones reuse recordings already in the
  bank (recorded.ALIAS, no sample bytes): low strings (A#3 and down, the battle and boss ostinatos) play the D3 cello
  recording with the strings' envelope instead of the F#4 strings 2 octaves down, and the cello from D4 up plays the
  A4 violin instead of its D3 recording a tenth up. Strings now span -7..+21 semitones from a recording, cello
  -22..+11. Harp, pizz and marimba keep one recording (the owner hears the plucked strings as fine); new
  recordings for them, the oboe's low notes or the violin's top would need ARAM (the echo at EDL 3 would free 2 KB).
- Ch7 and Ch8 music (Dec 14, renders milestones/ch7-ch8-music): gate (the Seabed Gate, F# minor 3/4, oboe),
  meridian (the ship, G minor march), meridian_guns (the guns boss, B minor 168, trumpet riff at q8),
  corvane_duel (E minor hymn battle), clock (the Deep Clock: A minor tick on pizz and woodblock, organ, the
  Warden's falling fourths in the cello), regulator (A minor 152 boss), warden (E minor 3/4 160: the Keeper's
  Song inverted on the trumpet), keeper_v1..v4 (the Warden's phase 3: the Keeper's Song in B-flat, one layer added
  per verse; the event script switches song at each Sing), ending (the Keeper's Song whole in D major, horn then
  violin and band) and credits (a medley of title, yacht, varrin, tower and keeper). All appended to order.txt;
  bands in loudness.py; every note within 4 c (notecheck), no held semitone clashes (review close.py).
- Story/music review r1 audio (milestones/story-music-r1): a game-wide loudness plan. Every song has a band in
  tools/audio/loudness.py (quiet rooms -19.5, field -17.25, set pieces -16.75, title -16, random battle -14.75,
  bosses and guardians -14 LUFS, integrated BS.1770 over 90 s) and a `#gain` dB line set from `song_report.py
  --loud`; all 45 songs are in band (before: battle 1 LU under the Flats, tower_boss level with the towers, field
  songs over 5.3 LU). corvane's lead moved from strings at o5-o6 (22.8 % over 3 kHz, 2 clicks/min) to the horn an
  octave down, with a soft choir on the tune and cello for the tenor (4.6 %, 0 clicks). New song `hoarfrost`
  (Mira's fight at the Rime Light: the Keeper's Song head on the music box over tower_boss's 3+3+2 drive, major on
  the fiddle in B, the lament bass in C); the stray `music boss` before it is gone. tower_rime keeps a soft string
  and cello line under the verse (9 holes in 90 s -> 1). Held same-octave semitones fixed in battle (strings G under
  the brass F#), boss (bell takes A-flat), shoals, engine and wreck.
- Veil/Mire audio review r2 (milestones/veil-mire-audio-r2): after a scripted battle the field song came back
  for 0.55 s before `music sorrow`; OpBattle now peeks for a following `music` and BattleExitToField plays it.
  SFX door, warp, thud, rumble and cannon played the kick/tom 2-3 octaves under their pitch (all sub-bass, 30-50 dB
  quieter as heard): rebuilt, the cannon as a noise crack, a boom and a falling noise roll; `--sfx` gates on the
  A-weighted level. flood's second pass keeps the fiddle at o5 with a flute an octave over it (o6 fiddle: 24 %
  over 8 kHz). siege: strings +6 dB, snare +5, brass -3, a violin an octave over the brass, and a C section (the
  Veil waltz's D minor theme on the horn, 16 bars; loop ~55 s). tower_mire's choir held two semitones in B: fixed.
- Ch6 audio review fixes (milestones/ch6-audio-review): the driver's vibrato tested stale flags (`pop a` /
  `mov tmp2,a` / `bpl`: neither sets flags on the SPC700), so every `V` bent only downward and leads sat 17-20 cents
  flat on average (38 of 45 songs). Fixed; tuning.py now plays every sustained instrument with vibrato and gates it.
  The recordings were also re-pitched: recorded.flatten_attack holds the first 0.6 s of each sustained recording
  at its pitch (brass started 90 c flat, cello 70, flute 25 sharp; flute and oboe loops jumped 20-30 c at every seam
  because the player's vibrato ran through them). The music box's 5.69 x f0 partial (louder than the note, a
  tritone off) is cut (recorded.TOP_PARTIAL); tuning.py fails on any off-harmonic partial over the note.
  Snare: the sample is stored at half rate (div=2, native 72), but every song played it at o4: an octave low, a
  thud with nothing over 4 kHz. Songs now play it at o5. Ch6 mix: shaker, woodblock, open hat and hihat up 6-8 dB,
  snare up 2 dB; Gale wind down 7.5 dB, Rime wind 4.4 dB; Hask gets a solo violin an octave over the accordion
  (>3 kHz 2.1 -> 3.3 %), frigate's violin double up 3 dB; tower_rime's verse swells in at the loop point. Clashes:
  tower_boss timpani follow the chord roots and the choir takes the third under the brass's D-flat (12 held
  semitone/major-7th clashes -> 0); tower_gale timpani follow the roots and the strings avoid the passing
  notes (18 -> 5, all short melodic neighbour notes of the shared tower tune, kept). The mire/tidal/lantern
  clashes the review lists are passing notes of a quarter over a held bass; kept.
- Tuning pass (owner, Dec 13: "many instruments badly out of tune and harsh"; our metrics missed it). New
  tools/audio/tuning.py (`song_report.py --tune`) measures every instrument C2-C6 in the emulator output. Before:
  113 notes off by over 10 cents (music box -46, pizz +37, timpani +23, guitar +19, oboe -17, violin -16, strings -11,
  marimba/square +10); the choir, pad and accordion were clusters 120-300 cents wide (in-loop "detune"). After: every
  pitched note within 4 cents (0 flagged); choir/pad/accordion single clean tones; the compiler refuses notes more
  than 24 semitones over a sample (PitchTable clamps). Tables: project files milestones/tuning/.
- The Index Engine has its own boss song (engine.mml, 7/8 clockwork; formation song='engine').
- Ambry and the Proctor-General have their own boss song (proctor.mml, G minor 138 bpm: organ subject answered by pizzicato a fifth down over a brass chorale; formation 'ambry', song='proctor').
- The Bellwraith song gained a fourth section (D, 16 bars): the toll stops, the bell sings the waltz alone over a timpani heartbeat, then choir and solo violin swell back through E-flat (~72 s, 0 clicks). Archive, home, camp, mystery, Veil inn and village got wider dynamics (`w` targets spread, `#dyn` in mystery and veilinn): loudness range up 0.4-3.4 dB.
- Song ids are stable: `assets/audio/songs/order.txt` fixes their order (append only).
- Chapter 6 music (Dec 14): yacht (A major 6/8 world-map theme, fiddle lead), varrin (Hask, F dorian,
  accordion over a drone and hand drums), the shared tower tune in five arrangements (tower_skerry, tower_gale,
  tower_mire, tower_lantern, tower_rime: CONTENT.md explains the tune and the Keeper's Song threading), relit
  (10 s fanfare, plays once), tidal (Interlude A race), frigate and tower_boss (battle slot). Not wired to maps
  or formations yet (the Chapter 6 build does that). order.txt now lists the Chapter 5 songs and proctor too
  (same ids as before). Checks, all in the emulator: tools/audio/notecheck.py measured every distinct note the
  eleven songs play (300 notes, 21 instruments): worst 3.8 cents (tubular bell), the rest within 2; song_report:
  0 big clicks, loudness range 3.2-9.2 dB, no DARK flags, peaks -2.6 dBFS or lower. Renders: project files
  milestones/ch6-music/.
- Textures: title harp rolls each chord up in sixteenths and lets the top ring; flats guitar plays bass-then-
  chord-tones; camp is fireside guitar picking (was harp); home's harp rocks (held root, two quick tones, held top).
- Harshness audit (emulator): echo loops are soft low-passes, gain 0.17-0.57, worst comb peak 7 dB at low
  frequency (crypt); a real battle with SFX peaks at -1.9 dBFS, 0 clipped samples; aliasing under 1 dB within the
  notes songs play (square/organ alias past +12, which no song reaches). Recordings at their own pitch: the
  emulator was 5-15 dB over the recording at 5-12 kHz for horn, oboe, marimba, pizzicato, harp, piano (imaging of
  low storage rates plus treble pre-emphasis); recordings are now low-passed at 0.36-0.46 x storage rate and those
  emphasis caps lowered. Horn and oboe still carry BRR noise about 30 dB down in their top octave.

## Graphics round 2 (in progress)
Review: project files reviews/graphics-r2/ (about 4.5/10; root cause: everything on the 16-px grid).
- Done: the map tool's 45-degree pieces, edge variants, shape-following rims and mixed-palette edge tiles; pixel-level
  terrain stamps (stamps.py); the Dry Flats redrawn with them (ponds, cliffed islets, soft patches, ledged cliffs, a
  curved trail, diagonal Mawline banks, an organic Wreck Hollow). See PIPELINES.md "Organic shapes".
- Also done: the pilgrim road on its own tileset (`seabed_road`: dressed-stone causeway with 45-degree legs and sunk
  slabs, a channel of straight and diagonal runs, a reef wall with bays, islets, sandbars); Brindle harbour (painted
  tide pools `tpool_*`, a round plaza, grass variants made from flips of one texture, so no light/dark checker).
- Balance: Pilgrim Shade softened (road3 hit far harder in the emulator than balance.py predicts).
- Balance: Mire Ray attack 0.95 -> 0.85, speed 1.1 -> 1.0 (road5's three-enemy pack wiped a hurt two-member party).
- Flats review fixes done: 32-px mud blocks in four flips (no 16-px wallpaper), trail as straight and 45-degree runs,
  islet_c and pond_d placed, tapered islet sides with fallen blocks, crazed salt crust, kelp variants.
- Motion: drifting cloud shadows on the Flats and the pilgrim road (map flag `clouds`, field/light.asm CloudBuild).
- Wreck Hollow's 45-degree inner walls now have slanted cliff faces (no more 16-px teeth or blocky shadows); east-facing
  island edges get a 4-px shaded side wall. The west isle's east edge below the cave is now a row of buttresses with
  slanted faces (varied run lengths, ch2.py after tidy()). Seabed tileset is at 1024 tiles (face variants @1 kept for '' and '_r' only).
- Art review r3 Flats fixes: cloud shadows taper top and bottom (clouds.py scans the discs' full height) with a
  cooler subtract (R6 G5 B3; softened to R4 G3 B2 in r6); field sprites in palettes 4-7 so the party is shaded too. Mud is one 64-px tileable
  block with a connected two-weight crack network (`mud64_tex`, laid continuously by `mud_pattern`); salt_b and
  wetp_b dropped from the Flats set to pay for it (1011/1024 tiles). West isle is one zigzag coast; Wreck Hollow is a
  funnel with long slanted walls; Gallow's south-west cliff is one long slanted wall into the steps. Trail edge is
  soft and kerbless, with 2:1 runs, and ends at the foot of the steps.
- True 2:1 and 1:2 trail runs (`slope_run`, 8 edge cells, mirrored for the other directions); stamps snap to the
  64-px mud grid; pond_a and the wet-sand stamps dropped from the Flats (wet-sand cells mixed palettes and showed as
  grey boxes). Seabed 938/1024 tiles.
- Abbey art-r5 fixes: two tilesets (`abbey` court and cloister, `abbey_in` the rooms; ts_abbey OUT_ONLY/IN_ONLY), so
  each has room for painted damage: `fall_s`/`fall_e` masonry falls (court south-east wall breach, nave east aisle
  breach, crypt fallen vault with the east walk bulging round it), `col_down` (cloister: a north bay and a south
  column down), `pew_heap` (nave west rows); pews a row out of step with gaps; tents and the skiff out of rows.
  Paving is a 128x64 block of mixed squares and oblongs (`flag128_tex`); drifts get a crest, lee, ripples and a damp
  ring (`drift_form`). Nave light shaft (map flag `shaft`). r6: the crypt flood's black bar is fixed (the ripple HDMA wrote BG1VOFS) and the surface is a
  2-line shimmering colour-ADD line clipped to the lantern disc. Small rooms broken up (scriptorium roof fall with a
  sunlight shaft, toppled desks/tables/stools via new props desk_tip/stool/stool_tip/table_tip, refectory and
  chapter-house collapses, ossuary east-bay fall). Paving is random ashlar on a 4-px torus grid (staggered joints,
  no lattice mottling; top colour 45% -> 22%). Rubble fans are lifted toward the breach and cast a shadow.
  r7 round: crypt tint now follows the surface line and fills the lantern disc (WaterBuild counted the wet lines
  as water_s, not 224 - s); surface = a bright line + a softer one. Paving block columns mirrored by a hash
  (pattern `mirror`, mapc) so the 128x64 block no longer repeats exactly. Rubble lit toward the crest, second
  heap `fall_e2`, flipped placements. Belfry bells at different heights + roof fall; ossuary west-bay fall and
  bone clusters. Nave shaft moved to tools/art/shafts.py (two pieces, soft pool at the foot; the `shaft` map flag
  is now unused).
  r8 round: dark rooms split to tileset `abbey_dk` (crypt, ossuary, vault; TS bank 16 of 21) so the paving is a
  128x96 block (mirrored columns dropped: they showed a seam). Rubble = lit stone bed + blocks, ragged S_OUT rim,
  cast shadow only on the floor. Ossuary east bay buried by a collapse; belfry has a fallen fifth bell. Crypt
  surface line adds the sub screen (BG1 on TS while flooded), so it lights floor and walls but not the void.
  r9 round: rubble shaded from a height field lit from the upper left (crest bright, front mid), rounded toe,
  dithered floor shadow. Paving has an alternate 128x96 block (edge stones shared, interior re-laid) mixed per
  block by mapc (pattern `alts`); court repeat match 61% -> 52% at 128 px. Scriptorium and belfry moved to
  tileset `abbey_up` to make room. Nave shaft brighter (BRIGHT 4); scriptorium shaft from the east window.
  Belfry has a splintered floor hole (`boards_hole`). Then: cloister on its own tileset `abbey_cl` with a squarish
  `garth` (court keeps `garden_bed`), drift stamps drift_c (long tongue) and drift_d (small heap; not in abbey_in),
  two tents flipped, crypt tombs staggered.
  r11: crypt surface swells +-2 lines (WaterSine), with a fixed-colour SUBTRACT line under the bright one for
  depth (void stays black). Rubble blocks darker (lit top, mid face, dark front) with a 3-5 px floor shadow.
  Belfry has its own fallen bell (`bell_down`) and the floor hole shows plank thickness, joists and the room
  below, with its empty hanger (`hanger_empty`) above. Paving pixel match ~52%/46%: a third fill would not fit the 1024-tile sets (the floor of shared edge
  stones plus the 4-tone palette puts even different fills near 38%). Open: more furniture, a second tent stamp
  jitter in the scriptorium and refectory, collapses in the small rooms.
- Abbey redraw (art-r4 rules) begun: the court paving is one 64-px block of irregular courses (ts_abbey
  flag64_tex, tileset pattern), silt drifts and the dead garden bed are painted stamps (drift_a/b, garden_bed).
  Cloister garth, crypt, nave, refectory and chapter house have painted drifts (ch3 `drifts()`) instead of
  rectangles and plus-shaped blobs. Abbey tileset 904/1024.
- Art review r4 Flats fixes: Mawline banks are two independent polylines of straight runs and 1:2 drifts with their
  own edge cells (mapkit.river, trench_s1*); the south trail leg is a gentle S of 1:2 runs; kelp beds thin out into
  lone off-centre tufts (kelp_d/e/f); the islet_a chest sits at the foot. mapc has optional s2out/s1out/dhout corner
  cases for terrains that supply them.
- Art review r4 Flats leftovers (F3, F7): the west isle coast mixes 1:2, 2:1 and 45-degree runs, the slanted runs
  with full-height 32-px faces (`ts_seabed.isle_slope`, placed by `ch2.slope_faces` from `ch2.coast_rows`); a run's
  top turns into a short straight face (headland) or tapers into a side edge, and the coast steps back under the lip
  below it. Wreck Hollow's ring is thicker (west wider), its funnel walls bend once (west 1:2 then 2:1, east 2:1 then
  1:2, mirrored pieces) with the same face height. Second mud tone: `damp_a`/`damp_b` stamps, the crack network a
  shade darker, gathered by the Mawline and ponds (`ch2.damp_patches`, 4-cell grid so cracks continue). islet_a
  dropped from the Flats set for tiles (islet_c stands at its place). Seabed 971/1024 tiles.
- Follow-up: a slanted run's top tapers up into the plateau when the rows above are as wide (the coast holds 3
  straight rows before each run); the shelf corner is kept only below a lone ledge. Down-right coast runs are
  authored at 1:2 / 2:1 with the isle's own rim cells (`isle_s1c/d`, `isle_s2a/b`, `ch2.rim_slopes`), no 45-degree
  steps. Salt pans sit in a bleached ring (salt_a 7x5, `patch_stamp(halo=)`: the crack network paler). Seabed
  1018/1024 tiles, so islet_c still stands twice (a third islet needs about 100 tiles).
- Art r5 Flats (D1-D3): Wreck Hollow ring's outer edge is authored (coast_rows, mirrored on the west) with the
  rim cells, no 45-degree steps; the salt pan east of the hollow went. pond_d dropped from the Flats (its east copy
  is pond_c) to pay for a new twin-humped islet_d where the west one was; one islet_b and one islet_c are mirrored
  (flip bit, no tiles; their plain-ground border cells go back to mud so the cracks continue). Damp patches use
  palette 1's WET slots, recoloured warm brown for the Flats only (wet_tex stamps are road-only), a 7-px dithered
  falloff and wet glints, so they no longer read as cloud shade. Seabed 1017/1024.
- Art r5 rest: 2:1 and 1:2 faces re-textured (isle_slope samples a slope texture by run column, period 32 / 16 px,
  and depth: bedding planes along the slope, irregular cracks, scrub tufts over the lip, tide line, rubble below
  the foot), so long runs no longer read as palisade. The coast steps back 5 cells after a 2:1 run so no grass
  runs under a face. Islets carry 2-3 props each (gorse, thrift, cairn, lichen) through metatiles that pair an
  islet cell's ground with a prop's upper layer (`<islet>_<cx>_<cy>+<prop>`, no tiles). Seabed 1024/1024: full.
- Art r6 Flats: the Hollow's east funnel wall is one 2:1 run (its 1:2 run showed only a two-line kerb: a steep
  wall shows almost no face from above), and the ring's east outer edge widens at 2:1 then 1:2 beside it, so the
  face has a plateau top and the grass edge is rim cells, no 8-px steps (islet_c and the chest moved east).
  Salt pans, pools and damp patches stand in clusters (pairs, a three-pool chain, pools touching islets) at uneven
  spacing, some mirrored or flipped upside down (`ch2.stamp`/`stamp_near`; ts_seabed adds `~v` copies of pond_b,
  pond_c, salt_a, damp_a, damp_b). Cloud shadows are a few wide flat cumulus shapes (up to ~210x58 px) with a
  smooth lobed rim instead of a per-row random one (clouds.py). 16 tiles freed (trench's unused diagonal cases),
  seabed 1008/1024; Flats 483/512 metatiles.
- Art r9 Flats: shape variants without tiles or metatiles (`ch2.SPLICE`: a stamp re-laid from its own columns and
  rows, repeated or left out, e.g. `salt_a:long`): salt pans in four outlines, pools, damp and islets in two or
  three. Hollow ring end caps: the 2:1 rim starts one row higher so the grass at the gap comes to a point, and the
  east face ends in a short 1:2 run that tapers into the plateau's straight side instead of a vertical seam
  (ring widened to x 60, islet and pool moved east). Open: the ring's far (east/west) vertical edges show no face
  (correct for a wall facing away, but read as thin); drifts are not on the Flats.
- Art r9 follow-up: the Hollow east wall's two ends are painted per pixel (`ts_seabed.hollow_caps`, specs in
  `HOLLOW_CAPS`, set by `ch2.hollow_caps`): at the gap the grass ends in a rounded tip and the face lowers to
  nothing over ~3 cells; at the corner a fillet turns the lip into the strip's side while the face narrows to
  nothing (no 1:2 rail, no 8-px notch). pond_b dropped (pools are pond_c variants: small/long/tall/big/wide) to pay
  for the caps; damp patches are no longer spliced (the seams broke the crack network), only flipped. Seabed
  1002/1024 tiles.
- Art r10 nits: the Hollow funnel's west wall is now the east wall mirrored (one 2:1 run each), so its ends
  take the same painted caps flipped (no 1:2 rail beside the trail, no tiles); the strip's straight west side below
  each corner is painted with a +-6 px wobble (cap 'v'); a lowered face keeps its strata (bedding planes, tide line,
  foot at fixed fractions), ends in a 1-px outline and drops its rubble, and lone grass pixels are removed at the
  tip. Cloud shadows are lens-shaped (half-width (1 - t^2)^0.9), so tops and bottoms close to points instead of
  long 2-line steps. Seabed 1019/1024, Flats 506/512 metatiles (damp_b no longer flipped upside down: metatiles).
  The funnel is symmetric again (the price of the free mirrored caps). play_ch5 grinds to 23 before Vash (25 since the Shoals polish).
- Art r11 nits: the west arm sits one row below the east one (`ch2.WEST_DY`; caps placed one row lower), so the
  funnel is no longer an exact mirror; at the corners the lip and foot lines fade to dark grass where the face
  dies out and the side ledge is not drawn under the fillet (no black hook). Open: the trail is a straight strip
  (no room left: 1019/1024 tiles, 506/512 metatiles).
- Still open from flats-r1/r3/r4/r5: face end caps where a run tapers out are a straight cut, water glints on a regular grid, finer third crack weight, Mawline west-bank bay, more mud tones, stamps from
  reusable pieces, region tile streaming. Motion: three wandering mud crabs on the Flats (`crab` sheet, palette 12;
  no gulls: the story says the gulls are gone); more creature motion still wanted.
- Gull Cave (art review r3, G1-G9; review in project files reviews/art-r3/): chambers are organic (ch1.py `blob`:
  a radius pushed in by three random harmonics, capped at 1.08, so every wall gets bays and no two corners mirror;
  no more octagon "roof gables"). Passages are Bresenham lines (`carve`), so legs run at 45 degrees, 2:1, 1:2 and
  steeper, not only 0/45. `tidy_rock` opens rock slivers (no lone pillars). Wall faces come in six variants
  (ts_cave `FACE_VARIANTS`: fold, crack, slab, recess, two mirrored) with a ragged 2-6 px lip, picked per column by
  mapc (`rock_face@1..5`), so the north walls are no longer a palisade; the slanted faces are the slab face sheared
  (`artkit.diag_faces`, columns upright), the same rock as the straight face instead of a shingle band. The ceiling/void
  is near-flat black. The floor is a 32-px block laid in four flips (`floor_blocks`, metatiles `fb<flip><qx><qy>`
  with shaded twins) with random grit, no ordered dither; damp hollows are painted blobs on BG1 (`damp_a/b/c`),
  weed is clumps. The Flooded Hall's lake is a painted S-shaped stamp (`lake`, 13x9) with the plank bridge painted in
  across its narrows (palette 3 slots 5/11 hold driftwood); its chest moved to the shore (24,11). g2_init/g_sluice
  drain the cut by copying the floor two rows up. Lantern light (art r4 G7): three static levels, full light,
  a dim ring and black beyond, from two HDMA windows and main-screen masking (see ARCHITECTURE, HDMA ch3).
  Pool stamps count a cell as water from 25% wet (r4 G10: no wading). The rock mass's open edges (south rims, sides) have a dark rocky lip with an outline
  (`rock` soft_quadrants rim, G6); every rim stair corner (2:1, 1:2, slant meeting a straight) is a
  full-cell 45-degree chamfer via mapc's optional corner cases (r4 G6). A lone one-cell jog between two straight
  runs still draws a rounded right-angle step. The den is entered through a 3-cell neck that holds the boss trigger (G9).
  Cave tilesets are at about 810 of 1024 tiles.
- Parallel branches: gfx-backdrops (battle backdrops).
- Fixed (gfx-fixes): the save screen and the field menu wrap a long location name onto a second line at a space
  (`MnPrintWrap`) instead of running off the window; the lantern no longer lights the void as a grey disc on dark
  maps (`LightVoid` + `ts.void`; the abbey/veil mass and the cave ceiling lost their light specks); the wreck's deck
  holes have ragged plank-row ends and look down on dark joists with a shadow under the lip, not a starfield.
- play_ch4 walks back to the shelter lamp when hurt from the start of the pilgrim road: after the Flats redraw the
  bot met two road3 packs before the first lamp and died (plain dev failed at pilgrim_road 25,44 too). road3 hits
  hard at L15 (one fight took Osk from 280 to 85 HP): worth a balance look.
- Known: the flats tileset is at about 1010 of 1024 tiles; the Flats trail still steps every few cells.

## Art review r3: the Corvane quay scene (C1-C6, project files reviews/art-r3/art-r3.md section 3)
- C1/C5 staging: before the fade-in Mira walks from the stair foot (where Durrow's warp leaves her, 24,26) to (16,31; was 20,31 before r4)
  and the camera follows; Osk (actor 14) and Durrow (15) stand beside her, Corvane (13) by the launch's rope team and
  the square's lieutenant (actor 2, `setpos`, put back after) by the boat. Everyone sits in the top 60% of the screen.
  Corvane walks *down* to Durrow, then steps left and the pin beat plays face to face with Mira; he and the
  lieutenant leave up the harbour stair; "Heave!" and the launch is hauled off east (`slide`, 232 px at 1 px a
  frame); Durrow follows, Osk falls in during a short fade. play_ch2 checks Mira ends at (20,31).
- C2 the launch (ts_port `launch_scene`, used mirrored, 6x3 at 15,27): bow east with a stem post, rocker, transom
  and rudder, black wale and white strake; two sledge runners on cradle chocks with curled noses; a mound of lamps
  above the gunwale (brass caps and bails, amber glass with 1-px glints, round ship's lamps, dead ones, two tipped
  over, one lit); a tow rope to two marines. Its furrow (`ruts`, ground cells on BG2) curves down from the slipway's
  timber ways to the runners. Palette 7 slot 15 is now amber glass. On later visits g_init copytiles the launch away.
- C3: Corvane has his own palette (19: grey hair, deep navy, gold) plus hand touches (gold-piped bicorne, white
  cockade and facings, gold hem). The real bug was palettes: Gallow loaded 9 sprite palettes, so Corvane shared slot 7
  and wore a villager's red coat. The dockhand and the old man now use the sailor/villager_m2 sheets (3 townsfolk palettes).
  Tamsin: brighter lieutenant's blue (palette 3) and a white crossbelt, so she isn't one more marine.
- C6 motion: rope team hauls (2 frames), the lit lamp flickers, the pennant flies, puddles glint (4 tile animations,
  `anim_cells`), and the launch is hauled away.
- C4: a stone slipway cut through the quay wall at 9-12 (1:3 lit return, curved east wing, timber ways); the east quay
  steps out twice into the basin (37-45, a ladder and ring in the lower faces); a second wreck capsized keel-up
  (`hulk`, 35,30); slack mooring chains; puddles; 32-px mud blocks in four flips (no 16-px speck lattice). The bastion
  is still square-cornered (the port tileset has no diagonal quay faces).
- Shots: project files milestones/art-r3-quay/ (before/after, slide/). Capture script: milestones/art-r3-quay/cap_quay.py.
- Art review r4 (scene 6/10) fixes:
  - C4 framing: the scene sits 4 cells further west so the slipway and the furrow are in shot. Mira stops at (16,31),
    Osk (15,31), Durrow (17,31), Corvane starts at (21,28); play_ch2 checks (16,31). The launch is hauled 200 px.
    Below the actors: a tideline of wrack (`wrack1-3`: weed, shells, wet edge) wandering on a sine, more puddles,
    the lobster pot and an anchor. Quay faces get seeded variants (`quay_face@1/@2`, `quay_face2@1/@2`) to break the
    ivy repeat. The hulk (35,30) is still east of the frame.
  - C2 lamps: the pile is nine separate lanterns (`lantern()` in launch_scene: domed iron cap, gold bail, amber panes
    between iron bars, a glint, two tipped on their sides) on a dark brass mound, no black outlines between them.
  - Furrow: two-tone groove (lit lip, dark trough, wet edge) on the `ruts` ground, from the slipway along both runners;
    after the slide g_init copytiles the groove on east to x 27, where the launch leaves.
  - Corvane's bicorne crown is one pixel taller (down/up frames).
- Port tileset: about 925 tiles; tiles + animation frames leave about 600 bytes of the 32 KB bank. `blank_cells()`
  empties a picture's animated cells before `add_picture` so they cost no orphan tiles. A new port picture needs
  cuts elsewhere (or a second port tileset).
- Shots: project files milestones/art-r3-quay/r4/ (before_after.png against the r4 review frames).

## Archive Tower redraw: organic interiors (Dec 13)
- The six Archive rooms (`archive_1` Stacks, `archive_2` Reading Room, `archive_3` Orrery Gallery, `archive_top`
  Index, `archive_pulp`, `archive_lost`) are painted whole by `tools/art/ts_archive.py` (PIPELINES "Painted rooms")
  instead of auto-tiled from veil pieces: rounded tower rooms (corner radius 56-104 px) whose wall faces follow
  the curve, continuous wall shelving with irregular bays and cupboard feet, free-standing bookcases bent along arcs of
  circles, terrazzo floors (no checkerboard) with a compass rose and brass rings (Stacks), a slate-and-porphyry dais
  for the orrery in a brass ring (Gallery), engine rings and a small rose (Index), oval rugs on parquet (Reading
  Room, Lost Works), ink slicks (Pulping Room), apses round the south stairs, corridors with their own north wall.
  The Index and the Pulping Room's wall works are a continuous gear strip.
- One tileset per room since art r5 (rooms grew to 260-960 tiles): `archive` (Stacks, 961 tiles), `archive_read`
  (Reading Room), `archive_hi` (Gallery), `archive_top` (Index), `archive_pulp`, `archive_lost`; banks $8A-$8F. `veil` still has its old interior pieces (shelves, marble checker, carpet terrain) though no map uses
  them now: about 150 tiles to free if Veil needs them.
- Art r5 fixes (review in project files reviews/art-r5/, 6/10): walls have height (9-px moulded dark-wood top with a lit
  lip, low shelving faces on the side walls, occlusion band and a deeper line along every wall, contact shadows under
  cases); terrazzo in three tones with three chip sizes, brass rings and spokes (2 px with a shadow pixel) and a darker
  border band behind a brass line; herringbone parquet (was deck boards); the mirror is broken (a fallen case with
  spilled books and a carted-off gap in the Stacks, ladders, the Gallery's missing NE case, star chart in the floor,
  vat, soaking trough and drying line in the Pulping Room, cable runs in the Index, papers on some desks only, a chair
  pushed back); warm light shafts by HDMA windows + colour-math add from the north windows (Stacks, Reading Room) and
  a skylight onto the orrery (Gallery). Shots: project files milestones/art-archive/r5/. Open: dust motes, glint
  palette cycles, orrery arms as sprites, the Index gear strip still static.
- Art r6 fixes (review notes in project files milestones/art-r6/, 7/10): real 45-degree herringbone (4:1 staves,
  zigzag columns, 32-px repeat; `herring_field`); bullseyes broken in three rooms (Reading Room rug moved west with
  the tables in loose groups to the east and no mirror; Lost Works a slanted worn runner and an opened crate instead of
  the reading-room rug; Pulping Room rings centred on the vat); south halves filled (Stacks: collapsed stack, fallen
  ladder, curved reading bench; Gallery: collapsed stack, crate); Gallery catalogue cabinets drawn as whole two-cell
  pieces (one with a drawer out). The Stacks sits at the 512-metatile limit (rose shrunk, south props trimmed).
- Art r7 fixes (milestones/art-r7/, 7.5/10): the Stacks' south half holds a tall bookcase snapped in two on its back
  (book bays, 8-px side boards, splintered break, books fanned out; `broken_case`), a book cart, the collapsed stack
  and the fallen ladder; the red curved reading bench (read as a canoe) is gone, and so are the mirrored desk pairs
  and the rose. Herringbone quieter (one stave tone, mid joints, sparse grain). Each archive tileset now carries only
  the props its map uses (`PROPS_FOR`).
- Art r8 fixes: dithered contact shadows under desks, reading tables, chairs, carts and globes (`contact=` in
  ts_veil.add_props; Veil town uses none of these props); the Gallery's floor rings sit 40 px south of the orrery
  (eccentric, like orbits) and the Index rings spread from the Engine in the north wall.
- Art r9 fixes: free-standing furniture (tables, chairs, desks, carts, globes, piles) is listed in
  `ts_archive.FURNITURE`, not ch4.py: each piece is a combo metatile `<cell>+<prop>` over the exact painted cell under
  it (the Gallery desks showed the floor from before the rings moved) and casts a shadow painted into the floor (a
  two-step dark band below and right, spilling into the next cells). Reading tables come bare, with books or with an
  open ledger. The `contact=` dither is no longer used by any prop.
- Art r10 fixes: furniture shadows are unioned per room before darkening (overlaps no longer stack to near-black;
  painted once as a union, `paint_room`). Orrery dais is a slate disc with a porphyry wedge and a tilted brass
  orbit with three planets, no concentric rings. New props `rtable_t` (books slid off) and `chair_t` (chair knocked
  over); desks mix bare/open-ledger/books/toppled; the stranded A3 chair now sits at its desk or lies toppled. Pulping
  Room: ink flood from the vat and a fallen drying line (`fallen_line`, papers trail). Stacks south: books trail from
  the broken case. Stacks map ~510/512 metatiles. Art r11: the fallen line moved to (C(8), C(11)-4); at C(12)+4 it
  hung over the floor rim onto the void. Post decals are not clipped to the floor: check their full canvas fits.
- Moved for the round corners (scripts and play_ch4 follow): Stacks keeper's lamp (24,27); Reading Room stair and
  grille (22,3)/(22,4), the lamp copytile sources are now the desk lamp (15,4) and an unlit lamp at (6,21), the grille
  opens from (21,4), keeper's lamp (4,20); Gallery arch back down (22,2) (the Moon door copies it), keeper's lamp
  (25,22); Index keeper's lamp (4,15); Pulping Room chests (4,12), (17,12); Lost Works chest (4,10).
- Not done: the builder's octagon start (branch wip-archive-octagon) was used for ideas only, not merged. Open: the
  Reading Room parquet reads as horizontal boards, mirrored floor cells under copied lamps can show a 1-px parquet
  seam, the rooms are symmetric (props break it up), and dark rooms show the floor dimmed outside the lantern.
- Shots: project files milestones/art-archive/ (capture script there).

## Chapter 6 art: enemies and backdrops (Dec 14)
- Enemies hand-composed (tools/art/painted_ch6.py; preview `python3 tools/art/painted_ch6.py out.png`):
  basin enemies Cinder Gull (soot gull, smouldering wing edges, `gull:cinder`), Wreck Picker (spider crab
  wearing a split cask, a ship's bell and a lantern, `picker:wreck`), Rot Heron (kelp-draped heron on one
  leg, `heron:rot`), Glass Scorpion (faceted kiln glass, prism sting, `scorpion:glass`), Frost Hare (rime
  spikes, coiled to spring, `hare:frost`); their `E()` lines are in enemies.py (levels 25/25/29/29/32, no
  formations yet: the Ch6 builder adds the world groups). Bosses replace the sculpt placeholders under the
  same keys: Cinder Matron (`matron_boss:fire`, fire-coral queen with the lamp cage in her crown), Tempest Roc
  (`roc_boss:storm`, wings spread, lightning in the flight feathers), Mire Mother (`toad_boss:mire`, the fed
  toad with the Tidewives' shells and votive lamp), The Prime Lens (`crystal_boss:glass`, Fresnel lens in brass
  gimbals, hovers), The Hoarfrost (`golem_boss:ice`, a keeper's frozen coat with an empty hood and a lantern
  that drinks light). Enemy gfx now ends at `$A7` (32% full); `$FE-$FF` are spare enemy banks.
- Backdrops (tools/art/bdscenes_ch6.py): five tower interiors on one round-tower kit (`tower_room`: curved
  irregular courses, a helix stair, lancets left transparent so the HDMA sky is the weather; `ring_floor`:
  curved flagstone rings) and five basins. `ember`, `frost`, `glass` were renamed in place to `skerry`,
  `rime`, `lantern` (same ids); `gale`, `mire` repainted; `skerries`, `squall`, `sump`, `veilreach`,
  `rimeshelf` appended. Per-line effects: heat shimmer over the Skerry lava and the Skerries horizon, aurora
  ripple (wobble) at the Rime Light and on the Rime Shelf, fast-driving storm cloud on two drift classes over
  the Squall Banks, drifting fog in the Sump; lava fissures, bog water and ice glaze are transparent so the
  colour-0 gradient glows or reflects through them. Backdrops now fill `$C0-$CF` and `$F0-$F5` (of `$F0-$F7`; `$F8-$FD` belong to tilesets).
- In-emulator check (all ten fights): project files milestones/ch6-art/.

## Cutscene staging r1 (presentation review r1, project files milestones/presentation-r1; shots milestones/staging-r1, Dec 14)
- New `stage` op family (field/stage.asm; ARCHITECTURE.md "Cutscene staging"): party walk-ins, emote bubbles, poses
  (pose table comes from the portraits thread's emotes.py; a stub of no poses until it lands), camera pans, white
  fades, sepia/night tints, box at the top, lighthouse beam, bell ring, telescope sky, Mode 7 vista.
- The relighting set piece: walk up, white-out, then the Mode 7 night sea pulls back from the tower as its beam
  sweeps and the tide floods back into the basin, then back to the lamp room with the beam turning. All five
  relightings use it (Skerry, Gale, Mire, Veil Lantern, Rime); the Rime finale (`vista five`) pulls far back and
  the other four towers answer in turn. Lit lamp rooms keep their beam on later visits.
- Restaged: Skerry top (party and elders walk up, the Matron), Gale Rock (Roc approach, Corvane walks in, camera pans
  to the telescope, the Net through the glass, "Seven... Six"), Mire top (Sallow, Wren), Veil Lantern top, the Rime
  finale (party climbs in, "Look up": three stars and a fourth flickering), the belfry bell (Osk on the rope, the
  shock ring, the treble and middle bells ring smaller), the Shoals capture (a searchlight finds the party, white-out).
- Brindle morning (Interlude B) heals the party (Mira slept round the clock); the chain bot met a sea fight on the way
  to the Rime with Tamsin at 74 HP and lost.
- Open after r1: Mire fog parting, Codex chart (Mode 7), flashback filter use, letterbox, aurora (taken by the battle
  FX / HW showcase thread as stage sub-ops 13+).

## Cutscene staging r31 (review r31 8.0/10 fixes, milestones/cutscene-r31, Dec 17)
- Narrated body actions acted on their line: Tamsin goes round to Osk's side and kneels at his shackles (kennels);
  Osk's sprite sits on the end of Tamsin's bunk (`nudge osk -6`, was a tile below it, read as at a locker); Hob's
  hug closes the gap (`nudgex`, sprites touching) and holds through two lines; Osk's Mawline crouch sits 4 px lower.
- Veil inn: Corran stands at the right end of his counter (5,7), clear of the kegs (readers took him for the hiding
  boy); the bots rest from 5,9. The boy holds his crouch in the barrel 40 frames longer.
- Gale isle: Tamsin steps up beside the sentry for their exchange, Mira back from between them.
- Epilogue lift: Osk half a tile to Mira's side (`nudgex 11 6`), not straight behind her.

## Cutscene staging r30 (review r30 8.0/10 fixes, milestones/cutscene-r30, Dec 17)
- Veil inn: the boy stays crouched in the barrel through "folds himself into an empty cider barrel", then ducks
  under; the Proctor steps in toward the beds and looks around while Osk talks (readers took the innkeep for him).
- Oubliette: Hob stays in the pit, steps under the grating and rises on the rope lines (`nudge`) before the fade;
  `wait 2` before the fade-in so the pit Hob isn't drawn next to the hugging one.
- Gale 2 Pike: a shot (cannon sfx + shake) and emotes before "He fires". Flats: the snore exchange in view before
  the fade. Lantern mirrors: Mira steps down and aside, out of the beam. Lantern Square: Orme off the fountain post.
  Mire relight: bottom box while the lens throws the light. Meridian hold: Tamsin kneels for the coats.
- Orla's chair (sprite review r13): Mira kneels beside the chair again, faces level, moved 4 px clear of it with the
  new stage op 24 `nudgex ACTOR DX` (the r29 diagonal put her head at Orla's knees).

## Cutscene staging r29 (review r29 7.7/10 fixes, milestones/cutscene-r29, Dec 17)
- Gale top: Corvane walks up two rows into frame before "Seven stars... Count them" (he spoke from under the box).
- Barracks bunk line: Pell stands on clear floor west of the cots (at 25,12 he stood on the lower bunk).
- Epilogue lamp room: new stage op 23 `nudge ACTOR DY` moves an actor's sprite by pixels; Mira is lifted 6 px in
  front of Osk while both have their arms up, then set back down. Osk then steps left and down (not under Hob).
- Memory scenes (Ch8 hall + ending): `wait 2` before the first `fadein`, so the OAM is rebuilt without the hidden
  Mira (she flashed in the first dim frame).
- Battle-entry bar timing went to the battle effects thread.
- P2 pass: Abbess Ilse: Mira on her row, turned to her (a row below, her side view read as facing the camera).
  Durrow comes out in front of his desk to meet her (both office talks). Hob's bed: Mira kneels at the bedside, then
  stands a tile off. Orla's chair: Mira kneels a row lower on the diagonal. Liss walks right up to the lens. Skerry
  top: bottom box while Mira sits against the lens cage.

## Cutscene staging r28 (review r28 8.0/10 fixes, milestones/cutscene-r28, Dec 17)
- Barracks plain rest: the camp-2 two-row spread (all four stood in one row against the locker).
- Epilogue lamp room: Mira steps out from Hob's chair onto open floor; Osk comes up behind her (the row above, drawn
  behind), both arms up, held through the lines (ending under her he covered her: two stacked sprites).
- Daybook: a held beat every two boxes (Osk turns with a thought cloud, Mira's "!" at her father's name, 90-frame
  emotes). Pell's copying (Kestrel) and Mira with the lantern (Ch8 hall) are held poses around their lines; Orla's
  line says "lifts her hands" (her pose), ep_hask's line no longer says Osk looks down (a `face` would end his sit).
- Gale top: Corvane walks off while "He goes down the stair" is up.

## Cutscene staging r27 (review r27 7.6/10 fixes, milestones/cutscene-r27, Dec 17)
- Gale top: `pan 13 15` + `boxtop off` for the Corvane scene, so the lens and the telescope stay in frame and Osk
  and Tamsin aren't under a top box (PR 293's cross had the camera low and the lens out of frame).
- Abbess Ilse's death: `autoface off`; Mira stands a row below the bell's mouth turned to Ilse, steps in and kneels on
  "bends close" and stays down to the end.
- Oubliette: the hug is held ~4 s with a heart emote; then the two talk on a diagonal (Hob a row lower), and Hob steps
  in on his last line.
- Daybook: Osk is in place from the start (his walk read as drifting during the letter). Barracks camp 2: spread on
  two rows with a clear tile between all.
- Rule of thumb from the review: a change must read at 1x over several seconds (a held pose, a 2-tile step, talkers
  on different rows, an emote on the line); a profile turn or a 70-frame beat doesn't.

## Cutscene staging r26 (review r26 7.7/10 fixes, milestones/cutscene-r26, Dec 17)
- Veil Lantern mirrors: `l6_mirror_turn` steps Mira back a tile before the turn (from the cell below, her head
  covered the stand's post and read as a layering error; from above the stand blocks the step).
- `sky off` (StSkyOff) now calls DrawActors at once: the box that opens next waits frames without a ScriptFrame, so
  the scene showed with no actors for 2 frames (ep_roof).
- Daybook: Osk walks up beside the desk (not on its edge), recoils at the snuffers, the two turn at the end.
- Oubliette: Mira steps into Hob's hug, then they talk two tiles apart, turned to each other, on the row above the
  barrel; Osk starts a tile west so he kneels clear of the barrel.
- Durrow: Mira stands two rows back across the floor (Osk on her other side in the second visit), he faces her.
- Gale top: Corvane crosses the gallery to Mira after the count; Pell comes up for his line; Corvane leaves down 7.
- Meridian (c7_m_lt): `autoface off`, Brask faces Tamsin, Mira faces Brask (turn-to-speaker showed him her back).
- Barracks camp 2: the huddle three tiles west, mid-room (the bunk corner is against the clamped camera edge).

## Cutscene staging r25 (review r25 7.6/10 fixes, milestones/cutscene-r25, Dec 17)
- Double fade on map changes (12 of 27 Ch8 cuts, 8 earlier): a map's init script that ends in `fadeout` + `warp`
  (every epilogue scene) was lit by FieldEnterMap's FadeIn, shown at full brightness for ~50 frames, then faded
  again by DoWarp. FieldEnterMap now skips its FadeIn while `warp_pending` is set. Checked: one fade per cut on
  ep_gallow -> ep_hask -> ep_abbey.
- Osk's kneel (wolf_kneel) drops the head and coat 6 px (was 3): it reads as a crouch at 1x.
- Save menu overwrite: new `bg3_hold` (game.inc) keeps the NMI from sending the BG3 map while the detail panel is
  redrawn; its text tiles go up first (VwfSync), then the map with them all in place (no scrambled frames).
- Interlude A tide call: Mira steps up 3 (Tamsin's feet were cut by the bottom edge).
- Scene pass (narrated-not-acted, camera line-ups, props, static holds): Teo and Osk start for the ladder during the
  "hauls him up" line; Osk reads the Abbess's daybook beside Mira and reacts; ep_roof: Tamsin walks on and Imogen
  turns between letter and Tamsin; Pell crouches into the inn barrel and climbs out; Mother Sallow moved beside the
  fire (22,26, talk from the left); oubliette: Mira stays standing facing Hob, he sits on his line and stands for
  the last two; Durrow turns to Mira; Hask: Osk and Mira stand to face the elders (the seated profile read as turned
  away); keepers' hall: Tobiah's statue line no longer says he sits (the statue stands); ep_hask: no unseen rods,
  they sit with their feet over the sea; Brindle sickroom: Pell no longer shares Osk's cell on the rug.

## Cutscene staging r24 (review r24 7.6/10 fixes, milestones/cutscene-r24, Dec 17)
- Dialogue: a speaker's face waits (up to 16 frames) for the box's BG3 map to go up before `FaceShow`: the face's
  OBJ showed the next frame while a fresh window's map waited on the NMI budget (a portrait with no box, up to 12
  frames).
- Save menu: after an overwrite the detail panel is cleared and sent first, then redrawn with `vwf_clr` set so the
  new text tiles go up before its map (the pool reuses the freed tiles: new map over old glyphs read "Tams in Lv").
- Meridian top: bottom box from Corvane's kneel line, and he kneels facing the party.
- Oubliette: the pit Hob goes when Osk and Tamsin start hauling. Tidewives 2-3: Mira steps back (down), not
  sideways onto Osk. Interlude A tide call: Mira steps up the shore before the others gather (camera clamped).

## Cutscene staging r23 (review r23 7.6/10 fixes, milestones/cutscene-r23, Dec 17)
- Finale: `wait 4` before Orla's XII lamp swap and the swap called again under her next box (Ch8 art r33:
  a dark 8x8 by the lamp head in 2 of 5 runs).
- Durrow: after `standoff` Mira steps one tile down, so a clear tile shows between them from any side; Osk waits
  at 10,7 for the Teo thanks.
- Oubliette: Osk and Tamsin kneel at the grating and haul; Hob's climb happens under a fade and he is at Mira's
  side when it lifts.
- Veil doors: Pell is cast for Solenne's greeting. Tidewives: a 10-frame wait (the follower finishes its step)
  and `standoff` before each talk.
- Static rooms: the Hask bench is five wide (tools/maps/ch6.py) with a tile between the elders, Osk stands forward
  and the others behind him, Tamsin steps up on her line; the barracks camp sits in two rows round the bunk's foot;
  the sickroom gets moves on the lines (Mira to the bed, Pell, Osk, Rhee to the window).

## Cutscene staging r22 (review r22 7.6/10 fixes, milestones/cutscene-r22, Dec 16)
- Orla's chair: Mira kneels beside the chair (15,18, facing right), not under it, and later steps into the seat Orla
  left (16,18). Orla rises on "stands up" and walks to the XII lamp during the next line. Osk, Pell and Tamsin step
  up four rows into view for their lines.
- Gale Rock gate: Osk and Pell are cast with Tamsin for the sentry. Veil inn: Osk is cast for the whole scene.
- Nave: the Gristle's knock comes "from the door behind him" (Osk enters from the east; the line said west).
- Durrow: both talks use `standoff`, Osk waits at 9,7, and play_ch2 talks to him from his side (9,5): the sampled
  first frame was Mira straight under his tall sprite.
- Oubliette: Hob and Mira sit side by side on the pit's north rim for the talk about Liss.
- ep_fort: Tamsin walks to the signal lamp (11,6) and the beam starts from it, not from bare floor.
- Osk kneels for his palm on the mud (Interlude A); "hands shake" cut from the journal line.

## Cutscene staging r21 (review r21 7.6/10 fixes, milestones/cutscene-r21, Dec 16)
- Light beams (the `lightbeam` op and the baked searchlight) add their warm colour to BG1/BG2/backdrop only, so
  people standing in a beam keep their own colours (Osk went white through the Vash scene, Gale, Mire, Lantern).
- Oubliette: Hob climbs out to Mira's side and holds her from there (not on her tile), then sits on the grating's
  east rim. Argus lever: Osk, Tamsin and Pell stand in a row beside Mira on the brass, the line says so.
- Narration matched to the screen: Pell is in view until the barrel line; the Skerry valve pans to the lava when it
  stops; Teo leans on Osk (not "carried"); the barracks line says shoulder to shoulder (they sit in a row); ep_veil
  drops the off-screen dome and the books.
- Bottom box where the subject is under the top edge: the Ch1 split lens, both Durrow scenes, Hob's bedside, Vash
  at the gate, the Skerry relight until the talk.

## Cutscene staging r20 (review r20 7.2/10 fixes, milestones/cutscene-r20, Dec 16)
- Vista: the relights start at scale 320 (the 1:1 start showed the world map's coarse blocks) and no longer turn
  (the 4-step turn read as a tilted glitch). Memory flashbacks cut straight to the sepia tint, no mosaic
  (`MEM_MOS` 1: 4 px blocks still read as garbage).
- Ch5 yard climax plays on the open stones south of the barracks (a fade sets the party there): no column against
  the map's west edge. At the Argus lever Osk stands right behind Mira (his hands over hers), Tamsin at his shoulder.
- Gull den: Hob's journal lies spilled in front of the heap (10,11; tools/maps/ch1.py), so Mira reads it outside
  the nest; play_ch1 talks to it from (10,12).
- The `dots` emote is a rounded thought cloud with three small dots and a bubble trail (stage_art BUBBLES): the
  square box with 2x2 dots read as a skull in solemn beats (r20, 2/3 readers).
- Facing kneels (sprite review r10): Mira now walks right up to Orla's chair and kneels facing her (back view).
  Kneels pick their frame from the facing set before the pose, so the other kneel scenes needed no change.
- Epilogue lines rewritten to what is on screen: Gallow (the Tern's captain and a sailor walk in), Hask (fishing at
  the edge, Osk looks down at the water), the fort cheer is heard from out of sight; ep_dusk shows the sea lights
  in the sky circle (`sky 7`) under Mira's look out.

## Cutscene staging r19 (review r19 7.0/10 fixes, milestones/cutscene-r19, Dec 16)
- Wreck hold: Osk kneels, Teo gets up on his shoulder, and the two walk to the ladder together (r19: Teo vanished
  on the lift).
- ep_night: one light comes on (flickering) with each place the lines name, six in all, then the seventh for the
  kept lights. `sky N` mode 1 (`fade`) drops the last star after 96 frames, and the Net holds only 7 stars: the old
  `sky 12` drew 5 stars from the bytes after `SkyNet`.
- Oubliette reunion: the side triggers (16/18,11; tools/maps/ch5.py) step Mira onto column 17 first; the pit Hob
  stays in view while he sings; the climbing Hob walks up into her arms (arms up, against her) and holds there.
- Index Engine: after the fight a fade sets the three in a row facing the heap; the two Proctors appear inside
  Mira's light (box at the bottom: a top box hid them in the dark), emote, and walk off down the stair.
  Osk is cast for his line at the chapter-house writ.
- Fort barracks: the camp and plain rests seat everyone in one row under Tamsin's bunk, off its red foot.
- Fort gate capture: under the white flash the three are set on Vash's column, so he ends a step from Mira for the
  lantern.
- Lines rewritten to what is on screen: Corvane leaves the Gale top without a gallery salute, the wells' coat is
  heard and then fought, and Osk "is already coming to her" at the Mire top.

## Cutscene staging r18 (review r18 7.2/10 fixes, milestones/cutscene-r18, Dec 16)
- Ch5 chain break (PR 223): the beam re-caught the party at the barracks door after every short catch. BeamCheck
  now treats a warp cell and the cell right below one as shadow (BeamDoorLee).
- Fenwick's 9 lines had no nameplate ("Proctor Fenwick" is 15 characters): headers are `Fenwick:` now, and scriptc
  errors on any speaker name over 14 characters instead of printing it as narration.
- Lines now match sprites that don't read at 1x: the Interlude Tidewife stands barefoot with her shoes in her hand;
  the Lens Gallery Proctor polishes his mirror by the pillar and stops (emote) when he sees Pell.
- ep_night: the tower lines play under five lights in the sky (`sky 5 fade`), then twelve flicker for the kept lights
  (r18: blank navy screen).
- Wreck hold: the Bilge Queen is heard in the dark (shown in the fight), Teo sits up when the crates come off, Osk
  comes round to kneel beside him for the page, and lifts him (Teo off the floor) on "picks him up".

## Cutscene staging r17 (review r17 7.2/10 fixes, milestones/cutscene-r17, Dec 16)
- Play-once guards: the Argus beam catch plays in full the first time only (BEAM_SEEN), then a short bark in a
  cycle (BM_A) and straight into the fight; the broken beam's knock-back the same (BEAM_HIT). Rest points: Tamsin's
  bunk (BUNK_RESTED) and the Gale stove (STOVE_USED) give their description once, then just heal and the save
  prompt.
- Narrated beats: the Interlude Tidewife's line now matches where she sits; ep_hask's three sit in a row at the
  water (`flood 24`); Fenwick has a sit pose (emotes.NPC_POSE_SHEETS); Hob steps up to the lamp (arms up) for the
  wick in his memory; ep_night's tower lines play on black, not over the empty dock the vista hands back to.
- Bell vault: Mira walks down into the lantern's reach of the bell before the Abbess is described and speaks (dark
  map: a pan alone shows black); after the fight Mira steps back off the bell's mouth and Osk stands a tile beyond.
- Empty page under the arrow: TextWaitConfirm now waits (max 3 frames) for the arrow's removal to reach VRAM, so a
  budget-held box map no longer shows the next page's cleared canvas under the old arrow.

## Cutscene staging r16 (review r16 7.3/10 fixes, milestones/cutscene-r16, Dec 16)
- Narrated actions now acted with the existing poses and moves: Osk crouches (kneel) on the Mawline's west bank
  (he stood in the water), all four on the Argus lever with arms up for the last haul, Tamsin kneels through the
  shackles line (the pose was cleared before the line), Mira ducks on "Mira, down!", Brannock and Ambry step aside,
  the old Tidewife sits in her tent, Teo lies pinned in the wreck hold until Osk (kneeling) frees him.
- Fort yard: the marines' catch bark cycles through four lines (flags YM_A/B/C) instead of one repeated line.
- Spacing: barracks scene on the open floor west of the bunk (Osk crosses to sit at its foot), wreck hold trio
  two tiles apart. Off the furniture: keepers' memories warp back to the floor row (16/24,13 and 24,20, not the
  plinth row), Skerry top Osk goes to the rail (not the lamp pedestal) and Senn comes up off the bottom edge,
  ep_home Hob sits on the stool at the table's head and Pell on a chair.
- Ch1 bay black stretches measured (/tmp-style blackrun.py, inidisp per frame): 18-20 frames per fight fade, not
  padded; the bot fights 11 times on that map, so samples land on them.

## Cutscene staging r15 (review r15 6.7/10 fixes, milestones/cutscene-r15, Dec 16)
- Walk-up talks: new stage op `standoff` (22). Talk scenes of more than two boxes start with it: when Mira talked
  from a tile straight above or below the speaker she steps aside and turns back (abbey court Sallow/Wren/rest,
  refectory Ama, Gale sentry/Pike/Brannock, Fenwick, the Interlude sisters); kennels: a step back and aside.
- Oubliette: the map's Hob hides (he was a second Hob on screen), Osk and Tamsin walk in either side of the grating
  for "lifts the grating and lowers a rope", Hob climbs out and sits at the pit's edge.
- Box placement: bottom box for the Hask elders' bench, the Admiral at Gallow harbour and the Meridian cage; top box for "Mira stops on the landing"; Pell walks up before his Rime-top line. Rime isle: no
  letterbox (with the camera clamped at the map's bottom the bands came out 28/16 px and read as the map edge).
- Argus lever: "(Hold A to haul.)" removed (control text). The haul bar now falls 1 a frame, not 3, so taps on A
  visibly move it and the player finds the hold by pressing.
- Shown, not narrated: ep_fort (Tamsin crosses to the lens, strikes it, the beam turns; the Tern's salute is heard),
  ep_hask (the sea under the platform: `flood 25`), Osk at the Skerry valve (cast beside Mira, arms-up pose).

## Cutscene staging r14 (review r14 6.8/10 fixes, milestones/cutscene-review-r14, Dec 16)
- Whole-game overlap lint: new `tools/emu/chain_lint.py` wraps any play script and checks every frame with a box
  up for actors stacked on each other (same rule as `stage_test --lint`), naming the map, the script and the
  sheets. Run over play_ch1..play_ch8 (every cutscene the bot plays, not only reviewed ones); every staged stack it
  found was restaged: wreck hold (Osk on Mira at the queen, Teo freed), Gallow harbour arrival, the Flats Mawline,
  abbey vault, Veil inn, archive top lectern, fort gate/kennels/yard (Argus line-up), Skerry floors and names,
  Skerry top elders, Mire top, Rime relight, Veil gate (Solenne) and the frigate (Orme), ep_dusk, ep_home.
- `cast` never places someone a tile straight above or below Mira any more (NearCells: that read as standing on
  her head). Meridian guns: Osk and Tamsin step in from above, clear of the gun captain.
- Portrait corner garbage (ep_gallow): a page that drops the face closes the hole in the box map and waits for it
  to reach VRAM before the face sprites go (`FaceUnhole` in TextFaceOff), so the field never shows through.
- ep_morning: Osk crosses the lamp room and lifts Mira (surprise pose), then sets her down; line matches.
- Barracks: the party sits in a loose ring in front of Tamsin's bunk, and every plain rest there seats whoever is
  with Mira for the rest line (they had vanished). Nave flood: two black frames before the fade-in so the flood's
  waterline follows the camera jump (first lit frame drew the water at the old line).

## Cutscene staging r13 (review r13 7.3/10 fixes, milestones/cutscene-review-r13, Dec 16)
- Keepers' memories (Tobiah, Liss, Hob) play in the rooms they happened in: new stage maps mem_tobiah (clock_heart),
  mem_liss (rime_top), mem_hob (lh_lamp) from ch8_end.py COPIES, each with an m8_* init under `tint sepia` that
  warps back to the statue, where k8_init plays the party's answer (flags K8_MT/ML/MH). `memory void` is no longer
  used. Hob's memory has the baby in her fish basket (sprite `babybasket`, Hob's palette). Sepia no longer tints
  the backdrop (CGADSUB $53).
- Skerry top: the Cinder Matron rises over the lamp before the fight: her battle picture at 32x40 in four 16x24
  pieces (sprites.py `matron_pieces`, palette 48, sheets matron_0..3), hidden when she cracks.
- Clock heart: the arms are under the face until the fight (the field can't draw them at their size); the lines
  now say so. Hask: a bench at 19-21,22 (ch6.py props), the elders sit on it (Ash got a sit pose). Rime isle:
  the camera pans to the tower and the station house as they're described.
- `setleader` now gives the player the leader's palette (Osk at the Deep Clock wells wore Mira's colours, so his
  lines read as hers). Meridian: the party off the gangway, Osk and Pell stay through Brask's scene, Osk and
  Tamsin placed off the gun carriages. Gate mouth: Tamsin beside the fire ring. ep_roof: box up top throughout,
  Tamsin no longer steps onto Imogen. Nave flood: the map fades in before its first line. Camp: Osk lies down
  after "falls asleep sitting up".

## Cutscene staging r12 (review r12 7.4/10 fixes, milestones/cutscene-review-r12, Dec 16)
- Name before the portrait (PR 174 regression): when the field NMI's budget makes the box map wait, the text tiles
  wait too. Skipped pages (A held) draw a frame every 20 characters, so the face and name land first and blank-box
  runs are shorter (Hask scene: runs of 6+ blank frames 16 -> 6).
- clock_keepers: `memory void` (hwfx: map layers off, people on sepia) for Tobiah's, Liss's and Hob's memories;
  Hob moved out from under the top box.
- Barracks: Osk sits at the bunk's foot (28,10); camp: Osk off the lamp cabinet, slumped on Pell (lie pose).

## Cutscene staging r11 (review r11 6.8/10 fixes, milestones/cutscene-review-r11, Dec 16)
- Black band at the top on a new speaker's page (r10 regression): the face's tiles, its palette, the box map and
  56 text tiles went up in one NMI and ran 9-14 lines past vblank. The field NMI now has a byte budget
  (`NMI_BUDGET`): the map waits a frame when it doesn't fit, text tiles take what is left. New TOPBAND check
  (gate --full). e8_morning test scene: 22 late NMIs before, 0 after.
- Narrated beats acted: Osk sits on the end of Tamsin's bunk; Mother Sallow gets up and walks off west down the
  steps (walk during the line, then hidden); Bessa's net heaped on an upturned crate beside her (new `netcrate`
  prop sprite); Solenne sits on the fountain's rim (was "on the steps" over open paving).
- ep_morning: Hob's high-backed chair (ch8_end.py `CELLS`: `chair_hi` back above the `chair` seat, new in
  ts_interior), Hob stays seated (no `face`), Mira walks to his side; the unacted stick line reworded.
- Furniture: Osk set beside Mira in Durrow's office (he had stopped on the side table's stool), Pell clear of the
  Veil study's candelabra, no step onto the chair corner for the letter.
- Box at the bottom while the lens is the subject at the Skerry, Lantern and Rime tops (before and after the fights).

## Cutscene staging r10 (review r10 7.0/10 fixes, milestones/cutscene-r10, Dec 15)
- Portrait slot garbage (r9 regression): the NMI holds the map back only for a whole-canvas clear; a page that drops a
  face waits a frame for the hole to close. New BOXSTALE check (gate --full, with the palette check).
- Meridian: Osk and Tamsin stay on until the battle flash takes them. Rime top: box up top for Osk's line. ep_morning:
  Mira walks to Hob's chair while she sings and kneels beside him.
- Clock heart emote vanish: a DMA queue wait halfway through DrawActors handed a half-built OAM to the NMI; the NMI
  now keeps the last OAM for such a frame (`oam_hold`). Reproduced and checked in the Ch8 chain.
- Open: box over the tower-top lamps, ep_gallow /
  Kestrel narrated actions, static holds, conversation distance at the Gale top.

## Cutscene staging r9 (review r9 6.7/10 fixes, milestones/cutscene-r9, Dec 15)
- Palette leaks: colours only in vblank and before VRAM (HDMA ch4 redirected late ones), FadeIn re-sends the palette:
  ep_veil after the flooded ep_road is clean. The Veil study yellow/red didn't reproduce in a Ch1-4 chain; the new
  `--full` gate palette check (WORKFLOW "Pre-push gate") watches the whole chain for it.
- The box "half-line": a page clear went up 48 tiles a frame beside the map; now the canvas goes up whole first.
- Gallow office: Mira steps back before Durrow's first talk; the lint counts talk-tile OVERLAPs once a box is up.
- Boss/scripted battle entry: a gold flash leads (sprites leave under it), a low glow under the wave, then the burn.
  Night maps (Kestrel) use the mosaic fade, so the lamp pool doesn't drop out before the fight.
- Meridian gun captain steps away from Mira; ep_brindle Mira steps aside from the stone; Kestrel log: Pell walks up
  during the reading and kneels to copy; barracks: Osk sits before the narration; Gallow office narration matches.
- `fadewhite` now whitens sprites in OBJ palettes 0-3 too (Tamsin stayed in colour; Deep Clock art thread).
- Open: more narrated beats (Hob's stick, Bessa's net, Gale top eye to the glass), static holds (Hask rows, nave,
  shelf_edge), Brask/gun captain readability, barracks camera past the map edge, Rime isle letterbox drop.

## Cutscene staging r8 (review r8 5.5/10 fixes, milestones/cutscene-r8, Dec 15)
- Turn-to-speaker: on every speaker header, the party and the last speaker turn to face whoever talks
  (ARCHITECTURE "Turn-to-speaker"; `autoface off` opts a script out).
- `cast` leaves a clear tile round everyone (NearGap); `party M SLOT rel DX DY DIR` for walk-ups from behind Mira
  (Rime isle, Lantern top, Gale top, the duel).
- stage_test `--lint` also checks walking pairs and party members on solid tiles; lint-clean: Gallow office,
  Veil study (both), barracks (3 scenes), Hask, Gale top, Kestrel, Gate mouth + camp, Brask, gun crews, duel,
  heart, shelf_edge (talk path), Rime isle (both), clock keepers, ep_morning, ep_gallow, ep_veil. Left on purpose:
  ep_roof (Tamsin beside Imogen at the parapet).
- Placements: Veil desk (Mira a row in front of it), Gallow office (Osk aside; Mira steps back from Durrow), Gate
  camp ring clear of the fire ring, Meridian gun captain steps back, barracks huddle round the bunk (no bed tiles),
  shelf_edge camp ring round the brazier with the crew across the fire, ep_veil arc + Solenne beside Pell.
- Boss battle entry: no mosaic, a 20 px wave and a half-white burn (the full white dimmed through a flat grey frame).
- Yes/No: a one-line question puts the window inside the box at its right end (it covered the actors).
- Open: the half-line at the top of the box (seen in 3 packs, not reproduced: likely a BG3 map upload split over
  two frames when the box redraws), narrated-not-shown P2s (books, Hob's stick, Teo carried), dead holds.

## Parallel walks (Dec 15, after review r7)
- New stage ops `walk ACTOR steps...` and `walkwait`: people walk while dialogue runs (ARCHITECTURE "Parallel
  walks"). Used for the Tidewives' climb to the chancel (during "come up the steps", slow speed), Teo on the Gallow
  quay, Wick and the cook coming down the quay, and the clerks filing in behind Fenwick (ep_veil).

## Cutscene staging r7 (review r7 5.5/10 fixes, milestones/cutscene-r7, Dec 15)
- Lint widened: every frame, stationary actors, TOUCH (no-gap rows). Clean: barracks 1 (Tamsin left, Osk and Pell a
  row back, Osk walks to the bunk to sit), Gale top and Lantern top (each member spawns and walks out before the next),
  Veil study (Mira across the desk), Meridian (Mira on Brask's left, clear of the gunner), ep_morning (arrivals one
  at a time, spread), Rime isle talk.
- Boss tear entry and flashback mosaic capped at 4 px blocks. `fadeout` closes an open box (the shelf_edge/Kestrel dim).
- Box at the bottom: abbey chancel, Veil study return, Skerry/Lantern shard lines. Rime isle / Meridian save menus are
  the test bot's shrine visits, not script.
- Shown, not narrated: the Tidewives walk in after "The chancel." (no box) and Osk walks up for his line; the clerks
  file in behind Fenwick (ep_veil); Wick and the cook walk down the quay (ep_gallow); Mira steps up for Hob's letter;
  Mira goes to Hob (ep_morning).

## Cutscene staging r6 (review r6 5.5/10 strict pack fixes, milestones/cutscene-r6, Dec 15)
- `stage_test --lint` reports actors standing on each other while text is up; every scene below lints clean.
- Formations: barracks camp3 (four seated in a spaced row, Osk asleep sitting beside Pell, no lie on bare floor), Hask
  (elders in one row at row 23, party a row 25 below, a tile between each, elders seated), Brask (Mira beside him,
  Tamsin below), clock heart (arc 12/14/16/20 with Pell beyond the VI lamp stand, also after the fight), Lantern top
  (party fans out from the stair, Solenne comes up to one side), Rime isle (spread V on the landing above the
  letterbox; the walk-and-talk spreads out beside Mira), Veil study (Pell and Osk either side of Mira).
- Speakers on screen: the Kestrel cabin (Osk and Pell come up the hatch for the nest and the log), ep_gallow (Durrow,
  Teo and Bessa spawned, Teo walks, emotes).
- ep_morning: Mira kneels, gets up and goes to Hob; the others fan out on arrival. ep_roof: Tamsin beside Imogen.
- Follow-up (same day): the Gale and Rime relights keep the box at the bottom (lens and beam clear); ep_hook has a
  coat-hook post (NPC `coathook`, 6,9) and the mitten appears on it (`coathook_m`); the Tidewives walk up the chancel
  steps past Mira and sit; the flashback `memory` mosaic stops at 6 px blocks (16 px read as garbage tiles). The two
  "save prompts in a scene" are shrines the player talks to (Rime isle, Meridian), not part of a scene. Still open:
  Bessa's net and Hob's stick props, ships not in the ep_gallow shot, the boss-entry mosaic before the Hoarfrost
  (battle FX).

## Cutscene staging r5 (review r5 6.5/10 fixes, milestones/cutscene-r5, Dec 15)
- Hask: Osk's palette no longer cycles with the faces (SprPalSlot moves a palette out of slot 7 when matched).
- Real formations with a tile gap at the Gale telescope talk (Mira walks to the telescope), the Hask elders, the
  barracks bunk (four seated in a row), the Tern approach (a fan) and camp (a ring round the fire), the Meridian deck.
- ep_roof is a copy of gale_gallery without storm: Imogen (own sheet) and Tamsin at the parapet at night; the sky
  circle opens only for the counting. ep_night is Brindle's harbour (brindle_bay copy) tinted night, `vista five` now
  fills the screen (no black top strip), and the tide rises at dawn under the closing lines (`rise` RATE + 128).
- P2: Durrow's laugh gets an emote; the box stays clear of the ep_brindle stone, the ep_hook mitten (Mira holds it
  up) and Hob in ep_morning; the Rime landing letterbox is 16 lines. Still open: Lantern-top Pell supporting
  Solenne, Bessa's net, Hob's stick, flat line-ups in ep_veil/ep_morning, hard cuts at Skerry/shelf_edge/Kestrel,
  Durrow's cyan flash (never reproduced).

## Cutscene staging r3 (re-review r2 6/10 fixes + Ch8/ending, Dec 15)
- Fixed the re-review P1s: no scene spawns a member and casts them too (Rime seal/arrival, Tern); cast takes idle
  slots 1-9 so script spawns (10+) never overwrite a companion; Mira no longer stands inside Wick; Skerry relight marks.
- The dialogue box places itself (`boxtop auto`): top when it would hide more people at the bottom of the screen.
- Narrated actions staged (Hask sitting and standing, Hob's lens, the notebook, Tamsin pointing, Hannah's cutlass,
  Tamsin at the fire and on the Rime dais); one-line cast pop-ins removed; uncast after fades; Gate camp fire glow;
  Roc/Matron reveal flash; emotes in long static runs; the prologue opens with Hob walking up to his lamp.
- Ch8 and the ending staged (handed over by the Ch8 builder): Hall memories with a pose per memory, party at the
  heart through the Warden, wells and crown talks, Mira kneeling at Orla's chair.
- Open: Rime finale group still tight; Ch8 p8_*/c8_* belong to the Ch8 builder.

## Cutscene staging r2 (Ch1-6 + Interludes A/B, shots milestones/staging-r2, Dec 14)
- `cast`/`uncast` (scriptc sugar over `party M 0 near player`): the members who speak appear on free cells beside Mira
  and are hidden again before the scene ends; `osk`/`pell`/`tamsin` are run-time actor names for move/face/emote/pose.
- Every Ch2-6 and interlude scene where Osk, Pell or Tamsin speak now has them on screen (auto pass, then hand
  checks), with emote bubbles on questions, shouts and silences. Hand-staged: Ch1 (wake, Rhee, lamp, crates, Gull
  boss, journal), Ch2 Wreck shrine/capstan/Osk/gossip, the Tern standoff (pan, party steps up, stood-down poses),
  Hask elders, Tamsin's bunk (sit/lie/zzz), Hob's bedside, the Rime seal (party round Mira, she steps through alone),
  Solenne's study (party in from the start, Hob's letter read in sepia).
- `calm` (sub-op 12) stops random fights for the rest of a scene's map (Mira alone after the Rime seal).
- Open: Ch1 prologue and Ch2 quay remain light; heavy talk scenes still worth hand polish (Veil inn, Corvane cells,
  oubliette, Lantern ambry, tide call, Brindle Teo). Ch7+ staged as it lands.

## Hardware showcase (DESIGN.md 6c)
- Done: dark-room spotlight (HDMA window), battle window gradient, battle mosaic, battle backdrop HDMA sky gradients (CGRAM colour 0 per line) and per-line parallax (camera sway, drifting clouds and swell, heat and water wobble), #5 the Argus searchlight over the fort yard (HDMA window wedge, Ch5), #7 the Mode 7 lens boss (the Argus, Ch5: Mode 7 over a mid-screen mode split).
- Done since: #2 bell shock ring and the relight beam + Mode 7 vista (stage.asm, Dec 14).
- Scheduled into the current revision: #1 crypt water line, #2 bell shock ring
  (Ch3), #3 flats sky + heat haze (Ch2), #4 translucent shades and road fog (Ch4).
- Planned with new chapters: #8 Mode 7 sand-yacht
  world map that floods at the ending (Ch6/8), #9 Mode 7 clock-face final boss.
- #11 Mire fog (Ch6, Mire Light): on the Mire's three floors (map flag `fog`, light.asm @fog/FogBands, lamp flags
  from tools/maps/ch6_mire.py FOG via tools/art/fog.py). Checked in snes9x; still to check in bsnes.

## Battle backdrops upgrade (graphics review round 2, P1-5)
- 12 backdrops repainted in true colour (tools/art/bdscenes.py): beach (Brindle shore and lighthouse),
  cave (Gull Cave mouth), den (the Hermit King's hoard under a roof shaft), flats (evening, stranded hull,
  mud-crack plates, puddles mirroring the sky), hold (the Halvard listing, breach light, bilge reflections),
  abbey (cloister arcade onto the garth), belfry (bells against storm louvres), crypt (vaults, niches, candles,
  drained puddles), archive (curved stacks, orrery lamp, compass rose), and three new ones: road (the pilgrim
  road with Veil on the horizon), gallow (the quay, ships keeled over in the basin), veil (Lantern Square at dusk).
- Each uses 3 sub-palettes (5-7), up to 639 tiles, all 224 lines (fixes the wrap below y=160), an HDMA sky
  gradient and per-line parallax. ROM grew to 4 MB; backdrops live in `$C0+`.
- The `gallow` and `veil` maps use the `gallow_quiet` / `veil_quiet` groups (no random fights; scripted fights there get the port and Veil backdrops).
- Still to do: the Chapter 7-8 backdrops (seabed, clock) are the old
  one-palette pictures, extended to 224 lines (their lines 160-223 are never seen); backdrop animation (drips, candles, kelp) is not done; boss
  rooms share their area's backdrop.

## Backdrops revision 1 (review backdrops-r1, avg 5.5/10)
- Composed for the visible stage: lines 160-223 (behind the windows) are a free mirrored filler made by
  `bdkit.finish()`, the floor ramp (`persp`) ends at line 160, and props that sat under the menu moved up
  (archive compass rose, flats coral/ribs/puddles, cave/den/crypt pools, belfry rope, road keel). No backdrop
  needs lossy tile merging any more (was 91-254 tiles merged in 11 of 12; den merges 1).
- Sway: interiors don't sway; lines 100 and down never move, so the floor stays locked under the party's and
  enemies' feet; outdoor far layers (beach, flats, road, gallow) sway at 4-5 px. Veil is still (its flanking
  houses cross the sky band).
- Palette misfits: convert() re-weights misfit tiles and refits palettes (0 left in 11 of 12, 1 in veil). Crypt
  puddles show dark water instead of a brown gradient, candle halos are smaller, belfry slats use the oak
  palette and the louvres look out on a dark storm sky.
- Floors: `calm()` halves the floor's value spread from the floor line to 160 and drops floor dither (flats,
  gallow, veil calmer still); `stage_light()` lifts the floor under the battlers in cave, den, hold, crypt,
  archive and belfry. Flats sun halo is solid rings, no dot dither; den rock has less dither.
- Beach repainted as the drained bay: the sea a bright line far out, wet sand with runnels and tide pools, a
  rowboat on its side, old mooring posts, the lighthouse lamp dark.
- bsnes: the HDMA colour-0 sky and the parallax table match snes9x pixel for pixel (flats and cave fights; the
  only difference is bsnes's own colour curve, a fixed per-channel mapping).
- play_ch4 also grinds to L21 in the Orrery Gallery before the Index Engine (on top of dev's softer Engine): at
  L20/20/19 the fight was a coin flip for the bot, and any change to battle timing (here, smaller backdrop
  uploads) reshuffled the RNG.
- Still open from the review: palette-cycle life (candle flicker, glints, motes), battle-entry dolly and hit
  punch, crypt repetition and water line, abbey focal point, road midground, field-vs-battle palette matches.

## Not started
- Chapter 7 milestone 2 and Chapter 8 (maps, tilesets, scripts and music). Plan: docs/PLAN_CH5-8.md.
- Ending and credits.

## Next: measure real play time (PLAN_CH5-8.md milestone 0, do before Chapter 5)
The ~18-23 min figure for Ch1-4 is bot field time only: the play clock stops
in battles and the bots skip every text box. A rough human estimate is ~3 h.
To replace the guess with a measurement:
- Make the play-time counter tick in battles and menus (all but title, pause, game over). DONE Dec 15: the NMI
  counts every vblank, so chain "play time" figures from then on include battles (not comparable with older runs).
- Add `tools/emu/hours.py`: per chapter, from the play_chN.py runs, report field
  frames, battle frames, fight count, text characters shown, words of dialogue,
  and the estimate `2.0 x field + 1.3 x battle + chars / 15 s + 60 s per puzzle`.
- Put the resulting table here after every chapter, and have one reviewer per
  chapter play with text on and report wall-clock time.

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
- Deterministic chain (Dec 14): looks use their own RNG stream (`RandFx`), the bots seed each fight at its first
  menu, replay a lost fight with the next seed (max 3, logged), and wait for the game to read each tap (lag no longer
  eats presses). `tools/emu/boss_balance.py` measures each boss over many seeds. Docs: WORKFLOW.md "Deterministic tests".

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
- Credits rule recorded in DESIGN.md 6b (AI-generated, CC0 instrument recordings credited, Claude first,
  no human named); applies when the credits roll is built.

## Known weaknesses
- Chapter 4, not yet reviewed: Veil's roofscape is large and plain in the
  corners; the gallery and the Index are sparse; the reading tables are one
  cell; the Proctor and Ambry face left-ish with small faces.
- Length: the scripted run of Chapters 1-4 is about 18 minutes of play with
  all text skipped (play time counts only field time; battles are not counted). Real players read and explore, but the game is still far
  under the 8-15 hour target; later chapters and optional content must carry
  more.
- Chapter 3 (revision 1): the court is large for what's in it; the cloister
  garden is flat green; the Bellwraith is small for a chapter boss.
- Chapter 2 first pass, not yet reviewed: the flats are big and open (check
  pacing); tide pools are lobed now but still stair-stepped on the 16 px grid;
  the Bilge Queen's mast stump is flat; the Skua recolour keeps light wing
  undersides. (Fixed in polish pass: hold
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
- Music: see "Audio revision round 1" for what is still open.
- Status box rows in battle are still 8 px apart (the box has room for a header
  plus 4 rows only).
- Window gradient is screen-wide (top windows lighter than bottom ones), not per
  window.
- Enemies don't lunge when attacking (they are on BG1); they flash instead.
- The title screen's lighthouse beam is faint.
- Play time does not count during battles.
