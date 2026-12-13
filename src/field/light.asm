; ---------------------------------------------------------------------------
; Lantern light for dark maps (map flag 'dark'): a circle of normal colour
; around the player, everything else darkened by subtractive colour math.
; HDMA channel 3 writes WH0/WH1 (window 1) every line from a WRAM table that
; is rebuilt each frame (double buffered); the colour window prevents colour
; math inside the circle.
; ---------------------------------------------------------------------------
LIGHT_TBL  = $7E3400       ; two 512-byte buffers
LIGHT_R    = 60
LIGHT_DARK = 8             ; fixed colour subtracted outside the light
LIGHT_RING = 7             ; width of the half-lit outer ring (lit on even frames only)
CLOUD_TBL  = $7E2800       ; cloud shadows: two $400-byte buffers ($2800, $2C00)
CLOUD_R    = 6             ; colour subtracted inside a cloud shadow (cool: more red off)
CLOUD_G    = 5
CLOUD_B    = 3

; Turn the light on or off to match the current map's flags (and re-apply a
; scripted flood on top, field/water.asm).
LightRestore:
 jsl LightRestoreCore
 jsl WaterRestore
 rtl

LightRestoreCore:
 php
 A8
 lda map_flags
 and #$04
 bne @dark
 lda #0
 jsl LightVoid           ; this map is lit: void colours back from ROM
 A8
 lda map_flags
 and #$08
 beq @off
 ; night: everything but sprites and text tinted dark blue
 lda hdmaen_shadow
 and #$F7
 sta hdmaen_shadow
 stz cgwsel_shadow
 lda #$A3                ; subtract: BG1 BG2 backdrop
 sta cgadsub_shadow
 lda #$20 | 17           ; red
 sta coldata_shadow
 lda #$40 | 13           ; green
 sta coldata2_shadow
 lda #$80 | 5            ; blue
 sta coldata3_shadow
 plp
 rtl
@dark:
 stz coldata2_shadow
 stz coldata3_shadow
 lda #$01                ; one register pair written once: WH0, WH1
 sta $4330
 lda #$26
 sta $4331
 lda #$7E
 sta $4334
 lda #$20                ; colour window = window 1
 sta WOBJSEL
 lda #$20                ; prevent colour math inside the window
 sta cgwsel_shadow
 lda #$B3                ; subtract: BG1 BG2 OBJ backdrop (not BG3 text)
 sta cgadsub_shadow
 lda #$E0 | LIGHT_DARK
 sta coldata_shadow
 lda #1
 jsl LightVoid           ; the void goes black (see LightVoid)
 jsl LightBuild
 A8
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 plp
 rtl
@off:
 lda map_flags
 and #$10
 bne @clouds
 stz coldata2_shadow
 stz coldata3_shadow
 lda hdmaen_shadow
 and #$F7
 sta hdmaen_shadow
 stz cgwsel_shadow
 stz cgadsub_shadow
 lda #$E0
 sta coldata_shadow
 plp
 rtl
@clouds:
 ; drifting cloud shadows: windows 1 and 2 from HDMA ch3 (DMAP 4: WH0-WH3
 ; every line), colour math (a small subtract) only inside the windows
 lda #$04
 sta $4330
 lda #$26
 sta $4331
 lda #$7E
 sta $4334
 lda #$A0                ; colour window = window 1 OR window 2
 sta WOBJSEL
 stz $212B               ; WOBJLOG: OR
 lda #$10                ; prevent colour math outside the colour window
 sta cgwsel_shadow
 lda #$B3                ; subtract: BG1 BG2 OBJ backdrop (not BG3 text)
 sta cgadsub_shadow
 lda #$20 | CLOUD_R
 sta coldata_shadow
 lda #$40 | CLOUD_G
 sta coldata2_shadow
 lda #$80 | CLOUD_B
 sta coldata3_shadow
 jsl LightBuild
 A8
 lda hdmaen_shadow
 ora #$08
 sta hdmaen_shadow
 plp
 rtl

; Void colours of the current tileset (TsVoidTable, tools/art/build_tilesets.py:
; up to 4 CGRAM indices per tileset, 0 = none): colours used only by the
; out-of-map wall mass. A = 1: set them black (dark maps: colour math is off
; inside the lantern circle, so otherwise the void shows as a grey disc
; around the player). A = 0: copy them back from the tileset's ROM palette
; (a lit map that shares the tileset, so no LoadTileset ran).
LightVoid:
 php
 AI16
 and #$00FF
 sta light_vm
 lda tileset_id
 asl a
 asl a
 asl a
 tax
 lda.l TilesetTable+5,x
 sta light_vp
 lda.l TilesetTable+6,x
 sta light_vp+1
 lda tileset_id
 asl a
 asl a
 tax
 lda #4
 sta light_l
