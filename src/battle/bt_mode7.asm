; ---------------------------------------------------------------------------
; Mode 7 battles: the Argus (formation flag 2, enemies.py F(..., m7=True)).
;
; The great lens (tools/art/m7_argus.py, bank $E0) is one 128x128 picture on
; the Mode 7 plane; the party stays on sprites. The screen is split: HDMA ch1
; writes BGMODE 1 for lines 0-39 (the top message window on BG3, rows 1-4: "Enemies
; appear!", art and action names such as Beam Sweep, target names), BGMODE 7
; for lines 40-151 and BGMODE 1 for 152-223, where the text layer shows the
; command and status windows as usual. While an arts/items list is up (top
; window rows 1-8, description rows 9-11) the top band grows to 96 lines (M7ModeList; BtM7Tick picks
; the table every frame from bt_mcur).
;  - VRAM words $0000-$3FFF (the BG1/BG2 tile area of a normal battle) hold
;    the plane: map in the low bytes, 8bpp chars in the high bytes. Plane row
;    0 is empty and char 0 is blank, so BG1 in the Mode 1 part (whose tile 0
;    is words $0000-$000F, and whose map is all zero because the enemy
;    pictures are empty placeholders) shows nothing.
;  - BG2 (the backdrop) is off; colour 0 keeps the backdrop's sky gradient
;    (HDMA ch2) behind the lens.
;  - Colours 17-31 are the glass (enemy palette 1, the Argus), 33-79 the three
;    shutters (palettes 2-4): the normal hit flash and death fade of an enemy
;    rewrite its palette, so the lens flashes when hit and a broken shutter
;    goes dark with no extra code.
;  - BtM7Tick runs in WaitFrame (keeps off t0-t7) and computes the matrix;
;    the NMI writes it (m7_a..m7_y). The CPU multiplier is used, never
;    M7A/M7B (writing those mid-frame would bend the picture).
; The turret: HDMA ch3 writes WH0-WH3 per line from M7TurretHdma (drawn in
; m7_argus.py: yoke arms, trunnion hubs, gallery, drum) and colour math halves
; the sky inside that window (backdrop only, so the glass covers its middle).
; BtTint's element tint replaces it while an art plays; a light art (Beam
; Sweep, Lens Flare) only lights the cone M7WedgeHdma from the lens to the
; party instead of whitening the whole screen.
; Motion: the lens rests, breathing, then makes one full eased turn every
; 512 frames (the turret engine indexing round), so at rest the shutters are
; always where their targets are. An enemy art punches the zoom in. When the
; lens itself dies it topples: spins faster and faster, shrinks and drops.
; ---------------------------------------------------------------------------
M7_SCREEN_X = 88             ; where the lens centre sits on screen
M7_SCREEN_Y = 97             ; below the 32-line message band (lens radius 62)
M7_INV_REST = 250            ; 1/zoom at rest (8.8): about 1.02x
M7_INV_WARDEN = 300          ; the Warden's face (flag 4), art r6: 0.85x, so it (and the Tick punch) clears Mira
M7_TURRET_MATH = $E0         ; CGADSUB: subtract, half, backdrop only
M7_RING_MATH   = $20         ; CGADSUB: add, backdrop only (the Warden's gold floor ring, flag 4)

; Called at the end of BtInit (screen off). Nothing unless formation flag 2.
BtM7Init:
 .ai16
 lda bt_bflags
 and #$0002
 bne +
 rts
+
 ; plane map (low bytes of words $0000-$3FFF): clear
 A8
 stz VMAIN               ; increment after the low byte
 A16
 stz VMADDL
 A8
 lda #$08                ; fixed source, one register
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 A16
 lda #ZeroByte & $FFFF
 sta A1T0L
 A8
 lda #^ZeroByte
 sta A1B0
 A16
 lda #16384
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 ; the picture's map rows: t0 x t1 tiles from plane word t7 (the lens: 16 x 16 at M7_PLANE_T0, M7_PLANE_T0;
 ; the Warden: the face with the works' wall round it, art r7)
 lda #$00                ; one register, incrementing source
 sta DMAP0
 A16
 jsr BtM7Pic             ; t0/t1/t7, t2-t6, ptr0: the picture (formation flag 4: the Warden's face)
 A8
 lda t3
 sta A1B0
 A16
 ldx #0
-
 lda t7
 sta VMADDL
 clc
 adc #128
 sta t7
 lda t2
 sta A1T0L
 clc
 adc t0
 sta t2
 lda t0
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 A16
 inx
 cpx t1
 bne -
 ; chars: high bytes from word 0
 A8
 lda #$80                ; increment after the high byte
 sta VMAIN
 lda #<VMDATAH
 sta BBAD0
 lda t5
 sta A1B0
 A16
 stz VMADDL
 lda t4
 sta A1T0L
 lda t6
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 A16
 ; colours 16-127
 jsr BtM7Pic             ; again: ptr0 is the colours (the DMA code above used t0-t6 only)
 lda #224
 sta t0
 lda #16
 jsl PaletteLoad
 ; display: Mode 7 above the windows, the backdrop layer off
 A8
 lda #$80                ; outside the 1024x1024 plane: transparent (the fallen lens drops out of sight)
 sta M7SEL
 lda #$07
 sta BGMODE
 lda #$15                ; BG1, BG3, OBJ
 sta tm_shadow
 lda #$00                ; HDMA ch1: BGMODE, one register written once
 sta $4310
 lda #<BGMODE
 sta $4311
 lda #^M7ModeTable
 sta $4314
 lda hdmaen_shadow
 ora #$02
 sta hdmaen_shadow
 ; HDMA ch3: the turret under the lens, a colour-window silhouette (WH0-WH3
 ; per line, M7TurretHdma) where colour math halves the sky; BtM7Tick swaps
 ; in the beam cone (M7WedgeHdma) while a light art tints the screen
 lda #$04                ; four registers WH0-WH3
 sta $4330
 lda #<WH0
 sta $4331
 lda #^M7TurretHdma
 sta $4334
 lda #$A0                ; colour window = W1 or W2 (WOBJLOG 0 = OR)
 sta WOBJSEL
 stz WOBJLOG
 lda bt_bflags
 and #$04
 beq +
 lda #$08                ; the clock's ring: W1 XOR W2 (outer ellipse minus inner)
 sta WOBJLOG
+
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 A16
 jsr BtM7Turret
 stz bd_on               ; no parallax rebuilds (ch1 is ours now)
 lda #M7ModeTable & $FFFF
 sta water_ptr
 lda bt_bflags            ; the Warden's face: ch2 (the backdrop's colour-0 sky) takes the heart's floor glow
 and #$0004
 beq @noglow
 lda #M7ClockGlowHdma & $FFFF
 sta water_cptr
 A8
 lda #^M7ClockGlowHdma
 sta $4324
 lda #$03                ; CGADD, CGDATA twice (sky format)
 sta $4320
 lda #<CGADD
 sta $4321
 lda hdmaen_shadow
 ora #$04
 sta hdmaen_shadow
 A16
@noglow:
 ; state
 stz m7_t
 stz m7_punch
 stz m7_fall
 lda #0
 sta.l M7_EYET
 lda #M7_CENTRE
 sta m7_x
 sta m7_y
 lda #M7_CENTRE - M7_SCREEN_X
 sta bg1_hofs
 lda #1
 sta m7_on
 jsl BtM7Tick
 rts

; The Mode 7 pictures: map (.dl), chars (.dl), chars size (.dw), colours 16-127 (.dl); 11 bytes each.
M7Pics:
 .dl M7ArgusMap, M7ArgusChr
 .dw M7ARGUS_TILES * 64
 .dl M7ArgusPal
 .dw 16, 16, M7_PLANE_T0 * 129           ; map width, rows, first plane word
 .dl M7ClockMap, M7ClockChr
 .dw M7CLOCK_TILES * 64
 .dl M7ClockPalDark      ; the stopped face: BtM7Wake turns it gold
 .dw M7CLOCK_MW, M7CLOCK_MH, (M7_PLANE_T0 - M7CLOCK_MU) * 128 + M7_PLANE_T0 - M7CLOCK_ML

; This battle's picture (the Argus, or the clock face for formation flag 4) from M7Pics (DBR is $80,
; so read it long): t2/t3 map address/bank, t4/t5 chars address/bank, t6 chars size, ptr0 colours,
; t0/t1 map width/rows, t7 its first plane word.
BtM7Pic:
 .ai16
 phx
 ldx #0
 lda bt_bflags
 and #$0004
 beq +
 ldx #17
