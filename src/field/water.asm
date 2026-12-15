; ---------------------------------------------------------------------------
; Flood water (script commands `flood` / `drain`): everything below a world-y
; water surface is tinted (colour math via COLDATA per line) and ripples (BG1
; and BG2 H-scroll offset per pair of lines). The surface is world-anchored, so
; it scrolls with the map, and `drain` lowers it on screen.
; HDMA ch1: mode 3 -> BG1HOFS x2, BG1VOFS x2 (non-repeat entries). Only BG1
;   ripples: mode 3 at $0D reaches BG1VOFS, not BG2HOFS, so each entry also
;   carries the plain vertical scroll (writing a horizontal value there drew a
;   black bar: GOTCHAS).
; HDMA ch2: mode 4 -> CGWSEL, CGADSUB, COLDATA, SETINI(0) per entry: the tint
;   above / below the surface and a 2-line bright surface line (colour ADD).
; Tables are rebuilt every frame inside WaitFrame (double buffered), so this
; code keeps off t0-t7 and X/Y (it saves them).
; ---------------------------------------------------------------------------
WATER_TBL  = $7E6200       ; ch1: two $280-byte buffers ($6200, $6480)
WATER_CTBL = $7E6700       ; ch2: two $80-byte buffers ($6700, $6780)

; Script op `rise`: every rise_rate frames the surface comes up a pixel, until
; it reaches rise_tgt (Interlude A's flooding precinct). The tables follow
; water_y on their own (rebuilt each frame).
RiseTick:
 php
 AI16
 lda rise_rate
 beq @done
 lda water_on
 beq @done
 dec rise_t
 bne @done
 lda rise_rate
 and #$007F              ; (bit 7: rises under a script too, ScriptFrame)
 sta rise_t
 lda water_y
 cmp rise_tgt
 beq @stop
 bcc @stop
 dec water_y
 bra @done
@stop:
 stz rise_rate
@done:
 plp
 rtl

; Apply the flood state to the current screen: HDMA setup, colours, enable.
WaterRestore:
 php
 A8
 lda water_on
 bne +
 lda hdmaen_shadow
 and #$FD                ; ch1 off; ch2 too unless a fog map's banks use it
 ldx fog_lv
 bne ++
 and #$FB
++
 sta hdmaen_shadow
 lda ts_shadow
 and #$FE
 sta ts_shadow
 plp
 rtl
+
 lda ts_shadow           ; BG1 on the sub screen: the surface line adds the
 ora #$01                ; floor to itself, so it lights floor and walls but
 sta ts_shadow           ; leaves the black void black (art-r8)
 lda #$03                ; ch1: two registers, each written twice
 sta $4310
 lda #$0D                ; BG1HOFS, BG1VOFS
 sta $4311
 lda #$7E
 sta $4314
 lda #$04                ; ch2: four registers once each
 sta $4320
 lda #$30                ; CGWSEL, CGADSUB, COLDATA, SETINI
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
 A8
 lda cgwsel_shadow
 sta water_ws
 lda cgadsub_shadow
 sta water_as
 lda #$10                ; the surface line: math only inside the lantern's
 sta water_wl            ; bright disc (colour window = window 2)
 stz water_wb            ; under water: math everywhere, so the tint shows in
 lda #$E3                ; the lantern's bright disc too (art-r7: it stopped at
 sta water_cg            ; the disc edge and the floor under the line looked dry)
 A16
 lda #($80 | 9) << 8 | ($20 | 12)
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
 lda #($40 | 3) << 8 | ($20 | 8)   ; lit maps (Interlude A's sea): take red and some green
 sta water_cb                      ; out, so it reads as cold blue-grey sea water
 A8
 stz water_ws
 stz water_wl
 stz water_wb
 lda #$E0
 sta water_cg
 lda #$A3
 sta water_as
 A16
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
 ; screen line of the surface, clamped to 0..224; it rises and falls a
 ; line or two with a slow swell (art-r10: the line was dead straight)
 lda frame_count
 lsr a
 lsr a
 lsr a
 lsr a
 and #$000F
 asl a
 phx
 tax
 lda.l WaterSine,x
 plx
 clc
 adc water_y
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
 lda bg1_vofs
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
 lda bg1_vofs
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
 ; ---- ch2: tint above, a bright surface line, tint below ----
 ; entries: count, CGWSEL, CGADSUB, COLDATA, SETINI (0). COLDATA holds its
 ; channels between writes, so below the line three 1-line entries reset
 ; them in turn (all channels to the above value, then the cb pair).
 lda water_buf
 beq +
 lda #$80
