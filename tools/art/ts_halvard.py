"""The Halvard (Ch2), painted whole with the town kit (vc_kit.py, as Veil city).

Each tileset paints its maps into one tall scene (maps stacked, a void row between), cuts it into
16x16 cells and dedupes them; ch2.wreck_maps lays the grids (build/gfx/<map>_halvard.json).
The cell plans are in halvard_plan.py.

What is painted here (early-art r3 asked for: no plank-tone blotches on open decks, wear only near
hatches and walls; hold walls drawn as frames and planks, not 1 px stripes):
  deck     world-periodic planking (64 px repeat): across on the orlop and gun deck (tarred there),
           fore-and-aft on the flooded decks (the lantern ring's dim band must not read as scanlines)
  faces    two-cell bulkheads on every north wall: the overhead beam, planked strakes with staggered
           butts, ribs every 32 px with trenails, a tar line; weed and barnacles on the wet decks
  rims     the tops of the side and south bulkheads; the hull mass between the decks is dark with
           broad, dim deck beams
  sand, bilge, gaps   organic shapes inside their cells (bilge shimmer and shaft dust colour-cycle)
  props    the existing ts_wreck props and pictures, stamped on the upper layer (ts_wreck still
           builds them; its palettes give their colours)
"""

import json
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import vc_kit as V  # noqa: E402
from vc_kit import Scene, col, to_tileset, add_ramps  # noqa: E402
from tileset import Tileset, SOLID, WATER  # noqa: E402
import halvard_plan as HP  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))

# own names: add_ramps is global and later modules (ts_brindle 'tar') overwrite a shared name
add_ramps({
    'plk': ['#120c08', '#2a1c12', '#3e2a1a', '#583c24', '#74522e', '#906a3c', '#ac864e'],
    'htar': ['#0e0a08', '#201610', '#32221a', '#463222', '#5e442e', '#78583a', '#94704c'],
    'wet': ['#100808', '#201810', '#302418', '#403020', '#504028', '#605034', '#786444'],   # 5-bit safe browns
    'hul': ['#0a0606', '#1a100a', '#2a1a10', '#3c2616', '#52361e', '#6c4a2a', '#8a6236', '#a87e48'],
    'snd': ['#6e5a40', '#8a7452', '#ae966a', '#ccb688', '#e4d4a8'],
    'bil': ['#060a0a', '#102020', '#163030', '#1e4240', '#2a5852', '#3a7066'],
    'shm': ['#5a9a88', '#8cc4ae', '#c4ecd8'],
    'lit': ['#c8b878', '#e8dca0', '#fff4c8'],
    'brn': ['#9a9282', '#cfc8b4'],
    'wee': ['#2e3a2a', '#4e5e3a'],
    'brs': ['#6a4a3a', '#a07a44', '#d0a860'],
})

DECK = {'wreck': 'plk', 'wreck_tar': 'htar', 'wreck_wet': 'wet'}
MASS = col('hul', 0)
FLOOR_KINDS = None            # every plan name but 'hull' is at floor level


def _rng(*k):
    return random.Random(hash(k) & 0xFFFFFFFF)


