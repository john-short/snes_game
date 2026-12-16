; ---------------------------------------------------------------------------
; Field hardware effects (bank $86, stage sub-ops 13-18; docs/ARCHITECTURE.md
; "Field hardware effects"). They run on the HDMA channels the field leaves
; free (5, 6, 7; channel 1 for the swell when no flood or beam has it):
;
;  13 glow X Y R KIND   a lamp's halo: colour window 1 is a circle (ch5, WH0/WH1
;                       per line) and colour math ADDS a colour that ch6 writes
;                       per line (COLDATA twice: red+green, then blue), brightest
;                       on the centre row. It breathes (radius +-2, level).
;                       X, Y in 4-px units (map px / 4). KIND 1 warm, 2 cold blue,
;                       3 dies (shrinks to nothing), 0 off.
;  14 swell ROW AMP     the sea heaves: below map row ROW (4-px units) BG2 (the
;                       ground layer: the sea) is shifted per line (ch1, BG2HOFS),
;                       the swell growing from 0 at ROW to AMP px 64 lines on.
;                       Upper-layer pieces (cliff lips, rocks on BG1) stay put.
;  15 letterbox H       cinema bars H px tall top and bottom: ch7 writes TM per
;                       line (BG3 + nothing else in the bars), so the text box
;                       still shows over them. They slide in and out. 0 = off.
;  16 aurora ON         curtains of polar light drift over the scene: windows 1
;                       and 2 are two ribbons (ch5, WH0-WH3 every 2 lines) and
;                       ch6 colours them green with violet hems. The map flag
;                       'aurora' (1024) turns it on with the map.
;  17 memory ON         the flashback filter: the scene blurs into small mosaic
;                       blocks (up to 4 px), turns sepia (stage tint 1) and
;                       comes back into focus; 0 the reverse. ~0.5 s.
;                       2 (`memory void`): the same, and at the blur's peak the
;                       map's layers go (TM = BG3 + OBJ): the memory's people
;                       stand in a sepia void, for a memory of another place
;                       (cutscene review r12: the statue hall under narration
;                       of a lamp room, Hob on a plinth). `memory off` brings
;                       the map back.
;  18 chart CMD         the Codex's sea chart (Mode 7, hwchart.asm).
;
; Rules: glow and aurora need the map's colour math free (not dark, night,
; clouds, shaft, beam, fog, caustic, a tint, a white-out or the searchlight);
; when it isn't they simply don't show. Glow wins over aurora. Every effect is
; re-applied by LightRestore (HwRestore at its tail), paused by HwPause before
; a battle, a menu, a script flash or a fade to white, and cleared on a new
; map (HwReset from StageReset) except the map flag's aurora.
; HwBuild (WaitFrame, while hw_live) rebuilds the double-buffered tables at
; HW_T5 / HW_T6 / HW_T7 / HW_T1 (WRAM $7E8000-$8FFF: battle FX RAM, free in
; the field); the NMI points the channels at the fresh ones (hw_p5/6/7,
; water_ptr for ch1).
; ---------------------------------------------------------------------------
HW_T5 = $7E8000          ; ch5 windows: two buffers of $400
HW_T6 = $7E8800          ; ch6 COLDATA: two buffers of $200
HW_T7 = $7E8C00          ; ch7 TM: two buffers of $20
HW_T1 = $7E8D00          ; ch1 BG2HOFS: two buffers of $200
HW_MAPCM = 4 | 8 | 16 | 32 | 64 | 128 | 512   ; map flags whose light uses colour math
GLOW_RMAX = 63           ; GlowW / GlowL rows (tools/art/hwfx.py)
SWELL_AMAX = 6           ; SwellTab rows - 1

; colours at full level (0-31): red+green together, blue
GlowRG: .db 0, 16, 7, 16
GlowB:  .db 0,  2, 18, 2

; ---------------------------------------------------------------------------
StGlow:
 .ai16
 jsl ScrFetchL
 asl a
 asl a
 sta hw_gx
 jsl ScrFetchL
 asl a
 asl a
 sta hw_gy
 jsl ScrFetchL
 cmp #GLOW_RMAX - 2
 bcc +
 lda #GLOW_RMAX - 2
