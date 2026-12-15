; ---------------------------------------------------------------------------
; Title screen, new game / continue, game over.
; ---------------------------------------------------------------------------
TITLE_TEXT_ROW = 19             ; "Press Start" canvas rows 19-20
TITLE_MENU_COL = 11             ; menu canvas: cols 11-20, rows 17-21 (items on rows 17, 19, 21)
TITLE_MENU_ROW = 17
TITLE_MENU_TILE = 168           ; VWF tiles 168-217 (the "Press Start" canvas, 168-199, is closed first)
TITLE_CRED_TILE = 0             ; VWF tiles 0-59: the credits (no fixed-font clear-copy text on the title)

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
 jsr TitlePressOpen      ; "Press Start" in the variable-width font
@press:
 jsr TitleFrame
 jsr TitlePressPulse
 lda pad_pressed
 and #PAD_START | PAD_A
 beq @press
 jsr TitlePressClose
 jsr MnSfxConfirm
 ; New Game / Continue
 jsr TitleCheckSaves     ; m_tmp+10 = 1 if any valid file
 stz m_main
 lda m_tmp+10
 beq @menu
 lda #1
 sta m_main              ; default to Continue when a save exists
@menu:
 jsr TitleMenuOpen
@mloop:
 jsr TitleFrame
 lda pad_repeat
 bit #PAD_DOWN
 beq @nd
-
 lda m_main
 inc a
 cmp #3
 bcc +
 lda #0
+
 sta m_main
 jsr TitleSkipContinue
 bcs -
 jsr MnSfxCursor
 jsr TitleMenuDraw
 bra @mloop
@nd:
 bit #PAD_UP
 beq @nu
-
 lda m_main
 dec a
 bpl +
 lda #2
+
 sta m_main
 jsr TitleSkipContinue
 bcs -
 jsr MnSfxCursor
 jsr TitleMenuDraw
 bra @mloop
@nu:
 lda pad_pressed
 bit #PAD_A | PAD_START
 beq @mloop
 lda m_main
 cmp #2
 bne +
 ; Options
 jsr MnSfxConfirm
 jsr MnBegin
 jsr MnOptions
 jsr TitleBack
 jmp @menu
+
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
 jsr TitleBack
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

; "Press Start": a clear-background VWF canvas (tiles 168+, clear of the
; FONT_CLEAR glyph copy the title menu uses), centred, pulsing via BG3 colour 1.
TITLE_PRESS_TILE = 168
TitlePressOpen:
 .ai16
 lda #1
 sta vwf_mode
 lda #TITLE_PRESS_TILE
 sta vwf_base
 lda #8
 sta t0
 lda #TITLE_TEXT_ROW
 sta t1
 lda #16
 sta t2
 lda #2
 sta t3
 lda #TEXT_ATTR
 jsl VwfOpen
 LPTR MStrPress, ptr0
 jsl VwfStrWidth
 eor #$FFFF
 sec
 adc #128                ; canvas width - text width
 lsr a
 sta vwf_x
 lda #4
 sta vwf_y
 jsl VwfPrintStr
 stz vwf_base
 stz vwf_mode
 rts

TitlePressPulse:
 .ai16
 lda m_tmp+8
 lsr a
 lsr a
 and #$001E
 tax
 lda.l TitlePulse,x
 sta pal_buf+2
 A8
 lda #1
 sta pal_dirty
 A16
 rts

TitlePressClose:
 .ai16
 lda #$7FFF
 sta pal_buf+2
 A8
 lda #1
 sta pal_dirty
 A16
 jmp TitleClearText

; grey -> warm white -> grey (BGR555)
TitlePulse:
 .dw $3DEF, $4631, $4E73, $56B5, $5EF7, $6739, $6F7B, $77BD
 .dw $7FFF, $77BD, $6F7B, $6739, $5EF7, $56B5, $4E73, $4631

TitleClearText:
 .ai16
 lda #8
 sta t0
 lda #TITLE_MENU_ROW
 sta t1
 lda #16
 sta t2
 lda #5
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
 stz bg3_alt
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
 jsr TitleScrimOn
 jmp TitleCredits

