; ---------------------------------------------------------------------------
; Options (field menu "Options", title "Options"): message speed, battle
; speed, stereo / mono, window colour. Kept in SRAM after the three save files
; (CFG_SRAM), so they hold for every file and from the title screen.
; Layout: "LSCF", cfg_msg..cfg_end bytes, checksum (sum of the bytes ^ $A5).
; UI review r1 P1 #6.
; ---------------------------------------------------------------------------
CFG_SRAM = $701800
OPT_COUNT = 4
OPT_ROW0 = 7                    ; first option label row
OPT_PITCH = 5                   ; rows per option (label, gap, choices, 2 blank; the code multiplies by 5)

; Read the options from SRAM, or set the defaults (jsl, any DB).
CfgLoad:
 php
 AI16
 lda.l CFG_SRAM
 cmp #$534C              ; "LS"
 bne @def
 lda.l CFG_SRAM+2
 cmp #$4643              ; "CF"
 bne @def
 jsr CfgSum
 sta t5
 lda.l CFG_SRAM+4+CFG_LEN
 and #$00FF
 cmp t5
 bne @def
 ldx #0
-
 lda.l CFG_SRAM+4,x
 sta cfg_msg,x
 inx
 inx
 cpx #CFG_LEN
 bcc -
 ; out-of-range values (an older layout) fall back to the defaults
 A8
 lda cfg_msg
 cmp #4
 bcs @def8
 lda cfg_bspd
 cmp #3
 bcs @def8
 lda cfg_snd
 cmp #2
 bcs @def8
 lda cfg_win
 cmp #WIN_THEMES
 bcs @def8
 plp
 rtl
@def8:
 A16
@def:
 lda #$0101              ; message fast (1 char a frame), battle normal
 sta cfg_msg
 stz cfg_snd             ; stereo, window colour 0 (blue)
 plp
 rtl

; A (8-bit sum of the SRAM option bytes) ^ $A5, 16-bit A, high byte 0
CfgSum:
 .ai16
 ldx #0
 A8
 lda #0
-
 clc
 adc.l CFG_SRAM+4,x
 inx
 cpx #CFG_LEN
 bcc -
 eor #$A5
 A16
 and #$00FF
 rts

; Write the options to SRAM (jsl).
CfgSave:
 php
 AI16
 lda #$534C
 sta.l CFG_SRAM
 lda #$4643
 sta.l CFG_SRAM+2
 ldx #0
-
 lda cfg_msg,x
 sta.l CFG_SRAM+4,x
 inx
 inx
 cpx #CFG_LEN
 bcc -
 jsr CfgSum
 A8
 sta.l CFG_SRAM+4+CFG_LEN
 plp
 rtl

; Send the sound option to the driver (after SpcBoot) (jsl).
CfgApplySound:
 php
 AI16
 lda cfg_snd
 and #$00FF
 jsl SpcMono
 plp
 rtl

; ---------------------------------------------------------------------------
; The Options screen (jsr from the field menu or the title; MnBegin done).
; Up/Down picks an option, Left/Right changes it at once; B, Start or A on
; "Done" saves and returns. The window colour changes live.
; ---------------------------------------------------------------------------
MnOptions:
 .ai16
 stz m_cur
 jsl Bg3Clear
 stz m_mcur
 jsr MnPortraitsClear
 jsr MnDescWin
 MWIN 1, 4, 30, 23              ; TV-safe: cols 1-30, rows 4-26
 MATTR PAL_GOLD
 MPRINT MStrOptions, 3, 5
 MATTR PAL_WHITE
 ldx #0
-
 phx
 txa
 jsr MnOptDraw
 plx
 inx
 cpx #OPT_COUNT
 bne -
@moved:
 lda m_cur
 asl a
 tax
 lda.l OptHelp,x
 sta ptr0
 lda #^OptHelp
 sta ptr0+2
 jsr MnDescPrint
@loop:
 lda #2
 sta t0
 lda m_cur
 asl a
 asl a
 clc
 adc m_cur               ; * 5 (label, gap, choices, two blank rows)
 adc #OPT_ROW0
 sta t1
 jsr MnCursor
 jsr MnFrame
 lda pad_repeat
 bit #PAD_DOWN
 beq +
 lda m_cur
 inc a
 cmp #OPT_COUNT
 bcc ++
 lda #0
++
 sta m_cur
 jsr MnSfxCursor
 bra @moved
+
 bit #PAD_UP
 beq +
 lda m_cur
 dec a
 bpl ++
 lda #OPT_COUNT-1
