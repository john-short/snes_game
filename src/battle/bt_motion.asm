; ---------------------------------------------------------------------------
; Enemy motion (sprite review r1, P3-10: the pictures were fully static).
; Enemies are one BG1 picture each, so they can't move as sprites; instead
; HDMA ch3 (free in a Mode 1 battle; Mode 7 battles use it for the turret)
; writes BG1HOFS and BG1VOFS on every line, from a table EmBuild rebuilds
; each frame inside WaitFrame (double buffered at EM_TBL, $7E9000/$9400).
; Per enemy band of scanlines:
;   - breathing: the picture stretches up by 0-2 px from its feet and back,
;     on a 128-frame cycle (each slot's phase offset, so they don't pulse
;     together);
;   - hovering (b_fly pictures): the band bobs +-2 px;
;   - attack lunge: b_offx (BtAttackAnim moves an attacking enemy 10 px at
;     the party and back), HOFS = -b_offx;
;   - pendulum (EnemyGfxTable bytes 14-15, b_pend): lines below a pivot shear side to side, 4-line runs,
;     offset = dy * k * swing / 512 px (EmSwing, 128-frame beat); the picture does not breathe;
;   - sway (b_pend high bit set; painted.SWAY): the lines above a hip pivot shear, the upper body leaning
;     1-2 px on a 256-frame beat (phased per slot), back in an attack's wind-up and forward in its lunge;
;   - hit shake: b_shk frames of +-2 px (BtDealDamage sets 12);
;   - battle FX waves/sinks: FX_WAVEH/FX_WAVEV signed bytes per line (bt_fx.asm
;     FxWave) are added line by line while one runs.
; Bands share scanlines when enemies stand side by side: a line belongs to the
; first slot whose band covers it, so a neighbour on those lines moves too.
; ---------------------------------------------------------------------------
EM_TBL = $7E9000                ; two $400-byte buffers (battle FX owns $7E8000-$8FFF)
EM_TBLA = EM_TBL & $FFFF        ; the same with DB = $7E (the wave loop)
FX_WAVEHA = FX_WAVEH & $FFFF

; Battle start (after BtM7Init): turn the channel on unless Mode 7 owns ch3.
EmOn:
 .ai16
 stz em_on
 lda m7_on
 bne @no
 stz em_t
 stz em_buf
 stz em_ok               ; the first EmBuild always writes a table
 A8
 lda #$03                ; mode 3: BG1HOFS x2, BG1VOFS x2
 sta $4330
 lda #<BG1HOFS
 sta $4331
 lda #$7E
 sta $4334
 A16
 lda #1
 sta em_on
 jsl EmBuild
 A8
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 A16
@no:
 rts

; Battle over (screen faded out): channel off.
EmOff:
 .ai16
 lda em_on
 beq +
 stz em_on
 A8
 lda hdmaen_shadow
 and #$F7
 sta hdmaen_shadow
 sta HDMAEN
 A16
+
 rts

; Rebuild the ch3 table. Called from WaitFrame: keeps off t0-t7, saves A/X/Y.
EmBuild:
 php
 AI16
 pha
 phx
 phy
 inc em_t
 ; ---- each enemy's band and offsets for this frame
 ldx #SLOT_ENEMY*2
@slot:
 stz em_y1,x
 lda b_flags,x
 and #BF_PRESENT
 bne +
 jmp @nexts
+
 lda b_flags,x
 and #BF_GONE
 beq +
 jmp @nexts
+
 lda #0                  ; horizontal: the lunge, then the shake
 sec
 sbc b_offx,x
 sta em_hv,x
 lda b_shk,x
 beq @noshk
 dec b_shk,x
 and #$0002
 beq +
 lda em_hv,x
 clc
 adc #2
 sta em_hv,x
 bra @noshk
+
 lda em_hv,x
 sec
 sbc #2
 sta em_hv,x
@noshk:
 txa                     ; phase clock: em_t + slot * 24
 asl a
 sta em_s0
 asl a
 clc
 adc em_s0
 asl a
 asl a
 clc
 adc em_t
 sta em_s0
 lda b_h,x               ; H = picture height (px)
 asl a
 asl a
 asl a
 sta em_s1
 lda b_ty,x
 asl a
 asl a
 asl a
 sta em_y0,x
 clc
 adc em_s1
 sta em_bot,x
 lda em_y0,x             ; two lines above the top, for the stretch / the bob
 sec
 sbc #2
 bpl +
 lda #0
+
 sta em_y0,x
 lda b_fly,x
 beq @breathe
 ; ---- hover: the whole band bobs
 lda #1
 sta em_mode,x
 lda em_s0
 lsr a
 lsr a
 lsr a
 and #$0007
 phx
 tax
 lda.l EmBob,x
 plx
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 sta em_fv,x
 lda em_bot,x
 clc
 adc #2
 sta em_y1,x
 bra @nexts
