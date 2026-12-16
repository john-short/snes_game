; ---------------------------------------------------------------------------
; Dialogue portraits: a 48x48 painted face (tools/art/portraits.py) inside the
; dialogue box, left of the text. The speaker header of a page carries a face
; byte ($0E face name $0F, FORMATS.md); TextPageStart calls FaceShow / FaceOff.
;
; The face is 9 16x16 OBJ at priority 3, first in OAM (FaceDraw runs right
; after OamClear, before DrawActors, so actors never cover it). Its tiles go to
; OBJ tiles FACE_TILE.. (the second name table, unused by the field) in 6 rows
; of 6. It borrows OBJ palette FACE_OBJPAL (3: no colour math on palettes 0-3,
; so night and cloud tints leave it alone), saving the field's copy and
; restoring it in FaceOff. BG3 has priority over OBJ on the field, so the box
; interior under the face is punched out to the empty tile (FaceHole); the face
; is opaque and fills it. On dark maps OBJ is unmasked (TMW) while it shows.
; ---------------------------------------------------------------------------
FACE_TILE   = 256
FACE_X      = (TEXT_X + 1) * 8
FACE_OBJPAL = 3
FACE_PALBUF = pal_buf + (128 + FACE_OBJPAL * 16) * 2
FACE_TEXT_X0 = 52           ; text pen x (canvas px) beside a face; tools/scriptc.py FACE_LINE_PX matches
FACE_ATTR   = $3100 | (FACE_OBJPAL << 9)    ; priority 3, palette, name table 2 (tile 256+)

; Show face A (FACE_* id) in the dialogue box. Clobbers t0-t7.
FaceShow:
 php
 AI16
 pha
 jsr TextRowY            ; the box may sit at the top (boxtop): the face follows it
 inc a
 sta face_row
 asl a
 asl a
 asl a
 dec a
 sta face_ypix
 pla
 inc a
 cmp face_cur
 bne +
 plp
 rtl
+
 pha
 lda face_cur
 bne +
 ldx #30                 ; first face of this box: keep the field's palette and window mask
-
 lda FACE_PALBUF,x
 sta face_psave,x
 dex
 dex
 bpl -
 lda tmw_shadow
 and #$00FF
 sta face_tmw
 A8
 and #$EF                ; OBJ unmasked (dark maps)
 sta tmw_shadow
 A16
+
 pla
 sta face_cur
 dec a
 ; record offset = id * FACE_REC (74 = 64 + 8 + 2)
 asl a
 sta t7                  ; id*2
 asl a
 asl a
 sta t6                  ; id*8
 asl a
 asl a
 asl a                   ; id*64
 clc
 adc t6
 adc t7
 sta t0                  ; t0 = record offset
 tax
 lda.l FaceTable,x       ; palette offset in FacePals; bit 15: tiles in FaceTiles2
 sta t7                  ; kept for the tile bank below
 and #$7FFF
 tax
 ldy #0
-
 lda.l FacePals,x
 sta FACE_PALBUF,y
 inx
 inx
 iny
 iny
 cpy #32
 bne -
 A8
 lda #1
 sta pal_dirty
 A16
 ; tiles: per row, merge runs of consecutive pool tiles into one DMA
 lda t0
 inc a
 inc a
 sta t1                  ; t1 = offset of the next tile word in FaceTable
 stz t2                  ; row
@row:
 stz t3                  ; column
@run:
 ldx t1
 lda.l FaceTable,x
 sta t4                  ; source
 sta t6                  ; last source in the run
 lda #32
 sta t5                  ; length
 ; VRAM word address of tile FACE_TILE + row*16 + col
 lda t2
 asl a
 asl a
 asl a
 asl a
 clc
 adc t3
 adc #FACE_TILE
 asl a
 asl a
 asl a
 asl a
 clc
 adc #VRAM_OBJ_TILES
 sta dmaq_arg_vaddr
@more:
 inc t1
 inc t1
 inc t3
 lda t3
 cmp #6
 bcs @flush
 ldx t1
 lda t6
 clc
 adc #32
 cmp.l FaceTable,x
 bne @flush
 sta t6
 lda t5
 clc
 adc #32
 sta t5
 bra @more
