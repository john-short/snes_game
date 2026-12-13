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
| port | Port Gallow town (stone quay, warehouses, beached ships) |
| abbey | Sunken Abbey (wet flagstones, pews, stained glass, bells) |
| academy | Veil Academy city and Archive Tower (marble, bookcases, brass) |
| fort | Fort Corvane (iron, brick, cannon, cells) |
| tower | the five lantern towers (one layout set, five palettes) |
| clock | Deep Clock (gears, brass, glowing conduits) |

## Songs
Written for Chapter 5 (in the table below): shoals, fort, corvane, tamsin, keeper,
argus. Planned (still to write): tower (shared, per-tower
arrangement via tempo/instrument), seabed, clock, warden (final boss), ending,
credits. Item-get, save, inn and level-up are sound effects (`assets/audio/sfx.mml`).

**Key and lead table** (audio review r1 M9: keep keys and lead voices spread; 9
of 20 songs were in D and the flute led 9). Check this table before writing a new
song and add the new row in the same commit. The main theme (title, `c f a | g2 e`)
comes back in home (music box, section C), lighthouse (A minor), sorrow (C minor),
victory (reed waltz) and keeper (B-flat, the whole tune: the Keeper's Song); the ending should bring it home in F.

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
| corvane | E minor | 4/4 | strings (fiddle double), brass in B | Admiral Corvane's theme, first at the interview |
| tamsin | G minor (B-flat B) | 4/4 | tin whistle as fife, flute double | Tamsin's leitmotif |
| keeper | B-flat major | 3/4 | horn (Hob), then flute (Mira) | the Keeper's Song: the title melody, the oubliette scene |
| argus | B minor | 4/4 | brass, choir; square/marimba ostinato | the Argus (Mode 7 boss) |

Gaps to fill with Chapters 6-8: B-flat, E-flat minor, B minor and G minor now
have a song each (keeper, shoals, argus, tamsin); accordion and fiddle still have
no lead of their own. C and E minor are crowded (fort, corvane were set by the
plan). Avoid D minor.

## Day ledger (story canon; every "N days ago" in the scripts obeys it)
Decided in story revision 1 (PLAN_CH5-8.md 3.1). Each .evt file carries the part it uses in its header.
| When | The world | Hob | Mira |
|---|---|---|---|
| Days -5..-1 | Brindle's flame burns blue five nights. Admiralty lamp inspectors fit "flame guards" (Clockwright snuffers out of the abbey's crates) to every keeper's lamp; the lieutenant from Gallow (Tamsin) does Brindle on the 3rd night. | Logs the blue flame and the inspector. | |
| Night 0 | The storm. Marines lift the shards from the five great towers at one hour; the chain goes slack and every guard on the sea snaps shut at once. The tide stops. The Index Engine goes strange and files two Proctors. Marines chain the abbey doors by morning. | | |
| Day 1 | Harbours are mud, hollows still wet; the sea drains over three nights. Teo goes into the *Halvard* at first light. | Leaves before dawn (Rhee), Gull Cave, the flats. Night 1: crosses the Mawline by the Varrin stones (his Varrin chart). | Wakes, Gull Cave, out in the afternoon; Gallow at dusk (Durrow, Osk); sleeps at the Salt & Lantern. |
| Day 2 | | Reaches the abbey; the Abbess takes him in. | The *Halvard* at first light; Teo; Corvane in Durrow's office; the Mawline; sleeps on the sand. |
| Day 3 | By now the abbey's rock stands dry. | Before dawn: the bells ring wrong, out by the sea-gate (the Abbess floods the crypt behind him), the pilgrim road all day, Veil after dark: Solenne, the Lost Works, a note and a letter. Taken on the Academy steps that night by marines led by the lieutenant. | Climbs the rock at first light; the bells; the crypt drains. |
| Day 4 | | | The Abbess dies ("a day and a night" in the water); up the pilgrim road after noon; camps. |
| Day 5 | | | The old pilgrim; Veil at dusk; Pell joins; the Archive that night. |
| Day 6 | | | Dawn in Solenne's study; Hob's letter. Ch5 starts that night. |

## Style sheet (names and spellings)
- "the pilgrim road" (never Sea Road or Sea Lane); "the seabed" (not sea bed or sea floor); "the abbey" in lower
  case unless it is a full name (the Sunken Abbey, the Abbey of the Rock).
- Mira says "Father", never "Dad". Hob is "Father" to her and "the keeper" to strangers.
- Who calls Mira what: Wren "child"; the Abbess "keeper's girl"; Solenne "Miss Tolle"; Durrow "keeper" (half joking).
- "Forty years" belongs to Fisher Tam and Solenne only. Real weekday names are not used.
- The lighting rule, said the same way everywhere: the five great towers wind the Clock; every keeper's lamp is a link
  in the chain that carries their light down to it. One dark lamp weakens the chain; all dark at once cuts it.
- The Keeper's Song: Hob sings it to the lamp; Mira knows only the tune until the Abbess teaches her a verse
  ("Hold fast the light, and let it go; the sea comes home to those who know.").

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
- `gallow` (port tileset, 48x38, song port): stone quays above the mud, warehouses,
  ships beached against the quay wall on their sides, a market square, the harbourmaster's
  tower, an Admiralty notice board with marines, and the Varrin moorings where Osk's
  salvage boat *Gristle* lies keeled over.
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

## Chapter 5 — Fort Corvane (Lv 20-24, ~75 min; see PLAN_CH5-8.md)
Maps: fort_gate, fort_yard, fort_barracks, fort_cells, fort_keep.
Events: captured on approach; Tamsin frees them, disillusioned. Rescue Hob from
the cells; Commodore Vash boss. Corvane's plan revealed by his journal. Hob is
wounded and goes home to Brindle with Durrow's men.

## Chapter 6 — The Five Towers (Lv 21-31, ~150 min)
Maps per tower: <t>_1, <t>_2, <t>_top (ember, frost, gale, mire, glass).
Each relit tower restores a little tide and opens new paths on the world map.
Bosses: Cinder Matron, Hoarfrost Colossus, Tempest Roc, Mire Mother, The Faceted.

## Chapter 7 — The Seabed Gate (Lv 31-35, ~60 min)
Maps: gate_1..3, gate_flagship (Corvane's beached flagship on the gate).
Events: Corvane battle; he understands; sacrifices the flagship's light.

## Chapter 8 — The Deep Clock (Lv 35-40, ~80 min)
Maps: clock_1..4, clock_heart. The Warden. Ending and epilogue across towns,
credits.
