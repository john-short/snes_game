"""Seabed tileset: the Dry Flats, the floor of the drained Lantern Sea.

Key light: hazy noon from the upper left, a pale sky over cracked mud. The
palette leans warm grey-tan in the light and blue-grey in the shade, with the
last water (the Mawline trench, tide pools) a deep cold teal.

Ground is cracked mud ('mud', variants), with auto-tiled patches of wet sand
('wet'), salt crust ('salt') and the shell-grit Varrin trail ('trail', no
encounters). Islands rise as plateaus ('isle': scrub and rock seen from
above) with two-cell faces ('isle_face2'/'isle_face') that still carry the
old tide line: a green algae band and a crust of barnacles at the foot.

Palettes
  1 ground   mud, cracks, wet sand, salt, shell grit
  2 isle     scrub greens, cliff stone, algae band, barnacles
  3 water    trench and pools: rim, shallows, deep, shimmer (cycled)
  4 flora    dried kelp, faded coral, sea fans, anemones
  5 wreck    hull timber, rusted iron, rope, bone, buoy paint
  6 light    the dead lantern buoy's glass, Gull Cave mouth darkness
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


PALS = [
    # 1 ground
    H('#2a2018', '#4a3e30', '#6c5c46', '#887656', '#a28e6a', '#bca984', '#d4c4a0',
      '#5e5040', '#7a6a50', '#e8e2d2', '#cfc6ae', '#c8b898', '#ece2c6', '#584a38', '#9a8a70'),
    # 2 isle
    # cliff stone = the mud's own tones so isle edges blend into palette-1 mud exactly
    H('#18140f', '#2e3a22', '#4a6236', '#6c8a46', '#94ae5c', '#4a3e30', '#6c5c46', '#887656',
      '#a28e6a', '#bca984', '#2e4a34', '#4a7a52', '#dcd6c6', '#a8a294', '#d4c4a0'),
    # 3 water
    H('#0a1218', '#3a3024', '#2a5a62', '#3c7a7e', '#1c4a5c', '#123446', '#0c2232',
      '#4a96a8', '#7cc4d0', '#c4eef0', '#eaf6f2', '#4e4232', '#665844', '#2a2018', '#887656'),
    # 4 flora
    H('#1c140c', '#3a3a1c', '#5a5a28', '#7a7a38', '#9a9446', '#7a3a32', '#b0604a', '#d88a68',
      '#f4bc94', '#5a3460', '#8a5a88', '#b88ab0', '#c06070', '#e8a0a0', '#4a3a24'),
    # 5 wreck
    H('#140c08', '#3a2618', '#5a3c24', '#7a5634', '#9c7448', '#c09a68', '#5a2c1c', '#8c4a2a',
      '#b87040', '#a08858', '#d8d0b8', '#f4eedc', '#a83a2a', '#d86040', '#30302c'),
    # 6 light
    H('#0c0c10', '#1a1a20', '#2a2a32', '#5a6070', '#9aa8b8', '#e0e8f0', '#e09040', '#f8c060',
      '#fff0a0', '#404850', '#000000', '#000000', '#000000', '#000000', '#000000'),
]

# ground (palette 1)
G_OUT, CRACK = P(1, 1), P(1, 2)
MUD = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]       # dark .. light
WET = [P(1, 8), P(1, 9)]
SALT = [P(1, 11), P(1, 10)]
GRIT = [P(1, 12), P(1, 13)]
MUD_SH, MUD_MID = P(1, 14), P(1, 15)
# isle (palette 2)
I_OUT = P(2, 1)
SCRUB = [P(2, 2), P(2, 3), P(2, 4), P(2, 5)]
ST = [P(2, 6), P(2, 7), P(2, 8), P(2, 9), P(2, 10)]       # cliff stone dark .. light
ALG = [P(2, 11), P(2, 12)]
BARN = [P(2, 14), P(2, 13)]
DIRT = P(2, 15)                                           # = MUD[4]
# water (palette 3)
W_OUT, W_RIM, W_SH1, W_SH2, W_MID, W_DEEP, W_DEEP2 = (P(3, 1), P(3, 2), P(3, 3), P(3, 4), P(3, 5),
                                                     P(3, 6), P(3, 7))
SHIM = [P(3, 8), P(3, 9), P(3, 10)]                       # cycled
FOAM = P(3, 11)
WMUD = [P(3, 12), P(3, 13), P(3, 15)]
# flora (palette 4)
F_OUT = P(4, 1)
KELP = [P(4, 2), P(4, 3), P(4, 4), P(4, 5)]
CORAL = [P(4, 6), P(4, 7), P(4, 8), P(4, 9)]
FAN = [P(4, 10), P(4, 11), P(4, 12)]
ANEM = [P(4, 13), P(4, 14)]
STALK = P(4, 15)
# wreck (palette 5)
X_OUT = P(5, 1)
WOOD = [P(5, 2), P(5, 3), P(5, 4), P(5, 5), P(5, 6)]
RUST = [P(5, 7), P(5, 8), P(5, 9)]
ROPE = P(5, 10)
BONE = [P(5, 11), P(5, 12)]
PAINT = [P(5, 13), P(5, 14)]
IRON = P(5, 15)
# light (palette 6)
DARK = [P(6, 1), P(6, 2), P(6, 3)]
GLASS = [P(6, 4), P(6, 5), P(6, 6)]


def _walk(c, r, x, y, n, col, lit, ang):
    """A wandering crack of n steps from (x, y), wrapping (tiles seamlessly)."""
    import math as _m
    for _ in range(n):
        ang += r.uniform(-0.7, 0.7)
        x += _m.cos(ang); y += _m.sin(ang)
        xi, yi = int(round(x)) % 16, int(round(y)) % 16
        c.set(xi, yi, col)
        if lit is not None and c.get((xi + 1) % 16, (yi + 1) % 16) != col:
            c.set((xi + 1) % 16, (yi + 1) % 16, lit)
    return x, y, ang


def mud_tex(seed, cracks=0, dark=0.0):
    """Sun-dried mud: soft mottling; `cracks` wandering crack lines (curled,
    lit edge below/right of each)."""
    c = K.tex(16, 16, [MUD[1], MUD[2], MUD[2], MUD[3]], scale=7, seed=seed, contrast=0.4, bias=-dark)
    r = random.Random(seed)
    for k in range(cracks):
        x, y, ang = _walk(c, r, r.randrange(16), r.randrange(16), r.randrange(7, 13), CRACK, MUD[3],
                          r.uniform(0, 6.3))
        if k == 0 and cracks > 1:            # a fork off the first crack
            _walk(c, r, x, y, 5, CRACK, MUD[3], ang + 1.4)
    for _ in range(2):                       # a pale fleck or two
        c.set(r.randrange(16), r.randrange(16), MUD[4])
    return c


def mud32_tex(seed):
    """The Flats' ground: a 32x32 block (4 cells) of sun-dried mud with
    large-scale mottling and a crack network that crosses cell edges, so the
    16-px period disappears; maps lay it in 2x2-cell blocks, each block one of
    the four flips (free tiles), chosen by noise (ch2.mud_pattern)."""
    c = K.tex(32, 32, [MUD[1], MUD[2], MUD[2], MUD[3]], scale=11, seed=seed, contrast=0.85)
    fine = K.tex(32, 32, [MUD[1], MUD[2], MUD[3]], scale=3, seed=seed + 1, contrast=0.6)
    for y in range(32):
        for x in range(32):
            if (x * 7 + y * 3) % 9 == 0:
                c.px[y][x] = fine.px[y][x]
    r = random.Random(seed)

    def walk(x, y, n, ang):
        for _ in range(n):
            ang += r.uniform(-0.5, 0.5)
            x += math.cos(ang); y += math.sin(ang)
            xi, yi = int(round(x)) % 32, int(round(y)) % 32
            c.px[yi][xi] = CRACK
            if c.px[(yi + 1) % 32][(xi + 1) % 32] != CRACK:
                c.px[(yi + 1) % 32][(xi + 1) % 32] = MUD[3]
        return x, y, ang
    for k in range(2):                        # two long cracks that cross cell edges, one fork
        x, y, ang = walk(r.uniform(4, 28), r.uniform(4, 28), r.randrange(13, 19), r.uniform(0, 6.3))
        if k < 1:
            walk(x, y, r.randrange(6, 10), ang + r.choice((-1.3, 1.3)))
    for _ in range(6):                        # pale flecks and a few pebbles
        x, y = r.randrange(32), r.randrange(32)
        c.px[y][x] = MUD[4]
    for _ in range(3):
        x, y = r.randrange(31), r.randrange(31)
        c.px[y][x] = MUD[4]; c.px[y][x + 1] = MUD[3]; c.px[y + 1][x] = MUD[1]; c.px[y + 1][x + 1] = MUD[1]
    return c


def heath64_tex(seed):
    """The pilgrim road's ground (early-art r5): raised old seabed gone to heath. A 64x64 wrapped
    block of packed peaty earth and short grass (palette 1 MUD) with big clumps of heather (WET:
    dark shade on the lower right, SALT[0] bloom flecks), a few gorse sprigs (SALT[1]) and pale
    tussocks (GRIT). No crack network: that is the Flats'."""
    W = 64
    c = K.tex(W, W, [MUD[0], MUD[1], MUD[1], MUD[2]], scale=16, seed=seed, contrast=0.8)
    grass = K.tex(W, W, [MUD[1], MUD[2], MUD[3]], scale=4, seed=seed + 5, contrast=0.9)
    big = value_noise(W, W, 16, seed + 11)
    small = value_noise(W, W, 6, seed + 13)
    r = random.Random(seed)
    for y in range(W):
        for x in range(W):
            if big[y][x] > 0.5 and (x * 5 + y * 3) % 4:
                c.px[y][x] = grass.px[y][x]             # short grass over the earth in big soft fields
    heather = [[big[y][x] * 0.85 + small[y][x] * 0.3 > 0.84 for x in range(W)] for y in range(W)]
    for y in range(W):
        for x in range(W):
            if heather[y][x]:
                below = heather[(y + 1) % W][x] and heather[y][(x + 1) % W]
                c.px[y][x] = WET[1] if below else WET[0]
                if below and (x * 7 + y * 11) % 13 == 0:
                    c.px[y][x] = SALT[0]                # heather bloom
            elif heather[(y - 1) % W][(x - 1) % W]:
                c.px[y][x] = MUD[0]                     # the clump's shadow, down-right
    for _ in range(9):                                  # gorse sprigs and tussocks in the open ground
        x, y = r.randrange(W), r.randrange(W)
        if heather[y][x]:
            continue
        if r.random() < 0.4:
            for (dx, dy) in ((0, 0), (1, -1), (-1, -1), (0, -2)):
                c.px[(y + dy) % W][(x + dx) % W] = SALT[1]
            c.px[(y + 1) % W][(x + 1) % W] = MUD[0]
        else:
            for (dx, dy, k) in ((0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, -1, 1), (-1, -2, 1), (1, -2, 1)):
                c.px[(y + dy) % W][(x + dx) % W] = GRIT[k]
            c.px[(y + 1) % W][x] = MUD[0]
    return c


