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
