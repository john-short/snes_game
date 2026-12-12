; ---------------------------------------------------------------------------
; Reset handler and hardware initialisation. Lives in bank $80.
; ---------------------------------------------------------------------------

Reset:
 sei
 clc
 xce                 ; native mode
 jml @fast           ; continue in FastROM mirror
@fast:
 rep #$38            ; A/X/Y 16-bit, decimal off
 .ai16
 ldx #STACK_TOP
 txs
 lda #$0000
 tcd                 ; direct page = 0
 SETDB $80
 A8
 lda #$01
 sta MEMSEL          ; FastROM on
 lda #$8F
 sta INIDISP         ; forced blank
 stz NMITIMEN

 ; ---- clear PPU registers $2101-$2133 ----
 ldx #$2101
-
 stz $00,x
 inx
 cpx #$2134
 bne -
 ; scroll regs are write-twice
 ldx #BG1HOFS
-
 stz $00,x
 stz $00,x
 inx
 cpx #BG4VOFS+1
 bne -
 lda #$80
 sta VMAIN
 stz WRIO
 lda #$FF
 sta WRIO
 stz HDMAEN
 stz MDMAEN

 ; ---- clear WRAM bank $7E (except nothing is live yet) and $7F ----
 stz WMADDL
 stz WMADDM
 stz WMADDH
 lda #$08            ; fixed source, B-bus $2180
 sta DMAP0
 lda #<WMDATA
 sta BBAD0
 ldx #ZeroByte & $ffff
 stx A1T0L
 lda #^ZeroByte
 sta A1B0
 ldx #$0000          ; 64 KB
 stx DAS0L
 lda #$01
 sta MDMAEN          ; clears $7E0000-$7EFFFF
 ldx #$0000
 stx DAS0L
 sta MDMAEN          ; WRAM address continues into $7F0000-$7FFFFF

 ; ---- clear VRAM ----
 lda #$80
 sta VMAIN
 ldx #$0000
 stx VMADDL
 lda #$09            ; fixed source, 2 regs write once ($2118/$2119)
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 ldx #ZeroByte & $ffff
 stx A1T0L
 lda #^ZeroByte
 sta A1B0
 ldx #$0000
 stx DAS0L
 lda #$01
 sta MDMAEN

 ; ---- clear CGRAM ----
 stz CGADD
 lda #$0A            ; fixed source, 1 reg write twice
 sta DMAP0
 lda #<CGDATA
 sta BBAD0
 ldx #512
 stx DAS0L
 lda #$01
 sta MDMAEN

 ; ---- init engine state ----
 jsl OamClear
 lda #$8F
 sta inidisp_shadow
 A16
 lda #$1234
 sta rng_state
 lda #$5678
 sta rng_state+2
 A8
 lda #$81            ; NMI on, joypad auto-read on
 sta NMITIMEN
 cli
 jml GameMain

ZeroByte:
 .db $00

; unused interrupt vectors land here
EmptyHandler:
 rti
