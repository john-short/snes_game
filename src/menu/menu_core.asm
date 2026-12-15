; ---------------------------------------------------------------------------
; Menu core: frame loop, BG3 cursor, portraits, generic scrolling list,
; name / number printing helpers. Bank $83, all routines .ai16 + jsr unless
; noted (entry points from other banks use jsl).
; ---------------------------------------------------------------------------

; Enter menu display mode: field layers off, BG3 without priority so that
; portrait sprites (priority 3) appear over the windows.
MnBegin:
 .ai16
 jsl HwPause             ; the field's hardware effects off (LightRestore brings them back)
 jsr MnFaceForget        ; menu RAM is shared with battle RAM; field/battle reuse the face tiles
 lda #PAL_WHITE
 sta m_curattr
 lda #1
 sta m_pitch
 A8
 lda #$10
 sta hdmaen_shadow       ; window gradient (lantern light off)
 stz cgwsel_shadow
 stz cgadsub_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
 stz m_empty
 lda #2
 sta m_desch
 LPTR TextPal, ptr0
 lda #32
 sta t0
 lda #0
 jsl PaletteLoad
 LPTR SpritePalettes, ptr0   ; heroes' palettes in OBJ slots 0-3 for portraits
 lda #128
 sta t0
 lda #128
 jsl PaletteLoad
 lda #1
 sta mv_on               ; menu text in the VWF (core/text.asm MvPrintStr)
 jsl Bg3Clear
 jsr MnPortraitsClear
 stz m_mcur
 MATTR PAL_WHITE
 jsl OamClear
 jsl WaitFrame
 A8
 lda #$01
 sta BGMODE
 lda #$14                ; BG3 + OBJ
 sta tm_shadow
 A16
 rts

; Leave menu mode back to the field display.
MnEnd:
 .ai16
 jsl Bg3Clear
 stz mv_on
 MATTR PAL_WHITE
 jsl OamClear
 ; field actors must re-upload their frames (portraits used the slots)
 ldx #0
 lda #$FFFF
-
 sta actor_upl,x
 inx
 inx
 cpx #NUM_ACTORS*2
 bne -
 ; the leader may have changed
 lda party
 and #$00FF
 tax
 lda PartyFieldSprite,x
 and #$00FF
 sta actor_gfx
 jsl SprPalRefresh
 ldx #0
 jsl ActorRepalette
 jsl LightRestore
 jsl WaitFrame
 A8
 lda #$09
 sta BGMODE
 lda #$17
 sta tm_shadow
 A16
 rts

; One menu frame: portraits, wait for NMI (the play clock runs in the NMI).
MnFrame:
 .ai16
 jsr MnDrawPortraits
 jsl WaitFrame
 rts

; Wait A frames.
MnWait:
 .ai16
 pha
 jsr MnFrame
 pla
 dec a
 bne MnWait
 rts

; ---- sound effects ----
MnSfxCursor:
 .ai16
 lda #SFX_CURSOR
 bra MnSfx
MnSfxConfirm:
 .ai16
 lda #SFX_CONFIRM
 bra MnSfx
MnSfxCancel:
 .ai16
 lda #SFX_CANCEL
 bra MnSfx
MnSfxHeal:
 .ai16
 lda #SFX_HEAL
MnSfx:
 .ai16
 phx
 phy
 ldx #0
 jsl SpcSfx
 ply
 plx
 rts

; ---- BG3 cursor at (t0,t1); erases the previous one ----
MnCursor:
 .ai16
 lda text_attr
 pha
 lda m_curattr
 bne +
 lda #PAL_WHITE
 sta m_curattr
+
 sta text_attr
 lda t0
 pha
 lda t1
 pha
 lda m_mcur
 beq +
 and #$00FF
 sta t0
 lda m_mcur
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
 sta m_mcur
 lda #TILE_CURSOR + $20
 jsl PrintChar
 pla
 sta text_attr
 rts

