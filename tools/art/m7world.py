#!/usr/bin/env python3
"""The sand-yacht world map (Chapter 6+): the drained Lantern Sea as one
1024x1024 Mode 7 plane, seen in perspective from behind the *Gristle*
(field/world.asm draws it).

Run: python3 tools/art/m7world.py   (build.py runs it)
Writes build/gfx/world.asm (banks $E1-$E6) and build/gfx/world_*.png previews.

How the picture is made (no hand-placed tiles, so nothing sits on a grid):
  1. An elevation field (fractal noise, basin bowls, island domes, rock
     ridges) and a moisture field over 1024x1024 pixels.
  2. Terrain classes from them (sand, mud, salt pan, wet sand, water, land,
     rock, shell-grit lanes, cooled lava, rime ice), painted pixel by pixel
     with a hill shade, grain and per-class detail.
  3. The tide: every basin can rise two steps when its tower is relit. Each
     raised state is painted too, and the 8x8 cells that change are kept.
  4. All 8x8 cells of every state go through k-means into the 256 Mode 7
     chars (colours 1-127; 128-255 belong to the sprites), so the plane map
     is one byte a cell and each tide step is a short list of cell changes.

Data (all labels in build/gfx/world.asm):
  WorldChr       256 chars x 64 bytes (bank $E1, 16 KB)
  WorldTerrain   128x128 terrain bytes: class (low nibble) | region << 4 ($E1)
  WorldMap       128x128 plane bytes ($E2)
  WorldPal       colours 1-127 ($E2), WorldObj (sprite sheet), WorldObjPal
  WorldTide      per basin, per raised step: count, then (cell word, char, terrain)
  WorldDocks / WorldMarks / WorldRegions   places, landmarks, encounter groups
  WorldHdma      per heading (64): bank, ch1 table (M7A/M7B), ch2 table (M7C/M7D)
  WorldSky, WorldFog   HDMA tables: colour 0 sky gradient, COLDATA distance haze
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402

N = 1024                 # plane size in pixels
C = N // 8               # cells a side
NCHR = 256
NCOL = 126               # terrain colours 1..126 (127 left free)

# ---- perspective (field/world.asm relies on these) ----
HORIZON = 40             # first ground line
SKY_LINES = 49           # lines 0..48 drawn as sky (matrix points off the plane)
KS = 136                 # scale (plane px per screen px) on line l = KS / (l - HORIZON): 1:1 at the yacht
FOCAL = 256              # distance ahead of the camera on line l = scale * FOCAL
VOFS_PAD = 100           # BG1VOFS = cam_y + VOFS_PAD, so (line + 100) never hits 0
HEADINGS = 64
YACHT_BACK = 256         # the yacht sits this far ahead of the camera: screen line 176 (KS * FOCAL / BACK + 40)
SCALE_MAX = 8.0

# ---- terrain classes (low nibble of a terrain byte) ----
SAND, MUD, SALT, WET, WATER, LAND, ROCK, LANE, LAVA, ICE, DEEP = range(11)
CLASS_NAMES = ['sand', 'mud', 'salt', 'wet', 'water', 'land', 'rock', 'lane', 'lava', 'ice', 'deep']
# regions (high nibble): encounter group by where you sail
REGIONS = [('home', 'flats'), ('skerries', 'skerries'), ('squall', 'squall'), ('sump', 'mire'),
           ('veilreach', 'glass'), ('rime', 'rimeshelf'), ('shoals', 'shoals')]

# ---- geography (plane pixels; north is up) ----
# basin: name, region, centre, radii, depth; its tide can rise when its tower is lit
BASINS = [
    ('skerries', 1, (800, 800), (200, 160), 0.44),
    ('squall', 2, (830, 300), (170, 200), 0.44),
    ('sump', 3, (470, 890), (220, 110), 0.42),
    ('veilreach', 4, (560, 440), (160, 120), 0.36),
    ('rime', 5, (420, 120), (320, 100), 0.36),
    ('shoals', 6, (600, 220), (170, 100), 0.48),
    ('home', 0, (330, 720), (190, 160), 0.30),
]
# places: name, centre, island radius, island height, landmark kind (0 tower, 1 town, None)
PLACES = [
    ('brindle', (250, 860), 46, 0.42, 1),
    ('gallow', (330, 610), 52, 0.42, 1),
    ('abbey', (560, 690), 40, 0.46, 1),
    ('veil', (600, 330), 56, 0.44, 1),
    ('corvane', (590, 175), 30, 0.50, 0),
    ('hask', (720, 690), 34, 0.36, 1),
    ('skerry', (880, 860), 30, 0.48, 0),
    ('gale', (870, 200), 32, 0.50, 0),
    ('mire', (440, 950), 30, 0.42, 0),
    ('rime', (380, 70), 32, 0.50, 0),
]
# Varrin shell-grit lanes: safe from fights, quick
LANES = [
    [(330, 660), (360, 720), (450, 760), (560, 740)],
    [(560, 740), (650, 720), (700, 700)],
    [(250, 815), (300, 700), (330, 660)],
    [(560, 640), (585, 520), (600, 390)],
]
# cooled lava fields between the Skerries and the Sump (the fire-coral keel opens them)
LAVA_ZONE = ((620, 860), (130, 70))
RIME_EDGE = 200          # north of this the shelf is ice and polar dark


def fbm(seed, octaves, base, persist=0.5):
    """Fractal value noise on the N x N plane, range about 0..1 (tiles seamlessly)."""
    rng = np.random.default_rng(seed)
    out = np.zeros((N, N), np.float32)
    amp, total = 1.0, 0.0
    g = base
    for _ in range(octaves):
        grid = rng.random((g, g)).astype(np.float32)
        coords = np.arange(N, dtype=np.float32) * g / N
        i0 = np.floor(coords).astype(int)
        f = coords - i0
        f = f * f * (3 - 2 * f)
        i1 = (i0 + 1) % g
        a = grid[i0][:, i0]; b = grid[i0][:, i1]; c = grid[i1][:, i0]; d = grid[i1][:, i1]
        fx = f[None, :]; fy = f[:, None]
        layer = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
        out += amp * layer
        total += amp
        amp *= persist
        g *= 2
    return out / total


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


YY, XX = np.mgrid[0:N, 0:N].astype(np.float32)


def seg_dist(ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = np.clip(((XX - ax) * dx + (YY - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
    return np.hypot(XX - (ax + t * dx), YY - (ay + t * dy))


def fields():
    """Elevation, moisture, basin index, region index."""
    warp_x = (fbm(11, 4, 4) - 0.5) * 90
    warp_y = (fbm(12, 4, 4) - 0.5) * 90
    WX, WY = XX + warp_x, YY + warp_y
    e = 0.50 + 0.22 * (fbm(1, 6, 4) - 0.5)
    basin = np.full((N, N), len(BASINS) - 1, np.int8)
    best = np.full((N, N), 9.0, np.float32)
    for bi, (_, _, (cx, cy), (rx, ry), depth) in enumerate(BASINS):
        d = np.sqrt(((WX - cx) / rx) ** 2 + ((WY - cy) / ry) ** 2)
        e -= depth * smooth(1.15 - d)
        closer = d < best
        basin[closer] = bi
        best = np.minimum(best, d)
    for name, (cx, cy), r, h, _ in PLACES:
        d = np.hypot(WX * 0.5 + XX * 0.5 - cx, WY * 0.5 + YY * 0.5 - cy) / r
        e += h * smooth(1.25 - d) * (0.85 + 0.3 * fbm(hash_s(name), 3, 8))
    # rock ridges: the old reef spines
    ridge_n = fbm(21, 5, 6)
    ridge_w = smooth(1 - np.abs(ridge_n - 0.5) / 0.022) * smooth((fbm(23, 2, 4) - 0.55) / 0.1)
    e = e + 0.16 * ridge_w * (e > 0.36)
    e += 0.05 * (fbm(22, 3, 16) - 0.5)
    # the world's rim: a ring of high reef so the plane has an edge you can't sail off
    rim = np.minimum(np.minimum(XX, N - 1 - XX), np.minimum(YY, N - 1 - YY))
    rimw = rim + 36 * (fbm(57, 3, 24) - 0.5)       # a wandering reef, not a square (ch5-6 field art r1)
    e += 0.5 * smooth((40 - rimw) / 30)
    moist = fbm(31, 5, 6)
    region = np.array([BASINS[b][1] for b in range(len(BASINS))], np.int8)[basin]
    return e, moist, basin, region, rim


def hash_s(s):
    v = 7
    for ch in s:
        v = (v * 131 + ord(ch)) & 0xFFFF
    return v


WATER_L = [0.10, 0.165, 0.23]      # water below this elevation at tide step 0, 1, 2


def classify(e, moist, basin, tide):
    """Terrain class per pixel for the given tide step of each basin."""
    thr = np.array([WATER_L[t] for t in tide], np.float32)[basin]
    cls = np.full((N, N), SAND, np.int8)
    cls[moist > 0.60] = MUD
    cls[(moist < 0.33) & (e > 0.30)] = SALT
    lane = np.zeros((N, N), bool)
    for pts in LANES:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            lane |= seg_dist(ax, ay, bx, by) < 7
    cls[lane] = LANE
    (lx, ly), (lrx, lry) = LAVA_ZONE
    lava = (((XX - lx) / lrx) ** 2 + ((YY - ly) / lry) ** 2 < 1) & (moist > 0.38)
    cls[lava] = LAVA
    # the ice edge: ragged at two scales, with floes broken off south of it (ch5-6 field art r1: the
    # shelf was a ruler-straight edge)
    rag = 40 * (moist - 0.5) + 22 * (fbm(50, 3, 24) - 0.5) + 8 * (fbm(51, 2, 64) - 0.5)
    cls[YY < RIME_EDGE + rag] = ICE
    floe = (YY >= RIME_EDGE + rag) & (YY < RIME_EDGE + rag + 26) & (fbm(52, 3, 40) > 0.63)
    cls[floe] = ICE
    cls[(e < thr + 0.025) & (e >= thr)] = WET
    cls[e < thr] = WATER
    cls[e < 0.04] = DEEP
    gy, gx = np.gradient(e)
    slope = np.hypot(gx, gy)
    cls[e > 0.66] = LAND
    cls[(slope > 0.0065) & (e > 0.40)] = ROCK
    return cls


PAL_BASE = {
    SAND: (198, 172, 122), MUD: (112, 88, 64), SALT: (228, 222, 204), WET: (132, 110, 80),
    WATER: (52, 104, 128), LAND: (112, 120, 72), ROCK: (96, 86, 78), LANE: (232, 218, 178),
    LAVA: (44, 34, 34), ICE: (206, 220, 232), DEEP: (24, 56, 92),
}
HAZE = (132, 150, 178)          # the sky's last line = deep sea under full fog (r2: was a near-white band)


def paint(e, moist, cls, rim):
    shade = np.zeros((N, N), np.float32)
    shade[1:-1, 1:-1] = (e[:-2, :-2] - e[2:, 2:]) * 14
    shade = np.clip(shade, -0.45, 0.45)
    grain = fbm(41, 2, 128) - 0.5
    speck = fbm(42, 2, 256)
    img = np.zeros((N, N, 3), np.float32)
    for k, col in PAL_BASE.items():
        m = cls == k
        img[m] = col
    # per-class detail
    sand = (cls == SAND) | (cls == LANE)
    img[sand] *= (1 + 0.10 * grain[sand])[:, None]
    lane = cls == LANE
    img[lane & (speck > 0.66)] = (250, 244, 222)                    # shell grit
    mud = cls == MUD
    img[mud] *= (1 + 0.18 * grain[mud] + 0.12 * (fbm(43, 3, 32)[mud] - 0.5))[:, None]
    salt = cls == SALT
    crack = np.abs(fbm(44, 3, 24) - 0.5) < 0.02
    img[salt & crack] = (170, 160, 140)
    water = (cls == WATER) | (cls == DEEP)
    depth = np.clip((WATER_L[2] - e) / 0.2, 0, 1)
    img[water] = (np.array(PAL_BASE[WATER]) * (1 - depth[water][:, None]) +
                  np.array(PAL_BASE[DEEP]) * depth[water][:, None])
    glint = water & (speck > 0.80)
    img[glint] = (150, 196, 210)
    lava = cls == LAVA
    lc = np.abs(fbm(45, 4, 16) - 0.5) < 0.03
    img[lava & lc] = (226, 102, 34)
    img[lava & ~lc & (speck > 0.7)] = (78, 52, 44)
    ice = cls == ICE
    img[ice] *= (1 + 0.06 * grain[ice])[:, None]
    img[ice & crack] = (150, 176, 196)
    land = cls == LAND
    img[land] *= (1 + 0.25 * (fbm(46, 3, 64)[land] - 0.5))[:, None]
    rock = cls == ROCK
    img[rock] *= (1 + 0.3 * (fbm(47, 3, 64)[rock] - 0.5))[:, None]
    # the old sea floor darkens and wets toward the basin cores
    low = ~water & (cls != LAND) & (cls != ROCK)
    wet = smooth((0.36 - e) / 0.22)
    img[low] = img[low] * (1 - 0.45 * wet[low][:, None]) + np.array((60, 54, 46)) * 0.45 * wet[low][:, None]
    # hill shade everywhere except water
    lit = ~water
    img[lit] *= (1 + shade[lit])[:, None]
    # water edge: a pale line of foam where the water meets the sand
    edge = np.zeros((N, N), bool)
    edge[1:-1, 1:-1] = water[1:-1, 1:-1] & ~(water[:-2, 1:-1] & water[2:, 1:-1] & water[1:-1, :-2] & water[1:-1, 2:])
    img[edge] = (190, 210, 206)
    # the rim fades into the haze the sky ends in
    h = smooth((60 - rim) / 50)[..., None]
    img = img * (1 - h) + np.array(HAZE) * h
    return np.clip(img, 0, 255)


# ---- pixel-art painting (early-art r1 P1 3): a designed palette, hard colour steps with an
# ordered dither between them, periodic per-class micro-texture, crisp coasts. Chars are then
# exact 8x8 blocks (most repeat exactly), merged by weighted k-means with a per-pixel MODE (not a
# mean) only when there are more than NCHR, so nothing is ever averaged into a blur.
RAMPS = {
    SAND: [(141, 121, 91), (171, 149, 113), (197, 177, 138), (221, 204, 167)],   # (desaturated 22%: ch5-6 field art r1, sand at S 0.41-0.54)
    MUD: [(70, 54, 40), (94, 74, 54), (118, 94, 68), (144, 118, 86)],
    SALT: [(170, 162, 146), (204, 198, 182), (228, 224, 210), (246, 244, 234)],
    WET: [(84, 70, 52), (108, 90, 66), (132, 112, 82), (156, 134, 98)],
    WATER: [(26, 60, 92), (40, 86, 118), (58, 114, 142), (92, 150, 170)],
    DEEP: [(14, 32, 60), (20, 46, 80), (28, 60, 96), (40, 80, 116)],
    LAND: [(40, 56, 34), (66, 88, 46), (94, 116, 60), (126, 144, 76)],
    ROCK: [(58, 50, 48), (84, 76, 68), (112, 102, 90), (146, 136, 118)],
    LANE: [(190, 176, 140), (216, 204, 170), (236, 228, 202), (250, 246, 230)],
    LAVA: [(26, 20, 24), (44, 34, 36), (66, 50, 46), (92, 66, 54)],
    ICE: [(140, 160, 184), (178, 198, 218), (208, 222, 236), (236, 244, 252)],
}
FOAM_C = (206, 226, 222)
GLINT_C = (150, 196, 208)
LAVA_GLOW = [(196, 78, 28), (242, 150, 58)]
TREE_C = [(28, 42, 26), (52, 74, 40)]
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 + 1 / 32


def palette_rgb():
    cols = []
    for k in sorted(RAMPS):
        cols += RAMPS[k]
    return cols + [FOAM_C, GLINT_C] + LAVA_GLOW + TREE_C + [HAZE]


def paint_px(e, moist, cls, rim):
    """The plane as crisp pixel art: (N, N, 3) uint8 from palette_rgb() only."""
    bay = np.tile(BAYER4, (N // 4, N // 4))
    # level 0..3 per pixel: class mid tone, hill shade, a low-frequency mottle, then the dither
    shade = np.zeros((N, N), np.float32)
    shade[1:-1, 1:-1] = (e[:-2, :-2] - e[2:, 2:]) * 22
    mott = fbm(43, 3, 16) - 0.5
    lvl = 1.6 + np.clip(shade, -1.4, 1.4) + 0.9 * mott
    water = (cls == WATER) | (cls == DEEP)
    depth = np.clip((WATER_L[2] - e) / 0.16, 0, 1)
    lvl[water] = 2.6 - 2.6 * depth[water] + 0.5 * mott[water]
    lowfloor = ~water & (cls != LAND) & (cls != ROCK) & (cls != ICE)
    lvl[lowfloor] -= 1.2 * smooth((0.36 - e) / 0.22)[lowfloor]        # the old sea floor darkens
    # periodic micro-texture (16 px), so flat ground repeats exactly and costs few chars
    yy, xx = YY.astype(int), XX.astype(int)
    tx, ty = xx % 16, yy % 16
    ripple = ((ty * 2 + (tx // 4) % 2) % 8 == 0)                       # sand ripples, 1:2
    speck = (((tx * 7 + ty * 13) % 23) == 0)
    lvl[(cls == SAND) & ripple] += 0.7
    lvl[(cls == MUD) & speck] -= 0.8
    lvl[(cls == LANE) & speck] += 1.0
    # the ice in three values: a mid field, snow drifts a step up, pressure ridges (a lit crest with
    # a blue shadow under it) and the cracks below
    ice = cls == ICE
    lvl[ice] = 1.7 + 0.7 * mott[ice]
    lvl[ice & (fbm(53, 2, 20) > 0.6)] += 0.9
    rid = np.abs(fbm(54, 3, 12) - 0.5) < 0.018
    lvl[ice & rid] = 3.4
    rsh = np.roll(rid, 1, axis=0) & ~rid
    lvl[ice & rsh] = 0.2
    lvl[ice & ripple & ~rid] -= 0.5
    q = np.clip(np.floor(lvl + bay - 0.5 + 0.5), 0, 3).astype(int)
    out = np.zeros((N, N, 3), np.uint8)
    for k, ramp in RAMPS.items():
        m = cls == k
        if m.any():
            out[m] = np.array(ramp, np.uint8)[q[m]]
    # salt and ice cracks, lava glow seams
    crack = np.abs(fbm(44, 3, 24) - 0.5) < 0.016
    out[(cls == SALT) & crack] = RAMPS[SALT][0]
    out[(cls == ICE) & crack] = RAMPS[ICE][0]
    lc = np.abs(fbm(45, 4, 16) - 0.5) < 0.03
    out[(cls == LAVA) & lc] = LAVA_GLOW[0]
    out[(cls == LAVA) & lc & (bay < 0.3)] = LAVA_GLOW[1]
    # island tops: tree clumps (a 16-px pattern, chosen per 16 px block by noise)
    land = cls == LAND
    tree = ((tx - 5) ** 2 + (ty - 6) ** 2 < 10) | ((tx - 12) ** 2 + (ty - 12) ** 2 < 7) | ((tx - 13) ** 2 + (ty - 3) ** 2 < 5)
    grove = fbm(48, 2, 32) > 0.5
    t_on = land & tree & grove
    out[t_on] = TREE_C[1]
    t_dark = land & grove & (((tx - 6) ** 2 + (ty - 7) ** 2 < 4) | ((tx - 13) ** 2 + (ty - 13) ** 2 < 3))
    out[t_dark] = TREE_C[0]
    # water glints (sparse, periodic) and a crisp foam line where water meets ground
    out[water & ((tx * 5 + ty * 11) % 37 == 0)] = GLINT_C
    nb = np.zeros((N, N), bool)
    nb[1:-1, 1:-1] = water[1:-1, 1:-1] & ~(water[:-2, 1:-1] & water[2:, 1:-1] & water[1:-1, :-2] & water[1:-1, 2:])
    out[nb] = FOAM_C
    shore = np.zeros((N, N), bool)
    shore[1:-1, 1:-1] = ~water[1:-1, 1:-1] & (water[:-2, 1:-1] | water[2:, 1:-1] | water[1:-1, :-2] | water[1:-1, 2:])
    for k, ramp in RAMPS.items():
        m = shore & (cls == k)
        out[m] = ramp[0]
    # rock outcrops get a dark outline against lower ground
    rock = cls == ROCK
    ro = np.zeros((N, N), bool)
    ro[1:-1, 1:-1] = ~rock[1:-1, 1:-1] & rock[:-2, 1:-1] & ~water[1:-1, 1:-1]
    out[ro] = RAMPS[ROCK][0]
    # the rim: an ordered dither into the haze colour (no new colours), so the plane runs on
    # into the haze beyond its edge (M7SEL $C0 repeats a haze char there)
    h = smooth((60 - rim) / 50)
    out[bay < h] = HAZE
    return out


def tide_states():
    """(basin index, step) for every raised tide state that gets drawn."""
    out = []
    for bi, b in enumerate(BASINS):
        if b[0] in ('home',):
            continue
        out += [(bi, 1), (bi, 2)]
    return out


def kmeans_tiles(blocks, k, iters=14, seed=5):
    """blocks: (n, 192) float32 -> (centroids (k, 192), labels (n,))."""
    rng = np.random.default_rng(seed)
    n = len(blocks)
    # k-means++ style seeding on a sample
    cent = [blocks[rng.integers(n)]]
    d2 = ((blocks - cent[0]) ** 2).sum(1)
    for _ in range(1, k):
        p = d2 / d2.sum()
        cent.append(blocks[rng.choice(n, p=p)])
        d2 = np.minimum(d2, ((blocks - cent[-1]) ** 2).sum(1))
    cent = np.array(cent, np.float32)
    bn = (blocks ** 2).sum(1)
    for _ in range(iters):
        dist = bn[:, None] - 2 * blocks @ cent.T + (cent ** 2).sum(1)[None, :]
        lab = dist.argmin(1)
        for j in range(k):
            m = lab == j
            if m.any():
                cent[j] = blocks[m].mean(0)
    dist = bn[:, None] - 2 * blocks @ cent.T + (cent ** 2).sum(1)[None, :]
    return cent, dist.argmin(1)


def make_palette(pixels, n):
    """Median-cut palette of n colours from (m, 3) pixels."""
    from PIL import Image
    side = int(math.ceil(math.sqrt(len(pixels))))
    arr = np.zeros((side * side, 3), np.uint8)
    arr[:len(pixels)] = pixels
    arr[len(pixels):] = pixels[0]
    im = Image.fromarray(arr.reshape(side, side, 3), 'RGB').quantize(n, method=Image.Quantize.MEDIANCUT, dither=0)
    pal = np.array(im.getpalette()[:n * 3], np.float32).reshape(n, 3)
    return pal


def nearest(pal, px):
    d = ((px[:, None, :] - pal[None, :, :]) ** 2).sum(2)
    return d.argmin(1)


def iblocks(ii, cells=None):
    b = ii.reshape(C, 8, C, 8).transpose(0, 2, 1, 3).reshape(C * C, 64)
    return b if cells is None else b[cells]


def blocks_of(img, cells=None):
    b = img.reshape(C, 8, C, 8, 3).transpose(0, 2, 1, 3, 4).reshape(C * C, 192)
    return b if cells is None else b[cells]


def to_index(img, pal):
    """(N, N, 3) image of palette colours -> (N, N) indices."""
    key = (img[..., 0].astype(np.int32) << 16) | (img[..., 1].astype(np.int32) << 8) | img[..., 2]
    lut = {(r << 16) | (g << 8) | b: i for i, (r, g, b) in enumerate(pal)}
    uk, inv = np.unique(key, return_inverse=True)
    miss = [hex(k) for k in uk if int(k) not in lut]
    if miss:
        raise SystemExit(f'm7world: colours outside the palette: {miss[:5]}')
    return np.array([lut[int(k)] for k in uk], np.int32)[inv].reshape(img.shape[:2])


def chars_from_blocks(blocks, pal, k):
    """blocks: (n, 64) palette indices -> (chars (k, 64), labels (n,)). Exact blocks when they
    fit; otherwise a weighted k-means in RGB whose chars are each cluster's per-pixel MODE."""
    ub, inv, cnt = np.unique(blocks, axis=0, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    print(f'  world map: {len(ub)} distinct 8x8 blocks')
    if len(ub) <= k:
        chars = np.zeros((k, 64), np.int32)
        chars[:len(ub)] = ub
        return chars, inv
    palf = np.array(pal, np.float32)
    feats = palf[ub].reshape(len(ub), 192)
    w = cnt.astype(np.float32)
    order = np.argsort(-w)
    cent = feats[order[:k]].copy()                       # seed with the most used blocks
    fn = (feats ** 2).sum(1)
    for _ in range(10):
        dist = fn[:, None] - 2 * feats @ cent.T + (cent ** 2).sum(1)[None, :]
        lab = dist.argmin(1)
        for j in range(k):
            m = lab == j
            if m.any():
                cent[j] = (feats[m] * w[m, None]).sum(0) / w[m].sum()
    dist = fn[:, None] - 2 * feats @ cent.T + (cent ** 2).sum(1)[None, :]
    lab = dist.argmin(1)
    chars = np.zeros((k, 64), np.int32)
    npal = len(pal)
    for j in range(k):
        m = np.nonzero(lab == j)[0]
        if not len(m):
            continue
        votes = np.zeros((64, npal), np.float32)
        for i in m:
            votes[np.arange(64), ub[i]] += w[i]
        chars[j] = votes.argmax(1)
    return chars, lab[inv]


HAZE_K = 11                     # a 12th kit class: the rim, dithered into the haze colour
KIT_PRI = [DEEP, WATER, WET, LAVA, MUD, SAND, LANE, SALT, ICE, ROCK, LAND, HAZE_K]   # low to high


def _ramp(k):
    return [HAZE] * 4 if k == HAZE_K else RAMPS[k]


def _base_char(k, tone, var):
    """One 8x8 char of class k: tone 0 shade, 1 mid, 2 lit; var picks a micro-texture.
    Patterns are periodic in 8 px so equal neighbours join seamlessly."""
    r = _ramp(k)
    c = np.zeros((8, 8, 3), np.uint8)
    lv = [0, 1, 2][tone] if k not in (DEEP,) else tone
    for y in range(8):
        for x in range(8):
            l = lv + (1 if (x + y * 3 + var * 5) % 16 == 0 else 0)
            if k == SAND and (y * 2 + x // 4 + var) % 8 == 0:
                l += 1                                          # ripples, 1:2
            if k == ICE:                                        # ch5-6 field art r1: three values on the ice
                if var == 1:                                    # a pressure ridge: lit crest, blue shadow under
                    d = (y - (x // 2) - 2) % 8
                    l = 3 if d == 0 else 0 if d == 1 else l
                elif var == 2:                                  # a crack, zig-zag, in the shadow tone
                    l = 0 if x == (3 + (y // 2) % 2 * 2 - (y % 2)) % 8 else l
                elif var == 3 and (x - 4) ** 2 + (y - 4) ** 2 * 2 < 10:
                    l += 1                                      # a wind-packed drift
                elif (y * 2 + x // 4) % 8 == 0:
                    l += 1
            if k in (MUD, WET) and (x * 5 + y * 3 + var * 7) % 13 == 0:
                l -= 1                                          # pits and specks
            if k == LANE and (x * 7 + y * 5 + var) % 9 == 0:
                l = 3                                           # shell grit
            if k == ROCK and (x + var) % 8 == (y * 3) % 8:
                l -= 1                                          # strata
            if k == LAND and var % 2 == 1:
                d1 = (x - 3) ** 2 + (y - 3) ** 2
                if d1 < 6:
                    c[y, x] = TREE_C[1] if d1 > 1 else TREE_C[0]
                    continue
            c[y, x] = r[max(0, min(3, l))]
            if k == WATER and (x * 5 + y * 11 + var * 3) % 29 == 0:     # no glints on the deep: they alias to grain far off
                c[y, x] = GLINT_C
            if k == SALT and var % 2 and (x == (y * 2 + 3) % 8):
                c[y, x] = RAMPS[SALT][0]
            if k == LAVA and var % 2 and (x * 3 + y * 5 + var * 7) % 29 == 0:   # fewer embers: they read as noise
                c[y, x] = LAVA_GLOW[0]
                if (x + var) % 3 == 0:
                    c[y, x] = LAVA_GLOW[1]
            if k == HAZE_K:
                c[y, x] = HAZE
    return c


def _trans_char(a, b, mask, var=0):
    """Corner transition: corners in mask (bits TL 1, TR 2, BL 4, BR 8) are class b, the rest a.
    The edge bends inside the cell (no wobble on the cell border, so neighbours join) and
    carries a foam line on water or a dark lip on the higher ground."""
    ca = _base_char(a, 1, var)
    cb = _base_char(b, 1, var)
    v = [(mask >> i) & 1 for i in range(4)]
    out = ca.copy()
    wet_a = a in (WATER, DEEP)
    wet_b = b in (WATER, DEEP)
    for y in range(8):
        for x in range(8):
            u, w = (x + 0.5) / 8, (y + 0.5) / 8
            f = (v[0] * (1 - u) * (1 - w) + v[1] * u * (1 - w) + v[2] * (1 - u) * w + v[3] * u * w)
            f += 0.22 * math.sin(math.pi * u) * math.sin(math.pi * w) * math.sin(x * 1.9 + y * 2.7 + mask)
            if f >= 0.5:
                out[y, x] = cb[y, x]
                if f < 0.62:
                    if wet_b and not wet_a:
                        out[y, x] = FOAM_C
                    elif not wet_b and not wet_a and b != HAZE_K:
                        out[y, x] = _ramp(b)[0] if KIT_PRI.index(b) > KIT_PRI.index(a) else out[y, x]
            elif f > 0.38:
                if wet_a and not wet_b:
                    out[y, x] = FOAM_C
                elif not wet_a and not wet_b and a != HAZE_K and KIT_PRI.index(a) > KIT_PRI.index(b):
                    out[y, x] = _ramp(a)[0]
    if a == HAZE_K or b == HAZE_K:              # haze edges: solid haze, one checker band, then ground
        for y in range(8):
            for x in range(8):
                u, w = (x + 0.5) / 8, (y + 0.5) / 8
                f = (v[0] * (1 - u) * (1 - w) + v[1] * u * (1 - w) + v[2] * (1 - u) * w + v[3] * u * w)
                hz = f if b == HAZE_K else 1 - f
                base = cb if b != HAZE_K else ca
                chk = (x + y) & 1
                out[y, x] = HAZE if hz > 0.62 or (hz > 0.38 and chk) else base[y, x]
    return out


def kit_cells(e, cls, rim):
    """Per cell (C x C): corner classes -> (key per cell). key = ('b', k, tone, var) or
    ('t', a, b, mask)."""
    vy = np.clip(np.arange(C + 1) * 8, 0, N - 1)
    vc = cls[vy][:, vy].astype(np.int32)                    # (C+1, C+1) vertex classes
    rimv = rim[vy][:, vy]
    # the rim is open sea: Mode 7 repeats it past the edge (no void, r2); its line wanders 14-40 px in
    # from the edge, so the coast doesn't meet it in ruler-straight lines (ch5-6 field art r1)
    wob = fbm(56, 3, 24)[vy][:, vy]
    vc[rimv < np.clip(26 + 70 * (wob - 0.5), 10, 44)] = DEEP
    pri = np.zeros(12, np.int32)
    for i, k in enumerate(KIT_PRI):
        pri[k] = i
    shade = np.zeros((N, N), np.float32)
    shade[1:-1, 1:-1] = (e[:-2, :-2] - e[2:, 2:]) * 22
    sc = shade.reshape(C, 8, C, 8).mean(axis=(1, 3))
    ice_n = fbm(55, 3, 16).reshape(C, 8, C, 8).mean(axis=(1, 3))
    keys = []
    for cy in range(C):
        for cx in range(C):
            q = [vc[cy, cx], vc[cy, cx + 1], vc[cy + 1, cx], vc[cy + 1, cx + 1]]
            u = sorted(set(q), key=lambda k: pri[k])
            h = (cx * 73856093 ^ cy * 19349663) & 0xFFFF
            if len(u) == 1:
                k = u[0]
                t = sc[cy, cx]
                tone = 0 if t < -0.5 else 2 if t > 0.5 else 1
                if k == ICE:                             # the ice's own values: drift fields and blue hollows
                    n = ice_n[cy, cx]
                    tone = 2 if n > 0.55 else 1
                keys.append(('b', k, tone, h % 4))
            else:
                a, b = u[0], u[-1]                       # lowest and highest; middles go to the nearer
                q2 = [b if pri[k] >= (pri[a] + pri[b]) / 2 else a for k in q]
                mask = sum(1 << i for i, k in enumerate(q2) if k == b)
                keys.append(('t', a, b, mask))
    return keys


def build():
    e, moist, basin, region, rim = fields()
    base_tide = [0] * len(BASINS)
    cls0 = classify(e, moist, basin, base_tide)
    pal_l = palette_rgb()
    assert len(pal_l) <= NCOL, len(pal_l)
    keys0 = kit_cells(e, cls0, rim)
    states = []
    for bi, step in tide_states():
        t = list(base_tide)
        t[bi] = step
        cls = classify(e, moist, basin, t)
        ks = kit_cells(e, cls, rim)
        cells = np.array([i for i in range(C * C) if ks[i] != keys0[i]], np.int64)
        states.append((bi, step, cells, [ks[i] for i in cells], cell_class(cls)[cells]))
    # the kit: every base char, then transitions by how often they are used; rare ones fall
    # back to the base char of their majority class
    from collections import Counter
    use = Counter(keys0)
    for st in states:
        use.update(st[3])
    bases = sorted({k for k in use if k[0] == 'b'}, key=lambda k: -use[k])
    trans = sorted({k for k in use if k[0] == 't'}, key=lambda k: -use[k])
    kit = bases[:NCHR]
    kit += trans[:max(0, NCHR - len(kit))]
    slot = {k: i for i, k in enumerate(kit)}
    print(f'  world map kit: {len(bases)} base, {len(trans)} transition keys; {len(kit)} chars, '
          f'{sum(use[k] for k in trans[NCHR - len(bases):]) if len(bases) < NCHR else 0} cells fall back')

    def lab_of(k):
        if k in slot:
            return slot[k]
        _, a, b, mask = k
        maj = b if bin(mask).count('1') >= 2 else a
        for tone in (1, 0, 2):
            for var in range(4):
                if ('b', maj, tone, var) in slot:
                    return slot[('b', maj, tone, var)]
        return 0
    imgs = []
    for k in kit:
        imgs.append(_base_char(*k[1:]) if k[0] == 'b' else _trans_char(*k[1:]))
    while len(imgs) < NCHR:
        imgs.append(imgs[0])
    cimg = np.array(imgs)                                     # (NCHR, 8, 8, 3)
    chars = to_index(cimg.reshape(NCHR * 8, 8, 3), pal_l).reshape(NCHR, 64) + 1
    pal = np.array(pal_l + [(0, 0, 0)] * (NCOL - len(pal_l)), np.float32)
    base_map = np.array([lab_of(k) for k in keys0], np.int64)
    tide = [(bi, step, cells, np.array([lab_of(k) for k in ks], np.int64), ccls) for bi, step, cells, ks, ccls in states]
    img0 = cimg[base_map].reshape(C, C, 8, 8, 3).transpose(0, 2, 1, 3, 4).reshape(N, N, 3)
    # character 0 is what Mode 7 repeats outside the plane (world.asm M7SEL $C0): make it the
    # rim's haze tile, the commonest one on the outer ring, so the plane runs on to the horizon
    ring = base_map.reshape(C, C)
    ring = np.concatenate([ring[0], ring[-1], ring[:, 0], ring[:, -1]])
    a = int(np.bincount(ring, minlength=NCHR).argmax())
    if a:
        swap = np.arange(NCHR)
        swap[[0, a]] = [a, 0]
        chars[[0, a]] = chars[[a, 0]]
        base_map = swap[base_map]
        tide = [(bi, step, cells, swap[labs], ccls) for bi, step, cells, labs, ccls in tide]
    # ...and flat: the lines between HORIZON and SKY_LINES sample it with the sky matrix (A = C = 0), so
    # each column repeats one texel down the band, and any glint in it drew a comb of 1-px vertical
    # streaks in the haze (early-art r3)
    chars[0] = np.bincount(chars[0], minlength=NCOL + 1).argmax()
    terr = cell_class(cls0)
    reg_cells = region.reshape(C, 8, C, 8)[:, 4, :, 4].reshape(-1)
    return dict(e=e, cls0=cls0, img0=img0, pal=pal, chars=chars, map=base_map, tide=tide,
                terr=terr, region=reg_cells, basin=basin)


def cell_class(cls):
    """One class per 8x8 cell: the class of most of its pixels, but any
    blocking pixel near the centre blocks it."""
    c = cls.reshape(C, 8, C, 8).transpose(0, 2, 1, 3).reshape(C * C, 64)
    out = np.zeros(C * C, np.int8)
    for i in range(C * C):
        v = np.bincount(c[i], minlength=16)
        out[i] = v.argmax()
    return out


def preview(d, path):
    from PIL import Image
    pal = np.vstack([np.zeros((1, 3)), d['pal'], np.zeros((129, 3))])
    chars = d['chars'].reshape(NCHR, 8, 8)
    plane = chars[d['map'].reshape(C, C)].transpose(0, 2, 1, 3).reshape(N, N)
    Image.fromarray(pal[plane].astype(np.uint8), 'RGB').save(path)
    Image.fromarray(d['img0'].astype(np.uint8), 'RGB').save(path.replace('.png', '_src.png'))


# ---------------------------------------------------------------------------
# Sprites: the yacht (back view: straight, leaning left, leaning right), the
# tower and town billboards in three sizes, the dock marker.
# Sheet: 16 tiles (128 px) wide, 8 rows; OBJ name base = VRAM $6000.
# ---------------------------------------------------------------------------
OBJ_PALS = {
    # 0: the Gristle: hull browns, sail creams, runners, shadow
    0: [(0, 0, 0), (20, 16, 18), (58, 36, 22), (96, 62, 34), (140, 94, 52), (182, 132, 76),
        (236, 226, 196), (206, 192, 160), (160, 146, 120), (250, 246, 232), (120, 40, 34),
        (176, 60, 44), (64, 70, 80), (40, 34, 40), (210, 170, 70), (255, 255, 255)],
    # 1: a dark tower: stone, dark glass
    1: [(0, 0, 0), (18, 18, 26), (52, 52, 62), (90, 88, 96), (132, 128, 132), (176, 170, 168),
        (214, 208, 200), (40, 46, 60), (60, 70, 86), (110, 60, 48), (150, 84, 60), (30, 28, 34),
        (70, 80, 96), (90, 100, 116), (60, 50, 44), (240, 236, 228)],
    # 2: a lit tower: same stone, the lamp burning
    2: [(0, 0, 0), (18, 18, 26), (52, 52, 62), (90, 88, 96), (132, 128, 132), (176, 170, 168),
        (214, 208, 200), (255, 220, 120), (255, 248, 200), (110, 60, 48), (150, 84, 60), (30, 28, 34),
        (255, 180, 80), (255, 236, 160), (60, 50, 44), (255, 255, 255)],
    # 3: a town: timber, roofs, lamps
    3: [(0, 0, 0), (20, 18, 20), (60, 42, 28), (98, 70, 44), (140, 104, 66), (120, 52, 40),
        (168, 76, 52), (204, 112, 70), (90, 96, 60), (124, 132, 80), (170, 168, 150), (220, 214, 196),
        (255, 214, 120), (48, 60, 74), (80, 96, 110), (250, 246, 236)],
    # 4: the dock marker: gold
    4: [(0, 0, 0), (40, 24, 8), (120, 80, 20), (200, 150, 50), (250, 210, 100), (255, 246, 200)] + [(0, 0, 0)] * 10,
}


def canvas(w, h):
    return np.zeros((h, w), np.int8)


def tri(c, pts, col):
    (x0, y0), (x1, y1), (x2, y2) = pts
    h, w = c.shape
    ys, xs = np.mgrid[0:h, 0:w]
    def side(ax, ay, bx, by):
        return (bx - ax) * (ys + 0.5 - ay) - (by - ay) * (xs + 0.5 - ax)
    s0, s1, s2 = side(x0, y0, x1, y1), side(x1, y1, x2, y2), side(x2, y2, x0, y0)
    m = ((s0 >= 0) & (s1 >= 0) & (s2 >= 0)) | ((s0 <= 0) & (s1 <= 0) & (s2 <= 0))
    c[m] = col


def rect(c, x, y, w, h, col):
    c[max(0, y):y + h, max(0, x):x + w] = col


def ellipse(c, cx, cy, rx, ry, col):
    h, w = c.shape
    ys, xs = np.mgrid[0:h, 0:w]
    c[((xs + 0.5 - cx) / rx) ** 2 + ((ys + 0.5 - cy) / ry) ** 2 <= 1] = col


def outline(c, col=1):
    m = c > 0
    o = np.zeros_like(m)
    o[1:, :] |= m[:-1, :]; o[:-1, :] |= m[1:, :]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    c[o & ~m] = col


def yacht(lean):
    """32x32, back view. lean -1/0/1 tips the mast and sail."""
    c = canvas(32, 32)
    ellipse(c, 16, 29, 13, 2.6, 13)                         # shadow on the sand
    rect(c, 4, 27, 3, 2, 12); rect(c, 25, 27, 3, 2, 12)     # runner blades
    rect(c, 6, 25, 20, 2, 12)                               # cross-beam
    tri(c, [(7, 19), (25, 19), (16, 27.5)], 3)              # hull from behind
    tri(c, [(9, 19), (23, 19), (16, 26)], 4)
    rect(c, 8, 19, 16, 2, 5)                                # gunwale
    rect(c, 15, 21, 2, 3, 2)                                # rudder post
    top = 16 + 3 * lean
    for y in range(2, 20):                                  # mast, tipped by the lean
        x = int(round(16 + (top - 16) * (20 - y) / 18))
        c[y, x] = 2
    # mainsail: a tall triangle to starboard of the mast; jib to port
    tri(c, [(top + 1, 3), (top + 1 + (16 - top) * 0.9, 18), (top + 11 - 2 * lean, 18)], 6)
    tri(c, [(top + 1, 6), (top + 1 + (16 - top) * 0.6, 17), (top + 8 - 2 * lean, 17)], 9)
    tri(c, [(top - 1, 5), (top - 8 - 2 * lean, 17), (top - 1 + (16 - top) * 0.7, 17)], 7)
    rect(c, top, 1, 2, 2, 11)                               # pennant
    rect(c, top + 2, 1, 3, 1, 10)
    outline(c)
    return c


def tower(lit, w=32, h=64):
    """A lighthouse billboard (32x64), lamp room on top."""
    c = canvas(32, 64)
    ellipse(c, 16, 60, 14, 3.5, 14)                         # rock at the foot
    for y in range(18, 60):                                 # tapering stone column
        half = 5 + (y - 18) * 4.0 / 42
        x0, x1 = int(16 - half), int(round(16 + half))
        c[y, x0:x1] = 4
        c[y, x0:x0 + 2] = 3
        c[y, x1 - 2:x1] = 5
        if (y // 9) % 2 == 1:
            c[y, x0 + 2:x1 - 2] = 10 if y < 50 else 4       # keeper's bands
    rect(c, 9, 16, 14, 3, 2)                                # gallery
    rect(c, 11, 8, 10, 8, 7)                                # lamp room glass
    rect(c, 13, 9, 6, 6, 8)
    rect(c, 15, 8, 2, 8, 2)
    tri(c, [(10, 8), (22, 8), (16, 2)], 9)                  # cap
    rect(c, 15, 0, 2, 3, 2)
    outline(c)
    return c


def town():
    """A stilt town on its rock, 32x32."""
    c = canvas(32, 32)
    ellipse(c, 16, 27, 15, 5, 9)
    ellipse(c, 16, 28, 13, 3.5, 8)
    for (x, y, w, h) in ((4, 16, 8, 7), (13, 12, 9, 10), (22, 17, 7, 6)):
        rect(c, x, y, w, h, 3)
        rect(c, x + 1, y + 1, w - 2, 2, 4)
        tri(c, [(x - 1, y), (x + w + 1, y), (x + w / 2, y - 5)], 6)
        tri(c, [(x + w / 2, y - 5), (x + w + 1, y), (x + w / 2, y)], 5)
        rect(c, x + w // 2 - 1, y + h - 4, 2, 3, 12)        # a lit window
    rect(c, 2, 23, 28, 1, 2)                                # the boardwalk
    outline(c)
    return c


def marker():
    c = canvas(16, 16)
    tri(c, [(3, 2), (13, 2), (8, 10)], 4)
    tri(c, [(5, 3), (11, 3), (8, 8)], 5)
    rect(c, 7, 11, 2, 3, 3)
    outline(c)
    return c


def flare(r):
    """A lit lamp's glow for the relighting vista (palette 2): a white core,
    yellow halo and four short rays, 16x16."""
    c = canvas(16, 16)
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            d = math.hypot(dx, dy)
            ray = (abs(dx) < 0.8 or abs(dy) < 0.8) and d < r + 0.5
            if d < r * 0.35:
                c[y, x] = 15
            elif d < r * 0.6:
                c[y, x] = 8
            elif d < r * 0.85 or ray:
                c[y, x] = 13 if not ray or d < r * 0.85 else 7
    return c


def shrink(c, w, h, pal):
    """Area-average a paletted canvas down to w x h, back to the palette."""
    rgb = np.array(OBJ_PALS[pal], np.float32)[c]
    alpha = (c > 0).astype(np.float32)
    H, W = c.shape
    fy, fx = H // h, W // w
    a = alpha.reshape(h, fy, w, fx).mean((1, 3))
    col = (rgb * alpha[..., None]).reshape(h, fy, w, fx, 3).sum((1, 3)) / np.maximum(1e-6, alpha.reshape(h, fy, w, fx).sum((1, 3)))[..., None]
    palarr = np.array(OBJ_PALS[pal][1:], np.float32)
    idx = ((col[:, :, None, :] - palarr[None, None]) ** 2).sum(3).argmin(2) + 1
    out = np.where(a >= 0.4, idx, 0).astype(np.int8)
    return out


def obj_sheet():
    sheet = np.zeros((64, 128), np.int8)
    def put(c, tx, ty):
        h, w = c.shape
        sheet[ty * 8:ty * 8 + h, tx * 8:tx * 8 + w] = c
    for i, lean in enumerate((0, -1, 1)):
        put(yacht(lean), i * 4, 0)
    t = tower(False)
    put(t, 12, 0)                                   # large tower 32x64 at (12,0)
    put(shrink(t, 16, 32, 1), 0, 4)                 # medium 16x32 at (0,4)
    small = canvas(16, 16)
    small[0:16, 4:12] = shrink(t, 8, 16, 1)
    put(small, 2, 4)                                # small 16x16 at (2,4)
    tw = town()
    put(tw, 4, 4)                                   # large town 32x32 at (4,4)
    put(shrink(tw, 16, 16, 3), 8, 4)                # medium 16x16 at (8,4)
    tiny = canvas(16, 16)
    tiny[8:16, 4:12] = shrink(tw, 8, 8, 3)
    put(tiny, 10, 4)                                # small at (10,4)
    put(marker(), 2, 6)                             # dock marker 16x16 at (2,6)
    put(flare(7.5), 8, 6)                           # lamp flare, big (the vista, field/stage.asm) at (8,6)
    put(flare(5.0), 10, 6)                          # and small at (10,6): the two alternate
    tiles = []
    for ty in range(8):
        for tx in range(16):
            tiles.append(gfx.encode_tile(sheet[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8].reshape(-1).tolist(), 4))
    return sheet, b''.join(tiles)


# ---------------------------------------------------------------------------
# Perspective HDMA tables
# ---------------------------------------------------------------------------
def fix88(v):
    return int(round(max(-127.99, min(127.99, v)) * 256)) & 0xFFFF


def line_scale(l):
    return min(SCALE_MAX, KS / max(1e-6, l - HORIZON))


def hdma_tables(heading):
    a = heading * 2 * math.pi / HEADINGS
    sn, cs = math.sin(a), math.cos(a)
    ab, cd = bytearray(), bytearray()
    sky = (fix88(0), fix88(24), fix88(0), fix88(24))
    def entry(buf, w0, w1):
        buf += bytes([w0 & 0xFF, w0 >> 8, w1 & 0xFF, w1 >> 8])
    ab.append(SKY_LINES); entry(ab, sky[0], sky[1])
    cd.append(SKY_LINES); entry(cd, sky[2], sky[3])
    lines = list(range(SKY_LINES, 224))
    for chunk in (lines[:127], lines[127:]):
        ab.append(0x80 | len(chunk)); cd.append(0x80 | len(chunk))
        for l in chunk:
            s = line_scale(l)
            dist = s * FOCAL
            entry(ab, fix88(s * cs), fix88(dist * sn / (l + VOFS_PAD)))
            entry(cd, fix88(s * sn), fix88(-dist * cs / (l + VOFS_PAD)))
    ab.append(0); cd.append(0)
    return bytes(ab), bytes(cd)


SKY_TOP = (70, 104, 160)
SKY_LOW = (150, 172, 200)


def sky_table():
    """HDMA ch4, mode 3 to CGADD/CGDATA: colour 0 per line (sky, then haze)."""
    out = bytearray()
    rows = []
    for l in range(SKY_LINES + 1):
        t = min(1.0, l / SKY_LINES)
        c = [int(SKY_TOP[k] * (1 - t) + HAZE[k] * t) for k in range(3)]
        v = gfx.rgb_to_bgr555(*c)
        rows.append(bytes([0, 0, v & 0xFF, v >> 8]))
    out.append(0x80 | len(rows)); out += b''.join(rows)
    out.append(0)
    return bytes(out)


def fog_table():
    """HDMA ch5, mode 2 to COLDATA: haze added to the plane, strongest at the horizon."""
    out = bytearray()
    rows = []
    for l in range(SKY_LINES, 224):
        d = line_scale(l) * FOCAL
        t = max(0.0, min(1.0, (d - 420) / 1300))
        rg = int(round(t * 12)); b = int(round(t * 11))    # deep sea + full fog ~ the sky's last line
        rows.append(bytes([0x60 | rg, 0x80 | b]))
    # the plane starts at HORIZON, above SKY_LINES (M7SEL turns on there): those lines are the farthest
    # sea and take the full haze too (they showed as a dark raw-sea band, r2)
    full = rows[0]
    out.append(HORIZON); out += bytes([0x60, 0x80])
    out.append(0x80 | (SKY_LINES - HORIZON)); out += full * (SKY_LINES - HORIZON)
    for chunk in (rows[:127], rows[127:]):
        out.append(0x80 | len(chunk)); out += b''.join(chunk)
    out.append(0)
    return bytes(out)


# ---------------------------------------------------------------------------
# Places: docks (sail up to one and press A) and landmarks (billboards)
# ---------------------------------------------------------------------------
# dock: place, world x, y, target map, tile x, y, facing, condition ('' = always, 'FLAG' or '!FLAG'),
# launch (plane cell x, y, facing) where `w6_sail_<place>` (build/scripts/gen_world.evt) puts the Gristle
DOCKS = [
    ('brindle', 268, 924, 'brindle_bay', 20, 12, 'up', '', (34, 118, 'down')),   # the pier (ts_brindle)
    ('gallow', 318, 668, 'gallow_harbour', 8, 11, 'up', '', (40, 86, 'down')),   # the Gristle's mooring (harbour floor)
    ('hask', 712, 736, 'hask', 18, 34, 'up', '', (89, 95, 'down')),
    ('skerry', 876, 900, 'skerry_isle', 17, 28, 'up', '', (107, 115, 'left')),
    ('gale', 868, 236, 'gale_isle', 17, 26, 'up', 'SKERRY_LIT', (110, 29, 'right')),
    ('mire', 444, 932, 'mire_isle', 17, 26, 'up', 'IA_DONE', (55, 116, 'up')),
    # Interlude A only: the Tidewife camp in the abbey's precinct court (the race's goal)
    ('abbey', 562, 742, 'abbey_court', 19, 34, 'up', 'IA_RACE', (70, 93, 'down')),
    ('lantern', 604, 386, 'veil_quay', 23, 21, 'up', 'MIRE_LIT', (75, 49, 'down')),     # Veil's south quay (the Veil Lantern)
    # Interlude A, the race lost: world.asm docks here by force when the last WorldCreep cell goes in
    # (IA_SLOW); Gale Rock's isle init tells it and the race starts again from its landing
    ('race_lost', 868, 236, 'gale_isle', 17, 26, 'up', 'IA_SLOW', (110, 29, 'right')),
    # Interlude B: the Tern's picket under the Rime Shelf's ice cliff (IB_READY: any boarding once the
    # Mire Light and the Veil Lantern both burn, see check_docks); then the Rime Light, over the ice
    ('shelf', 424, 214, 'shelf_edge', 16, 22, 'up', 'IB_READY', (53, 28, 'down')),
    ('rime', 380, 100, 'rime_isle', 20, 32, 'up', 'IB_DONE', (47, 13, 'down')),
]
ICE_DOCKS = {'rime'}     # launch cells on the ice (sailable with the lantern mast, world.asm WorldSpeed)
# landmark: world x, y, kind (0 tower, 1 town), flag that lights a tower ('' never)
MARKS = [
    (250, 860, 1, ''), (330, 610, 1, ''), (560, 690, 1, ''), (600, 330, 1, ''), (720, 690, 1, ''),
    (590, 175, 0, ''), (880, 860, 0, 'SKERRY_LIT'), (870, 200, 0, 'GALE_LIT'),
    (440, 950, 0, 'MIRE_LIT'), (600, 300, 0, 'VEIL_LIT'), (380, 70, 0, 'RIME_LIT'),
]
# the Sump's first step comes in during Interlude A (WorldCreep below runs it cell by cell
# while the race is on); its second step comes with the Mire Light
TIDE_FLAGS = {'skerries': ['SKERRY_LIT', ''], 'squall': ['GALE_LIT', ''], 'sump': ['IA_DONE', 'MIRE_LIT'],
              'veilreach': ['VEIL_LIT', ''], 'rime': ['RIME_LIT', ''], 'shoals': ['', '']}
DIRS = {'down': 0, 'up': 1, 'left': 2, 'right': 3}
CREEP_BASIN = 'sump'     # Interlude A: this basin's step 1 comes in while you sail (field/world.asm WorldCreep)
CREEP_RATE = 7           # frames a cell


def flag_ref(cond):
    if not cond:
        return '0'
    if cond.startswith('!'):
        return f'F_{cond[1:]} | $8000'
    return f'F_{cond}'


def write(d):
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)

    def db(data, per=32):
        data = bytes(data)
        return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per]) for i in range(0, len(data), per))
    chars = bytes(d['chars'].reshape(-1).astype(np.uint8))
    terr = bytes(((d['terr'].astype(int) & 15) | (d['region'].astype(int) << 4)).astype(np.uint8))
    pal = [tuple(int(v) for v in c) for c in d['pal']]
    sheet, obj = obj_sheet()
    L = ['; generated by tools/art/m7world.py (the sand-yacht world map)',
         f'WORLD_HORIZON = {HORIZON}', f'WORLD_KS = {KS}', f'WORLD_FOCAL = {FOCAL}', f'WORLD_VPAD = {VOFS_PAD}',
         f'WORLD_BACK = {YACHT_BACK}', f'WORLD_YACHT_LINE = {HORIZON + KS * FOCAL // YACHT_BACK}',
         f'WORLD_NDOCKS = {len(DOCKS)}', f'WORLD_DOCK_RACE_LOST = {[d[0] for d in DOCKS].index("race_lost") * 12}', f'WORLD_NMARKS = {len(MARKS)}', f'WORLD_NREGIONS = {len(REGIONS)}',
         f'WORLD_NBASINS = {len(BASINS)}', f'WORLD_NCOLS = {NCOL}',
         ''.join(f'WC_{n.upper()} = {i}\n' for i, n in enumerate(CLASS_NAMES)),
         '.org $E18000', 'WorldChr:', db(chars), 'WorldTerrain:', db(terr),
         '.org $E28000', 'WorldMap:', db(bytes(d['map'].astype(np.uint8))),
         'WorldPal:', db(gfx.palette_bytes(pal)),
         'WorldObjPal:', db(b''.join(gfx.palette_bytes(OBJ_PALS[k]) for k in range(5))),
         'WorldSky:', db(sky_table()), 'WorldFog:', db(fog_table()),
         '; docks: x, y (words), condition flag (bit 15 = unless; 0 = always), map id, tile x, tile y, facing (bytes) + pad',
         'WorldDocks:']
    for name, x, y, mp, tx, ty, dr, cond, _ in DOCKS:
        L.append(f' .dw {x}, {y}, {flag_ref(cond)}, MAP_{mp.upper()}\n .db {tx}, {ty}, {DIRS[dr]}, 0')
    L.append('; landmarks: x, y, kind (0 tower, 1 town), flag that lights it (0 = never)')
    L.append('WorldMarks:')
    for x, y, k, f in MARKS:
        L.append(f' .dw {x}, {y}, {k}, {flag_ref(f)}')
    L.append('; regions: encounter group per region (high nibble of a terrain byte)')
    L.append('WorldRegions:')
    L.append(' .dw ' + ', '.join(f'ENC_{g.upper()}' for _, g in REGIONS))
    L.append('.org $E38000')
    L.append('WorldObj:')
    L.append(db(obj))
    # the tide: per basin, step 1 and step 2 lists; the flag that raises each step
    L.append('; tide: per basin (order of BASINS) a word pointer to step 1, step 2 lists, then the flags')
    L.append('WorldTideTable:')
    for bi, b in enumerate(BASINS):
        fl = TIDE_FLAGS.get(b[0], ['', ''])
        L.append(f' .dw WorldTide_{bi}_1 & $FFFF, WorldTide_{bi}_2 & $FFFF, {flag_ref(fl[0])}, {flag_ref(fl[1])}')
    for bi, b in enumerate(BASINS):
        for step in (1, 2):
            items = [t for t in d['tide'] if t[0] == bi and t[1] == step]
            L.append(f'WorldTide_{bi}_{step}:')
            if not items:
                L.append(' .dw 0')
                continue
            _, _, cells, labs, ccls = items[0]
            # deepest first: the relighting vista (field/stage.asm) brings a step in cell by cell
            # in list order, so the water spreads out from the basin floor; WorldTideApply doesn't care
            order = sorted(range(len(cells)), key=lambda i: (float(d['e'][(int(cells[i]) // C) * 8 + 4, (int(cells[i]) % C) * 8 + 4]), i))
            cells = [cells[i] for i in order]
            labs = [labs[i] for i in order]
            ccls = [ccls[i] for i in order]
            reg = [d['region'][int(c)] for c in cells]
            L.append(f' .dw {len(cells)}')
            body = bytearray()
            for c, t, k, r in zip(cells, labs, ccls, reg):
                body += bytes([int(c) & 0xFF, int(c) >> 8, int(t), (int(k) & 15) | (int(r) << 4)])
            L.append(db(body))
    # Interlude A's tide race: the Sump's step 1 cells, from the deepest outward
    bi = [b[0] for b in BASINS].index(CREEP_BASIN)
    _, _, cells, labs, ccls = [t for t in d['tide'] if t[0] == bi and t[1] == 1][0]
    order = sorted(range(len(cells)), key=lambda i: (float(d['e'][(cells[i] // C) * 8 + 4, (cells[i] % C) * 8 + 4]), i))
    L.append(f'WORLD_NCREEP = {len(cells)}')
    L.append('; creep: cell (word), char, terrain; the race applies one entry every WORLD_CREEP_RATE frames')
    L.append(f'WORLD_CREEP_RATE = {CREEP_RATE}')
    L.append('WorldCreep:')
    body = bytearray()
    for i in order:
        c = int(cells[i])
        body += bytes([c & 0xFF, c >> 8, int(labs[i]), (int(ccls[i]) & 15) | (int(d['region'][c]) << 4)])
    L.append(db(body))
    # perspective tables: pack whole headings per bank from $E4
    L.append('; per heading: table bank (byte), ch1 table address, ch2 table address (words), pad')
    L.append('WorldHdma:')
    tabs = [hdma_tables(h) for h in range(HEADINGS)]
    size = len(tabs[0][0]) + len(tabs[0][1])
    per_bank = 32768 // size
    bodies = []
    for h, (ab, cd) in enumerate(tabs):
        bank = 0xE4 + h // per_bank
        L.append(f' .db ${bank:02X}\n .dw WH{h}a & $FFFF, WH{h}c & $FFFF\n .db 0')
    for h, (ab, cd) in enumerate(tabs):
        if h % per_bank == 0:
            bodies.append(f'.org ${0xE4 + h // per_bank:02X}8000')
        bodies += [f'WH{h}a:', db(ab), f'WH{h}c:', db(cd)]
    L += bodies
    open(os.path.join(out, 'world.asm'), 'w').write('\n'.join(L) + '\n')
    from PIL import Image
    pal_rgb = np.array([(255, 0, 255)] + [OBJ_PALS[0][i] for i in range(1, 16)], np.uint8)
    Image.fromarray(np.array(OBJ_PALS[1], np.uint8)[np.clip(sheet, 0, 15)], 'RGB').resize((512, 256), 0).save(os.path.join(out, 'world_obj.png'))
    return per_bank


def check_docks(d):
    """Every launch cell must be sailable, and near its dock."""
    terr = d['terr']
    open_cls = {SAND, MUD, SALT, WET, LANE}
    gen = ['# generated by tools/art/m7world.py: board the Gristle at a dock']
    for name, x, y, mp, tx, ty, dr, cond, (lx, ly, ld) in DOCKS:
        k = int(terr[ly * C + lx])
        if k not in open_cls and not (name in ICE_DOCKS and k == ICE):
            raise SystemExit(f'dock {name}: launch cell {lx},{ly} is {CLASS_NAMES[k]}')
        dist = math.hypot(lx * 8 + 4 - x, ly * 8 + 4 - y)
        if dist > 60:
            raise SystemExit(f'dock {name}: launch cell is {dist:.0f} px from the dock')
        # Interlude B opens (the 'shelf' dock) at the first boarding with both tier-2 towers lit
        gen += [f'script w6_sail_{name}', '  ifnot MIRE_LIT -> go', '  ifnot VEIL_LIT -> go', '  setflag IB_READY',
                'go:', f'  warp world {lx} {ly} {ld}', '  end', '']
    path = os.path.join(ROOT, 'build', 'scripts', 'gen_world.evt')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write('\n'.join(gen) + '\n')


def main():
    d = build()
    check_docks(d)
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)
    preview(d, os.path.join(out, 'world_plane.png'))
    pb = write(d)
    print(f'world map: {NCHR} chars, tide cells {sum(len(t[2]) for t in d["tide"])}, {pb} headings a bank')


if __name__ == '__main__':
    main()
