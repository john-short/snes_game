; ===========================================================================
;  LANTERN SEA sound driver (SPC-700)
;
;  ARAM map (soundbank.py must agree: see its constants)
;    $0000-$00EF  direct page variables      $0100-$01FF stack
;    $0200-$03FF  channel arrays, part 1     $0400-$10FF driver code + tables
;    $1100-$11FF  channel arrays, part 2     $1200-$12FF sample directory (DIR=$12)
;    $1300-$144F  instrument table (6 x 56)  $1450-$14AF sfx pointer table (48)
;    $14B0-$D7FF  samples + sfx data         $D800-$DFFF song slot A (field songs, 2 KB)
;    $E000-$E7FF  song slot B (battle songs, 2 KB)     $E800-$FFFF echo (EDL <= 3)
;
;  Two songs can be resident. Logical channels 0-7 play slot A, 10-17 slot B,
;  8-9 are the two sound-effect channels. Only one slot plays at a time; the
;  other is frozen where it stopped, so the field song resumes after a battle.
;
;  65816 protocol: write args to ports 1-3, then a new sequence number to port 0.
;  The driver echoes the sequence number on port 0 when the command is accepted.
;    cmd $01 LOAD  p2/p3 = length (p3 bit 7 set = slot B). Then 3 bytes per
;                  handshake: ports 1-3 data, port 0 = running counter
;                  (seq+1, seq+2, ...). The song starts after the last triple.
;    cmd $02 SFX   p2 = sfx id, p3 = sfx channel (0/1)
;    cmd $03 STOP  the playing slot
;    cmd $04 FADE  p2 = speed (master volume decrement per timer tick / 256)
;    cmd $05 MVOL  p2 = master music volume (0-255)
;    cmd $06 RESUME slot A where it stopped, with a short fade-in
;    cmd $07 MONO  p2 = 1: every voice centred (Options > Sound: Mono), 0: stereo
;    cmd $08 MUTE  p2 = music voices that must not key on (bit v = MML channel v+1);
;                  newly muted voices are keyed off. The Sing verses (keeper_v1).
;
;  Song header (24 bytes): +0 tempo, +1 echo delay (EDL), +2 echo feedback,
;  +3 echo volume L, +4 echo FIR preset, +5 echo volume R, +6..+21 eight
;  channel pointers (0 = unused), +22 voices sound effects may take, +23 voices
;  muted at the start (#mute; cmd $08 changes it: a muted voice keeps its place in
;  the song but never keys on, so a layer can join on its next note).
; ===========================================================================

.cpu spc700

ARRAYS2    = $1100
DIR_ADDR   = $1200
INST_TABLE = $1300
SFX_TABLE  = $1450
SONG_A     = $D800
SONG_B     = $E000
ECHO_BASE  = $E8          ; ESA page
NCH        = 18           ; 0-7 slot A, 8-9 sfx, 10-17 slot B
SFX_TEMPO  = 160

; DSP registers
DSP_VOLL = $00
DSP_VOLR = $01
DSP_PL   = $02
DSP_PH   = $03
DSP_SRCN = $04
DSP_ADSR1 = $05
DSP_ADSR2 = $06
DSP_GAIN = $07
MVOLL = $0C
MVOLR = $1C
EVOLL = $2C
EVOLR = $3C
KON   = $4C
KOFF  = $5C
FLG   = $6C
EFB   = $0D
PMON  = $2D
NON   = $3D
EON   = $4D
DIR   = $5D
ESA   = $6D
EDL   = $7D

; ch_flags bits
F_ACTIVE = $01
F_NOTE   = $02            ; a note is sounding (cleared at its gate)
F_HELD   = $08            ; held note: segments are not gated
F_UNHOLD = $10            ; the next tie is the held note's last segment
F_RING   = $20            ; instrument rings on: gates and rests don't key off
F_SLUR   = $40            ; the next note is slurred: new pitch, no key-on ($F8)

; ---------------- direct page ----------------
.virtual $0000
seqp:      .res 2      ; sequence pointer of the channel being processed
tmp0:      .res 2
tmp1:      .res 2
tmp2:      .res 2
hdr:       .res 2      ; header of the playing slot
last_seq:  .res 1
tempo:     .res 1
tempo_acc: .res 1
sfx_acc:   .res 1
ticks:     .res 1
kon_mask:  .res 1
koff_mask: .res 1
sfx_on:    .res 1      ; bit v set: voice v is owned by a sound effect
eon_mask:  .res 1
non_mask:  .res 1
flg_shadow: .res 1
steal_mask: .res 1     ; voices the playing song lends to sound effects
master:    .res 1      ; music master volume
fade_spd:  .res 1
fade_acc:  .res 1
fade_in:   .res 1      ; nonzero: master volume is rising
cur_voice: .res 1      ; voice number of channel being processed
cur_dsp:   .res 1      ; voice << 4
owned:     .res 1      ; nonzero when channel may write its voice
set_base:  .res 1      ; 0 = slot A playing, 10 = slot B
mono:      .res 1      ; nonzero: WriteVolume ignores pan (cmd $07)
mute_mask: .res 1      ; music voices that don't key on (header +23, cmd $08)
duck:      .res 1      ; music level under sound effects ($FF = full; DuckTick)
noduck:    .res 1      ; voices whose effect doesn't duck (the menu sounds, SFX 0-2)
set_end:   .res 1
load_set:  .res 1
wflag:     .res 1
sfx_slot:  .res 1
set_tempo: .res 2      ; saved tempo per slot
set_eon:   .res 2      ; saved echo-enable mask per slot
sfx_voice: .res 2      ; voice used by sfx channel 0/1
clr_pages: .res 1      ; echo buffer pages still to clear
clr_page:  .res 1
ch_timer:  .res NCH    ; ticks until next event
ch_gate:   .res NCH    ; ticks until key off
ch_flags:  .res NCH
.endv

