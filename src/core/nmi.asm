; ---------------------------------------------------------------------------
; NMI handler, frame sync, DMA queue, joypad.
; ---------------------------------------------------------------------------

NmiVector:
 jml Nmi             ; jump into FastROM bank
Nmi:
 rep #$30
 .ai16
 pha
 phx
 phy
 phb
 phd
 lda #$0000
 tcd
 SETDB $80
 inc play_frames     ; the play clock counts every vblank (field, menus, battles,
 bne +               ; lag frames), not one per loop pass: battles were left out
 inc play_frames+2   ; (whole-game play review). New game / Continue reset it, so
+                    ; the title's frames before that never show
 A8
 lda RDNMI           ; acknowledge
 lda nmi_ready
 bne @upload
 jmp @done
@upload:
 lda #$80
 sta INIDISP         ; force blank during uploads (we are in vblank anyway)

 ; ---- OAM ----
 lda oam_hold            ; a frame handed over halfway through its OAM build (DmaQueueCommon): keep the last
 bne @nooam
 stz OAMADDL
 stz OAMADDH
 lda #$00            ; 1 reg write once
 sta DMAP0
 lda #<OAMDATA
 sta BBAD0
 ldx #oam_buf
 stx A1T0L
 stz A1B0
 ldx #544
 stx DAS0L
 lda #$01
 sta MDMAEN
