; ---------------------------------------------------------------------------
; Game entry point
; ---------------------------------------------------------------------------
GameMain:
 AI16
 jsl SpcBoot
 jsl FieldSetupPPU
 jsl TextInit
 ; sprite palettes -> CGRAM 128-255, text palette 0
 lda #SpritePalettes & $ffff
 sta ptr0
 A8
 lda #^SpritePalettes
 sta ptr0+2
 A16
 lda #256
 sta t0
 lda #128
 jsl PaletteLoad
 lda #TextPal & $ffff
 sta ptr0
 A8
 lda #^TextPal
 sta ptr0+2
 A16
 lda #8
 sta t0
 lda #0
 jsl PaletteLoad
 jsl NewGameState
 lda #$FFFF
 sta tileset_id
 stz field_mode
 lda #20
 sta t0
 lda #10
 sta t1
 lda #0
 sta t2
 lda #MAP_TESTVILLAGE
 jsl FieldEnterMap
 jml FieldMain

TextPal:
 .dw $0000, $7FFF, $0C63, $5149
