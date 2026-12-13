; ===========================================================================
;  LANTERN SEA sound driver (SPC-700)
;
;  ARAM map
;    $0000-$00EF  direct page variables      $0100-$01FF stack
;    $0200-$03FF  channel arrays (absolute)  $0400-$11FF driver code + tables
;    $1200-$12FF  sample directory (DIR=$12) $1300-$147F instrument table (6 bytes x 64)
;    $1480-$14FF  sfx pointer table (64)     $1500-$7FFF samples + sfx data
;    $A000-$BFFF  song data                  $C000-$DFFF echo buffer
;
;  65816 protocol: write args to ports 1-3, then a new sequence number to port 0.
;  The driver echoes the sequence number on port 0 when the command is accepted.
;    cmd $01 LOAD  p2/p3 = length. Then 3 bytes per handshake: ports 1-3 data,
;                  port 0 = running counter (seq+1, seq+2, ...). Song starts after.
;    cmd $02 SFX   p2 = sfx id, p3 = slot (0/1)
;    cmd $03 STOP  music
;    cmd $04 FADE  p2 = speed (master volume decrement per timer tick / 16)
;    cmd $05 MVOL  p2 = master music volume (0-255)
; ===========================================================================

.cpu spc700

DIR_ADDR   = $1200
INST_TABLE = $1300
SFX_TABLE  = $1480
SONG_BASE  = $A000
ECHO_BASE  = $C0          ; ESA page
NCH        = 10           ; 8 music + 2 sfx logical channels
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

; ---------------- direct page ----------------
.virtual $0000
seqp:      .res 2      ; sequence pointer of the channel being processed
tmp0:      .res 2
tmp1:      .res 2
tmp2:      .res 2
last_seq:  .res 1
tempo:     .res 1
tempo_acc: .res 1
sfx_acc:   .res 1
ticks:     .res 1
kon_mask:  .res 1
koff_mask: .res 1
sfx_on:    .res 1      ; bit v set: voice v is owned by a sound effect
eon_mask:  .res 1
master:    .res 1      ; music master volume
fade_spd:  .res 1
fade_acc:  .res 1
cur_voice: .res 1      ; voice number of channel being processed
cur_dsp:   .res 1      ; voice << 4
owned:     .res 1      ; nonzero when channel may write its voice
ch_timer:  .res NCH    ; ticks until next event
ch_gate:   .res NCH    ; ticks until key off
ch_flags:  .res NCH    ; bit0 active, bit1 note on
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
ch_inst_shift: .res NCH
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
 inc x
 bne -
 ; DSP init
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
 ; FIR: passthrough
 mov $f2,#$0f
 mov $f3,#$7f
 mov a,#$1f
-
 mov $f2,a
 mov $f3,#0
 clrc
 adc a,#$10
 cmp a,#$8f
 bne -
 mov $f2,#KOFF
 mov $f3,#0
 mov master,#$ff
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
 call FadeTick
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
 bra @ack
@c5:
 cmp a,#$05
 bne @ack
 mov a,$f6
 mov master,a
 mov fade_spd,#0
@ack:
 mov a,last_seq
 mov $f4,a
 ret

; ---------------------------------------------------------------------------
; Song upload. Length in ports 2/3 (bytes). Data arrives 3 bytes at a time.
CmdLoad:
 call StopMusic
 mov a,$f6
 mov tmp1,a
 mov a,$f7
 mov tmp1+1,a          ; tmp1 = remaining length
 mov tmp0,#SONG_BASE & $ff
 mov tmp0+1,#SONG_BASE >> 8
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
 call StartSong
 ret

; ---------------------------------------------------------------------------
StopMusic:
 mov x,#0
-
 mov a,ch_flags+x
 and a,#$fe
 mov ch_flags+x,a
 inc x
 cmp x,#8
 bne -
 mov a,sfx_on
 eor a,#$ff            ; music voices only
 mov $f2,#KOFF
 mov $f3,a
 mov koff_mask,#0
 mov kon_mask,#0
 ret

