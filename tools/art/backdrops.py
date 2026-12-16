#!/usr/bin/env python3
"""Battle backdrops: 256x160 pictures (32x20 tiles) for BG2, palette 5.

Each backdrop is composed from horizontally periodic layers (sky gradient,
silhouettes, walls, floor) so that tiles repeat and the whole picture fits the
384-tile budget. Output: build/gfx/backdrops.asm with BackdropTable
(12 bytes per entry: chr ptr, chr bytes, map ptr, palette ptr, 0).
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402
import lzr  # noqa: E402
from pixel import Canvas, hexcol, BAYER4  # noqa: E402

import numpy as np  # noqa: E402
import bdkit  # noqa: E402
import bdscenes  # noqa: E402
import bdscenes_ch6  # noqa: E402,F401  (registers the Chapter 6 scenes)
import bdscenes_ch7  # noqa: E402,F401  (registers the Chapter 7 scenes)
import bdscenes_ch8  # noqa: E402,F401  (registers the Chapter 8 scenes)

W, H = 256, 160          # legacy builders draw 256x160; legacy_scene extends them to 224
FIRST_BANK, LAST_BANK = 0xC0, 0xCF
BANKS = list(range(0xC0, 0xD0)) + [0xFD]   # art r29: $FD for the gear pit's own backdrop (520 KB of 524 KB in $C0-$CF); LZR-packed since Dec 15: 30 backdrops fill $C0-$CE; $F0-$F5, $FC, $EE-$EF, $EA went back to the bank map
ORDER = ['beach', 'cave', 'flats', 'abbey', 'archive', 'fort', 'skerry', 'rime', 'gale', 'mire',
         'lantern', 'seabed', 'clock', 'den', 'hold', 'crypt', 'belfry', 'road', 'gallow', 'veil', 'shoals',
             'skerries', 'squall', 'sump', 'veilreach', 'rimeshelf', 'gate_cave', 'archive_read',
             'clock_conduit', 'heart', 'meridian', 'meridian_qd', 'meridian_hold', 'clock_well', 'clock_gears']


def grad(c, y0, y1, cols, period=4):
    """Vertical dithered gradient through colour indices cols."""
    n = len(cols)
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0 - 1))
        v = t * (n - 1)
        base = int(v)
        frac = v - base
        for x in range(W):
            th = (BAYER4[y % 4][x % 4] + 0.5) / 16
            i = min(n - 1, base + (1 if frac > th else 0))
            c.px[y][x] = cols[i]


def profile(period, amp, base, seed, harmonics=3):
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(harmonics)]
    def f(x):
        v = 0
        for k in range(harmonics):
            v += math.sin((x / period) * 2 * math.pi * (k + 1) + ph[k]) / (k + 1)
        return base - amp * (v * 0.5 + 0.5)
    return f


def fill_below(c, f, y_end, col, edge=None, shade=None):
    for x in range(W):
        top = int(f(x))
        for y in range(max(0, top), y_end):
            c.px[y][x] = col
        if edge is not None and 0 <= top < y_end:
            c.px[top][x] = edge
        if shade is not None and 0 <= top + 1 < y_end:
            c.px[top + 1][x] = shade


def fill_above(c, f, y_start, col, edge=None):
    for x in range(W):
        bot = int(f(x))
        for y in range(y_start, min(H, bot)):
            c.px[y][x] = col
        if edge is not None and 0 <= bot - 1 < H:
            c.px[bot - 1][x] = edge


def floor(c, y0, cols, stripe_cols=None, seed=0, period=32, specks=None):
    grad(c, y0, H, cols)
    r = random.Random(seed)
    if specks:
        # periodic specks (period in x keeps tiles shared)
        pts = [(r.randrange(period), r.randrange(y0, H)) for _ in range(int((H - y0) * period / 40))]
        for x0, y in pts:
            for x in range(x0, W, period):
                c.set(x, y, r.choice(specks))
    if stripe_cols:
        for k, y in enumerate(range(y0 + 4, H, 9 + (H - y0) // 12)):
            for x in range(W):
                if (x + k * 5) % period < period // 2:
                    c.set(x, y, stripe_cols[k % len(stripe_cols)])


def tile_pattern(c, x0, y0, w, h, pat, period_x):
    """Repeat a small pattern canvas across x with the given period."""
    for x in range(x0, W, period_x):
        c.blit(pat, x, y0)


def bd_beach():
    pal = ['#000000', '#58a8e8', '#78c0f0', '#a0d8f8', '#d0f0ff', '#2868b0', '#3880c8', '#f0f8ff',
           '#e8d098', '#d8b878', '#c09858', '#987040', '#ffffff', '#506878', '#f8e8c0']
    c = Canvas(W, H)
    grad(c, 0, 80, [4, 3, 2, 1])
    # clouds (period 128)
    for cx, cy, rx in ((30, 24, 18), (90, 14, 12), (60, 40, 10)):
        for x0 in range(0, W, 128):
            for y in range(cy - 6, cy + 6):
                for x in range(cx - rx, cx + rx):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / 6) ** 2 <= 1:
                        c.set(x0 + x, y, 12 if y < cy else 4)
    # sea band
    grad(c, 80, 104, [6, 5, 5, 6])
    for y in range(82, 104, 4):
        for x in range(W):
            if (x + y * 3) % 16 < 3:
                c.set(x, y, 7)
    # distant island silhouette
    f = profile(256, 10, 80, 3)
    for x in range(140, 230):
        top = int(f(x) + abs(x - 185) / 4)
        for y in range(top, 80):
            c.set(x, y, 13)
    floor(c, 104, [14, 8, 9, 10], seed=1, period=32, specks=[9, 10, 11])
    # foam line
    for x in range(W):
        y = 104 + int(1.5 * math.sin(x / 8))
        c.set(x, y, 12)
        c.set(x, y + 1, 7)
    return pal, c


def _blob(c, cx, cy, rx, ry, col, wob=0.0, seed=0, mask=None):
    r = random.Random(seed)
    ph = r.uniform(0, 6.28)
    for y in range(int(cy - ry - 3), int(cy + ry + 4)):
        for x in range(int(cx - rx - 3), int(cx + rx + 4)):
            a = math.atan2(y - cy, x - cx)
            k = 1 + wob * math.sin(a * 5 + ph) * 0.5 + wob * math.sin(a * 9 + ph * 2) * 0.25
            if ((x - cx) / (rx * k)) ** 2 + ((y - cy) / (ry * k)) ** 2 <= 1 and (mask is None or mask(x, y)):
                c.set(x, y, col)


def _dith(c, x, y, a, b, t):
    c.set(x, y, a if (BAYER4[y % 4][x % 4] + 0.5) / 16 > t else b)


def _sea_cave_base(c, opening=True, pools=(11, 12, 13)):
    """Shared sea-cave composition: ceiling, layered teal walls, a sea opening at
    the back right with daylight, wet sand floor with reflections."""
    grad(c, 0, H, [1, 1, 2, 3])
    # the far opening: daylight sea and sky seen through the back of the cave
    ox, oy = 176, 62
    def hole(x, y):
        # a tall arch, a little ragged, widening toward the floor
        if y > oy + 22 or y < oy - 34:
            return False
        if y < oy - 10:
            q = (oy - 10 - y) / 24.0
            hw = 22 * math.sqrt(max(0.0, 1 - q * q))
        else:
            hw = 22 + (y - (oy - 10)) * 0.3
        hw += 1.6 * math.sin(y / 2.7) + 1.2 * math.sin(y / 5.3 + 1)
        return abs(x - ox) < hw
    if opening:
        for y in range(oy - 36, oy + 24):
            for x in range(ox - 44, ox + 44):
                if hole(x, y):
                    if y < oy + 4:
                        t = (y - (oy - 36)) / 40
                        _dith(c, x, y, 14, 13, t)
                    else:
                        c.set(x, y, 12 if (x + y * 3) % 11 else 13)
    # back wall (mid teal), with the opening cut out
    f = profile(96, 18, 120, 11, 4)
    for x in range(W):
        top = int(f(x)) - 60
        for y in range(max(0, top), 112):
            if opening and hole(x, y):
                continue
            c.set(x, y, 4 if (x // 3 + y // 7) % 5 else 5)
    # vertical folds on the back wall
    r = random.Random(3)
    for x0 in range(0, W, 11):
        xx = x0 + r.randrange(5)
        for y in range(20, 110):
            if c.get(xx, y) in (4, 5):
                c.set(xx, y, 3)
                if c.get(xx + 1, y) in (4, 5):
                    c.set(xx + 1, y, 6 if y % 3 else 5)
    # near walls left and right (darker, closer)
    for x in range(0, 70):
        top = int(10 + 18 * math.sin(x / 22.0) + x * 0.4)
        edge = int(70 - (x * 0.9) + 8 * math.sin(x / 9.0))
        for y in range(0, 116):
            if x < edge + (y - 40) * 0.25 + 18:
                c.set(x, y, 2 if x < edge + (y - 40) * 0.25 + 15 else 4)
    for x in range(222, W):
        for y in range(0, 116):
            e = 222 + int(8 * math.sin(y / 11.0)) + max(0, (y - 70) // 4)
            if x > e:
                c.set(x, y, 2 if x > e + 2 else 5)
    # stalactites from the ceiling (irregular)
    r = random.Random(8)
    x = 4
    while x < W:
        ln = r.choice((6, 10, 16, 22, 30))
        wd = r.choice((3, 4, 5, 7))
        for y in range(0, ln):
            hw = wd * (1 - y / ln) * 0.5
            for xx in range(int(x - hw), int(x + hw) + 1):
                c.set(xx, y, 3 if xx < x else 2)
        c.set(x, ln, 6)
        x += r.randrange(7, 19)
    # wet sand floor with tide pools reflecting the opening
    grad(c, 112, H, [7, 8, 8, 9])
    for x in range(W):
        y = 112 + int(1.5 * math.sin(x / 13.0) + 1.2 * math.sin(x / 5.0))
        c.set(x, y, 3); c.set(x, y + 1, 7)
    for (px, py, rx, ry) in ((60, 132, 26, 5), (150, 146, 34, 6), (220, 128, 16, 3)):
        _blob(c, px, py, rx, ry, pools[0], wob=0.2, seed=px)
        _blob(c, px, py, rx * 0.75, ry * 0.6, pools[1], wob=0.2, seed=px + 1)
        for k in range(0, int(rx), 3):
            c.set(px - int(rx / 2) + k, py - 1, pools[2])
    return ox, oy


def bd_cave():
    pal = ['#000000', '#05090c', '#0d171c', '#18282e', '#28424a', '#36565e', '#4e7478',
           '#2a3a36', '#3a4c46', '#4e6258', '#a8c8c0', '#1c4a58', '#3a7c8c', '#b8e4ec', '#f4f8e8']
    c = Canvas(W, H)
    ox, oy = _sea_cave_base(c)
    # the light shaft falling from the opening onto the sand
    for y in range(oy, H):
        t = (y - oy) / (H - oy)
        cxs = ox - 30 * t
        hw = 18 + 20 * t
        for x in range(int(cxs - hw), int(cxs + hw)):
            v = c.get(x, y)
            if v in (7, 8) and (BAYER4[y % 4][x % 4] + 0.5) / 16 < 0.35 * (1 - t) + 0.1:
                c.set(x, y, v + 1)
    # barnacled rocks and kelp in the foreground
    for (bx, by, rx, ry) in ((24, 150, 22, 10), (238, 148, 20, 12)):
        _blob(c, bx, by, rx, ry, 3, wob=0.35, seed=bx)
        _blob(c, bx - 4, by - 3, rx * 0.7, ry * 0.5, 5, wob=0.3, seed=bx + 3)
        for k in range(6):
            c.set(bx - rx // 2 + k * 5, by - ry // 2 + (k % 3), 10)
    return pal, c


def bd_den():
    """The Hermit King's den: a hoard of glinting junk heaped against the back
    wall, daylight slanting in from a crack, puddles on the floor."""
    pal = ['#000000', '#05090c', '#0d171c', '#18282e', '#28424a', '#36565e', '#4e7478',
           '#2a3a36', '#3a4c46', '#4e6258', '#6a4a1e', '#b08a3a', '#f0d070', '#5aa070', '#f4f8e8']
    c = Canvas(W, H)
    _sea_cave_base(c, opening=False, pools=(4, 5, 14))
    # the hoard: a heap of brass, bottles and lanterns against the back wall
    r = random.Random(21)
    hx, hy = 112, 112
    from pixel import value_noise
    nz = value_noise(W, H, 6, 5)
    for x in range(14, 216):
        h = 44 * math.exp(-((x - hx) / 58.0) ** 2) + 5 * math.sin(x / 6.0) + 3 * math.sin(x / 2.7)
        for y in range(int(hy - h), hy + 4):
            v = nz[y][x] + (hy - y) / 120.0 - (x - hx) / 400.0
            c.set(x, y, 10 if v < 0.55 else 11)
    # lumps: round objects (pots, floats, helmets) catching the light on the left
    for _ in range(26):
        x, y = r.randrange(30, 200), r.randrange(76, 112)
        if c.get(x, y) in (10, 11):
            rr = r.choice((2, 3, 4))
            for yy in range(y - rr, y + rr + 1):
                for xx in range(x - rr, x + rr + 1):
                    d = (xx - x) ** 2 + (yy - y) ** 2
                    if d <= rr * rr:
                        c.set(xx, yy, 12 if (xx - x) + (yy - y) < -rr * 0.6 else (11 if xx < x + 1 else 10))
    for _ in range(170):
        x, y = r.randrange(30, 200), r.randrange(70, 114)
        if c.get(x, y) in (10, 11):
            k = r.random()
            if k < 0.35:
                c.set(x, y, 12); c.set(x + 1, y, 11)
            elif k < 0.55:
                c.set(x, y, 13); c.set(x, y - 1, 13); c.set(x, y - 2, 14)
            elif k < 0.7:
                c.set(x, y, 3)
            else:
                c.set(x, y, 11)
    for (lx, ly) in ((84, 82), (132, 74), (160, 92), (64, 98)):      # lanterns in the pile
        for y in range(ly, ly + 11):
            for x in range(lx, lx + 7):
                edge = x in (lx, lx + 6) or y in (ly, ly + 10)
                c.set(x, y, 10 if edge else (12 if (x + y) % 3 else 14))
        c.set(lx + 3, ly - 1, 11); c.set(lx + 3, ly - 2, 11)
    # a bell at the crown of the heap
    for y in range(60, 72):
        hw = 3 + (y - 60) * 0.5
        for x in range(int(hx - hw), int(hx + hw) + 1):
            c.set(x, y, 12 if x < hx - hw * 0.3 else 11)
    # daylight slanting in from a crack high on the right
    for y in range(0, 116):
        cx = 212 - y * 0.75
        hw = 4 + y * 0.12
        for x in range(int(cx - hw), int(cx + hw)):
            v = c.get(x, y)
            if v and (BAYER4[y % 4][x % 4] + 0.5) / 16 < 0.32:
                c.set(x, y, 14 if v in (10, 11, 12) else (6 if v < 6 else v))
    return pal, c


def bd_hold():
    """The Halvard's hold: the ship lies on her side, so the ribs sweep across
    the picture at a slant; daylight falls through a breach onto a heap of
    stamped crates; bilge water lies along the low side."""
    pal = ['#000000', '#0a0606', '#1a100a', '#2c1c10', '#40281a', '#583822', '#74502e', '#94703e',
           '#1a2a28', '#2c4a44', '#4a786c', '#b8a070', '#e0cc94', '#fff2c4', '#1a1410']
    c = Canvas(W, H)
    tilt = 0.18                                   # the list: lines lean this much
    # far planking: diagonal courses fading to black at the top
    for y in range(H):
        for x in range(W):
            u = y
            k = 2 + (1 if int(u) % 9 < 7 else 0) + (1 if y > 70 else 0) + (1 if y > 110 else 0)
            if y < 30:
                k = 1 if (BAYER4[y % 4][x % 4] + 0.5) / 16 > y / 30 else 2
            c.px[y][x] = min(5, k)
    # ribs: curved timbers sweeping down across the hull
    for rx in range(-48, 304, 48):
        for y in range(H):
            t = y / H
            cx = rx + 30 * math.sin(t * 2.2) - y * tilt * 1.6
            for dx in range(-5, 6):
                x = int(cx + dx)
                if 0 <= x < W:
                    c.px[y][x] = 6 if dx < -2 else 5 if dx < 2 else 3
            for x in (int(cx - 6), int(cx + 6)):
                if 0 <= x < W:
                    c.px[y][x] = 1
    # deck floor (sloping), planks running toward us
    for x in range(W):
        top = 120 - ((x // 8) * 8 - 128) // 16
        for y in range(top, H):
            k = 6 if (x + (y - top) * 3) % 16 < 14 else 3
            if y - top > 20:
                k = 5 if k == 6 else 3
            c.px[y][x] = k
        if 0 <= top < H:
            c.px[top][x] = 7
            if top + 1 < H:
                c.px[top + 1][x] = 2
    # bilge collected against the far wall on the low (right) side, behind the party
    for x in range(160, W):
        top = 112 - ((x // 8) * 8 - 160) // 16
        bot = 122 - ((x // 8) * 8 - 128) // 16
        for y in range(top, min(H, bot)):
            c.px[y][x] = 9 if (y + x // 4) % 6 else 10
        if 0 <= top < H:
            c.px[top][x] = 10
    # stamped crates heaped on the left
    r = random.Random(4)
    for (bx, by, bw, bh) in ((20, 92, 34, 30), (50, 98, 30, 26), (32, 66, 30, 28), (82, 106, 26, 20)):
        for y in range(by, by + bh):
            for x in range(bx, bx + bw):
                c.px[y][x] = 7 if y < by + 4 else 6 if x < bx + bw - 4 else 4
        for x in range(bx, bx + bw):
            c.px[by][x] = 1; c.px[by + bh - 1][x] = 1
        for y in range(by, by + bh):
            c.px[y][bx] = 1; c.px[y][bx + bw - 1] = 1
        ax, ay = bx + bw // 2, by + bh // 2              # the fouled anchor
        for y in range(ay - 6, ay + 6):
            c.px[y][ax] = 14
        for x in range(ax - 4, ax + 5):
            c.px[ay - 3][x] = 14
        for k in range(-5, 6):
            c.px[ay + 5 - abs(k) // 3][ax + k] = 14
    # daylight shaft from a breach in the upper right
    for y in range(0, 130):
        cx = 196 - y * 0.9
        hw = 6 + y * 0.16
        for x in range(int(cx - hw), int(cx + hw)):
            if 0 <= x < W:
                v = c.px[y][x]
                th = (BAYER4[y % 4][x % 4] + 0.5) / 16
                if th < 0.42 - abs(x - cx) / (hw * 3):
                    c.px[y][x] = 13 if v >= 6 else 12 if v >= 4 else 11
    for y in range(0, 14):                        # the breach itself
        for x in range(186, 214):
            if ((x - 200) / 14) ** 2 + ((y - 4) / 10) ** 2 < 1:
                c.px[y][x] = 13 if (x + y) % 3 else 12
    return pal, c


def bd_flats():
    pal = ['#000000', '#e8e0c8', '#d8d0b0', '#c8c098', '#b8b088', '#a09068', '#887858', '#706048',
           '#5a4c38', '#f8f0e0', '#9a8a70', '#c0b090', '#6a8088', '#485860', '#382c24']
    c = Canvas(W, H)
    grad(c, 0, 90, [9, 1, 2, 3])
    # beached ship hull silhouettes far away
    for x0 in (40, 168):
        for x in range(60):
            top = 70 + int(abs(x - 30) ** 1.3 / 4)
            for y in range(top, 88):
                c.set(x0 + x, y, 13)
        for y in range(40, 72):
            c.set(x0 + 26, y, 13)
            c.set(x0 + 38, y + 6, 13)
    grad(c, 88, 96, [5, 6])
    floor(c, 96, [4, 5, 6, 7], seed=5, period=32, specks=[8, 6])
    # mud cracks (period 64)
    r = random.Random(9)
    for k in range(20):
        x, y = r.randrange(64), r.randrange(100, H)
        for s in range(8):
            for xx in range(x, W, 64):
                c.set(xx + s, y + (s // 3) * (1 if k % 2 else -1), 8)
    return pal, c


def bd_abbey():
    pal = ['#000000', '#141c24', '#1e2a34', '#2a3a44', '#3a4c54', '#506468', '#687e80', '#88a0a0',
           '#2c5a50', '#3c7464', '#58907c', '#a0c8b0', '#c8b070', '#f0e0a0', '#0c1218']
    c = Canvas(W, H)
    grad(c, 0, 110, [1, 2, 3])
    # arches and pillars (period 64)
    for x0 in range(0, W, 64):
        for x in range(x0, x0 + 14):
            for y in range(10, 112):
                shade = 6 if x - x0 < 4 else (5 if x - x0 < 10 else 4)
                c.set(x, y, shade)
        for x in range(x0 + 14, x0 + 64):
            t = (x - x0 - 14) / 50
            top = 10 + int(28 * (1 - math.sin(t * math.pi)))
            for y in range(10, top):
                c.set(x, y, 4)
            c.set(x, top, 6)
        # window glow
        for y in range(46, 76):
            for x in range(x0 + 34, x0 + 44):
                if (y - 46) > abs(x - x0 - 39) - 6:
                    c.set(x, y, 13 if (x + y) % 3 else 12)
    # water floor
    floor(c, 112, [10, 9, 8, 8], seed=7, period=32)
    for y in range(114, H, 5):
        for x in range(W):
            if (x + y * 2) % 32 < 6:
                c.set(x, y, 11)
    return pal, c


def bd_archive():
    pal = ['#000000', '#1c1410', '#2c2018', '#3c2c20', '#5a4028', '#785434', '#986c40', '#b88a50',
           '#802828', '#284880', '#2c6c40', '#c8a848', '#e8d8b0', '#4a3424', '#f8f0d8']
    c = Canvas(W, H)
    grad(c, 0, 112, [1, 2])
    # shelves (period 64): frames and book spines
    r = random.Random(4)
    spines = [r.choice([8, 9, 10, 11, 5, 13]) for _ in range(64)]
    heights = [r.randint(9, 13) for _ in range(64)]
    for x0 in range(0, W, 64):
        for x in range(x0, x0 + 64):
            for y in range(4, 108):
                c.set(x, y, 2)
            for shelf in range(4):
                ys = 8 + shelf * 25
                for y in range(ys, ys + 2):
                    c.set(x, ys + 22, 6)
                    c.set(x, ys + 23, 4)
                p = x - x0
                if p % 2 == 0 or True:
                    hgt = heights[(p // 3 + shelf * 7) % 64]
                    col = spines[(p // 3 + shelf * 11) % 64]
                    for y in range(ys + 22 - hgt, ys + 22):
                        c.set(x, y, col if p % 3 else 1)
        for y in range(4, 108):
            for x in range(x0, x0 + 3):
                c.set(x, y, 5 if x == x0 + 1 else 4)
    floor(c, 108, [6, 5, 4, 3], seed=2, period=32)
    for y in range(110, H, 6):
        for x in range(0, W):
            if x % 32 == (y * 3) % 32:
                for yy in range(y, min(H, y + 6)):
                    c.set(x, yy, 3)
    return pal, c


def bd_fort():
    pal = ['#000000', '#283048', '#38405a', '#4a5470', '#606a84', '#7a849c', '#949cb0', '#b0b8c8',
           '#801c20', '#b03030', '#e0c060', '#3a3a3a', '#585858', '#787878', '#202430']
    c = Canvas(W, H)
    grad(c, 0, 40, [1, 2])
    # stone wall bricks (period 32)
    for y in range(40, 108):
        for x in range(W):
            row = (y - 40) // 8
            bx = (x + (row % 2) * 16) % 32
            col = 4 if (y - 40) % 8 and bx else 2
            if col == 4 and ((x * 7 + y * 13) % 11 == 0):
                col = 5
            c.set(x, y, col)
    # battlements
    for x in range(W):
        if x % 32 < 18:
            for y in range(30, 40):
                c.set(x, y, 4 if y > 31 else 6)
    # banners (period 128)
    for x0 in range(40, W, 128):
        for y in range(46, 90):
            for x in range(x0, x0 + 16):
                if y < 84 or abs(x - x0 - 8) > (y - 84):
                    c.set(x, y, 9 if x - x0 > 3 else 8)
        for y in range(58, 70):
            for x in range(x0 + 5, x0 + 11):
                c.set(x, y, 10)
    floor(c, 108, [13, 12, 11, 11], seed=6, period=32)
    for y in range(108, H, 10):
        for x in range(W):
            c.set(x, y, 11)
    for y in range(108, H):
        for x in range(0, W, 32):
            c.set(x + ((y - 108) // 10) * 8 % 32, y, 11)
    return pal, c


def bd_skerry():
    pal = ['#000000', '#200808', '#401010', '#601818', '#882018', '#b03018', '#e05820', '#f8a030',
           '#fff0a0', '#e06878', '#a03850', '#3a1c1c', '#5a2c24', '#783c2c', '#f8d070']
    c = Canvas(W, H)
    grad(c, 0, 100, [2, 3, 4, 5])
    # coral spires silhouettes (period 64)
    f = profile(64, 40, 104, 8)
    fill_below(c, f, 104, 11, edge=10)
    for x0 in range(10, W, 64):
        for k in range(30):
            c.set(x0 + int(4 * math.sin(k / 4)), 100 - k, 9)
            c.set(x0 + 20 + int(3 * math.cos(k / 5)), 98 - k, 10)
    floor(c, 104, [13, 12, 11, 11], seed=8, period=32)
    for y in range(108, H, 7):
        for x in range(W):
            v = math.sin(x / 10 + y) + math.sin(x / 23)
            if v > 1.2:
                c.set(x, y, 6)
                c.set(x, y + 1, 7 if v > 1.6 else 5)
    return pal, c


def bd_rime():
    pal = ['#000000', '#d8f0ff', '#b8e0f8', '#98c8f0', '#78a8e0', '#5888c8', '#3868a8', '#ffffff',
           '#e8f8ff', '#a8c0d8', '#88a0c0', '#6880a0', '#c8d8e8', '#284870', '#f0f8ff']
    c = Canvas(W, H)
    grad(c, 0, 90, [6, 5, 4, 3])
    # ice spires (period 64)
    for x0 in range(0, W, 64):
        for (ox, hgt, wd) in ((8, 60, 10), (30, 80, 14), (50, 44, 8)):
            for y in range(100 - hgt, 100):
                half = int(wd * (y - (100 - hgt)) / hgt)
                for x in range(x0 + ox - half, x0 + ox + half + 1):
                    col = 12 if x < x0 + ox else 10
                    if x == x0 + ox - half:
                        col = 7
                    c.set(x, y, col)
    # snowflakes (period 32)
    r = random.Random(12)
    for _ in range(14):
        x, y = r.randrange(32), r.randrange(0, 90)
        for xx in range(x, W, 32):
            c.set(xx, y, 7)
    floor(c, 100, [7, 8, 1, 2, 9], seed=10, period=32, specks=[12, 9])
    return pal, c


def bd_gale():
    pal = ['#000000', '#202838', '#2c3850', '#3c4a68', '#506080', '#687898', '#8090b0', '#a8b8d0',
           '#f8f8b0', '#405838', '#587048', '#708858', '#5a5048', '#787068', '#988e84']
    c = Canvas(W, H)
    grad(c, 0, 96, [2, 3, 4, 5, 4])
    # cloud bands (period 64)
    for band, (y0, col) in enumerate(((16, 6), (34, 5), (58, 6))):
        for x in range(W):
            hh = int(5 + 4 * math.sin((x + band * 20) / 64 * 2 * math.pi) + 2 * math.sin(x / 16 * 2 * math.pi))
            for y in range(y0 - hh // 2, y0 + hh // 2):
                c.set(x, y, col if y > y0 - hh // 2 + 1 else 7)
    # lightning bolt (period 128)
    x = 70
    for y in range(4, 60):
        x += (1 if (y // 6) % 2 else -1)
        for x0 in range(0, W, 128):
            c.set(x0 + x, y, 8)
    # cliff top
    f = profile(64, 8, 104, 9)
    fill_below(c, f, H, 12, edge=14, shade=13)
    floor(c, 112, [11, 10, 9, 9], seed=11, period=32, specks=[11, 9])
    return pal, c


def bd_mire():
    pal = ['#000000', '#182018', '#243024', '#304030', '#405040', '#58685a', '#788a74', '#98a890',
           '#2a2818', '#3c3820', '#4e4a2c', '#68643c', '#a0d060', '#d8f8a0', '#141810']
    c = Canvas(W, H)
    grad(c, 0, 100, [6, 5, 4, 3])
    # dead trees (period 128)
    for x0 in range(30, W, 128):
        for y in range(20, 104):
            for x in range(x0, x0 + 6 - (104 - y) // 30):
                c.set(x, y, 14)
        for k in range(30):
            c.set(x0 + 4 + k, 50 - k // 2, 14)
            c.set(x0 - k // 1, 40 - k // 3, 14)
    # mist band
    for y in range(80, 100):
        for x in range(W):
            if (BAYER4[y % 4][x % 4] + 0.5) / 16 < 0.5 - abs(y - 90) / 22:
                c.set(x, y, 7)
    floor(c, 100, [10, 9, 8, 8], seed=13, period=32, specks=[11, 2])
    # glowing bubbles
    for x0 in range(12, W, 48):
        c.set(x0, 120, 12)
        c.set(x0 + 20, 140, 13)
    return pal, c


def bd_lantern():
    pal = ['#000000', '#181830', '#282848', '#383868', '#504888', '#7060a8', '#9888c8', '#c8b8f0',
           '#f0e8ff', '#60c0d8', '#a0e8f0', '#e0a0e0', '#c060c0', '#ffffff', '#405070']
    c = Canvas(W, H)
    grad(c, 0, 108, [1, 2, 3, 4])
    # crystal facets (period 64)
    for x0 in range(0, W, 64):
        for (ox, top, wd, cA, cB) in ((4, 20, 16, 5, 6), (26, 6, 20, 9, 10), (48, 30, 12, 11, 12)):
            for y in range(top, 108):
                for x in range(x0 + ox, x0 + ox + wd):
                    if y - top > abs(x - x0 - ox - wd // 2) * 2:
                        c.set(x, y, cA if x < x0 + ox + wd // 2 else cB)
            for y in range(top + 4, top + 20):
                c.set(x0 + ox + wd // 2 - 1, y, 13)
    floor(c, 108, [7, 6, 5, 4], seed=14, period=32)
    # reflections
    for y in range(110, H, 4):
        for x in range(W):
            if (x + y) % 32 < 2:
                c.set(x, y, 8)
    return pal, c


def bd_seabed():
    pal = ['#000000', '#081428', '#0c2040', '#123058', '#1a4070', '#24508a', '#3468a0', '#80c8e8',
           '#2a6a40', '#3a8a50', '#58a868', '#c8b080', '#a89060', '#806c48', '#e8f8ff']
    c = Canvas(W, H)
    grad(c, 0, 110, [5, 4, 3, 2, 1])
    # light rays (period 64)
    for x0 in range(0, W, 64):
        for y in range(0, 90):
            for k in range(4):
                c.set(x0 + 10 + y // 3 + k, y, 6 if (y + k) % 2 else c.px[y][min(W - 1, x0 + 10 + y // 3 + k)])
    # kelp (period 48)
    for x0 in range(8, W, 48):
        for y in range(40, 112):
            x = x0 + int(3 * math.sin(y / 7))
            c.set(x, y, 9)
            c.set(x + 1, y, 8)
            if y % 9 == 0:
                c.set(x + 2, y, 10)
                c.set(x - 1, y + 1, 10)
    # bubbles
    for x0 in range(30, W, 64):
        for k, y in enumerate((80, 64, 46)):
            c.set(x0 + k, y, 14)
            c.set(x0 + k + 1, y, 7)
    floor(c, 110, [11, 12, 13, 13], seed=15, period=32, specks=[12, 13, 11])
    return pal, c


def bd_clock():
    pal = ['#000000', '#0c0c18', '#181828', '#242438', '#343050', '#4a4060', '#5a4a30', '#806838',
           '#a88848', '#d0b060', '#f0e090', '#80f0ff', '#283048', '#3c4460', '#ffffff']
    c = Canvas(W, H)
    grad(c, 0, H, [1, 2, 3, 2])
    # gear silhouettes (period 128)
    for (gx, gy, r, col) in ((40, 50, 34, 4), (100, 24, 20, 5), (96, 84, 16, 4)):
        for x0 in range(0, W, 128):
            for y in range(gy - r - 4, gy + r + 5):
                for x in range(gx - r - 4, gx + r + 5):
                    dx, dy = x - gx, y - gy
                    d = math.hypot(dx, dy)
                    a = math.atan2(dy, dx)
                    rr = r + (4 if math.cos(a * 10) > 0.3 else 0)
                    if r * 0.35 < d <= rr:
                        c.set(x0 + x, y, col)
    # glowing seam
    for x in range(W):
        c.set(x, 104, 11 if x % 8 < 4 else 10)
    floor(c, 105, [8, 7, 6, 6], seed=16, period=32)
    for y in range(110, H, 8):
        for x in range(W):
            if x % 16 == 0:
                for yy in range(y, min(H, y + 8)):
                    c.set(x, yy, 6)
    return pal, c


def bd_crypt():
    """The flooded crypt under the abbey: a low barrel vault in candle-dark,
    burial niches stacked in the walls, one guttering candle per bay and black
    water lapping over the flagstones."""
    pal = ['#000000', '#06080c', '#0c1016', '#141a20', '#1e262c', '#2c363a', '#40484a', '#5a605c',
           '#e8b048', '#f8e8a0', '#a86020', '#16282c', '#20404a', '#3c6a70', '#c8bca0']
    c = Canvas(W, H)
    grad(c, 0, 112, [1, 2, 2, 3])
    for x0 in range(0, W, 64):
        # vault ribs: heavy pier, then a low arch
        for x in range(x0, x0 + 12):
            for y in range(0, 112):
                c.set(x, y, 5 if x - x0 < 3 else (4 if x - x0 < 9 else 3))
            # ashlar joints on the pier
            for y in range(6, 112, 12):
                c.set(x, y, 2)
        for x in range(x0 + 12, x0 + 64):
            t = (x - x0 - 12) / 52
            top = 6 + int(34 * (1 - math.sin(t * math.pi)))
            for y in range(0, top):
                c.set(x, y, 3)
            c.set(x, top, 5)
            c.set(x, top + 1, 4)
        # burial niches: two rows of dark slots with a skull glimpse
        for ny, nh in ((48, 14), (70, 14)):
            for nx in (x0 + 18, x0 + 42):
                for y in range(ny, ny + nh):
                    for x in range(nx, nx + 14):
                        edge = y == ny or x in (nx, nx + 13)
                        c.set(x, y, 4 if edge else 1)
                c.set(nx + 3, ny + nh - 1, 6)
                for x in range(nx + 1, nx + 13):
                    c.set(x, ny + nh, 5)
            # a skull in the lower right niche
        sx, sy = x0 + 47, 78
        for dy, row in enumerate(('.ee.', 'e##e', 'eeee', '.e.e')):
            for dx, ch in enumerate(row):
                if ch == 'e':
                    c.set(sx + dx, sy + dy, 7)
                elif ch == '#':
                    c.set(sx + dx, sy + dy, 1)
        # one candle on the pier ledge with a warm halo
        cx = x0 + 6
        for y in range(92, 100):
            c.set(cx, y, 14)
            c.set(cx + 1, y, 14)
        c.set(cx, 91, 10); c.set(cx + 1, 91, 10)
        c.set(cx, 89, 8); c.set(cx + 1, 89, 8); c.set(cx, 90, 9); c.set(cx + 1, 90, 9)
        for y in range(80, 104):
            for x in range(cx - 10, cx + 12):
                d = ((x - cx) ** 2 + ((y - 90) * 1.4) ** 2) ** 0.5
                v = c.px[y][x] if 0 <= x < W else 0
                if 3 < d < 10 and v in (3, 4, 5) and (x + y) % 2 == 0:
                    c.set(x, y, min(7, v + 2))
    # wet flagstones, just drained: joints, silt, and puddles holding the candlelight
    floor(c, 112, [4, 4, 3, 2], seed=13, period=32)
    for k, y in enumerate(range(114, H, 9)):
        for x in range(W):
            c.set(x, y, 2)
        for x in range((k * 11) % 32, W, 32):
            for yy in range(y, min(H, y + 9)):
                c.set(x, yy, 2)
    for x0 in range(0, W, 64):            # a puddle per bay, with the candle in it
        for y in range(122, 134):
            for x in range(x0 + 2, x0 + 30):
                if ((x - x0 - 16) / 14) ** 2 + ((y - 128) / 5) ** 2 < 1:
                    c.set(x, y, 11 if (x + y) % 5 else 12)
        for y in range(124, 132, 2):
            c.set(x0 + 6, y, 8); c.set(x0 + 7, y + 1, 10)
        for x in range(x0 + 36, x0 + 56):              # a silt drift
            for y in range(140, 146):
                if (x * 3 + y) % 7 < 4:
                    c.set(x, y, 6)
    return pal, c


def bd_belfry():
    """The ringing chamber: a cage of oak beams, the bells hanging dark against
    louvred openings full of grey sea light, a boarded floor with rope coils."""
    pal = ['#000000', '#120c08', '#2a1c12', '#3e2a1a', '#5a3e24', '#7a5632', '#9c7442', '#c0a070',
           '#3a3e46', '#646a74', '#9aa2ac', '#d0d6dc', '#4a3016', '#a87c34', '#2e6a5e']
    c = Canvas(W, H)
    grad(c, 0, 120, [2, 2, 3, 3])
    for x0 in range(0, W, 64):
        # louvred opening: grey sky through slats
        for y in range(14, 70):
            for x in range(x0 + 20, x0 + 44):
                arch = y > 24 or ((x - x0 - 32) / 12) ** 2 + ((y - 24) / 10) ** 2 < 1
                if arch:
                    c.set(x, y, 10 if y < 40 else 9)
                    if (y - 26) % 8 in (0, 1) and y > 26:
                        c.set(x, y, 4 if (y - 26) % 8 == 0 else 3)
        for x in range(x0 + 20, x0 + 44):
            c.set(x, 70, 6); c.set(x, 71, 5)
        # posts of the bell frame
        for x in range(x0, x0 + 8):
            for y in range(0, 120):
                c.set(x, y, 6 if x - x0 < 2 else 5 if x - x0 < 6 else 4)
        for y in range(8, 120, 22):
            for x in range(x0, x0 + 8):
                c.set(x, y, 3)
    # the cross beams, with a brace each bay
    for y0 in (6, 84):
        for y in range(y0, y0 + 8):
            for x in range(W):
                c.set(x, y, 7 if y == y0 else 6 if y < y0 + 3 else 5 if y < y0 + 6 else 3)
    for x0 in range(0, W, 64):
        for k in range(26):
            for t in range(4):
                c.set(x0 + 8 + k, 58 + k + t, 5)
                c.set(x0 + 56 - k, 58 + k + t, 5)
    # bells hanging in the gloom: a big one and a small one, alternating bays
    for i, x0 in enumerate(range(0, W, 64)):
        cx = x0 + 32
        big = i % 2 == 0
        top, h, w = (14, 54, 20) if big else (16, 34, 12)
        for y in range(top, top + h):
            t = (y - top) / h
            hw = w * (0.38 + 0.62 * t ** 1.6)
            for x in range(int(cx - hw), int(cx + hw) + 1):
                lx = (x - (cx - hw)) / max(1, 2 * hw)
                c.set(x, y, 13 if lx < 0.22 else 12 if lx < 0.7 else 1)
                if y > top + h * 0.6 and (x + y) % 9 == 0:
                    c.set(x, y, 14)
        for x in range(int(cx - w), int(cx + w) + 1):
            c.set(x, top + h, 13); c.set(x, top + h + 1, 1)
        for y in range(top + h + 2, 112):              # the rope down through the floor
            c.set(cx + 6, y, 7); c.set(cx + 7, y, 5)
    # boarded floor
    floor(c, 112, [5, 4, 4, 3], seed=17, period=32)
    for y in range(112, H):
        for x in range(0, W, 16):
            c.set(x + (y // 12) % 2 * 8, y, 2)
    for k, y in enumerate(range(118, H, 12)):
        for x in range(W):
            c.set(x, y, 3)
    for x0 in range(0, W, 64):                        # coils of rope
        for y in range(136, 146):
            for x in range(x0 + 10, x0 + 26):
                d = ((x - x0 - 18) / 8) ** 2 + ((y - 141) / 4) ** 2
                if 0.35 < d < 1 and (x + y) % 2 == 0:
                    c.set(x, y, 7)
    return pal, c


BUILDERS = {n: globals()['bd_' + n] for n in ORDER if 'bd_' + n in globals()}


def legacy_scene(name):
    """An old one-palette 256x160 backdrop as a Scene: opaque, no parallax, and
    the floor's last 32 lines repeated down to line 224."""
    pal, c = BUILDERS[name]()
    for y in range(1, H):            # fill any gaps left between layers
        for x in range(W):
            if c.px[y][x] == 0:
                c.px[y][x] = c.px[y - 1][x]
    cols = np.array([hexcol(p) for p in pal] + [(0, 0, 0)] * (16 - len(pal)), float)
    idx = np.array(c.px)
    full = np.concatenate([idx] + [idx[128:160]] * 2, 0)
    s = bdkit.Scene(name)
    s.rgb = cols[full]
    s.op[:] = True
    return s


