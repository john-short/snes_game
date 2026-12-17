; ---------------------------------------------------------------------------
; Save / load: 3 files in battery SRAM ($70:0000, $800 bytes each).
; File layout: "LNSA", checksum.w, ~checksum.w, then save_start..save_end.
; ---------------------------------------------------------------------------
SRAM_BASE = $700000
SAVE_LEN = save_end - save_start
SAVE_HDR = 8
.assert SAVE_LEN + SAVE_HDR <= $800, "save file too large"
; File meta (outside the checksummed data, so older saves still load): written
; on every save, read only by the file screen. +0 "LV", +2 format version,
; +3 chapter (1-8), +4 SAVE_STAMP (tools/scriptc.py: flag numbers and map ids
; of the build that saved), +6 the location name (zero-terminated, at most
; FS_NAME_MAX bytes). A file without it (saved before meta existed) shows
; "Older save" and the map name of this build for its map id, if in range.
FS_KNOWN = $6FC                ; "KN", 2 spare, then KNOWN (128 bytes): outside the checksum, so older saves load
.assert SAVE_LEN + SAVE_HDR <= FS_KNOWN, "save data runs into the KNOWN block"
FS_META = $7C0
FS_META_VER = 1
FS_NAME_MAX = 31
.assert SAVE_LEN + SAVE_HDR <= FS_META, "save data runs into the file meta"
.assert FS_META + 6 + FS_NAME_MAX + 1 <= $800, "file meta past the slot"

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
 ldy #FS_KNOWN           ; what the party knows about enemies (Look), outside the checksum
 lda #$4E4B              ; "KN"
 sta [ptr1],y
 ldx #0
 ldy #FS_KNOWN + 4
 A8
-
 lda.l KNOWN,x
 sta [ptr1],y
 inx
 iny
 cpx #KNOWN_N
 bne -
 A16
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
 ldy #FS_KNOWN           ; the enemy knowledge, if this file has it (an older save: nothing known)
 lda [ptr1],y
 sta t0
 ldx #0
 ldy #FS_KNOWN + 4
-
 lda #0
 ldx t0
 cpx #$4E4B
 bne +
 lda [ptr1],y
+
 tyx                     ; X = slot offset - (FS_KNOWN + 4) = KNOWN index
 pha
 txa
 sec
 sbc #FS_KNOWN + 4
 tax
 pla
 A8
 sta.l KNOWN,x
 A16
 iny
 cpy #FS_KNOWN + 4 + KNOWN_N
 bne -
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
;
; Layout (TV-safe: frames inside cols 1-30, rows 1-26): header rows 1-4; the file list rows 4-10, one
; line a file at rows 5, 7, 9 ("File n", "Chapter n", play time); the
; selected file's details rows 10-26: its chapter title, the four party
; faces (the 48x48 dialogue portraits, OBJ tiles 256-447, OBJ palettes 4-7,
; saved and put back), name and level under each, location, time and gold.
; ---------------------------------------------------------------------------
FS_ROW0 = 5                 ; first list row (a file every 2 rows)
FS_DROW = 10                ; detail window top row
FS_FACE_Y = (FS_DROW + 4) * 8
FS_PALSAVE = $7EA500        ; OBJ palettes 4-7 while the faces borrow them (menu pool area, ui-fix)
FS_PALBUF = pal_buf + (128 + 4 * 16) * 2

MnFileScreen:
 .ai16
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 jsl FaceOff             ; a dialogue face's tiles and palette go back first
 stz m_faces
 ldx #126
-
 lda FS_PALBUF,x
 sta.l FS_PALSAVE,x
 dex
 dex
 bpl -
 MWIN 1, 1, 30, 4                ; TV-safe: frames inside cols 1-30, rows 1-26
 jsr MnFileHeader
 MWIN 1, 4, 30, 7
 stz m_slot
-
 jsr MnDrawFileLine
 inc m_slot
 lda m_slot
 cmp #3
 bne -
 ; start on file 1
 stz m_slot
 jsr MnDrawDetail
@loop:
 lda #2
 sta t0
 lda m_slot
 jsr MnFileRow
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
 jsr MnDrawDetail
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
 jsr MnDrawDetail
 bra @loop