+
 tax
 lda water_s
 sta water_n
@cdry:
 lda water_n
 beq @csurf
 cmp #127
 bcc +
 lda #127
+
 sta water_line
 A8
 sta.l WATER_CTBL,x
 lda water_ca
 jsr @cent
 A16
 lda water_n
 sec
 sbc water_line
 sta water_n
 bra @cdry
@csurf:
 lda water_s
 cmp #224
 bcc +
 jmp @end2
+
 cmp #221
 bcs +                   ; too near the bottom for the line
 cmp #0
 bne ++                  ; surface above the top: no line
+
 eor #$FFFF              ; water_n = lines left on screen (224 - s)
 sec
 adc #224
 sta water_n
 bra @cbelow
++
 eor #$FFFF
 sec
 adc #224
 sta water_n
 A8
 lda #1                  ; the surface: a bright line, then a softer one (colour ADD)
 sta.l WATER_CTBL,x
 lda frame_count         ; a slow shimmer, 12-15
 lsr a
 lsr a
 lsr a
 and #$03
 ora #$EC
 jsr @csurf1
 lda water_wl            ; the first line adds the sub screen (BG1) instead
 ora #$02
 sta.l WATER_CTBL+1-5,x
 lda #1                  ; then a darker line just under it (fixed-colour
 sta.l WATER_CTBL,x      ; SUBTRACT: black void stays black), the water's depth
 lda #$E6
 jsr @csurf1
 lda #$83
 sta.l WATER_CTBL+2-5,x
 A16
 lda water_n
 sec
 sbc #2
 sta water_n
@cbelow:
 lda water_n
 cmp #3
 bcc @crest
 A8
 lda #1
 sta.l WATER_CTBL,x
 lda water_cg
 jsr @cwet
 lda #1
 sta.l WATER_CTBL,x
 lda water_cb
 jsr @cwet
 A16
 lda water_n
 sec
 sbc #2
 sta water_n
@crest:
 lda water_n
 beq @end2
 cmp #127
 bcc +
 lda #127
+
 sta water_line
 A8
 sta.l WATER_CTBL,x
 lda water_cb+1
 jsr @cwet
 A16
 lda water_n
 sec
 sbc water_line
 sta water_n
 bra @crest
@end2:
 A8
 lda #0
 sta.l WATER_CTBL,x
 A16
 lda water_buf
 beq +
 lda #$80
+
 clc
 adc #WATER_CTBL & $FFFF
 sta water_cptr
 plx
 pla
 plp
 rtl

; ch2 surface entry body: CGWSEL water_wl, add BG1 BG2, A = COLDATA.
@csurf1:
 A8
 sta.l WATER_CTBL+3,x
 lda water_wl
 sta.l WATER_CTBL+1,x
 lda #$03
 sta.l WATER_CTBL+2,x
 bra @cfin
; ch2 under-water entry body: CGWSEL water_wb, the tinted CGADSUB, A = COLDATA.
@cwet:
 A8
 sta.l WATER_CTBL+3,x
 lda water_wb
 sta.l WATER_CTBL+1,x
 lda water_as
 sta.l WATER_CTBL+2,x
 bra @cfin
; ch2 entry body after its count byte: normal CGWSEL / CGADSUB, A = COLDATA.
; Called with A8; X advances past the entry.
@cent:
 A8                      ; (tells the assembler too: it follows the rtl above in A16)
 sta.l WATER_CTBL+3,x
 lda water_ws
 sta.l WATER_CTBL+1,x
 lda water_as
 sta.l WATER_CTBL+2,x
@cfin:
 lda #0
 sta.l WATER_CTBL+4,x
 inx
 inx
 inx
 inx
 inx
 rts

WaterSine:
 .dw 0, 1, 1, 2, 2, 2, 1, 1, 0, $FFFF, $FFFF, $FFFE, $FFFE, $FFFE, $FFFF, $FFFF
