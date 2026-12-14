"""The Rime Light (Chapter 6, last tower): Liss Tolle's tower on the Rime Shelf.

Painted whole room by room with the tower kit (ts_tower / ts_fort), dressed
in snow, blue-white ice, frost-grey granite and the Admiralty's old navy and
brass (it was an Admiralty-supplied station when Liss kept it).

What this file adds to the kit:
  - snow and ice floors by palette: the kit's 'sand' floor in the ground
    palette's snow tones, the 'sea' mass as the frozen sea round the isle.
  - ice walls (decal + block) that a lit brazier thaws: an alternate state
    like ts_tower's alts (the wall painted as a thaw puddle, walkable), kept
    in hidden rows as copytile sources (tools/maps/ch6.py writes
    `tw_<room>_<alt>`).
  - the ice seal over the last stair (rime_2), the frozen lamp dais.
Layout goes to build/gfx/tower_rooms.json's sibling rime_rooms.json.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas  # noqa: E402
import ts_fort as TF  # noqa: E402
import ts_tower as TT  # noqa: E402

ROOMS_JSON = 'rime_rooms.json'
C = TF.C
P = TF.P
H = TT.H

DRESS = {
    'rime': [
        # 1 ground: outline, mortar, snow (5: blue shadow to white), frost flags (3), ice blues (2),
        # deep blue shadow, lichen, pale glint
        H('#0a0e16', '#2a3444', '#5a6a82', '#7e8ea6', '#a2b2c8', '#c6d2e2', '#e8eef6', '#3a4658',
          '#52607a', '#6c7c96', '#30506e', '#5a86a8', '#1c2638', '#4a5a4a', '#f4f8ff'),
        # 2 wall: frost-grey granite (6), navy-painted courses (5), mortar, rime (2)
        H('#080a10', '#1a1e28', '#2c323e', '#424a58', '#5c6676', '#7a8496', '#9aa4b6', '#1a2440',
          '#24345a', '#304676', '#42609a', '#5a7cb6', '#6a7488', '#b8c8dc', '#e4eef8'),
        TF.PALS[2],
        # 4 wood: grey weathered timber, sailcloth, tar, olive, linen
        H('#0e0c0a', '#221e1a', '#383228', '#4e4638', '#665c4a', '#80765e', '#9c9276', '#7a7468',
          '#a8a294', '#d0ccc0', '#241c16', '#3e3226', '#36382e', '#56583e', '#eae6dc'),
        TF.PALS[4],
        # 6 cloth: navy (4), brass gold (2), keeper red (3), sail (3), grey (2)
        H('#0a0a12', '#141c3a', '#1e2c5a', '#2c4080', '#4060a8', '#c09838', '#e8c860', '#6a1a1a',
          '#a02a24', '#d04a3a', '#8a8070', '#c8bea8', '#ece4d0', '#3a3a44', '#6a6a74'),
    ],
}
ICE = [P(1, 11), P(1, 12), P(1, 15)]           # ice blues + glint
SNOW = [P(1, 5), P(1, 6), P(1, 7)]


def _np_canvas(arr):
    cv = Canvas(arr.shape[1], arr.shape[0])
    cv.px = arr.tolist()
    return cv


def ice_wall_decal(w, h, seed):
    """A wall of old blue ice across a passage: faceted blocks, lit on the upper left, glints."""
    rng = random.Random(seed)
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    out = np.zeros((h, w), int)
    pts = [(rng.uniform(0, w), rng.uniform(0, h)) for _ in range(max(4, w * h // 140))]
    d = np.full((h, w), 1e9); k = np.zeros((h, w), int)
    for i, (px, py) in enumerate(pts):
        dd = np.hypot(xs - px, ys - py)
        closer = dd < d
        k[closer] = i; d[closer] = dd[closer]
    tone = np.array([rng.choice((0, 0, 1)) for _ in pts])[k]
    out[:] = np.where(tone == 0, ICE[0], ICE[1])
    gy, gx = np.gradient(k.astype(float))
    edge = (np.abs(gx) + np.abs(gy)) > 0
    out[edge] = P(1, 13)
    for _ in range(w * h // 90):
        out[rng.randrange(h), rng.randrange(w)] = ICE[2]
    out[:2, :] = SNOW[1]                               # snow on the top
    out[-1, :] = P(1, 1)
    return _np_canvas(out)


def thaw_decal(w, h, seed):
    """Where an ice wall stood: a meltwater puddle on the flags, a rim of slush."""
    rng = random.Random(seed)
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    out = np.zeros((h, w), int)
    d = np.hypot((xs - w / 2) / (w / 2 - 1), (ys - h / 2) / (h / 2 - 1))
    d += np.sin(xs * 0.5 + seed) * 0.06
    out[d <= 1.0] = P(1, 12)
    out[(d <= 0.8)] = P(1, 11)
    out[(d > 0.92) & (d <= 1.0)] = SNOW[0]
    for _ in range(4):
        out[rng.randrange(h), rng.randrange(w)] = 0
    return _np_canvas(out)


def seal_decal(w, h, seed, open_=False):
    """The ice seal over the last stair: a curtain of icicles, or (open) a lamp-shaped hole thawed through it."""
    rng = random.Random(seed)
    out = np.zeros((h, w), int)
    for x in range(w):
        ln = int(h * (0.55 + 0.45 * abs(math.sin(x * 0.7 + seed))) * rng.uniform(0.85, 1.0))
        for y in range(ln):
            out[y, x] = ICE[0] if (x + y // 3) % 5 else ICE[1]
        if ln > 0:
            out[ln - 1, x] = ICE[2]
    if open_:
        cx = w // 2
        for y in range(h):
            half = int(5 + 3 * math.sin(math.pi * y / h))
            out[y, max(0, cx - half):cx + half] = 0
    return _np_canvas(out)


def dais_frozen(r=20):
    """The Rime Light's lamp dais, rimed over: a ring of brass under frost."""
    c = TT.dais_decal(r)
    arr = np.array(c.px)
    rng = random.Random(7)
    mask = arr != 0
    frost = (np.random.RandomState(3).rand(*arr.shape) < 0.3) & mask
    arr[frost] = SNOW[2]
    return _np_canvas(arr)