+
 lda.l M7Pics+11,x
 sta t0
 lda.l M7Pics+13,x
 sta t1
 lda.l M7Pics+15,x
 sta t7
 lda.l M7Pics,x
 sta t2
 lda.l M7Pics+2,x
 and #$00FF
 sta t3
 lda.l M7Pics+3,x
 sta t4
 lda.l M7Pics+5,x
 and #$00FF
 sta t5
 lda.l M7Pics+6,x
 sta t6
 lda.l M7Pics+8,x
 sta ptr0
 lda.l M7Pics+10,x
 and #$00FF
 sta ptr0+2
 plx
 rts

; light_ptr = the picture's colour-window table: the Argus's turret, or nothing round the face.
BtM7Turret:
 .ai16
 lda bt_bflags
 and #$0004
 beq +
 lda #M7ClockRingHdma & $FFFF   ; the Warden: the gold ring round the face's foot (art r4, bank $EB)
 sta light_ptr
 A8
 lda #^M7ClockRingHdma
 sta $4334
 A16
 rts
+
 lda #M7TurretHdma & $FFFF
 sta light_ptr
 A8
 lda #^M7TurretHdma
 sta $4334
 A16
 rts

; The Warden's face wakes: from frame 16, colours 32-127 step from dark to gold (M7ClockSteps, 8 steps of
; 224 bytes, one every 4 frames). Slot 0's colours 16-31 are the enemy palette, lit from the start (the hands).
; Called from BtM7Tick inside WaitFrame: no t0-t7; X/Y are saved by the caller.
BtM7Wake:
 .ai16
 lda bt_bflags
 and #$0004
 beq @done
 lda m7_t
 sec
 sbc #2                  ; FX review r8 P1-3: grey for ~100 frames then a slow warm-up read as a palette
 bcc @done               ; not loaded; now it wakes as the fight opens, a step a frame, with a lurch
 cmp #8                  ; (Ch8 art r30: 8 steps over frames 16-48 still showed a navy dial warming after the
 bcs @done               ; fade-in, 2/3 read a palette pop: it warms while the screen fades in now)
 tay
 bne +
 lda #24
 sta m7_punch            ; the face lurches toward the party as it lights
