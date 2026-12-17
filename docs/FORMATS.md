# Data formats

Everything is little-endian. A pointer is 3 bytes (`.dl`) unless it says "word".
The generator named in each heading is the source of truth: change it and the 65816 reader together, then update this file.

## Map header (tools/mapc.py, src/field/map.asm `MH_*`)
```
+0 width  +1 height (metatiles)  +2 tileset id  +3 music (SONG_*)  +4 encounter group  +5 flags
+6 cells ptr  +9 NPC list ptr  +12 warp list ptr  +15 trigger list ptr  +18 sign list ptr
+21 init script id (word)  +23 metatile block ptr  +26 unused (0)  +29 metatile count (word)  +31 flags high byte
```
- Flags: `encall 1` (encounters on every tile), `save 2` (menu save allowed), `dark 4`, `night 8`, `clouds 16` (drifting cloud shadows on a lit map, field/light.asm), `shaft 32` (a static light shaft on a lit map: window 1 per line from HDMA ch3, colour-math add; constants SHAFT_* in field/light.asm, now unused: the nave shaft moved to tools/art/shafts.py), `beam 64` (the sweeping searchlight, field/beam.asm, HDMA ch1 window; off once `ARGUS_BEATEN`; the fort yard), `fog 128` (the Mire Light: Mira's lantern circles with rolling fog banks around them, thick/thin/clear by the map's unlit marker lamps in `FOG` of tools/art/fog.py; field/light.asm @fog), `storm 256` (rain sprites and lightning flashes, field/storm.asm; Gale Rock), `aurora 1024` (polar light curtains, field/hwfx.asm; rime_isle), `caustic 512` (with `clouds`: instead of the cloud plates it draws its own set of 24 thin ripples, `CausticSet`/`CausticLen` from shafts.py `CAUSTIC`, drifting like the clouds and ADDing a sea-green light, `CAUSTIC_R/G/B`; CloudBuild wobbles each 2-line row -4..+3 px with a moving triangle wave; the Drowned Stair), `encrare 2048` (half as many random fights: EncResetCounter doubles the step count; the Deep Clock gears), `early 4096` (no random fights once `CH6_END` is set: CheckEncounter; Gull Cave 1-3 and the den, which Chapter 7 walks back through at L40), `dim 8192` (with `dark`: no black mask past the lantern, everything outside the inner circle is only darkened by `LIGHT_DIM`, so walls read; between the inner and outer circles the full light reaches out on odd lines, a 50% line-dither falloff; Gull Cave 2-3). Flags 256 and up live in the header's high flags byte at +31; the loader puts it in the high byte of `map_flags`.
- Cells (`LoadMapCells`): one LZR stream ("Battle art (LZR)" below, the sequences only: no chunk list) of w*h low bytes
  then w*h high bytes of each cell's metatile index. `LzrDecodeRam` writes it to `MAP_BUF` (`$7F0000`), then an MVN moves
  the high plane to `MAP_HI`. Before Dec 15 this was a byte RLE.
- Metatile block (`LoadMapMetatiles`): one LZR stream of the attribute bytes padded to 512 (one per metatile), then 8
  words per metatile (BG2 TL TR BL BR, then BG1 TL TR BL BR, as tilemap entries), decoded straight into `mt_attr` +
  `mt_tiles` (`$7E4000`, contiguous). Maps with the very same block (epilogue copies, painted towns) point at one stream.
