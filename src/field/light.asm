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
 lda light_line          ; ragged rim: odd lines reach 3 px further
 lsr a
 bcc +
 lda light_hw
 adc #2                  ; carry set: +3
 sta light_hw
+                  ; half width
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
LightHW:
 .db 60, 60, 60, 60, 60, 60, 60, 60, 59, 59, 59, 59, 59, 59, 58, 58
 .db 58, 58, 57, 57, 57, 56, 56, 55, 55, 55, 54, 54, 53, 53, 52, 51
 .db 51, 50, 49, 49, 48, 47, 46, 46, 45, 44, 43, 42, 41, 40, 39, 37
 .db 36, 35, 33, 32, 30, 28, 26, 24, 22, 19, 15, 11, 0