-
 lda.l TsVoidTable,x
 and #$00FF
 beq +
 asl a
 tay                     ; pal_buf offset (colour * 2)
 lda #0
 ldx light_vm
 bne @set
 phy
 tya
 sec
 sbc #32                 ; the ROM palette starts at colour 16
 tay
 lda [light_vp],y
 ply
@set:
 sta pal_buf,y
 lda tileset_id          ; X was reused: recompute it
 asl a
 asl a
 clc
 adc #4
 sec
 sbc light_l
 tax
+
 inx
 dec light_l
 bne -
 A8
 lda #1
 sta pal_dirty
 plp
 rtl

; Build the window table for the player's screen position into the back
; buffer and publish it for the NMI.
LightBuild:
 php
 A8
 lda map_flags
 and #$04
 bne +
 plp
 jml CloudBuild          ; lit map with the 'clouds' flag
+
 AI16
 pha
 phx
 lda light_buf
 eor #$0200
 sta light_buf
 tax
 ; centre of the player sprite on screen
 lda actor_x
 sec
 sbc cam_x
 clc
 adc #8
 sta light_cx                  ; cx
 lda actor_y
 sec
 sbc cam_y
 clc
 adc #4
 sta light_cy                  ; cy
 ; slow lantern flicker: shrink the circle by 0-2 px
 lda frame_count
 lsr a
 lsr a
 lsr a
 and #$0007
 phx
 tax
 lda.l LightFlick,x
 and #$00FF
 plx
 sta light_fl
 stz light_line                  ; line
 A8
 lda #$80 | 112
 sta.l LIGHT_TBL,x
 A16
 inx
@line:
 lda light_line
 cmp #112
 bne +
 A8
 lda #$80 | 112
 sta.l LIGHT_TBL,x
 A16
 inx
+
 lda light_line
 sec
 sbc light_cy
 bpl +
 eor #$FFFF
 inc a
+
 cmp #LIGHT_R+1
 bcs @dark
 phx
 tax
 lda.l LightHW,x
 and #$00FF
 plx
 sec
 sbc light_fl
 bmi @dark
 sta light_hw
 ; soft rim (art review r3 G7): on odd frames the circle is LIGHT_RING px
 ; smaller, so the outer ring is lit every other frame and reads as half
 ; dark; a per-line jitter (LightRim, drifting) breaks the edge up instead
 ; of the old odd-line sawtooth
 lda frame_count
 and #$0001
 beq +
 lda light_hw
 sec
 sbc #LIGHT_RING
 bmi @dark
 sta light_hw
+
 lda frame_count
 lsr a
 lsr a
 clc
 adc light_line
 and #$001F
 phx
 tax
 lda.l LightRim,x
 and #$00FF
 plx
 clc
 adc light_hw
 sta light_hw            ; half width
 lda light_cx
 sec
 sbc light_hw
 bpl +
 lda #0
+
 cmp #256
 bcs @dark
 sta light_l                  ; left
 lda light_cx
 clc
 adc light_hw
 bmi @dark
 cmp #256
 bcc +
 lda #255
+
 xba
 ora light_l
 bra @put
@dark:
 lda #$00FF              ; left 255, right 0: empty window
@put:
 sta.l LIGHT_TBL,x
 inx
 inx
 inc light_line
 lda light_line
 cmp #224
 bne @line
 A8
 lda #0
 sta.l LIGHT_TBL,x
 A16
 lda light_buf
 clc
 adc #LIGHT_TBL & $FFFF
 sta light_ptr
 plx
 pla
 plp
 rtl

LightFlick:
 .db 0, 1, 0, 0, 2, 1, 0, 1
LightRim:                  ; per-line rim jitter (px), 32 lines, no short period
 .db 2, 3, 1, 0, 2, 4, 3, 1, 1, 2, 0, 3, 4, 2, 1, 3
 .db 0, 1, 3, 2, 4, 1, 0, 2, 3, 1, 2, 4, 0, 3, 2, 1
LightHW:
 .db 60, 60, 60, 60, 60, 60, 60, 60, 59, 59, 59, 59, 59, 59, 58, 58
 .db 58, 58, 57, 57, 57, 56, 56, 55, 55, 55, 54, 54, 53, 53, 52, 51
 .db 51, 50, 49, 49, 48, 47, 46, 46, 45, 44, 43, 42, 41, 40, 39, 37
 .db 36, 35, 33, 32, 30, 28, 26, 24, 22, 19, 15, 11, 0

