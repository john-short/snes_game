; ---------------------------------------------------------------------------
; Game entry point
; ---------------------------------------------------------------------------
GameMain:
 AI16
 jsr WinGradSetup
 jsl SpcBoot
 jml TitleScreen

; jsl entry (the world map gives the channels back)
WinGradSetupL:
 php
 AI16
 jsr WinGradSetup
 plp
 rtl

; HDMA channel 4: window colour gradient (table in bank $80, tools/art/wingrad.py:
; one 1-line entry per scanline, rotating through the four text palettes'
; colour 3). Channels 5-7 are free (battle FX use 5 and 6).
WinGradSetup:
 .ai16
 A8
 lda #$03                ; mode 3: two registers, each written twice
 sta $4340
 lda #$21                ; CGADD / CGDATA
 sta $4341
 lda #^WinGrad0
 sta $4344
 A16
 lda #WinGrad0 & $FFFF
 sta $4342
 rts

; BG3 text palettes 0-3: white, grey, gold text; 3 = window frame (cream,
; navy). Colour 2 is the near-black navy text shadow; colour 3 the window
; gradient (rewritten per line by HDMA).
TextPal:
 .dw $0000, $7FFF, $1842, $5149
 .dw $0000, $5AD6, $1842, $5149
 .dw $0000, $2B7F, $1842, $5149
 .dw $0000, $679E, $1842, $5149