+
 lda #0
-
 cpy #0
 beq +
 clc
 adc #224
 dey
 bra -
+
 tax                     ; X = step * 224
 ldy #0
 A8
-
 lda.l M7ClockSteps+32,x ; colours 32-127 (the step starts at colour 16)
 sta pal_buf+64,y
 inx
 iny
 cpy #192
 bne -
 lda #1
 sta pal_dirty
 A16
@done:
 rts

; HDMA ch1: BGMODE 7 on lines 0-7 (above the windows: row 0 is never drawn on), 1 (BG3 on top) on lines 8-39
; (the message window, rows 1-4), 7 on 40-151, 1 from 152 (the status window's top edge, bt_draw BTS_WROW).
; FX review r6 P1-1: lines 0-7 in Mode 1 showed a black strip over the Warden's wall; the Mode 1 bands are also
; only switched in once their window is drawn (MsgShow, BtDrawList), so no frame shows a black band.
M7ModeTable:
 .db $08, $07, $20, $09, $70, $07, $01, $09, $00
; no message window up (m7_top = 0): Mode 7 on lines 0-151
M7ModeFull:
 .db $40, $07, $58, $07, $01, $09, $00
; the same while a list is up: Mode 1 on lines 8-95, the list window (rows 1-8) and
; its description strip (rows 9-11; UI review r2 P2-7: Mode 7 hid it; full width in Mode 7, BtDrawList)
M7ModeList:
 .db $08, $07, $58, $09, $38, $07, $01, $09, $00
; the victory results panel (window rows 1-9): Mode 1 on lines 8-87
M7ModePanel:
 .db $08, $07, $50, $09, $40, $07, $01, $09, $00
; CGADSUB per line (ch7, indirect, FxInit) for each mode table: the Mode 7 stage reads cgadsub_shadow, the Mode 1
; window bands and the status window a zero, so a flash or tint no longer washes the windows (FX review r6;
; the Warden's stop tint used to be cut to the light cone, a black wedge from the eye)
M7MathTable:
 .db $08
 .dw cgadsub_hdma
 .db $20
 .dw ZeroByte & $FFFF
 .db $70
 .dw cgadsub_hdma
 .db $48
 .dw ZeroByte & $FFFF
 .db $00
M7MathFull:
 .db $40
 .dw cgadsub_hdma
 .db $58
 .dw cgadsub_hdma
 .db $48
 .dw ZeroByte & $FFFF
 .db $00
M7MathList:
 .db $08
 .dw cgadsub_hdma
 .db $58
 .dw ZeroByte & $FFFF
 .db $38
 .dw cgadsub_hdma
 .db $48
 .dw ZeroByte & $FFFF
 .db $00
M7MathPanel:
 .db $08
 .dw cgadsub_hdma
 .db $50
 .dw ZeroByte & $FFFF
 .db $40
 .dw cgadsub_hdma
 .db $48
 .dw ZeroByte & $FFFF
 .db $00

; An enemy announces an art: punch the zoom in (called from BtAnnounceArt). The Warden's face also winds
; up: a quick twist back before the lunge, so its attacks read as a pose and not a camera move (sprite r5).
BtM7Punch:
 .ai16
 lda m7_on
 beq +
 lda bt_cur
 cmp #SLOT_ENEMY*2
 bcc +
 lda #32
 sta m7_punch
 lda bt_bflags
 and #$0004
 beq +
  lda #$FFF2        ; ~20 degrees back, easing out over ~20 frames
 clc
 adc m7_fa
 sta m7_fa
  lda #$FFF6        ; and a little away (zoom out) as it draws back
 clc
 adc m7_fz
 sta m7_fz
 lda #2
 sta m7_fd
 lda #M7_EYEN              ; and its eye flares white-hot and fades (sprite review r6 P1: the eye's narrowing
 sta.l M7_EYET             ; went unseen by 3 of 3 readers); BtAnnounceArt holds the caption for it
+
 rts

; The Warden's eye flare (BtM7Punch): colours 26-28 (the iris and cracks, slot 0's palette 1) swell to
; white-hot over M7_EYEN frames and back, one smooth swell (no strobe). Called from BtM7Tick.
BtM7Eye:
 .ai16
 lda.l M7_EYET
 bne +
 rts