@nooam:
 ; upload budget for the field (bg3_alt 0): colours + BG3 map + text tiles + the queue share NMI_BUDGET bytes
 ; (OAM's 544 aside). Past it the uploads ran into the picture and its top lines came out black: a new
 ; speaker's page sent face tiles (1152, queued), the palette, the box map with its face hole and 56 text
 ; tiles in one NMI, which ended on line 9-14 (cutscene review r11). Left in nmi_ptr.
 A16
 lda dmaq_count          ; each queue entry costs ~32 bytes of DMA time on top of its bytes (its setup)
 and #$00FF
 asl a
 asl a
 asl a
 asl a
 asl a
 clc
 adc dmaq_bytes
 sta nmi_ptr
 lda #NMI_BUDGET
 sec
 sbc nmi_ptr
 bcs +
 lda #0
+
 sta nmi_ptr
 A8

 ; ---- palette ----
 ; colours only inside vblank: HDMA ch4 (the window gradient) writes CGADD on every picture line, forced blank
 ; or not, so a palette sent from an NMI that began late (a long DMA in the main loop holds it off, as map loads
 ; do) went partly to the wrong colours and stayed (cutscene review r9). Late: next NMI (pal_dirty stays).
 lda SLHV                ; latch the counters
 lda STAT78              ; (resets the OPVCT read order)
 lda OPVCT
 xba
 lda OPVCT
 and #$01
 bne @vbl                ; line 256+
 xba
 cmp #225
 bcc @cglate
@vbl:
 lda pal_dirty
 beq @nopal
 stz pal_dirty
 stz CGADD
 lda #$02            ; 1 reg write twice
 sta DMAP0
 lda #<CGDATA
 sta BBAD0
 ldx #pal_buf
 stx A1T0L
 stz A1B0
 ldx #512
 stx DAS0L
 lda #$01
 sta MDMAEN
 A16
 lda nmi_ptr
 sec
 sbc #512
 bcs +
 lda #0
+
 sta nmi_ptr
 A8
@nopal:
 jsr DmaQueueFlushCg     ; queued colours too, before the big VRAM uploads (below)
@cglate:

 ; ---- BG3 tilemap shadow ----
 ldx #168                ; VWF tiles this NMI (VwfNmiUpload): 2.6 KB (a whole dialogue page or battle list), or
 stx nmi_ptr+2           ; 896 bytes when the 2 KB map goes up too (never more than map + 56 tiles)
 lda bg3_dirty
 beq @nobg3
 lda bg3_hold            ; a panel being built unseen (menu_save.asm): its tiles first, the map once it's done
 bne @nobg3
 ; a canvas clear of more than 48 tiles waiting: it goes up first, whole, and the map waits a frame. A box
 ; opening or a page clear went up 48 tiles a frame beside the map, so for a frame the box showed the old text
 ; with its first 48 tiles blank ("the half-line at the box top", cutscene review r9). Only a clear: deferring
 ; the map for any 48+ tiles (r9) left a face's hole in the box under a whole narration page (review r10)
 lda vwf_clr
 beq +
 ldx vwf_lo
 cpx vwf_hi
 beq +
 bcs +
 A16
 lda vwf_hi
 sec
 sbc vwf_lo
 cmp #56                 ; (56: a battle caption's whole 28x2 canvas goes up with its map, FX r10)
 A8
 bcs @nobg3
+
 lda bg3_alt             ; field: the map waits one NMI when the budget can't take its 2 KB (the queue and
 bne @mapgo              ; colours go first: a face's tiles and palette, then its hole in the box map). Never
 lda nmi_mapw            ; two NMIs running, so a busy queue can't starve the box
 bne @mapgo
 A16
 lda nmi_ptr
 cmp #2048
 A8
 bcs @mapgo
 lda #1
 sta nmi_mapw
 ldx #0                  ; and the text waits with it: new canvas tiles under the old map showed a speaker's
 stx nmi_ptr+2           ; name in the wrong place and colour while the face's hole waited (review r12)
 bra @nobg3
@mapgo:
 stz nmi_mapw
 A16
 lda nmi_ptr
 sec
 sbc #2048
 bcs +
 lda #0
+
 sta nmi_ptr
 A8
 ldx #56
 stx nmi_ptr+2
 stz bg3_dirty
 lda #$80
 sta VMAIN
 ldx #VRAM_BG3_MAP
 lda bg3_alt
 beq +
 ldx #VRAM_BG3_MAP_BT    ; battle
+
 stx VMADDL
 lda #$01            ; 2 regs write once
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 ldx #bg3_buf & $ffff
 stx A1T0L
 lda #^bg3_buf
 sta A1B0
 ldx #2048
 stx DAS0L
 lda #$01
 sta MDMAEN
@nobg3:
 lda vwf_big             ; one whole 196-tile canvas in this NMI (the results panel's level-up pages: a
 beq +                   ; second canvas has no room; shown in two NMIs the page tore, unmapped it showed
 ldx nmi_ptr+2           ; blank: FX review r7). Not when the map went up too: then the next NMI.
 cpx #56
 beq +
 stz vwf_big
 ldx #200
 stx nmi_ptr+2
+
 lda bg3_alt             ; field: text tiles get what the budget left (at least 8 a frame; none while the
 bne @vcap               ; map waits)
 ldx nmi_ptr+2
 beq @novwf
 A16
 lda nmi_ptr
 lsr a
 lsr a
 lsr a
 lsr a
 cmp #8
 bcs +
 lda #8
+
 cmp nmi_ptr+2
 bcs +
 sta nmi_ptr+2
+
 A8
@vcap:
 jsr VwfNmiUpload
@novwf:
 lda bg3_alt             ; a clear held back by the budget keeps the map waiting until all of it is up
 bne +                   ; (field), so the box never shows a half-cleared page with the new map
 ldx vwf_lo
 cpx vwf_hi
 beq @clrkeep
 bcc @clrkeep
+
 stz vwf_clr             ; whatever was waiting of a clear is up now (168 tiles: a whole dialogue canvas)
@clrkeep:

 ; ---- general DMA queue ----
 jsr DmaQueueFlush

 ; ---- scroll + display registers ----
 lda bg1_hofs
 sta BG1HOFS
 lda bg1_hofs+1
 sta BG1HOFS
 lda bg1_vofs
 sta BG1VOFS
 lda bg1_vofs+1
 sta BG1VOFS
 lda bg2_hofs
 sta BG2HOFS
 lda bg2_hofs+1
 sta BG2HOFS
 lda bg2_vofs
 sta BG2VOFS
 lda bg2_vofs+1
 sta BG2VOFS
 lda bg3_hofs
 sta BG3HOFS
 lda bg3_hofs+1
 sta BG3HOFS
 lda bg3_vofs
 sta BG3VOFS
 lda bg3_vofs+1
 sta BG3VOFS
 lda m7_on               ; Mode 7 battle: matrix and centre (bt_mode7.asm)
 ora vista_on            ; or the cutscene vista (field/stage.asm)
 beq +
 lda m7_a
 sta M7A
 lda m7_a+1
 sta M7A
 lda m7_b
 sta M7B
 lda m7_b+1
 sta M7B
 lda m7_c
 sta M7C
 lda m7_c+1
 sta M7C
 lda m7_d
 sta M7D
 lda m7_d+1
 sta M7D
+
 lda m7_on
 ora world_on            ; Mode 7 centre: the Argus battle, the world map or the vista
 ora vista_on
 beq +
 lda m7_x
 sta M7X
 lda m7_x+1
 sta M7X
 lda m7_y
 sta M7Y
 lda m7_y+1
 sta M7Y
 lda world_on            ; world map: this heading's perspective tables' bank
 beq +
 lda bt_on               ; (not in a fight from the world map: the battle's own ch1/ch2
 bne +                   ; tables are in $7E; w_bank there garbled backdrop and party)
 lda w_bank
 sta $4314
 sta $4324
+
 lda tm_shadow
 sta TM
 lda ts_shadow
 sta TS
 lda hdmaen_shadow       ; window masking: the lantern (light.asm, ch3) or battle FX
 and #$48                ; (bt_fx.asm, ch6) only, so menus and lit maps are never masked
 beq +
 lda tmw_shadow
+
 sta TMW
 lda cgwsel_shadow
 sta CGWSEL
 lda cgadsub_shadow
 sta CGADSUB
 sta cgadsub_hdma
 lda coldata_shadow
 sta COLDATA
 lda coldata2_shadow
 sta COLDATA             ; 0 selects no channel: harmless
 lda coldata3_shadow
 sta COLDATA
 lda light_ptr
 sta $4332
 lda light_ptr+1
 sta $4333
 lda water_ptr
 sta $4312
 lda water_ptr+1
 sta $4313
 lda water_cptr
 sta $4322
 lda water_cptr+1
 sta $4323
 lda fx_h6on             ; battle FX (bt_fx.asm): ch6 window table + window selects
 beq +
 lda fx_h6ptr
 sta $4362
 lda fx_h6ptr+1
 sta $4363
 lda fx_w12
 sta W12SEL
 lda fx_wobj
 sta WOBJSEL
 stz WBGLOG
 stz WOBJLOG
+
 lda hw_live             ; field hardware effects (hwfx.asm): ch5-7 tables
 beq +
 lda hw_p5
 sta $4352
 lda hw_p5+1
 sta $4353
 lda hw_p6
 sta $4362
 lda hw_p6+1
 sta $4363
 lda hw_p7
 sta $4372
 lda hw_p7+1
 sta $4373
+
 lda hdmaen_shadow
 sta HDMAEN
 lda mosaic_shadow
 sta MOSAIC
 lda inidisp_shadow
 sta INIDISP
 stz nmi_ready
@done:
 ; a battle's fade-in steps here, in lag frames too, while the status rows render (StartBattle, BT_AFADE)
 lda bt_on               ; (battles only: the field may leave anything at $7E9A04)
 beq @noaf
 lda.l $7E9A04           ; (BT_AFADE, battle.inc)
 beq @noaf
 lda inidisp_shadow
 inc a
 cmp #$0F
 bcc +
 lda #0
 sta.l $7E9A04
 lda #$0F
+
 sta inidisp_shadow
 sta INIDISP
@noaf:
 ; latch presses every vblank, also in lag frames (a press shorter than a slow
 ; main-loop frame was lost: battle list scrolls dropped 8-frame taps)
-
 lda HVBJOY
 and #$01
 bne -
 A16
 lda pad_lprev
 eor #$FFFF
 and JOY1L
 ora pad_latch
 sta pad_latch
 lda JOY1L
 sta pad_lprev
 inc frame_count
 rep #$30
 pld
 plb
 ply
 plx
 pla
 rti

; ---------------------------------------------------------------------------
; DMA queue entry layout (8 bytes):
;   +0 vram word address (2)   +2 source address (3)   +5 length (2)   +7 flags
; flags: 0 = VRAM (inc 1 word), 1 = CGRAM (vaddr low byte = colour index)
; ---------------------------------------------------------------------------
DmaQueueFlush:
 .a8
 .i16
 lda dmaq_count
 bne @go
 rts
@go:
 ldx #$0000
@loop:
 lda dmaq+7,x
 cmp #$01
 beq @cgram
 cmp #$FF                  ; a colour entry DmaQueueFlushCg already sent
 beq @next
 lsr a                     ; flag 2 -> 1 (increment 32), flag 0 -> 0
 ora #$80
 sta VMAIN
 lda #$01
 sta DMAP0
 lda #<VMDATAL
 sta BBAD0
 ldy dmaq+0,x
 sty VMADDL
 bra @common
@cgram:
 lda #$02
 sta DMAP0
 lda #<CGDATA
 sta BBAD0
 lda dmaq+0,x
 sta CGADD
@common:
 ldy dmaq+2,x
 sty A1T0L
 lda dmaq+4,x
 sta A1B0
 ldy dmaq+5,x
 sty DAS0L
 lda #$01
 sta MDMAEN
@next:
 A16
 txa
 clc
 adc #8
 tax
 A8
 dec dmaq_count
 bne @loop
 stz dmaq_count
 A16
 stz dmaq_bytes
 A8
 rts

; The queue's colour (CGRAM) entries, sent right after the palette while the NMI is surely still in vblank;
; DmaQueueFlush then skips them (flag $FF). HDMA ch4 (the window gradient) writes CGADD on every line: a
; colour upload that ran past vblank behind the VRAM ones went to the wrong colours (cutscene review r9:
; the Veil study's yellow backdrop and red floor after a page with a face, ep_veil green after the flood).
DmaQueueFlushCg:
 .a8
 .i16
 lda dmaq_count
 beq @done
 sta nmi_t0
 ldx #$0000
@loop:
 lda dmaq+7,x
 cmp #$01
 bne @next
 lda #$FF
 sta dmaq+7,x
 lda #$02
 sta DMAP0
 lda #<CGDATA
 sta BBAD0
 lda dmaq+0,x
 sta CGADD
 ldy dmaq+2,x
 sty A1T0L
 lda dmaq+4,x
 sta A1B0
 ldy dmaq+5,x
 sty DAS0L
 lda #$01
 sta MDMAEN
@next:
 A16
 txa
 clc
 adc #8
 tax
 A8
 dec nmi_t0
 bne @loop
@done:
 rts

; Queue VRAM upload. Args in dmaq_arg_vaddr, dmaq_arg_src (24-bit), dmaq_arg_len.
; Blocks (waits a frame) when the queue is full or over the per-frame byte budget.
NMI_BUDGET = 2688          ; field NMI: colours + BG3 map + text tiles + queue, bytes, OAM aside (snes9x: 2.9 KB
                           ; + OAM still ran 1-3 lines late on some frames, 3.3 KB to line 3, 4.6 KB to line 14)
DMA_BUDGET = 4096
DmaQueueVram:
 php
 AI16
 lda #$0000
 bra DmaQueueCommon
; Queue VRAM upload with +32 word increment (tilemap columns).
DmaQueueVramCol:
 php
 AI16
 lda #$0002
 bra DmaQueueCommon
; Queue CGRAM upload: dmaq_arg_vaddr = first colour index.
DmaQueueCgram:
 php
 AI16
 lda #$0001
DmaQueueCommon:
 .ai16
 phx
 pha
@retry:
 lda dmaq_count
 and #$00FF
 cmp #DMAQ_MAX
 bcs @wait
 lda dmaq_bytes
 clc
 adc dmaq_arg_len
 cmp #DMA_BUDGET+1
 bcc @ok
 lda dmaq_count            ; allow one oversize transfer if queue empty
 and #$00FF
 beq @ok
@wait:
 lda #1                    ; this wait can come halfway through building the frame's OAM (an actor's new frame
 sta oam_hold              ; queued after a face's tiles in DrawActors): the NMI keeps the last whole OAM, or the
 jsl WaitFrame             ; actors not drawn yet vanish for a frame (cutscene review r10, the clock heart emote)
 stz oam_hold
 bra @retry
@ok:
 lda dmaq_bytes
 clc
 adc dmaq_arg_len
 sta dmaq_bytes
 lda dmaq_count
 and #$00FF
 asl a
 asl a
 asl a
 tax
 lda dmaq_arg_vaddr
 sta dmaq+0,x
 lda dmaq_arg_src
 sta dmaq+2,x
 lda dmaq_arg_src+1
 sta dmaq+3,x
 lda dmaq_arg_len
 sta dmaq+5,x
 pla
 A8
 sta dmaq+7,x
 inc dmaq_count
 A16
 plx
 plp
 rtl

; ---------------------------------------------------------------------------
; WaitFrame: hand the frame to NMI, wait for it, then read the joypad.
; ---------------------------------------------------------------------------
WaitFrame:
 php
 A8
 lda em_on
 beq +
 jsl EmBuild             ; battle: enemies breathe, hover, lunge and shake (ch3, BG1 scroll per line)
 A8
 bra @nolight
+
 lda bt_on               ; a Mode 7 battle has em_on 0 and its own ch3 windows:
 bne @nolight            ; the field's light/cloud build must not run there
 lda light_hold          ; (held by BtShutter: the light stays as it is)
 bne @nolight
 lda hdmaen_shadow       ; (CloudBuild ate half of every Warden frame, FX review r3)
 and #$08
 beq +
 jsl LightBuild          ; lantern light follows the player
 A8
+
@nolight:
 lda water_on
 beq +
 lda light_hold          ; (held by BtShutter)
 bne +
 jsl WaterBuild          ; flood water follows the camera
 A8
+
 lda bd_on
 beq @nobd
 lda $2137               ; latch the scanline: a quarter costs ~48 lines, so late in
 lda $213D               ; the picture (150-224) it waits a frame rather than miss
 xba                     ; this vblank (a lag frame: heavy spells, GOTCHAS)
 lda $213D
 and #$01
 bne @bd                 ; 256+: vblank
 xba
 cmp #150
 bcc @bd
 cmp #225
 bcc @nobd
@bd:
 jsl BdBuild             ; battle backdrop parallax
 A8
@nobd:
 lda m7_on
 beq +
 jsl BtM7Tick            ; Mode 7 battle: turn and zoom the lens
 A8
+
 lda beam_on
 beq +
 lda light_hold          ; (held by BtShutter: its build took ~200 lines a frame, no time for the preload)
 bne +
 jsl BeamBuild           ; the yard searchlight
 A8
+
 lda st_lb_on
 beq +
 jsl StageBuild          ; a cutscene's lighthouse beam (stage.asm)
 A8
+
 lda hw_live
 beq +
 jsl HwBuild             ; field hardware effects (hwfx.asm)
 A8
+
 lda hw_chart
 beq +
 jsl ChartTick           ; the Codex's Mode 7 chart (hwchart.asm)
 A8
+
 lda #$01
 sta nmi_ready
-
 wai
 lda nmi_ready
 bne -
 ; wait for auto-joypad read to finish
-
 lda HVBJOY
 and #$01
 bne -
 A16
 lda JOY1L
 sta pad_held
 eor pad_prev
 and pad_held
 sta pad_pressed
 lda pad_buf
 beq +
 lda pad_latch           ; + presses the NMI saw since the last WaitFrame (pad_buf: battle lists)
 tsb pad_pressed
+
 stz pad_latch
 lda pad_pressed
 sta pad_repeat
 lda pad_held
 sta pad_prev
 ; auto-repeat for direction keys: 16 frame delay then every 4 frames
 A8
 lda pad_held+1
 and #$0F
 beq @norep
 lda pad_pressed+1
 and #$0F
 beq @held
 lda #16
 sta pad_rep_timer
 bra @repdone
@held:
 dec pad_rep_timer
 bne @repdone
 lda #4
 sta pad_rep_timer
 lda pad_held+1
 and #$0F
 ora pad_repeat+1
 sta pad_repeat+1
 bra @repdone
@norep:
 stz pad_rep_timer
@repdone:
 plp
 rtl

; Wait A frames (A 8-bit count in A on entry, any size)
WaitFrames:
 php
 AI16
 and #$00FF
 tax
-
 jsl WaitFrame
 dex
 bne -
 plp
 rtl

; Run the DMA queue immediately (forced blank only).
FlushQueueNow:
 php
 A8
 .i16
 jsr DmaQueueFlush
 plp
 rtl
