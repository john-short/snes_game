; ---------------------------------------------------------------------------
; Battle display: per-frame update, sprites, status window, messages,
; damage numbers, palette flashes and enemy death fades.
; ---------------------------------------------------------------------------

; One battle frame: effects, sprites, vblank.
BtFrame:
 .ai16
 phx
 phy
 inc bt_frame
 jsr BtUpdateEnemyPals
 jsr BtDrawSprites
 jsl WaitFrame
 ply
 plx
 rts

; Wait A frames.
BtWait:
 .ai16
 phx
 tax
-
 jsr BtFrame
 dex
 bne -
 plx
 rts

; Wait A frames or until A/B is pressed.
BtWaitOrButton:
 .ai16
 phx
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
 jsr BtDrawPopups
 jsr BtDrawFx
 ; party
 ldx #0
-
 lda b_flags,x
 and #BF_PRESENT
 beq +
 jsr BtDrawMember
+
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 rts

; Draw party member X (16x24 from its field sheet).
BtDrawMember:
 .ai16
 lda b_blink,x
 beq +
 dec b_blink,x
 and #$0002
 beq +
 rts
+
 lda b_pose,x
 cmp b_upl,x
 beq +
 sta b_upl,x
 jsr BtUploadMemberFrame
+
 lda b_x,x
 sec
 sbc #8
 clc
 adc b_offx,x
 sta t0
 lda b_y,x
 sta t4
 dec a
 sta t1
 ; palette from the sprite sheet table (entry +3)
 phx
 lda b_tile,x
 asl a
 asl a
 tax
 lda.l SpriteSheetTable+3,x
 and #$0007
 xba
 asl a
 ora #$2000              ; priority 2
 sta t3
 plx
 ; KO: show the sheet's "down" stand frame lying low and dark? Simply tint by palette 6? keep palette
 txa                     ; slot tile = slot*2
 ora t3
 sta t2
 lda #1
 jsl OamPut
 lda t4
 clc
 adc #15
 sta t1
 txa
 clc
 adc #32
 ora t3
 sta t2
 lda #0
 jsl OamPut
 lda t0
 clc
 adc #8
 sta t0
 inc t2
 lda #0
 jsl OamPut
 rts

; Queue party member X's current frame (3 rows of 2 tiles) into OBJ slot X/2.
BtUploadMemberFrame:
 .ai16
 phx
 lda b_tile,x
 asl a
 asl a
 tax
 lda.l SpriteSheetTable,x
 sta t2
 lda.l SpriteSheetTable+1,x
 sta t2+1
 lda 1,s
 tax
 lda b_pose,x
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 sta t6
 asl a
 clc
 adc t6                  ; *192
 clc
 adc t2
 sta t2
 txa                     ; slot*2 = first tile
 asl a
 asl a
 asl a
 asl a
 clc
 adc #VRAM_OBJ_TILES
 sta t6
 ldx #3
@row:
 lda t6
 sta dmaq_arg_vaddr
 lda t2
 sta dmaq_arg_src
 A8
 lda t3
 sta dmaq_arg_src+2
 A16
 lda #64
 sta dmaq_arg_len
 jsl DmaQueueVram
 lda t2
 clc
 adc #64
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
 asl a
 tax
 lda b_x,x
 sta t0
 lda b_y,x
 sec
 sbc #6
 bpl +
 lda #2
+
 sta t1
 cpx #SLOT_ENEMY*2
 bcs +
 lda b_x,x
 sec
 sbc #12
 sta t0
 lda b_y,x
 sta t1
+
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
 adc #8
 sta pop_y,x
 lda bt_dmg
 sta pop_val,x
 lda #50
 sta pop_t,x
 lda #(PAL_UI << 9) | $3000
 sta pop_pal,x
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
 ; rise for the first frames
 cmp #42
 bcc +
 dec pop_y,x
+
 lda pop_y,x
 sta t1
 lda pop_val,x
 cmp #$FFFF
 bne @digits
 ; MISS: 3 tiles M I S S
 lda pop_x,x
 sec
 sbc #14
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
 lda pop_y,x
 sta t1
-
 pla
 clc
 adc #OBJ_DIGIT0
 ora pop_pal,x
 sta t2
 lda #0
 jsl OamPut
 lda t0
 clc
 adc #8
 sta t0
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
@tile:
 ora pop_pal,x
 sta t2
 phx
 lda #0
 jsl OamPut
 plx
 lda t0
 clc
 adc #7
 sta t0
 rts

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
 dec b_fade,x
 bne +
 jsr BtEraseEnemy
 bra @next
