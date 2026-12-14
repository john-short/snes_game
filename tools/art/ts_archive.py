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
build/gfx/archive_rooms.json ('m' wall mass, 'p' painted cell named
<room>_<cx>_<cy>, a letter per plain floor metatile listed in '<room>:names')
through ch4.shell().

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
CREAM = P(1, 8)
SLATE_C = [P(1, 9), P(1, 10), P(1, 11)]
GOLD = [P(1, 12), P(1, 13), P(1, 14)]
PORPH = P(1, 15)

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
TONES = (
    # base ramp (dark -> light), chips (small, medium, large)
    ([FL[3], FL[4], FL[4], FL[4], FL[5]], (FL[5], FL[2], SLATE_C[1]), (FL[2], SLATE_C[2]), (PORPH,)),
    ([FL[2], FL[3], FL[3], FL[3], FL[4]], (FL[4], FL[1], PORPH), (FL[5], FL[1]), (SLATE_C[1],)),
    ([SLATE_C[0], SLATE_C[1], SLATE_C[1], SLATE_C[1], SLATE_C[2]], (SLATE_C[2], FL[5], SLATE_C[0]), (FL[4], FL[5]), (FL[3],)),
)


def terrazzo(seed, tone=0):
    """Terrazzo (tileable 16 px): a soft ground with aggregate in three sizes
    and two tones. tone 0 cream, 1 warm umber, 2 blue slate (the panels
    between the brass strips take different tones)."""
    ramp, small, med, big = TONES[tone]
    r = random.Random(seed * 31 + tone)
    c = Canvas(16, 16)
    n = K.tex(16, 16, ramp, scale=8, seed=seed + tone, contrast=0.5)
    c.px = [row[:] for row in n.px]
    for _ in range(7):                                     # small chips
        c.set(r.randrange(16), r.randrange(16), r.choice(small))
    for _ in range(3):                                     # medium: 2x1 / 1x2
        x, y, col = r.randrange(16), r.randrange(16), r.choice(med)
        c.set(x, y, col)
        if r.random() < 0.5:
            c.set((x + 1) % 16, y, col)
        else:
            c.set(x, (y + 1) % 16, col)
    if r.random() < 0.8:                                   # one large chip (3 px L)
        x, y, col = r.randrange(16), r.randrange(16), r.choice(big)
        for (dx, dy) in ((0, 0), (1, 0), (0, 1)):
            c.set((x + dx) % 16, (y + dy) % 16, col)
    if tone == 0 and r.random() < 0.6:
        c.set(r.randrange(16), r.randrange(16), GOLD[1])
    return c


HB_A, HB_K = 8, 4        # herringbone: board width unit (px along a diagonal), boards HB_K units long
HB_PX, HB_PY = 32, 16     # the floor repeats every K*A = 32 px across and A = 8 (so 16) px down


