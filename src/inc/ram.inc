; ---------------------------------------------------------------------------
; Work RAM layout. Low RAM ($0000-$1FFF) is reachable from banks $00-$3F/$80-$BF
; with absolute addressing; bigger buffers live in $7E2000+ (long addressing).
; ---------------------------------------------------------------------------
.virtual $0000
; direct page scratch: free for any routine (not preserved across calls)
t0:      .res 2
t1:      .res 2
t2:      .res 2
t3:      .res 2
t4:      .res 2
t5:      .res 2
t6:      .res 2
t7:      .res 2
ptr0:    .res 4
ptr1:    .res 4
ptr2:    .res 4
ptr3:    .res 4
; NMI-owned scratch
nmi_t0:  .res 2
nmi_ptr: .res 4
scr_ptr: .res 4      ; event script pointer
text_ptr: .res 4     ; dialogue text pointer
; VwfPutChar scratch (core/vwf.asm)
vwf_off:  .res 2
vwf_step: .res 2
vwf_s16:  .res 2
vwf_b16:  .res 2
vwf_tmp:  .res 2
dp_end:
.endv
.assert dp_end <= $50, "direct page vars overflow"


.virtual $0050
frame_count:   .res 2
nmi_ready:     .res 1     ; main loop sets 1 when frame is ready for upload
nmi_in:        .res 1
pad_held:      .res 2
pad_pressed:   .res 2     ; newly pressed this frame
pad_prev:      .res 2
pad_repeat:    .res 2     ; pressed + auto-repeat (for menus)
pad_rep_timer: .res 1
inidisp_shadow: .res 1
tm_shadow:     .res 1
ts_shadow:     .res 1
tmw_shadow:    .res 1     ; TMW (window masking on the main screen), written only while HDMA ch3 is on (dark maps)
bg1_hofs:      .res 2
bg1_vofs:      .res 2
bg2_hofs:      .res 2
bg2_vofs:      .res 2
bg3_hofs:      .res 2
bg3_vofs:      .res 2
cgwsel_shadow: .res 1
cgadsub_shadow: .res 1
coldata_shadow: .res 1
coldata2_shadow: .res 1   ; extra COLDATA writes (per-channel tints), 0 = none
coldata3_shadow: .res 1
mosaic_shadow: .res 1
cgadsub_hdma:  .res 1     ; CGADSUB as the NMI wrote it: battle HDMA ch7 reads this per line, not the shadow, so a
                          ; change mid-frame can't meet the previous frame's COLDATA (Deadeye's black frame, FX review r6)
hdmaen_shadow: .res 1     ; HDMA channels enabled each frame (window gradient)
bg3_dirty:     .res 1     ; nonzero -> upload BG3 tilemap buffer in NMI
pal_dirty:     .res 1     ; nonzero -> upload palette buffer in NMI
oam_hi_dirty:  .res 1
rng_state:     .res 4
dmaq_count:    .res 1
dmaq_arg_vaddr: .res 2
dmaq_arg_len:  .res 2
dmaq_arg_src:  .res 3
dmaq_bytes:    .res 2     ; bytes queued this frame
oam_index:     .res 2     ; next free OAM slot * 4
fade_target:   .res 1
fade_step:     .res 1
light_ptr:     .res 2     ; HDMA ch3 table address (lantern light), set by LightBuild
light_buf:     .res 2     ; current light buffer offset (0 / $200)
light_cx:      .res 2     ; LightBuild scratch (runs inside WaitFrame, so no t0-t7)
light_cy:      .res 2
light_fl:      .res 2
light_line:    .res 2
light_hw:      .res 2
light_l:       .res 2
light_vp:      .res 3     ; LightVoid: the tileset's ROM palette
light_vm:      .res 2     ; LightVoid: 0 = restore, else black
light_sun:     .res 2     ; extra brightness of this map's sunlight shafts (ShaftMaps, shafts.py BRIGHT)
light_set:     .res 2     ; CloudBuild: shape set * 32 (0 = drifting clouds, else a map's light shafts)
light_end:     .res 2     ; CloudBuild scratch: end of the set
light_rx:      .res 2     ; CloudBuild scratch: this row's centre x (light_cx + the caustic wobble)
water_on:      .res 2     ; nonzero: flood effect on (field/water.asm), HDMA ch1 (ripple) + ch2 (tint)
water_y:       .res 2     ; world y (px) of the water surface; everything below is under water
water_ptr:     .res 2     ; HDMA ch1 table address, set by WaterBuild (NMI writes it)
water_cptr:    .res 2     ; HDMA ch2 table address
water_buf:     .res 2     ; current buffer offset (0 / $280)
water_ca:      .res 2     ; COLDATA pair above the surface
water_cb:      .res 2     ; COLDATA pair below it
water_ws:      .res 1     ; CGWSEL / CGADSUB of the tinted lines (the surface line adds)
water_as:      .res 1
water_wl:      .res 1     ; CGWSEL of the surface line
water_wb:      .res 1     ; CGWSEL under water
water_cg:      .res 1     ; COLDATA all-channel reset under water (then the water_cb pair)
water_line:    .res 2     ; WaterBuild scratch (runs inside WaitFrame, so no t0-t7)
water_s:       .res 2
water_n:       .res 2
bd_on:         .res 2     ; nonzero: battle backdrop parallax (battle/bt_backdrop.asm) rebuilds HDMA ch1 in WaitFrame
bd_tick:       .res 2     ; backdrop animation clock (mod 4096)
bd_buf:        .res 2     ; current parallax buffer offset (0 / $280)
bd_dp:         .res 3     ; long pointer: per-line depth bytes of the backdrop
bd_mp:         .res 3     ; long pointer: per-line mode bytes
bd_spd:        .res 4     ; drift speeds of classes 0-3 (signed, 1/16 px a frame)
bd_drv:        .res 8     ; this frame's drift offset per class
bd_v:          .res 2     ; BdBuild scratch (runs inside WaitFrame, so no t0-t7)
bd_m:          .res 2
bd_ph:         .res 2
bd_w:          .res 2
bd_wsave:      .res 2     ; water_on saved across a battle
pad_latch:     .res 2     ; buttons newly pressed at any vblank since the last WaitFrame (NMI sets, WaitFrame ORs into pad_pressed)
pad_lprev:     .res 2     ; JOY1L at the last vblank (for pad_latch)
pad_buf:       .res 2     ; nonzero: WaitFrame adds pad_latch to pad_pressed (battle Arts/Item lists; elsewhere the old edge test only)
bg3_alt:       .res 2     ; nonzero: BG3 map at VRAM_BG3_MAP_BT (battle); NMI uploads bg3_buf there
vwf_lo2:       .res 2     ; second dirty VWF range: the battle status canvas (BtStatusCanvas), uploaded
vwf_hi2:       .res 2     ; only when vwf_lo..vwf_hi is empty and bg3_alt is set; VwfSync doesn't wait for it
bts_new:       .res 10    ; battle status canvas (bt_draw BtsRow): id|absent, hp, mhp, lp, icon|active<<15
bts_changed:   .res 2
bts_coff:      .res 2
bts_diff:      .res 2
bts_y:         .res 2
.endv
.assert bts_y + 2 <= $0100, "engine vars overflow into $0100"

; OAM shadow (544 bytes)
.virtual $0200
oam_buf:       .res 512
oam_hi:        .res 32
.endv

; DMA queue: 24 entries of 8 bytes
DMAQ_MAX = 24
.virtual $0420
dmaq:          .res 8 * DMAQ_MAX
.endv

; palette buffer (512 bytes) - uploaded to CGRAM when pal_dirty
.virtual $0600
pal_buf:       .res 512
.endv

; game state vars start at $0800 (see game.inc)
STACK_TOP = $1FFF

; variable-width text canvas (see core/vwf.asm)
VWF_TILE0 = $80             ; first BG3 tile of the canvas (over the clear-font copy)
VWF_MAX_TILES = 384           ; canvases: 0-167 dialogue / battle message / battle lists, 168+ battle command box and list cursor

; big buffers in $7E2000+
.virtual $7E2000
bg3_buf:       .res 2048    ; BG3 tilemap 32x32 shadow
.endv
.virtual $7EB000
vwf_buf:       .res VWF_MAX_TILES * 16   ; variable-width text canvases (2bpp tiles)
vwf_buf_end:
.endv
.assert vwf_buf_end <= $7EC800, "VWF buffer too large"
.assert VWF_TILE0 + VWF_MAX_TILES <= 512, "VWF canvases overrun the BG3 tile area (256-383 only in battle, bg3_alt)"
VWF_FIELD_TILES = 256        ; outside battle the BG3 map sits on tiles 384-511: canvases there stay under 256

.virtual $0130
vwf_x:         .res 2       ; pen position in pixels (canvas-relative)
vwf_y:         .res 2
vwf_w:         .res 2       ; canvas width in tiles (= row stride)
vwf_h:         .res 2       ; canvas height in tiles
vwf_lo:        .res 2       ; dirty tile range (lo > hi: nothing to upload)
vwf_hi:        .res 2
vwf_bits:      .res 2
vwf_row:       .res 2
vwf_glyph:     .res 2
vwf_shift:     .res 2
vwf_col:       .res 2
vwf_x0:        .res 2       ; left margin for new lines
vwf_pitch:     .res 2       ; line pitch in pixels
vwf_rowoff:    .res 2       ; bytes per canvas tile row (w * 16)
vwf_mode:      .res 2       ; 0 = canvas on a window (bg colour 3), 1 = clear bg (colour 0, over art)
vwf_base:      .res 2       ; first canvas tile (0 = message/dialogue canvas; others keep their own range)
.endv

; misc engine vars
.virtual $0100
text_attr:     .res 2
num_buf:       .res 6
num_len:       .res 2
div_save:      .res 6
.endv

.virtual $0110
spc_seq:       .res 2
spc_song:      .res 2     ; song playing now (0 = none)
spc_song_a:    .res 2     ; field song resident in the driver's slot A (resumable)
spc_slot:      .res 2     ; 0 = slot A playing, 1 = slot B
.endv

.virtual $0120
oam_size:      .res 2
oam_x8:        .res 2
narr_mode:     .res 1     ; 1 = text shown over black after a fadeout (BG3 only lit)
.endv

; menu text in the variable-width font (core/text.asm MvPrintStr): free bytes of the $01xx page
mv_on   = $0126            ; nonzero: PrintStr draws in the VWF from the tile pool (menus)
mv_lcol = $0118            ; line start column
mv_n    = $011A            ; tiles in this line
mv_t    = $011C            ; first pool tile of this line
mv_y    = $011E            ; string index
mv_c    = $012C            ; cell offset scratch
mv_k    = $012E            ; loop scratch
MV_CELL = $7EA000          ; 32x32 bytes: pool tile + 1 shown in each BG3 cell (0 = none); clear of battle FX ($7E8000-$8FFF) and motion ($7E9000-$97FF)
MV_USED = $7EA400          ; 256 bytes: nonzero = pool tile in use
MV_FIRST = 1               ; pool: VWF tiles 1-255 (tile 0 never handed out)

; player options (menu/menu_opts.asm): kept in SRAM at CFG_SRAM, not in the save files
.virtual $0128
cfg_msg:       .res 1     ; message speed: 0 instant, 1 fast (1 char a frame), 2 normal, 3 slow
cfg_bspd:      .res 1     ; battle message pauses: 0 fast (half), 1 normal, 2 slow (x1.5)
cfg_snd:       .res 1     ; 0 stereo, 1 mono (SPC driver cmd $07)
cfg_win:       .res 1     ; window colour: tools/art/wingrad.py THEMES index
cfg_end:
.endv
.assert cfg_end <= $0130, "options overrun the VWF pen vars"
CFG_LEN = cfg_end - cfg_msg

; Mode 7 battle + yard searchlight (read by NMI/WaitFrame; $0150-$01FF, stack lives at $1FFF down)
.virtual $0150
m7_on:         .res 2     ; nonzero: Mode 7 battle (battle/bt_mode7.asm): NMI writes the matrix below, WaitFrame ticks it
m7_a:          .res 2     ; Mode 7 matrix and centre (8.8 fixed / 13-bit), written by the NMI while m7_on
m7_b:          .res 2
m7_c:          .res 2
m7_d:          .res 2
m7_x:          .res 2
m7_y:          .res 2
beam_on:       .res 2     ; nonzero: the yard searchlight (field/beam.asm)
beam_hit:      .res 2     ; BeamBuild: the player is inside the beam this frame
beam_cool:     .res 2     ; frames before the beam can catch the player again
beam_spd:      .res 2     ; sweep speed (phase step a frame)
beam_ph:       .res 2     ; sweep phase
beam_buf:      .res 2     ; current table buffer offset (0 / $280)
beam_y:        .res 2     ; BeamBuild scratch (runs inside WaitFrame, so no t0-t7)
beam_dl:       .res 2
beam_dr:       .res 2
beam_xl:       .res 2
beam_xr:       .res 2
beam_oy:       .res 2
beam_py:       .res 2
beam_w:        .res 2
beam_r:        .res 2
sight_cool:    .res 2     ; frames before a guard can spot the player again (field/sight.asm)
sight_fwd:     .res 2     ; SightCheck scratch
sight_lat:     .res 2
sight_k:       .res 2
sight_gx:      .res 2
sight_gy:      .res 2
follow_slot:   .res 2     ; actor*2 of the party's follower (field/sight.asm), 0 = none
fog_lv:        .res 2     ; fog map thickness (light.asm FogLevel): unlit marker lamps, 0 = clear
fog_was:       .res 2     ; nonzero: colour 0 was set for fog (put back to black off fog maps)
.endv
.assert fog_was + 2 <= $0200, "m7/beam/fog vars overflow into OAM shadow"

; the sand-yacht world map (field/world.asm); world_on and w_bank are read by the NMI
.virtual fog_was + 2
world_on:      .res 2     ; nonzero: the world map runs (StartBattle returns through WorldReenter)
w_bank:        .res 2     ; bank of this heading's HDMA tables (NMI writes $4314/$4324)
w_x:           .res 2     ; yacht position, 1/64 px
w_y:           .res 2
w_h:           .res 2     ; heading 0-255 (0 north, clockwise)
w_spd:         .res 2     ; speed, 1/64 px a frame
w_max:         .res 2
w_lean:        .res 2
w_tick:        .res 2
w_dock:        .res 2
w_fight:       .res 2
w_enc:         .res 2
w_group:       .res 2
w_hidx:        .res 2
w_vh:          .res 2
w_px:          .res 2
w_py:          .res 2
w_camx:        .res 2
w_camy:        .res 2
w_sin:         .res 2
w_cos:         .res 2
w_mi:          .res 2
w_rx:          .res 2
w_ry:          .res 2
w_d:           .res 2
w_lat:         .res 2
w_line:        .res 2
w_sx:          .res 2
w_attr:        .res 2
w_ma:          .res 2
w_mb:          .res 2
w_ms:          .res 2
w_mt:          .res 2
.endv
.assert w_mt + 2 <= $0200, "world vars overflow into OAM shadow"

; rain and lightning (field/storm.asm, map flag 'storm')
.virtual w_mt + 2
storm_on:      .res 2     ; nonzero: this map has rain and lightning
storm_t:       .res 2     ; frames to the next lightning
storm_f:       .res 2     ; frames left of the current flash
.endv
.assert storm_f + 2 <= $0200, "storm vars overflow into OAM shadow"

; the world map's float hull and Interlude A's tide race (field/world.asm)
.virtual storm_f + 2
w_float:       .res 2     ; nonzero: FLOAT_HULL, the yacht sails on shallow water
w_creep:       .res 2     ; tide race: byte offset of the next WorldCreep entry ($FFFF = off)
w_ctim:        .res 2     ; frames to the next creep cell
rise_tgt:      .res 2     ; script op `rise`: the flood surface rises to this world y
rise_rate:     .res 2     ; frames a px (0 = not rising)
rise_t:        .res 2
w_ox:          .res 2     ; the yacht's position at the start of the frame (world.asm: fights by distance)
w_oy:          .res 2
.endv
.assert w_oy + 2 <= $0200, "world race vars overflow into OAM shadow"
; light beams (Veil Lantern; tools/art/shafts.py BEAMS, light.asm ShaftFind/CloudBuild)
.virtual w_oy + 2
light_len:     .res 2     ; CloudBuild: bytes of shape entries in this map's set (32, or a beam state's stride)
light_mg:      .res 2     ; CloudBuild @put scratch: merged window word
.endv
.assert light_mg + 2 <= $0200, "beam vars overflow into OAM shadow"
; the world map's lantern mast (Veil Lantern: LANTERN_MAST): the yacht sails on the Rime Shelf ice
.virtual light_mg + 2
w_mast:        .res 2     ; nonzero: LANTERN_MAST (world.asm WorldSpeed)
.endv
.assert w_mast + 2 <= $0200, "w_mast overflows into OAM shadow"
; the song a scripted battle hands over to (script.asm OpBattle: a `music` op right
; after `battle`), so the field song doesn't come back for half a second first
.virtual w_mast + 2
after_song:    .res 2     ; 0 = resume the map's song
.endv
.assert after_song + 2 <= $0200, "after_song overflows into OAM shadow"

; battle FX (battle/bt_fx.asm), read by the NMI: HDMA ch6 window table and the window selects
.virtual after_song + 2
fx_h6on:       .res 1     ; nonzero: a battle (not Mode 7) owns ch6 and the window registers
fx_w12:        .res 1     ; W12SEL while fx_h6on (BG1 masked by W1/W2 for death dissolves)
fx_wobj:       .res 1     ; WOBJSEL while fx_h6on (colour window W1/W2 for effect shapes)
vwf_big:       .res 1     ; nonzero: the next NMI may upload up to 200 VWF tiles (VpLevelPage; nmi.asm)
fx_h6ptr:      .res 2     ; ch6 table address in bank $7E
.endv
.assert fx_h6ptr + 2 <= $0200, "fx vars overflow into OAM shadow"
; enemy motion in battle (battle/bt_motion.asm): read by WaitFrame, so it lives outside battle RAM
.virtual fx_h6ptr + 2
em_on:         .res 2     ; nonzero: EmBuild rebuilds HDMA ch3 (BG1 scroll per line) in WaitFrame
.endv
.assert em_on + 2 <= $0200, "em_on overflows into OAM shadow"
; the world map: terrain class under the yacht this frame (world.asm: the ice counts double for fights)
.virtual em_on + 2
w_cls:         .res 2
.endv
.assert w_cls + 2 <= $0200, "w_cls overflows into OAM shadow"
; the battle's top message window is up (bt_draw MsgShow/MsgHide): a Mode 7 battle keeps lines 0-39 in Mode 1
; for it, and shows the plane there while it is down (art r9: a black band over the Warden's face)
.virtual w_cls + 2
m7_top:        .res 2
.endv
.assert m7_top + 2 <= $0200, "m7_top overflows into OAM shadow"
; a whole-canvas clear (VwfOpen / VwfClear) is waiting: the NMI sends it before the BG3 map (nmi.asm)
.virtual m7_top + 2
vwf_clr:       .res 2
.endv
.assert vwf_clr + 2 <= $0200, "vwf_clr overflows into OAM shadow"
; nonzero: a WaitFrame from inside a frame's build (DmaQueueVram over budget): the NMI keeps the last OAM
.virtual vwf_clr + 2
oam_hold:      .res 2
.endv
.assert oam_hold + 2 <= $0200, "oam_hold overflows into OAM shadow"
; nonzero: the NMI held the BG3 map back last time for its upload budget (nmi.asm NMI_BUDGET): it goes now
.virtual oam_hold + 2
nmi_mapw:      .res 2
.endv
.assert nmi_mapw + 2 <= $0200, "nmi_mapw overflows into OAM shadow"
