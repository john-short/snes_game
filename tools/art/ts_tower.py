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
    edge = m & ((across < lo + 2) | (across >= hi - 2))
    if w < h:
        edge |= m & ((yy < 2) | (yy >= h - 2))
    if cold:
        tone = np.clip((n * 2.2).astype(int), 0, 3)
        out[m] = np.array(CRUST)[tone][m]
        cr = m & (np.abs(np.sin(xs * 2 * np.pi / 16 + n * 5) + np.cos(ys * 2 * np.pi / 16 + n * 3)) < 0.15)
        out[cr] = TF.EMBER
    else:
        flow = np.sin(xs * 2 * np.pi / 32 + n * 4.0) + np.cos(ys * 2 * np.pi / 16 - n * 3.0)
        k = np.clip(((flow + 2) / 4 * 3 + n * 0.6).astype(int), 0, 2)
        out[m] = np.array(FLAME)[k][m]
        out[m & (n > 1.15)] = TF.EMBER
    out[edge] = CRUST[0]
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
    """Lamp-room steps cut with names: step lines, and short carved strokes."""
    rng = random.Random(seed)
    out = np.zeros((h, w), int)
    for y in range(0, h, 8):
        out[y, :] = TF.F_OUT
        out[y + 1, :] = TF.FLAG[2]
        for x in range(rng.randrange(4), w - 4, rng.choice((5, 6, 7))):
            for k in range(rng.randrange(2, 4)):
                out[y + 3 + rng.randrange(3), x + k] = TF.F_OUT
    return _np_canvas(out)


