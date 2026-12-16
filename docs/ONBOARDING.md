# Onboarding: teaching the player through play

Read this before you change the opening, Chapter 1, field controls, or anything a new
player meets in their first hour. It turns the research in
`/mnt/project-files/research/onboarding/report.md` (sources there) into a plan for
Lantern Sea. Written Dec 16, 2026 after the first outside human playtest (dev 4e025efb).

**John's rule:** never spell out controls with tutorial text, and don't paper over the
problem with examine text on everything. The player must learn by playing, without
noticing they are being taught.

## 1. What went wrong, and why

| Playtest finding | Root cause (what the game taught) |
|---|---|
| Pressed A on props, nothing happened, concluded "only people respond" | The first 2-3 experiments in `tolle_2f` (bed, wardrobe, shelf near the spawn) were silent: no text, no sound, no motion. The player formed the rule "objects are scenery" in the first minute and then played correctly by it. Valve's commentary calls this *misteaching*. |
| Never read Hob's note; blocked later by Wynn | The key (note on the desk) and the lock (Wynn, east edge of the village) are two maps apart. The note is a small pale shape among many. Nothing in the room points to it. |
| Couldn't see the stairs | Stair tiles are wood on a wood floor, in the top-right corner, matching the floor's hue and value, with no motion or light near them. They read as floorboards (screenshot `research/onboarding/playtest_r1_tolle_1f.png`). |
| "Who she?" | The prologue introduces Hob and the lamp, then the game cuts to a portrait labelled "Mira" with no setup. |
| Movement "too sensitive", "slippery" | Our walk is 8 frames a tile (2 px/frame): the speed the grid-RPG reference uses for *running* (it walks 16 frames a tile). Every tap is a full step (no tap-to-turn), so lining up with a desk means overshooting. Walls give no sound or animation, and an A press at nothing gives nothing, so the player can't tell "didn't register" from "not allowed". |

The objects aren't the root problem. **The player formed wrong rules, and the room gave
them no way to tell the right rules apart.** The fix is to design which rules form, and in what order.

## 2. The rules of the game we must teach (the interaction contract)

These hold for the whole game. Chapter 1 exists partly to make them second nature.

1. **Every input answers.** A step moves you, a bump thuds, a tap turns you, A on a person
   or a thing gets a reaction. Silence only happens when you press A at empty floor.
2. **If you can walk up to it and it looks like a thing, it responds.** Free-standing,
   reachable props (furniture, crates, barrels, machines, chests, signs, wells, boats) always
   have a script. Things that are only scenery are drawn *as* scenery: in the wall band,
   above reach, behind counters, low contrast, part of the floor or wall pattern.
   When a prop can't earn a meaningful response, **cut the prop**; don't give it a filler line.
3. **A response tells you something you wanted to know**: a clue, a character beat,
   an item, a change in the world. Not "It's a chair."
4. **The way forward is the most visible thing on the screen.** Exits, stairs and the
   next objective get the strongest contrast, a light source, and if possible motion, and
   sit in the line of travel, not in a corner.
5. **Warm light means "something here".** It fits the game's theme (lamps, lanterns,
   the keeper's light). Use warm light pools, glows and the HDMA glow on the critical-path
   object or exit in a room, and don't spend the warmest light on decoration.
6. **Lock beside key.** When progress needs a discovery, the gate sits in the same room or
   the next screen, never maps away.
7. **Show, then do.** Before the player needs a verb, a character does it or looks at it once.
8. **Hints are in character and name goals, never buttons.** "Father's left something on
   his desk" is fine. "Press A" is not.

## 3. Priority plan

