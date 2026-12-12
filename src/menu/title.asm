; ---------------------------------------------------------------------------
; Title screen, new game / continue, game over.
; ---------------------------------------------------------------------------
TITLE_TEXT_ROW = 22

; CGRAM indices animated on the title
CG_STAR_D = 16 + 15
CG_WAVE   = 32 + 12
CG_MREF   = 32 + 13
CG_MREF2  = 32 + 14
CG_LAMP2  = 48 + 11

; Entry (jml) from reset and from game over.
TitleScreen:
 AI16
 ldx #STACK_TOP
 txs
 SETDB $80
 jsl FadeOut
 jsr TitleSetup
 lda #SONG_TITLE
 jsl SpcPlaySong
 jsl FadeIn
 stz m_tmp+8             ; frame counter
 ; "Press Start"
@press:
 jsr TitleFrame
 lda m_tmp+8
 and #$0020
 beq +
 MATTR PAL_WHITE | FONT_CLEAR
 MPRINT MStrPress, 11, TITLE_TEXT_ROW
 MATTR PAL_WHITE
 bra ++
+
 jsr TitleClearText
++
 lda pad_pressed
 and #PAD_START | PAD_A
 beq @press
 jsr MnSfxConfirm
 ; New Game / Continue
 jsr TitleCheckSaves     ; m_tmp+10 = 1 if any valid file
 stz m_main
 lda m_tmp+10
 beq @menu
 lda #1
 sta m_main              ; default to Continue when a save exists
@menu:
 lda #PAL_WHITE | FONT_CLEAR
 sta m_curattr
 jsr TitleClearText
 MATTR PAL_WHITE | FONT_CLEAR
 MPRINT MStrNewGame, 14, TITLE_TEXT_ROW
 lda m_tmp+10
 bne +
 MATTR PAL_GREY | FONT_CLEAR
+
 MPRINT MStrContinue, 14, TITLE_TEXT_ROW+2
 MATTR PAL_WHITE
 stz m_mcur
@mloop:
 lda #12
 sta t0
 lda m_main
 asl a
 clc
 adc #TITLE_TEXT_ROW
 sta t1
 jsr MnCursor
 jsr TitleFrame
 lda pad_repeat
 bit #PAD_UP | PAD_DOWN
 beq +
 lda m_tmp+10
 beq @mloop
 lda m_main
 eor #1
 sta m_main
 jsr MnSfxCursor
 bra @mloop
+
 lda pad_pressed
 bit #PAD_A | PAD_START
 beq @mloop
 lda m_main
 bne @continue
 ; new game
 jsr MnSfxConfirm
 lda #SONG_NONE
 jsl SpcPlaySong
 jsl FadeOut
 jsl NewGameState
 lda #START_DIR
 sta t2
 lda #START_X
 sta t0
 lda #START_Y
 sta t1
 lda #START_MAP
 jml EnterFieldFresh
@continue:
 jsr MnSfxConfirm
 jsr MnBegin
 lda #1
 sta m_mode
 jsr MnFileScreen
 bcc @loaded
 ; cancelled: back to the title picture
 jsl Bg3Clear
 jsl WaitFrame
 A8
 stz hdmaen_shadow
 lda #$09
 sta BGMODE
 lda #$17
 sta tm_shadow
 A16
 jmp @menu
@loaded:
 lda #SONG_NONE
 jsl SpcPlaySong
 jsl FadeOut
 lda save_x
 sta t0
 lda save_y
 sta t1
 lda save_dir
 sta t2
 lda save_map
 jml EnterFieldFresh

; m_tmp+10 = 1 when any file holds a save
TitleCheckSaves:
 .ai16
 stz m_tmp+10
 ldx #0
-
 phx
 txa
 jsr MnSlotValid
 plx
 bcs +
 lda #1
 sta m_tmp+10
+
 inx
 cpx #3
 bne -
 rts

