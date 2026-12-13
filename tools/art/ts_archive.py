"""Archive Tower tilesets: the six rooms of the tower in Veil (Chapter 4),
painted whole at pixel level instead of auto-tiled from 16-px pieces.

Each room is a ROOMS entry: a floor shape (rounded rectangles, ellipses and
corridors in pixels), what its wall carries (bookcases, gear works, windows,
charts...), free-standing bookcases that follow arcs of circles, and floor
inlays (brass rings, a compass rose) or an oval rug. paint_room() projects it
the way the game draws everything (a 3/4 view: a wall shows a 32-px face above
any floor that lies below it, a case shows its top shifted up by its height),
so curved walls and curved stacks come out right without any 45-degree pieces.

Only cells that differ from the plain floor or the plain wall mass become
tiles (dedup also shares mirrored 8x8 tiles), so the straight runs of a wall
cost a few cells and each curve costs its own. The map side reads
build/gfx/archive_rooms.json ('f' plain floor, 'm' wall mass, 'p' painted
cell named <room>_<cx>_<cy>) through ch4.shell().

Palettes (1 is the Archive's own floor; 2, 4, 5, 6 as in ts_veil; 7 is made by
Tileset.unify from every 8x8 tile that mixes palettes: wall feet, rims, case
ends):
  1 floor   terrazzo creams, slate chips, brass inlay, red porphyry
"""

import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
from tileset import Tileset, SOLID, DOOR, COUNTER  # noqa: E402
import artkit as K  # noqa: E402
import ts_veil as V  # noqa: E402
from ts_veil import (P, H, S_OUT, MASS, MARB, D_OUT, WOOD, BRED, BBLUE, BGREEN, GILT, PAPER,  # noqa: E402
                     BRASS, IRON, FLAME, INK, COLD, B_OUT, GLASS, LIT, L_OUT)

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

FLOOR_PAL = H('#121218', '#3a3634', '#5c5752', '#7c766c', '#9c9484', '#b8ae9a', '#d0c6b0', '#e6dcc6',
              '#4c5266', '#687088', '#8c94aa', '#8a6224', '#c8a048', '#ecd480', '#7a3430')
PALS = [FLOOR_PAL] + V.PALS[1:]
FL_OUT = P(1, 1)
FL = [P(1, 2), P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]       # dark -> light terrazzo
SLATE_C = [P(1, 8), P(1, 9), P(1, 10)]
GOLD = [P(1, 11), P(1, 12), P(1, 13)]
PORPH = P(1, 14)

FH = 32          # wall face height (two cells)
RIM = 6          # wall top seen from above


