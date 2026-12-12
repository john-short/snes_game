#!/usr/bin/env python3
"""Game-over lantern: a 32x32 guttering ship's lantern sprite (4 OBJ rows of
4 tiles, row-major like battle frames) with a palette whose ember colours
the engine flickers. Output: build/gfx/lantern.chr, build/gfx/lantern.pal"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402
from pixel import Canvas, hexcol  # noqa: E402

O, M1, M2, M3, G1, G2, G3, E1, E2, E3, W = range(1, 12)
PAL = ['#000000', '#0c0a10', '#5a5660', '#34323a', '#1e1c24', '#26344a', '#1c2636', '#121a26',
       '#f0a040', '#c05020', '#602010', '#a8b0c0']


def main():
    c = Canvas(32, 32)
    # handle ring
    c.ellipse(16, 3.5, 4, 3, M2, fill=False)
    # cap
    c.rect(11, 6, 10, 2, M2)
    c.rect(9, 8, 14, 2, M1)
    c.hline(9, 9, 14, M3)
    # glass body
    c.rect(10, 10, 12, 14, G1)
    for y in range(10, 24):
        c.set(10, y, G3)
        c.set(21, y, G3)
        c.set(11, y, G2)
    # frame bars
    for x in (10, 15, 16, 21):
        c.vline(x, 10, 14, M3)
    # ember (wick) and glow
    c.ellipse(15.5, 20, 3, 2.5, E3)
    c.ellipse(15.5, 20.5, 1.6, 1.6, E2)
    c.set(15, 20, E1)
    c.set(16, 20, E1)
    # glint
    c.vline(12, 12, 4, W)
    # base
    c.rect(9, 24, 14, 2, M1)
    c.hline(9, 25, 14, M3)
    c.rect(11, 26, 10, 2, M3)
    c.outline(O)
    out = bytearray()
    for ty in range(4):
        for tx in range(4):
            px = []
            for y in range(8):
                px += c.px[ty * 8 + y][tx * 8:tx * 8 + 8]
            out += gfx.encode_tile(px, 4)
    d = os.path.join(HERE, '..', '..', 'build', 'gfx')
    open(os.path.join(d, 'lantern.chr'), 'wb').write(out)
    cols = [hexcol(x) for x in PAL] + [(0, 0, 0)] * (16 - len(PAL))
    open(os.path.join(d, 'lantern.pal'), 'wb').write(gfx.palette_bytes(cols))


if __name__ == '__main__':
    main()