; Erase the cursor (and forget it).
MnCursorOff:
 .ai16
 lda m_mcur
 beq +
 lda text_attr
 pha
 lda m_curattr
 sta text_attr
 lda m_mcur
 and #$00FF
 sta t0
 lda m_mcur
 xba
 and #$00FF
 sta t1
 lda #' '
 jsl PrintChar
 stz m_mcur
 pla
 sta text_attr
+
 rts

; Leave a cursor drawn in place (it becomes part of the screen) and forget it.
MnCursorKeep:
 .ai16
 stz m_mcur
 rts

; ---------------------------------------------------------------------------
; Portraits: up to 12 field-sprite frames shown as OBJ priority 3.
; Slot i uses OBJ tiles (i&7)*2 + (i>>3)*48.
; ---------------------------------------------------------------------------
MnPortraitsClear:
 .ai16
 stz m_faces             ; faces too (their tiles stay cached)
 ldx #0
-
 lda #$FFFF
 sta m_pt_sheet,x
 sta m_pt_upl,x
 stz m_pt_pose,x
 inx
 inx
 cpx #NUM_PORTRAITS*2
 bne -
 rts

; Show character A's portrait in slot X (slot*2) at pixel (t0,t1).
MnSetPortrait:
 .ai16
 phx
 tax
 lda.l PartyFieldSprite,x
 and #$00FF
 plx
 sta m_pt_sheet,x
 lda t0
 sta m_pt_x,x
 lda t1
 sta m_pt_y,x
 stz m_pt_pose,x
 rts

; Show character A's 32x32 bust (BattlePartyMenuChr) in slot X (slots 0-3 only)
; at (t0,t1). m_pt_pose = $8000 | char id (it was $8000 alone, so every slot
; showed Mira's frame in its own palette).
MnSetPortraitBig:
 .ai16
 pha
 jsr MnSetPortrait
 pla
 and #$0003
 ora #$8000
 sta m_pt_pose,x
 rts

; big portrait char id for slot X: from its sheet (PartyFieldSprite order = char id)
MnHidePortrait:
 .ai16
 lda #$FFFF
 sta m_pt_sheet,x
 rts

MnPortraitTile:
 .ai16
 ; A = slot*2 -> A = first OBJ tile
 pha
 and #$000E               ; (slot & 7) * 2
 sta t7
 pla
 and #$0010               ; slot >= 8 -> +48
 beq +
 lda #48
+
 clc
 adc t7
 rts

MnDrawPortraits:
 .ai16
 jsl OamClear
 stz m_tmp+14            ; uploads this frame
 ldx #0
@loop:
 lda m_pt_sheet,x
 cmp #$FFFF
 bne +
 jmp @next
+
 ; upload when sheet/pose changed (max 4 per frame)
 xba
 ora m_pt_pose,x
 cmp m_pt_upl,x
 beq @draw
 ldy m_tmp+14
 cpy #4
 bcc +
 jmp @next
+
 sta m_pt_upl,x
 inc m_tmp+14
 jsr MnUploadPortrait
@draw:
 lda m_pt_pose,x
 bpl +
 jsr MnDrawBigPortrait
 jmp @next
+
 lda m_pt_x,x
 sta t0
 lda m_pt_y,x
 dec a
 sta t1
 phx
 lda m_pt_sheet,x
 asl a
 asl a
 tax
 lda.l SpriteSheetTable+3,x
 and #$0007
 xba
 asl a
 ora #$3000              ; priority 3
 sta t3
 lda 1,s
 jsr MnPortraitTile
 ora t3
 sta t2
 lda #1
 jsl OamPut              ; top 16x16
 lda t1
 clc
 adc #16
 sta t1
 lda t2
 clc
 adc #32
 sta t2
 lda #0
 jsl OamPut              ; bottom row: two 8x8
 lda t0
 clc
 adc #8
 sta t0
 inc t2
 lda #0
 jsl OamPut
 plx
@next:
 inx
 inx
 cpx #NUM_PORTRAITS*2
 beq +
 jmp @loop
+
 jmp MnDrawFaces         ; the file screen's party faces (menu_save.asm)

; Big portrait X: four 16x16 sprites from OBJ tile 128 + (slot&3)*4.
MnDrawBigPortrait:
 .ai16
 phx
 lda m_pt_x,x
 sta t0
 lda m_pt_y,x
 dec a
 sta t1
 lda m_pt_sheet,x
 asl a
 asl a
 tax
 lda.l SpriteSheetTable+3,x
 and #$0007
 xba
 asl a
 ora #$3000              ; priority 3
 sta t3
 lda 1,s
 and #$0006
 asl a                   ; (slot&3)*4
 clc
 adc #128
 ora t3
 sta t2
 lda #1
 jsl OamPut
 lda t0
 clc
 adc #16
 sta t0
 inc t2
 inc t2
 lda #1
 jsl OamPut
 lda t1
 clc
 adc #16
 sta t1
 lda t2
 clc
 adc #32
 sta t2
 lda #1
 jsl OamPut
 lda t0
 sec
 sbc #16
 sta t0
 dec t2
 dec t2
 lda #1
 jsl OamPut
 plx
 rts

; Queue big portrait X: the hero's 32x32 bust (pose & 3; battle_party.py
; BattlePartyMenuChr, field palette), 4 rows of 4 tiles.
MnUploadBigPortrait:
 .ai16
 phx
 lda m_pt_pose,x
 and #$0003
 xba
 asl a                   ; *512
 clc
 adc #BattlePartyMenuChr & $FFFF
 sta t4
 lda #^BattlePartyMenuChr
 sta t5
 lda 1,s
 and #$0006
 asl a
 clc
 adc #128
 asl a
 asl a
 asl a
 asl a
 clc
 adc #VRAM_OBJ_TILES
 sta t6
 ldy #4
