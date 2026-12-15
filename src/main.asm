; ===========================================================================
;  LANTERN SEA - main assembly file
;  LoROM, FastROM, 2 MB, 8 KB SRAM
;  Convention: the data bank register is $80 everywhere (.dbank checks this).
; ===========================================================================
.include "inc/hw.inc"
.include "inc/macros.inc"
.include "inc/ram.inc"
.include "inc/game.inc"
.include "inc/vram.inc"
.include "battle/battle.inc"
.include "menu/menu.inc"
.include "audio/audio.inc"
.include "maps/map_ids.inc"
.include "data/data_ids.inc"
.include "start.inc"
.include "gfx/faces.inc"
.dbank $80

; ---------------- bank $80: core engine ----------------
.org $808000
.include "core/boot.asm"
.include "core/nmi.asm"
.include "core/util.asm"
.include "core/text.asm"
.include "core/vwf.asm"
.include "core/tables.asm"
.include "gfx/wingrad.asm"
.include "audio/spc.asm"
.include "game/main.asm"
.include "game/party.asm"
.include "game/stubs.asm"

; ---------------- bank $81: field engine ----------------
.org $818000
.include "field/map.asm"
.include "field/actor.asm"
.include "field/field.asm"
.include "field/script.asm"
.include "field/face.asm"
.include "field/anim.asm"
.include "field/light.asm"
.include "field/water.asm"
.include "field/beam.asm"
.include "field/sight.asm"

; ---------------- bank $82: battle ----------------
.org $828000
.include "battle/battle.asm"
.include "battle/bt_draw.asm"
.include "battle/bt_menu.asm"
.include "battle/bt_action.asm"
.include "battle/bt_backdrop.asm"
.include "battle/bt_mode7.asm"
.include "battle/bt_motion.asm"

; ---------------- bank $83: menus ----------------
.org $FE8000                ; battle effects (moves to $FC/$FD when the tilesets leave them)
FX_BANK = $FE
.include "battle/bt_fx.asm"
.include "gfx/battle_fx.asm"

.org $EB8000                ; the Deep Clock's field effects (Chapter 8)
.include "field/clockfx.asm"
.include "gfx/clockfx.asm"
.include "gfx/m7_clock.asm"          ; the Mode 7 clock face (tools/art/m7_clock.py)
.org $DF8000                ; the Codex chart (tools/art/hwchart.py): Mode 7 chars, map, sprites
.include "gfx/hwchart.asm"

.org $868000
.include "field/world.asm"
.include "field/storm.asm"
.include "field/stage.asm"

.org $838000
.include "menu/menu_core.asm"
.include "menu/menu_main.asm"
.include "menu/menu_save.asm"
.include "menu/menu_shop.asm"
.include "menu/title.asm"
.include "menu/menu_opts.asm"
.include "menu/credits.asm"
.include "data/credits.asm"

; ---------------- data ----------------
.include "data/gamedata.asm"

.org $908000
FontChr:
.incbin "gfx/font.chr"
FontChrEnd:
VwfFont:
.incbin "gfx/vwf.bin"
BattleObjChr:
.incbin "gfx/battle_obj.chr"
BattleObjChrEnd:
BattleObjPal:
.incbin "gfx/battle_obj.pal"
VwfShiftTab:                 ; 8 x 256 words: (byte << 8) >> shift (font.py build_shift)
.incbin "gfx/vwf_shift.bin"

.include "gfx/enemies.asm"
.include "gfx/backdrops.asm"
.include "gfx/title.asm"
.include "gfx/tilesets.asm"
.include "audio/audio_data.asm"
.include "gfx/sprites.asm"
.include "gfx/faces.asm"
.include "gfx/battle_party.asm"
LanternChr:
.incbin "gfx/lantern.chr"
LanternPal:
.incbin "gfx/lantern.pal"
.include "maps/maps.asm"
.include "scripts/scripts.asm"
.include "gfx/m7.asm"
.include "gfx/world.asm"

; ---------------- header + vectors ----------------
.org $80FFC0
 .db "LANTERN SEA          "   ; 21 bytes
 .db $30                       ; LoROM + FastROM
 .db $02                       ; ROM + RAM + battery
 .db $0C                       ; 4 MB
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
