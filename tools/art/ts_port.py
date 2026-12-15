"""Port tileset: Port Gallow, a granite harbour town left standing over mud.

Key light: grey salt-haze noon from the upper left. Granite quays and
warehouses in cool greys; red brick and tarred timber on the waterfront;
whitewash and ochre tile up the hill; colour only in the market awnings,
shutters and ship paint, so the eye goes to the people and the stalls.

Ground is quay paving ('quay', auto-tiled against the mud of the dry harbour,
with two-cell granite faces 'quay_face2'/'quay_face' carrying the tide stain,
mooring rings and weed), cobbled streets ('cobble') and the harbour mud.

Palettes
  1 ground    paving flags, cobbles, harbour mud, moss
  2 granite   quay faces, tower and warehouse stone, tide stain, rings
  3 brick     warehouses: brick, tarred timber, slate
  4 white     houses: whitewash, ochre roof tiles, teal shutters, glass
  5 ships     hull timber, paint, sailcloth, rope, copper sheathing
  6 market    awning stripes, produce, fish, baskets
  7 admiralty navy and gold, iron, dead lamp glass, posted paper, amber lamp glass
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol, value_noise  # noqa: E402
from tileset import Tileset, terrain_quadrants, SOLID, DOOR, COUNTER  # noqa: E402
import artkit as K  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


PALS = [
    # 1 ground
    H('#1a1614', '#4e4a46', '#6e6862', '#8e877e', '#aaa298', '#3a3632', '#7a6a58', '#9a8870',
      '#4a3e30', '#6c5c46', '#887656', '#a28e6a', '#5e5040', '#4e5a34', '#6e7a44'),
    # 2 granite
    H('#14141a', '#2c2c34', '#44444e', '#5e5e68', '#7c7c86', '#9e9ea6', '#c0c0c6', '#2e3a2c',
      '#4a5a3a', '#d8d4c8', '#a8a294', '#3a2a22', '#6a4a34', '#8a5a3a', '#5a4632'),
    # 3 brick
    H('#1a100c', '#5a2a20', '#7e3a2a', '#a4503a', '#c87458', '#2a1e18', '#4a3426', '#6e4e36',
      '#94704c', '#2e3442', '#4a5266', '#6a7488', '#8e98aa', '#2e4a3a', '#46705a'),
    # 4 white
    H('#1c1a1e', '#b8b0a4', '#d8d2c6', '#f2eee4', '#7a4a2a', '#a8663a', '#cc8a4e', '#2a5a5e',
      '#3e8086', '#64aab0', '#28344e', '#a4cce4', '#e2b246', '#5a3e2a', '#c45e48'),
    # 5 ships
    H('#140c08', '#3a2618', '#5a3c24', '#7a5634', '#9c7448', '#c09a68', '#b8ae94', '#ddd4bc',
      '#a08858', '#4a7a6a', '#6aa08a', '#8a2a22', '#b84434', '#eee6d2', '#30302c'),
    # 6 market
    H('#1a1418', '#a83232', '#d45a4a', '#efe4c8', '#2e7a78', '#4aa8a0', '#d8a838', '#f4d468',
      '#8a9aa8', '#c4d0da', '#e07838', '#5a8a38', '#8a6438', '#b88a50', '#6e4e30'),
    # 7 admiralty
    H('#0c0c12', '#1c2448', '#2e3a6c', '#46568e', '#b88a2a', '#f0c848', '#2a2a32', '#4a4a56',
      '#6e6e7a', '#3a4048', '#5a6470', '#e8e0c8', '#c4b898', '#b03030', '#e8902c'),
]

# ground (1)
G_OUT, FLAG, MORTAR = P(1, 1), [P(1, 2), P(1, 3), P(1, 4), P(1, 5)], P(1, 6)
COB = [P(1, 7), P(1, 8)]
MUD = [P(1, 9), P(1, 10), P(1, 11), P(1, 12)]
WETM, MOSS = P(1, 13), [P(1, 14), P(1, 15)]
# granite (2)
S_OUT = P(2, 1)
GR = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6), P(2, 7)]      # dark .. light
STAIN = [P(2, 8), P(2, 9)]
BARN = [P(2, 10), P(2, 11)]
RING = [P(2, 12), P(2, 13), P(2, 14)]
LADDER = P(2, 15)
# brick (3)
B_OUT = P(3, 1)
BRICK = [P(3, 2), P(3, 3), P(3, 4), P(3, 5)]
TAR = [P(3, 6), P(3, 7), P(3, 8), P(3, 9)]
SLATE = [P(3, 10), P(3, 11), P(3, 12), P(3, 13)]
BDOOR = [P(3, 14), P(3, 15)]
# white (4)
W_OUT = P(4, 1)
PLAST = [P(4, 2), P(4, 3), P(4, 4)]
OCHRE = [P(4, 5), P(4, 6), P(4, 7)]
SHUT = [P(4, 8), P(4, 9), P(4, 10)]
GLASS, GLASS_L, GOLD, WBEAM, POT = P(4, 11), P(4, 12), P(4, 13), P(4, 14), P(4, 15)
# ships (5)
X_OUT = P(5, 1)
WOOD = [P(5, 2), P(5, 3), P(5, 4), P(5, 5), P(5, 6)]
SAIL = [P(5, 7), P(5, 8)]
ROPE = P(5, 9)
COPPER = [P(5, 10), P(5, 11)]
RED = [P(5, 12), P(5, 13)]
NAMEW, XIRON = P(5, 14), P(5, 15)
# market (6)
M_OUT = P(6, 1)
AWR = [P(6, 2), P(6, 3)]
CREAM = P(6, 4)
AWT = [P(6, 5), P(6, 6)]
AWY = [P(6, 7), P(6, 8)]
FISH = [P(6, 9), P(6, 10)]
ORANGE, GREENS = P(6, 11), P(6, 12)
BASKET = [P(6, 13), P(6, 14)]
CRATE = P(6, 15)
# admiralty (7)
A_OUT = P(7, 1)
NAVY = [P(7, 2), P(7, 3), P(7, 4)]
AGOLD = [P(7, 5), P(7, 6)]
IRON = [P(7, 7), P(7, 8), P(7, 9)]
DLAMP = [P(7, 10), P(7, 11)]
PAPER = [P(7, 12), P(7, 13)]
SEAL, AMBER = P(7, 14), P(7, 15)      # amber: lamp glass on the launch


# ---------------------------------------------------------------------------
# ground
# ---------------------------------------------------------------------------
def flags_tex(seed, worn=0.0):
    """Granite paving flags, staggered courses, each slab its own tone."""
    c = Canvas(16, 16, FLAG[1])
    r = random.Random(seed)
    for row in range(2):
        y0 = row * 8
        off = r.randrange(3, 7) if row else 0
        xs = [0 - off, 8 - off + r.randrange(-1, 2), 16 - off]
        if xs[-1] < 16:
            xs.append(xs[-1] + 8)
        for a, b in zip(xs, xs[1:]):
            tone = FLAG[0] if r.random() < 0.08 else FLAG[2] if r.random() < 0.06 else FLAG[1]   # wear shows as moss
                                                                                           # only: no two-tone patches (r2)
            for y in range(y0, y0 + 8):
                for x in range(a, b):
                    c.set(x % 16, y, tone)
            for y in range(y0, y0 + 8):
                c.set(a % 16, y, MORTAR)
            for x in range(a, b):
                c.set(x % 16, y0, MORTAR if r.random() < 0.35 else FLAG[0])   # softer bed joints
    for _ in range(5):
        c.set(r.randrange(16), r.randrange(16), FLAG[0])
    if worn:
        for _ in range(int(6 * worn)):
            x, y = r.randrange(16), r.randrange(16)
            if c.get(x, y) == MORTAR:
                c.set(x, y, MOSS[0])
    return c


def cobble_tex(seed):
    """Worn setts in staggered rows of mixed widths, dark joints, a lit top edge."""
    c = Canvas(16, 16, FLAG[0])
    r = random.Random(seed)
    widths = [(5, 3, 4, 4), (4, 4, 3, 5), (3, 5, 4, 4), (4, 3, 5, 4)]
    for row in range(4):
        y0 = row * 4
        x = (row * 3) % 16
        for w in widths[(row + seed) % 4]:
            col = r.choice((COB[0], COB[0], COB[0], COB[1], FLAG[1]))
            for yy in range(y0, y0 + 3):
                for xx in range(x, x + w - 1):
                    c.set(xx % 16, yy, col)
            for xx in range(x, x + w - 1):
                if r.random() < 0.5:
                    c.set(xx % 16, y0, FLAG[2] if col != COB[1] else FLAG[3])
            x += w
    return c


def mud32_tex(seed):
    """32-px harbour mud: soft noise, wet specks scattered over the whole
    block (not one per 16-px cell, which drew a lattice), a few shell bits.
    Laid as 2x2-cell blocks in the four flips (ch2.mud_pattern)."""
    c = K.tex(32, 32, [MUD[0], MUD[1], MUD[1], MUD[2]], scale=7, seed=seed, contrast=0.45)
    r = random.Random(seed)
    for _ in range(7):
        x, y = r.randrange(32), r.randrange(32)
        c.set(x, y, WETM)
        if r.random() < 0.5:
            c.set((x + 1) % 32, y, MUD[3])
    return c


def mud_tex(seed, dark=0.0):
    c = K.tex(16, 16, [MUD[0], MUD[1], MUD[1], MUD[2]], scale=6, seed=seed, contrast=0.45, bias=-dark)
    r = random.Random(seed)
    for _ in range(3):
        x, y = r.randrange(16), r.randrange(16)
        c.set(x, y, WETM); c.set((x + 1) % 16, y, MUD[3])
    return c


def quay_face(le, re_, part, seed):
    """16x16 piece of a 32-px dressed-granite quay wall: coping stones on top,
    ashlar courses, the green-black tide stain and barnacles at the foot."""
    full = Canvas(16, 32, GR[2])
    r = random.Random(seed)
    # coping
    full.rect(0, 0, 16, 4, GR[4]); full.hline(0, 0, 16, GR[5]); full.hline(0, 4, 16, S_OUT)
    for x in (0, 8):
        full.vline(x, 0, 4, GR[1])
    # ashlar courses
    for k, y0 in enumerate(range(5, 30, 5)):
        off = 4 if k % 2 else 0
        for x0 in range(-off, 16, 8):
            tone = r.choice((GR[2], GR[3], GR[3], GR[2]))
            for y in range(y0, y0 + 4):
                for x in range(x0, x0 + 7):
                    if 0 <= x < 16:
                        full.set(x, y, tone)
            for x in range(x0, x0 + 7):
                if 0 <= x < 16:
                    full.set(x, y0, GR[4] if tone == GR[3] else GR[3])
        full.hline(0, y0 + 4, 16, GR[1])
    # the tide stain: dark wet band with weed
    for x in range(16):
        top = 19 + int(1.3 * math.sin(x * 0.7 + seed))
        for y in range(top, 31):
            v = full.get(x, y)
            full.set(x, y, STAIN[0] if v in (GR[1], GR[2]) else STAIN[1] if v == GR[3] else GR[2])
        full.set(x, top, STAIN[1])
    for _ in range(7):
        x, y = r.randrange(0, 15), r.randrange(24, 29)
        full.set(x, y, BARN[0]); full.set(x + 1, y, BARN[1])
    full.hline(0, 31, 16, S_OUT)
    if le:
        full.vline(0, 0, 32, S_OUT); full.vline(1, 0, 32, GR[4])
    if re_:
        full.vline(15, 0, 32, S_OUT); full.vline(14, 0, 32, GR[1])
    return full.sub(0, part * 16, 16, 16)


# ---------------------------------------------------------------------------
# building parts
# ---------------------------------------------------------------------------
def slate_roof(c, x0, y0, w, h, seed=0, ramp=None, out=B_OUT):
    dk, md, lt, hi = ramp or SLATE
    r = random.Random(seed)
    c.rect(x0, y0, w, h, md)
    for yy in range(y0 + 4, y0 + h - 3, 3):
        off = (yy // 3) % 2 * 3
        for xx in range(x0, x0 + w):
            c.set(xx, yy, dk)
            if (xx - x0 + off) % 6 == 0:
                c.set(xx, yy + 1, dk)
            elif r.random() < 0.1:
                c.set(xx, yy + 1, lt)
    for yy in range(y0, y0 + h):                 # light from the left
        for xx in range(x0, x0 + w):
            t = (xx - x0) / max(1, w - 1)
            if c.get(xx, yy) == md and t < 0.15 and K.bayer(xx, yy) > t / 0.15:
                c.set(xx, yy, lt)
            elif c.get(xx, yy) == md and t > 0.82 and K.bayer(xx, yy) < (t - 0.82) / 0.18:
                c.set(xx, yy, dk)
    c.rect(x0, y0, w, 3, lt); c.hline(x0, y0, w, hi); c.hline(x0, y0 + 3, w, dk)
    c.rect(x0, y0 + h - 3, w, 2, dk); c.hline(x0, y0 + h - 4, w, hi)
    c.hline(x0, y0 + h - 1, w, out); c.vline(x0, y0, h, out); c.vline(x0 + w - 1, y0, h, out)
    c.hline(x0, y0, w, out)


def brick_wall(c, x0, y0, w, h, seed=0):
    r = random.Random(seed)
    c.rect(x0, y0, w, h, BRICK[0])
    for k, yy in enumerate(range(y0, y0 + h, 3)):
        off = 2 if k % 2 else 0
        for xx in range(x0 - off, x0 + w, 5):
            col = r.choice((BRICK[1], BRICK[1], BRICK[2], BRICK[1]))
            for y in range(yy, min(y0 + h, yy + 2)):
                for x in range(max(x0, xx), min(x0 + w, xx + 4)):
                    c.set(x, y, col)
            if r.random() < 0.15 and x0 <= xx < x0 + w:
                c.set(xx, yy, BRICK[3])


def tar_wall(c, x0, y0, w, h, seed=0):
    """Tarred weatherboard: horizontal planks, lit upper edge."""
    r = random.Random(seed)
    for k, yy in enumerate(range(y0, y0 + h, 4)):
        for y in range(yy, min(y0 + h, yy + 4)):
            for x in range(x0, x0 + w):
                c.set(x, y, TAR[1] if y > yy else TAR[2])
        for x in range(x0, x0 + w):
            if r.random() < 0.08:
                c.set(x, min(y0 + h - 1, yy + 2), TAR[0])
        c.hline(x0, min(y0 + h - 1, yy + 3), w, TAR[0])


def plaster(c, x0, y0, w, h, seed=0):
    r = random.Random(seed)
    c.rect(x0, y0, w, h, PLAST[1])
    for _ in range(w * h // 12):
        c.set(x0 + r.randrange(w), y0 + r.randrange(h), PLAST[2] if r.random() < 0.6 else PLAST[0])


def tile_roof(c, x0, y0, w, h, seed=0):
    """Ochre pantiles: vertical rolls, lit left edges, dark eave."""
    c.rect(x0, y0, w, h, OCHRE[1])
    for xx in range(x0, x0 + w):
        k = (xx - x0) % 4
        for yy in range(y0, y0 + h):
            if k == 0:
                c.set(xx, yy, OCHRE[2])
            elif k == 3:
                c.set(xx, yy, OCHRE[0])
        for yy in range(y0 + 4, y0 + h - 2, 4):
            c.set(xx, yy, OCHRE[0])
    c.rect(x0, y0, w, 2, OCHRE[2]); c.hline(x0, y0 + 2, w, OCHRE[0])
    c.hline(x0, y0 + h - 2, w, OCHRE[0])
    c.hline(x0, y0 + h - 1, w, W_OUT); c.vline(x0, y0, h, W_OUT); c.vline(x0 + w - 1, y0, h, W_OUT)
    c.hline(x0, y0, w, W_OUT)


def window(c, x, y, kit, shutters=False, w=10, h=10):
    if kit == 'white':
        fr, out, sill = PLAST[2], W_OUT, PLAST[0]
        gl, gll = GLASS, GLASS_L
    else:
        fr, out, sill = TAR[3], B_OUT, TAR[0]
        gl, gll = SLATE[0], SLATE[2]
    c.rect(x, y, w, h, out)
    c.rect(x + 1, y + 1, w - 2, h - 2, fr)
    c.rect(x + 2, y + 2, w - 4, h - 4, gl)
    c.line(x + 2, y + h // 2, x + w // 2, y + 2, gll)
    c.vline(x + w // 2, y + 2, h - 4, fr)
    c.hline(x - 1, y + h, w + 2, sill)
    if shutters and kit == 'white':
        for sx in (x - 4, x + w):
            c.rect(sx, y, 4, h, SHUT[1]); c.vline(sx, y, h, SHUT[2] if sx < x else SHUT[0])
            for yy in range(y + 2, y + h, 3):
                c.hline(sx + 1, yy, 2, SHUT[0])


def door(c, x, y, kit, w=10, h=14):
    out = W_OUT if kit == 'white' else B_OUT
    c.rect(x, y, w, h, out)
    if kit == 'white':
        c.rect(x + 1, y + 1, w - 2, h - 1, SHUT[0]); c.hline(x + 1, y + 1, w - 2, SHUT[2])
        for k in range(3, w - 1, 3):
            c.vline(x + k, y + 2, h - 2, SHUT[1] if k % 2 else SHUT[0])
        c.set(x + w - 3, y + h // 2 + 1, GOLD)
    else:
        c.rect(x + 1, y + 1, w - 2, h - 1, BDOOR[0]); c.hline(x + 1, y + 1, w - 2, BDOOR[1])
        for k in range(3, w - 1, 3):
            c.vline(x + k, y + 2, h - 2, TAR[0])
        c.set(x + w - 3, y + h // 2 + 1, BRICK[3])


def attrs_for(w, rows, door_cols):
    out = []
    for y in range(rows):
        out.append(''.join('D' if (y == rows - 1 and x in door_cols) else '#' for x in range(w)))
    return out


def warehouse(w, seed):
    """Waterfront warehouse: brick ground floor, tarred loft, slate roof, a
    hoist beam over the loft door, big double doors."""
    W, Hh = w * 16, 5 * 16
    c = Canvas(W, Hh)
    slate_roof(c, 0, 0, W, 30, seed)
    tar_wall(c, 1, 30, W - 2, 18, seed)
    brick_wall(c, 1, 48, W - 2, 32, seed)
    c.vline(0, 30, 50, B_OUT); c.vline(W - 1, 30, 50, B_OUT); c.hline(0, Hh - 1, W, B_OUT)
    c.hline(1, 30, W - 2, TAR[0])                # eave shadow
    c.hline(1, 48, W - 2, B_OUT); c.hline(1, 49, W - 2, BRICK[3])     # string course
    # loft door with a hoist beam and hook
    lx = W // 2 - 6
    c.rect(lx, 33, 12, 14, B_OUT); c.rect(lx + 1, 34, 10, 13, TAR[0])
    c.vline(lx + 6, 34, 13, TAR[1])
    c.rect(lx + 3, 26, 6, 3, TAR[3]); c.hline(lx + 3, 29, 6, B_OUT)
    c.vline(lx + 8, 29, 9, ROPE_B); c.set(lx + 8, 38, IRON_B); c.set(lx + 7, 39, IRON_B)
    # double doors (door cells = the two middle columns)
    dx = W // 2 - 12
    c.rect(dx, 58, 24, 22, B_OUT)
    c.rect(dx + 1, 59, 22, 21, BDOOR[0])
    for k in range(2, 22, 4):
        c.vline(dx + 1 + k, 59, 21, TAR[0])
    c.vline(dx + 12, 59, 21, B_OUT)
    c.line(dx + 1, 60, dx + 11, 78, BDOOR[1]); c.line(dx + 13, 78, dx + 22, 60, BDOOR[1])
    c.hline(dx - 1, 57, 26, BRICK[3])
    for wx in range(6, W - 10, 16):              # small barred windows on the brick
        if abs(wx + 5 - W // 2) > 16:
            window(c, wx, 54, 'brick', w=8, h=8)
            for k in (2, 4, 6):
                c.vline(wx + k, 55, 6, B_OUT)
    door_cols = (w // 2 - 1, w // 2)
    return c, attrs_for(w, 5, door_cols)


ROPE_B, IRON_B = TAR[3], B_OUT


def white_house(w, rows, door_col, seed, shop=None):
    """Whitewashed house: ochre pantiles, teal shutters, a stone step."""
    W, Hh = w * 16, rows * 16
    c = Canvas(W, Hh)
    roof_h = (rows - 2) * 16 + 4
    plaster(c, 1, roof_h - 4, W - 2, Hh - roof_h + 4, seed)
    c.vline(0, roof_h - 4, Hh, W_OUT); c.vline(W - 1, roof_h - 4, Hh, W_OUT); c.hline(0, Hh - 1, W, W_OUT)
    c.rect(1, Hh - 4, W - 2, 3, PLAST[0]); c.hline(1, Hh - 4, W - 2, PLAST[2])
    tile_roof(c, 0, 0, W, roof_h, seed)
    c.hline(1, roof_h, W - 2, PLAST[0])
    if rows >= 4:                                # chimney
        cx = W - 14
        c.rect(cx, 0, 7, 9, PLAST[1]); c.rect(cx, 0, 7, 2, PLAST[2]); c.rect(cx - 1, 0, 9, 1, W_OUT)
        c.vline(cx - 1, 0, 9, W_OUT); c.vline(cx + 7, 0, 9, W_OUT)
    by = Hh - 16
    door(c, door_col * 16 + 3, by + 1, 'white')
    for col in range(w):
        if col == door_col:
            continue
        window(c, col * 16 + 4, by + 2, 'white', shutters=(shop is None))
    if rows >= 4:
        for col in range(w):
            window(c, col * 16 + 4, by - 14, 'white', shutters=True)
    if shop:
        awning(c, 1, by - 4, W - 2, 'house')
    return c, attrs_for(w, rows, (door_col,))


def awning(c, x, y, w, style):
    a, b = {'red': (AWR, CREAM), 'teal': (AWT, CREAM), 'yellow': (AWY, AWR[0]),
            'house': (SHUT, PLAST[2])}[style]
    edge = W_OUT if style == 'house' else M_OUT
    for xx in range(x, x + w):
        col = a[1] if (xx - x) // 3 % 2 == 0 else b
        for yy in range(y, y + 5):
            c.set(xx, yy, col if yy > y else a[0])
        if (xx - x) % 3 != 2:
            c.set(xx, y + 5, col)
    c.hline(x, y, w, edge)


def signboard(c, x, y, glyph):
    """Hanging sign on an iron bracket: 'lantern' (inn), 'anchor' (chandlery)."""
    c.hline(x, y, 12, W_OUT)
    c.vline(x + 2, y, 3, W_OUT); c.vline(x + 9, y, 3, W_OUT)
    c.rect(x, y + 3, 12, 9, TAR_SIGN)
    c.rect(x + 1, y + 4, 10, 7, CREAM_SIGN)
    if glyph == 'lantern':
        c.rect(x + 4, y + 5, 4, 5, OCHRE[2]); c.rect(x + 5, y + 6, 2, 3, GOLD); c.hline(x + 4, y + 5, 4, W_OUT)
    else:
        c.vline(x + 6, y + 5, 5, W_OUT); c.hline(x + 4, y + 6, 5, W_OUT)
        c.set(x + 4, y + 9, W_OUT); c.set(x + 8, y + 9, W_OUT); c.hline(x + 5, y + 10, 3, W_OUT)
    c.outline(W_OUT)


TAR_SIGN, CREAM_SIGN = WBEAM, PLAST[2]


def harbour_tower():
    """The harbourmaster's tower: granite, a clock that stopped when the sea
    went, a slate cap, the port flag. 3x6, door bottom middle."""
    W, Hh = 48, 96
    c = Canvas(W, Hh)
    r = random.Random(5)
    # shaft
    for y in range(22, Hh):
        for x in range(4, 44):
            c.set(x, y, GR[3] if x < 14 else GR[2] if x < 36 else GR[1])
    for k, y0 in enumerate(range(24, Hh - 2, 6)):
        off = 5 if k % 2 else 0
        c.hline(4, y0, 40, GR[1])
        for x0 in range(4 - off, 44, 10):
            if 4 <= x0 < 44:
                c.vline(x0, y0, 6, GR[1])
            if 4 <= x0 + 1 < 44:
                c.set(x0 + 1, y0 + 1, GR[5] if x0 < 20 else GR[4])
    c.vline(4, 22, Hh - 22, S_OUT); c.vline(43, 22, Hh - 22, S_OUT)
    # cornice
    c.rect(1, 18, 46, 5, GR[4]); c.hline(1, 18, 46, GR[5]); c.hline(1, 22, 46, GR[1])
    c.hline(1, 23, 46, S_OUT); c.vline(1, 18, 5, S_OUT); c.vline(46, 18, 5, S_OUT)
    # slate cap with a flagpole
    for y in range(4, 18):
        hw = 6 + (y - 4) * 1.4
        for x in range(int(24 - hw), int(24 + hw) + 1):
            c.set(x, y, SLATE_T[1] if x < 24 else SLATE_T[0])
    c.vline(24, 0, 6, S_OUT)
    for k in range(5):
        c.hline(25, 1 + k, 8 - k, RING[2] if k % 2 else BARN[0])
    # clock face, stopped at the hour the sea went
    K.lit_ellipse(c, 24, 34, 8, 8, [BARN[1], BARN[1], BARN[0], BARN[0]])
    c.ellipse(24, 34, 8, 8, S_OUT, fill=False)
    c.line(24, 34, 24, 28, S_OUT); c.line(24, 34, 28, 36, S_OUT)
    for a in range(12):
        c.set(24 + int(6.5 * math.sin(a * 0.5236)), 34 - int(6.5 * math.cos(a * 0.5236)), GR[1])
    # windows and door
    for wy in (50, 66):
        c.rect(19, wy, 10, 12, S_OUT); c.rect(20, wy + 1, 8, 10, GR[0]); c.line(20, wy + 6, 24, wy + 2, GR[3])
        c.hline(18, wy + 12, 12, GR[4])
    c.rect(18, 80, 12, 16, S_OUT); c.rect(19, 81, 10, 15, BDOOR_T)
    c.vline(24, 81, 15, S_OUT); c.set(27, 88, RING[2])
    c.hline(16, 79, 16, GR[5])
    c.hline(4, Hh - 1, 40, S_OUT)
    for _ in range(10):                           # salt streaks
        x, y = r.randrange(6, 42), r.randrange(26, 90)
        c.vline(x, y, 3, GR[4])
    return c, ['###', '###', '###', '###', '###', '#D#']


SLATE_T = [GR[1], GR[2]]
BDOOR_T = RING[0]


def brig():
    """A merchant brig beached against the quay, heeled hard over to port:
    we see her deck slanting away from us, masts down across the mud. 7x4."""
    W, Hh = 112, 64
    c = Canvas(W, Hh)
    # hull side (the starboard planking, tipped up toward us)
    for x in range(4, 108):
        t = (x - 56) / 52
        top = int(22 + 10 * t ** 4)
        bot = int(60 - 8 * t ** 4)
        for y in range(top, bot):
            u = (y - top) / max(1, bot - top)
            k = 4 if u < 0.07 else 3 if u < 0.4 else 2 if u < 0.75 else 1
            c.set(x, y, WOOD[k])
        for y in range(top + 5, bot - 3, 5):
            c.set(x, y, WOOD[1] if y < 44 else WOOD[0])
        c.set(x, top, X_OUT)
        if bot - 10 > top + 6:
            c.set(x, bot - 10, RED[1]); c.set(x, bot - 9, RED[0])     # the painted band
        for y in range(bot - 6, bot):
            if c.get(x, y):
                c.set(x, y, COPPER[0] if (x + y) % 5 else COPPER[1])  # copper sheathing
        c.set(x, bot, X_OUT)
    # deck edge and rail along the top
    for x in range(10, 102):
        t = (x - 56) / 52
        top = int(22 + 10 * t ** 4)
        c.set(x, top - 1, WOOD[4]); c.set(x, top - 2, WOOD[2])
        if x % 7 == 0:
            c.vline(x, top - 5, 4, WOOD[3])
        c.set(x, top - 5, WOOD[4])
    # masts lying across the top of the picture, with furled sail
    c.line(30, 18, 2, 2, WOOD[3]); c.line(31, 18, 3, 2, WOOD[1])
    c.line(70, 17, 104, 0, WOOD[3]); c.line(71, 17, 105, 0, WOOD[1])
    for k in range(8):
        c.ellipse(18 - k * 1.6 + 8, 10 - k * 0.6 + 2, 2.5, 1.6, SAIL[1] if k % 2 else SAIL[0])
        c.ellipse(78 + k * 2.6, 13 - k * 1.2, 2.5, 1.6, SAIL[1] if k % 2 else SAIL[0])
    c.line(30, 18, 50, 24, ROPE); c.line(70, 17, 60, 24, ROPE); c.line(4, 4, 12, 22, ROPE)
    # name board
    c.rect(44, 40, 24, 6, X_OUT); c.rect(45, 41, 22, 4, WOOD[1])
    for k in range(0, 20, 3):
        c.hline(46 + k, 42, 2, NAMEW)
    c.outline(X_OUT)
    K.drop_shadow(c, None, X_OUT)
    return c, ['.......', '#######', '#######', '#######']


def gristle():
    """Osk's salvage boat Gristle: a stubby Varrin diving tender keeled over on
    her side, patched hull, a diving helmet and air hose on deck, cabin hatch
    (door) facing us. 4x3."""
    W, Hh = 64, 48
    c = Canvas(W, Hh)
    for x in range(3, 61):
        t = (x - 32) / 29
        top = int(14 + 6 * t ** 4)
        bot = int(44 - 4 * t ** 4)
        for y in range(top, bot):
            u = (y - top) / max(1, bot - top)
            k = 4 if u < 0.1 else 3 if u < 0.45 else 2 if u < 0.8 else 1
            c.set(x, y, WOOD[k])
        for y in range(top + 4, bot - 2, 4):
            c.set(x, y, WOOD[1])
        c.set(x, top, X_OUT)
        c.set(x, bot - 6, SHUTB[1]); c.set(x, bot - 5, SHUTB[0])       # teal Varrin stripe
    for (px, py, pw, ph) in ((12, 22, 7, 6), (44, 26, 6, 5)):          # patches, nailed
        c.rect(px, py, pw, ph, WOOD[0]); c.rect(px + 1, py + 1, pw - 2, ph - 2, WOOD[3])
        for (nx, ny) in ((px + 1, py + 1), (px + pw - 2, py + 1), (px + 1, py + ph - 2), (px + pw - 2, py + ph - 2)):
            c.set(nx, ny, XIRON)
    # cabin with a hatch (the door: cells 1..2 of the bottom row)
    c.rect(22, 4, 20, 14, WOOD[2]); c.rect(22, 4, 20, 3, WOOD[4]); c.vline(22, 4, 14, WOOD[3])
    c.rect(26, 30, 12, 14, X_OUT); c.rect(27, 31, 10, 13, WOOD[0]); c.hline(27, 31, 10, WOOD[3])
    c.set(35, 37, COPPER[1])
    c.rect(28, 8, 7, 6, X_OUT); c.rect(29, 9, 5, 4, COPPER[0]); c.set(30, 10, NAMEW)   # porthole
    # diving helmet and hose on the cabin roof
    K.lit_ellipse(c, 50, 8, 5, 5, [COPPER[0], COPPER[0], COPPER[1], COPPER[1]])
    c.ellipse(50, 9, 2, 2, X_OUT); c.set(50, 8, SAIL[1])
    for k in range(18):
        c.set(45 - k, 10 + int(2 * math.sin(k * 0.5)), XIRON if k % 2 else WOOD[1])
    c.line(6, 12, 2, 46, ROPE)                     # mooring line
    c.outline(X_OUT)
    K.drop_shadow(c, None, X_OUT)
    return c, ['....', '####', '#DD#']


SHUTB = [COPPER[0], COPPER[1]]


# ---------------------------------------------------------------------------
# the Admiralty launch scene (Chapter 2, Corvane on the dry harbour)
# ---------------------------------------------------------------------------
def _rgb(v):
    return PALS[v // 16 - 1][v % 16]


def legalise(c):
    """Make every 8x8 tile use one sub-palette: pixels of a minority palette
    become the nearest colour of the tile's main palette (by pixel count)."""
    for ty in range(0, c.h, 8):
        for tx in range(0, c.w, 8):
            cnt = {}
            for y in range(ty, ty + 8):
                for x in range(tx, tx + 8):
                    v = c.px[y][x]
                    if v % 16:
                        cnt[v // 16] = cnt.get(v // 16, 0) + 1
            if len(cnt) < 2:
                continue
            main = max(cnt, key=lambda k: cnt[k])
            for y in range(ty, ty + 8):
                for x in range(tx, tx + 8):
                    v = c.px[y][x]
                    if v % 16 and v // 16 != main:
                        r = _rgb(v)
                        c.px[y][x] = min((P(main, i) for i in range(1, 16)),
                                         key=lambda q: sum((a - b) ** 2 for a, b in zip(_rgb(q), r)))
    return c


def blank_cells(c, cells):
    """A copy of picture c with some cells emptied: add_picture then spends
    no tiles on cells that anim_cells is about to replace (the port bank is full)."""
    c = c.copy()
    for (cx, cy) in cells:
        for y in range(cy * 16, cy * 16 + 16):
            for x in range(cx * 16, cx * 16 + 16):
                c.px[y][x] = 0
    return c


def anim_cells(ts, name, frames, period, cells, attr=SOLID, base='mud', pri=False):
    """Animate some cells of a picture already added with add_picture: the
    cells' upper (BG1) tiles get unique, consecutive tiles, and one tile
    animation streams all of them every `period` frames. frames: canvases of
    the whole picture; cells: [(cx, cy)]. Each 8x8 tile keeps its frame-0
    sub-palette in every frame (legalise the frames against frame 0 first).
    The engine runs at most 4 animations per tileset."""
    import gfx
    first = len(ts.chr) // 32
    chrs = [bytearray() for _ in frames]
    for (cx, cy) in cells:
        up = []
        for ty in range(2):
            for tx in range(2):
                x0, y0 = cx * 16 + tx * 8, cy * 16 + ty * 8
                pal0 = None
                for f, cv in enumerate(frames):
                    px = [cv.px[y0 + y][x0 + x] for y in range(8) for x in range(8)]
                    if pal0 is None:
                        pal0 = max(({v // 16 for v in px if v % 16} or {7}),
                                   key=lambda q: sum(1 for v in px if v // 16 == q and v % 16))
                    local = [(v % 16) if v // 16 == pal0 else 0 for v in px]
                    chrs[f] += gfx.encode_tile(local, 4)
                idx = len(ts.chr) // 32
                ts.chr += chrs[0][-32:]
                ts.lookup[('anim', idx)] = idx
                up.append(idx | (pal0 << 10) | (0x2000 if pri else 0))
        nm = f'{name}_{cx}_{cy}'
        lo = ts.metatiles[nm][0]
        ts.metatiles[nm] = [lo, up, ts.metatiles[nm][2]]
    ts.anims.append((first, [bytes(c) for c in chrs], period))


def marine_frame(step, lean):
    """A marine seen from the side, facing left, leaning into a tow rope:
    the field 'soldier' sprite, recoloured into the brick palette (3), the
    upper body sheared `lean` px forward."""
    import chars
    f = chars.make_body_frame('left', step, dict(hair='cap'))
    m = {1: B_OUT, 2: BRICK[3], 3: BRICK[2], 4: TAR[0], 5: B_OUT, 15: TAR[1], 6: SLATE[1], 7: SLATE[0],
         8: TAR[0], 9: B_OUT, 10: B_OUT, 11: TAR[0], 12: SLATE[3], 13: TAR[3], 14: TAR[2]}
    c = Canvas(16, 24)
    for y in range(24):
        sh = int(round(lean * max(0, 14 - y) / 14))
        for x in range(16):
            v = f.px[y][x]
            if v:
                c.set(x - sh, y, m.get(v, B_OUT))
    return c


def launch_scene(haul=0, flick=0, flag=0):
    """The Admiralty launch on the mud, 6x3 cells: two marines on the tow
    rope (cells 0-1), the boat on sledge runners (cells 2-5). Bow left,
    transom right, a mound of confiscated harbour lamps heaped above the
    gunwale: brass caps and bails, amber glass, a few tipped over, one still
    lit. haul: rope team phase (0/1); flick: lit lamp (0-2); flag: pennant (0-2)."""
    W, Hh = 96, 48
    c = Canvas(W, Hh)
    r = random.Random(41)
    # ---- sledge runners: two long skids, curled noses, cradle chocks ----
    for (dx, y0, far) in ((4, 36, True), (0, 39, False)):
        x0, x1 = 30 + dx, 90 + dx
        for x in range(x0, x1):
            c.set(x, y0, WOOD[3] if not far else WOOD[2]); c.set(x, y0 + 1, WOOD[1]); c.set(x, y0 + 2, X_OUT)
        for k, (nx, ny) in enumerate(((x0 - 1, y0 - 1), (x0 - 2, y0 - 2), (x0 - 2, y0 - 3), (x0 - 1, y0 - 4))):
            c.set(nx, ny, WOOD[3]); c.set(nx + 1, ny, WOOD[1])           # the curled nose
        c.set(x1, y0, WOOD[1]); c.set(x1, y0 + 1, X_OUT)
    # ---- hull: stem rising at the bow, rocker, flat transom ----
    bow, stern = 36, 90
    for x in range(bow, stern):
        t = (x - bow) / (stern - bow)
        sheer = 17 + int(round(3 * math.sin(math.pi * min(1, t * 1.1))))     # dips amidships, rises fore and aft
        if t < 0.18:
            sheer = 16 + int(round((0.18 - t) * -6))
        keel = 33 - int(round(14 * max(0, 0.22 - t) ** 1.6 * 9))             # rocker up into the stem
        keel = max(keel, sheer + 3)
        for y in range(sheer, keel):
            u = (y - sheer) / max(1, keel - sheer)
            k = 4 if u < 0.1 else 3 if u < 0.42 else 2 if u < 0.78 else 1
            c.set(x, y, WOOD[k])
        for y in range(sheer + 6, keel - 1, 4):                              # clinker strakes
            c.set(x, y, WOOD[1] if y < 28 else WOOD[0])
        c.set(x, sheer, X_OUT); c.set(x, sheer + 1, XIRON); c.set(x, sheer + 2, SAIL[1])   # black wale, white strake
        if (x - bow) % 9 == 4 and t > 0.1:
            c.set(x, sheer + 1, SAIL[0])                                     # thole pins
        c.set(x, keel, X_OUT)
    c.vline(stern, 16, 18, X_OUT); c.vline(stern - 1, 17, 16, WOOD[1])       # transom edge
    c.rect(stern - 3, 26, 4, 7, WOOD[1]); c.vline(stern + 1, 24, 10, X_OUT)  # rudder
    c.line(bow, 21, bow - 3, 15, X_OUT); c.line(bow + 1, 21, bow - 2, 15, WOOD[3])   # stem post
    c.set(bow - 3, 14, X_OUT)
    for x in (46, 62, 78):                                                  # chocks: hull sits on the cradle
        c.rect(x, 33, 3, 4, WOOD[2]); c.vline(x, 33, 4, WOOD[3]); c.vline(x + 3, 33, 4, X_OUT)
    c.set(56, 24, AGOLD[0] if False else SAIL[1])
    for k in range(5):                                                      # name/number board
        c.set(68 + k * 2, 22, NAMEW)
    # ---- the lamps, heaped above the gunwale (palette 7 tiles) ----
    # art r4: a few big lanterns with clear silhouettes (domed cap, bail ring,
    # glowing amber panes between dark iron bars), not a stack of gold blocks.
    # The gaps between them are the shadowed boat interior, not black.
    for x in range(bow + 4, stern - 3):
        t = (x - bow - 4) / (stern - bow - 7)
        top = int(round(15 - 4 * math.sin(math.pi * t) ** 0.6))
        for y in range(top, 16):
            c.set(x, y, DLAMP[0] if y > top else IRON[1])

    def lantern(lx, ly, w=8, h=10, lit=False, dead=False, tipped=False):
        glass = [AGOLD[1], PAPER[0]] if lit else [DLAMP[0], DLAMP[1]] if dead else [AMBER, AGOLD[1]]
        if tipped:                                  # lying on its side: cap to the left, base to the right
            for y in range(ly, ly + w - 2):
                for x in range(lx + 2, lx + h - 1):
                    c.set(x, y, glass[0] if (x - lx) % 3 else IRON[0])
            for y in range(ly, ly + w - 2):
                c.set(lx + 1, y, IRON[1]); c.set(lx + h - 1, y, IRON[0])
            c.set(lx + 3, ly + 1, glass[1]); c.set(lx + 4, ly + 1, glass[1])
            c.vline(lx, ly + 1, w - 4, AGOLD[0])          # the cap, now pointing sideways
            return
        cx = lx + w // 2
        # bail ring and domed cap
        c.set(cx - 1, ly, AGOLD[0]); c.set(cx, ly, AGOLD[0]); c.set(cx - 2, ly + 1, AGOLD[0]); c.set(cx + 1, ly + 1, AGOLD[0])
        for k, half in enumerate((1, 2, 3)):
            c.hline(cx - half, ly + 2 + k, 2 * half, IRON[1] if k < 2 else IRON[0])
        c.set(cx - 1, ly + 2, IRON[2])                # a highlight on the dome
        # glass body: amber panes between iron bars, a white glint, a darker side
        gy0, gy1 = ly + 5, ly + h - 1
        for y in range(gy0, gy1):
            for x in range(lx, lx + w):
                if x in (lx, lx + w - 1):
                    v = IRON[0]
                elif (x - lx) % 3 == 0:
                    v = IRON[1]
                else:
                    v = glass[0] if x < lx + w - 3 else (AGOLD[0] if not dead else DLAMP[0])
                c.set(x, y, v)
        c.set(lx + 1, gy0, glass[1]); c.set(lx + 1, gy0 + 1, glass[1])
        c.hline(lx, gy1, w, IRON[0]); c.hline(lx + 1, gy1 - 1 + 1, w - 2, IRON[1])   # foot
    # back row, then front row (overlapping), two lying on their sides
    lantern(43, 2, dead=True)
    lantern(66, 1)
    lantern(77, 4, w=7, h=9, dead=True)
    lantern(54, 0, w=9, h=11, lit=True)              # the one still lit
    lantern(38, 7, w=7, h=9)
    lantern(48, 6)
    lantern(71, 6, w=7, h=9)
    lantern(58, 9, tipped=True)
    lantern(80, 10, w=7, h=9, tipped=True)
    halo = [((53, 4), (63, 4), (58, -1)), ((52, 5), (63, 3), (56, -1)), ((53, 6), (64, 5), (60, -1))][flick]
    for (hx, hy) in halo:
        if hy >= 0 and c.get(hx, hy) in (0, DLAMP[0], IRON[1]):
            c.set(hx, hy, AGOLD[1])
    if flick == 1:
        c.set(57, 6, PAPER[0])                       # the flame flares
    # ---- pennant on a staff at the stern ----
    c.vline(89, 2, 16, WOOD[1]); c.set(89, 1, WOOD[4])
    wave = [(0, 1, 1, 0, 0), (0, 0, 1, 1, 0), (1, 0, 0, 1, 1)][flag]
    for k in range(5):
        y = 3 + wave[k] + k // 3
        c.set(90 + k, y, RED[1])
        if k < 4:
            c.set(90 + k, y + 1, RED[0])
    # ---- the rope team: tow rope from the runner noses to two marines ----
    lean_far, lean_near = (2, 1) if haul else (1, 2)
    near = marine_frame(1 - haul, lean_near)
    farm = marine_frame(haul, lean_far)

    def ropey(x):                                  # rope height: fixed at the runner nose (x 28)
        sag = math.sin(min(1.0, max(0.0, (x - 1) / 27)) * math.pi) * (1.5 if haul else 0.5)
        return int(round(29 + (x - 1) * 6 / 27 + sag))

    def arms(mx, my, lean):                        # both hands on the rope, in front of the chest
        sx, sy = mx + 7 - lean, my + 13
        hx = mx + 2 - lean
        c.line(sx, sy, hx, ropey(hx) - 1, SLATE[0])
        c.line(sx, sy + 1, hx + 1, ropey(hx + 1), SLATE[1])
        c.set(hx - 1, ropey(hx - 1) - 1, BRICK[3]); c.set(hx, ropey(hx) - 1, BRICK[3])
    fx, fy = 2 - (1 if haul else 0), 12
    nx, ny = 15 - (0 if haul else 1), 17
    c.blit(farm, fx, fy)
    for x in range(1, 29):
        c.set(x, ropey(x), TAR[3]); c.set(x, ropey(x) + 1, TAR[1])
    arms(fx, fy, lean_far)
    c.blit(near, nx, ny)
    arms(nx, ny, lean_near)
    c.line(28, 35, 32, 32, TAR[2])                                          # bridle to the far runner
    c.outline(X_OUT)
    K.drop_shadow(c, None, X_OUT)
    return legalise(c)


def ruts_ground(M):
    """The launch's drag furrow, baked into the ground (BG2, so it stays put
    while the launch slides away on BG1): down from the slipway's timber ways,
    curving east to the runners. 6x3 cells for (9, 27), on the port's 32-px
    mud laid unflipped there (ch2.py gallow forces it). Cells (4, 2) and
    (5, 2) are straight grooves: the scene copies them under the launch's
    runners once it has gone (copytile)."""
    W, Hh = 96, 48
    c = Canvas(W, Hh)
    for y in range(Hh):
        for x in range(W):
            c.set(x, y, M.px[(16 + y) % 32][(16 + x) % 32])
    r = random.Random(11)

    def groove(px, py):                            # lit upper lip, dark wall, floor, dark lower edge
        x, y = int(round(px)), int(round(py))
        c.set(x, y - 2, MUD[3]); c.set(x, y - 1, MUD[0]); c.set(x, y, MUD[0]); c.set(x, y + 1, WETM)
        c.set(x, y + 2, G_OUT if K.bayer(x, y) < 0.5 else WETM)
        if K.bayer(x, y) < 0.5:
            c.set(x, y - 3, MUD[3])
        if r.random() < 0.05:
            c.set(x, y - 3, MUD[2]); c.set(x + 1, y - 4, MUD[3])
    P = [(31, 2), (31, 30), (44, 38), (64, 38)]
    n = 160
    for i in range(n + 1):
        t = i / n
        bx = sum(p[0] * k for p, k in zip(P, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)))
        by = sum(p[1] * k for p, k in zip(P, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)))
        dx = 3 * ((1 - t) ** 2 * (P[1][0] - P[0][0]) + 2 * t * (1 - t) * (P[2][0] - P[1][0]) + t * t * (P[3][0] - P[2][0]))
        dy = 3 * ((1 - t) ** 2 * (P[1][1] - P[0][1]) + 2 * t * (1 - t) * (P[2][1] - P[1][1]) + t * t * (P[3][1] - P[2][1]))
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        g = 9.5 - 6.5 * t
        groove(bx - nx * g, by - ny * g); groove(bx + nx * g, by + ny * g)
    for x in range(64, W):
        groove(x, 35); groove(x, 41)
    return legalise(c)


def hulk():
    """A fishing smack capsized and left keel-up in the mud, heeled over
    (the keel climbs to the east), planks sprung to show the ribs, copper and
    weed along her buried rail. 5x2, palette 5."""
    W, Hh = 80, 32
    c = Canvas(W, Hh)
    r = random.Random(5)
    for x in range(3, 77):
        t = (x - 40) / 37
        keel = 5 + 3 * t + 15 * t ** 2                   # a keel-up dome, heeled: the keel climbs west
        if x > 68:
            keel += (x - 68) * 1.2                       # the stem sweeps down into the mud
        bot = 27 + 1.5 * math.sin(x * 0.3)
        for y in range(int(keel), int(bot)):
            u = (y - keel) / max(1, bot - keel)
            k = 4 if u < 0.12 else 3 if u < 0.45 else 2 if u < 0.8 else 1
            v = WOOD[k]
            if int(y - keel) % 4 == 3:
                v = WOOD[1] if u < 0.7 else WOOD[0]        # strakes follow the keel
            if u > 0.82:
                v = COPPER[0] if (x + y) % 3 else COPPER[1]  # sheathing and weed at the rail
            c.set(x, y, v)
        c.set(x, int(keel), X_OUT); c.set(x, int(keel) - 1, WOOD[3] if x % 9 else X_OUT)   # the keel
    for (hx, hy, hw) in ((24, 14, 9), (48, 12, 6)):          # sprung planks: ribs in the dark
        for x in range(hx, hx + hw):
            for y in range(hy, hy + 4):
                c.set(x, y, X_OUT if (x - hx) % 3 else WOOD[2])
    c.line(6, 12, 1, 25, WOOD[2]); c.line(7, 12, 2, 25, X_OUT)        # what's left of the rudder
    for _ in range(9):
        x, y = r.randrange(10, 70), r.randrange(20, 26)
        if c.get(x, y):
            c.set(x, y, SAIL[0])                                         # barnacles
    c.outline(X_OUT)
    K.drop_shadow(c, None, X_OUT)
    return c, ['#####', '#####']


def puddle_frames():
    """A shallow puddle left in a hollow of the mud (2x1): grey sky in it,
    a dark wet rim, and a glint that slides across (3 frames)."""
    out = []
    for f in range(3):
        c = Canvas(32, 16)
        for y in range(16):
            for x in range(32):
                e = ((x - 15.5) / 15.0) ** 2 + ((y - 8.0) / 6.2) ** 2 + 0.12 * math.sin(x * 0.7)
                if e < 1.0:
                    c.set(x, y, (MUD[3] if y > 8 else WETM) if e > 0.66 else MORTAR if y > 9 else FLAG[0])
        for (gx, gy, n) in ((6, 6, 7), (10, 9, 4)):          # sky streaks, sliding
            for k in range(n):
                x = gx + f * 5 + k
                if c.get(x, gy) not in (0, WETM):
                    c.set(x, gy, FLAG[3] if k in (1, 2) else FLAG[2])
        out.append(c)
    return out


def slipway():
    """A stone slipway cut down through the quay wall onto the mud (4x4: quay
    row, the two face rows, a mud row). It breaks the straight wall: a 1:3
    lit return on the west side, a concave curved wing on the east, setts in
    courses, two timber ways down the middle, weed and wet at the foot.
    An overlay (BG1) on the auto-tiled quay, its faces and the mud: the
    top three rows sit on 'quay', the bottom row on 'mud'."""
    W, Hh = 64, 64
    c = Canvas(W, Hh)
    def edges(y):                                  # ramp opening at row y: west 1:3 line, east concave arc
        t = (y - 5) / 55
        wx = 19 - 9 * t
        ex = 44 + 13 * t ** 2.2
        return wx, ex
    for y in range(5, Hh):
        wx, ex = edges(y)
        for x in range(int(wx), int(ex) + 1):
            t = (y - 5) / 55
            course = int((y - 5) ** 0.92) // 4
            v = GR[3] if course % 2 else GR[4]
            if (x + (course % 2) * 3) % 7 == 0 or ((y - 5) ** 0.92) % 4 < 0.9:
                v = GR[1]                                                 # sett joints
            if y > 40 and (x * 3 + y) % 5 == 0:
                v = STAIN[0]                                              # weed and wet low down
            if y > 52:
                v = STAIN[1] if (x + y) % 3 else STAIN[0]
            c.set(x, y, v)
        c.set(int(wx), y, GR[5]); c.set(int(wx) - 1, y, S_OUT)          # the lit return
        c.set(int(ex), y, GR[1]); c.set(int(ex) + 1, y, S_OUT)          # the shaded curved wing
        if y < 48:
            c.set(int(ex) + 2, y, STAIN[0])                              # its shadow on the face
    for y in range(5, 8):                                                 # rounded head of the slip
        wx, ex = edges(y)
        for x in range(int(wx), int(ex) + 1):
            if y == 5 or (y == 6 and (x < wx + 2 or x > ex - 2)):
                c.set(x, y, S_OUT)
    for k, (x0, x1) in enumerate(((26, 22), (37, 41))):                  # timber ways, splaying down the slope
        for y in range(8, Hh - 2):
            t = (y - 8) / (Hh - 10)
            x = int(round(x0 + (x1 - x0) * t))
            c.set(x, y, RING[2]); c.set(x + 1, y, RING[1]); c.set(x + 2, y, S_OUT)
    for (bx, by) in ((14, 12), (50, 12)):                                 # bollards at the head
        c.ellipse(bx, by, 2.5, 2, IRON[0] if False else GR[1]); c.set(bx - 1, by - 1, GR[5])
    return legalise(c)


def chain_mud():
    """A mooring chain fallen from a quay ring, lying in a slack curve on
    the mud (one cell, palette 2 iron-rust on palette 1 mud)."""
    c = Canvas(16, 16)
    for k in range(9):
        x = 8 + int(round(3 * math.sin(k * 0.55)))
        y = k * 2
        c.set(x, y, RING[1]); c.set(x + 1, y, RING[0]); c.set(x, y + 1, S_OUT)
    for k in range(5):
        c.set(9 + k, 14 + (k % 2), RING[1])
    return c


def notice_board():
    """The Admiralty notice board: navy-painted frame, gold crest, posted bills
    (one new and crisp with a red seal). 2x2, read from below."""
    c = Canvas(32, 32)
    c.vline(4, 14, 18, IRON[0]); c.vline(27, 14, 18, IRON[0])
    c.rect(1, 2, 30, 20, NAVY[0]); c.rect(2, 3, 28, 18, NAVY[1])
    c.hline(1, 2, 30, NAVY[2])
    c.rect(13, 0, 6, 4, AGOLD[0]); c.set(15, 1, AGOLD[1]); c.set(16, 1, AGOLD[1])
    for (x, y, w, h, col) in ((4, 6, 7, 9, PAPER[1]), (12, 5, 8, 11, PAPER[0]), (21, 7, 7, 8, PAPER[1])):
        c.rect(x, y, w, h, col)
        for yy in range(y + 2, y + h - 1, 2):
            c.hline(x + 1, yy, w - 2, IRON[1])
    c.ellipse(16, 13, 1.5, 1.5, SEAL)
    c.outline(A_OUT)
    K.drop_shadow(c, None, A_OUT)
    return c


def stall(kind):
    """Market stall 2x2: striped awning on poles, goods on the counter."""
    c = Canvas(32, 32)
    style = {'fish': 'teal', 'fruit': 'red', 'rope': 'yellow'}[kind]
    c.vline(2, 6, 24, BASKET[1]); c.vline(29, 6, 24, BASKET[1])
    awning(c, 0, 2, 32, style)
    c.rect(1, 9, 30, 4, AWR[0] if style != 'red' else AWT[0])
    c.rect(2, 18, 28, 10, CRATE); c.hline(2, 18, 28, BASKET[1]); c.hline(2, 27, 28, M_OUT)
    for x in range(4, 28, 6):
        c.vline(x, 19, 8, BASKET[0])
    if kind == 'fish':
        for k in range(6):
            x = 4 + k * 4
            c.hline(x, 15 + k % 2, 4, FISH[1]); c.set(x, 15 + k % 2, FISH[0]); c.set(x + 3, 15 + k % 2, FISH[0])
            c.hline(x, 17 - k % 2, 3, FISH[0])
    elif kind == 'fruit':
        for k in range(5):
            c.ellipse(6 + k * 5, 16, 2.3, 2, ORANGE if k % 2 else GREENS)
            c.set(5 + k * 5, 15, CREAM)
    else:
        for k in range(3):
            c.ellipse(8 + k * 8, 15, 3.5, 2.5, BASKET[1]); c.ellipse(8 + k * 8, 15, 1.5, 1, BASKET[0])
    c.outline(M_OUT)
    return c


def build_port(outdir=None):
    ts = Tileset('port')
    for i, pal in enumerate(PALS, 1):
        ts.palette(i, pal)

    # ---- ground ----
    q = flags_tex(1)
    M = mud32_tex(2)
    mud = M.sub(0, 0, 16, 16)
    # 2x2-cell blocks in four flips (free tiles): 'mud' is block 0's top-left,
    # the rest 'mud<flip><qx><qy>'; maps lay them with ch2.mud_pattern last
    for v, mv in enumerate((M, M.flip_h(), M.flip_v(), M.flip_h().flip_v())):
        for qy in range(2):
            for qx in range(2):
                ts.add('mud' if (v, qx, qy) == (0, 0, 0) else f'mud{v}{qx}{qy}', mv.sub(qx * 16, qy * 16, 16, 16))
    MUD_NAMES = ['mud_b'] + [f'mud{v}{qx}{qy}' for v in range(4) for qx in range(2) for qy in range(2)
                             if (v, qx, qy) != (0, 0, 0)]
    ts.add('mud_b', M.sub(16, 16, 16, 16))
    ts.add_terrain('quay', terrain_quadrants(q, mud, edge_col=G_OUT, edge2_col=FLAG[3], depth=2, radius=3))
    ts.add('quay_b', flags_tex(5, worn=0.6))
    ts.add('quay_c', flags_tex(11, worn=0.3))
    ts.canon = {'quay_b': 'quay', 'quay_c': 'quay', **{n: 'mud' for n in MUD_NAMES}}
    for sfx, le, re_ in (('', 0, 0), ('_l', 1, 0), ('_r', 0, 1), ('_lr', 1, 1)):
        ts.add('quay_face2' + sfx, quay_face(le, re_, 0, 3), attr=SOLID)
        ts.add('quay_face' + sfx, quay_face(le, re_, 1, 3), attr=SOLID)
    ts.add_terrain('cobble', K.soft_quadrants(cobble_tex(3), q, depth=1, radius=3, soft=1.5, seed=2))
    # shadows on the mud under a quay face, and on paving under a building's east side
    msh = mud.copy()
    for y in range(16):
        for x in range(16):
            if y < 4 or K.bayer(x, y) > (y - 4) / 6:
                msh.px[y][x] = WETM if msh.px[y][x] != MUD[0] else G_OUT
    ts.add('mud_sh', msh)
    ts.shadows = {n: 'mud_sh' for n in ['mud'] + MUD_NAMES}
    qsh = q.copy()
    for y in range(16):
        for x in range(6):
            if x < 3 or K.bayer(x, y) > (x - 3) / 3:
                v = qsh.px[y][x]
                qsh.px[y][x] = FLAG[0] if v != MORTAR else G_OUT
    ts.add('quay_sh', qsh)
    ts.canon['quay_sh'] = 'quay'

    # the shadow a building drops on the ground below it (light from the upper left: the band under the
    # wall, a checker step, then ground), for the street and the square (early-art r2: houses floated)
    def top_shadow(base, dark, keep):
        c = base.copy()
        for y in range(16):
            for x in range(16):
                if y < 4 or (y < 6 and (x + y) & 1):
                    v = c.px[y][x]
                    c.px[y][x] = dark if v not in keep else G_OUT
        return c
    ts.add('quay_sht', top_shadow(q, FLAG[0], (MORTAR,)))
    ts.canon['quay_sht'] = 'quay'
    ts.add('cobble_sht', top_shadow(cobble_tex(3), FLAG[0], (MORTAR,)))
    # steps down the quay face to the mud (two cells: top, foot)
    st = Canvas(16, 32, GR[2])
    for k in range(8):
        y = 1 + k * 4
        st.rect(2, y, 12, 3, GR[4] if k % 2 == 0 else GR[3])
        st.hline(2, y, 12, GR[5]); st.hline(2, y + 3, 12, GR[1])
    st.vline(1, 0, 32, S_OUT); st.vline(14, 0, 32, S_OUT)
    for y in range(20, 30):
        for x in range(2, 14):
            if st.get(x, y) in (GR[3], GR[1]):
                st.set(x, y, STAIN[0])
    ts.add('steps2', st.sub(0, 0, 16, 16))
    ts.add('steps', st.sub(0, 16, 16, 16))
    # an iron ladder down the face (decor, solid)
    for part, nm in ((0, 'ladder2'), (1, 'ladder')):
        f = quay_face(0, 0, part, 7)
        f.vline(5, 0, 16, RING[0]); f.vline(10, 0, 16, RING[0])
        for y in range(1 if part else 5, 16, 3):
            f.hline(5, y, 6, RING[1])
        ts.add(nm, f, attr=SOLID)
    # a mooring ring set in the face
    f = quay_face(0, 0, 1, 9)
    f.ellipse(8, 5, 3, 3, RING[1], fill=False); f.set(8, 2, RING[0]); f.set(8, 1, RING[2])
    ts.add('ring_face', f, attr=SOLID)
    # drawn variants of the plain face, picked per column by mapc (art r4: the
    # tide stain and barnacles no longer repeat every 16 px)
    for k, seed in ((1, 13), (2, 21)):
        ts.add(f'quay_face2@{k}', quay_face(0, 0, 0, seed), attr=SOLID)
        ts.add(f'quay_face@{k}', quay_face(0, 0, 1, seed), attr=SOLID)
    ts.add('chain_mud', mud, upper=chain_mud(), attr=0, upper_pri=False, base='mud')
    ts.add_picture('slipway', slipway(), attrs=['####'] * 4, base='quay')
    for cx in range(4):
        ts.bases[f'slipway_{cx}_3'] = 'mud'

    # ---- props (overlays on the paving) ----
    def prop(nm, draw, attr=SOLID, out=M_OUT, shadow=True, base='quay', ground=None):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(out)
        if shadow:
            K.drop_shadow(cv, None, out)
        ts.add(nm, ground or q, upper=cv, attr=attr, upper_pri=False, base=base)

    def crate(cv):
        cv.rect(2, 4, 12, 11, CRATE); cv.rect(2, 4, 12, 3, BASKET[1]); cv.vline(2, 4, 11, BASKET[1])
        cv.line(3, 7, 12, 14, BASKET[0]); cv.vline(13, 4, 11, M_OUT)
        cv.hline(5, 10, 6, CREAM)                    # a stencilled mark
    prop('crate', crate)

    def crates(cv):                                  # a stack of two
        cv.rect(1, 7, 9, 8, CRATE); cv.rect(1, 7, 9, 2, BASKET[1]); cv.line(2, 9, 8, 14, BASKET[0])
        cv.rect(6, 2, 9, 8, CRATE); cv.rect(6, 2, 9, 2, BASKET[1]); cv.line(7, 4, 13, 9, BASKET[0])
    prop('crates', crates)

    def barrel(cv):
        cv.ellipse(8, 9, 5, 5.5, BASKET[0]); cv.vline(5, 5, 9, BASKET[1]); cv.vline(10, 5, 9, CRATE)
        cv.hline(4, 6, 9, M_OUT); cv.hline(4, 12, 9, M_OUT); cv.ellipse(8, 4.5, 4, 1.4, BASKET[1])
    prop('barrel', barrel)

    def coil(cv):                                    # a coil of hawser
        for rr in (5.5, 4, 2.5):
            cv.ellipse(8, 9, rr, rr * 0.7, BASKET[1] if rr != 4 else BASKET[0], fill=False)
        cv.set(13, 6, BASKET[1]); cv.set(14, 5, BASKET[1])
    prop('coil', coil, attr=0)

    def bollard(cv):
        cv.rect(5, 6, 6, 9, IRON[1]); cv.vline(5, 6, 9, IRON[2]); cv.ellipse(8, 5, 4, 2, IRON[2])
        cv.ellipse(8, 5, 2, 1, IRON[0])
    prop('bollard', bollard, out=A_OUT)

    def nets(cv):                                    # a heap of drying net with floats
        for y in range(6, 15):
            for x in range(1, 15):
                if (x + y) % 2 == 0 and abs(x - 8) < 7 - (14 - y) * 0.4:
                    cv.set(x, y, GREENS if (x * 3 + y) % 7 else BASKET[0])
        for (x, y) in ((4, 9), (9, 7), (12, 11)):
            cv.set(x, y, ORANGE); cv.set(x + 1, y, AWR[1])
    prop('nets', nets, attr=0, shadow=False)

    def fishbox(cv):
        cv.rect(2, 7, 12, 7, CRATE); cv.hline(2, 7, 12, BASKET[1])
        for k in range(4):
            cv.hline(3 + k * 3, 8 + k % 2, 3, FISH[1]); cv.set(3 + k * 3, 9 - k % 2, FISH[0])
    prop('fishbox', fishbox)

    def bench(cv):
        cv.rect(1, 7, 14, 3, BASKET[1]); cv.hline(1, 7, 14, BASKET[1]); cv.hline(1, 9, 14, CRATE)
        cv.vline(2, 10, 4, CRATE); cv.vline(13, 10, 4, CRATE)
    prop('bench', bench)

    def cannon(cv):                                  # an old harbour gun, now a bollard
        cv.rect(2, 7, 11, 5, IRON[1]); cv.hline(2, 7, 11, IRON[2]); cv.ellipse(13, 9, 2, 2.5, IRON[0])
        cv.ellipse(4, 12, 2.5, 2.5, NAVY[0]); cv.ellipse(10, 12, 2.5, 2.5, NAVY[0])
    prop('cannon', cannon, out=A_OUT)

    def planter(cv):                                 # a tub of sea-thrift by a door
        cv.rect(3, 8, 10, 7, POT_C); cv.hline(3, 8, 10, AWR[1])
        for (x, y) in ((4, 6), (7, 4), (10, 6), (6, 6), (9, 5)):
            cv.set(x, y, GREENS); cv.set(x, y - 1, AWR[1] if x % 2 else CREAM)
    prop('planter', planter)

    # mud props, in the dry harbour basin
    def anchor(cv):
        cv.vline(7, 2, 10, IRON[1]); cv.vline(8, 2, 10, IRON[0]); cv.ellipse(7.5, 2, 2, 1.5, IRON[2])
        cv.hline(4, 4, 8, IRON[1])
        for k in range(5):
            cv.set(3 + k, 12 + k // 3, IRON[1]); cv.set(12 - k, 12 + k // 3, IRON[0])
    prop('anchor', anchor, out=A_OUT, base='mud', ground=mud)

    def wreckage(cv):                                # spars and a broken oar
        cv.line(1, 12, 14, 6, BASKET[0]); cv.line(1, 13, 14, 7, CRATE)
        cv.line(4, 3, 10, 14, BASKET[1]); cv.rect(9, 12, 3, 3, BASKET[1])
    prop('wreckage', wreckage, attr=0, base='mud', ground=mud)

    def wrack(seed):                                 # the old tideline: dried weed, shells, a crab shell
        def draw(cv):
            r = random.Random(seed)
            for x in range(16):
                y = 8 + int(round(2.5 * math.sin((x + seed * 5) * 0.4)))
                for k in range(r.randint(1, 3)):
                    cv.set(x, y + k - 1, MOSS[0] if (x + k) % 3 else MOSS[1])
                if r.random() < 0.18:
                    cv.set(x, y - 2, FLAG[3]); cv.set(x, y - 1, FLAG[2])       # a shell
            if seed == 3:
                cv.ellipse(10, 11, 2, 1.5, BRICK_C); cv.set(9, 10, FLAG[3])    # an empty crab shell
        return draw
    for k in range(3):
        prop(f'wrack{k + 1}', wrack(k + 1), attr=0, out=WETM, base='mud', ground=mud, shadow=False)

    def lobsterpot(cv):
        cv.ellipse(8, 10, 6, 4, BASKET[0]); cv.ellipse(8, 9, 5, 3, CRATE)
        for x in range(3, 14, 2):
            cv.vline(x, 7, 5, BASKET[1])
    prop('lobsterpot', lobsterpot, base='mud', ground=mud)

    # ---- pictures ----
    def lamp():
        c = Canvas(16, 32)
        c.vline(7, 10, 21, IRON[0]); c.vline(8, 10, 21, IRON[1]); c.rect(5, 29, 6, 3, IRON[0])
        c.rect(4, 2, 8, 8, A_OUT); c.rect(5, 3, 6, 6, DLAMP[0]); c.vline(6, 4, 4, DLAMP[1])
        c.hline(3, 1, 10, IRON[1]); c.set(7, 0, IRON[2]); c.set(8, 0, IRON[2])
        c.outline(A_OUT)
        return c
    ts.add_picture('lamp', lamp(), attrs=['.', '#'], pri=['1', '0'], base='quay')
    ts.add_picture('notice', notice_board(), attrs=['##', '##'], base='quay')
    for kind in ('fish', 'fruit', 'rope'):
        ts.add_picture('stall_' + kind, stall(kind), attrs=['##', 'cc'], pri=['10', '00'] if False else None,
                       base='quay')

    def crane():
        c = Canvas(32, 48)
        c.rect(10, 20, 12, 26, CRATE); c.vline(10, 20, 26, BASKET[1]); c.vline(21, 20, 26, BASKET[0])
        for y in range(22, 44, 6):
            c.line(11, y, 20, y + 5, BASKET[0])
        c.rect(8, 44, 16, 4, M_OUT)
        c.line(14, 20, 30, 2, BASKET[1]); c.line(15, 21, 31, 3, CRATE)
        c.vline(30, 3, 20, ROPE_C); c.rect(28, 22, 5, 3, FISH[0])
        c.ellipse(16, 30, 3, 3, FISH[0]); c.ellipse(16, 30, 1, 1, M_OUT)
        c.outline(M_OUT)
        K.drop_shadow(c, None, M_OUT)
        return c
    ts.add_picture('crane', crane(), attrs=['..', '##', '##'], pri=['11', '00', '00'], base='quay')

    for nm, w, seed in (('wh_a', 6, 3), ('wh_b', 5, 8)):
        c, att = warehouse(w, seed)
        ts.add_picture(nm, c, attrs=att, base='quay')
    c, att = white_house(5, 4, 1, 4)
    signboard(c, 40, 34, 'lantern')
    ts.add_picture('h_inn', c, attrs=att, base='quay')
    c, att = white_house(4, 3, 2, 6, shop='teal')
    signboard(c, 6, 18, 'anchor')
    ts.add_picture('h_shop', c, attrs=att, base='quay')
    c, att = white_house(3, 3, 1, 12)
    ts.add_picture('h_a', c, attrs=att, base='quay')
    c, att = white_house(4, 4, 1, 15)
    ts.add_picture('h_b', c, attrs=att, base='quay')
    c, att = harbour_tower()
    ts.add_picture('tower', c, attrs=att, base='quay')
    c, att = brig()
    ts.add_picture('brig', c, attrs=att, base='mud')
    c, att = gristle()
    ts.add_picture('gristle', c, attrs=att, base='mud')
    # the Admiralty launch and its rope team: three animations (rope team,
    # the one lamp still lit, the pennant) over a static picture
    # drawn bow-left, used mirrored: bow east, the rope team out ahead, so it
    # can be hauled off east (script op `slide`); the furrow behind it comes
    # down from the slipway
    def ls(h, f, g):
        return launch_scene(h, f, g).flip_h()
    frames = [ls(h, f, g) for (h, f, g) in ((0, 0, 0), (1, 1, 1), (0, 2, 2))]
    ts.add_picture('launch', blank_cells(frames[0], [(0, 0), (2, 0)] + [(cx, cy) for cy in range(3) for cx in range(4, 6)]),
                   attrs=['####..', '######', '######'], base='mud')
    anim_cells(ts, 'launch', [frames[0], ls(1, 0, 0)], 18,
               [(cx, cy) for cy in range(3) for cx in range(4, 6)])
    anim_cells(ts, 'launch', frames[:2], 7, [(2, 0)])
    anim_cells(ts, 'launch', [ls(0, 0, g) for g in (0, 2)], 11, [(0, 0)])
    ts.add_picture('ruts', Canvas(96, 48), attrs=['......'] * 3, ground=ruts_ground(M))
    c, att = hulk()
    ts.add_picture('hulk', c, attrs=att, base='mud')
    pf = puddle_frames()
    ts.add_picture('puddle', blank_cells(pf[0], [(0, 0), (1, 0)]), attrs=['..'], base='mud')
    anim_cells(ts, 'puddle', pf[::2], 14, [(0, 0), (1, 0)], attr=0)

    if outdir:
        ts.build(outdir)
    return ts


POT_C, ROPE_C = BASKET[0], BASKET[1]
BRICK_C = MUD[3]


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    t = build_port(os.path.join(root, 'build', 'gfx'))
    t.preview(os.path.join(root, 'build', 'ts_port.png'), scale=3)
    print('tiles', len(t.chr) // 32)
