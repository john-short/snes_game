"""Chapter 6 tilesets: Hask (the Varrin stilt town) and the five great
towers, painted whole room by room with the Fort Corvane kit (ts_fort.py).

One kit, many dressings (PLAN_CH5-8 5.3): the rooms are painted by
ts_fort.paint_room, whose colours are palette slots (ground, wall, iron,
wood, fire, cloth), so a tower is re-dressed by swapping the six palettes.
The Skerry Light is Varrin work: black basalt, fire-coral masonry, lashed
timber, teal and bone cloth. Hask is bleached driftwood and pale coral.

What this file adds to the kit:
  - lava channels and steam (hazards): painted over the floor as decals and
    blocked; the lava uses the fire palette's cycled flame colours, so it
    glows and crawls on its own.
  - valve wheels (decal + block), the lamp dais, the carved name steps.
  - alternate states (a channel run cold, the steam shut off): the room
    painted again with other hazards, kept as <room>_<alt>_<x>_<y> cells;
    the maps keep them in hidden rows 0-1 as copytile sources (rooms that
    need them start their floor at row 9 or lower, out of the camera's reach
    of rows 0-1).
Layout goes to build/gfx/tower_rooms.json (same format as fort_rooms.json).
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
import ts_fort as TF  # noqa: E402

ROOMS_JSON = 'tower_rooms.json'
C = TF.C
P = TF.P


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


# ---- dressings: the six palettes of the fort kit, recoloured ----
DRESS = {
    # The Skerry Light: Varrin basalt and fire coral
    'skerry': [
        # 1 ground: black sand and basalt, steam-pool teal, ash
        H('#0c0a0c', '#24201e', '#3a3430', '#4e4640', '#645a50', '#7c705e', '#968a74', '#2e2a2c',
          '#423c3c', '#58504e', '#1e3a3c', '#3a6a6a', '#2a2426', '#8c8478', '#c8bca4'),
        # 2 wall: basalt courses and fire-coral blocks, bone coral for moss
        H('#0a0808', '#1c1818', '#2e2826', '#433a36', '#5a4e48', '#76665c', '#948272', '#5a1c18',
          '#842a20', '#ac4028', '#d0603a', '#e88a5a', '#7a6a5e', '#c8b8a0', '#e8dcc4'),
        TF.PALS[2],
        # 4 wood: lashed driftwood, bleached
        H('#100c08', '#2c2218', '#463626', '#62503a', '#806a4e', '#a08a6a', '#c0ac8a', '#7a7262',
          '#a49a82', '#ccc2a6', '#4a3020', '#76503a', '#36382a', '#56583c', '#ece2c8'),
        TF.PALS[4],
        # 6 cloth: Varrin teal and bone, ochre, red
        H('#08100e', '#123230', '#1c4a46', '#2a6660', '#3e8a80', '#c0902e', '#e4bc5a', '#6a1e16',
          '#9a2e22', '#c84a34', '#8a8070', '#c8bea8', '#ece4d0', '#38403c', '#68706a'),
    ],
}
DRESS['hask'] = [
    # 1 ground: pale dry coral sand, grey shingle, tidepool teal
    H('#1a1612', '#4a3e30', '#6a5a46', '#8a7860', '#a8957a', '#c4b294', '#ddcdb0', '#5e5444',
      '#7a6e5a', '#968a72', '#2a4a4c', '#4a7a78', '#584c3e', '#9a8a6a', '#ece2cc'),
    # 2 wall: driftwood plank walls (brick slots: weathered teal paint), grey timber
    H('#120e0a', '#2a221a', '#423628', '#5c4c3a', '#786450', '#94806a', '#b09c84', '#1e3a3a',
      '#2c5250', '#3e6c68', '#568a84', '#78a8a0', '#6a5c4a', '#8a9a6a', '#aab88a'),
    TF.PALS[2],
    DRESS['skerry'][3],
    TF.PALS[4],
    DRESS['skerry'][5],
]

def sand_tex(seed):
    """Pale dry coral sand: two close tones, soft, a shell fleck or two (no glyph to repeat)."""
    n = TF.K.tex(16, 16, [TF.COB[1], TF.COB[1], TF.COB[2], TF.COB[2], TF.COB[2]], scale=4, seed=seed,
                 contrast=0.3)
    r = random.Random(seed + 3)
    for _ in range(2):
        n.set(r.randrange(16), r.randrange(16), TF.COB[3])
    n.set(r.randrange(16), r.randrange(16), TF.COB[0])
    return n


def basalt_tex(seed):
    """Black basalt grit: dark, low contrast, no crack line to mark the 16-px cell."""
    n = TF.K.tex(16, 16, [TF.COB[0], TF.COB[0], TF.COB[1], TF.COB[1], TF.F_OUT], scale=4, seed=seed,
                 contrast=0.3)
    r = random.Random(seed + 5)
    for _ in range(2):
        n.set(r.randrange(16), r.randrange(16), TF.COB[2])
    return n


TF.FLOORS['sand'] = sand_tex
TF.FLOORS['basalt'] = basalt_tex


# ---- outdoor kit (the Skerry isle and Hask): organic crags and stilt houses ----
# The fort kit paints one wall kind per room and fills everything off the floor
# with one mass; outdoors a room needs several. Specs may give
#   wall_zones=[(shape, kind)]: the faces inside the shape painted as that wall
#     kind (the room is painted once per kind and composited; walls 'columns',
#     'stilts' and 'reef' are added here);
#   mass_zones=[(shape, mass)] (kit): other mass textures ('hexbasalt',
#     'thatch', 'coralhead' added here); the kit's void_mass draws the
#     tileset's 'void' metatile (full mass cells) with the room's own mass.
def _periodic_voronoi(pts, size=16):
    """(owner, gap to the second nearest, second owner) per pixel of a size x size tile
    for jittered points, distances wrapped so the texture tiles."""
    out = []
    for y in range(size):
        row = []
        for x in range(size):
            d = sorted((min(abs(x + .5 - px), size - abs(x + .5 - px)) ** 2
                        + min(abs(y + .5 - py), size - abs(y + .5 - py)) ** 2, i) for i, (px, py) in enumerate(pts))
            row.append((d[0][1], math.sqrt(d[1][0]) - math.sqrt(d[0][0]), d[1][1]))
        out.append(row)
    return out


def hexbasalt_tex():
    """Basalt column tops seen from above: three big five- and six-sided heads
    per tile, close tones (no scale pattern), lit north-west edges, dark joints."""
    pts = [(4.0, 4.5), (12.5, 2.0), (9.5, 11.5), (1.5, 13.5)]
    tone = [1, 2, 1, 2]
    vor = _periodic_voronoi(pts)
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            i, gap, _ = vor[y][x]
            if gap < 0.7:
                c.set(x, y, TF.W_OUT)
                continue
            up = vor[(y - 1) % 16][x][1] < 0.7 or vor[y][(x - 1) % 16][1] < 0.7
            dn = vor[(y + 1) % 16][x][1] < 0.7 or vor[y][(x + 1) % 16][1] < 0.7
            t = tone[i]
            c.set(x, y, TF.GRAN[t + 1] if up else TF.GRAN[t - 1] if dn else TF.GRAN[t])
    return c


def thatch_tex():
    """A thatched roof from above: bleached reed in staggered courses, each
    course's butt ends lit, the shadow of the next course under it."""
    c = Canvas(16, 16)
    r = random.Random(81)
    for row in range(4):
        y0 = row * 4
        for x in range(16):
            ln = r.choice((0, 0, 1))
            for y in range(4):
                k = 2 if y == 0 else 1 if y < 3 else 0
                if (x * 7 + row * 3) % 5 == 0 and y < 3:
                    k -= 1
                c.set(x, y0 + y, (TF.CANVAS[0], TF.CANVAS[1], TF.CANVAS[2])[max(0, min(2, k + ln * (y == 0)))])
            if (x + row * 5) % 9 == 0:
                c.set(x, y0 + 3, TF.WOOD[1])
    return c


def coralhead_tex():
    """Dry coral heads crowded together seen from above (Hask's reef bank):
    rounded brain and branch heads, sun-bleached tops, dark gaps."""
    pts = [(4.0, 4.0), (12.5, 2.5), (9.0, 10.5), (1.5, 11.5), (14.5, 13.0)]
    vor = _periodic_voronoi(pts)
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            i, gap, _ = vor[y][x]
            if gap < 1.2:
                c.set(x, y, TF.GRAN[0] if gap < 0.6 else TF.GRAN[1])
                continue
            up = vor[(y - 1) % 16][x][1] < 2.0 and vor[(y - 1) % 16][x][0] != i or vor[(y - 1) % 16][x][1] < 1.2
            ridge = (x * 3 + y * 2 + i * 5) % 7 < 2 and i % 2 == 0     # brain-coral ridges
            c.set(x, y, TF.GRAN[5] if up else TF.GRAN[2] if ridge else TF.GRAN[4] if gap > 2.4 else TF.GRAN[3])
    return c


def _wrap(P_, fh):
    return TF._Wrap(P_, fh)


def columns_strip(w, seed, fh):
    """A basalt crag face: upright columns of uneven width, lit on their west
    sides, cut by fracture joints at odd heights; rounded column heads at the
    top, fire coral clinging near the foot, scree at the bottom."""
    P_ = 80
    r = random.Random(seed + 3)
    c = _wrap(P_, fh)
    x = 0
    while x < P_:
        cw = r.choice((5, 6, 6, 7, 8))
        if P_ - x - cw < 5:
            cw = P_ - x
        t = r.choice((1, 2, 2, 3))
        joints = sorted(r.sample(range(6, fh - 6), 2))
        head = r.randrange(0, 3)
        for yy in range(fh):
            for xx in range(x, x + cw):
                lx = xx - x
                if yy < head:
                    col = 0
                elif yy == head:
                    col = TF.GRAN[min(5, t + 3)] if 0 < lx < cw - 1 else TF.W_OUT
                elif lx == 0:
                    col = TF.W_OUT
                elif lx == 1:
                    col = TF.GRAN[min(5, t + 2)]
                elif lx == cw - 1:
                    col = TF.GRAN[max(0, t - 1)]
                else:
                    col = TF.GRAN[t] if (yy + lx * 3) % 7 else TF.GRAN[min(5, t + 1)]
                if yy in joints and lx > 0:
                    col = TF.W_OUT
                elif yy - 1 in joints and lx > 0:
                    col = TF.GRAN[min(5, t + 2)]
                if col:
                    c.set(xx, yy, col)
        x += cw
    for _ in range(P_ // 10):                          # fire coral at the foot
        cx, h = r.randrange(P_), r.randrange(4, 9)
        for k in range(h):
            yy = fh - 2 - k
            dx = int(round(math.sin(k * 0.9 + cx) * 1.2))
            c.set(cx + dx, yy, TF.BRICK[2 + (k % 2)])
            if k % 3 == 2:
                c.set(cx + dx + 1, yy, TF.BRICK[3]); c.set(cx + dx - 1, yy - 1, TF.BRICK[1])
    for x in range(P_):
        c.set(x, fh - 1, TF.W_OUT)
        if r.random() < 0.4:
            c.set(x, fh - 2, TF.GRAN[r.randrange(0, 2)])
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            v = c.px[y][x % P_]
            out.px[y][x] = v if v else TF.GRAN[3]
    return out


def stilts_strip(w, seed, fh):
    """A stilt house's front: a plank wall (weathered teal paint, grey board
    ends) over the dark space under the floor, its stilts and cross braces."""
    P_ = 64
    r = random.Random(seed + 5)
    c = _wrap(P_, fh)
    wall_h = fh - 13
    x = 0
    while x < P_:                                      # vertical boards
        bw = r.choice((3, 4, 4, 5))
        if P_ - x - bw < 3:
            bw = P_ - x
        teal = r.random() < 0.6
        for yy in range(wall_h):
            for xx in range(x, x + bw):
                lx = xx - x
                if teal:
                    col = TF.BRICK[2] if lx == 0 else TF.BRICK[1] if lx == bw - 1 else TF.BRICK[2 + ((yy * 5 + xx) % 9 == 0)]
                    if (yy * 3 + xx * 7) % 11 == 0:
                        col = TF.GRAN[3]                # paint flaked off
                else:
                    col = TF.GRAN[4] if lx == 0 else TF.GRAN[2] if lx == bw - 1 else TF.GRAN[3]
                c.set(xx, yy, col)
        c.set(x, 0, TF.GRAN[5])
        x += bw
    for xx in range(P_):
        c.set(xx, 0, TF.GRAN[5]); c.set(xx, 1, TF.W_OUT)
        c.set(xx, wall_h, TF.W_OUT); c.set(xx, wall_h + 1, TF.GRAN[4])   # the floor beam
        for yy in range(wall_h + 2, fh):
            c.set(xx, yy, TF.GRAN[0] if yy < fh - 3 or (xx + yy) % 2 else TF.W_OUT)
    for sx in range(4, P_, 16):                        # stilts and braces
        for yy in range(wall_h + 2, fh):
            c.set(sx, yy, TF.GRAN[4]); c.set(sx + 1, yy, TF.GRAN[2])
        for k in range(8):
            yy = wall_h + 3 + k * (fh - wall_h - 4) // 8
            c.set(sx + 2 + k, yy, TF.GRAN[2])
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_]
    return out


