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
 stz clk_bl                 ; the heart's gold bloom (HandBloom) starts dark on each entry
 stz clk_lv
 stz clk_bsv
 stz clk_rise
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
 ora clk_jt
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

; The heart's clock hands (art r14/r15): both hands are sprites on MAP_CLOCK_HEART from the first frame to the last
; (r15: painted beams that swapped to a sprite rod read as three styles), so the dial (ts_clock face_decal) is
; painted without them. The minute hand leans clk_ha degrees left of XII (negative: right; 30 = XI), the hour
; hand clk_hh (10 at rest). They move in beats (r15: "one glide, no Tick, no Tock"): a quick ease-out to the new
; place with an overshoot and settle (BeatCurve: a two-frame snap, art r16 "Tick eases, Tock snaps"), then a hold. Where they want to be comes from the
; ending's flags (art r21): none 42/15, CK_TICK 27/15, CK_TOCK XII/15, CK_RUN on from XII a minute (6 degrees) every
; RUN_PERIOD frames, the hour hand three degrees a minute to XII ("And the Deep Clock turns": it keeps going). Each
; landing sparks a glint just past the minute hand's tip; Tock and each minute of the run also light the dial gold
; from the hub out (HandBloom, art r18). The XII lamp stands far enough right (ts_clock STAND_FEET[0]) that the hand never crosses it.
; Drawn from the hub (world HAND_HX, HAND_HY): the minute hand first (in front), up in 8-row segments (HandTab),
; then the hour hand as rows of 24 px strips (HourTab), in the player's sprite palette, after the actors (so Mira
; in the chair stays in front). Tiles take the pendulum's slots (no pendulums in the heart): minute segments at
; ROD_TILE, tips at PEND_TILE, near-XII line tiles at 106-115/120-127 (HandXChr), the hour strips and glints at
; HOUR_TILE.
HAND_HX = 264
HAND_HY = 296
HOUR_TILE = 177               ; OBJ tiles 177-223: the hour strips (HOUR_NK sets of HOUR_ROWS * 3), 2 glints
RUN_PERIOD = 40
; art r21 (two hands at XII read as one shape for six rounds of styling): the hands never share an axis. The minute
; hand starts at 42 (seven minutes to), Tick takes it to 27, Tock to XII past the hour hand, which rests at 15 and
; only reaches XII on the last minute of the run, as the dial blooms.
MIN_REST = 42
MIN_TICK = 33                 ; art r22: at 27 the minute hand's foot ran onto the hour hand's stem
HOUR_REST = 15
RUN_BEATS = 5                 ; XII -> I (art r16: Orla stands clear of that path, 19,15)
BEAT_LEN = 4
BEAT_LAND = 2                 ; the frame the beat reaches its mark (the overshoot follows)
GLINT_LEN = 10
BeatCurve: .db 10, 16, 16, 16     ; sixteenths of the move: a two-frame snap that lands dead (art r17: Tick sprang back,
                                   ; Tock didn't; overshoot frames near XII showed the line's pixel steps as a kink)
RunMin: .dw 0, 0, -18, -22, -26, -30   ; minute lean per run beat (index clk_rb 0..RUN_BEATS)
HandFrame:
 .ai16
 lda map_id
 cmp #MAP_CLOCK_HEART
 beq +
 lda #MIN_REST
 sta clk_ha
 lda #HOUR_REST
 sta clk_hh
 stz clk_bt
 stz clk_gl
 stz clk_rn
 stz clk_rb
 stz clk_bl
 stz clk_lv
 stz clk_bsv
 stz clk_rise
 rts
+
 lda clk_upl
 bne +
 inc clk_upl
 QVRAM HandChr, VRAM_OBJ_TILES + ROD_TILE * 16, 17 * 32
 QVRAM HandChr + 17 * 32, VRAM_OBJ_TILES + PEND_TILE * 16, 17 * 32
 QVRAM HourChr, VRAM_OBJ_TILES + HOUR_TILE * 16, (HOUR_NK * HOUR_ROWS * 3 + 2) * 32
 QVRAM HandXChr, VRAM_OBJ_TILES + 106 * 16, 10 * 32       ; art r18: the near-XII line tiles (clockfx_art EXACT_TILES)
 QVRAM HandXChr + 10 * 32, VRAM_OBJ_TILES + 120 * 16, 8 * 32
 QVRAM HandXTipChr, VRAM_OBJ_TILES + 241 * 16, 15 * 32   ; art r19: the near-XII tips (clockfx_art EXACT_TIP_TILES)
