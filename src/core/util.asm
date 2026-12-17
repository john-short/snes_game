; ---------------------------------------------------------------------------
; Utility routines: OAM, random numbers, math, memory, fades.
; All are called with jsl and preserve P.
; ---------------------------------------------------------------------------

; Hide all sprites and reset the allocation index.
OamClear:
 php
 AI16
 ldx #$0000
 lda #$F000          ; x=0 low, y=$F0 (offscreen); tile/attr left as they are
-
 sta oam_buf,x       ; 8 entries a pass (this ran ~19 lines a frame in battle)
 sta oam_buf+4,x
 sta oam_buf+8,x
 sta oam_buf+12,x
 sta oam_buf+16,x
 sta oam_buf+20,x
 sta oam_buf+24,x
 sta oam_buf+28,x
 txa
 clc
 adc #32
 tax
 lda #$F000          ; the index math above took A: reload it, or entries 8+ get x=32n, y=0/1 and
 cpx #512            ; their old tiles show along the top edge (the "stray feet", Ch7 art review r2)
 bne -
 ldx #$0000
-
 stz oam_hi,x
 inx
 inx
 cpx #32
 bne -
 stz oam_index
 plp
 rtl

; Put one sprite. In: t0 = x (16-bit signed), t1 = y (low byte used),
; t2 = tile number (9 bits) | attributes in high byte (vhoopppN),
; A (low bit) = 1 for large size. Skips when OAM is full or offscreen.
OamPut:
 php
 AI16
 phx
 phy
 and #$0001
 asl a
 sta oam_size        ; size bit, already in place (bit 1)
 ldx oam_index
 cpx #512
 bcs @full
 lda t0
 cmp #256
 bcc @onscreen
 cmp #-32
 bcc @full           ; far right or far left: skip
@onscreen:
 A8
 lda t0
 sta oam_buf,x
 lda t1
 sta oam_buf+1,x
 A16
 lda t2
 sta oam_buf+2,x
 ; high table: byte n/4 gets (size<<1 | x8) << (n%4)*2, from a table (no shift loop).
 ; Small and on screen: both bits 0, which OamClear already left (most shadows/digits)
 lda t0+1
 and #$0001
 ora oam_size
 beq @next
 sta oam_x8
 txa
 lsr a
 lsr a
 lsr a
 lsr a
 tay                 ; byte index
 txa
 and #$000C          ; (n%4)*4
 ora oam_x8
 tax
 A8
 lda.l OamHiBits,x
 ora oam_hi,y
 sta oam_hi,y
 A16
@next:
 lda oam_index
 clc
 adc #4
 sta oam_index
@full:
 ply
 plx
 plp
 rtl

; (n%4)*4 + bits -> bits << (n%4)*2
OamHiBits:
 .db $00,$01,$02,$03, $00,$04,$08,$0C, $00,$10,$20,$30, $00,$40,$80,$C0

; Return a 16-bit pseudo random number in A (xorshift16). Preserves X/Y.
Rand:
 php
 A16
 lda rng_state
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 eor rng_state
 sta rng_state
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 eor rng_state
 sta rng_state
 xba
 and #$FF00
 eor rng_state
 sta rng_state
 plp
 rtl

; A = random number in [0, A) for A in 1..255 (16-bit A on return, any size in)
RandRange:
 php
 AI16
 and #$00FF
 sta t7
 jsl Rand
 A8
 sta WRMPYA
 lda t7
 sta WRMPYB
 nop
 nop
 nop
 nop
 A16
 lda RDMPYL
 xba
 and #$00FF
 plp
 rtl

; RandFx / RandRangeFx: the same generator on a second state word (rng_state+2) for
; looks only (battle FX particles, NPC wander, storm flashes, title embers). Game
; logic (encounters, battle rolls, drops) keeps Rand, so a new effect or a changed
; animation never shifts a fight's outcome (docs/WORKFLOW.md "Deterministic tests").
RandFx:
 php
 A16
 lda rng_state+2
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 eor rng_state+2
 sta rng_state+2
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 eor rng_state+2
 sta rng_state+2
 xba
 and #$FF00
 eor rng_state+2
 sta rng_state+2
 plp
 rtl

