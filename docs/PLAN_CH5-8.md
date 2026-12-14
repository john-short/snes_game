# Lantern Sea: content plan for Chapters 5-8, side content and the hours budget

Status: **plan, not built.** This file is the design and production plan for
everything after Chapter 4, plus the depth that Chapters 1-4 still need to
reach the 8-15 hour target. CONTENT.md keeps the short per-chapter production
list; when a chapter here is built, move its "as built" facts into CONTENT.md
and STATUS.md and mark the section here **built**. If this file and the code
disagree, the code wins: fix this file.

Contents
1. The length problem and the hours budget
2. Level bands, XP and fight counts
3. Story spine: canon decisions, character arcs, Corvane on screen, the
   cost of relighting, who reveals what, the writing budget
4. Chapter 5: Fort Corvane
5. Chapter 6: the sand-yacht and the Five Towers
6. Chapter 7: the Seabed Gate
7. Chapter 8: the Deep Clock and the ending
8. Side content across the whole game
9. Depth additions for Chapters 1-4
10. Hardware showcase placement and HDMA budget
11. Production totals (maps, tilesets, songs, enemies, words, ROM)
12. Build order with review gates
13. Open questions

---

## 1. The length problem and the hours budget

### What we have now
The scripted runs of Ch1-4 take about 18-23 minutes of *field* time with all
text skipped. That number undercounts a human badly, because:
- play time does not tick during battles (STATUS "Known weaknesses"), and the
  bots fight 123 battles across Ch1-4 (28 + 26 + 40 + 29);
- the bots skip every text box (about 80 KB of event script, roughly 50 KB of
  readable dialogue) and never explore, read signs, backtrack or get lost.

A rough human model for the current build: field time x2 (exploring, wrong
turns) = ~40 min, reading 50 KB at ~15 chars/s with page pauses = ~55 min,
123 fights at ~45-55 s each with menu choices = ~100 min. That gives **about
3 hours for Ch1-4 today**, not 20 minutes. This is an estimate, not a
measurement; step 1 of the build order is to measure it properly.

### Measure before building (do first, small)
1. Make the play-time counter tick during battles and menus too (everything
   except the title, pause and game-over screens).
2. Add `tools/emu/hours.py`: reads the frame logs that play_ch*.py already
   produce and reports per chapter: field frames, battle frames, fight count,
   text characters shown (count the bytes the text VM prints), and an estimate
   `human = 2.0 x field + 1.3 x battle + chars / 15 s + 60 s per puzzle`.
   Commit its output as a table in STATUS.md after every chapter, so the
   budget below is checked against the build and not against hope.
3. One reviewer per chapter plays with text on, and reports wall-clock time.

### The budget
Target for a first playthrough: **about 10 hours on the main path, about
14 hours with most side content**. A fast player who skips side content and
reads quickly should still land near 8 hours.

| Chapter | Main path now (est.) | Main path target | Optional content target | Main levels |
|---|---|---|---|---|
| 1 Brindle Isle | 0:40 | 0:55 | +0:15 | 1-6 |
| 2 Dry Flats, Port Gallow | 0:45 | 1:00 | +0:20 | 6-10 |
| 3 Sunken Abbey | 0:50 | 1:00 | +0:15 | 10-15 |
| 4 Veil, Archive Tower | 0:45 | 1:00 | +0:20 | 15-20 |
| 5 Fort Corvane | - | 1:15 | +0:15 | 20-24 |
| 6 The Five Towers (incl. the yacht) | - | 3:00 | +1:45 | 24-34 |
| 7 The Seabed Gate | - | 0:55 | +0:10 | 34-37 |
| 8 The Deep Clock, ending | - | 1:10 | +0:30 (superbosses) | 37-42 |
| **Total** | ~3:00 | **~10:15** | **+~4:00 = ~14:15** | 42 (50 with everything) |

Chapter 6 carries the most time because it is the open middle of the game:
five dungeons, a new way to travel, and most side content unlocks there. The
side content is spread so a player meets some of it in every chapter, not as
a post-game list.

### Where the hours come from (rule of thumb for builders)
A main-path dungeon "room" (one map with a purpose) is worth 4-7 minutes to a
human: 2-3 fights, a chest or two, a line of story or a puzzle step. A
puzzle room is 6-10 minutes. A town visit with a new story beat is 8-15
minutes. A boss is 4-8 minutes including the lead-in. Use these to check a
chapter plan against its budget before building it.

---

## 2. Level bands, XP and fight counts

**Re-banded after the Ch5 review r1 (Dec 14).** The chained bots reach Ch5
at L24 (Mira/Osk) and L22-23 (Pell), not L20, and trimming Ch1-4 XP would mean
re-tuning four chapters. So L24 is the real arrival and every band from Ch5
on moves up by 4. Late joiners no longer use a fixed level: `PartyJoin` raises
anyone who joins below the party's average level to that average (level, XP,
stats and arts; `PartyCatchUp` in game/party.asm), so Tamsin's `JOIN_LEVEL`
20 is only a floor. Ch5's enemies stay at L20-24 with their `xp` multiplier
raised from 0.55 to 1.0 (the yard's random encounters are gone, so the main
path has ~20 fights, not 35, and still carries the party from 24 to ~28). The
Ch6+ placeholder enemies in enemies.py move up by the bands below.

| Stretch | Arrive | Leave | Main-path fights | Notes |
|---|---|---|---|---|
| Ch5 Fort Corvane | 24 | 28 | ~35 | split party early (solo fights are short) |
| Ch6 tier 1 (Skerry Light, Gale Rock Station, either order) | 28 | 32 | ~45 | |
| Ch6 tier 2 (Mire Light, Veil Lantern, either order) | 32 | 35 | ~40 | |
| Ch6 the Rime Light | 35 | 38 | ~25 | Mira solo for two floors: one-enemy fights |
| Ch7 Seabed Gate | 38 | 41 | ~25 | |
| Ch8 Deep Clock | 41 | 46 | ~35 | the Warden at 44-46 |
| Superbosses | 48-50 | | | optional |

With the current `curve()` and two to three enemies a fight, a level costs
about 4-5 fights in this range (sim: 20->24 needs 8,067 XP, ~412 XP a
fight). That is too fast for the fight counts above. Set the Ch5+ enemies'
`xp` multiplier to about **0.55** (so ~8 fights a level) and keep gold at
1.0 so shops stay affordable. Verify with the bots, not balance.py (which
reads easier than chained play).

Open tier order needs no level scaling: tier 1 towers are both built for
L24-28, tier 2 for L28-31. A player who does tier 1 in either order meets
the same difficulty.

New Arts for the top of the curve (the tables already run to L33; add these
so L34-42 still gives something): Mira **Dawnward** (L37, party regen),
Osk **Leviathan** (L38, big water hit that ignores half defence), Pell
**Equinox** (L37, all four elements, hits weakness), Tamsin **Signal Flare**
(L36, party haste). Each character's ultimate Art comes from a side quest
(section 8), not a level.

---

## 3. Story spine: canon decisions, arcs and the writing budget

This section answers the story review (`/mnt/project-files/reviews/story-r1/story-r1.md`,
round 1 on `1288ddc`). Chapters 5-8 below are written on top of these
decisions, so the Ch1-4 fixes in 3.1 come first in the build order
(milestone 0b).