def herring_field(h, w):
    """Real 45-degree herringbone (art r6): staves about 6 px wide and 23 px
    long (4:1) laid on the diagonals, meeting in zigzag columns 16 px wide;
    1-px dark joints, three close tones by stave. Built in rotated unit coords
    u = (x+y)/A, v = (y-x)/A where it is the textbook 1xK herringbone (lattice
    (1,1), (K,-K)); in pixels it repeats every A down and K*A across: two plain
    floor cells cover it (a 48-px repeat looked better but tripled the tiles)."""
    A, K = HB_A, HB_K
    pad = 2 * K + 2
    yy, xx = np.mgrid[0:h + 1, 0:w + 1]
    u = (xx + yy) // A
    v = (yy - xx + 8 * HB_PX) // A
    u0, v0 = u.min() - pad, v.min() - pad
    U, V = u.max() + pad - u0 + 1, v.max() + pad - v0 + 1
    owner = np.full((U, V), -1, np.int64)
    tone = np.zeros((U, V), np.int32)
    tones = [WOOD[3], WOOD[4], WOOD[3], WOOD[3], WOOD[3], WOOD[4], WOOD[3], WOOD[4]]
    rng = random.Random(5)
    pick = [[rng.randrange(len(tones)) for _ in range(2)] for _ in range(2)]
    n = 0
    tmax = (U + V) // 2 + 2 * K + 4
    for t1 in range(-tmax, tmax + 1):
        for t2 in range(-tmax // K - 2, tmax // K + 3):
            ou, ov = t1 + K * t2, t1 - K * t2
            for bid, cells in ((0, [(i, 0) for i in range(K)]), (1, [(0, j) for j in range(1, K + 1)])):
                n += 1
                tv = WOOD[3]                                   # art r7: one stave tone, the joints carry the pattern
                for cu, cv in cells:
                    iu, iv = ou + cu - u0, ov + cv - v0
                    if 0 <= iu < U and 0 <= iv < V:
                        owner[iu, iv] = n
                        tone[iu, iv] = tv
    own = owner[u - u0, v - v0]
    col = tone[u - u0, v - v0]
    edge = (own[1:, 1:] != own[1:, :-1]) | (own[1:, 1:] != own[:-1, 1:])
    out = np.where(edge, WOOD[2], col[1:, 1:])
    # a little grain: a lighter fleck now and then along the staves (period-safe: 32x16)
    gx, gy = xx[1:, 1:] % 32, yy[1:, 1:] % 16
    out = np.where(~edge & ((gx * 5 + gy * 11) % 23 == 0), WOOD[4], out)
    knot = (((xx[1:, 1:] % 32) * 7 + (yy[1:, 1:] % 16) * 13) % 41 == 0) & ~edge
    out = np.where(knot, WOOD[2], out)
    return out.astype(np.int32)


def parquet(seed=1):
    """The first 16x16 cell of the herringbone (the plain 'parquet' metatile
    and the ground the props are drawn on)."""
    c = Canvas(16, 16)
    c.px = herring_field(16, 16).tolist()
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
SIDE = 14        # side walls: low shelving seen at a slant, this wide
TOP = 9          # moulded wall top


def floor_tiles(kind):
    """The plain floor metatiles a painted room may leave as plain cells:
    [(name, 16x16 index array)], mirrored ones named '<name>~h'."""
    if kind == 'parquet':                    # the two cells of one herringbone repeat
        f = herring_field(HB_PY, HB_PX)
        return [('parquet', f[:, :16]), ('parquet_b', f[:, 16:])]
    out = []
    for t, nm in enumerate(('marble', 'marble_t1', 'marble_t2')):
        a = _arr(terrazzo(3, t))
        out += [(nm, a), (nm + '~h', a[:, ::-1])]
    return out


def tone_field(spec, xs, ys, F):
    """Per-pixel terrazzo tone and the brass divider strips (art r5 R2):
    concentric rings and radial spokes round the room's centre, panels in
    alternating tones, a darker band by the walls."""
    pan = spec.get('panels')
    tone = np.zeros(F.shape, np.int32)
    strip = np.zeros(F.shape, bool)
    shade = np.zeros(F.shape, bool)
    if not pan:
        return tone, strip, shade
    cx, cy = pan['c']
    dx, dy = xs - cx, ys - cy
    dd = np.hypot(dx, dy)
    ang = np.degrees(np.arctan2(dy, dx)) % 360
    rings = pan['rings']
    ri = np.zeros(F.shape, np.int32)
    for r in rings:
        ri += dd > r
    n = pan['spokes']
    ph = pan.get('phase', 0.0)
    si = np.floor(((ang + ph) % 360) / (360.0 / n)).astype(np.int32)
    for k, t in enumerate(pan['tones']):
        m = ri == k
        if isinstance(t, tuple):
            tone[m] = np.where(si[m] % 2 == 0, t[0], t[1])
        else:
            tone[m] = t
    for r in rings:                                # 2-px rings, a shadow pixel outside
        e = dd - r
        strip |= (e > -1.0) & (e <= 1.0)
        shade |= (e > 1.0) & (e <= 2.0)
    first = pan.get('spokes_from', 1)              # spokes only outside this ring
    rad = np.radians(((ang + ph) % (360.0 / n)))
    perp = dd * np.sin(np.minimum(rad, np.radians(360.0 / n) - rad))
    last = pan.get('spokes_to', len(rings))        # ... and inside this one
    band = (ri >= first) & (ri <= last)
    strip |= band & (perp <= 1.0)
    shade |= band & (perp > 1.0) & (perp <= 2.0) & (dy > 0) & ~strip
    return tone, strip & F, shade & F & ~strip


def draw_case(col, walk, special, F, xs, ys, bay, cstrip, case):
    """A free-standing bookcase along an arc: footprint, front face, top board,
    end panels, outline and a soft contact shadow below and to the right."""
    HC, DEP = 28, 10
    Hh, W = col.shape
    cx, cy, rr, a0, a1 = case
    dd = np.hypot(xs - cx, ys - cy)
    ang = (np.degrees(np.arctan2(ys - cy, xs - cx))) % 360
    lo, hi = a0 % 360, a1 % 360
    inang = (ang >= lo) & (ang <= hi) if lo <= hi else (ang >= lo) | (ang <= hi)
    foot = (np.abs(dd - rr) <= DEP / 2) & inang
    vv = np.full((Hh, W), -1, np.int32)
    for k in range(0, HC + DEP + 1):
        vv[shift_from(foot, k, 0)] = k
    proj = vv >= 0
    top = proj & ((vv > HC) | shift_from(foot, HC, 0))
    cface = proj & ~top
    for k in range(1, 8):                         # contact shadow (art r5: the stacks floated)
        m = shift_from(foot, -k, -min(k // 2, 3)) & ~proj & F
        m &= (k <= 3) | (bay < (8 - k) / 6.0)
        col[m] = DARK[col[m]]
        special |= m
    yy, xx = np.nonzero(cface)
    hv = np.clip(vv[yy, xx], 0, HC)
    col[yy, xx] = cstrip[np.clip(HC - hv, 0, HC - 1), xx]
    col[top] = WOOD[3]
    col[top & ~shift_from(top, -1, 0)] = WOOD[4]
    arcd = np.minimum(np.abs(((ang - lo + 180) % 360) - 180), np.abs(((ang - hi + 180) % 360) - 180))
    col[cface & (np.radians(arcd) * rr < 3)] = WOOD[2]
    outl = proj & (~shift_from(proj, 0, 1) | ~shift_from(proj, 0, -1) | ~shift_from(proj, -1, 0)
                   | ~shift_from(proj, 1, 0))
    col[outl] = D_OUT
    walk &= ~proj
    special |= proj


SHADOW = 255     # decal pixel value: darken what is under it


def put_decal(col, walk, special, x0, y0, cv, block=False):
    a = _arr(cv)
    h, w = a.shape
    sub = col[y0:y0 + h, x0:x0 + w]
    a = a[:sub.shape[0], :sub.shape[1]]
    shd = a == SHADOW
    sub[shd] = DARK[sub[shd]]
    m = ((a % 16) != 0) & ~shd
    sub[m] = a[m]
    m = m | shd
    special[y0:y0 + h, x0:x0 + w] |= m
    if block:
        walk[y0:y0 + h, x0:x0 + w] &= ~m


def paint_room(spec):
    """Paint a ROOMS entry. Returns a dict of arrays: col (colour), walk,
    cls (0 mass, 1 floor, 2 wall), plain (floor cells nothing was drawn on)."""
    W, Hh = spec['w'] * 16, spec['h'] * 16
    xs, ys = grid(Hh, W)
    seed = spec.get('seed', 1)
    bay = bayer_grid(Hh, W)
    F = np.zeros((Hh, W), bool)
    for sh in spec['floor']:
        F |= shape_mask(sh, xs, ys)
    for sh in spec.get('cut', ()):
        F &= ~shape_mask(sh, xs, ys)

    # ---- floor: tone panels between brass strips (terrazzo) or chevron parquet ----
    if spec.get('kind', 'terrazzo') == 'parquet':
        floor = herring_field(Hh, W)
        bstrip = np.zeros((Hh, W), bool)
        bshade = bstrip.copy()
    else:
        tone, bstrip, bshade = tone_field(spec, xs, ys, F)
        if 'border' in spec:                      # a darker band along the walls behind a brass line
            ishape, btone = spec['border']
            inner = shape_mask(ishape, xs, ys)
            tone = np.where(F & ~inner, btone, tone)
            er = inner.copy()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                er &= shift_from(inner, *d, fill=True)
            grow = inner.copy()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                grow |= shift_from(inner, *d)
            bstrip = bstrip | (F & inner & ~er)
            bshade = (bshade | (F & grow & ~inner)) & ~bstrip
        texs = [tiled(terrazzo(3, t), Hh, W) for t in range(3)]
        floor = np.choose(tone, texs)
    col = np.where(F, floor, 0)
    walk = F.copy()
    special = np.zeros((Hh, W), bool)        # painted floor: never a plain cell
    col[bstrip] = GOLD[1]
    col[bstrip & shift_from(~bstrip, -1, 0)] = GOLD[2]       # lit upper edge
    col[bshade] = DARK[col[bshade]]
    special |= bstrip | bshade

    for inl in spec.get('inlays', ()):
        k = inl[0]
        if k == 'ring':                       # a broad brass ring: 2 px, lit inside, shadow pixel outside
            _, cx, cy, rr, wd = inl
            d = np.hypot(xs - cx, ys - cy) - rr
            m = F & (np.abs(d) <= wd / 2)
            col[m] = GOLD[1]
            col[m & (d < -wd / 2 + 1)] = GOLD[2]
            sh = F & (d > wd / 2) & (d <= wd / 2 + 1)
            col[sh] = DARK[col[sh]]
            special |= m | sh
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
                a = (ang * npt / (2 * math.pi)) % 1.0
                t = np.abs(a - 0.5) * 2
                lim = (rr - 3) * ln * np.clip((t - (1 - wid)) / wid, 0, 1)
                pm = disc & (dd <= lim)
                side = a < 0.5
                col[pm & side] = cA
                col[pm & ~side] = cB
            col[disc & (dd <= 3)] = GOLD[2]
            col[disc & (dd <= 1.5)] = GOLD[0]
            special |= disc
        elif k == 'dais':                     # a raised round dais (the orrery's), stepped edge
            _, cx, cy, rr = inl
            dd = np.hypot((xs - cx), (ys - cy))
            m = F & (dd <= rr)
            # art r10: no bullseye. A slate disc with one tilted brass orbit off the centre,
            # three planets on it and a porphyry wedge on one side (the season the orrery shows)
            col[m] = SLATE_C[1]
            ang = np.degrees(np.arctan2(ys - cy, xs - cx)) % 360
            col[m & (ang > 200) & (ang < 250) & (dd > 8)] = PORPH
            ca, sa = math.cos(math.radians(28)), math.sin(math.radians(28))
            ox, oy = cx + 3, cy - 2
            u = (xs - ox) * ca + (ys - oy) * sa
            w = -(xs - ox) * sa + (ys - oy) * ca
            e = np.hypot(u / (rr * 0.72), w / (rr * 0.38))
            col[m & (np.abs(e - 1) < 0.07)] = GOLD[1]
            for t, pc in ((40, GOLD[2]), (160, BRED[0]), (285, SLATE_C[2])):
                pu, pw = rr * 0.72 * math.cos(math.radians(t)), rr * 0.38 * math.sin(math.radians(t))
                px, py = ox + pu * ca - pw * sa, oy + pu * sa + pw * ca
                col[m & (np.hypot(xs - px, ys - py) <= 2.2)] = pc
            col[m & (dd > rr - 4)] = FL[5]
            col[m & (dd > rr - 2)] = FL[4]
            edge = F & (dd > rr) & (dd <= rr + 3) & (ys > cy)
            col[edge] = FL[1]
            col[F & (dd > rr) & (dd <= rr + 1) & (ys <= cy)] = FL[5]
            special |= m | edge
        elif k == 'rug':                      # oval rug (parquet rooms): gilt border, red band, blue field
            _, cx, cy, rx, ry = inl
            e = np.hypot((xs - cx) / rx, (ys - cy) / ry)
            m = F & (e <= 1)
            band = rx * (1 - e)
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
            # the rug's shadow on the boards below it
            sh = F & ~m & (np.hypot((xs - cx - 2) / rx, (ys - cy - 3) / ry) <= 1)
            col[sh] = DARK[col[sh]]
            special |= m | sh
        elif k == 'runner':                   # a long worn runner laid at a slant (art r6: no bullseye)
            _, cx, cy, L, wd, ang = inl
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            al = (xs - cx) * ca + (ys - cy) * sa
            ac = -(xs - cx) * sa + (ys - cy) * ca
            m = F & (np.abs(al) <= L / 2) & (np.abs(ac) <= wd / 2)
            eb = wd / 2 - np.abs(ac)
            col[m] = np.where((np.floor(al) % 10) < 5, BGREEN[0], BGREEN[1])[m]
            col[m & (eb < 4)] = BRED[0]
            col[m & (eb < 2.5) & (eb >= 1.5)] = GILT
            col[m & (eb < 1)] = WOOD[1]
            worn = m & (eb > 5) & (np.abs(al + L * 0.12) < L * 0.18) & (bay < 0.45)
            col[worn] = WOOD[3]                  # worn through to the boards where people walk
            fr = F & ~m & (np.abs(ac) <= wd / 2 - 1) & (np.abs(al) <= L / 2 + 3) & ((np.floor(ac) % 2) == 0)
            col[fr] = PAPER[0]                   # fringes at both ends
            sh = F & ~m & ~fr & (np.abs((xs - cx - 1) * ca + (ys - cy - 2) * sa) <= L / 2) & \
                (np.abs(-(xs - cx - 1) * sa + (ys - cy - 2) * ca) <= wd / 2)
            col[sh] = DARK[col[sh]]
            special |= m | fr | sh
        elif k == 'spill':                    # dark slick (ink) on the floor
            _, cx, cy, rx, ry = inl
            m = F & ((((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2) <= 1 + 0.25 * np.sin(xs * 0.7) * np.cos(ys * 0.5))
            col[m] = INK[0]
            col[m & (((xs - cx + rx * 0.3) / rx) ** 2 + ((ys - cy + ry * 0.3) / ry) ** 2 < 0.08)] = INK[1]
            special |= m

    # ---- walls: the north face (any wall with floor below it), side faces, the moulded top ----
    v = height_above(F, FH)
    face = v > 0
    strip_cv = spec['strip'](W, seed)
    for (fx, fcv) in spec.get('features', ()):
        strip_cv.blit(fcv, fx, 0, transparent=False)
    strip = _arr(strip_cv)
    fy, fx_ = np.nonzero(face)
    col[fy, fx_] = strip[FH - v[fy, fx_], fx_]
    yfoot = np.where(face, ys - 0.5 + v, np.nan)
    slope = (shift_from(yfoot, 0, 1, np.nan) - shift_from(yfoot, 0, -1, np.nan)) / 2
    slope = np.nan_to_num(slope, nan=0.0)
    dk = face & (np.abs(slope) > 0.25) & (bay < np.clip((np.abs(slope) - 0.25) * 0.5, 0, 0.6))
    col[dk] = DARK[col[dk]]
    # side walls (art r5 R1): the inner face of a west or east wall seen at a slant,
    # a panelled wainscot SIDE px wide, base at the floor, cap rail outermost
    hd = np.zeros((Hh, W), np.int32)
    for k in range(SIDE, 0, -1):
        hd[(shift_from(F, 0, k) | shift_from(F, 0, -k)) & ~F & ~face] = k
    ud = np.zeros((Hh, W), np.int32)
    for k in range(SIDE + 4, 0, -1):
        ud[shift_from(F, -k, 0) & ~F] = k
    side = (hd > 0) & ((ud == 0) | (ud > hd + 2)) & ~face
    yi = np.floor(ys).astype(np.int32)
    # plinth, then a low case of books whose spines (seen end-on) run as short bars, a cap rail
    side_cols = {1: D_OUT, 2: WOOD[0], 3: WOOD[2], 12: WOOD[3], 13: WOOD[4], 14: D_OUT}
    for k, c in side_cols.items():
        col[side & (hd == k)] = c
    books = side & (hd >= 4) & (hd <= 11)
    rr = random.Random(seed * 7 + 1)
    spine = np.array([rr.choice((BRED[0], BBLUE[0], BGREEN[0], WOOD[3], BRED[1], BBLUE[1], PAPER[1], WOOD[0]))
                      for _ in range(Hh + 8)])
    tops = np.array([rr.choice((9, 10, 11, 11, 11, 8)) for _ in range(Hh + 8)])
    yp = yi % 48                                 # repeats every 48 px so straight runs share tiles
    bk = yp // 2                                 # 2-px books, an upright every 24 px
    by_, bx_ = np.nonzero(books)
    c_ = spine[bk[by_, bx_] % len(spine)]
    tall = hd[by_, bx_] <= tops[bk[by_, bx_] % len(tops)]
    c_ = np.where(tall, c_, WOOD[0])
    c_ = np.where((yi[by_, bx_] % 24) < 2, np.where(yi[by_, bx_] % 24 == 0, WOOD[3], D_OUT), c_)
    c_ = np.where(((yi[by_, bx_] % 2) == 1) & tall & (c_ != D_OUT), DARK[c_], c_)
    col[by_, bx_] = c_
    col[side & (hd == 7)] = np.where(col[side & (hd == 7)] == WOOD[0], WOOD[0], col[side & (hd == 7)])
    solid_all = F | face | side
    end = face & (~shift_from(solid_all, 0, -1) | ~shift_from(solid_all, 0, 1))
    col[end] = D_OUT
    drim = dist_to(solid_all, TOP)
    rim = (drim > 0) & ~solid_all
    # a moulded dark-wood wall top (no pale kerb): lit inner lip, a groove, the top, an outer bead
    rim_cols = {1: D_OUT, 2: WOOD[4], 3: WOOD[3], 4: WOOD[1], 5: WOOD[2], 6: WOOD[2], 7: WOOD[1], 8: WOOD[3],
                9: D_OUT}
    for k, c in rim_cols.items():
        col[rim & (drim == k)] = c
    mass = ~(solid_all | rim)
    mt = tiled(mass_tex(), Hh, W)
    col[mass] = mt[mass]

    # floor shadow: deep under the north face, a soft occlusion band along every wall
    up = np.zeros((Hh, W), np.int32)
    for k in range(8, 0, -1):
        up[F & ~shift_from(F, -k, 0)] = k
    ao = dist_to(~F, 6) * F
    sh = F & (((up > 0) & ((up <= 2) | (bay < (8 - up) / 7.0))) | ((ao > 0) & ((ao <= 2) | (bay < (7 - ao) / 6.0))))
    col[sh] = DARK[col[sh]]
    deep = F & (((up > 0) & (up <= 2)) | (ao == 1))
    col[deep] = DARK[col[deep]]
    special |= sh

    # ---- free-standing curved cases (drawn back to front) ----
    cstrip = _arr(case_strip(W, seed + 5))
    order = lambda c: c[1] + c[2] * math.sin(math.radians((c[3] + c[4]) / 2))
    for case in sorted(spec.get('cases', ()), key=order):
        draw_case(col, walk, special, F, xs, ys, bay, cstrip, case)
    for (x0, y0, cv, *blk) in spec.get('decals', ()):
        put_decal(col, walk, special, x0, y0, cv, bool(blk and blk[0]))

    cls = np.where(F, 1, np.where(mass, 0, 2))
    mir = spec.get('mirror')
    if mir:
        side_, keep = mir
        outs = []
        for a in (col, walk, cls, special):
            b = a.copy()
            if side_ == 'L':
                b[:, W // 2:] = a[:, :W // 2][:, ::-1]
            else:
                b[:, :W // 2] = a[:, W // 2:][:, ::-1]
            for (x0, y0, x1, y1) in keep:
                b[y0:y1, x0:x1] = a[y0:y1, x0:x1]
            outs.append(b)
        col, walk, cls, special = outs
    # after the mirror: what makes each room its own (art r5 R3)
    for case in sorted(spec.get('post_cases', ()), key=order):
        draw_case(col, walk, special, cls == 1, xs, ys, bay, cstrip, case)
    shm = np.zeros(F.shape, bool)                      # union first: overlapping shadows never stack (art r10)
    shc = np.zeros(F.shape, bool)
    for (fx, fy, kind) in FURNITURE.get(spec.get('name', ''), ()):
        furniture_shadow(shm, shc, F, fx, fy, kind)
    col[shm] = DARK[DARK[col[shm]]]
    col[shc & shm] = DARK[col[shc & shm]]
    special |= shm
    for (x0, y0, cv, *blk) in spec.get('post', ()):
        put_decal(col, walk, special, x0, y0, cv, bool(blk and blk[0]))
    return dict(col=col, walk=walk, cls=cls, plain=(cls == 1) & ~special)


def room_cells(name, spec, ts):
    """Painted cells of a room; returns (rows, cells, names): rows use 'm' for
    wall mass, 'p' for a painted cell <room>_<x>_<y>, and a letter per plain
    floor metatile (names maps letter -> metatile, '~h' = mirrored)."""
    r = paint_room(spec)
    col, walk, cls, plain = r['col'], r['walk'], r['cls'], r['plain']
    w, h = spec['w'], spec['h']
    cands = floor_tiles(spec.get('kind', 'terrazzo'))
    letters = 'ABCDEFGHIJKLNOQRSTUVWXYZ'
    names = {letters[i]: nm for i, (nm, _) in enumerate(cands)}
    rows = []
    cells = {}
    for cy in range(h):
        row = ''
        for cx in range(w):
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            ch = None
            if plain[sl].all():
                for i, (nm, a) in enumerate(cands):
                    if (col[sl] == a).all():
                        ch = letters[i]
                        break
            if ch is None and (cls[sl] == 0).all():
                ch = 'm'
            if ch is None:
                blocked = 1.0 - walk[sl].mean()
                low = 1.0 - walk[cy * 16 + 6:cy * 16 + 16, cx * 16:cx * 16 + 16].mean()
                attr = SOLID if (blocked > 0.45 or low > 0.3) else 0
                cv = Canvas(16, 16)
                cv.px = col[sl].tolist()
                cells[f'{name}_{cx}_{cy}'] = (cv, attr)
                ch = 'p'
            row += ch
        rows.append(row)
    return rows, cells, names


# ---------------------------------------------------------------------------
def C(n):
    return n * 16


def _feat(fn, *a, **kw):
    return fn(*a, **kw)


def _book(cv, x, y, horiz, r):
    pair = r.choice((BRED, BBLUE, BGREEN, BRED, (WOOD[3], WOOD[4])))
    w, h = (4, 3) if horiz else (3, 4)
    for yy in range(h):
        for xx in range(w):
            cv.set(x + xx, y + yy, pair[0] if (yy if horiz else xx) else pair[1])
    cv.set(x + w - 1, y + h - 1, PAPER[1])
    cv.set(x + 1, y + h, SHADOW)


def scatter_books(cv, x0, y0, w, h, n, seed):
    r = random.Random(seed)
    for _ in range(n):
        _book(cv, x0 + r.randrange(w), y0 + r.randrange(h), r.random() < 0.5, r)
    for _ in range(n // 2):                                  # loose pages
        x, y = x0 + r.randrange(w), y0 + r.randrange(h)
        cv.set(x, y, PAPER[1]); cv.set(x + 1, y, PAPER[1]); cv.set(x, y + 1, PAPER[0])


def fallen_case(seed=1, angle=9.0):
    """A bookcase pulled over onto its back (the Proctors at work): its shelves
    face up, half emptied, the books spilled round it."""
    cv = Canvas(84, 56)
    L, D, TH = 56, 24, 5
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    ox, oy = 12, 8
    r = random.Random(seed)
    left = [r.random() < 0.45 for _ in range(64)]

    def local(x, y):
        u = (x - ox) * ca + (y - oy) * sa
        v = -(x - ox) * sa + (y - oy) * ca
        return u, v
    for y in range(cv.h):
        for x in range(cv.w):
            u, v = local(x + 0.5, y + 0.5)
            if 0 <= u < L and 0 <= v < D:
                frame = u < 3 or u >= L - 3 or v < 3 or v >= D - 3 or int(u) % 14 in (0, 1)
                if frame:
                    col = WOOD[4] if (v < 3 or u < 3) else WOOD[3]
                else:
                    slot = int(u // 14) * 16 + int(v // 2)
                    col = WOOD[0]
                    if left[slot % 64] and int(v) % 2 == 0:
                        col = r.choice((BRED[0], BBLUE[0], BGREEN[0], PAPER[1]))
                cv.set(x, y, col)
            else:
                for t in range(1, TH + 1):
                    u2, v2 = local(x + 0.5, y + 0.5 - t)
                    if 0 <= u2 < L and 0 <= v2 < D:
                        cv.set(x, y, WOOD[2] if t == 1 else WOOD[1])
                        break
    cv.outline(D_OUT)
    src = cv.copy()
    for y in range(cv.h):
        for x in range(cv.w):
            if src.get(x, y) == 0 and src.get(x - 3, y - 3) not in (0, None):
                cv.set(x, y, SHADOW)
    scatter_books(cv, 6, 40, 66, 12, 14, seed)
    scatter_books(cv, 66, 8, 14, 28, 5, seed + 1)
    return cv


def broken_case(seed=4, angle=-8.0, bend=17.0):
    """A tall bookcase toppled onto its back and snapped in two (art r7: it must
    read as a bookcase, not a red curve): shelves up with books still in some
    bays, 8-px thick side boards, end boards, a splintered break where the two
    halves part at an angle, and books fanned out of the break."""
    cv = Canvas(100, 66)
    L1, L2, D, TH = 50, 34, 24, 8
    r = random.Random(seed)
    fill = [r.random() < 0.55 for _ in range(96)]

    def segment(ox, oy, ang, length, end_lo, end_hi, salt):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

        def local(x, y):
            return (x - ox) * ca + (y - oy) * sa, -(x - ox) * sa + (y - oy) * ca

        def jag(v):                                   # a splintered end, not a square cut
            return 2.5 * math.sin(v * 1.7 + salt) + 1.5 * math.sin(v * 3.9)
        lo = lambda v: jag(v) if end_lo else 0.0
        hi = lambda v: length - (jag(v + 3) if end_hi else 0.0)
        for y in range(cv.h):
            for x in range(cv.w):
                u, v = local(x + 0.5, y + 0.5)
                if 0 <= v < D and lo(v) <= u < hi(v):
                    edge_end = (u < 3 and not end_lo) or (u >= length - 3 and not end_hi)
                    frame = v < 3 or v >= D - 3 or edge_end or (int(u) % 16 in (0, 1) and 3 < u < length - 3)
                    if frame:
                        col = WOOD[4] if v < 3 else WOOD[3]
                    else:
                        slot = (int(u // 16) * 12 + int(v // 2) + salt * 7) % 96
                        col = WOOD[0]
                        if fill[slot] and int(v) % 2 == 0:
                            col = r.choice((BRED[0], BBLUE[0], BGREEN[0], BRED[1], PAPER[1], WOOD[3]))
                        elif fill[slot]:
                            col = WOOD[1]
                    if (end_lo and u < lo(v) + 1.5) or (end_hi and u > hi(v) - 1.5):
                        col = PAPER[0] if (int(v) % 3 == 0) else WOOD[4]   # raw splintered wood
                    cv.set(x, y, col)
                else:
                    for t in range(1, TH + 1):              # the side board's thickness below
                        u2, v2 = local(x + 0.5, y + 0.5 - t)
                        if 0 <= v2 < D and lo(v2) <= u2 < hi(v2):
                            cv.set(x, y, WOOD[2] if t <= 2 else (WOOD[1] if t < TH else D_OUT))
                            break
    segment(6, 14, angle, L1, False, True, 1)
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    bx, by = 6 + (L1 + 7) * ca, 14 + (L1 + 7) * sa
    segment(bx, by - 2, angle + bend, L2, True, False, 2)
    cv.outline(D_OUT)
    src = cv.copy()
    for y in range(cv.h):
        for x in range(cv.w):
            if src.get(x, y) == 0 and src.get(x - 3, y - 3) not in (0, None):
                cv.set(x, y, SHADOW)
    scatter_books(cv, int(bx) - 12, 30, 26, 22, 18, seed)    # out of the break
    scatter_books(cv, 4, 48, 60, 14, 12, seed + 3)          # along the front
    scatter_books(cv, int(bx) - 4, 4, 22, 12, 6, seed + 6)
    return cv


def _shadow_right(cv):
    for y in range(cv.h - 1, 0, -1):
        for x in range(cv.w - 1, 2, -1):
            if cv.get(x, y) == 0 and cv.get(x - 3, y - 2) not in (0, SHADOW):
                cv.set(x, y, SHADOW)


def fallen_ladder(L=58, angle=-16.0):
    """A library ladder lying on the floor where it fell."""
    cv = Canvas(L + 8, 30)
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    ox, oy = 4, 18
    for t in range(L):
        for off, c in ((0, WOOD[4]), (1, WOOD[2]), (9, WOOD[4]), (10, WOOD[2])):
            x, y = ox + t * ca - off * sa * 0.5, oy + t * sa + off * 0.5 * ca
            cv.set(int(round(x)), int(round(y)), c)
        if t % 7 == 3:                                   # rungs
            for r in range(1, 9):
                x, y = ox + t * ca - r * sa * 0.5, oy + t * sa + r * 0.5 * ca
                cv.set(int(round(x)), int(round(y)), WOOD[3])
    cv.outline(D_OUT)
    _shadow_right(cv)
    return cv


def collapsed_stack(seed=2):
    """A free-standing stack that gave way: a broken end panel, shelves
    slewed across each other and a heap of books with pages loose round it."""
    r = random.Random(seed)
    cv = Canvas(76, 50)
    for k, (x0, y0, L, ang) in enumerate(((8, 30, 52, -10), (14, 22, 44, 14), (30, 34, 36, -28))):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for t in range(L):
            for d in range(5):
                x, y = x0 + t * ca - d * sa, y0 + t * sa + d * ca
                cv.set(int(round(x)), int(round(y)), WOOD[4] if d == 0 else (WOOD[3] if d < 3 else WOOD[2]))
    for yy in range(8, 30):                              # the end panel still standing, split
        for xx in range(56, 63):
            if yy > 8 + (xx - 56) // 2:
                cv.set(xx, yy, WOOD[3] if xx < 61 else WOOD[2])
    scatter_books(cv, 6, 12, 54, 30, 26, seed)
    for _ in range(10):
        _book(cv, 20 + r.randrange(26), 18 + r.randrange(12), r.random() < 0.5, r)
    cv.outline(D_OUT)
    scatter_books(cv, 0, 38, 72, 10, 8, seed + 5)
    _shadow_right(cv)
    return cv


def reading_bench(w=60):
    """A curved reading bench in an alcove off the axis: a padded seat on an
    arc, cushions, an open book left on it."""
    cv = Canvas(w + 6, 30)
    cx, cy, R = w / 2 + 3, -44, 62
    for x in range(cv.w):
        for y in range(cv.h):
            d = math.hypot(x - cx, y - cy)
            if R <= d <= R + 9 and abs(x - cx) <= w / 2:
                cv.set(x, y, BRED[0] if d < R + 6 else (WOOD[2] if d < R + 8 else WOOD[1]))
                if d < R + 1.5:
                    cv.set(x, y, BRED[1])
    for bx in (int(cx - w * 0.3), int(cx + w * 0.12)):  # cushions
        for x in range(bx, bx + 8):
            for y in range(14, 19):
                if cv.get(x, y):
                    cv.set(x, y, BGREEN[1] if y < 16 else BGREEN[0])
    for x in range(int(cx + 4), int(cx + 12)):          # an open book on the seat
        cv.set(x, 20, PAPER[1]); cv.set(x, 21, PAPER[0])
    cv.outline(D_OUT)
    _shadow_right(cv)
    return cv


def crate(seed=3):
    """An opened packing crate, its lid propped against it, straw and
    papers round it."""
    r = random.Random(seed)
    cv = Canvas(46, 38)
    for y in range(10, 32):
        for x in range(6, 30):
            top = y < 18
            c = (WOOD[4] if (x - 6) % 6 else WOOD[3]) if top else (WOOD[3] if (x - 6) % 6 else WOOD[2])
            cv.set(x, y, c)
    for y in range(11, 17):
        for x in range(8, 28):
            cv.set(x, y, PAPER[0] if (x * 3 + y) % 5 else WOOD[2])
    for y in range(6, 30):                               # the lid, leaning
        for x in range(32, 38):
            if y > 6 + (x - 32):
                cv.set(x, y, WOOD[3] if x < 36 else WOOD[2])
    cv.outline(D_OUT)
    for _ in range(9):
        x, y = r.randrange(2, 44), r.randrange(31, 37)
        cv.set(x, y, GOLD[0]); cv.set(x + 1, y, PAPER[1])
    _shadow_right(cv)
    return cv


def cabinet(seed, opened=False):
    """A two-cell catalogue cabinet: a cornice, drawers of three sizes in
    uneven columns, brass pulls, labels, a card tray on top; `opened` pulls
    one drawer out with cards sticking up."""
    r = random.Random(seed)
    c = Canvas(32, 32)
    c.rect(0, 2, 32, 30, WOOD[2])
    c.hline(0, 0, 32, WOOD[4]); c.hline(0, 1, 32, WOOD[3]); c.hline(0, 2, 32, D_OUT)
    c.rect(r.randrange(3, 10), 0, 9, 1, PAPER[1])          # a tray of loose cards on top
    cols = [(1, 9), (11, 6), (18, 13)] if seed % 2 else [(1, 12), (14, 7), (22, 9)]
    for (x, w) in cols:
        y = 4
        while y < 27:
            hgt = r.choice((4, 4, 5, 6))
            if y + hgt > 28:
                hgt = 28 - y
            if hgt < 3:
                break
            c.rect(x, y, w, hgt - 1, WOOD[3]); c.hline(x, y, w, WOOD[4]); c.hline(x, y + hgt - 1, w, D_OUT)
            c.set(x + w // 2, y + hgt // 2, GILT)
            if w > 6:
                c.set(x + 1, y + 1, PAPER[1]); c.set(x + 2, y + 1, PAPER[1])
            y += hgt
    if opened:                                            # a drawer pulled out, cards up
        x, y = cols[2][0], 13
        c.rect(x - 1, y, cols[2][1] + 2, 6, WOOD[4]); c.hline(x - 1, y + 6, cols[2][1] + 2, D_OUT)
        for k in range(0, cols[2][1], 2):
            c.set(x + k, y - 1, PAPER[1]); c.set(x + k, y, PAPER[0])
    c.rect(0, 28, 32, 3, WOOD[1]); c.set(2, 31, D_OUT); c.set(29, 31, D_OUT)   # plinth and feet
    c.vline(0, 0, 32, WOOD[3]); c.vline(31, 0, 32, D_OUT)
    return c


def book_cart(seed=6):
    """A library book trolley left in the aisle: two sloped shelves of books,
    an iron handle, small wheels, a book fallen off the front."""
    r = random.Random(seed)
    cv = Canvas(40, 34)
    for y in range(8, 26):                        # body
        for x in range(4, 32):
            cv.set(x, y, WOOD[3] if y < 10 else (WOOD[2] if x < 30 else WOOD[1]))
    for row, y0 in enumerate((10, 18)):           # two shelves of books, spines up
        x = 5
        while x < 30:
            w = r.choice((2, 2, 3))
            c = r.choice((BRED[0], BBLUE[0], BGREEN[0], BRED[1], PAPER[1], WOOD[4]))
            hgt = r.choice((5, 6, 6, 7))
            for xx in range(x, min(x + w, 30)):
                for yy in range(y0 + 7 - hgt, y0 + 7):
                    cv.set(xx, yy, c)
            x += w
    for y in range(2, 10):                        # handle
        cv.set(32 + (y < 4), y, IRON[1]); cv.set(33 + (y < 4), y, IRON[0])
    for wx in (7, 27):                            # wheels
        cv.ellipse(wx, 27, 2.5, 2.5, IRON[0]); cv.set(wx, 26, IRON[2])
    cv.outline(D_OUT)
    _book(cv, 10, 30, True, r)
    _shadow_right(cv)
    return cv


def ladder(h=40):
    """A rolling library ladder leaning on the wall shelving."""
    cv = Canvas(16, h)
    for y in range(h):
        x0 = 2 + y // 14
        cv.set(x0, y, WOOD[4]); cv.set(x0 + 1, y, WOOD[2])
        cv.set(x0 + 10, y, WOOD[4]); cv.set(x0 + 11, y, WOOD[2])
        if y % 5 == 3 and y < h - 3:
            for x in range(x0 + 2, x0 + 10):
                cv.set(x, y, WOOD[3])
    cv.hline(1, 0, 14, BRASS[3])
    cv.set(4, h - 1, IRON[1]); cv.set(14, h - 1, IRON[1])
    cv.outline(D_OUT)
    return cv


def vat():
    """A pulping vat: hooped staves, a skin of ink, a paddle."""
    cv = Canvas(52, 50)
    cx, top, bot, rx, ry = 25, 12, 38, 20, 7
    for y in range(top, bot + ry):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / rx
            if abs(dx) > 1:
                continue
            yb = bot + ry * math.sqrt(1 - dx * dx)
            if y <= yb:
                k = int((x - cx + rx) // 5) % 2
                c = WOOD[3] if k else WOOD[2]
                if dx > 0.5:
                    c = WOOD[1] if k else WOOD[2]
                cv.set(x, y, c)
    for hy in (top + 7, bot - 2):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / rx
            y = int(hy + ry * math.sqrt(max(0, 1 - dx * dx)))
            cv.set(x, y, IRON[1]); cv.set(x, y - 1, IRON[2] if dx < 0.3 else IRON[0])
    K.lit_ellipse(cv, cx, top, rx, ry, [WOOD[2], WOOD[3], WOOD[4], WOOD[4]])
    cv.ellipse(cx, top + 0.5, rx - 3, ry - 2.5, INK[0])
    cv.set(cx - 6, top - 1, INK[1]); cv.set(cx - 5, top - 1, INK[1]); cv.set(cx + 4, top + 1, INK[1])
    cv.line(cx + 2, top, cx + 16, top - 11, WOOD[4]); cv.line(cx + 3, top, cx + 17, top - 11, WOOD[2])
    cv.outline(D_OUT)
    for y in range(cv.h - 1, 0, -1):
        for x in range(cv.w - 1, 2, -1):
            if cv.get(x, y) == 0 and cv.get(x - 3, y - 2) not in (0, SHADOW):
                cv.set(x, y, SHADOW)
    return cv


def trough(w=60):
    """A long soaking trough: slate sides, grey pulp water, sodden pages hung
    over the rim at one end, iron straps."""
    cv = Canvas(w + 4, 26)
    x0, x1, top, h = 1, w, 4, 14
    for y in range(top, top + 6 + h):
        for x in range(x0, x1 + 1):
            if y < top + 6:                          # the rim seen from above
                edge = y in (top, top + 5) or x in (x0, x1) or (x in (x0 + 1, x1 - 1))
                cv.set(x, y, SLATE_C[2] if edge and y == top else (SLATE_C[1] if edge else
                       (SLATE_C[0] if (x * 3 + y) % 7 else FL[2])))
            else:                                    # front face, darker to the right
                c = SLATE_C[1] if x < x0 + w * 0.6 else SLATE_C[0]
                if y == top + 6:
                    c = SLATE_C[2]
                cv.set(x, y, c)
    for sx in (x0 + 9, x1 - 12):                     # iron straps
        for y in range(top, top + 6 + h):
            cv.set(sx, y, IRON[1] if y > top + 5 else IRON[2])
    for i in range(3):                               # sodden pages over the west rim
        px = x0 + 3 + i * 4
        for y in range(top + 3, top + 9 + i * 2):
            cv.set(px, y, PAPER[0] if y % 3 else PAPER[1]); cv.set(px + 1, y, PAPER[1])
    cv.outline(D_OUT)
    for y in range(cv.h - 1, 0, -1):
        for x in range(cv.w - 1, 2, -1):
            if cv.get(x, y) == 0 and cv.get(x - 3, y - 2) not in (0, SHADOW):
                cv.set(x, y, SHADOW)
    return cv


def fallen_line(w=70, seed=9):
    """A second drying line whose far post gave way: the post on the floor,
    the line slack to the ground, sheets dropped in a trail, one in the ink."""
    r = random.Random(seed)
    cv = Canvas(w + 10, 40)
    cv.rect(2, 4, 2, 26, WOOD[2]); cv.vline(2, 4, 26, WOOD[4]); cv.set(2, 30, D_OUT); cv.set(3, 30, D_OUT)
    for t in range(22):                                 # the fallen post, lying at a slant
        x, y = w - 18 + t, 28 + t // 5
        cv.set(x, y, WOOD[4]); cv.set(x, y + 1, WOOD[2])
    for x in range(4, w - 16):                          # the line sagging down to the post
        t = (x - 4) / (w - 20)
        cv.set(x, int(6 + 22 * t * t), WOOD[4])
    for k in range(7):                                  # the sheets, dropped where they fell
        x = 8 + k * (w - 20) // 7 + r.randrange(-2, 3)
        y = int(10 + 18 * ((x - 4) / (w - 20)) ** 2) + r.randrange(6, 12)
        for yy in range(y, y + 4):
            for xx in range(x, x + 5):
                cv.set(xx, yy, PAPER[1] if (xx + yy) % 5 else PAPER[0])
        cv.set(x + 1, y + 1, INK[0])
    cv.outline(D_OUT)
    _shadow_right(cv)
    return cv


def drying_line(w=76, seed=4):
    """Pages pegged out to dry on a line between two posts, their shadows on the floor."""
    r = random.Random(seed)
    cv = Canvas(w, 46)
    for x in (2, w - 4):
        cv.rect(x, 4, 2, 26, WOOD[2]); cv.vline(x, 4, 26, WOOD[4]); cv.set(x, 30, D_OUT); cv.set(x + 1, 30, D_OUT)
    for x in range(3, w - 3):
        t = (x - 3) / (w - 7)
        y = int(5 + 5 * math.sin(math.pi * t))
        cv.set(x, y, WOOD[4])
        if x % 9 == 5:
            hgt = r.choice((6, 7, 8))
            for yy in range(y + 1, y + 1 + hgt):
                for xx in range(x - 2, x + 3):
                    cv.set(xx, yy, PAPER[1] if xx < x + 2 else PAPER[0])
            cv.set(x, y + 3, INK[0]); cv.set(x - 1, y + 5, INK[0])
            for yy in range(y + 24, y + 27):                  # the sheet's shadow on the floor
                for xx in range(x - 1, x + 4):
                    cv.set(xx, yy, SHADOW)
    for x in (2, w - 4):
        for k in range(1, 4):
            cv.set(x + 2 + k, 30 + k // 2, SHADOW)
    return cv


def cables(W, H, runs, seed=5):
    """The Engine's cable runs across the floor (room-sized canvas): each run a
    quadratic curve, 3 px of iron lit on top, a shadow pixel below."""
    cv = Canvas(W, H)
    for (p0, p1, p2) in runs:
        n = int(math.hypot(p2[0] - p0[0], p2[1] - p0[1]) * 1.6)
        pts = []
        for i in range(n + 1):
            t = i / n
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            pts.append((int(round(x)), int(round(y))))
        for (x, y) in pts:
            if cv.get(x, y + 3) == 0:
                cv.set(x, y + 3, SHADOW)
        for (x, y) in pts:
            cv.set(x, y, IRON[2]); cv.set(x, y + 1, IRON[1]); cv.set(x, y + 2, IRON[0])
        for (x, y) in pts[::14]:
            cv.set(x, y, BRASS[3]); cv.set(x, y + 1, BRASS[2]); cv.set(x, y + 2, BRASS[1])
    return cv


def star_chart(r=38, seed=6):
    """A star chart inlaid in the floor: a slate disc in a brass ring, gold stars
    and the lines of the constellations."""
    rr = random.Random(seed)
    n = 2 * r + 6
    cv = Canvas(n, n)
    c = n / 2
    for y in range(n):
        for x in range(n):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c)
            if d <= r - 2:
                cv.set(x, y, SLATE_C[0])
            elif d <= r:
                cv.set(x, y, GOLD[1] if y < c else GOLD[0])
            elif d <= r + 1 and y > c:
                cv.set(x, y, SHADOW)
    stars = []
    for _ in range(26):
        a, d = rr.uniform(0, 6.283), r * 0.85 * math.sqrt(rr.random())
        stars.append((int(c + d * math.cos(a)), int(c + d * math.sin(a))))
    for i in range(0, 15, 3):
        for j in range(2):
            cv.line(*stars[i + j], *stars[i + j + 1], SLATE_C[1])
    for k, (x, y) in enumerate(stars):
        cv.set(x, y, GOLD[2] if k % 3 else FL[5])
        if k % 5 == 0:
            for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cv.set(x + dx, y + dy, GOLD[0])
    for k in range(24):                                     # a ring of hour marks
        a = k * math.pi / 12
        cv.set(int(c + (r - 4) * math.cos(a)), int(c + (r - 4) * math.sin(a)), GOLD[1])
    return cv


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
    # The Stacks: a round hall of curved stacks around a compass rose; one case of
    # the outer ring pulled down, a ladder on the wall shelving
    c1 = (C(16), C(15))
    R['archive_1'] = dict(
        w=32, h=32, seed=3, strip=lambda w, s: book_strip(w, s),
        floor=[('rrect', C(2), C(3), C(30), C(30), 104), ('rect', C(29), C(11), C(32), C(13)),
               ('ell', C(16), C(29) + 8, 44, 30)],
        features=[(C(15), chart), (C(9), window_lit), (C(21), window_lit)],   # light.asm shafts fall from these
        panels=dict(c=c1, rings=[58, 100], spokes=10, spokes_to=1, tones=[0, (0, 2), 1]),
        border=(('rrect', C(2) + 22, C(3) + 26, C(30) - 22, C(30) - 22, 82), 2),
        inlays=[],                                  # no rose since art r7: a plain disc, less of a bullseye
        cases=[(*c1, 92, 200, 254), (*c1, 92, 110, 152), (*c1, 160, 205, 245), (*c1, 160, 132, 158)],
        # keep rects: the east door, the fallen case, and the straight north and south
        # runs (painted unmirrored they repeat, which saves metatiles: mirrored cells
        # are flipped copies and each costs a metatile of the map's 512)
        mirror=('L', [(C(27), C(8), C(32), C(15)), (C(21) + 6, C(16), C(27), C(24)),
                      (C(6), 0, C(26), C(6)), (C(6), C(27), C(26), C(32))]),
        post=[(C(21) + 6, C(18), fallen_case(3, -14), True),
              (C(6) + 4, C(1) - 6, ladder(42)),
              # the south half (art r6): a stack that gave way, a ladder where it fell, a reading nook
              (C(5), C(21), collapsed_stack(2), True),
              (C(23), C(24), fallen_ladder(58, -16)),
              (C(9), C(21) - 4, broken_case(4), True),
              (C(10) + 4, C(26) - 2, book_cart(6), True),
              (C(15) - 4, C(22), _spill_books(9))],          # art r10: books trailing from the broken case
    )
    # The Reading Room: chevron parquet, an oval rug ringed by reading tables, lit windows
    R['archive_2'] = dict(
        w=30, h=26, seed=5, kind='parquet', strip=lambda w, s: book_strip(w, s),
        floor=[('rrect', C(2), C(3), C(28), C(24), 88), ('ell', C(15), C(23) + 8, 40, 26)],
        features=[(C(7), window_lit), (C(12), window_lit), (C(17), window_lit), (C(22), window_lit)],
        inlays=[('rug', C(10) + 8, C(14), 82, 46)],      # off the axis (art r6): the tables stand east of it
        cases=[(C(15), C(13), 176, 128, 152)],
        post=[(C(19) + 6, C(1) - 6, ladder(42))],
        post_cases=[(C(15), C(13), 176, 40, 58)],
    )
    # The Orrery Gallery: the orrery on a round dais, cases on the diagonals (one
    # carted off, its books left on the floor), a star chart inlaid in the floor
    c3 = (C(15), C(12))
    R['archive_3'] = dict(
        w=30, h=28, seed=7, strip=lambda w, s: book_strip(w, s),
        floor=[('rrect', C(2), C(3), C(28), C(27), 96), ('rect', C(27), C(18), C(30), C(20))],
        features=[(C(6), chart), (C(9), label_case(1)), (C(11), label_case(2)), (C(13), label_case(3))],
        # art r8: the floor rings are eccentric to the orrery (centred 40 px south of it), like orbits
        panels=dict(c=(c3[0], c3[1] + 40), rings=[66, 126], spokes=10, spokes_to=1, tones=[0, (0, 1), 2]),
        border=(('rrect', C(2) + 22, C(3) + 26, C(28) - 22, C(27) - 22, 74), 1),
        inlays=[('dais', *c3, 30)],                    # art r10: no concentric brass ring round it
        cases=[(*c3, 100, 214, 248), (*c3, 124, 112, 148)],
        mirror=('L', [(C(26), C(16), C(30), C(22)), (C(16), C(3), C(22), C(9)),
                      (C(6), 0, C(24), C(6)), (C(6), C(24), C(24), C(28))]),
        post=[(C(6) - 2, C(20) + 4, star_chart(38)), (C(17), C(5), _spill_books(8)),
              (C(18) + 4, C(21), collapsed_stack(5), True), (C(10), C(25), crate(7), True)],
    )
    # The Index: the Engine's gear works all round, brass rings in the floor, cable runs
    c4 = (C(12), C(11))
    R['archive_top'] = dict(
        w=24, h=20, seed=9, strip=lambda w, s: gear_strip(w, s),
        floor=[('rrect', C(2), C(3), C(22), C(19), 80), ('ell', C(12), C(18) + 8, 34, 24)],
        # art r8: the rings spread from the Engine in the north wall, not from the room's middle
        panels=dict(c=(c4[0], C(4)), rings=[64, 118, 176], spokes=10, tones=[2, (1, 2), (0, 1), 1]),
        inlays=[('rose', C(12), C(15), 18)],
        cases=[(*c4, 100, 118, 142)],
        mirror=('L', [(C(13), C(12), C(20), C(18))]),
        post=[(0, 0, cables(C(24), C(20), [((C(15), C(3) + 2), (C(17), C(7)), (C(14) + 8, C(10))),
                                            ((C(19), C(5)), (C(16), C(9)), (C(18), C(14))),
                                            ((C(6), C(4)), (C(9), C(6)), (C(10) + 4, C(9)))]))],
    )
    # The Pulping Room: the pulping engine in the wall, a vat with ink round it, pages drying
    R['archive_pulp'] = dict(
        w=22, h=16, seed=11, strip=lambda w, s: _pulp_strip(w, s),
        floor=[('rrect', C(2), C(3), C(20), C(14), 64), ('rect', 0, C(7), C(3), C(9))],
        panels=dict(c=(C(13) + 14, C(9) + 14), rings=[30, 58], spokes=10, spokes_to=1, tones=[1, (0, 1), 0]),
        border=(('rrect', C(2) + 18, C(3) + 22, C(20) - 18, C(14) - 18, 46), 2),
        # art r10: the vat has slopped over (a wide ink flood running from its foot) and the second
        # drying line came down (art r11: kept inside the floor rim; it hung over the void at C(12)+4)
        inlays=[('spill', C(15), C(11), 16, 7), ('spill', C(12), C(12) + 6, 9, 4),
                ('spill', C(12) + 2, C(11) + 2, 22, 6)],
        cases=[],
        post=[(C(12) + 4, C(7) + 2, vat(), True), (C(3) + 4, C(9) + 2, drying_line(76)),
              (C(14) + 8, C(10) - 2, trough(56), True), (C(8), C(11) - 4, fallen_line(70))],
    )
    # The Lost Works: parquet, a worn rug, Hob's desk
    R['archive_lost'] = dict(
        w=20, h=14, seed=13, kind='parquet', strip=lambda w, s: book_strip(w, s),
        floor=[('rrect', C(2), C(3), C(18), C(12), 56), ('rect', 0, C(6), C(3), C(8))],
        features=[(C(14), chart2)],
        inlays=[('runner', C(7), C(8), 132, 24, -9)],     # a worn runner from the door towards Hob's desk
        cases=[],
        post=[(C(4) + 6, C(1) - 6, ladder(42)), (C(12) + 8, C(8) + 6, crate(), True),
              (C(5), C(10) + 4, _spill_books(5))],
    )
    for k, v in R.items():
        v['name'] = k
    return R


def _spill_books(seed):
    cv = Canvas(40, 22)
    scatter_books(cv, 2, 2, 34, 16, 9, seed)
    return cv


def _pulp_strip(w, s):
    c = book_strip(w, s)
    g = gear_strip(C(8), s + 1)
    c.blit(g, C(7), 0, transparent=False)
    return c


# one tileset per room (a room costs 300-800 tiles of its own since art r5)
ROOM_SETS = {
    'archive': ('archive_1',),
    'archive_read': ('archive_2',),
    'archive_hi': ('archive_3',),
    'archive_top': ('archive_top',),
    'archive_pulp': ('archive_pulp',),
    'archive_lost': ('archive_lost',),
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
    ts.add('marble_t1', terrazzo(3, 1))
    ts.add('marble_t2', terrazzo(3, 2))
    pq = parquet()
    for nm, a in floor_tiles('parquet'):
        cv = Canvas(16, 16)
        cv.px = a.tolist()
        ts.add(nm, cv)
    ts.canon = {'marble2': 'marble', 'marble3': 'marble'}
    ts.void = [MASS[0], MASS[1]]
    ts.shadows = {}
    specs = rooms()
    canv = []
    layout = {}
    room_tiles = {}
    for rn in ROOM_SETS[name]:
        rows, cells, names = room_cells(rn, specs[rn], ts)
        layout[rn] = dict(rows=rows, names=names)
        canv += [cv for cv, _ in cells.values()]
        room_tiles[rn] = cells
    ts.unify(canv, 7)
    for rn, cells in room_tiles.items():
        n0 = len(ts.chr) // 32
        for nm, (cv, attr) in cells.items():
            ts.add(nm, cv, attr=attr)
        layout[rn]['tiles'] = len(ts.chr) // 32 - n0
    _furniture(ts, tz, pq, name)
    for rn in ROOM_SETS[name]:                   # furniture on the exact floor under it (combo metatiles)
        rows, names = layout[rn]['rows'], layout[rn]['names']
        placed = []
        for (fx, fy, kind) in FURNITURE.get(rn, ()):
            ch = rows[fy][fx]
            cell = f'{rn}_{fx}_{fy}' if ch == 'p' else names.get(ch)
            if cell is None or cell.endswith('~h') or kind not in ts.metatiles:
                placed.append((fx, fy, kind))     # mass or a mirrored plain cell: an ordinary overlay
                continue
            lo, _, cat = ts.metatiles[cell]
            _, up, pat = ts.metatiles[kind]
            combo = f'{cell}+{kind}'
            ts.metatiles[combo] = [list(lo), list(up), pat | (cat & SOLID)]
            placed.append((fx, fy, combo))
        layout[rn]['furniture'] = placed
    ts.layout = layout
    if outdir:
        ts.build(outdir)
        path = os.path.join(outdir, 'archive_rooms.json')
        old = json.load(open(path)) if os.path.exists(path) else {}
        old.update({k: v['rows'] for k, v in layout.items()})
        old.update({k + ':names': v['names'] for k, v in layout.items()})
        old.update({k + ':furniture': v['furniture'] for k, v in layout.items()})
        json.dump(old, open(path, 'w'), indent=0)
    return ts


# Free-standing furniture per room (x, y, prop), laid by ch4.shell from archive_rooms.json. Each sits on its
# own painted cell (a combo metatile '<cell>+<prop>': the overlay over the exact floor under it, art r9 bug:
# mapc's overlays take the neighbours' ground, which no longer matched once the rings moved) and casts a
# shadow painted into the floor below and to the right (paint_room). Lamps, grilles and cabinets that the
# scripts copytile stay in ch4.py.
FURNITURE = {
    'archive_2': [(17, 9, 'rtable_o'), (20, 10, 'rtable_t'), (23, 9, 'rtable_e'), (18, 13, 'rtable_p'),
                  (21, 14, 'rtable_o'), (19, 17, 'rtable_e'), (22, 18, 'rtable_t'), (8, 14, 'rtable_o'),
                  (11, 13, 'rtable'), (17, 10, 'chair'), (24, 10, 'chair_t'), (21, 15, 'chair'), (20, 17, 'chair'),
                  (8, 15, 'chair'), (12, 14, 'chair'), (14, 4, 'desk'), (6, 4, 'bookpile_p'), (24, 5, 'cart'),
                  (3, 18, 'globe'), (25, 18, 'bookpile_p'), (9, 21, 'cart')],
    'archive_3': [(11, 24, 'papers'), (19, 4, 'ink'), (24, 24, 'gearpile'), (7, 4, 'bookpile'), (27, 11, 'cart'),
                  (11, 14, 'globe'), (18, 15, 'bookpile'), (10, 9, 'rtable_t'), (20, 8, 'rtable_o'),
                  (10, 10, 'chair'), (21, 9, 'chair_t'), (4, 21, 'cart'), (25, 20, 'bookpile')],
    'archive_top': [(6, 17, 'gearpile'), (18, 9, 'gearpile'), (8, 9, 'papers'), (15, 10, 'papers'), (14, 15, 'ink')],
    'archive_pulp': [(10, 6, 'desk'), (4, 4, 'bookpile'), (5, 4, 'bookpile'), (16, 4, 'cart'), (8, 4, 'gearpile'),
                     (3, 6, 'bookpile'), (6, 12, 'cart'), (15, 12, 'bookpile'), (17, 7, 'ink'),
                     (13, 4, 'gearpile')],
    'archive_lost': [(10, 5, 'desk'), (9, 5, 'bookpile_p'), (5, 4, 'cart'), (15, 4, 'globe'), (9, 10, 'papers'),
                     (12, 5, 'chair')],
}
# the shadow each kind casts: ('band', x0, x1, y0, y1) in cell pixels (may spill into the next cells) or
# ('ell', cx, cy, rx, ry)
SHADOWS = {
    'desk': ('band', 1, 20, 12, 19), 'rtable': ('band', 1, 20, 11, 18), 'chair': ('band', 3, 16, 11, 18),
    'cart': ('band', 2, 18, 11, 18), 'globe': ('ell', 9.5, 15, 6.5, 3), 'bookpile': ('ell', 9.5, 14, 7.5, 3),
    'gearpile': ('ell', 9, 14, 7.5, 3),
}


def furniture_shadow(shm, shc, F, x, y, kind):
    """Add one piece's shadow to the masks shm (the shadow) and shc (its core)."""
    k = kind.split('_')[0]
    sh = SHADOWS.get(k)
    if not sh:
        return
    Hh, W = shm.shape
    yy, xx = np.mgrid[0:Hh, 0:W]
    x0, y0 = x * 16, y * 16
    if sh[0] == 'band':                                   # rounded-end band, 2 px darker core
        _, a, b, c, d = sh
        cy, ry = y0 + (c + d) / 2, (d - c) / 2
        cx, rx = x0 + (a + b) / 2, (b - a) / 2
        e = ((xx + 0.5 - cx) / rx) ** 6 + ((yy + 0.5 - cy) / ry) ** 2
    else:
        _, a, c, rx, ry = sh
        e = ((xx + 0.5 - x0 - a) / rx) ** 2 + ((yy + 0.5 - y0 - c) / ry) ** 2
    shm |= F & (e <= 1)                                  # two shade steps, three in the core: it must read at 1x
    shc |= F & (e <= 0.4)


PROPS_ALL = {'bookpile', 'bookpile_p', 'papers', 'ink', 'desk', 'rtable', 'rtable_p', 'rtable_e', 'rtable_o', 'rtable_t', 'chair', 'chair_t', 'cart', 'globe',
             'rlamp', 'rlamp_out', 'gearpile', 'candles', 'grille'}
# the props each room's map uses (tools/maps/ch4.py), plus a spare or two: tiles are tight in the Stacks
PROPS_FOR = {
    'archive': {'rlamp', 'rtable', 'rtable_p', 'chair'},
    'archive_read': {'rtable', 'rtable_p', 'rtable_e', 'rtable_o', 'rtable_t', 'chair', 'chair_t', 'rlamp', 'rlamp_out', 'desk', 'grille', 'bookpile_p', 'cart',
                     'globe', 'papers'},
    'archive_hi': {'rlamp', 'papers', 'ink', 'gearpile', 'bookpile', 'cart', 'globe', 'rtable_t', 'rtable_o', 'chair_t',
                   'chair'},
    'archive_top': {'gearpile', 'papers', 'ink', 'bookpile', 'candles'},
    'archive_pulp': {'bookpile', 'cart', 'gearpile', 'papers', 'ink', 'desk', 'rlamp'},
    'archive_lost': {'desk', 'rlamp', 'bookpile_p', 'cart', 'globe', 'papers', 'chair', 'bookpile'},
}


def _furniture(ts, tz, pq, name=''):
    """Props and fixtures; the big ones only in the tilesets whose rooms use them."""
    upstairs = name in ('archive_hi', 'archive_top')
    V.add_props(ts, tz, tz, pq, only=PROPS_FOR.get(name, PROPS_ALL))
    if upstairs:
        V.add_archive_pictures(ts, ('orrery',) if name == 'archive_hi' else ('ledger',))   # Gallery / Index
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
    if not upstairs:
        return
    for nm, fc in (('cards', V.cards_face(24)),) if name == 'archive_top' else ():
        ts.add(nm + '2', fc.sub(0, 0, 16, 16), attr=SOLID)
        ts.add(nm, tz, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='marble')
    # two-cell catalogue cabinets drawn whole (art r6: not one cabinet stamped twice)
    for v, (seed, opened) in (('a', (3, False)), ('b', (8, True))) if name == 'archive_hi' else ():
        fc = cabinet(seed, opened)
        for half, x0 in (('l', 0), ('r', 16)):
            ts.add(f'cab{v}{half}2', fc.sub(x0, 0, 16, 16), attr=SOLID)
            ts.add(f'cab{v}{half}', tz, upper=fc.sub(x0, 16, 16, 16), attr=SOLID, upper_pri=False, base='marble')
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
        rows, cells, names = room_cells(rn, specs[rn], ts)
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
