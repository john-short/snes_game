#!/usr/bin/env python3
"""Field sprite sheets: builds every character sheet and the 8 sprite palettes.

Output: build/gfx/sprites.chr (all frames, 192 bytes each), build/gfx/sprpal.bin,
        build/gfx/sprites.asm (SpriteSheetTable + SPR_* constants)."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))

import gfx  # noqa: E402
import chars  # noqa: E402
from pixel import Canvas  # noqa: E402

# 8 sprite palettes
PALETTES = [
    # 0 Mira: auburn hair, sea-blue coat, dark trousers, brass accent
    chars.palette('#f4cca4', '#b4442c', '#3c6cb4', '#4c3c34', '#e0b040'),
    # 1 Osk: dark hair, oilskin yellow-brown, grey trousers
    chars.palette('#c89068', '#2c2420', '#b08a3c', '#585860', '#806040'),
    # 2 Pell: blond, academy green robe
    chars.palette('#f8d8b8', '#e8cc70', '#4c8c5c', '#3c4c44', '#d0d0e0'),
    # 3 Tamsin: black hair, admiralty navy, white
    chars.palette('#e8b890', '#202030', '#2c3c7c', '#e8e8e0', '#c8a040'),
    # 4 villagers A: brown hair, green / tan
    chars.palette('#f0c49c', '#6c4428', '#6c8c3c', '#8c7458', '#c86c3c'),
    # 5 villagers B: grey/blond, red/blue
    chars.palette('#e8b48c', '#a8a8a0', '#a43c3c', '#3c4c7c', '#e0d0a0'),
    # 6 soldiers / admiralty
    chars.palette('#e4b088', '#3c2c24', '#34446c', '#2c2c3c', '#d4b048'),
    # 7 tidewives / mystics: purple robes, pale
    chars.palette('#dcc0b0', '#e0e0e8', '#6c3c7c', '#4c2c5c', '#40c0b0'),
]

# sheets: name -> (palette, hair, dress)
SHEETS = [
    ('mira', 0, 'long', False),
    ('osk', 1, 'short', False),
    ('pell', 2, 'spiky', False),
    ('tamsin', 3, 'bun', False),
    ('hob', 4, 'bald', False),        # Mira's father
    ('rhee', 5, 'bun', True),         # aunt Rhee
    ('villager_m', 4, 'short', False),
    ('villager_f', 4, 'long', True),
    ('villager_m2', 5, 'cap', False),
    ('villager_f2', 5, 'bun', True),
    ('child', 4, 'spiky', False),
    ('elder', 5, 'bald', False),
    ('sailor', 5, 'cap', False),
    ('soldier', 6, 'cap', False),
    ('officer', 6, 'short', False),
    ('corvane', 6, 'short', False),
    ('tidewife', 7, 'long', True),
    ('scholar', 2, 'short', False),
    ('proctor', 7, 'cap', False),
    ('solenne', 7, 'bun', True),
]

FRAMES_PER_SHEET = 9


def frame_bytes(canvas):
    """16x24 canvas (palette-local indices 0-15) -> 192 bytes: 3 rows of 2 tiles."""
    out = bytearray()
    for ty in range(3):
        for tx in range(2):
            px = []
            for y in range(8):
                px += canvas.px[ty * 8 + y][tx * 8:tx * 8 + 8]
            out += gfx.encode_tile(px, 4)
    return bytes(out)


def extra_sheets():
    """Non-human field objects drawn by hand: chest, sparkle, boat... (one frame
    repeated to fill 9)."""
    sheets = []
    # treasure chest (palette 1 - Osk's browns/brass): frame 0 closed, frame 3 open
    O, WD, WDD, BD, BDD, WH, IN = 1, 13, 14, 6, 7, 12, 9

    def chest_closed():
        c = Canvas(16, 24)
        c.rect(1, 11, 14, 12, WD)
        c.hline(1, 11, 14, WD)
        c.hline(2, 12, 12, BD)            # lid highlight band
        c.rect(1, 15, 14, 1, WDD)         # lid seam
        c.hline(1, 22, 14, WDD)
        for x in (3, 12):
            c.vline(x, 11, 12, BD)
            c.vline(x + 1, 11, 12, BDD)
        c.rect(6, 14, 4, 4, BD)           # lock plate
        c.hline(6, 17, 4, BDD)
        c.set(7, 15, O); c.set(8, 15, O); c.set(7, 16, O)
        c.set(2, 12, WH)
        c.outline(O)
        return c

    def chest_open():
        c = Canvas(16, 24)
        c.rect(1, 6, 14, 6, WD)           # raised lid seen from the front
        c.hline(1, 6, 14, BD)
        c.hline(1, 11, 14, WDD)
        for x in (3, 12):
            c.vline(x, 6, 6, BD)
        c.rect(2, 12, 12, 4, IN)          # dark interior
        c.set(5, 13, WH); c.set(9, 14, WH); c.set(11, 13, BD)
        c.rect(1, 16, 14, 7, WD)
        c.hline(1, 16, 14, BD)
        c.hline(1, 22, 14, WDD)
        for x in (3, 12):
            c.vline(x, 16, 7, BD)
            c.vline(x + 1, 16, 7, BDD)
        c.rect(6, 16, 4, 3, BD)
        c.outline(O)
        return c
    closed, opened = chest_closed(), chest_open()
    chest = closed
    sheets.append(('chest', 1, [closed, closed, closed, opened, opened, opened, closed, closed, closed]))
    # sparkle / save lantern glow (palette 0 accent)
    glow = Canvas.from_text([
        "................",
        "................",
        "................",
        "................",
        ".......aa.......",
        "......awwa......",
        ".......aa.......",
        "......oooo......",
        ".....oAaaAo.....",
        "....oAawwaAo....",
        "....oawwwwao....",
        "....oawwwwao....",
        "....oAawwaAo....",
        ".....oAaaAo.....",
        "......oooo......",
        ".......oo.......",
        "......oAAo......",
        ".....oAAAAo.....",
        ".....oooooo.....",
        "................",
        "................",
        "................",
        "................",
        "................",
    ], chars.SLOT)
    sheets.append(('lantern', 0, [glow] * 9))
    return sheets


def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    data = bytearray()
    table = []
    for name, pal, hair, dress in SHEETS:
        frames = chars.character_frames(hair, dress)
        table.append((name, pal, len(data)))
        for f in frames:
            data += frame_bytes(f)
    for name, pal, frames in extra_sheets():
        table.append((name, pal, len(data)))
        for f in frames:
            data += frame_bytes(f)
    open(os.path.join(outdir, 'sprites.chr'), 'wb').write(data)
    pal = bytearray()
    for p in PALETTES:
        pal += gfx.palette_bytes(p)
    open(os.path.join(outdir, 'sprpal.bin'), 'wb').write(pal)
    # sprite data may exceed a bank: split into 32 KB chunks
    banks = (len(data) + 0x7FFF) // 0x8000
    with open(os.path.join(outdir, 'sprites.asm'), 'w') as f:
        f.write('; generated by tools/art/sprites.py\n')
        for i, (name, _, _) in enumerate(table):
            f.write(f'SPR_{name.upper()} = {i}\n')
        f.write(f'SPRITE_BANK0 = $A8\n')
        f.write('.org $A88000\nSpritePalettes:\n .incbin "gfx/sprpal.bin"\n')
        f.write('SpriteSheetTable:\n')
        # pointer to frame 0 of each sheet + palette (sheets never straddle banks)
        layout = []
        bank_used = 256 + 4 * len(table)
        bank = 0xA8
        chunks = []
        cur = bytearray()
        start_bank_off = bank_used
        offsets = {}
        for (name, pal, off) in table:
            size = FRAMES_PER_SHEET * 192
            if bank_used + size > 0x8000:
                chunks.append((bank, cur))
                bank += 1
                bank_used = 0
                cur = bytearray()
            addr = (bank << 16) | (0x8000 + bank_used)
            offsets[name] = addr
            cur += data[off:off + size]
            bank_used += size
        chunks.append((bank, cur))
        for (name, pal, off) in table:
            f.write(f' .dl ${offsets[name]:06X}\n .db {pal}\n')
        for i, (bank, chunk) in enumerate(chunks):
            fn = f'sprites_{i}.chr'
            open(os.path.join(outdir, fn), 'wb').write(chunk)
            if i == 0:
                f.write(f'.org ${bank:02X}{0x8000 + 256 + 4 * len(table):04X}\n')
            else:
                f.write(f'.org ${bank:02X}8000\n')
            f.write(f' .incbin "gfx/{fn}"\n')
    return len(table)


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(HERE, '..', '..'))
    n = build(os.path.join(root, 'build', 'gfx'))
    print(f'sprites: {n} sheets')
