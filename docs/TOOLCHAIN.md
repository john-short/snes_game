# Toolchain

Everything is Python 3 with PIL (and numpy for synthesis and the rig tool), written for this project.
`tools/build.py` runs the tools in order. Each tool's module docstring is its full
reference: read it before you change the tool, and keep this summary in step.

## Build order (tools/build.py)
font, then the SPC driver (asm, raw at `$0400`), soundbank (instruments + songs + SFX), tilesets, field sprites,
enemy gfx, the Mode 7 data (m7_argus.py), backdrops, title, battle effect sprites, window gradient, lantern sprite, battle party frames, stage art (stage_art.py: bubbles, beam/ease/sky tables, pose stub), field hardware-effect tables (hwfx.py: glow star, swell, aurora colours) and the Codex chart (hwchart.py: Mode 7 chart from m7world's elevation, preview build/hwchart.png),
the data compiler, map authoring (`tools/maps/ch1.py` to `ch5.py`), chest scripts (`mapc --evt`), `start.inc`, scriptc, mapc,
reach check, map renders, and finally the 65816 assembly with the checksum fixed.
Any tool exiting non-zero stops the build.

## Assembler: tools/asm/asm.py (+ cpu65816.py, spc700.py, expr.py)
Multi-pass assembler for the 65C816 and the SPC-700 (`.cpu`).
`asm.py main.asm -o out.sfc [--map lorom|raw] [--base N] [--size 2M] [--sym f] [--list f] [--fix-checksum] [-I dir] [-D N=v]`
- Labels: `name:` global, `@name:` local to the last global, `-`/`+` anonymous (`--`, `++`).
- Size: `.a8 .a16 .i8 .i16 .ai8 .ai16` track M/X for immediates. Macros `A8`, `A16`, `AI16` (macros.inc) set both the CPU and the tracking.
  Force an operand size with `lda.b/.w/.l`.
- Data: `.db .dw .dl .dd .ascii .fill .res .align .incbin "f"[,off[,len]] .include`.
- Structure: `.macro/.endm` (`\a`, `\@`), `.if/.elif/.else/.endif`, `.ifdef`, `.virtual addr ... .endv`
  (RAM layouts), `.struct`, `.assert expr,"msg"`, `.error`, `.warning`, `.print`.
- `.dbank $80` declares the DBR for absolute-address checks.
- **`mvn`/`mvp` operand order is `src,dst`.**
- `--sym` writes JSON (name -> address). The emulator scripts read WRAM vars by name from it.
- Tests: `tests/test_asm_opcodes.py` checks every opcode and mode against `tests/data`; `test_asm_features.py` checks the directives.

## Graphics: tools/gfx.py and tools/art/
- `gfx.py`: indexed images to planar 2/4bpp tiles, palettes (BGR555) and tilemaps (with flip dedupe).
  Rule: **each 8x8 tile uses one 16-colour sub-palette**, and colour 0 is transparent.
- `art/pixel.py`: the `Canvas` (indexed pixels: rect, line, ellipse, blit, outline, flip, noise, `to_image`), colour ramps, value noise, dithering.
- `art/artkit.py`, `art/textures.py`: shared helpers for procedural terrain, lit shapes and props (16x16 canvases with global colour indices `pal*16+slot`).
- `art/tileset.py`: the tileset builder (metatiles, pictures, auto-tile terrains with 45-degree and variant pieces, animations, colour cycles, `unify` for mixed-palette edge tiles), written to `ts_<name>.chr/.pal/.json`.
- `art/stamps.py`: pixel-level terrain stamps (ponds, cliffed islets, soft patches); see PIPELINES.md "Organic shapes".
  The tilesets themselves are `ts_village.py`, `ts_interior.py` and `ts_cave.py` (variants `cave`, `cave_tide`, `cave_deep`), registered in `build_tilesets.py`.
- `art/fieldcast.py` + `sprites.py`: 16x24 field sprites from semantic pixel letters, parametric body specs and a lighting pass (field cast r1); `art/chars.py` is the old kit (old battle party, ts_port).
- `art/battle_party.py`: 48x48 battle frames (11 poses, ~40 px heroes): pose table, battle palettes tinted per backdrop, menu busts; the art comes from `art/battle_rig.py`.
- `art/field_rig.py`: the heroes' 16x24 field frames from the rig; `SHIP` picks rig or fieldcast per hero and facing.
- `art/rig/`: the rig tool (skeleton + IK, 8x cel render, reducers, cleanup, hand-edit files, `edit.py`, 3D head armatures); PIPELINES.md "Rig tool".
- `art/sculpt.py` + `enemy_art.py` + `enemy_gfx.py`: enemy pictures from lit volumetric primitives (archetype:variant).
  `painted.py` holds hand-placed boss pictures.
- `art/backdrops.py` + `art/bdkit.py` + `art/bdscenes.py` (256x224 battle backdrops: painted in true colour, reduced to 3 sub-palettes per 8x8 tile by k-means, tiles deduped with flips and merged down to 639 if needed (none need it now), misfit tiles re-weighted, plus an HDMA sky table and parallax data; `bdkit.finish()` applies the stage rules: floor calming, no sway under the battlers, lines 160-223 mirrored; the old one-palette builders still make the Chapter 5+ backdrops), `title.py`, `wingrad.py` (window gradient HDMA tables, one set per Options window colour in `THEMES`), `font.py` (8x8 font plus VWF widths),
  `battle_obj.py` (effects, digits), `lantern.py`, `clouds.py` (cloud-shadow span profiles, build/clouds.inc; at most 64 lines tall), `wingrad.py`.
- Previews land in `build/` (`*_preview.png`, `maps_png/`). Look at them after every art change.

## Audio: tools/brr.py, tools/audio/
- `brr.py`: BRR encoder and decoder. The decoder is bit-exact (it mirrors the hardware DSP), and the encoder searches every filter and shift against it.
- `audio/synth.py`: every instrument is synthesised from maths. `wave()` builds an attack and a seamless loop in one
  additive pass (detuned components beat for movement; treble pre-emphasis offsets the DSP's Gaussian dulling);
  `oneshot()` makes a decaying pitched sample ring on a cross-faded tail loop (flag `ring`). `pluck()` builds
  harp, guitar and pizz additively (pluck-position harmonics, higher ones decaying faster, body resonances), so
  the fundamental leads and the tail darkens; plucks cap the pre-emphasis at about +4 dB (review r2 M2). Instruments: piano,
  strings, flute, bass, harp, bell, square, choir, brass, organ, kick, snare, hihat, openhat, tom, pizz, timpani,
  reed, guitar, cello, pad, marimba, horn, fiddle, whistle, musicbox, woodblock, shaker, accordion.
  `Instrument(maxlen=)` cuts after decimation (it used to cut before, which halved every one-shot: review C2).
- `audio/mml.py`: the MML compiler (syntax in its docstring: notes, `l q v p @inst k V E w s n [..]n L`, `#def`
  macros, `#echo d fb volL [volR [fir]]`, `#slot battle`, `#sfxvoices`, `#dyn`). It counts ticks and **fails if a song's
  channels have different loop lengths**, if the echo delay overruns the buffer or a song overflows its slot.
- `audio/import_cc0.py CLONE`: copies the CC0 recordings listed in its SOURCES table from a VSCO-2-CE clone into
  `assets/audio/samples/` (trimmed, mono, 32 kHz) and writes SOURCES.md. `audio/recorded.py` turns them into
  instruments (pitch detection, retune to a semitone at a storage rate of 32000 x 2^(-k/12), attack + cross-faded
  whole-period loop or a one-shot with a tail loop) and replaces the synth instrument of the same name;
  `python3 tools/audio/recorded.py` prints each one's detected pitch, rate and BRR size.
- `audio/soundbank.py`: builds `spc_image.bin` (driver + sample directory + instruments + SFX) and the `song_*.bin` files,
  and writes `audio.inc` with `SONG_<NAME>` (1-based, in `assets/audio/songs/order.txt` order; .mml files not listed there are appended in name order, so ids never shift when songs are added) and `SFX_<NAME>`.
- Listen: `python3 tools/emu/emu.py build/lantern.sfc --frames N --wav out.wav` captures the emulator's audio.
- `audio/song_report.py`: renders songs and measures level, peak, brightness (centroid, % above 3 kHz), stereo
  width, holes (`dips`), loudness range (`lra`, under ~3 dB = no dynamics) and hard-step clicks per minute
  (`clk all/big`, drum and bright attacks excluded); `--spec DIR` writes spectrograms, `--audition` renders every instrument at C3-C6
  (attack, ring, centroid per note), `--sfx` renders every SFX with its A-weighted level (exit 1, "INAUDIBLE", when
  that is over 10 dB under its plain RMS: sub-bass a TV or phone can't play). A song with over 2 % of its energy
  above 8 kHz gets a "^ SHRILL" line. soundbank.py adds two dev songs for this,
  `sfxdemo` and `audition` (battle slot; not used by the game). Each song line also gives its integrated loudness
  (LUFS). `--loud` checks the game-wide loudness plan: each song against its band in `audio/loudness.py`, with the
  `#gain` (dB, an .mml directive) that would centre it; exit 1 if any song is outside. After any mix change run
  `song_report.py --loud` and copy the suggested `#gain`. A field song under 1.5 % above 3 kHz, or under a
  700 Hz centroid without 3 % above 3 kHz, gets a "^ DARK" line unless its .mml has a `; dark: why` line.
- `audio/sustain.py`: holds C4, A4, E5, A#5 and D6 for 2 s on every wind, bowed and voice instrument (the generated
  `sustain` dev song, no V) and measures, in the emulator output, the attack (10-90 % of the first peak), tremolo
  (level wobble, dB, and its rate) and pitch wobble (cents, rate). Exit 1 past 1.5 dB, 8 c (10 c for the string
  sections) or, for flute/oboe/horn/strings/cello/choir, an attack under 30 ms, or SHRILL: over 25 % of a held note's energy above 4 kHz (notes over mml.TOP excepted,
  since the compiler refuses them). Run it after any change to a
  recorded instrument or its loop.
- `audio/vibcheck.py [--fix]`: lints every song's `V depth,rate,delay` on winds, bowed and voice against
  LIMITS (flute at most V22,6,30); `--fix` rewrites them to the limits.
- `audio/ranges.py`: for each recorded instrument, the notes the songs play (lowest, p10, median, p90, highest,
  tracking `k` transposes) against the recording's own note; warns past -12/+19 semitones at p10/p90.
- `audio/double_lead.py SONG SRC DST INST VOLSCALE PAN [TRANSPOSE]`: appends channel DST as a copy of SRC played by
  INST (volumes scaled, new pan, optional transpose): the quick way to add a bright doubling of a tune.
- `audio/tuning.py [inst ...]` (also `song_report.py --tune`): renders the generated `tuning` song (every instrument
  C2 G2 ... C6) in the emulator and prints cents per note, pitch drift, inharmonicity and off-harmonic energy; exit 1
  past +-10 cents within two octaves of the sample's pitch, or when a partial off every harmonic is louder than the
  loudest harmonic (stray dB). It then renders the generated `vibrato` song (C4 and C5 held with V30,7) and fails
  when vibrato moves the mean pitch over 3 cents or swings off-centre. Notes are found by onset (the driver tempo
  drifts from the nominal 1.5 s step). Run it after any instrument or driver pitch/vibrato change. `audio/pitch.py` holds
  the harmonic pitch fit it shares with recorded.py; tests/test_tuning.py is the fast offline version.
- `audio/notecheck.py [--tol 4] SONG ...`: per-note tuning check: every distinct (instrument, sounding note) the
  songs play, `k` included, is rendered in the emulator (as a temporary test.mml; restored and the ROM rebuilt
  afterwards) and its pitch fitted like tuning.py; exit 1 past --tol cents. Run it on every new or rewritten song.
- `audio/ambience.py SONG CH KIND [VOL]`: appends an ambience bed (surf, wind or fire) as channel CH, with intro
  rests and a loop as long as the song's.
- `emu/check_battle_audio.py`: field song -> real battle with SFX -> field, from play_ch3's end state; checks the
  field song resumes and writes a WAV and spectrogram.

## Event scripts: tools/scriptc.py
`assets/scripts/*.evt` (plus generated `build/scripts/gen_*.evt`) compile to `build/scripts/scripts.asm`
(`SCR_<name>` ids, `F_<FLAG>` ids, from the bank after the last map). Dialogue strings are stored pair-compressed
(about 44 % smaller; format in FORMATS.md, decoder `TextGetc` in field/script.asm); scriptc prints raw and packed sizes.
- Syntax: `script NAME`, `label:`, one command per line, `#` comments, shell-style quoting.
- Commands and arguments:
  - text and choices: `text "..."`, `ask "..."`, `close`, `choice -> no_label`
  - flags: `setflag F`, `clrflag F`, `if F -> L`, `ifnot F -> L`, `goto L`, `call L`, `ret`
    (`call` only reaches labels in the same script)
  - items and gold: `give ITEM [n]`, `take ITEM [n]`, `ifitem ITEM -> L`, `gold n`, `takegold n`, `ifgold n -> L`
  - movement and maps: `warp map x y dir`, `copytile dx dy sx sy`, `setpos actor x y`
  - battle: `battle FORMATION [canlose]`, `ifresult win|lose|fled -> L`. A `music SONG` right after it (only
    setflag/clrflag lines between) is played on the way back to the field instead of the map's song (after_song)
  - sound: `music SONG`, `sfx NAME`
  - party and services: `join`/`leave member`, `ifparty member -> L`, `learn member ART`, `heal`, `shop SHOP`, `inn price`, `save`
  - actors: `move actor steps...`, `face actor dir`, `show actor`, `hide actor`, `spawn slot SPRITE x y dir`, `speed actor n`, `setleader`, `follow` (re-check field/sight.asm `FollowerTable` now, e.g. right after the flag that starts a follower)
  - `haul GAIN KICK`: hold A to fill a bar (the Argus lever)
  - effects: `wait frames`, `fadeout`, `fadein`, `shake frames`, `flash`, `recalc`, `flood ROW|off`, `drain ROW [speed]`
  - `slide x0 x1 y0 y1 dist speed`: the BG1 picture on cells x0..x1 of rows y0..y1 slides right `dist` px at `speed` px a
    frame (per-line BG1 scroll, HDMA ch1). Other BG1 tiles on those rows are blanked while it runs, so keep the rows
    near it free of other BG1 art (put ground detail in BG2 cells); columns on screen are redrawn after. The map still
    holds the picture: `copytile` ground over it next, and again in the map's init on later visits (Gallow g_init).
  - endings: `gameover`, `ending`
  - `cast osk pell ...` / `uncast`: put those party members beside Mira (first free cell around her, facing her, in
    the first idle actor slot among 1-9, clear of script spawns 10+; nobody who isn't in the party), and hide them again. After a cast, `osk`, `pell` and
    `tamsin` are actor names for any actor operand (`move osk up`, `emote pell question`): script actor `$E0+member`,
    resolved at run time through `cast_slot` (an uncast member resolves to an idle slot, so the op touches nobody).
    A `party` op records the member's slot the same way. Hide them before a `battle` and cast again after it.
    Never `spawn N osk` and `cast osk` in one scene (two Osks, and names that point at the wrong sprite): use
    `party osk 0 X Y DIR` for an exact mark (it records the cast slot like `cast`), then address by name.
    Don't cast for a single line: the portrait already says who speaks, and a one-box pop-in reads as a glitch.
  - staging (one `stage` opcode, field/stage.asm; ARCHITECTURE.md "Cutscene staging"):
    `party MEMBER SLOT X Y DIR` / `party MEMBER SLOT here DIR` (a party member's sprite, only if they're in the party),
    `emote ACTOR excl|question|dots|sweat|anger|music|heart|zzz [FRAMES=60]`,
    `pose ACTOR kneel|sit|lie|armsup|lookup|hurt|bow|surprise|none` (held until the actor moves or turns),
    `pan X Y [SPEED=2]` / `pan player [SPEED]`, `fadewhite [FRAMES=24]`, `whitein [FRAMES=24]`,
    `lightbeam X Y [SPEED=160]` / `lightbeam X Y north|south|east|west` (a still beam) / `lightbeam above ROWS [SPEED]` / `lightbeam off`,
    `vista skerry|gale|mire|lantern|rime|five` (blocks until the set piece ends), `tint sepia|night|off`,
    `boxtop on|off|auto` (auto, the default in scripts: the box goes to the top when it would hide more actors at the bottom of the screen than at the top; Mira counts twice), `ring X Y [AMP=6]`, `sky N [steady|fade|flicker]` / `sky off` (the box is always at the bottom while the sky is up),
    `calm` (no more random fights on this map until it is left: a scene's walk-off, Mira alone after the Rime seal).
- `move` steps: `left`, `up3` (repeat), `face_down`, `aside_left` (go that way, or the opposite way if blocked).
  The actor is `player`, `self` (the NPC that started the script), `follower` (the party's follower, field/sight.asm), or a number. Actors 1, 2... go to the map's npcs (and chests, which are actors too) in order, **but an NPC whose condition fails at map load takes no slot**, so later numbers shift. To keep numbers stable, put conditional NPCs last, or spawn them unconditionally and use show/hide.
- Text: `\p` new box, `\n` new line. `Name: text` at the start of a box shows a gold speaker header.
  If `Name` has a portrait (assets/portraits/faces.txt, packed into build/gfx/faces.json) the box shows it on the left
  and the text wraps 48 px narrower beside it. `Name[expr]: text` picks an expression (`<key>_<expr>.png`); an
  unknown expression fails the build. Narrator boxes (`narr` mode) never show a face.
  Text is wrapped by pixel width with the VWF font, 3 lines per box, and split at sentence ends.
  **The build fails** on a stranded one- or two-word box (ORPHANS) and warns about flags that are tested but never set.
- To add an opcode, add it to `OPS` in scriptc.py, `ScrOps` in field/script.asm, and this list.

## Maps: tools/maps/ and tools/mapc.py
- Maps are authored in Python (`tools/maps/ch1.py` with `mapkit.Map`: rect, path, curve, pic, room, door_of, npc, warp, sign, chest, trigger, init, reach_open),
  which writes `assets/maps/<name>.map` (text format, documented in mapc.py's docstring). Don't hand-edit generated .map files.
- `mapc.py` resolves the legend against the tileset json, auto-tiles terrains, builds a per-map metatile table, RLE-compresses the map,
  and writes `build/maps/maps.asm` and `map_ids.inc` (`MAP_<NAME>`). `mapc --evt` writes the chest scripts.
- `maps/reach.py` fails the build if any warp, trigger, chest (from an adjacent cell), sign or NPC can't be reached.
  `# reach: skip x y` opts a point out; `# reach: open x y` marks cells that a puzzle opens up.
- `maps/render.py` draws every map to `build/maps_png/` exactly as the ROM would.

## Game data: tools/data/
- `gamedata.py` (items, equipment, arts, characters, shops) and `enemies.py` (roster from level curves, enemy arts, formations, encounter groups) are the single source of truth.
- `datac.py` compiles them into `build/data/gamedata.asm` and `data_ids.inc` (table layouts in its docstring and FORMATS.md).
- `balance.py` simulates battles with the ROM's formulas: `--group G --level N --party mira[,osk] [--attack-only]`.
  It assumes full HP at the start of each fight, so it reads easier than real play. Confirm balance with the emulator playthrough.

## Emulator harness: tools/emu/
`stage_test.py OUT MAP X Y SCRIPT [--flags A,B] [--party mira,osk] [--every N] [--max F]` boots a new game, warps to
MAP, sets flags/party and runs one script through the `dbg_script` hook, saving deduped frames to OUT (exit 0 = the
script ended): the fast way to look at a staged scene. `--after A,B` clears flags once the map's init has run (to
replay an init script on its own map). `--lint` checks every frame of the scene for on-screen actors that are too close:
OVERLAP (under 16 px across and 24 px up/down) or TOUCH (side by side with no gap, or one a tile straight below
another; `--strict` adds diagonal neighbours). Pairs that stood still 8+ frames count at once; a pair where one is
walking counts after 6 frames in a row ('walk': walk-ups, arrivals; `--nowalk` skips them). Mira and whoever is
beside her when the script starts (she talked to them from there) are skipped until one moves, except that an
OVERLAP between them counts once a box is up (a talk tile that hides a head: Durrow over Mira, review r9). SOLID: a party
member standing still on a solid metatile (desk, bed, fire ring; read from MAP_BUF/MAP_HI and `mt_attr`). It
prints one line per finding and exits 3. Run it on every scene you restage (staging r6; every frame and TOUCH in
r7; walks and SOLID in r8).
`chain_lint.py tools/emu/play_chN.py [OUTDIR]` runs a chain script with the same OVERLAP rule on every frame where a
box is up (field mode only): `LINT OVERLAP fF map script: actor i (x,y) / actor j (x,y) [sheets]` plus a screenshot in
OUTDIR, exit = the play script's. It sees every cutscene the bot plays, reviewed or not (cutscene review r14). Noise
to ignore by eye: shrine/chest/crate talks, followers (actor 15) and plain NPC talks (Mira beside who she talked to).
Human playtests in the browser (bench page, scenarios, recording analysis/replay): `tools/playtest/`, see PLAYTEST.md.
See WORKFLOW.md. `emu.py` drives libretro cores (snes9x or bsnes, built in `/home/user/ext`) headless from Python.