TitleClearText:
 .ai16
 lda #8
 sta t0
 lda #TITLE_TEXT_ROW
 sta t1
 lda #16
 sta t2
 lda #3
 sta t3
 jsl Bg3ClearRect
 stz m_mcur
 rts

; Build the title display (screen is faded out).
TitleSetup:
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
 lda #((VRAM_BG1_MAP >> 8) & $FC)
 sta BG1SC
 lda #((VRAM_BG2_MAP >> 8) & $FC)
 sta BG2SC
 lda #(VRAM_BG3_MAP >> 8) & $FC
 sta BG3SC
 lda #(VRAM_BG12_TILES >> 12) | ((VRAM_BG12_TILES >> 12) << 4)
 sta BG12NBA
 lda #VRAM_BG3_TILES >> 12
 sta BG34NBA
 lda #VRAM_OBJ_TILES >> 13
 sta OBSEL
 lda #$17
 sta tm_shadow
 stz ts_shadow
 stz cgwsel_shadow
 stz cgadsub_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
 stz bg1_hofs
 stz bg2_hofs
 stz bg3_hofs
 lda #$FFFF
 sta bg1_vofs
 sta bg2_vofs
 sta bg3_vofs
 ; graphics
 LPTR TitleChr, ptr0
 lda #TitleChrEnd - TitleChr
 sta t0
 lda #VRAM_BG12_TILES
 jsl VramUploadNow
 LPTR TitleBg1Map, ptr0
 lda #32*28*2
 sta t0
 lda #VRAM_BG1_MAP
 jsl VramUploadNow
 LPTR TitleBg2Map, ptr0
 lda #32*28*2
 sta t0
 lda #VRAM_BG2_MAP
 jsl VramUploadNow
 LPTR TitleLogoChr, ptr0
 lda #TitleLogoChrEnd - TitleLogoChr
 sta t0
 lda #VRAM_OBJ_TILES
 jsl VramUploadNow
 jsl TextInit
 ; palettes: text 0-15, scene 16-63, logo = sprite palette 7
 LPTR TextPal, ptr0
 lda #32
 sta t0
 lda #0
 jsl PaletteLoad
 LPTR TitlePal+32, ptr0
 lda #96
 sta t0
 lda #16
 jsl PaletteLoad
 LPTR SpritePalettes, ptr0
 lda #256
 sta t0
 lda #128
 jsl PaletteLoad
 LPTR TitleLogoPal, ptr0
 lda #32
 sta t0
 lda #240
 jsl PaletteLoad
 jsr MnPortraitsClear
 jsr TitleDrawLogo
 MATTR PAL_WHITE
 rts

TitleDrawLogo:
 .ai16
 jsl OamClear
 ldx #0
 ldy #TITLE_LOGO_SPRITES
-
 lda.l TitleLogoOam,x
 and #$00FF
 sta t0
 lda.l TitleLogoOam+1,x
 and #$00FF
 dec a
 sta t1
 lda.l TitleLogoOam+2,x
 ora #$3E00              ; priority 3, palette 7
 sta t2
 lda #1
 jsl OamPut
 inx
 inx
 inx
 inx
 dey
 bne -
 rts

; One title frame: palette animation + logo sprites + vblank.
TitleFrame:
 .ai16
 inc m_tmp+8
 inc play_frames         ; harmless: reset by new game / load
 ; moon reflection shimmer
 lda m_tmp+8
 and #$000F
 bne ++
 lda m_tmp+8
 and #$0010
 beq +
 lda #$6B19              ; light
 ldx #$7BDF              ; bright
 bra +++
+
 lda #$7BDF
 ldx #$6B19
+++
 sta pal_buf + CG_MREF*2
 stx pal_buf + CG_MREF2*2
 A8
 lda #1
 sta pal_dirty
 A16
++
 ; star twinkle and lamp pulse
 lda m_tmp+8
 and #$001F
 bne ++
 lda m_tmp+8
 and #$0020
 beq +
 lda #$6A71              ; dim star brighter
 ldx #$53FF              ; lamp bright
 bra +++
