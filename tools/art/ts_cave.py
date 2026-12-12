"""Cave tileset: sea caves (Gull Cave), seabed caverns.

Rock walls are an auto-tiling terrain 'rock' (the dark top surface); the map
compiler turns a rock cell with open floor below it into a cliff face
('rock_face', '_l', '_r', '_lr' variants)."""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol, value_noise, dither_pick  # noqa: E402
from tileset import Tileset, terrain_quadrants, SOLID, WATER, DOOR, ENCOUNT  # noqa: E402
import textures as T  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


def palettes(variant):
    if variant == 'sea':
        rock = ['#0a0a10', '#2a2630', '#3c3644', '#4e4858', '#625a6c', '#7a7086', '#544a3c', '#6c604c',
                '#867860', '#a09070', '#1a1820', '#8c8498', '#c2b8cc', '#3a5a5a', '#4c7470']
        water = ['#0a0a10', '#14304c', '#1c4870', '#2a6a96', '#4c90b8', '#9cd0e4', '#544a3c', '#6c604c',
                 '#867860', '#e8f4f8', '#2a2630', '#3c3644', '#4e4858', '#384a5a', '#5a6a7a']
        misc = ['#0a0a10', '#3a8c8c', '#5cc4c0', '#a8f0e4', '#2c5a34', '#447c40', '#68a050', '#c87c8c',
                '#f0b4bc', '#5c3c24', '#8c6438', '#b88c50', '#f8d870', '#fff8d8', '#d8c8a8']
    else:  # 'deep' (seabed caverns): colder, bluer
        rock = ['#06080e', '#1c2232', '#283044', '#363f58', '#465070', '#5a6688', '#3a3a40', '#4c4c54',
                '#62626c', '#7a7a86', '#10141e', '#6c789c', '#a8b4d8', '#2a4a5a', '#3a6878']
        water = ['#06080e', '#0c2238', '#123456', '#1c4c78', '#3a74a4', '#84bce0', '#3a3a40', '#4c4c54',
                 '#62626c', '#dceef8', '#1c2232', '#283044', '#363f58', '#2c3c50', '#4c5c70']
        misc = ['#06080e', '#5a3c9c', '#8c64d8', '#d0b4ff', '#1c4c4c', '#2c6c64', '#4c9c88', '#3c8cc8',
                '#8cd0f8', '#3c3024', '#5c4c38', '#84704c', '#f8e070', '#fffbe0', '#c8c0b0']
    return H(*rock), H(*water), H(*misc)