# Field/battle grade (towers r1 sweep): (luma x, saturation x, warmth) applied to a painted scene and its sky
# table, so its backdrop sits within 0.10 of the field areas that fight on it (milestones/towers-r1/sweep).
GRADE = {
    'beach': (0.9, 1.2, 0.07),      # Brindle's bay: a warmer, slightly darker shore under the town's sun
    'abbey': (0.88, 1.0, 0.0),      # the abbey's halls are dimmer than the painted nave
    'fort': (1.0, 0.72, 0.0),       # the casemate cells and signal rooms are near-grey stone
    'shoals': (1.2, 0.8, 0.0),      # the moonlit shoals read lighter and greyer in the field
}


def _grade_rgb(c, k):
    lm, sm, wm = k
    c = np.asarray(c, float)
    g = c @ np.array([0.299, 0.587, 0.114])
    c = g[..., None] + (c - g[..., None]) * sm
    c = c * lm
    c[..., 0] += wm * 255
    c[..., 2] -= wm * 255
    return np.clip(c, 0, 255)


def grade(s, k):
    s.rgb = _grade_rgb(s.rgb, k)
    sky = []
    for (y, col) in s.sky:
        r, g, b = (int(col[i:i + 2], 16) for i in (1, 3, 5))
        r, g, b = (int(round(v)) for v in _grade_rgb([r, g, b], k))
        sky.append((y, f'#{r:02x}{g:02x}{b:02x}'))
    s.sky = sky
    return s


