; ---------------------------------------------------------------------------
; Lantern light for dark maps (map flag 'dark'): a circle of normal colour
; around the player, everything else darkened by subtractive colour math.
; HDMA channel 3 writes WH0/WH1 (window 1) every line from a WRAM table that
; is rebuilt each frame (double buffered); the colour window prevents colour
; math inside the circle.
; ---------------------------------------------------------------------------
LIGHT_RO   = 84            ; outer circle: dim ring out to here, black beyond
LIGHT_RI   = 56            ; inner circle: full light
LIGHT_DARK = 8             ; fixed colour subtracted outside the light
LIGHT_DIM  = 7             ; 'dim' maps: subtracted outside the inner circle, walls still read
CLOUD_TBL  = $7E2800       ; cloud shadows: two $400-byte buffers ($2800, $2C00)
CLOUD_R    = 4             ; colour subtracted inside a cloud shadow (cool: more red off)
CLOUD_G    = 3
CLOUD_B    = 2
CAUSTIC_R  = 1             ; colour added inside the caustic light (map flag 'caustic'; art r4: fainter, it also lies on the stone landings)
CAUSTIC_G  = 5
CAUSTIC_B  = 4
; light shaft (map flag 'shaft' = 32, the nave): a band of light leaning down
; to the left from the breach, colour-math ADD inside window 1
SHAFT_X0   = 456           ; world x of the band's left edge at world y 0
SHAFT_W    = 44            ; band width (px)
SHAFT_Y0   = 256           ; world rows lit: from the breach ...
SHAFT_Y1   = 560           ; ... to the floor in front of the west pews
SHAFT_R    = 5             ; colour added inside the shaft (warm)
SHAFT_G    = 4
SHAFT_B    = 1
SUN_R      = 4             ; colour added inside a sunlight shaft (maps in tools/art/shafts.py)
SUN_G      = 3
SUN_B      = 1
; night maps (flag 'night' = 8): colour = c / 2 + fixed / 2 on BG1 BG2 OBJ
NIGHT_R    = 4             ; lift toward a deep blue-grey
NIGHT_G    = 7
NIGHT_B    = 16
DAWN_R     = 12            ; Fort Corvane after the signal: a paler grey-violet
DAWN_G     = 11
DAWN_B     = 16
; fog maps (flag 'fog' = 128, the Mire Light): the dark map's two lantern
; circles, but outside the inner circle colour math ADDS a grey that
; HDMA ch2 rewrites every 2 lines (rolling fog banks, FogBands). The fog's
; thickness (fog_lv) = the map's unlit marker lamps (FogMaps, build/fog.inc
; from tools/art/fog.py): 2+ thick (BG masked outside the outer circle, so
; only the fog shows there: colour 0 is set to FOG_C0), 1 thin (no mask:
; the whole scene washed pale by the fog), 0 clear (a lit map).
LIGHT_ROWS = $7E3000       ; LightBuild: the lantern's WH0-WH3 by |dy| (85 rows x 4 bytes)
LKEY_CX    = $7E3180       ; LightBuild: centre and flicker of the last build ($FFFF = rebuild)
LKEY_CY    = $7E3182
LKEY_FL    = $7E3184
LROWS_A    = LIGHT_ROWS & $FFFF   ; (absolute, DB = $7E)
LKCX_A     = LKEY_CX & $FFFF
LKCY_A     = LKEY_CY & $FFFF
LKFL_A     = LKEY_FL & $FFFF
CLOUD_A    = CLOUD_TBL & $FFFF
FOG_TBL    = $7E3400       ; fog banks: two $200 buffers (the old lantern table)
FOG_C0     = (6 << 10) | (8 << 5) | 6   ; backdrop behind thick fog (BGR): a dark green-grey. Art r4: one even step above
                           ; the fog-lifted ring (was 7/9/6 + banks to 5: a hard bright wall at the outer circle)
FOG_C0D    = (3 << 10) | (5 << 5) | 4      ; fog_lv 3 (no lamp lit): deeper, so 3 / 2 / 1 lamps out read as clear steps
NPOOL_R    = 7             ; a lamp's pool of light on a baked-night map (warm firelight)
NPOOL_G    = 4
NPOOL_B    = 1
BDAWN_R    = 3             ; a baked-night map after the signal: a small lift
BDAWN_G    = 3
BDAWN_B    = 5

; Turn the light on or off to match the current map's flags (and re-apply a
; scripted flood on top, field/water.asm).
LightRestore:
 jsl LightRestoreCore
 jsl WaterRestore
 jsl BeamRestore         ; the yard searchlight (beam.asm), after the night tint
 jsl StormRestore        ; rain and lightning (storm.asm)
 jsl ClockRestore        ; the Deep Clock's tick and Mira's dark (clockfx.asm)
 jsl StageLight          ; a cutscene's lighthouse beam or tint on top (stage.asm)
 jsl HwRestore           ; glow, aurora, swell, letterbox (hwfx.asm)
 rtl

