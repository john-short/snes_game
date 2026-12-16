; ---------------------------------------------------------------------------
; Shops and inns.
; ---------------------------------------------------------------------------

; Script "shop" command (jsl): A = shop id.
ShopMenu:
 php
 AI16
 phb
 SETDB $80
 and #$00FF
 sta m_shop
 jsr MnBegin
 stz m_main
 ; open on the wares: a Buy/Sell/Leave row over an empty panel read as an empty shop (human playtest r2).
 ; B from the list falls back to the row as before.
 jsr MnShopScreen
 lda #2
 sta t0
 lda #6
 sta t1
 jsr MnCursor
 jsr MnCursorKeep
 jsr MnShopBuy
@top:
 jsr MnShopScreen
@mode:
 ; Buy / Sell / Leave
 lda m_main
 asl a
 sta t0
 asl a
 clc
 adc t0                  ; *6 -> columns 2, 8, 14
 inc a
 inc a
 sta t0
 lda #6
 sta t1
 jsr MnCursor
 jsr MnFrame
 lda pad_repeat
 bit #PAD_RIGHT
 beq +
 lda m_main
 inc a
 cmp #3
 bcc ++
 lda #0
++
 sta m_main
 jsr MnSfxCursor
 bra @mode
+
 bit #PAD_LEFT
 beq +
 lda m_main
 dec a
 bpl ++
 lda #2
++
 sta m_main
 jsr MnSfxCursor
 bra @mode
+
 lda pad_pressed
 bit #PAD_B
 bne @leave
 bit #PAD_A
 beq @mode
 lda m_main
 cmp #2
 beq @leave
 jsr MnSfxConfirm
 jsr MnCursorKeep
 lda m_main
 bne +
 jsr MnShopBuy
 bra @top
+
 jsr MnShopSell
 bra @top
@leave:
 jsr MnSfxCancel
 jsr MnEnd
-
 jsl WaitFrame
 lda pad_held
 and #PAD_A | PAD_B
 bne -
 plb
 plp
 rtl

MnShopScreen:
 .ai16
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 MWIN 1, 1, 30, 5               ; TV-safe (cols 1-30, rows 1-26); frames share border rows (UI r1 P3-18)
 lda #3
 sta m_desch
 MWIN 1, 5, 21, 4
 MPRINT MStrShopBuy, 3, 6
 MPRINT MStrShopSell, 9, 6
 MPRINT MStrShopLeave, 15, 6
 MWIN 21, 5, 10, 4
 jsr MnShopGold
 MWIN 1, 8, 30, 14              ; list rows 9-20 (the list clears vis * pitch rows)
 MWIN 1, 21, 30, 6              ; panel: who gains from the highlighted gear (UI r4 P1-3)
 LPTR MStrWelcome, ptr0
 jsr MnDescPrint
 rts

MnShopGold:
 .ai16
 lda gold
 sta m_total
 lda gold+2
 sta m_total+2
 lda #22
 sta t0
 lda #6
 sta t1
 jsr MnNum32
 MATTR PAL_GOLD
 lda #'G'
 jsl PrintChar
 MATTR PAL_WHITE
 rts

; ptr2 = shop list (count, ids...) for m_shop
MnShopPtr:
 .ai16
 lda m_shop
 asl a
 tax
 lda.l ShopTable,x
 sta ptr2
 lda #^ShopTable
 sta ptr2+2
 rts

MnShopList:
 .ai16
 lda #2
 sta m_lx
 lda #9
 sta m_ly
 lda #28
 sta m_lw
 lda #6                  ; rows 9-20: the panel under it starts at row 21
 sta m_vis
 lda #2
 sta m_pitch
 rts

MnShopBuy:
 .ai16
 jsr MnShopPtr
 lda [ptr2]
 and #$00FF
 sta m_count
 stz m_tmp
 ldx #0
 ldy #1
-
 lda m_tmp
 cmp m_count
 bcs +
 lda [ptr2],y
 and #$00FF
 sta m_list,x
 inx
 inx
 iny
 inc m_tmp
 bra -
+
 stz m_cur
 stz m_top
@list:
 jsr MnShopList
 lda #MnBuyRow & $FFFF
 sta m_draw
 lda #MnShopMoved & $FFFF
 sta m_moved
 jsr MnList
 bcc +
 rts
