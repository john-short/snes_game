; ---------------------------------------------------------------------------
; Field mode: main loop, player control, camera, warps, interaction.
; ---------------------------------------------------------------------------

; Set up PPU for field mode (screen must be off).
FieldSetupPPU:
 php
 A8
 lda #$09              ; mode 1, BG3 priority
 sta BGMODE
 lda #((VRAM_BG1_MAP >> 8) & $FC) | $01     ; 64x32
 sta BG1SC
 lda #((VRAM_BG2_MAP >> 8) & $FC) | $01
 sta BG2SC
 lda #(VRAM_BG3_MAP >> 8) & $FC
 sta BG3SC
 stz bg3_alt             ; the BG3 map back at $4C00 (battle moved it)
 A16
 lda #1
 sta vwf_lo2             ; and no battle status tiles left to upload over it
 stz vwf_hi2
 A8
 lda #(VRAM_BG12_TILES >> 12) | ((VRAM_BG12_TILES >> 12) << 4)
 sta BG12NBA
 lda #VRAM_BG3_TILES >> 12
 sta BG34NBA
 lda #VRAM_OBJ_TILES >> 13      ; 8x8 / 16x16 sprites
 sta OBSEL
 lda #$17              ; BG1 BG2 BG3 OBJ
 sta tm_shadow
 stz ts_shadow
 stz cgwsel_shadow
 stz cgadsub_shadow
 plp
 rtl

; Enter a map: A = map id, (t0,t1) = player tile, t2 = direction.
; Screen is faded out by the caller; this fades in at the end.
FieldEnterMap:
 php
 AI16
 jsl ClockTickOff        ; art r12: no tick wave into the load (it lifted forced blank: garbled tiles)
 stz world_on            ; any field map: not on the world map (also after Try Again or a load)
 jsl StageReset          ; no beam, bubble, pan or tint carries over (stage.asm)
 pha
 lda t0
 sta warp_x
 lda t1
 sta warp_y
 lda t2
 sta warp_dir
 A8
 lda #$80
 sta inidisp_shadow
 jsl WaitFrame
 lda #$80
 sta INIDISP
 stz HDMAEN              ; art r12: no HDMA during the load (a channel writing INIDISP would lift forced blank)
 lda #$10
 sta hdmaen_shadow       ; window gradient on
 A16
 pla
 jsl LoadMap
 jsl ActorsClear
 jsl OamClear
 ; player = actor 0 using the party leader's sprite
 lda party
 and #$00FF
 tax
 lda PartyFieldSprite,x
 and #$00FF
 pha
 lda warp_x
 sta t0
 lda warp_y
 sta t1
 lda warp_dir
 sta t2
 pla
 ldx #0
 jsl ActorSpawn
 jsl SpawnMapNpcs
 jsl FollowSpawn         ; Hob behind the party (sight.asm)
 jsl CameraFollow
 jsl DrawFullScreen
 jsl Bg3Clear
 jsl DrawActors
 stz water_on            ; a flood belongs to one scene
 stz rise_rate
 jsl LightRestore
 jsr CheckpointSave
 ; music
 lda map_music
 beq +
 jsl SpcSwitchSong       ; a different song fades out first (the screen is dark)