- `LzrDecodeRam` (field/map.asm): stream at `ptr0`, WRAM bank in `t3`, start address in Y, end address in `t2`; MVN
  through an 8-byte stub at `$7FFFF8` (LzrUpload's is at `$7FFFF0`), so decoded data must stay below `$7FFFF0` in `$7F`.
  mapc checks every stream round-trips; map load is about 0.4 frames faster than the RLE + byte-copy it replaced.
- NPC list: a count byte, then 9 bytes each: x, y, sprite, dir, move type (0 still, 1 wander, 2 pace_h, 3 pace_v, 4 face, 6 swing (a Deep Clock pendulum); bit 7 = watch: a sight cone, mapc `pace_h+watch`), condition (word), script (word).
  Chests are appended as NPCs with move type 5. A chest's flag means "opened", and chests always spawn.
- Condition word: 0 = always; otherwise a flag id, with the high bit meaning "unless" (see `CheckCondition`).
- Warps (7 bytes): x, y, map (word), dest x, dest y, dir. Triggers (6): x, y, condition (word), script (word). Signs (4): x, y, script (word).
- `MapTable` (bank `$B0`) holds a 3-byte pointer per map id (a map whose metatile + attribute table is identical to an earlier map's has no table of its own: its header's `mt`/`attr` long pointers name the earlier map's labels, which may be in another bank), and `MapNameTable` a word pointer to each zero-terminated name.

## Tileset (tools/art/tileset.py, build_tilesets.py)
- `ts_<name>.json`: `metatiles {name: [lower4, upper4, attr]}`, `terrains {name: {case: [TL,TR,BL,BR]}, attr}`, plus animations and cycles.
- `TilesetTable` entry (8 bytes): chr ptr, chr length (word), palette ptr. Tile animations live in `TsAnim_<tileset>`.
- `TsVoidTable`: 4 bytes per tileset id, CGRAM indices of its void colours (`ts.void`), 0 = unused. field/light.asm blacks them on dark maps.

## Event script bytecode (tools/scriptc.py, src/field/script.asm)
- `ScriptTable` at the start of the bank after the last map (`$B98000` now): a 3-byte pointer per script id (id 0 = none). Each script is a series of opcode bytes and arguments, ended by 0.
- Arguments: flag = word, label = word (same bank), string = 3-byte pointer, item/member/actor = byte (actor 0 player, 1-15 slot, `$FE` self, `$FD` follower), warp = map word + x, y, dir bytes.
- Each text/ask string operand is followed by a label `ScrT_n` in the listing; scriptc writes `build/scripts/text_ops.json` = {`ScrT_n`: [words, boxes]} for the reading-time measure (tools/emu/playkit.py `Reading`).
  A `move` list ends with `$FF`: a step is `0-3` (dir), `$10+dir` (face), or `$20+dir` (aside).
- `call X`: if X is a label in the same script, a real call (`ret` returns). If X is another script, the compiler
  inlines that script there (its labels renamed, its `ret` turned into a jump past the copy, its `end` kept), so
  shared scenes and the generated `tw_<room>_<alt>` / `w6_sail_<place>` scripts can be called from anywhere.
  An inlined script may not use a local `call` itself.
- `revive` (no arguments): knocked-out members come back at 5/16 of max HP with no status; everyone else is left
  as they are (`PartyReviveSome`; Ch8 uses it between the Warden's arms and face, where `heal` would undo phase 1).
- `checkpoint` (no arguments): "Try Again" after a game over restarts on the player's current cell with the
  state as it is now (`CheckpointHere`), not at the map's entrance. Use it after a lever or puzzle that changes
  the map (g_sluice), so a loss doesn't undo it.
- `relight` (no arguments): re-run `LightRestore`, so a lit map's light set is looked up again (the Veil Lantern
  turns a mirror flag, then `relight` swaps the beam set: `BeamMaps` below).
- Spill banks: past `$BF`, scripts and strings continue in `SPILL_BANKS` (`$89`, `$FF`, then `$FE`; scriptc `nxt()`).
  Unused since strings are pair-compressed (they end in `$BD` now).
- `stage SUB args`: opcode `stage` + sub-op byte + byte arguments (src/field/stage.asm `StageOps`):
  0 party member slot x y dir (x 255 = the player's cell, x 253 = the first free cell around her (a tile clear of everyone first), x 254 = rel: y = (dx+8) | (dy+8) << 4 from her cell; slot 0 = the
  member's cast slot if still up, else the first idle slot among 1-9, else the highest idle slot; dir 4 = face the player), 1 emote actor kind frames, 2 pose actor kind (255 none),
  3 pan x y speed (x 255 = back to the player), 4 fadewhite frames, 5 whitein frames, 6 lightbeam x y speed (speed 240-243: a still beam pointing east, south, west, north; a still beam is "the full lamp", `st_lb_on` 2, added at LB_FULL (about twice the turning beam) on maps without night colour math)
  (x 255 off, x 254 = above the player: rows, speed), 7 vista id (skerry gale mire lantern rime five),
  8 tint 0 off / 1 sepia / 2 night / 3-6 warm1-4 (full add of a warm colour on BG1 BG2 backdrop, art r10/r11), 9 boxtop 0 auto / 1 top / 2 bottom (`text_mode`), 10 ring x y amp, 11 sky count mode (count 0 = off, at most 7; mode 0 steady, 1 fade (the last star goes after 96 frames), 2 flicker), 12 calm (no args: clears `enc_table`);
  hwfx.asm: 13 glow x y r kind (x, y map px / 4; kind 0 off, 1 warm, 2 cold, 3 die), 14 swell row amp (row map px / 4;
  amp 0 off), 15 letterbox h (0 off), 16 aurora 0/1, 17 memory 0/1, 18 chart cmd (0 out, 1 in, 2 towers, 3 chain, 4 dark),
  19 walk actor steps... $FF (the `move` step bytes; at most 11), 20 walkwait (no args), 21 autoface 0 on / 1 off, 22 standoff (no args: when the triggering actor `scr_actor` is a tile straight above or below the player, she steps one tile left, else right, else back away from it, and turns back toward it; otherwise nothing), 23 nudge actor dy (signed byte: the sprite moves dy px, its tile stays; nudge back before it moves), 24 nudgex actor dx (the same sideways)
  (turn-to-speaker, ARCHITECTURE "Turn-to-speaker"; reset when a script ends).
- Actor operands `$E0-$E3`: party member 0-3's `cast` sprite (`cast_slot`, ScrActor).
- `warp world X Y dir`: sail away on the Mode 7 world map from plane cell (X, Y) (map id `MAP_WORLD` = `$00FF`).
- `rise ROW RATE` (after `flood ROW0`): the flood surface rises in the background to map row ROW, one pixel every
  RATE frames (`RiseTick`, water.asm, from FieldFrame; RATE + 128 also ticks it from ScriptFrame, so the tide keeps
  rising under `text`/`wait` in a cutscene: ep_night uses `rise 6 130`); the map gets no random fights while it rises (enc_table
  cleared). `ifwet ROW -> label`: jump if the water has reached the middle of that row (Interlude A's caches).
- Strings are latin-1 and zero-terminated. `\x0e F Name \x0f` at the start of a box is the speaker header; the compiler emits box and line breaks as control bytes (`$0A` line, `$0C` box).
  `F` is the **face byte**: `$80 + face id` shows that portrait (build/gfx/faces.inc, FaceTable in bank `$F7`), `$FF`
  shows none. It is always raw: `compress` tokenises it as `byte + $100` so it is never paired, and `decompress` /
  `TextGetc` copy the byte after `$0E` unchanged. Never read it as a character.
- Field sprite sheets (sprites.asm): `SpriteSheetTable` has 4 bytes a sheet (24-bit address of frame 0, palette
  id); a frame is 192 bytes (16x24, 3 rows of 2 4bpp tiles) at `base + frame*192`. Frames 0-8 are down, up and left
  (idle, step 1, step 2); posed sheets add frames 9-16 (emotes.py `POSES`); then fieldcast sheets add 3 relit
  right-facing frames (idle, step 1, step 2). `PoseFrame` follows the table: 8 bytes a sheet, the frame for each pose
  or `$FF`; then `RightFrame`: 1 byte a sheet, the first right-facing frame, or `$FF` = mirror the left frames
  (custom sheets: the hound, props). Actors facing right use it (ActorSetFrame) and are drawn without H-flip;
  a held pose is still mirrored. Then `KneelDirFrame`: 2 bytes a sheet, the kneel's up frame and side frame (appended
  after the right-facing frames; emotes.py `KNEEL_FACING_SHEETS`, the party only), or `$FF`.
- Portraits (bank `$F7`, tools/art/portraits.py): `FacePals` (32 bytes per distinct palette), then `FaceTable`: per
  face `FACE_REC` = 74 bytes, one word palette offset and 36 words of absolute tile addresses (6 rows of 6 tiles,
  row-major) into `FaceTiles`, a deduped pool of 4bpp tiles. Faces that no longer fit `$F7` keep their tiles in
  `FaceTiles2` (bank `$ED`, its own deduped pool); bit 15 of the palette word says so (FaceShow masks it off and picks
  the DMA source bank from it). Source art: `assets/portraits/<key>[_<expr>].png` +
  `faces.txt`.
- Strings are stored **pair-compressed** (scriptc `compress`, Re-Pair / multi-level DTE). `TextDict` (512 bytes, at
  `$xx8000` of the first string bank, before `Str_0`) holds two bytes per byte value: left and right symbol, or `0, 0`
  for a literal. Codes are `$80-$FF` and the unused controls `$01-$09 $0B $0D $10-$1F`; a symbol may be a code again
  (nesting at most `MAX_DEPTH` = 12). `$00 $0C $0E $0F` are never paired, so they are always raw in the stream;
  `$0A` may be. field/script.asm `TextGetc` expands codes (left symbol first, right symbols waiting on `text_dstk`,
  16 bytes). The dictionary is rebuilt from all strings each build; the compiler round-trips every string through
  `decompress` (the Python mirror of TextGetc) and fails on a mismatch. Text was 161,102 bytes raw, 89,649 packed
  (Dec 14, Ch1-6 with Interlude A: 71,453 saved).

## Save files (src/menu/menu_save.asm)
- SRAM `$70:0000`, 3 files x `$800` bytes. Each file is `"LNSA"`, checksum (word), ~checksum (word), then a copy of `save_start..save_end`.
  At `$7C0` in each file (outside the checksum, written on every save, read only by the file screen): `"LV"`, format
  version (byte, 1), chapter (byte, 1-8), `SAVE_STAMP` (word: crc of the flag numbers and map ids, from scriptc),
  then the location name (zero-terminated, at most 31 bytes). A file without it is shown as "Older save" with this
  build's name for its map id; a stamp that differs shows "Older build" (its flags and map ids may mean other things).
  At `$6FC` (outside the checksum, written on every save): `"KN"`, 2 spare bytes, then `KNOWN` (128 bytes, one per
  enemy id: bits 0-5 = light fire frost storm water dark have hit that kind of foe, bit 6 = plain Fight has). A file
  without `"KN"` loads with nothing known.
- Options at `$70:1800` (menu/menu_opts.asm `CFG_SRAM`; not in any file, so they hold for every file and the title):
  `"LSCF"`, the `cfg_msg..cfg_end` bytes (ram.inc `$0128`: message speed 0-3, battle speed 0-2, sound 0 stereo /
  1 mono, window colour = wingrad.py `THEMES` index), then (sum of those bytes) ^ `$A5`. A bad magic, checksum or
  out-of-range value loads the defaults (fast text, normal battle, stereo, blue). Adding an option: append a byte
  in ram.inc, a row in `OptLabels/OptChoices/OptCounts/OptHelp`, a range check in `CfgLoad`; old SRAM still loads.
- The save block's layout is in ram.inc/game.inc (`flags` 128 bytes = 1024 flags, `gold` 4, `play_frames` 4, `party` 4,
  `inventory` 256 counts, `save_map/x/y/dir`, `chars` 4 x 64). **Any change to the save block breaks old saves.** Bump the magic if you change it.

## Game database (tools/data/datac.py)
`CharInitTable`, `CharStatTable` ([char][level] 8 words), `XpTable`, `ItemTable` (256 x 8), `ItemNames` (16 bytes each),
`ArtTable` (8 bytes), `ArtNames`, `EnemyTable` (32 bytes, offsets `ENEMY_*` in battle.inc), `EnemyNames`,
`EnemyTable` flags byte (+23): 1 boss, 2 undead (a heal burns it; on the ally cursor Left jumps to the foes while a living undead one is out, bt_menu.asm `BtUndeadFoe`), 4 beast (attack plays SFX_CLAW; `BEAST_ARTS` in enemies.py), 8 blade (attack plays SFX_SLASH, else THUD; `BLADE_ARTS`).
`FormationTable` (16 bytes: count, flags (1 = boss, 2 = Mode 7, 4 = the Mode 7 picture is the Warden's clock face, not the Argus), song (0 = battle or boss by the flag, else a SONG_* id from `F(..., song=)`), rule, 4 x enemy/x/y; rule bits from `F(win=, stop=, sing=, quiet=, lamp=)`: 0-2 win when that many enemies are down, 8 stop (won when the first enemy is at a quarter HP), 16 sing (Mira's only command is Sing, won at verse 4; the enemies don't act), 32 quiet (no victory screen), 128 lamp (once, when the first enemy falls to half HP: it becomes weak to light and gains +25% attack, with two message lines; BtCheckEnd sets runtime bit `RULE_LIT` $100 in `bt_rule`); battle.inc `RULE_*`), `EnemyLastLine` (a word pointer per enemy, 0 = none: the line BtSay shows when a boss dies, from `E(..., last=)`, two lines of up to 42 characters), `EncGroupTable`.
The codes for kinds, targets, elements and statuses are listed in datac.py's docstring.

## Field sprites (tools/art/sprites.py)
- A sheet is 9 frames of 16x24 4bpp (192 bytes each): 0-2 down, 3-5 up, 6-8 left, then poses (9-16, if any) and
  3 relit right-facing frames (`RightFrame`; sheets without them are mirrored from the left frames).
- `SpriteSheetTable` and `SPR_<NAME>` ids. Sprite palettes: 17 ids (sprites.py PALETTES). Ids 0-3 are the heroes (Mira, Osk, Pell, Tamsin).
- Pixel slots: 1 outline, 2 skin, 3 skin shade, 4 hair, 5 hair shade, 6 clothes, 7 clothes shade, 8 pants, 9 pants shade,
  10 eye, 11 boots, 12 white, 13 accent, 14 accent shade, 15 hair highlight. Battle frames use the same slots.

## Battle party frames (tools/art/battle_party.py, art from battle_rig.py)
48x48 4bpp, 1152 bytes per frame (6 rows of 6 tiles, row-major), 11 poses per hero (`BP_NPOSES`), one block per
hero at `BattlePartyPtr[id]` (4 bytes each, `HEROES` order Mira, Osk, Pell, Tamsin):
0 idle, 1 ready, 2 wind-up, 3 strike, 4 cast, 5 hurt, 6 KO, 7 victory, 8 guard, 9 weak, 10 idle breath.
- Feet on frame row 46, body centre column 24; drawn at (b_x - 24, b_y - 23).
- `BattlePartyMask`: one word per hero x pose, bit n = 16x16 cell n (row-major 3x3) is not empty (BtDrawMember skips empty cells).
- Battle palettes (`BATTLE_PAL`, own 15 colours, not the field sheet's), same slots for every hero: 1 ink, 2-4 skin
  (Osk: muzzle/chest), 5-7 hair (Osk: fur), 8-10 coat, 11-12 trousers, 13-14 accent, 15 highlight/steel.
- `BattlePartyTint`: per backdrop (`ORDER`), the four hero palettes (128 bytes) blended 20% toward the backdrop's key
  colour (mean of the picture, from build/gfx/bd_keys.json written by backdrops.py). BtLoadPal loads entry `battle_bg`.
- `BattlePartyMenuChr`: 32x32 bust per hero (512 bytes) in the FIELD palette, for the menu's big portrait.

## Rig hand-edit files (assets/art/rig/*.edits, tools/art/rig/edits.py)
Text. `#` starts a comment. `[key]` starts a frame (battle party: `<hero> <pose>`). `@ x y` starts a patch grid at
(x, y): one row per line, a hex digit is a palette slot (`0` transparent), `.` leaves the pixel; a blank line ends it.
`px x y slot` sets one pixel. Applied in file order after every automatic pass.

## Battle backdrops (tools/art/backdrops.py, src/battle/bt_backdrop.asm)
`BackdropTable` (bank `$C0`), 20 bytes per backdrop in `ORDER`: chr ptr (3, LZR), raw chr bytes (2), map ptr (3, LZR),
palette ptr (3), sky ptr (3), parallax ptr (3), dawn ptr (3; 0 = none).
- dawn (only scenes in backdrops.py `DAWN`, the fort casemate): 96 palette bytes (the night palette refitted to the
  dawn painting, `dawn_record`) then a sky table; bt_backdrop.asm loads them instead when `F_SIGNAL_DONE` is set.
- chr and map are LZR chunk lists ("Battle art (LZR)" below), decoded by `LzrUpload` at battle load.
- chr: 4bpp tiles uploaded from BG tile 1 (at most 639). map: 32x28 words for BG2 rows 0-27 (palettes 5-7,
  flips). palette: 3 x 16 colours (colour 0 of each unused).
- sky: HDMA table for mode 3 to CGADD/CGDATA: entries `count, 0, 0, lo, hi` (non-repeat), then `0`. Colour
  changes never fall on lines `y % 4 == 0`, where the window-gradient channels transfer.
- parallax: 4 drift speeds (signed, 1/16 px a frame), 224 depth bytes (signed: px of offset at full camera
  sway), 224 mode bytes (bits 0-1 drift class, 2-3 wobble amplitude 0-3 px, 4-7 wobble phase step per line).

## Battle effect scripts (tools/art/battle_fx.py -> build/gfx/battle_fx.asm, src/battle/bt_fx.asm)
- `FX['name'] = S(ops...)`: each op is an opcode byte then its arguments (`OPS` table in battle_fx.py: name -> (code, arg kinds
  b/w/t/s)). Ops: `end`, `wait n`, `sfx`, `pose`, `tint add cgw r g b frames` / `untint frames` (CGADSUB, CGWSEL, COLDATA ramp),
  `spawn template`, `rect template count stagger` (spread over the target's picture), `win shape p1 p2 p3` / `winoff`
  (ch6 shapes: 1 column, 2 beam, 3 rays, 4 letterbox, 6 cone), `quake amp frames`, `mosaic size frames`, `wave amp frames`,
  `hitflash`, `flash level frames`, `flashslot frames`, `cycle on`, `paltint r g b frames` (enemy palette lerp), `shred frames mode`
  (0 random, 1 top down, 2 bottom up, 3 sinking), `sink px frames`, `erase`, `shake`, `m7jolt zoom angle ease` (Mode 7
  fights only: signed zoom-in and turn added to the face, easing back by 1/2^(ease+1) a frame; ease 8+ holds; bt_mode7.asm
  BtM7Tick `m7_fz`/`m7_fa`), `subscr layers` (TS: with `subscr 2` and a `tint ADD_BG1, CW_SUB` the enemy is added onto the
  backdrop, so a `paltint 0 0 0` dissolves it into the backdrop; `subscr 0` after; FxInit clears it). `palset r g b amount` (0-32: the slot's palette lerped that far toward the colour at once; battle_fx.py emits a
  series of them for a fade on any path, e.g. bd_release). `impact` (27: an Art's numbers land now, BtFxWait resolves at
  BT_FXIMP; else after the script). `m7fall` (28: Mode 7 plane topples out, as the Prime Lens). Negative byte arguments are written as their low byte.
- Particle templates `T(...)`: OBJ tile, size (8/16/32), frames and rate, origin (target, caster, rect, screen...), x/y spread,
  velocity, gravity, life, count, flags (`F_ONCE` play frames once over the life, `F_BLINK`, `F_SMALL`, `F_FLIPR`, `F_BACK`).
- `ART_FX` (art name -> script), `ENEMY_FX` (enemy art -> script), `BOSS_DEATH` (enemy name -> sink/burn/shatter/ghost/blown/
  generic/yield/release/arm). New art without an entry falls back to the element's generic script; the build prints counts.
- `ENEMY_ART_FX` ((enemy, Art) -> script) -> `EnemyArtFxTable`: 3 words a row (enemy id, ArtTable index, script),
  `$FFFF` ends it. `FxEnemyArtScript` (BtCastAnim, enemy casters) checks it before `ArtFxTable`, so a boss gets its own
  version of a shared Art (Corvane's Broadside is not Tamsin's; the Long Gun's Cannon is not the fort's).
- `HitFxTable` order = the `FX_*` constants in battle.inc: hit sparks 0-5, crit 6, item 7, boss intro/outro 8-9,
  victory 10, the song's verses `FX_SING1`-4 (11-14, BtActSing: bigger each verse) and `FX_STOP` 15 (RULE_STOP: played
  once in BtCheckEnd before the fight is won, `RULE_STOPPED` marks it; fx_slot = the first enemy).
  `FX_HIT_GUN` 16: a gun's plain shot (muzzle flash and smoke at the caster), for the enemies in `GUN_ENEMIES`
  (battle_fx.py, emitted as `EnemyHitTable`: enemy id, FX_*, frames until the effect reaches the target (BtImpact waits; guns FX_HIT_GUN, the Warden arms FX_HIT_WHEEL/CLAW/HOOK), `$FFFF` ends; BtAttackAnim looks it up).
- Test hook `dbg_eart` (game.inc): nonzero makes every enemy use Art `dbg_eart - 1` (BtEnemyChoose);
  `tools/emu/fx_shots.py --enemy-art NAME` pokes it.

## Songs (tools/audio/mml.py)
Header (24 bytes): +0 tempo byte, +1 echo delay (EDL, 0-6), +2 feedback, +3 echo volume L, +4 echo FIR preset
(0 flat, 1 soft, 2 hall, 3 deep), +5 echo volume R, +6..+21 eight word channel pointers (0 = unused), +22 mask of
voices SFX may borrow, +23 voices that start muted (`#mute 3 4 ...`, MML channel numbers; a muted voice keeps
time but never keys on, and SPC command `$08 mask` (SpcMute) sets the mask while the song plays: the Sing verses
add layers this way, so the song never restarts). Channel bytecode ends with `$00`, or loops with `$E8 addr.w`. Songs are relocated to
their slot: field songs to ARAM `$D800` (at most 2 KB), `#slot battle` songs to `$E000` (at most 2 KB).
In `SongTable` (3-byte pointer + length) bit 15 of the length marks a slot B song.
Notes are `$01-$7F` duration then pitch; `$E1` ties the previous note on. Commands from `$E2`: inst, vol, pan, tempo,
loop start/end, jump `$E8`, call, return, vibrato `$EB depth rate delay`, vib off, transpose, quant, echo, echo params,
detune, end `$F2`, then `$F3` Hold (gate off: tied segments sound in full), `$F4` Unhold (the next tie segment gates
normally), `$F5 target ticks` volume slide, `$F6 len semis` pitch slide for following notes (len in 5 ms ticks, 0 off),
`$F7 clock` noise generator for following notes (`$FF` off), `$F8` Slur (the next note only changes pitch and
volume: no key-on, so no click, and vibrato runs on; the key-off look-ahead stops at it). MML writes a slur as `&`
between two notes (`e4 & b4`): the first is held, the second slurs from it. A slur into a different key zone keys
on anyway (a new recording must start). mml.py emits Hold/Unhold around any note it had to split.
`#dyn BAR bar:scale[,ramp] ...` (song-wide dynamics) is compile-time only: at each loop bar every channel gets a `$F5`
slide to scale x its current `v`, later `v`/`w` values are scaled, and any `[ ]` loop a point falls inside is
written out in full (a loop that sets `o`/`l` or moves the octave is refused).

## Samples and instruments (tools/audio/synth.py, soundbank.py)
Sample directory at ARAM `$1400` (start, loop per sample). Instrument table at `$1500`, 6 bytes each: sample
number, ADSR1, ADSR2, GAIN, pitch shift (72 - native note), flags (bit 0 `ring`: gates and rests don't key off;
the sample's looped tail fades under the ADSR sustain rate). SFX pointer table at `$1680`.

## World map data (tools/art/m7world.py -> build/gfx/world.asm)
- `WorldDocks`: 12 bytes per dock: world x, y (words), condition flag (word, 0 = always), map id (word), arrival
  x, y, dir (bytes), pad. Each `DOCKS` entry in m7world.py also names its launch cell; check_docks() validates it
  and writes the `w6_sail_<place>` scripts (build/scripts/gen_world.evt: `warp world X Y dir`).
- `WorldMarks`: 8 bytes: x, y, kind (0 tower, 1 town), lit flag. `WorldRegions`: one encounter-group word per
  region (`REGIONS`). `WorldTideTable`: 8 bytes per basin (two list pointers, two flags).
- `WorldCreep` (`WORLD_NCREEP` entries, `WORLD_CREEP_RATE` frames each): Interlude A's tide race, the Sump's step 1
  cells (cell word, char, terrain) ordered deepest first. The Sump's step 1 itself is flagged `IA_DONE`, step 2
  `MIRE_LIT`.
- `WorldHdma`: 6 bytes per heading (bank, M7A/B table address, M7C/D table address, pad).

## Tileset tiles (LZR, tools/lzr.py)
`TilesetTable` entries point at `TsChr_<name>`: an LZR chunk list (the format below), decoded by `LzrUpload`
(battle/bt_backdrop.asm) into `$7FC000` and uploaded at map load. Until Dec 16 these were LZSS (tools/lzss.py,
byte-by-byte decode): 25 frames of black on the abbey tileset after every battle; LZR takes about a third of that.
Each tileset stays inside one bank (build_tilesets places them first-fit): LzrUpload reads the stream through DBR.

## Battle art (LZR, tools/lzr.py)
Battle backdrop tiles and maps (`Bd<n>_c`, `Bd<n>_m`) and enemy picture tiles (`EGfx<n>_t`; `EnemyGfxTable`'s
word is the raw byte count) are LZ4-style chunk lists, decoded by `LzrUpload` (battle/bt_backdrop.asm) with MVN
block moves, about 2.5x faster than the LZSS above for about 3% more bytes (Dec 15; battle load +7 frames on
average, measured on all 144 formations). Each chunk: decoded length word (0 = end, at most `lzr.CHUNK` = 16368 so
the MVN stub at `$7FFFF0` survives), then sequences: token (high nibble literal count, low nibble match length - 4;
a nibble of 15 adds the following bytes, 255 = another follows), the literals, then (unless the chunk is complete)
an offset word (1-65535 back) and the match. A chunk ends right after a sequence's literals; one that ends on a
match gets a closing token 0. lzr.pack caches by content hash in build/lzr_cache/.

### Enemy attack poses (sprite review r7)
`painted.POSES` maps a picture to its wind-up and thrust pictures (drawn at the base's scale, `scaled_as`).
enemy_gfx crops the three to one shared box, appends the poses to the gfx order after every base picture
(own `EnemyGfxTable` rows, base palette) and writes `EnemyPoseTable` (2 bytes per picture: wind-up id, thrust id;
0 = no poses) after `EnemyGfxTable`. A pose reuses its base picture's tiles (and the earlier pose's): its own
LZR stream holds only its new tiles, and its map counts from the base picture's first tile. `BtPlacePoses` loads
the new tiles right after the base picture's (the formation's 384-tile budget counts them) and keeps the base's
first tile in `BT_POSE1`/`BT_POSE2` (`$7E9800`/`$7E9840`, per enemy slot; 0 = no poses). `BtEnemyPose` (A = 0 idle, 1 wind-up, 2 thrust) rewrites the enemy's BG1 shadow cells
from that pose's map (empty cells cleared only where this enemy's palette was) and queues the 2 KB map upload.
`BtEnemyLunge` shows 1 at the coil and 2 at the thrust (bosses), `BtEnemyBack` holds the strike 6 frames, eases back 3 px a frame and returns to 0 within 10 px of home. An enemy
that shares scanlines (the Warden arms) acts in place: wind-up, strike, then idle. Poses: Corvane and the four arms.

### Key zones (multi-sampled instruments)

`mml.ZONES` maps an instrument name to recorded zones: `'flute': [('flute_lo', 63), ('flute', 72), ('flute_hi', None)]`
(highest MML note o*12+n each zone plays, before `k`; the last takes the rest). A song writes `@flute`; the compiler
emits `$E2 zone` before a note only when the zone changes, and again after `[`, `]` and `L` (the state there depends on
the pass). Zone instruments with no synth counterpart are appended to the bank after the synth instruments
(recorded.EXTRA), so instrument numbers never shift.
A zone can also borrow a recording already in the bank (recorded.ALIAS: name -> (recording, envelope from)); it
costs a directory and instrument entry but no sample bytes, since soundbank.py places each distinct BRR once.
`strings` plays the cello recording up to A#3 (`strings_lo`), and `cello` plays the violin from D4 (`cello_hi`).
`fiddle` has a dark top zone from G#5 (`fiddle_hi`: the same violin recording, cut above its 4th-7th harmonic and
stored at 9 kHz; recorded.SOURCE and TOP_PARTIAL), which `strings` and `cello` also borrow from G5 / G#5. A line
stays in its zone within 2 semitones below a boundary (mml.ZONE_HYST, coming down only, so a tune that rises to
the violin's A5 reaches the dark zone at G#5 as designed), so a tune round G5 doesn't flip timbre every note.
`mml.TOP` is the highest note each bright recording may play (choir, fiddle and cello_hi G5, strings F#5), checked
against the zone a note actually resolves to; over it is a compile error.