+
 dec a
 sta.l M7_EYET
 cmp #M7_EYEN / 2          ; step = min(t, N - t) / 3, at most 4
 bcc +
 eor #$FFFF
 sec
 adc #M7_EYEN
+
 ldx #0
-
 cmp #3
 bcc +
 sbc #3
 inx
 bra -
+
 txa
 cmp #5
 bcc +
 lda #4
+
 asl a
 pha                       ; (no t0-t7 here: inside WaitFrame)
 asl a
 clc
 adc 1,s
 tax                       ; step * 6
 pla
 lda.l M7EyeSteps,x
 sta pal_buf+52
 lda.l M7EyeSteps+2,x
 sta pal_buf+54
 lda.l M7EyeSteps+4,x
 sta pal_buf+56
 A8
 lda #1
 sta pal_dirty
 A16
 rts
M7EyeSteps:                 ; m7_clock.py EMBER_LIT toward white-hot, 5 steps (BGR555)
 .dw $046F, $0D5C, $371F
 .dw $08D3, $19DD, $475F
 .dw $0D37, $267E, $539F
 .dw $119B, $32FE, $63BF
 .dw $15FF, $3F7F, $73FF

; Enemy X took damage: the Warden's face is knocked back (zoom out) and twisted, alternating sides by hit,
; easing back in ~12 frames (sprite review r5 P1: it held one pose when hit). Keeps X.
BtM7Hurt:
 .ai16
 lda m7_on
 beq +
 lda bt_bflags
 and #$0004
 beq +
 lda #$FFEC
 clc
 adc m7_fz
 sta m7_fz
 lda bt_frame
 and #$0001
 beq ++
 lda #7
 bra +++