def wind_decal(w, h, seed, east=True, period=48):
    """A draught across a hall: pale streaks and a chevron blown one way. The pattern repeats
    every `period` px (a multiple of 16) so the band costs few tiles."""
    rng = random.Random(seed)
    tile = np.zeros((h, period), int)
    for _ in range(period * h // 60):                   # streaks: thin, slightly wavy
        x, y = rng.randrange(period), rng.randrange(3, h - 3)
        ln = rng.randrange(8, 20)
        for k in range(ln):
            yy = y + (1 if (k + x) % 11 == 0 else 0)
            tile[yy % h, (x + k) % period] = P(1, 15) if k > ln // 3 else P(1, 14)
    cx = period // 2
    for k in range(7):                                   # one chevron per period, pointing east
        for yy in (h // 2 - 7 + k, h // 2 + 7 - k):
            tile[yy, (cx + k) % period] = P(1, 15)
            tile[yy, (cx + k - 1) % period] = P(1, 6)
    if not east:
        tile = tile[:, ::-1].copy()
    reps = -(-w // period)
    out = np.tile(tile, (1, reps))[:, :w]
    return _np_canvas(out)


def lever_decal(seed=0, thrown=False):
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
    c.rect(int(round(x)) - 1, int(round(y)) - 1, 3, 3, TF.P(6, 10))      # red grip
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


def rooms():
    import fort_dress as D
    R = {}
    # ---- Hask: the Varrin stilt town on the dry coral ----
    R['hask'] = dict(
        w=44, h=36, seed=61, kind='sand', wall='brick', mass='roof', fh=32,
        floor=[('rect', 0, C(6), C(44), C(36))],
        cut=[('rrect', C(3), C(5), C(11), C(10.5), 10),        # longhouses (roofs from above)
             ('rrect', C(14), C(4), C(24), C(9.5), 12),
             ('rrect', C(27), C(5), C(34), C(10.5), 10),
             ('rrect', C(36), C(8), C(42), C(13), 8),
             ('rrect', C(4), C(17), C(10), C(21.5), 8),
             ('rrect', C(30), C(18), C(37), C(22.5), 10),
             ('ell', C(20), C(18), C(4.5), C(3.2))],            # the elders' round house
        zones=[(('path', [(C(2), C(13)), (C(20), C(12.5)), (C(42), C(15))], C(2.4)), 'planks', 3),
               (('path', [(C(20), C(12)), (C(20), C(15))], C(2.2)), 'planks', 4),
               (('path', [(C(13), C(13)), (C(13), C(30)), (C(18), C(34))], C(2.2)), 'planks', 5),
               (('path', [(C(33), C(14)), (C(34), C(26))], C(2.2)), 'planks', 6),
               (('ell', C(24), C(28), C(9), C(4)), 'rock', 7)],
        inlays=[('puddle', C(25), C(29), 30, 10), ('puddle', C(7), C(27), 18, 6), ('puddle', C(39), C(29), 14, 5),
                ('rocks', ('rect', C(0), C(24), C(44), C(35)), 9, 4, 11, 61),
                ('straw', C(8), C(14.5), 18, 5, 61)],
        features=[(C(6), 'door', C(10.5)), (C(9), 'window_lit', C(10.5)), (C(18), 'door', C(9.5)),
                  (C(15.5), 'window_lit', C(9.5)), (C(21.5), 'banner', C(9.5)), (C(30), 'door', C(10.5)),
                  (C(38.5), 'door', C(13)), (C(6.5), 'door', C(21.5)), (C(33), 'door', C(22.5)),
                  (C(19.5), 'arch', C(21.2))],
        doors=[(6, 10), (18, 9), (30, 10), (38, 12), (6, 21), (33, 22), (19, 20), (20, 20)],
    )
    # ---- The Skerry Light: the isle ----
    R['skerry_isle'] = dict(
        w=36, h=30, seed=71, kind='basalt', wall='brick', mass='void', fh=48,
        floor=[('rect', 0, C(11), C(36), C(30))],
        cut=[('ell', C(18), C(7.4), C(6.5), C(3.6))],            # the tower's round foot
        zones=[(('ell', C(10), C(24), C(9), C(4)), 'sand', 71, 0.45), (('ell', C(28), C(25), C(8), C(4)), 'sand', 73, 0.4),
               (('path', [(C(18), C(12)), (C(18.5), C(19)), (C(17), C(30))], C(2.6)), 'flags', 74)],
        inlays=[('puddle', C(7), C(16), 20, 8), ('puddle', C(29), C(17), 16, 7), ('puddle', C(25), C(23), 10, 4),
                ('rocks', ('rect', C(0), C(12), C(13), C(29)), 6, 5, 13, 71),
                ('rocks', ('rect', C(23), C(12), C(36), C(29)), 6, 5, 13, 72)],
        features=[(C(17), 'door', C(11.5)), (C(13.5), 'slit', C(11.5)), (C(21.5), 'slit', C(11.5))],
        doors=[(17, 10), (18, 10)],
    )
    # ---- floor 1: the lava ring ----
    lava1 = (C(2), C(17), C(22), C(2))       # x, y, w, h: the channel across the hall
    R['skerry_1'] = dict(
        w=26, h=30, seed=73, kind='flags', wall='brick',
        floor=[('ell', C(13), C(19.5), C(11.5), C(8)), ('rect', C(11.5), C(27), C(14.5), C(30)),
               ('rect', C(12), C(9), C(14), C(12))],
        features=[(C(12), 'arch', C(12)), (C(5), 'slit'), (C(20), 'slit'), (C(16), 'banner', C(13))],
        decals=[(lava1[0], lava1[1], lava_decal(lava1[2], lava1[3], 1)), (C(4), C(22), valve_decal())],
        block=[(lava1[0], lava1[1] + 4, lava1[0] + lava1[2], lava1[1] + lava1[3] - 2), (C(4), C(22) + 6, C(5), C(23))],
        doors=[(12, 11), (13, 11)],
        alts=[('cold', dict(decals=[(lava1[0], lava1[1], lava_decal(lava1[2], lava1[3], 1, cold=True)),
                                    (C(4), C(22), valve_decal(turned=True))]),
               [(x, y) for x in range(2, 24) for y in (17, 18)] + [(4, 22)], 'walk')],
    )
    # ---- floor 2: west and east channels ----
    west = (C(6), C(11), C(2), C(16))
    east = (C(18), C(11), C(2), C(16))
    R['skerry_2'] = dict(
        w=26, h=30, seed=75, kind='flags', wall='brick',
        floor=[('ell', C(13), C(19), C(11.5), C(8.5)), ('rect', C(12), C(27), C(14), C(30)),
               ('rect', C(3), C(9), C(5), C(13))],
        features=[(C(3), 'arch', C(12.5)), (C(13), 'banner', C(10.6)), (C(9), 'slit'), (C(17), 'slit')],
        decals=[(west[0], west[1], lava_decal(west[2], west[3], 3)),
                (east[0], east[1], lava_decal(east[2], east[3], 5, cold=True)),
                (C(13), C(14), valve_decal())],
        block=[(west[0] + 2, west[1], west[0] + west[2] - 2, west[1] + west[3]), (C(13), C(14) + 6, C(14), C(15))],
        doors=[(3, 11), (4, 11)],
        alts=[('wcold', dict(decals=[(west[0], west[1], lava_decal(west[2], west[3], 3, cold=True))]),
               [(x, y) for x in (6, 7) for y in range(11, 27)], 'walk'),
              ('ehot', dict(decals=[(east[0], east[1], lava_decal(east[2], east[3], 5))]),
               [(x, y) for x in (18, 19) for y in range(11, 27)], 'solid'),
              ('turned', dict(decals=[(C(13), C(14), valve_decal(turned=True))]), [(13, 14)], 'solid')],
    )
    # ---- floor 3: the name steps and the steam ----
    R['skerry_3'] = dict(
        w=24, h=28, seed=77, kind='flags', wall='brick',
        floor=[('ell', C(12), C(18.5), C(10.5), C(7.5)), ('rect', C(11), C(26), C(13), C(28)),
               ('rect', C(11), C(9), C(13), C(12))],
        features=[(C(11), 'arch', C(12)), (C(5), 'slit'), (C(18), 'slit')],
        decals=[(C(7), C(12.5), names_decal(C(10), C(3), 7)), (C(9), C(11.5), steam_decal(C(6), C(1.5), 9)),
                (C(3), C(18), valve_decal()), (C(20), C(18), valve_decal())],
        block=[(C(9), C(11.5), C(15), C(13)), (C(3), C(18) + 6, C(4), C(19)), (C(20), C(18) + 6, C(21), C(19))],
        doors=[(11, 11), (12, 11)],
        alts=[('clear', dict(decals=[(C(7), C(12.5), names_decal(C(10), C(3), 7))]),
               [(x, 12) for x in range(9, 15)] + [(x, 11) for x in range(9, 15)], 'walk'),
              ('v3', dict(decals=[(C(3), C(18), valve_decal(turned=True))]), [(3, 18)], 'solid'),
              ('v4', dict(decals=[(C(20), C(18), valve_decal(turned=True))]), [(20, 18)], 'solid')],
    )
    # ---- the lamp room ----
    R['skerry_top'] = dict(
        w=22, h=26, seed=79, kind='flags', wall='brick',
        floor=[('ell', C(11), C(17), C(9.5), C(7)), ('rect', C(10), C(24), C(12), C(26))],
        features=[(C(4), 'window_moon'), (C(8), 'window_moon'), (C(13), 'window_moon'), (C(17), 'window_moon')],
        decals=[(C(11) - 22, C(14.5) - 18, dais_decal())],
        block=[(C(10), C(14), C(12), C(15.5))],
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
        inlays=[('puddle', C(9), C(15), 26, 8), ('puddle', C(27), C(15), 20, 6), ('puddle', C(21), C(24), 14, 5),
                ('rocks', ('rect', C(2), C(16), C(12), C(25)), 4, 5, 12, 81),
                ('rocks', ('rect', C(24), C(16), C(34), C(24)), 3, 5, 12, 82)],
        features=[(C(17), 'gate', C(11)), (C(15), 'window_lit', C(11)), (C(20.5), 'board', C(11)),
                  (C(10.2), 'window', C(9.5)), (C(14.2), 'banner', C(9.5)), (C(21.6), 'banner', C(9.5)),
                  (C(25.2), 'window', C(9.5)), (C(11.5), 'slit', C(11)), (C(23.5), 'slit', C(11))],
        doors=[(17, 10), (18, 10)],
        dress=[(C(4), C(21) + 4, D.rowboat(1, 44)), (C(8) + 4, C(23) + 6, D.Piece(TF._coil_cv(5), flat=True)),
               (C(27) - 10, C(15) - 58, D.mast(2, 60)),
               (C(21) + 8, C(12) + 4, D.tarp_stack(3)), (C(24) + 6, C(13) + 6, D.oil_cask(4)),
               (C(25) + 8, C(12) + 10, D.oil_cask(5)), (C(7) + 6, C(12) + 4, D.crate(20, 20, seed=6)),
               (C(9) + 2, C(12) + 10, D.crate(18, 18, seed=7, stencil=TF.RED[1])), (C(8) + 2, C(14) + 6, D.oil_cask(6))],
    )
    band = (C(4), C(15), C(24), C(3))                     # the draught across the wind hall (x, y, w, h)
    R['gale_1'] = dict(
        w=30, h=26, seed=86, kind='flags', wall='brick',
        floor=[('ell', C(15), C(17.5), C(13.5), C(7.5)), ('rect', C(14), C(24), C(16), C(26)),
               ('rect', C(4), C(9), C(6), C(13)), ('rect', C(1), C(12), C(4), C(18))],
        features=[(C(4), 'arch', C(12)), (C(9), 'slit'), (C(14), 'banner'), (C(20), 'slit')],
        decals=[(band[0], band[1], wind_decal(band[2], band[3], 1, east=True)),
                (C(22), C(11.5), vane_decal(C(6), C(3.5), 2)), (C(25), C(20) - 8, lever_decal())],
        block=[(C(22), C(11.5), C(28), C(15)), (C(25), C(20) + 4, C(26), C(21))],
        # art pass: kit kept off the draught (rows 15-17) and the lever: the weather desk and stores north,
        # tarp, casks, sandbags and the fitter's bench south
        dress=[(C(8), C(11) + 6, D.desk(40, 20, seed=11, things=[('openbook', 4, 2), ('ink', 18, 4), ('lamp', 30, -2)])),
               (C(9) + 2, C(10) + 4, D.chair('s')), (C(17) + 4, C(11) + 8, D.crate(20, 20, seed=12)),
               (C(19) + 2, C(12) + 4, D.oil_cask(13)), (C(13), C(12) + 6, D.Piece(TF._coil_cv(5), flat=True)),
               (C(4) + 4, C(18) + 6, D.tarp_stack(14)), (C(7) + 8, C(19) + 6, D.oil_cask(15)), (C(8) + 10, C(20) + 4, D.oil_cask(16)),
               (C(10) + 4, C(21) + 2, D.Piece(TF._coil_cv(4), flat=True)),
               (C(17) + 8, C(18) + 8, D.workbench(40, seed=17, things=[('tools', 4, 6), ('rag', 22, 10)])),
               (C(21) + 6, C(21) + 4, D.sacks(18, n=3)), (C(19) + 6, C(22) + 6, D.bucket(19))],
        doors=[(4, 11), (5, 11)],
        alts=[('west', dict(decals=[(band[0], band[1], wind_decal(band[2], band[3], 1, east=False))]),
               [(x, y) for x in range(4, 28) for y in (15, 16, 17)], 'walk'),
              ('lever', dict(decals=[(C(25), C(20) - 8, lever_decal(thrown=True))]), [(25, 19), (25, 20)], 'solid')],
    )
    R['gale_2'] = dict(
        w=28, h=24, seed=88, kind='flags', wall='brick',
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
        w=22, h=24, seed=92, kind='flags', wall='brick',
        floor=[('ell', C(11), C(16), C(9.5), C(6.5)), ('rect', C(10), C(22), C(12), C(24))],
        features=[(C(4), 'window_moon'), (C(8), 'window_moon'), (C(13), 'window_moon'), (C(17), 'window_moon')],
        decals=[(C(11) - 22, C(13.5) - 18, dais_decal()), (C(16), C(17), telescope_decal())],
        block=[(C(10), C(13), C(12), C(14.5)), (C(16), C(17) + 8, C(17) + 8, C(18) + 8)],
        # art pass: the lamp room's keep: oil casks, the log desk, wick spools and rags by the dais,
        # oilskins on a stand; rows 19-22 (the roc, Corvane's walk) stay clear
        dress=[(C(3) + 6, C(14) - 4, D.oil_cask(51)), (C(4) + 8, C(15), D.oil_cask(52)), (C(3) + 4, C(16) + 6, D.barrel(53, lying=True)),
               (C(13) + 6, C(11) + 4, D.desk(34, 18, seed=54, things=[('openbook', 3, 2), ('ink', 16, 4), ('lamp', 24, -2)])),
               (C(14) + 6, C(10) + 2, D.chair('s')), (C(8) + 6, C(15) + 6, D.wick_spool()),
               (C(13) + 4, C(15) + 8, D.Piece(TF._rag_cv(), flat=True)), (C(18) + 2, C(14) + 4, D.coatstand(coat=TF.OLIVE))],
    )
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
        if mode == 'walk':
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
    'skerry_hi': ('skerry_3', 'skerry_top'),
    'gale_out': ('gale_isle',),
    'gale_in': ('gale_1',),
    'gale_mid': ('gale_2',),
    'gale_top': ('gale_top',),
    'gale_gal': ('gale_gallery',),
}
DRESSING = {'hask': 'hask', 'skerry_out': 'skerry', 'skerry_in': 'skerry', 'skerry_mid': 'skerry', 'skerry_hi': 'skerry',
            'gale_out': 'gale', 'gale_in': 'gale', 'gale_mid': 'gale', 'gale_top': 'gale',
            'gale_gal': 'gale'}
PROPS = {'hask': {'crate', 'crates', 'keg', 'sacks', 'bucket', 'table', 'bench', 'brazier'},
         'skerry_out': {'brazier', 'crate'}, 'skerry_in': {'brazier', 'crate', 'keg'}, 'skerry_mid': {'brazier', 'crate', 'keg'},
         'skerry_hi': {'brazier'}, 'gale_out': {'crate', 'crates', 'keg'}, 'gale_in': {'crate'},
         'gale_mid': {'crate', 'crates', 'table', 'bench', 'keg'}, 'gale_top': set(), 'gale_gal': set()}





def build_tower(name, outdir=None):
    """Build one tileset with the fort kit under this file's rooms and dressing."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells)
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
