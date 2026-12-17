; ---------------------------------------------------------------------------
; Battle backdrops (tools/art/backdrops.py): 256x224 on BG2 in palettes 5-7,
; tiles 1-639, plus two HDMA channels that the field's flood effect uses
; outside battle:
;   ch1 (mode 2 -> BG2HOFS): per-line parallax. Each line has a depth (moves
;       with a slow camera sway), a drift class (constant scroll, e.g. clouds)
;       and an optional wobble (heat haze, water). BdBuild rebuilds the table
;       in WaitFrame every frame (double buffered at BD_TBL / +$280).
;   ch2 (mode 3 -> CGADD x2, CGDATA x2): colour 0 per line from a ROM table:
;       the sky / sea / void gradient behind every transparent backdrop pixel.
; The NMI writes the ch1/ch2 table addresses from water_ptr / water_cptr, so
; battle points those at its own tables; water_on is parked in bd_wsave.
; BackdropTable entry (20 bytes): chr ptr (3, LZR), raw chr bytes (2), map ptr (3, LZR),
;   pal ptr (3), sky ptr (3), parallax ptr (3), dawn record ptr (3; 0 = none: 96 palette bytes
;   then a sky table, used once F_SIGNAL_DONE is set).
; Parallax data: 4 drift speeds, 224 depth bytes, 224 mode bytes
;   (bits 0-1 drift class, 2-3 wobble amplitude, 4-7 wobble phase step).
; ---------------------------------------------------------------------------
BD_TBL = $7E6200             ; = WATER_TBL: free while water_on is parked
BD_QTBL = $7E7000            ; the shown parallax table shifted down BD_QD lines (FxQuake; 451 bytes)
BD_SKY = $7E7200             ; a d-line sky entry, then the sky table copy (BdSkyCopy; up to $7E7667)

BtLoadBackdrop:
 .ai16
 lda battle_bg
 sta bt_backdrop
 asl a
 asl a
 sta t0
 asl a
 asl a
 clc
 adc t0                  ; *20
 tax
 ; tiles 1.. (tile 0 stays transparent for empty BG1 cells); tiles and map are
 ; LZR chunks (tools/lzr.py): unpacked under the entry wipe (BdPreStep), else decoded through $7FC000 here
 phx
 jsr BdPreUpload
 plx
 bcc @pal
 lda.l BackdropTable,x
 sta ptr0
 lda.l BackdropTable+2,x
 and #$00FF
 sta ptr0+2
 phx
 lda #VRAM_BG12_TILES + 16
 jsl LzrUpload
 plx
 ; map: 32x28 words, BG2 rows 0-27 (every visible line)
 lda.l BackdropTable+5,x
 sta ptr0
 lda.l BackdropTable+7,x
 and #$00FF
 sta ptr0+2
 phx
 lda #VRAM_BG2_MAP
 jsl LzrUpload
 plx
@pal:
 ; palettes 5-7
 lda.l BackdropTable+8,x
 sta ptr0
 lda.l BackdropTable+10,x
 and #$00FF
 sta ptr0+2
 lda #96
 sta t0
 phx
 lda #80
 jsl PaletteLoad
 plx
 ; ch2: sky gradient, copied from ROM to BD_SKY+5 below (a hit quake shifts it with the backdrop)
 lda.l BackdropTable+11,x
 sta water_cptr
 A8
 lda.l BackdropTable+13,x
 sta t6
 lda #$03                ; two registers, each written twice
 sta $4320
 lda #<CGADD
 sta $4321
 ; a dawn record (backdrops.py DAWN: palette + sky for the same tiles) once the
 ; signal is done: the fort's casemate without its stars (Ch5 r2)
 A16
 lda.l BackdropTable+19,x
 and #$00FF
 beq @nodawn
 lda #F_SIGNAL_DONE
 jsl TestFlag
 beq @nodawn
 lda.l BackdropTable+17,x
 sta ptr0
 lda.l BackdropTable+19,x
 and #$00FF
 sta ptr0+2
 lda #96
 sta t0
 phx
 lda #80
 jsl PaletteLoad
 plx
 lda.l BackdropTable+17,x
 clc
 adc #96
 sta water_cptr
 A8
 lda.l BackdropTable+19,x
 sta t6