++
 sta m_cur
 jsr MnSfxCursor
 bra @moved
+
 bit #PAD_RIGHT
 beq +
 lda #1
 jsr MnOptStep
 bra @loop
+
 bit #PAD_LEFT
 beq +
 lda #$FFFF
 jsr MnOptStep
 bra @loop
+
 lda pad_pressed
 bit #PAD_B | PAD_START | PAD_A
 beq @loop
 jsr MnSfxCancel
 jsl CfgSave
 rts

; Change option m_cur by A (+1 / -1), wrapping; redraw it and apply it.
MnOptStep:
 .ai16
 sta t6
 ldx m_cur
 lda cfg_msg,x
 and #$00FF
 clc
 adc t6
 sta t6
 lda.l OptCounts,x
 and #$00FF
 sta t5
 lda t6
 bpl +
 lda t5
 dec a
 bra ++
+
 cmp t5
 bcc ++
 lda #0
++
 A8
 sta cfg_msg,x
 A16
 jsr MnSfxCursor
 lda m_cur
 jsr MnOptDraw
 lda m_cur
 cmp #2
 bne +
 jsl CfgApplySound
+
 lda m_cur
 cmp #3
 bne +
 jsl WinGradSetupL       ; the new window colour shows at once
+
 rts

; Draw option A: gold label, then its choices; the chosen one white, the rest grey.
MnOptDraw:
 .ai16
 sta m_tmp
 asl a
 asl a
 clc
 adc m_tmp               ; * 5
 adc #OPT_ROW0
 sta m_tmp+2             ; label row
 lda #4
 sta t0
 lda m_tmp+2
 sta t1
 lda m_tmp
 asl a
 tax
 lda.l OptLabels,x
 sta ptr0
 lda #^OptLabels
 sta ptr0+2
 MATTR PAL_GOLD
 jsl PrintStr
 ; choices two rows down: a gap under the label (UI review r3 P2-6)
 lda #5
 sta t0
 inc m_tmp+2
 inc m_tmp+2
 lda m_tmp
 asl a
 tax
 lda.l OptChoices,x
 sta ptr0
 lda #^OptChoices
 sta ptr0+2
 stz m_tmp+4             ; choice index
 ldx m_tmp
 lda cfg_msg,x
 and #$00FF
 sta m_tmp+6             ; chosen
 lda.l OptCounts,x
 and #$00FF
 sta m_tmp+8
-
 lda m_tmp+2
 sta t1
 MATTR PAL_GREY
 lda m_tmp+4
 cmp m_tmp+6
 bne +
 MATTR PAL_WHITE
+
 jsl PrintStr            ; leaves ptr0 on the next choice
 inc t0
 inc m_tmp+4
 lda m_tmp+4
 cmp m_tmp+8
 bne -
 MATTR PAL_WHITE
 rts

OptLabels:
 .dw MStrOptMsg & $FFFF, MStrOptBattle & $FFFF, MStrOptSound & $FFFF, MStrOptWin & $FFFF
OptChoices:
 .dw MStrOptMsgC & $FFFF, MStrOptBattleC & $FFFF, MStrOptSoundC & $FFFF, WinThemeNamesM & $FFFF
OptCounts:
 .db 4, 3, 2, WIN_THEMES
OptHelp:
 .dw MStrOptMsgH & $FFFF, MStrOptBattleH & $FFFF, MStrOptSoundH & $FFFF, MStrOptWinH & $FFFF

MStrOptions: .db "Options", 0
MStrOptMsg: .db "Message speed", 0
MStrOptMsgC: .db "Instant", 0, "Fast", 0, "Normal", 0, "Slow", 0
MStrOptBattle: .db "Battle speed", 0
MStrOptBattleC: .db "Fast", 0, "Normal", 0, "Slow", 0
MStrOptSound: .db "Sound", 0
MStrOptSoundC: .db "Stereo", 0, "Mono", 0
MStrOptWin: .db "Window colour", 0
WinThemeNamesM: .db "Blue", 0, "Teal", 0, "Plum", 0, "Slate", 0, "Umber", 0
.assert WIN_THEMES == 5, "update WinThemeNamesM (menu_opts.asm) to match wingrad.py THEMES"
MStrOptMsgH: .db "How fast text appears. Hold A or B to fill a page.", 0
MStrOptBattleH: .db "How long battle messages stay on screen.", 0
MStrOptSoundH: .db "Stereo, or Mono for one speaker.", 0
MStrOptWinH: .db "The colour of every window.", 0