+
 asl a
 tax
 lda m_list,x
 sta m_id
 ; price
 jsr MnItemOff
 lda.l ItemTable+IT_PRICE,x
 sta m_price
 ; max = min(99 - owned, gold / price)
 ldx m_id
 lda inventory,x
 and #$00FF
 sta t0
 lda #99
 sec
 sbc t0
 sta m_max
 beq @no
 lda gold+2
 bne +                   ; lots of gold
 lda gold
 sta t0
 lda m_price
 sta t1
 jsl Div16
 lda t0
 beq @no
 cmp m_max
 bcs +
 sta m_max
+
 jsr MnSfxConfirm
 jsr MnQuantity
 bcs @list
 ; pay and add
 lda m_total
 sta t0
 lda gold
 sec
 sbc m_total
 sta gold
 lda gold+2
 sbc m_total+2
 sta gold+2
 lda m_id
 ldx m_qty
 jsl AddItem
 lda #SFX_COIN
 jsr MnSfx
 jsr MnShopGold
 jmp @list
@no:
 lda #SFX_ERROR             ; can't afford it, or no room
 jsr MnSfx
 jmp @list

MnBuyRow:
 .ai16
 asl a
 tax
 lda m_list,x
 pha
 jsr MnItemOff
 lda.l ItemTable+IT_PRICE,x
 sta m_tmp+8
 ; grey when unaffordable
 lda gold+2
 bne +
 lda gold
 cmp m_tmp+8
 bcs +
 MATTR PAL_GREY
+
 lda #3
 sta t0
 pla
 jsr MnPrintItemName
 lda #22
 sta t0
 lda m_tmp+8
 ldx #5
 jsl PrintNum
 lda #'G'
 jsl PrintChar
 rts

; Show description plus how many are owned / equipped by whom.
MnShopMoved:
 .ai16
 jsr MnShopPanelClear
 lda m_count
 bne +
 jsr MnDescClear
 rts
+
 lda m_cur
 asl a
 tax
 lda m_list,x
 sta m_tmp+10
 jsr MnItemDescPtr
 jsr MnDescPrint
 ; "Owned n" on row 4, a row under the description: the bag plus the copies the
 ; party wears (UI review r3 P2-7; r4 P1-3: it was the 2nd of three 8 px lines)
 lda #3
 sta t0
 lda #4
 sta t1
 MATTR PAL_GOLD
 LPTR MStrOwned, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 inc t0
 ldx m_tmp+10
 lda inventory,x
 and #$00FF
 sta m_tmp+14
 stz m_tmp+8
-
 ldx m_tmp+8
 lda party,x
 and #$00FF
 cmp #4
 bcs ++
 jsl CharOffset
 ldy #3
--
 lda chars+CHR_WEAPON,x
 and #$00FF
 cmp m_tmp+10
 bne +
 inc m_tmp+14
+
 inx
 dey
 bne --
++
 inc m_tmp+8
 lda m_tmp+8
 cmp #4
 bne -
 jsr MnCapBegin           ; left-aligned against the label
 lda m_tmp+14
 ldx #0
 jsl PrintNum
 ldx #0
 jsr MnCapEnd
 ; equipment: the panel under the list (rows 22-25) shows, for each joined member
 ; who can use it, the stat that changes most if they wore it: "Mira Atk +14"
 ; (gold up, grey down), "Mira same", or "Mira worn" (UI review r4 P1-3: one
 ; sum-of-six number read as nothing). Two a row, at 16 px pitch.
 lda m_tmp+10
 jsr MnItemOff
 lda.l ItemTable+IT_TYPE,x
 and #$00FF
 cmp #3
 bcs +
 rts
+
 sec
 sbc #3
 sta m_tmp+6             ; slot
 lda.l ItemTable+IT_USERS,x
 and #$000F
 sta m_tmp+12
 stz m_tmp+8             ; party slot
 stz m_tmp               ; tags shown
@who:
 ldx m_tmp+8
 lda party,x
 and #$00FF
 cmp #4
 bcs @next
 tay
 lda m_tmp+12
 and BitMask8,y
 and #$00FF
 beq @next
 tya
 sta m_tmp+4             ; char id
 jsr MnShopGain          ; m_stat2 = change per stat, A = index of the largest
 sta m_tmp+2
 jsr MnShopTag           ; MW_BUF, attribute in text_attr
 lda m_tmp               ; col 3 / 17, row 22 / 24
 and #1
 beq +
 lda #14