LightRestoreCore:
 php
 A8
 lda #$FF                ; the next LightBuild rebuilds whatever it finds (LKEY_CX = $FFFF)
 sta.l LKEY_CX
 sta.l LKEY_CX+1
 stz tmw_shadow          ; window masking only on dark maps (set in @dark)
 stz fog_lv
 lda hdmaen_shadow       ; ch2 off: @fog turns it on for fog banks, and
 and #$FB                ; WaterRestore (after this) for a flood
 sta hdmaen_shadow
 lda map_flags
 bpl +
 jsr FogLevel            ; fog map: thickness from its unlit marker lamps
 sta fog_lv
 lda fog_lv              ; (FogLevel's plp left the caller's flags: test again)
 beq +
 jmp @dark
+
 lda fog_was             ; leaving a fog map: backdrop colour 0 back to black
 beq +
 stz fog_was
 stz pal_buf
 stz pal_buf+1
 lda #1
 sta pal_dirty
+
 lda map_flags
 and #$04
 bne @dark
 lda #0
 jsl LightVoid           ; this map is lit: void colours back from ROM
 A8
 lda map_flags
 and #$08
 beq @off
 jsl NightBaked          ; the night already in the palettes (Fort Corvane, the Shoals)?
 bcc +
 jmp @baked
+
 ; night: everything but the text layer goes half-bright and is lifted
 ; toward a blue-grey (half ADD of a fixed colour: c / 2 + fixed / 2). Values
 ; keep their order, so detail survives where the old subtract crushed the
 ; darks to black, and sprites in palettes 4-7 (the leader and the map's
 ; first NPCs; sprite palettes are n XOR 4) are tinted with the scene.
 ; After the signal at Fort Corvane (F_SIGNAL_DONE) the night maps use a
 ; paler dawn: a brighter grey-violet lift.
 lda hdmaen_shadow
 and #$F7
 sta hdmaen_shadow
 stz cgwsel_shadow
 lda #$73                ; half add: BG1 BG2 OBJ backdrop
 sta cgadsub_shadow
 A16
 lda #F_SIGNAL_DONE
 jsl TestFlag
 A8
 bne @dawn
 lda #$20 | NIGHT_R
 sta coldata_shadow
 lda #$40 | NIGHT_G
 sta coldata2_shadow
 lda #$80 | NIGHT_B
 sta coldata3_shadow
 plp
 rtl
@dawn:
 lda #$20 | DAWN_R
 sta coldata_shadow
 lda #$40 | DAWN_G
 sta coldata2_shadow
 lda #$80 | DAWN_B
 sta coldata3_shadow
 plp
 rtl
@dark:
 lda fog_lv
 beq +
 jmp @fog
+
 stz coldata2_shadow
 stz coldata3_shadow
 lda #$04                ; four registers every line: WH0-WH3
 sta $4330
 lda #$26
 sta $4331
 lda #$7E
 sta $4334
 lda #$33                ; BG1, BG2: window 1, inverted (masked outside it)
 sta W12SEL
 lda #$83                ; OBJ: window 1 inverted; colour window = window 2
 sta WOBJSEL
 lda #$13                ; TMW: mask BG1 BG2 OBJ outside the outer circle
 sta tmw_shadow
 lda #$20                ; prevent colour math inside the colour window
 sta cgwsel_shadow
 lda #$B3                ; subtract: BG1 BG2 OBJ backdrop (not BG3 text)
 sta cgadsub_shadow
 lda #$E0 | LIGHT_DARK
 sta coldata_shadow
 lda map_flags+1         ; map flag 'dim' (8192): ambient light instead of black past the
 and #$20                ; lantern (Gull Cave 2-3, early-art r4): no mask, a softer subtract
 beq +
 stz tmw_shadow
 lda #$E0 | LIGHT_DIM
 sta coldata_shadow
+
 lda #1
 jsl LightVoid           ; the void goes black (see LightVoid)
 jsl LightBuild
 A8
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 plp
 rtl
