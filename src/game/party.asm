; ---------------------------------------------------------------------------
; Party, inventory and gold.
; Character record (64 bytes each, at chars + member*64):
; ---------------------------------------------------------------------------
CHR_LEVEL  = 0
CHR_XP     = 2      ; 4 bytes
CHR_HP     = 6
CHR_MHP    = 8
CHR_LP     = 10
CHR_MLP    = 12
CHR_STR    = 14
CHR_DEF    = 16
CHR_MAG    = 18
CHR_RES    = 20
CHR_AGI    = 22
CHR_LUCK   = 24
CHR_WEAPON = 26     ; 1 byte each
CHR_ARMOR  = 27
CHR_CHARM  = 28
CHR_STATUS = 29
CHR_ARTS   = 30     ; 4 bytes: bitmask of learned arts
CHR_SIZE   = 64


; X = member*64 offset for member A (16-bit)
CharOffset:
 php
 AI16
 and #$0003
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a
 tax
 plp
 rtl

; Add X items of type A (cap 99).
AddItem:
 php
 AI16
 phx
 sta t6
 txa
 sta t7
 ldx t6
 lda inventory,x
 and #$00FF
 clc
 adc t7
 cmp #100
 bcc +
 lda #99
+
 A8
 sta inventory,x
 A16
 plx
 plp
 rtl

; Remove X items of type A (floor 0).
RemoveItem:
 php
 AI16
 phx
 sta t6
 txa
 sta t7
 ldx t6
 lda inventory,x
 and #$00FF
 sec
 sbc t7
 bpl +
 lda #0
+
 A8
 sta inventory,x
 A16
 plx
 plp
 rtl

; gold += A (16-bit), capped at 999999
AddGold:
 php
 AI16
 clc
 adc gold
 sta gold
 lda gold+2
 adc #0
 sta gold+2
 ; cap: 999999 = $000F423F
 cmp #$000F
 bcc @ok
 bne @cap
 lda gold
 cmp #$4240
 bcc @ok
@cap:
 lda #$423F
 sta gold
 lda #$000F
 sta gold+2
@ok:
 plp
 rtl

; Add member A to the party (if not already present).
PartyJoin:
 php
 AI16
 and #$00FF
 sta t6
 jsl PartyHas
 bcs @done
 ldx #0
-
 lda party,x
 and #$00FF
 cmp #$00FF
 beq @slot
 inx
 cpx #4
 bne -
 bra @done
@slot:
 A8
 lda t6
 sta party,x
 A16
 jsr PartyCatchUp         ; a late joiner arrives at the party's level
 ; joining members arrive fully healed
 lda t6
 jsl CharOffset
 lda chars+CHR_MHP,x
 sta chars+CHR_HP,x
 lda chars+CHR_MLP,x
 sta chars+CHR_LP,x
@done:
 plp
 rtl

