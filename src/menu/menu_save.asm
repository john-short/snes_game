; ---------------------------------------------------------------------------
; Save / load: 3 files in battery SRAM ($70:0000, $800 bytes each).
; File layout: "LNSA", checksum.w, ~checksum.w, then save_start..save_end.
; ---------------------------------------------------------------------------
SRAM_BASE = $700000
SAVE_LEN = save_end - save_start
SAVE_HDR = 8
.assert SAVE_LEN + SAVE_HDR <= $800, "save file too large"

; ptr1 = SRAM address of file A (0-2)
MnSlotPtr:
 .ai16
 and #$0003
 xba
 asl a
 asl a
 asl a                   ; * $800
 sta ptr1
 lda #^SRAM_BASE
 sta ptr1+2
 rts

; Checksum of the save data in file A -> A
MnSlotSum:
 .ai16
 jsr MnSlotPtr
 ldy #SAVE_HDR
 stz t6
-
 lda [ptr1],y
 and #$00FF
 clc
 adc t6
 sta t6
 iny
 cpy #SAVE_HDR + SAVE_LEN
 bne -
 lda t6
 rts

; Carry clear if file A holds a valid save.
MnSlotValid:
 .ai16
 pha
 jsr MnSlotPtr
 ldy #0
 lda [ptr1],y
 cmp #$4E4C              ; "LN"
 bne @bad
 ldy #2
 lda [ptr1],y
 cmp #$4153              ; "SA"
 bne @bad
 pla
 jsr MnSlotSum
 sta t5
 ldy #4
 lda [ptr1],y
 cmp t5
 bne @bad2
 ldy #6
 lda [ptr1],y
 eor #$FFFF
 cmp t5
 bne @bad2
 clc
 rts
@bad:
 pla
@bad2:
 sec
 rts

; Write the current game to file A.
MnWriteSlot:
 .ai16
 pha
 ; position: player's tile and facing
 lda map_id
 sta save_map
 lda actor_tx
 sta save_x
 lda actor_ty
 sta save_y
 lda actor_dir
 sta save_dir
 lda 1,s
 jsr MnSlotPtr
 ldx #0
 ldy #SAVE_HDR
 A8
-
 lda save_start,x
 sta [ptr1],y
 inx
 iny
 cpx #SAVE_LEN
 bne -
 A16
 pla
 jsr MnSlotSum
 ldy #4
 sta [ptr1],y
 eor #$FFFF
 ldy #6
 sta [ptr1],y
 ldy #0
 lda #$4E4C
 sta [ptr1],y
 ldy #2
 lda #$4153
 sta [ptr1],y
 rts

; Load file A into the game state.
MnReadSlot:
 .ai16
 jsr MnSlotPtr
 ldx #0
 ldy #SAVE_HDR
 A8
-
 lda [ptr1],y
 sta save_start,x
 inx
 iny
 cpx #SAVE_LEN
 bne -
 A16
 rts

; Read a word of file m_slot's save data at save-relative offset Y -> A.
MnSlotWord:
 .ai16
 phy
 lda m_slot
 jsr MnSlotPtr
 tya
 clc
 adc #SAVE_HDR
 tay
 lda [ptr1],y
 ply
 rts

; ---------------------------------------------------------------------------
; File screen. m_mode: 0 save, 1 load. Returns carry clear when a file
; was saved / loaded, carry set when cancelled.
; ---------------------------------------------------------------------------
MnFileScreen:
 .ai16
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 MWIN 0, 0, 32, 4
 jsr MnFileHeader
 stz m_slot
-
 jsr MnDrawFile
 inc m_slot
 lda m_slot
 cmp #3
 bne -
 ; start on the most recent valid file? simply file 1
 stz m_slot
@loop:
 lda #1
 sta t0
 lda m_slot
 jsr MnFileRow
 inc a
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
 bra @loop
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
 bra @loop
+
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr MnSfxCancel
 sec
 rts
