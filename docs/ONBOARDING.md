# Onboarding: teaching the player through play

Read this before you change the opening, Chapters 1-2, field controls, battle feedback, or
anything a new player meets in their first two hours. It turns the research in
`/mnt/project-files/research/onboarding/report.md` into a plan for Lantern Sea. Part 2 of
that report covers Valve's commentary nodes and talks, cited by node. It was written
Dec 16, 2026 after the first outside human playtest (dev 4e025efb) and revised the same day
for the deeper early-game pass (dev ed145771).

**John's brief:** never spell out controls with tutorial text, and don't paper over problems
with examine text on everything. Set the player's expectations in the early game without
making the answer painfully obvious. The player should feel they figured things out on their
own, even though the designer planted every piece of the answer. All they did was absorb the
lesson, and they should feel good about it.

## 1. What went wrong in playtest r1

| Finding | What the game taught |
|---|---|
| Pressed A on props, got nothing, concluded only people respond | The first 2-3 experiments in `tolle_2f` were silent: no text, no sound, no motion. The rule "objects are scenery" formed in the first minute. Valve calls this misteaching (HL2 cn_117, cn_132). |
| Never read Hob's note; blocked later by Wynn | The thing to find (the note) and the thing that checks for it (Wynn) were two maps apart, and nothing in the room singled the note out. |
| Couldn't see the stairs | Wood on wood, in a corner, with no light or motion near them. |
| "Who she?" | The prologue introduces Hob, then a portrait labelled "Mira" appears with no setup. |
| Movement slippery, too sensitive | Walk takes 8 frames a tile, which is the reference grid RPG's *run* speed (it walks at 16). Every tap stepped. Walls made no sound. |

## 2. How players come to feel they figured it out

These are the methods this plan uses. Each is drawn from a published source, cited in the report.

1. **Show, confirm, twist.** A verb is first *shown* where nothing can go wrong, then
   *confirmed* in a low-stakes use, then used *in a new way* (Episode One "3stepapproach").
   The test comes last and feels earned.
2. **Prime, then let them own the insight.** Plant every piece of a solution earlier, in
   places that feel incidental: a sound, an object, a line of story. The final step is
   always the player's (Portal 2 "Bonk Heads"). The "aha" is the player assembling
   pieces they didn't know they were given.
3. **Never stop the game to teach** (HL2 cn_119, cn_124). Lessons are events in the world,
   not lectures.
4. **What characters react to teaches what the game accepts** (HL2 cn_141). NPCs notice the
   player, companions react to the world, enemies flinch from what hurts them.
5. **No narrated answers.** Characters may *react* (an emote, a gasp), *remember*
   (story), or *restate the goal* ("Father went to the lamp"). They never say the
   solution unprompted. Unsolicited hints are disliked; help *on request* is welcome
   (Episode One "alyxthekey", "alyxnag").
6. **Lead the eye with the world, not arrows**: motion, light, sound, contrast, framing
   (HL2 cn_134 birds to the Citadel; Portal warm light on the cube; Episode Two pinned
   zombie showing the sawblade).
7. **Signal that it's safe to try** (HL2 cn_096, cn_120). Early on, experiments must never
   punish.
8. **Make the critical things foolproof, the clever things optional** (Episode Two 219).
   Nobody gets stuck on the main path. Optional secrets reward the curious.
9. **Refresh before the test** (Portal chamber 12, Episode Two 202). A verb not used for a
   while gets a quick safe reuse before it matters.
10. **Every input answers** (Steam Dev Days 2016 "close the loop"). A step, a bump, a press
    of A, a hit in battle: each gets a perceivable response that tells the player something.

## 3. Audit: what currently gives the answer away

Everything below either narrates a solution, takes control away to perform it, or is planned to.
Replace each one before the next fresh-eyes test.