+
 lda pad_pressed
 bit #PAD_B
 beq +
 jsr MnSfxCancel
 jsr MnFileExit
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
 jsr MnWriteMeta
 lda #SFX_SAVE
 jsr MnSfx
 jsr MnDrawFileLine
 ; the old file's detail leaves the screen before its pool tiles are reused, and the new detail's tiles go up
 ; before its map (cutscene review r24: "Tams in Lv", "2:055052", new text drawn over the old for 12-24 frames)
 stz m_faces
 jsl OamClear
 MWIN 1, FS_DROW, 30, 17
 jsr MnFrame
 jsr MnFrame
 lda #1                  ; built with the map held (r25: 8 frames of new map over half-sent tiles were left)
 sta bg3_hold
 jsr MnDrawDetail
 jsl VwfSync
 stz bg3_hold
 lda #2
 sta t0
 lda #2
 sta t1
 lda #28
 sta t2
 lda #2
 sta t3
 jsl Bg3FillRect
 MPRINT MStrSaved, 3, 2
 lda #50
 jsr MnWait
 jsr MnFileExit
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
 jsr MnFileExit
 clc
 rts

; Leaving the file screen: faces off (one frame without them), OBJ palettes 4-7 back.
MnFileExit:
 .ai16
 jsr MnFaceForget        ; their palettes go back below; the tiles stay overwritten
 jsr MnFrame
 ldx #126
-
 lda.l FS_PALSAVE,x
 sta FS_PALBUF,x
 dex
 dex
 bpl -
 A8
 lda #1
 sta pal_dirty
 A16
 rts

; The header line: "Save to which file?" / "Continue which journey?"
MnFileHeader:
 .ai16
 lda #2
 sta t0
 sta t1
 lda #28
 sta t2
 lda #2
 sta t3
 jsl Bg3FillRect
 lda m_mode
 bne +
 MPRINT MStrSaveWhich, 3, 2
 rts
+
 MPRINT MStrLoadWhich, 3, 2
 rts

; "Overwrite File n?  Yes  No" in the header. Carry clear = Yes.
; The file's own cursor stays where it is (the header cursor is separate).
MnConfirmOverwrite:
 .ai16
 lda #2
 sta t0
 sta t1
 lda #28
 sta t2
 lda #2
 sta t3
 jsl Bg3FillRect
 MPRINT MStrOverwrite, 3, 2
 lda m_slot
 inc a
 clc
 adc #'0'
 jsl PrintChar
 lda #'?'
 jsl PrintChar
 MPRINT MStrYes, 22, 2
 MPRINT MStrNo, 27, 2
 jsr MnCursorKeep        ; leave the file's cursor drawn
 stz m_tmp                ; starts on Yes: the play_ch bots save to File 1 with A taps
                         ; (UI review r4 P2-10 asks for No: needs the bots to answer it first)
@loop:
 lda m_tmp
 asl a
 asl a
 clc
 adc m_tmp
 clc
 adc #20                 ; col 20 (Yes) or 25 (No): a blank column after the cursor
 sta t0
 lda #2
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
 lda #2
 sta t0
 lda m_slot
 jsr MnFileRow
 sta t1
 jsr MnCursor
 sec
 rts

; list row of file A
MnFileRow:
 .ai16
 asl a
 clc
 adc #FS_ROW0
 rts

; File m_slot's list line: "File n", then "Chapter n" and the play time, or "- Empty -".
MnDrawFileLine:
 .ai16
 lda m_slot
 jsr MnFileRow
 sta m_tmp+6
 lda #3
 sta t0
 sta t1
 lda m_tmp+6
 sta t1
 lda #27
 sta t2
 lda #1
 sta t3
 jsl Bg3FillRect
 MATTR PAL_GOLD
 lda #4
 sta t0
 lda m_tmp+6
 sta t1
 LPTR MStrFile, ptr0
 jsl PrintStr
 lda m_slot
 inc a
 clc
 adc #'0'
 jsl PrintChar
 MATTR PAL_WHITE
 lda #12
 sta t0
 lda m_tmp+6
 sta t1
 lda m_slot
 jsr MnSlotValid
 bcc +
 MATTR PAL_GREY
 LPTR MStrEmpty, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 rts