def _rgb(i):
    return PALS[i // 16 - 1][i % 16]


def _shift_maps():
    """darker[c] / lighter[c]: the nearest colour of the same palette at about
    0.78x / 1.22x the brightness (for shading curved faces and floor shadow)."""
    dk = np.arange(128)
    lt = np.arange(128)
    for p in range(1, 7):
        cols = [(P(p, s), PALS[p - 1][s]) for s in range(2, 16)]
        for s in range(1, 16):
            i = P(p, s)
            r = PALS[p - 1][s]
            for tab, f in ((dk, 0.74), (lt, 1.25)):
                tgt = tuple(min(255, c * f) for c in r)
                best = min((c for c in cols if c[0] != i),
                           key=lambda c: sum((a - b) ** 2 for a, b in zip(c[1], tgt)))
                lum = sum(best[1]) - sum(r)
                if (f < 1 and lum < 0) or (f > 1 and lum > 0):
                    tab[i] = best[0]
    return dk, lt


DARK, LIGHT = _shift_maps()
BAYER = np.array([[(K.bayer(x, y)) for x in range(4)] for y in range(4)])


def bayer_grid(h, w):
    return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


# ---------------------------------------------------------------------------
# textures
def terrazzo(seed):
    """Terrazzo: warm cream ground with chips of grey, slate and the odd brass
    fleck; low contrast, no straight lines (tileable 16 px)."""
    r = random.Random(seed)
    c = Canvas(16, 16)
    n = K.tex(16, 16, [FL[3], FL[4], FL[4], FL[4], FL[4], FL[5]], scale=8, seed=seed, contrast=0.45)
    c.px = [row[:] for row in n.px]
    for _ in range(6):
        x, y = r.randrange(16), r.randrange(16)
        col = r.choice((FL[3], FL[3], SLATE_C[2], FL[5], FL[5]))
        c.set(x, y, col)
        if r.random() < 0.5:
            c.set((x + 1) % 16, y, col if col != FL[5] else FL[4])
        if r.random() < 0.3:
            c.set(x, (y + 1) % 16, FL[2] if col in (FL[2], FL[3]) else col)
    if r.random() < 0.6:
        c.set(r.randrange(16), r.randrange(16), GOLD[1])
    return c


def parquet(seed=1):
    c = Canvas(16, 16)
    for by in range(4):
        for bx in range(4):
            horiz = (bx + by) % 2 == 0
            tone = 2 + ((bx * 3 + by * 5 + seed) % 3)
            for y in range(4):
                for x in range(4):
                    xx, yy = bx * 4 + x, by * 4 + y
                    line = (y == 0) if horiz else (x == 0)
                    c.set(xx, yy, WOOD[tone - 1] if line else WOOD[min(4, tone)] if (x + y) % 5 == 0 else WOOD[tone])
    return c


def mass_tex():
    return K.tex(16, 16, [MASS[0], MASS[0], MASS[0], MASS[1]], scale=4, seed=2, contrast=0.4)


def _arr(cv):
    return np.array(cv.px, dtype=np.int32)


def tiled(cv, h, w, ox=0, oy=0):
    a = _arr(cv)
    reps = (h // a.shape[0] + 2, w // a.shape[1] + 2)
    t = np.tile(a, reps)
    return t[oy:oy + h, ox:ox + w]


# ---------------------------------------------------------------------------
# wall strips (32 px tall, any width; bottom row = just above the floor)
def book_strip(w, seed, period=96):
    """Continuous shelving: uprights at irregular spacing, three shelves of
    books (heights, gaps, leaning books), cupboard doors at the foot and a
    cornice. Repeats every `period` px (straight walls then cost few tiles)."""
    one = _book_strip(period, seed)
    c = Canvas(w, 32)
    for x in range(0, w, period):
        c.blit(one, x, 0, transparent=False)
    return c


def _book_strip(w, seed):
    r = random.Random(seed)
    c = Canvas(w, 32, WOOD[1])
    for x in range(w):
        c.set(x, 0, WOOD[4]); c.set(x, 1, WOOD[3]); c.set(x, 2, D_OUT)
        c.set(x, 30, WOOD[2]); c.set(x, 31, D_OUT)
    shelves = (3, 10, 17)
    x = 0
    while x < w:
        bay = r.choice((26, 30, 34, 38, 42))
        x1 = min(w, x + bay)
        if w - x1 < 22:
            x1 = w
        for k, y in enumerate(shelves):
            for yy in range(y, y + 6):
                for xx in range(x + 2, x1 - 1):
                    c.set(xx, yy, WOOD[0])
            V.books_row(c, y, 6, seed * 13 + x * 7 + k, x0=x + 2, x1=x1 - 1)
            c.hline(x + 1, y + 6, x1 - x - 1, WOOD[3])
        # bottom: cupboard doors with brass pulls
        for xx in range(x + 2, x1 - 1):
            for yy in range(24, 30):
                c.set(xx, yy, WOOD[2] if yy > 24 else WOOD[3])
        mid = (x + x1) // 2
        c.vline(mid, 24, 6, D_OUT)
        c.set(mid - 2, 27, GILT); c.set(mid + 2, 27, GILT)
        c.vline(x, 0, 31, WOOD[3]); c.vline(x + 1, 3, 27, WOOD[2])
        c.vline(x1 - 1, 3, 27, D_OUT)
        x = x1
    return c


def gear_strip(w, seed):
    """The Index Engine's works along the whole wall: iron plates, brass gears
    of many sizes meshing, a glowing conduit."""
    r = random.Random(seed)
    c = Canvas(w, 32, IRON[0])
    for x in range(w):
        c.set(x, 0, IRON[2]); c.set(x, 1, IRON[1]); c.set(x, 2, B_OUT)
        c.set(x, 30, IRON[1]); c.set(x, 31, B_OUT)
        if x % 23 == 0:
            c.vline(x, 3, 27, B_OUT)
    for y in (12, 25):
        c.hline(0, y, w, IRON[1])
    x = 4
    while x < w - 4:
        rr = r.choice((2.5, 3.5, 4.5, 5.5, 3))
        cy = r.choice((9, 14, 20, 22))
        for a in range(0, 360, 24):
            px = x + (rr + 1) * math.cos(math.radians(a))
            py = cy + (rr + 1) * math.sin(math.radians(a))
            c.set(int(round(px)), int(round(py)), BRASS[2])
        K.lit_ellipse(c, x, cy, rr, rr, BRASS[1:5])
        c.ellipse(x, cy, max(1, rr / 3), max(1, rr / 3), IRON[0])
        x += int(rr * 2 + r.choice((2, 3, 4)))
    for x in range(w):
        y = 27 + int(round(math.sin(x * 0.09) * 1.2))
        c.set(x, y, COLD); c.set(x, y + 1, IRON[2])
    return c


def case_strip(w, seed):
    """The south face of a free-standing case, 28 px tall."""
    r = random.Random(seed)
    c = Canvas(w, 28, WOOD[1])
    for x in range(w):
        c.set(x, 0, D_OUT); c.set(x, 27, D_OUT); c.set(x, 26, WOOD[2])
    x = 0
    while x < w:
        bay = r.choice((22, 26, 30, 34))
        x1 = min(w, x + bay)
        for k, y in enumerate((2, 9, 16)):
            for yy in range(y, y + 6):
                for xx in range(x + 2, x1 - 1):
                    c.set(xx, yy, WOOD[0])
            V.books_row(c, y, 6, seed * 17 + x * 5 + k, x0=x + 2, x1=x1 - 1)
            c.hline(x + 1, y + 6, x1 - x - 1, WOOD[3])
        for xx in range(x + 2, x1 - 1):
            c.set(xx, 23, WOOD[3]); c.set(xx, 24, WOOD[2]); c.set(xx, 25, WOOD[2])
        c.vline(x, 1, 26, WOOD[3]); c.vline(x1 - 1, 1, 26, D_OUT)
        x = x1
    return c


# ---------------------------------------------------------------------------
# geometry
def grid(h, w):
    ys, xs = np.mgrid[0:h, 0:w]
    return xs + 0.5, ys + 0.5


def shape_mask(sh, xs, ys):
    kind = sh[0]
    if kind == 'rect':
        _, x0, y0, x1, y1 = sh
        return (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)
    if kind == 'rrect':
        _, x0, y0, x1, y1, r = sh
        cx = np.clip(xs, x0 + r, x1 - r)
        cy = np.clip(ys, y0 + r, y1 - r)
        return ((xs - cx) ** 2 + (ys - cy) ** 2 <= r * r) & (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)
    if kind == 'ell':
        _, cx, cy, rx, ry = sh
        return ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2 <= 1
    raise ValueError(kind)


def shift_from(a, dy, dx, fill=False):
    """out[y][x] = a[y + dy][x + dx] (outside -> fill)."""
    h, w = a.shape
    out = np.full_like(a, fill)
    ys0, ys1 = max(0, -dy), min(h, h - dy)
    xs0, xs1 = max(0, -dx), min(w, w - dx)
    if ys0 < ys1 and xs0 < xs1:
        out[ys0:ys1, xs0:xs1] = a[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx]
    return out


def height_above(F, hmax):
    """For pixels not in F: the smallest k in 1..hmax with F at y + k (0 if none)."""
    v = np.zeros(F.shape, dtype=np.int32)
    for k in range(hmax, 0, -1):
        v[(~F) & shift_from(F, k, 0)] = k
    return v


def dist_to(M, n, diag=True):
    """Chamfer distance (1..n) from mask M for pixels outside it (0 inside or far)."""
    d = np.zeros(M.shape, dtype=np.int32)
    cur = M.copy()
    for k in range(1, n + 1):
        grow = cur | shift_from(cur, 1, 0) | shift_from(cur, -1, 0) | shift_from(cur, 0, 1) | shift_from(cur, 0, -1)
        if diag and k % 2 == 0:
            grow |= shift_from(cur, 1, 1) | shift_from(cur, -1, -1) | shift_from(cur, 1, -1) | shift_from(cur, -1, 1)
        d[grow & ~cur] = k
        cur = grow
    return d


# ---------------------------------------------------------------------------
def paint_room(spec):
    """Returns (colour array, walkable mask, class array) for a ROOMS entry."""
    W, Hh = spec['w'] * 16, spec['h'] * 16
    xs, ys = grid(Hh, W)
    seed = spec.get('seed', 1)
    bay = bayer_grid(Hh, W)
    F = np.zeros((Hh, W), bool)
    for sh in spec['floor']:
        F |= shape_mask(sh, xs, ys)
    for sh in spec.get('cut', ()):
        F &= ~shape_mask(sh, xs, ys)

    # ---- floor ----
    if spec.get('kind', 'terrazzo') == 'parquet':
        floor = tiled(parquet(), Hh, W)
    else:
        floor = tiled(terrazzo(seed), Hh, W)
    floor0 = floor.copy()
    col = np.where(F, floor, 0)
    walk = F.copy()
    special = np.zeros((Hh, W), bool)        # painted floor: never a plain cell

    for inl in spec.get('inlays', ()):
        k = inl[0]
        if k == 'ring':                       # brass ring set in the floor
            _, cx, cy, rr, wd = inl
            d = np.hypot(xs - cx, ys - cy) - rr
            m = F & (np.abs(d) <= wd / 2)
            col[m] = GOLD[1]
            col[m & (d < -wd / 2 + 1)] = GOLD[2]
            col[m & (d > wd / 2 - 1)] = GOLD[0]
            special |= m
        elif k == 'rose':                     # compass rose: porphyry and slate points in a brass ring
            _, cx, cy, rr = inl
            dx, dy = xs - cx, ys - cy
            dd = np.hypot(dx, dy)
            ang = np.arctan2(dy, dx)
            disc = F & (dd <= rr + 2)
            col[disc & (dd > rr - 3)] = GOLD[1]
            col[disc & (dd > rr)] = GOLD[0]
            col[disc & (dd <= rr - 3)] = FL[5]
            for npt, ln, wid, cA, cB in ((8, 0.78, 0.9, SLATE_C[0], SLATE_C[2]), (4, 0.95, 0.75, PORPH, GOLD[2])):
                a = (ang * npt / (2 * math.pi)) % 1.0           # 0..1 between points
                t = np.abs(a - 0.5) * 2                       # 1 at a point's axis
                lim = (rr - 3) * ln * np.clip((t - (1 - wid)) / wid, 0, 1)
                pm = disc & (dd <= lim)
                side = ((ang * npt / (2 * math.pi)) % 1.0) < 0.5
                col[pm & side] = cA
                col[pm & ~side] = cB
            col[disc & (dd <= 3)] = GOLD[2]
            col[disc & (dd <= 1.5)] = GOLD[0]
            special |= disc
        elif k == 'dais':                     # a raised round dais (the orrery's), stepped edge
            _, cx, cy, rr = inl
            dd = np.hypot((xs - cx), (ys - cy) * 1.0)
            m = F & (dd <= rr)
            ring = np.floor(dd[m] / 5) % 3
            col[m] = np.where(ring == 0, SLATE_C[1], np.where(ring == 1, PORPH, SLATE_C[2]))
            col[m & (dd > rr - 4)] = FL[5]
            col[m & (dd > rr - 2)] = FL[4]
            edge = F & (dd > rr) & (dd <= rr + 2) & (ys > cy)
            col[edge] = FL[1]
            col[F & (dd > rr) & (dd <= rr + 1) & (ys <= cy)] = FL[5]
            special |= m | edge
        elif k == 'rug':                      # oval rug (parquet rooms): gilt border, red band, blue field
            _, cx, cy, rx, ry = inl
            e = np.hypot((xs - cx) / rx, (ys - cy) / ry)
            m = F & (e <= 1)
            band = rx * (1 - e)                # approx. px from the edge
            field = np.where((((xs + ys) % 8) < 1) | (((xs - ys) % 8) < 1), BBLUE[1], BBLUE[0])
            col[m] = field[m]
            col[m & (band < 7)] = BRED[0]
            col[m & (band < 5) & (band >= 4)] = GILT
            col[m & (band < 2)] = GILT
            col[m & (band < 1)] = WOOD[1]
            ce = np.hypot((xs - cx) / (rx * 0.35), (ys - cy) / (ry * 0.35))
            mm = m & (ce <= 1)
            col[mm] = BRED[0]
            col[mm & (np.floor(xs) % 6 == 2) & (np.floor(ys) % 4 == 1)] = GILT
            col[m & (ce > 0.86) & (ce <= 1)] = GILT
            col[m & (ce > 1) & (ce <= 1.12)] = BRED[1]
            special |= m
        elif k == 'spill':                    # dark slick (ink) on the floor
            _, cx, cy, rx, ry = inl
            m = F & ((((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2) <= 1 + 0.25 * np.sin(xs * 0.7) * np.cos(ys * 0.5))
            col[m] = INK[0]
            special |= m

    # ---- the wall: face above any floor below it, then the rim, then mass ----
    v = height_above(F, FH)
    face = v > 0
    strip_cv = spec['strip'](W, seed)
    for (fx, fcv) in spec.get('features', ()):
        strip_cv.blit(fcv, fx, 0, transparent=False)
    strip = _arr(strip_cv)
    fy, fx_ = np.nonzero(face)
    col[fy, fx_] = strip[FH - v[fy, fx_], fx_]
    # curvature shading: the foot line's slope (NW curves face away from the light)
    yfoot = np.where(face, ys - 0.5 + v, np.nan)
    slope = (shift_from(yfoot, 0, 1, np.nan) - shift_from(yfoot, 0, -1, np.nan)) / 2
    slope = np.nan_to_num(slope, nan=0.0)
    # symmetric (rooms are mirrored to share tiles): the steeper the curve, the darker
    dk = face & (np.abs(slope) > 0.25) & (bay < np.clip((np.abs(slope) - 0.25) * 0.5, 0, 0.6))
    col[dk] = DARK[col[dk]]
    # the face's open end where a curve meets a straight side wall: a dark edge
    solid_all = F | face
    end = face & (~shift_from(solid_all, 0, -1) | ~shift_from(solid_all, 0, 1))
    col[end] = D_OUT
    drim = dist_to(solid_all, RIM + 1)
    rim = (drim > 0) & ~solid_all
    rim_cols = {1: S_OUT, 2: MARB[3], 3: MARB[5], 4: MARB[4], 5: MARB[3], 6: MARB[2], 7: S_OUT}
    for k, c in rim_cols.items():
        col[rim & (drim == k)] = c
    mass = ~(solid_all | rim)
    mt = tiled(mass_tex(), Hh, W)
    col[mass] = mt[mass]

    # floor shadows: under the wall face (deep), and east of west walls
    up = np.zeros((Hh, W), np.int32)
    for k in range(7, 0, -1):
        up[F & ~shift_from(F, -k, 0)] = k
    lf = np.zeros((Hh, W), np.int32)
    for k in range(4, 0, -1):
        lf[F & ~shift_from(F, 0, -k)] = k
    sh = F & (((up > 0) & ((up <= 2) | (bay < (7 - up) / 6.0))) | ((lf > 0) & (bay < (5 - lf) / 6.0)))
    col[sh] = DARK[col[sh]]
    special |= sh

    # ---- free-standing curved cases (drawn back to front) ----
    cases = sorted(spec.get('cases', ()), key=lambda c: c[1] + c[2] * math.sin(math.radians((c[3] + c[4]) / 2)))
    HC, DEP = 28, 10
    cstrip = _arr(case_strip(W, seed + 5))
    for (cx, cy, rr, a0, a1) in cases:
        dd = np.hypot(xs - cx, ys - cy)
        ang = (np.degrees(np.arctan2(ys - cy, xs - cx))) % 360
        lo, hi = a0 % 360, a1 % 360
        inang = (ang >= lo) & (ang <= hi) if lo <= hi else (ang >= lo) | (ang <= hi)
        foot = (np.abs(dd - rr) <= DEP / 2) & inang
        # height above the footprint's south edge: the largest k with foot at y + k
        vv = np.full((Hh, W), -1, np.int32)
        for k in range(0, HC + DEP + 1):
            vv[shift_from(foot, k, 0)] = k
        proj = vv >= 0
        top = proj & ((vv > HC) | shift_from(foot, HC, 0))
        cface = proj & ~top
        # contact shadow down and to the right
        csh = shift_from(proj, -3, -2) & ~proj & F
        col[csh] = DARK[col[csh]]
        special |= csh
        yy, xx = np.nonzero(cface)
        hv = np.clip(vv[yy, xx], 0, HC)
        col[yy, xx] = cstrip[np.clip(HC - hv, 0, HC - 1), xx]
        col[top] = WOOD[3]
        tedge = top & ~shift_from(top, -1, 0)
        col[tedge] = WOOD[4]
        # end panels: within 3 px (arc length) of either end
        arcd = np.minimum(np.abs(((ang - lo + 180) % 360) - 180), np.abs(((ang - hi + 180) % 360) - 180))
        arcpx = np.radians(arcd) * rr
        # an end panel is judged at the pixel's foot
        endp = cface & (shift_from(arcpx, 0, 0) < 3)
        col[endp] = WOOD[2]
        outl = proj & (~shift_from(proj, 0, 1) | ~shift_from(proj, 0, -1) | ~shift_from(proj, -1, 0)
                       | ~shift_from(proj, 1, 0))
        col[outl] = D_OUT
        walk &= ~proj
        special |= proj

    for (x0, y0, cv) in spec.get('decals', ()):
        a = _arr(cv)
        sub = col[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
        m = (a % 16) != 0
        sub[m] = a[m]
        special[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] |= m

    cls = np.where(F, 1, np.where(mass, 0, 2))
    plain_floor = F & ~special
    mir = spec.get('mirror')
    if mir:
        side, keep = mir
        outs = []
        for a in (col, walk, cls, plain_floor, floor):
            b = a.copy()
            if side == 'L':
                b[:, W // 2:] = a[:, :W // 2][:, ::-1]
            else:
                b[:, :W // 2] = a[:, W // 2:][:, ::-1]
            for (x0, y0, x1, y1) in keep:
                b[y0:y1, x0:x1] = a[y0:y1, x0:x1]
            outs.append(b)
        col, walk, cls, plain_floor, floor = outs
    return dict(col=col, walk=walk, cls=cls, plain=plain_floor, floor=floor, floor0=floor0)


def room_cells(name, spec, ts):
    """Add the painted cells of a room to the tileset; returns its cell map rows
    and the canvases (for unify)."""
    r = paint_room(spec)
    col, walk, cls, plain, floor, floor0 = r['col'], r['walk'], r['cls'], r['plain'], r['floor'], r['floor0']
    w, h = spec['w'], spec['h']
    rows = []
    cells = {}
    for cy in range(h):
        row = ''
        for cx in range(w):
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            if plain[sl].all() and (col[sl] == floor0[sl]).all():
                row += 'f'
                continue
            if plain[sl].all() and (col[sl] == floor0[sl][:, ::-1]).all():
                row += 'g'                 # the floor mirrored (mapc '~h')
                continue
            if (cls[sl] == 0).all():
                row += 'm'
                continue
            blocked = 1.0 - walk[sl].mean()
            # walkable when the feet (lower half) are clear enough
            low = 1.0 - walk[cy * 16 + 6:cy * 16 + 16, cx * 16:cx * 16 + 16].mean()
            attr = SOLID if (blocked > 0.45 or low > 0.3) else 0
            cv = Canvas(16, 16)
            cv.px = col[sl].tolist()
            cells[f'{name}_{cx}_{cy}'] = (cv, attr)
            row += 'p'
        rows.append(row)
    return rows, cells


# ---------------------------------------------------------------------------
def C(n):
    return n * 16


def _feat(fn, *a, **kw):
    return fn(*a, **kw)


def label_case(seed, plate=True):
    """One bay of the wall shelving with a brass label plate (the Gallery's
    six labelled cases): 16 px of the strip."""
    c = _book_strip(16, seed)
    c.vline(0, 0, 31, WOOD[3]); c.vline(15, 3, 27, D_OUT)
    if plate:
        c.rect(4, 4, 8, 4, BRASS[3]); c.hline(4, 4, 8, BRASS[4]); c.hline(4, 7, 8, BRASS[1])
        c.hline(6, 6, 4, B_OUT)
    return c


def rooms():
    """The tower's rooms. Coordinates in pixels (C(n) = cell n); every room is
    mirrored about its middle (mirror: side kept, rects painted as drawn)."""
    window_lit = V.window_face(12, lit=True)
    chart = V.chart_face(19)
    chart2 = V.chart_face(33)
    R = {}
    # The Stacks: a round hall of curved stacks around a compass rose
    c1 = (C(16), C(15))
    R['archive_1'] = dict(
        w=32, h=32, seed=3, strip=lambda w, s: book_strip(w, s),
        floor=[('rrect', C(2), C(3), C(30), C(30), 104), ('rect', C(29), C(11), C(32), C(13)),
               ('ell', C(16), C(29) + 8, 44, 30)],
        features=[(C(15), chart)],
        inlays=[('rose', *c1, 34), ('ring', *c1, 58, 3)],
        cases=[(*c1, 92, 200, 254), (*c1, 92, 110, 152), (*c1, 160, 205, 245), (*c1, 160, 132, 158)],
        mirror=('L', [(C(27), C(8), C(32), C(15)), (C(16), 0, C(17), C(3))]),
    )
    # The Reading Room: parquet, an oval rug ringed by reading tables, lit windows
    R['archive_2'] = dict(
        w=30, h=26, seed=5, kind='parquet', strip=lambda w, s: book_strip(w, s),
        floor=[('rrect', C(2), C(3), C(28), C(24), 88), ('ell', C(15), C(23) + 8, 40, 26)],
        features=[(C(7), window_lit), (C(12), window_lit)],
        inlays=[('rug', C(15), C(13), 118, 70)],
        cases=[(C(15), C(13), 176, 128, 152)],
        mirror=('L', []),
    )
    # The Orrery Gallery: the orrery on a round dais, a brass ring, cases on the diagonals
    c3 = (C(15), C(12))
    R['archive_3'] = dict(
        w=30, h=28, seed=7, strip=lambda w, s: book_strip(w, s),
        floor=[('rrect', C(2), C(3), C(28), C(27), 96), ('rect', C(27), C(18), C(30), C(20))],
        features=[(C(6), chart), (C(9), label_case(1)), (C(11), label_case(2)), (C(13), label_case(3))],
        inlays=[('dais', *c3, 30), ('ring', *c3, 70, 3)],
        cases=[(*c3, 100, 214, 248), (*c3, 124, 112, 148)],
        mirror=('L', [(C(26), C(16), C(30), C(22))]),
    )
    # The Index: the Engine's gear works all round, brass rings in the floor
    c4 = (C(12), C(11))
    R['archive_top'] = dict(
        w=24, h=20, seed=9, strip=lambda w, s: gear_strip(w, s),
        floor=[('rrect', C(2), C(3), C(22), C(19), 80), ('ell', C(12), C(18) + 8, 34, 24)],
        inlays=[('ring', *c4, 52, 3), ('ring', *c4, 96, 2), ('rose', C(12), C(15), 18)],
        cases=[(*c4, 100, 118, 142)],
        mirror=('L', []),
    )
    # The Pulping Room: the pulping engine in the wall, ink on the floor
    R['archive_pulp'] = dict(
        w=22, h=16, seed=11, strip=lambda w, s: _pulp_strip(w, s),
        floor=[('rrect', C(2), C(3), C(20), C(14), 64), ('rect', 0, C(7), C(3), C(9))],
        inlays=[('spill', C(14), C(10), 14, 7), ('spill', C(7), C(11), 10, 5)],
        cases=[],
        mirror=('R', [(0, C(5), C(5), C(11)), (C(3), C(9), C(11), C(13))]),
    )
    # The Lost Works: parquet, a worn rug, Hob's desk
    R['archive_lost'] = dict(
        w=20, h=14, seed=13, kind='parquet', strip=lambda w, s: book_strip(w, s),
        floor=[('rrect', C(2), C(3), C(18), C(12), 56), ('rect', 0, C(6), C(3), C(8))],
        features=[(C(14), chart2)],
        inlays=[('rug', C(10), C(8), 72, 30)],
        cases=[],
        mirror=('R', [(0, C(4), C(5), C(10))]),
    )
    return R


def _pulp_strip(w, s):
    c = book_strip(w, s)
    g = gear_strip(C(8), s + 1)
    c.blit(g, C(7), 0, transparent=False)
    return c


# one tileset per pair of rooms (each room costs 160-530 tiles of its own)
ROOM_SETS = {
    'archive': ('archive_1', 'archive_pulp'),
    'archive_read': ('archive_2', 'archive_lost'),
    'archive_hi': ('archive_3', 'archive_top'),
}


def build_archive(name, outdir=None):
    ts = Tileset(name)
    for i, pal in enumerate(PALS, 1):
        ts.palette(i, pal)
    ts.cycle(5, 10, 3, 7)        # lamp flames
    tz = terrazzo(3)
    ts.add('void', mass_tex(), attr=SOLID)
    ts.add('marble', tz)
    ts.add('marble2', terrazzo(11))
    ts.add('marble3', terrazzo(17))
    pq = parquet()
    ts.add('parquet', pq)
    ts.canon = {'marble2': 'marble', 'marble3': 'marble'}
    ts.void = [MASS[0], MASS[1]]
    ts.shadows = {}
    specs = rooms()
    canv = []
    layout = {}
    room_tiles = {}
    for rn in ROOM_SETS[name]:
        rows, cells = room_cells(rn, specs[rn], ts)
        layout[rn] = dict(rows=rows, floor='parquet' if specs[rn].get('kind') == 'parquet' else 'marble')
        canv += [cv for cv, _ in cells.values()]
        room_tiles[rn] = cells
    ts.unify(canv, 7)
    for rn, cells in room_tiles.items():
        n0 = len(ts.chr) // 32
        for nm, (cv, attr) in cells.items():
            ts.add(nm, cv, attr=attr)
        layout[rn]['tiles'] = len(ts.chr) // 32 - n0
    _furniture(ts, tz, pq)
    ts.layout = layout
    if outdir:
        ts.build(outdir)
        path = os.path.join(outdir, 'archive_rooms.json')
        old = json.load(open(path)) if os.path.exists(path) else {}
        old.update({k: v['rows'] for k, v in layout.items()})
        old.update({k + ':floor': v['floor'] for k, v in layout.items()})
        json.dump(old, open(path, 'w'), indent=0)
    return ts


def _furniture(ts, tz, pq):
    V.add_props(ts, tz, tz, pq, only={'bookpile', 'bookpile_p', 'papers', 'ink', 'desk', 'rtable', 'rtable_p',
                                       'chair', 'cart', 'globe', 'rlamp', 'rlamp_out', 'gearpile', 'candles',
                                       'grille'})
    V.add_archive_pictures(ts)
    mass = mass_tex()
    # stairs on the floor
    def stair(down):
        c = Canvas(16, 16)
        for k in range(4):
            y = k * 4
            tone = (3 - k) if down else (k + 1)
            tone = max(0, min(5, tone + 1))
            c.rect(0, y, 16, 4, FL[tone])
            c.hline(0, y, 16, FL[min(5, tone + 1)])
            c.hline(0, y + 3, 16, FL_OUT)
        if down:
            for y in range(8, 16):
                for x in range(16):
                    if K.bayer(x, y) < (y - 8) / 8:
                        c.set(x, y, FL_OUT)
        c.vline(0, 0, 16, FL_OUT); c.vline(15, 0, 16, FL_OUT)
        return c
    ts.add('stairs_dn', stair(True), attr=DOOR)
    ts.add('stairs_up', stair(False), attr=DOOR)
    for nm, fc in (('cards', V.cards_face(24)),):
        ts.add(nm + '2', fc.sub(0, 0, 16, 16), attr=SOLID)
        ts.add(nm, tz, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='marble')
    af = V.arch_face(27)
    t = mass.copy(); t.blit(af.sub(0, 0, 16, 16), 0, 0)
    ts.add('arch_in2', t, attr=SOLID)
    ts.add('arch_in', tz, upper=af.sub(0, 16, 16, 16), attr=DOOR, upper_pri=False, base='marble')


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
        # debug: cell grid, solid cells tinted
        d = ImageDraw.Draw(img, 'RGBA')
        ts = Tileset('tmp')
        rows, cells = room_cells(rn, specs[rn], ts)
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
        print(rn, 'saved')
