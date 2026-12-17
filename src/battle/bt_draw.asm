; ---------------------------------------------------------------------------
; Battle display: per-frame update, sprites, status window, messages,
; damage numbers, palette flashes and enemy death fades.
; ---------------------------------------------------------------------------

; lowest t1 a popup may start at: pop_y = t1 + 4, and the bounce lifts it up to 13 px (PopBounce), so the
; peak stays at y 40, under the caption box (clamping only the start let the bounce carry the tall Warden arms'
; numbers under it, FX review r10 P1-3)
POP_MINY = 49

POP_FRAMES = 40          ; a damage number's life (FF6 / CT keep theirs ~40-60: presentation r2)
; One battle frame: effects, sprites, vblank.
BtFrame:
 .ai16
 phx
 phy
 inc bt_frame
 jsr BtUpdateEnemyPals
 jsl FxTick
 jsr BtDrawSprites
 jsl WaitFrame
 lda.l BT_CAPHIDE         ; a deferred caption close (BtActionEnd)
 beq +
 dec a
 sta.l BT_CAPHIDE
 bne +
 jsr MsgHide
+
 lda.l BT_STDEF           ; a hit's HP rows, a frame after its impact (BtResolve, FX review r15 P2-3)
 beq +
 lda #0
 sta.l BT_STDEF
 jsr BtDrawStatus
+
 ply
 plx
 rts

; Wait A frames.
BtWait:
 .ai16
 phx
 jsr BtSpeedScale
 tax
-
 jsr BtFrame
 dex
 bne -
 plx
 rts

; A frames scaled by the battle speed option (cfg_bspd: 0 half, 1 as is, 2 x1.5); at least 1.
BtSpeedScale:
 .ai16
 pha
 lda cfg_bspd
 and #$00FF
 beq @fast
 cmp #2
 beq @slow
 pla
 rts
@fast:
 pla
 lsr a
 bne +
 inc a
+
 rts
@slow:
 pla
 sta t7
 lsr a
 clc
 adc t7
 rts

; Wait A frames or until A/B is pressed.
BtWaitOrButton:
 .ai16
 phx
 jsr BtSpeedScale
 tax
-
 jsr BtFrame
 lda pad_pressed
 and #PAD_A | PAD_B
 bne +
 dex
 bne -
+
 plx
 rts

; ---------------------------------------------------------------------------
; sprites
; ---------------------------------------------------------------------------
BtDrawSprites:
 .ai16
 jsl OamClear
 stz bt_upl_busy
 ; cursor first (on top)
 lda cursor_on
 beq @nocursor
 lda cursor_x
 sta t0
 lda bt_frame
 and #$0010
 beq +
 lda cursor_on
 cmp #1
 beq @l
 inc t0
 bra +
@l:
 dec t0
+
 lda cursor_y
 sta t1
 lda #OBJ_CURSOR | (PAL_UI << 9) | $3000
 sta t2
 lda cursor_on
 cmp #2
 bne +
 lda t2
 ora #$4000              ; point right at the party
 sta t2
+
 lda #1
 jsl OamPut
@nocursor:
 ; marker over the member choosing a command
 ldx bt_active
 bmi @nomark
 lda b_x,x
 sec
 sbc #8
 sta t0
 lda bt_frame
 lsr a
 lsr a
 lsr a
 and #$0003
 cmp #3
 bne +
 lda #1
+
 clc
 adc b_y,x
 sec
 sbc #29                 ; 3 px above the head top (b_y - 16; painted heroes ~40 px tall)
 sta t1
 lda #OBJ_MARK | (PAL_UI << 9) | $3000
 sta t2
 lda #1
 jsl OamPut
@nomark:
 jsr BtDrawPopups
 jsr BtDrawFx
 jsl FxDraw
 ; sprite review r5 P1-1: a hero out of the line (dashing in, striking, walking back)
 ; is drawn first, so it passes over the heroes it runs past instead of merging
 ldx bt_cur
 cpx #NB_PARTY*2
 bcs @nofirst
 lda b_offx,x
 beq @nofirst
 lda b_flags,x
 and #BF_PRESENT
 beq @nofirst
 jsr BtDrawMember
@nofirst:
 ; party, front row (last slot) first so it overlaps the row behind
 ldx #NB_PARTY*2-2
-
 lda b_flags,x
 and #BF_PRESENT
 beq +
 cpx bt_cur
 bne @draw
 lda b_offx,x
 bne +                   ; already drawn on top
@draw:
 jsr BtDrawMember
+
 dex
 dex
 bpl -
 jmp BtDrawShadows

; Ground shadows (OBJ priority 2: over the backdrop, under the BG1 enemies and
; behind the party, which is drawn first). Party: 32 px at the feet, 2 px
; right of centre (light from the upper left). Enemies:
; about 3/4 of the picture width at its base; hovering ones get a narrower
; shadow 10 px below the picture.
BtDrawShadows:
 .ai16
 ldx #NB_PARTY*2-2
-
 lda b_flags,x
 and #BF_PRESENT
 beq +
 lda b_status,x
 and #ST_SWALLOW
 bne +
 lda b_x,x
 sec
 sbc #14
 clc
 adc b_offx,x
 sta t0
 lda b_y,x
 clc
 adc #19
 sta t1
 lda #2                  ; middle tiles
 jsr BtShadow
+
 dex
 dex
 bpl -
 lda m7_on               ; Mode 7: the lens hangs in the air, no ground shadows
 beq +
 rts
+
 ldx #SLOT_ENEMY*2
-
 lda b_flags,x
 and #BF_ALIVE
 beq @nexte
 lda b_w,x
 sta t3
 lsr a
 lsr a                   ; w/4
 sta t4
 lda t3
 sec
 sbc t4                  ; 3/4 of the width (tiles)
 ldy b_fly,x
 beq +
 lsr a                   ; hovering: half that
+
 sec
 sbc #2                  ; minus the two end tiles
 bpl +
 lda #0
+
 sta t4                  ; middle tile count
 asl a
 asl a
 asl a
 clc
 adc #16                 ; shadow width in pixels
 lsr a
 sta t3                  ; half width
 lda b_x,x
 sec
 sbc t3
 clc
 adc b_offx,x            ; follows the lunge
 sta t0
 lda b_ty,x
 clc
 adc b_h,x
 asl a
 asl a
 asl a                   ; picture bottom (pixels)
 sec
 sbc #5
 ldy b_fly,x
 beq +
 clc
 adc #14
+
 cmp #156                ; keep it above the windows
 bcc +
 lda #156
+
 sta t1
 lda t4
 jsr BtShadow
@nexte:
 inx
 inx
 cpx #16
 bcc -
 rts

; Shadow at (t0, t1) with A middle tiles. Keeps X.
BtShadow:
 .ai16
 phx
 sta t5
 lda #OBJ_SHADOW | (PAL_UI << 9) | $2000
 sta t2
 lda #0
 jsl OamPut
 inc t2
-
 lda t5
 beq +
 lda t0
 clc
 adc #8
 sta t0
 lda #0
 jsl OamPut
 dec t5
 bra -
+
 inc t2
 lda t0
 clc
 adc #8
 sta t0
 lda #0
 jsl OamPut
 plx
 rts

; Draw party member X: 48x48 painted battle frame (tools/art/battle_party.py)
; as up to nine 16x16 OBJ (empty cells skipped by BattlePartyMask). Feet at
; b_y + 23 (frame row 46), centre at b_x. Tiles: BtMemberTile[slot] + {0, 2, 4}
; + 32 per cell row. One frame upload per video frame (bt_upl_busy): a frame
; is 1152 bytes, four at once would overrun the DMA budget and stall the OAM
; build mid-way (flicker).
BtDrawMember:
 .ai16
 lda b_status,x          ; inside the Mire Mother
 and #ST_SWALLOW
 beq +
 rts
+
 lda b_blink,x
 beq +
 dec b_blink,x
 and #$0002
 beq +
 rts
+
 jsr BtMemberPose
 cmp b_upl,x
 beq +
 ldy bt_upl_busy
 bne +
 inc bt_upl_busy
 sta b_upl,x
 jsr BtUploadMemberFrame
+
 lda b_upl,x
 bpl +
 rts                     ; nothing uploaded yet
+
 ; cell mask of the frame in VRAM
 phx
 lda b_id,x
 and #$0003
 tay
 lda b_upl,x
-
 dey
 bmi +
 clc
 adc #BP_NPOSES
 bra -
+
 asl a
 tax
 lda.l BattlePartyMask,x
 plx
 sta t4
 stz t5                  ; knockback offset
 stz t1                  ; ... and its drop
 lda b_hit,x
 beq +
 dec b_hit,x
 lsr a                   ; sprite review r8 P1-2 (a 2 px shake read as no reaction): knocked back and down,
 cmp #7                  ; easing home over the 16-frame hit: up to 7 px back (r9: 6 px pushed Osk over Tamsin
 bcc ++                  ; with the old 5-frame ease; FX review r19 P1-1: 5 still read as no flinch) with a
 lda #7                  ; 2 px judder over its first 4 frames, and 3 px down (b_hit / 2 and / 4)
++
 sta t5
 lda b_hit,x
 cmp #12
 bcc ++
 and #1
 beq ++
 lda t5
 sec
 sbc #3
 sta t5
++
 lda b_hit,x
 lsr a
 lsr a
 cmp #3
 bcc ++
 lda #3
++
 sta t1
