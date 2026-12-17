; ---------------------------------------------------------------------------
; Cutscene staging (script op `stage`, bank $86). docs/ARCHITECTURE.md
; "Cutscene staging" has the overview; scriptc compiles these sub-ops from
; their own command names (tools/scriptc.py STAGE).
;
;  0 party MEMBER SLOT X Y DIR  a party member as an actor (only if in the party);
;                               X = 255: on the player's tile
;  1 emote ACTOR KIND FRAMES    a bubble over an actor (non-blocking, 2 at once)
;  2 pose ACTOR KIND            hold a pose frame (PoseFrame, portraits thread);
;                               KIND 255 = back to walking frames. move/face clear it
;  3 pan X Y SPEED              camera glides to centre map cell (X,Y) and stays;
;                               X = 255: back to the player, then follows again
;  4 fadewhite FRAMES           fade everything to white (fixed colour add)
;  5 whitein FRAMES             back from white to the map's own light
;  6 lightbeam X Y SPEED        a lighthouse beam turning from map cell (X,Y) (colour
;                               window wedge, HDMA ch1); X = 255: off; X = 254: from Y rows
;                               straight above the player (SPEED 0: a searchlight standing on them)
;  7 vista ID                   the Mode 7 sea seen from above (the relighting pull-back):
;                               0 skerry 1 gale 2 mire 3 lantern 4 rime 5 five (finale)
;  8 tint KIND                  0 off, 1 sepia memory (half add of a warm grey), 2 night blue
;  9 boxtop ON                  the dialogue box at the top (1) or the bottom (0); a script's
;                               end puts it back at the bottom
; 10 ring X Y AMP               a bell's shock ring from map cell (X,Y): a band of per-line
;                               BG1/BG2 H-scroll ripple running out from the bell's line up and
;                               down the screen, AMP px at first, and a white pulse (blocks ~1 s)
;
; The beam wedge (StageBuild, from WaitFrame while st_lb_on): two edge rays
; from the origin at angle +- STAGE_HALF, walked line by line outward (16 *
; cot per line, RelCot), saturated off screen. A line one edge reaches but not
; the other (the wedge crosses the horizontal) runs to the screen edge on the
; side the beam points. Table layout = beam.asm's (BEAM_TBL, two runs of 112).
; ---------------------------------------------------------------------------
STAGE_HALF  = 4              ; half the beam's angle (256ths of a turn)
STAGE_SAT   = 16384          ; edge x saturation (1/16 px)
BUBBLE_TILE = 100            ; field OBJ tiles 100-103 / 116-119: the two bubble slots (storm uses 96-97)
LB_R = 12                    ; colour added inside the field beam (warm white)
LB_G = 11
LB_B = 7
LB_FULL_R = 24               ; a still beam (`lightbeam X Y north`...): the whole lamp opened, twice as bright
LB_FULL_G = 22
LB_FULL_B = 14

StageOp:                     ; A = sub-op (from OpStage, bank $81)
 php
 AI16
 cmp #STAGE_NOPS
 bcs @bad
 asl a
 tax
 jsr (StageOps,x)
 plp
 clc
 rtl
@bad:
 plp
 clc
 rtl

StageOps:
 .dw StParty, StEmote, StPose, StPan, StFadeWhite, StWhiteIn, StLightBeam, StVista
 .dw StTint, StBoxTop, StRing, StSky, StCalm
 .dw StGlow, StSwell, StLetterbox, StAurora, StMemory, StChart   ; 13-18: hwfx.asm
 .dw StWalk, StWalkWait                                     ; 19-20: parallel walks
 .dw StAutoFace                                             ; 21
 .dw StStandoff                                             ; 22
 .dw StNudge                                                ; 23
 .dw StNudgeX                                               ; 24
StageOpsEnd:
STAGE_NOPS = (StageOpsEnd - StageOps) / 2

; ---------------------------------------------------------------------------
StParty:
 .ai16
 jsl ScrFetchL
 sta st_t0               ; member
 jsl ScrFetchL
 sta st_t1               ; slot
 jsl ScrFetchL
 sta st_t2               ; x
 jsl ScrFetchL
 sta st_t3               ; y
 jsl ScrFetchL
 sta st_t4               ; dir
 lda st_t0
 jsl PartyHas
 bcs +
 rts                     ; not in the party: no actor
+
 lda st_t2
 cmp #255
 bne +
 lda actor_tx
 sta st_t2
 lda actor_ty
 sta st_t3
+
 lda st_t2
 cmp #254                ; rel: st_t3 = (dx + 8) | (dy + 8) << 4 from the player's cell
 bne +
 lda st_t3
 and #$000F
 sec
 sbc #8
 clc
 adc actor_tx
 sta st_t2
 lda st_t3
 lsr a
 lsr a
 lsr a
 lsr a
 and #$000F
 sec
 sbc #8
 clc
 adc actor_ty
 sta st_t3
+
 lda st_t1
 bne +
 lda st_t0               ; slot 0: the member's last cast slot if that sprite is still up,
 asl a
 tax
 lda cast_slot,x
 beq ++
 tax
 lda actor_flags,x
 and #AF_ACTIVE
 beq ++
 txa
 lsr a
 sta st_t1
 bra +
++
 jsl StFreeSlotL         ; else the highest idle slot
 txa
 lsr a
 sta st_t1
+
 lda st_t0
 asl a
 tax
 lda st_t1
 asl a
 sta cast_slot,x         ; script actor $E0+member finds it
 lda st_t2
 cmp #253
 bne @placed
 jsr StNear              ; near: the first free cell around the player
 bcc @placed
 lda actor_tx            ; boxed in: on her cell
 sta st_t2
 lda actor_ty
 sta st_t3
@placed:
 lda st_t4
 cmp #4
 bcc +
 jsr StFacePlayer        ; dir 4: face the player
+
 lda st_t2
 sta t0
 lda st_t3
 sta t1
 lda st_t4
 sta t2
 ldx st_t0
 lda.l PartyFieldSprite,x
 and #$00FF
 pha
 lda st_t1
 asl a
 tax
 pla
 jsl ActorSpawn
 rts

; ---------------------------------------------------------------------------
StEmote:
 .ai16
 jsl ScrActorL
 sta st_t0               ; actor * 2
 jsl ScrFetchL
 sta st_t1               ; kind
 jsl ScrFetchL
 sta st_t2               ; frames
 ; slot: the one already on this actor, else a free one, else slot 0
 ldx #0
 lda bub_t
 beq @use
 lda bub_act
 cmp st_t0
 beq @use
 ldx #2
 lda bub_t+2
 beq @use
 lda bub_act+2
 cmp st_t0
 beq @use
 ldx #0
@use:
 lda st_t0
 sta bub_act,x
 lda st_t1
 sta bub_kind,x
 lda st_t2
 sta bub_t,x
 stz bub_age,x
 ; upload the bubble's two tile rows into the slot's tiles
 lda st_t1
 xba
 lsr a                   ; kind * 128
 clc
 adc #BubbleChr & $FFFF
 sta st_t3
 txa
 clc
 adc #BUBBLE_TILE        ; slot 0: tile 100, slot 1: tile 102
 asl a
 asl a
 asl a
 asl a
 clc
 adc #VRAM_OBJ_TILES
 sta st_t4
 sta dmaq_arg_vaddr
 lda st_t3
 sta dmaq_arg_src
 lda #64
 sta dmaq_arg_len
 A8
 lda #^BubbleChr
 sta dmaq_arg_src+2
 A16
 jsl DmaQueueVram
 lda st_t4
 clc
 adc #16 * 16
 sta dmaq_arg_vaddr
 lda st_t3
 clc
 adc #64
 sta dmaq_arg_src
 lda #64
 sta dmaq_arg_len
 A8
 lda #^BubbleChr
 sta dmaq_arg_src+2
 A16
 jsl DmaQueueVram
 lda #SFX_CURSOR
 ldx #0
 jsl SpcSfx
 rts

; Each field/script frame, before the actors (bubbles in front of them in OAM).
StageDraw:
 php
 AI16
 lda st_sky
 beq +
 jsr StSkyDraw
+
 ldx #0
 jsr @one
 ldx #2
 jsr @one
 plp
 rtl
@one:
 lda bub_t,x
 bne +
 rts
+
 dec bub_t,x
 inc bub_age,x
 phx
 lda bub_act,x
 tay                     ; actor * 2
 lda actor_flags,y
 and #AF_VISIBLE
 beq @skip
 lda actor_x,y
 sec
 sbc cam_x
 clc
 adc #5
 cmp #240
 bcs @skip
 sta t0
 lda actor_y,y
 sec
 sbc cam_y
 sec
 sbc #26
 sta t1
 lda bub_age,x            ; pop: rises 4 px into place over its first frames
 cmp #5
 bcs +
 eor #$FFFF
 clc
 adc #5
 clc
 adc t1
 sta t1
