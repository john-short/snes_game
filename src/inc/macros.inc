; register size helpers
.macro A8
 sep #$20
.endm
.macro A16
 rep #$20
.endm
.macro I8
 sep #$10
.endm
.macro I16
 rep #$10
.endm
.macro AI8
 sep #$30
.endm
.macro AI16
 rep #$30
.endm

; set data bank register to the given bank (clobbers A in 8-bit)
.macro SETDB bank
 pea (\bank << 8) | \bank
 plb
 plb
.endm

; queue a VRAM DMA: src (24-bit label), vram word address, byte count (constants)
.macro QVRAM src, vaddr, count
 php
 AI16
 lda #\vaddr
 sta dmaq_arg_vaddr
 lda #\count
 sta dmaq_arg_len
 lda #(\src) & $ffff
 sta dmaq_arg_src
 A8
 lda #^(\src)
 sta dmaq_arg_src+2
 jsl DmaQueueVram
 plp
.endm

; load a 24-bit pointer (16-bit A)
.macro LPTR label, ptr
 lda #(\label) & $FFFF
 sta \ptr
 lda #^(\label)
 sta \ptr+2
.endm
