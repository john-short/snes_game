# Lantern Sea — content plan

Working plan for every map, event, song and tileset. The story outline is in
DESIGN.md; this file is the production list. Levels are the party's expected
level on arrival.

## Tilesets
| Tileset | Used by |
|---|---|
| village | Brindle, Port Gallow outskirts, hamlets (coastal grass, houses, docks) |
| interior | every house, inn, shop, lighthouse rooms (floors, walls, furniture, stairs) |
| cave | Gull Cave, Seabed Gate caverns (rock, pools, crystals) |
| world | Drained-sea overworld (seabed sand, mud, kelp, wrecks, island cliffs) |
| gallow_harbour | Port Gallow's dry harbour, painted (was `port`) |
| abbey | Sunken Abbey (wet flagstones, pews, stained glass, bells) |
| academy | Veil Academy city and Archive Tower (marble, bookcases, brass) |
| fort_out, fort_yard, fort_cells, fort_kennels, fort_deep, fort_quarters, fort_barracks, fort_armoury, fort_tower, fort_tower_top, fort_keep, fort_admiral, fort_sea | Fort Corvane: rooms painted whole by ts_fort.py (granite and brick faces, cobbles, flags, planks; cells, kennels, oubliette, chart room, barracks, armoury, signal tower, keep, sea-gate) |
| tower | the five lantern towers (one layout set, five palettes) |
| clock | Deep Clock (gears, brass, glowing conduits) |

## Songs
Written for Chapter 5 (in the table below): shoals, fort, corvane, tamsin, keeper,
argus. Written for Chapter 6: yacht, varrin, the shared tower tune in five
arrangements (tower_skerry, tower_gale, tower_mire, tower_lantern, tower_rime),
relit, tidal, frigate, tower_boss, hoarfrost, siege (the Veil under fire), flood (Interlude A's
precinct). Ch7: gate, meridian, meridian_guns, corvane_duel. Ch8: clock, regulator, warden
(final boss, phases 1-2), keeper_v1 (phase 3, a layer per verse), ending, credits, corvane_box (Imogen's roof).

**The tower tune** (Chapter 6) is one original melody whose first bar is the Keeper's
Song's head (`c f a`), so every tower carries the song. Each arrangement holds three
8-bar parts: A (the tower tune), B (its second phrase) and K (the Keeper's Song's first
eight bars, augmented to 4/4 or 6/8); the reference text is in F major / F minor and
each song transposes it with `k`. Skerry and Gale add their people's colour (Varrin
hand drums and a 3-beat steam hiss; the Fort Corvane march's head inverted on the
fife), Mire swaps B for the camp lullaby in minor, Lantern plays over the Archive's
ostinato, and Rime is the Keeper's Song itself (the whole first verse, then the
tower tune and the last verse) on the celesta. Item-get, save, inn and level-up are sound effects (`assets/audio/sfx.mml`).