; HDMA ch5 + ch6: a dusk gradient over the lower screen (sea and rocks):
; ch5 subtracts a fixed grey that deepens line by line, ch6 adds the halve
; bit on the credit band (lines 188+), where the moon's reflection ran
; through the two credit lines (title pass for the UI re-review). BG3 text
; and the logo sprites stay out of the colour math.
TitleScrimOn:
 .ai16
 lda #TitleScrim & $FFFF
 sta $4352
 lda #TitleScrimMath & $FFFF
 sta $4362
 A8
 stz $4350               ; mode 0: one register
 stz $4360
 lda #<COLDATA
 sta $4351
 lda #<CGADSUB
 sta $4361
 lda #^TitleScrim
 sta $4354
 sta $4364
 lda hdmaen_shadow
 ora #$60
 sta hdmaen_shadow
 stz cgwsel_shadow       ; fixed colour, math everywhere
 lda #$A3                ; subtract: BG1, BG2, backdrop
 sta cgadsub_shadow
 A16
 rts

; COLDATA per band: 0 down to line 119, then deepening to the credit band
TitleScrim:
 .db 120, $E0
 .db 10, $E1, 10, $E2, 10, $E3, 10, $E4, 10, $E5, 10, $E6, 8, $E7
 .db 36, $E4
 .db 0
; CGADSUB: plain subtract, then subtract-and-halve from line 188
TitleScrimMath:
 .db 127, $A3
 .db 61, $A3
 .db 36, $E3
 .db 0

; The credits rule (DESIGN.md 6b): say plainly that the game is AI-made,
; credit Claude first and name the CC0 sample library. Two VWF lines 10 px
; apart at the bottom left (UI review r1 P1 #1: the fixed-font lines touched
; each other and "Continue").
TitleCredits:
 .ai16
 lda #1
 sta vwf_mode
 lda #TITLE_CRED_TILE
 sta vwf_base
 lda #1
 sta t0
 lda #24
 sta t1
 lda #20
 sta t2
 lda #3
 sta t3
 lda #PAL_GREY            ; light grey (palette 1): "Press Start" pulses palette 0
 jsl VwfOpen
 lda #2
 sta vwf_x0
 sta vwf_x
 lda #3
 sta vwf_y
 lda #10
 sta vwf_pitch
 LPTR MStrMade, ptr0
 jsl VwfPrintStr
 stz vwf_base
 stz vwf_mode
 rts

; Back from a menu screen (file screen, Options) to the title picture.
TitleBack:
 .ai16
 jsl Bg3Clear
 stz mv_on
 jsl OamClear
 jsl WaitFrame
 A8
 stz hdmaen_shadow
 lda #$09
 sta BGMODE
 lda #$17
 sta tm_shadow
 A16
 jsr TitleScrimOn
 jmp TitleCredits

; Carry set when m_main is Continue and there's no save to continue.
TitleSkipContinue:
 .ai16
 lda m_main
 cmp #1
 bne +
 lda m_tmp+10
 bne +
 sec
 rts
+
 clc
 rts

; Open the New Game / Continue / Options canvas and draw it.
TitleMenuOpen:
 .ai16
 jsr TitleClearText
 lda #1
 sta vwf_mode
 lda #TITLE_MENU_TILE
 sta vwf_base
 lda #TITLE_MENU_COL
 sta t0
 lda #TITLE_MENU_ROW
 sta t1
 lda #10
 sta t2
 lda #5
 sta t3
 lda #TEXT_ATTR
 jsl VwfOpen
 ; Continue greyed without a save (its own tile row)
 lda m_tmp+10
 bne +
 lda #TITLE_MENU_COL
 sta t0
 lda #TITLE_MENU_ROW
 sta t1
 lda #2
 ldx #PAL_GREY
 jsl VwfRowAttr
+
 stz vwf_base
 stz vwf_mode
 ; fall through
