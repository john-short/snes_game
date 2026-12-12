; ===========================================================================
;  LANTERN SEA - main assembly file
;  LoROM, FastROM, 2 MB, 8 KB SRAM
; ===========================================================================
.include "inc/hw.inc"
.include "inc/macros.inc"
.include "inc/ram.inc"
.include "inc/vram.inc"
.include "audio/audio.inc"

; ---------------- bank $80: core engine ----------------
.org $808000
.include "core/boot.asm"
.include "core/nmi.asm"
.include "core/util.asm"
.include "core/text.asm"
.include "game/main.asm"
.include "audio/spc.asm"

; ---------------- data banks ----------------
.org $908000
FontChr:
.incbin "gfx/font.chr"
FontChrEnd:

.include "audio/audio_data.asm"

; ---------------- header + vectors ----------------
.org $80FFC0
 .db "LANTERN SEA          "   ; 21 bytes
 .db $30                       ; LoROM + FastROM
 .db $02                       ; ROM + RAM + battery
 .db $0B                       ; 2 MB
 .db $03                       ; 8 KB SRAM
 .db $01                       ; North America
 .db $00                       ; developer id
 .db $00                       ; version
 .dw $FFFF, $0000              ; checksum complement / checksum (fixed by tool)
; native vectors
 .dw 0, 0
 .dw EmptyHandler              ; COP
 .dw EmptyHandler              ; BRK
 .dw EmptyHandler              ; ABORT
 .dw NmiVector                 ; NMI
 .dw 0
 .dw EmptyHandler              ; IRQ
; emulation vectors
 .dw 0, 0
 .dw EmptyHandler              ; COP
 .dw 0
 .dw EmptyHandler              ; ABORT
 .dw EmptyHandler              ; NMI
 .dw Reset                     ; RESET
 .dw EmptyHandler              ; IRQ/BRK