@row:
 lda t6
 sta dmaq_arg_vaddr
 lda t4
 sta dmaq_arg_src
 A8
 lda t5
 sta dmaq_arg_src+2
 A16
 lda #128
 sta dmaq_arg_len
 jsl DmaQueueVram
 lda t4
 clc
 adc #128
 sta t4
 lda t6
 clc
 adc #16*16
 sta t6
 dey
 bne @row
 plx
 rts

; Queue portrait X's frame (3 rows of 2 tiles, 192 bytes per pose).
MnUploadPortrait:
 .ai16
 lda m_pt_pose,x
 bpl +
 jmp MnUploadBigPortrait
+
 phx
 lda m_pt_sheet,x
 asl a
 asl a
 tax
 lda.l SpriteSheetTable,x
 sta t4
 lda.l SpriteSheetTable+1,x
 sta t4+1
 lda 1,s
 tax
 lda m_pt_pose,x
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 sta t6
 asl a
 clc
 adc t6                  ; pose * 192
 clc
 adc t4
 sta t4
 txa
 jsr MnPortraitTile
 asl a
 asl a
 asl a
 asl a                   ; tile * 16 words
 clc
 adc #VRAM_OBJ_TILES
 sta t6
 ldy #3
@row:
 lda t6
 sta dmaq_arg_vaddr
 lda t4
 sta dmaq_arg_src
 A8
 lda t5
 sta dmaq_arg_src+2
 A16
 lda #64
 sta dmaq_arg_len
 jsl DmaQueueVram
 lda t4
 clc
 adc #64
 sta t4
 lda t6
 clc
 adc #16*16
 sta t6
 dey
 bne @row
 plx
 rts

; ---------------------------------------------------------------------------
; Generic vertical list.
; In: m_count, m_cur, m_top, m_lx, m_ly, m_lw, m_vis, m_draw, m_moved.
; Out: carry clear + A = index on A; carry set on B.
; ---------------------------------------------------------------------------
MnList:
 .ai16
 jsr MnListClamp
 jsr MnListDraw
 jsr MnListMoved
