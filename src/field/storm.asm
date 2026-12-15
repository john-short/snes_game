; ---------------------------------------------------------------------------
; Rain and lightning on maps with the 'storm' flag (128): Gale Rock Station.
;  - rain: STORM_DROPS 8x8 sprites (OBJ tile STORM_TILE, OBJ palette 3) fall on a
;    slant; their place comes from the frame counter and a ROM seed table, so
;    there's no per-drop RAM. The camera offset is folded in, so the rain
;    stays put in the world while the player walks and only falls.
;  - lightning: every 3-8 s, a double flash of fixed-colour ADD on BG1, BG2,
;    sprites and backdrop (COLDATA white, decaying), and a storm crack.
; OBJ palette 3 is the last sprite palette slot; SprPalSlot keeps it free on
; storm maps (shares slot 6 instead).
; ---------------------------------------------------------------------------
STORM_TILE  = 96               ; field OBJ tiles 96+ are free (actor slots use 0-95)
STORM_DROPS = 28
STORM_PAL   = 3 << 9           ; OAM attribute: palette 3 (no colour math), priority 3
STORM_ATTR  = STORM_PAL | $3000

; Map loaded or battle over: on if the map has the 'storm' flag.
StormRestore:
 php
 AI16
 lda map_flags
 and #256               ; map flag 'storm'
 bne +
 stz storm_on
 plp
 rtl
+
 lda #1
 sta storm_on
 stz storm_f
 lda #200
 sta storm_t
 ; the drop tile
 lda #VRAM_OBJ_TILES + STORM_TILE * 16
 sta dmaq_arg_vaddr
 lda #StormChr & $FFFF
 sta dmaq_arg_src
 lda #^StormChr
 sta dmaq_arg_src+2
 lda #64                 ; two tiles: streak, short streak
 sta dmaq_arg_len
 jsl DmaQueueVram
 ; its colours: OBJ palette 3, colours 1-3
 lda #StormPal & $FFFF
 sta ptr0
 lda #^StormPal
 sta ptr0+2
 lda #6
 sta t0
 lda #128 + 48 + 1
 jsl PaletteLoad
 plp
 rtl

; Every field frame (after DrawActors, before WaitFrame).
StormTick:
 php
 AI16
 lda storm_on
 bne +
 plp
 rtl
+
 ; ---- rain ----
 ldx #0
@drop:
 phx
 ; x = seed_x - t*2 + cam_x/2 ... rain stays in the world: subtract the camera
 lda frame_count
 asl a
 eor #$FFFF
 inc a
 clc
 adc.l StormSeedX,x
 sec
 sbc cam_x
 and #$00FF
 sta t0
 lda frame_count
 asl a
 asl a
 asl a                   ; 8 px a frame down
 clc
 adc.l StormSeedY,x
 sec
 sbc cam_y
 and #$00FF
 cmp #224
 bcs @skip
 sta t1
 txa
 lsr a
 and #$0001
 clc
 adc #STORM_TILE | STORM_ATTR
 sta t2
 lda #0
 jsl OamPut
@skip:
 plx
 inx
 inx
 cpx #STORM_DROPS*2
 bcc @drop
 ; ---- lightning ----
 lda st_lb_on            ; (not over a cutscene's lighthouse beam: it owns the colour math)
 beq +
 plp
 rtl
+
 lda storm_f
 beq @wait
 dec storm_f
 lda storm_f
 tax
 lda.l StormFlash,x
 and #$00FF
 A8
 beq @dark
 ora #$E0                ; all three channels
 sta coldata_shadow
 stz cgwsel_shadow
 lda #$33                ; add: BG1 BG2 OBJ backdrop
 sta cgadsub_shadow
 lda hw_mode             ; a lamp's glow (hwfx.asm): its colour channels off for the flash
 beq +
 lda hdmaen_shadow
 and #$9F
 sta hdmaen_shadow
+
 plp
 rtl
@dark:
 lda #$E0
 sta coldata_shadow
 stz cgadsub_shadow
 lda hw_mode
 beq +
 jsl HwCmRegsL           ; the glow back
+
 plp
 rtl
@wait:
 .a16
 dec storm_t
 bne @done
 lda #200
 jsl RandRangeFx
 clc
 adc #180
 sta storm_t
 lda #STORM_FLASH_LEN
 sta storm_f
 lda #SFX_STORM
 ldx #0
 jsl SpcSfx
@done:
 plp
 rtl

; Flash intensity by frames left (counted down): bright, gap, bright, fade.
StormFlash:
 .db 0, 1, 1, 2, 2, 3, 3, 4, 5, 6, 0, 0, 0, 0, 5, 7   ; peak 7 of 31: +56 (early-art r3, was a near-white wash)
STORM_FLASH_LEN = 16

StormSeedX:
 .dw 12, 201, 87, 150, 33, 240, 118, 64, 179, 5, 222, 96, 140, 48, 190, 70
 .dw 255, 130, 20, 168, 104, 215, 58, 145, 2, 186, 78, 233
StormSeedY:
 .dw 0, 140, 60, 210, 30, 100, 180, 245, 80, 160, 15, 120, 200, 45, 230, 90
 .dw 170, 10, 130, 70, 250, 110, 190, 35, 150, 220, 55, 5

; two 4bpp 8x8 tiles: a long slanted streak and a short one (colours 1-3)
StormChr:
 ; tile 0: a steep streak, top right to bottom left (colour 1 tail, colour 2 head)
 .db $04,$00, $04,$00, $08,$00, $00,$08, $00,$10, $00,$10, $00,$00, $00,$00
 .db $00,$00, $00,$00, $00,$00, $00,$00, $00,$00, $00,$00, $00,$00, $00,$00
 ; tile 1: short streak
 .db $00,$00, $00,$00, $00,$00, $08,$00, $00,$08, $00,$10, $00,$00, $00,$00
 .db $00,$00, $00,$00, $00,$00, $00,$00, $00,$00, $00,$00, $00,$00, $00,$00
StormPal:
 .dw $5ECF, $7F7B, $6AF4      ; pale slate blue, near white, grey blue