+
 jsr EncResetCounter
 ; init script
 lda map_hdr
 sta ptr1
 lda map_hdr+1
 sta ptr1+1
 ldy #MH_INIT
 lda [ptr1],y
 beq +
 jsl RunScript
 ; take the checkpoint again with what the init script set (its "seen" flag), so
 ; Try Again does not replay an arrival scene (UI review r4 P2-5); not when the
 ; script asked for a warp (warp_x/y already name the next map's spot)
 lda warp_pending
 bne +
 jsr CheckpointSave
+
 lda #1
 sta stair_lock
 ; an init script that ended in `fadeout` + `warp` leaves the screen dark for the next map: lighting it here
 ; showed this map at full brightness for ~50 frames, then DoWarp faded it again (cutscene review r25: a double
 ; fade on 12 of 27 Ch8 map changes, most epilogue cuts)
 lda warp_pending
 bne +
 jsl FadeIn
+
 plp
 rtl

; Spawn NPCs from the map's NPC list into actors 1..
; entry: x, y, gfx, dir, mtype (5 bytes), cond (2), script (2)
SpawnMapNpcs:
 php
 AI16
 lda map_hdr
 sta ptr1
 lda map_hdr+1
 sta ptr1+1
 ldy #MH_NPCS
 lda [ptr1],y
 sta ptr2
 iny
 lda [ptr1],y
 sta ptr2+1
 lda [ptr2]
 and #$00FF
 sta spawn_left
 beq @done
 ldy #1
 ldx #2                ; actor index*2
@npc:
 phy
 ; condition
 tya
 clc
 adc #5
 tay
 lda [ptr2],y
 sta t4
 ply
 ; chests always spawn (their flag means "opened")
 phy
 tya
 clc
 adc #4
 tay
 lda [ptr2],y
 ply
 and #$00FF
 cmp #MT_CHEST
 beq +
 lda t4
 jsl CheckCondition
 bcc @skip
+
 lda [ptr2],y
 and #$00FF
 sta t0
 iny
 lda [ptr2],y
 and #$00FF
 sta t1
 iny
 lda [ptr2],y
 and #$00FF
 sta t6                ; gfx
 iny
 lda [ptr2],y
 and #$00FF
 sta t2
 iny
 lda [ptr2],y
 and #$00FF
 pha                   ; mtype
 iny
 lda t6
 jsl ActorSpawn
 pla
 bit #$0080            ; watch bit (mapc '+watch'): a guard with a sight cone (sight.asm)
 beq +
 and #$007F
 pha
 lda actor_flags,x
 ora #AF_WATCH
 sta actor_flags,x
 pla
+
 sta actor_mtype,x
 lda t4
 sta actor_cond,x
 lda actor_mtype,x
 cmp #MT_CHEST
 bne ++
 lda actor_flags,x
 ora #AF_FIXDIR
 sta actor_flags,x
 lda t4
 jsl TestFlag
 beq ++
 lda #1
 sta actor_dir,x
 phy
 jsr ActorSetFrame
 ply
++
 iny
 iny
 lda [ptr2],y
 sta actor_script,x
 iny
 iny
 inx
 inx
 bra @nextnpc
@skip:
 tya
 clc
 adc #9
 tay
@nextnpc:
 cpx #NUM_ACTORS*2
 bcs @done
 dec spawn_left
 bne @npc
@done:
 plp
 rtl

; Condition word in A: 0 = always; bit15 set = "flag clear"; else "flag set".
; Returns carry set if the condition holds.
CheckCondition:
 php
 AI16
 cmp #0
 beq @true
 bit #$8000
 bne @inv
 jsl TestFlag
 bne @true
 bra @false
@inv:
 and #$7FFF
 jsl TestFlag
 beq @true
@false:
 plp
 clc
 rtl
@true:
 plp
 sec
 rtl

; Flags: A = flag number. TestFlag returns Z clear if set (A nonzero).
TestFlag:
 php
 AI16
 phx
 jsr FlagAddr
 lda flags,x
 and t7
 and #$00FF
 plx
 plp
 cmp #0
 rtl
SetFlag:
 php
 AI16
 phx
 jsr FlagAddr
 A8
 lda flags,x
 ora t7
 sta flags,x
 A16
 plx
 plp
 rtl
ClearFlag:
 php
 AI16
 phx
 jsr FlagAddr
 A8
 lda t7
 eor #$FF
 and flags,x
 sta flags,x
 A16
 plx
 plp
 rtl
FlagAddr:
 .ai16
 pha
 and #$0007
 tax
 lda FlagBits,x
 and #$00FF
 sta t7
 pla
 lsr a
 lsr a
 lsr a
 tax
 rts

; Center the camera on the player, clamped to the map.
CameraFollow:
 php
 AI16
 phy
 lda actor_x
 ldy cam_lock            ; a scripted pan (stage op pan) holds the camera on cam_cx/cam_cy
 beq @free
 lda cam_cx
 bra @cx
@free:
 ldy map_id              ; the pendulum shaft: the camera sits halfway between the party and the pendulums'
 cpy #MAP_CLOCK_PENDULUM ; line, so a bob's whole arc stays on screen at every ledge (Ch8 art r4)
 bne @cx
 clc
 adc #PEND_CAM_X
 lsr a
@cx:
 sec
 sbc #120
 bpl +
 lda #0
+
 cmp cam_max_x
 bcc +
 lda cam_max_x
+
 sta cam_x
 lda actor_y
 ldy cam_lock
 beq +
 lda cam_cy
+
 sec
 sbc #104
 bpl +
 lda #0
+
 cmp cam_max_y
 bcc +
 lda cam_max_y
+
 sta cam_y
 lda cam_x
 sta bg1_hofs
 sta bg2_hofs
 lda cam_y
 dec a
 sta bg1_vofs
 sta bg2_vofs
 ply
 plp
 rtl

; One field frame: NPCs, camera, streaming, sprites, vblank.
FieldFrame:
 php
 AI16
 jsl NpcThink
 jsl CameraFollow
 jsl StreamMap
 jsl OamClear
 jsl FaceDraw            ; dialogue portrait first in OAM (face.asm)
 jsl StageDraw           ; emote bubbles (stage.asm)
 jsl DrawActors
 jsl ClockFrame          ; the Deep Clock's pendulums and tick (clockfx.asm)
 jsl StormTick           ; rain sprites and lightning (storm.asm)
 jsl RiseTick            ; a rising flood (water.asm, script op rise)
 jsl AnimTick
 jsl WaitFrame
 A16
 plp
 rtl

; ---------------------------------------------------------------------------
; Main field loop. Never returns (battles and menus are called from here).
; ---------------------------------------------------------------------------
FieldMain:
 AI16
@loop:
 lda dbg_script          ; test hook (tools/emu/stage_test.py pokes a script number + 1)
 beq +
 stz dbg_script
 dec a
 jsl RunScript
+
 jsl PlayerControl
 jsl FieldFrame
 jsl BeamCheck           ; the yard searchlight (beam.asm)
 jsl SightCheck          ; guards who watch (sight.asm)
 jsl ClockCheck          ; a pendulum reaching the player (clockfx.asm)
 lda warp_pending
 beq @loop
 stz warp_pending
 jsl DoWarp
 bra @loop

; Handle input for the player (actor 0).
TURN_HOLD = 7            ; frames a new direction must be held from a standstill before Mira walks
STAIR_HOLD = 24          ; the same for the first turn after a warp (stair_lock, set in DoWarp)
PlayerControl:
 php
 AI16
 ldx #0
 lda actor_move
 beq @idle
 ; continuing a step: walk or run (B) at this frame's speed
 jsr PlayerSpeed
 ; A pressed in the second half of a step counts when the step ends
 lda actor_move
 cmp #A_BUF_PX + 1
 bcs +
 lda pad_pressed
 and #PAD_A
 tsb a_buf
+
 ldx #0
 jsl ActorStep
 bcc @done
 jsl PlayerArrived
 ; keep walking smoothly if a direction is still held
 lda warp_pending
 beq +
 stz a_buf               ; a press buffered into a doorway is not for the next room
 bra @done
+
 bra @idle2
@idle:
 lda #1
 sta walk_stand
 bra @input
@idle2:
 stz walk_stand          ; arrived with a direction still held: keep walking, no turn pause
@input:
 jsr PlayerSlide         ; on ice: carried on, no input
 bcs @done
 lda pad_pressed
 and #PAD_A
 ora a_buf
 beq @nointeract
 stz a_buf
 stz bump_dir
 jsl PlayerInteract
 bra @done
@nointeract:
 lda pad_pressed
 and #PAD_START | PAD_X
 beq @nomenu
 jsl OpenFieldMenu
 bra @done
@nomenu:
 lda pad_held
 and #PAD_DOWN
 beq +
 lda #0
 bra @move
+
 lda pad_held
 and #PAD_UP
 beq +
 lda #1
 bra @move
+
 lda pad_held
 and #PAD_LEFT
 beq +
 lda #2
 bra @move
+
 lda pad_held
 and #PAD_RIGHT
 beq @nodir
 lda #3
@move:
 ; From a standstill a new direction only turns Mira in place; she walks once it
 ; has been held TURN_HOLD frames (playtest: a light tap stepped a whole cell).
 ; The facing direction, or a held direction at the end of a step, walks at once.
 ldy walk_stand
 beq @go
 cmp actor_dir
 beq @same
 sta actor_dir
 ldx #0
 jsr ActorSetFrame
 lda #TURN_HOLD
 ldy stair_lock          ; first turn after a warp: hold longer before walking, so a slip on a touch pad
 beq +                   ; doesn't carry her straight back up the stairs she came down (playtest r2)
 lda #STAIR_HOLD
+
 sta walk_hold
 bra @done
@same:
 ldy walk_hold
 beq @go
 dec walk_hold
 bra @done
@nodir:
 stz walk_hold
 stz bump_dir
 bra @done
@go:
 sta t6                  ; the direction (ActorTryMove clobbers t0/t1)
 jsl ActorTryMove
 bcs @bump
 stz bump_dir
 stz stair_lock
 ; first frame of the step
 jsr PlayerSpeed
 jsl FollowStep          ; the follower takes the cell just left (sight.asm)
 ldx #0
 jsl ActorStep
@done:
 plp
 rtl
@bump:
 ; walking into something: one soft knock per bump (not every frame held), and
 ; Mira walks in place against it, so a press never goes unanswered
 lda t6
 inc a
 cmp bump_dir
 beq +
 sta bump_dir
 lda #SFX_BUMP
 ldx #0
 jsl SpcSfx
+
 ldx #0
 inc actor_anim
 lda #1
 sta actor_move          ; ActorSetFrame shows a walk pose only while moving
 jsr ActorSetFrame
 stz actor_move
 plp
 rtl

; This frame's step for the player (and the follower, which keeps pace): walk WalkTab
; (1,1,2 = 12 frames a cell), run with B RunTab (2,3 = about 6). Constants so a
; playtest can try another feel: WalkTab .db 1 is 16 frames a cell, .db 2 the old 8.
WALK_N = 3
RUN_N = 2
A_BUF_PX = 8                ; an A press with this many px of the step left (or fewer) is kept
WalkTab: .db 1, 1, 2
RunTab:  .db 2, 3
PlayerSpeed:
 .ai16
 lda walk_ph
 inc a
 cmp #6                      ; a multiple of WALK_N and RUN_N
 bcc +
 lda #0
+
 sta walk_ph
 lda pad_held
 and #PAD_B
 bne @run
 lda walk_ph
-
 cmp #WALK_N
 bcc +
 sbc #WALK_N
 bra -
+
 tax
 lda.l WalkTab,x
 bra @set
@run:
 lda walk_ph
-
 cmp #RUN_N
 bcc +
 sbc #RUN_N
 bra -
+
 tax
 lda.l RunTab,x
@set:
 and #$00FF
 sta actor_speed
 ldx follow_slot
 beq +
 sta actor_speed,x
+
 ldx #0
 rts

; Sliding ice: if the player stands on an MT_ICE cell and the next cell in
; the facing direction is free, start another step that way (fast, input
; ignored). Carry set = a slide step started. Runs from PlayerControl's idle
; path, so it also resumes a slide after a fight or a trigger script.
PlayerSlide:
 .ai16
 lda actor_tx
 sta t0
 lda actor_ty
 sta t1
 jsl MapGet
 tax
 lda mt_attr,x
 and #MT_ICE
 beq @no
 ldx #0
 lda actor_dir
 jsl ActorTryMove
 bcs @no
 lda #4
 sta actor_speed
 jsl FollowStep
 ldx #0
 jsl ActorStep
 sec
 rts
@no:
 ldx #0
 clc
 rts

; Player finished a step: warps, triggers, encounters.
PlayerArrived:
 php
 AI16
 inc step_count
 ; warps
 lda map_hdr
 sta ptr1
 lda map_hdr+1
 sta ptr1+1
 ldy #MH_WARPS
 lda [ptr1],y
 sta ptr2
 iny
 lda [ptr1],y
 sta ptr2+1
 lda [ptr2]
 and #$00FF
 beq @nowarp
 sta t5
 ldy #1
@warp:
 lda [ptr2],y
 and #$00FF
 cmp actor_tx
 bne @nextw
 iny
 lda [ptr2],y
 dey
 and #$00FF
 cmp actor_ty
 bne @nextw
 ; found: dest map (2), x, y, dir
 iny
 iny
 lda [ptr2],y
 sta warp_map
 iny
 iny
 lda [ptr2],y
 and #$00FF
 sta warp_x
 iny
 lda [ptr2],y
 and #$00FF
 sta warp_y
 iny
 lda [ptr2],y
 and #$00FF
 sta warp_dir
 lda #1
 sta warp_pending
 plp
 rtl
@nextw:
 tya
 clc
 adc #7
 tay
 dec t5
 bne @warp
@nowarp:
 ; touch triggers: x, y, cond(2), script(2)
 ldy #MH_TRIGS
 lda [ptr1],y
 sta ptr2
 iny
 lda [ptr1],y
 sta ptr2+1
 lda [ptr2]
 and #$00FF
 beq @notrig
 sta t5
 ldy #1
@trig:
 lda [ptr2],y
 and #$00FF
 cmp actor_tx
 bne @nextt
 iny
 lda [ptr2],y
 dey
 and #$00FF
 cmp actor_ty
 bne @nextt
 iny
 iny
 lda [ptr2],y
 jsl CheckCondition
 dey
 dey
 bcc @nextt
 iny
 iny
 iny
 iny
 lda [ptr2],y
 jsl RunScript
 plp
 rtl
@nextt:
 tya
 clc
 adc #6
 tay
 dec t5
 bne @trig
@notrig:
 ; random encounters
 jsl CheckEncounter
 plp
 rtl

; A pressed: talk to the actor or sign in front of the player.
PlayerInteract:
 php
 AI16
 lda actor_dir
 asl a
 tay
 lda actor_tx
 clc
 adc DirDX,y
 sta t0
 lda actor_ty
 clc
 adc DirDY,y
 sta t1
 jsr FindActorAt
 bcs @actor
 ; counter: look one tile further
 jsl MapGet
 tax
 lda mt_attr,x
 and #MT_COUNTER
 beq @signs
 lda actor_dir
 asl a
 tay
 lda t0
 clc
 adc DirDX,y
 sta t0
 lda t1
 clc
 adc DirDY,y
 sta t1
 jsr FindActorAt
 bcs @actor
@signs:
 lda map_hdr
 sta ptr1
 lda map_hdr+1
 sta ptr1+1
 ldy #MH_SIGNS
 lda [ptr1],y
 sta ptr2
 iny
 lda [ptr1],y
 sta ptr2+1
 lda [ptr2]
 and #$00FF
 beq @none
 sta t5
 ldy #1
@sign:
 lda [ptr2],y
 and #$00FF
 cmp t0
 bne @nexts
 iny
 lda [ptr2],y
 dey
 and #$00FF
 cmp t1
 bne @nexts
 iny
 iny
 lda [ptr2],y
 jsl RunScript
 bra @none
@nexts:
 iny
 iny
 iny
 iny
 dec t5
 bne @sign
@none:
 plp
 rtl
@actor:
 ; X = actor*2: face the player and run its script
 lda actor_script,x
 beq @none
 sta t6
 lda actor_flags,x
 and #AF_FIXDIR
 bne +
 lda actor_dir
 eor #$0001            ; down<->up, left<->right
 sta actor_dir,x
 jsr ActorSetFrame
+
 stx scr_actor
 lda t6
 jsl RunScript
 plp
 rtl

; Find an active actor (other than the player) whose tile is (t0,t1).
; Carry set and X = actor*2 if found.
FindActorAt:
 .ai16
 ldx #2
-
 lda actor_flags,x
 and #AF_ACTIVE
 beq +
 lda actor_tx,x
 cmp t0
 bne +
 lda actor_ty,x
 cmp t1
 bne +
 sec
 rts
+
 inx
 inx
 cpx #NUM_ACTORS*2
 bne -
 clc
 rts

; Perform the pending warp with a fade.
DoWarp:
 php
 AI16
 lda warp_map
 cmp #MAP_WORLD
 bne +
 jsl FadeOut
 jml WorldEnter          ; the sand-yacht world map (world.asm): never returns
+
 lda #SFX_WARP              ; doors, stairs and ladders (audio review: warps were silent)
 ldx #0
 jsl SpcSfx
 jsl FadeOut
 lda warp_x
 sta t0
 lda warp_y
 sta t1
 lda warp_dir
 sta t2
 lda warp_map
 jsl FieldEnterMap
 plp
 rtl

; Party member -> field sprite id
PartyFieldSprite:
 .db SPR_MIRA, SPR_OSK, SPR_PELL, SPR_TAMSIN

; Rebuild the field display after a battle (screen is off): PPU setup,
; tileset, palettes, tilemaps, sprites, music. Fades in.
BattleExitToField:
 php
 AI16
 jsl FieldSetupPPU
 lda #$FFFF
 sta bg3_vofs
 stz bg3_hofs
 jsl LoadTileset
 jsl SprPalRefresh
 jsl Bg3Clear
 ldx #0
 lda #$FFFF
-
 sta actor_upl,x
 inx
 inx
 cpx #NUM_ACTORS*2
 bne -
 jsl CameraFollow
 jsl DrawFullScreen
 jsl OamClear
 jsl DrawActors
 ; (the victory fanfare already faded with the picture: StartBattle starts SpcFade before FadeOut)
 lda #0
 sta spc_song            ; force the map song to restart
 lda after_song          ; a scripted battle's next song (script.asm OpBattle)
 bne +
 lda map_music
 beq ++
+
 jsl SpcPlaySong
++
 stz after_song
 jsl LightRestore
 jsl FadeIn
 plp
 rtl

; Script op `checkpoint`: the checkpoint is taken now, at the player's own cell (a lever turned mid-map must
; survive a game over: playtest p02b lost the drained sluice to "Try Again").
CheckpointHere:
 php
 AI16
 lda warp_x
 pha
 lda warp_y
 pha
 lda warp_dir
 pha
 lda actor_tx
 sta warp_x
 lda actor_ty
 sta warp_y
 lda actor_dir
 sta warp_dir
 jsr CheckpointSave
 pla
 sta warp_dir
 pla
 sta warp_y
 pla
 sta warp_x
 plp
 rtl