@loop:
 lda m_count
 beq +
 lda m_lx
 sta t0
 lda m_cur
 sec
 sbc m_top
 jsr MnPitch
 clc
 adc m_ly
 sta t1
 jsr MnCursor
+
 jsr MnFrame
 lda pad_repeat
 bit #PAD_DOWN
 beq @notdown
 lda m_cur
 inc a
 cmp m_count
 bcs @loop
 sta m_cur
 bra @moved
@notdown:
 bit #PAD_UP
 beq @notup
 lda m_cur
 beq @loop
 dec m_cur
 bra @moved
@notup:
 bit #PAD_RIGHT
 beq @notright
 lda m_cur
 clc
 adc m_vis
 cmp m_count
 bcc +
 lda m_count
 dec a
 bmi @loop
+
 cmp m_cur
 beq @loop
 sta m_cur
 bra @moved
@notright:
 bit #PAD_LEFT
 beq @notleft
 lda m_cur
 beq @loop
 sec
 sbc m_vis
 bpl +
 lda #0
+
 sta m_cur
 bra @moved
@notleft:
 lda pad_pressed
 bit #PAD_A
 beq @nota
 lda m_count
 beq @loop
 clc
 lda m_cur
 rts
@nota:
 bit #PAD_B
 beq @loop
 jsr MnSfxCancel
 sec
 rts
@moved:
 jsr MnSfxCursor
 jsr MnListScroll
 jsr MnListMoved
 jmp @loop

; A = A * m_pitch (pitch 1 or 2).
MnPitch:
 .ai16
 pha
 lda m_pitch
 cmp #2
 pla
 bcc +
 asl a
+
 rts

; Keep m_cur inside the list and visible.
MnListClamp:
 .ai16
 lda m_cur
 cmp m_count
 bcc +
 lda m_count
 beq ++
 dec a
++
 sta m_cur
+
 lda m_top
 cmp m_cur
 bcc +
 beq +
 lda m_cur
 sta m_top
+
 lda m_cur
 sec
 sbc m_top
 cmp m_vis
 bcc +
 lda m_cur
 sec
 sbc m_vis
 inc a
 sta m_top
+
 rts

; Scroll after a cursor move; redraw the rows if the window moved.
MnListScroll:
 .ai16
 lda m_top
 pha
 jsr MnListClamp
 pla
 cmp m_top
 beq +
 jsr MnListDraw
+
 rts

MnListMoved:
 .ai16
 lda m_moved
 beq +
 ldx #0
 lda m_cur
 jsr (m_moved,x)
+
 rts

; Redraw all visible rows (clears the area first).
MnListDraw:
 .ai16
 jsr MnCursorOff
 lda m_lx
 sta t0
 lda m_ly
 sta t1
 lda m_lw
 sta t2
 lda m_vis
 jsr MnPitch
 sta t3
 jsl Bg3FillRect
 ; empty list: show its message in grey
 lda m_count
 bne +
 lda m_empty
 beq +
 sta ptr0
 lda #$0083
 sta ptr0+2
 lda m_lx
 inc a
 inc a
 sta t0
 lda m_ly
 sta t1
 MATTR PAL_GREY
 jsl PrintStr
 MATTR PAL_WHITE
 rts
+
 stz m_tmp+12
@row:
 lda m_tmp+12
 cmp m_vis
 bcs @arrows
 clc
 adc m_top
 cmp m_count
 bcs @arrows
 pha
 lda m_tmp+12
 jsr MnPitch
 clc
 adc m_ly
 sta t1
 pla
 ldx #0
 jsr (m_draw,x)
 MATTR PAL_WHITE
 inc m_tmp+12
 bra @row
@arrows:
 ; scroll markers at the right edge of the list area
 lda m_lx
 clc
 adc m_lw
 dec a
 sta t0
 lda m_ly
 sta t1
 lda m_top
 beq +
 lda #TILE_LIST_UP + $20
 jsl PrintChar