+
 clc
 adc #3
 sta t0
 lda m_tmp
 and #2
 clc
 adc #22
 sta t1
 LPTR MW_BUF, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 inc m_tmp
@next:
 inc m_tmp+8
 lda m_tmp+8
 cmp #4
 bne @who
 rts

; Clear the panel under the shop list (interior rows 22-25).
MnShopPanelClear:
 .ai16
 lda #2
 sta t0
 lda #22
 sta t1
 lda #28
 sta t2
 lda #4
 sta t3
 jsl Bg3FillRect
 rts

; MW_BUF = "Name Atk +n" for char m_tmp+4, stat m_tmp+2 of m_stat2 (or "Name same",
; "Name worn"); sets text_attr for it.
MnShopTag:
 .ai16
 MATTR PAL_WHITE
 lda m_tmp+4
 and #$0003
 asl a
 asl a
 asl a
 tax                     ; CharNames offset
 ldy #0
 A8
-
 lda.l CharNames,x
 beq +
 phx
 tyx
 sta.l MW_BUF,x
 plx
 inx
 iny
 cpy #8
 bcc -
+
 tyx
 lda #' '
 sta.l MW_BUF,x
 inx
 A16
 stx t6
 ; worn already?
 lda m_tmp+4
 jsl CharOffset
 txa
 clc
 adc m_tmp+6
 tax
 lda chars+CHR_WEAPON,x
 and #$00FF
 cmp m_tmp+10
 bne +
 LPTR MStrShopWorn, ptr0
 bra @word
+
 lda m_tmp+2
 asl a
 tax
 lda m_stat2,x
 bne +
 LPTR MStrShopSame, ptr0
@word:
 ldx t6
 ldy #0
 A8
-
 lda [ptr0],y
 sta.l MW_BUF,x
 beq ++
 inx
 iny
 bra -
++
 A16
 rts
+
 bmi +
 MATTR PAL_GOLD
 bra ++
+
 MATTR PAL_GREY
++
 ; stat name: MStrStatNames holds "Atk", $0A, $0A, "Def", ... (5 bytes a name)
 lda m_tmp+2
 asl a
 asl a
 clc
 adc m_tmp+2
 tax
 lda.l MStrStatNames,x
 sta t4
 lda.l MStrStatNames+2,x
 sta t5
 ldx t6
 lda t4
 sta.l MW_BUF,x
 A8
 lda t5
 sta.l MW_BUF+2,x
 lda #' '
 sta.l MW_BUF+3,x
 A16
 txa
 clc
 adc #4
 tax
 lda m_tmp+2
 asl a
 tay
 lda m_stat2,y
 bpl +
 eor #$FFFF
 inc a
 pha
 A8
 lda #'-'
 bra ++
+
 pha
 A8
 lda #'+'
++
 sta.l MW_BUF,x
 inx
 A16
 pla                     ; magnitude (< 1000): up to three digits
 stz t7                  ; 1 once a digit is out (no leading zeros)
 ldy #100
 jsr @digit
 ldy #10
 jsr @digit
 inc t7                  ; ones digit always
 ldy #1
 jsr @digit
 A8
 lda #0
 sta.l MW_BUF,x
 A16
 rts
; A = value, Y = place: emit floor(A/Y) unless it is a leading zero; A = remainder
@digit:
 .a16
 sty t5
 stz t4
-
 cmp t5
 bcc +
 sbc t5
 inc t4
 bra -
+
 pha
 lda t4
 ora t7
 beq +
 sta t7
 lda t4
 clc
 adc #'0'
 A8
 sta.l MW_BUF,x
 A16
 inx
+
 pla
 rts

; A = char id: m_stat2 = (stats wearing item m_tmp+10 in slot m_tmp+6) - (stats now),
; returns A = index (0-5) of the stat whose change is largest in size (first on ties)
MnShopGain:
 .ai16
 pha
 jsr MnCalcStatsBase
 ldx #10
-
 lda m_stat,x
 sta m_stat2,x
 dex
 dex
 bpl -
 lda m_tmp+6
 sta m_ovs
 lda m_tmp+10
 sta m_ovi
 pla
 jsr MnCalcStats
 lda #$FFFF
 sta m_ovs
 stz t4                  ; best index
 stz t5                  ; best size
 ldx #0
-
 lda m_stat,x
 sec
 sbc m_stat2,x
 sta m_stat2,x
 bpl +
 eor #$FFFF
 inc a