def scene(name):
    if name in bdscenes.SCENES:
        sc = bdscenes.SCENES[name]()
        if name in GRADE:
            grade(sc, GRADE[name])
        return bdkit.finish(sc)
    return legacy_scene(name)


# Dawn variants (Ch5 r2): a second palette and sky for the same tiles, used by
# bt_backdrop.asm once F_SIGNAL_DONE is set (the fort's casemate: no stars).
DAWN = {'fort': lambda: grade(bdscenes.fort(dawn=True), GRADE['fort'])}


def dawn_record(name, cv, s_night):
    """96 palette bytes + a sky table: each palette entry of the night
    conversion refitted to the mean colour its pixels have in the dawn scene
    (pixels that were stars become sky), so the tiles stay as they are."""
    s = bdkit.finish(DAWN[name]())
    sky = s.sky_lines()
    acc, cnt = {}, {}
    reps, TW = cv['reps'], bdkit.TW
    lookup = {k + 1: r for k, r in enumerate(cv['live'])}
    for i, wd in enumerate(cv['map']):
        if not wd & 0x3FF:
            continue
        ty, tx = divmod(i, TW)
        a = reps[lookup[wd & 0x3FF]][0]
        if wd & 0x4000:
            a = a[:, ::-1]
        if wd & 0x8000:
            a = a[::-1]
        p = (wd >> 10 & 7) - 5
        for y in range(8):
            for x in range(8):
                k = int(a[y][x])
                if not k:
                    continue
                Y, X = ty * 8 + y, tx * 8 + x
                c = s.rgb[Y][X] if s.op[Y][X] else sky[Y]
                key = (p, k)
                acc[key] = acc.get(key, 0) + np.array(c, float)
                cnt[key] = cnt.get(key, 0) + 1
    pal = bytearray(cv['pal'])
    for (p, k), v in acc.items():
        r, g, b = (v / cnt[(p, k)]).astype(int)
        w = gfx.rgb_to_bgr555(int(r), int(g), int(b))
        o = (p * 16 + k) * 2
        pal[o], pal[o + 1] = w & 0xFF, w >> 8
    return bytes(pal) + bdkit.sky_table(s)


