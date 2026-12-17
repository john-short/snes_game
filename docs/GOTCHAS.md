- FX review r21 (blind A/B vs r20): hit quakes on backdrop fights drop the whole scene d lines (d = amplitude rounded
  to 4, min 4, every other 2 frames) and BdQuakeShift moves both per-line HDMA tables with BG2: the sky (ch2) runs
  from a WRAM copy (BD_SKY+5, BdSkyCopy at load) with a d-line top-colour entry put in front, and the parallax (ch1)
  shows BD_QTBL, the shown table with d copies of line 0 in front (three MVNs, rebuilt only when d or the shown table
  changes; BdBuild leaves water_ptr alone while BD_QD is set). d stays a multiple of 4 so the sky's colour changes
  keep off the y%4 window-gradient lines. Mode 7 fights (bd_on 0) keep the old +-a shake. A '#' comment inside a
  battle_fx.py tuple line silently drops everything after it on that line: FX['stop'] lost its first shard burst
  that way in r20. Drain shows the caster's gain as a green number BT_POPW (20) frames late, when the orbs arrive.
# Conventions and gotchas

Add an entry the moment a trap costs you time. Keep each entry to one line: what bites, and what to do.
Put it at the end of the section it belongs to, not at the end of the file. Git merges this file with the `union`
driver (.gitattributes), so two threads' additions both survive a merge without a conflict; reread your entry after a
merge, since an edit to the same line by two threads keeps both versions.

