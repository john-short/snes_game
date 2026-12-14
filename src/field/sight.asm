; ---------------------------------------------------------------------------
; Guards who watch, and a follower who walks behind the party.
;
; Sight (Ch5, Fort Corvane): an NPC whose move type has the watch bit (mapc
; 'pace_h+watch', $80 in the map data; SpawnMapNpcs turns it into AF_WATCH)
; looks ahead in a cone: up to SIGHT_RANGE cells in the way it faces, and
; |sideways| * 2 <= ahead (one cell wide at 2, two at 4). The cells between
; the guard and the player must all be open: crates, guns, walls and pillars
; hide the party, so the yard is crossed from cover to cover. Spotted, the
; guard's own script runs as if the player had spoken to it (scr_actor = the
; guard), which in the fort means a fight and the guard sent off.
;
; Follower: FollowerTable (below) names who walks behind the party while two
; conditions hold (Hob, from HOB_FREED until the Argus fight). The follower is
; a non-solid actor in the highest free slot (follow_slot); on each player step
; it steps into the cell the player just left, at the player's speed. Script
; actor operand 'follower' ($FD) addresses it, op `follow` re-checks the table
; at once (after the flag that starts it is set).
; ---------------------------------------------------------------------------
SIGHT_RANGE = 4

; Main loop, after BeamCheck: is the player in a watcher's cone?
SightCheck:
 php
 AI16
 lda sight_cool
 beq +
 dec sight_cool
 jmp @done
+
 ldx #2
@guard:
 lda actor_flags,x
 and #AF_ACTIVE | AF_VISIBLE | AF_WATCH
 cmp #AF_ACTIVE | AF_VISIBLE | AF_WATCH
 beq +
 jmp @next
+
 lda actor_tx,x
 sta sight_gx
 lda actor_ty,x
 sta sight_gy
 ; ahead / sideways in the guard's frame
 lda actor_dir,x
 beq @down
 cmp #1
 beq @up
 cmp #2
 beq @left
 lda actor_tx            ; right: ahead = px - gx, side = py - gy
 sec
 sbc sight_gx
 sta sight_fwd
 lda actor_ty
 sec
 sbc sight_gy
 sta sight_lat
 bra @frame
@left:
 lda sight_gx
 sec
 sbc actor_tx
 sta sight_fwd
 lda actor_ty
 sec
 sbc sight_gy
 sta sight_lat
 bra @frame
@down:
 lda actor_ty
 sec
 sbc sight_gy
 sta sight_fwd
 lda actor_tx
 sec
 sbc sight_gx
 sta sight_lat
 bra @frame
@up:
 lda sight_gy
 sec
 sbc actor_ty
 sta sight_fwd
 lda actor_tx
 sec
 sbc sight_gx
 sta sight_lat
@frame:
 lda sight_fwd
 beq @next0
 bmi @next0
 cmp #SIGHT_RANGE + 1
 bcs @next0
 lda sight_lat
 bpl +
 eor #$FFFF
 inc a
+
 asl a
 cmp sight_fwd
 beq +
 bcs @next0
+
 ; the line of sight: cells k = 1 .. ahead-1, sideways round(side * k / ahead)
 lda #1
 sta sight_k
@los:
 lda sight_k
 cmp sight_fwd
 bcs @seen
 jsr SightCell           ; -> t0, t1
 phx
 jsl MapGet
 tax
 lda mt_attr,x
 plx
 and #MT_SOLID
 bne @next0
 inc sight_k
 bra @los
@next0:
 jmp @next
@seen:
 lda actor_script,x
 beq @next0
 sta t6
 lda #180                ; then a moment's grace
 sta sight_cool
 phx
 lda #SFX_BELL
 ldx #0
 jsl SpcSfx
 plx
 stx scr_actor
 lda t6
 jsl RunScript
 bra @done
@next:
 inx
 inx
 cpx #NUM_ACTORS*2
 beq @done
 jmp @guard
@done:
 plp
 rtl

; Cell k on the guard's line of sight -> (t0, t1). Keeps X.
SightCell:
 .ai16
 ; s = round(side * k / ahead): side * k * 2 + ahead, then / (ahead * 2)
 lda sight_lat
 bpl +
 eor #$FFFF
 inc a
+
 sta t2                  ; |side|
 lda #0
 ldy sight_k
-
 clc
 adc t2
 dey
 bne -
 asl a
 clc
 adc sight_fwd
 sta t2                  ; |side| * k * 2 + ahead
 lda sight_fwd
 asl a
 sta t3
 lda #0
 sta t4
-
 lda t2
 cmp t3
 bcc +
 sbc t3
 sta t2
 inc t4
 bra -
+
 lda sight_lat
 bpl +
 lda t4
 eor #$FFFF
 inc a
 sta t4                  ; signed sideways offset
