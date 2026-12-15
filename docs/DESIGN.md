# LANTERN SEA — Design Document

An original turn-based role-playing game for the Super Nintendo, built from
scratch: own assembler, own audio and graphics tools, own engine, own content.

## 1. Pitch

The Lantern Sea is an archipelago whose tides are kept by the **Deep Clock**, an
ancient machine sleeping under the seabed. Five great lantern towers wind the
Clock, and every keeper's lamp on every island is a link in the chain that carries
their light down to it: one dark lamp weakens the chain, all of them dark at once
cut it. One stormy night every lantern goes dark at once (the Admiralty's "flame
guards" snap shut), the tide stops coming in, and over three nights the sea drains
away, exposing the drowned ruins of the people who built the Clock.

Mira Tolle, a lighthouse keeper's daughter, wakes to find her father gone and the
harbour mud-dry. She sets out across the newly exposed seabed to find him and to
learn why the lights went out.

Tone: warm, melancholy, adventurous. Small-town people, big strange machines.

## 2. Genre & core loop

* Top-down exploration (towns, dungeons, world map of drained seabed and islands).
* Random encounters in dungeons and on the world map; turn-based side-view battles.
* Party of up to 4 active members (all four recruitable characters fight together).
* Progression: levels, equipment (weapon / armour / charm), learned **Arts**
  (skills costing LP, "lantern points"), consumable items, shops, inns.
* Story told through NPC dialogue and scripted events.
* Save in towns and camps (maps with the `save` flag) and at lantern shrines in dungeons (SRAM, 3 slots). The world map itself has no save.

Target length: 8–15 hours for a first playthrough.

## 3. Characters

| Name | Role | Battle style |
|------|------|-------------|
| **Mira Tolle** (17) | Keeper's daughter, protagonist | Sword + Lantern Arts (light/heal) |
| **Osk Varr** (30s) | Wolf-folk salvage diver, gruff, kind | Harpoon, high HP, "Undertow" physical Arts |
| **Pell Quine** (15) | Runaway Academy student | Weak body, elemental Arts (fire/frost/storm) |
| **Tamsin Hale** (28) | Admiralty officer who defects | Fast, flintlock + support Arts (buff/debuff) |

Antagonist: **Admiral Corvane**, who believes the Deep Clock is slowly devouring the
world's starlight and has darkened the lanterns to starve it. He is half right: the
Clock is failing, and its keeper-intelligence, **the Warden**, has begun drawing on
living light to sustain itself. Corvane's plan would stop the Clock, and with it
every tide and season forever.

**Osk and the Varrin.** Osk is one of the Varrin, the wolf-folk of the outer
reefs: grey fur gone silver at the muzzle, one notched ear, amber eyes, a thick
tail he wraps in a tarred oilskin sleeve when he dives. The Varrin live on stilt
villages over the reef shallows and dive the wrecks for a living; they can hold
their breath for minutes and smell weather a day out. Port Gallow folk hire them
and don't trust them. With the sea gone, the Varrin reef-towns stand on dry
coral, and Osk's clan has gone inland looking for work or blame. He joins Mira to
get his partner Teo out of the Halvard; he stays because the crates in her hold
carry the same fouled-anchor stamp as the cargo his clan was paid to row out
to the Abbey a month ago and keep quiet about (he admits it in the crypt). His arc: from "not my sea, not my
problem" to standing in front of his own elders and telling the truth about
that salvage. In battle his ears flatten when he's hurt and his tail lashes on
a critical hit. (Fur, ears, tail, muzzle and digitigrade legs must read in every
form: field sprite, 48x48 battle frames and menu portrait.)

Supporting cast: Hob Tolle (Mira's father), Aunt Rhee (innkeeper, Brindle),
Archivist Solenne (Veil Academy), Captain Durrow (Port Gallow), the Tidewives
(a cult that welcomes the drying sea), Liss Tolle (Mira's mother, keeper of the
Rime Light, lost on the ice when Mira was six; her name is on Brindle's memorial
stone and Mira wears her lantern pin).

**Arcs.** Each lead has a want, a flaw the plot tests and a payoff, scheduled
chapter by chapter in [PLAN_CH5-8.md](PLAN_CH5-8.md) 3.2. In Ch1-4 (as built):
- *Mira* wants to be a keeper; Hob has kept her out of the lamp room all her life
  ("Don't follow"). She knows the tune of the Keeper's Song but not the words. She
  tells Durrow she is "the keeper now", half-hums the song at the Halvard's lamp and
  runs out of words, decides to ring the bells against "No one rings!", learns a verse
  from the dying Abbess and promises to carry her apology to Hob, sets "a light given"
  against the Warden's "light taken" at the Codex, and gets Hob's letter from Solenne's
  own hands. Flaw: she holds on and goes alone. Payoff (Ch8): she gives her light.
- *Osk* has "not my sea" and "I didn't ask"; the Varrin chart on the Mawline cairn
  ("Who sold a keeper our road?"), Bessa's question ("Don't like not knowing") and the
  crypt ("My elders took that coin") point him at his elders (Hask, Ch6).
- *Pell* "just watched" Hob taken; he says so twice (the inn, the Lost Works).
- *Tamsin* is the unnamed lieutenant: the inspector in Hob's logbook, the officer at
  the Gallow notice board who flinches at "Brindle", Corvane's aide in Durrow's office,
  and the officer on the Academy steps who wouldn't look at Hob (Pell).
- *Corvane* appears once (Durrow's office, Ch2): sad, polite, sure; he knows Liss's pin
  and tells Durrow to count the stars.

**Who capped the lamps (canon).** Admiralty lamp inspectors visited every keeper in
the week of the blue flame and fitted "flame guards": Clockwright snuffers out of the
crates stored in the abbey's crypt. They close by themselves when the chain goes slack.
On night 0 Corvane's marines lifted the shards from the five great towers at one hour,
and every guard on the sea snapped shut at once. The "thousand" left in the crypt are
the spares, to cap any light that is lit again. The day ledger is in CONTENT.md.

## 4. Story outline (chapters)

1. **Brindle Isle** — Tutorial. The light dies, Father is gone. Explore the village,
   then Gull Cave behind the lighthouse (first dungeon). Find Father's journal: he
   went to the Sunken Abbey.
2. **The Dry Flats & Port Gallow** — Cross the exposed seabed (world map). Port
   Gallow is in chaos, ships beached. Meet Osk, who knows the way to the Abbey.
3. **Sunken Abbey** — Dungeon. Tidewife cultists. Boss: the Abbess's Bellwraith.
   (That the lamps were snuffed on purpose is already in Hob's journal in Ch1.) Learn
   how: the Abbess signed for the snuffers and the guard shut her altar lamp; Osk
   rowed the crates; Mira rings the bells against everyone's word.
4. **Veil Academy** — Island city of scholars. Pell joins after the party helps
   him escape the Proctors. Archive Tower dungeon reveals the Deep Clock's story.
5. **Fort Corvane** — Infiltrate the Admiralty fortress. Tamsin, disillusioned,
   frees the party. Father is held here; he escapes with the party but is wounded.
   Corvane's plan is revealed.
6. **The Five Towers** — Relight the lantern towers across the drained sea (Ember
   Reef, Frost Spire, Gale Rock, Mire Light, Glass Tower). Each is a themed dungeon
   with a boss. The order is partly open.
7. **The Seabed Gate** — With the towers relit, the Gate under Brindle opens.
   Corvane confronts the party; after the battle he understands the Warden is the
   true danger and sacrifices his flagship's light to open the way.
8. **The Deep Clock** — Final dungeon. The Warden. Ending: Mira chooses to become
   the new keeper's light for one night so the Clock can reset; the tide returns.
   Epilogue across all towns.

## 4b. Tower puzzles (Chapter 6, tier 1)

Each tower floor's puzzle is a small state machine the player can always undo (every wheel and lever turns
back; leaving and re-entering keeps the state). The rules are modelled in tools/data/tower_puzzles.py and
tests/test_tower_puzzles.py checks each is solvable with no dead end. The bar is the Rime Light's ice sheet
and mirror floor: order and state must matter, and the state must be visible on the floor.

- **Skerry 1** (skerry_1): one wheel stops the lava channel across the hall. Teaches that wheels move lava,
  and that it goes somewhere (up).
- **Skerry 2, the switch-back** (skerry_2): the lava runs in the west channel (in front of the stair) or the
  east one; wheel A in the middle swaps it. A steam vent fires up the stair; wheel B, out past the east
  channel, shuts it. Solution: cross the cold east channel, turn B, come back, turn A, take the stair. Turn A
  first and the east channel is hot, B out of reach: turn A back.
- **Skerry 3, the three jets** (skerry_3): three jets across the top step, one pipe and one wheel each; the
  stair opens when all three are shut. Every turn also sends the heat into the seam crossing the hall (hot,
  cold, hot...). The west wheel is north of the seam, the middle and east wheels south by the door, and the
  shrine lamp north. Solution: both south wheels (seam hot, then cold), cross, the west wheel last.
- **Gale 1, the wind hall** (gale_1): two draughts cross a square hall (upper rows 13-14, lower 15-17), each
  blowing east or west by its own vane; both start west. A step into a draught slides you with it to the next
  lashed cask, the lever pillar or the wall: you can't walk against it, and you climb by stepping from one
  draught into the next at the column where you stopped. The lower vane's lever stands by the east wall, the
  upper vane's on an iron pillar in the upper draught. Solution (4 throws): lower east; ride up the east side;
  the upper draught drops you by the pillar's east face: upper east; ride down; lower west; ride up the west
  side to the pillar's west face: upper west; step up to the stair. The upper draught is a shaded lane with an iron gutter
  along its foot; its lever has a blue grip, the lower one a white grip (play review r3). Skerry 3's wheels pan
  the camera up to the top step to show each jet change; Skerry 2's stair steam is a tall plume with a line
  when you walk up to it. The chest nook is at the upper draught's
  east end (upper east).

## 5. Cartridge configuration

* **LoROM + FastROM** (map mode `$30`), 3.58 MHz ROM access.
* **4 MB ROM** (32 Mbit, 128 banks of 32 KB, `$80-$FF`), header size byte `$0C` (grew from 2 MB for the painted battle backdrops).
* **8 KB battery-backed SRAM** (`$70:0000`), type `$02` (ROM+RAM+battery).
* NTSC, region code `$01`.
* No co-processor: the game doesn't need one, and staying on the base hardware keeps
  the toolchain and emulator setup simple.

## 6. Technical design

### Video
* Mode 1: BG1 and BG2 4bpp (field: ground / overlay; battle: enemies / backdrop),
  BG3 2bpp (text boxes, menus, HUD) with high priority.
* Sprites 4bpp, 8x8/16x16 small/large (field) and 16x16/32x32 (battle).
* Field maps built from 16x16 metatiles. Maps up to 128x128 metatiles. Scrolling
  streams one row/column of tilemap into VRAM per frame through a DMA queue.
* NMI handler: OAM DMA, queued VRAM/CGRAM DMA transfers, scroll registers.

### Engine layout (65816 assembly)
* `boot` — reset, hardware init, clear memory, FastROM switch.
* `nmi` / `dma queue` — vblank transfers.
* `input` — joypad auto-read, pressed/held/repeat.
* `field` — map loading, scrolling, player/NPC actors, collision, triggers.
* `script` — event bytecode interpreter (dialogue, flags, movement, battles, shops).
* `text` — window drawing, 8x8 font, dictionary-compressed strings.
* `menu` — party status, items, equipment, Arts, save/load.
* `battle` — formations, turn order, actions, damage, AI, rewards, level-ups.
* `audio` — 65816-side upload of SPC program and song data, command ports.
* `save` — SRAM slots with checksums.

### Audio (SPC-700)
* Custom sound driver written in SPC-700 assembly: 8 voices. Songs may use all 8;
  each song lends two voices to sound effects, which hand them back mid-note. Two
  songs stay resident so the field song resumes after a battle. Sequence format
  with notes, rests, instruments, volume and pitch slides, pan, vibrato, noise,
  loops, tempo; echo with FIR presets.
* Instruments are synthesized in Python (additive, FM-like and noise techniques),
  rendered to WAV, then encoded by my BRR encoder.
* Songs are written in an MML-like text format and compiled by my tool.

### Toolchain (written for this project, Python 3)
* `tools/asm` — multi-pass assembler for 65816 and SPC-700 (labels, local labels,
  expressions, macros, includes, incbin, banks, size-tracking directives).
* `tools/brr.py` — WAV/PCM to BRR encoder with filter search and loop support.
* `tools/gfx.py` — PNG to 2/4/8bpp tiles + palettes, dedup with flips, tilemaps.
* `tools/audio/` — synth instruments, `mml.py` music compiler, soundbank, song_report (render + measure).
* `tools/scriptc.py` — event script and dialogue compiler.
* `tools/mapc.py` — map compiler (maps are generated by `tools/maps/ch*.py`).
* `tools/art/` — pixel art authored as text grids plus procedural generators.
* `tools/emu/` — headless emulator harness (libretro core driven from Python):
  run N frames, scripted input, screenshots, memory dumps. Used by tests.

### Emulator for testing
Snes9x (libretro core) driven headlessly from Python via ctypes. bsnes (libretro)
is kept as a second, cycle-accurate reference for timing-sensitive checks.

## 6c. Hardware showcase (signature effects, tied to story moments)
The spotlight in dark rooms is only a baseline. Each chapter gets at least one
effect that does something the player remembers, and each one carries a story
beat. Status and progress are tracked in STATUS.md ("Hardware showcase").

| # | Moment | Technique | Chapter |
|---|---|---|---|
| 1 | **The crypt drains.** The flooded crypt is drawn with a real water line: below a scanline, BG colour math tints everything sea-green and the rows ripple. Each correct bell lowers the line; the last one drains it on screen. | HDMA: per-line BG1/BG2 H-scroll (ripple) + fixed-colour/CGWSEL split at the water line, line moved per frame | 3 (revision) |
| 2 | **The bells toll.** A ring sends a shock ring out across the belfry: a band of per-line distortion that widens from the bell, with a brightness pulse. | HDMA H-scroll table rebuilt each frame from a ring radius | 3 (revision) |
| 3 | **Heat over the flats.** Flats battles get a sky gradient and heat haze that wobbles more toward the horizon. | HDMA fixed-colour gradient (COLDATA) + per-line BG2 H-scroll | 2 (revision) |
| 3c | **Light through the breach.** In the nave a shaft of light leans down from the hole the sea tore in the east aisle; the party lights up walking through it. Done. | HDMA ch3 window 1 per line (a leaning band), colour-math add inside it (map flag `shaft`) | 3 (revision) |
| 3b | **Cloud shadows on the dry sea.** Soft cloud shadows drift east across the Dry Flats and the pilgrim road; the party walks in and out of them. Done. | HDMA ch3 mode 4 writes both windows (WH0-WH3) every line from a table rebuilt each frame; small subtractive colour math only inside the windows | 2, 4 (revision) |
| 4 | **The drowned walk.** Pilgrim Shades and the road fog are half-transparent; fog drifts on BG3 at its own speed. | Colour math on OBJ palettes 4-7, BG3 parallax with subtract | 4 (revision) |
| 5 | **The lighthouse beam.** The beam sweeps the screen as a true wedge of light (title, Brindle's relighting, each tower relit in Ch6). | HDMA window table computed per frame from the beam angle + additive colour math | 1, 6, 8 |
| 6 | **Battle entry.** Mosaic plus a spiral/shatter wipe instead of a plain fade. | Mosaic + HDMA windows | all |
| 7 | **Fort Corvane's great lens.** Boss: a rotating, zooming lighthouse lens turret. | Mode 7 rotation/scale on the boss, sprites for the party | 5 |
| 8 | **Sailing the dry sea.** A sand-yacht crosses a Mode 7 perspective world map of the drained Lantern Sea between the five towers. At the ending the same map floods: the water rises across it. | Mode 7 with per-line matrix HDMA (perspective), palette animation | 6, 8 |
| 9 | **The Deep Clock.** The Warden fight stands on the clock face; the floor turns as the hands move and the camera pulls back. | Mode 7 rotation + scale, HDMA horizon fade | 8 |
| 10 | **Big bosses that move.** Bosses built from BG + many sprites so parts lunge and separate (the Warden's arms, Corvane's flagship). | OAM tricks, priority rotation | 5-8 |
| 11 | **The Mire fog.** The Mire Light's boardwalks vanish in rolling fog banks; only Mira's lantern shows the planks, wisps glow through the fog, and each marker lamp the party lights thins it (thick, thin, clear). | HDMA ch2 COLDATA per 2 lines (moving banks) + ch3 lantern windows + colour-window ADD; OBJ palettes 0-3 untouched | 6 (engine done) |
| 13 | **Caustic light on the Drowned Stair.** Under the held sea the morning comes down through the glass in shaking ropes of light that drift over the floor. | Map flag `caustic`: the cloud windows (HDMA ch3) ADD sea-green, each row's edges wobbling with a moving triangle wave | 7 (first pass) |
| 12 | **The Veil Lantern's beams.** Light from the lamp runs across the marble floors as true beams; turning a brass mirror swings the beam, prisms split it, and a lit receiver opens the next door. | HDMA ch3 two-window table per mirror state (BeamMaps) + colour-math ADD; `relight` op swaps the set | 6 (first pass) |

Rules: each effect is tested in bsnes (accuracy) as well as snes9x, documented in
ARCHITECTURE.md (registers, RAM, HDMA channels) the same commit, and has a
fallback that still reads if a channel is busy. HDMA channels (ARCHITECTURE.md): 0 general DMA,
3 the light window, 4-7 the window colour gradient; 1-2 are free for these, and
the gradient can be squeezed to fewer channels when an effect needs more.
ROM: grow to 4 MB LoROM whenever art, Mode 7 maps or text need it (allowed).

## 6b. Credits (hard rule)

The credits roll and any title or brand screen say plainly that the game is
AI-generated, and credit Claude (Anthropic) first: design, story, programming,
tools, art, music (composition and arrangement) and sound were all made by
Claude. Since Dec 13 some instruments are CC0 recordings (VS Chamber Orchestra:
Community Edition, `assets/audio/samples/SOURCES.md`); the owner chose to allow
them and to say so, so the game no longer claims to be *entirely* AI-generated.
The title screen says "AI-made by Claude (Anthropic)" and "Instruments: VSCO 2
CE (CC0)" under the menu (src/menu/title.asm); the credits roll, when it is
written, carries "Instrument recordings: VS Chamber Orchestra Community Edition
(CC0), https://vis.versilstudios.net/vsco-community.html". No human is named anywhere in the ROM, the credits or
the docs as an author or commissioner.

## 7. Milestones

1. Design doc (this).
2. Toolchain + unit tests: assembler (both CPUs), BRR, gfx; headless emulator harness.
3. Boot to a coloured screen, text on screen, input test.
4. Sound driver plays a tone, then a song.
5. Field engine: scrolling map, player walks, collisions, NPCs, dialogue.
6. Script VM, warps, flags; Brindle Isle playable.
7. Battle system; Gull Cave playable with a boss. Menus, items, save.
8. Content chapters 2–5.
9. Content chapters 6–8, ending.
10. Balancing, polish, full automated playthrough test.