+
 ; fade level = (24 - t) clamp
 lda #24
 sec
 sbc b_fade,x
 sta t5
 jsr BtFadeEnemyPal
 bra @next
@noflash_fade:
 lda b_flash,x
 beq @next
 dec b_flash,x
 beq @restore
 and #$0004
 beq @restore
 lda #31
 sta t5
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
 A8
 lda #1
 sta pal_dirty
 A16
 plx
 rts

; Enemy X palette all colours brightened toward white by t5.
BtWhitenEnemyPal:
 .ai16
 phx
 jsr BtEnemyPalPtr
 sty t6
 ldy #2
-
 lda [ptr0],y
 eor #$7FFF
 jsr BtDarken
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
 A8
 lda #1
 sta pal_dirty
 A16
 plx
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

; Start the death fade of enemy X.
BtKillEnemy:
 .ai16
 lda #24
 sta b_fade,x
 stz b_flash,x
 lda #SFX_HIT
 phx
 ldx #1
 jsl SpcSfx
 plx
 rts

; ---------------------------------------------------------------------------
; status window (rows 20-27, cols 8-31) and command box (cols 0-7)
; ---------------------------------------------------------------------------
BtDrawStatus:
 .ai16
 phx
 phy
 lda #8
 sta t0
 lda #20
 sta t1
 lda #24
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 ldx #0
@m:
 lda b_flags,x
 and #BF_PRESENT
 bne +
 jmp @next
+
 ; row = 21 + slot
 txa
 lsr a
 clc
 adc #21
 sta t1
 lda #9
 sta t0
 ; highlight the member choosing a command
 lda #TEXT_ATTR
 sta text_attr
 lda b_flags,x
 and #BF_ALIVE
 bne +
 lda #TEXT_ATTR | $0400   ; palette 1 (grey) for KO members
 sta text_attr
+
 phx
 lda b_id,x
 jsr BtCharNamePtr
 jsl PrintStr
 plx
 ; HP cur/max
 lda #15
 sta t0
 lda b_hp,x
 phx
 ldx #4
 jsl PrintNum
 plx
 lda #'/'
 jsl PrintChar
 lda b_mhp,x
 phx
 ldx #4
 jsl PrintNum
 plx
 ; LP
 lda #26
 sta t0
 lda b_lp,x
 phx
 ldx #3
 jsl PrintNum
 plx
 ; status marker
 lda #30
 sta t0
 lda #' '
 sta t6
 lda b_status,x
 and #ST_POISON
 beq +
 lda #'P'
 sta t6
+
 lda b_status,x
 and #ST_SLEEP
 beq +
 lda #'Z'
 sta t6
+
 lda b_flags,x
 and #BF_ALIVE
 bne +
 lda #'X'
 sta t6
+
 lda t6
 jsl PrintChar
 lda #TEXT_ATTR
 sta text_attr
@next:
 inx
 inx
 cpx #NB_PARTY*2
 beq +
 jmp @m
+
 ply
 plx
 rts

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

BtDrawCommandBox:
 .ai16
 stz t0
 lda #20
 sta t1
 lda #8
 sta t2
 sta t3
 jsl DrawWindow
 rts

; Draw the command list in the command box.
BtDrawCommands:
 .ai16
 jsr BtDrawCommandBox
 LPTR StrCommands, ptr0
 lda #2
 sta t0
 lda #21
 sta t1
 jsl PrintStr
 rts

StrCommands: .db "Fight", $0A, "Arts", $0A, "Item", $0A, "Guard", $0A, "Run", 0

; ---------------------------------------------------------------------------
; message line (top window rows 0-3)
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
 stz t0
 stz t1
 lda #32
 sta t2
 lda #4
 sta t3
 jsl DrawWindow
 lda #32
 sec
 sbc bt_msg_len
 lsr a
 sta t0
 lda #1
 sta t1
 LPTR bt_msg, ptr0
 lda #$7E
 sta ptr0+2
 jsl PrintStr
 ply
 plx
 rts

MsgHide:
 .ai16
 phx
 phy
 stz t0
 stz t1
 lda #32
 sta t2
 lda #4
 sta t3
 jsl Bg3ClearRect
 ply
 plx
 rts