+
 sta hw_gr
 jsl ScrFetchL
 cmp #3
 bne +
 lda hw_glow             ; dying: from the radius it has now
 beq @off
 lda #3
 sta hw_glow
 lda hw_gr
 xba                     ; (8.8)
 sta hw_gcur
 rts
+
 sta hw_glow
 bra @apply
@off:
 stz hw_glow
@apply:
 jsl LightRestore
 rts

StSwell:
 .ai16
 jsl ScrFetchL
 asl a
 asl a
 sta hw_stop
 jsl ScrFetchL
 cmp #SWELL_AMAX + 1
 bcc +
 lda #SWELL_AMAX
+
 sta hw_swell
 jsl LightRestore
 rts

StLetterbox:
 .ai16
 jsl ScrFetchL
 and #$00FE              ; (even: the bars move 2 px a frame)
 cmp #64
 bcc +
 lda #64
+
 sta hw_lb
 jsl LightRestore
 rts

StAurora:
 .ai16
 jsl ScrFetchL
 sta hw_aur
 jsl LightRestore
 rts

; The flashback filter: mosaic up, the tint changes, mosaic down.
MEM_MOS = 1              ; one past the largest mosaic size used: 1 = no mosaic, a straight cut to the tint (r7: 6 px
                         ; blocks read as garbage; r20: 4 px blocks still did, 3/3 readers)
StMemory:
 .ai16
 jsl ScrFetchL
 sta st_t0
 lda #1
 sta st_t1               ; step +1: in
 jsr @ramp
 lda st_t0
 cmp #2
 bne @nov
 lda hw_void             ; void: the map's layers off (once), TM kept for `memory off`
 bmi @nov
 lda tmw_shadow          ; TMW too: on a dark map the lantern's window masks sprites outside its circle,
 and #$001F              ; and the memory's people stood outside it
 xba
 sta hw_void
 lda tm_shadow
 and #$00FF
 ora hw_void
 ora #$8000
 sta hw_void
 A8
 lda #$14                ; BG3 (the box) + OBJ
 sta tm_shadow
 stz tmw_shadow
 A16
@nov:
 lda st_t0
 bne +
 lda hw_void             ; off: the map comes back under the blur
 bpl +
 A8
 sta tm_shadow
 xba
 and #$1F
 sta tmw_shadow
 A16
 stz hw_void
 lda st_t0
+
 beq +
 lda #1
+
 sta st_tint             ; 1 sepia, or none
 jsl LightRestore
 lda #$FFFF
 sta st_t1               ; step -1: out
 jsr @ramp
 A8
 stz mosaic_shadow
 A16
 rts
@ramp:                   ; mosaic 1..3 (st_t1 = 1) or 3..0 (st_t1 = -1), three frames a step. Capped at 4 px
                         ; blocks: 16 px blocks read as garbage tiles (cutscene review r6)
 lda st_t1
 bmi +
 lda #0
 bra ++
+
 lda #MEM_MOS
++
 sta st_t2
-
 lda st_t2
 clc
 adc st_t1
 sta st_t2
 cmp #MEM_MOS
 bcs @done
 asl a
 asl a
 asl a
 asl a
 ora #$0003              ; BG1 BG2 (not the text)
 A8
 sta mosaic_shadow
 A16
 jsl ScriptFrame
 jsl ScriptFrame
 jsl ScriptFrame
 lda st_t2
 beq @done
 bra -
@done:
 rts