@nodawn:
 A16
 jsr BdSkyCopy
 A8
 ; ch1: parallax table in WRAM
 lda #$02                ; one register written twice
 sta $4310
 lda #<BG2HOFS
 sta $4311
 lda #$7E
 sta $4314
 A16
 ; parallax data pointers
 lda.l BackdropTable+14,x
 sta ptr1
 lda.l BackdropTable+16,x
 and #$00FF
 sta ptr1+2
 ldy #0
 lda [ptr1],y
 sta bd_spd
 ldy #2
 lda [ptr1],y
 sta bd_spd+2
 lda ptr1
 clc
 adc #4
 sta bd_dp
 adc #224
 sta bd_mp
 A8
 lda ptr1+2
 sta bd_dp+2
 sta bd_mp+2
 A16
 ; park the field's flood effect and switch the backdrop channels on
 lda water_on
 sta bd_wsave
 stz water_on
 stz bd_tick
 stz bd_buf
 stz bd_half
 lda #1
 sta bd_on
 jsl BdBuild             ; all four quarters now: the first frame needs a whole table
 jsl BdBuild
 jsl BdBuild
 jsl BdBuild
 A8
 lda hdmaen_shadow
 ora #$06
 sta hdmaen_shadow
 A16
 rts

; The sky table (water_cptr, bank t6) to BD_SKY+5 in WRAM: FxQuake drops the backdrop d lines on a hit and
; puts a d-line entry of the top colour in front (BD_SKY), so the gradient moves with the art (FX review r21 P1-2).
BdSkyCopy:
 .ai16
 phx
 lda water_cptr
 sta ptr1
 lda t6
 and #$00FF
 sta ptr1+2
 ldy #0
 tyx
-
 lda [ptr1],y            ; a fixed 1122 bytes: the longest table (224 one-line entries + the end byte)
 sta.l BD_SKY+5,x
 iny
 iny
 inx
 inx
 cpy #1122
 bcc -
 lda #(BD_SKY+5) & $FFFF
 sta water_cptr
 A8
 lda #$7E
 sta $4324
 A16
 lda #0
 sta.l BD_QD
 sta.l BD_QKD
 plx
 rts

; A hit quake drops the whole backdrop A lines (0 = home; FxQuake, multiples of 4 so the sky's colour changes
; keep off the window-gradient lines). BG2 moves by VOFS; the two per-line HDMA tables move with it:
;   ch2 sky: a d-line entry of the top colour put in front of the WRAM copy (BD_SKY);
;   ch1 parallax: BD_QTBL = the shown table with d copies of line 0 in front (rebuilt when d or the shown table
;   changes: three MVNs, ~450 bytes). Without them a 3 px BG2 shake tore the aurora/sky edges (FX review r19),
;   and a BG1-only quake showed nothing on backdrops whose art is all on BG2 (FX review r21 P1-2).
BdQuakeShift:
 .ai16
 ldx bd_on               ; Mode 7 fights own ch1/ch2
 bne +
 rtl
+
 sta.l BD_QD
 cmp #0
 bne @shift
 lda #(BD_SKY+5) & $FFFF
 sta water_cptr
 lda.l BD_SHOW
 sta water_ptr
 rtl
@shift:
 A8
 sta.l BD_SKY            ; d lines ...
 lda #0
 sta.l BD_SKY+1
 sta.l BD_SKY+2
 lda.l BD_SKY+5+3        ; ... of the first entry's colour
 sta.l BD_SKY+3
 lda.l BD_SKY+5+4
 sta.l BD_SKY+4
 A16
 lda #BD_SKY & $FFFF
 sta water_cptr
 lda.l BD_QD
 cmp.l BD_QKD
 bne @build
 lda.l BD_SHOW
 cmp.l BD_QKS
 beq @show
