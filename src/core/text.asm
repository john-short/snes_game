; ---------------------------------------------------------------------------
; Text and window drawing on BG3 (via bg3_buf shadow, uploaded in NMI).
; Buffer offset of (col,row) = (row*32 + col)*2.
; ---------------------------------------------------------------------------

; Upload font (screen must be off) and clear the BG3 buffer.
TextInit:
 php
 AI16
 stz mv_on               ; menus turn the VWF menu text on again
 lda #FontChr & $ffff
 sta ptr0
 A8
 lda #^FontChr
 sta ptr0+2
 A16
 lda #FontChrEnd - FontChr
 sta t0
 lda #VRAM_BG3_TILES
 jsl VramUploadNow
 lda #TEXT_ATTR
 sta text_attr
 lda #1                  ; no variable-width tiles pending
 sta vwf_lo
 stz vwf_hi
 sta vwf_lo2
 stz vwf_hi2
 jsl Bg3Clear
 plp
 rtl

; Fill the whole BG3 buffer with the transparent tile.
Bg3Clear:
 php
 AI16
 lda mv_on
 beq +
 jsr MvReset
+
 ldx #$0000
 lda #TILE_EMPTY | TEXT_ATTR
-
 sta bg3_buf,x
 inx
 inx
 cpx #2048
 bne -
 A8
 lda #1
 sta bg3_dirty
 plp
 rtl

; Clear a rectangle to transparent: t0=col, t1=row, t2=width, t3=height
Bg3ClearRect:
 php
 AI16
 lda #TILE_EMPTY | TEXT_ATTR
 sta t4
 bra FillRectCommon

; Fill rectangle with window colour: t0=col, t1=row, t2=width, t3=height
Bg3FillRect:
 php
 AI16
 lda #TILE_WIN_C | TEXT_ATTR
 sta t4
FillRectCommon:
 .ai16
 jsr MvFreeRect
 jsr Bg3Offset           ; X = offset of (t0,t1)
 lda t3
 sta t6
@row:
 phx
 ldy t2
 lda t4
@col:
 sta bg3_buf,x
 inx
 inx
 dey
 bne @col
 plx
 txa
 clc
 adc #64
 tax
 dec t6
 bne @row
 A8
 lda #1
 sta bg3_dirty
 plp
 rtl

; X = (t1*32 + t0) * 2
Bg3Offset:
 .ai16
 lda t1
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc t0
 asl a
 tax
 rts

WIN_FRAME_PAL = $0C00   ; BG3 palette 3: frame colours

; Draw a window frame with filled interior: t0=col, t1=row, t2=width, t3=height
; (width/height include the border; minimum 2)
DrawWindow:
 php
 AI16
 jsr MvFreeRect
 jsr Bg3Offset
 stx t5
 ; top row
 lda #TILE_WIN_TL | TEXT_ATTR | WIN_FRAME_PAL
 sta bg3_buf,x
 inx
 inx
 ldy t2
 dey
 dey
 beq @topend
 lda #TILE_WIN_T | TEXT_ATTR | WIN_FRAME_PAL
-
 sta bg3_buf,x
 inx
 inx
 dey
 bne -
@topend:
 lda #TILE_WIN_TR | TEXT_ATTR | WIN_FRAME_PAL
 sta bg3_buf,x
 ; middle rows
 lda t3
 sec
 sbc #2
 sta t6
 beq @bottom
@mid:
 lda t5
 clc
 adc #64
 sta t5
 tax
 lda #TILE_WIN_L | TEXT_ATTR | WIN_FRAME_PAL
 sta bg3_buf,x
 inx
 inx
 ldy t2
 dey
 dey
 beq @midend
 lda #TILE_WIN_C | TEXT_ATTR
-
 sta bg3_buf,x
 inx
 inx
 dey
 bne -
@midend:
 lda #TILE_WIN_R | TEXT_ATTR | WIN_FRAME_PAL
 sta bg3_buf,x
 dec t6
 bne @mid
@bottom:
 lda t5
 clc
 adc #64
 tax
 lda #TILE_WIN_BL | TEXT_ATTR | WIN_FRAME_PAL
 sta bg3_buf,x
 inx
 inx
 ldy t2
 dey
 dey
 beq @botend
 lda #TILE_WIN_B | TEXT_ATTR | WIN_FRAME_PAL
-
 sta bg3_buf,x
 inx
 inx
 dey
 bne -
@botend:
 lda #TILE_WIN_BR | TEXT_ATTR | WIN_FRAME_PAL
 sta bg3_buf,x
 A8
 lda #1
 sta bg3_dirty
 plp
 rtl