def rooms():
    import fort_dress as D
    R = {}
    # ==== the isle: a granite knuckle in the frozen sea, the tower's round foot at the north,
    # the keeper's station house set against it, the landing on the south shore ====
    tower = [('ell', C(18), C(8), C(6), C(4.6))]
    house = [('rrect', C(5), C(9), C(12.5), C(13.5), 8)]
    cut = tower + house
    R['rime_isle'] = dict(
        w=36, h=34, seed=131, kind='sand', wall='brick', mass='sea', void_mass='sea', fh=48,
        floor=[('poly', TT.smooth_outline([(2, 15), (3.4, 11.6), (6, 9.6), (9.4, 8.6), (12, 7.4), (24, 7.2),
                                           (27.4, 8.6), (30.6, 10.2), (33, 13.4), (33.6, 17), (32.6, 21.4),
                                           (31.4, 25), (28.6, 28.4), (25, 31), (25, 34.5), (16, 34.5), (16, 31),
                                           (11, 30.2), (7, 27.6), (4.4, 24), (2.6, 20)], 132, wob=3.0))],
        cut=cut, face_in=cut, drop=(12, 'rock'), coast=True,
        mass_zones=[(sh, 'roof') for sh in cut],
        zones=[(('path', [(C(18), C(12.6)), (C(18.5), C(18)), (C(20), C(26)), (C(20.5), C(34))], C(2.6)), 'flags', 133)],
        features=[(C(17), 'gate', C(12.6)), (C(14), 'slit', C(12.2)), (C(22), 'slit', C(12.2)),
                  (C(8), 'door', C(13.5)), (C(10.5), 'window', C(13.5))],
        doors=[(17, 12), (18, 12), (8, 13)],
        dress=[(C(27), C(15) - 58, D.mast(2, 60)),
               (C(13) + 6, C(15) + 2, D.oil_cask(4)),
               (C(14) + 8, C(16) + 4, D.oil_cask(5)), (C(6) + 4, C(15) + 2, D.crate(20, 20, seed=6)),
               (C(4) + 6, C(16) + 6, D.barrel(7, lying=True))],
    )
    # ==== floor 1: the store and the stove; an ice wall over the stair, two braziers to thaw it ====
    wall1 = (C(20), C(11) - 4, C(26), C(13) + 2)           # x0, y0, x1, y1 of the ice wall over the stair
    R['rime_1'] = dict(
        w=30, h=26, seed=136, kind='flags', wall='brick',
        floor=[('ell', C(15), C(17.5), C(13.5), C(7.5)), ('rect', C(14), C(24), C(16), C(26)),
               ('rect', C(21), C(9), C(25), C(13))],
        features=[(C(4), 'window_moon'), (C(9), 'slit'), (C(14), 'banner'), (C(17), 'slit'), (C(22), 'arch', C(11))],
        decals=[(wall1[0], wall1[1], ice_wall_decal(wall1[2] - wall1[0], wall1[3] - wall1[1], 1))],
        block=[wall1],
        dress=[(C(4) + 4, C(14) + 6, D.tarp_stack(11)), (C(6) + 8, C(15) + 6, D.oil_cask(12)),
               (C(7) + 10, C(16) + 4, D.oil_cask(13)), (C(4) + 4, C(18) + 6, D.crate(20, 20, seed=14)),
               (C(9) + 2, C(20) + 4, D.sacks(15, n=3)), (C(24) + 6, C(19) + 6, D.barrel(16, lying=True)),
               (C(25) + 2, C(17) + 6, D.crate(18, 18, seed=17))],
        doors=[(22, 10), (23, 10)],
        alts=[('thaw', dict(decals=[(wall1[0], wall1[1], thaw_decal(wall1[2] - wall1[0], wall1[3] - wall1[1], 2))]),
               [(x, y) for x in range(20, 26) for y in (10, 11, 12, 13)], 'walk')],
    )
    # ==== floor 2: the keeper's rooms (Liss's coat on its stand, her bunk, the log desk);
    # the stair up is sealed with ice (the seal opens for a keeper's lamp: Mira goes on alone) ====
    seal = (C(20), C(9) - 4, C(25), C(11) + 4)
    R['rime_2'] = dict(
        w=28, h=24, seed=138, kind='flags', wall='brick',
        floor=[('ell', C(14), C(16), C(12.5), C(6.5)), ('rect', C(4), C(18), C(6), C(24)),
               ('rect', C(21), C(9), C(24), C(11))],
        features=[(C(21), 'arch', C(11)), (C(6), 'window_moon'), (C(10), 'banner'), (C(14), 'window_moon'),
                  (C(17), 'rack')],
        decals=[(seal[0], seal[1], seal_decal(seal[2] - seal[0], seal[3] - seal[1], 3))],
        block=[seal],
        inlays=[('puddle', C(9), C(19), 14, 5)],
        dress=[(C(7) - 2, C(12) - 28 - 22, D.stove(21, pipe=22)),
               (C(10) + 2, C(18) + 2, D.bunk(23, blanket=TF.RED[0:2], kind='made', things=[('book', 6, 22, TF.NAVY[1])])),
               (C(13) + 6, C(11) + 4, D.desk(34, 18, seed=24, things=[('openbook', 3, 2), ('ink', 16, 4), ('lamp', 24, -2)])),
               (C(14) + 6, C(10) + 2, D.chair('s')), (C(19) + 2, C(12) + 4, D.coatstand(coat=TF.NAVY)),
               (C(17) + 6, C(18) + 6, D.sea_chest(25, w=22)), (C(22), C(17) + 4, D.footlocker(26))],
        doors=[(21, 10), (22, 10), (23, 10)],
        alts=[('open', dict(decals=[(seal[0], seal[1], seal_decal(seal[2] - seal[0], seal[3] - seal[1], 3, open_=True))]),
               [(x, y) for x in range(20, 25) for y in (9, 10, 11)], 'walk')],
    )
    # ==== floor 3: the frozen gallery (Mira alone): a ring of ice pillars, braziers dark ====
    R['rime_3'] = dict(
        w=26, h=24, seed=140, kind='flags', wall='brick',
        floor=[('ell', C(13), C(16), C(11.5), C(6.5)), ('rect', C(12), C(22), C(14), C(24)),
               ('rect', C(3), C(9), C(6), C(12))],
        features=[(C(4), 'arch', C(11)), (C(9), 'window_moon'), (C(13), 'window_moon'), (C(17), 'window_moon'),
                  (C(21), 'window_moon')],
        decals=[(C(x), C(y) - 8, ice_wall_decal(16, 22, 10 + i))
                for i, (x, y) in enumerate(((8, 14), (17, 14), (6, 17), (19, 17), (9, 19), (16, 19)))],
        block=[(C(x), C(y) - 2, C(x) + 16, C(y) + 14)
               for (x, y) in ((8, 14), (17, 14), (6, 17), (19, 17), (9, 19), (16, 19))],
        doors=[(4, 10), (5, 10)],
    )
    # ==== the lamp room: the frozen dais, the keeper's chair, Liss's log ====
    R['rime_top'] = dict(
        w=22, h=24, seed=142, kind='flags', wall='brick',
        floor=[('ell', C(11), C(16), C(9.5), C(6.5)), ('rect', C(10), C(22), C(12), C(24))],
        features=[(C(4), 'window_moon'), (C(8), 'window_moon'), (C(13), 'window_moon'), (C(17), 'window_moon')],
        decals=[(C(11) - 22, C(13.5) - 18, dais_frozen())],
        block=[(C(10), C(13), C(12), C(14.5))],
        inlays=[('puddle', C(6), C(18), 12, 4), ('puddle', C(16), C(19), 10, 4)],
        dress=[(C(15) + 6, C(11) + 4, D.desk(34, 18, seed=54, things=[('openbook', 3, 2), ('lamp', 24, -2)])),
               (C(16) + 6, C(10) + 2, D.chair('s')), (C(3) + 6, C(14) - 4, D.oil_cask(51)),
               (C(4) + 8, C(15), D.oil_cask(52)), (C(6) + 6, C(15) + 6, D.wick_spool())],
    )
    return R


ROOM_SETS = {
    'rime_out': ('rime_isle',),
    'rime_in': ('rime_1',),
    'rime_mid': ('rime_2',),
    'rime_hi': ('rime_3', 'rime_top'),
}
PROPS = {'rime_out': {'crate'}, 'rime_in': {'crate', 'keg', 'brazier'}, 'rime_mid': set(), 'rime_hi': set()}


def build_rime(name, outdir=None):
    """Build one Rime Light tileset with the tower kit under this file's rooms and dressing."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells)
    saved2 = (TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'])
    TF.wall_strip = TT._wall_strip_z(saved2[0])
    TF.paint_room = TT._paint_room_z(saved2[1])
    TF.PALS = DRESS['rime']
    TF.DARK, TF.LIGHT = TF._shift_maps()
    specs = rooms()
    base_cells = saved[6]

    def room_cells(rn, spec):
        sp = {k: v for k, v in spec.items() if k != 'alts'}
        rows, cells = base_cells(rn, sp)
        for nm, cv, attr in TT.paint_alts(rn, spec):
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
                data[rn + ':alts'] = TT.ALTS.get(rn, {})
            json.dump(data, open(path, 'w'), indent=0)
        return ts
    finally:
        TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells = saved
        TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'] = saved2
