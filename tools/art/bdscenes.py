#!/usr/bin/env python3
"""Painted battle backdrops (true colour, see bdkit.py). Each function returns
a bdkit.Scene; SCENES maps backdrop names to them. Backdrops not listed here
still come from the old one-palette builders in backdrops.py."""
from bdkit import *  # noqa: F401,F403

SCENES = {}


# =====================================================================
# Shared pieces
# =====================================================================
def clouds(s, y0, y1, seed, cols, cover=0.45, cell=(96, 12), drift=1, hint=0, light=1.0):
    """Banks of cloud lit from below (sunset) or above (light < 0): stretched
    noise thresholded; colour runs dark..light (cols) by how near the lit edge
    a pixel is, so each cloud reads as a volume."""
    n = vnoise(cell, seed, 5, persist=0.55)
    env = smooth((Y - y0) / 10) * smooth((y1 - Y) / 10)
    T = n * env
    thr = 1 - cover
    m = (T > thr * 0.62) & (Y >= y0) & (Y < y1)
    T = np.where(m, T, 0)
    dT = T - np.roll(T, -3 if light > 0 else 3, 0)    # > 0 near the lit edge
    core = np.clip((T - thr * 0.62) / 0.12, 0, 1)
    t = np.clip(0.35 + dT * 9 * abs(light) - (1 - core) * 0.15, 0, 1)
    s.put(m, ramp(t, cols), dith=0.8, hint=hint)
    s.band(y0, y1, drift=drift)
    return m


def coral_head(s, cx, base, h, w, seed, cols, hint=None):
    """A bleached coral head: lumpy dome with branch stubs (cols: dark..light)."""
    r = np.random.default_rng(seed)
    d = ell_d(cx, base, w, h)
    lump = vnoise(8, seed, 2) * 0.35
    m = (d + lump - 0.15 < 1) & (Y <= base)
    for _ in range(int(w / 3)):
        bx = cx + r.uniform(-w * 0.8, w * 0.8)
        bt = base - h * r.uniform(0.9, 1.5)
        m |= line_mask([(bx, base - h * 0.4), (bx + r.uniform(-4, 4), bt)], width=2)
    lightx = smooth((wrapdx(X, cx) + w) / (2 * w))
    t = 0.25 + 0.6 * lightx - 0.3 * smooth((Y - (base - h)) / (h + 1)) + vnoise(4, seed + 1, 2) * 0.3
    s.put(m, ramp(t, cols), dith=0.3, hint=hint)
    return m


