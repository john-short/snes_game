"""Port Gallow's rooms (the Salt & Lantern, the chandlery, the harbourmaster's office, the Gristle's
cabin), painted whole with the town kit (vc_kit.py), the way the Halvard's decks are.

The plans are ch2.gallow_room_maps() (the interior_port kit's cell names): this module paints the walls
and floors of all four rooms into one tall scene (rooms stacked, a void row between), stamps the kit's
furniture and wall pieces on the upper layer, cuts the scene into 16x16 cells and dedupes them.
ch2.gallow_interiors lays the grids (build/gfx/<room>_rooms.json, which names the tileset: two of them,
SETS) over the plans.

What the painting adds over the kit (early-art r3 + the coordinator's "same standard as the town"):
  materials  each room in its building's own stuff: the inn's tarred wainscot and smoke-dark plaster
             under oak posts, the chandlery's limewash over the brick of its front, the tower's granite
             ashlar over oak panels, the Gristle's ship planking and ribs
  floors     world-periodic boards (64 px) or flags, worn paler on the walking lines, darker in the
             corners and along the walls (contact shadow)
  light      a pool under every window, the inn's hearth glow, lamp haloes on the walls, daylight
             fanning in at the door over a coir mat
  rugs       woven, bordered, fringed, painted where the plan has rug cells
"""

import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'maps'))
import vc_kit as V  # noqa: E402
from vc_kit import Scene, col, shade, to_tileset, add_ramps  # noqa: E402
from tileset import Tileset, SOLID  # noqa: E402
import ts_gallow_town  # noqa: E402,F401  (registers the granite, lime and tar ramps)

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
CELL = 16

add_ramps({
    'oak': ['#1a1014', '#2e1e18', '#46301e', '#5e4228', '#7a5834', '#967046', '#b08a5a'],
    'pine': ['#3a2a22', '#56402c', '#725638', '#8e6e48', '#a88a5c', '#c4a678', '#dcc49a'],
    'smok': ['#2a2426', '#3e3634', '#544a44', '#6c6054', '#857864', '#9e9078'],
    'brik': ['#3a1c1a', '#5a2a24', '#7a3a2e', '#984c38', '#b06446'],
    'wool': ['#3a1a20', '#6c2830', '#9a3a3a', '#c46a4a', '#d8a860', '#2c3a5a', '#4a5e86'],
    'glow': ['#d07030', '#f0a848', '#ffe0a0'],
})
VOID = col('gran', 0)

# room -> materials
STYLE = {
# fan: the daylight in at the door, per room (early-art r4: one identical cone in every room read as a
# stamp): (length px, spread per px, strong inner part, skew per px, what lies at the door)
    'gallow_inn': dict(floor='boards', fr='oak', flo=2, wall='inn', cap='oak',
                       fan=(20, 0.22, False, 0.0, 'coir')),        # a dim taproom: a short, soft wedge
    'gallow_shop': dict(floor='boards', fr='pine', flo=2, wall='shop', cap='oak',
                        fan=(38, 0.5, True, 0.0, 'grate')),       # the shop door stands open: broad and bright
    'gallow_office': dict(floor='flags', fr='gran', flo=3, wall='office', cap='gran',
                          fan=(32, 0.18, True, -0.45, 'step')),   # low sun through the tower door, slanting
    'gristle': dict(floor='planks', fr='oak', flo=1, wall='ship', cap='oak',
                    fan=(12, 0.15, False, 0.0, None)),            # a crack of light at the hatch
}
WALL_HI = ('wallp_hi', 'wall_hi', 'swall_hi')
WALL_LO = ('wallp_lo', 'wall_lo', 'swall_lo')
CAPS = ('wallpcap', 'wallcap', 'swallcap')
SIDES = ('side_l', 'side_r', 'sside_l', 'sside_r')
BOTS = ('wall_bot', 'wall_bot_l', 'wall_bot_r', 'swall_bot', 'swall_bot_l', 'swall_bot_r')
DOORWAYS = ('doorway', 'sdoorway')
FLOORS = ('floord', 'floord_sh', 'floord_lit', 'floor', 'floor_sh', 'floor_lit', 'stone', 'stone_sh',
          'stone_lit', 'mat', 'rug_b', 'rug_c')
RUGS = ('rug_b', 'rug_c')


