; ---------------------------------------------------------------------------
; Event script interpreter and dialogue boxes.
; Scripts are bytecode (compiled by tools/scriptc.py). scr_ptr is a 24-bit
; pointer; jump targets are 16-bit addresses within the script's bank.
; ---------------------------------------------------------------------------

TEXT_X = 1
TEXT_Y = 19
TEXT_W = 30
TEXT_H = 8

; Run script A (index into ScriptTable). Blocks until the script ends.
RunScript:
 php
 AI16
 stz a_buf               ; a buffered A press (PlayerControl) is spent
 pha
 lda field_mode
 beq +
 pla                    ; already running a script: ignore (no nesting)
 plp
 rtl
+
 lda #1
 sta field_mode
 pla
 sta t0
 asl a
 clc
 adc t0
 tax
 lda ScriptTable,x
 sta scr_ptr
 lda ScriptTable+1,x
 sta scr_ptr+1
 stz scr_sp
 stz text_open
@loop:
 jsr ScrFetch
 and #$00FF
 cmp #SCRIPT_OPCOUNT
 bcs @end
 asl a
 tax
 jsr (ScrOps,x)
 bcc @loop
@end:
 jsl WalkFlush          ; walks still going finish before the field takes over (nobody left between cells)
 jsl TextClose
 stz text_top            ; the box goes back to auto placement (stage op boxtop)
 stz text_mode
 stz sp_prev             ; turn-to-speaker starts afresh with the next script
 stz sp_off
 stz field_mode
 plp
 rtl

; fetch byte (A 16-bit, high byte garbage-free) and advance
ScrFetch:
 .ai16
 lda [scr_ptr]
 and #$00FF
 inc scr_ptr
 rts
ScrFetch16:
 .ai16
 lda [scr_ptr]
 inc scr_ptr
 inc scr_ptr
 rts
ScrFetch24:            ; -> ptr0
 .ai16
 lda [scr_ptr]
 sta ptr0
 inc scr_ptr
 lda [scr_ptr]
 sta ptr0+1
 inc scr_ptr
 inc scr_ptr
 rts
ScrJumpTo:             ; A = new address within bank
 .ai16
 sta scr_ptr
 clc
 rts

; Opcode table. Each handler: .ai16, returns carry set to stop the script.
OP_MUSIC = 17          ; scriptc.OPS.index("music")
ScrOps:
 .dw OpEnd, OpText, OpClose, OpSetFlag, OpClrFlag, OpIfFlag, OpIfNFlag, OpJump
 .dw OpGiveItem, OpTakeItem, OpIfItem, OpGiveGold, OpIfGold, OpTakeGold, OpWarp, OpBattle
 .dw OpChoice, OpMusic, OpSfx, OpWait, OpJoin, OpLeave, OpHeal, OpShop
 .dw OpInn, OpSave, OpCopyTile, OpMove, OpFace, OpShow, OpHide, OpFadeOut
 .dw OpFadeIn, OpSpawn, OpCall, OpRet, OpShake, OpIfResult, OpSetPos, OpAsk
 .dw OpIfParty, OpGameOver, OpEnding, OpLearn, OpSpeed, OpRecalc, OpFlash, OpSetLeader
 .dw OpFlood, OpDrain, OpSlide, OpHaul, OpFollow, OpRise, OpIfWet, OpRelight
 .dw OpStage, OpRevive, OpCheckpoint
ScrOpsEnd:
SCRIPT_OPCOUNT = (ScrOpsEnd - ScrOps) / 2

OpEnd:
 sec
 rts
OpText:
 jsr ScrFetch24
 jsl TextShow
 jsl TextWaitConfirm
 clc
 rts
OpAsk:
 jsr ScrFetch24
 jsl TextShow
 clc
 rts
OpClose:
 jsl TextClose
 clc
 rts
OpSetFlag:
 jsr ScrFetch16
 jsl SetFlag
 clc
 rts
OpClrFlag:
 jsr ScrFetch16
 jsl ClearFlag
 clc
 rts
OpIfFlag:
 jsr ScrFetch16
 sta t0
 jsr ScrFetch16
 sta t1
 lda t0
 jsl TestFlag
 beq +
 lda t1
 jmp ScrJumpTo
+
 clc
 rts
OpIfNFlag:
 jsr ScrFetch16
 sta t0
 jsr ScrFetch16
 sta t1
 lda t0
 jsl TestFlag
 bne +
 lda t1
 jmp ScrJumpTo
+
 clc
 rts
OpJump:
 jsr ScrFetch16
 jmp ScrJumpTo
OpCall:
 jsr ScrFetch16
 pha
 ldx scr_sp
 lda scr_ptr
 sta scr_stack,x
 inx
 inx
 stx scr_sp
 pla
 jmp ScrJumpTo
OpRet:
 ldx scr_sp
 dex
 dex
 stx scr_sp
 lda scr_stack,x
 jmp ScrJumpTo
OpGiveItem:
 jsr ScrFetch
 sta t0
 jsr ScrFetch
 sta t1
 lda t0
 ldx t1
 jsl AddItem
 clc
 rts
OpTakeItem:
 jsr ScrFetch
 sta t0
 jsr ScrFetch
 sta t1
 lda t0
 ldx t1
 jsl RemoveItem
 clc
 rts
OpIfItem:
 jsr ScrFetch
 sta t0
 jsr ScrFetch16
 sta t1
 ldx t0
 lda inventory,x
 and #$00FF
 beq +
 lda t1
 jmp ScrJumpTo
+
 clc
 rts
OpGiveGold:
 jsr ScrFetch16
 jsl AddGold
 clc
 rts
OpIfGold:              ; jump if gold >= n
 jsr ScrFetch16
 sta t0
 jsr ScrFetch16
 sta t1
 lda gold+2
 bne @yes
 lda gold
 cmp t0
 bcc @no
@yes:
 lda t1
 jmp ScrJumpTo
@no:
 clc
 rts
OpTakeGold:
 jsr ScrFetch16
 sta t0
 lda gold
 sec
 sbc t0
 sta gold
 lda gold+2
 sbc #0
 sta gold+2
 bpl +
 stz gold
 stz gold+2
