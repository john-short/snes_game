"""Fort Corvane tilesets (Chapter 5): the Admiralty's fortress on its rock in
the drained sea, painted whole room by room like the Archive Tower
(ts_archive.py), so nothing in it is built from 16-px wall pieces.

Each room is a ROOMS entry (rooms() below): a floor shape in pixels (rounded
rectangles, ellipses, polygons at any angle, thick polylines for the causeway),
a floor kind (flags, cobbles, planks, rock), texture zones laid over the floor
(a cobbled causeway over rock and mud, straw over flags), floor inlays (the
keep's navy rug, an iron drain ring, the moonlight under the oubliette grate,
puddles) and wall features blitted into the 32-px wall face (cell doors,
barred windows, banners, orders boards, musket racks, sea charts, portraits,
a fireplace). paint_room() projects it the same way as the Archive: any wall
pixel with floor less than 32 px below it is face, the wall top is a 6-px
granite coping, the rest is the fort's mass.

Mirroring (spec 'mirror') shares every mirrored 8x8 tile through dedup.
Only cells that differ from the plain floor or the mass become metatiles
(<room>_<x>_<y>); the layout goes to build/gfx/fort_rooms.json ('f' floor,
'g' floor mirrored, 'm' mass, 'p' painted) and ch5.shell() lays it.

Key light: torchlight and moonlight; the fort is dark granite at the foot and
red brick above, iron wherever it can be bolted on, tarred timber, and the
Admiralty's navy and gold on every flag.

Palettes
  1 ground  cobbles, flagstones, mortar, contact shade, puddles, wet rock
  2 wall    granite and brick, mortar, a moss line
  3 iron    bars, cannons, cell doors, chains, shot, steel, moonlit water
  4 wood    planks, crates, bunks, tables, doors, gun carriages, canvas, tar
  5 fire    torch and brazier flames (cycled), brass, lantern glass, powder
  6 cloth   Admiralty navy and gold, red coats, blankets, sailcloth, paper
  7 (made by Tileset.unify from tiles that mix palettes: wall feet, rug edges)
"""

import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
from tileset import grey_night_colour
from tileset import Tileset, SOLID, DOOR, COUNTER  # noqa: E402
import artkit as K  # noqa: E402
from ts_archive import grid, shift_from, height_above, dist_to, bayer_grid, tiled, _arr  # noqa: E402
from ts_archive import shape_mask as _arch_shape  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ROOMS_JSON = 'fort_rooms.json'


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


PALS = [
    # 1 ground
    H('#0e0e12', '#2a2a30', '#46444a', '#5e5b5e', '#787476', '#948e8c', '#b0a8a2', '#3a3640',
      '#52505a', '#6a6872', '#2a3a44', '#46606a', '#36343a', '#4a5634', '#c4bcb2'),
    # 2 wall
    H('#0c0a0c', '#1e1c22', '#302e36', '#46444e', '#5e5c66', '#7a7882', '#98969e', '#4a1e1a',
      '#6e2c24', '#90402e', '#b25a3e', '#cc7a56', '#8a8076', '#3a4a2a', '#5a6a3a'),
    # 3 iron
    H('#08080a', '#1c1e24', '#30343c', '#4a4e58', '#686e7a', '#8e94a0', '#b8bec8', '#e4e8ee',
      '#5a3a24', '#8a5a34', '#3a2a20', '#2a3a44', '#46606a', '#6a8890', '#a8c4c8'),
    # 4 wood
    H('#120a06', '#2e1c10', '#4a2e18', '#6a4424', '#8c5c32', '#ae7a46', '#cc9a62', '#7a7060',
      '#a89c84', '#d0c4a8', '#5a2a1c', '#8a4a2a', '#3a3a2a', '#5a5a3a', '#e8dcc0'),
    # 5 fire
    H('#100804', '#4a2c10', '#7a5020', '#b08030', '#e0b850', '#f89838', '#f8d070', '#fff4c0',
      '#1a1a1e', '#3a3a40', '#c03020', '#80d0e0', '#4a6a70', '#e86a20', '#f0f0e0'),
    # 6 cloth
    H('#0a0a12', '#141c3a', '#1e2c5a', '#2c4080', '#4060a8', '#c09838', '#e8c860', '#6a1a1a',
      '#a02a24', '#d04a3a', '#8a8070', '#c8bea8', '#ece4d0', '#3a3a44', '#6a6a74'),
]

# ground (1)
F_OUT, MORTAR = P(1, 1), P(1, 2)
COB = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]
FLAG = [P(1, 8), P(1, 9), P(1, 10)]
PUD = [P(1, 11), P(1, 12)]
F_SH, MOSS, PALE = P(1, 13), P(1, 14), P(1, 15)
# wall (2)
W_OUT = P(2, 1)
GRAN = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6), P(2, 7)]
BRICK = [P(2, 8), P(2, 9), P(2, 10), P(2, 11), P(2, 12)]
WMORT = P(2, 13)
WMOSS = [P(2, 14), P(2, 15)]
# iron (3)
I_OUT = P(3, 1)
IRON = [P(3, 2), P(3, 3), P(3, 4), P(3, 5), P(3, 6), P(3, 7)]
STEEL = P(3, 8)
RUST = [P(3, 9), P(3, 10)]
ISTONE = P(3, 11)
IWATER = [P(3, 12), P(3, 13), P(3, 14), P(3, 15)]
# wood (4)
D_OUT = P(4, 1)
WOOD = [P(4, 2), P(4, 3), P(4, 4), P(4, 5), P(4, 6), P(4, 7)]
CANVAS = [P(4, 8), P(4, 9), P(4, 10)]
TAR = [P(4, 11), P(4, 12)]
OLIVE = [P(4, 13), P(4, 14)]
LINEN = P(4, 15)
# fire (5)
X_OUT = P(5, 1)
BRASS = [P(5, 2), P(5, 3), P(5, 4), P(5, 5)]
FLAME = [P(5, 6), P(5, 7), P(5, 8)]                     # cycled
POWDER = [P(5, 9), P(5, 10)]
SEAL = P(5, 11)
GLASS = [P(5, 12), P(5, 13)]
EMBER, CREAM = P(5, 14), P(5, 15)
# cloth (6)
C_OUT = P(6, 1)
NAVY = [P(6, 2), P(6, 3), P(6, 4), P(6, 5)]
GOLD = [P(6, 6), P(6, 7)]
RED = [P(6, 8), P(6, 9), P(6, 10)]
SAIL = [P(6, 11), P(6, 12), P(6, 13)]
GREY = [P(6, 14), P(6, 15)]

FH = 32          # wall face height (two cells)
RIM = 6          # wall top seen from above


