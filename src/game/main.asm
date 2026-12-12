; ---------------------------------------------------------------------------
; Game entry point
; ---------------------------------------------------------------------------
GameMain:
 AI16
 jsl SpcBoot
 jml TitleScreen

; BG3 text palettes 0-3: white, grey, gold, blue (shared shadow + window colours)
TextPal:
 .dw $0000, $7FFF, $0C63, $5149
 .dw $0000, $4A52, $0C63, $5149
 .dw $0000, $2B7F, $0C63, $5149
 .dw $0000, $7EF0, $0C63, $5149