; ---------------- absolute channel arrays ----------------
.virtual $0200
ch_ptr_lo:  .res NCH
ch_ptr_hi:  .res NCH
ch_dur:     .res NCH
ch_quant:   .res NCH
ch_inst:    .res NCH
ch_vol:     .res NCH
ch_pan:     .res NCH
ch_transp:  .res NCH
ch_pitch_lo: .res NCH
ch_pitch_hi: .res NCH
ch_vib_depth: .res NCH
ch_vib_rate: .res NCH
ch_vib_phase: .res NCH
ch_detune:  .res NCH
ch_ret_lo:  .res NCH
ch_ret_hi:  .res NCH
ch_lp_sp:   .res NCH     ; loop stack depth (0-2)
ch_lp_lo:   .res NCH*2
ch_lp_hi:   .res NCH*2
ch_lp_cnt:  .res NCH*2
ch_noise:   .res NCH     ; noise clock 0-31, $FF = off
ch_vs_tgt:  .res NCH     ; volume slide target
Arrays1End:
.endv
.virtual ARRAYS2
ch_vib_delay: .res NCH   ; 5 ms ticks from key-on to vibrato
ch_vib_wait: .res NCH
ch_sl_len:  .res NCH     ; pitch slide length (5 ms ticks), 0 = none
ch_sl_semis: .res NCH    ; pitch slide distance (signed semitones)
ch_sl_cnt:  .res NCH
ch_sl_lo:   .res NCH     ; pitch slide step per tick (signed 16)
ch_sl_hi:   .res NCH
ch_tgt_lo:  .res NCH
ch_tgt_hi:  .res NCH
ch_vs_cnt:  .res NCH     ; volume slide ticks left
ch_vs_lo:   .res NCH     ; volume slide step (signed 8.8)
ch_vs_hi:   .res NCH
ch_vol_frac: .res NCH
Arrays2End:
.endv

.org $0400
Start:
 clrp
 mov x,#$ff
 mov sp,x
 ; clear dp and channel arrays
 mov a,#0
 mov x,#0
-
 mov (x)+,a
 cmp x,#$f0
 bne -
 mov x,#0
-
 mov !$0200+x,a
 mov !$0300+x,a
 mov !ARRAYS2+x,a
 inc x
 bne -
 ; DSP init
 mov flg_shadow,#$20
 mov $f2,#FLG
 mov $f3,#$20          ; echo writes off, unmuted
 mov $f2,#KOFF
 mov $f3,#$ff
 mov $f2,#KON
 mov $f3,#0
 mov $f2,#MVOLL
 mov $f3,#$60
 mov $f2,#MVOLR
 mov $f3,#$60
 mov $f2,#EVOLL
 mov $f3,#0
 mov $f2,#EVOLR
 mov $f3,#0
 mov $f2,#EFB
 mov $f3,#0
 mov $f2,#PMON
 mov $f3,#0
 mov $f2,#NON
 mov $f3,#0
 mov $f2,#EON
 mov $f3,#0
 mov $f2,#DIR
 mov $f3,#DIR_ADDR >> 8
 mov $f2,#ESA
 mov $f3,#ECHO_BASE
 mov $f2,#EDL
 mov $f3,#0
 mov a,#0
 call WriteFir
 mov $f2,#KOFF
 mov $f3,#0
 mov master,#$ff
 mov duck,#$ff
 mov steal_mask,#$c0
 mov sfx_voice,#6
 mov sfx_voice+1,#7
 mov hdr,#SONG_A & $ff
 mov hdr+1,#SONG_A >> 8
 mov set_end,#8
 ; timer 0: 5 ms (40 x 125us)
 mov $fa,#40
 mov $f1,#$31          ; clear ports, start timer 0, IPL ROM off
 mov a,$f4
 mov last_seq,a
 mov $f4,a             ; echo current port 0 so the CPU knows we are alive
 mov $f5,#$00
 mov $f6,#$00
 mov $f7,#$4c          ; 'L' alive marker

MainLoop:
 mov a,$f4
 cmp a,last_seq
 beq @nocmd
 call Command
@nocmd:
 mov a,$fd
 beq MainLoop
 mov ticks,a
@tick:
 mov a,tempo_acc
 clrc
 adc a,tempo
 mov tempo_acc,a
 bcc @nomusic
 call MusicTick
@nomusic:
 mov a,sfx_acc
 clrc
 adc a,#SFX_TEMPO
 mov sfx_acc,a
 bcc @nosfx
 call SfxTick
@nosfx:
 call FxTick
 call EchoClearTick
 call FadeTick
 call DuckTick
 call FlushKeys
 dec ticks
 bne @tick
 bra MainLoop

; ---------------------------------------------------------------------------
Command:
 mov last_seq,a
 mov a,$f5             ; command
 cmp a,#$01
 bne @c2
 jmp CmdLoad
@c2:
 cmp a,#$02
 bne @c3
 call CmdSfx
 bra @ack
@c3:
 cmp a,#$03
 bne @c4
 call StopMusic
 bra @ack
@c4:
 cmp a,#$04
 bne @c5
 mov a,$f6
 mov fade_spd,a
 mov fade_in,#0
 bra @ack
@c5:
 cmp a,#$05
 bne @c6
 mov a,$f6
 mov master,a
 mov fade_spd,#0
 mov fade_in,#0
 bra @ack
@c6:
 cmp a,#$06
 bne @c7
 call CmdResume
 bra @ack
@c7:
 cmp a,#$07
 bne @c8
 mov a,$f6
 mov mono,a
 bra @ack
@c8:
 cmp a,#$08
 bne @ack
 mov a,$f6
 mov tmp1,a
 eor a,mute_mask
 and a,tmp1            ; newly muted
 mov tmp1+1,a
 mov a,sfx_on
 eor a,#$ff
 and a,tmp1+1          ; not while a sound effect has the voice
 or a,koff_mask
 mov koff_mask,a
 mov a,$f6
 mov mute_mask,a
@ack:
 mov a,last_seq
 mov $f4,a
 ret

; ---------------------------------------------------------------------------
; Song upload. Length in ports 2/3 (bytes; p3 bit 7 = slot B). Data arrives
; 3 bytes at a time.
CmdLoad:
 mov load_set,#0
 mov tmp0,#SONG_A & $ff
 mov tmp0+1,#SONG_A >> 8
 mov a,$f7
 bpl +
 mov load_set,#10
 mov tmp0,#SONG_B & $ff
 mov tmp0+1,#SONG_B >> 8
+
 and a,#$7f
 mov tmp1+1,a
 mov a,$f6
 mov tmp1,a            ; tmp1 = remaining length
 ; stop the slot being replaced; silence the playing one (it keeps its place)
 mov a,load_set
 call StopSet
 call SilenceMusic
 mov a,last_seq
 mov $f4,a             ; ack the command
 mov y,#0
@next:
 inc a
 mov tmp2,a            ; expected counter
