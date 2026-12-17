#!/usr/bin/env python3
"""Battle sprite graphics: damage digits, MISS, target cursor, sparkle and slash.

Tile layout (OBJ tile numbers, 16 per row; the file starts at tile 128):
  128-140 tops of digits 0-9, M I S | 144-156 their bottom halves (8x15 glyphs)
  160 cursor (16x16) | 162/164/166/168 sparkle | 170/172/174 slash
  204 active-member marker (16x16, row 4)
  192/193/194 ground shadow left / middle / right (8x8)
Palettes: 6 = green numbers (healing), 7 = white numbers / UI, then grey numbers (resisted hits, loaded
into OBJ palette 5). Same effect colours.
Output: build/gfx/battle_obj.chr, build/gfx/battle_obj.pal (96 bytes)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402
from pixel import Canvas, hexcol  # noqa: E402

DIGITS = {   # 6x10 bold glyphs (outlined to 8x12)
    '0': ['.####.', '##..##', '##..##', '##.###', '##.###', '###.##', '###.##', '##..##', '##..##', '.####.'],
    '1': ['..##..', '.###..', '####..', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..', '######'],
    '2': ['.####.', '##..##', '....##', '....##', '...##.', '..##..', '.##...', '##....', '##....', '######'],
    '3': ['.####.', '##..##', '....##', '....##', '..###.', '....##', '....##', '....##', '##..##', '.####.'],
    '4': ['...##.', '..###.', '.####.', '##.##.', '##.##.', '######', '...##.', '...##.', '...##.', '...##.'],
    '5': ['######', '##....', '##....', '#####.', '....##', '....##', '....##', '....##', '##..##', '.####.'],
    '6': ['.####.', '##..##', '##....', '##....', '#####.', '##..##', '##..##', '##..##', '##..##', '.####.'],
    '7': ['######', '....##', '....##', '...##.', '...##.', '..##..', '..##..', '..##..', '..##..', '..##..'],
    '8': ['.####.', '##..##', '##..##', '##..##', '.####.', '##..##', '##..##', '##..##', '##..##', '.####.'],
    '9': ['.####.', '##..##', '##..##', '##..##', '##..##', '.#####', '....##', '....##', '##..##', '.####.'],
    # FX review r13 P2-4: the old blocky M and flat-topped S read "M155" at 1x; a pointed M, a round S
    'M': ['#....#', '##..##', '######', '#.##.#', '#.##.#', '#....#', '#....#', '#....#', '#....#', '#....#'],
    'I': ['######', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..', '######'],
    'S': ['.####.', '##..##', '##....', '##....', '.####.', '....##', '....##', '....##', '##..##', '.####.'],
}

OUTLINE, MAIN, SHADE, Y1, Y2, Y3, C1, C2, SHADOW = 1, 2, 3, 4, 5, 6, 7, 8, 9


TALL = (1, 4, 7)   # rows doubled: 6x10 -> 6x13 (FX review r18 P1-1: enemy-to-hero digits read tiny at 1x)


def tall(rows):
    out = []
    for i, r in enumerate(rows):
        out.append(r)
        if i in TALL:
            out.append(r)
    return out


def glyph(ch, heal=False):
    """8x16 cell: glyph at (1,1), outlined (8x15); top tile row 0-7, bottom 8-15."""
    g = Canvas(8, 16)
    for y, r in enumerate(tall(DIGITS[ch])):
        for x, p in enumerate(r):
            if p == '#':
                g.set(1 + x, 1 + y, MAIN if y < 6 else SHADE)
    g.outline(OUTLINE)
    # second outline pass on the bottom/right for a drop shadow
    for y in range(15, 0, -1):
        for x in range(7, 0, -1):
            if g.get(x, y) == 0 and g.get(x - 1, y - 1) == OUTLINE:
                g.set(x, y, OUTLINE)
    return g


def main():
    c = Canvas(128, 32)
    for i, ch in enumerate('0123456789MIS'):
        g = glyph(ch)
        c.blit(g.sub(0, 0, 8, 8), i * 8, 0)
        c.blit(g.sub(0, 8, 8, 8), i * 8, 8)
    # cursor: a pointing hand / arrow 16x16 at tile 144 (x=16*8%128 -> col 0 row 1)
    cur = Canvas(16, 16)
    pts = ['................', '................', '....##..........', '....###.........',
           '....####........', '....#####.......', '....######......', '....#######.....',
           '....#######.....', '....######......', '....#####.......', '....####........',
           '....###.........', '....##..........', '................', '................']
    for y, r in enumerate(pts):
        for x, p in enumerate(r):
            if p == '#':
                cur.set(15 - x, y, Y1 if y < 8 else Y2)   # points left
    cur.outline(OUTLINE)
    c.blit(cur, 0, 16)
    # sparkle frames: 4-point stars growing then fading
    for f in range(4):
        sp = Canvas(16, 16)
        r = [3, 6, 7, 5][f]
        cols = [Y1, Y1, Y2, Y3][f]
        for k in range(-r, r + 1):
            sp.set(8 + k, 8, cols if abs(k) > 1 else MAIN)
            sp.set(8, 8 + k, cols if abs(k) > 1 else MAIN)
        if f in (1, 2):
            for d in range(1, r // 2 + 1):
                for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    sp.set(8 + sx * d, 8 + sy * d, Y2)
        if f == 3:
            for sx, sy in ((5, 2), (-4, -5), (3, -6), (-6, 4)):
                sp.set(8 + sx, 8 + sy, Y1)
        c.blit(sp, 16 + f * 16, 16)
    # slash frames: diagonal arc
    for f in range(3):
        sl = Canvas(16, 16)
        for t in range(40):
            a = -0.9 + t / 39 * 1.8
            rr = 7.5
            x = 8 + math.cos(a + math.pi * 0.25) * rr * (0.6 + 0.4 * f / 2)
            y = 8 + math.sin(a + math.pi * 0.25) * rr * (0.6 + 0.4 * f / 2) - 4
            if t / 39 <= (f + 1) / 3:
                sl.set(int(x), int(y), MAIN if f < 2 else C1)
                sl.set(int(x) - 1, int(y) + 1, C2)
        c.blit(sl, 80 + f * 16, 16)
    # active-member marker: small bouncing down arrow (16x16 at tile 176)
    mk = Canvas(16, 16)
    for y, w in enumerate([7, 5, 3, 1]):
        for x in range(w):
            mk.set(8 - w // 2 + x - 1 + 1, 4 + y, Y1 if y < 2 else Y2)
    mk.outline(OUTLINE)
    c2 = Canvas(128, 48)
    c2.blit(c, 0, 0)
    c2.blit(mk, 96, 32)
    # ground shadow: 24x8 ellipse split in left / middle / right 8x8 tiles
    # (192, 193, 194); the middle tile repeats for wide enemies. r8 (battle party
    # reviews: the checker dither read as noise on textured floors): a solid ellipse.
    sh = Canvas(24, 8)
    for y in range(8):
        for x in range(24):
            dx, dy = (x + 0.5 - 12) / 12, (y + 0.5 - 4) / 3.4
            if dx * dx + dy * dy < 0.9:
                sh.set(x, y, SHADOW)
    # middle tile must tile seamlessly: the centre column repeated
    mid = Canvas(8, 8)
    for y in range(8):
        for x in range(8):
            mid.set(x, y, sh.get(12, y))
    c2.blit(sh.sub(0, 0, 8, 8), 0, 32)
    c2.blit(mid, 8, 32)
    c2.blit(sh.sub(16, 0, 8, 8), 16, 32)
    c = c2
    data = gfx.convert_tiles(c.px, 4)
    out = os.path.join(HERE, '..', '..', 'build', 'gfx')
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'battle_obj.chr'), 'wb').write(data)
    base = ['#000000', '#101018', None, None, '#fff8b0', '#f8d040', '#e07820', '#80e8ff', '#e8f8ff', '#100c1c']
    ui = list(base)
    ui[2], ui[3] = '#ffffff', '#b8c0d0'
    fx = list(base)
    fx[2], fx[3] = '#90ff90', '#40b040'
    grey = list(base)               # palette 5: resisted hits (onboarding B0: a grey, dull number)
    grey[2], grey[3] = '#9098a8', '#606878'
    pal = []
    for p in (fx, ui, grey):
        cols = [hexcol(x) for x in p] + [(0, 0, 0)] * (16 - len(p))
        pal.append(gfx.palette_bytes(cols))
    open(os.path.join(out, 'battle_obj.pal'), 'wb').write(b''.join(pal))
    print(f'battle obj: {len(data) // 32} tiles')


if __name__ == '__main__':
    main()