; Remember the game state as the player enters a map, so that "Try Again"
; on the game-over screen can restart from this map's entrance.
CheckpointSave:
 .ai16
 phb
 ldx #save_start
 ldy #CHECKPOINT & $FFFF
 lda #save_end - save_start - 1
 mvn $00, $7E
 plb
 lda map_id
 sta.l CHECKPOINT + save_map - save_start
 lda warp_x
 sta.l CHECKPOINT + save_x - save_start
 lda warp_y
 sta.l CHECKPOINT + save_y - save_start
 lda warp_dir
 sta.l CHECKPOINT + save_dir - save_start
 rts

; After each step: count down to a random encounter from the map's group.
CheckEncounter:
 php
 AI16
 lda enc_table
 beq @no
 lda map_flags           ; map flag 'early' (4096): no random fights once Chapter 6 is over
 and #$1000              ; (Ch7 walks back through Gull Cave at L40, review whole-game r1)
 beq +
 lda #F_CH6_END
 jsl TestFlag
 bne @no
+
 lda map_flags
 and #$0001
 bne @count
 ; only on tiles marked ENCOUNT
 lda actor_tx
 sta t0
 lda actor_ty
 sta t1
 jsl MapGet
 tax
 lda mt_attr,x
 and #MT_ENCOUNT
 beq @no
@count:
 lda enc_counter
 beq +
 dec enc_counter
 bne @no
+
 jsr EncResetCounter
 ; formation = group list [rand(count)]
 lda enc_table
 asl a
 tax
 lda.l EncGroupTable,x
 sta ptr0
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
 jsl StartBattle
 cmp #1
 bne @no
 jml GameOver
@no:
 plp
 rtl

; jsl entry: a full random-encounter count after a scripted fight
EncResetLong:
 php
 AI16
 jsr EncResetCounter
 plp
 rtl

; enc_counter = 12 + rand(20) steps (twice that on a map flagged encrare, 2048)
EncResetCounter:
 .ai16
 lda #20
 jsl RandRange
 clc
 adc #12
 sta enc_counter
 lda map_flags
 and #$0800
 beq +
 asl enc_counter
+
 rts