| Where | What it does now | Why it's hand-holding | Replace with |
|---|---|---|---|
| `h_stair_note` (ch1.evt, trigger at tolle_2f 12,5, PR 175) | Mira gasps, says "There's a paper on Father's desk", and auto-walks to the desk | Narrates the answer and plays the step for the player | **The world acts, the player does.** When Mira reaches the stair head without the note, the draught from the stairwell lifts the paper off the desk. It flutters across the floor (sprite, `sfx` paper rustle) and settles on the top step: an object (NPC sprite) that blocks the stair cell. No words. Walking into it gives the bump thud; pressing A reads it. The player "notices the note" themselves. |
| ONBOARDING r1 P1.3 "Mira turns to look at the note" | (planned, never built) | A gaze cue that points at the answer | **Drop it.** The note's light and flutter do the leading. |
| ONBOARDING r1 P2 "Rhee's tonics" nudge after low HP | (planned, never built) | Unsolicited hint | **Drop it.** If players don't heal, fix the fight (section 5, B1-B3). |
| `h_wake` line "Maybe he's still up at the lamp" | Restates a goal | OK: a goal, not a solution | Keep. |
| `l_lamp_scene` (lh_lamp): "There's a draught coming up the stairs. From underneath the tower? The storeroom! Under all those crates." | Tells the player exactly where to go and what to move | Narrated solution | Keep the thrum and the shake. Add `sfx` crash from below, then Mira only says "That came from below the tower." On `lh_base` after LAMP_SEEN, the crate heap is visibly toppled across the old spot, with draught specks (tile animation) and cold light around it. The player connects "crash below" + "toppled crates" + "draught" themselves. `l_crates` keeps its shove. |
| `g_exit` (Gull Cave mouth) before the journal: "I should search the den first" | Turns the player back and names where to go | Mild: a story gate | Soften to a reaction only: "Mira[sad]: Father came this way for a reason." plus `move player up`. The den's shell heap with broken lanterns already draws the eye. |
| `f_mawline` (flats): Osk counts the breaths and the stones simply appear | The puzzle is solved in a cutscene | Takes the solution away from the player | See C5: Osk *shows* the rhythm once; the player times the crossing. |
| `f_bank`: Osk says "Follow the bank to the stone cairn" | Restates a destination | OK: a companion pointing at a landmark | Keep, but make the cairn visible from the bank (a tall stacked silhouette breaking the trench edge). |
| `w_capstan` before the bar: "Every capstan bar has gone from its sockets" | Names the missing piece, not where it is | Good: a lock shown before its key | Keep. This is the model for every puzzle. |
| `go_durrow` sending Mira to Osk at the moorings | An NPC tells you who to find | Normal: people give directions | Keep. |

## 4. The interaction contract (whole game)

1. **Every input answers.** A step moves you, a bump thuds, a tap turns you, A on a person or
   a thing gets a reaction; a hit in battle tells you how well it worked.
2. **If you can walk up to it and it looks like a thing, it responds.** Things that are only
   scenery are drawn as scenery (in the wall band, out of reach, low contrast). If a prop
   can't earn a meaningful response, cut the prop.
3. **A response tells you something you wanted**: a clue, a feeling, an item, a change.
4. **The way forward is the most visible thing on screen**: contrast, light, motion, and it
   sits in the line of travel.
5. **Warm light means "something here".** The lantern theme does the signposting:
   shrines, the next door, the object that matters get the warm light.
6. **What you need to find sits beside the thing that checks for it** (same room or the next screen).
7. **Show, confirm, twist** for every verb.
8. **Hints are on request only, in character, and name goals, never buttons or solutions.**

## 5. The early-game lesson ladder (Chapters 1-2)

Each row is one thing the player must leave knowing. *Show* primes it where nothing can go
wrong. *Confirm* is the first real use, with low stakes. *Twist* uses it in a new way, often
combined with an earlier lesson. *Test* is where it matters. Map and script names are in
`tools/maps/ch1.py`, `tools/maps/ch2.py`, `assets/scripts/ch1.evt` and `ch2.evt`.

### A. Field