def db(data, per=32):
    return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per])
                     for i in range(0, len(data), per))


def main():
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)
    L = ['; generated by tools/art/backdrops.py', f'.org ${FIRST_BANK:02X}8000', 'BackdropTable:']
    for i, n in enumerate(ORDER):
        tail = f' .dl Bd{i}_d' if n in DAWN else ' .db 0, 0, 0'     # dawn record (palette + sky) or none
        L.append(f' .dl Bd{i}_c\n .dw Bd{i}_n\n .dl Bd{i}_m, Bd{i}_p, Bd{i}_s, Bd{i}_x\n' + tail)
    # first-fit decreasing (towers r1): big backdrops take a bank each and the small ones fill the gaps;
    # packing in ORDER wasted most of a bank after every small scene and ran out at $F5
    items, previews = [], []
    for i, n in enumerate(ORDER):
        if only and n not in only:
            continue
        s = scene(n)
        cv = bdkit.convert(s)
        sky = bdkit.sky_table(s)
        para = bdkit.para_table(s)
        dawn = dawn_record(n, cv, s) if n in DAWN else b''
        # tiles and map are LZR-packed (tools/lzr.py; LzrUpload decodes them at battle load)
        cv['lz_tiles'] = lzr.pack(cv['tiles'])
        cv['lz_map'] = lzr.pack(gfx.words_bytes(cv['map']))
        size = len(cv['lz_tiles']) + len(cv['lz_map']) + len(cv['pal']) + len(sky) + len(para) + len(dawn)
        items.append((size, i, cv, sky, para, dawn))
        L.insert(1, f'Bd{i}_n = {len(cv["tiles"])}')    # raw tile bytes (the table's chr length)
        previews.append((n, bdkit.render(cv, s), cv['ntiles'], cv['nuniq'], len(cv.get('misfits', []))))
    def pack(order, best):
        free = {bk: 0x8000 for bk in BANKS}
        free[FIRST_BANK] -= 20 * len(ORDER)              # the table heads the first bank
        placed = {bk: [] for bk in BANKS}
        for it in order:
            fits = [bk for bk in BANKS if free[bk] >= it[0]]
            if not fits:
                return None, (it, free)
            bk = min(fits, key=lambda k: free[k]) if best else fits[0]
            free[bk] -= it[0]
            placed[bk].append(it)
        return placed, None
    # first-fit decreasing; if that fails (the banks run within a few hundred bytes of full), an exact
    # depth-first bin packing over the same order, skipping banks with equal free space
    big = sorted(items, key=lambda t: -t[0])
    placed, fail = pack(big, False)
    if placed is None:
        cap = {bk: 0x8000 for bk in BANKS}
        cap[FIRST_BANK] -= 20 * len(ORDER)
        where = [None] * len(big)
        budget = [2_000_000]

        def dfs(k):
            if k == len(big):
                return True
            budget[0] -= 1
            if budget[0] < 0:
                return False
            seen = set()
            for bk in BANKS:
                if cap[bk] >= big[k][0] and cap[bk] not in seen:
                    seen.add(cap[bk])
                    cap[bk] -= big[k][0]; where[k] = bk
                    if dfs(k + 1):
                        return True
                    cap[bk] += big[k][0]
            return False
        if dfs(0):
            placed = {bk: [] for bk in BANKS}
            for k, it in enumerate(big):
                placed[where[k]].append(it)
    if placed is None:
        it, free = fail
        raise SystemExit(f'backdrops overflow their banks: {ORDER[it[1]]} needs {it[0]} bytes, '
                         f'free {sorted(free.values(), reverse=True)[:4]}, total free {sum(free.values())}')
    bank = FIRST_BANK
    for bk in BANKS:
        if not placed[bk]:
            continue
        bank = bk
        if bk != FIRST_BANK:
            L.append(f'.org ${bk:02X}8000')
        for (size, i, cv, sky, para, dawn) in placed[bk]:
            L.append(f'Bd{i}_c:')
            L.append(db(cv['lz_tiles']))
            L.append(f'Bd{i}_m:')
            L.append(db(cv['lz_map']))
            L.append(f'Bd{i}_p:')
            L.append(db(cv['pal']))
            L.append(f'Bd{i}_s:')
            L.append(db(sky))
            L.append(f'Bd{i}_x:')
            L.append(db(para))
            if dawn:
                L.append(f'Bd{i}_d:')
                L.append(db(dawn))
    nfree = sum(1 for bk in BANKS if not placed[bk])
    free = {bk: 0x8000 - (20 * len(ORDER) if bk == FIRST_BANK else 0) - sum(it[0] for it in placed[bk]) for bk in BANKS}
    print(f'backdrop banks: {len(BANKS) - nfree} of {len(BANKS)} used, {sum(free.values()) // 1024} KB free')
    if not only:
        open(os.path.join(out, 'backdrops.asm'), 'w').write('\n'.join(L) + '\n')
        # scene key colour per backdrop (mean of the picture): battle_party.py
        # tints the hero palettes toward it (style guide 7, scene light on sprites)
        import json
        keys = [[int(v) for v in im.reshape(-1, 3).mean(0)] for _, im, _, _, _ in previews]
        json.dump({'order': list(ORDER), 'keys': keys}, open(os.path.join(out, 'bd_keys.json'), 'w'))
    if '--preview' in sys.argv or only:
        from PIL import Image
        cols = 4
        rows = (len(previews) + cols - 1) // cols
        BW, BH = bdkit.W, bdkit.H
        sheet = Image.new('RGB', (BW * cols, BH * rows))
        for k, (n, im, nt, nu, _) in enumerate(previews):
            sheet.paste(Image.fromarray(im.astype(np.uint8)), ((k % cols) * BW, (k // cols) * BH))
        sheet.save(os.path.join(out, '..', 'backdrops_preview.png'))
    print('backdrops:', ', '.join(f'{n} {nt}' + (f'/{nu}' if nu > nt else '') + (f' ({mf} misfit)' if mf else '')
                                  for n, _, nt, nu, mf in previews),
          f'(banks ${FIRST_BANK:02X}-${bank:02X})')


if __name__ == '__main__':
    main()
