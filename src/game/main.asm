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

; HDMA channel 4: window colour gradient (tables in bank $80, tools/art/wingrad.py),
; the table for the window colour in cfg_win (Options; THEMES). One 1-line entry
; per scanline rotates through the four text palettes' colour 3, so channels 5-7
; stay free (battle FX use 5 and 6). A new pointer takes effect from the next frame.
WinGradSetup:
 .ai16
 lda cfg_win
 and #$00FF
 cmp #WIN_THEMES
 bcc +
 lda #0
+
 asl a
 tay
 lda WinGradPtrs,y
 sta $4342               ; source address (bank $80 below)
 A8
 lda #$03                ; mode 3: two registers, each written twice
 sta $4340
 lda #$21                ; CGADD / CGDATA
 sta $4341
 lda #$80
 sta $4344
 A16
 rts

; BG3 text palettes 0-3: white, grey, gold text; 3 = window frame (cream,
; navy). Colour 2 is the near-black navy text shadow; colour 3 the window
; gradient (rewritten per line by HDMA).
TextPal:
 .dw $0000, $7FFF, $1842, $5149
 .dw $0000, $5AD6, $1842, $5149
 .dw $0000, $2B7F, $1842, $5149
 .dw $0000, $679E, $1842, $5149