def build_cave(name='cave', variant='sea', outdir=None):
    ts = Tileset(name)
    rock_p, water_p, misc_p = palettes(variant)
    ts.palette(1, rock_p)
    ts.palette(2, water_p)
    ts.palette(3, misc_p)
    O = P(1, 1)
    RK = [P(1, 2), P(1, 3), P(1, 4), P(1, 5), P(1, 6)]     # rock dark..light
    FL = [P(1, 7), P(1, 8), P(1, 9), P(1, 10)]             # floor dark..light
    VOID = P(1, 11)
    SHEEN = [P(1, 12), P(1, 13)]
    MOSS = [P(1, 14), P(1, 15)]

    def floor_tex(seed):
        c = Canvas(16, 16)
        n = value_noise(16, 16, 4, seed + 3)
        r = random.Random(seed)
        for y in range(16):
            for x in range(16):
                c.px[y][x] = dither_pick([FL[0], FL[1], FL[2]], n[y][x], x, y)
        for _ in range(5):
            x, y = r.randrange(1, 15), r.randrange(1, 15)
            c.set(x, y, FL[3]); c.set(x, y + 1, FL[0])
        return c

    def rock_top(seed):
        c = Canvas(16, 16)
        n = value_noise(16, 16, 5, seed + 11)
        for y in range(16):
            for x in range(16):
                c.px[y][x] = dither_pick([RK[0], RK[1], RK[2]], n[y][x] * 0.9, x, y)
        return c

    floor = floor_tex(1)
    ts.add('void', Canvas(16, 16, VOID), attr=SOLID)
    ts.add('floor', floor)
    ts.add('floor2', floor_tex(5))
    ts.add('floor3', floor_tex(9))
    ts.add('floor_enc', floor_tex(1), attr=ENCOUNT)
    pebbles = floor_tex(13)
    r = random.Random(4)
    for _ in range(6):
        x, y = r.randrange(2, 14), r.randrange(2, 14)
        pebbles.ellipse(x, y, 1.2, 0.9, RK[3]); pebbles.set(x - 1, y - 1, RK[4])
    ts.add('pebbles', pebbles)
    top = rock_top(2)
    ts.add_terrain('rock', terrain_quadrants(top, floor, edge_col=RK[3], edge2_col=RK[2], depth=1, radius=3),
                   attr=SOLID)

    # cliff faces: vertical rock wall seen from the front
    def face(left_end, right_end):
        c = Canvas(16, 16)
        r = random.Random(7 + left_end * 2 + right_end)
        for y in range(16):
            for x in range(16):
                band = (y + int(2 * math.sin(x * 0.9 + r.random() * 0.2))) // 4
                col = [RK[3], RK[2], RK[2], RK[1]][band % 4]
                if (x * 5 + y * 3) % 17 == 0:
                    col = RK[0]
                c.px[y][x] = col
        # cracks and highlights
        for _ in range(3):
            x = r.randrange(2, 14)
            for y in range(r.randrange(3, 10), 16):
                c.set(x + (y % 3 == 0), y, RK[0])
        c.hline(0, 0, 16, RK[4])
        c.hline(0, 15, 16, O)
        # rounded ends where the cliff meets open floor at the side
        if left_end:
            for y in range(16):
                w = 2 if y < 12 else 3 + (y - 12)
                for x in range(w):
                    c.px[y][x] = FL[1] if y > 13 else c.px[y][x]
                c.set(w if y > 13 else 0, y, O)
        if right_end:
            for y in range(16):
                w = 2 if y < 12 else 3 + (y - 12)
                for x in range(16 - w, 16):
                    c.px[y][x] = FL[1] if y > 13 else c.px[y][x]
                c.set(15 - (w if y > 13 else 0), y, O)
        # moss drips (sea cave)
        for x in range(0, 16, 5):
            if r.random() < 0.6:
                for k in range(r.randrange(1, 4)):
                    c.set(x + r.randrange(3), 1 + k, MOSS[k % 2])
        return c
    ts.add('rock_face', face(False, False), attr=SOLID)
    ts.add('rock_face_l', face(True, False), attr=SOLID)
    ts.add('rock_face_r', face(False, True), attr=SOLID)
    ts.add('rock_face_lr', face(True, True), attr=SOLID)

    # ---- water (palette 2) ----
    W = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6)]
    WFL = [P(2, 7), P(2, 8), P(2, 9)]
    FOAM = P(2, 10)
    water = T.water([W[0], W[1], W[2], W[4]], seed=2)
    wfloor = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            wfloor.px[y][x] = floor.px[y][x] - P(1, 0) + P(2, 0) if False else WFL[(x * 3 + y * 7) % 5 % 3]
    ts.add_terrain('pool', terrain_quadrants(water, wfloor, edge_col=FOAM, edge2_col=W[3], depth=2, radius=3),
                   attr=SOLID | WATER)
    ts.add('deep', T.water([W[0], W[0], W[1], W[2]], seed=4), attr=SOLID | WATER)
    # bridges over water (palette 3 wood + water under? keep wood only, lower layer)
    WOOD = [P(3, 10), P(3, 11), P(3, 12)]
    bh = T.planks(WOOD, vertical=True, seed=2)
    bh.hline(0, 0, 16, P(3, 1)); bh.hline(0, 15, 16, P(3, 1))
    ts.add('bridge_h', bh)
    bv = T.planks(WOOD, vertical=False, seed=3)
    bv.vline(0, 0, 16, P(3, 1)); bv.vline(15, 0, 16, P(3, 1))
    ts.add('bridge_v', bv)

    # ---- props (palette 3 on the upper layer) ----
    O3 = P(3, 1)
    CR = [P(3, 2), P(3, 3), P(3, 4)]
    MS = [P(3, 5), P(3, 6), P(3, 7)]
    SH = [P(3, 8), P(3, 9)]
    GLOW = [P(3, 13), P(3, 14)]

    def prop(nm, canvas, attr=SOLID, base=floor):
        ts.add(nm, base, upper=canvas, attr=attr, upper_pri=False)

    cry = Canvas(16, 16)
    for (x, h, w) in ((4, 9, 3), (8, 13, 4), (12, 7, 3)):
        for y in range(16 - h, 15):
            t = (y - (16 - h)) / h
            ww = max(1, int(w * min(1, t * 2.5)))
            for xx in range(x - ww // 2, x - ww // 2 + ww):
                cry.set(xx, y, CR[0] if xx >= x else CR[1])
        cry.set(x - 1, 16 - h + 2, CR[2])
    cry.outline(O3)
    prop('crystal', cry)
    stal = Canvas(16, 16)
    for y in range(2, 15):
        hw = (y - 1) * 0.42
        for x in range(int(8 - hw), int(8 + hw) + 1):
            stal.set(x, y, P(3, 11) if x < 8 else P(3, 10))
    stal.outline(O3)
    prop('stalagmite', stal)
    bould = Canvas(16, 16)
    bould.ellipse(7.5, 9, 6.5, 5.5, P(3, 10)); bould.ellipse(6, 7.5, 3.5, 2.5, P(3, 11))
    bould.ellipse(5, 6.5, 1.2, 0.8, P(3, 15)); bould.outline(O3)
    prop('boulder', bould)
    shells = Canvas(16, 16)
    for (x, y) in ((4, 5), (11, 9), (6, 12)):
        shells.ellipse(x, y, 2, 1.5, SH[0]); shells.set(x, y - 1, SH[1]); shells.set(x - 1, y, SH[1])
    prop('shells', shells, attr=0)
    kelp = Canvas(16, 16)
    for x0 in (4, 9, 12):
        for y in range(3, 15):
            kelp.set(x0 + int(1.5 * math.sin(y * 0.7 + x0)), y, MS[1] if y % 3 else MS[2])
    kelp.outline(O3)
    prop('kelp', kelp, attr=0)
    moss = floor_tex(21)
    for y in range(16):
        for x in range(16):
            if (x * 7 + y * 11) % 9 < 3:
                moss.px[y][x] = MOSS[(x + y) % 2]
    ts.add('moss', moss)
    # cave mouth (exit to daylight) and a dark hole down
    mouth = Canvas(16, 16, P(3, 14))
    for y in range(16):
        for x in range(16):
            d = abs(x - 7.5) / 8 + (15 - y) / 30
            mouth.px[y][x] = P(3, 14) if d < 0.55 else (P(3, 13) if d < 0.8 else P(3, 12))
    ts.add('mouth', mouth, attr=DOOR)
    hole = floor.copy()
    hole.ellipse(7.5, 8, 6.5, 5, VOID); hole.ellipse(7.5, 6.5, 6.5, 3.5, VOID)
    for x in range(2, 14):
        if hole.px[4][x] == VOID:
            hole.px[3][x] = RK[3]
    ts.add('hole', hole, attr=DOOR)
    lad = Canvas(16, 16)
    lad.vline(4, 0, 16, WOOD[0]); lad.vline(11, 0, 16, WOOD[0])
    for y in range(1, 16, 4):
        lad.hline(4, y, 8, WOOD[2])
    ts.add('ladder', floor, upper=lad, attr=DOOR, upper_pri=False)
    # tide pool rim stones (decor)
    rim = floor.copy()
    for (x, y) in ((3, 4), (10, 3), (12, 11), (5, 12)):
        rim.ellipse(x, y, 2, 1.4, RK[3]); rim.set(x - 1, y - 1, RK[4])
    ts.add('stones', rim)
    # sand patch (palette 1 floor tones lighter)
    sandt = Canvas(16, 16)
    rr = random.Random(5)
    for y in range(16):
        for x in range(16):
            sandt.px[y][x] = FL[3] if rr.random() < 0.7 else FL[2]
    ts.add_terrain('sand', terrain_quadrants(sandt, floor, edge_col=FL[1], depth=1, radius=3))
    # glowing wall vein (decor on rock top)
    vein = rock_top(5)
    for x in range(16):
        y = int(8 + 3 * math.sin(x * 0.6))
        vein.set(x, y, SHEEN[1]); vein.set(x, y + 1, SHEEN[0])
    ts.add('rock_vein', vein, attr=SOLID)
    if outdir:
        ts.build(outdir)
    return ts


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    ts = build_cave('cave', 'sea', os.path.join(root, 'build', 'gfx'))
    ts.preview(os.path.join(root, 'build', 'ts_cave.png'), scale=3)
    print('tiles', len(ts.chr) // 32)