@breathe:
 stz em_mode,x
 lda em_bot,x
 sta em_y1,x
 lda #$7FFF
 sta em_th1,x
 sta em_th2,x
 lda b_pend,x
 and #$00FF
 beq @nopend
 lda b_pend,x
 bpl +
 jmp @sway
+
 ; ---- a pendulum: the lines below the pivot shear side to side (the Warden's case pendulum, Ch8 art r2);
 ; the picture does not breathe. th1 = the pivot line, fv = k * swing (signed, 1/512 px per line)
 clc
 adc em_bot,x
 sec
 sbc em_s1
 sta em_th1,x
 lda #2
 sta em_mode,x
 lda b_pend,x
 xba
 and #$00FF
 sta em_v
 lda em_t
 lsr a
 lsr a
 and #$001F
 phx
 tax
 lda.l EmSwing,x
 plx
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 jsr EmSMul
 sta em_fv,x
 jmp @nexts
@sway:
 ; ---- a sway (sprite review r4 P1-4: the human bosses held one pose): the lines above the hips shear,
 ; the shoulders and head leaning a pixel or two side to side on a slow beat, phased per slot; the attack
 ; leans them back in the wind-up and pitches them forward in the lunge (b_offx). b_pend = pivot line
 ; (from the picture top) | ($80 | k) << 8; th1 = the pivot line, fv = k * swing - 5 * b_offx
 lda b_pend,x
 and #$00FF
 clc
 adc em_bot,x
 sec
 sbc em_s1
 sta em_th1,x
 lda #3
 sta em_mode,x
 lda b_pend,x
 xba
 and #$007F
 sta em_v
 lda em_s0
 lsr a
 lsr a
 lsr a
 and #$001F
 phx
 tax
 lda.l EmSwing,x
 plx
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 jsr EmSMul
 sta em_fv,x
 lda b_offx,x
 asl a
 asl a
 clc
 adc b_offx,x
 eor #$FFFF
 inc a
 clc
 adc em_fv,x
 sta em_fv,x
 jmp @nexts
@nopend:
 lda em_s0
 lsr a
 lsr a
 lsr a
 lsr a
 and #$0007
 phx
 tax
 lda.l EmAmp,x
 plx
 and #$00FF
 beq @nexts
 cmp #1
 bne @amp2
 lda em_s1               ; 1 px: the top half rises
 lsr a
 sta em_th1,x
 bra @nexts
@amp2:
 lda em_s1               ; 2 px: the top third 2, the middle third 1
 lsr a
 lsr a
 sta em_s2
 lsr a
 lsr a
 clc
 adc em_s2
 sta em_s2               ; ~ H * 5/16
 sta em_th1,x
 asl a
 sta em_th2,x
@nexts:
 inx
 inx
 cpx #NB*2
 beq +
 jmp @slot
+
 ; ---- skip the rebuild when nothing moved: a hash of every band, offset and
 ; threshold plus the BG1 scroll; equal to last frame's (and no FX wave
 ; running) -> last frame's table still stands (most frames: breathing steps
 ; every 16 frames, the bob every 8). Saves the segment walk.
 lda fx_wvn
 ora fx_wva
 ora fx_snkn
 ora fx_snk
 bne @build
 lda bg1_hofs
 eor bg1_vofs
 sta em_s2
 ldy #SLOT_ENEMY*2
@hash:
 lda em_s2
 asl a
 adc #0                  ; rotate left 1 (carry from the asl)
 eor em_y0,y
 eor em_y1,y
 clc
 adc em_hv,y
 eor em_fv,y
 clc
 adc em_th1,y
 eor em_th2,y
 sta em_s2
 iny
 iny
 cpy #NB*2
 bne @hash
 lda em_ok
 beq +
 lda em_s2
 cmp em_sig
 bne +
 ply
 plx
 pla
 plp
 rtl
+
 lda em_s2
 sta em_sig
 lda #1
 sta em_ok
@build:
 ; ---- the table: one run per segment of lines with equal (HOFS, VOFS), found
 ; from the band edges and breathing thresholds (not line by line: that cost
 ; half a frame and made battles run at 30 fps)
 lda em_buf
 eor #$0400
 sta em_buf
 tax
 stz em_y
@seg:
 lda em_y
 cmp #160
 bcc +
 jmp @done
+
 ; sprite review r6 P1: an enemy in its lunge owns its lines first (side-by-side Warden
 ; arms: the first slot owned every shared line, so the named arm never moved)
 ldy bt_cur
 jsr EmActor
 bcc @own0
 lda em_y
 cmp em_y0,y
 bcc @own0
 cmp em_y1,y
 bcs @own0
 jmp @found
@own0:
 ldy #SLOT_ENEMY*2       ; the owner: the first slot whose band covers em_y
