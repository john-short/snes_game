; ---------------------------------------------------------------------------
; Variable-width text. A canvas is a rectangle of unique BG3 tiles (from
; VWF_TILE0, row stride = canvas width) mirrored in vwf_buf; glyphs are drawn
; into the buffer at any pixel position and the changed tiles are uploaded in
; NMI (VwfNmiUpload). Colours: 3 = window background, 1 = text, 2 = shadow
; (one pixel right and right-down of the text, like the fixed font).
; Glyph data: VwfFont (tools/art/font.py build_vwf): 9 bytes per character
; $20-$7F: advance, then 8 rows with the leftmost pixel in bit 7.
; ---------------------------------------------------------------------------

; Wait (whole frames) until every dirty canvas tile is in VRAM.
VwfSync:
 php
 AI16
-
 lda vwf_hi
 cmp vwf_lo
 bcc +
 jsl WaitFrame
 bra -
+
 plp
 rtl

; Set up a canvas at BG3 (t0 = col, t1 = row), t2 = width, t3 = height (tiles),
; point those tilemap cells at the canvas tiles with attribute A, and clear it.
; Only the tilemap half of VwfOpen (same t0-t3, vwf_base, A): map a canvas that was
; filled before it is shown (battle lists: clear + print + one VwfSync, then map).
VwfMap:
 php
 AI16
 pha
 bra VwfOpenTm

VwfOpen:
 php
 AI16
 pha
 lda t2
 sta vwf_w
 lda t3
 sta vwf_h
 jsl VwfClear            ; upload the blank canvas before showing it
 jsl VwfSync
 asl a
 asl a
 asl a
 asl a
 sta vwf_rowoff
 lda t3
 sta vwf_h
 ; tilemap
VwfOpenTm:
 jsr Bg3Offset           ; X = offset of (t0, t1)
 lda #VWF_TILE0
 clc
 adc vwf_base
 sta t4
 lda t3
 sta t6
@row:
 phx
 ldy t2
@col:
 lda t4
 ora 3,s                 ; attribute (pushed A, under the saved X)
 sta bg3_buf,x
 inc t4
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
 pla
 A8
 lda #1
 sta bg3_dirty
 plp
 rtl

; Set the tilemap attribute (palette) of canvas row A to the value in X,
; for a canvas opened at (t0, t1).
VwfRowAttr:
 php
 AI16
 stx t5
 clc
 adc t1
 sta t1
 jsr Bg3Offset
 ldy vwf_w
-
 lda bg3_buf,x
 and #$E3FF
 ora t5
 sta bg3_buf,x
 inx
 inx
 dey
 bne -
 A8
 lda #1
 sta bg3_dirty
 plp
 rtl

; Fill the canvas (vwf_base, vwf_w x vwf_h) with the window background and
; mark it for upload. Doesn't wait: a canvas of up to 48 tiles goes up in one NMI.
VwfClear:
 php
 AI16
 lda vwf_w
 sta t5
 lda vwf_h
 sta t6
 ; tiles = w * h (h <= 8: add w h times)
 lda #0
 ldx t6
-
 clc
 adc t5
 dex
 bne -
 sta t6
 asl a
 asl a
 asl a
 asl a
 tay                     ; bytes
 lda vwf_base
 asl a
 asl a
 asl a
 asl a
 tax
 lda #$FFFF
 ldy vwf_mode
 beq +
 lda #0                  ; clear mode: transparent background
+
 sta t7
 lda t6
 asl a
 asl a
 asl a
 asl a
 tay
 lda t7
-
 sta.l vwf_buf,x
 inx
 inx
 dey
 dey
 bne -
; dirty range: merge with tiles another canvas still has waiting
 lda vwf_hi
 cmp vwf_lo
 bcc @fresh
 lda vwf_base
 cmp vwf_lo
 bcs +
 sta vwf_lo
+
 lda vwf_base
 clc
 adc t6
 dec a
 cmp vwf_hi
 bcc +
 sta vwf_hi
+
 plp
 rtl
@fresh:
 lda vwf_base
 sta vwf_lo
 clc
 adc t6
 dec a
 sta vwf_hi
 plp
 rtl

; Draw character A at (vwf_x, vwf_y) and advance vwf_x.
VwfPutChar:
 php
 AI16
 phx
 phy
 and #$00FF
 sec
 sbc #$20
 bcs +
 lda #0
