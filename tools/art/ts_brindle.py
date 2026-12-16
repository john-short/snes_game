"""Brindle, Mira's fishing village, painted whole (early-art r3: "split and paint whole like Veil").

The village and its drained bay are painted at pixel level in true colour on one 48x40-cell scene
with the Veil kit (vc_kit.py, ts_veil_city.Veil), then cut into two maps with a tileset each:

  brindle      rows 0-22: the woods, the headland and the lighthouse, the cottages round the
               cobbled square, the lower lane and the sea wall's coping. Door cells are where the
               old cell-kit village had them, so interiors, scripts and bots keep their numbers.
  brindle_bay  rows 20-39 (map y = scene y - BAY_DY): the sea wall's face, the beach, the stone
               jetty with its bell and bollards, the pier and the drained seabed with its boats.

Three stairs go down through the sea wall (STAIRS); their cells in row 22 are warps both ways.

Key light: morning sun from the upper left (STYLE_GUIDE: light from the upper left, shadows
down-right). Ground below 0.35 saturation; checker dither only in 1-4 px transition bands.
Budget: every ground texture is world-periodic (32 or 64 px) so plain ground repeats as whole
cells; props on the mid layer are snapped to 8 px.
"""

import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import vc_kit  # noqa: E402
from vc_kit import Scene, col, RGB, shade, to_tileset, q15, hx, STEP  # noqa: E402
import ts_veil_city as V  # noqa: E402
from ts_veil_city import Veil, setts_tex, grass_tex, mud_tex, tex_from_idx, wall_col  # noqa: E402
import veil_layout as VL  # noqa: E402
from tileset import Tileset, SOLID, DOOR, ENCOUNT  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CW, CH = 48, 40
C = 16
WINDOWS = {'brindle': (0, 23), 'brindle_bay': (20, 37)}
BAY_DY = WINDOWS['brindle_bay'][0]          # brindle_bay y = scene y - BAY_DY
WALL_ROW = 22                               # the sea wall (its stairs are the warp cells)
STAIRS = (6, 19, 20, 40)                    # stair columns through the sea wall
DOORS = {'tolle_1f': (7, 7), 'chapel': (15, 6), 'inn': (25, 7), 'house_a': (5, 16),
         'house_b': (14, 17), 'shop': (29, 16), 'lh_base': (41, 7), 'net': (36, 17)}
MARKER = (37, 7)                            # Liss Tolle's memorial stone on the headland

# extra ramps (warm and grey-green, low saturation: STYLE_GUIDE ground < 0.35)
EXTRA = {
    'sand': ['#5e5246', '#7a6c5a', '#988870', '#b4a486', '#cdbf9e', '#e2d6b6'],
    'thatch': ['#46382a', '#665238', '#866c48', '#a68a5a', '#c2a874'],
    'tar': ['#1e1a1c', '#2e2826', '#433a34', '#5a4e44'],
    'leaf': ['#1e2a24', '#2a3a2c', '#384c34', '#4a5e3c', '#607446', '#7c8c56'],
    'wetm': ['#2e2624', '#3e3430', '#52463e', '#685a4c'],
    'sky': ['#5a7088', '#7e98ac', '#a8bcc8', '#d0dce0'],
    'thrift': ['#8c5a66', '#c08294', '#e0b4bc'],
    'silt': ['#352e27', '#4a4236', '#5f5646', '#766c59', '#8e846e', '#a89d86'],   # wet seabed: warm brown-grey mud (r5: blue-grey read as sea)
    'pool': ['#4a5250', '#5f6a66', '#7c8780', '#a2aaa0'],   # puddle water: sky in a muddy film, not hard blue
}
for _k, _v in EXTRA.items():
    RGB[_k] = [q15(hx(c)) for c in _v]
    for _i, _c in enumerate(RGB[_k]):
        STEP.setdefault(_c, (_k, _i))
V.MAT_RAMP['thatch'] = 'thatch'
V.WALL_RAMP['stone'] = 'ston'


def P(c):
    return int(round(c * C))


# ---------------------------------------------------------------------------
# periodic textures
# ---------------------------------------------------------------------------
def earth_tex(seed=19, w=32, h=32):
    """Packed earth for the lanes: two close tones, pebbles with a lit top, a faint rut."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 3, np.int32)
    for _ in range(w * h // 40):
        x, y = rnd.randrange(w), rnd.randrange(h)
        idx[y, x] = rnd.choice((2, 2, 4))
    for _ in range(max(2, w * h // 110)):                                  # pebbles
        x, y = rnd.randrange(w), rnd.randrange(h)
        idx[y, x] = 4
        idx[(y + 1) % h, x] = 1
        idx[(y + 1) % h, (x + 1) % w] = 2
    return tex_from_idx('mud', idx)


def grass16(seed=17, w=16, h=16):
    """Grass with a 16-px period (every edge through it then repeats every cell): sparse lit tufts."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 3, np.int32)
    for _ in range(14):
        x, y = rnd.randrange(w), rnd.randrange(h)
        t = rnd.choice((2, 2, 4, 4, 5))
        idx[y, x] = t
        idx[(y + 1) % h, x] = 2 if t >= 4 else 1
        if t == 5:
            idx[(y - 1) % h, x] = 4
    return tex_from_idx('grass', idx)


def canopy_tex(seed=23, w=32, h=32):
    """The inside of a wood: overlapping leaf clumps, each lit on its upper left (period 32)."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 1, np.int32)
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(16):
        cx, cy, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(4.5, 7.5)
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                dx, dy = xx - cx - ox, yy - cy - oy
                d = (dx * dx + dy * dy) / (r * r)
                m = d <= 1
                l = (dx + dy * 1.2) / r
                v = np.where(l < -0.55, 4, np.where(l < 0.1, 3, np.where(l < 0.6, 2, 1)))
                idx[m] = v[m]
                rim = (d > 1) & (d <= 1.35) & (dx + dy > 0)
                idx[rim] = 0
    return tex_from_idx('leaf', idx)


def sand_tex(seed=29, w=32, h=32):
    rnd = random.Random(seed)
    idx = np.full((h, w), 3, np.int32)
    for _ in range(60):
        idx[rnd.randrange(h), rnd.randrange(w)] = rnd.choice((2, 4, 4))
    for _ in range(5):                                  # a shell or a pebble
        x, y = rnd.randrange(w), rnd.randrange(h)
        idx[y, x] = 5
        idx[(y + 1) % h, x] = 1
    return tex_from_idx('sand', idx)


def flags_worn_tex(seed=31, w=32, h=32):
    """The jetty: big granite flags, worn hollow in the middle, joints dark, a lit top-left lip."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 0, np.int32)
    for (x0, y0, sw, sh) in ((0, 0, 20, 12), (20, 0, 12, 12), (0, 12, 12, 10), (12, 12, 20, 10),
                             (0, 22, 16, 10), (16, 22, 16, 10)):
        t = rnd.choice((1, 2, 2))
        idx[y0:y0 + sh - 1, x0:x0 + sw - 1] = t
        idx[y0, x0:x0 + sw - 1] = t + 1
        idx[y0:y0 + sh - 1, x0] = t + 1
        cx, cy = x0 + sw // 2, y0 + sh // 2                # worn hollow
        idx[cy - 1:cy + 2, cx - 3:cx + 3] = t - 1 if t > 2 else t
        for _ in range(3):
            idx[y0 + rnd.randrange(1, sh - 2), x0 + rnd.randrange(1, sw - 2)] = t - 1
    return tex_from_idx('ston', idx)


def bay_tex():
    """The drained bay's ground: wet brown-grey mud (32 px, world-periodic), mottled in two tones,
    with worm casts, shell grit and a few wet sheen streaks. Ripple marks are kept to the low-water
    band (damp()). Early-art r4: the Flats crack block greyed read as desert; r5: blue-grey ripples
    everywhere read as open sea."""
    a = np.zeros((32, 32, 3), np.uint8)
    yy, xx = np.indices((32, 32))
    mot = (np.sin(TAU * xx / 32 + 0.9 * np.sin(TAU * yy / 32)) * np.sin(TAU * yy / 32 + 0.8 * np.sin(TAU * xx / 32))
           )
    v = np.full((32, 32), 2, np.int32)
    v[mot > 0.95] = 3                                   # a few soft raised patches, no stripes
    v[mot < -0.95] = 1
    for y in range(32):
        for x in range(32):
            a[y, x] = col('silt', int(v[y, x]))
    # worm casts: little coils, a pale top and a dark hole beside them
    for (cx, cy) in ((6, 5), (21, 20)):
        for (dx, dy, k) in ((0, 0, 4), (1, 0, 4), (2, 1, 3), (1, 1, 3), (0, 1, 3), (-1, 1, 3)):
            a[(cy + dy) % 32, (cx + dx) % 32] = col('silt', k)
        a[(cy + 2) % 32, (cx + 3) % 32] = col('silt', 0)
    # shell grit: pale specks
    for (x, y) in ((15, 3), (9, 19), (24, 22)):
        a[y, x] = col('sand', 4)
    # wet sheen: short pale streaks along the light
    for (x, y, n) in ((17, 8, 3),):
        for k in range(n):
            a[y, (x + k) % 32] = col('silt', 4)
    return a