@own:
 lda em_y1,y
 beq @on
 lda em_y
 cmp em_y0,y
 bcc @on
 cmp em_y1,y
 bcc @found
@on:
 iny
 iny
 cpy #NB*2
 bne @own
 lda bg1_hofs            ; no owner: the plain scroll until the next band starts
 sta em_rh
 lda bg1_vofs
 sta em_rv
 lda #160
 sta em_cnt              ; (em_cnt = the run's end line until @put)
 ldy #SLOT_ENEMY*2
@nx:
 lda em_y1,y
 beq @nxn
 lda em_y0,y
 cmp em_y
 bcc @nxn
 beq @nxn
 cmp em_cnt
 bcs @nxn
 sta em_cnt
@nxn:
 iny
 iny
 cpy #NB*2
 bne @nx
 jmp @put
@found:
 sty em_s0
 lda bg1_hofs
 clc
 adc em_hv,y
 sta em_rh
 lda em_y1,y
 sta em_cnt
 phy                     ; stop this run where the lunging enemy's band starts
 ldy bt_cur
 jsr EmActor
 bcc +
 lda em_y0,y
 cmp em_y
 bcc +
 beq +
 cmp em_cnt
 bcs +
 sta em_cnt
+
 ply
 lda em_mode,y
 beq @br
 cmp #3
 bne +
 jmp @sw
+
 cmp #2
 bne @hov
 lda bg1_vofs            ; pendulum: plain above the pivot, sheared below in 4-line runs
 sta em_rv
 lda em_y
 cmp em_th1,y
 bcs @pbelow
 lda em_th1,y
 cmp em_cnt
 bcs +
 sta em_cnt
+
 jmp @lower
@pbelow:
 sec
 sbc em_th1,y
 clc
 adc #2                  ; the run's middle line
 sta em_v
 lda em_fv,y
 jsr EmSMul              ; (dy * k * swing) / 512 px: >> 1, then the high byte
 cmp #$8000
 ror a
 xba
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc em_rh
 sta em_rh
 lda em_y
 clc
 adc #4
 cmp em_cnt
 bcs +
 sta em_cnt
+
 jmp @lower
@sw:
 lda bg1_vofs            ; sway: sheared above the pivot in 4-line runs, plain below
 sta em_rv
 lda em_y
 cmp em_th1,y
 bcc +
 jmp @lower
+
 lda em_th1,y
 sec
 sbc em_y
 sec
 sbc #2                  ; the run's middle line
 bpl +
 lda #0
+
 sta em_v
 lda em_fv,y
 jsr EmSMul              ; (dy * fv) / 512 px, as the pendulum
 cmp #$8000
 ror a
 xba
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc em_rh
 sta em_rh
 lda em_y
 clc
 adc #4
 cmp em_th1,y
 bcc +
 lda em_th1,y
+
 cmp em_cnt
 bcs +
 sta em_cnt
+
 jmp @lower
@hov:
 lda bg1_vofs            ; hovering: the whole band
 clc
 adc em_fv,y
 sta em_rv
 bra @lower
@br:
 lda bg1_vofs            ; breathing: +2 above bot-th2, +1 above bot-th1
 sta em_rv
 lda em_bot,y
 sec
 sbc em_th2,y
 bmi @b1
 cmp em_y
 beq @b1
 bcc @b1
 inc em_rv
 inc em_rv
 cmp em_cnt
 bcs @lower
 sta em_cnt
 bra @lower
@b1:
 lda em_bot,y
 sec
 sbc em_th1,y
 bmi @lower
 cmp em_y
 beq @lower
 bcc @lower
 inc em_rv
 cmp em_cnt
 bcs @lower
 sta em_cnt
@lower:                         ; a lower slot whose band starts inside this run takes over there
 ldy #SLOT_ENEMY*2
@lw:
 cpy em_s0
 beq @put
 lda em_y1,y
 beq @lwn
 lda em_y0,y
 cmp em_y
 bcc @lwn
 beq @lwn
 cmp em_cnt
 bcs @lwn
 sta em_cnt
@lwn:
 iny
 iny
 bra @lw
@put:
 lda em_cnt
 sta em_s1               ; the run's end line
 lda fx_wvn              ; a battle FX wave or sink (bt_fx.asm FxWave): one entry per line
 ora fx_wva
 ora fx_snkn
 ora fx_snk
 beq @runs
 lda em_rh
 sta em_h
 lda em_rv
 sta em_v
 lda fx_snkn             ; a wave alone (no sink): VOFS stays put, one tight loop
 ora fx_snk
 bne @pl
 phb
 pea $7E7E
 plb
 plb
 ldy em_y
@fl:
 lda em_s1               ; four lines an entry (the wave's period is 64 lines;
 sec                     ; per line it cost ~100 lines a frame: GOTCHAS)
 sty em_cnt
 sbc em_cnt              ; lines left in the run
 cmp #4
 bcc +
 lda #4
+
 sta em_cnt
 A8
 sta EM_TBLA,x
 A16
 lda FX_WAVEHA,y
 and #$00FF
 eor #$0080              ; sign-extend the byte
 sec
 sbc #$0080
 clc
 adc em_h
 sta EM_TBLA+1,x
 lda em_v
 sta EM_TBLA+3,x
 txa
 clc
 adc #5
 tax
 tya
 clc
 adc em_cnt
 tay
 cpy em_s1
 bcc @fl
 plb
 sty em_y
 jmp @seg
@pl:
 phx
 lda em_y
 tax
 lda.l FX_WAVEH,x
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc em_h
 sta em_rh
 lda.l FX_WAVEV,x
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc em_v
 sta em_rv
 ; one entry for the run of lines with the same wave/sink bytes (a sink alone
 ; is flat over the slot's band: an entry per line cost ~100 lines of CPU a
 ; frame, and Corvane's yield ran at 30 fps, FX review r4)
 A8
 lda.l FX_WAVEH,x
 sta em_s2
 lda.l FX_WAVEV,x
 sta em_s2+1
 A16
 lda #1
 sta em_cnt
-
 inx
 txa
 cmp em_s1
 bcs @plrun               ; the segment ends
 lda em_cnt
 cmp #127
 bcs @plrun               ; (HDMA counts stop at 127)
 A8
 lda.l FX_WAVEH,x
 cmp em_s2
 bne +
 lda.l FX_WAVEV,x
 cmp em_s2+1
 bne +
 A16
 inc em_cnt
 bra -
+
 A16
@plrun:
 plx
 jsr EmEmit
 lda em_y
 clc
 adc em_cnt
 sta em_y
 cmp em_s1
 bcc @pl
 jmp @seg
@runs:
 lda em_s1
 sec
 sbc em_y
@chunk:                         ; HDMA counts stop at 127 lines
 cmp #128
 bcc +
 sec
 sbc #127
 pha
 lda #127
 sta em_cnt
 jsr EmEmit
 pla
 bra @chunk
+
 sta em_cnt
 jsr EmEmit
 lda em_s1
 sta em_y
 jmp @seg
@done:
 lda bg1_hofs            ; below the battle field: the plain scroll
 sta em_rh
 lda bg1_vofs
 sta em_rv
 lda #1
 sta em_cnt
 jsr EmEmit
 A8
 lda #0
 sta.l EM_TBL,x
 A16
 lda em_buf
 clc
 adc #EM_TBL & $FFFF
 sta light_ptr           ; the NMI writes it to ch3's table address
 ply
 plx
 pla
 plp
 rtl

; Write one entry (em_cnt lines of em_rh, em_rv) at EM_TBL + X; X += 5.
EmEmit:
 .ai16
 A8
 lda em_cnt
 sta.l EM_TBL,x
 A16
 lda em_rh
 sta.l EM_TBL+1,x
 lda em_rv
 sta.l EM_TBL+3,x
 txa
 clc
 adc #5
 tax
 rts

; A (signed, |A| < 256) * em_v (unsigned < 256) -> A, signed. Keeps X/Y; em_h/em_v are scratch here
; (the FX wave path sets them later, from em_rh/em_rv).
EmSMul:
 stz em_h
 cmp #$8000
 bcc +
 eor #$FFFF
 inc a
 inc em_h
+
 A8
 sta WRMPYA
 lda em_v
 sta WRMPYB
 A16
 nop
 nop
 nop
 lda $4216
 pha
 lda em_h
 beq +
 pla
 eor #$FFFF
 inc a
 rts
+
 pla
 rts

EmSwing:                        ; the pendulum: -8..8, 32 steps of 4 frames (a 128-frame beat)
 .db 0, 2, 3, 4, 6, 7, 7, 8, 8, 8, 7, 7, 6, 4, 3, 2
 .db 0, $FE, $FD, $FC, $FA, $F9, $F9, $F8, $F8, $F8, $F9, $F9, $FA, $FC, $FD, $FE
EmAmp:                          ; breathing: 0-2 px, 8 steps of 16 frames
 .db 0, 0, 1, 2, 2, 2, 1, 0
EmBob:                          ; hovering: +-2 px, 8 steps of 8 frames
 .db 0, 1, 2, 1, 0, $FF, $FE, $FF

; Y = bt_cur: carry set if it is a present enemy with a band, out of its place (b_offx).
EmActor:
 .ai16
 cpy #SLOT_ENEMY*2
 bcc @no
 cpy #NB*2
 bcs @no
 lda em_y1,y
 beq @no
 lda b_offx,y
 beq @no
 sec
 rts
@no:
 clc
 rts