def mud64_tex(seed):
    """The Flats' ground: a 64x64 block (16 cells) of sun-dried mud that tiles
    seamlessly. Cracks form a connected polygon network at two sizes (a
    Voronoi net, wrapped at 64 px): heavy 2-px cracks around big plates, and
    broken 1-px cracks splitting them into smaller ones, each with a lit lip
    below-right. Maps lay it continuously in 4x4-cell blocks
    (ch2.mud_pattern), so cracks join across every cell edge (art-r3 F4)."""
    W = 64
    c = K.tex(W, W, [MUD[1], MUD[2], MUD[2], MUD[3]], scale=13, seed=seed, contrast=0.85)
    fine = K.tex(W, W, [MUD[1], MUD[2], MUD[3]], scale=3, seed=seed + 1, contrast=0.6)
    for y in range(W):
        for x in range(W):
            if (x * 7 + y * 3) % 9 == 0:
                c.px[y][x] = fine.px[y][x]
    r = random.Random(seed)
    jit = value_noise(W, W, 8, seed + 3)

    def net(n):
        pts = [(r.uniform(0, W), r.uniform(0, W)) for _ in range(n)]

        def edge(x, y):
            ds = sorted(min((x - px - ox) ** 2 + (y - py - oy) ** 2 for ox in (-W, 0, W) for oy in (-W, 0, W))
                        for px, py in pts)
            return ds[1] ** 0.5 - ds[0] ** 0.5
        return edge
    big, small = net(5), net(12)
    brk = value_noise(W, W, 6, seed + 7)
    crack = [[0] * W for _ in range(W)]
    for y in range(W):
        for x in range(W):
            j = (jit[y][x] - 0.5) * 1.6                    # wobble so edges aren't ruler-straight
            if big(x + 0.5 + j, y + 0.5 - j) < 1.05:
                crack[y][x] = 2
            elif small(x + 0.5 - j, y + 0.5 + j) < 0.6 and brk[y][x] > 0.5:
                crack[y][x] = 1
    for y in range(W):
        for x in range(W):
            if crack[y][x]:
                c.px[y][x] = CRACK
                lx, ly = (x + 1) % W, (y + 1) % W
                if not crack[ly][lx]:
                    c.px[ly][lx] = MUD[3]
    for _ in range(18):                       # pale flecks and a few pebbles
        x, y = r.randrange(W), r.randrange(W)
        if not crack[y][x]:
            c.px[y][x] = MUD[4]
    for _ in range(8):
        x, y = r.randrange(W - 1), r.randrange(W - 1)
        c.px[y][x] = MUD[4]; c.px[y][x + 1] = MUD[3]; c.px[y + 1][x] = MUD[1]; c.px[y + 1][x + 1] = MUD[1]
    return c