Implementer: the thread "Make the opening scene readable to new players". The other
threads keep their areas (portraits thread owns P3 Mira's face).

### P1: before the next human playtest

**P1.1 The prologue introduces Mira and shows the note being left ("who she" + key before lock).**
After the lamp goes out, cut to the Tolle house at night (dim palette or the `glow` op
in cold). Hob climbs the stairs with a lantern, stops by Mira's bed, leaves a folded paper
on his desk, looks at her, and goes down the stairs. One or two lines at most, for example
"Hob: Sleep, Mira. I'll be back before you wake." Fade to morning.
This does three jobs without one instruction: names Mira and her relationship to the man
we just met; *shows* that something waits on the desk (the player will look there); and
shows the stairs being used, so the player has seen where the exit is.
(Story check: Hob writes "Don't follow" because he knows her; seeing him hesitate at her
bed makes the line land harder. Keep it within the ch1 day ledger: he leaves before dawn.)

**P1.2 The bedroom is the training room. Prune it, then make every reachable thing count.**
`tolle_2f` today has about 15 props for an 11x7 floor. Cut it to roughly 6-8 reachable
things that each say something about Mira, Hob or the morning, for example:

| Thing | What it teaches or tells |
|---|---|
| Window (Mira starts facing it or next to it) | The first A press should land here or on the bed. Mira looks out: the harbour is mud, the boats lie on their sides. This is the *why* of the game, delivered as the reward for the very first press. |
| Mira's bed / dresser (pin) | Character and the pin that Rhee reacts to later (already written). |
| Hob's desk with the note | The objective. See P1.3. |
| Hob's bed (unslept) | Clue: he never went to bed. |
| Stairwell | The exit. See P1.4. |

Remove or push into the wall band anything that would need a filler line (spare crate,
duplicate shelf, lone plant). The branch already has examine lines for every prop: keep the
ones that pass rule 3 for the props that survive the prune, and delete the rest along with
their props. The first floor (`tolle_1f`) gets the same treatment, with fewer props and
the hearth (banked fire: Hob expects to be gone long) and the door as the strong objects.
Mira starts the room able to reach the window or the bed in 1-2 steps; her first scripted
move should leave her *facing a responsive object*, not open floor (today she ends at 4,5
facing down at nothing).

**P1.3 The note is the most noticeable object in the room, and Mira looks at it.**
- Make it bright paper on the dark desk (highest value contrast in the room), in the
  window's light pool (`floor_lit` / a warm glow on that cell).
- Give it motion: a 2-frame flutter in the draught from the stairwell (tile animation).
  Motion beats every static cue for attention, and the draught ties the note to the stairs.
- In the wake beat, after "Father?", Mira turns to face Hob's side of the room
  (gaze cue; no line needed). The player has also just watched Hob put the note there (P1.1).
- Same-room fallback: if the player reaches the stairwell without NOTE, Mira notices the
  paper and steps to the desk (already built as trigger `h_stair_note` on the branch).
  That is the lock beside the key. Track whether testers hit it: if more than 1 in 5 do,
  the note still isn't visible enough.
- Wynn keeps his lines but stops being the place a new player first learns they missed something.

**P1.4 The stairs read as stairs from across the room.**
- Draw the 2F stairwell as an opening in the floor: dark well with visible tread edges and
  a railing or newel post on the open side, so its silhouette breaks the floor pattern.
  The 1F stairs up: steps rising into the wall with lighter tread fronts and a banister.
- Pull the stairwell out of the corner if the layout allows (into the open floor along
  the right wall), so it sits in the line of travel from the desk.
- Light: a warm wash coming up the well on 2F (the hearth below), cold draught specks
  optional. On 1F, daylight at the door, warm glow at the foot of the stairs.
- Check: in a grey-scale screenshot, the stairs must still be the highest-contrast
  shape on their wall (see section 5, stair contrast check).

**P1.5 Movement: precise first, then fast.**
- **Tap-to-turn**: a press shorter than a few frames, in a direction other than the facing
  one, turns Mira in place without stepping. Holding walks. (Started on the branch as
  `TURN_HOLD` 5 frames; keep it, tune by playtest.)
- **Walk slower, run on B.** Move walk from 8 to about 12 frames a tile (alternate 1-1-2 px),
  keep B as run at about 6 frames a tile (or the current 8). The reference walks at 16 and
  runs at 8, which some players find slow for a game our size, so 12 is a middle to test.
  Put both in named constants so a playtest can try 12 vs 16 without code changes.
  **Warning:** walk speed changes step timing for every emulator bot in `tools/emu/`;
  run the full gate (`python3 tools/gate.py --full`) and fix the bots in the same PR.
- **Bump feedback**: walking into a solid cell plays `sfx thud` (quiet, rate-limited to
  once per bump, not every frame held) and a short walk-in-place; skip the sound at doors and
  warps, as the reference does.
- **Buffer A**: an A press during the last few frames of a step is acted on when the step
  ends, so a player who presses as they arrive isn't ignored.

### P2: the rest of Chapter 1 as a skill ladder

Use introduce, develop, twist, test, one new verb at a time and no more than about three
new things at once. Lantern Sea's Chapter 1 already has most of the material in the right order:

| Skill | Introduce (safe) | Develop | Twist / combine | Test |
|---|---|---|---|---|
| Move, turn, examine | Bedroom (P1.2) | Tolle 1F | Village (bigger, people) | Lighthouse logbook and lens clues |
| Follow the way forward | Stairs (P1.4), door | Village: the lighthouse path lit and framed | Lighthouse stairs | Gull Cave: the exit you have to find |
| Talk to people | First villager stands near the Tolle door and turns toward Mira as she steps out (motion + gaze), with a line that points at the lighthouse | Rhee's gift (a reward for talking) | Wynn: talking reveals a condition | Ch2 Gallow, where talking finds the way |
| Open chests | **The first chest on the critical path, in plain view**, before any optional ones (today the first chests are off-path at 44,8 and on the bay). Contents used soon: a Tonic. | Off-path village chests reward exploring | Gull Cave chests behind a small detour | Optional chests in Ch2 |
| Change the world by interacting | Lighthouse: the crates the thrum knocked over (you shove them, a trapdoor appears) | Gull Cave sluice wheel drains the cut | Combine: the drained cut opens a new route | Ch2 puzzles |
| Heal and save at a shrine | Lighthouse shrine: lit warm, placed in the line of travel before the cave | Gull Cave shrine | | Every later dungeon |
| Battle basics | **First fight is a fish tank**: one weak enemy, nothing that can hurt much, so Attack and an Art can be tried safely. Make the first Gull Cave encounter fixed, not random. | Mixed groups in Gull Cave | Using a Tonic when it matters (Rhee's gift, just in time) | Hermit King |

Also in P2:
- **Just-in-time nudges, in character.** After the first fight where Mira drops below
  half HP, she may say one line like "Rhee's tonics. Good thing I said yes." Never a button name.
- **Write examine lines to a tone guide**: one or two short sentences, Mira's eye, a fact
  about the world or a feeling; no "Nothing special". Story threads (Hob, Liss, the Varrin
  chart) are a good reward.
- **Running on B** stays discoverable (no text). If testers never find it and complain
  about speed, revisit (an NPC who hurries past at run speed is the most we'd do).

### P3: the rest of the game

- Audit each chapter's *first* map against the contract (section 2), starting with Ch2's
  Port Gallow and the Flats.
- Make warm-light-on-the-way-forward a style rule in `docs/ART_STYLE.md` once P1 proves it.
- Later puzzles that add a new verb (levers, valves, wind halls, pendulums) follow
  the same ladder: show the verb once safely before the room that tests it.

## 4. What we will not do

- No controls text, button prompts, or floating "A" icons (John's rule).
- No blanket examine text as a substitute for pruning and visual hierarchy.
- No hand-holding arrows or quest markers. Light and composition do that job.
- No long forced scripted walk-throughs. Short demonstrations, then control back.

## 5. How we will know it worked

### Automated checks (in the PR, run by tests)
- **Prop contract lint** (`tools/maps/`): for Ch1 maps (`tolle_2f`, `tolle_1f`, `brindle`,
  `brindle_bay`, inn, shop, chapel, houses, lighthouse floors), list every solid prop tile a
  player can stand next to and face; fail if it has no sign, NPC or chest script. Report-only
  for the other chapters.
- **Stair contrast check**: render the room, convert to luma, and require the stair or exit
  cells to differ from the median of their 8 neighbours by at least a set amount. Same for
  the note's cell.
- **Prologue chain**: `play_ch1` still reaches the cave with the new prologue and movement
  constants; the full gate passes.

### Fresh-eyes playtest (the real test)
Testers who have never seen the game. A tester who has played the opening is spent: they
can't test it again.

- **Setup**: Windows review build. Say only "Play as you normally would and think out loud.
  I can't help you." Record the screen and their voice. The observer stays silent.
- **Stop** after 15 minutes or at the Gull Cave entrance.
- **Round size**: 3-5 testers per round, fix between rounds (RITE). Repeat until a round
  passes.

| Measure | Pass |
|---|---|
| First A press on an object gets a response | every tester |
| Silent A presses on reachable props in the first 3 minutes | 0 |
| Reads the note without the stair fallback firing | at least 4 of 5 |
| From control to reading the note | under 90 seconds |
| From reading the note to going downstairs | under 30 seconds |
| After the prologue, asked "who is the girl?" | names Mira and says she's Hob's daughter |
| Leaves the house | under 4 minutes |
| Reaches Wynn with the note already read | every tester |
| Overshoots when lining up with the desk or a door | 0-1 per tester |
| "Controls felt precise" (1-5, after the session) | median 4 or higher |
| Says anything like "I guess objects don't do anything" / "I didn't know I could..." | never |

Any think-aloud remark that shows a wrong rule ("so you can only talk to people") is a
failure to fix, even if the measures pass.

A Claude review thread playing from screenshots without prior context is a useful cheap
pre-check, but it does not replace a human first-time player.
