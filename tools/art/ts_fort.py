"""Fort tileset: Fort Corvane, the Admiralty's fortress on the Shoals.

Key light: hard grey daylight from the upper left outside; torchlight inside.
The fort is dark granite at the foot and red brick above, iron everywhere
it can be bolted on, tarred timber, and the Admiralty's navy and gold on
every flag. It was built to face the sea; now it faces mud, and the guns
on its bastions point at nothing.

Ground is the yard's cobbles ('cobble', variants, 'cobble_sh'), dark
flagstones for the cells and the keep ('flags', 'flags_sh'), barracks
planks ('planks', 'planks_sh') and a navy carpet in the keep ('rug').
The walls are the fort mass ('rampart', upper terrain) with two-cell faces
('rampart_face2'/'rampart_face'): granite plinth, brick courses, an iron
band. Face features ('<name>2' above '<name>'): slit, window, fdoor (DOOR),
gatehouse gate_0/gate_1 (DOOR), cell (an iron cell door, solid; 'cell_open'
is the open one, DOOR), banner, board (orders), rack (muskets), map (a sea
chart), fdoor_iron (a locked iron door, solid).

Palettes
  1 ground  cobbles, flagstones, mortar, contact shade, puddles
  2 wall    granite and brick, mortar, a moss line
  3 iron    bars, cannons, cell doors, chains, shot, steel
  4 wood    planks, crates, bunks, tables, doors, gun carriages
  5 fire    torch and brazier flames (cycled), brass, lantern glass, powder
  6 cloth   Admiralty navy and gold, red coats, blankets, sailcloth, paper
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
from tileset import Tileset, SOLID, DOOR, COUNTER  # noqa: E402
import artkit as K  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


PALS = [
    # 1 ground
    H('#0e0e12', '#2a2a30', '#46444a', '#5e5b5e', '#787476', '#948e8c', '#b0a8a2', '#3a3640',
      '#52505a', '#6a6872', '#2a3a44', '#46606a', '#36343a', '#4a5634', '#c4bcb2'),
    # 2 wall
    H('#0c0a0c', '#1e1c22', '#302e36', '#46444e', '#5e5c66', '#7a7882', '#98969e', '#4a1e1a',
      '#6e2c24', '#90402e', '#b25a3e', '#cc7a56', '#8a8076', '#3a4a2a', '#5a6a3a'),
    # 3 iron
    H('#08080a', '#1c1e24', '#30343c', '#4a4e58', '#686e7a', '#8e94a0', '#b8bec8', '#e4e8ee',
      '#5a3a24', '#8a5a34', '#3a2a20', '#2a3a44', '#46606a', '#6a8890', '#a8c4c8'),
    # 4 wood
    H('#120a06', '#2e1c10', '#4a2e18', '#6a4424', '#8c5c32', '#ae7a46', '#cc9a62', '#7a7060',
      '#a89c84', '#d0c4a8', '#5a2a1c', '#8a4a2a', '#3a3a2a', '#5a5a3a', '#e8dcc0'),
    # 5 fire
    H('#100804', '#4a2c10', '#7a5020', '#b08030', '#e0b850', '#f89838', '#f8d070', '#fff4c0',
      '#1a1a1e', '#3a3a40', '#c03020', '#80d0e0', '#4a6a70', '#e86a20', '#f0f0e0'),
    # 6 cloth
    H('#0a0a12', '#141c3a', '#1e2c5a', '#2c4080', '#4060a8', '#c09838', '#e8c860', '#6a1a1a',
      '#a02a24', '#d04a3a', '#8a8070', '#c8bea8', '#ece4d0', '#3a3a44', '#6a6a74'),
]

# ground (1)
F_OUT, MORTAR = P(1, 1), P(1, 2)
COB = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]
FLAG = [P(1, 8), P(1, 9), P(1, 10)]
PUD = [P(1, 11), P(1, 12)]
F_SH, MOSS, PALE = P(1, 13), P(1, 14), P(1, 15)
# wall (2)
W_OUT = P(2, 1)
GRAN = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6), P(2, 7)]
BRICK = [P(2, 8), P(2, 9), P(2, 10), P(2, 11), P(2, 12)]
WMORT = P(2, 13)
WMOSS = [P(2, 14), P(2, 15)]
# iron (3)
I_OUT = P(3, 1)
IRON = [P(3, 2), P(3, 3), P(3, 4), P(3, 5), P(3, 6), P(3, 7)]
STEEL = P(3, 8)
RUST = [P(3, 9), P(3, 10)]
ISTONE = P(3, 11)
IWATER = [P(3, 12), P(3, 13), P(3, 14), P(3, 15)]
# wood (4)
D_OUT = P(4, 1)
WOOD = [P(4, 2), P(4, 3), P(4, 4), P(4, 5), P(4, 6), P(4, 7)]
CANVAS = [P(4, 8), P(4, 9), P(4, 10)]
TAR = [P(4, 11), P(4, 12)]
OLIVE = [P(4, 13), P(4, 14)]
LINEN = P(4, 15)
# fire (5)
X_OUT = P(5, 1)
BRASS = [P(5, 2), P(5, 3), P(5, 4), P(5, 5)]
FLAME = [P(5, 6), P(5, 7), P(5, 8)]                     # cycled
POWDER = [P(5, 9), P(5, 10)]
SEAL = P(5, 11)
GLASS = [P(5, 12), P(5, 13)]
EMBER, CREAM = P(5, 14), P(5, 15)
# cloth (6)
C_OUT = P(6, 1)
NAVY = [P(6, 2), P(6, 3), P(6, 4), P(6, 5)]
GOLD = [P(6, 6), P(6, 7)]
RED = [P(6, 8), P(6, 9), P(6, 10)]
SAIL = [P(6, 11), P(6, 12), P(6, 13)]
GREY = [P(6, 14), P(6, 15)]


def _rgb(i):
    return PALS[i // 16 - 1][i % 16]


def pal_fix_block(cv, bx, by, pal):
    targets = [P(pal, s) for s in range(1, 16) if PALS[pal - 1][s] != (0, 0, 0)]
    for y in range(by, min(cv.h, by + 8)):
        for x in range(bx, min(cv.w, bx + 8)):
            v = cv.px[y][x]
            if v and v // 16 != pal:
                rgb = _rgb(v)
                cv.px[y][x] = min(targets, key=lambda t: sum((a - c) ** 2 for a, c in zip(_rgb(t), rgb)))


def one_pal(cv, prefer):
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


def force_pal(cv, pal):
    for by in range(0, cv.h, 8):
        for bx in range(0, cv.w, 8):
            if any(cv.px[y][x] and cv.px[y][x] // 16 == pal for y in range(by, by + 8) for x in range(bx, bx + 8)):
                pal_fix_block(cv, bx, by, pal)
    return cv


# ---------------------------------------------------------------------------
def cobble_tex(seed, worn=0.0, wet=0.0):
    """Rounded cobbles, each lit on its upper left, set in dark mortar."""
    r = random.Random(seed)
    c = Canvas(16, 16, MORTAR)
    pts = []
    for row in range(4):
        off = 0 if row % 2 else 2
        for col in range(4):
            pts.append((col * 4 + off + r.uniform(-0.6, 0.6), row * 4 + 2 + r.uniform(-0.5, 0.5)))
    for (cx, cy) in pts:
        tone = r.choice((1, 2, 2, 3))
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy > 4.2:
                    continue
                k = tone + (1 if dx + dy < -1 else 0) - (1 if dx + dy > 1 else 0)
                c.set(int(cx + dx) % 16, int(cy + dy) % 16, COB[max(0, min(4, k))])
    for _ in range(int(3 * worn)):
        x, y = r.randrange(16), r.randrange(16)
        c.set(x, y, MOSS)
    if wet:
        cx, cy = r.randrange(4, 12), r.randrange(4, 12)
        for y in range(16):
            for x in range(16):
                if ((x - cx) / 4) ** 2 + ((y - cy) / 2.5) ** 2 < 1:
                    c.set(x, y, PUD[1] if (x < cx and y < cy) else PUD[0])
    return c


def flags_tex(seed):
    """Dark square flagstones (8 px), each with a lit top edge."""
    r = random.Random(seed)
    c = Canvas(16, 16)
    for qy in range(2):
        for qx in range(2):
            tone = r.choice((0, 1, 1, 2))
            for y in range(8):
                for x in range(8):
                    k = tone + (1 if y == 1 and 0 < x < 7 else 0) - (1 if y == 7 or x == 7 else 0)
                    c.set(qx * 8 + x, qy * 8 + y, FLAG[max(0, min(2, k))] if k >= 0 else F_OUT)
            c.set(qx * 8 + r.randrange(1, 6), qy * 8 + r.randrange(2, 6), COB[0])
    return c


def wall_tex(cv, x0, y0, w, h, seed):
    """Red brick courses (3 px) with mortar lines, the odd darker brick."""
    r = random.Random(seed)
    for row in range((h + 2) // 3):
        y = y0 + row * 3
        off = 0 if row % 2 else 3
        for x in range(x0, x0 + w):
            for yy in range(y, min(y + 3, y0 + h)):
                if yy == y:
                    cv.set(x, yy, WMORT if (x + off) % 6 else BRICK[0])
                else:
                    tone = 2 + (1 if yy == y + 1 else 0) - (1 if (x + off + seed * 3) % 11 == 0 else 0)
                    cv.set(x, yy, BRICK[max(0, min(4, tone))])
            if (x + off) % 6 == 0:
                for yy in range(y, min(y + 3, y0 + h)):
                    cv.set(x, yy, WMORT if yy > y else BRICK[0])


def granite(cv, x0, y0, w, h, seed):
    """Big dark granite blocks (6 px courses) for the plinth."""
    r = random.Random(seed)
    for row in range((h + 5) // 6):
        y = y0 + row * 6
        bx = x0 - r.randrange(0, 8)
        while bx < x0 + w:
            bw = r.choice((8, 10, 12))
            tone = r.choice((1, 2, 2, 3))
            for yy in range(y, min(y + 6, y0 + h)):
                for xx in range(max(bx, x0), min(bx + bw, x0 + w)):
                    k = tone + (1 if yy == y + 1 else 0) - (1 if yy == y + 5 else 0)
                    cv.set(xx, yy, GRAN[max(0, min(5, k))])
            if x0 <= bx < x0 + w:
                cv.vline(bx, y, min(6, y0 + h - y), GRAN[0])
            bx += bw
        if y < y0 + h:
            cv.hline(x0, y, w, GRAN[0])


def _sides(c, le, re_):
    for side, on in (('l', le), ('r', re_)):
        if not on:
            continue
        for y in range(c.h):
            for i in range(2):
                c.px[y][i if side == 'l' else 15 - i] = 0
            c.set(2 if side == 'l' else 13, y, W_OUT)
            c.set(3 if side == 'l' else 12, y, GRAN[4] if side == 'l' else GRAN[1])


def face_col(le, re_, seed):
    """Two-cell wall face: a granite coping, brick, a granite plinth, moss at the foot."""
    r = random.Random(seed)
    c = Canvas(16, 32)
    for x in range(16):
        c.set(x, 0, GRAN[5]); c.set(x, 1, GRAN[4]); c.set(x, 2, GRAN[2]); c.set(x, 3, W_OUT)
    wall_tex(c, 0, 4, 16, 15, seed)
    granite(c, 0, 19, 16, 12, seed + 1)
    for x in range(16):
        c.set(x, 31, W_OUT)
        if r.random() < 0.35:
            c.set(x, 30, WMOSS[r.randrange(2)])
    _sides(c, le, re_)
    return c


def slit_face(seed):
    c = face_col(0, 0, seed)
    for y in range(7, 19):
        c.set(7, y, W_OUT); c.set(8, y, W_OUT)
    c.hline(5, 6, 6, GRAN[4]); c.hline(5, 19, 6, GRAN[1])
    for y in range(9, 17):
        c.set(6, y, BRICK[0]); c.set(9, y, BRICK[4])
    return c


def window_face(seed, lit=False):
    """A barred window, dark or torchlit from inside."""
    c = face_col(0, 0, seed)
    c.rect(3, 6, 10, 14, GRAN[4]); c.rect(4, 7, 8, 12, I_OUT)
    for y in range(8, 18):
        for x in range(5, 11):
            c.set(x, y, (FLAME[0] if (x + y) % 3 else FLAME[1]) if lit else IRON[0])
    for x in (6, 8, 10):
        c.vline(x, 7, 12, IRON[3]); c.vline(x + 1, 7, 12, IRON[1]) if x < 10 else None
    c.hline(4, 12, 8, IRON[2])
    if lit:
        c = force_pal(c, 5)
    return one_pal(c, 3)


def door_face(seed, iron=False):
    """A tarred plank door with iron straps (or a solid iron door)."""
    c = face_col(0, 0, seed)
    c.rect(3, 9, 10, 22, GRAN[4]); c.rect(4, 10, 8, 21, W_OUT)
    for y in range(11, 31):
        for x in range(5, 11):
            if iron:
                c.set(x, y, IRON[2] if x < 8 else IRON[1])
            else:
                c.set(x, y, WOOD[2] if (x % 2) else WOOD[1])
    for y in (14, 24):
        c.hline(5, y, 6, IRON[0] if not iron else IRON[4])
    for (x, y) in ((6, 14), (9, 14), (6, 24), (9, 24)):
        c.set(x, y, IRON[4])
    c.set(10, 20, IRON[5] if not iron else IRON[0])
    if iron:
        c.rect(7, 18, 2, 3, I_OUT)
    return one_pal(c, 4 if not iron else 3)


def cell_face(seed, open_=False):
    """A cell door of iron bars in a granite frame; the cell beyond is dark."""
    c = Canvas(16, 32)
    granite(c, 0, 0, 16, 32, seed)
    for x in range(16):
        c.set(x, 0, GRAN[5]); c.set(x, 1, GRAN[3]); c.set(x, 2, W_OUT)
    c.rect(2, 4, 12, 28, W_OUT)
    for y in range(5, 32):
        for x in range(3, 13):
            c.set(x, y, GRAN[0] if y > 20 or (x + y) % 5 else GRAN[1])
    if not open_:
        for x in range(3, 13, 3):
            c.vline(x, 4, 28, IRON[3]); c.vline(x + 1, 4, 28, IRON[1])
        for y in (8, 20):
            c.hline(2, y, 12, IRON[4]); c.hline(2, y + 1, 12, IRON[1])
        c.rect(11, 13, 2, 4, IRON[5])
    else:
        for x in (2, 3):                               # the door swung back against the frame
            c.vline(x, 4, 28, IRON[3])
        c.hline(2, 8, 3, IRON[4]); c.hline(2, 20, 3, IRON[4])
    return one_pal(c, 3)


def banner_face(seed):
    """The Admiralty colour: navy, a gold fouled anchor."""
    c = face_col(0, 0, seed)
    c.hline(2, 5, 12, BRASS[2])
    for y in range(6, 27):
        for x in range(4, 12):
            if y < 23 or abs(x - 7.5) > (y - 23) * 1.2:
                c.set(x, y, NAVY[2] if x < 6 else NAVY[1])
    c.vline(7, 9, 9, GOLD[1]); c.vline(8, 9, 9, GOLD[0])
    c.hline(5, 10, 6, GOLD[1])
    c.line(5, 16, 7, 18, GOLD[0]); c.line(10, 16, 8, 18, GOLD[0])
    c.set(6, 8, GOLD[1]); c.set(9, 8, GOLD[1]); c.set(7, 7, GOLD[1]); c.set(8, 7, GOLD[1])
    c.line(6, 12, 10, 15, GOLD[0])                    # the fouling rope
    c = force_pal(c, 6)
    return one_pal(c, 6)


def board_face(seed):
    """An orders board: pinned papers, one with a red seal."""
    c = face_col(0, 0, seed)
    c.rect(2, 7, 12, 13, WOOD[2]); c.hline(2, 7, 12, WOOD[4]); c.hline(2, 19, 12, WOOD[0])
    c.rect(3, 8, 4, 6, LINEN); c.rect(8, 9, 4, 5, CANVAS[2]); c.rect(5, 14, 5, 5, CANVAS[1])
    c.hline(4, 10, 2, D_OUT); c.hline(9, 11, 2, D_OUT); c.hline(6, 16, 3, D_OUT)
    c.set(10, 12, TAR[1]); c.set(4, 12, TAR[1])
    return one_pal(c, 4)


def rack_face(seed):
    """A rack of muskets against the wall."""
    c = face_col(0, 0, seed)
    c.rect(1, 8, 14, 2, WOOD[3]); c.rect(1, 24, 14, 2, WOOD[2])
    for x in (3, 6, 9, 12):
        c.vline(x, 5, 20, WOOD[1]); c.vline(x + 1, 5, 20, IRON[3])
        c.rect(x, 22, 2, 4, WOOD[3])
    c = one_pal(c, 4)
    return c


def chart_face(seed):
    """A sea chart pinned to the wall, routes in red to five towers."""
    c = face_col(0, 0, seed)
    c.rect(2, 6, 12, 16, CANVAS[1]); c.rect(3, 7, 10, 14, CANVAS[2])
    for (x, y) in ((5, 9), (10, 10), (4, 16), (11, 17), (8, 13)):
        c.set(x, y, TAR[1])
    c.line(5, 9, 8, 13, TAR[0]); c.line(10, 10, 8, 13, TAR[0]); c.line(4, 16, 8, 13, TAR[0])
    c.line(11, 17, 8, 13, TAR[0])
    return one_pal(c, 4)


# ---------------------------------------------------------------------------
def build_fort(outdir=None):
    ts = Tileset('fort')
    for i, pal in enumerate(PALS, 1):
        ts.palette(i, pal)
    ts.cycle(5, 6, 3, 7)          # flames

    cob = cobble_tex(1)
    ts.add('void', Canvas(16, 16, F_OUT), attr=SOLID)
    ts.add('cobble', cob)
    ts.add('cobble2', cobble_tex(5))
    ts.add('cobble3', cobble_tex(9, worn=1.0))
    ts.add('cobble_wet', cobble_tex(13, wet=1.0))

    def shaded(base, keep, shade=F_SH):
        sh = base.copy()
        for y in range(7):
            for x in range(16):
                if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                    sh.px[y][x] = F_OUT if sh.px[y][x] in keep else shade
        return sh
    ts.add('cobble_sh', shaded(cob, (MORTAR,)))
    fl = flags_tex(2)
    ts.add('flags', fl)
    ts.add('flags2', flags_tex(6))
    ts.add('flags_sh', shaded(fl, (F_OUT,)))
    ts.canon = {'cobble2': 'cobble', 'cobble3': 'cobble', 'cobble_wet': 'cobble', 'cobble_sh': 'cobble',
                'flags2': 'flags', 'flags_sh': 'flags'}
    ts.shadows = {'cobble': 'cobble_sh', 'cobble2': 'cobble_sh', 'cobble3': 'cobble_sh', 'cobble_wet': 'cobble_sh',
                  'flags': 'flags_sh', 'flags2': 'flags_sh'}

    # barracks planks (palette 4)
    def planks_tex(seed):
        c = Canvas(16, 16)
        rr = random.Random(seed)
        for row in range(4):
            y0 = row * 4
            tone = rr.choice((1, 2, 2, 3))
            for y in range(y0, y0 + 4):
                for x in range(16):
                    c.set(x, y, WOOD[tone + (1 if y == y0 + 1 else 0) - (1 if y == y0 + 3 else 0)])
            j = rr.randrange(16)
            c.vline(j, y0, 4, WOOD[0])
            c.set((j + 5) % 16, y0 + 2, D_OUT)
        return c
    pl = planks_tex(3)
    ts.add('planks', pl)
    ts.add('planks2', planks_tex(7))
    psh = pl.copy()
    for y in range(7):
        for x in range(16):
            if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                psh.px[y][x] = WOOD[0] if psh.px[y][x] != D_OUT else D_OUT
    ts.add('planks_sh', psh)
    ts.canon.update({'planks2': 'planks', 'planks_sh': 'planks'})
    ts.shadows.update({'planks': 'planks_sh', 'planks2': 'planks_sh'})
    # the keep's navy carpet (palette 6) with a gold border, soft onto the flags
    rug = Canvas(16, 16, NAVY[1])
    for y in range(16):
        for x in range(16):
            if (x + y) % 6 == 0:
                rug.set(x, y, NAVY[2])
    rug.set(4, 4, GOLD[0]); rug.set(12, 12, GOLD[0])
    rug_out = fl.copy()
    rug_map = {FLAG[0]: GREY[0], FLAG[1]: GREY[0], FLAG[2]: GREY[1], F_OUT: C_OUT, COB[0]: GREY[0]}
    for y in range(16):
        for x in range(16):
            rug_out.px[y][x] = rug_map.get(rug_out.px[y][x], GREY[0])
    ts.add_terrain('rug', K.soft_quadrants(rug, rug_out, depth=2, radius=2, soft=0.0, edge=GOLD[1], edge2=GOLD[0],
                                           seed=13), base='flags')
    # the ditch: the moat, dry now, black mud and a trickle (solid)
    mud = K.tex(16, 16, [ISTONE, ISTONE, IRON[0], IWATER[0]], scale=4, seed=11, contrast=0.9)
    mud.ellipse(10, 6, 3, 1.2, IWATER[1]); mud.set(9, 6, IWATER[2])
    lip = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            lip.set(x, y, IRON[3] if (x // 4 + y // 4) % 2 else IRON[2])
    ts.add_terrain('ditch', K.soft_quadrants(mud, lip, depth=4, radius=3, soft=0.0, edge=IRON[4], edge2=I_OUT,
                                             seed=12), attr=SOLID, base='cobble')

    # the fort mass and its faces
    mass = K.tex(16, 16, [GRAN[0], GRAN[0], GRAN[1], GRAN[2]], scale=4, seed=2, contrast=0.6)
    for x in range(0, 16, 8):                        # a walkway of planks on the rampart top
        pass
    ts.add_terrain('rampart', K.soft_quadrants(mass, Canvas(16, 16), depth=2, radius=2, soft=0.5, edge=W_OUT,
                                               edge2=GRAN[3], seed=6),
                   attr=SOLID, upper=True, pri=False, base='cobble')

    def face_pair(nm, fc, attr1=SOLID, ground=cob, base='cobble'):
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add(nm + '2', top, attr=SOLID)
        ts.add(nm, ground, upper=fc.sub(0, 16, 16, 16), attr=attr1, upper_pri=False, base=base)

    for sfx, le, re_ in (('', 0, 0), ('_l', 1, 0), ('_r', 0, 1), ('_lr', 1, 1)):
        fc = face_col(le, re_, 3)
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add('rampart_face2' + sfx, top, attr=SOLID)
        ts.add('rampart_face' + sfx, cob, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='cobble')
    face_pair('slit', slit_face(11))
    face_pair('fwindow', window_face(12))
    face_pair('fwindow_lit', window_face(13, lit=True))
    face_pair('fdoor', door_face(14), attr1=DOOR)
    face_pair('fdoor_iron', door_face(15, iron=True))
    face_pair('fbanner', banner_face(16))
    face_pair('board', board_face(17))
    face_pair('musket', rack_face(18))
    face_pair('seachart', chart_face(19))
    for nm, fc, attr in (('cell', cell_face(21), SOLID), ('cell_open', cell_face(22, open_=True), DOOR)):
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add(nm + '2', top, attr=SOLID)
        ts.add(nm, fl, upper=fc.sub(0, 16, 16, 16), attr=attr, upper_pri=False, base='flags')
    # the gatehouse (2 cells wide): a portcullis half raised over a dark passage
    gt = Canvas(32, 32)
    gt.blit(face_col(0, 0, 30), 0, 0); gt.blit(face_col(0, 0, 31), 16, 0)
    for y in range(5, 32):
        for x in range(4, 28):
            if y >= 13 and abs(x - 15.5) <= 11.5 or ((x - 15.5) / 11.5) ** 2 + ((y - 13) / 8) ** 2 < 1:
                gt.set(x, y, GRAN[4] if x < 9 else GRAN[2])
            if y >= 14 and abs(x - 15.5) <= 9.5 or ((x - 15.5) / 9.5) ** 2 + ((y - 14) / 6.5) ** 2 < 1:
                gt.set(x, y, W_OUT if y > 20 else GRAN[0])
    for x in range(7, 25, 3):                        # the portcullis teeth, raised
        gt.vline(x, 8, 12, IRON[3]); gt.set(x, 20, IRON[5])
    for y in (10, 15):
        gt.hline(7, y, 18, IRON[2])
    gt = one_pal(gt, 2)
    for cx in range(2):
        top = mass.copy()
        top.blit(gt.sub(cx * 16, 0, 16, 16), 0, 0)
        ts.add(f'fgate2_{cx}', top, attr=SOLID)
        ts.add(f'fgate_{cx}', cob, upper=gt.sub(cx * 16, 16, 16, 16), attr=DOOR, upper_pri=False, base='cobble')
    # battlements seen from above: a merlon row along a rampart top
    bt = mass.copy()
    for x in range(16):
        bt.set(x, 12, GRAN[4]); bt.set(x, 13, GRAN[3]); bt.set(x, 14, GRAN[1]); bt.set(x, 15, W_OUT)
    for x0 in (1, 9):
        bt.rect(x0, 5, 6, 7, GRAN[3]); bt.hline(x0, 5, 6, GRAN[5]); bt.vline(x0 + 5, 5, 7, GRAN[1])
    ts.add('merlons', bt, attr=SOLID)
    walk = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            walk.set(x, y, GRAN[2 + ((x // 8 + y // 8) % 2)] if (x % 8 and y % 8) else GRAN[1])
    ts.add('walk', walk)                            # rampart walkway (walkable stone)

    # stairs
    def stair(down, cols=COB):
        c = Canvas(16, 16)
        for k in range(4):
            y = k * 4
            tone = (3 - k) if down else (k + 1)
            tone = max(0, min(4, tone))
            c.rect(0, y, 16, 4, cols[tone])
            c.hline(0, y, 16, cols[min(4, tone + 1)])
            c.hline(0, y + 3, 16, F_OUT)
        if down:
            for y in range(8, 16):
                for x in range(16):
                    if K.bayer(x, y) < (y - 8) / 8:
                        c.set(x, y, F_OUT)
        c.vline(0, 0, 16, F_OUT); c.vline(15, 0, 16, F_OUT)
        return c
    ts.add('fstairs_dn', stair(True), attr=DOOR)
    ts.add('fstairs_up', stair(False), attr=DOOR)

    # ---- props ----
    def prop(nm, draw, attr=SOLID, out=D_OUT, shadow=True, base='cobble', prefer=None):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(out)
        if shadow:
            K.drop_shadow(cv, None, out)
        one_pal(cv, prefer or out // 16)
        ground = {'cobble': cob, 'flags': fl, 'planks': pl}[base]
        ts.add(nm, ground, upper=cv, attr=attr, upper_pri=False, base=base)

    def cannon(cv):                                  # a gun on a carriage, pointing south
        cv.rect(3, 9, 10, 5, WOOD[3]); cv.hline(3, 9, 10, WOOD[5])
        cv.ellipse(4, 14, 1.6, 1.6, WOOD[1]); cv.ellipse(12, 14, 1.6, 1.6, WOOD[1])
        cv.rect(6, 2, 4, 11, IRON[2]); cv.vline(6, 2, 11, IRON[4]); cv.vline(9, 2, 11, IRON[1])
        cv.rect(5, 1, 6, 2, IRON[3]); cv.ellipse(8, 13, 2.2, 1.6, IRON[1])
    prop('cannon', cannon, out=I_OUT, prefer=3)

    def shot(cv):
        for (x, y) in ((5, 11), (9, 11), (7, 8), (11, 12), (3, 12)):
            K.lit_ellipse(cv, x, y, 2, 2, IRON[1:5])
    prop('shot', shot, out=I_OUT)

    def keg(cv):
        K.lit_ellipse(cv, 8, 9, 5, 6, WOOD[1:], light=(-0.7, -0.5))
        cv.hline(3, 6, 10, IRON[1]); cv.hline(3, 12, 10, IRON[1])
        cv.rect(6, 8, 4, 3, POWDER[1]); cv.set(7, 9, POWDER[0])
    prop('keg', keg, prefer=4)

    def crate(cv):
        cv.rect(2, 4, 12, 11, WOOD[2]); cv.rect(2, 4, 12, 3, WOOD[4]); cv.vline(13, 4, 11, WOOD[1])
        cv.line(3, 7, 12, 14, WOOD[1])
        cv.ellipse(8, 10, 2, 2, TAR[0], fill=False); cv.vline(8, 8, 4, TAR[0])     # the fouled anchor stamp
    prop('crate', crate)
    prop('crate_f', crate, base='flags')

    def bunk(cv):
        cv.rect(1, 1, 14, 14, WOOD[2]); cv.rect(2, 2, 12, 12, CANVAS[1]); cv.rect(2, 2, 12, 3, LINEN)
        cv.rect(2, 7, 12, 7, OLIVE[0]); cv.hline(2, 7, 12, OLIVE[1])
    prop('bunk', bunk, base='planks')

    def table(cv):
        cv.rect(0, 4, 16, 8, WOOD[3]); cv.hline(0, 4, 16, WOOD[5]); cv.vline(1, 12, 3, WOOD[1]); cv.vline(14, 12, 3, WOOD[1])
        cv.ellipse(5, 7, 2, 1.4, IRON[3]) if False else cv.rect(4, 6, 3, 2, CANVAS[2])
        cv.rect(10, 6, 2, 3, TAR[1])
    prop('table', table, base='planks', prefer=4)

    def bench(cv):
        cv.rect(1, 7, 14, 3, WOOD[3]); cv.hline(1, 7, 14, WOOD[5]); cv.vline(2, 10, 4, WOOD[1]); cv.vline(13, 10, 4, WOOD[1])
    prop('bench', bench, base='planks')
    prop('bench_c', bench)

    def desk(cv):
        cv.rect(0, 4, 16, 9, WOOD[3]); cv.hline(0, 4, 16, WOOD[5]); cv.rect(0, 13, 16, 2, WOOD[1])
        cv.rect(2, 5, 6, 4, LINEN); cv.hline(3, 6, 4, D_OUT); cv.rect(11, 5, 3, 3, TAR[0])
    prop('fdesk', desk, attr=SOLID | COUNTER, base='flags', prefer=4)

    def chest(cv):                                   # an officer's sea chest
        cv.rect(2, 6, 12, 8, WOOD[2]); cv.rect(2, 5, 12, 3, WOOD[4]); cv.hline(2, 9, 12, IRON[3])
        cv.rect(7, 8, 2, 3, BRASS[2]) if False else cv.rect(7, 8, 2, 3, IRON[4])
    prop('seachest', chest, base='flags', prefer=4)

    def torch(cv):                                   # a standing brazier
        cv.line(4, 14, 7, 9, IRON[1]); cv.line(12, 14, 9, 9, IRON[1])
        cv.ellipse(8, 9, 5, 2.2, IRON[2])
        for (x, y) in ((6, 6), (8, 4), (10, 6), (7, 7), (9, 7), (8, 6)):
            cv.set(x, y, FLAME[(x + y) % 3]); cv.set(x, y + 1, FLAME[(x + y + 1) % 3])
    prop('brazier', torch, out=I_OUT, prefer=5)
    prop('brazier_f', torch, out=I_OUT, base='flags', prefer=5)

    def bars(cv, door=False, open_=False):         # a row of cell bars seen from the corridor
        if open_:
            cv.vline(1, 0, 16, IRON[3]); cv.vline(2, 0, 16, IRON[1])
            cv.hline(0, 3, 4, IRON[4]); cv.hline(0, 12, 4, IRON[4])
            return
        for x in range(1, 16, 3):
            cv.vline(x, 0, 16, IRON[3]); cv.vline(x + 1, 0, 16, IRON[1])
        cv.hline(0, 3, 16, IRON[4]); cv.hline(0, 4, 16, IRON[1])
        cv.hline(0, 12, 16, IRON[4]); cv.hline(0, 13, 16, IRON[1])
        if door:
            cv.vline(0, 0, 16, IRON[5]); cv.vline(15, 0, 16, IRON[5])
            cv.rect(11, 7, 3, 3, IRON[5]); cv.set(12, 8, I_OUT)
    prop('bars', lambda cv: bars(cv), out=I_OUT, shadow=False, base='flags')
    prop('bars_door', lambda cv: bars(cv, door=True), out=I_OUT, shadow=False, base='flags')
    prop('bars_open', lambda cv: bars(cv, open_=True), attr=0, out=I_OUT, shadow=False, base='flags')

    def straw(cv):                                   # cell straw (walkable)
        for k in range(14):
            x, y = (k * 7) % 14 + 1, (k * 5) % 12 + 2
            cv.line(x, y, x + 2, y - 1, CANVAS[1] if k % 2 else CANVAS[2])
    prop('straw', straw, attr=0, shadow=False, base='flags')

    def bucket(cv):
        cv.rect(5, 7, 6, 7, WOOD[2]); cv.hline(5, 7, 6, WOOD[4]); cv.hline(5, 10, 6, IRON[2])
        cv.line(5, 7, 8, 3, IRON[3]); cv.line(8, 3, 10, 7, IRON[3])
    prop('bucket', bucket, base='flags')

    def chains(cv):                                  # shackles on the floor (walkable)
        for k in range(6):
            cv.ellipse(3 + k * 2, 9 + (k % 2), 1.2, 0.8, IRON[3], fill=False)
        cv.ellipse(13, 10, 2, 1.5, IRON[4], fill=False)
    prop('chains', chains, attr=0, out=I_OUT, shadow=False, base='flags')

    def sacks(cv):
        K.lit_ellipse(cv, 6, 10, 4.5, 4, CANVAS); K.lit_ellipse(cv, 11, 9, 4, 4.2, CANVAS)
        cv.set(6, 6, TAR[0]); cv.set(11, 5, TAR[0])
    prop('sacks', sacks)

    def flagpole_base(cv):
        cv.rect(5, 9, 6, 5, GRAN[3]) if False else cv.rect(5, 9, 6, 5, WOOD[2])
        cv.vline(7, 0, 10, WOOD[4]); cv.vline(8, 0, 10, WOOD[2])
    prop('pole', flagpole_base)

    def target(cv):                                  # a straw practice target
        cv.vline(7, 9, 6, WOOD[2]); cv.vline(8, 9, 6, WOOD[1])
        K.lit_ellipse(cv, 8, 6, 5, 5, CANVAS)
        cv.ellipse(8, 6, 3, 3, RED[0] if False else TAR[0], fill=False); cv.set(8, 6, TAR[1])
    prop('target', target, prefer=4)

    # ---- pictures ----
    # the signal mast (1x3): a tall mast with the fort's great lantern, capped with an Admiralty snuffer
    sm = Canvas(16, 48)
    sm.vline(7, 10, 36, WOOD[3]); sm.vline(8, 10, 36, WOOD[1]); sm.hline(3, 44, 10, WOOD[2])
    sm.hline(2, 14, 12, WOOD[2])
    sm.rect(4, 2, 8, 9, BRASS[2]); sm.rect(5, 4, 6, 6, GLASS[1])
    sm.rect(3, 0, 10, 4, IRON[2]) if False else sm.rect(4, 0, 8, 3, POWDER[0])
    sm.set(7, 1, SEAL); sm.set(8, 1, SEAL)
    sm.outline(X_OUT)
    K.drop_shadow(sm, None, X_OUT)
    sm = one_pal(sm, 5)
    ts.add_picture('mast', sm, attrs=['.', '.', '#'], pri=['1', '1', '0'], base='cobble')
    # a gunboat hauled up on rollers (3x2)
    gb = Canvas(48, 32)
    for y in range(4, 28):
        t = (y - 4) / 24
        hw = 20 * math.sin(min(1.0, t * 1.4 + 0.15) * math.pi * 0.55)
        for x in range(int(24 - hw), int(24 + hw) + 1):
            gb.set(x, y, WOOD[3] if x < 24 - hw * 0.4 else WOOD[2] if x < 24 + hw * 0.5 else WOOD[1])
    for y in range(8, 26, 4):
        for x in range(48):
            if gb.get(x, y) in WOOD:
                gb.set(x, y, WOOD[0])
    gb.rect(21, 8, 6, 10, IRON[2]); gb.vline(21, 8, 10, IRON[4])
    for x in (8, 24, 40):
        gb.rect(x - 3, 27, 6, 3, WOOD[4])
    gb.outline(D_OUT)
    K.drop_shadow(gb, None, D_OUT)
    gb = one_pal(gb, 4)
    ts.add_picture('gunboat', gb, attrs=['###', '###'], base='cobble')
    # a tent for the drilling marines (2x2)
    tn = Canvas(32, 32)
    for y in range(2, 30):
        hw = 3 + (y - 2) * 0.48
        for x in range(int(16 - hw), int(16 + hw) + 1):
            tn.set(x, y, SAIL[2] if x < 16 - hw * 0.3 else SAIL[1] if x < 16 + hw * 0.5 else SAIL[0])
    for y in range(18, 30):
        hw = (y - 18) * 0.35
        for x in range(int(16 - hw), int(16 + hw) + 1):
            tn.set(x, y, C_OUT)
    tn.vline(16, 0, 3, WOOD[3])
    tn.outline(C_OUT)
    K.drop_shadow(tn, None, C_OUT)
    tn = one_pal(tn, 6)
    ts.add_picture('ftent', tn, attrs=['##', '#D'], base='cobble')
    # Corvane's map table (2x2): the Lantern Sea with five towers marked, brass dividers
    mt = Canvas(32, 32)
    mt.rect(1, 6, 30, 20, WOOD[2]); mt.rect(2, 7, 28, 16, CANVAS[1]); mt.rect(3, 8, 26, 14, CANVAS[2])
    for (x, y) in ((7, 11), (24, 10), (9, 19), (22, 19), (16, 14)):
        mt.ellipse(x, y, 1.5, 1.5, TAR[1])
    mt.line(16, 14, 7, 11, TAR[0]); mt.line(16, 14, 24, 10, TAR[0]); mt.line(16, 14, 9, 19, TAR[0])
    mt.line(16, 14, 22, 19, TAR[0])
    mt.vline(3, 26, 4, WOOD[1]); mt.vline(28, 26, 4, WOOD[1])
    mt.outline(D_OUT)
    K.drop_shadow(mt, None, D_OUT)
    mt = one_pal(mt, 4)
    ts.add_picture('maptable', mt, attrs=['##', '##'], base='flags')

    if outdir:
        ts.build(outdir)
    return ts


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    t = build_fort()
    t.preview(os.path.join(root, 'build', 'ts_fort.png'), scale=3)
    print('tiles', len(t.chr) // 32)
