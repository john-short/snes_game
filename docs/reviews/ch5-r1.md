# Chapter 5 review, round 1 (dev b1de9c2)

Fresh-eyes review of the Shoals and Fort Corvane. Read only: no code changed.

**How it was checked.** Built dev b1de9c2 (4 MB, snes9x core built fresh). Chained play_ch1 to play_ch5
(exit 0) inside a capture wrapper (`cap5.py`: a shot at every map change, every battle start, every 400
frames, and every 250 frames through both boss fights; 543 shots). Saved states at the yard, the signal
tower, Vash, the Argus and the sea-gate (`save5.py`), then replayed the Argus every 20 frames (`argus.py`).
Ran the yard searchlight on **bsnes and snes9x** side by side from a test ROM (`LS_START=fort_yard,12,23,0`,
`bs.py`). Rendered the seven Ch5 songs plus battle/boss for comparison with `tools/audio/song_report.py`.
Read all of ch5.evt against PLAN_CH5-8.md §3-4 and the story-r1 canon.

Contact sheets are in `sheets/`, single shots and crops in `shots/`, full map renders in `maps/`,
spectrograms in `audio/`.

## Scores

| Area | Score | One line |
|---|---|---|
| Story and writing | **7/10** | The best scenes in the game so far (the interview, Tamsin's confession, the oubliette), let down by canon slips and a climax told in text |
| Field art (14 rooms + Shoals) | **4.5/10** | Organic room shells, but crushed blue night tint, empty floor plates, a repeated rug/compass motif, and the Shoals still on a 16 px stair grid |
| Battle art (enemies, backdrops) | **6.5/10** | Strong new enemies and backdrops; a palette corruption bug on every fort fight after the yard |
| Hardware effects | **6.5/10** | Searchlight and Mode 7 lens both real and working (searchlight matches on bsnes); the lens floats in a void and hides the battle banner |
| Music and SFX | **7/10** | Six new songs, clean by every measure; SFX reuse is lazy (alarm bell plays a rumble) |
| Balance and pacing | **4.5/10** | Party arrives L24, Tamsin at L20; the bot grinds 26 yard fights; Ch5 is 5 scripted minutes against a 75-minute plan |
| Bugs and softlocks | **6/10** | No softlocks; one ugly visual bug, one UX bug in Mode 7, several staging mismatches |
| Docs accuracy | **7.5/10** | STATUS/CONTENT/ARCHITECTURE describe what's there; a few stale numbers |

## Top fixes, in priority order

1. **Battle palette corruption after the yard (bug, every fort fight).** From the first fight on `fort_yard`
   onward, fort battles open with a lattice of bright blue dots across the backdrop brick, bright green lines
   along the arch and gun, and a blue outline on the slot-0 enemy (`shots/crop_drone.png`, `sheets/s_bt.png`,
   Vash `s_vash.png` first frame, the Argus's right shutter `s_argus.png`). Fights before the yard (kennels,
   chart room) are clean (`shots/0124_bt9_m17.png`). It goes on after leaving the yard (cells_2 bt30). It
   clears after the first Art flash in the fight (Vash at +1500 frames is clean). Likely cause: the searchlight
   sets `WOBJSEL=$20` and the CGWSEL shadow (`BeamRestore`) and leaves them set; battle setup doesn't reset them,
   so colour math and windows apply to the backdrop until a flash rewrites CGWSEL. Fix: battle init (and
   `LightRestore` on non-beam maps) must reset WOBJSEL/CGWSEL/window registers.
2. **The Mode 7 battle hides the top banner.** The top window (BG3) sits in lines 0-159, where BGMODE is 7, so
   the Argus fight shows no "Enemies appear!", no Art names, no enemy action names and no target names
   (`sheets/s_argus2.png`: 40 frames, never a banner). The player can't read "Beam Sweep" coming, which was the
   whole telegraph in the plan. Fix: put the split as Mode 1 for lines 0-~40 (banner), Mode 7 for ~40-159,
   Mode 1 below (one more HDMA entry), or draw the action name in the bottom window during Mode 7 fights.
3. **Night tint.** Shoals, gate, yard and sea-gate are a saturated pure blue that crushes every value
   (`shots/0040_map18_a.png`: the gate is unreadable; `0001_map32_a.png`: Shoals props become black blots).
   Sprites aren't tinted at all, so Mira looks pasted on. Target a desaturated blue-grey night with values kept
   (multiply ~0.55 R, 0.6 G, 0.8 B, then lift shadows), sprites tinted a lighter step, and real light pools
   around the lamps (the Shoals keeper's lamp casts nothing). The searchlight's true-colour wedge is the best
   argument for this: it proves how much detail the tint is hiding.
4. **Story canon slips** (each is a line edit):
   - Signal tower: "twelve men put their hands into twelve great lamps at once" contradicts the canon (five
     great towers, five boats) and Tamsin's own line two scenes earlier and the standing orders (five
     stations). Make it five.
   - Dawn: the signal puzzle ends "The sky in the east has gone grey... Dawn", but after the Argus "In the
     sudden dark, the stars come out over the fort", and the yard and sea-gate still use the full night tint.
     Either move the Meridian's dawn gun to after the Argus, or make the post-signal maps a dawn palette and
     change the stars line to "the last stars".
   - "Osk, get him behind the guns. Pell, Tamsin, with me" — then Osk fights the Argus. Either take Osk out
     of the party for that fight (`party_set` exists in the plan) or change the line.
   - Tamsin: "I stood at the back of that room tonight" — she isn't in the interview cast. Spawn her at the
     back by the door, silent, looking at the floor. It also seeds her rescue.
   - Hob: "You climbed the Archive. Solenne gave you the letter." How does a man in an oubliette know? Give
     him a source ("The marines talk. Vash talks most.").
   - Vash: "singing down there for two nights" vs the ledger (taken night 3, now night 6-7: three nights).
5. **The climax is text, not play.** The plan's last phase (Hob falls mid-fight, Mira fights on with his lamp,
   Arts cost no LP) became a cutscene before the fight, and Mira shutting the turret is six text boxes on a
   static yard. Do at least one of: the mid-fight cutscene (Hob's wound when the third shutter breaks), a
   playable 20-second walk up the tower stair through the guttering beam, or the lever as a held-button prompt
   with the beam flickering via the existing HDMA wedge.
6. **Balance: arrival level.** The bots reach Ch5 at L24 (Mira/Osk), L22-23 (Pell); Tamsin joins at her fixed
   `JOIN_LEVEL` 20 and is still 4 behind at the end (L23 vs L27). play_ch5 then grinds 16 fights before the
   signal and 26 before Vash. Recommend: Tamsin joins at the party's average level (standard JRPG catch-up),
   accept L24 as the real arrival, re-band Ch5 to L24-28 and Ch6+ by +4 in PLAN §2 (or trim Ch4 XP; but trimming
   leaves Ch1-4 needing re-tuning). Then tune so play_ch5 needs no grind loop.
7. **Length.** Ch5 adds 5.1 minutes of scripted play (chain 25.4 -> 30.5 min) against a 75-minute plan. Even at
   4x for a human reading and exploring, it's ~20 minutes. The missing pieces in STATUS (guard sight cones,
   Hob follower, Kestrel interior, burnt-fingers Spark) are also the length. Add: camp scene at Tamsin's bunk,
   party talk (none in Ch5), NPC lines in the barracks (marines' night-0 talk is in the plan, not the game),
   the Kestrel side quest.
8. **Field art, per room** (see below). Biggest wins: give each fort room a purpose-made centrepiece instead
   of the blue rug, fill floors with contact-shadowed clutter, draw the Argus tower on the yard's north wall,
   and redo the Shoals road and channel off the 16 px stair.
9. **Stealth yard has random encounters too.** The yard is `encounters='fort'` with `encall`, so hiding from
   the beam doesn't keep you out of fights. Make the yard `fort_quiet` and let the beam be the only source of
   yard fights; it turns the searchlight into a real stealth section.
10. **The beam keeps sweeping during "The beam stops dead on them."** (`sheets/s_bsnes.png`: eight frames of
    that text box, wedge moving each frame, on both cores.) Freeze `beam_ang` and park the wedge on the player
    while `f5_beam` runs.

## Story and writing (7/10)

What works: the interview is the strongest scene in the project. Corvane is partly right, says it to Hob's face,
and the pin beat lands; "You don't get to be the one" is Hob in one line. Tamsin's confession is a person
telling what she did ("I didn't ask. That's my whole defence, and it isn't one."). Osk's "Didn't ask doesn't
cover you. Doesn't cover them. Doesn't cover me" pays off his Ch2-3 arc exactly as planned. The oubliette
delivers all three planned reveals (the Abbess's message, Liss, the Rime Light) by a person who wants
something. Vash has a voice ("beaten, not converted"). Durrow and Teo's return is earned. Corvane's letter to
Imogen is set up and left closed, correctly.

Plan coverage (§3.2, §3.4): Mira knows Tamsin from the logbook before she speaks: yes. Pell burns the page:
yes, but no burnt-fingers mechanic (text only). Corvane recognises the pin and served with Liss: yes. The
young-Corvane portrait with the scratched name: yes, nicely done. Hob's follower walk: no (he vanishes after
the oubliette and reappears for the beam). Party talk: none. Camps: none.

Problems not in the top list:
- Kennels: "Black hounds rise out of the straw, one, two, three" but there are no hounds or straw on the map;
  the fight just happens.
- Gate: "There are nine of you" / "Twelve" with four marines on screen; fine as dialogue, but show more
  marines at the wall (spawn two more dim shapes).
- The halyard scripts duplicate the success/fail text five times (~400 words of the 6,784 counted). Unique
  text is ~6,300 words against the 8,000 target.
- The wrong-hoist line always says "the new one goes up on the barracks roster", but the second wrong hoist
  returns to code A whose roster text doesn't say "revised" — players who re-read see no change. Add an A2
  roster text.
- "Five towers to light, and a gate to get to first": Mira has the five towers from the chart-room map, but the
  plan gives the keeper rite to Hob in Ch6. Fine, just make sure Ch6 doesn't repeat it as news.

## Field art, room by room (4.5/10)

Systemic first:
- **Good:** the fort rooms are painted whole (no auto-tiler grid): curved bastions at the gate, round signal
  tower, the apse cells. This is the right direction and a big step over the r2 grid.
- **The rim lines read as plumbing.** Every room is outlined by the same 4 px light-grey rounded tube on a navy
  void. It looks like a vector UI frame, not masonry. Vary it: wall tops with coping stones, broken edges,
  deeper shadow under the lip.
- **Empty floor plates.** Most rooms are 70-90 % bare floor with 3-8 tiny props and no contact shadows.
- **The blue rug with a compass rose is used four times** (yard centre, keep hall, Corvane's quarters, plus the
  chart room and barracks rectangles). In Corvane's quarters it reads as a pond. Archive r5 removed a rose for
  this reason.
- **Field sprites:** the marines in the gate scene are a blond generic villager, not the navy coat and cocked hat
  of the battle art; Hob reads bald; Tamsin's dark coat disappears on dark stone.
- **No light sources light anything** (braziers, the Shoals keeper's lamp, the signal lamps).

Per room:
- **Shoals** (`maps/shoals.png`, night `shots/0001_map32_a.png`): the road is a 45° stair of 16 px slabs, the sand
  path a stair of rectangles, the water channel a rectangle with a rectangular notch island: exactly the grid
  look John forbade. The crack lattice repeats edge to edge; props are scattered evenly like confetti. The
  *Kestrel* is two cells long (a cutter should be 6-8). Whale skeleton is good. Fix: curve the road in 2:1/1:2
  runs with broken slabs, organic channel edges, cluster props around landmarks, bigger wreck.
- **Gate**: good curved bastion and organic causeway; the rock is one repeating texture, two flat dark pools,
  no drop from causeway to mud, no sense of a fortress on a rock. Unreadable under the tint.
- **Yard**: no Argus tower drawn (the boss is on a tower that isn't on the map); two plain rectangular blocks;
  compass rose; props tiny. The beam wedge itself looks great.
- **Cells 1**: apse cells read well; corridor floor empty; cell interiors bare (one bucket each).
- **Kennels**: no pens, no straw piles, no chains on walls, no hounds; four bowls and speckle.
- **Cells 2 / oubliette**: two round rooms; the pit is a faint speckle circle, not a pit with a grating.
- **Chart room**: warm and the best furnished; the sea table is a flat blue rectangle with a gold border, no
  painted sea or brass ships.
- **Barracks**: same planks as the chart room; bunks too small and evenly spaced; Tamsin's bunk not distinct.
- **Armoury**: grey box with a few racks; needs powder kegs, gun racks along walls.
- **Signal 1/2/top**: the same round room three times; floors 2 and top are identical planks. The halyards are
  five spikes with no flag colours (the puzzle's information is invisible). The top shows no Argus turret, no
  window to the sea, no Meridian (all promised in text).
- **Keep hall**: portraits are tiny wall tiles; big rug with rose; braziers only as props.
- **Corvane's quarters**: star charts are tiny; the "two chairs facing across a table" are absent (they stand on a
  rug); needs the desk, the stove, the star-chart wall as a feature.
- **Sea-gate**: no mud stair or quay edge, no boats, no runners; Durrow's party spawns off screen at first.

## Battle art (6.5/10)

Enemies (`milestones/ch5/art/ch5_enemies_x2.png` and in play): Vash, Watch Hound, Signal Bosun and Shoal Shark
are strong. Marines' heads are chibi-large against Vash's realistic proportions. Coral Knight recolour reads
as a red blob with pink dot "eyes". Gun Drone's rotor makes it read as a helicopter. Fort casemate backdrop
(arch onto the stars and the Argus tower) and Shoals backdrop (fort on the horizon with lit lens) are good;
the Shoals one shows the lens but not the beam. The mirrored filler under line 160 shows as a zigzag of kelp
left of the status window when the command window is closed (`shots/crop_bl.png`). Minus the palette bug
(fix 1).

## Hardware effects (6.5/10)

- **Searchlight** (HDMA ch1 window wedge, true colours inside, night colour math outside): real, smooth, and
  identical on bsnes and snes9x (`sheets/s_bsnes.png`). Wants: a soft edge (dither band or a second, slightly
  wider window at half brightness), the lens glow at the origin on the north wall, and a halt during the catch.
- **Mode 7 Argus**: rotation, breathing, zoom punch on its action (`shots/0508_boss32_3000.png`), shutter hit
  flash, and the death (lens goes dark, shrinks, fades) all work on snes9x. But: the lens sits on a flat
  blue-grey gradient with no tower, turret, yard or sky, so it reads as a floating wheel; the lens is 8-way
  radially symmetric, so the rotation is nearly invisible (only the shutter arcs show it). Add asymmetric
  detail (a crack, a maker's plate, uneven rivets, a fixed screen-space glint that the turning glass slides
  under) and the planned Mode 7 floor or at least a painted turret below line 160. The topple is under
  80 frames; give it a second. Beam Sweep is a full-screen whiten, not a beam; a sweeping wedge (you have the
  window code) would sell it. Mode 7 split not checked on bsnes (needs a test ROM that starts the fight).

## Music and SFX (7/10)

| Song | dBFS | >3 kHz | width | LRA | notes |
|---|---|---|---|---|---|
| shoals | -19.8 | 5.5 % | 0.33 | 4.6 | sparse, good |
| fort | -20.2 | 3.6 % | 0.21 | 6.2 | march + quiet cells B, good dynamics |
| corvane | -19.2 | 23 % | 0.25 | 4.4 | bright hymn, builds well |
| tamsin | -18.7 | **1.6 %** | 0.26 | 4.1 | borderline dark (r3 M1 line is 1.5 %) |
| argus | -16.8 | 6.3 % | 0.26 | 3.4 | sits with boss (-16.5); **51 s loop** is short for a long fight |
| keeper | -18.3 | 3.4 % | 0.20 | 4.8 | the title melody, swells in verse 2 |
| (battle / boss) | -17.4 / -16.5 | | | | reference |

No dips, no clicks (0.7/min on shoals at most). SFX: no new Ch5 effect. The alarm bell in `f5_beam` and the
wrong hoist plays `rumble`/`hit` though `bell` exists; Pell burning the page plays `magic` though `fire`
exists; the portcullis chain, the musket volley and the Meridian's gun all reuse `rumble`. Add: chain rattle,
musket crack, lens hum while the beam is on the yard.

## Balance and pacing (4.5/10)

play_ch5: L24 -> L27 (Mira), 33 fights (5 on the Shoals), all won, 7 tonics, 21 mends. The bot's grind gates
fired twice (16 and 26 fights) on the yard; the Argus was won with Pell KO'd. The armoury drones took Pell to
70/214. Plan: arrive L20, ~35 fights. A player who really arrived at L20 would hit a wall; at L24 the main path
is fine but Tamsin is four levels behind (fix 6). Scripted time 5.1 min (fix 7). Post-Argus there's still a
random fight on the walk to the sea-gate, which undercuts "before Vash finds his feet": make the yard quiet
after ARGUS_BEATEN.

## Bugs and softlocks (6/10)

No softlock: the chain finished, the signal puzzle logic is right for both codes (checked by hand), and the
grate and portcullis open. Bugs: fixes 1, 2, 10; dawn tint (fix 4); Osk in the Argus party (fix 4); the bot
log names the Argus fight "solo1" when replayed from a state (`bt_form` read; harmless).

## Docs accuracy (7.5/10)

Accurate: ARCHITECTURE (bank `$E0`, `$0150-$01FF`, HDMA ch1 uses), FORMATS (`beam 64`), GOTCHAS (M7A/M7B,
`$01xx` vars), STATUS's "not done yet" list matches what's missing. Stale or wrong: STATUS says chain play time
28.7 min (now 30.5); CONTENT says Ch5 "~75 min" (scripted 5 min); PLAN §2 band table still says arrive L20 and
Tamsin JOIN_LEVEL 20 "is right"; STATUS "the Argus won with three of four down" (this run: one down); none of
the docs mention the palette leak or the hidden Mode 7 banner (add to GOTCHAS once fixed).

## Scripts (this folder)

`cap5.py` capture wrapper around play_ch5; `save5.py` saves states at key moments; `argus.py NAME EVERY TAPS`
replays a saved boss state with shots; `bs.py CORE` drives a test ROM (`LS_START=fort_yard,12,23,0`) on
snes9x or bsnes; `sheet.py` contact sheets. States are tied to the ROM build, so rebuild and re-run save5.py.