@wait:
 cmp a,$f4
 bne @wait
 mov a,$f5
 mov [tmp0]+y,a
 incw tmp0
 mov a,$f6
 mov [tmp0]+y,a
 incw tmp0
 mov a,$f7
 mov [tmp0]+y,a
 incw tmp0
 mov a,tmp2
 mov $f4,a             ; ack this triple
 ; remaining -= 3
 mov a,tmp1
 setc
 sbc a,#3
 mov tmp1,a
 mov a,tmp1+1
 sbc a,#0
 mov tmp1+1,a
 bmi @done
 or a,tmp1
 beq @done
 mov a,tmp2
 bra @next
@done:
 mov a,tmp2
 mov last_seq,a
 mov a,load_set
 call Activate
 call StartSong
 ret

; A = set base (0/10): clear the active flag of its channels.
StopSet:
 mov x,a
 clrc
 adc a,#8
 mov tmp2+1,a
-
 mov a,ch_flags+x
 and a,#$fe
 mov ch_flags+x,a
 inc x
 cmp x,tmp2+1
 bne -
 ret

; Key off every voice music is using (sound effects keep theirs).
SilenceMusic:
 mov a,sfx_on
 eor a,#$ff
 or a,koff_mask
 mov koff_mask,a
 mov a,non_mask
 and a,sfx_on
 mov non_mask,a
 mov $f2,#NON
 mov $f3,a
 ret

StopMusic:
 mov a,set_base
 call StopSet
 call SilenceMusic
 ret

; A = set base (0/10): make that slot the one that plays.
Activate:
 push a
 ; save the old slot's tempo and echo mask
 mov y,#0
 mov a,set_base
 beq +
 inc y
+
 mov a,tempo
 mov !set_tempo+y,a
 mov a,eon_mask
 mov !set_eon+y,a
 pop a
 mov set_base,a
 clrc
 adc a,#8
 mov set_end,a
 mov y,#0
 mov hdr,#SONG_A & $ff
 mov hdr+1,#SONG_A >> 8
 mov a,set_base
 beq +
 inc y
 mov hdr,#SONG_B & $ff
 mov hdr+1,#SONG_B >> 8
+
 mov a,!set_tempo+y
 mov tempo,a
 mov a,!set_eon+y
 mov eon_mask,a
 mov y,#22
 mov a,[hdr]+y
 mov steal_mask,a
 inc y
 mov a,[hdr]+y
 mov mute_mask,a
 call SetupEcho
 ret

; Start the song of the playing slot from its first event.
StartSong:
 mov y,#0
 mov a,[hdr]+y
 mov tempo,a
 mov tempo_acc,#0
 mov master,#$ff
 mov fade_spd,#0
 mov fade_in,#0
 mov eon_mask,#0
 mov $f2,#EON
 mov $f3,#0
 mov x,set_base
 mov y,#6
@ch:
 mov a,[hdr]+y
 mov ch_ptr_lo+x,a
 inc y
 mov a,[hdr]+y
 mov ch_ptr_hi+x,a
 inc y
 or a,ch_ptr_lo+x
 beq @off
 mov a,#1
 mov ch_flags+x,a
 mov ch_timer+x,a
 call ResetChannel
 bra @nx
@off:
 mov a,#0
 mov ch_flags+x,a
@nx:
 inc x
 cmp x,set_end
 bne @ch
 ret

; Resume slot A where it was frozen, fading in.
CmdResume:
 mov a,set_base
 beq @r                ; already playing
 mov x,#0
-
 mov a,ch_flags+x
 and a,#F_ACTIVE
 bne @go
 inc x
 cmp x,#8
 bne -
@r:
 ret
@go:
 call SilenceMusic
 mov a,#0
 call Activate
 mov $f2,#EON
 mov $f3,eon_mask
 mov master,#0
 mov fade_in,#1
 mov fade_spd,#0
 mov x,#0
-
 call SetChannelVoice
 mov a,owned
 beq +
 mov a,ch_flags+x
 and a,#F_ACTIVE | F_NOTE
 cmp a,#F_ACTIVE | F_NOTE
 bne +
 call ProgramVoice
+
 inc x
 cmp x,#8
 bne -
 ret

; X = channel. Default channel state.
ResetChannel:
 mov a,#0
 mov ch_gate+x,a
 mov !ch_transp+x,a
 mov !ch_vib_depth+x,a
 mov !ch_vib_delay+x,a
 mov !ch_detune+x,a
 mov !ch_lp_sp+x,a
 mov !ch_inst+x,a
 mov !ch_sl_len+x,a
 mov !ch_sl_cnt+x,a
 mov !ch_vs_cnt+x,a
 mov !ch_vol_frac+x,a
 mov a,#$ff
 mov !ch_noise+x,a
 mov a,#24
 mov !ch_dur+x,a
 mov a,#7
 mov !ch_quant+x,a
 mov a,#100
 mov !ch_vol+x,a
 mov a,#10
 mov !ch_pan+x,a
 ret

; Echo setup from the playing slot's header. The echo buffer is cleared a page
; per 5 ms tick (EchoClearTick) with echo writes and volume off, so a new song
; never replays the last one's echo and no command waits for the clear.
SetupEcho:
 or flg_shadow,#$20    ; echo writes off while reconfiguring
 mov $f2,#FLG
 mov $f3,flg_shadow
 mov $f2,#EVOLL
 mov $f3,#0
 mov $f2,#EVOLR
 mov $f3,#0
 mov clr_pages,#0
 mov y,#1
 mov a,[hdr]+y
 beq @noecho
 mov $f2,#EDL
 mov $f3,a
 asl a
 asl a
 asl a
 mov clr_pages,a       ; EDL * 2 KB = EDL * 8 pages from ECHO_BASE
 mov clr_page,#ECHO_BASE
@noecho:
 mov $f2,#EON
 mov $f3,eon_mask
 ret

; Clear one page of the echo buffer; after the last one, start the echo.
EchoClearTick:
 mov a,clr_pages
 beq @r
 mov tmp0,#0
 mov tmp0+1,clr_page
 mov a,#0
 mov y,#0
-
 mov [tmp0]+y,a
 inc y
 bne -
 inc clr_page
 dec clr_pages
 bne @r
 mov y,#4
 mov a,[hdr]+y
 call WriteFir
 mov y,#2
 mov a,[hdr]+y
 mov $f2,#EFB
 mov $f3,a
 mov y,#3
 mov a,[hdr]+y
 mov $f2,#EVOLL
 mov $f3,a
 mov y,#5
 mov a,[hdr]+y
 mov $f2,#EVOLR
 mov $f3,a
 and flg_shadow,#$df   ; echo writes on
 mov $f2,#FLG
 mov $f3,flg_shadow
@r:
 ret

