; ---------------------------------------------------------------------------
; Game entry point (temporary test screen)
; ---------------------------------------------------------------------------
GameMain:
 AI16
 .ai16
 A8
 lda #$01            ; mode 1
 ora #$08            ; BG3 high priority
 sta BGMODE
 lda #(VRAM_BG3_MAP >> 8) & $FC
 sta BG3SC
 lda #(VRAM_BG3_TILES >> 12)
 sta BG34NBA
 lda #$04            ; BG3 only for now
 sta tm_shadow
 jsl TextInit
 ; palette 0: backdrop navy, white, shadow, window blue
 AI16
 lda #TestPal & $ffff
 sta ptr0
 A8
 lda #^TestPal
 sta ptr0+2
 A16
 lda #8
 sta t0
 lda #0
 jsl PaletteLoad
 ; window
 lda #2
 sta t0
 lda #18
 sta t1
 lda #28
 sta t2
 lda #8
 sta t3
 jsl DrawWindow
 lda #HelloText & $ffff
 sta ptr0
 A8
 lda #^HelloText
 sta ptr0+2
 A16
 lda #4
 sta t0
 lda #19
 sta t1
 jsl PrintStr
 lda #4
 sta t0
 lda #23
 sta t1
 lda #12345
 ldx #6
 jsl PrintNum
 jsl SpcBoot
 lda #SONG_TEST
 jsl SpcPlaySong
 jsl FadeIn
@loop:
 jsl WaitFrame
 bra @loop

TestPal:
 .dw $1084, $7FFF, $0C63, $5149

HelloText:
 .db "LANTERN SEA", $0A
 .db "The lights went out over", $0A
 .db "Brindle Isle last night.", 0