++
 lda #$FFF9
+++
 clc
 adc m7_fa
 sta m7_fa
 lda #1
 sta m7_fd
+
 rts

; Enemy X dies (called from BtKillEnemy): when the lens (slot 0) dies it
; topples, and takes the shutters on its ring down with it.
BtM7Kill:
 .ai16
 lda m7_on
 beq @done
 cpx #SLOT_ENEMY*2
 bne @done
 lda m7_fall
 bne @done
 lda #1
 sta m7_fall
 phx
 ldx #SLOT_ENEMY*2+2
-
 lda b_flags,x
 and #BF_ALIVE
 beq +
 lda b_flags,x
 and #~BF_ALIVE
 sta b_flags,x
 stz b_hp,x
 stz b_status,x
 lda #32
 sta b_fade,x
 stz b_flash,x
+
 inx
 inx
 cpx #NB*2
 bne -
 plx
@done:
 rts

; A += the Warden's smaller rest zoom (formation flag 4) over the Argus's (A16; flags clobbered).
BtM7Base:
 .a16
 pha
 lda bt_bflags
 and #$0004
 beq +
 pla
 clc
 adc #M7_INV_WARDEN - M7_INV_REST
 rts
+
 pla
 rts

; A /= 4 for the Warden (formation flag 4) (A16; flags clobbered).
BtM7Half:
 .a16
 pha
 lda bt_bflags
 and #$0004
 beq +
 pla
 lsr a
 lsr a
 rts
+
 pla
 rts

; One frame of motion: angle, zoom and centre -> m7_a..m7_d, bg1_vofs.
; Called from WaitFrame; keeps off t0-t7, saves X/Y.
BtM7Tick:
 php
 AI16
 phx
 phy
 lda #M7ModeTable & $FFFF ; the top band: 40 lines, 96 while a list is up
 ldy #M7MathTable & $FFFF
 ldx m7_top               ; art r9: no message up, so the plane runs from line 0 (no black band)
 bne +
 lda #M7ModeFull & $FFFF
 ldy #M7MathFull & $FFFF
+
 ldx bt_mcur
 cpx #$FFFE
 bne +
 lda #M7ModeList & $FFFF
 ldy #M7MathList & $FFFF
+
 cpx #$FFFD               ; the victory panel (BtVicPanel): 80 lines
 bne +
 lda #M7ModePanel & $FFFF
 ldy #M7MathPanel & $FFFF
