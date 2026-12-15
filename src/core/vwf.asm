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

; VwfOpen without the tilemap: clear the canvas (same t0-t3) to print into, with no wait (nothing
; uploads until the caller's next frame, so a canvas on screen keeps its old text until then); VwfSync, then DrawWindow + VwfMap show box and text at once
; (battle captions and the results panel: FX review r4 blank windows).
VwfPrep:
 php
 AI16
 pha
 sec
 bra VwfOpenC
VwfOpen:
 php
 AI16
 pha
 clc
VwfOpenC:
 php                     ; carry: no tilemap
 lda t2
 sta vwf_w
 lda t3
 sta vwf_h
 jsl VwfClear            ; upload the blank canvas before showing it (VwfOpen; VwfPrep's canvas
 lda 1,s                 ; may be on screen with old text: its blank goes up with the new text at the
 lsr a                   ; caller's VwfSync, or a re-shown caption blanked for 1-2 frames: FX review r7 P1-2)
 bcs +
 jsl VwfSync
+
 asl a
 asl a
 asl a
 asl a
 sta vwf_rowoff
 lda t3
 sta vwf_h
 plp
 bcc VwfOpenTm
 pla
 plp
 rtl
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
VwfFillFF: .db $FF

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
 ; fill by DMA through the WRAM port (a 2.5 KB battle list canvas took ~0.4 frame
 ; as a store loop). Channel 0 is safe here: the NMI only uses it while
 ; nmi_ready is set, i.e. inside WaitFrame.
 cpy #0
 beq @filled             ; no tiles (a DAS of 0 would move 64 KB)
 phb
 SETDB $80               ; the I/O registers (a caller may have DB = $7E)
 clc
 adc #vwf_buf & $FFFF
 sta WMADDL              ; $2181-$2182
 sty DAS0L               ; bytes
 lda #VwfFillFF & $FFFF
 ldy vwf_mode
 beq +
 lda #ZeroByte & $FFFF   ; clear mode: transparent background
+
 sta A1T0L
 A8
 lda #^vwf_buf & 1
 sta WMADDH
 lda #$08                ; fixed source, one register
 sta DMAP0
 lda #<WMDATA
 sta BBAD0
 lda #^VwfFillFF
 sta A1B0
 lda #$01
 sta MDMAEN
 A16
 plb
@filled:
 lda #1
 sta vwf_clr             ; a clear: it goes up before the next map (nmi.asm)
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
; One pass over the glyph's 9 output pixel rows (8 rows + the shadow's extra row):
; per row the shadow mask (this row's and the row above's pixels, one pixel right)
; and the body mask are shifted into a 16-bit pair by table (VwfShiftTab) (high byte: tile vwf_col,
; low byte: the next tile) and applied to both tiles; the buffer offset steps 2 bytes
; a row and one canvas tile row at a tile edge, with no per-row address multiply.
; UI review r3 P1: the old per-row/per-pass routine drew ~7 glyphs a frame, so a
; full battle list took 17-19 frames. Clobbers t4-t7.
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
 adc vwf_glyph
 sta vwf_glyph           ; offset of the advance byte (9 bytes a glyph)
 lda vwf_x
 and #$0007
 xba
 asl a
 sta vwf_shift           ; shift * 512: the VwfShiftTab block
 lda vwf_x
 lsr a
 lsr a
 lsr a
 sta vwf_col
 cmp vwf_w
 bcs @adv                ; pen past the canvas edge: nothing to draw
 inc a
 cmp vwf_w               ; C set: no tile to the right
 lda #0
 rol a
 sta t7                  ; 1 = the glyph stays in one tile column
 lda vwf_y
 lsr a
 lsr a
 lsr a
 sta t6                  ; canvas tile row
 cmp vwf_h
 bcs @adv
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
 asl a
 asl a
 asl a
 asl a
 sta vwf_off
 lda vwf_y
 and #$0007
 sta t5                  ; pixel row inside the tile
 asl a
 clc
 adc vwf_off
 sta vwf_off             ; vwf_buf offset of (vwf_col, vwf_y)
 lda vwf_w
 asl a
 asl a
 asl a
 asl a
 sec
 sbc #16
 sta vwf_step            ; from past a tile's last row to the next tile row's first
 stz t4                  ; glyph row above (none)
 stz vwf_row
@row:
 lda #0
 ldx vwf_row
 cpx #8
 bcs +
 txa
 clc
 adc vwf_glyph
 tax
 lda.l VwfFont+1,x
 and #$00FF
+
 tay                     ; this row's body bits
 ora t4
 sty t4
 beq @next               ; nothing on this pixel row
 lsr a                   ; shadow: one pixel right
 asl a                   ; word index
 ora vwf_shift           ; + shift * 512 (bits 9-11)
 tax
 lda.l VwfShiftTab,x
 sta vwf_s16
 tya
 asl a
 ora vwf_shift
 tax
 lda.l VwfShiftTab,x
 sta vwf_b16
 ; dirty range: this tile and the next (an empty range, lo > hi, starts over here: merged with the stale hi of
 ; the last page it sent ~127 tiles every typing frame, cutscene review r9)
 lda vwf_hi
 cmp vwf_lo
 bcs +
 stz vwf_hi
 lda #$FFFF
 sta vwf_lo
+
 lda vwf_off
 lsr a
 lsr a
 lsr a
 lsr a
 cmp vwf_lo
 bcs +
 sta vwf_lo
+
 inc a
 cmp vwf_hi
 bcc +
 sta vwf_hi
+
 ldx vwf_off
 A8
 lda vwf_s16+1
 xba
 lda vwf_b16+1
 jsr VwfApply
 lda t7
 bne +
 A16
 txa
 clc
 adc #16
 tax
 A8
 lda vwf_s16
 xba
 lda vwf_b16
 jsr VwfApply
+
 A16
@next:
 inc vwf_row
 lda vwf_row
 cmp #9
 bcs @adv
 lda vwf_off
 inc a
 inc a
 sta vwf_off
 inc t5
 lda t5
 cmp #8
 bcc @row
 stz t5                  ; into the next canvas tile row
 inc t6
 lda t6
 cmp vwf_h
 bcs @adv
 lda vwf_off
 clc
 adc vwf_step
 sta vwf_off
 bra @row
@adv:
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

; One tile byte pair at vwf_buf+X: shadow mask in B (high byte of A), body mask in
; A (8-bit). Shadow first (colour 2 where the pixel is still background: plane 0
; cleared where both planes are set; in clear mode plane 1 set where both are 0),
; then body (colour 1: plane 0 set, plane 1 cleared).
VwfApply:
 .a8
 sta vwf_tmp             ; body mask
 xba
 beq @body
 sta vwf_tmp+1           ; shadow mask
 lda vwf_mode
 bne @clr
 lda.l vwf_buf,x
 and.l vwf_buf+1,x
 and vwf_tmp+1
 eor #$FF
 and.l vwf_buf,x
 sta.l vwf_buf,x
 bra @body
@clr:
 lda.l vwf_buf,x
 ora.l vwf_buf+1,x
 eor #$FF
 and vwf_tmp+1
 ora.l vwf_buf+1,x
 sta.l vwf_buf+1,x
@body:
 lda vwf_tmp
 beq @done
 ora.l vwf_buf,x
 sta.l vwf_buf,x
 lda vwf_tmp
 eor #$FF
 and.l vwf_buf+1,x
 sta.l vwf_buf+1,x
@done:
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

; Print unsigned A right-aligned so that it ends at canvas x = X (or left-aligned
; from x = X & $7FFF when X has bit 15 set), on the current line (vwf_y).
; Returns A = the x where the number starts.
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
 pla                     ; right edge, or $8000 | left edge
 bit #$8000
 beq +
 and #$7FFF
 bra ++
+
 sec
 sbc t4
++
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
 cmp nmi_ptr+2           ; the cap: 160 tiles, 48 when the BG3 map went up this NMI (nmi.asm)
 bcc +
 lda nmi_ptr+2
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
