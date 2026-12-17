; ---------------------------------------------------------------------------
; Battle command input: command box, arts / item lists, target selection.
; ---------------------------------------------------------------------------

BtCommandPhase:
 .ai16
 jsr BtCapFlush           ; the last enemy's caption goes as the menu comes up (FX review r18 P2-6: "Marine
 ldx #0                   ; attacks!" stayed ~18 f over the returning menu)
@member:
 cpx #NB_PARTY*2
 bcc +
 jmp @done
+
 stx bt_member
 lda #CMD_NONE
 sta b_cmd,x
 lda b_flags,x
 and #BF_ALIVE
 beq @skip
 lda b_status,x
 and #ST_SLEEP
 bne @skip
 lda bt_rule
 and #RULE_SING          ; the song: only Mira acts (the others hold, in her verses)
 beq +
 lda b_id,x
 bne @skip
+
 lda #POSE_READY
 sta b_pose,x
 stx bt_active
 jsr BtDrawStatus
 lda bt_rule              ; (not in the song: Mira's one command is Sing)
 and #RULE_SING
 bne +
 lda pad_held             ; L held: the party fights on its own (playtest p04: trivial repeat fights); let go
 and #PAD_L               ; and the next member's menu comes up as usual
 beq +
 jsr BtAutoCommand
 bra ++
+
 jsr BtCommandMenu
++
 ldx bt_member
 stz b_pose,x
 lda #$FFFF
 sta bt_active
 bcs +
 lda b_cmd,x
 cmp #CMD_RUN
 beq @done               ; party-wide escape attempt: no more commands
 bra @skip
+
 ; cancelled: back to the previous member who can act
-
 dex
 dex
 bmi @restart
 lda b_flags,x
 and #BF_ALIVE
 beq -
 lda b_status,x
 and #ST_SLEEP
 bne -
 bra @member
@restart:
 ldx #0
 bra @member
@skip:
 inx
 inx
 bra @member
@done:
 jsr BtDrawStatus
 jsr BtHideCommandBox
 stz cursor_on
 rts

; ---------------------------------------------------------------------------
; Auto battle (L held): bt_member picks its own action, carry clear.
;  1. an ally under a third of their HP: this member's cheapest affordable single heal Art on them (Mend, Field
;     Dressing), else a Tonic / Strong Tonic if the ally is under a quarter;
;  2. else the remembered foe (or the next living one): the first affordable damage Art whose element the party
;     has found the foe weak to (KNOWN), else a free (0 LP) physical Art the foe isn't known to resist
;     (Undertow, Aim), else Fight.
; It only uses what the player has found out, so it fights the way they would have.
; ---------------------------------------------------------------------------
BtAutoCommand:
 .ai16
 jsr MsgClear
 LPTR StrAuto, ptr0
 jsr MsgStr
 jsr MsgShow
 jsr BtAutoTag
 ; the most hurt living ally under 1/3
 lda #$FFFF
 sta t6                   ; slot*2 found
 ldx #0
-
 lda b_flags,x
 and #BF_ALIVE
 beq +
 lda b_hp,x
 sta t0
 asl a
 clc
 adc t0                   ; hp*3
 cmp b_mhp,x
 bcs +
 stx t6
+
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 lda t6
 bmi @attack
 ldx bt_member
 lda b_status,x
 and #ST_SILENCE
 bne @tonic
 lda #AK_HEAL
 sta t7
 jsr BtAutoArt            ; A = art id of kind t7, target mode 2 (one ally), or $FFFF
 bmi @tonic
 sta t0
 lda t6
 lsr a
 bra @art
@tonic:
 ldx t6                   ; a Tonic only for someone under a quarter
 lda b_hp,x
 asl a
 asl a
 cmp b_mhp,x
 bcs @attack
 ldy #ITEM_STRONG_TONIC
 lda inventory,y
 and #$00FF
 bne +
 ldy #ITEM_TONIC
 lda inventory,y
 and #$00FF
 beq @attack
+
 ldx bt_member
 tya
 sta b_arg,x
 lda t6
 lsr a
 sta b_target,x
 lda #CMD_ITEM
 sta b_cmd,x
 clc
 rts
@attack:
 ldx bt_member
 lda.l BTM_FOE,x
 bne +
 lda #SLOT_ENEMY*2
+
 sta bt_sel
 jsr BtNextFoe0
 ldx bt_member
 lda b_status,x
 and #ST_SILENCE
 bne @fight
 lda #AK_MAGIC
 sta t7
 jsr BtAutoArt            ; a damage Art the foe is known weak to
 bpl @foeart
 lda #AK_PHYS
 sta t7
 jsr BtAutoArt
 bpl @foeart
 jsr BtAutoFree           ; a 0-LP physical Art not known resisted
 bmi @fight
@foeart:
 sta t0
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_TARGET,x
 and #$00FF
 cmp #1
 bne +
 lda #TGT_ALL_ENEMIES
 bra @art
+
 lda bt_sel
 lsr a
@art:                     ; t0 = art, A = target
 ldx bt_member
 sta b_target,x
 lda t0
 sta b_arg,x
 lda #CMD_ART
 sta b_cmd,x
 clc
 rts
@fight:
 ldx bt_member
 lda bt_sel
 lsr a
 sta b_target,x
 lda #CMD_FIGHT
 sta b_cmd,x
 clc
 rts

StrAuto: .db "Auto", 0

