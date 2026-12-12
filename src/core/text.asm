; ---------------------------------------------------------------------------
; Text and window drawing on BG3 (via bg3_buf shadow, uploaded in NMI).
; Buffer offset of (col,row) = (row*32 + col)*2.
; ---------------------------------------------------------------------------

; Upload font (screen must be off) and clear the BG3 buffer.
TextInit:
 php
 AI16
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
 jsl Bg3Clear
 plp
 rtl

; Fill the whole BG3 buffer with the transparent tile.
Bg3Clear:
 php
 AI16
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
 ; padding
 sty num_len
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