; A = FIR preset (0-3): write the 8 echo filter coefficients.
WriteFir:
 and a,#3
 asl a
 asl a
 asl a
 mov y,a
 mov a,#$0f
-
 mov $f2,a
 push a
 mov a,!FirTable+y
 mov $f3,a
 pop a
 inc y
 clrc
 adc a,#$10
 cmp a,#$8f
 bne -
 ret

FirTable:
 .db $7F, $00, $00, $00, $00, $00, $00, $00   ; 0 flat (dry slapback)
 .db $FF, $01, $11, $29, $29, $11, $01, $FF   ; 1 soft: gentle low-pass
 .db $01, $05, $13, $23, $23, $13, $05, $01   ; 2 hall: darker repeats
 .db $01, $06, $14, $20, $20, $14, $06, $01   ; 3 deep: darkest, a wash

; ---------------------------------------------------------------------------
; Sound effect: p2 = id, p3 = sfx channel (0/1). The channel takes the voice
; it already has, else one the song lends (header +22): a silent one first.
; When the effect ends the music note on that voice is keyed on again.
CmdSfx:
 mov a,$f7
 and a,#1
 clrc
 adc a,#8
 mov x,a               ; logical channel 8/9
 mov a,ch_flags+x
 and a,#F_ACTIVE
 bne @have
 call AllocVoice
 mov y,a
 mov a,$f7
 and a,#1
 mov x,a
 mov sfx_voice+x,y
 clrc
 adc a,#8
 mov x,a
@have:
 mov a,$f6
 asl a
 mov y,a
 mov a,!SFX_TABLE+y
 mov ch_ptr_lo+x,a
 mov a,!SFX_TABLE+1+y
 mov ch_ptr_hi+x,a
 call ResetChannel
 mov a,#1
 mov ch_flags+x,a
 mov ch_timer+x,a
 ; claim the voice and key off whatever music was doing on it
 mov a,sfx_voice-8+x
 mov y,a
 mov a,!BitTable+y
 mov tmp1,a
 or a,sfx_on
 mov sfx_on,a
 mov a,tmp1            ; cursor, confirm, cancel (the first three in sfx.mml) don't duck:
 eor a,#$ff            ; the music pumped in menus (audio r4 P2-4)
 and a,noduck
 mov noduck,a
 mov a,$f6
 cmp a,#3
 bcs +
 mov a,tmp1
 or a,noduck
 mov noduck,a
+
 mov a,tmp1
 or a,koff_mask
 mov koff_mask,a
 mov a,tmp1
 eor a,#$ff
 and a,non_mask
 mov non_mask,a
 mov $f2,#NON
 mov $f3,a
 ret

; -> A = voice for a new sound effect
AllocVoice:
 mov a,sfx_on
 eor a,#$ff
 and a,steal_mask
 bne +
 mov a,steal_mask
 bne +
 mov a,#$c0
+
 mov tmp1,a            ; candidates
 mov y,#7
@p1:
 mov a,!BitTable+y
 and a,tmp1
 beq @n1
 mov a,y
 clrc
 adc a,set_base
 mov x,a
 mov a,ch_flags+x
 and a,#F_NOTE
 beq @found
@n1:
 dec y
 bpl @p1
 mov y,#7
@p2:
 mov a,!BitTable+y
 and a,tmp1
 bne @found
 dec y
 bpl @p2
 mov y,#7
@found:
 mov a,y
 ret

; ---------------------------------------------------------------------------
MusicTick:
 mov x,set_base
-
 call ProcessChannel
 inc x
 cmp x,set_end
 bne -
 ret

SfxTick:
 mov x,#8
 call ProcessChannel
 mov x,#9
 call ProcessChannel
 ret

; Every 5 ms: vibrato and pitch slides (fixed rate, whatever the tempo).
FxTick:
 mov x,set_base
-
 call Effects
 inc x
 cmp x,set_end
 bne -
 mov x,#8
 call Effects
 mov x,#9
 call Effects
 ret

FadeTick:
 mov a,fade_in
 beq @out
 mov a,master
 clrc
 adc a,#2               ; 128 ticks x 5 ms: the field song fades back in over 0.64 s
 bcc +
 mov a,#$ff
 mov fade_in,#0
+
 mov master,a
 bra @refresh
@out:
 mov a,fade_spd
 beq @done
 cmp a,#$fe            ; $FE: the quick fade before a song change (~0.26 s, audio r4 P1)
 bne @slow
 mov a,master
 setc
 sbc a,#5
 bcc @stop
 beq @stop
 mov master,a
 bra @refresh
@slow:
 mov a,fade_acc
 clrc
 adc a,fade_spd
 mov fade_acc,a
 bcc @done
 mov a,master
 beq @stop
 dec master
@refresh:
 mov x,set_base
-
 mov a,ch_flags+x
 and a,#F_ACTIVE
 beq +
 call SetChannelVoice
 mov a,owned
 beq +
 call WriteVolume
+
 inc x
 cmp x,set_end
 bne -
@done:
 ret
@stop:
 mov fade_spd,#0
 call StopMusic
 ret

; Duck the music while a sound effect owns a voice, so a hit or a cannon is heard over a
; loud fight song (audio Ch7 M2 review r2 P2-4): down to DUCK_LO (-6 dB) in ~60 ms, back
; up in ~0.25 s (+2 a tick). The volumes are rewritten each tick the level moves.
DUCK_LO = 128          ; -6 dB (r4 P2-3: -4 dB left heal, revive and coin under the fight songs)
DuckTick:
 mov a,noduck
 eor a,#$ff
 and a,sfx_on
 beq @up
 mov a,duck
 cmp a,#DUCK_LO + 1
 bcc @r                ; at (or under) the ducked level
 setc
 sbc a,#8
 cmp a,#DUCK_LO
 bcs +
 mov a,#DUCK_LO
+
 mov duck,a
 bra @refresh
@up:
 mov a,duck
 cmp a,#$ff
 beq @r
 clrc
 adc a,#2
 bcc +
 mov a,#$ff
+
 mov duck,a
@refresh:
 mov x,set_base
-
 mov a,ch_flags+x
 and a,#F_ACTIVE
 beq +
 call SetChannelVoice
 mov a,owned
 beq +
 call WriteVolume
+
 inc x
 cmp x,set_end
 bne -
@r:
 ret

