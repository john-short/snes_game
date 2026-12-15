"""Village tileset (Brindle): coastal grass, worn paths and cobbles, a raised
headland with two-tile cliff faces, forest masses and standalone trees, three
house kits drawn as whole pictures, the drained harbour as wet sand with tide
pools, an animated sea with rolling foam, the lighthouse and harbour props.

Key light: warm late afternoon from the upper left. Ramps shift warm/yellow in
the highlights and blue-violet in the shadows.

Palettes (BG 1-7):
  1 ground   grass, dirt, sand, flowers
  2 nature   foliage, trunks, rock (cliff faces, boulders)
  3 cottage  stone walls, slate roofs, white trim, glass
  4 timber   plaster, timber, thatch, red tile roofs
  5 sea      sea, wave + foam colours (cycled), wet sand, tide pools
  6 tower    lighthouse white/red/iron, lamp (cycled), paving
  7 harbour  boat wood, rope, nets, kelp, iron, paint
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol, value_noise  # noqa: E402
from tileset import Tileset, terrain_quadrants, template_quadrants, SOLID, WATER, DOOR, ENCOUNT, storm_night_colour  # noqa: E402
import artkit as K  # noqa: E402
import stamps as S  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


GROUND = H('#1e2a1c', '#3c6236', '#4c7838', '#5f9040', '#7aa84a', '#9cc25a',
           '#76543a', '#9c784e', '#c09a68', '#c8a872', '#dcc28c', '#f0dcae',
           '#d8584e', '#f2dc6c', '#f6f0dc')
NATURE = H('#141c18', '#1c3c2e', '#2a5832', '#3e7a36', '#5c9c3e', '#8cc050',
           '#3e2a20', '#6c4a2e', '#46445a', '#66626e', '#8a8284', '#b0a698',
           '#d6ccb6', '#a4c85a', '#c4dc78')
COTTAGE = H('#1a1820', '#58566a', '#868090', '#aea6a6', '#d4ccc0',
            '#28344e', '#3a4e70', '#566f94', '#7e98b8',
            '#4a2e1e', '#7a5232', '#a6784a', '#2a3a58', '#a4cce4', '#f0eadc')
TIMBER = H('#22161a', '#a48e7a', '#d0bea0', '#ece0c2', '#3c2618', '#6a4228',
           '#76582c', '#a4823e', '#ceaa5a', '#682428', '#983a30', '#c45e48',
           '#2a3a58', '#a4cce4', '#e2b246')
SEA = H('#13284a', '#1d477c', '#2a5f9c', '#2a5f9c', '#4c8ac4', '#2a5f9c',
        '#f4fbff', '#a6d2f0', '#4c8ac4', '#7c6a4e', '#9c8662', '#bca67a',
        '#8cc0e2', '#d4eefc', '#34402e')
TOWER = H('#141420', '#a4a8c0', '#d6d8e4', '#f6f6fa', '#782630', '#b03a40',
          '#d65a56', '#2a2c3e', '#484c64', '#787c96', '#4a4a58', '#5c5c6a',
          '#686672', '#908e98', '#bab6ba')
HARBOUR = H('#1c1410', '#4a3220', '#785434', '#a67e4c', '#caa26a', '#c6ae7a',
            '#46585a', '#86a0a0', '#2a4a2a', '#4c7a3a', '#56566a', '#8a8a98',
            '#3a68a0', '#e8e4d8', '#bcc8d2')

# ground slots
G_OUT, G_SH, G_DK, G_MD, G_LT, G_HI = (P(1, i) for i in range(1, 7))
D_DK, D_MD, D_LT = P(1, 7), P(1, 8), P(1, 9)
S_DK, S_MD, S_LT = P(1, 10), P(1, 11), P(1, 12)
FL_R, FL_Y, FL_W = P(1, 13), P(1, 14), P(1, 15)
GRASS = [G_DK, G_MD, G_LT]
# nature slots
N_OUT = P(2, 1)
LEAF = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6)]
TRUNK = [P(2, 7), P(2, 8)]
ROCK = [P(2, 9), P(2, 10), P(2, 11), P(2, 12), P(2, 13)]
HILLG = [P(2, 5), P(2, 14), P(2, 15)]
# cottage
C_OUT = P(3, 1)
STONE = [P(3, 2), P(3, 3), P(3, 4), P(3, 5)]
SLATE = [P(3, 6), P(3, 7), P(3, 8), P(3, 9)]
CWOOD = [P(3, 10), P(3, 11), P(3, 12)]
C_GLASS, C_GLASS_L, C_TRIM = P(3, 13), P(3, 14), P(3, 15)
# timber
T_OUT = P(4, 1)
PLASTER = [P(4, 2), P(4, 3), P(4, 4)]
BEAM = [P(4, 5), P(4, 6)]
THATCH = [P(4, 7), P(4, 8), P(4, 9)]
RTILE = [P(4, 10), P(4, 11), P(4, 12)]
T_GLASS, T_GLASS_L, T_GOLD = P(4, 13), P(4, 14), P(4, 15)
# sea
SE_OUT, SE_DEEP, SE_MID = P(5, 1), P(5, 2), P(5, 3)
WAVE = [P(5, 4), P(5, 5), P(5, 6)]          # cycled
FOAM = [P(5, 7), P(5, 8), P(5, 9)]          # cycled
WET = [P(5, 10), P(5, 11), P(5, 12)]
POOL_SKY, POOL_HI, SE_KELP = P(5, 13), P(5, 14), P(5, 15)
# tower
TW_OUT = P(6, 1)
WHITE = [P(6, 2), P(6, 3), P(6, 4)]
RED = [P(6, 5), P(6, 6), P(6, 7)]
IRON = [P(6, 8), P(6, 9), P(6, 10)]
LAMP = [P(6, 11), P(6, 12)]                 # cycled when lit
PAVE = [P(6, 13), P(6, 14), P(6, 15)]
# harbour
H_OUT = P(7, 1)
HWOOD = [P(7, 2), P(7, 3), P(7, 4), P(7, 5)]
ROPE = P(7, 6)
NET = [P(7, 7), P(7, 8)]
KELP = [P(7, 9), P(7, 10)]
HIRON = [P(7, 11), P(7, 12)]
PAINT_B, PAINT_W, SILVER = P(7, 13), P(7, 14), P(7, 15)


# ---------------------------------------------------------------------------
# ground textures (palette 1)
# ---------------------------------------------------------------------------
def grass_tex(seed, blades=5, lights=6, base=None):
    """Calm grass: mid tone with soft 2-shade noise, a few blades and glints."""
    r = random.Random(seed)
    c = K.tex(16, 16, [G_DK, G_MD, G_MD, G_LT], scale=8, seed=seed, contrast=0.9)
    if base:
        c = base.copy()
    for _ in range(blades):
        x, y = r.randrange(16), r.randrange(2, 16)
        c.set(x, y, G_DK)
        c.set(x, y - 1, G_DK if r.random() < 0.5 else G_MD)
    for _ in range(lights):
        x, y = r.randrange(16), r.randrange(16)
        if c.get(x, y) == G_MD:
            c.set(x, y, G_LT)
    return c


def tuft(base, seed):
    c = base.copy()
    r = random.Random(seed)
    for _ in range(2):
        x, y = r.randrange(3, 13), r.randrange(6, 14)
        for dx, h in ((-2, 2), (-1, 3), (0, 4), (1, 3), (2, 2)):
            for k in range(h):
                c.set(x + dx, y - k, G_DK if k == 0 or dx in (-2, 2) else (G_LT if k == h - 1 else G_MD))
        c.set(x, y - 4, G_HI)
    return c


def shade_tex(base):
    """Ground in shadow: one shade darker, dithered at the top fading down."""
    c = base.copy()
    m = {G_LT: G_MD, G_MD: G_DK, G_DK: G_SH, G_HI: G_LT}
    for y in range(16):
        for x in range(16):
            if y < 9 or K.cheq(x, y) > (y - 9) / 7:
                c.px[y][x] = m.get(c.px[y][x], c.px[y][x])
    return c


def dirt_tex(seed):
    c = K.tex(16, 16, [D_DK, D_MD, D_MD, D_LT], scale=4, seed=seed, contrast=0.8)
    K.speckle(c, D_DK, 5, seed + 1)
    K.speckle(c, S_LT, 3, seed + 2)
    return c


def cobble_tex(seed):
    """Warm cobbles: irregular rounded stones with dark joints, lit top-left."""
    c = Canvas(16, 16, D_DK)
    r = random.Random(seed)
    for row in range(4):
        off = 2 if row % 2 else 0
        x = -off
        while x < 16:
            w = r.choice((4, 5, 5, 6))
            y0 = row * 4
            for yy in range(y0, y0 + 4):
                for xx in range(x, x + w):
                    if 0 <= xx < 16 and yy < 16:
                        e = (xx == x + w - 1) or (yy == y0 + 3)
                        if e:
                            continue
                        top = (yy == y0) or (xx == x)
                        c.px[yy][xx % 16] = S_LT if top and r.random() < 0.8 else (S_MD if r.random() < 0.7 else D_LT)
            x += w
    return c


def sand_tex(seed):
    c = K.tex(16, 16, [S_DK, S_MD, S_MD, S_LT], scale=4, seed=seed, contrast=0.7)
    K.speckle(c, D_LT, 4, seed + 3)
    K.speckle(c, FL_W, 3, seed + 4)
    return c


def hill_tex(seed):
    """Headland turf: sunnier, yellower, wind-combed."""
    r = random.Random(seed)
    c = grass_tex(seed + 40, blades=7, lights=12)
    for _ in range(4):                      # wind-combed streaks of sunlit turf
        x, y = r.randrange(14), r.randrange(16)
        c.set(x, y, G_LT); c.set(x + 1, y, G_LT); c.set(x + 2, y, G_HI if r.random() < 0.4 else G_LT)
    return c


# ---------------------------------------------------------------------------
# sea and wet sand (palette 5): wave and foam colours are rotated in game
# ---------------------------------------------------------------------------
def sea_tex(seed):
    """Deep sea with crests assigned to 3 wave phases so the palette cycle
    makes glints travel."""
    c = Canvas(16, 16, SE_MID)
    n = value_noise(16, 16, 8, seed)
    for y in range(16):
        for x in range(16):
            if n[y][x] < 0.3:
                c.px[y][x] = SE_DEEP
            v = math.sin(x * 0.785 + y * 1.57 + n[y][x] * 2.0)
            if v > 0.88:
                c.px[y][x] = WAVE[(x // 3 + y // 2) % 3]
    return c


def wet_tex(seed, ripples=True):
    c = K.tex(16, 16, [WET[0], WET[1], WET[1], WET[2]], scale=8, seed=seed, contrast=0.6)
    if ripples:
        r = random.Random(seed)
        for k in range(2):
            y = r.randrange(2, 14)
            x0 = r.randrange(0, 6)
            for x in range(x0, x0 + r.randrange(6, 10)):
                yy = y + (1 if (x // 3) % 2 else 0)
                c.set(x, yy, WET[2])
                c.set(x, yy + 1, WET[0])
    return c


def pool_tex(seed):
    c = K.tex(16, 16, [SE_DEEP, SE_MID, SE_MID, WAVE[0]], scale=8, seed=seed, contrast=0.8)
    r = random.Random(seed)
    for _ in range(5):
        x, y = r.randrange(16), r.randrange(16)
        c.set(x, y, WAVE[r.randrange(3)])
        c.set(x + 1, y, POOL_HI)
    return c


# ---------------------------------------------------------------------------
# helpers for pictures
# ---------------------------------------------------------------------------
def shingle_roof(c, x0, y0, w, h, ramp, out, seed=0, ridge=True, rows=4):
    """Roof seen from the front at 3/4: ridge cap, shingle courses lit from the
    left, eave lip with a shadow line at the bottom."""
    r = random.Random(seed)
    dk, md, lt, hi = ramp
    c.rect(x0, y0, w, h, md)
    for yy in range(y0 + 4, y0 + h - 4, rows):
        off = (yy // rows) % 2 * 3
        for xx in range(x0, x0 + w):
            c.set(xx, yy, dk)
            if (xx - x0 + off) % 6 == 0:
                for k in range(1, rows):
                    c.set(xx, yy + k, dk if k < rows - 1 else md)
            elif r.random() < 0.12:
                c.set(xx, yy + 1, lt)
        # light falls off to the right
    for yy in range(y0, y0 + h):
        for xx in range(x0, x0 + w):
            t = (xx - x0) / max(1, w - 1)
            if c.get(xx, yy) == md and t < 0.18 and K.cheq(xx, yy) > t / 0.18:
                c.set(xx, yy, lt)
            elif c.get(xx, yy) == md and t > 0.8 and K.cheq(xx, yy) < (t - 0.8) / 0.2:
                c.set(xx, yy, dk)
    if ridge:
        c.rect(x0, y0, w, 3, lt)
        c.hline(x0, y0, w, hi)
        c.hline(x0, y0 + 3, w, dk)
    c.rect(x0, y0 + h - 3, w, 2, dk)
    c.hline(x0, y0 + h - 4, w, hi)
    c.hline(x0, y0 + h - 1, w, out)
    c.vline(x0, y0, h, out)
    c.vline(x0 + w - 1, y0, h, out)
    c.hline(x0, y0, w, out)


def thatch_roof(c, x0, y0, w, h, ramp, out, seed=0):
    """Thatch: rounded bundle, straw strokes, fat eave."""
    r = random.Random(seed)
    dk, md, lt = ramp
    for yy in range(y0, y0 + h):
        for xx in range(x0, x0 + w):
            # rounded top corners
            cx = min(xx - x0, x0 + w - 1 - xx)
            cy = yy - y0
            if cx < 4 and cy < 4 and (4 - cx) ** 2 + (4 - cy) ** 2 > 18:
                continue
            c.set(xx, yy, md)
    for _ in range(w * h // 5):
        xx, yy = x0 + r.randrange(w), y0 + r.randrange(h - 4)
        if c.get(xx, yy) == md:
            c.set(xx, yy, lt if r.random() < 0.55 else dk)
            if c.get(xx, yy + 1) == md:
                c.set(xx, yy + 1, lt if r.random() < 0.4 else md)
    # lit left, dark right
    for yy in range(y0, y0 + h):
        for xx in range(x0, x0 + w):
            t = (xx - x0) / max(1, w - 1)
            if c.get(xx, yy) == md and t > 0.75 and K.cheq(xx, yy) < (t - 0.75) / 0.25:
                c.set(xx, yy, dk)
    # ridge bundle and fat eave
    c.hline(x0 + 3, y0 + 2, w - 6, lt)
    c.rect(x0, y0 + h - 4, w, 3, md)
    for xx in range(x0, x0 + w):
        c.set(xx, y0 + h - 4, lt if xx % 3 else md)
        c.set(xx, y0 + h - 2, dk)
        c.set(xx, y0 + h - 1, dk if xx % 2 else out)
    c.outline(out)


def stone_wall_tex(c, x0, y0, w, h, ramp, out, seed=0):
    """Coursed rubble stone, lit stones with dark mortar."""
    r = random.Random(seed)
    sh, md, lt, hi = ramp
    c.rect(x0, y0, w, h, sh)
    y = y0
    while y < y0 + h:
        bh = r.choice((3, 4, 4))
        x = x0 - r.randrange(4)
        while x < x0 + w:
            bw = r.choice((4, 5, 6, 7))
            col = r.choice((md, md, lt))
            for yy in range(y, min(y0 + h, y + bh - 1)):
                for xx in range(max(x0, x), min(x0 + w, x + bw - 1)):
                    c.set(xx, yy, col)
            if x >= x0:
                c.set(x, y, hi)
            x += bw
        y += bh


def plaster_wall(c, x0, y0, w, h, beams=True, seed=0):
    r = random.Random(seed)
    c.rect(x0, y0, w, h, PLASTER[1])
    for _ in range(w * h // 14):
        c.set(x0 + r.randrange(w), y0 + r.randrange(h), PLASTER[2] if r.random() < 0.6 else PLASTER[0])
    if beams:
        c.rect(x0, y0, w, 2, BEAM[1])
        c.hline(x0, y0 + 1, w, BEAM[0])
        c.rect(x0, y0 + h - 2, w, 2, BEAM[0])
        for bx in range(x0, x0 + w, 16):
            c.rect(bx, y0, 2, h, BEAM[1])
            c.vline(bx + 1, y0, h, BEAM[0])
        c.rect(x0 + w - 2, y0, 2, h, BEAM[0])


def window(c, x, y, style, kit):
    """Window at (x, y) 10x10 with frame, sill and a sky reflection."""
    if kit == 'cottage':
        fr, glass, gl, out, sill = C_TRIM, C_GLASS, C_GLASS_L, C_OUT, STONE[3]
    else:
        fr, glass, gl, out, sill = BEAM[1], T_GLASS, T_GLASS_L, T_OUT, BEAM[0]
    c.rect(x, y, 10, 10, out)
    c.rect(x + 1, y + 1, 8, 8, fr)
    c.rect(x + 2, y + 2, 6, 6, glass)
    c.line(x + 2, y + 5, x + 5, y + 2, gl)
    c.set(x + 2, y + 2, gl)
    c.vline(x + 5, y + 2, 6, fr)
    if style == 'cross':
        c.hline(x + 2, y + 5, 6, fr)
    c.hline(x - 1, y + 10, 12, sill)
    c.hline(x - 1, y + 11, 12, out)


def flower_box(c, x, y):
    c.rect(x, y, 12, 3, BEAM[1])
    c.hline(x, y + 2, 12, T_OUT)
    for k in range(0, 12, 2):
        c.set(x + k, y - 1, RTILE[2] if k % 4 else T_GOLD)
        c.set(x + k + 1, y - 1, THATCH[1])


def door(c, x, y, kit, h=14):
    out = C_OUT if kit == 'cottage' else T_OUT
    wd = CWOOD if kit == 'cottage' else [BEAM[0], BEAM[1], THATCH[1]]
    c.rect(x, y, 10, h, out)
    c.rect(x + 1, y + 1, 8, h - 1, wd[1])
    for k in (3, 6):
        c.vline(x + 1 + k, y + 1, h - 1, wd[0])
    c.hline(x + 1, y + 1, 8, wd[2])
    c.set(x + 7, y + h // 2 + 1, T_GOLD if kit != 'cottage' else C_TRIM)


# ---------------------------------------------------------------------------
# houses: whole pictures, cells (w x (roof + wall)) with the door cell marked
# ---------------------------------------------------------------------------
def house_picture(kit, w, roof_rows, wall_rows, door_col, windows, chimney=None, seed=0,
                  extras=()):
    W, Hh = w * 16, (roof_rows + wall_rows) * 16
    c = Canvas(W, Hh)
    ry = 0
    rh = roof_rows * 16 + 2                   # eave overhangs the wall top
    wy = roof_rows * 16
    wh = wall_rows * 16
    # walls first (the eave overlaps them)
    if kit == 'cottage':
        stone_wall_tex(c, 1, wy, W - 2, wh, STONE, C_OUT, seed)
        c.vline(0, wy, wh, C_OUT); c.vline(W - 1, wy, wh, C_OUT)
        # quoins
        for yy in range(wy, wy + wh, 4):
            c.rect(1, yy, 3, 3, STONE[3]); c.rect(W - 4, yy, 3, 3, STONE[2])
        c.hline(0, Hh - 1, W, C_OUT)
    else:
        plaster_wall(c, 1, wy, W - 2, wh, beams=True, seed=seed)
        c.vline(0, wy, wh, T_OUT); c.vline(W - 1, wy, wh, T_OUT)
        # stone footing
        c.rect(1, Hh - 4, W - 2, 3, PLASTER[0])
        c.hline(1, Hh - 4, W - 2, PLASTER[2])
        c.hline(0, Hh - 1, W, T_OUT)
    out = C_OUT if kit == 'cottage' else T_OUT
    # roof
    if kit == 'cottage':
        shingle_roof(c, 0, ry, W, rh, SLATE, C_OUT, seed)
    elif kit == 'thatch':
        thatch_roof(c, 0, ry, W, rh, THATCH, T_OUT, seed)
    else:
        shingle_roof(c, 0, ry, W, rh, [RTILE[0], RTILE[1], RTILE[2], PLASTER[2]], T_OUT, seed, rows=3)
    # eave shadow on the wall
    for xx in range(1, W - 1):
        if c.get(xx, rh) not in (0,):
            c.set(xx, rh, STONE[0] if kit == 'cottage' else PLASTER[0])
    # chimney
    if chimney is not None:
        cx = chimney * 16 + 4
        if kit == 'cottage':
            c.rect(cx, 0, 8, 12, STONE[1]); c.rect(cx, 0, 8, 2, STONE[3]); c.vline(cx, 0, 12, STONE[3])
            c.rect(cx - 1, 0, 10, 1, out)
            for yy in (4, 8):
                c.hline(cx, yy, 8, STONE[0])
        else:
            c.rect(cx, 0, 8, 12, PLASTER[0]); c.rect(cx, 0, 8, 2, PLASTER[2]); c.vline(cx, 0, 12, PLASTER[2])
            for yy in (4, 8):
                c.hline(cx, yy, 8, BEAM[1])
        c.vline(cx - 1, 0, 12, out); c.vline(cx + 8, 0, 12, out); c.hline(cx - 1, 12, 10, out)
        c.rect(cx + 1, 0, 6, 1, out)
    # door and windows on the bottom wall row
    by = Hh - 16
    door(c, door_col * 16 + 3, by + 2, kit if kit == 'cottage' else 'timber')
    for (col, style) in windows:
        wyy = by + 2 if wall_rows == 1 else wy + 3
        window(c, col * 16 + 3, wyy, style, 'cottage' if kit == 'cottage' else 'timber')
        if 'flowers' in extras and kit != 'cottage':
            flower_box(c, col * 16 + 2, wyy + 12)
    if wall_rows > 1:
        for (col, style) in windows:
            window(c, col * 16 + 3, by + 2, style, 'cottage' if kit == 'cottage' else 'timber')
    if 'awning' in extras:
        ax = extras['awning'] * 16 - 6 if isinstance(extras, dict) else 0
    attrs = []
    for y in range(roof_rows + wall_rows):
        row = ''
        for x in range(w):
            row += 'D' if (y == roof_rows + wall_rows - 1 and x == door_col) else '#'
        attrs.append(row)
    return c, attrs


def awning(c, x, y, w):
    """Striped cloth awning over a shop window (timber palette)."""
    for xx in range(x, x + w):
        col = RTILE[1] if (xx - x) // 3 % 2 == 0 else PLASTER[2]
        for yy in range(y, y + 5):
            c.set(xx, yy, col)
        c.set(xx, y + 5, col if (xx - x) % 3 else 0)
    c.hline(x, y, w, RTILE[0])
    for xx in range(x, x + w, 3):
        c.set(xx, y + 6, RTILE[0])


def signboard(c, x, y, glyph):
    """Hanging sign on a bracket: glyph 'mug' (inn) or 'fish' (shop)."""
    c.hline(x, y, 10, BEAM[0])
    c.vline(x + 2, y, 3, BEAM[0]); c.vline(x + 8, y, 3, BEAM[0])
    c.rect(x, y + 3, 11, 8, BEAM[1])
    c.rect(x + 1, y + 4, 9, 6, THATCH[2])
    if glyph == 'mug':
        c.rect(x + 3, y + 5, 4, 4, T_GOLD); c.vline(x + 7, y + 6, 2, T_GOLD); c.hline(x + 3, y + 5, 4, PLASTER[2])
    else:
        c.hline(x + 2, y + 7, 6, T_GLASS); c.set(x + 8, y + 6, T_GLASS); c.set(x + 8, y + 8, T_GLASS)
        c.set(x + 3, y + 6, T_GLASS); c.set(x + 3, y + 8, T_GLASS)
    c.outline(T_OUT)


# ---------------------------------------------------------------------------
# Brindle's drained bay (early-art r1 P2): no open sea on the map, so palette 5 is the seabed's:
# dull grey-blue puddles, the foam slots become mud tones, slot 15 the crack colour
BAY = H('#1e2a30', '#3a4a58', '#4e6272', '#5a7080', '#647a8a', '#5a7080',
        '#cbb88a', '#5e4e38', '#86735a', '#7c6a4e', '#9c8662', '#bca67a',
        '#7a90a0', '#a8bcc8', '#3e3224')
MUD_PALE, DAMP_DK, DAMP_MD, CRACK = P(5, 7), P(5, 8), P(5, 9), P(5, 15)


def bay64_tex(seed=4):
    """The drained bay's ground: one 64-px tileable block (ts_seabed.mud64_tex's crack
    network) recoloured to wet sand, with damp hollows; laid in 4x4-cell blocks."""
    import ts_seabed as SB
    keep = SB.MUD, SB.CRACK
    SB.MUD, SB.CRACK = [DAMP_DK, WET[0], WET[1], WET[2], MUD_PALE], CRACK
    try:
        c = SB.mud64_tex(seed)
    finally:
        SB.MUD, SB.CRACK = keep
    # wet mud, not baked clay: cracks are soft damp seams (the heavy ones keep a dark core),
    # the lit lips dimmed, so the plates read as silt rather than desert
    for y in range(64):
        for x in range(64):
            col = c.px[y][x]
            if col == CRACK:
                heavy = c.px[y][(x + 1) % 64] == CRACK or c.px[(y + 1) % 64][x] == CRACK
                c.px[y][x] = CRACK if heavy and (x + y) % 2 else DAMP_DK
            elif col == DAMP_DK:
                c.px[y][x] = DAMP_MD
            elif col == WET[2] and (x * 3 + y) % 4 == 0:
                c.px[y][x] = WET[1]
    return c


def build_village(outdir=None, name='village'):
    """name 'village': Brindle (drained bay, no sea). 'headland': the prologue's storm night
    (the open sea, the night baked into the palettes, map flag storm)."""
    head = name == 'headland'
    ts = Tileset(name)
    if head:
        ts.night = storm_night_colour
    # the headland's shore is wet shingle, not pale beach sand (a bright rim read as pale blocks at night)
    ground = GROUND[:10] + [hexcol(c) for c in ('#4a443c', '#5c5448', '#706656')] + GROUND[13:] if head else GROUND
    # the headland's sea: Brindle's sea-green rather than open-ocean blue, so the storm night keeps a hue
    sea_g = H('#10302e', '#18504a', '#22685e', '#22685e', '#3c8c78', '#22685e',
              '#eefcf4', '#a2dcc4', '#3c8c78', '#7c6a4e', '#9c8662', '#bca67a',
              '#7cc4a8', '#d0f2e2', '#34402e')
    for i, pal in enumerate((ground, NATURE, COTTAGE, TIMBER, sea_g if head else BAY, TOWER, HARBOUR), 1):
        ts.palette(i, pal)
    ts.cycle(5, 4, 3, 12)       # wave glints travel (in Brindle's puddles too, dimly)
    if head:
        ts.cycle(5, 7, 3, 9)    # foam rolls in

    # ---- ground ----
    g0 = grass_tex(1)
    ts.add('void', Canvas(16, 16, G_OUT), attr=SOLID)
    ts.add('grass', g0)
    gvars = [g0]
    for i, sd in enumerate((7, 13, 21)):
        # flips of the base: same brightness (no light/dark macro checker) and free tiles
        g = [g0.flip_h(), g0.flip_v(), g0.flip_h().flip_v()][i]
        gvars.append(g)
        ts.add('grass_' + 'bcd'[i], g)
    ts.add('tuft_a', tuft(gvars[1], 3))
    ts.add('tuft_b', tuft(gvars[2], 5))
    ts.add('grass_sh', shade_tex(g0))
    # overlays standing on any grass variant use plain grass (saves metatiles)
    ts.canon = {'grass_b': 'grass', 'grass_c': 'grass', 'grass_d': 'grass', 'tuft_a': 'grass',
                'tuft_b': 'grass', 'wet_b': 'wet', 'wet_c': 'wet', 'hill_b': 'hill'}
    ts.shadows = {'grass': 'grass_sh', 'grass_b': 'grass_sh', 'grass_c': 'grass_sh', 'grass_d': 'grass_sh',
                  'tuft_a': 'grass_sh', 'tuft_b': 'grass_sh'}
    # full shade (under trees, beside walls)
    full_sh = g0.copy().replace({G_LT: G_MD, G_MD: G_DK, G_DK: G_SH})
    ts.add('grass_shf', full_sh)
    ts.add('tallgrass', tuft(tuft(gvars[3], 9), 11), attr=ENCOUNT)
    # flowers as overlays (any grass below)
    for nm, (pc, cc) in (('flowers_r', (FL_R, FL_Y)), ('flowers_y', (FL_Y, FL_W)), ('flowers_w', (FL_W, FL_Y))):
        f = Canvas(16, 16)
        r = random.Random(len(nm) * 7 + pc)
        for (x, y) in ((3, 4), (11, 3), (7, 9), (2, 12), (12, 12)):
            x += r.randrange(-1, 2); y += r.randrange(-1, 2)
            f.set(x, y + 1, G_DK); f.set(x, y + 2, G_DK)
            for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                f.set(x + dx, y + dy, pc)
            f.set(x, y, cc)
        ts.add(nm, g0, upper=f, upper_pri=False, base='grass')

    dirt = dirt_tex(4)
    ts.add_terrain('path', K.soft_quadrants(dirt, g0, depth=2, radius=7, soft=2.5, edge=D_DK, seed=1, variants=1))
    cob = cobble_tex(2)
    ts.add_terrain('cobble', K.soft_quadrants(cob, dirt, depth=1, radius=7, soft=1.5, seed=2, variants=1))   # round corners (r2)
    JOIN_NOTE = None  # noqa: F841  (path and cobble join in mapc.JOINS)
    sand = sand_tex(2)
    ts.add_terrain('sand', K.soft_quadrants(sand, g0, depth=2, radius=4, soft=3, edge=S_DK, seed=3, variants=1))
    hill = hill_tex(5)
    ts.add_terrain('hill', terrain_quadrants(hill, g0, edge_col=G_OUT, edge2_col=D_MD, depth=2, radius=4))
    ts.add('hill_b', hill_tex(9))

    # ---- cliff faces under the headland (palette 2): two cells tall ----
    def face_col(le, re_, part, seed):
        """16x16 piece of a 32-px cliff face; part 0 = top (lip), 1 = bottom."""
        full = Canvas(16, 32)
        r = random.Random(seed)
        n = value_noise(16, 32, 4, seed)
        for y in range(32):
            for x in range(16):
                t = 1.0 - y / 40 + (n[y][x] - 0.5) * 0.5
                band = (y + int(n[y][x] * 6)) % 7 == 0
                k = 3 if t > 0.78 else 2 if t > 0.5 else 1 if t > 0.25 else 0
                full.px[y][x] = ROCK[max(0, k - 1)] if band else ROCK[k]
        # vertical folds/cracks
        for _ in range(3):
            x = r.randrange(2, 14)
            y0 = r.randrange(6, 16)
            for y in range(y0, min(30, y0 + r.randrange(8, 16))):
                full.set(x, y, ROCK[0])
                full.set(x + 1, y, ROCK[3] if y % 3 else ROCK[2])
                if r.random() < 0.2:
                    x += r.choice((-1, 1))
        # grass lip overhanging the edge
        for x in range(16):
            d = 3 + (1 if (x * 5 + seed) % 7 < 2 else 0)
            for y in range(d):
                full.set(x, y, HILLG[1] if y < d - 1 else LEAF[3])
            full.set(x, 0, HILLG[2])
            full.set(x, d, N_OUT)
            if (x + seed) % 4 == 0:
                full.set(x, d + 1, LEAF[2])
        # base: dark contact
        for x in range(16):
            full.set(x, 30, ROCK[0])
            full.set(x, 31, N_OUT)
        if le:
            for y in range(32):
                for x in range(3):
                    if x < 2 - (1 if 4 < y < 28 else 0):
                        full.set(x, y, ROCK[1] if y > 3 else HILLG[1])
                full.set(2, y, N_OUT if y > 2 else LEAF[3])
        if re_:
            for y in range(32):
                for x in range(13, 16):
                    full.set(x, y, ROCK[0] if y > 3 else LEAF[3])
                full.set(13, y, N_OUT if y > 2 else LEAF[3])
        return full.sub(0, part * 16, 16, 16)

    for sfx, le, re_ in (('', 0, 0), ('_l', 1, 0), ('_r', 0, 1), ('_lr', 1, 1)):
        ts.add('hill_face2' + sfx, face_col(le, re_, 0, 3), attr=SOLID)
        ts.add('hill_face' + sfx, face_col(le, re_, 1, 3), attr=SOLID)
    # stairs cut into the face (two cells: top, bottom)
    st = Canvas(16, 32)
    for y in range(32):
        for x in range(16):
            st.px[y][x] = ROCK[1]
    for k in range(8):
        y = 2 + k * 4
        st.rect(2, y, 12, 3, ROCK[3] if k % 2 == 0 else ROCK[2])
        st.hline(2, y, 12, ROCK[4])
        st.hline(2, y + 3, 12, ROCK[0])
    st.vline(1, 0, 32, N_OUT); st.vline(14, 0, 32, N_OUT)
    st.vline(0, 0, 32, ROCK[0]); st.vline(15, 0, 32, ROCK[0])
    ts.add('steps2', st.sub(0, 0, 16, 16))
    ts.add('steps', st.sub(0, 16, 16, 16))

    # ---- forest mass (upper terrain, palette 2): canopy over the ground ----
    tpl = Canvas(48, 48)
    K.clump_mass(tpl, 1, 1, 46, 40, LEAF[:5], N_OUT, seed=4, density=1.6)
    # crop to a rounded blob: top/sides bumpy
    r = random.Random(9)
    for y in range(48):
        for x in range(48):
            inside = 3 <= x <= 44 and 3 <= y <= 40
            if not inside:
                tpl.px[y][x] = 0
    # bumpy outer rim
    for x in range(48):
        bump = int(2 + 2 * math.sin(x * 0.9) + r.random())
        for y in range(0, bump + 1):
            tpl.set(x, y + 1, 0)
    for y in range(48):
        bump = int(1.5 + 1.5 * math.sin(y * 1.1) + r.random())
        for x in range(0, bump + 1):
            tpl.set(x + 1, y, 0)
            tpl.set(46 - x, y, 0)
    # trunks under the bottom edge
    for tx in (6, 17, 29, 39):
        for y in range(38, 47):
            tpl.set(tx, y, TRUNK[1]); tpl.set(tx + 1, y, TRUNK[0])
            if tpl.get(tx + 2, y) == 0:
                tpl.set(tx + 2, y, TRUNK[0])
    tpl.outline(N_OUT)
    inner = Canvas(32, 32)
    K.clump_mass(inner, 0, 0, 32, 32, LEAF[:5], N_OUT, seed=6, density=1.6)
    for y in range(16):
        for x in range(16):
            dd = math.hypot(15.5 - x, 15.5 - y)
            if dd > 6 and x < 13 and y < 13:
                inner.px[y][x] = 0
    inner.outline(N_OUT)
    ts.add_terrain('forest', template_quadrants(tpl, inner), attr=SOLID, upper=True, pri=True, base='grass_shf')

    # ---- standalone trees and bushes (pictures over the ground) ----
    oak = Canvas(32, 48)
    K.clump_mass(oak, 3, 2, 26, 26, LEAF[1:5], N_OUT, seed=11, density=1.8, r_min=4, r_max=6.5)
    for y in range(0, 32):
        for x in range(32):
            if math.hypot((x - 15.5) / 14, (y - 15) / 14) > 1.0:
                oak.px[y][x] = 0
    oak.rect(13, 28, 6, 14, TRUNK[1]); oak.vline(17, 28, 14, TRUNK[0]); oak.vline(18, 28, 14, TRUNK[0])
    oak.hline(11, 41, 10, TRUNK[0])
    oak.outline(N_OUT)
    ts.add_picture('oak', oak, attrs=['..', '..', '##'], pri=['11', '11', '00'], base='grass')
    pine = Canvas(16, 32)
    for y in range(1, 26):
        hw = (y / 25) * 7 + 0.5
        for x in range(16):
            if abs(x - 7.5) <= hw:
                k = 3 if (x < 7.5 - hw / 3 and y % 5 != 4) else 2 if (y % 5 != 4) else 1
                if x > 7.5 + hw / 2:
                    k = 1
                pine.set(x, y, LEAF[k] if y % 5 != 0 else LEAF[0])
    pine.rect(7, 26, 2, 5, TRUNK[1])
    pine.outline(N_OUT)
    ts.add_picture('pine', pine, attrs=['.', '#'], pri=['1', '0'], base='grass')
    b = Canvas(16, 16)
    K.clump_mass(b, 2, 3, 12, 10, LEAF[1:5], N_OUT, seed=3, density=1.4, r_min=2.5, r_max=4)
    b.outline(N_OUT)
    ts.add('bush', g0, upper=b, attr=SOLID, upper_pri=False, base='grass')
    rk = Canvas(16, 16)
    K.lit_ellipse(rk, 8, 9.5, 6.5, 5, ROCK[0:5], outline=N_OUT)
    ts.add('rock', g0, upper=rk, attr=SOLID, upper_pri=False, base='grass')

    # ---- houses ----
    houses = {
        # name: (kit, w, roof, wall, door, windows, chimney, extras)
        'h_tolle': ('cottage', 6, 2, 1, 2, [(1, 'cross'), (4, 'cross')], 4, ()),
        'h_inn': ('red', 7, 2, 2, 3, [(1, 'cross'), (5, 'cross')], 1, ('flowers',)),
        'h_shop': ('red', 5, 2, 1, 1, [(3, 'plain')], None, ('flowers',)),
        'h_a': ('thatch', 5, 2, 1, 1, [(3, 'plain')], 3, ('flowers',)),
        'h_b': ('cottage', 5, 2, 1, 3, [(1, 'cross')], 1, ()),
        'h_net': ('thatch', 4, 2, 1, 1, [(3, 'plain')], None, ()),
    }
    if head:                    # the prologue's headland has no village on it
        houses = {}
    for i, (nm, (kit, w, rr, wr, dc, wins, chim, ex)) in enumerate(houses.items()):
        c, attrs = house_picture(kit, w, rr, wr, dc, wins, chim, seed=i * 5 + 1, extras=ex)
        if nm == 'h_inn':
            signboard(c, 5 * 16 + 4, 2 * 16 + 4, 'mug')
        if nm == 'h_shop':
            awning(c, 3 * 16 - 2, 2 * 16, 20)
            signboard(c, 2 * 16 + 2, 2 * 16 + 1, 'fish')
        ts.add_picture(nm, c, attrs=attrs, base='grass')
    # chapel: stone with a slate spire and a round window, bell in the gable
    ch = Canvas(80, 64)
    stone_wall_tex(ch, 1, 32, 78, 32, STONE, C_OUT, 7)
    ch.vline(0, 32, 32, C_OUT); ch.vline(79, 32, 32, C_OUT); ch.hline(0, 63, 80, C_OUT)
    shingle_roof(ch, 0, 10, 80, 24, SLATE, C_OUT, 3)
    # gable tower
    ch.rect(30, 0, 20, 34, STONE[2]); stone_wall_tex(ch, 31, 2, 18, 30, STONE, C_OUT, 9)
    for y in range(0, 6):
        ch.hline(40 - (y + 4), y, 2 * (y + 4), SLATE[2 if y < 3 else 1])
    ch.rect(36, 10, 8, 10, C_OUT); ch.rect(37, 11, 6, 9, SLATE[0])     # belfry opening
    ch.rect(38, 14, 4, 5, T_GOLD if False else C_TRIM)
    ch.ellipse(40, 26, 4, 4, C_TRIM); ch.ellipse(40, 26, 3, 3, C_GLASS); ch.set(39, 25, C_GLASS_L)
    ch.vline(30, 0, 34, C_OUT); ch.vline(49, 0, 34, C_OUT)
    door(ch, 35, 50, 'cottage')
    for wx in (8, 62):
        ch.rect(wx, 38, 8, 14, C_OUT); ch.rect(wx + 1, 39, 6, 12, C_GLASS)
        ch.ellipse(wx + 4, 40, 3, 2, C_GLASS); ch.vline(wx + 4, 39, 12, C_TRIM)
        ch.set(wx + 2, 41, C_GLASS_L)
    if not head:
        ts.add_picture('h_chapel', ch, attrs=['#####'] * 3 + ['##D##'], base='grass')

    # ---- lighthouse with plinth (palette 6) ----
    for lit in (False, True):
        lh = Canvas(48, 128)
        cx = 23.5
        for y in range(30, 116):
            u = (y - 30) / 86
            hw = 9 + 4 * u
            band = ((y - 30) // 16) % 2
            for x in range(int(cx - hw), int(cx + hw) + 1):
                s_ = (x - (cx - hw)) / (2 * hw)
                k = 2 if s_ < 0.28 else (1 if s_ < 0.7 else 0)
                lh.set(x, y, (WHITE if band == 0 else RED)[k])
        # plinth
        lh.rect(4, 112, 40, 14, PAVE[1]); lh.hline(4, 112, 40, PAVE[2]); lh.rect(4, 122, 40, 4, PAVE[0])
        for xx in range(4, 44, 8):
            lh.vline(xx, 113, 9, PAVE[0])
        lh.rect(18, 100, 12, 16, TW_OUT); lh.rect(19, 101, 10, 15, IRON[1]); lh.vline(23, 101, 15, IRON[0])
        lh.vline(24, 101, 15, IRON[0]); lh.set(26, 108, LAMP[0])
        for wy in (56, 80):
            lh.rect(22, wy, 4, 6, IRON[0]); lh.set(22, wy, IRON[2])
        lh.rect(11, 24, 26, 6, IRON[1]); lh.hline(11, 24, 26, IRON[2]); lh.hline(11, 29, 26, TW_OUT)
        for x in range(11, 37, 3):
            lh.vline(x, 18, 6, IRON[0])
        lh.hline(11, 18, 26, IRON[2])
        lh.rect(17, 8, 14, 16, IRON[0])
        for x in (17, 22, 26, 30):
            lh.vline(x, 8, 16, TW_OUT)
        if lit:
            lh.rect(18, 10, 12, 12, LAMP[0]); lh.rect(21, 12, 6, 8, LAMP[1])
        else:
            lh.rect(18, 10, 4, 12, IRON[1]); lh.rect(23, 10, 3, 12, IRON[2]); lh.rect(27, 10, 3, 12, IRON[1])
        for y in range(0, 9):
            hw = y * 1.1
            for x in range(int(cx - hw), int(cx + hw) + 1):
                lh.set(x, y, RED[1] if x < cx - 1 else RED[0])
        lh.set(23, 0, IRON[2]); lh.set(24, 0, IRON[2])
        lh.outline(TW_OUT)
        att = ['...'] * 2 + ['.#.', '###', '###', '###', '###', '.D.']
        ts.add_picture('lhl' if lit else 'lh', lh, attrs=att, pri=['111', '111'] + ['000'] * 6, base='hill')
        if not lit:                 # prologue: no high priority, so the lamp-glow sprite shows over it
            ts.add_picture('lhn', lh, attrs=att, pri=['000'] * 8, base='grass' if head else 'hill')
    pave = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            ly, lx = y % 8, (x + (4 if (y // 8) % 2 else 0)) % 8
            pave.px[y][x] = PAVE[0] if (ly == 7 or lx == 7) else (PAVE[2] if (ly == 0 or lx == 0) else PAVE[1])
    ts.add('pave', pave)
    lamp = Canvas(16, 32)
    lamp.rect(7, 10, 2, 20, IRON[0]); lamp.vline(7, 10, 20, IRON[1])
    lamp.rect(5, 29, 6, 2, IRON[0])
    lamp.rect(4, 2, 8, 8, IRON[0]); lamp.rect(5, 3, 6, 6, LAMP[0]); lamp.rect(6, 4, 3, 3, LAMP[1])
    lamp.hline(3, 1, 10, IRON[1]); lamp.set(7, 0, IRON[1]); lamp.set(8, 0, IRON[1])
    lamp.outline(TW_OUT)
    ts.add_picture('lamp', lamp, attrs=['.', '#'], pri=['1', '0'], base='grass')
    ts.cycle(6, 11, 2, 7)        # lamp flicker
    grave = Canvas(16, 16)
    grave.rect(5, 2, 6, 11, PAVE[1]); grave.rect(5, 2, 6, 1, PAVE[2]); grave.vline(5, 2, 11, PAVE[2])
    grave.rect(3, 12, 10, 3, PAVE[0]); grave.hline(3, 12, 10, PAVE[1])
    grave.rect(7, 5, 2, 5, PAVE[0]); grave.hline(6, 6, 4, PAVE[0])
    grave.outline(TW_OUT)
    ts.add('stone_marker', g0, upper=grave, attr=SOLID, upper_pri=False, base='hill')

    # ---- beach, wet sand, sea (palette 5) ----
    wet = wet_tex(1)
    bay = None
    if head:
        ts.add('wet', wet, attr=ENCOUNT)
    else:
        # the drained seabed: one 64-px block, cells 'bay<bx><by>' by map cell mod 4 (ch1.bay_ground);
        # stranded beasts (ENCOUNT)
        bay = bay64_tex()
        for by in range(4):
            for bx in range(4):
                ts.add(f'bay{bx}{by}', bay.sub(bx * 16, by * 16, 16, 16), attr=ENCOUNT)
        wet = bay.sub(0, 0, 16, 16)
        ts.add('wet', wet, attr=ENCOUNT)
    # tide line: dry sand (palette 1) above meets wet sand: the wet piece's top
    # rows use its lightest tone, dithered down
    tide = wet_tex(12, ripples=False)
    for y in range(6):
        for x in range(16):
            if K.cheq(x, y) > y / 6:
                tide.px[y][x] = WET[2]
    for x in range(16):
        tide.set(x, 0, WET[2])
        if (x * 3) % 5 == 0:
            tide.set(x, 6 + (x % 3), WET[0])
    ts.add('tideline', tide)
    if head:
        sea = sea_tex(3)
        sq = K.soft_quadrants(sea, wet, depth=3, radius=4, soft=1.0, edge=FOAM[0], edge2=FOAM[1], seed=5,
                              variants=1)
        # spread the foam colours along the edge in phase so they roll
        for case, cv in sq.items():
            for y in range(16):
                for x in range(16):
                    if cv.px[y][x] in FOAM[:2]:
                        cv.px[y][x] = FOAM[(x // 2 + y // 3 + (0 if cv.px[y][x] == FOAM[0] else 1)) % 3]
        ts.add_terrain('sea', sq, attr=SOLID | WATER)
    else:
        # Brindle's tide pools: dull grey-blue rainwater over mud, a dark wet rim, a pale sky glint;
        # painted on the bay block itself (stamps sit on its 4-cell phase, ch1.bay_ground)
        pool = K.tex(16, 16, [SE_DEEP, SE_MID, SE_MID, WAVE[0]], scale=8, seed=2, contrast=0.5)
        wrim = bay.copy().replace({WET[2]: DAMP_MD, WET[1]: DAMP_MD, WET[0]: DAMP_DK, MUD_PALE: DAMP_MD})
        for nm, (cw, ch, lobes, sd) in {
                'tpool_a': (3, 2, [(1.5, 1.0, 1.25, 0.75)], 3),
                'tpool_b': (4, 3, [(2.0, 1.5, 1.6, 1.0), (2.8, 1.1, 0.9, 0.7)], 5)}.items():
            cv, mask = S.water_stamp(cw, ch, lobes, sd, pool, bay, wrim, SE_OUT, DAMP_DK, POOL_SKY,
                                     sparkle=(POOL_HI,), rim_w=3.5, shallow_w=2.0)
            ts.add_picture(nm, Canvas(cv.w, cv.h), attrs=S.cell_attrs(mask, cw, ch, 'w', 'e', frac=0.45), ground=cv)

    # ---- harbour props (palette 7, overlays) ----
    def obj(nm, draw, base='wet', attr=SOLID):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(H_OUT)
        ts.add(nm, wet if base == 'wet' else g0, upper=cv, attr=attr, upper_pri=False, base=base)

    def d_barrel(cv):
        K.lit_ellipse(cv, 8, 8.5, 6, 6.5, HWOOD, light=(-0.7, -0.5))
        cv.hline(3, 5, 10, HIRON[0]); cv.hline(3, 11, 10, HIRON[0])
        cv.ellipse(8, 3.5, 4.5, 1.5, HWOOD[3])

    def d_crate(cv):
        cv.rect(2, 4, 12, 11, HWOOD[2]); cv.rect(2, 4, 12, 2, HWOOD[3]); cv.hline(2, 5, 12, HWOOD[1])
        cv.line(3, 7, 12, 13, HWOOD[1]); cv.vline(2, 4, 11, HWOOD[3]); cv.vline(13, 4, 11, HWOOD[1])
        cv.hline(2, 14, 12, HWOOD[0])

    def d_pot(cv):                      # lobster pot
        K.lit_ellipse(cv, 8, 9, 6, 5, [NET[0], NET[1], HWOOD[3]])
        for x in range(3, 14, 3):
            cv.vline(x, 5, 9, HWOOD[1])
        cv.hline(2, 13, 12, HWOOD[0])

    def d_kelp(cv):                     # a stranded tangle: wrack fronds curling out from a holdfast
        r = random.Random(4)
        for k in range(6):
            ang = -2.6 + k * 0.95 + r.uniform(-0.3, 0.3)
            x, y = 8.0, 10.0
            for st in range(r.randrange(4, 8)):
                ang += r.uniform(-0.45, 0.45)
                x += math.cos(ang) * 0.9; y += math.sin(ang) * 0.6
                cv.set(int(x), int(y), KELP[(st + k) % 2])
                if st < 3:
                    cv.set(int(x), int(y) + 1, KELP[0])
        cv.ellipse(8, 10, 1.5, 1, KELP[0])

    def d_mussels(cv):
        r = random.Random(6)
        for _ in range(9):
            x, y = r.randrange(3, 13), r.randrange(5, 13)
            cv.set(x, y, P(7, 6) if False else NET[0]); cv.set(x + 1, y, H_OUT); cv.set(x, y - 1, SILVER)

    def d_anchor(cv):
        cv.vline(7, 2, 11, HIRON[0]); cv.vline(8, 2, 11, HIRON[1]); cv.hline(4, 5, 8, HIRON[0])
        for x in range(3, 13):
            cv.set(x, 12 - int(2 * math.sin((x - 3) / 9 * math.pi)), HIRON[0])
        cv.ellipse(7.5, 2, 1.5, 1.5, HIRON[1], fill=False)

    def d_post(cv):
        K.lit_ellipse(cv, 8, 9, 3.5, 4.5, HWOOD)
        cv.ellipse(8, 5.5, 3, 1.4, HWOOD[3])
        cv.hline(4, 9, 8, ROPE)

    def d_fish(cv):
        cv.ellipse(8, 9, 3.5, 1.5, SILVER); cv.set(4, 8, SILVER); cv.set(4, 10, SILVER); cv.set(10, 9, H_OUT)

    def d_bottle(cv):
        cv.rect(6, 6, 4, 7, KELP[1]); cv.rect(7, 3, 2, 3, KELP[1]); cv.set(7, 7, SILVER); cv.set(7, 8, SILVER)

    obj('barrel', d_barrel, base='grass'); obj('barrel_w', d_barrel)
    obj('crate', d_crate, base='grass'); obj('crate_w', d_crate)
    obj('lobster_pot', d_pot, base='grass')
    obj('kelp', d_kelp, attr=0); obj('mussels', d_mussels, attr=0); obj('fish', d_fish, attr=0)
    obj('bottle', d_bottle, attr=0)
    obj('anchor', d_anchor)
    obj('post', d_post); obj('post_g', d_post, base='grass')

    def d_sign(cv):
        cv.rect(2, 2, 12, 8, HWOOD[2]); cv.hline(2, 2, 12, HWOOD[3])
        cv.hline(4, 5, 8, HWOOD[0]); cv.hline(4, 7, 6, HWOOD[0]); cv.rect(7, 10, 2, 5, HWOOD[1])
    obj('sign', d_sign, base='grass')

    def d_bell(cv):
        cv.vline(3, 1, 14, HWOOD[1]); cv.vline(12, 1, 14, HWOOD[1]); cv.hline(3, 1, 10, HWOOD[2])
        K.lit_ellipse(cv, 7.5, 7, 3.5, 4, [HWOOD[1], HWOOD[2], HWOOD[3]])
        cv.hline(4, 10, 8, HWOOD[3])
    obj('bell', d_bell, base='grass')

    def d_well(cv):
        cv.rect(2, 8, 12, 7, HIRON[0])
        for yy in (10, 12):
            cv.hline(2, yy, 12, HIRON[1])
        cv.ellipse(7.5, 7.5, 6, 2.6, HIRON[1]); cv.ellipse(7.5, 7.5, 4, 1.4, H_OUT)
        cv.vline(2, 1, 7, HWOOD[1]); cv.vline(13, 1, 7, HWOOD[1]); cv.hline(1, 1, 14, HWOOD[2])
        cv.vline(8, 2, 3, ROPE); cv.rect(7, 5, 3, 2, HWOOD[2])
    obj('well', d_well, base='cobble')

    def d_fence(cv):
        cv.rect(0, 6, 16, 2, HWOOD[3]); cv.rect(0, 10, 16, 2, HWOOD[2])
        cv.rect(2, 3, 2, 12, HWOOD[2]); cv.rect(11, 3, 2, 12, HWOOD[2])
    obj('fence', d_fence, base='grass')

    # net drying frame (2 cells wide)
    net = Canvas(32, 16)
    net.vline(2, 1, 15, HWOOD[1]); net.vline(29, 1, 15, HWOOD[1]); net.hline(1, 1, 30, HWOOD[2])
    for x in range(3, 29):
        for y in range(2, 13):
            if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                net.set(x, y, NET[1] if y < 7 else NET[0])
    for x in range(4, 28, 6):
        net.set(x, 13, SILVER)
    net.outline(H_OUT)
    ts.add_picture('netframe', net, attrs=['##'], base='grass')
    # drying fish line (2 cells)
    dl = Canvas(32, 16)
    dl.vline(1, 2, 13, HWOOD[1]); dl.vline(30, 2, 13, HWOOD[1])
    for x in range(1, 31):
        dl.set(x, 3 + int(1.5 * math.sin(x / 30 * math.pi)), ROPE)
    for x in range(5, 28, 4):
        y = 4 + int(1.5 * math.sin(x / 30 * math.pi))
        dl.vline(x, y, 6, SILVER); dl.set(x, y + 6, H_OUT); dl.set(x + 1, y + 2, NET[1])
    dl.outline(H_OUT)
    ts.add_picture('fishline', dl, attrs=['##'], base='grass')

    # beached hull lying tilted, rope to a post (3x2 cells over wet sand)
    hull = Canvas(48, 32)
    for y in range(32):
        for x in range(48):
            dx, dy = (x - 22) / 21, (y - 18 + (x - 22) * 0.12) / 11
            if dx * dx + dy * dy <= 1:
                k = 3 if dy < -0.5 else 2 if dy < 0 else 1 if dy < 0.5 else 0
                hull.px[y][x] = HWOOD[k]
    for x in range(4, 42, 5):
        for y in range(4, 30):
            if hull.get(x, y) in HWOOD[1:]:
                hull.set(x, y, HWOOD[0])
    # painted strake and deck
    for x in range(2, 44):
        yy = 18 + int((x - 22) * -0.12) + 6
        if hull.get(x, yy) in HWOOD:
            hull.set(x, yy, PAINT_B)
            hull.set(x, yy - 1, PAINT_W)
    hull.rect(18, 2, 2, 12, HWOOD[0]); hull.hline(12, 4, 14, HWOOD[1])    # broken mast
    hull.outline(H_OUT)
    for y in range(20, 32):                     # its shadow on the mud, to the lower right
        for x in range(10, 48):
            dx, dy = (x - 26) / 20, (y - 23 + (x - 26) * 0.12) / 9
            if dx * dx + dy * dy <= 1 and hull.get(x, y) == 0 and (x + y) % 2 == 0:
                hull.set(x, y, H_OUT)
    for x in range(42, 47):
        hull.set(x, 22 + (x - 42) // 2, ROPE)
    ts.add_picture('hull', hull, attrs=['###', '###'], base='wet')
    row = Canvas(16, 16)
    row.ellipse(7.5, 9, 7, 4.5, HWOOD[1]); row.ellipse(7.5, 8, 5.5, 2.8, HWOOD[3]); row.hline(3, 8, 10, HWOOD[0])
    row.hline(2, 11, 12, PAINT_B)
    row.outline(H_OUT)
    ts.add('rowboat', wet, upper=row, attr=SOLID, upper_pri=False, base='wet')
    # pier planks (palette 7) and their posts
    pier = Canvas(16, 16, HWOOD[2])
    for x in range(0, 16, 4):
        pier.vline(x, 0, 16, HWOOD[0])
        pier.vline(x + 1, 0, 16, HWOOD[3])
    for y in (3, 11):
        pier.set(2, y, H_OUT); pier.set(6, y + 2, H_OUT); pier.set(10, y, H_OUT); pier.set(14, y + 2, H_OUT)
    ts.add('pier', pier)
    pier_h = Canvas(16, 16, HWOOD[2])
    for y in range(0, 16, 4):
        pier_h.hline(0, y, 16, HWOOD[0])
        pier_h.hline(0, y + 1, 16, HWOOD[3])
    ts.add('pier_h', pier_h)

    if not head:
        # the quay's wall face where the paving meets the seabed: coursed granite, a lit
        # coping, a dark tide mark and a weed fringe at the foot (32-px period: two cells)
        def quay_face(off, end=None):
            cv = Canvas(16, 16, HIRON[0])
            r = random.Random(17 + off)
            for y in range(16):
                for x in range(16):
                    gx = x + off
                    course = y // 5
                    jx = (gx + course * 7) % 11
                    col = HIRON[1] if (y % 5) else H_OUT
                    if jx == 0 and y % 5:
                        col = H_OUT
                    elif (y % 5) == 1 and jx not in (0, 1):
                        col = PAINT_W if (gx + course) % 3 else HIRON[1]
                    cv.px[y][x] = col
            for x in range(16):                     # coping lip, then a shadow under it
                cv.px[0][x] = PAINT_W; cv.px[1][x] = HIRON[1]; cv.px[2][x] = H_OUT if (x + off) % 2 else HIRON[0]
            for y in range(9, 16):                  # tide mark: darker below, dithered
                for x in range(16):
                    if cv.px[y][x] in (HIRON[1], PAINT_W) and K.cheq(x + off, y) < (y - 8) / 5:
                        cv.px[y][x] = HIRON[0]
            for x in range(16):                     # weed fringe hanging at the foot
                h = 2 + int(2.5 * (0.5 + 0.5 * math.sin((x + off) * 1.7 + r.random())))
                for y in range(16 - h, 16):
                    cv.px[y][x] = KELP[(x + y) % 2] if y > 16 - h else KELP[0]
            if end in ('l', 'r'):                   # the wall returns: a lit or shaded end
                for y in range(16):
                    for x in range(4):
                        xx = x if end == 'l' else 15 - x
                        cv.px[y][xx] = (PAINT_W if x == 3 else HIRON[1]) if end == 'l' else (H_OUT if x == 3 else HIRON[0])
            return cv
        ts.add('quay_f0', quay_face(0), attr=SOLID)
        ts.add('quay_f1', quay_face(16), attr=SOLID)
        ts.add('quay_fl', quay_face(0, 'l'), attr=SOLID)
        ts.add('quay_fr', quay_face(16, 'r'), attr=SOLID)
        # the pier on pilings: planks 11 px wide over the mud, its shadow to the east, a piling
        # pair every cell (an overlay, so it sits on whichever bay cell is under it)
        pp = Canvas(16, 16)
        for y in range(16):
            for x in range(14, 16):
                if (x + y) % 2 == 0:
                    pp.set(x, y, H_OUT)
            pp.set(13, y, H_OUT)
        for y in range(16):
            for x in range(2, 13):
                pp.set(x, y, HWOOD[2] if (y % 4) else HWOOD[0])
                if y % 4 == 1:
                    pp.set(x, y, HWOOD[3])
            pp.set(2, y, HWOOD[3]); pp.set(12, y, HWOOD[1])
        for y in (6, 7):
            pp.set(1, y, HWOOD[1]); pp.set(13, y, HWOOD[0]); pp.set(14, y + 1, HWOOD[0])
        ts.add('pierp', wet, upper=pp, attr=0, upper_pri=False, base='wet')
        # props over the bay: combo metatiles '<bay cell>+<prop>' (the prop's overlay over the exact
        # ground under it; no new tiles)
        props = [n for n in ('barrel_w', 'crate_w', 'kelp', 'mussels', 'fish', 'bottle', 'anchor', 'post',
                             'rowboat', 'pierp') if n in ts.metatiles]
        props += [n for n in ts.metatiles if n.startswith(('hull_', 'tpool_'))]
        for nm in props:
            lo, up, attr = ts.metatiles[nm]
            for by in range(4):
                for bx in range(4):
                    blo = ts.metatiles[f'bay{bx}{by}'][0]
                    if nm.startswith('tpool_'):
                        continue
                    ts.metatiles[f'bay{bx}{by}+{nm}'] = [list(blo), list(up) if up else up, attr]

    if outdir:
        ts.build(outdir)
    return ts


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    ts = build_village(os.path.join(root, 'build', 'gfx'))
    ts.preview(os.path.join(root, 'build', 'ts_village.png'), scale=3)
    print('tiles', len(ts.chr) // 32)