@build:
 phb
 lda.l BD_QD
 asl a
 sta t6                  ; D2 = 2d bytes
 ; lines 112..223-d -> second half after the d moved-down lines
 lda.l BD_SHOW
 clc
 adc #226
 tax
 lda #(BD_QTBL+226) & $FFFF
 clc
 adc t6
 tay
 lda #224 - 1
 sec
 sbc t6
 mvn $7E,$7E
 ; lines 112-d..111 -> top of the second half
 lda.l BD_SHOW
 clc
 adc #225
 sec
 sbc t6
 tax
 ldy #(BD_QTBL+226) & $FFFF
 lda t6
 dec a
 mvn $7E,$7E
 ; lines 0..111-d -> first half after d copies of line 0
 lda.l BD_SHOW
 inc a
 tax
 lda #(BD_QTBL+1) & $FFFF
 clc
 adc t6
 tay
 lda #224 - 1
 sec
 sbc t6
 mvn $7E,$7E
 plb
 lda.l BD_SHOW
 tax
 lda.l $7E0001,x         ; line 0's value
 ldx #0
-
 sta.l BD_QTBL+1,x
 inx
 inx
 cpx t6
 bcc -
 A8
 lda #$80 | 112
 sta.l BD_QTBL
 sta.l BD_QTBL+225
 lda #0
 sta.l BD_QTBL+450
 A16
 lda.l BD_QD
 sta.l BD_QKD
 lda.l BD_SHOW
 sta.l BD_QKS
@show:
 lda #BD_QTBL & $FFFF
 sta water_ptr
 rtl

; Battle over (screen faded out): channels off, colour 0 and the flood back.
BdOff:
 .ai16
 stz bd_on
 A8
 lda hdmaen_shadow
 and #$F9
 sta hdmaen_shadow
 sta HDMAEN              ; now (forced blank), not at the next NMI: no extra frame
 stz CGADD
 lda pal_buf
 sta CGDATA
 lda pal_buf+1
 sta CGDATA
 A16
 lda bd_wsave
 sta water_on
 rts

; Rebuild the ch1 table for this frame. Called from WaitFrame: keeps off
; t0-t7 and saves X/Y.
BdBuild:
 php
 AI16
 pha
 phx
 phy
 ; 224 multiplied lines cost most of a frame (a scanline each), which with the
 ; enemy motion, effects and sprites pushed battles to 15-30 fps (and lost
 ; short presses). So the table is built a quarter at a time (56 lines a
 ; frame) into the back buffer and shown when complete: the parallax updates
 ; at 15 Hz, at the same speed (tick += 4).
 lda bd_half
 beq +
 asl a
 asl a
 asl a
 sta bd_w                ; part * 8 ...
 asl a
 asl a
 asl a
 sec
 sbc bd_w                ; ... * 7 = part * 56: first line
 tay
 lda bd_sway
 A8
 sta M7A
 xba
 sta M7A
 A16
 ldx bd_x
 jmp @line
+
 lda bd_tick
 clc
 adc #4
 and #$0FFF
 sta bd_tick
 ; drift offsets: (tick * speed) >> 4, per class
 ldx #0
-
 lda bd_tick
 A8
 sta M7A
 xba
 sta M7A
 lda bd_spd,x
 sta M7B
 A16
 lda MPYL
 lsr a
 lsr a
 lsr a
 lsr a
 phx
 pha
 txa
 asl a
 tax
 pla
 sta bd_drv,x
 plx
 inx
 cpx #4
 bne -
 ; camera sway: M7A = 2 * sine, so MPYM = sway * depth / 128
 lda bd_tick
 lsr a
 lsr a
 lsr a
 and #$003F
 tax
 lda.l BdSine,x
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 asl a
 sta bd_sway
 A8
 sta M7A
 xba
 sta M7A
 A16
 lda bd_buf
 eor #$0280
 sta bd_buf
 tax
 stz bd_ph
 ldy #0
@line:
 cpy #0
 beq @hdr
 cpy #112
 bne @nohdr
@hdr:
 A8
 lda #$80 | 112          ; repeat mode: a value every line
 sta.l BD_TBL,x
 A16
 inx