; A = the first Art bt_member knows and can afford, of kind t7: a heal (AK_HEAL) aimed at one ally, or a damage Art
; (AK_MAGIC / AK_PHYS) at one or all foes whose element foe bt_sel is known weak to; $FFFF (N set) if none.
BtAutoArt:
 .ai16
 ldy #0
-
 jsr BtAutoKnows
 bcc @next
 tya
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_KIND,x
 and #$00FF
 cmp t7
 bne @next
 lda.l ArtTable+AR_TARGET,x
 and #$00FF
 sta t1
 lda t7
 cmp #AK_HEAL
 bne @dmg
 lda t1
 cmp #2
 beq @yes
 bra @next
@dmg:
 lda t1
 cmp #2
 bcs @next                ; one foe (0) or all foes (1)
 lda.l ArtTable+AR_ELEM,x
 and #$00FF
 beq @next
 dec a
 phx
 tax
 lda.l BitMask8,x
 plx
 and #$00FF
 sta t1
 jsr BtAutoFoeKnown       ; A = found bits & weak mask of the foe
 and t1
 beq @next
@yes:
 tya
 rts
@next:
 iny
 cpy #NUM_PARTY_ARTS
 bcc -
 lda #$FFFF
 rts

; A = the first 0-LP physical one-foe Art bt_member knows whose element the foe isn't known to resist, or $FFFF.
BtAutoFree:
 .ai16
 ldy #0
-
 jsr BtAutoKnows
 bcc @next
 tya
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_LP,x
 and #$00FF
 bne @next
 lda.l ArtTable+AR_KIND,x
 and #$00FF
 cmp #AK_PHYS
 bne @next
 lda.l ArtTable+AR_TARGET,x
 and #$00FF
 bne @next
 lda.l ArtTable+AR_ELEM,x
 and #$00FF
 beq @yes
 dec a
 phx
 tax
 lda.l BitMask8,x
 plx
 and #$00FF
 sta t1
 phx
 ldx bt_sel
 lda b_id,x
 tax
 lda #0
 cpx #KNOWN_N
 bcs +
 lda.l KNOWN,x
+
 plx
 phx
 ldx bt_sel
 and b_resist,x
 plx
 and t1
 bne @next
@yes:
 tya
 rts
@next:
 iny
 cpy #NUM_PARTY_ARTS
 bcc -
 lda #$FFFF
 rts

; A = KNOWN bits & weak mask of foe bt_sel. Keeps X, Y.
BtAutoFoeKnown:
 .ai16
 phx
 ldx bt_sel
 lda b_id,x
 tax
 lda #0
 cpx #KNOWN_N
 bcs +
 lda.l KNOWN,x
+
 and #$00FF
 ldx bt_sel
 and b_weak,x
 plx
 rts

; Carry set if bt_member has learned Art Y and has the LP for it. Keeps Y.
BtAutoKnows:
 .ai16
 phy
 ldx bt_member
 lda b_id,x
 jsl CharOffset           ; X = the character record
 tya
 lsr a
 lsr a
 lsr a
 sta t2
 txa
 clc
 adc t2
 tax
 lda chars+CHR_ARTS,x
 sta t2
 lda 1,s
 and #$0007
 tax
 lda.l BitMask8,x
 and t2
 and #$00FF
 beq @no
 lda 1,s
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_LP,x
 and #$00FF
 ldx bt_member
 cmp b_lp,x
 beq @yes
 bcs @no
@yes:
 ply
 sec
 rts
@no:
 ply
 clc
 rts

; Command menu for bt_member. Carry set = cancelled (B on the first menu).
BtCommandMenu:
 .ai16
 lda bt_rule
 and #RULE_SING
 beq @menu
 ; the Warden's song: one command, Sing
 jsr BtDrawCommands
 stz bt_cursor
 lda #0
 jsr BtCmdCursorTo
 lda #$FFFF
 sta bt_mcur
-
 jsr BtFrame
 lda pad_pressed
 bit #PAD_A
 beq -
 jsr BtSfxConfirm
 ldx bt_member
 lda #CMD_SING
 sta b_cmd,x
 clc
 rts
