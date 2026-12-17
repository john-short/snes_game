# Architecture

## Cart
- LoROM + FastROM (header map mode `$30`), 4 MB (banks `$80-$FF`, header size byte `$0C`), 8 KB battery SRAM, header title "LANTERN SEA".
- Code runs in banks `$80+` (the FastROM mirror). **DBR is `$80` everywhere** (`.dbank $80` in main.asm).
  Data in other banks is read with long addressing (`lda.l`, `[ptr]`).
- `src/main.asm` includes every source and generated file and sets each bank's `.org`.

## Bank map
Owned by the main build thread: ask it before taking a bank. tests/test_banks.py fails when two bank lists share a bank or a list takes a fixed bank (add new fixed banks to its `FIXED`).

| Bank | Contents |
|---|---|
| `$80` | core: boot, NMI, DMA queue, utils, text and VWF, tables, window-gradient tables, SPC upload, game entry, party |
| `$81` | field: map, actors, player and camera, event-script VM, tile animation, lantern light |
| `$82` | battle |
| `$83` | menus, save/load, shops, title, game over |
| `$84-85` | title art: tiles in `$84`, maps, palettes and logo in `$85` |
| `$88+` | game database (build/data/gamedata.asm) |
| `$90` | fixed font, VWF glyphs, battle effect sprites |
| `$91-93`, then `$A6` | enemy pictures (`BANKS` in enemy_gfx.py; tiles LZR-packed since Dec 15, FORMATS.md "Battle art"; `$A7` freed) |
| `$94-97` | tilesets (next in `TS_BANKS` after `$8F`): the first four Fort Corvane tilesets (battle backdrops moved to `$C0+`) |
| `$98` | TilesetTable, tileset palettes and animation headers |
| `$99-9F`, then `$AC-AF`, `$8A-8F` | one tileset's tiles per bank, in `TILESETS` order (`TS_BANKS` in build_tilesets.py): brindle, brindle_bay (was village, Dec 15), interior, cave, cave_tide, cave_deep, seabed, gallow_harbour (was port), wreck, abbey, veil, seabed_road, seabed_shoals, then archive, archive_read, archive_hi, archive_top, archive_pulp, archive_lost ($8A-$8F), then `$94-97` |
|  | **Compressed (Dec 14, Ch7):** tiles are stored LZSS-packed (LZR since Dec 16: tools/lzr.py, `LzrUpload`, ~3x faster to load), `LzTilesUpload` (field/map.asm, gone) decoded each chunk into `$7FC000-$7FFFFF` and DMAs it to VRAM at map load; animation frames stay raw after them. 62 tilesets fit 33 banks (they needed 56 raw). `TS_BANKS` gained `$F6-F7`. |
|  | **Packing (Dec 14):** build_tilesets.py places tilesets first-fit, biggest first, into `TS_BANKS`; small ones (lamp rooms, interiors) share a bank, and `TilesetTable`'s long pointer finds them. The build prints banks used and KB free. |
| `$A0-A4` | audio: SPC image in `$A0-$A1`, songs packed from `$A2` (soundbank.py stops at `$A4`) |
| `$A5` | battle party frames for Mira and Osk (48x48, 11 poses), `BattlePartyTint` (hero palettes per backdrop), `BattlePartyMenuChr` (menu busts) |
| `$A8-AA`, `$F6`, `$87`, `$A7` | field sprite sheets (sprites.py `SPRITE_BANKS`, a sheet never straddles banks; `PoseFrame` and `RightFrame` follow `SpriteSheetTable` in `$A8`; `$87` from TS_BANKS for the right-facing frames, field cast r2; `$A7` from TS_BANKS for the Meridian gun crews and NPC poses, Dec 15) |
| `$AB` | battle party frames for Pell and Tamsin, `BattleHurtPal`, `BattlePartyMask`, `BattlePartyPtr`, then the lantern sprite |
| `$B0+` | maps (mapc `MAP_BANKS` = `$B0-$BF`, first-fit biggest first). Cells and metatile tables are LZR streams since Dec 15 (FORMATS.md "Map header"): 120 maps fill `$B0-$B8` (about 11 KB left in `$B8`; they needed `$B0-$BF` + `$FC` raw) |
| after the maps, to `$BF` | event scripts, then dialogue strings: scriptc starts in the bank after the last map (mapc writes `build/maps/last_bank`); strings are pair-compressed (FORMATS.md); past `$BF` they continue in `SPILL_BANKS` (`$89`, `$FF`, then `$FB`, `$FA`) |
| `$C0-CF` | battle backdrops (backdrops.py `BANKS`; packed first-fit largest first, not in ORDER). Tiles and maps are LZR-packed since Dec 15 (FORMATS.md "Battle art"): 30 backdrops fill `$C0-$CE` (about 19 KB left in scraps, Dec 15: first-fit then an exact bin packing, GOTCHAS.md); `$FD` joined the list for the 35th, the gear pit's `clock_gears` (Ch8 art r29, main build thread's OK); `$E9-EA`, `$F0-F5`, `$FC`, `$EE-EF` were freed |
| `$D0-DE` | more tilesets (`TS_BANKS` continues here after `$94-97`): the other Fort Corvane tilesets (ts_fort.py; to `$DC` since the interiors got a tileset each) |
| `$E0` | Mode 7 data (tools/art/m7_argus.py, build/gfx/m7.asm): the Argus lens chars, map and colours, `M7Sin`, `BeamCot` |
| `$86` | the sand-yacht world map (field/world.asm) and rain/lightning (field/storm.asm) |
| `$E1-E6` | Mode 7 world map (tools/art/m7world.py, build/gfx/world.asm): `$E1` chars + terrain, `$E2` plane map, palettes, sky/haze tables, docks, landmarks, region groups, `$E3` sprite sheet and tide lists, `$E4-E6` per-heading perspective HDMA tables (23 headings a bank) |
| `$E7`, `$F8`, `$F0`, `$F2-F5`, `$EE-EF`, `$E9-EA` | more tilesets (`TS_BANKS` continues here after `$DE`; `$DF` is the Codex Mode 7 chart). The `$F0`.. run came back from the backdrops and enemy pictures when they were LZR-packed (Dec 15): 48 tileset banks, about 370 KB free. `$FC` went to the field maps (17th map bank) and came back when the maps were LZR-packed (Dec 15). `$F1` went to the battle heroes' extra animation frames (battle party thread, Dec 15) |
| `$FB` | dialogue spill after `$FF` (scriptc SPILL_BANKS; headroom: since the maps are LZR-packed, scripts start at `$B9` and end in `$89` with about 7 KB left) |
| `$FC`, `$FA`, `$F9`, `$EC`, `$E8` | **free** (Dec 15: `$FC` from the maps, the rest from the dialogue spill, when the maps were LZR-packed). Ask the main build thread before taking one |
| `$F6` | the last field sprite sheets (sprites.py `SPRITE_BANKS`) |
| `$EB` | the Deep Clock showcase (Chapter 8): src/field/clockfx.asm (pendulums, tick HDMA, lantern dim) with build/gfx/clockfx.asm (clockfx_art.py: `PendTab`, `PendChr`) and build/gfx/m7_clock.asm (m7_clock.py: `M7ClockChr`, `M7ClockMap`, `M7ClockPal`, `M7ClockPalDark`, `M7ClockSteps` = 8 x 224-byte palettes from dark to lit) |
| `$F7` | dialogue portraits (tools/art/portraits.py, build/gfx/faces.asm): FacePals, FaceTable, FaceTiles; `$ED`: FaceTiles2, the tiles of faces past `$F7`'s 32 KB |
| `$87` | field sprite sheets since field cast r2 (was the last TS_BANKS entry; taken with the main build thread's OK) |
| `$DF` | the Codex chart (tools/art/hwchart.py -> build/gfx/hwchart.asm): Mode 7 chars, map, colours, sprites (taken out of `TS_BANKS`) |
| `$FE` | battle effects code + data (bt_fx.asm, build/gfx/battle_fx.asm; `FX_BANK`) (scriptc SPILL_BANKS skips it) |
| `$FF` | dialogue spill (see the script row above) |

The exact addresses are in `build/lantern.sym` and `build/lantern.lst`. A bank
that overflows is reported by the assembler.

## Work RAM (src/inc/ram.inc, src/inc/game.inc)
| Range | Use |
|---|---|
| `$0000-$004F` | direct page: scratch `t0-t7` and `ptr0-3` (not preserved across calls), NMI scratch, `scr_ptr`, `text_ptr` |
| `$0050-$00FF` | engine: frame counter, pads, PPU shadows (scroll, TM/TS, colour math, mosaic, HDMAEN), DMA queue args, fade, light vars; full to `$00FF` |
| `$0100-$014F` | text, numbers, SPC sequence, OAM helpers, VWF pen state |
| `$0150-$01FF` | Mode 7 matrix shadows (`m7_*`), the searchlight (`beam_*`), sight cones (`sight_*`) and `follow_slot`; free above `follow_slot` |
| `$0200-$041F` | OAM shadow (544 bytes, DMA'd every frame) |
| `$0420-$05FF` | DMA queue (24 entries x 8 bytes) |
| `$0600-$07FF` | palette shadow (uploaded when `pal_dirty`) |
| `$0800-$0DFF` | field: map state, 16 actors (parallel word arrays, index = actor*2), stream buffers, tile animation |
| `$0E00-$0EFF` | script VM state, warp request, sprite palette slots (`script_ram_end` asserted <= `$0F00`) |
| `$1700-$17FF` | field hardware effects, Codex chart, backdrop parallax quarters, `bt_on` (`hw_*`, `ch_*`, `bd_half`...; game.inc; save block asserted below `$1700`) |
| `$0F00-$0FFF` | cutscene staging (`stage.asm`): beam, vista, emotes, camera lock, sky, `text_top`, test hook `dbg_script` (game.inc, `stage_ram_end` asserted <= `$1000`) |
| `$1000-$17FF` | **save block** `save_start..save_end`: flags (1024), gold, play time, party, inventory, position, 4 x 64-byte char records |
| `$1800-` | battle RAM, **shared with menu RAM** (menus never run during battles) |
| stack | top at `$1FFF` |
| `$7E2000` | BG3 tilemap shadow (2 KB) |
| `$7E2800-$2FFF` | cloud-shadow HDMA tables (double-buffered at `$2800` and `$2C00`, 899 bytes each) |
| `$7E3000-$3185` | lantern row cache `LIGHT_ROWS` (85 x 4 bytes, one per distance from the centre line) and the last build key `LKEY_*` (light.asm) |
| `$7E3400-$37FF` | fog-bank HDMA tables (ch2, double-buffered at `$3400` and `$3600`; the lantern table moved to `$7E2800`) |
| `$7E7000-$7667` | battle: hit-quake HDMA tables: `BD_QTBL` `$7000` (the parallax table shifted down, 451 bytes), `BD_SKY` `$7200` (a d-line sky entry + the backdrop's sky table copied from ROM; bt_backdrop.asm) |
| `$7E8000-$8FFF` | battle FX: ch6 window tables `$8000`/`$8400`, particles `$8800`, wave tables `$8C00`/`$8D00`, wave products `$8E00`, hurt-flash palette save `$8F00`-`$8F8F`. In the field: hwfx.asm tables (ch5 `$8000`/`$8400`, ch6 `$8800`/`$8A00`, ch7 `$8C00`/`$8C20`, ch1 swell `$8D00`/`$8F00`) |
| `$7E9000-$97FF` | battle: enemy-motion HDMA ch3 tables (`EM_TBL`, double-buffered at `$9000` and `$9400`) |
| `$7E9800-$987F` | battle: enemy attack-pose first tiles (`BT_POSE1` `$9800`, `BT_POSE2` `$9840`, per slot) |
| `$7E9A00-$9A01` | battle: `BT_SONG`, the formation's song, started by StartBattle after the fade-in |
| `$7E9A02-$9A03` | battle: `FX_WP3`, a window shape's third parameter (the `W_OVAL` centre line) |
| `$7E9A04` | battle: `BT_AFADE`, nonzero while the NMI steps StartBattle's fade-in (every vblank, lag frames too; the NMI checks `bt_on` first) |
| `$7E3800` | CHECKPOINT: copy of the save block taken on every map entry (game over "Try Again") |
| `$7E4000` | metatile attributes (512) + metatile tile entries (512 x 8 words) |
| `$7E6800` | battle: BG1 tilemap shadow (2 KB; must stay clear of `mt_tiles`, which ends at `$7E6200`) |
| `$7E6200-$7E647F` | stage beam / bell-ring HDMA tables (`BEAM_TBL`, two buffers of `$140`; field only, battle reuses `$7E6200`) |
| `$7EB000-$C7FF` | VWF canvas buffer (`VWF_MAX_TILES` 384 tiles x 16 bytes; was `$7E7000`, 256 tiles) |
| `$7EA500-$A57F` | file screen: OBJ palettes 4-7 saved while the party faces borrow them (`FS_PALSAVE`) |
| `$7EA580-$A5DF` | menus: face slots (`MF_X/Y/CT/CH/ID`, 4 words each from `$A580`), `MV_XOFF` `$A5A8`, `MV_CAPN` `$A5AA`, `MV_CAP` `$A5AC`, `MV_CAPBUF` `$A5B0` (16 bytes), `MW_BUF` `$A5C0` (32 bytes, `MnPrintWrapPx`) |
| `$7EA600-$A66B` | battle: status row cache `BTS_CACHE`, `BTS_VALID` `$A640`, `BTC_KEY` `$A642`, `BTL_H` `$A644`, `BTH_VALID` `$A646`; command memory `BTM_CMD/ART/ITEM/FOE` `$A648-$A667`, `SAY_TALL` `$A668` (4-line Look page), `AUTO_TAG` `$A66A` (battle.inc/game.inc, all cleared by BtInit) |
| `$7EA680-$A7BF` | `KNOWN` (128 bytes, what the party found out about each enemy: element bits, bit 6 Fight; saved at slot +`$6FC`) and `LOOK_BUF` `$A700` (`LOOK_LEN` 192 bytes, game.inc) |
| `$7EA7C0-$A82F` | battle entry: preload state `BDP`, its two MVN stubs and 8 enemy-picture jobs `BDP_E` (bt_backdrop.asm BdPreStep) |
| `$7EC800-$7EFFEF` | battle entry: preload output (backdrop tile chunk 1 `BDP_C1` `$C800`, map `BDP_MAP` `$D800`, enemy pictures from `$DF00`; also the idle VWF canvas `$B000-$C7FF`); backdrop chunk 0 goes to `$7FC000` |
| `$7EA000` | menu text pool: `MV_CELL` (1 KB, pool tile + 1 per BG3 cell), `MV_USED` (`$7EA400`, 256 bytes) |
| `$7F0000` / `$7F8000` | decoded map, low and high bytes of each metatile index |
| `$7FC000-$7FFFFF` | LzrUpload's buffer: one 16 KB chunk of a tileset's tiles while a map loads, and of battle art (chunks up to `$7FFFEF`, its MVN stub at `$7FFFF0`) |

Character record offsets (`CHR_*`, src/game/party.asm): level 0, xp 2 (4 bytes), hp 6, mhp 8, lp 10, mlp 12,
str 14, def 16, mag 18, res 20, agi 22, luck 24, weapon 26, armour 27, charm 28, status 29, arts bitmask 30 (4 bytes).

## VRAM (src/inc/vram.inc, word addresses)
`$0000` BG1/BG2 4bpp tiles (1024) · `$4000` BG3 2bpp tiles · `$4C00` BG3 map 32x32 ·
`$5000` BG1 map 64x32 · `$5800` BG2 map 64x32 · `$6000` OBJ tiles (512).
In battle BG1/BG2 maps are 32x32, so `BtInit` moves the BG3 map to `$5400` (`VRAM_BG3_MAP_BT`, flag `bg3_alt`: the
NMI uploads `bg3_buf` there) and BG3 tiles 384-511 (`$4C00-$4FFF`) become VWF canvas tiles 256-383 for the
status window. `FieldSetupPPU`, the title and game over clear `bg3_alt`. Outside battle the pool (`MvAlloc`) stops
at `VWF_FIELD_TILES` (256), because tiles 384+ are the BG3 map there.
Every menu picture of a hero is its 48x48 dialogue portrait (UI review r2 P2-6): `MnFaceShow` (A = char, X = slot
0-3, t0/t1 = x/y, t2/t3 = first face row / rows of 8 px) on the main menu (whole), item/art pickers (rows 0-4),
the Arts header (rows 1-4) and Status (whole), and the file screen. Faces use OBJ tiles 256-447 (two 6x6 blocks per
16-tile row) with OBJ palettes 4-7; `MF_ID` caches which face a slot holds (`MnFaceForget` in `MnBegin` and
`MnFileExit`); the file screen saves palettes 4-7 to `FS_PALSAVE` and `MnFileExit` restores them. A whole face is
nine 16x16 sprites, a cropped one 8x8 sprites. `MnDrawPortraits` ends in `MnDrawFaces`.
Menu numbers are VWF too: with `mv_on`, `PrintNum` prints its digits right-aligned in the same max(width, digits)
cells (`PrintRight`, a pixel offset `MV_XOFF` for `MvPrintStr`; width 0 = left-aligned). `MnCapBegin`/`MnCapEnd`
capture PrintChar/PrintNum output into `MV_CAPBUF` and print it right-aligned (gold, time, Exp.). It calls `FaceOff` first, so a dialogue face is put back.
Dialogue portraits (src/field/face.asm) use OBJ tiles 256+ (the second name table, 36 tiles, uploaded by DMA queue
when a page with a face opens) and borrow OBJ palette 3 (saved to `face_psave` and restored by `FaceOff`, which
`TextClose` calls). `FaceDraw` puts nine 16x16 sprites at the box's left (called right after `OamClear` in
ScriptFrame and FieldFrame), `FaceHole` blanks the 6x6 BG3 window cells under them, and on maps that mask OBJ from
the main screen (TMW) the OBJ bit is cleared while a face is up. Text starts at `FACE_TEXT_X0` = 52 px on face pages.
BG3 text tiles: `$5F` empty, `$60-$68` window frame, `$69` cursor, `$6A-$6D` arrows, `$6E-$6F` haul bar, `$70-$73` battle status icons (poison, sleep, swallowed, KO), `$74-$75` list scroll markers (up, down); VWF canvases from tile `$80`.

## TV-safe layout (Dec 15)
Every window frame sits inside cols 1-30 and rows 1-26 (8 px in from each edge; CRTs crop the outer 8 px).
Field menus: main menu party window cols 1-20 rows 1-26, commands/time/gold/location at cols 21-30 (location
wrapped by pixel width with `MnPrintWrapPx`: A = pixel limit, breaks once at the last space that fits, buffer
`MW_BUF`); description window `MWIN 1,1,30,4`; Items/Arts/Equip/Status/Options/shop/file screen windows all
from col 1 to col 30. Lists stop at row 24 or 25 (the frame's bottom row is 26): Items 9 rows, Arts 7, Equip
candidates 4 (rows 18-25), shop 8. Battle: message bar cols 1-30 rows 1-4, lists rows 1-8 + description rows
9-11, victory panel rows 1-9, `BtSay` rows 19-26 over the command and status boxes (redrawn after; sprite review r3); command box cols 1-7 and status window cols 8-30, both rows
19-26 (top edge y 152 unchanged: party feet, `FX_STAGE_BOT` and the Mode 7 band end stay). The dialogue box
(cols 1-30, rows 19-26 or 1-8), title and game over were already inside.

## Variable-width text canvases (core/vwf.asm)
A canvas is a rectangle of unique BG3 tiles mirrored in `vwf_buf`; glyphs are drawn at any pixel position and the
dirty tile range is uploaded in NMI (at most 160 tiles a frame, 48 when the BG3 map goes up in the same NMI: the cap
is in `nmi_ptr+2`, set by the NMI). `VwfPutChar` draws a glyph in one pass over its 9 pixel rows (shadow = this
row | the row above, shifted 1 right; masks shifted by the `VwfShiftTab` table, font.py `build_shift`, 4 KB in bank
$90; scratch `vwf_off/step/s16/b16/tmp` in direct page), ~5x the old per-row routine. `VwfClear` fills by DMA
through the WRAM port (channel 0, main code only). A full battle Item list opens in ~8 frames and scrolls in ~6, in
one NMI (no torn rows: `BtListMenu2` waits a frame before the arrows dirty the map). Several canvases can be on screen at once, each
with its own tile range set by `vwf_base` before `VwfOpen`/`VwfClear`/drawing (reset it to 0 afterwards).
| Tiles (`vwf_base`) | Canvas |
|---|---|
| 0-167 | field dialogue; battle message bar (28x2, cols 2-29, rows 2-3); battle arts/item list (26x6, cols 3-28, rows 2-7). Only one at a time |
| 0-195 | battle victory panel (28x7, `BtVicPanel`, window rows 1-9) |
| 168-197 | battle command box (5x6, 9 px rows, window cols 1-7, rows 19-26); title "Press Start" (16x2), title menu (10x5, 168-217) and game-over lines (24x3) use 168+ too; field Yes/No box (6x4, `ChoiceYesNo`) |
| 210-215 | battle list cursor column (1x6) |
| 216-219 | battle status header "HP" / "LP" (two 2x1 canvases, `BtHdrCanvas`, drawn once a battle) |
| 234-250 | battle list description strip (17x1, `BtDrawDesc`, cols 2-18 row 10; window cols 1-19, rows 9-11 under the list, clear of the heroes' turn markers; tests/test_ui_text.py keeps battle descriptions within 136 px) |
| 256-360 (battle only) | battle status window (21x5 over cols 9-29, rows 21-25, window cols 8-30 rows 19-26, `BtStatusCanvas`): 10 px rows with cursor, name, HP, LP and up to two ailment icons (VWF codes `$80-$85`, `BtsIcon`); BG3 tiles 384-509, free only while `bg3_alt` moves the map |
| 1-255 in menus | menu text pool (`MvPrintStr`, below): field menus, shops, file screen, Options, the inn box |
| 0-59 on the title | title credits (20x3, `TitleCredits`); the title prints no fixed-font clear-copy text any more |

The NMI's VWF cap is 168 tiles (48 when the BG3 map goes up); `vwf_big` raises it to 200 for one NMI (the results
panel's level-up pages, sent whole).
The battle status canvas has a second dirty range (`vwf_lo2/hi2`): `VwfNmiUpload` sends it only when the main
range is empty (and `bg3_alt` is set), and `VwfSync` never waits for it.
Both battle canvases are cached so a menu step does not repaint them: the status window keeps a 16-byte row
image per slot at `BTS_CACHE` ($7EA600; `BTS_VALID` $7EA640) and `BtsRow` repaints only rows whose name, HP,
LP or icon changed (cursor-only changes touch column 0). The command box keys on its string pointer
(`BTC_KEY` $7EA642): same text means remap cells and move the cursor glyph (`BtCmdCursorMove`). `BtStatusReset`
in battle init invalidates both. Battle lists (`BtDrawList`) fill the rows, cursor column and description
before mapping them with `VwfMap` (the tilemap half of `VwfOpen`): cursor and description go through range 2,
only the entry rows are cleared, then one wait; the list appears whole on frame ~10, not ~15-17. Measured stalls on a menu tap: 3-7 frame runs gone (profile in GOTCHAS).

A routine that draws on its own canvas while another is open (Yes/No over the dialogue, the battle names) pushes the
pen vars `vwf_x..vwf_base` and pops them after, **except `vwf_lo`/`vwf_hi`**: those hold the pending upload range,
and putting the old range back drops the new canvas's tiles (they show stale VRAM: GOTCHAS).

`VwfOpen` maps the tilemap and waits for the blank canvas to upload (use it once per window draw). To repaint an
open canvas, use `VwfClear` + drawing: that doesn't wait, so menus that repaint on cursor moves lose no input.
`vwf_mode` 1 gives a clear background (colour 0) for text straight over art (title, game over); 0 is the window background (colour 3).
Glyph `$7F` is the menu cursor (VWF only; fixed-font tile `$5F` stays empty). `VwfPrintNum` prints a number right-aligned to X, or left-aligned from X & $7FFF when X has bit 15 set.

### Menu text pool (core/text.asm `MvPrintStr`)
While `mv_on` is set (`MnBegin` .. `MnEnd`, `InnOffer`; `TextInit` and `TitleBack` clear it), `PrintStr` draws
each line of a string in the VWF: it measures the run, takes that many tiles from a first-fit pool (VWF tiles
1-255, `MV_USED` at `$7EA400`), draws them on a one-row canvas, maps the cells and advances `t0` by the run's
width in cells. `MV_CELL` (`$7EA000`, one byte a BG3 cell) remembers which pool tile a cell shows, so anything
that covers a cell gives its tile back: `PrintChar`, `Bg3FillRect`/`Bg3ClearRect`, `DrawWindow`, another
`PrintStr`; `Bg3Clear` empties the pool. Characters `$7F+` (cursor, arrows, icons) stay fixed-font cells; numbers
(`PrintNum` -> `PrintChar`) stay in the fixed font so digit columns line up; `text_attr & $0080` (clear-font
text) skips the pool. If the pool has no run long enough, that run prints in the fixed font.

## Boot and game modes
`Reset` (core/boot.asm) clears RAM and the PPU, enters native mode and FastROM, then calls `GameMain`:
the window-gradient HDMA is set up, `SpcBoot` uploads the sound driver and samples through the IPL, and it
jumps to `TitleScreen`.

Each mode owns the screen while it runs and calls `WaitFrame` once a frame:
- **Title** (menu/title.asm): New Game (`NewGameState`, then `EnterFieldFresh`) or Continue (load a save).
- **Field** (`FieldMain`, never returns): `PlayerControl`, then `FieldFrame` (NPCs, camera, map streaming,
  OAM, actors, tile animation, `WaitFrame`). Warps are requested by setting `warp_pending`.
  - Walking (playtest r1, Dec 16): from a standstill a direction other than the facing one only turns the player in
    place; it walks once held `TURN_HOLD` (7) frames (`walk_hold`, `walk_stand` in game.inc). The facing direction,
    or a direction still held as a step ends, walks at once, so held walking and corners are unchanged.
    Speed (`PlayerSpeed`, ONBOARDING C9): walk `WalkTab` 1,1,2 px a frame (12 frames a cell), run on B `RunTab`
    2,3 (about 6); the follower is given the same speed every frame. Walking into something plays `SFX_BUMP` once per
    bump (`bump_dir`) and walks Mira in place. An A press in the last `A_BUF_PX` px of a step is kept in `a_buf` and
    acted on when the step ends (cleared by `RunScript`, `StartBattle` and warps).
  - Playtest r2 (Dec 16): after any map load `stair_lock` makes the first turn wait `STAIR_HOLD` (24) frames
    instead of 7, cleared by the first step (touch slips walked straight back up a stair). NPCs' own wander/pace
    steps carry `AF_STROLL` and move 1 px a frame (16 frames a cell, slower than Mira); scripted moves keep
    `actor_speed`. Text (`TextShow`): an A/B *press* while a page types finishes it (`text_skip`); a button still
    held from the last confirm no longer rushes the next page. Shops (`ShopMenu`) open straight on the Buy list.
  - Battles are a `jsl StartBattle` (A = formation, bit 15 canlose, bit 14 a story fight with Run refused (OpBattle sets it); returns 0 won, 1 lost, 2 fled). A loss without
    `canlose` jumps to `GameOver`.
  - The field menu is `OpenFieldMenu` (bank `$83`). `MnBegin`/`MnEnd` save and restore the field screen.
  - After a battle or menu the field is rebuilt and `LightRestore` puts back the map's lighting.
- **Credits** (menu/credits.asm `CreditsRoll`, bank $83; the script op `ending` -> `EndingSequence`): resets the stack,
  a black BG3-only screen, the pages of build/data/credits.asm faded in and out, then the clear-save prompt (A: set
  GAME_CLEAR, clear WARDEN_BEATEN/SEA_HOME/H8_SEEN, put the save in Mira's room (tolle_2f 7,7) and open the file
  screen in save mode; B: title). Never returns: ends at `TitleScreen`.
- **Game over** (title.asm `GameOver`): Try Again (`GoRetry`: restores CHECKPOINT, heals, re-enters the map),
  Continue (if a save exists), To Title.

## Frame and NMI (core/nmi.asm)
- The main code fills shadows and queues DMA, then `WaitFrame` sets `nmi_ready` and waits.
  NMI does uploads only when `nmi_ready` is set, so a lag frame never shows a half-built frame.
- NMI order: force blank, OAM (544 bytes), palette (if `pal_dirty`), the queue's colour entries
  (`DmaQueueFlushCg`), BG3 map (if `bg3_dirty`), dirty VWF tiles, the rest of the DMA queue, then scroll and display registers from shadows (TM, TS, CGWSEL, CGADSUB, COLDATA x3,
  HDMA ch3 table pointer, HDMAEN, MOSAIC, INIDISP).
- Colours go up only inside vblank: the palette and the queued colours are skipped (pal_dirty stays) when the NMI
  began late (V counter 0-224 after a long main-loop DMA), because HDMA ch4 (the window gradient) writes CGADD on
  every picture line, forced blank or not, and sends a late colour upload to the wrong entries (cutscene review r9:
  ep_veil green, the Veil study's yellow backdrop). `FadeIn` also re-sends the whole palette each step.
- BG3: when a whole-canvas clear (`vwf_clr`, set by VwfOpen/VwfClear) of more than 48 tiles waits, it goes up (up to
  168, a whole dialogue page) and the BG3 map waits a frame (only for a clear: r9 held the map for any 48+ tiles and
  left a face's hole in the box under narration, review r10). TextShow syncs the clear before the first header, and a
  page that drops a face (`TextFaceOff`) waits a frame for the hole to close before drawing, so a box never shows the old page with its first 48 tiles blank (the r9 "half-line"). An empty dirty range
  (lo > hi) restarts at the next drawn tile (it used to keep the last page's hi: ~127 tiles every typing frame).
- Field upload budget (`NMI_BUDGET`, 2688 bytes, each queue entry counted at 32; `bg3_alt` 0 only, battles keep their caps): colours, the BG3
  map, text tiles and the DMA queue share it, OAM aside. The queue goes first (it can't be split), the palette's
  512 count, the map waits one NMI when it doesn't fit (`nmi_mapw`: never two running), and the text tiles get
  what is left (at least 8). A clear held back that way keeps `vwf_clr` set, so the map waits for all of it.
  Over budget the NMI ran into the picture and its top lines came out black: a new speaker's page sent the face's
  tiles (1152 queued), its palette, the box map with the face hole and 56 text tiles together and ended on line
  9-14 (cutscene review r11). Cost: a page can start a frame later. When the map waits, the text tiles wait with it
  (new canvas tiles under the old map showed a speaker's name in the wrong place and colour before the face, r12).
- TextShow with A/B held (or message speed 0) draws a whole page in one go, ~5 frames of glyph work: it now takes a
  frame every 20 characters, so the name and face show first and the box isn't left blank through the burst (r12).
- `DmaQueueVram` over budget waits a frame (`WaitFrame`), and that can come halfway through a frame's OAM build
  (an actor's new frame queued after a face's tiles in DrawActors); it sets `oam_hold` so that NMI keeps the last
  whole OAM (review r10: Mira and Tamsin vanished for a frame at the clock heart).
- DMA queue: `DmaQueueVram`, `DmaQueueVramCol`, `DmaQueueCgram`. Entry = vaddr.w, src.l, len.w, flags.
  Use `FlushQueueNow` during forced blank.
- After NMI, `WaitFrame` reads the joypad: `pad_held`, `pad_pressed` (new this frame), and `pad_repeat`
  (pressed plus d-pad auto-repeat: 16 frames, then every 4). Every NMI (lag frames too) also latches new presses
  into `pad_latch` (edge against `pad_lprev`); while `pad_buf` is set (the battle Arts/Item list) `WaitFrame` ORs
  that into `pad_pressed`, so a tap shorter than a slow repaint is not lost. Elsewhere it stays off: turning it on
  game-wide changed what the chain bots' short taps do (play_ch6 lost its world-map grind).
- When `hdmaen_shadow` bit 3 is set, `WaitFrame` first calls `LightBuild`. It runs outside NMI but inside
  WaitFrame, so it must not touch `t0-t7` or X.

## HDMA channels
| Ch | Use |
|---|---|
| 0 | general DMA (NMI uploads) |
| 1 | field: flood ripple (mode 3 at `$0D`: BG1HOFS x2 + BG1VOFS x2, so only BG1 ripples; water.asm); the `slide` script op (BG1HOFS band, OpSlide in script.asm, shares the flood's buffers, so never during a flood); the fort yard's searchlight (WH0/WH1 per line, mode 1 to `$26`, beam.asm, same buffers; never on a flood map). Battle: backdrop parallax, BG2HOFS per line (bt_backdrop.asm, table rebuilt every four frames, a quarter a frame, at `$7E6200`); in a Mode 7 battle, BGMODE per line instead (1 on lines 0-31 for the top message window, 0-63 while a list is up; 7 down to line 159; 1 below; bt_mode7.asm) |
| 2 | field: flood tint and surface line (mode 4 at `$30`: CGWSEL, CGADSUB, COLDATA, SETINI=0 per entry; the surface is one line adding the sub screen (BG1 is put on TS while flooded) and one faint fixed-colour line, clipped to the lantern disc on dark maps; tables `$7E6700`/`$7E6780`); fog banks on `fog` maps (mode 2 to COLDATA: green, then red + blue at 3/4, every 2 lines from `FogProfile` + `FogLift` per thickness, scrolled by cam_y + frame/4, tables `$7E3400`/`$7E3600` paired with the light buffer; FogBands in light.asm, pointer via `water_cptr`, so never on a flooded map). LightRestoreCore turns ch2 off first; @fog or WaterRestore turn it back on. Battle: backdrop sky gradient, CGRAM colour 0 per line (mode 3 to CGADD/CGDATA, the ROM table copied to `BD_SKY`+5 so a hit quake can shift it) |
| 3 | lantern light on dark maps: WH0-WH3 every line (DMAP `$04` to `$26`), double-buffered table in CLOUD_TBL (`$7E2800/$2C00`; dark maps never have clouds). Window 1 = outer circle (`LIGHT_RO`), window 2 = inner circle (`LIGHT_RI`), each edge jittered 0-2 px per line (`LightRim`). BG1/BG2/OBJ are masked outside window 1 (W12SEL `$33`, WOBJSEL `$83`, TMW via `tmw_shadow` = `$13`): black. Colour math (subtract `LIGHT_DARK`) is prevented inside the colour window = window 2: full light inside, a dim ring between. NMI writes TMW from `tmw_shadow` only while HDMA ch3 is on, so battle, menus and lit maps are never masked. On lit maps with the `clouds` flag: cloud shadows, WH0-WH3 per line (DMAP `$04` to `$26`), table in `$7E2800/$2C00`, colour window = W1 OR W2, CGWSEL `$10`. Lit maps listed in `ShaftMaps` (build/shafts.inc from tools/art/shafts.py) get light shafts instead: the same per-line windows from static, map-anchored shapes (`ShapeSets` set N, `light_set` = N*32; set 0 is the clouds) and a warm colour-math ADD on BG1/BG2/OBJ (CGADSUB `$13`, `SUN_R/G/B`; map flag `caustic` turns the clouds into an ADD of `CAUSTIC_R/G/B` with per-row wobble, `light_rx`; the abbey nave's map flag `shaft` is a separate single band, ShaftBuild). **Beams** (the Veil Lantern): `BeamMaps` rows (map, state-0 offset, bytes per state, up to 4 mirror flags, `$FFFF` = none) pick a set by mirror state (bit n = flag n set): `light_set` = base + state * stride, `light_len` = stride (32 on other maps); CloudBuild walks `light_set .. light_set + light_len`; `@put` merges a span into one already on that line in the same window (min left, max right). RAM `light_len`/`light_mg` after `storm_f` |
| 3 (battle) | Mode 7 battle only: the turret under the Argus lens, WH0-WH3 per line from the static ROM table `M7TurretHdma` (m7_argus.py `turret_lines`), colour window = W1 OR W2 (WOBJSEL `$A0`), CGWSEL `$10`, CGADSUB `$E0` (subtract + half, backdrop only, COLDATA `$E3`): the sky is darkened into a silhouette and the lens (BG1) covers its middle. While a light art tints the screen `BtM7Tick` swaps in `M7WedgeHdma` (a 22-degree cone from the lens to the party) and keeps the tint inside it; other elements tint the whole screen as usual |
| 1-2 (stage) | `stage.asm` borrows ch1/ch2 for a scene (pointers through `water_ptr`/`water_cptr`, so never on a flooded or fog map while it runs): `lightbeam` = WH0/WH1 per line (ch1, the lighthouse wedge, rebuilt every frame by `StageBuild` from WaitFrame); `ring` = BG1HOFS (ch1) + BG2HOFS (ch2) wobble band; `sky` = eyepiece window (ch1, ROM `SkyEyeHdma`) + colour-0 sky gradient (ch2 mode 3, ROM `SkyGradHdma`); while it is up `TextPlace` always puts the box at the bottom (the circle fills the top), and `sky off` parks the stars already in this frame's OAM; turning `sky` on closes an open text box first (a box left at the top would sit inside the circle); the Mode 7 `vista` uses ch1 for its beam. Each turns ch3 (lantern) off and puts it back through `LightRestore` |
| 3 (battle) | Mode 1 battles: enemy motion (battle/bt_motion.asm). Mode 3 at `$0D`: BG1HOFS x2 + BG1VOFS x2 per line, run-length table rebuilt by `EmBuild` (segment by segment from the band edges and breathing thresholds, not line by line; skipped when a hash of every band, offset and threshold plus the BG1 scroll equals last frame's (`em_sig`/`em_ok`) and no FX wave runs, since frame overruns drop the bots' taps) (WaitFrame, while `em_on`) into `EM_TBL` (`$7E9000/$9400`); while a battle FX wave or sink runs (`fx_wvn`...) it writes one entry per line adding `FX_WAVEH`/`FX_WAVEV`; the NMI writes `light_ptr` to the channel. Each enemy's band of lines gets the base scroll (`bg1_hofs`/`bg1_vofs`) plus: breathing (lines above `em_th1`/`em_th2` from the feet rise 1/2 px on a 128-frame cycle, per-slot phase) or a +-2 px hover bob (`b_fly`), or a pendulum (`b_pend` = EnemyGfxTable bytes 14-15, kept in the party-only `b_upl` words of the enemy slots: lines below the pivot shear by dy * k * swing / 512 px in 4-line runs, `EmSwing` 128-frame beat, no breathing; the Warden pictures), the attack lunge (HOFS = -`b_offx`, BtAttackAnim moves an attacker 15 px) and a hit shake (`b_shk,x` frames of +-2 px; BtDealDamage sets 12). A line belongs to the first slot whose band covers it. `EmOn` (after BtM7Init, skipped when `m7_on`) / `EmOff`; `em_on` lives in low RAM after `w_mast` because WaitFrame reads it |
| 4 | window colour gradient: one channel (mode 3 to CGADD/CGDATA), one 1-line entry per scanline rotating through the four text palettes' colour 3 (CGRAM 3/7/11/15), so each changes every 4 lines; one table per window theme (`WinGradPtrs`, tools/art/wingrad.py). It used four channels (4-7) until battle FX r1 |
| 5 (battle) | battle FX (bt_fx.asm): the boss entry tear (BG1HOFS per line, mode 2) only |
| 5-7, 1 (field) | field hardware effects (hwfx.asm, see "Field hardware effects"): ch5 window 1 (glow, mode 1 to `$26`) or windows 1+2 (aurora, mode 4), ch6 COLDATA (mode 2), ch7 TM (letterbox, mode 0), ch1 BG2HOFS (swell, mode 2, via `water_ptr`, only when no flood/beam has ch1). The Codex chart uses ch5 for BGMODE and ch7 for TM (static ROM tables) |
| 6 (battle) | battle FX (bt_fx.asm, `fx_h6on`): WH0-WH3 per line (mode 4 to `$26`, double-buffered tables at `$7E8000`/`$8400`, 899 bytes, `$F0` headers at 0 and 449) for Art shapes (column, beam, rays, letterbox, cone/circle) and death dissolves; the NMI writes `fx_h6ptr`, `fx_w12` (W12SEL), `fx_wobj` (WOBJSEL) while `fx_h6on`. Also the entry iris (its own mode-1 WH0/WH1 table: 112 two-line entries, `FxIrisRows`), and BG2HOFS per line during the boss tear. Off in Mode 7 battles (ch1/ch3 belong to the lens) |
| 7 | battle entry on world/dark/night maps (battle.asm `BtShutter`: mode 0 to INIDISP, tables `$7E8C00`/`$8C80`, start frame `$7E8CF0`, after HwPause). Field, Deep Clock only (clockfx.asm `JoltTick`): the tick, a band of shade run down the screen every 128 frames, mode 0 to INIDISP from `clk_tbl` (bank `$7E`, game.inc); on only while the band runs (escapement, gears, pendulum maps). It shares ch7 with hwfx's letterbox: JoltTick sets ch7 up at each wave, starts none while `hw_lb`/`hw_lbh` is up, and only ClockRestore after its own wave switches ch7 off. `ClockTickOff` (called first by `FadeOut` and `FieldEnterMap`) ends a running wave, and FieldEnterMap writes HDMAEN 0 with the forced blank: a wave left running through a load writes INIDISP $0F every line, lifts forced blank and loses LoadMap's tile DMA (art r12 garbled pendulum shaft; tests/test_clock_tick.py). ClockFrame saves `t0-t7` (ScriptFrame callers count in them) |
| 7 (battle) | CGADSUB per line (bt_fx.asm FxMathHdma, FxInit): colour math on the stage only, off below FX_STAGE_BOT (152) so tints and flashes never wash the status windows. Not in Mode 7 fights |

## Lighting (field/light.asm)
- Map flag `dark` (4): window 1 cuts a ragged, flickering circle (radius 60) around the player, and
  subtractive colour math darkens everything outside it (`cgwsel=$20`, `cgadsub=$B3`, coldata `$E0|8`).
- The void stays black inside the circle: on a dark map `LightVoid` sets the tileset's void colours
  (`TsVoidTable`, from `ts.void` in `ts_<name>.py`: the colours only the out-of-map wall mass uses) to black
  in `pal_buf`; on a lit map it copies them back from the tileset's ROM palette, because a map change that keeps
  the tileset doesn't reload it. Colour math is off inside the circle, so without this the mass shows as a grey disc.
- Map flag `night` (8): a half-add tint, colour = c/2 + fixed/2 on BG1 BG2 OBJ and the backdrop (cgadsub `$73`, fixed
  colour `NIGHT_R/G/B` via `coldata2/3_shadow`): values keep their order instead of crushing to black, and sprites in
  palettes 4-7 are tinted with the scene. Once `F_SIGNAL_DONE` is set the same maps use the paler `DAWN_R/G/B`.
- Baked night (Ch5 r2): a tileset with `ts.night = True` (fort_out, fort_yard, fort_sea, seabed_shoals) has the night
  baked into its palettes at build time (`tileset.night_colour`: half saturation, a gamma that keeps the darks dark,
  a navy lift; palettes in `ts.night_keep` stay as painted, the fort's fire palette 5, so flames and the Argus lens
  glow). `TsNightTable` (one byte per tileset, build_tilesets.py) marks them and `NightBaked` (light.asm) tests the
  current tileset. A night map on such a tileset skips the half-add fog: `@bpool` draws the map's lamp pools
  (tools/art/shafts.py `lamp()` entries, the sunlight-shaft machinery on HDMA ch3) with a warm add `NPOOL_R/G/B` +
  `BRIGHT`, sprites included; after `F_SIGNAL_DONE` `@bdawn` lifts the whole screen a little (`BDAWN_R/G/B`).
- The fort yard's searchlight (field/beam.asm, maps with flag `beam` (the fort yard) until `F_ARGUS_BEATEN`): HDMA ch1 draws a wedge in
  window 1 from the Argus (world 392,80: the lens of `ts_fort.argus_tower`, drawn on the north wall over the keep
  gate) that sweeps +-45 degrees; WOBJSEL `$20` and CGWSEL `$20` turn the night tint off inside it (on a baked-night
  tileset instead CGWSEL `$10` + an add of 7,7,6 light the wedge, and HDMA ch3 goes off: ch1 owns WH0/WH1). `BeamBuild` (in WaitFrame, `beam_on`) walks the two edges down the screen with `BeamCot` and notes
  whether the player's line puts them inside (`beam_hit`); `BeamCheck` (main loop) runs `f5_beam` unless the cell
  north of the player is solid or the player is on or right below a warp (a doorway): those are shadow. The sweep holds still while a script runs (`field_mode`), so the beam stays
  on the player through "the beam stops dead on them", and restarts from its left end afterwards. After the Argus
  fight (`F_ARGUS_BROKEN`) the beam keeps sweeping until the lever (`F_ARGUS_BEATEN`); `f5_beam` then throws the
  player back to the west wall instead of starting a fight. `LightRestore` calls `BeamRestore` last.
- Script op `haul GAIN KICK` (OpHaul, script.asm; the lever): a BG3 window with a 14-cell bar (font.py UI tiles
  `bar_full`/`bar_empty` at $6E/$6F) that fills by GAIN a frame while A is held and sinks by 1 a frame when released (slow, so taps visibly move it: no control text, review r15);
  every 32 held frames the lever jerks back by KICK (SFX chain, a 3-px jolt). With the beam on, `HaulGutter` zeroes
  the beam's colour on pseudo-random frames, more often as the bar fills; `BeamRestore` at the end. It borrows the
  `slide_*` variables (game.inc `haul_*` aliases).
- `LightRestore` applies the current map's mode. It's called on map entry, after battles and menus, and after `ScreenFlash`.
  Battle, menu, title and game over clear colour math and the coldata2/3 shadows themselves.

## The sand-yacht world map (field/world.asm, bank $86; Chapter 6)
- Entered by the script `warp world X Y dir` (cell coordinates on the 128x128 plane): `DoWarp` sees `MAP_WORLD`
  (`$00FF`) and jumps to `WorldEnter`, which owns the frame loop (`WorldMain`) until the player docks.
- Mode 7, 1024x1024 plane, 8bpp chars (colours 1-126), sprites in CGRAM 128-255. Perspective: HDMA ch1 (mode 3)
  writes M7A/M7B and ch2 writes M7C/M7D per line from tables in `$E4-E6` (one pair per 64 headings; NMI
  points `$4314/$4324` at the bank in `w_bank`). Lines above the horizon sit off the plane (M7SEL `$80`:
  transparent), and ch4 paints colour 0 per line there (sky gradient, `WorldSky`); ch5 adds a haze with COLDATA
  (`WorldFog`, CGADSUB `$01`); ch6 (mode 0, `WorldSelHdma`) switches M7SEL to `$C0` from `WORLD_HORIZON` down,
  so off the plane repeats character 0, which m7world.py makes the rim's haze tile (a map edge fades into haze
  instead of ending in a wall with sky under it). HDMAEN `$76`. The camera is 256 px behind the yacht (WORLD_BACK; WorldCamera adds sin/cos * 256 >> 8 unscaled), KS 136, yacht at screen line 176.
- Terrain bytes (class | region<<4) are copied to `$7F0000` (shares MAP_BUF); `WorldClassMax` gives each class a
  top speed (0 = can't sail; `WorldSpeed` opens water at `W_FLOAT_MAX` once `FLOAT_HULL` is set, and ice at `W_ICE_MAX` (40) once `LANTERN_MAST` is: `w_float`, `w_mast`). The first frame out on ice (`w_cls`, the class under the yacht, changes to ice) caps the fight counter at 3000 (about 190 px), so the polar crossing has its fight early. (Ice once counted double too; with the shorter `W_ENC_MIN` that put three fights in a row on the crossing.) Lit towers raise
  their basin's tide (`WorldTideApply`, lists per basin in `$E3`).
- Interlude A's tide race (`WorldRaceSetup`, `WorldCreepTick`): while `IA_RACE` is set and `IA_DONE` isn't, one
  `WorldCreep` cell turns to water every `WORLD_CREEP_RATE` frames: terrain byte at once, plane byte through the
  general DMA queue (one byte, VMDATAL). `w_creep` = byte offset of the next entry; `WorldEnter` asks for a fresh
  start (`$FFFE`), `WorldReenter` (after a battle) keeps it and writes the cells reached so far back in with the
  screen off. The last cell sets `IA_SLOW` and `WorldMain` docks at once at `WORLD_DOCK_RACE_LOST` (the `race_lost` entry: Gale
  Rock's isle), so a lost race starts over from there. Music `tidal` while it runs. Docks have a condition flag: the abbey
  dock exists only while `IA_RACE`, the Mire's only after `IA_DONE`, Gale Rock's after `SKERRY_LIT`.
- Fights: a distance counter (`w_enc`, 1/16 px) and the region's encounter group (`WorldRegions`); `StartBattle`
  returns through `WorldReenter` while `world_on`. Docks: within 24 px of a dock, A runs `WorldDock` ->
  `WorldLeave` -> `FieldEnterMap` -> `FieldMain` (stack reset).
- RAM: `world_on`, `w_*` at `$01xx` after the beam vars (ram.inc asserts they end below `$0200`).

## Rain and lightning (field/storm.asm, map flag `storm` 256, in the header's high flags byte)
- `StormRestore` (last in `LightRestore`) uploads two 8x8 drop tiles to OBJ tile 96 (field OBJ tiles 96+ are
  free: actor slots use 0-95) and three colours to OBJ palette 3. `SprPalSlot` keeps that palette free on storm
  maps (the 8th palette shares slot 6).
- `StormTick` (in `FieldFrame`, after `DrawActors`): 28 drops whose positions come from `frame_count`, a ROM
  seed table and the camera (no per-drop RAM), and lightning every 3-8 s: a double flash of fixed-colour ADD on
  BG1, BG2, OBJ and backdrop (`cgadsub_shadow $33`, COLDATA white decaying, `StormFlash`) with `SFX_STORM`.
  Storm maps must not use `night`, `dark`, `clouds` or `beam` (they share the colour-math shadows).

## The Deep Clock (field/clockfx.asm, bank $EB; Chapter 8)
- Pendulums: NPCs with move `swing` (mapc MOVES 6). The home cell is the bottom of the arc. `ClockFrame` (after
  `DrawActors` in FieldFrame and ScriptFrame) moves each one along `PendTab` (clockfx_art.py: 256 phases, pivot
  112 px up, +-42 degrees; phase = frame_count + home y, or frame_count/2 + home y for an actor with
  speed 1 (script op `speed`), half rate, for the teaching ledge) and draws a 32x32 brass bob (OBJ tiles 160-163,
  176-179, 192-195, 208-211) on a rod of 8x8 segments (OBJ tiles 224-240, one per slope) up to the pivot, a
  fixed world point 112 px above the home cell (on the face of the ledge above) held by an iron bracket (OBJ
  tiles 241-242), in the actor's sprite palette, and a dithered floor shadow under the bob at its home row (OBJ
  tiles 243-244). In the shaft (`MAP_CLOCK_PENDULUM`) `CameraFollow` aims halfway between the party and the
  pendulum line (`PEND_CAM_X`), so each bob's whole arc stays on screen. `NpcThink` and `DrawOneActor` skip swing actors; the actor is not solid.
  `ClockCheck` (FieldMain, after SightCheck) runs the actor's script once per pass when the bob reaches the
  player (|dx| < 18, dy -40..24; re-armed at |dx| >= 40).
- Tick: HDMA ch7 (see the channel table) on the escapement, gears and pendulum maps: a band of shade
  (INIDISP 12/10/12, 8 lines each) running down the screen, never during a fade (`inidisp_shadow` != 15).
- Mira's lantern: on the wells, crown and heart, from `WL_MIRA` until `CL_CROWN`, a fixed-colour subtract
  (`CLK_DIM`, one less on the crown, already the darkest room) on BG1/BG2/OBJ/backdrop, per channel from
  `DimRed`/`DimGreen`/`DimBlue` (art r6: more red than blue, so the rooms go cold as well as dark). `DimTick` re-reads the flags every 8 frames and steps one level, so the
  light drains while the scene that sets `WL_MIRA` plays, and comes back at `CL_CROWN`, with no script op.
- The heart's clock hands (art r14/r15): on MAP_CLOCK_HEART `HandFrame` draws both hands as sprites from the hub
  (world 264,296), always, so they keep one look from the first frame to the last; the dial (ts_clock `face_decal(
  hands=False)`) is painted without them. Minute hand: 8-row segments (`HandTab`/`HandChr`, clockfx_art.py), bright
  gold, from `HAND_R0` 16 px above the hub (art r22: at 24 the 42-degree rest stopped short of the hub ring) to
  a tip 96 px out, lean `clk_ha` -42..42 degrees (positive = left of XII; 30 = XI).
  Each HandTab row (22 bytes) gives every segment its own slope tile and offset, taken from where the true line
  crosses that segment's bottom and top edges, and `hand_xb(k)` fixes each tile's bottom-edge column, so the
  segments join exactly (art r16: shared slopes with rounded offsets left jogs).
  Hour hand (art r17): a spade, a 9 px maroon shaft with bronze lit and shadow edges swelling to a 19 px head 13 px
  below its point (about 60% of the minute hand), 5 rows of 24 px strips (`HourTab`/`HourChr`, three tiles each, one
  strip set per slope, k -1/0/1), lean `clk_hh` -10..10; the shaft is wider than the minute hand so the spade keeps
  its silhouette. Art r21: the hands never share an axis (six rounds of styling the overlap at XII failed; r20's
  slotted spade read as a striped pillar): the hour hand leans 0..15 (`HOUR_MIN`/`HOUR_MAX`, strips k 0/1/2) (art r32: inside a strip each row shifts by a whole pixel, floor((y - 3.5) k / 8 + 0.5), and HourTab's rows step by exactly k from the true lean at the bottom row, so the edges never jog at strip joints; r33: from the true lean 8 px below the hub, 2 px clear of the minute hand at rest) and rests
  at `HOUR_REST` 15 through Tick and Tock, the minute hand passes it in the Tick-Tock snap, and the run brings the
  hour hand to XII three degrees a minute, landing on the last minute as the dial blooms. Tiles in the pendulum's slots (minute at ROD_TILE/PEND_TILE, hour and
  the glint at HOUR_TILE 177-223), the player's palette, after the actors (actors in front), minute before hour.
  They move in beats (`BeatCurve` 10,16,16,16: the same snap for Tick and Tock, no overshoot; a glint at the minute
  tip on landing), then hold. Marks by flag (ending.evt e8_chair): none 42/15 (`MIN_REST`, `HOUR_REST`), `CK_TICK` 33/15,
  `CK_TOCK` 0/15, `CK_RUN` a beat every RUN_PERIOD frames for 5 beats, the minute hand by `RunMin` (0, -18, -22, -26, -30:
  art r25 holds XII a beat, then steps straight to the 1:3 angle, since the near-vertical leans read as a zigzag),
  the hour hand 3 degrees each (to XII). Each
  beat lights the dial (`HandBloom`, art r18/r19): the face's colours (palette 6 colours 6-11 and their copies in
  palette 7, which the chair and stand cells use; `BloomTab`, generated by `clockfx_art.bloom_tab` from the
  tileset's own palette since art r29: each palette 6 dial colour, its exact palette 7 copies, else the nearest palette 7
  colour within one step a channel; at most 12 rows; a copy's ring byte has bit 7 set and its saved colour is the dial
  colour's, art r31) are lerped ring by ring toward a gold (`BloomTgt`:
  near-white for the hub's ring, amber outside), the hub's first and each ring out 8 frames later (`BL_HIST`, the
  hub's level every fourth frame, each ring lerping toward the next sample by `frame_count & 3` (art r29: the
  lattice snapped on two levels at once); colours saved in `BL_SNAP`, both in `clk_tbl`, free in the heart because it has
  no tick). The dial stays dark until Tick (no `tint warm` steps while the lamps light): Tick lights it a little,
  Tock a little more (`BLOOM_TICK` 2, `BLOOM_TOCK` 2; art r27: 4 warmed the dial too much before the bloom), each minute of the run sends a pulse out that eases up a step
  every second frame to `BLOOM_TOCK + BLOOM_PULSE` and falls back the same way (art r24: a step a frame reached the
  rings as a one-sample jump) (art r22: `@pulse` in HandBloom); any colour under half way (f < 9), the hub's disc
  too (art r25: its pulse toward the near-white read khaki),
  warms toward an ember amber (BloomTgt row 6: a part-way lerp to the bloom's gold read olive), and the outer ring
  (BloomTab ring 3: bars, numerals, lattice) stays at Tock's level until the bloom (art r23: pulses lit it and spent
  the payoff); the last minute lights it whole; after `HOLD_FLASH` (40) frames full, the hold breathes: the hub's level moves
  every eighth frame between `BLOOM_HOLD` (13) and 16 and the outer ring (BloomTab ring 3) stays full, so only the
  hub's glow, sunburst and chapter band breathe (art r22: the whole dial stepping every 4 frames read as a strobe);
  at `HOLD_END` (120) the breath stops full, so the fade never freezes a dim inner disc (art r23) (`clk_rise` is the hold timer,
  cleared with `clk_bsv`). The script closes the box and holds ~3 s, and `FadeOut` waits 7 frames a step, not 2 (art r25: 112 f; art r35: `FadeTailF` by brightness, 8 frames at brightness 2 and 1 so the
  darkest steps linger instead of dropping to black; art r36: under brightness 6 FadeEmberPale's bar is green over 5/8
  of red, not 3/4 (`PaleT2`), and the dial's bloom colours lose their blue, so the last lines end amber-brown, not khaki),
  while `clk_bsv` is set, and every fourth step `FadeEmber` (util.asm) takes one off the green and blue of the
  bloom's bright colours (BloomTab, red >= 20; art r23: the dark ground going red read as a disc, every second step
  ended blood red), all the bloom colours once brightness is under 7 and every sprite colour, blue two a time (art r25: plum near
  black) (art r24: the ground
  drifted khaki in the tail and the party went grey before the dial), so the gold cools to ember brown instead of passing through olive (art r21). Tick and
  Tock put a glint on the point (none on the run). At the run's rests near XII (`EXACT_LEANS` 0/-6/-12/-18, art r22; was
  every lean within 10 degrees) each minute segment is the true line row by row, the tip too; art r24 draws them as
  a 3 px line (white core in the middle) whose two rows either side of each 1 px jog get one more gold pixel toward
  the other run (a 4 px bridge, `_pattern_rows`; the pattern key holds the rows above and below the segment), and the
  tip is a 1 px white point on the full line (`EXACT_TILES` OBJ 106-115/120-127, `EXACT_TIP_TILES` 241-255, one per step pattern);
  HandTab rows are 22 bytes. Art r26 (`LIT_EDGE`, `_lit_edge`): every row of every minute tile is gold with one white
  pixel at its left edge, so the white runs as one unbroken lit edge at every lean and XII is the same material (the
  white core beaded along the diagonals); non-pattern tips stay full width to a 1 px point (a taper bent the -22 tip).
  Art r27/r28: within 18 degrees of XII a beat's in-between frames hold where the hand was (r27 rounded them to the
  drawn leans: the first step became two jumps 2 frames apart), so it moves in one clean tick; the hour shaft's right edge is maroon to the ink (no slate colour 8).
  In the fade, `FadeEmberPale` takes one green and blue a step from any bloom colour whose green is over 3/4 of its
  red, so the pale gold lines go amber as they darken instead of khaki; art r28: also sprite colours 128-255 with
  red 16 and up (the minute hand's white and gold dimmed grey-olive; the party's blues are left alone).
  The XII lamp stands at 328,240 (cell 20,14), Orla at 21,15.
- On MAP_CLOCK_HEART the boss tear's burn (bt_fx.asm FxTear) is crimson (green v/4, no blue), not lantern gold, so
  the battle entries there don't flood the dial gold before the finale's bloom (Ch8 art r22). From frame 18 (the
  closing ramp) it subtracts green and blue instead (CGADSUB $B3), so the gold ring goes red-orange and dims through
  maroon (art r26: added red over gold, dimmed, read olive).
- `ClockRestore` (end of `LightRestore`) resets all of it per map. RAM `clk_*` in the staging block (game.inc).
- Mode 7 clock face (m7_clock.py): laid out like the Argus (plane tiles 40-55, colours 16-127 in the same five
  segments: 17-31 hands, 33-47 numerals, 49-63 track, 65-79 enamel, 81-95 bezel, 97-111 rim), a lit palette and
  a dark one, `M7ClockSteps` for the dark-to-gold wake (`BtM7Wake`), and `M7ClockGlowHdma`, a ch2 sky-format
  table (colour 0 per line) for the heart's floor glow behind the face in the Warden's Mode 7 phase.
  `M7ClockRingHdma` (ch3, WH0-WH3 like M7TurretHdma) is a gold ring on the floor round the face's foot: colour
  window XOR of two ellipses (WOBJLOG $08), colour math adds `M7_RING_R/G/B` on the backdrop. Above the ring the same two windows draw a
  gear train (`GEARS`, empty since art r7). The ring sits in lines 135-152: the status window covers 152 down.
  The Warden's face rests at `M7_INV_WARDEN` (0.85x), its art punch is a quarter (`BtM7Base`, `BtM7Half`,
  formation flag 4) and it never turns, so it stays clear of the front hero (art r6/r7).
  Art r7: a Mode 7 picture's map is `width x rows` tiles from a plane word (`M7Pics` entries end in
  `.dw width, rows, word`): the Argus is 16 x 16 at `M7_PLANE_T0`; the clock is `M7CLOCK_MW x M7CLOCK_MH`
  with the face `M7CLOCK_ML`/`M7CLOCK_MU` tiles in, so the plane round the face carries the works' wall
  (iron panels, gears, colours 112-127; transparent below its foot, where the floor glow and ring show).
  All 256 Mode 7 chars are shared by face and wall (243 used).

## Cutscene staging (field/stage.asm, bank $86; script op `stage`)
One script opcode, `stage SUB args...`, dispatched by `StageOp` (`StageOps` table). scriptc spells each sub-op as
its own command (TOOLCHAIN.md). Data comes from tools/art/stage_art.py (build/gfx/stage.asm, included at the end of
stage.asm): bubble art, `RelCot`, `StageEase`, the sky tables, and the `PoseFrame` stub.
- **party / emote / pose**: `StParty` spawns a party member's field sprite in an actor slot (skipped if they're
  not in the party). Emote bubbles: two slots (`bub_*`), 16x16 OBJ at tiles 100/102 (+16 row), drawn by
  `StageDraw` (from ScriptFrame and FieldFrame, after OamClear, before DrawActors) above the actor with a 5-frame
  pop. Poses: frame = `PoseFrame[actor_gfx*8 + pose]` (long label; `$FF` = no pose), held by actor flag `AF_POSE`
  ($20) so walk/face code leaves it alone; `move`/`face` clear it. `pose X kneel` also reads the actor's facing:
  up uses `KneelDirFrame[actor_gfx*2]`, left/right `[actor_gfx*2+1]` (right mirrored), when the sheet has them.
  So face the actor first, then pose it.
- **pan**: `cam_lock` + `cam_cx/cam_cy` replace the player as CameraFollow's target; `pan player` eases back and
  unlocks.
- **fadewhite / whitein / tint**: fixed-colour ADD on everything (`st_white`), and two full-screen tints
  (sepia = half add warm grey, night blue; warm1-4 = full add of a small warm colour on BG1 BG2 and the backdrop, sprites and text untouched: the heart finale). `LightRestore` ends in `StageLight`, which re-applies beam/tint, so a
  map's own light and the stage's coexist.
- **lightbeam**: the lighthouse wedge. `StageBuild` turns `phase` into a centre angle, looks up `RelCot` for both
  edges (+-`STAGE_HALF`) and writes WH0/WH1 per line into the `BEAM_TBL` double buffer; the colour window =
  window 1 and colour math adds the warm `LB_R/G/B` inside it, on BG1/BG2/backdrop only (CGADSUB `$23`, also in
  beam.asm's baked searchlight: with OBJ in the add, people in the beam went white, cutscene review r21) (on a night map whose night is colour math, the math
  is switched off inside instead, so the beam shows true colours). Soft edge: on every other line (swapping each
  frame, `frame_count`) `StSpan` pulls both edges in 1 px, so the border dithers instead of stepping hard. `above ROWS` hangs the source over the player
  (the Shoals searchlight).
- **vista NAME**: the relighting set piece. Loads the Mode 7 world plane (`WorldLoadGfx`, `WorldTideApply` with
  `st_vista` so the field's map buffer is untouched), runs `vs_tend` frames of eased camera (`VistaCamera`: the
  tower holds screen spot P while scale/rotation pull back; centre = T - M*P), white then night colour math
  (`VistaColour`), events (light-up SFX, beam on, the finale's towers answering in turn from `VistaFive`), tide
  cells uploaded 5 a frame (`VistaTide`) and tower/flare sprites; then fades to black and `VistaLeave` rebuilds
  the field. Rows are 13 words (`VS_*` offsets): target, P0/P1 pairs, scale, rotation, kind, tide list, length.
  Lerped pairs must stay adjacent (`@lerp` reads field, field+2).
- **ring X Y AMP**: the bell shock ring, 48 frames of a growing wobble band on BG1/BG2 + a white pulse.
- **sky N MODE**: looking up through a glass. TM = BG3 + OBJ, black outside the eyepiece circle (CGWSEL clip
  outside the colour window), sky gradient on colour 0, the Net's first N stars as 8x8 OBJ (tiles 104/105).
  DrawActors draws nothing while `st_sky` is set; a lightbeam is parked and comes back with `sky off`.
- **boxtop on|off|auto**: `text_mode` (0 auto, 1 top, 2 bottom; reset when a script ends). `TextOpen` resolves it into `text_top` via `TextPlace`: auto counts the actors on screen the bottom box would cover (screen y 112-215, Mira twice) and the ones the top box would (y < 64; tp_low/tp_high) and puts the box at the top when more would be hidden at the bottom. `TextRowY` gives the box row for every text path (choice boxes, faces too).
  Reset when a script ends.
- **calm**: `enc_table` = 0 until the next map load (Mira's solo walk from the Rime seal).
- `StageReset` (FieldEnterMap) clears beam, emotes, camera lock, tint, white and sky.

## Field hardware effects (field/hwfx.asm + hwchart.asm, bank $86; stage sub-ops 13-18)
Set pieces on the HDMA channels the field leaves free (5, 6, 7; ch1 for the swell). Script commands (scriptc
`STAGE`): `glow X Y R warm|cold|die|off` (X, Y in map px / 4), `swell ROW AMP|off` (ROW map px / 4),
`letterbox H|off`, `aurora on|off`, `memory on|off|void`, `chart in|towers|chain|dark|out`.

**Parallel walks** (`walk ACTOR steps...`, `walkwait`; stage.asm WalkTick): `walk` takes the same steps as `move`
(up2, face_left, aside_up) but the script goes straight on, so people walk while a text box types and waits. Up to
6 walks at once (WK_N slots of 16 bytes in the hw RAM block: actor, read index, up to 11 step bytes); a second
`walk` for the same actor replaces its queue. ScriptFrame calls WalkTick every frame (it saves t0-t7, which
ScriptFrame's callers count in). `walkwait` holds the script until all walks are done, and RunScript's end does
the same, so no one is left between cells. StageReset (a new map) drops them.

**Turn-to-speaker** (stage.asm `StSpeaker`, review r8): TextPageStart calls it with the face id of each page's
speaker header. `FaceSpr` (tools/art/stage_art.py, from faces.inc + sprites.asm; `FACE_SPRITE` maps a face key to
a sheet with another name, e.g. maro -> varrin_elder) gives the speaker's field sheet; the speaker is the member's
`cast` sprite, else the first visible actor on that sheet. Every visible party sprite (sheets 0-3) and the last
speaker (`sp_prev`) turn to face the speaker (the longer axis wins, ties to the side), and the speaker turns to
the last speaker. Actors with AF_POSE or AF_FIXDIR, or mid-step, are left alone, so poses and walks hold. Speakers
with no face ($FF) or no sprite on the map turn nobody. `autoface off` (stage op 21) stops it for the rest of a
script; RunScript's end resets it and `sp_prev`.

**Cast placement** (`party M SLOT near`, which `cast` uses; `StNear`): first a cell from `NearGap` (2 to the side,
a row back either side, 2 behind, further out) that is free and has no visible actor on it or any of its 8
neighbours, so cast members stand a clear tile from everyone; if none, `NearCells` (beside, diagonal, then further
out; never a tile straight above or below the player: that reads as standing on her head, review r14).
`party M SLOT rel DX DY DIR` (x byte 254, y byte `(dx+8) | (dy+8) << 4`) spawns at an offset from the player:
walk-ups come from behind her instead of out of her sprite.
- **glow**: a lamp's flare. Colour window 1 per line is a four-point star round a small disc (`GlowW`, radius 0-63,
  tools/art/hwfx.py) and colour math ADDS (CGWSEL `$10`, CGADSUB `$13`: not the backdrop) a colour ch6 writes per line
  (COLDATA twice: red+green, then blue) at the row's level (`GlowL`). It breathes (radius +-2, level 9-16); `die`
  shrinks it 0.75 px a frame. Prologue: the warm lamp, then the cold blue one, then out.
- **swell**: BG2 (the ground layer, so the sea) H-scroll per line below a map row; the swell grows 1 px every 10
  lines to AMP (`SwellTab`: a swell plus a chop) and rolls toward the shore. BG1 pieces (cliff lips) stay put.
- **letterbox**: ch7 writes TM per line: the bars show only BG3, so the dialogue box still draws over them. Bars
  slide 2 px a frame.
- **aurora** (also map flag `aurora` 1024: rime_isle): two ribbons (windows 1 and 2, every 2 lines) drift and
  breathe, ch6 colours them green with violet hems by fold phase (`AurG`/`AurV`, 8 fade levels x 64 phases: full above screen line 48, gone from line 104, so only the
  sky band glows and the snow and tower brick below stay untinted); anchored to half the camera.
- **memory**: the flashback filter: the stage tint 1 (sepia) on or off, a straight cut (`MEM_MOS` = 1 skips the
  BG1/BG2 mosaic ramp; raise it to bring the mosaic back: review r20 still read 4 px blocks as garbage). Liss's log on rime_top. `memory void` also hides the map at the cut (TM = BG3 + OBJ, TMW 0, both
  kept in `hw_void` for `memory off`): the memory's people stand in a sepia void. For memories of another place
  (review r13 read the void as a missing map: clock_keepers now warps to sepia copies of the real rooms instead,
  mem_* maps, ch8.evt m8_*). The stage tint `sepia` adds to BG1, BG2 and OBJ, not the backdrop.
- **chart** (the Ch4 Codex reading, x_ledger): the Mode 7 plane holds the Codex's chart (tools/art/hwchart.py ->
  build/gfx/hwchart.asm, bank `$DF`: 255 chars, colours 32-127 so BG3's 0-31 still draw text). ch5 BGMODE per line:
  Mode 7 on lines 0-147, Mode 1 below (the text band; ch7 TM: BG1+OBJ above, BG3 only below); ch4 (the window
  gradient) stays on. `vista_on` is held so the NMI writes the matrix; ChartTick (WaitFrame) eases the camera,
  turns the chart, builds the matrix and writes the tower / Clock / chain-lamp sprites (OBJ palette 7, tiles 448+)
  straight into the OAM shadow, placed with the inverse matrix (1/s from the hardware divider). AnimTick skips while
  `hw_chart`. `out` leaves through the vista's VistaLeave. Phases: in (Clock gold), towers (light one by one), chain
  (lamps run from each tower to the Clock under Brindle), dark (lamps and towers go out, the Clock turns red, the
  chart is dimmed brown by subtraction and the camera closes on the Clock).
- Life cycle: LightRestore's tail `HwRestore` switches on what's set (glow and aurora only where the map's colour
  math is free: not dark, night, clouds, shaft, beam, fog, caustic, a tint, white-out, searchlight or sky; glow wins
  over aurora); `HwPause` turns our channels off before a battle (StartBattle), a menu (MnBegin), a script `flash`
  (ScreenFlash), `fadewhite`, and the chart; `HwReset` (StageReset, a new map) clears everything. StormTick turns
  the glow's channels off for a lightning flash and back after (`HwCmRegsL`). The NMI points ch5/6/7 at
  `hw_p5/6/7` while `hw_live`; HwBuild (WaitFrame) rebuilds the double-buffered tables at `$7E8000-$8FFF`
  (battle FX RAM, free in the field). RAM: `hw_*`/`ch_*` at `$1700` above the save block (game.inc).
- ScriptFrame now runs StormTick, so rain falls and lightning strikes during cutscenes on storm maps (not while
  a stage lighthouse beam is up).

## Field engine (bank $81)
- Maps are made of 16x16 metatiles (up to 512 per map), each with a lower layer (BG2), an upper layer (BG1),
  and an attribute (`MT_SOLID 1, MT_WATER 2, MT_COUNTER 4, MT_ENCOUNT 8, MT_DOOR 16, MT_ICE 32`). An `MT_ICE` cell carries the player
  on: PlayerControl's idle path calls `PlayerSlide` (field.asm), which starts another fast step in the facing direction
  while the player stands on ice and the next cell is free, ignoring the pad (a fight or a trigger mid-slide resumes it). Maps are RLE-compressed.
  BG1 and BG2 maps are 64x32 tiles, streamed a column or row at a time as the camera moves (`StreamMap`).
  `StreamMap` steps its streamed column and row one tile toward the camera each frame (one column and one row a
  frame at most), so a camera jump of several tiles (a script `setpos` then `pan`) catches up over a few frames
  instead of skipping rows (the r4 heart pan left a black band when it jumped straight to the target).
- Actors: 16 slots, actor 0 = player. 16x24 sprite frames (192 bytes) are DMA'd when the shown frame changes.
  Each sprite palette id gets an OBJ palette slot per map (`SprPalSlot`, 8 slots). Logical slot n lives in OBJ Before the 8th slot (slot 7, which the portrait face borrows as OBJ palette 3) is taken, and when all 8 are taken, `SprPalReclaim` reuses a slot that no active, visible actor wears (never slot 7).
  palette n XOR 4, so the first four (the leader and early NPCs) are in palettes 4-7, which colour math affects:
  cloud shadows, night and darkness shade them like the ground.
  NPC movement types: still, wander, pace_h, pace_v, face, swing (6, `MT_SWING`: a Deep Clock pendulum, see below); `+watch` (bit 7 of the move byte, `AF_WATCH`) gives
  any of them a sight cone (field/sight.asm `SightCheck`, main loop after `BeamCheck`): up to 4 cells ahead,
  |sideways| x 2 <= ahead, and every cell on the line between must be open (solid metatiles hide the player).
  Spotted, the guard's own script runs as if spoken to (`scr_actor` = the guard), then 180 frames' grace.
- Follower (field/sight.asm): `FollowerTable` rows (condition a, condition b, sprite, talk script) name who walks
  behind the party (Hob, `HOB_FREED` until `ARGUS_BROKEN`). `FollowSpawn` (map entry after `SpawnMapNpcs`, and
  script op `follow`) puts a non-solid actor in the highest free slot (`follow_slot`); `FollowStep` (each player
  step start in `PlayerControl`) moves it into the cell the player just left at the player's speed, or puts it
  there if it got separated. Script actor token `follower` ($FD) addresses it (`hide follower` before a scene
  spawns the same character).
- Event-script VM (field/script.asm): bytecode with a jump table `ScrOps`. Scripts run to completion
  while the field keeps animating (`ScriptFrame`). Ops are listed in TOOLCHAIN.md under scriptc.
- Dialogue: a VWF canvas in a BG3 window with 3 lines per box, an optional gold speaker name, and a bobbing continue arrow.
  `TextShow` reads characters only through `TextGetc`, which expands the compressed strings (FORMATS.md); any new
  reader of dialogue text must do the same.

## Battle (bank $82)
- Mode 1: backdrop on BG2 (palettes 5-7, BG tiles 1-639, all 28 rows so it fills 224 lines; lines 160-223 sit behind
  the command and status windows, so they are a free mirrored copy of lines 144-159), enemies on BG1
  (tiles from 640, `BT_ENEMY_TILE0`), party as 48x48 OBJ frames (nine 16x16 OBJ each, OBJ tiles 0-127 for slots 0-1
  and 256-351 for slots 2-3, `BtMemberTile`; battle effect tiles are 128-255 and 352+), text and windows on BG3.
- Backdrop hardware (battle/bt_backdrop.asm): HDMA ch2 rewrites CGRAM colour 0 every line from the backdrop's
  sky table, so every transparent backdrop pixel shows a sky, sea, void or puddle-reflection gradient. HDMA ch1
  writes BG2HOFS per line: each line has a depth (it moves with a slow camera sway, `MPYM` of M7A=sway x M7B=depth),
  a drift class (clouds, swell) and an optional wobble (heat haze, water). The data keeps every line from 100 down
  (where battlers stand) at depth 0 with no drift or wobble, and interiors at depth 0 everywhere, so the floor
  never slides under the sprites; outdoor far layers sway at 4-5 px (bdkit.finish). `BdBuild` rebuilds the table inside
  WaitFrame while `bd_on` is set, a quarter (56 lines) a frame into the back buffer, swapped in when complete
  (`bd_half` = next quarter, `bd_sway`/`bd_x` carried; tick += 4 so the speed is unchanged; `BdOn` builds all four). The field's flood effect owns ch1/ch2 outside battle: battle parks `water_on`
  in `bd_wsave`, points `water_ptr`/`water_cptr` (which the NMI writes to the channels) at its own tables, and
  `BdOff` restores colour 0 and the flood when the battle ends.
- Mode 7 battles (battle/bt_mode7.asm; formation flag 2, `F(..., m7=True)`; flag 4 picks the Warden's clock face
  from `M7Pics` instead of the Argus, with `M7NoTurretHdma` for the turret window; it loads `M7ClockPalDark` and
  `BtM7Wake` steps colours 32-127 to gold through `M7ClockSteps`, one step every 16 frames from `m7_t` 60 to 188;
  ch2 takes `M7ClockGlowHdma` and ch3 `M7ClockRingHdma`, a gold floor ring: WOBJLOG XOR, CGADSUB `$20` adding
  `M7_RING_R/G/B`; BtM7Turret sets ch3's bank, $4334, since the ring is in $EB and the turret and wedge are not): after the normal setup `BtM7Init`
  writes the Mode 7 plane over VRAM `$0000-$3FFF` (the BG1/BG2 tile area): map in the low bytes (picture at plane
  tiles 40-55, row 0 empty), chars in the high bytes (char 0 blank), colours 16-127. BG2 is off (TM `$15`); HDMA ch1
  writes BGMODE 1 for lines 8-39 (lines 0-7 stay Mode 7: no window there) while the top message window is up (rows 1-4: battle start, art, action and target
  names; `m7_top`, set by MsgShow once box and text are mapped, cleared by MsgHide; with no message, `M7ModeFull` puts lines 0-151 in Mode 7), 7 for
  40-151 and 1 below, so BG3's windows work as usual (`M7ModeList` widens the top band to 96 lines (list and description strip) while `bt_mcur` is
  `$FFFE`, an arts/items list, set when `BtDrawList` has mapped its canvases (the description box spans the full width in Mode 7); `M7ModePanel` 88 lines for the victory panel; `BtM7Tick` picks the table each frame, and points HDMA ch7 (per-line CGADSUB, `M7MathTable..`) at the matching table so colour math stays off the Mode 1 window bands and the status window). The lens centre sits at line 97; BG1 in the Mode 1 part shows nothing
  (its tile 0 is words `$0000-$000F`, all zero, and the enemy pictures are empty `m7:` placeholders). The enemies'
  palettes 1-4 are the picture's colour segments, so hit flashes and death fades need no new code. `BtM7Tick`
  (WaitFrame, `m7_on`) computes the matrix with the CPU multiplier; the NMI writes `m7_a..m7_y` to M7A-M7D/M7X/M7Y.
  An enemy art punches the zoom (`BtM7Punch`); the lens dying topples it and kills the shutters (`BtM7Kill`).
  The turret under the lens is HDMA ch3 colour-window math over the sky (see the channel table); `BtM7Tick`
  re-asserts it every frame because `BtTint`/`BtUntint` (bt_action.asm) rewrite CGADSUB/COLDATA around each art.
- Battlers are parallel word arrays indexed slot*2: slots 0-3 party, 4-7 enemies (`NB=8`).
  Flags, status and buffs are defined in battle/battle.inc.
- The round loop picks commands (Fight, Arts, Item, Guard, Run), orders turns by agi + rand, and runs actions
  (bt_action.asm; the formulas are mirrored in tools/data/balance.py). Enemy AI uses weighted tables, with ai2 below half HP.
- Victory: XP, gold, drops, level-ups and new arts are written back to the char records (`BtWriteBack`). Each member's XP is scaled by its level over the formation's average enemy level (`BtGainXp`, `XpGapScale`; docs/ECONOMY.md).
  After the sparkle beat, `BtVicPanel` (battle.asm) shows a 9-row results window over the enemy side: a 28x7 VWF
  canvas on tiles 0-195 (message/list canvas + the command box's tiles, both idle by then). Page 1: "Victory!",
  EXP and gold counting up (A/B skips; `VpClearBox` clears just the number cells), the drop, one row per member
  (Lv, EXP to the next level, Level up! / KO). `BtGainXp` no longer prints anything: it adds each level's gains
  to `bt_vgain` (slot*10) and `BtLearnArts` notes new arts in `bt_varts` (slot*6, up to 3); then one page per
  member who levelled (level, nonzero stat gains, New Art lines). In a Mode 7 battle `bt_mcur` = `$FFFD` makes
  BtM7Tick use `M7ModePanel` (Mode 1 on lines 0-79).
- **Battle effects** (battle/bt_fx.asm, bank `$FE`; data from tools/art/battle_fx.py into build/gfx/battle_fx.asm):
  a bytecode effect player (`FxStart` A = script; `FxTick` in BtFrame, `FxDraw` in BtDrawSprites) with 24 OBJ
  particles (templates `Tp_*`: origin, velocity, gravity, frames, life), colour-math tints with ramps, window
  shapes on HDMA ch6, quake (BG1/BG2 VOFS), mosaic, per-line wave, palette cycling, flashes, enemy palette tints
  and sinking. Every Art has its own script (`ArtFxTable` by art id, enemy arts too; `FxArtScript`), hits have
  per-hero sparks (`HitFxTable`: `FX_HIT_ENEMY/BEAST`, `FX_CRIT`, `FX_ITEM`, boss intro/outro, victory). Effect
  sprites are OBJ palette 4 and tiles 224-255 + 352-511 (+ 8x8 gaps 141-143, 157-159, 195-203, 206-207).
- Deaths: an ordinary enemy whitens for 8 frames, then dissolves bottom-up over 24 frames by masking its BG1
  lines with the ch6 windows (`b_fdur`/`b_fmode`, FxShredLines) under a puff of dust; its tiles are erased at the
  end (the old row erase left a black strip). A boss (BF_BOSS, not Mode 7) is marked `FM_PEND` and its death
  script runs after the action (`BtBossDeaths`): `EnemyDeathTable` picks sink, burn, shatter, ghost, blown or
  generic per boss (battle_fx.py `BOSS_DEATH`). A dissolve waits while an Art's window shape is up (they share W1/W2).
- Entry and intro: `BtTransition` calls `FxEntry`: an iris closing on the leader for normal fights, a torn
  sideways shear + mosaic + white burn for bosses (ch5/ch6 per-line HOFS); the world map, dark and night maps keep the
  old mosaic fade (carry set). Boss intro: a quake while the name shows (FX_BOSS_IN/OUT; no letterbox: a lone top bar read as a bug, review r4).
  Critical hits: burst sprite, white flash, a 6-frame freeze and gold damage digits (`pop_pal` = OBJ palette 4).

## Menus (bank $83)
Generic list engine (`m_*` vars, draw and move callbacks), party portraits (battle idle frames as OBJ),
Items, Arts, Equip with stat preview, Status, Order, Options, Save, shops (buy and sell), title, game over.
- Main screen (UI review r1): party window cols 0-20 rows 0-25, one 48x48 face cell per member (cols 1-6, rows
  slot*6+1..+6; the 32x32 portrait sits at x 16, y = name row * 8); text from col 8 on the "name row" (`MnSlotRow`:
  slot*6+2): name + Lv, status, HP, (blank), LP. Commands cols 21-31 rows 0-16 (cursor col 22, labels col 24),
  time/gold rows 16-25, the map name rows 25-27. With `m_pcol` != 0 (the Items/Arts target picker) the party window
  is cols m_pcol..+20, rows 4-26, 5 rows a member, the same column offsets.
- Status: header rows 0-11 (48x48 face cell x 8-55, y 16-63), stats and equipment every other row from row 14.
  L / Left goes back, R / Right forward (`MnNextMember` takes the pad bits; it starts from the member on screen).
- Options (`menu_opts.asm`): from the main menu and the title. Message speed (`cfg_msg` frames a character in
  `TextShow`, 0 = the page at once), battle speed (`BtSpeedScale` halves or x1.5 every `BtWait`/`BtWaitOrButton`),
  Stereo/Mono (driver cmd `$07`), window colour (`WinGradSetup` points HDMA ch4 at the theme's table, live).
  `CfgLoad` runs at boot before `WinGradSetup`; `CfgApplySound` after `SpcBoot`.
- Save over a used file asks "Overwrite File n?" (`MnConfirmOverwrite`). Shops list only joined members who can
  use a piece of gear, gold if it raises their stat total, grey if lower (`MnShopGain`). Items lists key items last.

## Sound (src/audio)
- SPC-700 driver (driver.asm, assembled raw at ARAM `$0400`). The ARAM map is in its header and must
  match `soundbank.py`: driver `$0400-$10FF`, channel arrays `$0200` and `$1100`, sample directory `$1200`,
  instrument table `$1300` (56), SFX table `$1450` (48), samples `$14B0-$D7FF` (from `$1800` until the violin's dark top zone needed 768 bytes), song slot A `$D800`
  (field songs, 2 KB), slot B `$E000` (battle songs, 2 KB), echo buffer `$E800-$FFFF` (EDL at most 3; 5 until Dec 14,
  when the flute's key zones needed the room, 4 until Dec 15, when the sound bank was full: 2 KB of sample headroom).
- **Two resident songs.** Logical channels 0-7 play slot A, 10-17 slot B, 8-9 are the SFX channels. Only one
  slot plays; the other stays frozen. Battle, boss, Bellwraith, victory and game over (`#slot battle`) load into
  B, so after a fight the field song resumes where it stopped, with a short fade-in (audio review M7).
- **SFX borrow voices.** Each song's header names the voices it lends (`#sfxvoices`, default two unused
  channels). An SFX takes a silent lent voice first. When it ends, the music note on that voice is keyed on
  again if it is still sounding, so lead lines are never cut for long (review C3).
- Per 5 ms timer tick, whatever the tempo: vibrato (depth, rate, delay; starts at its zero crossing) and pitch
  slides. Per music tick: notes, gates, volume slides. One-shot instruments flagged `ring` ignore gates and
  rests and fade on their looped tail. One tick before a channel's next note (looking past duration bytes and
  hold/unhold), a q8 or ringing note is keyed off so its release can fall before KON; KOFF is written once per
  tick without the bits being keyed on (audio review r2 M1: a KON on a voice at full level clicks). Noise generator per channel. Echo: FIR presets (flat, soft, hall, deep),
  separate L/R volume; the buffer is cleared one page per tick at each song start (no stale echo, no stall).
- 65816 side (spc.asm): IPL upload at boot (the image spans banks `$A0`-`$A1`: SpcBoot switches source bank
  at 32 KB), then commands. Args go in ports 1-3, then a new sequence number in port 0, and the driver
  echoes it back. `$01` LOAD song (length in p2/p3, p3 bit 7 = slot B; streamed 3 bytes per handshake),
  `$02` SFX, `$03` STOP, `$04` FADE, `$05` master volume, `$06` RESUME slot A, `$07` MONO (p2 = 1: `WriteVolume` uses the centre pan for every voice; Options > Sound, `SpcMono`). `SpcPlaySong` sends RESUME
  by itself when asked for the field song slot A still holds (`spc_song_a`).