@nohdr:
 A8
 lda [bd_dp],y
 sta M7B
 A16
 lda MPYM                ; product >> 8 (signed 16)
 clc
 adc bg2_hofs
 sta bd_v
 lda [bd_mp],y
 and #$00FF
 sta bd_m
 and #$0003
 asl a
 phx
 tax
 lda bd_drv,x
 plx
 clc
 adc bd_v
 sta bd_v
 lda bd_m
 lsr a
 lsr a
 lsr a
 lsr a
 clc
 adc bd_ph
 sta bd_ph
 lda bd_m
 and #$000C
 beq @store
 asl a
 asl a
 asl a
 asl a                   ; amplitude * 64
 sta bd_w
 lda bd_tick
 lsr a
 clc
 adc bd_ph
 and #$003F
 ora bd_w
 phx
 tax
 lda.l BdWob - 64,x
 plx
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc bd_v
 sta bd_v
@store:
 lda bd_v
 sta.l BD_TBL,x
 inx
 inx
 iny
 cpy #224
 beq @last
 cpy #56
 beq @part
 cpy #112
 beq @part
 cpy #168
 beq @part
 jmp @line
@part:
 stx bd_x                ; this quarter done: the next one next frame
 inc bd_half
 bra @out
@last:
 stz bd_half
 A8
 lda #0
 sta.l BD_TBL,x
 A16
 lda bd_buf
 clc
 adc #BD_TBL & $FFFF
 sta.l BD_SHOW
 tax
 lda.l BD_QD             ; a quake shows BD_QTBL (FxQuake rebuilds it from BD_SHOW)
 bne @out
 stx water_ptr
@out:
 ply
 plx
 pla
 plp
 rtl

; 64-step sine, signed bytes (+-127)
BdSine:
 .db $00,$0C,$19,$25,$31,$3C,$47,$51,$5A,$62,$6A,$70,$75,$7A,$7D,$7E
 .db $7F,$7E,$7D,$7A,$75,$70,$6A,$62,$5A,$51,$47,$3C,$31,$25,$19,$0C
 .db $00,$F4,$E7,$DB,$CF,$C4,$B9,$AF,$A6,$9E,$96,$90,$8B,$86,$83,$82
 .db $81,$82,$83,$86,$8B,$90,$96,$9E,$A6,$AF,$B9,$C4,$CF,$DB,$E7,$F4
; wobble rows for amplitudes 1-3 (64 signed bytes each)
BdWob:
 .db 0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0
 .db 0,0,0,0,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,0,0,0
 .db 0,0,1,1,1,1,1,1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1,1,1,1,1,1,0
 .db 0,0,-1,-1,-1,-1,-1,-1,-2,-2,-2,-2,-2,-2,-2,-2,-2,-2,-2,-2,-2,-2,-2,-2,-2,-1,-1,-1,-1,-1,-1,0
 .db 0,0,1,1,1,2,2,2,2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,2,2,2,2,2,1,1,1,0
 .db 0,0,-1,-1,-1,-2,-2,-2,-2,-2,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-3,-2,-2,-2,-2,-2,-1,-1,-1,0

; ---------------------------------------------------------------------------
; LzrUpload: decode an LZR chunk list at [ptr0] (tools/lzr.py: battle backdrops
; and enemy pictures) chunk by chunk into $7FC000 and upload each chunk to VRAM
; from word address A on. Screen off (VramUploadNow). Uses t0-t7, ptr0.
; Literal runs and matches are MVN block moves (7 cycles a byte): the literal
; MVN needs the source bank in its operand, so a 4-byte stub (mvn src->$7F; rtl)
; is written at $7FFFF0 each call (lzr.CHUNK keeps chunks below it). DBR is the
; stream's bank while tokens are read (lda.w $0000,x), restored from t7 after
; each MVN (MVN leaves DBR = $7F).
; ---------------------------------------------------------------------------
LZR_BUF  = $C000                ; in bank $7F (field tilesets use it too: LoadTileset)
LZR_STUB = $7FFFF0
LZR_MINM = 4

LzrUpload:
 php
 AI16
 sta t3                         ; VRAM word address of the next chunk
 jsr BdPreHit                   ; unpacked under the entry wipe: one DMA
 bcc +
 plp
 rtl
+
 phb
 lda #$7F54                     ; mvn: opcode, destination bank $7F
 sta.l LZR_STUB
 lda ptr0+2
 and #$00FF
 sta t7
 ora #$6B00                     ; source bank, rtl
 sta.l LZR_STUB+2
 lda t7
 xba
 ora t7
 sta t7                         ; bank | bank << 8 (pei/plb/plb sets DBR)
 ldx ptr0                       ; X = stream address
