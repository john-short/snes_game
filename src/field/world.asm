; ---------------------------------------------------------------------------
; The sand-yacht world map (Chapter 6+): Mode 7 in perspective.
; Bank $86. Data: build/gfx/world.asm (tools/art/m7world.py, banks $E1-$E6).
;
; Entered by a warp to MAP_WORLD (`warp world X Y dir` in a script: X, Y are
; plane cells, 8 px each); left by sailing up to a dock and pressing A.
;  - The plane: VRAM words $0000-$3FFF (map low bytes, chars high bytes),
;    colours 1-126; sprites keep CGRAM 128-255.
;  - Perspective: HDMA ch1 writes M7A/M7B and ch2 M7C/M7D every line from
;    tables in ROM, one pair per heading (64 headings; WorldHdma). Lines
;    0-48 point far off the plane (M7SEL $80 above the horizon: transparent
;    there), so colour 0 shows: HDMA ch4 paints it as a sky gradient. HDMA ch6
;    sets M7SEL $C0 from the horizon down: off the plane repeats character 0 (rim haze). HDMA ch5 adds a haze
;    (COLDATA, colour math on BG1) that thickens toward the horizon.
;  - Camera: WORLD_BACK px behind the yacht, so the yacht always sits at
;    screen line WORLD_YACHT_LINE, centred. M7X/M7Y = camera, BG1HOFS =
;    cam x - 128, BG1VOFS = cam y + WORLD_VPAD (the tables assume both).
;  - Terrain: WorldTerrain (one byte a cell: class | region << 4) copied
;    to WORLD_TERR, with the tide changes of every lit tower applied.
;  - Random fights: a distance counter, from the region's encounter group
;    (WorldRegions); none on the shell-grit lanes.
;  - Battles come back through WorldReenter (StartBattle checks world_on).
; ---------------------------------------------------------------------------
WORLD_TERR = $7F0000         ; terrain bytes (shares the field's MAP_BUF: no map is loaded here)
W_TURN = 2                   ; heading units (of 256) a frame
W_ACCEL = 1                  ; speed units (1/64 px a frame) a frame
W_BRAKE = 4
W_FLOAT_MAX = 56             ; top speed on water with the float hull
W_ICE_MAX = 40               ; top speed on the Rime Shelf ice with the lantern mast (52 made 'three nights' 20 s)
W_ENC_MIN = 4000             ; fight counter (1/16 px sailed): a fight every 250-760 px (reset each time the yacht sails out,
                             ; so the legs between docks need it this short: ch6-play-r3 P2)

; From DoWarp: warp_x, warp_y = plane cell, warp_dir = facing. Never returns.
WorldEnter:
 AI16
 ldx #STACK_TOP
 txs
 lda warp_x               ; px = cell * 8 + 4, kept as px * 64
 asl a
 asl a
 asl a
 clc
 adc #4
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 sta w_x
 lda warp_y
 asl a
 asl a
 asl a
 clc
 adc #4
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 sta w_y
 lda warp_dir
 and #$0003
 tax
 lda.l WorldDirHeading,x
 and #$00FF
 sta w_h
 stz w_spd
 stz w_lean
 lda #$FFFE              ; WorldRaceSetup: a fresh tide race if one is due
 sta w_creep
 jsr WorldEncReset
 jsr WorldSetup
 jsl FadeIn
 jmp WorldMain

WorldDirHeading:
 .db 128, 0, 192, 64     ; down, up, left, right

; After a battle (screen off): rebuild the world display and fade in.
WorldReenter:
 php
 AI16
 jsr WorldSetup
 jsl FadeIn
 plp
 rtl

; ---------------------------------------------------------------------------
WorldMain:
 AI16
@loop:
 jsr WorldInput
 jsr WorldMove
 jsr WorldCamera
 jsr WorldSprites
 jsr WorldCreepTick
 jsl WaitFrame
 A16
 lda w_creep             ; the tide race lost: every cell in. Ashore at Gale Rock by force,
 cmp #WORLD_NCREEP * 4   ; where the isle's init says so and the race can start again
 bne +
 lda #WORLD_DOCK_RACE_LOST
 sta w_dock
 lda #$FFFF
 sta w_creep
 jmp WorldDock
+
 inc w_tick
 ; dock: A beside a dock
 lda w_dock
 bmi +
 lda pad_pressed
 and #PAD_A
 beq +
 jmp WorldDock
+
 ; random fight
 lda w_fight
 beq @loop
 stz w_fight
 jsr WorldFight
 bra @loop

; ---------------------------------------------------------------------------
; Screen off, everything loaded: plane, terrain + tide, colours, sprites,
; registers, HDMA, music. Leaves the screen blanked (caller fades in).
WorldSetup:
 .ai16
 A8
 lda #$80
 sta inidisp_shadow
 A16
 jsl WaitFrame
 A8
 lda #$80
 sta INIDISP
 stz hdmaen_shadow
 stz HDMAEN
 A16
 stz water_on
 stz beam_on
 stz m7_on
 stz bd_on
 lda #1
 sta world_on
 jsr WorldLoadGfx
 A8
 ; terrain to WRAM
 stz WMADDL
 stz WMADDM
 lda #$01
 sta WMADDH              ; $7F0000
 lda #<WMDATA
 sta BBAD0
 lda #^WorldTerrain
 sta A1B0
 A16
 lda #WorldTerrain & $FFFF
 sta A1T0L
 lda #16384
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 A16
 jsr WorldTideApply
 jsr WorldRaceSetup
 ; PPU registers
 A8
 lda #$07
 sta BGMODE
 lda #$80                ; above the horizon: transparent (HDMA ch6 sets $C0 below it)
 sta M7SEL
 lda #(VRAM_OBJ_TILES >> 13) | $60    ; 16x16 and 32x32 sprites
 sta OBSEL
 stz W12SEL
 stz W34SEL
 stz WOBJSEL
 stz mosaic_shadow
 lda #$11                ; BG1 (the plane) + OBJ
 sta tm_shadow
 stz ts_shadow
 stz tmw_shadow
 stz cgwsel_shadow       ; colour math everywhere, fixed colour
 lda #$01                ; add the haze to BG1
 sta cgadsub_shadow
 lda #$E0
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 ; HDMA: ch1 M7A/M7B, ch2 M7C/M7D (mode 3), ch4 sky, ch5 haze
 lda #$03
 sta $4310
 sta $4320
 sta $4340
 lda #$1B
 sta $4311
 lda #$1D
 sta $4321
 lda #$21
 sta $4341
 lda #$02
 sta $4350
 lda #$32
 sta $4351
 lda #^WorldSky
 sta $4344
 sta $4354
 A16
 lda #WorldSky & $FFFF
 sta $4342
 lda #WorldFog & $FFFF
 sta $4352
 jsr WorldCamera
 A8
 lda w_bank
 sta $4314
 sta $4324
 ; ch6: M7SEL per line. Above the horizon the plane stays transparent ($80) so the sky
 ; gradient shows; from the horizon down, outside the plane repeats character 0, the
 ; rim's haze tile (m7world.py), so a map edge runs on into haze, not a cut-off wall
 lda #$00
 sta $4360
 lda #$1A
 sta $4361
 lda #^WorldSelHdma
 sta $4364
 A16
 lda #WorldSelHdma & $FFFF
 sta $4362
 A8
 lda #$76                ; ch1, ch2, ch4, ch5, ch6
 sta hdmaen_shadow
 A16
 jsl OamClear
 jsr WorldSprites
 lda #SONG_YACHT
 ldx w_creep
 bmi +
 lda #SONG_TIDAL         ; Interlude A: the tide race
+
 jsl SpcSwitchSong       ; the old song fades first (audio r4 P1-1)
 rts

; Plane map + chars (VRAM $0000-$3FFF), the sprite sheet and every colour
; (screen off). Shared by WorldSetup and the cutscene vista (stage.asm), which
; must not touch the field's map buffer (the terrain bytes are WorldSetup's).
WorldLoadGfx:
 .ai16
 A8
 ; plane map: low bytes, increment after the low byte
 A8
 stz VMAIN
 A16
 stz VMADDL
 A8
 lda #$00
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 lda #^WorldMap
 sta A1B0
 A16
 lda #WorldMap & $FFFF
 sta A1T0L
 lda #16384
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 ; chars: high bytes
 lda #$80
 sta VMAIN
 A16
 stz VMADDL
 A8
 lda #<VMDATAH
 sta BBAD0
 lda #^WorldChr
 sta A1B0
 A16
 lda #WorldChr & $FFFF
 sta A1T0L
 lda #16384
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 ; sprites: the sheet to VRAM_OBJ_TILES
 lda #$80
 sta VMAIN
 A16
 lda #VRAM_OBJ_TILES
 sta VMADDL
 A8
 lda #$01                ; two registers, write once (VMDATAL/H)
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 lda #^WorldObj
 sta A1B0
 A16
 lda #WorldObj & $FFFF
 sta A1T0L
 lda #4096
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 ; colours 1-126 and sprite palettes 0-4 (CGRAM 128-207)
 lda #1
 sta CGADD
 lda #$00
 sta DMAP0
 lda #<CGDATA
 sta BBAD0
 lda #^WorldPal
 sta A1B0
 A16
 lda #WorldPal & $FFFF
 sta A1T0L
 lda #WORLD_NCOLS * 2
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 lda #128
 sta CGADD
 A16
 lda #WorldObjPal & $FFFF
 sta A1T0L
 lda #5 * 32
 sta DAS0L
 A8
 lda #^WorldObjPal
 sta A1B0
 lda #$01
 sta MDMAEN
 A16
 rts