| Lesson | Show | Confirm | Twist | Test |
|---|---|---|---|---|
| **A1 Move, turn, bump** | `tolle_2f`: Mira wakes in a small, safe room | Lining up with the window or desk using tap-to-turn; walls thud | Village crowds (`brindle`: NPCs pace and wander) | Gull Cave's narrow ledges |
| **A2 Things respond to A** | Prologue (P1.1) shows Hob *handling* things: lifting the lantern, setting the paper down | The first press lands: Mira's spawn faces the window. "No waves" becomes the drained harbour seen from the window, the game's *why*, as the reward for the first press | `tolle_1f` hearth: the banked fire is a clue (Hob expects to be gone long) | `lh_stair` logbook, `lh_lamp` lens: clues that move the story |
| **A3 Find the note (the first "aha")** | Prologue: Hob sets something on his desk in passing, not in close-up | The note is the brightest object in the room, in the window's light pool, fluttering in the draught | If missed: the draught carries it to the stair head, so it blocks the way (section 3) | Wynn (`b_guard_path`) asks about it; the player already has it and feels clever |
| **A4 The way forward reads** | Prologue: Hob goes down the stairs with his lantern (the stairs are used before they're needed) | `tolle_2f` stairwell redrawn as an opening with rail and warm light from below; `tolle_1f` door in daylight | `brindle`: the lighthouse is framed at the end of the path, its door the warmest thing on the headland; Wynn stands in the gap | Gull Cave: draughts, light and water lead to exits |
| **A5 People talk, and talking opens things** | Old Ennis (14,8) is a few steps from the Tolle door (7,7), turned toward it | Rhee (`i_rhee`): talking gets a gift | Wynn: talking reveals a condition you already meet | Gallow: Durrow sends you to Osk; Osk ignores Mira until she has heard of him (`g_osk`, HEARD_OSK): talk to the right person first |
| **A6 Chests hold things worth having** | `brindle` chest at 44,8, beside the lighthouse door on the main path | `lh_stair` remedy (11,8) in plain view | Gull Cave side passages (gull_1 7,22 tonic; gull_2 38,4 smoke pot at a dead end): detours pay | `gristle` harpoon for Osk; `wreck_flood` cutlass and harpoon behind detours |
| **A7 Shrines heal and record** | `lh_base` shrine (9,9): the only lit thing in a dead tower (warm light) | First Gull Cave shrine (gull_2 18,9), in the hub | Shrine before the den (gull_3 22,27): "last light before" teaches that a shrine means a fight is coming | Halvard shrines; every later dungeon |
| **A8 Change the world by interacting** | `lh_lamp` thrum + crash below; `lh_base` toppled crates with draught (section 3) | Shove the crates: trapdoor | Gull Cave sluice (`g_sluice` 40,3): the chains run from the flooded cut "toward the east" (`g_cut`); the wheel is found by following them | Halvard capstan (`w_capstan`): lock seen first, key (`w_bar`) found in the cabin behind a fight |
| **A9 Some ways open later** | `b_deep_mud`: too soft on foot | `f_hollow`: "Not alone" | Mawline (`f_bank`): blocked until Osk | Wreck Hollow opens once Osk joins: the player returns on their own |
| **A10 Trails are safe** | Flats: the shell-grit Varrin trail has no encounters | Following it leads to Gallow | | Later Varrin trails (Ch3+) |

### B. Battle

The battle system teaches through feedback, so feedback comes first.

**B0 (engine, P1): every hit tells you how well it worked.** Today a weakness hit only shows a
bigger number (`BtElemScale` in `src/battle/bt_action.asm` doubles the damage with no other
signal). Add sensory feedback, with no words:
- *Weak*: a bright flash on the enemy, a sharp higher-pitched hit sound, a stagger (an extra
  shake frame), and a warm-coloured number.
- *Resisted*: a dull "tink" sound, a grey, smaller number, and no flinch.

This turns the element system into something the player discovers: "light *hurts* them".

| Lesson | Show | Confirm | Twist | Test |
|---|---|---|---|---|
| **B1 Fight basics** | First Gull Cave fight is fixed, not random: one Cave Bat at the foot of the trapdoor stairs in `gull_1`, alone, weak | Fight works; the bat dies in 2-3 hits | `gullcave1` mixed groups | Hermit King |
| **B2 Light hurts dark things (Arts + weakness)** | In `gull_1`, bats roosting near the first lamp-oil can (11,10) scatter from Mira's lantern light (a field event, no text): a nature-show moment | Glimmer on the first bat: weak-hit feedback (B0), one shot | `gull_2` is dark (`dark dim`): bat groups where Glimmer clears the screen; Lamp Oil restores LP, and the name tells you what it's for | Abbey (Ch3): Drowned Monks are weak to light too, so the player reaches for Glimmer unprompted |
| **B3 Heal before it's too late** | Rhee's 3 Tonics (`i_rhee`) | Gull Cave enemies chip HP; Tonic drops from crabs | Shrines refill; the player learns to spend Tonics between shrines | Hermit King's second phase (`ai2`, Rally Cry at half HP) hits harder: a Tonic at the right moment wins it |
| **B4 Bosses change** | | | Hermit King at half HP: visible change (B0-style flash + roar sfx) before Rally Cry | Bilge Queen |
| **B5 Fire for shells** | Hermit King is weak to fire but Mira has none: the player may notice Glimmer doing little | Halvard: Firecracker chest (`wreck_1` 3,13, x2) and Gallow's shop sells them; Ship Rats are weak to fire (B0 shows it) | Sea Louse: weak to fire, resists water | Bilge Queen: weak to fire, resists water. The player who brought Firecrackers "figured it out" |
| **B6 A partner's verb (Osk)** | Osk's join scene: he shoulders the boat hook | First Flats fights with Osk: Undertow costs 0 LP and hits hard; no flats enemy resists water | Halvard: Sea Lice and Barnacle Lurkers *resist* water; B0's dull "tink" shows Undertow is the wrong tool here | Bilge Queen resists water: Osk switches to Fight or Brace, Mira to Firecrackers |
| **B8 Healing burns the drowned (Mend on undead)** | Abbey (Ch3): Drowned Monks cast **Tend** (enemy Art, target `ally` = a living fellow enemy, maybe itself) on a brother, as they did in life: the same green Mend sparkle, then a damage number, and the monk flinches. On a Sexton Beetle or Abbey Jelly beside it, the same Tend heals: the contrast is the lesson | The player tries Mira's Mend on a monk (Left from the ally cursor jumps to the foes while an undead one is out): it burns | Pilgrim Shades and Drowned Marines (Ch6-7) are undead too | The Hoarfrost (Rime Light, Mira alone): Mira's in-character line ("The way I'd give it to a friend who was hurt") is the only hint |
| **B7 Guard and Run exist** | Smoke Pot in Gull Cave (gull_2 38,4) | | | Optional. These stay discoverable; nobody needs them on the main path |

**Playtest p02 changes (Dec 16).** The human tester spammed Fight, never cast Glimmer, never used a Tonic in
battle and died in fight 2 at level 1. Now: the fixed first fight is a **Roost Bat** (Fight does ~4, it hits for
~2, Glimmer kills it in one: spamming is safe but slow, so the other commands get tried); the second fight is
fixed too (`g_first_slime`, gull_1 x 15): a **Brine Slime** whose `ai2` starts with the enemy Art **Tonic**, and
a non-boss takes its ai2's first entry once, the moment it drops under half (BtEnemyChoose), so it always gulps a
Tonic and heals: the word the player has in their Items list, shown working. Floor 1's random groups are single
enemies or one pair. Every Gull Cave exit is a `hole` (down) or `ladder` (up), never a bare floor cell on the
map edge; floor 1's last roof light falls by the hole. Shrines `flash` and say the wounds are gone; the chapel
altar no longer heals (it read as *the* healer and he walked back to it).
p02b (Dec 16): the Roost Bat still fell to 8 Fights, so Fight now does 2 (about 15 hits) and two turns in three
it only **Flit**s (enemy Art, does nothing); the sluice takes a `checkpoint`; the Hermit King's rise is acted (the
`shell_heap` facings are rise stages: down asleep, up on its legs, left claws up); crushed lanterns, round stones
and spires in Gull Cave answer A (`prop_lines`); holes show a ladder top.
p03 (Dec 16, Flats to Gallow): no-answer spots fixed: the stranded lantern buoy (`f_buoy`), Gallow's shut doors
(each answers in the world: chained, sealed, a knock and a voice, a note; `g_shut_*`), the square's pump, the
Gristle's hull, the capsized smack, the brig and the launch's rope team (`g_launch`: why they stride and it barely
moves; its rope animation slowed to a heave). Solo L6 Mira lost too much HP on the Flats (29% after two
Mudskippers): Mudskipper ATK 0.8, Stranded Eel HP 1.15 / ATK 0.95. A door that looks like a door must open or say why not.
p04 (Dec 17, Osk to the Bilge Queen): the capstan was found by accident, so its cable now runs across the deck to the
gap (`cable` prop) and Osk sizes up the gap once (`w_gap`): the problem first, the tool in the eye line. The Queen
wakes at the mast stump or Teo (a trigger ring), not two steps off the ladder, and the hold has a chest for the one
who looks. Glimmer power 22 -> 30: at 22 it was Fight +10% for 3 LP, so Fight won 475 to 10. The harbour's way
out is a plank walk from the stair to the south edge; the Flats strip by the trench ends in a reef shelf, not an
invisible wall. Halvard cargo (`halvard_lines`), Flats boulders/coral/anchors/crates/posts, and harbour gear answer A.
Osk's lucky-lantern line plays once; Durrow knows Osk joined.
p04 (Dec 17, Gallow to the Bilge Queen): 475 Fights to 10 Arts in 63 fights; at the Queen "none of the arts made any
difference compared to just spamming fight", and two Firecrackers rode along unregistered as an attack ("my loss
aversion prevents me from using items like that for experimentation, and nothing suggested she was weak to fire").
Now: a Ship Rat under half HP gnaws a **Firecracker** (enemy Art, `self` target, its ai2's first entry: the Brine
Slime's Tonic pattern) and it goes off in its own face as a fire weak hit, so the item's name is seen as a bang;
the Queen and the Barnacle Lurker are weak to light too (Glimmer, now power 30, does ~2x Fight on them and shows
the weak flash), the Queen has ~55% more HP (Fight-and-Tonic is the slow way); Beacon/Brace cut magic hits on a
hero by 1/4 (defence buffs barely touched her Tidal Rush); her Tidal Rush has its own heavier FX (`tidal_e`).
Battle menus: each member's last command, Art/item and foe are remembered for the rest of the fight
(`BTM_*`), the target bar shows a foe's level and HP, and X/Y/Select on the target cursor is **Look**: one observed
line per enemy (`tools/data/enemy_look.py`, e.g. "Lamp oil drips from her plates. / She recoils from your light.")
that hints, never instructs, and costs no turn. The victory panel waits for a press.
p04 round 2 (John's notes, Dec 17: a Persona-like "brute force is a fool's errand", found weaknesses kept for you,
an easy-fight music cue, and an auto battle on L): while Look is open the bar reads "Weak: Light   Resists: ?":
every element (and plain Fight) that has hit a kind of foe is remembered (`KNOWN`, saved with the file outside
the checksum) and only what has been found is shown ("none" once all six elements were tried). Armoured foes
(resist `phys`: Barnacle Lurker, the barnacle/reef/coral knights, Magma/Trench Crab, Coral/Glass Golem, Gear
Sentinel) take half from plain Fight with the dull resisted tink; elemental physical Arts (Undertow) go through.
Holding **L** lets the party fight on its own (BtAutoCommand: heal Arts on an ally under 1/3, a Tonic under 1/4,
else the Art the party has *found* the foe weak to, else a free physical Art not known resisted, else Fight);
let go and the next menu is yours. A random fight the party outlevels by 6+ (average levels, not a story fight)
plays **Skirmish** (`skirmish.mml`), a light reed-and-pizzicato battle theme, in place of the battle theme.

### C. Specific redesigns

**C1 Prologue introduces Mira (P1).** After the lamp dies, cut to the Tolle house at night
(cold `glow`). Hob climbs with a lantern, sets a folded paper on his desk in passing, stops at
Mira's bed, one line at most ("Hob: Sleep, Mira."), and goes down the stairs. This names her,
primes the note, and shows the stairs in use, without telling the player anything.

**C2 The bedroom is the training room (P1).** Prune `tolle_2f` and `tolle_1f` to the props
that earn a response (PR 175 wrote a line for every prop; keep the ones that tell the player
something, cut the rest with their props). Mira's first scripted step ends facing a
responsive object (the window), not open floor.

**C3 The note and the stairs (P1).** Brightest object, light pool, flutter. The draught
fallback from section 3. Stairs as an opening in the floor with rail and warm light from
below, out of the corner if possible.

**C4 The lighthouse discovery (P1).** As in section 3: crash below, toppled crates with
draught on `lh_base`, and Mira only reacts. Check that the toppled heap's sprite and the
draught read in a screenshot without any text.

**C5 The Mawline crossing (P2).** Show, confirm, twist in one place. Osk crouches and
counts; the water visibly draws back and the stones break the surface for a few seconds, then
sink (show). Control returns; the stones rise on a steady rhythm with a sound cue on the
draw-back. The player steps on when they rise (confirm). Mistiming isn't punished: a splash,
Mira scrambles back to the bank, no damage (safe to try). Later (Ch6 or wherever a rhythm
puzzle fits) the same rhythm returns faster or offset (twist). If the engine cost is too high,
keep the cutscene but let *the player* press A at the edge to step out when the stones show.

**C6 Battle feedback B0 (P1).** The engine change above. Without it, the battle half of the
ladder can't teach.

**C7 Ask your companion (P2).** Valve found players dislike unsolicited hints but want to ask
(Episode One). Once Osk follows, pressing A facing him gives one short, in-character line
for the current situation, keyed on flags: a goal or a nudge, never the whole answer. Example
at the capstan without the bar: "Osk: Bars get stowed somewhere dry." With no relevant flag,
he says something about himself. Nobody has to use it.

**C8 Bats scatter from the light (P2).** `gull_1`: three bat sprites on the ceiling near the
oil can take off and fly away as Mira's light reaches them (field actors moving off screen,
`sfx` wings). It primes B2 with no words.