@chunk:
 pei (t7)
 plb
 plb
 lda.w $0000,x
 inx
 inx
 cmp #$0000
 bne +
 jmp @end
+
 clc
 adc #LZR_BUF
 sta t2                         ; where this chunk's output ends
 ldy #LZR_BUF                   ; Y = output address in $7F
@seq:
 lda.w $0000,x                  ; token
 inx
 and #$00FF
 sta t4
 lsr a
 lsr a
 lsr a
 lsr a                          ; literal count
 beq @nolit
 cmp #15
 bne @lit
 sta t0
-
 lda.w $0000,x
 inx
 and #$00FF
 sta t1
 clc
 adc t0
 sta t0
 lda t1
 cmp #255
 beq -
 lda t0
@lit:
 dec a
 jsl LZR_STUB                   ; [X] -> $7F:Y, both advance
 pei (t7)
 plb
 plb
@nolit:
 cpy t2
 bcs @upload
 lda.w $0000,x                  ; offset
 inx
 inx
 sta t1
 lda t4
 and #$000F
 cmp #15
 bne @mlen
 sta t0
-
 lda.w $0000,x
 inx
 and #$00FF
 sta t6
 clc
 adc t0
 sta t0
 lda t6
 cmp #255
 beq -
 lda t0
@mlen:
 clc
 adc #LZR_MINM - 1              ; MVN count - 1
 sta t0
 stx t5
 tya
 sec
 sbc t1
 tax                            ; from offset bytes back
 lda t0
 mvn $7F,$7F
 ldx t5
 pei (t7)
 plb
 plb
 bra @seq
@upload:
 plb                            ; the caller's DBR for the DMA registers
 phb
 stx t6
 lda #LZR_BUF
 sta ptr0
 lda #$007F
 sta ptr0+2
 lda t2
 sec
 sbc #LZR_BUF
 sta t0
 sta t1
 lda t3
 jsl VramUploadNow
 lda t1
 lsr a
 clc
 adc t3
 sta t3
 ldx t6
 jmp @chunk
@end:
 plb
 plp
 rtl

; ---------------------------------------------------------------------------
; Backdrop preload under the entry wipe. The backdrop's LZR unpack was 7-9 of the ~20 black frames before each
; fight (FX review r16, Ch8 art r35). BdPreStart (BtTransition, before the wipe) points a resumable decoder at
; the backdrop's tiles and map; BdPreStep runs it between tokens while the wipe's frames have time (V counter
; below BDP_VMAX), or to the end (A = 1). Output: tile chunk 0 at $7FC000 (LZR_BUF, idle while no map loads),
; chunk 1 at BDP_C1, the map at BDP_MAP; BtLoadBackdrop then only DMAs them (screen off).
; ---------------------------------------------------------------------------
BDP      = $7EA7C0              ; state, in free bank $7E RAM after LOOK_BUF ($A700 + LOOK_LEN; ARCHITECTURE RAM map)
.assert LOOK_BUF + LOOK_LEN <= BDP, "LOOK_BUF runs into the backdrop preload state"
BDP_ST   = BDP+0                ; 0 none, 1 tiles, 2 map, 3 done
BDP_X    = BDP+2                ; stream address
BDP_BK   = BDP+4                ; stream bank | bank << 8
BDP_Y    = BDP+6                ; output address
BDP_END  = BDP+8                ; this chunk's output end (0 = read the next chunk's header)
BDP_K    = BDP+10               ; tile chunks started
BDP_BG   = BDP+12               ; battle_bg + 1 being preloaded (0 = none)
BDP_L0   = BDP+14               ; tile chunk 0 bytes
BDP_L1   = BDP+16               ; tile chunk 1 bytes
BDP_LM   = BDP+18               ; map bytes
BDP_MX   = BDP+20               ; map stream address
BDP_MB   = BDP+22               ; map stream bank
BDP_V0   = BDP+24               ; V counter when this step began
BDP_NB   = BDP+26               ; 1 = no time budget
BDP_LIT  = BDP+28               ; literal stub: mvn dst,src ; rtl
BDP_MAT  = BDP+32               ; match stub: mvn dst,dst ; rtl
BDP_NJ   = BDP+36               ; enemy picture jobs queued
BDP_J    = BDP+38               ; job being decoded
BDP_ED   = BDP+40               ; jobs fully decoded (LzrUpload serves these from WRAM: BdPreHit)
BDP_PA   = BDP+42               ; next free byte in region A
BDP_PB   = BDP+44               ; ... region B
BDP_E    = BDP+48               ; 8 jobs x 8 bytes: stream address, stream bank, WRAM address (bank $7E), bytes
BDP_EMAX = 8
BDP_RA   = $DF00                ; region A $7EDF00-$7EFFEF, after the map
BDP_RAE  = $FFF0
BDP_RB   = $B000                ; region B: the VWF canvas $7EB000-$7EC7FF (idle until BtDrawStatus, after the enemies)
BDP_RBE  = $C800
BDP_C1   = $7EC800              ; tile chunk 1 (backdrops are <= 20448 bytes: <= 4080 here)
BDP_MAP  = $7ED800              ; map (1792 bytes)
BDP_VMAX = 205+37               ; stop before line 205 (BdPreLine counts from vblank at 225; a token is ~10 lines at most)

