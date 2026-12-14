"""Abbey tileset: the Sunken Abbey, three hundred years under the sea and now
standing in the open on its rock, still wet.

Key light: cold grey daylight from the upper left, with colour only where
the stained glass throws it. Pale limestone gone green-grey with weed and
barnacles below an old tide line; flagstones that still hold puddles;
bronze bells gone to verdigris; the Tidewives' sailcloth and kelp-dyed
cloth the only warm, soft things in the place.

Ground is flagstone ('flag', variants, 'flag_wet' with puddles) with soft
drifts of silt ('silt') and the cloister's dead sea-grass ('garden'). The
belfry floor is boards ('boards'). Walls are the stone mass ('wall', upper
terrain) with two-cell faces ('wall_face2'/'wall_face'): ashlar courses, a
weed line and barnacles. Openings in the faces: 'window2'/'window' (lancet
glass), 'arch2'/'arch' (doorway, DOOR), 'niche2'/'niche' (the Lady of the
Tides), 'plaque2'/'plaque' (an inscription). Flood water ('flood') is solid.

Palettes
  1 floor   flagstones, grout, puddles, silt, moss
  2 stone   wall mass and faces, weed line, barnacles, bone
  3 water   flood water, shimmer (cycled), a copy of the flagstones for edges
  4 wood    pews, beams, boards, sailcloth, kelp cloth, rope, red runner
  5 bronze  bells, verdigris, iron snuffers, the Admiralty seal, flames (cycled)
  6 glass   stained glass: blue, red, gold, green, light, and three stone tones
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol, value_noise  # noqa: E402
from tileset import Tileset, SOLID, WATER, DOOR, ENCOUNT  # noqa: E402
import artkit as K  # noqa: E402
import stamps as S  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


PALS = [
    # 1 floor
    H('#0e1012', '#22282a', '#3a4442', '#4e5a56', '#66726a', '#808a7e', '#9ea694', '#2e4a52',
      '#5a8088', '#7a6e58', '#9c8e70', '#c0b08c', '#3e5232', '#5e7244', '#2a3030'),
    # 2 stone
    H('#0a0a0c', '#16181a', '#24282a', '#4a4a48', '#66645e', '#86827a', '#a49e92', '#c2bcae',
      '#ddd8c8', '#2e4430', '#4a6a3e', '#e8e4d8', '#8a8678', '#6a4a34', '#b0903c'),
    # 3 water
    H('#06090c', '#0e2630', '#163a46', '#1f5260', '#2c6c78', '#3e8a94', '#7cc0c4', '#b4e4e0',
      '#e8fcf8', '#3a4442', '#4e5a56', '#66726a', '#808a7e', '#22282a', '#000000'),
    # 4 wood
    H('#140c08', '#3a2414', '#58381e', '#7a522c', '#9c6e3c', '#c0904e', '#8a8270', '#b4ac96',
      '#dcd4bc', '#2e4a3a', '#4a6e52', '#c0a46a', '#6a2028', '#a43a3a', '#d8b860'),
    # 5 bronze
    H('#0c0a08', '#4a3016', '#7a5424', '#a87c34', '#d8b05a', '#3e7a68', '#6aa890', '#2e3034',
      '#50545a', '#b0302a', '#f8d070', '#f89838', '#fff4c0', '#e8e0c8', '#8a8e94'),
    # 6 glass
    H('#0c0c14', '#2a3a8a', '#4a6ad0', '#8a2030', '#d04050', '#c09030', '#f0d060', '#2a7040',
      '#50b060', '#f0f0d8', '#b8d0e0', '#66645e', '#86827a', '#a49e92', '#000000'),
]

# The boarded upper rooms (scriptorium, belfry): the wood ramp pulled toward grey, so whole floors of boards
# sit with the grey-green stone instead of glowing orange (style r1 S11: ground below 0.35 saturation;
# shadows lean violet, lights warm). Props elsewhere keep the warmer ramp.
WOOD_CALM = H('#140c10', '#2e2428', '#463a30', '#5f503f', '#7b6a52', '#9a8866')

# floor (palette 1)
F_OUT, GROUT = P(1, 1), P(1, 2)
FLAG = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]          # dark .. light
PUD = [P(1, 8), P(1, 9)]
SILT = [P(1, 10), P(1, 11), P(1, 12)]
MOSS = [P(1, 13), P(1, 14)]
F_SH = P(1, 15)
# stone (palette 2)
S_OUT = P(2, 1)
MASS = [P(2, 2), P(2, 3)]
LIME = [P(2, 4), P(2, 5), P(2, 6), P(2, 7), P(2, 8), P(2, 9)]   # dark .. light
WEED = [P(2, 10), P(2, 11)]
BARN = [P(2, 12), P(2, 13)]
RUSTS, GILT = P(2, 14), P(2, 15)
BONE = [BARN[1], BARN[0]]
# water (palette 3)
W_OUT = P(3, 1)
WAT = [P(3, 2), P(3, 3), P(3, 4), P(3, 5), P(3, 6)]
SHIM = [P(3, 7), P(3, 8), P(3, 9)]                          # cycled
WFLAG = [P(3, 10), P(3, 11), P(3, 12), P(3, 13)]
WGROUT = P(3, 14)
# wood (palette 4)
D_OUT = P(4, 1)
WOOD = [P(4, 2), P(4, 3), P(4, 4), P(4, 5), P(4, 6)]
CLOTH = [P(4, 7), P(4, 8), P(4, 9)]
KELP = [P(4, 10), P(4, 11)]
ROPE = P(4, 12)
RED = [P(4, 13), P(4, 14)]
GOLD4 = P(4, 15)
# bronze (palette 5)
B_OUT = P(5, 1)
BRONZE = [P(5, 2), P(5, 3), P(5, 4), P(5, 5)]
VERD = [P(5, 6), P(5, 7)]
IRON = [P(5, 8), P(5, 9)]
SEAL = P(5, 10)
FLAME = [P(5, 11), P(5, 12), P(5, 13)]                     # cycled
WAX, STEEL = P(5, 14), P(5, 15)
# glass (palette 6)
LEAD = P(6, 1)
BLUE = [P(6, 2), P(6, 3)]
GRED = [P(6, 4), P(6, 5)]
GGOLD = [P(6, 6), P(6, 7)]
GREEN = [P(6, 8), P(6, 9)]
GLOW = [P(6, 10), P(6, 11)]
GSTONE = [P(6, 12), P(6, 13), P(6, 14)]


def _rgb(i):
    return PALS[i // 16 - 1][i % 16]


def pal_fix(cv, pal):
    """In every 8x8 block that uses sub-palette `pal`, move the other colours to
    the nearest colour of `pal` (so glass can sit in a stone face)."""
    targets = [P(pal, s) for s in range(1, 16) if PALS[pal - 1][s] != (0, 0, 0)]
    for by in range(0, cv.h, 8):
        for bx in range(0, cv.w, 8):
            px = [cv.px[y][x] for y in range(by, by + 8) for x in range(bx, bx + 8)]
            if not any(v and v // 16 == pal for v in px):
                continue
            for y in range(by, by + 8):
                for x in range(bx, bx + 8):
                    v = cv.px[y][x]
                    if v and v // 16 != pal:
                        r, g, b = _rgb(v)
                        cv.px[y][x] = min(targets, key=lambda t: sum((a - c) ** 2 for a, c in zip(_rgb(t), (r, g, b))))
    return cv


def flag_tex(seed, worn=0.0, wet=0.0, cols=None, grout=None):
    """Big limestone flags: one course of long slabs per cell (staggered by
    the seed so neighbouring cells don't line up), each slab its own tone, a
    lit top edge, joints in a darker stone tone rather than black."""
    F = cols or FLAG
    G = grout or GROUT
    c = Canvas(16, 16, F[2])
    r = random.Random(seed)
    split = r.randrange(7, 10)                     # the cell holds two courses of unequal height
    for (y0, y1) in ((0, split), (split, 16)):
        off = r.randrange(0, 12)
        xs = [-off]
        while xs[-1] < 16:
            xs.append(xs[-1] + r.choice((9, 11, 12, 14)))
        for a, b in zip(xs, xs[1:]):
            tone = r.choice((1, 2, 2, 2, 3))
            for y in range(y0, y1):
                for x in range(a, b):
                    k = tone + (1 if y == y0 + 1 and a + 1 < x < b - 1 else 0) - (1 if y == y1 - 1 else 0)
                    c.set(x % 16, y, F[max(0, min(len(F) - 1, k))])
            for y in range(y0, y1):
                c.set(a % 16, y, F[0])
        for x in range(16):
            c.set(x, y0, F[0] if r.random() < 0.8 else G)
    for _ in range(3):
        c.set(r.randrange(16), r.randrange(16), F[1])
    for _ in range(int(4 * worn)):                  # cracks
        x, y = r.randrange(16), r.randrange(16)
        for k in range(r.randrange(3, 6)):
            c.set((x + k) % 16, (y + (k // 2)) % 16, G)
    if wet and PUD:
        cx, cy = r.randrange(5, 11), r.randrange(5, 11)
        for y in range(16):
            for x in range(16):
                d = ((x - cx) / (3 * wet + 1)) ** 2 + ((y - cy) / (2 * wet + 1)) ** 2
                if d < 1:
                    c.set(x, y, PUD[1] if (y < cy and x < cx) else PUD[0])
    return c


def flag64_tex(seed, cols=None, grout=None):
    """The precinct paving as one 64x64 block that tiles seamlessly: courses
    of different heights (5-12 px), each laid with slabs of different widths
    and joints that never line up with the cell grid, every slab its own
    tone, a lit top edge, some worn, chipped or cracked, a few with standing
    water. Laid continuously by the tileset pattern (mapc), so no 16-px
    period shows (art-r4: nothing on the grid)."""
    F = cols or FLAG
    G = grout or GROUT
    W = 64
    c = Canvas(W, W, F[2])
    r = random.Random(seed)
    heights = []
    while sum(heights) < W:
        heights.append(r.choice((5, 6, 7, 8, 9, 10, 12)))
    heights[-1] -= sum(heights) - W
    if heights[-1] < 4:
        heights[-2] += heights.pop()
    y0 = 0
    for h in heights:
        y1 = y0 + h
        off = r.randrange(0, W)
        xs = [off]
        while xs[-1] < off + W:
            xs.append(xs[-1] + r.choice((7, 9, 10, 12, 13, 15, 18, 22)))
        xs[-1] = off + W                                     # wrap: the last slab meets the first
        if xs[-1] - xs[-2] < 5:
            xs.pop(-2)
        for a, b in zip(xs, xs[1:]):
            tone = r.choice((1, 2, 2, 2, 3, 3))
            worn = r.random() < 0.25
            wet = False                                      # (puddle props do this; in the block they repeat every 64 px)
            for y in range(y0, y1):
                for x in range(a, b):
                    k = tone + (1 if y == y0 + 1 and a + 1 < x < b - 1 else 0) - (1 if y == y1 - 1 else 0)
                    if worn and r.random() < 0.18:
                        k -= 1
                    c.set(x % W, y, F[max(0, min(len(F) - 1, k))])
            if wet:
                cx, cy = (a + b) / 2, (y0 + y1) / 2
                for y in range(y0 + 1, y1 - 1):
                    for x in range(a + 2, b - 1):
                        d = ((x - cx) / ((b - a) / 2 - 1.5)) ** 2 + ((y - cy) / (h / 2 - 1)) ** 2
                        if d < 1:
                            c.set(x % W, y, PUD[1] if (y < cy and x < cx) else PUD[0])
            if r.random() < 0.2:                             # a crack across the slab
                x, y = r.uniform(a + 1, b - 1), y0 + 1
                while y < y1 - 1:
                    c.set(int(x) % W, y, G)
                    x += r.uniform(-1, 1); y += 1
            if r.random() < 0.15:                            # a chipped corner
                c.set((b - 2) % W, y1 - 2, G); c.set((b - 3) % W, y1 - 2, F[0])
            for y in range(y0, y1):
                c.set(a % W, y, F[0])
        for x in range(W):
            c.set(x, y0, F[0] if r.random() < 0.85 else G)
        y0 = y1
    return c


def rubble_fan(cw, ch, apex, seed):
    """A painted fall of masonry (BG1 overlay, stone palette): a fan of blocks
    and chips spilling from `apex` ('s' = the bottom edge, 'e' = the right
    edge, where the wall broke), big blocks near the breach, chips at the
    toe, sides spreading about 2:1 with a ragged edge. -> (canvas, attrs)."""
    w, h = cw * 16, ch * 16
    r = random.Random(seed)
    c = Canvas(w, h)
    nz = value_noise(w, h, 5, seed, wrap=False)

    def depth(x, y):                                       # 0 at the breach, 1 at the toe; None outside
        if apex == 's':
            t, across, half = (h - 1 - y) / h, x - w / 2, w / 2
        else:
            t, across, half = (w - 1 - x) / w, y - h / 2, h / 2
        spread = half * (0.35 + 0.65 * min(1.0, t * 1.6))
        a2 = (across / half) ** 2                          # the toe rounds off toward the sides
        if abs(across) > spread * (0.8 + 0.4 * nz[y][x]) or t + 0.35 * a2 > 0.8 + 0.2 * nz[y][x]:
            return None
        return t
    inside = [[depth(x, y) for x in range(w)] for y in range(h)]
    blocks = []
    for _ in range(900):
        x, y = r.uniform(2, w - 3), r.uniform(2, h - 3)
        t = inside[int(y)][int(x)]
        if t is None:
            continue
        rad = max(1.2, (1.0 - t) * 5.5 * r.uniform(0.6, 1.2))
        if all((x - bx) ** 2 + (y - by) ** 2 > (rad + br) ** 2 * 0.55 for bx, by, br in blocks):
            blocks.append((x, y, rad))
    # the mound (art-r9): a height field (distance to the heap's edge, higher toward
    # the breach) lit from the upper left: the crest and the upper-left faces are
    # brightest, the front edge mid, so it reads as a pile, not a dish
    dist = [[0 if inside[y][x] is not None else -1 for x in range(w)] for y in range(h)]
    frontier = [(x, y) for y in range(h) for x in range(w) if inside[y][x] is not None and
                any(not (0 <= x + dx < w and 0 <= y + dy < h) or inside[y + dy][x + dx] is None
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for (x, y) in frontier:
        dist[y][x] = 1
    d = 1
    while frontier:
        nxt = []
        for (x, y) in frontier:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and dist[yy][xx] == 0:
                    dist[yy][xx] = d + 1
                    nxt.append((xx, yy))
        frontier, d = nxt, d + 1
    H = [[(min(1.0, dist[y][x] / 9.0) ** 0.6) * (0.55 + 0.45 * (1.0 - inside[y][x])) if dist[y][x] > 0 else 0.0
          for x in range(w)] for y in range(h)]

    def shade(x, y):
        hh = H[y][x]
        up = H[y - 1][x - 1] if x > 0 and y > 0 else 0.0
        return hh + 10.0 * (hh - up)                     # facing the light (upper left) is brighter
    for y in range(h):
        for x in range(w):
            if inside[y][x] is None:
                continue
            k = int(0.6 + 2.8 * shade(x, y) + 0.6 * nz[y][x])
            if r.random() < 0.12:
                k -= 1                                     # gaps between stones
            c.set(x, y, LIME[max(0, min(4, k))])
    lifted = []
    for (x, y, rad) in blocks:
        if rad < 1.8:
            continue                                      # chips are in the bed already
        t = inside[int(y)][int(x)]
        lift = (1.0 - t) * 3
        lifted.append((x, max(rad + 1, y - lift), rad))
    blocks = sorted(lifted, key=lambda b: b[1])           # back to front
    for (x, y, rad) in blocks:
        ht = H[min(h - 1, int(y))][min(w - 1, int(x))]       # height on the heap
        if rad > 2.6 and r.random() < 0.75:               # a squared ashlar block, tilted
            a = r.uniform(-0.6, 0.6)
            ca, sa = math.cos(a), math.sin(a)
            for yy in range(int(y - rad - 2), int(y + rad + 2)):
                for xx in range(int(x - rad - 2), int(x + rad + 2)):
                    u, v = (xx - x) * ca + (yy - y) * sa, -(xx - x) * sa + (yy - y) * ca
                    if abs(u) <= rad and abs(v) <= rad * 0.7:
                        k = 3 if v < -rad * 0.3 else 1 if v > rad * 0.3 else 2   # lit top, mid face, dark front
                        if abs(u) > rad - 1 or abs(v) > rad * 0.7 - 1:
                            k = 0
                        elif ht > 0.6 and k >= 2:            # high on the heap: catches the light
                            k += 1
                        c.set(xx, yy, LIME[k])
        else:
            K.lit_ellipse(c, x, y, rad, rad * 0.75, LIME[1:] if ht > 0.6 else LIME[:4], outline=S_OUT)
    c.outline(S_OUT)                                      # a ragged dark rim round the heap
    src = [row[:] for row in c.px]
    for y in range(h):                                    # then a dithered shadow on the floor, down-right
        for x in range(w):
            if src[y][x] != 0:
                continue
            near = any(0 <= x - o < w and 0 <= y - o < h and src[y - o][x - o] not in (0, MASS[0]) for o in (1, 2, 3))
            far = any(0 <= x - o < w and 0 <= y - o < h and src[y - o][x - o] not in (0, MASS[0]) for o in (4, 5))
            if near or (far and (x + y) % 2 == 0):
                c.set(x, y, MASS[0])
    attrs = []
    for cy in range(ch):
        row = ''
        for cx in range(cw):
            n = sum(1 for y in range(cy * 16, cy * 16 + 16) for x in range(cx * 16, cx * 16 + 16)
                    if inside[y][x] is not None and inside[y][x] < 0.75)
            row += '#' if n > 140 else '.'
        attrs.append(row)
    return c, attrs


def fallen_column(cw, ch, seed, angle=-0.16):
    """An arcade column lying where it fell, in drums, at a slant: a lit
    cylinder with joint lines, a broken jagged end and a dark shadow side."""
    w, h = cw * 16, ch * 16
    r = random.Random(seed)
    c = Canvas(w, h)
    x0, y0, x1, y1 = 6, h * 0.62, w - 8, h * 0.62 + (w - 14) * math.tan(angle)
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    R = 6.5
    joints = sorted(r.uniform(12, L - 10) for _ in range(3))
    for y in range(h):
        for x in range(w):
            t = (x - x0) * ux + (y - y0) * uy
            d = -(x - x0) * uy + (y - y0) * ux                # across: negative = top (lit)
            jag = 2.5 * math.sin(d * 1.7 + seed) if t > L - 6 else 0
            if 0 <= t <= L - 3 + jag and abs(d) <= R:
                k = 5 if d < -R * 0.55 else 4 if d < -R * 0.1 else 3 if d < R * 0.45 else 1
                if any(abs(t - j) < 0.8 for j in joints):
                    k = 0
                if abs(d) > R - 1 or t < 1:
                    k = 0
                c.set(x, y, LIME[k])
            elif 0 <= t <= L and R < d <= R + 3 and (x + y) % 2 == 0:
                c.set(x, y, MASS[0])                          # its shadow on the floor
    for _ in range(14):                                     # chips round the broken end
        t, d = L + r.uniform(-4, 8), r.uniform(-R - 3, R + 3)
        x, y = int(x0 + ux * t - uy * d), int(y0 + uy * t + ux * d)
        if 0 <= x < w - 1 and 0 <= y < h - 1:
            c.set(x, y, LIME[3]); c.set(x + 1, y, LIME[1])
    attrs = [''.join('#' if any(c.get(x, y) in LIME[1:] for y in range(cy * 16, cy * 16 + 16)
                                for x in range(cx * 16, cx * 16 + 16)) else '.' for cx in range(cw))
             for cy in range(ch)]
    return c, attrs


def pew_heap(cw, ch, seed):
    """Pews the sea shoved into a heap: five benches at angles, stacked."""
    w, h = cw * 16, ch * 16
    r = random.Random(seed)
    c = Canvas(w, h)
    for k in range(7):
        cx, cy = w / 2 + r.uniform(-w * 0.22, w * 0.22), h / 2 + r.uniform(-h * 0.2, h * 0.2)
        a = r.uniform(-0.9, 0.9)
        L, T = r.uniform(28, 38), r.uniform(7, 9)
        ca, sa = math.cos(a), math.sin(a)
        for y in range(h):
            for x in range(w):
                u, v = (x - cx) * ca + (y - cy) * sa, -(x - cx) * sa + (y - cy) * ca
                if abs(u) <= L / 2 and abs(v) <= T / 2:
                    col = WOOD[3] if v < -T / 4 else WOOD[2] if v < T / 4 else WOOD[1]
                    if abs(u) > L / 2 - 1 or abs(v) > T / 2 - 1:
                        col = D_OUT
                    c.set(x, y, col)
                elif abs(u) <= L / 2 and T / 2 < v <= T / 2 + 2 and c.get(x, y) == 0:
                    c.set(x, y, WOOD[0])                      # the back's edge, in shade
    attrs = [''.join('#' if sum(1 for y in range(cy * 16, cy * 16 + 16) for x in range(cx * 16, cx * 16 + 16)
                                if c.get(x, y)) > 60 else '.' for cx in range(cw)) for cy in range(ch)]
    return c, attrs


def drift_form(cv, mask, seed):
    """Give a painted silt drift a shape: a lit crest on the windward side, a
    shaded lee, ripple lines across it, half-buried slab edges and a damp
    ring at the rim (art-r5 A4)."""
    h, w = len(mask), len(mask[0])
    d = S.signed_dist(mask, cap=10)
    r = random.Random(seed)
    ph = r.uniform(0, 6.3)
    for y in range(h):
        for x in range(w):
            v = d[y][x]
            if v >= 3:
                # crest: brighter toward the upper-left inside, lee darker toward the lower-right
                g = (d[max(0, y - 2)][x] - d[min(h - 1, y + 2)][x]) + (d[y][max(0, x - 2)] - d[y][min(w - 1, x + 2)])
                rip = math.sin((x * 0.55 + y * 0.9) * 0.9 + ph + 0.6 * math.sin(x * 0.11))
                col = cv.px[y][x]
                if g < -1.5:
                    col = SILT[2]
                elif g > 1.5:
                    col = SILT[0]
                if rip > 0.93:
                    col = SILT[0]
                elif rip > 0.8:
                    col = SILT[2]
                cv.px[y][x] = col
            elif -2 <= v < 0 and cv.px[y][x] in FLAG and r.random() < 0.3:
                cv.px[y][x] = F_SH                           # damp ring
    return cv


def flag128_tex(seed, cols=None, grout=None, H=96, alt=False):
    """The paving as one 128x64 block that tiles seamlessly: rows of 32-px
    squares with a random offset per row, each square split into one to four
    flagstones (squares and oblongs of mixed size), joints that wander a
    pixel, every stone its own tone, no pale stones forming a lattice
    (art-r5 A3). Laid continuously by the tileset pattern."""
    F = cols or FLAG
    G = grout or GROUT
    W = 128
    c = Canvas(W, H, F[2])
    r = random.Random(seed)
    # random ashlar on a 4-px torus grid: greedy fill with stones of mixed size, so
    # joints stagger and no horizontal joint runs far (art-r6: no 32-px courses)
    GW, GH = W // 4, H // 4

    def fill(occ, r, stones):
        for gy in range(GH):
            for gx in range(GW):
                if occ[gy][gx]:
                    continue
                w = r.choice((3, 4, 4, 5, 5, 6, 7, 8))
                h = r.choice((3, 3, 4, 4, 5, 6))
                if r.random() < 0.5:
                    w, h = max(3, h), max(3, min(7, w))
                ww = 0
                while ww < w and not occ[gy][(gx + ww) % GW]:
                    ww += 1
                hh = 0
                while hh < h and all(not occ[(gy + hh) % GH][(gx + i) % GW] for i in range(ww)):
                    hh += 1
                for yy in range(hh):
                    for xx in range(ww):
                        occ[(gy + yy) % GH][(gx + xx) % GW] = True
                stones.append((gx * 4, gy * 4, ww * 4, hh * 4))
        return stones
    stones = fill([[False] * GW for _ in range(GH)], r, [])

    def on_border(st):                                    # covers a grid cell on the block's edge
        x, y, rw, rh = st
        xs = [(x // 4 + i) % GW for i in range(rw // 4)]
        ys = [(y // 4 + i) % GH for i in range(rh // 4)]
        return 0 in xs or GW - 1 in xs or 0 in ys or GH - 1 in ys
    wob = value_noise(W, H, 6, seed + 5)
    mott = value_noise(W, H, 9, seed + 3)

    def hsh(xx, yy, k):                                   # per-pixel hash in [0, 1): same in every fill
        v = (xx * 73856093) ^ (yy * 19349663) ^ (k * 83492791)
        return ((v * 2654435761) & 0xFFFFFF) / 0x1000000

    def paint(cv, i, st, rs, mk=1, win=None):  # noqa: win unused now
        x, y, rw, rh = st
        tone = rs.choice((1, 2, 2, 2, 3, 3))
        worn = rs.random() < 0.3
        for yy in range(y, y + rh):
            for xx in range(x, x + rw):
                k = tone + (1 if yy == y + 1 and x + 1 < xx < x + rw - 1 and tone < 3 else 0) \
                    - (1 if yy == y + rh - 1 else 0)
                if worn and rs.random() < 0.15:
                    k -= 1
                if win is not None and (xx // 32, yy // 32) not in win:
                    continue                               # alternate fill: only inside its windows
                m = mott[yy % H][xx % W]
                if hsh(xx, yy, mk) < 0.22:                 # fine mottling, no lattice
                    k += 1 if m > 0.6 else -1 if m < 0.4 else 0
                cv.set(xx % W, yy % H, F[max(0, min(3, k))])
        if rs.random() < 0.22 and win is None:            # a crack, inside this one flag
            xx, yy = rs.uniform(x + 2, x + rw - 2), y + 1
            while yy < y + rh - 1:
                cv.set(int(xx) % W, yy % H, G); xx += rs.uniform(-1.2, 1.2); yy += 1

    def joints(cv):                                       # joints, wandering a pixel
        for (x, y, rw, rh) in stones:
            for xx in range(x, x + rw):
                j = int(wob[y % H][xx % W] * 2.2) - 1
                cv.set(xx % W, (y + max(0, j)) % H, F[0] if hsh(xx, y, 2) < 0.85 else G)
            for yy in range(y, y + rh):
                j = int(wob[yy % H][x % W] * 2.2) - 1
                cv.set((x + max(0, j)) % W, yy % H, F[0])
    for i, st in enumerate(stones):
        paint(c, i, st, random.Random(seed * 1000 + i))
    joints(c)
    if not alt:
        return c
    # an alternate block (art-r9): the stones that touch the block's edge stay,
    # the interior is laid afresh, so the two fills join seamlessly in any mix
    border = [st for st in stones if on_border(st)]
    occ = [[False] * GW for _ in range(GH)]
    for (x, y, rw, rh) in border:
        for yy in range(rh // 4):
            for xx in range(rw // 4):
                occ[(y // 4 + yy) % GH][(x // 4 + xx) % GW] = True
    inner = fill(occ, random.Random(seed * 7919), [])
    c2 = Canvas(W, H, F[2])
    for i, st in enumerate(stones):
        if on_border(st):
            paint(c2, i, st, random.Random(seed * 1000 + i))
    for i, st in enumerate(inner):
        paint(c2, i, st, random.Random(seed * 3571 + i))
    saved = stones[:]
    stones[:] = border + inner
    joints(c2)
    stones[:] = saved
    return c, c2


def ashlar(cv, x0, y0, w, h, seed, cols=LIME, out=S_OUT):
    """Fill a rectangle with ashlar courses (6 px high), each block lit on top."""
    r = random.Random(seed)
    for row in range((h + 5) // 6):
        y = y0 + row * 6
        off = r.randrange(0, 8)
        bx = x0 - off
        while bx < x0 + w:
            bw = r.choice((7, 8, 9, 10))
            tone = r.choice((1, 2, 2, 3))
            for yy in range(y, min(y + 6, y0 + h)):
                for xx in range(max(bx, x0), min(bx + bw, x0 + w)):
                    k = tone + (1 if yy == y + 1 else 0) - (1 if yy == y + 5 else 0)
                    cv.set(xx, yy, cols[max(0, min(len(cols) - 1, k))])
            if x0 <= bx < x0 + w:
                cv.vline(bx, y, min(6, y0 + h - y), cols[0])
            bx += bw
        if y < y0 + h:
            cv.hline(x0, y, w, cols[0])


def face_col(le, re_, seed):
    """Two-cell wall face (32 px): a lit coping, ashlar courses, the old tide
    line (weed, then barnacles), a damp foot."""
    r = random.Random(seed)
    c = Canvas(16, 32)
    ashlar(c, 0, 4, 16, 26, seed)
    for x in range(16):
        c.set(x, 0, LIME[5]); c.set(x, 1, LIME[4]); c.set(x, 2, LIME[1]); c.set(x, 3, S_OUT)
    for x in range(16):                              # tide line
        if r.random() < 0.8:
            c.set(x, 19, WEED[1])
        c.set(x, 20, WEED[0])
        if r.random() < 0.45:
            c.set(x, 21 + r.randrange(2), WEED[r.randrange(2)])
    for _ in range(8):
        x, y = r.randrange(0, 15), r.randrange(23, 29)
        c.set(x, y, BARN[0]); c.set(x + 1, y, BARN[1])
    for x in range(16):
        c.set(x, 29, LIME[0]); c.set(x, 30, MASS[1]); c.set(x, 31, S_OUT)
    _sides(c, le, re_)
    return c


def _sides(c, le, re_):
    for side, on in (('l', le), ('r', re_)):
        if not on:
            continue
        for y in range(c.h):
            for i in range(2):
                c.px[y][i if side == 'l' else 15 - i] = 0
            c.set(2 if side == 'l' else 13, y, S_OUT)


def window_face(seed, scheme):
    """A lancet window in the face: lead lines, two-tone glass panes, a
    pointed head. scheme picks the glass colours."""
    c = face_col(0, 0, seed)
    A, B = {'blue': (BLUE, GGOLD), 'red': (GRED, GGOLD), 'green': (GREEN, BLUE)}[scheme]
    for y in range(3, 27):
        for x in range(3, 13):
            hw = 5 if y > 9 else 5 * math.sqrt(max(0, 1 - ((9 - y) / 6.5) ** 2))
            if abs(x - 7.5) <= hw:
                c.set(x, y, LEAD if abs(x - 7.5) > hw - 1 else (A[1] if (x + y) % 7 < 3 else A[0]))
    for y in (13, 19):                               # lead cames and a centre mullion
        c.hline(3, y, 10, LEAD)
    c.vline(7, 6, 21, LEAD); c.vline(8, 6, 21, LEAD)
    for (x, y) in ((5, 16), (10, 16), (5, 22), (10, 22), (7, 9)):
        c.set(x, y, B[1]); c.set(x, y + 1, B[0])
    c.hline(2, 27, 12, LIME[4]); c.hline(2, 28, 12, LIME[1])         # sill
    return pal_fix(c, 6)


def arch_face(seed, le=0, re_=0):
    """A round-headed doorway into darkness (the door itself long rotted)."""
    c = face_col(le, re_, seed)
    for y in range(6, 32):
        for x in range(2, 14):
            d = ((x - 7.5) / 6) ** 2 + ((y - 12) / 7) ** 2
            if y >= 12 and abs(x - 7.5) <= 6 or d < 1:
                inner = y >= 12 and abs(x - 7.5) <= 4.6 or ((x - 7.5) / 4.6) ** 2 + ((y - 12) / 5.6) ** 2 < 1
                c.set(x, y, MASS[0] if inner else (LIME[5] if x < 7 else LIME[3]))
    for k, x in enumerate(range(3, 13, 2)):         # voussoirs
        c.set(x, int(6 + abs(7.5 - x) // 2), LIME[0])
    return c


def niche_face(seed):
    """A shell-headed niche with the Lady of the Tides: a veiled figure holding
    a lantern, worn smooth, with weed in her lap."""
    c = face_col(0, 0, seed)
    for y in range(5, 28):
        for x in range(3, 13):
            d = ((x - 7.5) / 5) ** 2 + ((y - 10) / 5) ** 2
            if (y >= 10 and abs(x - 7.5) <= 5) or d < 1:
                c.set(x, y, MASS[1] if x > 4 else MASS[0])
    for k in range(5):                               # the scallop head
        c.line(8, 10, int(3 + k * 2.4), 5 + abs(2 - k), LIME[2])
    K.lit_ellipse(c, 7.5, 12, 2.2, 2.2, LIME[2:], light=(-0.6, -0.8))
    for y in range(14, 27):
        hw = 2 + (y - 14) * 0.22
        for x in range(int(7.5 - hw), int(7.5 + hw) + 1):
            c.set(x, y, LIME[4] if x < 8 else LIME[2])
    c.set(10, 16, GILT); c.set(10, 17, GILT); c.set(11, 17, GILT)        # her lantern
    c.hline(5, 22, 5, WEED[1]); c.set(6, 23, WEED[0])
    c.hline(3, 27, 10, LIME[4])
    return c


def plaque_face(seed):
    c = face_col(0, 0, seed)
    c.rect(3, 8, 10, 12, LIME[4]); c.rect(4, 9, 8, 10, LIME[3])
    c.hline(3, 8, 10, LIME[5]); c.vline(12, 8, 12, LIME[1]); c.hline(3, 19, 10, LIME[1])
    for y in (11, 13, 15, 17):                       # carved lines
        for x in range(5, 11):
            if (x * 7 + y) % 5:
                c.set(x, y, LIME[1])
    return c


# per-map tile streaming by tileset: the court and cloister ('abbey') and the
# rooms inside ('abbey_in') get their own set, each dropping the other's props
OUT_ONLY = {'garth', 'ashlar', 'col_down', 'fall_s', 'ashlar_arc', 'brazier', 'column', 'driftwood', 'eave', 'fire', 'garden_bed', 'net', 'rack',
            'roof', 'roof2', 'skiff', 'spire', 'tent', 'totem'}
IN_ONLY = {'hanger_empty', 'bell_down', 'boards_hole', 'altar', 'pew_heap', 'fall_e', 'fall_e2', 'beam', 'bell_cracked', 'bell_fallen', 'bell_great', 'bell_mid', 'bell_small', 'bell_treble',
           'boards', 'boards2', 'books', 'candles', 'candles_out', 'cauldron', 'desk', 'desk_tip', 'stool', 'stool_tip', 'table_tip', 'glow', 'hearth', 'hearth2',
           'lectern', 'pew', 'pew_broken', 'pew_l', 'pew_r', 'ropes', 'rose', 'rose2', 'runner_l', 'runner_r',
           'shelf', 'shelf2', 'shelfb', 'shelfb2', 'skulls', 'skullwall', 'skullwall2', 'snuffers', 'stairs_dn',
           'stairs_flood', 'stairs_up', 'table', 'table_bowls', 'table_l', 'table_r', 'window_g', 'window_g2'}


# the dark rooms below (crypt, ossuary, vault: 'abbey_dk') split from the lit
# rooms ('abbey_in') so each has room for the 128x128 paving block (art-r8)
DK_ONLY = {'silt', 'skulls', 'skullwall', 'skullwall2', 'snuffers'}
LIT_ONLY = {'hanger_empty', 'bell_down', 'boards_hole', 'altar', 'beam', 'bell_cracked', 'bell_great', 'bell_mid', 'bell_small', 'bell_treble', 'boards', 'boards2',
            'books', 'cauldron', 'desk', 'desk_tip', 'font', 'hearth', 'hearth2', 'lectern', 'pew',
            'pew_broken', 'pew_heap', 'pew_l', 'pew_r', 'ropes', 'rose', 'rose2', 'runner_l', 'runner_r', 'shelf', 'shelf2',
            'shelfb', 'shelfb2', 'stool', 'stool_tip', 'table', 'table_bowls', 'table_l', 'table_r', 'table_tip',
            'window_g', 'window_g2', 'stairs_flood'}


# the court ('abbey') and the cloister ('abbey_cl') split (art-r9: room for the garth and drift variants)
COURT_ONLY = {'ashlar', 'ashlar_arc', 'brazier', 'column', 'driftwood', 'eave', 'fall_s', 'fire', 'gdoor', 'gdoor2', 'net',
              'rack', 'roof', 'roof2', 'skiff', 'spire', 'tent', 'totem', 'garden_bed'}
CL_ONLY = {'garth', 'col_down', 'tomb', 'font'}

# the upper floors (scriptorium, belfry: 'abbey_up', plank floors) split from the
# paved rooms below so both have room for alternate paving stones (art-r9)
UP_ONLY = {'hanger_empty', 'bell_down', 'boards_hole', 'beam', 'bell_cracked', 'bell_fallen', 'bell_great', 'bell_mid', 'bell_small', 'bell_treble', 'boards',
           'boards2', 'desk_tip', 'fall_e2', 'ropes'}
LOW_ONLY = {'altar', 'cauldron', 'fall_e', 'font', 'glow', 'hearth', 'hearth2', 'pew', 'pew_broken', 'pew_heap', 'pew_l',
            'pew_r', 'rose', 'rose2', 'runner_l', 'runner_r', 'stairs_flood', 'table', 'table_bowls', 'table_l',
            'table_r', 'table_tip'}
# tilesets whose paving has an alternate 128x96 block (same edge stones, new interior)
ALT_BLOCK = {'abbey', 'abbey_cl', 'abbey_in', 'abbey_dk'}


def build_abbey(outdir=None, name='abbey'):
    ts = Tileset(name)
    skip = {'abbey': IN_ONLY | DK_ONLY | CL_ONLY, 'abbey_cl': IN_ONLY | DK_ONLY | COURT_ONLY, 'abbey_in': OUT_ONLY | DK_ONLY | UP_ONLY | {'drift_d'},
            'abbey_dk': OUT_ONLY | LIT_ONLY, 'abbey_up': OUT_ONLY | DK_ONLY | LOW_ONLY}[name]

    def skipped(nm):
        b = nm.split(':')[0]
        return b in skip or b.rsplit('_', 1)[0] in skip and b.rsplit('_', 1)[-1].isdigit()
    for meth in ('add', 'add_picture', 'add_terrain'):
        orig = getattr(ts, meth)
        setattr(ts, meth, (lambda o: lambda nm, *a, **k: None if skipped(nm) else o(nm, *a, **k))(orig))
    for i, pal in enumerate(PALS, 1):
        if i == 4 and name == 'abbey_up':
            pal = WOOD_CALM + pal[len(WOOD_CALM):]
        ts.palette(i, pal)
    ts.cycle(3, 7, 3, 12)        # flood shimmer
    ts.cycle(5, 11, 3, 7)        # candle and fire flames

    FB, FB2 = flag128_tex(17, alt=True) if name in ALT_BLOCK else (flag128_tex(17), None)
    flag = FB.sub(0, 0, 16, 16)
    ts.add('void', Canvas(16, 16, F_OUT), attr=SOLID)
    # the paving: one 128x64 block laid continuously ('flag' is its top-left
    # cell, 'flag_p<qx><qy>' the rest); maps keep writing flag/flag2/flag3/
    # flag_wet and mapc swaps every one for the block cell at its position
    names = []
    for qy in range(FB.h // 16):
        for qx in range(8):
            nm = 'flag' if (qx, qy) == (0, 0) else f'flag_p{qx}{qy}'
            if nm != 'flag':
                ts.add(nm, FB.sub(qx * 16, qy * 16, 16, 16))
            names.append(nm)
    ts.add('flag', flag)
    ts.add('flag2', FB.sub(16, 0, 16, 16))
    ts.add('flag3', FB.sub(32, 16, 16, 16))
    ts.add('flag_wet', FB.sub(16, 32, 16, 16))
    alts = {}
    if FB2 is not None:                                   # the alternate block's cells, chosen per block by mapc
        for qy in range(FB.h // 16):
            for qx in range(8):
                a, b = FB.sub(qx * 16, qy * 16, 16, 16), FB2.sub(qx * 16, qy * 16, 16, 16)
                if a.px != b.px:
                    ts.add(f'flag_a{qx}{qy}', b)
                    alts[names[qy * 8 + qx]] = f'flag_a{qx}{qy}'
    ts.patterns = {'flag': {'w': 8, 'h': FB.h // 16, 'names': names, 'alts': alts,
                            'members': ['flag', 'flag2', 'flag3', 'flag_wet'] + names[1:]}}
    sh = flag.copy()
    for y in range(7):
        for x in range(16):
            if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                sh.px[y][x] = F_SH if sh.px[y][x] != GROUT else F_OUT
    ts.add('flag_sh', sh)
    silt = K.tex(16, 16, [SILT[0], SILT[1], SILT[1], SILT[2]], scale=5, seed=3, contrast=0.7)
    for (x, y) in ((3, 4), (11, 9), (6, 13)):
        silt.set(x, y, SILT[2]); silt.set(x + 1, y, FLAG[0])
    ts.add_terrain('silt', K.soft_quadrants(silt, flag, depth=3, radius=5, soft=2.5, seed=4))
    grass = K.tex(16, 16, [MOSS[0], MOSS[0], MOSS[1], SILT[0]], scale=4, seed=7, contrast=0.9)
    r = random.Random(7)
    for _ in range(9):                               # dead blades
        x, y = r.randrange(16), r.randrange(2, 16)
        grass.set(x, y, SILT[1]); grass.set(x, y - 1, SILT[2] if r.random() < 0.5 else MOSS[1])
    ts.add_terrain('garden', K.soft_quadrants(grass, flag, depth=2, radius=5, soft=1.5, edge=F_OUT, seed=5),
                   attr=ENCOUNT)
    # painted drifts and the dead garden bed: soft organic stamps on the
    # 64-px paving (maps place them on the 4-cell grid, ch3.al4)
    for nm, (cw, ch, lobes, sd, tex, edge, at) in {
            'drift_a': (5, 3, [(2.5, 1.5, 2.3, 1.1), (1.4, 1.9, 1.2, 0.8), (3.8, 1.2, 1.0, 0.7)], 41, silt, None, '.'),
            'drift_b': (3, 4, [(1.5, 2.0, 1.2, 1.8), (1.9, 3.0, 0.9, 0.8)], 43, silt, None, '.'),
            'drift_c': (4, 2, [(1.6, 1.1, 1.5, 0.6), (2.9, 0.9, 1.0, 0.5)], 49, silt, None, '.'),   # a long low tongue
            'drift_d': (2, 2, [(1.0, 1.0, 0.9, 0.8)], 53, silt, None, '.'),                         # a small heap
            'garden_bed': (8, 5, [(4.0, 2.5, 3.6, 2.1), (2.2, 3.0, 1.8, 1.4), (6.0, 2.0, 1.6, 1.4)], 47, grass,
                           F_OUT, 'e'),
            # the cloister garth: a squarish lawn gone ragged at the corners, not the court's blob (art-r9)
            'garth': (6, 6, [(3.0, 3.0, 2.6, 2.6), (1.4, 1.5, 1.2, 1.1), (4.7, 1.4, 1.1, 1.0), (1.3, 4.6, 1.0, 1.1),
                             (4.6, 4.7, 1.2, 1.1)], 59, grass, F_OUT, 'e')}.items():
        cv, mask = S.patch_stamp(cw, ch, lobes, sd, tex, FB, soft=3.0 if tex is silt else 1.5, edge=edge)
        if tex is silt:
            drift_form(cv, mask, sd)
        ts.add_picture(nm, Canvas(cv.w, cv.h), attrs=[at * cw] * ch, ground=cv)
    # the sea's damage, painted whole (art-r5 A1): falls of masonry under a
    # breach, a fallen arcade column, pews shoved into a heap
    for nm, (cv, attrs) in (('fall_s', rubble_fan(8, 4, 's', 61)), ('fall_e', rubble_fan(4, 6, 'e', 63)),
                            ('fall_e2', rubble_fan(3, 3, 'e', 71)),
                            ('col_down', fallen_column(6, 2, 65)), ('pew_heap', pew_heap(4, 3, 67))):
        ts.add_picture(nm, cv, attrs=attrs, base='flag')
    ts.canon = {'flag2': 'flag', 'flag3': 'flag', 'flag_wet': 'flag', 'flag_sh': 'flag'}
    ts.canon.update({n: 'flag' for n in names[1:]})
    ts.void = [MASS[0], MASS[1]]
    ts.shadows = {n: 'flag_sh' for n in ['flag', 'flag2', 'flag3', 'flag_wet'] + names[1:]}

    # belfry boards (palette 4)
    def boards_tex(seed):
        c = Canvas(16, 16)
        rr = random.Random(seed)
        for col in range(4):
            x0 = col * 4
            tone = rr.choice((1, 2, 2, 3))
            for x in range(x0, x0 + 4):
                for y in range(16):
                    c.set(x, y, WOOD[tone + (1 if x == x0 + 1 else 0) - (1 if x == x0 + 3 else 0)])
            c.vline(x0 + 3, 0, 16, WOOD[0])
            j = rr.randrange(16)
            c.hline(x0, j, 3, WOOD[0])
            c.set(x0 + 1, (j + 3) % 16, D_OUT)
        return c
    boards = boards_tex(2)
    ts.add('boards', boards)
    ts.add('boards2', boards_tex(6))
    bsh = boards.copy()
    for y in range(7):
        for x in range(16):
            if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                bsh.px[y][x] = WOOD[0] if bsh.px[y][x] != D_OUT else D_OUT
    ts.add('boards_sh', bsh)

    # a hole in the belfry floor where the fifth bell went through (art-r9): the
    # planks end in splinters round it, the joists show in the dark below
    hole = Canvas(48, 32)
    for yy in range(0, 32, 16):
        for xx in range(0, 48, 16):
            hole.blit(boards_tex(2 + (xx // 16 + yy // 16) % 2 * 4), xx, yy, transparent=False)
    hr = random.Random(91)
    for col in range(12):
        x0 = col * 4
        cx = (x0 + 2 - 24) / 19.0
        if abs(cx) >= 1:
            continue
        half = 11 * math.sqrt(1 - cx * cx)
        top = int(16 - half + hr.randint(-2, 2))
        bot = int(16 + half + hr.randint(-2, 2))
        for x in range(x0, x0 + 4):
            jag = hr.randint(0, 2) if x != x0 + 3 else 0
            for y in range(max(1, top + jag), min(31, bot - jag)):
                hole.set(x, y, D_OUT)
            if top + jag - 1 > 0:
                hole.set(x, top + jag - 1, WOOD[0])          # the broken plank end, in shade
            if bot - jag < 31:
                hole.set(x, bot - jag, WOOD[4])              # the far lip catches the light
    # depth (art-r10): the cut planks' thickness under the near (top) lip, two
    # joists crossing below with a lit top, and the floor of the room beneath,
    # dim, at the bottom of the hole
    for x in range(48):
        ys = [y for y in range(32) if hole.get(x, y) == D_OUT]
        if not ys:
            continue
        y0, y1 = ys[0], ys[-1]
        for y in range(y0, min(y1, y0 + 3)):
            hole.set(x, y, WOOD[1] if y < y0 + 2 else WOOD[0])
        for y in range(max(y0 + 3, y1 - 5), y1 + 1):
            if (x // 4) % 2 == 0 and y > y0 + 3:
                hole.set(x, y, WOOD[0])                       # boards of the floor below, far off
    for jx in (17, 31):                                     # joists far below, running north-south
        for y in range(32):
            for x in (jx, jx + 1, jx + 2):
                if hole.get(x, y) == D_OUT:
                    hole.set(x, y, WOOD[1] if x == jx else WOOD[0])
    ts.add_picture('boards_hole', hole, attrs=['###', '###'], base='boards')
    ts.canon.update({'boards2': 'boards', 'boards_sh': 'boards'})
    ts.shadows.update({'boards': 'boards_sh', 'boards2': 'boards_sh'})
    # the red runner up the nave (2 cells wide, cloth edges on the tile grid)
    for nm, side in (('runner_l', 'l'), ('runner_r', 'r')):
        c = Canvas(16, 16, RED[0])
        for y in range(16):
            for x in range(16):
                if (x + y * 3) % 9 == 0:
                    c.set(x, y, RED[1])
        x0 = 1 if side == 'l' else 13
        c.vline(x0, 0, 16, GOLD4); c.vline(x0 + (1 if side == 'l' else 1), 0, 16, D_OUT)
        c.vline(0 if side == 'l' else 15, 0, 16, D_OUT)
        ts.add(nm, c)

    # stone mass and faces
    # the mass is only MASS colours (no lighter speck): on dark maps they go
    # black, so the lantern doesn't light the void (ts.void, field/light.asm)
    mass = K.tex(16, 16, [MASS[0], MASS[0], MASS[1], MASS[1]], scale=4, seed=2, contrast=0.6)
    ts.add_terrain('wall', K.soft_quadrants(mass, Canvas(16, 16), depth=2, radius=3, soft=0.6, edge=S_OUT,
                                            edge2=LIME[0], seed=6),
                   attr=SOLID, upper=True, pri=False, base='flag')

    def face_pair(nm, fc, attr2=SOLID, attr1=SOLID):
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add(nm + '2', top, attr=attr2)
        ts.add(nm, flag, upper=fc.sub(0, 16, 16, 16), attr=attr1, upper_pri=False, base='flag')

    for sfx, le, re_ in (('', 0, 0), ('_l', 1, 0), ('_r', 0, 1), ('_lr', 1, 1)):
        fc = face_col(le, re_, 3)
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add('wall_face2' + sfx, top, attr=SOLID)
        ts.add('wall_face' + sfx, flag, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='flag')
    face_pair('window', window_face(11, 'blue'))
    face_pair('window_r', window_face(12, 'red'))
    face_pair('window_g', window_face(13, 'green'))
    face_pair('arch', arch_face(14), attr1=DOOR)
    face_pair('niche', niche_face(15))
    face_pair('plaque', plaque_face(16))
    # the great doors, barred with an Admiralty chain (2 cells wide)
    gd = Canvas(32, 32)
    ashlar(gd, 0, 4, 32, 26, 21)
    for x in range(32):
        gd.set(x, 0, LIME[5]); gd.set(x, 1, LIME[4]); gd.set(x, 2, LIME[1]); gd.set(x, 3, S_OUT)
    for y in range(5, 32):
        for x in range(3, 29):
            d = ((x - 15.5) / 13) ** 2 + ((y - 13) / 8.5) ** 2
            if (y >= 13 and abs(x - 15.5) <= 13) or d < 1:
                gd.set(x, y, LIME[5] if x < 8 else LIME[2])
            if (y >= 13 and abs(x - 15.5) <= 11) or ((x - 15.5) / 11) ** 2 + ((y - 13) / 7) ** 2 < 1:
                gd.set(x, y, MASS[1])
    doors = Canvas(32, 32)
    for y in range(14, 32):                          # the oak leaves, black with age
        for x in range(5, 27):
            if (y >= 14 and abs(x - 15.5) <= 10):
                doors.set(x, y, WOOD[1] if x % 5 else WOOD[0])
    for x in range(5, 27):
        doors.set(x, 14, WOOD[2])
    doors.vline(15, 14, 18, D_OUT); doors.vline(16, 14, 18, WOOD[0])
    for y in (18, 25):
        doors.hline(5, y, 22, D_OUT)
    for k in range(4):                               # the chain across them (iron in wood pal: rope tone)
        doors.ellipse(9 + k * 5, 21, 2, 1.3, ROPE, fill=False)
    gdc = gd.copy()
    gdc.blit(doors, 0, 0)
    gdc.rect(14, 19, 4, 5, D_OUT); gdc.rect(15, 20, 2, 3, GOLD4)          # the padlock, stamped
    # stone and wood meet inside 8x8 blocks: give each block one palette
    gdc = _one_pal_per_block(gdc, prefer=4)
    for cx in range(2):
        top = mass.copy()
        top.blit(gdc.sub(cx * 16, 0, 16, 16), 0, 0)
        ts.add(f'gdoor2_{cx}', top, attr=SOLID)
        ts.add(f'gdoor_{cx}', flag, upper=gdc.sub(cx * 16, 16, 16, 16), attr=SOLID, upper_pri=False, base='flag')

    # the abbey roof seen from the court: old slates, lichen, a lead ridge;
    # an eave course; plain ashlar for tall facades; the belfry spire
    def roof_tex(seed):
        c = Canvas(16, 16)
        rr = random.Random(seed)
        for row in range(4):
            y0 = row * 4
            off = 0 if row % 2 else 3
            for x in range(16):
                k = 1 + (1 if (x + off) % 6 < 3 else 0) - (1 if (x + off) % 6 == 5 else 0)
                for y in range(y0, y0 + 4):
                    c.set(x, y, LIME[max(0, k - (1 if y == y0 + 3 else 0))] if y > y0 else MASS[1])
            for x in range(16):
                if (x + off) % 6 == 0:
                    c.vline(x, y0 + 1, 3, MASS[1])
        for _ in range(3):                           # lichen
            x, y = rr.randrange(14), rr.randrange(14)
            c.set(x, y, WEED[1]); c.set(x + 1, y, WEED[0]); c.set(x, y + 1, WEED[0])
        return c
    ts.add('roof', roof_tex(3), attr=SOLID)
    ts.add('roof2', roof_tex(8), attr=SOLID)
    ev = roof_tex(3)
    for x in range(16):
        ev.set(x, 11, LIME[4]); ev.set(x, 12, LIME[3]); ev.set(x, 13, LIME[1]); ev.set(x, 14, MASS[0])
        ev.set(x, 15, S_OUT)
    ts.add('eave', ev, attr=SOLID)
    asr = Canvas(16, 16)
    ashlar(asr, 0, 0, 16, 16, 41)
    ts.add('ashlar', asr, attr=SOLID)
    asw = Canvas(16, 16)
    ashlar(asw, 0, 0, 16, 16, 43)
    for y in range(4, 16):                           # a blind arcade carved in the facade
        for x in range(4, 12):
            if y >= 8 or ((x - 7.5) / 4) ** 2 + ((y - 8) / 4) ** 2 < 1:
                asw.set(x, y, LIME[1] if x > 5 else LIME[0])
    ts.add('ashlar_arc', asw, attr=SOLID)
    sp = Canvas(48, 48)
    for y in range(48):
        for x in range(48):
            dx, dy = x - 23.5, y - 23.5
            if abs(dx) + abs(dy) * 0 < 22 and abs(dy) < 22:
                tri = 'n' if dy < -abs(dx) else 's' if dy > abs(dx) else 'w' if dx < 0 else 'e'
                base = {'n': 3, 'w': 4, 'e': 1, 's': 2}[tri]
                k = base - (1 if (int(abs(dx) + abs(dy)) % 4 == 0) else 0)
                sp.set(x, y, LIME[max(0, k)])
                if abs(abs(dx) - abs(dy)) < 0.8:
                    sp.set(x, y, LIME[5] if dy < 0 else MASS[1])
    sp.ellipse(23.5, 23.5, 3.5, 3.5, GILT); sp.ellipse(23.5, 23.5, 1.5, 1.5, LIME[5])
    sp.outline(S_OUT)
    ts.add_picture('spire', sp, attrs=['###', '###', '###'], base='roof')

    # flood water over a palette-3 copy of the flags
    wflag = flag_tex(1, cols=WFLAG, grout=WGROUT)
    wat = K.tex(16, 16, [WAT[0], WAT[1], WAT[1], WAT[2]], scale=5, seed=7, contrast=0.8)
    for (x, y) in ((3, 3), (11, 7), (6, 12), (13, 13)):
        wat.set(x, y, SHIM[(x + y) % 3]); wat.set(x + 1, y, SHIM[(x + y + 1) % 3])
    ts.add_terrain('flood', K.soft_quadrants(wat, wflag, depth=3, radius=4, soft=1.0, edge=WAT[3],
                                             edge2=WAT[4], seed=9), attr=SOLID | WATER)

    # stairs: down (dark well), up, and the stairwell full of water
    def stair(down, water=False):
        c = Canvas(16, 16)
        for k in range(4):
            y = k * 4
            if water:
                cols = WFLAG
            else:
                cols = FLAG
            tone = (3 - k) if down else k
            tone = max(0, min(3, tone))
            c.rect(0, y, 16, 4, cols[tone])
            c.hline(0, y, 16, cols[min(3, tone + 1)])
            c.hline(0, y + 3, 16, F_OUT if not water else W_OUT)
        if down:
            for y in range(8, 16):
                for x in range(16):
                    if K.bayer(x, y) < (y - 8) / 8:
                        c.set(x, y, F_OUT if not water else W_OUT)
        if water:
            for y in range(5, 16):
                for x in range(16):
                    c.set(x, y, WAT[1] if (x + y) % 5 else SHIM[(x // 3) % 3])
            c.hline(0, 5, 16, WAT[4])
        c.vline(0, 0, 16, F_OUT if not water else W_OUT); c.vline(15, 0, 16, F_OUT if not water else W_OUT)
        return c
    ts.add('stairs_dn', stair(True), attr=DOOR)
    ts.add('stairs_up', stair(False), attr=DOOR)
    ts.add('stairs_flood', stair(True, water=True), attr=SOLID)
    # a coloured light pool from the glass (walkable overlay)
    glow = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            u = (x - y * 0.5) % 16
            if 3 < u < 13 and K.bayer(x, y) < 0.28 - abs(u - 8) / 22:
                glow.set(x, y, GLOW[0] if (x + y) % 5 else [BLUE[1], GRED[1], GGOLD[1]][(x // 5) % 3])
    ts.add('glow', flag, upper=glow, attr=0, upper_pri=True, base='flag')

    # ---- props ----
    def prop(nm, draw, attr=SOLID, out=D_OUT, shadow=True, base='flag', ground=None):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(out)
        if shadow:
            K.drop_shadow(cv, None, out)
        cv = _one_pal_per_block(cv, out // 16)
        ts.add(nm, ground or flag, upper=cv, attr=attr, upper_pri=False, base=base)

    def pew(cv, l, r_):
        cv.rect(0 if not l else 2, 4, 16 - (2 if l else 0) - (2 if r_ else 0), 4, WOOD[3])   # backrest
        cv.hline(0 if not l else 2, 4, 16 - (2 if l else 0) - (2 if r_ else 0), WOOD[4])
        cv.rect(0 if not l else 2, 9, 16 - (2 if l else 0) - (2 if r_ else 0), 3, WOOD[2])   # seat
        cv.hline(0 if not l else 2, 9, 16 - (2 if l else 0) - (2 if r_ else 0), WOOD[3])
        for x in ([2] if l else []) + ([13] if r_ else []):
            cv.rect(x, 2, 1, 12, WOOD[1]); cv.set(x, 2, WOOD[4])
        cv.hline(0, 12, 16, WOOD[0] if not (l or r_) else WOOD[0])
    prop('pew', lambda cv: pew(cv, 0, 0))
    prop('pew_l', lambda cv: pew(cv, 1, 0))
    prop('pew_r', lambda cv: pew(cv, 0, 1))

    def pew_broken(cv):
        pew(cv, 0, 0)
        for x in range(6, 11):
            for y in range(3, 13):
                cv.set(x, y, 0)
        cv.line(5, 5, 9, 12, WOOD[2]); cv.line(11, 4, 12, 12, WOOD[1])
    prop('pew_broken', pew_broken)

    def lectern(cv):
        cv.rect(7, 7, 2, 7, WOOD[2]); cv.hline(5, 14, 6, WOOD[1])
        for y in range(3, 8):
            cv.hline(3 + (7 - y), y, 10 - 2 * (7 - y) + 4, WOOD[3])
        cv.hline(4, 3, 8, CLOTH[2]); cv.hline(5, 4, 6, CLOTH[1])          # the open book
        cv.set(8, 3, D_OUT)
    prop('lectern', lectern)

    def crate(cv):
        cv.rect(2, 3, 12, 12, WOOD[2]); cv.rect(2, 3, 12, 3, WOOD[4]); cv.vline(2, 3, 12, WOOD[3])
        cv.vline(13, 3, 12, WOOD[1]); cv.line(3, 6, 12, 14, WOOD[1])
    prop('crate', crate)

    def tent_drift(cv):                              # driftwood bundle
        for k in range(4):
            cv.line(2, 10 + k, 13, 6 + k * 1.5, WOOD[1 + k % 3])
    prop('driftwood', tent_drift, attr=SOLID)

    def rack(cv):                                    # a drying rack hung with kelp
        cv.vline(2, 3, 12, WOOD[2]); cv.vline(13, 3, 12, WOOD[2]); cv.hline(1, 4, 14, WOOD[3])
        for x in range(3, 13, 2):
            cv.vline(x, 5, 6 + (x % 3), KELP[(x // 2) % 2])
    prop('rack', rack)

    def totem(cv):                                   # a Tidewife pole hung with shells
        cv.rect(7, 2, 2, 13, WOOD[2]); cv.vline(7, 2, 13, WOOD[3])
        cv.hline(4, 4, 8, ROPE)
        for (x, y) in ((4, 6), (11, 6), (5, 9), (10, 9)):
            cv.set(x, y, CLOTH[2]); cv.set(x, y + 1, CLOTH[1])
        cv.ellipse(8, 2, 2, 1.5, KELP[1])
    prop('totem', totem)

    def ropes(cv):                                   # bell ropes hanging from the beams (walkable)
        cv.vline(7, 0, 15, ROPE); cv.vline(8, 0, 15, WOOD[3])
        for y in range(4, 10):                     # the sally: a woollen grip
            cv.hline(6, y, 4, [RED[1], CLOTH[2], KELP[1]][(y // 2) % 3])
        cv.set(7, 15, WOOD[1])
    prop('ropes', ropes, attr=SOLID, shadow=False, ground=boards, base='boards')

    def beam(cv):                                    # a fallen beam in the belfry
        cv.rect(0, 5, 16, 6, WOOD[2]); cv.hline(0, 5, 16, WOOD[4]); cv.hline(0, 10, 16, WOOD[0])
        for x in (4, 11):
            cv.vline(x, 6, 4, WOOD[1])
    prop('beam', beam, ground=boards, base='boards')

    # bronze and iron
    def candles(cv):                                 # a branched candlestand
        cv.vline(8, 6, 8, BRONZE[2]); cv.hline(4, 7, 9, BRONZE[2]); cv.hline(5, 14, 6, BRONZE[1])
        for x in (4, 8, 12):
            cv.rect(x, 4, 1, 3, WAX)
            cv.set(x, 3, FLAME[0]); cv.set(x, 2, FLAME[1]); cv.set(x, 1, FLAME[2])
            cv.set(x - 1, 3, FLAME[2]); cv.set(x + 1, 2, FLAME[0])
    prop('candles', candles, out=B_OUT)

    def candles_out(cv):
        cv.vline(8, 6, 8, BRONZE[2]); cv.hline(4, 7, 9, BRONZE[2]); cv.hline(5, 14, 6, BRONZE[1])
        for x in (4, 8, 12):
            cv.rect(x, 4, 1, 3, WAX)
        cv.set(8, 4, IRON[0]); cv.set(8, 3, IRON[1])          # a snuffer cap on the middle one
    prop('candles_out', candles_out, out=B_OUT)

    def snuffers(cv):                                # a rack of Admiralty lantern snuffers
        cv.hline(1, 13, 14, IRON[0]); cv.hline(1, 6, 14, IRON[1])
        for x in (2, 6, 10):
            cv.rect(x, 7, 4, 5, IRON[1]); cv.hline(x, 7, 4, STEEL); cv.set(x + 1, 3, IRON[0])
            cv.line(x + 1, 3, x + 2, 7, IRON[0])
            cv.set(x + 1, 9, SEAL); cv.set(x + 2, 9, SEAL)       # the red seal on each cap
    prop('snuffers', snuffers, out=B_OUT)

    def brazier(cv):                                 # an iron fire basket (Tidewife camp)
        cv.line(4, 14, 7, 9, IRON[0]); cv.line(12, 14, 9, 9, IRON[0])
        cv.ellipse(8, 9, 5, 2.4, IRON[1])
        for (x, y) in ((6, 6), (8, 4), (10, 6), (7, 7), (9, 7)):
            cv.set(x, y, FLAME[(x + y) % 3]); cv.set(x, y + 1, FLAME[(x + y + 1) % 3])
    prop('brazier', brazier, out=B_OUT)

    def bell_small(cv):                              # a fallen hand bell
        K.lit_ellipse(cv, 8, 9, 5, 5, BRONZE, light=(-0.6, -0.8))
        for y in range(10, 14):
            cv.hline(3, y, 11, VERD[0] if (y % 2) else BRONZE[1])
        cv.hline(2, 13, 13, BRONZE[3]); cv.set(8, 3, BRONZE[0])
    prop('bell_small', bell_small, out=B_OUT)

    # stone things
    def urn(cv):
        K.lit_ellipse(cv, 8, 9, 4.5, 5, LIME[1:], light=(-0.6, -0.8))
        cv.rect(6, 2, 4, 3, LIME[3]); cv.hline(5, 2, 6, LIME[4]); cv.hline(5, 13, 6, LIME[0])
        cv.hline(4, 9, 9, WEED[0])
    prop('urn', urn, out=S_OUT)

    def rubble(cv):
        for (x, y, rx) in ((5, 10, 3.5), (11, 9, 3), (8, 6, 2.5), (12, 13, 2)):
            K.lit_ellipse(cv, x, y, rx, rx * 0.75, LIME[1:5], light=(-0.6, -0.8))
    prop('rubble', rubble, out=S_OUT)

    def bones(cv):
        cv.line(3, 10, 12, 8, BONE[0]); cv.ellipse(12, 7, 2, 1.6, BONE[0]); cv.set(12, 7, S_OUT)
        for x in range(5, 11, 2):
            cv.line(x, 9, x - 1, 6, BONE[1])
    prop('bones', bones, attr=0, out=S_OUT, shadow=False)

    def skull(cv):                                   # crypt shelf skulls
        for x in (4, 11):
            cv.ellipse(x, 8, 3, 2.6, BONE[0]); cv.set(x - 1, 8, S_OUT); cv.set(x + 1, 8, S_OUT)
            cv.hline(x - 1, 10, 3, BONE[1])
    prop('skulls', skull, out=S_OUT)

    def font(cv):                                    # a holy-water stoup, still full (palette 3)
        cv.ellipse(8, 8, 6, 4, WFLAG[2]); cv.ellipse(8, 8, 4.5, 2.6, WAT[2]); cv.set(6, 7, SHIM[0])
        cv.rect(6, 11, 4, 4, WFLAG[1]); cv.hline(5, 14, 6, WFLAG[0])
    prop('font', font, out=W_OUT)

    def shells(cv):
        for (x, y) in ((4, 5), (11, 9), (6, 12), (13, 3)):
            cv.ellipse(x, y, 1.8, 1.3, SILT[2]); cv.set(x - 1, y, SILT[0])
    prop('shells', shells, attr=0, out=F_OUT, shadow=False)

    def weeds(cv):                                   # dried weed in the cracks (walkable)
        for x0 in (3, 7, 12):
            for y in range(6, 14):
                cv.set(x0 + int(math.sin(y * 0.8 + x0)), y, MOSS[1] if y % 3 else MOSS[0])
    prop('weeds', weeds, attr=0, out=F_OUT, shadow=False)

    # ---- pictures ----
    # a pillar: base and drum (1x2), drawn over the floor
    pl = Canvas(16, 32)
    for y in range(3, 29):
        for x in range(3, 13):
            pl.set(x, y, LIME[4] if x < 6 else LIME[3] if x < 10 else LIME[1])
    pl.rect(1, 0, 14, 4, LIME[4]); pl.hline(1, 0, 14, LIME[5]); pl.hline(1, 3, 14, LIME[1])
    pl.rect(1, 27, 14, 4, LIME[3]); pl.hline(1, 27, 14, LIME[4]); pl.hline(1, 30, 14, LIME[0])
    for y in range(17, 22):
        pl.hline(3, y, 10, WEED[(y + 1) % 2])
    for (x, y) in ((4, 24), (9, 25), (11, 23)):
        pl.set(x, y, BARN[0])
    pl.outline(S_OUT)
    K.drop_shadow(pl, None, S_OUT)
    ts.add_picture('pillar', pl, attrs=['#', '#'], pri=['1', '0'], base='flag')
    # the altar (3x2): a stone table with a carved front and a gilt lantern
    al = Canvas(48, 32)
    al.rect(2, 8, 44, 22, LIME[3]); al.rect(2, 8, 44, 4, LIME[5]); al.hline(2, 12, 44, LIME[1])
    for x in range(6, 44, 9):
        al.rect(x, 15, 6, 12, LIME[2]); al.vline(x, 15, 12, LIME[4]); al.hline(x, 26, 6, LIME[0])
    al.hline(2, 29, 44, LIME[0])
    al.rect(20, 1, 8, 8, GILT); al.rect(22, 3, 4, 4, MASS[1]); al.hline(19, 0, 10, GILT)
    al.outline(S_OUT)
    K.drop_shadow(al, None, S_OUT)
    ts.add_picture('altar', al, attrs=['###', '###'], base='flag')
    # a sarcophagus (1x2) with an effigy on the lid
    sc = Canvas(16, 32)
    sc.rect(1, 2, 14, 28, LIME[2]); sc.rect(2, 3, 12, 25, LIME[4])
    K.lit_ellipse(sc, 8, 8, 3, 3, LIME[2:6])
    for y in range(11, 26):
        hw = 3.5 - abs(y - 18) * 0.1
        sc.hline(int(8 - hw), y, int(hw * 2), LIME[5] if y < 18 else LIME[3])
    sc.vline(8, 12, 5, LIME[2]); sc.hline(1, 29, 14, LIME[0])
    sc.outline(S_OUT)
    K.drop_shadow(sc, None, S_OUT)
    ts.add_picture('tomb', sc, attrs=['#', '#'], base='flag')
    # a Tidewife tent (3x2) of patched sailcloth with kelp-green bunting
    tn = Canvas(48, 32)
    for y in range(2, 30):
        hw = 4 + (y - 2) * 0.8
        for x in range(int(24 - hw), int(24 + hw) + 1):
            if 0 <= x < 48:
                tn.set(x, y, CLOTH[2] if x < 24 - hw * 0.2 else CLOTH[1] if x < 24 + hw * 0.5 else CLOTH[0])
    for k in range(4):                               # patches and seams
        tn.rect(12 + k * 7, 16 + (k % 2) * 6, 4, 3, CLOTH[0] if k % 2 else KELP[1])
    for y in range(18, 30):                          # the flap, open
        hw = (y - 18) * 0.45
        for x in range(int(24 - hw), int(24 + hw) + 1):
            tn.set(x, y, D_OUT)
    tn.line(24, 0, 24, 3, WOOD[3])
    for x in range(10, 40, 3):                       # bunting
        y = 8 + int((x - 24) ** 2 / 90)
        tn.set(x, y, KELP[(x // 3) % 2]); tn.set(x, y + 1, KELP[0])
    tn.hline(0, 30, 48, 0)
    tn.outline(D_OUT)
    K.drop_shadow(tn, None, D_OUT)
    ts.add_picture('tent', tn, attrs=['###', '#D#'], base='flag')
    # the camp fire (1x1, flames on top half: palette 5; logs bottom half: palette 4)
    fire = Canvas(16, 16)
    for (x, y) in ((5, 5), (8, 3), (11, 5), (7, 6), (9, 6), (6, 4), (10, 4), (8, 5)):
        fire.set(x, y, FLAME[(x + y) % 3]); fire.set(x, y + 1, FLAME[(x + y + 1) % 3])
    for k in range(3):
        fire.line(3, 10 + k, 12, 13 - k, WOOD[1 + k])
    fire.outline(D_OUT)
    for y in range(8):                               # the top half's outline in the flame palette
        for x in range(16):
            if fire.px[y][x] == D_OUT:
                fire.px[y][x] = B_OUT
    ts.add('fire', flag, upper=fire, attr=SOLID, upper_pri=False, base='flag')
    # a rose window (3 wide), set into a face (face2 + face rows)
    rw = Canvas(48, 32)
    ashlar(rw, 0, 4, 48, 26, 31)
    for x in range(48):
        rw.set(x, 0, LIME[5]); rw.set(x, 1, LIME[4]); rw.set(x, 2, LIME[1]); rw.set(x, 3, S_OUT)
    for x in range(48):
        rw.set(x, 29, LIME[0]); rw.set(x, 30, MASS[1]); rw.set(x, 31, S_OUT)
    cx, cy = 23.5, 16
    for y in range(32):
        for x in range(48):
            d = math.hypot(x - cx, (y - cy) * 1.0)
            a = math.atan2(y - cy, x - cx)
            if d < 13:
                if d > 11.5:
                    rw.set(x, y, LIME[4] if y < cy else LIME[2])
                elif d < 2.5:
                    rw.set(x, y, GGOLD[1] if d < 1.5 else LEAD)
                else:
                    pet = int(((a + math.pi) / (2 * math.pi)) * 8) % 8
                    edge = abs(((a + math.pi) / (2 * math.pi) * 8) % 1 - 0.5) > 0.42 or abs(d - 7) < 0.5
                    rw.set(x, y, LEAD if edge else ([BLUE[1], GRED[1], BLUE[0], GGOLD[0]][pet % 4]
                                                    if d > 7 else [GRED[0], GGOLD[1], GREEN[1], BLUE[1]][pet % 4]))
    pal_fix(rw, 6)
    for cxi in range(3):
        top = mass.copy()
        top.blit(rw.sub(cxi * 16, 0, 16, 16), 0, 0)
        ts.add(f'rose2_{cxi}', top, attr=SOLID)
        ts.add(f'rose_{cxi}', flag, upper=rw.sub(cxi * 16, 16, 16, 16), attr=SOLID, upper_pri=False, base='flag')


    # ---- revision 1: rooms of the abbey, weathering, the four bells ----
    def bell(cv, cx, top, w, h, crack=False):
        for y in range(top, top + h):
            t = (y - top) / h
            hw = w * (0.38 + 0.62 * t ** 1.6)
            for x in range(int(cx - hw), int(cx + hw) + 1):
                lx = (x - (cx - hw)) / max(1, 2 * hw)
                k = 3 if lx < 0.25 else 2 if lx < 0.55 else 1 if lx < 0.85 else 0
                cv.set(x, y, BRONZE[k])
        for y in range(top + int(h * 0.5), top + h - 1):
            if y % 4 == 0:                           # verdigris runs down the waist
                for x in range(int(cx - w), int(cx + w) + 1):
                    if cv.get(x, y) in BRONZE and (x * 3 + y) % 5:
                        cv.set(x, y, VERD[0] if x < cx else VERD[1])
        cv.hline(int(cx - w * 0.9), top + int(h * 0.72), int(w * 1.8), BRONZE[3])   # the sound bow
        cv.hline(int(cx - w), top + h - 1, int(2 * w) + 1, BRONZE[3])
        cv.hline(int(cx - w) + 1, top + h, int(2 * w) - 1, BRONZE[0])
        cv.rect(int(cx) - 2, top - 4, 5, 4, IRON[0]); cv.hline(int(cx) - 2, top - 4, 5, IRON[1])
        if crack:
            x, y = int(cx) + 2, top + 2
            for k in range(h - 2):
                cv.set(x, y + k, B_OUT); x += (1 if k % 3 == 0 else 0) - (1 if k % 5 == 0 else 0)

    def bell_pic(nm, w_cells, h_cells, bw, bh, crack=False):
        W, Hh = w_cells * 16, h_cells * 16
        cv = Canvas(W, Hh)
        cv.rect(0, 1, W, 3, WOOD[2]); cv.hline(0, 1, W, WOOD[4]); cv.hline(0, 3, W, WOOD[0])  # the headstock beam
        top = 8
        bell(cv, W / 2 - 0.5, top, bw, bh, crack)
        cv = _one_pal_per_block(cv, prefer=5)
        cv.outline(B_OUT)
        K.drop_shadow(cv, None, B_OUT)
        cv = _one_pal_per_block(cv, prefer=5)
        ts.add_picture(nm, cv, attrs=['#' * w_cells] * h_cells, base='boards')
    bell_pic('bell_great', 3, 3, 21, 34)             # the deep voice
    bell_pic('bell_mid', 2, 2, 12, 20)               # the middle voice
    bell_pic('bell_treble', 1, 2, 6, 14)             # the bright voice
    bell_pic('bell_cracked', 2, 2, 11, 18, crack=True)   # the Novice: cracked, voiceless
    # the Old Mother, the first great bell, fallen on her side in the crypt (3x2)
    of = Canvas(48, 32)
    for y in range(4, 30):
        for x in range(4, 46):
            t = (x - 4) / 42
            hw = 13 * (0.38 + 0.62 * t ** 1.6)
            if abs(y - 17) <= hw:
                ly = (y - (17 - hw)) / max(1, 2 * hw)
                of.set(x, y, BRONZE[3 if ly < 0.25 else 2 if ly < 0.55 else 1 if ly < 0.85 else 0])
    for x in range(10, 46, 5):
        for y in range(4, 30):
            if of.get(x, y) in BRONZE and (y * 7 + x) % 3:
                of.set(x, y, VERD[0])
    of.ellipse(44, 17, 3, 12, MASS[0])                # her open mouth
    for k in range(18):                                # the crack
        of.set(20 + k, 9 + (k // 2) % 3 + k // 3, B_OUT)
    of = _one_pal_per_block(of, prefer=5)
    of.outline(B_OUT)
    K.drop_shadow(of, None, B_OUT)
    of = _one_pal_per_block(of, prefer=5)
    ts.add_picture('bell_fallen', of, attrs=['###', '###'], base='flag')
    # the belfry's own fallen bell (art-r10: not the vault's stamp): smaller,
    # mouth to the west, lip dented where it hit the planks, no verdigris yet
    bd = Canvas(32, 32)
    for y in range(3, 30):
        for x in range(3, 30):
            t = (29 - x) / 26
            hw = 11 * (0.4 + 0.6 * t ** 1.4)
            if abs(y - 16) <= hw:
                ly = (y - (16 - hw)) / max(1, 2 * hw)
                bd.set(x, y, BRONZE[3 if ly < 0.22 else 2 if ly < 0.6 else 1 if ly < 0.88 else 0])
    bd.ellipse(4, 16, 2.5, 10, MASS[0])                # the mouth, facing west
    for y in range(6, 13):                             # the dent in the lip
        bd.set(5 + (y - 6) // 3, y, BRONZE[0])
    bd.rect(28, 13, 3, 6, BRONZE[1]); bd.hline(28, 13, 3, BRONZE[3])   # the crown loop
    for x in range(9, 27, 6):                          # cast bands
        for y in range(3, 30):
            if bd.get(x, y) in BRONZE[1:]:
                bd.set(x, y, BRONZE[0] if bd.get(x, y) != BRONZE[3] else BRONZE[2])
    bd = _one_pal_per_block(bd, prefer=5)
    bd.outline(B_OUT)
    K.drop_shadow(bd, None, B_OUT)
    bd = _one_pal_per_block(bd, prefer=5)
    ts.add_picture('bell_down', bd, attrs=['##', '##'], base='boards')
    # the fifth bell's hanger, empty (art-r11): its beam, the iron strap torn
    # open and a frayed rope end hanging over the hole
    hg = Canvas(48, 16)
    hg.rect(2, 3, 44, 5, WOOD[2]); hg.hline(2, 3, 44, WOOD[4]); hg.hline(2, 7, 44, WOOD[0])
    for x in (12, 30):
        hg.set(x, 5, WOOD[0]); hg.set(x + 1, 5, WOOD[0])             # old peg holes
    hg.rect(21, 2, 6, 7, D_OUT); hg.rect(22, 3, 4, 5, WOOD[1])        # the strap
    hg.line(21, 9, 18, 13, D_OUT); hg.line(26, 9, 29, 12, D_OUT)     # torn open
    hg.line(24, 8, 25, 14, WOOD[3]); hg.set(24, 15, WOOD[1]); hg.set(26, 15, WOOD[1])   # the rope end
    hg.outline(D_OUT)
    K.drop_shadow(hg, None, D_OUT)
    hg = _one_pal_per_block(hg, D_OUT // 16)
    ts.add_picture('hanger_empty', hg, attrs=['###'], base='boards')

    # faces: a bookcase (scriptorium), a kitchen hearth, an ossuary wall of skulls
    def coping(c):
        for x in range(16):
            c.set(x, 0, LIME[5]); c.set(x, 1, LIME[4]); c.set(x, 2, LIME[1]); c.set(x, 3, S_OUT)

    def shelf_face(seed):
        c = Canvas(16, 32)
        ashlar(c, 0, 4, 16, 4, seed)
        coping(c)
        rr = random.Random(seed)
        c.rect(0, 8, 16, 24, WOOD[1])
        for y0 in (9, 17, 25):
            x = 1
            while x < 15:
                bw = rr.choice((1, 2, 2))
                h = rr.choice((5, 6, 6, 7))
                col = rr.choice((RED[0], RED[1], KELP[0], KELP[1], CLOTH[0], WOOD[3], GOLD4))
                c.rect(x, y0 + 7 - h, bw, h, col)
                if rr.random() < 0.3:
                    c.set(x, y0 + 8 - h, GOLD4)
                x += bw + (1 if rr.random() < 0.2 else 0)
            c.hline(0, y0 + 7, 16, WOOD[3]); c.hline(0, y0 + 8 - 1, 16, WOOD[4])
        c.vline(0, 8, 24, WOOD[0]); c.vline(15, 8, 24, WOOD[0])
        c.hline(0, 31, 16, D_OUT)
        return c
    for i in range(2):
        fc = shelf_face(51 + i)
        face_pair('shelf' + ('' if i == 0 else 'b'), fc)

    def hearth_face():
        c = face_col(0, 0, 57)
        for y in range(8, 32):
            for x in range(2, 14):
                c.set(x, y, LIME[4] if x < 4 else LIME[2] if x > 11 else MASS[0])
        c.rect(1, 7, 14, 3, LIME[5]); c.hline(1, 9, 14, LIME[1])            # the mantel
        cv = Canvas(16, 32)
        cv.blit(c, 0, 0)
        for (x, y) in ((6, 26), (8, 24), (10, 26), (7, 27), (9, 27), (5, 28), (11, 28), (8, 28)):
            cv.set(x, y, FLAME[(x + y) % 3]); cv.set(x, y + 1, FLAME[(x + y + 1) % 3])
        cv.hline(4, 30, 8, B_OUT)
        for y in range(24, 32):                       # the fire's blocks take the bronze palette
            for x in range(16):
                v = cv.px[y][x]
                if v == MASS[0]:
                    cv.px[y][x] = B_OUT
        return _one_pal_per_block(cv, prefer=5)
    face_pair('hearth', hearth_face())

    def skull_face(seed):
        c = face_col(0, 0, seed)
        for y0 in (6, 14, 22):
            c.rect(1, y0, 14, 7, MASS[0])
            for x in (4, 11):
                c.ellipse(x, y0 + 4, 2.6, 2.3, BONE[0]); c.set(x - 1, y0 + 4, S_OUT); c.set(x + 1, y0 + 4, S_OUT)
                c.hline(x - 1, y0 + 6, 3, BONE[1])
            c.hline(1, y0 + 7, 14, LIME[4])
        return c
    face_pair('skullwall', skull_face(61))

    # props
    def table(cv, l, r_):
        x0, x1 = (2 if l else 0), (14 if r_ else 16)
        cv.rect(x0, 4, x1 - x0, 7, WOOD[3]); cv.hline(x0, 4, x1 - x0, WOOD[4]); cv.hline(x0, 10, x1 - x0, WOOD[1])
        for x in range(x0, x1, 5):
            cv.set(x + 2, 6, WOOD[2]); cv.set(x + 3, 7, WOOD[2])
        if l:
            cv.rect(3, 11, 2, 4, WOOD[1])
        if r_:
            cv.rect(11, 11, 2, 4, WOOD[1])
    prop('table_l', lambda cv: table(cv, 1, 0))
    prop('table', lambda cv: table(cv, 0, 0))
    prop('table_r', lambda cv: table(cv, 0, 1))

    def bowls(cv):                                   # a table end set with bowls, gone green
        table(cv, 0, 0)
        for x in (3, 9):
            cv.ellipse(x + 2, 6, 2.2, 1.4, LIME[3]); cv.set(x + 2, 6, WEED[0])
    prop('table_bowls', bowls)

    def desk(cv):                                    # a scriptorium desk: sloped top, inkhorn
        cv.rect(2, 8, 12, 6, WOOD[2]); cv.vline(2, 8, 6, WOOD[3]); cv.vline(13, 8, 6, WOOD[1])
        for y in range(3, 8):
            cv.hline(2, y, 12, WOOD[3] if y > 3 else WOOD[4])
        cv.rect(4, 4, 7, 3, CLOTH[2]); cv.hline(4, 6, 7, CLOTH[1])   # a page
        cv.rect(12, 2, 2, 2, IRON[0] if False else D_OUT); cv.set(13, 1, CLOTH[2])
    prop('desk', desk)

    def desk_tip(cv):                                # a desk knocked on its back by the sea: legs up
        cv.rect(2, 9, 12, 4, WOOD[2]); cv.hline(2, 9, 12, WOOD[4]); cv.hline(2, 12, 12, WOOD[1])
        for x in (3, 11):
            cv.rect(x, 3, 2, 6, WOOD[3]); cv.set(x, 3, WOOD[4])
        cv.line(5, 13, 9, 15, CLOTH[2])                # its page slid out
    prop('desk_tip', desk_tip)

    def stool(cv):
        cv.ellipse(7.5, 7, 4.5, 2.5, WOOD[3]); cv.hline(4, 6, 8, WOOD[4])
        for x in (4, 7, 10):
            cv.vline(x, 9, 4, WOOD[1])
    prop('stool', stool)

    def stool_tip(cv):                               # on its side, legs pointing east
        cv.ellipse(4, 8, 2, 4, WOOD[3]); cv.vline(3, 5, 6, WOOD[4])
        for y in (5, 8, 11):
            cv.hline(6, y, 6, WOOD[1])
    prop('stool_tip', stool_tip, shadow=False)

    def table_tip(cv):                               # a trestle table end, tipped: top on edge, legs out
        cv.rect(1, 10, 14, 3, WOOD[3]); cv.hline(1, 10, 14, WOOD[4]); cv.hline(1, 12, 14, WOOD[1])
        cv.line(3, 9, 6, 3, WOOD[2]); cv.line(12, 9, 9, 3, WOOD[2]); cv.hline(5, 4, 6, WOOD[1])
    prop('table_tip', table_tip)

    def books(cv):
        for (x, y, w, c_) in ((2, 11, 10, RED[0]), (3, 9, 9, KELP[1]), (2, 7, 11, CLOTH[0]), (4, 5, 7, RED[1])):
            cv.rect(x, y, w, 2, c_); cv.hline(x, y, w, CLOTH[2] if c_ != CLOTH[0] else CLOTH[1])
    prop('books', books)

    def pages(cv):                                   # loose pages, wet (walkable)
        for (x, y) in ((3, 4), (9, 8), (5, 11)):
            cv.rect(x, y, 4, 3, CLOTH[2]); cv.hline(x, y + 2, 4, CLOTH[1])
    prop('pages', pages, attr=0, shadow=False)

    def barrel(cv):
        cv.rect(3, 3, 10, 12, WOOD[2]); cv.vline(3, 3, 12, WOOD[3]); cv.vline(12, 3, 12, WOOD[1])
        for y in (5, 11):
            cv.hline(3, y, 10, D_OUT)
        cv.ellipse(7.5, 3, 4.5, 1.5, WOOD[4])
    prop('barrel', barrel)

    def cauldron(cv):
        K.lit_ellipse(cv, 8, 9, 6, 5, [IRON[0], IRON[1], STEEL], light=(-0.6, -0.8))
        cv.ellipse(8, 6, 5, 1.6, B_OUT); cv.hline(4, 14, 2, IRON[0]); cv.hline(10, 14, 2, IRON[0])
    prop('cauldron', cauldron, out=B_OUT)

    def block(cv):                                   # a fallen ashlar block, barnacled
        cv.rect(2, 4, 12, 10, LIME[3]); cv.rect(2, 4, 12, 3, LIME[5]); cv.vline(13, 4, 10, LIME[1])
        cv.hline(2, 13, 12, LIME[0])
        for (x, y) in ((4, 10), (8, 11), (11, 9)):
            cv.set(x, y, BARN[0]); cv.set(x + 1, y, BARN[1])
        cv.hline(3, 8, 9, WEED[0])
    prop('block', block, out=S_OUT)

    def kelp(cv):                                    # a mat of drying kelp (walkable)
        for k in range(5):
            x0 = 2 + k * 3
            for y in range(3, 14):
                cv.set(x0 + int(1.5 * math.sin(y * 0.6 + k)), y, KELP[(y + k) % 2])
    prop('kelp', kelp, attr=0, shadow=False)

    def net(cv):                                     # a heap of old net (walkable)
        for y in range(5, 14):
            for x in range(2, 14):
                if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                    if ((x - 8) / 6) ** 2 + ((y - 9.5) / 4.5) ** 2 < 1:
                        cv.set(x, y, ROPE)
        cv.set(5, 8, CLOTH[2]); cv.set(10, 11, CLOTH[2])
    prop('net', net, attr=0, shadow=False)

    # a puddle of sea water left in a hollow of the flags (palette 3, shimmer cycles)
    pud = wflag.copy()
    rr = random.Random(77)
    for y in range(16):
        for x in range(16):
            d = ((x - 8) / 6.5) ** 2 + ((y - 9) / 4.5) ** 2 + 0.15 * math.sin(x * 1.3 + y)
            if d < 1:
                pud.set(x, y, WAT[2] if d > 0.7 else WAT[1])
    for (x, y) in ((5, 8), (9, 10), (11, 7)):
        pud.set(x, y, SHIM[(x + y) % 3]); pud.set(x + 1, y, SHIM[(x + y + 1) % 3])
    ts.add('puddle', pud, attr=0)
    ts.canon['puddle'] = 'flag'

    # a beached Tidewife skiff (3x2) and a fallen column (3x1)
    sk = Canvas(48, 32)
    for y in range(6, 28):
        t = abs(y - 17) / 11
        x0, x1 = 4 + int(10 * t * t), 44 - int(4 * t * t)
        for x in range(x0, x1):
            sk.set(x, y, WOOD[3] if y < 12 else WOOD[2] if y < 22 else WOOD[1])
        if y % 4 == 0:
            sk.hline(x0, y, x1 - x0, WOOD[0])
    for y in range(10, 25):                           # inside: dark, a thwart, a coil of rope
        t = abs(y - 17) / 8
        sk.hline(8 + int(8 * t * t), y, 30 - int(10 * t * t), WOOD[0])
    sk.rect(22, 9, 3, 17, WOOD[4]); sk.ellipse(32, 17, 3, 2.5, ROPE, fill=False)
    sk.line(36, 10, 46, 3, WOOD[2])                   # the oar
    sk.outline(D_OUT)
    K.drop_shadow(sk, None, D_OUT)
    ts.add_picture('skiff', sk, attrs=['###', '###'], base='flag')
    co = Canvas(48, 16)
    co.rect(2, 3, 40, 9, LIME[3]); co.hline(2, 3, 40, LIME[5]); co.hline(2, 4, 40, LIME[4])
    co.hline(2, 11, 40, LIME[1])
    for x in range(6, 42, 5):
        co.vline(x, 5, 6, LIME[2])
    co.ellipse(43, 7.5, 3, 5, LIME[4]); co.ellipse(43, 7.5, 1.5, 3, LIME[2])
    co.rect(0, 2, 4, 11, LIME[2])
    co.hline(10, 9, 14, WEED[0]); co.set(30, 10, BARN[0]); co.set(31, 10, BARN[1])
    co.outline(S_OUT)
    K.drop_shadow(co, None, S_OUT)
    ts.add_picture('column', co, attrs=['###'], base='flag')

    if outdir:
        ts.build(outdir)
    return ts


def _top(mass, cv, cx):
    t = mass.copy()
    t.blit(cv.sub(cx * 16, 0, 16, 16), 0, 0)
    return t


def _one_pal_per_block(cv, prefer):
    """Where an 8x8 block mixes palettes, recolour it into the palette that
    covers most of its pixels (ties go to `prefer`), nearest colour."""
    for by in range(0, cv.h, 8):
        for bx in range(0, cv.w, 8):
            counts = {}
            for y in range(by, by + 8):
                for x in range(bx, bx + 8):
                    v = cv.px[y][x]
                    if v:
                        counts[v // 16] = counts.get(v // 16, 0) + 1
            if len(counts) < 2:
                continue
            best = max(counts, key=lambda p: (counts[p], p == prefer))
            pal_fix_block(cv, bx, by, best)
    return cv


def pal_fix_block(cv, bx, by, pal):
    targets = [P(pal, s) for s in range(1, 16) if PALS[pal - 1][s] != (0, 0, 0)]
    for y in range(by, by + 8):
        for x in range(bx, bx + 8):
            v = cv.px[y][x]
            if v and v // 16 != pal:
                rgb = _rgb(v)
                cv.px[y][x] = min(targets, key=lambda t: sum((a - c) ** 2 for a, c in zip(_rgb(t), rgb)))


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    t = build_abbey(os.path.join(root, 'build', 'gfx'))
    t.preview(os.path.join(root, 'build', 'ts_abbey.png'), scale=3)
    print('tiles', len(t.chr) // 32)