; ---------------------------------------------------------------------------
; New map: nothing carries over (the map flag's aurora comes back in HwRestore).
HwReset:
 php
 AI16
 stz hw_glow
 stz hw_swell
 stz hw_lb
 stz hw_lbh
 stz hw_aur
 stz hw_void
 stz hw_live
 stz hw_en
 stz hw_mode
 jsl ChartReset
 plp
 rtl

; Before a battle, a menu, a script flash, a fade to white or the vista:
; our channels off until the next LightRestore.
HwPause:
 php
 AI16
 ; the clock tick (clockfx JoltTick) runs HDMA ch7 into INIDISP: left on, it turns the
 ; display back on every line while a battle or menu uploads under forced blank, and
 ; those VRAM writes are lost (ch8-art-r5: the Regulator fight kept the field's tiles)
 lda clk_jt
 beq +
 stz clk_jt
 A8
 lda hdmaen_shadow
 and #$7F
 sta hdmaen_shadow
 A16
+
 lda hw_live
 beq @done
 stz hw_live
 A8
 lda hw_en
 eor #$FF
 and hdmaen_shadow
 sta hdmaen_shadow
 A16
@done:
 plp
 rtl

; LightRestore's tail: switch our channels on for what's set.
HwRestore:
 php
 AI16
 jsl HwPause
 stz hw_en
 stz hw_mode
 lda vista_on
 ora world_on
 ora hw_chart
 beq +
 jmp @done
+
 ; colour math free?
 lda map_flags
 and #HW_MAPCM
 ora fog_lv
 ora st_tint
 ora st_white
 ora st_lb_on
 ora beam_on
 ora st_sky
 bne @nocm
 lda hw_glow
 beq +
 lda #1                  ; glow: ch5 window 1, ch6 colour
 sta hw_mode
 bra @cm
+
 lda map_flags
 and #1024               ; map flag 'aurora'
 ora hw_aur
 beq @nocm
 lda #2
 sta hw_mode
@cm:
 A8
 lda #$01                ; ch5: two registers (WH0 WH1) once a line
 ldx hw_mode
 cpx #2
 bne +
 lda #$04                ; aurora: four (WH0-WH3)
+
 sta $4350
 lda #<WH0
 sta $4351
 lda #$7E
 sta $4354
 sta $4364
 lda #$02                ; ch6: one register (COLDATA) twice
 sta $4360
 lda #<COLDATA
 sta $4361
 lda #$60
 sta hw_en
 A16
 jsr HwCmRegs
@nocm:
 ; the swell: ch1, when no flood, beam or searchlight has it
 lda hw_swell
 beq +
 lda water_on
 ora st_lb_on
 ora beam_on
 bne +
 A8
 lda #$02                ; ch1: BG2HOFS twice
 sta $4310
 lda #<BG2HOFS
 sta $4311
 lda #$7E
 sta $4314
 lda hw_en
 ora #$02
 sta hw_en
 A16
+
 lda hw_lb
 ora hw_lbh
 beq +
 A8
 stz $4370               ; ch7: TM once
 lda #<TM
 sta $4371
 lda #$7E
 sta $4374
 lda hw_en
 ora #$80
 sta hw_en
 A16
+
 lda hw_en
 beq @done
 lda #1
 sta hw_live
 sta hw_afull            ; (aurora: the whole table at once)
 jsl HwBuild             ; tables for the first frame
 A8
 lda hw_en
 ora hdmaen_shadow
 sta hdmaen_shadow
 A16
@done:
 plp
 rtl

; Colour math for glow / aurora: add inside the colour window only; the
; colour itself comes per line from ch6. (Also from StormTick after a flash.)
HwCmRegs:
 .ai16
 A8
 lda #$10                ; math only inside the colour window
 sta cgwsel_shadow
 lda #$13                ; add: BG1 BG2 OBJ (not the backdrop: letterbox bars stay black)
 sta cgadsub_shadow
 lda #$E0
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 lda #$20                ; colour window = window 1 ...
 ldx hw_mode
 cpx #2
 bne +
 lda #$A0                ; ... or windows 1 and 2 (OR)
+
 sta WOBJSEL
 stz WOBJLOG
 stz W12SEL
 A16
 rts

HwCmRegsL:
 php
 AI16
 lda hw_live
 beq +
 lda hw_mode
 beq +
 jsr HwCmRegs
 A8
 lda hdmaen_shadow
 ora #$60
 sta hdmaen_shadow
 A16
+
 plp
 rtl

; ---------------------------------------------------------------------------
; Every frame from WaitFrame while hw_live (keeps off t0-t7).
HwBuild:
 php
 AI16
 phx
 phy
 lda vista_on
 ora world_on
 beq +
 jmp @out
+
 inc hw_t
 lda hw_buf
 eor #1
 sta hw_buf
 lda hw_mode
 cmp #1
 bne +
 jsr GlowBuild
 bra ++
+
 cmp #2
 bne ++
 jsr AurBuild
++
 lda hw_en
 and #$0002
 beq +
 jsr SwellBuild
+
 lda hw_en
 and #$0080
 beq +
 jsr LbBuild
+
@out:
 ply
 plx
 plp
 rtl

; ---- table writing helpers: X = write offset in the table, hw_tb = table base bank-$7E offset
; blank runs: hw_n lines of the same value (ch5: $FF,$00 = empty window; ch6: $E0,$E0)

; ---------------------------------------------------------------------------
; The glow: hw_cx, hw_cy (screen), radius hw_r; ch5 and ch6 tables together.
GlowBuild:
 .ai16
 lda hw_glow
 cmp #3
 bne @live
 lda hw_gcur             ; dying: shrink 0.75 px a frame
 sec
 sbc #$00C0
 bcs +
 lda #0
+
 sta hw_gcur
 xba
 and #$00FF
 bne +
 ; gone: the light off
 stz hw_glow
 stz hw_mode
 A8
 lda hdmaen_shadow
 and #$9F
 sta hdmaen_shadow
 lda hw_en
 and #$9F
 sta hw_en
 stz cgadsub_shadow
 stz cgwsel_shadow
 A16
 rts
+
 sta hw_r
 lda #16
 sta hw_lv
 bra @centre
@live:
 lda hw_t                ; radius +-2 with the breath
 asl a
 clc
 adc hw_t
 and #$00FF
 tax
 lda.l HwSin,x
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a                   ; / 64: -2 .. 1
 clc
 adc hw_gr
 bpl +
 lda #0
+
 sta hw_r
 lda hw_t                ; level 12-16 with it
 asl a
 asl a
 clc
 adc #64
 and #$00FF
 tax
 lda.l HwSin,x
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 clc
 adc #13                 ; 9 .. 16
 cmp #17
 bcc +
 lda #16
+
 sta hw_lv
@centre:
 ; the colours at this level
 lda hw_glow
 cmp #3
 bne +
 lda hw_gkind
 bra ++
+
 sta hw_gkind
++
 tax
 lda.l GlowRG,x
 and #$00FF
 jsr @scale
 sta hw_crg
 lda.l GlowB,x
 and #$00FF
 jsr @scale
 sta hw_cb
 ; centre on screen
 lda hw_gx
 sec
 sbc bg1_hofs
 sta hw_cx
 lda hw_gy
 sec
 sbc bg1_vofs
 dec a
 sta hw_cy
 ; table buffers
 lda hw_buf
 xba
 asl a
 asl a                   ; 0 / $400
 sta hw_o5
 lsr a
 sta hw_o6               ; 0 / $200
 clc
 adc #HW_T6 & $FFFF
 sta hw_p6
 lda hw_o5
 clc
 adc #HW_T5 & $FFFF
 sta hw_p5
 ldx hw_o5
 ldy hw_o6
 ; lines above the circle
 lda hw_cy
 sec
 sbc hw_r
 sta hw_y                ; first circle line (may be < 0 or >= 224)
 bmi @circ
 cmp #224
 bcc +
 lda #224
+
 jsr GlowBlank
@circ:
 ; circle lines: from max(0, top) to min(223, cy + r)
 lda hw_y
 bpl +
 lda #0
+
 sta hw_l                ; first line
 lda hw_cy
 clc
 adc hw_r
 bmi @tail               ; all above the screen
 cmp #224
 bcc +
 lda #223
+
 sec
 sbc hw_l
 bmi @tail
 inc a
 sta hw_n                ; lines in the circle (<= 127)
 A8
 ora #$80                ; repeat mode: one value set a line
 sta.l HW_T5,x
 phx
 tyx
 sta.l HW_T6,x
 plx
 A16
 inx
 iny
-
 lda hw_l                ; dy = |line - cy|
 sec
 sbc hw_cy
 bpl +
 eor #$FFFF
 inc a
+
 sta hw_d
 phx
 lda hw_r
 asl a
 tax
 lda.l GlowOff,x
 clc
 adc hw_d
 tax
 lda.l GlowW,x
 and #$00FF
 sta hw_w
 lda.l GlowL,x
 and #$00FF
 sta hw_e                ; the level on this row (0-16)
 plx
 ; window: [cx - w, cx + w] clipped to the screen
 lda hw_cx
 sec
 sbc hw_w
 bpl +
 lda #0
+
 cmp #256
 bcs @empty
 sta hw_a
 lda hw_cx
 clc
 adc hw_w
 bmi @empty
 cmp #256
 bcc +
 lda #255
+
 A8
 xba
 lda hw_a
 sta.l HW_T5,x
 xba
 sta.l HW_T5+1,x
 A16
 bra @col
@empty:
 A8
 lda #$FF
 sta.l HW_T5,x
 lda #0
 sta.l HW_T5+1,x
 A16
@col:
 inx
 inx
 ; colour: base * level / 16 (HwMul)
 phx
 lda hw_crg
 jsr @mulrow
 ora #$60                ; red + green
 pha
 lda hw_cb
 jsr @mulrow
 ora #$80                ; blue
 tyx
 A8
 sta.l HW_T6+1,x
 pla
 sta.l HW_T6,x
 pla
 A16
 plx
 iny
 iny
 inc hw_l
 dec hw_n
 bne -
@tail:
 ; the rest of the screen
 lda hw_l
 cmp #224
 bcs @end
 lda #224
 sec
 sbc hw_l
 jsr GlowBlankN
@end:
 A8
 lda #0
 sta.l HW_T5,x
 tyx
 sta.l HW_T6,x
 A16
 rts
@scale:                  ; A = colour 0-31 -> colour * hw_lv / 16
 phx
 sta hw_a
 asl a
 asl a
 asl a
 asl a
 clc
 adc hw_a                ; colour * 17
 clc
 adc hw_lv
 tax
 lda.l HwMul,x
 and #$00FF
 plx
 rts
@mulrow:                 ; A = colour -> colour * hw_e / 16
 sta hw_a
 asl a
 asl a
 asl a
 asl a
 clc
 adc hw_a
 clc
 adc hw_e
 tax
 lda.l HwMul,x
 and #$00FF
 rts

; A = lines (from the top) of no glow; X / Y = ch5 / ch6 offsets (advanced).
GlowBlank:
GlowBlankN:
 .ai16
 sta hw_n
-
 lda hw_n
 beq @done
 cmp #127
 bcc +
 lda #127
+
 sta hw_a
 lda hw_n
 sec
 sbc hw_a
 sta hw_n
 A8
 lda hw_a
 sta.l HW_T5,x
 lda #$FF
 sta.l HW_T5+1,x
 lda #0
 sta.l HW_T5+2,x
 phx
 tyx
 lda hw_a
 sta.l HW_T6,x
 lda #$E0
 sta.l HW_T6+1,x
 sta.l HW_T6+2,x
 plx
 A16
 inx
 inx
 inx
 iny
 iny
 iny
 bra -
@done:
 rts

; ---------------------------------------------------------------------------
; The aurora: two ribbons, a value every 2 lines (non-repeat entries of 2).
; Ribbon k's centre drifts with the line and the frame; its width breathes.
; The world anchors it loosely (half the camera), so it hangs in the sky.
AurBuild:
 .ai16
 ; 112 two-line entries cost more than a frame, so the table is built a
 ; quarter at a time (56 lines a frame) into the back buffer, and shown when
 ; complete: the ribbons move at 15 Hz, the field keeps 60.
 lda hw_afull
 bne @setup
 lda hw_t
 and #3
 beq @setup
 lda hw_al
 cmp #224
 bcc +
 rts                     ; (built already: wait for the next quarter 0)
+
 ldx hw_ax
 ldy hw_ay
 bra @chunk
@setup:
 lda hw_ab
 eor #1
 sta hw_ab
 xba
 asl a
 asl a
 sta hw_o5
 tax
 lsr a
 sta hw_o6
 tay
 lda hw_t
 sta hw_at
 lda bg1_vofs
 lsr a
 sta hw_d                ; world anchor (y)
 lda bg1_hofs
 lsr a
 sta hw_e                ; (x)
 stz hw_al
@chunk:
 lda hw_al
 sta hw_l
 clc
 adc #56
 sta hw_n                ; this frame's last line (+2)
 lda hw_afull
 beq +
 lda #224
 sta hw_n
+
 stz hw_k
@line:
 lda hw_l
 clc
 adc hw_d
 sta hw_y                ; yy
 ; ribbon 1: x = 48 + yy / 2 + 20 sin(2 yy + t) - camx/2, width 16 + 8 sin(3 yy - 2 t)
 asl a
 clc
 adc hw_at
 jsr @sin
 jsr @asr2               ; +-31
 sta hw_a
 lda hw_y
 lsr a
 clc
 adc hw_a
 clc
 adc #48
 sec
 sbc hw_e
 and #$01FF              ; wraps over 512 px
 sta hw_cx
 lda hw_y
 asl a
 clc
 adc hw_y
 sec
 sbc hw_at
 sec
 sbc hw_at
 jsr @sin
 jsr @asr4               ; +-7
 clc
 adc #14
 sta hw_w
 jsr @span
 ; ribbon 2: x = 224 - yy / 3 + 16 sin(3 yy / 2 - t), width 12 + 6 sin(2 yy + 3 t)
 lda hw_y
 lsr a
 clc
 adc hw_y
 sec
 sbc hw_at
 jsr @sin
 jsr @asr2
 sta hw_a
 lda hw_y
 lsr a
 lsr a
 eor #$FFFF
 inc a
 clc
 adc hw_a
 clc
 adc #224
 sec
 sbc hw_e
 and #$01FF
 sta hw_cx
 lda hw_y
 asl a
 clc
 adc hw_at
 clc
 adc hw_at
 clc
 adc hw_at
 jsr @sin
 jsr @asr4
 clc
 adc #11
 sta hw_w
 jsr @span
 ; colour: green and violet hems by fold phase, faded by screen line
 ; (level 7 above line 48, one level less every 8 lines, 0 from line 104)
 phx
 lda hw_l
 sec
 sbc #48
 bcs +
 lda #0
+
 lsr a
 lsr a
 lsr a
 cmp #7
 bcc +
 lda #7
+
 eor #7                  ; level
 xba
 lsr a
 lsr a                   ; level * 64
 sta hw_a
 lda hw_y
 clc
 adc hw_at
 lsr a
 lsr a
 and #$003F
 ora hw_a
 tax
 lda.l AurG,x
 sta hw_a
 lda.l AurV,x
 tyx
 A8
 sta.l HW_T6+2,x
 lda hw_a
 sta.l HW_T6+1,x
 lda #2
 sta.l HW_T6,x
 A16
 plx
 iny
 iny
 iny
 ; ch5 entry: count + 4 bytes (the spans wrote at X+1..X+4)
 A8
 lda #2
 sta.l HW_T5,x
 A16
 inx
 inx
 inx
 inx
 inx
 stz hw_k
 lda hw_l
 clc
 adc #2
 sta hw_l
 cmp hw_n
 bcs +
 jmp @line
+
 sta hw_al
 stx hw_ax
 sty hw_ay
 cmp #224
 bcs +
 rts
+
 A8
 lda #0
 sta.l HW_T5,x
 tyx
 sta.l HW_T6,x
 A16
 stz hw_afull
 lda hw_o6               ; complete: show it
 clc
 adc #HW_T6 & $FFFF
 sta hw_p6
 lda hw_o5
 clc
 adc #HW_T5 & $FFFF
 sta hw_p5
 rts
@span:                   ; window k (hw_k 0 / 2) = [cx - w, cx + w] in screen px (cx 0-511, off screen past 255)
 phx
 txa
 clc
 adc hw_k
 tax
 lda hw_cx
 sec
 sbc hw_w
 sta hw_a                ; left (may be < 0)
 lda hw_cx
 clc
 adc hw_w
 sta hw_b                ; right
 lda hw_a
 bpl +
 lda hw_b                ; left off screen: from 0 if the right edge is on it
 bmi @no
 stz hw_a
 lda hw_a
+
 cmp #256
 bcs @no
 lda hw_b
 cmp #256
 bcc +
 lda #255
 sta hw_b
+
 A8
 lda hw_a
 sta.l HW_T5+1,x
 lda hw_b
 sta.l HW_T5+2,x
 A16
 bra @sd
@no:
 A8
 lda #$FF
 sta.l HW_T5+1,x
 lda #0
 sta.l HW_T5+2,x
 A16
@sd:
 plx
 lda hw_k
 eor #2
 sta hw_k
 rts
@sin:                    ; A = angle -> signed sine (+-127)
 and #$00FF
 phx
 tax
 lda.l HwSin,x
 plx
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 rts
@asr2:
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 rts
@asr4:
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 rts

; ---------------------------------------------------------------------------
; The swell: BG2 H-scroll per line below the sea row.
SwellBuild:
 .ai16
 lda hw_buf
 xba
 asl a                   ; 0 / $200
 tax
 clc
 adc #HW_T1 & $FFFF
 sta water_ptr
 lda hw_stop
 sec
 sbc bg1_vofs
 dec a
 bpl +
 lda #0
+
 cmp #224
 bcc +
 lda #224
+
 sta hw_y                ; first sea line
 sta hw_n
 ; above: the plain scroll
-
 lda hw_n
 beq @sea
 cmp #127
 bcc +
 lda #127
+
 sta hw_a
 lda hw_n
 sec
 sbc hw_a
 sta hw_n
 A8
 lda hw_a
 sta.l HW_T1,x
 A16
 lda bg2_hofs
 sta.l HW_T1+1,x
 inx
 inx
 inx
 bra -
@sea:
 lda hw_y
 sta hw_l
@chunk:
 lda #224
 sec
 sbc hw_l
 beq @end
 cmp #127
 bcc +
 lda #127
+
 sta hw_n
 ora #$80
 A8
 sta.l HW_T1,x
 A16
 inx
-
 ; amplitude grows a pixel every 10 lines below the first sea line
 lda hw_l
 sec
 sbc hw_y
 sta hw_a
 lda #0
 sta hw_b
--
 lda hw_a
 sec
 sbc #10
 bcc +
 sta hw_a
 inc hw_b
 lda hw_b
 cmp hw_swell
 bcc --
+
 lda hw_b
 cmp hw_swell
 bcc +
 lda hw_swell
+
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a                   ; * 64
 sta hw_a
 lda hw_t                ; the phase: rolls in toward the shore (up the screen)
 lsr a
 clc
 adc hw_l
 clc
 adc hw_l
 and #$003F
 clc
 adc hw_a
 phx
 tax
 lda.l SwellTab,x
 plx
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc bg2_hofs
 sta.l HW_T1,x
 inx
 inx
 inc hw_l
 dec hw_n
 bne -
 bra @chunk
@end:
 A8
 lda #0
 sta.l HW_T1,x
 A16
 rts

; ---------------------------------------------------------------------------
; The letterbox: bars slide 2 px a frame toward hw_lb.
LbBuild:
 .ai16
 lda hw_lbh
 cmp hw_lb
 beq ++
 bcc +
 dec a
 dec a
 bra +++
+
 inc a
 inc a
+++
 sta hw_lbh
++
 lda hw_lbh
 bne +
 lda hw_lb
 bne +
 ; gone: the channel off
 A8
 lda hdmaen_shadow
 and #$7F
 sta hdmaen_shadow
 lda hw_en
 and #$7F
 sta hw_en
 A16
 rts
+
 lda hw_buf
 asl a
 asl a
 asl a
 asl a
 asl a                   ; 0 / $20
 tax
 clc
 adc #HW_T7 & $FFFF
 sta hw_p7
 lda #224
 sec
 sbc hw_lbh
 sec
 sbc hw_lbh
 sta hw_n                ; middle lines
 A8
 lda hw_lbh
 beq +
 sta.l HW_T7,x
 lda #$04                ; bars: the text layer only
 sta.l HW_T7+1,x
 inx
 inx
+
-
 lda hw_n
 beq ++
 cmp #127
 bcc +
 lda #127
+
 sta hw_a
 sta.l HW_T7,x
 lda tm_shadow
 sta.l HW_T7+1,x
 inx
 inx
 lda hw_n
 sec
 sbc hw_a
 sta hw_n
 bra -
++
 lda hw_lbh
 beq +
 sta.l HW_T7,x
 lda #$04
 sta.l HW_T7+1,x
 inx
 inx
+
 lda #0
 sta.l HW_T7,x
 A16
 rts

.include "field/hwchart.asm"
.include "gfx/hwfx.asm"
