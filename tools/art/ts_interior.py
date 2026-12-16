"""Interior tileset: homes, inn, shop, chapel and the lighthouse rooms.

3/4 view rooms: a back wall three cells tall (wall-top lip + cornice, upper
face, lower face with skirting), side walls one cell thick seen from above,
and a front wall strip. The floor row under the back wall is shaded (contact
shadow). Furniture and clutter are overlays: they stand on whatever floor
surrounds them; wall decorations hang on whatever wall kit surrounds them.

Wall kits: wall (plaster + timber), wallp (dark panelling), wallw (whitewash,
blue trim), swall (stone; chapel and lighthouse; has diagonal corner pieces
for round rooms).

Palettes
  1 floor    planks, flagstones, rugs
  2 warm     plaster/panelling/whitewash walls, windows, wall tops
  3 stone    cool stone walls, stained glass, night panes
  4 furn     furniture woods, linen, cloth, brass
  5 light    fire (cycled), lamps, iron, copper, ceramics
  6 nature   plants, herbs, yarn, food, fish, rope
  7 lens     night sky and sea (stars cycled), lens glass (cycled), brass
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
from tileset import Tileset, terrain_quadrants, SOLID, COUNTER, DOOR  # noqa: E402
import artkit as K  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


FLOOR = H('#1a1014', '#3e2618', '#5e3c24', '#7c5232', '#9a6a40',
          '#3a3a48', '#545664', '#6e707c', '#8a8a94',
          '#5c1e2a', '#8a2e36', '#b0483e', '#d6ae5c', '#24181a', '#b88a56')
WARM = H('#1a1014', '#2e2228', '#4a3a3c', '#b4987e', '#d2baa0', '#ead8bc',
         '#4a2e1e', '#6e4a2e', '#946a40', '#3a5c8c', '#6a90c0', '#8cc0e0', '#d8f0fa',
         '#c8a050', '#a43a32')
STONE = H('#141420', '#22222e', '#3a3a4a', '#545a6c', '#707890', '#9098ae', '#b4bccc',
          '#b03a3a', '#e8c050', '#3a62c0', '#3a9a5a', '#f4f0d8', '#101a38', '#203466', '#fff8c0')
FURN = H('#1a1014', '#4a2c1c', '#6c4428', '#8c5c34', '#b07c48', '#d09a60',
         '#b8b0a4', '#ece4d4', '#2c4c84', '#4870b0', '#78a0d8', '#8a2e30', '#c0503e',
         '#d8b050', '#3a6a3a')
LIGHT = H('#c83c1c', '#f08c28', '#f8d860', '#fff8d0', '#ffe9a0',
          '#2c2c34', '#50505c', '#7c7c88', '#8c5030', '#b87850', '#dca070',
          '#b06a3a', '#4a8a5a', '#140c10', '#3a2a24')
NATURE = H('#140c10', '#2c5a2c', '#3e7c34', '#6cac48', '#8a8a3a', '#6a3a8a', '#9a62b8',
           '#2a8a8a', '#5ac0b8', '#c08a2a', '#e8b84a', '#c48a4a', '#9aa8b8', '#dce6ee', '#a88a5a')
LENS = H('#0c0c18', '#0c1430', '#1a2a58', '#2c4880', '#183a6a', '#2a5a94',
         '#fff8d0', '#a8b8e0', '#5ab8c8', '#8ad8e0', '#c8f4f4', '#ffffff',
         '#8a6a2a', '#c8a040', '#f0d070')

# ---- slots ----
F_OUT = P(1, 1)
PL = [P(1, 2), P(1, 3), P(1, 4), P(1, 5)]          # plank gap, dark, mid, light
RUG = [P(1, 10), P(1, 11), P(1, 12)]
RUG_GOLD, F_DEEP, PL_HI = P(1, 13), P(1, 14), P(1, 15)

W_OUT = P(2, 1)
WTOP = [P(2, 2), P(2, 3)]
PLAS = [P(2, 4), P(2, 5), P(2, 6)]
TIMB = [P(2, 7), P(2, 8), P(2, 9)]
TRIM = [P(2, 10), P(2, 11)]
GLASS = [P(2, 12), P(2, 13)]
W_BRASS, W_RED = P(2, 14), P(2, 15)

S_OUT = P(3, 1)
STOP = [P(3, 2), P(3, 3)]
STN = [P(3, 4), P(3, 5), P(3, 6), P(3, 7)]
SG = [P(3, 8), P(3, 9), P(3, 10), P(3, 11)]        # stained: red gold blue green
S_LIGHT = P(3, 12)
S_NIGHT = [P(3, 13), P(3, 14)]
S_STAR = P(3, 15)
FS = [STN[0], STOP[1], STN[1], STN[2]]             # flagstones share the stone palette

O = P(4, 1)
WD = [P(4, 2), P(4, 3), P(4, 4), P(4, 5), P(4, 6)]
LIN = [P(4, 7), P(4, 8)]
BLU = [P(4, 9), P(4, 10), P(4, 11)]
RED = [P(4, 12), P(4, 13)]
BRASS, GRN = P(4, 14), P(4, 15)

FIRE = [P(5, 1), P(5, 2), P(5, 3)]                 # cycled
FLAME, GLOW = P(5, 4), P(5, 5)
IRON = [P(5, 6), P(5, 7), P(5, 8)]
CER = [P(5, 9), P(5, 10), P(5, 11)]
COPPER, BOTTLE, L_OUT, SOOT = P(5, 12), P(5, 13), P(5, 14), P(5, 15)

N_OUT = P(6, 1)
LEAF = [P(6, 2), P(6, 3), P(6, 4)]
HERB = P(6, 5)
YARN = [P(6, 6), P(6, 7), P(6, 8), P(6, 9), P(6, 10), P(6, 11)]   # purple x2, teal x2, ochre x2
BREAD, FISH, FISH_HI, ROPE = P(6, 12), P(6, 13), P(6, 14), P(6, 15)

NIGHT = [P(7, 2), P(7, 3), P(7, 4)]
SEA = [P(7, 5), P(7, 6)]
STAR = [P(7, 7), P(7, 8)]                          # cycled
LG = [P(7, 9), P(7, 10), P(7, 11), P(7, 12)]       # lens glass, cycled
LBR = [P(7, 13), P(7, 14), P(7, 15)]
LN_OUT = P(7, 1)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def contact(c, col, reach=2):
    """Dithered contact shadow right of and below an overlay's pixels."""
    src = c.copy()
    for y in range(c.h):
        for x in range(c.w):
            if src.px[y][x] % 16:
                continue
            near = any(src.get(x - dx, y - dy) % 16 for dx in range(0, reach + 1)
                       for dy in range(0, reach + 1) if dx or dy)
            if near and (x + y) % 2 == 0 and y > c.h // 3:
                c.px[y][x] = col
    return c


