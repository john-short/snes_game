; ---------------------------------------------------------------------------
; Game entry point
; ---------------------------------------------------------------------------
GameMain:
 AI16
 jsl CfgLoad             ; options from SRAM (window colour, sound, speeds)
 jsr WinGradSetup
 jsl SpcBoot
 jsl CfgApplySound
 jml TitleScreen

; jsl entry (the world map gives the channels back)
WinGradSetupL:
 php
 AI16
 jsr WinGradSetup
 plp
 rtl

; HDMA channels 4-7: window colour gradient (tables in bank $80), the set
; for the window colour in cfg_win (Options; tools/art/wingrad.py THEMES).
; Pointing the channels at another set takes effect from the next frame.
WinGradSetup:
 .ai16
 lda cfg_win
 and #$00FF
 cmp #WIN_THEMES
 bcc +
 lda #0
+
 asl a
 asl a
 asl a
 sta t7                  ; set * 8
 ldx #0
-
 txa
 lsr a
 lsr a
 lsr a                   ; (channel - 4) * 2
 clc
 adc t7
 tay
 lda WinGradPtrs,y
 sta $4342,x             ; source address (bank $80 below)
 A8
 lda #$03                ; mode 3: two registers, each written twice
 sta $4340,x
 lda #$21                ; CGADD / CGDATA
 sta $4341,x
 lda #$80
 sta $4344,x
 A16
 txa
 clc
 adc #$10
 tax
 cpx #$40
 bne -
 rts

; BG3 text palettes 0-3: white, grey, gold text; 3 = window frame (cream,
; navy). Colour 2 is the near-black navy text shadow; colour 3 the window
; gradient (rewritten per line by HDMA).
TextPal:
 .dw $0000, $7FFF, $1842, $5149
 .dw $0000, $5AD6, $1842, $5149
 .dw $0000, $2B7F, $1842, $5149
 .dw $0000, $679E, $1842, $5149