def reef_strip(w, seed, fh):
    """The coral bank's face: rounded heads stacked over one another, lit tops,
    undercut shadows, a band of dry weed at the foot."""
    P_ = 64
    r = random.Random(seed + 7)
    c = _wrap(P_, fh)
    for xx in range(P_):
        for yy in range(fh):
            c.set(xx, yy, TF.GRAN[1])
    for _ in range(26):
        cx, cy, rad = r.randrange(P_), r.randrange(2, fh - 4), r.uniform(3, 7)
        for yy in range(int(cy - rad), int(cy + rad) + 1):
            for dx in range(-int(rad), int(rad) + 1):
                d = math.hypot(dx, (yy - cy) * 1.3) / rad
                if d <= 1 and 0 <= yy < fh:
                    k = 5 if (yy - cy) < -rad * 0.5 else 4 if (yy - cy) < 0 else 3 if d < 0.8 else 2
                    if d > 0.9:
                        k = 1 if yy > cy else 0
                    c.set(cx + dx, yy, TF.GRAN[k])
    for xx in range(P_):
        c.set(xx, fh - 1, TF.W_OUT)
        if r.random() < 0.5:
            c.set(xx, fh - 2, TF.WMOSS[r.randrange(2)])
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_]
    return out


WALLS = {'columns': columns_strip, 'stilts': stilts_strip, 'reef': reef_strip}
TF.MASSES.update({'hexbasalt': hexbasalt_tex, 'thatch': thatch_tex, 'coralhead': coralhead_tex})


