; ---------------------------------------------------------------------------
; The Argus searchlight over Fort Corvane's yard (map fort_yard, until the
; Argus is beaten).
;
; A wedge of light sweeps the night yard from the Argus tower beyond the north
; wall. The map is at night (light.asm: half-add colour math everywhere);
; inside the wedge colour math is switched off by the colour window, so the
; beam shows the yard in its true colours.
;  - HDMA ch1 (the field flood's channel; never both on one map) writes
;    WH0/WH1 (window 1) every line from a WRAM table rebuilt each frame in
;    WaitFrame (BeamBuild, double buffered at BEAM_TBL, keeps off t0-t7).
;  - The two edges are rays from the origin; BeamBuild walks them down the
;    screen with BeamCot (cot of the edge angle * 16) and, on the player's
;    line, notes whether the player stands inside (beam_hit).
;  - BeamCheck (main loop, after the frame) catches the player: in the light
;    and not in a shadow (the cell north of them is solid: a crate, a gun, a
;    wall), it runs script f5_beam (a patrol fight) and the sweep speeds up.
; The beam goes out for good once the Argus is beaten (F_ARGUS_BEATEN).
; ---------------------------------------------------------------------------
BEAM_TBL  = $7E6200          ; = WATER_TBL: two $280-byte buffers
BEAM_OX   = 392              ; world position of the lens (ts_fort.argus_tower, over the keep gate)
BEAM_OY   = 80   
BEAM_HALF = 3                ; half the beam's angle (256 a turn)

; Map loaded or battle over: beam on if the map has the 'beam' flag (and the Argus still stands).
BeamRestore:
 php
 AI16
 lda map_flags
 and #64                 ; map flag 'beam'
 beq @off
 lda #F_ARGUS_BEATEN
 jsl TestFlag
 bne @off
 lda #1
 sta beam_on
 stz beam_hit
 lda #150
 sta beam_cool           ; a moment's grace on arrival and after a fight
 lda beam_spd
 bne +
 lda #64
 sta beam_spd
+
 A8
 lda #$01                ; two registers written once: WH0, WH1
 sta $4310
 lda #$26
 sta $4311
 lda #$7E
 sta $4314
 lda #$20                ; colour window = window 1
 sta WOBJSEL
 jsl NightBaked
 bcs @baked
 lda #$20                ; no colour math inside the colour window: the beam is lit
 sta cgwsel_shadow
 bra @lit
@baked:
 ; the night is in the palettes: the beam adds a cold white light inside
 ; the window (and nowhere else), so the lamp pools' channel 3 goes off
 lda #$10                ; colour math only inside the colour window
 sta cgwsel_shadow
 lda #$23                ; add: BG1 BG2 backdrop, not OBJ (cutscene review r21: sprites in the beam went white)
 sta cgadsub_shadow
 lda #$20 | 7
 sta coldata_shadow
 lda #$40 | 7
 sta coldata2_shadow
 lda #$80 | 6
 sta coldata3_shadow
 lda hdmaen_shadow
 and #$F7
 sta hdmaen_shadow
@lit:
 lda hdmaen_shadow
 ora #$02
 sta hdmaen_shadow
 jsl BeamBuild
 plp
 rtl
@off:
 lda beam_on
 beq +
 stz beam_on
 lda water_on
 bne +
 A8
 lda hdmaen_shadow
 and #$FD
 sta hdmaen_shadow
+
 plp
 rtl

; Rebuild this frame's window table. Called from WaitFrame (no t0-t7).
BeamBuild:
 php
 AI16
 lda beam_on
 bne +
 plp
 rtl
+
 lda bd_on               ; in battle ch1 belongs to the backdrop
 ora m7_on
 beq +
 plp
 rtl
+
 phx
 phy
 ; sweep: centre angle 64 (straight down) +- 32 (45 degrees). The beam
 ; holds still while a script runs (it has stopped dead on the player).
 lda beam_ph
 ldx field_mode
 bne +
 clc
 adc beam_spd
 sta beam_ph
+
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 and #$01FE              ; (ph >> 7) & 255, as a word index
 tax
 lda.l M7Sin,x
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a                   ; sin / 8: +-32
 clc
 adc #64
 sta beam_y              ; centre angle (scratch)
 sec
 sbc #BEAM_HALF
 asl a
 tax
 lda.l BeamCot,x
 sta beam_dr             ; right edge (smaller angle, larger cot)
 lda beam_y
 clc
 adc #BEAM_HALF
 asl a
 tax
 lda.l BeamCot,x
 sta beam_dl
 ; origin on screen, x in 1/16 px
 lda #BEAM_OX
 sec
 sbc cam_x
 asl a
 asl a
 asl a
 asl a
 sta beam_xl
 sta beam_xr
 lda #BEAM_OY
 sec
 sbc cam_y
 sta beam_oy
 ; walk the edges down to line 0 if the origin is above the screen
 bpl @start
 eor #$FFFF
 tay                     ; -oy - 1 steps
 beq @start
-
 lda beam_xl
 clc
 adc beam_dl
 sta beam_xl
 lda beam_xr
 clc
 adc beam_dr
 sta beam_xr
 dey
 bne -
@start:
 stz beam_hit
 ; player's line and column
 lda actor_y
 sec
 sbc cam_y
 clc
 adc #12
 sta beam_py
 ; table: two runs of 112 lines, header $80 | 112 each
 lda beam_buf
 eor #$0280
 sta beam_buf
 tax
 A8
 lda #$80 | 112
 sta.l BEAM_TBL,x
 sta.l BEAM_TBL+225,x
 lda #0
 sta.l BEAM_TBL+450,x
 A16
 inx
 ldy #0                  ; line
@line:
 cpy #112
 bne +
 inx                     ; skip the second header
+
 ; at or above the origin: no light
 tya
 sec
 sbc beam_oy
 beq @dark
 bmi @dark
 lda beam_xl
 clc
 adc beam_dl
 sta beam_xl
 lda beam_xr
 clc
 adc beam_dr
 sta beam_xr
 ; left = xl >> 4, right = xr >> 4 (signed), clipped to the screen
 lda beam_xl
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 bpl +
 lda #0
+
 cmp #256
 bcs @dark
 sta beam_w              ; left
 lda beam_xr
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 bmi @dark
 cmp #256
 bcc +
 lda #255
+
 cmp beam_w
 bcc @dark
 sta beam_r
 ; the player's line: inside?
 cpy beam_py
 bne +
 lda actor_x
 sec
 sbc cam_x
 clc
 adc #8
 cmp beam_w
 bcc +
 cmp beam_r
 beq ++
 bcs +
++
 lda #1
 sta beam_hit
+
 A8
 lda beam_w
 sta.l BEAM_TBL,x
 lda beam_r
 sta.l BEAM_TBL+1,x
 A16
 bra @next
@dark:
 A8
 lda #$FF
 sta.l BEAM_TBL,x
 lda #$00
 sta.l BEAM_TBL+1,x
 A16
@next:
 inx
 inx
 iny
 cpy #224
 bne @line
 lda beam_buf
 clc
 adc #BEAM_TBL & $FFFF
 sta water_ptr
 ply
 plx
 plp
 rtl

; Carry set if the player stands on a warp or right below one (the lee of a doorway).
BeamDoorLee:
 lda map_hdr
 sta ptr1
 lda map_hdr+1
 sta ptr1+1
 ldy #MH_WARPS
 lda [ptr1],y
 sta ptr2
 iny
 lda [ptr1],y
 sta ptr2+1
 lda [ptr2]
 and #$00FF
 beq @no
 sta t5
 ldy #1
@w:
 lda [ptr2],y
 and #$00FF
 cmp actor_tx
 bne @next
 iny
 lda [ptr2],y
 dey
 and #$00FF
 cmp actor_ty
 beq @yes
 inc a
 cmp actor_ty
 beq @yes
@next:
 tya
 clc
 adc #7
 tay
 dec t5
 bne @w
@no:
 clc
 rts
@yes:
 sec
 rts

; Main loop: caught in the light (and not in a shadow) -> a patrol fight.
BeamCheck:
 php
 AI16
 lda beam_on
 beq @done
 lda beam_cool
 beq +
 dec beam_cool
 bra @done
+
 lda beam_hit
 beq @done
 ; shadow: the cell north of the player is solid, or a door (the lee of a building: cutscene review r18,
 ; the beam caught the party again and again on the step in front of the barracks door)
 lda actor_tx
 sta t0
 lda actor_ty
 dec a
 sta t1
 jsl MapGet
 tax
 lda mt_attr,x
 and #MT_SOLID
 bne @done
 jsr BeamDoorLee
 bcs @done
 ; caught: the sweep starts over, a little faster
 lda #240
 sta beam_cool
 lda beam_spd
 cmp #112
 bcs +
 clc
 adc #24
 sta beam_spd
+
 lda #SCR_f5_beam
 jsl RunScript           ; the beam holds on them through the scene (BeamBuild)
 lda #$6000              ; then starts over from its left end, not on top of them
 sta beam_ph
@done:
 plp
 rtl