@fog:
 ; the dark map's windows (see @dark) with fog colours: HDMA ch2 writes
 ; COLDATA every 4 lines (FogBands); add on BG1 BG2 OBJ backdrop
 lda #$04
 sta $4330
 lda #$26
 sta $4331
 lda #$7E
 sta $4334
 sta $4324
 lda #$02                ; ch2: COLDATA written twice a line: green, then red + blue (a green-grey fog)
 sta $4320
 lda #$32
 sta $4321
 lda #$33
 sta W12SEL
 lda #$83
 sta WOBJSEL
 lda fog_lv              ; thick: mask BG1 BG2 outside the outer circle (OBJ
 cmp #2                  ; stays: wisps and lamps show through the fog)
 lda #$03
 bcs +
 lda #0                  ; thin: no mask
+
 sta tmw_shadow
 lda #$20                ; no colour math inside the inner circle
 sta cgwsel_shadow
 lda #$33                ; add: BG1 BG2 OBJ backdrop (fog lifts toward white)
 sta cgadsub_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 lda #$E0 | 12
 sta coldata_shadow
 lda fog_lv              ; all three lamps out: a deeper backdrop (each lamp a clear step)
 cmp #3
 A16                     ; (rep keeps the carry)
 lda #FOG_C0
 bcc +
 lda #FOG_C0D
+
 sta pal_buf
 A8
 lda #1
 sta pal_dirty
 sta fog_was
 lda #1
 jsl LightVoid
 jsl LightBuild
 A8
 lda hdmaen_shadow
 ora #$0C                ; ch3 windows + ch2 fog banks
 sta hdmaen_shadow
 plp
 rtl
@off:
 lda map_flags
 and #$20
 bne @shaft
 lda map_flags
 and #$10
 beq +
 jmp @clouds
+
 jsr ShaftFind           ; a lit map with light shafts (tools/art/shafts.py)?
 bcc +
 jmp @sun
+
@plain:
 stz coldata2_shadow
 stz coldata3_shadow
 lda hdmaen_shadow
 and #$F7
 sta hdmaen_shadow
 stz cgwsel_shadow
 stz cgadsub_shadow
 lda #$E0
 sta coldata_shadow
 plp
 rtl
@baked:
 ; a night map whose tileset has the night baked into its palettes: colour
 ; math is free, so the lamps light pools of warm light around them (the
 ; map's shafts.py entries, drawn like sunlight shafts) and sprites are lit as
 ; they walk through them. After the signal (F_SIGNAL_DONE) the lamps pale in
 ; a small dawn lift over the whole screen instead.
 A16
 lda #F_SIGNAL_DONE
 jsl TestFlag
 A8
 bne @bdawn
 jsr ShaftFind
 bcs @bpool
 jmp @plain
@bpool:
 ; the lamps' pools: the sunlight-shaft machinery with a warm firelight colour
 lda #$04
 sta $4330
 lda #$26
 sta $4331
 lda #$7E
 sta $4334
 lda #$A0                ; colour window = window 1 OR window 2
 sta WOBJSEL
 stz $212B               ; WOBJLOG: OR
 lda #$10                ; colour math only inside the colour window
 sta cgwsel_shadow
 lda #$13                ; add: BG1 BG2 OBJ (not BG3 text, not the backdrop)
 sta cgadsub_shadow
 lda light_sun
 clc
 adc #$20 | NPOOL_R
 sta coldata_shadow
 lda light_sun
 clc
 adc #$40 | NPOOL_G
 sta coldata2_shadow
 lda #$80 | NPOOL_B
 sta coldata3_shadow
 jsl LightBuild
 A8
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 plp
 rtl
@bdawn:
 lda hdmaen_shadow
 and #$F7
 sta hdmaen_shadow
 stz cgwsel_shadow
 lda #$33                ; add: BG1 BG2 OBJ backdrop
 sta cgadsub_shadow
 lda #$20 | BDAWN_R
 sta coldata_shadow
 lda #$40 | BDAWN_G
 sta coldata2_shadow
 lda #$80 | BDAWN_B
 sta coldata3_shadow
 plp
 rtl
@sun:
 ; light shafts (art r5 R7): sunlight from the tower's windows falls across the
 ; floor. Same machinery as the clouds (windows 1 and 2 from HDMA ch3, colour
 ; math only inside them) but static, map-anchored shapes (CloudBuild with
 ; light_set != 0) and a warm ADD.
 lda #$04
 sta $4330
 lda #$26
 sta $4331
 lda #$7E
 sta $4334
 lda #$A0                ; colour window = window 1 OR window 2
 sta WOBJSEL
 stz $212B               ; WOBJLOG: OR
 lda #$10                ; prevent colour math outside the colour window
 sta cgwsel_shadow
 lda #$13                ; add: BG1 BG2 OBJ (not BG3 text, not the backdrop)
 sta cgadsub_shadow
 lda light_sun           ; per-map extra brightness (shafts.py BRIGHT)
 clc
 adc #$20 | SUN_R
 sta coldata_shadow
 lda light_sun
 clc
 adc #$40 | SUN_G
 sta coldata2_shadow
 lda light_sun
 clc
 adc #$80 | SUN_B
 sta coldata3_shadow
 jsl LightBuild
 A8
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 plp
 rtl
@shaft:
 ; a static light shaft: window 1 from HDMA ch3 (same table format as the
 ; clouds), colour math ADD only inside it
 lda #$04
 sta $4330
 lda #$26
 sta $4331
 lda #$7E
 sta $4334
 lda #$A0
 sta WOBJSEL
 stz $212B
 lda #$10                ; prevent colour math outside the colour window
 sta cgwsel_shadow
 lda #$33                ; add: BG1 BG2 OBJ backdrop (not BG3 text)
 sta cgadsub_shadow
 lda #$20 | SHAFT_R
 sta coldata_shadow
 lda #$40 | SHAFT_G
 sta coldata2_shadow
 lda #$80 | SHAFT_B
 sta coldata3_shadow
 jsl LightBuild
 A8
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 plp
 rtl
@clouds:
 ; drifting cloud shadows: windows 1 and 2 from HDMA ch3 (DMAP 4: WH0-WH3
 ; every line), colour math (a small subtract) only inside the windows
 A16
 stz light_set           ; shape set 0: the clouds
 A8
 lda #$04
 sta $4330
 lda #$26
 sta $4331
 lda #$7E
 sta $4334
 lda #$A0                ; colour window = window 1 OR window 2
 sta WOBJSEL
 stz $212B               ; WOBJLOG: OR
 lda #$10                ; prevent colour math outside the colour window
 sta cgwsel_shadow
 lda #$B3                ; subtract: BG1 BG2 OBJ backdrop (not BG3 text)
 sta cgadsub_shadow
 lda #$20 | CLOUD_R
 sta coldata_shadow
 lda #$40 | CLOUD_G
 sta coldata2_shadow
 lda #$80 | CLOUD_B
 sta coldata3_shadow
 lda map_flags+1
 and #$02
 beq +
 ; 'caustic' (the Drowned Stair): the same drifting shapes are the sun coming
 ; down through the held sea, so they ADD a sea-green light, and CloudBuild
 ; wobbles each row's edges so they shake like light through moving water
 A16                     ; (Ch7 art r2) its own shapes: small ripples, not the cloud plates
 lda #CausticSet
 sta light_set
 lda #CausticLen
 sta light_len
 A8
 lda #$33                ; add: BG1 BG2 OBJ backdrop
 sta cgadsub_shadow
 lda #$20 | CAUSTIC_R
 sta coldata_shadow
 lda #$40 | CAUSTIC_G
 sta coldata2_shadow
 lda #$80 | CAUSTIC_B
 sta coldata3_shadow
+
 jsl LightBuild
 A8
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 plp
 rtl

; Carry set if the current tileset has the night baked into its palettes
; (TsNightTable, tools/art/build_tilesets.py). Keeps A, X, Y.
NightBaked:
 php
 AI16
 pha
 phx
 ldx tileset_id
 A8
 lda.l TsNightTable,x
 A16
 beq @no
 plx
 pla
 plp
 sec
 rtl
@no:
 plx
 pla
 plp
 clc
 rtl

; Look the current map up in ShaftMaps (build/shafts.inc). Carry set and
; light_set = its shape set * 32 if it has light shafts. Called with A8.
ShaftFind:
 php
 AI16
 phy
 ldx #0
-
 lda.l ShaftMaps,x
 cmp #$FFFF
 beq @no
 cmp map_id
 beq @yes
 inx
 inx
 inx
 inx
 inx
 inx
 bra -
@yes:
 lda.l ShaftMaps+2,x
 sta light_set
 lda.l ShaftMaps+4,x
 sta light_sun
 lda #32
 sta light_len
 ; a light-beam map (Veil Lantern, shafts.py BEAMS)? Its set is base + state * stride,
 ; the state being one bit per mirror flag that is set
 ldx #0
-
 lda.l BeamMaps,x
 cmp #$FFFF
 beq @done
 cmp map_id
 beq @beam
 txa
 clc
 adc #14
 tax
 bra -
@beam:
 lda.l BeamMaps+4,x
 sta light_len               ; stride = bytes per state
 lda #0
 sta light_mg                ; state
 lda.l BeamMaps+12,x
 jsr @bit
 lda.l BeamMaps+10,x
 jsr @bit
 lda.l BeamMaps+8,x
 jsr @bit
 lda.l BeamMaps+6,x
 jsr @bit
 lda.l BeamMaps+2,x          ; base offset
 ldy light_mg
 beq +
-
 clc
 adc light_len
 dey
 bne -
+
 sta light_set
@done:
 ply
 plp
 sec
 rts
; light_mg = light_mg * 2 + (flag A set), $FFFF = no flag (adds 0)
@bit:
 asl light_mg
 cmp #$FFFF
 beq +
 jsl TestFlag
 beq +
 inc light_mg
+
 rts
@no:
 ply
 plp
 clc
 rts

; Void colours of the current tileset (TsVoidTable, tools/art/build_tilesets.py:
; up to 4 CGRAM indices per tileset, 0 = none): colours used only by the
; out-of-map wall mass. A = 1: set them black (dark maps: colour math is off
; inside the lantern circle, so otherwise the void shows as a grey disc
; around the player). A = 0: copy them back from the tileset's ROM palette
; (a lit map that shares the tileset, so no LoadTileset ran).
LightVoid:
 php
 AI16
 and #$00FF
 sta light_vm
 lda tileset_id
 asl a
 asl a
 asl a
 tax
 lda.l TilesetTable+5,x
 sta light_vp
 lda.l TilesetTable+6,x
 sta light_vp+1
 lda tileset_id
 asl a
 asl a
 tax
 lda #4
 sta light_l
-
 lda.l TsVoidTable,x
 and #$00FF
 beq +
 asl a
 tay                     ; pal_buf offset (colour * 2)
 lda #0
 ldx light_vm
 bne @set
 phy
 tya
 sec
 sbc #32                 ; the ROM palette starts at colour 16
 tay
 lda [light_vp],y
 ply
@set:
 sta pal_buf,y
 lda tileset_id          ; X was reused: recompute it
 asl a
 asl a
 clc
 adc #4
 sec
 sbc light_l
 tax
+
 inx
 dec light_l
 bne -
 A8
 lda #1
 sta pal_dirty
 plp
 rtl

; Build the window table for the player's screen position into the back
; buffer and publish it for the NMI.
LightBuild:
 php
 A8
 lda fog_lv
 bne +
 lda map_flags
 and #$04
 bne +
 lda map_flags
 and #$20
 beq ++
 plp
 jml ShaftBuild          ; lit map with the 'shaft' flag
++
 plp
 jml CloudBuild          ; lit map with the 'clouds' flag
+
 ; Three-level lantern falloff (art review r4 G7), no flicker, no line
 ; dither: window 1 = outer circle (LIGHT_RO), window 2 = inner circle
 ; (LIGHT_RI). BG1/BG2/OBJ are masked outside window 1 (TMW: black), colour
 ; math (subtract LIGHT_DARK) is prevented inside window 2: full light inside,
 ; a dim ring between, black outside. HDMA ch3 mode 4 writes WH0-WH3 every
 ; line into CLOUD_TBL's double buffer (dark maps never have clouds). Each
 ; edge is jittered 0-2 px (LightRim) so the circles are not perfect.
 ; Speed (John's playtest p02b: gull_2/gull_3 ran 45-48% of frames late, the
 ; old per-line build took most of a frame): the circle is symmetric about the
 ; player, so the 4 bytes are worked out once per |dy| into LIGHT_ROWS (85
 ; rows, the rim jitter by |dy|), then copied to the 224 lines; and when the
 ; centre and the flicker haven't moved since the last build (and no fog bands
 ; scroll), nothing is rebuilt at all.
 AI16
 pha
 phx
 phy
 phb
 pea $7E7E               ; DB = $7E: low RAM, the row cache and the table by absolute,X/Y
 plb
 plb
 lda actor_x             ; centre of the player sprite on screen
 sec
 sbc cam_x
 clc
 adc #8
 sta light_cx
 lda actor_y
 sec
 sbc cam_y
 clc
 adc #4
 sta light_cy
 lda frame_count         ; slow lantern flicker: shrink both circles by 0-2 px
 lsr a
 lsr a
 lsr a
 and #$0007
 tax
 lda.l LightFlick,x
 and #$00FF
 sta light_fl
 lda fog_lv              ; fog bands scroll every frame: always rebuild there
 and #$00FF
 bne @build
 lda light_cx
 cmp LKCX_A
 bne @build
 lda light_cy
 cmp LKCY_A
 bne @build
 lda light_fl
 cmp LKFL_A
 bne @build
 jmp @done               ; the front buffer already holds this circle
@build:
 lda light_cx
 sta LKCX_A
 lda light_cy
 sta LKCY_A
 lda light_fl
 sta LKFL_A
 lda light_buf
 eor #$0400
 and #$0400
 sta light_buf
 ; ---- rows by |dy|: X = |dy|, Y = |dy| * 4
 ldx #0
 ldy #0
@row:
 lda.l LightHWo,x
 and #$00FF
 sec
 sbc light_fl
 bpl +
 jmp @rblack
+
 sta light_hw
 txa
 and #$001F
 phx
 tax
 lda.l LightRim,x
 and #$00FF
 plx
 clc
 adc light_hw
 jsr LightSpan
 sta LROWS_A,y
 lda map_flags           ; 'dim' maps (8192): on odd lines the full light reaches the outer
 and #$2000              ; circle, so the ring between is a 50% line dither: full, dithered,
 beq +                   ; dim (early-art r5: the dim disc read hard-edged). Line parity =
 txa                     ; (cy + |dy|) & 1 on both sides of the centre.
 clc
 adc light_cy
 and #$0001
 beq +
 lda LROWS_A,y
 sta LROWS_A + 2,y
 bra @rnext
+
 cpx #LIGHT_RI+1         ; inner circle -> WH2/WH3
 bcs @noinner
 lda.l LightHWi,x
 and #$00FF
 sec
 sbc light_fl
 bmi @noinner
 sta light_hw
 txa
 clc
 adc #11
 and #$001F
 phx
 tax
 lda.l LightRim,x
 and #$00FF
 plx
 clc
 adc light_hw
 jsr LightSpan
 bra @inner
@noinner:
 lda #$00FF
@inner:
 sta LROWS_A + 2,y
@rnext:
 iny
 iny
 iny
 iny
 inx
 cpx #LIGHT_RO+1
 beq @lines
 jmp @row
@rblack:
 lda #$00FF              ; left 255, right 0: empty windows
 sta LROWS_A,y
 sta LROWS_A + 2,y
 bra @rnext
 ; ---- the 224 lines: copy row |line - cy| (black past LIGHT_RO)
@lines:
 ldx light_buf
 stz light_line
 A8
 lda #$80 | 112
 sta CLOUD_A,x
 A16
 inx
@line:
 lda light_line
 cmp #112
 bne +
 A8
 lda #$80 | 112
 sta CLOUD_A,x
 A16
 inx
 lda light_line
+
 sec
 sbc light_cy
 bpl +
 eor #$FFFF
 inc a
+
 cmp #LIGHT_RO+1
 bcs @black
 asl a
 asl a
 tay
 lda LROWS_A,y
 sta CLOUD_A,x
 lda LROWS_A + 2,y
 sta CLOUD_A + 2,x
 bra @next
@black:
 lda #$00FF
 sta CLOUD_A,x
 sta CLOUD_A + 2,x
@next:
 txa
 clc
 adc #4
 tax
 inc light_line
 lda light_line
 cmp #224
 bne @line
 A8
 lda #0
 sta CLOUD_A,x
 A16
 lda light_buf
 clc
 adc #CLOUD_A
 sta light_ptr
 plb                     ; (FogBands reads with the caller's DB)
 A8
 lda fog_lv
 beq +
 jsr FogBands
+
 AI16
 ply
 plx
 pla
 plp
 rtl
@done:
 plb
 ply
 plx
 pla
 plp
 rtl

; Fog map: how many of its marker lamps are unlit (FogMaps: map id, then
; three lamp flags, $FFFF = none). A8 out, 0-3; a fog map not listed is 3.
FogLevel:
 php
 AI16
 phx
 ldx #0
-
 lda.l FogMaps,x
 cmp #$FFFF
 beq @none
 cmp map_id
 beq @yes
 txa
 clc
 adc #8
 tax
 bra -
@none:
 lda #3
 bra @out
@yes:
 stz light_vm
 lda #3
 sta light_l
-
 lda.l FogMaps+2,x
 cmp #$FFFF
 beq +
 jsl TestFlag
 bne +
 inc light_vm
+
 inx
 inx
 dec light_l
 bne -
 lda light_vm
@out:
 plx
 plp
 rts

; Fog banks: HDMA ch2 (mode 0, COLDATA) table, one all-channel grey every 2
; lines, from a smooth 128-entry profile that scrolls with the camera and
; drifts down slowly. Thicker fog (fog_lv) is greyer. Double buffered in
; FOG_TBL with the light table (light_buf / 2); runs inside WaitFrame
; (LightBuild), so light_* scratch only.
FogBands:
 php
 AI16
 lda light_buf
 lsr a
 tax
 lda frame_count         ; banks drift down 1 px every 4 frames
 lsr a
 lsr a
 clc
 adc cam_y
 sta light_line
 lda fog_lv
 and #$0003
 tax
 lda.l FogLift,x
 and #$00FF
 sta light_hw            ; added under the profile: thin 0, thick 3 / 5 (a clear step per level)
 lda light_buf
 lsr a
 tax
 A8
 lda light_line          ; first band: the rest of a 2-line step
 and #$01
 eor #$01
 inc a
 sta.l FOG_TBL,x
 A16
 lda light_line
 lsr a
 sta light_line          ; band index (world rows / 2)
 lda #113
 sta light_l
@band:
 lda light_line
 and #$007F
 phx
 tax
 lda.l FogProfile,x
 and #$00FF
 plx
 clc
 adc light_hw
 sta light_vm            ; green
 lsr a
 lsr a
 eor #$FFFF
 sec
 adc light_vm            ; red and blue: 3/4 of it
 ora #$00A0
 A8
 sta.l FOG_TBL+2,x
 lda light_vm
 ora #$40
 sta.l FOG_TBL+1,x
 lda #2
 sta.l FOG_TBL+3,x
 A16
 inx
 inx
 inx
 inc light_line
 dec light_l
 bne @band
 A8
 lda #0
 sta.l FOG_TBL,x
 A16
 lda light_buf
 lsr a
 clc
 adc #FOG_TBL & $FFFF
 sta water_cptr
 plp
 rts

FogLift:                  ; fog_lv 0-3 -> added under the profile: thicker fog is
 .byte 0, 0, 0, 0          ; darker outside (3 lamps out = deep backdrop, no lift; review r2)

; fog bank profile: per 2 lines. Art r4 (Ch6 towers): the rolling banks (1-5) read as full-width olive
; stripes, a render bug to every reader, so the fog is one even veil now (flat 1: the lit ring only a breath paler than the clear centre). The table and its
; scrolling stay, so soft banks can come back as long, 1-step swells if ever wanted.
FogProfile:
 .byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 .byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 .byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 .byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 .byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 .byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 .byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 .byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
.include "fog.inc"

; A = half width (>= 0) -> A = right << 8 | left around light_cx, clipped to
; the screen, or $00FF (empty) when off screen. 16-bit; uses light_vm, light_l.
LightSpan:
 sta light_vm
 lda light_cx
 sec
 sbc light_vm
 bpl +
 lda #0
+
 cmp #256
 bcs @off
 sta light_l
 lda light_cx
 clc
 adc light_vm
 bmi @off
 cmp #256
 bcc +
 lda #255
+
 xba
 ora light_l
 rts
@off:
 lda #$00FF
 rts

LightFlick:
 .db 0, 1, 0, 0, 2, 1, 0, 1
LightRim:                  ; edge wobble (px) by line, 32 lines: runs of 2-3 lines stepping by 1, so the rim
                           ; is uneven but never a comb of single-line jags (early-art r2: read as scanlines)
 .db 0, 0, 1, 1, 1, 2, 2, 2, 1, 1, 0, 0, 0, 1, 1, 2
 .db 2, 1, 1, 1, 0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, 0
LightHWo:                  ; outer circle half widths by |dy| (r = LIGHT_RO)
 .db 84, 84, 84, 84, 84, 84, 84, 84, 84, 84, 83, 83, 83, 83, 83, 83
 .db 82, 82, 82, 82, 82, 81, 81, 81, 80, 80, 80, 80, 79, 79, 78, 78
 .db 78, 77, 77, 76, 76, 75, 75, 74, 74, 73, 73, 72, 72, 71, 70, 70
 .db 69, 68, 67, 67, 66, 65, 64, 63, 63, 62, 61, 60, 59, 58, 57, 56
 .db 54, 53, 52, 51, 49, 48, 46, 45, 43, 42, 40, 38, 36, 34, 31, 29
 .db 26, 22, 18, 13, 0
LightHWi:                  ; inner circle (r = LIGHT_RI)
 .db 56, 56, 56, 56, 56, 56, 56, 56, 55, 55, 55, 55, 55, 54, 54, 54
 .db 54, 53, 53, 53, 52, 52, 51, 51, 51, 50, 50, 49, 48, 48, 47, 47
 .db 46, 45, 44, 44, 43, 42, 41, 40, 39, 38, 37, 36, 35, 33, 32, 30
 .db 29, 27, 25, 23, 21, 18, 15, 11, 0

; ---------------------------------------------------------------------------
; Cloud shadows (map flag 'clouds'): four soft-edged cloud shapes anchored in
; a 512x512 px field that tiles the world and drifts east 1 px every 4 frames.
; Clouds 0/2 use window 1 and 1/3 window 2; their field rows never overlap,
; so each window holds at most one cloud per line. The table (HDMA mode 4,
; 4 bytes a line: WH0 WH1 WH2 WH3) is rebuilt each frame into the back buffer.
; Shapes: tools/art/clouds.py -> CloudShapeA-C (rows of 2 lines, signed
; left/right offsets from the cloud's centre).
; Scratch: the light_* vars (the lantern and the clouds never run together).
; ---------------------------------------------------------------------------
CloudBuild:
 php
 AI16
 pha
 phx
 phy
 lda light_buf
 eor #$0400
 and #$0400
 sta light_buf
 sta light_hw                  ; table base offset
 tax
 ; clear: 2 x (header + 112 empty lines)
 A8
 lda #$80 | 112
 sta.l CLOUD_TBL,x
 sta.l CLOUD_TBL+449,x
 lda #0
 sta.l CLOUD_TBL+898,x
 A16
 inx
 ldy #224
-
 cpy #112
 bne +
 inx                           ; skip the second header
+
 lda #$00FF                    ; left 255, right 0: empty
 sta.l CLOUD_TBL,x
 sta.l CLOUD_TBL+2,x
 inx
 inx
 inx
 inx
 dey
 bne -
 A8
 lda #^CloudShapeA
 sta light_vp+2
 A16
 lda light_set                 ; shape set * 32: four 8-byte entries (a beam state: light_len bytes)
 bne +
 lda #32
 sta light_len
 lda #0
+
 clc
 adc light_len
 sta light_end
 ldx light_set
@cloud:
 phx
 lda.l ShapeSets+6,x           ; shape pointer (0 = unused entry)
 bne +
 jmp @next
+
 sta light_vp
 lda.l ShapeSets+4,x
 sta light_fl
 lda light_set
 beq @drift
 cmp #CausticSet               ; the caustic ripples drift like the clouds
 beq @drift
 lda.l ShapeSets,x             ; a light shaft: fixed in the map, no wrap
 sec
 sbc cam_x
 sta light_cx
 lda.l ShapeSets+2,x
 sec
 sbc cam_y
 sta light_cy
 bra @placed
@drift:
 lda frame_count
 lsr a
 lsr a
 clc
 adc.l ShapeSets,x
 sec
 sbc cam_x
 and #$01FF
 cmp #384
 bcc +
 sbc #512
+
 sta light_cx
 lda.l ShapeSets+2,x
 sec
 sbc cam_y
 and #$01FF
 cmp #448
 bcc +
 sbc #512
+
 sta light_cy
@placed:
 lda light_cy
 bmi +
 cmp #224
 bcc +
 jmp @next                     ; below the screen
+
 lda [light_vp]
 and #$00FF
 sta light_l                   ; rows left
 ldy #1
@row:
 lda light_cx
 sta light_rx
 A8
 lda map_flags+1
 and #$02
 A16
 beq @nowob
 ; caustic wobble: a triangle wave down the shape, moving with the frame,
 ; -4..+3 px on this row's centre
 lda light_cy
 asl a
 asl a
 clc
 adc frame_count
 lsr a
 and #$001F
 cmp #16
 bcc +
 eor #$001F
+
 lsr a
 sec
 sbc #4
 clc
 adc light_rx
 sta light_rx
@nowob:
 lda [light_vp],y              ; left offset (signed byte)
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc light_rx
 sta light_line                ; left (temp)
 iny
 lda [light_vp],y              ; right offset
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 iny
 clc
 adc light_rx
 bmi @skip                     ; right < 0
 cmp #256
 bcc +
 lda #255
+
 xba
 sta light_vm                  ; right in the high byte
 lda light_line
 bpl +
 lda #0
+
 cmp #256
 bcs @skip                     ; left > 255
 ora light_vm
 sta light_vm                  ; window word
 lda light_cy
 jsr @put
 lda light_cy
 inc a
 jsr @put
@skip:
 inc light_cy
 inc light_cy
 dec light_l
 bne @row
@next:
 plx
 txa
 clc
 adc #8
 tax
 cpx light_end
 beq +
 jmp @cloud
+
 lda light_buf
 clc
 adc #CLOUD_TBL & $FFFF
 sta light_ptr
 ply
 plx
 pla
 plp
 rtl
; store light_vm for screen line A (skipped off screen)
@put:
 bmi @pr
 cmp #224
 bcs @pr
 phx
 pha
 asl a
 asl a
 sec                           ; +1: the first header
 adc light_hw
 adc light_fl
 tax
 pla
 cmp #112
 bcc +
 inx                           ; past the second header
+
 lda.l CLOUD_TBL,x             ; a span already on this line in this window: merge them
 cmp #$00FF
 beq @pnew
 sta light_mg
 A8
 lda light_vm                  ; left = the smaller
 cmp light_mg
 bcs +
 sta light_mg
+
 lda light_vm+1                ; right = the larger
 cmp light_mg+1
 bcc +
 sta light_mg+1
+
 A16
 lda light_mg
 bra @pst
@pnew:
 lda light_vm
@pst:
 sta.l CLOUD_TBL,x
 plx
@pr:
 rts

; Shape sets, four 8-byte entries each: x, y (field px; for clouds the drift
; origin on a 512 px wrap, for shafts the map position), window (0 = window 1,
; 2 = window 2), shape pointer (0 = unused). Set 0 is the clouds; the light
; shaft sets follow (build/shafts.inc, tools/art/shafts.py), and ShaftMaps
; there says which map uses which set. All shapes share one bank.
ShapeSets:
 .dw 0, 40, 0, CloudShapeA & $FFFF
 .dw 300, 170, 2, CloudShapeB & $FFFF
 .dw 150, 300, 0, CloudShapeC & $FFFF
 .dw 420, 430, 2, CloudShapeA & $FFFF
.include "shafts.inc"
; Light shaft table (map flag 'shaft'): window 1 = a band leaning down-left
; (left = SHAFT_X0 - world y / 2), only on world rows SHAFT_Y0..SHAFT_Y1;
; window 2 empty. Same double-buffered layout as CloudBuild.
ShaftBuild:
 php
 AI16
 pha
 phx
 phy
 lda light_buf
 eor #$0400
 and #$0400
 sta light_buf
 tax
 A8
 lda #$80 | 112
 sta.l CLOUD_TBL,x
 sta.l CLOUD_TBL+449,x
 lda #0
 sta.l CLOUD_TBL+898,x
 A16
 inx
 ldy #0                        ; screen line
@line:
 cpy #112
 bne +
 inx                           ; skip the second header
+
 tya
 clc
 adc cam_y
 cmp #SHAFT_Y0
 bcc @empty
 cmp #SHAFT_Y1
 bcs @empty
 lsr a
 sta light_l
 lda #SHAFT_X0
 sec
 sbc cam_x
 sec
 sbc light_l
 sta light_line                ; left (signed)
 clc
 adc #SHAFT_W
 bmi @empty                    ; right < 0
 cmp #256
 bcc +
 lda #255
+
 xba
 sta light_vm                  ; right in the high byte
 lda light_line
 bpl +
 lda #0
+
 cmp #256
 bcs @empty                    ; left > 255
 ora light_vm
 bra @put
@empty:
 lda #$00FF
@put:
 sta.l CLOUD_TBL,x
 lda #$00FF
 sta.l CLOUD_TBL+2,x
 inx
 inx
 inx
 inx
 iny
 cpy #224
 bne @line
 lda light_buf
 clc
 adc #CLOUD_TBL & $FFFF
 sta light_ptr
 ply
 plx
 pla
 plp
 rtl


.include "clouds.inc"
