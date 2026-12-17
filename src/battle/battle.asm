; ---------------------------------------------------------------------------
; Battle system: entry, setup, round loop, victory / defeat, write-back.
; Bank $82. Internal routines use jsr and assume AI16 unless noted.
; ---------------------------------------------------------------------------

; Load a 24-bit label into a 4-byte direct page pointer.

; StartBattle: A = formation id (bit 15 'canlose', bit 14 a scripted story fight: Run refused, BF_NOFLEE).
; Returns A = result (0 won, 1 lost, 2 fled).
StartBattle:
 php
 AI16
 stz a_buf               ; a buffered A press (PlayerControl) is spent
 pha
 and #$3FFF
 sta bt_form
 jsl HwPause             ; the field's glow / swell / letterbox channels off (hwfx.asm)
 jsr BtTransition
 lda #1
 sta bt_on               ; the NMI leaves ch1/ch2's bank to the battle (world-map fights)
 jsr BtInit
 lda #0
 sta.l BDP_ED            ; the preloaded pictures are spent (LzrUpload loads field tilesets too)
 sta.l BDP_ST
 jsl FxInit
 lda 1,s
 and #$4000              ; a story fight: Run is refused like a boss's (BtCmdRun, BtActRun)
 beq +
 lda bt_bflags
 ora #BFL_NOFLEE
 sta bt_bflags
+
 pla
 and #$8000
 sta bt_canlose          ; (battle RAM was cleared by BtInit)
 ; Let the setup's uploads and the new HDMA channels settle while the screen
 ; is still black, then upload the palette again: the first frames after
 ; BtInit carry a long NMI (OAM, BG3 map, the DMA queue), and a channel the
 ; NMI enables late starts mid-frame from stale table pointers and scribbles
 ; CGADD/CGDATA (Ch5 review r1: blue dots and green lines on fort backdrops
 ; with a party of four). A clean palette upload after that repairs CGRAM.
 jsl WaitFrame
 jsl WaitFrame
 A8
 lda #1
 sta pal_dirty
 jsl WaitFrame           ; (the clean palette goes up before the picture shows)
 ; quick fade in (15 frames, a brightness step every frame: the shared FadeIn takes 32 at 30 fps, which read
 ; as a long black gap after the entry wipe, FX review r3; 8 frames of 2 steps read abrupt, Ch8 art r32 2/3)
 ; Ch8 art r38 (~16 black frames after the boss tear, 3/3, 6th round): from brightness 4 (1-3 read as black),
 ; and the song's upload waits until the picture is up
 ; Ch8 art r38b (drawn after the fade, the status text popped in after its window, 3/3; drawn before it, its
 ; ~5 frames of VWF rendering were 5 more black frames): the NMI steps the fade (BT_AFADE, every vblank, lag
 ; frames too) while the rows render, so the text comes up partway through the fade-in
 lda #4
 sta inidisp_shadow
 lda #1
 sta.l BT_AFADE
 A16
 jsr BtStatusReset       ; the status canvas starts blank: draw every row
 jsr BtDrawStatus
-
 jsl WaitFrame
 lda.l BT_AFADE
 and #$00FF
 bne -
 A8
 lda #$0F
 sta inidisp_shadow
 A16
 lda.l BT_SONG
 jsl SpcPlaySong
 jsr BtLoop
 lda spc_song            ; the fanfare fades with the picture, not over 16 more black frames after it
 beq +                   ; (BattleExitToField; FX review r11 P1-4: ~48 f of black to the field)
 lda #$00FE
 jsl SpcFade
+
 jsl FadeOut
 jsl FxOff
 jsr BdOff
 jsr EmOff
 stz m7_on
 stz bt_on               ; (before the game over jump too)
 jsr BtWriteBack
 ; defeat without 'canlose': straight to the game over screen
 lda bt_result
 cmp #1
 bne +
 lda bt_canlose
 bne +
 jml GameOver
+
 lda #0
 sta cursor_on
 lda world_on
 beq +
 jsl WorldReenter        ; a fight on the world map (field/world.asm)
 bra ++
+
 jsl BattleExitToField
++
 lda bt_result
 plp
 rtl

; Field -> battle: FxEntry's wipe, or (world map, dark and night maps) BtShutter's bands.
BtTransition:
 .ai16
 lda #SFX_ENCOUNTER
 phx
 ldx #1
 jsl SpcSfx
 plx
 jsl BdPreStart          ; the backdrop unpacks under the wipe (BdPreStep, bt_backdrop.asm)
 ; a lantern iris (random fights) or a tearing burn-out (bosses): bt_fx.asm
 lda bt_form
 asl a
 asl a
 asl a
 asl a
 tax
 lda.l FormationTable+1,x
 and #$0001
 jsl FxEntry
 bcs +
 rts
+
 jmp BtShutter