def _rgb(i):
    return PALS[i // 16 - 1][i % 16]


def _shift_maps():
    """darker[c] / lighter[c]: the nearest colour of the same palette at about
    0.74x / 1.25x the brightness (curved faces, floor shadow)."""
    dk = np.arange(128)
    lt = np.arange(128)
    for p in range(1, 7):
        cols = [(P(p, s), PALS[p - 1][s]) for s in range(1, 16)]
        for s in range(1, 16):
            i = P(p, s)
            r = PALS[p - 1][s]
            for tab, f in ((dk, 0.70), (lt, 1.25)):
                tgt = tuple(min(255, c * f) for c in r)
                best = min((c for c in cols if c[0] != i),
                           key=lambda c: sum((a - b) ** 2 for a, b in zip(c[1], tgt)))
                lum = sum(best[1]) - sum(r)
                if (f < 1 and lum < 0) or (f > 1 and lum > 0):
                    tab[i] = best[0]
    return dk, lt


DARK, LIGHT = _shift_maps()


def pal_fix_block(cv, bx, by, pal):
    targets = [P(pal, s) for s in range(1, 16) if PALS[pal - 1][s] != (0, 0, 0)]
    for y in range(by, min(cv.h, by + 8)):
        for x in range(bx, min(cv.w, bx + 8)):
            v = cv.px[y][x]
            if v and v // 16 != pal:
                rgb = _rgb(v)
                cv.px[y][x] = min(targets, key=lambda t: sum((a - c) ** 2 for a, c in zip(_rgb(t), rgb)))


def one_pal(cv, prefer):
    for by in range(0, cv.h, 8):
        for bx in range(0, cv.w, 8):
            counts = {}
            for y in range(by, min(cv.h, by + 8)):
                for x in range(bx, min(cv.w, bx + 8)):
                    v = cv.px[y][x]
                    if v % 16:
                        counts[v // 16] = counts.get(v // 16, 0) + 1
            if len(counts) < 2:
                continue
            best = max(counts, key=lambda p: (counts[p], p == prefer))
            pal_fix_block(cv, bx, by, best)
    return cv


def force_pal(cv, pal):
    for by in range(0, cv.h, 8):
        for bx in range(0, cv.w, 8):
            if any(cv.px[y][x] and cv.px[y][x] // 16 == pal for y in range(by, min(cv.h, by + 8))
                   for x in range(bx, min(cv.w, bx + 8))):
                pal_fix_block(cv, bx, by, pal)
    return cv


# ---------------------------------------------------------------------------
# floor textures (16 px, tileable)
def cobble_tex(seed, worn=0.0):
    """Rounded cobbles, each lit on its upper left, set in dark mortar."""
    r = random.Random(seed)
    c = Canvas(16, 16, MORTAR)
    pts = []
    for row in range(4):
        off = 0 if row % 2 else 2
        for col in range(4):
            pts.append((col * 4 + off + r.uniform(-0.6, 0.6), row * 4 + 2 + r.uniform(-0.5, 0.5)))
    for (cx, cy) in pts:
        tone = r.choice((1, 2, 2, 3))
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy > 4.2:
                    continue
                k = tone + (1 if dx + dy < -1 else 0) - (1 if dx + dy > 1 else 0)
                c.set(int(cx + dx) % 16, int(cy + dy) % 16, COB[max(0, min(4, k))])
    for _ in range(int(3 * worn)):
        c.set(r.randrange(16), r.randrange(16), MOSS)
    return c


def worn_tex(seed):
    """Cobbles worn flat by boots and cart wheels: the quiet middle of a road or a drill ground
    (style 5: the centre is the quietest). Larger, lower stones in one or two tones, thin mortar,
    no moss; laid in a zone over 'cobble' it reads as the same paving, smoothed."""
    r = random.Random(seed)
    c = Canvas(16, 16, COB[1])
    for row in range(3):
        y0 = [0, 6, 11][row]
        h = [6, 5, 5][row]
        x = r.randrange(16)
        left = 16
        while left > 0:
            w = min(left, r.choice((5, 6, 8)))
            if left - w < 4:
                w = left
            tone = r.choice((2, 2, 3))
            for yy in range(h - 1):
                for xx in range(w - 1):
                    k = tone + (1 if yy == 0 and xx < w - 2 else 0)
                    c.set((x + xx) % 16, y0 + yy, COB[min(4, k)])
            x += w
            left -= w
    return c


def flags_tex(seed, quiet=False):
    """Dark flagstones in running courses (rows 6, 5 and 5 px); stones wrap
    across the cell edge so the 16-px grid doesn't show as joints."""
    r = random.Random(seed)
    c = Canvas(16, 16)
    y = 0
    for h in (6, 5, 5):
        x = r.randrange(16)
        widths = []
        left = 16
        while left > 0:
            w = min(left, r.choice((5, 6, 7, 9)))
            if left - w < 4:
                w = left
            widths.append(w)
            left -= w
        for w in widths:
            tone = r.choice((1, 1, 1, 2) if quiet else (0, 1, 1, 2))
            for yy in range(h):
                for xx in range(w):
                    k = tone + (1 if yy == 1 and 0 < xx < w - 1 else 0) - (1 if yy == h - 1 or xx == w - 1 else 0)
                    c.set((x + xx) % 16, y + yy, FLAG[max(0, min(2, k))] if k >= 0 else F_OUT)
            if not quiet:
                c.set((x + r.randrange(1, max(2, w - 1))) % 16, y + r.randrange(2, max(3, h - 1)), COB[0])
            x += w
        y += h
    return c


def planks_tex(seed):
    c = Canvas(16, 16)
    rr = random.Random(seed)
    for row in range(4):
        y0 = row * 4
        tone = rr.choice((1, 2, 2, 3))
        for y in range(y0, y0 + 4):
            for x in range(16):
                c.set(x, y, WOOD[tone + (1 if y == y0 + 1 else 0) - (1 if y == y0 + 3 else 0)])
        j = rr.randrange(16)
        c.vline(j, y0, 4, WOOD[0])
        c.set((j + 5) % 16, y0 + 2, D_OUT)
    return c


def rock_tex(seed):
    """Wet black rock of the fort's spit: cracked shelves and weed flecks."""
    n = K.tex(16, 16, [F_OUT, COB[0], COB[0], COB[1], COB[1], COB[2]], scale=5, seed=seed, contrast=0.8)
    r = random.Random(seed)
    x, y = r.randrange(16), r.randrange(16)
    for _ in range(9):
        n.set(x % 16, y % 16, F_OUT)
        x += r.choice((1, 1, 0)); y += r.choice((0, 1, -1))
    for _ in range(3):
        n.set(r.randrange(16), r.randrange(16), MOSS)
    return n


def mud_tex(seed):
    """Drained seabed mud at night: dark blue-grey, a glint of water."""
    n = K.tex(16, 16, [F_SH, F_SH, F_SH, PUD[0], COB[0]], scale=5, seed=seed, contrast=0.35)
    r = random.Random(seed + 1)
    x, y = r.randrange(14), r.randrange(16)
    n.set(x, y, PUD[1]); n.set(x + 1, y, PUD[0])
    return n


def deck_tex(seed):
    """The signal top's floor: riveted iron plates (the turret deck under the Argus), worn bright in places."""
    r = random.Random(seed)
    c = Canvas(16, 16, IRON[1])
    for (x0, y0, w, h) in ((0, 0, 10, 8), (10, 0, 6, 8), (0, 8, 5, 8), (5, 8, 11, 8)):
        tone = r.choice((1, 1, 2))
        c.rect(x0, y0, w, h, IRON[tone]); c.hline(x0, y0, w, IRON[tone + 1]); c.vline(x0, y0, h, I_OUT)
        c.hline(x0, y0 + h - 1, w, I_OUT)
        for (rx, ry) in ((x0 + 2, y0 + 2), (x0 + w - 2, y0 + 2)):
            if 0 <= rx < 16:
                c.set(rx, ry, IRON[4])
    for _ in range(3):
        c.set(r.randrange(16), r.randrange(16), RUST[0])
    return c


FLOORS = {'cobble': lambda s: cobble_tex(s), 'flags': flags_tex, 'planks': planks_tex, 'deck': deck_tex,
          'rock': rock_tex, 'mud': mud_tex, 'worn': worn_tex,
          'flagsworn': lambda s: flags_tex(s, quiet=True)}


def mass_tex():
    return K.tex(16, 16, [W_OUT, W_OUT, GRAN[0], GRAN[0], GRAN[1]], scale=4, seed=2, contrast=0.45)


# ---------------------------------------------------------------------------
# wall strips (32 px tall, any width; bottom row = just above the floor)
def hull_strip(w, seed, fh=FH):
    """A ship's side from inside: a deck beam overhead, the frames (ribs)
    standing every 24 px and lit on their west faces, the strakes between them
    in courses with tarred seams, the waterway plank and its shadow at the foot."""
    P_ = 72
    r = random.Random(seed)
    c = _Wrap(P_, fh)
    for x in range(P_):
        c.set(x, 0, WOOD[4]); c.set(x, 1, WOOD[3]); c.set(x, 2, WOOD[2]); c.set(x, 3, D_OUT)   # the beam
        for y in range(4, fh - 4):
            k = (y - 4) % 5
            t = 3 if k == 0 else 1 if k == 4 else 2
            c.set(x, y, WOOD[t])
        c.set(x, fh - 4, D_OUT); c.set(x, fh - 3, WOOD[4]); c.set(x, fh - 2, WOOD[2]); c.set(x, fh - 1, D_OUT)
    for y in range(4, fh - 4):                           # seams: butt joints, tarred, staggered per strake
        if (y - 4) % 5 == 2:
            for _ in range(2):
                c.set(r.randrange(P_), y, TAR[0])
    for fx in range(4, P_, 24):                          # the frames
        for y in range(3, fh - 3):
            c.set(fx, y, D_OUT); c.set(fx + 1, y, WOOD[5]); c.set(fx + 2, y, WOOD[4]); c.set(fx + 3, y, WOOD[3])
            c.set(fx + 4, y, WOOD[2]); c.set(fx + 5, y, D_OUT)
        c.set(fx + 2, 6, IRON[3]); c.set(fx + 2, fh - 8, IRON[3])    # treenails
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_]
    return out


def porthole_face(seed):
    """A brass-rimmed port in the hull, moonlight on the glass."""
    c = Canvas(16, FH)
    c.ellipse(8, 13, 6, 6, BRASS[1]); c.ellipse(8, 13, 5, 5, BRASS[2])
    c.ellipse(8, 13, 4, 4, IRON[0])
    for y in range(10, 17):
        for x in range(5, 12):
            if (x - 8) ** 2 + (y - 13) ** 2 <= 12:
                c.set(x, y, IWATER[1] if y > 13 else IWATER[2])
    c.set(6, 11, IWATER[3]); c.set(7, 11, IWATER[3]); c.set(6, 12, IWATER[3])
    c.set(3, 9, BRASS[3]); c.set(4, 8, BRASS[3])
    return c


def wall_strip(w, seed, kind='brick', period=None, fh=FH):
    """A continuous wall face: a granite coping, brick courses (or granite
    ashlar), a granite plinth, a moss line at the foot. Bonds and joints are
    random within one period (96 px brick, 64 px granite) that wraps
    seamlessly, so long straight walls share tiles but never repeat at 16 px."""
    if kind == 'hull':
        return hull_strip(w, seed, fh)
    P_ = period or (96 if kind == 'brick' else 64)
    r = random.Random(seed)
    c = _Wrap(P_, fh)
    for x in range(P_):
        c.set(x, 0, GRAN[5]); c.set(x, 1, GRAN[4]); c.set(x, 2, GRAN[2]); c.set(x, 3, W_OUT)
    if kind == 'brick':
        top, plinth = 4, fh - 13
        for row in range((plinth - top + 2) // 3):
            y = top + row * 3
            x = r.randrange(6)
            end = x + P_
            while x < end:
                bw = r.choice((5, 6, 6, 7))
                if end - x - bw < 4:
                    bw = end - x
                tone = 2 + r.choice((0, 0, 0, 1, -1))
                for yy in range(y, min(y + 3, plinth)):
                    for xx in range(x, x + bw):
                        if yy == y:
                            c.set(xx, yy, WMORT)
                        else:
                            k = tone + (1 if yy == y + 1 else 0)
                            c.set(xx, yy, BRICK[max(0, min(4, k))])
                    c.set(x, yy, WMORT)
                x += bw
        _granite(c, 0, plinth, P_, fh - 1 - plinth, r)
    else:
        _granite(c, 0, 4, P_, fh - 5, r, tall=True)
    for x in range(P_):
        c.set(x, fh - 1, W_OUT)
        if r.random() < 0.3:
            c.set(x, fh - 2, WMOSS[r.randrange(2)])
    for _ in range(P_ // 24):
        x = r.randrange(P_)
        for y in range(4, 4 + r.randrange(6, 14)):
            if y < fh - 1 and c.get(x, y) in BRICK[1:]:
                c.set(x, y, BRICK[0])
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_]
    return out


class _Wrap(Canvas):
    """A canvas whose x wraps (for seamless periodic strips)."""
    def set(self, x, y, col):
        if 0 <= y < self.h:
            self.px[y][x % self.w] = col

    def get(self, x, y):
        return self.px[y][x % self.w] if 0 <= y < self.h else 0


def _granite(c, x0, y0, w, h, r, tall=False):
    ch = 7 if tall else 6
    for row in range((h + ch - 1) // ch):
        y = y0 + row * ch
        bx = x0 + r.randrange(0, 10)
        end = bx + w
        while bx < end:
            bw = r.choice((8, 10, 12, 14) if tall else (8, 10, 12))
            if end - bx - bw < 6:
                bw = end - bx
            tone = r.choice((1, 2, 2, 3))
            for yy in range(y, min(y + ch, y0 + h)):
                for xx in range(bx, bx + bw):
                    k = tone + (1 if yy == y + 1 else 0) - (1 if yy == y + ch - 1 else 0)
                    c.set(xx, yy, GRAN[max(0, min(5, k))])
                c.set(bx, yy, GRAN[0])
            bx += bw
        if y < y0 + h:
            for xx in range(x0, x0 + w):
                c.set(xx, y, GRAN[0])


def face_col(seed, kind='brick'):
    """A transparent 16x32 canvas: features are drawn over whatever face they sit on."""
    return Canvas(16, FH)


# 16x32 wall features (drawn over a piece of face, transparent where the face shows)
def slit_face(seed):
    c = face_col(seed)
    for y in range(7, 19):
        c.set(7, y, W_OUT); c.set(8, y, W_OUT)
    c.hline(5, 6, 6, GRAN[4]); c.hline(5, 19, 6, GRAN[1])
    return c


def window_face(seed, lit=False, moon=False):
    """A barred window, dark, moonlit or torchlit from inside."""
    c = face_col(seed)
    c.rect(3, 6, 10, 14, GRAN[4]); c.rect(4, 7, 8, 12, I_OUT)
    for y in range(8, 18):
        for x in range(5, 11):
            if lit:
                c.set(x, y, FLAME[0] if (x + y) % 3 else FLAME[1])
            elif moon:
                c.set(x, y, IWATER[1] if y > 12 else IWATER[2] if (x + y) % 4 else IWATER[3])
            else:
                c.set(x, y, IRON[0])
    for x in (6, 8, 10):
        c.vline(x, 7, 12, IRON[3])
    c.hline(4, 12, 8, IRON[2])
    if lit:
        c = force_pal(c, 5)
    return one_pal(c, 3)


def door_face(seed, iron=False, kind='brick'):
    """A tarred plank door with iron straps (or a solid iron door)."""
    c = face_col(seed, kind)
    c.rect(3, 9, 10, 23, GRAN[4]); c.rect(4, 10, 8, 22, W_OUT)
    for y in range(11, 32):
        for x in range(5, 11):
            if iron:
                c.set(x, y, IRON[2] if x < 8 else IRON[1])
            else:
                c.set(x, y, WOOD[2] if (x % 2) else WOOD[1])
    for y in (14, 24):
        c.hline(5, y, 6, IRON[0] if not iron else IRON[4])
    for (x, y) in ((6, 14), (9, 14), (6, 24), (9, 24)):
        c.set(x, y, IRON[4])
    c.set(10, 20, IRON[5] if not iron else IRON[0])
    return one_pal(c, 4 if not iron else 3)


def arch_face(seed, kind='brick'):
    """An open arched passage, dark beyond (a doorway with no door)."""
    c = face_col(seed, kind)
    for y in range(6, 32):
        for x in range(2, 14):
            d = ((x - 7.5) / 6) ** 2 + ((y - 13) / 7) ** 2
            if y >= 13 and abs(x - 7.5) <= 6 or d < 1:
                c.set(x, y, GRAN[4] if x < 4 else GRAN[2] if x > 11 else c.get(x, y))
            d2 = ((x - 7.5) / 4.6) ** 2 + ((y - 14) / 6) ** 2
            if y >= 14 and abs(x - 7.5) <= 4.6 or d2 < 1:
                c.set(x, y, W_OUT if y < 26 else GRAN[0] if K.bayer(x, y) < (y - 26) / 8 else W_OUT)
    return c


def cell_face(seed, open_=False):
    """A cell door of iron bars in a granite frame; the cell beyond is dark."""
    c = face_col(seed, 'granite')
    c.rect(2, 4, 12, 28, W_OUT)
    for y in range(5, 32):
        for x in range(3, 13):
            c.set(x, y, GRAN[0] if y > 20 or (x + y) % 5 else GRAN[1])
    if not open_:
        for x in range(3, 13, 3):
            c.vline(x, 4, 28, IRON[3]); c.vline(x + 1, 4, 28, IRON[1])
        for y in (8, 20):
            c.hline(2, y, 12, IRON[4]); c.hline(2, y + 1, 12, IRON[1])
        c.rect(11, 13, 2, 4, IRON[5])
    else:
        for x in (2, 3):
            c.vline(x, 4, 28, IRON[3])
        c.hline(2, 8, 3, IRON[4]); c.hline(2, 20, 3, IRON[4])
    return one_pal(c, 3)


def cage_face(seed):
    """A kennel cage: iron bars over a straw-lined pen, a pair of eyes."""
    c = face_col(seed, 'granite')
    c.rect(1, 10, 14, 22, W_OUT)
    for y in range(11, 32):
        for x in range(2, 14):
            c.set(x, y, CANVAS[0] if y > 26 and (x + y) % 3 else GRAN[0])
    c = one_pal(c, 2)
    for x in range(2, 14, 3):
        c.vline(x, 10, 22, IRON[3])
    c.hline(1, 10, 14, IRON[4]); c.hline(1, 20, 14, IRON[2])
    if seed % 2:
        c.set(6, 17, FLAME[1]); c.set(9, 17, FLAME[1])
    return one_pal(c, 3)


def banner_face(seed):
    """The Admiralty colour: navy, a gold fouled anchor."""
    c = face_col(seed)
    c.hline(2, 5, 12, BRASS[2])
    for y in range(6, 27):
        for x in range(4, 12):
            if y < 23 or abs(x - 7.5) > (y - 23) * 1.2:
                c.set(x, y, NAVY[2] if x < 6 else NAVY[1])
    c.vline(7, 9, 9, GOLD[1]); c.vline(8, 9, 9, GOLD[0])
    c.hline(5, 10, 6, GOLD[1])
    c.line(5, 16, 7, 18, GOLD[0]); c.line(10, 16, 8, 18, GOLD[0])
    c.line(6, 12, 10, 15, GOLD[0])
    c = force_pal(c, 6)
    return one_pal(c, 6)


def board_face(seed):
    c = face_col(seed)
    c.rect(2, 7, 12, 13, WOOD[2]); c.hline(2, 7, 12, WOOD[4]); c.hline(2, 19, 12, WOOD[0])
    c.rect(3, 8, 4, 6, LINEN); c.rect(8, 9, 4, 5, CANVAS[2]); c.rect(5, 14, 5, 5, CANVAS[1])
    c.hline(4, 10, 2, D_OUT); c.hline(9, 11, 2, D_OUT); c.hline(6, 16, 3, D_OUT)
    c.set(10, 12, TAR[1]); c.set(4, 12, TAR[1])
    return one_pal(c, 4)


def rack_face(seed):
    c = face_col(seed)
    c.rect(1, 8, 14, 2, WOOD[3]); c.rect(1, 24, 14, 2, WOOD[2])
    for x in (3, 6, 9, 12):
        c.vline(x, 5, 20, WOOD[1]); c.vline(x + 1, 5, 20, IRON[3])
        c.rect(x, 22, 2, 4, WOOD[3])
    return one_pal(c, 4)


def chart_face(seed):
    """A sea chart pinned to the wall, routes in red to five towers."""
    c = face_col(seed)
    c.rect(2, 6, 12, 16, CANVAS[1]); c.rect(3, 7, 10, 14, CANVAS[2])
    for (x, y) in ((5, 9), (10, 10), (4, 16), (11, 17), (8, 13)):
        c.set(x, y, TAR[1])
    c.line(5, 9, 8, 13, TAR[0]); c.line(10, 10, 8, 13, TAR[0]); c.line(4, 16, 8, 13, TAR[0])
    c.line(11, 17, 8, 13, TAR[0])
    return one_pal(c, 4)


def starchart_face(seed):
    """Corvane's star chart: navy with stars, some crossed out in red."""
    c = face_col(seed)
    c.rect(2, 5, 12, 17, GOLD[0]); c.rect(3, 6, 10, 15, NAVY[0])
    r = random.Random(seed)
    for _ in range(12):
        x, y = r.randrange(4, 12), r.randrange(7, 20)
        c.set(x, y, SAIL[2])
    for (x, y) in ((5, 9), (10, 15), (7, 18)):
        c.set(x - 1, y - 1, RED[2]); c.set(x + 1, y + 1, RED[2]); c.set(x + 1, y - 1, RED[2]); c.set(x - 1, y + 1, RED[2])
        c.set(x, y, RED[1])
    c = force_pal(c, 6)
    return one_pal(c, 6)


def portrait_face(seed, keeper=False):
    """A gilt-framed portrait of an admiral (or of a young officer beside a
    woman in a keeper's coat)."""
    c = face_col(seed)
    c.rect(2, 4, 12, 18, GOLD[0]); c.rect(3, 5, 10, 16, NAVY[0])
    c.rect(3, 5, 10, 1, GOLD[1])
    if keeper:
        for (x, coat, hair) in ((5, NAVY[2], GREY[0]), (10, SAIL[0], RED[0])):
            c.rect(x - 1, 14, 3, 7, coat)
            c.rect(x - 1, 10, 3, 3, SAIL[2]); c.hline(x - 1, 9, 3, hair)
        c.set(12, 7, GOLD[1])                       # the lantern pin catching the light
    else:
        c.rect(6, 14, 4, 7, NAVY[2]); c.rect(6, 10, 4, 4, SAIL[2]); c.hline(5, 9, 6, NAVY[1])
        c.set(7, 16, GOLD[1]); c.set(8, 17, GOLD[1])
    c = force_pal(c, 6)
    return one_pal(c, 6)


def fireplace_face(seed):
    """A granite fireplace with a low fire (flames cycle)."""
    c = face_col(seed, 'granite')
    c.rect(1, 12, 14, 20, GRAN[4]); c.hline(0, 12, 16, GRAN[5]); c.rect(3, 15, 10, 17, W_OUT)
    for (x, y) in ((5, 28), (7, 26), (9, 27), (10, 29), (6, 30), (8, 29)):
        c.set(x, y, FLAME[(x + y) % 3]); c.set(x, y + 1, FLAME[(x + y + 1) % 3])
    c.hline(4, 31, 8, EMBER)
    c = force_pal(c, 5)
    return one_pal(c, 2)


def locker_face(seed, flags=True):
    """A signal-flag locker: pigeonholes with rolled flags in five colours."""
    c = face_col(seed)
    c.rect(1, 8, 14, 20, WOOD[2]); c.hline(1, 8, 14, WOOD[4])
    cols = (RED[1], GOLD[1], NAVY[3], SAIL[2], RED[2])
    for i in range(5):
        x = 2 + i * 3 - (i // 3) * 0
        for row in range(2):
            c.rect(x, 10 + row * 8, 2, 6, D_OUT)
            if flags:
                c.rect(x, 11 + row * 8, 2, 4, cols[(i + row * 2) % 5])
    c = force_pal(c, 6)
    return one_pal(c, 4)


def gate_face(seed, open_=False):
    """The gatehouse arch (32 px wide) with its portcullis down (or raised)."""
    c = wall_strip(32, seed, 'granite')
    for y in range(4, 32):
        for x in range(2, 30):
            d = ((x - 15.5) / 13) ** 2 + ((y - 14) / 10) ** 2
            if y >= 14 and abs(x - 15.5) <= 13 or d < 1:
                c.set(x, y, GRAN[5] if x < 5 else GRAN[1] if x > 26 else GRAN[3] if (x + y) % 7 else GRAN[2])
            d2 = ((x - 15.5) / 10.5) ** 2 + ((y - 15) / 8) ** 2
            if y >= 15 and abs(x - 15.5) <= 10.5 or d2 < 1:
                c.set(x, y, W_OUT if y < 28 else GRAN[0])
    c.set(15, 5, GRAN[5]); c.set(16, 5, GRAN[5])           # keystone
    if not open_:
        for x in range(6, 27, 3):
            for y in range(7, 32):
                if c.get(x, y) in (W_OUT, GRAN[0]):
                    c.set(x, y, IRON[3])
            c.set(x, 31, IRON[5])
        for y in (13, 20, 27):
            for x in range(5, 28):
                if c.get(x, y) in (W_OUT, GRAN[0], IRON[3]):
                    c.set(x, y, IRON[2])
    return one_pal(c, 2) if open_ else force_pal(one_pal(c, 3), 3)


def _figure(c, x, y, coat, hair, wig=False, h=14, arm=None):
    """A painted standing figure in a portrait, feet at y + h."""
    c.rect(x - 2, y + 5, 5, h - 5, coat); c.vline(x - 2, y + 5, h - 5, NAVY[3] if coat in NAVY[:3] else coat)
    c.hline(x - 1, y + 6, 3, SAIL[2] if coat != SAIL[2] else SAIL[0])            # stock / collar
    c.rect(x - 1, y + 1, 3, 4, SAIL[1]); c.set(x, y + 3, RED[0])
    c.hline(x - 1, y, 3, hair)
    if wig:
        c.set(x - 2, y + 1, SAIL[2]); c.set(x + 2, y + 1, SAIL[2]); c.set(x - 2, y + 2, SAIL[2]); c.set(x + 2, y + 2, SAIL[2])
    c.set(x - 1, y + 8, GOLD[1]); c.set(x + 1, y + 8, GOLD[1])
    if arm:
        c.line(x + 2, y + 7, x + 2 + arm[0], y + 7 + arm[1], coat)


def portrait_big(seed, kind='burning'):
    """A big gilt-framed portrait, 32 px wide, readable at 1x."""
    c = Canvas(32, FH)
    c.rect(2, 2, 28, 25, GOLD[0]); c.hline(2, 2, 28, GOLD[1]); c.vline(2, 2, 25, GOLD[1])
    c.rect(4, 4, 24, 21, C_OUT)
    bg = {'burning': NAVY[0], 'telescope': NAVY[1], 'dog': RED[0], 'keeper': GREY[0], 'corvane': C_OUT}[kind]
    c.rect(5, 5, 22, 19, bg)
    if kind == 'burning':
        for y in range(9, 21):                                     # the ship on fire behind him
            c.hline(17, y, 9 - abs(y - 15) // 2, RED[1] if y > 15 else RED[2])
        c.rect(16, 18, 11, 3, NAVY[2]); c.vline(21, 7, 11, C_OUT)
        for (x, y) in ((19, 8), (22, 10), (24, 7), (20, 12), (25, 12)):
            c.set(x, y, GOLD[1]); c.set(x, y + 1, RED[2])
        _figure(c, 11, 8, NAVY[2], SAIL[2], wig=True)
    elif kind == 'telescope':
        c.rect(5, 18, 22, 6, NAVY[2]); c.hline(5, 18, 22, NAVY[3])
        _figure(c, 10, 7, NAVY[2], SAIL[2], wig=True, arm=(6, -3))
        c.line(13, 11, 21, 6, GOLD[1]); c.line(13, 12, 21, 7, GOLD[0])
    elif kind == 'dog':
        _figure(c, 10, 6, NAVY[2], GREY[1], wig=True, h=16)
        c.rect(15, 15, 9, 5, GREY[1]); c.hline(15, 15, 9, SAIL[1]); c.rect(22, 12, 4, 4, GREY[1])
        c.set(25, 13, C_OUT); c.set(23, 13, C_OUT); c.vline(16, 20, 3, GREY[0]); c.vline(22, 20, 3, GREY[0])
        c.set(14, 14, GREY[1]); c.set(13, 13, GREY[1]); c.set(21, 12, GREY[0])
    elif kind == 'keeper':
        _figure(c, 11, 7, NAVY[2], C_OUT, h=15)                     # the young officer, Corvane's face
        _figure(c, 20, 8, SAIL[2], RED[0], h=14)                    # the keeper, laughing
        c.hline(18, 21, 5, SAIL[0]); c.set(19, 22, SAIL[0]); c.set(21, 22, SAIL[0])
        c.set(21, 13, GOLD[1])                                     # the lantern pin
        c.set(20, 11, C_OUT); c.set(19, 10, C_OUT)                 # the laugh
        c.rect(12, 27, 8, 3, GOLD[0]); c.line(13, 28, 18, 28, C_OUT)   # the scratched plaque
    elif kind == 'corvane':
        _figure(c, 16, 7, GREY[0], GREY[1], h=16)
        c.rect(14, 12, 5, 11, GREY[1]); c.vline(14, 12, 11, GREY[0])
    c = force_pal(c, 6)
    return one_pal(c, 6)


def starchart_big(seed, w=48):
    """A wide star chart in a gold frame: constellations joined in fine lines, some crossed out."""
    r = random.Random(seed)
    c = Canvas(w, FH)
    c.rect(1, 3, w - 2, 24, GOLD[0]); c.hline(1, 3, w - 2, GOLD[1])
    c.rect(3, 5, w - 6, 20, NAVY[0])
    stars = [(r.randrange(5, w - 5), r.randrange(7, 23)) for _ in range(w // 3)]
    for i, (x, y) in enumerate(stars):
        c.set(x, y, SAIL[2] if i % 3 else GOLD[1])
    for a, b in zip(stars[::2], stars[1::2]):
        if abs(a[0] - b[0]) < 14 and abs(a[1] - b[1]) < 10:
            c.line(a[0], a[1], b[0], b[1], NAVY[2])
    for (x, y) in stars[:3]:
        c.set(x - 1, y - 1, RED[2]); c.set(x + 1, y + 1, RED[2]); c.set(x + 1, y - 1, RED[2]); c.set(x - 1, y + 1, RED[2])
    c.ellipse(w // 2, 15, 7, 7, NAVY[1], fill=False)
    c = force_pal(c, 6)
    return one_pal(c, 6)


def fireplace_big(seed):
    """The keep's hearth, 48 px wide: a granite surround and mantel, logs and a fire (flames cycle)."""
    c = Canvas(48, FH)
    c.rect(2, 4, 44, 28, GRAN[3]); c.hline(0, 4, 48, GRAN[5]); c.rect(0, 5, 48, 3, GRAN[4]); c.hline(0, 8, 48, W_OUT)
    c.vline(2, 8, 24, GRAN[5]); c.vline(45, 8, 24, GRAN[1])
    for y in range(11, 32):
        for x in range(8, 40):
            if y >= 18 or ((x - 23.5) / 16) ** 2 + ((y - 18) / 7) ** 2 < 1:
                c.set(x, y, W_OUT)
    c.rect(12, 27, 24, 3, WOOD[1]); c.rect(14, 25, 20, 2, WOOD[2])
    r = random.Random(seed)
    for _ in range(46):
        x, y = r.randrange(13, 35), r.randrange(15, 26)
        if abs(x - 24) < (y - 13) * 1.1:
            c.set(x, y, FLAME[(x + y) % 3])
    c.hline(10, 31, 28, EMBER)
    for (x, y) in ((6, 2), (20, 2), (34, 2)):                       # things on the mantel
        c.rect(x, y, 3, 3, BRASS[2])
    c.rect(26, 1, 6, 3, WOOD[3])
    return c


FEATURES = {
    'fireplace_big': fireplace_big, 'porthole': porthole_face,
    'portrait_burning': lambda s: portrait_big(s, 'burning'), 'portrait_telescope': lambda s: portrait_big(s, 'telescope'),
    'portrait_dog': lambda s: portrait_big(s, 'dog'), 'portrait_keeper_big': lambda s: portrait_big(s, 'keeper'),
    'portrait_corvane': lambda s: portrait_big(s, 'corvane'), 'starchart_big': lambda s: starchart_big(s),
    'starchart_wide': lambda s: starchart_big(s, 64),
    'gate': gate_face, 'gate_open': lambda s: gate_face(s, open_=True),
    'slit': slit_face, 'window': window_face, 'window_lit': lambda s: window_face(s, lit=True),
    'window_moon': lambda s: window_face(s, moon=True), 'door': door_face,
    'door_iron': lambda s: door_face(s, iron=True), 'arch': arch_face, 'cell': cell_face,
    'cell_open': lambda s: cell_face(s, open_=True), 'cage': cage_face, 'banner': banner_face,
    'board': board_face, 'rack': rack_face, 'chart': chart_face, 'starchart': starchart_face,
    'portrait': portrait_face, 'portrait_keeper': lambda s: portrait_face(s, keeper=True),
    'fireplace': fireplace_face, 'locker': locker_face,
}


def rampart_tex():
    """The walkway on top of the curtain wall: worn granite, low contrast."""
    n = K.tex(16, 16, [GRAN[1], GRAN[2], GRAN[2], GRAN[2], GRAN[3]], scale=5, seed=8, contrast=0.4)
    n.set(3, 4, GRAN[0]); n.set(4, 4, GRAN[0]); n.set(11, 12, GRAN[0])
    return n


def roof_tex():
    """Slate roof seen from above: courses of shingles, staggered."""
    c = Canvas(16, 16)
    for row in range(4):
        y0 = row * 4
        off = 0 if row % 2 else 4
        for y in range(4):
            for x in range(16):
                edge = (x + off) % 8 == 0
                k = 2 - (1 if y == 3 else 0) + (1 if y == 0 else 0) - (1 if edge else 0)
                c.set(x, y0 + y, IRON[max(0, min(5, k))])
    return c


def sea_tex(seed=3):
    """The sea far below a ledge or round a rock in a storm: dark swell, broken whitecaps
    (ground palette: puddle blues, pale foam)."""
    n = K.tex(16, 16, [F_SH, F_SH, PUD[0], PUD[0], F_SH], scale=5, seed=seed, contrast=0.35)
    return n


def gable_roof(w, h, kind='slate', seed=0, ridge=0.36, chimneys=(), ox=0, periodic=True):
    """A pitched roof seen from the south and above, as a decal laid over a
    building's mass: a short north slope in the light, the ridge cap, the long
    south slope in courses, barge boards at the gable ends, the eave's dark
    drip edge overhanging the wall face. kind 'slate' (iron palette) or
    'thatch' (reed: canvas and wood). chimneys: x positions of stone stacks.
    periodic: the courses repeat every 16 px of absolute x (ox = the decal's x
    in the room), so a long roof costs a few tiles a row, not a tile a cell."""
    r = random.Random(seed)
    cv = Canvas(w, h)
    if kind == 'thatch':
        ramp = [WOOD[1], WOOD[2], CANVAS[0], CANVAS[1], CANVAS[2], LINEN]
        out = D_OUT
    else:
        ramp = IRON[:]
        out = I_OUT
    ry = int(ridge) if ridge >= 1 else max(4, int(h * ridge))      # ridge: px from the top, or a fraction
    streak16 = [r.choice((0, 0, 0, 1, -1)) for _ in range(16)]
    streak = [streak16[(x + ox) % 16] for x in range(w + 16)] if periodic else \
        [r.choice((0, 0, 0, 1, -1)) for _ in range(w + 16)]
    for y in range(h):
        for x in range(w):
            ax = (x + ox) % 16 if periodic else x
            if y < ry:                                   # north slope: lit, foreshortened
                t = 4
                if (y % 3) == 2:
                    t -= 1
                if kind == 'thatch':
                    t += streak[x] if y % 3 != 2 else 0
            elif y < ry + 2:                             # the ridge cap
                t = 5 if y == ry else 3
                if kind == 'thatch' and (x % 9) in (0, 1):
                    t = 1                                # the ridge bundle's ties
            else:                                        # south slope, in courses
                yy = y - ry - 2
                cr = 4 if kind == 'slate' else 5
                t = 3
                if yy % cr == cr - 1:
                    t = 1 if kind == 'thatch' else 2
                elif kind == 'slate' and (ax + (yy // cr) * 4) % 8 == 0:
                    t = 2                                # slate joints, staggered
                elif kind == 'thatch':
                    t += streak[(x + (yy // cr) * 5) % len(streak)]
                    if yy % cr == 0:
                        t += 1                           # the lit butt ends of each course
                # the light is upper left: the slope darkens a step towards the east end
                if not periodic and x > w * 0.72 and K.bayer(x, y) < (x - w * 0.72) / (w * 0.28) * 0.5:
                    t -= 1
            if x < 2:
                t = 4 if y >= ry else 5                  # barge board, lit
            elif x >= w - 2:
                t = 1
            if y >= h - 3:
                t = 1 if y == h - 3 else 0               # the eave's drip edge
            cv.set(x, y, ramp[max(0, min(len(ramp) - 1, t))])
    for cx in chimneys:                                  # stone stacks astride the ridge
        top = max(0, ry - 10)
        for y in range(top, ry + 7):
            for x in range(cx, cx + 10):
                t = 4 if x <= cx + 1 else 1 if x >= cx + 8 else 3 if (y + (x // 4)) % 4 else 2
                cv.set(x, y, IRON[t] if kind == 'slate' else WOOD[t])
        cv.rect(cx - 1, top, 12, 2, IRON[5] if kind == 'slate' else WOOD[4])
        cv.rect(cx + 2, top + 2, 6, 2, IRON[0] if kind == 'slate' else WOOD[0])
        for x in range(cx + 10, cx + 14):                # its shadow on the slope
            for y in range(ry + 2, ry + 8):
                if cv.get(x, y):
                    cv.set(x, y, ramp[1])
    cv.outline(out, only_transparent=True)
    for x in range(w):
        cv.set(x, 0, out); cv.set(x, h - 1, out)
    for y in range(h):
        cv.set(0, y, out); cv.set(w - 1, y, out)
    return cv


def quay_kerb(w, gap=None):
    """A quay's edge seen from above: the lit kerbstones, the short stone face
    under them, the mud's shadow at its foot; gap = (x0, x1) for the steps down."""
    cv = Canvas(w, 12)
    for x in range(w):
        if gap and gap[0] <= x < gap[1]:
            for k in range(3):                               # steps: lit treads, dark risers
                cv.set(x, 2 + k * 3, GRAN[5]); cv.set(x, 3 + k * 3, GRAN[3]); cv.set(x, 4 + k * 3, GRAN[1])
            continue
        stone = (x // 11) % 2
        cv.set(x, 0, W_OUT); cv.set(x, 1, GRAN[5]); cv.set(x, 2, GRAN[4 - stone])
        cv.set(x, 3, GRAN[3])
        for y in range(4, 9):
            cv.set(x, y, GRAN[2] if (x + y) % 9 else GRAN[1])
        if x % 11 == 0:
            for y in range(1, 9):
                cv.set(x, y, W_OUT)
        cv.set(x, 9, W_OUT); cv.set(x, 10, F_SH)
        if K.bayer(x, 11) < 0.5:
            cv.set(x, 11, F_SH)
    for x in range(30, w - 8, 66):                           # mooring rings on the face, rust-dark
        if gap and gap[0] - 8 <= x < gap[1] + 8:
            continue
        for (dx, dy) in ((0, 5), (1, 4), (2, 4), (3, 5), (0, 6), (3, 6), (1, 7), (2, 7)):
            cv.set(x + dx, dy, W_OUT)
        cv.set(x + 1, 5, GRAN[5]); cv.set(x + 2, 3, GRAN[1])
    return cv


MASSES = {'void': mass_tex, 'rampart': rampart_tex, 'roof': roof_tex, 'sea': sea_tex}


def _noise(h, w, seed, scale=20, octaves=2):
    """Smooth value noise in [0, 1) at pixel resolution (numpy)."""
    rng = np.random.RandomState(seed)
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        sc = scale / (2 ** o)
        gh, gw = int(h / sc) + 2, int(w / sc) + 2
        g = rng.rand(gh, gw)
        yy, xx = np.mgrid[0:h, 0:w] / sc
        y0, x0 = yy.astype(int), xx.astype(int)
        ty, tx = yy - y0, xx - x0
        ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
        a = g[y0, x0] * (1 - tx) + g[y0, x0 + 1] * tx
        b = g[y0 + 1, x0] * (1 - tx) + g[y0 + 1, x0 + 1] * tx
        out += amp * (a * (1 - ty) + b * ty)
        tot += amp
        amp *= 0.5
    return out / tot


# ---------------------------------------------------------------------------
def shape_mask(sh, xs, ys):
    kind = sh[0]
    if kind == 'poly':                       # convex or not: even-odd fill of a pixel polygon
        pts = sh[1]
        inside = np.zeros(xs.shape, bool)
        n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 == y1:
                continue
            cond = (ys >= min(y0, y1)) & (ys < max(y0, y1))
            xi = x0 + (ys - y0) * (x1 - x0) / (y1 - y0)
            inside ^= cond & (xs < xi)
        return inside
    if kind == 'path':                       # a thick polyline: ('path', [(x, y)...], width)
        pts, wd = sh[1], sh[2]
        m = np.zeros(xs.shape, bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            L2 = dx * dx + dy * dy or 1
            t = np.clip(((xs - x0) * dx + (ys - y0) * dy) / L2, 0, 1)
            d = np.hypot(xs - (x0 + t * dx), ys - (y0 + t * dy))
            m |= d <= wd / 2
        return m
    return _arch_shape(sh, xs, ys)


def paint_room(spec):
    """Returns dict(col, walk, cls, plain, floor0) for a ROOMS entry."""
    W, Hh = spec['w'] * 16, spec['h'] * 16
    xs, ys = grid(Hh, W)
    seed = spec.get('seed', 1)
    bay = bayer_grid(Hh, W)
    F = np.zeros((Hh, W), bool)
    for sh in spec['floor']:
        F |= shape_mask(sh, xs, ys)
    for sh in spec.get('cut', ()):
        F &= ~shape_mask(sh, xs, ys)

    floor = tiled(FLOORS[spec.get('kind', 'flags')](seed), Hh, W)
    floor0 = floor.copy()
    col = np.where(F, floor, 0)
    walk = F.copy()
    special = np.zeros((Hh, W), bool)

    # texture zones: another floor laid over part of this one, edge dithered
    for z in spec.get('zones', ()):
        sh, kind, zseed = z[:3]
        zm = shape_mask(sh, xs, ys) & F
        if len(z) > 3:                        # organic: only where value noise passes the threshold
            nz = _noise(Hh, W, zseed)
            zm &= nz > z[3] + (bay - 0.5) * 0.06
        edge = zm & ~(shift_from(zm, 2, 0) & shift_from(zm, -2, 0) & shift_from(zm, 0, 2) & shift_from(zm, 0, -2))
        keep = zm & ~(edge & (bay < 0.5))
        zt = tiled(FLOORS[kind](zseed), Hh, W)
        col[keep] = zt[keep]
        special |= zm | shift_from(zm, 2, 0) | shift_from(zm, -2, 0) | shift_from(zm, 0, 2) | shift_from(zm, 0, -2)

    for inl in spec.get('inlays', ()):
        k = inl[0]
        if k == 'rocks':                      # lit boulders scattered in a shape (big ones block)
            _, sh, n, rmin, rmax, sd = inl
            r = random.Random(sd)
            zm = shape_mask(sh, xs, ys) & F
            pts = np.argwhere(zm)
            placed = []
            for _ in range(n * 6):
                if len(placed) >= n or not len(pts):
                    break
                y0, x0 = pts[r.randrange(len(pts))]
                rad = r.uniform(rmin, rmax)
                if any((x0 - a) ** 2 + (y0 - b) ** 2 < (rad + rb + 3) ** 2 for a, b, rb in placed):
                    continue
                placed.append((x0, y0, rad))
            for (x0, y0, rad) in sorted(placed, key=lambda p: p[1]):
                ry = rad * 0.75
                d = np.hypot((xs - x0) / rad, (ys - y0) / ry)
                m = d <= 1
                shade = (xs - x0) / rad + (ys - y0) / ry
                tone = np.clip(2.0 - shade * 1.3 - d * 0.7 + bay * 0.8, 0, 3).astype(int)
                rock = np.array(COB)[tone]
                csh = (np.hypot((xs - x0 - 2) / rad, (ys - y0 - 2) / ry) <= 1) & ~m & F
                col[csh] = F_SH
                col[m] = rock[m]
                col[m & (d > 0.9)] = F_OUT
                special |= m | csh
                if rad > 7:
                    walk &= ~(m & (ys > y0 - ry * 0.3))
            continue
        if k == 'rug':                        # navy rug, gold border (oval or rounded rect)
            _, cx, cy, rx, ry = inl[:5]
            sq = len(inl) > 5 and inl[5] == 'rect'
            style = inl[6] if len(inl) > 6 else 'lattice'
            if sq:
                e = np.maximum(np.abs(xs - cx) / rx, np.abs(ys - cy) / ry)
            else:
                e = np.hypot((xs - cx) / rx, (ys - cy) / ry)
            m = F & (e <= 1)
            band = np.minimum(rx, ry) * (1 - e)
            if style == 'stripe':             # a runner: gold-edged navy bands along its length
                long_ = (ys - cy) if ry >= rx else (xs - cx)
                field = np.where((np.abs(long_) % 24) < 2, GOLD[1], np.where((np.abs(long_) % 24) < 5, NAVY[2], NAVY[1]))
            elif style == 'plain':            # a plain navy cloth, worn paler in the middle
                field = np.where(e < 0.45, NAVY[2], NAVY[1])
            else:                             # the Admiralty lattice (the chart room)
                field = np.where((((xs + ys) % 10) < 1) | (((xs - ys) % 10) < 1), NAVY[2], NAVY[1])
            col[m] = field[m]
            col[m & (band < 6)] = NAVY[0]
            col[m & (band < 4) & (band >= 3)] = GOLD[1]
            col[m & (band < 1.5)] = GOLD[0]
            col[m & (band < 0.7)] = C_OUT
            special |= m
        elif k == 'ring':                     # iron drain ring set in the floor
            _, cx, cy, rr = inl
            d = np.hypot(xs - cx, (ys - cy) * 1.3)
            m = F & (d <= rr)
            col[m] = IRON[1]
            col[m & (d <= rr - 2)] = IRON[0]
            for a in range(0, 360, 45):
                ln = F & (np.abs((xs - cx) * math.sin(math.radians(a)) - (ys - cy) * 1.3 * math.cos(math.radians(a))) < 0.8) & (d < rr - 2)
                col[ln] = IRON[2]
            col[m & (d > rr - 1)] = IRON[3]
            special |= m
        elif k == 'moon':                     # moonlight falling through a grate: a pale ellipse with bars
            _, cx, cy, rx, ry = inl
            e = np.hypot((xs - cx) / rx, (ys - cy) / ry)
            m = F & (e <= 1) & ~((np.floor(xs - cx + 64) % 8) < 2) & ~((np.floor(ys - cy + 64) % 9) < 2)
            soft = m & (e > 0.75) & (bay < (1 - e) * 4)
            core = m & (e <= 0.75)
            col[core | soft] = LIGHT[col[core | soft]]
            special |= F & (e <= 1)
        elif k == 'glow':                     # a pool of warm light round a fire or a lamp (same palette)
            _, cx, cy, rx, ry = inl
            e = np.hypot((xs - cx) / rx, (ys - cy) / ry)
            m = F & (e <= 1) & (bay < np.clip((1 - e) * 1.5, 0, 0.75))
            col[m] = LIGHT[col[m]]
            special |= F & (e <= 1)
        elif k == 'puddle':
            _, cx, cy, rx, ry = inl
            e = np.hypot((xs - cx) / rx, (ys - cy) / ry) + 0.12 * np.sin(xs * 0.6 + ys * 0.4)
            m = F & (e <= 1)
            col[m] = PUD[0]
            col[m & (e > 0.8)] = F_SH
            col[m & (e < 0.5) & (((xs + ys) % 7) < 1)] = PUD[1]
            special |= m
        elif k == 'tide':                     # tide marks on the drained basin: wavy crust lines, the
            _, y0, segs, gap, sd = inl        # top one a wrack line of weed and shell (ch5-6 field r1 #16);
            r = random.Random(sd)             # short runs only: every marked cell is a unique tile
            ph = [r.uniform(0, 6.3) for _ in range(4)]
            for (x0, x1, li) in segs:
                for x in range(int(x0), int(x1)):
                    y = int(y0 + li * gap + 2.2 * math.sin(x * 0.045 + ph[li]) + 1.2 * math.sin(x * 0.13 + ph[li] * 2))
                    for yy, c in ((y, COB[1] if li else COB[2]), (y + 1, COB[0])):
                        if 0 <= yy < Hh and F[yy, x] and not special[yy, x] and (x * 7 + li) % 5 != 0:
                            col[yy, x] = c
                            special[yy, x] = True
                    if li == 0 and 0 <= y - 1 < Hh and F[y - 1, x] and r.random() < 0.3:
                        col[y - 1, x] = MOSS if r.random() < 0.7 else PALE
                        special[y - 1, x] = True
        elif k == 'slip':                     # a timber slipway down into the basin, silvered and wet
            _, x0, y0, w, h = inl
            for y in range(int(y0), int(y0 + h)):
                fade = (y - y0) / h
                for x in range(int(x0), int(x0 + w)):
                    if not (0 <= y < Hh and 0 <= x < W and F[y, x]):
                        continue
                    if fade > 0.8 and bay[y, x] < (fade - 0.8) * 5:
                        continue                  # sinks into the mud at its foot
                    edge = x < x0 + 2 or x >= x0 + w - 2
                    plank = (y - y0) % 5
                    c = FLAG[1] if plank in (1, 2) else FLAG[0] if plank == 3 else F_OUT if plank == 4 else FLAG[2]
                    if edge:
                        c = COB[0] if x in (x0, x0 + w - 1) else F_OUT
                    if fade > 0.5 and not edge and plank in (1, 2) and (x + y) % 3 == 0:
                        c = PUD[0]                # the lower planks still wet
                    col[y, x] = c
                    special[y, x] = True
        elif k == 'straw':                    # loose straw strewn on the floor
            _, cx, cy, rx, ry, sd = inl
            r = random.Random(sd)
            for _ in range(int(rx * ry / 6)):
                a, d = r.uniform(0, 6.283), math.sqrt(r.random())
                x, y = int(cx + math.cos(a) * d * rx), int(cy + math.sin(a) * d * ry)
                ln = r.choice((2, 3, 3, 4))
                dx = r.choice((-1, 1))
                for i in range(ln):
                    xx, yy = x + i * dx, y - (i // 2)
                    if 0 <= xx < W and 0 <= yy < Hh and F[yy, xx]:
                        col[yy, xx] = (CANVAS[1], CANVAS[2], CANVAS[0])[(i + x) % 3]
                        special[yy, xx] = True
        elif k == 'compass':                  # the Admiralty rose in brass in the keep floor
            _, cx, cy, rr = inl
            dx, dy = xs - cx, (ys - cy) * 1.25
            dd = np.hypot(dx, dy)
            ang = np.arctan2(dy, dx)
            disc = F & (dd <= rr + 2)
            col[disc & (dd > rr - 2)] = BRASS[2]
            col[disc & (dd > rr)] = BRASS[0]
            col[disc & (dd <= rr - 2)] = FLAG[0]
            a = (ang * 8 / (2 * math.pi)) % 1.0
            t = np.abs(a - 0.5) * 2
            pm = disc & (dd <= (rr - 3) * np.clip((t - 0.2) / 0.8, 0, 1)) & (dd <= rr - 2)
            col[pm & (a < 0.5)] = BRASS[3]
            col[pm & (a >= 0.5)] = BRASS[1]
            col[disc & (dd <= 2)] = BRASS[3]
            special |= disc

    # ---- the wall: face above floor, then the coping rim, then mass ----
    fh = spec.get('fh', FH)
    v = height_above(F, fh)
    face = v > 0
    if spec.get('face_in'):                   # faces only where a building stands (an islet's coast gets none)
        fm = np.zeros((Hh, W), bool)
        for sh in spec['face_in']:
            fm |= shape_mask(sh, xs, ys)
        face &= fm
        v = np.where(face, v, 0)
    strip = _arr(wall_strip(W, seed, spec.get('wall', 'brick'), fh=fh))
    fy, fx_ = np.nonzero(face)
    col[fy, fx_] = strip[fh - v[fy, fx_], fx_]
    yfoot = np.where(face, ys - 0.5 + v, np.nan)
    # wall features: (x, name) on every face at that x, or (x, name, y) only on
    # the face whose foot is within a cell of pixel row y
    fseed = seed * 31
    for ft in spec.get('features', ()):
        fx, fname = ft[0], ft[1]
        fseed += 1
        fa = _arr(FEATURES[fname](fseed))
        fw = fa.shape[1]
        sel = face.copy()
        sel[:, :max(0, fx)] = False
        sel[:, fx + fw:] = False
        if len(ft) > 2:
            sel &= np.abs(np.nan_to_num(yfoot, nan=-999) - ft[2]) <= 16
        sel &= v <= FH                        # features sit in the lowest 32 px of a taller face
        yy, xx = np.nonzero(sel)
        fv = fa[FH - v[yy, xx], xx - fx]
        nz = (fv % 16) != 0
        col[yy[nz], xx[nz]] = fv[nz]
    slope = (shift_from(yfoot, 0, 1, np.nan) - shift_from(yfoot, 0, -1, np.nan)) / 2
    slope = np.nan_to_num(slope, nan=0.0)
    # the light is upper left: faces that turn to the west and south-west are lit,
    # faces that turn east are shaded; the steeper the curve, the stronger
    lit = face & (slope < -0.25) & (bay < np.clip((-slope - 0.25) * 0.4, 0, 0.5))
    dk = face & (slope > 0.25) & (bay < np.clip((slope - 0.25) * 0.6, 0, 0.7))
    col[dk] = DARK[col[dk]]
    col[lit] = LIGHT[col[lit]]
    solid_all = F | face
    end = face & (~shift_from(solid_all, 0, -1) | ~shift_from(solid_all, 0, 1))
    col[end] = W_OUT
    drim = dist_to(solid_all, RIM + 1)
    rim = (drim > 0) & ~solid_all
    rim_cols = {1: W_OUT, 2: GRAN[3], 3: GRAN[5], 4: GRAN[4], 5: GRAN[3], 6: GRAN[2], 7: W_OUT}
    if spec.get('rim') == 'wood':             # a ship's inside: the planking's edge, not a granite kerb
        rim_cols = {1: D_OUT, 2: WOOD[2], 3: WOOD[4], 4: WOOD[3], 5: WOOD[2], 6: WOOD[1], 7: D_OUT}
    for k, c in rim_cols.items():
        col[rim & (drim == k)] = c
    if spec.get('coast'):                     # an islet's edge: a rock lip and surf, not a granite kerb
        near_face = dist_to(face, 10) > 0
        coast = rim & ~near_face & ~face
        lip = {1: F_OUT, 2: COB[2], 3: COB[1], 4: COB[0], 5: F_OUT, 6: F_SH, 7: F_SH}
        for k, c in lip.items():
            col[coast & (drim == k)] = c
        spray = coast & (drim >= 5) & (_noise(Hh, W, seed + 3, scale=5) > 0.55)
        col[spray] = np.where(bay[spray] < 0.4, PALE, PUD[1])
    mass = ~(solid_all | rim)
    mt = tiled(MASSES[spec.get('mass', 'void')](), Hh, W)
    col[mass] = mt[mass]
    for (sh, mk) in spec.get('mass_zones', ()):
        mz = mass & shape_mask(sh, xs, ys)
        mt = tiled(MASSES[mk](), Hh, W)
        col[mz] = mt[mz]
    if spec.get('mass') == 'sea' or any(mk == 'sea' for _, mk in spec.get('mass_zones', ())):
        # surf: broken foam on the sea near any rock or wall, thinning out with distance
        dsurf = dist_to(solid_all | rim, 9)
        nz = _noise(Hh, W, seed + 5, scale=6)
        sea_px = mass & np.isin(col, [F_SH, PUD[0]])
        foam = sea_px & (dsurf > 0) & (nz > 0.35 + dsurf / 9 * 0.5)
        col[foam] = np.where(nz[foam] > 0.62 + dsurf[foam] / 30, PALE, PUD[1])
    if spec.get('drop'):                      # the outer face falling away below a ledge's edge (to the sea)
        dh, dkind = spec['drop']
        src = solid_all | rim
        below = height_above(src[::-1], dh)[::-1]
        dm = mass & (below > 0)
        yy, xx = np.nonzero(dm)
        if dkind == 'rock':                   # a rock cliff: the rock itself, darker as it falls
            rt = tiled(rock_tex(seed + 7), Hh, W)
            col[yy, xx] = rt[yy, xx]
        else:
            dstrip = _arr(wall_strip(W, seed + 7, dkind, fh=dh + 4))
            col[yy, xx] = dstrip[below[yy, xx] - 1 + 4, xx]
        fade = dm & (below > dh * 0.55) & (bay < (below - dh * 0.55) / (dh * 0.45))
        col[fade] = DARK[col[fade]]
        foot = dm & (below >= dh - 1) & (bay < 0.55)
        col[foot] = PALE

    # floor shadows: under the wall face (deep), east of west walls
    up = np.zeros((Hh, W), np.int32)
    for k in range(7, 0, -1):
        up[F & ~shift_from(F, -k, 0)] = k
    lf = np.zeros((Hh, W), np.int32)
    for k in range(4, 0, -1):
        lf[F & ~shift_from(F, 0, -k)] = k
    sh = F & (((up > 0) & ((up <= 2) | (bay < (7 - up) / 6.0))) | ((lf > 0) & (bay < (5 - lf) / 6.0)))
    col[sh] = DARK[col[sh]]
    special |= sh

    if spec.get('dress'):
        _dress(spec['dress'], col, walk, special, F)

    painted = np.zeros((Hh, W), bool)
    for (x0, y0, cv) in spec.get('decals', ()):
        a = _arr(cv)
        sub = col[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
        m = (a % 16) != 0
        sub[m] = a[m]
        special[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] |= m
        painted[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] |= m
    for (x0, y0, x1, y1) in spec.get('block', ()):    # painted-in things you can't walk through
        walk[y0:y1, x0:x1] = False

    cls = np.where(F, 1, np.where(mass, 0, 2))
    # a decal over the mass (a roof, a tower) is not mass: room_cells would give a cell wholly
    # inside it the shared mass piece and lose the painting (ch5-6 field art r1: the yard roofs'
    # black slot was the void showing through the middle row of each roof)
    cls[painted & (cls == 0)] = 2
    plain_floor = F & ~special
    mir = spec.get('mirror')
    if mir:
        side, keep = mir
        outs = []
        for a in (col, walk, cls, plain_floor):
            b = a.copy()
            if side == 'L':
                b[:, W // 2:] = a[:, :W // 2][:, ::-1]
            else:
                b[:, :W // 2] = a[:, W // 2:][:, ::-1]
            for (x0, y0, x1, y1) in keep:
                b[y0:y1, x0:x1] = a[y0:y1, x0:x1]
            outs.append(b)
        col, walk, cls, plain_floor = outs
    return dict(col=col, walk=walk, cls=cls, plain=plain_floor, floor0=floor0)


def argus_tower(y0=40):
    """The Argus's tower seen over the yard's north wall (a decal on the roof
    mass above the keep gate): a granite drum, an iron gallery, the lantern
    house with the great lens facing south (its centre is beam.asm's
    BEAM_OX/OY = world 392, 80), a conical cap. It rises from the wall top
    over the keep gate (the drum ends at world y 112, just above the gate's
    arch). The lens and its house are drawn in the fire palette (5), which the
    night bake leaves alone, so the lens glows over the dark fort. 96 x
    (112 - y0) px, placed at (344, y0)."""
    W, Hh = 96, 112 - y0
    a = np.zeros((Hh, W), np.int32)
    xs, ys = grid(Hh, W)
    bay = bayer_grid(Hh, W)
    cx = 48
    # the drum: shaded from the upper left, courses every 7 px, two slit windows
    r = 30
    body = (np.abs(xs - cx) <= r) & (ys >= 46)
    t = (xs - cx) / r
    tone = np.clip(np.round(3.2 - (t + 0.35) * 2.6 + (bay - 0.5) * 0.9), 0, 5).astype(int)
    drum = np.array(GRAN)[tone]
    drum = np.where(((ys - 46) % 7 == 0), np.array(GRAN)[np.maximum(tone - 2, 0)], drum)
    joint = ((ys - 46) // 7 % 2 == 0) & (((xs - cx + 64) % 14) == 0) | ((ys - 46) // 7 % 2 == 1) & (((xs - cx + 71) % 14) == 0)
    drum = np.where(joint & ((ys - 46) % 7 != 0), np.array(GRAN)[np.maximum(tone - 1, 0)], drum)
    a[body] = drum[body]
    for wx in (cx - 12, cx + 9):
        sl = body & (np.abs(xs - wx) <= 1) & (ys >= 60) & (ys <= 70)
        a[sl] = W_OUT
    a[body & (np.abs(xs - cx) >= r - 0.5)] = W_OUT
    a[(ys >= Hh - 2) & body] = W_OUT                                                 # its foot on the wall top
    # the gallery: a wider iron ring with posts and a rail
    gal = (np.hypot((xs - cx) / 40, (ys - 46) / 7) <= 1)
    a[gal] = IRON[1]
    a[gal & (ys < 46)] = IRON[2]
    a[gal & (np.hypot((xs - cx) / 40, (ys - 46) / 7) > 0.86)] = I_OUT
    rail = (np.abs(np.hypot((xs - cx) / 39, (ys - 41) / 6.5) - 1) < 0.05) & (ys >= 41)
    for px_ in range(cx - 36, cx + 37, 8):
        a[(xs == px_) & (ys >= 38) & (ys <= 47 + int(4 * (1 - ((px_ - cx) / 40) ** 2)))] = IRON[3]
    a[rail] = IRON[4]
    # the lantern house: brass-framed, grey panels, the lens to the south
    hr = 24
    house = (np.abs(xs - cx) <= hr) & (ys >= 16) & (ys <= 44)
    th = np.clip(np.round(1.5 - (xs - cx) / hr * 1.2), 0, 1).astype(int)
    a[house] = np.array(POWDER)[th][house]
    for fx in (cx - hr, cx - 12, cx + 12, cx + hr):
        a[house & (np.abs(xs - fx) <= 0.5)] = BRASS[1]
    a[house & ((ys == 16) | (ys == 17))] = BRASS[2]
    a[house & (ys == 44)] = BRASS[0]
    e = np.hypot((xs - cx) / 15, (ys - 40) / 12)
    lens = e <= 1
    a[lens] = GLASS[1]
    a[lens & (e < 0.78)] = GLASS[0]
    ring = lens & (((np.hypot((xs - cx) / 15, (ys - 40) / 12) * 4) % 1) < 0.22)
    a[ring] = GLASS[1]
    a[lens & (e < 0.34)] = CREAM
    a[lens & (np.hypot((xs - cx + 5) / 3, (ys - 35) / 2) <= 1)] = CREAM       # glint upper left
    a[(e > 1) & (e <= 1.14) & house] = BRASS[3]
    a[(e > 1.14) & (e <= 1.26) & house] = BRASS[0]
    # the cap: a cone of dark lead with a brass finial and a soot streak
    cone = (ys >= 3) & (ys < 17) & (np.abs(xs - cx) <= (ys - 3) / 14 * (hr + 4) + 1)
    tc = np.clip(np.round(1.4 - (xs - cx) / (hr + 4) * 1.4 + (bay - 0.5) * 0.5), 0, 1).astype(int)
    a[cone] = np.array(POWDER)[tc][cone]
    a[cone & (np.abs(xs - cx) > (ys - 3) / 14 * (hr + 4) - 0.5)] = X_OUT
    a[cone & (ys == 16)] = X_OUT
    a[(np.abs(xs - cx) <= 1) & (ys < 4)] = BRASS[3]
    a[(np.abs(xs - cx) <= 2) & (ys == 3)] = BRASS[2]
    a[cone & (np.abs(xs - cx - 6) <= 1) & (ys > 8) & (bay < 0.5)] = X_OUT

    class _D:
        px = a.tolist()
    return _D()


def _dress(items, col, walk, special, F):
    """Paste painted furniture (fort_dress pieces): rugs first, then one union
    of every piece's shadow (two steps dark next to the piece, one further
    out, never stacked), then the pieces lowest last; block their footprints;
    fold every 8x8 tile's piece pixels to one palette."""
    Hh, W = col.shape
    pm = np.zeros((Hh, W), bool)
    pk = np.zeros((Hh, W), bool)                  # pixels of solid pieces (rugs count as floor below)
    solid = np.zeros((Hh, W), bool)
    shade = np.zeros((Hh, W), np.int8)

    def place(x0, y0, pc):
        a = _arr(pc.cv)
        h, w = a.shape
        xa, ya = max(0, -x0), max(0, -y0)
        xb, yb = min(w, W - x0), min(h, Hh - y0)
        return a[ya:yb, xa:xb], (slice(y0 + ya, y0 + yb), slice(x0 + xa, x0 + xb))
    order = sorted(items, key=lambda it: (not it[2].flat, it[1] + it[2].cv.h))
    for (x0, y0, pc) in order:
        if not pc.flat:
            continue
        a, sl = place(x0, y0, pc)
        m = (a % 16) != 0
        col[sl][m] = a[m]
        pm[sl] |= m
        if pc.block:                                     # a flat piece you can't walk over (a hatch coaming)
            bx0, by0, bx1, by1 = pc.block
            walk[max(0, y0 + by0):max(0, y0 + by1), max(0, x0 + bx0):max(0, x0 + bx1)] = False
    for (x0, y0, pc) in order:
        if pc.flat:
            continue
        a, sl = place(x0, y0, pc)
        m = np.zeros((Hh, W), bool)
        m[sl] = (a % 16) != 0
        solid |= m
        for k in range(1, pc.sh + 1):
            sm = shift_from(m, -k, -k)
            shade[sm & (shade == 0)] = 1
            if k <= 2:
                shade[sm] = 2
    shade[~F | solid] = 0
    shmask = shade > 0
    dk = DARK.copy()
    dk[GOLD[1]], dk[GOLD[0]] = GOLD[0], GREY[0]          # gold in shade stays gold, then goes dark (not red)
    for _ in range(2):
        s1 = shade > 0
        col[s1] = dk[col[s1]]
        shade[s1] -= 1
    for (x0, y0, pc) in order:
        if pc.flat:
            continue
        a, sl = place(x0, y0, pc)
        m = (a % 16) != 0
        col[sl][m] = a[m]
        pm[sl] |= m
        pk[sl] |= m
        h, w = pc.cv.h, pc.cv.w
        bx0, by0, bx1, by1 = pc.block if pc.block else (0, int(h * 0.45), w, h)
        walk[max(0, y0 + by0):max(0, y0 + by1), max(0, x0 + bx0):max(0, x0 + bx1)] = False
    special |= pm | shmask
    # one palette per tile among the piece pixels
    for by in range(0, Hh, 8):
        for bx in range(0, W, 8):
            blk = pk[by:by + 8, bx:bx + 8]
            if not blk.any():
                continue
            c = col[by:by + 8, bx:bx + 8]
            pals = c[blk] // 16
            vals, cnt = np.unique(pals, return_counts=True)
            if len(vals) < 2:
                continue
            best = int(vals[np.argmax(cnt)])
            targets = [P(best, s_) for s_ in range(1, 16) if PALS[best - 1][s_] != (0, 0, 0)]
            for (yy, xx) in zip(*np.nonzero(blk & ((c // 16) != best))):
                rgb = _rgb(int(c[yy, xx]))
                c[yy, xx] = min(targets, key=lambda t: sum((p_ - q) ** 2 for p_, q in zip(_rgb(t), rgb)))


def _rag_cv():
    cv = Canvas(10, 6)
    cv.rect(1, 1, 7, 3, CANVAS[1]); cv.set(8, 2, CANVAS[1]); cv.set(2, 2, TAR[0]); cv.set(5, 3, TAR[0])
    return cv


def _coil_cv(rr):
    import fort_dress as D
    cv = Canvas(int(rr * 2 + 10), int(rr * 2 + 4))
    D.coil(cv, rr + 2, rr + 1, rr)
    cv.outline(D_OUT)
    return cv


def room_cells(name, spec):
    """The painted cells of a room: (layout rows, {cell name: (canvas, attr)})."""
    r = paint_room(spec)
    col, walk, cls, plain, floor0 = r['col'], r['walk'], r['cls'], r['plain'], r['floor0']
    w, h = spec['w'], spec['h']
    doors = set(spec.get('doors', ()))
    vt = tiled(MASSES[spec['void_mass']](), h * 16, w * 16) if spec.get('void_mass') else None
    rows = []
    cells = {}
    # 'f'/'g' cells become the floor metatile (16 px): with a wider texture only the cells in the same
    # phase as its first cell are 'f' (and none are 'g'); the rest are painted cells
    f16 = FLOORS[spec.get('kind', 'flags')](spec.get('seed', 1))
    f16 = f16.w == 16 and f16.h == 16
    for cy in range(h):
        row = ''
        for cx in range(w):
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            if plain[sl].all() and (col[sl] == floor0[sl]).all() and (f16 or (floor0[sl] == floor0[:16, :16]).all()):
                row += 'f'
                continue
            if f16 and plain[sl].all() and (col[sl] == floor0[sl][:, ::-1]).all():
                row += 'g'
                continue
            if (cls[sl] == 0).all() and (vt is None or (col[sl] == vt[sl]).all()):
                row += 'm'
                continue
            blocked = 1.0 - walk[sl].mean()
            low = 1.0 - walk[cy * 16 + 6:cy * 16 + 16, cx * 16:cx * 16 + 16].mean()
            attr = SOLID if (blocked > 0.45 or low > 0.3) else 0
            if (cx, cy) in doors:
                attr = DOOR
            cv = Canvas(16, 16)
            cv.px = col[sl].tolist()
            cells[f'{name}_{cx}_{cy}'] = (cv, attr)
            row += 'p'
        rows.append(row)
    # alternate states of a few cells (an opened cell door, the raised
    # portcullis): the room painted again with other features; the map keeps
    # them in hidden cells as copytile sources
    for (alt, feats, alt_cells, alt_doors) in spec.get('alts', ()):
        sp = dict(spec)
        sp['features'] = [f for f in spec.get('features', ()) if (f[0], f[2] if len(f) > 2 else None)
                          not in {(g[0], g[2] if len(g) > 2 else None) for g in feats}] + list(feats)
        sp.pop('alts')
        ra = paint_room(sp)
        for (cx, cy) in alt_cells:
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            cv = Canvas(16, 16)
            cv.px = ra['col'][sl].tolist()
            cells[f'{name}_{alt}_{cx}_{cy}'] = (cv, DOOR if (cx, cy) in alt_doors else
                                               0 if (cx, cy) in alt_doors or alt.endswith('walk') else SOLID)
    return rows, cells


# ---------------------------------------------------------------------------
def C(n):
    return int(n * 16)


def rooms():
    """Fort Corvane, room by room. Pixel coordinates (C(n) = cell n).
    features: (x, name) or (x, name, foot_y); doors: lower face cells that
    are walkable doors (the warps in tools/maps/ch5.py sit on them)."""
    import fort_dress as D
    R = {}
    # ---- outside: the causeway, the curtain wall and the gatehouse ----
    R['fort_gate'] = dict(
        w=40, h=30, seed=3, kind='rock', wall='granite', mass='rampart', fh=48,
        mass_zones=[(('rect', 0, 0, C(40), C(5)), 'roof')],
        floor=[('rect', 0, C(11), C(40), C(30)),
               ('ell', C(20), C(11), C(4.5), C(1.2))],           # the gate passage bites into the wall
        cut=[('ell', C(5), C(10.5), C(5.6), C(3.6)),            # the two round bastions
             ('ell', C(35), C(10.5), C(5.6), C(3.6))],
        # (ch5 r2: the two big mud ellipses read as pits at night: puddles by the road only now)
        zones=[(('path', [(C(20), C(10)), (C(20.4), C(15)), (C(19.2), C(19)), (C(17), C(24)), (C(16.2), C(30))],
                 C(4.4)), 'cobble', 5),
               (('path', [(C(20), C(12)), (C(20.3), C(15)), (C(19.2), C(19)), (C(17.2), C(24)), (C(16.4), C(30))],
                 C(2.2)), 'worn', 6)],
        inlays=[('puddle', C(11), C(25.5), 12, 4), ('puddle', C(23.5), C(27.2), 14, 4), ('puddle', C(25), C(21), 10, 4),
                ('rocks', ('rect', 0, C(14), C(12), C(22)), 4, 4, 12, 21),
                ('rocks', ('rect', C(26), C(14), C(40), C(22)), 4, 4, 12, 23)],
        features=[(C(19), 'gate', C(10)), (C(11), 'window_lit', C(11)), (C(13), 'banner', C(11)),
                  (C(26), 'banner', C(11)), (C(28), 'window_lit', C(11)),
                  (C(3), 'slit', C(14)), (C(7), 'slit', C(14)), (C(33), 'slit', C(14)), (C(37), 'slit', C(14))],
        # the approach under the guns: sandbagged posts at the bastions' feet, a cart left at the gate,
        # stores under a tarp, a coil of rope (the capture line y15 and the causeway lane stay open)
        dress=[(C(8), C(15) + 2, D.sandbags(52, 3, 5)), (C(26) + 4, C(15) + 2, D.sandbags(52, 3, 6)),
               (C(23) + 8, C(11) + 10, D.handcart(3)), (C(4), C(18) + 6, D.tarp_stack(2)),
               (C(34) + 4, C(19), D.rope_coil(5)), (C(12) + 4, C(11) + 8, D.barrel(11))],
    )
    # ---- the parade yard under the Argus tower ----
    R['fort_yard'] = dict(
        w=48, h=36, seed=5, kind='cobble', mass='rampart', fh=48,
        mass_zones=[(('rect', 0, 0, C(48), C(7)), 'roof'),
                    (('rect', C(6), C(15), C(16), C(21)), 'roof'), (('rect', C(32), C(15), C(42), C(21)), 'roof'),
                    (('ell', C(39.5), C(9.6), C(5.6), C(4.4)), 'rampart')],
        floor=[('poly', [(C(2), C(9)), (C(46), C(9)), (C(46), C(31)), (C(37), C(34)), (C(11), C(34)), (C(2), C(31))]),
               ('rect', C(22), C(34), C(26), C(36)),               # the gate passage south
               ('rect', C(45), C(13), C(48), C(15)),               # the seagate stair east
               ('rect', 0, C(18), C(3), C(20))],                   # the cell block passage west
        cut=[('rrect', C(6), C(16), C(16), C(22), 10),             # the barracks block
             ('rrect', C(32), C(16), C(42), C(22), 10),            # the armoury block
             ('ell', C(39.5), C(9.6), C(4.6), C(3.4))],            # the signal tower's foot
        zones=[(('ell', C(24), C(25), C(7), C(5)), 'flags', 13),   # the parade square
               (('path', [(C(24), C(29)), (C(24), C(36))], C(3.4)), 'flags', 13)],
        inlays=[('ring', C(24), C(25), 18), ('puddle', C(12), C(28), 14, 5),
                ('ring', C(30), C(12), 7)],
        features=[(C(7), 'door', C(9)), (C(4), 'window_lit', C(9)), (C(10), 'window', C(9)), (C(13), 'banner', C(9)),
                  (C(17), 'board', C(9)), (C(23), 'gate', C(9)), (C(20), 'window_lit', C(9)),
                  (C(28), 'window_lit', C(9)), (C(31), 'banner', C(9)), (C(34), 'slit', C(9)),
                  (C(10), 'door', C(22)), (C(7.5), 'window', C(22)), (C(13), 'window_lit', C(22)),
                  (C(37), 'door', C(22)), (C(34), 'rack', C(22)), (C(40), 'slit', C(22)),
                  (C(39), 'door', C(13)), (C(43), 'window_lit', C(9))],
        doors=[(7, 8), (10, 21), (37, 21), (39, 12)],
        decals=[(344, 40, argus_tower()),                         # the Argus on the north wall over the keep gate
                # pitched slate roofs on the barracks and armoury blocks (a flat roof read as an empty tray)
                (C(6) - 2, C(16) - 4, gable_roof(C(10) + 4, 55, 'slate', 1, chimneys=(C(3),), ox=C(6) - 2)),
                (C(32) - 2, C(16) - 4, gable_roof(C(10) + 4, 55, 'slate', 1, chimneys=(C(7),), ox=C(32) - 2))],
        # the yard at work (ch5 r2: centres bare): a drill ground of straw men in the south-east, a cart
        # by the armoury, stores under a tarp, the musket rack and a trough; the parade square, the
        # marines' beats (x14, x41, y16) and the gate lanes stay open
        dress=[(C(33) + 4, C(29), D.dummy(1)), (C(35) + 8, C(29) + 4, D.dummy(2, hit=True)),
               (C(38) + 2, C(29), D.dummy(3)), (C(43), C(22) + 6, D.handcart(1)),
               (C(2) + 6, C(13) + 4, D.tarp_stack(1)), (C(20), C(11) + 2, D.rack(4, muskets=4)),
               (C(3) + 4, C(30) + 4, D.trough(40, seed=2)), (C(27) + 4, C(13) + 4, D.rope_coil(6)),
               (C(17) + 4, C(25), D.sandbags(30, 2, 3)), (C(6), C(31) + 2, D.handcart(2, load='kegs'))],
        alts=[('open', [(C(23), 'gate_open', C(9))], [(23, 7), (24, 7), (23, 8), (24, 8)], [(23, 8), (24, 8)])],
    )
    # ---- the upper cell block ----
    R['fort_cells_1'] = dict(
        w=36, h=20, seed=7, kind='flags', wall='granite',
        floor=[('rrect', C(2), C(10), C(30), C(14.5), 10),
               ('ell', C(17), C(14.2), C(3.2), C(1.6)),              # the guard alcove
               ('ell', C(31), C(12.75), C(4.6), C(4.75)),            # the round stair hall
               ('rect', C(29), C(16), C(33), C(20)),                 # down to the lower block
               ('rect', C(33), C(11), C(36), C(14)),                 # east to the yard
               ('rrect', C(2.5), C(4), C(7.5), C(8), 8),             # Mira's cell
               ('rrect', C(8.5), C(4.4), C(12.5), C(8), 6),
               ('rrect', C(14.5), C(4), C(19.5), C(8), 8),
               ('rrect', C(21), C(4.4), C(25.5), C(8), 6)],
        features=[(C(4), 'cell', C(10)), (C(10), 'cell', C(10)), (C(17), 'cell', C(10)), (C(23), 'cell', C(10)),
                  (C(13.5), 'board', C(10)), (C(27), 'window_moon', C(10)), (C(30), 'door', C(8)),
                  (C(5.5), 'window_moon', C(4)), (C(17), 'window_moon', C(4))],
        inlays=[('straw', C(5), C(6.5), 14, 6, 1), ('straw', C(17), C(6.5), 12, 6, 2),
                ('puddle', C(9), C(13.5), 12, 4), ('straw', C(23), C(6.6), 14, 7, 3)],
        # art (ch5-r2): a bed in each cell, the guards' table in the alcove, kit along the corridor
        dress=[(C(5) + 12, C(4) + 4, D.plank_bed(1)), (C(11) + 2, C(4) + 8, D.plank_bed(2)),
               (C(14) + 10, C(4) + 4, D.plank_bed(3, blanket=OLIVE)), (C(22) + 6, C(6) + 4, D.chain_stake(1)),
               (C(15) + 6, C(13) + 4, D.table(32, 14, seed=5, things=[('dice', 6, 4), ('keys', 14, 3), ('mug', 24, 3)])),
               (C(18) + 6, C(13) + 6, D.stool()), (C(14) + 4, C(13) + 8, D.stool()),
               (C(2) + 6, C(12) + 6, D.sacks(5, n=2)), (C(26) + 2, C(13) + 2, D.barrel(9)),
               (C(25), C(13) + 10, D.bucket(3))],
        doors=[(30, 7)],
        alts=[('open', [(C(4), 'cell_open', C(10))], [(4, 8), (4, 9)], [(4, 8), (4, 9)])],
    )
    R['fort_kennels'] = dict(
        w=26, h=16, seed=9, kind='flags', wall='granite',
        floor=[('poly', [(C(2), C(5)), (C(22), C(4.4)), (C(23.5), C(9)), (C(22), C(13.5)), (C(3), C(14)), (C(1.5), C(9))]),
               ('rect', C(11), C(13.5), C(14), C(16))],
        features=[(C(3), 'cage'), (C(5), 'cage'), (C(7), 'cage'), (C(14), 'cage'), (C(16), 'cage'),
                  (C(10.5), 'board'), (C(19), 'cage')],
        inlays=[('straw', C(4), C(6.5), 34, 9, 11), ('straw', C(15), C(6.4), 24, 8, 12),
                ('straw', C(19.5), C(6.5), 20, 8, 13), ('puddle', C(14), C(11), 12, 4)],
        # art (ch5-r2): straw thrown down under the cages, the water trough, the kennel-master's block,
        # chain stakes, feed sacks; the middle is left open for the hounds
        dress=[(C(2) + 2, C(8) + 6, D.trough(36)), (C(20) + 4, C(8) + 10, D.chopping_block()),
               (C(8) + 4, C(7) + 6, D.chain_stake(2)), (C(16), C(8) + 2, D.chain_stake(3)),
               (C(18) + 6, C(11) + 2, D.sacks(6, n=3)), (C(7) + 6, C(11) + 6, D.barrel(10)),
               (C(9) + 2, C(12) + 4, D.bucket(4))],
    )
    # ---- the lower block and the oubliette ----
    R['fort_cells_2'] = dict(
        w=28, h=22, seed=11, kind='flags', wall='granite',
        floor=[('rrect', C(3), C(5), C(17), C(9), 10),               # the lower corridor
               ('rect', C(3), 0, C(6), C(5)),                        # up to the upper block
               ('path', [(C(15), C(8)), (C(17), C(11)), (C(17.5), C(13))], C(2.6)),
               ('ell', C(18), C(16), C(6.2), C(4.6)),                # the oubliette
               ('ell', C(7), C(15), C(3.5), C(2.6))],                # the guard room
        features=[(C(8), 'cell', C(5)), (C(11), 'cell', C(5)), (C(14), 'window_moon', C(5))],
        inlays=[('moon', C(18), C(16.4), 34, 22), ('straw', C(20), C(18), 14, 6, 21)],
        # art (ch5-r2): Hob's corner of the oubliette (his plank bed, his bowl, the chain), the guard
        # room's table; the moonlight through the grate above stays the only light down here
        dress=[(C(21) + 4, C(15) - 2, D.plank_bed(4, blanket=OLIVE)), (C(14) + 4, C(17) + 4, D.chain_stake(4)),
               (C(15) + 10, C(14) + 2, D.bucket(5)),
               (C(5) - 2, C(14) - 4, D.table(34, 14, seed=7, things=[('cards', 10, 4, 4), ('lamp', 24, -2), ('mug', 4, 3)])),
               (C(5) + 2, C(15) + 2, D.stool()), (C(8) + 2, C(13), D.sea_chest(3, w=20)),
               (C(12) + 2, C(6) + 6, D.sacks(7, n=2))],
    )
    R['fort_chartroom'] = dict(
        w=26, h=16, seed=13, kind='planks',
        floor=[('rrect', C(2), C(4), C(24), C(13), 18), ('rect', C(11.5), C(13), C(14.5), C(16))],
        features=[(C(4), 'chart'), (C(6.5), 'window_moon'), (C(9), 'chart'), (C(15), 'chart'),
                  (C(17.5), 'window_moon'), (C(20), 'chart'), (C(12), 'banner')],
        # art (ch5-r2): the sea table (the five towers ruled on it), the code-book desk, a drafting table,
        # chart rolls and the plan chest; no centred rug, not mirrored
        dress=[(C(3) + 2, C(8) - 2, D.rug(56, 30, field=RED, border=GOLD, seed=21, worn=0.5, turned='ne')),
               (C(11) + 5, C(7) - 2, D.map_table(54, 40, seed=9, kind="towers")),
               (C(15) + 4, C(4) + 8, D.desk(42, 20, seed=6, things=[
                   ('openbook', 4, 3), ('ink', 18, 5), ('papers', 26, 4, 3), ('lamp', 34, 0)])),
               (C(16), C(4) - 2, D.chair('s')),
               (C(3) + 4, C(4) + 10, D.table(34, 18, seed=14, things=[('dividers', 8, 2), ('chart', 14, 2, 16, 11)])),
               (C(4) + 6, C(6) + 4, D.chair('n')),
               (C(20) + 2, C(4) + 10, D.lectern(2)), (C(22) + 2, C(7), D.chart_rolls(5)),
               (C(3) + 2, C(10) + 4, D.sea_chest(9, w=28)), (C(21) + 6, C(10), D.candle_stand()),
               (C(8) + 6, C(10) + 4, D.chair('x')), (C(18) + 4, C(10) + 2, D.chart_rolls(6)),
               (C(6) + 2, C(8) + 2, D.chair('e'))],
    )
    R['fort_barracks'] = dict(
        w=32, h=18, seed=15, kind='planks',
        floor=[('rrect', C(2), C(4), C(30), C(15), 14), ('rect', C(14.5), C(15), C(17.5), C(18))],
        features=[(C(4), 'rack'), (C(7), 'window_moon'), (C(11), 'board'), (C(15), 'banner'),
                  (C(20), 'board'), (C(24), 'window_moon'), (C(27), 'rack')],
        # art (ch5-r2): full-size bunks in uneven rows (heads to the walls), each with its own story (the
        # letter, the dice, the boots, the lamp: the sign cells in ch5.py), lockers and kit at their feet,
        # the mess table, a card game, Tamsin's squared-away officer's bunk; not mirrored
        inlays=[('glow', C(18) + 4, C(9) + 10, 40, 24)],
        dress=[(C(3) - 2, C(4), D.bunk(1, kind='sleeper', things=[('papers', 7, 20, 2)])),
               (C(4) + 12, C(4), D.bunk(2, kind='rumpled')), (C(6) + 10, C(4), D.bunk(3, kind='sleeper')),
               (C(9) + 2, C(4) + 2, D.bunk(4, kind='stripped')),
               (C(24) - 2, C(4), D.bunk(5, kind='made', things=[('dice', 8, 22)])),
               (C(25) + 12, C(4), D.bunk(6, kind='sleeper')),
               (C(2) + 4, C(12) - 2, D.bunk(7, kind='sleeper')), (C(4) + 6, C(12) - 2, D.bunk(8, kind='made')),
               (C(7) - 2, C(12) - 4, D.bunk(9, kind='rumpled')), (C(24) + 4, C(12) - 2, D.bunk(10, kind='sleeper')),
               (C(26) - 2, C(12) - 2, D.bunk(11, kind='made')), (C(27) + 10, C(12) - 4, D.bunk(12, kind='stripped')),
               (C(28) - 2, C(8), D.bunk(13, kind='officer')),
               (C(3), C(6) + 4, D.footlocker(1, things=[('mug', 6, 4)])), (C(6) + 12, C(6) + 6, D.footlocker(2)),
               (C(24), C(6) + 4, D.footlocker(3, things=[('cards', 8, 5, 3)])),
               (C(7) + 6, C(11), D.boots()), (C(26) + 4, C(11) + 2, D.lantern(lit=True)),
               (C(4) + 10, C(11) - 2, D.kitbag(1)), (C(22) + 8, C(12), D.kitbag(2)),
               (C(10) + 8, C(6) + 6, D.long_table(100, 24, seed=3, things=[
                   ('plate', 10, 6), ('mug', 22, 4), ('bread', 36, 10), ('mug', 52, 6), ('plate', 70, 11),
                   ('bottle_down', 82, 5)])),
               (C(11), C(6) - 2, D.stool()), (C(13) + 4, C(6) - 4, D.stool()), (C(10) + 14, C(8) + 6, D.stool()),
               (C(15), C(8) + 8, D.stool()),
               (C(18), C(9) + 2, D.table(30, 18, seed=8, round_=True, things=[
                   ('cards', 11, 5, 5), ('coins', 18, 8, 6), ('dice', 6, 7), ('mug', 22, 3)])),
               (C(17) - 2, C(10) + 4, D.stool()), (C(20), C(9) + 6, D.stool()), (C(19), C(11) + 4, D.stool()),
               (C(19) + 6, C(9) - 2, D.lantern()),
               (C(16) + 2, C(4) + 4, D.brazier(4)), (C(12) + 4, C(12) + 4, D.bucket(1, mop=True)),
               (C(21) + 6, C(13) + 4, D.Piece(D.Canvas(16, 16), flat=True)),
               (C(10) + 2, C(13), D.sea_chest(6)), (C(21), C(5), D.barrel(2)),
               (C(22) + 4, C(8) + 4, D.Piece(_coil_cv(5), flat=True)), (C(21), C(10), D.crate(18, 18, seed=4)),
               (C(22) + 4, C(9) + 6, D.Piece(_coil_cv(4), flat=True))],
    )
    R['fort_armoury'] = dict(
        w=22, h=14, seed=17, kind='flags',
        floor=[('rrect', C(2), C(4), C(20), C(11.5), 12), ('rect', C(9.5), C(11.5), C(12.5), C(14))],
        features=[(C(3), 'rack'), (C(5), 'rack'), (C(7.5), 'board'), (C(10), 'banner'),
                  (C(14), 'rack'), (C(16.5), 'rack'), (C(18.5), 'window')],
        # art (ch5-r2): powder kegs in the corner, a gun on its carriage half cleaned, shot piled, a rack
        # with a musket missing, an opened crate of new muskets in straw, the armourer's bench
        dress=[(C(2) + 4, C(4) + 6, D.barrel(1, powder=True)), (C(3) + 4, C(4) + 10, D.barrel(2, powder=True)),
               (C(2) + 2, C(6) + 6, D.barrel(3, lying=True)),
               (C(4) + 4, C(7) + 2, D.cannon('e')), (C(6) + 8, C(6) + 2, D.bucket(2, mop=True)),
               (C(15) + 6, C(4) + 8, D.shot_pile(4)), (C(18), C(6) + 6, D.shot_pile(3)),
               (C(12) + 6, C(6) + 4, D.rack(3, gap=2)),
               (C(6) + 6, C(9) + 4, D.crate(22, 20, seed=7, lid_off=True, straw=True)),
               (C(14) + 2, C(9) + 2, D.workbench(40, seed=5, things=[('tools', 4, 6), ('musket', 14, 9, 18), ('rag', 6, 11)])),
               (C(8) + 4, C(4) + 8, D.crate(18, 18, seed=8, stencil=RED[1])),
               (C(7) + 8, C(7) + 4, D.Piece(_rag_cv(), flat=True))],
    )
    # ---- the signal tower: three round floors, each its own room (art ch5-r2: not mirrored, no ring) ----
    dress = {
        'fort_signal_1': [(C(3) + 2, C(8) + 6, D.workbench(36, seed=7, things=[('tools', 3, 5), ('lamp', 22, 2), ('rag', 14, 10)])),
                          (C(5) + 4, C(12) + 2, D.barrel(5)), (C(6) + 8, C(13) + 2, D.barrel(6, lying=True)),
                          (C(11) + 2, C(8) + 8, D.Piece(_coil_cv(5), flat=True)), (C(12) + 6, C(12) + 2, D.sacks(4, n=2))],
        'fort_signal_2': [(C(4) + 4, C(8) + 6, D.flag_bin(1, (RED, GOLD, NAVY))),
                          (C(12) + 6, C(11) + 4, D.flag_bin(2, (SAIL, RED, GOLD))),
                          (C(7), C(12) + 2, D.flags_on_table(3)), (C(14) + 2, C(7) + 6, D.lectern(4)),
                          (C(5) + 8, C(11) + 2, D.Piece(_coil_cv(4), flat=True)), (C(9) + 6, C(13) + 8, D.stool())],
        'fort_signal_top': [(C(4) + 6, C(7) + 2, D.desk(34, 18, seed=9, things=[('openbook', 4, 2), ('lamp', 22, -1)])),
                            (C(5) + 2, C(6) - 4, D.chair('s')), (C(12) + 4, C(11) + 2, D.barrel(7)),
                            (C(13) + 10, C(11) + 6, D.barrel(8)), (C(9) + 2, C(12) + 6, D.lantern()),
                            (C(15) + 4, C(10) + 2, D.Piece(_coil_cv(5), flat=True))],
    }
    for nm, sd, feats in (('fort_signal_1', 19, [(C(5), 'board'), (C(9.5), 'window_moon'), (C(14), 'locker')]),
                          ('fort_signal_2', 21, [(C(4), 'locker'), (C(6.5), 'locker'), (C(9.5), 'window_moon'),
                                                 (C(12.5), 'locker'), (C(15), 'locker')]),
                          ('fort_signal_top', 23, [(C(5), 'window_moon'), (C(9.5), 'window_moon'),
                                                   (C(14), 'window_moon')])):
        fl = [('ell', C(10), C(10), C(7.4), C(5.6))]
        if nm == 'fort_signal_1':
            fl.append(('rect', C(9), C(15), C(11), C(18)))
        R[nm] = dict(
            w=20, h=18, seed=sd, wall='granite',
            kind={'fort_signal_1': 'flags', 'fort_signal_2': 'planks', 'fort_signal_top': 'deck'}[nm],
            floor=fl, features=feats, dress=dress[nm],
        )
    # ---- the keep ----
    R['fort_keep_1'] = dict(
        w=34, h=24, seed=25, kind='flags',
        floor=[('rrect', C(3), C(5), C(31), C(21), 28), ('rect', C(15.5), C(21), C(18.5), C(24)),
               ('rect', C(31), C(11), C(34), C(13))],
        # art (ch5-r2): big readable portraits, no runner; a long table off-centre west, the hearth corner
        # with an armchair and the dog's basket, the guards' card game in the south-east, braziers that light
        features=[(C(5) - 8, 'portrait_burning'), (C(8), 'window_lit'), (C(11) - 8, 'portrait_telescope'),
                  (C(14), 'banner'), (C(15.5), 'fireplace_big'), (C(19), 'banner'), (C(22) - 8, 'portrait_keeper_big'),
                  (C(25), 'window_lit'), (C(28) - 8, 'portrait_dog')],
        inlays=[('glow', C(17), C(5) + 4, 64, 30)],
        dress=[(C(13) + 6, C(5) + 6, D.rug(84, 34, seed=3, turned='se')),
               (C(5), C(10) + 4, D.long_table(176, 30, seed=7, things=[
                   ('plate', 12, 8), ('cup', 20, 5), ('plate', 40, 18), ('bread', 30, 14), ('candles', 52, 4),
                   ('chart', 70, 4, 34, 18), ('dagger', 82, 12), ('plate', 116, 9), ('cup_down', 124, 15),
                   ('bottle', 104, 4), ('candles', 140, 6), ('plate', 158, 17), ('keys', 150, 8)])),
               (C(5) + 6, C(9) + 6, D.chair('s')), (C(7) + 2, C(9) + 4, D.chair('s')),
               (C(10) + 6, C(9) + 8, D.chair('s')), (C(13) + 4, C(9) + 6, D.chair('s')),
               (C(6) - 2, C(12) + 8, D.chair('n')), (C(9) + 4, C(13), D.chair('n')),
               (C(12), C(12) + 10, D.chair('n')), (C(14) + 6, C(13) + 4, D.chair('x')),
               (C(4) - 2, C(10) + 10, D.chair('e')),
               (C(14) + 4, C(6) + 6, D.armchair('e')), (C(16) + 4, C(7) + 4, D.side_table(5, things=[
                   ('bottle', 3, 2), ('cup', 10, 4), ('pipe', 8, 8)])),
               (C(19) + 10, C(6) + 4, D.dog_bed()),
               (C(4) - 2, C(7) + 6, D.brazier(1)), (C(28), C(8) + 8, D.brazier(2)), (C(26), C(16) - 4, D.brazier(3)),
               (C(21) + 4, C(16) + 4, D.table(30, 18, seed=9, round_=True, things=[
                   ('cards', 12, 6, 6), ('coins', 18, 9, 5), ('mug', 5, 5), ('mug', 22, 4)])),
               (C(20) + 6, C(17) + 6, D.stool()), (C(23) + 10, C(16) + 2, D.stool()), (C(22) + 8, C(18) + 4, D.stool()),
               (C(24) + 4, C(18) + 8, D.lantern()),
               (C(3) + 6, C(15) + 2, D.table(40, 16, seed=11, things=[
                   ('bottle', 4, 3), ('bottle', 9, 2), ('bottle_down', 24, 6), ('cup', 16, 6)])),
               (C(4) + 2, C(18) + 2, D.sea_chest(4)), (C(27) + 12, C(14) + 4, D.coatstand(coat=NAVY[1:3])),
               (C(22) + 4, C(9) + 2, D.globe()), (C(24) + 6, C(8) + 10, D.lectern()),
               (C(28) - 4, C(12) + 10, D.crate(20, 20, seed=5)), (C(29) + 2, C(13) + 6, D.sacks(2, n=2))],
    )
    R['fort_keep_2'] = dict(
        w=26, h=18, seed=27, kind='planks',
        floor=[('rrect', C(2), C(4), C(24), C(15), 20), ('rect', C(2), C(15), C(5), C(18))],
        # art (ch5-r2): the star-chart wall, the sea table with two chairs facing across it, Corvane's
        # desk, the stove in the corner, his cot, globe and telescope; nothing centred, nothing mirrored
        features=[(C(2.5), 'starchart_wide'), (C(7), 'window_moon'), (C(9), 'starchart_big'),
                  (C(13), 'starchart_big'), (C(17), 'window_moon'), (C(20), 'starchart')],
        inlays=[('glow', C(23), C(8), 44, 28)],
        dress=[(C(9) + 4, C(7) - 4, D.rug(100, 54, field=NAVY, border=GOLD, seed=12, worn=0.45, turned='sw')),
               (C(11) + 5, C(7) - 2, D.map_table(54, 40, seed=6)),
               (C(10) - 4, C(8) - 6, D.chair('e')), (C(16) + 1, C(8) - 6, D.chair('w')),
               (C(18) + 2, C(5) + 8, D.desk(46, 22, seed=4, things=[
                   ('papers', 6, 3, 4), ('openbook', 16, 4), ('ink', 30, 6), ('lamp', 38, 0), ('hat', 2, 10)])),
               (C(19) + 4, C(4) + 4, D.chair('s', seat=NAVY[1])),
               (C(22) + 2, C(7) + 8 - 28 - 44, D.stove(1, pipe=44)),
               (C(21) + 2, C(10) + 4, D.cot(blanket=GREY)), (C(19) + 10, C(13) + 2, D.footlocker(things=[('book', 4, 3)])),
               (C(3) + 4, C(7) + 10, D.globe()), (C(7) - 4, C(5) + 2, D.telescope()),
               (C(4) + 4, C(5) + 6, D.sea_chest(2, open_=True)), (C(16) + 2, C(4) + 6, D.coatstand(coat=GREY)),
               (C(4) + 2, C(11) + 2, D.candle_stand()), (C(15), C(11) + 10, D.chart_rolls(3)),
               (C(6) + 4, C(12), D.table(36, 16, seed=13, things=[('book', 3, 3, NAVY[2]), ('book', 11, 2), ('papers', 25, 4, 2)]))],
    )
    # ---- the Kestrel's cabin (the Shoals side area): Tamsin's first command, beached ----
    # (ch5 r2: the kit-tile cabin was the last Ch5 room off the painted style) a narrowing stern cabin under
    # the deck beams: frames and strakes, three brass ports, the companion ladder down from the hatch with
    # the moon through its grating; her table and log, the sea chest, the cot, a lamp someone keeps lit,
    # cargo shifted when she heeled, and a nest of shoal things in the straw in the middle of the floor
    R['kestrel'] = dict(
        w=16, h=12, seed=41, kind='planks', wall='hull', rim='wood',
        floor=[('poly', [(C(1.5), C(4)), (C(14.5), C(4)), (C(14.5), C(8.6)), (C(12.6), C(10)), (C(3.4), C(10)),
                         (C(1.5), C(8.6))]),
               ('rect', C(7), C(10), C(9), C(12))],
        features=[(C(3), 'porthole', C(4)), (C(9.5), 'porthole', C(4)), (C(12.5), 'porthole', C(4))],
        inlays=[('moon', C(8), C(10.6), 18, 12), ('straw', C(8), C(7.4), 40, 11, 41),
                ('glow', C(5.5), C(5.5), 30, 20), ('puddle', C(13), C(9.2), 10, 4)],
        dress=[(C(6) + 4, C(4) + 4, D.desk(40, seed=41, things=[('book', 14, 3), ('papers', 26, 4, 2), ('lamp', 4, -2)])),
               (C(6) + 8, C(5) + 10, D.chair('n')), (C(11) + 10, C(4) + 6, D.sea_chest(4, open_=True)),
               (C(2) + 2, C(7) + 2, D.cot(1, blanket=OLIVE, made=False)),
               (C(10), C(8) + 6, D.barrel(13, lying=True)), (C(11) + 6, C(6) + 8, D.crate(18, 16, seed=5, lid_off=True)),
               (C(4) + 6, C(9), D.rope_coil(5)), (C(2) + 4, C(5) + 4, D.kitbag(2)), (C(6) + 6, C(6) + 14, D.nest(3))],
    )
    R['fort_seagate'] = dict(
        w=30, h=20, seed=29, kind='mud', wall='granite',
        floor=[('poly', [(C(3), C(5)), (C(27), C(4.2)), (C(28), C(12)), (C(23), C(18.5)), (C(5), C(19)), (C(1.8), C(11))]),
               ('rect', C(3), C(1), C(6), C(5))],
        zones=[(('poly', [(C(3), C(5)), (C(27), C(4.2)), (C(27.4), C(8.5)), (C(2.6), C(9.4))]), 'cobble', 31),
               (('rect', C(3), 0, C(6), C(5)), 'rock', 30)],
        # ch5 r2: the quay reads as a quay over the mud where the sea was: a kerb with a short face and
        # steps down in the middle, bollards along it, a boat left on its side in the mud, a heaped net,
        # the tide's last puddles running out to the south (Durrow's lanterns come up from there)
        inlays=[('puddle', C(11), C(16.5), 30, 6), ('puddle', C(17), C(17.6), 26, 5), ('puddle', C(23), C(14), 14, 4),
                ('puddle', C(8), C(13.6), 16, 4), ('puddle', C(14), C(12.4), 12, 3), ('puddle', C(22.5), C(17.8), 12, 3),
                ('ring', C(10), C(9), 6),
                ('slip', C(14) + 2, C(9) + 4, C(2) - 4, C(4.5)),    # under the kerb's steps (decal x + gap)
                ('rocks', ('rect', C(2), C(12), C(28), C(19)), 3, 4, 8, 35),
                ('tide', C(9) + 14, [(C(3), C(7), 0), (C(15), C(19.5), 0), (C(22), C(26), 0),
                                     (C(5), C(8), 1), (C(17), C(20), 1)], 11, 37),
                ],
        features=[(C(9), 'arch'), (C(13), 'window_lit'), (C(19), 'arch'), (C(23), 'slit')],
        decals=[(C(2) + 10, C(9) - 2, quay_kerb(C(25), (C(12) - 10, C(13) + 6)))],
        dress=[(C(5), C(8) + 2, D.bollard(1)), (C(9) + 4, C(8) + 2, D.bollard(2)), (C(19) + 8, C(8) + 2, D.bollard(3)),
               (C(24), C(8) + 2, D.bollard(4)), (C(20) + 4, C(13), D.rowboat(5, w=44)),
               (C(6), C(12) + 6, D.net_heap(3)), (C(16) + 6, C(6) + 6, D.rope_coil(6)),
               (C(26), C(11), D.barrel(12, lying=True))],
    )
    return R


# one tileset per group of rooms
ROOM_SETS = {
    'fort_out': ('fort_gate',),
    'fort_yard': ('fort_yard',),
    'fort_cells': ('fort_cells_1',),
    'fort_kennels': ('fort_kennels',),
    'fort_deep': ('fort_cells_2',),
    'fort_quarters': ('fort_chartroom',),
    'fort_barracks': ('fort_barracks',),
    'fort_armoury': ('fort_armoury',),
    'fort_tower': ('fort_signal_1', 'fort_signal_2'),
    'fort_tower_top': ('fort_signal_top',),
    'fort_keep': ('fort_keep_1',),
    'fort_admiral': ('fort_keep_2',),
    'fort_sea': ('fort_seagate',),
    'fort_kestrel': ('kestrel',),
}
# tilesets of the rooms seen only at night: the night is baked into their
# palettes (tileset.night_colour), all but the fire palette (5), so colour math
# stays free for the yard searchlight and the lamp pools (field/light.asm)
# other painted sets that bake their own night (a colour function by tileset name, e.g. ts_tower_rime)
NIGHT_FNS = {}
NIGHT_SETS = {'fort_out', 'fort_yard', 'fort_sea', 'fort_kestrel'}
FLOOR_NAMES = {'deck': 'deck', 'flags': 'flags', 'cobble': 'cobble', 'planks': 'planks', 'rock': 'rock', 'mud': 'mud'}


WATER_FLOORS = {'bog'}     # floor kinds that are water: their plain cells are SOLID


def build_fort(name, outdir=None):
    ts = Tileset(name)
    for i, pal in enumerate(PALS, 1):
        ts.palette(i, pal)
    ts.cycle(5, 6, 3, 7)          # flames
    ts.night = NIGHT_FNS.get(name) or (name in NIGHT_SETS and grey_night_colour)
    ts.night_keep = {5}
    specs = rooms()
    ts.add('void', MASSES[specs[ROOM_SETS[name][0]].get('void_mass', 'void')](), attr=SOLID)
    kinds = sorted({specs[rn].get('kind', 'flags') for rn in ROOM_SETS[name]} | {'flags'})
    grounds = {}
    for k in kinds:
        sd = next((specs[rn].get('seed', 1) for rn in ROOM_SETS[name] if specs[rn].get('kind', 'flags') == k), 2)
        grounds[k] = FLOORS[k](sd)
        at = SOLID if k in WATER_FLOORS else 0      # open water is never walked on (only the painted land/boards)
        # (a texture wider than 16 px, e.g. Rime's 32 px flags: the metatile is its first cell; room_cells
        # then paints every floor cell as a picture, since 'f' cells would all repeat that one quarter)
        ts.add(k, grounds[k].sub(0, 0, 16, 16) if grounds[k].w > 16 or grounds[k].h > 16 else grounds[k], attr=at)
        g2 = FLOORS[k](sd + 40)
        # (a wider texture's '2' is its own first cell again: room_map swaps 30% of 'f' cells to '2',
        # and another seed's quarter would not meet the painted cells round it)
        ts.add(k + '2', grounds[k].sub(0, 0, 16, 16) if grounds[k].w > 16 or grounds[k].h > 16 else g2, attr=at)
    ts.canon = {k + '2': k for k in kinds}
    ts.void = [W_OUT, GRAN[0]]
    ts.shadows = {}
    canv, layout, room_tiles = [], {}, {}
    for rn in ROOM_SETS[name]:
        rows, cells = room_cells(rn, specs[rn])
        layout[rn] = dict(rows=rows, floor=specs[rn].get('kind', 'flags'))
        canv += [cv for cv, _ in cells.values()]
        room_tiles[rn] = cells
    ts.unify(canv, 7)
    for rn, cells in room_tiles.items():
        n0 = len(ts.chr) // 32
        for nm, (cv, attr) in cells.items():
            ts.add(nm, cv, attr=attr)
        layout[rn]['tiles'] = len(ts.chr) // 32 - n0
    add_props(ts, grounds, PROP_SETS.get(name))
    ts.layout = layout
    if outdir:
        ts.build(outdir)
        path = os.path.join(outdir, ROOMS_JSON)
        old = json.load(open(path)) if os.path.exists(path) else {}
        old.update({k: v['rows'] for k, v in layout.items()})
        old.update({k + ':floor': v['floor'] for k, v in layout.items()})
        json.dump(old, open(path, 'w'), indent=0)
    return ts


# ---------------------------------------------------------------------------
PROP_SETS = {'fort_out': {'crate', 'crates', 'keg', 'brazier', 'cannon', 'shot', 'sacks', 'portc', 'portc_up', 'bucket'}}


SHORE_PROPS = {'fishrack', 'boat_up', 'netpoles', 'reefhead', 'pots', 'baskets', 'boulder', 'boulder2'}


def add_props(ts, grounds, only=None):
    """Free-standing things, drawn over the floor (overlays on 'flags' etc.).
    Every prop is added once per floor kind the tileset has, as <name> on the
    first kind and <name>@<kind> on the others only where it matters."""
    base = 'flags' if 'flags' in grounds else next(iter(grounds))

    def prop(nm, draw, attr=SOLID, out=D_OUT, shadow=True, prefer=None, w=16, h=16, pri=None):
        if only is not None and nm not in only:
            return
        if only is None and nm in SHORE_PROPS:        # the Varrin shore's things: only where a set asks
            return
        cv = Canvas(w, h)
        draw(cv)
        cv.outline(out)
        if shadow:
            K.drop_shadow(cv, None, out)
        one_pal(cv, prefer or out // 16)
        if w == 16 and h == 16:
            ts.add(nm, grounds[base], upper=cv, attr=attr, upper_pri=False, base=base)
        else:
            rows = attr if isinstance(attr, list) else ['#' * (w // 16)] * (h // 16)
            ts.add_picture(nm, cv, attrs=rows, pri=pri, base=base)

    def cannon(cv):                                  # a gun on its carriage, pointing south
        cv.rect(3, 9, 10, 5, WOOD[3]); cv.hline(3, 9, 10, WOOD[5])
        cv.ellipse(4, 14, 1.6, 1.6, WOOD[1]); cv.ellipse(12, 14, 1.6, 1.6, WOOD[1])
        cv.rect(6, 2, 4, 11, IRON[2]); cv.vline(6, 2, 11, IRON[4]); cv.vline(9, 2, 11, IRON[1])
        cv.rect(5, 1, 6, 2, IRON[3]); cv.ellipse(8, 13, 2.2, 1.6, IRON[1])
    prop('cannon', cannon, out=I_OUT, prefer=3)

    def shot(cv):
        for (x, y) in ((5, 11), (9, 11), (7, 8), (11, 12), (3, 12)):
            K.lit_ellipse(cv, x, y, 2, 2, IRON[1:5])
    prop('shot', shot, out=I_OUT)

    def keg(cv):
        K.lit_ellipse(cv, 8, 9, 5, 6, WOOD[1:], light=(-0.7, -0.5))
        cv.hline(3, 6, 10, IRON[1]); cv.hline(3, 12, 10, IRON[1])
        cv.rect(6, 8, 4, 3, POWDER[1]); cv.set(7, 9, POWDER[0])
    prop('keg', keg, prefer=4)

    def crate(cv):
        cv.rect(2, 4, 12, 11, WOOD[2]); cv.rect(2, 4, 12, 3, WOOD[4]); cv.vline(13, 4, 11, WOOD[1])
        cv.line(3, 7, 12, 14, WOOD[1])
        cv.ellipse(8, 10, 2, 2, TAR[0], fill=False); cv.vline(8, 8, 4, TAR[0])
    prop('crate', crate)

    def crates2(cv):                                 # a stack of crates (1x2), casts a long shadow
        for (x, y, w_, h_) in ((1, 12, 14, 18), (3, 2, 11, 11)):
            cv.rect(x, y, w_, h_, WOOD[2]); cv.rect(x, y, w_, 3, WOOD[4]); cv.vline(x + w_ - 1, y, h_, WOOD[1])
            cv.line(x + 1, y + 3, x + w_ - 2, y + h_ - 1, WOOD[1])
        cv.ellipse(8, 22, 2, 2, TAR[0], fill=False)
    prop('crates', crates2, w=16, h=32, attr=['.', '#'], pri=['1', '0'])

    def bunk(cv):
        cv.rect(1, 1, 14, 14, WOOD[2]); cv.rect(2, 2, 12, 12, CANVAS[1]); cv.rect(2, 2, 12, 3, LINEN)
        cv.rect(2, 7, 12, 7, OLIVE[0]); cv.hline(2, 7, 12, OLIVE[1])
    prop('bunk', bunk)

    def bunk_sleeper(cv):                            # a marine asleep under his blanket
        bunk(cv)
        K.lit_ellipse(cv, 8, 4, 2.4, 2, [RED[0], RED[1], CANVAS[2]])
        cv.rect(3, 7, 10, 6, NAVY[1]); cv.hline(3, 7, 10, NAVY[2])
    prop('bunk_z', bunk_sleeper, prefer=4)

    def table(cv):
        cv.rect(0, 4, 16, 8, WOOD[3]); cv.hline(0, 4, 16, WOOD[5]); cv.vline(1, 12, 3, WOOD[1]); cv.vline(14, 12, 3, WOOD[1])
        cv.rect(4, 6, 3, 2, CANVAS[2]); cv.rect(10, 6, 2, 3, TAR[1])
    prop('table', table, prefer=4)

    def bench(cv):
        cv.rect(1, 7, 14, 3, WOOD[3]); cv.hline(1, 7, 14, WOOD[5]); cv.vline(2, 10, 4, WOOD[1]); cv.vline(13, 10, 4, WOOD[1])
    prop('bench', bench)

    def desk(cv):
        cv.rect(0, 4, 16, 9, WOOD[3]); cv.hline(0, 4, 16, WOOD[5]); cv.rect(0, 13, 16, 2, WOOD[1])
        cv.rect(2, 5, 6, 4, LINEN); cv.hline(3, 6, 4, D_OUT); cv.rect(11, 5, 3, 3, TAR[0])
    prop('fdesk', desk, attr=SOLID | COUNTER, prefer=4)

    def chair(cv):
        cv.rect(5, 2, 6, 5, WOOD[3]); cv.hline(5, 2, 6, WOOD[5]); cv.rect(4, 7, 8, 4, WOOD[2])
        cv.vline(4, 11, 4, WOOD[1]); cv.vline(11, 11, 4, WOOD[1])
    prop('chair', chair)

    def chest(cv):
        cv.rect(2, 6, 12, 8, WOOD[2]); cv.rect(2, 5, 12, 3, WOOD[4]); cv.hline(2, 9, 12, IRON[3])
        cv.rect(7, 8, 2, 3, IRON[4])
    prop('seachest', chest, prefer=4)

    def brazier(cv):                                 # an iron fire basket on three legs, burning high
        cv.line(4, 15, 6, 10, IRON[1]); cv.line(12, 15, 10, 10, IRON[1]); cv.vline(8, 11, 4, IRON[1])
        cv.ellipse(8, 10, 5.5, 2.4, IRON[2]); cv.hline(3, 10, 11, IRON[3])
        for (x, y0, hgt) in ((5, 9, 3), (6, 9, 5), (7, 9, 7), (8, 9, 8), (9, 9, 6), (10, 9, 4), (11, 9, 2)):
            for k in range(hgt):
                cv.set(x, y0 - k, FLAME[0] if k > hgt - 2 else FLAME[1] if k > hgt // 2 else FLAME[2])
        cv.set(8, 4, FLAME[2]); cv.set(7, 6, FLAME[2])
    prop('brazier', brazier, out=I_OUT, prefer=5)

    def bars(cv, door=False):
        for x in range(1, 16, 3):
            cv.vline(x, 0, 16, IRON[3]); cv.vline(x + 1, 0, 16, IRON[1])
        cv.hline(0, 3, 16, IRON[4]); cv.hline(0, 4, 16, IRON[1])
        cv.hline(0, 12, 16, IRON[4]); cv.hline(0, 13, 16, IRON[1])
        if door:
            cv.rect(11, 7, 3, 3, IRON[5]); cv.set(12, 8, I_OUT)
    prop('bars', lambda cv: bars(cv), out=I_OUT, shadow=False)
    prop('bars_door', lambda cv: bars(cv, door=True), out=I_OUT, shadow=False)

    def bucket(cv):
        cv.rect(5, 7, 6, 7, WOOD[2]); cv.hline(5, 7, 6, WOOD[4]); cv.hline(5, 10, 6, IRON[2])
        cv.line(5, 7, 8, 3, IRON[3]); cv.line(8, 3, 10, 7, IRON[3])
    prop('bucket', bucket)

    def chains(cv):                                  # wall shackles fallen open (walkable)
        for k in range(6):
            cv.ellipse(3 + k * 2, 9 + (k % 2), 1.2, 0.8, IRON[3], fill=False)
        cv.ellipse(13, 10, 2, 1.5, IRON[4], fill=False)
    prop('chains', chains, attr=0, out=I_OUT, shadow=False)

    def sacks(cv):
        K.lit_ellipse(cv, 6, 10, 4.5, 4, CANVAS); K.lit_ellipse(cv, 11, 9, 4, 4.2, CANVAS)
        cv.set(6, 6, TAR[0]); cv.set(11, 5, TAR[0])
    prop('sacks', sacks)

    def kennel_bowl(cv):
        cv.ellipse(8, 11, 4, 2, IRON[2]); cv.ellipse(8, 10, 3, 1.2, IRON[0]); cv.set(6, 10, WOOD[4])
    prop('bowl', kennel_bowl, attr=0, out=I_OUT)

    def maptable(cv):                                # the chart table (2x2)
        cv.rect(1, 6, 30, 20, WOOD[2]); cv.rect(2, 7, 28, 16, CANVAS[1]); cv.rect(3, 8, 26, 14, CANVAS[2])
        for (x, y) in ((7, 11), (24, 10), (9, 19), (22, 19), (16, 14)):
            cv.ellipse(x, y, 1.5, 1.5, TAR[1])
        for (x, y) in ((7, 11), (24, 10), (9, 19), (22, 19)):
            cv.line(16, 14, x, y, TAR[0])
        cv.vline(3, 26, 4, WOOD[1]); cv.vline(28, 26, 4, WOOD[1])
    prop('maptable', maptable, w=32, h=32)

    def candle(cv):
        cv.rect(7, 6, 2, 7, CANVAS[2]); cv.ellipse(8, 13, 3, 1.4, BRASS[2])
        cv.set(8, 4, FLAME[1]); cv.set(8, 5, FLAME[0])
    prop('candle', candle, out=X_OUT, prefer=5)

    def halyard(cv):                                 # a signal halyard: cleat and a hoisted flag
        cv.vline(7, 0, 16, WOOD[3]); cv.vline(8, 0, 16, WOOD[1])
        cv.rect(5, 12, 6, 2, IRON[3])
        cv.line(9, 2, 12, 14, CANVAS[1])
    prop('halyard', halyard, prefer=4)
    for i, (c1, c2) in enumerate(((RED[1], RED[2]), (GOLD[0], GOLD[1]), (NAVY[2], NAVY[3]),
                                  (SAIL[1], SAIL[2]), (RED[1], SAIL[2]))):
        def flag(cv, c1=c1, c2=c2, i=i):
            halyard(cv)
            cv.rect(9, 1, 6, 5, c1)
            if i == 4:
                cv.rect(9, 1, 3, 5, c2)
            else:
                cv.hline(9, 1, 6, c2)
        prop(f'hoist_{i}', flag, prefer=6)

        def folded(cv, c1=c1, c2=c2, i=i):         # the flag folded on the cleat, so its colour shows
            halyard(cv)
            cv.rect(3, 9, 10, 4, c1)
            cv.hline(3, 9, 10, c2)
            if i == 4:
                cv.rect(3, 9, 5, 4, c2); cv.rect(8, 9, 5, 2, c1)
            cv.hline(3, 13, 10, IRON[1])
        prop(f'halyard_{i}', folded, prefer=6)

    def lamp(cv):                                    # a signal lamp on a tripod, shuttered
        cv.line(4, 15, 7, 9, IRON[1]); cv.line(12, 15, 9, 9, IRON[1]); cv.vline(8, 9, 6, IRON[1])
        cv.rect(4, 2, 8, 7, BRASS[2]); cv.rect(5, 3, 6, 5, GLASS[0])
        for y in (3, 5, 7):
            cv.hline(5, y, 6, BRASS[1])
    prop('siglamp', lamp, out=X_OUT, prefer=5)

    def telescope(cv):
        cv.line(4, 15, 8, 9, WOOD[1]); cv.line(12, 15, 8, 9, WOOD[1])
        cv.line(3, 9, 13, 3, BRASS[2]); cv.line(3, 10, 13, 4, BRASS[1]); cv.set(13, 3, GLASS[1])
    prop('telescope', telescope, out=X_OUT, prefer=5)

    def stair(down):
        c = Canvas(16, 16)
        for k in range(4):
            y = k * 4
            tone = (3 - k) if down else (k + 1)
            tone = max(0, min(4, tone))
            c.rect(0, y, 16, 4, COB[tone])
            c.hline(0, y, 16, COB[min(4, tone + 1)])
            c.hline(0, y + 3, 16, F_OUT)
        if down:
            for y in range(8, 16):
                for x in range(16):
                    if K.bayer(x, y) < (y - 8) / 8:
                        c.set(x, y, F_OUT)
        c.vline(0, 0, 16, F_OUT); c.vline(15, 0, 16, F_OUT)
        return c
    if only is None:
        ts.add('fstairs_dn', stair(True), attr=DOOR)
        ts.add('fstairs_up', stair(False), attr=DOOR)

    # doors as metatile pairs over a face: <name>2 (upper cell) / <name> (lower, walkable door)
    def face_pair(nm, fc, attr1=DOOR, kind='granite'):
        if only is not None and nm not in only:
            return
        bg = wall_strip(16, len(nm), kind)
        bg.blit(fc, 0, 0)
        fc = one_pal(bg, 2)
        ts.add(nm + '2', fc.sub(0, 0, 16, 16), attr=SOLID)
        ts.add(nm, fc.sub(0, 16, 16, 16), attr=attr1)
    face_pair('fdoor', door_face(91), kind='brick')
    face_pair('fdoor_g', door_face(92, kind='granite'))
    face_pair('fdoor_iron', door_face(93, iron=True), attr1=SOLID)
    face_pair('farch', arch_face(94), kind='brick')
    face_pair('farch_g', arch_face(95, kind='granite'))
    face_pair('cell', cell_face(96), attr1=SOLID)
    face_pair('cell_open', cell_face(97, open_=True))
    face_pair('cage_open', _cage_open(98))

    # the portcullis across a passage (closed: solid; raised: passable)
    def portcullis(cv, up=False):
        y0 = -10 if up else 0
        for x in range(1, 16, 3):
            cv.vline(x, 0, 16 + y0 if up else 16, IRON[3])
        for y in (3, 9):
            if y + y0 >= 0:
                cv.hline(0, y + y0, 16, IRON[4])
        if not up:
            for x in range(1, 16, 3):
                cv.set(x, 15, IRON[5])
    prop('portc', lambda cv: portcullis(cv), out=I_OUT, shadow=False)
    prop('portc_up', lambda cv: portcullis(cv, up=True), attr=0, out=I_OUT, shadow=False)

    # ---- the Varrin shore (Hask, Ch6 art): fish racks, boats turned over, nets on poles, coral, pots ----
    def fishrack(cv):                                # a drying rack: two A-frames, a pole, split fish
        for x in (3, 27):
            cv.line(x, 30, x + 2, 6, WOOD[2]); cv.line(x + 4, 30, x + 2, 6, WOOD[3])
        cv.hline(2, 7, 29, WOOD[4]); cv.hline(2, 8, 29, WOOD[1])
        cv.hline(2, 17, 29, WOOD[3]); cv.hline(2, 18, 29, WOOD[1])
        for row, y0 in ((0, 9), (1, 19)):
            for k in range(6):
                x = 6 + k * 4 + row * 2
                cv.vline(x, y0, 6, CANVAS[1]); cv.vline(x + 1, y0, 5, LINEN); cv.set(x, y0 + 6, CANVAS[0])
                cv.set(x + 1, y0 + 6, CANVAS[0]); cv.set(x, y0, WOOD[1])
    prop('fishrack', fishrack, w=32, h=32, attr=['..', '##'], pri=['11', '00'], prefer=4)

    def boat_up(cv):                                 # a boat turned keel-up on the sand, tarred
        for y in range(2, 15):
            half = 22 * math.sqrt(max(0.0, 1 - ((y - 8) / 6.8) ** 2))
            for x in range(int(24 - half), int(24 + half)):
                lit = y < 6
                k = (x // 4) % 2
                cv.set(x, y, WOOD[4] if lit and k else WOOD[3] if lit else WOOD[2] if k else WOOD[1])
        cv.hline(3, 8, 42, TAR[0]); cv.hline(4, 7, 40, TAR[1])
        cv.ellipse(36, 11, 3, 1.4, WOOD[0])
    prop('boat_up', boat_up, w=48, h=16, attr=['###'], prefer=4)

    def netpoles(cv):                                # a net hung to dry between two poles
        cv.vline(3, 2, 28, WOOD[3]); cv.vline(4, 2, 28, WOOD[1])
        cv.vline(27, 4, 26, WOOD[3]); cv.vline(28, 4, 26, WOOD[1])
        for y in range(5, 22):
            sag = int(3 * math.sin((y - 5) / 17 * math.pi))
            for x in range(5, 27):
                if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                    cv.set(x, y + (sag if 8 < x < 24 else 0), CANVAS[0] if y % 2 else CANVAS[1])
        for x in range(6, 27, 4):
            cv.rect(x, 4 + (1 if 8 < x < 24 else 0), 2, 2, CANVAS[2])
        cv.ellipse(4, 30, 2, 1, WOOD[0]); cv.ellipse(28, 30, 2, 1, WOOD[0])
    prop('netpoles', netpoles, w=32, h=32, attr=['..', '#.'], pri=['11', '00'], prefer=4)

    def coral(cv):                                   # a bleached coral head left high and dry
        K.lit_ellipse(cv, 8, 10, 6, 5, [GRAN[1], GRAN[2], GRAN[3], GRAN[4], GRAN[5]])
        for (x, y) in ((5, 8), (8, 6), (11, 9), (7, 11), (10, 12)):
            cv.set(x, y, GRAN[1]); cv.set(x + 1, y, GRAN[2])
        cv.set(4, 4, GRAN[4]); cv.set(5, 5, GRAN[3]); cv.set(12, 4, GRAN[4]); cv.set(12, 5, GRAN[3])
    prop('reefhead', coral, out=W_OUT, prefer=2)

    def boulder(cv, big=False):                      # a wet boulder on the rock, lit upper left
        if big:
            K.lit_ellipse(cv, 8, 9, 7, 5.5, [COB[0], COB[1], COB[2], COB[3], COB[4]])
            cv.set(5, 6, COB[4]); cv.set(10, 11, COB[0])
        else:
            K.lit_ellipse(cv, 6, 10, 4.5, 3.5, [COB[0], COB[1], COB[2], COB[3]])
            K.lit_ellipse(cv, 12, 12, 2.5, 2, [COB[0], COB[1], COB[2]])
    prop('boulder', lambda cv: boulder(cv, True), out=F_OUT, prefer=1)
    prop('boulder2', boulder, attr=0, out=F_OUT, prefer=1)

    def pots(cv):                                    # wicker pots stacked, a rope through them
        for (x, y) in ((5, 10), (11, 11), (8, 5)):
            K.lit_ellipse(cv, x, y, 4, 4, [WOOD[1], WOOD[2], WOOD[3], WOOD[4]])
            cv.ellipse(x, y, 1.5, 1.5, WOOD[0])
            cv.set(x - 2, y - 1, WOOD[1]); cv.set(x + 2, y + 1, WOOD[1])
    prop('pots', pots, prefer=4)

    def baskets(cv):                                 # fish baskets, the catch under weed
        for (x, y) in ((5, 9), (11, 10)):
            K.lit_ellipse(cv, x, y, 4, 4, [WOOD[1], WOOD[2], WOOD[3], WOOD[4]])
            cv.ellipse(x, y - 1, 2.5, 1.8, LINEN); cv.set(x - 1, y - 2, CANVAS[0]); cv.set(x + 1, y - 1, OLIVE[0])
    prop('baskets', baskets, prefer=4)


def _cage_open(seed):
    c = cage_face(seed)
    for y in range(10, 32):
        for x in range(2, 14):
            if c.get(x, y) in IRON:
                c.set(x, y, GRAN[0])
    c.vline(1, 10, 22, IRON[3]); c.vline(2, 10, 22, IRON[2])
    return c


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    out = os.path.join(ROOT, 'build')
    specs = rooms()
    gp = [c for pal in [[(0, 0, 0)] * 16] + [list(p) + [(0, 0, 0)] * (16 - len(p)) for p in PALS] for c in pal]
    lut = np.array(gp[:128] + [(255, 0, 255)] * (128 - len(gp[:128])), dtype=np.uint8)
    for rn in (sys.argv[1:] or list(specs)):
        r = paint_room(specs[rn])
        a = lut[r['col'] % 128]
        img = Image.fromarray(a).resize((a.shape[1] * 2, a.shape[0] * 2), Image.NEAREST)
        img.save(os.path.join(out, f'room_{rn}.png'))
        d = ImageDraw.Draw(img, 'RGBA')
        rows, cells = room_cells(rn, specs[rn])
        for cy, row in enumerate(rows):
            for cx, ch in enumerate(row):
                nm = f'{rn}_{cx}_{cy}'
                if ch == 'p' and cells[nm][1] & SOLID:
                    d.rectangle((cx * 32, cy * 32, cx * 32 + 31, cy * 32 + 31), fill=(255, 0, 0, 60))
                d.rectangle((cx * 32, cy * 32, cx * 32 + 31, cy * 32 + 31), outline=(0, 0, 0, 50))
                if cy == 0:
                    d.text((cx * 32 + 2, 2), str(cx), fill=(255, 255, 0, 255))
            d.text((2, cy * 32 + 2), str(cy), fill=(255, 255, 0, 255))
        img.save(os.path.join(out, f'room_{rn}_dbg.png'))
        print(rn, 'saved', sum(r.count('p') for r in rows), 'painted cells')