; RandRange on the looks-only stream (see RandFx): (16-bit A on return, any size in)
RandRangeFx:
 php
 AI16
 and #$00FF
 sta t7
 jsl RandFx
 A8
 sta WRMPYA
 lda t7
 sta WRMPYB
 nop
 nop
 nop
 nop
 A16
 lda RDMPYL
 xba
 and #$00FF
 plp
 rtl

; 16x16 -> 32 bit unsigned multiply: t0 * t1 -> t2 (low), t3 (high)
Mul16:
 php
 AI16
 phx
 stz t2
 stz t3
 lda t0
 sta t4
 stz t5              ; t5:t4 = shifted multiplicand
 lda t1
 sta t6
 ldx #16
@loop:
 lsr t6
 bcc @skip
 lda t2
 clc
 adc t4
 sta t2
 lda t3
 adc t5
 sta t3
@skip:
 asl t4
 rol t5
 dex
 bne @loop
 plx
 plp
 rtl

; 16/16 unsigned divide: t0 / t1 -> t0 quotient, t2 remainder
Div16:
 php
 AI16
 phx
 stz t2
 lda t1
 beq @divzero
 cmp #256
 bcs @soft
 ; divisor < 256: the hardware divider (16 cycles; the shift loop cost ~400,
 ; and battle damage digits divide by 10 per digit per popup every frame:
 ; Archive fights lagged 10-15%, FX review r4)
 lda t0
 sta WRDIVL
 A8
 lda t1
 sta WRDIVB
 A16
 nop                      ; 16 cycles: 8 nops + the loads
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 lda RDDIVL
 sta t0
 lda RDMPYL               ; remainder
 sta t2
 plx
 plp
 rtl
@soft:
 ldx #16
@loop:
 asl t0
 rol t2
 lda t2
 sec
 sbc t1
 bcc @skip
 sta t2
 inc t0
@skip:
 dex
 bne @loop
 plx
 plp
 rtl
@divzero:
 lda #$FFFF
 sta t0
 plx
 plp
 rtl

; Copy t0 bytes from [ptr0] to [ptr1] (both 24-bit). Max 64K.
MemCopyLong:
 php
 AI16
 phy
 ldy #$0000
 lda t0
 beq @done
 A8
@loop:
 lda [ptr0],y
 sta [ptr1],y
 iny
 cpy t0
 bne @loop
@done:
 ply
 plp
 rtl

; Fade screen in over 16 steps (one per A frames... fixed 2 frames per step)
FadeIn:
 php
 A8
 lda narr_mode           ; narration over black: blank, relight every layer
 beq +
 stz narr_mode
 lda #$80
 sta inidisp_shadow
 jsl WaitFrame
 lda #$17
 sta tm_shadow
+
 lda inidisp_shadow
 cmp #$0F
 bne +
 plp                     ; already fully lit (a script faded in early)
 rtl
+
 lda #$00
-
 sta inidisp_shadow
 pha
 lda #2
 jsl WaitFrames
 lda #1                  ; the whole palette again each step while it is still dark: on the first display frame
 sta pal_dirty           ; after a map load something wrote stray CGRAM colours (ep_veil after the flooded ep_road
 pla                     ; came up green for 300 frames, cutscene review r9), and nothing re-uploaded them
 inc a
 cmp #$10
 bne -
 lda #$0F
 sta inidisp_shadow
 jsl WaitFrame
 plp
 rtl

FadeOut:
 php
 jsl ClockTickOff        ; the Deep Clock's tick HDMA would hold lines at full brightness (clockfx.asm)
 A8
 lda inidisp_shadow      ; already blanked (a script faded out): nothing to fade
 bpl +
 plp
 rtl
+
 lda #$0F
-
 sta inidisp_shadow
 pha
 lda clk_bsv             ; the Deep Clock's lit dial (clockfx HandBloom) fades slowly: 96 frames, not 30
 bne +                   ; (Ch8 art r19-r21); clk_bsv is 0 off the heart and until the hands strike
 lda #2
 bra ++
