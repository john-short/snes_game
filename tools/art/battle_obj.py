#!/usr/bin/env python3
"""Battle sprite graphics: damage digits, MISS, target cursor, sparkle and slash.

Tile layout (OBJ tile numbers, 16 per row; the file starts at tile 128):
  128-137 digits 0-9 | 138-140 M I S | 144 cursor (16x16)
  146/148/150/152 sparkle frames (16x16) | 154/156/158 slash frames (16x16)
Palettes: 6 = green numbers (healing), 7 = white numbers / UI. Same effect colours.
Output: build/gfx/battle_obj.chr, build/gfx/battle_obj.pal (64 bytes)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402
from pixel import Canvas, hexcol  # noqa: E402

DIGITS = {
    '0': [' ### ', '#   #', '#  ##', '# # #', '##  #', '#   #', ' ### '],
    '1': ['  #  ', ' ##  ', '  #  ', '  #  ', '  #  ', '  #  ', ' ### '],
    '2': [' ### ', '#   #', '    #', '   # ', '  #  ', ' #   ', '#####'],
    '3': ['#### ', '    #', '    #', ' ### ', '    #', '    #', '#### '],
    '4': ['   # ', '  ## ', ' # # ', '#  # ', '#####', '   # ', '   # '],
    '5': ['#####', '#    ', '#### ', '    #', '    #', '#   #', ' ### '],
    '6': [' ### ', '#    ', '#    ', '#### ', '#   #', '#   #', ' ### '],
    '7': ['#####', '    #', '   # ', '  #  ', '  #  ', '  #  ', '  #  '],
    '8': [' ### ', '#   #', '#   #', ' ### ', '#   #', '#   #', ' ### '],
    '9': [' ### ', '#   #', '#   #', ' ####', '    #', '    #', ' ### '],
    'M': ['#   #', '## ##', '# # #', '# # #', '#   #', '#   #', '#   #'],
    'I': [' ### ', '  #  ', '  #  ', '  #  ', '  #  ', '  #  ', ' ### '],
    'S': [' ####', '#    ', '#    ', ' ### ', '    #', '    #', '#### '],
}

OUTLINE, MAIN, SHADE, Y1, Y2, Y3, C1, C2 = 1, 2, 3, 4, 5, 6, 7, 8


def glyph(c, ch, ox, oy):
    rows = DIGITS[ch]
    for y, r in enumerate(rows):
        for x, p in enumerate(r):
            if p == '#':
                c.set(ox + 1 + x, oy + y, SHADE if y >= 5 else MAIN)


def main():
    c = Canvas(128, 24)
    for i, ch in enumerate('0123456789MIS'):
        glyph(c, ch, i * 8, 0)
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
    c.blit(cur, 0, 8)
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
        c.blit(sp, 16 + f * 16, 8)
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
        c.blit(sl, 80 + f * 16, 8)
    # outline digits
    digits = c.sub(0, 0, 128, 8)
    digits.outline(OUTLINE)
    c.blit(digits, 0, 0, transparent=False)
    data = gfx.convert_tiles(c.px, 4)
    out = os.path.join(HERE, '..', '..', 'build', 'gfx')
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'battle_obj.chr'), 'wb').write(data)
    base = ['#000000', '#101018', None, None, '#fff8b0', '#f8d040', '#e07820', '#80e8ff', '#e8f8ff']
    ui = list(base)
    ui[2], ui[3] = '#ffffff', '#b8c0d0'
    fx = list(base)
    fx[2], fx[3] = '#90ff90', '#40b040'
    pal = []
    for p in (fx, ui):
        cols = [hexcol(x) for x in p] + [(0, 0, 0)] * (16 - len(p))
        pal.append(gfx.palette_bytes(cols))
    open(os.path.join(out, 'battle_obj.pal'), 'wb').write(b''.join(pal))
    print(f'battle obj: {len(data) // 32} tiles')


if __name__ == '__main__':
    main()
