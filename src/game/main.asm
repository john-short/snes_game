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

; HDMA channels 4-7: window colour gradient (tables in bank $80).
WinGradSetup:
 .ai16
 lda #0                  ; B = 0: tax below copies all 16 bits
 A8
 ldx #0
-
 lda #$03                ; mode 3: two registers, each written twice
 sta $4340,x
 lda #$21                ; CGADD / CGDATA
 sta $4341,x
 lda #$80
 sta $4344,x
 txa
 lsr a
 lsr a
 lsr a
 lsr a                   ; channel - 4
 asl a
 phx
 tax
 lda.l WinGradPtrs,x
 plx
 sta $4342,x
 phx
 txa
 lsr a
 lsr a
 lsr a
 lsr a
 asl a
 tax
 lda.l WinGradPtrs+1,x
 plx
 sta $4343,x
 txa
 clc
 adc #$10
 tax
 cpx #$40
 bne -
 A16
 rts
WinGradPtrs:
 .dw WinGrad0, WinGrad1, WinGrad2, WinGrad3

; BG3 text palettes 0-3: white, grey, gold text; 3 = window frame (cream,
; navy). Colour 2 is the near-black navy text shadow; colour 3 the window
; gradient (rewritten per line by HDMA).
TextPal:
 .dw $0000, $7FFF, $1842, $5149
 .dw $0000, $5AD6, $1842, $5149
 .dw $0000, $2B7F, $1842, $5149
 .dw $0000, $679E, $1842, $5149