; Float hull from its flag. The tide race runs while IA_RACE is set and the
; Sump's first step (IA_DONE) has not come in yet. WorldEnter asks for a fresh
; start (w_creep = $FFFE: from the deepest cell again); after a battle the
; race goes on where it was, so the cells it had reached go back in here
; (the screen is off).
WorldRaceSetup:
 .ai16
 lda #F_FLOAT_HULL
 jsl TestFlag
 sta w_float
 lda #F_LANTERN_MAST
 jsl TestFlag
 sta w_mast
 lda w_creep
 cmp #$FFFE
 bne @keep
 lda #$FFFF
 sta w_creep
 lda #F_IA_RACE
 jsl TestFlag
 beq @out
 lda #F_IA_DONE
 jsl TestFlag
 bne @out
 stz w_creep
 lda #WORLD_CREEP_RATE
 sta w_ctim
@out:
 rts
@keep:
 lda w_creep
 bmi @out
 beq @out
 sta t1                  ; bytes of entries to put back
 A8
 stz VMAIN               ; increment after the low byte (one byte at a time)
 A16
 ldx #0
-
 lda.l WorldCreep,x      ; cell
 sta VMADDL
 sta t2
 lda.l WorldCreep+2,x    ; char (low), terrain (high)
 sta t3
 A8
 sta VMDATAL
 A16
 phx
 ldx t2
 lda t3
 xba
 A8
 sta.l WORLD_TERR,x
 A16
 plx
 inx
 inx
 inx
 inx
 cpx t1
 bcc -
 rts