+
 lda #$5A51
 ldx #$3B7F
+++
 sta pal_buf + CG_STAR_D*2
 stx pal_buf + CG_LAMP2*2
 A8
 lda #1
 sta pal_dirty
 A16
++
 jsr TitleDrawLogo
 jsl WaitFrame
 rts

; Build the field display from scratch (after title / game over) and enter
; map A at (t0,t1) facing t2. Screen must be faded out.
EnterFieldFresh:
 AI16
 pha
 lda t0
 pha
 lda t1
 pha
 lda t2
 pha
 A8
 lda #$80
 sta inidisp_shadow
 A16
 jsl WaitFrame
 A8
 lda #$80
 sta INIDISP
 A16
 jsl FieldSetupPPU
 jsl TextInit
 LPTR SpritePalettes, ptr0
 lda #256
 sta t0
 lda #128
 jsl PaletteLoad
 LPTR TextPal, ptr0
 lda #32
 sta t0
 lda #0
 jsl PaletteLoad
 jsl OamClear
 lda #$FFFF
 sta tileset_id
 sta bg3_vofs
 stz bg3_hofs
 stz field_mode
 stz warp_pending
 pla
 sta t2
 pla
 sta t1
 pla
 sta t0
 pla
 jsl FieldEnterMap
 jml FieldMain

; ---------------------------------------------------------------------------
; Game over (jml): the lantern goes out. Continue from a file or return to title.
; ---------------------------------------------------------------------------
GameOver:
 AI16
 ldx #STACK_TOP
 txs
 SETDB $80
 lda #SONG_NONE
 jsl SpcPlaySong
 jsl FadeOut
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
 lda #$14                ; BG3 + OBJ (lantern)
 sta tm_shadow
 lda #VRAM_OBJ_TILES >> 13
 sta OBSEL
 stz cgwsel_shadow
 stz cgadsub_shadow
 stz coldata2_shadow
 stz coldata3_shadow
 A16
 stz bg3_hofs
 lda #$FFFF
 sta bg3_vofs
 jsl TextInit
 LPTR TextPal, ptr0
 lda #32
 sta t0
 lda #0
 jsl PaletteLoad
 stz pal_buf             ; black backdrop
 jsr GoLantern
 MATTR PAL_GOLD | FONT_CLEAR
 MPRINT MStrGameOver1, 4, 11
 MATTR PAL_GREY | FONT_CLEAR
 MPRINT MStrGameOver2, 2, 13
 MATTR PAL_WHITE
 lda #SONG_GAMEOVER
 jsl SpcPlaySong
 jsl FadeIn
 lda #120