## Calling conventions (65816)
- Routines that other banks call are `jsl`/`rtl`; bank-internal helpers are `jsr`/`rts` (battle and menu code mostly assume AI16).
- Routines save and restore P with `php`/`plp` and set the sizes they need with `A8`/`A16`/`AI16` (these macros also set the assembler's tracking).
- `t0-t7` and `ptr0-3` are scratch: assume every `jsl` clobbers them unless the routine's comment says otherwise.
- DBR is `$80` everywhere. Tables read with `abs,x`/`abs,y` must be in bank `$80`; data anywhere else needs `lda.l table,x` or a `[ptr],y` pointer.
- Wait for the next frame with `jsl WaitFrame` only. Never touch PPU registers outside forced blank or NMI: use the shadows and the DMA queue.

- 65816 flags: `sta` sets no flags, and `iny`/`inx` overwrite N and Z. After `cmp #n / bcc + / sbc #m / + sta v`
  the N flag on the bcc path is the compare's, not the value's: reload (`lda v`) before a `bmi`/`bpl`
  (bit us in CloudBuild, where every cloud below the screen was treated as on it).

## Known clobbers
- `ActorSetFrame` clobbers Y and t7. `PrintStr` clobbers t5. `PrintStr` doesn't clip: text past column 31 wraps onto the
  next BG3 row at column 0. Print names whose length varies with `MnPrintWrap` (t2 = width in cells; two lines at most) or `MnPrintWrapPx` (A = width in pixels). `ScriptFrame` clobbers t5/t6. `MsgHide` (battle) clobbers A.
- Anything called from `WaitFrame` (e.g. `LightBuild`) must not touch t0-t7 or X: it has its own scratch vars (`light_*`).
- `PrintChar` subtracts `$20` from the character itself.
- Battle: anything called inside a per-member loop may clobber X. `BtEndRound` keeps its loop index in `bt_round_x`; before that, poison ticked several times a round and wiped parties.

## Assembler traps
- `tax`/`tay` with an 8-bit A and 16-bit X copy the hidden B byte too. Clear it first (`lda #0` in A16, or `and #$00FF`).
- `mvn`/`mvp` operands are `src,dst` in our assembler (the opposite of some other assemblers).
- Size tracking is static. After a branch that merges paths with different M/X, restate `.a8`/`.a16`.
  This includes a branch *target* below an `A16`: StTintRegs' `@night` (8-bit) sat after the sepia path's `A16 / rts`,
  so its `lda #imm` assembled 16-bit and `tint night` crashed into the world map. Put `.a8` at the label.

## RAM traps
- Check new `$7E` buffers against everything else there (the ARCHITECTURE RAM table). `BT_BG1MAP` once overlapped the end of `mt_tiles` once maps went to 512 metatiles.
- Menu RAM and battle RAM overlap at `$1800`. Menus never run during battle, so don't keep state there across a battle.
- The save block (`$1000-$17FF`) is copied to SRAM and to CHECKPOINT. A new persistent var must go inside `save_start..save_end`, and that changes the save format.
- Field RAM ends at `$0E00` and script RAM at `$1000`. `.assert`s catch overflows.

## Field and script traps
- The speaker header carries a raw face byte (`$0E F Name $0F`). Anything that walks a dialogue string (TextGetc
  callers, scriptc's char checks, test decoders) must skip the byte after `$0E`; `F` = `$80+id` would otherwise
  print as a glyph or be paired by the compressor.
- A face borrows OBJ palette 3 and OBJ tiles 256+. Code that writes OBJ palette 3 during dialogue (storm maps
  use it for rain) is undone by `FaceOff`, which restores the saved copy when the box closes; draw new OBJ art in
  that palette only outside text boxes, or save/restore it the same way.
- The 8th sprite palette on a map (slot 14 in `SprPalSlot`, shared by every palette past 8) is OBJ palette 3 too.
  A `cast`/spawn mid-dialogue used to load it over the face (Elder Maro's first box showed another wolf's colours).
  `SprPalUpload` now parks slot 14 in `face_psave` while `face_cur` is set, so `FaceOff` puts it in place.
- Chests are appended after a map's NPCs and take the next actor numbers. A scene that spawns actors must pick numbers above them, or `hide` makes a chest vanish. Count only the NPCs present at that moment: in Gallow's quay scene (on `gallow_harbour` since Dec 15) Osk has joined and his NPC is absent, so the scene spawns 12-15 (Tamsin is spawned as 12; the square's lieutenant is on the town map now).
- NPC conditions (`if/unless FLAG`) are checked only at map load. To make an NPC appear or vanish mid-scene, spawn it and use `show`/`hide` (or `recalc`).
- A conditional NPC that's absent takes no actor slot, so the actor numbers after it shift. Put conditional NPCs last, or use show/hide.
- Script names are global across all `.evt` files: a second `g_init` fails the build with "symbol redefined". Prefix a chapter's scripts (ch4 uses `v_`, `vi_`, `vs_`, `a1_`, `r_`, `ag_`, `x_`).
- A `DOOR` cell is just walkable. A door face with no warp lets the player walk into the wall: give every door a warp or a trigger (a locked door is a trigger that says so and steps the player back).
- `copytile dst_x dst_y src_x src_y` copies the source cell's metatile and attributes. Keep an untouched source on the map (a lit lamp in a corner, the real doorway) and reapply in the map's init.
- Init scripts run before the fade-in, so don't `fadein` twice. Scripts that start on a black screen do their own `fadein`.
- `call <other script>` inlines the other script (scriptc `expand`): its `ret` jumps past the copy. Calling a script that itself uses a local `call` fails the build. Big shared scenes cost their size at every call site.
- Never put a `#` comment after a command on the same line: shlex reads an apostrophe in it as an open quote.
- A trigger script's `self` is not an NPC. A script run by both an NPC and a trigger must `hide N` by actor number (count only the NPCs present: absent conditional ones take no slot).
- Tile changes made with `copytile` are lost when the map reloads. Re-apply them in the map's init script, conditional on the puzzle flag.
- Nav (tests) reads collision from the map source, so it doesn't know about tiles a puzzle opened. Step through those cells by hand in test scripts.
- After `fadeout` the screen is in forced blank. `TextShow` notices and shows the box over black (narration mode, `narr_mode`); the next `FadeIn` restores the layers. `FadeOut` returns at once if already blanked.
- A random encounter can fire on the very next step after a scripted `battle`. `OpBattle` calls `EncResetLong` to restart the step counter.
- A `COUNTER` prop (veil `desk`, shop counters) passes the talk to the cell beyond it. A sign on a desk needs a second sign on the cell behind it.
- Sign cells on a walkable prop (ropes, pages) let the player stand on the sign and talk to nothing. Make sign props SOLID.
- `warp` ends the running script. A scene that continues after a warp belongs in the destination map's init script (which may `fadein` and talk; see `go_init`).
- `LoadMap` skips the tileset upload when `tileset_id` already matches. Any mode that overwrites the field's VRAM (the Mode 7 world map) must set `tileset_id` to `$FFFF` on the way out (`WorldLeave`), or docking back at the map you boarded from (the lost tide race at Gale Rock) shows garbage tiles.
- A `warp` inside a map's init script never fires (the scene plays, the party stays put). A scene that must end somewhere else runs from a trigger or sign on the map instead (Interlude B: `b6_tern` on the Rime Shelf beach).
- The bots' nav grid is the map as built: cells a script opens with `copytile` (a thawed wall, an opened seal) stay solid to `Play.go`/`warp_to` until the bot calls `p.open_cells(map, cells)`.
- A solo floor needs its own small enemies: one regular L38 foe beats a lone L40 Mira (balance.py 0%). Check solo formations with `--party mira`.
- Triggers fire when the player steps onto a cell, never on arrival by warp. Put a first-visit trigger on the cells around the arrival point.
- Stairs, ladders or a cave mouth placed by hand in a terrain's face rows must be listed in that terrain's `JOINS` set (tools/mapc.py), or the cell above them gets a cliff face too.
- Companions join at `JOIN_LEVEL` (gamedata.py), not at the leader's level: set it from the level the chapter expects.
- Chest scripts are generated (`mapc --evt`). Chest flags are `F_CHEST_<MAP>_<i>`, so reordering a map's chests re-keys them.

- Painted fort floors carry no `MT_ENCOUNT` attribute: a painted map with random encounters needs the `encall`
  flag (ch5.py `fort_map` adds it unless the group ends in `_quiet`).
- A test that waits for a boss song to start the fight sees it early when the script plays `music <song>` before
  `battle` (the Argus does): wait for `bd_on` or `m7_on` instead. Battle slot numbers are 0-3 party, 4-7 enemies.
- Engine vars in `$0050-$00FF` are full (`.assert bd_wsave + 2 <= $0100`); the Mode 7 and searchlight vars moved to `$0150-$01FF` when dev filled the page. Put new WaitFrame-safe vars in `$01xx` (check every `.virtual $01..` in ram.inc first), never in battle/menu RAM.
  (not battle/menu RAM, which a WaitFrame hook would clobber while a menu is open).

- Maps grew past `$B7` into the script bank once ("overlapping output at B88000"). Scripts now start after the
  last map bank (mapc writes build/maps/last_bank, so build.py runs mapc before scriptc) and must end by `$BF`.
- Dialogue strings are compressed: never read `Str_n` bytes directly (in asm or in an emulator script). Use
  `TextGetc` in asm and `scriptc.decompress(rules, data)` in Python; the pair dictionary changes with every text edit.
  `text_ops.json` word counts come from the uncompressed text, so reading time is unaffected.
- tools/maps/reach.py exits non-zero, so a reach problem stops build.py before the assembler: the ROM in build/
  is then the old one. Read the whole build log, not just the tail.
- Painted rooms with alternate states (`alts`) keep their copytile sources in hidden rows: rows above
  `top floor row - 7` (the camera shows 6.5 rows above the top floor row). A room needs `(top - 7) * w` cells at
  least as many as its alternate cells; mark cells a puzzle opens with `m.reach_open` so reach.py counts them.
  When a room has too few, pad it with void rows on top (tools/maps/ch7.py `room_map(pad=)`; the sluice halls
  pad 4) and add the pad to every y in that map. tools/maps/ch6.py `room_map(pad=, undo=)` does the same for the
  Chapter 6 towers (`PAD` dict, shared with play_ch6.py); every alternate listed in `undo` costs its cells twice.
- An alternate state copied in over the room can only be taken back if its base cells were kept too: copytile
  overwrites, and the map can't re-read a cell from ROM. List toggles in ch6.py `room_map(undo=(...))` for a
  `tw_<room>_<alt>_undo` script. Don't let two alternates share a cell (the second copy wins and shows the
  first one's other half wrong): give a lever its own state and leave its cells out of the draught's.
- ts_tower `alts` mode `'walk'` strips every block inside the changed cells (a lever pillar inside a draught
  turned walkable); `'solid'` blocks them all (a lever's neighbour cell). For a look-only change use `'same'`.
- **Battle backdrop tiles/maps and enemy picture tiles are LZR-compressed** (tools/lzr.py, Dec 15). Never DMA
  `Bd<n>_c`/`Bd<n>_m`/`EGfx<n>_t` straight to VRAM or read them as tiles in a tool: decode with `lzr.decompress`.
  `LzrUpload` clobbers t0-t7 and ptr0 (BtPlaceEnemyGfx reloads its width into t4 afterwards).
- **Tileset tiles are LZR-compressed** (tools/lzr.py; LZSS until Dec 16). Never `.incbin` a `ts_*.chr` or DMA
  `TsChr_*` straight to VRAM: it is a chunk list, decoded by `LzrUpload` (one stream must not cross a bank: keep
  build_tilesets' one-bank placement). lzr.pack caches by content hash in build/lzr_cache.
- **Battle -> field black** (FX review r11 P1-4, Dec 16): was 46 frames = 25 LZSS tileset decode + 16 SpcQuickOut
  wait + setup. Now ~17: LZR tiles, and StartBattle starts the fanfare's SpcFade before its FadeOut (spc_song is 0
  from the start of that fade, 32 frames earlier than before; bots that wait for the field song still work).
- **Plain floor cells of a water floor kind were walkable.** ts_fort.build_fort added each room's floor metatile
  with no attribute, so the Mire's open bog (150-222 plain `f` cells a floor) could be walked on; only painted
  cells got SOLID from the walk mask. Floor kinds in `ts_fort.WATER_FLOORS` (`bog`) are now SOLID. A bot that
  opens alternate cells must open only the ones whose metatile is not SOLID (play_ch7 `opened`, play_ch6_mire `rise`).
- **The field tilemap wraps every 16 cells down and 32 across.** `DrawMetatileNow` now draws only cells whose
  row is in VRAM (`cam_row`..+15) and column within 32 of `cam_col`; others are only set in the map and drawn by
  StreamMap when they scroll in. Before this, a copytile to an off-screen cell (init scripts re-applying puzzle
  state, tw_* copies) landed on the visible cell 16 rows away: the phantom portcullis and mirrors on the Lantern floors.
- Battle messages: the top banner is one centred VWF line (`MsgShow`). Never print fixed text into the same rows
  (the old level-up gains went to row 2 with PrintStr and overlapped the VWF line in every battle, Ch5 r2): make it
  a second message (`MsgClear`/`MsgStr`/`MsgNum`/`MsgShow`), at most ~30 characters.
- A level-up test that lowers `CHR_LEVEL` only shows no gains: `BtApplyLevelStats` recomputes the same stats. Lower
  the stats too. The play bots tap A through victory, so battle-end messages last ~10 frames in their screenshots.

## Graphics traps
- `setleader` must re-pick the player's palette (ActorPickPaletteL): it only changed the sheet, so Osk led in
  Mira's red and blue and his lines read as hers (cutscene review r13).
- A map init's `text` before its `fadein` opens the box over the black screen: fade in first.
- `tint off` on a faded-out screen relights it for a few frames (LightRestore): before a warp, leave the tint on;
  StageReset clears it on the next map.
- The sprite banks are nearly full (~2 KB free after r13): a static prop sheet still costs 9 frames (1.7 KB), so
  share sheets (the Matron is 2x2, not 3x2).
- Any `WaitFrame` inside a frame's build hands a half-built OAM to the NMI: the actors not drawn yet vanish for a
  frame. `DmaQueueVram` over its budget does that (it waits); it now sets `oam_hold`. A new wait inside
  ScriptFrame/DrawActors needs the same.
- On a dark map the lantern window masks sprites outside its circle (TMW): with the map hidden (`memory void`),
  actors a few tiles from Mira simply vanished until TMW was cleared too. FaceShow clears the OBJ bit for the same
  reason.
- A sprite 3-4 rows above Mira can sit under a top text box (BG3 has priority): place a scene's speaker below the
  box's band (screen y >= 72) when the box is up top.
- An NMI that runs past vblank blacks the top lines of the picture (forced blank is on until its end). The field
  NMI has a byte budget (`NMI_BUDGET` in nmi.asm): anything new that uploads from the NMI in the field must count
  against it. Measured on snes9x: 3.5 KB of uploads (OAM in) ended near line 249, 3.9 KB on line 3, 5.2 KB on
  line 9-14; many small queue entries cost more than their bytes. `LS_PALCHECK` logs TOPBAND for such frames.
- CGRAM writes must finish inside vblank. HDMA ch4 (the window gradient) writes CGADD on every picture line, even
  under forced blank, so a palette or queued colour upload that runs past line 224 (an NMI held off by a long
  main-loop DMA, or a heavy upload frame) lands on the wrong colours and stays until the next whole upload (r9:
  ep_veil green after the flood, the Veil study's yellow backdrop). The NMI now skips colours when late and sends
  queued colours before VRAM; FadeIn re-sends the palette. The gate's `--full` palette check catches new leaks.
- A big VWF clear beside a BG3 map upload: only 48 tiles a frame went up, so the box showed the old page with its
  first 48 tiles blank for a frame (read as "a half-line at the box top"). The NMI now sends the canvas first.
  Holding the map back for anything but a clear is wrong: a whole page drawn at once runs over several frames with
  no upload, and the box kept the last face's hole over the new text (review r10). Map changes that matter to the
  next page (FaceOff) get their own frame before the page is drawn.
- Colour math (the white of `fadewhite`, tints) never reaches OBJ palettes 0-3 (hardware). `fadewhite`/`whitein`
  brighten sprite slots 4-7 in pal_buf themselves (stage.asm `StObjWhite`); new full-screen colour effects must too.
- Colours collapse at 5 bits a channel (vc_kit.q15 keeps the top 5 bits): `#2e281e` and `#28281c` both become
  (41, 41, 24), an olive. A dark brown ramp needs R, G and B at least 8 apart per step or it turns grey-green on
  the SNES (the Halvard's wet planks did). Check `q15(hx(c))` of a new ramp before painting with it.
- Each 8x8 tile uses one sub-palette. A picture that mixes palettes inside a tile fails to convert or looks wrong. Plan the palettes per tile.
  Common traps: an auto-tile edge between two textures from different palettes (give the outer texture a copy in the inner palette, like `imud`/`wmud` in ts_seabed.py), a sign or awning drawn over a house in another palette, a prop with a stone base in the ground palette.
- `Paint.blob` (painted_ch1.py) lights from the lower right, whatever its docstring says: with `LIGHT = (-0.62, -0.78)`
  the lit band is where `-(n . LIGHT)` is large, i.e. normals pointing down-right, and `rim=` lands on the upper-left
  edge. Every enemy picture is drawn that way, so keep the default for consistency; pass `light=` only for a part that
  must read lit from above (Vash's bald head uses `light=(-0.5, 0.6)`, or it reads as dark hair).
  The painted battle heroes (battle_party.py) follow the style guide instead: their `Paint` subclass defaults to
  `HERO_LIGHT = (0.62, 0.78)`, lit from the upper left with the rim lower right.
- Rig tool (tools/art/rig): a 1 px line drawn at 8x covers an eighth of each block and the average reducer drops it,
  so weapons, eyes and mouths are stamped at 1x after the reduction. Stamp weapons before `cleanup.outline` (they
  need the outline to read) and put the front fist back over the grip afterwards.
- Rig at 16x24 (field_rig.py): two-step cel ramps from render.Hi muddy a 16 px figure (half the body goes to the shade
  step, then lightpass shades the rims again); draw flat base colours and let `fieldcast.lightpass` shade.
- battle_party pose `tilt` > 0 rolls the face UP (screen rotation, y down), not down: a bowed head needs a negative tilt.
- `wolfhead.turn` yaw > 0 turns the face to the viewer's RIGHT; the battle heroes face left, so Osk's near side is the
  `_f` landmarks (x > 0), the opposite of the portraits.
- Battle party frames are 1152 bytes; four queued in one video frame overrun `DMA_BUDGET` and `DmaQueueVram` waits a
  frame in the middle of the OAM build (flicker). `BtDrawMember` queues at most one frame per video frame
  (`bt_upl_busy`) and keeps drawing the old one (`b_upl`) until its turn.
- A long NMI can end after vblank; an HDMA channel that the NMI enables then (HDMAEN is written near the end)
  starts mid-frame from stale pointers, and a CGADD/CGDATA channel (the backdrop sky, the window gradient)
  scribbles over random colours. CGRAM is only rewritten when `pal_dirty` is set, so the damage stays. Battle
  start now waits two frames under black and re-uploads the palette before the fade-in. (Ch5 review r1: fort
  battles with a party of four opened with blue dots and green lines on the backdrop; a forced palette upload
  cleared them, which is how it was found.) PPU window registers (W12SEL, W34SEL, WOBJSEL, WBGLOG/WOBJLOG,
  WH0-WH3, TSW) have no shadows either: `BtInit` clears them, MOSAIC and SETINI.
- A Mode 7 band has no BG3: anything BG3 draws must sit in a Mode 1 band. The Argus split keeps lines 0-31 (0-63
  while a list is up) in Mode 1 for the top message window; a new Mode 7 screen needs the same or its text vanishes.
- The `night` tint is a half ADD (c/2 + fixed/2), not a subtract: a subtract clips every dark value to black and
  made the Ch5 night maps unreadable. Sprites only take colour math in palettes 4-7 (palette n XOR 4 puts a map's
  first four sprite palettes there).
- `ts.unify(..., 7)` rebuilds palette 7 from scratch on every call: pass every canvas that needs it in one call.
- Map legends: `mapkit.CHARS` limits the distinct cell names per map (stamps add one name per cell); it now includes a CJK block.
- mapc packs maps into banks by an estimated size: keep `compile_map`'s `size` formula in step with the header it writes
  (it was one byte short per map and overflowed a bank once the metatile tables grew).
- Edge variants multiply unique metatiles (the field limit is 512 per map, RAM at `$7E4000`). mapc picks one variant per
  cell, not per quadrant, for that reason.
- Mode 7 uses M7A/M7B as its matrix, and the backdrop parallax uses them as a hardware multiplier (`BdBuild`).
  Never multiply with M7A/M7B in a Mode 7 battle (bt_mode7.asm turns `bd_on` off and uses WRMPYA/B); writing them
  outside vblank bends the Mode 7 picture.
- Battle backdrops have a 639-tile budget (BG tiles 1-639; enemies start at 640). bdkit merges the most similar tiles when a picture needs more, which is lossy: past ~850 unique tiles soft gradients turn blotchy. Keep big areas transparent (sky, void, puddles cost nothing) and look at the preview.
- Only lines 0-159 of a battle backdrop are ever seen: the command and status windows cover 160-223 (in the action phase only the bottom-left 64x64 shows). Compose the floor and props above line 160; `bdkit.finish()` overwrites 160-223 with a mirrored copy of lines 144-159 (no new tiles). Painting below 160 used to cost 100-250 tiles that nobody saw.
- Backdrop sway is in whole pixels (BG2HOFS has no subpixel): a 1-2 px sway steps once every few seconds and reads as a glitch, and any line a battler stands on that moves makes the floor slide under the sprite. `finish()` zeroes depth, drift and wobble from line 100 (`STILL`) down, zeroes all depth indoors, and pushes outdoor far layers to at least 4 px.
- Backdrop parallax bands slide sideways independently: anything that crosses a band's top or bottom line gets sheared. Keep each layer inside its band's lines (a mast that pokes into the cloud band breaks), or give both layers the same depth.
- A backdrop's per-tile palette is chosen by k-means: a tile mixing a rare colour (kelp green on sand) can land in a palette without it and show as a dark square. If you see 8x8 blotches that the true-colour scene doesn't have, add `hint=` palette groups or merge the colours. `convert()` now re-weights tiles whose mean colour moves more than 30 (RGB sum, `MISFIT`) and refits the palettes; the build prints any misfits left over. Also check what a transparent hole shows: crypt puddles were showing a brown colour-0 gradient, which read as brown smears on the floor.
- Battle code and the field's flood effect share HDMA ch1/ch2. The NMI writes their table addresses from `water_ptr`/`water_cptr` every frame, so anything else using ch1/ch2 must set those two variables, not `$4312`/`$4322`.
- Field sprite palettes: at most 8 distinct sprite palette ids per map, including the heroes'.
- A palette change made for one map (e.g. `LightVoid` blacking the void colours) survives into the next map when
  both use the same tileset: `LoadMap` skips `LoadTileset` then. Undo it explicitly.
- Dots of a light colour on black read as a starfield (the wreck's deck holes did). A hole or void should be a
  dark picture with structure (joists, shadow under the lip), not specks.
- Battle effects and windows use colour math. Every mode resets colour math on entry, and the field calls `LightRestore` on return.
- After any art change, look at the preview PNG. Code that runs isn't proof that the art reads (e.g. the wolf's back view first looked like a face).

- `outline()` and `drop_shadow()` add the outline colour to every block they touch. Run `one_pal()` after them, or a picture mixing palettes fails with "tile uses several sub-palettes".
- Map generators share one `random.Random` per map: adding a new random step in
  the middle shifts every later scatter (props can land on a scripted route).
  Give new dressing passes their own `Random(seed)` (see ch2.py island tops).
- `Canvas.line` with a fractional span used to loop forever (Bresenham never hits the end); it now rounds such ends. Painted art relies on integer spans with float ends staying unrounded.
- Prop overlays on a non-ground terrain (e.g. island scrub) take
  `base='<terrain>'` and must draw in ONE sub-palette per 8x8 tile; outline
  colour counts (thrift uses F_OUT, not I_OUT, because its flowers are palette 4).

- A map gets 8 OBJ palette slots (`SprPalSlot`). A 9th palette id silently shares slot 7, so that actor wears another sheet's colours (Corvane wore a villager's red coat in Gallow). Count every palette on the map, including a scene's `spawn`s; Gallow's townsfolk are held to three palettes for this (comment in ch2.py `gallow_town()`).
- A map gets 8 OBJ palette slots (`SprPalSlot`). A 9th palette id silently shares slot 7, so that actor wears another sheet's colours (Corvane wore a villager's red coat in Gallow). Count every palette on the map, including a scene's `spawn`s; Gallow's townsfolk are held to three palettes for this (comment in ch2.py `gallow()`). Since staging r3, a palette nobody visible wears is reused first (`SprPalReclaim`, never slot 7, which the portrait face borrows), so a cast scene on a busy map can `hide` off-screen crowd NPCs to make room; `show` re-picks the shown actor's palette. Reclaim is tried before slot 7 is handed out, too. A palette that is already sitting in slot 7 (left there by an earlier cast) is moved to a free slot when matched, never reused in place: Osk's colours cycled with every face in the Hask elders' scene because h6_init's cast had parked his palette in slot 7 (staging r5). In a scene with portraits keep the visible palettes to 7: the 8th is OBJ palette 3 and changes colour while a face is up (the Tern picket's Pell, Hask's cast).
- Field OBJ palette slots are handed out per map in spawn order, but the battle and menu draw heroes with their palette id (0-3) as the slot. Both must load hero palettes 0-3 into OBJ slots 0-3 first (BtLoadObj, menu_core), or a hero takes on an NPC's colours in some areas.

- A night map whose palettes are baked (`ts.night`) must keep any colour that has to glow (fire, the lens) in a
  `ts.night_keep` palette; a tile that mixes palettes goes to the unify palette 7, which is baked too.
- The searchlight (HDMA ch1, WH0/WH1) and the lamp pools / shafts (HDMA ch3, WH0-WH3) can't share a map: ch3 writes
  after ch1 and wins. `BeamRestore` turns ch3 off on a baked map.

- A saved state restores VRAM: font or UI tiles added since the state was made (e.g. the haul bar, font.py $6E/$6F)
  are blank when a test loads an old `build/chN_end.state`. Copy them in from build/gfx/font.chr after
  `load_state`, or let the chain make a fresh state.

- Veil is two maps (`veil` north of the canal, `veil_quay` south, Dec 14). Anything that enters Veil from
  outside (the pilgrim road, the yacht dock, first-arrival scenes) lands on `veil_quay`; the Academy, the inn,
  the garden door and the frigate scene are on `veil`. Bots cross with `play_ch6_lantern.cross_canal`. The
  north map holds at most nine NPCs: the Ch6 scenes use party slots 10-11 and spawn 12-15.
- Brindle is two maps cut at the sea wall (`brindle` village, `brindle_bay` = village y - 20, Dec 15).
  Everything from the sea (the Gristle's dock) lands on the bay's pier; the stairs at x 6, 19-20 and 40 in
  row 22 are the warps. Bots: `play_ch1.to_village()/to_bay()`, or `warp_to(20, 22, 'brindle_bay')` and
  `warp_to(20, 2, 'brindle')`.
- In a painted map every curved edge costs its own tiles. Brindle's first painting (Catmull-Rom lanes,
  noise-wobbled woods, a sine cliff) cut to 2456 tiles and 804 cells; it fitted (1001, 449) only when grass and
  earth went to a 16-px period, edges to straight runs whose wobble is world-periodic, woods to cell-aligned
  masses with a 32-px clump rhythm, and every random decoration (window boxes, flower beds, thrift) to a fixed
  pattern. `/tmp`-style heat map: count each 8x8 tile (flips folded) over the window and paint singletons red.
- `early-art-r2/scripts/cap.py` from `build/ch2_end.state` shows a row of stray sprites along the top 8 lines on
  every map (leftover OAM at y 0). It is the capture, not the map.
- **Map data spilling into `$C0` ("overlapping output at C08000").** Painted towns cost ~9 KB of map data each (453 metatiles x 17 bytes), and the ep_* ending copies doubled that. mapc now shares identical metatile tables between maps; if maps overflow again, look at per-map `compile_map` sizes before asking for a bank.
- Gallow is two maps too (`gallow` town, `gallow_harbour` below the wall, Dec 15): harbour y = old y - 22
  (`ch2.HARBOUR_DY`). Anything arriving from outside (the Flats, the world-map dock, the Corvane scene,
  Durrow's `go_durrow`) lands on `gallow_harbour`; the inn, chandlery and office doors are on `gallow`.
  `gallow_harbour` is painted (tools/art/ts_gallow_harbour.py; its rows 0-3 are the wall face, painted there
  by wall_face, not copied from the town: keep the stairs at 8/24 and the ladder at 14 in both). The Corvane scene's `clear` copies ground
  cells over the slid launch: keep the harbour mud 64-px periodic and the cells it names plain (anchors in the
  module docstring). Bots move between them with `play_ch2.to_town` / `to_harbour`. The epilogue `ep_gallow`
  copies `gallow` (26 rows: `flood 25`).
- Maps fill `$B0-$BF` (then `$FC`, mapc `MAP_BANKS`) and a map's metatile table costs 17 bytes a cell kind (a painted town: ~7 KB). mapc
  shares one table between maps whose metatile lists are identical (ep_gallow/gallow, ep_veil/veil, ...): an
  epilogue copy that changes a cell kind gets its own table again and can push the maps into another bank;
  past `MAP_BANKS` mapc stops with a message.
- vc_kit ramps are global by name: a second painted scene that registers a ramp under a name another one
  uses (`tar`: the Halvard's 7 browns vs Gallow's 5 greys) silently repaints the first one, whichever module
  build_tilesets imports last wins. Prefix a scene's own ramps (Gallow: `gtar`).
- A periodic texture's details must divide its period: 6-px boards on a 64-px board texture leave a 4-px
  odd band every 64 px that reads as a seam across the room (Gristle, early-art r5).
- A painted town tileset is close to 1024 tiles: adding a prop that is not grid-snapped or a texture that
  is not world-periodic can cost 30-60 tiles at once. Check the `vc:` line of the build before committing.

## Audio traps
- Every channel of a song must have the same loop length (the compiler enforces this). Use `^` ties and rests to pad.
- Song slots are 2 KB each (field `$D000`, battle `$D800`; shrunk from 3/2.5 KB on Dec 13 to give the CC0 samples
  room; the biggest song is ~1.5 KB); the echo buffer is `$E000-$FFFF`, so echo delay is at most 4 (mml.py enforces
  both). If a Ch5-8 song outgrows 2 KB, shorten it or trade sample space back. The SPC image is over 32 KB: it spans ROM banks `$A0-$A1`, songs start at `$A2`.
- The driver's ARAM constants live in three places: `driver.asm`, `soundbank.py` (SAMPLE_LIMIT) and `mml.py`
  (SONG_BASES, SONG_MAX, MAX_EDL). Change all of them.
- Sustained parts need `q8`. The default `q7` keys off at 7/8 of every note: whole-note pads went silent
  12 % of the time (review M1). `song_report.py` lists such holes as `dips`.
- But q8 (and `ring` instruments) mean the voice is still at full level when the next note keys on, and KON
  resets the envelope instantly: a click. The driver keys off one tick early when the next event is a note. Its
  look-ahead skips duration bytes and `$F3`/`$F4` (long notes are note + ties with hold/unhold): without that,
  whole notes still clicked. Other commands before a note (volume, instrument) defeat the look-ahead, so put
  them after a rest where you can. `song_report.py` `clk` should stay near 0.
- SFX borrow the voices in the song's `#sfxvoices` (default: two unused channels, else 7 and 8). In a song that
  uses all eight channels, name two that can drop out for a moment, never the melody (boss: 6 and 8).
- Any change to audio timing (song length, driver work per command) shifts frame timing, so the RNG stream and
  every scripted fight change. The play_ch scripts must survive bad luck: heal before marginal fights, retreat
  on low HP or LP. Don't tune them to one lucky stream.
- A `#def` macro must contain as many `>` as `<` (mml.py now fails otherwise). flats' `AG` arpeggio once dropped the guitar an octave each time it played.
- A note's explicit length (`d8`) does not change the default; only `l8` does. A line like `d8 d d` is an eighth then two `l` notes.
- The channel-drift error reports lengths in whole notes ("bars" of 4/4): a 3/4 song of 48 bars shows as 36.
- An MML duration byte holds at most 127 ticks, so mml.py splits long notes into tied segments. The driver's gate (dur*q/8) used to key off each segment early, chopping sustained notes. mml.py now wraps tied runs in `$F3` Hold / `$F4` Unhold (FORMATS.md).

- A periodic decal (lava, wind streaks) only saves tiles if its period is a multiple of 8 and of the floor
  texture's period under it (flags are 16 px): skerry_1+2 went to 1049 tiles with a 32-px lava wobble over a
  16-px floor until each room got its own tileset.
- On the Mode 7 world map, the bot (playkit `sail`) path-finds over the terrain copy at `$7F0000` and steers by
  heading; `world_on` drops to 0 when it docks.

- tools/data/balance.py ignores status arts: a party-wide sleep (`Screech` on the Gale Harpy) wiped the bot in
  the emulator at 99% simulated wins. Check an enemy's status arts by hand when the emulator disagrees.
- balance.py imports enemies.py through `__pycache__`: two edits of the same size within one second read the stale
  copy. Run it with `PYTHONDONTWRITEBYTECODE=1` when sweeping values.

- Ch8 Warden phase 3 (`sing` formation) skips every hero but Mira, so a fallen Mira leaves nobody to act: the script
  `heal`s before `battle warden_song`. Keep that if you reorder the fight.
- The epilogue maps `ep_*` are generated copies (tools/maps/ch8_end.py); edit the source map or ch8_end.py, not
  assets/maps/ep_*.map. Adding maps whose names sort early shifts every map id after them (ids are alphabetical),
  which is fine for code (symbols) but invalidates saved states and old saves' map ids.

- A swinging bob's catch (clockfx.asm ClockCheck) measures its reach from the bob's home row, not its risen
  `actor_y`: at the ends of a swing the risen reach covered the wall niches and the stair column under the top kept
  lamp, and the catch script's own niche was in reach, so the party was caught again and again.

## Testing traps
- Battle lists and the foe cursor open on each member's last pick (command memory, playtest p04): a bot must move
  to an absolute row (`Play.list_to(row)` reads `bt_cursor`), never tap Down n times from the top. Ally targets
  still start on the acting member.
- Random fights the party outlevels by 6+ play `SONG_SKIRMISH`, not `SONG_BATTLE`: a tool that detects fights by
  the song must include it (playkit `FIGHT`, play_ch1, fx_shots, bd_shots, test_battle_target do).
- Holding L in battle starts the auto battle: a bot that holds L (or a recording replayed with it) skips menus.
- The player walks 12 frames a cell (was 8) since ONBOARDING C9: a bot that counts frames per step must wait for
  `actor_move` to reach 0, not a fixed 8 frames.
- An NPC with move `face` turns at random every 1-2 s: a sheet whose facings are different drawings animates for
  free (tolle_2f's note flutters; lh_base's `crates_lh` uses facing up as "toppled", set by `l_base_init`).
  PlayerInteract turns an NPC to face the player, so such a script re-sets its facing first.
- A bot that taps a direction the player is not facing only turns her (PlayerControl `TURN_HOLD`); to walk, hold it
  (`Driver.step` does, it waits for the cell to change). `Driver.face` / `Nav.talk` rely on the turn.
- **Lag frames eat presses.** The pad is read once per game loop (end of WaitFrame). If the loop's work runs past
  vblank, the game runs at 30 fps or less and a 1-2 frame tap (drive.tap) can fall between reads. Dec 14: battles ran
  at 15-30 fps (BdBuild about a scanline per line, plus EmBuild, FX and sprites), and Rime isle ran at 30 (aurora build).
  The bots lost "easy" fights and missed the Rime shrine. Measure before blaming balance: count `bt_frame` (or `hw_t`)
  per 60 NMIs, or patch `lda #1 / sta nmi_ready` in WaitFrame with a jsl to a hook that latches `$2137` and stores
  `OPVCT` (`$213D`) to WRAM (end-of-work scanline; 225+ or a wrap = over budget). Any per-line table build
  (224 lines) must be split over several frames into a back buffer.
- Enemy names become `ENEMY_*` symbols; datac.py turns anything that isn't a letter, digit or `_` into `_` (`Proctor-General` -> `ENEMY_PROCTOR_GENERAL`).
- A scripted fight takes its backdrop from the map's encounter group. A boss room with no encounters still needs a quiet group with the right backdrop (`archive_quiet`), or the fight is on the beach.
- Don't tap A blindly during battle rounds in a scripted player: a stray A picks a command the instant the menu opens. Wait for `bt_mcur` (nonzero = a menu is waiting for input).
- `balance.py` ignores statuses (poison, weak, silence) as well, so it's optimistic. The emulator playthrough is the real test.
- The bots use items in the field only through `Play.field_heal`. Long dead-end rooms need a lamp, or the bot must walk back to one (play_ch3's ossuary loop). playkit's `battle()` auto-equips the best gear first by writing WRAM, so new chest gear is used.
- `balance.py` assumes full HP and Arts at the start of every fight, so it's optimistic. The emulator playthrough is the real test.
- Test builds (`LS_START`, `LS_LEVEL`) change the ROM. Rebuild plainly before committing or running the real playthrough.
- bsnes: no WRAM access from the harness. Use taps and screenshots only.
- Nav takes the shortest path, straight across encounter ground. A scripted player that should keep to a safe trail needs waypoints along it.
- A fight on the way can eat the step into a warp: retry the walk (play_ch2 `warp_to` does).
- Map RNG changes move scattered props: a scripted waypoint can become solid. If a chapter script suddenly loops (inn, retreat), check its waypoints against `n.grid(map)`.
- A silenced hero can't open Arts (the battle shows "Silenced" and returns to the menu). A bot that keeps choosing Arts loops forever: check `b_status` bit `$0008`.
- `enemy_gfx.py` tile totals vary by a few tiles between runs (set/dict order in the converter): don't treat a small change in that number as an art change.
- Items are spent when the action runs, not when it's chosen: a bot that checks the bag per member queues the last Tonic for several members ("None left!" x3, a lost turn each). playkit counts the Tonics queued this round.
- A scripted player that presses A too fast re-triggers NPCs and shrines. Wait until the dialogue isn't `busy()`.
- **Looks use `RandFx`, game logic uses `Rand`.** Battle FX particles, NPC wander, storm flashes and title embers call
  `RandFx`/`RandRangeFx` (the second state word, rng_state+2). Anything that decides an outcome (encounters, hit and
  damage rolls, enemy choices, drops) calls `Rand`/`RandRange`. A new effect on `Rand` shifts every later battle roll and
  flips scripted fights again (docs/WORKFLOW.md "Deterministic tests").
- **Lag ate bot taps.** The game reads the pad once per game loop (WaitFrame). When a battle ran at 15-30 fps (backdrop
  parallax + FX in one frame), a 2-frame hold was never seen and the bot picked the wrong command or target. `Driver.tap`
  now holds until `pad_held` shows the button and releases until it clears; the chain prints a `lag:` line for fights
  where a tap had to wait 4+ frames. Treat that line as a performance bug, not test noise.
- **Battle RAM is `.virtual $1800` and the field reuses it.** After a fight, `b_hp`/`b_flags` hold whatever the map put
  there (a new map's data made the bots think a won fight was a wipe). Read party HP from the `chars` records
  (`Play.hp`) once the battle song has stopped.
  A fight that can be lost (`bt_canlose`, e.g. the Argus) sends the party back with HP restored, so field HP says
  "won": playkit watches `bt_result == 1` while `bt_on` is set and counts that as a loss (the seed replay runs).
- **Don't trust one scripted boss fight for balance.** A single run is one seed. Use `tools/emu/boss_balance.py` (many
  seeds from the saved first-menu state) before calling a boss too hard or too easy.

## Content conventions
- **No controls or mechanics text anywhere** (John's rule, docs/ONBOARDING.md): no "(Tip: ...)", no button names in
  dialogue (Teo's sand-yacht lesson, the Hoarfrost and Regulator tips were rewritten in character, Dec 16). A companion
  may point at a goal or a weakness in their own words; the game never names a button.
- **Every object a new player can face in the opening rooms answers A** (tolle_2f / tolle_1f: beds, wardrobe, books,
  chair, lamp, trunk, crates, table, clock, pegs, kitchen, stores, plants). The first human playtester pressed A on a
  few silent props, decided only people could be talked to, and never found the desk note that gates the lighthouse
  path. Teach by response, never by a controls tip. A story gate on a prop also needs an in-world nudge where the
  player would otherwise walk past it (tolle_2f `h_stair_note`: Mira spots the note at the stair head, `unless NOTE`).
- A formation's explicit `pos=` (enemies.py) is the picture's top-left tile, not its feet: resizing a picture
  (e.g. `painted.HUMAN_HEIGHT`) moves its feet. Auto layout (`datac.layout`) is bottom-aligned and safe. A lone enemy at least `LARGE_W` tiles wide is placed left of centre (right edge `LARGE_RIGHT`), not centred. Two or more enemies are packed (sprite review r3) so no opaque pixel lands in `datac.PARTY_ZONE` (Mira's and Pell's frames for PartyPosX 160/212/186/238; move it with PartyPosX/Feet); pictures may share tile columns where filled cells don't collide (BtSetupEnemy skips empty `$FFFF` cells). Wide beasts are drawn narrower (`painted.WIDE_MAX`) and the back row may stand up to `LIFT_MAX` tiles further back (cost `LIFT_COST` px a tile); pixels in the 16 px band left of the zone (`GUTTER`) count `GUTTER_W` (0.25) each, a soft margin (sprite review r4); `LARGE_RIGHT` is 15 tiles (x 120) since r4. 5 formations (bosses 13-15 tiles wide with an add, crypt1, vash) still can't clear it and get the placement with the fewest pixels in the zone: `python3` over `datac.layout` + `_zone_hits` lists them.
- Credits: AI-generated, Claude (Anthropic) first, CC0 instrument recordings credited by library, no human named
  (DESIGN.md 6b). Don't write "entirely AI-generated" any more: some instruments are CC0 recordings.
- All assets are made here, by code in `tools/`. Generated files live in `build/` (git-ignored); `assets/maps/*.map` are generated but committed.
- Write text in plain ASCII. The dialogue box is 3 lines, and the speaker header comes from `Name: `.
- Never describe a build as final. Milestones go in STATUS.md.
- CC0 recordings (recorded.py): several VSCO-2-CE sets name notes an octave low (C3 = middle C), and drums are
  inharmonic (timpani's heard pitch is its principal mode: set FIXED_F0). Check `python3 tools/audio/recorded.py`
  after changing a sample: a wrong octave puts the native note far from where songs play it, and a recording
  played 2+ octaves from its pitch sounds wrong (slowed attack and vibrato). Pick the source note near the middle
  of the part's range. ARAM sample space ends at `$D000`: a bigger sample means a lower storage rate
  (raise k) or a shorter attack elsewhere.
- Colour math only touches OBJ palettes 4-7. Field sprite slots are mapped n XOR 4 (SprPalSlot) so the leader is shaded
  by cloud shadows and darkness; any new code that writes field OBJ palettes must use the same mapping.
- A seamless texture bigger than 32 px costs 4 tiles per 16-px cell with no flip savings (the 64-px mud is 64 tiles,
  the old 32-px flipped block was 16). Check the tileset count before widening a ground texture.
- A stamp whose cells mix colours from two palettes is forced into one: the other colours snap to the nearest and the
  cell shows as a flat box (the Flats wet-sand patches). Keep a stamp's ground and patch in one palette.
- The driver's key-off look-ahead must step over commands: a note after `]`, `v`, `w` or a jump was re-keyed at full
  level and clicked (r3 M4). New driver commands need their operand count in `PeekLen` (driver.asm), or the
  look-ahead reads operands as notes.
- A recorded sustain looped over a whole cross-faded span warbles (its RMS swings 4-5 dB each pass). Flatten the
  envelope first and cross-fade only the last quarter of a short loop (recorded.py flatten/short_xfade_loop).
- `#dyn` writes out every loop a dynamics point falls inside: a long song can overflow its 2 KB slot (battle did with
  every loop unrolled). Put points on loop boundaries where you can.
- The recorded leads sit at 300-900 Hz: a mix of them is dull next to the synth bank. Every field song needs a
  layer above 3 kHz (song_report DARK gate).
  Which layers count (Ch5 songs): a quiet high string line (o5-o6, recorded strings) is the strongest (keeper went
  0.6 -> 3.3 % with one at v30); a fiddle double helps; the hi-hat needs v90+ to move the number and the shaker
  and music box barely do; the wind bed (ambience.py at vol 32) lifted shoals from 2.5 to 5.5 %.
- In a sparse texture the lead's own rests become `dips` (tamsin: a fife over drum and a drone had 20). Hold
  the phrase ends or let another voice answer in the gap; a snare fill alone was not enough.
- Archive rooms are painted (ts_archive.py): moving a wall, a case or the room's shape moves which cells are floor, so
  re-check every coordinate in that room (props, NPCs, chests, warps, triggers, `copytile` sources in ch4.evt and
  play_ch4's routes). `python3 tools/art/ts_archive.py <room>` draws the room with solid cells in red.
- A painted room is mirrored about its middle: anything on one half (a chart, a corridor) appears on both unless its
  rect is in the room's `mirror` keep list, and a cell on the mirrored half is `<floor>~h`, so a lamp copied across
  the middle carries a mirrored floor.
- Mirroring a painted room halves its tiles but not its metatiles: a flipped cell is a different metatile, and
  mapc allows 512 per map. The Stacks hit 565; a brass ring through empty floor costs ~50 cells, one hidden behind
  a ring of cases costs almost nothing, and straight north/south wall runs painted unmirrored (keep rects) repeat.
- A painted floor's repeat multiplies every tile that mixes floor with anything else: a 48-px herringbone took the
  Reading Room from 600 to 1600 tiles; 32x16 px costs about 10% more than 16x16. Keep floor repeats dividing 16 down.
- mapc gives an overlay prop the commonest ground of its four neighbours. On a painted room that is a different
  painted cell, so the prop shows a square of the wrong floor. Archive furniture uses combo metatiles
  `<cell>+<prop>` (ts_archive.FURNITURE) instead; lamps the scripts copytile stay plain overlays.
- Light shafts have one span per line per window: two shafts on the same screen lines must use window 1 and
  window 2. A third on those lines overwrites one of them.
- `LS_START` (build.py) drops the player on the cell even if it is solid; pick a floor cell for shots.
- The noise generator at a low clock is a random square wave: every step is a click (song_report counted 34 a
  minute for a surf bed at n17). Ambience noise sits at n26+ through the echo; crackles use a sample, not noise.
- A `w` between a note and its `^` tie no longer breaks the tie (mml.py next_is_tie skips it); before, the note was
  gated and re-keyed at the tie.
- The resume fade-in is linear in amplitude: 0.4 s sounded like a cut, because the level is within 6 dB after a
  quarter of it. Fades meant to be heard need 0.6 s or more.
- A loop's repeat rate sets the pitch: k periods in L samples plays k*rate/L. With L a multiple of 16 and only 3-10
  periods, rounding put the pizzicato +37 cents, timpani +23, marimba +10. Choose L in cents (synth.loop_fit), not in
  fractions of a period, and allow long enough loops to get within a cent.
- A recorded sustain loops one moment of the player's vibrato: that moment can be 10-20 cents off the note's
  average. recorded.py tunes against the pitch the loop actually plays (played_cents), not the detected average.
- Never "detune" a component inside a short loop: dc cycles in k periods is 1200*log2(1+dc/k) cents, a semitone or
  more at k=7-20 (choir, pad and accordion were note clusters). A chorus needs two voices (`y`), not one loop.
- Glockenspiel and drum overtones are not harmonics: measure their pitch on the fundamental (FUNDAMENTAL_ONLY).
- The DSP pitch register stops at about +24 semitones over a sample's native note (PitchTable clamps at $3FFF):
  higher notes play flat. mml.py refuses them.
- Our checks were all levels and spectra: nothing measured pitch until the owner listened. Run tuning.py.
- A sample stored at 13-19 kHz and played near its own pitch leaves mirror images of its top octave above its
  Nyquist (the Gaussian interpolation is a weak filter): fizz at 8-12 kHz. recorded.lowpass cuts the stored sample
  at 0.36-0.46 x its rate. Compare an instrument against its recording at the recording's own pitch, not at the
  native note (that is k semitones higher).
- A q8 held note followed by the same pitch (`f+ f+` at l1 in a pad, cello or strings) re-keys and song_report counts a
  click; write a tie (`f+ ^`). Legato strings melodies at o6 also click at note changes (25 ms gate dip): give the
  high line to the fiddle. `#dyn` unrolls every loop, so it can push a song over its 2 KB slot: drop it for
  explicit `v` steps if so.
- The recorded trumpet (`brass`, attack 15 = instant) clicks on legato re-keys when it leads high (o5-o6, +11..+20
  over its recording): frigate had 1.4 big clicks/min. A brass lead an octave lower (o4) with a fiddle double on top
  measured 0. `q7` changed nothing. A `w` slide takes at most 255 ticks (a 3/4 bar at 144 ticks x 2 is too long).
- `#dyn` unrolls only the loops a point falls inside: split long drum loops (`[..]48` into `[..]16 [..]8 ...`) at the
  section bars you give `#dyn`, or the unroll costs hundreds of bytes. A loop that sets `o` refuses to unroll.
- order.txt: songs it doesn't list get ids in name order after it, so when appending earlier unlisted songs keep
  their name order (proctor sits between keeper and shoals) or their ids shift.
- Glockenspiel (`musicbox`) and tubular bell are judged by tuning.py only up to +12 over their recording; write them
  an octave lower than feels natural (o5 for the glockenspiel). At o6 with k5 the Rime melody had a 5 kHz centroid.
- ts_seabed builds `seabed` (Flats), `seabed_road` (pilgrim road, daytime) and `seabed_shoals` (the Shoals: `road` is
  true for both road sets, `shoals` only for the Shoals; Flats pieces the Shoals need are gated `if not road or shoals`).
  Palette 2 slot 1 is I_OUT (outline), SCRUB is slots 2-5: recolour `pal[2:6]`, not `pal[1:5]`. `isle_b` has its
  own texture (`ts.add('isle_b', ...)`): change it with `isle`'s, or plain squares show along slope faces.
  A 16 px texture with one strong feature per tile (a lost slab, a dark sunk slab) reads as a grid at map scale:
  put such features in the map (overlays, holes) instead.
  Anything added to `build_seabed` or to a
  stamp in `BOTH_SET` changes the road too. Gate Flats-only art with `if not road`. Palette 1's WET slots (8-9)
  are recoloured for the Flats only (damp mud); the road keeps the originals for its wet_tex stamps.
- A mirrored stamp (`pic(flip=True)`) mirrors its painted ground border too, which breaks the 64-px crack network:
  put plain mud back in the border cells whose lower tiles equal a mud cell (ch2.flats islet loop does this).
- In ch2.flats, `cx, cy` hold the cave exit used by the trail: don't reuse them as loop variables.
- The seabed (Flats) tileset is near 1024 tiles (1008 after art r6): anything new must free tiles first (metatile-only combos, flips).
- Flipped stamps are free in tiles but not in metatiles: giving every Flats stamp four orientations hit
  "624 unique metatiles (max 512)". Check `mapc` output after adding orientations.
- Moving stamps beside the Hollow can block the walk from the east to the south exit (68,55): the build's reach check
  catches it ("trigger ... unreachable"). Keep x 65-68 open below the ring.
- A seabed tile can't mix palette 1 (mud) and palette 2 (island/cliff): "tile uses several sub-palettes". Painted
  island cells use the stone-tinted mud (`imud`) for their ground.
- Squeezing a 32-px face texture into a few pixels point-samples its 1-px lines into stray dots: hollow_caps
  draws a lowered face from fractions (face_px) instead. The Flats is at 506/512 metatiles and 1019/1024 tiles.
- `ts_seabed.HOLLOW_CAPS` is painted over fixed map cells: if the Hollow ring moves, `ch2.hollow_caps` asserts;
  re-dump the cells and update the spec (and `CAP_LIP`/`CAP_TCOL` if the east wall's run moved).
- A 1:2 cliff wall shows only a thin kerb from the 3/4 view (its face is ~12 px wide): where a face must read, use 2:1.
- Cloud shadows (clouds.py) must stay at most 64 lines tall: CloudBuild drops a cloud whose top row is more than
  64 lines above the screen, so a taller one vanishes while its lower part is still on screen. Widths up to ~250
  (signed-byte offsets).
- HDMA mode 3 writes p, p, p+1, p+1. At `$0D` that is BG1HOFS x2 then **BG1VOFS** x2, not BG2HOFS: the flood
  ripple wrote a horizontal scroll into BG1VOFS and drew a black bar across the crypt. To ripple two layers'
  H-scroll you need two channels (or mode 2 per layer).
- Our assembler tracks the A/X width by position in the file. A local `jsr` subroutine placed after a routine's
  `rtl` is assembled in whatever width the code above it ended in, so `lda #0` came out 3 bytes in an A8 caller
  and wrecked the table. Start such a subroutine with an explicit `A8`/`A16`.
- A colour-math light shaft is invisible over busy, high-contrast art (rubble, plank seams): the scriptorium shaft
  was there (diff of the frame with CGADSUB poked to 0 showed it) but read as nothing until it fell on plain floor.
  Land shafts on calm floor, and use `BRIGHT` in tools/art/shafts.py for dark floors (adds to SUN_R/G/B).
- Pattern 'mirror' (hash-mirrored block columns) is seamless in the joints but the mirror axis reads as a seam
  of symmetric stones (art-r8). Prefer a taller block; the abbey went to 128x96 after splitting the tileset.
- To light only real floor with colour math, add the *sub screen* (CGWSEL bit 1, BG1 on TS) instead of a fixed
  colour: the void is black, so it stays black, while a fixed-colour add turns it grey (crypt surface line).
- Never seed art (or anything that lands in the ROM) with `hash()` of a string: Python randomises it per process, so every build differed (enemy_art.py did this for the Ch6-8 placeholders). Use `zlib.crc32`. Two plain builds must give the same ROM.
- Backdrop ids are positions in `backdrops.ORDER` and `datac.BACKDROPS` (two copies of one list: keep them identical). Rename a backdrop in place (Chapter 6 turned ember/frost/glass into skerry/rime/lantern) and fix the `ENCOUNTER_GROUPS` strings; append new ones at the end.
- A painted tower window is a transparent hole: anything painted into it before `tower_room()` is cleared. Paint the outside view after, inside the returned window mask (`only(s, win, painter, ...)` for painters that paint everywhere, like `clouds`).
- Painted fort furniture (ts_fort `dress`): every tile that mixes palettes goes through `Tileset.unify` into the
  tileset's one palette 7, so many mixed tiles across rooms crush each other's colours (a navy rug turned the map
  table's wood red). `_dress` folds each tile's piece pixels to one palette and rugs count as floor; keep dressed
  rooms one per tileset. DARK of gold is red in the cloth palette, so `_dress` maps gold shade to grey.
- The same width trap inside one routine: a label reached only by a branch from A8 code but placed after an
  A16 `bra` is assembled as A16 (`lda #$10` came out 3 bytes and the Argus fight went black). Put `.a8`/`.a16`
  on every such label (bt_mode7.asm `@turret`).
- In a battle, `BtTint`/`BtUntint` (bt_action.asm) write CGADSUB/COLDATA around every art and clear CGADSUB
  afterwards: any standing colour-math effect (the Argus turret) must be re-asserted each frame (`BtM7Tick`),
  and must clear its CGWSEL window clip while a tint runs, or the tint shows only inside the window.
- MapGet clobbers X: save the actor index around it (`phx`/`plx`), as SightCheck does.
- The follower takes the highest free actor slot, so a scene that spawns the same character must `hide follower`
  first (f5_argus), and `spawn 15` during a follower's stretch would overwrite it.
- play_chN reading time counts each text op once per pass of `scr_ptr` over its `ScrT_n` label; a script that
  re-reads a box in a loop counts it each time, like a player would.

- **HDMA ch2 is shared by the flood and the Mire fog.** WaterRestore with no flood used to clear ch1 and ch2; it now
  clears ch2 only when `fog_lv` is 0, and LightRestoreCore clears ch2 itself before choosing a light mode. A new
  ch2 user must fit that order (LightRestoreCore, then WaterRestore, then BeamRestore).
- **Fog colour math is a plain ADD on BG1/BG2/OBJ/backdrop** with the colour window (window 2 = inner lantern circle)
  blocking it. Thick fog masks BG1/BG2 (not OBJ) outside the outer circle, so what shows there is colour 0 + the bank
  grey: @fog sets colour 0 to `FOG_C0` and `fog_was` puts it back to black on the next non-fog map. OBJ palettes 0-3
  get no math, so wisps and lamp sprites in those palettes stay vivid through the fog.
- **A map init, NPC or trigger script must end with `end`, never a top-level `ret`.** `ret` with no caller pops
  garbage and runs it (it started a garbled battle on entering the Veil Lantern). `ret` is for scripts that are
  only ever inlined by `call`.
- **`DrawMetatileNow` (MapSet, script `copytile`) queues `mt_buf` by address.** Two cells in one frame used to
  both upload the second cell's words (the Mire's sawtooth boards, wrong mirror tiles). It now waits a frame when
  `mt_buf` is still queued. It is now a ring of `MT_SLOTS` (8) cells at $1680, at most `MT_PER_FRAME`
  (2) a frame, so N copied cells take N/2 frames. 4 a frame (16 queue entries) overran vblank on entering the gear
  pit (its init copies many cells while its colour cycles queue CGRAM): the backdrop colour went bright green: still keep big swaps behind a
  short fade or white glint, or the redraw shows as rows changing.
- **Script `shake` (OpShake) scrolls the BG layers only.** Sprites stay put, so actors seem to slide over a shaking
  floor. Use it where no one is standing still on screen, or leave it out.
- **A beam set may hold at most two spans per 2-px row** (HDMA ch3 has two windows). ch6_lantern checks every mirror
  state; three beams crossing one row need a block cell to cut one short.
- **The map flags byte is full.** Flags 1-128 sit in header byte +5; `storm` 256 and any newer flag go in the high flags byte at +31 (mapc writes `fl >> 8`, map.asm ORs it into the high byte of `map_flags`). Test such flags in 16-bit A (`and #256`); an 8-bit `bpl`/`bit` only sees bits 0-7 (fog 128 uses that).
- **Painted-room alternate cells must sit above (lowest row the player can stand on) - 7.** ch6.room_map uses the
  first plain-floor row; in the Mire the floor near the stair is peat (not plain), so ch6_mire.room_map takes the
  door row instead. Get it wrong and the copytile sources show on screen.
- **A fog map's lantern disc has no colour math**, so on a bright scene with thin fog it reads as a dark disc (a
  shadow) round the player. Keep fog to dark rooms; the Mire isle is not a fog map for that reason.
- **`sta` sets no flags, and a subroutine that ends in `plp` hands back the caller's flags**: `jsr FogLevel / sta fog_lv /
  beq` branched on stale flags (fog maps with every lamp lit went dark). Re-load or `cmp #0` before branching.
- Painted outdoor rooms (fort/tower kit): every cell on an organic edge or inside a noise zone is unique, so tiles
  run out fast (Hask went from ~830 to 1318 with curved boardwalks and inlays). Measure with build_tower per change.
- SPC700: POP and MOV dp,A (and MOV dp,X/Y) set no flags. A `bpl`/`beq` after them tests whatever set the flags
  before: reload (`mov a,dp`) or `cmp` first. This made every vibrato bend only downward, 30-50 cents.
- A recorded note is pitch-checked on its held part, but the player scoops into it (brass 90 c flat for 100 ms):
  the instrument plays only the first ~0.13 s before its loop, so that scoop is in every note. The loop is cut as
  whole periods of f0, so the recording under it must sit on f0 exactly, not on its own average with vibrato:
  otherwise the phase jumps at each seam (a 20-30 c blip every loop). recorded.flatten_attack does both.
- Fixed-step note timing in a long emulator render drifts (the driver tempo isn't exactly the nominal bpm):
  after ~15 instruments tuning.py was reading the release of one note and calling it drift. Find each onset.
- An instrument with `div=2` (kick, snare, tom) is stored at half rate and its native note is an octave higher
  (72): play it at o5 to hear it as designed. The snare at o4 sounded an octave low with no crack for months, and so did the `hit` SFX (the commonest sound in a
  fight, -35 dB A-weighted) until Dec 14. In an SFX a drum sample alone stays quiet as heard: a noise burst (`n`) gives it its bite.
- double_lead.py's transpose goes on the `@inst` line; it once landed on a leading comment and did nothing.

- **Generated data labels share the code's namespace.** m7world.py writes `WorldCreep:` (and every other `World*` table) into build/gfx/world.asm; a code label of the same name in world.asm fails with "symbol redefined". Name routines `...Tick` / `...Setup`.
- **Field flood + map init.** `stz water_on` / `stz rise_rate` run on every map load (field.asm), so a flood that should carry on across maps (Interlude A) is set again by each map's init script (`flood ROW` then `rise`).
- **Painted tower rooms: one lamp Piece is ~130 tiles.** skerry_3 + skerry_top together hit 1247 tiles; a lamp room
  wants its own tileset. Basalt flags from random voronoi points make thin spikes; use fixed jittered points.
- **Mode 7 M7SEL `$C0` also fills the sky.** The lines above the world map's horizon point off the plane too, so a
  plain `$C0` paints character 0 over the sky gradient. world.asm switches M7SEL per line (HDMA ch6): `$80` above
  `WORLD_HORIZON`, `$C0` below. m7world.py swaps the rim's commonest tile into character 0.
- A bell is heard at its nominal partial (about 2 x the written note), not at the series a harmonic fit finds: the
  closed-loop retune tuned the bell 27 c flat by ear. pitch.instrument_pitch measures PITCH_PARTIAL instruments on
  that partial; use it, not harmonic_pitch, wherever an instrument's pitch is judged.
- A formation with `song=` plays it itself: a `music boss` line before `battle` starts `boss` and then cuts to the
  formation's song a frame or so later.

- An enemy battler's `b_luck` holds its level (BtSetupEnemy), not luck; the victory XP gap scale reads it. Item ids are list positions in gamedata.py: append new items, never insert.
- SFX are judged by peak level, but a sound that is all 20-60 Hz peaks high and is silent on a TV: check
  `song_report --sfx`'s A-weighted column. The kick, tom and snare (div=2) are an octave lower per octave under o5.
- A battle in a script returns to the map's song before the next script line runs, so `music X` after `battle`
  used to let the map song play for half a second. OpBattle peeks past setflag/clrflag for that `music`
  (OP_MUSIC is hard-coded in script.asm; tests/test_script_ops.py keeps it in step with scriptc.OPS).


- Song loudness is set per song with `#gain` (dB) against the bands in tools/audio/loudness.py, measured over 90 s
  (`song_report.py --loud`). A 60 s render reads 1-1.5 LU quieter for songs that build (corvane, shoals), so always
  measure at 90 s. A `#gain` that pushes any v or w over 127 is a compile error, not a clamp: lower the loudest v.
  Fights sit about 12 dB peak-over-LUFS, which is why the boss band stops at -14 LUFS (peaks reach -1.3 dBFS).
- Legato strings at o5-o6 click at note changes even quietly (corvane's soft double at v40, q8 or not); put a high
  doubling line on the choir or the fiddle instead.
- Field sprite hand touches (`CUSTOM_FRAMES`) patch fixed pixel rows, so anything that moves rows (the walk bob)
  must run after them: `sprites.sheet_frames` does. A hooded face's eyes sit next to the hood outline at x 5/10 and
  vanish into it: `make_body_frame` moves them to x 6/9 for `hair='hood'`.
- Battle party slots must not overlap even mid-attack: the step-forward moves a member left by 14 px. Changing
  `PartyPosX` or the step means checking the right column's strike against the left column (sprite review r1).
- The enemy formation tile budget is 384 tiles (BT_ENEMY_TILE0 = 640); painted normal enemies of ~60x60 px cost
  40-90 tiles, so a three-picture formation fits, but keep new ones near that size.
- `TextClose` returns with A clobbered when a text box was open (it only keeps A when none was). Save an op's operand across it (OpShop: every shop after a line of dialogue opened shop 0, Brindle's stock, until the economy pass).
- **Emulator states from an older build scribble battle colours.** The window-gradient HDMA table pointers (ch4-7 then,
  ch4 since battle FX r1) are set only by WinGradSetup (boot, world map). A `.state` saved by an older build keeps the old pointers; when bank
  `$80` code grew by a non-multiple of 5 bytes the channels read the gradient tables misaligned and wrote junk to
  CGRAM every frame (green/red patches over the backdrop, not fixed by a palette upload). BtInit now re-arms them
  (`WinGradSetupL`). Any channel set up once at boot has the same trap for capture scripts that load old states.
- **The world map's camera distance is in code too.** WorldCamera (field/world.asm) offsets the camera by
  M7Sin * BACK / 256; it used `ror` for BACK = 128. Changing m7world.YACHT_BACK without it puts the yacht off
  its own cell (it floated over the plane edge).
- **k-means over a painting makes Mode 7 mush.** 16,384 painted cells into 256 chars averages every char;
  a per-pixel repaint still gave 10,599 distinct blocks. Design the chars (class bases + corner transitions)
  and place them by key (m7world.kit_cells).
- **Combo metatiles for props on a big ground block.** A prop drawn over a 16 px ground tile breaks a 64 px
  block's cracks; ts_village adds `bay<xy>+<prop>` (the prop's upper layer over the exact block cell), no tiles.

- **Sliding ice and the bot's nav.** The nav grid (tools/emu/nav.py) knows nothing of `MT_ICE`: `p.go()` across ice
  ends somewhere else. Drive ice rooms with explicit taps and wait for the player to stand still (play_ch6_rime.py
  `slide`/`settle`); a random fight mid-slide is fine, the slide resumes after it. Keep shrines and NPCs off the ice
  (an NPC on the ice is a pillar the route did not plan for) and re-run the dead-end check when a pillar moves.
- **Same-name cells in a painted room are separate metatiles.** `room_cells` names every painted cell by position, so
  a floor sheet laid over 200 cells costs 200 metatiles (512 per map). Shared cells need their own names in the
  layout rows (ts_tower_rime `lay_ice` letters `A`-`P`).
- **`vc_kit.add_ramps` names are global.** Every painted kit registers its ramps in one table at import, and a
  later module with the same name wins: ts_brindle's grey 4-step 'tar' silently replaced the Halvard's warm
  7-step 'tar' (col clamps the index), so the gun deck went grey only in the full build, not when ts_halvard
  ran alone. Prefix a kit's own ramp names ('htar', 'cwat').
- **Combos on a rug punch holes in it.** mapkit.floor_field turns props on boards into `fw..+<prop>` combos;
  a combo is a plain cell to mapc, so a table on a rug became a board patch and the rug auto-tiled round it
  (a U). Props with a terrain neighbour stay overlays: mapc's overlay ground vote puts the rug under them.
  The same vote cuts the other way at the rug's edge: an overlay just outside a rug (a shelf above it, a
  dresser, a table end, the door mat) with only one plain board neighbour ties and takes the rug as its
  ground, so the rug auto-tiles as if it continued and its border opens at that corner (Veil study, r4).
  Keep overlays off the cells round a rug's edge.
- **Bayer is out (STYLE_GUIDE).** Use artkit.cheq(x, y) in `cheq < g` tests: none / 50% checker / solid,
  so a ramp becomes a one-step checker band. A constant threshold (`bayer < 0.55`) is a dither fill.
- **Art changes shift the bot's RNG.** Map/tile changes change load timing and so later fights. play_ch6_mire
  near-wiped on mire4 at L31 after an art-only change; heal_at now limps to the shrine with encounters held
  off (logged) when two or more are down. Watch for that log line: it means Mire floor 1 is tight.
- **Backdrop floors: no diagonal lines.** The floor below the horizon is converted for the perspective
  scroll, so a long diagonal (spokes of a floor rose, a slanted inlay) comes out as a zigzag. Use rings
  (ellipses) and horizontal bands; the Archive backdrop lost its spokes for this.
- **Field vs battle colour check.** Compare in-game shots, not map renders: the night maps are tinted by colour
  math and the Mire by its fog (milestones/towers-r1/scripts: cap.py fields by warp poke, capbt.py one forced
  fight per backdrop from a hask boot, pairs.py the numbers). Target |dL| and |dS| <= 0.12.

- Art names are one namespace: `datac.ART_INDEX` is keyed by name over party and enemy Arts together, so an enemy
  Art can't share a party Art's name (it would steal the index). The monks' heal is `Tend`, drawn with Mend's FX
  (`battle_fx.ENEMY_FX`). Enemy Art target `ally` (5) = `BtRandomEnemyTarget` (any living enemy, itself included);
  a heal on an undead target deals the same amount as damage (BtHeal), whoever casts it.

- Playtest r2: a container-looking prop (crate, barrel, shelf) that says nothing reads as *broken*, worse than
  no prop. A painted map's edge that shows open grass or a road running off it reads as a way on: close it with
  woods (ts_brindle WOODS). A prop drawn inside a wood mass that the player can see but not reach reads as a
  secret: make it reachable or don't draw it. A sprite whose bottom edge pops between frames reads as a glitch.

- `ai2` (half HP): a boss shows the change (BtPhaseSignal); a non-boss instead acts on the *first* entry of its
  ai2 table once, the first time it is under half (deterministic, used to teach: the Brine Slime's Tonic). Put the
  teaching action first in a non-boss's ai2.
- A map exit that is a bare floor cell on the map's edge is invisible to a new player (p02: 15 minutes lost next
  to it). Every exit needs a shape: a door, stairs, a `hole`, a `ladder` or a cave `mouth`.

## Battle effects (battle FX r1, Dec 14)
- **`world_on` stays set during a fight from the world map** (scripts and the bots read it as "on the world"),
  so world-only NMI work must check `bt_on` too (set by StartBattle after the transition, cleared before WorldReenter): the NMI wrote `w_bank` into ch1/ch2's source bank, and the
  battle's parallax read garbage and its sky gradient scribbled CGRAM (garbled party, magenta horizon; the Rime
  bot's first sea fight). BtInit also resets OBSEL (the world uses 16x16/32x32 sprites),
  BG12NBA/BG34NBA/BG3SC and M7SEL to the field's values.
- **The CPU multiplier's operands are 8-bit.** `$4202`/`$4203` take 0-255; 256 is written as 0 and the product is 0.
  FxGrow returned 256 at full size and every letterbox/column vanished after 8 frames. Cap scale factors at 255.
- **bt_fx.asm scratch `fx_s`:** the particle spawner owns `fx_s+0..+14` (`s_x`, `s_y`, `s_n` = +4/+6/+12); window
  shapes and the death shred use `+16..+28`. Reusing `s_x`/`s_y` as line counters inside a shape broke the dissolve.
- **Art shapes and death dissolves share W1/W2.** FxShredLines would mask the boss inside a ray shape; a dissolve
  now pauses (BtUpdateEnemyPals) while `fx_wk` is set.
- **A whole-screen `tint` must be `untint`ed before `end`.** bd_generic left ADD white on through victory.
- **Old save states and HDMA:** a state saved before the window gradient moved to one channel still has ch5-7 on,
  pointing at the old tables: the field turns garish. Fresh boots are fine; capture tools must clear `hdmaen_shadow`
  bits 5-7 before the first frame.
- **FxWave's amplitude must not live in `s_n` (fx_s+12)**: the line loop counts in fx_s+12, so the wave grew with the
  line number (a diagonal smear once bt_motion read FX_WAVEH). It is fx_s+16 now.
- **The sink is per line only** (FX_WAVEV via bt_motion's EmBuild); FxQuake must not also subtract it from
  bg1_vofs or the boss sinks twice as far.
- **Clear `coldata2/3_shadow` before an entry wipe**: a map's own tint channels otherwise colour the white burn.
- **An added tint vanishes on pale backdrops** (archive, crypt, belfry: colours near 31 saturate). Light shapes
  (Lighthouse, Radiance, Prism, Glare) now SUBTRACT outside the window (`CW_OUT` = CGWSEL `$20`) so the shape keeps
  the backdrop's own light against a dimmed stage.
- **Whitening must be proportional** (`BtLighten`: each component moves k/32 of the way to 31). Adding the same
  amount to R, G and B saturates them at different times: the enemy passed through mint and salmon bands.
- **A full `paltint` flattens a picture** to one colour: the Hermit King's sink left a hard brown silhouette. Use it
  only with a shatter/erase right after, or not at all.
- **A battle frame has ~255 lines of CPU after the NMI, and the idle loop already spends ~160** (Dec 15
  profile: sprites ~95, BdBuild 48-70, EmBuild 5, NMI ~10). Big spells ran at 30 fps (48-67% lag frames) until:
  rays build one ray a frame at 2-line steps and clear each buffer once; the other shapes stop rebuilding after
  frame 10 (static by then) and columns fill with `FxSpanRun` instead of a `FxSpan` call per line; FxWave computes
  64 lines and copies (its sine repeats every 64 lines); EmBuild's wave loop writes 4-line entries; the hit flash
  fills white / copies the ROM palette instead of per-colour maths; OamPut skips the high table for small on-screen
  sprites; and WaitFrame skips BdBuild's quarter when it starts after line 150 (it waits a frame instead of missing
  vblank). Now 3-21% during the heaviest Arts. Measure with source probes (scanline stamps) rather than NOP tests:
  no single routine is "the" cost, they add up. Per-line work costs ~0.4-0.6 scanline a line; per sprite ~0.7.
- **Round 4 (Dec 15) took the last big Arts under 5%** (Radiance 2%, Gust 3%, Riptide 4%, Lighthouse 0-1%):
  FxWave builds a 128-entry `sin*amp` table (`FX_WAVET` `$7E8E00`) only when the amplitude changes and looks lines
  up from it; the ray builder draws both rays in one mirrored pass (ray 2 = `2*mid` minus ray 1), split in two
  halves on alternate frames (`fx_racc` carries the accumulator). FxShRays' scratch must stay clear of `fx_s+26`
  (FxWindows' dissolve count) and `fx_s+30` (no-publish flag).
- **Battle FX review r3 fixes (Dec 15, round 5):**
  - `paltint` used to recompute its 16-colour lerp every frame forever once finished: after Arm of Frost's shatter
    the arms fight ran at 50% for the rest of the fight. FxPalTint now stops at the end and steps every other frame.
  - `FxTargetsMid` left FxDivS's quotient in A, so rays and cones sat at the SUM of the targets' x (Lighthouse's rays
    were off screen; Radiance's sat right of the enemies). FxDivS returns in A: store it.
  - WaitFrame ran the field's `LightBuild`/`CloudBuild` in Mode 7 battles (em_on 0 and ch3 on): half of every
    Warden frame. Skipped while `bt_on`.
  - A template's frame count must not pass its shape's frames (frame k = tile + 2k): `boomsmoke` asked SMOKE for 3
    of 2 and drew a flame's foot over an icicle ("blue cup"). battle_fx.py asserts it (SHAPE_FRAMES).
  - Enemy hit flash (t5 >= 32) is `(c >> 1) + 15` per channel, not a `$7FFF` fill: flat white silhouettes.
  - Particle dx/vx are mirrored for an enemy caster (FxMirror), tiles are not: an enemy muzzle needs `MUZZLER`
    and a negative dx. Guns' plain attacks use FX_HIT_GUN (`GUN_ENEMIES` -> EnemyHitTable, which also holds the arms' ARM_HITS and their arrival frames).
  - A hero's damage number is centred on b_x, top at b_y - 28 (over the head): with the heroes 24 px apart the old
    `b_x - 12` at foot level landed on the neighbour (sprite review r3).
  - The battle fades in over 8 frames (its own loop in StartBattle); the black before it is BtInit's load time.
- **Battle FX review r4 fixes (Dec 15):**
  - `mosaic` and `wave` act on all of BG1, i.e. every enemy: a boss death beside living enemies (gun deck) must
    use slot-only ops (`shred`, `sink`, `paltint`, `flashslot`). bd_generic no longer mosaics.
  - A white-out tint is ADD_STAGE (BG1 BG2 backdrop), never BG3: the windows washed white and popped back.
  - No boss-intro letterbox: with the status box below, a lone top bar read as a missing strip of backdrop.
  - BtDrawMember uploads one hero frame per video frame: BtInit now draws + flushes the queue NB_PARTY times so
    every hero is in VRAM before the fade-in (boss entries showed shadows only for ~16 frames).
  - EmBuild's wave/sink path wrote one HDMA entry per line (~100 lines of CPU): it now merges runs of equal
    wave/sink bytes, so a sink alone costs a few entries. BtLerpEnemyPalL multiplies in hardware (the add
    loop ran up to 32 times a component). Corvane's yield was at 30 fps from both. FxPalTint also steps every
    4th frame and lerps half the palette a frame (colours 1-7, then 8-15: BtLerpEnemyPalL's range is
    fx_s+26..fx_s+28); a whole lerp + upload in one frame still lagged once a step.
  - Critical hits use a 1-frame warm ADD_STAGE tint, not `flash`: an enemy's all-target Cannon crits washed the
    screen near-white once per target (two strobes 8 frames apart; Ch7 tower art r4, photosensitivity).
- **Mode 7 battles and FX colour/mosaic (Ch8 art r7):** BG1 is the Warden's (or Argus's) Mode 7 plane, so the
  `mosaic` op does nothing there (it broke the face into blocks). In the Warden's phase (formation flag 4) an
  additive `tint` is dropped: it replaced the ring's colour math, and BtM7Tick then added the ring gold over the
  whole face (yellow wash on Tick, Blaze). Subtract tints still run.
- **Battle entry and results panel timing (Dec 15, round 6):**
  - The entry iris's per-line divide + multiply took ~1.1 frames at big radii, so it ran at 30 fps (47 frames for
    24 steps). `FxIrisRows` now keeps the half-width with adds only (D = r^2 - d^2 - hw^2) and writes its own
    mode-1 table of 112 two-line WH0/WH1 entries: ~130 lines a frame, 60 fps. Even one entry per line cost ~220
    lines (one loop pass is ~1 scanline on this CPU): halve the rows before tuning instructions.
  - BtInit's black (~19 frames normal, ~23 boss) is mostly the backdrop LZR unpack (~7), the song upload (~4,
    SpcPlaySong), the status draw (2) and the 2 settle frames. Don't start the song earlier: the bots detect a
    fight by `spc_song` and seed it there.
  - The boss tear dims its full white to black (inidisp 15 - 2 a frame) instead of holding white and cutting.
  - The boss tear's opening burn must rise, not cut (Ch8 art r29: navy to full red-orange in one frame, 3/3): it
    peaks at 15 (FxTearBurn), frames 0-7 ease from the map's own colour math (saved at FxTear start), and a
    half-add tint (night) keeps the half bit for the whole tear so the scene doesn't double in brightness.
  - The results panel's count-up rewrites lines 0-1 every frame, and the VWF upload is a single lo..hi range from
    the lowest dirty tile, capped at 48 tiles when the BG3 map goes up too: lines below never got their turn until
    the count stopped (half-drawn rows). Sync (`VwfSync`) after drawing the rows, before any per-frame redraw.
- **`flash` is a white wash of the whole screen**: keep it for magic. Guns use a warm capped add instead
  (`tint ADD_STAGE CW_ALL 12 6 0`, 1 frame) with a muzzle flash at the caster (`emuzzle`/`MUZZLER` faces right
  for enemies; `muzzle` faces left for the party) and drifting smoke (`esmoke`): FX['cannon'] (Ch7 art review r2).
- **`flashslot` on a boss makes a flat white silhouette**, and heal motes read as green "healing" on an enemy:
  song verses and Orla's release use glimmer sparks and a mild screen `flash` instead.
- **The party hurt flash tints the hero's own palette in place** (FxHurtTint, called from BtDrawMember): while
  `b_hit >= 14` (the first 3 of the hit's 16 frames) OBJ palette 0-3 is saved to `$7E8F00 + hero*32` and colours 2-15 go
  half way to white (outline colour 1 untouched), then restored. The old shared PAL_HURT averaged all heroes' colours per
  index, and the later red casts read as a flat red silhouette (reviews r3, r4).
  Anything that rewrites hero palettes mid-battle must happen while no hero is flashing, or it is undone on restore.
- **Screen tints and flashes stop at the stage (FX review r4 "window wash").** HDMA ch7 writes CGADSUB per line
  (FxMathHdma: `cgadsub_shadow` down to FX_STAGE_BOT = 152, then 0), so colour math never reaches the status
  windows; FxOff clears ch6 and ch7 (`and #$3F`). Mode 7 fights don't use it (their ch1/ch3).
- **Every normal enemy death ran at 30 fps** (Archive fights 11% lag): the dissolve cleared 224 window lines and
  ran FxSpan (~1.5 scanlines) per picture line, and BtLighten re-whitened 15 colours (~80 scanlines) in the same
  frame. Now, once a dissolve-only table is up, odd `bt_frame`s clear the back buffer (not shown) and re-whiten,
  even ones shred and show it; FxShredLines walks an 8.8 position (no divide per line), skips the lines it keeps
  for sure (position >= p*4/3), gathers hidden lines into FxSpanRun runs and stops testing once a line is hidden
  for sure (bottom up). Measure with per-part scanline probes over a chain fight, not the NMI PC sampler: the
  sampler only shows where a late frame ended (OamPut), not what made it late.
- **Div16 uses the hardware divider** when the divisor is < 256 (damage digits divide by 10); the shift loop is
  kept for bigger divisors. The victory count-up redraws its numbers every other frame.
- **Clearing popups doesn't clear OAM**: only BtDrawSprites rebuilds it, and nothing ran a battle frame between
  BtActionEnd and the next caption, so numbers hung into the next action (FX review r4). BtActionEnd now clears the
  popups, hides the caption and runs one BtFrame. Hero numbers 2 and 4 sit 14 px lower (party-wide heals).
- **Mode 7 fights (the Warden's face) ignore mosaic and additive tints, and have no stage-only colour math** (ch7
  is the battle CGADSUB table only outside Mode 7): a `flash` there whitens the windows too. Give each Warden Art its own
  move of the face with `m7jolt` (Tick snaps, Gaze leans in, Starve draws back, Last Light falls away and rushes in,
  Pendulum sways, Rewind turns back); the face phase ends (FX 'stop') with shards and the face held far away (ease 8).
  Don't turn the face for long or by much: the numerals jag (art r7).
- **A results page redraw goes off the map first** (VpLevelPage: DrawWindow, draw, VwfSync, VpShow): the canvas
  uploads over a few frames, and the first level-up frame showed the new header over the old rows (review r5).
- **Damage numbers that would cover a live one drop 14 px** (BtShowNumberOn, up to 3 rows): enemies standing close
  printed "763763". A heal on a hero redraws the status row when its number pops (it waited ~40 frames).
- **BtActionEnd closes the caption before BtBossDeaths**: it stayed up through a boss's whole exit.
- **The Warden's face phase ends dark**: FX 'stop' keeps its SUB tint into the fade-out (untinting brought the full
  gold face back for a second), and ch8.evt sets `tint night` before `battle warden` (off again before the song) so
  the field comes back dark too.
- **Captions and the results panel are filled unseen** (VwfPrep, VwfSync), then DrawWindow + VwfMap put box and text up
  in one BG3 map upload: drawing the box first showed it empty for 2-4 frames (FX review r4).
- **The hero hurt flash is 2 frames a quarter of the way to white (`c - c/4 + 7`), then 4 an eighth (`c - c/8 + 3`)**
  (FxHurtTint). Half-white halved the shading, and any red cast goes magenta-flat on night stages, whose colour math
  reaches the heroes (pal_buf is warmer than the screen): "Pell is a solid orange silhouette" (sprite review r5).
- **The boss tear's mosaic is a fine grain (size 0-4)**: blocks up to 16 px read as a crude pixelate (Hoarfrost).
- **Enemy hit flash**: the first 2 frames go 3/4 of the way to white per channel (`31 - (31-c)/4`, one
  eor/lsr/and/eor per colour: `t5 = 33` in BtWhitenEnemyPal), then the half-white frames; the half flash alone
  read as translucent ghosting on bosses.

## Field hardware effects (hwfx.asm / hwchart.asm, Dec 14)
- **The `$0100-$01FF` low-RAM block is full** (world, storm, beam, fx, em vars chain after `fog_was` with
  `.virtual x + 2`). A new block placed after `fog_was` silently overlapped `world_on`: the prologue read as the
  world map and the NMI wrote `w_bank` into ch1's bank. The hw vars live at `$1700`, above the save block (game.inc; script RAM grew into the old spot).
- **Code changes in banks `$80`/`$81` invalidate every saved state** (the PC in WaitFrame's `wai` moves): rerun
  the chain before using fx_shots; a stale state shows a black screen and "no fight". stage_test.py boots fresh.
- **StormTick writes the colour math every flash frame**: anything else using colour math on a storm map must be
  paused during the flash (StormTick turns the glow's ch5/6 off and calls `HwCmRegsL` after).
- **Mode 7 with text**: the plane must stay in colours 32+ and chars only (VRAM `$0000-$3FFF`); BG3 (tiles `$4000`,
  map `$4C00`) and colours 0-31 are untouched, so a per-line BGMODE split gives a working dialogue box under it.
  AnimTick must not run (it DMAs tile frames into the plane's chars).
- **The aurora table (112 entries, two ribbons) costs more than a frame**: AurBuild builds it a quarter a frame
  (`hw_al` next line, `hw_at` frozen time, `hw_ax`/`hw_ay` offsets, `hw_ab` buffer); HwRestore sets `hw_afull`
  for one whole build.
- **Keep the backdrop out of an add tint that shares the screen with the letterbox** (CGADSUB `$13`, not `$33`):
  the bars are backdrop colour and showed the aurora's green.

## Menus and text canvases (UI review r1 fixes, Dec 14)
- Saving and restoring the VWF pen state around a second canvas: never restore `vwf_lo`/`vwf_hi`. They are the
  pending upload range; the old values drop the new canvas's tiles and the cells show whatever was in VRAM (the
  battle names showed the field menu's "Options" and backdrop tiles).
- `Bg3Offset` is a bank `$80` `rts` routine: battle code (bank `$82`) can't `jsr` it; compute `(row*32+col)*2` inline.
- `DrawWindow` overwrites the cells under it, so a canvas mapped inside a window that is redrawn often (the battle
  status box) must map its cells again after each redraw (`BtDrawNames` does it without `VwfOpen`'s wait).
- `lda.l Table,x` with 16-bit A reads two bytes: a byte table compared with `cmp.l` compares a word (use a temp).
- `MnSlotRow` returns the member's name row now (was the block's first row): cursor and text use it directly.
- In menus `PrintStr` is VWF (`MvPrintStr`): spaces no longer line things up, and `t0` after a string is narrower
  than its length. Print each column as its own string at its own col (`MStrShopBuy/Sell/Leave`, inn Stay/Leave).
- `MvFreeRect` uses `mv_c` as scratch: keep anything held in `mv_c` on the stack across it (it hung the file
  screen: the draw loop ran past the run's end).
- Strings passed to `PrintStr` in menus may hold UI glyphs (`$7F+`): `MvPrintStr` prints them as fixed cells
  between VWF runs; `VwfFont` only covers `$20-$7F`.
- Bots: a 1-frame direction tap does not always turn a standing player (the field loop can lag a frame), so
  `Nav.talk` checks `actor_dir` and retries with longer holds. The Gull Cave shrines' left-hand cells are blocked
  by their light rim although `Nav.path` thinks they are free: play_ch1 talks to them from below.
- `pad_pressed` used to come only from `WaitFrame`'s own edge test, so a short tap during a multi-frame redraw
  vanished (battle list scrolls took ~5-10 frames and dropped 8-frame taps). The NMI latch (`pad_latch`, used while
  `pad_buf` is set) fixes it for the battle lists. Don't turn it on game-wide without re-running the bots: taps they
  relied on being swallowed start to count.
- Battle list scrolls repaint the rows only (`BtDrawRows`: `VwfClear` + text, no `VwfOpen` wait, no frame redraw).
- VWF canvas tiles 256-383 exist only in battle (BG3 tiles 384-511 are the BG3 map everywhere else; `bg3_alt`
  moves the map in battle). A field or menu canvas there writes over the BG3 map: keep them under
  `VWF_FIELD_TILES`. Battle tiles 216-233 and 382-383 are the only free ones now.
- The battle status rows are 12 px apart on one canvas, so two members share a tile row: no per-member palette.
  The active member gets the cursor glyph, a fallen one the KO icon (no gold or grey names).
- Event flag numbers come from scriptc's first-use order and map ids from the sorted map files, so both shift
  between builds. The file screen therefore shows the chapter and location stored in the file meta at save time
  (FORMATS.md, `SAVE_STAMP`), not ones worked out from flags or the map id; only files saved before the meta show
  "Older save". Loading such a file can still restore flags that mean other things now.
- `VwfSync` (inside every `VwfOpen`) waits for the whole dirty range, and a tap that lands during that wait is
  lost (WaitFrame consumes it). The battle status canvas (126 tiles at 256+) merged into the message range made
  each sync ~8 frames and the bots' boss win rates fell (Vash 100% -> 44%). It now has its own range
  (`vwf_lo2/hi2`), uploaded only when the main range is empty: keep big, often-redrawn canvases out of the main range.
- Battle menu taps used to stall 3-7 frames because every step re-rendered the whole command box and status
  window through VWF. Cache what was drawn and repaint only changed rows (bt_draw `BtsRow`, `BtCmdCanvas`). To
  find a stall, sample `nmi_ready` once per emulated frame: runs of 0 are lag frames (one run per tap = its cost).
- The VWF dirty range is one span (`vwf_lo..vwf_hi`, 48 tiles a frame): drawing into two far-apart canvases
  uploads everything between them (list 0-167 plus description 234-255 = 256 tiles, 6 frames). Put a second
  canvas through range 2 or keep canvases adjacent. Battle lists fill their canvases before mapping them
  (`VwfMap`) and only clear the tile rows that hold entries.
- Menu RAM (`$1800+`, menu.inc) is shared with battle RAM, so after a fight every menu var holds battle data. A
  var that a per-frame routine reads (like `m_faces` in `MnDrawPortraits`) must be cleared in `MnBegin`: a stale
  `m_faces` drew junk faces and clobbered t4-t6 under other menus' loops.
- Battle caption (`MsgShow`) is a 224 px centred canvas: a line wider than that used to compute a negative x and
  draw **nothing** (blank bar for "Drowned Marine Lv 23 HP 4000/4000 X: Look", FX review r16). `BtTargetName` now
  drops fields until `VwfStrWidth` fits, and `MsgShow` clamps x to 0. The caption and a `BtSay` page both use the
  canvas at `vwf_base` 0: while a page is up its tiles overwrite the caption's, so hide the caption (`MsgHide`) first.
- The title's dusk gradient uses HDMA ch5/ch6 (COLDATA, CGADSUB) and colour math; `MnBegin` turns HDMA back to
  ch4 only, and `TitleBack` turns the gradient on again (`TitleScrimOn`).


## Cutscene staging (stage.asm, Dec 14)
- **OBJ palettes 0-3 take no colour math.** Field sprite slots map to OBJ palettes 4-7, so they tint with the scene;
  anything drawn with palettes 0-3 (bubbles use the actor's) stays at full colour under a fade or night.
- **The beam, ring and sky borrow HDMA ch1/ch2 through `water_ptr`/`water_cptr`.** Never stage them on a flooded or
  fog map while the flood/fog runs. They turn ch3 (lantern circle) off: don't put a lightbeam in an init of a map
  that needs its lantern light or its mirror beams (the Veil Lantern's lit init has none for this reason).
- **FadeIn ramps from 0 when `inidisp` isn't $0F.** After a vista or a white-out, fade to black and `FadeIn`; going
  straight from white to the field flashes black for a frame.
- **Vista rows: lerped pairs must be adjacent.** `VistaCamera`'s `@lerp` reads (field, field+2); a reordered row
  lerps the wrong values (the tower drifts off screen).
- **A shell script with `set -e` stops at a false `[ ... ] && ...`.** A quick-rebuild script used it for an optional
  step and silently stopped before the assembler, so tests ran on an old ROM. Use `if ...; then ...; fi`.
- **A party change doesn't change the map's fights.** rime_2 rolls full `frost` packs even after the seal leaves
  Mira alone; use `calm` (or a solo encounter group) whenever a scene ends with a smaller party on a fight map.
- **Party actors under the box.** A spawned actor standing in the bottom 64 px of the screen is behind the dialogue
  box: stand them higher, `pan` up, or use `boxtop on`. Since staging r3 the box does this itself (`boxtop auto`,
  TextPlace in script.asm): it counts every actor on screen under each box position. A first version counted only Mira and the scene actors and moved the box over the Tern's picket; count everyone.
- **cast + spawn into the same slots crosses names.** `cast` used to take the highest idle slots (15, 14, 13) and a
  later `spawn 13 ...` in the scene overwrote them, so `emote pell` landed on Osk and Hask's cast sprites flickered
  through other graphics. Cast now takes idle slots 1-9; still never spawn a member and cast them in one scene.

- **A tile straight above or below reads as standing on someone's head.** In the 3/4 view an actor one row above
  another overlaps their head sprite (review r14: Mira on Teo, the party on the bell's mouth). `cast`'s NearCells no
  longer uses (0,-1)/(0,+1); hand placements should go beside or diagonal. `chain_lint.py` flags dy < 24 px.
- **A walk-up talk from below is a stack too.** The player talks to an NPC from the adjacent tile, so a long talk
  scene plays with her a tile straight under the speaker (review r15: Sallow, the Gale sentry, Brannock, Fenwick).
  Start talk scenes of more than two boxes with `standoff`. chain_lint's "NPC talk" lines are real for those.
- **`nudge`/`nudgex` change actor_y/actor_x directly (stage ops 23/24).** Undo it (`nudge A -N`) before any `move`/`walk` of that actor,
  or the move ends off the tile grid. `hide player` only clears the sprite at the next DrawActors: put `wait 2`
  before a `fadein` that follows it, or the hidden actor shows in the first dim frame.
- **Letterbox with the camera clamped at a map edge.** The bands came out uneven (28/16 px at the Rime isle) and read
  as the camera running past the map; don't letterbox a scene that starts at a map's top or bottom edge.
- **A warp back to a statue's talk tile lands on the plinth row.** The keepers' hall plinths are row 12/19; a warp
  to the statue's own tile put Mira on the plinth (review r16). Warp to the floor row below.
- **`pose X kneel` straight before `pose X none` shows nothing.** Poses hold only until the next pose/face/move; put
  the reset after the line that describes the pose (kennels, review r16).
- **Repeatable scripts need a play-once guard.** Catches, rest points and save lamps run every time the player
  uses them; the chain uses some 12-17 times, and identical full scenes read as a broken trigger (review r17). Give
  the full beat once behind a flag, then a short line.
- **On a dark map a `pan` shows black.** The lantern circle follows the player, not the camera: walk her toward the
  subject instead (bell vault, review r17).
- **`move N aside_X` steps the other way when X is blocked.** A blocked aside step silently goes the opposite
  direction, often onto the actor you meant to clear (wreck hold, abbey vault). Use a plain direction you checked.
- **Dropping a face: close the box hole first.** TextFaceOff hid the face sprites while the map with the face's hole
  was still on screen (or held back by the NMI budget), so a frame showed the field tile under the hole (ep_gallow,
  review r14). It now calls `FaceUnhole` and waits for `bg3_dirty` to clear (max 4 frames), then `FaceOff`.
- **Fade in after a camera jump on a flooded map: wait 2 frames.** The flood's HDMA table is built in the NMI from
  the camera of that frame; a `setpos` straight before `fadein` drew the first lit frame's waterline at the old
  camera's line (nave procession, review r14 split frame).

## Song loudness (Dec 14)
- Song loudness is set per song with `#gain` (dB) against the bands in tools/audio/loudness.py, measured over 90 s
  (`song_report.py --loud`). A 60 s render reads 1-1.5 LU quieter for songs that build (corvane, shoals), so always
  measure at 90 s. A `#gain` that pushes any v or w over 127 is a compile error, not a clamp: lower the loudest v.
  Fights sit about 12 dB peak-over-LUFS, which is why the boss band stops at -14 LUFS (peaks reach -1.3 dBFS).
- Legato strings at o5-o6 click at note changes even quietly (corvane's soft double at v40, q8 or not); put a high
  doubling line on the choir or the fiddle instead.

- A short loop of a recorded note (66-140 ms) repeats any level change it caught as a tremolo at the loop rate, which
  rises with pitch (the flute at E5 wobbled at 11 Hz: "a drunk violin"). recorded.level_loop flattens the loop round
  its seam; `sustain.py` catches it in the emulator. A loop-flutter number from the samples alone is not enough.
- Use non-vibrato recordings (VSCO `susNV`, `sus`) for leads: the songs' `V` adds the vibrato, and a recorded one
  played higher runs faster. VSCO names flute notes an octave low (`susNV_A4` sounds A5).
- An audio-only rebuild must assemble `src/audio/driver.asm` before `soundbank.py` when the driver changed (the SPC
  image embeds build/audio/driver.bin): after moving the song slots, a stale driver played every song silent.
- ARAM is full to within ~150 bytes of `$D000`. A new sample means a lower storage rate, a shorter attack or loop,
  or dropping an instrument.

- **Random cave dressing can block a bot's shrine approach.** `cave_dress` put a boulder at gull_3 (21, 4), the cell
  play_ch1 stood on to face the top shrine; the talk did nothing and the bot died in the Depths. Bots now
  approach from (22, 5); check a shrine's approach cell after any map dressing change.
- **World map lines HORIZON..SKY_LINES-1 are plane, not sky.** M7SEL switches at WORLD_HORIZON (40) but the
  sky table runs to SKY_LINES (49): the fog table must start at HORIZON or those lines show raw far sea.
  Anything bright in a far char (glints, foam) aliases into grain or a white line near the horizon.
- **Script-held scenes skip FieldFrame.** Dialogue waits call ScriptFrame, so per-frame field effects
  (StormTick) must be called there too, or the rain freezes under the narration.
- **mapc's map size estimate must match the header.** The header grew a flags high byte (32 bytes) but `size`
  still counted 31, so maps packed one byte per map past a bank end ("bank overflow at BBFFE2" once Chapter 8's
  seven maps went in). Keep `size` in compile_map in step with every `.db/.dw/.dl` added to the header.
- **ScrFetch's flags are not the operand's.** It ends with `inc scr_ptr`, so a `beq`/`bne` straight after
  `jsr ScrFetch` / `jsl ScrFetchL` tests the pointer. `cmp #0` first (StTint: `tint off` skipped LightRestore and a
  few boxes later the party was on the Mode 7 world map).
- **A boss song as a map's stand-in music makes the bots think every step is a fight** (playkit FIGHT includes
  every formation `song=`): Chapter 8 used `engine` (the Index Engine's) and play_ch8 hung in battle() at once.

- The DSP's key-off release takes 8 ms from full level. Keying a ringing drum off two ticks early at fast tempi (so
  the release finishes before the next KON) made meridian_guns' clicks worse (big 3.5 -> 8.5/min): the forced
  release of a loud kick or tom is itself a step. Fix fast drum re-keys in the arrangement (fewer, slower hits).
- `song_report` clk counts sharp percussive onsets too: a woodblock or pizz at 152 bpm reads as ~10 clicks/min in a
  sparse mix and disappears once a sustained layer masks it. Find the source with per-channel mutes before changing gates.

- **Frame overruns eat the bots' taps (and players' presses).** The pad is read once per game loop in WaitFrame; when a
  loop's work (WaitFrame's HDMA builds: EmBuild, BdBuild, FX) runs past vblank the loop drops to 30/20/15 fps and a
  2-frame `drive.tap` can fall between two reads. Bots then pick the wrong command or target and lose "easy" fights
  (Dec 14: Bellwraith, the frigate, Rime packs). Keep per-frame builds cheap (EmBuild skips unchanged frames; BdBuild
  builds a quarter per frame). A game-wide NMI pad latch fixes the drops but changes bot behaviour elsewhere (play_ch5
  and play_ch6 broke): the UI thread's latch is gated by `pad_buf` (list menus only).
- Backdrop banks ($C0-CF, $F0-F5, `backdrops.BANKS`): backdrops.py packs first-fit decreasing (largest first, each
  into the first bank with room), not in ORDER. In ORDER, every small scene wasted the rest of a bank, so one
  repaint from 157 to 616 tiles overflowed with 200 KB still free. The build prints banks used and KB free.
- Backdrop banks again (Dec 15): with LZR packing the 16 banks run within ~20 KB of full, so first-fit can fail
  with 28 KB free in scraps (a one-colour pane change did it). backdrops.py then runs an exact depth-first bin
  packing; the overflow message names the scene, its size and the largest free scraps. Next stop is a 17th bank.
- Painted-room tile budget (1024 per tileset): an organic `zones` entry (4th value, noise threshold) or a big
  dithered ellipse makes every cell it touches unique (fort_out went 1002 -> 1236 with two noisy mud patches).
  Prefer a different base floor `kind` (tiled, dedupes) and small inlays; count with
  `TF.build_fort(name)` / `TT.build_tower(name)` and `len(ts.chr) // 32` before a full build.
- `add_props(ts, grounds, only=None)`: a fort tileset with no PROP_SETS entry gets EVERY prop, so a new prop costs
  tiles in all of them. Set-specific props go in a guard set (`SHORE_PROPS`). A prop may not share a name with a
  floor kind (`coral` is Hask's floor: the shore's coral head is `reefhead`).
- **The village tileset is full (1013/1024 tiles).** Brindle can't take new painted pieces (plaza edge,
  shaped house shadows) without dropping something; prefer map-level fixes there (curves, existing cells).
- **A per-map look for a shared kit = a tileset variant.** The Halvard decks are `wreck`, `wreck_tar` and
  `wreck_wet` (ts_wreck.build_wreck(name): deck palette and plank direction differ, everything else is the
  same art), so hull edges and props always sit on the right deck.
- Painted rooms (ts_tower_mire / ts_tower_gate): the walk mask `paint_*()['walk']` is per pixel, but the game's
  collision comes from the built metatiles and is coarser at the edges (a ship's rail ring loses a whole cell at the
  ends). Place warps and triggers by the nav grid (`Nav.grid(map)`, which reads the built tileset), not by the
  paint mask (Ch7 M2: the stern warp at x31 was solid).
- A `warp` right after `fadewhite` lands on a black screen: the next map's init must `whitein 1` then `fadein`
  (c7_mouth_init).
- A new battle backdrop name goes in three lists: backdrops.ORDER, datac.BACKDROPS (same order, append at the end)
  and an ENCOUNTER_GROUPS entry that names it; the map's `encounters=` picks the group. A fresh scene is ~20 KB, a
  bank each: the backdrop banks (`backdrops.BANKS`) must have a whole free bank, gaps don't help.
- Portraits outgrew bank `$F7` at about 35 faces (Dec 14). The packer spills whole faces into `$ED` (taken out of
  `TS_BANKS`); `$FC`, then `$EF`, looked free in TS_BANKS but the backdrop packer claimed each on dev the same hour. Before taking a
  bank, grep every packer's BANKS list on the latest dev, not just the one you are editing.
- Maps fill `$B0-$B8` (LZR-packed since Dec 15) and scripts start in the bank after the last map
  (build/maps/last_bank), then spill to `$89`, `$FF`, `$FB`. When everything outgrows those the build fails in scriptc
  or with "overlapping output"; ask the main build thread for a bank. Map cells and metatile tables in ROM are LZR
  streams: never read `Map_*_cells` / `Map_*_mt` bytes raw (tools: decompress with lzr.decompress).
- A bot "stuck" at a gated passage usually means the gate's talk never ran, not a map change: on gull_2 the bot reached
  the sluice (40,4) facing right, the turn-up tap was dropped, and the cut stayed flooded ("warp -> gull_2 (30,20)
  (expected gull_3)" loops). play_ch1 now checks F_DRAINED and retries the talk; check the gate flag in any new bot step.

- Sound memory is full to the byte (samples end about $CFD9 of $CFFF). A new SFX costs its bytes there too; repeat an
  existing SFX from the script (`sfx cannon`, `wait 14`, `sfx cannon`) rather than writing a long new one. Lowering a
  sustained zone's storage rate does not always shrink it (the loop must hold whole periods in 16-sample blocks) and can
  add loop wobble: fiddle_hi at k25/k27 wobbled 9-12 c; k22 is the one that holds.
- A speaker name longer than 14 characters is not a speaker: `Admiral Corvane: ...` prints as plain text with no
  header and no portrait (scriptc `_SPEAKER_RE`). scriptc now stops with an error instead (cutscene review r18:
  all 9 of `Proctor Fenwick:`'s lines were narration). Use the short name (`Corvane:`, `Fenwick:`).
- **Mira's kneel frame (front) shows no legs or feet**: at 1x it reads as her feet vanishing (John's playtest, Gull
  journal). Prefer standing or a side/back facing for long reads; the art fix belongs to the sprite owner.
- **`sky N` draws N stars from `SkyNet`, which holds 7**: a bigger count reads the bytes after the table as star
  positions. `sky N fade` (mode 1) drops the last star for good after 96 frames, so `sky 5 fade` shows 4.
- **fort_cells_2 and other generated maps are rewritten from tools/maps/*.py on a full build**: edit the
  generator, not the .map.
- **A short catch-and-fight cycle can trap the player** (Argus beam, r18): once the beam catch skipped its long
  scene, the beam caught the party again on the step in front of the barracks door after every fight, and the Ch5
  chain failed. Doorways (on or right below a warp) count as shadow now. Shorten a repeatable trap's script only
  with a look at where the player stands when it hands back control.
- **A legato line re-keys every note, and a KON on a voice still sounding is a click** (warden's trumpet was 3.5
  clicks/min). Shortening the gate (q7) made it worse. Slur the phrase with `&` (driver `$F8`): only the phrase's
  first note keys on. Not every repeated-note riff gains: slurring meridian_guns' riff ends raised its count.
- **A one-shot drum cut by `maxlen` mid-decay clicks on every hit**: maxlen counts AFTER div, so the tom kept 4400
  source samples and ended at a third of full level. Fade the tail to zero inside the kept length (synth.py tom).
- `music fade` leaves no song playing (spc_song 0), so a following `music X` of the same song reloads it from the
  top. keeper_v2/v3 stay in order.txt (append-only) but nothing plays them since the Sing verses unmute keeper_v1.
- Growing a painted room on the west (or north) shifts every cell: the room's ch7.py-style warps, triggers and NPCs,
  every warp INTO it from other maps, and the play bot's hard-coded cells (play_chN.py, standalone set-ups) all move
  together. Grow east/south when the art allows it (the Meridian's quarterdeck did; its gun deck could not).
- A floor *region* drawn as an auto-tiled terrain (mapc terrain laid on many cells) shows its 16-px fill tile as
  a lattice, whatever the texture: paint regions as pictures (`add_picture`, BG1 over the floor) instead, like
  the cave's damp_*/dry_* patches. A picture cell next to a rock edge counts as non-floor for the rock's
  auto-tiling (a stepped wall turned into a 45-degree face): keep a floor margin round stamped pictures.
- A boss fight that can be lost (the Argus) puts the party back before its trigger, healed: a bot that reads the
  field HP after the fight sees a win. play_ch5 checks ARGUS_BROKEN and walks in again (3 tries).

## The Deep Clock (art fix r1, Dec 14)
- An HDMA channel that writes INIDISP (the clock tick, ch7) turns the display on again every line. Left running
  into a forced-blank load, every VRAM upload is silently lost: the Regulator fight showed the field's tiles and no
  boss when it started mid-tick (ch8-art-r5). HwPause (called by StartBattle and the menu) now stops the tick; any new
  INIDISP channel must be stopped there too. A played-in capture finds this; a forced fight from a saved state does not.
- A painted room is cut into 16x16 metatiles, and a map can hold only 512 unique ones (mapc MAX_MT, RAM
  `$7E4000`). Varied floors (plates, wear, shadows) eat that fast: align repeated textures to 16 px (the plate
  floor is 32x32 on the room grid) and keep tone variants few, or the map won't compile.
- The assembler tracks the M flag: macros such as QVRAM do `php`/A8/`plp`, so after them the assembler thinks
  A is 8-bit. Put `.ai16` after a QVRAM block, or the next `lda #imm16` fails with "does not fit in 1 byte".
- ts_clock replaces the floor pixels, so ch8.py can't find a room's top floor row by colour any more: it reads
  `<room>:top` from build/gfx/clock_rooms.json.
- Banks: every bank of the 4 MB ROM is assigned. The tileset packer leaves the tail of TS_BANKS empty, so new
  banks come from there (ask the main build thread, which owns the map).
- Hooks called from LightRestore or every frame (ClockRestore, ClockFrame) must not clobber the `t0-t7`
  scratch: their callers keep loop counters there. TestFlag uses `t7`, so clockfx's DimWant saves it (entering
  the wells hung on a black screen until it did). And after `A8 / beq @x / ... A16 / rts`, put `.a8` at `@x`:
  the assembler tracks widths in line order, so `lda #imm` there assembled 16-bit and the CPU ran garbage
  (DimApply trashed low RAM).
- A 2 px weapon line whose second pixel sits on a diagonal offset (perpendicular rounded to (1,-1)) leaves a gap every
  other pixel: at 1x it reads as a ladder or a fork. Offset along the axis nearest the perpendicular (battle_rig
  `weapon_post`, battle party r3).
- Offline review sheets that paste sprites over a backdrop must also draw what the engine adds (the party's ground
  shadows from `BtDrawShadows`), or blind reviewers report "no shadow, the heroes float" (battle party r3 review).
- `pose` on an actor whose sheet has no pose frames does nothing (it stands): before staging r3 Orla, Vash, Liss,
  the Hask elders, the Proctor, Pike and Brannock all ignored their poses. Add the sheet to `NPC_POSE_SHEETS`
  (tools/art/emotes.py), or check a new pose in stage_test.
- Growing a painted room on the west (or north) shifts every cell: the room's ch7.py-style warps, triggers and NPCs,
  every warp INTO it from other maps, and the play bot's hard-coded cells (play_chN.py, standalone set-ups) all move
  together. Grow east/south when the art allows it (the Meridian's quarterdeck did; its gun deck could not).
- A palette cycle only animates pixels still in its palette after Tileset.unify: a tile that mixes palettes (gear
  teeth over the floor) is redrawn in palette 7, which doesn't cycle. The clock's gears showed 0 changed pixels
  until ts_clock.keep_cycles pulled those tiles into the cycling palette (Deep Clock art r2).
- Portraits: `cast_construct.rims()` shades the skin above ink as a jaw underside; a mouth line is ink too, so it got a dark
  row above it and every closed mouth read as open. The rule now requires non-skin two rows down (r13).
- ts_fort.paint_room: a decal (roof, tower) laid over the mass used to leave those pixels classed as mass, so
  room_cells gave any cell wholly inside the decal the shared mass/void piece: the fort yard roofs showed a black
  slot in-game while the room preview looked right. Decal pixels now set cls 2. Check build/maps_png, not the preview.
- The room preview (build/room_<room>.png) is the day canvas: night-baked sets (NIGHT_SETS) only show their real
  colours in build/maps_png or in game. Measure saturation in game (warp-poke capture), not in the preview.
- **Battle RAM is full** (`bt_ram_end` $1DF0 of $1E00, Dec 15). The pendulum's per-slot word reuses `b_upl` (party-only)
  for enemy slots, and EmSMul's scratch is em_h/em_v. Look for a party-only or enemy-only array to share before
  adding one.
- **bt_motion's per-line offsets move the whole BG1 line**: a pendulum (or any shear) must sit on scanlines no other
  part of the picture uses, so draw it on its own strip below the body (painted_ch8 `_warden_picture`).
- OamClear (src/core/util.asm) must reload A after the `txa/adc #32/tax` index step: when it didn't (Dec 15, the
  battle-speed pass), every OAM entry past the first 8 was "hidden" at x = 32n, y = 0/1 with its old tile, so
  sprite fragments showed along the top edge of every field and world screen.
- Menu `PrintNum` is VWF now: digits are narrower than cells, so with width 0 the cursor (`t0`) advances by fewer
  cells than there are digits. Give a width when later text must line up with a fixed column. Inside
  `MnCapBegin`/`MnCapEnd` PrintChar prints nothing (it appends to `MV_CAPBUF`): always pair them.
- Status icons cannot be tinted on BG3: battle BG3 palettes 0-3 are all used (white, grey, gold, window frame) and
  4-7 overlap enemy BG palette 1; a 12 px status row also shares 8 px tile rows with its neighbours.

- **A flat dress piece in another palette than the floor under it goes grey** (Ch7 camp fire, Dec 15): every 8x8 tile
  that mixes palettes is redrawn by `Tileset.unify` in palette 7, built from the room's most used mixed colours
  (floor and water edges), so a fire's flames fell to greys. Keep the piece's tiles in one palette: draw it in the
  floor's palette (the Meridian's wheel and shot racks use the deck's palette 4), or give the room a `hearth` rect
  (ts_tower_gate.paint_gate) whose tiles are remapped wholly to palette 5, with the floor's stone copied into
  palette 5's spare slots (DRESS['gate_mouth']).
- **A dialogue face flashed for one frame after its box closed.** FaceOff restored OBJ palette 3 and the box
  tiles at once, but that frame's OAM had already been built with the face in entries 0-8, so the next NMI drew
  it with the field's palette and no box (garbled portrait over the map). FaceOff now hides OAM entries 0-8.
  Any code that takes an OAM-drawn overlay away must also clear its OAM entries for the frame already built.
- Painted rooms: a large solid area of new colours on 8x8 tiles that also hold another palette's pixels (a cast
  shadow over a statue) can push that palette's colours out of Tileset.unify's palette 7 (15 kept, by count):
  the stone came out gold. Keep such tiles' pixel mix as it was, or check maps_png after the change.
- A `# comment` in an .evt line with an apostrophe (`Sing's`) breaks scriptc (shlex: "No closing quotation").
- The sound bank is full to $CFFF (Dec 15): a new SFX costs its bytes padded to whole bars plus 2 table bytes;
  free room by trimming notes in sfx.mml or dropping an unused SFX (SFX ids are by name, so removing one is safe).
- A map warp plays the new map's song before its init script runs: to open a scene in silence, give the map
  SONG_NONE and fade the old song in a trigger script before `warp` (ch8 n8_heart), not `music none` in the init.
- **TV-safe frames (Dec 15).** No window frame on col 0, col 31, row 0 or row 27: frames span cols 1-30, rows
  1-26 (ARCHITECTURE "TV-safe layout"). A list inside a window ending on row 26 must stop at row 25
  (`m_ly + 2 * m_vis <= 26`): a list clear (`MnListDraw` fills `m_vis` rows) or a full-width `Bg3FillRect`
  that reaches the frame row or column erases the frame. Popups over a list window stay inside its frame
  (the shop Quantity box is cols 15-29): `MnQtyClose` repaints only the interior.
- **Play time runs in the NMI (Dec 15).** `play_frames` counts every vblank (battles, menus and lag frames
  included); nothing else may increment it. New game and Continue reset it, so the title's count never shows.

- Battle rig head `tilt`: positive rolls the face UP, so a KO head with positive tilt stares at the sky and reads as
  alive. A hung head needs a negative tilt (-0.9 to -1.1).
- **A script that rewrites a tools/art module and re-imports it within the same second can load the stale .pyc.**
  Python checks a cached module by source mtime (whole seconds) and size; a same-length text edit (a map row recoloured)
  keeps both, so cast_construct built the old map. Delete `tools/art/__pycache__` after scripted map edits.
- A driver-wide soft note-off (GAIN exponential decay at the gate instead of KOFF) was tried for the trumpet stab
  clicks: it halved meridian_guns' count but added clicks in siege, battle and corvane_duel (a KON lands on a voice
  still fading). Reverted; fix stabs per song (slurs, longer notes).
- Music volume = vol x master x duck: a test that reads voice volumes during an SFX sees them ~4 dB down.
- **VwfClear uses DMA channel 0 (Dec 15).** Call it only from main code, never from the NMI or a WaitFrame hook:
  the NMI uses channel 0 only while `nmi_ready` is set. A list that must appear whole has to fit one NMI's VWF
  upload (160 tiles, 48 if the BG3 map is dirty that frame): print to BG3 (arrows, cursors) after the upload,
  not before it.

- Anonymous labels are asar style: `++` is its own label, not "the second `+`". `bra ++` jumps to the next line
  that is literally `++`, which may be far away (clockfx PendOne's speed-1 branch skipped the whole bob update and
  froze ledge 1's pendulum at its home x, Dec 15). For a two-way branch use named `@` labels.
- **`bt_mcur` stays set after a battle ends.** A lag meter that keys on it alone counts taps in the scene after the
  fight (a fade waits ~10 frames) as battle lag; playkit's meter also requires `bt_on` (Dec 15, warden_song).

- Battle party slots: the visible band for heroes is y ~95-152 (Arts list + help strip end at y 96, the victory
  panel at 88, the status window starts at 152). A hero above it vanishes while a list is open. Stagger sideways,
  don't stack (battle.asm PartyPosX comment).
- Smears read as motion only when thin and unlined: an outlined filled wedge reads as a new prop (axe head, leaf).

- A camera jump of more than one tile (script `setpos` + `pan`, a warp-less teleport) used to leave stale rows on screen: `StreamMap` jumped straight to the target row and drew only that one. It now steps one row and one column a frame toward the camera; anything else that moves the camera far must let it catch up (a few frames) before a screenshot.
- The stage `sky` circle covers the top of the screen: a top text box under it was cut to two or three words (Gale telescope, Rime relight). `TextPlace` now forces the bottom box while `st_sky` is set, whatever `boxtop` says.
- A sign on an open floor cell can't be read: the tap that turns Mira toward it walks her onto it, and she then faces the next cell. Put signs on solid cells (walls, props), as every source map does (the epilogue's coat hook first sat on the lamp room floor).
- The battle-to-field hand-over only sees a `music` op right after `battle` (setflag/clrflag may come between):
  a staging line (`hide`, `cast`, `pose`) in front of it brings the map song back for ~0.5 s. Keep `music` first.
- `#dyn` writes every `[ ]` loop out in full: in a song near the 2 KB slot it can add 600 bytes. Use per-section
  `w` slides instead (battle2.mml). MML has no subroutines: a `#def` is pasted in full at each use.
- Script `music X` now waits 16 frames while the old song fades: a bot that counts frames after a cue sees them.
- The bots know a fight by its song (playkit FIGHT): a new random-battle song (battle2, from Ch6) must be added
  there, or the bot stands in the battle menu and the chain fails far from the cause.
- ts_clock `_post` cast shadows: apply `DK[]` only to floor-palette pixels (`col // 16 == 1`). DK on the
  statue standing in its own shadow, combined with the dithered shadow on mixed tiles, turned every keeper
  into a checker pattern for three review rounds (fixed art r8).
- A clock room's alternate states (`alts`, tw_<room>_<alt>) are stored in the map's hidden rows: the heart has
  only 64 spare cells, so list just the cells that change (build fails with "N alternate cells but 64 hidden").
- Mode 7 battles: lines 0-39 are Mode 1 only while the top message window is up (`m7_top`); anything new that
  draws in window rows 1-4 outside MsgShow must set `m7_top` too, or its text is hidden under the plane.
- Mode 7 battles (FX review r6): a Mode 1 band shows black wherever no window covers it (BG1/BG2 have nothing
  there). Switch a band in (`m7_top`, `bt_mcur`) only once its window and text are mapped, keep each band's lines
  fully covered by windows (the list's description box is full width in Mode 7), and leave lines 0-7 in Mode 7.
- `VwfPrep` doesn't wait: its cleared canvas uploads with the new text at the caller's `VwfSync`. It used to sync
  the blank, so a caption re-shown on screen (target names under the ally cursor) blanked for 1-2 frames (FX r7).
  Don't wait out a pending map upload in MsgShow: that frame showed the old caption cleared (a gap between the
  target and action captions, r8). The NMI sends a canvas of more than 48 tiles first, whole, and the map next frame.
- Results level-up pages are drawn with no frame passing (the NMI uploads nothing while `nmi_ready` is 0), then
  `vwf_big` lets one NMI send the whole 196-tile panel canvas (cap 200, only when the map isn't going up too).
  There's no room for a second panel canvas; unmapping it meanwhile showed a blank panel (FX review r7).
- The results count draws Exp, Gold and all four party rows every tick, then sets `vwf_big` so they go up in one
  NMI. Alternating rows per tick made them change in pairs with Exp a frame later (FX review r9).
- Level-up HP/LP gains are taken back off right after BtGainXp (`VpHoldGains`) and added again on each hero's own
  card (`VpGainHpLp` + BtDrawStatus), so max HP doesn't change for everyone at the first card.
- Popup numbers are clamped to y >= 40 for heroes and enemies: the tall Warden arms put them under the caption box.
  The old clamp branch let y 30-35 through.
- Sleep has its own look: `BtMemberPose` returns POSE_WEAK for ST_SLEEP (before the guard check) and BtDrawMember
  adds a drifting 8x8 `FXT_ZED` above the head.
- The NMI sends the BG3 map with up to 56 VWF tiles (was 48), so a battle caption's whole 28x2 canvas goes up with
  its map. MsgShow no longer VwfSyncs before mapping: the caption and the battle list both use tiles from 0, so a
  caption canvas sent while the list was still mapped showed cut into the list rows (FX review r10 P1-1).
- A `jsr BtFrame` right after the results panel's VpShow: without it the first count tick's redraw was in the
  same NMI, and the panel stayed unseen for the whole count (r10 P1-2). The count is 16 ticks (~6 frames each).
- Popups start at t1 >= POP_MINY (49) so the bounce's 13 px peak stays at y 40: clamping only the start let the
  bounce carry the Warden arms' numbers under the caption (r10 P1-3).
- Level-up cards: VpPromptWait blinks a down arrow in the panel's bottom-right cell (canvas tile 195) for 120 f.
- Enemies don't cast a sleep Art when every living hero is already asleep (BtAllAsleepFor): they attack instead.
- A sleep Art that misses a hero who is already asleep shows no MISS (BtInflict @fail).
- Battle FX review r12 fixes (Dec 16): BtHealBurn shows the green heal number first (18 frames), clears it,
  then the burn (no caption: John's no-mechanics-text rule). MISS over heroes takes a fixed row by slot parity (no
  overlap search: 32-px labels 24 px apart stacked); popup x clamps to 24..232. Art 'flash' peaks are 12 for 1
  frame (follow-ups 6, 2 frames); keep new Art flashes under that. BtPhaseSignal = FX_PHASE (red stage tint
  swell) + shudder, no white b_flash (read as a hit with no number). BtShowGained skips a 0. Plain "attacks!"
  calls BtM7Punch + BtM7TellHold too. warden_pendulum has no 'wave' (it bent the Warden arms, sprite r7).
  The song verses (sing1-4) spawn 'sing_up' (EMBER motes from Orla's body): the '+' STARS at her feet read as
  loose sparkles under her (Ch8 art r23).
- Warden face tells (sprite review r6, Dec 16): BtM7Punch sets M7_EYET (FX RAM $7E8F90): BtM7Eye (from BtM7Tick
  after BtM7Wake) swells colours 26-28 (slot 0 palette 1: iris + cracks) to white-hot and back over 28 frames,
  M7EyeSteps step 0 = the lit EMBER colours (change both if m7_clock.py EMBER_LIT changes). BtAnnounceArt then
  holds 20 frames with SFX_RUMBLE. warden_pendulum spawns 'pendbob' (BOB shape, OR_CASTER, vy down + ay back up:
  an arc through the party). Watch BtM7Tick's two `sta m7_inv` spots: the Warden branches past the second.
- Review r11 polish (Dec 16): multi-target numbers are staggered 5 frames apart (BtShowNumberOn adds 5 to pop_t
  per popup still in its first 5 frames; BtDrawPopups skips pop_t > POP_FRAMES; BtActionEnd waits the longest
  remaining delay on top). W_COLUMN p2 = 1 tapers the column toward the top (Glimmer). Numbers on the Warden's
  Mode 7 face (m7_on + bflags 4) are always white: gold crit/weak digits vanished into the gold face. bd_shatter
  (Claw/Blade Arm, Hoarfrost, Prime Lens) peaks at one mid-tone frame (flash 14), not 2 full-white ones.
  Results panel holds with VpPromptWait (blinking arrow); level-up cards show all five gains, +0 too, in a fixed
  3-column grid (VpGainX, "+n" at column + 26). Not fixed: the Art description trails a scrolled list by 2 frames:
  the rows canvas is 168 tiles = the whole NMI VWF cap, so the description's range 2 can't share that NMI (tried
  sending range 2 when it fits: it never fits on a scroll). Needs a bigger cap or a smaller rows upload.
- Heal burns undead (onboarding Ch3 Tend): BtHeal on a BF_UNDEAD target calls BtHealBurn first: BT_ELFX = 1 (so
  BtDealDamage gives the weakness gold number, long flash, big recoil, SFX_WEAK) and FX_BURN (gold sparks, a warm
  2-frame flare, SFX_SIZZLE) after the Art's own green heal. Particles spawn on every entry of bt_targets, so
  BtHealBurn swaps in a one-entry list for the spawn and puts the real one back (BtResolve is iterating it).
- Boss phase signal (onboarding B4): the first time an enemy picks from its ai2 table (half HP), BtEnemyChoose sets
  BF_PHASE ($0100) and BtPhaseSignal plays 2 white pulses (b_flash 16), a 36-frame shudder, SFX_RUMBLE + SFX_CLASH
  and a 40-frame beat, at the start of that round. b_flash blinks every 8 frames: keep it <= 16 (no strobe).
- Element feedback (onboarding B0): BtElemScale sets BT_ELFX ($7E8F8E, FX RAM: battle RAM is full to $1E00) to 1
  weak / 2 resisted; BtDealDamage gives a weak hit a 14-frame flash, a 22-frame stagger and SFX_WEAK, a resisted one
  a 3-frame flash, no shake and SFX_TINK; the number is gold (OBJ palette 4) or grey (palette 5, battle_obj.py's
  third palette, loaded over the unused BattleHurtPal). fx_shots' Art plans can pick the wrong list entry (Thunderhead
  gave Lull): check the caption, or FXDUMP=bt_elem,pop_pal (3800 gold, 3A00 grey, 3E00 white).
- Heal numbers are the HP actually gained (BtAddHp/BtFullRestore -> BtShowGained; bt_dmg is kept for the next
  target): full-HP heroes show 0 instead of the nominal amount (r11 P1-3).
- The status rows' LP right edge is x 140 (canvas), 8 px clear of the ailment tags at 148/157; the "LP" header
  canvas is drawn 1 px in to stay over it.
- The Warden's Mode 7 face moves itself: BtM7Punch adds a wind-up (m7_fa -14, m7_fz -10, ease 2) to its attacks and
  BtM7Hurt (from BtDealDamage) a knock-back (m7_fz -20, m7_fa +-7, ease 1) when hit (sprite review r5).
- COLDATA writes of zero don't clear channels: a party Art's SUB tint over the Warden face met the ring's green and
  blue and read red. In the face phase, party-side subtract tints are forced to half-strength grey (`$E0`).
- HDMA ch7's per-line CGADSUB is indirect: it reads `cgadsub_hdma` (copied by the NMI), never `cgadsub_shadow`.
  Read live, a mid-frame tint/flash switch met the previous frame's COLDATA: Deadeye's one fully black frame.
- The Warden's face phase must not use the Argus beam cone (`M7WedgeHdma`, light-element tint): it cut the stop's
  darkening to a straight black wedge from the eye. `m7_clock.py` pads the wall plane (PAD_L/R/T, edge tiles
  repeated, no new chars) so zoom-outs down to inv ~440 never show the plane's edge.
- **A floor texture wider than 16 px garbles the room in game, not in build/maps_png** (Dec 15, Rime floors 1-2):
  `Tileset.add` turned the 32 px `rimeflags` into a 16-word metatile, mapc writes 8 words a metatile, so every
  later metatile shifted. render.py draws from the cell words, so the PNG stayed clean. Now Tileset.add refuses
  a metatile that isn't 16x16, tests/test_metatiles.py checks the built tilesets, and ts_fort registers a wide
  texture's first cell only ('f' cells are the ones in phase with it; the rest are painted cells).
- The field `glow` (hwfx.asm) adds R and G equally: over a gold/brown scene it reads as a yellow-green lens band and
  tints sprites (tried for the heart's lamps, art r10). For a warm scene step use `tint warm1-3` (BG only).
- A `rise` normally ticks only in FieldFrame, so a tide set rising inside a cutscene freezes until the script ends. Use RATE + 128 (`rise 6 130`) to tick it from ScriptFrame too (ep_night, staging r5).
- `boxtop auto` cannot see a sign or a prop: on scenes about an object (ep_brindle's stone, ep_hook's hook, Hob at the bench in ep_morning) set `boxtop off`/`on` by hand so the box does not cover it.
- `face` on an actor holding a `pose` clears the pose (it goes back to standing): turn people first, then `pose` them (barracks camp3, staging r6).
- A `move` that is blocked stops silently where it is, so the actor can end up under someone (the ep_morning arrivals stuck behind each other). Move the one in front first, and check the end state with `stage_test --lint`.
- The stage `ring` (BG1/BG2 HOFS shear) reads as screen tearing on a big flat dial (Ch8 art r11, 3/3): use it on busy
  scenes only. The Mode 7 face plane is at 250/256 chars: a shaft/seam crossing the face's tiles or straddling two tile
  rows costs a tile per crossing; keep new wall pieces off the face's columns and inside one 8 px row.
- MOSAIC sizes over ~6 px read as garbage tiles in a cutscene, not as a blur (review r6): the flashback `memory` ramp stops at size 3 (`MEM_MOS`, hwfx.asm) and the boss tear entry (bt_fx.asm) at size 3 too (review r7: 6 px still read as garbage).
- `fadeout` closes an open text box first (OpFadeOut -> TextClose): a box left up dimmed with the scene and read as a glitch frame (review r7, shelf_edge/Kestrel).
- Spawning party members on `here` and walking them out one at a time: spawn each right before its own `move`. Spawned all at once they stand stacked on one cell while the first walks (`stage_test --lint` now flags it).
- MOSAIC sizes over ~6 px read as garbage tiles in a cutscene, not as a blur (review r6): the flashback `memory` ramp stops at size 5 (`MEM_MOS`, hwfx.asm).
- An HDMA channel that writes INIDISP (the Deep Clock tick) lifts forced blank on every line it touches: left running
  into a map load, VRAM DMA lands during display and is dropped (garbled tiles, timing dependent: the review's bisect
  blamed unrelated PRs). Stop such channels before any fade or load (`ClockTickOff`; FieldEnterMap `stz HDMAEN`).
- Never `walk` and `move` the same actor at once: `move` steps it in its own loop while WalkTick steps it too (double speed, wrong cell). `walkwait` first. A `walk` that is still going when the script ends finishes before the field takes over (RunScript calls WalkFlush), so a long walk at a script's end delays control by its length.
- `walk` has 6 slots: a 7th concurrent walk is skipped silently (its steps are read past). Set `speed N 1` before a `walk` for a slow procession that lasts through a text box.
- An inline `# comment` after a stage op is read as arguments, and an apostrophe in it fails the whole build with "No closing quotation" (shlex). Put comments on their own line.
- `party M 0 here` puts the member on Mira's own cell: for a walk-up use `party M SLOT rel DX DY DIR` (behind her) and `walk`/`move` from there, or the member comes out of her sprite (review r8).
- A camera `pan` stays locked after the shot: a later scene on the same map (after a fadeout and setpos) keeps the old framing until another `pan` (shelf_edge camp, r8).
- Sprites are 16x24 drawn 8 px above their cell: an actor on the cell straight below furniture reads as standing on it. Leave a row between an actor and a desk or bed above it (Veil study r8).
- **`QVRAM` ends with `plp`, but the assembler tracks register widths in line order**: after it, a 16-bit
  immediate (`lda #F_SOME_FLAG` past 255) fails with "value does not fit in 1 byte" unless you write `.ai16`
  after the macro (clockfx HandFrame).
- Hiding part of a sprite line "behind" a background prop by skipping whole 8x8 OBJ pieces inside a box cuts the
  line visibly short (Ch8 art r17: the minute hand lost 15-20 px near the XII lamp and its tip glint floated alone).
  Move the prop out of the path instead, or mask per pixel.
- The browser bench's WebAssembly snes9x must keep emscripten's in-memory FILESYSTEM: built with `FILESYSTEM=0`
  it believes an MSU-1 file exists, its save states gain an `MSU` block, and native/wasm states stop loading in
  each other (`retro_unserialize` fails). Replays across the two also need the same snes9x commit (PLAYTEST.md).
- The artifact host serves only web file types (.js, .wasm, .json, images...): a `.sfc`/`.bin` is refused at
  publish, so the bench ships ROMs and states as gzip+base64 JSON.
- Field tilesets are palette-unified (Tileset.unify): ts_clock's P(6, n) names are not the runtime CGRAM slots, and
  one colour can sit in two palettes (the heart's face colours also live in palette 7 for the chair/stand cells).
  Before changing colours at runtime, dump pal_buf and the BG maps from a live state and count which (palette,
  colour) pairs each screen area uses (Ch8 art r18: blooming only palette 6 left a dark box round the chair).
- Palette 7's slots move whenever any mixed tile in the tileset changes (Ch8 art r29: moving one lamp 1 px swapped
  the heart's 112+7 and 112+8, so a hand-written CGRAM index bloomed the lamp outline instead of the gold). Build any
  runtime colour table from the tileset's .pal (clockfx_art.bloom_tab), never from hard-coded palette 7 slots. A
  decal whose outline pokes one column into a neighbouring tile drags that whole tile into palette 7. Art r30:
  rooms with `pure_tiles=True` (ts_clock, the heart) redraw a tile's 1-2 stray other-palette pixels in its own palette;
  list mixed tiles by painting the room (ts_clock._install + TF.paint_room) and counting palettes per 8x8.
- A snes9x save state is only valid on the ROM build that made it: on another build it loads without error and
  runs garbage (RAM layout moved). Playtest scenarios must make their start state on the scenario's own ROM.
- Script `wait N` takes one byte: `wait 330` waits 74 frames. Chain waits for anything over 255 (Ch8 art r19).
- A mock A/B of a sprite over a still map render can disagree with the game: the copper hour hand won 3/3 on the
  dark map render and lost 0/3 in game over the lit dial. Judge the real capture before shipping.

- Dark amber reads olive/khaki when INIDISP dims it (the Deep Clock's fade): shift the colours toward red as the
  brightness falls (util.asm FadeEmber) and touch only the colours you mean to: warming whole palettes made the
  walls' dithered greys show a red checker.
- A palette colour shift during a brightness fade (FadeEmber) changes dark colours far more, relatively, than
  bright ones: one unit off a dark ground's green reads as a hard-edged dark shape against a still-bright rim. Shift
  only bright colours.

- **Fort yard beam at the barracks door (play_ch5).** The door cell has no shadow, so the Argus beam can catch
  Mira on every try at the door. Since repeat catches are one line and a fight (cutscene r17), the bot needs
  `warp_to(..., tries=10)` there; `Play.warp_to` takes `tries` (default 4).
- **A state's game-over checkpoint is a second copy of the save block.** `CHECKPOINT` (`$7E3800`) is taken on every map
  entry; poking flags/items/party into WRAM after entry leaves Try Again restoring the old values. Patch both
  (`tools/playtest/capture.py` apply_merge does).
- Plain attacks resolve on the impact frame (sprite review r8, Dec 16): BtActAttack sets BT_HITNOW ($7E8F92, FX RAM)
  and BtAttackAnim calls BtImpact right after the hit spark (hero strike pose / enemy at full reach), which runs
  BtResolveAll there: number, hurt flash and the hero knock-back come with the blow instead of ~20 frames later
  after the lunge eased home. A crit's FX_CRIT replaces the spark at that point. An enemy's physical Art leaves
  BT_HITNOW clear (its cast script plays first, then BtResolveAll as before).
- Misses are known before the animation (sprite review r9, Dec 16): BtPreRollMiss rolls a physical action's misses
  (same odds) into BT_MISSM ($7E8F94: bit per slot, $8000 valid) right after BtBuildTargets; BtHitPhys reads them,
  and FxOpHitFlash / FxOpShake skip a missed target (FxIsMiss), so a Warden arm no longer flashes and then reads
  MISS. BtResolveAll clears it. Multi-target misses now roll before the damage rolls (RNG order changed once).
- EnemyHitTable rows are (enemy id, FX_*, frames to arrive): a travelling plain-attack effect (the arms' cog, talons,
  hook) holds BtImpact until it reaches the target. Keep battle_fx.py ARM_ARRIVE equal to each script's first wait.
- Plain enemy attacks (FX review r14): no flash on the attacker at contact (white is a hit), a 4-frame hit-stop at
  full reach after BtImpact, the tile step reaches 3 tiles, BtActionEnd holds 24 frames (was 36). BtEnemyCells
  queues only the attacker's map rows: the whole 2 KB map ran the NMI past vblank (1-3 black lines at the top).
  Hero MISS labels use fixed rows per hero (MissRowY), not rows from each head (Osk/Tamsin were 14 px apart).
- An enemy whose picture shares tile rows with a neighbour can't lunge by BG1 scroll (the neighbour splits, p02b)
  and two white blinks read as it being hit (FX review r13, 3/3; the lunge won a blind A/B 9/9). It steps out of its
  own BG1 cells instead (BtEnemyTileLunge / BtEnemyCells): back a tile, two tiles at the party, home a tile per 2
  frames. BtEnemyCells clears its cells by palette bits, redraws every other present enemy at home, then draws it
  at the offset in front, and moves b_x with it (shadow, effect origins). BT_TLDT ($7E8F96) holds the offset.
  White on an enemy is for hits only: the old cast double-blink is gone.
- FX review r15: the stepping enemy is drawn BEHIND its neighbours (BtEnemyCells @draw mode 1 skips cells holding
  another enemy's palette bits): writing all its cells put the back marine's empty-looking cells over the Marine
  Captain's head and torso. BtEnemyFits counts those collisions; BtEnemyTileLunge takes the longest step (3 tiles
  max) with none. Its tell is BtWarmTell (6 frames of BtWarmEnemyPal: red x1.5+3, blue x3/4, darks kept). A lerp
  toward orange, even a quarter of the way, lifted the outlines and read as a translucent orange ghost.
- FxEntry must test map_flags for dark (4) and night (8), not only TMW: a `dim` dark map (wreck_flood) has no TMW
  mask, so it took the iris path, the iris took the lantern's windows and the whole deck lit up as it closed
  (John's playtest p04 note 25). Dark and night maps keep the mosaic fade with the lantern circle on.
- A paltint run all the way to one colour flattens a picture into a silhouette (Ch8 art r34: the arm shatter's
  30-frame lerp to pale blue). Give the lerp more frames than the effect lasts so it stops part way and keeps 2-3
  tones. Particles from OR_TGT sit around FxCentre (Orla's chest): keep dy >= 12 and short rises off her face.
- bd_shatter's closing 'flash' (every layer, OBJ and windows too) milked the whole screen pale (Ch8 art r33): use a
  short ADD_STAGE tint that untints over ~10 f for a cold burst instead.
- A hit's HP rows go up a frame after its impact (BT_STDEF $7E8F98, drawn in BtFrame after WaitFrame): the status
  window's BG3 upload on top of the hurt tint, spark and number ran the impact frame's NMI past vblank (3-line
  black bar at the top, r15 P2-3). Palette routines (BtWarmEnemyPal, BtFadeEnemyPal) clobber Y: save a loop count.
- Captions close 8 frames late (BT_CAPHIDE $7E8F9A, counted down in BtFrame): BtActionEnd closing the box at
  once and the next MsgShow opening it showed 1-4 frames of bare band between every enemy action (FX review r16
  P1). MsgShow cancels the countdown; BtSay, BtBossDeaths and BtLoop @over flush it (BtCapFlush) so a close that
  must happen (a line, a boss death, victory) still happens at once.
- Tile steps go forward AND down (BtEnemyTileLunge @reach, tiles right/rows down; BT_TLDYN $7E8F9E): a flat 2-3
  tile slide read as nothing (r16). BtEnemyCells moves b_y with the rows, clears and uploads h+2 rows. A stepping
  caster holds 8 frames before stepping back (BtCastAnim) so the Art is seen coming from the stepped spot.
- A hero's number sits on its own head (b_y - 18) with no overlap search (FX review r18 P1-2, A/B 3/3): the fixed
  rows of r16 sat flat on the bodies and the r17 search lifted Toll's "1"/"17" 50 px off Pell and Tamsin. The heads
  alternate high/low along the line (feet 134/150/138/152 in x order Mira, Pell, Osk, Tamsin) and 3 digits fit the
  26 px between them; only a second number on the same hero (within 8 px) moves up one row. The right clamp is per
  width (244 - 4 per digit, MISS 232): a flat 224 pulled Tamsin's 2-digit numbers onto Osk's ("2317"). MISS uses
  MissRowY as offsets from b_y (-18/-12), not sky rows. Digits are 6x13 (battle_obj.py TALL rows) in the 8x16 cells. The sleep Z hides while a popup is within 20 px of its hero.
- BtLerpEnemyPalL leaves near-black colours (r,g,b all < 8: `and #$6318` zero) when the target is brighter: a
  frost lerp on the Claw Arm lifted the empty black around its picture into a pale blue box (Ch8 art r35).
- FxTear phase steps 1 per line (was 4) and BG2 bends with BG1: 4/line folded the picture into torn strips and
  BG2 stayed straight, read as a corrupt screen (cutscene review r26). Battle entry black is ~26 frames of forced
  blank: BtInit loads (backdrop/enemy LZR ~13 f, status/M7 ~5, sprites/song ~5) + FxInit; not hideable without
  moving the unpack into the tear's frames.
- The Warden face's plain hit is FX_HIT_WARDEN (22: brass 'eyeshot' shards fly to the target, then hit2 + quake).
- The backdrop unpacks under the entry wipe (BdPreStart in BtTransition, BdPreStep each wipe frame between LZR
  tokens while the V counter is below 205, BdPreUpload DMAs it in BtLoadBackdrop): black before a fight went
  19 -> 14 frames (random), 25 -> 17 (Corvane), 26 -> 19 (Warden arms) with the backdrop alone. Read the V counter with long addresses
  ($002137/$00213F/$00213D): DBR is the stream's ROM bank mid-decode. Anything that must run in the wipe's frames
  needs time left: FxTear's per-line multiply took ~190 lines a frame (no time at all for the preload), so it
  reads FxTearSin (sin * amp / 128 per amplitude row) and ends at line ~85. The formation's enemy pictures and
  attack poses queue after the backdrop (BDP_E jobs into $7EDF00-$7EFFEF and the idle VWF canvas $7EB000-$7EC7FF);
  LzrUpload serves a finished job with one DMA (BdPreHit). StartBattle zeroes BDP_ED after BtInit: field tilesets
  go through LzrUpload too. Black now 13 f random, 16 Corvane, 17 Warden arms. Left: status panel glyphs ~4-5 f,
  song upload 1-5 f, 2 settle frames.
- BdPreLine counts lines from vblank's start (225-261 -> 0-36, 0-224 -> 37-261; BDP_VMAX = 205+37). With the raw V
  counter a step that began right after NMI (line 232, every wipe frame on dark maps where WaitFrame's LightBuild
  ends early) failed `V < 205` at once and decoded nothing: wreck_flood had 24 forced-blank frames (r17), now 16.
- Ordinary enemy turns (FX review r17 P1): BtWarmTell is a 1,2,3,3,2,1 swell; BtWarmEnemyPal scales a dark colour's
  lift with the step (g +3k, r +5k, blue down a quarter per step; near-blacks kept) so dark bodies (Inklings) glow,
  bright colours get red x1.5+3, blue x3/4. A stepped enemy stays forward through its hit (BtCastAnim just waits;
  BtActionEnd steps it back). FX['hit_enemy'] = hit2 + hitchip + quake 1,6 (hero recoil from the quake + hurt pose).
- FxOpPose on an enemy caster does nothing: its 12-frame b_flash blink turned Drain's caster into a white/lilac
  silhouette under the dark wash (r17). FxOpHitFlash skips the caster (bt_cur). BtPhaseSignal sets fx_slot to the
  boss so FX['phase'] tints the boss red (paltint 31,8,2) instead of flashing the stage (read as a glitch).
- An enemy hit flash with 2+ targets (bt_ntargets) lifts 10/32 then 6/32 toward white through BtLighten (hue and
  shading kept): Blaze/Hailfall turned all four Warden arms 3/4 white, flat cream silhouettes (Ch8 art r36).
- Admiral Corvane's plain thrust is FX_HIT_CORVANE (23, EnemyHitTable, arrival 8): his pose points at the front
  hero, so a cut flies from the sabre tip (thrustshot dx 38, dy -4) to whoever he strikes.
- A physical enemy Art goes through BtCastAnim only. It used to run BtAttackAnim first, which since PR 226/236 is a
  whole plain attack (thrown shot, spark, no number): the Hook Arm's Pendulum threw a bob before swinging (r13).
- FxMirror negates an OR_CASTER particle's dx/vx when the caster is an enemy: write enemy templates with vx < 0
  to fly at the party (hookswing vx=+160 flew off screen left, sprite review r10). OR_SHOT goes straight to the
  target; its TP_DX/DY offset the start from the caster's centre (unmirrored): the Wheel Arm's cog leaves its wheel.
- OR_RECT particles ('rect' op: deaths, boss hits) pick a point on the picture, not its box: up to 8 random points,
  kept when the BG1 map cell there holds this enemy's palette bits; else the last point (Mode 7, an erased picture).
  The Warden arms' boxes are mostly empty, and sparks floated loose beside them (Ch8 art r30/r31, 3/3).
  FxOpRect spawns ONE particle per point (k-th at k*stagger), whatever the template's count: time a death's last
  rect spawn + life to end before its 'erase' (r31: one release_up glint outlived Orla's erase by 2 frames).
- The Warden face wakes (BtM7Wake, dark -> gold palette) during the battle fade-in, a step a frame from m7_t 2:
  waking at m7_t 16-48 showed a navy dial turning bronze after the fade, read as a palette pop (Ch8 art r30).
- A heal on undead (BtHealBurn) shows no green number: FX_BURN (flames, embers, hiss) then BtDealDamage's gold
  weakness number, flash and recoil. Two numbers (r12) and a green number turning gold (r13) both read as a heal
  hurting an ally (FX review r14). No caption: John's no-mechanics-text rule (coordinator, Dec 16).
- Anonymous `+` labels jump to the NEXT `+`, wherever it is: adding a `beq +` / `+` pair inside a block that an
  earlier `bcc +` skips over silently retargets that branch. PR 230 did this in BtCastAnim and every hero Art lost
  its effect script (numbers came up with the caption). Use a named label for any branch that skips a block.
- The chain checks hero Art scripts (playkit.ArtFxCheck, every play_chN via Reading): a hero Art whose number comes
  up and fx_on was never set during that turn exits with `ARTFX:` (the gate FAILs). Turns where the hero is
  silenced or poisoned are skipped (BtEndRound sets bt_cur for the poison tick and shows a number with no script). It caught the PR 230
  build on a forced test and passes on the fix.
- Story fights can't be fled (cutscene review r19, Dec 16): OpBattle passes StartBattle bit 14, StartBattle masks the
  formation with $3FFF and sets BFL_NOFLEE ($0100) in bt_bflags, and BtCmdRun/BtActRun refuse it ("There is no
  escape!"). No per-formation flag: every scripted `battle` is covered, random encounters (field.asm, world.asm)
  stay escapable. tests/test_story_fights.py guards the wiring.
- OR_FEET is the bottom of the enemy's picture: for a figure on a pedestal (sung Orla) that is the floor. Her release
  uses 'release_up' (OR_TGT, ry 10) so the lights rise out of her body (Ch8 art r27 P1: two stars on the floor).

- **Cave rock tongues read as floating walls** (playtest p02b): a rock cell with open floor below gets a two-cell
  face (`rock_face2` over `rock_face`). If the rock run is only two cells tall, the whole run is face and its top
  lip borders open floor: the slab draws with no rock mass behind it, and in a dark cave it hangs in the lantern
  ring. Run `no_face_stubs(m, keep)` after `tidy_rock` on every cave map (tools/maps/ch1.py): it opens one-cell
  faces and faces with open floor two cells up. Pass puzzle/neck rock in `keep`.
- Enemies that share picture rows never use the per-line BG1 scroll (John's playtest p02b: the idle neighbour split
  in two when the other one lunged): BtSharesLines now covers every enemy, not just bosses, so a lunge becomes the
  drawn poses or two blinks, and the hit shake (BtDealDamage, BtPhaseSignal, FxOpShake via BtSharesLinesL) is
  skipped: the flash alone.
- The lantern circle (LightBuild, dark maps) cost most of a frame: gull_2/gull_3 ran 45-48% of frames late. It now
  works the 4 window bytes out once per |dy| (LIGHT_ROWS $7E3000, 85 rows; the rim jitter by |dy|), copies them to
  the 224 lines, and skips the build when centre and flicker are unchanged (LKEY_* $7E3180, reset by
  LightRestoreCore; fog maps always rebuild, their bands scroll). Both caves are at the lit maps' 3-4% now.
  Measure per-map field lag by wrapping a play script: nmi_ready == 0 after an emulated frame outside battle.
- A stage-wide ADD tint lifts every shadow by the same amount: an even mix (Orla's release had 7,6,4) turns a dark
  scene grey-khaki (Ch8 art r28 P1, frame g/r 0.73 -> 0.80, b/r 0.46 -> 0.52). For "gold", add red and some green
  and no blue (now 6,3,0: g/r 0.68, b/r 0.32).

- **Painted towns: cycled colours leak into other tiles** (playtest p03, Gallow windows "disco"): the lamp
  flames are colour-cycled (`ts.cycle(7, 1, 3, 9)`, pinned colours in palette 7). Gallow's colour merge used to
  fold lit window glass into the flame colours, and `vc_kit.to_tileset` drew any tile in its best palette with
  nearest colours, so tiles without a flame could borrow a cycled slot and tiles with one could land elsewhere.
  Now: the merge never targets pinned colours, a tile with a pinned colour is drawn in its pinned palette, and a
  tile without one never uses a pinned slot. Check with a render that paints palette 7 colours 1-3 magenta.
- Colour math that includes OBJ (CGADSUB bit 4) whitens every sprite inside the window: a warm beam add of
  `$33` made people standing in the light read as white ghosts. Leave OBJ out (`$23`) unless the sprites should glow.
- A face (OBJ) shows the frame after `FaceShow`, but a fresh window's BG3 map can wait several NMIs on the field
  budget: wait for `bg3_dirty` to clear before showing a face in a new box (TextPageStart does).
- Menu text pool (`MvPrintStr`) reuses freed tiles at once: redrawing a panel in place showed the new map over
  the old glyphs while the tiles trickled up 56 a frame. Clear the panel and send it first, then set `vwf_clr` so
  the new tiles go up before the map.

- **Painted maps near 1024 tiles** (gallow_harbour is): new painted ground must sit on whole 8x8 tiles on the 8-px
  grid and repeat (a plank walk drawn with a sine wobble and ragged ends cost 50+ unique tiles and broke the build).
- An enemy that should melt into the backdrop can't do it with mosaic + a dark palette lerp (at full mosaic the
  dark blocks read as a flat slab, Ch8 art r33) or a shred after it (the rows read as a raster tear). Battle sets
  TS to 0, so there is no blend by default: `subscr 2` + `tint ADD_BG1, CW_SUB` adds BG1 onto the BG2 backdrop,
  and `paltint 0 0 0` then fades the enemy to exactly the backdrop (bd_release). The switch to additive brightens
  the figure once; time it with a sparkle burst. Dim the figure first (start the paltint before the switch, r34):
  at full brightness its mid tones add onto any bright backdrop line and clamp into a bright band.
  Ch8 art r37: dimming first still showed the switch as a pop (the housing arrived at half over a solid figure).
  What hides it is the opposite: bloom her to ~92% pale gold just before the switch, so most of the added
  backdrop clamps away, then fade the light along an ember path (green and blue fall faster) to black; a linear
  fade of a gold+grey mix passes through olive. A full 100% bloom reads as a white-out of the whole picture.
- An init script that ends in `fadeout` + `warp` leaves the screen dark for the next map; FieldEnterMap must not
  FadeIn then (it checks `warp_pending`), or the map flashes up at full brightness for ~50 frames before DoWarp
  fades it again (cutscene review r25: the double fade on most epilogue cuts).
- Direct page $0000-$01FF is full (the `.assert ... <= $0200` chain in ram.inc): put new NMI flags in the hw block at
  $1700 (game.inc), as `bg3_hold` is. `bg3_hold` nonzero = the NMI holds the BG3 map back but still sends VWF tiles.
- `face` clears a pose: in a scene where an actor sits, turn them before `pose ... sit`, never after.

- **Playtest start states: merged flags can undo scenes past the tester's stop.** `capture.py --merge-from` copies
  every flag from the end of his recording; flags the bot set after his stop point (cutscene results) get cleared.
  Pass `--since <his stop point>` so those are kept (docs/PLAYTEST.md "Start points from the bots").
- Sung Orla's head is a hand map (painted_ch8.SUNG_HEAD) pasted after the paint at SUNG_HEAD_AT, in final pixels:
  the_warden is painted at WARDEN_SCALE (1.1), so a head drawn through Paint gets resampled (the eyes merged).
  Her faces (warden_boss:song#1 sorrowful, #2 joyful; painted_ch8.SUNG_FACES patches) are picked per page from
  bt_action SingFaces, a word table laid out like SingV1-SingV4: add or remove a verse page and SingFaces must match.
  Her body is re-shaded after the paint too (`_paint_sung_body`, final pixels, inside the painted silhouette):
  robe folds as integer ramp steps (a float gradient quantised to 4 colours lost the folds), girdle, sleeves,
  hands under the wrist clamps. Move the clamps or chair arms and SUNG_HANDS_AT must move with them.
  The sung skirt's sides are SUNG_SKIRT_L/R (paint coords): the_warden fills them and _paint_sung_body caps the body
  run to them (so the forearms keep their own shading and outline); change one and both follow.
- Battle entry on the world map, dark and night maps is BtShutter (battle.asm), not the mosaic swell: HDMA ch7
  (freed by HwPause) writes INIDISP per line; two black bars start together, close evenly to the screen's middle
  (ShutE smoothstep, 16 frames by frame_count so a lag frame skips a step instead of stretching the close), each
  with a 3-line graded edge (brightness 3, 7, 11); then forced blank with ch7 off in the same NMI (its lit entries
  would lift forced blank). History: the mosaic read as corruption (cutscene r28, 3/3); thin cascading bands read
  as scanline noise; bars meeting at/near the leader's row moved at different speeds and read as a glitch (r29,
  3/3); f*f's last steps jumped half-open to a sliver (r18 A/B). light_hold (game.inc stage block) makes WaitFrame
  skip LightBuild, BeamBuild and WaterBuild during it: the fort yard's beam took ~200 lines a frame, so the shutter
  stepped at 30 fps and the preload got nothing (black 26 -> 18 f). A/B 6/6 (r17), 3/3 (r18).
- FX review r18 enemy turns: BtEnemyTileLunge reaches up to 6 tiles (@reach 6..3 straight, then 5/4 tiles 2-3 rows
  down, then the old list); BtEnemyCells clears and uploads h+4 rows. The back-step's rows go up a frame before the
  tell's first palette (same vblank: 6-line black strip). Tell 4 frames (2,3,3,2); bright colours lift green +3k,
  red +2k (gold on red foes; red x1.5 read weak). TileBack 1 frame a tile. bite/sting: wait 8 + quake (18 f of claw
  marks before the number read as dead air); hit_enemy quake 3,8. FX['phase'] eases out with palset steps.
- A caption whose close BT_CAPHIDE deferred must go before the command menu (BtCommandPhase -> BtCapFlush): the
  countdown fired while the Arts list was open and MsgHide's Bg3ClearRect erased the list's top rows (r18 P1-3
  "top row cut"), and the caption's cells showed list glyphs for a frame on open.
  (freed by HwPause) writes INIDISP per line, black bars close from top and bottom at the same pace (each
  (edge-to-meet) * f*f/256) on a row halfway between the leader and the screen's middle, 17 frames, then
  forced blank with ch7 off in the same NMI (its lit entries would lift forced blank). The mosaic dropped the
  sprites and smeared night cobbles into rows: read as corruption 3/3 (cutscene review r28). Thin cascading
  bands read as scanline noise, and a bottom bar with a 2-line head start (lit rounded, bottom = the rest) read as
  the map sliding. Blind A/B vs the mosaic: 6/6. Covered lines are brightness 0, never forced blank.
- BtEnemyPose rewrites the enemy's BG1 shadow cells, then queues the map. A big picture (sung Orla) rewritten
  mid-frame could be caught half done by an earlier queued BG1 upload: one frame showed half the old pose (a
  wink, an off-centre mouth, Ch8 art r37). It now waits for a vblank first, so the rewrite ends in one frame.
- Battle entry: the status rows are drawn after the fade-in now (StartBattle). A window's canvas cells get mapped
  a frame before the canvas tiles' first upload lands, so the tiles must already hold the canvas blank: BtStatusShell
  fills them with $FF (what VwfClear writes), not 0 (0 is transparent and showed the stage through the window).
- An ordered line dither of colour math (1 line in 8 per level) does NOT read as a cross-fade at 1x: judges saw
  scanline tearing (Ch8 art r38, 0/3). Use palette lerps instead.
- Sprite review r12 enemy turns (blind A/B 12/15): BtEnemyTileLunge opens with a hop (BtEnemyCells -1 tile, BT_TLDYN
  -1 row, one frame) before BtWarmTell; @reach also tries rows UP (-2/-3: a foe behind a neighbour leaps over it, its
  shadow stays on the ground) and BtStepRow0 (ty-3) .. h+7 rows are cleared and uploaded. BtTileCap caps the step 20 px
  short of the front hero's centre (the 6-tile step put a Frost Hare on Mira). Bright colours in BtWarmEnemyPal lift
  toward white by k/8 (blue k/16), red +k: the r18 gold lean turned pale foes lime. Boss thrusts (BtReachX) stop 20 px
  short of the front hero too: a blade through Mira to the real target lost 0/3; FxCentre adds b_offx for enemies,
  so thrustshot leaves from the blade and travels on. warden_tick spawns 'tickshot' (gold STAR OR_SHOT; GLOW is green
  and read as a heal) at the first snap, hit2 at the second.
- Sprite review r13 + FX review r19 (blind A/B 21/21): Corvane thrust is a fixed 22 px again and FxCentre adds
  b_offx only for heroes (r12's full-length streak from his body beat both "reach the target" and "stop at Mira").
  Plain enemy blows travel: hit_enemy/hit_beast spawn 'pounceshot' (WIND OR_SHOT) and BtAttackAnim waits 8 frames
  for it before BtImpact. FxQuake halves its amplitude under 8 frames left, so 'quake 3, 8' was 1 px all through:
  use 12+ frames. Hero flinch up to 7 px with a 2 px judder (b_hit >= 12, odd frames). Tile lunges arc (tiles before
  the last a row above the landing row, @step keeps the landing row on the stack). BtWarmEnemyPal: a picture with
  8+ colours of blue >= 16 glints cool all over (@cool); warm pictures keep the k/8 lift. Enemy Arts on their own side
  (Rally Cry) call BtEnemyRise (a row up while glowing), not the lunge (its down-step read as knocked down).
  Volley: emuzzle + volleyshot. FX op 27 'impact' (BT_FXIMP $7E8FA0) resolves an Art's numbers inside BtFxWait
  (Tick/Pendulum were ~10 f late waiting for the particles); op 28 'm7fall' topples the Mode 7 plane (stop script
  ends with it). BtWinRest (FX_SLACK 24) sinks foes still standing once a RULE_WIN count is met (the fourth arm).
  A MISS on a hero calls FxQuietSmallL (ends 8x8 particles: the lullaby notes under the labels). 3-digit right
  clamp 232.
- Battle FX scratch: `s_x`/`s_y` (the FxSpan span) ARE `fx_s+4`/`fx_s+6`. A window shape that keeps its own values in
  fx_s+0..6 has them overwritten by its first span (W_OVAL keeps its own at fx_s+16..22).
- Inserting code with a `+` label before existing code can steal an earlier `beq +` (asar `+` = the nearest forward
  one): the FxWindows oval check briefly sent every dissolve down the shapes' hold path. Name new labels.
- FX quake amplitude bit 6 (battle_fx.py QB1 = $40) = BG1 only: every backdrop's sky gradient is a per-line colour 0
  HDMA (ch2, run-length table from ROM) that can't follow a BG2 VOFS shake, so a 3 px BG2 quake tore aurora/sky
  edges from it. The every-turn hit quakes (hit_enemy, hit_beast, volley) use QB1; big quakes still move BG2.
  FX_SLACK dims with palset (<= 12/32) while it sinks and shreds: a full paltint to near-black read as a flat
  silhouette. The brown oval on the beach at the back crab's feet is painted in the beach backdrop (seen in any
  beach fight with that spot empty), not a leap artefact.
- FX review r20 / Ch8 art r39 (blind A/B 17/18): hero hurt flash is 3/8 white for 3 frames, then the 1/8 cast
  (FxHurtTint; 1/4 for 2 frames read as a light hit). Enemy blows spawn 'hitbig' (3 clustered IMPACTs). MISS
  popups wait 9 frames each and an older MISS (16+ frames) hides once a newer one is up (BtDrawPopups), so a
  party-wide miss ripples instead of a 2x2 block (14 apart lost 0/3 as slow). tickshot = 3 stars on one line
  (5 spread stars hid the target; 1 star read as nothing). m7_fall skips its spin for the Warden (bflags 4): the
  plane holds the whole room. BtWinRest clears BF_ALIVE after FX_SLACK (the floor shadow is drawn for the living);
  FX_SLACK has no shred (its stripes read as scanline tears).