def planks(seed, cols=None, board=4):
    """Long boards running left-right, staggered seams, quiet grain."""
    gap, dk, md, lt = cols or PL
    r = random.Random(seed)
    c = Canvas(16, 16, md)
    for row in range(16 // board):
        y0 = row * board
        c.hline(0, y0 + board - 1, 16, gap)
        c.hline(0, y0, 16, lt if row % 2 == 0 else md)
        seam = r.randrange(16)
        c.vline(seam, y0, board - 1, gap)
        if seam + 1 < 16:
            c.vline(seam + 1, y0, board - 1, lt)
        for _ in range(2):                          # grain flecks
            gx = r.randrange(16)
            c.hline(gx, y0 + 1 + r.randrange(board - 2), 3, dk)
        if r.random() < 0.25:
            c.set(r.randrange(16), y0 + 1, gap)      # nail
    return c


def board_field(seed, cols=None, w=64, h=32, board=4):
    """A painted w x h field of floor boards (tiles seamlessly): boards of uneven length with
    staggered butt joints, one tone per board (worn, mid, dark), a light top edge, nails at
    the ends, knots and grain runs, so a floor stops reading as one repeated 16 px tile
    (style r1 S2). Rows keep planks()'s 4 px grid so rug edges still meet it."""
    gap, dk, md, lt = cols or PL
    r = random.Random(seed)
    c = Canvas(w, h, md)
    for row in range(h // board):
        y0 = row * board
        x = r.randrange(w)
        joints = []
        while len(joints) < 8:
            joints.append(x % w)
            x += r.choice((14, 18, 22, 26, 30, 36))
            if x - joints[0] >= w - 10:
                break
        joints.sort()
        for i, j0 in enumerate(joints):
            j1 = joints[(i + 1) % len(joints)] + (w if i + 1 == len(joints) else 0)
            tone = r.choice((lt, md, md, md, dk, dk))
            top = lt if tone == md else md
            for xx in range(j0, j1):
                xw = xx % w
                for yy in range(y0, y0 + board - 1):
                    c.px[yy][xw] = tone
                c.px[y0][xw] = top if tone != dk else md
            c.vline(j0, y0, board - 1, gap)                       # butt joint, lit edge after it
            c.set((j0 + 1) % w, y0 + 1, top)
            if r.random() < 0.7:
                c.set((j0 + 2) % w, y0 + 1, gap)                  # nail heads
            if j1 - j0 > 16:
                for _ in range(r.randrange(1, 3)):                # grain runs
                    gx = r.randrange(j0 + 3, j1 - 5)
                    c.hline(gx % w, y0 + 1 + r.randrange(board - 2), r.randrange(3, 6), dk if tone != dk else gap)
                if r.random() < 0.3:                              # a knot
                    kx = r.randrange(j0 + 4, j1 - 4) % w
                    c.set(kx, y0 + 1, gap); c.set((kx + 1) % w, y0 + 1, dk); c.set(kx, y0 + 2, dk)
        c.hline(0, y0 + board - 1, w, gap)
    return c


def flag_field(seed, cols=None, w=64, h=32):
    """A painted w x h field of irregular flagstones in ashlar (tiles seamlessly): stones of mixed widths
    AND heights packed on a 4-px grid (some span two courses), a lit top-left edge and a dark joint on
    each, a few cracked or worn stones, so a stone floor reads as laid stone, not brick wallpaper
    (early-art r2/r3)."""
    jt, dk, md, lt = cols or FS
    r = random.Random(seed)
    c = Canvas(w, h, md)
    gw, gh = w // 4, h // 4
    occ = [[False] * gw for _ in range(gh)]
    sizes = [(3, 2), (4, 2), (5, 2), (6, 2), (3, 3), (4, 3), (5, 3), (2, 2), (4, 4), (3, 2)]
    stones = []
    for gy in range(gh):
        for gx in range(gw):
            if occ[gy][gx]:
                continue
            r.shuffle(sizes)
            for (sw, sh) in sizes + [(1, 1)]:
                if all(not occ[(gy + j) % gh][(gx + i) % gw] for i in range(sw) for j in range(sh)):
                    break
            # shrink to what is free along the row (keeps the pack tight)
            for j in range(sh):
                for i in range(sw):
                    occ[(gy + j) % gh][(gx + i) % gw] = True
            stones.append((gx * 4, gy * 4, sw * 4, sh * 4))
    for (x0, y0, sw, sh) in stones:
        if sw < 8 or sh < 8:                                  # a 4-px filler: plain mortar-free stone, no joints
            continue
        tone = r.choice((md, md, md, md, md, md, lt))       # one tone mostly: dark stones read as holes
        for yy in range(sh):
            for xx in range(sw):
                c.px[(y0 + yy) % h][(x0 + xx) % w] = tone
        for xx in range(sw):                                  # lit top edge, joint at the bottom
            c.px[y0 % h][(x0 + xx) % w] = lt if tone != lt else md
            c.px[(y0 + sh - 1) % h][(x0 + xx) % w] = jt
        for yy in range(sh):                                  # joint at the right end, lit left edge
            c.px[(y0 + yy) % h][(x0 + sw - 1) % w] = jt
            if 0 < yy < sh - 1:
                c.px[(y0 + yy) % h][x0 % w] = lt if tone != lt else md
        if sw >= 12 and sh >= 8 and r.random() < 0.3:          # a crack
            cx = x0 + r.randrange(3, sw - 3)
            for k in range(sh - 3):
                c.px[(y0 + 2 + k) % h][(cx + (k // 2) * r.choice((-1, 1))) % w] = jt
        elif sw >= 8 and sh >= 8 and r.random() < 0.3:        # grit
            c.px[(y0 + r.randrange(2, sh - 2)) % h][(x0 + r.randrange(2, sw - 2)) % w] = dk
    return c


def flags(seed, cols=None):
    """Big irregular flagstones."""
    jt, dk, md, lt = cols or FS
    r = random.Random(seed)
    c = Canvas(16, 16, md)
    off = r.randrange(4, 12)
    for y in range(16):
        for x in range(16):
            row = 0 if y < 8 else 1
            xs = (x + (off if row else 0)) % 16
            if y % 8 == 7 or xs in (0,) or (row == 0 and x == (off + 8) % 16 and False):
                c.px[y][x] = jt
            elif y % 8 == 0 or xs == 1:
                c.px[y][x] = lt
            elif r.random() < 0.07:
                c.px[y][x] = dk
    return c


def shade_top(base, col, rows=4):
    """Contact shadow of the back wall on the first floor row."""
    c = base.copy()
    for y in range(rows):
        for x in range(16):
            if y < rows - 2 or K.cheq(x, y) > (y - (rows - 2)) / 2.0:
                c.px[y][x] = col
    return c


def lit(base, col):
    """Window light patch on a floor (lighter boards)."""
    c = base.copy()
    for y in range(16):
        for x in range(16):
            dx = x - 8 + (y - 8) * 0.5
            # solid patch, one checker pixel band round its edge (STYLE_GUIDE: no dither fills)
            if (abs(dx) < 5 and 3 < y < 14) or (abs(dx) < 6 and 2 < y < 15 and (x + y) & 1):
                if c.px[y][x] not in (PL[0], FS[0]):
                    c.px[y][x] = col
                elif c.px[y][x] == PL[0]:
                    # the board gaps lighten too: with dark gaps between bright boards the patch read as
                    # a flight of steps (onboarding playtest r1: a new player hunting for the stairs)
                    c.px[y][x] = PL[2]
    return c


# ---------------------------------------------------------------------------
# Per-town materials (early-art r1 P1 4): the same furniture, each town's own walls, floor and
# rugs. Slots stay put; only palettes 1 (floor, rug) and 2 (walls, trim, glass) change.
STYLE = {'interior': 'brindle', 'interior_port': 'gallow', 'interior_veil': 'veil'}
TOWN_FLOOR = {
    # whitewashed fisher cottage: pale scrubbed boards, an indigo rag rug
    'brindle': H('#1a1014', '#4a3220', '#6c4c30', '#8a6842', '#a48256',     # warmer, a step darker (r2)
                 '#3a3a48', '#545664', '#6e707c', '#8a8a94',
                 '#1e3048', '#2e4c6c', '#4a7092', '#d8c8a0', '#2a1e1a', '#cbb084'),
    # port tavern: tarred dark boards, a green and ochre runner
    'gallow': H('#140c0c', '#2a1a14', '#3e281c', '#563826', '#6e4a30',
                '#3a3a48', '#545664', '#6e707c', '#8a8a94',
                '#2a3a22', '#44582e', '#6a7a3a', '#c09a48', '#1a1210', '#8a6440'),
    # Veil: honey boards under an Archive-blue rug with brass
    'veil': H('#1a1014', '#3e2a1c', '#664630', '#87603e', '#a87c50',
              '#3a3a48', '#545664', '#6e707c', '#8a8a94',
              '#1a2444', '#2c4478', '#4a68a4', '#d0aa4c', '#24181a', '#c49a68'),
}
TOWN_WALL = {
    'brindle': H('#1a1014', '#3a3430', '#5a524c', '#cfc8bc', '#e6e0d4', '#f6f2ea',
                 '#5a4a3a', '#7a664e', '#9a8466', '#3a5c8c', '#6a90c0', '#8cc0e0', '#d8f0fa',
                 '#c8a050', '#a43a32'),
    'gallow': H('#120c0c', '#2a2020', '#463634', '#6a2e24', '#8e4030', '#b05a40',
                '#1e1a1a', '#2e2826', '#4a3e36', '#3a5c8c', '#6a90c0', '#8cc0e0', '#d8f0fa',
                '#c8a050', '#a43a32'),
    'veil': H('#141420', '#2a2a36', '#4a4a58', '#b8b0a0', '#d0c8b6', '#e4dccc',
              '#6a6a78', '#8a8a96', '#aaaab4', '#2c4880', '#4a6aa8', '#8ab0e0', '#e0f0fa',
              '#c8a040', '#8a2e30'),
}


def build_interior(outdir=None, name='interior'):
    style = STYLE[name]
    ts = Tileset(name)
    for i, pal in enumerate((TOWN_FLOOR[style], TOWN_WALL[style], STONE, FURN, LIGHT, NATURE, LENS), 1):
        ts.palette(i, pal)
    ts.cycle(5, 1, 3, 6)          # hearth flames
    ts.cycle(7, 7, 2, 23)         # stars twinkle
    ts.cycle(7, 9, 4, 11)         # light moving through the lens glass

    ts.add('void', Canvas(16, 16, F_OUT), attr=SOLID)

    # ---- floors ----
    wood = planks(1)
    floors = {
        'floor': wood,
        'floor2': planks(5),
        'floord': planks(3, [F_DEEP, PL[0], PL[1], PL[2]]),
        'stone': flags(2),
        'stone2': flags(9),
    }
    tile = Canvas(16, 16, FS[2])                   # chapel: diamond-laid tiles
    for y in range(16):
        for x in range(16):
            u, v = (x + y) % 16, (x - y) % 16
            if u in (0, 8) or v in (0, 8):
                tile.px[y][x] = FS[0]
            elif u in (1, 9) or v in (1, 9):
                tile.px[y][x] = FS[3]
            elif (x // 8 + y // 8) % 2 and (u % 8) in (3, 4, 5) and (v % 8) in (3, 4, 5):
                tile.px[y][x] = FS[1]
    floors['tile'] = tile
    for nm, cv in floors.items():
        ts.add(nm, cv)
    for nm in ('floor', 'floord', 'stone', 'tile'):
        ts.add(nm + '_sh', shade_top(floors[nm], F_DEEP if nm.startswith('floor') else FS[0]))
    ts.add('floor_lit', lit(wood, PL_HI))
    # the painted board fields: cells '<pre><bx><by>' laid by map cell (mapkit.floor_field), plus the
    # top-row shade and window-light versions, and every floor prop as a combo over each cell
    FIELD = {'fw': ('floor', board_field(21)), 'fd': ('floord', board_field(23, [F_DEEP, PL[0], PL[1], PL[2]])),
             'fs': ('stone', flag_field(25))}
    for pre, (base_nm, fld) in FIELD.items():
        for by in range(2):
            for bx in range(4):
                cell = fld.sub(bx * 16, by * 16, 16, 16)
                ts.add(f'{pre}{bx}{by}', cell)
                ts.add(f'{pre}s{bx}{by}', shade_top(cell, F_DEEP if pre != 'fs' else FS[0]))
                if pre == 'fw':
                    ts.add(f'{pre}l{bx}{by}', lit(cell, PL_HI))
                if pre == 'fs':
                    ts.add(f'{pre}l{bx}{by}', lit(cell, STN[3]))
    ts.add('stone_lit', lit(floors['stone'], STN[3]))

    rug = Canvas(16, 16, RUG[1])
    for y in range(16):
        for x in range(16):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                rug.px[y][x] = RUG[0]
            elif (x + y) % 8 == 4 and (x - y) % 8 == 4:
                rug.px[y][x] = RUG_GOLD
    ts.add_terrain('rug', terrain_quadrants(rug, wood, edge_col=RUG_GOLD, edge2_col=RUG[0], depth=2, radius=2))
    # two more rugs so no two rooms share one: a striped rag rug and a bordered field
    rug_b = Canvas(16, 16, RUG[1])
    for y in range(16):
        for x in range(16):
            band = (y // 2) % 4
            rug_b.px[y][x] = (RUG[0], RUG[1], RUG[2], RUG[1])[band]
            if band == 2 and (x + y) % 4 == 0:
                rug_b.px[y][x] = RUG_GOLD
    ts.add_terrain('rug_b', terrain_quadrants(rug_b, wood, edge_col=RUG[0], edge2_col=RUG[2], depth=2, radius=3))
    rug_c = Canvas(16, 16, RUG[0])
    for y in range(16):
        for x in range(16):
            d = abs(x - 7.5) + abs(y - 7.5)
            if d < 3:
                rug_c.px[y][x] = RUG_GOLD
            elif d < 5:
                rug_c.px[y][x] = RUG[2]
            elif (x + y) % 2 == 0 and d > 9:
                rug_c.px[y][x] = RUG[1]
    ts.add_terrain('rug_c', terrain_quadrants(rug_c, wood, edge_col=RUG_GOLD, edge2_col=RUG[0], depth=2, radius=2))
    runner = Canvas(16, 16, SG[0])
    for y in range(16):
        runner.set(3, y, STOP[1]); runner.set(12, y, STOP[1])
        if y % 4 == 0:
            runner.set(7, y, SG[1]); runner.set(8, y, SG[1])
    ts.add_terrain('runner', terrain_quadrants(runner, floors['tile'], edge_col=SG[1], edge2_col=STOP[1],
                                                depth=2, radius=1))

    # ---- wall kits ----
    def face_plaster(r, row):
        c = Canvas(16, 16, PLAS[1])
        if style == 'gallow':                 # brick in stretcher bond, tarred posts
            for y in range(16):
                for x in range(16):
                    bx = (x + (4 if (y // 4) % 2 else 0)) % 8
                    c.px[y][x] = PLAS[0] if (y % 4 == 3 or bx == 7) else (PLAS[2] if y % 4 == 0 else PLAS[1])
        elif style == 'veil':                 # dressed plaster in big ashlar blocks, a faint joint
            for y in range(16):
                for x in range(16):
                    if y == 7 or (x == (0 if y < 7 else 8)):
                        c.px[y][x] = PLAS[0]
                    elif y in (0, 8):
                        c.px[y][x] = PLAS[2]
        else:                                 # lime-washed rubble: blotches where the wash is thin
            for _ in range(8):
                c.set(r.randrange(16), r.randrange(16), PLAS[0])
        for _ in range(5):
            c.set(r.randrange(16), r.randrange(16), PLAS[2])
        if row == 0:                 # timber posts break the plaster
            c.rect(0, 0, 2, 16, TIMB[1]); c.vline(0, 0, 16, TIMB[0])
        else:
            c.rect(0, 0, 2, 9, TIMB[1]); c.vline(0, 0, 9, TIMB[0])
            c.rect(0, 9, 16, 7, TIMB[1]); c.hline(0, 9, 16, TIMB[2]); c.hline(0, 10, 16, TIMB[0])
            c.hline(0, 15, 16, W_OUT)
            for x in range(3, 16, 5):
                c.vline(x, 11, 4, TIMB[0])
        return c

    def face_panel(r, row):
        c = Canvas(16, 16, TIMB[1])
        for x in range(0, 16, 8):
            c.rect(x + 1, 1 if row == 0 else 0, 6, 14 if row == 0 else 9, TIMB[0])
            c.rect(x + 2, 2 if row == 0 else 1, 4, 12 if row == 0 else 7, TIMB[1])
            c.vline(x + 1, 1 if row == 0 else 0, 14 if row == 0 else 9, TIMB[2])
        if row == 1:
            c.rect(0, 10, 16, 6, TIMB[0]); c.hline(0, 10, 16, TIMB[2]); c.hline(0, 15, 16, W_OUT)
        return c

    def face_white(r, row):
        c = Canvas(16, 16, PLAS[2])
        for _ in range(6):
            c.set(r.randrange(16), r.randrange(16), PLAS[1])
        if row == 0:
            c.hline(0, 0, 16, TRIM[0])
        else:
            c.rect(0, 9, 16, 7, TRIM[1]); c.hline(0, 9, 16, GLASS[0]); c.hline(0, 15, 16, TRIM[0])
            for x in range(2, 16, 4):
                c.vline(x, 10, 5, TRIM[0])
        return c

    def face_stone(r, row):
        c = Canvas(16, 16, STN[1])
        for y in range(16):
            course = y // 5
            for x in range(16):
                xs = (x + (0 if course % 2 else 5)) % 10
                if y % 5 == 4:
                    c.px[y][x] = STN[0]
                elif xs == 0:
                    c.px[y][x] = STN[0]
                elif y % 5 == 0 or xs == 1:
                    c.px[y][x] = STN[2]
                elif r.random() < 0.08:
                    c.px[y][x] = STN[0]
        if row == 1:
            c.rect(0, 12, 16, 4, STN[0]); c.hline(0, 12, 16, STN[3]); c.hline(0, 15, 16, S_OUT)
        return c

    kits = {'wall': (face_plaster, WTOP, W_OUT, TIMB),
            'wallp': (face_panel, WTOP, W_OUT, TIMB),
            'wallw': (face_white, WTOP, W_OUT, TRIM + [GLASS[0]]),
            'swall': (face_stone, STOP, S_OUT, STN)}

    def cap_of(top, out, beam):
        c = Canvas(16, 16, top[0])
        for x in range(16):                          # wall-top thickness, faintly lit lip
            c.set(x, 6, top[1]); c.set(x, 7, out)
        c.rect(0, 8, 16, 8, beam[1])                 # cornice / top beam
        c.hline(0, 8, 16, beam[2]); c.hline(0, 15, 16, beam[0])
        c.hline(0, 12, 16, beam[0])
        return c

    def ashlar(c, x0, y0, w, h, vertical=False):
        """Veil: the wall's thickness seen from above as dressed parchment stone (early-art r3: no void
        box; the frame is the town's material). Courses 4 px, blocks 10 px, staggered."""
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                a, b = (y, x) if vertical else (x, y)      # a runs along the wall, b across it
                course = b // 4
                xs = (a + (0 if course % 2 else 5)) % 10
                if b % 4 == 3 or xs == 0:
                    c.px[y][x] = TIMB[0]
                elif b % 4 == 0 or xs == 1:
                    c.px[y][x] = PLAS[1]
                else:
                    c.px[y][x] = PLAS[0]

    def veil_cap(beam):
        c = Canvas(16, 16, PLAS[0])
        ashlar(c, 0, 0, 16, 6)
        c.hline(0, 5, 16, PLAS[2]); c.hline(0, 6, 16, TIMB[1]); c.hline(0, 7, 16, W_OUT)
        c.rect(0, 8, 16, 8, beam[1])                 # cornice
        c.hline(0, 8, 16, beam[2]); c.hline(0, 15, 16, beam[0])
        c.hline(0, 12, 16, beam[0])
        return c

    kit_cv = {}
    for nm, (face, top, out, beam) in kits.items():
        r = random.Random(len(nm))
        cap = veil_cap(beam) if style == 'veil' and nm != 'swall' else cap_of(top, out, beam)
        hi, lo = face(r, 0), face(r, 1)
        kit_cv[nm] = (cap, hi, lo)
        ts.add(nm + 'cap', cap, attr=SOLID)
        ts.add(nm + '_hi', hi, attr=SOLID)
        ts.add(nm + '_lo', lo, attr=SOLID)
    # side walls (one cell thick, seen from above) and the front wall strip
    for pre, top, out in (('', WTOP, W_OUT), ('s', STOP, S_OUT)):
        sl = Canvas(16, 16, top[0]); sl.vline(13, 0, 16, top[1]); sl.vline(14, 0, 16, top[1]); sl.vline(15, 0, 16, out)
        sr = sl.flip_h()
        bt = Canvas(16, 16, top[0]); bt.hline(0, 0, 16, out); bt.hline(0, 1, 16, top[1]); bt.hline(0, 2, 16, top[1])
        if style == 'veil' and pre == '':      # dressed stone tops with a lit inner lip, dark outer edge
            sl = Canvas(16, 16, PLAS[0]); ashlar(sl, 1, 0, 11, 16, vertical=True)
            sl.vline(0, 0, 16, W_OUT); sl.vline(12, 0, 16, PLAS[2]); sl.vline(13, 0, 16, TIMB[1])
            sl.vline(14, 0, 16, TIMB[0]); sl.vline(15, 0, 16, W_OUT)
            sr = sl.flip_h()
            bt = Canvas(16, 16, PLAS[0]); ashlar(bt, 0, 3, 16, 12)
            bt.hline(0, 0, 16, W_OUT); bt.hline(0, 1, 16, TIMB[0]); bt.hline(0, 2, 16, PLAS[2])
            bt.hline(0, 15, 16, W_OUT)
        ts.add(pre + 'side_l', sl, attr=SOLID)
        ts.add(pre + 'side_r', sr, attr=SOLID)
        ts.add(pre + 'wall_bot', bt, attr=SOLID)
        # outer corners where the front strip meets the side walls
        bl = bt.copy(); bl.vline(13, 2, 14, top[1]); bl.vline(14, 2, 14, top[1]); bl.vline(15, 3, 13, out)
        for x in range(13, 16):
            bl.set(x, 0, top[0])
        if style == 'veil' and pre == '':      # the corner: side wall's lip turns into the front's
            bl = Canvas(16, 16, PLAS[0]); ashlar(bl, 1, 3, 11, 12)
            bl.vline(0, 0, 16, W_OUT); bl.hline(0, 15, 16, W_OUT)
            for y in range(0, 3):
                for x in range(1, 12):
                    bl.px[y][x] = sl.px[y][x]
            bl.vline(12, 0, 3, PLAS[2]); bl.hline(12, 2, 4, PLAS[2]); bl.vline(13, 0, 2, TIMB[1])
            bl.hline(13, 1, 3, TIMB[0]); bl.set(14, 0, TIMB[0]); bl.set(15, 0, W_OUT); bl.hline(12, 0, 0, W_OUT)
            bl.vline(12, 3, 12, PLAS[0])
        ts.add(pre + 'wall_bot_l', bl, attr=SOLID)
        ts.add(pre + 'wall_bot_r', bl.flip_h(), attr=SOLID)

    # ---- diagonal stone corners for round rooms ----
    cap, hi, lo = kit_cv['swall']
    stack = Canvas(16, 96, STOP[0])                # walltop, cap, hi, lo, floor_sh, floor
    stack.blit(cap, 0, 16, False); stack.blit(hi, 0, 32, False); stack.blit(lo, 0, 48, False)
    stack.blit(shade_top(floors['stone'], FS[0]), 0, 64, False); stack.blit(floors['stone'], 0, 80, False)
    for side in ('l', 'r'):
        col = Canvas(16, 64)
        for x in range(16):
            sh = 16 - x if side == 'l' else x + 1
            for y in range(64):
                sy = 16 + y - sh
                col.px[y][x] = stack.px[sy][x] if sy >= 16 else STOP[0]
            # the slanted wall-top lip
            ly = sh + 6
            if 0 <= ly < 64:
                col.px[ly][x] = STOP[1]
                if ly + 1 < 64:
                    col.px[ly + 1][x] = S_OUT
        for k in range(4):
            ts.add(f'sdg_{side}{k}', col.sub(0, k * 16, 16, 16), attr=SOLID)
    # floor-level corners at the front of a round room
    fl = floors['stone']
    for side in ('l', 'r'):
        c = fl.copy()
        for y in range(16):
            for x in range(16):
                xx = x if side == 'l' else 15 - x
                if xx < y - 1:
                    c.px[y][x] = STOP[0]
                elif xx < y + 1:
                    c.px[y][x] = STOP[1] if xx == y else S_OUT
        ts.add(f'sdg_b{side}', c, attr=SOLID)

    # ---- wall decorations (overlays on whichever wall surrounds them) ----
    def deco(nm, draw, base='wall_hi'):
        cv = Canvas(16, 16)
        draw(cv)
        lower = {'wall_hi': kit_cv['wall'][1], 'wall_lo': kit_cv['wall'][2],
                 'swall_hi': kit_cv['swall'][1], 'swall_lo': kit_cv['swall'][2]}[base]
        ts.add(nm, lower, upper=cv, attr=SOLID, upper_pri=False, base=base)

    def win(cv):
        if style == 'veil':                   # tall arched sash, stone surround
            cv.rect(3, 4, 10, 11, W_OUT); cv.ellipse(7.5, 4, 5, 3.5, W_OUT)
            cv.rect(4, 5, 8, 9, GLASS[0]); cv.ellipse(7.5, 5, 4, 2.5, GLASS[0])
            cv.rect(4, 4, 3, 5, GLASS[1]); cv.vline(7, 2, 12, TIMB[2]); cv.hline(4, 9, 8, TIMB[2])
            cv.rect(2, 14, 12, 2, TIMB[2]); cv.hline(2, 15, 12, W_OUT)
            return
        cv.rect(2, 2, 12, 12, W_OUT); cv.rect(3, 3, 10, 10, TIMB[1])
        cv.rect(4, 4, 8, 8, GLASS[0]); cv.rect(4, 4, 4, 4, GLASS[1]); cv.set(9, 9, GLASS[1])
        cv.vline(7, 4, 8, TIMB[1]); cv.hline(4, 7, 8, TIMB[1])
        cv.rect(1, 13, 14, 2, TIMB[2]); cv.hline(1, 15, 14, W_OUT)
    deco('win', win)

    def pic(cv):
        cv.rect(3, 3, 10, 9, W_BRASS); cv.rect(4, 4, 8, 7, GLASS[0])
        cv.rect(4, 8, 8, 3, TRIM[0]); cv.set(9, 5, PLAS[2]); cv.hline(5, 7, 3, TRIM[1])
        cv.outline(W_OUT)
    deco('pic', pic)

    def chart(cv):                          # a sea chart pinned up (Father's)
        cv.rect(2, 2, 12, 11, PLAS[2]); cv.hline(2, 12, 12, PLAS[0])
        for (x, y) in ((4, 5), (5, 6), (6, 6), (7, 5), (9, 8), (10, 9)):
            cv.set(x, y, TRIM[0])
        cv.line(4, 10, 11, 4, W_RED); cv.set(3, 3, W_BRASS); cv.set(12, 3, W_BRASS)
        cv.outline(W_OUT)
    deco('chart', chart)

    def pegs(cv):                           # coats and a hat on pegs
        cv.hline(1, 3, 14, WD[1])
        for x, col in ((3, BLU[0]), (8, RED[0])):
            cv.rect(x - 1, 4, 5, 9, col); cv.vline(x - 1, 4, 9, O); cv.set(x + 1, 3, BRASS)
            cv.hline(x - 1, 12, 5, O)
        cv.ellipse(13, 6, 2, 2, WD[3]); cv.hline(11, 7, 5, WD[2])
        cv.outline(O)
    deco('pegs', pegs)

    def herbs(cv):
        cv.hline(1, 2, 14, ROPE)
        for k, x in enumerate((3, 7, 11)):
            for y in range(3, 12 - k):
                cv.set(x + (y % 2), y, LEAF[k % 3] if y > 5 else HERB)
            cv.set(x, 3, ROPE)
        cv.outline(N_OUT)
    deco('herbs', herbs)

    def pans(cv):
        cv.hline(1, 2, 14, IRON[0])
        K.lit_ellipse(cv, 5, 9, 3.5, 3.5, [IRON[0], IRON[1], IRON[2]]); cv.vline(5, 3, 3, IRON[1])
        K.lit_ellipse(cv, 11.5, 8, 2.5, 2.5, [CER[0], COPPER, CER[2]]); cv.vline(11, 3, 3, COPPER)
        cv.outline(L_OUT)
    deco('pans', pans)

    def nets(cv):
        for y in range(2, 15):
            for x in range(1, 15):
                if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                    if y < 12 or abs(x - 8) < 15 - y:
                        cv.set(x, y, ROPE)
        cv.ellipse(4, 11, 1.5, 1.5, YARN[4]); cv.ellipse(11, 8, 1.5, 1.5, YARN[4])
        cv.hline(0, 2, 16, N_OUT)
    deco('nets', nets)

    def rods(cv):                           # fishing rods racked on the wall
        for x in (3, 7, 11):
            cv.line(x, 1, x + 2, 15, ROPE); cv.set(x + 1, 9, N_OUT)
        cv.hline(1, 6, 14, N_OUT); cv.hline(1, 12, 14, N_OUT)
        cv.ellipse(13, 4, 1.5, 1.5, FISH)
    deco('rods', rods)

    def clock(cv):
        cv.rect(5, 1, 6, 14, WD[1]); cv.rect(6, 2, 4, 12, WD[2])
        cv.ellipse(7.5, 5, 2.5, 2.5, LIN[1]); cv.set(7, 4, O); cv.set(8, 5, O)
        cv.vline(7, 9, 4, BRASS); cv.ellipse(7.5, 12, 1.2, 1.2, BRASS)
        cv.outline(O)
    deco('clock', clock)

    def tapestry(cv):                       # weaver's hanging
        cv.hline(1, 1, 14, ROPE)
        for y in range(2, 15):
            for x in range(2, 14):
                band = (y // 3) % 3
                cv.set(x, y, YARN[[0, 2, 4][band] + ((x + y) % 4 == 0)])
        for x in range(2, 14, 2):
            cv.set(x, 15, YARN[4])
        cv.outline(N_OUT)
    deco('tapestry', tapestry)

    def wlamp(cv):                          # wall lantern
        cv.hline(4, 3, 4, IRON[0]); cv.vline(7, 3, 3, IRON[0])
        cv.rect(5, 6, 6, 7, IRON[0]); cv.rect(6, 7, 4, 5, GLOW); cv.rect(7, 8, 2, 3, FLAME)
        cv.hline(5, 5, 6, IRON[1]); cv.hline(6, 13, 4, IRON[1])
        cv.outline(L_OUT)
    deco('wlamp', wlamp)

    def shelf(cv):                          # shelf of jars (lower wall row)
        cv.rect(1, 9, 14, 2, CER[0]); cv.hline(1, 11, 14, SOOT)
        for x, col in ((2, CER[1]), (6, BOTTLE), (10, CER[2]), (13, IRON[1])):
            cv.rect(x, 5, 3, 4, col); cv.set(x + 1, 4, col); cv.set(x, 5, FLAME)
        contact(cv, L_OUT, 1)
    deco('jars', shelf, base='wall_lo')

    def goods(cv):                          # shop shelf: rope, tins, oil
        cv.rect(0, 2, 16, 13, WD[1])
        for sy in (2, 8):
            cv.hline(0, sy + 5, 16, WD[3]); cv.hline(0, sy + 6, 16, WD[0])
        for x in range(1, 15, 3):
            cv.rect(x, 3, 2, 4, [BLU[1], RED[1], LIN[1], GRN, BRASS][x % 5])
            cv.rect(x, 9, 2, 4, [WD[4], BLU[2], RED[0], LIN[0], BRASS][(x + 2) % 5])
        cv.outline(O)
    deco('goods', goods, base='wall_lo')

    def books(cv):
        cv.rect(0, 1, 16, 15, WD[1])
        r = random.Random(7)
        for ry in (2, 9):
            x = 1
            while x < 15:
                wd = r.choice((1, 2, 2))
                cv.rect(x, ry, wd, 5, r.choice((BLU[1], RED[0], GRN, WD[4], BLU[0], RED[1])))
                x += wd
            cv.hline(0, ry + 5, 16, WD[3])
        cv.hline(0, 1, 16, WD[4])
        cv.outline(O)
    deco('books', books, base='wall_lo')

    # stone-wall decorations (palette 3)
    def swin(cv):                           # tall slit window, light spilling
        cv.rect(5, 1, 6, 14, S_OUT); cv.rect(6, 2, 4, 12, S_LIGHT)
        cv.ellipse(7.5, 2.5, 2, 1.5, S_LIGHT); cv.vline(6, 2, 12, SG[2]); cv.set(9, 4, SG[1])
        cv.hline(4, 14, 8, STN[3])
    deco('swin', swin, base='swall_hi')

    def banner(cv):
        cv.hline(3, 1, 10, STN[3])
        cv.rect(4, 2, 8, 11, SG[2]); cv.vline(4, 2, 11, S_OUT)
        cv.rect(7, 5, 2, 5, SG[1]); cv.hline(6, 6, 4, SG[1])
        cv.set(4, 13, SG[2]); cv.set(6, 14, SG[2]); cv.set(9, 14, SG[2]); cv.set(11, 13, SG[2])
        cv.outline(S_OUT)
    deco('banner', banner, base='swall_hi')

    # chapel: arched stained-glass window over two rows (cap + hi)
    arch = Canvas(16, 32)
    arch.rect(3, 10, 10, 21, S_OUT); arch.ellipse(7.5, 10, 5, 6, S_OUT)
    arch.rect(4, 11, 8, 19, SG[2]); arch.ellipse(7.5, 10.5, 4, 5, SG[2])
    for y in range(6, 30):
        for x in range(4, 12):
            if arch.px[y][x] == SG[2]:
                q = ((x - 4) // 2 + (y - 6) // 4) % 4
                arch.px[y][x] = SG[q]
    arch.vline(7, 6, 24, S_OUT); arch.hline(4, 18, 8, S_OUT); arch.hline(4, 24, 8, S_OUT)
    arch.ellipse(7.5, 11, 1.5, 1.5, S_LIGHT)
    arch.rect(2, 30, 12, 2, STN[3])
    ts.add_picture('arch', arch, attrs=['#', '#'], base='swallcap')

    # lamp room: night panes (cap + hi rows) and glazed side walls
    rr = random.Random(12)
    pane = Canvas(16, 32, NIGHT[0])
    for y in range(32):
        for x in range(16):
            if y > 22:
                pane.px[y][x] = SEA[0] if (x + y) % 5 else SEA[1]
            elif y > 14 and K.cheq(x, y) < (y - 14) / 9:
                pane.px[y][x] = NIGHT[1]
    for _ in range(7):
        pane.set(rr.randrange(1, 15), rr.randrange(1, 20), STAR[rr.randrange(2)])
    pane.hline(0, 22, 16, NIGHT[2])
    pane.vline(0, 0, 32, LBR[0]); pane.vline(15, 0, 32, LBR[0]); pane.vline(1, 0, 32, LBR[1])
    pane.hline(0, 0, 16, LBR[0]); pane.hline(0, 30, 16, LBR[1]); pane.hline(0, 31, 16, LN_OUT)
    ts.add('night_t', pane.sub(0, 0, 16, 16), attr=SOLID)
    ts.add('night', pane.sub(0, 16, 16, 16), attr=SOLID)
    for side in ('l', 'r'):
        g = Canvas(16, 16, STOP[0])
        gx = 6
        g.rect(gx, 0, 6, 16, S_NIGHT[0]); g.vline(gx, 0, 16, S_OUT); g.vline(gx + 5, 0, 16, STOP[1])
        g.set(gx + 2, 4, S_STAR); g.set(gx + 3, 11, S_STAR)
        g.vline(15, 0, 16, S_OUT)
        ts.add(f'gside_{side}', g if side == 'l' else g.flip_h(), attr=SOLID)

    # ---- doors and stairs ----
    def mat_draw(cv):
        # daylight spilling in through the open door below: a warm wedge on the boards, widest at
        # the threshold and broken into a checker band as it fades (STYLE_GUIDE: dither as edges)
        for y in range(16):
            half = 4 + y * 4 // 15
            for x in range(16):
                d = abs(x * 2 - 15) // 2
                if d < half and (y >= 5 or K.cheq(x, y) < (y + 1) / 6):
                    if cv.px[y][x] == 0 and not (d == half - 1 and (x + y) & 1):
                        cv.px[y][x] = PL_HI
        # a worn coir mat in the light, in the floor's own tones (early-art r3: a rug-coloured mat with
        # gold bars read as a UI marker): woven, a frayed edge, a soft shadow below
        cv.rect(4, 8, 8, 7, F_OUT)
        cv.rect(5, 9, 6, 5, PL[2])
        for y in range(9, 14):
            for x in range(5, 11):
                if (x + y) % 3 == 0:
                    cv.set(x, y, PL[3])
                elif (x - y) % 4 == 0:
                    cv.set(x, y, PL[1])
        cv.set(6, 14, PL[2]); cv.set(9, 14, PL[2])     # fraying
    m = Canvas(16, 16); mat_draw(m)
    ts.add('mat', wood, upper=m, attr=DOOR, upper_pri=False, base='floor')
    for pre, top, out, day in (('', WTOP, W_OUT, GLASS[1]), ('s', STOP, S_OUT, S_LIGHT)):
        # the way out: jambs, a worn sill, and the lane outside in daylight (packed earth, lit toward the
        # bottom, a doorway shadow at the top) instead of a flat pale panel (early-art r2)
        earth = (TIMB[1], TIMB[2], PLAS[0]) if not pre else (STN[1], STN[2], STN[3])
        dw = Canvas(16, 16, top[0])
        dw.rect(2, 0, 12, 16, out)
        for y in range(2, 13):
            for x in range(3, 13):
                if y < 5:
                    c = earth[0] if y < 4 or (x + y) & 1 else earth[1]      # the door's shadow on the lane
                elif y < 9:
                    c = earth[1]
                else:
                    c = earth[2] if y > 9 or (x + y) & 1 else earth[1]      # daylight
                dw.px[y][x] = c
        for (x, y) in ((5, 7), (9, 6), (7, 10), (11, 9), (4, 11)):         # grit
            dw.set(x, y, earth[0])
        dw.rect(2, 0, 12, 2, out)                                          # lintel shadow
        dw.rect(1, 12, 14, 4, top[1]); dw.hline(1, 12, 14, out)             # sill
        dw.hline(2, 13, 12, top[0]); dw.hline(4, 14, 8, top[0])            # worn dip
        dw.vline(1, 0, 16, out); dw.vline(14, 0, 16, out)
        dw.vline(2, 2, 10, top[1]); dw.vline(13, 2, 10, top[0])            # jambs, lit from the left
        dw.hline(0, 0, 2, out); dw.hline(14, 0, 2, out)
        ts.add(pre + 'doorway', dw, attr=DOOR)

    def stairs_up(cols):
        c = Canvas(16, 16)
        for k in range(4):                                    # treads rising into the wall
            y0 = 12 - k * 4
            c.rect(1 + k, y0, 14 - k, 4, cols[2]); c.hline(1 + k, y0, 14 - k, cols[3])
            c.hline(1 + k, y0 + 3, 14 - k, cols[0])
        c.rect(0, 0, 1 + 0, 16, cols[0])
        for k in range(4):
            c.rect(0, 0, 1 + k, 16 - k * 4, cols[0])
        c.vline(15, 0, 16, cols[0])
        return c
    ts.add('stairs_up', stairs_up(FS), attr=DOOR)
    ts.add('wstairs_up', stairs_up(PL), attr=DOOR)

    def stairs_up_tall(cols, out):
        """A wooden stair climbing the back wall into a dark opening, three cells tall (floor cell, then the two
        wall cells above it): light treads with dark risers between dark stringers, a banister on the open side.
        The one-cell stairs_up read as a floor patch to the first playtester (Tolle House ground floor)."""
        c = Canvas(16, 48)
        c.rect(0, 0, 16, 48, out)
        c.rect(1, 0, 14, 12, out)                             # the opening in the ceiling
        c.hline(0, 0, 16, cols[1]); c.vline(0, 0, 12, cols[1]); c.vline(15, 0, 12, cols[1])   # its frame
        y = 46
        k = 0
        while y > 10:
            c.rect(3, y - 4, 11, 4, cols[3] if k % 2 == 0 else cols[2])   # tread
            c.hline(3, y - 4, 11, cols[3])                   # nosing catches the light
            c.hline(3, y, 11, cols[0]) if y < 47 else None   # riser shadow under the next tread
            c.hline(3, y - 5, 11, out)                       # the step's back edge
            y -= 6; k += 1
        c.rect(3, 11, 11, 4, cols[0]); c.hline(3, 11, 11, cols[1])   # the top step, half lost in the dark
        c.rect(1, 12, 2, 36, cols[0]); c.rect(13, 12, 2, 36, cols[0])   # stringers
        c.vline(1, 12, 36, cols[1]); c.vline(14, 12, 36, cols[1])
        for py in range(16, 48, 8):                          # banister posts on the open (left) side
            c.rect(0, py, 2, 6, cols[3]); c.set(0, py + 5, cols[1])
        c.vline(0, 12, 36, cols[2])
        c.hline(0, 47, 16, cols[1])
        return c
    def stairs_down_tall(base, cols, out):
        """A stairwell two cells long cut in the floor, going down away from the viewer: the near cell is the
        top step (walk onto it), the far one drops into the dark. Rails on both sides break the floor pattern."""
        c = Canvas(16, 32)
        c.rect(0, 0, 16, 32, out)
        y = 31
        k = 0
        while y > 8:
            sh = cols[3] if k < 2 else cols[2] if k < 3 else cols[1] if k < 4 else cols[0]
            x0 = 3 + k // 2                                        # the well narrows as it goes down
            w = 10 - 2 * (k // 2)
            c.rect(x0, y - 3, w, 3, sh)
            if k < 4:
                c.hline(x0, y - 3, w, cols[3] if k < 2 else cols[2])   # tread nosing in the light
            c.hline(x0, y - 4, w, out)                             # the drop to the next tread
            y -= 4; k += 1
        c.rect(0, 0, 16, 4, out)
        for x in (1, 14):                                          # rails
            c.vline(x, 0, 32, cols[3]); c.vline(x + (1 if x == 1 else -1), 0, 32, cols[0])
        for py in (0, 30):                                         # newel posts at the corners
            c.rect(0, py, 3, 2, cols[3]); c.rect(13, py, 3, 2, cols[3])
        c.vline(0, 0, 32, out); c.vline(15, 0, 32, out)
        return c
    sd2 = stairs_down_tall(wood, PL, F_OUT)
    ts.add('wstairs2_t', sd2.sub(0, 0, 16, 16), attr=SOLID)
    ts.add('wstairs2_b', sd2.sub(0, 16, 16, 16), attr=DOOR)
    st3 = stairs_up_tall(PL, F_OUT)
    ts.add('wstairs3_t', st3.sub(0, 0, 16, 16), attr=SOLID)
    ts.add('wstairs3_m', st3.sub(0, 16, 16, 16), attr=SOLID)
    ts.add('wstairs3_b', st3.sub(0, 32, 16, 16), attr=DOOR)

    def stairs_down(base, cols, out):
        """A stairwell cut in the floor, going down away from the viewer (the player walks up into it):
        rails both sides, treads that narrow and darken step by step into a black drop at the far end,
        so it reads as a way down at a glance (the first room of the game: the playtester took the old
        framed box for a cabinet)."""
        c = base.copy()
        c.rect(0, 0, 16, 16, out)
        for k in range(4):                                    # nearest (bottom, brightest) first
            y0 = 12 - k * 4
            x0, w = 2 + k, 12 - 2 * k
            c.rect(x0, y0 + 1, w, 3, cols[3 - k])
            c.hline(x0, y0 + 3, w, cols[max(0, 2 - k)])       # the tread's near lip, a shade down
            c.hline(x0, y0, w, out)                           # the drop behind each step
        c.rect(0, 0, 16, 2, out)
        for x in (1, 14):                                     # handrails along both sides
            c.vline(x, 1, 15, cols[3]); c.set(x, 15, cols[2])
        c.vline(0, 0, 16, out); c.vline(15, 0, 16, out)
        return c
    ts.add('stairs_down', stairs_down(floors['stone'], FS, S_OUT), attr=DOOR)
    ts.add('wstairs_down', stairs_down(wood, PL, F_OUT), attr=DOOR)
    lad = floors['stone'].copy()
    lad.vline(4, 0, 16, S_OUT); lad.vline(11, 0, 16, S_OUT)
    lad.vline(5, 0, 16, STN[3]); lad.vline(12, 0, 16, STN[3])
    for y in range(1, 16, 4):
        lad.hline(5, y, 6, STN[2])
    ts.add('ladder', lad, attr=DOOR)

    # ---- furniture (palette 4) ----
    def obj(nm, draw, attr=SOLID, shadow=True, pal_out=O):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(pal_out)
        if shadow:
            contact(cv, pal_out)
        ts.add(nm, wood, upper=cv, attr=attr, upper_pri=False, base='floor')

    def bed_pic(nm, cloth):
        b = Canvas(16, 32)
        b.rect(1, 0, 14, 5, WD[1]); b.hline(1, 0, 14, WD[3]); b.rect(2, 1, 12, 2, WD[2])   # headboard
        b.rect(1, 5, 14, 24, WD[2])
        b.rect(3, 6, 10, 5, LIN[1]); b.hline(3, 10, 10, LIN[0]); b.set(4, 7, LIN[0])      # pillow
        b.rect(2, 12, 12, 16, cloth[1]); b.hline(2, 12, 12, LIN[1]); b.hline(2, 13, 12, cloth[2])
        for y in range(16, 28, 4):
            b.hline(3, y, 10, cloth[0])
        b.vline(2, 13, 15, cloth[2]); b.vline(13, 13, 15, cloth[0])
        b.rect(1, 28, 14, 3, WD[1]); b.hline(1, 28, 14, WD[3])
        b.outline(O)
        contact(b, O)
        for k, half in enumerate(('top', 'bot')):
            ts.add(f'{nm}_{half}', wood, upper=b.sub(0, k * 16, 16, 16), attr=SOLID, upper_pri=False,
                   base='floor')
    bed_pic('bed', BLU)
    bed_pic('bedr', [RED[0], RED[1], LIN[1]])

    def table_cv(left, right, top=None):
        c = Canvas(16, 16)
        x0, x1 = (1 if left else 0), (15 if right else 16)
        c.rect(x0, 3, x1 - x0, 7, WD[3]); c.hline(x0, 3, x1 - x0, WD[4]); c.hline(x0, 9, x1 - x0, WD[1])
        c.rect(x0, 10, x1 - x0, 2, WD[1])
        if left:
            c.rect(2, 12, 2, 3, WD[0])
        if right:
            c.rect(12, 12, 2, 3, WD[0])
        if top:
            top(c)
        return c
    for nm, l, r_ in (('table', True, True), ('table_l', True, False), ('table_r', False, True)):
        obj(nm, lambda cv, l=l, r_=r_: cv.blit(table_cv(l, r_), 0, 0))

    def meal(c):
        c.ellipse(5, 5.5, 3, 1.6, LIN[1]); c.ellipse(5, 5.5, 1.6, 0.8, RED[1])
        c.rect(10, 2, 2, 4, LIN[1]); c.set(10, 1, BRASS); c.ellipse(13, 6, 1.2, 1, BLU[1])
    obj('table_meal', lambda cv: cv.blit(table_cv(True, True, meal), 0, 0))

    def mugs(c):
        for x in (3, 7, 11):
            c.rect(x, 3, 2, 4, LIN[0]); c.set(x + 2, 4, LIN[0]); c.hline(x, 3, 2, LIN[1])
    obj('table_mugs', lambda cv: cv.blit(table_cv(True, True, mugs), 0, 0))

    def papers(c):                          # Father's desk: chart, quill, logbook
        c.rect(2, 3, 7, 5, LIN[1]); c.line(3, 6, 7, 4, BLU[1]); c.rect(10, 3, 4, 5, RED[0])
        c.vline(11, 1, 4, LIN[1]); c.set(12, 4, BRASS)
    obj('desk', lambda cv: cv.blit(table_cv(True, True, papers), 0, 0))

    def chair(cv):
        cv.rect(4, 1, 8, 5, WD[2]); cv.hline(4, 1, 8, WD[3]); cv.vline(5, 2, 3, WD[1]); cv.vline(10, 2, 3, WD[1])
        cv.rect(4, 6, 8, 4, WD[3]); cv.hline(4, 6, 8, WD[4])
        cv.rect(4, 10, 2, 4, WD[1]); cv.rect(10, 10, 2, 4, WD[1])
    obj('chair', chair, attr=0)

    def chair_hi(cv):                       # the keeper's high-backed chair: its back, standing in the cell above the
        cv.rect(3, 3, 2, 13, WD[1]); cv.rect(11, 3, 2, 13, WD[1])     # seat (`chair`), so it shows over a sitter
        cv.set(3, 2, WD[3]); cv.set(12, 2, WD[3]); cv.rect(3, 1, 2, 1, WD[2]); cv.rect(11, 1, 2, 1, WD[2])
        cv.rect(5, 4, 6, 3, WD[2]); cv.hline(5, 4, 6, WD[4]); cv.hline(5, 6, 6, WD[1])
        for x in (6, 9):
            cv.rect(x, 7, 1, 9, WD[2])
        cv.rect(5, 11, 6, 2, WD[3])
    obj('chair_hi', chair_hi, attr=0, shadow=False)

    def stool(cv):
        K.lit_ellipse(cv, 7.5, 7, 4.5, 2.5, [WD[2], WD[3], WD[4]])
        cv.rect(4, 9, 2, 5, WD[1]); cv.rect(10, 9, 2, 5, WD[1]); cv.rect(7, 9, 2, 4, WD[0])
    obj('stool', stool, attr=0)

    def bench(cv):
        cv.rect(0, 5, 16, 4, WD[3]); cv.hline(0, 5, 16, WD[4]); cv.hline(0, 9, 16, WD[1])
        cv.rect(2, 9, 2, 5, WD[1]); cv.rect(12, 9, 2, 5, WD[1])
    obj('bench', bench, attr=0)

    def pew_cv(end):
        c = Canvas(16, 16)
        c.rect(0, 3, 16, 5, WD[2]); c.hline(0, 3, 16, WD[3]); c.hline(0, 7, 16, WD[1])
        c.rect(0, 9, 16, 3, WD[3]); c.hline(0, 9, 16, WD[4]); c.hline(0, 12, 16, WD[1])
        if end in ('l', 'lr'):
            c.rect(0, 1, 3, 14, WD[1]); c.vline(0, 1, 14, WD[2]); c.ellipse(1, 2, 1.5, 1.5, WD[2])
        if end in ('r', 'lr'):
            c.rect(13, 1, 3, 14, WD[1]); c.vline(13, 1, 14, WD[2]); c.ellipse(14, 2, 1.5, 1.5, WD[2])
        return c
    for sfx in ('', '_l', '_r'):
        obj('pew' + sfx, lambda cv, s=sfx: cv.blit(pew_cv(s[1:] if s else ''), 0, 0))

    def dresser(cv):
        cv.rect(1, 2, 14, 13, WD[2]); cv.hline(1, 2, 14, WD[4]); cv.hline(1, 3, 14, WD[3])
        for y in (5, 9):
            cv.rect(2, y, 12, 3, WD[3]); cv.hline(2, y + 3, 12, WD[1]); cv.set(7, y + 1, BRASS); cv.set(8, y + 1, BRASS)
        cv.rect(2, 13, 2, 2, WD[0]); cv.rect(12, 13, 2, 2, WD[0])
    obj('dresser', dresser)

    def shells(cv):                         # Mira's chest of drawers with shells on top
        dresser(cv)
        cv.ellipse(4, 2, 1.5, 1, LIN[1]); cv.set(8, 1, RED[1]); cv.set(9, 1, RED[1]); cv.ellipse(12, 2, 1.2, 1, BLU[2])
    obj('dresser_shells', shells)

    def chest(cv):
        cv.rect(2, 5, 12, 9, WD[2]); cv.rect(2, 5, 12, 3, WD[3]); cv.hline(2, 5, 12, WD[4])
        cv.vline(4, 5, 9, BRASS); cv.vline(11, 5, 9, BRASS); cv.rect(7, 8, 2, 2, BRASS)
    obj('trunk', chest)

    # tall furniture: top half stands in front of the lower wall row (opaque)
    def tall(nm, draw):
        cv = Canvas(16, 32)
        draw(cv)
        cv.outline(O)
        contact(cv, O)
        top = cv.sub(0, 0, 16, 16)
        ts.add(nm + '_top', kit_cv['wall'][2], upper=top, attr=SOLID, upper_pri=False, base='wall_lo')
        ts.add(nm + '_bot', wood, upper=cv.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='floor')

    def bookcase(cv):
        cv.rect(0, 2, 16, 28, WD[1]); cv.hline(0, 2, 16, WD[4]); cv.hline(0, 3, 16, WD[3])
        r = random.Random(8)
        for ry in (5, 12, 19):
            x = 1
            while x < 15:
                wd = r.choice((1, 2, 2, 3))
                cv.rect(x, ry, wd, 6, r.choice((BLU[1], RED[0], GRN, WD[4], BLU[0], RED[1], LIN[0])))
                if r.random() < 0.3:
                    cv.set(x, ry, LIN[1])
                x += wd
            cv.hline(0, ry + 6, 16, WD[3])
        cv.rect(1, 26, 14, 3, WD[2]); cv.rect(2, 29, 2, 1, WD[0]); cv.rect(12, 29, 2, 1, WD[0])
    tall('shelf', bookcase)

    def wardrobe(cv):
        cv.rect(1, 1, 14, 29, WD[2]); cv.hline(1, 1, 14, WD[4]); cv.rect(1, 2, 14, 2, WD[3])
        cv.vline(7, 4, 24, WD[0]); cv.vline(8, 4, 24, WD[3])
        cv.set(6, 16, BRASS); cv.set(9, 16, BRASS)
        cv.rect(2, 28, 12, 2, WD[1])
    tall('wardrobe', wardrobe)

    def counter_cv(kind, top=None):
        c = Canvas(16, 16)
        c.rect(0, 1, 16, 6, WD[3]); c.hline(0, 1, 16, WD[4]); c.hline(0, 6, 16, WD[1])
        c.rect(0, 7, 16, 8, WD[2])
        for x in range(2, 16, 5):
            c.vline(x, 8, 6, WD[1])
        c.hline(0, 14, 16, WD[0])
        if kind == 'l':
            c.vline(0, 1, 14, O)
        if kind == 'r':
            c.vline(15, 1, 14, O)
        if top:
            top(c)
        return c
    for k in ('', 'l', 'r'):
        obj('counter' + ('_' + k if k else ''), lambda cv, k=k: cv.blit(counter_cv(k), 0, 0),
            attr=SOLID | COUNTER)

    def goods_top(c):
        c.ellipse(4, 3, 2.5, 1.5, RED[1]); c.rect(9, 0, 4, 4, BLU[1]); c.set(10, 0, LIN[1])
    obj('counter_goods', lambda cv: cv.blit(counter_cv('', goods_top), 0, 0), attr=SOLID | COUNTER)

    def taps_top(c):
        for x in (3, 8, 12):
            c.rect(x, 0, 2, 3, BRASS); c.set(x + 1, 3, O)
    obj('counter_taps', lambda cv: cv.blit(counter_cv('', taps_top), 0, 0), attr=SOLID | COUNTER)

    def scale_top(c):
        c.hline(3, 2, 10, BRASS); c.vline(7, 0, 3, BRASS); c.ellipse(4, 3, 2, 1, BRASS); c.ellipse(11, 3, 2, 1, BRASS)
    obj('counter_scale', lambda cv: cv.blit(counter_cv('', scale_top), 0, 0), attr=SOLID | COUNTER)

    def barrel(cv):
        K.lit_ellipse(cv, 7.5, 9, 6, 6, [WD[1], WD[2], WD[3], WD[4]], light=(-0.7, -0.4))
        cv.hline(2, 6, 12, O); cv.hline(2, 12, 12, O)
        cv.ellipse(7.5, 3.5, 5.5, 2, WD[3]); cv.ellipse(7.5, 3.5, 4, 1.2, WD[2])
    obj('barrel', barrel)

    def keg(cv):                            # barrel on its side, with a tap
        K.lit_ellipse(cv, 7.5, 8, 6.5, 5, [WD[1], WD[2], WD[3], WD[4]])
        cv.vline(4, 3, 10, O); cv.vline(11, 3, 10, O)
        cv.ellipse(1.5, 8, 1.5, 4, WD[3]); cv.rect(7, 12, 2, 2, BRASS)
    obj('keg', keg)

    def crate(cv):
        cv.rect(1, 4, 14, 11, WD[2]); cv.rect(1, 4, 14, 2, WD[4]); cv.hline(1, 6, 14, WD[1])
        cv.line(2, 7, 13, 14, WD[1]); cv.vline(1, 4, 11, WD[3]); cv.vline(14, 4, 11, WD[1])
    obj('crate', crate)

    def sacks(cv):
        K.lit_ellipse(cv, 5, 9, 4, 5, [LIN[0], LIN[0], LIN[1]])
        K.lit_ellipse(cv, 11, 10, 4, 4, [WD[3], WD[4], LIN[1]])
        cv.hline(3, 4, 4, WD[1]); cv.set(5, 3, WD[1])
    obj('sacks', sacks)

    # ---- light, fire, metal (palette 5) ----
    def lamp(cv):
        cv.rect(7, 7, 2, 7, IRON[1]); cv.rect(5, 13, 6, 2, IRON[0])
        cv.rect(5, 1, 6, 6, IRON[0]); cv.rect(6, 2, 4, 4, GLOW); cv.rect(7, 3, 2, 2, FLAME)
    obj('lamp', lamp, pal_out=L_OUT)

    def candles(cv):
        cv.rect(7, 6, 2, 8, IRON[1]); cv.rect(4, 13, 8, 2, IRON[0]); cv.hline(3, 6, 10, IRON[1])
        for x in (3, 7, 11):
            cv.rect(x, 3, 2, 3, FLAME); cv.set(x, 1, FIRE[2]); cv.set(x, 2, FIRE[1])
    obj('candles', candles, pal_out=L_OUT)

    def pot(cv):
        K.lit_ellipse(cv, 7.5, 9.5, 5, 5, CER)
        cv.ellipse(7.5, 4.5, 3, 1.3, CER[2]); cv.ellipse(7.5, 4.5, 2, 0.7, L_OUT)
    obj('pot', pot, pal_out=L_OUT)

    def bottles(cv):
        for x, col in ((3, BOTTLE), (7, CER[1]), (11, BOTTLE)):
            cv.rect(x, 6, 3, 8, col); cv.rect(x + 1, 3, 1, 3, col); cv.set(x, 7, FLAME)
    obj('bottles', bottles, pal_out=L_OUT)

    def oilcans(cv):
        for x in (2, 9):
            cv.rect(x, 5, 5, 9, COPPER); cv.hline(x, 5, 5, CER[2]); cv.rect(x + 3, 3, 1, 2, IRON[1])
            cv.hline(x, 9, 5, CER[0])
    obj('oilcans', oilcans, pal_out=L_OUT)

    def bucket(cv):
        cv.rect(4, 7, 8, 7, IRON[1]); cv.ellipse(7.5, 7, 4, 1.5, IRON[2]); cv.ellipse(7.5, 7, 3, 0.8, SOOT)
        cv.hline(4, 10, 8, IRON[0]); cv.line(4, 6, 7, 2, IRON[0]); cv.line(11, 6, 8, 2, IRON[0])
    obj('bucket', bucket, pal_out=L_OUT)

    # hearth (2 wide, upper + lower wall rows): stone chimney breast, fire
    h = Canvas(32, 32)
    for y in range(32):
        for x in range(32):
            course = y // 4
            xs = (x + (0 if course % 2 else 3)) % 7
            h.px[y][x] = STN[0] if (y % 4 == 3 or xs == 0) else (STN[2] if y % 4 == 0 else STN[1])
    h.rect(0, 14, 32, 3, STN[3]); h.hline(0, 17, 32, S_OUT)     # mantel
    h.rect(4, 2, 4, 3, W_OUT if False else STN[0])
    hb = Canvas(16, 16, SOOT)                                     # firebox (palette 5)
    for y in range(16):
        for x in range(16):
            d = abs(x - 7.5) * 0.9 + (15 - y) * 0.75
            if y > 4:
                hb.px[y][x] = FLAME if d < 3 else FIRE[2] if d < 5 else FIRE[1] if d < 7 else FIRE[0] if d < 9 else SOOT
    for x in range(1, 15, 3):
        hb.rect(x, 13, 3, 2, IRON[0])
    hb.rect(0, 15, 16, 1, IRON[1])
    for cy in range(2):
        for cx in range(2):
            cell = h.sub(cx * 16, cy * 16, 16, 16)
            if cy == 1:
                cell.blit(hb.sub(cx * 8, 0, 8, 16), 8 if cx == 0 else 0, 0, False)
            ts.add(f'hearth_{cx}_{cy}', cell, attr=SOLID)
    ts.pictures['hearth'] = [2, 2]
    # keep the old two-cell fireplace names for the lower row
    ts.metatiles['fire_l'] = ts.metatiles['hearth_0_1']
    ts.metatiles['fire_r'] = ts.metatiles['hearth_1_1']

    # ---- nature, food, yarn (palette 6) ----
    def plant(cv):
        cv.rect(5, 10, 6, 5, BREAD); cv.hline(5, 10, 6, YARN[5]); cv.hline(5, 14, 6, N_OUT)
        for (x, y, rr) in ((7.5, 6, 4), (4, 7, 2.5), (11, 7, 2.5), (7.5, 2.5, 2.5)):
            K.lit_ellipse(cv, x, y, rr, rr * 0.8, LEAF)
    obj('plant', plant, pal_out=N_OUT)

    def basket(cv):                         # yarn basket
        K.lit_ellipse(cv, 7.5, 10, 6, 4, [BREAD, YARN[4], YARN[5]])
        for (x, y, c) in ((5, 7, YARN[1]), (9, 6, YARN[3]), (11, 8, YARN[0])):
            cv.ellipse(x, y, 2, 2, c)
        cv.hline(2, 10, 12, N_OUT)
    obj('basket', basket, pal_out=N_OUT)

    def fishbox(cv):
        cv.rect(1, 6, 14, 8, ROPE); cv.hline(1, 6, 14, YARN[5])
        for x in range(2, 14, 4):
            cv.ellipse(x + 1.5, 8, 2, 1, FISH); cv.set(x, 8, FISH_HI)
    obj('fishbox', fishbox, pal_out=N_OUT)

    def rope(cv):
        for rr in (5, 3.5, 2):
            cv.ellipse(7.5, 9, rr + 1, rr * 0.7, ROPE, fill=False)
        cv.ellipse(7.5, 9, 6, 4.2, ROPE, fill=False); cv.set(12, 6, YARN[5])
    obj('rope', rope, pal_out=N_OUT)

    def pot_lobster(cv):
        K.lit_ellipse(cv, 7.5, 9, 6, 5, [ROPE, YARN[4], YARN[5]])
        for x in range(3, 14, 3):
            cv.vline(x, 5, 8, N_OUT)
    obj('lobster_pot', pot_lobster, pal_out=N_OUT)

    def wheel(cv):                          # spinning wheel
        cv.ellipse(9, 7, 5, 5, ROPE, fill=False); cv.ellipse(9, 7, 1, 1, N_OUT)
        for a in range(4):
            cv.line(9, 7, 9 + [5, 0, -5, 0][a], 7 + [0, 5, 0, -5][a], ROPE)
        cv.rect(2, 11, 9, 2, YARN[5]); cv.rect(2, 13, 2, 2, ROPE); cv.ellipse(3, 9, 1.5, 2, YARN[2])
    obj('wheel', wheel, pal_out=N_OUT)

    # chapel altar (3x1): carved table, white cloth, tide-blue runner, candles
    alt = Canvas(48, 16)
    alt.rect(2, 4, 44, 11, WD[2]); alt.hline(2, 4, 44, WD[4]); alt.rect(2, 5, 44, 3, LIN[1])
    alt.hline(2, 8, 44, LIN[0])
    alt.rect(20, 5, 8, 10, BLU[1]); alt.vline(20, 5, 10, BLU[0]); alt.rect(23, 9, 2, 4, BRASS)
    for x in range(6, 44, 8):
        if not 18 < x < 30:
            alt.vline(x, 9, 5, WD[1])
    for x in (8, 38):
        alt.rect(x, 0, 2, 4, LIN[1]); alt.set(x, 0, BRASS)
    alt.ellipse(14, 4, 2, 1, BRASS); alt.ellipse(33, 4, 2, 1, BRASS)
    alt.outline(O)
    contact(alt, O)
    ts.add_picture('altar', alt, attrs=['###'], base='tile')

    # loom (2x2 picture on the floor, palette 4)
    loom = Canvas(32, 32)
    loom.rect(2, 0, 3, 30, WD[1]); loom.rect(27, 0, 3, 30, WD[1]); loom.rect(2, 0, 28, 3, WD[2])
    loom.hline(2, 0, 28, WD[4])
    for x in range(6, 27):
        loom.vline(x, 3, 14, LIN[1] if x % 2 else LIN[0])
    for y in range(17, 24):
        for x in range(6, 27):
            loom.set(x, y, [BLU[1], RED[1], BLU[2]][((y - 17) // 2 + x // 6) % 3])
    loom.rect(4, 24, 24, 3, WD[3]); loom.hline(4, 24, 24, WD[4])
    loom.rect(5, 28, 22, 2, WD[2])
    loom.outline(O)
    contact(loom, O)
    ts.add_picture('loom', loom, attrs=['##', '##'], base='floor')

    # ---- lighthouse: the great lens on its pedestal (3x3) and brass rail ----
    for nm, cracked in (('lens', False), ('lensx', True)):
        L = Canvas(48, 48)
        L.rect(14, 36, 20, 10, LBR[0]); L.rect(15, 36, 18, 3, LBR[2]); L.hline(12, 45, 24, LN_OUT)
        L.rect(12, 42, 24, 4, LBR[1])
        for k, (rx, ry) in enumerate(((20, 18), (17, 15.5), (13.5, 12.5), (10, 9.5), (6, 6))):
            L.ellipse(23.5, 20, rx, ry, LG[min(k, 3)])
        for k, (rx, ry) in enumerate(((20, 18), (17, 15.5), (13.5, 12.5), (10, 9.5))):
            L.ellipse(23.5, 20, rx, ry, LBR[1] if k % 2 == 0 else LG[0], fill=False)
        L.rect(21, 1, 5, 38, LBR[0]); L.vline(22, 1, 38, LBR[2]); L.vline(25, 1, 38, LN_OUT)   # frame
        L.hline(4, 20, 40, LBR[1])
        L.ellipse(23.5, 20, 3, 3, LG[3]); L.set(22, 18, 0)
        if cracked:
            for (a, b, c_, d) in ((8, 8, 30, 30), (14, 32, 26, 12), (24, 20, 40, 14), (30, 28, 38, 33)):
                L.line(a, b, c_, d, LN_OUT)
        L.outline(LN_OUT)
        ts.add_picture(nm, L, attrs=['###', '###', '###'], base='stone')
    rails = {}
    for nm, (h_, v_l, v_r, top, bot) in {
        'rail_h': (True, False, False, False, False), 'rail_v': (False, True, False, False, False),
        'rail_bl': (True, True, False, False, False), 'rail_br': (True, False, True, False, False),
    }.items():
        cv = Canvas(16, 16)
        if h_:
            x0 = 7 if v_l else 0
            x1 = 9 if v_r else 16
            cv.hline(x0, 6, x1 - x0, LBR[2]); cv.hline(x0, 7, x1 - x0, LBR[1])
            for x in range(x0 + 2, x1, 6):
                cv.vline(x, 8, 6, LBR[0])
        if v_l or v_r or (not h_):
            cv.vline(7, 0, 8 if h_ else 16, LBR[2]); cv.vline(8, 0, 8 if h_ else 16, LBR[1])
            if not h_:
                for y in (3, 11):
                    cv.hline(6, y, 4, LBR[0])
        cv.outline(LN_OUT)
        rails[nm] = cv
        ts.add(nm, floors['stone'], upper=cv, attr=SOLID, upper_pri=False, base='stone')

    # floor props as combos over each board-field cell (overlay over the exact ground; no new tiles)
    flo = ts.metatiles['floor'][0]
    props = [n for n, (lo, up, attr) in list(ts.metatiles.items()) if lo == flo and up and any(up)]
    for pre in FIELD:
        for by in range(2):
            for bx in range(4):
                for nm in props:
                    for sfx in ('', 's'):
                        blo = ts.metatiles[f'{pre}{sfx}{bx}{by}'][0]
                        lo, up, attr = ts.metatiles[nm]
                        ts.metatiles[f'{pre}{sfx}{bx}{by}+{nm}'] = [list(blo), list(up), attr]

    if outdir:
        ts.build(outdir)
    return ts


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    ts = build_interior(os.path.join(root, 'build', 'gfx'))
    ts.preview(os.path.join(root, 'build', 'ts_interior.png'), scale=3)
    print('tiles', len(ts.chr) // 32)
