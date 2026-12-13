#!/usr/bin/env python3
"""Game-over lantern: a 32x48 guttering ship's lantern sprite (6 OBJ rows of
4 tiles, row-major like battle frames) with a palette whose ember colours
the engine flickers. Output: build/gfx/lantern.chr, build/gfx/lantern.pal"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402
from pixel import Canvas, hexcol  # noqa: E402

O, M1, M2, M3, G1, G2, G3, E1, E2, E3, W, B1, B2, WG = range(1, 15)
PAL = ['#000000', '#0c0a10', '#6a6670', '#3e3a44', '#1e1c24', '#26344a', '#1c2636', '#121a26',
       '#f0a040', '#c05020', '#602010', '#c8d0e0', '#8a6a34', '#e0b860', '#3a2228']
W_, H_ = 32, 48


def main():
    import math
    c = Canvas(W_, H_)
    # handle ring and hook
    c.ellipse(16, 4.5, 5, 4, M1, fill=False)
    c.ellipse(16, 4.5, 4, 3, M3, fill=False)
    c.vline(16, 8, 2, M2)
    # cap: a domed brass hood with vents
    for y in range(10, 16):
        hw = 4 + (y - 10) * 1.6
        for x in range(int(16 - hw), int(16 + hw) + 1):
            s = (x - (16 - hw)) / (2 * hw + 0.01)
            c.set(x, y, B2 if s < 0.3 else B1 if s < 0.75 else M3)
    for x in (12, 16, 20):
        c.set(x, 13, O)
    c.hline(5, 16, 22, M3); c.hline(5, 17, 22, M2)
    # glass chamber: dark glass lit from inside by the flame
    fx, fy = 16, 28
    for y in range(18, 38):
        for x in range(7, 25):
            d = math.hypot(x - fx, (y - fy) * 0.8)
            if d < 5:
                col = E3
            elif d < 8 and (x + y) % 2:
                col = WG
            elif d < 10:
                col = WG if d < 9 else G1
            else:
                col = G1 if x < 20 else G3
            c.set(x, y, col)
    # frame posts and wire bands
    for x in (5, 6, 25, 26):
        c.vline(x, 18, 20, M2 if x in (5, 25) else M3)
    for y in (24, 32):
        for x in range(7, 25):
            if c.get(x, y) in (G1, G3, WG):
                c.set(x, y, M3)
    # flame (E1 core, E2 body, a wisp of smoke) on a wick
    for y in range(22, 32):
        t = (y - 22) / 9
        hw = 0.6 + 2.3 * math.sin(t * math.pi * 0.85)
        for x in range(int(fx - hw), int(fx + hw) + 1):
            core = abs(x - fx + 0.3) < hw * 0.45 and y > 25
            c.set(x, y, E1 if core else E2)
    c.vline(16, 32, 3, O)
    c.set(15, 20, M2); c.set(16, 19, M3)              # smoke
    # glint on the glass
    c.vline(9, 20, 6, W); c.vline(10, 21, 3, G2)
    # oil font and base
    c.hline(4, 38, 24, M2); c.hline(4, 39, 24, M3)
    for y in range(40, 45):
        hw = 10 - (y - 40) * 0.6
        for x in range(int(16 - hw), int(16 + hw) + 1):
            s = (x - (16 - hw)) / (2 * hw + 0.01)
            c.set(x, y, B2 if s < 0.25 else B1 if s < 0.7 else M3)
    c.hline(8, 45, 16, M3); c.hline(9, 46, 14, M2)
    c.outline(O)
    out = bytearray()
    for ty in range(H_ // 8):
        for tx in range(W_ // 8):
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
