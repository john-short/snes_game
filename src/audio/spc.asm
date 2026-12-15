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
 lda #SPC_IMAGE_LEN
 sta t0                 ; bytes to send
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
 cpy #$8000             ; the image continues at SpcImage2 ($A18000)
 bne +
 stz ptr0
 stz ptr0+1
 lda #^SpcImage2
 sta ptr0+2             ; [ptr0],y = $A1:0000 + $8000..
+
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
 stz spc_song_a
 stz spc_slot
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
; already playing. Field songs load into the driver's slot A and battle songs
; (#slot battle) into slot B, so asking again for the field song that slot A
; still holds resumes it where the battle interrupted it.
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
 lda spc_slot
 bne ++
 stz spc_song_a         ; slot A is stopped: nothing to resume
++
 lda #$0003
 jsl SpcCommand
 plp
 rtl
+
 ; table entry: 3-byte pointer + 2-byte length (bit 15 = slot B)
 sta t0
 asl a
 asl a
 clc
 adc t0                 ; *5
 tax
 lda SongTable+3,x
 bmi @slotb
 stz spc_slot
 lda spc_song
 cmp spc_song_a
 bne @loada
 lda #$0006             ; RESUME slot A
 jsl SpcCommand
 plp
 rtl
@loada:
 sta spc_song_a
 bra @load
@slotb:
 lda #$0001
 sta spc_slot
@load:
 lda SongTable,x
 sta ptr0
 lda SongTable+1,x
 sta ptr0+1
 lda SongTable+3,x
 pha
 and #$7FFF
 sta t0                 ; length
 plx                    ; length | slot bit -> ports 2/3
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
 lda spc_slot
 bne +
 stz spc_song_a
+
 plp
 rtl

; Fade the playing song out quickly (~0.26 s, driver fade speed $FE) and wait for it
; (16 frames): before a song change, so no cue swaps songs at full level (audio r4 P1).
SpcQuickOut:
 php
 AI16
 pha
 lda spc_song
 beq +
 lda #$00FE
 jsl SpcFade
 lda #16
 jsl WaitFrames
+
 pla
 plp
 rtl

; Play song A, fading out a different song first (SpcQuickOut). Map and script changes.
SpcSwitchSong:
 php
 AI16
 and #$00FF
 cmp spc_song
 beq +
 jsl SpcQuickOut
+
 jsl SpcPlaySong
 plp
 rtl

; Mute music voices: A = mask (bit v = MML channel v+1). Muted voices keep their
; place in the song but don't key on (driver cmd $08; the Sing verses).
SpcMute:
 php
 AI16
 and #$00FF
 tax
 lda #$0008
 jsl SpcCommand
 plp
 rtl

; Sound output: A = 0 stereo, 1 mono (driver cmd $07; Options > Sound)
SpcMono:
 php
 AI16
 and #$00FF
 tax
 lda #$0007
 jsl SpcCommand
 plp
 rtl
