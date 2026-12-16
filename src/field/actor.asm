; ---------------------------------------------------------------------------
; Field actors: spawning, movement, animation, sprite drawing.
; Actor 0 is the player. Index registers hold actor*2.
; ---------------------------------------------------------------------------

AF_ACTIVE  = $01
AF_VISIBLE = $02
AF_SOLID   = $04
AF_FIXDIR  = $08
AF_WATCH   = $10               ; a guard with a sight cone (sight.asm)
AF_STROLL  = $40               ; an NPC's own wander/pace step: 1 px/frame (16 f/cell), slower than Mira (playtest r2)
AF_POSE    = $20               ; holding a pose frame (stage op pose): ActorSetFrame leaves actor_frame alone

MT_STILL  = 0
MT_WANDER = 1
MT_PACEH  = 2
MT_PACEV  = 3
MT_FACE   = 4
FOG_SEE   = 72              ; fog maps: still actors farther than this (octagon, px) are not drawn
MT_CHEST  = 5               ; treasure chest: cond flag = opened (shows 'up' frame)
; MT_SWING = 6: a pendulum (field/clockfx.asm moves and draws it)


; Remove all actors.
ActorsClear:
 php
 AI16
 stz spr_pal_n           ; sprite palette slots are handed out again
 ldx #0
-
 stz actor_flags,x
 lda #$FFFF
 sta actor_upl,x
 inx
 inx
 cpx #NUM_ACTORS*2
 bne -
 plp
 rtl

; Spawn actor X (index*2) at tile (t0,t1), gfx A, dir t2. Default solid+visible.
ActorSpawn:
 php
 AI16
 phy
 sta actor_gfx,x
 lda t0
 sta actor_tx,x
 asl a
 asl a
 asl a
 asl a
 sta actor_x,x
 sta actor_home_x,x
 lda t1
 sta actor_ty,x
 asl a
 asl a
 asl a
 asl a
 sta actor_y,x
 sta actor_home_y,x
 lda t2
 sta actor_dir,x
 stz actor_move,x
 stz actor_anim,x
 stz actor_mtype,x
 stz actor_script,x
 lda #2
 sta actor_speed,x
 lda #$FFFF
 sta actor_upl,x
 lda #60
 sta actor_mtimer,x
 lda #AF_ACTIVE | AF_VISIBLE | AF_SOLID
 sta actor_flags,x
 jsr ActorPickPalette
 jsr ActorSetFrame
 ply
 plp
 rtl

; ActorPickPalette for script.asm (OpSetLeader): X = actor index*2
ActorPickPaletteL:
 php
 AI16
 jsr ActorPickPalette
 plp
 rtl

; actor_pal,x = OAM attribute (high byte) for the sheet's palette: each sheet
; names a palette id; ids are given OBJ palette slots in spawn order per map.
ActorPickPalette:
 .ai16
 stz actor_pal,x       ; not worn yet (SprPalReclaim)
 lda actor_gfx,x
 asl a
 asl a
 phx
 tax
 lda.l SpriteSheetTable+3,x
 plx
 and #$00FF
 jsl SprPalSlot
 asl a                 ; palette bits 1-3 of attribute byte
 ora #$20              ; priority 2
 xba
 sta actor_pal,x       ; attribute in high byte
 rts

; A = palette id -> A = OBJ palette slot (0-7), uploading it if new.
SprPalSlot:
 php
 AI16
 phx
 phy
 sta spr_pal_tmp
 ldx #0
-
 cpx spr_pal_n
 bcs @new
 lda spr_pal_ids,x
 cmp spr_pal_tmp
 beq @match
 inx
 inx
 bra -