; Print zero-terminated string at [ptr0] at (t0=col, t1=row). $0A = newline.
; Uses text_attr. On return t0/t1 = position after the last character.
PrintStr:
 php
 AI16
 phy
 lda mv_on
 beq +
 lda text_attr
 and #$0080              ; FONT_CLEAR text stays in the fixed font
 bne +
 jmp MvPrintStr
+
 jsr Bg3Offset
 lda t0
 sta t5              ; line start column
 ldy #$0000
@loop:
 lda [ptr0],y
 and #$00FF
 beq @end
 iny
 cmp #$0A
 beq @newline
 sec
 sbc #$20
 ora text_attr
 sta bg3_buf,x
 inx
 inx
 inc t0
 bra @loop
@newline:
 inc t1
 lda t5
 sta t0
 jsr Bg3Offset
 bra @loop
@end:
 iny
 tya
 clc
 adc ptr0
 sta ptr0            ; ptr0 now points past the terminator (handy for lists)
 A8
 lda #1
 sta bg3_dirty
 ply
 plp
 rtl

; Print one character in A (low byte) at (t0,t1), advance t0.
PrintChar:
 php
 AI16
 phx
 pha
 lda.l MV_CAP
 beq @nocap
 ; capture mode (MnCapBegin/End): append the character instead
 lda.l MV_CAPN
 tax
 pla
 A8
 sta.l MV_CAPBUF,x
 A16
 inx
 txa
 and #$000F
 sta.l MV_CAPN
 plx
 plp
 rtl
@nocap:
 lda mv_on
 beq +
 lda t2
 pha
 lda t3
 pha
 lda #1
 sta t2
 sta t3
 jsr MvFreeRect
 pla
 sta t3
 pla
 sta t2
+
 pla
 and #$00FF
 sec
 sbc #$20
 ora text_attr
 pha
 jsr Bg3Offset
 pla
 sta bg3_buf,x
 inc t0
 A8
 lda #1
 sta bg3_dirty
 AI16
 plx
 plp
 rtl

; Print unsigned 16-bit number in A at (t0,t1), right-aligned in width X
; (X = 0 means no padding). Pads with spaces.
PrintNum:
 php
 AI16
 phy
 sta t6              ; value
 stx t7              ; width
 ; produce digits into num_buf (reverse)
 ldy #$0000
@digit:
 jsr Div10           ; t6 = t6 / 10, A = remainder
 clc
 adc #'0'
 A8
 sta num_buf,y
 A16
 iny
 lda t6
 bne @digit
 sty num_len
 lda.l MV_CAP
 bne @pad                ; captured: PrintChar takes the digits
 lda mv_on
 beq @pad
 lda text_attr
 and #$0080              ; FONT_CLEAR stays fixed
 bne @pad
 jmp PrintNumVwf
 ; padding
@pad:
 cpy t7
 bcs @print
 lda #' '
 jsl PrintChar
 iny
 bra @pad
@print:
 ldy num_len
@out:
 dey
 lda num_buf,y
 and #$00FF
 jsl PrintChar
 cpy #0
 bne @out
 ply
 plp
 rtl

; PrintNum in the menus' VWF (UI review r2 P2-5: the fixed digits read as "1 2"):
; the digits right-aligned in the same max(width, digits) cells, so columns and
; anything printed after stay where they were. Entered from PrintNum (php, AI16,
; phy done) with num_buf reversed, num_len digits. Keeps ptr0.
MV_XOFF = $7EA5A8           ; pixel offset of the next MvPrintStr run (0 after it)
PrintNumVwf:
 .ai16
 lda t5
 pha
 ; digits in reading order, zero-terminated
 ldy #0
 ldx num_len
 dex
-
 stx t5
 cpy t5
 bcs +
 A8
 lda num_buf,y
 xba
 lda num_buf,x
 sta num_buf,y
 xba
 sta num_buf,x
 A16
 iny
 dex
 bra -
+
 A8
 ldx num_len
 stz num_buf,x
 A16
 lda ptr0
 pha
 lda ptr0+2
 pha
 lda #num_buf
 sta ptr0
 stz ptr0+2
 ldx t7
 jsl PrintRight
 pla
 sta ptr0+2
 pla
 sta ptr0
 pla
 sta t5
 ply
 plp
 rtl

