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
 ; LZR chunks (tools/lzr.py), decoded through $7FC000 by LzrUpload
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
 ; ch2: sky gradient straight from ROM
 lda.l BackdropTable+11,x
 sta water_cptr
 A8
 lda.l BackdropTable+13,x
 sta $4324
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
 sta $4324
@nodawn:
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
 sta water_ptr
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
