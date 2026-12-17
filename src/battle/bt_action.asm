; ---------------------------------------------------------------------------
; Battle actions: enemy AI, turn execution, damage and healing.
; ---------------------------------------------------------------------------

; Enemy X picks an action from its AI table (ai2 below half HP).
BtEnemyChoose:
 .ai16
 phx
 lda b_ai,x
 sta ptr0
 lda b_ai2,x
 beq +
 lda b_mhp,x
 lsr a
 cmp b_hp,x
 bcc +
 lda b_ai2,x
 sta ptr0
 lda b_flags,x            ; the first time: show the change before it acts on it (onboarding B4)
 and #BF_PHASE
 bne +
 lda b_flags,x
 ora #BF_PHASE
 sta b_flags,x
 and #BF_BOSS             ; a boss shows the change; anyone else takes its ai2's first entry once, at once
 bne ++                   ; (the Brine Slime drinks a Tonic the first time it's under half: onboarding B3)
 lda #$0088
 sta ptr0+2
 ldy #0
 bra @chosen
++
 jsr BtPhaseSignal
 lda b_ai2,x
 sta ptr0
+
 lda #$0088
 sta ptr0+2
 ; total weight
 ldy #0
 stz t0
-
 lda [ptr0],y
 and #$00FF
 beq +
 clc
 adc t0
 sta t0
 iny
 iny
 bra -
+
 lda t0
 jsl RandRange
 sta t1
 ldy #0
-
 lda [ptr0],y
 and #$00FF
 sta t0
 lda t1
 sec
 sbc t0
 bmi +
 sta t1
 iny
 iny
 bra -
+
@chosen:
 iny
 lda [ptr0],y
 and #$00FF
 ldy dbg_eart            ; test hook (tools/emu/fx_shots.py --enemy-art): one Art for every enemy
 beq +
 tya
+
 plx
 cmp #0
 bne @art
 lda #CMD_FIGHT
 sta b_cmd,x
 jsr BtRandomPartyTarget
 sta b_target,x
 rts
@art:
 dec a
 sta b_arg,x
 jsr BtAllAsleepFor       ; a sleep Art on a party that is all asleep already: attack instead (repeated
 bcc +                    ; "fast asleep" boxes and MISS over the z's, FX review r10 P2-4)
 lda #CMD_FIGHT
 sta b_cmd,x
 jsr BtRandomPartyTarget
 sta b_target,x
 rts
+
 lda #CMD_ART
 sta b_cmd,x
 lda b_arg,x
 asl a
 asl a
 asl a
 phx
 tax
 lda.l ArtTable+AR_TARGET,x
 and #$00FF
 plx
 cmp #1
 bne +
 lda #TGT_ALL_PARTY
 sta b_target,x
 rts
+
 cmp #4
 bne +
 txa
 lsr a
 sta b_target,x
 rts
+
 cmp #5                  ; 'ally': a living fellow enemy (maybe itself): Tend on undead burns
 bne +
 jsr BtRandomEnemyTarget
 sta b_target,x
 rts
+
 jsr BtRandomPartyTarget
 sta b_target,x
 rts

; Carry set if Art b_arg,x (enemy X) puts to sleep and every living party member is asleep. Keeps X.
BtAllAsleepFor:
 .ai16
 phx
 lda b_arg,x
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_STATUS,x
 and #$00FF
 cmp #2
 bne @no
 ldx #NB_PARTY*2-2
-
 lda b_flags,x
 and #BF_ALIVE
 beq +
 lda b_status,x
 and #ST_SLEEP
 beq @no
+
 dex
 dex
 bpl -
 plx
 sec
 rts
@no:
 plx
 clc
 rts

; Enemy X turns to its second AI table (half HP, e.g. the Hermit King's Rally Cry): a visible change with no
; words (onboarding B4). The stage swells red while it shudders and rumbles (FX_PHASE). Keeps X.
BtPhaseSignal:
 .ai16
 phx
 jsr BtSharesLines        ; (not when its band holds a neighbour: the scroll would split it, playtest p02b)
 bcs +
 lda #36                  ; it shudders while the stage swells red (FX_PHASE: no white flash, which read as a
 sta b_shk,x              ; hit with a missing number, FX review r12 P1-4)
+
 lda 1,s
 sta fx_slot              ; FX_PHASE tints the boss itself (FX review r17 P2-4: the red stage read as a glitch)
 lda #SFX_CLASH
 ldx #0
 jsl SpcSfx
 lda #FX_PHASE
 jsl FxHitScript
 jsl FxStart
 jsr BtFxWait
 plx
 rts

; A = random living party slot (0-2).
BtRandomPartyTarget:
 .ai16
 phx
 lda #16
 sta bt_try
-
 lda #NB_PARTY
 jsl RandRange
 asl a
 tax
 lda b_flags,x
 and #BF_ALIVE
 beq -
 dec bt_try
 bmi +
 lda b_status,x          ; swallowed: out of reach (unless nobody else is)
 and #ST_SWALLOW
 bne -
+
 txa
 lsr a
 plx
 rts

; A = random living enemy slot.
BtRandomEnemyTarget:
 .ai16
 phx
-
 lda #4
 jsl RandRange
 clc
 adc #SLOT_ENEMY
 asl a
 tax
 lda b_flags,x
 and #BF_ALIVE
 beq -
 txa
 lsr a
 plx
 rts

; Execute the turn of battler bt_cur.
BtDoTurn:
 .ai16
 ldx bt_cur
 lda b_flags,x
 and #BF_ALIVE
 bne +
 rts
+
 lda b_cmd,x
 cmp #CMD_NONE
 bne +
 lda b_status,x
 and #ST_SLEEP
 bne @asleep
 rts
+
 lda b_status,x
 and #ST_SLEEP
 beq @awake
@asleep:
 ; 1 in 3 chance to wake each turn
 lda #3
 jsl RandRange
 ldx bt_cur
 cmp #0
 bne +
 lda b_status,x
 and #~ST_SLEEP
 sta b_status,x
 jsr MsgClear
 txa
 jsr MsgName
 LPTR StrWakes, ptr0
 jsr MsgStr
 bra @say
+
 jsr MsgClear
 txa
 jsr MsgName
 LPTR StrAsleep, ptr0
 jsr MsgStr
@say:
 jsr MsgShow
 lda #40
 jsr BtWait
 jsr MsgHide
 jsr BtDrawStatus
 rts
@awake:
 lda b_buff,x
 and #~BU_GUARD
 sta b_buff,x
 lda b_cmd,x
 asl a
 tax
 jmp (@cmds,x)
@cmds:
 .dw BtActFight, BtActArt, BtActItem, BtActGuard, BtActRun, BtActSing

StrWakes:  .db " wakes up!", 0
StrAsleep: .db " is fast asleep.", 0

; Target list from b_target of bt_cur; retargets dead single targets.
; bt_tgtrevive nonzero allows KO targets (revive).
BtBuildTargets:
 .ai16
 stz bt_ntargets
 ldx bt_cur
 lda b_target,x
 cmp #TGT_ALL_ENEMIES
 bne +
 ldx #SLOT_ENEMY*2
 ldy #NB*2
 bra @all
+
 cmp #TGT_ALL_PARTY
 bne @single
 ldx #0
 ldy #NB_PARTY*2
@all:
 sty t0
-
 lda b_flags,x
 and #BF_ALIVE
 beq +
 jsr @add
+
 inx
 inx
 cpx t0
 bcc -
 rts
@single:
 asl a
 tax
 lda bt_kind
 cmp #AK_REVIVE
 bne +
 lda b_flags,x
 and #BF_PRESENT
 beq @none
 bra @add
+
 lda b_flags,x
 and #BF_ALIVE
 bne @add
 ; retarget: same side, random living
 cpx #SLOT_ENEMY*2
 bcs +
 jsr BtRandomPartyTarget
 bra ++
+
 jsr BtRandomEnemyTarget
++
 asl a
 tax
@add:
 ldy bt_ntargets
 tya
 asl a
 tay
 txa
 sta bt_targets,y
 inc bt_ntargets
@none:
 rts

; Announce "<name>: <text>" where A = art id (or $FFFF for none)
BtAnnounceArt:
 .ai16
 pha
 jsr BtM7Punch
 jsr MsgClear
 lda bt_cur
 jsr MsgName
 LPTR StrColon, ptr0
 jsr MsgStr
 pla
 jsr MsgArtName
 jsr MsgShow
 jmp BtM7TellHold
StrColon: .db ": ", 0

; The Warden's face winds up (BtM7Punch started its eye swell): hold the caption 20 frames with a low rumble
; before it strikes (sprite review r6 P1: no reader saw the old tell). Nothing otherwise.
BtM7TellHold:
 .ai16
 lda.l M7_EYET
 beq +
 lda #SFX_RUMBLE
 ldx #1
 jsl SpcSfx
 lda #20
 jsr BtWait
+
 ldx bt_cur
 rts

; ---- Fight ----
BtActFight:
 .ai16
 lda #AK_PHYS
 sta bt_kind
 lda #100
 sta bt_power
 stz bt_elem
 stz bt_stat
 jsr BtBuildTargets
 lda bt_ntargets
 bne +
 rts
+
 jsr BtPreRollMiss       ; a miss shows no hit flash (sprite review r9)
 ldx bt_cur
 cpx #SLOT_ENEMY*2
 bcc +
 ; enemies announce their attack (the Warden's face winds up for plain blows too: sprite review r7 P1)
 jsr BtM7Punch
 jsr MsgClear
 lda bt_cur
 jsr MsgName
 LPTR StrAttacks, ptr0
 jsr MsgStr
 jsr MsgShow
 jsr BtM7TellHold
+
 ; the hit lands on the impact frame (BtAttackAnim calls BtImpact): sprite review r8 (3/3) saw Corvane's 160
 ; come up ~20 frames after the blow, once the lunge had eased home
 lda #1
 sta.l BT_HITNOW
 jsr BtAttackAnim
 lda.l BT_HITNOW         ; (still set: no impact point was reached)
 beq +
 jsr BtResolveAll
+
 lda #0
 sta.l BT_HITNOW
 jmp BtActionEnd
StrAttacks: .db " attacks!", 0

; ---- Art ----
BtActArt:
 .ai16
 ldx bt_cur
 lda b_arg,x
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_KIND,x
 and #$00FF
 sta bt_kind
 lda.l ArtTable+AR_POWER,x
 sta bt_power
 lda.l ArtTable+AR_ELEM,x
 and #$00FF
 sta bt_elem
 lda.l ArtTable+AR_STATUS,x
 and #$00FF
 sta bt_stat
 lda.l ArtTable+AR_LP,x
 and #$00FF
 ldx bt_cur
 cpx #SLOT_ENEMY*2
 bcs @paid
 ; party pays LP (re-check: may have dropped since choosing)
 cmp b_lp,x
 beq +
 bcc +
 jsr MsgClear
 LPTR StrNoLP, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #40
 jsr BtWait
 jmp BtActionEnd
+
 sta t0
 lda b_lp,x
 sec
 sbc t0
 sta b_lp,x
 lda b_status,x
 and #ST_SILENCE
 beq @paid
 jsr MsgClear
 txa
 jsr MsgName
 LPTR StrCantCast, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #40
 jsr BtWait
 jmp BtActionEnd
@paid:
 ldx bt_cur
 lda b_arg,x
 jsr BtAnnounceArt
 ldx bt_cur               ; the LP spent shows with the caption, not when the hit lands (FX review r8 P2-2)
 cpx #SLOT_ENEMY*2
 bcs +
 jsr BtDrawStatus
+
 jsr BtBuildTargets
 lda bt_ntargets
 bne +
 lda #30
 jsr BtWait
 jmp BtActionEnd
+
 jsr BtPreRollMiss       ; a physical Art's misses are known before its script flashes the targets
 ; every art plays its own effect script (an enemy lunges into it in BtCastAnim; a hero's script carries its
 ; wind-up and strike poses). A physical enemy Art once ran BtAttackAnim first too: since its plain hit grew a
 ; thrown shot and a spark (PR 226/236) that was a whole plain attack with no number before the Art (FX review
 ; r13 P2-8: the Hook Arm's Pendulum threw a bob and sparked on a hero, then swung)
 lda #0
 sta.l BT_FXIMP
 jsr BtCastAnim
 lda.l BT_FXIMP           ; (2: its 'impact' op resolved it already)
 cmp #2
 beq +
@go:
 jsr BtResolveAll
+
 lda #0
 sta.l BT_FXIMP
 jmp BtActionEnd

StrNoLP:     .db "Not enough LP!", 0
StrCantCast: .db " can't use Arts!", 0

; ---- Item ----
BtActItem:
 .ai16
 ldx bt_cur
 lda b_arg,x
 tay
 lda inventory,y
 and #$00FF
 bne +
 jsr MsgClear
 LPTR StrNoItem, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #40
 jsr BtWait
 jmp BtActionEnd
+
 tya
 ldx #1
 jsl RemoveItem
 ; announce
 jsr MsgClear
 lda bt_cur
 jsr MsgName
 LPTR StrUses, ptr0
 jsr MsgStr
 ldx bt_cur
 lda b_arg,x
 jsr MsgItemName
 jsr MsgShow
 ; map item kind to an effect
 ldx bt_cur
 lda b_arg,x
 asl a
 asl a
 asl a
 tax
 lda.l ItemTable+IT_POWER,x
 sta bt_power
 stz bt_elem
 stz bt_stat
 lda.l ItemTable+IT_KIND,x
 and #$00FF
 asl a
 tax
 jmp (@kinds,x)
@kinds:
 .dw @hp, @lp, @revive, @cure, @escape, @damage, @full
@hp:
 lda #AK_HEAL
 sta bt_kind
 lda #$8000              ; fixed amount (no stat scaling)
 tsb bt_power
 bra @go
@lp:
 lda #8                  ; special kind: restore LP
 sta bt_kind
 bra @go
@revive:
 lda #AK_REVIVE
 sta bt_kind
 bra @go
@cure:
 lda #9                  ; special: cure status
 sta bt_kind
 bra @go
@escape:
 ldx bt_cur
 lda #CMD_RUN
 sta b_cmd,x
 lda bt_bflags
 and #$0001
 bne +
 lda #2
 sta bt_result
+
 jmp BtActionEnd
@damage:
 lda #AK_MAGIC
 sta bt_kind
 lda #$8000
 tsb bt_power
 ldx bt_cur              ; element from the item's p2 byte (Storm Jar storm,
 lda b_arg,x             ; Firecracker fire; gamedata.DAMAGE_ELEM)
 jsr BtItemP2
 sta bt_elem
 bra @go
@full:
 lda #10                 ; special: full restore
 sta bt_kind
@go:
 jsr BtBuildTargets
 lda bt_ntargets
 bne +
 jmp BtActionEnd
+
 jsr BtCastAnim
 jsr BtResolveAll
 jmp BtActionEnd

StrNoItem: .db "None left!", 0
StrUses:   .db ": ", 0         ; "Mira: Tonic", same style as arts

; ---- Guard ----
BtActGuard:
 .ai16
 ldx bt_cur
 lda b_buff,x
 ora #BU_GUARD
 sta b_buff,x
 jsr MsgClear
 txa
 jsr MsgName
 LPTR StrGuards, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #30
 jsr BtWait
 jmp BtActionEnd
StrGuards: .db " stands guard.", 0

; ---- Sing (the Warden's last phase, RULE_SING; CH8_ENDING.md 7.2) ----
; Mira sings the next verse: the Keeper's Song gains a layer (keeper_v1-4), the
; verse's pages (lyrics, the hold line, Orla's answer) are shown one by one,
; and a kept light rises out of Orla. After the fourth verse she fades and
; BtCheckEnd ends the fight (bt_verse = 4).
; keeper_v1's channels still muted after verse 2, 3, 4 (bit c-1 = MML channel c)
SingMutes: .dw $00F0, $00E0, $0000

BtActSing:
 .ai16
 ldx bt_cur
 lda #POSE_CAST
 sta b_pose,x
 lda bt_verse
 inc a
 sta bt_verse
 cmp #2                  ; verse 1: the first layer is already playing (the formation's song)
 bcc +
 dec a
 asl a
 tax
 lda.l SingMutes-2,x     ; the layers still muted after this verse (keeper_v1 #mute)
 jsl SpcMute
+
 lda #SFX_SHIMMER
 ldx #1
 jsl SpcSfx
 lda bt_verse
 dec a
 asl a
 tax
 lda.l SingVerses,x
 sta bt_temp+4           ; this verse's page list
@page:
 lda bt_temp+4
 sta ptr0
 lda #^SingVerses
 sta ptr0+2
 lda [ptr0]
 beq @pages_done
 sta ptr0
 ; Orla's faces (painted.POSES warden_boss:song#1/#2), per page from SingFaces: sprite review r13 wanted
 ; expressions that build across the verses (1 sorrowful in verses 1-2, 2 moved/joyful in 3-4) and her
 ; resting face (0) on the narration pages, so the face still changes page to page
 lda bt_temp+4
 sec
 sbc #SingV1 & $FFFF
 tax
 lda.l SingFaces,x
 ldx #SLOT_ENEMY*2
 jsr BtEnemyPose
 jsr BtSay
 inc bt_temp+4
 inc bt_temp+4
 bra @page
@pages_done:
 ; a kept light leaves her: sparks rise from Orla
 lda #1
 sta bt_ntargets
 lda #SLOT_ENEMY*2
 sta bt_targets
 sta fx_slot               ; (Orla: the verse scripts tint her)
 lda bt_verse              ; each verse's light is bigger than the last
 clc
 adc #FX_SING1 - 1
 jsl FxHitScript
 jsl FxStart
 jsr BtFxWait
 ldx #SLOT_ENEMY*2       ; her colour comes back a step (BtEnemyPalPtr picks the verse's palette)
 lda #0                  ; (her resting head again)
 jsr BtEnemyPose
 stz t5
 jsr BtFadeEnemyPal
 ldx bt_cur
 stz b_pose,x
 lda bt_verse
 cmp #4
 bcc @more
 ; the last verse: Orla's light goes out of the fight
 ldx #SLOT_ENEMY*2
 stz b_hp,x
 lda b_flags,x
 and #~BF_ALIVE
 sta b_flags,x
 jsr BtKillEnemy
@more:
 jmp BtActionEnd

; The pages of each verse (strings in this bank, two lines at most, ~44
; characters a line; tools/emu checks: play_ch8.py presses A through them).
SingVerses:
 .dw SingV1 & $FFFF, SingV2 & $FFFF, SingV3 & $FFFF, SingV4 & $FFFF
SingFaces:                  ; Orla's face per page, laid out like SingV1-SingV4 (terminators included)
 .dw 1, 1, 0, 1, 0
 .dw 1, 0, 1, 0
 .dw 2, 2, 0, 2, 0
 .dw 2, 2, 2, 2, 2, 0
SingV1:
 .dw Sing1a & $FFFF, Sing1b & $FFFF, Sing1h & $FFFF, Sing1o & $FFFF, 0
SingV2:
 .dw Sing2a & $FFFF, Sing2h & $FFFF, Sing2o & $FFFF, 0
SingV3:
 .dw Sing3a & $FFFF, Sing3b & $FFFF, Sing3h & $FFFF, Sing3o & $FFFF, 0
SingV4:
 .dw Sing4a & $FFFF, Sing4c & $FFFF, Sing4b & $FFFF, Sing4o & $FFFF, Sing4z & $FFFF, 0
Sing1a: .db $22, "Wake, little lamp, and look about;", $0A, "the night came in, the tide went out.", 0
Sing1b: .db "Go round, go round for everyone,", $0A, "and I'll be here when day is done.", $22, 0
Sing1h: .db "Osk stands beside her, not in front.", $0A, "He holds his ground.", 0
Sing1o: .db "Orla: ...Hob's song. The morning one.", $0A, "I used to wait for it.", 0
Sing2a: .db $22, "Hold fast the light, and let it go;", $0A, "the sea comes home to those who know.", $22, 0
Sing2h: .db "Pell holds up his lamp, so she can see", $0A, "the words she doesn't need.", 0
Sing2o: .db "Orla: Ilse sang that to her ringers.", $0A, "She held on for them, then let go.", 0
Sing3a: .db $22, "Give the lamp what light you keep;", $0A, "it burns the longer while you sleep.", 0
Sing3b: .db "And should you wake, then wake and go;", $0A, "and should you not, the sea will know", $22, 0
Sing3h: .db "Tamsin lowers her flintlock.", $0A, "She holds her fire.", 0
Sing3o: .db "Orla: I never slept. Not once. Every", $0A, "winter, someone was meant to come.", 0
Sing4a: .db $22, "When the lamp burns low", $0A, "and the night is long,", 0
Sing4c: .db "be the light yourself,", $0A, "and keep the song;", 0
Sing4b: .db "and the sea will keep you", $0A, "while you're gone.", $22, 0
Sing4o: .db "Orla: Liss. That's Liss's verse.", $0A, "The one she sang to me, all night.", 0
Sing4z: .db "The black of the face turns gold from", $0A, "the middle out, like a sunrise.", 0

; ---- Run ----
BtActRun:
 .ai16
 inc bt_runs
 lda bt_bflags
 and #$0001 | BFL_NOFLEE
 bne @fail
 ; chance = 96 + 48 * attempts (of 256)
 lda bt_runs
 asl a
 clc
 adc bt_runs
 asl a
 asl a
 asl a
 asl a
 clc
 adc #96
 sta t0
 jsl Rand
 and #$00FF
 cmp t0
 bcs @fail
 jsr MsgClear
 LPTR StrFled, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #SFX_FLEE
 ldx #0
 jsl SpcSfx
 lda #40
 jsr BtWait
 lda #2
 sta bt_result
 rts
@fail:
 jsr MsgClear
 LPTR StrNoRun, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #40
 jsr BtWait
 jmp BtActionEnd
StrFled:  .db "Got away safely!", 0
StrNoRun: .db "Couldn't get away!", 0

; Finish an action: let numbers play out, hide the message, refresh status.
BtActionEnd:
 .ai16
 phx
 phy
 lda.l BT_TLDT            ; a stepped-out caster goes home now, under its numbers (BtCastAnim)
 beq +
 jsr BtEnemyBack
+
 ldy #16                  ; (36 left 30-40 still frames after every plain hit: FX review r14 P1-2; 24 still
                          ; left 32-40 once the attacker was home, r15 P1-3a)
 ldx #SLOT_ENEMY*2        ; a boss about to die: 18 frames on the number, not 36 (he stood idle ~35 frames
-                         ; after the killing number: FX review r6 P2-4)
 lda b_fmode,x
 and #FM_PEND
 beq +
 ldy #18
+
 inx
 inx
 cpx #NB*2
 bne -
 stz t0                    ; staggered numbers still waiting (BtShowNumberOn): the last one gets its full time
 ldx #0
-
 lda pop_t,x
 sec
 sbc #POP_FRAMES
 bcc +
 cmp t0
 bcc +
 sta t0
+
 inx
 inx
 cpx #16
 bne -
 tya
 clc
 adc t0
 ply
 plx
 jsr BtWait
 jsr BtClearPopups
 lda #8                    ; the caption closes in 8 frames unless the next action's caption comes first: it
 sta.l BT_CAPHIDE          ; closed for 1-3 frames between enemy actions, and the backdrop band under it (fort
 jsr BtFrame               ; beam, beach clouds) blinked in and out every turn (FX review r15 P2-2, r16 P1-3)               ; the numbers leave OAM with the caption (no frame ran
                          ; until the next caption: FX review r4 lingering numbers)
 jsr BtBossDeaths          ; after the caption: it stayed up through a boss's whole exit (review r5)
 jsr BtDrawStatus
 rts

; A win-rule fight (RULE_WIN: the Warden's arms, three of four) whose count is now down: the foes still standing
; go slack and sink out (FX_SLACK) before the last line (FX review r19 P2-4: the Hook Arm stood through Orla's line
; and the fade, read as a leftover). Keeps X.
BtWinRest:
 .ai16
 phx
 lda bt_rule
 and #RULE_WIN
 beq @out
 sta t0
 ldx #SLOT_ENEMY*2
-
 lda b_flags,x
 and #BF_PRESENT | BF_ALIVE
 cmp #BF_PRESENT
 bne +
 dec t0
 beq @rest
+
 inx
 inx
 cpx #NB*2
 bne -
 bra @out
@rest:
 ldx #SLOT_ENEMY*2
@e:
 lda b_flags,x
 and #BF_ALIVE
 beq @n
 lda b_flags,x
 and #BF_GONE
 bne @n
 stx fx_slot
 phx
 lda #1
 sta bt_ntargets
 txa
 sta bt_targets
 lda #FX_SLACK
 jsl FxHitScript
 jsl FxStart
 jsr BtFxWait
 plx
 lda b_flags,x
 and #BF_GONE
 bne +
 jsr BtEraseEnemy
+
 lda b_flags,x            ; down now: its floor shadow (drawn for the living) goes too (Ch8 art r39 P1)
 and #~BF_ALIVE
 sta b_flags,x
@n:
 inx
 inx
 cpx #NB*2
 bne @e
@out:
 plx
 rts

; Bosses killed by this action die now, one at a time, each with its own
; sequence (battle_fx.py BOSS_DEATH: sink, burn, shatter, ghost, blown, generic).
BtBossDeaths:
 .ai16
 ldx #SLOT_ENEMY*2
@e:
 lda b_fmode,x
 and #FM_PEND
 beq @next
 stz b_fmode,x
 jsr BtCapFlush            ; the caption is gone before a boss's exit (review r5)
 stx fx_slot
 phx
 jsl FxDeathScript
 jsl FxStart
 jsr BtFxWait
 ; a script that ends on a dissolve: let it finish
-
 lda 1,s
 tax
 lda b_fade,x
 beq +
 jsr BtFrame
 bra -
+
 plx
 lda b_flags,x
 and #BF_GONE
 bne +
 jsr BtEraseEnemy
+
 jsr BtWinRest             ; (the arms' fourth goes before the third's last line)
 ; a boss's last line (enemies.py last=: the Warden's arms)
 lda b_id,x
 asl a
 phx
 tax
 lda.l EnemyLastLine,x
 plx
 cmp #0
 beq @next
 sta ptr0
 lda #^EnemyLastLine
 sta ptr0+2
 jsr MsgHide
 jsr BtSay
@next:
 inx
 inx
 cpx #NB*2
 bne @e
 rts

; ---------------------------------------------------------------------------
; animations
; ---------------------------------------------------------------------------
; Physical attack: party steps forward; enemies flash. Then slash effect.
BtAttackAnim:
 .ai16
 ldx bt_cur
 cpx #SLOT_ENEMY*2
 bcs @enemy
 ; battle party r3: anticipation, smear, impact, follow-through.
 ; wind-up: pull back 3 px, then hold the coil
 lda #POSE_WINDUP
 sta b_pose,x
 ldy #3
-
 inc b_offx,x
 jsr BtFrame
 dey
 bne -
 lda #7                  ; sprite review r4 P1-1: hold the coil long enough to read
 jsr BtWait
 ldx bt_cur
 ; sprite review r4 P1-1/P1-2: every hero dashes out of the line to the strike mark
 ; (centre x BT_STRIKE_X) before the swing, so the strike reads as a real step in and
 ; Tamsin fires from in front of the party, not through the hero beside her.
 ; r5 P1-1: the mark is 30 px in front of Mira's slot, so she steps in too.
 lda #POSE_READY
 sta b_pose,x
 lda b_id,x              ; Tamsin (pistol) fires from her own place with a step and the recoil
 and #$0003              ; (sprite review r8: every dash to a mark, however fast, crossed Mira)
 cmp #3
 bne @dash
 jmp @shoot
@dash:
 lda b_x,x
 clc
 adc b_offx,x
 cmp #BT_STRIKE_X+16+1
 bcc @dashed
 sec
 sbc #BT_STRIKE_X+16
 cmp #8
 bcc +
 lda #8                  ; 8 px a frame
+
 eor #$FFFF
 inc a
 clc
 adc b_offx,x
 sta b_offx,x
 jsr BtFrame
 ldx bt_cur
 bra @dash
@dashed:
 ; smear: the swing, 12 px over 3 frames
 lda #POSE_SMEAR
 sta b_pose,x
 ldy #3
-
 lda b_offx,x
 sec
 sbc #4
 sta b_offx,x
 jsr BtFrame
 dey
 bne -
 ; impact: 4 px more (3 - 12 - 4 = 13 px forward: stays clear of the left column)
 lda #POSE_STRIKE
 sta b_pose,x
 ldy #2
-
 lda b_offx,x
 sec
 sbc #2
 sta b_offx,x
 jsr BtFrame
 dey
 bne -
 bra @impact
@shoot:                  ; Tamsin: no step at all (sprite review r9: 16 px of swing put her on Osk)
 lda #POSE_STRIKE
 sta b_pose,x
 jsr BtFrame
 jsr BtFrame
 ldx bt_cur
@impact:
 lda #SFX_SLASH
 phx
 ldx #1
 jsl SpcSfx
 plx
 lda #1
 jsr BtStartFx
 ldx bt_cur
 lda b_id,x              ; each hero's own spark (knife, hook, rod, pistol)
 and #$0003
 jsr BtHitSpark
 jsr BtImpact            ; number, hurt flash and knock-back with the spark
 lda #10                 ; r4 P1-1: the key strike pose holds (was 6)
 jsr BtWait
 ; follow-through: the swing carries on past the target while the body eases back
 ldx bt_cur
 lda #POSE_FOLLOW
 sta b_pose,x
 ldy #8
-
 inc b_offx,x
 jsr BtFrame
 dey
 bne -
 ; back to the slot at 12 px a frame (r7: the walk back crossed Mira slowly too)
 lda #POSE_IDLE
 sta b_pose,x
-
 lda b_offx,x
 clc
 adc #12
 bpl +
 sta b_offx,x
 jsr BtFrame
 ldx bt_cur
 bra -
+
 stz b_offx,x
 rts
@enemy:
 ; wind-up, lunge, then the flash at contact: the old 12-frame flash from the start
 ; turned the whole lunge into a white silhouette (sprite review r3 P2-7, Corvane)
 jsr BtEnemyLunge
 ldx bt_cur
@contact:
 ; (no flash on the attacker: its 4-frame white read as it being hit, FX review r14 P1-1, 3/3)
 lda #3                  ; the blow lands at full reach (was 5 behind a flash, 9 before that)
 jsr BtWait
 ldx bt_cur
 lda b_flags,x
 and #BF_BEAST
 beq +
 lda #SFX_CLAW           ; claws and beaks scratch (audio review r3 M7)
 bra ++
+
 lda b_flags,x
 and #BF_BLADE
 beq +
 lda #SFX_SLASH          ; blades cut (Corvane, the marines; review ch7m2-ending P2)
 bra ++
+
 lda #SFX_THUD
++
 ldx #1
 jsl SpcSfx
 lda #1
 jsr BtStartFx
 ldx bt_cur
 lda b_flags,x
 and #BF_BEAST
 beq +
 lda #FX_HIT_BEAST        ; a claw streak flies to the one it strikes (sprite review r13 P1-4: the number popped
 ldy #8                   ; on a hero it never reached), the claw marks there 8 frames on
 bra +++
+
 lda b_id,x              ; an enemy's own plain-attack effect (EnemyHitTable: id, FX_*): guns fire a muzzle
 phx                     ; flash and smoke, the Warden arms throw (sprite review r9: their blows reached no one)
 ldx #0
-
 cmp.l EnemyHitTable,x
 beq @own
 pha
 lda.l EnemyHitTable,x
 cmp #$FFFF
 pla
 bcs @nogun
 inx
 inx
 inx
 inx
 inx
 inx
 bra -
@own:
 lda.l EnemyHitTable+4,x  ; frames the effect takes to reach the target (a thrown cog, the hook on its chain)
 tay
 lda.l EnemyHitTable+2,x
 plx
 bra +++
@nogun:
 plx
 lda #FX_HIT_ENEMY        ; (its blow travels too: 8 frames, FX['hit_enemy'])
 ldy #8
 bra +++
++
 ldy #0
+++
 phy
 jsr BtHitSpark
 ply                      ; the number lands when the effect arrives, not as it leaves (sprite review r9)
 beq +
-
 jsr BtFrame
 dey
 bne -
+
 jsr BtImpact             ; the number and the hero's knock-back land with the spark, at full reach
 lda #4                   ; hit-stop: it holds the blow a moment before it draws back (FX review r14 P1-2b)
 jsr BtWait
 jsr BtEnemyBack          ; and back (the lunge), 5 px a frame
 lda #2                   ; (5: FX review r15 P1-3a, 32-40 still frames once it was home)
 jsr BtWait
 rts

; Arts / items: the Art's own effect script (bt_fx.asm, tools/art/battle_fx.py):
; particles, window shapes and colour math per element and Art. Blocks until
; the script ends.
BtCastAnim:
 .ai16
 ldx bt_cur
 lda b_cmd,x
 cmp #CMD_ITEM
 beq @item
 lda b_arg,x
 cpx #SLOT_ENEMY*2
 bcc @hero               ; (a named label: an anonymous + here once landed inside the enemy block below and
 ; every hero Art skipped its script, PR 230)
 ; sprite review r6 P1 (bosses didn't act when they used an Art: the caption named them and
 ; nothing moved): the caster blinks twice, coils and thrusts at the party, the Art starts at
 ; the peak and the caster eases back while it plays. Mode 7 bosses move on their own plane.
 lda m7_on
 bne @m7cast
 lda bt_ntargets          ; an Art on its own side (Rally Cry, heals): it rises and glows in place (FX review r19
 beq +                    ; P2-2: the lunge's forward-and-down step read as the captain knocked down)
 lda bt_targets
 cmp #SLOT_ENEMY*2
 bcc +
 jsr BtEnemyRise
 bra ++
+
 jsr BtEnemyLunge        ; (no white blinks first: white is a hit, FX review r13 P1-1; every enemy moves now)
++
 ldx bt_cur
@m7cast:
 lda b_arg,x
 jsl FxEnemyArtScript    ; an enemy: its own version of the Art, if it has one
 jsl FxStart
 ldx bt_cur              ; a posed enemy (the Warden arms, Corvane) holds its strike until the Art has
 lda.l BT_POSE1,x        ; landed (sprite review r9: the Hook was back at rest 12 frames before its hit)
 beq +
 jsr BtFxWait
 jsr BtEnemyBack
 rts
+
 lda.l BT_TLDT            ; a foe that stepped out of its cells holds at full reach until its Art has landed
 beq +                    ; (FX review r17 P1-1: it was home before the claw marks and the number, so the hit
 jsr BtFxWait             ; read apart from the strike; r16: back after 3 frames, the step was hard to see):
 rts                      ; it steps home in BtActionEnd, after its numbers are up
+
 jsr BtEnemyBack
 jsr BtFxWait
 rts
@hero:
 jsl FxArtScript
 bra @run
@item:
 lda bt_kind
 cmp #AK_MAGIC
 bne +
 lda #ART_SPARK          ; a fire bomb looks like Spark
 jsl FxArtScript
 bra @run
+
 lda #FX_ITEM
 jsl FxHitScript
@run:
 jsl FxStart
 jsr BtFxWait
 ldx bt_cur
 cpx #SLOT_ENEMY*2
 bcs +
 lda #POSE_IDLE
 sta b_pose,x
+
 rts

; Enemy X = bt_cur coils and thrusts at the party (b_offx): a boss draws back 8 px, holds 6
; frames and thrusts to +22; others draw back 4 and thrust to +16 (sprite review r5/r6).
BtEnemyLunge:
 .ai16
 ldx bt_cur
 jsr BtSharesLines       ; sprite review r7 P1-1: a lunge is a BG1 scroll per scanline, so an enemy
 bcc +                   ; sharing its lines with another (the Warden arms side by side) would drag it
 lda.l BT_POSE1,x        ; along: r8 P1-1 it acts in place with its drawn poses (painted.POSES), wind-up
 beq @tiles              ; then strike, held until BtEnemyBack; without poses it steps out of its cells
 lda #1
 jsr BtEnemyPose
 lda #16                 ; (sprite review r11 P2-5: an 8-frame wind-up didn't read before the throw)
 jsr BtWait
 ldx bt_cur
 lda #2
 jsr BtEnemyPose
 lda #4
 jsr BtWait
 rts
@tiles:
 jsr BtEnemyTileLunge
 rts
+
 lda b_flags,x
 and #BF_BOSS
 beq @minor
 lda #1                  ; sprite review r7 P1-2: a drawn wind-up (painted.POSES; nothing for the rest)
 jsr BtEnemyPose
 ldy #4
-
 dec b_offx,x
 dec b_offx,x
 jsr BtFrame
 dey
 bne -
 lda #6
 jsr BtWait
 ldx bt_cur
 lda #2                  ; ... and the drawn thrust
 jsr BtEnemyPose
 lda #22                 ; a 22 px thrust; the streak (thrustshot) runs from the blade to the one he strikes.
 sta t7                  ; Reaching to the real target (through Mira) lost 0/3 (r12 A/B), stopping at Mira with
-                        ; a short streak lost 0/3 (sprite review r13): r12's long streak it is
 ldx bt_cur
 lda t7
 sec
 sbc b_offx,x
 bmi +
 cmp #12
 bcc +
 lda #12                 ; 12 px a frame
+
 clc
 adc b_offx,x
 sta b_offx,x
 jsr BtFrame
 ldx bt_cur
 lda b_offx,x
 cmp t7
 bmi -
 rts

@minor:
 ldy #4
-
 dec b_offx,x
 jsr BtFrame
 dey
 bne -
 jsr BtWarmTell           ; FX review r15 P1-1: coiled, it glows warm before the thrust
 ldy #5
-
 lda b_offx,x
 clc
 adc #4
 sta b_offx,x
 jsr BtFrame
 dey
 bne -
 rts


; Battle FX review r13 P1-1 (PR 244's two white blinks read as the attacker being hit, 3/3, and the lunge won a
; blind A/B 9/9): an enemy sharing its rows with a neighbour can't scroll, so it steps out of its own BG1 cells
; instead: back one tile (6 f), then three tiles at the party (r14), held until BtEnemyBack. Its cells
; are moved in the map (BtEnemyCells); the neighbours are redrawn under it, so none is dragged or split.
BtEnemyTileLunge:
 .ai16
 ldx bt_cur
 jsr BtTileCap            ; (the step may not reach into the front hero: the 6-tile step put a Frost Hare on Mira)
 pha
 lda #$FFFF               ; sprite review r12 P1-3 (a flat tint in place, no hop, 3/3): it hops, back a tile and
 sta.l BT_TLDYN           ; up a row, while it glows
 jsr BtEnemyCells
 jsr BtFrame              ; its rows go up alone: with the tell's first palette in the same vblank the NMI ran
 ldx bt_cur               ; past it, a 6-line black strip at the top (FX review r16-r18 P2)
 jsr BtWarmTell           ; FX review r15 P1-1: a warm pulse on its own palette while it draws back (7 f)
 ldx bt_cur               ; r15 P1-2: the longest step that covers no neighbour's cells; r16 P1-1 (a 1-tile
 ldy #0                   ; step read as no lunge, 3/3): when the rows ahead are taken it steps forward AND
-                         ; down (toward the party, out of the neighbour's rows) before settling for 1 tile
 tyx
 lda.l @reach+2,x
 sta.l BT_TLDYN
 lda.l @reach,x
 cmp #1
 beq +                    ; the last choice: 1 tile, no row change
 cmp 1,s
 beq @ok
 bcs @skip                ; past the cap
@ok:
 phy
 ldx bt_cur
 jsr BtEnemyFits
 ply
 cmp #0
 beq ++
@skip:
 iny
 iny
 iny
 iny
 bra -
++
 tyx
 lda.l @reach,x
+
 ply                      ; (the cap off the stack)
 ldx bt_cur
 pha                      ; reach (1-6)
 lda.l BT_TLDYN
 pha                      ; landing row (reach now at 3,s)
 lda #0                   ; FX review r14 P1-2a (16 px read small on back-row foes): out a tile a frame, the
@step:                    ; one before the last held two (an ease into the strike)
 pha                      ; tile (landing row at 3,s, reach at 5,s)
 cmp 5,s                  ; sprite review r13 P1-4 (the second attack had no leap): a leap, the tiles before the
                          ; last a row above the landing row
 lda 3,s
 bcs +
 dec a
+
 sta.l BT_TLDYN
 lda 1,s
 ldx bt_cur
 jsr BtEnemyCells
 jsr BtFrame
 pla
 inc a
 pha
 cmp 5,s
 bne +
 jsr BtFrame
+
 pla
 cmp 3,s
 bcc @step
 beq @step
 pla                      ; (landing row)
 pla
 ldx bt_cur
 rts
@reach:                   ; (tiles right, rows down) in order of preference; (1, 0) always ends the list
 ; (r18: reach the party; sprite r12: a foe behind a neighbour stepped 1 tile: it goes over (up) or under it)
 ; (sprite r13: going over, it landed on its partner's head: under it, toward the party, comes first now)
 .dw 6, 0, 5, 0, 4, 0, 3, 0, 5, 2, 4, 2, 5, 3, 4, 3, 3, 2, 3, 3, 5, $FFFE, 4, $FFFE, 5, $FFFD, 4, $FFFD
 .dw 3, $FFFE, 3, $FFFD, 2, 0, 3, 1, 2, 1, 2, 2, 2, 3, 1, 0

; bt_cur's tell for an Art on its own side: a foe that steps out of its cells rises a row while it glows, then
; settles; the rest glow in place.
BtEnemyRise:
 .ai16
 ldx bt_cur
 jsr BtSharesLines
 bcc @glow
 lda.l BT_POSE1,x
 bne @glow
 lda #$FFFF
 sta.l BT_TLDYN
 lda #0
 jsr BtEnemyCells
 jsr BtFrame
 ldx bt_cur
 jsr BtWarmTell
 lda #6
 jsr BtWait
 ldx bt_cur
 lda #0
 sta.l BT_TLDYN
 jsr BtEnemyCells
 rts
@glow:
 jsr BtWarmTell
 rts

; A = the most tiles enemy X may step right before its picture's right edge comes within 20 px of the front
; hero's centre (1-6). Keeps X.
BtTileCap:
 .ai16
 phy
 lda #$7FFF
 sta t0
 ldy #0
-
 lda b_flags,y
 beq +                    ; (a fallen hero still lies there)
 lda b_x,y
 cmp t0
 bcs +
 sta t0
+
 iny
 iny
 cpy #SLOT_ENEMY*2
 bne -
 lda b_w,x
 asl a
 asl a
 clc
 adc b_x,x
 adc #20
 sta t1
 lda t0
 sec
 sbc t1
 bmi @one
 lsr a
 lsr a
 lsr a
 beq @one
 cmp #7
 bcc +
 lda #6
+
 ply
 rts
@one:
 lda #1
 ply
 rts

; ... and home again, a tile a frame (r18: 6 tiles at 2 frames each dragged the turn).
BtEnemyTileBack:
 .ai16
-
 jsr BtFrame
 ldx bt_cur
 lda.l BT_TLDT
 beq +
 dec a
 bne ++
 sta.l BT_TLDYN           ; up into its rows with the last tile (A = 0)
++
 jsr BtEnemyCells
 bra -
+
 lda.l BT_TLDY            ; (a stepped-down foe whose last column move was skipped)
 beq +
 lda #0
 sta.l BT_TLDYN
 jsr BtEnemyCells
+
 rts

; Carry set if enemy X's picture shares a tile row with another living enemy's (the Warden arms, side-by-side
; minor foes). A lunge or a hit shake is a BG1 scroll per scanline, so it would cut through the neighbour:
; John's playtest p02b (twice) saw the idle enemy split in two when its neighbour attacked. Keeps X.
; (long: the FX engine's shake op, bank FX_BANK)
BtSharesLinesL:
 php
 AI16
 jsr BtSharesLines
 bcs +
 plp
 clc
 rtl
+
 plp
 sec
 rtl

BtSharesLines:
 .ai16
 phy
 lda b_ty,x
 sta t0                  ; X's rows [t0, t1)
 clc
 adc b_h,x
 sta t1
 ldy #SLOT_ENEMY*2
-
 sty t2
 cpx t2
 beq @next
 lda b_flags,y
 and #BF_ALIVE
 beq @next
 lda b_flags,y
 and #BF_GONE
 bne @next
 lda b_ty,y
 cmp t1
 bcs @next               ; starts below X
 clc
 adc b_h,y
 cmp t0
 beq @next
 bcc @next               ; ends above X
 ply
 sec
 rts
@next:
 iny
 iny
 cpy #NB*2
 bne -
 ply
 clc
 rts

; And back to its place, 5 px a frame.
BtEnemyBack:
 .ai16
 ldx bt_cur
 lda.l BT_TLDT
 beq +
 jmp BtEnemyTileBack
+
 lda.l BT_POSE1,x
 bne @posed
-
 lda b_offx,x
 sec
 sbc #5
 bmi +
 beq +
 sta b_offx,x
 jsr BtFrame
 ldx bt_cur
 bra -
+
 stz b_offx,x
 rts
; sprite review r8 P2-4 (Corvane snapped from the thrust to idle): a posed enemy holds the strike through the
; impact, eases back 3 px a frame, and takes its idle picture once within 10 px of home
@posed:
 lda #6
 jsr BtWait
 ldx bt_cur
-
 lda b_offx,x
 cmp #11
 bmi +
 lsr a                    ; a quarter of the way a frame, 3 px at least (a reach of up to 100 px, r12: 3 px a
 lsr a                    ; frame took 30 frames home)
 cmp #3
 bcs ++
 lda #3
++
 eor #$FFFF
 sec
 adc b_offx,x
 sta b_offx,x
 jsr BtFrame
 ldx bt_cur
 bra -
+
 lda #0
 jsr BtEnemyPose
-
 lda b_offx,x
 sec
 sbc #3
 bmi +
 beq +
 sta b_offx,x
 jsr BtFrame
 ldx bt_cur
 bra -
+
 stz b_offx,x
 rts

; A plain attack's impact frame: resolve the hit now (number, hurt flash, knock-back) if the caller asked for it
; (BT_HITNOW set by BtActAttack; an enemy's physical Art resolves after its cast script instead). X = bt_cur after.
BtImpact:
 .ai16
 lda.l BT_HITNOW
 beq +
 lda #0
 sta.l BT_HITNOW
 jsr BtResolveAll
+
 ldx bt_cur
 rts

; Run battle frames until the effect script ends.
BtFxWait:
 .ai16
-
 jsr BtFrame
 lda.l BT_FXIMP
 cmp #1
 bne +
 inc a
 sta.l BT_FXIMP
 jsr BtResolveAll
+
 lda fx_on
 bne -
 rts

; Start the hit spark for the current attacker (non-blocking): A = HitFxTable entry.
BtHitSpark:
 .ai16
 jsl FxHitScript
 jsl FxStart
 rts

; Colour-math tint by element (fixed colour added to backdrop + enemies).
BtTint:
 .ai16
 lda bt_elem
 asl a
 tax
 lda.l ElemTint,x
 A8
 sta coldata_shadow      ; low byte = first channel write
 xba
 sta bt_temp+7
 lda #$23                ; add to BG1 BG2 backdrop, half? no
 sta cgadsub_shadow
 A16
 rts
BtUntint:
 .ai16
 A8
 stz cgadsub_shadow
 lda #$E0
 sta coldata_shadow
 A16
 rts

; cast sound per element: none light fire frost storm water dark
ElemSfx:
 .dw SFX_MAGIC, SFX_SHIMMER, SFX_FIRE, SFX_FROST, SFX_STORM, SFX_WATER, SFX_DARK

; fixed colour value per element (COLDATA byte: channel bits | intensity)
ElemTint:
 .dw $E4, $E6, $26, $86, $C6, $86, $E2

; ---------------------------------------------------------------------------
; resolve the action on every target
; ---------------------------------------------------------------------------
; A physical action's misses, rolled before its animation (same odds as BtHitPhys: 1/32, 1/2 blind) into
; BT_MISSM, so the hit flash and shake skip a target that will show MISS (sprite review r9: a Warden arm
; flashed white, then read MISS). Other kinds leave BT_MISSM clear and roll nothing.
BtPreRollMiss:
 .ai16
 lda #0
 sta.l BT_MISSM
 lda bt_kind
 cmp #AK_PHYS
 beq +
 rts
+
 lda #$8000
 sta.l BT_MISSM
 stz bt_temp+4
@t:
 lda bt_temp+4
 cmp bt_ntargets
 bcc +
 rts
+
 asl a
 tax
 lda bt_targets,x
 lsr a
 sta bt_temp+2           ; the target's slot
 lda #32
 jsl RandRange
 cmp #0
 beq @miss
 ldx bt_cur
 lda b_status,x
 and #ST_BLIND
 beq @next
 jsl Rand
 and #$0001
 beq @next
@miss:
 ldx bt_temp+2
 lda #1
-
 cpx #0
 beq +
 asl a
 dex
 bra -
+
 ora.l BT_MISSM
 sta.l BT_MISSM
@next:
 inc bt_temp+4
 bra @t

BtResolveAll:
 .ai16
 stz bt_temp+4
@t:
 lda bt_temp+4
 cmp bt_ntargets
 bcc +
 lda #0                  ; the pre-rolled misses are used up
 sta.l BT_MISSM
 rts
+
 asl a
 tay
 lda bt_targets,y
 tay                     ; Y = target slot*2
 jsr BtResolveOne
 inc bt_temp+4
 bra @t

; Apply bt_kind/bt_power/bt_elem/bt_stat from bt_cur to target Y.
BtResolveOne:
 .ai16
 sty bt_temp+2
 stz bt_heal
 stz bt_crit
 lda #0
 sta.l BT_ELFX
 lda bt_kind
 cmp #AK_PHYS
 bne +
 jmp BtHitPhys
+
 cmp #AK_MAGIC
 bne +
 jmp BtHitMagic
+
 cmp #AK_DRAIN
 bne +
 jmp BtHitDrain
+
 cmp #AK_HEAL
 bne +
 jmp BtHeal
+
 cmp #AK_REVIVE
 bne +
 jmp BtRevive
+
 cmp #AK_STATUS
 bne +
 jmp BtInflict
+
 cmp #AK_BUFF
 bne +
 jmp BtBuff
+
 cmp #AK_DEBUFF
 bne +
 jmp BtDebuff
+
 cmp #8
 bne +
 jmp BtRestoreLp
+
 cmp #9
 bne +
 jmp BtCure
+
 jmp BtFullRestore

; Physical hit. Damage = (atk - def/2) * power / 100, randomised, crits.
BtHitPhys:
 .ai16
 lda.l BT_MISSM          ; rolled before the animation (BtPreRollMiss)?
 bpl @roll
 lda bt_temp+2
 lsr a
 tay
 lda.l BT_MISSM
-
 cpy #0
 beq +
 lsr a
 dey
 bra -
+
 lsr a
 bcs @miss
 bra @hit
@roll:
 ldx bt_cur
 ; miss: 1/32, or 1/2 when blind
 lda #32
 jsl RandRange
 cmp #0
 beq @miss
 lda b_status,x
 and #ST_BLIND
 beq +
 jsl Rand
 and #$0001
 bne @miss
+
@hit:
 ldx bt_cur
 jsr BtAttackValue       ; A = attacker atk
 sta t0
 ldy bt_temp+2
 jsr BtDefenseValue      ; A = target def
 lsr a
 sta t1
 lda t0
 sec
 sbc t1
 bpl +
 lda #0
+
 clc
 adc #2
 jsr BtScalePower
 jsr BtRandomise
 ; critical: (2 + luck/8) in 64
 ldx bt_cur
 lda b_luck,x
 lsr a
 lsr a
 lsr a
 clc
 adc #2
 sta t1
 lda #64
 jsl RandRange
 cmp t1
 bcs +
 lda bt_dmg
 lsr a
 clc
 adc bt_dmg
 sta bt_dmg
 inc bt_crit
 phx
 lda #SFX_CRIT              ; on the other channel, over the swing's sound
 ldx #0
 jsl SpcSfx
 plx
+
 jsr BtElemScale
 jmp BtDealDamage
@miss:
 lda #$FFFF
 sta bt_dmg
 lda bt_temp+2
 lsr a
 jsr BtShowNumberOn
 lda #SFX_MISS
 ldx #1
 jsl SpcSfx
 rts

; Magic hit. Damage = power * (mag + 24) / 32 - res / 2.
BtHitMagic:
 .ai16
 jsr BtMagicBase
 jsr BtShieldMagic
 jsr BtRandomise
 jsr BtElemScale
 jmp BtDealDamage

BtHitDrain:
 .ai16
 jsr BtMagicBase
 jsr BtShieldMagic
 jsr BtRandomise
 jsr BtElemScale
 jsr BtDealDamage
 ; heal the caster by the damage dealt
 lda bt_dmg
 cmp #$FFFF
 beq +
 ldx bt_cur
 clc
 adc b_hp,x
 cmp b_mhp,x
 bcc ++
 lda b_mhp,x
++
 sec                      ; HP actually gained, shown over the caster in green when the drain orbs reach it
 sbc b_hp,x               ; (FX review r21 P2-2, carried 4 rounds: no heal was seen on the caster)
 beq +
 bmi +                    ; (HP over max: test fights poke it)
 tay
 clc
 adc b_hp,x
 sta b_hp,x
 lda bt_dmg
 pha
 sty bt_dmg
 lda #1
 sta bt_heal
 stz bt_crit
 lda #0
 sta.l BT_ELFX
 lda #20
 sta.l BT_POPW
 lda bt_cur
 lsr a
 jsr BtShowNumberOn
 lda #0
 sta.l BT_POPW
 stz bt_heal
 pla
 sta bt_dmg
 rts
+
 rts

; A hero under a defence buff (Beacon, Brace) takes 3/4 of a magic hit. Defence is halved before it is
; subtracted, so the buff alone barely touched the Bilge Queen's Tidal Rush (93 -> 86): Beacon read as doing
; nothing (playtest p04). Enemies' buffs (Rally Cry, Command) don't shield them from the party's Arts.
BtShieldMagic:
 .ai16
 ldy bt_temp+2
 cpy #SLOT_ENEMY*2
 bcs +
 lda b_buff,y
 and #BU_DEF
 beq +
 lda bt_dmg
 lsr a
 lsr a
 eor #$FFFF
 sec
 adc bt_dmg
 bne ++
 inc a
++
 sta bt_dmg
+
 rts

; bt_dmg = magic base before randomising (fixed power when bit 15 set)
BtMagicBase:
 .ai16
 lda bt_power
 bpl +
 and #$7FFF
 sta bt_dmg
 rts
+
 sta t0
 ldx bt_cur
 lda b_mag,x
 clc
 adc #24
 sta t1
 jsl Mul16
 lda t2
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 sta t0
 ldy bt_temp+2
 lda b_res,y
 lsr a
 sta t1
 lda t0
 sec
 sbc t1
 bpl +
 lda #1
+
 bne +
 lda #1
+
 sta bt_dmg
 rts

; attacker (bt_cur) attack with buffs/weakness
BtAttackValue:
 .ai16
 ldx bt_cur
 lda b_atk,x
 sta t3
 lda b_buff,x
 and #BU_ATK
 beq +
 lda t3
 lsr a
 clc
 adc t3
 sta t3
+
 lda b_status,x
 and #ST_WEAK
 beq +
 lda t3                  ; weak: attack x3/4
 lsr a
 lsr a
 eor #$FFFF
 sec
 adc t3
 sta t3
+
 lda t3
 rts

; target Y defence with buffs
BtDefenseValue:
 .ai16
 lda b_def,y
 sta t3
 lda b_buff,y
 and #BU_DEF
 beq +
 lda t3
 lsr a
 clc
 adc t3
 sta t3
+
 lda b_buff,y
 and #BU_DOWN
 beq +
 lda t3
 lsr a
 lsr a
 eor #$FFFF
 sec
 adc t3
 sta t3
+
 lda t3
 rts

; bt_dmg = A * bt_power / 100
BtScalePower:
 .ai16
 sta t0
 lda bt_power
 and #$7FFF
 sta t1
 jsl Mul16
 lda t2
 sta t0
 lda #100
 sta t1
 jsl Div16
 lda t0
 bne +
 inc a
+
 sta bt_dmg
 rts

; bt_dmg -= rand(bt_dmg/8 + 1)
BtRandomise:
 .ai16
 lda bt_dmg
 lsr a
 lsr a
 lsr a
 inc a
 cmp #256
 bcc +
 lda #255
+
 jsl RandRange
 eor #$FFFF
 sec
 adc bt_dmg
 bne +
 inc a
+
 sta bt_dmg
 rts

; Elemental weakness x2 / resistance x1/2 on target bt_temp+2; guard halves.
BtElemScale:
 .ai16
 jsr BtLearnElem          ; the party finds out how this kind of foe takes this hit (Look, playtest p04)
 ldy bt_temp+2
 lda bt_elem
 bne @elem
 lda bt_kind              ; a plain physical hit on an armoured foe (resist bit 6, 'phys'): half, and the dull
 cmp #AK_PHYS             ; resisted tink (Arts and elements are the way through shells)
 bne @guard
 lda b_resist,y
 and #$0040
 beq @guard
 lda #2
 sta.l BT_ELFX
 lsr bt_dmg
 bne @guard
 inc bt_dmg
 bra @guard
@elem:
 cmp #ELEM_FIRE
 bne +
 cpy #SLOT_ENEMY*2
 bcc +
 jsr BtFireFrees
 lda bt_elem
+
 dec a
 tax
 lda.l BitMask8,x
 and #$00FF
 sta t0
 and b_weak,y
 beq +
 asl bt_dmg
 lda #1                  ; (BtDealDamage shows it: onboarding B0, every hit says how well it worked)
 sta.l BT_ELFX
+
 lda t0
 and b_resist,y
 beq @guard
 lda #2
 sta.l BT_ELFX
 lsr bt_dmg
 bne @guard
 inc bt_dmg
@guard:
 lda b_buff,y
 and #BU_GUARD
 beq +
 lsr bt_dmg
 bne +
 inc bt_dmg
+
 lda bt_dmg
 cmp #10000
 bcc +
 lda #9999
 sta bt_dmg
+
 rts

; KNOWN[enemy id] |= this hit's element bit (bit 6 for a plain physical hit) when the target is an enemy.
BtLearnElem:
 .ai16
 ldy bt_temp+2
 cpy #SLOT_ENEMY*2
 bcc @no
 lda bt_elem
 beq @phys
 dec a
 tax
 lda.l BitMask8,x
 bra @set
@phys:
 lda bt_kind
 cmp #AK_PHYS
 bne @no
 lda #$0040
@set:
 and #$00FF
 sta t3
 lda b_id,y
 tax
 cpx #KNOWN_N
 bcs @no
 A8
 lda.l KNOWN,x
 ora t3
 sta.l KNOWN,x
 A16
@no:
 rts

; The weak/resisted sound for BT_ELFX, on top of the hit's own (onboarding B0). Keeps X.
BtElemSfx:
 .ai16
 lda.l BT_ELFX
 beq +
 phx
 cmp #1
 bne ++
 lda #SFX_WEAK
 bra +++
++
 lda #SFX_TINK
+++
 ldx #0
 jsl SpcSfx
 plx
+
 rts

; Show and apply bt_dmg to target bt_temp+2; statuses from bt_stat.
BtDealDamage:
 .ai16
 lda bt_crit             ; critical: burst, white flash, a 6-frame freeze, gold number
 beq +
 lda #FX_CRIT
 jsl FxHitScript
 jsl FxStart
 lda #6
 jsr BtWait
+
 lda bt_temp+2
 lsr a
 jsr BtShowNumberOn
 ldx bt_temp+2
 cpx #SLOT_ENEMY*2
 bcs +
 lda #16
 sta b_hit,x
 bra ++
+
 lda #8
 sta b_flash,x
 jsr BtSharesLines       ; and it recoils: BG1 shakes over its band (bt_motion.asm), unless that band holds a
 bcs +                   ; neighbour too (it would split it): then the flash alone
 lda #12
 sta b_shk,x
+
 lda.l BT_ELFX           ; weak: a longer flash and a bigger stagger; resisted: a short flash, no flinch
 beq @eldone             ; (onboarding B0)
 cmp #1
 bne @elres
 lda #14
 sta b_flash,x
 jsr BtSharesLines
 bcs @eldone
 lda #22
 sta b_shk,x
 bra @eldone
@elres:
 lda #3
 sta b_flash,x
 stz b_shk,x
@eldone:
 jsr BtElemSfx
 jsr BtM7Hurt            ; (the Warden's Mode 7 face: knocked back and twisted, sprite review r5)
++
 lda bt_dmg
 jsr BtApplyDamageTo
 lda #1                   ; the HP rows next frame (BtFrame): with the hurt tint, the spark and the number
 sta.l BT_STDEF           ; on the impact frame the NMI ran past vblank, a 3-line black top bar (FX r15 P2-3)
 ; secondary status (enemy arts with damage + status)
 lda bt_stat
 beq +
 lda bt_kind
 cmp #AK_PHYS
 beq @maybe
 cmp #AK_MAGIC
 bne +
@maybe:
 ldx bt_temp+2
 lda b_flags,x
 and #BF_ALIVE
 beq +
 lda #3
 jsl RandRange
 cmp #0
 bne +
 jsr BtSetStatus
+
 rts

; Subtract A from battler X's HP (X preserved); handles KO.
BtApplyDamageTo:
 .ai16
 sta t0
 lda b_hp,x
 sec
 sbc t0
 beq +
 bcs ++
+
 lda #0
++
 sta b_hp,x
 bne +
 lda b_flags,x
 and #~BF_ALIVE
 sta b_flags,x
 stz b_status,x
 stz b_buff,x
 cpx #SLOT_ENEMY*2
 bcc +
 jsr BtKillEnemy
+
 ; damage wakes sleepers
 lda b_status,x
 and #~ST_SLEEP
 sta b_status,x
 rts

; Healing: power * (mag + 24) / 32 (fixed when bit 15 set).
BtHeal:
 .ai16
 ldy bt_temp+2
 lda b_flags,y
 and #BF_ALIVE
 bne +
 rts
+
 lda bt_power
 bmi +
 sta t0
 ldx bt_cur
 lda b_mag,x
 clc
 adc #24
 sta t1
 jsl Mul16
 lda t2
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 bra ++
+
 and #$7FFF
++
 sta bt_dmg
 ; undead take healing as damage, and it reads as burning (onboarding Ch3 Tend): BtHealBurn
 lda b_flags,y
 and #BF_UNDEAD
 beq +
 jsr BtHealBurn
 jmp BtDealDamage
+
 jsr BtAddHp
 rts

; A heal landing on an undead target bt_temp+2: gold sparks and a warm flare on that target alone, a hiss
; (FX_BURN), then BtDealDamage shows it as a weakness hit (gold number, long flash, big recoil, SFX_WEAK).
; The spawn reads bt_targets, so a one-target list stands in for the beat (multi-target heals skip allies).
BtHealBurn:
 .ai16
 ; no green number at all: the light sears it (FX_BURN: flames, embers, a hiss), then BtDealDamage shows a gold
 ; weakness number with the hit flash and recoil, as any fire hit (FX review r14 P1-3: a green number turning gold
 ; still read as a heal hurting an ally, 3/3; no caption: John's no-mechanics-text rule)
 lda #1
 sta.l BT_ELFX
 lda bt_ntargets
 pha
 lda bt_targets
 pha
 lda #1
 sta bt_ntargets
 lda bt_temp+2
 sta bt_targets
 lda #FX_BURN
 jsl FxHitScript
 jsl FxStart
 lda #4                   ; the sparks are out before the list goes back
 jsr BtWait
 pla
 sta bt_targets
 pla
 sta bt_ntargets
 lda #6
 jsr BtWait
 rts

; add bt_dmg to target bt_temp+2 HP (cap), show green number
; The number shows the HP actually gained (bt_dmg kept for the next target): the nominal amount over full-HP
; heroes read wrong (Lighthouse 485 on everyone, FX review r11 P1-3).
BtAddHp:
 .ai16
 ldx bt_temp+2
 lda b_hp,x
 pha                      ; old HP
 clc
 adc bt_dmg
 bcs +
 cmp b_mhp,x
 bcc ++
+
 lda b_mhp,x
++
 sta b_hp,x
 sec
 sbc 1,s
 sta 1,s                  ; gained
 jsr BtShowGained
 lda #SFX_HEAL
 ldx #0
 jsl SpcSfx
 rts

; Show the gain on the stack (under the return address) as target bt_temp+2's green number, with bt_dmg kept;
; drops the gain.
BtShowGained:
 .ai16
 lda bt_dmg
 pha
 lda 5,s
 sta bt_dmg
 beq +                    ; nothing gained (full HP): no green "0" (FX review r12 P2-3)
 lda #1
 sta bt_heal
 lda bt_temp+2
 lsr a
 jsr BtShowNumberOn
+
 pla
 sta bt_dmg
 lda 1,s                  ; return address over the gain
 sta 3,s
 pla
 rts

BtRevive:
 .ai16
 ldx bt_temp+2
 lda b_flags,x
 and #BF_ALIVE
 beq +
 rts
+
 lda #SFX_REVIVE
 ldx #0
 jsl SpcSfx
 ldx bt_temp+2
 ; HP = power% of max
 lda b_mhp,x
 sta t0
 lda bt_power
 and #$7FFF
 sta t1
 jsl Mul16
 lda t2
 sta t0
 lda #100
 sta t1
 jsl Div16
 ldx bt_temp+2
 lda t0
 bne +
 inc a
+
 sta b_hp,x
 sta bt_dmg
 lda b_flags,x
 ora #BF_ALIVE
 sta b_flags,x
 lda #1
 sta bt_heal
 txa
 lsr a
 jsr BtShowNumberOn
 rts

BtRestoreLp:
 .ai16
 ldx bt_temp+2
 lda bt_power
 and #$7FFF
 sta bt_dmg
 clc
 adc b_lp,x
 cmp b_mlp,x
 bcc +
 lda b_mlp,x
+
 sta b_lp,x
 lda #1
 sta bt_heal
 txa
 lsr a
 jsr BtShowNumberOn
 rts

BtCure:
 .ai16
 ldx bt_temp+2
 stz b_status,x
 rts

BtFullRestore:
 .ai16
 ldx bt_temp+2
 lda b_flags,x
 and #BF_ALIVE
 beq +
 lda b_mhp,x
 sec
 sbc b_hp,x
 pha                      ; HP gained (the number)
 lda b_mhp,x
 sta b_hp,x
 lda b_mlp,x
 sta b_lp,x
 stz b_status,x
 jsr BtShowGained
+
 rts

; Status arts: chance 60% + (luck diff)/2, bosses resist sleep.
BtInflict:
 .ai16
 ldx bt_temp+2
 lda b_flags,x
 and #BF_BOSS
 beq +
 lda bt_stat
 cmp #2
 beq @fail
+
 lda #100
 jsl RandRange
 cmp #60
 bcs @fail
 lda #SFX_STATUS
 ldx #0
 jsl SpcSfx
 jsr BtSetStatus
 rts
@fail:
 lda bt_stat              ; a sleep Art missing someone who is asleep anyway: no MISS over the z (MISS
 cmp #2                   ; stacked over a half-asleep party, FX review r11 P1-2)
 bne +
 ldx bt_temp+2
 lda b_status,x
 and #ST_SLEEP
 beq +
 rts
+
 lda #$FFFF
 sta bt_dmg
 lda bt_temp+2
 lsr a
 jsr BtShowNumberOn
 rts

; Set status bt_stat (1 poison 2 sleep 3 blind 4 silence 5 weak) on target,
; unless a charm protects it.
BtSetStatus:
 .ai16
 ldx bt_temp+2
 lda bt_stat
 cmp #1
 bne +
 lda b_charm,x
 cmp #5
 beq @immune
 lda #ST_POISON
 bra @set
+
 cmp #2
 bne +
 lda b_charm,x
 cmp #6
 beq @immune
 lda #ST_SLEEP
 bra @set
+
 cmp #3
 bne +
 lda #ST_BLIND
 bra @set
+
 cmp #4
 bne +
 lda #ST_SILENCE
 bra @set
+
 cmp #6
 bne +
 cpx #SLOT_ENEMY*2       ; swallow: party only, one member at a time
 bcs @immune
 jsr BtSwallowed
 bne @immune
 lda #ST_SWALLOW
 bra @set
+
 lda #ST_WEAK
@set:
 ora b_status,x
 sta b_status,x
@immune:
 rts

; Z clear if any party member is swallowed (ST_SWALLOW). Keeps X.
BtSwallowed:
 .ai16
 phx
 ldx #NB_PARTY*2-2
-
 lda b_status,x
 and #ST_SWALLOW
 bne @yes
 dex
 dex
 bpl -
 plx
 lda #0
 rts
@yes:
 plx
 lda #1
 rts

; Fire on an enemy frees whoever it swallowed (the Mire Mother): clear
; ST_SWALLOW on the whole party. Called from BtElemScale with Y = target.
BtFireFrees:
 .ai16
 phx
 ldx #NB_PARTY*2-2
-
 lda b_status,x
 and #~ST_SWALLOW
 sta b_status,x
 dex
 dex
 bpl -
 plx
 rts

; Buff (status byte: 1 atk, 2 def, 3 both) on target.
BtBuff:
 .ai16
 ldx bt_temp+2
 lda bt_stat
 and #$0003
 ora b_buff,x
 sta b_buff,x
 lda #SFX_BUFF
 ldx #0
 jsl SpcSfx
 rts

; Debuff: weakens (1), lowers def (2) or agi+def (3).
BtDebuff:
 .ai16
 lda #SFX_DEBUFF
 ldx #0
 jsl SpcSfx
 ldx bt_temp+2
 lda bt_stat
 cmp #1
 bne +
 lda b_status,x
 ora #ST_WEAK
 sta b_status,x
 rts
+
 lda b_buff,x
 ora #BU_DOWN
 sta b_buff,x
 rts