+
 lda b_x,x
 sec
 sbc #24
 clc
 adc b_offx,x
 clc
 adc t5
 sta t5                  ; left edge
 lda b_y,x
 sec
 sbc #23
 clc
 adc t1                  ; (the hit's drop)
 sta t1
 lda b_status,x           ; asleep: a z drifts up from the head, over and over (r9 P1-2)
 and #ST_SLEEP
 beq @nz
 ldy #0                   ; ... not while a number or MISS is up over this hero (FX review r16 P2-1: they piled up)
-
 lda pop_t,y
 beq +
 lda pop_x,y
 sec
 sbc b_x,x
 clc
 adc #20
 cmp #40
 bcc @nz
+
 iny
 iny
 cpy #16
 bne -
 lda t1
 pha
 lda bt_frame
 lsr a
 lsr a
 and #$000F               ; 0-15 px risen
 pha
 lda t1
 clc
 adc #6
 sec
 sbc 1,s
 sta t1
 pla
 lsr a
 clc
 adc b_x,x                ; drifting right as it rises
 sta t0
 lda #FXT_ZED | (4 << 9) | $3000
 sta t2
 lda #0
 jsl OamPut
 pla
 sta t1
 bra @nb
@nz:
 lda b_status,x           ; blinded: a pair of small stars circles the head (FX review r21 P2-6: the boxed "B"
 and #ST_BLIND            ; tag alone read as unexplained, 3/3; this shows it on the hero, the tag stays)
 beq @nb
 lda t1
 pha
 lda bt_frame
 lsr a
 lsr a
 and #$000F
 phx
 tax
 lda.l BlindOrbitX,x
 and #$00FF
 sta t0
 lda.l BlindOrbitY,x
 and #$00FF
 plx
 clc
 adc t1
 sec
 sbc #4
 sta t1
 lda t0
 clc
 adc b_x,x
 sec
 sbc #10                  ; (orbit 0-12: centred on the head)
 sta t0
 lda bt_frame
 lsr a
 lsr a
 lsr a
 and #$0001
 clc
 adc #FXT_STARS | (4 << 9) | $3000
 sta t2
 lda #0
 jsl OamPut
 lda t0                   ; ... and its partner across the circle
 eor #$FFFF
 sec
 adc b_x,x
 clc
 adc b_x,x
 sec
 sbc #8
 sta t0
 lda 1,s
 sec
 sbc #4
 clc
 adc 1,s
 sec
 sbc t1
 sta t1
 lda #0
 jsl OamPut
 pla
 sta t1
@nb:
 ; palette = hero id (BtLoadPal puts the four tinted hero palettes in 0-3);
 ; the hurt flash tints that palette in place (FxHurtTint)
 jsl FxHurtTint
 lda b_id,x
 and #$0003
 xba
 asl a
 ora #$2000              ; priority 2
 ora.l BtMemberTile,x
 sta t2
 ldy #3                  ; cell rows
@row:
 lda t5
 sta t0
 phy
 ldy #3
@cell:
 lsr t4
 bcc +
 lda #1
 jsl OamPut
+
 lda t0
 clc
 adc #16
 sta t0
 inc t2
 inc t2
 dey
 bne @cell
 ply
 lda t2
 clc
 adc #32-6
 sta t2
 lda t1
 clc
 adc #16
 sta t1
 dey
 bne @row
 rts

; First OBJ tile of each party slot's frame: slots 0-1 in tile rows 0-5,
; slots 2-3 in rows 16-21 (second name table); 128-255 and 352+ are the
; battle effect tiles (battle_obj.py).
BtMemberTile:
 .dw 0, 6, 256, 262

; A = frame to show for member X: hurt while reacting to a hit, lying when
; knocked out, kneeling when below 1/4 HP and idle, guarding, else b_pose;
; idle breathes (frame 10 every other 32 frames, phase by slot).
BtMemberPose:
 .ai16
 lda b_hit,x
 beq +
 lda #POSE_HURT
 rts
+
 lda b_flags,x
 and #BF_ALIVE
 bne +
 lda #POSE_KO
 rts
+
 lda b_pose,x
 bne @pose
 lda b_status,x           ; asleep: slumped (the ready stance read as awake: FX review r9 P1-2)
 and #ST_SLEEP
 beq +
 lda #POSE_WEAK
 rts
+
 lda b_buff,x
 and #BU_GUARD
 beq ++
 lda #POSE_GUARD
 rts
++
 lda b_mhp,x
 lsr a
 lsr a
 cmp b_hp,x
 bcc +
 beq +
 lda #POSE_WEAK
 rts
+
 txa
 asl a
 asl a
 asl a
 asl a                   ; slot*32
 clc
 adc bt_frame
 and #$0020
 beq +
 lda #POSE_BREATH
 rts
+
 lda #POSE_IDLE
 rts
@pose:
 cmp #POSE_VICTORY       ; victory: pump between the two beats every 16 frames (r3)
 bne +
 lda bt_frame
 and #$0010
 beq ++
 lda #POSE_VICTORY2
 rts
++
 lda #POSE_VICTORY
+
 rts

; Queue party member X's frame b_upl (6 rows of 6 tiles, 192 bytes a row)
; into its OBJ tiles (BtMemberTile).
BtUploadMemberFrame:
 .ai16
 phx
 stz t4                  ; 0: poses 0..BP_NMAIN-1 (BattlePartyPtr), 2: the rest (BattlePartyPtr2, bank $F1); t4 as
                         ; BtDrawMember sets it after this returns
 lda b_upl,x
 cmp #BP_NMAIN
 bcc +
 sbc #BP_NMAIN
 ldy #2
 sty t4
+
 sta t2
 xba
 asl a
 asl a                   ; *1024
 sta t3                  ; pose*1024 (t2 = pose)
 lda t2
 xba
 lsr a                   ; *128
 clc
 adc t3                  ; *1152
 sta t2
 lda b_id,x
 and #$0003
 asl a
 asl a
 tax
 lda t4
 bne @x
 lda.l BattlePartyPtr,x
 clc
 adc t2
 sta t2
 lda.l BattlePartyPtr+2,x
 bra @p
@x:
 lda.l BattlePartyPtr2,x
 clc
 adc t2
 sta t2
 lda.l BattlePartyPtr2+2,x
@p:
 and #$00FF
 sta t3
 plx
 phx
 lda.l BtMemberTile,x
 asl a
 asl a
 asl a
 asl a                   ; tile * 16 words
 clc
 adc #VRAM_OBJ_TILES
 sta t6
 ldx #6
@row:
 lda t6
 sta dmaq_arg_vaddr
 lda t2
 sta dmaq_arg_src
 A8
 lda t3
 sta dmaq_arg_src+2
 A16
 lda #192
 sta dmaq_arg_len
 jsl DmaQueueVram
 lda t2
 clc
 adc #192
 sta t2
 lda t6
 clc
 adc #16*16
 sta t6
 dex
 bne @row
 plx
 rts

; ---------------------------------------------------------------------------
; damage numbers
; ---------------------------------------------------------------------------
; Show bt_dmg over slot A (0-6); bt_heal nonzero -> green. $FFFF value = MISS.
BtShowNumberOn:
 .ai16
 phx
 ldx bt_heal              ; a heal on a hero: its HP row rolls now, with the number
 beq +                    ; (it waited for BtActionEnd, ~40 frames: FX review r5)
 cmp #SLOT_ENEMY
 bcs +
 pha
 phy
 jsr BtDrawStatus
 ply
 pla
+
 asl a
 tax
 lda b_x,x
 sta t0
 lda t5
 pha
 lda t3
 pha
 lda #16                  ; overlap step: enemies' numbers move down a row, heroes' up
 sta t3
 lda b_y,x
 sec
 sbc #16                  ; FX review r6 P2-3: at b_y - 6 a boss's number sat on its face for 30 frames
 bmi ++                   ; (under the caption box: bpl let 30 through, the Warden arms' numbers went
 cmp #POP_MINY             ; under its bottom edge, FX review r9 P1-1)
 bcs +
++
 lda #POP_MINY
+
 sta t1
 cpx #SLOT_ENEMY*2
 bcs +
 ; a hero: centred on them, just over the head (the heroes stand 24 px apart
 ; now, and the old x - 12 / feet-level number landed on the neighbour)
 lda b_x,x
 sta t0
 lda b_y,x
 sec
 sbc #21                 ; (r21 P1-3: 3 px higher: the bounce settled Tick's "123" into Tamsin's hair, "129")
                         ; (+4 below: the number's top at b_y - 14, on the hero, not floating over: r14 P1-2d,
                          ; r15 P1-3c: b_y - 22 still sat over the head)
 sta t1
 lda #$FFF0               ; the heroes stand in a staggered line: a number that would cover a neighbour's
 sta t3                  ; goes up a row, over the heads (r4's fixed row down for heroes 2 and 4, and r5's
+                        ; overlap rows down, put MISS and heals on Pell's face: FX review r6 P2-3)
 ; MISS over a hero: a fixed row by slot parity (heroes 2 and 4 a row higher), no overlap search. MISS is
 ; 32 px wide and the heroes 24 apart: the search stepped every label up to the caption and they stacked
 ; "MISSMISS" on a 4-target miss (FX review r12 P1-2)
 lda bt_dmg
 cmp #$FFFF
 bne +
 cpx #SLOT_ENEMY*2
 bcs +
 jsl FxQuietSmallL
 lda.l MissRowY,x         ; just over each head (FX review r18 P1-2: rows 60-100 put four MISS labels up in the
 clc                      ; sky with the Zs and notes): the heads alternate high/low along the line (Mira,
 adc b_y,x                ; Pell, Osk, Tamsin), and Pell and Tamsin's go 6 px lower so 32-px labels clear
 sta t1
 bra @ovskip
+
 ; past any live number it would cover: multi-target hits on enemies standing
 ; close printed "763763" (FX review r5); up to 3 rows. A hero's number stays on its own head (r18 P1-2: the
 ; search lifted Toll's "1" and "17" 50 px off Pell and Tamsin, 0/3; their heads alternate in height along
 ; the line and a 3-digit number is narrower than the 26 px between them): only a second number on the
 ; same hero moves, one row
 phy
 lda #30
 sta t5                   ; how close in x counts as covering
 ldy #3
 cpx #SLOT_ENEMY*2
 bcs @ov
 lda #8
 sta t5
 ldy #1
@ov:
 ldx #0
@o:
 lda pop_t,x
 beq @onext
 lda pop_x,x
 sec
 sbc t0
 bpl +
 eor #$FFFF
 inc a
+
 cmp t5
 bcs @onext
 lda pop_y,x
 sec
 sbc #4
 sec
 sbc t1
 bpl +
 eor #$FFFF
 inc a
+
 cmp #16                  ; (14 let two heroes' 3-digit heals sit edge to edge, FX review r13 P2-3)
 bcs @onext
 lda t1                   ; overlaps: a row further, and check again
 clc
 adc t3
 sta t1
 dey
 bne @ov
 bra @odone
@onext:
 inx
 inx
 cpx #16
 bne @o
@odone:
 ply
@ovskip:
 pla
 sta t3
 pla
 sta t5
 lda t0                   ; whole on screen: MISS spans x-16..x+16, numbers up to 4 digits (r12 P2-1)
 cmp #24
 bcs +
 lda #24
+
 sta t0                   ; the right edge by the label's own width (FX review r18: a flat 224 pulled Tamsin's
 lda #232                 ; 2-digit numbers 14 px left onto Osk's: "2317"; 232 put 3 digits on the edge, r14 P2-4)
 ldx bt_dmg
 cpx #$FFFF
 beq ++                   ; MISS: 16 px each side
 lda #240                 ; (FX review r21 P1-3: 3 digits at 232 still read as jammed on the edge: 8 px margin)
 cpx #10
 bcc ++
 lda #236
 cpx #100
 bcc ++
 lda #228                 ; (236 left 3 digits touching the edge on Tamsin, FX review r19 P2-1)
 cpx #1000
 bcc ++
 lda #224
++
 cmp t0
 bcs +
 sta t0
+
 lda t1                   ; a hero's number stepped up past the caption box: keep it under (r9)
 bmi +
 cmp #POP_MINY
 bcs ++
+
 lda #POP_MINY
 sta t1
++
 ; find a free popup
 ldx #0
-
 lda pop_t,x
 beq +
 inx
 inx
 cpx #16
 bne -
 plx
 rts
+
 lda t0
 sta pop_x,x
 lda t1
 clc
 adc #4
 sta pop_y,x
 lda bt_dmg
 sta pop_val,x
 ; numbers of one multi-target action come in 5 frames apart (Blaze's four bunched at once: FX review r11
 ; P1-2): 5 more frames' wait for each popup still in its first 5 frames (or still waiting)
 lda #POP_FRAMES
 sta t2
 ldy #0
-
 lda pop_t,y
 cmp #POP_FRAMES - 4
 bcc +
 lda bt_dmg               ; a MISS waits 9 (FX review r20 P1-2: four MISS at once made a 2x2 block over the
 cmp #$FFFF               ; heads; they ripple along the party now, each older one leaving as the next comes;
 lda #5                   ; 14 apart lost a blind A/B 0/3 as slow)
 bcc ++
 lda #9
++
 clc
 adc t2
 sta t2
+
 iny
 iny
 cpy #16
 bne -
 lda t2
 clc
 adc.l BT_POPW            ; a later beat (Drain's caster heal waits for the orbs to arrive)
 sta pop_t,x
 lda #(PAL_UI << 9) | $3000
 sta pop_pal,x
 lda.l BT_ELFX            ; a weakness hit: warm gold digits (palette 4); resisted: grey digits (palette
 beq ++                   ; 5, battle_obj.py's third palette): onboarding B0
 cmp #1
 bne +
 lda #(4 << 9) | $3000
 sta pop_pal,x
 bra ++
+
 lda #(PAL_DIGIT_GREY << 9) | $3000
 sta pop_pal,x
++
 lda bt_crit              ; a critical hit: gold digits (battle FX palette 4: outline, gold, amber)
 beq +
 lda #(4 << 9) | $3000
 sta pop_pal,x
+
 lda m7_on                ; the Warden's gold face: gold digits melt into it (FX review r11 P2-5); white
 beq +                    ; there (the crit burst / weak flash and sound still mark them)
 lda bt_bflags
 and #$0004
 beq +
 lda #(PAL_UI << 9) | $3000
 sta pop_pal,x
+
 lda bt_heal
 beq +
 lda #(PAL_FX << 9) | $3000
 sta pop_pal,x
+
 plx
 rts

BtDrawPopups:
 .ai16
 ldx #0
@p:
 lda pop_t,x
 bne +
 jmp @next
+
 dec pop_t,x
 cmp #POP_FRAMES + 1      ; still waiting its turn (staggered multi-target numbers)
 bcc +
 jmp @next
+
 pha                      ; a MISS 22+ frames old leaves once a newer MISS is up (the ripple, FX review r20)
 lda pop_val,x
 cmp #$FFFF
 bne @keep
 lda 1,s
 cmp #POP_FRAMES - 16
 bcs @keep
 phy
 ldy #0
-
 lda pop_val,y
 cmp #$FFFF
 bne +
 lda pop_t,y
 cmp 3,s
 bcc +                    ; older (or this one)
 beq +
 cmp #POP_FRAMES + 1
 bcs +                    ; not up yet
 ply
 pla
 jmp @next
+
 iny
 iny
 cpy #16
 bne -
 ply
@keep:
 pla
 ; bounce: offset from a table for the first 16 frames
 eor #$FFFF
 sec
 adc #POP_FRAMES         ; age = POP_FRAMES - t
 cmp #16
 bcc +
 lda #15
+
 phx
 tax
 lda.l PopBounce,x
 plx
 and #$00FF
 sta t1                  ; MISS bounces half as high: a full bounce lifted a lower-row label into the one
 lda pop_val,x           ; above it in its first frames ("MISSMISS", FX review r13 P2-1)
 inc a
 bne +
 lsr t1
+
 lda t1
 eor #$FFFF
 sec
 adc pop_y,x             ; y = pop_y - bounce
 sta t1
 sta t4
 lda pop_val,x
 cmp #$FFFF
 bne @digits
 ; MISS: M I S S
 lda pop_x,x
 sec
 sbc #16
 sta t0
 lda #OBJ_MISS
 jsr @tile
 lda #OBJ_MISS+1
 jsr @tile
 lda #OBJ_MISS+2
 jsr @tile
 lda #OBJ_MISS+2
 jsr @tile
 bra @next
@digits:
 sta t0
 ldy #0
-
 lda #10
 sta t1
 jsl Div16               ; t0 = quotient, t2 = remainder
 lda t2
 pha
 iny
 lda t0
 bne -
 sty t5
 tya
 asl a
 asl a
 sta t6
 lda pop_x,x
 sec
 sbc t6
 sta t0
 lda t4
 sta t1
-
 pla
 clc
 adc #OBJ_DIGIT0
 jsr @tile
 dec t5
 bne -
@next:
 inx
 inx
 cpx #16
 beq +
 jmp @p
+
 rts
; tile A (top) and A+16 (bottom) at (t0, t4); t0 += 8
@tile:
 ora pop_pal,x
 sta t2
 phx
 lda t4
 sta t1
 lda #0
 jsl OamPut
 lda t2
 clc
 adc #16
 sta t2
 lda t4
 clc
 adc #8
 sta t1
 lda #0
 jsl OamPut
 plx
 lda t0
 clc
 adc #8
 sta t0
 rts

MissRowY:                 ; added to b_y, hero slot order Mira, Osk, Pell, Tamsin (PartyPosX 160, 212, 186, 238;
 .dw -18, -18, -12, -12   ; feet 134, 138, 150, 152): rows 93, 97, 115, 117, neighbours in x 18-22 px apart
PopBounce:
 .db 0, 5, 9, 12, 13, 13, 12, 9, 5, 0, 3, 4, 4, 3, 0, 0

; Clear all popups.
BtClearPopups:
 .ai16
 ldx #0
-
 stz pop_t,x
 inx
 inx
 cpx #16
 bne -
 rts

; ---------------------------------------------------------------------------
; effect sprites: fx_kind 1 slash (3 frames), 2 sparkle (4 frames)
; drawn at fx_x/fx_y for fx_n targets while fx_t counts down
; ---------------------------------------------------------------------------
BtDrawFx:
 .ai16
 lda fx_t
 bne +
 rts
+
 dec fx_t
 ; frame index from time
 lda fx_kind
 cmp #1
 bne @spark
 lda #11
 sec
 sbc fx_t
 lsr a
 lsr a
 cmp #3
 bcc +
 lda #2
+
 asl a
 clc
 adc #OBJ_SLASH
 bra @draw
@spark:
 lda fx_t
 lsr a
 lsr a
 and #$0003
 asl a
 clc
 adc #OBJ_SPARK
@draw:
 ora #(PAL_UI << 9) | $3000
 sta t2
 ldx #0
-
 cpx fx_n
 bcs +
 phx
 txa
 asl a
 tax
 lda fx_x,x
 sec
 sbc #8
 sta t0
 lda fx_y,x
 sta t1
 lda #1
 jsl OamPut
 plx
 inx
 bra -
+
 rts

; Start an effect over the current targets (bt_targets / bt_ntargets).
; A = kind. Effect y is the middle of an enemy picture or the member.
BtStartFx:
 .ai16
 sta fx_kind
 lda #12
 sta fx_t
 lda bt_ntargets
 sta fx_n
 ldy #0
-
 cpy bt_ntargets
 bcs +
 tya
 asl a
 tay
 ldx bt_targets,y
 lda b_x,x
 sta fx_x,y
 lda b_y,x
 cpx #SLOT_ENEMY*2
 bcc @party
 pha
 lda b_h,x
 asl a
 asl a                   ; h*8/2
 sta t0
 pla
 clc
 adc t0
 sec
 sbc #8
 bra @sety
@party:
 clc
 adc #4
@sety:
 sta fx_y,y
 tya
 lsr a
 tay
 iny
 bra -
+
 rts

; ---------------------------------------------------------------------------
; enemy palettes: flash (white blink) and death fade
; ---------------------------------------------------------------------------
BtUpdateEnemyPals:
 .ai16
 ldx #SLOT_ENEMY*2
@e:
 lda b_flags,x
 and #BF_PRESENT
 beq @next
 lda b_fade,x
 beq @noflash_fade
 lda b_fdur,x            ; a dissolve waits while an Art's window shape is up
 beq ++                  ; (both would share W1/W2: bt_fx.asm FxWindows)
 lda fx_wk
 beq ++
 jmp @next
++
 dec b_fade,x
 bne +
 jsr BtEraseEnemy        ; the dissolve is over: clear its tiles
 stz b_fdur,x
 bra @next
+
 lda b_fmode,x           ; a boss death script runs its own dissolve
 and #FM_BOSS
 beq +
 jmp @noflash_fade
+
 ; death: white flash (t 32-25), then the picture dissolves line by line from
 ; the feet up (bt_fx.asm FxShredLines, HDMA ch6 windows masking BG1) while a
 ; dust puff rises; the colours stay (it used to darken to black while whole
 ; tile rows vanished from the top, leaving a black strip: review r1)
 lda b_fade,x
 cmp #25
 bcc +
 eor #$FFFF
 sec
 adc #32                 ; 32 - t
 asl a
 asl a
 sta t5
 jsr BtWhitenEnemyPal
 bra @next
+
 cmp #24
 bne +
 lda #24
 sta b_fdur,x
 lda #2                  ; bottom up
 sta b_fmode,x
 jsl FxDust
 lda b_fade,x
 bra ++
+
 ; the fade steps every other frame: lighten on the frames the dissolve only
 ; clears its table (odd bt_frame, bt_fx.asm FxWindows). 15 colours through
 ; BtLighten cost ~80 scanlines, which put every death at 30 fps (FX review r4)
 pha
 lda bt_frame
 lsr a
 pla
 bcs ++
 jmp @next
++
 ; fade the white back to a pale ghost of itself
 lsr a
 clc
 adc #4
 sta t5
 jsr BtWhitenEnemyPal
 bra @next
@noflash_fade:
 lda b_flash,x
 bne +
 jmp @next
+
 dec b_flash,x
 beq @restore
 and #$0004
 beq @restore
 lda b_flash,x           ; the first 2 frames 3/4 of the way to white (bright and
 cmp #6                  ; opaque: the half flash alone read as ghosting, FX
 lda #32                 ; review r4), then the cheap half-to-white flash
 bcc +
 lda #33
+
 sta t5
 lda bt_ntargets           ; several struck at once (Blaze, Hailfall on the Warden arms): 10/32 then 6/32 toward
 cmp #2                   ; white with the hue kept (BtLighten); all four arms 3/4 white read as flat cream
 bcc +                    ; silhouettes (Ch8 art r36, 3/3)
 lda t5
 cmp #33
 lda #6
 bcc ++
 lda #10
++
 sta t5
+
 jsr BtWhitenEnemyPal
 bra @next
@restore:
 stz t5
 jsr BtFadeEnemyPal
@next:
 inx
 inx
 cpx #NB*2
 bne @e
 rts

; Set ptr0 to enemy X's ROM palette; Y = pal_buf offset of its sub-palette.
BtEnemyPalPtr:
 .ai16
 phx
 lda b_gfx,x
 pha
 asl a
 asl a
 asl a
 asl a
 tax
 lda.l EnemyGfxTable+7,x
 sta ptr0
 lda.l EnemyGfxTable+9,x
 and #$00FF
 sta ptr0+2
 pla
 cmp #EGFX_ORLA_SONG     ; Orla sung: the palette of the verses sung so far follows hers
 bne +                   ; (enemy_gfx VERSE_PALS; Ch8 art r15: progress across the Sing turns)
 lda bt_verse
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc ptr0
 sta ptr0
+
 plx
 txa
 lsr a
 sec
 sbc #SLOT_ENEMY-1                   ; palette 1-4
 xba
 lsr a
 lsr a
 lsr a                   ; *32
 tay
 rts

; Enemy X palette darkened by t5 (0 = original) on every component.
BtFadeEnemyPal:
 .ai16
 phx
 jsr BtEnemyPalPtr
 sty t6
 lda t5                  ; 0: the ROM colours as they are (the hit flash's restore
 beq @copy               ; runs every other frame: the maths cost ~16 lines an enemy)
 ldy #2
-
 lda [ptr0],y
 jsr BtDarken
 pha
 tya
 clc
 adc t6
 tax
 pla
 sta pal_buf,x
 iny
 iny
 cpy #32
 bne -
@dirty:
 A8
 lda #1
 sta pal_dirty
 A16
 plx
 rts
@copy:
 ldx t6
 ldy #2
-
 lda [ptr0],y
 sta pal_buf+2,x
 inx
 inx
 iny
 iny
 cpy #32
 bne -
 bra @dirty

; Enemy X palette warmed (t5 nonzero): red x1.5 + 3, blue x3/4, green kept, so the darks and outlines stay dark
; (a lerp toward orange lifted them: the foe read as a translucent orange ghost). The attacker's tell before it
; steps (FX review r15 P1-1: no one could tell which crab acted; white is kept for hits).
BtWarmEnemyPal:
 .ai16
 phx
 lda t5
 sta t2                  ; the tell's step k (1-3)
 jsr BtEnemyPalPtr
 sty t6
 ldy #2                  ; a mostly light, cool picture (8+ of its 15 colours with blue >= 16) glints cool all over:
 lda #0                  ; its darker stripes going gold beside a cyan body read as two palettes (sprite review r13)
 pha
-
 lda [ptr0],y
 and #$4000              ; blue >= 16: a light, cool colour
 beq ++
 lda 1,s
 inc a
 sta 1,s
++
 iny
 iny
 cpy #32
 bne -
 lda 1,s
 cmp #8
 lda #0
 bcc +
 dec a
+
 sta 1,s                 ; $FFFF: cool
 ldy #2
@col:
 lda [ptr0],y
 sta t7
 and #$001F
 sta t4                  ; red
 lda t7
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 and #$001F
 sta t5                  ; green
 lda t7
 xba
 lsr a
 lsr a
 and #$001F
 sta t3                  ; blue
 lda t4
 ora t5
 ora t3
 and #$001C
 bne +
 lda t7                  ; near-black (outlines): kept
 bra @put
+
 lda 1,s
 bne @cool
 lda t4
 ora t5
 ora t3
 and #$0010
 bne @bright
 ; a dark colour (every channel < 16): a warm gold lift; red x1.5 on a dark blue body showed nothing (FX review
 ; r17 P1-1: the Inkling's tell, 3/3)
 lda t5                  ; green + 3k, red + 5k, blue - k/4 of itself (k = the tell's step, 1-3: a glow that
 clc                      ; swells and fades; a flat +14 turned the Drowned Marine into a gold cut-out)
 adc t2
 adc t2
 adc t2
 sta t5
 lda t2
 asl a
 asl a
 adc t2
 adc t4
 sta t4
 lda t3                   ; blue * (4 - k) / 4
 sta t1
 ldx t2
-
 lda t1
 lsr a
 lsr a
 eor #$FFFF
 sec
 adc t3
 sta t3
 dex
 bne -
 bra @pack
@bright:
 ; a light colour on a warm picture: lifted toward white by k/8 (blue k/16), red +k (the r18 gold lean went lime)
 lda t4
 jsr @lift
 lsr a
 clc
 adc t4
 adc t2
 sta t4
 lda t5
 jsr @lift
 lsr a
 clc
 adc t5
 sta t5
 lda t3
 jsr @lift
 lsr a
 lsr a
 clc
 adc t3
 sta t3
 bra @pack
@cool:
 ; a cool picture: a cool glint, blue lifted toward white by k/4 of its distance, green k/8, red k/16 (sprite review
 ; r13 P1-4: the warm lift read as a flat cream/salmon fill on the Frost Hares, a palette bug)
 lda t4
 jsr @lift
 lsr a
 lsr a
 clc
 adc t4
 sta t4
 lda t5
 jsr @lift
 lsr a
 clc
 adc t5
 sta t5
 lda t3
 jsr @lift
 clc
 adc t3
 sta t3
 bra @pack
@lift:                    ; A = (31 - c) * k / 4 (k = t2, 1-3)
 eor #$FFFF
 sec
 adc #31
 sta t0
 ldx t2
 lda #0
-
 clc
 adc t0
 dex
 bne -
 lsr a
 lsr a
 rts
@pack:
 lda t4
 cmp #32
 bcc +
 lda #31
 sta t4
+
 lda t5
 cmp #32
 bcc +
 lda #31
+
 asl a
 asl a
 asl a
 asl a
 asl a
 ora t4
 sta t4
 lda t3
 cmp #32
 bcc +
 lda #31
+
 xba
 asl a
 asl a
 ora t4
@put:
 pha
 tya
 clc
 adc t6
 tax
 pla
 sta pal_buf,x
 iny
 iny
 cpy #32
 beq +
 jmp @col
+
 A8
 lda #1
 sta pal_dirty
 A16
 pla                     ; (the cool flag)
 plx
 rts

; Enemy X's warm tell over 4 frames, back to its colours after (BtEnemyTileLunge, BtEnemyLunge). Keeps X.
BtWarmTell:
 .ai16
 phy
 ldy #0
-
 tyx
 lda.l @ramp,x
 and #$00FF
 sta t5
 ldx bt_cur
 phy                     ; (both palette routines use Y)
 lda t5
 beq +
 jsr BtWarmEnemyPal
 bra ++
+
 jsr BtFadeEnemyPal      ; t5 = 0: its ROM colours
++
 ply
 phy
 jsr BtFrame
 ply
 ldx bt_cur
 iny
 cpy #5
 bne -
 ply
 rts
@ramp:
 .db 2, 3, 3, 2, 0            ; (r18 P1-1: 7 frames made turns slower than r17) a swell (dark foes: BtWarmEnemyPal's lift by step; half way to orange read as a ghost)

; Enemy X palette all colours brightened toward white by t5 (32+: plain white).
BtWhitenEnemyPal:
 .ai16
 phx
 jsr BtEnemyPalPtr
 sty t6
 lda b_gfx,x             ; the first colour to whiten (EnemyFlashFrom, enemy_gfx: the Warden arms keep
 tax                     ; their shared mantle dark, sprite review r9)
 lda.l EnemyFlashFrom,x
 and #$00FF
 asl a
 sta t7
 lda t5
 cmp #33
 bcc @half
 ; the hit's first frames: 3/4 of the way to white per channel (31 - (31-c)/4)
 ldy t7
-
 lda [ptr0],y
 eor #$7FFF
 lsr a
 lsr a
 and #$1CE7
 eor #$7FFF
 pha
 tya
 clc
 adc t6
 tax
 pla
 sta pal_buf,x
 iny
 iny
 cpy #32
 bne -
 bra @dirty
@half:
 cmp #32
 bcc +
 ; the hit flash: half way to white, every channel at once ((c >> 1) + 15
 ; per channel), so the picture keeps its shading (a flat $7FFF fill made a
 ; white silhouette, battle FX review r3) at the cost of a white fill
 ldy t7
-
 lda [ptr0],y
 lsr a
 and #$3DEF
 clc
 adc #$3DEF
 pha
 tya
 clc
 adc t6
 tax
 pla
 sta pal_buf,x
 iny
 iny
 cpy #32
 bne -
 bra @dirty
+
 ldy t7
-
 lda [ptr0],y
 jsr BtLighten
 pha
 tya
 clc
 adc t6
 tax
 pla
 sta pal_buf,x
 iny
 iny
 cpy #32
 bne -
@dirty:
 A8
 lda #1
 sta pal_dirty
 A16
 plx
 rts

; A = BGR555 colour -> each component moved t5/32 of the way to 31 (t5 0-32), in
; proportion, so the hue holds while it whitens (adding t5 to each component
; saturated them at different times: mint and salmon bands, presentation r2).
BtLighten:
 .ai16
 phx
 sta t7
 lda t5
 cmp #33
 bcc +
 lda #32
+
 eor #$FFFF
 sec
 adc #32
 sta t4                  ; 32 - k
 lda t7
 and #$001F
 jsr @ch
 sta t3                  ; red
 lda t7
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 and #$001F
 jsr @ch
 asl a
 asl a
 asl a
 asl a
 asl a
 ora t3
 sta t3                  ; + green
 lda t7
 xba
 lsr a
 lsr a
 and #$001F
 jsr @ch
 xba
 asl a
 asl a
 ora t3                  ; + blue
 plx
 rts
@ch:                     ; c -> 31 - (31 - c) * (32 - k) / 32
 eor #$001F
 A8
 sta $4202
 lda t4
 sta $4203
 A16
 nop
 nop
 nop
 nop
 lda $4216
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 eor #$001F
 rts

; A = BGR555 colour, subtract t5 from each component (floor 0).
BtDarken:
 .ai16
 phx
 sta t7
 and #$001F
 sec
 sbc t5
 bpl +
 lda #0
+
 sta t4
 lda t7
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 and #$001F
 sec
 sbc t5
 bpl +
 lda #0
+
 asl a
 asl a
 asl a
 asl a
 asl a
 ora t4
 sta t4
 lda t7
 xba
 lsr a
 lsr a
 and #$001F
 sec
 sbc t5
 bpl +
 lda #0
+
 xba
 asl a
 asl a
 ora t4
 plx
 rts

; Remove enemy X's picture from BG1.
BtEraseEnemy:
 .ai16
 phx
 lda b_flags,x
 ora #BF_GONE
 sta b_flags,x
 lda b_ty,x
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc b_tx,x
 asl a
 sta t3
 lda b_h,x
 sta t5
 ; only clear entries using this enemy's palette (others may overlap)
 txa
 lsr a
 sec
 sbc #SLOT_ENEMY-1
 xba
 asl a
 asl a
 sta t6                  ; palette bits
@row:
 ldy b_w,x
 phx
 ldx t3
-
 lda.l BT_BG1MAP,x
 and #$1C00
 cmp t6
 bne +
 lda #0
 sta.l BT_BG1MAP,x
+
 inx
 inx
 dey
 bne -
 plx
 lda t3
 clc
 adc #64
 sta t3
 dec t5
 bne @row
 jsr BtQueueBg1
 plx
 rts

; jsl entries for bt_fx.asm
BtEraseEnemyL:
 php
 AI16
 jsr BtEraseEnemy
 plp
 rtl

; Enemy X's palette moved t5/32 of the way to colour t6 (BGR555), per component; colours
; fx_s+26/2 to fx_s+28/2 - 1 only (FxPalTint, its one caller, lerps half a palette a frame).
BtLerpEnemyPalL:
 php
 AI16
 phx
 phy
 jsr BtEnemyPalPtr
 sty t7
 ldy fx_s+26              ; colours fx_s+26/2 .. fx_s+28/2 - 1 (FxPalTint does half a frame)
@c:
 lda [ptr0],y
 sta t4                  ; source colour
 and #$6318              ; a near-black colour (every channel < 8) is never lifted toward a brighter one: the
 bne @lerp               ; shatter's frost turned the Blade Arm's dark plinth into a pale box (Ch8 art r34/r35)
 lda t6
 and #$6318
 beq @lerp
 lda t4
 sta t3
 bra @put
@lerp:
 stz t3                  ; result
 sty t2
 ldx #0                  ; shift 0, 5, 10
-
 jsr @comp
 inx
 inx
 inx
 inx
 inx
 cpx #15
 bne -
@put:
 phy
 tya
 clc
 adc t7
 tax
 lda t3
 sta pal_buf,x
 ply
 iny
 iny
 cpy fx_s+28
 bcc @c
 A8
 lda #1
 sta pal_dirty
 A16
 ply
 plx
 plp
 rtl
; component at shift X: t3 |= (cur + (tgt - cur) * t5 / 32) << X
@comp:
 phx
 lda t4
 jsr @down
 sta t1                  ; cur 0-31
 lda t6
 jsr @down
 sec
 sbc t1                  ; tgt - cur
 php
 bcs +
 eor #$FFFF
 inc a
+
 sta t0
 A8                      ; |tgt - cur| * t5 (hardware multiply: the add loop ran up to 32
 sta WRMPYA              ; times a component, ~45 per colour; Corvane's yield lagged)
 lda t5
 sta WRMPYB
 A16
 nop
 nop
 nop
 lda RDMPYL
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 plp
 bcs +
 eor #$FFFF
 inc a
+
 clc
 adc t1
 and #$001F
 plx
 phx
 cpx #0
 beq +
-
 asl a
 dex
 bne -
+
 ora t3
 sta t3
 plx
 ldy t2                  ; (restore Y: the colour offset)
 rts
@down:                    ; A >> X, & 31
 cpx #0
 beq +
 phx
-
 lsr a
 dex
 bne -
 plx
+
 and #$001F
 rts

; Erase tilemap row A of enemy X (its own palette entries only).
BtEraseEnemyRow:
 .ai16
 cmp b_h,x
 bcc +
 rts
+
 phx
 clc
 adc b_ty,x
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc b_tx,x
 asl a
 sta t3
 txa
 lsr a
 sec
 sbc #SLOT_ENEMY-1
 xba
 asl a
 asl a
 sta t6
 ldy b_w,x
 ldx t3
-
 lda.l BT_BG1MAP,x
 and #$1C00
 cmp t6
 bne +
 lda #0
 sta.l BT_BG1MAP,x
+
 inx
 inx
 dey
 bne -
 jsr BtQueueBg1
 plx
 rts

; Start the death of enemy X: a boss waits for its own sequence (BtActionEnd
; runs it once the action is over); others flash and dissolve.
BtKillEnemy:
 .ai16
 lda b_flags,x
 and #BF_BOSS
 beq +
 lda m7_on               ; the Argus topples in Mode 7 (BtM7Kill) instead
 bne +
 lda #FM_PEND
 sta b_fmode,x
 stz b_flash,x
 rts
+
 lda #32
 sta b_fade,x
 stz b_fmode,x
 stz b_flash,x
 jsr BtM7Kill
 lda #SFX_DISSOLVE
 phx
 ldx #1
 jsl SpcSfx
 plx
 rts

; ---------------------------------------------------------------------------
; status window (rows 19-26, cols 8-30) and command box (cols 1-7): inside the
; TV-safe area (no frame on row 27 or col 31)
; ---------------------------------------------------------------------------
; The status window's frame only (BtInit, screen off): BtDrawStatus fills it once the picture is up.
BtStatusShell:
 .ai16
 phx
 phy
 lda #VRAM_BG3_TILES + (VWF_TILE0 + BTH_TILE) * 8   ; the header and row canvases' tiles blank (screen off): they
 ldx #(BTS_TILE + BTS_W * BTS_H - BTH_TILE) * 16     ; are mapped a frame before their first upload lands
 jsr BtVramFillFF                                    ; ($FF = the canvas blank, as VwfClear fills it)
 lda #8
 sta t0
 lda #BTS_WROW
 sta t1
 lda #23
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 A8
 lda #1
 sta bg3_dirty
 A16
 ply
 plx
 rts

BtDrawStatus:
 .ai16
 phx
 phy
 lda #8
 sta t0
 lda #BTS_WROW
 sta t1
 lda #23
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 ; gold column headers in the VWF (UI review r2 P2-5: the fixed "H P"): two
 ; 2-tile canvases (VWF tiles 216-219) drawn once a battle, mapped every time
 lda.l BTH_VALID
 bne +
 lda #1
 sta.l BTH_VALID
 lda #BTH_TILE
 ldx #StrHdrHP & $FFFF
 ldy #3
 jsr BtHdrCanvas
 lda #BTH_TILE + 2
 ldx #StrHdrLP & $FFFF
 ldy #1                  ; (5 before the LP column moved 5 px left, FX review r11)
 jsr BtHdrCanvas
+
 ldx #((BTS_WROW + 1) * 32 + 19) * 2
 lda #(VWF_TILE0 + BTH_TILE) | TEXT_ATTR | $0800
 sta bg3_buf,x
 inc a
 sta bg3_buf+2,x
 inc a
 ldx #((BTS_WROW + 1) * 32 + 25) * 2
 sta bg3_buf,x
 inc a
 sta bg3_buf+2,x
 A8
 lda #1
 sta bg3_dirty
 A16
 jsr BtStatusCanvas
 ply
 plx
 rts

; Party rows of the status window, all in the variable-width font on one
; canvas (VWF tiles 256-360, only free in battle: bg3_alt moves the BG3 map
; off them): 21x5 tiles over cols 9-29, rows 21-25, a member every 10 px
; (12 px until the TV-safe pass took the window's bottom row). Per row: cursor glyph for the active
; member, name, HP cur/max, LP, ailment icon (VWF codes $80-$83). Rows are
; 12 px apart, so they share tile rows: no per-row palette; the active member
; has the cursor, a fallen one the KO icon. DrawWindow just covered the cells,
; so they are mapped again here. The pen state of other canvases is saved and
; put back; the canvas goes up in three NMIs (105 tiles).
BTS_TILE = 256
BTS_W = 21
BTS_H = 5
BTS_COL = 9
BTS_WROW = 19                ; window rows 19-26 (top edge y = 152, bottom frame row 26)
BTS_ROW = BTS_WROW + 2       ; canvas rows 21-25 (header on row 20)
BTS_PITCH = 10               ; BtsRow and BtsBand assume it
.assert BTS_TILE + BTS_W * BTS_H <= VWF_MAX_TILES, "battle status canvas past the VWF tiles"
BTS_CACHE = $7EA600           ; per slot 16 bytes: id|absent, hp, mhp, lp, icon|active<<15 (menu pool area)
BTS_VALID = $7EA640           ; 0: the canvas must be cleared and every row drawn (BtStatusReset)
BTS_ABSENT = $8000

; Start of a battle: the next BtStatusCanvas draws the whole canvas, the next
; BtCmdCanvas the whole command list.
BtStatusReset:
 .ai16
 lda #0
 sta.l BTS_VALID
 sta.l BTH_VALID
 sta.l BTC_KEY           ; and the command canvas (bt_draw BtCmdCanvas)
 rts

BTH_TILE = 216
BTH_VALID = $7EA646           ; the header canvases hold "HP" / "LP" (BtStatusReset clears)
StrHdrHP: .db "HP", 0
StrHdrLP: .db "LP", 0

; A 2-tile header canvas at VWF tile A: string X (this bank) at pixel Y.
BtHdrCanvas:
 .ai16
 sta vwf_base
 sty vwf_x
 stx ptr0
 lda #^StrHdrHP
 sta ptr0+2
 lda #2
 sta vwf_w
 asl a
 asl a
 asl a
 asl a
 sta vwf_rowoff
 lda #1
 sta vwf_h
 stz vwf_mode
 jsl VwfClear
 stz vwf_y
 jsl VwfPrintStr
 stz vwf_base
 rts

; Redraw only what changed since the last call (a full row when its numbers,
; icon or member changed; only the cursor cell when just the active member
; moved): every glyph costs CPU time with no WaitFrame, and a full redraw (~80
; glyphs) blocked the battle for 3-5 frames per turn (battle FX thread's lag
; measurements). The cache is BTS_CACHE.
BtStatusCanvas:
 .ai16
 lda vwf_lo              ; the main dirty range stays as it was (this canvas has its own)
 pha
 lda vwf_hi
 pha
 ldx #0
-
 lda vwf_x,x
 pha
 inx
 inx
 cpx #vwf_base + 2 - vwf_x
 bne -
 lda #BTS_TILE
 sta vwf_base
 stz vwf_mode
 lda #BTS_W
 sta vwf_w
 lda #BTS_H
 sta vwf_h
 lda #BTS_W*16
 sta vwf_rowoff
 stz bts_changed
 lda.l BTS_VALID
 bne @valid
 jsl VwfClear
 lda #1
 sta.l BTS_VALID
 sta bts_changed
 ldx #0
 lda #$7FFE              ; matches no row (ids are 0-3 or $8000)
-
 sta.l BTS_CACHE,x       ; nothing matches: every row is drawn
 inx
 inx
 cpx #4*16
 bcc -
@valid:
 ; map the canvas cells (DrawWindow just covered them)
 lda #BTS_ROW*32 + BTS_COL
 asl a
 tax
 lda #(VWF_TILE0 + BTS_TILE) | TEXT_ATTR
 sta t4
 lda #BTS_H
 sta t6
@mr:
 phx
 ldy #BTS_W
 lda t4
-
 sta bg3_buf,x
 inc a
 inx
 inx
 dey
 bne -
 sta t4
 plx
 txa
 clc
 adc #64
 tax
 dec t6
 bne @mr
 ldx #0
@m:
 phx
 jsr BtsRow
 plx
 inx
 inx
 cpx #NB_PARTY*2
 bcc @m
 A8
 lda #1
 sta bg3_dirty
 A16
 ldx #vwf_base - vwf_x
-
 pla
 sta vwf_x,x
 dex
 dex
 bpl -
 pla
 sta vwf_hi
 pla
 sta vwf_lo
 ; the canvas goes up through the second range (VwfNmiUpload), so a status
 ; redraw never holds up VwfSync for the message or list canvases: taps that
 ; landed while those waited on it were lost
 lda bts_changed
 beq +
 lda #BTS_TILE
 sta vwf_lo2
 lda #BTS_TILE + BTS_W * BTS_H - 1
 sta vwf_hi2
+
 rts

; Party slot X (*2): compare with its cache entry and redraw what changed.
BtsRow:
 .ai16
 txa
 asl a
 asl a
 asl a
 sta bts_coff            ; cache offset: slot * 16
 txa                     ; y of the band: slot * 10 (X = slot * 2)
 sta t5
 asl a
 asl a
 clc
 adc t5
 sta bts_y
 ; current values -> bts_new (6 words)
 lda b_flags,x
 and #BF_PRESENT
 bne +
 lda #BTS_ABSENT
 bra ++
+
 lda b_id,x
 and #$00FF
++
 sta bts_new
 lda b_hp,x
 sta bts_new+2
 lda b_mhp,x
 sta bts_new+4
 lda b_lp,x
 sta bts_new+6
 jsr BtsIcon
 cpx bt_active
 bne +
 ora #$8000              ; the active member: the cursor
+
 sta bts_new+8
 ; which words differ
 ldx bts_coff
 ldy #0
 stz bts_diff
-
 lda.l BTS_CACHE,x
 eor bts_new,y
 beq +
 cpy #8
 bne ++
 cmp #$8000
 bne ++
 lda #1                  ; only the cursor
 tsb bts_diff
 bra +
++
 lda #2                  ; the row
 tsb bts_diff
+
 inx
 inx
 iny
 iny
 cpy #10
 bcc -
 lda bts_diff
 bne +
 rts
+
 ; store the new values
 ldx bts_coff
 ldy #0
-
 lda bts_new,y
 sta.l BTS_CACHE,x
 inx
 inx
 iny
 iny
 cpy #10
 bcc -
 lda #1
 sta bts_changed
 lda bts_diff
 and #2
 bne @row
 ; cursor cell only (x 0-7)
 lda bts_y
 ldx #0
 ldy #0
 jsr BtsBand
 jmp BtsCursor
@row:
 lda bts_y
 ldx #0
 ldy #BTS_W - 1
 jsr BtsBand
 lda bts_new
 bmi @done               ; slot empty: just cleared
 jsr BtsCursor
 lda bts_y
 inc a
 sta vwf_y
 lda #9
 sta vwf_x
 lda bts_new
 jsr BtCharNamePtr
 jsl VwfPrintStr
 lda bts_new+2
 ldx #88
 jsl VwfPrintNum
 lda #88                 ; flush with the HP (UI r4 P3-12: 3 px before the slash, 1 after)
 sta vwf_x
 lda #'/'
 jsl VwfPutChar
 lda vwf_x               ; max HP left-aligned against the slash (UI review r3 P3:
 ora #$8000              ; "171/ 279" when the max had fewer digits than the field)
 tax
 lda bts_new+4
 jsl VwfPrintNum
 lda bts_new+6
 ldx #140                ; LP right edge: 8 px clear of the tags (r11 P1-1: a tag tight against the LP
                         ; number read as a stray tile), the tags 3 px clear of the frame (battle FX r9)
 jsl VwfPrintNum
 lda bts_new+8
 and #$00FF
 beq @done
 ldx #148
 stx vwf_x
 jsl VwfPutChar
 lda bts_new+8
 xba
 and #$0007
 beq @done
 clc
 adc #$7F
 ldx #157
 stx vwf_x
 jsl VwfPutChar
@done:
 rts

; The cursor glyph on the row at bts_y when bts_new+8 has the active bit.
BtsCursor:
 .ai16
 lda bts_new+8
 bpl +
 lda bts_y
 inc a
 sta vwf_y
 lda #1
 sta vwf_x
 lda #$7F
 jsl VwfPutChar
+
 rts

; Ailment icons of party slot X: A = first icon code ($80-$85) | second << 8, where the
; second is stored as code - $7F (1-6, so bit 15 stays free for the cursor flag); 0 = none.
; Order: KO, swallowed, sleep, poison, blind, silence; at most two are shown
; (UI review r2 P2-3: Blind/Silence had no icon and only one ailment showed).
BtsIcon:
 .ai16
 lda b_flags,x
 and #BF_ALIVE
 bne +
 lda #$83
 rts
+
 stz t0                  ; first icon code, 0 = none yet
 phx
 phy
 txy                     ; Y = slot, X = table index (tables are in this bank: long reads)
 ldx #0
@lp:
 lda b_status,y
 and.l BtsIconBits,x
 beq @nx
 lda t0
 bne @second
 lda.l BtsIconCode,x
 sta t0
 bra @nx
@second:
 lda.l BtsIconCode,x
 sec
 sbc #$7F
 xba
 ora t0
 bra @out
@nx:
 inx
 inx
 cpx #10
 bcc @lp
 lda t0
@out:
 ply
 plx
 rts
; a small ellipse (x 0-12, y 0-4) for the blind stars, 16 steps
BlindOrbitX: .db 12, 12, 11, 9, 6, 3, 1, 0, 0, 0, 1, 3, 6, 9, 11, 12
BlindOrbitY: .db 2, 3, 4, 4, 4, 4, 4, 3, 2, 1, 0, 0, 0, 0, 0, 1
BtsIconBits: .dw ST_SWALLOW, ST_SLEEP, ST_POISON, ST_BLIND, ST_SILENCE
BtsIconCode: .dw $82, $81, $80, $84, $85

; Clear (window background) the BTS_PITCH pixel rows from canvas y A, tile columns X..Y.
BtsBand:
 .ai16
 sta t0                  ; y
 stx t1                  ; first column
 sty t2                  ; last column
 lda #BTS_PITCH
 sta t3                  ; rows left
@y:
 lda t0
 cmp #BTS_H * 8
 bcs @done
 lsr a
 lsr a
 lsr a
 asl a
 tax
 lda.l BtsRowTile,x      ; tile row * BTS_W
 clc
 adc t1
 adc #BTS_TILE
 asl a
 asl a
 asl a
 asl a
 sta t6
 lda t0
 and #7
 asl a
 clc
 adc t6
 tax                     ; vwf_buf offset of (first column, y)
 ldy t1
 lda #$FFFF
-
 sta.l vwf_buf,x
 pha
 txa
 clc
 adc #16
 tax
 pla
 cpy t2
 iny
 bcc -
 inc t0
 dec t3
 bne @y
@done:
 rts

BtsRowTile:
 .dw 0, BTS_W, BTS_W*2, BTS_W*3, BTS_W*4, BTS_W*5

; ptr0 = name of character A.
BtCharNamePtr:
 .ai16
 and #$0003
 asl a
 asl a
 asl a
 clc
 adc #CharNames & $FFFF
 sta ptr0
 lda #^CharNames
 sta ptr0+2
 rts

CharNames:
 .db "Mira", 0, 0, 0, 0
 .db "Osk", 0, 0, 0, 0, 0
 .db "Pell", 0, 0, 0, 0
 .db "Tamsin", 0, 0

; Outside command input the command box stays as an empty window (UI review r2
; P2-4 / r3: clearing it showed the backdrop's floor rows under the band, a hole
; beside the status window). BtCmdCanvas remaps its cells when the list comes back.
BtHideCommandBox:
 .ai16
 lda #1
 sta t0
 lda #BTS_WROW
 sta t1
 lda #7
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 lda pad_held             ; L held (auto battle): the box says so (FX review r16 P2-4)
 and #PAD_L
 beq +
 jsr BtAutoTag
+
 rts

; "Auto" in the command box, on the command canvas (BTC_KEY = StrAutoTag, so the menu redraws in full after).
BtAutoTag:
 .ai16
 lda bt_rule
 and #RULE_SING
 bne +
 lda #1
 sta.l AUTO_TAG
 lda #$FFFF
 jsr BtCmdCanvas
 lda #0
 sta.l AUTO_TAG
+
 rts
StrAutoTag: .db $0A, $0A, "Auto", 0

BtDrawCommandBox:
 .ai16
 lda #1                  ; cols 1-7, rows 19-26 (TV-safe)
 sta t0
 lda #BTS_WROW
 sta t1
 lda #7
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 rts

; Draw the command list in the command box (no cursor yet).
BtDrawCommands:
 .ai16
 jsr BtDrawCommandBox
 lda #$FFFF
 jmp BtCmdCanvas

; Command list in the variable-width font on its own canvas (tiles 168-197,
; 5x6 over cols 2-6, rows 20-25, so the message bar keeps its canvas): 9-px rows,
; cursor glyph ($7F) at row A ($FFFF = none).
BTCMD_TILE = 168
BTCMD_W = 5
BTCMD_H = 6
BTCMD_PITCH = 9              ; BtCmdGlyph assumes it
BTC_KEY = $7EA642             ; text drawn in the command canvas (string address; 0 = canvas not valid)
BtCmdCanvas:
 .ai16
 phx
 phy
 pha
 jsr BtCmdText
 lda ptr0
 cmp.l BTC_KEY
 bne @full
 ; the list is already in the canvas (only the cursor column ever changes):
 ; map the cells again and move the cursor, no clear, no VwfSync, no glyphs
 lda #(BTS_WROW + 1) * 32 + 2
 asl a
 tax
 lda #(VWF_TILE0 + BTCMD_TILE) | TEXT_ATTR
 sta t4
 lda #BTCMD_H
 sta t6
@mr:
 phx
 ldy #BTCMD_W
 lda t4
-
 sta bg3_buf,x
 inc a
 inx
 inx
 dey
 bne -
 sta t4
 plx
 txa
 clc
 adc #64
 tax
 dec t6
 bne @mr
 A8
 lda #1
 sta bg3_dirty
 A16
 pla
 jsr BtCmdCursorMove
 ply
 plx
 rts
@full:
 sta.l BTC_KEY
 pla
 sta bt_ccur
 lda #BTCMD_TILE
 sta vwf_base
 lda #2
 sta t0
 lda #BTS_WROW + 1
 sta t1
 lda #BTCMD_W
 sta t2
 lda #BTCMD_H
 sta t3
 lda #TEXT_ATTR
 jsl VwfOpen
 lda #10
 sta vwf_x0
 sta vwf_x
 lda #2
 sta vwf_y
 lda #BTCMD_PITCH
 sta vwf_pitch
 jsr BtCmdText
 jsl VwfPrintStr
 lda bt_ccur
 jsr BtCmdGlyph
 stz vwf_base
 ply
 plx
 rts

; ptr0 = the command list for this battle (the Warden's song: Mira's only command).
BtCmdText:
 .ai16
 lda.l AUTO_TAG
 beq +
 LPTR StrAutoTag, ptr0
 rts
+
 LPTR StrCommands, ptr0
 lda bt_rule
 and #RULE_SING
 beq +
 LPTR StrSingCmd, ptr0
+
 rts

; Move the command cursor to row A ($FFFF none). Only the cursor column (tile
; column 0, x 0-7: the names start at x 10) is cleared and redrawn: one glyph
; and 6 tiles to upload, so no input is lost and no frame is skipped.
BtCmdCursorTo:
 .ai16
 phx
 phy
 jsr BtCmdCursorMove
 ply
 plx
 rts

BtCmdCursorMove:
 .ai16
 cmp bt_ccur
 bne +
 rts
+
 sta bt_ccur
 ; clear column 0 of the BTCMD_H tile rows
 ldx #BTCMD_TILE * 16
 ldy #BTCMD_H
-
 phy
 ldy #8
 lda #$FFFF
--
 sta.l vwf_buf,x
 inx
 inx
 dey
 bne --
 txa
 clc
 adc #(BTCMD_W - 1) * 16 ; to column 0 of the next row
 tax
 ply
 dey
 bne -
 ; dirty range: column 0 of each row (merged with what is pending)
 lda vwf_hi
 cmp vwf_lo
 bcs +
 lda #BTCMD_TILE
 sta vwf_lo
 lda #BTCMD_TILE + BTCMD_W * (BTCMD_H - 1)
 sta vwf_hi
 bra ++
+
 lda #BTCMD_TILE
 cmp vwf_lo
 bcs +
 sta vwf_lo
+
 lda #BTCMD_TILE + BTCMD_W * (BTCMD_H - 1)
 cmp vwf_hi
 bcc ++
 sta vwf_hi
++
 lda #BTCMD_TILE
 sta vwf_base
 lda #BTCMD_W
 sta vwf_w
 lda #BTCMD_H
 sta vwf_h
 lda bt_ccur
 jsr BtCmdGlyph
 stz vwf_base
 rts

; The cursor glyph at command row A ($FFFF: none) in the command canvas (vwf_base set).
BtCmdGlyph:
 .ai16
 cmp #$FFFF
 beq +
 sta t0
 asl a
 asl a
 asl a
 clc
 adc t0                  ; row * 9
 adc #2
 sta vwf_y
 lda #2
 sta vwf_x
 lda #$7F
 jsl VwfPutChar
+
 rts

StrCommands: .db "Fight", $0A, "Arts", $0A, "Item", $0A, "Guard", $0A, "Run", 0
StrSingCmd:  .db "Sing", 0

; ---------------------------------------------------------------------------
; message line (top window cols 1-30, rows 1-4)
; ---------------------------------------------------------------------------
MsgClear:
 .ai16
 stz bt_msg_len
 stz bt_msg
 rts

; append zero-terminated [ptr0]
MsgStr:
 .ai16
 phx
 phy
 ldx bt_msg_len
 ldy #0
 A8
-
 lda [ptr0],y
 beq +
 sta bt_msg,x
 inx
 iny
 cpx #60
 bcc -
+
 stz bt_msg,x
 A16
 stx bt_msg_len
 ply
 plx
 rts

; append the name of battler A (slot*2)
MsgName:
 .ai16
 phx
 tax
 cpx #SLOT_ENEMY*2
 bcs @enemy
 lda b_id,x
 jsr BtCharNamePtr
 jsr MsgStr
 plx
 rts
@enemy:
 lda b_id,x
 asl a
 asl a
 asl a
 asl a
 clc
 adc #EnemyNames & $FFFF
 sta ptr0
 lda #^EnemyNames
 sta ptr0+2
 jsr MsgStr
 plx
 rts

MsgItemName:
 .ai16
 and #$00FF
 asl a
 asl a
 asl a
 asl a
 clc
 adc #ItemNames & $FFFF
 sta ptr0
 lda #^ItemNames
 sta ptr0+2
 jmp MsgStr

MsgArtName:
 .ai16
 and #$00FF
 asl a
 asl a
 asl a
 asl a
 clc
 adc #ArtNames & $FFFF
 sta ptr0
 lda #^ArtNames
 sta ptr0+2
 jmp MsgStr

; append decimal A
MsgNum:
 .ai16
 phx
 phy
 sta t0
 ldy #0
-
 lda #10
 sta t1
 jsl Div16
 lda t2
 clc
 adc #'0'
 pha
 iny
 lda t0
 bne -
 ldx bt_msg_len
-
 pla
 A8
 sta bt_msg,x
 A16
 inx
 dey
 bne -
 A8
 stz bt_msg,x
 A16
 stx bt_msg_len
 ply
 plx
 rts

; Show the message buffer in the top window.
MsgShow:
 .ai16
 phx
 phy
 lda #0                   ; the box is (still) up: no deferred close
 sta.l BT_CAPHIDE
 ; the text first, uploaded, then the window and the canvas map in one go: drawn
 ; the other way round the box sat empty for 2-4 frames (FX review r4)
 ; (no wait for a pending map upload: that frame showed the old caption cleared, a 1-2 frame gap between
 ; the target and the action captions, FX review r8 P2-1). No VwfSync either: the caption's 56 tiles are
 ; the battle list's first rows (both at vwf_base 0), so a canvas sent before its map showed the caption
 ; cut into the still-mapped list (FX review r10 P1-1). The NMI sends map + 56 tiles in one go.
 jsr @canvas
 lda #TEXT_ATTR
 jsl VwfPrep
 LPTR bt_msg, ptr0
 lda #$7E
 sta ptr0+2
 jsl VwfStrWidth
 eor #$FFFF
 sec
 adc #224                ; canvas width - text width
 bpl +
 lda #0                  ; too wide: start at the left edge (the canvas clips) rather than off the canvas
+
 lsr a
 sta vwf_x
 lda #4
 sta vwf_y
 jsl VwfPrintStr
 lda #1                  ; window cols 1-30, rows 1-4: inside the TV-safe area
 sta t0
 sta t1
 lda #30
 sta t2
 lda #4
 sta t3
 jsl DrawWindow
 jsr @canvas
 lda #TEXT_ATTR
 jsl VwfMap
 lda #1                  ; only now does a Mode 7 battle give lines 8-39 to the window (bt_mode7 BtM7Tick):
 sta m7_top              ; set before the fill, the band showed black for 2-4 frames (FX review r6 P1-1)
 ply
 plx
 rts
@canvas:                 ; variable-width text on a canvas over the interior, centred
 lda #2
 sta t0
 sta t1
 lda #28
 sta t2
 lda #2
 sta t3
 rts

; A page of story in battle (the Warden's song, a boss's last line): [ptr0] in
; a window over the status and command boxes (rows 19-26), up to two lines
; ($0A between them), held until A is pressed (at least 20 frames); then the
; status window and the (empty) command box are drawn again. Sprite review r3
; P1-4: the old 6-row box over the top hid Orla's head and clock face, the
; tallest picture in the game, on every page of the song.
BtSay:
 .ai16
 jsr BtCapFlush
 phx
 phy
 lda ptr0
 pha
 lda ptr0+2
 pha
 ; the page filled unseen, then box and text in one map upload (an empty box sat between verses for a
 ; few frames: FX review r6 P2-5)
 jsr @canvas
 lda #TEXT_ATTR
 jsl VwfPrep
 lda #8
 sta vwf_x0
 sta vwf_x
 lda #4
 sta vwf_y
 lda #13
 sta vwf_pitch
 lda.l SAY_TALL           ; the Look page: four lines (name, found, two observed) at an 11 px pitch
 beq +
 lda #3
 sta vwf_y
 lda #11
 sta vwf_pitch
+
 pla
 sta ptr0+2
 pla
 sta ptr0
 jsl VwfPrintStr
 jsl VwfSync
 lda #1
 sta t0
 lda #BTS_WROW
 sta t1
 lda #30
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 jsr @canvas
 lda #TEXT_ATTR
 jsl VwfMap
 lda #20
 jsr BtWait
-
 jsr BtFrame
 lda pad_pressed
 bit #PAD_A | PAD_B
 beq -
 jsr BtSfxCursor
 lda #1
 sta t0
 lda #BTS_WROW
 sta t1
 lda #30
 sta t2
 lda #8
 sta t3
 jsl Bg3ClearRect
 jsr BtDrawStatus
 jsr BtHideCommandBox
 ply
 plx
 rts
@canvas:
 lda #2
 sta t0
 lda #28
 sta t2
 lda.l SAY_TALL
 bne +
 lda #BTS_WROW + 2
 sta t1
 lda #4
 sta t3
 rts
+
 lda #BTS_WROW + 1        ; 6 rows: 168 tiles, still under the command canvas (168-)
 sta t1
 lda #6
 sta t3
 rts

; A caption whose close BtActionEnd deferred closes now (a hero's turn, a boss exit, the battle's end).
BtCapFlush:
 .ai16
 lda.l BT_CAPHIDE
 beq +
 jsr MsgHide
+
 rts

MsgHide:
 .ai16
 phx
 phy
 lda #0
 sta.l BT_CAPHIDE
 stz m7_top
 lda #1
 sta t0
 sta t1
 lda #30
 sta t2
 lda #4
 sta t3
 jsl Bg3ClearRect
 ply
 plx
 rts