; Print the zero-terminated string at [ptr0] right-aligned in X cells at (t0, t1)
; (X = 0: left-aligned, no padding): in the VWF with a pixel offset (MV_XOFF) when
; mv_on, else padded with spaces. Keeps ptr0, t2-t7.
MV_CAP = $7EA5AC            ; nonzero: PrintChar appends to MV_CAPBUF (MnCapBegin)
MV_CAPN = $7EA5AA
MV_CAPBUF = $7EA5B0         ; 16 bytes
PrintRight:
 php
 AI16
 phy
 lda t5
 pha
 lda t6
 pha
 lda ptr0
 pha
 stx t5                  ; cells
 ; length and pixel width
 stz t6
 ldy #0
-
 lda [ptr0],y
 and #$00FF
 beq +
 phy
 sec
 sbc #$20
 sta mv_c
 asl a
 asl a
 asl a
 clc
 adc mv_c
 tax
 lda.l VwfFont,x
 and #$00FF
 clc
 adc t6
 sta t6
 ply
 iny
 bra -
+
 lda t5
 beq @left
 cpy t5
 bcc +
 sty t5                  ; more characters than cells
+
 lda mv_on
 beq @fixed
 lda t5
 asl a
 asl a
 asl a
 sec
 sbc t6
 dec a
 bpl +
 lda #0
+
 sta.l MV_XOFF
@left:
 jsl PrintStr
 bra @out
@fixed:
 tya
 sta t6
-
 lda t6
 cmp t5
 bcs +
 lda #' '
 jsl PrintChar
 inc t6
 bra -
+
 jsl PrintStr
@out:
 pla
 sta ptr0
 pla
 sta t6
 pla
 sta t5
 ply
 plp
 rtl

; t6 = t6 / 10, A = t6 % 10 (16-bit, uses hardware divider in two steps)
Div10:
 .ai16
 phx
 lda t0
 sta div_save
 lda t1
 sta div_save+2
 lda t2
 sta div_save+4
 lda t6
 sta t0
 lda #10
 sta t1
 jsl Div16
 lda t0
 sta t6
 lda t2
 pha
 lda div_save
 sta t0
 lda div_save+2
 sta t1
 lda div_save+4
 sta t2
 pla
 plx
 rts