-
 pha
 jsr GoFrame
 pla
 dec a
 bne -
 jsr TitleCheckSaves
 ; options: 0 Try Again (from this map's entrance), 1 Continue (a save), 2 To Title
 MATTR PAL_WHITE | FONT_CLEAR
 MPRINT MStrRetry, 12, 18
 lda m_tmp+10
 bne +
 MATTR PAL_GREY | FONT_CLEAR
+
 MPRINT MStrContinue, 12, 20
 MATTR PAL_WHITE | FONT_CLEAR
 MPRINT MStrTryAgain, 12, 22
 MATTR PAL_WHITE
 stz m_main
 stz m_mcur
 lda #PAL_WHITE | FONT_CLEAR
 sta m_curattr
@loop:
 lda #10
 sta t0
 lda m_main
 asl a
 clc
 adc #18
 sta t1
 jsr MnCursor
 jsr GoFrame
 lda pad_repeat
 bit #PAD_DOWN
 beq @up
 lda m_main
 inc a
 cmp #3
 bcc +
 lda #0
+
 jsr @skipdead_dn
 sta m_main
 jsr MnSfxCursor
 bra @loop
@up:
 lda pad_repeat
 bit #PAD_UP
 beq +
 lda m_main
 dec a
 bpl ++
 lda #2
++
 jsr @skipdead_up
 sta m_main
 jsr MnSfxCursor
 bra @loop
+
 lda pad_pressed
 bit #PAD_A | PAD_START
 beq @loop
 jsr MnSfxConfirm
 lda m_main
 bne +
 jmp GoRetry
+
 cmp #2
 bne +
 jml TitleScreen
+
 ; load a file
 jsr MnBegin
 lda #$14
 sta tm_shadow
 lda #1
 sta m_mode
 jsr MnFileScreen
 bcc +
 jml GameOver
+
 lda #SONG_NONE
 jsl SpcPlaySong
 jsl FadeOut
 lda save_x
 sta t0
 lda save_y
 sta t1
 lda save_dir
 sta t2
 lda save_map
 jml EnterFieldFresh

;  "Continue" is skipped when there is no save file.
@skipdead_dn:
 cmp #1
 bne +
 ldx m_tmp+10
 bne +
 lda #2
+
 rts
@skipdead_up:
 cmp #1
 bne +
 ldx m_tmp+10
 bne +
 lda #0
+
 rts

; Try Again: restore the game state saved when the current map was entered,
; heal the party and enter that map again.
GoRetry:
 .ai16
 phb
 ldx #CHECKPOINT & $FFFF
 ldy #save_start
 lda #save_end - save_start - 1
 mvn $7E, $00
 plb
 jsl PartyHealAll
 lda #SONG_NONE
 jsl SpcPlaySong
 jsl FadeOut
 lda save_x
 sta t0
 lda save_y
 sta t1
 lda save_dir
 sta t2
 lda save_map
 jml EnterFieldFresh

; Lantern sprite for the game-over screen (OBJ tiles 0-63, palette 0).
GoLantern:
 .ai16
 jsl OamClear
 LPTR LanternChr, ptr0
 ldx #0
-
 phx
 lda #128
 sta t0
 txa
 xba                     ; row * 256 words
 clc
 adc #VRAM_OBJ_TILES
 jsl VramUploadNow
 lda ptr0
 clc
 adc #128
 sta ptr0
 plx
 inx
 cpx #4
 bne -
 LPTR LanternPal, ptr0
 lda #32
 sta t0
 lda #128
 jsl PaletteLoad
 stz m_tmp+6
 rts

; One game-over frame: lantern sprites, ember flicker.
GoFrame:
 .ai16
 jsl OamClear
 lda #112
 sta t0
 lda #36
 sta t1
 lda #$3000
 sta t2
 lda #1
 jsl OamPut
 lda #128
 sta t0
 lda #$3002
 sta t2
 lda #1
 jsl OamPut
 lda #112
 sta t0
 lda #52
 sta t1
 lda #$3020
 sta t2
 lda #1
 jsl OamPut
 lda #128
 sta t0
 lda #$3022
 sta t2
 lda #1
 jsl OamPut
 ; ember: random dim flicker every 6 frames, fading out over time
 inc m_tmp+6
 lda m_tmp+6
 cmp #6
 bcc +
 stz m_tmp+6
 lda #4
 jsl RandRange
 asl a
 tax
 lda.l GoEmber,x
 sta pal_buf+256+16
 lda.l GoEmber+8,x
 sta pal_buf+256+18
 A8
 lda #1
 sta pal_dirty
 A16
+
 jsl WaitFrame
 rts
GoEmber:
 .dw $213E, $14D8, $10B4, $0C6E   ; bright core variants (E1)
 .dw $0C98, $0852, $082E, $040C   ; glow (E2)

MStrPress: .db "Press Start", 0
MStrNewGame: .db "New Game", 0
MStrContinue: .db "Continue", 0
MStrTryAgain: .db "To Title", 0
MStrRetry:    .db "Try Again", 0
MStrGameOver1: .db "The lantern gutters out.", 0
MStrGameOver2: .db "Somewhere, the tide forgets.", 0