+
 cmp t5
 beq +
 bcc +
 sta t5
 txa
 lsr a
 sta t4
+
 inx
 inx
 cpx #12
 bne -
 lda t4
 rts

MnShopSell:
 .ai16
 stz m_cur
 stz m_top
@list:
 ; sellable inventory items (price > 0, not key items)
 stz m_count
 ldy #1
-
 lda inventory,y
 and #$00FF
 beq +
 tya
 jsr MnItemOff
 lda.l ItemTable+IT_PRICE,x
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
 jsr MnShopList
 lda #MStrNothingSell & $FFFF
 sta m_empty
 lda #MnSellRow & $FFFF
 sta m_draw
 lda #MnShopMoved & $FFFF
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
 lda.l ItemTable+IT_PRICE,x
 lsr a
 sta m_price
 ldx m_id
 lda inventory,x
 and #$00FF
 sta m_max
 jsr MnSfxConfirm
 jsr MnQuantity
 bcs @list
 lda gold
 clc
 adc m_total
 sta gold
 lda gold+2
 adc m_total+2
 sta gold+2
 lda m_id
 ldx m_qty
 jsl RemoveItem
 lda #SFX_COIN
 jsr MnSfx
 jsr MnShopGold
 jmp @list

MnSellRow:
 .ai16
 asl a
 tax
 lda m_list,x
 pha
 lda #3
 sta t0
 lda 1,s
 jsr MnPrintItemName
 lda #18
 sta t0
 jsr MnCapBegin           ; "x13" as in battle (UI review r3 P3)
 lda #'x'
 jsl PrintChar
 lda 1,s
 tax
 lda inventory,x
 and #$00FF
 ldx #0
 jsl PrintNum
 ldx #3
 jsr MnCapEnd
 pla
 jsr MnItemOff
 lda.l ItemTable+IT_PRICE,x
 lsr a
 pha
 lda #22
 sta t0
 pla
 ldx #5
 jsl PrintNum
 lda #'G'
 jsl PrintChar
 rts