; ---------------------------------------------------------------------------
; Menu text in the variable-width font (UI review r1 P2 #7). While mv_on is set
; (MnBegin .. MnEnd, the inn box), PrintStr draws each line of a string into
; its own run of VWF tiles from a pool (VWF tiles 1-255), maps the cells to
; them and advances t0 by the run's width in cells. MV_CELL remembers which
; pool tile each cell shows, so anything that overwrites a cell (PrintChar,
; Bg3FillRect / Bg3ClearRect, DrawWindow, another PrintStr) gives its tile
; back, and Bg3Clear empties the pool. Numbers stay in the fixed font
; (PrintNum -> PrintChar) so columns of digits line up. If the pool has no
; run long enough, the line falls back to the fixed font.
; ---------------------------------------------------------------------------
MvReset:
 .ai16
 phx
 ldx #0
 lda #0
-
 sta.l MV_CELL,x
 inx
 inx
 cpx #$0500              ; MV_CELL (1024) + MV_USED (256)
 bne -
 plx
 rts

; Jsl entry for other banks.
MvResetL:
 php
 AI16
 jsr MvReset
 plp
 rtl

; Give back the pool tiles of the cells in rect t0 (col), t1 (row), t2 x t3.
; Keeps t0-t3, X, Y.
MvFreeRect:
 .ai16
 lda mv_on
 bne +
 rts
+
 phx
 phy
 lda t3
 beq @done
 sta mv_k
 lda t1
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc t0
 sta mv_c                ; first cell of the row
@row:
 ldx mv_c
 ldy t2
 beq @done
@cell:
 cpx #$0400
 bcs @done
 lda.l MV_CELL,x
 and #$00FF
 beq @next
 phx
 dec a
 tax
 A8
 lda #0
 sta.l MV_USED,x
 plx
 sta.l MV_CELL,x
 A16
@next:
 inx
 dey
 bne @cell
 lda mv_c
 clc
 adc #32
 sta mv_c
 dec mv_k
 bne @row
@done:
 ply
 plx
 rts

; Find mv_n free pool tiles in a row -> mv_t, mark them used; carry set if none.
MvAlloc:
 .ai16
 ldx #MV_FIRST
@try:
 stx mv_t
 stz mv_k
-
 cpx #VWF_FIELD_TILES
 bcs @fail
 lda.l MV_USED,x
 and #$00FF
 bne @busy
 inx
 inc mv_k
 lda mv_k
 cmp mv_n
 bne -
 ldx mv_t
 ldy mv_n
 A8
 lda #1
-
 sta.l MV_USED,x
 inx
 dey
 bne -
 A16
 clc
 rts
@busy:
 inx
 bra @try
@fail:
 sec
 rts

; PrintStr's VWF path (entered with php, AI16, phy done). Runs of glyphs
; $20-$7E go to pool tiles; UI glyphs ($7F+: cursor, arrows, icons) keep one
; fixed-font cell each. Keeps t2-t7 (callers of the fixed-font PrintStr may
; hold values there).
MvPrintStr:
 .ai16
 lda t2
 pha
 lda t3
 pha
 lda t4
 pha
 lda t6
 pha
 lda t7
 pha
 stz mv_y
 lda t0
 sta mv_lcol
@seg:
 ldy mv_y
 lda [ptr0],y
 and #$00FF
 bne +
 jmp @end
+
 cmp #$0A
 bne +
 jmp @newline
+
 cmp #$20
 bcc @icon
 cmp #$7F
 bcc @run
@icon:
 ; one fixed-font cell
 pha
 lda #1
 sta t2
 sta t3
 jsr MvFreeRect
 jsr Bg3Offset
 pla
 sec
 sbc #$20
 ora text_attr
 sta bg3_buf,x
 inc t0
 inc mv_y
 bra @seg
@run:
 ; width of the run in pixels (+1 for the shadow column; + MV_XOFF, PrintNumVwf)
 lda.l MV_XOFF
 inc a
 sta mv_k
-
 lda [ptr0],y
 and #$00FF
 cmp #$20
 bcc @meas
 cmp #$7F
 bcs @meas
 sec
 sbc #$20
 sta mv_c
 asl a
 asl a
 asl a
 clc
 adc mv_c
 tax
 lda.l VwfFont,x
 and #$00FF
 clc
 adc mv_k
 sta mv_k
 iny
 bra -
@meas:
 sty mv_c                ; end of the run
 lda mv_k
 clc
 adc #7
 lsr a
 lsr a
 lsr a
 sta mv_n
 ; give back what the cells under the run showed, then take tiles
 sta t2
 lda #1
 sta t3
 lda mv_c
 pha                     ; (MvFreeRect uses mv_c)
 jsr MvFreeRect
 jsr MvAlloc
 pla
 sta mv_c
 bcc +
 jmp @fixed
+
 ; draw the run on a one-row canvas over its tiles
 lda mv_c
 pha
 lda mv_t
 sta vwf_base
 lda mv_n
 sta vwf_w
 asl a
 asl a
 asl a
 asl a
 sta vwf_rowoff
 lda #1
 sta vwf_h
 stz vwf_mode
 jsl VwfClear
 lda.l MV_XOFF
 sta vwf_x
 lda #0
 sta.l MV_XOFF
 stz vwf_y
 pla
 sta mv_c
 ldy mv_y
-
 cpy mv_c
 beq +
 lda [ptr0],y
 jsl VwfPutChar
 iny
 bra -
+
 sty mv_y
 ; map the cells
 jsr Bg3Offset           ; X = 2 * cell
 lda mv_n
 sta mv_k
 lda mv_t
-
 pha
 clc
 adc #VWF_TILE0
 ora text_attr
 sta bg3_buf,x
 txa
 lsr a
 tay                     ; cell
 pla
 inc a                   ; tile + 1
 phx
 tyx
 A8
 sta.l MV_CELL,x
 A16
 plx
 inx
 inx
 inc t0
 dec mv_k
 bne -
 jmp @seg
@fixed:
 ; no room in the pool: the run in the fixed font
 jsr Bg3Offset
 ldy mv_y
-
 cpy mv_c
 beq +
 lda [ptr0],y
 and #$00FF
 sec
 sbc #$20
 ora text_attr
 sta bg3_buf,x
 inx
 inx
 inc t0
 iny
 bra -
+
 sty mv_y
 jmp @seg
@newline:
 inc mv_y
 inc t1
 lda mv_lcol
 sta t0
 jmp @seg
@end:
 stz vwf_base
 lda #0
 sta.l MV_XOFF           ; (a fixed-font fallback did not use it)
 ldy mv_y
 iny
 tya
 clc
 adc ptr0
 sta ptr0                ; past the terminator, like PrintStr
 pla
 sta t7
 pla
 sta t6
 pla
 sta t4
 pla
 sta t3
 pla
 sta t2
 A8
 lda #1
 sta bg3_dirty
 A16
 ply
 plp
 rtl