+
 lda t1
 cmp #224
 bcs @skip
 lda actor_pal,y
 and #$0E00              ; the actor's palette
 ora #$3000              ; priority 3
 sta t2
 txa
 clc
 adc #BUBBLE_TILE
 ora t2
 sta t2
 lda #1
 jsl OamPut
@skip:
 plx
 rts

; X = actor * 2 of the highest inactive slot (15 if every slot is busy).
StFreeSlotL:
 php
 AI16
 ldx #2                  ; first an idle slot among 1-9 (map NPCs fill from 1; scripts spawn 10+)
-
 lda actor_flags,x
 and #AF_ACTIVE
 beq @low
 inx
 inx
 cpx #10 * 2
 bcc -
 ldx #(NUM_ACTORS - 1) * 2   ; else the highest idle slot
-
 lda actor_flags,x
 and #AF_ACTIVE
 beq +
 dex
 dex
 bne -
 ldx #(NUM_ACTORS - 1) * 2
+
 plp
 rtl
@low:
 plp
 rtl

; party ... near: st_t2/st_t3 = a free cell around the player. Carry set if none is.
; Pass 1 (NearGap) wants a cell with no other visible actor on it or on any of its 8 neighbours, so a cast
; member stands a clear tile from everyone (review r8: adjacent casts read as a clump). Pass 2 (NearCells)
; takes the first free cell, touching or not.
StNear:
 .ai16
 ldx #0
@try1:
 lda.l NearGap,x
 cmp #$8080
 beq @pass2
 phx
 jsr StNearCell
 bcs @no1
 jsr StNearClear
 bcs @no1
 plx
 clc
 rts
@no1:
 plx
 inx
 inx
 bra @try1
@pass2:
 ldx #0
@try:
 lda.l NearCells,x
 cmp #$8080
 beq @none
 phx
 jsr StNearCell
 plx
 bcc @ok
 inx
 inx
 bra @try
@ok:
 clc
 rts
@none:
 sec
 rts

; A = (dy << 8 | dx) signed bytes: st_t2/st_t3 = the player's cell + (dx, dy); carry set if TileBlocked
; (walls, solid tiles, actors; the cast slot itself doesn't count).
StNearCell:
 .ai16
 pha
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00              ; signed byte
+
 clc
 adc actor_tx
 sta st_t2
 sta t0
 pla
 xba
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc actor_ty
 sta st_t3
 sta t1
 lda st_t1
 asl a
 tax
 jsl TileBlocked
 rts

; carry set if a visible actor other than the cast slot stands within one cell of (st_t2, st_t3).
StNearClear:
 .ai16
 ldx #0
@a:
 txa
 lsr a
 cmp st_t1
 beq @next
 lda actor_flags,x
 and #AF_ACTIVE | AF_VISIBLE
 cmp #AF_ACTIVE | AF_VISIBLE
 bne @next
 lda actor_tx,x
 sec
 sbc st_t2
 inc a
 cmp #3
 bcs @next               ; |dx| > 1
 lda actor_ty,x
 sec
 sbc st_t3
 inc a
 cmp #3
 bcs @next
 sec
 rts
@next:
 inx
 inx
 cpx #NUM_ACTORS*2
 bne @a
 clc
 rts

; a tile clear of the player: either side, a row back either side, straight behind, then further out
NearGap:
 .db $FE, 0,  2, 0,  $FE, 1,  2, 1,  0, 2,  $FF, 2,  1, 2,  $FE, $FF,  2, $FF,  $FD, 1,  3, 1,  $FE, 2,  2, 2
 .db $FD, 0,  3, 0
 .dw $8080

; beside the player first, then further out (dx, dy as signed bytes). Never a tile straight above or below her:
; a 24 px sprite a row off draws over the other's head (chain lint, cutscene review r14: "Mira on Osk's head").
NearCells:
 .db $FF, 0,  1, 0,  $FF, 1,  1, 1,  $FE, 0,  2, 0,  0, 2,  $FF, $FF,  1, $FF,  $FE, 1,  2, 1,  $FE, $FF
 .db 2, $FF,  $FD, 0,  3, 0,  0, $FE
 .dw $8080

; st_t4 = the direction from (st_t2, st_t3) toward the player (0 down 1 up 2 left 3 right).
StFacePlayer:
 .ai16
 lda actor_tx
 sec
 sbc st_t2
 sta st_t5               ; dx
 lda actor_ty
 sec
 sbc st_t3               ; dy
 sta st_t6
 ; the larger axis wins; ties go to the side (people stand side by side)
 lda st_t5
 bpl +
 eor #$FFFF
 inc a
+
 sta st_t4
 lda st_t6
 bpl +
 eor #$FFFF
 inc a
+
 cmp st_t4
 bcc @side
 beq @side
 lda st_t6
 bmi +
 stz st_t4               ; player below: down
 rts
+
 lda #1
 sta st_t4
 rts
@side:
 lda st_t5
 bmi +
 lda #3
 sta st_t4
 rts
+
 lda #2
 sta st_t4
 rts

; ---------------------------------------------------------------------------
StPose:
 .ai16
 jsl ScrActorL
 sta st_t0
 jsl ScrFetchL
 ldx st_t0
 cmp #255
 beq @clear
 sta st_t1
 lda actor_gfx,x
 asl a
 asl a
 asl a
 clc
 adc st_t1
 tax
 lda.l PoseFrame,x
 and #$00FF
 cmp #$00FF
 beq @clear              ; no such pose on this sheet: stand
 sta st_t3
 lda st_t1               ; kneel (pose 0) has its own up and side frames (sprite review r10):
 bne @set                ; KneelDirFrame[sheet*2] = up, +1 = side (facing right mirrors it, AF_POSE)
 ldx st_t0
 lda actor_dir,x
 beq @set                ; facing down: the PoseFrame kneel
 stz st_t2               ; up: 0
 cmp #1
 beq @kidx
 lda #1                  ; left / right: 1
 sta st_t2
@kidx:
 lda actor_gfx,x
 asl a
 clc
 adc st_t2
 tax
 lda.l KneelDirFrame,x
 and #$00FF
 cmp #$00FF
 beq @set                ; this sheet has no kneel facings
 sta st_t3
@set:
 lda st_t3
 ldx st_t0
 sta actor_frame,x
 lda actor_flags,x
 ora #AF_POSE
 sta actor_flags,x
 rts
@clear:
 ldx st_t0
 lda actor_flags,x
 and #~AF_POSE & $FFFF
 sta actor_flags,x
 stz actor_move,x
 jsl ActorSetFrameL
 rts

; ---------------------------------------------------------------------------
; Camera: CameraFollow centres on (cam_cx, cam_cy) while cam_lock.
StPan:
 .ai16
 jsl ScrFetchL
 sta st_t0
 jsl ScrFetchL
 sta st_t1
 jsl ScrFetchL
 cmp #0
 bne +
 lda #2
+
 sta st_t2               ; speed, px a frame
 lda cam_lock
 bne +
 lda actor_x
 sta cam_cx
 lda actor_y
 sta cam_cy
 lda #1
 sta cam_lock
+
 stz st_t5
 lda st_t0
 cmp #255
 bne +
 inc st_t5               ; back to the player
 bra @loop
+
 asl a
 asl a
 asl a
 asl a
 sta st_t0
 lda st_t1
 asl a
 asl a
 asl a
 asl a
 sta st_t1
@loop:
 lda st_t5
 beq +
 lda actor_x             ; the player may still be walking
 sta st_t0
 lda actor_y
 sta st_t1
+
 stz st_t3               ; moved this frame
 lda st_t0
 sta st_t6
 lda cam_cx
 jsr @step
 sta cam_cx
 lda st_t1
 sta st_t6
 lda cam_cy
 jsr @step
 sta cam_cy
 jsl ScriptFrame
 lda st_t3
 bne @loop
 lda st_t5
 beq +
 stz cam_lock
+
 rts
@step:                   ; A = current -> A moved toward st_t6 by up to st_t2
 cmp st_t6
 beq @same
 bcs @down
 clc
 adc st_t2
 cmp st_t6
 bcc +
 lda st_t6
+
 inc st_t3
 rts
@down:
 sec
 sbc st_t2
 bmi @clamp
 cmp st_t6
 bcs +
@clamp:
 lda st_t6
+
 inc st_t3
@same:
 rts

; ---------------------------------------------------------------------------
; White fades: fixed colour added to BG1 BG2 OBJ and the backdrop (not BG3: a
; text box stays readable). Sprites in OBJ palettes 0-3 take no colour math,
; so the sprites go while the screen is white.
StFadeWhite:
 .ai16
 jsl HwPause             ; the glow's colour HDMA would eat the white
 jsl ScrFetchL
 jsr StFadeSteps
 stz st_t1
@lp:
 lda st_t1
 clc
 adc st_t2
 cmp #31 * 16
 bcc +
 lda #31 * 16
+
 sta st_t1
 jsr StWhiteSet
 jsl ScriptFrame
 lda st_t1
 cmp #31 * 16
 bne @lp
 A8
 lda tm_shadow
 and #$EF                ; full white: sprites off too
 sta tm_shadow
 A16
 lda #1
 sta st_white
 rts

StWhiteIn:
 .ai16
 jsl ScrFetchL
 jsr StFadeSteps
 lda #31 * 16
 sta st_t1
 A8
 lda tm_shadow
 ora #$10
 sta tm_shadow
 A16
@lp:
 lda st_t1
 sec
 sbc st_t2
 bpl +
 lda #0
+
 sta st_t1
 jsr StWhiteSet
 jsl ScriptFrame
 lda st_t1
 bne @lp
 stz st_white
 jsl LightRestore
 rts

StFadeSteps:             ; A = frames -> st_t2 = level step (level in 1/16)
 .ai16
 bne +
 lda #16
+
 sta st_t0
 lda #31 * 16
 ldx #0
-
 cmp st_t0
 bcc +
 sec
 sbc st_t0
 inx
 bra -
+
 txa
 bne +
 inc a
+
 sta st_t2
 rts

StWhiteSet:              ; st_t1 = level * 16
 .ai16
 jsr StObjWhite
 lda st_t1
 lsr a
 lsr a
 lsr a
 lsr a
 A8
 ora #$E0                ; all three channels
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 stz cgwsel_shadow
 lda #$33                ; add: BG1 BG2 OBJ backdrop
 sta cgadsub_shadow
 lda hdmaen_shadow
 and #$F1                ; no light / fog / flood HDMA under the white (ch4-7 stay)
 sta hdmaen_shadow
 stz tmw_shadow
 A16
 rts

; The white's add reaches only OBJ palettes 4-7 (hardware), so the sprite slots 4-7 (OBJ palettes 0-3:
; Tamsin, others) stayed in full colour in every white fade (Deep Clock art thread). Their colours are
; set here from the source palettes plus the same level, per channel, capped at 31; level 0 puts them
; back exactly. Slot 7 is skipped while a dialogue face holds OBJ palette 3.
StObjWhite:
 .ai16
 lda ptr0
 pha
 lda ptr0+2
 pha
 lda st_t1
 lsr a
 lsr a
 lsr a
 lsr a
 sta t4                  ; level 0-31
 ldx #8
