; ---------------------------------------------------------------------------
; The Codex's sea chart (stage sub-op 18 `chart`; docs/ARCHITECTURE.md "Field
; hardware effects"). While the Clockwright Codex is read aloud, the screen
; becomes the book's chart of the Lantern Sea on the Mode 7 plane, slowly
; turning and closing in, while the dialogue box keeps working under it:
;  - HDMA ch5 writes BGMODE per line (ChartModeTbl): Mode 1 on lines 0-15 and
;    from line 148 (the text band), Mode 7 between. ch7 writes TM (ChartTmTbl):
;    nothing on the top band, BG1 + sprites in the chart, the text layer only
;    below. The window gradient (ch4) stays on for the box.
;  - The plane (tools/art/hwchart.py, bank $DF): a 512x512 chart in chars
;    1-255 and colours 32-127, so BG3's colours 0-31 still draw the text.
;  - Sprites (OBJ palette 7, tiles CHART_TILE+): the five towers, the Clock
;    under Brindle and the chain of keepers' lamps between them, placed from
;    plane to screen with the inverse of the matrix every frame.
;  - ChartTick runs from WaitFrame (keeps off t0-t7): camera, matrix, sprites
;    (written straight into the OAM shadow over whatever the field drew).
;    vista_on is held so the NMI writes the matrix and the field's other
;    per-frame light code stays out; AnimTick skips while hw_chart is set.
; Commands: 1 in (fade, load, fade in: the Clock shows), 2 towers (light one by
; one), 3 chain (the lamps light from each tower toward the Clock), 4 dark (they
; go out, the Clock turns red, the chart darkens and the camera closes on it),
; 0 out (back to the field through the vista's VistaLeave).
; ---------------------------------------------------------------------------
CHART_TILE = 448         ; OBJ tiles 448-459 (row 0) and 464-471 (row 1)
CHART_CY = 74            ; the chart band's centre line on screen
CHART_ATTR = $30 | (7 << 1) | 1   ; priority 3, palette 7, second name table (tile 256+)

StChart:
 .ai16
 jsl ScrFetchL
 cmp #0
 bne +
 jmp ChartOut
+
 cmp #1
 bne +
 jmp ChartIn
+
 sta ch_ph
 stz ch_pt
 lda ch_x
 sta ch_x0
 lda ch_y
 sta ch_y0
 lda ch_s
 sta ch_s0
 lda ch_ph
 cmp #4
 bne +
 lda.l ChartPts+20       ; dark: close in on the Clock
 sta ch_x1
 lda.l ChartPts+22
 sta ch_y1
 lda #$0110
 sta ch_s1
+
 rts

ChartReset:
 php
 AI16
 stz hw_chart
 plp
 rtl

; ---------------------------------------------------------------------------
ChartIn:
 .ai16
 jsl FadeOut
 jsl HwPause
 lda st_lb_on            ; a field beam comes back after (VistaLeave)
 sta vs_sv_on
 lda st_lb_ox
 sta vs_sv_ox
 lda st_lb_oy
 sta vs_sv_oy
 lda st_lb_spd
 sta vs_sv_spd
 stz st_lb_on
 A8
 lda #$80
 sta inidisp_shadow
 stz hdmaen_shadow
 A16
 jsl WaitFrame
 A8
 lda #$80
 sta INIDISP
 stz HDMAEN
 ; plane map: clear the low bytes of all 16384 words, then the chart's 64 rows
 stz VMAIN
 A16
 stz VMADDL
 A8
 lda #$08                ; fixed source
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 lda #^ChartZero
 sta A1B0
 A16
 lda #ChartZero & $FFFF
 sta A1T0L
 lda #16384
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 stz DMAP0
 A16
 ldx #0
-
 txa
 xba
 lsr a                   ; row * 128
 sta VMADDL
 txa
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a                   ; row * 64
 clc
 adc #ChartMap & $FFFF
 sta A1T0L
 lda #64
 sta DAS0L
 A8
 lda #^ChartMap
 sta A1B0
 lda #$01
 sta MDMAEN
 A16
 inx
 cpx #64
 bne -
 ; chars: high bytes from word 0
 A8
 lda #$80
 sta VMAIN
 A16
 stz VMADDL
 A8
 lda #<VMDATAH
 sta BBAD0
 lda #^ChartChr
 sta A1B0
 A16
 lda #ChartChr & $FFFF
 sta A1T0L
 lda #16384
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 ; sprite tiles: two rows of the OBJ sheet
 lda #$01
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 lda #^ChartObj0
 sta A1B0
 A16
 lda #VRAM_OBJ_TILES + CHART_TILE * 16
 sta VMADDL
 lda #ChartObj0 & $FFFF
 sta A1T0L
 lda #CHART_OBJ_ROW0 * 32
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 A16
 lda #VRAM_OBJ_TILES + (CHART_TILE + 16) * 16
 sta VMADDL
 lda #ChartObj1 & $FFFF
 sta A1T0L
 lda #CHART_OBJ_ROW1 * 32
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 A16
 ; colours: the chart at 32+, its sprites in OBJ palette 7, colour 0 the page's dark
 ldx #0
-
 lda.l ChartPal,x
 sta pal_buf+64,x
 inx
 inx
 cpx #CHART_NCOL * 2
 bne -
 ldx #0
-
 lda.l ChartObjPal,x
 sta pal_buf+480,x
 inx
 inx
 cpx #32
 bne -
 lda #(3 << 10) | (5 << 5) | 7
 sta pal_buf
 A8
 lda #1
 sta pal_dirty
 ; display
 lda #$80                ; off the plane: transparent
 sta M7SEL
 lda #$07
 sta BGMODE
 stz W12SEL
 stz W34SEL
 stz WOBJSEL
 stz mosaic_shadow
 lda #$11
 sta tm_shadow
 stz ts_shadow
 stz tmw_shadow
 stz cgwsel_shadow
 stz cgadsub_shadow
 lda #$00                ; ch5: BGMODE once
 sta $4350
 lda #<BGMODE
 sta $4351
 lda #^ChartModeTbl
 sta $4354
 stz $4370               ; ch7: TM once
 lda #<TM
 sta $4371
 lda #^ChartTmTbl
 sta $4374
 A16
 lda #ChartModeTbl & $FFFF
 sta $4352
 lda #ChartTmTbl & $FFFF
 sta $4372
 ; state: the whole chart, square, then closing in a little as it turns
 lda #1
 sta hw_chart
 sta vista_on
 sta ch_ph
 stz ch_t
 stz ch_pt
 lda #256
 sta ch_x
 sta ch_x0
 sta ch_x1
 sta ch_y
 sta ch_y0
 sta ch_y1
 lda #$0290
 sta ch_s
 sta ch_s0
 lda #$0230
 sta ch_s1
 jsl ChartTick
 A8
 lda #$B0                ; ch4 (the box's gradient), ch5, ch7
 sta hdmaen_shadow
 stz inidisp_shadow
 A16
 jsl FadeIn
 rts

ChartOut:
 .ai16
 lda hw_chart
 bne +
 rts
+
 jsl FadeOut
 stz hw_chart
 stz pal_buf             ; colour 0 black again
 A8
 stz cgadsub_shadow
 stz cgwsel_shadow
 A16
 jmp VistaLeave          ; (stage.asm: the field back, then FadeIn)

; ---------------------------------------------------------------------------
; Every frame from WaitFrame while hw_chart.
ChartTick:
 php
 AI16
 phx
 phy
 inc ch_t
 inc ch_pt
 ; camera: ease from (x0, y0, s0) to (x1, y1, s1) over 128 frames of this phase
 lda ch_pt
 asl a
 cmp #255
 bcc +
 lda #255
+
 tax
 lda.l ChartEase,x
 and #$00FF
 sta hw_a                ; f 0-255
 lda ch_x1
 sec
 sbc ch_x0
 ldy hw_a
 jsr WorldSMul
 clc
 adc ch_x0
 sta ch_x
 lda ch_y1
 sec
 sbc ch_y0
 ldy hw_a
 jsr WorldSMul
 clc
 adc ch_y0
 sta ch_y
 lda ch_s1
 sec
 sbc ch_s0
 ldy hw_a
 jsr WorldSMul
 clc
 adc ch_s0
 sta ch_s
 ; turn: a unit every 32 frames from -20
 lda ch_t
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 sec
 sbc #20
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 sta hw_b                ; sin
 txa
 clc
 adc #128                ; + 64 units: cos
 and #$01FF
 tax
 lda.l M7Sin,x
 sta hw_d                ; cos
 ; matrix: a = d = s cos, b = s sin, c = -s sin
 lda ch_s
 ldy hw_d
 jsr WorldSMul
 sta m7_a
 sta m7_d
 lda ch_s
 ldy hw_b
 jsr WorldSMul
 sta m7_b
 eor #$FFFF
 inc a
 sta m7_c
 lda ch_x
 sta m7_x
 sec
 sbc #128
 sta bg1_hofs
 lda ch_y
 sta m7_y
 sec
 sbc #CHART_CY
 sta bg1_vofs
 ; 1 / s (8.8) = 16384 / (s / 4)
 lda #16384
 sta WRDIVL
 lda ch_s
 lsr a
 lsr a
 A8
 sta WRDIVB
 A16
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda RDDIVL
 sta hw_e                ; inv
 ; the dark phase: the chart dims to a dried-blood brown
 lda ch_ph
 cmp #4
 bne +
 jsr ChartDim
+
 ; sprites: clear the OAM shadow, then ours
 ldx #0
 A8
 lda #$F0
-
 sta $0201,x             ; y off screen
 inx
 inx
 inx
 inx
 cpx #512
 bne -
 A16
 ldx #0
 lda #0
-
 sta $0400,x
 inx
 inx
 cpx #32
 bne -
 stz hw_k                ; OAM slot * 4
 ; the chain: 5 lamps on each tower's line to the Clock
 lda ch_ph
 cmp #3
 bcc @towers
 stz hw_n                ; tower
@chain:
 lda #1
 sta hw_l                ; lamp 1..5
@lamp:
 ; position: tower + (clock - tower) * lamp / 6
 lda hw_n
 asl a
 asl a
 tax
 lda.l ChartPts+20
 sec
 sbc.l ChartPts,x
 jsr @frac
 clc
 adc.l ChartPts,x
 sta hw_w                ; plane x
 lda.l ChartPts+22
 sec
 sbc.l ChartPts+2,x
 jsr @frac
 clc
 adc.l ChartPts+2,x
 sta hw_y                ; plane y
 ; lit? chain: from the tower out, a lamp every 10 frames (towers 6 frames apart);
 ; dark: they go out from the Clock back, 6 frames apart
 lda hw_l
 asl a
 asl a
 asl a
 clc
 adc hw_l
 adc hw_l                ; lamp * 10
 sta hw_a
 lda hw_n
 asl a
 clc
 adc hw_n
 asl a                   ; tower * 6
 clc
 adc hw_a
 sta hw_a
 ldy #CHART_TILE + 10    ; dim
 lda ch_ph
 cmp #4
 beq +
 lda ch_pt
 cmp hw_a
 bcc ++
 ldy #CHART_TILE + 8     ; lit
 bra ++
+
 lda #6                  ; dark: lamp k goes out at (6 - lamp) * 6 + tower * 3
 sec
 sbc hw_l
 asl a
 sta hw_a
 asl a
 clc
 adc hw_a
 sta hw_a
 lda hw_n
 asl a
 clc
 adc hw_n
 clc
 adc hw_a
 cmp ch_pt
 bcc ++
 ldy #CHART_TILE + 8
++
 sty hw_cb
 lda #4                  ; an 8x8 dot in a 16x16 sprite: centre at (4, 4)
 sta hw_lv
 jsr ChartSprite
 inc hw_l
 lda hw_l
 cmp #6
 bcc @lamp
 inc hw_n
 lda hw_n
 cmp #5
 bcs @towers
 jmp @chain
@towers:
 stz hw_n
-
 lda hw_n
 asl a
 asl a
 tax
 lda.l ChartPts,x
 sta hw_w
 lda.l ChartPts+2,x
 sta hw_y
 ; lit from phase 2 (one every 20 frames), out in phase 4 (one every 12, from 40)
 ldy #CHART_TILE + 2     ; dark
 lda ch_ph
 cmp #2
 bcc @put
 cmp #4
 beq +
 cmp #3
 beq @lit
 lda hw_n
 asl a
 asl a
 sta hw_a
 asl a
 asl a
 clc
 adc hw_a                ; * 20
 cmp ch_pt
 bcs @put
 bra @lit
+
 lda hw_n
 asl a
 asl a
 sta hw_a
 asl a
 clc
 adc hw_a                ; * 12
 adc #40
 cmp ch_pt
 bcc @put
@lit:
 ldy #CHART_TILE
@put:
 sty hw_cb
 lda #8
 sta hw_lv
 jsr ChartSprite
 inc hw_n
 lda hw_n
 cmp #5
 bcc -
 ; the Clock: gold, red in the dark phase (from 70 frames, pulsing)
 lda.l ChartPts+20
 sta hw_w
 lda.l ChartPts+22
 sta hw_y
 ldy #CHART_TILE + 4
 lda ch_ph
 cmp #4
 bne +
 lda ch_pt
 cmp #70
 bcc +
 and #$0010
 beq +
 ldy #CHART_TILE + 6
+
 sty hw_cb
 lda #8
 sta hw_lv
 jsr ChartSprite
 ply
 plx
 plp
 rtl
@frac:                   ; A = signed span -> span * hw_l / 6
 phx
 ldx hw_l
 pha
 lda.l LampFrac,x
 and #$00FF
 tay
 pla
 jsr WorldSMul
 plx
 rts
LampFrac:
 .db 0, 43, 85, 128, 171, 213

; Plane point (hw_w, hw_y) -> a 16x16 sprite there (tile hw_cb, centre offset hw_lv).
ChartSprite:
 .ai16
 lda hw_k
 cmp #128 * 4
 bcc +
 rts
+
 ; d = P - centre; screen = (R^T d) / s + (128, CHART_CY)
 lda hw_w
 sec
 sbc ch_x
 sta hw_a                ; dx
 lda hw_y
 sec
 sbc ch_y
 pha                     ; dy
 lda hw_a
 ldy hw_d                ; cos
 jsr WorldSMul
 sta hw_o5
 lda 1,s
 ldy hw_b                ; sin
 jsr WorldSMul
 eor #$FFFF
 inc a
 clc
 adc hw_o5               ; cos dx - sin dy
 ldy hw_e
 jsr WorldSMul
 clc
 adc #128
 sec
 sbc hw_lv
 sta hw_o5               ; screen x
 lda hw_a
 ldy hw_b
 jsr WorldSMul
 sta hw_o6
 pla
 ldy hw_d
 jsr WorldSMul
 clc
 adc hw_o6               ; sin dx + cos dy
 ldy hw_e
 jsr WorldSMul
 clc
 adc #CHART_CY
 sec
 sbc hw_lv
 sta hw_o6               ; screen y
 ; on the chart band only
 cmp #$FFF8              ; (-8 .. -1: wraps onto the top lines)
 bcs @yok
 cmp #148 - 12
 bcs @no
@yok:
 lda hw_o5
 cmp #$FFF1
 bcs +
 cmp #256
 bcs @no
+
 ldx hw_k
 A8
 lda hw_o5
 sta $0200,x
 lda hw_o6
 sta $0201,x
 lda hw_cb
 sta $0202,x
 lda #CHART_ATTR
 sta $0203,x
 A16
 lda hw_o5               ; x bit 8 for a sprite off the left edge
 bpl +
 lda hw_k
 lsr a
 lsr a
 tay                     ; slot
 lsr a
 lsr a
 tax                     ; high-table byte
 tya
 and #3
 asl a
 tay
 lda #1
-
 dey
 bmi ++
 asl a
 bra -
++
 A8
 ora $0400,x
 sta $0400,x
 A16
+
 lda hw_k
 clc
 adc #4
 sta hw_k
@no:
 rts

; The dark phase: subtract a cold green-blue from the chart (it goes the
; brown of old blood), coming in over 64 frames.
ChartDim:
 .ai16
 lda ch_pt
 lsr a
 lsr a
 lsr a                   ; 0 .. 8 over 64 frames
 cmp #9
 bcc +
 lda #8
+
 sta hw_a
 A8
 stz cgwsel_shadow
 lda #$81                ; subtract: BG1 (and none of the text band's BG3)
 sta cgadsub_shadow
 lda hw_a
 lsr a
 ora #$20                ; red: a little
 sta coldata_shadow
 lda hw_a
 ora #$40
 sta coldata2_shadow     ; green
 lda hw_a
 ora #$80
 sta coldata3_shadow     ; blue
 A16
 rts

; HDMA tables (ch5 BGMODE, ch7 TM): lines 0-147 Mode 7, from 148 Mode 1 (the text band)
ChartModeTbl:
 .db 127, $07, 21, $07, 1, $09, 0
ChartTmTbl:
 .db 127, $11, 21, $11, 1, $04, 0
ChartZero:
 .db 0
