; ---------------------------------------------------------------------------
; Game state RAM ($0800-$1EFF)
; ---------------------------------------------------------------------------
NUM_ACTORS = 16

MT_SLOTS = 8                       ; DrawMetatileNow ring (twice MT_PER_FRAME: a slot is reused 2 frames later)
MT_PER_FRAME = 2                   ; 4 DMA entries a cell. 4 cells overran vblank in the gears room (backdrop went green): keep 2
.virtual $0800
; ---- map ----
map_id:        .res 2
map_w:         .res 2      ; in metatiles
map_h:         .res 2
map_hdr:       .res 3      ; pointer to map header
cam_x:         .res 2
cam_y:         .res 2
cam_max_x:     .res 2
cam_max_y:     .res 2
cam_col:       .res 2      ; cam_x >> 4 at last stream
cam_row:       .res 2
tileset_id:    .res 2
map_music:     .res 2
field_mode:    .res 2      ; 0 normal, 1 event running
step_count:    .res 2
enc_counter:   .res 2
enc_table:     .res 2      ; encounter group for current map (0 = none)
battle_bg:     .res 2      ; backdrop for battles on this map
map_flags:     .res 2      ; bit 0: encounters on every tile
; ---- actors (word arrays, index = actor*2) ----
actor_flags:   .res NUM_ACTORS*2   ; bit0 active, bit1 visible, bit2 solid, bit3 fixed dir
actor_x:       .res NUM_ACTORS*2   ; pixel position (top-left of 16x16 footprint)
actor_y:       .res NUM_ACTORS*2
actor_dir:     .res NUM_ACTORS*2   ; 0 down 1 up 2 left 3 right
actor_move:    .res NUM_ACTORS*2   ; pixels left to move
actor_speed:   .res NUM_ACTORS*2
actor_gfx:     .res NUM_ACTORS*2   ; sprite sheet id
actor_frame:   .res NUM_ACTORS*2   ; current frame shown (index into sheet)
actor_upl:     .res NUM_ACTORS*2   ; frame currently in VRAM ($FFFF none)
actor_anim:    .res NUM_ACTORS*2   ; animation counter
actor_mtype:   .res NUM_ACTORS*2   ; movement type
actor_mtimer:  .res NUM_ACTORS*2
actor_script:  .res NUM_ACTORS*2   ; script id
actor_pal:     .res NUM_ACTORS*2   ; sprite palette (0-7) << 9
actor_home_x:  .res NUM_ACTORS*2
actor_home_y:  .res NUM_ACTORS*2
actor_sort:    .res NUM_ACTORS*2   ; draw order list
actor_tx:      .res NUM_ACTORS*2   ; tile position (destination while moving)
actor_ty:      .res NUM_ACTORS*2
actor_cond:    .res NUM_ACTORS*2   ; spawn condition (for re-checking)
; ---- buffers for streaming ----
col_buf:       .res 4*64           ; 4 columns of 32 words (bg2 L, bg2 R, bg1 L, bg1 R)
row_buf:       .res 4*128          ; 4 rows of 64 words (bg2 T, bg2 B, bg1 T, bg1 B)
mt_frame:      .res 2              ; frame_count + 1 when mt_cnt was last reset
mt_cnt:        .res 2              ; cells queued this frame (at most MT_PER_FRAME)
mt_off:        .res 2              ; byte offset of the next ring slot
stream_col:    .res 2              ; pending column (-1 none)
stream_row:    .res 2
; ---- tileset animation (field/anim.asm) ----
anim_ptr:      .res 3              ; TsAnim_<tileset> header
anim_n:        .res 2
anim_cnt:      .res 8              ; frames until the next step (per animation)
anim_frm:      .res 8              ; current frame
anim_off:      .res 8              ; byte offset of the current frame
cyc_n:         .res 2
cyc_cnt:       .res 16
field_ram_end:
.endv
.assert field_ram_end <= $0E00, "field RAM overflows into script RAM"