BdPreStart:
 php
 AI16
 lda battle_bg
 asl a
 asl a
 sta t0
 asl a
 asl a
 clc
 adc t0                         ; *20
 tax
 lda.l BackdropTable,x
 sta.l BDP_X
 lda.l BackdropTable+2,x
 and #$00FF
 sta t0
 xba
 ora t0
 sta.l BDP_BK
 lda.l BackdropTable+5,x
 sta.l BDP_MX
 lda.l BackdropTable+7,x
 and #$00FF
 sta.l BDP_MB
 lda #0
 sta.l BDP_END
 sta.l BDP_K
 sta.l BDP_L1
 lda #1
 sta.l BDP_ST
 lda battle_bg
 inc a
 sta.l BDP_BG
 ; then the formation's enemy pictures (and their attack poses), as far as WRAM allows
 lda #0
 sta.l BDP_NJ
 sta.l BDP_J
 sta.l BDP_ED
 lda #BDP_RA
 sta.l BDP_PA
 lda #BDP_RB
 sta.l BDP_PB
 lda bt_form
 asl a
 asl a
 asl a
 asl a
 sta t2                         ; record offset
 tax
 lda.l FormationTable,x
 and #$00FF
 sta t1                         ; enemies left
@en:
 lda t1
 bne +
 plp
 rtl
+
 ldx t2
 lda.l FormationTable+4,x       ; enemy id
 and #$00FF
 asl a
 asl a
 asl a
 asl a
 asl a
 tax
 lda.l EnemyTable+EN_GFX,x
 and #$00FF
 pha
 jsr BdPreAddGfx
 pla
 asl a
 tax
 lda.l EnemyPoseTable,x         ; wind id (lo), thrust id (hi) (BtPlacePoses)
 pha
 and #$00FF
 beq +
 jsr BdPreAddGfx
 lda 1,s
 xba
 and #$00FF
 jsr BdPreAddGfx
+
 pla
 lda t2
 clc
 adc #3
 sta t2
 dec t1
 bra @en

; A = enemy picture id: queue its LZR tiles for the preload unless queued, the table is full or WRAM is.
; Keeps t1, t2.
BdPreAddGfx:
 .ai16
 asl a
 asl a
 asl a
 asl a
 tax
 lda.l EnemyGfxTable,x
 sta t4
 lda.l EnemyGfxTable+2,x
 and #$00FF
 sta t5
 lda.l EnemyGfxTable+3,x
 sta t6                         ; bytes
 lda.l BDP_NJ
 cmp #BDP_EMAX
 bcs @no
 asl a
 asl a
 asl a
 sta t7                         ; new entry's offset
 ldx #0
-
 cpx t7
 bcs @new
 lda.l BDP_E,x
 cmp t4
 bne +
 lda.l BDP_E+2,x
 cmp t5
 beq @no                        ; already queued
+
 txa
 clc
 adc #8
 tax
 bra -
