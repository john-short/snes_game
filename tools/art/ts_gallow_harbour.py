#!/usr/bin/env python3
"""Port Gallow's harbour floor, painted whole with the Veil kit like the town (early-art r4).

The map `gallow_harbour` is 48x16 cells. Rows 0-3 are the harbour wall seen from the floor, one tall
face under its coping (wall_face; early-art r5: the town's quay strip copied on top read as a seam),
with the stairs at x 8 and 24 and the ladder at 14. Rows 4-15 are the dry harbour: soft tidal mud with ripple
marks, a tide channel that still holds water and spreads into a pool by the brig, wet sheen along it,
the beached merchant brig, Osk's Gristle (big enough to have a door a person fits through), the
Admiralty launch with its two marines on the tow rope (NPC scale), boats hauled out, a wreck's ribs,
nets, pots and ropes in working clusters, chains slack from the wall rings.

Anchors the scripts and bots rely on (tools/maps/ch2.py, assets/scripts/ch2.evt g_init, play_ch2.py):
  the stairs up at x 8 and 24 (and the ladder at 14), rows 2-3; the Gristle's door GRISTLE_DOOR; Osk at
  8,9 (talked to from 9,9); Kell 6,11; the world-map dock 8,11; the kelp chest 46,13; the way out to the
  Flats x 18-30 on row 15, and in from it at 24,14.
  The Corvane scene (g_init): the launch LAUNCH cells (15-20, 5-7) are BG1 and `slide` hauls them off
  east, so no other BG1 art on rows 5-7 near it. Then `clear` copies ground over them: row 7 from the
  straight furrow cells 11-14 (x mod 4: the mud repeats every 64 px), rows 5/6 from the plain mud of rows
  9/10 (64 px down).
  The actors walk x 15-24 on rows 4-9 and up x 24: keep that open mud.
"""

import math
import os
import random
import sys
import json

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import vc_kit  # noqa: E402
from vc_kit import Scene, col, RGB, shade, to_tileset  # noqa: E402
from tileset import Tileset, SOLID, DOOR  # noqa: E402
import ts_gallow_town as G  # noqa: E402
import gallow_layout as GL  # noqa: E402
import ts_port as T  # noqa: E402

ROOT = G.ROOT
CW, CH = 48, 16
TOWN_DY = 22                     # harbour row 0 = town row 22
LAUNCH = (15, 5)                 # 6x3 cells
GRISTLE = (1, 6)                 # 6x4 cells
GRISTLE_DOOR = (4, 9)
BRIG = (30, 5)                   # 7x4 cells
C = 16

# murky harbour water, a little green from the weed
G.add_ramp('hwat', ['#1c2628', '#283a3c', '#36504e', '#4a6862', '#6e8c82', '#a6c0b2'])


def P(c):
    return c * C