+
 jsr MnMetaChapter
 bcc +
 MATTR PAL_GREY
 LPTR MStrOlderSave, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 bra ++
+
 pha
 LPTR MStrChapter, ptr0
 jsl PrintStr
 pla
 clc
 adc #'0'
 jsl PrintChar
++
 ; play time, right of the line
 ldy #play_frames - save_start
 jsr MnSlotWord
 sta m_total
 ldy #play_frames - save_start + 2
 jsr MnSlotWord
 sta m_total+2
 lda #23
 sta t0
 lda m_tmp+6
 sta t1
 jsr MnPrintTime
 rts

; A = the chapter (1-8) file m_slot has reached: the last of FsChapFlags
; that is set in its flags (a chapter's arrival or the previous one's end).
MnSlotChapter:
 .ai16
 ldx #0
@f:
 phx
 lda.l FsChapFlags,x
 pha
 lsr a
 lsr a
 lsr a
 clc
 adc #flags - save_start
 tay
 jsr MnSlotWord
 and #$00FF
 sta t5
 pla
 and #$0007
 tax
 lda t5
 cpx #0
 beq +
-
 lsr a
 dex
 bne -
+
 plx
 and #1
 bne @hit
 inx
 inx
 cpx #FsChapFlagsEnd - FsChapFlags
 bcc @f
@hit:
 txa
 lsr a
 eor #$FFFF
 sec
 adc #8                  ; 8 - index (1 when none is set)
 rts

; After MnWriteSlot (file m_slot): its meta (FS_META).
MnWriteMeta:
 .ai16
 jsr MnSlotChapter       ; from the flags just written, numbered by this build
 sta t5
 lda map_id
 jsr MnMapNamePtr
 lda m_slot
 jsr MnSlotPtr
 lda ptr1
 clc
 adc #FS_META
 sta ptr1
 ldy #0
 lda #$564C              ; "LV"
 sta [ptr1],y
 ldy #2
 lda t5
 xba
 ora #FS_META_VER        ; version byte, then the chapter
 sta [ptr1],y
 ldy #4
 lda #SAVE_STAMP
 sta [ptr1],y
 ; the location name, at +6
 lda ptr1
 clc
 adc #6
 sta ptr1
 ldy #0
 A8
-
 lda [ptr0],y
 sta [ptr1],y
 beq +
 iny
 cpy #FS_NAME_MAX
 bcc -
 lda #0
 sta [ptr1],y
+
 A16
 rts

; ptr1 = meta of file m_slot; carry clear when it has the "LV" mark and a
; version this build reads.
MnMetaPtr:
 .ai16
 lda m_slot
 jsr MnSlotPtr
 lda ptr1
 clc
 adc #FS_META
 sta ptr1
 ldy #0
 lda [ptr1],y
 cmp #$564C
 bne @no
 ldy #2
 lda [ptr1],y
 and #$00FF
 beq @no
 cmp #FS_META_VER + 1
 bcs @no
 clc
 rts
@no:
 sec
 rts

; A = chapter of file m_slot from its meta (carry clear), carry set when unknown.
MnMetaChapter:
 .ai16
 jsr MnMetaPtr
 bcs @no
 ldy #2
 lda [ptr1],y
 xba
 and #$00FF
 beq @no
 cmp #9
 bcs @no
 clc
 rts
@no:
 sec
 rts

; Carry set when file m_slot was saved by another build (stamp differs) or has no meta.
MnMetaStamp:
 .ai16
 jsr MnMetaPtr
 bcs @old
 ldy #4
 lda [ptr1],y
 cmp #SAVE_STAMP
 bne @old
 clc
 rts
@old:
 sec
 rts

; ptr0 = location name of file m_slot: the saved one; for a file without meta
; this build's name for its map id (when in range). Carry set: none.
MnMetaName:
 .ai16
 jsr MnMetaPtr
 bcs @map
 lda ptr1
 clc
 adc #6
 sta ptr0
 lda ptr1+2
 sta ptr0+2
 clc
 rts
@map:
 ldy #save_map - save_start
 jsr MnSlotWord
 cmp #MAP_COUNT
 bcs @none
 jsr MnMapNamePtr
 clc
 rts
@none:
 sec
 rts