; Start the song at SONG_BASE.
; header: +0 tempo, +1 echo delay, +2 echo feedback, +3 echo volume,
;         +4 echo FIR preset (unused), +5 reserved, +6.. 8 channel pointers
StartSong:
 mov a,!SONG_BASE+0
 mov tempo,a
 mov tempo_acc,#0
 mov master,#$ff
 mov fade_spd,#0
 call SetupEcho
 mov x,#0
@ch:
 mov a,x
 asl a
 mov y,a
 mov a,!SONG_BASE+6+y
 mov ch_ptr_lo+x,a
 mov a,!SONG_BASE+7+y
 mov ch_ptr_hi+x,a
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
 cmp x,#8
 bne @ch
 ret

; X = channel. Default channel state.
ResetChannel:
 mov a,#0
 mov ch_gate+x,a
 mov !ch_transp+x,a
 mov !ch_vib_depth+x,a
 mov !ch_detune+x,a
 mov !ch_lp_sp+x,a
 mov !ch_inst+x,a
 mov a,#24
 mov !ch_dur+x,a
 mov a,#7
 mov !ch_quant+x,a
 mov a,#100
 mov !ch_vol+x,a
 mov a,#10
 mov !ch_pan+x,a
 ret

SetupEcho:
 ; disable echo writes while reconfiguring
 mov $f2,#FLG
 mov $f3,#$20
 mov $f2,#EVOLL
 mov $f3,#0
 mov $f2,#EVOLR
 mov $f3,#0
 mov eon_mask,#0
 mov $f2,#EON
 mov $f3,#0
 mov a,!SONG_BASE+1
 beq @noecho
 mov $f2,#EDL
 mov $f3,a
 mov a,!SONG_BASE+2
 mov $f2,#EFB
 mov $f3,a
 mov a,!SONG_BASE+3
 mov $f2,#EVOLL
 mov $f3,a
 mov $f2,#EVOLR
 mov $f3,a
 mov $f2,#FLG
 mov $f3,#$00          ; echo writes on
@noecho:
 ret

; ---------------------------------------------------------------------------
CmdSfx:
 mov a,$f7
 and a,#1
 clrc
 adc a,#8
 mov x,a               ; logical channel 8/9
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
 ; claim the voice
 mov a,x
 setc
 sbc a,#2              ; voice 6/7
 mov y,a
 mov a,!BitTable+y
 or a,sfx_on
 mov sfx_on,a
 ; key off whatever music was doing on it
 mov a,!BitTable+y
 mov $f2,#KOFF
 mov $f3,a
 ret

; ---------------------------------------------------------------------------
MusicTick:
 mov x,#0
-
 call ProcessChannel
 inc x
 cmp x,#8
 bne -
 ret

SfxTick:
 mov x,#8
 call ProcessChannel
 mov x,#9
 call ProcessChannel
 ret

FadeTick:
 mov a,fade_spd
 beq @done
 mov a,fade_acc
 clrc
 adc a,fade_spd
 mov fade_acc,a
 bcc @done
 mov a,master
 beq @stop
 dec master
 ; refresh volumes of active music channels
 mov x,#0
-
 call SetChannelVoice
 mov a,owned
 beq +
 call WriteVolume
+
 inc x
 cmp x,#8
 bne -
@done:
 ret
@stop:
 mov fade_spd,#0
 call StopMusic
 ret

FlushKeys:
 mov a,koff_mask
 beq @nokoff
 mov $f2,#KOFF
 mov $f3,a
@nokoff:
 mov a,kon_mask
 beq @nokon
 eor a,#$ff
 and a,koff_mask
 mov $f2,#KOFF
 mov $f3,a
 mov $f2,#KON
 mov a,kon_mask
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
 setc
 sbc a,#2
 mov cur_voice,a
 mov owned,#1
 bra @dsp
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
 and a,#1
 bne @active
 ret
@active:
 call SetChannelVoice
 ; gate countdown
 mov a,ch_gate+x
 beq @nogate
 dec ch_gate+x
 bne @nogate
 call KeyOff
@nogate:
 dec ch_timer+x
 beq @events
 jmp Effects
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
 .dw CmdEchoParams, CmdDetune, EndTrack, CmdHold, CmdUnhold
