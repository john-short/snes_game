; ---------------------------------------------------------------------------
; Menu RAM (shares $1800 with battle RAM: menus never run during battle)
; ---------------------------------------------------------------------------
NUM_PORTRAITS = 12

.virtual $1800
m_cur:       .res 2      ; list cursor
m_top:       .res 2      ; first visible list entry
m_count:     .res 2      ; entries in list
m_lx:        .res 2      ; list cursor column
m_ly:        .res 2      ; list first row
m_lw:        .res 2      ; list width (for clearing)
m_vis:       .res 2      ; visible rows
m_pitch:     .res 2      ; list row pitch in tiles (1 or 2)
m_desch:     .res 2      ; rows cleared in the description window
m_empty:     .res 2      ; message shown by an empty list (bank $83 string, 0 = none)
m_draw:      .res 2      ; row draw callback (bank $83): A = index, t1 = row
m_moved:     .res 2      ; cursor moved callback (0 none)
m_mcur:      .res 2      ; BG3 cursor position col | row<<8 (0 none)
m_main:      .res 2      ; main menu cursor
m_member:    .res 2      ; chosen party slot
m_chr:       .res 2      ; chosen character id
m_id:        .res 2      ; chosen item / art id
m_slot:      .res 2      ; equip slot / save slot
m_pcol:      .res 2      ; party window column
m_tmp:       .res 16
m_ovs:       .res 2      ; stat preview override slot ($FFFF none)
m_ovi:       .res 2      ; ... and item
m_stat:      .res 12     ; atk def mag res agi luck
m_stat2:     .res 12
m_flags:     .res 2      ; bit0 save allowed, bit1 opened from title
m_shop:      .res 2      ; shop id
m_qty:       .res 2
m_price:     .res 2
m_max:       .res 2
m_caster:    .res 2
m_curattr:   .res 2
m_mode:      .res 2      ; file screen: 0 save, 1 load      ; attribute for the BG3 cursor and its eraser
m_total:     .res 4
m_pt_sheet:  .res 2*NUM_PORTRAITS
m_pt_x:      .res 2*NUM_PORTRAITS
m_pt_y:      .res 2*NUM_PORTRAITS
m_pt_upl:    .res 2*NUM_PORTRAITS
m_pt_pose:   .res 2*NUM_PORTRAITS
m_faces:     .res 2      ; file screen: bit n = party face n shown (MnDrawFaces)
m_clock:     .res 2      ; main menu: play minutes on screen ($FFFF = redraw)
m_list:      .res 2*128
menu_ram_end:
.endv
.assert menu_ram_end <= $1E00, "menu RAM too large"

; text palettes (BG3, attribute bits)
PAL_WHITE = TEXT_ATTR
PAL_GREY  = TEXT_ATTR | $0400
PAL_GOLD  = TEXT_ATTR | $0800
PAL_BLUE  = TEXT_ATTR | $0800      ; (palette 3 is the window frame now)
FONT_CLEAR = $0080          ; add to an attribute: glyphs without the window background

; print a string label at (col,row) with 16-bit A
.macro MPRINT label, col, row
 lda #\col
 sta t0
 lda #\row
 sta t1
 LPTR \label, ptr0
 jsl PrintStr
.endm

; draw a window
.macro MWIN col, row, w, h
 lda #\col
 sta t0
 lda #\row
 sta t1
 lda #\w
 sta t2
 lda #\h
 sta t3
 jsl DrawWindow
.endm

.macro MATTR pal
 lda #\pal
 sta text_attr
.endm