FsChapFlags:
 .dw F_C8_ARRIVED, F_CH6_END, F_CH5_END, F_CH4_END, F_CH3_END, F_COURT_SEEN, F_FLATS_SEEN
FsChapFlagsEnd:

FsChapNames:
 .dw MStrCh1 & $FFFF, MStrCh2 & $FFFF, MStrCh3 & $FFFF, MStrCh4 & $FFFF
 .dw MStrCh5 & $FFFF, MStrCh6 & $FFFF, MStrCh7 & $FFFF, MStrCh8 & $FFFF

; The selected file's detail window (rows 11-27).
MnDrawDetail:
 .ai16
 stz m_faces
 jsl OamClear            ; the old faces go while the new tiles upload
 MWIN 1, FS_DROW, 30, 17
 lda m_slot
 jsr MnSlotValid
 bcc +
 MATTR PAL_GREY
 MPRINT MStrNoJourney, 9, FS_DROW + 8
 MATTR PAL_WHITE
 rts
+
 ; chapter title (gold); grey "Older build" when the file's numbers
 ; (flags, map ids) may not match this build, or the file has no meta
 jsr MnMetaStamp
 bcc +
 MATTR PAL_GREY
 lda #FS_DROW + 2
 sta t1
 lda #22
 sta t0
 jsr MnMetaChapter
 bcc ++
 lda #3                  ; no chapter to show: the note takes its place
 sta t0
++
 LPTR MStrOlderBuild, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
+
 jsr MnMetaChapter
 bcs @nochap
 ; "Chapter n: <title>" so it doesn't read as the file's location (UI review r3 P2-5)
 pha
 MATTR PAL_GOLD
 lda #3
 sta t0
 lda #FS_DROW + 2
 sta t1
 LPTR MStrChapter, ptr0
 jsl PrintStr
 lda 1,s
 clc
 adc #'0'
 jsl PrintChar
 LPTR MStrColonSp, ptr0
 jsl PrintStr
 pla
 dec a
 asl a
 tax
 lda.l FsChapNames,x
 sta ptr0
 lda #^FsChapNames
 sta ptr0+2
 jsl PrintStr
 MATTR PAL_WHITE
@nochap:
 ; the party: face, name, level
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
 bne +
 jmp @ptnext
+
 sta m_tmp+6             ; char id
 lda m_tmp+4             ; x = 24 + 56i
 asl a
 asl a
 asl a
 sec
 sbc m_tmp+4
 asl a
 asl a
 asl a
 clc
 adc #24
 sta t0
 lda #FS_FACE_Y
 sta t1
 stz t2
 lda #6
 sta t3
 lda m_tmp+6
 ldx m_tmp+4
 jsr MnFaceShow
 ; name (col 3 + 7i, under the face)
 lda m_tmp+4
 asl a
 asl a
 asl a
 sec
 sbc m_tmp+4
 clc
 adc #3
 sta t0
 sta m_tmp+8
 lda #FS_DROW + 10
 sta t1
 lda m_tmp+6
 jsr MnPrintCharName
 ; Lv
 lda m_tmp+8
 sta t0
 lda #FS_DROW + 11
 sta t1
 MATTR PAL_GOLD
 LPTR MStrLv, ptr0
 jsl PrintStr
 MATTR PAL_WHITE
 lda m_tmp+8
 clc
 adc #3
 sta t0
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
@ptnext:
 inc m_tmp+4
 lda m_tmp+4
 cmp #4
 beq +
 jmp @pt