**C9 Movement (P1).** Already started in PR 175: tap-to-turn (`TURN_HOLD` 5). Still to do:
walk about 12 frames a tile (alternate 1-1-2 px) and run on B at 6-8; named constants so a
playtest can try 12 vs 16; `sfx thud` plus a walk in place on bumps (once per bump, never at
warps or doors); buffer an A press made during the last few frames of a step. Speed changes
step timing for every bot in `tools/emu/`: run `python3 tools/gate.py --full` and fix the bots
in the same PR.

**C10 First fight is fixed (P1).** `gull_1`: the first encounter is a scripted single Cave Bat
(B1). After it, random encounters resume.

### D. Priorities

- **P1, before the next human test:** C1, C2, C3, C4, C6, C9, C10, and every row of the section 3 audit.
- **P2:** C5, C7, C8; the A and B ladders' remaining rows (B4 boss phase signal, B5 checks,
  B6 resist feedback is covered by C6).
- **P3:** audit each later chapter's first map and each new verb against section 4; add
  warm-light-on-the-way-forward to `docs/ART_STYLE.md` once P1 proves it.

## 6. What we will not do

- No controls text, button prompts, floating "A" icons, arrows or quest markers.
- No unsolicited hint lines and no characters narrating solutions.
- No cutscene that performs a puzzle the player could do.
- No blanket examine text as a substitute for pruning and visual hierarchy.
- No punishment for experimenting in the first chapter.

