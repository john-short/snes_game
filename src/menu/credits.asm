; ---------------------------------------------------------------------------
; The credits (docs/CH8_ENDING.md 10-11): the `ending` script op (EndingSequence)
; comes here after the last scene. Pages from build/data/credits.asm
; (tools/credits.py <- assets/scripts/credits.txt) fade in and out one by one on
; a black screen over the `credits` song: a gold heading and up to four white
; lines, centred. "The End" waits for a button. Then the clear save (section
; 11): A saves the cleared journey (GAME_CLEAR set, the Warden waiting again,
; the party at home in Brindle), B goes straight to the title.
; Never returns: it ends at TitleScreen.
; ---------------------------------------------------------------------------
CR_COL = 1                    ; canvas: BG3 cells (1, 10), 30 x 8 tiles (240 tiles from VWF tile 0)
CR_ROW = 10
CR_W = 30
CR_H = 8
cr_kind = m_tmp               ; menu scratch (the menus aren't up while the credits run)
cr_n = m_tmp + 2
cr_hold = m_tmp + 4
cr_next = m_tmp + 6
cr_y = m_tmp + 8
cr_left = m_tmp + 10

CreditsRoll:
 AI16
 ldx #STACK_TOP
 txs
 SETDB $80
 jsl FadeOut
 lda #SONG_CREDITS
 jsl SpcPlaySong
 jsr CrScreen
 LPTR CreditPages, ptr0
@page:
 lda [ptr0]
 and #$00FF
 cmp #$FF
 beq @done
 sta cr_kind
 ldy #1
 lda [ptr0],y
 and #$00FF
 sta cr_n
 iny
 lda [ptr0],y
 sta cr_hold
 lda ptr0
 clc
 adc #4
 sta ptr0
 jsr CrDrawPage           ; leaves ptr0 after the page's last line
 lda ptr0
 sta cr_next
 jsl FadeIn
 lda cr_kind
 cmp #3                   ; The End: held until a button
 bne +
 jsr CrWaitButton
 bra @out
+
 lda cr_hold
-
 pha
 jsl WaitFrame
 pla
 dec a
 bne -
@out:
 jsl FadeOut
 lda cr_next
 sta ptr0
 lda #^CreditPages
 sta ptr0+2
 bra @page
@done:
 ; ---- the clear save ----
 jsr CrClearCanvas
 LPTR CrStrSave1, ptr0
 lda #8
 jsr CrLine
 LPTR CrStrSave2, ptr0
 lda #32
 jsr CrLine
 jsl FadeIn
-
 jsl WaitFrame
 lda pad_pressed
 bit #PAD_B
 bne @title
 bit #PAD_A
 beq -
 jsr CrMusicOut
 jsl FadeOut
 ; the journey as it stands before the heart, with GAME_CLEAR: the Warden waits again
 lda #F_GAME_CLEAR
 jsl SetFlag
 lda #F_WARDEN_BEATEN
 jsl ClearFlag
 lda #F_SEA_HOME
 jsl ClearFlag
 lda #F_H8_SEEN
 jsl ClearFlag
 lda #MAP_TOLLE_2F       ; home: Mira's room in Brindle
 sta map_id
 lda #CR_HOME_X
 sta actor_tx
 lda #CR_HOME_Y
 sta actor_ty
 stz actor_dir
 jsr MnBegin
 stz m_mode
 jsr MnFileScreen
@title:
 jsr CrMusicOut
 jsl FadeOut
 jml TitleScreen

; Fade the credits song out (about 1.3 s) before the title or the clear save's
; reload, so it doesn't cut off mid-phrase (audio review ch7m2-ending P2).
CrMusicOut:
 .ai16
 lda #$00FF
 jsl SpcFade
 lda #80
-
 pha
 jsl WaitFrame
 pla
 dec a
 bne -
 rts

CR_HOME_X = 7
CR_HOME_Y = 7

; Black screen, BG3 only, the text palettes (as the game-over screen).
CrScreen:
 .ai16
 A8
 lda #$80
 sta inidisp_shadow
 A16
 jsl WaitFrame
 A8
 lda #$80
 sta INIDISP
 stz HDMAEN
 stz hdmaen_shadow
 lda #$09
 sta BGMODE
 lda #(VRAM_BG3_MAP >> 8) & $FC
 sta BG3SC
 lda #VRAM_BG3_TILES >> 12
 sta BG34NBA
 lda #$04                ; BG3 only
 sta tm_shadow
 stz cgwsel_shadow
 stz cgadsub_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
 stz bg3_hofs
 lda #$FFFF
 sta bg3_vofs
 jsl OamClear
 jsl TextInit
 LPTR TextPal, ptr0
 lda #32
 sta t0
 lda #0
 jsl PaletteLoad
 stz pal_buf             ; black backdrop
 rts

; A fresh canvas (white text, transparent background).
CrClearCanvas:
 .ai16
 lda ptr0
 pha
 lda ptr0+2
 pha
 jsl Bg3Clear
 lda #1
 sta vwf_mode
 stz vwf_base
 lda #CR_COL
 sta t0
 lda #CR_ROW
 sta t1
 lda #CR_W
 sta t2
 lda #CR_H
 sta t3
 lda #TEXT_ATTR
 jsl VwfOpen
 pla
 sta ptr0+2
 pla
 sta ptr0
 rts

; Draw the page at [ptr0] (cr_kind, cr_n lines): the lines centred, 12 px apart,
; the block centred in the 64-px canvas; a heading (kind 1) or title (2, 3) in gold
; on its own row with a gap under it.
CrDrawPage:
 .ai16
 jsr CrClearCanvas
 ; block height: n lines * 12, + 4 for a heading's gap
 lda cr_n
 asl a
 clc
 adc cr_n
 asl a
 asl a                   ; *12
 sta t4
 lda cr_kind
 cmp #1
 bne +
 lda t4
 clc
 adc #4
 sta t4
+
 lda #64
 sec
 sbc t4
 lsr a
 and #$FFF8              ; first line on a tile row (the heading's own palette row)
 sta cr_y
 lda cr_kind
 beq @lines
 ; gold first line: its tile row in palette 2
 lda cr_y
 lsr a
 lsr a
 lsr a
 pha
 lda #CR_COL
 sta t0
 lda #CR_ROW
 sta t1
 pla
 ldx #TEXT_ATTR | $0800
 jsl VwfRowAttr
@lines:
 lda cr_n
 sta cr_left
@line:
 lda cr_left
 beq @end
 lda cr_y
 jsr CrLine              ; advances ptr0 past the string
 lda cr_y
 clc
 adc #12
 sta cr_y
 lda cr_kind
 cmp #1
 bne +
 lda cr_left
 cmp cr_n                ; after the heading: 4 px more
 bne +
 lda cr_y
 clc
 adc #4
 sta cr_y
+
 dec cr_left
 bra @line
@end:
 rts

; Print [ptr0] centred on canvas row y = A (pixels); ptr0 then points past its 0.
CrLine:
 .ai16
 sta vwf_y
 jsl VwfStrWidth
 eor #$FFFF
 sec
 adc #CR_W * 8
 lsr a
 sta vwf_x
 jsl VwfPrintStr
 ldy #0
-
 lda [ptr0],y
 iny
 and #$00FF
 bne -
 tya
 clc
 adc ptr0
 sta ptr0
 rts

; Wait for A, B or Start (pressed after at least a second).
CrWaitButton:
 .ai16
 lda #60
-
 pha
 jsl WaitFrame
 pla
 dec a
 bne -
-
 jsl WaitFrame
 lda pad_pressed
 and #PAD_A | PAD_B | PAD_START
 beq -
 rts

CrStrSave1: .db "Save your cleared journey?", 0
CrStrSave2: .db "A: save        B: to the title", 0
