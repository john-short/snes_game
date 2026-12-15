; VRAM layout (word addresses)
VRAM_BG12_TILES = $0000   ; 4bpp, 1024 tiles
VRAM_BG3_TILES  = $4000   ; 2bpp
VRAM_BG3_MAP    = $4C00   ; 32x32
VRAM_BG3_MAP_BT = $5400   ; in battle (bg3_alt): BG1/BG2 maps are 32x32 there, so BG3 tiles 384-511 ($4C00) become text tiles
VRAM_BG1_MAP    = $5000   ; 64x32
VRAM_BG2_MAP    = $5800   ; 64x32
VRAM_OBJ_TILES  = $6000   ; 4bpp, 512 tiles

; BG3 text tiles
TILE_EMPTY   = $5F        ; fully transparent
TILE_WIN_TL  = $60
TILE_WIN_T   = $61
TILE_WIN_TR  = $62
TILE_WIN_L   = $63
TILE_WIN_C   = $64
TILE_WIN_R   = $65
TILE_WIN_BL  = $66
TILE_WIN_B   = $67
TILE_WIN_BR  = $68
TILE_CURSOR  = $69
TILE_ARROW   = $6A
TILE_RARROW  = $6C
TILE_ARROW2  = $6D        ; continue arrow, 1 px lower (bob frame)
TILE_IC_POISON  = $70     ; battle status icons (tools/art/font.py ic_*)
TILE_IC_SLEEP   = $71
TILE_IC_SWALLOW = $72
TILE_IC_KO      = $73
TILE_LIST_UP    = $74     ; list scroll markers
TILE_LIST_DOWN  = $75
TEXT_ATTR    = $2000      ; priority bit, palette 0