# ---------------------------------------------------------------------------
# textures
# ---------------------------------------------------------------------------
def mud_tex(seed, w=64, h=64):
    """Tidal mud: soft blobs, a few broken ripple marks (a lit crest over a dark trough), wet specks.
    64 px square: four cells each way before it repeats."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 2, np.int32)
    for _ in range(68):                                  # low lit hummocks, a few damp hollows
        x, y, r = rnd.randrange(w), rnd.randrange(h), rnd.choice((1, 2, 2, 3))
        t = 3 if rnd.random() < 0.7 else 1
        for yy in range(y - r, y + r):
            for xx in range(x - r * 2, x + r * 2):
                if ((xx - x) / (2 * r)) ** 2 + ((yy - y) / r) ** 2 <= 1:
                    idx[yy % h, xx % w] = t
    for k, y0 in enumerate((5, 14, 24, 37, 46, 57)):                 # ripple marks, broken
        ph = rnd.random() * 6.28
        for x in range(w):
            if math.sin(x * 2 * math.pi / 64 * 2 + ph + k) < -0.1:
                continue
            y = int(round(y0 + 1.6 * math.sin(x * 2 * math.pi / 32 + ph)))
            idx[y % h, x] = 1
            if idx[(y - 1) % h, x] == 2:
                idx[(y - 1) % h, x] = 3
    for _ in range(52):
        x, y = rnd.randrange(w), rnd.randrange(h)
        idx[y, x] = 4
    return G.tex_from_idx('hmud', idx)


# ---------------------------------------------------------------------------
# pictures from the old port kit (palette canvases) as RGB
# ---------------------------------------------------------------------------
def canvas_rgb(c):
    a = np.zeros((c.h, c.w, 3), np.uint8)
    m = np.zeros((c.h, c.w), bool)
    for y in range(c.h):
        for x in range(c.w):
            q = c.px[y][x]
            if q % 16:
                a[y, x] = T._rgb(q)
                m[y, x] = True
    return a, m


def stamp(v, a, m, x0, y0, over=False):
    h, w = m.shape
    for y in range(h):
        for x in range(w):
            if m[y, x]:
                if over:
                    v.px(x0 + x, y0 + y, tuple(int(k) for k in a[y, x]), over=True)
                else:
                    v.mid[y0 + y, x0 + x] = a[y, x]
                    v.midm[y0 + y, x0 + x] = True


def small_marine(step, lean):
    """A marine from the side, facing left, leaning into the tow rope: slim, a head shorter than the
    old one (it was the field body at 1.4x the heroes' bulk). Palette canvas like ts_port's."""
    from pixel import Canvas
    c = Canvas(16, 24)
    S = c.set
    # shako cap with a peak forward
    for y in (2, 3, 4):
        for x in range(6, 11):
            S(x, y, T.TAR[0])
    S(7, 2, T.SAIL[1])                                   # badge
    S(4, 5, T.B_OUT); S(5, 5, T.B_OUT)                   # peak
    for x in range(6, 11):
        S(x, 5, T.B_OUT)
    # face
    for y in (6, 7, 8):
        for x in range(6, 10):
            S(x, y, T.BRICK[3] if x < 9 else T.BRICK[2])
    S(6, 7, T.B_OUT)                                     # eye
    S(10, 6, T.TAR[1]); S(10, 7, T.TAR[1])               # hair at the nape
    # coat: blue, white cross-belt, black waist belt
    for y in range(9, 16):
        for x in range(5, 11):
            S(x, y, T.SLATE[2] if x == 5 else T.SLATE[0] if x >= 10 else T.SLATE[1])
    for k in range(5):
        S(6 + k, 10 + k, T.SAIL[1])
    for x in range(5, 11):
        S(x, 14, T.TAR[0])
    # legs in white duck trousers, a stride
    fwd, back = ((4, 5), (9, 10)) if step == 0 else ((5, 6), (8, 9))
    for y in range(16, 22):
        for x in fwd:
            S(x - (1 if y > 19 else 0), y, T.SAIL[0])
        for x in back:
            S(x + (1 if y > 19 else 0), y, T.SAIL[0] if x == back[0] else T.PAPER[1])
    for x in (fwd[0] - 2, fwd[0] - 1, fwd[0]):
        S(x, 22, T.B_OUT)
    for x in (back[1], back[1] + 1, back[1] + 2):
        S(x, 22, T.B_OUT)
    out = Canvas(16, 24)
    for y in range(24):
        sh = int(round(lean * max(0, 13 - y) / 13))
        for x in range(16):
            q = c.px[y][x]
            if q:
                out.set(x - sh, y, q)
    return out


def launch_frames():
    """The launch picture (ts_port.launch_scene) with slim marines, bow east, as RGB frames."""
    old = T.marine_frame
    T.marine_frame = small_marine
    try:
        fr = {}
        for k in ((0, 0, 0), (1, 0, 0), (1, 1, 1), (0, 0, 2)):
            fr[k] = canvas_rgb(T.launch_scene(*k).flip_h())
    finally:
        T.marine_frame = old
    return fr


# ---------------------------------------------------------------------------
# painted props (RGB, on the mid layer)
# ---------------------------------------------------------------------------
def gristle(v, cx, cy):
    """Osk's Gristle: a stubby Varrin diving tender sat upright in the mud, 6x4 cells. Patched hull side
    with a teal stripe, a hatch door in her side a person fits through, a cabin with a porthole and a
    stovepipe, the diving helmet and its hose on deck, mud banked against her bilge."""
    x0, y0 = P(cx), P(cy)
    W, H = P(6), P(4)
    # shadow on the mud, east and south
    v.shadow_ellipse(x0 + W // 2 + 6, y0 + H - 4, W // 2 + 2, 6, 1)
    v._pending.append(('gristle_hull', x0, y0))


def _draw_gristle_hull(v, x0, y0):
    W = P(6)
    wd = lambda k: col('wood', k)
    tops = {}
    for x in range(3, W - 3):
        t = (x - W / 2) / (W / 2 - 3)
        top = int(30 + 7 * t ** 4)
        bot = int(61 - 5 * t ** 4)
        tops[x] = (top, bot)
        for y in range(top, bot):
            u = (y - top) / max(1, bot - top)
            k = 4 if u < 0.08 else 3 if u < 0.4 else 2 if u < 0.78 else 1
            if (y - top) % 5 == 4:
                k = max(0, k - 1)                            # strakes
            v.px(x0 + x, y0 + y, wd(k))
        v.px(x0 + x, y0 + top, col('gtar', 0))
        v.px(x0 + x, y0 + top + 1, wd(4))
        v.px(x0 + x, y0 + bot - 9, col('copp', 2)); v.px(x0 + x, y0 + bot - 8, col('copp', 1))   # teal stripe
        for y in range(bot - 3, bot):
            v.px(x0 + x, y0 + y, col('hmud', 1) if (x + y) % 3 else col('weed', 1))   # mud banked up
        v.px(x0 + x, y0 + bot, col('hmud', 0))
    for x in (3, W - 4):                                     # stem and stern posts
        top, bot = tops[x]
        for y in range(top - 3, bot - 3):
            v.px(x0 + x, y0 + y, col('gtar', 1))
    # patches, nailed
    for (px_, py_, pw, ph) in ((12, 38, 9, 7), (72, 41, 8, 6)):
        v.rect(x0 + px_, y0 + py_, pw, ph, wd(1))
        v.rect(x0 + px_ + 1, y0 + py_ + 1, pw - 2, ph - 2, wd(3))
        for (nx, ny) in ((px_ + 1, py_ + 1), (px_ + pw - 2, py_ + 1), (px_ + 1, py_ + ph - 2), (px_ + pw - 2, py_ + ph - 2)):
            v.px(x0 + nx, y0 + ny, col('gran', 1))
    # the cabin on deck
    cx0, cx1, cy0 = 24, 62, 12
    v.rect(x0 + cx0, y0 + cy0, cx1 - cx0, 20, wd(2))
    for x in range(cx0, cx1, 4):
        v.rect(x0 + x, y0 + cy0 + 2, 1, 18, wd(1))
    v.rect(x0 + cx0 - 2, y0 + cy0 - 4, cx1 - cx0 + 4, 4, wd(4))  # the roof, overhanging
    v.rect(x0 + cx0 - 2, y0 + cy0 - 1, cx1 - cx0 + 4, 1, wd(2))
    v.rect(x0 + cx0 - 2, y0 + cy0 - 5, cx1 - cx0 + 4, 1, col('gtar', 0))
    v.rect(x0 + cx0, y0 + cy0, 1, 20, wd(3))
    v.rect(x0 + cx1 - 1, y0 + cy0, 1, 20, wd(0))
    # porthole, lit from inside
    for (dx, dy) in ((0, -3), (1, -3), (2, -2), (3, -1), (3, 0), (3, 1), (2, 2), (1, 3), (0, 3), (-1, 3),
                     (-2, 2), (-3, 1), (-3, 0), (-3, -1), (-2, -2), (-1, -3)):
        v.px(x0 + 33 + dx, y0 + 21 + dy, col('gold', 1))
    v.rect(x0 + 31, y0 + 19, 5, 5, col('gold', 3))
    v.px(x0 + 31, y0 + 19, col('gold', 4))
    # stovepipe
    v.rect(x0 + 55, y0 + 0, 3, 8, col('gran', 2))
    v.rect(x0 + 55, y0 + 0, 1, 8, col('gran', 4))
    v.rect(x0 + 54, y0 + 0, 5, 1, col('gran', 1))
    # the diving helmet on deck and its hose looping to the cabin
    hx, hy = 76, 22
    for yy in range(-6, 7):
        for xx in range(-6, 7):
            if xx * xx + yy * yy <= 36:
                d = (xx + 2) ** 2 + (yy + 2) ** 2
                v.px(x0 + hx + xx, y0 + hy + yy, col('gold', 2) if d < 8 else col('gold', 1) if d < 30 else col('gold', 0))
    v.rect(x0 + hx - 2, y0 + hy - 1, 5, 4, col('glas', 1))
    v.px(x0 + hx - 2, y0 + hy - 1, col('glas', 2))
    v.rect(x0 + hx - 7, y0 + hy + 6, 15, 2, col('gold', 0))
    for k in range(16):
        v.px(x0 + 69 - k, y0 + 27 + int(round(2 * math.sin(k * 0.55))), col('gran', 1 if k % 2 else 3))
    # the hatch door in her side (the map's door cell is the bottom row, x 3 of the picture)
    dx0 = 49
    v.rect(x0 + dx0 - 1, y0 + 38, 16, 24, col('gtar', 0))
    for x in range(dx0, dx0 + 14):
        k = 2 if (x - dx0) % 4 else 1
        v.rect(x0 + x, y0 + 39, 1, 22, wd(k))
    v.rect(x0 + dx0, y0 + 39, 14, 1, wd(4))
    v.rect(x0 + dx0, y0 + 45, 14, 1, col('gran', 1))            # iron straps
    v.rect(x0 + dx0, y0 + 54, 14, 1, col('gran', 1))
    v.px(x0 + dx0 + 11, y0 + 50, col('gold', 3))
    # a step of planks up to it, sunk in the mud
    v.rect(x0 + dx0 - 2, y0 + 61, 18, 3, wd(3))
    v.rect(x0 + dx0 - 2, y0 + 61, 18, 1, wd(4))
    # a lantern hung by the door
    v.rect(x0 + dx0 + 17, y0 + 34, 1, 3, col('gran', 1))
    v.rect(x0 + dx0 + 15, y0 + 37, 5, 6, col('gtar', 0))
    v.rect(x0 + dx0 + 16, y0 + 38, 3, 4, col('gold', 3))
    # the name on the bow
    for k in range(0, 12, 2):
        v.px(x0 + 80 + k, y0 + 36, col('lime', 5))


def brig(v, cx, cy):
    """The merchant brig Merrow beached on the mud, 7x4 cells: side on, bow east with its raked stem and
    bowsprit, a square stern with lit windows, her masts struck to the lower yards with the sails furled,
    black wale and an ochre band of painted ports, copper sheathing sunk in the mud."""
    v.shadow_ellipse(P(cx) + 60, P(cy) + 60, 56, 6, 1)
    v._pending.append(('brig', P(cx), P(cy)))


def _draw_brig(v, x0, y0):
    L0, L1 = 6, 100                                       # stern, stem at the sheer
    wd = lambda k: col('wood', k)
    tops = {}
    for x in range(L0, L1 + 8):
        t = (x - L0) / (L1 - L0)
        top = 30 - 7 * max(0.0, t - 0.55) ** 2 * 5 - 3 * max(0.0, 0.12 - t) * 10
        bot = 60 - 26 * max(0.0, (t - 0.82) / 0.18) ** 1.6
        if t > 1:                                         # the stem, raked forward
            top = top + (t - 1) * 60
            bot = top + 3
        top, bot = int(round(top)), int(round(min(60, bot)))
        if bot <= top:
            continue
        tops[x] = top
        for y in range(top, bot):
            d = y - top
            if d < 2:
                c = wd(4)
            elif d < 5:
                c = col('gtar', 1 if d < 4 else 0)        # the black wale
            elif d < 10:
                c = col('ochr', 2 if d < 9 else 1)       # the ochre band
                if d >= 6 and (x - L0) % 13 in (4, 5, 6, 7) and 0.12 < t < 0.88:
                    c = col('gtar', 0) if d < 9 else col('ochr', 0)   # painted ports
            elif y >= bot - 6:
                c = col('copp', 1 if (x + y) % 4 else 2)   # copper sheathing
            else:
                k = 2 if (d - 10) % 4 else 1
                if d < 14:
                    k = 3
                c = wd(k)
            v.px(x0 + x, y0 + y, c)
        v.px(x0 + x, y0 + top - 1, col('gtar', 0))
        for y in range(bot - 3, bot + 1):                 # sunk in the mud
            if (x * 3 + y) % 4:
                v.px(x0 + x, y0 + y, col('hmud', 1 if y < bot else 0))
    # the rail and its stanchions
    for x in range(L0 + 2, L1 + 2):
        if x in tops:
            v.px(x0 + x, y0 + tops[x] - 5, wd(3))
            if (x - L0) % 6 == 0:
                for y in range(tops[x] - 4, tops[x] - 1):
                    v.px(x0 + x, y0 + y, wd(2))
    # the square stern: transom and lit windows
    v.rect(x0 + L0 - 2, y0 + 20, 3, 34, col('gtar', 1))
    v.rect(x0 + L0 - 2, y0 + 20, 1, 34, wd(3))
    for k in range(3):
        v.rect(x0 + L0 + 2 + k * 5, y0 + 21, 3, 4, col('gold', 3))
        v.px(x0 + L0 + 2 + k * 5, y0 + 21, col('gold', 4))
    v.rect(x0 + L0 + 1, y0 + 19, 16, 1, col('gtar', 0))
    # masts struck to the lower yards, sails furled on them
    for (mx, mh) in ((38, 26), (70, 28)):
        top = tops[mx] - 5
        for y in range(top - mh, top):
            v.px(x0 + mx, y0 + y, wd(3)); v.px(x0 + mx + 1, y0 + y, wd(1))
        v.rect(x0 + mx - 1, y0 + top - mh - 2, 4, 2, col('gtar', 1))          # the top
        yy = top - mh + 6
        v.rect(x0 + mx - 14, y0 + yy, 30, 1, wd(2))                         # the yard
        for k in range(26):
            sx = mx - 12 + k
            v.px(x0 + sx, y0 + yy + 1, col('lime', 5 if k % 5 else 4))
            v.px(x0 + sx, y0 + yy + 2, col('lime', 4 if k % 5 else 3))
            if 3 < k < 22:
                v.px(x0 + sx, y0 + yy + 3, col('lime', 3))
        for (dx, sy) in ((-13, 1), (14, 1)):                                 # shrouds to the rail
            for j in range(mh - 4):
                v.px(x0 + mx + int(dx * j / (mh - 4)), y0 + top - mh + 4 + j, col('gtar', 2) if j % 2 else col('wood', 1))
    # the bowsprit, up and out over the stem, a forestay back to the foremast
    for k in range(26):
        v.px(x0 + L1 + 2 + k, y0 + tops[L1] - 3 - k // 2, wd(3))
        v.px(x0 + L1 + 2 + k, y0 + tops[L1] - 2 - k // 2, wd(1))
    for k in range(40):
        v.px(x0 + 72 + k, y0 + 2 + int(k * 0.32), col('gtar', 2))
    # the name board at the quarter
    v.rect(x0 + 22, y0 + 40, 22, 6, col('gtar', 0))
    v.rect(x0 + 23, y0 + 41, 20, 4, wd(1))
    for k in range(0, 18, 3):
        v.rect(x0 + 24 + k, y0 + 42, 2, 2, col('lime', 5))
    # a ladder hung over her side
    for y in range(tops[60] - 1, 54):
        v.px(x0 + 58, y0 + y, col('ochr', 1)); v.px(x0 + 63, y0 + y, col('ochr', 1))
        if (y - tops[60]) % 4 == 0:
            v.rect(x0 + 58, y0 + y, 6, 1, wd(3))


def ribs(v, cx, cy, w=4):
    """What's left of an old smack: her keel and a row of ribs standing out of the mud, weed at their
    feet (w x 2 cells, solid)."""
    v.shadow_ellipse(P(cx) + P(w) // 2 + 4, P(cy) + 26, P(w) // 2, 4, 1)
    v._pending.append(('ribs', P(cx), P(cy), w))
    v.attr[cy:cy + 2, cx:cx + w] = SOLID


def _draw_ribs(v, x0, y0, w):
    W = P(w)
    base = y0 + 24
    for x in range(x0 + 4, x0 + W - 4):                     # the keel, half buried
        v.px(x, base + 1, col('wood', 1)); v.px(x, base, col('wood', 2))
        v.px(x, base + 2, col('gtar', 0))
    n = (W - 12) // 8
    for k in range(n + 1):
        x = x0 + 6 + k * 8
        u = k / n
        h = int(14 + 6 * math.sin(math.pi * u))            # tallest amidships
        lean = 2 if u > 0.5 else -2
        for j in range(h):
            yy = base - j
            xx = x + int(round(lean * (j / h) ** 2)) + int(round(3 * math.sin(j / h * 1.6)))
            v.px(xx, yy, col('wood', 3 if j > 2 else 2)); v.px(xx + 1, yy, col('wood', 1))
        v.px(x + lean + 1, base - h, col('wood', 4))
        v.px(x - 1, base + 1, col('weed', 2)); v.px(x + 2, base + 1, col('weed', 1)); v.px(x, base + 2, col('weed', 2))


def pile(v, x, y, h=18):
    """A mooring post driven into the mud: weathered timber, a weed collar, a rope round it."""
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 6, y + h + 1, 4, 2, 1)
    v._pending.append(('mpile', x, y, h))


def _draw_mpile(v, x, y, h):
    for yy in range(y, y + h):
        v.px(x + 2, yy, col('wood', 3)); v.px(x + 3, yy, col('wood', 2)); v.px(x + 4, yy, col('wood', 2))
        v.px(x + 5, yy, col('wood', 1))
    v.rect(x + 2, y, 4, 1, col('wood', 4))
    for yy in range(y + h - 5, y + h):
        v.px(x + 2, yy, col('weed', 2)); v.px(x + 3, yy, col('weed', 1)); v.px(x + 4, yy, col('weed', 1))
        v.px(x + 5, yy, col('weed', 0))
    v.rect(x + 1, y + 5, 6, 2, col('ochr', 2)); v.rect(x + 1, y + 6, 6, 1, col('ochr', 1))


def anchor(v, x, y):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 10, y + 13, 9, 2, 1)
    v._pending.append(('anchor', x, y))


def _draw_anchor(v, x, y):
    """A fouled anchor lying in the mud, shank across, one fluke up, rust and a turn of chain."""
    i = lambda k: col('gran', k)
    for k in range(16):
        v.px(x + 2 + k, y + 8, i(3)); v.px(x + 2 + k, y + 9, i(1))
    v.rect(x + 16, y + 6, 2, 6, i(2))                            # stock end
    for k in range(5):
        v.px(x + 1 + k, y + 8 - k, i(3)); v.px(x + 2 + k, y + 8 - k, i(1))   # fluke up
        v.px(x + 1 + k, y + 10 + k // 2, i(2))
    v.rect(x + 18, y + 7, 3, 3, i(1)); v.px(x + 19, y + 8, col('hmud', 2))   # ring
    for k in (4, 9, 13):
        v.px(x + k, y + 9, col('clay', 1))                       # rust
    for k in range(6):
        v.px(x + 21 + k, y + 9 + (k % 2), i(2 if k % 2 else 1))


def bucket(v, x, y):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 5, y + 10, 4, 2, 1)
    v._pending.append(('bucket', x, y))


def _draw_bucket(v, x, y):
    v.rect(x + 1, y + 2, 7, 7, col('wood', 2))
    v.rect(x + 1, y + 2, 1, 7, col('wood', 3))
    v.rect(x + 7, y + 2, 1, 7, col('wood', 1))
    v.rect(x + 1, y + 2, 7, 1, col('gtar', 0))
    v.rect(x + 2, y + 3, 5, 1, col('hwat', 2))
    v.rect(x + 1, y + 5, 7, 1, col('gran', 2))
    v.px(x + 0, y + 1, col('gran', 3)); v.px(x + 8, y + 1, col('gran', 3))
    for k in range(1, 8):
        v.px(x + k, y + 0 - (1 if 2 < k < 6 else 0), col('gran', 3))


def oars(v, x, y):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 14, y + 9, 12, 2, 1)
    v._pending.append(('oars', x, y))


def _draw_oars(v, x, y):
    for k, (dy, lit) in enumerate(((3, 4), (7, 3))):
        for j in range(26):
            v.px(x + 2 + j, y + dy + (j // 13), col('wood', lit if j % 9 else lit - 1))
        v.rect(x + 22, y + dy - 1 + 1, 7, 3, col('wood', lit - 1))
        v.rect(x + 22, y + dy - 1 + 1, 7, 1, col('wood', lit))


def gullbird(v, x, y, flip=False):
    v._pending.append(('gullbird', x, y, flip))


def _draw_gullbird(v, x, y, flip):
    s = -1 if flip else 1
    for (bx, by, c) in ((0, 0, col('lime', 6)), (1, 0, col('lime', 6)), (-1, 1, col('gold', 3)),
                        (0, 1, col('lime', 6)), (1, 1, col('lime', 5)), (1, 2, col('gran', 5)), (2, 2, col('gran', 5)),
                        (3, 2, col('gran', 4)), (4, 2, col('gtar', 0)), (1, 3, col('lime', 5)), (2, 3, col('lime', 5)),
                        (3, 3, col('gran', 4)), (1, 4, col('gold', 1)), (3, 4, col('gold', 1))):
        v.px(x + bx * s, y + by, c)


# ---------------------------------------------------------------------------
# the plan
# ---------------------------------------------------------------------------
def wall_face(v):
    """The harbour wall from below, rows 0-3: the coping's lit top and its overhang, ashlar courses getting
    darker and weedier toward the foot, the tide stain, mooring rings, the bollards' feet on the coping,
    the two stairs (8, 24) and the iron ladder (14) running the full height. Repeats every 32 px."""
    H = P(4)
    for x in range(v.w):
        v.base[0:2, x] = col('gran', 7 if x % 24 else 5)               # the coping's top
        v.base[2:6, x] = col('gran', 5 if x % 24 else 3)                # its face
        v.base[2, x] = col('gran', 6)
        v.base[6, x] = col('gran', 1)                                   # the overhang's shadow
        v.base[7, x] = col('gran', 2)
        for y in range(8, H):
            d = y - 8
            course = d // 8
            joint = d % 8 == 7 or (x + course * 12) % 24 == 0
            t = 4 if d < 14 else 3 if d < 26 else 2
            if joint:
                t -= 2
            c = col('gran', max(0, t))
            if d >= 30:                                                 # the old high-water stain
                c = col('weed', 2 if not joint else 0) if d < 36 else col('weed', 1 if not joint else 0)
            if d >= 46:
                c = col('weed', 0) if (x + y) % 3 else col('weed', 1)
            v.base[y, x] = c
        if (x % 32) in (3, 11, 12, 22, 29):                             # drips from the stain line
            for k in range(4 + (x % 32) % 5):
                v.base[8 + 36 + k, x] = col('weed', 0)
    for bx in (3, 11, 18, 29, 36, 43):                                  # the bollards' feet on the coping
        x0 = P(bx) + 5
        v.base[0:2, x0:x0 + 6] = col('gtar', 1)
        v.base[0, x0 + 1:x0 + 5] = col('gtar', 3)
        v.base[2, x0:x0 + 6] = col('gran', 3)
    for rx in (P(4) + 5, P(19) + 5, P(29) + 5, P(44) + 5):              # mooring rings
        y0 = 22
        v.base[y0, rx:rx + 5] = col('gran', 6); v.base[y0 + 5, rx:rx + 5] = col('gran', 1)
        v.base[y0 + 1:y0 + 5, rx - 1] = col('gran', 6); v.base[y0 + 1:y0 + 5, rx + 5] = col('gran', 1)
        v.base[y0 - 3:y0, rx + 2] = col('gran', 2)
    for sx in (8, 24):                                                  # the stairs, full height
        x0 = P(sx)
        for y in range(0, H):
            d = y % 5
            t = 7 if d == 0 else 5 if d < 3 else 4
            if y > 40:
                t -= 1
            v.base[y, x0 + 1:x0 + 15] = col('gran', t)
        v.base[0:H, x0] = col('gran', 6); v.base[0:H, x0 + 15] = col('gran', 1)
    lx = P(14) + 4                                                      # the iron ladder
    for y in range(0, H):
        v.base[y, lx] = col('iron', 2); v.base[y, lx + 7] = col('iron', 1)
        if y % 4 == 0:
            v.base[y, lx:lx + 8] = col('iron', 1)
    v.attr[0:4, :] = SOLID
    for x in (8, 14, 24):
        v.attr[0:4, x] = 0


def channel_mask(v):
    """The tide channel: in from the south edge, winding north-east into a pool by the brig. Returns
    the signed distance (px, negative in the water)."""
    yy, xx = np.mgrid[0:v.h, 0:v.w].astype(np.float32)
    pts = [(P(35) + 6, P(16) + 10), (P(34) - 2, P(14)), (P(35) + 4, P(12)), (P(38), P(10) + 12)]
    d = np.full((v.h, v.w), 1e9, np.float32)
    n = 60
    for i in range(n + 1):
        t = i / n
        bx = sum(p[0] * k for p, k in zip(pts, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)))
        by = sum(p[1] * k for p, k in zip(pts, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)))
        r = 11 - 5 * t + 1.2 * math.sin(t * 13)
        d = np.minimum(d, np.hypot(xx - bx, (yy - by) * 1.15) - r)
    # the pool
    pcx, pcy = P(41) + 6, P(10) + 6
    ang = np.arctan2(yy - pcy, xx - pcx)
    rr = 1 + 0.08 * np.sin(ang * 3 + 0.6) + 0.05 * np.sin(ang * 5 + 2.0)
    dp = (np.hypot((xx - pcx) / 52, (yy - pcy) / 21) - rr) * 21
    d = np.minimum(d, dp)
    d[:P(4) + 8] = 99
    return d


def layout(v):
    for fn in ('creels', 'coil', 'net_heap', 'dinghy', 'keel_up'):
        setattr(type(v), '_draw_' + fn, (lambda f: (lambda self, *a: f(self, *a)))(getattr(GL, '_draw_' + fn)))
    for fn in ('brig', 'gristle_hull', 'ribs', 'mpile', 'anchor', 'bucket', 'oars', 'gullbird'):
        setattr(type(v), '_draw_' + fn, (lambda f: (lambda self, *a: f(self, *a)))(globals()['_draw_' + fn]))
    rnd = random.Random(77)

    # ---- rows 0-3: the harbour wall seen from the floor, one tall face under its coping (early-art r5: the
    # town's quay strip copied on top read as a dark slab stacked on the wall) ----
    wall_face(v)

    # ---- the mud ----
    v.fill_tex(0, P(4), v.w, v.h - P(4), mud_tex(13))
    yy, xx = np.mgrid[0:v.h, 0:v.w]
    # wet, dark mud at the foot of the wall (64-px repeat): the wall's shadow and the last of the tide
    foot = P(4) + 3 + np.round(1.5 * np.sin(xx * 2 * math.pi / 64 + 0.4) + np.sin(xx * 2 * math.pi / 32))
    m = (yy >= P(4)) & (yy < foot)
    v.base[m] = shade(col('hmud', 1), 1)
    m2 = (yy >= foot) & (yy < foot + 3) & ((xx + yy) % 2 == 0)
    for y_, x_ in zip(*np.nonzero(m2)):
        v.base[y_, x_] = shade(tuple(int(k) for k in v.base[y_, x_]), 1)
    for x_ in range(0, v.w):
        if x_ % 32 in (2, 3, 9, 17, 18, 19, 26):                # weed tufts at the foot
            v.base[P(4), x_] = col('weed', 1)
            if x_ % 32 in (3, 18):
                v.base[P(4) + 1, x_] = col('weed', 2)

    # ---- chains from the wall rings, slack on the mud ----
    for k, rx in enumerate((P(4) + 7, P(19) + 7, P(29) + 7, P(44) + 7)):
        if rx // C in (8, 14, 24):
            continue
        for y in range(28, P(4) + 2):
            v.base[y, rx] = col('gran', 3 if y % 2 else 1)
        sx = 1 if k % 2 else -1
        for j in range(14 + k * 3):
            x_ = rx + sx * j
            y_ = P(4) + 2 + int(round(2.2 * math.sin(j / (14 + k * 3) * math.pi)))
            v.base[y_, x_] = col('gran', 3 if j % 2 else 1)
            v.base[y_ + 1, x_] = col('hmud', 0)

    # ---- the tide channel and pool ----
    d = channel_mask(v)
    wet_r = 16                                                # r5: a wider wet band by the channel
    noise = np.random.RandomState(5).rand(v.h, v.w)
    # sheen: a step darker within the margin, checker-softened at its edge, a few sky glints
    sheen = (d > 0) & (d < wet_r)
    for y_, x_ in zip(*np.nonzero(sheen)):
        dd = d[y_, x_]
        if dd < wet_r - 5 or (dd < wet_r - 2 and (x_ + y_) % 2 == 0) or (x_ % 2 == 0 and y_ % 2 == 0):
            c = tuple(int(k) for k in v.base[y_, x_])
            v.base[y_, x_] = shade(c, 2 if dd < 3.5 else 1)
        if dd < 8 and noise[y_, x_] < 0.04:
            v.base[y_, x_] = col('hwat', 3)
    water = d <= 0
    for y_, x_ in zip(*np.nonzero(water)):
        e = -d[y_, x_]
        # the near (south) bank lit, the far (north) bank in its own shadow
        up = d[max(0, y_ - 3), x_] > 0
        if e < 1.5:
            c = col('hwat', 0) if up else col('hwat', 3)
        elif e < 3.5:
            c = col('hwat', 2) if not up else col('hwat', 1)
        elif e < 7:
            c = col('hwat', 2)
        else:
            c = col('hwat', 1)
        v.base[y_, x_] = c
    # reflections: short horizontal glints, a little brighter toward the open (south) end
    for _ in range(70):
        ys, xs = np.nonzero(water & (d < -3))
        i = rnd.randrange(len(ys))
        y_, x_ = int(ys[i]), int(xs[i])
        ln = rnd.choice((2, 3, 3, 4, 6))
        cc = col('hwat', 4) if rnd.random() < 0.75 else col('hwat', 5)
        for k in range(ln):
            if water[y_, x_ + k] and d[y_, x_ + k] < -2:
                v.base[y_, x_ + k] = cc
    # weed and shells strung along the banks (not a stamped squiggle: they follow the edge)
    edge = (d > 1) & (d < 3)
    for y_, x_ in zip(*np.nonzero(edge)):
        r_ = noise[y_, x_]
        if r_ < 0.10:
            v.base[y_, x_] = col('weed', 2 if r_ < 0.04 else 1)
        elif r_ > 0.985:
            v.base[y_, x_] = col('lime', 5)
    for cy in range(4, CH):
        for cx in range(CW):
            if water[P(cy):P(cy) + C, P(cx):P(cx) + C].mean() > 0.30:
                v.attr[cy, cx] = SOLID

    # ---- rills: the last of the water draining over the mud to the channel (r5: break the even spots) ----
    gy_, gx_ = np.gradient(np.minimum(d, 400.0))
    for (sx, sy, seed) in ((P(26), P(9), 1), (P(30), P(14) + 6, 2), (P(44), P(13) + 8, 3), (P(46), P(8), 4),
                           (P(22), P(13), 5), (P(37) + 8, P(5) + 12, 6)):
        r3 = random.Random(seed)
        x_, y_ = float(sx), float(sy)
        ph = r3.random() * 6
        for k in range(400):
            ix, iy = int(x_), int(y_)
            if not (P(4) < iy < v.h - 1 and 0 < ix < v.w - 1) or d[iy, ix] < 1:
                break
            gxv, gyv = -gx_[iy, ix], -gy_[iy, ix]
            ln = math.hypot(gxv, gyv) or 1
            wob = math.sin(k * 0.25 + ph) * 0.8
            x_ += gxv / ln + wob * (-gyv / ln)
            y_ += gyv / ln + wob * (gxv / ln)
            jx, jy = int(round(x_)), int(round(y_))
            if 0 < jx < v.w and P(4) < jy < v.h - 1 and d[jy, jx] > 1:
                for ox in (0, 1):                          # a soft two-pixel groove, wetter downstream
                    v.base[jy, jx + ox] = col('hwat', 2) if k > 60 and ox == 0 else col('hmud', 1)
                    v.base[jy + 1, jx + ox] = shade(col('hmud', 2), 1)
                    if v.base[jy - 1, jx + ox].tolist() != list(col('hmud', 1)):
                        v.base[jy - 1, jx + ox] = col('hmud', 3)
    # keel ruts: the rowing boat run down to the water
    for off in (-5, 5):
        for k in range(46):
            x_ = P(39) + 6 - k * 0.35
            y_ = P(13) + 14 + off * 0.3 - k * 0.0 + k * 0.05
            jx, jy = int(round(x_ - k * 0.6)), int(round(y_ + off))
            if d[jy, jx] > 1:
                v.base[jy, jx] = col('hmud', 1)
                v.base[jy + 1, jx] = shade(col('hmud', 2), 1)
                v.base[jy - 1, jx] = col('hmud', 3)

    # ---- duckboards: a plank walk laid over the mud from the stair foot out the south edge to the Flats
    # (playtest p04: the whole bottom edge looked the same, the way out did not read). Whole tiles on the
    # 8-px grid, so every board tile is the same tile (the harbour's 1024 tiles are nearly all used) ----
    for y0 in range(P(4), v.h, 8):
        for y in range(y0, y0 + 8):
            for x in range(P(23), P(26)):
                c = col('wood', 2) if y == y0 else col('hmud', 0) if y == y0 + 7 else \
                    col('wood', 0) if y == y0 + 6 else col('wood', 1)       # weathered, not new timber
                if x % 8 == 3 and y in (y0 + 2, y0 + 4):
                    c = col('gran', 1)                       # nail heads
                if x % 16 == 0 and y0 <= y < y0 + 7:
                    c = col('wood', 0)                       # the joint between boards
                v.base[y, x] = c
    # ---- small puddles left in the mud, each its own shape ----
    for (px_, py_, rx, ry, sd) in ((P(12) + 4, P(11) + 8, 10, 4, 1), (P(21) + 2, P(12) + 9, 7, 3, 2),
                                   (P(4) + 8, P(14) + 6, 12, 4, 3), (P(44) + 2, P(7) + 9, 8, 3, 4),
                                   (P(27) + 8, P(10) + 9, 6, 2, 5)):
        r2 = random.Random(sd)
        k1, k2 = r2.random() * 6, r2.random() * 6
        for y_ in range(py_ - ry - 2, py_ + ry + 3):
            for x_ in range(px_ - rx - 3, px_ + rx + 4):
                a = math.atan2(y_ - py_, (x_ - px_) * ry / rx)
                rr = 1 + 0.18 * math.sin(a * 2 + k1) + 0.1 * math.sin(a * 3 + k2)
                q = ((x_ - px_) / rx) ** 2 + ((y_ - py_) / ry) ** 2
                if q <= rr * rr:
                    top = ((x_ - px_) / rx) ** 2 + ((y_ - 1 - py_) / ry) ** 2 > rr * rr
                    v.base[y_, x_] = col('hwat', 0) if top else col('hwat', 4) if r2.random() < 0.08 else col('hwat', 2)
                elif q <= (rr * 1.35) ** 2 and (x_ + y_) % 2 == 0:
                    v.base[y_, x_] = shade(tuple(int(k) for k in v.base[y_, x_]), 1)

    # ---- the launch's furrow (ground, BG2): from the wall foot by the stair, curving east onto row 7,
    # straight from x 11 on under the launch (the scene copies cells 11-14 of row 7 east after it) ----
    ya, yb = P(7) + 5, P(7) + 11

    def groove(x, y):
        x, y = int(round(x)), int(round(y))
        v.base[y - 2, x] = col('hmud', 3)
        v.base[y - 1, x] = col('hmud', 0)
        v.base[y, x] = col('hmud', 1)
        v.base[y + 1, x] = shade(col('hmud', 2), 1) if (x + y) % 2 else col('hmud', 1)
    pts = [(P(9) + 6, P(4) + 4), (P(9) + 12, P(6) + 4), (P(10) + 4, P(7) + 8), (P(11), P(7) + 8)]
    n = 200
    for i in range(n + 1):
        t = i / n
        bx = sum(p[0] * k for p, k in zip(pts, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)))
        by = sum(p[1] * k for p, k in zip(pts, ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)))
        dx = 3 * ((1 - t) ** 2 * (pts[1][0] - pts[0][0]) + 2 * t * (1 - t) * (pts[2][0] - pts[1][0]) + t * t * (pts[3][0] - pts[2][0]))
        dy = 3 * ((1 - t) ** 2 * (pts[1][1] - pts[0][1]) + 2 * t * (1 - t) * (pts[2][1] - pts[1][1]) + t * t * (pts[3][1] - pts[2][1]))
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        g = 3.0
        if bx < P(11) - 1:
            groove(bx - nx * g, by - ny * g); groove(bx + nx * g, by + ny * g)
    for x in range(P(11), P(21)):
        groove(x, ya); groove(x, yb)

    # ---- the launch and its rope team (BG1; slid away in the Corvane scene) ----
    fr = launch_frames()
    lx, ly = P(LAUNCH[0]), P(LAUNCH[1])
    rope = [(cx, cy) for cy in range(3) for cx in range(4, 6)]
    lamp, flag = [(2, 0)], [(0, 0)]
    animated = set(rope + lamp + flag)
    a0, m0 = fr[(0, 0, 0)]
    m0s = m0.copy()
    for (cx, cy) in animated:
        m0s[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = False
    stamp(v, a0, m0s, lx, ly)
    v.attr[LAUNCH[1]:LAUNCH[1] + 3, LAUNCH[0]:LAUNCH[0] + 6] = SOLID

    def anim(cells, keys, period, name):
        def draw(f):
            a, m = fr[keys[f]]
            mm = np.zeros_like(m)
            for (cx, cy) in cells:
                mm[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = m[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16]
            stamp(v, a, mm, lx, ly, over=True)
        TV.add_anim(v, name, [(LAUNCH[0] + cx, LAUNCH[1] + cy) for (cx, cy) in cells], len(keys), period, draw)
    anim(rope, [(0, 0, 0), (1, 0, 0)], 40, 'rope')        # a slow heave: at 18 f it read as walking on the spot (p03)
    anim(lamp, [(0, 0, 0), (1, 1, 1)], 7, 'lamp')
    anim(flag, [(0, 0, 0), (0, 0, 2)], 11, 'flag')

    # ---- the brig, beached and heeled, clear of the wall ----
    brig(v, *BRIG)
    v.attr[BRIG[1] + 1:BRIG[1] + 4, BRIG[0]:BRIG[0] + 7] = SOLID
    pile(v, P(37) + 4, P(8))                                # her stern line to a post by the pool
    v.attr[8, 37] = SOLID

    # ---- the Gristle, Osk's home, by the west stair ----
    gristle(v, *GRISTLE)
    gx, gy = GRISTLE
    v.attr[gy + 1:gy + 4, gx:gx + 6] = SOLID
    v.attr[GRISTLE_DOOR[1], GRISTLE_DOOR[0]] = DOOR
    pile(v, P(7) + 8, P(6) + 2)                            # her mooring post, the line slack to her bow
    for j in range(14):
        v.base[P(6) + 10 + int(round(2 * math.sin(j / 14 * math.pi))), P(7) - 6 + j] = col('ochr', 1)
    v.attr[6, 7] = SOLID
    # Osk's working corner: creels stacked, a coil, a bucket, oars by the hatch
    GL.pots_stack(v, P(0), P(10), 2)
    v.attr[10, 0:2] = SOLID
    GL.coil(v, P(2), P(10) + 2)
    bucket(v, P(3) + 4, P(10) + 4)
    v.attr[10, 2:4] = SOLID

    # ---- boats hauled out, a wreck, gear in clusters ----
    GL.dinghy(v, 39, 13)                                    # a rowing boat drawn up by the pool
    pile(v, P(38) + 0, P(12) - 2, 16)
    v.attr[12, 38] = SOLID
    oars(v, P(43) + 0, P(13) + 2)
    v.attr[13, 43:45] = SOLID
    GL.keel_up(v, 40, 5, 3)                                 # a boat turned over for tarring
    v.attr[5:7, 40:43] = SOLID
    anchor(v, P(45), P(5) + 4)
    v.attr[5, 45:47] = SOLID
    ribs(v, 27, 12, 4)                                      # the old smack's bones
    GL.net_heap(v, 31, 10)                                  # nets and pots on the channel's west bank
    GL.pots_stack(v, P(29), P(9) + 6, 2)
    v.attr[10, 29:31] = SOLID
    c, att = T.hulk()                                       # a fishing smack capsized, keel up
    a, m = canvas_rgb(c)
    stamp(v, a, m, P(9), P(13))
    v.attr[13:15, 9:14] = SOLID
    GL.coil(v, P(14) + 4, P(14))
    v.attr[14, 14] = SOLID
    GL.net_heap(v, 2, 15)
    # gulls by the water
    gullbird(v, P(36) + 2, P(9) + 3)
    gullbird(v, P(43) + 8, P(11) + 10, flip=True)
    gullbird(v, P(33) + 4, P(14) + 2)

    v.flush()


import ts_veil_city as TV  # noqa: E402


def new_scene():
    v = G.Gallow()
    Scene.__init__(v, CW, CH)
    v.solid_px = np.zeros((v.h, v.w), bool)
    v.chimneys = []
    v._pending = []
    return v


def paint():
    v = new_scene()
    layout(v)
    allowed = G.ALLOWED
    G.ALLOWED = allowed + ('hwat', 'copp')
    try:
        G.quantize(v)
    finally:
        G.ALLOWED = allowed
    return v


_PAINT = {}


def painted():
    if 'v' not in _PAINT:
        _PAINT['v'] = paint()
    return _PAINT['v']


def build_harbour(outdir=None, name='gallow_harbour'):
    v = painted()
    ts = Tileset(name)
    grid, pals = to_tileset(v, ts, 'gh')
    # the launch's animated cells sit under the actors (BG1 without priority), as its static cells do
    for nm, mt in ts.metatiles.items():
        if nm.startswith('gh_a'):
            mt[1] = [e & ~0x2000 for e in mt[1]]
    ts.add('void', G._blank(), attr=SOLID)
    try:
        from PIL import Image
        Image.fromarray(ts.shown).save(os.path.join(ROOT, 'build', f'room_{name}_snes.png'))
    except Exception:
        pass
    if outdir:
        ts.build(outdir)
        json.dump({'grid': grid}, open(os.path.join(outdir, f'{name}_city.json'), 'w'))
    ts.grid = grid
    return ts


def preview(path=None):
    from PIL import Image
    v = painted()
    img = v.base.copy()
    img[v.midm] = v.mid[v.midm]
    img[v.ovm] = v.over[v.ovm]
    path = path or os.path.join(ROOT, 'build', 'room_gallow_harbour.png')
    Image.fromarray(img).save(path)
    dbg = img.copy()
    for cy in range(CH):
        for cx in range(CW):
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            if v.attr[cy, cx] & DOOR:
                dbg[sl] = (dbg[sl] * 0.6 + np.array([0, 120, 0]) * 0.4).astype(np.uint8)
            elif v.attr[cy, cx] & SOLID:
                dbg[sl] = (dbg[sl] * 0.6 + np.array([120, 0, 0]) * 0.4).astype(np.uint8)
    dbg[::16, :] = dbg[::16, :] // 2
    dbg[:, ::16] = dbg[:, ::16] // 2
    Image.fromarray(dbg).save(path.replace('.png', '_dbg.png'))
    return v


if __name__ == '__main__':
    import time
    t = time.time()
    if len(sys.argv) > 1 and sys.argv[1] == 'build':
        build_harbour(os.path.join(ROOT, 'build', 'gfx'))
    else:
        preview()
    print(f'{time.time() - t:.1f}s')