def thatch_idx(w=32, h=16, seed=37):
    """Thatch: short straw strokes in combed rows, steps 1-3 (roof() adds the plane's light)."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 2, np.int32)
    for x in range(w):
        for y in range(h):
            if (x * 7 + y * 3 + (x // 3) * 5) % 9 == 0:
                idx[y, x] = 1
            elif (x + y * 2) % 11 == 0:
                idx[y, x] = 3
    for y in range(0, h, 8):                            # the combed course lines
        for x in range(w):
            if rnd.random() < 0.6:
                idx[y, x] = 1
    return idx


# ---------------------------------------------------------------------------
# the painter
# ---------------------------------------------------------------------------
class Brindle(Veil):
    def __init__(self):
        Scene.__init__(self, CW, CH)
        self.rnd = random.Random(4417)
        self.tex = {
            'grass': grass16(17), 'earth': earth_tex(19, 16, 16), 'canopy': canopy_tex(23),
            'setts': setts_tex(5), 'sand': sand_tex(29), 'flags': flags_worn_tex(31),
            'mud': bay_tex(), 'granite': V.granite_tex(11),
        }
        self.roof_tex = {m: V.roof_idx(m, 32, 16, 31 + i) for i, m in enumerate(('slate', 'clay', 'copper', 'lead'))}
        self.roof_tex['thatch'] = thatch_idx()
        self.wall_tex = V.wall_idx(16, 16, 41)
        self.solid_px = np.zeros((self.h, self.w), bool)
        self.chimneys = []
        self._pending = []
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        self.yy, self.xx = yy, xx

    def fill(self, mask, kind):
        self.fill_tex(0, 0, self.w, self.h, self.tex[kind], mask)

    def solid_cells(self, mask, frac=0.4, a=SOLID):
        """Cells whose area is at least frac covered by mask become solid."""
        cov = mask.reshape(self.ch, C, self.cw, C).mean(axis=(1, 3))
        self.attr[cov >= frac] |= a

    def flush(self):
        self.apply_shadow()
        ramps = {c: k for k in ('grass', 'mud', 'sett', 'sand', 'ston', 'leaf', 'wetm') for c in RGB[k]}
        dark = {'grass': col('grass', 1), 'mud': col('mud', 1), 'sett': col('sett', 2), 'sand': col('sand', 1),
                'ston': col('ston', 1), 'leaf': col('leaf', 0), 'wetm': col('wetm', 0)}
        self.paint_pshadow(lambda c: dark.get(ramps.get(c), shade(c, 1)))
        m, self.mode = self.mode, 'mid'
        for item in self._pending:
            getattr(self, '_draw_' + item[0])(*item[1:])
        self.mode = m
        self._pending = []

    def clump(self, qx, qy, qr, ramp='leaf', over_fn=None, deep=0):
        """A round leaf clump lit on its upper left with a dark rim on the shade side."""
        pts = []
        for yy in range(int(qy - qr) - 1, int(qy + qr) + 2):
            for xx in range(int(qx - qr) - 1, int(qx + qr) + 2):
                if not (0 <= xx < self.w and 0 <= yy < self.h):
                    continue
                dx, dy = xx - qx, yy - qy
                d = (dx * dx + dy * dy) / (qr * qr)
                ov = over_fn(xx, yy) if over_fn else False
                if d <= 1:
                    l = (dx + dy * 1.2) / qr
                    v = 3 + (1 if l < -0.6 else 0) - (1 if l > 0.15 else 0) - (1 if l > 0.7 else 0) - deep
                    if l < -0.95 and d > 0.55:
                        v = 5 - deep
                    self.px(xx, yy, col(ramp, max(1, v)), over=ov)
                    pts.append((xx, yy))
                elif d <= 1.3 and dx + dy > qr * 0.3:
                    self.px(xx, yy, col(ramp, 0), over=ov)


# ---------------------------------------------------------------------------
# shapes
# ---------------------------------------------------------------------------
def rrect_field(xx, yy, x0, y0, x1, y1, r):
    """Signed depth (px, + inside) of a rounded rect given in cells."""
    X0, Y0, X1, Y1 = x0 * C, y0 * C, x1 * C, y1 * C
    qx = np.clip(xx, X0 + r, X1 - r)
    qy = np.clip(yy, Y0 + r, Y1 - r)
    return r - np.hypot(xx - qx, yy - qy)


def catmull(pts, step=2.0):
    """Points along a Catmull-Rom spline through pts (pixel coordinates)."""
    out = []
    p = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1])
    return out


def path_mask(b, pts_cells, width):
    """Union of discs (width in cells) along a spline through cell-centre points."""
    m = np.zeros((b.h, b.w), bool)
    r = width * C / 2
    for (x, y) in catmull([(px * C, py * C) for (px, py) in pts_cells]):
        x0, x1 = int(max(0, x - r - 1)), int(min(b.w, x + r + 2))
        y0, y1 = int(max(0, y - r - 1)), int(min(b.h, y + r + 2))
        sub = (b.xx[y0:y1, x0:x1] - x) ** 2 + (b.yy[y0:y1, x0:x1] - y) ** 2 <= r * r
        m[y0:y1, x0:x1] |= sub
    return m


def edge_of(mask):
    inner = mask & np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1)
    return mask & ~inner


# ---------------------------------------------------------------------------
# ground
# ---------------------------------------------------------------------------
TAU = 2 * math.pi


def wob(xx, yy, amp=1.0):
    """World-periodic (32 px) edge wobble, so a straight edge repeats every two cells."""
    return amp * (1.0 * np.sin(TAU * xx / 16) + 0.7 * np.sin(TAU * yy / 16 + 1.0)
                  + 0.4 * np.sin(TAU * (xx + yy) / 16 + 2.0))


# woods: rects in cells; every edge sits half a cell off the grid (x.5), so straight edges repeat
# r2 playtest: the headland's top and the east edge were open grass and the east road ran off the map, so it
# read as a way on: woods close the top (35.5..49) and the whole east edge, and the road stops at x 44
WOODS = [(-1, -1, 35.5, 2.5), (-1, -1, 2.5, 22.5), (31.5, -1, 35.5, 6.5), (35.5, -1, 49, 2.5), (45.5, -1, 49, 22.5),
         (41.5, 16.5, 49, 21.5)]
# clumps along a straight edge, period 64 px: (offset along the edge, radius, offset out of the mass)
EDGE_CLUMPS = ((5, 7, -1), (16, 10, 1), (27, 6, -2))


def woods(b):
    """The island's wooded spine round the village: canopy (period 32) in cell-aligned masses with
    rounded corners; along every straight edge, leaf clumps of three sizes in a 64-px rhythm that
    overhang the grass (over layer where the cell under them is walkable)."""
    xx, yy = b.xx, b.yy
    f = np.full((b.h, b.w), -1e9)
    for r in WOODS:
        f = np.maximum(f, rrect_field(xx, yy, *r, 8))
    mask = (f > 0) & (yy < P(22.2))
    b.woods = mask
    b.fill(mask, 'canopy')
    b.solid_cells(mask, 0.45)
    sh = np.roll(np.roll(mask, 5, 0), 6, 1) & ~mask
    b.add_shadow(sh, 1)
    # boundary pixels by facing: south (mask above, not below), east, west, north
    clumps = []
    H, W = b.h, b.w
    for y, x in zip(*np.nonzero(edge_of(mask))):
        s = mask[y - 1, x] if y else True
        n_ = mask[y + 1, x] if y + 1 < H else True
        w_ = mask[y, x - 1] if x else True
        e_ = mask[y, x + 1] if x + 1 < W else True
        for (off, r, out) in EDGE_CLUMPS:
            if s and not n_ and x % 32 == off:              # south-facing edge
                clumps.append((x, y + out - r * 0.25, r))
            if w_ and not e_ and y % 32 == off:             # east-facing
                clumps.append((x + out - r * 0.25, y, r))
            if e_ and not w_ and y % 32 == off:             # west-facing
                clumps.append((x - out + r * 0.25, y, r))
    solid = np.repeat(np.repeat((b.attr & SOLID) > 0, C, 0), C, 1)
    for (qx, qy, r) in sorted(clumps, key=lambda c: (c[1], c[0])):
        b.clump(qx, qy, r, over_fn=lambda x_, y_: not solid[y_, x_])


def headland(b):
    """The raised headland under the lighthouse: a grass plateau and a rock face that swings round from
    the woods to the east shore; its long middle run is straight (repeats every 32 px); steps at x 38."""
    bot = {}
    for x in range(P(34.5), b.w):
        c = x / C
        v = 10.75
        if c < 36.5:
            v -= ((36.5 - c) / 2.0) ** 1.4 * 4.6
        if c > 46.0:
            v -= ((c - 46.0) / 2.0) ** 1.4 * 1.4
        bot[x] = int(round(P(v) + 1.2 * math.sin(TAU * x / 16)))
    face = np.zeros((b.h, b.w), bool)
    H = 27
    for x, yb in bot.items():
        yt = yb - H
        for y in range(max(0, yt), min(b.h, yb)):
            face[y, x] = True
            k = y - yt
            # rock in two courses of rough blocks (a 32-px rhythm): each block lit on its upper left,
            # dark crevices between them, the lower course darker and weeded at the foot
            split = 12 + (0, 1, 2, 1)[(x // 8) % 4]
            if k < split:
                kk, edges, base_v = k, (0, 11, 21), 3
            else:
                kk, edges, base_v = k - split, (6, 17, 27), 2
            xm = x % 32
            left = max([e_ for e_ in edges if e_ <= xm] or [edges[-1] - 32])
            right = min([e_ for e_ in edges if e_ > xm] or [edges[0] + 32])
            u, w_ = xm - left, right - left
            v = base_v
            if kk == 0 or u == 0:
                v = 0                                    # crevice
            elif kk == 1 or u == 1:
                v = base_v + 1
            elif u >= w_ - 2 or kk >= 11:
                v = base_v - 1
            elif u > w_ * 0.6:
                v = base_v - 1 if kk > 4 else base_v
            if (xm * 7 + kk * 3) % 29 == 0:
                v = max(0, v - 1)
            if kk == 1 and xm % 8 in (2, 3):             # moss on the block tops
                b.px(x, y, col('grass', 2))
                continue
            if k >= H - 3 and (xm + k) % 3 == 0:
                b.px(x, y, col('grass', 1))
                continue
            b.px(x, y, col('stone', max(0, min(5, v))))
        b.px(x, yt, col('grass', 4))
        b.px(x, yt - 1, col('grass', 3))
        if (x % 16) in (3, 4, 10, 11, 12):                  # grass hanging over the lip
            b.px(x, yt + 1, col('grass', 2))
            if x % 16 == 11:
                b.px(x, yt + 2, col('grass', 1))
    b.cliff = face
    sx0, sx1 = P(38) + 2, P(39) - 2
    for x in range(sx0 - 2, sx1 + 2):
        yb = bot[x]
        for y in range(yb - H - 1, yb):
            k = (y - (yb - H)) % 6
            if x in (sx0 - 2, sx0 - 1):
                b.px(x, y, col('ston', 1))
            elif x in (sx1, sx1 + 1):
                b.px(x, y, col('ston', 0))
            else:
                b.px(x, y, col('sett', 6 if k == 0 else 4 if k < 4 else 3))
            face[y, x] = False
    b.solid_cells(face, 0.3)
    b.attr[9:11, 38] &= ~SOLID
    sh = np.zeros_like(face)
    for x, yb in bot.items():
        sh[yb:yb + 3, x] = True
    b.add_shadow(sh & ~face, 1)


def seg_mask(b, pts, width):
    """Union of thick straight segments through cell points (no curves: straight runs at 0, 1:2, 1:1,
    2:1 or 90 degrees repeat their edge cells), edges wobbled by the world-periodic wob()."""
    m = np.zeros((b.h, b.w), bool)
    r = width * C / 2
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        X0, Y0, X1, Y1 = x0 * C, y0 * C, x1 * C, y1 * C
        bx0, bx1 = int(max(0, min(X0, X1) - r - 3)), int(min(b.w, max(X0, X1) + r + 4))
        by0, by1 = int(max(0, min(Y0, Y1) - r - 3)), int(min(b.h, max(Y0, Y1) + r + 4))
        xx, yy = b.xx[by0:by1, bx0:bx1], b.yy[by0:by1, bx0:bx1]
        dx, dy = X1 - X0, Y1 - Y0
        L2 = dx * dx + dy * dy or 1
        t = np.clip(((xx - X0) * dx + (yy - Y0) * dy) / L2, 0, 1)
        d = np.hypot(xx - X0 - t * dx, yy - Y0 - t * dy)
        m[by0:by1, bx0:bx1] |= d <= r + wob(xx, yy, 0.8)
    return m


LANES = [
    # every horizontal run is centred on a cell's middle row and every width is one of two, so all the
    # straight edges share their tiles (budget: 1024 tiles for the whole village)
    ([(-1, 12.5), (5, 12.5), (7, 11.5), (15, 11.5)], 2.0),               # west road into the square
    ([(26, 11.5), (30, 11.5), (34, 13.5), (44.5, 13.5)], 2.0),            # east road, under the cliff
    ([(38.5, 10.8), (38.5, 12.6)], 1.5),                                 # foot of the steps
    ([(20, 14.5), (20, 22.2)], 2.0),                                     # down to the harbour stair
    ([(1.5, 19.5), (45, 19.5)], 1.5),                                    # the lower lane
    ([(6.5, 19.5), (6.5, 22.2)], 1.5), ([(40.5, 19.5), (40.5, 22.2)], 1.5),            # stair spurs
    ([(7.5, 8), (7.5, 11.5)], 1.5), ([(25.5, 8), (25.5, 9.5)], 1.5),                   # Tolle, the inn
]
SQUARE = (14.5, 7.0, 26.5, 15.0, 40)          # cells x0, y0, x1, y1; corner radius px


def ground(b):
    W, H = b.w, b.h
    yy = b.yy
    b.base[:] = 0
    b.fill(yy < P(23), 'grass')
    lm = np.zeros((H, W), bool)
    for pts, w in LANES:
        lm |= seg_mask(b, pts, w)
    lm &= yy < P(22)
    b.fill(lm, 'earth')
    e = edge_of(lm)
    lower = e & ~np.roll(lm, -1, 0)
    b.base[lower] = col('mud', 1)
    tufts = np.roll(e, -1, 0) & ~lm & (((b.xx * 3 + b.yy * 7) % 4) < 2)
    b.base[tufts] = col('grass', 2)
    b.lanes = lm
    # ---- the square: setts in a rounded rectangle with a kerb (straight sides repeat) ----
    x0, y0, x1, y1, r = SQUARE
    f = rrect_field(b.xx, b.yy, x0, y0, x1, y1, r)
    sq = f > 0
    b.fill(sq, 'setts')
    ring = sq & (f <= 4)
    up = ring & ((b.xx < P(x0) + r) | (b.yy < P(y0) + r)) & ~((b.xx > P(x1) - r) | (b.yy > P(y1) - r))
    b.base[ring] = col('sett', 3)
    b.base[ring & (f > 1) & (f <= 3)] = col('sett', 5)
    b.base[up & (f > 1) & (f <= 3)] = col('sett', 6)
    b.base[sq & (f <= 1)] = col('sett', 2)
    b.square = sq


def sea_front(b):
    """Rows 20-22: sea pinks along the top of the sea wall, the wall's coping and its granite face,
    the stairs down. Rows 23+ (the bay map): the beach, the jetty, the pier, the drained seabed."""
    yw = P(WALL_ROW)
    rnd = random.Random(21)
    # thrift and marram along the wall top (base layer, sparse)
    prnd = random.Random(21)
    pat = [(prnd.randrange(0, 32, 3), 3 + prnd.randrange(8), prnd.random()) for _ in range(6)]
    for x0_ in range(0, b.w, 32):
      for (ox, oy, k) in pat:
        x, y = x0_ + ox, yw - oy
        if b.lanes[y, x] or (hasattr(b, 'woods') and b.woods[y, x]):
            continue
        if k < 0.5:
            b.px(x, y, col('thrift', 1)); b.px(x + 1, y, col('thrift', 2)); b.px(x, y + 1, col('thrift', 0))
        else:
            b.px(x, y, col('grass', 4)); b.px(x, y + 1, col('grass', 2))
    # ---- below the wall: the beach, then the seabed ----
    b.fill(b.yy >= yw, 'sand')
    ys = P(25.4) + (2 * np.sin(TAU * b.xx / 64) + 1.5 * np.sin(TAU * b.xx / 32 + 1)).astype(int)
    seabed = b.yy >= ys[None, :] if ys.ndim == 1 else b.yy >= ys
    b.fill(seabed, 'mud')
    # wrack line: kelp and shells along the top of the old tide, a 2-px checker band into the mud
    band = (b.yy >= ys - 2) & (b.yy < ys + 2)
    chk = ((b.xx + b.yy) % 2 == 0)
    b.base[band & chk & (b.yy < ys)] = col('mud', 2)
    b.base[band & chk & (b.yy >= ys)] = col('sand', 2)
    wr = random.Random(23)
    wpat = [(wr.random(), wr.randrange(3), wr.choice((1, 2))) for _ in range(32)]
    for x in range(0, b.w, 2):
        k, dy, c = wpat[(x % 64) // 2]
        y = int(ys[0, x] if ys.ndim == 2 else ys[x]) - 3 + dy
        if k < 0.55:
            b.px(x, y, col('leaf', c))
            b.px(x + 1, y, col('leaf', 1))
        elif k < 0.7:
            b.px(x, y, col('sand', 5))
    b.seabed_y = ys
    # ---- the wall ----
    for x in range(b.w):
        for y in range(yw, yw + 5):                     # coping: lit top, rounded nose
            b.px(x, y, col('ston', 4 if y < yw + 2 else 3 if y < yw + 4 else 1))
        for y in range(yw + 5, yw + 23):                # face: granite courses, wet and weeded low down
            k = y - yw - 5
            course = k // 6
            j = (x + course * 16) % 32
            v = 3 if k % 6 == 0 else 2
            if j == 0:
                v = 1
            if k > 12:
                v -= 1
            if k > 15 and (x * 7 + y) % 8 < 3:
                b.px(x, y, col('leaf', 1 if k > 17 else 2))
                continue
            b.px(x, y, col('ston', max(0, v)))
        for y in range(yw + 23, yw + 26):               # the wet foot on the sand
            if (x + y) % 2 == 0 or y < yw + 25:
                b.px(x, y, shade(tuple(int(v) for v in b.base[y, x]), 1))
    # ---- stairs down through the wall ----
    for sx in STAIRS:
        x0, x1 = P(sx), P(sx + 1)
        for x in range(x0, x1):
            for y in range(yw - 2, yw + 23):
                k = (y - yw + 2) % 5
                if x - x0 < 2:
                    v = 5 if x == x0 else 2
                    b.px(x, y, col('ston', v))
                elif x1 - x <= 2:
                    b.px(x, y, col('ston', 1 if x1 - x == 2 else 0))
                else:
                    b.px(x, y, col('sett', 6 if k == 0 else 4 if k < 3 else 3))
    b.cells_attr(0, WALL_ROW, b.cw, 1, SOLID)
    for sx in STAIRS:
        b.attr[WALL_ROW, sx] &= ~SOLID


def jetty(b):
    """The stone jetty out from the wall (rows 23-25, x 13-27): worn flags, bollards, the harbour bell,
    a low granite face to the south with its tide mark; the timber pier runs on from it at x 20."""
    x0, x1, y0, y1 = P(13) + 4, P(27) + 12, P(WALL_ROW) + 22, P(26) + 2
    m = np.zeros((b.h, b.w), bool)
    m[y0:y1, x0:x1] = True
    b.fill(m, 'flags')
    b.rect(x0, y0, x1 - x0, 2, col('ston', 1))          # in the wall's shadow
    for x in range(x0, x1):                             # lit kerb on its south edge, then the face
        b.px(x, y1 - 2, col('ston', 4))
        b.px(x, y1 - 1, col('ston', 3))
        for y in range(y1, y1 + 10):
            k = y - y1
            v = 2 if k < 3 else 1 if k < 7 else 0
            if (x + (k // 5) * 9) % 18 == 0:
                v = 0
            b.px(x, y, col('ston', v))
        for y in range(y1 + 6, y1 + 8):                 # the old tide mark: weed and a pale salt line
            b.px(x, y, col('leaf', 1) if (x * 3) % 7 else col('sand', 4))
        for y in range(y1 + 10, y1 + 13):
            if (x + y) % 2 == 0:
                b.px(x, y, shade(tuple(int(v) for v in b.base[y, x]), 1))
    for y in range(y0, y1 + 10):                        # ends: lit west, dark east
        b.px(x0, y, col('ston', 5)); b.px(x1 - 1, y, col('ston', 0))
    # steps down to the beach at both ends
    for (sx, d) in ((x0 - 6, 1), (x1, -1)):
        for k in range(3):
            b.rect(sx + (0 if d > 0 else 0), y0 + 10 + k * 5, 6, 5, col('sett', 5 - k))
            b.rect(sx, y0 + 10 + k * 5, 6, 1, col('sett', 7))
    # the pier: tarred planks on piles, from the jetty face down to row 34
    px0, px1 = P(20) + 1, P(21) - 1
    for y in range(y1 - 2, P(35)):
        for x in range(px0, px1):
            k = (y - y1) % 5
            v = 3 if k == 0 else 2 if x - px0 < 10 else 1
            b.px(x, y, col('wood', v))
        b.px(px0, y, col('wood', 4)); b.px(px1 - 1, y, col('wood', 0))
    for y in range(P(27), P(35), P(2)):                 # piles with weed, and the shadow to the east
        for x in (px0 - 1, px1):
            b.rect(x, y + 2, 2, 9, col('wood', 1))
            b.rect(x, y + 8, 2, 3, col('leaf', 1))
    sh = np.zeros((b.h, b.w), bool)
    sh[y1 + 10:P(35) + 4, px1:px1 + 5] = True
    b.add_shadow(sh, 1)
    b.jetty_mask = m
    b.solid_px[y0:y1, x0:x1] = False


# ---------------------------------------------------------------------------
# buildings
# ---------------------------------------------------------------------------
def cottage(b, cx, cy, cw, mat, wall, door_cx, door_col='blu', wins=(), roof_h=28, seed=0,
            chimney=None, smoke=False, shutters=None, boxes=False):
    """A cottage three cells high: a deep roof (28 px) over a low face (20 px), a plank door with a
    stone step, small deep-set windows. All its cells are solid; the door cell is the warp."""
    x0, y0, w = P(cx), P(cy), P(cw)
    rows = 3
    b.roof(x0, y0, w, roof_h, mat, 'gable', ridge=7, seed=seed, patches=0)
    fy = y0 + roof_h
    fh = P(cy + rows) - fy
    b.face(x0, fy, w, fh, wall, seed, plinth=4, quoins=(wall == 'stone'))
    b.cells_attr(cx, cy, cw, rows, SOLID)
    b.cast(x0, y0, w, rows * C)
    b.solid_px[y0:y0 + rows * C, x0:x0 + w] = True
    if chimney is not None:
        b.chimney(x0 + chimney, y0 - 6, mat='stone' if wall == 'stone' else 'brick', smoke=smoke, tall=12)
    m, b.mode = b.mode, 'mid'
    # the door: planks, a frame, a step
    dx = P(door_cx) + 3
    dh = fh - 2
    b.rect(dx - 1, fy + 1, 11, dh, wall_col('cream', 2))
    b.rect(dx, fy + 2, 9, dh - 2, col(door_col, 1))
    for k in range(0, 9, 3):
        b.rect(dx + k, fy + 2, 1, dh - 2, col(door_col, 0))
    b.rect(dx, fy + 2, 9, 1, col(door_col, 2))
    b.px(dx + 7, fy + 2 + dh // 2, col('gold', 3))
    b.rect(dx - 2, fy + fh - 2, 13, 2, col('ston', 4))
    b.rect(dx - 2, fy + fh - 1, 13, 1, col('ston', 2))
    for wx in wins:                                     # windows: 9x8 glass, stone surround, sill
        x = P(wx) + 3
        y = fy + 5
        b.rect(x - 1, y - 1, 11, 10, wall_col('cream', 6))
        b.rect(x, y, 9, 8, col('glas', 1))
        b.rect(x, y, 9, 2, col('glas', 0))
        b.px(x + 1, y + 2, col('glas', 2))
        b.rect(x + 4, y, 1, 8, wall_col('cream', 6))
        b.rect(x - 2, y + 9, 13, 1, wall_col('cream', 2))
        if shutters:
            for sx in (x - 4, x + 10):
                b.rect(sx, y, 3, 8, col(shutters, 1))
                b.px(sx + 1, y + 2, col(shutters, 2)); b.px(sx + 1, y + 5, col(shutters, 2))
        if boxes:
            b.rect(x - 1, y + 7, 11, 3, col('wood', 2))
            rnd = random.Random(5)
            for k in range(11):
                b.px(x - 1 + k, y + 6, col('grass', rnd.choice((2, 3, 4))))
                if rnd.random() < 0.4:
                    b.px(x - 1 + k, y + 5, col('flow', rnd.choice((0, 1, 2))))
    b.mode = m
    return fy


def chapel(b):
    """The chapel (x 13-17, rows 3-6): grey stone, a steep slate roof, a bellcote on the west gable,
    an arched door at (15, 6) and lancet windows."""
    cx, cy, cw = 13, 3, 5
    x0, y0, w = P(cx), P(cy), P(cw)
    b.roof(x0, y0, w, 34, 'slate', 'gable', ridge=8, seed=3, patches=0)
    fy = y0 + 34
    b.face(x0, fy, w, P(cy + 4) - fy, 'stone', 3, plinth=5, quoins=True)
    b.cells_attr(cx, cy, cw, 4, SOLID)
    b.cast(x0, y0, w, 4 * C, dx=10)
    b.solid_px[y0:y0 + 4 * C, x0:x0 + w] = True
    # bellcote: a little stone arch on the ridge with the bell in it (over the woods' edge in row 2)
    bx, by = x0 + 10, y0 - 12
    for y in range(by, by + 20):
        for x in range(bx, bx + 14):
            v = 4 if x < bx + 4 else 3 if x < bx + 10 else 2
            b.px(x, y, col('ston', v), over=y < y0)
    for k in range(7):
        b.rect(bx + 7 - k, by - 6 + k, 2 * k, 1, col('slate', 4 if k < 4 else 3), over=True)
    b.rect(bx + 4, by + 4, 6, 9, col('ink', 0), over=True)
    b.rect(bx + 5, by + 6, 4, 5, col('gold', 2), over=True)
    b.px(bx + 5, by + 6, col('gold', 4), over=True)
    m, b.mode = b.mode, 'mid'
    # arched door
    dx, dy = P(15) + 2, fy + 4
    dh = P(7) - dy - 1
    b.rect(dx - 2, dy - 2, 16, dh + 2, col('ston', 5))
    for k in range(4):
        b.rect(dx + k, dy - 4 + k, 12 - 2 * k, 1, col('ston', 5))
    b.rect(dx, dy, 12, dh - 1, col('wood', 1))
    for k in range(0, 12, 4):
        b.rect(dx + k, dy, 1, dh - 1, col('wood', 0))
    b.rect(dx, dy, 12, 1, col('wood', 2))
    b.rect(dx + 8, dy + dh // 2, 2, 1, col('iron', 2))
    b.rect(dx - 3, P(7) - 2, 18, 2, col('ston', 4))
    # lancets
    for lx in (P(13) + 8, P(17) + 4):
        b.rect(lx - 1, fy + 3, 6, 15, col('ston', 6))
        b.rect(lx, fy + 5, 4, 12, col('glas', 1))
        b.px(lx + 1, fy + 4, col('glas', 1)); b.px(lx + 2, fy + 4, col('glas', 1))
        b.px(lx + 1, fy + 6, col('blu', 2)); b.px(lx + 2, fy + 9, col('red', 2)); b.px(lx + 1, fy + 12, col('gold', 3))
    # rose over the door
    ox, oy = P(15) + 8, fy + 1
    for y in range(oy - 4, oy + 1):
        for x in range(ox - 4, ox + 5):
            d = (x - ox) ** 2 + (y - oy) ** 2
            if d <= 16:
                b.px(x, y, col('ston', 6) if d > 9 else col('glas', 2 if (x + y) % 2 else 1))
    b.mode = m


def inn(b):
    """The Brindle Inn (x 22-28, rows 4-7): two storeys, ochre wash, clay pantiles, dormers, a hanging
    sign by the door (the b_sign_inn sign cell is 27, 7) and a smoking chimney."""
    cx, cy, cw = 22, 4, 7
    fy = b.building(cx, cy, cw, 2, 2, mat='clay', wall='ochre', form='hip', seed=5, string=13, patches=0)
    b.chimney(P(23) + 2, P(4) - 8, smoke=True, tall=14)
    b.chimney(P(28) + 2, P(4) - 6, tall=12)
    for dxp in (P(24) + 2, P(26) + 2):
        b.dormer(dxp, P(4) + 12, 'clay', lit=False, wall='ochre')
    for wx in (22, 23, 27, 28):
        b.window(P(wx), fy + 2, 12, shutters='grn')
    for wx in (23, 27):
        b.window(P(wx), fy + 18, 12, shutters='grn')
    b.door(P(25), fy, 32, colour='grn')
    m, b.mode = b.mode, 'mid'
    # the hanging sign: an iron bracket and a board with a painted tankard
    sx, sy = P(26) + 9, fy + 14
    b.rect(sx, sy, 14, 1, col('iron', 2))
    b.rect(sx + 12, sy, 1, 3, col('iron', 1))
    b.rect(sx + 3, sy + 3, 11, 10, col('wood', 3))
    b.rect(sx + 3, sy + 3, 11, 1, col('wood', 4))
    b.rect(sx + 6, sy + 6, 4, 5, col('gold', 3))
    b.rect(sx + 10, sy + 7, 1, 3, col('gold', 2))
    b.rect(sx + 6, sy + 5, 4, 1, col('plas', 7))
    b.mode = m


def tolle(b):
    """The Tolles' house (x 5-10, rows 5-7): slate, whitewash, blue door at (7, 7), window boxes."""
    cottage(b, 5, 5, 6, 'slate', 'cream', 7, 'blu', wins=(5, 9), seed=7, chimney=P(4) + 2, smoke=True,
            shutters='blu', boxes=True)
    m, b.mode = b.mode, 'mid'
    b.mode = m