## 7. How we will know it worked

### Automated checks (in the PR, run by tests)
- **Prop contract lint** (`tools/maps/`): for Ch1 maps, every solid prop a player can stand
  next to and face has a sign, NPC or chest script; report only for other chapters.
- **Stair and note contrast check**: render the room; the stair or exit cells and the note
  cell differ from the median luma of their 8 neighbours by a set amount.
- **No-narration lint** (`tools/`): flag script lines in Ch1-2 that contain button names
  ("press", "button", "A to") or that follow a fallback trigger with a `move player`
  (auto-walk to a solution).
- **Gate**: `play_ch1`/`play_ch2` reach their ends with the new scripts and movement constants.

### Fresh-eyes playtest (Valve's rules)
Testers who have never seen the game. A tester who has played a section is spent for it.

- **Setup**: say only "Play as you would at home, and think out loud. I can't answer
  questions." Record screen and voice. **Don't give hints, don't answer questions, don't
  reward** (Valve GDC 2006). The observer stays silent.
- **Round**: 3-5 testers, stop at 30 minutes or the Flats. Fix between rounds (RITE). Valve's
  bar for done: "as soon as playtesting was no longer painful to watch".
- **Afterwards**, non-leading questions only: "What happened in the first room?", "How did
  you know where to go?", "Was there a moment you felt clever?", "Did anything feel like the
  game was telling you what to do?"

| Measure | Pass |
|---|---|
| First A press on an object gets a response | every tester |
| Silent A presses on reachable props in the first 3 minutes | 0 |
| Reads the note before the draught fallback fires | at least 4 of 5 |
| From control to reading the note | under 90 seconds |
| Names Mira and says she's Hob's daughter when asked after the prologue | every tester |
| Finds the trapdoor after the lamp scene without wandering more than 2 minutes | at least 4 of 5 |
| Uses Glimmer on a bat by the third bat fight | at least 4 of 5 |
| Finds the sluice wheel by following the chains | at least 4 of 5 |
| Stall of more than 60 s with no idea what to try | at most 1 per tester per chapter |
| Says something like "oh!" or "that's why..." at a planted payoff (note, trapdoor, Glimmer, sluice, capstan) | at least 2 per tester |
| Says the game told them what to do, or felt led by the hand | never |
| "Controls felt precise" (1-5) | median 4 or higher |

Any think-aloud remark that shows a wrong rule ("so only people can be talked to", "light
doesn't do much") is a failure to fix, even if every measure passes. Weigh patterns, not one
tester's edge case (HL2 cn_140).

A Claude review thread that plays from screenshots with no prior context is a cheap
pre-check. It does not replace a human first-time player.
