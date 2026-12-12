; ---------------------------------------------------------------------------
; 65816 side of the sound system: IPL upload, song streaming, commands.
; ---------------------------------------------------------------------------

; Upload the SPC image (driver + samples) through the IPL ROM and start it.
SpcBoot:
 php
 AI16
 phb
 SETDB $80
 lda #SpcImage & $ffff
 sta ptr0
 A8
 lda #^SpcImage
 sta ptr0+2
 A16
 lda #SpcImageEnd - SpcImage
 sta t0                 ; bytes remaining
 ; wait for IPL ready: $2140=$AA $2141=$BB
-
 lda APUIO0
 cmp #$BBAA
 bne -
 lda #$0400
 sta APUIO2             ; destination
 A8
 lda #$01
 sta APUIO1
 lda #$CC
 sta APUIO0
-
 cmp APUIO0
 bne -
 ldy #$0000             ; byte index within block
 ldx #$0000             ; source offset
@byte:
 lda [ptr0],y           ; y doubles as source index (image < 64K)
 sta APUIO1
 tya
 sta APUIO0
-
 cmp APUIO0
 bne -
 iny
 cpy t0
 bne @byte
 ; start execution at $0400
 A16
 lda #$0400
 sta APUIO2
 A8
 stz APUIO1
 tya
 inc a
 inc a
 bne +
 inc a
+
 sta APUIO0
 ; wait for the driver's alive marker in port 3
-
 lda APUIO3
 cmp #$4C
 bne -
 lda APUIO0
 sta spc_seq
 stz spc_song
 plb
 plp
 rtl

; Send command: A(low) = command, X = 16-bit argument (ports 2/3).
SpcCommand:
 php
 AI16
 stx APUIO2
 A8
 sta APUIO1
 lda spc_seq
 inc a
 sta spc_seq
 sta APUIO0
-
 cmp APUIO0
 bne -
 plp
 rtl

; Play song A (1-based index into SongTable; 0 = stop). Does nothing if it is
; already playing.
SpcPlaySong:
 php
 AI16
 and #$00FF
 cmp spc_song
 bne +
 plp
 rtl
+
 sta spc_song
 cmp #$0000
 bne +
 lda #$0003
 jsl SpcCommand
 plp
 rtl
+
 ; table entry: 3-byte pointer + 2-byte length
 sta t0
 asl a
 asl a
 clc
 adc t0                 ; *5
 tax
 lda SongTable,x
 sta ptr0
 lda SongTable+1,x
 sta ptr0+1
 lda SongTable+3,x
 sta t0                 ; length
 tax
 lda #$0001             ; LOAD
 jsl SpcCommand
 ; stream 3 bytes per handshake
 ldy #$0000
 A8
 lda spc_seq
 sta t1
@triple:
 lda [ptr0],y
 sta APUIO1
 iny
 lda [ptr0],y
 sta APUIO2
 iny
 lda [ptr0],y
 sta APUIO3
 iny
 lda t1
 inc a
 sta t1
 sta APUIO0
-
 cmp APUIO0
 bne -
 cpy t0
 bcc @triple
 lda t1
 sta spc_seq
 plp
 rtl

; Play sound effect A on slot X (0/1)
SpcSfx:
 php
 AI16
 and #$00FF
 sta t0
 txa
 xba
 ora t0
 tax                    ; X = slot<<8 | id  -> ports 2 (id), 3 (slot)
 lda #$0002
 jsl SpcCommand
 plp
 rtl

; Fade out music: A = speed
SpcFade:
 php
 AI16
 and #$00FF
 tax
 lda #$0004
 jsl SpcCommand
 stz spc_song
 plp
 rtl