@slot:
 cpx spr_pal_n
 bcs @done
 cpx #14
 bne +
 lda face_cur
 bne @next
+
 stx t6
 lda spr_pal_ids,x
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc #SpritePalettes & $FFFF
 sta ptr0
 lda #^SpritePalettes
 sta ptr0+2
 txa
 eor #8                  ; slot 4-7 -> OBJ palette 0-3
 asl a
 asl a
 asl a
 asl a
 clc
 adc #256                ; pal_buf byte offset of colour 128 + palette * 16
 sta t5
 ldy #2                  ; colour 0 is transparent
@col:
 lda [ptr0],y
 and #$001F
 clc
 adc t4
 cmp #32
 bcc +
 lda #31
+
 sta t7
 lda [ptr0],y
 and #$03E0
 sta t3
 lda t4
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc t3
 cmp #$0400
 bcc +
 lda #$03E0
+
 ora t7
 sta t7
 lda [ptr0],y
 and #$7C00
 sta t3
 lda t4
 xba
 asl a
 asl a
 clc
 adc t3
 cmp #$8000
 bcc +
 lda #$7C00
+
 ora t7
 pha
 tya
 clc
 adc t5
 tax
 pla
 sta pal_buf,x
 ldx t6
 iny
 iny
 cpy #32
 bne @col
 A8
 lda #1
 sta pal_dirty
 A16
@next:
 inx
 inx
 bra @slot
@done:
 pla
 sta ptr0+2
 pla
 sta ptr0
 rts

; ---------------------------------------------------------------------------
StLightBeam:
 .ai16
 jsl ScrFetchL
 sta st_t0
 jsl ScrFetchL
 sta st_t1
 jsl ScrFetchL
 sta st_lb_spd
 lda st_t0
 cmp #255
 bne +
 stz st_lb_on
 jsl LightRestore
 rts
+
 cmp #254                ; 254: straight down onto the player from Y rows above them
 bne +
 lda actor_x
 clc
 adc #8
 sta st_lb_ox
 lda st_t1
 asl a
 asl a
 asl a
 asl a
 eor #$FFFF
 sec
 adc actor_y
 clc
 adc #8
 sta st_lb_oy
 bra @on
+
 asl a
 asl a
 asl a
 asl a
 clc
 adc #8
 sta st_lb_ox
 lda st_t1
 asl a
 asl a
 asl a
 asl a
 clc
 adc #8
 sta st_lb_oy
@on:
 stz st_lb_mode          ; map coordinates
 lda st_lb_spd
 cmp #240
 bcc @turn
 and #$0003              ; 240-243: a still beam pointing east, south, west or north
 xba
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a                   ; dir << 14: the angle dir * 64 in the high byte
 sta st_lb_ph
 stz st_lb_spd
 lda #2                  ; st_lb_on 2: a still beam is the full lamp, added twice as bright (StBeamRegs)
 sta st_lb_on
 jsr StBeamRegs
 rts
@turn:
 lda st_lb_on
 bne +
 lda #$4000              ; starts pointing down-left
 sta st_lb_ph
+
@lit:
 lda #1
 sta st_lb_on
 jsr StBeamRegs
 rts

; Field beam registers (also from LightRestore while the beam is on).
StBeamRegs:
 .ai16
 A8
 lda #$01                ; ch1: WH0, WH1 once a line
 sta $4310
 lda #$26
 sta $4311
 lda #$7E
 sta $4314
 lda #$20                ; colour window = window 1
 sta WOBJSEL
 lda map_flags
 and #$08                ; a night map whose night is colour math (not baked into the palettes):
 beq @add                ; inside the beam the math is switched off, so it shows the true colours
 jsl NightBaked
 bcs @add
 A8
 lda #$20
 sta cgwsel_shadow
 lda hdmaen_shadow
 and #$F1
 ora #$02
 sta hdmaen_shadow
 A16
 rts
@add:
 A8
 lda #$10                ; colour math only inside it
 sta cgwsel_shadow
 lda #$23                ; add: BG1 BG2 backdrop, not OBJ (cutscene review r21: people in the beam went white)
 sta cgadsub_shadow
 lda st_lb_on
 cmp #2
 beq @full
 lda #$20 | LB_R
 sta coldata_shadow
 lda #$40 | LB_G
 sta coldata2_shadow
 lda #$80 | LB_B
 sta coldata3_shadow
 bra @cols
@full:
 lda #$20 | LB_FULL_R
 sta coldata_shadow
 lda #$40 | LB_FULL_G
 sta coldata2_shadow
 lda #$80 | LB_FULL_B
 sta coldata3_shadow
@cols:
 stz tmw_shadow
 lda hdmaen_shadow
 and #$F1                ; the lamp is lit: no lantern circle, fog or flood
 ora #$02
 sta hdmaen_shadow
 A16
 rts

; LightRestore tail: put the stage's light back over the map's (beam, tint).
StageLight:
 php
 AI16
 lda vista_on
 bne @done
 lda st_lb_on
 beq +
 jsr StBeamRegs
+
 lda st_tint
 beq @done
 jsr StTintRegs
@done:
 plp
 rtl

; New map: no stage state carries over.

; ---------------------------------------------------------------------------
; Turn-to-speaker (review r8: speakers faced up or away while others talked). TextPageStart calls StSpeaker
; with the face id of each page's speaker header. FaceSpr (stage_art.py) gives the speaker's field sheet;
; the speaker is the member's cast sprite, else the first visible actor on that sheet. Then every visible
; party sprite (sheets 0-3) and the previous speaker turn toward the speaker, and the speaker turns toward
; the previous speaker. Actors holding a pose (AF_POSE), with a fixed direction (AF_FIXDIR) or mid-step are
; left alone, so `pose` and walks are never undone. Stage op `autoface off` stops it for one script.
StAutoFace:
 .ai16
 jsl ScrFetchL
 sta sp_off
 rts

; nudge ACTOR DY: moves the actor's sprite DY pixels (signed byte) up or down without changing its tile, for a
; held beat (Mira lifted off her feet in the epilogue: cutscene review r29). Nudge it back (-DY) before it moves.
StNudge:
 .ai16
 jsl ScrActorL
 sta st_t0
 jsl ScrFetchL
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00              ; sign-extend
+
 ldx st_t0
 clc
 adc actor_y,x
 sta actor_y,x
 rts