+
 sta vwf_glyph
 asl a
 asl a
 asl a
 clc
 adc vwf_glyph           ; *9
 tax
 stx vwf_glyph           ; offset of the advance byte
 lda vwf_x
 and #$0007
 sta vwf_shift
 lda vwf_x
 lsr a
 lsr a
 lsr a
 sta vwf_col
 ; shadow pass: rows 0-7 at y and y+1, one pixel to the right
 stz vwf_row
@shadow:
 ldx vwf_glyph
 inx
 txa
 clc
 adc vwf_row
 tax
 lda.l VwfFont,x
 and #$00FF
 beq @snext
 lsr a                   ; one pixel right
 sta vwf_bits
 lda vwf_row
 clc
 adc vwf_y
 jsr VwfShadowRow
 lda vwf_row
 clc
 adc vwf_y
 inc a
 jsr VwfShadowRow
@snext:
 inc vwf_row
 lda vwf_row
 cmp #8
 bcc @shadow
 ; body pass
 stz vwf_row
@body:
 ldx vwf_glyph
 inx
 txa
 clc
 adc vwf_row
 tax
 lda.l VwfFont,x
 and #$00FF
 beq @bnext
 sta vwf_bits
 lda vwf_row
 clc
 adc vwf_y
 jsr VwfBodyRow
@bnext:
 inc vwf_row
 lda vwf_row
 cmp #8
 bcc @body
 ; advance
 ldx vwf_glyph
 lda.l VwfFont,x
 and #$00FF
 clc
 adc vwf_x
 sta vwf_x
 ply
 plx
 plp
 rtl

; Pixel row A (canvas y): X = buffer offset of tile (vwf_col, y/8) row y%8;
; returns C set when the row is outside the canvas. Also widens the dirty range.
VwfRowAddr:
 .ai16
 sta t5
 lsr a
 lsr a
 lsr a                   ; tile row
 cmp vwf_h
 bcs @out
 ; tile index = row * w + col
 tay
 lda vwf_col
-
 cpy #0
 beq +
 clc
 adc vwf_w
 dey
 bra -
+
 clc
 adc vwf_base
 sta t6                  ; tile index
 cmp vwf_lo
 bcs +
 sta vwf_lo
+
 inc a                   ; the glyph can spill into the next tile
 cmp vwf_hi
 bcc +
 sta vwf_hi
+
 lda t6
 asl a
 asl a
 asl a
 asl a
 sta t6
 lda t5
 and #$0007
 asl a
 clc
 adc t6
 tax
 clc
 rts
@out:
 sec
 rts

; Mask (vwf_bits >> vwf_shift) as a 16-bit pair: high byte for the tile at
; vwf_col, low byte for the next one. Returns it in A.
VwfMask:
 .ai16
 lda vwf_bits
 xba                     ; bits in the high byte
 ldy vwf_shift
 beq +
-
 lsr a
 dey
 bne -
+
 rts

; Shadow (colour 2) where the pixel is still background: plane0 &= ~m on
; pixels with both planes set.
VwfShadowRow:
 .ai16
 jsr VwfRowAddr
 bcs @done
 jsr VwfMask
 sta t7
 A8
 ; tile vwf_col: mask high byte
 xba
 jsr @one
 ; next tile: low byte
 lda vwf_col
 inc a
 cmp vwf_w
 bcs @skip
 A16
 txa
 clc
 adc #16
 tax
 A8
 lda t7
 jsr @one
@skip:
 A16
@done:
 rts
@one:
 .a8
 sta t4                  ; m
 lda vwf_mode
 bne @clr
 lda.l vwf_buf,x
 and.l vwf_buf+1,x       ; background pixels (plane0 & plane1)
 and t4
 eor #$FF
 and.l vwf_buf,x
 sta.l vwf_buf,x
 rts
@clr:                    ; clear mode: shadow (colour 2) where the pixel is 0
 lda.l vwf_buf,x
 ora.l vwf_buf+1,x
 eor #$FF
 and t4
 ora.l vwf_buf+1,x
 sta.l vwf_buf+1,x
 rts