@match:                  ; already loaded: in slot 7 (the portrait face's OBJ palette 3) move it to a
 cpx #14                 ; slot nobody visible wears if there is one (Hask, review r5: the arrival
 bne @found              ; scene left Osk's palette in slot 7 and the elders' scene reused it)
 lda map_flags
 and #256
 bne @found              ; (storm maps: slot 7 is the rain's anyway)
 jsr SprPalReclaim
 bcc @reuse
 ldx #14
 bra @found
@new:
 lda map_flags
 and #256                ; storm maps keep the last slot (OBJ palette 3) for the rain
 bne @storm
 cpx #14
 bcc +
 phx                     ; the 8th slot (OBJ palette 3) is the portrait face's while it shows, so
 jsr SprPalReclaim       ; first reuse one no visible actor wears (a cast scene on a busy map;
 pla                     ; Osk at Hask wore the face's colours, review r4)
 bcc @reuse
 tax
 cpx #16
 bcc +                   ; slot 7 still free: take it
 ldx #14                 ; more than 8 palettes in view: share the last slot
 bra @found
@storm:
 cpx #14
 bcc +
 jsr SprPalReclaim
 bcc @reuse
 ldx #12
 bra @found
@reuse:
 lda spr_pal_tmp
 sta spr_pal_ids,x
 jsr SprPalUpload
 bra @found
+
 lda spr_pal_tmp
 sta spr_pal_ids,x
 inx
 inx
 stx spr_pal_n
 dex
 dex
 jsr SprPalUpload
@found:
 txa
 lsr a
 eor #4                  ; slots 0-3 live in OBJ palettes 4-7 (colour math)
 ply
 plx
 plp
 rtl

; Find a palette slot (X = 0..spr_pal_n-2, step 2) that no active, visible actor wears.
; Carry clear: X = that slot. Carry set: none. An actor being set up has actor_pal 0
; (ActorPickPalette clears it first), so it never pins a slot. Staging r3: Hask and the
; Tern picket hold 8 NPC palettes, so the cast shared slot 7 and wore the wrong colours.
SprPalReclaim:
 .ai16
 ldx spr_pal_n
@slot:
 dex
 dex
 bmi @none
 cpx #14                 ; never OBJ palette 3: the portrait face borrows it (face_psave)
 beq @slot
 txa
 lsr a
 eor #4                  ; slot -> OBJ palette
 asl a
 xba                     ; attribute bits 9-11 of actor_pal
 sta spr_pal_cmp
 ldy #(NUM_ACTORS-1)*2
@act:
 lda actor_flags,y
 and #AF_ACTIVE | AF_VISIBLE
 cmp #AF_ACTIVE | AF_VISIBLE
 bne @next
 lda actor_pal,y
 beq @next
 and #$0E00
 cmp spr_pal_cmp
 beq @slot               ; worn: try the next slot
@next:
 dey
 dey
 bpl @act
 clc
 rts
@none:
 sec
 rts

; Copy palette spr_pal_ids,x into OBJ palette slot x/2 (keeps t0 and ptr0).
SprPalUpload:
 .ai16
 lda t0
 pha
 lda ptr0
 pha
 lda ptr0+2
 pha
 phx
 lda spr_pal_ids,x
 asl a
 asl a
 asl a
 asl a
 asl a                   ; *32
 clc
 adc #SpritePalettes & $FFFF
 sta ptr0
 lda #^SpritePalettes
 sta ptr0+2
 lda #32
 sta t0
 cpx #14                 ; slot 7 = OBJ palette 3, which a dialogue face borrows:
 bne @load               ; while a face shows, park the palette in face_psave so
 lda face_cur            ; FaceOff puts it in place (else the face recolours)
 beq @load
 phy
 ldy #30
-
 lda [ptr0],y
 sta face_psave,y
 dey
 dey
 bpl -
 ply
 bra @done
@load:
 txa
 asl a
 asl a
 asl a                   ; slot*16
 eor #$40                ; slot ^ 4: the first four slots take colour math
 clc
 adc #128
 jsl PaletteLoad
@done:
 plx
 pla
 sta ptr0+2
 pla
 sta ptr0
 pla
 sta t0
 rts

; Re-upload every allocated sprite palette (after a battle or the menu).
SprPalRefresh:
 php
 AI16
 phx
 ldx #0
-
 cpx spr_pal_n
 bcs +
 jsr SprPalUpload
 inx
 inx
 bra -
+
 plx
 plp
 rtl

; Re-pick actor X's palette (after its sheet changed). jsl entry.
ActorRepalette:
 php
 AI16
 jsr ActorPickPalette
 plp
 rtl

; Set actor_frame from direction and walk animation.
ActorSetFrame:
 .ai16
 lda actor_flags,x
 and #AF_POSE
 beq +
 rts
+
 lda actor_dir,x
 cmp #3                ; facing right: the sheet's own relit right frames, if it has them
 bne @dirf
 phx
 lda actor_gfx,x
 tax
 lda.l RightFrame,x
 plx
 and #$00FF
 cmp #$00FF
 beq @dirf
 sta t7
 bra @havef
@dirf:
 lda actor_dir,x
 asl a
 tay
 lda DirFrame,y
 sta t7
@havef:
 lda actor_move,x
 beq @stand
 lda actor_anim,x
 lsr a
 lsr a
 lsr a
 and #$0003            ; 0..3 -> step 1,0,2,0
 tay
 lda StepFrames,y
 and #$00FF
 clc
 adc t7
 sta actor_frame,x
 rts
@stand:
 lda t7
 sta actor_frame,x
 rts

; Is tile (t0,t1) blocked for actor X? Returns carry set if blocked.
; Checks map attributes and other solid actors' tile positions.
TileBlocked:
 php
 AI16
 phx
 stx t6
 lda t0
 cmp map_w
 bcs @blocked
 lda t1
 cmp map_h
 bcs @blocked
 jsl MapGet
 tax
 lda mt_attr,x
 and #MT_SOLID
 bne @blocked
 ; actors
 ldx #0
@act:
 cpx t6
 beq @next
 lda actor_flags,x
 and #AF_ACTIVE | AF_SOLID
 cmp #AF_ACTIVE | AF_SOLID
 bne @next
 lda actor_tx,x
 cmp t0
 bne @next
 lda actor_ty,x
 cmp t1
 beq @blocked
@next:
 inx
 inx
 cpx #NUM_ACTORS*2
 bne @act
 plx
 plp
 clc
 rtl
@blocked:
 plx
 plp
 sec
 rtl

; Try to start moving actor X one tile in direction A. Carry set = blocked.
ActorTryMove:
 php
 AI16
 sta actor_dir,x
 asl a
 tay
 lda actor_tx,x
 clc
 adc DirDX,y
 sta t0
 lda actor_ty,x
 clc
 adc DirDY,y
 sta t1
 jsl TileBlocked
 bcs @no
 lda t0
 sta actor_tx,x
 lda t1
 sta actor_ty,x
 lda #16
 sta actor_move,x
 plp
 clc
 rtl
@no:
 jsr ActorSetFrame
 plp
 sec
 rtl

; Advance movement of actor X by its speed. Returns carry set when the actor
; just arrived on its tile this frame.
ActorStep:
 php
 AI16
 lda actor_move,x
 beq @idle
 lda actor_dir,x
 asl a
 tay
 lda actor_speed,x
 sta t7
 lda actor_flags,x
 and #AF_STROLL
 beq +
 lda #1
 sta t7
+
 ; x += dx*speed
 lda DirDX,y
 beq @noxm
 bmi @left
 lda actor_x,x
 clc
 adc t7
 sta actor_x,x
 bra @noxm
@left:
 lda actor_x,x
 sec
 sbc t7
 sta actor_x,x
@noxm:
 lda DirDY,y
 beq @noym
 bmi @up
 lda actor_y,x
 clc
 adc t7
 sta actor_y,x
 bra @noym
@up:
 lda actor_y,x
 sec
 sbc t7
 sta actor_y,x
@noym:
 inc actor_anim,x
 lda actor_move,x
 sec
 sbc t7
 bpl +
 lda #0
+
 sta actor_move,x
 bne @moving
 ; arrived: snap to tile
 lda actor_flags,x
 and #$FFBF                ; ~AF_STROLL
 sta actor_flags,x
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
 jsr ActorSetFrame
 plp
 sec
 rtl
@moving:
 jsr ActorSetFrame
@idle:
 plp
 clc
 rtl

; NpcThink's own steps stroll (AF_STROLL): set before ActorTryMove, dropped again if the step was refused
; (carry set). Keeps A and carry.
NpcStrollOn:
 pha
 lda actor_flags,x
 ora #AF_STROLL
 sta actor_flags,x
 pla
 rts
NpcStrollOff:
 bcc +
 pha
 lda actor_flags,x
 and #$FFBF                ; ~AF_STROLL
 sta actor_flags,x
 pla
 sec
+
 rts

; Autonomous NPC movement for actors 1..15.
NpcThink:
 php
 AI16
 ldx #2
@loop:
 lda actor_flags,x
 and #AF_ACTIVE
 bne +
 jmp @next
+
 lda actor_move,x
 beq @think
 jsl ActorStep
 jmp @next
@think:
 lda actor_mtype,x
 bne +
 jmp @next
+
 cmp #MT_SWING           ; pendulums move by themselves (clockfx.asm)
 bne +
 jmp @next
+
 dec actor_mtimer,x
 beq +
 jmp @next
+
 lda #90
 jsl RandRangeFx
 clc
 adc #50
 sta actor_mtimer,x
 lda actor_mtype,x
 cmp #MT_WANDER
 beq @wander
 cmp #MT_PACEH
 beq @paceh
 cmp #MT_PACEV
 beq @pacev
 cmp #MT_FACE
 beq @face
 jmp @next
@face:
 lda #4
 jsl RandRangeFx
 sta actor_dir,x
 jsr ActorSetFrame
 jmp @next
@wander:
 lda #4
 jsl RandRangeFx
 pha
 ; stay within 3 tiles of home
 asl a
 tay
 lda actor_tx,x
 clc
 adc DirDX,y
 asl a
 asl a
 asl a
 asl a
 sec
 sbc actor_home_x,x
 bpl +
 eor #$FFFF
 inc a
+
 cmp #49
 bcs @toofar
 lda actor_ty,x
 clc
 adc DirDY,y
 asl a
 asl a
 asl a
 asl a
 sec
 sbc actor_home_y,x
 bpl +
 eor #$FFFF
 inc a
+
 cmp #49
 bcs @toofar
 pla
 jsr NpcStrollOn
 jsl ActorTryMove
 jsr NpcStrollOff
 jmp @next
@toofar:
 pla
 jmp @next
@paceh:
 lda actor_dir,x
 cmp #2
 beq +
 lda #2
 bra @pace
+
 lda #3
 bra @pace
@pacev:
 lda actor_dir,x
 beq +
 lda #0
 bra @pace
+
 lda #1
@pace:
 jsr NpcStrollOn
 jsl ActorTryMove
 jsr NpcStrollOff
 bcs +
 jmp @next
+
 ; blocked: turn around next time
@next:
 inx
 inx
 cpx #NUM_ACTORS*2
 beq +
 jmp @loop
+
 plp
 rtl

; Draw all visible actors into OAM (sorted by y), uploading frames as needed.
DrawActors:
 php
 AI16
 lda st_sky              ; looking up through a glass (stage op sky): no actors
 beq +
 plp
 rtl
+
 ; build sort list
 ldx #0
 ldy #0
@build:
 lda actor_flags,x
 and #AF_ACTIVE | AF_VISIBLE
 cmp #AF_ACTIVE | AF_VISIBLE
 bne +
 txa
 sta actor_sort,y
 iny
 iny
+
 inx
 inx
 cpx #NUM_ACTORS*2
 bne @build
 sty t5                ; list length * 2
 ; insertion sort by actor_y (descending so lower actors get lower OAM index)
 ldy #2
@sort:
 cpy t5
 bcs @sorted
 lda actor_sort,y
 sta t4                ; key actor
 tax
 lda actor_y,x
 sta t3
 phy
@inner:
 cpy #0
 beq @place
 lda actor_sort-2,y
 tax
 lda actor_y,x
 cmp t3
 bcs @place            ; previous y >= key y: stop
 lda actor_sort-2,y
 sta actor_sort,y
 dey
 dey
 bra @inner
@place:
 lda t4
 sta actor_sort,y
 ply
 iny
 iny
 bra @sort
@sorted:
 ldy #0
@draw:
 cpy t5
 bcs @done
 lda actor_sort,y
 tax
 phy
 jsr DrawOneActor
 ply
 iny
 iny
 bra @draw
@done:
 plp
 rtl

; X = actor*2
DrawOneActor:
 .ai16
 lda actor_mtype,x       ; a pendulum is drawn by ClockFrame (clockfx.asm)
 and #$007F
 cmp #MT_SWING
 bne +
 rts
+
 ; fog maps (Mire Light): a still NPC or chest out past the lantern's light is lost in
 ; the fog (OBJ palettes 0-3 skip colour math, so it would float bright over it).
 ; Moving actors (bog-lights) and the party stay drawn. Art review r1 item 2.
 cpx #2
 bcc @seen
 lda fog_lv              ; a fog map with every marker lamp lit (fog_lv 0) hides nothing
 and #$00FF
 beq @seen
 lda actor_mtype,x
 and #$00FF
 cmp #MT_CHEST
 beq @fogtest
 cmp #MT_STILL
 bne @seen
 lda actor_script,x      ; a lit marker post (a still lantern with no script) stays vivid
 beq @seen
@fogtest:
 lda actor_x,x
 sec
 sbc actor_x
 bpl +
 eor #$FFFF
 inc a
+
 sta t0
 cmp #FOG_SEE
 bcs @lost
 lda actor_y,x
 sec
 sbc actor_y
 bpl +
 eor #$FFFF
 inc a
+
 cmp #FOG_SEE
 bcs @lost
 clc
 adc t0
 cmp #FOG_SEE * 3 / 2
 bcc @seen
@lost:
 rts
@seen:
 lda actor_x,x
 sec
 sbc cam_x
 sta t0
 clc
 adc #16
 cmp #256+32
 bcc +
 rts                   ; off screen horizontally
+
 lda actor_y,x
 sec
 sbc cam_y
 sta t1
 clc
 adc #24
 cmp #224+24
 bcc +
 rts
+
 ; upload frame if changed
 lda actor_frame,x
 cmp actor_upl,x
 beq @uploaded
 sta actor_upl,x
 jsr UploadActorFrame
@uploaded:
 ; slot tile = (i & 7)*2 + (i >> 3)*48 ; i = x/2
 txa
 lsr a
 sta t6
 and #$0007
 asl a
 sta t7
 lda t6
 and #$0008
 beq +
 lda t7
 clc
 adc #48
 sta t7
+
 ; attribute: palette/priority from actor_pal, hflip when facing right unless the sheet has right frames
 lda actor_pal,x
 sta t3
 lda actor_dir,x
 cmp #3
 bne @noflip
 lda actor_flags,x     ; a held pose has no right-facing frame: mirror it
 and #AF_POSE
 bne @flip
 phx
 lda actor_gfx,x
 tax
 lda.l RightFrame,x
 plx
 and #$00FF
 cmp #$00FF
 bne @noflip           ; the sheet has relit right frames (sprites.py RightFrame)
@flip:
 lda t3
 ora #$4000
 sta t3
@noflip:
 ; top 16x16 at (x, y-8-1)
 lda t1
 sta t4                ; keep base y
 sec
 sbc #9
 sta t1
 lda t7
 ora t3
 sta t2
 lda #1
 jsl OamPut
 ; bottom row 8x8s at y+8-1
 lda t4
 clc
 adc #7
 sta t1
 lda t3
 and #$4000
 bne @flipped
 lda t7
 clc
 adc #32
 ora t3
 sta t2
 lda #0
 jsl OamPut
 lda t0
 clc
 adc #8
 sta t0
 lda t7
 clc
 adc #33
 ora t3
 sta t2
 lda #0
 jsl OamPut
 rts
@flipped:
 lda t7
 clc
 adc #33
 ora t3
 sta t2
 lda #0
 jsl OamPut
 lda t0
 clc
 adc #8
 sta t0
 lda t7
 clc
 adc #32
 ora t3
 sta t2
 lda #0
 jsl OamPut
 rts

; Queue the 3 tile rows of actor X's current frame into its VRAM slot.
UploadActorFrame:
 .ai16
 phx
 ; source = sheet base + frame*192
 lda actor_gfx,x
 asl a
 asl a
 tax
 lda.l SpriteSheetTable,x
 sta t2
 lda.l SpriteSheetTable+1,x
 sta t2+1
 lda 1,s
 tax              ; t2/t3 low = 24-bit base (t2 lo word, t3 lo byte = bank)
 lda actor_frame,x
 asl a
 asl a
 asl a
 asl a
 asl a
 asl a                 ; *64
 sta t6
 asl a                 ; *128
 clc
 adc t6                ; *192
 clc
 adc t2
 sta t2
 ; slot tile
 txa
 lsr a
 sta t6
 and #$0007
 asl a
 sta t7
 lda t6
 and #$0008
 beq +
 lda t7
 clc
 adc #48
 sta t7
+
 ; vram word address = VRAM_OBJ + tile*16
 lda t7
 asl a
 asl a
 asl a
 asl a
 clc
 adc #VRAM_OBJ_TILES
 sta t6
 ldx #3
@row:
 lda t6
 sta dmaq_arg_vaddr
 lda t2
 sta dmaq_arg_src
 A8
 lda t3
 sta dmaq_arg_src+2
 A16
 lda #64
 sta dmaq_arg_len
 jsl DmaQueueVram
 lda t2
 clc
 adc #64
 sta t2
 lda t6
 clc
 adc #16*16
 sta t6
 dex
 bne @row
 plx
 rts
