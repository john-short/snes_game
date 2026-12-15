#!/usr/bin/env python3
"""The Clockwright Codex's sea chart for the Mode 7 chart scene (src/field/hwchart.asm).

A 512x512 hand-inked chart of the Lantern Sea as it was before the sea went: the old
coastlines (the world map's elevation, tools/art/m7world.py, at half scale), depth
soundings, rhumb lines, a compass rose and a border. Mode 7 plane: chars 1-255 (char 0
is blank), colours 32-127 (0-31 stay the text layer's). Tower, Clock and chain-lamp
sprites go on OBJ palette 7 (colours 240-255), tiles CHART_OBJ (448+).
Writes build/gfx/hwchart.asm (bank $DF) and build/hwchart.png (a preview)."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import m7world as W   # noqa: E402

OUT = os.path.join(ROOT, 'build', 'gfx', 'hwchart.asm')
PREVIEW = os.path.join(ROOT, 'build', 'hwchart.png')
S = 512                   # picture size (plane px)
COL0 = 32                 # first plane colour
NCOL = 96
TOWERS = ['skerry', 'gale', 'mire', 'veil', 'rime']   # VistaTable order (stage.asm; the Veil Lantern)
CLOCK = 'brindle'         # the Clock lies under Brindle (DESIGN: the Seabed Gate)

PARCH = [(236, 220, 176), (226, 206, 160), (212, 190, 142), (190, 164, 116)]   # centre .. edge
SEA = [(196, 206, 176), (178, 196, 170), (160, 184, 164)]                      # shallow .. deep
INK = (74, 50, 32)
INK_L = (128, 96, 64)
RED = (156, 62, 44)
RED_L = (190, 132, 104)
GOLD = (196, 150, 64)


def places():
    p = {n: (c[0] // 2, c[1] // 2) for n, c, *_ in W.PLACES}
    return p


def draw():
    e, moist, basin, region, rim = W.fields()
    e = e[::2, ::2][:S, :S]
    # smooth the coast (a drawn chart, not a survey; fewer distinct 8x8 blocks)
    from PIL import ImageFilter
    ei = Image.fromarray(np.clip(e * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    e = np.array(ei, np.float32) / 255
    yy, xx = np.mgrid[0:S, 0:S]
    img = np.zeros((S, S, 3), np.uint8)
    # parchment: one tone inside the border (flat areas keep the 8x8 blocks few: 255 chars)
    img[:] = PARCH[0]
    step = np.zeros((S, S), int)
    sea = e < 0.46
    deep = e < 0.30
    deeper = e < 0.18
    for m, c in ((sea, SEA[0]), (deep, SEA[1]), (deeper, SEA[2])):
        img[m] = c
    # the sea darkens with the parchment toward the edges
    im = Image.fromarray(img, 'RGB')
    dr = ImageDraw.Draw(im)
    # coastline: land pixels next to sea
    land = ~sea
    coast = land & (np.roll(sea, 1, 0) | np.roll(sea, -1, 0) | np.roll(sea, 1, 1) | np.roll(sea, -1, 1))
    a = np.array(im)
    a[coast] = INK
    # a second, fainter line just offshore (the old way of drawing a shore)
    off = sea & ~coast & (np.roll(coast, 2, 0) | np.roll(coast, -2, 0) | np.roll(coast, 2, 1) | np.roll(coast, -2, 1))
    # depth contour: dotted
    im = Image.fromarray(a, 'RGB')
    dr = ImageDraw.Draw(im)
    # rhumb lines from a wind rose in the open sea, faint red
    rx, ry = 296, 248
    for k in range(8):
        ang = k * math.pi / 4
        x2, y2 = rx + 800 * math.cos(ang), ry + 800 * math.sin(ang)
        col = RED_L
        dr.line([(rx, ry), (x2, y2)], fill=col, width=1)
    # compass rose (bottom right)
    cx, cy, r = 440, 444, 30
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK)
    dr.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], outline=INK_L)
    for k in range(8):
        ang = k * math.pi / 4 - math.pi / 2
        ln = r + 6 if k % 2 == 0 else r - 8
        w = 6 if k % 2 == 0 else 4
        tip = (cx + ln * math.cos(ang), cy + ln * math.sin(ang))
        l1 = (cx + w * math.cos(ang + math.pi / 2), cy + w * math.sin(ang + math.pi / 2))
        l2 = (cx + w * math.cos(ang - math.pi / 2), cy + w * math.sin(ang - math.pi / 2))
        dr.polygon([l1, tip, (cx, cy)], fill=RED if k == 0 else INK)
        dr.polygon([l2, tip, (cx, cy)], fill=PARCH[0] if k else RED_L, outline=INK)
    # the Clock: a gear drawn faint under Brindle, as if inked over and scraped off
    bx, by = places()[CLOCK]
    gr = 22
    for k in range(12):
        ang = k * math.pi / 6
        x1, y1 = bx + gr * math.cos(ang), by + gr * math.sin(ang)
        dr.rectangle([x1 - 2, y1 - 2, x1 + 2, y1 + 2], fill=RED_L)
    dr.ellipse([bx - gr, by - gr, bx + gr, by + gr], outline=RED)
    dr.ellipse([bx - 8, by - 8, bx + 8, by + 8], outline=RED)
    # border: a double rule
    dr.rectangle([6, 6, S - 7, S - 7], outline=INK)
    dr.rectangle([10, 10, S - 11, S - 11], outline=INK_L)
    # outside the border: dark (the book's page edge)
    a = np.array(im)
    a[(xx < 6) | (yy < 6) | (xx > S - 7) | (yy > S - 7)] = (60, 44, 30)
    return a


def obj_tiles():
    """16x16 sprites (4bpp, palette 7): tower lit, tower dark, Clock, Clock red; 8x8 chain lamp
    lit / dim. Colours: 1 ink, 2 gold, 3 white, 4 dark grey, 5 red, 6 red light, 7 amber."""
    pal = [(0, 0, 0), INK, GOLD, (252, 244, 210), (96, 90, 84), (176, 40, 28), (240, 120, 80),
           (240, 186, 90)] + [(0, 0, 0)] * 8

    def tower(lit):
        c = np.zeros((16, 16), int)
        # a small lighthouse glyph: body 4 wide, lamp on top, rays when lit
        c[6:15, 6:10] = 1
        c[7:14, 7:9] = 2 if lit else 4
        c[3:6, 5:11] = 1
        c[4:6, 6:10] = 3 if lit else 4
        c[2, 7:9] = 1
        c[15, 4:12] = 1
        if lit:
            for x in (1, 2, 3):
                c[4, x] = 7; c[4, 15 - x] = 7
            c[1, 4] = 7; c[1, 11] = 7; c[0, 3] = 7; c[0, 12] = 7
        return c

    def clock(red):
        c = np.zeros((16, 16), int)
        for y in range(16):
            for x in range(16):
                rr = math.hypot(x - 7.5, y - 7.5)
                ang = math.atan2(y - 7.5, x - 7.5)
                tooth = 6.2 + 1.4 * (math.cos(ang * 8) > 0.3)
                if rr < tooth:
                    c[y, x] = 1
                if rr < 5.2:
                    c[y, x] = 5 if red else 2
                if rr < 2.4:
                    c[y, x] = 6 if red else 3
        return c

    def lamp(lit):
        c = np.zeros((8, 8), int)
        for y in range(8):
            for x in range(8):
                rr = math.hypot(x - 3.5, y - 3.5)
                if rr < 2.6:
                    c[y, x] = (7 if lit else 4)
                if rr < 1.3:
                    c[y, x] = (3 if lit else 1)
        return c
    big = [tower(True), tower(False), clock(False), clock(True)]
    small = [lamp(True), lamp(False)]
    return big, small, pal


def bpp4(tile):
    out = bytearray()
    for y in range(8):
        for p in (0, 1):
            pass
    for y in range(8):
        b0 = b1 = 0
        for x in range(8):
            v = tile[y][x]
            b0 |= ((v >> 0) & 1) << (7 - x)
            b1 |= ((v >> 1) & 1) << (7 - x)
        out += bytes([b0, b1])
    for y in range(8):
        b2 = b3 = 0
        for x in range(8):
            v = tile[y][x]
            b2 |= ((v >> 2) & 1) << (7 - x)
            b3 |= ((v >> 3) & 1) << (7 - x)
        out += bytes([b2, b3])
    return bytes(out)


def bgr(c):
    r, g, b = (min(31, v >> 3) for v in c)
    return r | (g << 5) | (b << 10)


def db(bs, per=32):
    return '\n'.join(' .db ' + ', '.join(f'${v:02X}' for v in bs[i:i + per]) for i in range(0, len(bs), per))


def dw(ws, per=16):
    return '\n'.join(' .dw ' + ', '.join(f'${v & 0xFFFF:04X}' for v in ws[i:i + per]) for i in range(0, len(ws), per))


def main():
    a = draw()
    flat = a.reshape(-1, 3)
    cols, inv = np.unique(flat, axis=0, return_inverse=True)
    if len(cols) > NCOL:
        pal = W.make_palette(flat, NCOL).astype(np.int32)
        idx = W.nearest(pal.astype(np.float32), flat.astype(np.float32))
    else:
        pal, idx = cols.astype(np.int32), inv.reshape(-1)
    ii = idx.reshape(S, S)
    C = S // 8
    blocks = ii.reshape(C, 8, C, 8).transpose(0, 2, 1, 3).reshape(C * C, 64)
    chars, lab = W.chars_from_blocks(blocks, pal, 255)
    # preview of what the plane will show
    prev = np.zeros((S, S, 3), np.uint8)
    for cell in range(C * C):
        cy, cx = divmod(cell, C)
        prev[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] = pal[chars[lab[cell]]].reshape(8, 8, 3)
    Image.fromarray(prev, 'RGB').save(PREVIEW)
    pl = places()
    o = ['; generated by tools/art/hwchart.py: do not edit', '']
    o += [f'CHART_S = {S}', '']
    # chars 1-255 (char 0 blank): 64 bytes each, colour = palette index + COL0
    cb = bytearray(64)
    for c in chars:
        cb += bytes(int(v) + COL0 for v in c)
    o += ['ChartChr:', db(cb), '']
    o += ['ChartMap:', db([int(v) + 1 for v in lab]), '']
    o += [f'CHART_NCOL = {len(pal)}', 'ChartPal:', dw([bgr(c) for c in pal]), '']
    big, small, opal = obj_tiles()
    ob = bytearray()
    # big sprites: 16x16 = tiles n, n+1, n+16, n+17 in VRAM; stored as two rows of 8 tiles
    # (row 0: TL TR of sprites 0-3; row 1: BL BR), small after them on row 0
    row0, row1 = [], []
    for t in big:
        row0 += [t[0:8, 0:8], t[0:8, 8:16]]
        row1 += [t[8:16, 0:8], t[8:16, 8:16]]
    blank = np.zeros((8, 8), int)
    row0 += [small[0], blank, small[1], blank]     # lamps lit / dim: 16x16 sprites with the dot top left
    row1 += [blank] * 4
    for t in row0:
        ob += bpp4(t)
    o += [f'CHART_OBJ_ROW0 = {len(row0)}', 'ChartObj0:', db(ob), '']
    ob = bytearray()
    for t in row1:
        ob += bpp4(t)
    o += [f'CHART_OBJ_ROW1 = {len(row1)}', 'ChartObj1:', db(ob), '']
    o += ['ChartObjPal:', dw([bgr(c) for c in opal]), '']
    # the towers (VistaTable order) and the Clock, plane px
    pts = []
    for n in TOWERS + [CLOCK]:
        pts += list(pl[n])
    o += ['ChartPts:', dw(pts), '']
    # camera ease: 256 steps of smoothstep 0..255
    o += ['ChartEase:', db([round(255 * (3 * t * t - 2 * t * t * t)) for t in (i / 255 for i in range(256))]), '']
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w').write('\n'.join(o) + '\n')
    print(f'hwchart: {len(pal)} colours, {len(cb) // 64} chars -> {os.path.relpath(OUT, ROOT)}')


if __name__ == '__main__':
    main()