def lighthouse(b):
    """The Brindle light: a round tower banded red and white on a stone base, the gallery and the
    lantern at the top; door at (41, 7)."""
    cxp = P(41) + 8
    top, base = 40, P(7)
    for y in range(top, base - 18):
        hw = 15
        band = ((y - top) // 16) % 2 == 1
        for x in range(int(cxp - hw), int(cxp + hw) + 1):
            u = (x - cxp) / hw
            l = -u * 0.9 + 0.15
            k = 2 + (1 if l > 0.0 else 0) + (1 if l > 0.55 else 0) - (1 if l < -0.6 else 0)
            if band:
                c = col('red', max(0, min(2, k - 1)))
            else:
                c = col('plas', min(7, k + 3))
            b.px(x, y, c)
        b.px(int(cxp + hw) + 1, y, col('ink', 0))
    # windows up the tower (dark slits)
    for y in (top + 18, top + 46):
        b.rect(cxp - 3, y, 4, 7, col('glas', 0))
        b.rect(cxp - 3, y, 4, 1, col('plas', 7))
    # gallery: a railing round a lit stone ring
    gy = top - 2
    b.rect(cxp - 18, gy, 37, 4, col('ston', 4))
    b.rect(cxp - 18, gy + 3, 37, 1, col('ston', 1))
    for x in range(cxp - 18, cxp + 19, 3):
        b.rect(x, gy - 6, 1, 6, col('iron', 2))
    b.rect(cxp - 18, gy - 7, 37, 1, col('iron', 2))
    # the lantern: glazing with the lens in it, a red cap and the vane
    for y in range(gy - 18, gy - 1):
        for x in range(cxp - 10, cxp + 11):
            u = (x - cxp) / 10
            if (x - cxp) % 6 == 0:
                b.px(x, y, col('iron', 1))
            else:
                b.px(x, y, col('glas', 2) if u < -0.3 else col('litw', 0) if abs(u) < 0.3 else col('glas', 1))
    for k in range(9):
        b.rect(cxp - 11 + k, gy - 19 - k, 23 - 2 * k, 1, col('red', 2 if k < 4 else 1))
    b.rect(cxp, gy - 32, 1, 5, col('iron', 2))
    # the base: a round stone plinth with the keeper's door
    for y in range(base - 18, base):
        for x in range(cxp - 22, cxp + 23):
            u = (x - cxp) / 22
            k = 4 if u < -0.5 else 3 if u < 0.3 else 2
            if (y - base) % 5 == 0:
                k -= 1
            b.px(x, y, col('ston', k))
    b.rect(cxp - 23, base - 20, 47, 3, col('ston', 5))
    b.rect(cxp - 23, base - 17, 47, 1, col('ston', 1))
    b.cells_attr(40, 0, 3, 8, SOLID)
    b.solid_px[0:base, cxp - 23:cxp + 24] = True
    b.cast(cxp - 22, top, 44, base - top, dx=10)
    m, b.mode = b.mode, 'mid'
    dx = cxp - 5
    b.rect(dx - 2, base - 16, 14, 16, col('ston', 6))
    b.rect(dx, base - 14, 10, 14, col('red', 0))
    b.rect(dx, base - 14, 10, 1, col('red', 2))
    for k in range(0, 10, 3):
        b.rect(dx + k, base - 13, 1, 13, col('red', 0) if k else col('red', 1))
    b.px(dx + 8, base - 7, col('gold', 3))
    b.mode = m


def net_shed(b):
    """The net-maker's shed (x 35-38, rows 15-17): tarred weatherboard, a thatch roof, the door barred."""
    cx, cy, cw = 35, 15, 4
    x0, y0, w = P(cx), P(cy), P(cw)
    b.roof(x0, y0, w, 26, 'thatch', 'gable', ridge=7, seed=11)
    fy = y0 + 26
    for y in range(fy, P(cy + 3)):
        for x in range(x0, x0 + w):
            k = (y - fy) % 5
            v = 2 if k == 0 else 1
            if x < x0 + 3:
                v += 1
            b.px(x, y, col('tar', v))
    b.cells_attr(cx, cy, cw, 3, SOLID)
    b.cast(x0, y0, w, 3 * C)
    b.solid_px[y0:y0 + 3 * C, x0:x0 + w] = True
    m, b.mode = b.mode, 'mid'
    dx = P(36) + 3
    b.rect(dx, fy + 1, 10, P(18) - fy - 1, col('wood', 1))
    b.rect(dx - 1, fy + 9, 12, 3, col('wood', 3))           # the bar
    b.rect(dx - 1, fy + 9, 12, 1, col('wood', 4))
    b.rect(dx + 2, fy + 3, 6, 4, col('ston', 2))            # the slate on the door
    b.px(dx + 3, fy + 4, col('plas', 6)); b.px(dx + 5, fy + 5, col('plas', 6))
    b.mode = m


def shop(b):
    """Bram's store (x 28-32, rows 14-16): clay roof, a bow shop window, the door at (29, 16)."""
    fy = cottage(b, 28, 14, 5, 'clay', 'cream', 29, 'red', wins=(32,), seed=13, chimney=P(4) - 2)
    m, b.mode = b.mode, 'mid'
    x, y = P(30) + 2, fy + 3
    b.rect(x - 1, y - 1, 30, 15, col('wood', 1))
    b.rect(x, y, 28, 11, col('glas', 1))
    b.rect(x, y, 28, 2, col('glas', 0))
    rnd = random.Random(3)
    for k in range(x + 1, x + 27):                      # rope coils, oil cans, jars
        if (k - x) % 6 < 4:
            b.rect(k, y + 6, 1, 5, col(rnd.choice(('gold', 'grn', 'wood', 'red')), rnd.choice((1, 2))))
    b.rect(x - 2, y + 12, 32, 2, col('wood', 3))
    b.rect(x - 1, y - 4, 30, 3, col('red', 1))         # fascia
    b.rect(x - 1, y - 4, 30, 1, col('red', 2))
    b.mode = m
    return fy


# ---------------------------------------------------------------------------
# props
# ---------------------------------------------------------------------------
def pine(b, cx, cy, seed=0, h=30):
    """A pine: trunk in cell (cx, cy + 1) (solid), tiers of dark needles above it (over layer)."""
    x, y = P(cx) + 8, P(cy + 1) + 13
    b.shadow_ellipse(x + 7, y, 8, 3, 1)
    b._pending.append(('pine', cx, cy, seed, h))
    b.attr[cy + 1, cx] |= SOLID


def _draw_pine(b, cx, cy, seed, h):
    x, yb = P(cx) + 8, P(cy + 1) + 13
    b.rect(x - 1, yb - 8, 3, 8, col('wood', 1))
    b.px(x - 1, yb - 8, col('wood', 2))
    top = yb - 6 - h
    for y in range(top, yb - 5):
        t = (y - top) / h
        tier = ((y - top) % 9) / 9
        hw = 2 + t * 9 * (0.55 + 0.45 * tier)
        for xx in range(int(x - hw), int(x + hw) + 1):
            u = (xx - x) / max(1, hw)
            v = 3 if u < -0.35 else 2 if u < 0.35 else 1
            if tier > 0.82:
                v -= 1
            if (xx + y) % 5 == 0 and u < 0:
                v += 1
            b.px(xx, y, col('leaf', max(0, v)), over=y < P(cy + 1))
        b.px(int(x + hw) + 1, y, col('leaf', 0), over=y < P(cy + 1))


def bush(b, x, y, r=6, seed=0):
    x, y = x // 16 * 16, y // 16 * 16
    b.shadow_ellipse(x + 10, y + 13, r + 1, 3, 1)
    b._pending.append(('bush', x, y, r, seed))


def _draw_bush(b, x, y, r, seed):
    rnd = random.Random(seed)
    for (ox, oy, rr) in ((0, 0, r), (-r * 0.6, 2, r * 0.7), (r * 0.6, 2, r * 0.7)):
        b.clump(x + 8 + ox, y + 8 + oy, rr, ramp='grass')
    for _ in range(3):
        if rnd.random() < 0.6:
            b.px(x + 8 + rnd.randrange(-r + 2, r - 2), y + 5 + rnd.randrange(5), col('flow', rnd.choice((0, 1))))


def fence(b, x0, x1, y, gaps=()):
    """A picket fence along pixel row y (cells x0..x1-1, gaps left open): solid cells."""
    m, b.mode = b.mode, 'mid'
    for cx in range(x0, x1):
        if cx in gaps:
            continue
        X = P(cx)
        b.rect(X, y + 4, 16, 1, col('wood', 3))
        b.rect(X, y + 9, 16, 1, col('wood', 2))
        for k in range(1, 16, 4):
            b.rect(X + k, y, 2, 13, col('wood', 3))
            b.px(X + k, y, col('wood', 4))
            b.px(X + k + 2, y + 1, col('wood', 0))
            b.px(X + k + 2, y + 13, col('grass', 1))
        b.attr[y // C, cx] |= SOLID
    b.mode = m


def flowers(b, x, y, w, h, seed, n=14, kinds=(0, 1, 2)):
    rnd = random.Random(seed)
    m, b.mode = b.mode, 'mid'
    for _ in range(n):
        px_, py_ = x + rnd.randrange(w), y + rnd.randrange(h)
        b.px(px_, py_ + 1, col('grass', 2))
        b.px(px_, py_, col('flow', rnd.choice(kinds)))
        b.px(px_ + 1, py_, col('flow', rnd.choice(kinds)))
    b.mode = m


def bellpost(b, cx, cy):
    """The square's alarm bell on a timber post (solid)."""
    x, y = P(cx), P(cy)
    b.shadow_ellipse(x + 11, y + 14, 6, 2, 1)
    b._pending.append(('bellpost', cx, cy))
    b.attr[cy, cx] |= SOLID


def _draw_bellpost(b, cx, cy):
    x, y = P(cx), P(cy)
    b.rect(x + 7, y - 10, 2, 24, col('wood', 2))
    b.rect(x + 7, y - 10, 1, 24, col('wood', 3))
    b.rect(x + 3, y - 12, 10, 2, col('wood', 3))
    for k in range(6):
        b.rect(x + 5 - k // 3, y - 9 + k, 6 + 2 * (k // 3), 1, col('gold', 3 if k < 2 else 2), over=y - 9 + k < y)
    b.px(x + 6, y - 8, col('gold', 4), over=True)


def harbour_bell(b, cx, cy):
    x, y = P(cx), P(cy)
    b.shadow_ellipse(x + 10, y + 14, 9, 2, 1)
    b._pending.append(('hbell', cx, cy))
    b.attr[cy, cx] |= SOLID


def _draw_hbell(b, cx, cy):
    x, y = P(cx), P(cy)
    for px_ in (x + 2, x + 13):
        b.rect(px_, y - 12, 2, 26, col('wood', 2), over=False)
        b.rect(px_, y - 12, 1, 26, col('wood', 3))
    b.rect(x + 1, y - 13, 16, 2, col('wood', 3))
    for k in range(8):
        b.rect(x + 6 - k // 3, y - 10 + k, 5 + 2 * (k // 3), 1, col('gold', 3 if k < 3 else 2))
    b.px(x + 7, y - 9, col('gold', 4))
    b.rect(x + 8, y - 2, 1, 10, col('wood', 3))            # the rope


def lobster_pot(b, x, y):
    x, y = x // 8 * 8, y // 8 * 8
    b.shadow_ellipse(x + 9, y + 13, 6, 2, 1)
    b._pending.append(('lpot', x, y))


def _draw_lpot(b, x, y):
    for yy in range(y + 5, y + 14):
        for xx in range(x + 2, x + 14):
            if (xx + yy) % 3 == 0 or yy in (y + 5, y + 13):
                b.px(xx, yy, col('wood', 3 if xx < x + 7 else 2))
    b.rect(x + 2, y + 4, 12, 1, col('wood', 4))


def contact_shadow(b, cx, cy, rx, ry):
    """A hull's shadow on the wet silt: solid dark silt (no checker fill), offset down-right from
    the light, with a lighter step round its edge (early-art r4: the beached hulls floated)."""
    m = ((b.xx - cx) / rx) ** 2 + ((b.yy - cy) / ry) ** 2 <= 1
    outer = ((b.xx - cx) / (rx + 3)) ** 2 + ((b.yy - cy) / (ry + 2)) ** 2 <= 1
    b.base[outer & ~m] = col('silt', 1)
    b.base[m] = col('silt', 0)


def mudlip(b, x0, x1, y, depth=3):
    """Seat a hull in the mud: after it is drawn, the bottom `depth` rows across x0..x1 are mud again
    (wet line on top), so the keel sinks into the silt instead of floating over its shadow (r5)."""
    b._pending.append(('mudlip', x0, x1, y, depth))


def _draw_mudlip(b, x0, x1, y, depth):
    """y: roughly the hull's foot; each column's lowest hull pixel within 14 px of it is found and the
    bottom `depth` rows of hull there become mud (a wet line on top)."""
    for x in range(max(0, x0), min(b.w, x1)):
        col_m = b.midm[max(0, y - 14):min(b.h, y + 14), x]
        if not col_m.any():
            continue
        foot = max(0, y - 14) + int(np.nonzero(col_m)[0].max())
        d = depth + int(1.2 * math.sin(x * 0.45))
        for k in range(d):
            yy = foot - k
            if b.midm[yy, x]:
                b.px(x, yy, col('silt', 0) if k == d - 1 else col('silt', 1 if k > d - 3 else 2))


def hull_side(b, cx, cy):
    """A fishing smack lying on her side in the mud, mast down along the seabed (3x2 cells, solid)."""
    b._pending.append(('smack', cx, cy))
    x, y = P(cx), P(cy)
    contact_shadow(b, x + 27, y + 23, 23, 4)
    mudlip(b, x + 2, x + 48, y + 22, 5)
    b.cells_attr(cx, cy, 3, 2, SOLID)


def _draw_smack(b, cx, cy):
    x, y = P(cx), P(cy)
    # the hull, bottom toward the viewer (tilted): tarred planks, a pale strake, weed on the keel
    for xx in range(x + 2, x + 46):
        u = (xx - x - 24) / 22
        half = int(12 * math.sqrt(max(0, 1 - u ** 4)))
        cyy = y + 16 + int(4 * u)
        for yy in range(cyy - half, cyy + half // 2):
            k = (yy - cyy + half) // 4
            v = 2 if k % 2 else 1
            if yy < cyy - half + 3:
                v = 3
            if yy > cyy:
                v -= 1
            b.px(xx, yy, col('wood', max(0, v)) if yy < cyy + 2 else col('red', 0))
        b.px(xx, cyy - half, col('plas', 5))           # the gunwale's pale strake
        for yy in range(cyy + half // 2, cyy + half // 2 + 3):
            b.px(xx, yy, col('leaf', 1 if (xx + yy) % 2 else 2))
    # the mast lying along the mud to the east, with a slack sail
    b.line(x + 30, y + 6, x + 62, y + 2, col('wood', 3))
    b.line(x + 30, y + 7, x + 62, y + 3, col('wood', 1))
    for k in range(12):
        b.line(x + 36 + k * 2, y + 3, x + 34 + k * 2, y + 12 - k // 3, col('plas', 4 if k % 3 else 3))


def keel_up(b, cx, cy):
    """An upturned dinghy, keel to the sky (3x1 cells, solid)."""
    b._pending.append(('keelup', cx, cy))
    x, y = P(cx), P(cy)
    contact_shadow(b, x + 26, y + 14, 22, 3)
    mudlip(b, x + 3, x + 46, y + 11, 3)
    b.cells_attr(cx, cy, 3, 1, SOLID)


def _draw_keelup(b, cx, cy):
    x, y = P(cx), P(cy)
    for xx in range(x + 3, x + 45):
        u = (xx - x - 24) / 21
        half = int(9 * math.sqrt(max(0, 1 - u * u)))
        for yy in range(y + 10 - half, y + 12):
            k = yy - (y + 10 - half)
            b.px(xx, yy, col('grn', 2 if k < 3 else 1 if k < 7 else 0))
        b.px(xx, y + 10 - half, col('wood', 4))
        b.px(xx, y + 12, col('wood', 1))
    b.rect(x + 4, y + 9, 40, 1, col('wood', 3))              # keel line


def smack_up(b, cx, cy):
    """A bigger boat sitting upright on her keel, propped with legs, mast standing (3x2 cells)."""
    b._pending.append(('smackup', cx, cy))
    x, y = P(cx), P(cy)
    contact_shadow(b, x + 27, y + 30, 21, 4)
    b.cells_attr(cx, cy + 1, 3, 1, SOLID)


def _draw_smackup(b, cx, cy):
    x, y = P(cx), P(cy)
    for xx in range(x + 2, x + 46):
        u = (xx - x - 24) / 22
        half = int(10 * math.sqrt(max(0, 1 - u ** 4)))
        top = y + 20 - half // 2
        for yy in range(top, y + 20 + half):
            k = yy - top
            if k < 3:
                v = col('wood', 3 if k == 0 else 2)
            elif yy < y + 20 + half - 6:
                v = col('blu', 1 if k > 6 else 2)
            else:
                v = col('red', 0)
            b.px(xx, yy, v)
        b.px(xx, y + 20 + half, col('tar', 0))
    for lx in (x + 8, x + 38):                          # legs
        b.line(lx, y + 26, lx - 4, y + 31, col('wood', 1))
    for yy in range(y - 18, y + 20):                    # mast (over: actors pass behind it)
        b.px(x + 22, yy, col('wood', 3), over=True)
        b.px(x + 23, yy, col('wood', 1), over=True)
    b.line(x + 23, y - 16, x + 44, y + 16, col('wood', 1), over=True)


def _draw_sbollard(b, x, y):
    """A squat granite mooring post on the jetty's edge, a rope worn into its neck."""
    b.rect(x + 4, y + 3, 8, 10, col('ston', 3))
    b.rect(x + 4, y + 3, 3, 10, col('ston', 4))
    b.rect(x + 10, y + 3, 2, 10, col('ston', 1))
    b.rect(x + 5, y + 1, 6, 2, col('ston', 4))
    b.rect(x + 4, y + 6, 8, 1, col('wood', 2))
    b.rect(x + 4, y + 12, 8, 1, col('ston', 0))


def anchor(b, x, y):
    b._pending.append(('anchor', x, y))


def _draw_anchor(b, x, y):
    b.rect(x + 7, y + 1, 2, 12, col('iron', 2))
    b.rect(x + 4, y + 3, 8, 1, col('iron', 2))
    for k in range(5):
        b.px(x + 3 + k, y + 12 - k // 2, col('iron', 1))
        b.px(x + 12 - k, y + 12 - k // 2, col('iron', 1))
    for k in range(8):
        b.px(x + 10 + k * 2, y + 2 + k % 2, col('iron', 0))


# ---------------------------------------------------------------------------
# the seabed
# ---------------------------------------------------------------------------
def puddles(b):
    """Pools left by the sea, each a different shape (two or three lobes merged, a ragged shore),
    none in a grid: dark water with the sky in it, a pale lip on the far edge, and a band of darker
    wet silt round each one (early-art r4: one hard-outlined oval repeated)."""
    rnd = random.Random(33)
    # (cx, cy, rx, ry, lobes, tilt)
    spots = [(3.4, 28.7, 2.6, 0.7, 3, 0.25), (11.4, 33.3, 3.4, 0.9, 3, -0.15), (16.6, 28.3, 0.7, 0.4, 1, 0.6),
             (24.2, 30.6, 1.4, 0.45, 2, -0.6), (35.4, 33.2, 2.2, 1.1, 2, 0.1), (43.6, 29.1, 0.9, 1.0, 2, 1.2),
             (33.0, 27.7, 0.5, 0.3, 1, 0.0), (46.3, 34.0, 1.8, 0.4, 2, -0.3), (20.8, 34.2, 0.6, 0.3, 1, 0.3),
             (7.6, 31.0, 0.45, 0.28, 1, 0.0), (39.4, 27.4, 1.2, 0.35, 2, 0.8)]
    m = np.zeros((b.h, b.w), bool)
    for (cx, cy, rx, ry, lobes, tilt) in spots:
        for k in range(lobes):
            ox = rnd.uniform(-0.6, 0.6) * rx * C if k else 0
            oy = rnd.uniform(-0.5, 0.5) * ry * C if k else 0
            X, Y = cx * C + ox, cy * C + oy
            RX, RY = rx * C * (rnd.uniform(0.5, 0.8) if k else 1), ry * C * (rnd.uniform(0.6, 1.0) if k else 1)
            dx, dy = b.xx - X, b.yy - Y
            u = dx + tilt * dy
            ang = np.arctan2(dy, dx)
            wob_ = (1 + 0.14 * np.sin(ang * 3 + rnd.uniform(0, 6)) + 0.08 * np.sin(ang * 5 + rnd.uniform(0, 6))
                    + 0.05 * np.sin(ang * 9 + rnd.uniform(0, 6)))
            m |= (u / RX) ** 2 + (dy / RY) ** 2 <= wob_
    m &= b.yy >= P(26.5)
    m &= ~b.solid_px if hasattr(b, 'solid_px') else m
    b.pool = m
    # a soft wet rim: 1 px of dark mud at the shore, 2 px a step darker than the ground, ragged outside
    near = m.copy()
    for k in range(3):
        g = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
        r = g & ~near
        if k == 0:
            b.base[r] = col('silt', 0)
        elif k == 1:
            b.base[r] = col('silt', 1)
        else:
            b.base[r & ((b.xx * 3 + b.yy * 5) % 7 < 3)] = col('silt', 1)
        near = g
    b.base[m] = col('pool', 1)
    streak = m & (((b.yy // 2) % 3) == 0) & (((b.xx + b.yy * 2) % 13) < 5)
    b.base[streak] = col('pool', 2)
    top = m & ~np.roll(m, 1, 0)
    b.base[top] = col('pool', 0)                         # the near bank's shade on the water
    bot = m & ~np.roll(m, -1, 0)
    b.base[bot & ((b.xx % 4) != 0)] = col('pool', 3)     # the far shore's wet sheen, broken


def damp(b):
    """A few damp hollows (darker silt, a soft checker edge) and the deep mud past row 34, where
    the old channel holds standing water that shines with the sky."""
    m = np.zeros((b.h, b.w), bool)
    x = b.xx[0] if b.xx.ndim == 2 else b.xx
    edge = (P(34.6) + 10 * np.sin(TAU * x / 173 + 0.7) + 4 * np.sin(TAU * x / 97 + 2.0)).astype(int)     # a winding channel bank, not a ruler line
    deep_y = edge[None, :] + 0 * b.yy
    deep = b.yy >= deep_y
    m |= deep
    m &= b.yy >= P(26.6)
    chk = (b.xx + b.yy) % 2 == 0
    e = edge_of(m)
    inner = m & ~e
    # the low-water band: darker, wetter mud with the ripple marks the ebb left
    ph = (b.yy / 10.667 + 0.22 * np.sin(TAU * b.xx / 32) + 0.08 * np.sin(TAU * (b.xx + b.yy) / 32 + 0.4)) % 1.0
    b.base[inner] = col('silt', 1)
    b.base[inner & (ph < 0.08)] = col('silt', 2)
    b.base[inner & (ph >= 0.6) & (ph < 0.7)] = col('silt', 0)
    b.base[e] = col('silt', 0)
    b.base[np.roll(e, -1, 0) & m & chk] = col('silt', 0)
    # standing water: a few long, low sheets lying along the old channel
    yy, xx = b.yy, b.xx
    sheet = np.zeros_like(deep)
    for (cx, cy, rx, ry) in ((8, 36.6, 4, 0.7), (16.5, 36.2, 3.5, 0.5), (31, 36.8, 5, 0.6), (40, 36.1, 3, 0.55),
                             (45.5, 36.5, 2.5, 0.6)):
        ang = np.arctan2(yy - cy * C, xx - cx * C)
        sheet |= (((xx - cx * C) / (rx * C)) ** 2 + ((yy - cy * C) / (ry * C)) ** 2
                  <= 1 + 0.18 * np.sin(ang * 4 + cx) + 0.08 * np.sin(ang * 7 + cy))
    sheet &= deep & (yy >= P(35.3))
    b.base[sheet] = col('pool', 1)
    b.base[sheet & ~np.roll(sheet, 1, 0)] = col('silt', 0)
    b.base[sheet & ~np.roll(sheet, -1, 0)] = col('pool', 2)
    b.deep = deep


def seabed(b):
    rnd = random.Random(47)
    damp(b)
    puddles(b)
    # boats, the anchor, wreckage, weed and shells
    hull_side(b, 8, 29)
    keel_up(b, 31, 30)
    smack_up(b, 38, 25)
    VL.boat(b, P(13) + 4, P(31) + 2, w=36, heel=0, colour='grn')
    VL.boat(b, P(26) + 10, P(33) + 4, w=28, heel=0, colour='red')
    contact_shadow(b, P(13) + 4 + 20, P(31) + 2 + 13, 18, 3)
    contact_shadow(b, P(26) + 10 + 16, P(33) + 4 + 13, 14, 3)
    mudlip(b, P(13) + 4, P(13) + 4 + 44, P(31) + 2 + 10, 3)
    mudlip(b, P(26) + 10, P(26) + 10 + 36, P(33) + 4 + 10, 3)
    b.attr[31, 13:16] |= SOLID
    b.attr[33, 27:29] |= SOLID
    anchor(b, P(26), P(32))
    for (x, y, k) in ((5, 31, 'barrel'), (34, 34, 'crate'), (44, 31, 'barrel'), (17, 35, 'crate')):
        b.put(k, P(x), P(y))
    m, b.mode = b.mode, 'mid'
    for _ in range(18):                                  # weed tufts, shells, a fish here and there
        x, y = rnd.randrange(P(1), P(47)) // 8 * 8, rnd.randrange(P(26.8), P(34.5)) // 8 * 8
        if b.pool[y, x] or b.solid_px[y, x]:
            continue
        k = rnd.random()
        if k < 0.5:
            for i in range(4):
                b.px(x + i, y - (i % 2), col('leaf', 2 if i % 2 else 1))
        elif k < 0.8:
            b.px(x, y, col('sand', 5)); b.px(x + 1, y, col('sand', 3))
        else:
            b.rect(x, y, 5, 2, col('ston', 4)); b.px(x + 5, y, col('ston', 3)); b.px(x, y, col('ink', 0))
    b.mode = m


# ---------------------------------------------------------------------------
# the plan
# ---------------------------------------------------------------------------
def layout(b):
    for fn in ('well', 'bench', 'bollard', 'planter', 'pots', 'basket', 'cart', 'boat', 'nets'):
        setattr(type(b), '_draw_' + fn, (lambda f: (lambda self, *a: f(self, *a)))(getattr(VL, '_draw_' + fn)))
    for fn in ('pine', 'bush', 'bellpost', 'hbell', 'lpot', 'smack', 'keelup', 'smackup', 'anchor', 'sbollard', 'mudlip'):
        setattr(type(b), '_draw_' + fn, (lambda f: (lambda self, *a: f(self, *a)))(globals()['_draw_' + fn]))
    ground(b)
    headland(b)
    sea_front(b)
    jetty(b)
    seabed(b)
    woods(b)
    # ---- buildings ----
    tolle(b)
    chapel(b)
    inn(b)
    cottage(b, 4, 14, 5, 'thatch', 'ochre', 5, 'red', wins=(7,), seed=17, chimney=P(3) + 6, boxes=True)   # house_a
    cottage(b, 11, 15, 5, 'slate', 'rose', 14, 'grn', wins=(12,), seed=19, chimney=P(1) + 4, shutters='grn')  # house_b
    shop(b)
    net_shed(b)
    lighthouse(b)
    # ---- the square ----
    VL.well(b, 20, 10)
    bellpost(b, 17, 13)
    VL.bench(b, P(23), P(14))
    # lamps on the square's kerb where the lanes come in, not spread over the grass (early-art r4)
    for (x, y) in ((15, 10), (25, 10)):        # r5: half as many lamp posts
        b.lamppost(x, y)
    # a fish seller's corner by the inn: a handcart, baskets of the catch (r4: the square was plain)
    VL.cart(b, P(22), P(8), load='fish')
    for (x, y) in ((P(24), P(9)), (P(24), P(10))):
        VL.basket(b, x, y, goods='fish')
    b.cells_attr(22, 8, 2, 1, SOLID)
    b.cells_attr(24, 9, 1, 2, SOLID)
    # ---- Tolle garden: fence with its gate at x 7, flowers ----
    fence(b, 4, 12, P(9) + 2, gaps=(7,))
    for fx in (P(4) + 8, P(8) + 8):                       # two identical beds (shared tiles)
        flowers(b, fx, P(8) + 6, 16, 6, 1, n=7)
    VL.planter(b, P(10), P(8), 1)
    # ---- trees ----
    for (x, y) in ((12, 7), (24, 14), (41, 14), (9, 15)):       # one tree, so they share tiles
        b.tree(x, y, seed=2, r=18)
    for (x, y, s) in ((19, 4, 2), (10, 13, 5)):
        pine(b, x, y, seed=s)
    for (x, y, s) in ((P(2) + 8, P(16), 1), (P(43), P(11), 2), (P(31), P(10), 3), (P(9), P(21) - 2, 4),
                      (P(27), P(20) + 4, 5), (P(35), P(5), 7)):
        bush(b, x, y, seed=1 + s % 2)
    # ---- the headland: Liss Tolle's stone, the chest corner ----
    mx, my = MARKER
    b.shadow_ellipse(P(mx) + 11, P(my) + 14, 7, 2, 1)
    m, b.mode = b.mode, 'mid'
    b.rect(P(mx) + 3, P(my) + 1, 10, 13, col('ston', 3))
    b.rect(P(mx) + 3, P(my) + 1, 3, 13, col('ston', 4))
    b.rect(P(mx) + 4, P(my), 8, 1, col('ston', 5))
    b.rect(P(mx) + 11, P(my) + 2, 2, 12, col('ston', 1))
    for k in range(3):
        b.rect(P(mx) + 6, P(my) + 4 + k * 3, 4, 1, col('ston', 1))
    b.px(P(mx) + 8, P(my) + 13, col('thrift', 1)); b.px(P(mx) + 9, P(my) + 13, col('thrift', 2))
    b.mode = m
    b.attr[my, mx] |= SOLID
    # ---- the net yard, by the shed ----
    lobster_pot(b, P(39), P(17) + 6)
    lobster_pot(b, P(34), P(18))
    VL.basket(b, P(33), P(17), 'fish')
    # ---- shop and inn clutter ----
    b.put('barrel', P(33), P(15)); b.put('crate', P(33), P(16) + 2); b.put('barrel', P(27), P(15) + 6)
    b.put('barrel', P(21) + 2, P(6) + 4)
    for (x, y) in ((33, 15), (33, 16), (27, 15), (21, 6)):
        b.attr[y, x] |= SOLID
    # ---- the jetty ----
    harbour_bell(b, 25, 23)
    for x in (14, 17, 23, 26):
        b.shadow_ellipse(P(x) + 10, P(25) + 12, 5, 2, 1)
        b._pending.append(('sbollard', P(x), P(25)))
        b.attr[25, x] |= SOLID
    VL.basket(b, P(15), P(23), 'fish')
    lobster_pot(b, P(22), P(23))
    b.attr[23, 15] |= SOLID
    b.attr[23, 22] |= SOLID
    b.flush()
    # ---- doors (warp cells: DOOR, not solid); the jetty's face is a step down (solid but the pier) ----
    for k, (x, y) in DOORS.items():
        if k != 'net':
            b.attr[y, x] = DOOR
    b.attr[26, 14:28] |= SOLID
    b.attr[26, 20] &= ~SOLID
    # ---- walkability below the wall ----
    b.attr[23:40, :] &= ~ENCOUNT
    for y in range(26, 35):
        for x in range(b.cw):
            if not b.attr[y, x] & SOLID and x != 20:
                b.attr[y, x] |= ENCOUNT
    b.attr[35:40, :] |= SOLID
    smoke_anim(b)


def smoke_anim(b):
    from ts_veil_city import add_anim
    spots = b.chimneys[:2]
    cells = set()
    for (x, y) in spots:
        for dx in (0, 1):
            for dy in (-1, 0):
                cells.add(((x + dx * 8) // C, (y + dy * 10) // C))
    cells = sorted(c for c in cells if 0 <= c[1] < CH)

    def draw(f):
        for (x, y) in spots:
            VL.smoke(b, x, y, f)
    if cells:
        add_anim(b, 'smoke', cells, 4, 16, draw)


# ---------------------------------------------------------------------------
def paint():
    b = Brindle()
    layout(b)
    return b


_PAINT = {}


def painted():
    if 'b' not in _PAINT:
        _PAINT['b'] = paint()
    return _PAINT['b']


def build_brindle(outdir=None, name='brindle'):
    from vc_kit import sub_scene
    b = painted()
    ts = Tileset(name)
    sub = sub_scene(b, *WINDOWS[name])
    sub.attr = sub.attr.copy()
    if name == 'brindle_bay':                    # the village above the wall is out of reach from below
        sub.attr[0:WALL_ROW - BAY_DY, :] |= SOLID
    else:                                        # the bay below the wall is not in this map
        pass
    grid, pals = to_tileset(sub, ts, 'br' if name == 'brindle' else 'bb')
    ts.add('void', V._blank(), attr=SOLID)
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
    b = painted()
    img = b.base.copy()
    img[b.midm] = b.mid[b.midm]
    img[b.ovm] = b.over[b.ovm]
    path = path or os.path.join(ROOT, 'build', 'room_brindle_city.png')
    Image.fromarray(img).save(path)
    dbg = img.copy()
    for cy in range(CH):
        for cx in range(CW):
            sl = (slice(cy * C, cy * C + C), slice(cx * C, cx * C + C))
            if b.attr[cy, cx] & SOLID:
                dbg[sl] = (dbg[sl] * 0.6 + np.array([120, 0, 0]) * 0.4).astype(np.uint8)
            elif b.attr[cy, cx] & ENCOUNT:
                dbg[sl] = (dbg[sl] * 0.8 + np.array([0, 0, 120]) * 0.2).astype(np.uint8)
    dbg[::16, :] = dbg[::16, :] // 2
    dbg[:, ::16] = dbg[:, ::16] // 2
    Image.fromarray(dbg).save(path.replace('.png', '_dbg.png'))
    return b


if __name__ == '__main__':
    import time
    t = time.time()
    if len(sys.argv) > 1 and sys.argv[1] == 'build':
        for nm in WINDOWS:
            build_brindle(os.path.join(ROOT, 'build', 'gfx'), nm)
    else:
        preview()
    print(f'{time.time() - t:.1f}s')