; KOFF is written once, without the bits being keyed on this tick: writing them and
; clearing them a moment later let the DSP sometimes catch the KOFF (review r2 M1).
FlushKeys:
 mov a,koff_mask
 or a,kon_mask
 beq @nokon
 mov a,kon_mask
 eor a,#$ff
 and a,koff_mask
 mov $f2,#KOFF
 mov $f3,a
 mov a,kon_mask
 beq @nokon
 mov $f2,#KON
 mov $f3,a
@nokon:
 mov koff_mask,#0
 mov kon_mask,#0
 ret

; X = logical channel -> cur_voice, cur_dsp, owned
SetChannelVoice:
 mov a,x
 cmp a,#8
 bcc @music
 cmp a,#10
 bcs @slotb
 mov a,sfx_voice-8+x
 mov cur_voice,a
 mov owned,#1
 bra @dsp
@slotb:
 setc
 sbc a,#10
@music:
 mov cur_voice,a
 mov y,a
 mov a,!BitTable+y
 and a,sfx_on
 mov owned,#1
 beq @dsp
 mov owned,#0
@dsp:
 mov a,cur_voice
 xcn a
 mov cur_dsp,a
 ret

; ---------------------------------------------------------------------------
ProcessChannel:
 mov a,ch_flags+x
 and a,#F_ACTIVE
 bne @active
 ret
@active:
 call SetChannelVoice
 ; volume slide (per music tick)
 mov a,!ch_vs_cnt+x
 beq @novs
 dec a
 mov !ch_vs_cnt+x,a
 bne @vstep
 mov a,!ch_vs_tgt+x
 mov !ch_vol+x,a
 bra @vwrite
@vstep:
 mov a,!ch_vol_frac+x
 clrc
 adc a,!ch_vs_lo+x
 mov !ch_vol_frac+x,a
 mov a,!ch_vol+x
 adc a,!ch_vs_hi+x
 mov !ch_vol+x,a
@vwrite:
 mov a,owned
 beq @novs
 call WriteVolume
@novs:
 ; gate countdown
 mov a,ch_gate+x
 beq @nogate
 dec ch_gate+x
 bne @nogate
 call KeyOff
@nogate:
 dec ch_timer+x
 beq @events
 ; One tick before the next event: if a note is sounding (q8 or a ringing
 ; instrument) and the next event is a new note, key it off now, so the release
 ; has a tick to fall before KON restarts the envelope. A KON on a voice still at
 ; full level is a hard step: a click on every legato change (audio review r2 M1).
 mov a,ch_timer+x
 cmp a,#1
 bne @r
 mov a,ch_flags+x
 and a,#F_NOTE | F_RING     ; a ringing instrument still sounds after a rest
 beq @r
 mov a,ch_ptr_lo+x
 mov tmp0,a
 mov a,ch_ptr_hi+x
 mov tmp0+1,a
 mov y,#0
@peek:
 cmp y,#24
 bcs @off              ; a long run of commands: assume a note follows
 mov a,[tmp0]+y
 beq @off              ; end of track: the loop point (a note) comes next
 cmp a,#$80
 bcs @peeked
 inc y                 ; a duration byte: the note follows it
 bra @peek
@peeked:
 cmp a,#$e0
 bcc @off              ; a note
 cmp a,#$e2
 bcc @r                ; rest or tie: leave it
 cmp a,#$f8
 beq @r                ; a slur: the note glides on, no key-off
 ; a command: step over its operands (PeekLen); loop ends, jumps, calls and
 ; returns go somewhere we don't follow, so assume a note (audio review r3 M3:
 ; notes after a loop seam, `]`, `@` or `w` still clicked)
 setc
 sbc a,#$e2
 mov tmp2,x
 mov x,a
 mov a,!PeekLen+x
 mov x,tmp2
 cmp a,#$ff
 beq @off
 mov tmp1,a
 mov a,y
 setc                  ; y + 1 + operands
 adc a,tmp1
 mov y,a
 bra @peek
@off:
 call ForceKeyOff
@r:
 ret
@events:
 mov a,ch_ptr_lo+x
 mov seqp,a
 mov a,ch_ptr_hi+x
 mov seqp+1,a
EventLoop:
 call Fetch
 cmp a,#0
 bne @nz
 jmp EndTrack
@nz:
 cmp a,#$80
 bcs @notdur
 mov !ch_dur+x,a       ; $01-$7F: set duration
 bra EventLoop
@notdur:
 cmp a,#$e0
 bcs @notnote
 jmp Note
@notnote:
 cmp a,#$e0
 bne @nrest
 jmp Rest
@nrest:
 cmp a,#$e1
 bne @ntie
 jmp Tie
@ntie:
 ; command dispatch via jump table: index = a - $e2
 setc
 sbc a,#$e2
 cmp a,#(CmdTableEnd - CmdTable) / 2
 bcc @ok
 jmp EndTrack
@ok:
 asl a
 mov y,a
 mov a,!CmdTable+1+y
 push a
 mov a,!CmdTable+y
 push a
 ret                   ; "call" through table (returns to EventLoop via jmp)

CmdTable:
 .dw CmdInst, CmdVol, CmdPan, CmdTempo, CmdLoopStart, CmdLoopEnd, CmdJump
 .dw CmdCall, CmdReturn, CmdVibrato, CmdVibOff, CmdTranspose, CmdQuant, CmdEcho
 .dw CmdEchoParams, CmdDetune, EndTrack, CmdHold, CmdUnhold, CmdVolSlide
 .dw CmdPitchSlide, CmdNoise, CmdSlur
CmdTableEnd:

; operand bytes of commands $E2-$F8 for the key-off look-ahead; $FF = control
; goes elsewhere (loop end, jump, call, return, end): assume a note follows
PeekLen:
 .db 1, 1, 1, 1, 1, $ff, $ff, $ff, $ff, 3, 0, 1, 1, 1, 2, 1, $ff, 0, 0, 2, 2, 1, 0

Fetch:
 mov y,#0
 mov a,[seqp]+y
 incw seqp
 ret

SavePtr:
 mov a,seqp
 mov ch_ptr_lo+x,a
 mov a,seqp+1
 mov ch_ptr_hi+x,a
 ret

CmdInst:                ; $E2 ii
 call Fetch
 mov !ch_inst+x,a
 jmp EventLoop
CmdVol:                 ; $E3 vv
 call Fetch
 mov !ch_vol+x,a
 mov a,#0
 mov !ch_vs_cnt+x,a
 mov a,owned
 beq +
 call WriteVolume
+
 jmp EventLoop
CmdPan:                 ; $E4 pp (0-20)
 call Fetch
 mov !ch_pan+x,a
 mov a,owned
 beq +
 call WriteVolume