@flush:
 lda t5
 sta dmaq_arg_len
 lda t4
 sta dmaq_arg_src
 A8
 lda #^FaceTiles
 bit t7+1
 bpl +
 lda #^FaceTiles2
+
 sta dmaq_arg_src+2
 A16
 jsl DmaQueueVram
 lda t3
 cmp #6
 bcc @run
 inc t2
 lda t2
 cmp #6
 bcc @row
 plp
 rtl

; Take the face away: give OBJ palette FACE_OBJPAL and TMW back, and put the
; canvas tiles back where the face was (if the box is still open).
FaceOff:
 php
 AI16
 lda face_cur
 beq @done
 stz face_cur
 ldx #30
-
 lda face_psave,x
 sta FACE_PALBUF,x
 dex
 dex
 bpl -
 A8
 lda #1
 sta pal_dirty
 lda face_tmw
 sta tmw_shadow
 A16
 lda #0
 jsr FaceCells
 A8                      ; the frame's OAM was built with the face in entries 0-8: hide them now, or the
 lda #$F0                ; next NMI shows it one frame with the field's palette and no box (seen at every
 ldx #8*4                ; dialogue close)
-
 sta oam_buf+1,x
 dex
 dex
 dex
 dex
 bpl -
 A16
@done:
 plp
 rtl

; Close the face's hole in the box map (the canvas back under it) while the face still shows: TextFaceOff waits
; for that map to go up before FaceOff hides the face (cutscene review r14: with the NMI budget holding the map a
; frame, the hole showed the field under it in an empty box's portrait corner).
FaceUnhole:
 php
 AI16
 lda face_cur
 beq +
 lda #0
 jsr FaceCells
+
 plp
 rtl

; Punch the box interior under the face out to the empty tile.
FaceHole:
 php
 AI16
 lda #1
 jsr FaceCells
 plp
 rtl

; A = 1: empty tiles; 0: the dialogue canvas's own tiles (VwfOpen layout).
FaceCells:
 .ai16
 sta t7
 lda face_row
 sta t6                  ; screen row
 stz t5                  ; canvas row
@row:
 ldy #0
@col:
 lda t6
 asl a
 asl a
 asl a
 asl a
 asl a
 sta t4
 tya
 clc
 adc t4
 adc #TEXT_X + 1
 asl a
 tax
 lda t7
 beq +
 lda #TILE_EMPTY | TEXT_ATTR
 bra @put
+
 lda t5                  ; canvas tile = VWF_TILE0 + row * TEXT_CW + col
 asl a
 asl a
 sta t4                  ; *4
 asl a
 asl a
 asl a                   ; *32
 sec
 sbc t4                  ; *28
 .assert TEXT_W - 2 == 28, "FaceCells assumes a 28-tile dialogue canvas"
 sta t4
 tya
 clc
 adc t4
 adc #VWF_TILE0
 ora #TEXT_ATTR
@put:
 sta bg3_buf,x
 iny
 cpy #6
 bne @col
 inc t6
 inc t5
 lda t5
 cmp #6
 bne @row
 A8
 lda #1
 sta bg3_dirty
 A16
 rts

; OAM for the face (call right after OamClear). Keeps t0-t2.
FaceDraw:
 php
 AI16
 lda face_cur
 bne +
 plp
 rtl
+
 phx
 phy
 lda t0
 pha
 lda t1
 pha
 lda t2
 pha
 ldy #0                  ; y index 0..2
@r:
 ldx #0
@c:
 txa
 asl a
 asl a
 asl a
 asl a
 clc
 adc #FACE_X
 sta t0
 tya
 asl a
 asl a
 asl a
 asl a
 clc
 adc face_ypix
 sta t1
 tya
 asl a
 asl a
 asl a
 asl a
 asl a                   ; row * 32 tiles
 sta t2
 txa
 asl a
 clc
 adc t2
 ora #FACE_ATTR
 sta t2
 lda #1
 jsl OamPut
 inx
 cpx #3
 bne @c
 iny
 cpy #3
 bne @r
 pla
 sta t2
 pla
 sta t1
 pla
 sta t0
 ply
 plx
 plp
 rtl
