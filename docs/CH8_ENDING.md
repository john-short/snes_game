# Chapter 8 (the Deep Clock), the ending, the epilogue and the credits

Status: **design + draft script, not built.** This is the detailed build plan
for PLAN_CH5-8.md section 7. It replaces that section's outline where the two
differ (it says where). The draft dialogue is in `assets/scripts/drafts/`
(`ch8.evt`, `ending.evt`, `credits.txt`); that folder is not compiled (scriptc
reads only `assets/scripts/*.evt`), so a builder moves each file up one level
when its maps exist. When this chapter is built, move the as-built facts into
CONTENT.md and STATUS.md and mark this file **built**. If this file and the
code disagree, the code wins: fix this file.

Contents
1. What Chapter 8 has to pay off
2. Canon decisions made here (the Warden, the rite, the Gate's seal, verse 1)
3. Levels, length and words
4. Maps, beat by beat
5. Puzzles (exact rules and a worked solution for each)
6. Encounters
7. Bosses: the Regulator and the Warden
8. The ending
9. The epilogue
10. Credits
11. The clear save
12. Engine needs (new ops, modes and data)
13. Songs, art and showcase effects
14. Flags
15. Dialogue space budget
16. Open questions for the builder

---

## 0. Build status (Dec 14)

Built (first pass): the seven Deep Clock rooms, ch8.evt from the escapement to the Warden fight, the encounters and
the Regulator, five field sprites, tools/emu/play_ch8.py. See STATUS.md "Chapter 8". The script
review's fixes (project files milestones/ch8-script-review) are in ch8.evt: Osk's well on Arren, the one-winder gear
puzzle, Hob about forty, the mitten on the chair back, Sallow's plaque, Tamsin's well on the Article Nine seal,
Pell's "unwound" line, Osk looks for his father at the Varrin plinth, Mira's well solo with its own fight, Hall
reactions trimmed. M2 built the Warden's three phases with the Sing command, the ending and epilogue
(assets/scripts/ending.evt, on stage maps ep_* from tools/maps/ch8_end.py: copies that drop NPCs/warps, `EXTRA`
adds lines back, `CELLS` changes single metatiles such as Hob's chair in ep_morning; the Hall of Keepers' memories
play on copies too: mem_tobiah, mem_liss, mem_hob, inits m8_* in ch8.evt, back to the statue through k8_init), the credits roll
(assets/scripts/credits.txt -> tools/credits.py -> src/menu/credits.asm) and the clear save. Where this doc and ch8.evt differ on the gear puzzle (section 5.2),
ch8.evt wins: one winder at the entrance, pawls on islands AB and BC.

## 1. What Chapter 8 has to pay off

Every thread the game has been pulling on ends here. Each one gets a scene, in
this chapter or the epilogue, delivered by a person (PLAN 3.4: no plot by
document on the main path).

| Thread | Set up | Paid off in |
|---|---|---|
| Mira's want and flaw: to be a keeper; she holds on and goes alone | Ch1 "Don't follow"; Rime "Every keeper climbs the last stair on her own" | The heart: she gives her light for a night, and lets the others hold the lamps (she does not go alone this time) |
| The Keeper's Song | Ch1 tune only; Ch3 verse 2 (Ilse); Interlude B verse 3 (Hob); Rime verse 4 (Liss) | Hall of Keepers: she finally hears verse 1, the morning verse Hob never taught her. The Warden phase 3: she sings all four. Ending: she sings verse 1 to Brindle's lamp in the morning, and Hob wakes and says the lamp is hers |
| Light taken vs light given | Codex (Ch4), the Hoarfrost (Ch6), Corvane gives the Meridian's lamp (Ch7) | The Warden is a keeper who held on; Mira gives |
| "So everybody gets a turn" | Liss's log: why the light goes round | The rite is renewed: keepers take turns going down each long winter. Last line of the game before the credits |
| The relighting cost: Mira sleeps longer each time | Ch6 camps, Hob in Interlude B | She is the light for one night and wakes in the morning. It came back, as Liss said |
| The stars going out (the Net: 7 stars, 3 left and a 4th flickering) | Corvane Ch5-7, the letter's P.S. "Practise the seventh star" | Kept light goes free when the Warden lets go; in the epilogue Imogen Corvane finds all seven, the seventh faint |
| Corvane's letter | Interlude B (Tamsin read it aloud), Ch7 (he asks her to deliver it) | Epilogue: Tamsin hands it to Imogen herself |
| Liss's death | Hob's version (lost on the ice, Ch5); her log (something in the lamp, Ch6) | Hall of Keepers: her memory shows the truth, that she sat up with the thing in the lamp and gave it light until it took her. Corvane wrote "lost on the ice" in the report (Tamsin: "in somebody's careful hand") |
| The red mitten | Rime station house: "I'll take it home" | Epilogue: hung on the hook by Brindle's lamp-room door |
| Osk's elders | Ch6 Hask | Epilogue: Osk fishing with the elders; Hask's own lamp lit on the stilts |
| Pell watched, then acted | Ch5 burned page; Ch6 refused Ambry | The wells: he turns a Clockwright dial without finishing the sum. Epilogue: teaching, losing his place |
| Tamsin follows orders and fills in the paperwork after | Ch5-7 | The wells: she breaks the Admiralty's own seal on the Gate's well. Epilogue: commands the fort, relights the Argus as a light, not a weapon |
| The Tidewives | Ch6 Mire Light: Sallow and Wren | Epilogue: Sallow rings the abbey bells; Wren and Ama carry the baskets to the children |
| Hob and Solenne's "word" | Ch4 | Epilogue: a letter, at last, which Hob reads aloud and disagrees with |

## 2. Canon decisions made here

These fill gaps the plan left open. They are consistent with every line in
ch1-ch6 scripts as of dev `b81da70`; the build thread was told about them.

**2.1 The Warden is Orla, the first keeper.** The Codex (ch4.evt:630) says the
Clockwrights set "a Warden in it, a mind of brass and light". That is how the
Clockwrights wrote it up. The Hall of Keepers shows what they left out: the
mind was a woman, the first keeper, Orla, who asked to be set in the Clock to
keep its light forever. "You'll never need another keeper." She was proud,
young and kind, and she meant it.

**2.2 The rite of the long night.** The Clockwrights knew one keeper cannot
keep a light forever. Their rite: every long winter (about once a generation)
a keeper goes down through the Gate and sits one night in the keeper's chair at
the heart, giving the Clock her own light, so the Warden can rest and the
Clock be wound. The keeper wakes in the morning, tired, and goes home. The
Rime Light's keepers kept the rite's verse (verse 4, "be the light
yourself"); that is why only the Rime's keeper knew it (Hob, Interlude B).

**2.3 The Gate was sealed 103 years ago, by the Admiralty.** When the
Admiralty took the great towers into supply (the Lamp Act), it sealed "the
drowning hole under Brindle" after the last keeper who went down, **Tobiah
Wake** of the Rime, slept three days on his return and was thought dead. The
rite was struck out as superstition. Orla kept the Clock alone after that,
then held on, then hungered: "a hundred years" is how long the stars have been
going out (Corvane, ch6.evt:878, "slowly, once, one a decade, and now a little
faster every year"). Nobody alive knows this; the Hall of Keepers tells it in
Tobiah's memory. It makes Corvane's institution the cause of the thing he was
fighting, which he never learns; Tamsin does.

**2.4 Every keeper is in the Hall.** Every keeper's light ran down the chain to
the Clock every night, and Orla kept a little of each: a statue and a memory.
Living keepers too (Hob's statue is young). The light the Warden took and did
not give back is in the Hall as Hollow Keepers (the enemy) and in the sky as
the missing stars. When she lets go, it goes back.

**2.5 Liss's death.** Liss went up to sit with the cold thing in the Rime's lamp
(the Hoarfrost's first growth), gave it her light all night to keep the Rime
burning, and in the morning the lamp was burning and the chair was empty. Hob
was told "lost on the ice fetching a sledge" by the Admiralty's spring report,
which Corvane, a young supply officer, wrote. Corvane knew the chair was empty
and the lamp lit; he didn't know what it meant, and he wrote what a ledger can
hold. This is shown, not told: the Hall memory, and one line from Tamsin.

**2.6 Verse 1, the morning verse.** Hob sang it to Brindle's lamp every
morning; Mira never learned the words. Orla has heard it every morning for
thirty years down the chain, from Hob's lamp. In the Hall, Hob's memory (Hob
young, Mira a baby in a fish basket on the lamp-room floor) gives it:

> "Wake, little lamp, and look about; the night came in, the tide went out.
> Go round, go round for everyone, and I'll be here when day is done."

"Go round for everyone" is Liss's "so everybody gets a turn": the lamp goes
round, the keepers take turns.

The whole song, in order (the order Mira sings it to the Warden):
1. *Wake, little lamp, and look about; the night came in, the tide went out. Go round, go round for everyone, and I'll be here when day is done.* (Hob; Hall of Keepers)
2. *Hold fast the light, and let it go; the sea comes home to those who know.* (Abbess Ilse; Ch3)
3. *Give the lamp what light you keep; it burns the longer while you sleep. And should you wake, then wake and go; and should you not, the sea will know.* (Hob; Interlude B)
4. *When the lamp burns low and the night is long, be the light yourself, and keep the song; and the sea will keep you while you're gone.* (Liss; the Rime Light)

**2.7 Mira's cost (open question 3, decided).** One night. She is the light
from midnight to dawn and wakes in Brindle's lamp room in the morning, herself.
The Clock will call a keeper every long winter, and the keepers of the sea will
take turns; Mira will go again some winter, and so will Osk (Hask's new lamp),
and others. Bittersweet, not tragic; the cost has been rehearsed three times.
Orla rests: after the night she walks up the chain with the other kept lights
and is the seventh star of the Net (implied by placement, never stated: the
epilogue sky has a new faint star where Imogen looks).

**2.8 How Mira gets home.** She was the light, and the light runs up the chain
to the lamps; she wakes beside the nearest one that knows her hand, Brindle's.
Hob climbed the lighthouse stair with his stick when Brindle's lamp lit itself
at midnight, and sat up with it. The others come up from the Gate in the
morning on the rising water: the sea floods the Gate stair and they ride it up
in the Gristle, which Teo sailed round on the first tide. (Ch7's state: the
Gristle is moored at the Gate mouth or at Brindle; either works, the line says
"Teo brought her round".)

**2.9 Time.** Ch8 is one night. The party goes through the Gate at dusk; the
Warden falls at midnight; Mira is the light until dawn. Inside the Clock there
is no daylight, so nothing contradicts this. The epilogue is "the first spring
tide", a fortnight later, except the Brindle morning.

## 3. Levels, length and words

- Arrive at L41 (Ch7 leaves at 41, ch7-build: enemies L38-40). Leave at ~45.
  Enemies L41-44, the Regulator L43, the Warden L45 (PLAN 2's band "the Warden
  at 44-46"). The placeholder Ch8 enemies in enemies.py are L34-40; re-level
  them (section 6).
- Main path 1:10 (PLAN 1): escapement 6 min, gears 12, pendulum 8 + Regulator 5,
  Hall of Keepers 10 (reading), wells 12, crown 4, the Warden 10, ending and
  epilogue 15-18. Optional 0:30: archive 8, undercroft 15, plinth revisit 2,
  Hall side statues 5.
- Words: PLAN 3.5 budgets 8,000 for Ch8 and the ending. The drafts come to
  about 9,900 words (`wc -w` over text and ask lines; section 15).

## 4. Maps, beat by beat

Tileset `clock` (gears, brass, glowing conduits) with three palettes that dim
as you go down: **brass** (escapement, gears), **conduit** (pendulum, Hall,
wells: blue-green light in glass pipes), **ember** (crown, heart: low gold).
Sizes in 16 px cells. Every room has a reason to exist and something to say.

| Map | Size | Palette | Music | Purpose |
|---|---|---|---|---|
| `clock_escapement` | 40x32 | brass | `clock` | Entry from the Gate stair. A lamp kept burning at the stair foot (shrine: Orla keeps it for the next keeper; she has kept it 103 years). The Clock is almost stopped: one tick, a long way apart. **Winder puzzle** teaches the tick (5.1). |
| `clock_gears` | 48x40 | brass | `clock` | Three great gears lie flat across a pit; their spokes are bridges. **Gear bridges** (5.2). First Hollow Keeper (scripted fight, 6.2). The Clockwright inscription WOUND BY LIGHT, KEPT BY A KEEPER. Door to `clock_archive` (opt.) on gear C's north island. |
| `clock_pendulum` | 28x48 | conduit | `clock` | A shaft straight down; ledges zigzag; the pendulum bob (a 32x32 sprite group on a patrol actor) sweeps three ledges. Touch = Pendulum fight (5.3). Shrine on the middle ledge. **The Regulator** at the bottom (7.1). Door to `clock_undercroft` (opt.) behind the Regulator, opened by its defeat. |
| `clock_keepers` | 40x32 | conduit | `keeper` (music box arrangement, quiet) | **Hall of Keepers.** No fights (`ENC_NONE`). Two rows of statues on plinths, each with a small flame. Four memories in order, then the empty plinth (4.1). The far door opens when all five are seen (flag `K8_PLINTH`). Six optional side statues with plaques. |
| `clock_wells` | 36x36 | conduit | `clock` | Four light wells at the quarters round a central dial. The party splits; each member goes down their own well (5.4). All four counterweights down: the lift to the crown rises. |
| `clock_crown` | 32x28 | ember | `camp` (or `keeper` music box) | Last shrine and save. The lift back up to the Gate mouth (for side content; PLAN open question 4). The last party talk before the heart (four lines). |
| `clock_heart` | 32x32 | ember | `warden` | The clock face, the keeper's chair at its centre, four lamp stands at XII, III, VI and IX (art r8: drawn just inside the numerals so the camera sees them). The Warden (7.2). The ending begins here (8). |
| `clock_archive` (opt.) | 28x24 | brass | `archive` | The Clockwrights' records. Documents allowed (optional lore): the rite as they wrote it, Orla's own request in her hand, and the Sixth Lantern's location (opens PLAN 8.3). One Lamp Table page (PLAN 8.1 lists "gate reliquary" for Ch7; this is a second hiding place if the builder wants one in Ch8). |
| `clock_undercroft` (opt.) | 32x32 | conduit | `tower_boss` | Echoes of the five tower bosses (Cinder Matron, Tempest Roc, Mire Mother, the Prime Lens, the Hoarfrost) re-levelled to L44, one fight each on five plinths, any order. All five: the **Clockwright Lens** charm. |

Epilogue maps reuse existing ones with a `sea` state (section 9): brindle,
lighthouse_top (lamp room), gallow, hask, abbey_court, the pilgrim road (`road`
or the world map), veil, fort_signal_top. No new maps.

### 4.1 The Hall of Keepers, in order

The statues are lit by small flames. Talking to one plays its memory: the
screen takes a warm sepia tint (12.3), the statue's figure becomes an actor,
and the keeper speaks. The memories are short (5-12 pages). After each, one or
two party lines in the present.

1. **Orla** (the first statue, at the door, larger than the rest, its plinth
   uncarved but for "THE FIRST"). Orla, young, proud, in a keeper's coat of an
   old cut, with three Clockwrights (robed, hooded, no faces). She asks to be
   set in the Clock. They tell her one keeper can't keep a light forever, and
   about the rite: someone must come down each long winter and give her a night.
   "I won't need a night. I'll keep it. You'll never need another keeper."
2. **Tobiah Wake** (103 years ago). An old Rime keeper in the keeper's chair at
   the heart, waking, grey. Orla, as a woman of light, at his shoulder. He tells
   her the Admiralty means to seal the Gate behind him: no more keepers in the
   drowning hole. "I don't know who'll come next winter, Orla." She: "Then I'll
   keep it alone. I always said I would." Pell works out the date; Tamsin
   recognises the seal (the fouled anchor, the Lamp Act).
3. **Liss Tolle.** The Rime lamp room, the last night (the log's night). Liss in
   the chair beside the lamp, the cold blue thing in the lens. She sings verse 4
   to it and gives it light, all night. The memory ends at dawn: the lamp
   burning white, the chair empty, the red mitten on the stair. Then (present)
   Mira, quietly: "Lost on the ice." Tamsin: "That's what the spring report
   said. I've read it. In somebody's careful hand." She doesn't say whose.
4. **Hob Tolle.** Brindle's lamp room, dawn, Hob at twenty-odd, a baby in a fish
   basket on the floor. He trims the wick and sings verse 1 to the lamp. Mira
   learns verse 1. Osk: "He sounds younger." Mira: "He sounds happy."
5. **The empty plinth.** At the end of the row, a new plinth, the stone still
   white with dust. MIRA TOLLE, freshly cut, no dates. No statue. A voice from
   everywhere and nowhere (Orla, first heard): "I keep all of them. I'll keep
   you too, keeper. I'll keep you safe." The far door opens.

Side statues (optional, one plaque line each; Mira or a companion reacts):
**Edda Tolle** (Hob's mother: "lit the Skerry in the great storm"; Osk: the
Varrin still tell it), **the Gale Rock keepers** (a row of Admiralty keepers,
Tamsin reads two names), **Ilse** is *not* here (she was an abbess, not a
keeper: Mira looks for her and says so), **the Mire Light's last keeper**
(Sallow's mother: "kept the Mire Light thirty years and fed nothing to the
bog"), **a Varrin keeper of the Skerry** (Osk reads the Varrin name aloud),
**the Veil Lantern's keepers** (all scholars; Pell: "they kept it with
footnotes").

### 4.2 The wells: one line from each arc

Each well ends one companion's arc in a single choice, solo:
- **Osk's well is flooded.** Only a Varrin can hold their breath long enough to
  reach the counterweight. He says what he'd never have said in Ch2: "Not my sea.
  ...It is, though. It always was." Then dives.
- **Pell's well is locked by a Clockwright dial.** Twelve rings; the sum would take
  a week. He turns it on the half he's sure of and trusts the rest. "I didn't
  finish the working. I don't need to. I know what it's for."
- **Tamsin's well has a grate sealed with the Admiralty's fouled anchor**, the
  103-year seal. She breaks it, and then, for the first time, does not write it
  down. "I'll fill in the paperwork never."
- **Mira's well is dark.** No conduit light at all; the counterweight is a cradle
  shaped for a lamp. She has to leave her lantern in it to lower it (it comes
  back to her at the crown). The first time in the game she lets go of her light
  on purpose. "It's all right. It's only lent."

## 5. Puzzles

All four are state puzzles built from `tw_<room>_<alt>` tile swaps (tools/maps
room_map alternates, the Ch6/Ch7 pattern) and flags, so they need no timer or
moving-floor engine. The Clock is stopped; the party moves it by hand. That is
both the fiction and the reason no real-time ticking is needed.

### 5.1 Winder (clock_escapement)
- One flag, `CL_TOCK`. Two door sets: *tick* doors (open when `CL_TOCK` clear)
  and *tock* doors (open when set). Three winders (brass cranks); each one
  toggles `CL_TOCK`, plays `sfx tick`, shakes 4, and re-applies the doors
  (`tw_clock_escapement_tick` / `_tock`). The map init re-applies them.
- Layout west to east: stair foot (winder W1) | tick door T1 | chamber 1 (winder
  W2) | tock door K1 | chamber 2 (winder W3) | tick door T2 | the gear-room door.
  A side alcove off chamber 1 behind tock door K2 has a chest (Starwater).
- Solution: start tick (T1, T2 open; K1, K2 shut). Walk through T1 into chamber
  1. Wind W2: tock (T1 and T2 shut, K1 and K2 open; take the alcove chest). Walk
  through K1 into chamber 2. Wind W3: tick (K1 shut, T2 open). Out through T2.
  Three minutes; it teaches "winding moves every door at once".
- Hint: the first winder has a plate: TICK TOCK. EACH TURN MOVES THEM ALL.

### 5.2 Gear bridges (clock_gears)
- Three gears A, B, C in a row west to east, each a round platform in a pit
  with one spoke bridge through its hub. A gear's state 0-3 is its spoke's
  angle (0 N-S, 1 E-W, 2 N-S reversed, 3 E-W reversed). Odd = the spoke joins
  its west and east islands. Islands: entrance (W), AB, BC, exit (E); plus north
  islands on A (chest) and C (the archive door) reached when that gear is even.
- Winding turns every unlocked gear one step: A and C +1, B -1 (B meshes with
  both, so it turns the other way). Pawls lock a gear: pawl A stands on island
  AB, pawl B on island BC. (No pawl for C: it must be wound into place last.)
- Winders: one on the entrance, one on AB, one on BC. A reset lever on the
  entrance puts A=0, B=1, C=0 and frees both pawls.
- Flags: `GR_A0`/`GR_A1` (two bits per gear, or a byte if the builder prefers),
  `GR_PA`, `GR_PB`. Alternates: 4 per gear = 12 `tw_` scripts plus pawl
  sprites.
- **Worked solution** from A=0, B=1, C=0:
  1. Wind at the entrance: A=1, B=0, C=1. A's spoke is E-W: cross to AB.
  2. Throw pawl A (A locked at 1). Wind at AB: B=3, C=2. B is E-W: cross to BC.
  3. Throw pawl B (B locked at 3). Wind at BC: C=3. C is E-W: cross to the exit.
- Optional: from AB before throwing pawl A, wind once more (A=2, B=2... no:
  B=3 then A=2 even) to swing A's spoke N-S and reach A's north island chest
  (Clockwright Gear, a weapon for Osk, or a Tide Draught cache), then reset.
  C even (state 2) after step 2 reaches C's north island: the archive door.
- Hint: Pell reads the gear plate; the Clockwrights carved arrows showing B
  turning backwards.

### 5.3 The pendulum shaft (clock_pendulum)
- Three ledges, each crossed by the pendulum's swing. The bob is an actor on a
  fixed left-right loop (the Ch5 guard-rota code: `fort` marines walk fixed
  loops; touch = fight). On touch: `battle clock3` (Pendulum x2), then the bob
  restarts its swing from the far end. Never a fall, never a game over.
- Alcoves in the shaft wall are safe; the player waits in one, then crosses.
  The bob's speed rises one step per ledge (the three Argus sweeps, 5b).
- Shrine on the middle ledge. Regulator at the bottom.

### 5.4 The light wells (clock_wells)
- At the central dial, a choice: which well? Choosing sets the leader with
  `setleader`, hides the other three party members with `leave` (they stay on
  the dial as spawned actors), and warps the leader to that well's quadrant.
  Each quadrant is a short walled path (10-14 cells) with one solo fight
  (`clock_solo`), the member's obstacle scene, and the counterweight lever.
  Pulling it sets `WL_OSK` / `WL_PELL` / `WL_TAM` / `WL_MIRA` and warps back to
  the dial, where `join` restores the party. All four: the lift rises (`CL_LIFT`,
  `sfx rumble`, a tile swap).
- Order is free. Mira's well takes her lantern: from then until the crown the
  light radius (the lantern light) is small and dim (map flag swap or the
  `light` radius variable set low), and her Arts cost double LP. The crown gives
  it back.
- Solo fights must be safe at L41 alone: one enemy, from `clock_solo`.

## 6. Encounters

### 6.1 Groups
Re-level the placeholder Ch8 enemies (enemies.py) to the band and add one
formation. Gold 1.0, `xp` 0.55 (PLAN 2).

| Enemy | Lv (was) | Notes |
|---|---|---|
| Gear Sentinel | 41 (34) | |
| Clock Wisp | 41 (34) | Tick (speeds an ally of its own) |
| Pendulum | 42 (35) | |
| Hollow Keeper | 43 (36) | undead (heals burn it, the Hoarfrost lesson); farewell lines (6.2) |
| Light Eater | 44 (37) | Starve Light drains LP; weak light |

| Group | Formations | Where |
|---|---|---|
| `clock` | clock1-5 (exist) + **clock6** Hollow Keeper x2 + Clock Wisp | escapement, gears, pendulum, wells hub |
| `clock_solo` | Gear Sentinel; Clock Wisp x2; Hollow Keeper | wells quadrants |
| `clock_quiet` | - | keepers, crown, heart |
| `echoes` | 5 boss formations re-levelled | undercroft |

### 6.2 The Hollow Keepers thank you
They are kept lights. When one falls it says one line in the battle message
box (engine need 12.5: an optional `farewell` line per enemy, picked at random
from three):
- "...Is it morning? Tell her it's morning."
- "Thank you. It's so cold where she keeps us."
- "I had a lamp once. On the Gale. Tell them I kept it."

The first one is a scripted fight on the gears (so the line plays at least once
even if the engine need slips): it walks out of the dark wearing a keeper's coat
with no face, and after the fight its coat falls empty with a small light rising
out of it.

## 7. Bosses

### 7.1 The Regulator (L43, new, mid-boss)
The Clock's governor: a brass spindle with two flyball arms (sprite groups) that
fly out when it spins up. It keeps the Clock from running fast, and it has kept
everything out for a century.
- Stances alternate every two turns: **Spin** (acts twice a turn, defence down)
  and **Settle** (acts once, defence up, casts Rewind on itself: heals the last
  turn's damage). Storm damage in Spin "fouls the governor": it skips its next
  turn (the Gale Rock lesson). Light damage in Settle is halved.
- Formation `regulator`, backdrop `clock`, song `tower_boss` (or `boss`).
- Drops: Mainspring (charm: +speed), Tide Draught x2. Defeat opens the Hall door
  and the undercroft door.
- New enemy art: `governor:brass` (a tall spindle, two arms, a balance wheel).

### 7.2 The Warden (L45; showcase #9 and #10)
PLAN 7's three phases, with these changes: levels re-banded; phase 3 sings the
four verses in song order; the Warden speaks between phases as Orla.

**Lead-in (clock_heart, scripted).** The keeper's chair in the middle of the
face. In it, a woman made of light and brass, very still, with her hands on the
arms, and four arms of the Clock folded behind her like a beetle's legs. Mira's
plinth line from the Hall again. Orla speaks first, kindly: she has been waiting
for a keeper for a hundred years. She wants to *keep* Mira: safe, here, forever,
like the others. Mira refuses. The arms unfold.

**Phase 1, the arms (body a BG picture, four arms as sprite groups).** Each arm
guards against one member's best damage type (arm of brass vs Osk's physical,
arm of frost vs Pell's elements, arm of iron vs Tamsin's shot, arm of glass vs
Mira's light: hits on the guarded type do 1/4). Break any two arms to reach the
body; the broken arms hang limp. 4 enemy slots: body (untargetable until two
arms break) + 4 arms is 5 slots; if the battle engine caps at 4, the body is
the BG and becomes targetable in phase 2.

**Between 1 and 2.** Orla: "I kept it. I kept all of it. Why is it never
enough?" (PLAN's line, kept.)

**Phase 2, the face (Mode 7).** The floor becomes the clock face; it turns as
the hands move and the camera pulls back. Hour hand: telegraphed by its
position (the glint at the numeral it will sweep), hits the whole party. Minute
hand: one member. **Rewind** undoes the party's last turn of damage unless
Dawnward or Equinox is up. **Starve Light** drains every LP bar a little each
turn (Light Eaters taught it). At 25% HP the fight stops (scripted end of the
phase, not a kill).

**Between 2 and 3.** Orla, faltering: the kept lights in her flicker. She
reaches for Mira's lantern pin.

**Phase 3, the song.** One command for Mira: **Sing** (the others' turns are
**Hold**: they defend and say a line). Four presses, one verse each, in song
order (2.6), text and music: the `keeper` final arrangement adds a layer per
verse (celesta, then strings, then the choir pad, then the whole band). Each
verse weakens the Warden's next attack by a quarter and one kept light leaves
her (a small sprite rises off the top of the screen). On the fourth verse
Mira's sprite lights, the face goes from dark to gold, and the Clock turns.
Not a branch and not a fail state: if the party is somehow KO'd during phase 3,
the Warden's attacks there deal 0 (she isn't fighting any more; her lines say
so). The fight ends on the fourth press.

Songs: `warden` (phases 1-2), `keeper` final arrangement (phase 3).

## 8. The ending

Scripted in `ending.evt`. About 8 minutes before the epilogue.

1. **The heart, after the song** (`e8_after`). Orla in the chair, small now, the
   light thin in her. "I didn't know how to stop." Mira tells her she doesn't
   have to keep it any more; someone will come every winter, the way they were
   meant to; tonight it's Mira. The party argues (each in character): Osk ("No.
   Not alone. You said that at the Rime and I've had ice in my boot since"),
   Pell (the arithmetic of it: one night is a guess), Tamsin (silent, then: "Tell
   us what to hold."). Mira's answer is the lesson: she isn't going alone. They
   hold the lamps. Three of them take the lamp stands at III, VI and IX. The
   fourth, at XII: Orla stands up out of the chair and takes it, a keeper again,
   holding a lamp instead of keeping a light.
2. **Mira in the chair** (`e8_chair`). She sits. She sings the whole song once,
   start to finish (all four verses in one box sequence, music `keeper`). The
   face turns gold; the Clock is wound (Mode 7 face turning, then the camera
   pulls straight up out of the chamber).
3. **The night** (`e8_night`, black screen with text, the light motif). What
   Mira sees as the light: every lamp on the sea, the five towers, Brindle's
   little lamp, Hask's stilts; the kept lights going up past her out of the Hall,
   hundreds, and one of them warm and smelling of woodsmoke and lamp oil, which
   goes past her very close and doesn't stop. "So everybody gets a turn."
4. **The flood** (showcase #8b; `ending` op starts the world-flood mode). The
   Mode 7 world map at night: the water rising from the Gate outward across the
   Lantern Sea, palette-animated, the five towers burning, the stars coming back
   one by one in the sky band, the horizon brightening to dawn. Text over it,
   two boxes only.
5. **Brindle, morning** (`e8_morning`, map `lighthouse_top`, `lamp` lit). Mira
   wakes on the lamp-room floor by the lit lamp. Hob in the chair, asleep, his
   stick on the floor. She gets up, trims the wick, and sings verse 1 to the lamp,
   the first morning she has ever done it. Hob wakes on the second line and sings
   the last line with her. "It's yours. The lamp. It was always going to be." The
   others' voices on the stair (they came up on the tide; Teo brought the Gristle
   round). The harbour below is full of sea.

## 9. The epilogue

"The first spring tide", a fortnight later. One short scene per place, each a
fade-in on an existing map with the sea back (12.4), 3-8 pages each, about 6
minutes in all. Side content changes some scenes (flag in brackets; each has a
default that needs no side content).

| # | Place (map) | Scene | Variants |
|---|---|---|---|
| 1 | Port Gallow (`gallow`) | Ships afloat. Durrow selling his tonics again "at a fair price, for once". Teo with a crutch and a new leg-brace showing off to the dock children; Bessa mending her net with the sea under it. Bessa: "Don't know. Don't like not knowing." Osk's line, now hers, about what the tide will do next. | Kestrel crew in harbour if `IB_TALKED` |
| 2 | Hask (`hask`) | The stilt-town floats on water again. Osk fishing off the elders' platform with Maro and Senn, badly; Teo's spare stick as a rod rest. The elders have hung a lamp on the tallest stilt: Hask's own light. Osk will keep it. "Somebody's got to go down, some winter. Varrin can hold their breath." | Abyss Trident on the wall if the trials are done |
| 3 | The abbey (`abbey_court`) | Sallow ringing the bells, badly, joyfully. Wren and Ama walking the sisters down to the boats with the baskets, full of fish for the children (Sallow's last line in the Mire Light). | Wren's own line if Wren's doubt quest done |
| 4 | The pilgrim road (`road`, flooded) | The Old Pilgrim sailing over the road he walked, in a borrowed dinghy, eating the biscuit. "The old songs were right. It was dry once. I'm glad I saw it. I'm gladder it's wet." | none |
| 5 | Veil (`veil`) | Pell teaching first-years in the Lantern Square, losing his place in his notes, being rescued by a student. Solenne at the back. Fenwick and the other filed Proctors, who asked to be filed again "under HELPED". Ambry repairing roofs. | Starglass if the Unfiled is done |
| 6 | The fort (`fort_signal_top`) | Tamsin in command, lighting the Argus as a lighthouse for the Shoals. Then Gallow, the Admiralty House roof at night: Tamsin gives Imogen Corvane the letter. They count the Net together. Seven. The seventh is faint. "It was always there. It was only faint." | Wick and the Tern's crew salute if `IB_TALKED` |
| 7 | Brindle (`brindle`, `tolle_house`) | Rhee's soup, finally eaten by everyone at one table (Rhee: "Hob, you're on the bench."). Old Ennis's rod in the harbour. The memorial stone: Hob has cut a line under Liss's name: KEEPER OF THE RIME LIGHT. SHE KEPT THE SONG. Mira hangs the red mitten on the hook by the lamp-room door. Played, the epilogue's one walk (`ep_brindle` then `ep_hook`, signs and trigger added by ch8_end.py `EXTRA`): out of the house to the stone (sign 37,7, Hob's lines, flag `EP_STONE`), then the lighthouse door (trigger 41,7; turned back until the stone is seen), then the hook (a peg post left of the lamp room's stair head, NPC `coathook` at 6,9; talking to it swaps in `coathook_m`, the post with the mitten on it). play_ch8 `epilogue_walk` drives it. | none |
| 8 | Brindle lamp room, dusk | Mira alone at the lamp, the beam going round. Hob on the stair: "Why does the light go round, keeper?" Mira: "So everybody gets a turn." Fade to credits. | none |

## 10. Credits

Data in `assets/scripts/drafts/credits.txt` (format in that file's header).
Shown by a new `credits` mode (12.2) after the epilogue: white text on the night
sea, the lighthouse beam sweeping across the screen (showcase #5, the wedge),
song `credits`. Hard rules (DESIGN.md 6b and memory quality-bar): say plainly the
game is AI-made; Claude (Anthropic) is credited first and for every made role;
the CC0 instrument recordings are credited with their source; **no human is named
anywhere**. Cast names are characters.

Order: title card / the AI line / Claude for each role / the CC0 recordings
credit with the URL / the cast / the places / the Clockwrights' line / "Thank you
for playing." / "The End" over the lit lighthouse.

## 11. The clear save

After "The End", a prompt: "Save your cleared journey?" (any slot). It sets
`GAME_CLEAR` and saves with the party at Brindle (`tolle_2f`), story flags as they
were at `clock_crown` (before the Warden), so the Gate is open, the sea is dry
and all optional content (superbosses, the Sixth Lantern, the undercroft) can be
finished. The file screen shows a star on a `GAME_CLEAR` file. With `GAME_CLEAR`:
- the empty plinth in the Hall has a small lamp on it and a new line (2 pages,
  `k8_plinth_clear`): a carving of a girl with a lantern, and under her name, "SHE
  GAVE IT BACK";
- Hob at Brindle has one new line;
- beating the Warden again replays the ending from step 1 (no new scenes).

## 12. Engine needs (for the builder)

12.1 **Sing (battle).** A formation flag `song` that, from a scripted trigger
(the Warden at 25% HP in phase 2), swaps phase 3 in: Mira's command list becomes
[Sing], the others' becomes [Hold]. Sing prints the next verse (four strings,
from the script data or a battle text table), bumps `song_verse`, plays the next
`keeper` layer (song section jump or four songs), and spawns a rising light
sprite. After verse 4: battle won, no XP screen (`xp=0`), return to the script.
Fallback if the battle hook slips: end the fight at 25% and play phase 3 as a
field cutscene on the Mode 7 face with `ask` prompts ("Sing the next verse?"),
same text.

12.2 **Credits mode.** `EndingSequence` (game/stubs.asm) is a stub. New mode:
loads a night-sea BG, scrolls credit lines up on BG3 from a table built from
`credits.txt` by scriptc or a small tool (centred, VWF, a blank line = 16 px
gap, a `#` line = a section heading in gold), runs the beam wedge HDMA (the Ch5
searchlight table code), plays `credits`, ends on "The End" held until a button,
then the clear-save prompt.

12.3 **Memory tint.** Built as `tint sepia|off` (field/stage.asm, the cutscene thread), which sets
colour math to add a warm fixed colour (sepia-ish: R+6, G+3) over BG1/BG2/OBJ and
drops saturation by blending palette 0-7 towards grey in CGRAM (once, not per
frame). Used by the five Hall memories.

12.4 **The sea is back (epilogue states).** Each epilogue map needs a "sea"
alternate: water tiles where mud was (Brindle harbour, Gallow quay, Hask stilts,
the abbey rock, the pilgrim road, Veil canal). If time is short, show the
epilogue as stills: a fade-in on the map's existing art with a water strip along
the bottom rows via the Ch6 `flood` op, plus the text. Flag `SEA_HOME`.

12.5 **Enemy farewell lines.** Optional field in enemies.py `farewell=[...]`;
on dissolve the battle message box shows one at random. Hollow Keeper only.

12.6 **The world flood.** The Mode 7 world map's flood (PLAN 5.1, 10 #8b):
palette-animated water spreading from the Gate (HDMA ch 7), the sky band's star
count rising, then forced dawn. Entered by an `ending` variant or a new
`worldflood` op; returns to the script.

12.7 **Lantern taken (wells).** While `WL_MIRA` is set and `CL_CROWN` is not:
lantern light radius small, Mira's Arts cost x2. Cleared at the crown.

12.8 **Orla holds the fourth lamp.** An actor `orla` (a keeper's coat, glowing
palette) for the heart and the Hall's first memory. Clockwrights: `robed` actor
recoloured. Young Hob, Tobiah: recolours of `hob` / `elder`. Baby in basket: a
16x16 prop.

## 13. Songs, art and showcase effects

- **Songs** (CONTENT.md song table gets these): `clock` (slow ticking organ piece:
  pizzicato and a woodblock tick on every second beat; the Warden's motif hidden in
  the bass), `warden` (phases 1-2: the `clock` ostinato at double speed under the
  Keeper's Song melody inverted), `keeper` final arrangement (four layers), `ending`
  (the Keeper's Song major, full; used for the flood and Brindle morning), `credits`
  (a medley: title, yacht, varrin, tower themes, the Keeper's Song last). `regulator`
  can reuse `tower_boss`.
- **Tileset** `clock` + 3 palettes; props: winders, pawls, gear spokes (4 angles),
  the pendulum bob (sprite), statues on plinths (8 variants), wells, the lift, the
  keeper's chair, lamp stands.
- **Backdrops**: `clock` (brass gears behind, conduit glow), `heart` (the face).
- **Enemies**: Regulator (new); the Warden body + 4 arms + face (Mode 7); re-skins
  of the five Ch8 placeholders if still placeholder.
- **Showcase**: #9 (Mode 7 clock face, phase 2 and the ending's turn), #10 (the
  Warden's arms), #8b (the flood), #5 (the beam over the credits). HDMA budget as in
  PLAN 10.

## 14. Flags

`C8_ARRIVED`, `CL_TOCK`, `CL_ESC_DONE`, `GR_A0`, `GR_A1`, `GR_B0`, `GR_B1`,
`GR_C0`, `GR_C1`, `GR_PA`, `GR_PB`, `GR_HOLLOW` (the scripted first Hollow
Keeper), `PD_LEDGE1`, `REGULATOR_BEATEN`, `K8_ORLA`, `K8_TOBIAH`, `K8_LISS`,
`K8_HOB`, `K8_PLINTH`, `VERSE1` (Mira knows verse 1), `WL_OSK`, `WL_PELL`,
`WL_TAM`, `WL_MIRA`, `CL_LIFT`, `CL_CROWN`, `ARCHIVE8_READ`, `SIXTH_KNOWN`,
`ECHO_1`..`ECHO_5`, `WARDEN_BEATEN`, `SEA_HOME`, `GAME_CLEAR`. Assumed from Ch7:
`C7_END` (Ch7 complete; the build thread was asked to confirm the name). From
earlier: `IB_TALKED`, `KESTREL_LOG`, `VEIL_LIT` etc.

## 15. Dialogue space budget

Measured on dev `b81da70` (full `tools/build.py`, then scriptc's own `string()`
pagination and `compress()` over the real string set with and without the
drafts; the Re-Pair rules are shared, so the true cost is the difference):

| | Raw text | Compressed |
|---|---|---|
| Ch1-6 as built (2,074 strings) | 198.5 KB | 110.9 KB |
| + Ch8 and ending drafts (548 strings, ~9,900 words) | +49.7 KB | **+27.8 KB** |

Scripts and strings fill `$BC-$BF`, then spill to `$89`, `$FF`, `$FE`
(`SPILL_BANKS` in scriptc). On `b81da70` `$FF` is used to `$FFB1DC` and `$FE`
is empty: about **52 KB free** for all remaining scripts and text. Ch8 needs
~31 KB (27.8 KB text + ~3 KB bytecode). Ch7 (5,000 words planned) needs about
16 KB. Together ~47 KB: it fits, with ~5 KB left. **The side content (PLAN 3.5:
12,000 more words, ~35 KB) does not fit**: add a fourth spill bank before S3/S4
(the tileset packer reports 289 KB free elsewhere in the 4 MB ROM). No draft
string leaves a stranded fragment (scriptc `ORPHANS` empty).

## 16. Open questions for the builder

1. Battle slot cap: can the Warden phase 1 hold body + 4 arms (5 targets)? If not,
   the body is the BG (untargetable) in phase 1 and the arms are 4 slots.
2. Ch7's last flag and last map: this file assumes `C7_END` and `gate_mouth`.
3. Corvane's fate in Ch7: the epilogue assumes he stays with the Meridian and does
   not come home, and Tamsin carries his letter. If Ch7 lets him live, epilogue
   scene 6 changes to Corvane on the roof with Imogen and Tamsin, and the letter
   stays unsent (one variant script is noted in `ending.evt`).
4. The epilogue as walkable maps or stills (12.4)? Stills are a fine first pass.
5. Whether the Lamp Table page lives in Ch7's reliquary or Ch8's archive (PLAN 8.1).