+
 sta water_ptr
 sty $4372                ; ch7 (FxInit): its table follows the bands (A1T is read at the frame's start)
 A8
 lda #^M7MathTable
 sta $4374
 A16
 ; colour math: the turret (backdrop halved inside the window), unless an art
 ; tints the screen (BtTint): a light art shines in the beam cone, any other
 ; element tints the whole screen as in a normal battle
 A8
 lda cgadsub_shadow
 beq @turret
 cmp #M7_TURRET_MATH
 beq @turret
 cmp #M7_RING_MATH
 bne +
 lda bt_bflags
 and #$04
 bne @turret             ; the ring's own math, not an art's tint
 lda #M7_RING_MATH
+
 stz cgwsel_shadow
 stz coldata2_shadow     ; an art's tint is one channel (BtTint): drop the ring's green and blue
 stz coldata3_shadow
 lda bt_bflags
 and #$04
 beq @argus
 ; the Warden: a party Art's darkening is a plain half (colour - 0, halved). Subtracting the tint's red while
 ; COLDATA kept the ring's green and blue turned the gold face blood red, the look of its own attacks
 ; (FX review r9 P2-1); its own Arts keep theirs
 lda cgadsub_shadow
 bpl @mathdone           ; an add
 lda bt_cur
 cmp #SLOT_ENEMY*2
 bcs @mathdone
 lda cgadsub_shadow
 ora #$40
 sta cgadsub_shadow
 lda #$E0                ; COLDATA 0 in every channel
 sta coldata_shadow
 bra @mathdone           ; (no Argus beam cone: it cut the stop's darkening to a wedge; FX review r6)
@argus:
 lda bt_elem
 cmp #1                  ; light (ElemSfx order)
 bne @mathdone
 lda #$10                ; no math outside the window: the cone only
 sta cgwsel_shadow
 lda #^M7WedgeHdma
 sta $4334
 A16
 lda #M7WedgeHdma & $FFFF
 sta light_ptr
 bra @mathdone16
@turret:
 .a8
 lda #$10                ; math only inside the window
 sta cgwsel_shadow
 lda bt_bflags
 and #$04
 bne @ring
 lda #M7_TURRET_MATH
 sta cgadsub_shadow
 lda #$E3                ; minus (3,3,3), then halved
 sta coldata_shadow
 A16
 jsr BtM7Turret
 bra @mathdone16
@ring:
 .a8
 lda #M7_RING_MATH
 sta cgadsub_shadow
 lda #$20 | M7_RING_R    ; COLDATA red, green, blue: the ring's gold
 sta coldata_shadow
 lda #$40 | M7_RING_G
 sta coldata2_shadow
 lda #$80 | M7_RING_B
 sta coldata3_shadow
 A16
 jsr BtM7Turret
 bra @mathdone16
@mathdone:
 A16
@mathdone16:
 inc m7_t
 jsr BtM7Wake
 jsr BtM7Eye
 lda m7_t
 and #$01FF
 sta m7_s0               ; t
 ; resting zoom, breathing
 asl a
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a                   ; / 32: +-8
 clc
 adc #M7_INV_REST
 jsr BtM7Base
 sta m7_inv
 stz m7_ang
 ; turn: frames 384-511, eased 0..256: (256 - cos(u * pi / 128) * 256) / 2
 lda bt_bflags
 and #$0004
 bne @still              ; the Warden's face never turns (art r7: turned numerals jag, and the wall round it)
 lda m7_s0
 cmp #384
 bcc @still
 sec
 sbc #384
 clc
 adc #64
 and #$00FF
 asl a
 tax
 lda #256
 sec
 sbc.l M7Sin,x
 lsr a
 sta m7_ang
 lda #M7_INV_REST        ; no breathing while it turns
 jsr BtM7Base
 sta m7_inv
@still:
 ; punch: zoom in over 32 frames
 lda m7_punch
 beq @nopunch
 dec m7_punch
 asl a
 asl a
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 lsr a
 lsr a                   ; up to 64
 jsr BtM7Half            ; the Warden: up to 16 (art r6/r7: the Tick punch reached Mira)
 eor #$FFFF
 sec
 adc m7_inv
 sta m7_inv
@nopunch:
 ; an Art's jolt (FX op m7jolt): zoom in by m7_fz, turn by m7_fa, both easing to 0
 lda m7_fz
 beq @nofz
 eor #$FFFF
 sec
 adc m7_inv
 sta m7_inv
 lda m7_fz
 jsr @ease
 sta m7_fz
@nofz:
 lda m7_fa
 beq @nofa
 clc
 adc m7_ang
 sta m7_ang
 lda m7_fa
 jsr @ease
 sta m7_fa
@nofa:
 ; topple: spin up, shrink, drop
 lda #M7_CENTRE - M7_SCREEN_Y
 sta bg1_vofs
 lda m7_fall
 beq @matrix
 cmp #150                ; by then it is below the windows (the plane outside is transparent)
 bcs +
 inc m7_fall
+
 sta m7_s1               ; f
 ; angle += f * f / 32
 A8
 sta WRMPYA
 sta WRMPYB
 nop
 nop
 nop
 nop
 A16
 lda RDMPYL
 sta m7_s2               ; f * f
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 pha                      ; (the Warden's face, flag 4, FX op m7fall: no spin: the plane holds the whole room,
 lda bt_bflags            ; and a spin tilted it all, Ch8 art r39 P2; it shrinks and drops away instead)
 and #$0004
 bne +
 lda 1,s
 clc
 adc m7_ang
 sta m7_ang
+
 pla
 ; zoom out: inv += f * 2
 lda m7_s1
 asl a
 clc
 adc m7_inv
 sta m7_inv
 ; drop: vofs -= f * f / 128 + f * f / 256 (about f * f / 85)
 lda m7_s2
 xba
 and #$00FF
 sta m7_s3
 lda m7_s2
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 clc
 adc m7_s3
 eor #$FFFF
 sec
 adc bg1_vofs
 sta bg1_vofs
@matrix:
 ; A = D = cos * inv, B = sin * inv, C = -B
 lda m7_ang
 clc
 adc #64
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 jsr M7MulInv
 sta m7_a
 sta m7_d
 lda m7_ang
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 jsr M7MulInv
 sta m7_b
 eor #$FFFF
 inc a
 sta m7_c
 ply
 plx
 plp
 rtl
; A (signed) -> A - A / 2^(m7_fd+1) (rounded toward 0 at the end); m7_fd >= 8 holds it
@ease:
 ldx m7_fd
 cpx #8
 bcc +
 rts
+
 sta m7_s3
-
 cmp #$8000
 ror a
 dex
 bpl -
 cmp #0
 bne +
 lda #0
 rts
+
 eor #$FFFF
 sec
 adc m7_s3
 rts

; A = signed value (|A| <= 256) -> A = A * m7_inv / 256, signed.
M7MulInv:
 .ai16
 sta m7_s0
 bpl +
 eor #$FFFF
 inc a
+
 sta m7_s1               ; |a| = ah * 256 + al (ah 0 or 1)
 A8
 lda m7_s1
 sta WRMPYA
 lda m7_inv
 sta WRMPYB
 nop
 nop
 nop
 nop
 A16
 lda RDMPYL
 xba
 and #$00FF
 sta m7_s2               ; al * inv_lo / 256
 A8
 lda m7_s1
 sta WRMPYA
 lda m7_inv+1
 sta WRMPYB
 nop
 nop
 nop
 nop
 A16
 lda RDMPYL              ; al * inv_hi
 clc
 adc m7_s2
 sta m7_s2
 lda m7_s1+1
 and #$00FF
 beq +
 lda m7_inv              ; ah = 1: + inv
 clc
 adc m7_s2
 sta m7_s2
+
 lda m7_s0
 bpl +
 lda m7_s2
 eor #$FFFF
 inc a
 rts
+
 lda m7_s2
 rts