+
 lda actor_dir,x
 cmp #2
 bcs @horiz
 ; facing down/up: x = gx + s, y = gy +- k
 lda sight_gx
 clc
 adc t4
 sta t0
 lda actor_dir,x
 bne +
 lda sight_gy
 clc
 adc sight_k
 sta t1
 rts
+
 lda sight_gy
 sec
 sbc sight_k
 sta t1
 rts
@horiz:
 lda sight_gy
 clc
 adc t4
 sta t1
 lda actor_dir,x
 cmp #2
 bne +
 lda sight_gx
 sec
 sbc sight_k
 sta t0
 rts
+
 lda sight_gx
 clc
 adc sight_k
 sta t0
 rts

; Map loaded (after SpawnMapNpcs), or script op `follow`: spawn the follower
; at the player's cell if a FollowerTable entry holds, else drop the old one.
FollowSpawn:
 php
 AI16
 ldx follow_slot
 beq +
 stz actor_flags,x
 stz follow_slot
+
 ldy #0
@entry:
 tyx
 lda.l FollowerTable,x
 cmp #$FFFF
 beq @done
 jsl CheckCondition
 bcc @skip
 tyx
 lda.l FollowerTable+2,x
 jsl CheckCondition
 bcc @skip
 ; the highest free actor slot
 ldx #(NUM_ACTORS - 1) * 2
-
 lda actor_flags,x
 beq +
 dex
 dex
 bne -
 bra @done               ; no room
+
 stx follow_slot
 lda actor_tx
 sta t0
 lda actor_ty
 sta t1
 lda actor_dir
 sta t2
 phy
 tyx
 lda.l FollowerTable+6,x
 pha
 lda.l FollowerTable+4,x
 ldx follow_slot
 jsl ActorSpawn
 pla
 sta actor_script,x
 ply
 lda #AF_ACTIVE | AF_VISIBLE   ; not solid: the party can walk back through
 sta actor_flags,x
 bra @done
@skip:
 tya
 clc
 adc #8
 tay
 bra @entry
@done:
 plp
 rtl

; The player has just started a step (PlayerControl): the follower steps into
; the cell the player left. A follower left behind by a script move or a
; warp-less jump is put straight there.
FollowStep:
 php
 AI16
 ldx follow_slot
 bne +
 jmp @done
+
 lda actor_flags,x
 and #AF_ACTIVE
 bne +
 jmp @done
+
 ; the cell the player left
 lda actor_dir
 asl a
 tay
 lda actor_tx
 sec
 sbc DirDX,y
 sta t0
 lda actor_ty
 sec
 sbc DirDY,y
 sta t1
 ; finish any step still under way
 lda actor_move,x
 beq +
 stz actor_move,x
 lda actor_tx,x
 asl a
 asl a
 asl a
 asl a
 sta actor_x,x
 lda actor_ty,x
 asl a
 asl a
 asl a
 asl a
 sta actor_y,x
+
 lda actor_speed
 sta actor_speed,x
 ; which way is that from the follower?
 lda t0
 sec
 sbc actor_tx,x
 sta t2                  ; dx
 lda t1
 sec
 sbc actor_ty,x
 sta t3                  ; dy
 ora t2
 beq @done               ; already there
 lda t3
 bne @vert
 lda t2
 cmp #1
 beq @right
 cmp #$FFFF
 beq @left
 bra @jump
@vert:
 lda t2
 bne @jump
 lda t3
 cmp #1
 beq @dn
 cmp #$FFFF
 beq @upw
 bra @jump
@dn:
 lda #0
 bra @step
@upw:
 lda #1
 bra @step
@left:
 lda #2
 bra @step
@right:
 lda #3
@step:
 sta actor_dir,x
 lda t0
 sta actor_tx,x
 lda t1
 sta actor_ty,x
 lda #16
 sta actor_move,x
 bra @done
@jump:
 lda t0
 sta actor_tx,x
 asl a
 asl a
 asl a
 asl a
 sta actor_x,x
 lda t1
 sta actor_ty,x
 asl a
 asl a
 asl a
 asl a
 sta actor_y,x
 lda actor_dir
 sta actor_dir,x
 jsr ActorSetFrame
@done:
 plp
 rtl

; Who follows the party: condition a, condition b (mapc encoding: flag, or
; flag | $8000 for "unless"), field sprite, script when spoken to. $FFFF ends.
FollowerTable:
 .dw F_HOB_FREED, F_ARGUS_BROKEN | $8000, SPR_HOB, SCR_f5_hob_walk
 .dw F_IA_LEAD, F_IA_DONE | $8000, SPR_NOVICE, SCR_a6_ama_walk   ; Interlude A: Novice Ama
 .dw $FFFF