CmdTableEnd:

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
CmdVibrato:             ; $EB depth rate
 call Fetch
 mov !ch_vib_depth+x,a
 call Fetch
 mov !ch_vib_rate+x,a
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

EndTrack:
 mov a,ch_flags+x
 and a,#$fe
 mov ch_flags+x,a
 call KeyOff
 cmp x,#8
 bcc @ret
 ; release sfx voice back to music
 mov y,cur_voice
 mov a,!BitTable+y
 eor a,#$ff
 and a,sfx_on
 mov sfx_on,a
@ret:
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
 asl a
 mov y,a
 mov a,!PitchTable+y
 mov !ch_pitch_lo+x,a
 mov a,!PitchTable+1+y
 mov !ch_pitch_hi+x,a
 mov a,#0
 mov !ch_vib_phase+x,a
 ; gate = dur * quant / 8 (min 1); a held note (bit 3, tied on) never gates
 call CalcGate
 mov a,ch_flags+x
 and a,#8
 beq +
 mov a,#0
 mov ch_gate+x,a
+
 mov a,ch_flags+x
 or a,#2
 mov ch_flags+x,a
 mov a,owned
 bne +
 ret
+
 ; program voice: srcn, adsr, gain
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
 mov y,cur_voice
 mov a,!BitTable+y
 or a,kon_mask
 mov kon_mask,a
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
 and a,#8
 bne @held               ; still held: no gate, the voice sustains
 mov a,ch_flags+x
 and a,#$10
 beq @legacy
 mov a,ch_flags+x        ; the last segment of a held note: gate it now
 and a,#$ef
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
 or a,#8
 mov ch_flags+x,a
 jmp EventLoop
CmdUnhold:              ; $F4: the next tie is the note's last segment: gate it
 mov a,ch_flags+x
 and a,#$f7
 or a,#$10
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

KeyOff:
 mov a,owned
 beq @r
 mov y,cur_voice
 mov a,!BitTable+y
 or a,koff_mask
 mov koff_mask,a
 mov a,ch_flags+x
 and a,#$fd
 mov ch_flags+x,a
@r:
 ret

; volume: eff = vol * master / 256 (music) ; L = eff * panL[pan] / 256 ...
WriteVolume:
 mov a,!ch_vol+x
 cmp x,#8
 bcs @nomaster
 mov y,master
 mul ya
 mov a,y
@nomaster:
 mov tmp1,a
 mov a,!ch_pan+x
 mov y,a
 mov a,!PanTableL+y
 mov y,tmp1
 mul ya
 mov a,cur_dsp
 mov $f2,a             ; VOLL
 mov $f3,y
 mov a,!ch_pan+x
 mov y,a
 mov a,!PanTableR+y
 mov y,tmp1
 mul ya
 inc $f2               ; VOLR
 mov $f3,y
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

; per-tick effects: vibrato
Effects:
 mov a,owned
 beq @r
 mov a,!ch_vib_depth+x
 beq @r
 mov a,ch_flags+x
 and a,#2
 beq @r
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
 mov tmp2,a            ; signed tri
 ; amp = (pitch_hi * depth) >> 4
 mov a,!ch_pitch_hi+x
 mov y,a
 mov a,!ch_vib_depth+x
 mul ya
 mov tmp1,a
 mov tmp1+1,y
 lsr tmp1+1
 ror tmp1
 lsr tmp1+1
 ror tmp1
 lsr tmp1+1
 ror tmp1
 lsr tmp1+1
 ror tmp1
 ; |tri| * amp >> 6
 mov a,tmp2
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
 bpl @pos
 ; negate tmp1
 mov a,#0
 setc
 sbc a,tmp1
 mov tmp1,a
 mov a,#0
 sbc a,tmp1+1
 mov tmp1+1,a
@pos:
 call WritePitchOfs
@r:
 ret

BitTable:
 .db $01, $02, $04, $08, $10, $20, $40, $80

.include "tables.inc"

DriverEnd:
.assert DriverEnd <= DIR_ADDR, "driver code too large"