+
 .ai16                      ; QVRAM's plp: the assembler tracks widths in line order
 ; where the hands want to be: t3 minute, t4 hour
 lda #F_CK_RUN
 jsl TestFlag
 beq @norun
 lda clk_rn                 ; a minute every RUN_PERIOD frames, the first at once
 bne +
 lda clk_rb
 cmp #RUN_BEATS
 bcs +
 inc clk_rb
+
 inc clk_rn
 lda clk_rn
 cmp #RUN_PERIOD
 bcc +
 stz clk_rn
+
 lda clk_rb                 ; minute: RunMin (art r25: XII straight to the 1:3 angle; the near-vertical
 asl a                      ; leans read as a zigzag for ten rounds, so the run holds XII a beat, then steps)
 tax
 lda.l RunMin,x
 sta t3
 lda clk_rb                 ; hour: HOUR_REST - 3 * beats, at XII on the last minute (art r21); past it
 asl a                      ; the clamp holds it at XII
 adc clk_rb
 eor #$FFFF
 sec
 adc #HOUR_REST
 sta t4
 bra @want
@norun:
 lda #MIN_REST
 sta t3
 lda #HOUR_REST             ; the hour hand stays at rest through Tick and Tock (the minute hand passes it)
 sta t4
 lda #F_CK_TICK
 jsl TestFlag
 beq +
 lda #MIN_TICK
 sta t3
+
 lda #F_CK_TOCK
 jsl TestFlag
 beq @want
 stz t3
@want:
 lda clk_bt
 bne @beat
 lda clk_ha                 ; at rest: start a beat if either hand is off its mark
 cmp t3
 bne +
 lda clk_hh
 cmp t4
 beq @draw
+
 lda clk_ha
 sta clk_m0
 lda t3
 sta clk_m1
 lda clk_hh
 sta clk_h0
 lda t4
 sta clk_h1
@beat:
 ldx clk_bt
 lda.l BeatCurve,x
 and #$00FF
 sta t5                     ; f / 16
 lda clk_m1
 sec
 sbc clk_m0
 jsr BeatMul
 clc
 adc clk_m0
 sta clk_ha
 clc                        ; art r27 (the run's in-between frame at -11 drew thick at the top, 3/3) and r28 (rounding
 adc #18                    ; it to -12 made the first step two jumps 2 frames apart, a stutter, 3/3): within 18 degrees
 cmp #37                    ; of XII a beat's in-between frames hold where the hand was, so it moves in one clean tick
 bcs @nosnap                ; to the drawn lean it lands on
 lda t5
 cmp #16
 bcs @nosnap
 lda clk_m0
 sta clk_ha
@nosnap:
 lda clk_h1
 sec
 sbc clk_h0
 jsr BeatMul
 clc
 adc clk_h0
 sta clk_hh
 inc clk_bt
 lda clk_bt
 cmp #BEAT_LAND
 bne +
 jsr BloomBeat              ; gold light runs out across the dial (and a glint on Tick/Tock)              ; at XII and after: gold light runs out across the dial
+
 lda clk_bt
 cmp #BEAT_LEN
 bcc @draw
 stz clk_bt
 lda clk_m1
 sta clk_ha
 lda clk_h1
 sta clk_hh
@draw:
 ; clamp to the tables
 lda clk_ha
 bpl +
 cmp #-HAND_AMAX
 bcs ++
 lda #-HAND_AMAX
 bra ++
+
 cmp #HAND_AMAX + 1
 bcc ++
 lda #HAND_AMAX
++
 sta clk_ha
 lda clk_hh
 bpl +
 cmp #HOUR_MIN
 bcs ++
 lda #HOUR_MIN
 bra ++
+
 cmp #HOUR_MAX + 1
 bcc ++
 lda #HOUR_MAX
++
 sta clk_hh
 lda actor_pal
 ora #$2000                 ; priority 2: over the floor, under the text
 sta clk_attr
 ; the minute hand
 lda clk_ha
 clc
 adc #HAND_AMAX
 sta t3                     ; * HAND_ROW (22: art r19 packed the table, bank $EB is full)
 asl a
 sta t4
 asl a
 asl a
 clc
 adc t4
 adc t3
 asl a
 tax                        ; X = HandTab row
 stx clk_step               ; (pendulum scratch; none in the heart) for the glint's offset
 lda.l HandTab,x
 and #$00FF
 sta clk_n                  ; segments
 lda #HAND_HY - HAND_R0 - 8 ; the lowest segment's top (art r22: HAND_R0 16, the hand reaches the hub ring at 42)
 sec
 sbc cam_y
 sta clk_sy
 ldy #0
@seg:
 lda.l HandTab+1,x
 and #$00FF
 sta clk_rod                ; this segment's OBJ tile (its own slope, so the segments join: art r16; near XII the
                            ; true line row by row, art r18; the last is a tip tile)
 lda.l HandTab+2,x
 jsr SByte
 clc
 adc #HAND_HX
 sec
 sbc cam_x
 sta t0
 lda clk_sy
 sta t1
 iny
 lda clk_rod
 ora clk_attr
 sta t2
 cpy clk_n
 bne +
 lda clk_gl                 ; the glint over the tip as it lands
 beq +
 jsr HandGlint
