"""Reusable procedural textures and props for tilesets. All functions take colour
index lists (global indices, i.e. palette*16 + slot) and return 16x16 Canvases."""

import math
import random

from pixel import Canvas, value_noise, dither_pick


from pixel import BAYER4  # noqa: E402


def grass(cols, seed=0, tufts=True):
    """cols: [dark, mid, light]"""
    c = Canvas(16, 16)
    n = value_noise(16, 16, 4, seed)
    r = random.Random(seed)
    for y in range(16):
        for x in range(16):
            t = n[y][x]
            # mostly mid tone; light and dark only at the extremes, dithered at
            # the edges so the 16px repeat doesn't read as blobs
            d = (BAYER4[y % 4][x % 4] + 0.5) / 16.0 * 0.1
            c.px[y][x] = cols[2] if t + d > 0.76 else cols[1]
            if t - d < 0.16:
                c.px[y][x] = cols[0]
    if tufts:
        for _ in range(2):
            x, y = r.randrange(1, 15), r.randrange(2, 15)
            c.set(x, y, cols[0])
            c.set(x - 1, y - 1, cols[0])
            c.set(x + 1, y - 1, cols[0])
            c.set(x, y - 1, cols[2])
    return c


def flowers(base, petal, center, seed=1):
    c = base.copy()
    r = random.Random(seed)
    spots = [(3, 4), (11, 3), (7, 9), (2, 12), (12, 12)]
    for (x, y) in spots:
        x += r.randrange(-1, 2)
        y += r.randrange(-1, 2)
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            c.set(x + dx, y + dy, petal)
        c.set(x, y, center)
    return c


def dirt(cols, seed=0):
    """cols: [dark, mid, light]"""
    c = Canvas(16, 16)
    n = value_noise(16, 16, 3, seed + 50)
    r = random.Random(seed)
    for y in range(16):
        for x in range(16):
            c.px[y][x] = dither_pick(cols[::-1], n[y][x] * 0.6, x, y)
    for _ in range(4):
        x, y = r.randrange(16), r.randrange(16)
        c.set(x, y, cols[0])
        c.set(x + 1, y, cols[2])
    return c


def water(cols, seed=0, frame=0):
    """cols: [deep, mid, light, foam]"""
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            c.px[y][x] = cols[1]
    for y in range(16):
        for x in range(16):
            v = math.sin((x + frame * 2) * 0.8 + y * 0.35) + math.sin(y * 1.3 - x * 0.2 + frame)
            if v > 1.45:
                c.px[y][x] = cols[2]
            elif v < -1.3:
                c.px[y][x] = cols[0]
    r = random.Random(seed + frame)
    for _ in range(2):
        x, y = r.randrange(1, 14), r.randrange(1, 15)
        c.set(x, y, cols[3])
        c.set(x + 1, y, cols[3])
    return c


def sand(cols, seed=0):
    c = Canvas(16, 16)
    r = random.Random(seed)
    for y in range(16):
        for x in range(16):
            c.px[y][x] = cols[1]
            if r.random() < 0.12:
                c.px[y][x] = cols[0]
            elif r.random() < 0.08:
                c.px[y][x] = cols[2]
    return c


def planks(cols, vertical=False, seed=0):
    """cols: [dark(gap), mid, light]"""
    c = Canvas(16, 16)
    r = random.Random(seed)
    for y in range(16):
        for x in range(16):
            a, b = (x, y) if vertical else (y, x)
            if a % 4 == 3:
                col = cols[0]
            else:
                col = cols[1] if a % 4 else cols[2]
            c.px[y][x] = col
    # board joints
    for i in range(4):
        off = r.randrange(16)
        for k in range(3):
            if vertical:
                c.set(i * 4 + k, off, cols[0])
            else:
                c.set(off, i * 4 + k, cols[0])
    return c


def stone_wall(cols, seed=0, brick_h=4, brick_w=8):
    """cols: [mortar/dark, mid, light, shade]"""
    c = Canvas(16, 16)
    for y in range(16):
        row = y // brick_h
        off = (row % 2) * (brick_w // 2)
        for x in range(16):
            lx = (x + off) % brick_w
            ly = y % brick_h
            if ly == brick_h - 1 or lx == brick_w - 1:
                col = cols[0]
            elif ly == 0 or lx == 0:
                col = cols[2]
            elif ly == brick_h - 2:
                col = cols[3]
            else:
                col = cols[1]
            c.px[y][x] = col
    return c


def shingles(cols, seed=0):
    """Roof shingles. cols: [dark, mid, light]"""
    c = Canvas(16, 16)
    for y in range(16):
        row = y // 4
        off = (row % 2) * 3
        for x in range(16):
            ly = y % 4
            lx = (x + off) % 6
            if ly == 3:
                col = cols[0]
            elif lx == 0:
                col = cols[0]
            elif ly == 0:
                col = cols[2]
            else:
                col = cols[1]
            c.px[y][x] = col
    return c


def round_tree(leaf, trunk, outline, base=None, seed=0):
    """16x32 tree. leaf: [dark, mid, light, highlight]; trunk: [dark, mid].
    Returns (top canvas 16x16 upper layer, bottom canvas upper part, trunk lower)."""
    full = Canvas(16, 32)
    r = random.Random(seed)
    cx, cy = 7.5, 10
    for y in range(0, 24):
        for x in range(16):
            dx, dy = (x + 0.5 - cx) / 7.6, (y + 0.5 - cy) / 10.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                # lighting from top-left
                light = -(dx * 0.6 + dy * 0.8)
                bump = math.sin(x * 1.7 + y * 0.9) * 0.25 + math.sin(x * 0.6 - y * 1.9) * 0.2
                v = light + bump
                if v > 0.55:
                    col = leaf[3]
                elif v > 0.1:
                    col = leaf[2]
                elif v > -0.45:
                    col = leaf[1]
                else:
                    col = leaf[0]
                full.px[y][x] = col
    full.outline(outline)
    # trunk
    for y in range(20, 30):
        for x in range(6, 10):
            if full.px[y][x] % 16 == 0 or y >= 21:
                full.px[y][x] = trunk[1] if x < 8 else trunk[0]
    for x in range(5, 11):
        if full.px[29][x] % 16 == 0:
            full.px[29][x] = trunk[0]
    full.vline(5, 22, 7, outline)
    full.vline(10, 22, 7, outline)
    full.hline(5, 30, 6, outline)
    return full


def outline_rect(c, x, y, w, h, col):
    c.hline(x, y, w, col)
    c.hline(x, y + h - 1, w, col)
    c.vline(x, y, h, col)
    c.vline(x + w - 1, y, h, col)
