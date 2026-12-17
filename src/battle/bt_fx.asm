; ---------------------------------------------------------------------------
; Battle effects engine (bank FX_BANK). Every Art, hit spark and boss death is a
; small bytecode script (tools/art/battle_fx.py writes them into build/gfx/
; battle_fx.asm) run one op at a time by FxTick, which BtFrame calls every frame.
;
; Pieces a script drives:
;  - particles: up to FXN effect sprites (OBJ palette 4, tiles 224-255 and
;    352-511) spawned from templates at the targets, the caster, the sky, or
;    travelling between them; they move, fall and animate on their own
;  - a window shape on HDMA ch6 (WH0-WH3 every line): a column over the targets,
;    a beam from caster to target, two sweeping rays, letterbox bars, a cone;
;    the colour window then limits the tint to it (CGWSEL $10)
;  - a fixed-colour tint ramp (add or subtract, any layers), white flashes
;  - BG1/BG2 vertical quake, BG1 mosaic, fire colour cycling in palette 4
;  - a per-line BG1 wave/sink table (FX_WAVEH/V) that the motion engine adds
;  - death dissolves: an enemy's lines vanish one by one (ch6 windows mask BG1
;    inside W1/W2 on those lines), random, top down or bottom up
;
; Runs in the main loop (not the NMI). DBR is $80: RAM is absolute, the
; script/template data is read long through FXB+X. t0-t7 belong to the callers
; of BtFrame; FxTick uses fx_s (and ptr scratch only inside one call).
; ---------------------------------------------------------------------------

FXN = 24                     ; particles
FXB = FX_BANK << 16          ; long base of the effect data

P_T    = FX_PART             ; frames of life left (0 = free)
P_X    = FX_PART + FXN*2     ; position, 1/16 px
P_Y    = FX_PART + FXN*4
P_VX   = FX_PART + FXN*6     ; velocity, 1/16 px a frame
P_VY   = FX_PART + FXN*8
P_AY   = FX_PART + FXN*10    ; gravity
P_ATTR = FX_PART + FXN*12    ; OAM tile + attributes of frame 0
P_FL   = FX_PART + FXN*14    ; size (0 8x8, 1 16x16, 2 32x32) | flags << 8
P_FR   = FX_PART + FXN*16    ; frames
P_RT   = FX_PART + FXN*18    ; frame rate (shift)
P_AGE  = FX_PART + FXN*20
P_DLY  = FX_PART + FXN*22    ; frames before it appears
P_LIFE = FX_PART + FXN*24

; template fields (battle_fx.py tmpl_bytes)
TP_ORIGIN = 0
TP_COUNT = 2
TP_STAGGER = 4
TP_ATTR = 6
TP_SIZEF = 8
TP_FRAMES = 10
TP_RATE = 12
TP_LIFE = 14
TP_VX = 16
TP_VY = 18
TP_AY = 20
TP_RX = 22
TP_RY = 24
TP_RVX = 26
TP_RVY = 28
TP_DX = 30
TP_DY = 32

PF_ONCE = $0100
PF_BLINK = $0200
PF_FLIPR = $0800

; window shapes (battle_fx.py W_*)
WK_COLUMN = 1
WK_BEAM = 2
WK_RAYS = 3
WK_LETTER = 4
WK_CONE = 6

; origins
OR_TGT = 0
OR_ABOVE = 1
OR_CASTER = 2
OR_SHOT = 3
OR_DRAIN = 4
OR_FEET = 5
OR_SKY = 6
OR_BURST = 7
OR_RECT = 8

FX_STAGE_BOT = 152          ; the status window top edge (bt_draw BTS_WROW * 8); even (rays step 2 lines)
FX_WAVET = $7E8E00                    ; FxWaveTable's products (128 bytes)
FX_WAVETA = FX_WAVET & $FFFF
FX_HURT = $7E8F00                      ; FxHurtTint: saved hero OBJ palettes (4 x 32 bytes)
FX_HURTF = $7E8F80                     ; FxHurtTint: per-hero "tinted" flags (4 words)
FX_HURTT = $7E8F88                     ; FxHurtTint scratch (3 words)
BT_ELFX = $7E8F8E                      ; the hit's element match (bt_action BtElemScale): 1 weak, 2 resisted
FX_WAVEHB = FX_WAVEH & $FFFF                 ; (DB = $7E)
W_RAYS = 3                            ; FxShapes index of FxShRays (battle_fx.py W_RAYS)
W_OVAL = 5                            ; FxShOval (battle_fx.py W_OVAL)
FX_WP3 = $7E9A02                      ; the window's third parameter (the oval's centre line)
P4 = pal_buf + (128 + 4 * 16) * 2     ; OBJ palette 4 in the palette shadow           ; windows never reach the status box

; scratch names
s_tmpl = fx_s            ; template address
s_tgt = fx_s+2           ; target slot*2
s_x = fx_s+4
s_y = fx_s+6
s_i = fx_s+8
s_k = fx_s+10
s_n = fx_s+12
s_dl = fx_s+24

; ---------------------------------------------------------------------------
; setup and teardown
; ---------------------------------------------------------------------------
; Upload the effect tiles and palette 4 (screen off, from BtLoadObj).
FxLoadGfx:
 php
 AI16
 LPTR FxChrA, ptr0
 lda #FxChrAEnd - FxChrA
 sta t0
 lda #VRAM_OBJ_TILES + 224 * 16
 jsl VramUploadNow
 LPTR FxChrB, ptr0
 lda #FxChrBEnd - FxChrB
 sta t0
 lda #VRAM_OBJ_TILES + 352 * 16
 jsl VramUploadNow
 ; 8x8 tiles one by one into the gaps of the battle_obj block
 ldx #0
-
 lda.l FxSmall,x
 cmp #$FFFF
 beq +
 phx
 asl a
 asl a
 asl a
 asl a
 clc
 adc #VRAM_OBJ_TILES
 pha
 txa
 clc
 adc #(FxSmall + 2) & $FFFF
 sta ptr0
 lda #^FxSmall
 sta ptr0+2
 lda #32
 sta t0
 pla
 jsl VramUploadNow
 pla
 clc
 adc #34
 tax
 bra -
+
 jsr FxPalReset
 plp
 rtl

; OBJ palette 4 from FxPal (also ends the fire colour cycle).
FxPalReset:
 .ai16
 ldx #0
-
 lda.l FxPal,x
 sta pal_buf + (128 + 4 * 16) * 2,x
 inx
 inx
 cpx #32
 bne -
 A8
 lda #1
 sta pal_dirty
 A16
 rts

; Battle start (after BtInit's setup, screen still off).
FxInit:
 php
 AI16
 ldx #0
 lda #0
-
 sta.l FX_PART,x
 inx
 inx
 cpx #FXN * 26
 bne -
 lda #$FFFF
 sta fx_wvt               ; FX_WAVET holds nothing yet
 lda #0
 sta.l BT_TLDT            ; no enemy stepped out of its cells (BtEnemyTileLunge)
 sta.l BT_STDEF           ; no HP row redraw pending (BtFrame)
 sta.l BT_CAPHIDE         ; no caption waiting to close
 sta.l BT_TLDY
 sta.l BT_TLDYN
 sta.l FX_HURTF
 sta.l FX_HURTF+2
 sta.l FX_HURTF+4
 sta.l FX_HURTF+6
 ; wave tables zero
 ldx #0
-
 sta.l FX_WAVEH,x
 sta.l FX_WAVEV,x
 inx
 inx
 cpx #256
 bne -
 stz fx_on
 stz fx_add
 A8
 stz ts_shadow            ; (FxOpSubscr)
 A16
 stz fx_wk
 stz fx_cyc
 stz fx_flt
 stz fx_qt
 stz fx_mos
 stz fx_mosn
 stz fx_wva
 stz fx_wvn
 stz fx_snk
 stz fx_snkn
 stz fx_pn
 stz fx_blend
 stz fx_wbuf
 lda #FX_STAGE_BOT
 sta fx_lim
 lda bg1_vofs
 sta fx_vb1
 lda bg2_vofs
 sta fx_vb2
 jsr FxTblInit
 A8
 stz fx_w12
 stz fx_wobj
 stz fx_h6on
 A16
 jsr FxClearLines
 A8
 lda m7_on
 bne @m7
 lda #1
 sta fx_h6on
 ; ch6: mode 4 (WH0-WH3), table in $7E
 lda #$04
 sta $4360
 lda #$26
 sta $4361
 lda #$7E
 sta $4364
@m7:
 ; ch7: CGADSUB per line, indirect: the stage lines read cgadsub_shadow, the
 ; status window's lines a zero (flashes and tints washed the gaps around the
 ; windows, FX review r4). In Mode 7 battles too (FX review r6): BtM7Tick points it
 ; at the table that matches the mode bands (M7MathTable..).
 lda #$40                 ; indirect, one register
 sta $4370
 lda #<CGADSUB
 sta $4371
 lda #<FxMathHdma
 sta $4372
 lda #>FxMathHdma
 sta $4373
 lda #^FxMathHdma
 sta $4374
 lda #$80                 ; indirect data bank: low RAM / bank $80
 sta $4377
 lda hdmaen_shadow
 ora #$80
 sta hdmaen_shadow
+
 A16
 lda #FX_WTBL & $FFFF
 sta fx_h6ptr
 plp
 rtl

; CGADSUB per line (ch7, indirect): colour math on the stage, none over the
; status window (lines FX_STAGE_BOT-223).
FxMathHdma:
 .db 127
 .dw cgadsub_hdma
 .db FX_STAGE_BOT - 127
 .dw cgadsub_hdma
 .db 224 - FX_STAGE_BOT
 .dw ZeroByte & $FFFF
 .db 0

; window table headers: two runs of 112 lines in each buffer
FxTblInit:
 .ai16
 A8
 lda #$F0
 sta.l FX_WTBL
 sta.l FX_WTBL + 449
 sta.l FX_WTBL + $400
 sta.l FX_WTBL + $400 + 449
 lda #0
 sta.l FX_WTBL + 898
 sta.l FX_WTBL + $400 + 898
 A16
 rts