TEXT_DSTK = 16                     ; >= tools/scriptc.py MAX_DEPTH
.virtual $0E00
; ---- script VM ----
scr_actor:     .res 2      ; actor that triggered the event
scr_stack:     .res 3*8
scr_sp:        .res 2
scr_wait:      .res 2
scr_result:    .res 2
text_col:      .res 2
text_row:      .res 2
text_speed:    .res 2
text_open:     .res 2
choice_val:    .res 2
warp_pending:  .res 2
warp_map:      .res 2
warp_x:        .res 2
warp_y:        .res 2
warp_dir:      .res 2
spawn_left:    .res 2
; ---- field sprite palettes: OBJ slot -> sheet palette id (field/actor.asm) ----
spr_pal_ids:   .res 16
spr_pal_n:     .res 2      ; slots in use * 2
spr_pal_tmp:   .res 2
spr_pal_cmp:   .res 2     ; SprPalReclaim: the attribute bits of the slot it tests
; ---- script op `slide` (field/script.asm OpSlide) ----
slide_x0:      .res 2      ; the picture's cells x0..x1
slide_x1:      .res 2
slide_c0:      .res 2      ; first kept tile column
slide_cw:      .res 2      ; kept columns - 1 ($FFFF: none)
slide_y0:      .res 2      ; band rows (cells): y0 .. y1-1
slide_y1:      .res 2
slide_end:     .res 2      ; distance (px) and speed (px a frame)
slide_spd:     .res 2
slide_off:     .res 2      ; current offset
slide_r:       .res 2      ; scratch
slide_col:     .res 2
slide_rs:      .res 2
; ---- dialogue decompression (field/script.asm TextGetc) ----
text_dsp:      .res 2      ; bytes on text_dstk
text_dstk:     .res TEXT_DSTK  ; pending right-hand symbols of the pair codes being expanded
; ---- dialogue portraits (field/face.asm) ----
face_cur:      .res 2      ; face id + 1 on show in the dialogue box (0 = none)
face_tmw:      .res 2      ; tmw_shadow before the face (dark maps: OBJ is unmasked while it shows)
face_psave:    .res 32     ; OBJ palette FACE_OBJPAL as it was before the face borrowed it
face_row:      .res 2      ; screen tile row of the face's top (TextRowY + 1: boxtop moves the box)
face_ypix:     .res 2      ; its OAM y (face_row*8 - 1)
script_ram_end:
.endv
; script op `haul` (OpHaul) borrows the slide variables (the two never run together)
haul_v    = slide_x0     ; how far the lever has come, 0 .. HAUL_FULL
haul_t    = slide_x1     ; frames A has been held without a break
haul_gain = slide_c0     ; added a frame while A is held
haul_kick = slide_cw     ; taken back each time the engine jerks the lever (every 32 held frames)
.assert script_ram_end <= $1000, "script RAM overflows into save RAM"