+
 jsr HandPut
 inx
 inx
 lda clk_sy
 sec
 sbc #8
 sta clk_sy
 cpy clk_n
 bne @seg
 ; the hour hand
 lda clk_hh
 sec
 sbc #HOUR_MIN
 asl a
 sta t3
 asl a
 clc
 adc t3                     ; * 6
 tax                        ; X = HourTab row (HOUR_ROWS + 1 bytes)
 lda.l HourTab,x
 and #$00FF
 sta t3
 asl a
 asl a
 asl a
 asl a
 sec
 sbc t3                     ; * HOUR_ROWS * 3 (15)
 clc
 adc #HOUR_TILE
 ora clk_attr
 sta clk_rod                ; this row's left tile
 lda #HAND_HY - HOUR_R0 - 8
 sec
 sbc cam_y
 sta clk_sy
 ldy #0
@hrow:
 lda.l HourTab+1,x
 jsr SByte
 clc
 adc #HAND_HX
 sec
 sbc cam_x
 sta t0
 lda clk_sy
 sta t1
 lda clk_rod
 sta t2
 jsr HandPut
 lda t0
 clc
 adc #8
 sta t0
 lda clk_rod
 inc a
 sta t2
 jsr HandPut
 lda t0
 clc
 adc #8
 sta t0
 lda clk_rod
 inc a
 inc a
 sta t2
 jsr HandPut
 lda clk_rod                ; art r17: 24 px strips (the spade head)
 clc
 adc #3
 sta clk_rod
 inx
 lda clk_sy
 sec
 sbc #8
 sta clk_sy
 iny
 cpy #HOUR_ROWS
 bne @hrow
 lda clk_gl
 beq +
 dec clk_gl
+
 jmp HandBloom