+
 jmp EventLoop
CmdTempo:               ; $E5 tt
 call Fetch
 mov tempo,a
 jmp EventLoop
CmdLoopStart:           ; $E6 cc
 call Fetch
 push a
 mov a,!ch_lp_sp+x
 mov tmp0,a
 mov a,x
 asl a
 clrc
 adc a,tmp0
 mov y,a               ; y = x*2 + sp
 pop a
 mov !ch_lp_cnt+y,a
 mov a,seqp
 mov !ch_lp_lo+y,a
 mov a,seqp+1
 mov !ch_lp_hi+y,a
 mov a,!ch_lp_sp+x
 inc a
 mov !ch_lp_sp+x,a
 jmp EventLoop
CmdLoopEnd:             ; $E7
 mov a,!ch_lp_sp+x
 beq @bad
 dec a
 mov tmp0,a
 mov a,x
 asl a
 clrc
 adc a,tmp0
 mov y,a
 mov a,!ch_lp_cnt+y
 dec a
 mov !ch_lp_cnt+y,a
 beq @exit
 mov a,!ch_lp_lo+y
 mov seqp,a
 mov a,!ch_lp_hi+y
 mov seqp+1,a
 jmp EventLoop
@exit:
 mov a,!ch_lp_sp+x
 dec a
 mov !ch_lp_sp+x,a
@bad:
 jmp EventLoop
CmdJump:                ; $E8 lo hi
 call Fetch
 push a
 call Fetch
 mov seqp+1,a
 pop a
 mov seqp,a
 jmp EventLoop
CmdCall:                ; $E9 lo hi
 call Fetch
 push a
 call Fetch
 push a
 mov a,seqp
 mov !ch_ret_lo+x,a
 mov a,seqp+1
 mov !ch_ret_hi+x,a
 pop a
 mov seqp+1,a
 pop a
 mov seqp,a
 jmp EventLoop
CmdReturn:              ; $EA
 mov a,!ch_ret_lo+x
 mov seqp,a
 mov a,!ch_ret_hi+x
 mov seqp+1,a
 jmp EventLoop
CmdVibrato:             ; $EB depth rate delay (rate per 5 ms, delay in 5 ms ticks)
 call Fetch
 mov !ch_vib_depth+x,a
 call Fetch
 mov !ch_vib_rate+x,a
 call Fetch
 mov !ch_vib_delay+x,a
 jmp EventLoop
CmdVibOff:              ; $EC
 mov a,#0
 mov !ch_vib_depth+x,a
 jmp EventLoop
CmdTranspose:           ; $ED tt (signed)
 call Fetch
 mov !ch_transp+x,a
 jmp EventLoop
CmdQuant:               ; $EE q (1-8)
 call Fetch
 mov !ch_quant+x,a
 jmp EventLoop
CmdEcho:                ; $EF on/off
 call Fetch
 push a
 mov y,cur_voice
 mov a,!BitTable+y
 mov tmp0,a
 pop a
 cmp a,#0
 beq @off
 mov a,eon_mask
 or a,tmp0
 bra @set
@off:
 mov a,tmp0
 eor a,#$ff
 and a,eon_mask
@set:
 mov eon_mask,a
 mov $f2,#EON
 mov $f3,a
 jmp EventLoop
CmdEchoParams:          ; $F0 feedback volume
 call Fetch
 mov $f2,#EFB
 mov $f3,a
 call Fetch
 mov $f2,#EVOLL
 mov $f3,a
 mov $f2,#EVOLR
 mov $f3,a
 jmp EventLoop
CmdDetune:              ; $F1 dd (signed pitch offset)
 call Fetch
 mov !ch_detune+x,a
 jmp EventLoop
CmdVolSlide:            ; $F5 target ticks: slide volume to target over ticks
 call Fetch
 mov !ch_vs_tgt+x,a
 call Fetch
 mov !ch_vs_cnt+x,a
 mov tmp2,a            ; ticks
 mov a,#0
 mov !ch_vol_frac+x,a
 mov a,!ch_vs_tgt+x
 setc
 sbc a,!ch_vol+x       ; delta (signed, volumes are 0-127)
 mov tmp2+1,a
 bpl +
 eor a,#$ff
 inc a
+
 call Div8             ; a = |delta| -> tmp1 = |delta| * 256 / ticks
 mov a,tmp2+1
 bpl +
 call NegTmp1
+
 mov a,tmp1
 mov !ch_vs_lo+x,a
 mov a,tmp1+1
 mov !ch_vs_hi+x,a
 jmp EventLoop
CmdPitchSlide:          ; $F6 len semis: every following note glides by semis over len 5 ms ticks
 call Fetch
 mov !ch_sl_len+x,a
 call Fetch
 mov !ch_sl_semis+x,a
 jmp EventLoop
CmdNoise:               ; $F7 clock (0-31) or $FF: following notes use the noise generator
 call Fetch
 mov !ch_noise+x,a
 jmp EventLoop

; A = high byte, tmp2 = divisor -> tmp1 = (A * 256) / tmp2 (16-bit). Keeps X.
Div8:
 push x
 mov x,tmp2
 mov y,#0
 div ya,x              ; a = quotient high, y = remainder
 mov tmp1+1,a
 mov a,#0
 div ya,x              ; (rem * 256) / div: quotient < 256
 mov tmp1,a
 pop x
 ret

; tmp1 = 16-bit A * 256... ; negate tmp1
NegTmp1:
 mov a,#0
 setc
 sbc a,tmp1
 mov tmp1,a
 mov a,#0
 sbc a,tmp1+1
 mov tmp1+1,a
 ret

EndTrack:
 mov a,ch_flags+x
 and a,#$fe
 mov ch_flags+x,a
 mov a,x
 cmp a,#8
 bcc @music
 cmp a,#10
 bcc @sfx
@music:
 call KeyOff
 ret
@sfx:
 ; key off (a ringing effect rings out), give the voice back to music
 mov a,ch_flags+x
 and a,#F_RING
 bne +
 call ForceKeyOff
+
 mov y,cur_voice
 mov a,!BitTable+y
 eor a,#$ff
 mov tmp1,a
 and a,sfx_on
 mov sfx_on,a
 mov a,tmp1
 and a,non_mask
 mov non_mask,a
 mov $f2,#NON
 mov $f3,a
 ; key the music note on that voice again if it is still sounding
 push x
 mov a,cur_voice
 clrc
 adc a,set_base
 mov x,a
 call SetChannelVoice
 mov a,owned
 beq @skip
 mov a,ch_flags+x
 and a,#F_ACTIVE | F_NOTE
 cmp a,#F_ACTIVE | F_NOTE
 bne @skip
 call ProgramVoice
