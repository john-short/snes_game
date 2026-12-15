; ---------------------------------------------------------------------------
; The Deep Clock's field effects (Chapter 8, art fix r1). Bank $EF.
;
;  - The pendulums: actors with move type `swing` (MT_SWING, mapc 'swing').
;    The actor's home cell is the bottom of the arc. Every frame ClockFrame
;    puts the actor on the arc (PendTab: a pivot PEND_L px above, +-42
;    degrees, one swing every 256 frames, each bob's phase from its home row)
;    and draws a 32x32 brass bob (OBJ tiles 160-163/176-179/192-195/208-211)
;    on a rod of 8x8 segments (OBJ tiles 224-240, one per slope) up to the
;    pivot, a fixed point in the world PEND_L px above the home cell (on the
;    face of the ledge above), where an iron bracket holds it (OBJ tiles
;    241-242), in the actor's sprite palette. DrawOneActor skips them.
;    ClockCheck (FieldMain, after SightCheck) runs the actor's script once
;    per pass when the bob reaches the player (the catch; ch8.evt p8_bob).
;  - The tick: on the escapement, the gear pit and the pendulum shaft, every
;    128 frames a band of shade runs down the screen (HDMA ch7, mode 0 to
;    INIDISP from a small table in low RAM, clk_tbl): the beat landing in the
;    machine. Ch7 is on only while the wave runs, and never during a fade.
;  - Mira's lantern: from WL_MIRA (she lowers it into her well) until
;    CL_CROWN (she has it back) the wells, the crown and the heart are a step
;    darker and colder (colour math subtract, CLK_DIM; DimRed/Green/Blue). DimTick watches the flags every
;    8 frames, so the light drains out of the room while she lets the lantern
;    down (and comes back at CL_CROWN) with no script op.
;  - The conduit pulse, the turning gear teeth and the plinth flames are
;    palette cycles of the clock tilesets (tools/art/ts_clock.py CYCLES).
; ClockRestore is called at the end of LightRestore (after StormRestore).
; ---------------------------------------------------------------------------
MT_SWING   = 6
PEND_TILE  = 160               ; field OBJ tiles 160-211 (bob), 224-240 (rod), 241-242 (bracket), 243-244 (shadow) are free
ROD_TILE   = 224
BRK_TILE   = ROD_TILE + 2 * PEND_KMAX + 1
SHD_TILE   = BRK_TILE + 2       ; 243-244: the bob's floor shadow
CLK_DIM    = 3                 ; fixed colour subtracted while Mira's lantern is down the well
PEND_CAM_X = 13 * 16 + 8       ; the shaft's pendulum line (ch8.py bobs at x 13), for CameraFollow
CLK_JOLT_PERIOD = 127          ; frame_count & this == 0 starts a wave
CLK_JOLT_LEN    = 16           ; frames a wave takes to run down the screen

; Art r12 (the pendulum shaft's tiles came up garbled after a warp): a tick wave left running through a fade
; or a map load keeps HDMA ch7 writing INIDISP $0F every line, which lifts forced blank, so the tile DMA in
; LoadMap lands during display and is lost. FadeOut and FieldEnterMap call this first. Any width; keeps A/X/Y.
ClockTickOff:
 php
 AI16
 pha
 lda clk_jt
 beq +
 stz clk_jt
 A8
 lda hdmaen_shadow
 and #$7F
 sta hdmaen_shadow
 A16
+
 pla
 plp
 rtl

ClockRestore:
 php
 AI16
 lda clk_jt                 ; a wave was running: ch7 is ours to switch off (else it may be hwfx's letterbox)
 beq +
 A8
 lda hdmaen_shadow
 and #$7F
 sta hdmaen_shadow
 A16
+
 stz clk_upl
 stz clk_jt
 stz clk_jolt
 stz clk_dimrm
 stz clk_dim
 lda map_id
 cmp #MAP_CLOCK_ESCAPEMENT
 beq @jolt
 cmp #MAP_CLOCK_GEARS
 beq @jolt
 cmp #MAP_CLOCK_PENDULUM
 beq @jolt
 cmp #MAP_CLOCK_WELLS
 beq @dim
 cmp #MAP_CLOCK_CROWN
 beq @dim
 cmp #MAP_CLOCK_HEART
 beq @dim
 plp
 rtl
@jolt:
 lda #1
 sta clk_jolt
 plp
 rtl
@dim:
 lda #1
 sta clk_dimrm
 jsr DimWant
 sta clk_dim
 jsr DimApply
 plp
 rtl

; A = the dim level the flags ask for (CLK_DIM from WL_MIRA until CL_CROWN, else 0).
; TestFlag uses t7, and callers keep counters there (map load, fadein's wait), so save it.
DimWant:
 .ai16
 lda t7
 pha
 lda #F_WL_MIRA
 jsl TestFlag
 beq @no
 lda #F_CL_CROWN
 jsl TestFlag
 bne @no
 pla
 sta t7
 lda #CLK_DIM              ; art r9: the crown too (one level less read as no change at all)
 rts
@no:
 pla
 sta t7
 lda #0
 rts

; Write clk_dim into the colour-math shadows (0 = colour math off).
DimApply:
 .ai16
 lda clk_dim
 A8
 beq @off
 stz cgwsel_shadow
 lda #$B3                ; subtract: BG1 BG2 OBJ backdrop (not the text)
 sta cgadsub_shadow
 ; art r6: a grey dim read as "no change". Subtract more red than blue, so the rooms go cold as well as
 ; dark while the lantern is down (and warm again when it comes back)
 phx
 ldx clk_dim
 lda.l DimRed,x
 ora #$20
 sta coldata_shadow
 lda.l DimGreen,x
 ora #$40
 sta coldata2_shadow
 lda.l DimBlue,x
 ora #$80
 sta coldata3_shadow
 plx
 A16
 rts
@off:
 .a8                     ; the assembler tracks widths in line order: the A16 above is not this path's
 stz cgadsub_shadow
 lda #$E0
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
 rts

; per dim level 0-3: the fixed colour subtracted, per channel (cold: red most, blue least)
DimRed:   .db 0, 2, 3, 5
DimGreen: .db 0, 1, 2, 4
DimBlue:  .db 0, 0, 1, 2

; Every 8 frames step the dim one level toward what the flags ask for.
DimTick:
 .ai16
 lda frame_count
 and #7
 bne @done
 jsr DimWant
 cmp clk_dim
 beq @done
 bcc @down
 inc clk_dim
 bra @set
@down:
 dec clk_dim
@set:
 jsr DimApply
@done:
 rts

; FieldFrame / ScriptFrame, after DrawActors: the pendulums and the tick.
ClockFrame:
 php
 AI16
 phx
 phy
 ldx #14                    ; keep t0-t7: ScriptFrame's callers (waiting script ops) count in them
-
 lda t0,x
 pha
 dex
 dex
 bpl -
 lda clk_jolt
 beq +
 jsr JoltTick
+
 lda clk_dimrm
 beq +
 jsr DimTick
+
 jsr HandFrame
 ldx #2
@loop:
 lda actor_flags,x
 and #AF_ACTIVE
 beq @next
 lda actor_mtype,x
 and #$007F
 cmp #MT_SWING
 bne @next
 jsr PendOne
@next:
 inx
 inx
 cpx #NUM_ACTORS*2
 bne @loop
 ldx #0
-
 pla
 sta t0,x
 inx
 inx
 cpx #16
 bne -
 ply
 plx
 plp
 rtl

; Ch8 art r14 (the turn hidden under white-outs, third round running): the finale's minute hand is a
; sprite while CK_HAND is set (ending.evt e8_chair), so it sweeps on screen. It leans clk_ha degrees left
; of XII (30 = XI); it eases toward 15 at CK_TICK and 0 at CK_TOCK, a degree every two frames. Drawn from
; the hub (world HAND_HX, HAND_HY) up in 8-row segments (HandTab, clockfx_art.py) in the player's sprite
; palette, after the actors (so Mira in the chair stays in front). Its tiles take the pendulum's slots
; (no pendulums in the heart): segments at ROD_TILE, the tip at PEND_TILE.
HAND_HX = 264
HAND_HY = 296
HandFrame:
 .ai16
 lda map_id
 cmp #MAP_CLOCK_HEART
 beq +
 rts
+
 lda #F_CK_HAND
 jsl TestFlag
 bne +
 lda #30
 sta clk_ha
 rts
+
 lda clk_upl
 bne +
 inc clk_upl
 QVRAM HandChr, VRAM_OBJ_TILES + ROD_TILE * 16, 17 * 32
 QVRAM HandChr + 17 * 32, VRAM_OBJ_TILES + PEND_TILE * 16, 17 * 32
+
 .ai16                      ; QVRAM's plp: the assembler tracks widths in line order
 ; the lean it wants
 ldy #30
 lda #F_CK_TICK
 jsl TestFlag
 beq +
 ldy #15
+
 lda #F_CK_TOCK
 jsl TestFlag
 beq +
 ldy #0
+
 sty t3
 lda frame_count
 and #1
 bne @draw
 lda clk_ha
 cmp t3
 beq @draw
 bcc +
 dec clk_ha
 bra @draw
+
 inc clk_ha
@draw:
 lda clk_ha
 cmp #HAND_AMAX + 1
 bcc +
 lda #HAND_AMAX
 sta clk_ha
+
 asl a                      ; * 18
 sta t3
 asl a
 asl a
 asl a
 clc
 adc t3
 tax                        ; X = HandTab row
 lda.l HandTab,x
 and #$00FF
 sta clk_n                  ; segments
 lda.l HandTab+1,x
 and #$00FF
 sta clk_rod                ; slope tile 0-16
 lda actor_pal
 ora #$2000                 ; priority 2: over the floor, under the text
 sta clk_attr
 lda #HAND_HY - 32          ; the lowest segment's top (HAND_R0 + 8 above the hub)
 sec
 sbc cam_y
 sta clk_sy
 ldy #0
@seg:
 lda.l HandTab+2,x
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00                 ; signed
+
 clc
 adc #HAND_HX
 sec
 sbc cam_x
 sta t0
 lda clk_sy
 sta t1
 iny
 lda clk_rod
 cpy clk_n
 bne +
 clc
 adc #PEND_TILE - ROD_TILE  ; the last segment: the tip
+
 clc
 adc #ROD_TILE
 ora clk_attr
 sta t2
 phx
 phy
 lda #0
 jsl OamPut
 ply
 plx
 inx
 lda clk_sy
 sec
 sbc #8
 sta clk_sy
 cpy clk_n
 bne @seg
 rts

; One pendulum: X = actor*2.
PendOne:
 .ai16
 lda clk_upl
 bne +
 inc clk_upl
 QVRAM PendChr, VRAM_OBJ_TILES + PEND_TILE * 16, 128
 QVRAM PendChr + 128, VRAM_OBJ_TILES + (PEND_TILE + 16) * 16, 128
 QVRAM PendChr + 256, VRAM_OBJ_TILES + (PEND_TILE + 32) * 16, 128
 QVRAM PendChr + 384, VRAM_OBJ_TILES + (PEND_TILE + 48) * 16, 128
 QVRAM PendChr + 512, VRAM_OBJ_TILES + ROD_TILE * 16, PEND_CHR_ROD
+
 .ai16
 lda actor_flags,x
 and #~AF_SOLID
 sta actor_flags,x
 ; phase: frame_count + home row, so bobs on different ledges are out of step. An actor with speed 1
 ; (script `speed`) swings at half rate, once every 512 frames (play r2: the first ledge teaches)
 lda actor_speed,x
 cmp #1
 bne @fullrate
 lda frame_count
 lsr a                   ; speed 1: half rate
 bra @phase
@fullrate:
 lda frame_count
@phase:
 clc
 adc actor_home_y,x
 and #$00FF
 asl a
 asl a
 asl a
 phx
 tax
 lda.l PendTab,x
 sta clk_dx
 lda.l PendTab+2,x
 sta clk_rise
 lda.l PendTab+4,x
 sta clk_rod
 lda.l PendTab+6,x
 sta clk_step
 plx
 lda actor_home_x,x
 clc
 adc clk_dx
 sta actor_x,x
 clc
 adc #8
 lsr a
 lsr a
 lsr a
 lsr a
 sta actor_tx,x
 lda actor_home_y,x
 sec
 sbc clk_rise
 sta actor_y,x
 clc
 adc #8
 lsr a
 lsr a
 lsr a
 lsr a
 sta actor_ty,x
 ; screen position of the bob's centre
 lda actor_x,x
 clc
 adc #8
 sec
 sbc cam_x
 sta clk_cx
 lda actor_y,x
 clc
 adc #4
 sec
 sbc cam_y
 sta clk_cy
 lda clk_cx               ; off to the side: nothing (the rod leans in from there, but the shaft is narrow)
 clc
 adc #32
 cmp #256 + 64
 bcc +
 rts
+
 lda actor_pal,x
 ora #$2000               ; priority 2: over the floor, under the text
 sta clk_attr
 ; the pivot: fixed in the world, PEND_L px above the bob's centre at rest
 lda actor_home_y,x
 clc
 adc #4 - PEND_L
 sec
 sbc cam_y
 sta clk_py
 cmp #-8 & $FFFF
 bcs +                     ; just above the top: no bracket (signed -8..-1)
 cmp #224
 bcs ++                    ; off screen (below, or far above)
+
 lda actor_home_x,x
 clc
 adc #8 - 8
 sec
 sbc cam_x
 sta t0
 lda clk_py
 sec
 sbc #4
 sta t1
 lda #BRK_TILE
 ora clk_attr
 sta t2
 lda #0
 jsl OamPut
 lda t0
 clc
 adc #8
 sta t0
 lda #BRK_TILE + 1
 ora clk_attr
 sta t2
 lda #0
 jsl OamPut
++
 ; the bob: four 16x16 sprites, if any of it is on screen
 lda clk_cy
 clc
 adc #16
 bmi @rod                 ; above the top
 cmp #224 + 32
 bcs @rod                 ; below the bottom
 lda clk_cx
 sec
 sbc #16
 sta t0
 lda clk_cy
 sec
 sbc #16
 sta t1
 ldy #PEND_TILE
 jsr PendPut16
 lda clk_cx
 sta t0
 ldy #PEND_TILE + 2
 jsr PendPut16
 lda clk_cy
 sta t1
 ldy #PEND_TILE + 34
 jsr PendPut16
 lda clk_cx
 sec
 sbc #16
 sta t0
 ldy #PEND_TILE + 32
 jsr PendPut16
@rod:
 ; segments from the clevis up to the top of the screen, x stepping toward the
 ; pivot: clk_fx = the rod's offset from the bob's centre in 1/16 px
 lda clk_step
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a                    ; step / 16: 1/16 px per segment
 sta clk_step
 cmp #$8000
 ror a                    ; half a step: the first segment's middle
 eor #$FFFF
 inc a
 sta clk_fx
 lda clk_cy
 sec
 sbc #24
 sta clk_sy
 lda #40
 sta clk_n
@seg:
 lda clk_sy
 clc
 adc #4
 sec
 sbc clk_py
 bmi @done                ; past the pivot (signed): the bracket holds the top
 lda clk_sy
 cmp #-8
 bmi @done                ; past the top (signed)
 cmp #224
 bpl @skip                ; still below the bottom
 lda clk_fx
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 cmp #$8000
 ror a
 clc
 adc clk_cx
 sec
 sbc #4
 sta t0
 lda clk_sy
 sta t1
 lda clk_rod
 clc
 adc #ROD_TILE
 ora clk_attr
 sta t2
 lda #0
 jsl OamPut
@skip:
 lda clk_fx
 sec
 sbc clk_step
 sta clk_fx
 lda clk_sy
 sec
 sbc #8
 sta clk_sy
 dec clk_n
 bne @seg
@done:
 ; the bob's shadow on the floor under it (Ch8 art r4: the danger zone reads), last so it's behind the bob
 lda actor_home_y,x
 clc
 adc #16
 sec
 sbc cam_y
 cmp #216
 bcs @noshade              ; off screen (unsigned: above the top wraps high)
 sta t1
 lda clk_cx
 sec
 sbc #8
 sta t0
 lda #SHD_TILE
 ora clk_attr
 sta t2
 lda #0
 jsl OamPut
 lda t0
 clc
 adc #8
 sta t0
 lda #SHD_TILE + 1
 ora clk_attr
 sta t2
 lda #0
 jsl OamPut
@noshade:
 rts

; t0, t1 = screen x, y (16 bit); Y = tile. A 16x16 sprite if it's on screen.
PendPut16:
 .ai16
 lda t1
 cmp #224
 bpl +                    ; below the bottom (or past 255: would wrap to the top)
 cmp #-16
 bmi +
 tya
 ora clk_attr
 sta t2
 lda #1
 jsl OamPut
+
 rts

; The tick: a shudder that runs down the screen every CLK_JOLT_PERIOD+1 frames.
JoltTick:
 .ai16
 lda hw_lb                  ; hwfx's letterbox owns ch7 (cutscenes): no tick while it is up
 ora hw_lbh
 beq +
 stz clk_jt
 rts
+
 lda inidisp_shadow         ; a fade in progress owns the brightness
 and #$00FF
 cmp #$000F
 bne @stop
 lda clk_jt
 bne @run
 lda frame_count
 and #CLK_JOLT_PERIOD
 beq +
 rts
+
 A8                         ; set ch7 up at each wave (hwfx may have used it since)
 stz $4370                  ; mode 0: INIDISP once a line
 stz $4371                  ; B = $00: INIDISP
 lda #$7E
 sta $4374
 A16
 lda #clk_tbl
 sta $4372
 lda #1
 sta clk_jt
@run:
 ; the beat: a band of shade (12, 10, 12: 8 lines each) running down the screen, 14 lines a frame
 lda clk_jt
 dec a
 sta t0
 asl a
 asl a
 asl a
 asl a
 sec
 sbc t0
 sbc t0
 sta t1                   ; (jt - 1) * 14: the band's top line
 ldy #0
 lda t1
 jsr JoltRun15
 lda #8 | (12 << 8)        ; review r3: a touch stronger (was 13, 11, 13) so it reads in a still
 jsr JoltEntry
 lda #8 | (10 << 8)
 jsr JoltEntry
 lda #8 | (12 << 8)
 jsr JoltEntry
 lda #1 | (15 << 8)        ; and full brightness to the bottom (HDMA holds the last value)
 jsr JoltEntry
 A8
 lda #0
 sta clk_tbl,y
 lda hdmaen_shadow
 ora #$80
 sta hdmaen_shadow
 A16
 inc clk_jt
 lda clk_jt
 cmp #CLK_JOLT_LEN + 1
 bcc +
@stop:
 lda clk_jt
 beq +
 stz clk_jt
 A8
 lda hdmaen_shadow
 and #$7F
 sta hdmaen_shadow
 A16
+
 rts

; A = lines (0-224) at full brightness, in entries of at most 127 lines.
JoltRun15:
 .ai16
-
 cmp #0
 beq @done
 cmp #128
 bcc +
 pha
 lda #127 | (15 << 8)
 jsr JoltEntry
 pla
 sec
 sbc #127
 bra -
+
 ora #15 << 8
 jsr JoltEntry
@done:
 rts

; A = count | value << 8: one 2-byte entry at clk_tbl + Y.
JoltEntry:
 .ai16
 sta clk_tbl,y
 iny
 iny
 rts

; FieldMain, after SightCheck: a bob reaching the player runs its script once a pass.
ClockCheck:
 php
 AI16
 ldx #2
@loop:
 lda actor_flags,x
 and #AF_ACTIVE
 beq @next
 lda actor_mtype,x
 and #$007F
 cmp #MT_SWING
 bne @next
 lda actor_x,x
 sec
 sbc actor_x
 bpl +
 eor #$FFFF
 inc a
+
 cmp #40
 bcc +
 lda.l ClkBit,x           ; far from the player: ready for the next pass
 eor #$FFFF
 and clk_latch
 sta clk_latch
 bra @next
+
 cmp #18
 bcs @next
 lda actor_y              ; the bob's reach: the ledge it sweeps, from 40 px above its home row to 24 px
 sec                      ; below (the home row, not the risen bob: at the ends of a swing the bob rises
 sbc actor_home_y,x       ; 46 px, and the raised reach caught the party in the wall niches and the stairs)
 clc
 adc #40
 cmp #64
 bcs @next
 lda.l ClkBit,x
 and clk_latch
 bne @next
 lda.l ClkBit,x
 ora clk_latch
 sta clk_latch
 lda actor_script,x
 beq @next
 stx scr_actor
 jsl RunScript
 bra @done
@next:
 inx
 inx
 cpx #NUM_ACTORS*2
 bne @loop
@done:
 plp
 rtl

ClkBit:
 .dw $0001, $0002, $0004, $0008, $0010, $0020, $0040, $0080
 .dw $0100, $0200, $0400, $0800, $1000, $2000, $4000, $8000