# =====================================================================
# The Dry Flats: the drained sea floor at evening
# =====================================================================
def flats():
    s = Scene('flats')
    HZ = 96
    s.sky = [(0, '#1c2048'), (28, '#38406c'), (54, '#7a5e80'), (74, '#c47c72'), (88, '#ecae7c'),
             (96, '#f6d49c'),
             # below the horizon colour 0 is only seen in puddles: the sky, mirrored
             (97, '#f0c890'), (110, '#d89078'), (130, '#9a6a80'), (170, '#4a4870'), (223, '#262a50')]
    # sun low over the old coast, with a dithered halo
    d = ell_d(186, 80, 9, 9)
    s.put((d >= 1.5) & (d < 2.2) & (Y < 96), '#f4c08c', hint=0)        # solid halo rings, no dot dither
    s.put((d >= 1) & (d < 1.5), '#fcdcaa', hint=0)
    s.put(d < 1, '#fff4d0', hint=0)
    clouds(s, 10, 58, 3, ['#3c3866', '#5e4c78', '#8a6688', '#c47c80', '#f4b08c'], cover=0.5, drift=1)
    s.drifts = [0, 3, -2, 0]
    # far coast: the old sea cliffs, hazy violet, a notch of light on their tops
    far = HZ - 6 - 16 * ridge(X, 11, sharp=0.4) - 6 * ridge(X * 3 % W, 12)
    m = (Y >= far) & (Y < HZ)
    t = smooth((Y - far) / 14)
    s.put(m, mix(hexc('#9a7c9c'), hexc('#c89c9a'), t), dith=0.8, hint=0)
    s.put(m & (Y < far + 1.5), '#e8b8a0', hint=0)
    # mid: coral spires and the listing hull of a ship that never got out
    mid = HZ - 3 - 5 * ridge(X, 21, terms=((2, 1), (5, .6), (9, .4), (16, .3)))
    m2 = (Y >= mid) & (Y < HZ + 2)
    hull_c = 52
    u = wrapdx(X, hull_c)
    keel = HZ + 1
    top = HZ - 20 + 0.004 * u ** 2 + 0.06 * u
    hull = (np.abs(u) < 44) & (Y >= top) & (Y < keel)
    ribs = (np.abs(u) < 40) & (Y >= top - 7) & (Y < top) & ((np.abs(u + 3) % 7) < 1.5)
    mast = line_mask([(hull_c - 6, HZ - 18), (hull_c + 4, HZ - 35)], width=2)
    yard = line_mask([(hull_c - 6, HZ - 30), (hull_c + 12, HZ - 27)], width=1)
    spar = line_mask([(hull_c + 22, HZ - 14), (hull_c + 28, HZ - 33)], width=1)
    sil = m2 | hull | ribs | mast | yard | spar
    s.put(sil, '#5a4660', hint=1)
    s.put(sil & ~np.roll(sil, 1, 1) & (Y < HZ), '#8a5e6a', hint=1)      # rim light on the sun side? (left)
    s.put(sil & ~np.roll(sil, -1, 1) & (Y < HZ), '#d08070', hint=1)     # sun from the right
    s.put(hull & (np.abs((Y - top) - 6) < 0.6), '#46384e', hint=1)      # a wale
    s.band(58, HZ + 4, depth=3, wob=0)
    s.band(HZ - 4, HZ + 6, depth=3, wob=1, wobf=3)                      # heat shimmer on the horizon
    # floor: mud warming toward us, haze at the horizon
    fy = Y >= HZ
    p = persp(Y, HZ)
    tex = vnoise(32, 5, 4)
    base = ramp(np.clip(p * 1.15 + (tex - 0.5) * 0.25, 0, 1),
                ['#d8a888', '#c89470', '#b07c58', '#966644', '#7a5236', '#5e3e2a'])
    haze = smooth(1 - (Y - HZ) / 16)
    base = mix(base, hexc('#f0c8a0'), haze * 0.7)
    s.put(fy, base, dith=0.7, hint=2)
    # sun glare streak on the wet mud toward the sun
    gl = fy & (np.abs(wrapdx(X, 186)) < 2 + (Y - HZ) * 0.3) & (Y < HZ + 26) & (vnoise((16, 3), 9) > 0.5)
    s.shade(gl, ('#f8dcb0', 0.5 * (1 - (Y - HZ) / 26)))
    # mud-crack polygons, bigger as they come closer (strips of periodic Voronoi)
    crack = np.zeros((H, W), bool)
    plate = np.zeros((H, W))
    for (y0, y1, n, sd) in ((HZ + 6, 120, 28, 31), (118, 146, 18, 32), (144, 178, 12, 33), (176, 224, 8, 34)):
        d1, d2, ids = voronoi_strip(y0, y1, n, sd)
        wdt = 0.6 + (y0 - HZ) / 60
        c = (d2 - d1) < wdt
        crack |= c
        rim = ((d2 - d1) >= wdt) & ((d2 - d1) < wdt + 1.2 + (y0 - HZ) / 50)
        plate = np.where(np.isfinite(d1), hash01(ids, 3), plate)
        up = np.roll(c, 1, 0) & ~c          # just below a crack: the plate's lifted lip
        dn = np.roll(c, -1, 0) & ~c         # just above a crack: in its shadow
        s.shade(up & fy, ('#f4d4ac', 0.45))
        s.shade(dn & fy & (y0 > 130), 0.8)
        s.shade(rim & fy & ~crack, ('#f0c8a0', 0.15))
    s.shade(fy & (Y > HZ + 6), 0.92 + 0.16 * plate)
    s.put(crack & fy & (Y > HZ + 6), mix(hexc('#6a4430'), hexc('#3a2418'), p), hint=2)
    # salt crust drifts: pale streaks along the old current
    salt = fy & (vnoise((64, 6), 41, 3) * (0.6 + 0.4 * p) > 0.6) & (Y > HZ + 8)
    s.shade(salt & ~crack, ('#f4ead8', 0.45))
    # puddles: transparent, so they show the mirrored sky (colour 0 below the horizon)
    for (cx, cy, rx) in ((92, 118, 22), (160, 106, 12), (240, 140, 18), (40, 152, 24)):
        sc = 0.5 + persp(cy, HZ)
        ry = max(1.5, rx * 0.16 * sc)
        dd = ell_d(cx, cy, rx, ry) + (vnoise(8, cx) - 0.5) * 0.3
        s.put((dd < 1.18) & (dd >= 1), '#4a3020', hint=2)               # dark wet rim
        s.clear(dd < 1)
        s.put((dd < 0.9) & (np.abs(Y - (cy - ry * 0.4)) < 0.6) & (hash01(X.astype(int) // 3, cx) > 0.6), '#f8e4c0', hint=2)
    # bleached coral heads and a ribcage of something large, near the front
    # (kept off the battlers' feet: the coral at the back right, the ribcage mid-left)
    coral_head(s, 238, 112, 8, 11, 51, ['#7a6a66', '#b0a49c', '#e0d8cc', '#fff8ec'], hint=2)
    coral_head(s, 4, 118, 10, 13, 52, ['#6a5a58', '#a8988e', '#d8ccc0', '#fff6ea'], hint=2)
    ribs2 = np.zeros((H, W), bool)
    for k in range(5):
        x0 = 112 + k * 6
        ribs2 |= line_mask([(x0, 112), (x0 + 4, 102 - k % 2 * 2), (x0 + 9, 104)], width=1)
    ribs2 |= line_mask([(110, 112), (146, 111)], width=1)
    s.put(ribs2, '#e8dccc', hint=2)
    s.put(ribs2 & ~np.roll(ribs2, -1, 0), '#8a7466', hint=2)
    s.floor, s.outdoor = HZ + 4, True
    s.calm_k = 0.38                             # cracked mud was the busiest floor
    return s


SCENES['flats'] = flats


def cumulus(s, cx, base, w, h, seed, cols, hint=0, light=(-0.5, -0.9)):
    """A heaped cloud: overlapping puffs on a flat base, shaded as a volume."""
    r = np.random.default_rng(seed)
    m = np.zeros((H, W), bool)
    for k in range(int(6 + w / 6)):
        u = r.uniform(-1, 1)
        px = cx + u * w * 0.5
        pr = (1 - abs(u) * 0.6) * h * r.uniform(0.45, 0.8)
        py = base - pr * r.uniform(0.3, 0.9)
        m |= ell_d(px, py, pr * 1.25, pr) < 1
    m &= Y <= base
    l = relief(m, seed, 8, 3, 0.25, light)
    under = smooth((Y - (base - h * 0.35)) / (h * 0.35))
    t = np.clip(l * 1.15 - under * 0.45, 0, 1)
    s.put(m, ramp(t, cols), dith=0.6, hint=hint)
    return m


def rock(s, mask, seed, cols, light=(-0.6, -0.8), cell=24, bulge=5, rough=0.7, dith=0.5, hint=None, crack=True):
    """Fill mask with lit, lumpy rock (cols dark..light) and a dark outline."""
    l = relief(mask, seed, cell, bulge, rough, light)
    t = np.clip(l * 1.1 - 0.05, 0, 1)
    s.put(mask, ramp(t, cols), dith=dith, hint=hint)
    edge = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
    s.put(edge, cols[0], hint=hint)
    if crack:
        v = vnoise((16, 32), seed + 7, 3)
        cr = mask & (np.abs(v - 0.5) < 0.012) & ~edge
        s.put(cr, cols[0], hint=hint)
    return l


def foam_line(s, y_of_x, cols, hint=None, width=2):
    yy = y_of_x(X)
    m1 = (Y >= yy) & (Y < yy + width)
    s.put(m1, cols[-1], hint=hint)
    s.put((Y >= yy + width) & (Y < yy + width + 1) & ((X.astype(int) // 2 + Y.astype(int)) % 3 != 0), cols[0], hint=hint)


# =====================================================================
# Brindle beach: morning, the lighthouse on its headland
# =====================================================================
def beach():
    """Brindle bay after the sea drew back: the water is a bright line far out
    on the horizon, the bay floor is wet sand and runnels, a boat lies where
    the tide left it, and the lighthouse on the headland is dark."""
    s = Scene('beach')
    HZ = 84
    SEA = HZ + 3                               # the sea, far out: a thin band below the horizon
    s.sky = [(0, '#2a6cc8'), (40, '#5a9ae0'), (70, '#9ccaf0'), (HZ, '#d8f0f8'),
             (HZ + 1, '#4a8cc0'), (SEA, '#88c0e0'),
             # below: only seen in runnels and tide pools: the sky, mirrored
             (SEA + 1, '#c8e4f0'), (110, '#a8d0ec'), (STAGE, '#78aee0'), (223, '#78aee0')]
    ccol = ['#7a92c0', '#a8bcdc', '#d4e2f2', '#f4f8ff', '#ffffff']
    for k, (cx, b, w, h) in enumerate(((40, 34, 54, 20), (120, 22, 30, 12), (176, 44, 70, 24), (236, 18, 26, 9))):
        cumulus(s, cx, b, w, h, 70 + k, ccol)
    s.put((Y > 50) & (Y < 66) & (vnoise((128, 4), 71, 3) > 0.62), '#c8dcf0', dith=0.6, hint=0)
    s.drifts = [0, 2, 0, 0]
    # the headland and its lighthouse (right), a far island in the haze (left)
    hd = HZ - 2 - np.clip(30 - np.abs(wrapdx(X, 212)) * 0.55, 0, 40) - 4 * ridge(X, 4)
    hm = (Y >= hd) & (Y < SEA + 1) & (np.abs(wrapdx(X, 212)) < 54)
    rock(s, hm, 3, ['#3a4a58', '#5a6a70', '#7c8a88', '#a8b0a0'], light=(-0.8, -0.5), cell=16, bulge=3, hint=0, dith=0.2)
    grass = hm & (Y < hd + 3 + 2 * vnoise(4, 5))
    s.put(grass, mix(hexc('#5a8a48'), hexc('#88b060'), vnoise(4, 6)), hint=0)
    lx, ltop = 214, HZ - 56
    tower = (np.abs(wrapdx(X, lx)) < 4 + (Y - ltop) * 0.06) & (Y >= ltop) & (Y < HZ - 26)
    s.put(tower, '#e8e4d8', hint=0)
    s.put(tower & (wrapdx(X, lx) > 1), '#b0aca8', hint=0)
    s.put(tower & ((Y - ltop) % 8 < 3) & (Y > ltop + 6), '#c84838', hint=0)
    s.put(tower & (wrapdx(X, lx) > 1) & ((Y - ltop) % 8 < 3) & (Y > ltop + 6), '#8a3028', hint=0)
    s.put((np.abs(wrapdx(X, lx)) < 3) & (Y >= ltop - 5) & (Y < ltop), '#3a4450', hint=0)       # the lamp: dark
    s.put((np.abs(wrapdx(X, lx)) < 1) & (Y >= ltop - 4) & (Y < ltop - 2), '#7a8a98', hint=0)   # a glint on cold glass
    s.put((np.abs(wrapdx(X, lx)) < 5) & (Y >= ltop - 7) & (Y < ltop - 5), '#5a4040', hint=0)
    isl_h = np.clip(9 - np.abs(wrapdx(X, 60)) * 0.22, 0, 9) * (0.8 + 0.2 * ridge(X * 2 % W, 8))
    isl = blur(((Y >= HZ - isl_h) & (Y < HZ + 1) & (np.abs(wrapdx(X, 60)) < 42)).astype(float), 1) > 0.5
    s.put(isl, mix(hexc('#8aa8c4'), hexc('#a8c0d8'), smooth((HZ - Y) / 9)), hint=0)
    # the sea: a bright line far out, with a few glints
    sea = (Y > HZ) & (Y <= SEA) & ~hm
    s.clear(sea)
    s.put(sea & (Y == SEA) & (hash01(X.astype(int) // 3, 11) > 0.55), '#e8f8ff', hint=0)
    s.band(0, SEA + 1, depth=3)
    s.band(0, HZ - 14, depth=3, drift=1)
    # the bay floor: wet sand, darker and glossier far out, ribbed by the ebb
    fl = Y > SEA
    p = persp(Y, SEA)
    rip = np.sin((X * 0.06 + Y * (0.7 + p * 0.5) + 6 * vnoise((64, 16), 24, 2)) * (2.4 - p * 1.4))
    base = ramp(np.clip(0.30 + p * 0.45 + rip * 0.07 + (vnoise((48, 8), 25, 3) - 0.5) * 0.18, 0, 1),
                ['#7a8a8c', '#9a9a8c', '#b4a88c', '#c8b48e', '#d8c49c'])
    base = mix(base, hexc('#b8ccd4'), smooth(1 - (Y - SEA) / 10) * 0.6)        # wet sheen far out
    s.put(fl, base, hint=2)
    wetp = fl & (vnoise((96, 10), 32, 3) > 0.56)
    s.shade(wetp, ('#8a9a9c', 0.35 * (1 - p * 0.5)))
    s.shade(fl & np.roll(wetp, 1, 0) & ~wetp, ('#e8dcc0', 0.3))           # lit lip on each wet patch
    # the old tide line: a ragged band of wrack and shells mid-bay
    tl = 104 + 2 * wave(X, 27) + wave(X * 3 % W, 28)
    wr = fl & (np.abs(Y - tl) < 1.0 + 0.6 * vnoise((16, 2), 29)) & (vnoise((8, 2), 30) > 0.35)
    s.put(wr, mix(hexc('#4a5a30'), hexc('#6a7a3a'), vnoise(4, 31)), hint=2)
    # runnels: winding channels of left-behind water, transparent (they mirror the sky)
    for (x0, x1, y0, y1, sd, w0, w1) in ((-20, 140, 96, 124, 41, 0.6, 2.2), (150, 290, 92, 112, 42, 0.5, 1.6)):
        t = np.clip((X - x0) / (x1 - x0), 0, 1)
        cy = y0 + (y1 - y0) * t + 3 * wave(X * 2 % W, sd)
        hw = w0 + (w1 - w0) * t
        ch = fl & (X >= x0) & (X < x1) & (np.abs(Y - cy) < hw)
        s.put(fl & (X >= x0) & (X < x1) & (np.abs(Y - cy) < hw + 1.2) & ~ch, '#6a6a5a', hint=2)
        s.clear(ch)
    for (cx, cy, rx) in ((150, 132, 20), (36, 146, 16)):             # tide pools
        sc = 0.5 + persp(cy, SEA)
        dd = ell_d(cx, cy, rx, rx * 0.2 * sc) + (vnoise(8, cx) - 0.5) * 0.3
        s.put((dd < 1.2) & (dd >= 1), '#6a6656', hint=2)
        s.clear(dd < 1)
        s.put((dd < 0.85) & (np.abs(Y - cy) < 0.6) & (hash01(X.astype(int) // 2, cx) > 0.6), '#ffffff', hint=2)
    # a rowboat left on its side where the water went, mid-left
    bx, by = 52, 104
    u = wrapdx(X, bx) / 20
    boat = (np.abs(u) < 1) & (Y >= by - 6 + 3 * u ** 2) & (Y < by + 1 - np.abs(u) ** 3 * 2)
    s.put(boat, ramp(np.clip((Y - by + 6) / 7, 0, 1), ['#c8a070', '#8a6038', '#4a3018']), hint=2)
    s.put(boat & (np.abs(Y - (by - 3 + 2 * u ** 2)) < 0.6), '#e8d8b0', hint=2)
    s.put(fl & ~boat & (ell_d(bx + 4, by + 1, 24, 2) < 1), '#6a6a5a', hint=2)                    # its shadow
    s.put(line_mask([(bx + 14, by - 4), (bx + 30, by - 12)], 1), '#5a4028', hint=2)            # an oar
    # old mooring posts marching out toward the sea, right of centre
    for k, (px, py) in enumerate(((156, 96), (166, 99), (178, 103), (192, 108))):
        sc = 0.4 + persp(py, SEA) * 1.2
        post = (np.abs(wrapdx(X, px)) < 1.6 * sc + 0.5) & (Y >= py - 10 * sc) & (Y < py)
        s.put(post, '#4a3a2a', hint=2)
        s.put(post & (wrapdx(X, px) < 0), '#7a6448', hint=2)
        s.put(post & (Y > py - 3 * sc), '#3a4a2a', hint=2)                                    # weed line
    # shells and pebbles, kept small and few near the battlers
    r = np.random.default_rng(26)
    for _ in range(22):
        x, y = r.uniform(0, W), r.uniform(SEA + 10, STAGE - 2)
        sc = 0.5 + persp(y, SEA)
        m = ell_d(x, y, 1.8 * sc, 1.1 * sc) < 1
        s.put(m, '#f0e4d4' if r.random() < 0.6 else '#7a7a74', hint=2)
    s.floor, s.outdoor = SEA + 1, True
    s.calm_k = 0.7
    return s


SCENES['beach'] = beach


def stalactites(s, y_top, n, seed, cols, maxlen=30, hint=None, xs=None):
    r = np.random.default_rng(seed)
    m = np.zeros((H, W), bool)
    for k in range(n):
        x = xs[k] if xs is not None else r.uniform(0, W)
        L = r.uniform(0.3, 1) * maxlen
        w = r.uniform(2, 5) * (0.5 + L / maxlen)
        y0 = y_top(x) if callable(y_top) else y_top
        m |= (np.abs(wrapdx(X, x)) < w * (1 - (Y - y0) / L) ** 1.3) & (Y >= y0 - 2) & (Y < y0 + L)
    return m


def light_cone(s, x0, y0, x1a, x1b, y1, col, strength=0.5, seed=0):
    """A dithered shaft of light from (x0, y0) widening to x1a..x1b at y1."""
    t = np.clip((Y - y0) / max(1, (y1 - y0)), 0, 1)
    xa = x0 + (x1a - x0) * t
    xb = x0 + (x1b - x0) * t
    inside = (X >= xa) & (X <= xb) & (Y >= y0) & (Y < y1)
    edge = np.minimum(X - xa, xb - X) / np.maximum(1, (xb - xa) / 2)
    a = strength * smooth(edge * 2) * (1 - t * 0.6) * (0.75 + 0.5 * vnoise((8, 64), seed, 2))
    s.shade(inside, (col, a))
    return inside


# =====================================================================
# Gull Cave: the sea cave, its mouth full of daylight
# =====================================================================
def cave():
    s = Scene('cave')
    s.sky = [(0, '#0c2024'), (60, '#10303a'), (110, '#081c22'),
             (111, '#2a6a70'), (150, '#1a4a52'), (223, '#0e2a30')]     # pools below
    FL = 112
    fl_top = FL + 3 * wave(X, 31) + 2 * wave(X * 4 % W, 32)
    # the mouth: daylight sea and sky through a ragged arch (back right)
    ox, oy = 168, 76
    hole = (ell_d(ox, oy, 28, 38) + (vnoise(6, 1) - 0.5) * 0.35 < 1) & (Y < FL - 6)
    t = np.clip((Y - (oy - 40)) / 50, 0, 1)
    s.put(hole & (Y < oy + 8), ramp(t, ['#78b8e8', '#a8d8f0', '#e8f8ff']), dith=0.7, hint=0)
    sea = hole & (Y >= oy + 8)
    s.put(sea, ramp((Y - oy - 8) / 30, ['#4a9ac0', '#2a6a98']), dith=0.5, hint=0)
    s.put(sea & ((Y - oy) % 3 == 0) & (hash01(X.astype(int) // 3 + Y.astype(int) * 50, 4) > 0.6), '#c8ecf8', hint=0)
    # one rock stack out at sea, seen through the mouth
    s.put(hole & (ell_d(150, oy + 10, 5, 12) < 1) & (Y < oy + 10), '#4a7088', hint=0)
    # walls and ceiling, one mass around the mouth, lit from the mouth
    wall = (Y < fl_top + 4) & ~hole
    l = relief(wall, 2, 32, 6, 0.8, (0.8, -0.3))
    near = np.clip(1 - np.hypot(wrapdx(X, ox) * 0.8, (Y - oy)) / 110, 0, 1)
    t = np.clip(l * 0.55 + near * 0.55 - 0.1, 0, 1)
    s.put(wall, ramp(t, ['#040e10', '#0a2026', '#143238', '#22484e', '#3a6a6a', '#78a8a0']), dith=0.5, hint=1)
    s.put(wall & (np.abs(vnoise((16, 40), 9, 3) - 0.5) < 0.01), '#040e10', hint=1)
    rim = hole & ~(np.roll(hole, 1, 1) & np.roll(hole, -1, 1) & np.roll(hole, 1, 0) & np.roll(hole, -1, 0))
    s.put(np.roll(rim, 0, 1) & ~hole | (rim & False), '#a8d0c8', hint=1)
    st = stalactites(s, lambda x: 4 + 8 * ridge(np.asarray(x, float), 4), 30, 5, None, maxlen=34)
    l2 = relief(st, 6, 8, 2, 0.3, (0.6, -0.4))
    s.put(st & ~hole, ramp(np.clip(l2 * 0.8 + near * 0.3, 0, 1), ['#020a0c', '#0e2428', '#1c3c42', '#3a6262']), hint=1)
    r = np.random.default_rng(3)
    for _ in range(50):
        x, y = r.uniform(0, W), r.uniform(20, FL - 4)
        if not wall[int(y), int(x) % W]:
            continue
        s.put(ell_d(x, y, 1, 1) < 1, '#7af0d0', hint=1)
        s.put(ell_d(x, y, 2.5, 2.5) < 1, ('#3aa090'), hint=1) if r.random() < 0.0 else None
    drip = (np.abs(wrapdx(X, 92)) < 0.6) & (Y > 40) & (Y < 43)
    s.put(drip, '#9ae0e8', hint=1)
    s.band(0, FL, depth=2)
    # floor: wet rock shelves, tide pools mirroring the mouth light
    fl = Y >= fl_top
    p = persp(Y, FL)
    sh = (vnoise((64, 10), 7, 4) - 0.5) * 0.7
    base = ramp(np.clip(0.5 - p * 0.3 + sh, 0, 1), ['#06161a', '#0e262c', '#183a40', '#285458', '#4a7a78'])
    s.put(fl, base, dith=0.7, hint=2)
    v = vnoise((64, 10), 8, 3)
    lip = fl & (np.abs(v - 0.5) < 0.006 + p * 0.008)
    s.put(lip, '#6a9a90', hint=2)
    s.put(fl & np.roll(lip, 1, 0) & ~lip, '#04100e', hint=2)
    s.put(fl & (Y < fl_top + 1.5), '#5a8a84', hint=2)
    sw = 14 + (Y - FL) * 1.1
    spill = fl & (np.abs(wrapdx(X, ox)) < sw)
    s.shade(spill, ('#a8d8d0', 0.32 * (1 - p) * smooth(1 - np.abs(wrapdx(X, ox)) / sw) * 1.6))
    for (cx, cy, rx) in ((60, 134, 30), (232, 152, 20)):
        sc = 0.5 + persp(cy, FL)
        dd = ell_d(cx, cy, rx, rx * 0.2 * sc) + (vnoise(8, cx) - 0.5) * 0.25
        s.put((dd < 1.15) & (dd >= 1), '#04100e', hint=2)
        s.clear(dd < 1)
        s.put((dd < 0.9) & (np.abs(Y - cy) < 0.6) & (hash01(X.astype(int) // 2, cx) > 0.7), '#6ac8c8', hint=2)
    s.floor = FL
    stage_light(s, 0.24, '#a8d8d0')
    return s


SCENES['cave'] = cave


# =====================================================================
# The Hermit King's den: a drowned grotto full of hoarded wreckage
# =====================================================================
def den():
    s = Scene('den')
    s.sky = [(0, '#0a0e14'), (90, '#141c26'), (118, '#0a0e14'),
             (119, '#3a5a6a'), (223, '#14222c')]
    FL = 118
    fl_top = FL + 3 * wave(X, 41)
    # a shaft of daylight from a hole in the roof onto the hoard
    hx = 92
    wall = Y < fl_top + 4
    l = relief(wall, 12, 32, 6, 0.9, (-0.2, -1))
    nearlight = np.clip(1 - np.hypot(wrapdx(X, hx) * 0.7, (Y - 70) * 1.2) / 120, 0, 1)
    t = np.clip(l * 0.5 + nearlight * 0.6 - 0.1, 0, 1)
    s.put(wall, ramp(t, ['#06080c', '#10161e', '#1c2632', '#2c3a46', '#4a5a60', '#7a8a84']), dith=0.2, hint=1)          # little dither: big rock reads as a stipple
    s.put(wall & (np.abs(vnoise((20, 48), 13, 3) - 0.5) < 0.01), '#06080c', hint=1)
    # the roof hole
    roof = (ell_d(hx, 2, 16, 6) + (vnoise(4, 14) - .5) * .4) < 1
    s.put(roof, '#e8f0e0', hint=0)
    s.put(roof & (Y > 3), '#b8d0b0', hint=0)
    st = stalactites(s, lambda x: 2 + 6 * ridge(np.asarray(x, float), 15), 28, 16, None, maxlen=30)
    st &= ~roof
    l2 = relief(st, 17, 8, 2, 0.3, (-0.2, -1))
    s.put(st, ramp(np.clip(l2 * 0.7 + nearlight * 0.3, 0, 1), ['#04060a', '#121a22', '#24303a', '#44525a']), hint=1)
    s.band(0, FL, depth=2)
    # the hoard: a heap of shells, coins, a cracked figurehead, an anchor, lamps
    heap_top = FL - 26 * np.clip(1 - (wrapdx(X, hx) / 70) ** 2, 0, 1) ** 0.8 - 4 * vnoise((16, 4), 18)[0]
    heap_bot = FL + 12 - 8 * (wrapdx(X, hx) / 70) ** 2 + 2 * wave(X * 5 % W, 27)
    heap = (Y >= heap_top) & (Y < heap_bot) & (np.abs(wrapdx(X, hx)) < 70)
    hl = relief(heap, 19, 6, 4, 1.0, (0.0, -1))
    lit = np.clip(1 - np.abs(wrapdx(X, hx)) / 40, 0, 1)
    t = np.clip(hl * 0.6 + lit * 0.5 - 0.1, 0, 1)
    s.put(heap, ramp(t, ['#2a1c14', '#5a3a20', '#8a6030', '#c09040', '#f0d070', '#fff8c0']), dith=0.6, hint=2)
    r = np.random.default_rng(20)
    for _ in range(140):
        x = hx + r.normal(0, 26)
        y = r.uniform(FL - 24, FL + 12)
        if not heap[int(np.clip(y, 0, H - 1)), int(x) % W]:
            continue
        k = r.integers(4)
        if k == 0:
            s.put(ell_d(x, y, 1.5, 1) < 1, '#fff0a0', hint=2)            # coin glint
        elif k == 1:
            s.put(ell_d(x, y, 2.5, 1.6) < 1, '#f0d8d0', hint=2)          # shell
            s.put((ell_d(x, y, 2.5, 1.6) < 1) & (Y > y), '#b88878', hint=2)
        elif k == 2:
            s.put(ell_d(x, y, 1.2, 1.2) < 1, '#7ad8e8', hint=2)          # sea glass
        else:
            s.put(line_mask([(x - 3, y), (x + 3, y - 1)], 1), '#3a2010', hint=2)
    # anchor half buried, left of the heap
    ax, ay = hx - 44, FL - 6
    anc = line_mask([(ax, ay - 26), (ax + 2, ay)], 3) | line_mask([(ax - 10, ay - 6), (ax - 6, ay), (ax + 2, ay + 2), (ax + 10, ay - 2), (ax + 13, ay - 8)], 3) | \
        line_mask([(ax - 7, ay - 20), (ax + 8, ay - 21)], 3) | ((ell_d(ax, ay - 29, 3.5, 3.5) < 1) & (ell_d(ax, ay - 29, 1.6, 1.6) > 1))
    s.put(anc, '#4a4a52', hint=2)
    s.put(anc & np.roll(~anc, 1, 1), '#8a8a90', hint=2)
    # a ship's lantern on a spar, glowing amber
    lx, ly = hx + 50, FL - 20
    s.put(line_mask([(lx - 24, FL + 4), (lx + 6, ly - 8)], 2), '#4a3020', hint=2)
    lan = (np.abs(wrapdx(X, lx)) < 3) & (Y >= ly) & (Y < ly + 7)
    s.put(lan, '#ffd060', hint=2)
    s.put(lan & ((X.astype(int) - lx) % 3 == 0), '#8a5a20', hint=2)
    s.shade(ell_d(lx, ly + 3, 18, 14) < 1, ('#ffb050', 0.18))
    # the light shaft (over everything behind the battlers)
    light_cone(s, hx, 4, hx - 28, hx + 40, FL + 20, '#f0f0d0', 0.42, seed=21)
    motes = (hash01(X.astype(int) * 7 + Y.astype(int) * 131, 22) > 0.985) & \
        (np.abs(wrapdx(X, hx + (Y - 4) * 0.15)) < 10 + Y * 0.2) & (Y < FL)
    s.put(motes, '#fff8d8', hint=0)
    # floor: dark wet stone, with a shallow pool reflecting the shaft
    fl = (Y >= fl_top) & ~heap
    hshadow = fl & (Y < heap_bot + 5) & (np.abs(wrapdx(X, hx)) < 76)
    p = persp(Y, FL)
    base = ramp(np.clip(0.5 - p * 0.3 + (vnoise((48, 8), 23, 4) - 0.5) * 0.6, 0, 1),
                ['#06080c', '#121820', '#202a34', '#34424a', '#566468'])
    s.put(fl, base, dith=0.7, hint=2)
    s.shade(hshadow, 0.55)
    s.put(fl & (np.abs(vnoise((64, 10), 24, 3) - 0.5) < 0.006 + p * 0.008), '#5a6a6a', hint=2)
    sw = 20 + (Y - FL) * 0.9
    s.shade(fl & (np.abs(wrapdx(X, hx + 6)) < sw), ('#d8d8b8', 0.3 * (1 - p) * smooth(1 - np.abs(wrapdx(X, hx + 6)) / sw)))
    for (cx, cy, rx) in ((150, 128, 26), (12, 150, 22)):
        sc = 0.5 + persp(cy, FL)
        dd = ell_d(cx, cy, rx, rx * 0.2 * sc) + (vnoise(8, cx) - 0.5) * 0.25
        s.put((dd < 1.15) & (dd >= 1), '#04060a', hint=2)
        s.clear(dd < 1)
        s.put((dd < 0.9) & (np.abs(Y - cy) < 0.6) & (hash01(X.astype(int) // 2, cx) > 0.7), '#a8c8c8', hint=2)
    # scattered bones and shells toward us
    for _ in range(7):
        x, y = r.uniform(0, W), r.uniform(FL + 16, STAGE - 4)
        if heap[int(y), int(x) % W]:
            continue
        sc = 0.6 + persp(y, FL)
        a = r.uniform(-0.6, 0.6)
        bone = line_mask([(x - 5 * sc, y - a * 5 * sc), (x + 5 * sc, y + a * 5 * sc)], 2)
        s.put(bone, '#c8c0a8', hint=2)
        s.put((ell_d(x - 5 * sc, y - a * 5 * sc, 1.6, 1.6) < 1) | (ell_d(x + 5 * sc, y + a * 5 * sc, 1.6, 1.6) < 1), '#e0d8c0', hint=2)
    s.floor = FL
    stage_light(s, 0.28, '#c8d0c0')
    s.calm_k = 0.5
    return s


SCENES['den'] = den


def planks_v(x, w, seed):
    """Plank index and in-plank position for vertical boards of width w."""
    i = np.floor(x / w)
    return i, (x / w - i)


# =====================================================================
# The Halvard's hold: a listing hull, light through a breach, bilge water
# =====================================================================
def hold():
    s = Scene('hold')
    s.sky = [(0, '#0a0806'), (100, '#14100c'), (116, '#0c0a08'),
             (117, '#2a3a2a'), (140, '#1a2418'), (223, '#0c120c')]   # bilge water
    FL = 116
    tilt = 0.08                                    # the ship lists to port
    # hull planking: horizontal strakes curving up at the turn of the bilge
    yy = Y + (X - 128) * tilt
    strake = (yy + 0.0006 * (X - 128) ** 2) / 9
    si = np.floor(strake)
    sf = strake - si
    tone = hash01(si.astype(int), 31) * 0.25 + vnoise((32, 4), 32, 3) * 0.3
    wall = Y < FL + 4
    base = ramp(np.clip(0.25 + tone - (Y / FL) * 0.15, 0, 1), ['#140c06', '#2a1a0e', '#442a16', '#62401e', '#8a5e2c'])
    s.put(wall, base, dith=0.5, hint=1)
    s.put(wall & (sf < 0.12), '#0c0804', hint=1)
    s.put(wall & (sf > 0.12) & (sf < 0.2), '#7a5228', hint=1)
    # treenails and tar seams
    s.put(wall & (np.abs(sf - 0.55) < 0.06) & ((X.astype(int) + si.astype(int) * 13) % 37 == 0), '#c08a48', hint=1)
    # frames (ribs): heavy curved timbers every 48 px, lit on the left edge
    ribs = np.zeros((H, W), bool)
    rib_l = np.zeros((H, W), bool)
    for k in range(6):
        x0 = k * 48 + 20
        cx = x0 + (Y - 60) * tilt * -1 + 0.004 * (Y - 70) ** 2 * (1 if k % 2 else 1)
        d = wrapdx(X, 0) - cx
        d = (d + W / 2) % W - W / 2
        m = (np.abs(d) < 6) & wall
        ribs |= m
        rib_l |= m & (d < -3)
    l = relief(ribs, 33, 8, 2, 0.4, (-1, -0.3))
    s.put(ribs, ramp(np.clip(l * 0.8 + 0.1, 0, 1), ['#1a0e06', '#3a2410', '#5a3a1a', '#8a5e2c', '#b88848']), dith=0.4, hint=1)
    s.put(rib_l, '#a87838', hint=1)
    # deck beams overhead with knees
    for y0 in (6,):
        beam = (Y >= y0 + (X - 128) * tilt) & (Y < y0 + 12 + (X - 128) * tilt)
        s.put(beam, ramp(np.clip((Y - y0 - (X - 128) * tilt) / 12, 0, 1), ['#c09050', '#7a5228', '#3a2410', '#1a0e06']), dith=0.4, hint=1)
    s.put(Y < 6 + (X - 128) * tilt, '#080604', hint=1)
    # the breach: ragged hole in the hull, grey daylight, splintered edge
    bx, by = 196, 44
    br = (ell_d(bx, by, 18, 13) + (vnoise(4, 34) - 0.5) * 0.6) < 1
    s.put(br, ramp((Y - by + 13) / 26, ['#c8d0d0', '#8a9aa0', '#5a6a70']), dith=0.6, hint=0)
    spl = (ell_d(bx, by, 22, 16) + (vnoise(3, 35) - 0.5) * 0.9 < 1) & ~br & (vnoise(3, 36) > 0.45)
    s.put(spl, '#d8a868', hint=1)
    # light shaft from the breach down across the hold
    cone = light_cone(s, bx, by, bx - 110, bx - 40, FL + 30, '#e0e4d0', 0.38, seed=37)
    motes = (hash01(X.astype(int) * 7 + Y.astype(int) * 131, 38) > 0.98) & cone & (Y < FL)
    s.put(motes, '#fff8e0', hint=0)
    # hanging lantern on the beam, left
    lx, ly = 54, 30
    s.put(line_mask([(lx, 12), (lx, ly)], 1), '#2a1a0e', hint=1)
    lan = (np.abs(wrapdx(X, lx)) < 3.5) & (Y >= ly) & (Y < ly + 9)
    s.put(lan, '#ffc850', hint=1)
    s.put(lan & ((X.astype(int) - lx) % 3 == 1), '#7a4a18', hint=1)
    s.put((np.abs(wrapdx(X, lx)) < 4.5) & (Y >= ly - 2) & (Y < ly), '#3a2410', hint=1)
    s.shade(wall & (ell_d(lx, ly + 4, 34, 26) < 1), ('#ffb048', 0.22 * smooth(1 - ell_d(lx, ly + 4, 34, 26))))
    # cargo: crates and barrels stacked against the hull, back left and right
    def crate(x0, y0, w, h, seed):
        m = (X >= x0) & (X < x0 + w) & (Y >= y0) & (Y < y0 + h)
        tex = vnoise((8, 32), seed, 2)
        s.put(m, ramp(np.clip(0.4 + (tex - 0.5) * 0.4 + (X - x0) / w * 0.2, 0, 1),
                      ['#3a2412', '#6a4422', '#9a6a34', '#c89850']), dith=0.3, hint=2)
        s.put(m & ((np.abs(X - x0) < 1.5) | (np.abs(X - x0 - w + 1) < 1.5) | (np.abs(Y - y0) < 1.5) |
                   (np.abs(Y - y0 - h + 1) < 1.5)), '#2a180a', hint=2)
        s.put(m & (np.abs((X - x0) / w - (Y - y0) / h) < 0.04), '#2a180a', hint=2)
        s.put(m & (np.abs(Y - y0) < 0.6) & (X > x0 + 1), '#d8a860', hint=2)
    crate(8, FL - 34, 30, 26, 41)
    crate(36, FL - 22, 24, 22, 42)
    crate(14, FL - 54, 22, 20, 43)
    def barrel(cx, yb, rw, h, seed):
        u = wrapdx(X, cx) / rw
        m = (np.abs(u) < 1 - 0.15 * ((Y - (yb - h / 2)) / (h / 2)) ** 2) & (Y >= yb - h) & (Y < yb)
        t = np.clip(0.75 - np.abs(u + 0.35) * 0.7, 0, 1)
        s.put(m, ramp(t, ['#2a1a0c', '#5a3818', '#8a5a28', '#b88040']), dith=0.4, hint=2)
        for hy in (yb - h + 3, yb - h * 0.35, yb - 3):
            s.put(m & (np.abs(Y - hy) < 1), '#3a3a40', hint=2)
    barrel(226, FL - 2, 11, 26, 44)
    barrel(246, FL - 6, 10, 22, 45)
    barrel(210, FL - 4, 9, 20, 46)
    s.band(0, FL, depth=2)
    # deck: planks along the ship (across the screen), butt joints staggered,
    # the back part flooded with bilge water (transparent, wobbling)
    p = persp(Y, FL)
    z = 1 / (0.08 + p)                     # depth: plank rows bunch up toward the back
    row = np.floor(z * 2.2)
    rf = z * 2.2 - row
    deck = Y >= FL
    pl = ramp(np.clip(0.35 + hash01(row.astype(int), 47) * 0.25 + p * 0.25 + (vnoise((32, 4), 48, 3) - 0.5) * 0.3, 0, 1),
              ['#1a1008', '#3a2412', '#5a3a1c', '#7a5228', '#a07038'])
    s.put(deck, pl, dith=0.6, hint=2)
    s.put(deck & (row != np.roll(row, 1, 0)), '#100a04', hint=2)
    prow = np.clip(1 / ((row + 0.5) / 2.2) - 0.08, 0, 1)
    joint = ((X + hash01(row.astype(int), 49) * 256) % (40 + 80 * prow)) < 1.2
    s.put(deck & joint, '#140c06', hint=2)
    water = deck & (Y < FL + 14 + 3 * wave(X, 50))
    src = np.clip(2 * FL - Y.astype(int) - 1, 0, H - 1)
    refl = mix(s.rgb[src, X.astype(int)], hexc('#1a2a1c'), 0.55)
    s.put(water, refl, dith=0.4, hint=1)
    s.clear(water & ((hash01(X.astype(int) // 4 + Y.astype(int) * 64, 52) > 0.55) | (Y > FL + 9)))
    s.put(water & (np.abs(Y - FL - 4) < 0.6) & (hash01(X.astype(int) // 3, 51) > 0.7), '#8aa088', hint=2)
    s.put(deck & ~water & np.roll(water, 1, 0), '#a0b098', hint=2)
    # light from the breach on the deck
    sw = 30 + p * 20
    cxl = bx - 70 - p * 30
    s.shade(deck & ~water & (np.abs(wrapdx(X, cxl)) < sw), ('#e0d8b0', 0.3 * smooth(1 - np.abs(wrapdx(X, cxl)) / sw)))
    # coiled rope and a loose cannonball up front
    rc = (ell_d(36, 206, 22, 8) < 1) & (ell_d(36, 206, 8, 3) > 1)
    s.put(rc, '#a88850', hint=2)
    s.put(rc & (np.sin(np.hypot(wrapdx(X, 36) / 2.6, (Y - 206)) * 2.4) > 0.3), '#6a5028', hint=2)
    cb = ell_d(226, 206, 6, 6) < 1
    s.put(cb, ramp(np.clip(1 - ell_d(222, 202, 7, 7), 0, 1), ['#18181c', '#3a3a44', '#7a7a88']), hint=2)
    s.floor = FL
    stage_light(s, 0.22, '#e0d8b0')
    return s


SCENES['hold'] = hold


def rubble(s, mask, y0, y1, n, seed, cols, mortar, hint=None, dith=0.5, light=0.0):
    """Rough-coursed rubble stone: a periodic Voronoi of flattish stones, each
    with its own tone, lit on its upper edge."""
    d1, d2, ids = voronoi_strip(y0, y1, n, seed, jitter=1.0, rows=int((y1 - y0) / (W / n) * 1.6))
    m = mask & np.isfinite(d1)
    gap = (d2 - d1) < 1.0
    tone = hash01(ids, seed) * 0.4 + vnoise(8, seed, 2) * 0.25 + light
    s.put(m, ramp(np.clip(tone, 0, 1), cols), dith=dith, hint=hint)
    s.put(m & gap, mortar, hint=hint)
    top = m & ~gap & np.roll(gap, 1, 0)
    s.shade(top, (cols[-1], 0.4))
    bot = m & ~gap & np.roll(gap, -1, 0)
    s.shade(bot, 0.7)


def pointed_arch(cx, spring, top, half):
    """Mask of a pointed (two-centred) arch opening: half width, springing line
    y=spring, apex y=top, straight jambs below the springing line."""
    r = ((spring - top) ** 2 + half ** 2) / (2 * half)       # radius of each arc
    dx = np.abs(wrapdx(X, cx))
    inside_arc = (np.hypot(r - half + dx, Y - spring) <= r) & (Y <= spring) & (Y >= top)
    jamb = (dx <= half) & (Y > spring)
    return inside_arc | jamb


def flagstones(s, y0, cols, seed, hint=2, mortar='#1a1612', hz=None, dith=0.6, scale=1.0):
    """Irregular worn flagstones in perspective (no grid): Voronoi strips."""
    hz = y0 if hz is None else hz
    strips = [(y0, y0 + 14, int(22 / scale), seed), (y0 + 12, y0 + 34, int(14 / scale), seed + 1),
              (y0 + 32, y0 + 66, int(9 / scale), seed + 2), (y0 + 64, H, max(4, int(6 / scale)), seed + 3)]
    for (a, b, n, sd) in strips:
        if a >= H:
            continue
        b = min(b, H)
        d1, d2, ids = voronoi_strip(a, b, n, sd)
        m = np.isfinite(d1) & (Y >= max(a, y0))
        # don't overwrite the previous strip except where this one is wider
        stone = m & ((d2 - d1) >= 0.7 + (a - hz) / 90)
        tone = hash01(ids, sd) * 0.35 + vnoise(16, sd, 3) * 0.3 + persp(Y, hz) * 0.25
        s.put(m, ramp(np.clip(tone, 0, 1), cols), dith=dith, hint=hint)
        s.put(m & ~stone, mortar, hint=hint)
        lip = stone & ~np.roll(stone, 1, 0)
        s.shade(lip, (cols[-1], 0.35))


# =====================================================================
# St. Ambrel's abbey: the cloister walk, arches onto the garth
# =====================================================================
def abbey():
    s = Scene('abbey')
    FL = 116
    s.sky = [(0, '#7088a0'), (40, '#9ab0c0'), (70, '#c8d4d8'), (FL, '#c8d4d8'),
             (FL + 1, '#c8d4d8'), (223, '#c8d4d8')]
    # through the arcade: the garth (grass, a well, the far range of the cloister)
    far_roof = 58 + 2 * wave(X, 61)
    farwall = (Y >= far_roof) & (Y < 96)
    s.put(farwall, ramp((Y - 58) / 38, ['#a89a88', '#8a7e70', '#6a6058']), dith=0.6, hint=0)
    s.put((Y >= far_roof - 6) & (Y < far_roof), ramp((X % 8) / 8, ['#5a5a66', '#7a7a88']), hint=0)  # slate roof
    for k in range(8):                                # far arcade openings
        s.put(pointed_arch(k * 32 + 16, 84, 72, 7) & (Y < 96), '#3a3430', hint=0)
    s.put(farwall & (Y > 93), '#5a524a', hint=0)
    lawn = (Y >= 96) & (Y < FL)
    s.put(lawn, ramp(np.clip((Y - 96) / 20 + (vnoise((32, 4), 62, 3) - 0.5) * 0.3, 0, 1),
                     ['#6a8a50', '#5a7a44', '#4a6a3a']), dith=0.7, hint=0)
    wx = 140
    well = (np.abs(wrapdx(X, wx)) < 12) & (Y >= 96) & (Y < 108)
    s.put(well, ramp((wrapdx(X, wx) + 12) / 24, ['#d8ccb8', '#a89c88', '#7a7062']), hint=0)
    s.put(well & (Y < 98), '#e8dcc8', hint=0)
    s.put(line_mask([(wx - 10, 96), (wx - 10, 82), (wx + 10, 82), (wx + 10, 96)], 1), '#3a3028', hint=0)
    s.put(line_mask([(wx - 12, 82), (wx, 76), (wx + 12, 82)], 2), '#6a5a4a', hint=0)
    # the near arcade: a wall of pale ashlar pierced by pointed arches
    wall = Y < FL
    openings = np.zeros((H, W), bool)
    for k in range(4):
        openings |= pointed_arch(k * 64 + 32, 52, 22, 22)
    openings &= Y < FL - 6
    course = np.floor(Y / 8)
    jo = ((X + course * 13) % 24) < 1
    stone = wall & ~openings
    tone = 0.45 + hash01((course * 97 + np.floor((X + course * 13) / 24)).astype(int), 63) * 0.2 + \
        (vnoise(16, 64, 3) - 0.5) * 0.3
    s.put(stone, ramp(np.clip(tone, 0, 1), ['#3a3430', '#6a6058', '#9a8e7e', '#c8bca8', '#e8e0cc']), dith=0.5, hint=1)
    s.put(stone & ((Y % 8 == 0) | jo), '#4a4038', hint=1)
    # columns between the arches, with capitals and bases, and the arch mouldings
    for k in range(4):
        cx = k * 64
        col = (np.abs(wrapdx(X, cx)) < 5) & (Y >= 50) & (Y < FL - 6)
        sh = np.clip((wrapdx(X, cx) + 5) / 10, 0, 1)
        s.put(col, ramp(1 - sh, ['#4a4038', '#8a7e6e', '#d8ccb6', '#f4ecd8']), hint=1)
        cap = (np.abs(wrapdx(X, cx)) < 8 - (Y - 46) * 0.6) & (Y >= 46) & (Y < 52)
        s.put(cap, '#c8bca8', hint=1)
        s.put(cap & (Y > 50), '#6a6058', hint=1)
        base = (np.abs(wrapdx(X, cx)) < 8) & (Y >= FL - 8) & (Y < FL - 2)
        s.put(base, '#b0a490', hint=1)
    edge = pointed_arch(0, 0, 0, 1) & False
    for k in range(4):
        o = pointed_arch(k * 64 + 32, 52, 22, 22)
        ring = pointed_arch(k * 64 + 32, 52, 18, 26) & ~o & (Y < 54)
        s.put(ring, ramp(np.clip(0.6 - (Y - 18) / 60, 0, 1), ['#6a6058', '#b0a490', '#e8e0cc']), hint=1)
        s.put(ring & ~pointed_arch(k * 64 + 32, 52, 20, 24), '#3a3430', hint=1)
    # a low sill under the openings
    sill = (Y >= FL - 8) & (Y < FL) & ~(np.abs(((X + 32) % 64) - 32) < 0) 
    s.put(sill & ~((X % 64 > 56) | (X % 64 < 8)), ramp((Y - FL + 8) / 8, ['#e0d4c0', '#a89c88', '#5a5048']), hint=1)
    s.put(openings & (Y < far_roof - 6), np.zeros((H, W, 3)), hint=None) if False else None
    s.clear(openings & (Y < far_roof - 6))          # sky through the arches
    # an ivy tendril over one column
    # weathering: vault shadow above, damp and moss below, streaks under the arches
    s.shade(stone, np.clip(0.55 + Y / 40, 0.55, 1.0))
    streak = stone & (vnoise((8, 64), 65, 2) > 0.62) & (Y > 54)
    s.shade(streak, ('#5a5a3a', 0.3))
    moss = stone & (Y > FL - 22 + 8 * vnoise((16, 4), 66, 2))
    s.shade(moss, ('#4a5a30', 0.35))
    s.band(0, FL, depth=0)
    # floor: worn flagstones; arch-shaped patches of daylight thrown in on them
    flagstones(s, FL, ['#3a342e', '#5a5248', '#7a7064', '#9a8e7e', '#c0b4a0'], 67, mortar='#3a322a')
    for k in range(4):
        cx = k * 64 + 32
        # the opening projected onto the floor: skewed toward us and to the left
        u = (Y - FL) / (STAGE - FL)
        sx = cx - 18 - u * 40
        hw = 18 + u * 14
        patch = (Y > FL + 6) & (Y < FL + 60) & (np.abs(wrapdx(X, sx)) < hw * np.clip((Y - FL - 6) / 16, 0, 1) ** 0.5)
        s.shade(patch, ('#fff4d8', 0.28))
    s.floor = FL
    return s


SCENES['abbey'] = abbey


# =====================================================================
# The belfry: the bell frame, louvres full of storm light
# =====================================================================
def belfry():
    s = Scene('belfry')
    FL = 120
    # colour 0 only shows through the louvres: a dark night storm, so they read dark
    s.sky = [(0, '#141a22'), (40, '#1e2630'), (84, '#2a323c'), (FL, '#1a1e24'), (223, '#1a1e24')]
    wall = Y < FL
    # stone tower wall behind, cold grey, with tall louvred openings
    rubble(s, wall, 0, FL + 4, 14, 71, ['#1a1c20', '#2e3238', '#464c54', '#626a72'], '#121418', hint=1, light=0.1)
    louv = np.zeros((H, W), bool)
    for k in range(2):
        cx = k * 128 + 64
        louv |= pointed_arch(cx, 34, 10, 20) & (Y < 84)
    slat = louv & ((Y - 30) % 7 < 3) & (Y > 30)
    s.clear(louv)
    s.put(slat, ramp(((Y - 30) % 7) / 3, ['#3a2a1a', '#6a4a2a', '#2a1a0e']), hint=2)    # oak: in the frame's palette
    # rain beyond the louvres (opaque streaks on the sky)
    rain = louv & ~slat & ((X.astype(int) * 3 + Y.astype(int)) % 11 == 0) & (hash01(X.astype(int), 72) > 0.5)
    s.put(rain, '#c0c8d0', hint=1)
    rimm = pointed_arch(64, 34, 6, 24) | pointed_arch(192, 34, 6, 24)
    s.put(rimm & ~louv & (Y < 86), ramp(np.clip(1 - (Y - 6) / 80, 0, 1), ['#2a2e34', '#5a626a', '#8a929a']), hint=1)
    s.put(wall & (Y >= 84) & (Y < 88) & (np.abs(wrapdx(X, 64) % 128) < 26) | (wall & (Y >= 84) & (Y < 88) & (np.abs(wrapdx(X, 192)) < 26)), '#7a828a', hint=1)
    # storm light from the louvres onto the wall below
    for cx in (64, 192):
        s.shade(wall & ~louv & (Y > 84) & (np.abs(wrapdx(X, cx)) < 22 + (Y - 84) * 0.4),
                ('#a8b4c0', 0.16))
    # the bell frame: oak posts, a heavy head beam, raking braces
    oak = ['#1a0e06', '#3a2410', '#5e3c1c', '#8a5c2c', '#b07c40']
    frame = np.zeros((H, W), bool)
    for x0 in (0, 128):
        frame |= (np.abs(wrapdx(X, x0)) < 6) & wall
    frame |= (Y >= 4) & (Y < 14)
    frame |= (Y >= 92) & (Y < 100)
    for x0 in (0, 128):
        frame |= line_mask([(x0 + 6, 60), (x0 + 40, 14)], 5) | line_mask([(x0 - 6, 60), (x0 - 40, 14)], 5)
        frame |= line_mask([(x0 + 6, 92), (x0 + 30, 64)], 4) | line_mask([(x0 - 6, 92), (x0 - 30, 64)], 4)
    l = relief(frame, 73, 6, 2, 0.5, (-0.6, -0.8))
    s.put(frame, ramp(np.clip(l * 0.9 + 0.05, 0, 1), oak), dith=0.4, hint=2)
    gr = frame & (np.abs(vnoise((4, 24), 74, 2) - 0.5) < 0.04)
    s.shade(gr, 0.7)
    s.put(frame & ~np.roll(frame, 1, 0) & (Y > 3), '#c89050', hint=2)
    # the bells: bronze, verdigris, hung from the head beam on headstocks
    def bell(cx, top, h, w, seed):
        t = (Y - top) / h
        hw = w * (0.32 + 0.68 * np.clip(t, 0, 1) ** 1.8) + (t > 0.92) * w * 0.12
        m = (np.abs(wrapdx(X, cx)) < hw) & (Y >= top) & (Y < top + h)
        lx = (wrapdx(X, cx) / np.maximum(hw, 1) + 1) / 2
        sh = np.clip(1 - np.abs(lx - 0.3) * 1.6, 0, 1)
        s.put(m, ramp(sh, ['#1a120a', '#4a3014', '#8a5a24', '#c89040', '#f8d888']), dith=0.5, hint=0)
        vg = m & (vnoise((4, 12), seed, 2) > 0.7) & (t > 0.3)
        s.put(vg, mix(hexc('#3a7a68'), hexc('#6ab098'), sh), hint=0)
        s.put(m & (np.abs(t - 0.86) < 0.02), '#f8e0a0', hint=0)
        stock = (np.abs(wrapdx(X, cx)) < w * 0.5) & (Y >= top - 6) & (Y < top)
        s.put(stock, '#3a2410', hint=0)
        s.put(line_mask([(cx + 4, top + h), (cx + 6, FL + 8)], 1), '#d8c090', hint=0)
    bell(64, 20, 50, 26, 75)
    bell(192, 22, 34, 16, 76)
    bell(150, 36, 24, 11, 77)
    s.band(0, FL, depth=1)
    # boarded floor in perspective, rope coils, a fallen clapper
    p = persp(Y, FL)
    z = 1 / (0.1 + p)
    row = np.floor(z * 1.8)
    fl = Y >= FL
    s.put(fl, ramp(np.clip(0.3 + hash01(row.astype(int), 78) * 0.25 + p * 0.3 + (vnoise((32, 3), 79, 3) - 0.5) * 0.3, 0, 1), oak),
          dith=0.6, hint=2)
    s.put(fl & (row != np.roll(row, 1, 0)), '#120a04', hint=2)
    prow = np.clip(1 / ((row + 0.5) / 1.8) - 0.1, 0, 1)
    s.put(fl & (((X + hash01(row.astype(int), 80) * 256) % (48 + 80 * prow)) < 1.2), '#120a04', hint=2)
    rc = (ell_d(14, 152, 16, 5) < 1) & (ell_d(14, 152, 6, 2) > 1)
    s.put(rc, '#c8b080', hint=2)
    s.put(rc & (np.sin(np.hypot(wrapdx(X, 14) / 2.9, (Y - 152)) * 2.4) > 0.3), '#7a6438', hint=2)
    s.floor = FL
    stage_light(s, 0.18, '#c8d0d8')
    return s


SCENES['belfry'] = belfry


def vignette(s, k=0.35, cx=128, cy=96, rx=180, ry=140):
    d = np.clip(np.hypot((X - cx) / rx, (Y - cy) / ry), 0, 1.5)
    s.shade(np.ones((H, W), bool), 1 - k * smooth(d - 0.3))


def candle(s, x, y, hint=2, halo=('#ffb860', 0.3), r=26):
    """A candle stub: wax, flame, warm halo (on what is already painted)."""
    s.shade(ell_d(x, y - 4, r, r * 0.8) < 1, (halo[0], halo[1] * smooth(1 - ell_d(x, y - 4, r, r * 0.8))))
    s.put((np.abs(wrapdx(X, x)) < 1.5) & (Y >= y) & (Y < y + 6), '#e8dcc0', hint=hint)
    s.put((np.abs(wrapdx(X, x)) < 1.5) & (Y >= y) & (Y < y + 6) & (wrapdx(X, x) > 0.5), '#a89878', hint=hint)
    s.put(ell_d(x, y - 2, 1.2, 2.5) < 1, '#fff0a0', hint=hint)
    s.put(ell_d(x, y - 1, 0.8, 1.2) < 1, '#ffffff', hint=hint)


# =====================================================================
# The crypt under the abbey: rib vaults, burial niches, candles, just drained
# =====================================================================
def crypt():
    s = Scene('crypt')
    FL = 114
    s.sky = [(0, '#05080a'), (FL - 1, '#0a1014'),
             (FL, '#2a3434'), (150, '#1a2224'), (223, '#101618')]   # puddles: dark water, candle streaks
    stonec = ['#0c1012', '#1a2224', '#2a3434', '#3e4a48', '#5a6660', '#7a8478']
    wall = Y < FL
    rubble(s, wall, 0, FL + 4, 16, 81, stonec[:5], '#080a0c', hint=1, light=0.05)
    # vault: the ceiling curves in a shallow barrel, ribs spring from piers every 64 px
    vault = np.zeros((H, W), bool)
    for k in range(4):
        cx = k * 64 + 32
        arc = 14 + 20 * (1 - np.sqrt(np.clip(1 - (wrapdx(X, cx) / 32) ** 2, 0, 1)))
        vault |= (Y < arc) & (np.abs(wrapdx(X, cx)) <= 32)
    s.put(vault, ramp(np.clip(Y / 34, 0, 1), ['#020304', '#0a0e10', '#141a1c']), dith=0.6, hint=1)
    for k in range(4):
        cx = k * 64 + 32
        arcy = 14 + 20 * (1 - np.sqrt(np.clip(1 - (wrapdx(X, cx) / 32) ** 2, 0, 1)))
        rib = (np.abs(Y - arcy) < 2.5) & (np.abs(wrapdx(X, cx)) <= 32)
        s.put(rib, ramp(np.clip(1 - np.abs(Y - arcy + 1) / 3, 0, 1), ['#1a2224', '#4a5650', '#7a8478']), hint=1)
    for k in range(4):                                   # piers
        x0 = k * 64
        pier = (np.abs(wrapdx(X, x0)) < 7) & (Y >= 30) & wall
        sh = np.clip((wrapdx(X, x0) + 7) / 14, 0, 1)
        s.put(pier, ramp(np.clip(0.8 - sh * 0.7 + (vnoise(8, 82) - 0.5) * 0.2, 0, 1), stonec), dith=0.4, hint=1)
        s.put(pier & (np.abs((Y - 30) % 16) < 1), '#0c1012', hint=1)
    # burial niches: arched loculi in two rows, a skull in some, a shroud in others
    r = np.random.default_rng(83)
    for k in range(4):
        for (ny, nh) in ((40, 18), (70, 18)):
            for nx in (k * 64 + 20, k * 64 + 44):
                o = pointed_arch(nx, ny + 4, ny - 2, 8) & (Y < ny + nh)
                s.put(o, '#020304', hint=1)
                s.put(o & np.roll(~o, -1, 0) & (Y > ny + 4), '#3e4a48', hint=1)
                lip = (np.abs(wrapdx(X, nx)) < 10) & (Y >= ny + nh) & (Y < ny + nh + 2)
                s.put(lip, '#5a6660', hint=1)
                c = r.integers(3)
                if c == 0:
                    sk = ell_d(nx, ny + nh - 5, 4, 3.5) < 1
                    s.put(sk, '#c8c0a8', hint=1)
                    s.put(sk & (ell_d(nx - 1.5, ny + nh - 5, 1, 1) < 1) | (ell_d(nx + 1.8, ny + nh - 5, 1, 1) < 1), '#1a1410', hint=1)
                    s.put(sk & (Y > ny + nh - 3) & ((X.astype(int) % 2) == 0), '#5a5040', hint=1)
                elif c == 1:
                    sh = o & (Y > ny + nh - 7) & (vnoise(3, int(nx * 7 + ny)) > 0.3)
                    s.put(sh, mix(hexc('#6a6458'), hexc('#a89c88'), vnoise(3, int(nx + ny))), hint=1)
    # candles on the pier ledges, with halos
    for k in range(4):
        candle(s, k * 64 + 2, 94, hint=1, halo=('#c8a070', 0.22), r=20)
    s.band(0, FL, depth=1)
    # the floor: flagstones still wet from the draining, silt, candle reflections
    flagstones(s, FL, ['#0e1210', '#1e2624', '#2e3a36', '#46524a', '#62705e'], 84, mortar='#080a08')
    wet = (Y >= FL) & (vnoise((48, 8), 85, 3) > 0.52)
    s.shade(wet, 0.75)
    for (cx, cy, rx) in ((40, 130, 30), (150, 124, 26), (236, 150, 22)):
        sc = 0.5 + persp(cy, FL)
        dd = ell_d(cx, cy, rx, rx * 0.2 * sc) + (vnoise(8, cx) - 0.5) * 0.3
        s.put((dd < 1.15) & (dd >= 1), '#050706', hint=2)
        s.clear(dd < 1)
        # reflected candle flames: short vertical streaks under each candle's x
        for k in range(4):
            fx = k * 64 + 2
            s.put((dd < 1) & (np.abs(wrapdx(X, fx)) < 1) & (hash01(Y.astype(int), k) > 0.4), '#ffd080', hint=2)
    silt = (Y >= FL + 20) & (vnoise((64, 6), 86, 3) > 0.66)
    s.shade(silt, ('#4a5248', 0.25))
    # a toppled grave slab and bone scatter, foreground
    vignette(s, 0.45, cy=90)
    # (towers r1 sweep) the field crypt is a lantern circle of grey-green stone at luma ~0.34: lift the middle
    # of the stage the same way, the vault's corners stay black
    lc = ell_d(128, 118, 170, 120)
    s.shade(lc < 1, 1.0 + 1.1 * smooth(np.clip(1 - lc, 0, 1)))
    s.floor = FL
    stage_light(s, 0.3, '#d8b888')
    return s


SCENES['crypt'] = crypt


# =====================================================================
# The Archive Tower: the curved stacks, a brass lamp, dust in the light
# =====================================================================
def archive(read=False):
    """read=True: archive_read, archive_2's reading room: the same drum walled to the gallery in tall
    bookcases under small high windows, a warm boarded floor and the great blue ring rug.

    The Archive's round reading rooms as the field shows them (towers r1, style S4): a pale
    stone drum lit from tall windows, low curved bookcases of coloured spines round the wall with
    aisles between them, a pale terrazzo floor with gold ring and spoke inlays. Same place, same
    light as archive_1..3 (luma about 0.5, saturation about 0.3)."""
    s = Scene('archive_read' if read else 'archive')
    FL = 118
    s.sky = [(0, '#5a4c3e'), (FL - 1, '#8a7a62'), (FL, '#8a7a62'), (223, '#6a5c4a')]
    wall = Y < FL
    bow = lambda x: 0.0045 * wrapdx(x, 128) ** 2 * 0.22          # the drum curves away at the sides
    yy = Y - bow(X)
    u = np.arcsin(np.clip(wrapdx(X, 128) / 150, -0.99, 0.99))      # angle around the drum
    # ---- the drum: pale ashlar in courses, lit from the windows, shaded toward the sides
    course = np.floor((yy + 2) / 12)
    blk = np.floor((u * 150 / 26) + course * 0.5)
    bf = (u * 150 / 26) + course * 0.5 - blk
    cf = (yy + 2) / 12 - course
    tone = 0.55 + (hash01((blk * 31 + course * 7).astype(int), 401) - 0.5) * 0.25 + (vnoise(16, 402) - 0.5) * 0.12
    stone = ['#6a5a48', '#8a7a62', '#a8987c', '#c0b294', '#d4c8ac', '#e4dac2']
    s.put(wall, ramp(np.clip(tone - np.abs(u) * 0.22, 0, 1), stone), dith=0.5, hint=1)
    s.put(wall & ((cf < 0.09) | (bf < 0.035)), '#7a6a54', hint=1)              # joints, a step darker
    # tall round-headed windows with pale daylight, their reveals shaded on the right
    for wx in (44, 128, 212):
        dx = wrapdx(X, wx)
        top, bot, hw = 14 + bow(wx), (34 if read else 62) + bow(wx), 9 * np.cos(np.arcsin(np.clip((wx - 128) / 150, -0.99, 0.99)))
        win = ((np.abs(dx) <= hw) & (Y >= top + hw) & (Y < bot)) | (ell_d(wx, top + hw, hw, hw) < 1)
        rev = ((np.abs(dx) <= hw + 3) & (Y >= top + hw) & (Y < bot + 2)) | (ell_d(wx, top + hw, hw + 3, hw + 3) < 1)
        s.put(rev & ~win, ramp(np.clip(0.5 - dx / (hw + 3) * 0.5, 0, 1), ['#6a5a48', '#a8987c', '#e4dac2']), hint=1)
        s.put(win, ramp(np.clip((Y - top) / (bot - top), 0, 1), ['#f4f0e0', '#dce4e4', '#c4d0d4']), dith=0.4, hint=0)
        s.put(win & (np.abs(dx) < 0.6), '#8a7a62', hint=0)                     # the mullion
        s.put(win & (np.abs(Y - (top + hw + 14)) < 0.6), '#8a7a62', hint=0)    # the transom
        # its shaft falling down-right across the bookcases and floor (key light upper left)
        light_cone(s, wx - hw * 0.6, bot, wx + 6, wx + 6 + hw * 3.2, 200, '#fff4d8', strength=0.32, seed=403 + wx)
    # the gallery rail round the top, brass
    rail = (yy >= 2) & (yy < 7)
    s.put(rail, ramp((yy - 2) / 5, ['#e8c878', '#a87a3a', '#5a3e20']), hint=1)
    s.put(Y < 2 + bow(X), '#4a3c2e', hint=1)
    # ---- the curved bookcases: low cases of coloured spines on the wall's curve, aisles between
    BT = 40 if read else 66
    bay = np.floor((u + 2) / 0.34)
    bayf = (u + 2) / 0.34 - bay
    aisle = (bay.astype(int) % 3 == 1) & (bayf > 0.2) & (bayf < 0.8) & (not read)
    case = wall & (yy >= BT) & ~aisle
    s.put(case, ramp(np.clip(0.55 - np.abs(u) * 0.3, 0, 1), ['#3a2214', '#5a3a1e', '#7a522a', '#9a6a38']), hint=1)
    shelf_row = np.floor((yy - BT - 4) / 13)
    sf = (yy - BT - 4) / 13 - shelf_row
    spine = np.floor(X / 3 + shelf_row * 7)
    bh = 0.45 + hash01(spine.astype(int), 91) * 0.45
    book = case & (yy >= BT + 4) & (sf > 1 - bh) & (sf < 0.86) & (yy < FL - 3) & (np.abs(bayf - 0.5) < 0.45)
    bc = np.stack([hash01(spine.astype(int), 92), hash01(spine.astype(int), 93)], -1)
    pal = np.array([hexc(c) for c in ('#a03a2c', '#2e5a78', '#c8a040', '#5a3a6a', '#b86a34', '#3a6a3a', '#d8c8a0', '#8a2a3a')])
    pick = pal[(bc[..., 0] * len(pal)).astype(int) % len(pal)]
    s.put(book, pick * (0.8 + 0.3 * bc[..., 1:2]), hint=1)
    s.put(book & ((X.astype(int) % 3) == 2), pick * 0.55, hint=1)
    s.put(book & (np.abs(sf - (1 - bh) - 0.12) < 0.04), '#e0c070', hint=1)     # gilt bands
    top_ = wall & (yy >= BT) & (yy < BT + 3) & ~aisle
    s.put(top_, ramp((yy - BT) / 3, ['#d8a868', '#a87440', '#5a3a1e']), hint=1)  # the lit top of each case
    s.put(case & (np.abs(bayf - 0.5) >= 0.45), '#5a3a1e', hint=1)                # uprights
    # in the aisles the wall shows on to the floor, a lit plinth at its foot
    s.put(wall & aisle & (yy >= FL - 6 - bow(X) * 0) & (Y >= FL - 4), '#7a6a54', hint=1)
    # a brass orrery lamp hanging from the gallery (the Archive's emblem), soft pool of light
    ox, oy = 86, 34
    s.put(line_mask([(ox, 0), (ox, oy - 8)], 1), '#8a6a3a', hint=0)
    ringm = (np.abs(ell_d(ox, oy, 14, 5) - 1) < 0.15) | (np.abs(ell_d(ox, oy, 5, 12) - 1) < 0.18)
    s.put(ringm, '#c89a48', hint=0)
    glob = ell_d(ox, oy, 5, 5) < 1
    s.put(glob, ramp(np.clip(1 - ell_d(ox - 1, oy - 1, 5, 5), 0, 1), ['#d89040', '#ffe8a0', '#fffff0']), hint=0)
    s.shade(wall & (ell_d(ox, oy + 20, 60, 50) < 1), ('#ffe0a0', 0.22 * smooth(1 - ell_d(ox, oy + 20, 60, 50))))
    s.band(0, FL, depth=1)
    fl = Y >= FL
    if read:
        _read_floor(s, FL)
    else:
        # ---- the floor: pale terrazzo, gold ring and spoke inlays in perspective, as in the field
        p = persp(Y, FL)
        fl = Y >= FL
        s.put(fl, ramp(np.clip(0.5 + p * 0.25 + (vnoise((64, 12), 98, 2) - .5) * .12, 0, 1),
                       ['#8a7e68', '#a89a80', '#c0b496', '#d4caae', '#e2dac4']), dith=0.6, hint=2)
        chips = fl & (hash01(X.astype(int) * 7 + Y.astype(int) * 331, 404) > 0.95)
        s.put(chips, ramp(hash01(X.astype(int) * 3 + Y.astype(int) * 17, 405), ['#6a5e50', '#9a8a70', '#7a7a80', '#b0a088']), hint=2)
        cxr, cyr = 128, 132
        for (rx, ry, wcol) in ((300, 34, '#c8a050'), (170, 19, '#d8b060'), (92, 10.5, '#e0c070')):
            e = ell_d(cxr, cyr, rx, ry)
            s.put(fl & (np.abs(e - 1) < 0.02 + 0.5 / ry), wcol, hint=2)
        # the inner disc: a blue-grey stone ring as on archive_1's centre
        s.put(fl & (ell_d(cxr, cyr, 92, 10.5) < 0.96) & (ell_d(cxr, cyr, 92, 10.5) > 0.7), '#8a96a8', hint=2)
    s.shade(fl & (Y < FL + 6), ('#6a5a48', 0.4 * (1 - (Y - FL) / 6)))            # contact shadow under the cases
    s.floor = FL
    stage_light(s, 0.14, '#fff0d0', enemies=False)
    return s


SCENES['archive'] = archive
SCENES['archive_read'] = lambda: archive(read=True)


def _read_floor(s, FL):
    """archive_2's floor: warm boards in perspective (staggered butt joints), the blue ring rug."""
    p = persp(Y, FL)
    fl = Y >= FL
    row = np.floor(np.sqrt(np.maximum(Y - FL, 0)) * 2.4)                 # board rows narrow toward the back
    rf = np.sqrt(np.maximum(Y - FL, 0)) * 2.4 - row
    tone = 0.5 + (hash01(row.astype(int) * 13 + np.floor((X + row * 23) / (40 + 30 * p)).astype(int), 411) - .5) * .3
    s.put(fl, ramp(np.clip(tone + p * 0.15 + (vnoise((48, 6), 412, 2) - .5) * .15, 0, 1),
                   ['#4a2814', '#6e3c1c', '#904e26', '#b46632', '#cc7c40']), dith=0.6, hint=2)
    s.put(fl & (rf < 0.12), '#3a2012', hint=2)                                         # seams between rows
    butt = fl & (np.abs(((X + row * 23) % (40 + 30 * p)) - 0.5) < 0.6) & (rf >= 0.12)
    s.put(butt, '#3a2012', hint=2)
    cx, cy, rx, ry = 128, 150, 118, 20
    e = ell_d(cx, cy, rx, ry)
    s.put(fl & (e < 1), ramp(np.clip(0.4 + p * 0.3 + (vnoise((32, 6), 413, 2) - .5) * .2, 0, 1),
                             ['#1a2a5a', '#24387a', '#30489a', '#4060b0']), dith=0.5, hint=2)
    s.put(fl & (np.abs(e - 0.93) < 0.05), '#c8a040', hint=2)                           # gold border
    s.put(fl & (np.abs(e - 1.0) < 0.025), '#8a2a20', hint=2)
    s.put(fl & (e < 0.42) & (e > 0.3), '#a83a2c', hint=2)                               # the red medallion ring
    s.put(fl & (e <= 0.3), '#8a2a20', hint=2)
    s.put(fl & (np.abs(e - 0.36) < 0.02), '#e0b860', hint=2)


def town_skyline(s, x0, x1, base, seed, cols, win=None, hint=0, roofh=(6, 20), tower=None,
                 walls=None, roofs=None, winp=0.55, haze=0.0, hazecol=None):
    """A row of houses between x0 and x1 standing on y=base. cols: fallback
    ramp; walls/roofs: colour choices per house (lit face, shadow face pairs
    for walls). win = lit window colour (or None). tower = (x, top, w)."""
    r = np.random.default_rng(seed)
    m = np.zeros((H, W), bool)
    x = x0
    while x < x1:
        w = int(r.integers(9, 20))
        h = int(r.integers(*roofh))
        gable = r.random() < 0.65
        body = (X >= x) & (X < x + w) & (Y >= base - h) & (Y < base)
        rh = w * 0.5 if gable else 2
        if gable:
            roof = (Y >= base - h - rh + np.abs(X - x - w / 2) * 1.0) & (Y < base - h) & (X >= x - 1) & (X < x + w + 1)
        else:
            roof = (X >= x) & (X < x + w) & (Y >= base - h - 2) & (Y < base - h)
        if walls:
            wl, wd = walls[r.integers(len(walls))]
            s.put(body, wl, hint=hint)
            s.put(body & (X >= x + w * 0.6), wd, hint=hint)
        else:
            s.put(body, ramp(np.clip((Y - (base - 30)) / 30, 0, 1), cols), dith=0.5, hint=hint)
        rc = roofs[r.integers(len(roofs))] if roofs else cols[0]
        s.put(roof, rc, hint=hint)
        s.put(roof & ~np.roll(roof | body, 1, 0), mix(hexc(rc), hexc('#ffffff'), 0.3), hint=hint)
        if gable and r.random() < 0.5:                          # a chimney
            cxh = x + w * 0.7
            s.put((np.abs(X - cxh) < 1.5) & (Y >= base - h - rh - 2) & (Y < base - h - 2), rc, hint=hint)
        if win:
            for wy in range(int(base - h + 3), int(base - 3), 6):
                for wx in range(int(x + 2), int(x + w - 2), 4):
                    if r.random() < winp:
                        s.put((X >= wx) & (X < wx + 2) & (Y >= wy) & (Y < wy + 2), win, hint=hint)
        else:
            for wy in range(int(base - h + 3), int(base - 3), 6):
                for wx in range(int(x + 2), int(x + w - 2), 4):
                    if r.random() < 0.5:
                        s.put((X >= wx) & (X < wx + 1.5) & (Y >= wy) & (Y < wy + 2), '#2a2a34', hint=hint)
        m |= body | roof
        x += w + int(r.integers(-2, 2))
    if tower:
        tx, ttop, tw = tower
        tm = (np.abs(wrapdx(X, tx)) < tw) & (Y >= ttop) & (Y < base)
        cap = (np.abs(wrapdx(X, tx)) < tw + 2 - (ttop - Y) * 0.35) & (Y < ttop) & (Y >= ttop - 12)
        s.put(tm, ramp(np.clip((wrapdx(X, tx) + tw) / (2 * tw), 0, 1), cols[::-1] if not walls else ['#d8d0c0', '#8a847a']), hint=hint)
        s.put(cap, roofs[0] if roofs else cols[0], hint=hint)
        m |= tm | cap
    if haze:
        s.shade(m, (hazecol, haze))
    return m


# =====================================================================
# The pilgrim road: crushed shell across the seabed, Veil on the horizon
# =====================================================================
def road():
    s = Scene('road')
    HZ = 92
    s.sky = [(0, '#5a7ab0'), (36, '#8aa6c8'), (66, '#d0c8c0'), (84, '#f0d0b0'), (HZ, '#f8e4c4'),
             (HZ + 1, '#f0dcc0'), (130, '#b8b0b8'), (223, '#8a90a8')]
    for k, (cx, b, w, h) in enumerate(((30, 13, 40, 9), (110, 9, 26, 6), (250, 13, 34, 8))):
        cumulus(s, cx, b, w, h, 100 + k, ['#a090a8', '#c8b8c0', '#f0dcd0', '#fff4e8'], light=(0.6, -0.8))
    s.band(0, 14, depth=4, drift=1)
    s.drifts = [0, 2, 4, 0]
    # Veil on its island, right: terraces climbing to the Academy and the Archive Tower
    vx = 196
    isl = HZ - 2 - np.clip(18 - np.abs(wrapdx(X, vx)) * 0.32, 0, 20)
    s.put((Y >= isl) & (Y < HZ + 1) & (np.abs(wrapdx(X, vx)) < 60), '#8a90a8', dith=0.5, hint=0)
    town_skyline(s, vx - 40, vx + 40, HZ - 14, 101, ['#7a7a98', '#9a98b0'], win='#f8e8b0', roofh=(4, 12),
                 tower=(vx + 6, HZ - 64, 4))
    s.put((np.abs(wrapdx(X, vx + 6)) < 2) & (Y >= HZ - 64) & (Y < HZ - 58), '#fff4c0', hint=0)   # its lamp
    # the abbey far behind, left: a dark wedge of cliff and a belfry
    ax = 40
    cl = HZ - 2 - np.clip(12 - np.abs(wrapdx(X, ax)) * 0.4, 0, 14)
    s.put((Y >= cl) & (Y < HZ + 1) & (np.abs(wrapdx(X, ax)) < 34), '#9a98ac', dith=0.5, hint=0)
    s.put((np.abs(wrapdx(X, ax + 4)) < 3) & (Y >= HZ - 24) & (Y < HZ - 12), '#8a88a0', hint=0)
    s.put((np.abs(wrapdx(X, ax + 4)) < 4 - (HZ - 24 - Y) * 0.6) & (Y < HZ - 24) & (Y > HZ - 30), '#8a88a0', hint=0)
    s.band(14, HZ + 1, depth=3)
    # a bank of morning mist lying on the seabed
    mist = (Y >= HZ - 2) & (Y < HZ + 8) & (vnoise((64, 4), 102, 3) > 0.56 - (Y - HZ + 2) * 0.012)
    s.put(mist, mix(hexc('#f4e8dc'), hexc('#e0d4d0'), (Y - HZ + 3) / 11), dith=0.8, hint=0)
    s.band(HZ - 4, HZ + 8, depth=3, drift=2)
    # seabed: sand ribs and kelp wrack, shell-pale road running to Veil
    p = persp(Y, HZ)
    fl = Y >= HZ + 1
    rip = np.sin((X * 0.05 + Y * (1.2 - p * 0.5) + 5 * vnoise((64, 16), 103, 2)) * 1.6)
    base = ramp(np.clip(0.55 - p * 0.4 + rip * 0.08 + (vnoise(16, 104, 3) - .5) * .25, 0, 1),
                ['#5a4a3a', '#7a6650', '#9a846a', '#bca688', '#e0ccb0'])
    base = mix(base, hexc('#e8dccc'), smooth(1 - (Y - HZ) / 14) * 0.6)
    s.put(fl & ~mist, base, dith=0.7, hint=2)
    # the road: a wedge from the front (x 40..150) to a point under Veil
    t = np.clip((Y - HZ) / (H - HZ), 0, 1) ** 1.0
    rc = vx - 10 + (95 - (vx - 10)) * t + 6 * wave(Y * 2, 105) * t
    rw = 1 + 44 * t
    road = fl & (np.abs(X - rc) < rw) & (Y > HZ + 2)
    shell = ramp(np.clip(0.6 + (vnoise(4, 106, 2) - 0.5) * 0.6 + p * 0.1, 0, 1), ['#8a7a68', '#b0a088', '#d0c2a8', '#e8dcc4'])
    s.put(road, shell, dith=0.6, hint=2)
    s.put(road & (hash01(X.astype(int) * 31 + Y.astype(int) * 7, 107) > 0.93), '#8a7a6a', hint=2)
    edge = fl & (np.abs(np.abs(X - rc) - rw) < 0.8 + p) & (Y > HZ + 2)
    s.put(edge, '#6a5a4a', hint=2)
    # milestones with Hob's chalk lantern, receding along the road's right edge
    for k, tt in enumerate((0.08, 0.2, 0.42, 0.78)):
        my = HZ + tt * (H - HZ)
        mx = vx - 10 + (95 - (vx - 10)) * tt + 6 * wave(np.array(my * 2), 105) * tt + (1 + 44 * tt) + 6 + 10 * tt
        sc = 0.3 + tt * 1.4
        st = (np.abs(wrapdx(X, mx)) < 3.5 * sc - (my - 13 * sc - Y).clip(0) * 0) & (Y >= my - 14 * sc) & (Y < my)
        top = ell_d(mx, my - 14 * sc, 3.5 * sc, 2.5 * sc) < 1
        sm = st | top
        s.put(sm, ramp(np.clip((wrapdx(X, mx) / (3.5 * sc) + 1) / 2, 0, 1)[..., ] * -1 + 1, ['#4a4a50', '#8a8a90', '#c8c8c8']), hint=2)
        if sc > 0.8:
            ch = (np.abs(wrapdx(X, mx)) < 1.2 * sc) & (np.abs(Y - (my - 8 * sc)) < 2 * sc) & \
                 ~((np.abs(wrapdx(X, mx)) < 0.5 * sc) & (np.abs(Y - (my - 8 * sc)) < 1 * sc))
            s.put(ch, '#fffff0', hint=2)
        s.shade(fl & (ell_d(mx + 4 * sc, my, 6 * sc, 1.5 * sc) < 1) & ~sm, 0.7)
    # kelp wrack and a ribbed stranded keel near the front left
    r = np.random.default_rng(108)
    for _ in range(14):
        x, y = r.uniform(0, W), r.uniform(HZ + 16, H)
        if abs(x - (vx - 10 + (95 - (vx - 10)) * ((y - HZ) / (H - HZ)))) < 70 * ((y - HZ) / (H - HZ)) + 4:
            continue
        sc = 0.4 + persp(y, HZ)
        km = (ell_d(x, y, 9 * sc, 2.5 * sc) + (vnoise(3, int(x)) - .5) * .5) < 1
        s.put(km, mix(hexc('#2a3a1a'), hexc('#5a6a2a'), vnoise(3, int(y))), hint=2)
    keel = line_mask([(0, 112), (22, 106), (40, 105)], 2)                 # far back, clear of the battlers
    for k in range(5):
        keel |= line_mask([(4 + k * 7, 111 - k * 1.5), (8 + k * 7, 98 - k), (14 + k * 7, 96 - k)], 1)
    s.put(keel, '#3a2a1a', hint=2)
    s.put(keel & ~np.roll(keel, 1, 0), '#8a6a48', hint=2)
    s.floor, s.outdoor = HZ + 8, True
    s.calm_k = 0.7
    return s


SCENES['road'] = road


def beached_ship(s, cx, base, L, seed, hint=1, heel=0.5, cols=('#1a1410', '#3a2a1c', '#5a4028', '#7a5a38', '#9a7a50')):
    """A ship keeled over in the mud: side profile (bow right), rotated by heel
    radians about its keel, masts raking with it; the low side sunk in mud."""
    ca, sa = np.cos(heel), np.sin(heel)
    dx, dy = wrapdx(X, cx), Y - base
    a = dx * ca + dy * sa                    # along the hull (rotated frame)
    hgt = dx * sa - dy * ca                  # height above the keel
    u = a / (L / 2)
    depth = L * 0.2
    sheer = depth * (1 + 0.25 * u ** 2)       # deck line rises to bow and stern
    keel = depth * 0.0 + np.clip(np.abs(u) - 0.7, 0, 1) ** 2 * depth * 3
    hull = (np.abs(u) < 1) & (hgt >= keel) & (hgt < sheer) & (Y < base + 1)
    bowcut = hull & (u > 0.8) & (hgt < keel + (u - 0.8) * depth * 5)
    hull &= ~bowcut
    t = np.clip((hgt - keel) / np.maximum(sheer - keel, 1), 0, 1)
    s.put(hull, ramp(np.clip(0.2 + t * 0.7 + (vnoise((16, 3), seed) - .5) * .2, 0, 1), list(cols)), dith=0.4, hint=hint)
    s.put(hull & ((np.floor((hgt - keel) / 3.5) != np.floor((np.roll(hgt, 1, 0) - keel) / 3.5))), cols[0], hint=hint)
    s.put(hull & (t > 0.92), cols[-1], hint=hint)
    s.put(hull & (t < 0.18), '#3a5a4a', hint=hint)                    # weed on the bottom
    for k, (mu, mh) in enumerate(((-0.3, 1.9), (0.25, 2.2))):
        al, hl = mu * L / 2, depth * 0.9
        mx, my = cx + al * ca + hl * sa, base + al * sa - hl * ca
        ml = L * 0.45 * mh / 2
        top_x, top_y = mx + ml * sa, my - ml * ca
        m = line_mask([(mx, my), (top_x, top_y)], 2)
        s.put(m, cols[1], hint=hint)
        yard = line_mask([(top_x - 8 * np.cos(heel), top_y + 6 + 8 * np.sin(heel)),
                          (top_x + 8 * np.cos(heel), top_y + 6 - 8 * np.sin(heel))], 1)
        s.put(yard, cols[1], hint=hint)
    mud = (Y >= base - 2 + 2 * wave(X * 3 % W, seed)) & (np.abs(dx) < L / 2 + 6) & (Y < base + 3)
    s.put(mud, '#4a4234', hint=hint)
    return hull


# =====================================================================
# Port Gallow: the quay above the mud, ships beached on their sides
# =====================================================================
def gallow():
    s = Scene('gallow')
    HZ = 90
    QY = 116                                      # the quay's edge
    s.sky = [(0, '#506a8a'), (30, '#7a90a8'), (60, '#b0b8c0'), (HZ, '#e0d8c8'),
             (HZ + 1, '#c8c0b0'), (QY, '#a8a090'), (223, '#a8a090')]
    clouds(s, -10, 18, 111, ['#5a6a80', '#7a8aa0', '#a0acb8', '#d0d4d4', '#f0eee4'], cover=0.48, cell=(128, 14), drift=1, light=-1)
    s.drifts = [0, 2, 0, 0]
    # gulls
    for (gx, gy) in ((60, 36), (70, 32), (176, 46)):
        s.put(line_mask([(gx - 3, gy - 1), (gx, gy + 1), (gx + 3, gy - 1)], 1), '#2a2e34', hint=0)
    # the town across the basin: warehouses, the harbourmaster's tower, cranes
    town = town_skyline(s, -20, 230, HZ - 2, 112, ['#5a5a66', '#7a7a84', '#8a8a90'], roofh=(10, 26),
                        tower=(150, HZ - 58, 6), walls=[('#d8d0c0', '#9a948a'), ('#c8b490', '#8a7a60'), ('#b0a8a0', '#7a746c'), ('#d0c0a8', '#9a8a74')],
                        roofs=['#6a4a3a', '#5a5a68', '#7a3a2a', '#4a4a56'], haze=0.3, hazecol='#b0b8c0')
    s.put((np.abs(wrapdx(X, 150)) < 3) & (Y >= HZ - 52) & (Y < HZ - 47), '#f8e8a8', hint=0)
    crane = line_mask([(206, HZ - 2), (210, HZ - 46), (240, HZ - 40)], 2) | line_mask([(238, HZ - 40), (238, HZ - 22)], 1)
    s.put(crane, '#4a4a54', hint=0)
    s.put(line_mask([(216, HZ - 2), (210, HZ - 46)], 1), '#4a4a54', hint=0)
    # the far quay wall at the foot of the town
    fq = (Y >= HZ - 2) & (Y < HZ + 6)
    s.put(fq, ramp(np.clip((Y - HZ + 2) / 8 + (vnoise((8, 2), 113) - 0.5) * 0.3, 0, 1), ['#9a948a', '#6a665e', '#4a4640']), dith=0.5, hint=0)
    s.band(0, 18, depth=4, drift=1)
    s.band(18, HZ + 6, depth=3)
    # the basin: shining mud, ships keeled over against the far wall
    bas = (Y >= HZ + 6) & (Y < QY)
    p = persp(Y, HZ)
    s.put(bas, ramp(np.clip((Y - HZ - 6) / 24 + (vnoise((32, 4), 114, 3) - 0.5) * 0.4, 0, 1),
                    ['#6a6050', '#5a5040', '#4a4234']), dith=0.7, hint=1)
    s.clear(bas & (vnoise((64, 3), 115, 3) > 0.6))                 # wet sheen shows the sky
    beached_ship(s, 64, HZ + 16, 80, 116, hint=1, heel=-0.45)
    beached_ship(s, 194, HZ + 20, 64, 117, hint=1, heel=0.4)
    s.band(HZ + 6, QY, depth=0)                 # the basin is near: it stays with the quay
    # the quay: big dressed stones laid in a herringbone of courses, bollards, gear
    qd = Y >= QY
    s.put(qd & (Y < QY + 5), ramp((Y - QY) / 5, ['#d8d0c0', '#a89c88', '#6a6050']), hint=2)        # coping
    s.put(qd & (Y < QY + 5) & (((X + 3) % 24) < 1), '#4a443a', hint=2)
    flagstones(s, QY + 5, ['#4a4438', '#6a6254', '#8a8070', '#aa9e8a', '#c8bca4'], 118, mortar='#3a342a', hz=HZ, scale=0.7)
    # tide-green streaks and puddles
    s.shade(qd & (Y > QY + 5) & (vnoise((32, 8), 119, 3) > 0.62), ('#5a7050', 0.25))
    for (cx, cy, rx) in ((150, 142, 20), (40, 186, 26)):
        sc = 0.5 + persp(cy, QY)
        dd = ell_d(cx, cy, rx, rx * 0.2 * sc) + (vnoise(8, cx) - 0.5) * 0.3
        s.put((dd < 1.15) & (dd >= 1), '#3a342a', hint=2)
        s.clear(dd < 1)
    # bollards with mooring rope, a stack of lobster pots, a net
    def bollard(x, y, sc):
        b = (np.abs(wrapdx(X, x)) < 4 * sc) & (Y >= y - 9 * sc) & (Y < y)
        top = ell_d(x, y - 9 * sc, 5.5 * sc, 2 * sc) < 1
        sh = np.clip((wrapdx(X, x) / (4 * sc) + 1) / 2, 0, 1)
        s.put(b | top, ramp(1 - sh, ['#1a1a1e', '#3a3a44', '#6a6a78']), hint=2)
        s.put(top & (Y < y - 9 * sc), '#8a8a98', hint=2)
        s.shade(qd & (ell_d(x + 3 * sc, y, 7 * sc, 2 * sc) < 1) & ~b, 0.6)
        return b
    bollard(18, QY + 22, 1.0)
    bollard(236, QY + 70, 1.6)
    rope = line_mask([(236, QY + 58), (220, QY + 76), (200, QY + 82), (186, QY + 104), (176, H)], 2)
    s.put(rope, '#c8b080', hint=2)
    s.put(rope & ~np.roll(rope, -1, 0), '#7a6438', hint=2)
    for k, (px, py) in enumerate(((28, 212), (46, 214), (37, 200))):
        pot = (ell_d(px, py, 9, 7) < 1) & (Y < py + 5)
        s.put(pot, '#6a4a2a', hint=2)
        s.put(pot & ((np.abs((X - px) % 3) < 1) | (np.abs((Y - py) % 3) < 1)), '#2a1a0c', hint=2)
    s.floor, s.outdoor = QY, True
    s.calm_k = 0.4                              # the busiest cobbles in the set
    return s


SCENES['gallow'] = gallow


def lamp_post(s, x, base, h, hint=2, glow=0.3):
    s.put((np.abs(wrapdx(X, x)) < 1) & (Y >= base - h) & (Y < base), '#1a1a20', hint=hint)
    s.put((np.abs(wrapdx(X, x)) < 2.5) & (Y >= base - 3) & (Y < base), '#1a1a20', hint=hint)
    lamp = (np.abs(wrapdx(X, x)) < 3) & (Y >= base - h - 7) & (Y < base - h)
    s.shade(ell_d(x, base - h - 3, 22, 18) < 1, ('#ffc870', glow * smooth(1 - ell_d(x, base - h - 3, 22, 18))))
    s.put(lamp, '#ffe8a0', hint=hint)
    s.put(lamp & ((np.abs(wrapdx(X, x)) > 1.8) | (Y < base - h - 6)), '#2a2420', hint=hint)
    s.put((np.abs(wrapdx(X, x)) < 4 - (base - h - 7 - Y)) & (Y < base - h - 7) & (Y >= base - h - 10), '#2a2420', hint=hint)


# =====================================================================
# Veil: the Lantern Square at dusk, the Academy and the Archive Tower
# =====================================================================
def veil():
    s = Scene('veil')
    HZ = 100
    s.sky = [(0, '#141a3a'), (30, '#2a2a5a'), (60, '#5a3a6a'), (84, '#a85a6a'), (HZ, '#e89a78'),
             (HZ + 1, '#3a2a3a'), (223, '#3a2a3a')]
    # first stars
    st = (hash01(X.astype(int) * 7 + Y.astype(int) * 263, 121) > 0.994) & (Y < 50)
    s.put(st, '#e8e8ff', hint=0)
    s.put(st & (hash01(X.astype(int), 122) > 0.5), '#9898c8', hint=0)
    # the Archive Tower (left) and the Academy's dome and roofs, dark against the dusk
    tx = 52
    tower = (np.abs(wrapdx(X, tx)) < 9 + (Y - 20) * 0.02) & (Y >= 20) & (Y < HZ)
    s.put(tower, ramp(np.clip((wrapdx(X, tx) + 9) / 18, 0, 1), ['#4a3a5a', '#2e2440', '#1a1428']), hint=0)
    s.put(tower & ((Y.astype(int) - 20) % 14 < 2), '#120e1c', hint=0)
    cap = (np.abs(wrapdx(X, tx)) < 11 - (20 - Y) * 0.55) & (Y < 20) & (Y >= 2)
    s.put(cap, '#3a2a4a', hint=0)
    s.put(cap & (wrapdx(X, tx) < -2), '#6a4a6a', hint=0)
    lantern = (np.abs(wrapdx(X, tx)) < 5) & (Y >= 22) & (Y < 30)
    s.put(lantern, '#fff0b0', hint=0)
    s.put(lantern & ((X.astype(int) - tx) % 3 == 0), '#d89040', hint=0)
    s.shade(ell_d(tx, 26, 26, 22) < 1, ('#ffc070', 0.25 * smooth(1 - ell_d(tx, 26, 26, 22))))
    for k in range(4):
        s.put((np.abs(wrapdx(X, tx) - (k - 1.5) * 4) < 0.8) & (Y >= 44 + k * 14) & (Y < 48 + k * 14), '#f8d880', hint=0)
    dome = (ell_d(150, 60, 26, 20) < 1) & (Y < 60)
    s.put(dome, ramp(np.clip((wrapdx(X, 150) + 26) / 52 + (Y - 40) / 60, 0, 1), ['#6a5a7a', '#3a2e4a', '#241c34']), hint=0)
    s.put(dome & (np.abs(wrapdx(X, 150)) % 9 < 1), '#1a1428', hint=0)
    s.put((np.abs(wrapdx(X, 150)) < 2) & (Y >= 34) & (Y < 41), '#3a2e4a', hint=0)
    acad = (np.abs(wrapdx(X, 150)) < 44) & (Y >= 60) & (Y < HZ)
    s.put(acad, ramp((Y - 60) / 40, ['#3a2e4a', '#2a2238']), hint=0)
    for k in range(7):                                     # tall lit windows of the Academy
        wx = 150 + (k - 3) * 12
        w = pointed_arch(wx, 74, 66, 3) & (Y < 88)
        s.put(w, '#f8c870', hint=0)
        s.put(w & (Y < 70), '#ffe8a8', hint=0)
    # terraced houses on both sides of the square, lamps lit
    town_skyline(s, 194, 300, HZ + 6, 123, ['#3a2a3a'], roofh=(22, 40),
                 walls=[('#8a6a6a', '#5a4450'), ('#9a8a7a', '#6a5a5a'), ('#7a6a7a', '#4a3e4a')],
                 roofs=['#2a2234', '#3a2a2a', '#22202c'], win='#ffd888', winp=0.45, hint=1, haze=0.4, hazecol='#2a2240')
    town_skyline(s, -40, 24, HZ + 6, 124, ['#3a2a3a'], roofh=(18, 34),
                 walls=[('#8a6a6a', '#5a4450'), ('#9a8a7a', '#6a5a5a')],
                 roofs=['#2a2234', '#3a2a2a'], win='#ffd888', winp=0.45, hint=1, haze=0.4, hazecol='#2a2240')
    # the square's far side: a low balustrade over the dry Little Canal
    bal = (Y >= HZ) & (Y < HZ + 8) & (np.abs(wrapdx(X, 120)) < 76)
    s.put(bal, ramp((Y - HZ) / 8, ['#b8a8a0', '#7a6a6a', '#4a3e44']), hint=1)
    s.put(bal & (Y > HZ + 2) & (((X.astype(int)) % 6) < 2), '#2a2230', hint=1)
    # cobbles: small irregular setts in perspective, a fountain basin's edge
    fl = Y >= HZ + 8
    flagstones(s, HZ + 8, ['#3a3040', '#504654', '#665c66', '#807474', '#9a8c88'], 125, mortar='#2a2230', hz=HZ, scale=0.6)
    # lamplight pools on the cobbles
    for (lx, by, h) in ((34, 150, 46), (214, 146, 44)):
        s.shade(fl & (ell_d(lx, by, 50, 14) < 1), ('#ffb860', 0.4 * smooth(1 - ell_d(lx, by, 50, 14))))
    lamp_post(s, 34, 150, 46, hint=2)
    lamp_post(s, 214, 146, 44, hint=2)
    # the fountain basin's rim, front centre
    rim = (np.abs(ell_d(128, 230, 70, 22) - 1) < 0.08) & (Y < H)
    s.put(rim, '#b0a098', hint=2)
    s.put(rim & (Y > 214), '#6a5a5a', hint=2)
    s.put((ell_d(128, 230, 66, 20) < 0.95) & fl, mix(hexc('#2a3a4a'), hexc('#4a5a6a'), vnoise((16, 2), 126)), dith=0.5, hint=2)
    s.floor = HZ + 8
    s.calm_k = 0.45
    return s


SCENES['veil'] = veil


# =====================================================================
# Shared Chapter 5 pieces: brick, night sky, the Argus
# =====================================================================
def bricks(s, mask, cols, mortar, seed, course=6, length=16, hint=None, dith=0.3, y0=0):
    """Running-bond brickwork (cols dark..light): each brick its own tone, a
    lit top edge and a shadowed bottom edge; x period divides 256."""
    row = np.floor((Y - y0) / course)
    off = (row % 2) * (length / 2)
    bx = np.floor((X + off) / length) % (W // length)
    bid = (row * 97 + bx).astype(int)
    fy = (Y - y0) - row * course
    fx = (X + off) % length
    tone = hash01(bid, seed) * 0.45 + vnoise((32, 8), seed, 2) * 0.25 + 0.2
    s.put(mask, ramp(np.clip(tone, 0, 1), cols), dith=dith, hint=hint)
    s.shade(mask & (fy < 1), (cols[-1], 0.3))
    s.shade(mask & (fy >= course - 2) & (fy < course - 1), 0.75)
    s.put(mask & ((fy >= course - 1) | (fx < 1)), mortar, hint=hint)


def stars(s, mask, seed, density=0.006, gaps=(), cols=('#f0f0ff', '#a8b0d8', '#6a74a8')):
    """Star field over mask; gaps: (cx, cy, r) holes where the stars went out."""
    h = hash01(X.astype(int) * 7 + Y.astype(int) * 263, seed)
    st = mask & (h > 1 - density)
    for (gx, gy, gr) in gaps:
        st &= ell_d(gx, gy, gr, gr * 0.8) > 1
    k = hash01(X.astype(int) * 3 + Y.astype(int) * 11, seed + 1)
    s.put(st & (k < 0.2), cols[0], hint=0)
    s.put(st & (k >= 0.2) & (k < 0.55), cols[1], hint=0)
    s.put(st & (k >= 0.55), cols[2], hint=0)
    big = st & (k < 0.06)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s.put(np.roll(np.roll(big, dy, 0), dx, 1) & mask, cols[2], hint=0)
    return st


def sky_beam(s, x0, y0, xa, ya, xb, yb, col, a=0.45, mask=None):
    """The Argus beam: a pale wedge from the lens (x0, y0) out to the edge
    (xa, ya)-(xb, yb), brightest along its axis. Over transparent sky it is
    painted opaque in the sky colour mixed toward col."""
    m = poly_mask([(x0, y0), (xa, ya), (xb, yb)], wrap=False)
    if mask is not None:
        m &= mask
    ax, ay = (xa + xb) / 2 - x0, (ya + yb) / 2 - y0
    L = math.hypot(ax, ay)
    t = ((X - x0) * ax + (Y - y0) * ay) / (L * L)                  # 0 at the lens, 1 at the far edge
    perp = np.abs((X - x0) * ay - (Y - y0) * ax) / L
    half = np.maximum(1, t * math.hypot(xb - xa, yb - ya) / 2)
    k = a * smooth(1 - perp / half) ** 0.8 * (1 - 0.55 * np.clip(t, 0, 1))
    sky = np.repeat(s.sky_lines()[:, None, :], W, 1)
    base = np.where(s.op[..., None], s.rgb, sky)
    s.put(m, mix(base, hexc(col), np.clip(k, 0, 1)), dith=0.7, hint=0)
    return m


# =====================================================================
# Fort Corvane: a brick-and-iron casemate at night, a gun at its port,
# the Argus beam crossing the sky through the arch
# =====================================================================
def fort(dawn=False):
    """dawn=True: the same casemate after the signal (backdrops.py DAWN): no stars,
    a grey-rose dawn sky, the beam gone; it only gives a second palette and sky
    for the same tiles (backdrops.dawn_record), so the geometry must not change."""
    s = Scene('fort')
    FL = 108
    s.sky = [(0, '#05081a'), (40, '#0c1430'), (80, '#1a2448'), (96, '#26305a'), (223, '#26305a')]
    if dawn:
        # towers r1 (style S4): the field's dawn is a grey-violet lift on the navy night (light.asm DAWN_*),
        # so the sky through the arch is a cold first light with only a rose line low down, not a warm dusk
        s.sky = [(0, '#1e2a50'), (34, '#34406a'), (62, '#545c84'), (82, '#7a7494'), (92, '#a08898'), (223, '#a08898')]
    BRICK = ['#181420', '#2a222e', '#3e323c', '#54444a', '#6c5856']      # (towers r1: cooler, as the yard's stone)
    MORT = '#1a100c'
    # ---- the arch: a segmental opening onto the night, a stone sill below
    AX, HALF, SPRING, CROWN, SILL = 128, 56, 62, 20, 92
    R = (HALF ** 2 + (SPRING - CROWN) ** 2) / (2 * (SPRING - CROWN))
    CY = CROWN + R
    dist = np.hypot(wrapdx(X, AX), Y - CY)
    opening = ((dist <= R) & (Y <= SPRING)) | ((np.abs(wrapdx(X, AX)) <= HALF) & (Y > SPRING) & (Y < SILL))
    ring = (dist <= R + 9) & (Y <= SPRING) & ~opening
    wall = (Y < FL) & ~opening
    # brick wall and vault
    bricks(s, wall, BRICK, MORT, 201, hint=1)
    # voussoirs: radial bricks round the arch, a stone keystone
    ang = np.arctan2(Y - CY, wrapdx(X, AX))
    vid = np.floor(ang / 0.075).astype(int)
    vf = ang / 0.075 - np.floor(ang / 0.075)
    s.put(ring, ramp(np.clip(0.35 + hash01(vid, 202) * 0.4 + (dist - R) / 30, 0, 1), BRICK), dith=0.3, hint=1)
    s.put(ring & ((vf < 0.12) | (np.abs(dist - R - 9) < 0.8)), MORT, hint=1)
    key = ring & (np.abs(wrapdx(X, AX)) < 5)
    s.put(key, ramp(np.clip((wrapdx(X, AX) + 5) / 10, 0, 1), ['#8a8478', '#6a6458', '#4a463e']), hint=1)
    s.put(key & (np.abs(wrapdx(X, AX)) > 4), MORT, hint=1)
    # jambs: dressed stone quoins down the sides of the opening
    for side in (-1, 1):
        jx = AX + side * (HALF + 4)
        jm = (np.abs(wrapdx(X, jx)) <= 4) & (Y > SPRING - 2) & (Y < SILL)
        q = np.floor((Y - SPRING) / 8)
        s.put(jm, ramp(np.clip(0.5 - side * wrapdx(X, jx) / 10 + hash01(q.astype(int), 203) * 0.2, 0, 1),
                       ['#3a3630', '#5a564c', '#7a7468', '#9a9284']), hint=1)
        s.put(jm & ((Y - SPRING) % 8 < 1), MORT, hint=1)
    # the sill
    sill = (np.abs(wrapdx(X, AX)) <= HALF + 8) & (Y >= SILL) & (Y < SILL + 5)
    s.put(sill, ramp((Y - SILL) / 5, ['#a09888', '#6a6458', '#3a362e']), hint=1)
    LX, LY = 222, 38
    # night: the wall falls into shadow away from the lamp, cool light from the arch
    # (towers r1: lighter and bluer, as the field's navy yard: the casemate is open to the same night)
    s.shade(wall, 1.0 - 0.15 * smooth(np.clip(np.abs(wrapdx(X, 200)) / 140, 0, 1)))
    s.shade(wall & (ell_d(LX, LY, 70, 60) < 1), ('#ffa040', 0.5 * smooth(1 - ell_d(LX, LY, 70, 60)) ** 1.2))
    s.shade(wall, ('#6070b0', 0.2 + 0.16 * smooth(1 - np.abs(wrapdx(X, AX - 20)) / (HALF + 50))))
    # ---- the view out: stars, the far curtain wall, the Argus tower and its beam
    if not dawn:
        stars(s, opening & (Y < 80), 204, density=0.012)
    far = opening & (Y >= 74 + 3 * (np.abs(wrapdx(X, 100)) // 8 % 2 == 0) * (X < 150))
    cren = opening & (Y >= 70) & (((X.astype(int) - 64) % 12) < 7) & (X < 150)
    s.put(far | cren, ramp(np.clip((Y - 70) / 22, 0, 1), ['#1a2036', '#121628']), hint=0)
    for wx in (84, 102, 124):
        s.put((np.abs(wrapdx(X, wx)) < 1) & (Y >= 82) & (Y < 85), '#f0c060', hint=0)
    TX = 162
    tower = opening & (np.abs(wrapdx(X, TX)) < 7 + (Y - 40) * 0.05) & (Y >= 40)
    s.put(tower, ramp(np.clip((wrapdx(X, TX) + 8) / 16, 0, 1), ['#2a3048', '#1a1e30', '#10121e']), hint=0)
    s.put(tower & ((Y.astype(int) - 40) % 10 < 1), '#0c0e18', hint=0)
    lamp = opening & (np.abs(wrapdx(X, TX)) < 6) & (Y >= 32) & (Y < 40)
    s.put(lamp, '#fff4c8', hint=0)
    s.put(lamp & ((X.astype(int) - TX) % 4 == 0), '#c8a050', hint=0)
    s.put(opening & (np.abs(wrapdx(X, TX)) < 4 - (Y - 31) * -0.6) & (Y >= 26) & (Y < 32), '#1a1e30', hint=0)
    s.put(opening & (np.abs(wrapdx(X, TX)) < 8) & (Y >= 40) & (Y < 42), '#3a405a', hint=0)
    s.shade(opening & (ell_d(TX, 36, 20, 14) < 1), ('#fff0c0', 0.35 * smooth(1 - ell_d(TX, 36, 20, 14))))
    if not dawn:
        sky_beam(s, TX - 4, 35, 40, 8, 52, 46, '#eef4ff', a=0.55, mask=opening & ~tower)
    # ---- iron: tie-plates on the piers, a gun port's iron shutter hook
    for px in (34, 222):
        plate = (np.abs(wrapdx(X, px)) < 7) & (Y >= 54) & (Y < 66)
        s.put(plate, ramp(np.clip(0.6 - (Y - 54) / 14, 0, 1), ['#16161c', '#2a2a34', '#4a4a58']), hint=2)
        for dx in (-4, 4):
            for dy in (57, 63):
                s.put((np.abs(wrapdx(X, px + dx)) < 1) & (np.abs(Y - dy) < 1), '#8a8a98', hint=2)
    # the vault overhead: a darker band with an iron tie-rod across
    s.shade(Y < 18, smooth(np.clip(Y / 18, 0, 1)) * 0.5 + 0.3)
    s.put((Y >= 12) & (Y < 14) & ~opening, '#1c1c24', hint=2)
    s.put((Y >= 12) & (Y < 13) & ~opening, '#4a4a58', hint=2)
    # ---- the lantern bracket on the right pier, lit
    s.put(line_mask([(240, 30), (LX, 30), (LX, LY - 6)], 2), '#1a1a20', hint=2)
    s.put(line_mask([(240, 40), (230, 30)], 1), '#1a1a20', hint=2)
    lan = (np.abs(wrapdx(X, LX)) < 4) & (Y >= LY - 5) & (Y < LY + 6)
    s.put(lan, '#ffe8a0', hint=2)
    s.put(lan & ((np.abs(wrapdx(X, LX)) > 2.8) | (np.abs(Y - LY) < 0.6)), '#2a2018', hint=2)
    s.put((np.abs(wrapdx(X, LX)) < 5 - (LY - 6 - Y)) & (Y < LY - 5) & (Y >= LY - 8), '#2a2018', hint=2)
    s.put((np.abs(wrapdx(X, LX)) < 5) & (Y >= LY + 6) & (Y < LY + 7), '#2a2018', hint=2)
    # ---- the floor: big flags, the gun's iron traverse rails
    fl = Y >= FL
    s.put(fl & (Y < FL + 3), ramp((Y - FL) / 3, ['#0e0a08', '#2a2420', '#3a342c']), hint=2)
    flagstones(s, FL + 3, ['#1a1c2c', '#262a3e', '#32384e', '#40465e', '#50566e'], 205, mortar='#10101c', hz=FL - 30, scale=0.9)
    p = persp(Y, FL - 30)
    # moonlight through the arch lying on the floor, lamplight on the right
    mw = np.maximum(1, HALF * (0.9 + (Y - FL) / 80))
    md = np.abs(wrapdx(X, AX - (Y - FL) * 0.5)) / mw
    s.shade(fl & (md < 1.3), ('#8a9ac8', 0.22 * (1 - p * 0.5) * smooth((1.3 - md) / 0.6)))
    s.shade(fl & (ell_d(LX - 10, FL + 18, 60, 22) < 1), ('#e09048', 0.14 * smooth(1 - ell_d(LX - 10, FL + 18, 60, 22))))
    # ---- the gun: an iron 24-pounder on a timber carriage, at the left pier
    gy = FL + 2
    car = poly_mask([(10, gy - 12), (54, gy - 16), (58, gy - 4), (8, gy - 2)], wrap=False)
    s.put(car, ramp(np.clip(0.3 + (vnoise((16, 4), 206, 2) - 0.5) * 0.4 + (gy - Y) / 30, 0, 1),
                    ['#1e120a', '#3a2414', '#5a3a1e', '#7a5228']), dith=0.3, hint=2)
    s.put(car & (np.abs(Y - (gy - 9 - (X - 10) * 0.08)) < 0.7), '#1a1a20', hint=2)   # iron strap
    for wx in (18, 48):                                # trucks (wheels)
        wd = ell_d(wx, gy - 3, 6, 6)
        s.put(wd < 1, ramp(np.clip(1 - ell_d(wx - 2, gy - 6, 8, 8), 0, 1), ['#140c08', '#3a2414', '#6a4626']), hint=2)
        s.put((wd < 1) & (wd > 0.8), '#0c0806', hint=2)
        s.put(wd < 0.25, '#4a4a58', hint=2)
    bar = line_mask([(14, gy - 16), (66, gy - 26)], 9, wrap=False) | (ell_d(14, gy - 16, 6, 6) < 1)
    bar |= line_mask([(64, gy - 26), (72, gy - 27.5)], 11, wrap=False)        # muzzle swell
    tb = np.clip(((Y - (gy - 16 - (X - 14) * 0.19)) + 5) / 10, 0, 1)        # across the barrel, 0 = top
    s.put(bar, ramp(np.clip(0.95 - tb * 1.1, 0, 1) ** 1.3, ['#0a0a0e', '#1e1e26', '#3a3a48', '#6a6a7c', '#a0a0b4']), hint=2)
    for t in (0.35, 0.7):                              # reinforce rings
        rx = 14 + 52 * t
        s.shade(bar & (np.abs(X - rx) < 1.2), 0.55)
    s.put((ell_d(73, gy - 27.5, 1.6, 4.4) < 1), '#050508', hint=2)          # the bore
    s.put(ell_d(10, gy - 15, 2.2, 2.2) < 1, '#2a2a34', hint=2)              # cascabel
    # shot piled beside it and a rammer against the wall
    for (bx_, by_) in ((64, gy + 2), (72, gy + 2), (80, gy + 2), (68, gy - 4), (76, gy - 4), (72, gy - 10)):
        b = ell_d(bx_, by_ - 3, 4, 4) < 1
        s.put(b, ramp(np.clip(1 - ell_d(bx_ - 1.5, by_ - 5, 5, 5), 0, 1), ['#0c0c10', '#2a2a34', '#5a5a6a', '#8a8a9c']), hint=2)
    s.put(line_mask([(58, 46), (62, FL - 14)], 2, wrap=False), '#4a3018', hint=2)   # rammer against the pier
    s.put(ell_d(57.5, 44, 2.5, 3.5) < 1, '#2a1c10', hint=2)
    # powder kegs on the right, in the lamplight
    for (kx, kb, kw, kh) in ((236, FL + 4, 10, 18), (216, FL + 2, 9, 15)):
        u = wrapdx(X, kx) / kw
        m = (np.abs(u) < 1 - 0.15 * ((Y - (kb - kh / 2)) / (kh / 2)) ** 2) & (Y >= kb - kh) & (Y < kb)
        s.put(m, ramp(np.clip(0.8 - np.abs(u - 0.3) * 0.7, 0, 1), ['#2a1a0c', '#5a3818', '#8a5a28', '#c08848']), dith=0.3, hint=2)
        for hy in (kb - kh + 3, kb - 3):
            s.put(m & (np.abs(Y - hy) < 1), '#1e1e24', hint=2)
    s.floor = FL
    s.calm_k = 0.5
    stage_light(s, 0.16, '#c8b8a0')
    return s


SCENES['fort'] = fort


# =====================================================================
# The Shoals by night: dry seabed under failing stars, Fort Corvane's rock
# and its lit lens far off on the horizon, mud and stranded kelp in front
# =====================================================================
def shoals():
    s = Scene('shoals')
    HZ = 92
    # (towers r1, style S4: a moonlit night, as light as the field's baked night on the Shoals)
    s.sky = [(0, '#161a2e'), (30, '#222a44'), (64, '#323c58'), (84, '#424c6a'), (HZ, '#505a74'),
             # below the horizon colour 0 is only seen in pools: the night sky, mirrored
             (HZ + 1, '#424e6c'), (112, '#323c58'), (140, '#242c48'), (223, '#1a2038')]
    sky = Y < HZ
    # a pale band of stars across the sky, and dark gaps where stars went out
    gaps = ((70, 18, 10), (150, 30, 8), (206, 12, 7), (24, 46, 7))
    gapk = np.ones((H, W))
    for (gx, gy, gr) in gaps:                       # soft holes in the haze where the stars went out
        gapk = np.minimum(gapk, smooth((ell_d(gx, gy, gr, gr * 0.8) - 0.7) / 0.6))
    band = smooth(1 - np.abs((Y - 20) - (X - 128) * -0.22) / 26) * gapk
    haze = sky & (band > 0.05)
    sl = s.sky_lines()
    s.put(haze & (band * vnoise((64, 16), 301, 4) > 0.22),
          mix(np.repeat(sl[:, None, :], W, 1), hexc('#4a5a88'), 0.26), dith=0.5, hint=0)
    st = stars(s, sky & (Y < HZ - 8), 302, density=0.008, gaps=gaps)
    dense = sky & (hash01(X.astype(int) * 5 + Y.astype(int) * 389, 303) > 1 - 0.03 * band) & (Y < HZ - 8)
    for (gx, gy, gr) in gaps:
        dense &= ell_d(gx, gy, gr, gr * 0.8) > 1
    s.put(dense & ~st, '#8890c0', hint=0)
    # the moon, high on the left (the key light): a cold disc and its halo
    MX, MY = 46, 22
    mh = ell_d(MX, MY, 22, 20)
    s.put(sky & (mh < 1), mix(np.repeat(sl[:, None, :], W, 1), hexc('#c8d0e8'), 0.35 * smooth(1 - mh) ** 1.6), dith=0.8, hint=0)
    s.put(ell_d(MX, MY, 6, 6) < 1, ramp(np.clip(1 - ell_d(MX - 2, MY - 2, 7, 7), 0, 1), ['#b8bcc8', '#e0e0e0', '#f8f4e8']), hint=0)
    s.put((ell_d(MX + 1.5, MY + 1, 1.6, 1.2) < 1) | (ell_d(MX - 2, MY + 2.5, 1.0, 0.8) < 1), '#a8acb8', hint=0)
    # ---- far off on the horizon: the fort's rock and the Argus's lit lens
    FX = 184
    rk = (Y < HZ + 1) & (Y >= HZ - 14 - 6 * smooth(1 - np.abs(wrapdx(X, FX)) / 26) + 3 * (vnoise((8, 4), 304, 2) - 0.5)) \
        & (np.abs(wrapdx(X, FX)) < 30 - (HZ - Y) * 0.5)
    s.put(rk, ramp(np.clip((wrapdx(X, FX) + 30) / 60 + (vnoise(6, 305, 2) - 0.5) * 0.3, 0, 1),
                   ['#1a2238', '#141a2c', '#0e1220']), dith=0.4, hint=0)
    walls = (np.abs(wrapdx(X, FX)) < 18) & (Y >= HZ - 25) & (Y < HZ - 14)
    walls &= ~((Y < HZ - 22) & (((X.astype(int) - FX) % 5) < 2))           # crenels
    s.put(walls, '#121828', hint=0)
    tw = (np.abs(wrapdx(X, FX + 4)) < 3.5) & (Y >= HZ - 40) & (Y < HZ - 22)
    s.put(tw, '#141a2c', hint=0)
    for wx, wy in ((FX - 12, HZ - 19), (FX - 4, HZ - 18), (FX + 11, HZ - 20)):
        s.put((np.abs(wrapdx(X, wx)) < 0.6) & (np.abs(Y - wy) < 0.6), '#e8b860', hint=0)
    LXp, LYp = FX + 4, HZ - 43
    halo = ell_d(LXp, LYp, 14, 12)
    s.put(sky & (halo < 1) & ~tw, mix(np.repeat(sl[:, None, :], W, 1), hexc('#fff0c0'), 0.4 * smooth(1 - halo) ** 1.5),
          dith=0.8, hint=0)
    s.put(ell_d(LXp, LYp, 2.5, 2.2) < 1, '#fffbe8', hint=0)
    s.put((ell_d(LXp, LYp, 4, 3.4) < 1) & (ell_d(LXp, LYp, 2.5, 2.2) >= 1), '#f8d070', hint=0)
    # its beam, very faint, sweeping out over the flats to the left
    sky_beam(s, LXp - 2, LYp, 0, HZ - 70, 0, HZ - 44, '#c8d8ff', a=0.26, mask=sky & (halo >= 0.6))
    s.band(0, HZ + 1, depth=3)
    # ---- the flats: mud running to the horizon, ripples, pools holding the stars
    fl = Y >= HZ
    p = persp(Y, HZ)
    z = 1 / (0.06 + p)
    rip = np.sin((X / (6 + p * 18) + vnoise((64, 8), 306, 3) * 6) * 0.9 + z * 1.6)
    mud = ramp(np.clip(0.18 + p * 0.38 + rip * 0.06 * (0.3 + p) + (vnoise((32, 6), 307, 3) - 0.5) * 0.25, 0, 1),
               ['#22263a', '#303444', '#3e4252', '#4e5060', '#62626c', '#767476'])
    s.put(fl, mud, dith=0.5, hint=1)
    # dried mud plates cracking open toward the front
    d1, d2, _ = voronoi_strip(HZ + 22, STAGE, 22, 313)
    with np.errstate(invalid='ignore'):
        crack = fl & np.isfinite(d1) & ((d2 - d1) < 0.3 + p * 1.2) & (vnoise((32, 8), 314, 2) > 0.38)
    s.shade(crack, 0.62)
    s.shade(fl & np.isfinite(d1) & ~crack & np.roll(crack, 1, 0), ('#6a5e54', 0.25))
    # moonless night: a cool wash on the far flats, the lens' glow on the mud under the rock
    s.shade(fl & (Y < HZ + 10), ('#3a4a6a', 0.4 * (1 - (Y - HZ) / 10)))
    s.shade(fl, ('#8a9ac8', 0.16))                                   # the moon on the mud
    s.shade(fl & (ell_d(FX, HZ + 2, 46, 8) < 1), ('#c8a070', 0.25 * smooth(1 - ell_d(FX, HZ + 2, 46, 8))))
    # pools of standing water, transparent (colour 0 shows the mirrored night)
    for (cx, cy, rx, sd) in ((56, 102, 22, 308), (150, 110, 30, 309), (224, 100, 14, 310), (100, 126, 26, 311),
                             (226, 130, 20, 312)):
        sc = 0.35 + p[int(cy), 0] * 0.6
        dd = ell_d(cx, cy, rx, rx * 0.16 * (0.6 + sc)) + (vnoise(8, sd, 2) - 0.5) * 0.35
        s.put((dd >= 1) & (dd < 1.18) & fl, '#3a3638', hint=1)
        s.put((dd >= 1.18) & (dd < 1.3) & fl & (Y < cy), '#0c0e14', hint=1)
        s.clear((dd < 1) & fl)
        refl = (dd < 1) & fl & (hash01(X.astype(int) * 7 + (2 * HZ - Y.astype(int)) * 263, 302) > 0.992)
        s.put(refl, '#a8b0d8', hint=1)
    # far reflection of the lens on a pool's edge
    s.put((np.abs(wrapdx(X, FX + 4)) < 0.8) & (Y >= HZ + 3) & (Y < HZ + 9) & (Y.astype(int) % 2 == 0), '#c8a868', hint=1)
    # Admiralty marker posts leading toward the fort
    for (mx, my, mh) in ((132, HZ + 4, 7), (110, HZ + 9, 11), (74, HZ + 17, 17)):
        post = (np.abs(wrapdx(X, mx)) < max(0.6, mh / 12)) & (Y >= my - mh) & (Y < my)
        s.put(post, '#1a1a20', hint=1)
        s.put((np.abs(wrapdx(X, mx + mh / 8)) < mh / 7) & (Y >= my - mh) & (Y < my - mh + mh / 4), '#6a2a2a', hint=1)
    # ---- front: rocks and stranded kelp
    def kelp(pts, w, cols, bladders=True, seed=0):
        m = line_mask(pts, w, wrap=False)
        s.put(m, cols[1], hint=2)
        s.put(m & ~np.roll(m, 1, 0), cols[2], hint=2)
        s.put(m & ~np.roll(m, -1, 0), cols[0], hint=2)
        if bladders:
            r = np.random.default_rng(seed)
            for (x, y) in pts[1:-1]:
                bx, by = x + r.uniform(-3, 3), y + r.uniform(-2, 2)
                s.put(ell_d(bx, by, 2.2, 1.8) < 1, cols[2], hint=2)
                s.put(ell_d(bx - 0.6, by - 0.6, 0.9, 0.8) < 1, cols[3], hint=2)
    KC = ['#141a0e', '#2a3418', '#46522a', '#7a8448']
    for (x0, y0, sd) in ((6, 158, 320), (30, 156, 321), (210, 157, 322), (238, 159, 323), (150, 160, 324)):
        r = np.random.default_rng(sd)
        pts = [(x0, y0)]
        for k in range(5):
            x, y = pts[-1]
            pts.append((x + r.uniform(4, 12) * (1 if sd % 2 else -1), y - r.uniform(1, 5)))
        kelp(pts, 3, KC, seed=sd)
        st_ = [(x0 + 2, y0), (x0 + 4 + r.uniform(-4, 4), y0 - 14), (x0 + r.uniform(-6, 6), y0 - 24)]
        kelp(st_, 2, KC, bladders=sd % 2 == 0, seed=sd + 1)
    for (rx_, ry_, rw, rh, sd) in ((20, 150, 16, 8, 330), (244, 146, 14, 9, 331), (186, 120, 8, 4, 332),
                                   (24, 112, 7, 3.5, 333)):
        m = (ell_d(rx_, ry_, rw, rh) + (vnoise(6, sd, 2) - 0.5) * 0.4 < 1) & (Y < ry_ + rh * 0.4)
        rock(s, m, sd, ['#0c0e14', '#1e2028', '#30323a', '#46464e', '#5a5a62'], hint=2, crack=False)
        s.shade(fl & (ell_d(rx_ + rw * 0.4, ry_ + rh * 0.4, rw * 1.1, rh * 0.4) < 1) & ~m, 0.6)
    # shells and a rib of old wreck timber half buried at the right
    for (x, y) in ((70, 146), (120, 150), (176, 140), (96, 134), (200, 152)):
        s.put(ell_d(x, y, 1.6, 1.0) < 1, '#8a8478', hint=2)
    rib = line_mask([(232, 122), (236, 108), (242, 100), (250, 98)], 3, wrap=False)
    s.put(rib, '#2a2018', hint=1)
    s.put(rib & ~np.roll(rib, 1, 1), '#4a3a28', hint=1)
    s.floor, s.outdoor = HZ, True
    s.calm_k = 0.5
    stage_light(s, 0.12, '#8a9ac8')
    return s


SCENES['shoals'] = shoals