# ---------------------------------------------------------------------------
# textures (world-periodic (h, w, 3) arrays)
# ---------------------------------------------------------------------------
def boards_tex(ramp, lo, seed, bw=8, w=64, h=64, butt=(20, 52), vary=0.45, grain=23):
    """Boards running across the room, bw px wide, staggered butt joints, a nail pair at each butt,
    grain streaks; tone per board from lo..lo+1."""
    r = random.Random(seed)
    t = np.zeros((h, w, 3), np.uint8)
    for b in range(h // bw):
        tone = lo + (1 if r.random() < vary else 0)
        off = r.choice(butt) + (b % 2) * 32
        for y in range(bw):
            yy = b * bw + y
            for x in range(w):
                c = tone
                if y == 0:
                    c = lo - 1                               # the gap between boards
                elif y == 1:
                    c = tone + 1 if x % 7 else tone
                elif grain and (x * 5 + b * 11 + y * 3) % grain == 0:
                    c = tone - 1                             # grain
                if (x - off) % w == 0:
                    c = lo - 1                               # butt joint
                t[yy, x] = col(ramp, max(0, c))
        for k in (2, bw - 3):
            if 1 < k < bw - 1:
                t[b * bw + k, (off + 2) % w] = col(ramp, max(0, lo - 1))
    return t


def flags_tex(seed):
    import ts_gallow_town as G
    return G.flags_tex_w(seed, lo=3, hi=4, pits=0.8, w=64, h=64, rows=(16, 14, 18, 16))


# ---------------------------------------------------------------------------
# the painter
# ---------------------------------------------------------------------------
class Rooms(Scene):
    def __init__(self, cw, ch):
        super().__init__(cw, ch)
        self.base[:] = VOID
        self.tex = {
            ('boards', 'oak'): boards_tex('oak', 2, 3, bw=8),
            ('boards', 'pine'): boards_tex('pine', 2, 5, bw=8),
            # the cabin: narrow deck planks, but calm (r4: bw 4 with per-plank tones read as noise)
            ('planks', 'oak'): boards_tex('oak', 2, 9, bw=8, butt=(12, 44), vary=0.2, grain=0),   # r5: bw must divide 64 (bw 6 left a dark band)
            ('flags', 'gran'): flags_tex(17),
        }


def _old_tileset():
    import ts_interior
    ts = ts_interior.build_interior(None, 'interior_port')
    pal = {p: ts.palettes[p] for p in ts.palettes}
    canv = {nm: (lo, up) for (nm, lo, up) in ts.order}
    return ts, pal, canv


def _stamp(v, cv, pal, x0, y0):
    """Draw a kit canvas (palette indices, 0 = clear) on the mid layer at (x0, y0)."""
    v.mode = 'mid'
    for y in range(cv.h):
        for x in range(cv.w):
            i = cv.px[y][x]
            if i % 16 == 0:
                continue
            v.px(x0 + x, y0 + y, tuple(int(k) for k in pal[i // 16][i % 16]))
    v.mode = 'base'


def lighten(v, mask, k=1):
    for y, x in zip(*np.nonzero(mask)):
        v.base[y, x] = shade(tuple(int(c) for c in v.base[y, x]), -k)


def darken(v, mask, k=1):
    for y, x in zip(*np.nonzero(mask)):
        v.base[y, x] = shade(tuple(int(c) for c in v.base[y, x]), k)


def paint_wall(v, kind, X0, X1, Y0, rng):
    """The back wall face: two cells tall (Y0 .. Y0 + 31), from X0 to X1 (px)."""
    yy, xx = np.mgrid[Y0:Y0 + 32, X0:X1]
    for y in range(Y0, Y0 + 32):
        d = y - Y0
        for x in range(X0, X1):
            if kind == 'inn':
                if d < 3:
                    c = col('oak', 1 if d < 2 else 3)               # the ceiling beam's lower face
                elif d < 19:
                    c = col('smok', 2 if d < 7 else 3 if d < 13 else 4)   # plaster, smoke-dark up high
                    if (x * 7 + d * 13) % 29 == 0:
                        c = col('smok', 2)
                elif d < 21:
                    c = col('oak', 4 if d == 19 else 2)             # the dado rail
                else:
                    k = x % 8
                    c = col('gtar', 3 if k == 0 else 2 if k < 6 else 1)   # tarred vertical boards
                    if d >= 30:
                        c = col('oak', 1)                           # skirting
                if d < 21 and x % 64 in (0, 1, 2, 3, 4):            # oak posts every 64 px
                    c = col('oak', 2 if x % 64 < 3 else 1)
                    if x % 64 == 0:
                        c = col('oak', 4)
            elif kind == 'shop':
                if d < 3:
                    c = col('oak', 2 if d < 2 else 4)
                elif d < 18:
                    c = col('lime', 4 if d < 6 else 5)              # limewash
                    if (x * 5 + d * 3) % 31 == 0:
                        c = col('lime', 4)
                elif d < 20:
                    c = col('pine', 5 if d == 18 else 3)            # a shelf-rail
                else:                                               # bare brick below
                    course = (d - 20) // 4
                    j = (d - 20) % 4 == 3 or (x + course * 6) % 12 == 0
                    c = col('brik', 1 if j else 3 if (x // 12 + course) % 3 else 2)
                    if d >= 30:
                        c = col('oak', 1)
            elif kind == 'office':
                if d < 3:
                    c = col('gran', 2 if d < 2 else 5)
                elif d < 17:                                        # granite ashlar
                    course = (d - 3) // 7
                    j = (d - 3) % 7 == 6 or (x + course * 12) % 24 == 0
                    c = col('gran', 2 if j else 4 if (x // 24 + course) % 2 else 5)
                    if not j and (d - 3) % 7 == 0:
                        c = col('gran', 6)
                elif d < 19:
                    c = col('oak', 4 if d == 17 else 2)
                else:                                               # oak panels
                    px_ = x % 16
                    c = col('oak', 3)
                    if px_ in (0, 15) or d in (20, 29):
                        c = col('oak', 2)
                    elif px_ == 1 or d == 21:
                        c = col('oak', 5)
                    if d >= 30:
                        c = col('oak', 1)
            else:                                                   # the Gristle: ship planking
                if d < 4:
                    c = col('oak', 1 if d < 3 else 3)               # a deck beam overhead
                else:
                    k = (d - 4) % 5
                    c = col('oak', 3 if k == 1 else 1 if k == 0 else 2)
                    if x % 32 in (0, 1, 2):                         # ribs
                        c = col('oak', 4 if x % 32 == 0 else 2)
                    if d >= 30:
                        c = col('oak', 0)
            v.base[y, x] = c


def paint_cap(v, kind, X0, X1, Y):
    """The wall-top row above the face: the thickness of the wall seen from above, dark."""
    for y in range(Y, Y + 16):
        d = y - Y
        for x in range(X0, X1):
            if kind == 'office':
                c = col('gran', 1 if d < 12 else 3 if d < 14 else 5)
            else:
                c = col('oak', 0 if d < 11 else 1 if d < 13 else 3 if d < 15 else 4)
            v.base[y, x] = c


def paint_side(v, kind, X, Y0, Y1, left):
    """A side wall seen from above: its top in the cap material, an inner lit (left) or dark edge."""
    for y in range(Y0, Y1):
        for x in range(X, X + 16):
            d = (x - X) if left else (X + 15 - x)
            if kind == 'office':
                c = col('gran', 1 if d < 10 else 3 if d < 13 else 4)
            else:
                c = col('oak', 0 if d < 10 else 1 if d < 13 else 3)
            if d == 15:
                c = col('oak', 4) if kind != 'office' else col('gran', 5)
                if not left:
                    c = col('oak', 2) if kind != 'office' else col('gran', 3)
            v.base[y, x] = c


def paint_front(v, kind, X0, X1, Y, door_px):
    for y in range(Y, Y + 16):
        d = y - Y
        for x in range(X0, X1):
            if kind == 'office':
                c = col('gran', 5 if d == 0 else 3 if d < 3 else 1)
            else:
                c = col('oak', 4 if d == 0 else 2 if d < 3 else 0)
            v.base[y, x] = c
    # the doorway: the threshold stone and the lit street beyond
    dx = door_px
    for y in range(Y, Y + 16):
        for x in range(dx + 2, dx + 14):
            d = y - Y
            c = col('lime', 5) if d < 2 else col('ston', 3) if d < 5 else col('lime', 6 if (x + y) % 2 else 5)
            v.base[y, x] = c
    v.base[Y:Y + 16, dx + 1] = col('oak', 1)
    v.base[Y:Y + 16, dx + 14] = col('oak', 1)


def compass(v, cx, cy, r=22):
    """A brass compass rose inlaid in the office floor (oval: the floor is seen at the 3/4 angle)."""
    yy, xx = np.mgrid[0:v.h, 0:v.w]
    d = np.hypot(xx - cx, (yy - cy) * 1.6)
    ring = (d >= r - 2) & (d < r)
    v.base[ring] = col('gold', 1)
    v.base[(d >= r) & (d < r + 1)] = col('gran', 1)
    inner = (d < r - 2)
    v.base[inner & ((xx + yy) % 2 == 0)] = col('gran', 2)
    v.base[(d >= r - 6) & (d < r - 5)] = col('gold', 0)
    for k in range(16):
        a = k * math.pi / 8
        ln = (r - 3) if k % 4 == 0 else (r - 9) if k % 2 == 0 else (r - 13)
        for j in range(int(ln)):
            x = cx + int(round(math.cos(a) * j))
            y = cy + int(round(math.sin(a) * j / 1.6))
            v.base[y, x] = col('gold', 3 if k % 4 == 0 else 2)
            if k % 4 == 0 and j < ln - 4:                     # the main points have a dark half
                x2 = cx + int(round(math.cos(a + 0.12) * j)); y2 = cy + int(round(math.sin(a + 0.12) * j / 1.6))
                v.base[y2, x2] = col('gold', 0)
    v.base[cy - int(r / 1.6) - 3:cy - int(r / 1.6), cx - 1:cx + 2] = col('red', 1)    # north
    v.base[cy, cx] = col('gold', 4)


def paint_rug(v, X0, Y0, w, h, kind):
    """A woven rug over w x h px: a border, a field with a lozenge pattern, fringe at the short ends."""
    field, border, motif = (('wool', 1), ('wool', 4), ('wool', 2)) if kind == 'rug_b' else \
        (('wool', 5), ('wool', 4), ('wool', 6))
    for y in range(Y0 + 2, Y0 + h - 2):
        for x in range(X0 + 1, X0 + w - 1):
            dx, dy = x - X0, y - Y0
            edge = min(dx - 1, w - 2 - dx, dy - 2, h - 3 - dy)
            if edge == 0:
                c = col('wool', 0)
            elif edge < 3:
                c = col(*border) if (dx + dy) % 4 else col('wool', 0)
            else:
                u, t = (dx - 8) % 16, (dy - 8) % 12
                c = col(*motif) if abs(u - 8) * 3 // 4 + abs(t - 6) == 4 else col(*field)
            v.base[y, x] = c
    for x in range(X0 + 2, X0 + w - 2, 2):                  # fringe
        v.base[Y0 + 1, x] = col('lime', 4)
        v.base[Y0 + h - 2, x] = col('lime', 4)


def paint_room(v, nm, m, oy, pal, canv, oldts):
    st = STYLE[nm]
    g = m.g
    W, H = m.w, m.h
    Y = oy * CELL
    # attributes from the kit metatile of the same name
    for y in range(H):
        for x in range(W):
            t = g[y][x]
            v.attr[oy + y, x] = oldts.metatiles[t][2] if t in oldts.metatiles else SOLID
    isfloor = np.array([[c not in CAPS + SIDES + BOTS + DOORWAYS + WALL_HI + WALL_LO + ('void',)
                         and not (y in (1, 2, 3)) for c in row] for y, row in enumerate(g)])
    # floor: the room's own texture everywhere at floor level
    fx0, fx1 = 2 * CELL, (W - 2) * CELL
    fy0, fy1 = Y + 4 * CELL, Y + (H - 1) * CELL
    v.fill_tex(fx0, fy0, fx1 - fx0, fy1 - fy0, v.tex[(st['floor'], st['fr'])])
    # walls
    paint_cap(v, st['wall'], fx0, fx1, Y + CELL)
    paint_wall(v, st['wall'], fx0, fx1, Y + 2 * CELL, None)
    paint_side(v, st['wall'], CELL, Y + CELL, Y + (H - 1) * CELL, True)
    paint_side(v, st['wall'], (W - 2) * CELL, Y + CELL, Y + (H - 1) * CELL, False)
    door = next(x for x in range(W) if g[H - 1][x] in DOORWAYS)
    paint_front(v, st['wall'], CELL, (W - 1) * CELL, Y + (H - 1) * CELL, door * CELL)
    yy, xx = np.mgrid[0:v.h, 0:v.w]
    room = (xx >= fx0) & (xx < fx1) & (yy >= fy0) & (yy < fy1)
    # rugs (painted under the furniture that stands on them)
    cells = [(x, y) for y in range(H) for x in range(W) if g[y][x] in RUGS]
    if cells:
        x0 = min(c[0] for c in cells); x1 = max(c[0] for c in cells) + 1
        y0 = min(c[1] for c in cells); y1 = max(c[1] for c in cells) + 1
        paint_rug(v, x0 * CELL, Y + y0 * CELL, (x1 - x0) * CELL, (y1 - y0) * CELL, g[y0][x0])
    # wear: paler boards on the walking line from the door up the room
    lane = room & (np.abs(xx - (door * CELL + 8)) < 10 + (fy1 - yy) * 0.25) & (yy > fy1 - 72)
    lane &= ((xx // 2 + yy // 2) % 2 == 0) | (np.abs(xx - (door * CELL + 8)) < 5)
    if nm != 'gristle':                                      # (the cabin is too small to have a path worn)
        lighten(v, lane & ((xx * 3 + yy * 5) % 7 < 3), 1)
    # light: window pools, the hearth, lamps, the door
    for x in range(W):
        if g[2][x] in ('win', 'swin'):
            X = x * CELL
            t = yy - fy0
            pool = room & (t >= 0) & (t < 44) & (xx >= X + 2 + t * 0.35) & (xx < X + 14 + t * 0.75)
            edge = pool & ~((xx >= X + 4 + t * 0.35) & (xx < X + 12 + t * 0.75) & (t < 38))
            lighten(v, pool & ~(edge & ((xx + yy) % 2 == 1)), 1)
            lighten(v, pool & (t < 14) & (xx >= X + 4 + t * 0.35) & (xx < X + 12 + t * 0.75), 1)
    hearth = [(x, y) for y in range(H) for x in range(W) if str(g[y][x]).startswith('hearth_')]
    if hearth:
        hx_ = (min(c[0] for c in hearth) + max(c[0] for c in hearth) + 1) * CELL // 2
        hy_ = Y + (max(c[1] for c in hearth) + 1) * CELL
        r = np.hypot((xx - hx_) / 1.0, (yy - hy_) * 1.4)
        lighten(v, room & (r < 24), 1)
        lighten(v, room & (r < 40), 1)
        lighten(v, room & (r >= 40) & (r < 56) & ((xx + yy) % 2 == 0), 1)
        wallm = (yy >= Y + 2 * CELL) & (yy < Y + 4 * CELL) & (xx >= fx0) & (xx < fx1)
        lighten(v, wallm & (r < 34) & (np.abs(xx - hx_) > 14), 1)
    for x in range(W):
        if g[2][x] == 'wlamp':
            r = np.hypot(xx - (x * CELL + 8), (yy - (Y + 2 * CELL + 9)) * 1.2)
            wallm = (yy >= Y + 2 * CELL) & (yy < Y + 4 * CELL) & (xx >= fx0) & (xx < fx1)
            lighten(v, wallm & (r < 11), 1)
            lighten(v, wallm & (r >= 11) & (r < 16) & ((xx + yy) % 2 == 0), 1)
    flen, fspread, fstrong, fskew, fmat = st['fan']
    t = (Y + (H - 1) * CELL) - yy                            # the door's daylight fan
    fc = door * CELL + 8 + fskew * t
    fan = room & (t > 0) & (t < flen) & (np.abs(xx - fc) < 4 + t * fspread)
    lighten(v, fan & ((t < flen * 0.6) | ((xx + yy) % 2 == 0)), 1)
    if fstrong:
        lighten(v, fan & (t < flen * 0.45) & (np.abs(xx - fc) < 2 + t * fspread * 0.6), 1)
    # what lies at the door
    mx, my = door * CELL + 3, Y + (H - 2) * CELL + 6
    if fmat == 'coir':                                       # a coir mat
        v.rect(mx, my, 10, 8, col('ochr', 0))
        for y in range(my + 1, my + 7):
            for x in range(mx + 1, mx + 9):
                v.base[y, x] = col('ochr', 2 if (x + y) % 3 else 1 if (x - y) % 4 else 3)
    elif fmat == 'grate':                                    # an iron foot grate set in the boards
        v.rect(mx - 1, my + 1, 12, 7, col('gran', 0))
        for x in range(mx, mx + 10, 2):
            v.rect(x, my + 2, 1, 5, col('gran', 3))
    elif fmat == 'step':                                     # a worn granite step and a boot scraper
        v.rect(mx - 3, my + 3, 16, 5, col('gran', 5))
        v.rect(mx - 3, my + 3, 16, 1, col('gran', 6))
        v.rect(mx - 3, my + 7, 16, 1, col('gran', 2))
        v.rect(mx + 14, my + 1, 5, 1, col('gran', 1)); v.rect(mx + 14, my + 2, 1, 3, col('gran', 1))
        v.rect(mx + 18, my + 2, 1, 3, col('gran', 1))
    if nm == 'gallow_office':                                # a compass rose let into the flags
        compass(v, 6 * CELL + 8, Y + 7 * CELL + 12)
    # contact shadow: under the back wall, along the side walls, in the front corners
    top = room & (yy < fy0 + 3)
    darken(v, top, 2)
    darken(v, room & (yy >= fy0 + 3) & (yy < fy0 + 7) & ((xx + yy) % 2 == 0), 1)
    darken(v, room & ((xx < fx0 + 4) | ((xx < fx0 + 7) & ((xx + yy) % 2 == 0))), 1)
    darken(v, room & ((xx >= fx1 - 3) | ((xx >= fx1 - 5) & ((xx + yy) % 2 == 0))), 1)
    darken(v, room & (yy >= fy1 - 3) & (np.abs(xx - (door * CELL + 8)) > 9), 1)
    # furniture, wall pieces and pictures: the kit canvases on the upper layer
    for y in range(H):
        for x in range(W):
            t = g[y][x]
            if t in FLOORS or t in CAPS + SIDES + BOTS + DOORWAYS + WALL_HI + WALL_LO + ('void',):
                continue
            lo, up = canv.get(t, (None, None))
            if up is not None:
                _stamp(v, up, pal, x * CELL, Y + y * CELL)
            elif lo is not None:
                _stamp(v, lo, pal, x * CELL, Y + y * CELL)


FIRE = None


# two tilesets (one would be just over 1024 tiles): the two big rooms, the office and the cabin
SETS = {'gallow_rooms': ['gallow_inn', 'gallow_shop'], 'gallow_rooms_b': ['gallow_office', 'gristle']}


def painted(name='gallow_rooms'):
    import ch2
    rooms = ch2.gallow_room_maps()
    order = SETS[name]
    cw = max(rooms[n][0].w for n in order)
    ch = sum(rooms[n][0].h + 1 for n in order)
    v = Rooms(cw, ch)
    ts_old, pal, canv = _old_tileset()
    rows, oy = {}, 0
    for n in order:
        m = rooms[n][0]
        paint_room(v, n, m, oy, pal, canv, ts_old)
        rows[n] = (oy, m.h, m.w)
        v.attr[oy + m.h, :] = SOLID
        oy += m.h + 1
    global FIRE
    FIRE = [tuple(int(k) for k in pal[5][i]) for i in (1, 2, 3)]   # ts_interior LIGHT: the hearth flames
    return v, rows


def build_gallow_rooms(outdir=None, name='gallow_rooms'):
    v, rows = painted(name)
    ts = Tileset(name)
    pins = {7: list(FIRE)}
    grid, pals = to_tileset(v, ts, 'gr', pins=pins)
    ts.cycle(7, 1, 3, 6)                          # hearth flames
    from pixel import Canvas
    c = Canvas(16, 16)
    c.px = [[1 * 16 + 1] * 16 for _ in range(16)]
    ts.add('void', c, attr=SOLID)
    try:
        from PIL import Image
        Image.fromarray(ts.shown).save(os.path.join(ROOT, 'build', f'room_{name}_snes.png'))
    except Exception:
        pass
    ts.grids = {}
    for nm, (oy, h, w) in rows.items():
        ts.grids[nm] = [row[:w] for row in grid[oy:oy + h]]
    if outdir:
        ts.build(outdir)
        for nm, g in ts.grids.items():
            json.dump({'grid': g, 'tileset': name}, open(os.path.join(outdir, f'{nm}_rooms.json'), 'w'))
    return ts


if __name__ == '__main__':
    for k in SETS:
        build_gallow_rooms(None, k)