+
 jsr FadeEmber
 lda inidisp_shadow       ; art r34 (the last steps read muddy brown) took the three darkest steps to 3 frames;
 and #$0F                 ; art r35 (8, 2, 4 frames read as a drop to black, 3/3): 7 frames
 xba                      ; (clear B: X may be 16-bit here)
 lda #0
 xba
 tax                      ; a step, 8 at the two darkest (art r35 A/B: dark steps must linger), FadeTailF
 lda.l FadeTailF,x
++
 jsl WaitFrames
 pla
 dec a
 bpl -
 lda #$80
 sta inidisp_shadow
 jsl WaitFrame
 plp
 rtl

FadeTailF: .db 4, 8, 8, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7   ; frames per step of the Deep Clock fade, by brightness

; Ch8 art r21 (the lit dial's fade passed through olive-khaki: dark amber reads olive): each step of the Deep Clock's
; slow fade takes one off the green and blue every second step of the dial's bloom colours, so the gold cools to ember brown as it
; darkens. Called from FadeOut (A8).
FadeEmber:
 jsr FadeEmberPale
 lda inidisp_shadow       ; every fourth step (one a step went rust red by half way; every second step still ended
 and #3                   ; blood red, art r23: gold -> amber -> black; r25: every step in the last four ended red)
 cmp #1
 beq +
 rts
+
 php
 AI16
 ldy #0                   ; the bloom's colours (clockfx BloomTab): the walls' dithered greys showed a red checker
-                         ; when the whole of palettes 6-7 warmed (r21 A/B)
 tyx
 lda.l BloomTab,x
 and #$00FF
 asl a
 tax
 lda pal_buf,x
 and #$001F               ; bright colours only while the screen is still bright (art r23: the dark ground losing
 cmp #20                  ; green went dark red against the still-gold rim, a disc); in the tail all of them
 bcs +                    ; (art r24: the untouched ground drifted khaki as the gold went out)
 lda inidisp_shadow
 and #$000F
 cmp #7
 bcs @skip
+
 jsr EmberOne
@skip:
 iny
 iny
 iny
 iny
 cpy #BLOOM_N * 4
 bne -
 ldx #128 * 2             ; and the sprites (art r24: the party went grey before the dial did)
-
 jsr EmberOne
 inx
 inx
 cpx #256 * 2
 bne -
 A8
 lda #1
 sta pal_dirty
 plp
 rts

; Art r27 (the lit dial's pale gold lines dimmed along their own hue, (22,20,11) g/r 0.82, and read khaki mid-fade):
; every step, each bloom colour whose green is over 3/4 of its red loses one green and one blue, so the pale golds
; turn amber as they darken and stop there (the r25 every-step ember on all of them ended red).
FadeEmberPale:
 php
 AI16
 ldy #0
-
 tyx
 lda.l BloomTab,x
 and #$00FF
 asl a
 tax
 lda pal_buf,x
 and #$001F
 jsr PaleT2               ; 3 red (2.5 in the dark tail)
 lda pal_buf,x
 and #$03E0
 lsr a
 lsr a
 lsr a                    ; green * 4
 cmp t2
 bcc +
 beq +
 lda pal_buf,x
 sec
 sbc #$0020               ; green - 1 (it is over 3/4 red, so not 0)
 sta pal_buf,x
 and #$7C00
 beq +
 lda pal_buf,x
 sec
 sbc #$0400               ; blue - 1
 sta pal_buf,x
+
 lda inidisp_shadow       ; art r36: in the dark tail the dial's colours lose their blue (a last blue 1 read
 and #$000F               ; dusty rose-brown at brightness 2 once the green came down)
 cmp #6
 bcs +
 lda pal_buf,x
 and #$83FF
 sta pal_buf,x
+
 iny
 iny
 iny
 iny
 cpy #BLOOM_N * 4
 bne -
 ldx #2                   ; art r28 (the minute hand's white edge dimmed neutral, grey-olive, 2/3): the bright
-                         ; sprite colours too (red 16 and up: the hand's white and gold, not the party's blues);
                          ; art r31 (the lamp heads' brass went khaki at the end, 1/3): and the background's, all
                          ; but the dial's own (BloomSkip: those are BloomTab's, done above)
 cpx #128 * 2
 bcs +
 phx
 txa
 lsr a
 tax
 lda.l BloomSkip,x
 plx
 and #$00FF
 bne @onext
+
 lda pal_buf,x
 and #$001F
 cmp #16
 bcc @onext
 jsr PaleT2               ; 3 red (2.5 in the dark tail)
 lda pal_buf,x            ; art r31 (the hand's pale edge dimmed rose-taupe, hue 13, while the dial lines stayed
 and #$7C00               ; amber, 2/3): blue drops 2 a step while it is over half the green, so pale colours
 xba                      ; end amber like the dial
 lsr a
 lsr a
 asl a
 asl a                    ; art r33 (the edge still dimmed grey-khaki next to the gold, hue 33 sat 0.71 vs 36/0.89,
 sta t3                   ; 3/3): 4 blue, so pale colours keep losing blue down to a quarter of the green, as gold
 lda pal_buf,x
 and #$03E0
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a                    ; green
 cmp t3
 bcs @ogreen
 lda pal_buf,x
 and #$7C00
 cmp #$0800
 bcc +
 lda pal_buf,x
 sec
 sbc #$0800               ; blue - 2
 sta pal_buf,x
 bra @ogreen
+
 lda pal_buf,x
 and #$83FF               ; blue 0
 sta pal_buf,x
@ogreen:
 lda pal_buf,x
 and #$03E0
 lsr a
 lsr a
 lsr a                    ; green * 4
 cmp t2
 bcc @onext
 beq @onext
 lda pal_buf,x
 sec
 sbc #$0020               ; green - 1
 sta pal_buf,x
@onext:
 inx
 inx
 cpx #256 * 2
 bne -
 A8
 lda #1
 sta pal_dirty
 plp
 rts

; FadeEmberPale's bar: t2 = 3 red (green over 3/4 of red loses one), or 2.5 red once brightness is under 6 (art r35
; review: the lines went khaki at steps 11-13, g/r 0.73 at brightness 2, 2/3), so the last steps settle amber (5/8).
; A = red (A16); uses t3.
PaleT2:
 .ai16
 sta t3
 asl a
 adc t3
 sta t2
 lda inidisp_shadow
 and #$000F
 cmp #6
 bcs +
 lda t3
 lsr a
 eor #$FFFF
 sec
 adc t2
 sta t2
+
 rts

; one off the green and blue of pal_buf colour X (A16)
EmberOne:
 .ai16
 lda pal_buf,x
 sta t0
 and #$03E0               ; green
 beq +
 sec
 sbc #$0020
+
 sta t1
 lda t0
 and #$7C00               ; blue, two a time (art r25: blue kept up with green went plum near black)
 cmp #$0800
 bcs +
 lda #$0800
+
 sec
 sbc #$0800
 ora t1
 sta t1
 lda t0
 and #$001F
 ora t1
 sta pal_buf,x
 rts

; Upload `t0` bytes from 24-bit [ptr0] to VRAM word address in A, during forced
; blank (immediate DMA, no queue). Caller must ensure the screen is off.
VramUploadNow:
 php
 AI16
 sta VMADDL
 A8
 lda #$80
 sta VMAIN
 lda #$01
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 A16
 lda ptr0
 sta A1T0L
 A8
 lda ptr0+2
 sta A1B0
 A16
 lda t0
 sta DAS0L
 A8
 lda #$01
 sta MDMAEN
 plp
 rtl

; Load t0 bytes of colours from [ptr0] into pal_buf at colour index A, mark dirty.
PaletteLoad:
 php
 AI16
 and #$00FF
 asl a
 tax
 ldy #$0000
 A8
-
 lda [ptr0],y
 sta pal_buf,x
 inx
 iny
 cpy t0
 bne -
 lda #1
 sta pal_dirty
 plp
 rtl

BitMask8: .db $01, $02, $04, $08, $10, $20, $40, $80