@new:
 lda.l BDP_PA
 clc
 adc t6
 bcs @tryb
 cmp #BDP_RAE
 bcs @tryb
 lda.l BDP_PA
 sta t3
 clc
 adc t6
 sta.l BDP_PA
 bra @put
@tryb:
 lda.l BDP_PB
 clc
 adc t6
 bcs @no
 cmp #BDP_RBE + 1
 bcs @no
 lda.l BDP_PB
 sta t3
 clc
 adc t6
 sta.l BDP_PB
@put:
 ldx t7
 lda t4
 sta.l BDP_E,x
 lda t5
 sta.l BDP_E+2,x
 lda t3
 sta.l BDP_E+4,x
 lda t6
 sta.l BDP_E+6,x
 lda.l BDP_NJ
 inc a
 sta.l BDP_NJ
@no:
 rts

; LzrUpload's shortcut: [ptr0] was decoded under the wipe (job < BDP_ED): one DMA from WRAM to VRAM word
; address t3. Carry set = done.
BdPreHit:
 .ai16
 lda.l BDP_ED
 beq @no
 ldx #0
 ldy #0
-
 lda.l BDP_E,x
 cmp ptr0
 bne +
 lda ptr0+2
 and #$00FF
 cmp.l BDP_E+2,x
 bne +
 lda.l BDP_E+6,x
 sta t0
 lda.l BDP_E+4,x
 sta ptr0
 lda #$007E
 sta ptr0+2
 lda t3
 jsl VramUploadNow
 sec
 rts
+
 txa
 clc
 adc #8
 tax
 iny
 tya
 cmp.l BDP_ED
 bcc -
@no:
 clc
 rts