; A member who joins below the party's average level (of the others, rounded
; down) is raised to it, as if they had levelled with the party: level, XP,
; stats from CharStatTable and every art up to that level (standard catch-up;
; Ch5 review r1: Tamsin's fixed JOIN_LEVEL left her four levels behind).
; t6 = member, already in the party. Uses t0-t4 and the art loop's t6/t7
; (LearnArt), so t6 is restored before returning.
PartyCatchUp:
 .ai16
 lda t6
 sta t3                  ; member (LearnArt clobbers t6)
 stz t0                  ; sum of levels
 stz t1                  ; count
 ldy #0
-
 lda party,y
 and #$00FF
 cmp #$00FF
 beq +
 cmp t3
 beq +
 jsl CharOffset
 lda chars+CHR_LEVEL,x
 clc
 adc t0
 sta t0
 inc t1
+
 iny
 cpy #4
 bne -
 lda t1
 beq @done
 stz t2                  ; average = sum / count
-
 lda t0
 cmp t1
 bcc +
 sbc t1
 sta t0
 inc t2
 bra -
+
 lda t3
 jsl CharOffset
 txy                     ; Y = record offset
 lda chars+CHR_LEVEL,y
 cmp t2
 bcs @done
 lda t2
 sta chars+CHR_LEVEL,y
 asl a
 asl a
 tax                     ; XpTable[level]: total xp to reach it
 lda.l XpTable,x
 sta chars+CHR_XP,y
 lda.l XpTable+2,x
 sta chars+CHR_XP+2,y
 ; CharStatTable + (member * 50 + level - 1) * 16
 lda t3
 asl a
 sta t4                  ; member * 2
 asl a
 asl a
 asl a
 clc
 adc t4                  ; * 18
 sta t4
 lda t3
 asl a
 asl a
 asl a
 asl a
 asl a                   ; * 32
 clc
 adc t4                  ; * 50
 clc
 adc t2
 dec a
 asl a
 asl a
 asl a
 asl a
 tax
 lda.l CharStatTable,x
 sta chars+CHR_MHP,y
 lda.l CharStatTable+2,x
 sta chars+CHR_MLP,y
 lda.l CharStatTable+4,x
 sta chars+CHR_STR,y
 lda.l CharStatTable+6,x
 sta chars+CHR_DEF,y
 lda.l CharStatTable+8,x
 sta chars+CHR_MAG,y
 lda.l CharStatTable+10,x
 sta chars+CHR_RES,y
 lda.l CharStatTable+12,x
 sta chars+CHR_AGI,y
 lda.l CharStatTable+14,x
 sta chars+CHR_LUCK,y
 ; arts up to the new level
 stz t4
@art:
 lda t4
 asl a
 asl a
 asl a
 tax
 lda.l ArtTable+AR_USER,x
 and #$00FF
 cmp t3
 bne @next
 ldx t4
 lda.l ArtLevel,x
 and #$00FF
 cmp t2
 beq +
 bcs @next
+
 ldx t3
 lda t4
 jsl LearnArt
@next:
 inc t4
 lda t4
 cmp #NUM_ARTS
 bne @art
@done:
 lda t3
 sta t6
 rts

; Remove member A from the party (compacts the list).
PartyLeave:
 php
 AI16
 and #$00FF
 sta t6
 ldx #0
-
 lda party,x
 and #$00FF
 cmp t6
 beq @found
 inx
 cpx #4
 bne -
 plp
 rtl
@found:
 A8
-
 cpx #3
 beq +
 lda party+1,x
 sta party,x
 inx
 bra -
+
 lda #$FF
 sta party+3
 plp
 rtl

; Carry set if member A is in the party.
PartyHas:
 php
 AI16
 and #$00FF
 sta t7
 ldx #0
-
 lda party,x
 and #$00FF
 cmp t7
 beq @yes
 inx
 cpx #4
 bne -
 plp
 clc
 rtl
@yes:
 plp
 sec
 rtl

; Number of members in party -> A
PartyCount:
 php
 AI16
 ldx #0
-
 lda party,x
 and #$00FF
 cmp #$00FF
 beq +
 inx
 cpx #4
 bne -
+
 txa
 plp
 rtl

; Restore HP/LP and clear status for all four characters.
PartyHealAll:
 php
 AI16
 ldx #0
-
 lda chars+CHR_MHP,x
 sta chars+CHR_HP,x
 lda chars+CHR_MLP,x
 sta chars+CHR_LP,x
 A8
 stz chars+CHR_STATUS,x
 A16
 txa
 clc
 adc #CHR_SIZE
 tax
 cpx #CHR_SIZE*4
 bne -
 plp
 rtl

; Script `revive` (Ch8, between the Warden's arms and face): knocked-out
; members come back at 5/16 (~31%) of max HP with no status; the rest are
; left exactly as they are, so the first phase's damage still counts.
PartyReviveSome:
 php
 AI16
 ldx #0
-
 lda chars+CHR_HP,x
 bne +
 lda chars+CHR_MHP,x
 lsr a
 lsr a
 sta t0
 lsr a
 lsr a
 clc
 adc t0
 bne ++
 inc a
++
 sta chars+CHR_HP,x
 A8
 stz chars+CHR_STATUS,x
 A16
+
 txa
 clc
 adc #CHR_SIZE
 tax
 cpx #CHR_SIZE*4
 bne -
 plp
 rtl

; Carry set if every character is at full HP and LP with no status.
PartyIsRested:
 php
 AI16
 ldx #0
-
 lda chars+CHR_HP,x
 cmp chars+CHR_MHP,x
 bne @no
 lda chars+CHR_LP,x
 cmp chars+CHR_MLP,x
 bne @no
 lda chars+CHR_STATUS,x
 and #$00FF
 bne @no
 txa
 clc
 adc #CHR_SIZE
 tax
 cpx #CHR_SIZE*4
 bne -
 plp
 sec
 rtl
@no:
 plp
 clc
 rtl

; Teach art A to member X (0-3).
LearnArt:
 php
 AI16
 sta t6
 txa
 jsl CharOffset
 lda t6
 and #$0007
 tay
 lda t6
 lsr a
 lsr a
 lsr a
 sta t7
 txa
 clc
 adc t7
 tax
 A8
 lda BitMask8,y
 ora chars+CHR_ARTS,x
 sta chars+CHR_ARTS,x
 plp
 rtl

; Initialise a new game's state.
NewGameState:
 php
 AI16
 ; clear save area
 ldx #0
-
 stz save_start,x
 inx
 inx
 cpx #save_end - save_start
 bcc -
 ldx #KNOWN_N - 2       ; nothing found out about any enemy yet
-
 lda #0
 sta.l KNOWN,x
 dex
 dex
 bpl -
 lda #$FFFF
 sta party
 sta party+2
 A8
 stz party              ; Mira leads
 A16
 ; characters from the init table (64 bytes each)
 ldx #0
-
 lda CharInitTable,x
 sta chars,x
 inx
 inx
 cpx #CHR_SIZE*4
 bne -
 lda #50
 sta gold
 plp
 rtl

; After a battle the story lets you lose: knocked-out members get 1 HP.
PartyReviveAfterLoss:
 php
 AI16
 ldx #0
-
 lda chars+CHR_HP,x
 bne +
 lda #1
 sta chars+CHR_HP,x
+
 txa
 clc
 adc #CHR_SIZE
 tax
 cpx #4*CHR_SIZE
 bne -
 plp
 rtl