**Key and lead table** (audio review r1 M9: keep keys and lead voices spread; 9
of 20 songs were in D and the flute led 9). Check this table before writing a new
song and add the new row in the same commit. The main theme (title, `c f a | g2 e`)
comes back in home (music box, section C), lighthouse (A minor), sorrow (C minor),
victory (reed waltz) and keeper (B-flat, the whole tune: the Keeper's Song); the ending brings it home in D major (keeper.mml in B-flat, the title at k-3).

| song | key / mode | metre | lead | use |
|---|---|---|---|---|
| title | F major | 3/4 | flute | title screen |
| home | C major (A minor B) | 3/4 | piano, music box | Brindle interiors |
| village | G major | 6/8 | flute | Brindle |
| lighthouse | A minor | 3/4 | flute | the lighthouse |
| cave | C# minor | 4/4 | horn, low choir | Gull Cave |
| flats | D dorian | 3/4 | flute | the Dry Flats |
| port | D major (B minor B) | 6/8 | reed | Port Gallow |
| inn | D major | 6/8 | flute | the Salt & Lantern |
| osk | A dorian | 6/8 | tin whistle | Osk's theme (he gives his name and joins) |
| wreck | C minor | 4/4 | cello | the *Halvard* |
| camp | G mixolydian | 6/8 | flute | Tidewife camp |
| abbey | D minor | 3/4 | choir, organ | the abbey |
| crypt | D minor | 4/4 | choir | the crypt |
| road | E minor | 4/4 | reed | pilgrim road |
| veil | F major | 3/4 | reed, marimba | Veil |
| veilinn | F major | 3/4 | music box | the Lamplighter's Rest |
| solenne | E-flat major | 4/4 | piano | Solenne's study |
| archive | A minor | 4/4 | flute | the Archive Tower |
| sorrow | C minor | 3/4 | cello | the Abbess, Hob's letter |
| mystery | F# (unsettled) | 4/4 | flute, pizz | night prologue |
| battle | E minor | 4/4 | brass, horn | random battles |
| boss | C minor | 4/4 | organ, brass | bosses |
| bellwraith | D minor | 3/4 | choir, organ | the Bellwraith |
| victory | C major | 4/4 then 3/4 | brass, reed | after battle |
| gameover | D minor | 6/4 | flute | party defeated |
| shoals | E-flat minor | 4/4 | guitar | the night crossing of the dry sea to the fort (wind bed) |
| fort | C minor | 4/4 | horn (fiddle double) | Fort Corvane interiors and yard; B section for the cells |
| corvane | E minor | 4/4 | horn an octave down (choir on the tune), brass in B | Admiral Corvane's theme, first at the interview |
| tamsin | G minor (B-flat B) | 4/4 | tin whistle as fife, flute double | Tamsin's leitmotif |
| keeper | B-flat major | 3/4 | horn (Hob), then flute (Mira) | the Keeper's Song: the title melody, the oubliette scene |
| argus | B minor | 4/4 | brass, choir; square/marimba ostinato | the Argus (Mode 7 boss) |
| yacht | A major | 6/8 | fiddle (flute in B; horn and flute sing the Keeper's Song's head in C) | the sand-yacht world map |
| varrin | F dorian | 4/4 (3+3+2) | accordion (the low reed), tin whistle double | Hask, the Varrin stilt town |
| tower_skerry | A-flat major | 4/4 | brass (horn in B) | the Skerry Light (Varrin hand drums, marimba coral) |
| tower_gale | G minor | 4/4 march | tin whistle as fife (flute double), brass in B | Gale Rock Station (Tamsin's key: her first posting) |
| tower_mire | F-sharp minor (A major K) | 6/8 | flute, choir hums the camp lullaby, fiddle | Mire Light |
| tower_lantern | A minor (C major K) | 4/4 | flute, piano in B, tubular bells in K; glockenspiel ostinato | the Veil Lantern (the Archive's key and ostinato, on purpose) |
| tower_rime | B-flat major | 3/4 | celesta (glockenspiel with piano in unison) | the Rime Light (Mira alone) |
| relit | E major | 4/4, 4 bars, no loop | brass | a tower relit (5.4 set piece, ~10 s) |
| tidal | F minor | 4/4 | fiddle (flute double) | Interlude A, the race against the tide |
| frigate | C-sharp minor | 4/4 | brass (fiddle double) | the frigate captain and bombard (minor boss, battle slot) |
| tower_boss | B-flat minor | 4/4 (3+3+2) | brass; horn sings the Keeper's head in B | four tower guardians (battle slot) |
| hoarfrost | B-flat minor | 4/4 (3+3+2) | music box (the Keeper's head in minor); fiddle in B (major) | the Hoarfrost, Mira alone at the Rime Light (battle slot) |
| siege | D minor | 3/4 march | brass (the Veil waltz's head); reed in B | the Veil under the frigate's guns (L6_SIEGE) |
| flood | E minor | 4/4, bass climbing a step a bar | fiddle (second pass an octave up), harp in sixteenths | Interlude A: the flooding court, cloister and nave |
| gate | F-sharp minor | 3/4 | oboe; violin double in A2; horn in B | Ch7: the Seabed Gate stair, causeway and sluice |
| meridian | G minor | 4/4 march | trumpet low with a violin above; horn in C | Ch7: the Meridian's decks |
| meridian_guns | B minor | 4/4, kick + timpani on 1 and the and-of-2 | trumpet riff; horn line in B (battle slot) | Ch7: the Meridian's guns (showcase #10) |
| corvane_duel | E minor | 4/4 | trumpet on Corvane's hymn; violin and choir in B (battle slot) | Ch7: the quarterdeck duel |
| clock | A minor | 4/4 tick (pizz 1 and 3, woodblock 2 and 4) | organ chords, oboe in B; the Warden's motif (falling fourths) in the cello | Ch8: the Deep Clock's maps |
| regulator | A minor | 4/4 | trumpet stamping the falling-fourths motif; horn in B (battle slot) | Ch8: the Regulator |
| warden | E minor | 3/4, 160 | trumpet: the Keeper's Song inverted; violin and choir in B (battle slot) | Ch8: the Warden, phases 1-2 |
| keeper_v1 | B-flat major | 3/4, 72 | music box on the Keeper's Song; `#mute` layers: each Sing unmutes the next (strings, choir, band) (battle slot) | Ch8: the Warden, phase 3 (one song for all four verses, no restart) |
| keeper_v4 | B-flat major | 3/4, 72 | the full arrangement (v2, v3 are unused, kept for song ids) | the ending, after the Warden |
| battle2 | G minor | 4/4, 156 | trumpet, horn in the Eb lift, choir in a half-time bridge (battle slot) | random battles from Chapter 6 on |
| corvane_box | E minor | 4/4, 60 | music box on Corvane's hymn, string pad, harp | the ending: Imogen on the Admiralty House roof |
| ending | D major | 3/4, 80 | horn, then violin with the band | Ch8: the flood and the Brindle morning |
| credits | F, A, F minor, A-flat, B-flat | medley | flute, violin, accordion, horn, then the band | the credits |

Gaps to fill with Chapters 7-8: Chapter 6 used A major, F dorian, A-flat, F-sharp
minor, E major, F minor, C-sharp minor and B-flat minor, and gave the fiddle (yacht,
tidal) and the accordion (varrin) leads. Still unused: E-flat minor and B major as
home keys, the reed (oboe) as a lead since veil. C and E minor are crowded (fort,
corvane were set by the plan). Avoid D minor. The ending should bring the Keeper's
Song home in F.

## Day ledger (story canon; every "N days ago" in the scripts obeys it)
Decided in story revision 1 (PLAN_CH5-8.md 3.1). Each .evt file carries the part it uses in its header.
| When | The world | Hob | Mira |
|---|---|---|---|
| Days -5..-1 | Brindle's flame burns blue five nights. Admiralty lamp inspectors fit "flame guards" (Clockwright snuffers out of the abbey's crates) to every keeper's lamp; the lieutenant from Gallow (Tamsin) does Brindle on the 3rd night. | Logs the blue flame and the inspector. | |
| Night 0 | The storm. Marines lift the shards from the five great towers at one hour; the chain goes slack and every guard on the sea snaps shut at once. The tide stops. The Index Engine goes strange and files two Proctors. Marines chain the abbey doors by morning. Tamsin times the stroke from the fort's signal tower (her cutter *Kestrel* lies dark off the fort); every tower's order says "night nought, at the first hour". | | |
| Day 1 | Harbours are mud, hollows still wet; the sea drains over three nights. Teo goes into the *Halvard* at first light. | Leaves before dawn (Rhee), Gull Cave, the flats. Night 1: crosses the Mawline by the Varrin stones (his Varrin chart). | Wakes, Gull Cave, out in the afternoon; Gallow at dusk (Durrow, Osk); sleeps at the Salt & Lantern. |
| Day 2 | | Reaches the abbey; the Abbess takes him in. | The *Halvard* at first light; Teo; Corvane in Durrow's office; the Mawline; sleeps on the sand. |
| Day 3 | By now the abbey's rock stands dry. | Before dawn: the bells ring wrong, out by the sea-gate (the Abbess floods the crypt behind him), the pilgrim road all day, Veil after dark: Solenne, the Lost Works, a note and a letter. Taken on the Academy steps that night by marines led by the lieutenant. | Climbs the rock at first light; the bells; the crypt drains. |
| Day 4 | | | The Abbess dies ("a day and a night" in the water); up the pilgrim road after noon; camps. |
| Day 5 | | | The old pilgrim; Veil at dusk; Pell joins; the Archive that night. |
| Day 6 | | Corvane interviews him in the keep that night, Mira in irons at the back. | Dawn in Solenne's study; Hob's letter. After dark: the Shoals; the Argus finds them at the gate near midnight; the cell. |
| Day 7 | Dawn: the gate-open signal; Corvane sails on the *Meridian* for the Seabed Gate (the gun at dawn). | The oubliette; takes the Argus's beam for Mira; carried down the Shoals by Durrow's men. | Small hours: Tamsin opens the cell; Osk, Pell; Vash; the oubliette; she shuts the Argus down. Ch6 counts in weeks from here. |
| Day 9 | | Brindle; put to bed (Rhee). | Brindle. |
| Day 26 | From tonight the frigate *Sable* stands off Veil and shells it (Corvane's order: no great lamp lit again). The *Meridian* is aground on a mud bar in the deep channel (Durrow's men see her stern lights in one place every night); Tamsin reckons a week or two to dig her off. | Sits up; gives Mira the lens and the rite. | Hob's bed; Teo and the *Gristle*; Hask (the elders confess: Admiralty coin to row the snuffer crates, the chart sold to Hob in the spring, Corvane's warning); the Skerry Light that night. |
| Day 27-30 | The Skerries' tide comes back a hand a day. | | Sleeps till dawn after the Skerry Light. Gale Rock (always after Skerry: its dock opens on SKERRY_LIT): the marines, the Roc; Corvane comes across the Banks on a launch (left the *Meridian* digging) and shows the Net: six stars. |
| Day 31 | Two basins refilling; the water runs into the Sump from both sides. | | Interlude A: the tide race to the abbey rock, the Tidewives led up through the flooding precinct into the chancel; Sallow leaves for the Mire Light that night on the reed boats, Wren after her. |
| Day 32 | The Mire Light burns: the Sump's tide rises. The Tidewives' reed floats go on the *Gristle*'s hull (it sails on shallow water). | | Before dawn Sallow climbs the Mire Light with the long pole and the snuffer cap; Wren comes ahead on the reed boats. The fog floors, the Mire Mother; Sallow and Mira light the lamp together. The Veil Lantern comes after the Mire (the Veil quay dock opens on MIRE_LIT; the Mire's end names Veil next). |
| Day 32-34 | The *Sable* (the *Meridian*'s escort) has shelled Veil every quarter hour since the Skerry Light (day 26); Ambry has thrown in with Solenne and the Proctors hold the square. | | The Veil Lantern: Fenwick (filed on Night 0, freed by Pell on day 5, so he never saw the arrest) knows the mirrors; Ambry's offer and Pell's refusal on the stair; the Prime Lens; the frigate. Sails in the polar dark after. |
| Day 35-36 | The Mire and the Veil tides in; the Veilreach floats the Meridian off her mud bar. | | Interlude B: the *Tern*'s picket on the Rime Shelf edge (Wick Aldous, Hannah Rook), Corvane's letter (four stars in the Net), the night run south; Mira sleeps round the clock and half again. |
| Day 37 | | | The Brindle morning: Hob up with a stick, the third verse. The Gristle sails north. |
| Day 40-41 | Night 40: the Rime Light burns, the north ice cracks and the sea comes home from the north; the Seabed Gate opens under Brindle. | | Three nights over the ice to the Rime Light; Mira climbs the last two floors alone; the Hoarfrost; Liss's book; all five lights; home asleep. |
| Day 42 | Night 41: the tide surges in to Brindle's harbour wall, then goes out further than ever: the Gate's basin under Brindle drains and the *Meridian* goes down the deep channel into it, grounding across the basin mouth. | Keeps Brindle's lamp, sitting down. | Ch7: the crack in Gull Cave's den, the drained deep, the Drowned Stair, the causeway, the sluice halls. |

## Fixed facts (story canon; Ch7-8 and the ending obey these)
- Mira is seventeen. Liss Tolle kept the Rime Light twelve years and was lost there **eleven years ago**, when Mira was six.
  The Brindle stone says LOST ON THE ICE (Hob's story); the Rime log shows she sat up with "something in the lamp". Mira
  has seen Liss's hand once, on the back of one of Hob's charts (Ch1 dresser: "Back before the ice sets...").
- Liss's lantern pin is **tin**, not silver. Hob's mother, Edda Tolle, kept Brindle; she rowed out and lit the Varrin's
  Skerry in the great storm, the winter its Varrin keeper lay sick (Interlude B; her Hall statue in Ch8).
- The Varrin chart: Hob told Mira he won it at cards; Maro sold it to him in the spring (Mira says so at Hask).
- The Keeper's Song has four verses (texts in CH8_ENDING.md 2.6): the first, the morning verse, Hob sings to the lamp
  but has never taught Mira ("you'll have it when the lamp's yours: I promised your mother"); she learns it in Ch8's
  Hall of Keepers. The second is the Abbess's (Ch3), the third Hob's (day 37), the last the Rime Light's own. Liss's saying, which Hob passes on:
  "Every keeper climbs the last stair on her own."
- Refrains are spent once. "So everybody gets a turn" is said aloud only as the game's last line (e8_ep_lamp), answering
  Liss's log ("M. asked again today why the light has to go round"). The full four-verse song is shown once, in the
  Warden's phase 3; after the fight and in e8_chair it is narrated ("she sings it all"), not printed again. Osk's
  arc closes on "Don't know." / "Don't mind not knowing." (Hask epilogue); nobody else gets that line.
- Ch8 reveals stay unspent before Ch8: nobody before the Hall of Keepers guesses the Warden is a keeper or "the first";
  Corvane never says he wrote Liss's "lost on the ice" report (ch8 k8_liss shows the "careful hand", unnamed) and never
  learns why the Admiralty sealed the Gate (the Key Light is his own midshipman's reading, not Admiralty intent). Pell asks
  what "a Warden unwound" means in Ch7; ch8 k8_tobiah answers it. Corvane has counted the stars **nineteen** years.
- Town chatter follows the story. Towns the party revisits (Brindle, Gallow, Hask) branch each NPC on the latest
  milestone first: Brindle `C7_HOME` > `GALE_LIT` > `CH5_END`; Gallow `GALE_LIT`/`SKERRY_LIT` > `S6_TOLD`; Hask adds
  `VEIL_LIT` (water under the stilts). Labels `np0..` in the NPC script. An NPC who leaves in the story gets a map
  condition (Wren `unless JOURNAL`: she leaves for the abbey on Ch1's day; the Gallow lieutenant `unless TAMSIN_JOINED`;
  Teo `if TEO_INN`, set at the rescue and cleared when he sails the Gristle to Brindle; Solenne's study `unless
  L6_SOLENNE_UP`, cleared after the square). Map conditions take one flag, so a stay that ends needs its own flag.
  Veil: `C7_HOME` > `L6_FRIGATE` (siege over) > the Ch3/4 lines; the Tern camp adds `RIME_LIT`. Gallow stays dry
  until the ending. No named character may stand on two maps under the same flags (sweep the map NPC lists by sprite).
- The Net: seven stars the night the sea went (and when Corvane taught it); every lit tower takes one: six after the
  Skerry, five at Gale Rock (the telescope), four after the Mire, three after the Lantern (Corvane's letter), two and a
  flickering third after the Rime. All seven again in the epilogue.
- Ch8 canon seeded in Ch1-4 (keep these consistent): Edda named in the prologue and by Rhee (the Skerry); Old Ennis's
  gran names Orla, the first keeper who went down to mind the works; Corin's "drowning hole" past Brindle's harbour
  wall, leaded by the Admiralty "a hundred years back"; Gallow's old man: keepers once went down to sit up with the
  Clock in a long winter; Archive orrery: a thumb-sized brass woman on the hub; the pulp ledger's first page: "The Rite
  of the Long Night. Struck out as superstition, under the Lamp Act", a hundred and three years ago; Ilse: "the first
  verse is his to give".
- Names used once only: Pike is the Gale Rock private (the fort's sleeping sentry is Crake); the Ch1 chapel mourner is
  Widow Marl. Liss is only Mira's mother.

## Style sheet (names and spellings)
- "the pilgrim road" (never Sea Road or Sea Lane); "the seabed" (not sea bed or sea floor); "the abbey" in lower
  case unless it is a full name (the Sunken Abbey, the Abbey of the Rock).
- Mira says "Father", never "Dad". Hob is "Father" to her and "the keeper" to strangers.
- Who calls Mira what: Wren "child"; the Abbess "keeper's girl"; Solenne "Miss Tolle"; Durrow "keeper" (half joking).
- Portrait expressions: `Mira[happy]:` etc. (happy, sad, angry, surprised) for Mira, Osk, Pell and Tamsin, only where the
  feeling is plain from the line; a dry joke is happy, determination is angry, shock or a discovery is surprised. Untagged = neutral.
- "Forty years" belongs to Fisher Tam and Solenne only. Real weekday names are not used.
- The lighting rule, said the same way everywhere: the five great towers wind the Clock; every keeper's lamp is a link
  in the chain that carries their light down to it. One dark lamp weakens the chain; all dark at once cuts it.
- The Keeper's Song: Hob sings it to the lamp; Mira knows only the tune until the Abbess teaches her a verse
  ("Hold fast the light, and let it go; the sea comes home to those who know.").

Measured lengths (whole-game play review r1, dev c3dccee, project files milestones/whole-game-play-r1/report.md):
first play about 13.1 h (10.3-15.0): Ch1 56 min, Ch2 54, Ch3 70, Ch4 71, Ch5 104, Ch6 towers + Interlude A 173,
Veil Lantern 45, Interlude B + Rime 48, Ch7 58, Ch8 + ending 106. Chain levels at each chapter's end:
7 / 11 / 14 / 22 / 27 / 37 / 39 / 41 / 44 / 45. The headings below give the plan bands where nothing newer is known.

## Chapter 1 — Brindle Isle (Lv 1-6, ~60 min)
Maps: brindle (village), tolle_house (Mira's home, 2 floors), lighthouse (3 floors:
base, stair, lamp room), inn (Aunt Rhee), shop (Bram's general store), chapel,
gull_cave_1..3, gull_cave_boss.
Events:
1. Prologue: black screen text, storm, the lamp dies. Mira wakes at home.
2. Mira finds Father's room empty; a note "Gone to the lamp" — the lighthouse.
3. Village: the harbour is mud, boats lie on their sides; villagers' reactions.
   Aunt Rhee gives Tonics; Bram sells gear; children point at the lighthouse.
4. Lighthouse: lamp room dark, the great lens cracked, Father's journal page:
   "The Abbey bells answer the Clock. If the light fails, go below." A draught from
   a crack: a passage behind the lighthouse into Gull Cave opened by the low tide.
5. Gull Cave: tutorial dungeon (chests, a lantern shrine), Hermit King boss.
   Beyond: the cave opens onto the dry seabed. Mira finds Hob's Journal.
6. Back in Brindle (optional) / onward to the Dry Flats.

## Chapter 2 — The Dry Flats & Port Gallow (Lv 6-9, ~75 min)
Built (first pass, Dec 13); see STATUS.md for what is in and what is weak.

**Maps**
- `flats` (seabed tileset, ~80x56, song flats): the drained seabed between Brindle and
  Port Gallow. Cracked mud, wet sand, salt pans, kelp beds (encounters), coral heads,
  rock spires, stranded hulls, a whale's ribcage, a dead lantern buoy. Gull Cave's mouth
  opens in Brindle's cliff on the west edge; Port Gallow's quay is on the north-east
  island; Wreck Hollow is a sunken bowl in the south; the Mawline (a deep trench still
  holding the last water) blocks the east until Osk shows the crossing.
- Port Gallow is two maps (Dec 15 redraw). `gallow` (own painted tileset `gallow`, 48x26,
  song port): the high street (net loft, the Salt & Lantern, the brick chandlery, the
  harbourmaster's clock tower, Ropewalk Lane's steps, the bonded store, cottages, the
  smokehouse), the market square with its pump, stalls and the Admiralty notice board, the
  net yard west, the boatyard terrace east, the quay with its crane and the top of the
  harbour wall. `gallow_harbour` (painted tileset `gallow_harbour`, 48x16): the dry harbour below the
  wall, a tide channel and pool, the beached brig, the Admiralty launch, and the Varrin moorings
  where Osk's salvage boat *Gristle* sits in the mud. Stairs at x 8 and 24 (and the ladder at 14) join them.
- Interiors (interior tileset): `gallow_inn` (The Salt & Lantern), `gallow_shop`
  (chandlery), `gallow_office` (harbourmaster Durrow), `gristle` (Osk's cabin).
- `wreck_1`, `wreck_2`, `wreck_hold` (wreck tileset, song wreck): the *Halvard*, an
  Admiralty supply hulk lying on its side in Wreck Hollow. Tilted decks, cargo nets,
  breached hull plates showing sand; a capstan puzzle that swings a cargo boom to bridge
  a gap; crates stamped with the fouled anchor. Boss in the hold.
  Revision 1 added `wreck_gun` (the gun deck, heeled over, everything slid to the low
  side), `wreck_cabin` (dark, quiet; the sealed manifest naming the Abbey of the Rock
  and Fort Corvane and Commodore Vash; the sea chest with the Capstan Bar, guarded; the
  captain's lamp) and `wreck_flood` (the flooded deck, planks between bilge pools, arms
  chests). The capstan needs the bar.

**Story beats**
1. Leaving Gull Cave: Mira sees the sea floor for the first time. The journal page
   points to the Abbey "east, past the Mawline".
2. Port Gallow is in chaos: ships beached, folk blaming the Varrin ("they smelt it
   coming"). Captain Durrow keeps order. A young Admiralty lieutenant (Tamsin, unnamed
   cameo) posts a notice putting every lantern "under Admiralty care".
3. People say only a Varrin diver knows a way over the Mawline. Osk Varr is at his
   beached boat, waiting for his partner Teo, who went into the *Halvard* at first light.
   "Not my sea." Mira offers to help; Osk joins to find Teo, and they go at first light.
4. Wreck Hollow: Osk's first battles (Undertow). Inside: Admiralty crates with the
   fouled-anchor stamp; Osk goes quiet. Teo is pinned in the hold by the Bilge Queen.
5. Boss: the Bilge Queen, a giant isopod coiled around the mainmast stump.
6. Teo tells the manifest himself (he tore the page out: "Varrin boats, Osk. Ours."). Back in
   Gallow, Durrow thanks them; Osk deflects about the stamp ("I've seen it. Around."). Then
   **Corvane** comes into the office for Durrow's lamps, stops at Mira's lantern pin, and tells
   Durrow to count the stars (the plan stages it at the quay with his launch on runners; that
   needs a map change, so it is in the office for now: STATUS.md).
7. At the Mawline, Osk shows the old Varrin stepping-stones, and Hob's chalk lantern on the
   cairn: a keeper knew the Varrin road ("Who sold a keeper our road?"). End of chapter 2.

**Enemies** (hand-composed): Mudskipper, Sand Ray (new shapes); Flats Crab, Skua,
Stranded Eel, Dune Slime (recolours of Ch1 art); in the wreck: Ship Rat, Sea Louse,
Barnacle Lurker (new). Boss: Bilge Queen.
**Songs**: flats (open, lonely: guitar, flute, soft strings), port (busy shanty in
6/8: reed, pizz, bass), wreck (creaking low strings, dripping bells).

## Chapter 3 — Sunken Abbey (Lv 10-14, ~70 min) — first pass built
Maps: abbey_court (the Tidewife camp in the precinct, under the abbey's west
front), abbey_cloister, abbey_chapter (the Abbess's daybook and the writ she
signed), abbey_scriptorium (the Tide Hymn; the Ringer's Key, guarded),
abbey_refectory (the novice Ama; chests), abbey_nave, abbey_belfry (four bells),
abbey_crypt, abbey_ossuary (the ringers' plaque; chests), abbey_vault (the
fallen great bell; Bellwraith; the Abbess).
Chronology: the town below drowned 300 years ago and the abbey on its rock
stood. A month ago Varrin boats (Osk's clan) brought sealed crates under a writ
the Abbess signed. Hob reached the abbey on day 2; Mira and Osk arrive at first
light on day 3 (Day ledger above).
People: Mother Sallow (Tidewife leader, believes the sea is resting), Sister
Wren (from Brindle, starting to doubt), the entranced acolytes, Abbess Ilse
(head of the Tidewives; took Hob to the great bell, sent him on through the
crypt's sea-gate toward Veil with the bell scores, then held the Bellwraith in
the flooded crypt for a day and a night; she teaches Mira a verse of the Keeper's
Song as she dies).
Route: court -> cloister -> chapter house (daybook, writ) -> scriptorium (hymn,
Ringer's Key) -> refectory (optional) -> nave (acolytes) -> belfry (great,
treble, mid; the cracked bell is always wrong) -> crypt (snuffers, seal, Osk's
admission) -> ossuary (optional) -> vault: Bellwraith -> Abbess -> back in the
court Osk commits to the journey.
Events: Tidewives welcome the dry sea. Bell puzzle (ring bells in order to drain
the crypt). Bellwraith boss. Admiralty seals on the lantern snuffers. Abbess's
dying words: "Veil remembers what the bells forgot."
**Songs**: camp (flute lullaby in 6/8; the Tidewives hum it), abbey (choir hymn
over organ; flute B section; the drowned-town C section), crypt (slow choir,
timpani heartbeat; strings at the sea gate), bellwraith (boss: 3/4 danse
macabre, the bells ring the Tide Hymn).

## Chapter 4 — Veil Academy (Lv 15-20, ~90 min)
Built (first pass, Dec 13; revision 1 added the road and two rooms); see STATUS.md.
**The pilgrim road** (`pilgrim_road`, built in ch4.py): from the abbey's sea-gate
north to Veil's quay. Hob's chalk lantern on the milestones; an old pilgrim at the
shelter saw him pass near sundown "yesterday, or the day before" with the drowned walking behind him.
**Maps** (tools/maps/ch4.py, tileset `veil`): `veil` (the city: Academy front with
the barred gate and Solenne's garden door, the Lantern Square with fountain,
statues and two stalls, the dry Little Canal, the south terraces and the harbour
steps, the quay down to the pilgrim road), `veil_inn` (the Lamplighter's Rest),
`veil_study` (Solenne's study; its stair climbs into the tower), `archive_1` the
Stacks, `archive_2` the Reading Room, `archive_3` the Orrery Gallery,
`archive_top` the Index, `archive_pulp` the Pulping Room (off the Stacks),
`archive_lost` the Lost Works (off the Gallery: Hob's letter).
**Cast**: Pell Quine (second-year, talks a great deal, sparks from his
fingers), Archivist Solenne (old, ink to the knuckles, dry), Proctor-General
Ambry (cold, sure the Admiral is saving everyone), the Lamplighter's Rest (its innkeep is unnamed).
**Route**: the pilgrim road -> Pell and the Proctors on the quay -> the inn (Pell
joins) -> Solenne's garden door -> the Archive Pass -> the Stacks (Ambry) -> the
Reading Room (lamps east, south, west, north) -> the Gallery (catalogue chain:
Codex -> Lost Works -> the Moon -> fourth case from the west) -> the Index
Engine -> the Codex and Corvane's dispatch -> Solenne.
**Revelation**: the Clockwrights set a Warden in the Clock; five great lanterns
wind it and every keeper's lamp carries their light down to it (the chain); it
turns that light to tides and seasons; unwound, it hungers and will take light
from lamps, stars and the living. Corvane wants it starved. Corvane's dispatch in
the Codex is the one place Ch4 says Hob is held at Fort Corvane. Hob's long letter
(the blue flame was the Clock already hungry; the Admiral "afraid of the right
thing") is handed to Mira by Solenne at the end; the Lost Works holds only his
short note and his blade.
**Songs**: veil (F major waltz), archive (A minor ticking ostinato).

> Chapters 5-8 below are the original outline. The detailed plan that
> replaces them (new levels, the towers tied to peoples, story canon
> decisions) is [PLAN_CH5-8.md](PLAN_CH5-8.md); update this list from it as
> each chapter is built.

## Chapter 5 — Fort Corvane (Lv 23-27 in play: the chain arrives at 23, leaves at 26; plan band 24-28; ~75 min planned) — review r2 fixes in
Maps (tools/maps/ch5.py; painted rooms from tools/art/ts_fort.py): shoals, fort_gate, fort_yard (hub, the
Argus searchlight), fort_cells_1, fort_kennels, fort_cells_2 (oubliette), fort_chartroom, fort_barracks
(Tamsin's bunk: heal and save), fort_armoury, fort_signal_1/2/top, fort_keep_1, fort_keep_2, fort_seagate.
Events (assets/scripts/ch5.evt, prefixes `s5_` and `f5_`):
1. Solenne sends them out after dark (ch4.evt `vs_init`); the Shoals by the marker road (picket, the Kestrel).
   Side area `kestrel` (the cutter's cabin, through her hatch): a nest fight (sh2), her lamp kept lit (Bryce, on
   his picket), and her log with the six crew and their ports (`KESTREL_LOG`: Wick Aldous of Gallow, Jenna Marr of
   Veil, Old Pim of the abbey rock, Dace Fell of Hask, Ness Corley of Gale Rock, Hannah Rook of the Rime Shelf;
   the Kestrel crew quest, PLAN_CH5-8). Party talk on the causeway (`f5_talk_walls`).
2. The Argus catches them at the gate; Vash takes Mira's lantern; Osk to the kennels, Pell to the chart room.
3. Mira wakes alone; brought up in irons to Corvane's quarters: the interview with Hob (the stars, the
   Warden, "A dry sea can be crossed. A dark sky cannot be relit.", Liss's pin, "Don't."). Corvane will sail
   at dawn and orders Vash to hold them.
4. Tamsin opens the cell and tells what she did (flame guards, night 0's signal lamps, the Academy steps). Joins at the party's average level.
5. Kennels: hounds, then Osk (silent at Tamsin). Chart room: Pell burns the Gate page; the guards fight.
6. Yard: Tamsin explains the Argus; keep to the shadows. Barracks: the roster code, night 0's standing orders,
   Tamsin's bunk: three camp scenes, one per rest as the night goes on (Osk settles it with her; after Pell is
   freed, the lamp table's sixth line and the Kestrel: her crew list if `KESTREL_LOG`; after the signal tower, Mira
   and Tamsin on Brindle and Hob's tea). Pell on the Argus lens below the chart room (`f5_talk_tower`).
   Armoury: Gun Drones; Naval Pistol, Officer Coat.
7. Signal tower: the lamps that timed night 0; the flag puzzle (code book + roster -> halyards). The keep's
   portcullis lifts; the Meridian's gun at dawn; from the top, her sails, and a patch of sky with no stars.
8. Keep hall: the keeper's portrait (young Corvane beside a woman in a keeper's coat with Mira's pin; plaque:
   THE RIME LIGHT). Vash on the stair: the Cell Key and Hob's lantern.
9. The grate, the oubliette: Hob (the Abbess's message delivered, Liss Tolle and the Rime Light told for the first time).
10. The Argus turns on the yard: Hob takes the beam; Mode 7 boss; Mira walks the broken beam along the north wall and hauls the turret lever
    (three held-A hauls, script op `haul`: the bar fills, the engine kicks back, the beam gutters; the third with the whole party). The sea-gate: Durrow's
    men (Teo talked) carry Hob home. Temporary end of Chapter 5.
Signal codes: KESTREL, ANCHOR, DAWN (halyards 4, 1, 2); after a wrong hoist MERIDIAN, STORM, KESTREL (3, 0, 4).
Flags: listed in the ch5.evt header.

## Chapter 6 — The Five Towers (Lv 27-41 in play; ~4 h 30 for a first play: towers + Interlude A ~2 h 55, Veil Lantern ~45 min, Interlude B + Rime ~50 min)
Maps per tower: <t>_1, <t>_2, <t>_top (ember, frost, gale, mire, glass).
Each relit tower restores a little tide and opens new paths on the world map.
Bosses: Cinder Matron, Hoarfrost Colossus, Tempest Roc, Mire Mother, The Faceted.

## Chapter 7 — The Seabed Gate (Lv 41-44 in play, ~60 min)
Maps: gate_1..3, gate_flagship (Corvane's beached flagship on the gate).
Events: Corvane battle; he understands; sacrifices the flagship's light.

## Chapter 8 — The Deep Clock (Lv 44-45 in play, ~1 h 45 with the ending and credits)
Maps: clock_1..4, clock_heart. The Warden. Ending and epilogue across towns,
credits.