+
 clc
 rts
OpWarp:
 jsr ScrFetch16
 sta warp_map
 jsr ScrFetch
 sta warp_x
 jsr ScrFetch
 sta warp_y
 jsr ScrFetch
 sta warp_dir
 jsl TextClose
 lda #1
 sta warp_pending
 sec                    ; warping ends the script
 rts
OpBattle:
 jsr ScrFetch16
 pha
 ; a `music` op right after the battle: play that song on the way back to the
 ; field instead of resuming the map's song (it came back for 0.55 s before
 ; `music sorrow`: Veil/Mire audio review r2 P3). The op then finds it playing.
 ; setflag/clrflag lines (3 bytes each) may come between.
 stz after_song
 ldy #0
@peek:
 lda [scr_ptr],y
 and #$00FF
 cmp #3                 ; setflag
 beq @skip
 cmp #4                 ; clrflag
 beq @skip
 cmp #OP_MUSIC
 bne @peeked
 iny
 lda [scr_ptr],y
 and #$00FF
 cmp #$00FF             ; `music fade` is not a song to hand over to
 beq @peeked
 sta after_song
 bra @peeked
@skip:
 iny
 iny
 iny
 cpy #12
 bcc @peek
@peeked:
 jsl TextClose
 lda 1,s                ; bit 15 = 'canlose'
 ora #$4000             ; bit 14: a story fight, no running from it (cutscene review r19: the kennel fight
 jsl StartBattle        ; result in A ; could be fled and the story carried on as if won)
 sta scr_result
 jsl EncResetLong        ; no random fight straight after a scripted one
 pla
 bmi +                  ; 'canlose': the script handles defeat
 lda scr_result
 cmp #1
 bne +
 jml GameOver
+
 lda scr_result
 cmp #1
 bne +
 jsl PartyReviveAfterLoss
+
 clc
 rts
OpIfResult:
 jsr ScrFetch
 sta t0
 jsr ScrFetch16
 sta t1
 lda scr_result
 cmp t0
 bne +
 lda t1
 jmp ScrJumpTo
+
 clc
 rts
OpChoice:              ; yes/no; jump if "no"
 jsr ScrFetch16
 sta t1
 jsl ChoiceYesNo        ; A = 0 yes, 1 no
 bne +
 clc
 rts
+
 lda t1
 jmp ScrJumpTo
OpMusic:
 jsr ScrFetch
 cmp #$00FF             ; `music fade`: fade the song out (about 1.3 s) instead of a hard cut
 bne +
 lda #$00FF
 jsl SpcFade
 clc
 rts
+
 ; a different song: fade the old one out over 16 script frames first (audio r4 P1-1:
 ; cues swapped songs at full level), so actors keep moving meanwhile
 and #$00FF
 cmp spc_song
 beq @play
 ldx spc_song
 beq @play
 pha
 lda #$00FE
 jsl SpcFade
 lda #16
-
 pha
 jsl ScriptFrame
 pla
 dec a
 bne -
 pla
@play:
 jsl SpcPlaySong
 clc
 rts
OpSfx:
 jsr ScrFetch
 ldx #0
 jsl SpcSfx
 clc
 rts
OpWait:
 jsr ScrFetch
-
 pha                    ; (ScriptFrame clobbers the temporaries)
 jsl ScriptFrame
 pla
 dec a
 bne -
 clc
 rts
OpJoin:
 jsr ScrFetch
 jsl PartyJoin
 clc
 rts
OpLeave:
 jsr ScrFetch
 jsl PartyLeave
 clc
 rts
OpHeal:
 jsl PartyHealAll
 clc
 rts
OpRevive:
 jsl PartyReviveSome
 clc
 rts