### 3.1 Canon decisions (fix in Ch1-4 before Chapter 5 is written)
| Review | Decision | Where it lands |
|---|---|---|
| C1 timeline | **The sea drains over three nights**, not one. Day ledger: night 0 every lamp caps at once and the tide stops; day 1 the harbours are mud, the far flats still wet; night 1-2 the trenches drain; by day 3 the abbey's rock stands dry. Hob leaves Brindle on day 1, crosses by the Varrin stones night 1 (see C3), reaches the abbey day 2, leaves through the sea-gate before dawn day 3, reaches Veil the night of day 3 and is taken on the Academy steps that night. Mira: Gull Cave day 1, Gallow overnight at the Salt & Lantern (Osk: the hollow is still awash after dark), the Halvard day 2, the abbey day 3-4, Veil night of day 5. Teo went in "at first light, the hour the hollow came dry" (Osk says it that evening). Pell: "two nights ago". The Proctors were filed "the night the lamps died". Every "N days ago" in the scripts obeys this; add a `#` ledger comment to the top of ch2.evt and ch4.evt like ch3.evt's, and copy the ledger into CONTENT.md. Ch5 arrives night of day 6; Ch6 spans about three weeks of sailing (the ledger counts it in weeks from then on). | ch1-4.evt, CONTENT.md |
| C2 lighting rule | **The five great towers wind the Clock; every keeper's lamp is a link in the chain that carries their light down to it**, like a bell-chain carrying one note. One dark lamp weakens the chain; all of them dark at once cuts it. Solenne says it in one line in Ch4; the Codex carries the rule *and* the hunger (3.4). Ch6's purpose follows: relight the five towers, and the keepers' lamps come back with them. | ch1.evt:13, ch4.evt, DESIGN §1 |
| C3 the Mawline | Option (a): Hob crossed by the Varrin stones because he had a Varrin chart (the "old sea charts" in Mira's dresser, ch1.evt:50). Osk finds Hob's chalk lantern on the cairn and is furious that a keeper knew the Varrin way: it is the first crack in his trust in his own elders (who sold the chart). The Tidewives came by the pilgrim road from Veil, or the Varrin ferried them over for a coin each (Wren: "Your Osk's cousins, I'd wager"). Sallow's "as no one has in all of history" becomes "on your own feet, without a Varrin's hand". | ch2.evt, ch3.evt |
| C4 the daybook | Use the review's wording ("the night every lamp went dark at once", "the nave", "Lady forgive me", lead-sealed crates that stayed dry). Hob's letter loses "one by one". | ch3.evt, ch4.evt |
| C5 who capped the lamps | **Admiralty lamp inspectors** visited every keeper in the week of the blue flame and fitted "flame guards": Clockwright snuffers taken from the abbey's stores (the crates). The snuffers close by themselves when the chain goes slack. On night 0 Corvane's marines lifted the shards from the five great towers at the same hour (the fort's signal lamps timed it); the chain went slack and every snuffer on the sea snapped shut at once. That is why it was simultaneous and why the leftover "thousand" caps sit in the crypt. **Tamsin was the inspector who visited Brindle.** Hob's logbook (Ch1): "3rd night. An Admiralty inspector came to look at the flame. Young, polite, wouldn't meet my eye. Fitted a guard on the wick. Took notes." Ada's husband's "lights moving out there" were the inspectors' launches. Tamsin's guilt is her reason to defect. | ch1.evt (logbook, Ada), ch2.evt (Tamsin cameo), Ch5 |
| Tamsin seeding (M4) | Ch2: the lieutenant at the notice board (exists). Ch4: Pell describes the officer on the Academy steps, "a young officer who wouldn't look at him". Ch5: she opens Mira's cell and Mira knows her face from the logbook line before she says a word. | ch4.evt |
| Corvane seeding (M4) | Ch2: a new short scene at Port Gallow. Corvane's launch is dragged over the mud on runners, he inspects the confiscated lamps, and tells Durrow: "Count the stars tonight, Captain. Then count them again next month." Mira sees him; he sees her lantern pin and stops for half a second. (Seeds the starlight belief and that he knew her mother, 3.2.) **Built** in story revision 1 as a scene in Durrow's office (the launch is seen through the window); moving it to the quay needs a map change. | ch2.evt (depth pass, section 9.2) |
| Osk's elders (M5) | The Varrin elders took Admiralty coin to row the crates, sold Hob a Varrin chart, and were warned to pull their boats out two days before night 0 (Bessa's gossip, ch2.evt:152). Osk answers Bessa once in Ch2 ("Don't know. Don't like not knowing."); in Ch3 after the crypt: "My elders took that coin. I want to know what else they took." | ch2.evt, ch3.evt |
| Mira's mother | **Liss Tolle** kept the Rime Light, the northernmost great tower, and was lost on the ice the winter Mira was six. The memorial stone in Brindle (ch1.evt:87) is hers. The lantern pin is hers. Hob gave up the north and kept Brindle's small lamp so he would never leave Mira alone; that is why he keeps her out ("Don't follow"). Corvane served with Liss as a young officer when the Rime Light was an Admiralty-supplied station. | ch1.evt (stone, pin, one line from Rhee), Ch5-6 |
| The keeper's song | One tune with words, the **Keeper's Song**. Hob sang it to the lamp (ch1.evt:14), his mother before him; the Abbess died singing it to hold the ringers; Mira has never learned the words because Hob never taught her. She learns a verse at a time (3.2) and sings it at the end. Musically it is the title theme's melody; each time she learns a verse, the next arrangement of it is fuller. | music, ch1-8 |

Minor items from the review (m1-m14) and the docs fixes are for the Ch1-4
revision pass; this plan only notes the ones Ch5-8 need: Mira says
"Father" (m4); the Abbess's message to Hob is promised in Ch3 (m12) and
delivered in Ch5; the filed Proctors come out of a drawer in Ch4 (m6) and
one of them turns up again in Ch6 (Veil Lantern); a style sheet in
CONTENT.md fixes names (m5): "the pilgrim road", "the seabed", "the
abbey" (lower case unless a full name).

### 3.2 Character arcs, chapter by chapter
Every lead has one want, one flaw the plot tests, and a payoff. Each row is
a scene the plan schedules; none of them is delivered by a document.

**Mira Tolle.** *Want*: to be a keeper, the thing Hob keeps her out of.
*Flaw*: she thinks keeping a light means holding on: to Father, to the
job, to control. She does it alone and resents being told to stay back.
*Lesson*: a keeper's light is given, not held. *Payoff*: she gives her
own light to the Clock for a night, the exact opposite of the Warden, who
takes it.
| Ch | Seed or step | Scene |
|---|---|---|
| 1 | Hob's "Don't follow." She follows. The memorial stone and the pin; Rhee: "Your mother would have gone up those stairs too." | Ch1 depth pass |
| 2 | She tells Durrow she is "the keeper now" and Durrow laughs, kindly. She half-sings the Keeper's Song at the Halvard's lamp and stops: she doesn't know the words. | Ch2 depth pass |
| 3 | She decides to ring the bells despite "No one rings!" (the first time she acts as a keeper against an adult's word). The Abbess dies singing the second verse; Mira learns it from her. She promises to carry the Abbess's apology to Hob. | Ch3 revision |
| 4 | Solenne gives her Hob's letter by hand and tells her what she thinks of it ("He wrote 'Don't come.' He knew you'd read that as an invitation."). | Ch4 revision |
| 5 | The **real Hob scene**: father and daughter in the oubliette, the first time they speak in the game. She delivers the Abbess's message. He tells her about Liss for the first time. Then Hob is wounded shielding her, and *she* finishes his work: she is the one who shuts the Argus down. | Ch5 |
| 6 | She relights each tower with her own hand, and each relit tower costs something (3.3). Corvane at Gale Rock asks her whether she has counted the stars. At the Rime Light, her mother's tower, she goes up **alone** (the party is stopped by the ice) and keeps the light the way Liss did. She learns the last verse there, from Hob's voice in her memory and her mother's logbook in her own hand. | Ch6 |
| 7 | Corvane, beaten, gives his light; she watches what giving costs a man who was wrong. | Ch7 |
| 8 | The Hall of Keepers shows her the Warden was once a keeper who held on. She sings the whole song and gives her light for a night. | Ch8 |

**Osk Varr.** *Want*: get Teo out, then be left alone. *Flaw*: "not my
sea, not my problem"; he didn't ask, and that is not the same thing.
*Payoff*: he stands in front of his elders in Hask and says what they all
did, and the clan lights the Skerry Light with him.
| Ch | Scene |
|---|---|
| 2 | Answers Bessa ("Don't know. Don't like not knowing."). At the cairn, Hob's chalk on a Varrin stone: "Who sold a keeper our road?" |
| 3 | The crypt admission (exists), then "My elders took that coin. I want to know what else they took." |
| 5 | In the kennels among the Watch Hounds; Tamsin frees him and he says nothing to her for a whole floor, very loudly. Then he learns she was the inspector and that she is the one who freed him; he has to decide whether "didn't ask" covers her too. |
| 6 | **Hask**: the confrontation with the elders (main path, before the Skerry Light). The elders admit the coin, the chart, the warning. Osk does not forgive them; he asks them to come and relight the reef tower with him. |
| 8 | Epilogue: fishing with the elders, Teo on a stick. |

**Pell Quine.** *Want*: to be a real scholar. *Flaw*: "I didn't do
anything. I just watched." He hides in theory. *Payoff*: in Ch5 he acts
when it costs him, and in Ch6 he chooses the party over the Academy.
| Ch | Scene |
|---|---|
| 4 | The guilt line (exists); keep it unresolved. |
| 5 | Vash has him translating Clockwright script about the Gate. When the party comes, the guards tell him to finish the page or Mira dies. He burns the page in front of them (and then has to fight with burnt fingers: his Spark is weaker for that fight). His first act that costs him. |
| 6 | The **Veil Lantern**: Ambry offers him his place back at the Academy if he stays. He refuses, in his own words, to the man he watched take Hob. The filed Proctor he pulled from a drawer in Ch4 now helps him. |
| 8 | Epilogue: teaching a class and losing his place in his notes. |

**Tamsin Hale.** *Want*: to be the officer she thought the Admiralty made.
*Flaw*: she follows orders and fills in the paperwork after. *Payoff*: she
takes command of the *Kestrel* crew against Corvane's orders, and at the
end Corvane gives her his arms and his letter.
| Ch | Scene |
|---|---|
| 1 | The inspector line in Hob's logbook (unnamed). |
| 2 | The notice-board cameo (exists). |
| 4 | Pell's description: the officer on the Academy steps who wouldn't look at him. |
| 5 | Opens Mira's cell. "I put the guard on your father's wick. I'd like to take it off." Joins at the party's level. |
| 6 | Gale Rock was her first posting; the marines there know her. Interlude B: her old crew on the *Kestrel*. |
| 7 | Corvane gives her the Corvane Arms and his letter to his daughter. |

**Admiral Corvane.** He must be on screen and partly right before Ch7, or
the sacrifice won't land. Five appearances, each a scene with a person:
1. **Ch2** Port Gallow: the launch on runners, the confiscated lamps, "Count
   the stars", the half-second look at Mira's pin. (Depth pass.)
2. **Ch5** the fort: he is *there*. He interviews Hob in the keep with Mira
   in irons at the back of the room and explains himself to Hob's face:
   the stars over the outer reefs are going out, the Warden is drawing
   light faster every year, he capped the lamps knowing the sea would
   drain. "A dry sea can be crossed. A dark sky cannot be relit." He
   recognises Liss's pin and tells Mira he served with her mother. He
   leaves on the *Meridian* at dawn and orders Vash to hold them. (This
   replaces "the journal" from the first plan.)
3. **Ch6** Gale Rock: he arrives by launch as the party relights his
   Admiralty tower. He does not fight. At the station's telescope he shows
   Mira a star going out as the beam comes on (the cost, 3.3). He leaves
   her with the question: "How many stars is a tide worth, keeper?"
4. **Ch6** Interlude B: his letter to his daughter, found by Tamsin's crew
   on a captured dispatch boat, read *by Tamsin aloud* to the party (one
   document, delivered by a person who is hurt by it).
5. **Ch7** the duel, the understanding, the sacrifice.

### 3.3 What relighting costs
The review asks for a cost; the plan gives three, so the open middle of the
game is a dilemma and not a checklist.
- **The tide comes back fast.** Each relit tower floods its basin one tide
  state on the world map (4.1). Routes the party used close. People who
  moved onto the dry seabed (the Tidewife camp, Gallow's mud-salvagers, the
  Varrin on dry coral) have to be moved before the water arrives. Interlude
  A is a race against it.
- **The Warden feeds.** Corvane is not lying: a star goes out over the outer
  reefs each time a tower relights (seen at Gale Rock, and in the Veil
  observatory chart side quest, where restored constellations sit next to
  ones that went dark). The relit towers wind the Clock, and the unwound
  Warden takes its share first.
- **A keeper's light.** Each relit tower takes something from Mira: she
  is the keeper's hand that lights it, and after each one she is a little
  slower to wake (a camp scene each time; Hob notices in Interlude B). The
  game never makes this a stat; it is foreshadowing for the ending.

The ending answers all three: the Clock reset stops the Warden's hunger
(the stars come back in the epilogue sky), the tide settles, and Mira's
night as the light is the last price.

### 3.4 Who reveals what (no plot by document in Ch5-8)
The review counted 16 documents in Ch1-4. Rule for Ch5-8: **a plot reveal
comes from a person who wants something in the scene.** Documents are
allowed for optional lore and for the Archive's theme only.
| Reveal | Delivered by | Ch |
|---|---|---|
| Corvane's plan and belief | Corvane, to Hob's face, Mira listening | 5 |
| Who capped the lamps and how | Tamsin, in the cell, about her own part | 5 |
| Liss Tolle, the Rime Light | Hob, in the oubliette | 5 |
| The shards and the five towers' keeper rite | Hob, from his bed in Brindle (with Rhee correcting him) | 6 |
| The Varrin coin, chart and warning | Osk's elders, in Hask, under Osk's questioning | 6 |
| The stars go out | Corvane at Gale Rock's telescope | 6 |
| The Tidewives' choice | Sallow and Wren arguing, in front of the party | 6 |
| The Warden was a keeper | The Warden itself, in the Hall of Keepers memories (keepers speak in the memories) | 8 |
| The Sixth Lantern (optional) | The Clockwright archive (a document; optional lore is allowed) | 8 |

### 3.5 Party talk and the writing budget
Ch1-4 have about **10,700 words**. An 8-15 hour RPG needs far more, and
words are the cheapest content we have. Targets (count with a script over
the .evt text commands; add the count to `hours.py`):
| Part | Words now | Target |
|---|---|---|
| Ch1-4 (revision: NPC lines per story flag, party talk, the new scenes in 3.1-3.2) | 10,700 | 20,000 |
| Ch5 | - | 8,000 |
| Ch6 | - | 18,000 |
| Ch7 | - | 5,000 |
| Ch8 and the ending | - | 8,000 |
| Side content, camps, party talk in Ch5-8 | - | 12,000 |
| **Total** | 10,700 | **~71,000** |

Systems that carry the words:
- **Party talk** (new script command and a button: Select on the field):
  one line from each companion for the current area and story flag. Ch1
  has only Mira (her thoughts); from Ch2 every area gets lines from everyone
  present. About 25 areas x 3-4 companions x 2 flags, ~3,000 words over the
  game, much of it banter (Osk and Pell are a double act waiting to happen).
- **Camps** at Ch5+ save shrines (section 8.6): longer scenes, ~40 of them.
- **NPC lines per flag**: every named NPC gets a new line at each story flag
  in their town (Brindle and Gallow change at least five times over the game).
- **Interjections** on signs and plaques (Ch4 does this well already).

---

## 4. Chapter 5: Fort Corvane (L24-28 after the r1 re-band, main 1:15, optional 0:15)

> **Built (first pass, Dec 13):** see STATUS.md "Chapter 5" for what was built and what is left (guard sight
> cones, Hob follower, the Kestrel interior). Differences from this plan: the Argus has three shutters (four
> enemy slots: lens + 3), the Hob cutscene plays just before the fight, and the Shoals map is 60x46.

**Story.** Night of day 6. The party crosses the Shoals to the Admiralty
fortress on its rock. The fort's great lens, the Argus, sweeps the flats;
it catches them on the causeway (cutscene, no fight) and the marines take
them. Mira wakes alone in a cell. The lieutenant from the Gallow notice
board opens the door, and Mira knows her before she speaks: the inspector
from her father's logbook. **Tamsin** tells her what she did (the flame
guards, Brindle, the shards lifted at one hour) and that she will not
watch the sea starve. They free **Osk** from the kennels and **Pell** from
the chart room, where Pell burns the page Vash wanted. **Corvane is here.**
In the keep he interviews Hob, with Mira brought in to watch: he explains
himself, partly right, and recognises Liss's pin. At dawn he sails on the
*Meridian* for the Seabed Gate and leaves Vash to hold the prisoners. The
party crosses the yard under the Argus, beats **Commodore Vash** for the
Cell Key, and finds Hob in the oubliette: **the father-daughter scene**.
Escaping, the Argus turns on them (Mode 7 boss). Hob takes the beam meant
for Mira; Mira shuts the turret down herself, finishing his work. Durrow's
men, who came up the Shoals because Teo talked, carry Hob home to Brindle.

### Maps (14 main + 2 optional)
Tileset `fort` (WIP on branch `wip-ch5`: iron, brick, cannon, cells) plus
`seabed` for the Shoals. Sizes in 16 px cells.

| Map | Size | Purpose |
|---|---|---|
| `shoals` | 64x44 (WIP) | Dry sea from Veil to the fort; Admiralty marker road; branch to the abbey road. Night palette once the Argus is seen. Encounters `shoals`. |
| `shoals_cutter` (opt.) | 16x12 | The beached cutter *Kestrel*: her crew's names carved in a bunk (Tamsin's old ship; starts her side quest); chests. |
| `fort_gate` | 40x32 | Causeway, outer bastion, the gate. The Argus finds them: capture cutscene. **Vash's face** here: he takes Mira's lantern himself. |
| `fort_cells_1` | 48x24 | Upper cell block. Mira alone. Tamsin opens the door (scene, 3.4). Guard rotas: two marines walk fixed loops with short sight cones (touch = fight, never game over). |
| `fort_cells_2` | 32x28 | Lower block and the oubliette where Hob is kept (reached with the Cell Key). The Hob scene. |
| `fort_kennels` | 32x20 | Osk chained among the Watch Hounds. Mira+Tamsin fight hounds to reach him (two-member fights). |
| `fort_chartroom` | 28x20 | Pell under guard; he burns the page (scene); the fight that follows has Pell at reduced magic. |
| `fort_yard` | 56x40 | The parade yard under the Argus tower. **Searchlight crossing** (showcase #5): the beam is a visible wedge; in it = a marine fight and the sweep restarts. Crates and gun carriages cast safe shadow. Three sweeps, faster each time. Hub to the other doors. |
| `fort_barracks` | 36x24 | Sleeping marines (pass quietly or optional fights); the duty roster with today's signal code; marines' talk (who was ordered where on night 0). Tamsin's bunk: free bed and save. |
| `fort_armoury` | 24x18 | Tamsin's key. Naval Pistol, Officer Coat. Gun Drone guards. |
| `fort_signal_1` | 24x24 | Signal tower base: flag lockers, the signal lamps that timed night 0 (Tamsin explains them, briefly, standing at them). |
| `fort_signal_2` | 24x24 | **Signal flag puzzle.** |
| `fort_signal_top` | 20x20 | The Argus's lamp room; the turret engine (cannot be stopped yet); the *Meridian*'s wake in the dawn. |
| `fort_keep_1` | 40x28 | Keep hall, portraits of past admirals (Corvane young, beside a woman in a keeper's coat: Liss, unnamed until Hob says it). |
| `fort_keep_2` | 32x24 | Corvane's quarters. The interview scene happens here *before* the party is free (Mira brought up in irons); later, revisited, his star charts with dead stars crossed out and the unsent letter (optional reading; the letter's payoff is Tamsin in Ch6-7). Vash waits on the stair. |
| `fort_seagate` | 32x24 | Quay under the fort; Durrow's men; Hob carried off. Last room. |

### Puzzles
1. **Guard rotas** (cells_1, barracks): fixed loops, 3-cell sight cones,
   seen = fight and the marine leaves the loop. Short and readable.
2. **The Argus sweep** (yard): three sweeps, shadow cells are safe, the beam
   is drawn with the lantern-light HDMA window turned into a wedge.
3. **Signal flags** (signal_2): the roster gives today's three flags; the
   code book in the chart room maps flags to hoists; raise the right three
   to signal "gate open" and the portcullis lifts. A wrong hoist brings a
   patrol and the code changes, so the player reads instead of guessing.
4. **Cell Key** from Vash (key item exists) opens the oubliette.

### Encounter tables
| Group | Backdrop | Formations | Where |
|---|---|---|---|
| `shoals` | flats (night tint) | Mire Ray x2; Silt Louse + Reef Knight; Shoal Shark* ; Marine x2 (on the road only) | shoals |
| `fort_solo` | fort | Marine; Watch Hound x2 | cells and kennels while the party is one or two |
| `fort` | fort | Marine x2; Watch Hound x3; Gun Drone + Marine; Marine + Marine Captain + Marine; Watch Hound + Gun Drone + Watch Hound; Signal Bosun* + Marine | inside once whole |
| `fort_quiet` | fort | - | keep_2, signal_top, seagate |

\* new art. Marine, Watch Hound, Gun Drone and Marine Captain are already
in enemies.py (pictures to hand-compose); re-level them to L20-23.

### Bosses
| Boss | Lv | Fight |
|---|---|---|
| **Commodore Vash** | 23 | Tall officer, boarding axe and pistol, two marines he spends to heal himself ("Rally Cry" at the cost of a marine); reinforcements once from the stair. Weak storm. He has a voice by now: he took Mira's lantern at the gate and taunts her with it; she gets it back when he falls. |
| **The Argus** (showcase #7) | 24 | The great lens on its iron turret, on **Mode 7** (rotation and zoom), party on sprites. Its beam sweeps one member a turn, telegraphed by a glint; break four brass shutters (sprite targets) to stop the sweep, then the lens. Hob's wound is a cutscene *before* the last phase: from then on Mira fights it with Hob's lamp in her hand (her Arts cost no LP for that phase: she is keeping his light). When it falls the turret topples (Mode 7 scale + rotate). |

### Party and characters
- **Tamsin Hale joins at the party's average level** (`JOIN_LEVEL` 20 is the floor; `PartyCatchUp`). Flintlock + Officer Coat.
- **Split party**: Mira alone, Mira+Tamsin, +Osk, +Pell. Each reunion is a
  short scene (Osk's silence at Tamsin; Pell's burnt fingers). Engine:
  `party_set` script command (remove/restore members, keep their stats).
- **Hob** walks behind the party from the oubliette to the seagate: the
  first **follower** sprite (also starts fixing "the party walks as Mira
  alone").

### Songs and art
- Songs: `fort` (C minor march; quiet B section for the cells), `corvane`
  (the antagonist theme: a dignified, sad hymn in E minor, first heard at
  the interview), `tamsin` (fife over drum leitmotif), `argus` (boss,
  machine ostinato), `keeper` (the Keeper's Song, first full sung-line
  arrangement, for the Hob scene).
- Tileset `fort` (WIP) needs: cell doors open/closed, kennel straw, chart
  tables, signal halyards and flags (5 frames), the Argus turret, crates
  with real shadow, the admirals' portraits.

---

## 5. Chapter 6: the sand-yacht and the Five Towers (L24-34, main 3:00, optional 1:45)

**Story shape.** Hob, wounded, at home in Brindle, tells Mira (with Rhee
correcting him) the keepers' rite: each great tower's lamp holds a shard,
the marines lifted all five on night 0, and a keeper's hand must set each
shard back and light it. Teo and the Varrin shipwrights have fitted Osk's
boat, the *Gristle*, with runners and a sail: a **sand-yacht**. Each relit
tower brings tide back into its basin and costs something (3.3).

**The five towers belong to the peoples of this world** (review M7),
not to elements. Each has a person or a people at its heart, and the
elemental flavour (fire, storm, fog, glass, ice) is the dressing:
| Tower | People | Who carries the story | Basin and feel |
|---|---|---|---|
| **The Skerry Light** | the Varrin (outer reefs) | Osk and his elders | The Skerries (south-east): fire coral, steaming vents, black sand, Hask on its stilts |
| **Gale Rock Station** | the Admiralty | Tamsin (her first posting), Corvane (appears) | Squall Banks (north-east): wind-scoured ridges, wreck fields, signal masts |
| **Mire Light** | the Tidewives | Sallow and Wren | The Sump (south-west, below the abbey): bog, kelp-rot, fog banks |
| **The Veil Lantern** | the scholars | Pell, Solenne, Ambry | Veil Reach: the Academy's own dome; its light ran the Index Engine |
| **The Rime Light** | a dead keeper: Liss Tolle | Mira, alone | The Rime Shelf (far north): ice under the sand, polar dark |

Order: **tier 1** Skerry Light and Gale Rock (either order) -> **Interlude
A** -> **tier 2** Mire Light and the Veil Lantern (either order) ->
**Interlude B** -> **the Rime Light** last.

### 5.1 The sand-yacht world map (showcase #8)
**Engine.** A new game mode `world`: Mode 7 with a per-scanline matrix from
HDMA so the seabed recedes in perspective.
- Map: 128x128 Mode 7 tiles (1024x1024 px), 256 tiles at 8 bpp. Each basin
  has three tide states (sand -> wet sand -> shallow water), swapped by
  rewriting its tiles in place when its tower is relit.
- Perspective: HDMA channels 1, 2, 5, 6 write M7A-M7D per line from tables
  precomputed in ROM (32 headings x 160 lines, ~20 KB). Ch 3 splits the
  screen (BGMODE/TM) so the top 48 lines are a Mode 1 sky with clouds on
  BG2, ch 4 a COLDATA sky gradient. Ch 7 is free for the flood.
- The yacht: 32x32 sprite, 8 headings, a shadow. Landmarks (towers,
  islands, the Halvard, the whale ribs) are sprite billboards in 3
  pre-shrunk sizes by distance, so the towers stand up out of the plain.
- Controls: left/right turn, B sails (speed builds), Y brakes, A docks.
  Deep water and rock block; salt pans are fast; mud is slow.
- Encounters on sand about one a minute of sailing, from the basin's group;
  the Varrin shell-grit lanes are safe.
- Day and night follow play time (4 states); at night the relit towers'
  beams sweep the horizon (showcase #5).
- **The cost on the map**: each relight raises its basin's tide on screen
  (the tiles change while you watch), closing old sand routes. The upgrades
  below turn the returning water from a wall into a road.
- **Upgrades**:
  | Upgrade | From | Opens |
  |---|---|---|
  | Runners (start) | Teo, Port Gallow | sand, mud, salt pans |
  | Fire-coral keel | the Varrin, after the Skerry Light | the cooled lava fields between the Skerries and the Sump |
  | Storm sail | Gale Rock relit (Tamsin's marines rig it) | crossing the Squall Line at speed |
  | Float hull | the Tidewives' reed boats, after Mire Light | sailing on shallow water: the tide becomes roads |
  | Lantern mast | the Veil Lantern relit (Pell and Solenne grind the glass) | sailing in the polar dark of the Rime Shelf |
- **The ending flood** (Ch8): the same map, the water rising from the Deep
  Clock outward, palette-animated water creeping across, horizon brightening,
  the yacht floating up, the five towers burning.
- Fallback if Mode 7 slips: a Ch2 `flats` style 2D map with the same
  landmarks (safety net only).

**Docking points**: Brindle, Port Gallow, the abbey, Veil, Fort Corvane
(empty of marines after Ch5; its yard becomes the Pit, section 8.3), Hask,
the five towers, the Tidewife camp, plus the optional places in section 8.

### 5.2 Chapter 6 outline (main path)
1. **Brindle, Hob's bed** (scene, ~6 min). The rite and the shards; Hob
   gives Mira the **Tower Lens** (exists: points at the nearest unlit
   shard). Rhee and Hob argue about whether Mira should go; Mira settles it.
2. **Port Gallow: the *Gristle* refitted** (scene), then the yacht tutorial
   lap round the harbour basin (three buoys, first world-map fights).
3. **Hask** (new stilt town, 44x36, the Varrin): Osk's confrontation with
   the elders (main path; 3.2). They admit the coin, the chart, the
   warning. He asks them to come and light the reef tower with him; two of
   them do.
4. **Tier 1**: the Skerry Light and Gale Rock, either order. Corvane
   appears at Gale Rock (3.2).
5. **Interlude A: the tide comes back** (~15 min). With two basins
   refilling, the water reaches the Sump from both sides, and the Tidewife
   camp under the abbey is in its path. A race: sail to the camp before
   the tide (a world-map run with the water visibly closing behind you), then
   lead the Tidewives up the abbey rock through the flooding precinct (a
   timed field sequence: three short maps of the old Ch3 court and
   cloister with water rising per step, no fail state but chests lost if
   slow). Sallow and Wren argue in front of the party about whether the sea
   should come back at all; this sets up Mire Light.
6. **Tier 2**: Mire Light and the Veil Lantern, either order.
7. **Interlude B: the *Kestrel*** (~15 min). The cutter comes about on the
   Rime Shelf edge: Tamsin's old crew under a new captain. Talk (if the
   crew side quest is done) or fight (otherwise); both end with the crew
   stood down. They have captured a dispatch boat; Tamsin reads Corvane's
   letter to his daughter aloud (3.2 #4). They bring word that the
   *Meridian* lies across the Seabed Gate. Then a **camp at Brindle**: Hob,
   on his feet with a stick, notices Mira is slow to wake, and teaches her
   the third verse of the Keeper's Song.
8. **The Rime Light** (Mira alone at the top; 5.3).
9. **All five lit**: the beam sequence from the world map at night, the
   tide surging, the stars over the outer reefs flickering (still going
   out: the Warden still feeds), and under Brindle the Seabed Gate opens.
   Into Chapter 7.

### 5.3 The five towers
Every tower has: an approach (exterior, 1 map), 4-5 floors, a lantern
shrine at the door and before the boss, one signature puzzle that builds
over the floors, a boss in the lamp room, the shard, the people's scene and
the relighting. One `tower` structure kit (walls, stairs, the lamp room)
with **five distinct dressings and palettes**, each built from its
people's materials: Varrin coral and lashed timber; Admiralty iron, brass
and whitewash; Tidewife shell totems and reed; Academy marble, brass and
glass; and a keeper's plain stone under ice.

| Tower | Lv | Maps (size) | The people's story in the tower | Signature puzzle | Field effect | Boss |
|---|---|---|---|---|---|---|
| **The Skerry Light** | 24-27 | `skerry_isle` 40x32, `skerry_1` 32x32, `skerry_2` 32x32, `skerry_3` 28x28, `skerry_vents` 24x24 (opt.), `skerry_top` 20x20 | Two elders climb with the party (guests, not fighters); the Varrin carved the tower's lamp-room steps with the names of every diver lost; Osk finds his father's. The elders' last confession at the lamp. | **Vent valves.** Fire-coral vents and lava channels cross the floors; four valve wheels redirect them; a valve on floor 1 changes floor 2's channels too. Steam on a 3-beat cycle (palette-timed). | Heat shimmer over lava (per-line BG1 H-scroll, HDMA ch 1) | **Cinder Matron** (L27): the fire-coral queen that grew over the empty lamp when the shard was taken; spawns Salamanders; her shell cools (defence up) if frosted twice, so alternate elements. |
| **Gale Rock Station** | 24-27 | `gale_isle` 40x36, `gale_1` 32x28, `gale_2` 32x28, `gale_3` 28x28, `gale_gallery` 36x16, `gale_top` 20x20 | A skeleton crew of marines still holds the station on Corvane's last order; they knew Tamsin as a cadet. She talks them down floor by floor (choices; each one talked down is a fight skipped and a marine who rigs the storm sail later). Corvane arrives at the top after the boss (3.2 #3). | **Wind shutters.** The gale pushes the player along open halls (forced-move cells); shutter levers change which way it blows inside. Rain streaks on the gallery. | Rain on BG3 (diagonal scroll) + lightning flashes (fixed-colour add) | **Tempest Roc** (L27): a storm bird that nested on the dark lamp, built from BG + sprites (showcase #10): its wings beat as separate sprite groups; "Gale" pushes members to the back row. |
| **Mire Light** | 28-31 | `mire_isle` 44x36, `mire_1` 32x32, `mire_2` 36x28, `mire_3` 28x28, `mire_hollow` 24x24 (opt.), `mire_top` 20x20 | The Tidewives keep it as their shrine; they fed the thing in the bog to keep the sea "resting". Sallow climbs to stop the party; Wren climbs to help. At the lamp, Sallow chooses: she lights it herself, with Mira's hand on hers. | **Fog and the lamp path.** Fog hides the boardwalks; Mira's lantern shows a small circle; wisps lead astray; marker lamps the party lights stay lit and burn the fog back, so the player builds a path of light (the theme in one mechanic). | BG3 fog drifting with subtractive colour math + the lantern circle | **Mire Mother** (L31): the toad the Tidewives fed; swallows a member (they act from inside) until she is hit with fire. |
| **The Veil Lantern** | 28-31 | `veil_siege` (Veil, damaged, reuse `veil` + overlay) 48x46, `lantern_1` 32x32, `lantern_2` 32x32, `lantern_3` 32x28, `lantern_4` 28x28, `lantern_top` 20x20 | The *Meridian*'s escort frigate is shelling Veil to stop this relight. Solenne and Ambry (turned by the dispatch) hold the Academy; the filed Proctor from Ch4 guides Pell. Ambry offers Pell his place back if he stays; Pell refuses (3.2). The Index Engine's dead cables run up into the dome: the Engine was this lantern's catalogue mind, a small Warden (review M7); keep that parallel visible. | **Light beams.** From the dome's brazier, mirrors (turn with A) and prisms (split a beam) route light to receivers; the top floor needs four beams at once. | Beams by window + additive colour math; prisms tint with fixed colour; glittering glass (palette cycle) | **The Prime Lens** (L31, was "The Faceted"): the Engine's master lens, still "keeping" the light; splits into reflections (sprite copies), only the real one casts a shadow; light arts heal it. After it: the **frigate captain and the bombard** in the Lantern Square (minor boss, L30). |
| **The Rime Light** | 31-34 | `rime_isle` 44x36, `rime_1` 32x32, `rime_2` 32x32, `rime_mirror` 28x24, `rime_3` 28x28, `rime_top` 20x20 | Liss Tolle's tower. The party climbs together to floor 3, where the stair is sealed by ice that only a keeper's lamp thaws; Mira goes on **alone** for two floors. Her mother's keeper's coat on a hook; her logbook (Mira reads one line aloud and stops). | **Ice and the mirror.** Sliding ice floors; braziers thaw pillars and change the slide routes. The mirror room: the frozen floor reflects the room as it was when Liss kept it (lit, warm), and the reflection shows the path. | Mirror floor: BG2 shows the past room flipped under a half-add layer; snow parallax on BG3 outside | **The Hoarfrost** (L34, solo Mira; replaces the Hoarfrost Colossus): a light-taker that has grown in the dark lamp, wearing the shape of a keeper. It *drains* light (LP) from Mira every turn; attacks barely scratch it; **Mend and Lighthouse cast on it** burn it out (it cannot hold light that is given). The fight is the ending's rehearsal: light taken versus light given. Tuned to be safe solo at L32+. Engine need: heal Arts may target an enemy (the battle target list gains enemies for `heal` when a formation flag allows it). |

Tower encounter groups use the placeholder formations (ember1-4 ->
`skerry`, gale1-4, mire1-4, glass1-4 -> `lantern`, frost1-4 -> `rime`)
re-skinned to their people's tower (e.g. Gale Rock adds Marine pairs; the
Veil Lantern adds Brass Owls and Inklings as callbacks) plus one new
formation each. The Rime Light's solo floors use small one-enemy
formations. World-map basin groups:
| World group | Formations (new enemy marked *) |
|---|---|
| `skerries` | Magma Crab x2; Cinder Gull* x3; Salamander + Magma Crab |
| `squall` | Storm Gull x3; Wreck Picker* x2; Gale Harpy + Storm Gull |
| `sump` | Bog Toad x2; Rot Heron* x2; Mire Leech x3 |
| `veilreach` | Prism Wisp x3; Glass Scorpion* x2; Glass Golem |
| `rime` | Rime Seal x2; Frost Hare* x3; Ice Wisp + Rime Seal |

Rename the key items to match (`Ember Shard`... -> `Skerry Shard`, `Gale
Shard`, `Mire Shard`, `Veil Shard`, `Rime Shard`) and the backdrops and
encounter groups; the enemies keep their names.

### 5.4 Relighting a tower (repeated set piece, under 40 s)
Mira sets the shard and lights it (the tower's people with her, except at
the Rime Light); the beam lights and sweeps (HDMA wedge, additive colour);
cut to the world map at night with the beam across it and the basin's tide
rising one state on screen; one line from the person whose tower it is;
then a camp beat where Mira is slower to wake (3.3).

### 5.5 Songs and art for Chapter 6
- Songs: `yacht` (world-map theme: wide, hopeful, rolling 6/8; the most
  important tune after the title), `varrin` (Hask: low reed, hand drums,
  drone pad), `tower` (shared melody, five arrangements: Skerry hand drums
  and brass; Gale fife and snare, the Admiralty march inverted; Mire
  lullaby from `camp` in a minor key; Veil Lantern the `archive` ostinato
  in glass bells; Rime the Keeper's Song on celesta, alone), `relit`
  (10-second fanfare), `tidal` (Interlude A race), `frigate` (minor boss),
  `tower_boss` (shared, distinct from `boss`). **Written** (Dec 14): the five
  arrangements are `tower_skerry`, `tower_gale`, `tower_mire`, `tower_lantern`,
  `tower_rime` (SONG_TOWER_SKERRY ...); `relit` plays once and stops (field slot),
  `frigate` and `tower_boss` are `#slot battle` (use `song='frigate'` /
  `song='tower_boss'` on the formations). Keys and leads: CONTENT.md song table.
- Tilesets: `tower` kit + 5 dressings, `hask` (stilts, nets, dry coral),
  `veil_siege` overlay.
- Backdrops: one per tower and one per basin, with HDMA sky gradients.

---

## 6. Chapter 7: the Seabed Gate (L34-37, main 0:55, optional 0:10)

**Story.** The Gate lies in the deep basin under Brindle, through the
bottom of Gull Cave (the first dungeon goes deeper than you knew). The
*Meridian* ran itself aground across the Gate's mouth so no one could
open it. Corvane waits on deck. He fights, and loses; then, in the Gate's
light, he sees the half he refused (the Codex's half): the Warden hungers
because it is unwound, and starving it only made it hungrier, and every
dead star was his doing as much as the Warden's. He turns the *Meridian*'s
great lamp, the last light he kept burning, into the Gate's lock to open the
way, and stays with his ship. He gives Tamsin his pistols (the **Corvane
Arms**, the existing price-0 weapon) and asks her to give his daughter the
letter herself. To Mira: "Your mother would have done it sooner." A light
given by a man who was wrong: the second rehearsal of the ending.

### Maps (7 main + 1 optional)
Tileset `cave` for the first floor, then new `gate` (Clockwright stone,
glass, held water).

| Map | Size | Purpose |
|---|---|---|
| `gull_4` | 36x32 | Gull Cave below the Depths, newly drained; the old tide marks far above. Shrine. |
| `gate_stair` | 28x40 | The Drowned Stair under a dome of held-back sea: caustic light ripples over the floor (HDMA H-scroll ripple on a BG2 light layer + additive colour math), fish shadows pass over. |
| `gate_causeway` | 48x32 | Clockwright causeway; the *Meridian*'s hull fills the east side (a 6x4-cell picture). Marines who stayed loyal, and Drowned Marines who drowned there. |
| `gate_sluice` | 36x36 | **Sluice halls.** Three sluice gates, two basins: route water so floating platforms rise to the doors you need; three steps; a lever resets. |
| `gate_meridian_1` | 32x20 | The *Meridian*'s gun deck, listing (the Halvard's slant with the `wreck` tileset in Admiralty paint). Marines talk about their admiral; some lay down arms when Tamsin speaks. |
| `gate_meridian_top` | 32x24 | The quarterdeck and the great lamp. Corvane. |
| `gate_mouth` | 24x32 | The open Gate; the descent. Last save before Ch8; a camp with the whole party (the longest camp scene in the game). |
| `gate_reliquary` (opt.) | 24x24 | Clockwright reliquary off the sluices: a Lamp Table page, a Tide Draught cache. |

### Encounters
`seabed` (placeholder gate1-4: Abyss Angler, Trench Crab, Drowned Marine,
Deep Eel) re-levelled to L34-36, a new **Caustic Ray** (translucent, colour
math on its palette like the Pilgrim Shades), and `meridian`: Marine Captain
x2 + Signal Bosun (loyal marines on deck, L35).

### Bosses
| Boss | Lv | Fight |
|---|---|---|
| **The *Meridian*'s guns** | 35 | Showcase #10: the ship's side as a BG picture, three gun ports as sprite targets that run out and recoil. Shorter if the *Kestrel* crew side quest is done (they man the fort's long guns from the causeway). |
| **Admiral Corvane** | 37 | Duel on the quarterdeck. He reads each member once (Tamsin's moves, Hob's blade style in Mira's hands). At half HP he lights the lamp's mirror: his attacks gain light damage and Radiance heals him (he is *taking* the lamp's light, like the Warden). Pell's frost on the oil reservoir (an Arts prompt) puts it out. Song: `corvane` battle arrangement. |

---

## 7. Chapter 8: the Deep Clock and the ending (L37-42, main 1:10, optional 0:30)

> **Detailed design and draft script:** [CH8_ENDING.md](CH8_ENDING.md) (levels re-banded to L41-45,
> the Warden is Orla the first keeper, the rite of the long night, the epilogue and credits). Where the two differ, CH8_ENDING.md wins.

**Story.** Below the Gate, the Clockwrights' machine: tide-wheels the size
of towns, the escapement that counts the seasons, and the halls of every
keeper who ever served. **The Warden is a keeper gone wrong** (review M7):
the first keeper, set in the Clock by the Clockwrights to keep its light.
When the light ran low, she held on, and holding on became hunger, the way
the Index Engine "filed people to keep them safe". She is what Mira could
become, and the Hall of Keepers shows it. Mira's ending (DESIGN.md): she
sings the Keeper's Song and gives her own light for one night so the Clock
can be wound and reset; the others hold the four lamps.

### Maps (7 main + 2 optional)
Tileset `clock` (gears, brass, glowing conduits), three palettes that dim
as you go deeper.

| Map | Size | Purpose / puzzle |
|---|---|---|
| `clock_escapement` | 40x32 | Entry. Doors open on the tick (every 2 s, sound + tile frame). Learn the rhythm. |
| `clock_gears` | 48x40 | **Gear bridges**: gear teeth are walkways that turn a quarter step each tick; levers reverse a gear. (Stretch, section 10: the central gear as a Mode 7 rotating floor.) |
| `clock_pendulum` | 28x48 | A tall climb down; the pendulum (big sprite group) sweeps the ledges on a beat. Hit = a Pendulum fight, not a fall. |
| `clock_keepers` | 40x32 | **Hall of Keepers.** Statues of every keeper; each plays a memory where the keeper speaks: the first keeper (the Warden as she was, young and proud), Hob's mother singing, Liss at the Rime Light, Hob young at Brindle, and an empty plinth with Mira's name. No fights. The emotional centre. |
| `clock_wells` | 36x36 | **Light wells**: four wells, four lanterns; the party splits (Select switches member) to lower all four counterweights (Ch5's split-party code). Each member's well has a short line of their arc's end. |
| `clock_crown` | 32x28 | The last shrine and save; a lift back to the Gate so the player can leave for side content. |
| `clock_heart` | 32x32 | The clock face. The Warden. |
| `clock_archive` (opt.) | 28x24 | The Clockwrights' records (optional lore, documents allowed): the Sixth Lantern's location (unlocks section 8.3). |
| `clock_undercroft` (opt.) | 32x32 | Echoes of the five tower bosses (L40) for the Clockwright Lens charm. |

### Encounters
`clock` (placeholder clock1-5: Gear Sentinel, Clock Wisp, Pendulum, Hollow
Keeper, Light Eater) re-levelled to L37-41. Light Eaters drain LP; Hollow
Keepers are the shades of keepers the Warden took, weak to light (they
thank you when they fall: a line each, three variants).

### The Warden (final boss, L42, showcase #9 and #10)
- **Phase 1, the arms**: the body a BG picture, four arms as big sprite
  groups that lunge. Each arm guards against one member's best damage type.
  Break two arms to reach the body.
- **Phase 2, the face**: the floor becomes the clock face on **Mode 7**; it
  turns as the hands move and the camera pulls back. The hour hand sweeps
  the party (telegraphed by its position), the minute hand hits one member.
  "Rewind" undoes the party's last turn of damage unless Equinox or
  Dawnward is active. "Starve Light" drains every LP bar a little each turn.
  She speaks between phases, in the first keeper's voice: "I kept it. I
  kept all of it. Why is it never enough?"
- **Phase 3, the song**: at low HP the fight stops. The battle menu has one
  command for Mira: **Sing**. Each press sings a verse (the verses she
  learned in Ch1-6, one per press, text and music), and the Warden's
  attacks weaken as she listens. On the last verse Mira's sprite lights,
  the face goes from dark to gold, and the Clock turns. Not a branch: it is
  the payoff in the player's hands, the way the Hoarfrost fight taught it.
- Songs: `clock` (slow ticking organ piece), `warden` (phases 1-2),
  `keeper` final arrangement for phase 3 (the full Keeper's Song).

### Ending and epilogue (~15 minutes)
1. The Clock winds. Cut to the world map: **the flood**, the tide returning
   across the Lantern Sea; the towers burning; the stars coming back one by
   one in the sky gradient (Corvane's cost answered).
2. Mira wakes in Brindle's lighthouse, morning, the lamp lit; Hob in the
   chair, asleep, his stick on the floor. She was the light for one night and
   is herself again; the Clock will call her, as it called Liss and Hob. She
   is a keeper now, and Hob says so.
3. Epilogue, one short scene per place with its returned sea, paying off the
   side cast (review M7): Brindle (Rhee's soup, finally eaten; Ennis;
   the memorial stone with Liss's name added by Hob), Port Gallow (ships
   afloat, Durrow's tonics, Teo's leg, Bessa's net), Hask (Osk fishing with
   the elders), the abbey (Wren and Ama walking with the Tidewives; Sallow
   ringing the bells), the pilgrim road (the old pilgrim sailing over it, his
   biscuit), Veil (Pell teaching; Solenne's "word" with Hob, at last, by
   letter; the filed Proctors, refiled by choice), the fort (Tamsin in
   command, handing Corvane's letter to his daughter). Side content changes
   some (the *Kestrel* crew present, Wren's choice, the Drowned Marines'
   memorial).
4. Credits (song `credits`), following DESIGN.md 6b exactly: "LANTERN SEA.
   An AI-generated game." / "Made by Claude (Anthropic)" with the
   roles (design, story, programming, toolchain, art, music and sound) /
   "Instrument recordings: VS Chamber Orchestra Community Edition (CC0)" /
   the cast list / "Thank you for playing". No other names. The lighthouse
   beam sweeps over the credits (showcase #5). Also add the AI-generated
   line to the title screen (review: DESIGN 6b covers "any title screen").
5. "The End" over the lit lighthouse; save a clear file (a star on the file
   screen); loading it returns to Brindle before the Gate with the
   superbosses still open.

---
## 8. Side content across the whole game (~4 hours)

Principles: every chapter gets some; rewards are things the player uses
(ultimate weapons, Arts, charms, better shops, epilogue changes); nothing
required for the ending; every quest has a hint in the world (an NPC or a
board), never only in a guide.

### 8.1 Long quests that span the game
| Quest | Starts | Steps | Reward | Time |
|---|---|---|---|---|
| **The Keepers' Lamp Tables** | Ch4 (the condemnation ledger in the Pulping Room lists them) | 8 pages hidden across the game (Brindle lighthouse, Halvard cabin, Abbey ossuary, Lost Works, fort keep, Hask, gate reliquary, Sixth Lantern road). Bring them to Hob. | Mira's ultimate Art **Lantern Sea** (party heal + light damage) and the Keeper Ring | 30 min |
| **Durrow's Marks** (bounty board) | Ch2, Port Gallow | 10 named rare monsters, unlocked in sets as chapters open (2 in Ch2, 2 in Ch3-4, 4 in Ch6, 2 in Ch7-8). Each is a single, harder enemy in a fixed place, shown on the board with a hint. | Gold, charms, and after all 10 the **Lucky Coin** upgrade and Durrow's spyglass (shows chests on the world map) | 45 min |
| **Shells for Rhee's niece** | Ch1, Brindle | 24 rare shells (sparkle spots in tide pools, on the world map, in caves). Trade at 6/12/18/24. | Charms (Clean Locket, Night Lamp, Gull Feather+, Coral Charm) | 20 min |
| **The *Kestrel* crew** (Tamsin) | Ch5 (cutter log, built: flag `KESTREL_LOG`, names in CONTENT.md Ch5) | Find 6 of her old crew scattered in Gallow, Veil, the abbey camp, Hask, Gale Rock and the Rime Shelf; Interlude B goes differently with all 6. | Tamsin's ultimate Art **Full Broadside**, the crew man the fort guns in Ch7 (the *Meridian* guns fight is shorter), and they are in the epilogue | 25 min |
| **The Varrin elders' trials** (Osk) | Ch6, Hask | Three trials: a breath-hold dive (timed swim in a flooded wreck, a short field minigame), a weather-reading (pick the safe day from clues), and retrieving the clan's sunk banner from the Leviathan's Ribs. | Osk's ultimate weapon **Abyss Trident** and Art **Deepcall** | 30 min |
| **The Unfiled** (Pell) | Ch6, after Interlude A | Solenne opens the archive's deep stacks: an optional dungeon (8.3). | Pell's ultimate weapon **Starglass** and Art **Codex** | 35 min |

### 8.2 Short quests (5-10 minutes each, ~1 hour total)
- Ch1: Bram's lost delivery (the crate washed into Gull Cave floor 1); the
  children's hide-and-seek in the village (find four kids); Old Ennis's
  fishing rod from the harbour mud.
- Ch2: Teo's tools (the Halvard's flooded deck, revisitable); the Gallow
  chandler's stolen stock (a rat nest in the warehouse, new 20x16 map);
  the whale fall (see 9.2).
- Ch3: Sister Wren's doubt (choose to show her the daybook; changes her
  epilogue and opens the Tidewife healer); the refectory novice's lost
  rosary in the ossuary.
- Ch4: Veil observatory (a night star chart: each relit tower in Ch6
  restores a constellation; finish the chart for a charm); Corran's
  recipe (ingredients from three places, makes the inn's stew a buff).
- Ch6: the Gallow yacht races (below); Hask's lost children on the Sump;
  the Rime Light's frozen marine (thaw with a brazier, he gives a code
  for an armoury chest at the fort); a Tidewife pilgrim to escort through
  the Sump.
- Ch7-8: the Drowned Marines' names (read their tags, tell the fort; an
  epilogue memorial); the empty plinth (come back to the Hall of Keepers
  after the ending flag is near: Hob's line).

### 8.3 Optional dungeons
| Dungeon | Opens | Maps | Feature | Boss / reward |
|---|---|---|---|---|
| **The Whale Fall** | Ch2 | 2 (the ribcage on the flats, the gut) | A small 10-minute cave inside the whale's ribs. | Ribcage Hermit (Mark #1); Gull Feather |
| **The Unfiled** | Ch6 | 5 floors, `unfiled_1..5`, 32x32 each | Archive basements where the Index Engine filed people and things: shelves that move when you read the catalogue (a sliding-block puzzle using the Ch4 catalogue chain idea), and a floor that only exists in the dark. | **The Last Index** (superboss tier 1, L44) - Starglass |
| **The Sunken Town** | Ch6, after Mire Light (its tide lifts the abbey's sea-gate) | 4 maps under the abbey rock: streets, the market, the old church, the town hall | The town that drowned 300 years ago, the one the abbey's "C section" sings of. Bells on the rooftops: ring them in the Tide Hymn order backwards. Lore about the first keepers. | **The Drowned Mayor** (L40) - **Tidewarden** (the price-0 armour) |
| **The Leviathan's Ribs** | Ch6, Squall Banks | 3 maps inside a giant skeleton half-buried on the world map | Ribs as a maze; the spine as a long bridge; currents of sand that carry you (forced move, like Gale Rock). | **Old Tidefather** (superboss tier 2, L46) - the Varrin banner, Leviathan Tine+ |
| **The Fort's Pit** | Ch6 (fort liberated) | the old yard, reused | Ranked arena: 8 fights in 3 ranks, no healing between rank fights. | Rank prizes: Rifled Pistol, Coral Mail, Storm Jars; final rank: **Vash, unbowed** (refight, L42) |
| **The Sixth Lantern** | after `clock_archive` (Ch8, before the Warden, or after the clear save) | `dark_reach` (world-map region, night only), `sixth_1..4`, `sixth_top` | The tower the Clockwrights put out on purpose: their first try at a Warden, a lamp built to keep itself with no keeper. It learned to hunger first. Darkness puzzles (the lantern circle shrinks unless lamps are fed oil from the party's LP). | **The Unlit** (superboss tier 3, L50): the keeperless lamp, a dark mirror of the Warden fight (it cannot be sung to; it has never heard the song) (Mode 7 face, reversed). Reward: **Dawnsteel** (Mira's ultimate) and a line in the epilogue. |

### 8.4 Superbosses
| Superboss | Lv | Where | Idea |
|---|---|---|---|
| **The Last Index** | 44 | The Unfiled | Files party members away (removes them for 3 turns); the catalogue cards it throws are readable hints to the next attack. |
| **Old Tidefather** | 46 | The Leviathan's Ribs | A living leviathan in a pool of the last deep water; tidal phases every 3 turns (water damage up, then down). |
| **Vash, unbowed** | 42 | The Pit (final rank) | Short, hard, fair: a duel with no marines. |
| **The Unlit** | 50 | The Sixth Lantern | The hardest fight; asks for every ultimate. |

### 8.5 The yacht races (Port Gallow, Ch6)
Reuse the world-map Mode 7 engine with a closed course on the harbour
basin and checkpoint buoys (sprites). Three courses, a ghost rival (Teo).
Prizes: Gull Feather, Storm sail tune-up (faster yacht), Varrin pennant
(cosmetic yacht sail colour). This is the best-value reuse of showcase #8.

### 8.6 Party camps and duet Arts
At every save shrine in Ch5+ the party can **camp**: a short scene of
banter that changes with the story so far (about 40 scenes total, 2-4
lines each). Six of them teach **duet Arts** (two members, one turn each):
Mira+Osk *Lighthouse Keel*, Mira+Pell *Prism*, Mira+Tamsin *Signal Light*,
Osk+Pell *Steam Burst*, Osk+Tamsin *Boarding Party*, Pell+Tamsin *Powder
Spark*. Battle engine need: an Art kind that spends both members' turns.

---

## 9. Depth additions for Chapters 1-4 (~+1:00 main, +1:10 optional)

These raise the first half from ~3 hours to ~4 main-path hours and put side
content in front of the player from the start. Each item lists its main-path
or optional minutes.

The story canon pass (3.1, milestone 0b) and the arc seeds in 3.2 come
first and are separate from the content below: they fix and seed, these add
play. Party talk (3.5) runs through all four chapters.

### 9.1 Chapter 1 (+0:15 main, +0:15 optional)
- **Main**: a second tutorial fight lesson in the harbour (Guard and
  elements, shown on a crab that resists the sword), and one more
  Gull Cave floor puzzle on floor 3 (two tide pools that drain into each
  other: pull one plug, the other fills; a three-step version of the sluice
  idea) (+10). Hob's lamp-room note gets a short memory scene of Mira and
  Hob at the lamp (+5).
- **Optional**: Bram's delivery, the children's hide-and-seek, Ennis's rod
  (8.2); the first shell spots and Rhee's niece; the first Lamp Table page
  behind the lighthouse storeroom's loose stone (+15).

### 9.2 Chapter 2 (+0:15 main, +0:20 optional)
- **Main**: Gallow's riot scene becomes a short event chain (the Varrin
  moorings under threat, Mira and Durrow calm it: one fight with dockhands,
  Brawler recolour) before Osk will talk (+10). The flats get two landmark
  stops with lore (the dead lantern buoy, its keeper's log; the fishing
  smack) (+5).
- **Main**: Corvane's scene at the quay (3.1, 3.2 #1): his launch on runners,
  the confiscated lamps, "Count the stars" (+3).
- **Optional**: the Whale Fall (+10), the chandler's rat nest (+5), Durrow's
  board with Marks #1-2 (+5).

### 9.3 Chapter 3 (+0:10 main, +0:15 optional)
- **Main**: the court gets the Tidewife evening: a scene at the camp fire
  with Sallow's sermon, which also fixes "the court is large for what's in
  it" (+5). The cloister garden becomes a small hedge-maze puzzle with the
  dead sea-grass (+5).
- **Optional**: Wren's doubt and the Tidewife healer; the novice's rosary;
  the sealed sea-gate to the Sunken Town shown (locked until Ch6) so the
  player has something to come back to (+15).

### 9.4 Chapter 4 (+0:15 main, +0:20 optional)
- **Main**: the Proctors patrol Veil after Pell joins; reaching Solenne's
  garden door is a short guard-route walk (the Ch5 stealth rules, gentler)
  (+10). The Index gets one more room before the Engine (the Card Room,
  where the catalogue cards rearrange; uses the gallery's idea) (+5).
- **Optional**: the observatory star chart (starts now, finishes in Ch6),
  Corran's recipe, the Unfiled's locked door shown, Marks #3-4 on the pilgrim
  road and in the archive (+20).

### 9.5 Systems that add depth everywhere
- **Party followers** on the field (up to 3 behind Mira). Fixes a listed
  weakness and makes the world feel populated; needed for Hob in Ch5 anyway.
- **Keeper's Log** in the field menu: bestiary (enemies seen and beaten,
  with a line each), quest log (open side quests with their hint), and
  Lamp Tables / shells counts. Quests are only fun to chase if the game
  remembers them.
- **Chest count per map** on the save screen location line (completionists).
- **Harder optional fights in every chapter** (Marks), so a player who
  explores is rewarded with risk, not just items.

---

## 10. Hardware showcase placement and HDMA budget

DESIGN.md 6c is the master list. This section places the Ch5-8 effects and
adds new ones the towers need.

| # | Effect | Where | Technique | HDMA channels |
|---|---|---|---|---|
| 5 | Searchlight wedge | Ch5 yard | WH0/WH1 per line computed from the beam angle (the lantern-light table code with a wedge instead of a circle) + additive colour math inside | 3 (light) |
| 7 | The Argus | Ch5 boss | Mode 7 rotate/scale on the turret; party on OBJ; M7 matrix written in NMI (no per-line table needed) | none (gradient on 4-7 stays) |
| 8 | Sand-yacht world map | Ch6-8 | Mode 7 perspective: per-line M7A-D | 1, 2, 5, 6 (matrix), 3 (BGMODE/TM split for the sky), 4 (sky COLDATA); 7 free (flood) |
| 8b | The flood | ending | palette-animated water tiles + rising horizon brightness | 7 |
| 11 | Heat shimmer | Skerry Light | per-line BG1 H-scroll in lava rows | 1 |
| 12 | Rain and lightning | Gale Rock Station | BG3 rain layer, fixed-colour flashes | none (scroll regs) |
| 13 | Mirror floor (the past room) | Rime Light | BG2 flipped copy + half-add colour math | none |
| 14 | Fog with the lantern | Mire Light | BG3 fog + subtract, ch3 light circle | 3 |
| 15 | Light beams | Veil Lantern | window 2 for the beam, additive colour; prisms by fixed colour | 1 (beam shape when diagonal) |
| 16 | Water above | Seabed Gate | per-line H-scroll ripple on a BG2 light layer, additive | 1, 2 |
| 10 | Multi-sprite bosses | Tempest Roc, the Prime Lens's reflections, *Meridian* guns, the Warden's arms | OAM priority rotation, separate target hit boxes | none |
| 9 | Clock face | the Warden | Mode 7 rotate + scale; HDMA horizon fade | 1 (fade) |
| 17 (stretch) | Rotating gear floor | Deep Clock gear room | Mode 7 field room: collision in rotated coordinates | 1 |

Rules from DESIGN.md 6c still hold: test in bsnes and snes9x, document
registers and RAM in ARCHITECTURE.md in the same commit, and each effect
has a fallback that still reads.

Mode 7 VRAM: the Mode 7 map and tiles use word addresses `$0000-$3FFF`
(low byte map, high byte tiles), which is where BG1/BG2 tiles live in the
field. So `world`, the Argus and the Warden are separate modes that reload
VRAM on entry and exit (OBJ tiles at `$6000` survive; BG3 text at
`$4000-$4FFF` survives for dialogue on the world map). Budget about 40
frames of forced blank for the swap, hidden by the battle-entry mosaic.

---

## 11. Production totals

| Thing | Ch5 | Ch6 | Ch7 | Ch8 | Side + Ch1-4 depth | Total new |
|---|---|---|---|---|---|---|
| Maps | 16 | ~44 (Hask 4, Veil siege 1, Interlude A flood 3, towers 30, yacht tutorial 1, misc 5) | 8 | 9 + 7 epilogue | ~30 (Unfiled 5, Sunken Town 4, Ribs 3, Sixth 6, Whale 2, small rooms 10) | **~112** (48 today) |
| Tilesets | fort (WIP) | tower kit + 5 dressings, hask | gate | clock (3 palettes) | unfiled, sunken town, ribs, sixth | ~12 |
| Songs | fort, corvane, tamsin, argus | yacht, varrin, tower x5 arr., relit, frigate, tower_boss | gate, meridian | clock, warden, warden_end, ending, credits | race, unfiled, sunken, superboss | ~25 (20 today) |
| Enemies (new art or real recolour) | 8 + 2 bosses | 30 + 6 bosses | 6 + 2 bosses | 6 + Warden (3 phases) | ~15 + 4 superbosses + 10 Marks | ~95 |
| Battle backdrops | 3 | 10 | 3 | 2 | 5 | ~23 |
| Words (3.5) | 8,000 | 18,000 | 5,000 | 8,000 | 12,000 + Ch1-4 to 20,000 | ~71,000 (10,700 today) |

**ROM**: go to **4 MB LoROM** at the start of Ch6 (DESIGN.md allows it).
Rough needs: Mode 7 world map + tiles + perspective tables ~80 KB, five
tower dressings ~150 KB, ~95 enemy pictures ~450 KB, ~25 songs + new
samples ~250 KB, ~71,000 words of text (~400 KB raw, ~240 KB dictionary-compressed),
~112 maps ~200 KB. That is roughly 1.4 MB on top of today's use, so 2 MB will
not hold it.

**SRAM**: the save block needs room for: quest flags (~256 more bits), shells,
Lamp Tables, Marks, bestiary seen/beaten bits (~200 bits), yacht position,
tide state per basin, camp scenes seen. ~120 bytes more per slot; the
8 KB SRAM has room for three slots (check FORMATS.md save block size).

---

## 12. Build order with review gates

John wants smaller batches with a review after every milestone, and many
threads in parallel. Each milestone below is sized for one builder pass and
one review round (play-through, art, music, story, balance as relevant).

| # | Milestone | Depends on | Review focus |
|---|---|---|---|
| 0 | Play-time counts in battle; `hours.py` (time + word count); measured Ch1-4 table in STATUS | - | numbers only |
| 0b | **Story canon pass on Ch1-4** (section 3.1: day ledger, lighting rule, Mawline, daybook, inspectors and Tamsin seeds, Liss and the Keeper's Song seeds, Osk's answers) + the Ch2 Corvane scene + style sheet in CONTENT.md; update DESIGN.md §3-4 with the arcs from 3.2 | - | story reviewer re-reads Ch1-4 |
| 0c | Party talk command and NPC-lines-per-flag convention (3.5) | - | words per chapter |
| 5a | Shoals, capture, split party (`party_set`), cells, kennels, chartroom; Tamsin joins | wip-ch5 merged | story, stealth readability |
| 5b | Yard searchlight (#5 wedge), barracks, armoury, signal tower and flag puzzle | 5a | puzzle clarity, effect in bsnes |
| 5c | Corvane's interview, Vash, the Hob scene, Hob follower, the Argus (Mode 7 #7), seagate, `play_ch5.py` | 5b | boss, Mode 7, chapter length |
| 6a | Mode 7 world-map engine (perspective, yacht, billboards, docking, encounters), 4 MB ROM | 5c (or in parallel on a branch) | effect, feel, frame time |
| 6b | Brindle/Hob scene, Gristle refit, Hask + Osk's elders scene, Skerry Light | 6a | dungeon, Osk arc |
| 6c | Gale Rock Station (Tamsin's marines, Corvane's scene) | 6a | Corvane on screen |
| 6d | Interlude A (the tide race, the Tidewife evacuation) | 6b, 6c | the cost lands |
| 6e | Veil Lantern (siege, Ambry, Pell's refusal, frigate) | 6a | Pell arc |
| 6f | Mire Light (Sallow and Wren's choice) | 6a, 6d | Tidewife arc |
| 6g | Interlude B (Kestrel, the letter, Hob's verse), the Rime Light (Mira solo, the Hoarfrost), five-lit sequence, `play_ch6.py` | 6d-6f | whole chapter pace, tier order both ways |
| 7 | Seabed Gate, the Meridian, Corvane, `play_ch7.py` | 6g | story climax |
| 8a | Deep Clock floors, Hall of Keepers, wells | 7 | the Warden twist reads |
| 8b | The Warden (#9, #10), ending, flood, epilogue, credits (6b rule) | 8a | full playthrough start to credits |
| S1 | Followers, Keeper's Log, camps + duet Arts | 5a (followers) | systems |
| S2 | Ch1-4 depth (section 9) | can run any time, in parallel | per chapter |
| S3 | Long quests: Lamp Tables, Marks, shells, Kestrel crew | maps exist | |
| S4 | Optional dungeons and superbosses | 6g | difficulty |

Independent work that can run in parallel threads with little conflict:
art (enemy pictures and tower dressings live in `tools/art/`), music
(`assets/audio/songs/`), and the Mode 7 world-map engine (new files under
`src/world/`). Map and script work for a chapter should stay in one thread
at a time, because `gamedata.py`, `enemies.py` and the event scripts are
shared files.

---

## 13. Open questions

These are design calls a builder can make; they are listed so the choice is
made once and written down.
1. **Tier order**: is two-tiers-of-two-then-the-Rime-Light the right amount of
   freedom, or should the four other towers be open at once with
   enemy levels scaled by towers lit? (Plan: tiers. Scaling adds balance
   risk for little gain.)
2. **The capture** in Ch5: a cutscene (plan) or an unwinnable fight?
   (Plan: cutscene. Unwinnable fights read as cheap.)
3. **Mira's ending cost**: she gives her light for one night and wakes as
   a keeper whom the Clock will call (plan), or something heavier? Keep the
   tone "warm, melancholy": the plan's version is bittersweet without a
   twist, and the cost has been rehearsed three times (the relights, the
   Hoarfrost, Corvane).
6. **Liss Tolle and Corvane**: the plan has them serve together, which is
   why he stops at Mira's pin. Keep it a respect, not a romance; it gives
   him a reason to spare Mira at the fort and a line at the end.
4. **Superbosses before the Warden**: the clock_crown lift lets the player
   leave Ch8 for side content (plan). The clear save also returns them to
   Brindle before the Gate.
5. **Encounter rate on the world map**: one fight a minute of sailing is a
   starting value; tune by the yacht's speed once it exists.