.virtual $1700                  ; above the save block (save_end ~$1294; asserted below)
; field hardware effects (field/hwfx.asm): NMI and WaitFrame read hw_live
hw_live:       .res 2     ; nonzero: our channels run (NMI points ch5-7 at hw_p5-7, WaitFrame -> HwBuild)
hw_en:         .res 2     ; HDMAEN bits we own now ($02 swell, $60 glow/aurora, $80 letterbox)
hw_mode:       .res 2     ; colour math: 0 none, 1 glow, 2 aurora
hw_glow:       .res 2     ; glow kind: 0 off, 1 warm, 2 cold, 3 dying
hw_gkind:      .res 2     ; the kind a dying glow had
hw_gx:         .res 2     ; glow centre (map px)
hw_gy:         .res 2
hw_gr:         .res 2     ; glow radius (px)
hw_gcur:       .res 2     ; dying glow radius (8.8)
hw_t:          .res 2     ; frame counter
hw_buf:        .res 2     ; table buffer 0 / 1
hw_swell:      .res 2     ; swell amplitude (0 off)
hw_stop:       .res 2     ; first sea row (map px)
hw_lb:         .res 2     ; letterbox bar height wanted ...
hw_lbh:        .res 2     ; ... and now
hw_aur:        .res 2     ; nonzero: the aurora by script (the map flag also turns it on)
hw_chart:      .res 2     ; nonzero: the Codex chart is up (hwchart.asm)
hw_p5:         .res 2     ; ch5 / ch6 / ch7 table pointers (bank $7E) for the NMI
hw_p6:         .res 2
hw_p7:         .res 2
hw_o5:         .res 2     ; HwBuild scratch (runs inside WaitFrame: no t0-t7)
hw_o6:         .res 2
hw_cx:         .res 2
hw_cy:         .res 2
hw_r:          .res 2
hw_lv:         .res 2
hw_crg:        .res 2
hw_cb:         .res 2
hw_y:          .res 2
hw_l:          .res 2
hw_n:          .res 2
hw_d:          .res 2
hw_e:          .res 2
hw_w:          .res 2
hw_a:          .res 2
hw_b:          .res 2
hw_k:          .res 2
hw_al:         .res 2     ; aurora: next line to build (the table is built over four frames)
hw_at:         .res 2     ; ... time frozen for this table
hw_ax:         .res 2     ; ... ch5 / ch6 write offsets carried between the frames
hw_ay:         .res 2
hw_ab:         .res 2     ; ... buffer being built (0/1)
hw_afull:      .res 2     ; nonzero: build the whole table now (HwRestore's first frame)
bd_half:       .res 2     ; battle backdrop parallax (bt_backdrop.asm): 0 = next build is lines 0-111, 1 = 112-223
bd_sway:       .res 2     ; ... this table's camera sway (M7A operand)
bt_on:         .res 2     ; nonzero from StartBattle to its return: the NMI's world-map ch1/ch2 bank write stays off
bd_x:          .res 2     ; ... table write offset carried to the second half
ch_t:          .res 2     ; the Codex chart (hwchart.asm): frame, phase, frames in the phase
ch_ph:         .res 2
ch_pt:         .res 2
ch_x:          .res 2     ; camera now: centre (plane px), scale (8.8) ...
ch_y:          .res 2
ch_s:          .res 2
ch_x0:         .res 2     ; ... eased from these ...
ch_y0:         .res 2
ch_s0:         .res 2
ch_x1:         .res 2     ; ... to these over 128 frames of the phase
ch_y1:         .res 2
ch_s1:         .res 2
dbg_eart:      .res 2     ; test hook (fx_shots --enemy-art): nonzero = every enemy uses Art dbg_eart-1
; parallel walks (stage op `walk`, stage.asm WalkTick): WK_N slots of WK_SZ bytes: +0 actor*2 + 1 (0 = free),
; +2 read index, +4.. the step bytes as `move` encodes them, $FF-terminated
wk_slot:       .res 6*16   ; WK_N * WK_SZ
wk_on:         .res 2      ; slots in use
wk_tsave:      .res 16     ; t0-t7 across WalkTick (ScriptFrame's callers keep counters in them)
wk_y:          .res 2      ; WalkTick: the slot being stepped
wk_d:          .res 2      ; WalkTick: an aside step's first direction
walk_hold:     .res 2      ; PlayerControl: frames left before a turn-in-place becomes a walk
walk_stand:    .res 2      ; PlayerControl: nonzero = this frame's input came from a standstill
walk_ph:       .res 2      ; PlayerSpeed: frame counter into WalkTab/RunTab
bump_dir:      .res 2      ; PlayerControl: direction + 1 of the bump already knocked (0 = none)
a_buf:         .res 2      ; PlayerControl: an A press buffered at the end of a step
text_skip:     .res 2      ; TextShow: A/B pressed on this page (finish it at once)
stair_lock:    .res 2      ; PlayerControl: frames after a warp arrival when the way back is ignored
hw_void:       .res 2      ; `memory void`: TM (lo) and TMW (bits 8-12) it saved, bit 15 = in use, while the map is hidden
bg3_hold:      .res 2      ; nonzero: the NMI leaves the BG3 map alone (text tiles still go): a panel redrawn in place
                           ; is built unseen, then shown whole (menu_save.asm after an overwrite: cutscene review r25)
hw_ram_end:
.endv
.assert hw_ram_end <= $1800, "hw vars overflow into battle RAM"

; cutscene staging (field/stage.asm, script op `stage`); NMI and WaitFrame read vista_on / st_lb_on
.virtual $0F00
vista_on:      .res 2      ; nonzero: the stage vista (Mode 7 sea): NMI writes the m7_* matrix and centre
st_lb_on:      .res 2      ; nonzero: the lighthouse beam wedge (WaitFrame -> StageBuild, HDMA ch1)
st_lb_mode:    .res 2      ; 0: origin in map px (the field), 1: in screen px (the vista)
st_lb_ox:      .res 2
st_lb_oy:      .res 2
st_lb_ph:      .res 2      ; turn, 8.8 (high byte = centre angle, 256ths)
st_lb_spd:     .res 2
st_lb_buf:     .res 2
st_e1:         .res 2      ; StageBuild scratch (inside WaitFrame: no t0-t7)
st_e2:         .res 2
st_c1:         .res 2
st_c2:         .res 2
st_x1:         .res 2
st_x2:         .res 2
st_sx:         .res 2
st_sy:         .res 2
st_y:          .res 2
st_cr:         .res 2
st_dir:        .res 2
st_h:          .res 2
st_l:          .res 2
st_r:          .res 2
st_t0:         .res 2      ; op scratch (kept across ScriptFrame, unlike t0-t7)
st_t1:         .res 2
st_t2:         .res 2
st_t3:         .res 2
st_t4:         .res 2
st_t5:         .res 2
st_t6:         .res 2
st_white:      .res 2      ; nonzero: the screen is held white (fadewhite)
st_tint:       .res 2      ; 0 none, 1 sepia, 2 night blue
st_vista:      .res 2      ; set while the vista loads: WorldTideApply leaves the terrain bytes alone
bub_act:        .res 4      ; two emote bubbles: actor * 2, kind, frames left, age
bub_kind:       .res 4
bub_t:          .res 4
bub_age:        .res 4
cam_lock:      .res 2      ; nonzero: CameraFollow centres on cam_cx/cam_cy, not the player
cam_cx:        .res 2
cam_cy:        .res 2
vs_id:         .res 2      ; the vista: table offset, kind, frame, end frame, ease, scale, turn
vs_kind:       .res 2
vs_t:          .res 2
vs_tend:       .res 2
vs_f:          .res 2
vs_s:          .res 2
vs_r:          .res 2
vs_lit:        .res 2
vs_tptr:       .res 2
vs_tn:         .res 2
vs_tmp:        .res 2
vs_tmp2:       .res 2
vs_sv_on:      .res 2
vs_sv_ox:      .res 2
vs_sv_oy:      .res 2
vs_sv_spd:     .res 2
text_top:      .res 2      ; nonzero: the open dialogue box is at the top of the screen (resolved by TextOpen from text_mode)
tp_low:        .res 2      ; TextPlace: actors under the bottom box / the top box
tp_high:       .res 2
text_mode:     .res 2      ; stage op boxtop: 0 auto (top when Mira stands low on screen), 1 top, 2 bottom; reset when a script ends
vs_px:         .res 2      ; the vista tower's screen spot (offset from the centre)
vs_py:         .res 2
st_sky:        .res 2      ; stage op sky: stars lit (0 = off)
st_sky_m:      .res 2      ; 0 steady, 1 last star flickers and goes, 2 flickers and stays
st_sky_t:      .res 2
st_sky_tm:     .res 2      ; saved tm / hdmaen / beam while the sky shows
st_sky_hd:     .res 2
st_sky_lb:     .res 2
cast_slot:     .res 8      ; per party member: actor * 2 of its `cast` sprite (0 = none); script actor $E0+member
sp_prev:       .res 2      ; turn-to-speaker (stage.asm StSpeaker): the last speaker's actor * 2 + 1 (0 = none)
sp_off:        .res 2      ; stage op autoface off: nonzero = nobody turns; both reset when a script ends
sp_s:          .res 2      ; StSpeaker scratch: the speaker (actor * 2), the actor to face
sp_u:          .res 2
dbg_script:    .res 2      ; test hook: FieldMain runs script n - 1 (tools/emu/stage_test.py); never set by the game
; ---- the Deep Clock's field effects (field/clockfx.asm) ----
clk_upl:       .res 2      ; pendulum tiles uploaded since the last ClockRestore
clk_latch:     .res 2      ; bit per actor: its bob has caught the player this pass
clk_jolt:      .res 2      ; this map ticks (HDMA ch7 wave)
clk_jt:        .res 2      ; frame of the running wave (0 = none)
clk_dimrm:     .res 2      ; this map dims while Mira's lantern is down the well
clk_dim:       .res 2      ; current dim level (0..CLK_DIM), stepped by DimTick
clk_dx:        .res 2
clk_rise:      .res 2
clk_rod:       .res 2
clk_step:      .res 2
clk_cx:        .res 2
clk_cy:        .res 2
clk_attr:      .res 2
clk_fx:        .res 2
clk_sy:        .res 2
clk_py:        .res 2      ; the pivot's screen y
clk_n:         .res 2
clk_ha:        .res 2      ; the heart's minute hand: its lean left of XII in degrees, signed (HandFrame)
clk_hh:        .res 2      ; the hour hand's lean
clk_bt:        .res 2      ; frame of the running beat (0 = at rest)
clk_m0:        .res 2      ; the beat's minute from / to, hour from / to
clk_m1:        .res 2
clk_h0:        .res 2
clk_h1:        .res 2
clk_gl:        .res 2      ; glint frames left at the minute tip
clk_bl:        .res 2      ; the heart's gold bloom: the hub's target level 0-16 (HandBloom)
clk_rn:        .res 2      ; CK_RUN: frame in the minute, minutes run
clk_rb:        .res 2
clk_lv:        .res 2      ; the hub's bloom level now (it leads; the outer rings follow it, BL_HIST)
clk_bsv:       .res 2      ; nonzero: the dial's colours are saved in BL_SNAP (clk_tbl, free in the heart: no tick there)
clk_tbl:       .res 32     ; the wave's HDMA table (ch7 reads it from bank $7E)
light_hold:    .res 2      ; nonzero: WaitFrame skips LightBuild (BtShutter: the lantern's flicker rebuilt its table
                           ; every frame, ~150 lines, and the battle preload on top ran the shutter at 30 fps)
stage_ram_end:
.endv
.assert script_ram_end <= $0F00, "script RAM overflows into stage RAM"
.assert stage_ram_end <= $1000, "stage RAM overflows into save RAM"



; ---- persistent game data (saved to SRAM) ----
.virtual $1000
save_start:
flags:         .res 128    ; 1024 event flags
gold:          .res 4
play_frames:   .res 4
party:         .res 4      ; party member ids (0-3), $FF empty; party[0] leads
inventory:     .res 256    ; item counts indexed by item id
save_map:      .res 2
save_x:        .res 2
save_y:        .res 2
save_dir:      .res 2
chars:         .res 4*64   ; character records (see CHR_* offsets)
save_end:
.endv
.assert save_end <= $1680, "save RAM too large (mt_buf from $1680, hw vars from $1700, game.inc)"

; DrawMetatileNow ring (field/map.asm): 8 words a cell (BG2 2x2, BG1 2x2). Low RAM: the DMA reads bank $00.
.virtual $1680
mt_buf:        .res 16*MT_SLOTS
mt_buf_end:
.endv
.assert mt_buf_end <= $1700, "mt_buf overflows into hw vars"
KNOWN = $7EA680                   ; what the party has found out about each enemy (index = enemy id, 128 bytes): bit n =
                                  ; element n (light fire frost storm water dark) has hit one, bit 6 = Fight has.
                                  ; Look shows the weaknesses / resistances found (playtest p04). Saved outside the
                                  ; checksum (menu_save.asm FS_KNOWN), cleared by NewGameState.
KNOWN_N = 128
LOOK_BUF = $7EA700                ; the Look page's text, built in battle (LOOK_LEN bytes)
LOOK_LEN = 192
SAY_TALL = $7EA668                ; nonzero: BtSay draws a 4-line page (the Look page)
AUTO_TAG = $7EA66A                ; nonzero: BtCmdText gives "Auto" (BtAutoTag)
CHECKPOINT = $7E3800              ; copy of save_start..save_end taken on each map entry (Try Again)
.assert save_end - save_start <= $800, "checkpoint buffer too small"


; tables loaded with the tileset ($7E4000+)
.virtual $7E4000
mt_attr:       .res 512           ; metatile attributes
mt_tiles:      .res 512*16        ; metatile tilemap entries: bg2 TL TR BL BR, bg1 TL TR BL BR
.endv

MAP_BUF = $7F0000                 ; decompressed map, metatile index low bytes (w*h)
MAP_HI  = $7F8000                 ; ... and high bytes (maps up to $4000 cells)
MAP_WORLD = $00FF                 ; warp target: the sand-yacht world map (field/world.asm), X Y = plane cells

; metatile attribute bits
MT_SOLID   = $01
MT_WATER   = $02
MT_COUNTER = $04                  ; can talk across
MT_ENCOUNT = $08                  ; random encounters
MT_DOOR    = $10
MT_ICE     = $20                  ; sliding ice: the player is carried on until blocked (field.asm PlayerSlide)