+
 bit #PAD_A
 beq @loop
 lda m_mode
 bne @load
 ; save; a used file asks first (UI review r1 P1 #5)
 lda m_slot
 jsr MnSlotValid
 bcs +
 jsr MnSfxConfirm
 jsr MnConfirmOverwrite
 bcc +
 jsr MnFileHeader
 jmp @loop
+
 lda m_slot
 jsr MnWriteSlot
 lda #SFX_SAVE
 jsr MnSfx
 jsr MnDrawFile
 lda #1
 sta t0
 lda #1
 sta t1
 lda #30
 sta t2
 lda #1
 sta t3
 jsl Bg3FillRect
 MPRINT MStrSaved, 2, 1
 lda #50
 jsr MnWait
 clc
 rts
@load:
 lda m_slot
 jsr MnSlotValid
 bcc +
 jsr MnSfxCancel
 jmp @loop
+
 jsr MnSfxConfirm
 lda m_slot
 jsr MnReadSlot
 clc
 rts

; The header line: "Save to which file?" / "Continue which journey?"
MnFileHeader:
 .ai16
 lda #1
 sta t0
 sta t1
 lda #30
 sta t2
 lda #2
 sta t3
 jsl Bg3FillRect
 lda m_mode
 bne +
 MPRINT MStrSaveWhich, 2, 1
 rts
+
 MPRINT MStrLoadWhich, 2, 1
 rts

; "Overwrite File n?  Yes  No" in the header. Carry clear = Yes.
; The file's own cursor stays where it is (the header cursor is separate).
MnConfirmOverwrite:
 .ai16
 lda #1
 sta t0
 sta t1
 lda #30
 sta t2
 lda #2
 sta t3
 jsl Bg3FillRect
 MPRINT MStrOverwrite, 2, 1
 lda m_slot
 inc a
 clc
 adc #'0'
 jsl PrintChar
 lda #'?'
 jsl PrintChar
 MPRINT MStrYes, 23, 1
 MPRINT MStrNo, 28, 1
 jsr MnCursorKeep        ; leave the file's cursor drawn
 stz m_tmp
@loop:
 lda m_tmp
 asl a
 asl a
 clc
 adc m_tmp
 clc
 adc #22                 ; col 22 (Yes) or 27 (No): a blank column after the cursor
 sta t0
 lda #1
 sta t1
 jsr MnCursor
 jsr MnFrame
 lda pad_repeat
 bit #PAD_LEFT | PAD_RIGHT | PAD_UP | PAD_DOWN
 beq +
 lda m_tmp
 eor #1
 sta m_tmp
 jsr MnSfxCursor
 bra @loop
+
 lda pad_pressed
 bit #PAD_B
 bne @no
 bit #PAD_A
 beq @loop
 lda m_tmp
 bne @no
 jsr MnCursorOff
 clc
 rts
@no:
 jsr MnSfxCancel
 jsr MnCursorOff
 ; put the file cursor back for the caller's loop
 lda #1
 sta t0
 lda m_slot
 jsr MnFileRow
 inc a
 sta t1
 jsr MnCursor
 sec
 rts

; first row of file A's window
MnFileRow:
 .ai16
 asl a
 asl a
 asl a
 clc
 adc #4
 rts

; Draw file m_slot's window.
MnDrawFile:
 .ai16
 lda m_slot
 jsr MnFileRow
 sta m_tmp+2
 stz t0
 sta t1
 lda #32
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 ; hide its portraits
 lda m_slot
 asl a
 asl a
 asl a
 tax
 ldy #4
-
 jsr MnHidePortrait
 inx
 inx
 dey
 bne -
 MATTR PAL_GOLD
 lda #3
 sta t0
 lda m_tmp+2
 inc a
 sta t1
 LPTR MStrFile, ptr0
 jsl PrintStr
 lda m_slot
 inc a
 clc
 adc #'0'
 jsl PrintChar
 MATTR PAL_WHITE
 lda m_slot
 jsr MnSlotValid
 bcc +
 lda #14
 sta t0
 lda m_tmp+2
 clc
 adc #3
 sta t1
 MATTR PAL_GREY
 LPTR MStrEmpty, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 rts
+
 ; party portraits
 stz m_tmp+4             ; member index
@pt:
 ldy #party - save_start
 jsr MnSlotWord          ; party bytes 0,1
 ldx m_tmp+4
 cpx #2
 bcc +
 ldy #party - save_start + 2
 jsr MnSlotWord
+
 sta m_tmp+6
 lda m_tmp+4
 and #1
 beq +
 lda m_tmp+6
 xba
 sta m_tmp+6
+
 lda m_tmp+6
 and #$00FF
 cmp #$00FF
 beq @ptnext
 pha
 lda m_tmp+4
 asl a
 asl a
 sta t0
 lda m_tmp+4
 asl a
 asl a
 asl a
 asl a
 clc
 adc t0                  ; i*20
 clc
 adc #24
 sta t0
 lda m_tmp+2
 clc
 adc #3
 asl a
 asl a
 asl a
 sta t1
 lda m_slot
 asl a
 asl a
 clc
 adc m_tmp+4
 asl a
 tax
 pla
 jsr MnSetPortrait
@ptnext:
 inc m_tmp+4
 lda m_tmp+4
 cmp #4
 bne @pt
 ; leader name and level
 ldy #party - save_start
 jsr MnSlotWord
 and #$00FF
 sta m_tmp+6
 lda #14
 sta t0
 lda m_tmp+2
 inc a
 sta t1
 lda m_tmp+6
 jsr MnPrintCharName
 lda #24
 sta t0
 MATTR PAL_GOLD
 LPTR MStrLv, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 inc t0
 lda m_tmp+6
 xba
 lsr a
 lsr a                   ; * 64
 clc
 adc #chars - save_start + CHR_LEVEL
 tay
 jsr MnSlotWord
 and #$00FF
 ldx #2
 jsl PrintNum
 ; location
 ldy #save_map - save_start
 jsr MnSlotWord
 jsr MnMapNamePtr
 lda #14
 sta t0
 lda m_tmp+2
 clc
 adc #3
 sta t1
 lda #17                 ; cols 14-30 (31 is the frame)
 sta t2
 jsr MnPrintWrap
 ; time (row 6: a location may take rows 3-4)
 MATTR PAL_GOLD
 lda #14
 sta t0
 lda m_tmp+2
 clc
 adc #6
 sta t1
 LPTR MStrTime, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 ldy #play_frames - save_start
 jsr MnSlotWord
 sta m_total
 ldy #play_frames - save_start + 2
 jsr MnSlotWord
 sta m_total+2
 lda #19
 sta t0
 lda m_tmp+2
 clc
 adc #6
 sta t1
 jsr MnPrintTime
 rts

; Print the location name at [ptr0] at (t0,t1) in at most two lines of
; t2 columns, so it never runs into the window frame and wraps around the
; BG3 row (the review-2 "ths" beside the portrait). A long name breaks at
; its last space that fits; a word longer than a line is cut. Uses m_tmp+8
; (column), m_tmp+10 (break / end index), t2 (width).
MnPrintWrap:
 .ai16
 lda t0
 sta m_tmp+8
 ldy #0
-
 lda [ptr0],y
 and #$00FF
 beq +
 iny
 bra -
+
 tya
 cmp t2
 beq @fits
 bcs @long
@fits:
 jsl PrintStr            ; fits on one line
 rts
@long:
 ; last space at index <= t2 (a space at t2 means the first t2
 ; characters fill the line exactly)
 ldy t2
-
 lda [ptr0],y
 and #$00FF
 cmp #$20
 beq +
 dey
 bne -
 ldy t2                  ; no space: hard cut
+
 sty m_tmp+10
 ldy #0
-
 cpy m_tmp+10
 bcs +
 lda [ptr0],y
 phy
 jsl PrintChar
 ply
 iny
 bra -
+
 lda [ptr0],y
 and #$00FF
 cmp #$20
 bne +
 iny                     ; drop the space at the break
+
 inc t1
 lda m_tmp+8
 sta t0
 tya
 clc
 adc t2
 sta m_tmp+10
-
 cpy m_tmp+10
 bcs +
 lda [ptr0],y
 and #$00FF
 beq +
 phy
 jsl PrintChar
 ply
 iny
 bra -
+
 rts

; Save from the field menu.
MnSaveFromMenu:
 .ai16
 stz m_mode
 jsr MnFileScreen
 rts

; Script "save" command at a lantern shrine (jsl).
SaveMenu:
 php
 AI16
 phb
 SETDB $80
 jsr MnBegin
 stz m_mode
 jsr MnFileScreen
 jsr MnEnd
 plb
 plp
 rtl

MStrSaveWhich: .db "Save to which file?", 0
MStrLoadWhich: .db "Continue which journey?", 0
MStrSaved: .db "Your journey has been saved.", 0
MStrFile: .db "File ", 0
MStrEmpty: .db "- Empty -", 0
MStrOverwrite: .db "Overwrite File ", 0
MStrYes: .db "Yes", 0
MStrNo: .db "No", 0