; Body (colour 1): plane0 |= m, plane1 &= ~m.
VwfBodyRow:
 .ai16
 jsr VwfRowAddr
 bcs @done
 jsr VwfMask
 sta t7
 A8
 xba
 jsr @one
 lda vwf_col
 inc a
 cmp vwf_w
 bcs @skip
 A16
 txa
 clc
 adc #16
 tax
 A8
 lda t7
 jsr @one
@skip:
 A16
@done:
 rts
@one:
 .a8
 sta t4
 ora.l vwf_buf,x
 sta.l vwf_buf,x
 lda t4
 eor #$FF
 and.l vwf_buf+1,x
 sta.l vwf_buf+1,x
 rts

; Draw zero-terminated string at [ptr0] at the pen; $0A = new line
; (x = vwf_x0, y += vwf_pitch).
VwfPrintStr:
 php
 AI16
 phy
 ldy #0
-
 lda [ptr0],y
 and #$00FF
 beq +
 iny
 cmp #$0A
 bne @ch
 lda vwf_x0
 sta vwf_x
 lda vwf_y
 clc
 adc vwf_pitch
 sta vwf_y
 bra -
@ch:
 jsl VwfPutChar
 bra -
+
 ply
 plp
 rtl

; Print unsigned A right-aligned so that it ends at canvas x = X, on the
; current line (vwf_y). Returns A = the x where the number starts.
VwfPrintNum:
 php
 AI16
 phy
 phx
 sta t6
 ldy #0
-
 jsr Div10               ; t6 /= 10, A = digit
 clc
 adc #'0'
 A8
 sta num_buf,y
 A16
 iny
 lda t6
 bne -
 sty num_len
 stz t4                  ; total advance
-
 dey
 lda num_buf,y
 and #$00FF
 sec
 sbc #$20
 sta t5
 asl a
 asl a
 asl a
 clc
 adc t5
 tax
 lda.l VwfFont,x
 and #$00FF
 clc
 adc t4
 sta t4
 cpy #0
 bne -
 pla                     ; right edge
 sec
 sbc t4
 sta vwf_x
 pha
 ldy num_len
-
 dey
 lda num_buf,y
 and #$00FF
 jsl VwfPutChar
 cpy #0
 bne -
 pla
 ply
 plp
 rtl

; A = width in pixels of the zero-terminated string at [ptr0] (one line).
VwfStrWidth:
 php
 AI16
 phx
 phy
 stz t5
 ldy #0
-
 lda [ptr0],y
 and #$00FF
 beq +
 iny
 sec
 sbc #$20
 sta t6
 asl a
 asl a
 asl a
 clc
 adc t6
 tax
 lda.l VwfFont,x
 and #$00FF
 clc
 adc t5
 sta t5
 bra -
+
 lda t5
 ply
 plx
 plp
 rtl

; NMI: upload the dirty tiles, at most 48 per frame (the rest next frame).
; Called with A8/X16, DB = $80.
VwfNmiUpload:
 .a8
 .i16
 ldx vwf_lo
 cpx vwf_hi
 beq @one
 bcc @one
 ; nothing in the main range: the battle status canvas's own range
 lda bg3_alt
 beq @none
 ldx vwf_lo2
 cpx vwf_hi2
 beq +
 bcs @none
+
 A16
 lda vwf_lo2
 sta vwf_lo
 lda vwf_hi2
 sta vwf_hi
 A8
 jsr @one
 A16
 lda vwf_lo
 sta vwf_lo2
 lda #1
 sta vwf_lo
 stz vwf_hi
 A8
@none:
 rts
@one:
 A16
 lda vwf_hi
 sec
 sbc vwf_lo
 inc a                   ; tiles
 cmp #48
 bcc +
 lda #48
+
 sta nmi_t0
 asl a
 asl a
 asl a
 asl a
 sta DAS0L               ; bytes
 lda vwf_lo
 clc
 adc #VWF_TILE0
 asl a
 asl a
 asl a                   ; 8 words per 2bpp tile
 clc
 adc #VRAM_BG3_TILES
 sta VMADDL
 lda vwf_lo
 asl a
 asl a
 asl a
 asl a
 clc
 adc #vwf_buf & $FFFF
 sta A1T0L
 lda vwf_lo
 clc
 adc nmi_t0
 sta vwf_lo              ; uploaded up to here
 A8
 lda #$80
 sta VMAIN
 lda #$01
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 lda #^vwf_buf
 sta A1B0
 lda #$01
 sta MDMAEN
 rts