; nudgex ACTOR DX: the same sideways (Mira kneeling at Orla's chair, a few px clear of it: sprite review r13).
StNudgeX:
 .ai16
 jsl ScrActorL
 sta st_t0
 jsl ScrFetchL
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00              ; sign-extend
+
 ldx st_t0
 clc
 adc actor_x,x
 sta actor_x,x
 rts

; standoff: a talk scene opened from a tile straight above or below the speaker (the 3/4 view draws that as one
; standing on the other's head: cutscene review r15) steps the player one tile aside (left, else right, else back) and turns
; her back toward the speaker. From beside the speaker, or for a non-talk script, it does nothing.
StStandoff:
 .ai16
 ldx scr_actor
 beq @done
 lda actor_tx,x
 cmp actor_tx
 bne @done
 lda actor_ty,x
 sec
 sbc actor_ty
 cmp #1
 beq @below
 cmp #$FFFF
 bne @done
 lda #1                  ; speaker above: face up afterwards
 bra +
@below:
 lda #0                  ; speaker below: face down
+
 pha
 ldx #0
 lda #2                  ; left
 jsl ActorTryMove
 bcc @walk
 ldx #0
 lda #3                  ; right
 jsl ActorTryMove
 bcc @walk
 lda 1,s                 ; both sides blocked (Ama behind her barrels): a step back from the speaker instead
 eor #$0001
 ldx #0
 jsl ActorTryMove
 bcs @face
@walk:
 jsl ScriptFrame
 ldx #0
 jsl ActorStep
 bcc @walk
@face:
 pla
 ldx #0
 sta actor_dir
 jsl ActorSetFrameL
@done:
 rts

StSpeaker:
 php
 AI16
 phx
 phy
 pha
 lda t7                  ; ActorSetFrame uses t7: TextPageStart's callers keep theirs
 pha
 lda 3,s
 ldx sp_off
 bne @done
 cmp #FACE_SPR_N
 bcs @done
 tax
 lda.l FaceSpr,x
 and #$00FF
 cmp #$00FF
 beq @done
 sta sp_u                ; the speaker's sheet
 cmp #4
 bcs @scan
 asl a                   ; a party member: its cast sprite first
 tax
 lda cast_slot,x
 beq @scan
 tax
 lda actor_flags,x
 and #AF_ACTIVE | AF_VISIBLE
 cmp #AF_ACTIVE | AF_VISIBLE
 beq @found
@scan:
 ldx #0
-
 lda actor_flags,x
 and #AF_ACTIVE | AF_VISIBLE
 cmp #AF_ACTIVE | AF_VISIBLE
 bne +
 lda actor_gfx,x
 cmp sp_u
 beq @found
+
 inx
 inx
 cpx #NUM_ACTORS*2
 bne -
 bra @done               ; not on the map: nobody turns
@found:
 stx sp_s
 ldx #0
@lis:
 cpx sp_s
 beq @nl
 lda actor_flags,x
 and #AF_ACTIVE | AF_VISIBLE
 cmp #AF_ACTIVE | AF_VISIBLE
 bne @nl
 lda actor_gfx,x
 cmp #4
 bcc +                   ; party sprites always listen
 txa
 inc a
 cmp sp_prev
 bne @nl                 ; the last speaker listens too
+
 lda sp_s
 sta sp_u
 phx
 jsr StTurnTo
 plx
@nl:
 inx
 inx
 cpx #NUM_ACTORS*2
 bne @lis
 lda sp_prev             ; the speaker answers the last speaker
 beq @nop
 dec a
 cmp sp_s
 beq @nop
 sta sp_u
 tax
 lda actor_flags,x
 and #AF_ACTIVE | AF_VISIBLE
 cmp #AF_ACTIVE | AF_VISIBLE
 bne @nop
 ldx sp_s
 jsr StTurnTo
@nop:
 lda sp_s
 inc a
 sta sp_prev
@done:
 pla
 sta t7
 pla
 ply
 plx
 plp
 rtl

; actor X turns toward actor sp_u (both * 2): the longer axis wins, ties go to the side.
StTurnTo:
 .ai16
 lda actor_flags,x
 and #AF_POSE | AF_FIXDIR
 bne @no
 lda actor_move,x
 bne @no
 ldy sp_u
 lda actor_y,y
 sec
 sbc actor_y,x
 pha                     ; dy (3,s)
 lda actor_x,y
 sec
 sbc actor_x,x
 pha                     ; dx (1,s)
 bpl +
 eor #$FFFF
 inc a
+
 tay                     ; |dx|
 lda 3,s
 bpl +
 eor #$FFFF
 inc a
+
 sta t7                  ; |dy|
 tya
 ora t7
 beq @pop                ; on the same spot
 tya
 cmp t7
 bcc @vert
 lda 1,s
 bmi +
 lda #3                  ; right
 bra @set
+
 lda #2                  ; left
 bra @set
@vert:
 lda 3,s
 bmi +
 lda #0                  ; down
 bra @set
+
 lda #1                  ; up
@set:
 cmp actor_dir,x
 beq @pop
 sta actor_dir,x
 jsl ActorSetFrameL
@pop:
 pla
 pla
@no:
 rts

; ---------------------------------------------------------------------------
; Parallel walks. `walk ACTOR steps...` queues a walk and the script goes straight on: WalkTick (from
; ScriptFrame, so every text box, wait and move) steps the walker a frame at a time while the dialogue runs.
; `walkwait` holds the script until every walk has finished; a script's end does the same (RunScript), so
; nobody is left between two cells. A second `walk` for the same actor replaces its queue.
WK_N  = 6
WK_SZ = 16

StWalk:
 .ai16
 jsl ScrActorL               ; X = actor * 2
 lda actor_flags,x           ; walking ends a held pose (as `move`)
 and #~AF_POSE & $FFFF
 sta actor_flags,x
 txa
 inc a
 sta st_t0                   ; actor*2 + 1 (nonzero)
 ; its own slot if it has one, else a free one; with none free the walk is skipped (the steps are still read)
 ldy #0
-
 lda wk_slot,y
 cmp st_t0
 beq @got
 tya
 clc
 adc #WK_SZ
 tay
 cpy #WK_N * WK_SZ
 bcc -
 ldy #0
-
 lda wk_slot,y
 beq @new
 tya
 clc
 adc #WK_SZ
 tay
 cpy #WK_N * WK_SZ
 bcc -
 ldy #$FFFF                  ; no room
 bra @copy
@new:
 inc wk_on
@got:
 lda st_t0
 sta wk_slot,y
 lda #0
 sta wk_slot+2,y
@copy:
 sty st_t1                   ; slot offset, or $FFFF
 lda #4
 sta st_t2                   ; write index
-
 jsl ScrFetchL
 sta st_t3
 ldy st_t1
 bmi +                       ; (no slot: just read past)
 lda st_t2
 cmp #WK_SZ - 1
 bcs +                       ; full: the rest are dropped (scriptc refuses walks this long)
 clc
 adc st_t1
 tay
 A8
 lda st_t3
 sta wk_slot,y
 A16
 inc st_t2
+
 lda st_t3
 cmp #$FF
 bne -
 ldy st_t1
 bmi +
 lda st_t2                   ; terminate the list
 clc
 adc st_t1
 tay
 A8
 lda #$FF
 sta wk_slot,y
 A16
+
 rts

StWalkWait:
 .ai16
 jsl WalkFlush
 rts

; Hold until every walk is done.
WalkFlush:
 php
 AI16
-
 lda wk_on
 beq +
 jsl ScriptFrame
 bra -
+
 plp
 rtl

WalkClear:
 php
 AI16
 ldx #WK_N * WK_SZ - 2
-
 stz wk_slot,x
 dex
 dex
 bpl -
 stz wk_on
 plp
 rtl

; One frame of every walk (ScriptFrame, before DrawActors).
WalkTick:
 php
 AI16
 lda wk_on
 bne +
 plp
 rtl
+
 ldx #14                     ; keep t0-t7: ScriptFrame's callers count in them
-
 lda t0,x
 sta wk_tsave,x
 dex
 dex
 bpl -
 ldy #0
@slot:
 lda wk_slot,y
 beq @nexts
 sty wk_y
 dec a
 tax                         ; X = actor * 2
 lda actor_move,x
 beq @fetch
 jsl ActorStep               ; mid-step: one more frame of it
 bra @nexts_y
@fetch:
 lda wk_slot+2,y
 clc
 adc wk_y
 tay
 lda wk_slot+4,y
 and #$00FF
 ldy wk_y
 cmp #$FF
 beq @free
 pha
 lda wk_slot+2,y
 inc a
 sta wk_slot+2,y
 pla
 cmp #$20
 bcs @aside
 cmp #$10
 bcs @face
 jsl ActorTryMove            ; (blocked: the step is skipped, as in `move`)
 bcs @nexts_y
 jsl ActorStep
 bra @nexts_y
@face:
 and #$0003
 sta actor_dir,x
 jsl ActorSetFrameL
 bra @nexts_y
@aside:
 and #$0003
 sta wk_d
 jsl ActorTryMove
 bcc +
 lda wk_d
 eor #$0001
 jsl ActorTryMove
 bcs @nexts_y
+
 jsl ActorStep
 bra @nexts_y
@free:
 lda #0
 sta wk_slot,y
 dec wk_on
@nexts_y:
 ldy wk_y
@nexts:
 tya
 clc
 adc #WK_SZ
 tay
 cpy #WK_N * WK_SZ
 bcc @slot
 ldx #14
-
 lda wk_tsave,x
 sta t0,x
 dex
 dex
 bpl -
 plp
 rtl

StageReset:
 php
 AI16
 jsl WalkClear
 jsl HwReset             ; and no hardware effect (hwfx.asm)
 stz st_sky
 stz cast_slot
 stz cast_slot+2
 stz cast_slot+4
 stz cast_slot+6
 stz st_lb_on
 stz bub_t
 stz bub_t+2
 stz cam_lock
 stz st_tint
 stz st_white
 plp
 rtl

; ---------------------------------------------------------------------------
; The beam's window table: from WaitFrame (keeps off t0-t7).
StageBuild:
 php
 AI16
 phx
 phy
 lda st_lb_ph
 clc
 adc st_lb_spd
 sta st_lb_ph
 xba
 and #$00FF              ; centre angle
 sta st_y
 sec
 sbc #STAGE_HALF
 and #$00FF
 sta st_e1
 asl a
 tax
 lda.l RelCot,x
 sta st_c1
 lda st_y
 clc
 adc #STAGE_HALF
 and #$00FF
 sta st_e2
 asl a
 tax
 lda.l RelCot,x
 sta st_c2
 ; which way the beam points: right (cos > 0) when the centre is in 192..63
 lda st_y
 clc
 adc #64
 and #$00FF
 cmp #128
 lda #0
 bcs +
 inc a
+
 sta st_cr
 ; origin on screen
 lda st_lb_ox
 ldx st_lb_mode
 bne +
 sec
 sbc cam_x
+
 sta st_sx
 lda st_lb_oy
 ldx st_lb_mode
 bne +
 sec
 sbc cam_y
+
 sta st_sy
 ; flip buffers, headers, every line dark
 lda st_lb_buf
 eor #$0280
 sta st_lb_buf
 tax
 A8
 lda #$80 | 112
 sta.l BEAM_TBL,x
 sta.l BEAM_TBL+225,x
 lda #0
 sta.l BEAM_TBL+450,x
 A16
 inx
 ldy #112
 lda #$00FF
-
 sta.l BEAM_TBL,x
 inx
 inx
 dey
 bne -
 inx
 ldy #112
-
 sta.l BEAM_TBL,x
 inx
 inx
 dey
 bne -
 ; down: lines below the origin, edges pointing down (angle 1-127)
 lda st_sx
 asl a
 asl a
 asl a
 asl a
 sta st_x1
 sta st_x2
 lda st_sy
 sta st_y
 lda #1
 sta st_dir
@down:
 lda st_y
 inc a
 sta st_y
 cmp #224
 bpl @downdone           ; (signed: the origin may be far above or below)
 lda st_x1
 clc
 adc st_c1
 jsr StSat
 sta st_x1
 lda st_x2
 clc
 adc st_c2
 jsr StSat
 sta st_x2
 lda st_y
 bmi @down
 jsr StSpan
 bra @down
@downdone:
 ; up: lines above, edges pointing up (angle 129-255)
 lda st_sx
 asl a
 asl a
 asl a
 asl a
 sta st_x1
 sta st_x2
 lda st_sy
 sta st_y
 stz st_dir
@up:
 lda st_y
 dec a
 sta st_y
 bmi @updone
 lda st_x1
 sec
 sbc st_c1
 jsr StSat
 sta st_x1
 lda st_x2
 sec
 sbc st_c2
 jsr StSat
 sta st_x2
 lda st_y
 cmp #224
 bpl @up
 jsr StSpan
 bra @up
@updone:
 lda st_lb_buf
 clc
 adc #BEAM_TBL & $FFFF
 sta water_ptr
 ply
 plx
 plp
 rtl

StSat:                   ; clamp A to +-STAGE_SAT
 .ai16
 bmi +
 cmp #STAGE_SAT
 bcc ++
 lda #STAGE_SAT
 rts
+
 cmp #-STAGE_SAT & $FFFF
 bcs ++
 lda #-STAGE_SAT & $FFFF
++
 rts

; One line (st_y, 0-223): the span between the edges that reach it.
StSpan:
 .ai16
 stz st_h
 lda st_e1
 jsr @hits
 bcc +
 lda #1
 tsb st_h
+
 lda st_e2
 jsr @hits
 bcc +
 lda #2
 tsb st_h
+
 lda st_h
 bne +
 rts                     ; neither edge: dark
+
 lda st_x1
 jsr @px
 sta st_l
 lda st_x2
 jsr @px
 sta st_r
 lda st_h
 cmp #3
 beq @both
 cmp #1
 beq +
 lda st_r                ; only edge 2
 sta st_l
+
 lda st_cr               ; one edge: open to the side the beam points
 beq @left
 lda #300
 sta st_r
 bra @clip
@left:
 lda st_l
 sta st_r
 lda #-50 & $FFFF
 sta st_l
 bra @clip
@both:
 lda st_l                ; order them
 cmp st_r
 bmi @clip
 ldx st_r
 sta st_r
 stx st_l
@clip:
 lda st_y                ; soft edge: every other line (swapping each frame) pulls both edges in a
 eor frame_count         ; pixel, so the beam's border dithers over 2 px instead of a hard step
 and #$0001
 beq +
 inc st_l
 dec st_r
+
 lda st_r
 bmi @dark
 cmp #256
 bmi +
 lda #255
 sta st_r
+
 lda st_l
 bpl +
 lda #0
 sta st_l
+
 lda st_l
 cmp #256
 bpl @dark
 cmp st_r
 beq +
 bpl @dark
+
 ; table offset: 1 + 2y (+1 past line 112's header)
 lda st_y
 asl a
 inc a
 ldx st_y
 cpx #112
 bcc +
 inc a
+
 clc
 adc st_lb_buf
 tax
 A8
 lda st_l
 sta.l BEAM_TBL,x
 lda st_r
 sta.l BEAM_TBL+1,x
 A16
@dark:
 rts
@hits:                   ; A = edge angle -> carry set if it points this pass's way
 and #$00FF
 beq @no
 cmp #128
 beq @no
 ldx st_dir
 beq @upw
 cmp #128                ; down pass: 1-127
 bcs @no
 sec
 rts
@upw:
 cmp #129                ; up pass: 129-255 -> carry set
 rts
@no:
 clc
 rts
@px:                     ; 1/16 px -> px, signed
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
; The bell's shock ring: HDMA ch1 BG1HOFS and ch2 BG2HOFS (mode 2), one
; table (BEAM_TBL, double buffered: beam.asm's layout, a word a line). Lines
; within 10 px of the ring's radius (distance from the bell's line) are
; pushed sideways by a sine of the line, fading as the ring runs out.
RING_FRAMES = 48
StRing:
 .ai16
 jsl ScrFetchL
 asl a
 asl a
 asl a
 asl a
 clc
 adc #8
 sta st_t0               ; bell x (map px): not used yet (lines only)
 jsl ScrFetchL
 asl a
 asl a
 asl a
 asl a
 clc
 adc #8
 sta st_t1               ; bell y (map px)
 jsl ScrFetchL
 sta st_t4               ; amplitude
 A8
 lda #$02
 sta $4310
 sta $4320
 lda #$0D                ; BG1HOFS
 sta $4311
 lda #$0F                ; BG2HOFS
 sta $4321
 lda #$7E
 sta $4314
 sta $4324
 lda hdmaen_shadow
 and #$F1                ; no light, fog or flood under it
 ora #$06
 sta hdmaen_shadow
 stz cgwsel_shadow
 lda #$33
 sta cgadsub_shadow
 A16
 stz st_t2               ; frame
@frame:
 ; white pulse: 10 down to 0 over the first 20 frames
 lda #20
 sec
 sbc st_t2
 bpl +
 lda #0
+
 lsr a
 A8
 ora #$E0
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
 ; radius and amplitude now
 lda st_t2
 asl a
 asl a
 clc
 adc st_t2               ; 5 px a frame
 sta st_t3
 lda st_t4               ; amp * (frames left) / RING_FRAMES, roughly
 sta st_t5
 lda #RING_FRAMES
 sec
 sbc st_t2
 cmp #RING_FRAMES / 2
 bcs +
 lsr st_t5
+
 cmp #RING_FRAMES / 4
 bcs +
 lsr st_t5
+
 ; the bell's line on screen
 lda st_t1
 sec
 sbc cam_y
 sta st_sy
 ; build: flip, headers
 lda st_lb_buf
 eor #$0280
 sta st_lb_buf
 tax
 A8
 lda #$80 | 112
 sta.l BEAM_TBL,x
 sta.l BEAM_TBL+225,x
 lda #0
 sta.l BEAM_TBL+450,x
 A16
 inx
 stx st_t6               ; write pointer
 stz st_y
@line:
 lda st_y
 cmp #112
 bne +
 inc st_t6               ; skip the second header
+
 lda st_y
 sec
 sbc st_sy
 bpl +
 eor #$FFFF
 inc a
+
 sec
 sbc st_t3               ; distance from the ring
 bpl +
 eor #$FFFF
 inc a
+
 cmp #10
 bcs @flat
 lda st_y                ; sine of the line, moving with the ring
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc st_t3
 adc st_t3
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 tay
 lda st_t5
 jsr WorldSMul           ; amp * sin / 256
 bra @put
@flat:
 lda #0
@put:
 clc
 adc cam_x
 ldx st_t6
 sta.l BEAM_TBL,x
 inx
 inx
 stx st_t6
 inc st_y
 lda st_y
 cmp #224
 bne @line
 lda st_lb_buf
 clc
 adc #BEAM_TBL & $FFFF
 sta water_ptr
 sta water_cptr
 jsl ScriptFrame
 inc st_t2
 lda st_t2
 cmp #RING_FRAMES
 bcc @frame
 A8
 lda hdmaen_shadow
 and #$F9
 sta hdmaen_shadow
 A16
 jsl LightRestore
 rts

; ---------------------------------------------------------------------------
; sky N MODE: the view up through a glass. The field layers go, the eyepiece is a
; window (ch1 WH0/WH1 from SkyEyeHdma, outside clipped to black), the sky is a
; colour-0 gradient (ch2 SkyGradHdma) and the Net's first N stars are 8x8 OBJs.
; MODE 1: the last star flickers and goes out; 2: it flickers and holds. N=0: off.
SKY_TILE = 104                  ; field OBJ tiles 104 (star) / 105 (dim star)
StSky:
 .ai16
 jsl ScrFetchL
 pha
 jsl ScrFetchL
 sta st_sky_m
 pla
 bne +
 jmp StSkyOff
+
 ldx st_sky
 sta st_sky
 stz st_sky_t
 cpx #0
 beq +
 rts                     ; already up: just a new count / mode
+
 jsl TextClose           ; a box left open at the top would sit inside the circle (ep_roof, review r5):
 .ai16                   ; the next line opens at the bottom (TextPlace)
 lda st_lb_on            ; the beam shares ch1: park it
 sta st_sky_lb
 stz st_lb_on
 A8
 lda tm_shadow
 sta st_sky_tm
 lda hdmaen_shadow
 sta st_sky_hd
 lda #$14                ; BG3 (the box) + OBJ
 sta tm_shadow
 stz tmw_shadow
 lda #$01
 sta $4310
 lda #$26
 sta $4311
 lda #^SkyEyeHdma
 sta $4314
 lda #$03                ; ch2: CGADD twice, CGDATA twice
 sta $4320
 lda #$21
 sta $4321
 lda #^SkyGradHdma
 sta $4324
 lda #$20                ; colour window = window 1
 sta WOBJSEL
 lda #$40                ; outside it: black
 sta cgwsel_shadow
 stz cgadsub_shadow
 lda hdmaen_shadow
 and #$F1
 ora #$06
 sta hdmaen_shadow
 A16
 lda #SkyEyeHdma & $FFFF
 sta water_ptr
 lda #SkyGradHdma & $FFFF
 sta water_cptr
 lda #VRAM_OBJ_TILES + SKY_TILE * 16
 sta dmaq_arg_vaddr
 lda #StarChr & $FFFF
 sta dmaq_arg_src
 lda #64
 sta dmaq_arg_len
 A8
 lda #^StarChr
 sta dmaq_arg_src+2
 A16
 jsl DmaQueueVram
 rts

StSkyOff:
 .ai16
 lda st_sky
 bne +
 rts
+
 stz st_sky
 ldx #0                  ; this frame's OAM already holds the stars: park them, or they show for a frame
@park:                   ; over the scene once the window and colour 0 come back
 lda oam_buf+2,x
 and #$01FE
 cmp #SKY_TILE & $01FE
 bne +
 lda #$F000
 sta oam_buf,x
+
 inx
 inx
 inx
 inx
 cpx #512
 bcc @park
 A8
 lda st_sky_tm
 sta tm_shadow
 lda st_sky_hd
 and #$F9
 sta hdmaen_shadow
 lda #1
 sta pal_dirty           ; colour 0 back from the palette buffer
 A16
 lda st_sky_lb
 sta st_lb_on
 jsl LightRestore
 ; the actors back into this frame's OAM now: DrawActors skipped them under the sky, and the box that usually
 ; opens next waits frames without a ScriptFrame, so the scene showed with nobody in it (cutscene review r26:
 ; ep_roof's pair vanished for 2 frames on `sky off`)
 jsl DrawActors
 rts

StSkyDraw:
 .ai16
 inc st_sky_t
 lda st_sky_m
 beq @all
 ; the last star: flickers for 96 frames (on 3 of 4 eight-frame beats, dim between)
 lda st_sky_t
 cmp #96
 bcc @flick
 lda st_sky_m
 cmp #1
 bne @all
 lda st_sky              ; mode 1: gone (the count drops for good)
 dec a
 sta st_sky
 stz st_sky_m
 bne @all
 inc st_sky              ; (never to zero: off is only by `sky 0`)
 bra @all
@flick:
 lda st_sky_t
 and #$18
 cmp #$18
 bne @all
 lda #1                  ; this beat: the last star is dim
 bra @draw
@all:
 lda #0
@draw:
 sta st_t5               ; 1: the last star dim
 ldx #0
 ldy st_sky
@star:
 phy
 phx
 txa
 asl a
 tax
 lda.l SkyNet,x
 sec
 sbc #4
 sta t0
 lda.l SkyNet+2,x
 sec
 sbc #4
 sta t1
 lda actor_pal           ; the leader's palette: colour 12 white
 and #$0E00
 ora #$3000 | SKY_TILE
 sta t2
 cpy #1
 bne +
 lda st_t5
 beq +
 inc t2                  ; dim tile
+
 lda #0
 jsl OamPut
 plx
 inx
 inx
 ply
 dey
 bne @star
 rts

; ---------------------------------------------------------------------------
; calm: no more random fights on this map until it is left (a scene's quiet walk-off).
StCalm:
 .ai16
 stz enc_table
 rts

; ---------------------------------------------------------------------------
StBoxTop:
 .ai16
 jsl TextClose           ; (an open box is closed where it is first)
 jsl ScrFetchL
 sta text_mode           ; 0 auto, 1 top, 2 bottom (TextOpen resolves text_top)
 rts

; ---------------------------------------------------------------------------
; Tints: 1 sepia (memory: half of the scene plus half a warm grey), 2 night blue.
StTint:
 .ai16
 jsl ScrFetchL
 sta st_tint
 cmp #0                  ; ScrFetch's flags are its `inc scr_ptr`'s, not the operand's
 beq +
 jsr StTintRegs
 rts
+
 jsl LightRestore
 rts

StTintRegs:
 .ai16
 A8
 lda hdmaen_shadow
 and #$F1
 sta hdmaen_shadow
 stz tmw_shadow
 stz cgwsel_shadow
 lda st_tint
 cmp #3
 bcc @half
 ; 3-6 warm1-4 (art r10, the heart's lamps): a full add of a warm colour on BG1 BG2 and the backdrop,
 ; one step per lit lamp (sprites and the text keep their colours)
 lda #$23
 sta cgadsub_shadow
 phx
 A16
 lda st_tint
 sec
 sbc #3
 tax
 A8
 lda.l TintWarmR,x
 ora #$20
 sta coldata_shadow
 lda.l TintWarmG,x
 ora #$40
 sta coldata2_shadow
 lda.l TintWarmB,x
 ora #$80
 sta coldata3_shadow
 plx
 A16
 rts
@half:
 .a8                     ; (line-order width tracking: the warm path above ends in A16)
 lda #$73                ; half add: BG1 BG2 OBJ backdrop
 sta cgadsub_shadow
 lda st_tint
 cmp #1
 bne @night
 lda #$53                ; sepia: not the backdrop, so the black round a small room stays black, an old
 sta cgadsub_shadow      ; photograph's edge (cutscene review r13: a brown backdrop read as a missing map)
 lda #$20 | 20
 sta coldata_shadow
 lda #$40 | 15
 sta coldata2_shadow
 lda #$80 | 9
 sta coldata3_shadow
 A16
 rts
@night:
 .a8                    ; the assembler tracks widths in line order: the A16 above is not this path's
 lda #$20 | 3
 sta coldata_shadow
 lda #$40 | 6
 sta coldata2_shadow
 lda #$80 | 14
 sta coldata3_shadow
 A16
 rts

TintWarmR: .db 2, 3, 4, 5     ; art r11: one step per lamp, R:G 2, 1.5, 1.33, 1.25: orange toward lantern gold, XII the biggest
TintWarmG: .db 1, 2, 3, 4
TintWarmB: .db 0, 0, 0, 0

; ---------------------------------------------------------------------------
; The vista: the Mode 7 sea from above. The camera eases from (x0, y0) at
; scale s0, turn r0 to (x1, y1, s1, r1) over 256 frames (StageEase); scale
; is plane px per screen px (8.8). One tower: it stands at the centre, lights,
; its beam turns (the wedge again, origin = the screen centre) over a night
; sea (colour math subtracts outside the beam), and its basin's next tide step
; comes in cell by cell, deepest first. The finale (5): from the Rime Light
; out to the whole sea, then the five towers light in turn, each with its beam.
; Enter with the screen white or black; leaves the field redrawn, fading in
; from white. Blocks; the script goes on after it.
;  Each: the tower T (plane px), where it stands on screen P (offset from the
;  centre) at the start and at the end, scale s (plane px per screen px, 8.8)
;  and turn r at the start and end, kind (0 one tower, 1 the finale), its tide
;  step list, the last frame. The camera's centre is T - M * P: the tower holds
;  P on screen while the view pulls back (toward the open sea, so the plane's
;  edge stays off screen). The finale moves P out to the Rime's spot on the
;  whole-sea chart (VS_FIVE_*: no turn), then lights the other four.
VS_SIZE = 26
VS_TX = 0
VS_TY = 2
VS_P0X = 4               ; (each start/end pair adjacent: VistaCamera @lerp)
VS_P1X = 6
VS_P0Y = 8
VS_P1Y = 10
VS_S0 = 12
VS_S1 = 14
VS_R0 = 16
VS_R1 = 18
VS_KIND = 20
VS_TIDE = 22
VS_TEND = 24
VS_FIVE_S = 1024         ; the finale's last frame: scale (the 1024 px sea exactly fills 256 px across), and its
VS_FIVE_X = 512          ; centre (review r5: 1229 showed the sea as a small square with black bars)
VS_FIVE_Y = 512
VistaTable:              ; T, P0x P1x, P0y P1y, s0 s1, r0 r1, kind, tide, end
; (review r20: the 1:1 start showed the world map's coarse blocks and the 4-step turn read as a tilted glitch:
; start at 320 and no turn)
 .dw 880, 860,  56, 56,  40, 40,  320, 480,  0, 0,  0, WorldTide_0_1 & $FFFF, 330
 .dw 870, 200,  56, 56,  -24 & $FFFF, -24 & $FFFF,  320, 420,  0, 0,  0, WorldTide_1_1 & $FFFF, 330
 .dw 440, 950,  0, 0,  70, 72,  320, 400,  0, 0,  0, WorldTide_2_2 & $FFFF, 330
 .dw 600, 300,  0, 0,  0, -10 & $FFFF,  320, 600,  0, 0,  0, WorldTide_3_1 & $FFFF, 330
 .dw 380,  70,  0, 0,  0, -80 & $FFFF,  320, 480,  0, 0,  0, WorldTide_4_1 & $FFFF, 330
 .dw 380,  70,  0, (380 - VS_FIVE_X) * 256 / VS_FIVE_S & $FFFF,  -42 & $FFFF, (70 - VS_FIVE_Y) * 256 / VS_FIVE_S & $FFFF,  256, VS_FIVE_S,  0, 0,  1, WorldTide_4_1 & $FFFF, 540
; the finale's towers on screen at its last frame (the lamp): the Rime first, then the four answering
; (`five` starts 42 px south of the Rime so the plane's top edge is not on screen: review r5 black strip)
VistaFive:
 .dw 128 + (380 - VS_FIVE_X) * 256 / VS_FIVE_S, 112 + (70 - VS_FIVE_Y) * 256 / VS_FIVE_S
 .dw 128 + (880 - VS_FIVE_X) * 256 / VS_FIVE_S, 112 + (860 - VS_FIVE_Y) * 256 / VS_FIVE_S
 .dw 128 + (870 - VS_FIVE_X) * 256 / VS_FIVE_S, 112 + (200 - VS_FIVE_Y) * 256 / VS_FIVE_S
 .dw 128 + (440 - VS_FIVE_X) * 256 / VS_FIVE_S, 112 + (950 - VS_FIVE_Y) * 256 / VS_FIVE_S
 .dw 128 + (600 - VS_FIVE_X) * 256 / VS_FIVE_S, 112 + (300 - VS_FIVE_Y) * 256 / VS_FIVE_S
VS_FIVE_T0 = 280         ; the second tower answers (the camera has stopped at 256)
VS_FIVE_DT = 50          ; frames between towers
NIGHT_SR = 11            ; the night sea: subtracted outside the beam
NIGHT_SG = 9
NIGHT_SB = 4

StVista:
 .ai16
 jsl ScrFetchL
 sta st_t0
 asl a
 sta st_t1               ; * 2
 asl a
 asl a
 asl a
 sta st_t2               ; * 16
 lsr a
 clc
 adc st_t1               ; + * 8
 clc
 adc st_t2               ; = * 26
 sta vs_id
 lda st_lb_on            ; a field beam comes back after
 sta vs_sv_on
 lda st_lb_ox
 sta vs_sv_ox
 lda st_lb_oy
 sta vs_sv_oy
 lda st_lb_spd
 sta vs_sv_spd
 ldx vs_id
 lda.l VistaTable+VS_KIND,x
 sta vs_kind
 lda.l VistaTable+VS_TIDE,x
 sta vs_tptr
 lda.l VistaTable+VS_TEND,x
 sta vs_tend
 stz vs_tn
 lda vs_tptr
 beq +
 sta ptr0
 lda #^WorldTideTable
 sta ptr0+2
 lda [ptr0]
 sta vs_tn               ; cells left to come in
 inc vs_tptr
 inc vs_tptr
+
 ; screen off, the plane in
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
 A16
 lda #1
 sta st_vista            ; WorldTideApply: plane only, the field's map buffer stays
 jsr WorldLoadGfx
 jsr WorldTideApply
 stz st_vista
 A8
 lda #$07
 sta BGMODE
 lda #$80                ; off the plane: transparent (the backdrop: black, the night)
 sta M7SEL
 lda #(VRAM_OBJ_TILES >> 13) | $60
 sta OBSEL
 stz W12SEL
 stz W34SEL
 lda #$20                ; colour window = window 1 (the beam)
 sta WOBJSEL
 stz mosaic_shadow
 lda #$11
 sta tm_shadow
 stz ts_shadow
 stz tmw_shadow
 lda #$01                ; ch1: the beam wedge
 sta $4310
 lda #$26
 sta $4311
 lda #$7E
 sta $4314
 A16
 lda #1
 sta vista_on
 stz vs_t
 stz vs_lit
 stz st_lb_on
 lda #1
 sta st_lb_mode          ; screen coordinates
 lda #$C000
 sta st_lb_ph
 lda #640
 sta st_lb_spd
 jsr VistaCamera
 jsr VistaColour
 jsl OamClear
 A8
 lda #$02
 sta hdmaen_shadow
 lda #$0F
 sta inidisp_shadow
 A16
@frame:
 jsr VistaCamera
 jsr VistaColour
 jsr VistaEvents
 jsr VistaTide
 jsl OamClear
 jsr VistaSprites
 jsl WaitFrame
 inc vs_t
 lda vs_t
 cmp vs_tend
 bcc @frame
 ; out: the night closes over it (brightness down), then back to the field
-
 jsr VistaCamera
 jsr VistaEvents
 jsr VistaTide
 jsl OamClear
 jsr VistaSprites
 lda vs_t
 sec
 sbc vs_tend
 lsr a
 eor #$000F              ; 15 .. 0 over 32 frames
 A8
 sta inidisp_shadow
 A16
 jsl WaitFrame
 inc vs_t
 lda vs_t
 sec
 sbc vs_tend
 cmp #32
 bcc -
 jsr VistaLeave
 rts

; Camera for frame vs_t: ease scale, turn and the tower's screen spot; the
; matrix; the centre that keeps the tower on its spot.
VistaCamera:
 .ai16
 lda vs_t
 cmp #255
 bcc +
 lda #255
+
 tax
 lda.l StageEase,x
 and #$00FF
 sta vs_f
 ldy #VS_S0
 jsr @lerp
 sta vs_s
 ldy #VS_R0
 jsr @lerp
 sta vs_r
 lda vs_t                ; and a slow drift all through (a unit every 128 frames)
 xba
 asl a
 and #$00FF
 ldx vs_kind
 bne +                   ; (not the finale: a chart lies square)
 clc
 adc vs_r
 sta vs_r
+
 ldy #VS_P0X
 jsr @lerp
 sta vs_px
 ldy #VS_P0Y
 jsr @lerp
 sta vs_py
 ; matrix: a = d = s cos r, b = s sin r, c = -s sin r (screen offset -> plane offset)
 lda vs_r
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 tay
 lda vs_s
 jsr WorldSMul
 sta m7_b
 eor #$FFFF
 inc a
 sta m7_c
 lda vs_r
 clc
 adc #64
 and #$00FF
 asl a
 tax
 lda.l M7Sin,x
 tay
 lda vs_s
 jsr WorldSMul
 sta m7_a
 sta m7_d
 ; centre = T - M * P
 ldy vs_px
 lda m7_a
 jsr WorldSMul
 sta vs_tmp
 ldy vs_py
 lda m7_b
 jsr WorldSMul
 clc
 adc vs_tmp
 eor #$FFFF
 inc a
 ldx vs_id
 clc
 adc.l VistaTable+VS_TX,x
 sta m7_x
 sec
 sbc #128
 sta bg1_hofs
 ldy vs_px
 lda m7_c
 jsr WorldSMul
 sta vs_tmp
 ldy vs_py
 lda m7_d
 jsr WorldSMul
 clc
 adc vs_tmp
 eor #$FFFF
 inc a
 ldx vs_id
 clc
 adc.l VistaTable+VS_TY,x
 sta m7_y
 sec
 sbc #112
 sta bg1_vofs
 ; the first tower's beam turns from its spot (the finale moves it to each in turn)
 lda vs_lit
 cmp #2
 bcs +
 lda vs_px
 clc
 adc #128
 sta st_lb_ox
 lda vs_py
 clc
 adc #112
 sta st_lb_oy
+
 rts
@lerp:                   ; Y = field offset (start; the end is 2 words on) -> start + (end - start) * f / 256
 tya
 clc
 adc vs_id
 tax
 lda.l VistaTable+2,x
 sec
 sbc.l VistaTable,x
 phx
 ldy vs_f
 jsr WorldSMul
 plx
 clc
 adc.l VistaTable,x
 rts

; Colour math for frame vs_t: white -> day -> night outside the beam; white again at the end.
VistaColour:
 .ai16
 lda vs_t
 cmp #16
 bcs @night
 asl a
 eor #$FFFF
 clc
 adc #31                 ; 31 .. 1
@white:
 A8
 ora #$E0
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 stz cgwsel_shadow
 lda #$31                ; add: BG1 OBJ backdrop
 sta cgadsub_shadow
 A16
 rts
@night:
 sec
 sbc #16                 ; night comes in over 32 frames
 cmp #32
 bcc +
 lda #32
+
 sta vs_f
 A8
 lda #$20                ; math only outside the colour window: the beam keeps the day
 sta cgwsel_shadow
 lda #$A1                ; subtract: BG1 backdrop
 sta cgadsub_shadow
 A16
 lda vs_f
 ldx #NIGHT_SR
 jsr @lev
 ora #$20
 A8
 sta coldata_shadow
 A16
 lda vs_f
 ldx #NIGHT_SG
 jsr @lev
 ora #$40
 A8
 sta coldata2_shadow
 A16
 lda vs_f
 ldx #NIGHT_SB
 jsr @lev
 ora #$80
 A8
 sta coldata3_shadow
 A16
 rts
@lev:                    ; A = 0..32, X = full value -> A * X / 32
 sta vs_tmp
 stx vs_tmp2
 lda #0
 ldx vs_tmp2
 beq +
-
 clc
 adc vs_tmp
 dex
 bne -
+
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 rts

; Timed events: the lamp lights and its beam starts; the finale's four answer in turn.
VistaEvents:
 .ai16
 lda vs_t
 cmp #18
 bne +
 lda #1
 sta vs_lit
 lda #SFX_PUZZLE
 ldx #0
 jsl SpcSfx
+
 lda vs_t
 cmp #22
 bne +
 lda #1
 sta st_lb_on
+
 lda vs_kind
 bne @five
 rts
@five:
 lda vs_t
 sec
 sbc #VS_FIVE_T0
 bmi @done
 ldx #1
-
 cmp #VS_FIVE_DT
 bcc +
 sbc #VS_FIVE_DT
 inx
 bra -
+
 cpx #5
 bcs @done
 cmp #0
 bne @done
 ; tower X answers: lit, and the beam turns from its lamp now
 txa
 inc a
 sta vs_lit
 txa
 asl a
 asl a
 tax
 lda.l VistaFive,x
 sta st_lb_ox
 lda.l VistaFive+2,x
 sta st_lb_oy
 lda #SFX_PUZZLE
 ldx #0
 jsl SpcSfx
@done:
 rts

; The basin's tide: from frame 70, five cells a frame (the list runs deepest first).
VistaTide:
 .ai16
 lda vs_tn
 beq @done
 lda vs_t
 cmp #70
 bcc @done
 lda #5
 sta vs_tmp
-
 lda vs_tptr
 sta ptr0
 lda #^WorldTideTable
 sta ptr0+2
 lda [ptr0]              ; cell
 sta dmaq_arg_vaddr
 lda vs_tptr
 clc
 adc #2
 sta dmaq_arg_src        ; the char byte -> the cell's map (low) byte
 lda #1
 sta dmaq_arg_len
 A8
 lda #^WorldTideTable
 sta dmaq_arg_src+2
 A16
 jsl DmaQueueVram
 lda vs_tptr
 clc
 adc #4
 sta vs_tptr
 dec vs_tn
 beq @done
 dec vs_tmp
 bne -
@done:
 rts

; Sprites: the first tower on its spot (medium, 16x32; in the finale small, once
; the camera stands back), then the finale's other four once the camera has stopped.
VistaSprites:
 .ai16
 lda vs_lit
 beq +
 lda st_lb_ox            ; (vs_lit 1: the first tower's spot is the beam's)
 pha
 lda st_lb_oy
 pha
 lda vs_px
 clc
 adc #128 - 8
 sta t0
 lda vs_py
 clc
 adc #112 - 10
 sta t1
 jsr @flare
 pla
 pla
+
 ldy #$3200              ; dark: palette 1
 lda vs_lit
 beq +
 ldy #$3400              ; lit: palette 2
+
 sty vs_tmp
 lda vs_px
 clc
 adc #128 - 8
 sta t0
 lda vs_py
 clc
 adc #112 - 6
 sta t1
 lda vs_kind
 beq @medium
 lda vs_t
 cmp #200
 bcc @medium
 lda #$42                ; small: the chart's scale
 ora vs_tmp
 sta t2
 lda #0
 jsl OamPut
 bra @others
@medium:
 lda #$40
 ora vs_tmp
 sta t2
 lda #0
 jsl OamPut
 lda t1
 clc
 adc #16
 sta t1
 lda #$60
 ora vs_tmp
 sta t2
 lda #0
 jsl OamPut
@others:
 lda vs_kind
 bne +
 rts
+
 lda vs_t
 cmp #250
 bcs +
 rts
+
 ldx #1
-
 phx
 txa
 asl a
 asl a
 tax
 lda.l VistaFive,x
 sec
 sbc #8
 sta t0
 lda.l VistaFive+2,x
 sec
 sbc #6
 sta t1
 lda 1,s
 cmp vs_lit
 bcs +                   ; not lit yet
 jsr @flare
+
 ldy #$3200
 lda 1,s
 cmp vs_lit
 bcs +
 ldy #$3400
+
 sty vs_tmp
 lda 1,s
 asl a
 asl a
 tax
 lda.l VistaFive,x
 sec
 sbc #8
 sta t0
 lda.l VistaFive+2,x
 sec
 sbc #6
 sta t1
 lda #$42                ; small tower 16x16
 ora vs_tmp
 sta t2
 lda #0
 jsl OamPut
 plx
 inx
 cpx #5
 bcc -
 rts
@flare:                  ; t0, t1 = the tower sprite's top-left; the glow over its lamp, pulsing
 lda t0
 pha
 lda t1
 pha
 sec
 sbc #4
 sta t1
 lda vs_t
 and #$0008
 lsr a
 lsr a                   ; 0 or 2: big / small flare
 clc
 adc #$68
 ora #$3400
 sta t2
 lda #0
 jsl OamPut
 pla
 sta t1
 pla
 sta t0
 rts

; Back to the field (screen white -> off -> the map redrawn -> from white).
VistaLeave:
 .ai16
 A8
 lda #$80
 sta inidisp_shadow
 stz hdmaen_shadow
 A16
 stz st_lb_on
 jsl WaitFrame
 stz vista_on
 jsl WaitFrame
 A8
 lda #$80
 sta INIDISP
 stz HDMAEN
 stz M7SEL
 stz WOBJSEL
 A16
 jsl WinGradSetupL
 jsl FieldSetupPPU
 A8
 lda #$10                ; the window gradient (ch4)
 sta hdmaen_shadow
 A16
 jsl LoadTileset
 jsl SprPalRefresh
 ldx #0
 lda #$FFFF
-
 sta actor_upl,x
 inx
 inx
 cpx #NUM_ACTORS*2
 bne -
 stz bub_t
 stz bub_t+2
 stz st_lb_mode
 lda vs_sv_ox
 sta st_lb_ox
 lda vs_sv_oy
 sta st_lb_oy
 lda vs_sv_spd
 sta st_lb_spd
 lda vs_sv_on
 sta st_lb_on
 jsl CameraFollow
 jsl DrawFullScreen
 jsl OamClear
 jsl DrawActors
 stz st_white
 jsl LightRestore
 jsl FadeIn
 rts

.include "gfx/stage.asm"
.include "field/hwfx.asm"
