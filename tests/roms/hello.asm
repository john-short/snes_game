; Minimal boot test: init, set backdrop colour, write a marker to WRAM, loop.
.org $808000
reset:
 sei
 clc
 xce
 jml @fast
@fast:
 rep #$30
 ldx #$1fff
 txs
 sep #$20
 lda #$01
 sta $420d        ; FastROM
 lda #$8f
 sta $2100        ; force blank
 stz $2121
 lda #$1f         ; red
 sta $2122
 stz $2122
 lda #$0f
 sta $2100        ; screen on, full brightness
 lda #$42
 sta $7e0010
-
 lda $7e0011
 inc a
 sta $7e0011
 bra -
nmi:
 rti

.org $80ffc0
 .db "HARNESS TEST         "
 .db $30, $02, $0b, $03, $01, $00, $00
 .dw $ffff, $0000
 .dw 0, 0, 0, 0, 0, nmi, 0, 0
 .dw 0, 0, 0, 0, 0, nmi, reset, 0