; A = current V counter (0-261). Long addresses: DBR may be a ROM bank here.
BdPreLine:                      ; the V counter counted from vblank's start: 225-261 -> 0-36, 0-224 -> 37-261
 A8                             ; (a step that starts right after NMI, in vblank, keeps the whole frame: on dark
 lda.l $002137                  ; maps the wipe's steps all began at line 232 and decoded nothing, review r17)
 lda.l $00213F                  ; reset the OPVCT byte flip-flop
 lda.l $00213D
 xba
 lda.l $00213D
 and #$01
 xba
 A16
 cmp #225
 bcc +
 sbc #225
 rts
+
 adc #37
 rts

BdPreStep:
 php
 AI16
 phb
 sta.l BDP_NB
 jsr BdPreLine
 sta.l BDP_V0
@top:
 lda.l BDP_ST
 dec a
 cmp #3                         ; stage 1 (tiles), 2 (map) or 3 (enemy pictures)
 bcc +
 jmp @out
+
 lda.l BDP_BK
 sta t7
 lda.l BDP_X
 tax
 lda.l BDP_END
 beq +
 jmp @resume
+
 pei (t7)                       ; a new chunk: its header is its output length, 0 = the stream's end
 plb
 plb
 lda.w $0000,x
 inx
 inx
 cmp #$0000
 bne @hdr
 lda.l BDP_ST
 cmp #3
 beq @jobdone
 inc a
 sta.l BDP_ST
 cmp #2
 bne @jobstart                  ; 3: the enemy pictures
 lda.l BDP_MX
 sta.l BDP_X
 lda.l BDP_MB
 sta t0
 xba
 ora t0
 sta.l BDP_BK
 bra @top
@jobdone:
 lda.l BDP_J
 inc a
 sta.l BDP_J
 sta.l BDP_ED
@jobstart:
 lda.l BDP_J
 cmp.l BDP_NJ
 bcc +
 lda #4                         ; all done
 sta.l BDP_ST
 jmp @top
+
 asl a
 asl a
 asl a
 tax
 lda.l BDP_E,x
 sta.l BDP_X
 lda.l BDP_E+2,x
 sta t0
 xba
 ora t0
 sta.l BDP_BK
 lda.l BDP_E+4,x
 sta.l BDP_Y
 lda #0
 sta.l BDP_END
 jmp @top
@hdr:
 sta t0                         ; output bytes
 lda.l BDP_ST
 cmp #3
 bne +
 lda.l BDP_Y                    ; a picture's chunks follow each other
 tay
 lda #$007E
 bra @dset
+
 cmp #2
 beq @dmap
 lda.l BDP_K
 inc a
 sta.l BDP_K
 cmp #1
 bne @dc1
 lda t0
 sta.l BDP_L0
 ldy #LZR_BUF
 lda #$007F
 bra @dset
@dc1:
 lda t0
 sta.l BDP_L1
 ldy #BDP_C1 & $FFFF
 lda #$007E
 bra @dset
@dmap:
 lda t0
 sta.l BDP_LM
 ldy #BDP_MAP & $FFFF
 lda #$007E
@dset:
 sta t1                         ; output bank
 xba
 ora #$0054                     ; mvn, destination bank
 sta.l BDP_LIT
 sta.l BDP_MAT
 lda t7
 and #$00FF
 ora #$6B00                     ; source bank (the stream's), rtl
 sta.l BDP_LIT+2
 lda t1
 ora #$6B00                     ; source bank (the output's), rtl
 sta.l BDP_MAT+2
 tya
 clc
 adc t0
 sta.l BDP_END
 bra @seq0
@resume:
 lda.l BDP_Y
 tay
@seq0:
 lda.l BDP_END
 sta t2
 pei (t7)
 plb
 plb
@seq:
 lda.l BDP_NB                   ; out of time: stop between tokens
 bne +
 jsr BdPreLine
 cmp.l BDP_V0
 bcc @save                      ; past the frame's end
 cmp #BDP_VMAX
 bcs @save
+
 lda.w $0000,x                  ; token (as LzrUpload)
 inx
 and #$00FF
 sta t4
 lsr a
 lsr a
 lsr a
 lsr a
 beq @nolit
 cmp #15
 bne @lit
 sta t0
-
 lda.w $0000,x
 inx
 and #$00FF
 sta t1
 clc
 adc t0
 sta t0
 lda t1
 cmp #255
 beq -
 lda t0
@lit:
 dec a
 jsl BDP_LIT
 pei (t7)
 plb
 plb
@nolit:
 cpy t2
 bcs @chunkend
 lda.w $0000,x                  ; offset
 inx
 inx
 sta t1
 lda t4
 and #$000F
 cmp #15
 bne @mlen
 sta t0
-
 lda.w $0000,x
 inx
 and #$00FF
 sta t6
 clc
 adc t0
 sta t0
 lda t6
 cmp #255
 beq -
 lda t0
@mlen:
 clc
 adc #LZR_MINM - 1
 sta t0
 stx t5
 tya
 sec
 sbc t1
 tax
 lda t0
 jsl BDP_MAT
 ldx t5
 pei (t7)
 plb
 plb
 bra @seq
@chunkend:
 lda #0
 sta.l BDP_END
 txa
 sta.l BDP_X
 tya
 sta.l BDP_Y
 jmp @top
@save:
 txa
 sta.l BDP_X
 tya
 sta.l BDP_Y
@out:
 plb
 plp
 rtl

; BtLoadBackdrop's fast path: finish the preload, DMA the tiles and map (screen off). Carry clear = done,
; set = no preload for this backdrop (decode as before).
BdPreUpload:
 .ai16
 lda.l BDP_BG
 dec a
 cmp battle_bg
 beq +
 sec
 rts
+
 lda #1
 jsl BdPreStep
 lda #0
 sta.l BDP_BG                   ; spent
 lda #LZR_BUF
 sta ptr0
 lda #$007F
 sta ptr0+2
 lda.l BDP_L0
 sta t0
 lda #VRAM_BG12_TILES + 16
 jsl VramUploadNow
 lda.l BDP_K
 cmp #2
 bcc +
 lda #BDP_C1 & $FFFF
 sta ptr0
 lda #$007E
 sta ptr0+2
 lda.l BDP_L1
 sta t0
 lda.l BDP_L0
 lsr a
 clc
 adc #VRAM_BG12_TILES + 16
 jsl VramUploadNow
+
 lda #BDP_MAP & $FFFF
 sta ptr0
 lda #$007E
 sta ptr0+2
 lda.l BDP_LM
 sta t0
 lda #VRAM_BG2_MAP
 jsl VramUploadNow
 clc
 rts