def coral_tex(seed):
    """Dry coral ground: pale coral sand, soft, one faint branch fragment (a
    strong glyph would repeat every 16 px and read as a grid)."""
    n = TF.K.tex(16, 16, [TF.COB[1], TF.COB[2], TF.COB[2], TF.COB[2], TF.COB[3]], scale=5, seed=seed, contrast=0.3)
    r = random.Random(seed + 9)
    x, y = r.randrange(16), r.randrange(16)
    dx = r.choice((-1, 1))
    for k in range(4):
        xx, yy = (x + k * dx) % 16, (y - k // 2) % 16
        n.set(xx, yy, TF.COB[3])
        if k % 2:
            n.set(xx, (yy + 1) % 16, TF.COB[1])
    return n


TF.FLOORS['coral'] = coral_tex


def _wall_strip_z(orig):
    def ws(w, seed, kind='brick', period=None, fh=TF.FH):
        if kind in WALLS:
            return WALLS[kind](w, seed, fh)
        return orig(w, seed, kind, period, fh=fh)
    return ws


def _paint_room_z(orig):
    """paint_room with wall_zones (one paint per wall kind, composited)."""
    def pr(spec):
        zones = spec.get('wall_zones')
        base = orig({k: v for k, v in spec.items() if k != 'wall_zones'})
        if not zones:
            return base
        W, Hh = spec['w'] * 16, spec['h'] * 16
        xs, ys = TF.grid(Hh, W)
        for (sh, kind) in zones:
            alt = orig({**{k: v for k, v in spec.items() if k != 'wall_zones'}, 'wall': kind})
            m = TF.shape_mask(sh, xs, ys) & (base['cls'] == 2)
            base['col'][m] = alt['col'][m]
        return base
    return pr

# Gale Rock Station: Admiralty work. Pale granite, whitewash with a navy band, tarred timber,
# navy and white cloth with the red of the service.
DRESS['gale'] = [
    # 1 ground: pale granite flags, rain-dark joints, puddle blue-grey
    H('#101216', '#2c3036', '#464c54', '#5e646c', '#787e86', '#9298a0', '#aeb4ba', '#3a4048',
      '#545a62', '#6e747c', '#2e4250', '#4e6a7a', '#3a3e44', '#62705a', '#d8dce0'),
    # 2 wall: whitewashed ashlar (granite slots) with navy-painted courses (brick slots)
    H('#0c0e12', '#2a2e36', '#4a505a', '#6e747e', '#949aa4', '#b8bec6', '#d8dce2', '#141e34',
      '#1e2c4a', '#2a3c62', '#3a5080', '#50689a', '#7c8088', '#4a5a3a', '#6a7a4a'),
    TF.PALS[2],
    # 4 wood: tarred timber, rope
    H('#0a0806', '#1c1612', '#2e241c', '#423428', '#584636', '#705a46', '#8a7258', '#7a7262',
      '#a49a82', '#ccc2a6', '#4a3020', '#76503a', '#36382a', '#56583c', '#ece2c8'),
    TF.PALS[4],
    # 6 cloth: navy, white, service red, gold braid
    H('#06080e', '#101a30', '#1a2a4a', '#28406a', '#3c5a8e', '#c0902e', '#e4bc5a', '#5a1414',
      '#8a2020', '#b83030', '#8a8c90', '#c8ccd2', '#eef0f2', '#303440', '#5a6070'),
]

# The Skerry Light's tower rooms (towers r1, style review S3): the same Varrin work as the isle, but
# seen by the fire inside it: basalt warmed red-brown by the lava light, ember in the joints near the
# channels, ring walls of upright basalt columns, fire-coral courses and arched windows glowing like
# the battle's forge. The isle keeps the grey daylight dressing above.
DRESS['skerry_tower'] = [
    # 1 ground: warm basalt flags; PUD slots are ember (glowing joints), MOSS a dull coal red
    H('#120a0e', '#22141a', '#2e1c1e', '#422826', '#58362e', '#704634', '#8c5c3e', '#36201e',
      '#4a2c26', '#603a2e', '#b04818', '#f08c30', '#1a1014', '#6a2a1c', '#f0d0a0'),
    # 2 wall: basalt columns (GRAN, violet-black to warm grey), fire-coral courses (BRICK),
    #    ember at the wall foot (WMOSS)
    H('#0c0608', '#1c1216', '#2c1e20', '#402c2a', '#583c34', '#744e40', '#946650', '#5a1c18',
      '#842a20', '#ac4028', '#d0603a', '#e88a5a', '#3a2420', '#a43c1a', '#e8782c'),
    TF.PALS[2],
    DRESS['skerry'][3],
    TF.PALS[4],
    DRESS['skerry'][5],
]


def ember_window(seed):
    """A tall arched window glowing with the forge light (the battle's windows): basalt jambs,
    the opening a flame gradient brightest at the sill."""
    c = TF.face_col(seed, 'brick')
    for y in range(3, 30):
        for x in range(2, 14):
            d = ((x - 7.5) / 5.5) ** 2 + ((y - 10) / 7) ** 2
            if (y >= 10 and abs(x - 7.5) <= 5.5) or d < 1:
                c.set(x, y, TF.GRAN[4] if x < 4 else TF.GRAN[1] if x > 11 else TF.W_OUT)
            d2 = ((x - 7.5) / 3.8) ** 2 + ((y - 11) / 6) ** 2
            if (y >= 11 and abs(x - 7.5) <= 3.8 and y < 28) or d2 < 1:
                t = (y - 5) / 23.0 + TF.K.bayer(x, y) * 0.25
                c.set(x, y, TF.FLAME[0] if t < 0.45 else TF.FLAME[1] if t < 0.8 else TF.FLAME[2])
        if 28 <= y < 30:
            for x in range(3, 13):
                c.set(x, y, TF.GRAN[5] if y == 28 else TF.GRAN[2])
    return TF.one_pal(TF.force_pal(c, 5), 5)


TF.FEATURES['ember_window'] = ember_window


def emberflags_tex(seed):
    """basaltflags with the lava light in its joints: the floor near a channel."""
    c = basaltflags_tex(seed)
    for y in range(16):
        for x in range(16):
            if c.px[y][x] == TF.F_OUT:
                c.set(x, y, TF.PUD[0] if (x * 3 + y * 5 + seed) % 4 else TF.PUD[1])
    return c


FLAME = TF.FLAME
CRUST = [P(1, 1), P(1, 2), P(1, 3), P(1, 4)]


def _np_canvas(arr):
    cv = Canvas(arr.shape[1], arr.shape[0])
    cv.px = arr.astype(int).tolist()
    return cv


def lava_decal(w, h, seed, mask_fn=None, cold=False):
    """A lava channel (w x h px) with crusted banks; cold=True: run cold."""
    rng = np.random.RandomState(seed)
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    # periodic texture (32 x 16 px) so the channel's 8x8 tiles repeat
    px, py = xs % 32, ys % 16
    n = np.zeros((h, w))
    for s, a in ((8, 1.0), (4, 0.5)):
        g = rng.rand(16 // s + 1, 32 // s + 1)
        g[-1, :] = g[0, :]; g[:, -1] = g[:, 0]
        n += a * g[(py / s).astype(int), (px / s).astype(int)]
    xs, ys = px, py
    out = np.zeros((h, w), int)
    m = np.ones((h, w), bool) if mask_fn is None else mask_fn(xs, ys)
    # wavy banks: a 32-px periodic wobble (same period as the texture, so tiles still repeat)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    if w >= h:
        along, across, size = xx, yy, h
    else:
        along, across, size = yy, xx, w
    wob = lambda ph: 2.6 + 1.6 * np.sin(along * 2 * np.pi / 32 + ph) + 0.8 * np.sin(along * 2 * np.pi / 16 + 2 * ph)
    lo, hi = wob(seed * 1.3), size - wob(seed * 2.1 + 1.7)
    m &= (across >= lo) & (across < hi)
    # (art r4) rounded end caps: the channel closes in a half-round at each end instead of being cut
    # square by the decal's rect
    L = w if w >= h else h
    r_ = max(2.0, size / 2 - 2.0)
    e = np.minimum(along, L - 1 - along)
    cap = e < r_
    m &= ~cap | (((r_ - e) / r_) ** 2 + ((across - (lo + hi) / 2) / np.maximum(1.0, (hi - lo) / 2)) ** 2 <= 1.0)
    # (art r3) the whole channel rect is drawn in palette 5, so no tile mixes palettes (a mixed tile fell
    # into the unify palette and the lava went to a flat yellow ribbon): a hot ramp from a white-yellow
    # core (the cycled flame slots) through ember and deep red to a black crust, crust islands riding it,
    # and the banks to the rect's edge warm basalt with the glow dithered onto them
    X_, SEAL_, EMB = P(5, 1), P(5, 11), TF.EMBER
    CR5 = [P(5, 1), P(5, 2), P(5, 3), P(5, 9)]
    rect = np.ones((h, w), bool) if mask_fn is None else mask_fn(xs, ys)
    inside = m
    dist = np.minimum(across - lo, hi - across)                 # px from the nearer bank
    half = np.maximum(1.0, (hi - lo) / 2)
    bank = rect & ~inside
    gap = np.where(across < lo, lo - across, across - hi)       # px out from the bank, on the bank side
    out[bank] = CR5[0]
    out[bank & (n > 0.85)] = CR5[1]
    near = bank & (gap < 3) & (not cold)                         # (cold: no glow dithered onto the banks)
    out[near & ((xx.astype(int) + yy.astype(int)) % 2 == 0)] = SEAL_
    out[near & (gap < 1.5) & ((xx.astype(int) + yy.astype(int)) % 2 == 1)] = CR5[2]
    if cold:
        # (art r4: the tone blocks read as a red/black checker) dark set rock, a softly dithered second
        # tone, and a few hair cracks still glowing deep red, ember only where two cracks meet
        out[inside] = CR5[0]
        out[inside & (n > 1.3)] = CR5[1]
        c1 = np.abs(np.sin(xs * 2 * np.pi / 32 + 0.8 * np.sin(xs * 2 * np.pi / 16)) * 2.5 + 4 * (n - 0.75) - (ys - 8)) < 0.5
        c2 = (np.abs((xs % 32) - 20 - 2 * np.sin(ys * 2 * np.pi / 16)) < 0.5) & (np.abs(ys - 8) < 4)
        cr = inside & (c1 | c2) & (dist > 1.5)
        out[cr] = SEAL_
        out[inside & c1 & c2 & (dist > 1.5)] = EMB
    else:
        flow = np.sin(xs * 2 * np.pi / 32 + n * 4.0) + np.cos(ys * 2 * np.pi / 16 - n * 3.0)
        k = np.clip(((flow + 2) / 4 * 3 + n * 0.6).astype(int), 0, 2)
        core = inside & (dist > half * 0.45)
        out[inside] = SEAL_
        out[inside & (dist > half * 0.22)] = EMB
        out[core] = np.array(FLAME)[k][core]
        out[inside & (dist <= half * 0.22) & ((xx.astype(int) + yy.astype(int)) % 2 == 0) & (dist > 1.2)] = EMB
        # crust islands riding the flow: two per 32 px of channel (the texture's period, so tiles repeat)
        rf = np.random.RandomState(seed + 7)
        for _ in range(2):
            fa, fc = rf.uniform(0, 32), rf.uniform(0.3, 0.7)
            fr = rf.uniform(2.2, 3.6)
            da = ((along - fa + 16) % 32) - 16
            dc = across - (lo + (hi - lo) * fc)
            dd = (da / fr) ** 2 + (dc / (fr * 0.6)) ** 2
            floe = inside & (dd < 1) & (dist > 1.5)
            out[floe] = CR5[1]
            out[floe & (dd < 0.45)] = CR5[0]
            out[floe & (dc < -fr * 0.3) & (dd > 0.4)] = CR5[2]
            out[inside & (dd >= 1) & (dd < 1.6) & (dist > 1.5)] = EMB
    out[inside & (dist < 1.2)] = CR5[1]                      # the crust lip at the bank
    out[inside & (dist < 0.6)] = X_
    return _np_canvas(out)


def steam_decal(w, h, seed):
    rng = random.Random(seed)
    out = np.zeros((h, w), int)
    for _ in range(w * h // 9):
        x, y = rng.randrange(w), rng.randrange(h)
        out[y, x] = rng.choice((P(1, 15), P(1, 14), P(5, 15)))
    for x in range(0, w, 6):                      # the vent mouths
        out[h - 2:h, x:x + 3] = CRUST[0]
    return _np_canvas(out)


def steam_column(w, h, seed):
    """A vent firing straight up: a dense white plume over a hot vent mouth at the foot, thinning
    and widening as it rises (taller than its cell so it reads from across the hall)."""
    rng = random.Random(seed)
    out = np.zeros((h, w), int)
    cx = w / 2
    for y in range(h):
        t = 1 - y / max(1, h - 1)                      # 0 at the foot, 1 at the top
        half = w * (0.22 + 0.26 * t)
        dens = 0.85 - 0.6 * t
        for x in range(w):
            if abs(x + 0.5 - cx) < half and rng.random() < dens:
                out[y, x] = P(1, 15) if rng.random() < 0.6 else P(1, 14)
    out[h - 3:h, int(cx - w * 0.3):int(cx + w * 0.3)] = P(5, 15)      # the vent mouth, glowing
    out[h - 1, int(cx - w * 0.3):int(cx + w * 0.3)] = CRUST[0]
    return _np_canvas(out)


def vent_grate(w, h):
    """A shut steam vent: a dark iron grate where a jet fired, a wisp of condensation (transparent
    elsewhere, so the steps or flags show through)."""
    out = np.zeros((h, w), int)
    for x in range(1, w - 1, 6):                   # the vent mouths, shut: iron slats
        out[h - 4:h - 1, x:x + 4] = TF.IRON[1]
        out[h - 4, x:x + 4] = TF.IRON[3]
        out[h - 1, x:x + 4] = TF.I_OUT
    rng = random.Random(w * 7 + h)
    for _ in range(w * h // 40):                   # a last breath of steam
        out[rng.randrange(0, max(1, h - 5)), rng.randrange(w)] = P(1, 14)
    return _np_canvas(out)


def valve_decal(seed=0, turned=False):
    c = Canvas(16, 16)
    c.rect(7, 9, 2, 6, TF.IRON[1])                 # post
    c.rect(5, 14, 6, 2, TF.IRON[0])
    cx, cy = 8, 7
    for a in range(0, 360, 12):
        x = cx + 5.5 * math.cos(math.radians(a)); y = cy + 5.5 * math.sin(math.radians(a)) * 0.8
        c.set(int(round(x)), int(round(y)), TF.BRASS[2] if a < 180 else TF.BRASS[1])
    off = 45 if turned else 0
    for a in (0, 90, 180, 270):
        for r in range(1, 5):
            x = cx + r * math.cos(math.radians(a + off)); y = cy + r * math.sin(math.radians(a + off)) * 0.8
            c.set(int(round(x)), int(round(y)), TF.BRASS[3])
    c.set(cx, cy, TF.BRASS[0])
    c.outline(TF.I_OUT)
    return c


def dais_decal(r=20):
    w = h = 2 * r + 4
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    d = np.hypot(xs - w / 2, (ys - h / 2) * 1.25)
    out = np.zeros((h, w), int)
    out[d <= r] = TF.BRASS[1]
    out[d <= r - 2] = TF.FLAG[1]
    out[(d <= r - 2) & (d > r - 4)] = TF.BRASS[2]
    out[d <= 6] = TF.BRASS[3]
    out[(d > r - 1) & (d <= r)] = TF.X_OUT
    return _np_canvas(out)


def names_decal(w, h, seed):
    """The lamp-room steps cut with names (art round: real treads): each 8-px
    step a lit nosing, a worn tread with short carved strokes (the names), a
    shadowed riser; dark cheek stones close both ends so the flight sits in
    the floor instead of hovering over it."""
    rng = random.Random(seed)
    out = np.zeros((h, w), int)
    for y in range(0, h, 8):
        out[y:y + 8, :] = TF.COB[3]
        out[y, :] = TF.PALE                              # the nosing, lit
        out[y + 1, :] = TF.COB[4]
        out[y + 6, :] = TF.COB[1]                        # the riser below, in shade
        out[y + 7, :] = TF.F_OUT
        x = rng.randrange(6, 10)
        while x < w - 10:                                # names: short carved words
            ln = rng.randrange(5, 12)
            yy = y + 3 + rng.randrange(2)
            for k in range(ln):
                if rng.random() < 0.8:
                    out[yy, x + k] = TF.F_OUT
                    if rng.random() < 0.3:
                        out[yy - 1, x + k] = TF.COB[1]
            x += ln + rng.randrange(4, 8)
        for k in range(8):                               # worn hollow in the middle of each tread
            if rng.random() < 0.5:
                out[y + 2 + k % 3, w // 2 - 12 + rng.randrange(24)] = TF.COB[2]
    out[:, :4] = TF.COB[0]; out[:, 4] = TF.F_OUT         # cheek stones
    out[:, -4:] = TF.COB[0]; out[:, -5] = TF.F_OUT
    out[::8, :5] = TF.COB[2]; out[::8, -5:] = TF.COB[2]
    return _np_canvas(out)


def _octagon(cx, cy, rx, ry, k=0.5):
    """An octagonal floor round the ellipse (cx, cy, rx, ry): chamfered corners at k of each radius,
    so it holds every point of the ellipse (art r3 P2, rooms that aren't the oval drum)."""
    return ('poly', [(cx + rx * a, cy + ry * b) for (a, b) in
                     ((-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k), (-1, -k))])


def wind_decal(w, h, seed, east=True, period=96, ink=None, rail=False, shade=False):
    """A draught across a hall (art r3 P2: it read as water ripples): a few long white gust strokes,
    each a solid head that curls up at the leading end and a broken, fading tail behind it, so the
    eye reads the direction of the wind. The pattern repeats every `period` px (a multiple of 16)
    so the band costs few tiles. ink = (head, tail) colours in the floor's palette (a tile that mixes
    palettes greys out); rail = an iron gutter along the band's foot (gale_1: where two draughts meet);
    shade = a dark dither over the whole band (gale_1's upper draught reads as its own lane)."""
    rng = random.Random(seed)
    HD, TL = ink or (P(1, 15), P(1, 14))
    tile = np.zeros((h, period), int)
    rows = list(range(5, h - 5, 9))
    rng.shuffle(rows)
    for n, y in enumerate(sorted(rows[:max(2, h // 12)])):
        head = (rng.randrange(period) + n * 17) % period          # the leading end, east
        ln = rng.randrange(26, 38)
        for k in range(ln):                                       # k = 0 at the head, ln-1 at the tail
            x = (head - k) % period
            yy = y + (1 if k > ln * 0.6 and (k // 5) % 2 else 0)  # the tail wavers a little
            if k < ln * 0.35:
                tile[yy, x] = HD
                if k < ln * 0.2:
                    tile[yy + 1, x] = TL
            elif k < ln * 0.7:
                tile[yy, x] = TL if k % 4 else 0
            elif k % 3 == 0:
                tile[yy, x] = TL
        for k, dy in enumerate((-1, -2, -3, -3)):                 # the curl at the head
            tile[y + dy, (head + (1 if k < 2 else 0) - (1 if k == 3 else 0)) % period] = HD
    if shade:
        yy, xx = np.mgrid[0:h, 0:period]
        tile[(tile == 0) & ((xx + 2 * yy) % 4 == 0)] = P(1, 2)
    if rail:
        tile[h - 3, :] = P(1, 5)
        tile[h - 2, :] = P(1, 2)
        tile[h - 1, :] = P(1, 1)
        tile[h - 3:h - 1, 6::12] = P(1, 7)               # rivets
    if not east:
        tile = tile[:, ::-1].copy()
    reps = -(-w // period)
    out = np.tile(tile, (1, reps))[:, :w]
    return _np_canvas(out)


def lever_decal(seed=0, thrown=False, grip=None):
    """A shutter lever: an iron quadrant on a post, the handle up or thrown down."""
    c = Canvas(16, 24)
    c.rect(6, 12, 4, 10, TF.IRON[1])                 # post
    c.rect(4, 21, 8, 3, TF.IRON[0])
    for a in range(200, 341, 10):                    # quadrant
        x = 8 + 6 * math.cos(math.radians(a)); y = 13 + 6 * math.sin(math.radians(a))
        c.set(int(round(x)), int(round(y)), TF.BRASS[1])
    ang = 300 if not thrown else 240
    for r in range(1, 10):
        x = 8 + r * math.cos(math.radians(ang)); y = 13 + r * math.sin(math.radians(ang))
        c.set(int(round(x)), int(round(y)), TF.IRON[4])
        c.set(int(round(x)) + 1, int(round(y)), TF.IRON[2])
    x = 8 + 10 * math.cos(math.radians(ang)); y = 13 + 10 * math.sin(math.radians(ang))
    c.rect(int(round(x)) - 1, int(round(y)) - 1, 3, 3, grip if grip is not None else TF.P(6, 10))   # grip (red)
    c.outline(TF.I_OUT)
    return c


def vane_decal(w, h, seed):
    """The wind-vane housing: a brass drum and iron vanes, seen from above."""
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    out = np.zeros((h, w), int)
    cx, cy = w / 2, h / 2
    d = np.hypot((xs - cx) / (w / 2 - 2), (ys - cy) / (h / 2 - 2))
    out[d <= 1.0] = TF.IRON[1]
    ang = np.arctan2(ys - cy, xs - cx)
    vanes = (np.cos(ang * 6) > 0.6) & (d <= 0.95) & (d > 0.3)
    out[vanes] = TF.IRON[4]
    out[(d <= 0.32)] = TF.BRASS[2]
    out[(d <= 0.18)] = TF.BRASS[3]
    out[(d > 0.92) & (d <= 1.0)] = TF.I_OUT
    return _np_canvas(out)


def telescope_decal():
    """The station telescope on its tripod, pointed out over the parapet."""
    c = Canvas(24, 24)
    for k in range(16):                              # tube, rising to the upper right
        x, y = 4 + k, 16 - k * 0.6
        c.rect(int(x), int(y), 2, 3, TF.BRASS[1 + (k % 3 == 0)])
    c.rect(19, 5, 3, 4, TF.BRASS[3])                 # objective
    for (x0, x1) in ((10, 6), (10, 14), (10, 10)):  # tripod legs
        for t in range(9):
            c.set(int(x0 + (x1 - x0) * t / 8), 13 + t, TF.WOOD[1])
    c.outline(TF.I_OUT)
    return c


def smooth_outline(pts, seed, wob=5.0, per=6, closed=True):
    """A closed (or open) Catmull-Rom curve through cell points, sampled per
    segment and nudged by smooth noise (px): an organic coast, no facets."""
    r = random.Random(seed)
    P_ = [(C(x), C(y)) for x, y in pts]
    n = len(P_)
    out = []
    ph = [r.uniform(0, 6.283) for _ in range(3)]
    segs = n if closed else n - 1
    for i in range(segs):
        p0, p1, p2, p3 = P_[(i - 1) % n], P_[i], P_[(i + 1) % n], P_[(i + 2) % n]
        if not closed:
            p0 = P_[max(i - 1, 0)]; p3 = P_[min(i + 2, n - 1)]
        for k in range(per):
            u = k / per
            pt = [0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                         + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)]
            t = (i + u) / segs * 6.283
            d = wob * (0.6 * math.sin(3 * t + ph[0]) + 0.3 * math.sin(7 * t + ph[1]) + 0.2 * math.sin(13 * t + ph[2]))
            out.append((pt[0] + d * 0.7, pt[1] + d * 0.5))
    if not closed:
        out.append(P_[-1])
    return out


def vent_decal(seed, w=20, h=26):
    """A steam vent: a crusted hole in the basalt, its warm lip, and a plume of
    steam rising and thinning (dithered) above it."""
    rng = random.Random(seed)
    out = np.zeros((h, w), int)
    cx = w // 2
    for y in range(h - 6):                         # the plume: widening, thinning upward
        t = 1 - y / (h - 6)
        half = 2 + (1 - t) * (w / 2 - 3)
        sway = math.sin(y * 0.35 + seed) * 2.0 * (1 - t)
        for x in range(w):
            dx = abs(x - cx - sway)
            if dx <= half and rng.random() < 0.15 + 0.55 * t * (1 - dx / (half + 1)):
                out[y, x] = P(1, 15) if rng.random() < 0.6 else P(1, 14)
    for y in range(h - 6, h):                       # the hole and its crust
        for x in range(w):
            e = math.hypot((x - cx) / 6.0, (y - (h - 3)) / 2.6)
            if e <= 1:
                out[y, x] = CRUST[0] if e < 0.55 else CRUST[2] if y < h - 3 else CRUST[1]
            elif e <= 1.25:
                out[y, x] = P(1, 13)
    return _np_canvas(out)


# ---- the Skerry tower's furniture (art round, Ch6 review r1 item 4/5) ----
def basaltflags_tex(seed):
    """Tower floors: big irregular basalt flags (a wrapped Voronoi: no brick
    lattice, no 16-px light patch), dark joints, each flag its own tone."""
    r = random.Random(seed)
    pts = [(4 + r.uniform(-1, 1), 4 + r.uniform(-1, 1)), (12 + r.uniform(-1, 1), 2 + r.uniform(-1, 1)),
           (8 + r.uniform(-1, 1), 11 + r.uniform(-1, 1)), (15 + r.uniform(-0.5, 0.5), 12 + r.uniform(-1, 1))]
    tone = [r.choice((1, 2, 2, 3)) for _ in pts]
    vor = _periodic_voronoi(pts)
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            i, gap, _ = vor[y][x]
            if gap < 0.8:
                c.set(x, y, TF.F_OUT)
                continue
            up = vor[(y - 1) % 16][x][1] < 0.8 or vor[y][(x - 1) % 16][1] < 0.8
            t = tone[i]
            c.set(x, y, TF.COB[min(4, t + 1)] if up else TF.COB[t] if (x * 5 + y * 3 + i) % 11 else TF.COB[max(0, t - 1)])
    return c


TF.FLOORS['basaltflags'] = basaltflags_tex
TF.FLOORS['emberflags'] = emberflags_tex


def fire_coral(seed, w=22, h=20):
    """A clump of fire coral seen from above and in front: forked red branches
    with orange tips, a dark root (fire palette: seal red, ember, dark brass)."""
    import fort_dress as D
    r = random.Random(seed)
    cv = Canvas(w, h)
    base = (w // 2, h - 2)
    for k in range(r.randrange(4, 7)):
        a = -math.pi / 2 + r.uniform(-1.0, 1.0)
        x, y = base
        ln = r.uniform(h * 0.45, h * 0.85)
        for s in range(int(ln)):
            x += math.cos(a); y += math.sin(a)
            a += r.uniform(-0.25, 0.25)
            cv.set(int(round(x)), int(round(y)), TF.SEAL if s < ln * 0.7 else TF.EMBER)
            cv.set(int(round(x)) + 1, int(round(y)), TF.BRASS[0] if s < ln * 0.3 else TF.SEAL)
            if s > 3 and r.random() < 0.18:                    # a fork
                bx, by, ba = x, y, a + r.choice((-0.7, 0.7))
                for t in range(r.randrange(2, 5)):
                    bx += math.cos(ba); by += math.sin(ba)
                    cv.set(int(round(bx)), int(round(by)), TF.EMBER if t > 1 else TF.SEAL)
    cv.rect(base[0] - 3, base[1] - 1, 7, 2, TF.BRASS[0])
    return D.Piece(cv, block=(base[0] - 4, h - 6, base[0] + 5, h), sh=2, out=TF.X_OUT)


def slag_heap(seed, w=24, h=12):
    """A heap of cooled slag: black clinker lumps, a lit rim on each."""
    import fort_dress as D
    r = random.Random(seed)
    cv = Canvas(w, h)
    for _ in range(9):
        cx, cy = r.uniform(4, w - 4), r.uniform(4, h - 3)
        rx, ry = r.uniform(2.5, 5), r.uniform(2, 3.5)
        cv.ellipse(cx, cy, rx, ry, CRUST[1])
        cv.ellipse(cx - 0.6, cy - 0.8, rx * 0.6, ry * 0.5, CRUST[2])
        cv.set(int(cx - rx * 0.5), int(cy - ry * 0.6), CRUST[3])
    return D.Piece(cv, block=(2, h // 2, w - 2, h), sh=2, out=TF.F_OUT)


def pipe_run(pts, seed=0):
    """Iron steam pipe along a polyline of (x, y) px points, flanged at the
    joints; flat (walk over it), so the valves read as machines."""
    import fort_dress as D
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = min(xs) - 4, min(ys) - 4
    cv = Canvas(max(xs) - x0 + 5, max(ys) - y0 + 5)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        for k in range(n + 1):
            x = ax + (bx - ax) * k // max(n, 1) - x0
            y = ay + (by - ay) * k // max(n, 1) - y0
            if ay == by:
                cv.set(x, y - 1, TF.IRON[4]); cv.set(x, y, TF.IRON[2]); cv.set(x, y + 1, TF.IRON[0])
            else:
                cv.set(x - 1, y, TF.IRON[4]); cv.set(x, y, TF.IRON[2]); cv.set(x + 1, y, TF.IRON[0])
    for (x, y) in pts:
        cv.rect(x - x0 - 2, y - y0 - 2, 5, 5, TF.IRON[3]); cv.set(x - x0 - 1, y - y0 - 1, TF.IRON[5])
    return (x0, y0, D.Piece(cv, flat=True))


def great_lamp(kind='coral', seed=0):
    """The lamp room's great lens (64 x 76 px): a beehive of Fresnel rings in
    a brass cage on a pedestal, the socket for the shard at its heart.
    kind 'coral': fire coral grown up the cage and over the lens (Skerry, the
    Matron's nest); 'clear': every pane whole and polished (Gale);
    'reed': bound with reed and peat-stained (Mire)."""
    import fort_dress as D
    r = random.Random(seed)
    w, h = 64, 76
    cv = Canvas(w, h)
    cx = w / 2
    # pedestal and floor ring
    cv.ellipse(cx, h - 7, 26, 6, TF.BRASS[0]); cv.ellipse(cx, h - 8, 24, 5, TF.BRASS[1])
    cv.rect(int(cx) - 12, h - 20, 24, 12, TF.BRASS[1]); cv.vline(int(cx) - 12, h - 20, 12, TF.BRASS[3])
    cv.hline(int(cx) - 12, h - 20, 24, TF.BRASS[3]); cv.vline(int(cx) + 11, h - 20, 12, TF.BRASS[0])
    # the lens: stacked Fresnel rings, a beehive narrowing up
    top, bot = 8, h - 22
    for y in range(top, bot):
        t = (y - top) / (bot - top)
        half = 10 + 14 * math.sin(math.pi * min(1.0, t * 0.85 + 0.15))
        for x in range(int(cx - half), int(cx + half) + 1):
            u = (x - cx) / half
            band = (y - top) % 6
            col = TF.GLASS[1] if band == 0 else TF.GLASS[0] if (band in (1, 2) and u < 0.3) else TF.GLASS[1]
            if kind == 'clear' and band in (1, 2) and u < -0.2:
                col = TF.CREAM
            if kind == 'reed' and band == 5:
                col = TF.BRASS[0]
            cv.set(x, y, col)
        cv.set(int(cx - half), y, TF.BRASS[2]); cv.set(int(cx + half), y, TF.BRASS[0])
    # the socket at the heart (dark: the shard is gone)
    cv.ellipse(cx, (top + bot) / 2 + 2, 4, 3, TF.X_OUT); cv.ellipse(cx - 0.5, (top + bot) / 2 + 1.5, 2, 1.5, TF.BRASS[3])
    # the cage: brass uprights and hoops over the lens, a cap and finial
    for k in range(-3, 4):
        x = int(cx + k * 7.2)
        for y in range(top - 2, bot + 2):
            if cv.get(x, y) != 0 or abs(k) < 3:
                cv.set(x, y, TF.BRASS[3] if k < 0 else TF.BRASS[2] if k == 0 else TF.BRASS[1])
    for y in (top + 4, (top + bot) // 2, bot - 2):
        for x in range(w):
            if cv.get(x, y) in (TF.GLASS[0], TF.GLASS[1], TF.CREAM):
                cv.set(x, y, TF.BRASS[2])
    cv.ellipse(cx, top - 2, 12, 4, TF.BRASS[1]); cv.ellipse(cx, top - 3, 10, 3, TF.BRASS[2])
    cv.vline(int(cx), 0, top - 4, TF.BRASS[3]); cv.set(int(cx), 0, TF.CREAM)
    if kind == 'coral':                     # fire coral up the cage and over the lens
        for k in range(7):
            x, y = r.uniform(cx - 26, cx + 26), r.uniform(bot - 6, h - 10)
            a = -math.pi / 2 + r.uniform(-0.5, 0.5)
            for s in range(r.randrange(14, 40)):
                x += math.cos(a) * 0.9; y += math.sin(a) * 0.9
                a += r.uniform(-0.35, 0.35)
                if 0 <= x < w and 0 <= y < h:
                    cv.set(int(x), int(y), TF.SEAL if s % 5 else TF.EMBER)
                    cv.set(int(x) + 1, int(y), TF.BRASS[0])
                if r.random() < 0.08:
                    for t in range(3):
                        cv.set(int(x) - t, int(y) - t, TF.EMBER)
    elif kind == 'reed':
        for y in range(bot - 10, bot + 4, 3):
            for x in range(int(cx - 26), int(cx + 27)):
                if cv.get(x, y) != 0 and (x + y) % 4:
                    cv.set(x, y, TF.BRASS[0])
    return D.Piece(cv, block=(4, h - 14, w - 4, h), sh=5, out=TF.X_OUT)


def lamp_decal(kind='coral', seed=0):
    """The great lens as a dress Piece (see great_lamp): 'coral' Skerry, 'clear' Gale, 'mire' Mire."""
    return great_lamp({'mire': 'reed'}.get(kind, kind), seed)


def tower_shaft(cx, cy, rx, ry, fh, top=0, bands=True, windows=(), style='plain'):
    """A lighthouse's round shaft rising out of the top of the map: the
    drum's masonry continued straight up from the top of its wall face to the
    map's top edge (a flat dark drum top read as a pit). Lit on the west,
    shaded on the east as a cylinder; courses of blocks every 8 px, offset each
    course, repeating every 16 px down, so the tall shaft costs a column of
    tiles per cell across, not per cell. bands: a fire-coral (brick slots)
    course every 16 px. windows: (x offset from cx, y) slit windows.
    style: 'plain'; 'ember' (Skerry: dark basalt in long low courses, the slits
    glowing ember with a warm spill on the stone below them); 'rime' (Rime: a
    frost crust on every course's top, icicles under each band of 16 px, the
    shaded east side rimed paler). Ch5-6 field art r1 asked the two isle towers
    not to be one cylinder recoloured.
    Returns (x0, y0, canvas) for the room's decals."""
    x0 = int(cx - rx)
    w = int(rx * 2) + 1
    yb = [int(cy + ry * math.sqrt(max(0.0, 1 - ((x0 + i - cx) / rx) ** 2)) - fh + 3) for i in range(w)]
    h = max(yb) - top + 1
    cv = Canvas(w, h)
    for i in range(w):
        u = (x0 + i - cx) / rx                               # -1 west .. 1 east
        shade = 4 if u < -0.55 else 3 if u < 0.05 else 2 if u < 0.6 else 1
        if style == 'ember':
            shade = max(0, shade - 1)                        # basalt: a step darker all round
        for y in range(top, yb[i]):
            yy = y % 16
            course = yy // 8
            off = 0 if course else 5
            jm = 17 if style == 'ember' else 11              # basalt: long blocks
            joint = (x0 + i + off) % jm == 0
            if yy % 8 == 7:
                c = TF.W_OUT
            elif joint:
                c = TF.GRAN[max(0, shade - 2)]
            elif bands and course == 1 and 2 <= yy % 8 <= 4:
                c = TF.BRICK[max(0, min(4, shade))]
            else:
                c = TF.GRAN[shade + (1 if yy % 8 == 0 else 0)]
            if style == 'rime':
                k16 = yy % 16
                ln = 2 + ((x0 + i) * 7) % 5                  # this column's icicle length (2-6)
                ic = (x0 + i) % 3 == 0
                if yy % 8 == 0 and (x0 + i * 3 + course) % 5:
                    c = TF.GRAN[5]                           # the frost crust on each course
                elif k16 in (7, 8):
                    c = TF.GRAN[5]                           # a snow ledge every 16 px
                elif 9 <= k16 < 9 + ln and ic:
                    c = TF.GRAN[5] if k16 < 9 + ln - 1 else TF.GRAN[4]   # an icicle, its tip a step down
                elif 9 <= k16 < 9 + ln and (x0 + i - 1) % 3 == 0 and 2 + ((x0 + i - 1) * 7) % 5 > k16 - 9:
                    c = TF.GRAN[0]                           # its shadow on the stone
                elif u > 0.6 and (i + y) % 3 == 0:
                    c = TF.GRAN[2]                           # rime greys the shaded side
            if i < 1 or i >= w - 1:
                c = TF.W_OUT
            cv.set(i, y - top, c)
    for (dx, wy) in windows:
        wx = int(rx + dx)
        if style == 'ember':
            for yy in range(wy + 6, wy + 14):                # the glow spilling down the stone
                for xx in range(wx - 3 + (yy - wy - 6) // 3, wx + 4 - (yy - wy - 6) // 3):
                    if 0 <= xx < w and (xx + yy) % 2 == 0 and cv.get(xx, yy - top) not in (0, TF.W_OUT):
                        cv.set(xx, yy - top, TF.BRICK[2])
            cv.rect(wx - 2, wy - 6, 5, 12, TF.W_OUT); cv.rect(wx - 1, wy - 5, 3, 10, TF.BRICK[3])
            cv.rect(wx, wy - 3, 1, 6, TF.BRICK[4])
            continue
        cv.rect(wx - 2, wy - 6, 5, 12, TF.W_OUT); cv.rect(wx - 1, wy - 5, 3, 10, TF.GRAN[0])
        cv.set(wx - 1, wy - 5, TF.GRAN[2])
    return x0, top, cv


def spire_roof(w, h, seed=0):
    """A turret's conical slate roof seen from the south: a cone from a finial
    down to a curved eave, lit on the west, courses of slate in arcs."""
    cv = Canvas(w, h)
    cx = (w - 1) / 2
    base = h - 5                                         # the eave's lowest point (the arc's middle)
    for y in range(h):
        for x in range(w):
            t_ = y / base if base else 1
            half = (w / 2 - 1) * min(1.0, t_)
            if abs(x - cx) > half:
                continue
            arc = base + 4 * (1 - ((x - cx) / (w / 2)) ** 2)  # the eave curves towards us in the middle
            if y > arc:
                continue
            u = (x - cx) / max(1.0, half)                 # -1 west .. 1 east
            t = 4 if u < -0.45 else 3 if u < 0.1 else 2 if u < 0.6 else 1
            if (y + int(abs(x - cx) * 0.4)) % 4 == 3:
                t -= 1                                    # the slate courses, arcing down at the sides
            if y >= arc - 1:
                t = 0
            cv.set(x, y, TF.IRON[max(0, min(5, t))])
    cv.vline(int(cx), 0, 4, TF.IRON[5]); cv.set(int(cx) - 1, 3, TF.IRON[4]); cv.set(int(cx) + 1, 3, TF.IRON[2])
    cv.outline(TF.I_OUT)
    return cv


def thatch_patch(w, h, seed=0):
    """New reed sewn into an old thatch roof: a paler, fresher block with its
    courses out of step with the roof round it and a dark stitched border, so
    the longhouses don't all read as one stamp (ch5-6 field art r1)."""
    r = random.Random(seed)
    cv = Canvas(w, h)
    ramp = [TF.WOOD[1], TF.WOOD[2], TF.CANVAS[0], TF.CANVAS[1], TF.CANVAS[2], TF.LINEN]
    for y in range(h):
        for x in range(w):
            t = 4 if (y + 1) % 3 else 3
            if r.random() < 0.15:
                t -= 1
            if x in (0, w - 1) or y in (0, h - 1):
                t = 1 if (x + y) % 2 else 2              # the stitching
            cv.set(x, y, ramp[t])
    return cv


def smoke_hole(seed=0):
    """A smoke hole cut by the ridge: a dark vent under a little reed hood."""
    cv = Canvas(8, 6)
    cv.hline(1, 0, 6, TF.CANVAS[1]); cv.hline(0, 1, 8, TF.CANVAS[0])
    cv.rect(2, 2, 4, 3, TF.WOOD[0]); cv.hline(2, 5, 4, TF.WOOD[1])
    return cv


def cone_roof(rx, ry, below, seed=0):
    """The round house's roof: a cone of thatch seen from the south and above,
    reed running down from the apex, courses in rings, the light on the upper
    left, a bound finial at the top. The canvas is the ellipse's upper part
    down to `below` px under its centre (the eave over the wall face)."""
    r = random.Random(seed)
    w, h = int(rx * 2) + 1, int(ry + below) + 1
    cx, cy = rx, ry
    ax, ay = cx, cy - ry * 0.35                     # the apex, above the middle
    cv = Canvas(w, h)
    ramp = [TF.WOOD[1], TF.WOOD[2], TF.CANVAS[0], TF.CANVAS[1], TF.CANVAS[2], TF.LINEN]
    jit = [r.choice((0, 0, 1, -1)) for _ in range(64)]
    for y in range(h):
        for x in range(w):
            e = math.hypot((x - cx) / rx, (y - cy) / ry)
            if e > 1:
                continue
            ang = math.atan2(y - ay, x - ax)
            dist = math.hypot((x - ax) / rx, (y - ay) / ry)
            lit = -math.cos(ang - math.radians(-135))       # facing upper left = 1
            t = 3 + (1 if lit > 0.35 else -1 if lit < -0.45 else 0)
            if jit[int((ang + math.pi) / (2 * math.pi) * 64) % 64] < 0 and dist > 0.25:
                t -= 1                                       # reed bundles, running down from the apex
            if int(dist * 9) % 3 == 2 and (x + y) % 2:
                t -= 1                                       # the ring courses, soft
            if e > 0.93:
                t = 0 if y > cy else 1                       # the eave's edge
            cv.set(x, y, ramp[max(0, min(5, t))])
    for k in range(4):                                       # the finial: a bound top knot
        cv.hline(int(ax) - 2 + k // 2, int(ay) - 3 + k, 5 - k, ramp[5 - k])
    cv.outline(TF.D_OUT)
    return cv


def rooms():
    import fort_dress as D
    R = {}
    # ---- Hask: the Varrin stilt town on the dry coral ----
    # outdoor kit: stilt longhouses (plank fronts over their stilts, thatched
    # roofs from above) on dry coral; the reef bank behind the town is a ridge
    # of coral heads with an organic edge, not a straight wall
    # (art: the round-cornered houses read as tubs; square-cornered longhouses with gable thatch now)
    longs = [(C(3), C(5), C(11), C(10.5)), (C(14), C(4), C(24), C(9.5)), (C(27), C(5), C(34), C(10.5)),
             (C(36), C(8), C(42), C(13)), (C(4), C(17), C(10), C(21.5)), (C(30), C(18), C(37), C(22.5))]
    houses = [('rrect', x0, y0, x1, y1, 5) for (x0, y0, x1, y1) in longs] + [('ell', C(20), C(18), C(4.5), C(3.2))]
    roofs = [(x0 - 3, y0 - 3, TF.gable_roof(x1 - x0 + 6, int(y1 - 32 - y0 + 6), 'thatch', 61, ridge=17,
                                             ox=x0 - 3))
             for k, (x0, y0, x1, y1) in enumerate(longs)]
    # the roofs' own histories: patched in new reed on two, a smoke hole by the ridge on two
    roofs += [(C(5) + 3, C(5) + 18, thatch_patch(20, 10, 71)), (C(31) + 4, C(18) + 17, thatch_patch(16, 9, 72)),
              (C(19) + 5, C(4) + 13, smoke_hole()), (C(29) + 9, C(5) + 13, smoke_hole())]
    roofs.append((C(20) - C(4.5) - 3, C(18) - C(3.2) - 3, cone_roof(C(4.5) + 3, C(3.2) + 3, C(3.2) + 3 - 32 + 3, 67)))
    bank = smooth_outline([(-1, 7.2), (3.5, 6.4), (7.0, 6.0), (11.6, 6.6), (13.2, 5.4), (17.0, 5.0), (24.6, 5.6),
                           (26.2, 6.6), (30.0, 6.2), (34.8, 7.0), (36.2, 8.4), (39.5, 8.6), (42.5, 9.6), (45, 9.0),
                           (45, 37), (-1, 37)], 11, wob=4.0, closed=True)
    R['hask'] = dict(
        w=44, h=36, seed=61, kind='coral', wall='reef', mass='coralhead', void_mass='coralhead', fh=32,
        floor=[('poly', bank)],
        cut=houses,
        wall_zones=[(h, 'stilts') for h in houses],
        mass_zones=[(h, 'thatch') for h in houses],
        decals=roofs,
        # tide pools the sea left in the coral flats when it went
        inlays=[('puddle', C(6), C(30), 26, 7), ('puddle', C(27), C(30.5), 20, 6), ('puddle', C(40), C(27), 16, 5)],
        # (tile budget: the organic bank, stilts and thatch cost ~300 tiles over the old
        # rectangles, so the boardwalks stay straight and the coral flats carry no inlays)
        zones=[(('path', [(C(2), C(13)), (C(20), C(12.5)), (C(42), C(15))], C(2.4)), 'planks', 3),
               (('path', [(C(20), C(12)), (C(20), C(15))], C(2.2)), 'planks', 4),
               (('path', [(C(13), C(13)), (C(13), C(30)), (C(18), C(34))], C(2.2)), 'planks', 5),
               (('path', [(C(33), C(14)), (C(34), C(26))], C(2.2)), 'planks', 6)],
        features=[(C(6), 'door', C(10.5)), (C(9), 'window_lit', C(10.5)), (C(18), 'door', C(9.5)),
                  (C(15.5), 'window_lit', C(9.5)), (C(21.5), 'banner', C(9.5)), (C(30), 'door', C(10.5)),
                  (C(38.5), 'door', C(13)), (C(6.5), 'door', C(21.5)), (C(33), 'door', C(22.5)),
                  (C(19.5), 'arch', C(21.2))],
        doors=[(6, 10), (18, 9), (30, 10), (38, 12), (6, 21), (33, 22), (19, 20), (20, 20)],
    )
    # ---- The Skerry Light: the isle ----
    # an organic basalt isle (outdoor kit): black crags of columns ring the
    # landing and the climb, their tops hexagonal column heads; the tower's
    # round foot of fire-coral masonry rises out of them at the north
    VENTS = [(C(6) + 4, C(18)), (C(29), C(19) + 4), (C(12) + 8, C(21)), (C(24), C(12) + 8), (C(9), C(24) + 4)]
    tower = ('ell', C(18), C(7.4), C(6.5), C(3.6))
    isle = [(12.6, 30.6), (12.2, 27.8), (8.2, 27.0), (4.8, 24.8), (3.0, 20.8), (3.6, 16.8), (6.0, 14.0),
            (9.4, 11.8), (10.8, 9.6), (12.2, 8.0), (18.0, 7.6), (24.0, 8.0), (25.4, 9.8), (28.6, 11.4), (32.0, 13.6),
            (33.4, 17.2), (33.0, 20.8), (30.6, 23.8), (26.2, 26.2), (23.0, 27.6), (22.4, 30.6)]
    isle = smooth_outline(isle, 7, wob=7.0)
    R['skerry_isle'] = dict(
        w=36, h=30, seed=71, kind='basalt', wall='columns', mass='hexbasalt', void_mass='hexbasalt', fh=32,
        floor=[('poly', isle)],
        cut=[tower],
        wall_zones=[(('ell', C(18), C(7.4), C(7.0), C(4.2)), 'brick')],
        mass_zones=[(('ell', C(18), C(7.4), C(6.5), C(3.6)), 'rampart')],
        # (black-sand zones cost ~220 tiles on an organic floor: only the beach at the landing)
        zones=[(('ell', C(17.5), C(29.6), C(5.0), C(1.6)), 'sand', 71),
               (('path', [(C(17.5), C(11.6)), (C(17.0), C(15)), (C(18.6), C(19)), (C(19.0), C(23)),
                          (C(17.6), C(27)), (C(17.6), C(30))], C(2.4)), 'flags', 74)],
        # (the painted boulders are props now, ch6.py skerry(): their tiles pay for the shaft)
        inlays=[('puddle', C(9), C(15.5), 18, 7), ('puddle', C(27.5), C(15), 14, 6), ('puddle', C(24.5), C(22.5), 10, 4)],
        features=[(C(17), 'door', C(11.5)), (C(13.5), 'slit', C(11.0)), (C(21.5), 'slit', C(11.0))],
        # the Skerry Light's shaft rising out of the map (a flat drum top read as a pit)
        decals=[(x, y, vent_decal(k + 3)) for k, (x, y) in enumerate(VENTS)] +
               [tower_shaft(C(18), C(7.4), C(6.5) + 2, C(3.6) + 2, 32, windows=((-30, 40), (26, 24)), style='ember')],
        block=[(x + 4, y + 20, x + 16, y + 26) for (x, y) in VENTS],
        doors=[(17, 10), (18, 10)],
        # art (Ch6): fire coral at the crags' feet, the keepers' boat drawn up on the black sand, slag
        # raked out of the tower, a coil of rope by the door
        dress=[(C(6) + 4, C(13) + 6, fire_coral(81)), (C(29), C(13) + 2, fire_coral(82)),
               (C(27), C(22), fire_coral(83, 18, 16)), (C(8), C(25), fire_coral(84, 18, 16)),
               (C(13) - 2, C(26) + 2, D.rowboat(9, w=40)), (C(22), C(12) + 4, slag_heap(85)),
               (C(14) + 4, C(11) + 6, D.rope_coil(5))],
    )
    # ---- floor 1: the lava ring ----
    lava1 = (C(2), C(17), C(22), C(2))       # x, y, w, h: the channel across the hall
    R['skerry_1'] = dict(
        w=26, h=30, seed=73, kind='basaltflags', wall='columns',
        # (art r3 P2: one Skerry room that isn't the oval drum) an octagonal lava hall, drawn round the
        # old ellipse so every cell that was floor still is
        floor=[_octagon(C(13), C(19.5), C(11.5), C(8)), ('rect', C(11.5), C(27), C(14.5), C(30)),
               ('rect', C(12), C(9), C(14), C(12))],
        features=[(C(12), 'arch', C(12)), (C(5), 'ember_window'), (C(20), 'ember_window'), (C(16), 'banner', C(13))],
        zones=[(('ell', C(13), C(18), C(12.5), C(2.6)), 'emberflags', 74)],
        decals=[(lava1[0], lava1[1], lava_decal(lava1[2], lava1[3], 1)), (C(4), C(22), valve_decal())],
        block=[(lava1[0], lava1[1] + 4, lava1[0] + lava1[2], lava1[1] + lava1[3] - 2), (C(4), C(22) + 6, C(5), C(23))],
        doors=[(12, 11), (13, 11)],
        # art round: the lava's glow on the flags, coral on the curved walls, slag the keepers raked out,
        # a vent, and the valve's pipe running to the wall
        inlays=[('glow', C(13), C(18), C(12), 30)],
        dress=[(C(2) + 6, C(13) + 2, fire_coral(1)), (C(21) + 2, C(12) + 8, fire_coral(2)),
               (C(20) + 4, C(25) + 2, fire_coral(3, 18, 16)), (C(4), C(25) + 4, fire_coral(4, 18, 16)),
               (C(6), C(15) + 2, slag_heap(5)), (C(18), C(20) + 2, slag_heap(6, 20, 10)),
               pipe_run([(C(4) + 8, C(22) + 8), (C(2) + 8, C(22) + 8), (C(2) + 8, C(20) + 4), (C(1) + 10, C(20) + 4)])],
        alts=[('cold', dict(decals=[(lava1[0], lava1[1], lava_decal(lava1[2], lava1[3], 1, cold=True)),
                                    (C(4), C(22), valve_decal(turned=True))]),
               [(x, y) for x in range(2, 24) for y in (17, 18)] + [(4, 22)], 'walk')],
    )
    # ---- floor 2: west and east channels (puzzle redesign, Dec 15: the switch-back) ----
    # Wheel A (13,14) swaps the lava between the west channel (in front of the stair) and the east one;
    # wheel B (22,16), out past the east channel, shuts the steam vent on the stair landing. B has to be
    # turned while the east channel is still cold, then A: cross the east channel twice. Every state
    # can be turned back (ch6.py undo).
    west = (C(6), C(11), C(2), C(16))
    east = (C(18), C(11), C(2), C(16))
    svent = (C(3), C(11), C(2), C(2))                       # the stair landing's steam (plume up the stairwell)
    R['skerry_2'] = dict(
        w=26, h=30, seed=75, kind='basaltflags', wall='columns',
        floor=[('ell', C(13), C(19), C(11.5), C(8.5)), ('rect', C(12), C(27), C(14), C(30)),
               ('rect', C(3), C(9), C(5), C(13))],
        features=[(C(3), 'arch', C(12.5)), (C(13), 'banner', C(10.6)), (C(9), 'ember_window'), (C(17), 'ember_window')],
        zones=[(('ell', C(7), C(19), C(2.6), C(9.5)), 'emberflags', 76)],
        decals=[(west[0], west[1], lava_decal(west[2], west[3], 3)),
                (east[0], east[1], lava_decal(east[2], east[3], 5, cold=True)),
                (C(13), C(14), valve_decal()), (C(22), C(16), valve_decal(2)),
                (svent[0], svent[1], steam_column(svent[2], svent[3], 33))],
        block=[(west[0] + 2, west[1], west[0] + west[2] - 2, west[1] + west[3]), (C(13), C(14) + 6, C(14), C(15)),
               (C(22), C(16) + 6, C(23), C(17)), (svent[0], svent[1] + C(1) + 2, svent[0] + svent[2], svent[1] + svent[3])],
        doors=[(3, 11), (4, 11)],
        inlays=[('glow', C(7), C(19), 34, C(9)), ('glow', C(19), C(19), 30, C(9))],
        dress=[(C(9) + 6, C(11) + 8, fire_coral(11)), (C(22) + 4, C(12) + 6, fire_coral(12)),
               (C(21) + 6, C(23), fire_coral(13, 18, 16)), (C(9) + 8, C(25) + 2, fire_coral(14, 18, 16)),
               (C(9), C(19) + 4, slag_heap(15)), (C(20) + 8, C(25) + 6, slag_heap(16, 20, 10)),
               pipe_run([(C(13) + 8, C(14) + 8), (C(13) + 8, C(12) + 2), (C(11) + 2, C(12) + 2), (C(11) + 2, C(10) + 12)]),
               pipe_run([(C(22) + 8, C(16) + 8), (C(23) + 8, C(16) + 8), (C(23) + 8, C(14))])],
        alts=[('wcold', dict(decals=[(west[0], west[1], lava_decal(west[2], west[3], 3, cold=True))]),
               [(x, y) for x in (6, 7) for y in range(11, 27)], 'walk'),
              ('ehot', dict(decals=[(east[0], east[1], lava_decal(east[2], east[3], 5))]),
               [(x, y) for x in (18, 19) for y in range(11, 27)], 'solid'),
              ('turned', dict(decals=[(C(13), C(14), valve_decal(turned=True))]), [(13, 14)], 'same'),
              ('bturned', dict(decals=[(C(22), C(16), valve_decal(2, turned=True))]), [(22, 16)], 'same'),
              ('ventoff', dict(decals=[(svent[0], svent[1], vent_grate(svent[2], svent[3]))]),
               [(3, 11), (4, 11), (3, 12), (4, 12)], 'walk')],
    )
    # ---- floor 3: the name steps, three jets and the heat seam (puzzle redesign, Dec 15) ----
    # Three steam jets fire across the top step, one pipe each; the stair opens when all three are shut.
    # Each wheel shuts (or reopens) one jet AND sends its heat into the seam across the hall (rows 19-20),
    # which runs hot or cold with every turn: west wheel J1, middle wheel J2 (south), east wheel J3
    # (south). From the door: both south wheels (the seam goes hot, then cold), cross, then the west
    # wheel last. Turned the other way round, you're stuck on one side until you turn a wheel back.
    seam = (C(1), C(19), C(22), C(2))
    JETS = ((9, 1), (11, 2), (13, 3))                       # jet: first column, number
    WHEELS3 = {'w': (3, 17), 'm': (5, 23), 'e': (19, 23)}
    R['skerry_3'] = dict(
        w=24, h=28, seed=77, kind='basaltflags', wall='columns',
        floor=[('ell', C(12), C(18.5), C(10.5), C(7.5)), ('rect', C(11), C(26), C(13), C(28)),
               ('rect', C(11), C(9), C(13), C(12))],
        features=[(C(11), 'arch', C(12)), (C(5), 'ember_window'), (C(18), 'ember_window')],
        inlays=[('glow', C(5) + 8, C(14), 30, 14), ('glow', C(18) + 8, C(14), 30, 14), ('glow', C(12), C(20), C(10), 22)],
        decals=[(C(7), C(12.5), names_decal(C(10), C(3), 7)), (seam[0], seam[1], lava_decal(seam[2], seam[3], 8, cold=True))] +
               [(C(x), C(11.5), steam_decal(C(2), C(1.5), 9 + n)) for (x, n) in JETS] +
               [(C(x), C(y), valve_decal(k)) for k, (x, y) in enumerate(WHEELS3.values())],
        block=[(C(9), C(11.5), C(15), C(13))] + [(C(x), C(y) + 6, C(x + 1), C(y + 1)) for (x, y) in WHEELS3.values()],
        doors=[(11, 11), (12, 11)],
        dress=[(C(4) + 2, C(14) + 6, fire_coral(21)), (C(18) + 6, C(14) + 4, fire_coral(22)),
               (C(15), C(24) + 2, fire_coral(23, 18, 16)), (C(8) + 4, C(23) + 4, slag_heap(24, 20, 10)),
               pipe_run([(C(3) + 8, C(17) + 8), (C(2) + 4, C(17) + 8), (C(2) + 4, C(15))]),
               pipe_run([(C(5) + 8, C(23) + 8), (C(4) + 4, C(23) + 8), (C(4) + 4, C(22) + 4)]),
               pipe_run([(C(19) + 8, C(23) + 8), (C(20) + 6, C(23) + 8), (C(20) + 6, C(22) + 4)])],
        alts=[('hot', dict(decals=[(seam[0], seam[1], lava_decal(seam[2], seam[3], 8))]),
               [(x, y) for x in range(1, 23) for y in (19, 20)], 'solid')] +
             [(f'j{n}off', dict(decals=[(C(x), C(11.5), vent_grate(C(2), C(1.5)))]),
               [(xx, y) for xx in (x, x + 1) for y in (11, 12)], 'same') for (x, n) in JETS] +
             [('clear', dict(decals=[(C(x), C(11.5), vent_grate(C(2), C(1.5))) for (x, n) in JETS]),
               [(x, y) for x in range(9, 15) for y in (11, 12)], 'walk')] +
             [(f'{k}turned', dict(decals=[(C(x), C(y), valve_decal(i, turned=True))]), [(x, y)], 'same')
              for i, (k, (x, y)) in enumerate(WHEELS3.items())],
    )
    # ---- the lamp room ----
    R['skerry_top'] = dict(
        w=22, h=26, seed=79, kind='basaltflags', wall='columns',
        floor=[('ell', C(11), C(17), C(9.5), C(7)), ('rect', C(10), C(24), C(12), C(26))],
        features=[(C(4), 'window_moon'), (C(8), 'window_moon'), (C(13), 'window_moon'), (C(17), 'window_moon')],
        # art round: the great lens in its brass cage, fire coral grown over it (the Matron's nest), its glow
        inlays=[('glow', C(11), C(15), C(5), C(3))],
        # the Matron's heat: ember in the joints round the dais
        zones=[(('ell', C(11), C(16.2), C(5.5), C(2.6)), 'emberflags', 80)],
        dress=[(C(11) - 32, C(15.6) - 76, great_lamp('coral', 3)),
               (C(3) + 4, C(15) + 2, fire_coral(41)), (C(17) + 6, C(16), fire_coral(42)),
               (C(5), C(20) + 6, fire_coral(43, 18, 16))],
    )
    # ==== Gale Rock Station (Admiralty): granite, whitewash, navy courses ====
    # art pass (Dec 14): the station is a block on a rocky islet in the storm sea, not a wall across the
    # map: a central gatehouse front, wings set back, two round turrets, slate roofs; the coast gets a
    # surf rim and a low rock drop instead of faces; the boat hauled up, the mast, stores under a tarp
    station = [('rrect', C(14), C(4), C(22), C(11), 8), ('rrect', C(9.5), C(4), C(26.5), C(9.5), 10),
               ('ell', C(12), C(9.4), C(1.9), C(1.6)), ('ell', C(24), C(9.4), C(1.9), C(1.6))]
    R['gale_isle'] = dict(
        w=36, h=28, seed=81, kind='basalt', wall='brick', mass='sea', void_mass='sea', fh=48,
        floor=[('poly', [(C(x), C(y)) for (x, y) in (
            (1.4, 14.5), (2.2, 12), (3.6, 10.6), (5.8, 9.8), (7, 8.4), (9.4, 7.6), (12, 7), (24, 7), (26.6, 7.8),
            (28.2, 7.4), (30.4, 8.8), (32.6, 10.2), (33.4, 12.4), (34.8, 14), (34.4, 16.6), (35, 18.4), (33.8, 21),
            (32.4, 22.2), (31, 24.6), (28.6, 25.4), (26.2, 26.8), (22.6, 27), (22.6, 28), (13, 28), (13, 27),
            (10.4, 26.4), (8, 26.8), (5.6, 25.2), (4.4, 23.4), (2.6, 22.4), (2.2, 19.6), (1, 17.6))])],
        cut=station, face_in=station, drop=(12, 'rock'), coast=True,
        mass_zones=[(sh, 'roof') for sh in station],
        zones=[(('ell', C(18), C(12.4), C(10.5), C(3)), 'flags', 83),            # the paved forecourt
               (('path', [(C(18), C(11)), (C(18.3), C(16)), (C(17.4), C(21)), (C(17.5), C(28))], C(2.8)), 'cobble', 85)],
        # (tiles: the painted boulders and the small crates/casks are props now (ch6.py gale(): one set
        # of tiles however often they're placed), which pays for the roofs)
        inlays=[('puddle', C(9), C(15), 26, 8), ('puddle', C(27), C(15), 20, 6), ('puddle', C(21), C(24), 14, 5),
                # (ch5-6 art r1: more rain standing in the hollows, so the ground isn't one grey value)
                ('puddle', C(6), C(20), 18, 5), ('puddle', C(30), C(20), 16, 5)],
        # slate gables on the wings and the gatehouse, conical spires on the two turrets
        decals=[(C(9.5) - 3, C(4) - 3, TF.gable_roof(C(17) + 6, C(5.5) - 48 + 6, 'slate', 81, ridge=14,
                                                     chimneys=(C(3), C(13.5)), ox=C(9.5) - 3)),
                (C(14) - 3, C(4) - 6, TF.gable_roof(C(8) + 6, C(7) - 48 + 9, 'slate', 82, ridge=14, ox=C(14) - 3)),
                (C(12) - 17, C(9.4) - C(1.6) - 40, spire_roof(34, 52, 1)),
                (C(24) - 17, C(9.4) - C(1.6) - 40, spire_roof(34, 52, 2))],
        features=[(C(17), 'gate', C(11)), (C(15), 'window_lit', C(11)), (C(20.5), 'board', C(11)),
                  (C(10.2), 'window', C(9.5)), (C(14.2), 'banner', C(9.5)), (C(21.6), 'banner', C(9.5)),
                  (C(25.2), 'window', C(9.5)), (C(11.5), 'slit', C(11)), (C(23.5), 'slit', C(11))],
        doors=[(17, 10), (18, 10)],
        dress=[(C(4), C(21) + 4, D.rowboat(1, 44)), (C(8) + 4, C(23) + 6, D.Piece(TF._coil_cv(5), flat=True)),
               (C(27) - 10, C(15) - 58, D.mast(2, 60)),
               (C(21) + 8, C(12) + 4, D.tarp_stack(3))],
    )
    # ---- floor 1: the wind hall (puzzle redesign, Dec 15) ----
    # A square hall the gale is vented through in two draughts: the upper (rows 13-14) and the lower
    # (rows 15-17), each blowing east or west as its own vane is set. Stepping into a draught slides you
    # with it to the next lashed cask, the lever pillar or the wall (q6_gust_hi/lo); you climb by stepping
    # from one draught into the next. The lower vane's lever is by the east wall (26,19), the upper
    # vane's on an iron pillar in the upper draught (8,14). Both start blowing west. The puzzle
    # (docs/DESIGN.md "Tower puzzles"): 4 throws, no dead ends (tools/data/wind_hall.py checks it).
    hi_band = (C(4), C(13), C(23), C(2))                  # x, y, w, h
    lo_band = (C(4), C(15), C(23), C(3))
    GALE_CASKS = ((4, 13), (9, 13), (23, 14))
    # play r3: the upper draught is a shaded lane with a blue-gripped lever, the lower a bright one with a
    # white grip, and an iron gutter runs along the upper draught's foot, where the two meet
    HI_INK, HI_GRIP = (P(1, 15), P(1, 14)), P(5, 5)
    LO_INK, LO_GRIP = (P(1, 7), P(1, 6)), P(5, 13)
    R['gale_1'] = dict(
        w=30, h=26, seed=86, kind='flagsworn', wall='brick',
        floor=[('rect', C(4), C(13), C(27), C(24)), ('rect', C(14), C(24), C(16), C(26)),
               ('rect', C(4), C(9), C(6), C(13)), ('rect', C(26), C(11), C(27), C(13))],
        features=[(C(4), 'arch', C(12)), (C(9), 'slit', C(13)), (C(14), 'banner', C(13)), (C(19), 'slit', C(13)),
                  (C(23), 'slit', C(13))],
        decals=[(hi_band[0], hi_band[1], wind_decal(hi_band[2], hi_band[3], 3, east=False, ink=HI_INK, rail=True, shade=True)),
                (lo_band[0], lo_band[1], wind_decal(lo_band[2], lo_band[3], 1, east=False, ink=LO_INK)),
                (C(26), C(19) - 8, lever_decal(grip=LO_GRIP)), (C(8), C(14) - 8, lever_decal(5, grip=HI_GRIP))],
        block=[(C(26), C(19) + 4, C(27), C(20)), (C(8), C(14) + 2, C(9), C(15))] +
              [(C(x), C(y) + 2, C(x + 1), C(y + 1)) for (x, y) in GALE_CASKS],
        doors=[(4, 11), (5, 11)],
        # kit: the casks lashed in the wind, the weather desk and stores along the south wall (rows 21-23),
        # nothing else in the draughts or on the walk to the lever
        dress=[(C(x), C(y) - 4, D.oil_cask(60 + k)) for k, (x, y) in enumerate(GALE_CASKS)] + [
               (C(5), C(21) + 6, D.desk(40, 20, seed=11, things=[('openbook', 4, 2), ('ink', 18, 4), ('lamp', 30, -2)])),
               (C(6) + 2, C(20) + 4, D.chair('s')), (C(9) + 4, C(22) + 2, D.tarp_stack(14)),
               (C(11) + 4, C(22) + 4, D.oil_cask(15)), (C(12) + 8, C(22) + 6, D.oil_cask(16)),
               (C(18), C(22) + 6, D.workbench(40, seed=17, things=[('tools', 4, 6), ('rag', 22, 10)])),
               (C(21) + 6, C(22) + 4, D.sacks(18, n=3)), (C(24) + 2, C(22) + 6, D.bucket(19)),
               (C(17) + 4, C(21) + 2, D.Piece(TF._coil_cv(4), flat=True))],
        alts=[('hie', dict(decals=[(hi_band[0], hi_band[1], wind_decal(hi_band[2], hi_band[3], 3, east=True, ink=HI_INK, rail=True, shade=True))]),
               [(x, y) for x in range(4, 27) for y in (13, 14) if x != 8], 'same'),   # (the lever pillar keeps its own states)
              ('loe', dict(decals=[(lo_band[0], lo_band[1], wind_decal(lo_band[2], lo_band[3], 1, east=True, ink=LO_INK))]),
               [(x, y) for x in range(4, 27) for y in (15, 16, 17)], 'same'),
              ('lv1', dict(decals=[(C(26), C(19) - 8, lever_decal(thrown=True, grip=LO_GRIP))]), [(26, 18), (26, 19)], 'same'),
              ('lv2', dict(decals=[(C(8), C(14) - 8, lever_decal(5, thrown=True, grip=HI_GRIP))]), [(8, 13), (8, 14)], 'same')],
    )
    R['gale_2'] = dict(
        # (art r4: the floor was the walls' grey brick) a barracks floor of scrubbed planks
        w=28, h=24, seed=88, kind='planks', wall='brick',
        floor=[('ell', C(14), C(16), C(12.5), C(6.5)), ('rect', C(4), C(18), C(6), C(24)),
               ('rect', C(21), C(9), C(23), C(11))],
        features=[(C(21), 'arch', C(11)), (C(6), 'rack'), (C(9), 'window'), (C(12), 'board'),
                  (C(15), 'banner'), (C(18), 'rack')],
        # art pass: the marines' floor of a storm station: the stove (its lamp is the q6_stove actor),
        # bunks along the south curve, the mess table, oilskins on a stand, a bucket under a leak
        inlays=[('glow', C(8), C(12), 40, 22), ('puddle', C(17), C(19) + 4, 14, 5)],
        dress=[(C(7) - 2, C(12) - 28 - 22, D.stove(21, pipe=22)),
               (C(8) + 4, C(17) + 6, D.bunk(22, blanket=TF.NAVY[1:3], kind='sleeper')),
               (C(10) + 2, C(18) + 2, D.bunk(23, blanket=TF.NAVY[1:3], kind='rumpled')),
               (C(12) + 6, C(18) + 8, D.bunk(24, blanket=TF.NAVY[1:3], kind='made', things=[('book', 6, 22, TF.RED[1])])),
               (C(20) + 2, C(18) + 4, D.bunk(25, blanket=TF.NAVY[1:3], kind='stripped')),
               (C(8) + 6, C(16), D.footlocker(26)), (C(12) + 8, C(17) + 2, D.kitbag(27)),
               (C(14) + 4, C(15) + 2, D.long_table(64, 22, seed=28, things=[('mug', 8, 5), ('plate', 24, 9),
                                                                          ('cards', 44, 8, 4), ('mug', 52, 4)])),
               (C(15), C(14) + 4, D.stool()), (C(17) + 6, C(14) + 2, D.stool()), (C(16) + 2, C(16) + 14, D.stool()),
               (C(23), C(13) + 4, D.coatstand(coat=TF.OLIVE)), (C(17) + 4, C(18) + 10, D.bucket(29)),
               (C(4) + 6, C(14) + 4, D.sea_chest(30, w=22)), (C(25), C(15) + 4, D.crate(18, 18, seed=31))],
        doors=[(21, 10), (22, 10)],
    )
    # the gallery: a ledge round the outside of the tower with a parapet over the storm sea (the south
    # edge's coping is the parapet, the outer wall drops 40 px to the sea); the chest sits in a lookout bay
    R['gale_gallery'] = dict(
        w=36, h=18, seed=90, kind='flags', wall='brick', fh=48, drop=(40, 'brick'),
        floor=[('rrect', C(1), C(10), C(35), C(14.6), 10), ('ell', C(18.5), C(14.6), C(3.2), C(1.9))],
        mass_zones=[(('rect', 0, C(13), C(36), C(18)), 'sea')],
        features=[(C(3), 'arch', C(10)), (C(31), 'arch', C(10)), (C(9), 'window'), (C(17), 'window'),
                  (C(25), 'window')],
        inlays=[('puddle', C(8), C(12.6), 30, 5), ('puddle', C(22), C(13.2), 22, 4), ('puddle', C(28), C(12), 16, 4)],
        doors=[(3, 9), (4, 9), (31, 9), (32, 9)],
        dress=[(x, C(14.6) - 7, D.merlon(k)) for k, x in enumerate(range(C(1) + 14, C(35) - 14, 34))
               if not C(15.4) < x < C(21.2)] + [
               (C(6) + 4, C(12) + 4, D.tarp_stack(41)), (C(11) + 4, C(13) + 2, D.lifebuoy()),
               (C(25) + 6, C(13), D.Piece(TF._coil_cv(5), flat=True)), (C(28) + 4, C(12) + 10, D.oil_cask(42)),
               (C(13) + 2, C(13) + 4, D.bucket(43))],
    )
    R['gale_top'] = dict(
        w=22, h=24, seed=92, kind='planks', wall='brick',
        floor=[('ell', C(11), C(16), C(9.5), C(6.5)), ('rect', C(10), C(22), C(12), C(24))],
        features=[(C(4), 'window_moon'), (C(8), 'window_moon'), (C(13), 'window_moon'), (C(17), 'window_moon')],
        decals=[(C(16), C(17), telescope_decal())],
        block=[(C(16), C(17) + 8, C(17) + 8, C(18) + 8)],
        inlays=[('glow', C(11), C(14), C(4.5), C(2.6))],
        # art pass: the lamp room's keep: oil casks, the log desk, wick spools and rags by the dais,
        # oilskins on a stand; rows 19-22 (the roc, Corvane's walk) stay clear
        dress=[(C(11) - 32, C(14.6) - 76, great_lamp('clear', 4)),
               (C(3) + 6, C(14) - 4, D.oil_cask(51)), (C(4) + 8, C(15), D.oil_cask(52)), (C(3) + 4, C(16) + 6, D.barrel(53, lying=True)),
               (C(13) + 6, C(11) + 4, D.desk(34, 18, seed=54, things=[('openbook', 3, 2), ('ink', 16, 4), ('lamp', 24, -2)])),
               (C(14) + 6, C(10) + 2, D.chair('s')), (C(8) + 6, C(15) + 6, D.wick_spool()),
               (C(13) + 4, C(15) + 8, D.Piece(TF._rag_cv(), flat=True)), (C(18) + 2, C(14) + 4, D.coatstand(coat=TF.OLIVE))],
    )
    # art round: a steam vent on floors 1 and 2 (decals + block; alts keep them: other positions)
    for rn, (x, y), sd in (('skerry_1', (C(16) + 4, C(23)), 31), ('skerry_2', (C(15) + 8, C(18) + 6), 32)):
        R[rn]['decals'] = list(R[rn]['decals']) + [(x, y, vent_decal(sd))]
        R[rn]['block'] = list(R[rn]['block']) + [(x + 4, y + 20, x + 16, y + 26)]
    return R


def paint_alts(name, spec):
    """Cells of each alternate state: (cell name, canvas, attr)."""
    out = []
    base = TF.paint_room({k: v for k, v in spec.items() if k != 'alts'})['col']
    for (alt, changes, cells, mode) in spec.get('alts', ()):
        sp = {k: v for k, v in spec.items() if k != 'alts'}
        for k, v in changes.items():
            if k == 'decals':
                keep = [d for d in spec.get('decals', ()) if (d[0], d[1]) not in {(e[0], e[1]) for e in v}]
                sp['decals'] = keep + list(v)
        if mode == 'same':
            sp['block'] = list(spec.get('block', ()))     # a look change only: what was solid stays solid
        elif mode == 'walk':
            # the cells change state: blocks inside them come off
            sp['block'] = [b for b in spec.get('block', ())
                           if not any(b[0] <= cx * 16 + 8 < b[2] and b[1] <= cy * 16 + 8 < b[3] for (cx, cy) in cells)]
        else:
            sp['block'] = list(spec.get('block', ()))
            for (cx, cy) in cells:
                sp['block'].append((cx * 16, cy * 16 + 4, cx * 16 + 16, cy * 16 + 14))
        r = TF.paint_room(sp)
        for (cx, cy) in cells:
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            if (r['col'][sl] == base[sl]).all():
                continue                          # unchanged by this state: no copy needed
            cv = Canvas(16, 16)
            cv.px = r['col'][sl].tolist()
            blocked = 1.0 - r['walk'][sl].mean()
            out.append((f'{name}_{alt}_{cx}_{cy}', cv, TF.SOLID if blocked > 0.3 else 0))
            ALTS.setdefault(name, {}).setdefault(alt, []).append((cx, cy))
    return out


ALTS = {}                 # room -> alt -> [(x, y)] cells that change (written to tower_rooms.json)


ROOM_SETS = {
    'hask': ('hask',),
    'skerry_out': ('skerry_isle',),
    'skerry_in': ('skerry_1',),
    'skerry_mid': ('skerry_2',),
    'skerry_hi': ('skerry_3',),
    'skerry_lamp': ('skerry_top',),             # own set since the art round (the lens, coral: tiles)
    'gale_out': ('gale_isle',),
    'gale_in': ('gale_1',),
    'gale_mid': ('gale_2',),
    'gale_top': ('gale_top',),
    'gale_gal': ('gale_gallery',),
}
DRESSING = {'hask': 'hask', 'skerry_out': 'skerry', 'skerry_in': 'skerry_tower', 'skerry_mid': 'skerry_tower',
            'skerry_hi': 'skerry_tower', 'skerry_lamp': 'skerry_tower',
            'gale_out': 'gale', 'gale_in': 'gale', 'gale_mid': 'gale', 'gale_top': 'gale',
            'gale_gal': 'gale'}
PROPS = {'hask': {'crate', 'crates', 'keg', 'sacks', 'bucket', 'table', 'bench', 'brazier',
                  'fishrack', 'boat_up', 'netpoles', 'reefhead', 'pots', 'baskets'},
         'skerry_out': {'brazier', 'crate', 'boulder', 'boulder2'}, 'skerry_in': {'brazier', 'crate', 'keg'}, 'skerry_mid': {'brazier', 'crate', 'keg'},
         'skerry_hi': {'brazier'}, 'skerry_lamp': {'brazier'}, 'gale_out': {'crate', 'crates', 'keg', 'boulder', 'boulder2'}, 'gale_in': {'crate'},
         'gale_mid': {'crate', 'crates', 'table', 'bench', 'keg'}, 'gale_top': set(), 'gale_gal': set()}





def build_tower(name, outdir=None):
    """Build one tileset with the fort kit under this file's rooms and dressing."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells)
    saved2 = (TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'])
    TF.wall_strip = _wall_strip_z(saved2[0])
    TF.paint_room = _paint_room_z(saved2[1])
    TF.PALS = DRESS[DRESSING[name]]
    TF.DARK, TF.LIGHT = TF._shift_maps()
    specs = rooms()
    base_cells = saved[6]

    def room_cells(rn, spec):
        sp = {k: v for k, v in spec.items() if k != 'alts'}
        rows, cells = base_cells(rn, sp)
        for nm, cv, attr in paint_alts(rn, spec):
            cells[nm] = (cv, attr)
        return rows, cells
    TF.rooms = lambda: specs
    TF.ROOM_SETS = ROOM_SETS
    TF.ROOMS_JSON = ROOMS_JSON
    TF.room_cells = room_cells
    TF.PROP_SETS[name] = PROPS.get(name, set())
    try:
        ts = TF.build_fort(name, outdir)
        if outdir:
            import json
            path = os.path.join(outdir, ROOMS_JSON)
            data = json.load(open(path))
            for rn in ROOM_SETS[name]:
                data[rn + ':alts'] = ALTS.get(rn, {})
            json.dump(data, open(path, 'w'), indent=0)
        return ts
    finally:
        TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells = saved
        TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'] = saved2