; ---------------------------------------------------------------------------
; Cloud shadows (map flag 'clouds'): four soft-edged cloud shapes anchored in
; a 512x512 px field that tiles the world and drifts east 1 px every 4 frames.
; Clouds 0/2 use window 1 and 1/3 window 2; their field rows never overlap,
; so each window holds at most one cloud per line. The table (HDMA mode 4,
; 4 bytes a line: WH0 WH1 WH2 WH3) is rebuilt each frame into the back buffer.
; Shapes: tools/art/clouds.py -> CloudShapeA-C (rows of 2 lines, signed
; left/right offsets from the cloud's centre).
; Scratch: the light_* vars (the lantern and the clouds never run together).
; ---------------------------------------------------------------------------
CloudBuild:
 php
 AI16
 pha
 phx
 phy
 lda light_buf
 eor #$0400
 and #$0400
 sta light_buf
 sta light_hw                  ; table base offset
 tax
 ; clear: 2 x (header + 112 empty lines)
 A8
 lda #$80 | 112
 sta.l CLOUD_TBL,x
 sta.l CLOUD_TBL+449,x
 lda #0
 sta.l CLOUD_TBL+898,x
 A16
 inx
 ldy #224
-
 cpy #112
 bne +
 inx                           ; skip the second header
+
 lda #$00FF                    ; left 255, right 0: empty
 sta.l CLOUD_TBL,x
 sta.l CLOUD_TBL+2,x
 inx
 inx
 inx
 inx
 dey
 bne -
 A8
 lda #^CloudShapeA
 sta light_vp+2
 A16
 ldx #0                        ; cloud number * 2
@cloud:
 phx
 lda.l CloudWin,x
 sta light_fl
 lda.l CloudPtr,x
 sta light_vp
 lda frame_count
 lsr a
 lsr a
 clc
 adc.l CloudOX,x
 sec
 sbc cam_x
 and #$01FF
 cmp #384
 bcc +
 sbc #512
+
 sta light_cx
 lda.l CloudOY,x
 sec
 sbc cam_y
 and #$01FF
 cmp #448
 bcc +
 sbc #512
+
 sta light_cy
 lda light_cy
 bmi +
 cmp #224
 bcc +
 jmp @next                     ; below the screen
+
 lda [light_vp]
 and #$00FF
 sta light_l                   ; rows left
 ldy #1
@row:
 lda [light_vp],y              ; left offset (signed byte)
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 clc
 adc light_cx
 sta light_line                ; left (temp)
 iny
 lda [light_vp],y              ; right offset
 and #$00FF
 cmp #$0080
 bcc +
 ora #$FF00
+
 iny
 clc
 adc light_cx
 bmi @skip                     ; right < 0
 cmp #256
 bcc +
 lda #255
+
 xba
 sta light_vm                  ; right in the high byte
 lda light_line
 bpl +
 lda #0
+
 cmp #256
 bcs @skip                     ; left > 255
 ora light_vm
 sta light_vm                  ; window word
 lda light_cy
 jsr @put
 lda light_cy
 inc a
 jsr @put
@skip:
 inc light_cy
 inc light_cy
 dec light_l
 bne @row
@next:
 plx
 inx
 inx
 cpx #8
 beq +
 jmp @cloud
+
 lda light_buf
 clc
 adc #CLOUD_TBL & $FFFF
 sta light_ptr
 ply
 plx
 pla
 plp
 rtl
; store light_vm for screen line A (skipped off screen)
@put:
 bmi @pr
 cmp #224
 bcs @pr
 phx
 pha
 asl a
 asl a
 sec                           ; +1: the first header
 adc light_hw
 adc light_fl
 tax
 pla
 cmp #112
 bcc +
 inx                           ; past the second header
+
 lda light_vm
 sta.l CLOUD_TBL,x
 plx
@pr:
 rts

; per cloud: field position, window (0 = window 1, 2 = window 2), shape
CloudOX:
 .dw 0, 300, 150, 420
CloudOY:
 .dw 40, 170, 300, 430
CloudWin:
 .dw 0, 2, 0, 2
CloudPtr:
 .dw CloudShapeA & $FFFF, CloudShapeB & $FFFF, CloudShapeC & $FFFF, CloudShapeA & $FFFF

.include "clouds.inc"
