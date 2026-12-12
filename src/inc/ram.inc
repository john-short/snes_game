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
bg1_hofs:      .res 2
bg1_vofs:      .res 2
bg2_hofs:      .res 2
bg2_vofs:      .res 2
bg3_hofs:      .res 2
bg3_vofs:      .res 2
cgwsel_shadow: .res 1
cgadsub_shadow: .res 1
coldata_shadow: .res 1
mosaic_shadow: .res 1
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
.endv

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

; big buffers in $7E2000+
.virtual $7E2000
bg3_buf:       .res 2048    ; BG3 tilemap 32x32 shadow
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
spc_song:      .res 2
.endv

.virtual $0120
oam_size:      .res 2
oam_x8:        .res 2
.endv