; Quantity picker: unit price m_price, max m_max (>0).
; Returns carry clear with m_qty and m_total (price*qty); carry set = cancel.
MnQuantity:
 .ai16
 lda #1
 sta m_qty
 ; over the price column, clear of the item names (UI review r1 P2 #13)
 MWIN 15, 12, 15, 5             ; cols 15-29: inside the list frame (TV-safe)
 MPRINT MStrQty, 17, 13
 MPRINT MStrTotal, 17, 15
@draw:
 lda #26
 sta t0
 lda #13
 sta t1
 lda m_qty
 ldx #2
 jsl PrintNum
 lda m_qty
 sta t0
 lda m_price
 sta t1
 jsl Mul16
 lda t2
 sta m_total
 lda t3
 sta m_total+2
 lda #21
 sta t0
 lda #15
 sta t1
 jsr MnNum32
 lda #'G'
 jsl PrintChar
@loop:
 jsr MnFrame
 lda pad_repeat
 bit #PAD_RIGHT
 beq +
 lda m_qty
 cmp m_max
 bcs @loop
 inc m_qty
 jsr MnSfxCursor
 bra @draw
+
 bit #PAD_LEFT
 beq +
 lda m_qty
 cmp #2
 bcc @loop
 dec m_qty
 jsr MnSfxCursor
 bra @draw
+
 bit #PAD_UP
 beq +
 lda m_qty
 clc
 adc #10
 cmp m_max
 bcc ++
 lda m_max
++
 sta m_qty
 jsr MnSfxCursor
 bra @draw
+
 bit #PAD_DOWN
 beq +
 lda m_qty
 sec
 sbc #10
 beq ++
 bpl +++
++
 lda #1
+++
 sta m_qty
 jsr MnSfxCursor
 bra @draw
+
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr MnSfxCancel
 jsr MnQtyClose
 sec
 rts
+
 bit #PAD_A
 beq @loop
 jsr MnQtyClose
 clc
 rts

MnQtyClose:
 .ai16
 ; repaint the list window area under the picker
 lda #15
 sta t0
 lda #12
 sta t1
 lda #15
 sta t2
 lda #5
 sta t3
 jsl Bg3FillRect
 jsr MnListDraw
 rts

; ---------------------------------------------------------------------------
; Inn (jsl): A = price. Field display stays; window on BG3.
; ---------------------------------------------------------------------------
InnOffer:
 php
 AI16
 phb
 SETDB $80
 sta m_price
 jsl TextClose
 lda #1
 sta mv_on               ; inn box text in the VWF (core/text.asm MvPrintStr)
 jsl MvResetL
 stz m_mcur
 lda #PAL_WHITE
 sta m_curattr
 MATTR PAL_WHITE
 MWIN 4, 17, 24, 8
 MPRINT MStrInn1, 6, 18
 lda m_price
 ldx #0
 jsl PrintNum
 LPTR MStrInn2, ptr0
 jsl PrintStr
 MPRINT MStrInnStay, 8, 21
 MPRINT MStrInnLeave, 16, 21
 ; gold on hand
 MATTR PAL_GOLD
 MPRINT MStrGold, 6, 23
 MATTR PAL_WHITE
 lda gold
 sta m_total
 lda gold+2
 sta m_total+2
 lda #12
 sta t0
 lda #23
 sta t1
 jsr MnNum32
 stz m_max
@loop:
 lda m_max
 asl a
 asl a
 asl a
 clc
 adc #7
 sta t0
 lda #21
 sta t1
 jsr MnCursor
 jsl WaitFrame
 lda pad_repeat
 bit #PAD_LEFT | PAD_RIGHT
 beq +
 lda m_max
 eor #1
 sta m_max
 jsr MnSfxCursor
 bra @loop
+
 lda pad_pressed
 bit #PAD_B
 bne @no
 bit #PAD_A
 beq @loop
 lda m_max
 bne @no
 ; nothing to heal: don't charge
 jsl PartyIsRested
 bcc +
 jsr MnSfxCancel
 jsr MnInnClear
 MWIN 2, 19, 28, 3
 MPRINT MStrInnRested, 4, 20
 lda #90
 jsr MnInnWaitA
 bra @close
+
 ; enough gold?
 lda gold+2
 bne @pay
 lda gold
 cmp m_price
 bcs @pay
 jsr MnSfxCancel
 jsr MnInnClear
 MWIN 2, 19, 28, 3
 MPRINT MStrInnPoor, 4, 20
 lda #90
 jsr MnInnWaitA
 bra @close
@pay:
 jsr MnSfxConfirm
 lda gold
 sec
 sbc m_price
 sta gold
 lda gold+2
 sbc #0
 sta gold+2
 jsr MnInnClear
 jsl FadeOut
 jsl PartyHealAll
 lda #SFX_INN
 jsr MnSfx
 lda #60
 jsr MnInnWait
 jsl FadeIn
 MWIN 2, 19, 28, 3
 MPRINT MStrInnDone, 4, 20
 lda #120
 jsr MnInnWaitA
 bra @close
@no:
 jsr MnSfxCancel
@close:
 jsr MnInnClear
 stz mv_on
-
 jsl WaitFrame
 lda pad_held
 and #PAD_A | PAD_B
 bne -
 plb
 plp
 rtl

MnInnClear:
 .ai16
 jsl Bg3Clear
 stz m_mcur
 rts

; Wait A frames or until A/B is pressed (after releasing held buttons).
MnInnWaitA:
 .ai16
 pha
-
 jsl WaitFrame
 lda pad_held
 and #PAD_A | PAD_B
 bne -
 pla
-
 pha
 jsl WaitFrame
 lda pad_pressed
 and #PAD_A | PAD_B
 bne +
 pla
 dec a
 bne -
 rts
+
 pla
 rts

MnInnWait:
 .ai16
-
 pha
 jsl WaitFrame
 pla
 dec a
 bne -
 rts

MStrShopBuy: .db "Buy", 0
MStrShopSell: .db "Sell", 0
MStrShopLeave: .db "Leave", 0
MStrWelcome: .db "Welcome! Take a look.", 0
MStrOwned: .db "Owned", 0
MStrShopSame: .db "same", 0
MStrShopWorn: .db "worn", 0
MStrQty: .db "Quantity", 0
MStrTotal: .db "Cost", 0
MStrInn1: .db "A night's rest: ", 0
MStrInn2: .db "G.", 0
MStrInnStay: .db "Stay", 0
MStrInnLeave: .db "Leave", 0
MStrInnPoor: .db "You can't afford a room.", 0
MStrInnRested: .db "Everyone is well rested.", 0
MStrInnDone: .db "HP and LP fully restored.", 0

MStrNothingSell: .db "You have nothing to sell.", 0