; Each frame of the race: every WORLD_CREEP_RATE frames one more cell of the
; Sump turns to water: terrain byte now, the plane byte through the DMA queue
; (one byte to the map's low byte; the queue sets the address per entry).
; The last cell sets IA_SLOW: the tide reached the abbey rock first.
WorldCreepTick:
 .ai16
 lda w_creep
 cmp #WORLD_NCREEP * 4
 bcs @done               ; off ($FFFF) or every cell in
 dec w_ctim
 bne @done
 lda #WORLD_CREEP_RATE
 sta w_ctim
 ldx w_creep
 lda.l WorldCreep,x      ; cell
 sta dmaq_arg_vaddr
 tay
 lda.l WorldCreep+3,x    ; terrain
 tyx
 A8
 sta.l WORLD_TERR,x
 A16
 lda w_creep
 clc
 adc #(WorldCreep + 2) & $FFFF
 sta dmaq_arg_src
 A8
 lda #^WorldCreep
 sta dmaq_arg_src+2
 A16
 lda #1
 sta dmaq_arg_len
 jsl DmaQueueVram
 lda w_creep
 clc
 adc #4
 sta w_creep
 cmp #WORLD_NCREEP * 4
 bcc @done
 lda #F_IA_SLOW          ; lost: WorldMain docks at Gale Rock by force (DOCKS 'race_lost')
 jsl SetFlag
@done:
 rts

; Every basin whose tower is lit: its tide steps go into the plane and terrain.
WorldTideApply:
 .ai16
 ldx #0                  ; basin * 8
@basin:
 lda.l WorldTideTable+4,x    ; step 1 flag
 beq @next
 jsr @flag
 beq @next
 lda.l WorldTideTable,x
 jsr @apply
 lda.l WorldTideTable+6,x    ; step 2 flag
 beq @next
 jsr @flag
 beq @next
 lda.l WorldTideTable+2,x
 jsr @apply
@next:
 txa
 clc
 adc #8
 tax
 cpx #WORLD_NBASINS * 8
 bne @basin
 rts
@flag:                   ; A = flag (bit 15 = unless) -> Z clear if the step applies
 phx
 pha
 and #$7FFF
 jsl TestFlag
 beq +
 lda #1
+
 sta t0
 pla
 bpl +
 lda t0
 eor #1
 sta t0
+
 plx
 lda t0
 rts
@apply:                  ; A = list address (bank ^WorldTideTable)
 phx
 sta ptr0
 lda #^WorldTideTable
 sta ptr0+2
 lda [ptr0]
 beq @done
 sta t1                  ; count
 ldy #2
 A8
 stz VMAIN               ; increment after low byte (one byte at a time)
 A16
-
 lda [ptr0],y            ; cell
 sta VMADDL
 tax
 iny
 iny
 A8
 lda [ptr0],y            ; char
 sta VMDATAL
 iny
 lda st_vista            ; the vista: plane only (WORLD_TERR is the field's map buffer)
 bne +
 lda [ptr0],y            ; terrain
 sta.l WORLD_TERR,x
+
 iny
 A16
 dec t1
 bne -
@done:
 plx
 rts

; ---------------------------------------------------------------------------
; Steering. Left/right turn, B or up sails, Y or down brakes.
WorldInput:
 .ai16
 stz w_lean
 lda pad_held
 bit #PAD_LEFT
 beq +
 lda w_h
 sec
 sbc #W_TURN
 and #$00FF
 sta w_h
 lda #-1
 sta w_lean
 lda pad_held
+
 bit #PAD_RIGHT
 beq +
 lda w_h
 clc
 adc #W_TURN
 and #$00FF
 sta w_h
 lda #1
 sta w_lean
 lda pad_held
+
 bit #PAD_B | PAD_UP
 beq @nosail
 lda w_spd
 clc
 adc #W_ACCEL
 cmp w_max
 bcc +
 lda w_max
+
 sta w_spd
 rts
@nosail:
 bit #PAD_Y | PAD_DOWN
 beq @coast
 lda w_spd
 sec
 sbc #W_BRAKE
 bcs +
 lda #0
+
 sta w_spd
 rts
@coast:
 lda w_tick
 and #$0003
 bne +
 lda w_spd
 beq +
 dec w_spd
+
 rts

; ---------------------------------------------------------------------------
; Move: dx = sin(h) * spd / 256, dy = -cos(h) * spd / 256 (1/64 px).
; Each axis separately so the yacht slides along a shore.
WorldMove:
 .ai16
 lda w_x                 ; where the yacht starts the frame: fights count real distance
 sta w_ox
 lda w_y
 sta w_oy
 lda w_spd
 beq @still
 lda w_h
 jsr WorldTrigMul        ; A = sin(h) * spd >> 8
 clc
 adc w_x
 sta t2
 lda w_y
 sta t3
 jsr WorldPassable
 bcc +
 lda t2
 sta w_x
+
 lda w_h
 clc
 adc #64
 and #$00FF
 jsr WorldTrigMul        ; cos
 eor #$FFFF
 inc a
 clc
 adc w_y
 sta t3
 lda w_x
 sta t2
 jsr WorldPassable
 bcc +
 lda t3
 sta w_y
+
@still:
 ; terrain under the yacht: top speed, region, lane, docks
 lda w_x
 sta t2
 lda w_y
 sta t3
 jsr WorldCell           ; A = terrain byte, X = cell
 pha
 and #$000F
 tax
 jsr WorldSpeed
 sta w_max
 lda w_spd
 cmp w_max
 bcc +
 beq +
 dec w_spd               ; slow down into mud gently
+
 pla
 pha
 lsr a
 lsr a
 lsr a
 lsr a
 and #$000F
 asl a
 tax
 lda.l WorldRegions,x
 sta w_group
 pla
 and #$000F
 cmp #WC_LANE
 beq @nofight
 cmp #WC_ICE            ; first frame out on the ice: a fight comes within about 100 px of it
 bne @cls
 cmp w_cls
 beq @cls
 ldx w_enc
 cpx #3000
 bcc @cls
 ldx #3000
 stx w_enc
@cls:
 sta w_cls               ; (the ice counts double below: the polar crossing is fight country)
 lda w_x                 ; |dx| + |dy| actually sailed (pushing on a shore counts nothing)
 sec
 sbc w_ox
 bpl +
 eor #$FFFF
 inc a
+
 sta t0
 lda w_y
 sec
 sbc w_oy
 bpl +
 eor #$FFFF
 inc a
+
 clc
 adc t0
 lsr a
 lsr a                   ; 1/16 px this frame
 ldx w_cls
 cpx #WC_ICE
 bne +
 asl a                   ; on the Rime Shelf ice a fight comes twice as soon (ch6-play-r2 P2-4)
+
 sta t0
 lda w_enc
 sec
 sbc t0
 sta w_enc
 bcs @nofight
 jsr WorldEncReset
 lda #1
 sta w_fight
@nofight:
 jsr WorldFindDock
 rts

; A = angle (0-255) -> A = sin(angle) * w_spd >> 8, signed (WRMPY, unsigned 8x8)
WorldTrigMul:
 .ai16
 asl a
 tax
 lda.l M7Sin,x
 php                     ; N = negative
 bpl +
 eor #$FFFF
 inc a
+
 cmp #256
 bcc +
 lda #255
+
 A8
 sta WRMPYA
 lda w_spd
 sta WRMPYB
 nop
 nop
 nop
 nop
 A16
 lda RDMPYL
 xba
 and #$00FF
 plp
 bpl +
 eor #$FFFF
 inc a
+
 rts

; (t2, t3) = position (1/64 px) -> A = terrain byte, X = cell
WorldCell:
 .ai16
 lda t3
 and #$FE00              ; (y px >> 3) << 7 = (y64 >> 9) << 7 = (y64 & $FE00) >> 2
 lsr a
 lsr a
 sta t0
 lda t2
 xba
 lsr a                   ; x64 >> 9 = x px >> 3
 and #$007F
 ora t0
 tax
 lda.l WORLD_TERR,x
 and #$00FF
 rts

; (t2, t3) -> carry set if the yacht may be there
WorldPassable:
 .ai16
 jsr WorldCell
 and #$000F
 tax
 jsr WorldSpeed
 beq +
 sec
 rts
+
 clc
 rts

; X = terrain class -> A = top speed (0 = blocked; Z set then). Water is open
; with the Tidewives' float hull (w_float, FLAG FLOAT_HULL), and on ice with
; the lantern mast (w_mast, FLAG LANTERN_MAST: the Rime Shelf).
WorldSpeed:
 .ai16
 cpx #WC_WATER
 bne +
 lda w_float
 beq +
 lda #W_FLOAT_MAX
 rts
+
 cpx #WC_ICE
 bne +
 lda w_mast
 beq +
 lda #W_ICE_MAX
 rts
+
 lda.l WorldClassMax,x
 and #$00FF
 rts

; top speed per terrain class (0 = blocked): sand mud salt wet water land rock lane lava ice deep
WorldClassMax:
 .db 64, 36, 88, 48, 0, 0, 0, 76, 0, 0, 0, 0, 0, 0, 0, 0

WorldEncReset:
 .ai16
 jsl Rand
 and #$00FF
 asl a
 asl a
 asl a
 asl a
 asl a                   ; * 32: 0..8160
 clc
 adc #W_ENC_MIN
 bcc +
 lda #$FFFF
+
 sta w_enc
 rts

; The dock in reach (within 24 px, condition met) -> w_dock = its offset, else -1
WorldFindDock:
 .ai16
 lda #$FFFF
 sta w_dock
 lda w_x
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 sta t4
 lda w_y
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 sta t5
 ldx #0
@d:
 lda.l WorldDocks,x
 sec
 sbc t4
 bpl +
 eor #$FFFF
 inc a
+
 cmp #24
 bcs @next
 lda.l WorldDocks+2,x
 sec
 sbc t5
 bpl +
 eor #$FFFF
 inc a
+
 cmp #24
 bcs @next
 lda.l WorldDocks+4,x
 beq @hit
 phx
 pha
 and #$7FFF
 jsl TestFlag
 beq +
 lda #1
+
 sta t0
 pla
 plx
 asl a                   ; carry = 'unless'
 lda t0
 bcc +
 eor #1
+
 cmp #0
 beq @next
@hit:
 stx w_dock
 rts
@next:
 txa
 clc
 adc #12
 tax
 cpx #WORLD_NDOCKS * 12
 bne @d
 rts

; ---------------------------------------------------------------------------
; Camera, scroll and the heading's HDMA tables.
WorldCamera:
 .ai16
 lda w_h
 clc
 adc #2
 lsr a
 lsr a
 and #$003F
 sta w_hidx
 asl a
 asl a                   ; heading table index * 4 (the view's heading in 256ths)
 sta w_vh
 ; camera = yacht - forward * BACK (BACK = 256: sin * 256 / 256 = sin; M7Sin is 8.8)
 lda w_x
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 sta w_px
 lda w_y
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 sta w_py
 lda w_vh
 asl a
 tax
 lda.l M7Sin,x
 eor #$FFFF
 inc a
 clc
 adc w_px
 sta w_camx
 lda w_vh
 clc
 adc #64
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x           ; cos
 clc
 adc w_py
 sta w_camy
 lda w_camx
 sta m7_x
 sec
 sbc #128
 sta bg1_hofs
 lda w_camy
 sta m7_y
 clc
 adc #WORLD_VPAD
 sta bg1_vofs
 ; tables for this heading
 lda w_hidx
 asl a
 sta t0
 asl a
 clc
 adc t0                  ; * 6
 tax
 lda.l WorldHdma,x
 and #$00FF
 sta w_bank
 lda.l WorldHdma+1,x
 sta water_ptr
 lda.l WorldHdma+3,x
 sta water_cptr
 rts

; ---------------------------------------------------------------------------
; Sprites: the yacht, the dock marker, the landmarks in perspective.
WorldSprites:
 .ai16
 jsl OamClear
 ; the yacht: 32x32 centred on the camera line
 lda #128 - 16
 sta t0
 lda #WORLD_YACHT_LINE - 28
 sta t1
 lda w_lean
 beq +
 bmi ++
 lda #8                  ; leaning right: frame 2 (tiles 8..)
 bra +++
++
 lda #4
 bra +++
+
 lda #0
+++
 ora #$3000              ; priority 3, palette 0
 sta t2
 lda #1
 jsl OamPut
 ; dock marker bobbing above the mast
 lda w_dock
 bmi +
 lda #128 - 8
 sta t0
 lda w_tick
 lsr a
 lsr a
 lsr a
 and #$0003
 clc
 adc #WORLD_YACHT_LINE - 52
 sta t1
 lda #$62 | $3800        ; tile (2,6), palette 4
 sta t2
 lda #0
 jsl OamPut
+
 ; landmarks
 lda w_vh
 asl a
 tax
 lda.l M7Sin,x
 sta w_sin
 lda w_vh
 clc
 adc #64
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 sta w_cos
 ldx #0
@m:
 stx w_mi
 lda.l WorldMarks,x
 sec
 sbc w_camx
 sta w_rx
 lda.l WorldMarks+2,x
 sec
 sbc w_camy
 sta w_ry
 ; d = rx * sin - ry * cos
 lda w_rx
 ldy w_sin
 jsr WorldSMul
 sta w_d
 lda w_ry
 ldy w_cos
 jsr WorldSMul
 eor #$FFFF
 inc a
 clc
 adc w_d
 sta w_d
 cmp #24
 bmi @skip
 cmp #900
 bpl @skip
 ; lat = rx * cos + ry * sin
 lda w_rx
 ldy w_cos
 jsr WorldSMul
 sta w_lat
 lda w_ry
 ldy w_sin
 jsr WorldSMul
 clc
 adc w_lat
 sta w_lat
 ; screen line = HORIZON + (KS*FOCAL/4) / (d/4)
 lda w_d
 lsr a
 lsr a
 sta t0
 lda #WORLD_KS * WORLD_FOCAL / 4
 sta WRDIVL
 A8
 lda t0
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
 clc
 adc #WORLD_HORIZON
 sta w_line
 cmp #240
 bcs @skip
 ; x offset = |lat| * 64 / (d/4) (= lat * FOCAL / d), sign of lat
 lda w_lat
 bpl +
 eor #$FFFF
 inc a
+
 cmp #1000
 bcs @skip
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 sta WRDIVL
 A8
 lda t0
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
 cmp #160
 bcs @skip
 bit w_lat
 bpl +
 eor #$FFFF
 inc a
+
 clc
 adc #128
 sta w_sx
 jsr WorldDrawMark
@skip:
 ldx w_mi
 txa
 clc
 adc #8
 tax
 cpx #WORLD_NMARKS * 8
 beq +
 jmp @m
+
 rts

; Draw landmark w_mi at screen x w_sx, ground line w_line, size by w_d.
WorldDrawMark:
 .ai16
 ldx w_mi
 lda.l WorldMarks+4,x
 bne @town
 ; tower: palette 2 if its flag is set, else 1
 lda.l WorldMarks+6,x
 beq @dark
 jsl TestFlag
 beq @dark
 lda #$3400              ; priority 3, palette 2
 bra +
@dark:
 lda #$3200
+
 sta w_attr
 lda w_d
 cmp #220
 bcs @tmed
 ; large: two 32x32 at tiles (12,0) and (12,4)
 lda w_sx
 sec
 sbc #16
 sta t0
 lda w_line
 sec
 sbc #64
 sta t1
 lda #$0C
 ora w_attr
 sta t2
 lda #1
 jsl OamPut
 lda w_line
 sec
 sbc #32
 sta t1
 lda #$4C
 ora w_attr
 sta t2
 lda #1
 jmp OamPutL
@tmed:
 cmp #480
 bcs @tsmall
 lda w_sx               ; medium: two 16x16 at tiles (0,4), (0,6)
 sec
 sbc #8
 sta t0
 lda w_line
 sec
 sbc #32
 sta t1
 lda #$40
 ora w_attr
 sta t2
 lda #0
 jsl OamPut
 lda w_line
 sec
 sbc #16
 sta t1
 lda #$60
 ora w_attr
 sta t2
 lda #0
 jmp OamPutL
@tsmall:
 lda w_sx               ; small: 16x16 at tiles (2,4)
 sec
 sbc #8
 sta t0
 lda w_line
 sec
 sbc #16
 sta t1
 lda #$42
 ora w_attr
 sta t2
 lda #0
 jmp OamPutL
@town:
 lda #$3600              ; palette 3
 sta w_attr
 lda w_d
 cmp #220
 bcs @wmed
 lda w_sx
 sec
 sbc #16
 sta t0
 lda w_line
 sec
 sbc #28
 sta t1
 lda #$44
 ora w_attr
 sta t2
 lda #1
 jmp OamPutL
@wmed:
 ldy #$48
 cmp #480
 bcc +
 ldy #$4A
+
 lda w_sx
 sec
 sbc #8
 sta t0
 lda w_line
 sec
 sbc #14
 sta t1
 tya
 ora w_attr
 sta t2
 lda #0
OamPutL:
 jsl OamPut
 rts

; A = signed value (|A| < 2048), Y = signed trig (|Y| <= 256) -> A = A * Y >> 8, signed
WorldSMul:
 .ai16
 sta w_ma
 tya
 eor w_ma
 sta w_ms                ; bit 15 = sign of the result
 tya
 bpl +
 eor #$FFFF
 inc a
+
 cmp #256
 bcc +
 lda #255
+
 sta w_mb
 lda w_ma
 bpl +
 eor #$FFFF
 inc a
+
 sta w_ma
 A8
 lda w_ma                ; low byte * b
 sta WRMPYA
 lda w_mb
 sta WRMPYB
 nop
 nop
 nop
 nop
 A16
 lda RDMPYL
 xba
 and #$00FF
 sta w_mt
 A8
 lda w_ma+1              ; high byte * b
 sta WRMPYA
 lda w_mb
 sta WRMPYB
 nop
 nop
 nop
 nop
 A16
 lda RDMPYL
 clc
 adc w_mt
 bit w_ms
 bpl +
 eor #$FFFF
 inc a
+
 rts

; ---------------------------------------------------------------------------
; A random fight from the region's group.
WorldFight:
 .ai16
 lda w_group
 beq @no
 sta enc_table
 asl a
 tax
 lda.l EncGroupTable,x
 sta ptr0
 tax
 lda.l EncGroupTable & $FF0000,x
 and #$00FF
 sta battle_bg
 lda #^EncGroupTable
 sta ptr0+2
 ldy #1
 lda [ptr0],y
 and #$00FF
 beq @no
 jsl RandRange
 clc
 adc #2
 tay
 lda [ptr0],y
 and #$00FF
 stz w_spd
 jsl StartBattle         ; comes back through WorldReenter
 cmp #1
 bne @no
 jml GameOver
@no:
 rts

; Dock: leave the world for the dock's map.
WorldDock:
 .ai16
 ldx w_dock
 lda.l WorldDocks+6,x
 sta warp_map
 lda.l WorldDocks+8,x
 and #$00FF
 sta warp_x
 lda.l WorldDocks+9,x
 and #$00FF
 sta warp_y
 lda.l WorldDocks+10,x
 and #$00FF
 sta warp_dir
 jsl WorldLeave
 lda warp_x
 sta t0
 lda warp_y
 sta t1
 lda warp_dir
 sta t2
 lda warp_map
 jsl FieldEnterMap
 stz warp_pending
 jml FieldMain

; Fade out and give the screen back to the field (screen left off).
WorldLeave:
 php
 AI16
 lda #SFX_WARP
 ldx #0
 jsl SpcSfx
 jsl FadeOut
 A8
 lda #$80
 sta inidisp_shadow
 stz hdmaen_shadow
 A16
 jsl WaitFrame
 stz world_on
 stz water_ptr
 stz water_cptr
 A8
 stz M7SEL
 stz cgadsub_shadow
 stz coldata_shadow
 A16
 jsl WinGradSetupL       ; ch4-7: the window gradient again
 jsl FieldSetupPPU
 lda #$FFFF              ; the plane overwrote the field's chr: LoadMap must reload the tileset even when
 sta tileset_id          ; the dock's map uses the one loaded before boarding (race lost: Gale isle again)
 ldx #0
 lda #$FFFF
-
 sta actor_upl,x
 inx
 inx
 cpx #NUM_ACTORS*2
 bne -
 plp
 rtl

; M7SEL per line (HDMA ch6, mode 0): transparent sky, then the plane filled with character 0
WorldSelHdma:
 .db WORLD_HORIZON, $80
 .db 1, $C0
 .db 0
