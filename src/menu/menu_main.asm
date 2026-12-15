; ---------------------------------------------------------------------------
; Field menu: party overview, Items, Arts, Equip, Status, Order, Save.
; ---------------------------------------------------------------------------
MAIN_CMDS = 7
MN_MAIN_COL = 1                  ; party window's left frame on the main screen (TV-safe: col 1)
CMD_COL = 22                     ; cursor column; labels at CMD_COL+2
CMD_SAVE = 6

; Field entry point (jsl). Opens the main menu until the player closes it.
OpenFieldMenu:
 php
 AI16
 phb
 SETDB $80
 lda #SFX_CONFIRM
 ldx #0
 jsl SpcSfx
 jsr MnBegin
 stz m_flags
 lda map_flags
 and #$0002
 beq +
 lda #1
 sta m_flags             ; saving allowed here
+
 stz m_main
 jsr MnMainMenu
 jsr MnEnd
 ; wait for the buttons to be released so the field doesn't react
-
 jsl WaitFrame
 lda pad_held
 and #PAD_A | PAD_B | PAD_START | PAD_X
 bne -
 plb
 plp
 rtl

MnMainMenu:
 .ai16
@redraw:
 jsr MnDrawMain
@loop:
 lda #CMD_COL
 sta t0
 lda m_main
 asl a
 clc
 adc #2
 sta t1
 jsr MnCursor
 jsr MnFrame
 jsr MnClockTick         ; the clock moves while the menu is open (UI review r3 P3)
 lda pad_repeat
 bit #PAD_DOWN
 beq +
 lda m_main
 inc a
 cmp #MAIN_CMDS
 bcc ++
 lda #0
++
 sta m_main
 jsr MnSfxCursor
 bra @loop
+
 bit #PAD_UP
 beq +
 lda m_main
 dec a
 bpl ++
 lda #MAIN_CMDS-1
++
 sta m_main
 jsr MnSfxCursor
 bra @loop
+
 lda pad_pressed
 bit #PAD_B | PAD_START | PAD_X
 beq +
 jsr MnSfxCancel
 rts
+
 bit #PAD_A
 beq @loop
 lda m_main
 cmp #CMD_SAVE
 bne +
 lda m_flags
 and #1
 bne +
 jsr MnSfxCancel         ; can't save here
 bra @loop
+
 jsr MnSfxConfirm
 lda m_main
 asl a
 tax
 jsr (MnMainJump,x)
 bra @redraw

MnMainJump:
 .dw MnItems & $FFFF, MnArts & $FFFF, MnEquip & $FFFF, MnStatus & $FFFF
 .dw MnOrder & $FFFF, MnOptions & $FFFF, MnSaveFromMenu & $FFFF

; Main screen (TV-safe: every frame inside cols 1-30, rows 1-26): party window
; (cols 1-20, rows 1-26), commands (cols 21-30, rows 1-16), time / gold and the
; location wrapped on two lines (rows 16-26).
MnDrawMain:
 .ai16
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 lda #MN_MAIN_COL
 sta m_pcol
 jsr MnDrawPartyWin
 MWIN 21, 1, 10, 16
 MPRINT MStrMainCmds, CMD_COL+2, 2
 lda m_flags
 and #1
 bne +
 MATTR PAL_GREY
 MPRINT MStrSave, CMD_COL+2, 2+CMD_SAVE*2
 MATTR PAL_WHITE