@skip:
 pop x
 ret

; note: A = $80-$DF
Note:
 setc
 sbc a,#$80
 mov tmp2,a            ; note number 0-95
 call SavePtrAndTimer
 ; compute pitch: index = note + transpose + inst_shift
 mov a,!ch_inst+x
 call InstAddr         ; ya = inst entry address -> tmp0
 mov y,#4
 mov a,[tmp0]+y        ; native note shift
 clrc
 adc a,tmp2
 clrc
 adc a,!ch_transp+x
 and a,#$7f
 mov tmp2,a            ; pitch table index
 asl a
 mov y,a
 mov a,!PitchTable+y
 mov !ch_pitch_lo+x,a
 mov a,!PitchTable+1+y
 mov !ch_pitch_hi+x,a
 ; ring flag from the instrument
 mov a,ch_flags+x
 and a,#$ff ^ F_RING
 mov tmp1,a
 mov y,#5
 mov a,[tmp0]+y
 and a,#1
 beq +
 mov a,#F_RING
+
 or a,tmp1
 or a,#F_NOTE
 mov ch_flags+x,a
 ; vibrato restarts at its zero crossing after the delay (a slur keeps it going)
 mov a,ch_flags+x
 and a,#F_SLUR
 bne @slvib
 mov a,#64
 mov !ch_vib_phase+x,a
 mov a,!ch_vib_delay+x
 mov !ch_vib_wait+x,a
@slvib:
 ; pitch slide
 mov a,!ch_sl_len+x
 beq +
 call StartSlide
+
 ; gate = dur * quant / 8 (min 1); a held note never gates
 call CalcGate
 mov a,ch_flags+x
 and a,#F_HELD
 beq +
 mov a,#0
 mov ch_gate+x,a
+
 ; a slurred note only changes pitch (and volume): no key-on, so no click
 mov a,ch_flags+x
 mov y,a
 and a,#$ff ^ F_SLUR
 mov ch_flags+x,a
 mov a,owned
 beq @noown
 mov a,y
 and a,#F_SLUR
 beq ProgramVoice
 call WriteVolume
 jmp WritePitch
@noown:
 ret

; Program the voice from the channel's instrument, volume and pitch; key on.
ProgramVoice:
 mov a,!ch_inst+x
 call InstAddr
 mov y,#0
 mov a,cur_dsp
 or a,#DSP_SRCN
 mov $f2,a
 mov a,[tmp0]+y
 mov $f3,a
 inc y
 inc $f2
 mov a,[tmp0]+y
 mov $f3,a             ; ADSR1
 inc y
 inc $f2
 mov a,[tmp0]+y
 mov $f3,a             ; ADSR2
 inc y
 inc $f2
 mov a,[tmp0]+y
 mov $f3,a             ; GAIN
 call WriteVolume
 call WritePitch
 ; noise generator
 mov y,cur_voice
 mov a,!BitTable+y
 mov tmp1,a
 mov a,!ch_noise+x
 bmi @nonoise
 and flg_shadow,#$e0
 or a,flg_shadow
 mov flg_shadow,a
 mov $f2,#FLG
 mov $f3,a
 mov a,non_mask
 or a,tmp1
 bra @wnon
@nonoise:
 mov a,tmp1
 eor a,#$ff
 and a,non_mask
@wnon:
 mov non_mask,a
 mov $f2,#NON
 mov $f3,a
 mov a,x               ; a muted music voice keeps time but never keys on
 cmp a,#8
 bcc @mute
 cmp a,#10
 bcc @kon              ; sound effect channels
@mute:
 mov a,tmp1
 and a,mute_mask
 bne @nokon
@kon:
 mov a,tmp1
 or a,kon_mask
 mov kon_mask,a
@nokon:
 ret

; tmp2 = pitch table index of the note. Glide from it by ch_sl_semis.
StartSlide:
 mov a,tmp2
 clrc
 adc a,!ch_sl_semis+x
 and a,#$7f
 asl a
 mov y,a
 mov a,!PitchTable+y
 mov !ch_tgt_lo+x,a
 mov a,!PitchTable+1+y
 mov !ch_tgt_hi+x,a
 ; delta = target - start
 mov a,!ch_tgt_lo+x
 setc
 sbc a,!ch_pitch_lo+x
 mov tmp1,a
 mov a,!ch_tgt_hi+x
 sbc a,!ch_pitch_hi+x
 mov tmp1+1,a
 push psw
 bpl +
 call NegTmp1
+
 ; step = |delta| / len (16 by 8)
 mov a,!ch_sl_len+x
 mov !ch_sl_cnt+x,a
 push x
 mov x,a
 mov a,tmp1+1
 mov y,#0
 div ya,x
 mov tmp0+1,a
 mov a,tmp1
 div ya,x
 mov tmp0,a
 pop x
 mov a,tmp0
 mov tmp1,a
 mov a,tmp0+1
 mov tmp1+1,a
 pop psw
 bpl +
 call NegTmp1
+
 mov a,tmp1
 mov !ch_sl_lo+x,a
 mov a,tmp1+1
 mov !ch_sl_hi+x,a
 ret

Rest:
 call SavePtrAndTimer
 mov a,#0
 mov ch_gate+x,a
 call KeyOff
 ret

Tie:
 call SavePtrAndTimer
 mov a,ch_flags+x
 and a,#F_HELD
 bne @held               ; still held: no gate, the voice sustains
 mov a,ch_flags+x
 and a,#F_UNHOLD
 beq @legacy
 mov a,ch_flags+x        ; the last segment of a held note: gate it now
 and a,#$ff ^ F_UNHOLD
 mov ch_flags+x,a
 call CalcGate
 ret
@legacy:
 ; extend gate by full duration
 mov a,ch_gate+x
 beq @held
 mov a,!ch_dur+x
 clrc
 adc a,ch_gate+x
 mov ch_gate+x,a
@held:
 ret

; ch_gate = ch_dur * ch_quant / 8 (min 1)
CalcGate:
 mov a,!ch_dur+x
 mov y,a
 mov a,!ch_quant+x
 mul ya
 mov tmp1,a
 mov tmp1+1,y
 lsr tmp1+1
 ror tmp1
 lsr tmp1+1
 ror tmp1
 lsr tmp1+1
 ror tmp1
 mov a,tmp1
 bne +
 inc a