@menu:
 jsr BtDrawCommands
 stz bt_mcur
 ldx bt_member            ; the row this member chose last turn (playtest p04 #13)
 lda.l BTM_CMD,x
 sta bt_cursor
 lda pad_held
 and #$0F00               ; d-pad still held (walking when the battle began)
 sta bt_dlock
@loop:
 lda pad_held             ; L pressed while the menu is up: auto battle from this member on
 and #PAD_L
 beq +
 jsr BtAutoCommand
 clc
 rts
+
 lda bt_cursor
 cmp bt_ccur
 beq +
 jsr BtCmdCursorTo        ; repaint the list with the cursor on the new row
+
 lda #$FFFF
 sta bt_mcur              ; "menu up, cursor in the command canvas"
 jsr BtFrame
 lda bt_dlock
 beq +
 lda pad_held
 and #$0F00
 sta bt_dlock
 lda pad_repeat
 and #$F0FF               ; d-pad ignored until released
 bra ++
+
 lda pad_repeat
++
 bit #PAD_DOWN
 beq +
 lda bt_cursor
 inc a
 cmp #5
 bcc ++
 lda #0
++
 sta bt_cursor
 jsr BtSfxCursor
 bra @loop
+
 bit #PAD_UP
 beq +
 lda bt_cursor
 dec a
 bpl ++
 lda #4
++
 sta bt_cursor
 jsr BtSfxCursor
 bra @loop
+
 lda pad_pressed
 bit #PAD_B
 beq +
 ldx bt_member
 beq @loop               ; first member: nothing to go back to
 jsr BtSfxCancel
 stz cursor_on
 sec
 rts
+
 bit #PAD_A
 beq @loop
 jsr BtSfxConfirm
 lda bt_cursor
 pha                     ; the Arts/Item lists reuse bt_cursor: keep the command row
 asl a
 tax
 jsr (@cmds,x)
 bcc +
 pla                     ; (pla keeps carry)
 sta bt_cursor
 jsr BtDrawCommands      ; sub-menu cancelled: back to the command menu
 stz bt_mcur
 jmp @loop
+
 pla
 cmp #4                   ; remembered for this member's next turn (not Run: a second A would flee again)
 bcc +
 lda #0
+
 ldx bt_member
 sta.l BTM_CMD,x
 clc
 rts
@cmds:
 .dw BtCmdFight, BtCmdArts, BtCmdItem, BtCmdGuard, BtCmdRun

BtCmdFight:
 .ai16
 lda #0                  ; one foe
 jsr BtSelectTarget
 bcs +
 ldx bt_member
 sta b_target,x
 lda #CMD_FIGHT
 sta b_cmd,x
 clc
+
 rts

BtCmdGuard:
 .ai16
 ldx bt_member
 lda #CMD_GUARD
 sta b_cmd,x
 clc
 rts

BtCmdRun:
 .ai16
 lda bt_bflags
 and #$0001 | BFL_NOFLEE
 beq +
 jsr MsgClear
 LPTR StrNoEscape, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #40
 jsr BtWait
 jsr MsgHide
 sec
 rts
+
 ; the whole party tries to flee together: one attempt on this member's turn
 ldx #0
-
 lda #CMD_NONE
 sta b_cmd,x
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 ldx bt_member
 lda #CMD_RUN
 sta b_cmd,x
 clc
 rts

StrNoEscape: .db "There is no escape!", 0

; --- arts ---
BtCmdArts:
 .ai16
 ldx bt_member
 lda b_status,x
 and #ST_SILENCE
 beq +
 jsr MsgClear
 LPTR StrSilenced, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #40
 jsr BtWait
 jsr MsgHide
 sec
 rts
+
 ; build the list of learned arts
 lda b_id,x
 jsl CharOffset
 stx t6
 stz bt_list_n
 ldy #0                  ; art index
@scan:
 cpy #NUM_PARTY_ARTS
 bcs @built
 tya
 lsr a
 lsr a
 lsr a
 clc
 adc t6
 tax
 lda chars+CHR_ARTS,x
 sta t0
 tya
 and #$0007
 tax
 lda.l BitMask8,x
 and t0
 and #$00FF
 beq +
 lda bt_list_n
 asl a
 tax
 tya
 sta bt_list,x
 inc bt_list_n
+
 iny
 bra @scan
@built:
 lda bt_list_n
 bne +
 sec
 rts
+
 lda #0
 sta bt_temp
 jsr BtListMenu
 bcc +
 jsr BtCloseList
 sec
 rts
+
 ; A = art index; check LP
 sta bt_sel
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_LP,x
 and #$00FF
 ldx bt_member
 cmp b_lp,x
 beq +
 bcc +
 jsr BtSfxCancel
 jsr BtCloseList
 sec
 rts
+
 lda bt_sel
 sta bt_choice
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_TARGET,x
 and #$00FF
 pha
 jsr BtCloseList
 pla
 jsr BtSelectTarget
 bcs +
 ldx bt_member
 sta b_target,x
 lda bt_choice
 sta b_arg,x
 lda #CMD_ART
 sta b_cmd,x
 clc
+
 rts

StrSilenced: .db "Silenced!", 0

; --- items: consumables with count > 0 ---
BtCmdItem:
 .ai16
 stz bt_list_n
 ldy #1
@scan:
 cpy #50
 bcs @built
 lda inventory,y
 and #$00FF
 beq +
 lda bt_list_n
 asl a
 tax
 tya
 sta bt_list,x
 inc bt_list_n
+
 iny
 bra @scan
@built:
 lda bt_list_n
 bne +
 sec
 rts
+
 lda #1
 sta bt_temp
 jsr BtListMenu
 bcc +
 jsr BtCloseList
 sec
 rts
+
 sta bt_choice
 asl a
 asl a
 asl a
 tax
 lda.l ItemTable+IT_USERS,x
 and #$00FF
 pha
 jsr BtCloseList
 pla
 jsr BtSelectTarget
 bcs +
 ldx bt_member
 sta b_target,x
 lda bt_choice
 sta b_arg,x
 lda #CMD_ITEM
 sta b_cmd,x
 clc
+
 rts

BtCloseList:
 .ai16
 jsr MsgHide
 lda #1
 sta t0
 lda #5
 sta t1
 lda #30
 sta t2
 lda #7                  ; rest of the list window and the description strip
 sta t3
 jsl Bg3ClearRect
 rts

; Scrolling list in the top window (cols 1-30, rows 1-8): bt_list / bt_list_n entries.
; bt_temp = 0 arts (shows LP cost), 1 items (shows count).
; Returns carry clear and A = selected id, or carry set when cancelled.
BtListMenu:
 .ai16
 stz bt_cursor
 stz bt_top
 jsr BtListRecall         ; the cursor starts on the Art / item this member picked last (playtest p04 #13)
 stz pad_latch
 lda #1
 sta pad_buf             ; taps during a slow scroll repaint still count
 jsr BtListMenu2
 php
 stz pad_buf
 bcs +
 pha                     ; picked: remember it (id + 1; 0 = nothing yet)
 jsr BtListMemX
 pla
 pha
 inc a
 sta.l BTM_ART,x
 pla
 plp
 rts
+
 plp
 rts

; Command memory: BTM_* in battle.inc.

; X = this member's BTM_ART slot, or its BTM_ITEM slot when the list is items (bt_temp = 1).
BtListMemX:
 .ai16
 lda bt_temp
 beq +
 lda #8
+
 clc
 adc bt_member
 tax
 rts

; bt_cursor / bt_top = the remembered entry's row in bt_list, if it is still there (an item may be used up).
BtListRecall:
 .ai16
 jsr BtListMemX
 lda.l BTM_ART,x
 beq @none
 dec a
 sta t0
 ldx #0
 ldy #0
-
 cpy bt_list_n
 bcs @none
 lda bt_list,x
 cmp t0
 beq +
 inx
 inx
 iny
 bra -
+
 sty bt_cursor
 tya
 sec
 sbc #BTL_ROWS-1          ; scrolled so the row is the last visible one, if it is below the first page
 bcc @none
 sta bt_top
@none:
 rts

BtListMenu2:
 .ai16
@redraw:
 jsr BtDrawList
 bra @loop
@scroll:
 jsr BtDrawRows          ; rows only: no frame redraw (input keeps flowing: pad_buf)
 jsr BtDrawDesc
 jsl WaitFrame           ; the whole list canvas goes up in this one NMI (160-tile cap while the
 jsr BtListArrows        ; BG3 map is clean), so no frame shows half old, half new rows; arrows after
@loop:
 lda bt_cursor
 sec
 sbc bt_top
 cmp bt_lcur
 beq +
 jsr BtListCursor
 jsr BtDrawDesc
+
 lda #$FFFE
 sta bt_mcur              ; "menu up, cursor in the list cursor canvas"
 jsr BtFrame
 lda pad_repeat
 bit #PAD_DOWN
 beq +
 lda bt_cursor
 inc a
 cmp bt_list_n
 bcs @loop
 sta bt_cursor
 jsr BtSfxCursor
 sec
 sbc bt_top
 cmp #BTL_ROWS
 bcc @loop
 inc bt_top
 bra @scroll
+
 bit #PAD_UP
 beq +
 lda bt_cursor
 beq @loop
 dec a
 sta bt_cursor
 jsr BtSfxCursor
 cmp bt_top
 bcs @loop
 sta bt_top
 bra @scroll
+
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr BtSfxCancel
 sec
 rts
+
 bit #PAD_A
 beq @loop
 jsr BtSfxConfirm
 lda bt_cursor
 asl a
 tax
 lda bt_list,x
 clc
 rts

BTL_H = $7EA644             ; list tile rows in use (long WRAM, next to bt_draw's BTC_KEY)
BTL_ROWS = 5                ; visible list rows (9-px pitch in the 48-px interior)
BTL_COL = 3                 ; list canvas cols 3-28 (cursor column 2, scroll arrows col 29)
BTL_W = 26
BTL_CUR_TILE = 210          ; VWF canvas tiles for the list cursor column (210-215; the command box has 168-197)

; List cursor: a 1-tile-wide canvas left of the list; A = visible row or $FFFF.
BtListCursor:
 .ai16
 phx
 phy
 sta bt_lcur
 lda #BTL_CUR_TILE
 sta vwf_base
 lda #1
 sta t0
 sta t1
 sta t2
 lda #6
 sta t3
 lda #1
 sta vwf_w
 lda #6
 sta vwf_h
 jsl VwfClear            ; just repaint (6 tiles, no wait; BtDrawList maps the column)
 lda bt_lcur
 bmi +
 sta t0
 asl a
 asl a
 asl a
 clc
 adc t0
 adc #2
 sta vwf_y
 lda #1
 sta vwf_x
 lda #$7F
 jsl VwfPutChar
+
 stz vwf_base
 ply
 plx
 rts

; Arts / items list in the top window, variable-width font, BTL_ROWS rows.
; The canvases are filled before they are mapped (one upload, one VwfSync), so the
; rows, cursor and description appear together instead of a blank-canvas upload, then
; the rows, then the cursor (UI review r2 P1-2).
BtDrawList:
 .ai16
 lda #1                  ; cols 1-30, rows 1-8 (TV-safe)
 sta t0
 sta t1
 lda #30
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 ; description strip under the list (rows 9-11, cols 1-19: clear of the heroes'
 ; turn markers at x 164+, y 82+): its own canvas, filled by BtDrawDesc
 lda #1
 sta t0
 lda #9
 sta t1
 lda #19
 ldx m7_on
 beq +
 lda #30                 ; Mode 7: the strip's lines are Mode 1 right across, so the box spans them
+                        ; (beside a narrow one the Warden's stage showed black: FX review r6 P1-1)
 sta t2
 lda #3
 sta t3
 jsl DrawWindow
 ; hold the windows back (BG3 map not dirty) until their text is uploaded: VwfMap
 ; below marks the map again, so frames and text appear on the same frame
 ; (battle FX review r5: the Arts list showed empty for ~8 frames)
 A8
 stz bg3_dirty
 A16
 ; cursor column + description go up through the second range, so the main range
 ; spans only the list rows (one 48-tile range from 0 to 255 took 6 frames)
 lda vwf_lo
 pha
 lda vwf_hi
 pha
 lda #1
 sta vwf_lo
 stz vwf_hi
 lda bt_cursor
 sec
 sbc bt_top
 jsr BtListCursor
 jsr BtDrawDesc
 lda vwf_lo2
 cmp vwf_hi2
 beq +
 bcs ++                  ; range 2 empty: take this one
+
 lda vwf_lo2
 cmp vwf_lo
 bcs +
 sta vwf_lo
+
 lda vwf_hi2
 cmp vwf_hi
 bcc ++
 sta vwf_hi
++
 lda vwf_lo
 sta vwf_lo2
 lda vwf_hi
 sta vwf_hi2
 pla
 sta vwf_hi
 pla
 sta vwf_lo
 ; only the tile rows that hold entries: the rest of the window stays blank
 ; cells, so a 2-Art list uploads 84 tiles, not 168
 lda bt_list_n
 sec
 sbc bt_top
 cmp #BTL_ROWS
 bcc +
 lda #BTL_ROWS
+
 sta.l BTL_H
 asl a
 asl a
 asl a
 clc
 adc.l BTL_H
 adc #9
 lsr a
 lsr a
 lsr a
 sta.l BTL_H             ; tile rows = (9n + 9) / 8
 jsr BtDrawRowsH
 jsl VwfSync             ; (arrows after the sync: a dirty BG3 map caps the upload at 48 tiles)
-
 lda vwf_hi2             ; and range 2 (cursor, description)
 cmp vwf_lo2
 bcc +
 jsl WaitFrame
 bra -
+
 lda #BTD_TILE
 sta vwf_base
 lda #2
 sta t0
 lda #10
 sta t1
 lda #BTD_W
 sta t2
 lda #1
 sta t3
 lda #TEXT_ATTR
 jsl VwfMap
 lda #BTL_CUR_TILE
 sta vwf_base
 lda #2
 sta t0
 lda #2
 sta t1
 lda #1
 sta t2
 lda #6
 sta t3
 lda #TEXT_ATTR
 jsl VwfMap
 lda #0
 sta vwf_base
 lda #BTL_COL
 sta t0
 lda #2
 sta t1
 lda #BTL_W
 sta t2
 lda.l BTL_H
 sta t3
 lda #TEXT_ATTR
 jsl VwfMap
 stz vwf_base
 jsr BtListArrows
 lda #$FFFE              ; "list up": a Mode 7 fight's top band grows with this frame's map upload, not
 sta bt_mcur             ; before the canvases fill (a black stage above the list: FX review r6 P1-1)
 rts

; Repaint the list rows on the open list canvas (a scroll): VwfClear + text, no wait.
BtDrawRows:
 .ai16
 lda #6
 sta.l BTL_H
BtDrawRowsH:             ; BTL_H = tile rows to clear and draw
 stz vwf_base
 lda #BTL_W
 sta vwf_w
 asl a
 asl a
 asl a
 asl a
 sta vwf_rowoff
 lda.l BTL_H
 sta vwf_h
 stz vwf_mode
 jsl VwfClear
BtListRows:
 stz bt_temp+4           ; visible row
@row:
 lda bt_temp+4
 clc
 adc bt_top
 cmp bt_list_n
 bcc +
 rts
+
 asl a
 tax
 lda bt_list,x
 sta bt_temp+2           ; id
 lda bt_temp+4
 sta bt_temp+6
 asl a
 asl a
 asl a
 clc
 adc bt_temp+6
 adc #2
 sta vwf_y
 lda #4
 sta vwf_x
 sta vwf_x0
 lda bt_temp
 bne @item
 ; art: name, then the LP cost right-aligned and "LP"
 lda bt_temp+2
 asl a
 asl a
 asl a
 asl a
 clc
 adc #ArtNames & $FFFF
 sta ptr0
 lda #^ArtNames
 sta ptr0+2
 jsl VwfPrintStr
 lda bt_temp+2
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_LP,x
 and #$00FF
 ldx #188                ; right edge of the cost (canvas BTL_W * 8 = 208 px)
 jsl VwfPrintNum
 lda #192
 sta vwf_x
 LPTR StrLP, ptr0
 jsl VwfPrintStr
 bra @next
@item:
 lda bt_temp+2
 asl a
 asl a
 asl a
 asl a
 clc
 adc #ItemNames & $FFFF
 sta ptr0
 lda #^ItemNames
 sta ptr0+2
 jsl VwfPrintStr
 ldx bt_temp+2
 lda inventory,x
 and #$00FF
 ldx #202
 jsl VwfPrintNum
 sec
 sbc #7
 sta vwf_x
 lda #'x'
 jsl VwfPutChar
@next:
 inc bt_temp+4
 lda bt_temp+4
 cmp #BTL_ROWS
 bcs +
 jmp @row
+
 rts

StrLP: .db "LP", 0

; Scroll markers at the list's right edge (UI review r2 P2-8): an up triangle on the first row
; when scrolled, a down one on the last when more entries follow (as in the field lists).
BtListArrows:
 .ai16
 lda #TEXT_ATTR
 sta text_attr
 lda #29
 sta t0
 lda #2
 sta t1
 lda #' '
 ldx bt_top
 beq +
 lda #TILE_LIST_UP + $20
+
 jsl PrintChar
 lda #29
 sta t0
 lda #BTL_ROWS + 2
 sta t1
 lda bt_top
 clc
 adc #BTL_ROWS
 cmp bt_list_n
 lda #' '
 bcs +
 lda #TILE_LIST_DOWN + $20
+
 jsl PrintChar
 rts

; Description of the entry under the list cursor (UI review r1: battle lists
; had none) on the strip under the list: VWF tiles 234-250, cols 2-18, row 10.
; Item descriptions (ItemDescTable) or Art ones (ArtDescTable) by bt_temp.
BTD_TILE = 234
BTD_W = 17                  ; 136 px (cols 2-18): battle item/Art descriptions are kept within it (tests/test_ui_text.py)
BtDrawDesc:
 .ai16
 phx
 phy
 lda #BTD_TILE
 sta vwf_base
 lda #BTD_W
 sta vwf_w
 asl a
 asl a
 asl a
 asl a
 sta vwf_rowoff
 lda #1
 sta vwf_h
 stz vwf_mode
 jsl VwfClear            ; 22 tiles: one NMI, no wait
 stz vwf_x
 stz vwf_x0
 stz vwf_y
 lda bt_cursor
 asl a
 tax
 lda bt_list,x
 and #$00FF
 asl a
 tax
 lda bt_temp
 bne +
 lda.l ArtDescTable,x
 bra ++
+
 lda.l ItemDescTable,x
++
 sta ptr0
 lda #^ItemDescTable
 sta ptr0+2
 jsl VwfPrintStr
 stz vwf_base
 ply
 plx
 rts

; Target selection. A = mode (0 one foe, 1 all foes, 2 one ally, 3 all allies,
; 4 self). Returns carry clear + A = target, or carry set if cancelled.
BtSelectTarget:
 .ai16
 pha
 jsr BtMenuCursorHide
 stz bt_tname
 pla
 jsr BtSelectTarget2
 php
 pha                     ; MsgHide clobbers A (the chosen target)
 jsr MsgHide
 pla
 plp
 rts

BtSelectTarget2:
 .ai16
 cmp #1
 bne +
 lda #TGT_ALL_ENEMIES
 jmp @confirm_all
+
 cmp #3
 bne +
 lda #TGT_ALL_PARTY
 jmp @confirm_all
+
 cmp #4
 bne +
 lda bt_member
 lsr a
 clc
 rts
+
 cmp #2
 beq @ally
@foe_start:
 ; one foe: start at the foe this member aimed at last (or the next living one after it), else the first
 ldx bt_member
 lda.l BTM_FOE,x
 bne +
 lda #SLOT_ENEMY*2
+
 sta bt_sel
 jsr BtNextFoe0
@foe_loop:
 ldx bt_sel
 lda b_tx,x
 clc
 adc b_w,x
 asl a
 asl a
 asl a
 sta cursor_x
 lda b_h,x
 asl a
 asl a                   ; h*4: half the picture height
 sta t0
 lda b_ty,x
 asl a
 asl a
 asl a
 clc
 adc t0
 sec
 sbc #8                  ; cursor centred on the enemy's middle
 sta cursor_y
 lda #1
 sta cursor_on
 jsr BtTargetName
 jsr BtFrame
 lda pad_repeat
 bit #PAD_DOWN | PAD_RIGHT
 beq +
 jsr BtNextFoe
 jsr BtSfxCursor
 bra @foe_loop
+
 bit #PAD_UP | PAD_LEFT
 beq +
 jsr BtPrevFoe
 jsr BtSfxCursor
 bra @foe_loop
+
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr BtSfxCancel
 stz cursor_on
 sec
 rts
+
 bit #PAD_X | PAD_Y | PAD_SELECT
 beq +
 jsr BtLook               ; a look at this foe: costs no turn (playtest p04 #7)
 jmp @foe_loop
+
 lda pad_pressed
 bit #PAD_A
 beq @foe_loop
 jsr BtSfxConfirm
 stz cursor_on
 ldx bt_member
 lda bt_sel
 sta.l BTM_FOE,x
 lsr a
 clc
 rts
@ally:
 lda bt_member
 sta bt_sel
@ally_loop:
 ldx bt_sel
 lda b_x,x
 sec
 sbc #38                 ; left of the painted hero's weapon
 sta cursor_x
 lda b_y,x
 clc
 adc #4
 sta cursor_y
 lda #2
 sta cursor_on
 jsr BtTargetName
 jsr BtFrame
 ; a heal on a foe: Left jumps to the foes while a living undead one is out
 ; (healing burns it: BtHeal in bt_action.asm; the Hoarfrost is one)
 lda pad_pressed
 bit #PAD_LEFT
 beq +
 jsr BtUndeadFoe
 bcc +
 jsr BtSfxCursor
 jmp @foe_start
+
 lda pad_repeat
 bit #PAD_DOWN | PAD_RIGHT
 beq +
 jsr BtNextAlly
 jsr BtSfxCursor
 bra @ally_loop
+
 bit #PAD_UP | PAD_LEFT
 beq +
 jsr BtPrevAlly
 jsr BtSfxCursor
 bra @ally_loop
+
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr BtSfxCancel
 stz cursor_on
 sec
 rts
+
 bit #PAD_A
 beq @ally_loop
 jsr BtSfxConfirm
 stz cursor_on
 lda bt_sel
 lsr a
 clc
 rts
@confirm_all:
 ; all targets: confirm with A, cancel with B (cursor hidden)
 pha
 jsr MsgClear
 LPTR StrAllFoes, ptr0
 lda 1,s
 cmp #TGT_ALL_ENEMIES
 beq +
 LPTR StrAllAllies, ptr0
+
 jsr MsgStr
 jsr MsgShow
-
 jsr BtFrame
 lda pad_pressed
 bit #PAD_B
 beq +
 pla
 jsr BtSfxCancel
 sec
 rts
+
 bit #PAD_A
 beq -
 jsr BtSfxConfirm
 pla
 clc
 rts

; Show the name of target bt_sel in the message bar (only when it changes).
BtTargetName:
 .ai16
 lda bt_sel
 inc a
 cmp bt_tname
 beq @done
 sta bt_tname
 lda #0                   ; the fullest line that fits the 224 px caption: a longer one drew nothing at all
-                         ; ("Drowned Marine Lv 23 HP 4000/4000 X: Look", FX review r16 P1-2); then drop
 pha                      ; the max HP, the level, the HP, "X: Look", in that order
 jsr @build
 LPTR bt_msg, ptr0
 lda #$7E
 sta ptr0+2
 jsl VwfStrWidth
 cmp #221
 pla
 bcc +
 inc a
 cmp #5
 bcc -
+
 jsr MsgShow
@done:
 rts
@build:                   ; 3,s = how many fields to drop (0-4)
 jsr MsgClear
 lda bt_sel
 jsr MsgName
 ldx bt_sel               ; a foe: its level and HP too (playtest p04 #7: no way to tell which foe was
 cpx #SLOT_ENEMY*2        ; stronger, or how hurt)
 bcc @b9
 lda 3,s                  ; (the drop count, under @build's return address): drop the max HP, then
 cmp #2                   ; the level, then the HP; "X: Look" stays unless the name alone is that long
 bcs +                    ; (it came and went with the HP digits: FX review r17 P2-1)
 LPTR StrTgtLv, ptr0
 jsr MsgStr
 ldx bt_sel
 lda b_luck,x             ; an enemy's b_luck is its level (BtSetupEnemy)
 jsr MsgNum
+
 lda 3,s
 cmp #3
 bcs ++
 LPTR StrTgtHp, ptr0
 jsr MsgStr
 ldx bt_sel
 lda b_hp,x
 jsr MsgNum
 lda 3,s
 bne ++
 LPTR StrTgtSlash, ptr0
 jsr MsgStr
 ldx bt_sel
 lda b_mhp,x
 jsr MsgNum
++
 lda 3,s
 cmp #4
 bcs @b9
 LPTR StrTgtLook, ptr0
 jsr MsgStr
@b9:
 rts

StrTgtLv:    .db "  Lv ", 0
StrTgtHp:    .db "  HP ", 0
StrTgtSlash: .db "/", 0
StrTgtLook:  .db "  X: Look", 0

; What Mira sees in the foe under the cursor: a page over the status box until A/B, then back to the cursor
; with the bar redrawn. No turn passes. The page: the foe's name, what the party has found ("Weak: Light
; Resists: ?", KNOWN), then its observed lines (EnemyLook, tools/data/enemy_look.py), in LOOK_BUF. The caption
; is hidden meanwhile: the page's canvas reuses its tiles (it showed the page cut off: FX review r16 P2-3).
BtLook:
 .ai16
 jsr BtSfxConfirm
 jsr MsgClear
 lda bt_sel
 jsr MsgName
 LPTR StrKNl, ptr0
 jsr MsgStr
 jsr BtKnownBar
 LPTR bt_msg, ptr0
 lda #$7E
 sta ptr0+2
 ldx #0
 jsr @copy
 lda #$0A
 sta.l LOOK_BUF,x
 inx
 phx
 ldx bt_sel
 lda b_id,x
 asl a
 tax
 lda.l EnemyLook,x
 sta ptr0
 lda #^EnemyLook
 sta ptr0+2
 plx
 jsr @copy
 jsr MsgHide
 lda #1
 sta.l SAY_TALL
 LPTR LOOK_BUF, ptr0
 lda #^LOOK_BUF
 sta ptr0+2
 jsr BtSay
 lda #0
 sta.l SAY_TALL
 jsr BtDrawCommands       ; the command list back at once, not with the next menu (FX review r17 P2-2)
 stz bt_tname             ; the bar comes back on the next BtTargetName
 rts
@copy:                    ; [ptr0] to LOOK_BUF+X (zero kept after it); X = the end
 ldy #0
 A8
-
 lda [ptr0],y
 sta.l LOOK_BUF,x
 beq +
 inx
 iny
 cpx #LOOK_LEN - 1
 bcc -
 lda #0
 sta.l LOOK_BUF,x
+
 A16
 rts

StrKNl: .db $0A, 0

; The Look page's found line: "Weak: Fire Light   Resists: Water" from KNOWN (the elements that have hit this
; kind of foe) and its masks. A list is "?" until something found, "none" once all 6 elements have been tried.
BtKnownBar:               ; (appends to bt_msg)
 .ai16
 ldx bt_sel
 lda b_id,x
 tax
 lda #0
 cpx #KNOWN_N
 bcs +
 lda.l KNOWN,x
 and #$00FF
+
 sta t4                   ; known bits
 ldx bt_sel
 LPTR StrKWeak, ptr0
 jsr MsgStr
 ldx bt_sel
 lda b_weak,x
 and t4
 jsr @list
 LPTR StrKRes, ptr0
 jsr MsgStr
 ldx bt_sel
 lda b_resist,x
 and t4
 jmp @list
@list:                    ; A = found bits: their names, else "?" / "none"
 and #$007F
 sta t5
 bne +
 lda t4
 and #$003F
 cmp #$003F
 beq @none
 LPTR StrKUnk, ptr0
 jmp MsgStr
@none:
 LPTR StrKNone, ptr0
 jmp MsgStr
+
 ldx #0
-
 lsr t5
 bcc ++
 phx
 txa
 asl a
 tax
 lda.l ElemNamePtr,x
 sta ptr0
 lda #^ElemNamePtr
 sta ptr0+2
 jsr MsgStr
 plx
++
 inx
 lda t5
 bne -
 rts

StrKWeak:  .db "Weak:", 0
StrKRes:   .db "   Resists:", 0
StrKUnk:   .db " unknown", 0
StrKNone:  .db " none", 0
ElemNamePtr: .dw StrEl0, StrEl1, StrEl2, StrEl3, StrEl4, StrEl5, StrEl6
StrEl0: .db " Light", 0
StrEl1: .db " Fire", 0
StrEl2: .db " Frost", 0
StrEl3: .db " Storm", 0
StrEl4: .db " Water", 0
StrEl5: .db " Dark", 0
StrEl6: .db " Fight", 0

; Erase the command cursor while another selection is active.
BtMenuCursorHide:
 .ai16
 lda bt_mcur
 beq +
 cmp #$FFFF
 bne @list
 jsr BtCmdCursorTo       ; A = $FFFF: command list without the cursor
 stz bt_mcur
 rts
@list:
 cmp #$FFFE
 bne @tile
 stz bt_mcur              ; lists are closed (BtCloseList) before targeting
 rts
@tile:
 and #$00FF
 sta t0
 lda bt_mcur
 xba
 and #$00FF
 sta t1
 lda #' '
 jsl PrintChar
 stz bt_mcur
+
 rts

StrAllFoes: .db "All enemies", 0
StrAllAllies: .db "All allies", 0

; bt_sel = first living enemy at or after bt_sel (wrapping)
; carry set if a living undead enemy is on the field
BtUndeadFoe:
 .ai16
 ldx #SLOT_ENEMY*2
-
 lda b_flags,x
 and #BF_ALIVE | BF_UNDEAD
 cmp #BF_ALIVE | BF_UNDEAD
 beq +
 inx
 inx
 cpx #NB*2
 bcc -
 clc
 rts
+
 sec
 rts

BtNextFoe0:
 .ai16
 ldx bt_sel
 ldy #NB
-
 lda b_flags,x
 and #BF_ALIVE
 bne +
 inx
 inx
 cpx #NB*2
 bcc ++
 ldx #SLOT_ENEMY*2
++
 dey
 bne -
+
 stx bt_sel
 rts
BtNextFoe:
 .ai16
 ldx bt_sel
 inx
 inx
 cpx #NB*2
 bcc +
 ldx #SLOT_ENEMY*2
+
 stx bt_sel
 jmp BtNextFoe0
BtPrevFoe:
 .ai16
 ldx bt_sel
 ldy #NB
-
 dex
 dex
 cpx #SLOT_ENEMY*2
 bcs +
 ldx #(NB-1)*2
+
 lda b_flags,x
 and #BF_ALIVE
 bne +
 dey
 bne -
+
 stx bt_sel
 rts
BtNextAlly:
 .ai16
 ldx bt_sel
 ldy #NB_PARTY
-
 inx
 inx
 cpx #NB_PARTY*2
 bcc +
 ldx #0
+
 lda b_flags,x
 and #BF_PRESENT
 bne +
 dey
 bne -
+
 stx bt_sel
 rts
BtPrevAlly:
 .ai16
 ldx bt_sel
 ldy #NB_PARTY
-
 dex
 dex
 bpl +
 ldx #(NB_PARTY-1)*2
+
 lda b_flags,x
 and #BF_PRESENT
 bne +
 dey
 bne -
+
 stx bt_sel
 rts

BtSfxCursor:
 .ai16
 pha
 phx
 lda #SFX_CURSOR
 ldx #0
 jsl SpcSfx
 plx
 pla
 rts
BtSfxConfirm:
 .ai16
 pha
 phx
 lda #SFX_CONFIRM
 ldx #0
 jsl SpcSfx
 plx
 pla
 rts
BtSfxCancel:
 .ai16
 pha
 phx
 lda #SFX_CANCEL
 ldx #0
 jsl SpcSfx
 plx
 pla
 rts

; Draw the menu cursor (BG3 tile) at (t0, t1), erasing the previous one.
BtMenuCursor:
 .ai16
 lda t0
 pha
 lda t1
 pha
 lda bt_mcur
 beq +
 cmp #$FFFF               ; command canvas cursor stays (shows the command)
 beq +
 and #$00FF
 sta t0
 lda bt_mcur
 xba
 and #$00FF
 sta t1
 lda #' '
 jsl PrintChar
+
 pla
 sta t1
 pla
 sta t0
 xba
 ora t1
 xba
 sta bt_mcur              ; col | row << 8
 lda #TILE_CURSOR + $20
 jsl PrintChar
 rts

; Forget the menu cursor (its window was redrawn or cleared).
BtMenuCursorOff:
 .ai16
 stz bt_mcur
 rts
