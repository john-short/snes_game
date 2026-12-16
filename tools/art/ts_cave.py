"""Cave tileset: sea caves (Gull Cave) and, with variant 'deep', seabed caverns.

The rock is an auto-tiling terrain 'rock': a dark ceiling mass seen from
above. The map compiler turns a rock cell with open floor below it into a
two-cell wall face ('rock_face2' over 'rock_face', with '_l'/'_r'/'_lr'
rounded ends) and shades the floor at its foot ('floor' -> 'floor_sh').

Palettes
  1 rock     ceiling mass, wet blue-grey rock faces, lit lips, barnacles
  2 floor    teal-grey sand, damp patches, driftwood, shells
  3 water    tide pools: dark rim, shallow band, deep centre, shimmer (cycled)
  4 misc     kelp, mussels, sea glass, lantern junk (glints cycled)
  5 light    daylight at the cave mouth, lantern shrine glow
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol, value_noise  # noqa: E402
from tileset import Tileset, terrain_quadrants, SOLID, WATER, DOOR, ENCOUNT  # noqa: E402
import artkit as K  # noqa: E402
import stamps as S  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


def _warm(pal, hue=0.09, mix=0.55, gain=1.18, sat=1.1):
    """Pull colours toward a warm sandy hue and brighten them (tide-pool floor)."""
    import colorsys
    out = [pal[0]]
    for (r, g, b) in pal[1:]:
        h, sv, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        dh = ((hue - h + 0.5) % 1.0) - 0.5
        h = (h + dh * mix) % 1.0
        r2, g2, b2 = colorsys.hsv_to_rgb(h, min(1, sv * sat), min(1, v * gain))
        out.append((int(r2 * 255), int(g2 * 255), int(b2 * 255)))
    return out


def palettes(variant):
    if variant == 'tide':                     # floor 1: daylight through the cracks, sandy and green
        rock, floor, water, misc, light = palettes('sea')
        # early-art r2 / towers sweep: floor 1 fights on the `cave` backdrop
        # (cool teal rock, sea-glass water), so the daylight here is sea-lit
        # teal stone with only a hint of sand, not mossy olive
        rock = _warm(rock, hue=0.47, mix=0.25, gain=1.16, sat=1.2)
        fw = _warm(floor, hue=0.44, mix=0.35, gain=1.2, sat=1.3)
        fs = _warm(floor, hue=0.10, mix=0.2, gain=1.15)      # driftwood, shells, bone keep their own hues
        floor = [fs[i] if 8 <= i <= 13 else fw[i] for i in range(16)]
        water = _warm(water, hue=0.48, mix=0.3, gain=1.15)
        return _match_wf(rock, floor, water, misc, light)
    if variant == 'sea':
        rock = H('#06090c', '#0c1418', '#14222a', '#1e323a', '#2c4650', '#3e5c66', '#557880',
                 '#7096 98'.replace(' ', ''), '#9cbcb8', '#cfe6de', '#d8d0bc', '#a49c8a', '#2a3a34', '#3c5444', '#0a1014')
        floor = H('#0c1214', '#1e2a2a', '#283836', '#334542', '#3f534e', '#4e6460', '#647a70',
                  '#4a3a2a', '#6c563a', '#94784e', '#c87c8c', '#f0b4bc', '#e8e0cc', '#24302e', '#b0b8a0')
        water = H('#0a1418', '#163038', '#1c4450', '#245a68', '#2e7484', '#14283c', '#1a3a56',
                  '#4aa0b0', '#7cc8d0', '#c0eeee', '#eefcfc', '#283836', '#334542', '#1e2a2a', '#3f534e')
        misc = H('#080c0e', '#1e4a2a', '#2e6a36', '#4c8c44', '#1a2030', '#3a4660', '#2a8c8c', '#5cc4bc',
                 '#a8f0e4', '#6a4a1e', '#b08a3a', '#f0d070', '#fff4c0', '#4a7a5a', '#a03a2a')
        light = H('#0c0c10', '#4a4230', '#8a7a50', '#c8b480', '#f0e0b0', '#fff8e0', '#e09040',
                  '#f8c060', '#fff0a0', '#30383c', '#50585c', '#80888c', '#000000', '#000000', '#000000')
    else:  # 'deep': colder, violet seabed caverns
        rock = H('#04060c', '#0a0e18', '#121a2a', '#1c263a', '#283450', '#384868', '#4c6084',
                 '#6a7ca4', '#94a4cc', '#c4d0f0', '#c8c0d8', '#908aa0', '#2a2a44', '#3c3c5c', '#080c14')
        floor = H('#080a10', '#222838', '#2e3648', '#3c465a', '#4e5a70', '#647088', '#7e8aa0',
                  '#3c3024', '#5c4c38', '#84704c', '#8c64d8', '#d0b4ff', '#d8d8e8', '#1a1e2a', '#a0a8c0')
        water = H('#06080e', '#0e1e34', '#142c4c', '#1c3e66', '#285484', '#0a1a30', '#102848',
                  '#3a74a4', '#6aa4d0', '#b0d8f0', '#e8f4fc', '#2e3648', '#3c465a', '#222838', '#4e5a70')
        misc = H('#04060c', '#1c3c4c', '#2c5c64', '#4c8c88', '#18182c', '#30304c', '#5a3c9c', '#8c64d8',
                 '#d0b4ff', '#5c4c38', '#a08850', '#f0d878', '#fffbe0', '#3c6c8c', '#8c2a3a')
        light = H('#06060c', '#2a2a40', '#4a4a70', '#8080b0', '#c0c0e0', '#f0f0ff', '#8060c0',
                  '#b090f0', '#e0d0ff', '#20242c', '#40444c', '#70747c', '#000000', '#000000', '#000000')
    # early-art r5: one sea-cave ramp across the floors (teal -> green-black -> slate -> lavender read
    # as four caves): the depths keep the sea ramp, a little colder and darker; only the crystals
    # and lamp light (misc, light) keep their violet
    if variant == 'deep':
        srock, sfloor, swater, _, _ = palettes('sea')
        rock = _warm(srock, hue=0.53, mix=0.3, gain=0.9, sat=1.0)
        fd = _warm(sfloor, hue=0.53, mix=0.3, gain=0.9, sat=1.0)
        floor = [sfloor[i] if 8 <= i <= 13 else fd[i] for i in range(16)]
        water = _warm(swater, hue=0.56, mix=0.3, gain=0.92, sat=1.0)
    return _match_wf(rock, floor, water, misc, light)


def _match_wf(rock, floor, water, misc, light):
    """Copy the four lightest floor shades into palette 3's floor slots (WF),
    so floor drawn in the water palette (pool edges, painted pools) matches the
    real floor exactly: no visible cell squares around a pool."""
    water = list(water)
    for wf, fl in zip((14, 12, 13, 15), (4, 5, 6, 7)):     # WF[0..3] <- FL[2..5]
        water[wf] = floor[fl]
    water[5], water[11] = floor[9], floor[10]                 # WD: driftwood for the lake's bridge
    return rock, floor, water, misc, light


# slots
R_OUT, CEIL, CEIL2 = P(1, 1), P(1, 2), P(1, 3)
RK = [P(1, 4), P(1, 5), P(1, 6), P(1, 7), P(1, 8)]      # face dark .. light
LIP, SHEEN = P(1, 9), P(1, 10)
BARN = [P(1, 12), P(1, 11)]                              # barnacle shade, light
ALGAE = [P(1, 13), P(1, 14)]
VOID = P(1, 15)
HOLE = P(2, 1)

F_OUT = P(2, 1)
FL = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6), P(2, 7)]   # damp dark .. dry light
DRIFT = [P(2, 8), P(2, 9), P(2, 10)]
SHELL = [P(2, 11), P(2, 12)]
BONE, F_SH, F_PALE = P(2, 13), P(2, 14), P(2, 15)

W_RIM, W_SH1, W_SH2, W_MID, W_DEEP1, W_DEEP2 = P(3, 1), P(3, 2), P(3, 3), P(3, 4), P(3, 6), P(3, 7)
SHIM = [P(3, 8), P(3, 9), P(3, 10)]                     # cycled
WD = [P(3, 5), P(3, 11)]                                # driftwood in palette 3 (bridge)
WF = [P(3, 14), P(3, 12), P(3, 13), P(3, 15)]            # floor tones inside palette 3 (pool edges)

M_OUT = P(4, 1)
KELP = [P(4, 2), P(4, 3), P(4, 4)]
MUSSEL = [P(4, 5), P(4, 6)]
GLASS = [P(4, 7), P(4, 8), P(4, 9)]
BRASS = [P(4, 10), P(4, 11), P(4, 12), P(4, 13)]         # 11-13 cycled (glints)
BOTTLE, RUST = P(4, 14), P(4, 15)

DAY = [P(5, 2), P(5, 3), P(5, 4), P(5, 5), P(5, 6)]
FLAME = [P(5, 7), P(5, 8), P(5, 9)]
IRON = [P(5, 10), P(5, 11), P(5, 12)]


def floor_tex(seed, damp=0.0):
    c = K.tex(16, 16, [FL[1], FL[2], FL[3], FL[3], FL[4]], scale=6, seed=seed, contrast=0.75, bias=-damp)
    r = random.Random(seed)
    for _ in range(4):                       # grit
        x, y = r.randrange(16), r.randrange(16)
        c.set(x, y, FL[5] if r.random() < 0.5 else FL[1])
    return c


def ceiling_tex(seed):
    """The rock mass seen from above: near-black and almost flat, so the void
    shows no 16-px noise period (a few dark pits, no light specks: ts.void)."""
    c = Canvas(16, 16, CEIL)
    r = random.Random(seed)
    for _ in range(3):
        x, y = r.randrange(16), r.randrange(16)
        c.set(x, y, CEIL2 if r.random() < 0.5 else VOID)
    return c


def floor_block(seed):
    """A 32-px floor block (low contrast, no motif). Maps lay it in 2x2-cell
    blocks, each in one of four flips (ch1.floor_blocks), so the floor has no
    16-px lattice. Returns {(flip, qx, qy): 16x16 canvas}."""
    # one base tone with soft darker hollows and random grit (no ordered
    # dither: bayer crosses read as a printed motif; no hard noise contours:
    # mirrored blocks turn them into glyphs)
    nz = value_noise(32, 32, 16, seed)
    rj = random.Random(seed + 2)
    b = Canvas(32, 32, FL[3])
    for y in range(32):
        for x in range(32):
            p = rj.random()
            dark = max(0.0, 0.42 - nz[y][x]) * 1.6         # 0 .. ~0.7 inside the hollows
            if p < 0.05 + dark * 0.5:
                b.px[y][x] = FL[2]
            elif p > 0.95:
                b.px[y][x] = FL[4]
            elif p > 0.993:
                b.px[y][x] = FL[5]
    out = {}
    for f in range(4):
        bf = b.flip_h() if f & 1 else b
        bf = bf.flip_v() if f & 2 else bf
        for qy in range(2):
            for qx in range(2):
                out[(f, qx, qy)] = bf.sub(qx * 16, qy * 16, 16, 16)
    return out


FACE_KINDS = ('fold', 'crack', 'slab', 'recess')


def face_body(kind, seed):
    """One two-cell wall face column (16x32) of rock. Four kinds, so a wall is
    not a fence of identical slats: 'fold' (irregular vertical folds), 'crack'
    (a smooth mass split by a jagged crack), 'slab' (a broad smooth face with
    soft strata) and 'recess' (a dark hollow with a drip stain below it).
    The top lip is ragged (2-6 px of ceiling over the face) but always 3 px at
    the column's edges, so any two kinds join seamlessly."""
    r = random.Random(seed * 31 + FACE_KINDS.index(kind) * 7)
    c = Canvas(16, 32)
    ln = value_noise(16, 1, 4, seed + 11 * FACE_KINDS.index(kind))[0]
    top = [3 if x in (0, 15) else (3 if x in (1, 14) else 2 + int(4.99 * ln[x])) for x in range(16)]
    # base tone 0..4 per pixel
    v = [[2.0] * 16 for _ in range(32)]
    if kind == 'fold':
        xs, x = [], -r.randrange(0, 3)
        while x < 16:
            w = r.choice((3, 4, 4, 5, 6))
            xs.append((x, w))
            x += w
        for y in range(32):
            sway = int(1.3 * math.sin(y * 0.21 + seed))       # folds lean a little
            for x in range(16):
                for (x0, w) in xs:
                    if x0 <= x - sway < x0 + w:
                        t = (x - sway - x0) / w
                        v[y][x] = 3.4 - t * 3.0
    elif kind == 'crack':
        cx = r.randrange(5, 11)
        path = []
        for y in range(32):
            cx += r.choice((-1, 0, 0, 1))
            cx = max(3, min(12, cx))
            path.append(cx)
        for y in range(32):
            for x in range(16):
                dx = x - path[y]
                v[y][x] = 2.6 - 0.08 * abs(dx) + (0.6 if dx == 1 else 0) + (0.9 if dx == 2 else 0)
                if dx == 0:
                    v[y][x] = -1
                elif dx == -1:
                    v[y][x] = 0.4
    elif kind == 'slab':
        n = value_noise(16, 32, 8, seed + 5)
        for y in range(32):
            for x in range(16):
                v[y][x] = 3.0 - y / 16 + (n[y][x] - 0.5) * 1.4
        for y0 in (r.randrange(10, 14), r.randrange(19, 23)):   # soft strata, not at a shared height
            for x in range(16):
                yy = y0 + int(1.5 * math.sin(x * 0.45 + seed))
                if 0 <= yy < 32:
                    v[yy][x] = 0.6
                    if yy > 0:
                        v[yy - 1][x] = 3.6
    else:  # recess: an irregular shallow hollow, wider than tall, with a thin drip stain
        hx, hy = r.uniform(5, 11), r.uniform(10, 17)
        hrx, hry = r.uniform(4, 6), r.uniform(2.5, 4)
        n = value_noise(16, 32, 4, seed + 9)
        for y in range(32):
            for x in range(16):
                d = ((x - hx) / hrx) ** 2 + ((y - hy) / hry) ** 2 + (n[y][x] - 0.5) * 0.9
                if d < 1:
                    v[y][x] = 0.8 + 1.6 * d + (0.6 if x > hx + 1 else 0)
                else:
                    v[y][x] = 2.7 - 0.1 * abs(x - hx) + (n[y][x] - 0.5)
        dx0 = int(hx) + r.choice((-1, 1))
        for y in range(int(hy + hry) - 1, 29):              # drip stain, wandering a pixel
            v[y][dx0 + (y // 6) % 2] = min(v[y][dx0 + (y // 6) % 2], 1.2)
    for y in range(32):
        for x in range(16):
            t = v[y][x] + (0.5 if y < 8 else 0) - (0.9 if y > 24 else 0)
            t += (K.bayer(x, y) - 0.5) * 0.9
            c.px[y][x] = R_OUT if t < -0.5 else RK[max(0, min(4, int(t)))]
    # wet sheen: a few irregular streaks on lit rock
    for _ in range(r.randrange(1, 4)):
        x = r.randrange(1, 15)
        for y in range(r.randrange(7, 12), r.randrange(16, 24), 2):
            if c.get(x, y) in (RK[3], RK[4]):
                c.set(x, y, SHEEN)
    # ragged lit lip
    for x in range(16):
        for y in range(top[x]):
            c.set(x, y, CEIL)
        c.set(x, top[x], LIP)
        c.set(x, top[x] + 1, RK[4] if c.get(x, top[x] + 1) != R_OUT else R_OUT)
    c.hline(0, 30, 16, RK[0]); c.hline(0, 31, 16, R_OUT)
    # barnacles and algae along the old tide line, sparse and irregular
    for _ in range(r.randrange(2, 6)):
        x, y = r.randrange(1, 15), r.randrange(23, 29)
        c.set(x, y, BARN[1]); c.set(x + 1, y, BARN[0]); c.set(x, y + 1, BARN[0])
    for x in range(16):
        if r.random() < 0.3:
            c.set(x, 29 - (x * 5 + seed) % 2, ALGAE[r.randrange(2)])
    return c


def round_ends(c, le, re_):
    """Round the face off where the wall meets open floor at its side."""
    c = c.copy()
    for side, on in (('l', le), ('r', re_)):
        if not on:
            continue
        for y in range(32):
            w = 3 if y < 22 else 3 + (y - 22) // 2
            for i in range(w):
                x = i if side == 'l' else 15 - i
                c.px[y][x] = 0
            x = w if side == 'l' else 15 - w
            c.set(x, y, R_OUT)
    return c


def face_col(rows, le, re_, seed, kind='fold'):
    return round_ends(face_body(kind, seed), le, re_)


# wall face variants: four kinds plus mirrored folds and cracks (flips cost no tiles)
FACE_VARIANTS = [('fold', 3, False), ('crack', 4, False), ('slab', 5, False), ('recess', 6, False),
                 ('fold', 7, True), ('crack', 8, True)]


def build_cave(name='cave', variant='sea', outdir=None):
    ts = Tileset(name)
    for i, pal in enumerate(palettes(variant), 1):
        ts.palette(i, pal)
    ts.cycle(3, 8, 3, 10)        # pool shimmer
    ts.cycle(4, 11, 3, 17)       # glints on the Hermit King's hoard
    ts.cycle(5, 7, 3, 6)         # shrine flame

    fblock = floor_block(1)
    floor = fblock[(0, 0, 0)]
    ts.add('void', Canvas(16, 16, VOID), attr=SOLID)
    ts.add('floor', floor)
    ts.add('floor2', floor_tex(5, 0.15))
    ts.add('floor3', floor_tex(9, -0.1))
    ts.add('floor_enc', floor, attr=ENCOUNT)

    def shade(fl):
        sh = fl.copy()
        for y in range(6):
            for x in range(16):
                if y < 3 or K.bayer(x, y) > (y - 3) / 3:
                    sh.px[y][x] = F_SH
        return sh
    ts.add('floor_sh', shade(floor))
    shadows = {}
    for (f, qx, qy), cv in fblock.items():
        nm = f'fb{f}{qx}{qy}'
        ts.add(nm, cv)
        ts.add(nm + '_sh', shade(cv))
        shadows[nm] = nm + '_sh'
    damp = K.tex(16, 16, [FL[0], FL[1], FL[1], FL[2]], scale=6, seed=4, contrast=0.6)
    ts.add_terrain('damp', K.soft_quadrants(damp, floor, depth=3, radius=7, soft=3.0, wobble=3.0, seed=5))
    pebbles = floor_tex(13)
    r = random.Random(4)
    for _ in range(6):
        x, y = r.randrange(2, 14), r.randrange(2, 14)
        pebbles.ellipse(x, y, 1.4, 1.0, FL[1]); pebbles.set(x - 1, y - 1, FL[5])
    ts.add('pebbles', pebbles)
    # damp hollows: noise blobs painted on BG1 over the floor (transparent
    # outside, dithered edge), so they are not cell-aligned rectangles
    for nm, (cw, ch, lobes, sd) in {'damp_a': (3, 2, [(1.5, 1.0, 1.35, 0.8), (2.2, 1.2, 0.7, 0.6)], 31),
                                    'damp_b': (2, 2, [(1.0, 1.0, 0.85, 0.75)], 32),
                                    'damp_c': (4, 3, [(1.6, 1.3, 1.3, 1.0), (2.7, 1.8, 1.2, 0.9)], 33)}.items():
        w, h = cw * 16, ch * 16
        mk = S.blob_mask(w, h, [(a * 16, b * 16, c * 16, e * 16) for a, b, c, e in lobes], sd, 0.5)
        dd = S.signed_dist(mk)
        dt = K.tex(w, h, [FL[0], FL[1], FL[1], FL[2]], scale=6, seed=sd, contrast=0.7)
        cv = Canvas(w, h)
        for y in range(h):
            for x in range(w):
                if dd[y][x] > 0 and (dd[y][x] > 4 or K.bayer(x, y) < dd[y][x] / 4.5):
                    cv.px[y][x] = dt.px[y][x] if dd[y][x] > 2 else FL[2]
        ts.add_picture(nm, cv, attrs=['.' * cw] * ch, base='floor')
    # dry shelves (early-art r2): the high ground away from the pools, painted
    # whole like the damp hollows (a 16-px terrain tile laid in a region reads
    # as a lattice): the dark hollows of the floor grain filled in, paler grit
    # in soft clusters, a 2-px checker band at the edge
    for nm, (cw, ch, lobes, sd) in {'dry_a': (5, 3, [(1.6, 1.5, 1.5, 1.1), (3.2, 1.4, 1.7, 1.2)], 51),
                                    'dry_b': (4, 3, [(2.0, 1.5, 1.8, 1.3)], 52),
                                    'dry_c': (3, 2, [(1.5, 1.0, 1.35, 0.85)], 53)}.items():
        w, h = cw * 16, ch * 16
        mk = S.blob_mask(w, h, [(a * 16, b * 16, c * 16, e * 16) for a, b, c, e in lobes], sd, 0.45)
        dd = S.signed_dist(mk)
        nz = value_noise(w, h, 7, sd + 3, wrap=False)
        rr = random.Random(sd)
        cv = Canvas(w, h)
        for y in range(h):
            for x in range(w):
                if dd[y][x] > 0 and (dd[y][x] > 2 or K.cheq(x, y) < dd[y][x] / 2.5):
                    v = nz[y][x] + rr.random() * 0.25
                    cv.px[y][x] = FL[4] if v > 0.66 - min(dd[y][x], 10) * 0.02 else FL[3]
        ts.add_picture(nm, cv, attrs=['.' * cw] * ch, base='floor')

    # ceiling mass (the rock seen from above) and its two-cell faces
    ceil = ceiling_tex(2)
    # the rock mass's open edges (the south rims above a floor, the sides) get
    # a lit lip and a dark band of rock just outside it, outlined: a ledge with
    # some height instead of a flat cut-out (art review r3 G6)
    lip_band = K.tex(16, 16, [R_OUT, RK[0], RK[0], RK[1]], scale=3, seed=12, contrast=1.2)
    rq = K.soft_quadrants(ceil, Canvas(16, 16), depth=3, radius=4, soft=0.8, edge=RK[1],
                          edge2=RK[0], seed=6, wobble=2.6, rim=lip_band, rim_w=3.0, rim_out=R_OUT)
    # art review r4 G6: every stair corner of the rim (2:1, 1:2, a slant meeting
    # a straight edge) is a full-cell 45-degree chamfer (the dout/dh/dv pieces,
    # mapc's optional corner cases), so the floor edge never steps at a right angle
    for c in ('s2out', 's1out', 'dhout_a', 'dhout_b'):
        rq[c], rq[c + '_h'], rq[c + '_v'] = rq['dout'], rq['dh'], rq['dv']
    ts.add_terrain('rock', rq,
                   attr=SOLID, upper=True, pri=False, base='floor')
    for sfx, le, re_ in (('', 0, 0), ('_l', 1, 0), ('_r', 0, 1), ('_lr', 1, 1)):
        for vi, (kind, sd, flip) in enumerate(FACE_VARIANTS):
            body = face_body(kind, sd)
            fc = round_ends(body.flip_h() if flip else body, le, re_)
            vs = f'@{vi}' if vi else ''
            top = ceil.copy()
            top.blit(fc.sub(0, 0, 16, 16), 0, 0)
            ts.add('rock_face2' + sfx + vs, top, attr=SOLID)
            # the lower half is an overlay so its rounded ends show the floor
            ts.add('rock_face' + sfx + vs, floor, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False,
                   base='floor')
    # 45-degree walls (mapc.diagonal_faces): the same rock as the straight
    # faces, sheared (columns stay vertical), so a slanted wall is not a
    # shingled roof gable; the floor shows through colour 0
    for i, c in enumerate(K.diag_faces(face_body('slab', 9), ceil)):
        ts.add(f'rock_dl{i + 1}', floor, upper=c, attr=SOLID, upper_pri=False, base='floor')
        ts.add(f'rock_dr{i + 1}', floor, upper=c.flip_h(), attr=SOLID, upper_pri=False, base='floor')
    ts.void = [CEIL, CEIL2, VOID]
    ts.shadows = {'floor': 'floor_sh', 'floor2': 'floor_sh', 'floor3': 'floor_sh', 'pebbles': 'floor_sh',
                  'floor_enc': 'floor_sh', **shadows}
    ts.canon = {'floor2': 'floor', 'floor3': 'floor', 'pebbles': 'floor', 'floor_sh': 'floor', 'damp': 'floor',
                **{k: 'floor' for k in shadows}, **{v: 'floor' for v in shadows.values()}}

    # ---- tide pools (palette 3): rim, shallow band, deep centre, shimmer ----
    def pool_tex(seed):
        c = K.tex(16, 16, [W_DEEP1, W_DEEP2, W_DEEP2, W_MID], scale=6, seed=seed, contrast=0.8)
        rr = random.Random(seed)
        for _ in range(5):
            x, y = rr.randrange(15), rr.randrange(16)
            c.set(x, y, SHIM[rr.randrange(3)]); c.set(x + 1, y, SHIM[(rr.randrange(3))])
        return c
    fb32 = Canvas(32, 32)
    for (f, qx, qy), cv in fblock.items():
        if f == 0:
            fb32.blit(cv, qx * 16, qy * 16)
    wmap = {FL[0]: WF[0], FL[1]: WF[0], FL[2]: WF[0], FL[3]: WF[1], FL[4]: WF[2], FL[5]: WF[3]}
    wfloor = floor.copy().replace(wmap)
    wblock = fb32.copy().replace(wmap)          # stamps sample it at 32-px parity
    pq = K.soft_quadrants(pool_tex(2), wfloor, depth=4, radius=5, soft=1.0, edge=W_RIM, edge2=W_SH1, seed=8)
    # a lighter shallow band inside the rim
    for case, cv in pq.items():
        src = cv.copy()
        for y in range(16):
            for x in range(16):
                if src.px[y][x] in (W_DEEP1, W_DEEP2, W_MID):
                    near = any(src.get(x + dx, y + dy) == W_SH1 for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2))
                    if near:
                        cv.px[y][x] = W_SH2 if (x + y) % 3 else SHIM[(x // 2) % 3]
    ts.add_terrain('pool', pq, attr=SOLID | WATER)
    # painted tide pools (stamps.py): name -> (cells w, h, lobes, seed); the 'pool' terrain stays for
    # the bridged hall, whose bridge tiles sit on it
    wrim = wfloor.copy().replace({WF[3]: WF[2], WF[2]: WF[1]})
    for nm, (cw, ch, lobes, sd) in {
            'pools_a': (5, 3, [(2.5, 1.5, 2.1, 1.0), (1.5, 1.7, 1.0, 0.7)], 4),
            'pools_b': (4, 3, [(2.0, 1.5, 1.6, 1.1)], 7),
            'pools_c': (6, 5, [(3.0, 2.4, 2.5, 1.9), (4.3, 1.6, 1.2, 1.0), (1.8, 3.4, 1.2, 0.9)], 11)}.items():
        cv, mask = S.water_stamp(cw, ch, lobes, sd, pool_tex(sd), wfloor, wrim, W_RIM, W_SH1, W_SH2,
                                 sparkle=tuple(SHIM), rim_w=3.0, shallow_w=3.0)
        ts.add_picture(nm, Canvas(cv.w, cv.h), attrs=S.cell_attrs(mask, cw, ch, 'w', 'e', frac=0.25), ground=cv)
    # the flooded hall's lake (gull_2): two lobes offset like an S, pinched to
    # a narrows in row 4 where a plank bridge crosses (painted into the stamp)
    LW, LH, BR = 13, 9, 4
    cv, mask = S.water_stamp(LW, LH, [(4.4, 2.0, 4.2, 1.8), (8.5, 7.0, 4.3, 1.8), (6.4, 4.5, 1.9, 1.4),
                                      (2.2, 2.9, 1.6, 1.2), (10.9, 6.0, 1.7, 1.3)], 21, pool_tex(21), wblock,
                             wblock.copy().replace({WF[3]: WF[2], WF[2]: WF[1]}), W_RIM, W_SH1, W_SH2,
                             sparkle=tuple(SHIM), rim_w=3.0, shallow_w=3.5, amp=0.45)
    attrs = [list(r) for r in S.cell_attrs(mask, LW, LH, 'w', '.', frac=0.25)]
    wet = [x for x in range(LW) if attrs[BR][x] == 'w']
    bx0, bx1 = (min(wet) - 1) * 16 + 6, (max(wet) + 2) * 16 - 6       # planks rest on both shores
    y0 = BR * 16
    for x in range(bx0, bx1):
        for y in range(y0 + 13, y0 + 16):           # the bridge's shadow on the water
            if mask[y][x] and (x + y) % 2 == 0:
                cv.px[y][x] = W_RIM
        for y in range(y0 + 3, y0 + 12):
            k = (x - bx0) % 5
            cv.px[y][x] = W_RIM if k == 0 else WD[1] if k == 1 else WD[0]
        cv.px[y0 + 2][x] = W_RIM; cv.px[y0 + 12][x] = W_RIM
    for x in range(bx0, bx1, 16):                   # rope posts
        for px in (x, min(bx1 - 1, x + 11)):
            cv.px[y0 + 12][px] = WD[0]; cv.px[y0 + 13][px] = WD[0]
    for x in range(LW):
        if bx0 // 16 <= x <= (bx1 - 1) // 16:
            attrs[BR][x] = '.'
    ts.add_picture('lake', Canvas(cv.w, cv.h), attrs=[''.join(r) for r in attrs], ground=cv)
    ts.add('deep', pool_tex(4), attr=SOLID | WATER)
    # rope bridge with posts and its shadow on the water
    deep = pool_tex(6)
    bh = deep.copy()
    for y in range(13, 16):
        for x in range(16):
            if (x + y) % 2 == 0:
                bh.px[y][x] = W_RIM
    bridge = Canvas(16, 16)
    bridge.rect(0, 3, 16, 9, DRIFT[1])
    for x in range(0, 16, 4):
        bridge.vline(x, 3, 9, DRIFT[0]); bridge.vline(x + 1, 3, 9, DRIFT[2])
    bridge.hline(0, 2, 16, F_OUT); bridge.hline(0, 12, 16, F_OUT)
    bridge.vline(2, 12, 3, DRIFT[0]); bridge.vline(13, 12, 3, DRIFT[0])
    ts.add('bridge_h', bh, upper=bridge, attr=0, upper_pri=False)
    bv = deep.copy()
    bridge_v = Canvas(16, 16)
    bridge_v.rect(3, 0, 10, 16, DRIFT[1])
    for y in range(0, 16, 4):
        bridge_v.hline(3, y, 10, DRIFT[0]); bridge_v.hline(3, y + 1, 10, DRIFT[2])
    bridge_v.vline(2, 0, 16, F_OUT); bridge_v.vline(13, 0, 16, F_OUT)
    for y in range(16):
        bv.set(14, y, W_RIM); bv.set(15, y, W_RIM if y % 2 else bv.get(15, y))
    ts.add('bridge_v', bv, upper=bridge_v, attr=0, upper_pri=False)

    # ---- props (overlays on the floor) ----
    def prop(nm, draw, attr=SOLID, pal_out=M_OUT, shadow=True):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(pal_out)
        if shadow:
            K.drop_shadow(cv, None, pal_out)
        ts.add(nm, floor, upper=cv, attr=attr, upper_pri=False, base='floor')

    def shells(cv):
        for (x, y) in ((4, 5), (11, 9), (6, 12)):
            cv.ellipse(x, y, 2, 1.5, SHELL[0]); cv.set(x, y - 1, SHELL[1]); cv.set(x - 1, y, SHELL[1])
        cv.set(13, 4, BONE); cv.set(12, 4, BONE)
    prop('shells', shells, attr=0, pal_out=F_OUT, shadow=False)

    def drift(cv):
        cv.line(1, 11, 14, 6, DRIFT[1]); cv.line(1, 12, 14, 7, DRIFT[0]); cv.line(2, 10, 13, 6, DRIFT[2])
        cv.line(9, 8, 12, 12, DRIFT[1])
    prop('driftwood', drift, attr=0, pal_out=F_OUT)

    def kelp(cv):
        for x0 in (4, 9, 12):
            for y in range(3, 15):
                cv.set(x0 + int(1.5 * math.sin(y * 0.7 + x0)), y, KELP[1] if y % 3 else KELP[2])
                if y > 8:
                    cv.set(x0 + 1 + int(1.5 * math.sin(y * 0.7 + x0)), y, KELP[0])
    prop('kelp', kelp, attr=0)

    def mussels(cv):
        rr = random.Random(6)
        for _ in range(10):
            x, y = rr.randrange(2, 13), rr.randrange(5, 14)
            cv.set(x, y, MUSSEL[0]); cv.set(x + 1, y, MUSSEL[1]); cv.set(x, y + 1, MUSSEL[0])
    prop('mussels', mussels, attr=0)

    def bottle(cv):
        cv.line(4, 11, 10, 6, BOTTLE); cv.line(4, 12, 10, 7, BOTTLE); cv.line(5, 12, 11, 7, KELP[0])
        cv.line(10, 6, 12, 4, BOTTLE); cv.set(6, 9, GLASS[2])
        cv.ellipse(12, 12, 1.5, 1, GLASS[1])
    prop('bottle', bottle, attr=0)

    def junk(cv):                           # lantern junk the Hermit King dropped
        cv.rect(4, 6, 6, 7, BRASS[0]); cv.rect(5, 7, 4, 5, GLASS[0]); cv.hline(4, 5, 6, BRASS[1])
        cv.line(5, 4, 7, 2, BRASS[1]); cv.line(8, 4, 7, 2, BRASS[1]); cv.set(6, 8, BRASS[3])
        cv.ellipse(12, 12, 2, 1.5, RUST)
    prop('junk', junk, attr=0)

    def crystal(cv):                        # sea glass cluster
        for (x, h, w) in ((4, 9, 3), (8, 13, 4), (12, 7, 3)):
            for y in range(16 - h, 15):
                t = (y - (16 - h)) / h
                ww = max(1, int(w * min(1, t * 2.5)))
                for xx in range(x - ww // 2, x - ww // 2 + ww):
                    cv.set(xx, y, GLASS[0] if xx >= x else GLASS[1])
            cv.set(x - 1, 16 - h + 2, GLASS[2])
    prop('crystal', crystal)

    def spire(cv):                          # barnacled rock spire (was stalagmite)
        for y in range(2, 15):
            hw = (y - 1) * 0.42
            for x in range(int(8 - hw), int(8 + hw) + 1):
                cv.set(x, y, RK[3] if x < 8 else RK[1])
        cv.set(7, 6, BARN[1]); cv.set(9, 10, BARN[1]); cv.set(6, 12, BARN[0]); cv.set(7, 3, LIP)
    prop('stalagmite', spire, pal_out=R_OUT)

    def boulder(cv):
        K.lit_ellipse(cv, 7.5, 9, 6.5, 5.5, RK, light=(-0.6, -0.8))
        cv.set(5, 7, SHEEN); cv.set(10, 12, BARN[1]); cv.set(11, 12, BARN[0]); cv.set(4, 12, ALGAE[1])
    prop('boulder', boulder, pal_out=R_OUT)

    def stones(cv):
        for (x, y) in ((3, 4), (10, 3), (12, 11), (5, 12)):
            cv.ellipse(x, y, 2, 1.4, RK[2]); cv.set(x - 1, y - 1, RK[4])
    prop('stones', stones, attr=0, pal_out=R_OUT, shadow=False)

    def moss(cv):                           # clumps of weed, not a lattice
        rr = random.Random(21)
        for _ in range(4):
            x, y = rr.uniform(3, 13), rr.uniform(4, 13)
            cv.ellipse(x, y, rr.uniform(1.5, 2.8), rr.uniform(1.0, 1.8), KELP[0])
            cv.ellipse(x - 0.5, y - 0.5, 1.0, 0.7, KELP[1])
            cv.set(int(x) - 1, int(y) - 1, KELP[2])
    prop('moss', moss, attr=0, shadow=False)

    # cave mouth (daylight) and a dark hole down
    mouth = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            d = abs(x - 7.5) / 8 + (15 - y) / 28
            k = 4 if d < 0.45 else 3 if d < 0.6 else 2 if d < 0.75 else 1 if d < 0.9 else 0
            if K.bayer(x, y) < 0.5 and k > 0 and (d * 10) % 1.5 < 0.4:
                k -= 1
            mouth.px[y][x] = DAY[k]
    ts.add('mouth', mouth, attr=DOOR)
    hole = floor.copy()
    hole.ellipse(7.5, 8, 6.5, 5, HOLE); hole.ellipse(7.5, 6.5, 6.5, 3.5, HOLE)
    for x in range(2, 14):
        if hole.px[4][x] == HOLE:
            hole.px[3][x] = FL[1]
    # the top of a ladder standing in it, so it reads as a way down you can climb (John, playtest p02b)
    for (rx, hi, lo) in ((5, DRIFT[0], DRIFT[2]), (10, DRIFT[0], DRIFT[2])):
        hole.vline(rx, 3, 10, hi); hole.vline(rx + 1, 3, 10, lo)
        hole.set(rx, 2, DRIFT[1]); hole.set(rx + 1, 2, DRIFT[1])
    for y in (5, 9):
        hole.hline(7, y, 3, DRIFT[1])
    ts.add('hole', hole, attr=DOOR)
    lad = Canvas(16, 16)
    lad.vline(4, 0, 16, DRIFT[0]); lad.vline(11, 0, 16, DRIFT[0]); lad.vline(5, 0, 16, DRIFT[2])
    lad.vline(12, 0, 16, DRIFT[2])
    for y in range(1, 16, 4):
        lad.hline(5, y, 6, DRIFT[1])
    ts.add('ladder', floor, upper=lad, attr=DOOR, upper_pri=False, base='floor')
    vein = ceil.copy()
    for x in range(16):
        y = int(8 + 3 * math.sin(x * 0.6))
        vein.set(x, y, RK[2]); vein.set(x, y + 1, RK[0])
    ts.add('rock_vein', vein, attr=SOLID)

    # gulls' nest: twigs, kelp and two speckled eggs
    def nest(cv):
        cv.ellipse(8, 10, 6.5, 4, DRIFT[0]); cv.ellipse(8, 9.5, 5, 2.8, DRIFT[1])
        for i in range(10):
            x = 2 + i * 1.3
            cv.line(int(x), 7 + (i % 3), int(x) + 3, 12 - (i % 2), DRIFT[2] if i % 2 else DRIFT[0])
        cv.ellipse(6.5, 8.5, 1.6, 1.3, BONE); cv.ellipse(10, 9, 1.6, 1.3, BONE)
        cv.set(6, 8, F_PALE); cv.set(9, 8, F_PALE); cv.set(7, 9, SHELL[0]); cv.set(10, 10, SHELL[0])
    prop('nest', nest, attr=SOLID, pal_out=F_OUT)

    # one of Hob's lamp-oil cans, dented and dropped
    def oilcan(cv):
        cv.rect(4, 6, 7, 8, BRASS[0]); cv.vline(5, 6, 8, BRASS[1]); cv.set(5, 7, BRASS[3])
        cv.rect(6, 3, 3, 3, BRASS[0]); cv.hline(6, 3, 3, BRASS[1])        # spout collar
        cv.line(9, 4, 12, 2, BRASS[1])                                      # spout
        cv.set(9, 9, RUST); cv.set(10, 10, RUST); cv.set(8, 10, M_OUT)    # dent
        cv.ellipse(12, 13, 2.5, 1.2, BOTTLE)                               # spilled oil
    prop('oilcan', oilcan)

    # sluice wheel on an iron post: drains the flooded cut on floor 2
    def sluice(cv):
        cv.rect(7, 9, 2, 6, IRON[0])
        cv.ellipse(8, 7, 5.5, 5.5, IRON[1]); cv.ellipse(8, 7, 3.5, 3.5, 0)
        for (dx, dy) in ((0, -5), (0, 5), (-5, 0), (5, 0), (-3, -3), (3, 3), (-3, 3), (3, -3)):
            cv.line(8, 7, 8 + dx, 7 + dy, IRON[1])
        cv.ellipse(8, 7, 1.2, 1.2, IRON[2]); cv.set(5, 3, IRON[2]); cv.set(4, 5, IRON[2])
        cv.set(11, 11, FLAME[0]); cv.set(12, 10, FLAME[0])                 # rust bloom
    prop('sluice', sluice, pal_out=P(5, 1))

    # daylight falling through a crack in the roof (2x2 overlay of light)
    sh = Canvas(32, 32)
    for y in range(32):
        for x in range(32):
            d = ((x - 15.5) / 14) ** 2 + ((y - 16) / 11) ** 2
            if d < 1:
                k = 4 if d < 0.25 else 3 if d < 0.55 else 2
                if d < 0.55 or K.bayer(x, y) > (d - 0.55) / 0.45:
                    if (x + y) % 2 == 0 or d < 0.25:
                        sh.px[y][x] = DAY[k]
    ts.add_picture('shaft', sh, attrs=['..', '..'], base='floor')

    # a rowboat wrecked on the cave floor (3x2), staved in, ribs showing
    wk = Canvas(48, 32)
    for x in range(4, 44):
        t = (x - 24) / 20
        top = int(9 + 6 * t * t)
        bot = int(26 - 4 * t * t)
        for y in range(top, bot):
            wk.set(x, y, DRIFT[1] if y < top + 3 else DRIFT[0] if y > bot - 4 else DRIFT[1])
        wk.set(x, top, DRIFT[2])
    for x in range(10, 40, 5):                 # ribs
        t = (x - 24) / 20
        wk.vline(x, int(10 + 6 * t * t), 12, DRIFT[2])
    for (x, y) in ((22, 14), (23, 15), (25, 15), (26, 16), (24, 17), (21, 16)):   # the hole
        wk.set(x, y, F_OUT)
    wk.rect(22, 15, 4, 2, F_OUT)
    wk.line(30, 6, 44, 2, DRIFT[0]); wk.line(30, 7, 44, 3, DRIFT[2])          # broken oar
    wk.outline(F_OUT)
    ts.add_picture('wreck', wk, attrs=['###', '###'], base='floor')

    # the Hermit King's hoard (3x2): bottles, bells, lanterns, glinting brass
    hd = Canvas(48, 32)
    rr = random.Random(9)
    K.lit_ellipse(hd, 24, 22, 22, 9, [RUST, BRASS[0], BRASS[1], BRASS[2]], bumps=0.3, seed=2)
    for _ in range(40):
        x, y = rr.randrange(4, 44), rr.randrange(14, 30)
        if hd.get(x, y):
            kind = rr.random()
            if kind < 0.3:
                hd.set(x, y, BRASS[3]); hd.set(x + 1, y, BRASS[2])
            elif kind < 0.55:
                hd.set(x, y, GLASS[rr.randrange(3)]); hd.set(x, y - 1, BOTTLE)
            elif kind < 0.7:
                hd.set(x, y, SHELL[1] if False else MUSSEL[1])
    for (x, y) in ((12, 10), (30, 8), (38, 14)):     # lanterns sticking out of the pile
        hd.rect(x, y, 5, 7, BRASS[0]); hd.rect(x + 1, y + 1, 3, 5, GLASS[0]); hd.hline(x, y - 1, 5, BRASS[1])
        hd.set(x + 2, y + 2, BRASS[3])
    hd.ellipse(22, 9, 4, 4, BRASS[1]); hd.rect(18, 9, 9, 4, BRASS[1]); hd.set(21, 7, BRASS[3])   # a bell
    hd.vline(22, 4, 3, BRASS[0])
    hd.outline(M_OUT)
    ts.add_picture('hoard', hd, attrs=['###', '###'], base='floor')

    if outdir:
        ts.build(outdir)
    return ts


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    ts = build_cave('cave', 'sea', os.path.join(root, 'build', 'gfx'))
    ts.preview(os.path.join(root, 'build', 'ts_cave.png'), scale=3)
    print('tiles', len(ts.chr) // 32)