+
 lda m_lx
 clc
 adc m_lw
 dec a
 sta t0
 lda m_vis
 dec a
 jsr MnPitch
 clc
 adc m_ly
 sta t1
 lda m_top
 clc
 adc m_vis
 cmp m_count
 bcs +
 lda #TILE_LIST_DOWN + $20
 jsl PrintChar
+
 rts

; ---------------------------------------------------------------------------
; Printing helpers
; ---------------------------------------------------------------------------
; Character name for character id A at (t0,t1).
MnPrintCharName:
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
 jsl PrintStr
 rts

; Item name for id A at (t0,t1).
MnPrintItemName:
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
 jsl PrintStr
 rts

MnPrintArtName:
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
 jsl PrintStr
 rts

; Print number A right-aligned in X columns at (t0,t1).
MnNum:
 .ai16
 jsl PrintNum
 rts

; Print 32-bit number in m_total (up to 9,999,999) right aligned in 7 columns.
; Capture what PrintChar/PrintNum print (no screen output) until MnCapEnd, which
; prints it right-aligned in X cells in the VWF (UI review r2 P2-5: gold, time and
; Exp. were in the wide fixed digits). Up to 15 characters.
MnCapBegin:
 .ai16
 lda #0
 sta.l MV_CAPN
 inc a
 sta.l MV_CAP
 rts

MnCapEnd:
 .ai16
 lda #0
 sta.l MV_CAP
 phx
 lda.l MV_CAPN
 tax
 A8
 lda #0
 sta.l MV_CAPBUF,x
 A16
 ldx #0
-
 lda.l MV_CAPBUF,x
 and #$00FF
 cmp #' '
 bne +
 inx
 bra -
+
 txa
 clc
 adc #MV_CAPBUF & $FFFF
 tay
 lda ptr0
 pha
 lda ptr0+2
 pha
 sty ptr0
 lda #^MV_CAPBUF
 sta ptr0+2
 lda 5,s
 tax
 jsl PrintRight
 pla
 sta ptr0+2
 pla
 sta ptr0
 plx
 rts