; Repaint the menu canvas: the three items, the cursor glyph before m_main.
TitleMenuDraw:
 .ai16
 lda #1
 sta vwf_mode
 lda #TITLE_MENU_TILE
 sta vwf_base
 lda #10
 sta vwf_w
 lda #5
 sta vwf_h
 jsl VwfClear
 lda #12
 sta vwf_x0
 sta vwf_x
 stz vwf_y
 lda #16
 sta vwf_pitch
 LPTR MStrTitleMenu, ptr0
 jsl VwfPrintStr
 lda #2
 sta vwf_x
 lda m_main
 asl a
 asl a
 asl a
 asl a
 sta vwf_y
 lda #$7F                ; the VWF cursor glyph
 jsl VwfPutChar
 stz vwf_base
 stz vwf_mode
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
 stz bg3_alt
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
 jsr GoText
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
 ; options: 0 Try Again (from this map's entrance), 1 Continue (a save), 2 To Title,
 ; in the VWF like the title menu (UI review r4 P1-2: they were the fixed 8x8 font)
 stz m_main
 jsr GoMenuOpen
@loop:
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
 jsr GoMenuDraw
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
 jsr GoMenuDraw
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
 cpx #6                  ; 32x48: six rows of four tiles
 bne -
 LPTR LanternPal, ptr0
 lda #32
 sta t0
 lda #128
 jsl PaletteLoad
 stz m_tmp+6
 rts

; The two game-over lines in the variable-width font, centred, over black
; (clear-background canvas at tiles 168+): gold, then grey.
GoText:
 .ai16
 lda #1
 sta vwf_mode
 lda #168
 sta vwf_base
 lda #4
 sta t0
 lda #11
 sta t1
 lda #24
 sta t2
 lda #3
 sta t3                  ; 72 tiles: 168-239 (VWF_MAX_TILES = 256)
 lda #TEXT_ATTR | $0800
 jsl VwfOpen
 lda #2
 ldx #TEXT_ATTR | $0400
 jsl VwfRowAttr
 LPTR MStrGameOver1, ptr0
 lda #0
 jsr @line
 LPTR MStrGameOver2, ptr0
 lda #16
 jsr @line
 stz vwf_base
 stz vwf_mode
 rts
@line:                   ; A = y; centre [ptr0] on the 192-px canvas
 sta vwf_y
 jsl VwfStrWidth
 eor #$FFFF
 sec
 adc #192
 lsr a
 sta vwf_x
 jsl VwfPrintStr
 rts

GO_MENU_COL = 11            ; game-over menu canvas: cols 11-20, rows 18-22, VWF tiles 100-149
                            ; (the dialogue range, unused here; field canvases stay under 256)
GO_MENU_ROW = 18
GO_MENU_TILE = 100
GoMenuOpen:
 .ai16
 lda #1
 sta vwf_mode
 lda #GO_MENU_TILE
 sta vwf_base
 lda #GO_MENU_COL
 sta t0
 lda #GO_MENU_ROW
 sta t1
 lda #10
 sta t2
 lda #5
 sta t3
 lda #TEXT_ATTR
 jsl VwfOpen
 lda m_tmp+10            ; Continue greyed without a save
 bne +
 lda #GO_MENU_COL
 sta t0
 lda #GO_MENU_ROW
 sta t1
 lda #2
 ldx #PAL_GREY
 jsl VwfRowAttr
+
 stz vwf_base
 stz vwf_mode
GoMenuDraw:
 .ai16
 lda #1
 sta vwf_mode
 lda #GO_MENU_TILE
 sta vwf_base
 lda #10
 sta vwf_w
 lda #5
 sta vwf_h
 jsl VwfClear
 lda #12
 sta vwf_x0
 sta vwf_x
 stz vwf_y
 lda #16
 sta vwf_pitch
 LPTR MStrGoMenu, ptr0
 jsl VwfPrintStr
 lda #2
 sta vwf_x
 lda m_main
 asl a
 asl a
 asl a
 asl a
 sta vwf_y
 lda #$7F
 jsl VwfPutChar
 stz vwf_base
 stz vwf_mode
 rts

; One game-over frame: lantern sprites, ember flicker.
GoFrame:
 .ai16
 jsl OamClear
 lda #112
 sta t0
 lda #28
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
 lda #44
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
 lda #112
 sta t0
 lda #60
 sta t1
 lda #$3040
 sta t2
 lda #1
 jsl OamPut
 lda #128
 sta t0
 lda #$3042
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
 jsl RandRangeFx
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
; two lines fit under the menu (rows 22/24): who made it and that it is AI-made,
; then the one outside asset, the CC0 instrument recordings, by library
; (DESIGN.md 6b; audio review r3: the credit SOURCES.md promised was missing)
MStrMade: .db "AI-made by Claude (Anthropic)", $0A, "Instruments: VSCO 2 CE (CC0)", 0
MStrTitleMenu: .db "New Game", $0A, "Continue", $0A, "Options", 0
MStrNewGame: .db "New Game", 0
MStrContinue: .db "Continue", 0
MStrTryAgain: .db "To Title", 0
MStrRetry:    .db "Try Again", 0
MStrGoMenu:   .db "Try Again", $0A, "Continue", $0A, "To Title", 0
MStrGameOver1: .db "The lantern gutters out.", 0
MStrGameOver2: .db "Somewhere, the tide forgets.", 0