; Art r18 ("no payoff": after Tock the hand stepped and the screen faded with nothing lighting across the dial;
; r17's rim sparks read as stray "+" pixels left on XII). The dial's own colours bloom gold from the hub out to the
; rim: the face's colours are lerped toward a warm gold, ring by ring, the hub's ring first and each ring
; further out 4 frames behind it (BL_HIST keeps the hub's level for the last 16 frames, every second one). Tock lights it
; halfway (BLOOM_TOCK), each minute of the run sends a pulse out (BLOOM_PULSE over the level), the last minute
; lights it whole (16), and it stays lit through the fade. Colours are saved (BL_SNAP) when the bloom starts.
BLOOM_TICK = 2                ; art r21: the beats stay dim, pulses fall back, so the last minute's bloom is the
BLOOM_TOCK = 2                ; art r27 (the dial warmed a lot from Tock, so the bloom wasn't the first light, 3/3): 4 -> 2;
                              ; first big sustained light (r20's stepping beats lit the dial ~80% before it)
BLOOM_PULSE = 5               ; r23: dimmer, and the outer ring sits them out (HandBloom)
BLOOM_HOLD = 13               ; the hold breathes between this and 16 after the last minute's full flash (r22: 11 strobed)
HOLD_FLASH = 40              ; frames of full light before it settles to BLOOM_HOLD
HOLD_END = 120               ; and the frame the breath stops (all full again before the fade; r24 tried 150 to
                             ; breathe to the fade: lost the A/B 1/3)
BL_SNAP = clk_tbl              ; 2 bytes per BloomTab row: the colours as loaded (clk_tbl is the tick's table: no tick in the heart)
BL_HIST = clk_tbl + 24         ; 8 bytes (after BL_SNAP's 12 rows; art r29: was + 22): the hub's level every fourth frame, (frame_count / 4) & 7
; the golds it blooms toward (r19: one yellow (31,26,12) read olive half way): 0 amber for the outer rings, 3 a
; near-white gold for the hub's ring
BloomTgt:
 .db 31, 21, 7
 .db 31, 29, 18
 .db 31, 15, 4                    ; 6: the beats' ember amber (before the bloom)
; per colour: CGRAM index, ring (0 = the hub's; each ring further out follows 8 frames later: r19 wants a wave), most of
; the way it goes (sixteenths; the inner face stays darker than the rim so the gold hands still read on it), its gold in
; BloomTgt (0 amber, 3 near-white). The heart's face is palette 6 (ts_clock FACE/GOLD after unify: 6-7 gold, 8-11 the
; face's ground, chapter ring, sunburst, halo); palette 7 (the tiles that mix the dial with the chair, stands or wall) holds
; copies of some, which must follow or they show as dark boxes. Art r29: BloomTab and BLOOM_N are generated
; (clockfx_art.bloom_tab, build/gfx/clockfx.asm) from the tileset's palette, since the copies' slots move.

; A beat landed. Art r19 ("the bloom is used up early", "glints float", 3rd round): Tick and Tock get the tip glint
; and light the dial a little and then halfway; the run's minutes get no glint, only a pulse out; the last minute
; lights it whole (near-white gold).
BloomBeat:
 .ai16
 lda #F_CK_RUN
 jsl TestFlag
 bne @run
 lda #GLINT_LEN
 sta clk_gl
 lda clk_m1
 dec a
 bmi +
 lda #BLOOM_TICK            ; Tick
 sta clk_bl
 rts
+
 lda #BLOOM_TOCK            ; Tock
 sta clk_bl
 rts
@run:
 lda clk_rb
 cmp #RUN_BEATS
 bcc +
 lda #16                    ; the last minute: all of it
 sta clk_bl
 lda #1                     ; and the hold's clock starts (HandBloom)
 sta clk_rise
 rts
+
 lda #BLOOM_TOCK + BLOOM_PULSE   ; a minute of the run: a pulse eases up out of the hub and falls back (HandBloom)
 sta clk_bl
 rts

HandBloom:
 .ai16
 lda clk_rise               ; the hold (clk_rise: the pendulums' scratch; none in the heart)
 beq @pulse
 cmp #HOLD_END
 bcs @settle
 inc clk_rise               ; the last minute's full flash, then the hold breathes, then settles full
 cmp #HOLD_FLASH
 bcc @nohold
 lda frame_count            ; in the hold the hub's level moves every eighth frame between BLOOM_HOLD and 16 (a
 and #7                     ; ~50-frame breath), so with each ring 8 frames behind the one inside it, bands of light
 bne @lvdone                ; keep running out across the dial (art r20: nothing moved; r22: every 4th frame strobed)
 lda clk_lv
 cmp clk_bl
 bne @nohold
 lda clk_bl
 cmp #16
 lda #BLOOM_HOLD
 bcc +
 sta clk_bl
 bra @nohold
+
 lda #16
 sta clk_bl
 bra @nohold
@settle:                    ; art r23 (the fade froze a breath: a dark inner disc in a gold rim): the breath ends
 lda #16                    ; well before the script's fade, the whole dial full
 sta clk_bl
 bra @nohold
@pulse:
 lda frame_count            ; before the bloom the level moves every second frame (art r24: the pulse's attack
 lsr a                      ; reached the rings as a one-sample jump): ~10 frames up, ~10 down
 bcc @lvdone
 lda clk_lv                 ; before the bloom (art r22: the run's pulses snapped in 4 f): a pulse rises to its
 cmp clk_bl                 ; peak a step a frame, then the target drops back to Tock's level
 bne @nohold
 lda clk_bl
 cmp #BLOOM_TOCK + 1
 bcc @nohold
 lda #BLOOM_TOCK
 sta clk_bl
@nohold:
 lda clk_lv                 ; the hub's level steps toward the target, one a frame
 cmp clk_bl
 beq ++
 bcc +
 dec a
 bra ++
+
 inc a
++
 sta clk_lv
@lvdone:
 lda clk_lv
 ora clk_bsv
 bne +
 rts                        ; dark and never lit: leave the palette be
+
 lda clk_bsv
 bne @saved
 ldy #0                     ; first light: save the colours
 ldx #0
-
 phx
 tyx
 lda.l BloomTab+1,x         ; art r31 (a one-step seam by the XII lamp in the ramp, 3/3): a palette 7 copy (ring
 and #$0080                 ; bit 7) starts from its dial colour's saved value, not its own near copy, so both
 beq @own                   ; tiles ramp through the same colours
 plx
 lda BL_SNAP - 2,x
 bra @put
@own:
 lda.l BloomTab,x
 and #$00FF
 asl a
 tax
 lda pal_buf,x
 plx
@put:
 sta BL_SNAP,x
 inx
 inx
 iny
 iny
 iny
 iny
 cpy #BLOOM_N * 4
 bne -
 inc clk_bsv
 ldx #7                     ; and the history starts dark
-
 A8
 stz BL_HIST,x
 A16
 dex
 bpl -
@saved:
 lda frame_count
 lsr a
 lsr a
 and #7
 tax
 A8
 lda clk_lv
 sta BL_HIST,x
 A16
 ldy #0                     ; Y = BloomTab row * 4
 stz t4                     ; t4 = BL_SNAP offset (row * 2)
@col:
 tyx
 lda.l BloomTab+1,x         ; ring -> the hub's level 2 * ring samples ago
 and #$007F                 ; (bit 7: a palette 7 copy)
 asl a
 sta t3
 lda frame_count
 lsr a
 lsr a
 sec
 sbc t3
 and #7
 tax
 lda BL_HIST,x
 and #$00FF
 sta t5
 lda t3                     ; art r29 (the pulse's tracery snapped on in one step, 3/3): the history keeps one
 beq @nolerp                ; sample per 4 frames and the level climbs 2 in that time, so a ring further out jumped
 txa                        ; two levels at once; now each ring lerps toward the next sample by (frame_count & 3) / 4
 inc a
 and #7
 tax
 lda BL_HIST,x
 and #$00FF
 sec
 sbc t5
 sta t1                     ; the step to the next sample (signed; t1 is free until the colour is built)
 lda frame_count
 and #3
 tax
 lda #0
-
 cpx #0
 beq +
 clc
 adc t1
 dex
 bra -
+
 cmp #$8000                 ; / 4, keeping the sign
 ror a
 cmp #$8000
 ror a
 clc
 adc t5
 sta t5
@nolerp:
 lda t3                     ; the outer ring (bars, numerals, bezel, ground):
 cmp #6
 bne @r3done
 lda clk_rise
 bne +
 lda t5                     ; before the bloom it stays at Tock's level (art r23: the run's pulses lit the lattice
 cmp #BLOOM_TOCK + 1        ; and spent the bloom early); only the bloom lights it
 bcc @r3done
 lda #BLOOM_TOCK
 sta t5
 bra @r3done
+
 cmp #HOLD_FLASH            ; once the hold breathes it stays full (art r22: the whole dial stepping strobed), so
 bcc @r3done                ; only the hub's glow, sunburst and chapter band breathe
 lda #16
 sta t5
@r3done:
 tyx
 lda.l BloomTab+2,x
 and #$00FF
 jsr BeatMul                ; level * reach / 16
 sta t5                     ; f (sixteenths) for this colour
 tyx
 lda.l BloomTab+3,x         ; its gold (BloomTgt offset)
 and #$00FF                 ; (art r25: the hub's disc too: its pulse toward the near-white read khaki)
 ldx t5
 cpx #9
 bcs +
 lda #6                     ; before the bloom the outer rings warm toward an ember amber (art r22: the beats'
+                           ; part-way lerp to the bloom's gold read olive on the dark dial; r23: at the bloom's
                            ; start too, so any colour under half way warms toward ember, not gold)
 sta clk_cx                 ; (pendulum scratch; none in the heart)
 ldx t4
 lda BL_SNAP,x
 sta t3                     ; the saved colour
 and #$001F                 ; red
 sta t2
 ldx clk_cx
 lda.l BloomTgt+0,x
 and #$00FF
 sec
 sbc t2
 jsr BeatMul
 clc
 adc t2
 sta t1                     ; the new colour, built up in t1
 lda t3
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 and #$001F                 ; green
 sta t2
 ldx clk_cx
 lda.l BloomTgt+1,x
 and #$00FF
 sec
 sbc t2
 jsr BeatMul
 clc
 adc t2
 asl a
 asl a
 asl a
 asl a
 asl a
 ora t1
 sta t1
 lda t3
 xba
 lsr a
 lsr a
 and #$001F                 ; blue
 sta t2
 ldx clk_cx
 lda.l BloomTgt+2,x
 and #$00FF
 sec
 sbc t2
 jsr BeatMul
 clc
 adc t2
 xba
 asl a
 asl a
 ora t1
 sta t1
 tyx
 lda.l BloomTab,x
 and #$00FF
 asl a
 tax
 lda t1
 cmp pal_buf,x
 beq +
 sta pal_buf,x
 lda #1
 sta pal_dirty
+
 inc t4
 inc t4
 iny
 iny
 iny
 iny
 cpy #BLOOM_N * 4
 bne @col
 rts

; A = a table byte: sign-extended to 16 bits.
SByte:
 .ai16
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 rts

; A = signed move (degrees), t5 = sixteenths: A = round(move * t5 / 16), signed.
BeatMul:
 .ai16
 stz t6                     ; sign
 cmp #$8000
 bcc +
 eor #$FFFF
 inc a
 inc t6
+
 sta t7
 lda #8                     ; rounding
 ldx t5
 beq +
-
 clc
 adc t7
 dex
 bne -
+
 lsr a
 lsr a
 lsr a
 lsr a
 ldx t6
 beq +
 eor #$FFFF
 inc a
+
 rts

; t0, t1, t2 = an 8x8 sprite (screen x, y, tile + attr) if it's on screen (OamPut drops x off screen).
HandPut:
 .ai16
 lda t1
 cmp #224
 bpl +                      ; below the bottom (or past 255: would wrap to the top)
 cmp #-8
 bmi +
 phx
 phy
 lda #0
 jsl OamPut
 ply
 plx
+
 rts

; The glint (before the tip, so in front of it): big for its first half, then small. Keeps t0-t2.
HandGlint:
 .ai16
 phx
 lda t2
 pha
 lda t0
 pha
 ldx clk_step               ; the glint's x from the tip tile (HandTab's last byte)
 lda.l HandTab+HAND_ROW-1,x
 jsr SByte
 clc
 adc t0
 sta t0
 lda clk_gl
 cmp #GLINT_LEN / 2 + 1
 lda #HOUR_TILE + HOUR_NK * HOUR_ROWS * 3
 bcs +
 inc a
+
 ora clk_attr
 sta t2
 lda t1
 pha
 sec
 sbc #3                     ; art r19: centred on the point (glint centre 3,3)
 sta t1
 jsr HandPut
 pla
 sta t1
 pla
 sta t0
 pla
 sta t2
 plx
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
 lda clk_jolt
 beq @stop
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