; World map, dark and night maps (the lantern or the night light owns the windows and colour math): a shutter.
; HDMA ch7 writes INIDISP per line (HwPause has freed it): two black bars start together at the top and bottom
; edges and close evenly, easing in and out (ShutE), to meet at the screen's middle in 16 frames,
; each with a 3-line graded edge (brightness 3, 7, 11) so it reads as a shutter, not a cut. Map and sprites stay
; whole until covered; covered lines are brightness 0, never forced blank.
; History: the mosaic swell read as corrupted graphics (cutscene review r28, 3/3: sprites dropped out, the
; cobbles smeared); 14 thin cascading bands read as scanline noise; bars meeting at the leader's row (or half
; way to it) moved at different speeds, the bottom one visibly first, and met off centre: read as a glitch
; (cutscene review r29, 3/3).
SHUT_A = $8C00                    ; two tables in bank $7E (hwfx's ch7 tables, idle after HwPause)
SHUT_B = $8C80
SHUT_F0 = $7E8CF0                ; frame_count when the shutter began
ShutE:                            ; closed fraction per frame (x/256): eases in and out, then shut
 .db 0, 3, 11, 24, 40, 59, 81, 104, 128, 151, 174, 196, 215, 231, 244, 252, 255   ; smoothstep: f*f's last steps
                                  ; jumped half-open to a sliver (FX review r18 A/B)
BtShutter:
 .ai16
 lda #1
 sta light_hold           ; WaitFrame skips the lantern, beam and water builds: the fort yard's beam took ~200
                          ; lines a frame, so the shutter stepped at 30 fps and the preload got no time
 A8
 stz $4370                        ; mode 0: one byte a line, written at each entry
 stz $4371                        ; B = $00: INIDISP
 lda #$7E
 sta $4374
 stz mosaic_shadow
 A16
 lda frame_count
 sta.l SHUT_F0
 ldx #0
@f:
 lda frame_count          ; the step follows the clock, not the loop: where the field's own tables take most of
 sec                      ; the frame (the fort yard's beam) a step costs 2 frames, and the close still takes 16
 sbc.l SHUT_F0
 cmp #16
 bcc +
 lda #16
+
 tax
 phx
 lda.l ShutE,x
 and #$00FF
 sta t5                           ; closed x/256
 lda inidisp_shadow
 and #$000F
 sta t6                           ; lit lines keep the map's brightness
 txa
 and #1
 beq +
 lda #SHUT_B
 bra ++
+
 lda #SHUT_A
++
 sta t7
 tax
 A8
 lda #112
 sta $4202
 lda t5
 sta $4203
 A16
 nop
 nop
 nop
 nop
 lda $4216
 xba
 and #$00FF
 sta t3                           ; each bar: 112 * e / 256 lines
 lda t5
 cmp #255
 bcc +
 lda #112                         ; the last frame: shut
 sta t3
+
 lda #224
 sec
 sbc t3
 sec
 sbc t3
 sta t2                           ; lit between them
 lda t3                           ; the top bar
 ldy #0
 jsr @emit
 jsr @edge                        ; its edge (3, 7, 11), when there is room
 lda t2
 ldy t6
 jsr @emit
 lda t4                           ; the bottom bar's edge (11, 7, 3), with the top one
 beq +
 A8
 lda #1
 sta.l $7E0000,x
 lda #11
 sta.l $7E0001,x
 lda #1
 sta.l $7E0002,x
 lda #7
 sta.l $7E0003,x
 lda #1
 sta.l $7E0004,x
 lda #3
 sta.l $7E0005,x
 A16
 txa
 clc
 adc #6
 tax
+
 lda t3
 ldy #0
 jsr @emit
 A8
 lda #0
 sta.l $7E0000,x                  ; end
 lda t7
 sta $4372                        ; read at the next frame's start
 lda t7+1
 sta $4373
 lda hdmaen_shadow
 ora #$80
 sta hdmaen_shadow
 A16
 lda #0
 jsl BdPreStep                    ; the backdrop unpacks in the frame's spare time
 jsl WaitFrame
 plx
 cpx #16
 beq +
 jmp @f
+
 A8
 lda hdmaen_shadow                ; ch7 off with the forced blank (its lit entries would lift it)
 and #$7F
 sta hdmaen_shadow
 lda #$80
 sta inidisp_shadow
 A16
 jsl WaitFrame
 stz light_hold
 rts
; the top bar's graded edge: 3 lines (3, 7, 11) taken from the lit band (t2 -= 6 for both edges)
@edge:
 stz t4
 lda t3
 beq +
 lda t2
 cmp #12
 bcc +
 sec
 sbc #6
 sta t2
 inc t4
 A8
 lda #1
 sta.l $7E0000,x
 lda #3
 sta.l $7E0001,x
 lda #1
 sta.l $7E0002,x
 lda #7
 sta.l $7E0003,x
 lda #1
 sta.l $7E0004,x
 lda #11
 sta.l $7E0005,x
 A16
 txa
 clc
 adc #6
 tax
+
 rts
@emit:                            ; A = lines (0 = none, runs of 127 at most), Y = INIDISP value
 cmp #128
 bcc +
 pha
 lda #127
 jsr @emit
 pla
 sec
 sbc #127
 bra @emit
+
 cmp #0
 beq +
 A8
 sta.l $7E0000,x
 inx
 tya
 sta.l $7E0000,x
 inx
 A16
+
 rts

; ---------------------------------------------------------------------------
; setup (screen is off)
; ---------------------------------------------------------------------------
BtInit:
 .ai16
 stz m7_on
 lda #0                  ; no pre-rolled misses (FX RAM is not cleared below)
 sta.l BT_MISSM
 ldx #BTM_END - BTM_CMD - 2  ; each member's command memory starts empty (bt_menu.asm BTM_*)
-
 sta.l BTM_CMD,x
 dex
 dex
 bpl -
 ; clear battle RAM (keeping the formation number)
 lda bt_form
 pha
 ldx #b_flags
-
 stz $0000,x
 inx
 inx
 cpx #bt_ram_end
 bcc -
 pla
 sta bt_form
 A8
 lda #$80
 sta INIDISP
 sta inidisp_shadow
 lda #$10
 sta hdmaen_shadow       ; window gradient on
 A16
 jsl WinGradSetupL       ; and its table pointers again: an emulator state saved by an older
 A8                      ; build keeps stale ones (bank $80 shifts), which scribbles CGRAM
 lda #$09
 sta BGMODE
 ; the field's VRAM layout and sprite sizes: a fight from the Mode 7 world map
 ; would otherwise keep its 16x16/32x32 sprites (party garbled) and M7SEL
 lda #VRAM_OBJ_TILES >> 13      ; 8x8 / 16x16 sprites
 sta OBSEL
 lda #(VRAM_BG12_TILES >> 12) | ((VRAM_BG12_TILES >> 12) << 4)
 sta BG12NBA
 lda #VRAM_BG3_TILES >> 12
 sta BG34NBA
 lda #(VRAM_BG3_MAP >> 8) & $FC
 sta BG3SC
 stz M7SEL
 stz mosaic_shadow
 lda #(VRAM_BG1_MAP >> 8) & $FC          ; 32x32
 sta BG1SC
 lda #(VRAM_BG2_MAP >> 8) & $FC
 sta BG2SC
 lda #(VRAM_BG3_MAP_BT >> 8) & $FC
 sta BG3SC               ; BG3 map moves up: tiles 384-511 hold the status canvas
 lda #1
 sta bg3_alt
 lda #$17
 sta tm_shadow
 stz ts_shadow
 stz cgwsel_shadow
 stz cgadsub_shadow
 ; no windows from the field (the yard searchlight leaves WOBJSEL = colour
 ; window 1 and WH0/WH1 at its last line; the lantern leaves W12SEL)
 stz W12SEL
 stz W34SEL
 stz WOBJSEL
 stz WBGLOG
 stz WOBJLOG
 stz tmw_shadow
 stz TSW
 stz WH0
 lda #$FF
 sta WH1                 ; window 1 = the whole line, harmless if anything enables it
 stz WH2
 sta WH3
 stz MOSAIC
 stz SETINI
 stz coldata2_shadow
 stz coldata3_shadow
 lda #$E0
 sta coldata_shadow
 A16
 stz bg1_hofs
 stz bg2_hofs
 stz bg3_hofs
 lda #$FFFF
 sta bg1_vofs
 sta bg2_vofs
 sta bg3_vofs
 ; clear BG1 shadow map
 ldx #0
 lda #0
-
 sta.l BT_BG1MAP,x
 inx
 inx
 cpx #2048
 bne -
 lda #VRAM_BG2_MAP
 ldx #2048
 jsr BtVramClear
 lda #VRAM_BG12_TILES
 ldx #32
 jsr BtVramClear
 jsr BtLoadBackdrop
 jsr BtLoadEnemies
 jsr BtUploadBg1
 jsr BtLoadParty
 jsr BtLoadObj
 jsl OamClear
 jsl Bg3Clear
 lda #$FFFF
 sta bt_active
 jsr BtStatusShell       ; the empty status window; its rows are drawn in StartBattle (Ch8 art r38: 5 black
                         ; frames of VWF text before the picture came up)
 jsr BtHideCommandBox    ; the empty command window from the start (no hole beside the status)
 jsr BtM7Init            ; the Argus: Mode 7 (formation flag 2)
 jsr EmOn                ; enemy motion (not in Mode 7)
 ; every hero's first frame into VRAM now (screen off): BtDrawMember uploads one
 ; hero a frame, so the others showed only their shadows for the first frames
 ; after the fade-in (FX review r4)
 lda #NB_PARTY
-
 pha
 jsr BtDrawSprites
 jsl FlushQueueNow
 pla
 dec a
 bne -
 ; music: the formation's own song, else boss/battle by the boss flag
 lda bt_form
 asl a
 asl a
 asl a
 asl a
 tax
 lda.l FormationTable+2,x
 and #$00FF
 bne ++
 lda bt_bflags
 and #$0001
 beq +
 lda #SONG_BOSS
 bra ++
+
 jsr BtEasyFight          ; the party far over the foes: the light Skirmish theme says so (playtest p04)
 bcc +
 lda #SONG_SKIRMISH
 bra ++
+
 lda #F_CH5_END          ; from Chapter 6 on, the late random-battle theme (audio r4 P2-5)
 jsl TestFlag
 beq +
 lda #SONG_BATTLE2
 bra ++
+
 lda #SONG_BATTLE
++
 sta.l BT_SONG           ; started after the fade-in (StartBattle): the upload took 3 black frames (Ch8 art r38)
 rts

; Carry set for a random fight the party clearly outlevels: average party level >= average foe level + EASY_LV,
; not a story fight (Run refused). Foe levels are in b_luck (BtSetupEnemy).
EASY_LV = 6
BtEasyFight:
 .ai16
 lda bt_bflags
 and #BFL_NOFLEE
 bne @no
 stz t0                   ; foe level sum, count
 stz t1
 ldx #SLOT_ENEMY*2
-
 lda b_flags,x
 and #BF_PRESENT
 beq +
 lda b_luck,x
 clc
 adc t0
 sta t0
 inc t1
+
 inx
 inx
 cpx #NB*2
 bne -
 lda t1
 beq @no
 jsl Div16                ; t0 = average foe level
 lda t0
 clc
 adc #EASY_LV
 sta t4
 stz t2                   ; party level sum, count
 stz t3
 ldx #0
-
 lda b_flags,x
 and #BF_PRESENT
 beq +
 phx
 lda b_id,x
 jsl CharOffset
 lda chars+CHR_LEVEL,x
 and #$00FF
 plx
 clc
 adc t2
 sta t2
 inc t3
+
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 lda t3
 beq @no
 lda t2
 sta t0
 lda t3
 sta t1
 jsl Div16
 lda t0
 cmp t4
 bcc @no
 sec
 rts
@no:
 clc
 rts

; Clear X bytes of VRAM at word address A (screen off), using a fixed-source DMA.
; BtVramFillFF: same, but fills with $FF (the VWF canvas's blank: window colour 3).
BtVramFillFF:
 .ai16
 sta VMADDL
 stx DAS0L
 A8
 lda #$80
 sta VMAIN
 lda #$09
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 A16
 lda #VwfFillFF & $FFFF
 sta A1T0L
 A8
 lda #^VwfFillFF
 sta A1B0
 lda #$01
 sta MDMAEN
 A16
 rts

BtVramClear:
 .ai16
 sta VMADDL
 stx DAS0L
 A8
 lda #$80
 sta VMAIN
 lda #$09                ; fixed source, 2 registers
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 A16
 lda #ZeroByte & $FFFF
 sta A1T0L
 A8
 lda #^ZeroByte
 sta A1B0
 lda #$01
 sta MDMAEN
 A16
 rts

; Enemies from the formation into slots 3-6, pictures into VRAM / BG1 shadow.
BtLoadEnemies:
 .ai16
 lda bt_form
 asl a
 asl a
 asl a
 asl a
 tax                     ; formation record
 lda.l FormationTable+1,x
 and #$00FF
 sta bt_bflags
 lda.l FormationTable+3,x
 and #$00FF
 sta bt_rule
 lda.l FormationTable,x
 and #$00FF
 sta bt_temp             ; count
 lda #BT_ENEMY_TILE0
 sta bt_temp+2           ; next free VRAM tile
 stz bt_temp+4           ; k*2
@enemy:
 lda bt_temp+4
 lsr a
 cmp bt_temp
 bcc +
 rts
+
 ; record entry: 4 + k*3
 sta t0
 asl a
 clc
 adc t0
 clc
 adc #4
 sta t0
 lda bt_form
 asl a
 asl a
 asl a
 asl a
 clc
 adc t0
 tax
 lda.l FormationTable,x
 and #$00FF
 pha                     ; enemy id
 lda.l FormationTable+1,x
 and #$00FF
 pha                     ; x
 lda.l FormationTable+2,x
 and #$00FF
 pha                     ; y
 lda bt_temp+4
 clc
 adc #SLOT_ENEMY*2
 tay                     ; Y = slot*2
 pla
 sta b_ty,y
 pla
 sta b_tx,y
 pla
 sta b_id,y
 tyx
 jsr BtSetupEnemy
 jsr BtPlaceEnemyGfx
 jsr BtPlacePoses
 lda bt_temp+4
 inc a
 inc a
 sta bt_temp+4
 bra @enemy

; X = slot*2, b_id set: copy stats from EnemyTable.
BtSetupEnemy:
 .ai16
 phx
 lda b_id,x
 asl a
 asl a
 asl a
 asl a
 asl a                   ; *32
 tay
 tyx
 lda.l EnemyTable+EN_HP,x
 pha
 lda.l EnemyTable+EN_ATK,x
 pha
 lda.l EnemyTable+EN_DEF,x
 pha
 lda.l EnemyTable+EN_MAG,x
 pha
 lda.l EnemyTable+EN_RES,x
 pha
 lda.l EnemyTable+EN_AGI,x
 pha
 lda.l EnemyTable+EN_XP,x
 pha
 lda.l EnemyTable+EN_GOLD,x
 pha
 lda.l EnemyTable+EN_DROP,x
 pha
 lda.l EnemyTable+EN_WEAK,x
 pha
 lda.l EnemyTable+EN_GFX,x
 pha
 lda.l EnemyTable+EN_AI,x
 pha
 lda.l EnemyTable+EN_AI2,x
 pha
 lda.l EnemyTable+EN_LEVEL,x
 sta t1
 lda 27,s                ; restore slot*2 (13 words pushed = 26 bytes)
 tax
 lda t1
 and #$00FF
 sta b_luck,x
 pla
 sta b_ai2,x
 pla
 sta b_ai,x
 pla                     ; gfx (lo) flags (hi)
 pha
 and #$00FF
 sta b_gfx,x
 pla
 xba
 and #$00FF
 sta t0                  ; enemy flags: 1 boss 2 undead 4 beast
 lda #BF_PRESENT | BF_ALIVE | BF_ENEMY
 sta b_flags,x
 lda t0
 and #$0001
 beq +
 lda b_flags,x
 ora #BF_BOSS
 sta b_flags,x
+
 lda t0
 and #$0002
 beq +
 lda b_flags,x
 ora #BF_UNDEAD
 sta b_flags,x
+
 lda t0
 and #$0004
 beq +
 lda b_flags,x
 ora #BF_BEAST
 sta b_flags,x
+
 lda t0
 and #$0008
 beq +
 lda b_flags,x
 ora #BF_BLADE
 sta b_flags,x
+
 pla                     ; weak (lo) resist (hi)
 pha
 and #$00FF
 sta b_weak,x
 pla
 xba
 and #$00FF
 sta b_resist,x
 pla
 sta b_drop,x
 pla
 sta b_gold,x
 pla
 sta b_xp,x
 pla
 sta b_agi,x
 pla
 sta b_res,x
 pla
 sta b_mag,x
 pla
 sta b_def,x
 pla
 sta b_atk,x
 pla
 sta b_hp,x
 sta b_mhp,x
 stz b_status,x
 stz b_buff,x
 plx
 rts

; X = slot*2: upload the enemy's picture (shared if already loaded) and
; write it into the BG1 shadow map with palette (slot-2).
; party slot positions: centre x and feet y. r6 (Dec 15): one staggered line,
; x 160/186/212/238 left to right = Mira, Pell, Osk, Tamsin (r7: 26 px apart), with the back pair
; (Mira, Osk) at feet 134/138 and the front pair (Pell, Tamsin) at 150/152 (the
; last on the status window's top edge, bt_draw BTS_WROW). Why: the old two
; columns (182/228, feet 106-152) put feet on heads, and the top row hid behind
; the Arts/Item list (rows 1-11, to y 96) and the victory panel (to y 88).
; Every hero now stands with its head below y 95 and its feet on the floor of
; all 32 backdrops (tools/art/party_backdrop_check.py; FEET= / POSX= to try).
; Mira's weapon tip rests at x 136 and her 13 px step forward reaches x 123;
; datac.PARTY_ZONE (enemy packing) must match these frames.
PartyPosX:
 .dw 160, 212, 186, 238
PartyPosFeet:
 .dw 134, 138, 150, 152     ; feet rows (slot order Mira, Osk, Pell, Tamsin)

BtPlaceEnemyGfx:
 .ai16
 phx
 ; reuse tiles from an earlier slot with the same picture
 ldy #SLOT_ENEMY*2
-
 sty t0
 cpx t0
 beq @new
 lda b_gfx,y
 cmp b_gfx,x
 bne +
 lda b_tile,y
 sta b_tile,x
 bra @have
+
 iny
 iny
 bra -
@new:
 lda bt_temp+2
 sta b_tile,x
@have:
 ; gfx table entry (16 bytes) in bank $91
 lda b_gfx,x
 asl a
 asl a
 asl a
 asl a
 tay
 tyx
 lda.l EnemyGfxTable+5,x
 and #$00FF
 sta t4                  ; w
 lda.l EnemyGfxTable+6,x
 and #$00FF
 sta t5                  ; h
 lda.l EnemyGfxTable+13,x
 and #$00FF
 pha
 lda 3,s
 tax
 pla
 sta b_fly,x
 phx                     ; bytes 14-15: a swinging part (pivot line from the top, shear k; 0 = none)
 tyx
 lda.l EnemyGfxTable+14,x
 plx
 sta b_pend,x
 lda t4
 sta b_w,x
 lda t5
 sta b_h,x
 ; upload tiles if new
 lda b_tile,x
 cmp bt_temp+2
 bne @noupload
 tyx
 lda.l EnemyGfxTable,x
 sta ptr0
 lda.l EnemyGfxTable+2,x
 and #$00FF
 sta ptr0+2
 lda.l EnemyGfxTable+3,x
 sta t0
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a                   ; tiles
 clc
 adc bt_temp+2
 sta bt_temp+6
 lda bt_temp+2
 asl a
 asl a
 asl a
 asl a                   ; *16 words
 clc
 adc #VRAM_BG12_TILES
 phy
 jsl LzrUpload           ; tiles are LZR chunks (enemy_gfx.py, tools/lzr.py); t0-t7 clobbered
 ply
 lda bt_temp+6
 sta bt_temp+2
@noupload:
 ; palette into BG palette (slot-2) = 1..4
 tyx
 lda.l EnemyGfxTable+7,x
 sta ptr0
 lda.l EnemyGfxTable+9,x
 and #$00FF
 sta ptr0+2
 lda.l EnemyGfxTable+10,x
 sta ptr1
 lda.l EnemyGfxTable+12,x
 and #$00FF
 sta ptr1+2
 lda 1,s
 tax
 txa
 lsr a
 sec
 sbc #SLOT_ENEMY-1
 sta t6                  ; palette number 1-4
 asl a
 asl a
 asl a
 asl a
 pha
 lda #32
 sta t0
 pla
 jsl PaletteLoad
 ; screen position for effects
 lda 1,s
 tax
 lda b_w,x
 asl a
 asl a                   ; w*8/2
 sta t0
 lda b_tx,x
 asl a
 asl a
 asl a
 clc
 adc t0
 sta b_x,x
 lda b_ty,x
 asl a
 asl a
 asl a
 sta b_y,x
 ; tilemap: for row r, col c: shadow[(ty+r)*32 + tx+c] = entry
 lda t6
 xba
 asl a
 asl a                   ; palette << 10
 ora b_tile,x
 ora #$2000              ; priority: in front of the ground shadows (OBJ 2)
 sta t7                  ; base entry
 lda b_ty,x
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc b_tx,x
 asl a
 sta t3                  ; shadow offset of row start
 ldy #0                  ; map index (bytes)
 lda b_w,x
 sta t4                  ; w again (LzrUpload clobbered t4)
 lda b_h,x
 sta t5
@row:
 ldx t3
 lda t4
 sta t2
@col:
 lda [ptr1],y
 cmp #$FFFF
 beq +
 clc
 adc t7
 sta.l BT_BG1MAP,x
+
 iny
 iny
 inx
 inx
 dec t2
 bne @col
 lda t3
 clc
 adc #64
 sta t3
 dec t5
 bne @row
 plx
 rts

;
; Attack poses (sprite review r7 P1-2, painted.POSES): a picture with an EnemyPoseTable row also loads its
; wind-up and thrust pictures' tiles after its own (screen off). They share its box, so a pose is a swap of
; the enemy's cells in the BG1 map (BtEnemyPose), uploaded in the next vblank.
;
; X = slot*2 (after BtPlaceEnemyGfx). Keeps X.
BtPlacePoses:
 .ai16
 lda #0
 sta.l BT_POSE1,x
 sta.l BT_POSE2,x
 lda b_gfx,x
 asl a
 tay
 phx
 tyx
 lda.l EnemyPoseTable,x
 plx
 and #$00FF
 bne +
 rts
+
 ; a slot earlier in this formation with the same picture already loaded them
 ldy #SLOT_ENEMY*2
-
 sty t0
 cpx t0
 beq @load
 lda b_gfx,y
 cmp b_gfx,x
 bne @nx
 phx
 tyx
 lda.l BT_POSE1,x
 pha
 lda.l BT_POSE2,x
 plx
 sta.l BT_POSE2,x
 pla
 sta.l BT_POSE1,x
 rts
@nx:
 iny
 iny
 bra -
@load:
 phx
 lda b_gfx,x
 asl a
 tax
 lda.l EnemyPoseTable,x  ; wind id (lo), thrust id (hi)
 pha
 and #$00FF
 jsr @one
 lda 3,s
 tax
 lda b_tile,x            ; a pose's map counts from the base picture's first tile (it reuses the base's
 sta.l BT_POSE1,x        ; tiles and loads only its new ones, right after: enemy_gfx, sprite review r8)
 pla
 xba
 and #$00FF
 jsr @one
 plx
 lda b_tile,x
 sta.l BT_POSE2,x
 rts
; A = picture id: LZR-upload its tiles at bt_temp+2, advance it; A = the first tile
@one:
 asl a
 asl a
 asl a
 asl a
 tax
 lda.l EnemyGfxTable,x
 sta ptr0
 lda.l EnemyGfxTable+2,x
 and #$00FF
 sta ptr0+2
 lda.l EnemyGfxTable+3,x
 sta t0
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 clc
 adc bt_temp+2
 pha                     ; next free tile after it
 lda bt_temp+2
 asl a
 asl a
 asl a
 asl a
 clc
 adc #VRAM_BG12_TILES
 jsl LzrUpload
 lda bt_temp+2
 tax
 pla
 sta bt_temp+2
 txa
 rts

; Show pose A (0 idle, 1 wind-up, 2 thrust) of enemy X: rewrite its cells of the BG1 shadow from that
; picture's map and queue the upload. Does nothing for a picture without poses. Keeps X and Y.
BtEnemyPose:
 .ai16
 phy
 phx
 sta t1
 lda.l BT_POSE1,x
 bne +
 plx
 ply
 rts
+
 ; Ch8 art r37 (a wink, an off-centre mouth: frames with half the old pose and half the new): the rewrite
 ; starts just after a vblank, so no queued BG1 map upload can catch the shadow half rewritten
 lda t1
 pha
 jsl WaitFrame
 pla
 sta t1
 lda 1,s
 tax
 lda b_gfx,x
 sta t2                  ; picture id
 lda b_tile,x
 sta t3                  ; its first tile
 lda t1
 beq @have
 lda b_gfx,x
 asl a
 tay
 lda t1
 cmp #1
 bne @thrust
 lda.l BT_POSE1,x
 sta t3
 tyx
 lda.l EnemyPoseTable,x
 bra @id
@thrust:
 lda.l BT_POSE2,x
 sta t3
 tyx
 lda.l EnemyPoseTable,x
 xba
@id:
 and #$00FF
 sta t2
 lda 1,s
 tax
@have:
 ; palette (slot - SLOT_ENEMY + 1) << 10 | tile | priority
 txa
 lsr a
 sec
 sbc #SLOT_ENEMY-1
 xba
 asl a
 asl a
 ora t3
 ora #$2000
 sta t7
 lda t2
 asl a
 asl a
 asl a
 asl a
 tay
 phx
 tyx
 lda.l EnemyGfxTable+10,x
 sta ptr1
 lda.l EnemyGfxTable+12,x
 and #$00FF
 sta ptr1+2
 plx
 lda b_ty,x
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc b_tx,x
 asl a
 sta t3                  ; shadow offset of the box's top row
 lda b_w,x
 sta t4
 lda b_h,x
 sta t5
 ldy #0
@row:
 ldx t3
 lda t4
 sta t2
@col:
 lda [ptr1],y
 cmp #$FFFF
 bne +
 lda.l BT_BG1MAP,x       ; an empty cell of this pose: clear it if this enemy filled it (palette bits),
 eor t7                  ; keep a neighbour's
 and #$1C00
 bne ++
 lda #0
 sta.l BT_BG1MAP,x
 bra ++
+
 clc
 adc t7
 sta.l BT_BG1MAP,x
++
 iny
 iny
 inx
 inx
 dec t2
 bne @col
 lda t3
 clc
 adc #64
 sta t3
 dec t5
 bne @row
 jsr BtQueueBg1
 plx
 ply
 rts

; The first map row a step of enemy X can touch: ty - 3 (0 at the top). Keeps X.
BtStepRow0:
 lda b_ty,x
 sec
 sbc #3
 bpl +
 lda #0
+
 rts

; Enemy X's picture drawn A tiles (signed) right of its place (BtEnemyTileLunge, battle FX review r13): its
; cells leave the map (by its palette bits), every other present enemy is redrawn at home, then X's idle picture
; at the offset, in front; the map goes up in the next vblank. BT_TLDT = A. Keeps X.
BtEnemyCells:
 .ai16
 phy
 phx
 pha
 sec
 sbc.l BT_TLDT
 asl a
 asl a
 asl a
 clc
 adc b_x,x               ; its screen x moves too: the ground shadow and effect origins follow it
 sta b_x,x
 pla
 sta.l BT_TLDT
 lda.l BT_TLDYN           ; and down by BT_TLDYN rows (FX review r16 P1-1: a step forward-and-down clears the
 sec                      ; neighbour's rows, so it gets its reach back); b_y follows
 sbc.l BT_TLDY
 asl a
 asl a
 asl a
 clc
 adc b_y,x
 sta b_y,x
 lda.l BT_TLDYN
 sta.l BT_TLDY
 ; X's rows: clear its cells across the whole row width (its h rows and the 3 above and below a step may reach)
 jsr BtStepRow0
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 tay                     ; shadow offset of the first row
 lda b_h,x
 clc
 adc #7
 asl a
 asl a
 asl a
 asl a
 asl a
 sta t0                  ; cells to look at ((h + 7) rows of 32: a step reaches 3 rows up or down)
 txa
 lsr a
 sec
 sbc #SLOT_ENEMY-1
 xba
 asl a
 asl a
 sta t1                  ; X's palette bits
 tyx
-
 lda.l BT_BG1MAP,x
 beq +
 and #$1C00
 cmp t1
 bne +
 lda #0
 sta.l BT_BG1MAP,x
+
 inx
 inx
 dec t0
 bne -
 ; the others at home
 stz ptr2                 ; @draw mode 0: write every cell
 stz ptr3                 ; ... no row offset
 ldx #SLOT_ENEMY*2
-
 txa
 cmp 1,s
 beq +
 lda b_flags,x
 and #BF_ALIVE
 beq +
 lda b_flags,x
 and #BF_GONE
 bne +
 lda #0
 jsr @draw
+
 inx
 inx
 cpx #NB*2
 bne -
 ; X at its offset, behind the neighbours: a cell already holding another enemy stays theirs (FX review r15
 ; P1-2: the 3-tile step wrote the back marine's cells over the Marine Captain's head and torso)
 plx
 phx
 lda #1
 sta ptr2
 lda.l BT_TLDY
 sta ptr3
 lda.l BT_TLDT
 jsr @draw
 ; only X's rows go up (the others changed nowhere else): the whole 2 KB map on top of the frame's other
 ; uploads ran the NMI past vblank, a 1-3 line black bar at the top on step frames (FX review r14 P2-3)
 plx
 phx
 jsr BtStepRow0
 asl a
 asl a
 asl a
 asl a
 asl a
 pha                      ; first row * 32 (words)
 clc
 adc #VRAM_BG1_MAP
 sta dmaq_arg_vaddr
 pla
 asl a
 clc
 adc #BT_BG1MAP & $FFFF
 sta dmaq_arg_src
 A8
 lda #^BT_BG1MAP
 sta dmaq_arg_src+2
 A16
 lda b_h,x
 clc
 adc #7                   ; (h + 7 rows: a step reaches 3 above or below)
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a                    ; (h + 7) * 64 bytes
 sta dmaq_arg_len
 jsl DmaQueueVram
 plx
 ply
 rts
; X's idle cells at A tiles right of home (columns off the map are skipped). Keeps X. ptr2 = mode: 0 writes
; every cell, 1 skips cells holding another enemy, 2 only counts those into ptr2+2 (BtEnemyFits).
@draw:
 phx
 sta t6                  ; column offset
 txa
 lsr a
 sec
 sbc #SLOT_ENEMY-1
 xba
 asl a
 asl a
 ora b_tile,x
 ora #$2000
 sta t7                  ; base entry
 lda b_gfx,x
 asl a
 asl a
 asl a
 asl a
 tay
 phx
 tyx
 lda.l EnemyGfxTable+10,x
 sta ptr1
 lda.l EnemyGfxTable+12,x
 and #$00FF
 sta ptr1+2
 plx
 lda b_tx,x
 clc
 adc t6
 sta t2                  ; this row's first column
 lda b_ty,x
 clc
 adc ptr3                ; rows down (BtEnemyCells' mover only)
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 sta t3                  ; shadow offset of the row start (column 0)
 lda b_w,x
 sta t4
 lda b_h,x
 sta t5
 ldy #0
@row:
 lda t2
 sta t0                  ; column
 lda t4
 sta t1
@col:
 lda t0
 cmp #32                 ; (unsigned: a negative column is skipped too)
 bcs +
 asl a
 clc
 adc t3
 tax
 lda [ptr1],y
 cmp #$FFFF
 beq +
 lda ptr2
 beq @put
 lda.l BT_BG1MAP,x
 beq @free
 eor t7
 and #$1C00
 beq @free               ; its own cell
 inc ptr2+2              ; another enemy's
 bra +
@free:
 lda ptr2
 cmp #2
 beq +
@put:
 lda [ptr1],y
 clc
 adc t7
 sta.l BT_BG1MAP,x
+
 iny
 iny
 inc t0
 dec t1
 bne @col
 lda t3
 clc
 adc #64
 sta t3
 dec t5
 bne @row
 plx
 rts

; How many of enemy X's picture cells, drawn A tiles right of home, would land on another enemy's cells (A).
; BtEnemyTileLunge takes the longest step that covers no neighbour. Keeps X; changes nothing.
BtEnemyFits:
 .ai16
 phy
 ldy #2
 sty ptr2
 stz ptr2+2
 pha
 lda.l BT_TLDYN           ; at the rows it would step down to
 sta ptr3
 pla
 jsr BtEnemyCells@draw
 lda ptr2+2
 ply
 rts

; Upload the BG1 shadow (screen off).
BtUploadBg1:
 .ai16
 LPTR BT_BG1MAP, ptr0
 lda #2048
 sta t0
 lda #VRAM_BG1_MAP
 jsl VramUploadNow
 rts

; Queue the BG1 shadow for upload in the next vblank.
BtQueueBg1:
 .ai16
 lda #VRAM_BG1_MAP
 sta dmaq_arg_vaddr
 lda #BT_BG1MAP & $FFFF
 sta dmaq_arg_src
 A8
 lda #^BT_BG1MAP
 sta dmaq_arg_src+2
 A16
 lda #2048
 sta dmaq_arg_len
 jsl DmaQueueVram
 rts

; Party: slots 0-2 from party[0..2].
BtLoadParty:
 .ai16
 ldx #0
@slot:
 txa
 lsr a
 tay
 lda party,y
 and #$00FF
 cmp #$00FF
 bne +
 stz b_flags,x
 jmp @next
+
 sta b_id,x
 phx
 jsl CharOffset          ; A = member -> X = record offset (preserves A)
 txy
 plx
 lda chars+CHR_HP,y
 sta b_hp,x
 lda chars+CHR_MHP,y
 sta b_mhp,x
 lda chars+CHR_LP,y
 sta b_lp,x
 lda chars+CHR_MLP,y
 sta b_mlp,x
 lda chars+CHR_STR,y
 sta b_atk,x
 lda chars+CHR_DEF,y
 sta b_def,x
 lda chars+CHR_MAG,y
 sta b_mag,x
 lda chars+CHR_RES,y
 sta b_res,x
 lda chars+CHR_AGI,y
 sta b_agi,x
 lda chars+CHR_LUCK,y
 sta b_luck,x
 lda chars+CHR_STATUS,y
 and #ST_POISON
 sta b_status,x
 stz b_buff,x
 ; equipment
 lda chars+CHR_WEAPON,y
 jsr BtItemPower
 clc
 adc b_atk,x
 sta b_atk,x
 lda chars+CHR_ARMOR,y
 jsr BtItemPower
 clc
 adc b_def,x
 sta b_def,x
 lda chars+CHR_ARMOR,y
 jsr BtItemP2
 clc
 adc b_res,x
 sta b_res,x
 lda chars+CHR_CHARM,y
 jsr BtApplyCharm
 ; flags
 lda #BF_PRESENT
 sta b_flags,x
 lda b_hp,x
 beq +
 lda #BF_PRESENT | BF_ALIVE
 sta b_flags,x
+
 ; sprite
 phx
 lda b_id,x
 tax
 lda.l PartyFieldSprite,x
 plx
 and #$00FF
 sta b_tile,x
 lda #POSE_IDLE
 sta b_pose,x
 stz b_hit,x
 lda #$FFFF
 sta b_upl,x
 ; formation: staggered on the floor, back (slot 0) to front (slot 3)
 lda.l PartyPosX,x
 sta b_x,x
 lda.l PartyPosFeet,x
 sec
 sbc #23                 ; top = feet - 23
 sta b_y,x
@next:
 inx
 inx
 cpx #NB_PARTY*2
 beq +
 jmp @slot
+
 rts

; A = item id -> A = power (word); 0 for none. Preserves X, Y.
BtItemPower:
 .ai16
 phx
 and #$00FF
 asl a
 asl a
 asl a
 tax
 lda.l ItemTable+IT_POWER,x
 plx
 rts
BtItemP2:
 .ai16
 phx
 and #$00FF
 asl a
 asl a
 asl a
 tax
 lda.l ItemTable+IT_P2,x
 and #$00FF
 plx
 rts

; A = charm item id; apply to battler X. Effects: 1 def 2 agi 3 mag 4 str
; 5 no poison 6 no sleep 7 luck 8 all stats.
BtApplyCharm:
 .ai16
 and #$00FF
 bne +
 rts
+
 phx
 asl a
 asl a
 asl a
 tax
 lda.l ItemTable+IT_KIND,x
 and #$00FF
 sta t0
 lda.l ItemTable+IT_POWER,x
 sta t1
 plx
 lda t0
 sta b_charm,x
 cmp #1
 bne +
 lda b_def,x
 clc
 adc t1
 sta b_def,x
+
 lda t0
 cmp #2
 bne +
 lda b_agi,x
 clc
 adc t1
 sta b_agi,x
+
 lda t0
 cmp #3
 bne +
 lda b_mag,x
 clc
 adc t1
 sta b_mag,x
+
 lda t0
 cmp #4
 bne +
 lda b_atk,x
 clc
 adc t1
 sta b_atk,x
+
 lda t0
 cmp #7
 bne +
 lda b_luck,x
 clc
 adc t1
 sta b_luck,x
+
 lda t0
 cmp #8
 bne +
 lda b_atk,x
 clc
 adc t1
 sta b_atk,x
 lda b_def,x
 clc
 adc t1
 sta b_def,x
 lda b_mag,x
 clc
 adc t1
 sta b_mag,x
 lda b_res,x
 clc
 adc t1
 sta b_res,x
 lda b_agi,x
 clc
 adc t1
 sta b_agi,x
+
 rts

; Battle sprite graphics and palettes 6-7.
BtLoadObj:
 .ai16
 LPTR BattleObjChr, ptr0
 lda #BattleObjChrEnd - BattleObjChr
 sta t0
 lda #VRAM_OBJ_TILES + OBJ_DIGIT0 * 16
 jsl VramUploadNow
 ; heroes' battle palettes (hero id = OBJ palette 0-3), tinted toward the
 ; backdrop's key colour (battle_party.py BattlePartyTint: 128 bytes each)
 lda battle_bg
 xba
 lsr a                   ; *128
 clc
 adc #BattlePartyTint & $FFFF
 sta ptr0
 lda #^BattlePartyTint
 sta ptr0+2
 lda #128
 sta t0
 lda #128
 jsl PaletteLoad
 LPTR BattleObjPal, ptr0
 lda #64
 sta t0
 lda #128 + PAL_FX * 16
 jsl PaletteLoad
 jsl FxLoadGfx
 LPTR BattleObjPal+64, ptr0  ; palette 5: grey digits for resisted hits (onboarding B0; the old red hurt
 lda #32                  ; palette, BattleHurtPal, is unused since FxHurtTint tints each hero's own)
 sta t0
 lda #128 + PAL_HURT * 16
 jsl PaletteLoad
 ; BG3 text palettes 0-3 (white, grey, gold, blue)
 LPTR TextPal, ptr0
 lda #32
 sta t0
 lda #0
 jsl PaletteLoad
 rts

; ---------------------------------------------------------------------------
; round loop
; ---------------------------------------------------------------------------
BtLoop:
 .ai16
 jsr BtIntroMessage
@round:
 jsr BtCommandPhase
 jsr BtEnemyPhase
 jsr BtOrderPhase
 stz bt_temp+6
@act:
 lda bt_temp+6
 cmp bt_norder
 bcs @endround
 asl a
 tax
 lda bt_order,x
 sta bt_cur
 jsr BtDoTurn
 jsr BtCheckEnd
 bcs @over
 inc bt_temp+6
 bra @act
@endround:
 jsr BtEndRound
 jsr BtCheckEnd
 bcs @over
 bra @round
@over:
 jsr BtCapFlush
 lda bt_result
 bne +
 lda bt_rule
 and #RULE_QUIET
 bne @quiet
 jsr BtVictory
 rts
@quiet:                  ; a phase of the Warden: a beat on the field, then back to the script
 jsr MsgHide
 lda #16                  ; (50: the dark stage stalled after the face shattered, FX review r8 P1-3)
 jsr BtWait
 rts
+
 cmp #1
 bne +
 jsr BtDefeat
+
 rts

; "<Enemy> appears!" / "Enemies appear!"
BtIntroMessage:
 .ai16
 ; count enemies, remember the first two
 stz t4
 lda #$FFFF
 sta bt_temp+2
 sta bt_temp+4
 ldx #SLOT_ENEMY*2
-
 lda b_flags,x
 and #BF_PRESENT
 beq +
 lda t4
 bne ++
 stx bt_temp+2
++
 cmp #1
 bne ++
 stx bt_temp+4
++
 inc t4
+
 inx
 inx
 cpx #NB*2
 bne -
 jsr MsgClear
 lda t4
 cmp #1
 bne @two
 lda bt_temp+2
 jsr MsgName
 LPTR StrAppears, ptr0
 jsr MsgStr
 bra @show
@two:
 cmp #2
 bne @many
 ldx bt_temp+2
 ldy bt_temp+4
 lda b_id,x
 cmp b_id,y
 beq @many
 txa
 jsr MsgName
 LPTR StrAnd, ptr0
 jsr MsgStr
 lda bt_temp+4
 jsr MsgName
 LPTR StrAppear, ptr0
 jsr MsgStr
 lda bt_msg_len
 cmp #31
 bcc @show
@many:
 jsr MsgClear
 LPTR StrEnemies, ptr0
 jsr MsgStr
@show:
 ; a boss: letterbox bars close in, the stage shakes, a longer hold on its name
 lda bt_bflags
 and #$0001
 beq @plain
 lda m7_on
 bne @plain
 lda #FX_BOSS_IN
 jsl FxHitScript
 jsl FxStart
 jsr MsgShow
 lda #96
 jsr BtWait
 jsr MsgHide
 lda #FX_BOSS_OUT
 jsl FxHitScript
 jsl FxStart
 jmp BtFxWait
@plain:
 jsr MsgShow
 lda #60
 jsr BtWait
 jsr MsgHide
 rts
StrAnd:     .db " and ", 0
StrAppear:  .db " appear!", 0
StrEnemies: .db "Enemies appear!", 0

; Carry set when the battle is over (bt_result set).
BtCheckEnd:
 .ai16
 lda bt_result
 cmp #2
 beq @yes
 ; the lamp phase (Corvane's duel, RULE_LAMP): once, at half HP, he lights the stern lamp
 lda bt_rule
 and #RULE_LAMP
 beq @nolamp
 lda bt_rule
 and #RULE_LIT
 bne @nolamp
 lda b_flags+SLOT_ENEMY*2
 and #BF_ALIVE
 beq @nolamp
 lda b_mhp+SLOT_ENEMY*2
 lsr a
 cmp b_hp+SLOT_ENEMY*2
 bcc @nolamp             ; hp > mhp/2
 lda bt_rule
 ora #RULE_LIT
 sta bt_rule
 lda b_weak+SLOT_ENEMY*2 ; in the lamp's light: weak to light (Mira's Arts)
 ora #$0001
 sta b_weak+SLOT_ENEMY*2
 lda b_atk+SLOT_ENEMY*2  ; and he fights harder: +25%
 lsr a
 lsr a
 clc
 adc b_atk+SLOT_ENEMY*2
 sta b_atk+SLOT_ENEMY*2
 jsr MsgClear
 LPTR StrLamp1, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #80
 jsr BtWait
 jsr MsgClear
 LPTR StrLamp2, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #80
 jsr BtWait
 jsr MsgHide
@nolamp:
 ; the formation's own end rules (the Warden's phases)
 lda bt_rule
 and #RULE_STOP
 beq @nostop
 lda b_flags+SLOT_ENEMY*2
 and #BF_ALIVE
 beq @nostop
 lda b_mhp+SLOT_ENEMY*2
 lsr a
 lsr a
 cmp b_hp+SLOT_ENEMY*2
 bcc @nostop             ; hp > mhp/4
 lda bt_rule             ; once: the clock stops (battle_fx.py 'stop'), then it's won
 and #RULE_STOPPED
 bne @won
 lda bt_rule
 ora #RULE_STOPPED
 sta bt_rule
 lda #1
 sta bt_ntargets
 lda #SLOT_ENEMY*2
 sta bt_targets
 sta fx_slot
 lda #FX_STOP
 jsl FxHitScript
 jsl FxStart
 jsr BtFxWait
 bra @won
@nostop:
 lda bt_rule
 and #RULE_WIN
 beq @nowin
 sta t0
 ldx #SLOT_ENEMY*2
-
 lda b_flags,x
 and #BF_PRESENT | BF_ALIVE
 cmp #BF_PRESENT          ; present and down
 bne +
 dec t0
 beq @won
+
 inx
 inx
 cpx #NB*2
 bne -
@nowin:
 lda bt_rule
 and #RULE_SING
 beq @norule
 lda bt_verse
 cmp #4
 bcs @won
@norule:
 ; any enemy alive?
 ldx #SLOT_ENEMY*2
-
 lda b_flags,x
 and #BF_ALIVE
 bne @enemies
 inx
 inx
 cpx #NB*2
 bne -
@won:
 stz bt_result
 sec
 rts
@enemies:
 ldx #0
-
 lda b_flags,x
 and #BF_ALIVE
 bne @party
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 lda #1
 sta bt_result
@yes:
 sec
 rts
@party:
 clc
 rts
StrLamp1: .db "Corvane lights the stern lamp!", 0
StrLamp2: .db "In its glare, light strikes him hard.", 0

; Enemies choose actions.
BtEnemyPhase:
 .ai16
 lda bt_rule
 and #RULE_SING          ; the song: she only listens
 beq ++
 ldx #SLOT_ENEMY*2
-
 lda #CMD_NONE
 sta b_cmd,x
 inx
 inx
 cpx #NB*2
 bne -
 rts
++
 ldx #SLOT_ENEMY*2
-
 lda b_flags,x
 and #BF_ALIVE
 beq +
 jsr BtEnemyChoose
+
 inx
 inx
 cpx #NB*2
 bne -
 rts

; Turn order: speed = agi + rand(agi/4 + 1); sort descending.
BtOrderPhase:
 .ai16
 stz bt_norder
 ldx #0
@collect:
 lda b_flags,x
 and #BF_ALIVE
 beq @skip
 lda b_agi,x
 sta t0
 lda b_buff,x
 and #BU_DOWN
 beq +
 lsr t0
+
 lda t0
 lsr a
 lsr a
 inc a
 jsl RandRange
 clc
 adc t0
 sta b_speed,x
 lda bt_norder
 asl a
 tay
 txa
 sta bt_order,y
 inc bt_norder
@skip:
 inx
 inx
 cpx #NB*2
 bne @collect
 ; selection sort
 stz t0                  ; i*2
@outer:
 lda t0
 lsr a
 inc a
 cmp bt_norder
 bcs @sorted
 lda t0
 sta t1                  ; best position
 inc a
 inc a
 sta t2                  ; j*2
@inner:
 lda t2
 lsr a
 cmp bt_norder
 bcs @swap
 ldy t2
 ldx bt_order,y
 lda b_speed,x
 ldy t1
 ldx bt_order,y
 cmp b_speed,x
 bcc +
 beq +
 lda t2
 sta t1
+
 inc t2
 inc t2
 bra @inner
@swap:
 ldy t0
 ldx t1
 lda bt_order,y
 pha
 lda bt_order,x
 sta bt_order,y
 pla
 sta bt_order,x
 inc t0
 inc t0
 bra @outer
@sorted:
 rts

; End of round: poison damage (1/16 max HP), guard ends.
BtEndRound:
 .ai16
 ldx #0
@b:
 stx bt_round_x          ; the calls below clobber X (GOTCHAS)
 lda b_flags,x
 and #BF_ALIVE
 beq @next
 lda b_buff,x
 and #~BU_GUARD
 sta b_buff,x
 lda b_status,x
 and #ST_POISON | ST_SWALLOW
 beq @next
 lda b_mhp,x
 lsr a
 lsr a
 lsr a
 lsr a
 bne +
 inc a
+
 stx bt_cur
 sta bt_dmg
 stz bt_heal
 txa
 lsr a
 jsr BtShowNumberOn
 lda bt_dmg
 jsr BtApplyDamageTo
 jsr BtDrawStatus
 lda #30
 jsr BtWait
 jsr BtCheckEnd
 bcc @next
 rts
@next:
 ldx bt_round_x
 inx
 inx
 cpx #NB*2
 bne @b
 rts

; ---------------------------------------------------------------------------
; victory / defeat
; ---------------------------------------------------------------------------
BtVictory:
 .ai16
 lda #SONG_VICTORY
 jsl SpcPlaySong
 ldx #0
-
 lda #POSE_VICTORY
 sta b_pose,x
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 ; a beat on the winners before any text: stars rise from the party (and the
 ; Argus finishes toppling)
 lda m7_on
 beq +
 lda #60
 jsr BtWait
+
 jsr BtVictoryTargets
 lda #FX_VICTORY
 jsl FxHitScript
 jsl FxStart
 jsr BtFxWait
 ; totals
 stz bt_xp_sum
 stz bt_xp_sum+2
 stz bt_gold_sum
 stz bt_drop_item
 stz bt_avg_lv           ; sum of enemy levels, then / count (XP gap scale)
 stz bt_xp_mem           ; enemy count
 ldx #SLOT_ENEMY*2
@e:
 lda b_flags,x
 and #BF_PRESENT
 beq @nexte
 lda b_luck,x            ; an enemy's b_luck holds its level (BtSetupEnemy)
 clc
 adc bt_avg_lv
 sta bt_avg_lv
 inc bt_xp_mem
 lda b_xp,x
 clc
 adc bt_xp_sum
 sta bt_xp_sum
 lda bt_xp_sum+2
 adc #0
 sta bt_xp_sum+2
 lda b_gold,x
 clc
 adc bt_gold_sum
 sta bt_gold_sum
 ; drop
 lda bt_drop_item
 bne @nexte
 lda b_drop,x
 and #$00FF
 beq @nexte
 lda b_drop,x
 xba
 and #$00FF
 sta t0
 cmp #255
 beq +
 jsl Rand
 and #$00FF
 cmp t0
 bcs @nexte
+
 lda b_drop,x
 and #$00FF
 sta bt_drop_item
@nexte:
 inx
 inx
 cpx #NB*2
 bne @e
 lda bt_avg_lv           ; average enemy level (rounded down; XP gap scale in BtGainXp)
 sta t0
 lda bt_xp_mem
 sta t1
 jsl Div16
 lda t0
 sta bt_avg_lv
 jsr BtVicPanel
 rts

; bt_targets = the living party (for the victory sparkle).
BtVictoryTargets:
 .ai16
 stz bt_ntargets
 ldx #0
-
 lda b_flags,x
 and #BF_ALIVE
 beq +
 lda bt_ntargets
 asl a
 tay
 txa
 sta bt_targets,y
 inc bt_ntargets
+
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 rts

; ---------------------------------------------------------------------------
; Victory results panel: a 9-row window over the (empty) enemy side with a
; 28x7 VWF canvas (tiles 0-195: the message/list canvas plus the command box's,
; both unused after the fight). Page 1: EXP and gold count up, the drop, and a
; row per party member (level, EXP to the next level, Level up! / KO). Then a
; page for each member who levelled: the level, every stat gained, new Arts.
; ---------------------------------------------------------------------------
VP_ROWS = 9                    ; window height (tiles, rows 1-9); Mode 7: M7ModePanel keeps 88 lines in Mode 1
BtVicPanel:
 .ai16
 jsr MsgHide
 ; levels before, and empty gain records
 ldx #0
-
 stz bt_vgain,x
 stz bt_vgain+8*2,x
 stz bt_vgain+16*2,x
 inx
 inx
 cpx #16
 bne -
 ldx #0
-
 stz bt_vnart,x
 stz bt_varts,x
 stz bt_varts+8,x
 stz bt_varts+16,x
 phx
 lda b_id,x
 jsl CharOffset
 lda chars+CHR_LEVEL,x
 plx
 sta bt_vlv,x
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 ; gold and the drop are granted now
 lda bt_gold_sum
 jsl AddGold
 lda bt_drop_item
 beq +
 ldx #1
 jsl AddItem
+
 lda m7_on
 beq +
 lda #$FFFD               ; BtM7Tick: Mode 1 down to the panel's bottom
 sta bt_mcur
+
 jsr VpOpen
 ; line 0: Victory!, EXP, Gold
 lda #0
 jsr VpLine
 LPTR StrVictory, ptr0
 jsl VwfPrintStr
 lda #84
 sta vwf_x
 LPTR StrVpExp, ptr0
 jsl VwfPrintStr
 lda #150
 sta vwf_x
 LPTR StrVpGold, ptr0
 jsl VwfPrintStr
 ; line 1: the drop, centred
 lda bt_drop_item
 beq +
 jsr MsgClear
 LPTR StrFound, ptr0
 jsr MsgStr
 lda bt_drop_item
 jsr MsgItemName
 LPTR StrBang, ptr0
 jsr MsgStr
 lda #1
 jsr VpLine
 jsr VpMsgCentred
+
 jsr VpPartyRows
 jsl VwfSync              ; every row up before the count starts: VpCounts re-dirties
                          ; lines 0-1 each frame, so a trailing upload never got past them
 jsr VpShow
 jsr BtFrame              ; the panel's map up now, alone: each tick's row redraw is a canvas clear of more
                          ; than 48 tiles, and the NMI holds the map back behind those, so the panel stayed
                          ; hidden for the whole count (FX review r10 P1-2)
 ; count up
 jsr VpNextInit
 lda bt_xp_sum
 ldx bt_xp_sum+2
 beq +
 lda #$FFFF
+
 sta bt_vxt
 stz bt_vexp
 stz bt_vgold
@count:
 lda bt_vxt
 lsr a
 lsr a
 lsr a
 lsr a
 inc a
 clc
 adc bt_vexp
 bcs +
 cmp bt_vxt
 bcc ++
+
 lda bt_vxt
++
 sta bt_vexp
 lda bt_gold_sum
 lsr a
 lsr a
 lsr a
 lsr a
 inc a
 clc
 adc bt_vgold
 bcs +
 cmp bt_gold_sum
 bcc ++
+
 lda bt_gold_sum
++
 sta bt_vgold
 lda pad_pressed          ; A/B: skip to the totals
 and #PAD_A | PAD_B
 beq +
 lda bt_vxt
 sta bt_vexp
 lda bt_gold_sum
 sta bt_vgold
+
 ; EXP, gold and all four rows drawn with no frame passing, then sent in one NMI (vwf_big): in pairs on
 ; alternate frames the rows disagreed, one Lv 42 beside Lv 41 (FX review r9 P1-3). A tick takes ~6 frames, so
 ; the count is 16 ticks (~1.6 s; 32 ticks ran 3.2 s, review r10).
 jsr VpCounts
 lda #0
 jsr VpNexts
 lda #1
 jsr VpNexts
 A8
 lda #1
 sta vwf_big
 A16
 lda bt_frame
 and #$0003
 bne +
 lda #SFX_COIN
 ldx #0
 jsl SpcSfx
+
 jsr BtFrame
 lda bt_vexp
 cmp bt_vxt
 bne @count
 lda bt_vgold
 cmp bt_gold_sum
 bne @count
 jsr VpCounts             ; (the totals, whichever frame the count ended on)
 lda #0
 jsr VpNexts
 lda #1
 jsr VpNexts
 A8
 lda #1
 sta vwf_big
 A16
 jsr BtFrame
 ldx #0                   ; bt_vgain back to empty gain records for BtGainXp
-
 stz bt_vgain,x
 inx
 inx
 cpx #16
 bne -
 lda #18
 jsr BtWait
 ; experience for living members (no text: BtGainXp fills bt_vgain/bt_varts)
 ldx #0
@p:
 lda b_flags,x
 and #BF_ALIVE
 beq @nextp
 stx bt_cur
 jsr BtGainXp
 ldx bt_cur
@nextp:
 inx
 inx
 cpx #NB_PARTY*2
 bne @p
 jsr VpHoldGains           ; status rows keep the old max HP/LP until each hero's card (r9 P2-2)
 ; the rows again with the new levels: drawn with no frame passing, then sent in one NMI (vwf_big:
 ; uploaded over frames one row showed half new, FX review r8 P1-1)
 jsl WaitFrame            ; any map upload first (it caps the NMI)
 jsr VpPartyRows
 A8
 lda #1
 sta vwf_big
 A16
 jsl VwfSync
 jsr VpAnyLevel
 bcc +
 lda #SFX_LEVELUP
 ldx #0
 jsl SpcSfx
+
 jsr VpPromptWait         ; the blinking down arrow, as on the level-up cards (FX review r11 P2-2); waits for A/B
 ; a page for each member who levelled
 ldx #0
@lv:
 jsr VpLevelled
 bcc @nextlv
 phx
 jsr VpLevelPage
 plx
@nextlv:
 inx
 inx
 cpx #NB_PARTY*2
 bne @lv
 ; close
 lda #1
 sta t0
 sta t1
 lda #30
 sta t2
 lda #VP_ROWS
 sta t3
 jsl Bg3ClearRect
 lda m7_on
 beq +
 stz bt_mcur
+
 rts

; After BtGainXp: take each slot's HP/LP gains back off b_hp/b_mhp/b_lp/b_mlp, so the status rows show the old
; values until that hero's level-up card puts them back (VpGainHpLp). Every slot with gains has a card.
VpHoldGains:
 .ai16
 ldx #0
-
 lda #0
 jsr VpGainHpLp
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 rts

; Slot X: A = 1 adds its panel HP/LP gains (bt_vgain + slot*10) to the battler's HP/LP and maxima, 0 takes them
; off. Keeps X.
VpGainHpLp:
 .ai16
 phx
 pha
 txa
 sta t0
 asl a
 asl a
 clc
 adc t0
 tay                      ; slot*10
 pla
 bne @add
 lda b_mhp,x
 sec
 sbc bt_vgain,y
 sta b_mhp,x
 lda b_hp,x
 sec
 sbc bt_vgain,y
 bcs +
 lda #1
+
 sta b_hp,x
 lda b_mlp,x
 sec
 sbc bt_vgain+2,y
 sta b_mlp,x
 lda b_lp,x
 sec
 sbc bt_vgain+2,y
 bcs +
 lda #0
+
 sta b_lp,x
 plx
 rts
@add:
 lda b_mhp,x
 clc
 adc bt_vgain,y
 sta b_mhp,x
 lda b_hp,x
 clc
 adc bt_vgain,y
 sta b_hp,x
 lda b_mlp,x
 clc
 adc bt_vgain+2,y
 sta b_mlp,x
 lda b_lp,x
 clc
 adc bt_vgain+2,y
 sta b_lp,x
 plx
 rts

; carry set when slot X (party) gained a level
VpLevelled:
 .ai16
 lda b_flags,x
 and #BF_PRESENT
 beq @no
 phx
 lda b_id,x
 jsl CharOffset
 lda chars+CHR_LEVEL,x
 plx
 cmp bt_vlv,x
 beq @no
 sec
 rts
@no:
 clc
 rts

VpAnyLevel:
 .ai16
 ldx #0
-
 jsr VpLevelled
 bcs +
 inx
 inx
 cpx #NB_PARTY*2
 bne -
 clc
+
 rts

VpOpen:
 .ai16
 jsr VpCanvas
 lda #TEXT_ATTR
 jsl VwfPrep             ; filled unseen; VpShow puts up box and text at once
 rts
VpCanvas:
 lda #2
 sta t0
 lda #2
 sta t1
 lda #28
 sta t2
 lda #VP_ROWS-2
 sta t3
 rts

; the panel's window and its (synced) canvas, in one BG3 map upload
VpShow:
 .ai16
 lda #1                  ; cols 1-30, rows 1-9 (TV-safe)
 sta t0
 sta t1
 lda #30
 sta t2
 lda #VP_ROWS
 sta t3
 jsl DrawWindow
 jsr VpCanvas
 lda #TEXT_ATTR
 jsl VwfMap
 rts

; pen to the start of panel line A (0-5)
VpLine:
 .ai16
 sta bt_vline
 asl a
 asl a
 asl a
 clc
 adc bt_vline
 adc #2
 sta vwf_y
 lda #4
 sta vwf_x
 sta vwf_x0
 rts

; bt_msg centred on the current line
VpMsgCentred:
 .ai16
 LPTR bt_msg, ptr0
 lda #$7E
 sta ptr0+2
 jsl VwfStrWidth
 eor #$FFFF
 sec
 adc #224
 lsr a
 sta vwf_x
 jsl VwfPrintStr
 rts

; Clear canvas pixels: columns t0..t1-1 (tiles), lines t2..t3-1 (pixels), and
; mark those tiles dirty. Background colour 3 = both planes set.
VpClearBox:
 .ai16
 phx
 phy
 lda t2
 sta t4
@y:
 lda t0
 sta t5
@x:
 ; tile = vwf_base + (y/8)*vwf_w + col; byte = tile*16 + (y%8)*2
 lda t4
 lsr a
 lsr a
 lsr a
 tay
 lda #0
-
 cpy #0
 beq +
 clc
 adc vwf_w
 dey
 bra -
+
 clc
 adc t5
 adc vwf_base
 sta t6                   ; tile
 asl a
 asl a
 asl a
 asl a
 sta t7
 lda t4
 and #$0007
 asl a
 clc
 adc t7
 tax
 lda #$FFFF
 sta.l vwf_buf,x
 ; dirty range
 lda vwf_hi
 cmp vwf_lo
 bcs +
 lda t6
 sta vwf_lo
 sta vwf_hi
 bra ++
+
 lda t6
 cmp vwf_lo
 bcs +
 sta vwf_lo
+
 lda t6
 cmp vwf_hi
 bcc ++
 sta vwf_hi
++
 inc t5
 lda t5
 cmp t1
 bcc @x
 inc t4
 lda t4
 cmp t3
 bcc @y
 ply
 plx
 rts

; The results' "Next" counts down with the EXP (FX review r6 P2-6: it jumped at the end). Before the count:
; per living slot under MAX_LEVEL, bt_vgain+slot = EXP to the next level now, bt_vgain+8+slot = its share of
; the fight's EXP (BtXpShare); $FFFF = no count-down. (bt_vgain is free until BtGainXp: cleared after the count.)
VpNextInit:
 .ai16
 ldx #0
@s:
 lda #$FFFF
 sta bt_vgain,x
 lda b_flags,x
 and #BF_ALIVE
 beq @n
 phx
 lda b_id,x
 jsl CharOffset
 txy
 plx
 lda chars+CHR_LEVEL,y
 cmp #MAX_LEVEL
 bcs @n
 phx
 jsr BtXpShare
 lda chars+CHR_LEVEL,y
 inc a
 asl a
 asl a
 tax
 lda.l XpTable,x
 sec
 sbc chars+CHR_XP,y
 plx
 sta bt_vgain,x
 lda bt_xp_mem
 ldy bt_xp_mem+2
 beq +
 lda #$FFFF
+
 sta bt_vgain+8,x
@n:
 inx
 inx
 cpx #NB_PARTY*2
 bne @s
 rts

; Redraw two slots' Next (A = 0: slots 0-1, 1: slots 2-3): EXP to go less share * shown / total, at least 0.
VpNexts:
 .ai16
 asl a
 asl a
 tax
 jsr @one
 inx
 inx
@one:
 lda bt_vgain,x
 cmp #$FFFF
 bne +
 rts
+
 phx
 ; t1 = shown / total in 256ths
 lda #256
 sta t1
 lda bt_vexp
 cmp bt_vxt
 bcs @mul
 lda bt_vxt
 cmp #256
 bcs @big
 sta t1
 lda bt_vexp
 xba                      ; * 256 (shown < total < 256)
 sta t0
 bra @div
@big:
 xba
 and #$00FF
 sta t1                   ; total / 256
 lda bt_vexp
 sta t0
@div:
 jsl Div16                ; t0 = 256ths
 lda t0
 cmp #256
 bcc +
 lda #256
+
 sta t1
@mul:
 lda 1,s
 tax
 lda bt_vgain+8,x
 sta t0
 jsl Mul16                ; t3:t2 = share * 256ths
 lda t2
 xba
 and #$00FF
 sta t0
 lda t3
 xba
 and #$FF00
 ora t0                   ; >> 8
 sta t0
 lda 1,s
 tax
 lda bt_vgain,x
 sec
 sbc t0
 bcc @over
 beq @over
 pha                      ; Next shown
 lda bt_vlv,x
 pha                      ; Lv shown
 pea 0                    ; not reached
 bra @draw
@over:                    ; reached: Lv goes up and Next rolls over to the new level's need now, not
 eor #$FFFF               ; 100 frames later (r8 P1-1; one level at most here, BtGainXp sorts out more)
 inc a
 sta t0                   ; EXP past the old need
 lda bt_vlv,x
 inc a
 pha                      ; (Lv shown, under Next: swapped below)
 cmp #MAX_LEVEL
 bcs @top
 asl a
 asl a
 tax
 lda.l XpTable+4,x
 sec
 sbc.l XpTable,x
 sec
 sbc t0
 bcs +
@top:
 lda #0
+
 sta t0
 pla
 sta t1
 lda t0
 pha                      ; Next shown
 lda t1
 pha                      ; Lv shown
 pea 1                    ; reached
@draw:
 lda 7,s                  ; slot
 lsr a
 clc
 adc #2                   ; the slot's row (line 2 + slot)
 jsr VpLine
 lda vwf_y
 sta t2
 clc
 adc #9
 sta t3
 lda #9                   ; x 72-95: the Lv number
 sta t0
 lda #12
 sta t1
 jsr VpClearBox
 lda #16                  ; x 128-223: Next's number and "Level up!" (the label "Next" ends by x 122)
 sta t0
 lda #28
 sta t1
 jsr VpClearBox
 lda 3,s
 ldx #88
 jsl VwfPrintNum
 lda 5,s
 ldx #160
 jsl VwfPrintNum
 pla
 beq +
 lda #170
 sta vwf_x
 LPTR StrVpUp, ptr0
 jsl VwfPrintStr
+
 pla
 pla
 plx
 rts

; line 0's EXP and gold numbers
VpCounts:
 .ai16
 lda #13                  ; x 104-143
 sta t0
 lda #18
 sta t1
 lda #2
 sta t2
 lda #11
 sta t3
 jsr VpClearBox
 lda #22                  ; x 176-223
 sta t0
 lda #28
 sta t1
 jsr VpClearBox
 lda #2
 sta vwf_y
 lda bt_vexp
 ldx #140
 jsl VwfPrintNum
 lda bt_vgold
 ldx #220
 jsl VwfPrintNum
 rts

; lines 2-5: name, Lv, EXP to the next level, Level up! / KO
VpPartyRows:
 .ai16
 lda #0                   ; clear canvas rows from line 2 (pixel 20) down
 sta t0
 lda #28
 sta t1
 lda #20
 sta t2
 lda #(VP_ROWS-2)*8
 sta t3
 jsr VpClearBox
 ldx #0
@r:
 lda b_flags,x
 and #BF_PRESENT
 bne +
 jmp @next
+
 txa
 lsr a
 clc
 adc #2
 jsr VpLine
 phx
 lda b_id,x
 jsr BtCharNamePtr
 jsl VwfPrintStr
 lda #56
 sta vwf_x
 LPTR StrVpLv, ptr0
 jsl VwfPrintStr
 lda 1,s
 tax
 lda b_id,x
 jsl CharOffset
 txy
 lda chars+CHR_LEVEL,y
 ldx #88
 jsl VwfPrintNum
 ; EXP to the next level: XpTable[level+1] - xp (fits in 16 bits)
 lda chars+CHR_LEVEL,y
 cmp #MAX_LEVEL
 bcs @max
 inc a
 asl a
 asl a
 tax
 lda.l XpTable,x
 sec
 sbc chars+CHR_XP,y
 pha
 lda #98
 sta vwf_x
 LPTR StrVpNext, ptr0
 jsl VwfPrintStr
 pla
 ldx #160
 jsl VwfPrintNum
@max:
 plx
 lda #170
 sta vwf_x
 lda b_flags,x
 and #BF_ALIVE
 bne +
 LPTR StrVpKo, ptr0
 jsl VwfPrintStr
 bra @next
+
 jsr VpLevelled
 bcc @next
 LPTR StrVpUp, ptr0
 jsl VwfPrintStr
@next:
 inx
 inx
 cpx #NB_PARTY*2
 beq +
 jmp @r
+
 rts

; X = party slot that levelled: its page (level, stat gains, new Arts)
VpLevelPage:
 .ai16
 stx bt_cur
 ; the old page stays up while the new one is drawn (no frame passes, so nothing uploads), then the
 ; whole canvas goes up in one NMI (vwf_big). Uploaded over frames the first showed the new header over
 ; the old rows (FX review r5); unmapped meanwhile, the panel showed blank for 1-2 frames (r7 P1-2).
 jsl WaitFrame            ; any map upload out of the way first (it would cap that NMI's tiles at 48)
 lda #0
 sta t0
 lda #28
 sta t1
 stz t2
 lda #(VP_ROWS-2)*8
 sta t3
 jsr VpClearBox
 ; line 0: "Osk reached level 23!"
 jsr MsgClear
 lda bt_cur
 jsr MsgName
 LPTR StrReached, ptr0
 jsr MsgStr
 ldx bt_cur
 lda b_id,x
 jsl CharOffset
 lda chars+CHR_LEVEL,x
 jsr MsgNum
 LPTR StrBang, ptr0
 jsr MsgStr
 lda #0
 jsr VpLine
 jsr VpMsgCentred
 ; line 2: the gains, two columns of label +n
 lda #2
 jsr VpLine
 lda bt_cur
 sta t0
 asl a
 asl a
 clc
 adc t0
 sta bt_vxt              ; slot*10: this slot's gains
 ldy #0
@g:
 tya
 asl a
 tax
 lda.l VpGainX,x
 and #$00FF
 sta vwf_x
 tya
 cmp #2
 bcc +
 lda #3                    ; Str, Def, Mag on line 3
 jsr VpLineKeepX
+
 phy
 ; every gain shows, +0 too, in a fixed grid: label at the column, "+n" at column + 26 (left-out zeros and
 ; numbers following labels of different widths read ragged: FX review r11 P2-3)
 tya
 asl a
 asl a
 tax
 lda.l GainLabels,x
 sta ptr0
 lda #^GainLabels
 sta ptr0+2
 jsl VwfPrintStr
 lda 1,s
 asl a
 tax
 lda.l VpGainX,x
 and #$00FF
 clc
 adc #26
 sta vwf_x
 LPTR StrPlus, ptr0
 jsl VwfPrintStr
 lda 1,s
 asl a
 clc
 adc bt_vxt
 tax
 lda bt_vgain,x
 ldx #0
 jsr VpNumHere
@gnext:
 ply
 iny
 cpy #5
 bne @g
 ; lines 4-5: new Arts
 ldx bt_cur
 lda bt_vnart,x
 beq @wait
 lda bt_cur
 sta t0
 asl a
 clc
 adc t0
 sta bt_vxt              ; slot*6
 ldy #0
@a:
 tya
 cmp #2
 bcs @wait
 clc
 adc #4
 pha
 jsr MsgClear
 LPTR StrVpLearned, ptr0
 jsr MsgStr
 tya
 asl a
 clc
 adc bt_vxt
 tax
 lda bt_varts,x
 jsr MsgArtName
 LPTR StrBang, ptr0
 jsr MsgStr
 pla
 jsr VpLine
 jsr VpMsgCentred
 iny
 ldx bt_cur
 tya
 cmp bt_vnart,x
 bcc @a
 lda #SFX_LEARN
 ldx #0
 jsl SpcSfx
@wait:
 A8
 lda #1
 sta vwf_big
 A16
 jsl VwfSync
 jsr VpShow               ; (the same cells: box and page already up)
 ldx bt_cur               ; this hero's new max HP/LP with their own card (r6 P2-6; r8, r9 P2-2)
 lda #1
 jsr VpGainHpLp
 jsr BtDrawStatus
 lda #SFX_LEVELUP
 ldx #0
 jsl SpcSfx
 jsr VpPromptWait         ; until A/B (playtest p04 #4)
 rts

; Wait for A/B with a blinking down arrow in the panel's bottom-right cell (col 29, row 8: canvas tile 195,
; right of any card text), put back to its canvas tile at the end.
VP_PROMPT_TILE = VWF_TILE0 + 6*28 + 27
VpPromptWait:
 .ai16
 phx                      ; it waits for a press (playtest p04 #4: the panel closed by itself when the jingle
 ldx #12                  ; ended, before he had read it); presses in the first 12 frames are ignored, so a tap
-
 jsr BtFrame              ; that skipped the count doesn't close the page as well
 lda bt_frame
 and #$000F
 bne ++
 lda bt_frame
 and #$0010
 jsr VpPromptCell
++
 txa
 beq +
 dex
 bra -
+
 lda pad_pressed
 and #PAD_A | PAD_B
 beq -
 lda #0
 jsr VpPromptCell
 plx
 rts
; A nonzero: the arrow, zero: the canvas tile
VpPromptCell:
 .ai16
 tay
 lda text_attr
 pha
 lda #29
 sta t0
 lda #VP_ROWS-1
 sta t1
 tya
 beq +
 lda #TEXT_ATTR
 sta text_attr
 lda #TILE_LIST_DOWN + $20
 bra ++
+
 lda #TEXT_ATTR | (VP_PROMPT_TILE & $FF00)
 sta text_attr
 lda #(VP_PROMPT_TILE & $FF) + $20
++
 jsl PrintChar
 pla
 sta text_attr
 rts

; pen y to line A, keeping vwf_x
VpLineKeepX:
 .ai16
 pha
 lda vwf_x
 sta t7
 pla
 jsr VpLine
 lda t7
 sta vwf_x
 rts

; print A at the pen (left-aligned)
VpNumHere:
 .ai16
 phy
 sta t6
 jsr MsgClear
 lda t6
 jsr MsgNum
 LPTR bt_msg, ptr0
 lda #$7E
 sta ptr0+2
 jsl VwfPrintStr
 ply
 rts

; x of each gain on its line: HP, LP (line 2), Str, Def, Mag (line 3)
VpGainX:                   ; HP LP on line 2, Str Def Mag on line 3: three columns
 .dw 24, 96, 24, 96, 168
StrVpExp:     .db "Exp", 0           ; as on the Status screen (UI r4 P2-7)
StrVpGold:    .db "Gold", 0
StrVpLv:      .db "Lv", 0
StrVpNext:    .db "Next", 0
StrVpKo:      .db "KO", 0
StrVpUp:      .db "Level up!", 0
StrVpLearned: .db "New Art: ", 0
StrPlus:   .db "+", 0
StrSpace2: .db " ", 0
GainLabels:
 .dw StrGHp, 0, StrGLp, 0, StrGStr, 0, StrGDef, 0, StrGMag, 0
StrGHp:  .db "HP", 0
StrGLp:  .db "LP", 0
StrGStr: .db "Str", 0
StrGDef: .db "Def", 0
StrGMag: .db "Mag", 0

; Battler X (party) gains bt_xp_sum, scaled by the level gap; handles
; level-ups and new arts. The gap d = member level - bt_avg_lv: full XP up to
; d = +2, then XpGapScale (80/55/35/20/10%) for d = 3..7+, so farming a zone the
; party has outgrown stops paying (economy review r1, P1-1).
BtGainXp:
 .ai16
 lda b_id,x
 jsl CharOffset
 txy                     ; Y = record offset
 jsr BtXpShare
@add:
 lda chars+CHR_XP,y
 clc
 adc bt_xp_mem
 sta chars+CHR_XP,y
 lda chars+CHR_XP+2,y
 adc bt_xp_mem+2
 sta chars+CHR_XP+2,y
@check:
 lda chars+CHR_LEVEL,y
 cmp #MAX_LEVEL
 bcc +
 rts
+
 ; need = XpTable[level+1]
 inc a
 asl a
 asl a
 tax
 lda chars+CHR_XP+2,y
 cmp.l XpTable+2,x
 bcc @done
 bne @up
 lda chars+CHR_XP,y
 cmp.l XpTable,x
 bcc @done
@up:
 lda chars+CHR_LEVEL,y
 inc a
 sta chars+CHR_LEVEL,y
 ; remember stats before the level-up
 lda chars+CHR_MHP,y
 sta bt_gain
 lda chars+CHR_MLP,y
 sta bt_gain+2
 lda chars+CHR_STR,y
 sta bt_gain+4
 lda chars+CHR_DEF,y
 sta bt_gain+6
 lda chars+CHR_MAG,y
 sta bt_gain+8
 phy
 jsr BtApplyLevelStats
 ply
 ; gains = new - old
 lda chars+CHR_MHP,y
 sec
 sbc bt_gain
 sta bt_gain
 lda chars+CHR_MLP,y
 sec
 sbc bt_gain+2
 sta bt_gain+2
 lda chars+CHR_STR,y
 sec
 sbc bt_gain+4
 sta bt_gain+4
 lda chars+CHR_DEF,y
 sec
 sbc bt_gain+6
 sta bt_gain+6
 lda chars+CHR_MAG,y
 sec
 sbc bt_gain+8
 sta bt_gain+8
 ; add this level's gains to the slot's panel totals (bt_vgain + slot*10)
 phy
 lda bt_cur
 sta t0
 asl a
 asl a
 clc
 adc t0
 tax
 ldy #0
-
 lda bt_gain,y
 clc
 adc bt_vgain,x
 sta bt_vgain,x
 inx
 inx
 iny
 iny
 cpy #10
 bne -
 ply
 phy
 jsr BtLearnArts
 ply
 bra @check
@done:
 rts

; XP share (of 256) for a level gap of +3, +4, +5, +6, +7 and over (BtGainXp)
XpGapScale:
 .db 205, 141, 90, 51, 26

; Y = record offset: bt_xp_mem/+2 = this member's XP from the fight (the level-gap scale; BtGainXp, and the
; results panel's Next count-down, VpNextInit). Keeps Y.
BtXpShare:
 .ai16
 lda bt_xp_sum
 sta bt_xp_mem
 lda bt_xp_sum+2
 sta bt_xp_mem+2
 bne @r                ; 64K+ XP in one fight: never scaled
 lda chars+CHR_LEVEL,y
 sec
 sbc bt_avg_lv
 bmi @r
 cmp #3
 bcc @r
 cmp #8
 bcc +
 lda #7
+
 sec
 sbc #3
 tax
 lda.l XpGapScale,x
 and #$00FF
 sta t1
 lda bt_xp_sum
 sta t0
 phy
 jsl Mul16               ; t3:t2 = xp * scale; share = that >> 8
 ply
 lda t2
 xba
 and #$00FF
 sta t0
 lda t3
 xba
 and #$FF00
 ora t0
 bne +
 lda #1                  ; never less than 1 XP
+
 sta bt_xp_mem
@r:
 rts

; Y = record offset (level already raised): set new max stats, raise HP/LP.
BtApplyLevelStats:
 .ai16
 ; CharStatTable + (member*50 + level-1)*16
 ldx bt_cur
 lda b_id,x
 sta t0
 lda #50
 sta t1
 jsl Mul16
 lda chars+CHR_LEVEL,y
 dec a
 clc
 adc t2
 asl a
 asl a
 asl a
 asl a
 tax
 ; hp
 lda.l CharStatTable,x
 sec
 sbc chars+CHR_MHP,y
 sta t5                  ; hp gain
 lda.l CharStatTable,x
 sta chars+CHR_MHP,y
 lda.l CharStatTable+2,x
 sec
 sbc chars+CHR_MLP,y
 sta t6                  ; lp gain
 lda.l CharStatTable+2,x
 sta chars+CHR_MLP,y
 lda.l CharStatTable+4,x
 sta chars+CHR_STR,y
 lda.l CharStatTable+6,x
 sta chars+CHR_DEF,y
 lda.l CharStatTable+8,x
 sta chars+CHR_MAG,y
 lda.l CharStatTable+10,x
 sta chars+CHR_RES,y
 lda.l CharStatTable+12,x
 sta chars+CHR_AGI,y
 lda.l CharStatTable+14,x
 sta chars+CHR_LUCK,y
 ; battler hp/lp follow
 ldx bt_cur
 lda b_hp,x
 clc
 adc t5
 sta b_hp,x
 lda b_mhp,x
 clc
 adc t5
 sta b_mhp,x
 lda b_lp,x
 clc
 adc t6
 sta b_lp,x
 lda b_mlp,x
 clc
 adc t6
 sta b_mlp,x
 rts

; Teach arts whose learn level equals the member's new level.
BtLearnArts:
 .ai16
 ldx bt_cur
 lda b_id,x
 jsl CharOffset
 stx t6                  ; record offset
 stz t5                  ; art index
@art:
 lda t5
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_USER,x
 and #$00FF
 ldx bt_cur
 cmp b_id,x
 bne @next
 ldx t5
 lda.l ArtLevel,x
 and #$00FF
 ldy t6
 cmp chars+CHR_LEVEL,y
 bne @next
 lda t5
 pha
 ldx bt_cur
 lda b_id,x
 tax
 pla
 jsl LearnArt            ; A = art, X = member (clobbers t6/t7)
 ; note it for the victory panel (bt_varts + slot*6, up to 3)
 ldx bt_cur
 lda bt_vnart,x
 cmp #3
 bcs +
 asl a
 sta t0
 txa
 asl a
 clc
 adc bt_cur              ; slot*2*3 = slot*6
 adc t0
 tay
 lda t5
 sta bt_varts,y
 inc bt_vnart,x
+
 ldx bt_cur
 lda b_id,x
 jsl CharOffset
 stx t6
@next:
 inc t5
 lda t5
 cmp #NUM_PARTY_ARTS
 bcc @art
 rts

BtDefeat:
 .ai16
 jsr MsgClear
 LPTR StrDefeat, ptr0
 jsr MsgStr
 jsr MsgShow
 lda #SONG_NONE
 jsl SpcPlaySong
 lda #120
 jsr BtWait
 rts

; Write HP/LP/status back to the character records.
BtWriteBack:
 .ai16
 ldx #0
@p:
 lda b_flags,x
 and #BF_PRESENT
 beq @next
 phx
 lda b_id,x
 jsl CharOffset
 txy
 plx
 lda b_hp,x
 sta chars+CHR_HP,y
 lda b_lp,x
 sta chars+CHR_LP,y
 lda b_status,x
 and #ST_POISON
 sta t0
 A8
 lda t0
 sta chars+CHR_STATUS,y
 A16
@next:
 inx
 inx
 cpx #NB_PARTY*2
 bne @p
 rts

; ---------------------------------------------------------------------------
; strings
; ---------------------------------------------------------------------------
StrAppears:  .db " appears!", 0
StrVictory:  .db "Victory!", 0
StrGot:      .db "Got ", 0
StrXpAnd:    .db " XP and ", 0
StrGold:     .db " gold.", 0
StrFound:    .db "Found ", 0
StrBang:     .db "!", 0
StrReached:  .db " reached level ", 0
StrLearned:  .db " learned ", 0
StrDefeat:   .db "The lights go out...", 0