# ---------------------------------------------------------------------------
# textures (world-periodic, (h, w, 3) arrays)
# ---------------------------------------------------------------------------
def deck_tex(ramp, fore_aft=False, seed=1, bw=4):
    """Planks 4 px wide, 64 px repeat, butts staggered board to board. Each board length keeps one
    tone (two close steps), so the deck reads as boards, not blotches."""
    r = random.Random(seed)
    W, H = 64, 16
    t = np.zeros((H, W, 3), np.uint8)
    for b in range(16 // bw):
        y0 = b * bw
        joints = sorted({(b * 23 + 5) % 64, (b * 23 + 5 + 32 + r.choice((-6, 0, 6))) % 64})
        tones = {}
        for x in range(W):
            seg = sum(1 for j in joints if x >= j) % len(joints)
            tones.setdefault(seg, r.choice((3, 3, 4, 3, 2) if bw == 4 else (3, 3, 3, 4)))
            k = tones[seg]
            for y in range(bw):
                kk = k + (1 if y == 0 and bw == 4 else 0) - ((2 if not fore_aft else 1) if y == bw - 1 else 0)
                if bw == 8 and y in (1, 2):
                    kk += 1 if y == 1 else 0
                t[y0 + y, x] = col(ramp, kk)
        for j in joints:                          # the butt: a dark end, a lit end, two nails
            for y in range(bw - 1):
                t[y0 + y, j] = col(ramp, 1)
            t[y0 + 1, (j + 1) % W] = col(ramp, 5)
            t[y0 + 1, (j - 2) % W] = col(ramp, 1)
            t[y0 + 1, (j + 2) % W] = col(ramp, 1)
        for _ in range(3):                        # grain
            x = r.randrange(W)
            t[y0 + 1 + r.randrange(bw - 2), x] = col(ramp, tones[0] - 1)
    if fore_aft:
        t = np.ascontiguousarray(t.transpose(1, 0, 2))
    return t


def noise_tex(ramp, idx, size=32, seed=3, specks=None):
    r = random.Random(seed)
    t = np.zeros((size, size, 3), np.uint8)
    # blocky value noise at 8 px, smoothed by a 2x2 dither
    g = [[r.random() for _ in range(size // 8)] for _ in range(size // 8)]
    for y in range(size):
        for x in range(size):
            gx, gy = x / 8, y / 8
            x0, y0 = int(gx) % (size // 8), int(gy) % (size // 8)
            x1, y1 = (x0 + 1) % (size // 8), (y0 + 1) % (size // 8)
            fx, fy = gx - int(gx), gy - int(gy)
            v = (g[y0][x0] * (1 - fx) + g[y0][x1] * fx) * (1 - fy) + (g[y1][x0] * (1 - fx) + g[y1][x1] * fx) * fy
            v += ((x + y) % 2) * 0.12 - 0.06
            i = idx[min(len(idx) - 1, int(v * len(idx)))]
            t[y, x] = col(ramp, i)
    for (c, n) in (specks or ()):
        for _ in range(n):
            t[r.randrange(size), r.randrange(size)] = c
    return t


def water_tex(seed=7):
    r = random.Random(seed)
    t = noise_tex('bil', [1, 2, 2, 3], 32, seed)
    for _ in range(9):                            # ripple strokes, a few shimmer pixels (cycled)
        x, y = r.randrange(32), r.randrange(32)
        for i in range(r.choice((3, 4, 5))):
            t[y, (x + i) % 32] = col('bil', 4)
        t[y, (x + 1) % 32] = col('shm', r.randrange(3))
    return t


# ---------------------------------------------------------------------------
# the painter
# ---------------------------------------------------------------------------
class Hull(Scene):
    def __init__(self, cw, ch, kind):
        super().__init__(cw, ch)
        self.kind = kind
        self.ramp = DECK[kind]
        self.deck = deck_tex(self.ramp, fore_aft=(kind == 'wreck_wet'), seed={'wreck': 1, 'wreck_tar': 5,
                                                                                'wreck_wet': 9}[kind],
                             bw=8 if kind == 'wreck_wet' else 4)
        self.sand = noise_tex('snd', [0, 1, 1, 2, 2, 3], 32, 11, [(col('snd', 4), 6), (col('snd', 0), 6)])
        self.water = water_tex()
        self.solid_px = np.zeros((self.h, self.w), bool)
        self.base[:] = MASS


def _old_tileset(kind):
    import ts_wreck
    ts = ts_wreck.build_wreck(None, kind)
    pal = {p: ts.palettes[p] for p in ts.palettes}
    canv = {nm: (lo, up) for (nm, lo, up) in ts.order}
    return ts, pal, canv


def _stamp(v, cv, pal, x0, y0, skip=None):
    """Draw a ts_wreck canvas (palette indices, 0 = clear) on the mid layer at (x0, y0)."""
    v.mode = 'mid'
    for y in range(cv.h):
        for x in range(cv.w):
            i = cv.px[y][x]
            if i % 16 == 0 or (skip and i in skip):
                continue
            v.px(x0 + x, y0 + y, tuple(pal[i // 16][i % 16]))
    v.mode = 'base'


def blobs(plan, names, sigma, thr, H, W):
    """A soft-edged mask round the named cells: their cell mask blurred and thresholded, with a little
    pixel noise so the edge is ragged; drifts and pools, not squares."""
    m = np.array([[c in names for c in row] for row in plan.cells], float)
    m = np.kron(m, np.ones((16, 16)))
    k = np.exp(-0.5 * (np.arange(-int(sigma * 2.5), int(sigma * 2.5) + 1) / sigma) ** 2)
    k /= k.sum()
    pad = len(k) // 2
    f = np.pad(m, pad, mode='edge')
    f = np.apply_along_axis(lambda r: np.convolve(r, k, 'valid'), 1, f)
    f = np.apply_along_axis(lambda c: np.convolve(c, k, 'valid'), 0, f)
    yy, xx = np.mgrid[0:H * 16, 0:W * 16]
    noise = (((xx * 73856093) ^ (yy * 19349663)) % 97) / 97.0 - 0.5
    r = np.random.RandomState(len(plan.name) * 7 + len(names))
    lo = r.rand(H + 2, W + 2)                     # low-frequency wobble so long edges are not straight
    lo = np.kron(lo, np.ones((16, 16)))[8:8 + H * 16, 8:8 + W * 16]
    lo = np.apply_along_axis(lambda r_: np.convolve(r_, np.ones(9) / 9, 'same'), 1, lo)
    lo = np.apply_along_axis(lambda c: np.convolve(c, np.ones(9) / 9, 'same'), 0, lo)
    return f + noise * 0.08 + (lo - 0.5) * 0.35 > thr


def erode(m, n, diag=False):
    out = m.copy()
    for _ in range(n):
        e = out.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) + (((1, 1), (1, -1), (-1, 1), (-1, -1)) if diag else ()):
            e &= np.roll(np.roll(out, dy, 0), dx, 1)
        out = e
    return out


def dilate(m, n, diag=False):
    return ~erode(~m, n, diag)


def paint_plan(v, plan, oy, pal, canv, oldts):
    """Paint one map's plan into scene v at cell row oy. Returns the attr rows."""
    W, H = plan.w, plan.h
    g = plan.cells
    fl = np.array([[c != 'hull' for c in row] for row in g])
    kind_of = lambda x, y: g[y][x] if 0 <= x < W and 0 <= y < H else 'hull'
    isfl = lambda x, y: 0 <= x < W and 0 <= y < H and fl[y][x]
    Y0 = oy * 16
    ramp = v.ramp

    # ---- attributes (from the ts_wreck metatile of the same name) ----
    for y in range(H):
        for x in range(W):
            nm = g[y][x]
            a = oldts.metatiles[nm][2] if nm in oldts.metatiles else SOLID
            v.attr[oy + y, x] = a
            if nm == 'hull':
                v.solid_px[Y0 + y * 16:Y0 + y * 16 + 16, x * 16:x * 16 + 16] = True

    # ---- floor: planks everywhere at floor level ----
    for y in range(H):
        for x in range(W):
            if fl[y][x]:
                v.fill_tex(x * 16, Y0 + y * 16, 16, 16, v.deck)

    mask_of = lambda names: np.kron(np.array([[c in names for c in row] for row in g]), np.ones((16, 16), bool))

    def region(m):
        full = np.zeros((v.h, v.w), bool)
        full[Y0:Y0 + H * 16, :W * 16] = m
        return full

    floor_px = region(np.kron(fl, np.ones((16, 16), bool)))

    # ---- sand drifts: discs round the sand cells, ragged, kept off walls ----
    sand = blobs(plan, {'sand'}, 9.0, 0.3, H, W)
    sand = region(sand) & floor_px
    pal_ok = sand.copy()
    v.fill_tex(0, 0, v.w, v.h, v.sand, sand)
    rim = sand & ~erode(sand, 1)
    v.base[rim & ((xx_full(v) + yy_full(v)) % 2 == 0)] = col('snd', 0)
    v.add_shadow(dilate(sand, 1) & ~sand & floor_px, 1)

    # ---- bilge: pools inside their cells, rounded, with a waterline and wet planks round them ----
    bil = region(mask_of({'bilge', 'boom'} if plan.name == 'wreck_flood' else {'bilge'}))
    pool = erode(bil, 1) & region(blobs(plan, {'bilge', 'boom'} if plan.name == 'wreck_flood' else {'bilge'}, 7.0, 0.38, H, W))
    pool = erode(dilate(pool, 1, diag=True), 1, diag=True) & erode(bil, 1)
    v.fill_tex(0, 0, v.w, v.h, v.water, pool)
    edge = pool & ~erode(pool, 1)
    # a soft waterline, no shimmer dots on it (early-art r5: under `dim` a dotted cyan ring round every pool
    # outside the lantern read as a render bug)
    v.base[edge] = col('bil', 3)
    wetring = dilate(pool, 2, diag=True) & ~pool & floor_px
    v.add_shadow(wetring, 1)

    # ---- gaps: holes in the deck down to the black lower deck ----
    gap = region(mask_of({'gap', 'boom'} if plan.name == 'wreck_2' else {'gap'}))
    hole = gap.copy()
    for y in range(H):                            # ragged rims, board by board
        for x in range(W):
            if g[y][x] not in ('gap',) and not (g[y][x] == 'boom' and plan.name == 'wreck_2'):
                continue
            X, Y = x * 16, Y0 + y * 16
            isg = lambda a, b: kind_of(a, b) in ('gap', 'boom') if plan.name == 'wreck_2' else kind_of(a, b) == 'gap'
            if not isg(x - 1, y):
                for b in range(4):
                    k = (b * 3 + y * 5) % 4 + 1
                    hole[Y + b * 4:Y + b * 4 + 4, X:X + k] = False
            if not isg(x + 1, y):
                for b in range(4):
                    k = (b * 5 + y * 3 + 2) % 4 + 1
                    hole[Y + b * 4:Y + b * 4 + 4, X + 16 - k:X + 16] = False
            if not isg(x, y - 1):
                for i in range(16):
                    hole[Y:Y + 1 + (i * 7 + x * 3) % 3, X + i] = False
            if not isg(x, y + 1):
                for i in range(16):
                    hole[Y + 15 - (i * 5 + x) % 3:Y + 16, X + i] = False
    ys, xs = np.nonzero(hole)
    for py, px in zip(ys, xs):                    # joists of the deck below, deep in shade
        c = col('plk', 0)
        if px % 16 in (3, 4, 5, 11, 12, 13):
            c = col('plk', 1)
        if px % 16 in (3, 11):
            c = col('plk', 2)
        v.base[py, px] = c
    lip = hole & ~np.roll(hole, 1, 0)             # the far side: plank ends lit, then deep shadow
    for k, cc in ((0, col(ramp, 2)), (1, col(ramp, 1)), (2, col('plk', 0)), (3, col('plk', 0))):
        m = np.roll(lip, k, 0) & hole
        v.base[m] = cc
    near = gap & ~hole                            # splintered board ends round the hole
    spl = dilate(hole, 1) & ~hole & floor_px
    v.base[spl & ((xx_full(v) * 5 + yy_full(v) * 3) % 4 != 0)] = col(ramp, 5)
    v.base[dilate(hole, 2) & ~dilate(hole, 1) & floor_px & ((xx_full(v) + yy_full(v)) % 3 == 0)] = col(ramp, 1)

    # ---- shadows: under each bulkhead face and along the west walls ----
    shad = np.zeros((v.h, v.w), np.int8)
    for y in range(H):
        for x in range(W):
            if not fl[y][x]:
                continue
            X, Y = x * 16, Y0 + y * 16
            if not isfl(x, y - 1):
                shad[Y:Y + 3, X:X + 16] = np.maximum(shad[Y:Y + 3, X:X + 16], 2)
                shad[Y + 3:Y + 6, X:X + 16] = np.maximum(shad[Y + 3:Y + 6, X:X + 16], 1)
            if not isfl(x - 1, y):
                shad[Y:Y + 16, X:X + 3] = np.maximum(shad[Y:Y + 16, X:X + 3], 1)
    for y in range(H):                            # props sit in a little shadow of their own
        for x in range(W):
            if g[y][x] not in ('deck', 'hull', 'sand', 'bilge', 'gap', 'hatch', 'shaft', 'boom', 'ladder') \
                    and not g[y][x].startswith(('mast', 'cargonet')):
                X, Y = x * 16, Y0 + y * 16
                e = np.zeros((v.h, v.w), bool)
                yy_, xx_ = np.ogrid[Y:Y + 16, X:X + 16]
                e[Y:Y + 16, X:X + 16] = ((xx_ - X - 9) / 6.5) ** 2 + ((yy_ - Y - 13) / 3.0) ** 2 <= 1
                shad[e] = np.maximum(shad[e], 1)
    for d in (1, 2):
        v.add_shadow((shad == d) & floor_px & ~hole, d)
    v.apply_shadow()

    # ---- bulkhead faces (two cells over a north edge) ----
    for y in range(H):
        for x in range(W):
            if fl[y][x] or not isfl(x, y + 1):
                continue
            paint_face(v, x, oy + y - 1, plan, x, y,
                       left_end=not (not isfl(x - 1, y) and isfl(x - 1, y + 1)),
                       right_end=not (not isfl(x + 1, y) and isfl(x + 1, y + 1)))

    # ---- rims: the tops of the side and south bulkheads ----
    for y in range(H):
        for x in range(W):
            if fl[y][x]:
                continue
            if isfl(x, y + 1) or (y + 2 < H and isfl(x, y + 2) and not isfl(x, y + 1)):
                continue                          # a face cell
            X, Y = x * 16, Y0 + y * 16
            if isfl(x + 1, y):                    # west wall: its cap on the right
                v.base[Y:Y + 16, X + 11] = col('hul', 0)
                v.base[Y:Y + 16, X + 12:X + 15] = col('hul', 3)
                v.base[Y:Y + 16, X + 12] = col('hul', 4)
                v.base[Y:Y + 16, X + 15] = col('hul', 5)
                for k in range(0, 16, 8):
                    v.base[Y + k + 6, X + 12:X + 15] = col('hul', 2)
            if isfl(x - 1, y):                    # east wall: its cap on the left
                v.base[Y:Y + 16, X + 4] = col('hul', 0)
                v.base[Y:Y + 16, X + 1:X + 4] = col('hul', 3)
                v.base[Y:Y + 16, X + 0] = col('hul', 4)
                for k in range(0, 16, 8):
                    v.base[Y + k + 6, X + 1:X + 4] = col('hul', 2)
            if isfl(x, y - 1):                    # south wall: a rail along its top
                v.base[Y:Y + 1, X:X + 16] = col('hul', 6)
                v.base[Y + 1:Y + 4, X:X + 16] = col('hul', 4)
                v.base[Y + 3, X:X + 16] = col('hul', 3)
                v.base[Y + 4, X:X + 16] = col('hul', 0)
                for k in range(4, 16, 16):
                    v.base[Y + 1:Y + 4, X + k] = col('hul', 2)

    # ---- ports and breaches on the faces ----
    for (x, y) in plan.ports:
        port(v, x * 16 + 8, Y0 + (y - 1) * 16 + 11, v.kind == 'wreck_tar')
    for (x, y) in plan.breaches:
        breach(v, x * 16, Y0 + (y - 1) * 16)

    # ---- hatches: coaming, a dark well and a ladder going down ----
    for y in range(H):
        for x in range(W):
            if g[y][x] != 'hatch':
                continue
            X, Y = x * 16, Y0 + y * 16
            v.rect(X + 1, Y + 2, 14, 12, col('hul', 1))
            v.rect(X + 2, Y + 3, 12, 10, col('plk', 0))
            v.rect(X + 1, Y + 2, 14, 1, col('hul', 6))
            v.rect(X + 1, Y + 13, 14, 1, col('hul', 3))
            for ry in (5, 8, 11):
                v.rect(X + 5, Y + ry, 6, 1, col('hul', 3 if ry < 11 else 2))
            v.rect(X + 4, Y + 3, 1, 10, col('hul', 2)); v.rect(X + 11, Y + 3, 1, 10, col('hul', 2))
            ring = np.zeros((v.h, v.w), bool)
            ring[Y:Y + 16, X - 3:X + 19] = True     # scuffed boards round the coaming
            ring[Y + 2:Y + 14, X + 1:X + 15] = False

    # ---- props, pictures, the ladder: the ts_wreck canvases on the upper layer ----
    for y in range(H):
        for x in range(W):
            nm = g[y][x]
            if nm in ('deck', 'hull', 'sand', 'bilge', 'gap', 'hatch', 'shaft', 'boom'):
                continue
            lo, up = canv.get(nm, (None, None))
            X, Y = x * 16, Y0 + y * 16
            if up is not None:
                _stamp(v, up, pal, X, Y)
            elif lo is not None:                  # a picture cell: its clear pixels show the deck
                _stamp(v, lo, pal, X, Y)

    # ---- spars over the gaps and pools (walkable) ----
    spans = list(plan.booms)
    if plan.name == 'wreck_2':
        spans.append((14, 18, 15))
    for (x0, y, x1) in spans:
        X0, X1, Y = x0 * 16, x1 * 16, Y0 + y * 16
        v.mode = 'mid'
        v.rect(X0, Y + 3, X1 - X0, 1, col('plk', 0))
        v.rect(X0, Y + 4, X1 - X0, 8, col('hul', 5))
        v.rect(X0, Y + 4, X1 - X0, 1, col('hul', 7))
        v.rect(X0, Y + 10, X1 - X0, 1, col('hul', 3))
        v.rect(X0, Y + 11, X1 - X0, 1, col('hul', 2))
        v.rect(X0, Y + 12, X1 - X0, 1, col('plk', 0))
        for X in range(X0 + 3, X1, 16):          # lashings
            v.rect(X, Y + 4, 1, 8, col('snd', 1)); v.rect(X + 1, Y + 4, 1, 8, col('snd', 3))
        v.mode = 'base'

    # ---- daylight shafts lying across the deck (priority layer, dithered, dust cycles): one band
    # through the shaft cells, slanting down-right from the light source ----
    cells = [(x, y) for y in range(H) for x in range(W) if g[y][x] == 'shaft']
    if cells:
        msk = region(np.kron(np.array([[c == 'shaft' for c in row] for row in g]), np.ones((16, 16), bool)))
        msk = dilate(msk, 3, diag=True) & region(np.kron(fl, np.ones((16, 16), bool)))
        X, Y = xx_full(v), yy_full(v)
        u = (X - Y * 0.5) % 24
        band = (np.abs(u - 12) < 7) & ((X + Y) % 2 == 0)
        band &= ~((np.abs(u - 12) > 4.5) & ((X // 2 + Y) % 2 == 0))
        for (py, px) in zip(*np.nonzero(msk & band)):
            v.px(int(px), int(py), col('lit', int(px + py * 3) % 3), over=True)


def xx_full(v):
    return np.indices((v.h, v.w))[1]


def yy_full(v):
    return np.indices((v.h, v.w))[0]


def paint_face(v, cx, cy, plan, px_, py_, left_end, right_end):
    """A 32-px bulkhead in cells (cx, cy) and (cx, cy + 1): beam lip, strakes, a rib every 32 px."""
    X, Y = cx * 16, cy * 16
    wet = v.kind == 'wreck_wet'
    tar = v.kind == 'wreck_tar'
    for py in range(32):
        for px in range(16):
            wx = X + px
            if py < 4:                            # the overhead beam's lit lip
                c = col('hul', (1, 6, 4, 1)[py])
            elif py >= 30:
                c = col('hul', 0)
            else:
                s = (py - 4) // 6                 # strakes
                sy = (py - 4) % 6
                butt = (wx + s * 21) % 64 in (0,)
                k = 4 - (1 if s >= 3 else 0)
                if sy == 0:
                    k += 1
                if sy == 5:
                    k = 1 if not tar else 0
                if butt and sy < 5:
                    k = 1
                c = col('hul', k)
                if wet and py >= 20:              # where the sea stood: dark, weed, barnacles
                    c = col('hul', max(1, k - 1))
                    h = ((wx * 2654435761) >> 7 ^ py * 40503) % 11
                    if (py in (20, 21) and h < 6) or (py == 22 and h < 3):
                        c = col('wee', (wx // 2 + py) % 2)
                    if py > 22 and h == 0:
                        c = col('brn', (wx // 3) % 2)
            v.base[Y + py, X + px] = c
        # a rib every 32 px
    for px in range(16):
        wx = X + px
        r = wx % 32
        if 12 <= r <= 16:
            for py in range(4, 30):
                c = col('hul', 5 if r == 12 else 2 if r == 16 else 4)
                if r == 14 and (py - 6) % 7 == 0:
                    c = col('hul', 1)
                if wet and py >= 20 and r != 12:
                    c = col('hul', 3)
                v.base[Y + py, wx] = c
    if not wet:                                   # tar line
        v.base[Y + 21, X:X + 16] = col('hul', 0)
    if left_end:
        v.base[Y:Y + 32, X] = col('hul', 0)
        v.base[Y + 4:Y + 30, X + 1] = col('hul', 6)
    if right_end:
        v.base[Y:Y + 32, X + 15] = col('hul', 0)
        v.base[Y + 4:Y + 30, X + 14] = col('hul', 2)


def port(v, cx, cy, gun):
    if gun:                                       # a square gun port, its lid hinged up, daylight
        v.rect(cx - 5, cy - 6, 10, 2, col('hul', 6))
        v.rect(cx - 5, cy - 4, 10, 8, col('hul', 0))
        v.rect(cx - 4, cy - 3, 8, 6, col('lit', 0))
        v.rect(cx - 4, cy - 3, 8, 2, col('lit', 1))
        v.rect(cx - 4, cy + 1, 8, 2, col('bil', 3))
        v.rect(cx - 5, cy + 4, 10, 1, col('hul', 6))
        return
    for y in range(-5, 6):
        for x in range(-5, 6):
            d = (x * x + y * y) ** 0.5
            if d <= 4.6:
                c = col('brs', 2 if (x + y) < -2 else 1 if d > 3.5 else 0)
                if d <= 3.2:
                    c = col('lit', 0) if x + y < 0 else col('bil', 3)
                    if d <= 1.2 and x < 0:
                        c = col('lit', 2)
                v.px(cx + x, cy + y, c)
            elif d <= 5.4:
                v.px(cx + x, cy + y, col('hul', 0))


def breach(v, X, Y):
    """Stove-in planks across both face cells, sand pouring in, daylight behind."""
    for y in range(4, 32):
        for x in range(16):
            d = ((x - 8) / 6.5) ** 2 + ((y - 19) / 13) ** 2
            if d < 0.55:
                c = col('lit', 1) if y < 12 and (x + y) % 2 else col('snd', 3 if (x * 3 + y) % 4 else 2)
                if y > 22:
                    c = col('snd', 2 + (x + y) % 2)
                v.px(X + x, Y + y, c)
            elif d < 0.85:
                v.px(X + x, Y + y, col('hul', 0) if (x * 3 + y) % 4 else col('hul', 6))


# ---------------------------------------------------------------------------
def painted(kind):
    plans = [HP.PLANS[n]() for n in HP.TILESETS[kind]]
    cw = max(p.w for p in plans)
    ch = sum(p.h + 1 for p in plans)
    v = Hull(cw, ch, kind)
    ts_old, pal, canv = _old_tileset(kind)
    rows, oy = {}, 0
    for p in plans:
        paint_plan(v, p, oy, pal, canv, ts_old)
        rows[p.name] = (oy, p.h, p.w)
        v.attr[oy + p.h, :] = SOLID
        oy += p.h + 1
    return v, rows


def build_halvard(outdir=None, kind='wreck'):
    v, rows = painted(kind)
    ts = Tileset(kind)
    pins = {6: [col('shm', 0), col('shm', 1), col('shm', 2)], 7: [col('lit', 0), col('lit', 1), col('lit', 2)]}
    grid, pals = to_tileset(v, ts, 'hv', pins=pins)
    ts.cycle(6, 1, 3, 11)                         # bilge shimmer
    ts.cycle(7, 1, 3, 13)                         # dust turning in the light shafts
    from pixel import Canvas
    c = Canvas(16, 16)
    c.px = [[1 * 16 + 1] * 16 for _ in range(16)]
    ts.add('void', c, attr=SOLID)
    try:
        from PIL import Image
        Image.fromarray(ts.shown).save(os.path.join(ROOT, 'build', f'room_{kind}_snes.png'))
    except Exception:
        pass
    ts.grids = {}
    for nm, (oy, h, w) in rows.items():
        ts.grids[nm] = [row[:w] for row in grid[oy:oy + h]]
    if outdir:
        ts.build(outdir)
        for nm, g in ts.grids.items():
            json.dump({'grid': g}, open(os.path.join(outdir, f'{nm}_halvard.json'), 'w'))
    return ts


if __name__ == '__main__':
    for k in HP.TILESETS:
        build_halvard(None, k)