; Print [ptr0] at (t0, t1) wrapped once at the last space before A pixels (VWF; MnPrintWrap
; in menu_save counts columns, this one VWF pixels
; widths): two lines at most (the main screen's location). Keeps ptr0.
MW_BUF = $7EA5C0               ; 32 bytes
MnPrintWrapPx:
 .ai16
 sta m_tmp+12            ; limit
 lda ptr0
 pha
 stz m_tmp+14            ; width
 lda #$FFFF
 sta m_tmp+10            ; last space (none)
 ldy #0
@c:
 lda [ptr0],y
 and #$00FF
 tyx
 A8
 sta.l MW_BUF,x
 A16
 cmp #0
 beq @done
 cpy #31
 bcs @cut
 cmp #' '
 bne +
 sty m_tmp+10
+
 sec
 sbc #$20
 sta m_tmp+8
 asl a
 asl a
 asl a
 clc
 adc m_tmp+8
 tax
 lda.l VwfFont,x
 and #$00FF
 clc
 adc m_tmp+14
 sta m_tmp+14
 cmp m_tmp+12
 bcc @nx
 ldx m_tmp+10            ; too wide: break at the last space (once)
 cpx #$FFFF
 beq @nx
 A8
 lda #$0A
 sta.l MW_BUF,x
 A16
 lda #$FFFF
 sta m_tmp+10
 lda #$FFFF              ; no second break
 sta m_tmp+12
@nx:
 iny
 bra @c
@cut:
 tyx
 A8
 lda #0
 sta.l MW_BUF,x
 A16
@done:
 lda #MW_BUF & $FFFF
 sta ptr0
 lda ptr0+2
 pha
 lda #^MW_BUF
 sta ptr0+2
 jsl PrintStr
 pla
 sta ptr0+2
 pla
 sta ptr0
 rts

; m_total (32-bit) right-aligned in 7 cells.
MnNum32:
 .ai16
 jsr MnCapBegin
 jsr MnNum32Fixed
 ldx #7
 jmp MnCapEnd

MnNum32Fixed:
 .ai16
 ; split into high (value / 10000) and low (value % 10000) using repeated
 ; subtraction of 10000 (values stay below ~10 million)
 lda m_total
 sta m_tmp
 lda m_total+2
 sta m_tmp+2
 stz m_tmp+4             ; high part
-
 lda m_tmp+2
 bne +
 lda m_tmp
 cmp #10000
 bcc ++
+
 lda m_tmp
 sec
 sbc #10000
 sta m_tmp
 lda m_tmp+2
 sbc #0
 sta m_tmp+2
 inc m_tmp+4
 bra -
++
 lda m_tmp+4
 beq @small
 ldx #3
 jsl PrintNum
 ; low part with leading zeros (4 digits)
 lda m_tmp
 jsr MnNum4z
 rts
@small:
 lda #' '
 jsl PrintChar
 lda #' '
 jsl PrintChar
 lda #' '
 jsl PrintChar
 lda m_tmp
 ldx #4
 jsl PrintNum
 rts

; Print A as exactly 4 digits with leading zeros.
MnNum4z:
 .ai16
 sta m_tmp+6
 lda #1000
 sta m_tmp+8
@digit:
 ldx #'0'
-
 lda m_tmp+6
 cmp m_tmp+8
 bcc +
 sec
 sbc m_tmp+8
 sta m_tmp+6
 inx
 bra -
+
 txa
 jsl PrintChar
 lda m_tmp+8
 cmp #1000
 bne +
 lda #100
 bra ++
+
 cmp #100
 bne +
 lda #10
 bra ++
+
 cmp #10
 bne @done
 lda #1
++
 sta m_tmp+8
 bra @digit
@done:
 rts

; Print 2-digit number with leading zero (A < 100).
MnNum2z:
 .ai16
 sta t6
 ldx #'0'
-
 lda t6
 cmp #10
 bcc +
 sbc #10
 sta t6
 inx
 bra -
+
 txa
 jsl PrintChar
 lda t6
 clc
 adc #'0'
 jsl PrintChar
 rts

; Print play time from frame count in m_total as "hhh:mm" at (t0,t1).
MnPrintTime:
 .ai16
 lda t0
 sta m_tmp+12
 lda t1
 sta m_tmp+14
 lda m_total+2
 sta m_tmp
 lda m_total
 sta m_tmp+2
 lda #3600
 jsr MnDiv32             ; m_tmp+2 = minutes
 lda m_tmp+2
 sta t0
 lda #60
 sta t1
 jsl Div16               ; t0 = hours, t2 = minutes
 lda t2
 sta m_tmp+8
 lda t0
 cmp #1000
 bcc +
 lda #999
+
 pha
 lda m_tmp+12
 sta t0
 lda m_tmp+14
 sta t1
 jsr MnCapBegin
 pla
 ldx #3
 jsl PrintNum
 lda #':'
 jsl PrintChar
 lda m_tmp+8
 jsr MnNum2z
 ldx #6
 jmp MnCapEnd

; 32-bit m_tmp (high word) : m_tmp+2 (low word) divided by A (16-bit).
MnDiv32:
 .ai16
 sta m_tmp+4
 ; high / d
 lda m_tmp
 sta t0
 lda m_tmp+4
 sta t1
 jsl Div16
 lda t0
 sta m_tmp               ; high quotient
 ; (rem:low) / d by shifting 16 bits
 lda t2
 sta m_tmp+6             ; remainder
 ldx #16
-
 asl m_tmp+2
 rol m_tmp+6
 lda m_tmp+6
 sec
 sbc m_tmp+4
 bcc +
 sta m_tmp+6
 inc m_tmp+2
+
 dex
 bne -
 rts

; Character record offset for party slot A = slot*2 (returns X; A = char id or $FF).
MnSlotChar:
 .ai16
 lsr a
 tax
 lda party,x
 and #$00FF
 cmp #$00FF
 beq +
 pha
 jsl CharOffset
 pla
+
 rts