OpShop:
 jsr ScrFetch
 pha                     ; TextClose clobbers A when a box is open: every shop
 jsl TextClose           ; after a line of text opened shop 0 (Brindle's stock)
 pla
 jsl ShopMenu
 clc
 rts
OpInn:
 jsr ScrFetch16
 jsl InnOffer
 clc
 rts
OpSave:
 jsl TextClose
 jsl SaveMenu
 clc
 rts
OpCopyTile:            ; dx dy sx sy
 jsr ScrFetch
 sta t4
 jsr ScrFetch
 sta t5
 jsr ScrFetch
 sta t0
 jsr ScrFetch
 sta t1
 jsl MapGet
 pha
 lda t4
 sta t0
 lda t5
 sta t1
 pla
 jsl MapSet
 clc
 rts
; actor operand: 0 = player, 1-15 = slot, $FE = triggering actor, $FD = the follower
ScrActor:
 .ai16
 jsr ScrFetch
 cmp #$FE
 bne +
 lda scr_actor
 tax
 rts
+
 cmp #$FD
 bne +
 ldx follow_slot
 bne ++
 ldx #(NUM_ACTORS - 1) * 2   ; no follower: a slot no script of that scene uses
++
 rts
+
 cmp #$E0
 bcc +
 cmp #$E4
 bcs +
 and #$0003              ; $E0+member: the member's `cast` sprite (stage.asm)
 asl a
 tax
 lda cast_slot,x
 tax
 bne ++
 jsl StFreeSlotL         ; not cast (not in the party): an idle slot, so the op touches nobody
++
 rts
+
 asl a
 tax
 rts
OpMove:                ; actor, dirs..., $FF
 jsr ScrActor
 lda actor_flags,x       ; walking ends a held pose (stage op pose)
 and #~AF_POSE & $FFFF
 sta actor_flags,x
 phx                    ; actor index (ScriptFrame clobbers the temporaries)
@next:
 jsr ScrFetch
 cmp #$FF
 beq @done
 cmp #$20
 bcs @aside             ; $20-$23 = step that way, or the opposite way if blocked
 cmp #$10
 bcs @face              ; $10-$13 = turn without moving
 tay
 lda 1,s
 tax
 tya
 jsl ActorTryMove
 bcs @next              ; blocked: skip the step
@walk:
 jsl ScriptFrame
 lda 1,s
 tax
 jsl ActorStep
 bcc @walk
 bra @next
@face:
 and #$0003
 tay
 lda 1,s
 tax
 tya
 sta actor_dir,x
 jsr ActorSetFrame
 bra @next
@aside:
 and #$0003
 pha
 lda 3,s
 tax
 lda 1,s
 jsl ActorTryMove
 bcc @aside_ok
 lda 3,s
 tax
 pla
 eor #$0001              ; down<->up, left<->right
 jsl ActorTryMove
 bcs @next
 bra @walk
@aside_ok:
 pla
 bra @walk
@done:
 plx
 clc
 rts
OpFace:
 jsr ScrActor
 lda actor_flags,x
 and #~AF_POSE & $FFFF
 sta actor_flags,x
 jsr ScrFetch
 sta actor_dir,x
 jsr ActorSetFrame
 clc
 rts
OpShow:
 jsr ScrActor
 lda actor_flags,x
 ora #AF_VISIBLE | AF_SOLID | AF_ACTIVE
 sta actor_flags,x
 jsl ActorRepalette      ; its palette slot may have been reclaimed while it was hidden
 clc
 rts
OpHide:
 jsr ScrActor
 stz actor_flags,x
 clc
 rts
OpFadeOut:
 jsl TextClose           ; a box left open would dim with the scene (review r7: shelf_edge, Kestrel)
 .ai16
 jsl FadeOut
 clc
 rts
OpFadeIn:
 jsl FadeIn
 clc
 rts
OpSpawn:               ; slot gfx x y dir
 jsr ScrFetch
 asl a
 pha
 jsr ScrFetch
 sta t6
 jsr ScrFetch
 sta t0
 jsr ScrFetch
 sta t1
 jsr ScrFetch
 sta t2
 plx
 lda t6
 jsl ActorSpawn
 clc
 rts
OpShake:
 jsr ScrFetch
 sta t5
-
 lda t5
 and #$0002
 asl a
 sec
 sbc #2
 clc
 adc cam_x
 sta bg1_hofs
 sta bg2_hofs
 jsl WaitFrame
 dec t5
 bne -
 clc
 rts
OpFlood:               ; row (255 = off): water surface at a map row (field/water.asm)
 jsr ScrFetch
 cmp #255
 bne +
 stz water_on
 bra ++
+
 asl a
 asl a
 asl a
 asl a
 sta water_y
 lda #1
 sta water_on
++
 jsl WaterRestore
 clc
 rts
OpDrain:               ; row speed: lower the surface to a row, speed px per frame
 jsr ScrFetch
 asl a
 asl a
 asl a
 asl a
 sta t5
 jsr ScrFetch
 sta t6
-
 lda water_y
 clc
 adc t6
 cmp t5
 bcc +
 lda t5
+
 sta water_y
 jsl WaitFrame
 lda water_y
 cmp t5
 bcc -
 clc
 rts
; ---------------------------------------------------------------------------
; haul GAIN KICK: the player hauls on a lever by holding A (Ch5: the Argus's
; shutter). A bar in a small window fills by GAIN a frame while A is held and
; sinks by 3 a frame when it isn't; every 32 frames of a held haul the engine
; jerks the lever back by KICK (a chain clank, the screen jumps). If the yard
; searchlight is on it gutters, more often the further the lever has come
; (its colour math switched off on random frames). Ends when the bar is full.
; ---------------------------------------------------------------------------
HAUL_FULL = 224          ; 14 bar cells of 16
HAUL_X    = 8            ; the window (BG3 cells)
HAUL_Y    = 15           ; (just above the dialogue box, clear of the tower)
TILE_BAR_FULL  = $6E     ; font.py UI tiles 'bar_full' / 'bar_empty'
TILE_BAR_EMPTY = $6F
OpRise:                ; row rate: the flood (set by `flood` first) rises to a row
 jsr ScrFetch            ; in the background, one px every `rate` frames (RiseTick,
 asl a                   ; water.asm); a rising map has no random fights
 asl a
 asl a
 asl a
 sta rise_tgt
 jsr ScrFetch
 sta rise_rate
 and #$007F              ; (bit 7: keeps rising under scripts, ScriptFrame)
 sta rise_t
 stz enc_table
 clc
 rts
OpIfWet:               ; row label: jump if the water has reached that row's middle
 jsr ScrFetch
 asl a
 asl a
 asl a
 asl a
 clc
 adc #8
 sta t0
 jsr ScrFetch16
 sta t1
 lda water_on
 beq +
 lda water_y
 cmp t0
 beq ++
 bcs +
++
 lda t1
 jmp ScrJumpTo
+
 clc
 rts
OpFollow:              ; re-check FollowerTable now (field/sight.asm)
 jsl FollowSpawn
 clc
 rts
OpHaul:
 jsr ScrFetch
 sta haul_gain
 jsr ScrFetch
 sta haul_kick
 stz haul_v
 stz haul_t
 lda #HAUL_X
 sta t0
 lda #HAUL_Y
 sta t1
 lda #16
 sta t2
 lda #3
 sta t3
 jsl DrawWindow
@frame:
 jsr HaulDraw
 jsr HaulGutter
 jsl ScriptFrame
 lda pad_held
 and #PAD_A
 beq @rel
 lda haul_v
 clc
 adc haul_gain
 sta haul_v
 inc haul_t
 lda haul_t
 and #$001F
 bne @chk
 lda #SFX_CHAIN          ; the engine fights back
 ldx #0
 jsl SpcSfx
 lda haul_v
 sec
 sbc haul_kick
 bcs +
 lda #0
+
 sta haul_v
 lda cam_x
 clc
 adc #3
 sta bg1_hofs
 sta bg2_hofs
 bra @chk
@rel:
 stz haul_t
 lda haul_v
 sec
 sbc #1                  ; slow to fall back: taps on A visibly move the bar, so the player finds the lever by
                         ; pressing it (no control text: cutscene review r15, John's teach-by-play rule)
 bcs +
 lda #0
+
 sta haul_v
@chk:
 lda haul_v
 cmp #HAUL_FULL
 bcc @frame
 lda #HAUL_FULL
 sta haul_v
 jsr HaulDraw
 jsl ScriptFrame
 lda #HAUL_X
 sta t0
 lda #HAUL_Y
 sta t1
 lda #16
 sta t2
 lda #3
 sta t3
 jsl Bg3ClearRect
 jsr HaulBeam            ; the beam back to steady
 clc
 rts
HaulDraw:
 .ai16
 lda #HAUL_X+1
 sta t0
 lda #HAUL_Y+1
 sta t1
 ldy #0
-
 tya
 asl a
 asl a
 asl a
 asl a
 clc
 adc #8                  ; a cell is full once the bar passes its middle
 cmp haul_v
 lda #TILE_BAR_FULL + $20
 bcc +
 lda #TILE_BAR_EMPTY + $20
+
 jsl PrintChar
 iny
 cpy #14
 bne -
 rts
HaulGutter:
 .ai16
 lda beam_on
 beq @rts
 lda haul_v
 lsr a
 sta t7                  ; off on about haul_v / 2 of every 128 frames
 lda frame_count         ; a cheap scramble of the frame count
 asl a
 asl a
 clc
 adc frame_count
 eor #$00A5
 and #$007F
 cmp t7
 bcs @lit
 A8
 lda #$20                ; guttered: nothing added inside the wedge
 sta coldata_shadow
 lda #$40
 sta coldata2_shadow
 lda #$80
 sta coldata3_shadow
 A16
@rts:
 rts
@lit:
 A8
 lda #$20 | 7            ; the baked-night beam colour (beam.asm BeamRestore)
 sta coldata_shadow
 lda #$40 | 7
 sta coldata2_shadow
 lda #$80 | 6
 sta coldata3_shadow
 A16
 rts
HaulBeam:
 .ai16
 lda beam_on
 beq +
 jsl BeamRestore
+
 rts
; ---------------------------------------------------------------------------
; slide x0 x1 y0 y1 dist speed: a BG1 picture slides off along the ground
; (Gallow: the Admiralty launch hauled away on its runners, art r3).
; Cells x0..x1 of map rows y0..y1 move right `dist` px at `speed` px a
; frame by a per-line BG1 H-scroll (HDMA ch1, which only a flood uses).
; First every other BG1 tile on those rows is blanked (anywhere in the
; 64-tile ring), so only the picture moves; BG2 (the ground) stays put. At
; the end the band's BG1 is blanked and the scroll put back. The map still
; holds the picture: the script must `copytile` ground over its cells next.
; Needs no flood on, and the camera must not move while it runs.
; ---------------------------------------------------------------------------
OpSlide:
 jsr ScrFetch
 sta slide_x0
 asl a
 sta slide_c0
 jsr ScrFetch
 sta slide_x1
 asl a
 inc a
 sec
 sbc slide_c0
 sta slide_cw            ; kept columns - 1
 jsr ScrFetch
 sta slide_y0
 jsr ScrFetch
 inc a
 sta slide_y1            ; first row below the band
 jsr ScrFetch16
 sta slide_end
 jsr ScrFetch
 sta slide_spd
 jsr SlideBlank          ; everything but the picture
 A8
 lda #$02                ; ch1: one register written twice
 sta $4310
 lda #$0D                ; BG1HOFS
 sta $4311
 lda #$7E
 sta $4314
 A16
 stz slide_off
@frame:
 jsr SlideTable
 A8
 lda hdmaen_shadow
 ora #$02
 sta hdmaen_shadow
 A16
 jsl ScriptFrame
 lda slide_off
 cmp slide_end
 bcs @done
 clc
 adc slide_spd
 cmp slide_end
 bcc +
 lda slide_end
+
 sta slide_off
 bra @frame
@done:
 lda #$FFFF
 sta slide_cw            ; keep nothing: blank the picture too
 jsr SlideBlank
 jsl ScriptFrame
 jsl ScriptFrame
 A8
 lda hdmaen_shadow
 and #$FD
 sta hdmaen_shadow
 A16
 ; redraw the columns on screen beside the picture (their BG1 was blanked),
 ; one a frame: col_buf is shared with the stream
 lda cam_x
 lsr a
 lsr a
 lsr a
 lsr a
 sta slide_col
 clc
 adc #17
 sta slide_r
@redraw:
 lda slide_col
 cmp slide_x0
 bcc +
 cmp slide_x1
 beq @skip
 bcc @skip
+
 sta t0
 lda cam_y
 lsr a
 lsr a
 lsr a
 lsr a
 sta t1
 jsl RenderColumn
 jsl QueueColumn
 jsl ScriptFrame
@skip:
 inc slide_col
 lda slide_col
 cmp slide_r
 bcc @redraw
 clc
 rts

; Queue zero BG1 tilemap entries for rows slide_y0..slide_y1-1 (cells),
; all 64 tile columns except slide_c0..slide_c0+slide_cw (ring order).
SlideBlank:
 .ai16
 lda slide_y0
 asl a
 sta slide_r
@row:
 stz slide_col
@run:
 ; skip kept columns
 lda slide_col
 cmp #64
 bcs @nextrow
 sec
 sbc slide_c0
 and #$003F
 cmp slide_cw
 beq +
 bcs @blank
+
 lda slide_cw
 bmi @blank              ; $FFFF: keep nothing
 inc slide_col
 bra @run
@blank:
 lda slide_col
 sta slide_rs
@grow:                   ; extend the run to a kept column or the 32-column screen edge
 inc slide_col
 lda slide_col
 cmp #64
 bcs @flush
 and #$001F
 beq @flush
 lda slide_cw
 bmi @grow
 lda slide_col
 sec
 sbc slide_c0
 and #$003F
 cmp slide_cw
 beq @flush
 bcc @flush
 bra @grow
@flush:
 lda slide_rs
 sta t2
 lda slide_r
 and #$001F
 sta t3
 lda #VRAM_BG1_MAP
 sta t4
 jsr TileAddr
 sta dmaq_arg_vaddr
 lda slide_col
 sec
 sbc slide_rs
 asl a
 sta dmaq_arg_len
 lda #SlideZero & $FFFF
 sta dmaq_arg_src
 A8
 lda #^SlideZero
 sta dmaq_arg_src+2
 A16
 jsl DmaQueueVram
 bra @run
@nextrow:
 inc slide_r
 lda slide_y1
 asl a
 cmp slide_r
 beq +
 bcs @row
+
 rts

; Build the HDMA table (back buffer of the flood's ch1 buffers): plain
; scroll above and below the band, scroll - slide_off inside it.
SlideTable:
 .ai16
 lda water_buf
 eor #$0280
 sta water_buf
 tax
 clc
 adc #WATER_TBL & $FFFF
 sta water_ptr
 ; HDMA line of a world y: y - cam_y (measured in snes9x), clamped to 0..225
 lda slide_y0
 asl a
 asl a
 asl a
 asl a
 jsr @line
 sta slide_r             ; band's first scanline
 lda slide_y1
 asl a
 asl a
 asl a
 asl a
 jsr @line
 sec
 sbc slide_r
 sta slide_rs            ; band height
 lda slide_r
 ldy bg1_hofs
 jsr @emit
 lda bg1_hofs
 sec
 sbc slide_off
 tay
 lda slide_rs
 jsr @emit
 lda #1                  ; the rest: plain scroll, then the end mark
 ldy bg1_hofs
 jsr @emit
 A8
 lda #0
 sta.l WATER_TBL,x
 A16
 rts
@line:
 sec
 sbc cam_y
 bpl +
 lda #0
+
 cmp #226
 bcc +
 lda #225
+
 rts
@emit:                   ; A lines (chunks of 127) of value Y
 sta slide_col
-
 lda slide_col
 beq +
 cmp #128
 bcc ++
 lda #127
++
 A8
 sta.l WATER_TBL,x
 A16
 inx
 tya
 sta.l WATER_TBL,x
 inx
 inx
 lda slide_col
 sec
 sbc #127
 bpl ++
 lda #0
++
 sta slide_col
 bra -
+
 rts

SlideZero:
 .dw 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
 .dw 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

OpSetPos:              ; actor x y
 jsr ScrActor
 jsr ScrFetch
 sta actor_tx,x
 asl a
 asl a
 asl a
 asl a
 sta actor_x,x
 jsr ScrFetch
 sta actor_ty,x
 asl a
 asl a
 asl a
 asl a
 sta actor_y,x
 stz actor_move,x
 clc
 rts
OpIfParty:             ; member addr
 jsr ScrFetch
 sta t0
 jsr ScrFetch16
 sta t1
 lda t0
 jsl PartyHas
 bcc +
 lda t1
 jmp ScrJumpTo
+
 clc
 rts
OpGameOver:
 jml GameOver
OpEnding:
 jml EndingSequence
OpLearn:               ; char art
 jsr ScrFetch
 sta t0
 jsr ScrFetch
 ldx t0
 jsl LearnArt
 clc
 rts
OpSpeed:               ; actor speed
 jsr ScrActor
 jsr ScrFetch
 sta actor_speed,x
 clc
 rts
OpRecalc:              ; re-evaluate NPC visibility conditions
 jsl RecheckNpcs
 clc
 rts
OpFlash:
 jsl ScreenFlash
 clc
 rts
OpCheckpoint:          ; Try Again restarts here, on this cell, with the state as it is now (p02b: the sluice)
 jsl CheckpointHere
 clc
 rts
OpRelight:             ; re-apply the map's light (a mirror turned: light.asm picks the beam state again)
 jsl LightRestore
 clc
 rts
OpStage:               ; sub-op, args: cutscene staging (field/stage.asm, bank $86)
 jsr ScrFetch
 jsl StageOp
 rts
ScrFetchL:             ; long entries for stage.asm
 jsr ScrFetch
 rtl
ScrActorL:             ; X = actor * 2 (self and follower resolved); A = X
 jsr ScrActor
 txa
 rtl
ActorSetFrameL:
 jsr ActorSetFrame
 rtl
OpSetLeader:           ; change player sprite to party leader's
 lda party
 and #$00FF
 tax
 lda PartyFieldSprite,x
 and #$00FF
 sta actor_gfx
 lda #$FFFF
 sta actor_upl
 ldx #0                  ; and the leader's colours: the player kept Mira's palette slot, so Osk at the
 jsl ActorPickPaletteL   ; Deep Clock wells wore her red and blue (cutscene review r13)
 clc
 rts

; Re-check spawn conditions of NPCs (hide those whose condition failed).
RecheckNpcs:
 php
 AI16
 ldx #2
-
 lda actor_flags,x
 beq +
 lda actor_mtype,x
 cmp #MT_CHEST
 beq +
 lda actor_cond,x
 jsl CheckCondition
 bcs +
 stz actor_flags,x
+
 inx
 inx
 cpx #NUM_ACTORS*2
 bne -
 plp
 rtl

; A frame during a script: no NPC wandering.
ScriptFrame:
 php
 AI16
 jsl CameraFollow
 jsl StreamMap
 jsl OamClear
 jsl FaceDraw
 jsl StageDraw          ; emote bubbles (stage.asm), in front of the actors
 jsl WalkTick           ; parallel walks (stage op walk): a step a frame under the dialogue
 jsl DrawActors
 jsl ClockFrame         ; the pendulums keep swinging (clockfx.asm)
 jsl StormTick          ; rain and lightning keep going while a script holds the field (storm.asm)
 lda rise_rate
 and #$0080
 beq +
 jsl RiseTick           ; `rise ROW RATE` with RATE 128+: the flood keeps rising under the script (the ending's tide)
+
 jsl AnimTick
 jsl WaitFrame
 plp
 rtl

ScreenFlash:
 php
 jsl HwPause             ; (LightRestore below brings the glow back)
 A8
 lda #$E7              ; add 7 of 31 (+56) via fixed colour: a lightning flash, not a white-out
                       ; (early-art r3: +40-60 on the top screen)
 sta coldata_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 lda #$33              ; BG1 BG2 OBJ backdrop: never BG3, the dialogue box stays as it is
 sta cgadsub_shadow
 stz cgwsel_shadow
 jsl WaitFrame
 jsl WaitFrame
 jsl WaitFrame
 jsl LightRestore
 jsl WaitFrame
 plp
 rtl

; ---------------------------------------------------------------------------
; Dialogue box
; ---------------------------------------------------------------------------
; The box's top row: TEXT_Y, or TEXT_Y_TOP while a script has said `boxtop on`
; (stage.asm; small rooms where the box would hide the actors).
TEXT_Y_TOP = 1
TextRowY:
 .ai16
 lda text_top
 beq +
 lda #TEXT_Y_TOP
 rts
+
 lda #TEXT_Y
 rts
TextArrowX:              ; X = bg3_buf offset of the box's bottom-right inner cell
 .ai16
 jsr TextRowY
 clc
 adc #TEXT_H-2
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc #TEXT_X+TEXT_W-2
 asl a
 tax
 rts

; Where a new box goes: text_mode 1 top, 2 bottom, 0 auto = while a script runs, the top if more actors
; stand where the bottom box would cover them (screen y TEXT_AUTO_Y..215; Mira counts twice) than where
; the top box would (screen y < 64); otherwise the bottom.
TEXT_AUTO_Y = 112
TextPlace:
 .ai16
 lda st_sky              ; the eyepiece circle (stage sky) fills the top: its box is always the bottom one
 bne @bottom
 lda text_mode
 beq @auto
 cmp #1
 beq @top
@bottom:
 stz text_top
 rts
@top:
 lda #1
 sta text_top
 rts
@auto:
 lda field_mode
 and #$00FF
 beq @bottom             ; (no script: a sign or NPC line keeps the bottom box)
 stz tp_low
 stz tp_high
 ldx #0                  ; every actor on screen: count who the bottom box and who the top box would cover
@one:
 lda actor_flags,x
 and #AF_ACTIVE
 beq @next
 lda actor_x,x
 sec
 sbc cam_x
 cmp #256
 bcs @next               ; off screen sideways
 lda actor_y,x
 sec
 sbc cam_y
 cmp #TEXT_AUTO_Y
 bcc @hi
 cmp #216
 bcs @next
 inc tp_low              ; under the bottom box
 cpx #0
 bne @next
 inc tp_low              ; (Mira counts double)
 bra @next
@hi:
 cmp #64
 bcs @next
 inc tp_high             ; under the top box
@next:
 inx
 inx
 cpx #NUM_ACTORS * 2
 bcc @one
 lda tp_low
 cmp tp_high
 beq @bottom
 bcs @top                ; more people under the bottom box than the top one
 bra @bottom

TextOpen:
 php
 AI16
 lda text_open
 bne @done
 phx
 phy
 jsr TextPlace
 ply
 plx
 lda #TEXT_X
 sta t0
 jsr TextRowY
 sta t1
 lda #TEXT_W
 sta t2
 lda #TEXT_H
 sta t3
 jsl DrawWindow
 lda #1
 sta text_open
@done:
 plp
 rtl

TextClose:
 php
 AI16
 jsl FaceOff
 lda text_open
 beq @done
 lda #TEXT_X
 sta t0
 jsr TextRowY
 sta t1
 lda #TEXT_W
 sta t2
 lda #TEXT_H
 sta t3
 jsl Bg3ClearRect
 stz text_open
 jsl WaitFrame
@done:
 plp
 rtl

TextClearInterior:
 php
 AI16
 lda #TEXT_X+1
 sta t0
 jsr TextRowY
 inc a
 sta t1
 lda #TEXT_W-2
 sta t2
 lda #TEXT_H-2
 sta t3
 jsl Bg3FillRect
 plp
 rtl

; Show string at [ptr0] in the dialogue box with a typewriter effect, in the
; variable-width font. $0A = new line, $0C = new page (wait + clear),
; $0E name $0F at a page start = speaker name in gold on its own line.
TEXT_CW = TEXT_W - 2            ; canvas: the window interior
TEXT_CH = TEXT_H - 2
TEXT_ARROW_TILE = VWF_TILE0 + (TEXT_CH - 1) * TEXT_CW + TEXT_CW - 1
TextShow:
 php
 A8
 lda inidisp_shadow      ; text after a fadeout: show it on black (BG3 only)
 bpl +
 lda #$04
 sta tm_shadow
 lda #$0F
 sta inidisp_shadow
 lda #1
 sta narr_mode
+
 AI16
 jsl TextOpen
 lda ptr0
 sta text_ptr
 lda ptr0+1
 sta text_ptr+1
 stz text_dsp
 jsr TextCanvas
 jsl VwfSync             ; the clear goes up whole (the NMI holds the map for it) before the page's header
                         ; changes the map: else the box kept the last face's hole while a narration page was
                         ; drawn in lag frames (cutscene review r10, the garbage in the portrait slot)
 jsr TextPageStart
 stz text_speed
 stz text_skip
@loop:
 jsr TextGetc
 beq @done
 cmp #$0A
 beq @nl
 cmp #$0C
 beq @page
 jsl VwfPutChar
 ; typewriter: cfg_msg frames a character (Options > Message speed; 0 = the
 ; whole page at once) unless A/B is held
 ; A or B pressed while it types finishes the page; a fresh press then turns it. A button still held from
 ; the last page's confirm no longer rushes this one (human playtest r2: "A both speeds up and advances",
 ; pages often appeared at once)
 lda text_skip
 bne @fast
 lda pad_pressed
 and #PAD_A | PAD_B
 beq +
 sta text_skip
 bra @fast
+
 lda cfg_msg
 and #$00FF
 beq @fast
 sta text_speed
@tw:
 jsl ScriptFrame
 lda pad_pressed
 and #PAD_A | PAD_B
 beq +
 sta text_skip
 bra @loop
+
 dec text_speed
 bne @tw
 bra @loop
@fast:
 ; a whole page drawn at once takes ~5 frames of glyph work: show it as it goes, a frame every 20 characters,
 ; so the name and face land first and the box never sits blank through the burst (cutscene review r12: blank
 ; pages, and a name over the old box map while the face waited)
 inc text_speed
 lda text_speed
 cmp #20
 bcc @loop
 stz text_speed
 jsl ScriptFrame
 bra @loop
@nl:
 lda vwf_x0
 sta vwf_x
 lda vwf_y
 clc
 adc vwf_pitch
 sta vwf_y
 bra @loop
@page:
 jsl TextWaitConfirm
 jsl ScriptFrame         ; the arrow's map cell goes up alone first: with the map in the same NMI only 48 canvas
                         ; tiles go up a frame, so for a frame the old page showed with its first 48 tiles blank
                         ; (the "half-line at the box top", cutscene review r9). Now the clear is one NMI (156 tiles)
 jsl VwfClear
 jsl VwfSync
 jsr TextPageStart
 stz text_speed
 stz text_skip
 bra @loop
@done:
 plp
 rtl

; Next character of the dialogue string (.ai16): A = byte, Z set at the end ($00).
; Strings are pair-compressed (tools/scriptc.py compress): a byte with a nonzero
; TextDict entry stands for two symbols, each a character or another code. The
; right-hand symbols wait on text_dstk while the left one is expanded. $00, $0C,
; $0E and $0F are never in a pair, so after a page break the stack is empty and
; TextPageStart can peek at [text_ptr] for the speaker header.
TextGetc:
 .ai16
 ldx text_dsp
 beq @stream
 dex
 stx text_dsp
 lda text_dstk,x
 and #$00FF
 bra @expand
@stream:
 lda [text_ptr]
 and #$00FF
 beq @out                 ; the end: leave text_ptr on the $00
 inc text_ptr
@expand:
 asl a
 tax
 lda.l TextDict,x         ; lo = left symbol, hi = right symbol
 beq @literal
 pha
 xba
 and #$00FF
 ldx text_dsp
 sep #$20
 sta text_dstk,x
 rep #$20
 inx
 stx text_dsp
 pla
 and #$00FF
 bra @expand
@literal:
 txa
 lsr a                    ; Z clear: literals are never 0
@out:
 rts

; Point the dialogue window interior at a fresh canvas.
TextCanvas:
 .ai16
 lda #TEXT_X+1
 sta t0
 jsr TextRowY
 inc a
 sta t1
 lda #TEXT_CW
 sta t2
 lda #TEXT_CH
 sta t3
 lda #TEXT_ATTR
 jsl VwfOpen
 rts

; New page: speaker header if the page starts with $0E (then a face byte,
; $FF = none: field/face.asm), then the pen at the first text line.
TextPageStart:
 .ai16
 lda #4
 sta vwf_x0
 lda [text_ptr]
 and #$00FF
 cmp #$0E
 beq @speaker
 jsr TextFaceOff
 jsr TextPenRows
 lda #0
 ldx #TEXT_ATTR
 jsl VwfRowAttr
 lda vwf_x0
 sta vwf_x
 lda #4
 sta vwf_y
 lda #13
 sta vwf_pitch
 rts
@speaker:
 inc text_ptr
 lda [text_ptr]          ; face byte (raw: never part of a pair)
 inc text_ptr
 and #$00FF
 cmp #$FF
 beq @noface
 sec
 sbc #$80                ; FACE_BASE (tools/scriptc.py)
 tax
 jsl StSpeaker           ; listeners turn to whoever is talking (stage.asm)
 lda narr_mode           ; over black (BG3 only): no face
 and #$00FF
 bne @noface
 ; the box's map goes up before the face: the face's OBJ shows the next frame, while a fresh window's map can
 ; wait several NMIs on the budget (cutscene review r24: a portrait floated with no box for up to 12 frames)
 phx
 lda #16
 pha
@boxup:
 lda bg3_dirty
 and #$00FF
 beq @boxsent
 jsl ScriptFrame
 pla
 dec a
 pha
 bne @boxup
@boxsent:
 pla
 plx
 txa
 jsl FaceShow
 jsl FaceHole
 lda #FACE_TEXT_X0
 sta vwf_x0
 bra @name
@noface:
 jsr TextFaceOff
@name:
 lda vwf_x0
 sta vwf_x
 stz vwf_y
-
 jsr TextGetc
 cmp #$0F
 beq +
 jsl VwfPutChar
 bra -
+
 jsr TextPenRows
 lda #0
 ldx #TEXT_ATTR | $0800  ; gold
 jsl VwfRowAttr
 lda vwf_x0
 sta vwf_x
 lda #11
 sta vwf_y
 lda #12
 sta vwf_pitch
 rts

; FaceOff for a page without a face. When a face was up, one frame for its map change (the hole closing) before
; the page is drawn: a whole page drawn at once runs over several frames with no upload, and the box showed the
; old face's hole all that time (cutscene review r10: garbage in the portrait slot, 9 times in Ch3-8)
TextFaceOff:
 .ai16
 lda face_cur
 beq @nof
 jsl FaceUnhole          ; the hole closes under the face first (r14): up to 4 frames for the map to go up
 lda #4
 pha
@up:
 jsl ScriptFrame
 lda bg3_dirty
 and #$00FF
 beq @sent
 pla
 dec a
 pha
 bne @up
@sent:
 pla
 jsl FaceOff
 jsl ScriptFrame
 rts
@nof:
 jsl FaceOff
 rts

TextPenRows:
 .ai16
 lda #TEXT_X+1
 sta t0
 jsr TextRowY            ; the box's top row (boxtop moves it to the top)
 inc a
 sta t1
 rts

; Show a bobbing gold arrow and wait for A (or B).
TextWaitConfirm:
 php
 AI16
 ; let a held button be released first
-
 jsl ScriptFrame
 lda pad_held
 and #PAD_A | PAD_B
 bne -
 stz t5
@wait:
 inc t5
 lda t5
 and #$0010
 beq +
 lda #TILE_ARROW2 | TEXT_ATTR | $0800
 bra @draw
+
 lda #TILE_ARROW | TEXT_ATTR | $0800
@draw:
 pha
 jsr TextArrowX
 pla
 sta bg3_buf,x
 A8
 lda #1
 sta bg3_dirty
 A16
 jsl ScriptFrame
 lda pad_pressed
 and #PAD_A | PAD_B
 beq @wait
 jsr TextArrowX
 lda #TEXT_ARROW_TILE | TEXT_ATTR
 sta bg3_buf,x
 A8
 lda #1
 sta bg3_dirty
 ; the arrow's removal reaches VRAM before anything clears the canvas: with the box map held back a frame by the
 ; NMI budget, the next page's cleared canvas showed under the old arrow, an empty page waiting for a press
 ; (cutscene review r17: 14 such frames). At most 3 frames.
 lda #3
 pha                     ; frame counter on the stack (ScriptFrame uses the temporaries)
-
 jsl ScriptFrame
 lda bg3_dirty
 beq +
 lda 1,s
 dec a
 sta 1,s
 bne -
+
 pla
 plp
 rtl

; Yes/No choice box above the dialogue window. Returns A = 0 yes, 1 no (Z flag).
; Drawn in the variable-width font like the dialogue beside it (UI review r1
; P2 #7), on its own canvas (VWF tiles 168-191); the dialogue canvas's pen
; state is saved and put back.
CHOICE_TILE = 168
; A = the Yes/No window's top row: inside the box (choice_val set) or just outside it, by the box's place.
ChoiceRow:
 .ai16
 lda choice_val
 beq @out
 lda #TEXT_Y + 1
 ldx text_top
 beq +
 lda #TEXT_Y_TOP + 1
+
 rts
@out:
 lda #13
 ldx text_top
 beq +
 lda #TEXT_Y_TOP + TEXT_H
+
 rts

; X = bg3_buf offset of the window's top-left cell (column 22, ChoiceRow).
ChoiceCell:
 .ai16
 jsr ChoiceRow
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc #22
 asl a
 tax
 rts

ChoiceYesNo:
 php
 AI16
 ; a one-line question that ends left of the window: the window goes inside the box, at its right end, not
 ; over the scene (cutscene review r8: a Yes/No window over the actors in the barracks). choice_val holds the
 ; choice until it is cleared below.
 stz choice_val
 lda vwf_y
 cmp #5
 bcs +
 lda vwf_x
 cmp #152
 bcs +
 inc choice_val
+
 ldx #0
-
 lda vwf_x,x             ; vwf_x .. vwf_base (16 words)
 pha
 inx
 inx
 cpx #vwf_base + 2 - vwf_x
 bne -
 ; the 8x6 cells under the window (inside the box: its border and text) go on the stack, then the flag
 jsr ChoiceCell
 ldy #6
@sv:
 lda bg3_buf,x
 pha
 lda bg3_buf+2,x
 pha
 lda bg3_buf+4,x
 pha
 lda bg3_buf+6,x
 pha
 lda bg3_buf+8,x
 pha
 lda bg3_buf+10,x
 pha
 lda bg3_buf+12,x
 pha
 lda bg3_buf+14,x
 pha
 txa
 clc
 adc #64
 tax
 dey
 bne @sv
 lda choice_val
 pha
 lda #22
 sta t0
 jsr ChoiceRow
 sta t1
 lda #8
 sta t2
 lda #6
 sta t3
 jsl DrawWindow
 stz vwf_mode
 lda #CHOICE_TILE
 sta vwf_base
 lda #23
 sta t0
 jsr ChoiceRow
 inc a
 sta t1
 lda #6
 sta t2
 lda #4
 sta t3
 lda #TEXT_ATTR
 jsl VwfOpen
 stz choice_val
@draw:
 lda #CHOICE_TILE
 sta vwf_base
 jsl VwfClear
 lda #11
 sta vwf_x0
 sta vwf_x
 lda #4
 sta vwf_y
 lda #14
 sta vwf_pitch
 lda #ChoiceYesText & $ffff
 sta ptr0
 A8
 lda #^ChoiceYesText
 sta ptr0+2
 A16
 jsl VwfPrintStr
 lda #3
 sta vwf_x
 lda choice_val
 beq +
 lda #14
+
 clc
 adc #4
 sta vwf_y
 lda #$7F                ; cursor glyph
 jsl VwfPutChar
@loop:
 jsl ScriptFrame
 lda pad_pressed
 and #PAD_UP | PAD_DOWN
 beq @nomove
 lda choice_val
 eor #1
 sta choice_val
 lda #SFX_CURSOR
 ldx #1
 jsl SpcSfx
 bra @draw
@nomove:
 lda pad_pressed
 and #PAD_A
 bne @pick
 lda pad_pressed
 and #PAD_B
 beq @loop
 lda #1
 sta choice_val
@pick:
 lda #SFX_CONFIRM
 ldx #1
 jsl SpcSfx
 lda choice_val
 sta t5                  ; the answer, while choice_val holds the window's place again
 pla
 sta choice_val
 lda #22
 sta t0
 jsr ChoiceRow
 sta t1
 lda #8
 sta t2
 lda #6
 sta t3
 jsl Bg3ClearRect
 jsr ChoiceCell          ; put back what was under the window, last row first
 txa
 clc
 adc #5 * 64
 tax
 ldy #6
@rs:
 pla
 sta bg3_buf+14,x
 pla
 sta bg3_buf+12,x
 pla
 sta bg3_buf+10,x
 pla
 sta bg3_buf+8,x
 pla
 sta bg3_buf+6,x
 pla
 sta bg3_buf+4,x
 pla
 sta bg3_buf+2,x
 pla
 sta bg3_buf,x
 txa
 sec
 sbc #64
 tax
 dey
 bne @rs
 A8
 lda #1
 sta bg3_dirty
 A16
 lda t5
 sta choice_val
 lda vwf_lo              ; keep this canvas's pending upload range
 sta t6
 lda vwf_hi
 sta t7
 ldx #vwf_base - vwf_x
-
 pla
 sta vwf_x,x
 dex
 dex
 bpl -
 lda t6
 sta vwf_lo
 lda t7
 sta vwf_hi
 lda choice_val
 plp
 cmp #0
 rtl

; draw cursor glyph at (t0,t1)
DrawCursorAt:
 .ai16
 lda t1
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc t0
 asl a
 tax
 lda #TILE_CURSOR | TEXT_ATTR
 sta bg3_buf,x
 A8
 lda #1
 sta bg3_dirty
 A16
 rts

ChoiceYesText:
 .db "Yes", $0A, "No", 0