def silt_tex(seed):
    """Settled silt: the cracked mud's colours, low contrast, tiling at 16 px; two hairline cracks
    that break off, so open ground reads quiet next to the plates (Shoals, ch5-6 field art r1)."""
    c = K.tex(16, 16, [MUD[1], MUD[2], MUD[2], MUD[2]], scale=5, seed=seed, contrast=0.45)
    r = random.Random(seed)
    for (x, y, dx, n) in ((2, 4, 1, 6), (9, 11, -1, 5)):
        for k in range(n):
            xx, yy = (x + k * dx) % 16, (y + (k // 2)) % 16
            c.px[yy][xx] = MUD[0]
    for _ in range(5):
        c.px[r.randrange(16)][r.randrange(16)] = MUD[3]
    return c


def slope_pieces(inner, outer, soft=3.0, wobble=2.6, seed=8, prefix='trail', depth=0, edge=None, edge2=None,
                 rim=None, rim_w=3.0, rim_out=None):
    """Edge cells for shallow (2:1) and steep (1:2) runs of an auto-tiled
    terrain, matching its straight edges `depth` px inside the cell. Shallow,
    descending to the right, per period of 2 cells across and 1 down:
    '<prefix>_s2a'/'s2b' carry the top edge (y = depth + x/2, left and right
    cell), 's2c'/'s2d' the bottom edge of a 2-cell band. Steep, drifting right,
    per period of 1 across and 2 down: 's1a'/'s1b' a left edge (x = depth +
    y/2, upper and lower cell), 's1c'/'s1d' a right edge. Ascending and
    left-drifting runs use the same cells mirrored (no tiles): mapkit.slope_run
    for a 2-cell trail, mapkit.river for two independent banks. edge/edge2:
    colours on the terrain's outermost pixels; rim: texture for rim_w px
    outside (a wet band), as soft_quadrants draws them."""
    out = {}
    n = value_noise(64, 64, 6, seed + 40)

    def piece(dist, ox, oy):
        c = Canvas(16, 16)
        for y in range(16):
            for x in range(16):
                v = dist(ox + x + 0.5, oy + y + 0.5) + (n[(oy + y) % 64][(ox + x) % 64] - 0.5) * wobble
                if v > (K.bayer(x, y) - 0.5) * soft:
                    col = inner.px[y][x]
                    if edge is not None and v < 1.0:
                        col = edge
                    elif edge2 is not None and v < 2.0:
                        col = edge2
                elif rim is not None and v > -rim_w:
                    col = rim_out if rim_out is not None and v <= -rim_w + 1 else rim.px[y][x]
                else:
                    col = outer.px[y][x]
                c.px[y][x] = col
        return c
    d = depth
    out['s2a'] = piece(lambda X, Y: Y - d - X / 2, 0, 0)
    out['s2b'] = piece(lambda X, Y: Y - d - X / 2, 16, 0)
    out['s2c'] = piece(lambda X, Y: X / 2 - d - Y, 0, 0)
    out['s2d'] = piece(lambda X, Y: X / 2 - d - Y, 16, 0)
    out['s1a'] = piece(lambda X, Y: X - d - Y / 2, 0, 0)
    out['s1b'] = piece(lambda X, Y: X - d - Y / 2, 0, 16)
    out['s1c'] = piece(lambda X, Y: Y / 2 - d - X, 0, 0)
    out['s1d'] = piece(lambda X, Y: Y / 2 - d - X, 0, 16)
    return {f'{prefix}_{k}': v for k, v in out.items()}


def wet_tex(seed):
    c = K.tex(16, 16, [WET[0], WET[1], WET[1], MUD[1]], scale=5, seed=seed, contrast=0.6)
    r = random.Random(seed)
    for _ in range(3):                       # little worm casts
        x, y = r.randrange(1, 15), r.randrange(1, 15)
        c.set(x, y, MUD[2]); c.set(x + 1, y, WET[0])
    return c


def salt_tex(seed):
    """A salt crust: grey-cream plates split by a crazed polygon net of dark
    cracks with bright raised rims (Voronoi cells that tile at 16 px)."""
    c = K.tex(16, 16, [GRIT[0], SALT[0], SALT[0], MUD[4]], scale=4, seed=seed, contrast=0.5)
    r = random.Random(seed)
    pts = [(r.uniform(0, 16), r.uniform(0, 16)) for _ in range(5)]

    def near(x, y):
        ds = sorted(min(((x - px - ox) ** 2 + (y - py - oy) ** 2) for ox in (-16, 0, 16) for oy in (-16, 0, 16))
                    for px, py in pts)
        return ds[1] ** 0.5 - ds[0] ** 0.5
    for y in range(16):
        for x in range(16):
            e = near(x + 0.5, y + 0.5)
            if e < 0.9:
                c.px[y][x] = MUD[2]
            elif e < 1.8:
                c.px[y][x] = SALT[1]
    for _ in range(3):                       # mud showing through
        c.set(r.randrange(16), r.randrange(16), MUD[3])
    return c


def grit_tex(seed):
    c = K.tex(16, 16, [MUD[2], MUD[3], MUD[3], GRIT[0]], scale=3, seed=seed, contrast=0.7)
    r = random.Random(seed)
    for _ in range(5):                       # whole shells in the grit
        x, y = r.randrange(1, 15), r.randrange(1, 15)
        c.set(x, y, GRIT[1]); c.set(x + 1, y, MUD[3])
    return c


def scrub_tex(seed):
    c = K.tex(16, 16, [SCRUB[0], SCRUB[1], SCRUB[1], SCRUB[2]], scale=5, seed=seed, contrast=0.7)
    r = random.Random(seed)
    for _ in range(7):
        x, y = r.randrange(16), r.randrange(1, 16)
        c.set(x, y, SCRUB[3]); c.set(x, (y - 1) % 16, SCRUB[2])
    for _ in range(3):                       # bare stony patches
        x, y = r.randrange(16), r.randrange(16)
        c.set(x, y, ST[3]); c.set((x + 1) % 16, y, ST[2])
    return c


def dune_tex(seed=4):
    """The Shoals' dune tops: wind ripples on sand, tileable at 16 px. Two
    ripples per tile run at 1:2 down to the right (spaced 8 px, so each one
    carries on as the other in the next tile), sinuous and broken into dashes,
    each a lit crest over a shadowed lee: the palette's ends, so they survive
    the night palette."""
    c = K.tex(16, 16, [SCRUB[1], SCRUB[2], SCRUB[2], SCRUB[2]], scale=6, seed=seed, contrast=0.5)
    r = random.Random(seed)
    for k in range(2):
        base, gap0 = 3 + 8 * k, r.randrange(16)
        for x in range(16):
            if (x - gap0) % 16 < 3 and k == 0 or (x - gap0 - 7) % 16 < 2 and k == 1:
                continue                                 # the ripple breaks
            y = int(round(base + 0.5 * x + 0.9 * math.sin(2 * math.pi * x / 16 + k)))
            c.set(x, y % 16, SCRUB[3])                   # crest, lit from the north-west
            c.set(x, (y + 1) % 16, SCRUB[0])             # lee shadow
            if x % 3:
                c.set(x, (y + 2) % 16, SCRUB[1])         # soft lee
    for _ in range(3):                                   # shell grit and a dark pebble
        x, y = r.randrange(16), r.randrange(16)
        if c.px[y][x] == SCRUB[2]:
            c.set(x, y, ST[4] if r.random() < 0.6 else ST[1])
    return c


def scrub32():
    """Islet tops: 32-px scrub with irregular tufts and bare patches (no 16-px dot lattice)."""
    c = K.tex(32, 32, [SCRUB[0], SCRUB[1], SCRUB[1], SCRUB[2]], scale=9, seed=17, contrast=0.8)
    r = random.Random(17)
    for _ in range(9):
        x, y = r.randrange(32), r.randrange(1, 32)
        c.px[y][x] = SCRUB[3]; c.px[(y - 1) % 32][x] = SCRUB[2]
        if r.random() < 0.5:
            c.px[y][(x + 1) % 32] = SCRUB[2]
    for _ in range(3):
        x, y = r.randrange(32), r.randrange(32)
        c.px[y][x] = ST[3]; c.px[y][(x + 1) % 32] = ST[2]; c.px[(y + 1) % 32][x] = ST[2]
    return c


def pool32():
    """Pond water for stamps: glints scattered on a 32-px period (cycled colours), not in rows."""
    c = K.tex(32, 32, [W_DEEP2, W_DEEP, W_DEEP, W_MID], scale=9, seed=23, contrast=0.8)
    r = random.Random(23)
    for _ in range(7):
        x, y = r.randrange(31), r.randrange(32)
        c.px[y][x] = SHIM[r.randrange(3)]
        if r.random() < 0.6:
            c.px[y][x + 1] = SHIM[r.randrange(3)]
    return c


def isle_face(le, re_, part, seed, ground=None, foot=27):
    """16x16 piece of a 32-px island cliff (part 0 = top with scrub lip, 1 = base
    with the old tide line: algae band, barnacles, a wet dark foot). The lip
    hangs in tufts, the foot is ragged with rubble, and open ends (le/re_)
    curve back into the `ground` texture (palette-2 mud) instead of stopping
    at a straight black edge. `foot`/`seed` vary the piece between variants."""
    full = Canvas(16, 32)
    r = random.Random(seed)
    n = value_noise(16, 32, 4, seed)
    for y in range(32):
        for x in range(16):
            t = 1.0 - y / 44 + (n[y][x] - 0.5) * 0.5
            k = 4 if t > 0.9 else 3 if t > 0.7 else 2 if t > 0.45 else 1 if t > 0.25 else 0
            if (y + int(n[y][x] * 5) + (x // 5)) % 6 == 0:  # bedding planes, offset in blocks
                k = max(0, k - 1)
            full.px[y][x] = ST[k]
    for _ in range(3):                                     # cracks with a lit edge
        x = r.randrange(2, 14)
        y0 = r.randrange(5, 14)
        for y in range(y0, min(26, y0 + r.randrange(6, 12))):
            full.set(x, y, ST[0]); full.set(x + 1, y, ST[3])
            if r.random() < 0.25:
                x += r.choice((-1, 1))
    for x in range(16):                                    # the old tide line
        y = 21 + int(1.5 * math.sin(x * 0.5 + seed))
        full.set(x, y, ALG[1]); full.set(x, y + 1, ALG[0]); full.set(x, y + 2, ALG[0] if x % 3 else ST[0])
    for _ in range(9):                                     # barnacle crust under it
        x, y = r.randrange(0, 15), r.randrange(24, 28)
        full.set(x, y, BARN[1]); full.set(x + 1, y, BARN[0]); full.set(x, y + 1, BARN[0])
    # scrub lip: hanging tufts of different lengths
    for x in range(16):
        d = 2 + int(2.2 * value_noise(16, 1, 3, seed + 5)[0][x] * 2)
        if r.random() < 0.18:
            d += 2
        for y in range(d):
            full.set(x, y, SCRUB[2] if y < d - 1 else SCRUB[1])
        full.set(x, 0, SCRUB[3])
        if x % 3 == seed % 3:
            full.set(x, 1, SCRUB[3])
        full.set(x, d, I_OUT)
        full.set(x, d + 1, ST[0])                          # the lip's shadow on the rock
    # ragged foot: rock gives way to the ground with a dark wet edge and rubble
    fn = value_noise(16, 1, 3, seed + 9)[0]
    feet = [foot + int(round((fn[x] - 0.5) * 5)) for x in range(16)]
    for x in range(16):
        f = min(31, feet[x])
        full.set(x, f - 1, ST[0])
        for y in range(f, 32):
            full.set(x, y, ground.px[y - 16][x] if ground is not None else ST[1])
        if f < 32:
            full.set(x, f, I_OUT)
    for _ in range(3):                                     # fallen stones at the foot
        x = r.randrange(1, 14)
        y = min(30, feet[x] + r.randrange(1, 3))
        full.set(x, y, ST[3]); full.set(x + 1, y, ST[2]); full.set(x, y + 1, I_OUT); full.set(x + 1, y + 1, I_OUT)

    def end(xs):
        """Open end: the cliff curves back (rounded at the top, ragged lower)."""
        en = value_noise(1, 32, 4, seed + 13)
        for y in range(32):
            e = 2 + int(round((en[y][0] - 0.5) * 3))
            if y < 6:
                e += int(round((6 - y) ** 2 / 9.0))           # rounded top corner
            for i in range(16):
                x = xs(i)
                if i < e:
                    full.set(x, y, ground.px[(y + 16) % 16][x] if ground is not None else 0)
                elif i == e:
                    full.set(x, y, I_OUT)
                elif i == e + 1 and full.px[y][x] not in (I_OUT,):
                    full.set(x, y, ST[4] if xs(0) == 0 else ST[0])   # lit left ends, shaded right
    if le:
        end(lambda i: i)
    if re_:
        end(lambda i: 15 - i)
    if part is None:
        return full
    return full.sub(0, part * 16, 16, 16)


def isle_diag(seed, scrub, ground, ledge, foot=27):
    """45-degree island cliff for walls running down-left (plateau up-left,
    floor down-right): three 16x16 pieces that repeat along the diagonal.
    1: plateau top with the face beginning in the lower-right half, 2: all
    face, 3: the foot in the upper-left half, floor below. Depth below the lip
    is measured along the diagonal and the straight face's texture is
    sampled by (along, depth), so tufts, tide line and ragged foot follow the
    slant. The down-right walls use the same pieces mirrored."""
    hole = Canvas(16, 16)                                  # colour 0 marks 'ground' in the face
    face = isle_face(0, 0, None, seed, hole, foot)
    out = []
    for k in (2, 1, 0):                                    # steps up-left of the foot cell
        c = Canvas(16, 16)
        for py in range(16):
            for px in range(16):
                sd = px + py - 16 * k                      # >= 16: floor; -16..15: face; < -16: plateau
                v = sd + 16
                if v < -4:
                    col = scrub.px[py][px]
                elif v < 0:
                    col = ledge.px[py][px] if v < -1 else I_OUT
                elif v < 32:
                    col = face.px[v][px]                # vertical face: columns stay upright
                    if col == 0:
                        col = ground.px[py][px]
                else:
                    col = ground.px[py][px]
                c.px[py][px] = col
        out.append(c)
    return out


SLOPE_TEX = {}       # kind -> (face texture rows, rubble) of the last isle_slope (hollow_caps)

# The Hollow ring's east wall (a mirrored 2:1 run, ch2.flats) ends at both ends
# against something straight: the gap (north-west) and the plateau strip's west
# side (south-east). hollow_caps repaints those cells pixel by pixel (art-r9):
# a rounded grass tip at the gap, and at the corner a fillet that turns the lip
# into the strip's side while the face lowers to nothing over ~2.5 cells, both
# with the face's own texture squeezed into the lower wall. Each spec: the map
# cells it expects (ch2 asserts them and sets 'isle_s2cap<tag>_<x>_<y>' on the
# cells that change). 'mud' stands for any cell of the 64-px mud pattern.
HOLLOW_CAPS = {
    'n': {'x0': 42, 'y0': 34, 'above': 'mud', 'cells': [
        ['isle_s2a', 'isle_s2b', 'mud'],
        ['isle_s2f1~h', 'isle_s2f0~h', 'isle_s2a'],
        ['isle_s2f3~h', 'isle_s2f2~h', 'isle_s2f1~h'],
        ['isle_s2f5~h', 'isle_s2f4~h', 'isle_s2f3~h'],
        ['mud', 'isle_s2f6~h', 'isle_s2f5~h']]},
    's': {'x0': 47, 'y0': 40, 'cells': [
        ['isle_s2f6~h', 'isle_s2f5~h', 'isle_s2f4~h', 'isle_s2f3~h', 'isle'],
        ['mud', 'mud', 'isle_s2f6~h', 'isle_s2f5~h', 'isle'],
        ['mud', 'mud', 'mud', 'mud', None]]},
    # the strip's straight west side below the corner: wobbled +-6 px (art-r10)
    'v': {'x0': 51, 'y0': 42, 'above': 'mud', 'cells': [['isle']] * 6},
}
CAP_LIP = 236.5      # the run's lip: v = Y - X / 2 - CAP_LIP (screen px; ch2 east wall)
CAP_TCOL = 703       # its face texture column: (CAP_TCOL - X) % 32


def hollow_caps(ts, M, imud, imud32, scrub, ledge, rimmask):
    """Repaint the HOLLOW_CAPS cells (see there). rimmask(name) -> 16x16 bools:
    plateau pixels of a rim cell. Returns {tag: {(cx, cy): metatile name}}."""
    tex, rubble = SLOPE_TEX['s2']
    canv = {n: lo for n, lo, up in ts.order}
    out = {}
    for tag, sp in HOLLOW_CAPS.items():
        x0, y0, cells = sp['x0'], sp['y0'], sp['cells']
        H, W = len(cells), len(cells[0])
        X0, Y0 = x0 * 16, y0 * 16
        PW, PH = W * 16, H * 16
        def V(X, Y):
            return math.floor(Y - X / 2 - CAP_LIP)
        def orig_px(X, Y):
            n = cells[(Y - Y0) // 16][(X - X0) // 16] or 'isle'
            i, j = (X - X0) % 16, (Y - Y0) % 16
            if n == 'mud':
                return M.px[Y % 64][X % 64]
            c = canv[n.replace('~h', '')]
            return c.px[j][15 - i] if n.endswith('~h') else c.px[j][i]
        def plateau(X, Y):           # original plateau (grass) pixels, also above/below the region
            if not (X0 <= X < X0 + PW and Y0 <= Y < Y0 + PH):
                return V(X, Y) < 0 and (Y >= Y0 or sp.get('above') != 'mud')
            n = cells[(Y - Y0) // 16][(X - X0) // 16]
            i, j = (X - X0) % 16, (Y - Y0) % 16
            if n == 'mud':
                return False
            if n == 'isle' or n is None:
                return True
            if n.startswith('isle_s2f'):
                return V(X, Y) < 0
            return rimmask(n)[j][i]
        def orig_island(X, Y):       # was this pixel cliff or plateau?
            n = cells[(Y - Y0) // 16][(X - X0) // 16]
            return bool(n) and n.startswith('isle') and (plateau(X, Y) or V(X, Y) < 37)
        if tag == 'n':
            # the tip: the grass band at the seam spans v in [vt, 0); cut a
            # rounded end into it (an ellipse in along-the-wall / across terms)
            seam = X0
            vt = min(V(seam, Y) for Y in range(Y0, Y0 + PH) if plateau(seam, Y))
            a, R = -vt / 2, 22.0
            def T(X, Y):
                if not plateau(X, Y):
                    return False
                v = Y - X / 2 - CAP_LIP
                if X >= seam + R or v >= 0:
                    return True
                q = min(1.0, abs(v - vt / 2) / a)
                return X - seam >= R * (1 - math.sqrt(max(0.0, 1 - q * q)))
            def hmax(X):
                t = min(1.0, max(0.0, (X - seam) / 44))
                return 32 * t ** 0.8
        elif tag == 'v':
            def xe(Y):
                t = (Y - Y0) / PH
                return X0 + 6 + math.sin(math.pi * t) * (4.0 * math.sin(Y * 0.09 + 1) + 2.5 * math.sin(Y * 0.23))
            def T(X, Y):
                if not (Y0 <= Y < Y0 + PH):
                    return X >= X0 + 6 and Y >= Y0
                return X >= xe(Y)
            def hmax(X):
                return 0
            xa = X0 - 16
        else:
            # the corner: the strip's side sits ~6 px inside its first column
            # (the auto-tiler's edge); a fillet from the lip into that side
            xs = (x0 + W - 1) * 16 + 6          # the strip's side
            yb = (y0 + H - 1) * 16              # where the side starts (top of the last row)
            xa = xs - 40
            def lip(X):
                return X / 2 + CAP_LIP
            def T(X, Y):
                if X >= xs:
                    return Y < lip(X) or plateau(X, Y) and (X >= xs or Y < yb)
                if X < xa:
                    return plateau(X, Y)
                t = (X - xa) / (xs - xa)
                yb_x = lip(X) + (yb - lip(xs)) * (1 - math.sqrt(max(0.0, 1 - t * t)))
                return Y < yb_x
            def hmax(X):
                t = min(1.0, max(0.0, (xs - X) / 40))
                return 32 * t ** 0.9
        # no lone grass pixels at the tip: keep a plateau pixel only if at
        # least two of its four neighbours are plateau too (art-r10)
        T_raw, memo = T, {}
        def T(X, Y):
            key = (X, Y)
            if key not in memo:
                memo[key] = T_raw(X, Y) and sum(T_raw(X + dx, Y + dy) for dx, dy in
                                                ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2
            return memo[key]
        def face_px(d, hm, tcol, X):
            # a lowered face keeps its strata: the bedding planes, tide line and
            # dark foot sit at fixed fractions of its height, the body shades
            # top to bottom, no thin feature is sampled away into stray dots
            if hm >= 31.5:
                return tex[min(31, d)][tcol]
            if hm >= 8 and d >= hmax(X - 1 if tag == 'n' else X + 1) - 1.5:
                return I_OUT                    # the outline closing the face's end
            if hm >= 22:
                return tex[min(31, int(d * 32 / hm))][tcol]
            hi = int(math.ceil(hm)) - 1
            if d == hi:
                return ST[0] if hm >= 12 else ST[1] if hm >= 6 else SCRUB[0]   # the foot line fades out
            if d == 0:
                return tex[0][tcol]
            lines = {}
            if hm >= 10:
                for fr in (9 / 32, 17 / 32):
                    r0 = int(round(fr * hm))
                    lines[r0], lines[r0 + 1] = ST[0], ST[3]
            if hm >= 5:
                r0 = int(round(22 / 32 * hm))
                lines[r0], lines[r0 + 1] = ALG[1], ALG[0]
            if d in lines and d < hi:
                return lines[d]
            t = 0.85 - (d / hm) * 32 / 38
            return ST[3 if t > 0.7 else 2 if t > 0.45 else 1 if t > 0.2 else 0]
        res = {}
        for cy in range(H):
            for cx in range(W):
                if cells[cy][cx] is None:
                    continue
                c = Canvas(16, 16)
                gnd = [[False] * 16 for _ in range(16)]
                for j in range(16):
                    for i in range(16):
                        X, Y = X0 + cx * 16 + i, Y0 + cy * 16 + j
                        si = 15 - (X % 16)          # mirrored-run sampling, as the pieces do
                        o = orig_px(X, Y)
                        if T(X, Y):
                            dd = 1
                            while dd <= 6 and T(X, Y + dd):
                                dd += 1
                            du = 1
                            while du <= 2 and T(X, Y - du):
                                du += 1
                            dl = 1
                            while dl <= 2 and T(X - dl, Y):
                                dl += 1
                            if dd == 1:
                                # where the face has shrunk to nothing the lip is no
                                # pen line: dark grass, not black (art-r11)
                                col = SCRUB[0] if tag == 's' and hmax(X) < 6 else I_OUT
                            elif dd <= 5:
                                col = ledge.px[j][si]
                            elif tag == 'v' and dl == 1:
                                col = SCRUB[0]
                            elif (du == 1 or dl == 1) and o not in SCRUB:
                                col = SCRUB[0]
                            else:
                                col = o if o in SCRUB else scrub.px[j][si]
                        else:
                            h = 1
                            while h <= 40 and not T(X, Y - h):
                                h += 1
                            hm = hmax(X)
                            # (island cells use palette 2: the ground is the stone-tinted mud)
                            ground = imud.px[j][si] if cells[cy][cx].startswith('isle_s2f') else imud32.px[Y % 64][X % 64]
                            if cells[cy][cx].startswith('isle_s2f') and V(X, Y) >= 37 and hm >= 32:
                                ground = o
                            tcol = (CAP_TCOL - X) % 32
                            k = 1                   # beside the strip's side: its rock ledge (the auto-tiler's rim)
                            while tag in 's' + 'v' and k <= 6 and not T(X + k, Y):
                                k += 1
                            if h <= 40 and hm > 0.5 and h - 1 < hm:
                                col = face_px(h - 1, hm, tcol, X)
                            elif tag in 's' + 'v' and k <= 5 and X >= xa and (tag == 'v' or Y >= yb - 6):   # the side only, not under the fillet
                                col = I_OUT if k == 5 else ledge.px[j][si]
                            elif h <= 40 and 0 <= h - 1 - hm < 5 and hm >= 24:   # no stray stones where it lowers
                                col = rubble.get((32 + int(h - 1 - hm), tcol), ground)
                            elif cells[cy][cx][:9] in ('isle_s2a', 'isle_s2b') and not plateau(X, Y):
                                col = o                 # the rim's own ledge above the plateau
                            elif tag == 'n' and (X + 1 < X0 + PW and T(X + 1, Y) or T(X, Y + 1)) and not plateau(X, Y):
                                col = I_OUT
                            else:
                                col = ground
                                gnd[j][i] = True
                        c.px[j][i] = col
                # an 8x8 tile with nothing but ground keeps its own pixels (the
                # mud cell's palette, so it still matches its neighbours)
                for qy in (0, 8):
                    for qx in (0, 8):
                        if all(gnd[qy + j][qx + i] for j in range(8) for i in range(8)):
                            was = any(orig_island(X0 + cx * 16 + qx + i, Y0 + cy * 16 + qy + j)
                                      for j in range(8) for i in range(8))
                            for j in range(8):
                                for i in range(8):
                                    X, Y = X0 + cx * 16 + qx + i, Y0 + cy * 16 + qy + j
                                    c.px[qy + j][qx + i] = M.px[Y % 64][X % 64] if was else orig_px(X, Y)
                changed = any(c.px[j][i] != orig_px(X0 + cx * 16 + i, Y0 + cy * 16 + j)
                              for j in range(16) for i in range(16))
                if changed:
                    n = cells[cy][cx]
                    nm = f'isle_s2cap{tag}_{cx}_{cy}'
                    base = 'isle' if n in ('isle', 'mud') else n.replace('~h', '')
                    attr = SOLID if (n == 'isle' or n.startswith('isle_s2f') and n[8] != '6') else ts.metatiles[
                        'mud' if n == 'mud' else base][2]
                    ts.add(nm, c, attr=attr)
                    res[(x0 + cx, y0 + cy)] = nm
        out[tag] = res
    return out


def isle_slope(kind, seed, scrub, ground, ledge, foot=27):
    """Island cliff pieces for a wall running down-left (plateau up-left, floor
    down-right) at 2:1 ('s2': the edge moves 2 cells left per row) or 1:2
    ('s1': 1 cell left per 2 rows). The lip is a straight sloped line, the
    32-px face hangs below it with its columns upright (the straight face's
    texture), so the wall reads as the same cliff as the straight faces at
    another angle. A cell's piece depends only on its offset from its row's
    edge: 's2' piece k (k = x - edge + 6, 0..6; 6 = the first floor cell),
    's1' piece k (k = 2 * (x - edge) + row phase + 6, 0..6). Mirror for walls
    running down-right (mapc '~h' cells). Returns {k: 16x16 canvas}."""
    # the face texture is sampled at the piece's column in its run (period 32 px
    # at 2:1, 16 px at 1:2: what keeps it continuous from row to row) and at its
    # depth below the lip: bedding planes follow the slope, a few cracks of
    # different lengths cut down at irregular places, the tide line and barnacles
    # near the foot, and fallen rubble just below it (art-r5 D4: no palisade)
    P = 32 if kind == 's2' else 16
    r = random.Random(seed * 7 + P)
    n = value_noise(P, 40, 4, seed + 3)
    tex = [[0] * P for _ in range(40)]
    for v in range(40):
        for X in range(P):
            t = 0.85 - v / 38 + (n[v][X] - 0.5) * 0.55
            tex[v][X] = ST[3 if t > 0.7 else 2 if t > 0.45 else 1 if t > 0.2 else 0]
    for vb in (9, 17):                                   # bedding planes: dark seam, lit lower edge
        for X in range(P):
            vv = vb + int(round((n[(vb + 7) % 40][X] - 0.5) * 3))
            tex[vv][X] = ST[0]
            tex[vv + 1][X] = ST[3] if X % 5 else ST[2]
    cracks = [(3, 4, 13), (19, 10, 25), (27, 3, 9)] if kind == 's2' else [(9, 5, 19)]
    for (X, v0, v1) in cracks:                           # vertical cracks at irregular spacing
        X += r.randrange(-1, 2)
        for v in range(v0, v1):
            tex[v][X % P] = ST[0]; tex[v][(X + 1) % P] = ST[3]
            if r.random() < 0.2:
                X += r.choice((-1, 1))
    for X in range(P):                                   # the old tide line, barnacles, the wet foot
        vt = 22 + int(round(1.4 * math.sin(X * 0.45 + seed)))
        tex[vt][X] = ALG[1]; tex[vt + 1][X] = ALG[0]; tex[vt + 2][X] = ALG[0] if X % 3 else ST[0]
        for v in range(29, 32):
            tex[v][X] = ST[0] if v == 31 else ST[1]
    for _ in range(P // 3):
        X, v = r.randrange(P), r.randrange(25, 28)
        tex[v][X] = BARN[1]; tex[v][(X + 1) % P] = BARN[0]
    tn = value_noise(P, 1, 3, seed + 5)[0]
    for X in range(P):                                   # scrub tufts hanging over the lip, its shadow
        d = 2 + int(tn[X] * 3) + (2 if r.random() < 0.15 else 0)
        for v in range(d):
            tex[v][X] = SCRUB[2] if v < d - 1 else SCRUB[1]
        tex[d][X] = I_OUT
        tex[d + 1][X] = ST[0]
    rubble = {}
    for _ in range(P // 5):                              # fallen stones on the ground just below the foot
        X, v = r.randrange(P), r.randrange(32, 36)
        rubble[(v, X)] = ST[3]; rubble[(v, (X + 1) % P)] = ST[2]
        rubble[(v + 1, X)] = I_OUT; rubble[(v + 1, (X + 1) % P)] = I_OUT
    SLOPE_TEX[kind] = (tex, rubble)
    out = {}
    for k in range(7):
        d = k - 6
        c = Canvas(16, 16)
        for j in range(16):
            for i in range(16):
                if kind == 's2':
                    v = 8 * d + j + i / 2 + 20
                else:
                    v = 16 * d + j + 2 * i + 24
                v = int(math.floor(v))
                if v < -5:
                    col = scrub.px[j][i]
                elif v < 0:
                    col = ledge.px[j][i] if v < -1 else I_OUT
                elif v < 32:
                    col = tex[v][(16 * k + i) % P if kind == 's2' else i]
                else:
                    col = rubble.get((v, (16 * k + i) % P if kind == 's2' else i), ground.px[j][i])
                c.px[j][i] = col
        out[k] = c
    return out


def pool_tex(seed):
    c = K.tex(16, 16, [W_DEEP2, W_DEEP, W_DEEP, W_MID], scale=6, seed=seed, contrast=0.8)
    r = random.Random(seed)
    for _ in range(5):
        x, y = r.randrange(15), r.randrange(16)
        c.set(x, y, SHIM[r.randrange(3)]); c.set(x + 1, y, SHIM[r.randrange(3)])
    return c


# painted stamps (cells w, h, lobes (cx, cy, rx, ry) in cells, seed); maps place them with pic()
POND_STAMPS = {
    'pond_a': (6, 4, [(3.0, 2.0, 2.6, 1.5), (2.0, 2.5, 1.5, 1.1), (4.4, 1.6, 1.2, 1.0)], 3),
    'pond_b': (5, 4, [(2.4, 2.0, 2.0, 1.6), (3.6, 2.6, 1.1, 1.0)], 7),
    'pond_c': (4, 3, [(2.0, 1.5, 1.6, 1.1)], 11),
    'pond_d': (7, 5, [(3.5, 2.4, 2.9, 1.8), (2.0, 3.3, 1.5, 1.2), (5.2, 1.8, 1.3, 1.1)], 19),
}
PATCH_STAMPS = {
    'wetp_a': (6, 3, [(3.0, 1.5, 2.8, 1.2), (1.8, 1.9, 1.4, 0.9)], 31),
    'wetp_b': (4, 5, [(2.0, 2.5, 1.6, 2.2), (2.6, 1.4, 1.2, 1.0)], 37),
    'salt_a': (7, 5, [(3.5, 2.5, 2.4, 1.5), (4.7, 1.9, 1.2, 0.9)], 41),   # crust + bleached ring
    'salt_b': (4, 3, [(2.0, 1.5, 1.7, 1.2)], 43),
}
# which stamps go in which tileset (see build_seabed)
ROAD_RECOLOUR = {     # Flats tan -> the pilgrim road's grey-olive packed earth (palettes 1-3)
    '#2a2018': '#1e2018', '#4a3e30': '#3a3c2e', '#6c5c46': '#4c5040', '#887656': '#5e624c', '#a28e6a': '#70745a',
    '#bca984': '#868a6c', '#d4c4a0': '#a0a284', '#5e5040': '#504e41', '#7a6a50': '#686652', '#584a38': '#4a4839',
    '#9a8a70': '#86846d', '#3a3024': '#33312a', '#4e4232': '#45433a', '#665844': '#5a5848', '#cfc6ae': '#c4c2ae',
    '#c8b898': '#b6b49a',
}
ROAD_SET = {'pond_r', 'islet_r', 'islet_s', 'bar_a', 'bar_b'}
BOTH_SET = {'wetp_a', 'wetp_b', 'pond_c'}
FLATS_DROP = {'salt_b', 'wetp_a', 'wetp_b', 'pond_a', 'pond_b', 'pond_d', 'islet_a'}   # tile budget: the 64-px crack network (mud64_tex) and 2:1 trail pieces
POND_STAMPS['pond_r'] = (5, 3, [(2.5, 1.5, 2.2, 1.1), (1.5, 1.8, 1.2, 0.8)], 53)
PATCH_STAMPS['bar_a'] = (5, 3, [(2.5, 1.5, 2.3, 1.0), (3.5, 1.2, 1.2, 0.8)], 57)
PATCH_STAMPS['bar_b'] = (3, 4, [(1.5, 2.0, 1.1, 1.7)], 59)
# the Flats' second mud tone (art-r4 F7): still-wet mud, the same crack network
# a shade darker (DAMP), painted as soft patches; Flats only (ch2.flats)
DAMP_STAMPS = {
    'damp_a': (5, 3, [(2.5, 1.5, 2.3, 1.2), (3.6, 1.9, 1.2, 0.9)], 71),
    'damp_b': (4, 4, [(2.0, 2.0, 1.7, 1.6), (1.2, 2.6, 1.0, 1.0)], 73),
}
ISLE_STAMPS = {
    'islet_a': (7, 6, [(3.5, 2.2, 3.0, 1.9), (2.4, 2.8, 1.6, 1.2), (5.0, 2.0, 1.4, 1.2)], 5),
    'islet_b': (5, 5, [(2.5, 1.9, 2.1, 1.5), (3.4, 2.4, 1.2, 1.0)], 9),
    'islet_c': (6, 6, [(3.0, 2.4, 2.5, 2.0), (4.2, 1.6, 1.2, 1.0)], 13),
    'islet_d': (7, 5, [(2.2, 2.6, 1.9, 1.5), (4.8, 2.4, 2.0, 1.3), (3.4, 1.8, 1.1, 0.9)], 83),   # a low twin-humped reef
    'islet_r': (5, 6, [(2.5, 2.3, 2.0, 1.8), (1.8, 1.6, 1.2, 1.0)], 61),
    'islet_s': (4, 4, [(2.0, 1.6, 1.6, 1.2)], 67),
}


def slab_tex():
    """The causeway's dressed stone: 8-px slabs in offset courses, each its own
    tone, with chipped corners, cracks, algae in the joints."""
    c = Canvas(16, 16)
    r = random.Random(5)
    for by in range(2):
        for bx in range(3):
            x0 = bx * 8 - (4 if by else 0)
            tone = r.choice((2, 3, 3, 4))
            for y in range(by * 8, by * 8 + 8):
                for x in range(x0, x0 + 8):
                    xx = x % 16
                    edge = y == by * 8 or x == x0
                    c.set(xx, y, ST[0] if edge else (ST[tone] if (x + y) % 5 else ST[tone - 1]))
            c.set((x0 + 1) % 16, by * 8 + 1, ST[4])                 # lit chipped corner
            if r.random() < 0.6:
                cx = (x0 + r.randrange(2, 6)) % 16
                for y in range(by * 8 + 2, by * 8 + 6):
                    c.set(cx, y, ST[1])
    for _ in range(4):
        c.set(r.randrange(16), r.choice((0, 8)), ALG[0])
    return c


def broken_slab_tex(ground):
    """The Shoals' causeway: two courses of slabs of uneven width per 16 px
    (no brick lattice), each its own tone and set at its own tilt: lifted ones
    with a lit north lip and a dark drop, one sunk with the shadow of its
    neighbour across it, one split by a crack, corners broken off into the mud
    (ground), which also fills the opened joints."""
    c = Canvas(16, 16)
    courses = [(0, [(0, 6), (6, 10)]), (8, [(3, 9), (12, 7)])]          # (y0, [(x0, width)])
    look = {(0, 0): (3, 'lift'), (0, 1): (4, 'lift'), (1, 0): (2, 'sunk'), (1, 1): (3, 'crack')}
    for ci, (y0, slabs) in enumerate(courses):
        for si, (x0, wd) in enumerate(slabs):
            t, how = look[(ci, si)]
            for ly in range(8):
                for lx in range(wd):
                    x, y = (x0 + lx) % 16, y0 + ly
                    if lx == 0 or ly == 0:
                        col = ST[0]                                   # the joint
                    elif how == 'sunk':
                        col = ST[0] if ly == 1 else ST[1] if ly == 2 else ST[t] if (lx + ly) % 4 else ST[t - 1]
                    else:
                        col = ST[4] if ly == 1 else ST[1] if ly == 7 else ST[t] if (lx * 3 + ly) % 7 else ST[t - 1]
                    c.set(x, y, col)
            if how == 'crack':
                yy = y0 + 3
                for lx in range(1, wd):
                    c.set((x0 + lx) % 16, yy, ST[0])
                    if lx % 3 == 0:
                        yy += 1 if yy < y0 + 5 else -1
                    c.set((x0 + lx) % 16, yy + 1, ST[4] if lx % 2 else ST[3])
    # opened joints and broken corners: mud showing through
    for (x, y) in ((5, 6), (6, 6), (5, 7), (6, 7), (6, 5), (14, 0), (15, 0), (15, 1), (3, 15), (4, 15), (3, 14),
                   (11, 9), (11, 10), (12, 9)):
        c.set(x, y, ground.px[y][x])
    return c


def broken_slab_var(ground, v):
    """Other cells of the Shoals' causeway (art: the one 16-px slab cell read
    as a lattice): self-contained cells whose joints meet at the cell edges, so
    mapc's per-cell variants (terrain case 'full@v') sit side by side in any
    order. Each its own slab widths, tilts, cracks and lost corners."""
    r = random.Random(300 + v)
    c = Canvas(16, 16)
    rows = [(0, 6), (6, 5), (11, 5)] if v % 2 else [(0, 8), (8, 8)]
    for (y0, hh) in rows:
        x0 = 0
        while x0 < 16:
            wd = r.choice((5, 6, 7, 8, 10))
            if 16 - x0 - wd < 4:
                wd = 16 - x0
            t = r.choice((2, 3, 3, 4))
            how = r.choice(('lift', 'lift', 'sunk', 'flat'))
            for ly in range(hh):
                for lx in range(wd):
                    if lx == 0 or ly == 0:
                        col = ST[0]
                    elif how == 'sunk':
                        col = ST[1] if ly == 1 else ST[t - 1] if (lx + ly) % 4 == 0 else ST[max(1, t - 1)]
                    elif how == 'lift':
                        col = ST[4] if ly == 1 and lx < wd - 1 else ST[1] if ly == hh - 1 else ST[t] if (lx * 3 + ly) % 7 else ST[t - 1]
                    else:
                        col = ST[t] if (lx + ly * 2) % 6 else ST[t - 1]
                    c.set(x0 + lx, y0 + ly, col)
            if r.random() < 0.35 and wd > 5:                 # a crack across it
                yy = y0 + hh // 2
                for lx in range(1, wd):
                    c.set(x0 + lx, yy, ST[0])
                    if r.random() < 0.4:
                        yy = max(y0 + 1, min(y0 + hh - 2, yy + r.choice((-1, 1))))
            x0 += wd
    for _ in range(r.randrange(2, 5)):                       # a broken corner, mud in the joint
        x, y = r.randrange(16), r.choice([y0 for y0, _ in rows])
        for (dx, dy) in ((0, 0), (1, 0), (0, 1)):
            if 0 <= x + dx < 16 and 0 <= y + dy < 16:
                c.set(x + dx, y + dy, ground.px[y + dy][x + dx])
    return c


def imud_dark(imud):
    d = imud.copy()
    for y in range(16):
        for x in range(16):
            v = d.px[y][x]
            if v in ST[1:]:
                d.px[y][x] = ST[ST.index(v) - 1]
    return d


def sunk_slab(k):
    """A broken causeway slab tilted into the mud (overlay)."""
    c = Canvas(16, 16)
    r = random.Random(80 + k)
    cx, cy = 7 + r.randrange(-2, 3), 8 + r.randrange(-1, 2)
    a = r.uniform(-0.6, 0.6)
    for y in range(16):
        for x in range(16):
            u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
            v = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
            if abs(u) < 5 - k * 0.7 and abs(v) < 3.2:
                c.set(x, y, ST[4] if v < -2 else ST[2] if v > 1.6 else ST[3])
    c.outline(I_OUT)
    return c


def deep_tex():
    deep = pool_tex(4)
    for y in range(16):
        for x in range(16):
            if deep.px[y][x] == W_MID:
                deep.px[y][x] = W_DEEP
    return deep


def build_seabed(outdir=None, name='seabed'):
    """name 'seabed' = the Dry Flats set; 'seabed_road' = the pilgrim road's
    own set (same ground, its own stamps and the causeway): per-map tile
    streaming by tileset, so neither runs out of the 1024 tiles."""
    road = name in ('seabed_road', 'seabed_shoals')      # the road's stamps and the causeway
    shoals = name == 'seabed_shoals'   # Chapter 5's Shoals (road set + the Flats' slopes, dunes, the Kestrel)
    ts = Tileset(name)
    if shoals:
        ts.night = True                # night-only map: the night is baked into the palettes (tileset.py)

    def want(nm):
        if not road and nm in FLATS_DROP:
            return False
        return (nm in ROAD_SET) == road or nm in BOTH_SET
    heath = name == 'seabed_road'
    for i, pal in enumerate(PALS, 1):
        if heath and i <= 4:
            # the pilgrim road's own ground (early-art r4): raised old seabed gone to packed earth and
            # heath, grey-olive instead of the Flats' tan; kelp heaps become heather and samphire
            if i < 4:
                pal = [hexcol(ROAD_RECOLOUR.get('#%02x%02x%02x' % tuple(c), '#%02x%02x%02x' % tuple(c))) if k else c
                       for k, c in enumerate(pal)]
                if i == 1:
                    pal[2] = hexcol('#565a46')     # CRACK: the Flats' crack network fades to faint packed seams
            else:
                pal = pal[:2] + [hexcol(h) for h in ('#33262c', '#553a48', '#7a5466', '#6e7c44')] + pal[6:]
            if i == 1:                                  # heath slots (heath64_tex): heather, bloom, gorse, tussock
                pal[8], pal[9] = hexcol('#3a3036'), hexcol('#4c4048')
                pal[11], pal[10] = hexcol('#6c5464'), hexcol('#a89448')
                pal[12], pal[13] = hexcol('#6c7046'), hexcol('#8e925e')
        if i == 1 and not road:
            # the Flats use palette 1's WET slots for damp mud only (wet_tex stamps are road-only):
            # warmer, more saturated dark browns so seepage doesn't read as cloud shade (art-r5 D2)
            pal = pal[:8] + [hexcol('#5a3c20'), hexcol('#7a5832')] + pal[10:]
        if i == 2 and shoals:
            # the Shoals' edges are dunes and shingle, not meadow (ch5-r2 item 2)
            pal = pal[:2] + [hexcol('#4a3a28'), hexcol('#7e6a4e'), hexcol('#a8926c'), hexcol('#dcc898')] + pal[6:]
        ts.palette(i, pal)
    ts.cycle(3, 8, 3, 9)          # water shimmer

    M = heath64_tex(4) if heath else mud64_tex(4)
    mud = M.sub(0, 0, 16, 16)
    # one 64-px block laid continuously: cell (bx, by) of the block is named
    # 'mud<v><qx><qy>' with v = quarter (by//2)*2 + bx//2, q = position in it
    for v in range(4):
        for qy in range(2):
            for qx in range(2):
                nm = 'mud' if (v, qx, qy) == (0, 0, 0) else f'mud{v}{qx}{qy}'
                ts.add(nm, M.sub(((v % 2) * 2 + qx) * 16, ((v // 2) * 2 + qy) * 16, 16, 16), attr=ENCOUNT)
    # legacy names (map scripts' MUDS): all replaced by the block pattern at the end of a map
    ts.add('mud_b', M.sub(16, 0, 16, 16), attr=ENCOUNT)
    ts.add('mud_c', M.sub(0, 16, 16, 16), attr=ENCOUNT)
    ts.add('mud_flat', M.sub(16, 16, 16, 16), attr=ENCOUNT)
    sh = mud.copy()
    for y in range(7):
        for x in range(16):
            if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                v = sh.px[y][x]
                sh.px[y][x] = MUD_SH if v != CRACK else G_OUT
    ts.add('mud_sh', sh, attr=ENCOUNT)
    ts.add_terrain('trail', K.soft_quadrants(grit_tex(5), mud, depth=2, radius=4, soft=3.0, wobble=2.6,
                                             seed=8, variants=1))
    for nm, c in slope_pieces(grit_tex(5), mud, depth=2).items():   # 2:1 and 1:2 trail runs (mapkit.slope_run)
        ts.add(nm, c)
    if shoals:
        # ch5-6 field art r1: the crazy-paving cracks covered the whole Shoals; open middles get a
        # quieter fill of silt the last tide laid down (soft mottle, a few hairline cracks), its edge
        # dithered into the cracked mud. ch5.shoals lays it where a noise field is low.
        ts.add_terrain('silt', K.soft_quadrants(silt_tex(6), mud, depth=0, radius=6, soft=4.0, wobble=3.0,
                                                seed=9, variants=1), attr=ENCOUNT)
    MUD_NAMES = ['mud', 'mud_b', 'mud_c', 'mud_flat'] + [f'mud{v}{qx}{qy}' for v in range(4) for qx in range(2)
                                                         for qy in range(2) if (v, qx, qy) != (0, 0, 0)]
    ts.canon = {n: 'mud' for n in MUD_NAMES if n != 'mud'}
    ts.canon['mud_sh'] = 'mud'
    ts.shadows = {n: 'mud_sh' for n in MUD_NAMES}

    # islands: scrub plateau with two-cell cliff faces
    scrub = dune_tex(4) if shoals else scrub_tex(4)
    imud = mud.copy().replace({CRACK: ST[0], MUD[0]: ST[1], MUD[1]: ST[2], MUD[2]: ST[3], MUD[3]: ST[4],
                               MUD[4]: DIRT, G_OUT: I_OUT, WET[0]: ST[0], WET[1]: ST[1], SALT[0]: ST[2],
                               SALT[1]: ST[3], GRIT[0]: ST[2], GRIT[1]: ST[3]})
    imud32 = M.copy().replace({CRACK: ST[0], MUD[0]: ST[1], MUD[1]: ST[2], MUD[2]: ST[3], MUD[3]: ST[4],
                               MUD[4]: DIRT, G_OUT: I_OUT, WET[0]: ST[0], WET[1]: ST[1], SALT[0]: ST[2],
                               SALT[1]: ST[3], GRIT[0]: ST[2], GRIT[1]: ST[3]})
    ledge = K.tex(16, 16, [ST[1], ST[2], ST[3], ST[3]], scale=3, seed=21, contrast=0.9)
    side = K.tex(16, 16, [ST[0], ST[1], ST[1], ST[2]], scale=2, seed=24, contrast=1.0)   # east walls: in shade
    for y in range(0, 16, 5):
        for x in range(16):
            if (x + y) % 7 < 2:
                side.px[y][x] = ST[0]                      # bedding lines
    iq = K.soft_quadrants(scrub, imud, depth=6, radius=5, soft=0.0, edge=SCRUB[0], seed=22,
                          wobble=2.4, rim=ledge, rim_w=4.5, rim_out=I_OUT, variants=2,
                          rim_e=4.0, rim_e_tex=side)
    # stair corners of the plateau rim (mapc optional cases: 2:1, 1:2, a slant
    # meeting a straight edge) are drawn as the 45-degree chamfer (no new tiles)
    for c in ('s2out', 's1out', 'dhout_a', 'dhout_b'):
        iq[c], iq[c + '_h'], iq[c + '_v'] = iq['dout'], iq['dh'], iq['dv']
    ts.add_terrain('isle', iq, attr=SOLID)
    if not road or shoals:
        # the plateau's rim along 1:2 and 2:1 runs that widen downward (seen from
        # above: lip only), so the west coast's down-right runs don't step
        for nm, c in slope_pieces(scrub, imud, soft=0.0, wobble=2.4, seed=22, prefix='isle', depth=6,
                                  edge=SCRUB[0], rim=ledge, rim_w=4.5, rim_out=I_OUT).items():
            if nm[-3:] in ('s2a', 's2b', 's1c', 's1d'):
                ts.add(nm, c, attr=ENCOUNT)
    ts.add('isle_b', dune_tex(11) if shoals else scrub_tex(11), attr=SOLID)
    ts.canon['isle_b'] = 'isle'
    for sfx, le, re_ in (('', 0, 0), ('_l', 1, 0), ('_r', 0, 1), ('_lr', 1, 1)):
        for v, (seed, foot) in enumerate(((3, 27), (14, 29))):   # variants mapc picks by column
            if v and sfx in ('_l', '_lr'):
                continue                                   # (tile budget: one-cell spurs are rare)
            vs = f'@{v}' if v else ''
            ts.add('isle_face2' + sfx + vs, isle_face(le, re_, 0, seed, imud, foot), attr=SOLID)
            ts.add('isle_face' + sfx + vs, isle_face(le, re_, 1, seed, imud, foot), attr=SOLID)
    for kind in ('s2', 's1') if not road or shoals else ():     # 2:1 and 1:2 slanted faces (ch2.slope_faces)
        for k, c in isle_slope(kind, 3, scrub, imud, ledge).items():
            ts.add(f'isle_{kind}f{k}', c, attr=ENCOUNT if k == 6 else SOLID)
    if not road:
        A, B = SCRUB[2], MUD[0]
        def solid(col):
            c = Canvas(16, 16)
            for y in range(16):
                for x in range(16):
                    c.px[y][x] = col
            return c
        marks = slope_pieces(solid(A), solid(B), soft=0.0, wobble=2.4, seed=22, prefix='isle', depth=6,
                             edge=A, rim=solid(B), rim_w=4.5, rim_out=B)
        def rimmask(n):
            cv = marks[n]
            return [[cv.px[y][x] == A for x in range(16)] for y in range(16)]
        hollow_caps(ts, M, imud, imud32, scrub, ledge, rimmask)
    for i, c in enumerate(isle_diag(3, scrub, imud, ledge)):     # 45-degree faces (mapc apply_faces)
        ts.add(f'isle_dl{i + 1}', c, attr=SOLID)
        ts.add(f'isle_dr{i + 1}', c.flip_h() if hasattr(c, 'flip_h') else c.mirror(), attr=SOLID)
    # Gull Cave's mouth in the cliff (two cells) and stairs cut into a face
    for part, nm in ((0, 'cave_mouth2'), (1, 'cave_mouth')):
        f = isle_face(0, 0, part, 3)
        for y in range(16):
            for x in range(16):
                yy = y + part * 16
                d = ((x - 7.5) / 6.5) ** 2 + ((yy - 26) / 18) ** 2
                if d < 1 and yy > 9:
                    f.set(x, y, I_OUT if d < 0.8 else ST[0])
                elif d < 1.2 and yy > 8:
                    f.set(x, y, ST[4])       # lit lip of the opening
        ts.add(nm, f, attr=SOLID if part == 0 else DOOR)
    st = Canvas(16, 32)
    for y in range(32):
        for x in range(16):
            st.px[y][x] = ST[1]
    for k in range(8):
        y = 2 + k * 4
        st.rect(2, y, 12, 3, ST[3] if k % 2 == 0 else ST[2])
        st.hline(2, y, 12, ST[4]); st.hline(2, y + 3, 12, ST[0])
    st.vline(1, 0, 32, I_OUT); st.vline(14, 0, 32, I_OUT)
    st.vline(0, 0, 32, ST[0]); st.vline(15, 0, 32, ST[0])
    for x in range(2, 14, 3):                 # barnacles on the lowest steps
        st.set(x, 27, BARN[1]); st.set(x + 1, 28, BARN[0])
    ts.add('steps2', st.sub(0, 0, 16, 16))
    ts.add('steps', st.sub(0, 16, 16, 16))

    # water: tide pools and the Mawline trench
    wmud = mud.copy().replace({MUD[0]: WMUD[0], MUD[1]: WMUD[0], MUD[2]: WMUD[1], MUD[3]: WMUD[1],
                               MUD[4]: WMUD[2], CRACK: W_RIM})
    pq = K.soft_quadrants(pool_tex(2), mud, depth=5, radius=5, soft=1.0, edge=W_RIM, edge2=W_SH1, seed=8,
                         rim=wmud, rim_w=3.5)
    for case, cv in pq.items():               # lighter shallows inside the rim
        src = cv.copy()
        for y in range(16):
            for x in range(16):
                if src.px[y][x] in (W_DEEP, W_DEEP2, W_MID):
                    if any(src.get(x + dx, y + dy) == W_SH1 for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)):
                        cv.px[y][x] = W_SH2 if (x + y) % 3 else SHIM[(x // 2) % 3]
    tq = K.soft_quadrants(deep_tex(), mud, depth=4, radius=4, soft=0.8, edge=W_OUT, edge2=W_RIM, rim=wmud,
                          seed=9, variants=1)        # tile budget: the banks' shape comes from mapkit.river
    # 1:2 river banks (mapkit.river): only the steep pieces are used
    tsl = {k: v for k, v in slope_pieces(deep_tex(), mud, soft=0.8, wobble=1.6, seed=9, prefix='trench', depth=4,
                                          edge=W_OUT, edge2=W_RIM, rim=wmud, rim_w=4.0).items() if '_s1' in k}
    if road:
        cq = K.soft_quadrants(broken_slab_tex(imud) if shoals else slab_tex(), imud, depth=2, radius=3, soft=0.0, edge=I_OUT,
                              seed=71, wobble=2.0, variants=3, rim=imud_dark(imud), rim_w=2.0)
        if shoals:                       # interior cells vary by position (mapc pick_piece 'full@v')
            for v in range(1, 4):
                cq[f'full@{v}'] = broken_slab_var(imud, v)
        ts.add_terrain('causeway', cq, attr=0)
        for k in range(3):
            ts.add('slab' + ('_' + str(k) if k else ''), imud, upper=sunk_slab(k), attr=0, upper_pri=False,
                   base='mud')
    if road and not shoals:
        # the pilgrim causeway runs at 1:2 too (mapkit.slope_run, ch4.pilgrim_road), not in cell stairs
        for nm, c in slope_pieces(slab_tex(), imud, soft=0.0, wobble=2.0, seed=71, prefix='causeway', depth=2,
                                  edge=I_OUT, rim=imud_dark(imud), rim_w=2.0).items():
            ts.add(nm, c, attr=0)
    if shoals:
        # the Shoals' causeway runs at 2:1 and 1:2 (mapkit.slope_run t='causeway'), not in 16-px stairs
        for nm, c in slope_pieces(broken_slab_tex(imud), imud, soft=0.0, wobble=2.0, seed=71, prefix='causeway', depth=2,
                                  edge=I_OUT, rim=imud_dark(imud), rim_w=2.0).items():
            ts.add(nm, c, attr=0)
        # cell variants of the slope pieces (other slabs; mapkit.slope_run picks <piece>@v by position), so
        # the diagonal runs stop repeating every 16 px
        for v in (1, 2):
            for nm, c in slope_pieces(broken_slab_var(imud, v), imud, soft=0.0, wobble=2.0, seed=71, prefix='causeway',
                                      depth=2, edge=I_OUT, rim=imud_dark(imud), rim_w=2.0).items():
                ts.add(f'{nm}@{v}', c, attr=0)
    # tide pool stamps: whole painted ponds (stamps.py), name -> (cells w, h, lobes, seed)
    pond_cvs = {}
    for nm, (cw, ch, lobes, sd) in POND_STAMPS.items():
        if not want(nm):
            continue
        cv, mask = S.water_stamp(cw, ch, lobes, sd, pool32(), M, wmud, W_RIM, W_SH1, W_SH2,
                                 sparkle=SHIM, rim_w=4.0, shallow_w=4.0)
        pond_cvs[nm] = (cv, S.cell_attrs(mask, cw, ch, 'w', 'e', frac=0.45))
    # water edges keep the true mud past the rim (one shared palette 7)
    ts.unify(list(tq.values()) + list(tsl.values()) + [c for c, _ in pond_cvs.values()], 7)
    for nm, (cv, attrs) in pond_cvs.items():
        cw, ch = cv.w // 16, cv.h // 16
        ts.add_picture(nm, Canvas(cv.w, cv.h), attrs=attrs, ground=cv)
    # soft patches: wet sand and salt crusts (stamps.py)
    for nm, (cw, ch, lobes, sd) in PATCH_STAMPS.items():
        if not want(nm):
            continue
        if nm.startswith('bar'):
            cv, mask = S.patch_stamp(cw, ch, lobes, sd, grit_tex(9), M, soft=5.0)   # no pale rim: it read as ice (ch5-6 art r1)
        elif nm.startswith('wetp'):
            cv, mask = S.patch_stamp(cw, ch, lobes, sd, wet_tex(2), M, soft=5.0)
        else:
            # the crust sits in a bleached ring (art-r4 F7): the crack network a shade paler
            bleach = M.copy().replace({MUD[1]: MUD[3], MUD[2]: MUD[3], MUD[3]: MUD[4], MUD[4]: GRIT[1],
                                       CRACK: MUD[1], MUD[0]: MUD[2]})
            cv, mask = S.patch_stamp(cw, ch, lobes, sd, salt_tex(3), M, soft=2.0, edge=MUD[4],
                                     halo=bleach, halo_w=12)
        ts.add_picture(nm, Canvas(cv.w, cv.h), attrs=['e' * cw] * ch, ground=cv)
    if not road:
        damp = M.copy().replace({MUD[4]: MUD[1], MUD[3]: WET[1], MUD[2]: WET[1], MUD[1]: WET[0],
                                 MUD[0]: WET[0], CRACK: G_OUT})
        for nm, (cw, ch, lobes, sd) in DAMP_STAMPS.items():
            cv, mask = S.patch_stamp(cw, ch, lobes, sd, damp, M, soft=7.0)
            r = random.Random(sd)
            d = S.signed_dist(mask, cap=14)
            for _ in range(10):              # wet glints and 1-2 px seep puddles in the middle
                x, y = r.randrange(cv.w), r.randrange(cv.h)
                if d[y][x] > 5:
                    cv.set(x, y, GRIT[1])
                    if r.random() < 0.5:
                        cv.set(x + 1, y, MUD[4]); cv.set(x, y + 1, G_OUT)
            ts.add_picture(nm, Canvas(cv.w, cv.h), attrs=['e' * cw] * ch, ground=cv)
    # rock islets: scrub tops with cliffs of varying height (stamps.py)
    shade = {ST[i]: ST[i - 1] for i in range(1, 5)}
    shade[DIRT] = ST[4]
    islet_tops = {}
    for nm, (cw, ch, lobes, sd) in ISLE_STAMPS.items():
        if not want(nm):
            continue
        cv, attrs = S.plateau_stamp(cw, ch, lobes, sd, scrub32(), M, imud32, I_OUT, SCRUB[0], SCRUB[3], ST,
                                    shade, face_h=(28, 42), tuft=SCRUB[1], foot_cols=(ALG[0], BARN[1]))
        ts.add_picture(nm, Canvas(cv.w, cv.h), attrs=attrs, ground=cv)
        grass = set(SCRUB)
        islet_tops[nm] = [(cx, cy) for cy in range(ch) for cx in range(cw)
                          if all(cv.px[cy * 16 + y][cx * 16 + x] in grass for y in range(16) for x in range(16))]
    deep = deep_tex()
    for c in ('dh', 'dv', 'dout', 'dinner'):   # the banks are straight or 1:2 (mapkit.river): no 45-degree cases
        if not road or shoals:                   # (mapc falls back to the classic ones; frees 16 tiles)
            tq.pop(c, None)
    ts.add_terrain('trench', tq, attr=SOLID | WATER)
    for nm, c in tsl.items():
        ts.add(nm, c, attr=SOLID | WATER)
    # the old Varrin stepping stones across the trench (walkable once known)
    stones = deep.copy()
    for (x, y, rx) in ((4, 5, 3.2), (11, 10, 3.4)):
        for yy in range(16):
            for xx in range(16):
                d = ((xx - x) / rx) ** 2 + ((yy - y) / (rx * 0.75)) ** 2
                if d < 1:
                    stones.set(xx, yy, WMUD[2] if (xx - x) + (yy - y) < -1 else WMUD[1] if d < 0.6 else WMUD[0])
                elif d < 1.35:
                    stones.set(xx, yy, FOAM if (xx + yy) % 3 == 0 else W_RIM)
    ts.add('stepstone', stones)

    # ---- props (overlays on the mud) ----
    def prop(nm, draw, attr=SOLID, out=F_OUT, shadow=True):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(out)
        if shadow:
            K.drop_shadow(cv, None, out)
        ts.add(nm, mud, upper=cv, attr=attr, upper_pri=False, base='mud')

    def kelp(cv):                             # a heap of dried kelp: walkable, hides monsters
        for x0 in (2, 6, 10, 13):
            for y in range(4, 15):
                x = x0 + int(1.6 * math.sin(y * 0.6 + x0))
                cv.set(x, y, KELP[1] if y % 3 else KELP[2])
                if y > 9:
                    cv.set(x + 1, y, KELP[0])
            cv.set(x0 + int(1.6 * math.sin(4 * 0.6 + x0)), 3, KELP[3])
        for x in range(1, 15):
            cv.set(x, 14, KELP[0])
    prop('kelp', kelp, attr=ENCOUNT, shadow=False)

    def kelp_var(seed):
        def draw(cv):                         # other heaps: fewer, leaning fronds at random offsets
            r = random.Random(seed)
            xs = sorted(r.sample(range(1, 14), r.choice((2, 3))))
            lean = r.choice((-1, 1))
            for x0 in xs:
                top = r.randrange(3, 8)
                for y in range(top, 15):
                    x = x0 + int(lean * (15 - y) * 0.25 + math.sin(y * 0.7 + x0))
                    cv.set(x, y, KELP[1] if (y + x0) % 3 else KELP[2])
                    if y > 10:
                        cv.set(x + 1, y, KELP[0])
                cv.set(x0 + int(lean * (15 - top) * 0.25), top - 1, KELP[3])
            for x in range(xs[0] - 1, xs[-1] + 3):
                cv.set(x, 14, KELP[0])
        return draw
    prop('kelp_b', kelp_var(5), attr=ENCOUNT, shadow=False)
    prop('kelp_c', kelp_var(9), attr=ENCOUNT, shadow=False)

    def kelp_tuft(seed, cx, cy, n):
        def draw(cv):                         # a lone tuft of n fronds off-centre (beds don't sit on the lattice)
            r = random.Random(seed)
            lean = r.choice((-1, 1))
            for k in range(n):
                x0 = cx + k * 2 - n + r.randrange(-1, 2)
                top = cy - r.randrange(4, 8)
                for y in range(top, cy + 1):
                    x = x0 + int(lean * (cy - y) * 0.3 + 0.8 * math.sin(y * 0.8 + seed))
                    cv.set(x, y, KELP[1] if (y + k) % 3 else KELP[2])
                    if y > cy - 3:
                        cv.set(x + 1, y, KELP[0])
                cv.set(x0 + int(lean * (cy - top) * 0.3), top - 1, KELP[3])
            for x in range(cx - n - 1, cx + n + 2):
                cv.set(x, cy, KELP[0])
        return draw
    prop('kelp_d', kelp_tuft(13, 4, 8, 2), attr=ENCOUNT, shadow=False)
    prop('kelp_e', kelp_tuft(17, 11, 13, 3), attr=ENCOUNT, shadow=False)
    prop('kelp_f', kelp_tuft(23, 9, 6, 1), attr=ENCOUNT, shadow=False)

    def coral(cv):                            # a faded brain-coral head
        K.lit_ellipse(cv, 7.5, 9, 6.5, 5, CORAL, light=(-0.6, -0.8))
        for k in range(5):
            y = 6 + k * 2
            cv.line(3, y, 12, y + (1 if k % 2 else -1), CORAL[0])
    prop('coral', coral)

    def branch(cv):                           # staghorn coral, bleached at the tips
        for (x0, x1, y1) in ((8, 3, 3), (8, 13, 2), (8, 8, 1), (8, 5, 6), (8, 11, 5)):
            cv.line(x0, 14, x1, y1, CORAL[1]); cv.line(x0 + 1, 14, x1 + 1, y1, CORAL[0])
            cv.set(x1, y1, CORAL[3]); cv.set(x1 + 1, y1, CORAL[2])
    prop('staghorn', branch)

    def fan(cv):                              # a purple sea fan, lattice
        for y in range(2, 13):
            hw = 6 * math.sin((y - 1) / 12 * math.pi)
            for x in range(int(8 - hw), int(8 + hw) + 1):
                if (x + y) % 2 == 0 or y % 3 == 0:
                    cv.set(x, y, FAN[1] if x < 8 else FAN[0])
        cv.vline(8, 10, 5, STALK)
        cv.set(5, 4, FAN[2]); cv.set(6, 3, FAN[2])
    prop('seafan', fan)

    def anemone(cv):                          # shrivelled anemones on a stone
        cv.ellipse(8, 11, 5, 3, STALK)
        for (x, y) in ((5, 8), (9, 7), (11, 9)):
            cv.ellipse(x, y, 2, 1.6, ANEM[0]); cv.set(x, y - 1, ANEM[1])
    prop('anemone', anemone, attr=0, shadow=False)

    def shells(cv):
        for (x, y) in ((4, 5), (11, 9), (6, 12), (13, 3)):
            cv.ellipse(x, y, 1.8, 1.3, GRIT[1]); cv.set(x - 1, y, MUD[3])
        cv.set(9, 4, SALT[1]); cv.set(10, 4, SALT[0])
    prop('shells', shells, attr=ENCOUNT, out=G_OUT, shadow=False)

    def boulder(cv):
        K.lit_ellipse(cv, 7.5, 9, 6.5, 5.5, ST, light=(-0.6, -0.8))
        cv.set(10, 12, BARN[1]); cv.set(11, 12, BARN[0]); cv.set(4, 12, ALG[1]); cv.set(5, 12, ALG[0])
    prop('boulder', boulder, out=I_OUT)

    def spire(cv):                            # a rock spire with the tide line on it
        for y in range(1, 15):
            hw = 1 + (y - 1) * 0.38
            for x in range(int(8 - hw), int(8 + hw) + 1):
                cv.set(x, y, ST[3] if x < 8 else ST[1])
        for x in range(4, 13):
            if cv.get(x, 10):
                cv.set(x, 10, ALG[1])
                cv.set(x, 11, ALG[0])
        cv.set(7, 12, BARN[1]); cv.set(9, 13, BARN[0])
    prop('spire', spire, out=I_OUT)

    def fishbones(cv):
        cv.line(2, 9, 12, 8, BONE[0])
        for x in range(4, 11, 2):
            cv.line(x, 9, x - 1, 5, BONE[1]); cv.line(x, 9, x - 1, 12, BONE[0])
        cv.ellipse(13, 8, 2, 1.6, BONE[1]); cv.set(13, 7, X_OUT)
    prop('fishbones', fishbones, attr=ENCOUNT, out=X_OUT, shadow=False)

    # ---- island-top dressing (overlays on the scrub plateau) ----
    def iprop(nm, draw, attr=SOLID, out=I_OUT, shadow=True):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(out)
        if shadow:
            K.drop_shadow(cv, None, out)
        ts.add(nm, scrub, upper=cv, attr=attr, upper_pri=False, base='isle')

    def gorse(cv):                            # a wind-combed gorse bush, flowering
        K.lit_ellipse(cv, 7.5, 9, 6.5, 4.8, [I_OUT, SCRUB[0], SCRUB[1], SCRUB[2], SCRUB[3]], light=(-0.5, -0.8))
        for (x, y) in ((4, 7), (9, 6), (11, 9), (6, 10), (8, 8)):   # pale blossom
            cv.set(x, y, BARN[1])
    iprop('gorse', gorse)

    def thrift(cv):                           # sea-pink cushions in the turf
        for (x, y) in ((4, 6), (11, 5), (8, 11), (13, 12)):
            cv.ellipse(x, y + 1, 2.2, 1.4, KELP[1])
            cv.ellipse(x, y, 1.6, 1.2, FAN[2]); cv.set(x, y - 1, ANEM[1])
    iprop('thrift', thrift, attr=0, out=F_OUT, shadow=False)

    def cairn(cv):                            # a Varrin way-cairn of flat stones
        for k, (w, y) in enumerate(((6, 12), (5, 9), (4, 6), (2, 3))):
            K.lit_ellipse(cv, 7.5, y, w, 1.8, ST, light=(-0.6, -0.8))
        cv.set(9, 10, ALG[1]); cv.set(5, 7, ALG[0])
    iprop('cairn', cairn)
    prop('mcairn', cairn, out=I_OUT)                     # the Varrin cairn at the Mawline crossing

    def ilichen(cv):                          # a lichen-spotted rock in the turf
        K.lit_ellipse(cv, 7.5, 9.5, 5, 3.6, ST, light=(-0.6, -0.8))
        for (x, y) in ((6, 8), (9, 9), (7, 11)):
            cv.set(x, y, SCRUB[3])
    iprop('ilichen', ilichen)
    # vertically mirrored copies of the round stamps ('<pic>_<cx>_<cy>~v', no tiles;
    # mapc only mirrors left-right): ponds, salt pans and damp patches get four
    # orientations each for variety (art-r6)
    def vq(q):
        return [q[2] ^ 0x8000 if q[2] else 0, q[3] ^ 0x8000 if q[3] else 0,
                q[0] ^ 0x8000 if q[0] else 0, q[1] ^ 0x8000 if q[1] else 0]
    for nm in ('pond_c', 'salt_a', 'damp_a', 'damp_b') if not road else ():
        cw, ch = ts.pictures[nm]
        for cy in range(ch):
            for cx in range(cw):
                lo, up, a = ts.metatiles[f'{nm}_{cx}_{cy}']
                ts.metatiles[f'{nm}_{cx}_{cy}~v'] = [vq(lo), vq(up), a]
                if f'{nm}_{cx}_{cy}' in ts.bases:
                    ts.bases[f'{nm}_{cx}_{cy}~v'] = ts.bases[f'{nm}_{cx}_{cy}']
    # props on the painted islets' turf (art-r5 D3): metatiles that pair an islet
    # cell's ground with a prop's upper layer, so they cost no tiles; the map
    # picks which cells (ch2.flats, '<islet>_<cx>_<cy>+<prop>')
    for nm, tops in islet_tops.items() if not road else ():
        for (cx, cy) in tops:
            lo = ts.metatiles[f'{nm}_{cx}_{cy}'][0]
            for pr in ('gorse', 'thrift', 'cairn', 'ilichen'):
                _, up, a = ts.metatiles[pr]
                ts.metatiles[f'{nm}_{cx}_{cy}+{pr}'] = [lo, up, SOLID]

    def anchor(cv):                           # a lost anchor, flukes in the mud
        cv.vline(7, 2, 10, RUST[1]); cv.vline(8, 2, 10, RUST[0])
        cv.ellipse(7.5, 2, 2, 1.5, RUST[2]); cv.ellipse(7.5, 2, 1, 0.6, 0)
        cv.hline(4, 4, 8, RUST[1])
        for k in range(5):
            cv.set(3 + k, 12 + (k // 3), RUST[1]); cv.set(12 - k, 12 + (k // 3), RUST[0])
        cv.set(2, 11, RUST[2]); cv.set(13, 11, RUST[1])
    prop('anchor', anchor, out=X_OUT)

    def barrel(cv):
        cv.ellipse(8, 9, 5, 5.5, WOOD[2])
        for x in range(4, 13):
            cv.set(x, 6, RUST[0]); cv.set(x, 12, RUST[0])
        cv.vline(5, 5, 9, WOOD[3]); cv.vline(10, 5, 9, WOOD[1]); cv.ellipse(8, 4.5, 4, 1.4, WOOD[4])
    prop('barrel', barrel, out=X_OUT)

    def crate(cv):
        cv.rect(3, 4, 10, 10, WOOD[2]); cv.rect(3, 4, 10, 2, WOOD[4])
        cv.line(3, 6, 12, 13, WOOD[1]); cv.vline(3, 4, 10, WOOD[3]); cv.vline(12, 4, 10, WOOD[1])
        cv.set(7, 9, X_OUT); cv.set(8, 9, X_OUT)       # the stencil (an anchor, too faint to read)
    prop('crate', crate, out=X_OUT)

    def post(cv):                             # a mooring post with rope, from when there was water
        cv.rect(6, 2, 4, 13, WOOD[2]); cv.vline(6, 2, 13, WOOD[3]); cv.hline(6, 2, 4, WOOD[4])
        cv.hline(5, 7, 6, ROPE); cv.hline(5, 9, 6, ROPE); cv.set(11, 10, ROPE); cv.set(12, 12, ROPE)
        cv.set(7, 12, BARN[1] if False else BONE[0])
    prop('post', post, out=X_OUT)

    # ---- pictures ----
    # a fishing smack keeled over on the mud (3x2)
    hs = Canvas(48, 32)
    for x in range(3, 45):
        t = (x - 24) / 21
        top = int(8 + 5 * t * t)
        bot = int(27 - 5 * t * t)
        for y in range(top, bot):
            k = 3 if y < top + 3 else 1 if y > bot - 5 else 2
            hs.set(x, y, WOOD[k])
        hs.set(x, top, WOOD[4])
        if (x // 4) % 2 == 0:
            hs.set(x, bot - 6, WOOD[0])
    for x in range(7, 42, 6):                  # strakes
        for y in range(10, 24):
            if hs.get(x, y) and (y % 4 == 0):
                hs.set(x, y, WOOD[1])
    hs.line(26, 9, 44, 0, WOOD[1]); hs.line(26, 10, 44, 1, WOOD[3])                # the mast, lying flat
    hs.line(32, 7, 40, 3, ROPE)
    for (x, y) in ((10, 22), (16, 24), (34, 23)):                                     # barnacles
        hs.set(x, y, BONE[0]); hs.set(x + 1, y, BONE[1])
    hs.rect(18, 18, 6, 4, X_OUT)                                                       # a stove-in plank
    hs.outline(X_OUT)
    ts.add_picture('smack', hs, attrs=['###', '###'], base='mud')
    if shoals:
        # the Kestrel: Tamsin's first cutter, beached on her side (8x3, ch5-r2 item 2).
        # Keel along the top, her deck facing us along the bottom with the
        # companion hatch open (cell 3,2: walkable, the way into her cabin),
        # bow to the east, a square transom west, the mast lying across the mud.
        kc = Canvas(128, 48)
        for x in range(6, 120):
            t = (x - 6) / 113                              # 0 = transom, 1 = stem
            top = int(9 + 3 * (1 - t) ** 2 + 14 * max(0.0, t - 0.78) ** 1.6 * 9)
            bot = int(41 - 12 * max(0.0, t - 0.8) ** 1.3 * 5)
            if bot - top < 3:
                continue
            for y in range(top, bot):
                u = (y - top) / max(1, bot - top)
                k = 4 if u < 0.1 else 3 if u < 0.4 else 2 if u < 0.75 else 1
                kc.set(x, y, WOOD[k])
            for y in range(top + 5, bot - 6, 5):           # strakes
                if (x + y * 3) % 29:
                    kc.set(x, y, WOOD[1] if y < 30 else WOOD[0])
            kc.set(x, top, X_OUT); kc.set(x, top + 1, IRON)        # tarred keel
            if bot - top > 10:
                kc.set(x, bot - 4, WOOD[4]); kc.set(x, bot - 3, WOOD[0])   # the rail
                if x % 7 == 0:
                    kc.vline(x, bot - 3, 3, WOOD[3])
        for y in range(10, 41):                            # the transom, square and painted
            kc.set(6, y, X_OUT); kc.set(7, y, PAINT[0]); kc.set(8, y, PAINT[1] if y % 6 else PAINT[0])
        for x in range(14, 26, 3):                         # her name board, letters long gone
            kc.hline(x, 15, 2, BONE[0])
        kc.rect(50, 32, 14, 9, X_OUT)                      # the companion hatch, open (cell 3,2)
        kc.hline(50, 31, 14, WOOD[4]); kc.vline(49, 31, 10, WOOD[3]); kc.vline(64, 31, 10, WOOD[0])
        kc.rect(53, 36, 8, 5, IRON)
        for (x, y) in ((22, 22), (31, 26), (72, 20), (84, 24), (95, 21), (40, 19)):   # barnacles
            kc.set(x, y, BONE[0]); kc.set(x + 1, y, BONE[1]); kc.set(x, y + 1, BONE[1])
        for x in range(10, 110):                           # weed line where she lay in water
            if (x * 5) % 7 < 3:
                kc.set(x, 13 + int(2 * ((x - 60) / 50) ** 2), ALG[0] if False else RUST[0])
        kc.line(70, 40, 18, 47, WOOD[1]); kc.line(70, 41, 18, 47, WOOD[3])   # the mast, fallen west
        kc.line(66, 38, 100, 47, ROPE); kc.line(40, 44, 26, 47, ROPE)
        kc.outline(X_OUT)
        K.drop_shadow(kc, None, X_OUT)
        ts.add_picture('kestrel', kc, attrs=['########', '########', '###D####'], base='mud')

    # the whale: a ribcage arching over the mud (4x3), walk-through between ribs
    wh = Canvas(64, 48)
    wh.line(4, 40, 60, 36, BONE[0]); wh.line(4, 41, 60, 37, BONE[0]); wh.line(4, 39, 60, 35, BONE[1])   # spine
    for k in range(7):
        x = 10 + k * 7
        h = 30 - abs(k - 3) * 4
        for y in range(40 - h, 40):
            u = (y - (40 - h)) / h
            xx = x + int(5 * math.sin(u * math.pi * 0.9))
            wh.set(xx, y, BONE[1]); wh.set(xx + 1, y, BONE[0])
    # skull at the right end
    K.lit_ellipse(wh, 58, 32, 6, 7, [BONE[0], BONE[0], BONE[1], BONE[1]])
    wh.ellipse(58, 30, 1.5, 1.5, X_OUT)
    wh.outline(X_OUT)
    ts.add_picture('whale', wh, attrs=['....', '....', '##.#'], base='mud')

    # a dead lantern buoy, tipped (1x2): iron cage, glass, one ember
    by = Canvas(16, 32)
    K.lit_ellipse(by, 8, 24, 7, 6, [PAINT[0], PAINT[0], PAINT[1], PAINT[1]])
    by.hline(1, 24, 14, IRON); by.hline(2, 25, 12, X_OUT)
    for x in (4, 8, 12):
        by.vline(x, 6, 13, IRON)
    by.rect(5, 9, 7, 8, WOOD[0]); by.vline(6, 10, 5, BONE[0])        # sooted glass, one glint
    by.set(8, 14, PAINT[1]); by.set(9, 14, RUST[2])                   # the last ember
    by.ellipse(8, 5, 4, 2, IRON); by.vline(8, 1, 3, IRON)
    by.outline(X_OUT)
    if not road:
        ts.add_picture('buoy', by, attrs=['#', '#'], base='mud')

    # the Halvard: an Admiralty supply hulk on her side in Wreck Hollow (6x4).
    # Keel along the top, deck rail along the bottom, a breach in the planking
    # at the bottom (the door into wreck_1).
    hk = Canvas(96, 64)
    for x in range(2, 94):
        t = (x - 48) / 46
        top = int(10 + 8 * t ** 4 + 3 * t * t)          # the keel's curve, bow and stern rising
        bot = int(56 - 6 * t ** 4)
        for y in range(top, bot):
            u = (y - top) / max(1, bot - top)
            k = 4 if u < 0.08 else 3 if u < 0.35 else 2 if u < 0.7 else 1
            hk.set(x, y, WOOD[k])
        for y in range(top + 6, bot - 4, 5):              # strakes
            if (x + y // 5 * 7) % 23:
                hk.set(x, y, WOOD[1] if y < 40 else WOOD[0])
        hk.set(x, top, X_OUT); hk.set(x, top + 1, IRON)   # tarred keel
        if 6 < x < 90:
            hk.set(x, bot - 3, WOOD[4]); hk.set(x, bot - 2, WOOD[0])     # the rail
            if x % 6 == 0:
                hk.vline(x, bot - 2, 2, WOOD[3])                          # stanchions
    for gx in range(14, 84, 12):                          # gunports, lids hanging open
        hk.rect(gx, 41, 5, 4, X_OUT); hk.hline(gx, 45, 5, WOOD[4])
    for (x, y) in ((20, 22), (27, 26), (60, 20), (71, 25), (44, 18), (52, 30), (80, 30)):   # barnacles
        hk.set(x, y, BONE[0]); hk.set(x + 1, y, BONE[1]); hk.set(x, y + 1, BONE[1])
    for x in range(8, 88):                                # copper sheathing gone green-brown at the keel
        if (x * 7) % 5 < 2:
            hk.set(x, 15 + int(3 * ((x - 48) / 46) ** 2), RUST[0])
    # the breach: jagged planks around a dark hole at the bottom (cell 2..3, row 3)
    for y in range(40, 64):
        for x in range(32, 64):
            d = ((x - 48) / 11) ** 2 + ((y - 58) / 14) ** 2
            j = 0.12 * ((x * 13 + y * 7) % 5)
            if d < 0.75 - j:
                hk.set(x, y, IRON if d < 0.45 else WOOD[0])
            elif d < 1.0 - j and hk.get(x, y):
                hk.set(x, y, WOOD[4] if y < 52 else WOOD[3])
    hk.line(4, 52, 0, 63, ROPE)                           # a mooring line trailing into the mud
    hk.outline(X_OUT)
    K.drop_shadow(hk, None, X_OUT)
    if not road:
        ts.add_picture('hulk', hk, attrs=['######', '######', '######', '##DD##'], base='mud')

    if outdir:
        ts.build(outdir)
    return ts


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    t = build_seabed(os.path.join(root, 'build', 'gfx'))
    t.preview(os.path.join(root, 'build', 'ts_seabed.png'), scale=3)
    print('tiles', len(t.chr) // 32)