+
 MWIN 21, 16, 10, 11
 MATTR PAL_GOLD
 MPRINT MStrTime, 23, 17
 MPRINT MStrGold, 23, 20
 MATTR PAL_WHITE
 lda #$FFFF
 sta m_clock
 jsr MnClockTick
 lda gold
 sta m_total
 lda gold+2
 sta m_total+2
 lda #23
 sta t0
 lda #21
 sta t1
 jsr MnNum32
 ; location (the map's name) under them, wrapped to two lines of 64 px
 ; (TV-safe pass: no full-width bar on row 26 any more)
 lda map_id
 jsr MnMapNamePtr
 lda #22
 sta t0
 lda #23
 sta t1
 lda #64
 jsr MnPrintWrapPx
 rts

; Play time (h:mm) at (24,18) when the minute differs from the one on screen.
MnClockTick:
 .ai16
 lda play_frames+2
 sta m_tmp
 lda play_frames
 sta m_tmp+2
 lda #3600
 jsr MnDiv32             ; m_tmp+2 = minutes
 lda m_tmp+2
 cmp m_clock
 beq +
 sta m_clock
 lda text_attr
 pha
 MATTR PAL_WHITE
 lda play_frames
 sta m_total
 lda play_frames+2
 sta m_total+2
 lda #24
 sta t0
 lda #18
 sta t1
 jsr MnPrintTime
 pla
 sta text_attr
+
 rts

; ptr0 = name of map A
MnMapNamePtr:
 .ai16
 asl a
 tax
 lda.l MapNameTable,x
 sta ptr0
 lda #^MapNameTable
 sta ptr0+2
 rts

; ---------------------------------------------------------------------------
; Party window, left frame at col m_pcol. m_pcol = MN_MAIN_COL (1): the main
; screen, cols 1-20, rows 1-26, a 48x48 face per member (cols 2-7, rows
; slot*6+2 .. +7). m_pcol = MN_PICK_COL (13): the target picker over Items / Arts,
; cols 13-30, rows 4-26, 5 rows a member (faces cropped to 40 px). In both, a
; member's text starts at col m_pcol+8 on its "name row" (MnSlotRow): name + Lv,
; then status, HP, LP (main screen: a blank row before LP); the cursor sits at
; m_pcol+7 on the name row, the face at x = (m_pcol+1)*8, y = name row * 8; Lv at
; m_pcol+14 (picker +13).
; (UI review r1 P2 #10: the old 4th member's LP row sat on the frame.)
; ---------------------------------------------------------------------------
MN_PICK_COL = 13                 ; picker frame column (cols 0-12: item / Art names stay visible)
MnDrawPartyWin:
 .ai16
 lda m_pcol
 sta t0
 lda #20
 sta t2
 lda #1
 sta t1
 lda #26
 ldx m_pcol
 cpx #2
 bcc +
 lda #18                 ; picker: cols m_pcol .. 30, rows 4-26
 sta t2
 lda #4
 sta t1
 lda #23
+
 sta t3
 jsl DrawWindow
 stz m_tmp+10            ; slot*2
-
 lda m_tmp+10
 jsr MnDrawMember
 inc m_tmp+10
 inc m_tmp+10
 lda m_tmp+10
 cmp #8
 bne -
 rts

; Name row of party slot A (slot*2) -> A
MnSlotRow:
 .ai16
 sta t7
 lda m_pcol
 cmp #2
 bcs +
 lda t7
 asl a
 clc
 adc t7                  ; slot*6
 inc a
 inc a
 rts
+
 lda t7
 asl a
 asl a
 clc
 adc t7
 lsr a                   ; slot*5
 clc
 adc #5
 rts

; Draw one member block (A = slot*2); also sets its portrait.
MnDrawMember:
 .ai16
 sta m_tmp+8
 jsr MnSlotRow
 sta m_tmp+6             ; name row
 ; clear the text rows (cursor column on)
 lda m_pcol
 clc
 adc #7
 sta t0
 lda m_tmp+6
 sta t1
 lda #12                 ; up to the right frame (col 20)
 sta t2
 lda #5
 ldx m_pcol
 cpx #2
 bcc +
 ldx #10                 ; picker: cols 20-29
 stx t2
 dec a
+
 sta t3
 jsl Bg3FillRect
 lda m_tmp+8
 jsr MnSlotChar          ; X = record, A = id
 cmp #$00FF
 bne +
 lda m_tmp+8
 lsr a
 tax
 jsr MnFaceHide
 rts
+
 sta m_tmp+4             ; char id
 stx m_tmp+2             ; record offset
 ; the hero's face (the dialogue portrait, as on the file screen; UI review r2
 ; P2-6), right of the frame: 48 px rows here, 40 in the picker (face rows 0-4)
 lda m_pcol
 inc a
 asl a
 asl a
 asl a
 sta t0
 lda m_tmp+6
 asl a
 asl a
 asl a
 sta t1
 stz t2
 lda #6
 ldx m_pcol
 cpx #2
 bcc +
 dec a
+
 sta t3
 lda m_tmp+8
 lsr a
 tax
 lda m_tmp+4
 jsr MnFaceShow
 ; name
 lda m_pcol
 clc
 adc #8
 sta t0
 lda m_tmp+6
 sta t1
 lda m_tmp+4
 jsr MnPrintCharName
 ; level: "Lv" in 2 cells, the number right-aligned in the next 2
 lda m_pcol
 clc
 adc #14
 ldx m_pcol
 cpx #2
 bcc +
 dec a                   ; picker: Lv at m_pcol+13 (cols 26-29)
+
 sta t0
 lda m_tmp+6
 sta t1
 ; a fallen or poisoned member shows that in place of the level (on its own
 ; row under the name it touched the name and the HP line: VWF rows are full)
 ldx m_tmp+2
 lda chars+CHR_HP,x
 bne +
 MATTR PAL_GREY
 LPTR MStrKO, ptr0
 bra @stword
+
 lda chars+CHR_STATUS,x
 and #ST_POISON
 beq @lv
 MATTR PAL_BLUE
 LPTR MStrPoison, ptr0
@stword:
 jsl PrintStr
 MATTR PAL_WHITE
 bra @lvdone
@lv:
 MATTR PAL_GOLD
 LPTR MStrLv, ptr0
 ldx #2
 jsl PrintRight
 MATTR PAL_WHITE
 ldx m_tmp+2
 lda chars+CHR_LEVEL,x
 ldx #2
 jsl PrintNum
@lvdone:
 ; HP / LP lines
 lda m_tmp+6
 inc a
 inc a
 sta t1
 LPTR MStrHP, ptr0
 ldx m_tmp+2
 lda chars+CHR_HP,x
 sta m_tmp+12
 lda chars+CHR_MHP,x
 sta m_tmp+14
 jsr MnPrintGauge
 lda m_tmp+6
 clc
 adc #3
 ldx m_pcol
 cpx #2
 bcs +
 inc a                   ; main screen: a blank row between HP and LP
+
 sta t1
 LPTR MStrLP, ptr0
 ldx m_tmp+2
 lda chars+CHR_LP,x
 sta m_tmp+12
 lda chars+CHR_MLP,x
 sta m_tmp+14
 jsr MnPrintGauge
 rts

; "HP cur/max" at col m_pcol+8, row t1 (values from col m_pcol+11, 4 digits
; each); label ptr0, values m_tmp+12/14
MnPrintGauge:
 .ai16
 lda m_pcol
 clc
 adc #8
 sta t0
 MATTR PAL_GOLD
 jsl PrintStr
 MATTR PAL_WHITE
 lda m_pcol
 clc
 adc #11
 ldx #4
 ldy m_pcol
 cpy #2
 bcc +
 dec a                   ; picker: cur in cols m_pcol+10..+12, max ends by col 29
 dex
+
 sta t0
 lda m_tmp+12
 jsl PrintNum
 jsr MnCapBegin           ; "/max" as one VWF run: no gap after the slash
 lda #'/'
 jsl PrintChar
 lda m_tmp+14
 ldx #0
 jsl PrintNum
 ldx #0
 jsr MnCapEnd
 rts

; Choose a party member in the party window (cursor at col m_pcol+1).
; In: m_member = starting slot. Out: carry clear, m_member/m_chr set; carry set = B.
MnPickMember:
 .ai16
@fix:
 lda m_member
 jsr MnSlotChar
 cmp #$00FF
 bne @loop
 stz m_member
@loop:
 lda m_pcol
 clc
 adc #7
 sta t0
 lda m_member
 asl a
 jsr MnSlotRow
 sta t1
 jsr MnCursor
 jsr MnFrame
 lda pad_repeat
 bit #PAD_DOWN
 beq @nd
-
 lda m_member
 inc a
 and #3
 sta m_member
 asl a
 jsr MnSlotChar
 cmp #$00FF
 beq -
 jsr MnSfxCursor
 bra @loop
@nd:
 bit #PAD_UP
 beq @nu
-
 lda m_member
 dec a
 and #3
 sta m_member
 asl a
 jsr MnSlotChar
 cmp #$00FF
 beq -
 jsr MnSfxCursor
 bra @loop
@nu:
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr MnSfxCancel
 sec
 rts
+
 bit #PAD_A
 beq @loop
 jsr MnSfxConfirm
 lda m_member
 asl a
 jsr MnSlotChar
 sta m_chr
 clc
 rts

; ---------------------------------------------------------------------------
; Top description window (row 0, height 4) with text ptr0 (or blank).
; ---------------------------------------------------------------------------
MnDescWin:
 .ai16
 lda #2
 sta m_desch
 MWIN 1, 1, 30, 4               ; rows 1-4 (TV-safe); bottom frame row = the next window's top
 rts

MnDescClear:
 .ai16
 lda #2
 sta t0
 lda #2
 sta t1
 lda #28
 sta t2
 lda m_desch
 sta t3
 jsl Bg3FillRect
 rts

; print ptr0 in the description window
MnDescPrint:
 .ai16
 lda ptr0
 pha
 lda ptr0+2
 pha
 jsr MnDescClear
 pla
 sta ptr0+2
 pla
 sta ptr0
 lda #3
 sta t0
 lda #2
 sta t1
 jsl PrintStr
 rts

; ptr0 = description of item A
MnItemDescPtr:
 .ai16
 and #$00FF
 asl a
 tax
 lda.l ItemDescTable,x
 sta ptr0
 lda #^ItemDescTable
 sta ptr0+2
 rts

MnArtDescPtr:
 .ai16
 and #$00FF
 asl a
 tax
 lda.l ArtDescTable,x
 sta ptr0
 lda #^ArtDescTable
 sta ptr0+2
 rts

; X = item id * 8 (ItemTable offset) for item A
MnItemOff:
 .ai16
 and #$00FF
 asl a
 asl a
 asl a
 tax
 rts

; ---------------------------------------------------------------------------
; Items
; ---------------------------------------------------------------------------
MnItems:
 .ai16
 stz m_cur
 stz m_top
@redraw:
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 jsr MnDescWin
 MWIN 1, 4, 30, 23
 MATTR PAL_GOLD
 MPRINT MStrItems, 3, 5
 MATTR PAL_WHITE
@list:
 jsr MnBuildItemList
 lda #2
 sta m_lx
 lda #7
 sta m_ly
 lda #28
 sta m_lw
 lda #9                  ; rows 7-24: the frame's bottom is row 26
 sta m_vis
 lda #2
 sta m_pitch
 lda #MStrNoItems & $FFFF
 sta m_empty
 lda #MnItemRow & $FFFF
 sta m_draw
 lda #MnItemMoved & $FFFF
 sta m_moved
 jsr MnList
 bcc +
 rts
+
 asl a
 tax
 lda m_list,x
 sta m_id
 jsr MnItemOff
 lda.l ItemTable+IT_TYPE,x
 and #$00FF
 cmp #1
 bne @cant
 lda.l ItemTable+IT_KIND,x
 and #$00FF
 cmp #4                  ; escape / damage: battle only
 beq @cant
 cmp #5
 beq @cant
 jsr MnSfxConfirm
 jsr MnCursorKeep
 jsr MnUseItem
 jmp @redraw
@cant:
 jsr MnSfxCancel
 bra @list

; Inventory -> m_list (ids with count > 0), m_count: everything else first,
; then the key items (type 2) at the end (UI review r1 P2 #12).
MnBuildItemList:
 .ai16
 stz m_count
 stz m_tmp+2             ; pass 0: not key items; pass 1: key items
@pass:
 ldx #1
-
 lda inventory,x
 and #$00FF
 beq +
 phx
 txa
 jsr MnItemOff
 lda.l ItemTable+IT_TYPE,x
 and #$00FF
 plx
 cmp #2
 beq @key
 lda m_tmp+2
 bne +
 bra @add
@key:
 lda m_tmp+2
 beq +
@add:
 txa
 phx
 ldx m_count
 pha
 txa
 asl a
 tax
 pla
 sta m_list,x
 inc m_count
 plx
+
 inx
 cpx #256
 bne -
 lda m_tmp+2
 bne +
 inc m_tmp+2
 bra @pass
+
 rts

MnItemRow:
 .ai16
 asl a
 tax
 lda m_list,x
 pha
 tax
 lda inventory,x
 and #$00FF
 sta m_tmp
 lda 1,s
 jsr MnItemOff
 lda.l ItemTable+IT_TYPE,x
 and #$00FF
 cmp #1
 beq +
 MATTR PAL_GREY
+
 lda #3
 sta t0
 pla
 jsr MnPrintItemName
 lda #24
 sta t0
 jsr MnCapBegin           ; "x13" as in battle (UI review r3 P3)
 lda #'x'
 jsl PrintChar
 lda m_tmp
 ldx #0
 jsl PrintNum
 ldx #3
 jsr MnCapEnd
 rts

MnItemMoved:
 .ai16
 lda m_count
 bne +
 jsr MnDescClear
 rts
+
 lda m_cur
 asl a
 tax
 lda m_list,x
 jsr MnItemDescPtr
 jsr MnDescPrint
 rts

; Use item m_id from the field: pick a target in a party window.
MnUseItem:
 .ai16
 lda #MN_PICK_COL
 sta m_pcol
 jsr MnDrawPartyWin
 lda m_id
 jsr MnItemDescPtr
 jsr MnDescPrint
 lda m_id
 jsr MnItemOff
 lda.l ItemTable+IT_USERS,x
 and #$00FF
 cmp #3
 bne @single
 ; whole party: confirm with A
@all:
 jsr MnCursorAll
 jsr MnFrame
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr MnSfxCancel
 jsr MnPortraitsClear
 rts
+
 bit #PAD_A
 beq @all
 jsr MnApplyItemParty
 bcs @fail
 jsr MnConsume
 jsr MnSfxHeal
 jsr MnRedrawParty
 lda m_id
 tax
 lda inventory,x
 and #$00FF
 bne @all
 jsr MnPortraitsClear
 rts
@fail:
 jsr MnSfxCancel
 bra @all
@single:
 stz m_member
@pick:
 jsr MnPickMember
 bcc +
 jsr MnPortraitsClear
 rts
+
 lda m_member
 asl a
 jsr MnSlotChar
 jsr MnApplyItem
 bcs @fail1
 jsr MnConsume
 jsr MnSfxHeal
 lda m_member
 asl a
 jsr MnDrawMember
 lda m_id
 tax
 lda inventory,x
 and #$00FF
 bne @pick
 jsr MnPortraitsClear
 rts
@fail1:
 jsr MnSfxCancel
 bra @pick

; Mark every member with a cursor (party-target items / arts).
MnCursorAll:
 .ai16
 jsr MnCursorOff
 ldx #0
-
 phx
 lda m_pcol
 clc
 adc #7
 sta t0
 txa
 jsr MnSlotRow
 sta t1
 lda #TILE_CURSOR + $20
 jsl PrintChar
 plx
 inx
 inx
 cpx #8
 bne -
 rts

MnRedrawParty:
 .ai16
 ldx #0
-
 phx
 txa
 jsr MnDrawMember
 plx
 inx
 inx
 cpx #8
 bne -
 rts

MnConsume:
 .ai16
 ldx m_id
 A8
 lda inventory,x
 beq +
 dec a
 sta inventory,x
+
 A16
 rts

; Apply consumable m_id to the character record X. Carry set = no effect.
MnApplyItem:
 .ai16
 stx m_tmp+2
 lda m_id
 jsr MnItemOff
 lda.l ItemTable+IT_POWER,x
 sta m_tmp+4
 lda.l ItemTable+IT_KIND,x
 and #$00FF
 ldx m_tmp+2
 cmp #0
 bne +
 lda m_tmp+4
 jmp MnHealHp
+
 cmp #1
 bne +
 lda m_tmp+4
 jmp MnHealLp
+
 cmp #2
 bne +
 lda m_tmp+4
 jmp MnRevive
+
 cmp #3
 bne +
 jmp MnCure
+
 cmp #6
 bne +
 jmp MnFullRestore
+
 sec
 rts

; Party-wide item: apply to every member; carry clear if anyone was helped.
MnApplyItemParty:
 .ai16
 stz m_tmp+6
 ldx #0
-
 phx
 txa
 jsr MnSlotChar
 cmp #$00FF
 beq +
 jsr MnApplyItem
 bcs +
 inc m_tmp+6
+
 plx
 inx
 inx
 cpx #8
 bne -
 lda m_tmp+6
 bne +
 sec
 rts
+
 clc
 rts

; Heal A HP on record X (alive, not full). Carry set = no effect.
MnHealHp:
 .ai16
 sta t6
 lda chars+CHR_HP,x
 beq @no
 cmp chars+CHR_MHP,x
 bcs @no
 clc
 adc t6
 bcs +
 cmp chars+CHR_MHP,x
 bcc ++
+
 lda chars+CHR_MHP,x
++
 sta chars+CHR_HP,x
 clc
 rts
@no:
 sec
 rts

MnHealLp:
 .ai16
 sta t6
 lda chars+CHR_HP,x
 beq @no
 lda chars+CHR_LP,x
 cmp chars+CHR_MLP,x
 bcs @no
 clc
 adc t6
 cmp chars+CHR_MLP,x
 bcc +
 lda chars+CHR_MLP,x
+
 sta chars+CHR_LP,x
 clc
 rts
@no:
 sec
 rts

; Revive with A percent of max HP.
MnRevive:
 .ai16
 sta t1
 lda chars+CHR_HP,x
 bne @no
 phx
 lda chars+CHR_MHP,x
 sta t0
 jsl Mul16
 lda t2
 sta t0
 lda #100
 sta t1
 jsl Div16
 plx
 lda t0
 bne +
 inc a
+
 sta chars+CHR_HP,x
 A8
 stz chars+CHR_STATUS,x
 A16
 clc
 rts
@no:
 sec
 rts

MnCure:
 .ai16
 lda chars+CHR_HP,x
 beq @no
 lda chars+CHR_STATUS,x
 and #$00FF
 beq @no
 A8
 stz chars+CHR_STATUS,x
 A16
 clc
 rts
@no:
 sec
 rts

MnFullRestore:
 .ai16
 lda chars+CHR_HP,x
 cmp chars+CHR_MHP,x
 bne +
 lda chars+CHR_LP,x
 cmp chars+CHR_MLP,x
 bne +
 lda chars+CHR_STATUS,x
 and #$00FF
 bne +
 sec
 rts
+
 lda chars+CHR_MHP,x
 sta chars+CHR_HP,x
 lda chars+CHR_MLP,x
 sta chars+CHR_LP,x
 A8
 stz chars+CHR_STATUS,x
 A16
 clc
 rts

; ---------------------------------------------------------------------------
; Arts
; ---------------------------------------------------------------------------
MnArts:
 .ai16
 jsr MnCursorKeep
 lda #MN_MAIN_COL
 sta m_pcol
 jsr MnPickMember
 bcc +
 rts
+
 lda m_chr
 sta m_caster
 stz m_cur
 stz m_top
@redraw:
 lda m_caster
 sta m_chr
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 jsr MnDescWin
 MWIN 1, 4, 30, 6
 ; caster header: face (rows 8-39 of the portrait: eyes to chin), name, LP
 lda #16
 sta t0
 lda #40
 sta t1
 lda #1
 sta t2
 lda #4
 sta t3
 ldx #0
 lda m_chr
 jsr MnFaceShow
 lda #9
 sta t0
 lda #6
 sta t1
 lda m_chr
 jsr MnPrintCharName
 jsr MnArtsHeaderLp
 MWIN 1, 10, 30, 17
@list:
 jsr MnBuildArtList
 lda #2
 sta m_lx
 lda #11
 sta m_ly
 lda #28
 sta m_lw
 lda #7                  ; rows 11-24: the frame's bottom is row 26
 sta m_vis
 lda #2
 sta m_pitch
 lda #MStrNoArts & $FFFF
 sta m_empty
 lda #MnArtRow & $FFFF
 sta m_draw
 lda #MnArtMoved & $FFFF
 sta m_moved
 jsr MnList
 bcc +
 rts
+
 asl a
 tax
 lda m_list,x
 sta m_id
 jsr MnArtOff
 lda.l ArtTable+AR_KIND,x
 and #$00FF
 cmp #1
 beq +
 cmp #5
 beq +
 jsr MnSfxCancel
 bra @list
+
 jsr MnArtCanPay
 bcc +
 jsr MnSfxCancel
 bra @list
+
 jsr MnSfxConfirm
 jsr MnCursorKeep
 jsr MnCastArt
 jmp @redraw

MnArtsHeaderLp:
 .ai16
 lda #18
 sta t0
 lda #6
 sta t1
 MATTR PAL_GOLD
 LPTR MStrLP, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 lda m_caster
 jsl CharOffset
 lda #21
 sta t0
 lda chars+CHR_MLP,x
 pha
 lda chars+CHR_LP,x
 ldx #4
 jsl PrintNum
 jsr MnCapBegin           ; "/max" as one VWF run: no gap after the slash
 lda #'/'
 jsl PrintChar
 pla
 ldx #0
 jsl PrintNum
 ldx #0
 jsr MnCapEnd
 rts

; X = ArtTable offset for art A
MnArtOff:
 .ai16
 and #$00FF
 asl a
 asl a
 asl a
 tax
 rts

; Carry clear if m_chr has LP for art m_id.
MnArtCanPay:
 .ai16
 lda m_id
 jsr MnArtOff
 lda.l ArtTable+AR_LP,x
 and #$00FF
 sta t6
 lda m_caster
 jsl CharOffset
 lda chars+CHR_HP,x
 beq @no
 lda chars+CHR_LP,x
 cmp t6
 bcc @no
 clc
 rts
@no:
 sec
 rts

; Learned arts of m_chr -> m_list.
MnBuildArtList:
 .ai16
 stz m_count
 lda m_chr
 jsl CharOffset
 stx m_tmp+2
 ldy #0                  ; art id
-
 cpy #NUM_PARTY_ARTS
 bcs @done
 tya
 lsr a
 lsr a
 lsr a
 clc
 adc m_tmp+2
 tax
 lda chars+CHR_ARTS,x
 sta m_tmp+4
 tya
 and #7
 tax
 lda m_tmp+4
 and BitMask8,x
 and #$00FF
 beq +
 lda m_count
 asl a
 tax
 tya
 sta m_list,x
 inc m_count
+
 iny
 bra -
@done:
 rts

MnArtRow:
 .ai16
 asl a
 tax
 lda m_list,x
 pha
 jsr MnArtOff
 lda.l ArtTable+AR_KIND,x
 and #$00FF
 cmp #1
 beq +
 cmp #5
 beq +
 MATTR PAL_GREY
+
 lda #3
 sta t0
 lda 1,s
 jsr MnPrintArtName
 lda #22
 sta t0
 LPTR MStrLP, ptr0
 jsl PrintStr
 inc t0
 pla
 jsr MnArtOff
 lda.l ArtTable+AR_LP,x
 and #$00FF
 ldx #3
 jsl PrintNum
 rts

MnArtMoved:
 .ai16
 lda m_count
 bne +
 jsr MnDescClear
 rts
+
 lda m_cur
 asl a
 tax
 lda m_list,x
 jsr MnArtDescPtr
 jsr MnDescPrint
 rts

; Cast healing art m_id from m_chr on a target chosen in a party window.
MnCastArt:
 .ai16
 lda #MN_PICK_COL
 sta m_pcol
 jsr MnDrawPartyWin
 lda m_id
 jsr MnArtOff
 lda.l ArtTable+AR_TARGET,x
 and #$00FF
 cmp #3
 bne @single
@all:
 jsr MnCursorAll
 jsr MnFrame
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr MnSfxCancel
 rts
+
 bit #PAD_A
 beq @all
 jsr MnArtCanPay
 bcs @fail
 stz m_tmp+6
 ldx #0
-
 phx
 txa
 jsr MnSlotChar
 cmp #$00FF
 beq +
 jsr MnArtApply
 bcs +
 inc m_tmp+6
+
 plx
 inx
 inx
 cpx #8
 bne -
 lda m_tmp+6
 beq @fail
 jsr MnArtPay
 jsr MnSfxHeal
 jsr MnRedrawParty
 bra @all
@fail:
 jsr MnSfxCancel
 bra @all
@single:
 stz m_member
@pick:
 jsr MnPickMember
 bcc +
 rts
+
 jsr MnArtCanPay
 bcs @fail1
 lda m_member
 asl a
 jsr MnSlotChar
 jsr MnArtApply
 bcs @fail1
 jsr MnArtPay
 jsr MnSfxHeal
 jsr MnRedrawParty
 bra @pick
@fail1:
 jsr MnSfxCancel
 bra @pick

; m_chr pays the LP cost of m_id.
MnArtPay:
 .ai16
 lda m_id
 jsr MnArtOff
 lda.l ArtTable+AR_LP,x
 and #$00FF
 sta t6
 lda m_caster
 jsl CharOffset
 lda chars+CHR_LP,x
 sec
 sbc t6
 sta chars+CHR_LP,x
 rts

; Apply art m_id (cast by m_chr) to record X. Carry set = no effect.
MnArtApply:
 .ai16
 stx m_tmp+2
 lda m_id
 jsr MnArtOff
 lda.l ArtTable+AR_POWER,x
 sta m_tmp+4
 lda.l ArtTable+AR_KIND,x
 and #$00FF
 cmp #5
 bne +
 ldx m_tmp+2
 lda m_tmp+4
 jmp MnRevive
+
 ; heal: power * (mag + 24) / 32
 lda m_caster
 jsr MnCalcStatsBase
 lda m_stat+4
 clc
 adc #24
 sta t0
 lda m_tmp+4
 sta t1
 jsl Mul16
 lda t2
 lsr t3
 ror a
 lsr t3
 ror a
 lsr t3
 ror a
 lsr t3
 ror a
 lsr t3
 ror a
 ldx m_tmp+2
 jmp MnHealHp

; ---------------------------------------------------------------------------
; Stats with equipment: A = char id -> m_stat (atk def mag res agi luck).
; m_ovs/m_ovi override one equipment slot (0 weapon 1 armor 2 charm).
; ---------------------------------------------------------------------------
MnCalcStatsBase:
 .ai16
 pha
 lda #$FFFF
 sta m_ovs
 pla
MnCalcStats:
 .ai16
 jsl CharOffset
 stx m_tmp+14
 lda chars+CHR_STR,x
 sta m_stat
 lda chars+CHR_DEF,x
 sta m_stat+2
 lda chars+CHR_MAG,x
 sta m_stat+4
 lda chars+CHR_RES,x
 sta m_stat+6
 lda chars+CHR_AGI,x
 sta m_stat+8
 lda chars+CHR_LUCK,x
 sta m_stat+10
 ; weapon
 lda #0
 jsr MnEquipOf
 jsr MnItemOff
 lda.l ItemTable+IT_POWER,x
 clc
 adc m_stat
 sta m_stat
 ; armour
 lda #1
 jsr MnEquipOf
 jsr MnItemOff
 lda.l ItemTable+IT_POWER,x
 clc
 adc m_stat+2
 sta m_stat+2
 lda.l ItemTable+IT_P2,x
 and #$00FF
 clc
 adc m_stat+6
 sta m_stat+6
 ; charm
 lda #2
 jsr MnEquipOf
 and #$00FF
 bne +
 rts
+
 jsr MnItemOff
 lda.l ItemTable+IT_POWER,x
 sta t6
 lda.l ItemTable+IT_KIND,x
 and #$00FF
 asl a
 tax
 jmp (MnCharmJump,x)

MnCharmJump:
 .dw MnCharmNone & $FFFF, MnCharmDef & $FFFF, MnCharmAgi & $FFFF, MnCharmMag & $FFFF
 .dw MnCharmStr & $FFFF, MnCharmNone & $FFFF, MnCharmNone & $FFFF, MnCharmLuck & $FFFF
 .dw MnCharmAll & $FFFF
MnCharmNone:
 rts
MnCharmDef:
 ldx #2
 bra MnCharmAdd
MnCharmAgi:
 ldx #8
 bra MnCharmAdd
MnCharmMag:
 ldx #4
 bra MnCharmAdd
MnCharmStr:
 ldx #0
 bra MnCharmAdd
MnCharmLuck:
 ldx #10
MnCharmAdd:
 .ai16
 lda m_stat,x
 clc
 adc t6
 sta m_stat,x
 rts
MnCharmAll:
 .ai16
 ldx #0
-
 lda m_stat,x
 clc
 adc t6
 sta m_stat,x
 inx
 inx
 cpx #10
 bne -
 rts

; A = slot (0 weapon 1 armor 2 charm) -> A = item id equipped (honours m_ovs).
MnEquipOf:
 .ai16
 cmp m_ovs
 bne +
 lda m_ovi
 rts
+
 clc
 adc m_tmp+14
 tax
 lda chars+CHR_WEAPON,x
 and #$00FF
 rts

; ---------------------------------------------------------------------------
; Equip
; ---------------------------------------------------------------------------
MnEquip:
 .ai16
 jsr MnCursorKeep
 lda #MN_MAIN_COL
 sta m_pcol
 jsr MnPickMember
 bcc +
 rts
+
 stz m_slot
@redraw:
 jsr MnEquipScreen
@slots:
 lda #$FFFF
 sta m_ovs
 jsr MnEquipStats
 jsr MnEquipSlotDesc
@sloop:
 lda #2
 sta t0
 lda m_slot
 asl a
 clc
 adc m_slot
 adc #7
 sta t1
 jsr MnCursor
 jsr MnFrame
 lda pad_repeat
 bit #PAD_DOWN
 beq +
 lda m_slot
 inc a
 cmp #3
 bcc ++
 lda #0
++
 sta m_slot
 jsr MnSfxCursor
 jsr MnEquipSlotDesc
 bra @sloop
+
 bit #PAD_UP
 beq +
 lda m_slot
 dec a
 bpl ++
 lda #2
++
 sta m_slot
 jsr MnSfxCursor
 jsr MnEquipSlotDesc
 bra @sloop
+
 bit #PAD_L | PAD_R
 beq +
 jsr MnNextMember
 bra @redraw
+
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr MnSfxCancel
 rts
+
 bit #PAD_A
 beq @sloop
 jsr MnSfxConfirm
 jsr MnCursorKeep
 ; candidate list
 jsr MnBuildEquipList
 stz m_cur
 stz m_top
 lda #2
 sta m_lx
 lda #18
 sta m_ly
 lda #28
 sta m_lw
 lda #4
 sta m_vis
 lda #2
 sta m_pitch
 lda #MStrNoEquip & $FFFF
 sta m_empty
 lda #MnEquipRow & $FFFF
 sta m_draw
 lda #MnEquipMoved & $FFFF
 sta m_moved
 jsr MnList
 bcs @back
 asl a
 tax
 lda m_list,x
 jsr MnDoEquip
 jsr MnSfxConfirm
@back:
 jsr MnCursorOff
 ; clear the candidate list (the window interior: cols 2-29, rows 18-25)
 lda #2
 sta t0
 lda #18
 sta t1
 lda #28
 sta t2
 lda #8
 sta t3
 jsl Bg3FillRect
 jsr MnEquipSlots
 jmp @slots

; L/R: next present party member
; L / Left goes back, R / Right forward (pad_pressed), from the shown member
; m_chr (UI review r1 P2 #14: L went forward, the first press used a stale slot).
MnNextMember:
 .ai16
 and #PAD_L | PAD_LEFT
 beq +
 lda #3                  ; -1 mod 4
+
 bne +
 lda #1
+
 sta m_tmp+8
 jsr MnSfxCursor
 ; the slot of the member on screen
 ldx #0
-
 lda party,x
 and #$00FF
 cmp m_chr
 beq +
 inx
 cpx #4
 bne -
 ldx #0
+
 stx m_member
-
 lda m_member
 clc
 adc m_tmp+8
 and #3
 sta m_member
 asl a
 jsr MnSlotChar
 cmp #$00FF
 beq -
 sta m_chr
 rts

MnEquipScreen:
 .ai16
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 jsr MnDescWin
 MWIN 1, 4, 16, 14             ; rows 4-17: Lck (row 15) clear of the frame (UI review r3 P2-2)
 MWIN 17, 4, 14, 14
 MWIN 1, 17, 30, 10           ; candidates: rows 18-25 inside the frame (TV-safe bottom row 26)
 lda #3
 sta t0
 lda #5
 sta t1
 MATTR PAL_BLUE
 lda m_chr
 jsr MnPrintCharName
 MATTR PAL_WHITE
 MATTR PAL_GOLD
 MPRINT MStrStatNames, 18, 5       ; col 18: the 3-digit values (cols 21-23) cut "Mag" / "Res" at 19 (UI r4 P2-6)
 MATTR PAL_WHITE
 jsr MnEquipSlots
 rts

MnEquipSlots:
 .ai16
 lda #3
 sta t0
 lda #7
 sta t1
 lda #13
 sta t2
 lda #8
 sta t3
 jsl Bg3FillRect
 MATTR PAL_GOLD
 MPRINT MStrSlotNames3, 3, 7
 MATTR PAL_WHITE
 lda m_chr
 jsl CharOffset
 stx m_tmp+14
 stz m_tmp+12
-
 lda m_tmp+12
 asl a
 clc
 adc m_tmp+12
 adc #8
 sta t1
 lda #3                  ; names up to 14 letters (VWF): cols 3-15
 sta t0
 lda m_tmp+12
 clc
 adc m_tmp+14
 tax
 lda chars+CHR_WEAPON,x
 and #$00FF
 bne +
 LPTR MStrNone, ptr0
 jsl PrintStr
 bra ++
+
 jsr MnPrintItemName
++
 inc m_tmp+12
 lda m_tmp+12
 cmp #3
 bne -
 rts

; description of the equipped item in m_slot
MnEquipSlotDesc:
 .ai16
 lda m_chr
 jsl CharOffset
 txa
 clc
 adc m_slot
 tax
 lda chars+CHR_WEAPON,x
 and #$00FF
 jsr MnItemDescPtr
 jsr MnDescPrint
 rts

; Draw stat column: current values (m_ovs = $FFFF) or current -> preview.
MnEquipStats:
 .ai16
 lda m_ovs
 pha
 lda m_ovi
 pha
 lda m_chr
 jsr MnCalcStatsBase
 ldx #0
-
 lda m_stat,x
 sta m_stat2,x
 inx
 inx
 cpx #12
 bne -
 pla
 sta m_ovi
 pla
 sta m_ovs
 cmp #$FFFF
 beq +
 lda m_chr
 jsr MnCalcStats
+
 ; rows 5, 7 .. 15: name at col 19, current at cols 21-23, arrow at 25, new at
 ; cols 27-29 (UI review r1 P2 #8: a space each side of the arrow; TV-safe: frame col 30)
 stz m_tmp+12
@row:
 lda m_tmp+12
 asl a
 clc
 adc #5
 sta t1
 lda #21
 sta t0
 lda m_tmp+12
 asl a
 tax
 lda m_stat2,x
 ldx #3
 jsl PrintNum
 lda m_ovs
 cmp #$FFFF
 bne +
 lda #' '
 jsl PrintChar
 lda #' '
 jsl PrintChar
 lda #' '
 jsl PrintChar
 lda #' '
 jsl PrintChar
 lda #' '
 jsl PrintChar
 lda #' '
 jsl PrintChar
 bra @next
+
 lda #25
 sta t0
 lda #TILE_RARROW + $20
 jsl PrintChar
 inc t0
 lda m_tmp+12
 asl a
 tax
 lda m_stat,x
 cmp m_stat2,x
 beq ++
 bcc +
 MATTR PAL_GOLD
 bra ++
+
 MATTR PAL_GREY
++
 lda m_tmp+12
 asl a
 tax
 lda m_stat,x
 ldx #3
 jsl PrintNum
 MATTR PAL_WHITE
@next:
 inc m_tmp+12
 lda m_tmp+12
 cmp #6
 bne @row
 rts

; Items in the inventory that m_chr can wear in m_slot -> m_list
; (charm slot also offers "remove" as id 0).
MnBuildEquipList:
 .ai16
 stz m_count
 lda m_slot
 cmp #2
 bne +
 stz m_list
 inc m_count
+
 lda m_slot
 clc
 adc #3
 sta m_tmp+10            ; wanted item type
 lda m_chr
 tax
 lda BitMask8,x
 and #$00FF
 sta m_tmp+8             ; user bit
 ldy #1
-
 lda inventory,y
 and #$00FF
 beq +
 tya
 jsr MnItemOff
 lda.l ItemTable+IT_TYPE,x
 and #$00FF
 cmp m_tmp+10
 bne +
 lda.l ItemTable+IT_USERS,x
 and m_tmp+8
 beq +
 lda m_count
 asl a
 tax
 tya
 sta m_list,x
 inc m_count
+
 iny
 cpy #256
 bne -
 rts

MnEquipRow:
 .ai16
 asl a
 tax
 lda m_list,x
 bne +
 lda #3
 sta t0
 LPTR MStrRemove, ptr0
 jsl PrintStr
 rts
+
 pha
 lda #3
 sta t0
 lda 1,s
 jsr MnPrintItemName
 lda #24
 sta t0
 jsr MnCapBegin           ; "x13" as in battle (UI review r3 P3)
 lda #'x'
 jsl PrintChar
 plx
 lda inventory,x
 and #$00FF
 ldx #0
 jsl PrintNum
 ldx #3
 jsr MnCapEnd
 rts

MnEquipMoved:
 .ai16
 lda m_count
 bne +
 rts
+
 lda m_cur
 asl a
 tax
 lda m_list,x
 sta m_ovi
 jsr MnItemDescPtr
 jsr MnDescPrint
 lda m_slot
 sta m_ovs
 jsr MnEquipStats
 rts

; Equip item A in m_slot for m_chr (old item back to the inventory).
MnDoEquip:
 .ai16
 sta m_tmp+10
 lda m_chr
 jsl CharOffset
 txa
 clc
 adc m_slot
 tax
 lda chars+CHR_WEAPON,x
 and #$00FF
 beq +
 phx
 ldx #1
 jsl AddItem
 plx
+
 A8
 lda m_tmp+10
 sta chars+CHR_WEAPON,x
 A16
 lda m_tmp+10
 beq +
 ldx #1
 jsl RemoveItem
+
 rts

; ---------------------------------------------------------------------------
; Status
; ---------------------------------------------------------------------------
MnStatus:
 .ai16
 jsr MnCursorKeep
 lda #MN_MAIN_COL
 sta m_pcol
 jsr MnPickMember
 bcc @show
 rts
@show:
 jsr MnStatusScreen
@loop:
 jsr MnFrame
 lda pad_pressed
 bit #PAD_L | PAD_R | PAD_RIGHT | PAD_LEFT
 beq +
 jsr MnNextMember
 bra @show
+
 bit #PAD_B | PAD_A
 beq @loop
 jsr MnSfxCancel
 rts

; Status (TV-safe: frames on cols 1-30, rows 1-26). Header window rows 1-12: the
; hero's 48x48 face (x 16-63, y 16-63), name + Lv on row 2 from col 9, title row 4,
; HP row 6, LP row 8, Exp. / Next on rows 6 / 8 at the right. Stats (rows 14-24, every
; other row) bottom left (cols 1-13), equipment bottom right (cols 14-30: label,
; then the item a row lower and one col in, 14 letters fit). UI review r1 P1 #3: the old rows were 8 px apart.
MnStatusScreen:
 .ai16
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 MWIN 1, 1, 30, 12
 MWIN 1, 12, 13, 15
 MWIN 14, 12, 17, 15
 lda #16                 ; the hero's face, whole (UI review r2 P2-6)
 sta t0
 lda #16
 sta t1
 stz t2
 lda #6
 sta t3
 ldx #0
 lda m_chr
 jsr MnFaceShow
 lda #9
 sta t0
 lda #2
 sta t1
 lda m_chr
 jsr MnPrintCharName
 ; title
 lda m_chr
 asl a
 tax
 lda.l CharTitles,x
 sta ptr0
 lda #^CharTitles
 sta ptr0+2
 lda #9
 sta t0
 lda #4
 sta t1
 MATTR PAL_BLUE
 jsl PrintStr
 MATTR PAL_GOLD
 MPRINT MStrLv, 17, 2
 MPRINT MStrStatusTop, 9, 6
 MPRINT MStrXpLabels, 20, 6
 MATTR PAL_WHITE
 lda m_chr
 jsl CharOffset
 stx m_tmp+14
 ; level
 lda #20
 sta t0
 lda #2
 sta t1
 lda chars+CHR_LEVEL,x
 ldx #2
 jsl PrintNum
 ; HP / LP
 lda #6
 sta t1
 ldx m_tmp+14
 lda chars+CHR_MHP,x
 pha
 lda chars+CHR_HP,x
 jsr MnStatusGauge
 lda #8
 sta t1
 ldx m_tmp+14
 lda chars+CHR_MLP,x
 pha
 lda chars+CHR_LP,x
 jsr MnStatusGauge
 ; XP and next
 ldx m_tmp+14
 lda chars+CHR_XP,x
 sta m_total
 lda chars+CHR_XP+2,x
 sta m_total+2
 lda #23
 sta t0
 lda #6
 sta t1
 jsr MnNum32
 ldx m_tmp+14
 lda chars+CHR_LEVEL,x
 cmp #MAX_LEVEL
 bcc +
 stz m_total
 stz m_total+2
 bra ++
+
 inc a
 asl a
 asl a
 tax
 lda.l XpTable,x
 sta m_total
 lda.l XpTable+2,x
 sta m_total+2
 ldx m_tmp+14
 lda m_total
 sec
 sbc chars+CHR_XP,x
 sta m_total
 lda m_total+2
 sbc chars+CHR_XP+2,x
 sta m_total+2
++
 lda #23
 sta t0
 lda #8
 sta t1
 jsr MnNum32
 ; stats
 MATTR PAL_GOLD
 MPRINT MStrStatNames2, 3, 14
 MPRINT MStrSlotNames3, 16, 14
 MATTR PAL_WHITE
 lda m_chr
 jsr MnCalcStatsBase
 stz m_tmp+12
-
 lda m_tmp+12
 asl a
 clc
 adc #14
 sta t1
 lda #10
 sta t0
 lda m_tmp+12
 asl a
 tax
 lda m_stat,x
 ldx #3
 jsl PrintNum
 inc m_tmp+12
 lda m_tmp+12
 cmp #6
 bne -
 ; equipment names under slot labels (rows 15, 18, 21)
 stz m_tmp+12
-
 lda m_tmp+12
 asl a
 clc
 adc m_tmp+12
 adc #15
 sta t1
 lda #17                 ; names up to 14 letters: cols 17-30
 sta t0
 lda m_tmp+12
 clc
 adc m_tmp+14
 tax
 lda chars+CHR_WEAPON,x
 and #$00FF
 bne +
 LPTR MStrNone, ptr0
 jsl PrintStr
 bra ++
+
 jsr MnPrintItemName
++
 inc m_tmp+12
 lda m_tmp+12
 cmp #3
 bne -
 rts

; "cur/max" from col 12, row t1: A = cur, max on the stack (under the return)
MnStatusGauge:
 .ai16
 pha
 lda #12
 sta t0
 pla
 ldx #4
 jsl PrintNum
 jsr MnCapBegin           ; "/max" as one VWF run: no gap after the slash
 lda #'/'
 jsl PrintChar
 lda 3,s
 ldx #0
 jsl PrintNum
 ldx #0
 jsr MnCapEnd
 pla                     ; return address
 sta 1,s                 ; over the max: the caller's pha is consumed
 rts

; ---------------------------------------------------------------------------
; Order: swap two party members (the first one leads on the field).
; ---------------------------------------------------------------------------
MnOrder:
 .ai16
 jsr MnCursorKeep
 lda #MN_MAIN_COL
 sta m_pcol
 stz m_member
 jsr MnPickMember
 bcc +
 rts
+
 lda m_member
 sta m_tmp+10
 ; mark the first choice: a gold cursor stays on it, and the white one starts on
 ; the next member (UI review r4 P1-1: the frame did not change after the pick)
 lda #PAL_GOLD
 sta m_curattr
 lda m_pcol
 clc
 adc #7
 sta t0
 lda m_member
 asl a
 jsr MnSlotRow
 sta t1
 jsr MnCursor
 jsr MnCursorKeep
 lda #PAL_WHITE
 sta m_curattr
-
 lda m_member
 inc a
 and #3
 sta m_member
 asl a
 jsr MnSlotChar
 cmp #$00FF
 beq -
 jsr MnPickMember
 bcc +
 jsr MnDrawMain
 rts
+
 lda m_member
 tax
 ldy m_tmp+10
 A8
 lda party,x
 pha
 lda party,y
 sta party,x
 pla
 sta party,y
 A16
 jsr MnDrawMain
 jmp MnOrder

; ---------------------------------------------------------------------------
; Strings
; ---------------------------------------------------------------------------
MStrMainCmds:
 .db "Items", $0A, $0A, "Arts", $0A, $0A, "Equip", $0A, $0A, "Status", $0A, $0A
 .db "Order", $0A, $0A, "Options", $0A, $0A, "Save", 0
MStrSave: .db "Save", 0
MStrTime: .db "Time", 0
MStrGold: .db "Gold", 0
MStrLocation: .db "Location", 0
MStrLv: .db "Lv", 0
MStrHP: .db "HP", 0
MStrLP: .db "LP", 0
MStrKO: .db "Fallen", 0
MStrPoison: .db "Poisoned", 0
MStrItems: .db "Items", 0
MStrNone: .db "-", 0
MStrRemove: .db "(Remove)", 0
MStrStatNames: .db "Atk", $0A, $0A, "Def", $0A, $0A, "Mag", $0A, $0A, "Res", $0A, $0A, "Agi", $0A, $0A, "Lck", 0
MStrStatNames2: .db "Attack", $0A, $0A, "Defense", $0A, $0A, "Magic", $0A, $0A, "Resist", $0A, $0A
 .db "Agility", $0A, $0A, "Luck", 0
MStrSlotNames: .db "Weapon", $0A, $0A, "Armor", $0A, $0A, "Charm", 0
MStrSlotNames3: .db "Weapon", $0A, $0A, $0A, "Armor", $0A, $0A, $0A, "Charm", 0
MStrStatusTop: .db "HP", $0A, $0A, "LP", 0
MStrXpLabels: .db "Exp", $0A, $0A, "Next", 0

CharTitles:
 .dw TitleMira & $FFFF, TitleOsk & $FFFF, TitlePell & $FFFF, TitleTamsin & $FFFF
TitleMira: .db "Keeper's daughter", 0
TitleOsk: .db "Salvage diver", 0
TitlePell: .db "Runaway scholar", 0
TitleTamsin: .db "Admiralty officer", 0

MStrNoItems: .db "No items.", 0
MStrNoArts:  .db "No Arts learned yet.", 0
MStrNoEquip: .db "Nothing to equip here.", 0
