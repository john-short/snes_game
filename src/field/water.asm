; ---------------------------------------------------------------------------
; Flood water (script commands `flood` / `drain`): everything below a world-y
; water surface is tinted (colour math via COLDATA per line) and ripples (BG1
; and BG2 H-scroll offset per pair of lines). The surface is world-anchored, so
; it scrolls with the map, and `drain` lowers it on screen.
; HDMA ch1: mode 3 -> BG1HOFS x2, BG2HOFS x2 (non-repeat entries).
; HDMA ch2: mode 2 -> COLDATA x2 (above / below the surface).
; Tables are rebuilt every frame inside WaitFrame (double buffered), so this
; code keeps off t0-t7 and X/Y (it saves them).
; ---------------------------------------------------------------------------
WATER_TBL  = $7E6200       ; ch1: two $280-byte buffers ($6200, $6480)
WATER_CTBL = $7E6700       ; ch2: two $20-byte buffers ($6700, $6720)

; Apply the flood state to the current screen: HDMA setup, colours, enable.
WaterRestore:
 php
 A8
 lda water_on
 bne +
 lda hdmaen_shadow
 and #$F9
 sta hdmaen_shadow
 plp
 rtl
+
 lda #$03                ; ch1: two registers, each written twice
 sta $4310
 lda #$0D                ; BG1HOFS, BG2HOFS
 sta $4311
 lda #$7E
 sta $4314
 lda #$02                ; ch2: one register written twice
 sta $4320
 lda #$32                ; COLDATA
 sta $4321
 lda #$7E
 sta $4324
 A16
 lda map_flags
 and #$0004
 beq @lit
 ; dark map: the light's subtract stays; below the surface red and green
 ; are taken down further, so the water reads as cold sea-green
 lda #$E8E8
 sta water_ca
 lda #($80 | 14) << 8 | ($20 | 18)   ; red and blue down: the sea-green stays
 sta water_cb
 bra @on
@lit:
 A8
 stz cgwsel_shadow
 lda #$A3                ; subtract: BG1 BG2 backdrop
 sta cgadsub_shadow
 A16
 lda #$E0E0
 sta water_ca
 lda #($80 | 4) << 8 | ($20 | 9)
 sta water_cb
@on:
 jsl WaterBuild
 A8
 lda hdmaen_shadow
 ora #$06
 sta hdmaen_shadow
 plp
 rtl

; Build both tables for this frame into the back buffers.
WaterBuild:
 php
 AI16
 pha
 phx
 lda water_buf
 eor #$0280
 sta water_buf
 tax
 ; screen line of the surface, clamped to 0..224
 lda water_y
 sec
 sbc cam_y
 bpl +
 lda #0
+
 cmp #224
 bcc +
 lda #224
+
 sta water_s
 ; ---- ch1: dry lines in chunks of up to 127 with the plain scroll ----
 sta water_n
@dry:
 lda water_n
 beq @wet0
 cmp #127
 bcc +
 lda #127
+
 sta water_line
 A8
 sta.l WATER_TBL,x
 A16
 inx
 lda bg1_hofs
 sta.l WATER_TBL,x
 lda bg2_hofs
 sta.l WATER_TBL+2,x
 inx
 inx
 inx
 inx
 lda water_n
 sec
 sbc water_line
 sta water_n
 bra @dry
@wet0:
 lda water_s
 sta water_line
@wet:
 lda water_line
 cmp #224
 bcs @end1
 A8
 lda #2
 sta.l WATER_TBL,x
 A16
 inx
 lda water_line            ; ripple phase: line pairs + time
 lsr a
 sta water_n
 lda frame_count
 lsr a
 lsr a
 clc
 adc water_n
 and #$000F
 asl a
 phx
 tax
 lda.l WaterSine,x
 plx
 sta water_n
 clc
 adc bg1_hofs
 sta.l WATER_TBL,x
 lda water_n
 clc
 adc bg2_hofs
 sta.l WATER_TBL+2,x
 inx
 inx
 inx
 inx
 inc water_line
 inc water_line
 bra @wet
@end1:
 A8
 lda #0
 sta.l WATER_TBL,x
 A16
 lda water_buf
 clc
 adc #WATER_TBL & $FFFF
 sta water_ptr
 ; ---- ch2: the colour above and below the surface ----
 lda water_buf
 beq +
 lda #$20
+
 tax
 lda water_s
 sta water_n
@cdry:
 lda water_n
 beq @cwet
 cmp #127
 bcc +
 lda #127
+
 sta water_line
 A8
 sta.l WATER_CTBL,x
 A16
 lda water_ca
 sta.l WATER_CTBL+1,x
 inx
 inx
 inx
 lda water_n
 sec
 sbc water_line
 sta water_n
 bra @cdry
@cwet:
 lda #224
 sec
 sbc water_s
 sta water_n
@cwet1:
 lda water_n
 beq @end2
 cmp #127
 bcc +
 lda #127
+
 sta water_line
 A8
 sta.l WATER_CTBL,x
 A16
 lda water_cb
 sta.l WATER_CTBL+1,x
 inx
 inx
 inx
 lda water_n
 sec
 sbc water_line
 sta water_n
 bra @cwet1
@end2:
 A8
 lda #0
 sta.l WATER_CTBL,x
 A16
 lda water_buf
 beq +
 lda #$20
+
 clc
 adc #WATER_CTBL & $FFFF
 sta water_cptr
 plx
 pla
 plp
 rtl

WaterSine:
 .dw 0, 1, 1, 2, 2, 2, 1, 1, 0, $FFFF, $FFFF, $FFFE, $FFFE, $FFFE, $FFFF, $FFFF
