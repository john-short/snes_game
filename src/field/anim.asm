; ---------------------------------------------------------------------------
; Tileset animation: tile animations (frames DMA'd over a metatile's tiles)
; and palette cycles (colour ranges rotated in pal_buf). Data per tileset:
; TsAnim_<name> (tools/art/build_tilesets.py):
;   .db n; n x { .dw vram word addr, bytes per frame; .db frames, period;
;                .dl frame data }
;   .db m; m x { .db first CGRAM colour, count, period, 0 }
; At most 4 animations and 8 cycles per tileset.
; ---------------------------------------------------------------------------
ANIM_REC = 9
CYC_REC = 4

; Start the animations of tileset_id (call after its tiles/palette are loaded).
AnimInit:
 php
 AI16
 lda tileset_id
 asl a
 clc
 adc tileset_id          ; *3
 tax
 lda.l TsAnimTable,x
 sta anim_ptr
 lda.l TsAnimTable+1,x
 sta anim_ptr+1
 lda anim_ptr
 sta ptr3
 lda anim_ptr+1
 sta ptr3+1
 lda [ptr3]
 and #$00FF
 sta anim_n
 ldx #0
-
 cpx #8
 bcs +
 lda #1
 sta anim_cnt,x
 stz anim_frm,x
 stz anim_off,x
 lda #1
 sta cyc_cnt,x
 sta cyc_cnt+8,x
 inx
 inx
 bra -
+
 ; cycle count byte follows the animation records
 lda anim_n
 asl a
 asl a
 asl a
 clc
 adc anim_n              ; *9
 inc a
 tay
 lda [ptr3],y
 and #$00FF
 sta cyc_n
 plp
 rtl

; One frame of animation. Call once per field frame, before WaitFrame.
AnimTick:
 php
 AI16
 lda hw_chart            ; the Codex chart has the BG tile area (Mode 7): no tile animation
 beq +
 plp
 rtl
+
 lda anim_ptr
 sta ptr3
 lda anim_ptr+1
 sta ptr3+1
 ; ---- tile animations ----
 ldx #0                  ; anim index * 2
 ldy #1                  ; record offset
@anim:
 txa
 lsr a
 cmp anim_n
 bcs @cycles
 dec anim_cnt,x
 bne @nexta
 ; period (record +5)
 phy
 tya
 clc
 adc #5
 tay
 lda [ptr3],y
 and #$00FF
 sta anim_cnt,x
 ply
 ; next frame
 inc anim_frm,x
 phy
 iny
 iny
 lda [ptr3],y            ; bytes per frame
 sta dmaq_arg_len
 clc
 adc anim_off,x
 sta anim_off,x
 iny
 iny
 lda [ptr3],y            ; frames
 and #$00FF
 cmp anim_frm,x
 bne +
 stz anim_frm,x
 stz anim_off,x
+
 iny
 iny                     ; frame data pointer
 lda [ptr3],y
 clc
 adc anim_off,x
 sta dmaq_arg_src
 iny
 lda [ptr3],y
 and #$FF00
 xba
 sep #$20
 sta dmaq_arg_src+2
 rep #$20
 lda 1,s
 tay
 lda [ptr3],y            ; vram address
 sta dmaq_arg_vaddr
 jsl DmaQueueVram
 ply
@nexta:
 tya
 clc
 adc #ANIM_REC
 tay
 inx
 inx
 cpx #8
 bcc @anim
@cycles:
 ; ---- palette cycles ----
 ; y = offset of the cycle count byte
 lda anim_n
 asl a
 asl a
 asl a
 clc
 adc anim_n
 inc a
 inc a                   ; first cycle record
 tay
 ldx #0
@cyc:
 txa
 lsr a
 cmp cyc_n
 bcs @done
 dec cyc_cnt,x
 bne @nextc
 phx
 phy
 iny
 iny
 lda [ptr3],y            ; period
 and #$00FF
 sta cyc_cnt,x
 dey
 lda [ptr3],y            ; count
 and #$00FF
 sta t5
 dey
 lda [ptr3],y            ; first colour
 and #$00FF
 sta t6
 asl a
 tax                     ; pal_buf offset of the first colour
 ; rotate right by one: last colour moves to the front
 lda t5
 dec a
 asl a
 sta t7
 txa
 clc
 adc t7
 tax                     ; x = last
 lda pal_buf,x
 pha
 ldy t5
 dey
 beq @put
-
 lda pal_buf-2,x
 sta pal_buf,x
 dex
 dex
 dey
 bne -
@put:
 pla
 sta pal_buf,x
 ; upload just this range
 lda t6
 sta dmaq_arg_vaddr
 asl a
 clc
 adc #pal_buf
 sta dmaq_arg_src
 sep #$20
 lda #$00
 sta dmaq_arg_src+2
 rep #$20
 lda t5
 asl a
 sta dmaq_arg_len
 jsl DmaQueueCgram
 ply
 plx
@nextc:
 iny
 iny
 iny
 iny
 inx
 inx
 cpx #16
 bcc @cyc
@done:
 plp
 rtl