+
 ; location
 MATTR PAL_GOLD
 MPRINT MStrLocation, 3, FS_DROW + 13
 MPRINT MStrTime, 3, FS_DROW + 15
 MPRINT MStrGold, 17, FS_DROW + 15
 MATTR PAL_WHITE
 jsr MnMetaName          ; ptr0 = the saved location name (or this build's, or none)
 bcs +
 lda #10
 sta t0
 lda #FS_DROW + 13
 sta t1
 jsl PrintStr
+
 ; time and gold
 ldy #play_frames - save_start
 jsr MnSlotWord
 sta m_total
 ldy #play_frames - save_start + 2
 jsr MnSlotWord
 sta m_total+2
 lda #7
 sta t0
 lda #FS_DROW + 15
 sta t1
 jsr MnPrintTime
 ldy #gold - save_start
 jsr MnSlotWord
 sta m_total
 ldy #gold - save_start + 2
 jsr MnSlotWord
 sta m_total+2
 lda #21
 sta t0
 lda #FS_DROW + 15
 sta t1
 jsr MnNum32
 rts

FsCharFace:
 .dw FACE_MIRA, FACE_OSK, FACE_PELL, FACE_TAMSIN

; Load face A (FACE_* id) for party member X (0-3): its palette into OBJ
; palette 4+X, its 36 tiles to OBJ tiles 256 + (X&1)*6 + (X>>1)*96 (6 rows of
; 6, 16x16 sprite layout); m_faces gets bit X. Clobbers t0-t7.
MnFaceLoad:
 .ai16
 pha
 txa
 sta t7                  ; member
 ; tile base
 and #1
 sta t2
 asl a
 clc
 adc t2                  ; (X&1)*3
 asl a                   ; *6
 sta t3
 lda t7
 and #2
 beq +
 lda #96
+
 clc
 adc t3
 adc #256
 sta t3                  ; first tile
 ; record offset = id * 74
 pla
 asl a
 sta t1                  ; id*2
 asl a
 asl a
 sta t0                  ; id*8
 asl a
 asl a
 asl a                   ; id*64
 clc
 adc t0
 adc t1
 sta t0                  ; record
 ; palette -> OBJ palette 4 + member
 tax
 lda.l FaceTable,x
 tax
 lda t7
 asl a
 asl a
 asl a
 asl a
 asl a                   ; * 32 bytes
 tay
 lda #16
 sta t1
-
 lda.l FacePals,x
 sta FS_PALBUF,y
 inx
 inx
 iny
 iny
 dec t1
 bne -
 A8
 lda #1
 sta pal_dirty
 A16
 ; tiles: one 32-byte DMA each (36), the queue waits when full
 lda t0
 inc a
 inc a
 sta t1                  ; next tile word in FaceTable
 stz t2                  ; row
@row:
 stz t4                  ; column
@col:
 ldx t1
 lda.l FaceTable,x
 sta dmaq_arg_src
 lda #32
 sta dmaq_arg_len
 lda t2
 asl a
 asl a
 asl a
 asl a
 clc
 adc t4
 adc t3
 asl a
 asl a
 asl a
 asl a
 clc
 adc #VRAM_OBJ_TILES
 sta dmaq_arg_vaddr
 A8
 lda #^FaceTiles
 sta dmaq_arg_src+2
 A16
 jsl DmaQueueVram
 inc t1
 inc t1
 inc t4
 lda t4
 cmp #6
 bcc @col
 inc t2
 lda t2
 cmp #6
 bcc @row
 ; shown from the next frame
 lda t7
 tax
 lda #1
 cpx #0
 beq +
-
 asl a
 dex
 bne -
+
 tsb m_faces
 rts

; Hero faces in menus (UI review r2 P2-6: one picture for every screen): the 48x48
; dialogue portraits, member slot X (0-3) at (MF_X, MF_Y), face rows MF_CT ..
; MF_CT + MF_CH - 1 (8 px rows; a picker row is 40 px, an Arts header 32).
; Positions live in long WRAM next to FS_PALSAVE; MF_ID caches which face's tiles
; and palette a slot holds (id + 1, 0 = none; MnBegin and MnFileExit clear it).
MF_X = $7EA580
MF_Y = $7EA588
MF_CT = $7EA590
MF_CH = $7EA598
MF_ID = $7EA5A0

; Show character A's face in member slot X (0-3) at (t0, t1), face rows from t2,
; t3 rows. Clobbers t0-t7.
MnFaceShow:
 .ai16
 pha
 txa
 asl a
 tax
 lda t0
 sta.l MF_X,x
 lda t1
 sta.l MF_Y,x
 lda t2
 sta.l MF_CT,x
 lda t3
 sta.l MF_CH,x
 pla
 and #$0003
 asl a
 tay
 phx
 tyx
 lda.l FsCharFace,x
 plx
 inc a
 cmp.l MF_ID,x
 beq @cached
 sta.l MF_ID,x
 dec a
 pha
 txa
 lsr a
 tax
 pla
 jmp MnFaceLoad          ; sets the m_faces bit
@cached:
 lda.l FsBit,x
 tsb m_faces
 rts

; Hide member slot X's face.
MnFaceHide:
 .ai16
 phx
 txa
 asl a
 tax
 lda.l FsBit,x
 trb m_faces
 plx
 rts

; Forget every loaded face (their tiles or palettes were replaced).
MnFaceForget:
 .ai16
 lda #0
 sta.l MF_ID
 sta.l MF_ID+2
 sta.l MF_ID+4
 sta.l MF_ID+6
 stz m_faces
 rts

; OAM for the faces (MnDrawPortraits calls it every menu frame): a whole face is
; nine 16x16 sprites, a cropped one 8x8 sprites (6 per face row).
MnDrawFaces:
 .ai16
 lda m_faces
 bne +
 rts
+
 lda t4                  ; menu loops keep values in t4-t6 across MnFrame
 pha
 lda t5
 pha
 lda t6
 pha
 ldx #0
@m:
 lda m_faces
 and.l FsBit,x
 bne +
 jmp @next
+
 phx
 ; tile base (as MnFaceLoad): (i&1)*6 + (i&2)*48
 txa
 lsr a
 sta t7
 and #1
 sta t5
 asl a
 clc
 adc t5
 asl a
 sta t5
 lda t7
 and #2
 beq +
 lda #96
+
 clc
 adc t5
 sta t5                  ; tile - 256
 lda t7
 clc
 adc #4
 xba
 asl a                   ; palette << 9
 ora #$3100              ; priority 3, name table 2
 ora t5
 sta t6                  ; attr | first tile
 lda.l MF_CT,x
 bne @crop
 lda.l MF_CH,x
 cmp #6
 bne @crop
 ; whole: 3x3 16x16
 stz t5
@r:
 lda 1,s
 tax
 lda t5
 asl a
 asl a
 asl a
 asl a
 clc
 adc.l MF_Y,x
 dec a
 sta t1
 lda.l MF_X,x
 sta t0
 lda t5
 asl a
 asl a
 asl a
 asl a
 asl a                   ; row * 32 tiles
 clc
 adc t6
 sta t2
 ldy #3
-
 phy
 lda #1
 jsl OamPut
 ply
 lda t0
 clc
 adc #16
 sta t0
 inc t2
 inc t2
 dey
 bne -
 inc t5
 lda t5
 cmp #3
 bcc @r
 bra @done
@crop:
 ; 8x8: face row r = CT .. CT+CH-1, tile = first + r*16 + c
 stz t5                  ; rows drawn
@cr:
 lda 1,s
 tax
 lda t5
 cmp.l MF_CH,x
 bcs @done
 asl a
 asl a
 asl a
 clc
 adc.l MF_Y,x
 dec a
 sta t1
 lda.l MF_X,x
 sta t0
 lda t5
 clc
 adc.l MF_CT,x
 asl a
 asl a
 asl a
 asl a
 clc
 adc t6
 sta t2
 ldy #6
-
 phy
 lda #0
 jsl OamPut
 ply
 lda t0
 clc
 adc #8
 sta t0
 inc t2
 dey
 bne -
 inc t5
 bra @cr
@done:
 plx
@next:
 inx
 inx
 cpx #8
 bcs +
 jmp @m
+
 pla
 sta t6
 pla
 sta t5
 pla
 sta t4
 rts

FsBit:
 .dw 1, 2, 4, 8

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
MStrNoJourney: .db "No journey saved here.", 0
MStrChapter: .db "Chapter ", 0
MStrColonSp: .db ": ", 0
MStrOlderSave: .db "Older save", 0
MStrOlderBuild: .db "Older build", 0
MStrCh1: .db "Brindle Isle", 0
MStrCh2: .db "The Dry Flats", 0
MStrCh3: .db "The Sunken Abbey", 0
MStrCh4: .db "Veil Academy", 0
MStrCh5: .db "Fort Corvane", 0
MStrCh6: .db "The Five Towers", 0
MStrCh7: .db "The Seabed Gate", 0
MStrCh8: .db "The Deep Clock", 0
MStrOverwrite: .db "Overwrite File ", 0
MStrYes: .db "Yes", 0
MStrNo: .db "No", 0