; ---------------------------------------------------------------------------
; Field -> battle wipes (jsl from BtTransition, field still on screen).
; A = 0: a lantern iris closes on the leader (ch6 window circle, everything
; outside it clipped to black by CGWSEL). A = 1 (boss): the whole map tears
; into a growing sine (BG1/BG2 HOFS per line on ch5/ch6), the mosaic swells and
; it burns out to white. On the world map (Mode 7, ch4-6 busy) and dark maps
; (the lantern owns the windows) BtShutter (battle.asm) is used instead (carry
; set on return: the caller does it). Night maps (map flag 8) too: their light owns the colour math.
; ---------------------------------------------------------------------------
FxEntry:
 php
 AI16
 sta fx_s+30
 lda world_on
 bne @old
 lda map_flags            ; night maps (the Kestrel's lamp pool): giving the light's windows to the iris lit the
 and #$000C               ; whole room for a frame before it closed (cutscene review r9, third round); dark maps
 bne @old                 ; too: a 'dim' one has no TMW mask, so the test below missed it and the iris lit the
                          ; whole wreck deck as it closed (John's playtest p04 note 25)
 A8
 lda hdmaen_shadow
 and #$08
 A16
 beq +
 lda tmw_shadow           ; the lantern masks the map: dark map
 and #$00FF
 bne @old
+
 A8
 lda hdmaen_shadow        ; clouds / shafts give their windows up
 and #$B7
 sta hdmaen_shadow
 stz W12SEL
 stz tmw_shadow
 A16
 stz fx_wbuf
 lda fx_s+30
 bne @boss
 jsr FxIris
 plp
 clc
 rtl
@boss:
 jsr FxTear
 plp
 clc
 rtl
@old:
 plp
 sec
 rtl

FxIris:
 .ai16
 ; its own table (both buffers): 112 two-line entries of WH0, WH1 (mode 1)
 ldx #0
-
 lda #$0002
 sta.l FX_WTBL,x
 sta.l FX_WTBL+$400,x
 inx
 inx
 inx
 cpx #112*3
 bcc -
 lda #0
 sta.l FX_WTBL,x          ; end
 sta.l FX_WTBL+$400,x
 A8
 lda #$01
 sta $4360
 lda #$26
 sta $4361
 lda #$7E
 sta $4364
 lda #1
 sta fx_h6on
 stz fx_w12
 lda #$20                 ; colour window = W1
 sta fx_wobj
 lda #$40                 ; main screen clipped to black outside the colour window
 sta cgwsel_shadow
 stz cgadsub_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
 ; the leader's centre on screen
 lda actor_x
 sec
 sbc cam_x
 clc
 adc #8
 sta fx_s+8
 lda actor_y
 sec
 sbc cam_y
 bpl +
 lda #0
+
 cmp #224
 bcc +
 lda #223
+
 sta fx_s+10
 ldx #0
@f:
 phx
 ; radius 200 * (1 - (f/24)^2): fast at the end
 txa
 sta $4202
 A8
 lda 1,s
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216                ; f*f (0-529)
 sta $4204
 A8
 lda #3
 sta $4206                ; / 3 -> 0-176
 A16
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda #200
 sec
 sbc $4214
 bpl +
 lda #0
+
 sta fx_s+22
 lda fx_wbuf
 eor #$0400
 sta fx_wbuf
 jsr FxIrisRows
 lda fx_wbuf
 clc
 adc #FX_WTBL & $FFFF
 sta fx_h6ptr
 A8
 lda hdmaen_shadow
 ora #$40
 sta hdmaen_shadow
 A16
 lda #0
 jsl BdPreStep            ; the backdrop unpacks in the frame's spare time (bt_backdrop.asm)
 jsl WaitFrame
 plx
 inx
 cpx #24
 bne @f
 A8
 lda #$80
 sta inidisp_shadow
 A16
 jsl WaitFrame
 jmp FxWipeOff

; FxTear's burn level per frame (0-20, COLDATA red; green and blue follow): flash, glow, burn
FxTearBurn:
 ; Ch8 art r29 (navy straight to full red-orange in one frame, 3/3): the flash peaks at 15, not 20, and frames
; 0-7 ease in from the map's own colour math (FxTear @burnt), so it rises over 8 frames (r32: 4 still jumped)
.db 15, 15, 15, 15, 15, 14, 12, 10, 7, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 8, 10, 12, 14, 16, 18, 20, 20, 20, 20, 20

; boss tear: HOFS per line on ch5 (BG1) and ch6 (BG2), mode 2, from the camera
FxTear:
 .ai16
 ; headers: 112-line repeat runs of 2-byte entries
 A8
 lda #$F0
 sta.l FX_WTBL
 sta.l FX_WTBL + 225
 sta.l FX_WTBL + $400
 sta.l FX_WTBL + $400 + 225
 lda #0
 sta.l FX_WTBL + 450
 sta.l FX_WTBL + $400 + 450
 lda #$02                 ; mode 2: one register written twice
 sta $4350
 sta $4360
 lda #$0D                 ; BG1HOFS
 sta $4351
 lda #$0F                 ; BG2HOFS
 sta $4361
 lda #$7E
 sta $4354
 sta $4364
 A16
 lda #(FX_WTBL + $400) & $FFFF
 sta $4352
 lda #FX_WTBL & $FFFF
 sta fx_h6ptr
 A8
 lda #1
 sta fx_h6on
 stz fx_w12
 stz fx_wobj
 lda hdmaen_shadow
 ora #$60
 sta hdmaen_shadow
 ; the map's colour math before the tear (a night tint, the heart's lamps): the opening flash eases from it,
 ; and a half-add tint (night) stays half, so the scene does not double in brightness on frame 0 (Ch8 art r29)
 A16
 stz fx_s+20
 stz fx_s+22
 stz fx_s+24
 stz fx_s+26
 A8
 lda cgadsub_shadow
 bmi @nooldt              ; a subtract tint: start from nothing
 bit #$3F
 beq @nooldt
 and #$40
 sta fx_s+26              ; half
 lda coldata_shadow
 and #$1F
 sta fx_s+20
 lda coldata2_shadow
 and #$1F
 sta fx_s+22
 lda coldata3_shadow
 and #$1F
 sta fx_s+24
@nooldt:
 lda #$33                 ; white burns in at the end
 ora fx_s+26
 sta cgadsub_shadow
 stz cgwsel_shadow
 stz coldata2_shadow      ; a map's own tint channels would colour the burn
 stz coldata3_shadow
 A16
 ldx #0
@f:
 phx
 ; amplitude 2f up to 20 px, phase 6f (3f up to 64 px read as VRAM corruption over pale maps: cutscene
 ; review r8, the Meridian stern)
 txa
 asl a
 cmp #21
 bcc +
 lda #20
+
 sta fx_s+12
 ; one slow bend down the screen (a 256-line period), not a 64-line ripple: with BG1 and BG2 sheared apart in
 ; short waves the frames read as stripes of corrupt tiles (cutscene reviews r25/r26, the Kestrel entry, 3/3 both
 ; rounds). FxTearSin holds sin * amp / 128 for each amplitude (amp / 2 = row): the per-line multiply took
 ; ~190 lines a frame, leaving the backdrop preload (BdPreStep) no time under the tear.
 lsr a
 xba
 sta fx_s+14              ; row * 256
 lda 1,s
 asl a
 asl a
 asl a
 sta fx_s+10              ; phase 8f
 ldy #0
@l:
 tya
 clc
 adc fx_s+10
 and #$00FF
 ora fx_s+14
 tax
 lda.l FxTearSin,x
 and #$00FF
 cmp #$80
 bcc +
 ora #$FF00
+
 sta fx_s+28
 tya                      ; line offset in a 2-byte-entry table
 asl a
 cpy #112
 bcc +
 inc a
+
 inc a
 tax
 lda bg1_hofs
 clc
 adc fx_s+28
 sta.l FX_WTBL + $400,x
 lda bg2_hofs
 clc
 adc fx_s+28              ; BG2 the same way: the whole picture bends (apart, the layers tore into stripes)
 sta.l FX_WTBL,x
 iny
 cpy #224
 bne @l
 plx
 phx
 ; no mosaic: even 4 px blocks over the shear read as garbage tiles (cutscene reviews r7 Rime top, r8 Meridian);
 ; the white creeps in over the last frames instead
 A8
 stz mosaic_shadow
 A16
 ; the burn per frame (FxTearBurn): a flash first, so the shear reads as the fight starting and not as a broken
 ; screen (cutscene review r9: Meridian stern 3/3, Lantern top 2/3), a low glow under the tear, then the burn.
 ; Half-white at most: a full white dimmed to black passed through a flat mid-grey (review r8, Lantern top)
 lda 1,s
 tax
 lda.l FxTearBurn,x
 and #$00FF
 ; Ch8 art r13 (the heart's entry: a flat grey flash, 3/3 read it as a glitch): the burn is lantern gold,
 ; not white (red full, green 5/8, blue 1/4), so the dimming after it goes amber, not grey (Ch8 art r14: green
 ; 3/4 and blue 3/8 dimmed through a muddy olive, 2/3)
 sta fx_s+16
 ora #$20
 A8
 sta coldata_shadow
 A16
 lda fx_s+16
 lsr a
 lsr a
 sta fx_s+18              ; v/4
 lda map_id               ; Ch8 art r22: on the Deep Clock's heart the gold burn flooded the dial three times
 cmp #MAP_CLOCK_HEART     ; before the finale's bloom ("not the first big light", 3/3): there it burns crimson
 bne @gold                ; (the Warden's core), green v/4, no blue
 lda 1,s                  ; Ch8 art r26 (the hub ring went olive as the burn dimmed out, 3/3: a gold ring + red,
 cmp #18                  ; dimmed, is dim yellow): over the closing ramp take green and blue away instead, so
 bcs @crim                ; the gold goes red-orange and dims through maroon
 lda fx_s+18              ; Ch8 art r29 (saturated red-orange, 3/3): green 3v/8, blue v/8 (was v/4, 0);
 lsr a                    ; r38 (the red burn, 3/3, now P1): bronze, green v/2
 sta fx_s+30              ; v/8
 lda fx_s+18
 asl a                    ; v/2
 ora #$40
 A8
 sta coldata2_shadow
 lda fx_s+30
 ora #$80
 sta coldata3_shadow
 A16
 bra @burnt
@crim:                    ; Ch8 art r38 (the closing ramp read saturated red, 3/3): take red v/4, green and blue
 lda fx_s+16              ; v/2 away, so the bronze dims as bronze (was red 0, green v, blue v/2)
 lsr a
 ora #$40
 A8
 sta coldata2_shadow
 A16
 lda fx_s+16
 lsr a
 lsr a
 ora #$20
 A8
 sta coldata_shadow
 lda fx_s+16
 lsr a
 ora #$80
 sta coldata3_shadow
 lda #$B3                 ; subtract
 ora fx_s+26              ; (half, after a half-add tint)
 sta cgadsub_shadow
 A16
 bra @burnt
@gold:
 lda fx_s+18
 lsr a
 clc
 adc fx_s+18              ; 3v/8
 eor #$FFFF
 sec
 adc fx_s+16              ; 5v/8
 ora #$40
 A8
 sta coldata2_shadow
 A16
 lda fx_s+18
 ora #$80
 A8
 sta coldata3_shadow
 A16
@burnt:
 ; frames 0-7: ease from the old colour math, level = (old * (7 - f) + new * (f + 1)) / 8 (Ch8 art r29; r32: over
 ; 4 frames it still read as a one-frame jump to orange, 2/3)
 lda 1,s
 cmp #8
 bcs @eased
 sta fx_s+16              ; f
 ldy #0                   ; shadow: coldata, coldata2, coldata3 (red, green, blue)
 ldx #0                   ; old level word
@ease:
 A8
 lda coldata_shadow,y
 and #$1F
 A16
 and #$001F
 sta fx_s+18              ; this frame's level
 stz fx_s+28
 phy
 ldy #0
@esum:
 cpy fx_s+16
 beq @enew
 bcc @enew
 lda fx_s+20,x
 bra @eadd
@enew:
 lda fx_s+18
@eadd:
 clc
 adc fx_s+28
 sta fx_s+28
 iny
 cpy #8
 bne @esum
 ply
 lda fx_s+28
 lsr a
 lsr a
 lsr a
 sta fx_s+18
 A8
 lda coldata_shadow,y
 and #$E0
 ora fx_s+18
 sta coldata_shadow,y
 A16
 inx
 inx
 iny
 cpy #3
 bne @ease
@eased:
 ; ... and the sprites leave under the opening flash (frame 2): they stayed crisp over the shear and the burn,
 ; so the screen read as broken (Ch8 art r13, 3/3; r9: still crisp at frame 8). Battle setup turns OBJ back on.
 lda 1,s
 cmp #2
 bcc +
 A8
 lda tm_shadow
 and #$EF
 sta tm_shadow
 A16
+
 ; full white from frame 24: dim it toward black (15 - 2 a frame) instead of
 ; holding white and cutting to black (FX review r3)
 lda 1,s
 sec
 sbc #23
 bmi +
 asl a
 eor #$FFFF
 sec
 adc #15
 A8
 sta inidisp_shadow
 A16
+
 lda #0
 jsl BdPreStep            ; the backdrop unpacks in the frame's spare time (bt_backdrop.asm)
 jsl WaitFrame
 plx
 inx
 cpx #30
 beq +
 jmp @f
+
 A8
 lda #$80
 sta inidisp_shadow
 A16
 jsl WaitFrame
FxWipeOff:
 .ai16
 A8
 stz fx_h6on
 lda hdmaen_shadow
 and #$9F
 sta hdmaen_shadow
 stz cgwsel_shadow
 stz cgadsub_shadow
 lda #$E0
 sta coldata_shadow
 stz mosaic_shadow
 stz WOBJSEL
 A16
 lda #FX_STAGE_BOT
 sta fx_lim
 rts

; A (signed) * X / 128, X <= 127
FxScaleS:
 .ai16
 php
 stx fx_s+28
 cmp #$8000
 bcc @p
 eor #$FFFF
 inc a
 jsr @m
 eor #$FFFF
 inc a
 plp
 rts
@p:
 jsr @m
 plp
 rts
@m:
 sta $4202
 A8
 lda fx_s+28
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 asl a
 xba
 and #$00FF
 rts

; Battle end: hand ch6 and the windows back.
; Hurt flash for party member X (called from BtDrawMember every drawn frame).
; For the first 6 frames of the 16-frame hit (b_hit >= 11) the hero's own OBJ palette
; (0-3, BtLoadPal) is saved to FX_HURT and lit a quarter of the way to white for 2 frames, then an eighth for 4
; (FX_HURTF = 1, 2), skipping colours 0-1 so the ink outline and inner lines stay; the hero
; keeps their own colours and shading. Sprite review r3 P2-6 and battle FX r5: the old cast (green/blue / 2 for 9
; frames) turned every hero into one red silhouette. Then the saved palette goes back while the
; recoil pose plays on. Preserves X and Y.
FxHurtTint:
 .ai16
 phx
 phy
 lda b_hit,x
 pha
 lda b_id,x
 and #$0003
 asl a
 tax                     ; x = hero * 2
 pla
 cmp #11                 ; the hit's first 6 frames (r7 P2-3: 3 frames were too short to register)
 bcs +
 jmp @off
+
 ldy #1                  ; frames 1-3: 3/8 of the way to white (the impact; FX review r20 P1-3: 1/4 for 2
 cmp #14                  ; frames still read as a light hit)
 bcs +
 ldy #2                  ; frames 3-6: a warm red cast on the hero's own shading
+
 tya
 sta.l FX_HURTT+4
 cmp.l FX_HURTF,x
 bne +
 jmp @done
+
 lda.l FX_HURTF,x
 pha
 lda.l FX_HURTT+4
 sta.l FX_HURTF,x
 txa
 asl a
 asl a
 asl a
 asl a
 tax                     ; x = hero * 32
 pla
 bne @from               ; already saved: start from the saved colours
 ldy #16
-
 lda.l $7E0000 + pal_buf + 128 * 2,x
 sta.l FX_HURT,x
 inx
 inx
 dey
 bne -
 txa
 sec
 sbc #32
 tax
@from:
 ldy #16
@tint:
 lda.l FX_HURT,x
 cpy #15
 bcs @put                ; colours 0-1 (transparent, ink outline) stay
 sta.l FX_HURTT
 lda.l FX_HURTT+4
 cmp #2
 beq @red
 lda.l FX_HURTT          ; a quarter of the way to white, every channel (c - c/4 + 7): a bright impact that
 lsr a                   ; keeps 3/4 of the hero's own shading. Half way ((c >> 1) + 15) halved the contrast
 lsr a                   ; and Pell/Tamsin read as flat pink silhouettes (sprite review r5 P1-3); the red
 and #$1CE7              ; casts were flat red before that (FX reviews r3, r4)
 sta.l FX_HURTT+2
 lda.l FX_HURTT           ; ... less c/8 too, + 11: 3/8 of the way (r20)
 lsr a
 lsr a
 lsr a
 and #$0C63
 clc
 adc.l FX_HURTT+2
 sta.l FX_HURTT+2
 lda.l FX_HURTT
 sec
 sbc.l FX_HURTT+2
 clc
 adc #$2D6B
 bra @put
@red:
 lda.l FX_HURTT          ; frames 3-6: an eighth of the way to white (c - c/8 + 3), easing off the impact. The
 lsr a                   ; red cast (red + (31-red)/4, green/blue x 3/4) went magenta-flat under the night
 lsr a                   ; stages' colour math on the heroes: "a solid orange silhouette" (sprite review r5)
 lsr a
 and #$0C63
 sta.l FX_HURTT+2
 lda.l FX_HURTT
 sec
 sbc.l FX_HURTT+2
 clc
 adc #$0C63
@put:
 sta.l $7E0000 + pal_buf + 128 * 2,x
 inx
 inx
 dey
 bne @tint
 bra @dirty
@off:
 lda.l FX_HURTF,x
 beq @done
 lda #0
 sta.l FX_HURTF,x
 txa
 asl a
 asl a
 asl a
 asl a
 tax
 ldy #16
-
 lda.l FX_HURT,x
 sta.l $7E0000 + pal_buf + 128 * 2,x
 inx
 inx
 dey
 bne -
@dirty:
 A8
 lda #1
 sta pal_dirty
 A16
@done:
 ply
 plx
 rtl

; A MISS goes up over a hero: the small particles still floating (a lullaby's notes, chips) end now, so the label
; reads on its own (FX review r19 P1-3: four MISS stacked with the notes and Zs). Keeps A, X, Y.
FxQuietSmallL:
 php
 AI16
 pha
 phx
 ldx #0
-
 lda.l P_T,x
 beq +
 lda.l P_FL,x
 and #$00FF
 bne +
 lda #0
 sta.l P_T,x
+
 inx
 inx
 cpx #FXN*2
 bne -
 plx
 pla
 plp
 rtl

FxOff:
 php
 AI16
 A8
 stz fx_h6on
 lda hdmaen_shadow
 and #$3F                 ; ch6 (shapes) and ch7 (math per line) off
 sta hdmaen_shadow
 stz fx_w12
 stz fx_wobj
 stz W12SEL
 stz WOBJSEL
 stz mosaic_shadow
 stz tmw_shadow
 A16
 stz fx_on
 plp
 rtl

; ---------------------------------------------------------------------------
; scripts
; ---------------------------------------------------------------------------
; Start the script at A (address in FX_BANK).
FxStart:
 php
 AI16
 sta fx_pc
 stz fx_wait
 stz fx_ret
 lda #1
 sta fx_on
 plp
 rtl

; Script for ArtTable entry A (party arts, then enemy arts).
FxArtScript:
 php
 AI16
 asl a
 tax
 lda.l ArtFxTable,x
 plp
 rtl

; Script for enemy slot X's Art A: EnemyArtFxTable (enemy id, Art, script; $FFFF
; ends it) gives a boss its own version of a shared Art (Corvane's Broadside is
; not Tamsin's); otherwise ArtFxTable.
FxEnemyArtScript:
 php
 AI16
 pha                      ; 3,s = Art
 lda b_id,x
 pha                      ; 1,s = enemy id
 ldx #0
-
 lda.l EnemyArtFxTable,x
 cmp #$FFFF
 beq @base
 cmp 1,s
 bne +
 lda.l EnemyArtFxTable+2,x
 cmp 3,s
 bne +
 lda.l EnemyArtFxTable+4,x
 bra @out
+
 txa
 clc
 adc #6
 tax
 bra -
@base:
 lda 3,s
 asl a
 tax
 lda.l ArtFxTable,x
@out:
 plx
 plx
 plp
 rtl

; Script for hit kind A (0-3 party member, 4 enemy, 5 beast, 6 crit).
FxHitScript:
 php
 AI16
 asl a
 tax
 lda.l HitFxTable,x
 plp
 rtl

; Boss death script for enemy slot X (EnemyDeathTable by enemy id).
FxDeathScript:
 php
 AI16
 lda b_id,x
 tax
 lda.l EnemyDeathTable,x
 and #$00FF
 asl a
 tax
 lda.l DeathFxTable,x
 plp
 rtl

FxArgB:
 .ai16
 ldx fx_pc
 lda.l FXB,x
 and #$00FF
 inc fx_pc
 rts

FxArgW:
 .ai16
 ldx fx_pc
 lda.l FXB,x
 inc fx_pc
 inc fx_pc
 rts

; One frame: script ops, then every running piece.
FxTick:
 php
 AI16
 phx
 phy
@ops:
 lda fx_on
 beq @run
 lda fx_wait
 bne @dec
 jsr FxArgB
 asl a
 tax
 jsr (FxOps,x)
 bra @ops
@dec:
 dec fx_wait
@run:
 jsr FxParticles
 jsr FxColour
 jsr FxQuake
 jsr FxMosaic
 jsr FxCycle
 jsr FxWave
 jsr FxPalTint
 jsr FxWindows
 ply
 plx
 plp
 rtl

FxOps:
 .dw FxOpEnd, FxOpWait, FxOpSfx, FxOpPose, FxOpTint, FxOpUntint, FxOpSpawn, FxOpWin
 .dw FxOpWinOff, FxOpQuake, FxOpMosaic, FxOpWave, FxOpHitFlash, FxOpCycle, FxOpFlash, FxOpSub
 .dw FxOpBlend, FxOpPalTint, FxOpShred, FxOpErase, FxOpRect, FxOpFlashSlot, FxOpSink, FxOpShake
 .dw FxOpM7Jolt, FxOpSubscr, FxOpPalSet, FxOpImpact, FxOpM7Fall

FxOpEnd:
 .ai16
 lda fx_ret
 beq +
 sta fx_pc
 stz fx_ret
 rts
+
 stz fx_on
 rts

FxOpWait:
 .ai16
 jsr FxArgB
 sta fx_wait
 rts

FxOpSfx:
 .ai16
 jsr FxArgB
 ldx #1
 jsl SpcSfx
 rts

; pose p: a party caster takes pose p (0 idle); an enemy caster flashes.
FxOpPose:
 .ai16
 jsr FxArgB
 ldx bt_cur
 cpx #SLOT_ENEMY*2
 bcs +
 sta b_pose,x
+                        ; an enemy caster: nothing (its 12-frame white flash turned Drain's caster into a white,
 rts                     ; then lilac silhouette under the dim, FX review r17 P2-5; white is for hits, r13)

; tint cgadsub, cgwsel, r, g, b, frames
FxOpTint:
 .ai16
 jsr FxArgB
 sta fx_add
 jsr FxArgB
 sta fx_cgw
 ldy #0
-
 phy
 jsr FxArgB
 ply
 sta fx_ct,y
 iny
 iny
 cpy #6
 bne -
 ; the Warden's Mode 7 face (formation flag 4): an additive tint replaces the
 ; ring's math and BtM7Tick then adds the ring gold over the whole face, a
 ; yellow wash (Ch8 art r6/r7). No additive tints there; subtract ones stay.
 lda m7_on
 beq +
 lda bt_bflags
 and #$0004
 beq +
 lda fx_add
 and #$0080
 bne +
 stz fx_add
+
 jsr FxArgB
 stz fx_coff
FxRamp:                     ; A = frames: per-frame steps toward fx_ct
 .ai16
 bne +
 lda #1
+
 sta fx_cn
 sta s_n
 ldy #0
-
 lda fx_ct,y
 xba                      ; target 8.8
 sec
 sbc fx_cr,y
 jsr FxDivS               ; A / s_n (signed)
 sta fx_cd,y
 iny
 iny
 cpy #6
 bne -
 rts

FxOpUntint:
 .ai16
 stz fx_ct
 stz fx_ct+2
 stz fx_ct+4
 jsr FxArgB
 jsr FxRamp
 lda #1
 sta fx_coff
 rts

; signed A / s_n (s_n 1-255)
FxDivS:
 .ai16
 php
 cmp #$8000
 bcc @pos
 eor #$FFFF
 inc a
 jsr @div
 eor #$FFFF
 inc a
 plp
 rts
@pos:
 jsr @div
 plp
 rts
@div:
 sta $4204
 A8
 lda s_n
 sta $4206
 A16
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda $4214
 rts

FxOpSpawn:
 .ai16
 jsr FxArgW
 jmp FxSpawnTargets

; win shape, p1, p2, p3 (first byte: window number, always 1)
FxOpWin:
 .ai16
 jsr FxArgB
 jsr FxArgB
 sta fx_wk
 jsr FxArgB
 sta fx_wp1
 jsr FxArgB
 sta fx_wp2
 jsr FxArgB
 sta.l FX_WP3
 stz fx_wt
 rts

FxOpWinOff:
 .ai16
 stz fx_wk
 rts

; Mode 7 jolt: zoom (signed byte, + = in), angle (signed byte), ease shift: added to
; the face's offsets (bt_mode7.asm BtM7Tick), which ease back to rest. Repeated small
; jolts with a slow ease make a push-in. Nothing outside Mode 7.
; subscr layers: TS (the subscreen). With a tint whose CGWSEL has $02 the math adds
; the subscreen instead of the fixed colour: 'subscr' 2 + tint ADD_BG1/CW_SUB puts
; BG1 over the backdrop additively, so a palette fade to black dissolves the enemy
; straight into the backdrop (Orla's release, Ch8 art r33). 0 when done.
FxOpSubscr:
 .ai16
 jsr FxArgB
 A8
 sta ts_shadow
 A16
 rts

; palset r, g, b, amount (0-32): fx_slot's palette = its colours lerped that far toward the colour, now
; (both halves in one frame). Stops a running paltint. battle_fx.py writes a series of these for a fade on
; any path (Orla's release, Ch8 art r36: gild her, then fade the gilded colours to black under the blend).
; impact: the Art's numbers land now, not when the script and its particles are done (FX review r19 P2-1: Tick's
; and the Pendulum's ~10 frames late). BtFxWait resolves at the flag.
FxOpImpact:
 .ai16
 lda #1
 sta.l BT_FXIMP
 rts

; m7fall: Mode 7 only: the plane topples (spins, shrinks and drops out under the windows, as the Prime Lens's
; death). The Warden's stop ends with it (FX review r19 P1-2: the face stayed whole until the fade).
FxOpM7Fall:
 .ai16
 lda m7_on
 beq +
 lda m7_fall
 bne +
 lda #1
 sta m7_fall
+
 rts

FxOpPalSet:
 .ai16
 stz fx_pn
 jsr FxArgB
 sta s_x
 jsr FxArgB
 asl a
 asl a
 asl a
 asl a
 asl a
 ora s_x
 sta s_x
 jsr FxArgB
 xba
 asl a
 asl a
 ora s_x
 sta t6
 jsr FxArgB
 sta t5
 lda #2
 sta fx_s+26
 lda #32
 sta fx_s+28
 ldx fx_slot
 jsl BtLerpEnemyPalL
 rts

FxOpM7Jolt:
 .ai16
 jsr FxArgB
 jsr FxSext
 sta fx_s+0
 jsr FxArgB
 jsr FxSext
 sta fx_s+2
 jsr FxArgB
 ldx m7_on
 beq +
 sta m7_fd
 lda fx_s+0
 clc
 adc m7_fz
 sta m7_fz
 lda fx_s+2
 clc
 adc m7_fa
 sta m7_fa
+
 rts

; A = sign-extended byte A
FxSext:
 .ai16
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 rts

FxOpQuake:
 .ai16
 jsr FxArgB
 sta fx_qa
 jsr FxArgB
 sta fx_qt
 rts

; mosaic size, frames
FxOpMosaic:
 .ai16
 jsr FxArgB
 xba
 sta s_x
 jsr FxArgB
 bne +
 lda #1
+
 ldx m7_on                ; Mode 7: BG1 is the Warden's face, and mosaic
 beq +                    ; breaks it into blocks (Ch8 art r7): no mosaic
 rts
+
 sta fx_mosn
 sta s_n
 lda s_x
 sec
 sbc fx_mos
 jsr FxDivS
 sta fx_mosd
 rts

; wave amplitude, frames
FxOpWave:
 .ai16
 jsr FxArgB
 xba
 sta fx_wva
 jsr FxArgB
 sta fx_wvn
 rts

; Carry set if target X (slot*2) was pre-rolled a miss (BT_MISSM, bt_action BtPreRollMiss). Keeps X and Y.
FxIsMiss:
 .ai16
 phx
 lda.l BT_MISSM
 bpl @no
 pha
 txa
 lsr a
 tax
 pla
-
 cpx #0
 beq +
 lsr a
 dex
 bra -
+
 plx
 lsr a
 rts
@no:
 plx
 clc
 rts

FxOpHitFlash:
 .ai16
 jsr FxArgB
 sta s_n
 ldy #0
-
 cpy bt_ntargets
 bcs +
 tya
 asl a
 tax
 lda bt_targets,x
 tax
 cpx #SLOT_ENEMY*2
 bcc @p
 cpx bt_cur              ; never the caster itself (FX review r17 P2-5: Drain's caster went white, then lilac)
 beq @p
 jsr FxIsMiss            ; a target that will show MISS doesn't flash (sprite review r9)
 bcs @p
 lda s_n
 sta b_flash,x
@p:
 iny
 bra -
+
 rts

FxOpCycle:
 .ai16
 jsr FxArgB
 sta fx_cyc
 bne +
 jsr FxPalReset
+
 rts

FxOpFlash:
 .ai16
 jsr FxArgB
 sta fx_fls
 jsr FxArgB
 sta fx_flt
 rts

FxOpSub:
 .ai16
 jsr FxArgW
 pha
 lda fx_pc
 sta fx_ret
 pla
 sta fx_pc
 rts

FxOpBlend:
 .ai16
 jsr FxArgB
 sta fx_blend
 rts

; paltint r, g, b, frames: fx_slot's palette fades toward the colour
FxOpPalTint:
 .ai16
 jsr FxArgB
 sta s_x
 jsr FxArgB
 asl a
 asl a
 asl a
 asl a
 asl a
 ora s_x
 sta s_x
 jsr FxArgB
 xba
 asl a
 asl a
 ora s_x
 sta fx_pcol
 jsr FxArgB
 sta fx_pn
 stz fx_pk
 rts

; shred frames, mode: fx_slot's scanline dissolve
FxOpShred:
 .ai16
 jsr FxArgB
 sta s_n
 jsr FxArgB
 ldx fx_slot
 ora #FM_BOSS
 sta b_fmode,x
 lda s_n
 sta b_fdur,x
 sta b_fade,x
 rts

FxOpErase:
 .ai16
 ldx fx_slot
 stz b_fade,x
 stz b_fdur,x
 jsl BtEraseEnemyL
 rts

; rect template, count, stagger: particles at random points of fx_slot
FxOpRect:
 .ai16
 jsr FxArgW
 sta s_tmpl
 jsr FxArgB
 sta s_k
 jsr FxArgB
 sta s_dl
 stz s_i
-
 lda s_i
 cmp s_k
 bcs +
 ldx fx_slot
 stx s_tgt
 lda s_i
 sta $4202
 A8
 lda s_dl
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 sta fx_s+14
 jsr FxSpawnOne
 inc s_i
 bra -
+
 rts

FxOpFlashSlot:
 .ai16
 jsr FxArgB
 ldx fx_slot
 sta b_flash,x
 rts

; sink px, frames
FxOpSink:
 .ai16
 jsr FxArgB
 xba
 sta s_x
 jsr FxArgB
 bne +
 lda #1
+
 sta fx_snkn
 sta s_n
 lda s_x
 sec
 sbc fx_snk
 jsr FxDivS
 sta fx_snkd
 rts

; shake frames: every target's picture shakes (motion engine b_shk)
FxOpShake:
 .ai16
 jsr FxArgB
 sta s_n
.ifdef b_shk
 ldy #0
-
 cpy bt_ntargets
 bcs +
 tya
 asl a
 tax
 lda bt_targets,x
 tax
 jsr FxIsMiss            ; nor shake
 bcs ++
 cpx #SLOT_ENEMY*2
 bcc +++
 jsl BtSharesLinesL      ; an enemy whose band holds a neighbour doesn't shake: the scroll would split it
 bcs ++                  ; (John's playtest p02b)
+++
 lda s_n
 sta b_shk,x
++
 iny
 bra -
+
.endif
 rts

; ---------------------------------------------------------------------------
; particles
; ---------------------------------------------------------------------------
; Dust rising from dying enemy X's feet (jsl from BtUpdateEnemyPals; X kept).
FxDust:
 php
 AI16
 phx
 phy
 stx s_tgt
 lda #Tp_dust & $FFFF
 sta s_tmpl
 stz fx_s+14
 jsr FxSpawnN
 ply
 plx
 plp
 rtl

; Spawn template A from every target (or once from the caster).
FxSpawnTargets:
 .ai16
 sta s_tmpl
 tax
 lda.l FXB + TP_ORIGIN,x
 cmp #OR_CASTER
 bne +
 lda bt_cur
 sta s_tgt
 stz fx_s+14
 jmp FxSpawnN
+
 stz s_k
@t:
 lda s_k
 cmp bt_ntargets
 bcs @done
 asl a
 tax
 lda bt_targets,x
 sta s_tgt
 lda s_k
 asl a
 asl a                    ; targets 4 frames apart
 sta fx_s+14
 jsr FxSpawnN
 inc s_k
 bra @t
@done:
 rts

; count particles of s_tmpl at s_tgt, delays from fx_s+14 by the stagger
FxSpawnN:
 .ai16
 stz s_i
-
 ldx s_tmpl
 lda s_i
 cmp.l FXB + TP_COUNT,x
 bcs +
 jsr FxSpawnOne
 ldx s_tmpl
 lda fx_s+14
 clc
 adc.l FXB + TP_STAGGER,x
 sta fx_s+14
 inc s_i
 bra -
+
 rts

; Battler X's centre into s_x / s_y (pixels).
FxCentre:
 .ai16
 lda b_x,x
 sta s_x
 cpx #SLOT_ENEMY*2
 bcs +
 clc                     ; a hero's FX follow its step out of the line (sprite review r4 P1-2: Tamsin's muzzle flash
 adc b_offx,x            ; stayed at her slot). Not an enemy's: Corvane's streak from his blade at reach ran short
 sta s_x                 ; and lost to r12's full-length streak from his body, 0/3 (sprite review r13)
 lda b_y,x
 clc
 adc #12
 sta s_y
 rts
+
 lda b_h,x
 asl a
 asl a
 clc
 adc b_y,x
 sta s_y
 rts

; Battler X's feet y into A.
FxFeet:
 .ai16
 cpx #SLOT_ENEMY*2
 bcs +
 lda b_y,x
 clc
 adc #26
 rts
+
 lda b_h,x
 asl a
 asl a
 asl a
 clc
 adc b_y,x
 sec
 sbc #6
 rts

; random -r..r for r = A (0 -> 0)
FxRandPm:
 .ai16
 cmp #0
 beq +
 pha
 asl a
 inc a
 jsl RandRangeFx
 sec
 sbc 1,s
 sta 1,s
 pla
+
 rts

; One particle of s_tmpl for target s_tgt, delay fx_s+14.
FxSpawnOne:
 .ai16
 ; free slot
 ldy #0
-
 tyx
 lda.l P_T,x
 beq +
 iny
 iny
 cpy #FXN*2
 bne -
 rts
+
 sty fx_s+12              ; particle index*2 (s_n is free here)
 ldx s_tgt
 jsr FxCentre
 ldx s_tmpl
 lda.l FXB + TP_ORIGIN,x
 asl a
 tax
 jmp (FxOrigin,x)
FxOrigin:
 .dw @tgt, @above, @caster, @shot, @drain, @feet, @sky, @tgt, @rect
@above:
 ldx s_tgt
 lda b_y,x
 sec
 sbc #24
 sta s_y
 bra @tgt
@caster:
 ldx bt_cur
 jsr FxCentre
 bra @tgt
@feet:
 ldx s_tgt
 jsr FxFeet
 sta s_y
 bra @tgt
@sky:
 lda #-12
 sta s_y
 bra @tgt
@rect:
 ; a point on the picture itself, not its box's empty corners: up to 8 tries for a cell of this enemy's in the BG1
 ; map (Ch8 art r30/r31, 3/3: sparks off the tall thin Warden arms floated loose in the empty box)
 lda #8
 sta fx_s+30
@rtry:
 ldx s_tgt
 lda b_w,x
 asl a
 asl a
 asl a
 jsl RandRangeFx
 sta s_x
 lda b_tx,x
 asl a
 asl a
 asl a
 clc
 adc s_x
 sta s_x
 lda b_h,x
 asl a
 asl a
 asl a
 jsl RandRangeFx
 clc
 adc b_y,x
 sta s_y
 dec fx_s+30
 beq @tgt                ; (no cell found: the last point)
 lsr a
 lsr a
 lsr a                   ; cell row
 asl a
 asl a
 asl a
 asl a
 asl a
 sta fx_s+28
 lda s_x
 lsr a
 lsr a
 lsr a
 cmp #32
 bcs @rtry
 clc
 adc fx_s+28
 asl a
 tax
 lda.l BT_BG1MAP,x
 beq @rtry
 and #$1C00              ; this enemy's palette bits ((slot - SLOT_ENEMY + 1) << 10)
 sta fx_s+28
 lda s_tgt
 lsr a
 sec
 sbc #SLOT_ENEMY-1
 xba
 asl a
 asl a
 cmp fx_s+28
 bne @rtry
 bra @tgt
@shot:
@drain:
@tgt:
 ; offsets: dx (mirrored for an enemy caster's own particles), rx/ry spread
 ldx s_tmpl
 lda.l FXB + TP_DX,x
 jsr FxMirror
 clc
 adc s_x
 sta s_x
 ldx s_tmpl
 lda.l FXB + TP_RX,x
 jsr FxRandPm
 clc
 adc s_x
 sta s_x
 ldx s_tmpl
 lda.l FXB + TP_DY,x
 clc
 adc s_y
 sta s_y
 ldx s_tmpl
 lda.l FXB + TP_RY,x
 jsr FxRandPm
 clc
 adc s_y
 sta s_y
 ; store position (1/16 px)
 lda fx_s+12
 tax
 lda s_x
 asl a
 asl a
 asl a
 asl a
 sta.l P_X,x
 lda s_y
 asl a
 asl a
 asl a
 asl a
 sta.l P_Y,x
 ; copy the fixed fields
 ldy s_tmpl
 tyx
 lda.l FXB + TP_ATTR,x
 pha
 lda.l FXB + TP_SIZEF,x
 pha
 and #PF_FLIPR
 beq +
 jsl RandFx
 and #$4000
 ora 3,s
 sta 3,s
+
 lda.l FXB + TP_FRAMES,x
 pha
 lda.l FXB + TP_RATE,x
 pha
 lda.l FXB + TP_LIFE,x
 pha
 lda.l FXB + TP_AY,x
 pha
 lda fx_s+12
 tax
 pla
 sta.l P_AY,x
 pla
 sta.l P_LIFE,x
 sta.l P_T,x
 pla
 sta.l P_RT,x
 pla
 sta.l P_FR,x
 pla
 sta.l P_FL,x
 pla
 sta.l P_ATTR,x
 lda #0
 sta.l P_AGE,x
 lda fx_s+14
 sta.l P_DLY,x
 ; velocity
 ldx s_tmpl
 lda.l FXB + TP_ORIGIN,x
 cmp #OR_SHOT
 beq @toward
 cmp #OR_DRAIN
 beq @back
 lda.l FXB + TP_VX,x
 jsr FxMirrorV
 sta s_x
 ldx s_tmpl
 lda.l FXB + TP_RVX,x
 jsr FxRandPm
 clc
 adc s_x
 pha
 ldx s_tmpl
 lda.l FXB + TP_VY,x
 sta s_y
 lda.l FXB + TP_RVY,x
 jsr FxRandPm
 clc
 adc s_y
 pha
 lda fx_s+12
 tax
 pla
 sta.l P_VY,x
 pla
 sta.l P_VX,x
 rts
@toward:                    ; from the caster to the target over the life
 ldx s_tgt
 jsr FxCentre
 lda s_y
 pha
 lda s_x
 asl a
 asl a
 asl a
 asl a
 pha
 ldx bt_cur
 jsr FxCentre
 ldx s_tmpl              ; a shot may leave from a point of the caster's picture (TP_DX/DY, not mirrored):
 lda.l FXB + TP_DX,x     ; the Wheel Arm's cog from its wheel, not its post (sprite review r10)
 clc
 adc s_x
 sta s_x
 lda.l FXB + TP_DY,x
 clc
 adc s_y
 sta s_y
 lda fx_s+12
 tax
 lda s_x
 asl a
 asl a
 asl a
 asl a
 sta.l P_X,x
 lda s_y
 asl a
 asl a
 asl a
 asl a
 sta.l P_Y,x
 pla
 ply
 sty s_y
 bra @vel
@back:                      ; from the target (already placed) to the caster
 ldx bt_cur
 jsr FxCentre
 lda s_x
 asl a
 asl a
 asl a
 asl a
@vel:                       ; A = destination x (1/16), s_y = destination y (px)
 pha
 lda fx_s+12
 tax
 lda.l P_LIFE,x
 sta s_n
 pla
 sec
 sbc.l P_X,x
 jsr FxDivS
 sta.l P_VX,x
 lda s_y
 asl a
 asl a
 asl a
 asl a
 sec
 sbc.l P_Y,x
 jsr FxDivS
 sta.l P_VY,x
 rts

; A = an x offset; negated when the caster is an enemy and the particle comes
; from the caster (enemies face right, the party faces left).
FxMirror:
 .ai16
 pha
 ldx s_tmpl
 lda.l FXB + TP_ORIGIN,x
 cmp #OR_CASTER
 bne +
 lda bt_cur
 cmp #SLOT_ENEMY*2
 bcc +
 pla
 eor #$FFFF
 inc a
 rts
+
 pla
 rts
FxMirrorV:
 .ai16
 jmp FxMirror

; Move every particle.
FxParticles:
 .ai16
 ldx #0
@p:
 lda.l P_T,x
 beq @next
 lda.l P_DLY,x
 beq +
 dec a
 sta.l P_DLY,x
 bra @next
+
 lda.l P_T,x
 dec a
 sta.l P_T,x
 lda.l P_AGE,x
 inc a
 sta.l P_AGE,x
 lda.l P_VY,x
 clc
 adc.l P_AY,x
 sta.l P_VY,x
 clc
 adc.l P_Y,x
 sta.l P_Y,x
 lda.l P_VX,x
 clc
 adc.l P_X,x
 sta.l P_X,x
@next:
 inx
 inx
 cpx #FXN*2
 bne @p
 rts

; Draw every live particle (jsl from BtDrawSprites, under the digits).
FX_WINCUT = 146            ; the status window's frame starts at line ~152
FxDraw:
 php
 AI16
 ldx #0
@p:
 lda.l P_T,x
 bne +
 jmp @next
+
 lda.l P_DLY,x
 beq +
 jmp @next
+
 ; blink out over the last 8 frames
 lda.l P_FL,x
 and #PF_BLINK
 beq +
 lda.l P_T,x
 cmp #8
 bcs +
 and #$0002
 beq +
 jmp @next
+
 ; frame
 lda.l P_FL,x
 and #PF_ONCE
 beq @loop
 lda.l P_AGE,x
 sta $4202        ; (low byte only: age < 256)
 A8
 lda.l P_FR,x
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 sta $4204
 A8
 lda.l P_LIFE,x
 sta $4206
 A16
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda $4214
 bra @fr
@loop:
 lda.l P_RT,x
 tay
 lda.l P_AGE,x
-
 dey
 bmi +
 lsr a
 bra -
+
 ; mod frames (1-4)
 sta fx_s+12
 lda.l P_FR,x
 sta fx_s+10
-
 lda fx_s+12
 cmp fx_s+10
 bcc @fr
 sbc fx_s+10
 sta fx_s+12
 bra -
@fr:
 sta fx_s+12
 lda.l P_FL,x
 and #$00FF
 sta fx_s+10              ; size
 beq +
 asl fx_s+12              ; 16x16 frames are 2 tiles apart
+
 lda.l P_ATTR,x
 clc
 adc fx_s+12
 sta t2
 ; position: centre -> top-left
 lda.l P_X,x
 jsr FxAsr4
 sta t0
 lda.l P_Y,x
 jsr FxAsr4
 sta t1
 lda fx_s+10
 cmp #2
 beq @big
 cmp #1
 beq +
 lda t0
 sec
 sbc #4
 sta t0
 lda t1
 sec
 sbc #4
 bra @put
+
 lda t0
 sec
 sbc #8
 sta t0
 lda t1
 sec
 sbc #8
@put:
 cmp #224
 bcc +
 cmp #-16
 bcc @next
 bra ++
+
 cmp #FX_WINCUT           ; debris falling into the status window drew over its frame (FX review r21 P2-5): a
 bcc ++                   ; particle whose top is this far down is dropped (OBJ has no per-line clip)
 jmp @next
++
 and #$00FF
 sta t1
 phx
 lda fx_s+10
 and #$0001
 jsl OamPut
 plx
@next:
 inx
 inx
 cpx #FXN*2
 beq +
 jmp @p
+
 plp
 rtl
@big:                       ; 32x32: four 16x16 sprites
 phx
 lda t0
 sec
 sbc #16
 sta fx_s+12
 sta t0
 lda t1
 sec
 sbc #16
 sta fx_s+10
 jsr @bigput
 lda t0
 clc
 adc #16
 sta t0
 inc t2
 inc t2
 jsr @bigput
 lda fx_s+12
 sta t0
 lda fx_s+10
 clc
 adc #16
 sta fx_s+10
 lda t2
 clc
 adc #30
 sta t2
 jsr @bigput
 lda t0
 clc
 adc #16
 sta t0
 inc t2
 inc t2
 jsr @bigput
 plx
 bra @next
@bigput:
 lda fx_s+10
 cmp #224
 bcc +
 cmp #-16
 bcc ++
+
 and #$00FF
 sta t1
 lda t0
 pha
 lda t2
 pha
 lda #1
 jsl OamPut
 pla
 sta t2
 pla
 sta t0
++
 rts

FxAsr4:
 .ai16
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
; colour math, quake, mosaic, cycling, waves, palette tint
; ---------------------------------------------------------------------------
FxColour:
 .ai16
 lda fx_cn
 beq @set
 dec fx_cn
 ldy #0
-
 lda fx_cr,y
 clc
 adc fx_cd,y
 sta fx_cr,y
 iny
 iny
 cpy #6
 bne -
 lda fx_cn
 bne @set
 ; the ramp ends exactly on the target
 ldy #0
-
 lda fx_ct,y
 xba
 sta fx_cr,y
 iny
 iny
 cpy #6
 bne -
 lda fx_coff
 beq @set
 stz fx_coff
 stz fx_add
 A8
 stz cgadsub_shadow
 stz cgwsel_shadow
 lda #$E0
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
@set:
 lda fx_flt
 beq @tint
 dec fx_flt
 A8
 lda #$33                 ; add: BG1 BG2 OBJ backdrop
 sta cgadsub_shadow
 stz cgwsel_shadow
 lda fx_fls
 ora #$E0
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
 lda fx_flt
 bne +
 lda fx_add               ; flash over: put the tint (or nothing) back
 bne @tint
 A8
 stz cgadsub_shadow
 lda #$E0
 sta coldata_shadow
 A16
+
 rts
@tint:
 lda fx_add
 bne +
 rts
+
 A8
 sta cgadsub_shadow
 lda fx_cgw
 sta cgwsel_shadow
 lda fx_cr+1
 and #$1F
 ora #$20
 sta coldata_shadow
 lda fx_cr+3
 and #$1F
 ora #$40
 sta coldata2_shadow
 lda fx_cr+5
 and #$1F
 ora #$80
 sta coldata3_shadow
 A16
 rts

FxQuake:
 .ai16
 ; BG1 / BG2 VOFS = their battle values + the quake
 lda fx_qt
 ora fx_qa
 bne +
 lda fx_vb1
 sta bg1_vofs
 lda fx_vb2
 sta bg2_vofs
 lda #0
 jsl BdQuakeShift
 rts
+
 lda bd_on
 beq @m7
 ; backdrop fights: the whole scene drops d lines every other 2 frames (d = the amplitude rounded to 4, at
 ; least 4; halved for the last 8 frames) and BdQuakeShift moves the sky gradient and parallax tables with BG2,
 ; so the backdrop shakes again without tearing from its sky (FX review r21 P1-2; r19 made it BG1-only)
 stz s_x
 lda fx_qt
 beq @dset
 dec fx_qt
 lda fx_qt
 and #$0002
 beq @dset
 lda fx_qa
 and #$003F
 ldx fx_qt
 cpx #8
 bcs +
 lsr a
+
 clc
 adc #2
 and #$007C
 bne +
 lda #4
+
 cmp #16
 bcc +
 lda #16
+
 sta s_x
@dset:
 lda s_x
 pha
 jsl BdQuakeShift
 pla
 eor #$FFFF
 inc a
 sta s_x
 lda fx_vb2
 clc
 adc s_x
 sta bg2_vofs
 bra @bg1
@m7:
 stz s_x
 lda fx_qt
 beq @nq
 dec fx_qt
 lda fx_qa
 and #$003F               ; ($40: BG1 only, below)
 ldx fx_qt
 cpx #8
 bcs +
 lsr a
+
 sta s_x
 lda fx_qt
 and #$0002
 beq @nq
 lda s_x
 eor #$FFFF
 inc a
 sta s_x
@nq:
 lda fx_vb2
 bit fx_qa - 1            ; (bit 6 of fx_qa's low byte -> V): BG1 only
 bvs +
 clc
 adc s_x
+
 sta bg2_vofs
@bg1:
 lda fx_qt
 bne +
 stz fx_qa
+
 lda fx_vb1               ; (the sink is per line: FX_WAVEV, applied by bt_motion's EmBuild)
 clc
 adc s_x
 sta bg1_vofs
 rts

FxMosaic:
 .ai16
 lda fx_mosn
 beq +
 dec fx_mosn
 lda fx_mos
 clc
 adc fx_mosd
 bpl ++
 lda #0
++
 sta fx_mos
 lda fx_mos
 xba
 and #$00FF
 cmp #16
 bcc ++
 lda #15
++
 asl a
 asl a
 asl a
 asl a
 beq ++
 ora #$0001               ; BG1 (the enemies)
++
 A8
 sta mosaic_shadow
 A16
+
 rts

; fire colours of palette 4 rotate every 3 frames (pale, gold, amber, orange)
FxCycle:
 .ai16
 lda fx_cyc
 beq +
 lda bt_frame
 and #$0003
 bne +
 lda P4 + 5*2
 pha
 lda P4 + 6*2
 sta P4 + 5*2
 lda P4 + 3*2
 sta P4 + 6*2
 lda P4 + 2*2
 sta P4 + 3*2
 pla
 sta P4 + 2*2
 A8
 lda #1
 sta pal_dirty
 A16
+
 rts

; BG1 wave (FX_WAVEH) and sink (FX_WAVEV) tables for the motion engine.
FxWave:
 .ai16
 lda fx_wvn
 ora fx_wva
 ora fx_snkn
 ora fx_snk
 bne +
 rts
+
 ; amplitude: the last 16 frames fade it out (shifts: amp, 1/2, 1/4, 1/8, 1/16)
 lda fx_wvn
 beq @off
 dec fx_wvn
 lda fx_wvn
 cmp #16
 bcc +
 lda #16
+
 eor #$FFFF
 sec
 adc #16                  ; 16 - n
 lsr a
 lsr a
 sta fx_s+14              ; shift 0-4
 lda fx_wva
 xba
 and #$00FF
 bra @build
@off:
 stz fx_wva
 stz fx_s+14
 lda #0
@build:
 sta fx_s+16              ; amplitude (px)
 inc fx_wvp
 inc fx_wvp
 ; sink ramp
 lda fx_snkn
 beq +
 dec fx_snkn
 lda fx_snk
 clc
 adc fx_snkd
 sta fx_snk
+
 ; wave: FX_WAVEH[line] = sin(line*4 + phase) * amp / 128. The products come from a
 ; 128-entry table (FxWaveTable, rebuilt only when the amplitude changes: 64
 ; multiplies a frame cost ~55 lines), lines 0-63 by lookup, then a copy
 lda fx_s+16
 cmp fx_wvt
 beq +
 sta fx_wvt
 jsr FxWaveTable
+
 phb
 pea $7E7E
 plb
 plb
 lda fx_wvp
 lsr a
 tay                      ; table index: (line*4 + phase) / 2
 ldx #0
 lda fx_s+14
 bne @shl
@wl:
 tya
 and #$007F
 tay
 A8
 lda FX_WAVETA,y
 sta FX_WAVEHB,x
 A16
 iny
 iny
 inx
 cpx #64
 bcc @wl
 bra @copy
@shl:                       ; the fade: arithmetic shifts
 tya
 and #$007F
 tay
 A8
 lda FX_WAVETA,y
 phx
 ldx fx_s+14
-
 cmp #$80
 ror a
 dex
 bne -
 plx
 sta FX_WAVEHB,x
 A16
 iny
 iny
 inx
 cpx #64
 bcc @shl
@copy:
 plb
 phb                      ; copy lines 0-63 down the rest (mvn runs upward,
 lda #224-64-1            ; so lines 128+ copy what it just wrote)
 ldx #FX_WAVEH & $FFFF
 ldy #(FX_WAVEH & $FFFF) + 64
 mvn $7E,$7E
 plb
 ; sink: fx_slot's lines move down by fx_snk px
 ldx #0
 lda #0
-
 sta.l FX_WAVEV,x
 inx
 inx
 cpx #224
 bcc -
 lda fx_snk
 xba
 and #$00FF
 beq +
 eor #$FFFF
 inc a
 sta fx_s+10
 ldx fx_slot
 lda b_h,x
 asl a
 asl a
 asl a
 clc
 adc #4
 sta fx_s+8
 lda b_y,x
 tax
-
 cpx #224
 bcs +
 A8
 lda fx_s+10
 sta.l FX_WAVEV,x
 A16
 inx
 dec fx_s+8
 bne -
+
 rts

; FX_WAVET[j] = sin(j*2) * fx_s+16 / 128 (signed bytes, j = 0-127)
FxWaveTable:
 .ai16
 ldx #0
 lda fx_s+16
 bne @t
 A8
-
 sta.l FX_WAVET,x         ; amplitude 0: zeros
 inx
 cpx #128
 bcc -
 A16
 rts
@t:
 txa
 asl a
 tax
 lda.l FxSin,x
 and #$00FF
 sta fx_s+10
 cmp #$80
 bcc +
 eor #$00FF
 inc a
+
 sta $4202
 A8
 lda fx_s+16
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 asl a
 xba
 and #$00FF
 ldy fx_s+10
 cpy #$80
 bcc +
 eor #$FFFF
 inc a
+
 pha
 txa
 lsr a
 tax
 pla
 A8
 sta.l FX_WAVET,x
 A16
 inx
 cpx #128
 bcc @t
 rts

; paltint: fx_slot's palette toward fx_pcol over fx_pn frames
FxPalTint:
 .ai16
 lda fx_pn
 bne +
 rts
+
 ; every 4th frame four steps, the lerp split over two frames (colours 1-7,
 ; then 8-15): one 15-colour lerp plus the palette upload still made one lag
 ; frame per step through Corvane's dim (FX review r4)
 lda bt_frame
 and #$0003
 beq @first
 cmp #1
 beq +
 rts
+
 lda #16                  ; second half: colours 8-15 at the same amount
 sta fx_s+26
 lda #32
 sta fx_s+28
 bra @amt
@first:
 lda fx_pk
 clc
 adc #4
 cmp fx_pn
 bcc +
 lda fx_pn
+
 sta fx_pk
 lda #2                   ; first half: colours 1-7
 sta fx_s+26
 lda #16
 sta fx_s+28
@amt:
 ldx fx_slot
 lda b_flash,x
 bne @chk
 ; amount 0-32
 lda fx_pk
 asl a
 asl a
 asl a
 asl a
 asl a
 sta $4204
 A8
 lda fx_pn
 sta $4206
 A16
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda $4214
 sta t5
 lda fx_pcol
 sta t6
 jsl BtLerpEnemyPalL
@chk:
 lda bt_frame             ; after the second half of the last step: the palette
 and #$0003               ; stays as it is, stop (it used to recompute the full
 beq +                    ; tint every frame for the rest of the fight)
 lda fx_pk
 cmp fx_pn
 bcc +
 stz fx_pn
+
 rts

; ---------------------------------------------------------------------------
; windows (HDMA ch6): effect shapes and death dissolves
; ---------------------------------------------------------------------------
; empty every line of the buffer at fx_wbuf
FxClearLines:
 .ai16
 lda fx_wbuf
 clc
 adc #1
 tax
 ldy #112
-
 lda #$00FF
 sta.l FX_WTBL,x
 sta.l FX_WTBL+2,x
 inx
 inx
 inx
 inx
 dey
 bne -
 inx                      ; skip the second header
 ldy #112
-
 lda #$00FF
 sta.l FX_WTBL,x
 sta.l FX_WTBL+2,x
 inx
 inx
 inx
 inx
 dey
 bne -
 rts

; X = line: X = its entry's offset in the current buffer
FxLineOff:
 .ai16
 txa
 cmp #112
 bcc +
 asl a
 asl a
 adc #2                   ; (carry clear) 1 + 4*line + 1 for the second header
 bra ++
+
 asl a
 asl a
 inc a
++
 clc
 adc fx_wbuf
 tax
 rts

; Put span s_x..s_y (left, right) on line A; window 1 if free, else 2 (merged).
FxSpan:
 .ai16
 cmp fx_lim
 bcc +
 rts
+
 tax
 jsr FxLineOff
 lda.l FX_WTBL,x
 and #$00FF
 cmp #$00FF
 bne @w2
 lda.l FX_WTBL,x          ; still empty (left $FF, right $00)?
 xba
 and #$00FF
 bne @w2
 A8
 lda s_x
 sta.l FX_WTBL,x
 lda s_y
 sta.l FX_WTBL+1,x
 A16
 rts
@w2:
 A8
 lda.l FX_WTBL+3,x
 bne @merge
 lda s_x
 sta.l FX_WTBL+2,x
 lda s_y
 sta.l FX_WTBL+3,x
 A16
 rts
@merge:
 lda s_x
 cmp.l FX_WTBL+2,x
 bcs +
 sta.l FX_WTBL+2,x
+
 lda s_y
 cmp.l FX_WTBL+3,x
 bcc +
 sta.l FX_WTBL+3,x
+
 A16
 rts

; FxSpan for lines A .. fx_s+12 - 1 with one span s_x..s_y, in one loop (a column
; over four targets made 640 FxSpan calls a frame)
FxSpanRun:
 .ai16
 cmp fx_s+12
 bcc +
 rts
+
 tay                      ; Y = line
 tax
 jsr FxLineOff            ; X = its entry
 A8
@l:
 lda.l FX_WTBL,x          ; window 1 empty (left $FF, right $00)?
 cmp #$FF
 bne @w2
 lda.l FX_WTBL+1,x
 bne @w2
 lda s_x
 sta.l FX_WTBL,x
 lda s_y
 sta.l FX_WTBL+1,x
 bra @nx
@w2:
 lda.l FX_WTBL+3,x
 bne @merge
 lda s_x
 sta.l FX_WTBL+2,x
 lda s_y
 sta.l FX_WTBL+3,x
 bra @nx
@merge:
 lda s_x
 cmp.l FX_WTBL+2,x
 bcs +
 sta.l FX_WTBL+2,x
+
 lda s_y
 cmp.l FX_WTBL+3,x
 bcc @nx
 sta.l FX_WTBL+3,x
@nx:
 inx
 inx
 inx
 inx
 iny
 cpy #112
 bne +
 inx                      ; the second header
+
 cpy fx_s+12
 bcc @l
 A16
 rts

; clamp A to 0-255
FxClamp:
 .ai16
 bpl +
 lda #0
 rts
+
 cmp #256
 bcc +
 lda #255
+
 rts

FxWindows:
 .ai16
 A8
 lda fx_h6on
 A16
 and #$00FF
 bne +
 rts
+
 ; anything to draw?
 stz fx_s+26              ; nonzero once a dissolve is running
 ldx #SLOT_ENEMY*2
-
 lda b_fdur,x
 beq +
 inc fx_s+26
+
 inx
 inx
 cpx #NB*2
 bne -
 lda fx_wk                ; a shape owns the windows: dissolves wait (BtUpdateEnemyPals)
 beq +
 stz fx_s+26
+
 lda fx_wk
 ora fx_s+26
 bne @on
 A8
 lda hdmaen_shadow
 and #$BF
 sta hdmaen_shadow
 stz fx_wobj
 stz fx_w12
 stz tmw_shadow
 A16
 rts
@on:
 stz fx_s+30              ; nonzero: this frame's buffer isn't finished (don't show it)
 lda fx_wk
 cmp #W_RAYS
 bne @every
 ; rays are the costliest shape (two 160-line spans): the first frame draws both,
 ; then each pair of frames builds one buffer, ray 1 then ray 2, shown when whole
 inc fx_wt
 lda fx_wt
 cmp #2
 bcc @rboth
 lsr a
 bcs @rodd
 lda fx_wt
 cmp #2
 beq @hold                ; frame 2: frame 1's buffer stays up
 lda #2
 sta fx_s+28
 jsr FxShRays
 bra @sel
@rodd:
 inc fx_s+30
 lda #1
 bra @rnew
@rboth:
 lda #3
@rnew:
 sta fx_s+28
 lda fx_wbuf
 eor #$0400
 sta fx_wbuf
 lda fx_wt                ; each buffer is cleared on its first use only: rays rewrite
 cmp #4                   ; both windows of every line they reach, and never the rest
 bcs +
 jsr FxClearLines
+
 jsr FxShRays
 bra @sel
@hold:
 inc fx_s+30
 bra @sel
@every:
 lda fx_wk                ; the other shapes only grow over their first 8 frames (FxGrow,
 beq +                    ; the column's drop): after that each frame's table would be
 lda fx_wk                ; (the oval grows for OVAL_N frames)
 cmp #W_OVAL
 bne @notoval
 lda fx_wt
 cmp #OVAL_N + 2
 bcs @hold
 bra @build
@notoval:
 lda fx_wt                ; the same, so the last one stays up (columns over four
 cmp #10                  ; targets cost ~4 frames' worth of FxSpan a frame)
 bcs @hold
 bra @build
+
 ; dissolves alone, once one is up: a new table every other frame, cleared on
 ; one frame (not shown) and shredded on the next (clearing 224 lines and
 ; every dying enemy's lines in one frame ran ~130 scanlines over: Archive and
 ; Mire fights dropped to 30 fps for each death, FX review r4)
 A8
 lda hdmaen_shadow
 A16
 and #$0040
 beq @build
 lda bt_frame
 lsr a
 bcc @shred
 lda fx_wbuf
 eor #$0400
 sta fx_wbuf
 jsr FxClearLines
 inc fx_s+30
 bra @sel
@shred:
 inc fx_wt
 jsr FxShredLines
 bra @sel
@build:
 lda fx_wbuf
 eor #$0400
 sta fx_wbuf
 jsr FxClearLines
 inc fx_wt
 lda fx_s+26
 beq +
 jsr FxShredLines
+
 lda fx_wk
 beq @sel
 asl a
 tax
 jsr (FxShapes,x)
@sel:
 ; selects: colour window W1|W2 while a shape runs, BG1 masked while dissolving
 A8
 stz fx_wobj
 lda fx_wk
 beq +
 lda #$A0
 sta fx_wobj
+
 stz fx_w12
 stz tmw_shadow
 lda fx_s+26
 beq +
 lda #$0A
 sta fx_w12
 lda #$01
 sta tmw_shadow
+
 lda hdmaen_shadow
 ora #$40
 sta hdmaen_shadow
 A16
 lda fx_s+30
 bne +
 lda fx_wbuf
 clc
 adc #FX_WTBL & $FFFF
 sta fx_h6ptr
+
 rts

FxShapes:
 .dw 0, FxShColumn, FxShBeam, FxShRays, FxShLetter, FxShOval, FxShCone

; oval: half-width p1, half-height p2, centred on the first target's x and screen line p3, growing from a
; point to full size over OVAL_N frames (Orla's release, Ch8 art r38b: the blend opens out from her heart
; over 24 frames instead of switching on in one)
OVAL_N = 24
FxShOval:                ; (s_x/s_y are fx_s+4/+6: its own values live at fx_s+16..22)
 .ai16
 lda fx_wt                ; growth 0-255
 cmp #OVAL_N
 bcc @g
 lda #255
 bra @gs
@g:
 sta $4202
 A8
 lda #255 / OVAL_N
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
@gs:
 sta fx_s+16               ; g
 A8                       ; current half-height = p2 * g / 256
 sta $4202
 lda fx_wp2
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF
 bne +
 rts                      ; nothing yet
+
 sta fx_s+18               ; ry
 A8
 lda fx_s+16
 sta $4202
 lda fx_wp1
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF
 sta fx_s+20               ; rx
 lda bt_targets
 tax
 lda b_x,x
 sta fx_s+22               ; cx
 lda fx_s+18
 eor #$FFFF
 inc a
 sta fx_s+12              ; dy = -ry .. ry
@line:
 lda.l FX_WP3
 and #$00FF
 clc
 adc fx_s+12
 bmi @next                ; above the screen
 cmp #FX_STAGE_BOT
 bcs @done
 sta fx_s+14              ; line
 lda fx_s+12              ; idx = |dy| * 32 / ry
 bpl +
 eor #$FFFF
 inc a
+
 asl a
 asl a
 asl a
 asl a
 asl a
 sta $4204
 A8
 lda fx_s+18
 sta $4206
 A16
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda $4214
 cmp #33
 bcc +
 lda #32
+
 tax
 A8
 lda.l OvalSq,x           ; half-width = rx * sqrt(1 - (dy/ry)^2)
 sta $4202
 lda fx_s+20
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF
 sta fx_s+8
 lda fx_s+22
 sec
 sbc fx_s+8
 jsr FxClamp
 sta s_x
 lda fx_s+22
 clc
 adc fx_s+8
 jsr FxClamp
 sta s_y
 lda fx_s+14
 jsr FxSpan
@next:
 inc fx_s+12
 lda fx_s+12
 sec
 sbc fx_s+18
 beq @line
 bmi @line
@done:
 rts

OvalSq: .db 255,255,255,254,253,252,250,249,247,245,242,239,236,233,229,225,221,216,211,205,199,192,185,177,169,159,149,137,123,108,89,63,0

; growth 0-255 over the first 8 frames (a multiplier operand: never 256)
FxGrow:
 .ai16
 lda fx_wt
 cmp #8
 bcc +
 lda #255
 rts
+
 xba
 lsr a
 lsr a
 lsr a
 rts

; column of half-width p1 over each target, dropping in from the top
FxShColumn:
 .ai16
 lda fx_wt
 asl a
 asl a
 asl a
 asl a
 asl a                    ; bottom line: 32 px a frame
 sta fx_s+10
 ldy #0
@t:
 cpy bt_ntargets
 bcc +
 rts
+
 phy
 tya
 asl a
 tax
 lda bt_targets,x
 tax
 ; half-width grows over 8 frames
 jsr FxGrow
 sta $4202
 A8
 lda fx_wp1
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF
 sta fx_s+8
 lda b_x,x
 sec
 sbc fx_s+8
 jsr FxClamp
 sta s_x
 lda b_x,x
 clc
 adc fx_s+8
 jsr FxClamp
 sta s_y
 lda fx_s+10              ; lines 0 .. min(bottom, stage, fx_lim)
 cmp #FX_STAGE_BOT
 bcc +
 lda #FX_STAGE_BOT
+
 cmp fx_lim
 bcc +
 lda fx_lim
+
 sta fx_s+12
 lda fx_wp2               ; p2: a shaft that narrows toward the top (Glimmer: the straight-sided pale
 bne @taper               ; rectangle read as a clipped layer, FX review r11 P2-4)
 lda #0
 jsr FxSpanRun
@tnext:
 ply
 iny
 bra @t
@taper:                    ; half-width at line L = fx_s+8 - (b_y - L) / 4 above the target's top, at least 2
 lda b_x,x
 sta fx_s+18
 lda b_y,x
 sta fx_s+20
 stz fx_s+16
-
 lda fx_s+16
 cmp fx_s+12
 bcs @tnext
 lda fx_s+20
 sec
 sbc fx_s+16
 bpl +
 lda #0
+
 lsr a
 lsr a
 eor #$FFFF
 sec
 adc fx_s+8               ; fx_s+8 - shrink
 cmp #2
 bpl +
 lda #2
+
 sta fx_s+22
 lda fx_s+18
 sec
 sbc fx_s+22
 jsr FxClamp
 sta s_x
 lda fx_s+18
 clc
 adc fx_s+22
 jsr FxClamp
 sta s_y
 lda fx_s+16
 jsr FxSpan
 inc fx_s+16
 bra -

; letterbox: a bar p1 lines high from the top of the screen down (the status box
; is the bottom bar: a bar over the stage cut the party's feet, FX review r3)
FxShLetter:
 .ai16
 jsr FxGrow
 sta $4202
 A8
 lda fx_wp1
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF
 sta fx_s+8
 stz s_x
 lda #255
 sta s_y
 lda #0
-
 cmp fx_s+8
 bcs +
 pha
 jsr FxSpan
 pla
 inc a
 bra -
+
 rts

; beam from the caster to the first target: a band p1..p2 px thick (p2 at the
; target), every line between them spanning caster x .. target x
FxShBeam:
 .ai16
 lda bt_ntargets
 bne +
 rts
+
 ldx bt_cur
 jsr FxCentre
 lda s_x
 sta fx_s+8               ; caster x
 lda s_y
 sta fx_s+10              ; caster y
 ldx bt_targets
 jsr FxCentre             ; target in s_x / s_y
 ; x span: between the two (beam grows from the caster over 8 frames)
 lda s_x
 cmp fx_s+8
 bcc +
 ; target right of caster
 lda fx_s+8
 sta fx_s+20
 lda s_x
 clc
 adc #16
 sta fx_s+22
 bra ++
+
 sec
 sbc #16
 sta fx_s+20
 lda fx_s+8
 sta fx_s+22
++
 lda fx_s+20
 jsr FxClamp
 sta s_x
 lda fx_s+22
 jsr FxClamp
 sta fx_s+22
 lda s_y                  ; lines: target y +- p2, caster y +- p1 (the band)
 sec
 sbc fx_wp2
 sta fx_s+18
 lda fx_s+10
 sec
 sbc fx_wp1
 cmp fx_s+18
 bcs +
 sta fx_s+18
+
 lda s_y
 clc
 adc fx_wp2
 sta s_n
 lda fx_s+10
 clc
 adc fx_wp1
 cmp s_n
 bcc +
 sta s_n
+
 lda fx_s+22
 sta s_y
 lda fx_s+18
 bpl +
 lda #0
+
-
 cmp s_n
 bcs +
 pha
 jsr FxSpan
 pla
 inc a
 bra -
+
 rts

; two rays from a point above the targets' centre, swinging (p1 = speed)
FxShRays:
 .ai16
 jsr FxTargetsMid        ; s_x = middle x
 lda s_x
 sta fx_s+8
 lda fx_wt
 ora #1                   ; ray 1 and ray 2 are built on frames 2n+1, 2n+2: one phase
 sta $4202
 A8
 lda fx_wp1
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 asl a
 asl a
 and #$00FF
 sta fx_s+10              ; phase
 ; lines drawn: min(fx_lim, FX_STAGE_BOT)
 lda fx_lim
 cmp #FX_STAGE_BOT
 bcc +
 lda #FX_STAGE_BOT
+
 sta fx_s+24
 ; Ray 1 slopes by sin(phase) from the apex, ray 2 by -sin: mirror images about
 ; the middle, so one pass computes both (ray 2's edges = 2*mid - ray 1's) and
 ; writes W1 and W2 of two lines a step. fx_s+28: 1 = lines 0-75 (fx_racc keeps
 ; the offset for the rest), 2 = lines 76 on, 3 = all (GOTCHAS "Battle effects")
 lda fx_s+10
 tax
 lda.l FxSin,x
 and #$00FF
 cmp #$80
 bcc +
 ora #$FF00
+
 asl a
 asl a
 sta fx_s+22               ; x offset (8.8) per two lines
 lda fx_s+8
 asl a
 sta fx_s+14               ; 2 * mid
 lda fx_s+28
 lsr a
 bcc @second
 stz fx_s+12               ; line
 stz fx_s+20               ; offset 8.8
 lda fx_s+28
 and #2
 bne +
 lda #76
 cmp fx_s+24
 bcc ++
+
 lda fx_s+24
++
 sta fx_s+18               ; end line
 bra @go
@second:
 lda #76
 sta fx_s+12
 lda fx_racc
 sta fx_s+20
 lda fx_s+24
 sta fx_s+18
@go:
 ldx fx_s+12
 cpx fx_s+18
 bcc +
 rts
+
 jsr FxLineOff             ; X = the line's W1 bytes
@line:
 lda fx_s+20
 clc
 adc fx_s+22
 sta fx_s+20
 xba
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc fx_s+8
 sta fx_s+16               ; centre
 lda fx_s+12
 lsr a
 lsr a
 lsr a
 clc
 adc #2
 sta fx_s+4               ; half-width 2 + y/8
 ; ray 1: L = c - w, R = c + w (clamped), W1 = L | R << 8
 lda fx_s+16
 clc
 adc fx_s+4
 sta fx_s+6               ; R1 unclamped
 bpl +
 lda #0
+
 cmp #256
 bcc +
 lda #255
+
 xba
 sta fx_s+0                ; R1 << 8
 lda fx_s+16
 sec
 sbc fx_s+4
 sta fx_s+2                ; L1 unclamped
 bpl +
 lda #0
+
 cmp #256
 bcc +
 lda #255
+
 ora fx_s+0
 sta.l FX_WTBL,x
 sta.l FX_WTBL+4,x
 ; ray 2: L = 2mid - R1, R = 2mid - L1
 lda fx_s+14
 sec
 sbc fx_s+2
 bpl +
 lda #0
+
 cmp #256
 bcc +
 lda #255
+
 xba
 sta fx_s+0
 lda fx_s+14
 sec
 sbc fx_s+6
 bpl +
 lda #0
+
 cmp #256
 bcc +
 lda #255
+
 ora fx_s+0
 sta.l FX_WTBL+2,x
 sta.l FX_WTBL+6,x
 txa
 clc
 adc #8
 tax
 lda fx_s+12
 inc a
 inc a
 sta fx_s+12
 cmp #112
 bne +
 inx                       ; the second header
+
 cmp fx_s+18
 bcc @line
 lda fx_s+20
 sta fx_racc
 rts

; s_x = middle of the targets (x)
FxTargetsMid:
 .ai16
 stz s_x
 ldy #0
-
 cpy bt_ntargets
 bcs +
 tya
 asl a
 tax
 lda bt_targets,x
 tax
 lda b_x,x
 clc
 adc s_x
 sta s_x
 iny
 bra -
+
 lda bt_ntargets
 bne +
 rts
+
 sta s_n
 lda s_x
 jsr FxDivS               ; (the quotient comes back in A: it used to be left
 sta s_x                  ; there, so rays and cones sat at the SUM of the x's)
 rts

; cone: a circle of radius p1*2 on the targets' middle; the tint is kept out of
; it (script CGWSEL $20), so the world darkens around the victims
FxShCone:
 .ai16
 jsr FxTargetsMid
 lda s_x
 sta fx_s+8
 ldx bt_targets
 jsr FxCentre
 lda s_y
 sta fx_s+10              ; centre y
 jsr FxGrow
 sta $4202
 A8
 lda fx_wp1
 asl a
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF
 bne +
 rts
+
 sta fx_s+22               ; radius
; circle of radius fx_s+22 at (fx_s+8, fx_s+10) into the window table
FxIrisRows:
 .ai16
 ; Every band (2 lines) of the iris table: bands cb +- k (d = 2k lines from the
 ; centre) get half-width hw, the largest with hw^2 <= r^2 - d^2, kept by
 ; D = r^2 - d^2 - hw^2 >= 0 (adds only: the old per-line divide + multiply
 ; took more than a frame at radius 200, so the iris ran at 30 fps; one line per
 ; entry still took ~220 lines). Bands past the radius get an empty window.
 lda fx_s+10
 lsr a
 sta fx_s+10              ; centre band (0-111)
 cmp #56
 bcs +
 eor #$FFFF
 sec
 adc #111
+
 sta fx_s+20              ; last k with a band on screen
 lda fx_s+22
 sta fx_s+12              ; hw = r
 stz fx_s+14              ; k = 0
 stz fx_s+16              ; D = 0
@d:
 lda fx_s+14
 beq @calc
 asl a                    ; d = 2k
 cmp fx_s+22
 beq +
 bcs @empty
+
 asl a                    ; D -= d^2 - (d-2)^2 = 8k - 4
 asl a
 sec
 sbc #4
 eor #$FFFF
 sec
 adc fx_s+16
 sta fx_s+16
@w:
 lda fx_s+16
 bpl @calc
 lda fx_s+12              ; D += 2hw - 1, hw--
 asl a
 dec a
 clc
 adc fx_s+16
 sta fx_s+16
 dec fx_s+12
 bra @w
@calc:
 lda fx_s+8
 clc
 adc fx_s+12
 cmp #256
 bcc +
 lda #255
+
 xba                      ; right in the high byte
 sta fx_s+24
 lda fx_s+8
 sec
 sbc fx_s+12
 bpl +
 lda #0
+
 cmp #256
 bcc +
 lda #255
+
 ora fx_s+24
 bra @put
@empty:
 lda #$00FF               ; left 255, right 0: nothing inside
@put:
 sta fx_s+24
 lda fx_s+10
 clc
 adc fx_s+14
 jsr @band
 lda fx_s+14
 beq +
 lda fx_s+10
 sec
 sbc fx_s+14
 jsr @band
+
 inc fx_s+14
 lda fx_s+20
 cmp fx_s+14
 bcs @d
 lda fx_s+10              ; (the centre line again for the next frame)
 asl a
 sta fx_s+10
 rts
@band:
 cmp #112
 bcs @off                 ; (negative bands too)
 sta fx_s+26
 asl a
 adc fx_s+26              ; band * 3 (no carry: < 336)
 adc fx_wbuf
 tax
 lda fx_s+24
 sta.l FX_WTBL+1,x
@off:
 rts

; Death dissolves: every enemy with b_fdur hides its lines in order.
FxShredLines:
 .ai16
 ldx #SLOT_ENEMY*2
@e:
 lda b_fdur,x
 bne +
 jmp @next
+
 phx
 ; progress 0-256 over the dissolve (b_fade counts down from b_fdur)
 lda b_fade,x
 cmp b_fdur,x
 bcc +
 lda b_fdur,x
+
 eor #$FFFF
 sec
 adc b_fdur,x            ; done frames
 xba
 sta $4204
 A8
 lda b_fdur,x
 sta $4206
 A16
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda $4214
 sta fx_s+18               ; p
 ; x span: the picture +- 8 px
 lda b_tx,x
 asl a
 asl a
 asl a
 sec
 sbc #8
 jsr FxClamp
 sta s_x
 lda b_tx,x
 clc
 adc b_w,x
 asl a
 asl a
 asl a
 clc
 adc #8
 jsr FxClamp
 sta s_y
 lda b_h,x
 asl a
 asl a
 asl a
 clc
 adc #8
 sta fx_s+22               ; lines
 sta fx_s+10              ; lines left
 lda b_fmode,x
 and #$0003
 sta fx_s+8               ; mode
 cmp #3
 bne +
 ; mode 3 (a sinking boss): everything below its feet is hidden
 lda b_h,x
 asl a
 asl a
 asl a
 clc
 adc b_y,x
 ldy fx_lim
 phy
 ldy #224                 ; to the screen bottom: the body slides below the stage
 sty fx_lim
-
 cmp #224
 bcs ++
 pha
 jsr FxSpan
 pla
 inc a
 bra -
++
 ply
 sty fx_lim
 plx
 jmp @next
+
 lda b_y,x
 sec
 sbc #4                   ; the motion bob can lift it a little
 bpl +
 lda #0
+
 sta fx_s+20               ; line
 sta fx_s+16                 ; top
 lda #$FFFF
 sta fx_shrun              ; no run of hidden lines open
 ; 0-256 down the picture, kept by adding a step a line (a divide per line per
 ; dissolving enemy put three dissolves at 30 fps: Archive fights, FX review r4)
 lda #$FFFF
 sta $4204
 A8
 lda fx_s+22               ; lines (<= 255)
 sta $4206
 A16
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda $4214
 sta fx_shstp
 stz fx_shacc
 lda fx_s+8
 cmp #2
 bne @l
 ; bottom up: count down from 256, starting at the first line that can be
 ; hidden (3/4 of its position < p: position < p*4/3); the lines above it stay
 lda fx_s+18
 cmp #255
 bcs ++
 A8
 sta $4202
 lda #85                   ; p/3 = p*85/256
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF
 clc
 adc fx_s+18
 cmp #255
 bcc +
++
 lda #255
+
 sta fx_s+12               ; k: positions >= k are kept for sure
 xba
 ora #$00FF
 sta fx_shacc
 lda #255
 sec
 sbc fx_s+12
 beq @l                    ; nothing to skip
 A8
 sta $4202
 lda fx_s+22
 sta $4203
 A16
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF                ; lines above k
 cmp fx_s+10
 bcc +
 jmp @done                 ; (rounding: never all of them)
+
 sta fx_s+12
 clc
 adc fx_s+20
 sta fx_s+20
 lda fx_s+10
 sec
 sbc fx_s+12
 sta fx_s+10
@l:
 ; hidden lines are gathered into runs for FxSpanRun (FxSpan a line cost
 ; ~1.5 scanlines: a big enemy's dissolve took 150 a frame, FX review r4);
 ; a line is hidden when 3/4 of its position + a 0-63 ragged edge < p, so
 ; only the band within 63 of p needs the hash
 ldy fx_s+8
 beq @rag
 lda fx_shacc
 xba
 and #$00FF               ; 0-255 down the picture (up, bottom-up)
 lsr a
 sta fx_s+12
 lsr a
 clc
 adc fx_s+12              ; * 3/4
 cmp fx_s+18
 bcs @keep                ; past p even with no edge
 sta fx_s+14
 adc #63
 cmp fx_s+18
 bcs @rag
 ; under p even with the full edge: bottom up, every line below is too
 cpy #2
 bne @hide
 lda fx_shrun
 bpl +
 lda fx_s+20
 sta fx_shrun
+
 lda fx_s+20
 clc
 adc fx_s+10
 sta fx_s+20
 bra @done
@rag:
 lda fx_s+20
 clc
 adc 1,s                  ; mix in the slot
 and #$00FF
 tax
 lda.l FxHash,x
 and #$00FF
 ldy fx_s+8
 beq @cmp
 lsr a
 lsr a
 clc
 adc fx_s+14              ; 0-63 ragged edge on top
@cmp:
 cmp fx_s+18
 bcs @keep
@hide:
 lda fx_shrun
 bpl @step                ; a run is open
 lda fx_s+20
 sta fx_shrun
 bra @step
@keep:
 jsr @flush
@step:
 lda fx_s+8                ; the position, a line on
 cmp #2
 beq +
 lda fx_shacc
 clc
 adc fx_shstp
 bcc ++
 lda #$FFFF
 bra ++
+
 lda fx_shacc
 sec
 sbc fx_shstp
 bcs ++
 lda #0
++
 sta fx_shacc
 inc fx_s+20
 dec fx_s+10
 beq @done
 jmp @l
@done:
 jsr @flush
 plx
@next:
 inx
 inx
 cpx #NB*2
 beq +
 jmp @e
+
 rts
; the open run of hidden lines (fx_shrun ..) ends before line fx_s+20 (or fx_lim)
@flush:
 lda fx_shrun
 bmi +
 lda fx_s+20
 cmp fx_lim
 bcc ++
 lda fx_lim
++
 sta fx_s+12
 lda fx_shrun
 jsr FxSpanRun
 lda #$FFFF
 sta fx_shrun
+
 rts