+
 mov ch_gate+x,a
 ret

CmdHold:                ; $F3: the next note is tied on: don't gate it
 mov a,ch_flags+x
 or a,#F_HELD
 mov ch_flags+x,a
 jmp EventLoop
CmdUnhold:              ; $F4: the next tie is the note's last segment: gate it
 mov a,ch_flags+x
 and a,#$ff ^ F_HELD
 or a,#F_UNHOLD
 mov ch_flags+x,a
 jmp EventLoop

CmdSlur:                ; $F8: the next note is slurred from this one: pitch only
 mov a,ch_flags+x
 and a,#$ff ^ F_HELD
 or a,#F_SLUR
 mov ch_flags+x,a
 jmp EventLoop

SavePtrAndTimer:
 call SavePtr
 mov a,!ch_dur+x
 mov ch_timer+x,a
 ret

; A = instrument number -> tmp0 = INST_TABLE + a*6
InstAddr:
 mov y,#6
 mul ya
 clrc
 adc a,#INST_TABLE & $ff
 mov tmp0,a
 mov a,y
 adc a,#INST_TABLE >> 8
 mov tmp0+1,a
 ret

; The note ends (gate, rest, end of track). Ringing instruments keep sounding.
KeyOff:
 mov a,ch_flags+x
 and a,#$ff ^ F_NOTE
 mov ch_flags+x,a
 and a,#F_RING
 bne KeyOffR
ForceKeyOff:
 mov a,owned
 beq KeyOffR
 mov y,cur_voice
 mov a,!BitTable+y
 or a,koff_mask
 mov koff_mask,a
KeyOffR:
 ret

; volume: eff = vol * master / 256 (music) ; L = eff * panL[pan] / 256 ...
WriteVolume:
 mov a,x
 cmp a,#8
 bcc @music
 cmp a,#10
 bcc @sfx
@music:
 mov a,!ch_vol+x
 mov y,master
 mul ya
 mov a,y
 mov y,duck            ; ducked under a sound effect
 mul ya
 mov a,y
 bra @pan
@sfx:
 mov a,!ch_vol+x
@pan:
 mov tmp1,a
 call PanOf
 mov a,!PanTableL+y
 mov y,tmp1
 mul ya
 mov a,cur_dsp
 mov $f2,a             ; VOLL
 mov $f3,y
 call PanOf
 mov a,!PanTableR+y
 mov y,tmp1
 mul ya
 inc $f2               ; VOLR
 mov $f3,y
 ret

; Y = the channel's pan (0-20), or the centre (10) in mono
PanOf:
 mov a,mono
 beq +
 mov y,#10
 ret
+
 mov a,!ch_pan+x
 mov y,a
 ret

; write base pitch + detune (+ vibrato offset in tmp1, signed 16) to voice
WritePitch:
 mov tmp1,#0
 mov tmp1+1,#0
WritePitchOfs:
 mov a,!ch_detune+x
 mov tmp2,a
 mov tmp2+1,#0
 bpl +
 mov tmp2+1,#$ff
+
 mov a,!ch_pitch_hi+x
 mov y,a
 mov a,!ch_pitch_lo+x
 addw ya,tmp1
 addw ya,tmp2
 mov tmp2,a
 mov a,cur_dsp
 or a,#DSP_PL
 mov $f2,a
 mov a,tmp2
 mov $f3,a
 inc $f2
 mov $f3,y
 ret

; per-5 ms effects: pitch slide, then vibrato
Effects:
 mov a,ch_flags+x
 and a,#F_ACTIVE | F_NOTE
 cmp a,#F_ACTIVE | F_NOTE
 bne @r
 call SetChannelVoice
 mov a,owned
 beq @r
 mov wflag,#0
 mov a,!ch_sl_cnt+x
 beq @noslide
 dec a
 mov !ch_sl_cnt+x,a
 bne @step
 mov a,!ch_tgt_lo+x
 mov !ch_pitch_lo+x,a
 mov a,!ch_tgt_hi+x
 mov !ch_pitch_hi+x,a
 bra @slid
@step:
 mov a,!ch_pitch_lo+x
 clrc
 adc a,!ch_sl_lo+x
 mov !ch_pitch_lo+x,a
 mov a,!ch_pitch_hi+x
 adc a,!ch_sl_hi+x
 mov !ch_pitch_hi+x,a
@slid:
 mov wflag,#1
@noslide:
 mov a,!ch_vib_depth+x
 beq @novib
 mov a,!ch_vib_wait+x
 beq @vib
 dec a
 mov !ch_vib_wait+x,a
@novib:
 mov a,wflag
 beq @r
 call WritePitch
@r:
 ret
@vib:
 mov a,!ch_vib_phase+x
 clrc
 adc a,!ch_vib_rate+x
 mov !ch_vib_phase+x,a
 ; tri = phase < 128 ? phase : 255 - phase  (0..127)
 bpl +
 eor a,#$ff
+
 setc
 sbc a,#64             ; -64..63
 push a                ; signed tri
 ; amp = pitch * depth / 4096 (max 255)
 mov a,!ch_pitch_lo+x
 mov y,a
 mov a,!ch_vib_depth+x
 mul ya
 mov tmp1,y
 mov tmp1+1,#0
 mov a,!ch_pitch_hi+x
 mov y,a
 mov a,!ch_vib_depth+x
 mul ya
 addw ya,tmp1
 movw tmp1,ya
 lsr tmp1+1
 ror tmp1
 lsr tmp1+1
 ror tmp1
 lsr tmp1+1
 ror tmp1
 lsr tmp1+1
 ror tmp1
 mov a,tmp1+1
 beq +
 mov tmp1,#$ff
+
 ; |tri| * amp >> 6
 pop a
 mov tmp2,a
 mov a,tmp2            ; POP and MOV dp,A set no flags: reload so bpl tests the sign
 bpl +
 eor a,#$ff
 inc a
+
 mov y,tmp1
 mul ya
 mov tmp1,a
 mov tmp1+1,y
 mov a,#6
-
 lsr tmp1+1
 ror tmp1
 dec a
 bne -
 mov a,tmp2
 bpl +
 call NegTmp1
+
 jmp WritePitchOfs

BitTable:
 .db $01, $02, $04, $08, $10, $20, $40, $80

.include "tables.inc"

DriverEnd:
.assert DriverEnd <= ARRAYS2, "driver code too large"
.assert Arrays1End <= $0400, "channel arrays (part 1) overflow"
.assert Arrays2End <= DIR_ADDR, "channel arrays (part 2) overflow"
