# Review round 2: Chapter 1 (Brindle Isle)

Independent playtest of `dev` at `cd95c47` ("Chapter 1: Brindle Isle maps, scripts,
songs..."). Built with a plain `python3 tools/build.py` (prologue start, level 1)
and played in snes9x (libretro) through `tools/emu`, with my own scripted
walker on top of `nav.py`. Screenshots are in `docs/reviews/round2/`. No game
code was changed in the repository. For section C1 I patched one line locally
(never committed) to see the rest of the chapter, and I say so wherever a
result depends on that patch.

What I covered: the prologue, every room and every NPC in Brindle, the shop,
inn and chapel, all three lighthouse floors, the trapdoor, all three Gull Cave
floors, the lantern shrine, the boss, the journal and the cave exit. I ran
about 50 random battles at level 1 and the boss at levels 4 and 5 with three
play styles. I rendered six songs to WAV (title, home, village, lighthouse,
cave, battle), measured them, and read every MML file.

What I did not cover: save/load at the shrine (the save menu opens; round 1
already tested save/load), and bsnes.

## Summary

Chapter 1 cannot be finished at normal settings. Two separate problems stop it,
and either one alone would:

1. **Every single-target command hits the first enemy.** Tonics, Mend, and any
   attack on enemy 2 or 3 all go to enemy slot 4, whatever the cursor shows.
   Healing Mira heals the boss instead. This was introduced by the round 1
   target-name fix.
2. **There is nowhere to gain levels before Gull Cave.** Brindle has no
   encounters, so Mira walks into a dungeon balanced for levels 3-5 at level 1.
   In the emulator she lost 39 of 40 fights there. The `brindle` beach
   encounter group (levels 1-3) already exists, but no map uses it.

With both fixed (C1 patched locally, levels set with `LS_LEVEL`), the boss plays
the way the simulator predicts: a close 13-round fight at level 4 with healing.
So the design is sound. The build just was never played end to end with
normal settings.

On quality, the writing has real charm in places (Old Ennis's clock legend,
Pip's "pfft. Like a candle", Ada's moving lights, Sister Wren) and the village
and title art are good. The weak spots are the text box breaking lines badly
almost everywhere, a protagonist who barely reacts to anything, a few plot
holes, and a cave that is three nearly identical brown blobs with no gimmick or
landmark. The boss theme is a 14-second loop that repeats about 15 times in
one fight.

| # | Severity | Issue |
|---|----------|-------|
| C1 | Critical | Single-target selection always returns enemy slot 4: items and Mend heal the enemy, and you can't attack the 2nd/3rd foe |
| C2 | Critical | No encounters before Gull Cave, so Mira is level 1 in a level 3-5 dungeon (39 of 40 fights lost) |
| M1 | Major | Dialogue pagination leaves one or two orphan words on a page of their own in roughly half of all lines |
| M2 | Major | Gull Cave is visually flat and samey: same floor, palette and blob layout on all 3 floors, no gimmick, no landmarks |
| M3 | Major | Story beats are told on a black screen or in plain rooms: text-only prologue, a lamp room with a tiny lens, and a "rowboat-sized" boss shown as a 16 px mound |
| M4 | Major | Characterization and plot holes: Mira barely reacts, finds her father's journal inside a monster without a flicker of fear, crates restacked over the trapdoor, Rhee charges her niece |
| M5 | Major | Boss music loops every 14.5 s (one-bar riff); field songs are short single-section loops |
| M6 | Major | A first death almost always goes back to the title: no save prompt before the dungeon, and game over defaults to "To Title" |
| M7 | Major | Wynn: talking to him from the west leaves him blocking the only path, and he blocks it again every time the map reloads |
| M8 | Major | Brindle chest at (44,8) cannot be reached; `reach.py` passes it because it allows chests at distance 2 |
| m1-m14 | Minor | See the list below |

---

## Critical

### C1. Every single-target command resolves to the first enemy
**Repro:** Start any battle (for a quick one: `LS_LEVEL=4 LS_START=gull_boss,10,4,0`
and walk down 3 tiles). Fight once so the Hermit King is damaged, then choose
Item > Tonic. The cursor and the top bar both show "Mira". Confirm.

**What happens:** the green "60" pops up over the **Hermit King**, his HP goes
back to full (128 to 143 by WRAM `b_hp`), and Mira's HP doesn't change (68
stays 68, then she takes the next hit). Mend does the same thing: the cursor
is on Mira, "56" appears over the boss, the boss goes from 126 to 143, and
Mira loses 4 LP and gets no healing. See `12-tonic-heals-enemy.png` and
`13-mend-heals-enemy.png`. The same thing happened against two Glow Jellies at
level 1: the "60" appeared over the left jelly.

**Cause (from reading the code, not changed):** `BtSelectTarget`
(`src/battle/bt_menu.asm`, about line 517) calls `BtSelectTarget2`, which
returns the chosen slot in A, then does `php / jsr MsgHide / plp / rts`.
`MsgHide` (`bt_draw.asm:1263`) saves X and Y but ends with `lda #4 / sta t3`,
so A always comes back as **4**, which is enemy slot 0. Every caller then
stores 4 in `b_target`. This came in with `7c53f39` (round 1 C1/M3, target
name in the message bar).

**Effects:** every heal, Tonic or Remedy chosen in battle goes to the first
enemy. Choosing the 2nd or 3rd enemy for Fight or Glimmer hits the first
enemy, until it dies and the dead-target retarget picks a random one.
Multi-enemy fights get harder for no visible reason. The Hermit King can't be
beaten: at level 4 with 6 Tonics and a sensible "heal under 40%" policy, Mira
died in 6 rounds every time (HP 81, 68, 50, 36, 23, 10, and each Tonic healed
the boss).

**Check:** with `pha` before and `pla` after the `jsr MsgHide` (local build
only), healing works and the boss matches `balance.py`:

| Build | Policy | Result |
|---|---|---|
| L4, unpatched | Fight, Tonic under 40% | lost, 6 rounds (4 of 4 tries) |
| L4, unpatched | Fight, Mend under 40% | lost, 6 rounds |
| L4, patched | Fight, Tonic under 40% | won in 13 rounds, 3 of 6 Tonics left |
| L4, patched | Fight, Mend under 40% | won in 13 rounds, no Tonics used, lowest HP 17/81 |
| L4, patched | A-mash only | lost, 6 rounds |
| L5, patched | A-mash only | won in 8 rounds with 10 HP left |

Please also add an emulator regression test (heal Mira in a scripted battle and
check `b_hp`) so the simulator can't hide this again.

### C2. Mira enters Gull Cave at level 1, and the cave is balanced for 3-5
**Repro:** New Game, play normally to the trapdoor (nothing in Brindle,
the harbour or the lighthouse starts a fight), go down, walk around.

**What happens:** `assets/maps/brindle.map` and every other Chapter 1 map
outside the cave use `ENC_NONE`. The `brindle` encounter group in
`tools/data/enemies.py` (crabs, gulls and slimes, beach backdrop, "Brindle
L1-3" in STATUS.md) is defined but no map uses it. So the first fight in the
game is a Gull Cave fight at level 1 with 48 HP and no armour.

In the emulator, at normal level and with HP topped up after every win (the
same as an inn trip), Mira won **1 of the first 40** cave fights at level 1.
Two Glow Jellies take 15-19 HP a round off her 48 and need about 8 of her hits
(`11-l1-jelly-death-to-title.png`). The builder's own simulator agrees:

```
balance.py --group gullcave --level 1 --party mira
   bat3 44.5%  bat_slime 24.5%  jelly2 0.2%  eel1 0.0%  eel_bat 0.0%  slime_crab 23.8%
--tonics 3 (needs C1 fixed): eel1 30%, eel_bat 1.2%, other fights use 1-3 Tonics each
```

At level 1 she has 80 G and the cheapest upgrade costs 150 G, so a player can't
buy their way out either.

**Fix direction:** put the `brindle` group on the harbour mud (rows 26-35) and
on a beach or path strip, with `encall` where needed, so a player arrives at
level 3 after about 10 minutes of fights. Or give Gull Cave floor 1 a gentler
group (bats and slimes only) and move eels and jellies to floors 2-3.
Re-check by playing in the emulator, not only with `balance.py`.

---

## Major

### M1. Orphan words on their own page
**Repro:** Talk to almost anyone. Marra: "...I keep thinking the water will go"
then a new page with just **"too."** Rhee: "...Then off" then **"up the hill."**,
then "...a hot meal," then **"you hear?"**, then "...the others" then **"pay."**
Fisher Tam **"night..."**, Nell **"sea?"**, Bo **"there!"**, the marker
**"rest home."**, the altar **"Father."**, and the journal **"at the lights."**
(`04-orphan-pages.png`). About half of the multi-page lines in the chapter do
this.

The wrapper fills 3 lines and spills the rest onto a new page, even a single
word. Fixes, best first: (a) make `scriptc.py` re-flow each `text` into pages
that balance line counts, and fail the build when a page would hold under
about 25% of a box; (b) or add `\p` by hand, as the prologue does. Line breaks
inside a sentence across pages ("and a stack of / Father's old sea charts.")
also read badly. Break at sentence ends.

### M2. Gull Cave: three floors that look alike, with no gimmick
Every floor uses the same beige pebble floor, the same flat purple rock with
a one-tile lip, scattered pink shells, and a few small pools
(`10-cave-floors.png`). Gull Cave "Depths" looks the same as floor 1. There are
no cliff faces or height changes, no light and dark (the story says "take a
light"), no current, no switch, no shortcut, no landmark to steer by. Chests
sit at dead ends. Compared with the first dungeons of good 16-bit JRPGs, it is
a corridor of random fights.

Suggestions: give each floor its own idea and palette. Floor 1: tide pools,
gulls' nests, daylight shafts. Floor 2: a flooded hall with the bridge as its
centrepiece, plus a gimmick such as a lever that drains a pool. Floor 3: dark
with a radius of lantern light, using the HDMA window you already have. Add a
wall-face row under the rock edges, variants of the floor tile, and a few big
landmarks: a wrecked rowboat, Hob's dropped oil can on floor 1 (it would also
fix a story beat). Make the shrine bigger than an 8 px lamp.

### M3. The big story moments are presented flatly
- **Prologue** (`01-prologue-text-on-black.png`): five pages of white text on
  black. The title screen proves the art can do a dusk lighthouse. Show it,
  with lightning and the lamp going blue, then out. On the first frame after
  New Game, Mira's sprite is visible on the black screen before the script
  hides her (`17-prologue-player-visible.png`).
- **Lamp Room** (`08-lamp-room.png`): a square grey room with a 1-tile lens.
  The text says "The great lens is cracked clean through, from crown to base",
  but the art shows a small round window. The scene needs a lens of 2x2 or 3x3
  tiles with a visible crack, the lamp housing, and the dark sea outside.
  Lighthouse floors are also big empty squares
  (`07-lighthouse-single-crate.png`).
- **The crates**: "Stacked crates of lamp oil... Mira braces her shoulder
  against them" refers to one small crate sprite.
- **Boss** (`14-heap-and-journal-sprites.png`): "a crab the size of a rowboat,
  its shell crusted with bottles, bells and broken lanterns" is a 16x16 mound.
  The den has none of the hoard the text describes. A 32x32 heap with bottles
  and bells, plus hoard tiles around the den, would sell it. The battle sprite
  is good.
- The journal on the field is drawn as a lit brass lantern, but the text calls
  it "a leather journal".

### M4. Characterization and plot holes
- **Mira barely reacts.** Her lines are mostly "Father?", "He's not here.",
  "What could do that?" She finds her father's journal *inside a giant crab's
  shell*, and her only response is "He's gone to the Abbey... Of course he
  has." A daughter would at least fear he'd been hurt or eaten. Give her a
  beat of dread, then a clue that he got past (oil-soaked rag, a
  pried-off claw tip, footprints out the cave mouth).
- **The crates.** Hob went down through a trapdoor that was under a stack of
  crates, and Mira has to shove the crates aside to find it. Who put them back
  on top? Have Hob leave it half open, or Wynn or Rhee mention he asked for
  help moving crates.
- **Rhee charges 20 G.** She is Mira's aunt (DESIGN.md), greets her with
  "Mira, love!", gives her Tonics and says "come back for a hot meal", then
  "I'll only charge what the others pay." Make the inn free for Mira in
  Chapter 1 (it also eases C2).
- **Knowledge leaks.** Hob's note says "I fear it is not the only one" on the
  morning after. How would he know? His logbook says the flame burned blue on
  the 3rd and 5th nights, while the prologue says the lamp failed suddenly in
  the storm. Pick one: either blue-flame foreshadowing over several nights
  (then drop "Then came the night of the storm...") or a sudden failure.
- **Repetition.** The clock idea is told four times (Ennis, logbook, the thrum,
  journal), and "the bells" twice (logbook, journal), with no new information
  the second time. The journal's last page should add something, such as a
  name, a direction, or a sketch of the Admiralty seal.
- **Boss line.** "You've been hoarding lights. Is that what you are? A thief?"
  is said to a crab. Something like "So that's where the harbour lanterns went"
  is more in Mira's voice.
- What works: Ennis, Pip, Ada's "lights moving out there", Wren and the
  Tidewives, Corin throwing fish back. Keep these. The bell line ("the clang
  rolls out over the mud and nothing answers") is the best line in the
  chapter.

### M5. Music: loops are short, and the boss theme is very short
Loop lengths, computed from the MML and checked against renders:

| Song | Tempo | Channels | Loop | Notes |
|---|---|---|---|---|
| title | 84 | 6 | 68.6 s | good length |
| village | 100 | 5 | 28.8 s | one 16-bar A section, no B section |
| home | 76 | 3 | 37.9 s | thin (3 voices), very quiet (-22 dBFS RMS) |
| lighthouse | 66 | 5 | 43.6 s | 21% near-silence in the render, sparse |
| cave | 92 | 5 | 41.7 s | marimba ostinato, no melody; OK for a dungeon, but marimba is bright for a dark cave |
| battle | 152 | 8 | 25.3 s | OK |
| **boss** | 132 | 8 | **14.5 s** | a one-bar 16th-note organ riff ×4, two variants, ×2; brass melody is 8 long notes |
| victory | 140 | 6 | 13.7 s | fine |

A 13-round boss fight takes about 3-4 minutes, so the boss theme repeats 12-16
times. Boss themes in good 16-bit JRPGs loop at 60-90 s with an A section and a
contrasting B section. The village is where players spend the most Chapter 1
time, and a 29-second loop without a B section wears thin quickly. Write
16-32 more bars for village, boss and home.

Levels jump from about -16 dBFS (village) and -22 dBFS (home) to -14 dBFS
(battle). Even out the field songs. Nothing clips, peaks are 0.43-0.85, and
stereo use is modest (side/mid 0.10-0.21).

### M6. A first death almost always goes back to the title
Nothing prompts the player to save before the cave. Brindle allows saving from
the menu, but a new player who never opened it and dies in the first fight
(see C2) gets the game-over screen with the cursor on **To Title**
(`11-l1-jelly-death-to-title.png`). The only way back is the title's Continue,
which has nothing to load. Suggestions: put a save lantern on lighthouse floor
1 or at the trapdoor, default the cursor to Continue, and consider retrying
from the map you entered.

### M7. Wynn blocks the lighthouse path
**Repro A:** after reading the note, walk to Wynn from the left, at (36,10),
and talk. He says "Go on, then" but `move self left` is blocked by Mira, so he
stays at (37,10) in front of the only stairs (`06-wynn-blocked-from-west.png`).
Talking again does the same. The player has to walk round and talk from below.
**Repro B:** after he steps aside, go into any house and come back out. He is
back at (37,10) because NPCs re-spawn from map data, and you have to talk to
him again every time (the inn trips that C2 forces make this happen a lot). Fix:
give him a second spawn entry `if NOTE` at (36,10), facing right, and make the
first one `unless NOTE`. Also use a move that can't be blocked: step up, or
check where the player is standing.

### M8. Unreachable chest in Brindle, missed by `reach.py`
The chest at (44,8) (2 Tonics) sits on the terrace east of the lighthouse.
All four neighbours are solid, from the terrace and from the path below
(`15-unreachable-chest.png`). `reach.py` accepts any object with a reachable
cell **two** tiles away, which is right for NPCs behind counters, but chests
can't be opened across a wall. Limiting chests to distance 1 reports exactly
this chest: `brindle: chest at (44,8) unreachable`.

---

## Minor

- **m1.** Tolle House 1F: "The hearth is cold. Father didn't light it this
  morning." The hearth is drawn with a burning fire (`03-hearth-cold-but-burning.png`).
- **m2.** Ada ("My Jory was out in the storm") uses the old bald man sprite
  (`villager_m2`) (`09-ada-male-sprite.png`). Della and Nell share
  `villager_f2`, so two different women look identical.
- **m3.** The village street lamps and the lighthouse storeroom lamp are lit
  in daylight, in a story about every light going out. Turn them off, or make
  that a deliberate detail someone mentions.
- **m4.** Real sea water laps at the harbour 4 tiles past the beached boats,
  while the story says the sea drained to the horizon and Jory "walked across
  the seabed". Make the bottom rows wet sand or puddles, or make the deep mud
  the visible edge.
- **m5.** Mira wakes up standing next to her bed. Start her in bed, or add a
  get-up beat.
- **m6.** Leaving Gull Cave replays the full ending text and "End of Chapter 1"
  every time you step on the mouth, and the player can't leave the den
  (`16-ending-repeats.png`). This is known as a placeholder, but it needs to
  go when Chapter 2 connects.
- **m7.** Battle message style: "Mira uses Tonic" has no full stop, while
  arts read "Mira: Mend" and "Glow Jelly: Sting". Pick one style.
- **m8.** The battle command list (Fight/Arts/Item/Guard/Run) and the battle
  item list are still 8 px rows with "Run" touching the bottom border of the
  box. Field menus moved to 16 px rows in round 1.
- **m9.** The stairs on Tolle House 2F look like a grey metal cabinet, and the
  wall shelf on the right overlaps the wall cap.
- **m10.** The 1F shelf (9,4) can only be examined from the side, because
  the tile below it is solid. That's fine, but a player facing it from below
  gets nothing. Consider making the shelf bottom examinable too.
- **m11.** Interiors (inn, houses, lighthouse) have large empty floor areas.
  Shrink the rooms or add rugs, tables, barrels and clutter.
- **m12.** All five Brindle houses use the same red-roof building. A blue or
  thatched roof on the chapel or inn and some fences and gardens would help
  the town read better.
- **m13.** The lantern shrine save gives no "Journey recorded" style
  confirmation in the script; it goes straight into the save menu. Check that
  the save menu says the file was written.
- **m14.** Glow Jelly at level 1 hits for 15-19 out of 48 HP, about 35% a
  round from a single enemy. Even after C2, check that jellies and eels don't
  appear on floor 1.

## Pacing (as played)

My scripted run reached the trapdoor in 2.9 minutes of game time, with every
page skipped after 0.5 s. A human reading at normal speed and exploring would
take about 15-25 minutes to reach the cave. With C1 and C2 fixed, the cave at
the target levels is about 25-35 fights including a short grind, plus the
boss, so the builder's 45-75 minute estimate is plausible. Unfixed, no one
gets past the first few cave fights.

## Suggested order

1. C1 (one-line fix plus a regression test), C2 (encounters on the harbour, or
   a gentler cave floor 1), M8, M7. Then re-play from New Game in the emulator
   at normal level, not with `LS_LEVEL`.
2. M1 pagination, M6 save lantern and game-over default.
3. M2 cave art and gimmick, M3 set pieces, M4 script pass, M5 music lengths.
4. Minors.
