#!/usr/bin/env python3
"""Chapter 5 maps: the Shoals (the dry sea from Veil to the fort) and Fort
Corvane, whose rooms are painted whole by tools/art/ts_fort.py (shell() lays
a painted room; props, people, doors and triggers go on top).

Run: python3 tools/maps/ch5.py   (writes assets/maps/*.map; build.py runs it)

Hidden copytile sources: a painted room's alternate cells (an opened cell
door, the raised keep portcullis: ts_fort 'alts') sit in rows 0-1 of the map,
which the camera never shows (the walkable area starts lower down).
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map, pic, ROOT  # noqa: E402

ROOMS_JSON = os.path.join(ROOT, 'build', 'gfx', 'fort_rooms.json')

# connections (assets/scripts/ch5.evt uses these too)
SHOALS_FROM_VEIL = (52, 43)
SHOALS_FROM_FORT = (30, 1)
VEIL_FROM_SHOALS = (42, 43)
GATE_FROM_SHOALS = (16, 28)
YARD_FROM_CELLS = (1, 18)
CELLS_FROM_YARD = (34, 12)
KESTREL = (8, 17)                   # the beached cutter's top-left cell (8x3)
KESTREL_HATCH = (11, 19)            # its hatch: the one walkable cell (a door)
SHRINE = (44, 32)                   # the halfway shrine's lantern (actor 1)


def tileset_of(room):
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'art'))
    import ts_fort
    for ts, rooms in ts_fort.ROOM_SETS.items():
        if room in rooms:
            return ts
    raise KeyError(room)


def shell(m, room, vary_seed=1):
    """Lay a painted fort room: cells <room>_<x>_<y>, plain floor ('f', or 'g'
    mirrored) or mass ('m')."""
    data = json.load(open(ROOMS_JSON))
    fl = data[room + ':floor']
    rnd = random.Random(vary_seed)
    for y, row in enumerate(data[room]):
        for x, ch in enumerate(row):
            if ch == 'f':
                m.set(x, y, fl if rnd.random() < 0.7 else fl + '2')
            elif ch == 'g':
                m.set(x, y, fl + '~h')
            elif ch == 'm':
                m.set(x, y, 'void')
            else:
                m.set(x, y, f'{room}_{x}_{y}')


def fort_map(room, music='SONG_FORT', encounters='fort_quiet', title='Fort Corvane', flags='', seed=1):
    data = json.load(open(ROOMS_JSON))
    rows = data[room]
    if not encounters.endswith('_quiet'):          # painted floors carry no encounter attribute
        flags = (flags + ' encall').strip()
    m = Map(room, tileset_of(room), len(rows[0]), len(rows), 'void', music=music, encounters=encounters,
            title=title, flags=flags)
    shell(m, room, seed)
    return m


def reach_skip(m, pts):
    """Mark points the reach check should ignore (people seen through bars)."""
    p = os.path.join(ROOT, 'assets', 'maps', f'{m.name}.map')
    lines = open(p).read().split('\n')
    lines[1:1] = [f'# reach: skip {x} {y}' for (x, y) in pts]
    open(p, 'w').write('\n'.join(lines))


def props(m, items):
    for (x, y, t) in items:
        m.set(x, y, t)


# ---------------------------------------------------------------------------
def shoals():
    """The Shoals: the dry sea between Veil and the fort, at night. The
    Admiralty's marker road (the old causeway) winds from Veil's dry harbour
    north to the fort's rock; off the road lie the beached cutter Kestrel,
    a whale's ribs, kelp and tide pools.

    Drawn like the Flats (art ch5-r2): the fort's rock and the west and east
    reefs are one coast each, authored per row as flat, 2:1 and 1:2 runs
    (ch2.coast_rows) with slanted faces (slope_faces) and rim cells
    (rim_slopes), dune tops (seabed_shoals palette); the causeway is one
    continuous 2-wide road of straight, 2:1 and 1:2 runs with its own edge
    pieces (mapkit.slope_run, 'causeway_s1/s2'); the south-west channel has
    1:2 banks (mapkit.river) round a sandbar; props cluster round the
    landmarks (wreck, whale, shrine, picket, channel) instead of an even
    scatter."""
    from ch2 import mud_field, tidy, MUDS, mud_pattern, al4, coast_rows, slope_faces, rim_slopes
    from mapkit import slope_run, bank_cols, river
    rnd = random.Random(51)
    W, H = 60, 46
    m = Map('shoals', 'seabed_shoals', W, H, 'mud', music='SONG_SHOALS', encounters='shoals', flags='night',
            title='The Shoals')
    mud_field(m, 23)

    # ---- the coasts: the fort's rock comes down both sides of the gate ramp
    # (x 28-32 open at row 0) and runs on south as the west and east reefs ----
    west = coast_rows(28, [('v', 1), ('dl2', 2), ('dl12', 4), ('dl2', 2), ('dl12', 4), ('dr12', 4), ('v', 3),
                           ('dr2', 1), ('dr12', 2), ('v', 2), ('dl2', 2), ('v', 4), ('dr12', 4), ('v', 2),
                           ('dl12', 2), ('v', 4)], lo=2, hi=30)
    east = coast_rows(27, [('v', 1), ('dl12', 4), ('dl2', 2), ('dl12', 4), ('dl2', 2), ('dr12', 4), ('v', 3),
                           ('dl12', 2), ('dr2', 1), ('dr12', 4), ('v', 3), ('dl2', 1), ('v', 8)],
                      lo=2, hi=30)                     # mirrored: first plateau cell x = 60 - e
    assert len(west) >= H and len(east) >= H, (len(west), len(east))
    ws, wr, es, er = {}, {}, {}, {}
    for y in range(H):
        (ew, tw), (ee, te) = west[y], east[y]
        xe = W - ee
        for x in range(W):
            if x < ew or x >= xe:
                m.set(x, y, 'isle')
        if tw:
            (ws if tw[0][0] == 's' else wr)[y] = (ew, tw[0], tw[1])
        if te:
            (es if te[0][0] == 's' else er)[y] = (xe, te[0], te[1])
    tidy(m, 'isle', passes=1)
    slope_faces(m, ws)
    rim_slopes(m, wr)
    slope_faces(m, es, mirror=True)
    rim_slopes(m, er, mirror=True)

    # ---- the south-west channel: the last of the tide drains out through it;
    # each bank its own run of straight and 1:2 stretches, round a sandbar ----
    left = bank_cols([('v', 1), ('l', 2), ('v', 2), ('l', 2), ('v', 2), ('r', 1), ('v', 2), ('r', 1), ('v', 3)],
                     30, 16)
    right = bank_cols([('v', 1), ('r', 1), ('v', 2), ('l', 2), ('v', 1), ('l', 1), ('v', 2), ('r', 2), ('v', 2),
                       ('r', 1), ('v', 4)], 30, 18)
    river(m, 'trench', left, right, keep=('isle',))

    # ---- the causeway: the Admiralty marker road, one continuous road of
    # broken slabs from the gate ramp to Veil's harbour ----
    CW = MUDS + ('trench',)
    p = m.runs((29, 0), [(4, 0, 1)], 'causeway', on=CW)
    p = slope_run(m, *p, 4, 1, 2, t='causeway', on=CW)
    p = m.runs(p, [(3, 0, 1)], 'causeway', on=CW)
    p = slope_run(m, *p, 3, 1, 1, t='causeway', on=CW)
    p = m.runs(p, [(4, 0, 1)], 'causeway', on=CW)
    p = slope_run(m, *p, 3, 1, 2, t='causeway', on=CW)
    p = slope_run(m, *p, 2, 1, 1, t='causeway', on=CW)
    p = m.runs(p, [(4, 0, 1)], 'causeway', on=CW)
    p = slope_run(m, *p, 5, 1, 2, t='causeway', on=CW)
    assert p == (51, 44), p
    for (cx, cy) in ((28, 0), (31, 0), (28, 1), (31, 1), (50, 45), (53, 45)):
        m.set(cx, cy, 'causeway')                    # the ends widen where the road meets ramp and harbour
    # where the road sinks: a slab gone here and there (mud with a tilted slab in
    # the hole, the road's edge breaking round it) and slabs fallen off its sides
    brnd = random.Random(52)
    road = [(x, y) for y in range(4, 42) for x in range(W) if m.get(x, y) == 'causeway'
            and m.get(x, y - 1) == 'causeway' and m.get(x, y + 1) == 'causeway']
    holes = []
    for (x, y) in brnd.sample(road, len(road)):
        if len(holes) < 14 and all(abs(x - hx) + abs(y - hy) > 4 for hx, hy in holes):
            holes.append((x, y))
            m.set(x, y, brnd.choice(('slab', 'slab_1', 'slab_2')))
    side = [(x, y) for y in range(3, 43) for x in range(W) if m.get(x, y) in MUDS
            and any(str(m.get(x + dx, y)).startswith('causeway') for dx in (-1, 1))]
    for (x, y) in brnd.sample(side, 12):
        m.set(x, y, brnd.choice(('slab', 'slab_1', 'slab_2')))

    # ---- the side trail to the Kestrel ----
    TR = MUDS
    p = m.runs((11, 20), [(4, 1, 0)], 'trail', on=TR)
    p = slope_run(m, *p, 2, 1, -1, on=TR)
    p = m.runs(p, [(4, 1, 0)], 'trail', on=TR)
    p = slope_run(m, *p, 2, 1, -1, on=TR)
    p = m.runs(p, [(4, 1, 0)], 'trail', on=TR)

    # ---- landmarks ----
    pic(m, 'kestrel', KESTREL[0], KESTREL[1])          # Tamsin's first cutter, beached (hatch: KESTREL_HATCH)
    pic(m, 'whale', 24, 32)                           # a whale's ribs above the channel
    pic(m, 'bar_a', 19, 39)                           # a sandbar on the inside of the channel's bend
    pic(m, 'smack', 50, 19)                           # a fishing smack under the east reef
    for nm, (sx, sy) in (('pond_r', (20, 26)), ('pond_c', (52, 24)), ('islet_s', (36, 36)),
                         ):                 # (bar_b, a pale lens on open mud, read as ice: gone, ch5-6 art r1)
        pic(m, nm, al4(sx), al4(sy))

    def put(x, y, t):
        if m.get(x, y) in MUDS and (x, y) not in keep:
            m.set(x, y, t)
    # props in clusters round the landmarks, a few strays between
    clusters = [
        (KESTREL[0] + 4, KESTREL[1] + 1, 4, ('barrel', 'crate', 'anchor', 'barrel', 'shells', 'fishbones'), 7),
        (26, 34, 4, ('fishbones', 'shells', 'boulder', 'shells', 'kelp_b'), 6),        # the whale
        (44, 32, 3, ('boulder', 'spire', 'cairn'), 3),                                # the shrine
        (37, 11, 3, ('crate', 'barrel', 'crate'), 3),                                 # the picket's camp
        (17, 34, 4, ('kelp', 'kelp_b', 'kelp_c', 'seafan', 'anemone'), 9),            # channel head
        (23, 44, 4, ('kelp', 'kelp_d', 'kelp_e', 'staghorn'), 6),                     # channel mouth
        (51, 31, 4, ('kelp', 'kelp_b', 'coral', 'seafan'), 6),                        # under the east reef
        (32, 22, 4, ('staghorn', 'coral', 'seafan', 'shells'), 6),
        (12, 12, 3, ('shells', 'fishbones', 'kelp_c'), 4),
        (8, 28, 3, ('coral', 'staghorn', 'anemone', 'kelp_f'), 6),                    # under the west reef
        (19, 11, 3, ('kelp', 'kelp_b', 'shells', 'spire'), 6),
        (31, 27, 3, ('boulder', 'kelp', 'kelp_c'), 4),
    ]
    keep = {(16, 23), (6, 21), (55, 28), (22, 7), (13, 22), (14, 22), (16, 24), SHRINE, (SHRINE[0], SHRINE[1] + 1),
            (KESTREL_HATCH[0], KESTREL_HATCH[1] + 1), (36, 12), (35, 12), (37, 12)}   # chests, sign, people
    for cx, cy, r, tiles, n in clusters:
        for _ in range(n * 30):
            if n <= 0:
                break
            a, d = rnd.uniform(0, 6.283), r * rnd.random() ** 0.7
            x, y = round(cx + d * math.cos(a)), round(cy + d * 0.8 * math.sin(a))
            if (x, y) not in keep and all(m.get(x + dx, y + dy) in MUDS + tuple(tiles) and (dx == dy == 0 or m.get(x + dx, y + dy) in MUDS)
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                m.set(x, y, rnd.choice(tiles)); n -= 1
    for (x, y) in ((40, 20), (44, 40), (14, 14), (35, 31), (48, 13), (27, 20), (9, 40)):
        put(x, y, rnd.choice(('kelp', 'shells', 'boulder', 'kelp_b')))
    # dune tops: thrift, lichen, gorse and the odd cairn, kept off the lip
    irnd = random.Random(57)
    for y in range(1, H - 3):
        for x in range(1, W - 1):
            if all(m.get(x + dx, y + dy) == 'isle' for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2, 3)):
                r = irnd.random()
                if r < 0.06:
                    m.set(x, y, 'thrift')
                elif r < 0.10:
                    m.set(x, y, 'ilichen')
                elif r < 0.13:
                    m.set(x, y, 'gorse')
                elif r < 0.14:
                    m.set(x, y, 'cairn')
    # the road's marker posts and slabs broken off where it sinks into the mud
    for (x, y) in ((28, 5), (36, 14), (38, 21), (41, 26), (45, 33), (49, 39)):
        put(x, y, 'post')
    for (x, y) in ((32, 9), (35, 12), (44, 27), (48, 35), (50, 41), (31, 3), (37, 18)):
        put(x, y, rnd.choice(('slab', 'slab_1', 'slab_2')))

    # the halfway shrine: a lantern on a rock ring beside the road
    for (cx, cy) in ((43, 31), (42, 32), (43, 33)):
        m.set(cx, cy, 'boulder')
    m.set(SHRINE[0], SHRINE[1], 'slab'); m.set(SHRINE[0] + 1, SHRINE[1], 'slab_1')
    m.npc(SHRINE[0], SHRINE[1], 'lantern', 'down', 'still', 'a_shrine')     # 1
    m.npc(36, 12, 'marine', 'left', 'pace_h+watch', 's5_patrol')                 # 2 (an Admiralty picket)
    m.set(13, 22, 'mcairn'); m.sign(13, 22, 's5_kestrel')
    m.chest(16, 23, 'strong_tonic', 2)
    m.chest(6, 21, 'oil_cask')
    m.chest(55, 28, 'tide_draught')
    m.chest(22, 7, 'storm_jar', 2)
    for wx in range(49, 56):
        m.trigger(wx, 45, 's5_back')                   # Veil is behind them (Solenne sends them out by boat)
    for wx in (29, 30, 31):
        m.warp(wx, 0, 'fort_gate', GATE_FROM_SHOALS[0], GATE_FROM_SHOALS[1], 'up')
    m.warp(KESTREL_HATCH[0], KESTREL_HATCH[1], 'kestrel', 7, 9, 'up')   # into the Kestrel's cabin (side area)
    m.init = 's5_init'
    # quiet silt in the open middles, away from the reefs, the road and the props (ch5-6 field art r1:
    # one crack texture covered the whole map); the cracks stay where the ground is busy
    from pixel import value_noise as _vn
    sn = _vn(W, H, 7, seed=61, wrap=False)
    quiet = [(x, y) for y in range(2, H - 2) for x in range(2, W - 2)
             if sn[y][x] < 0.46 and all(m.get(x + dx, y + dy) in MUDS for dy in range(-1, 2) for dx in range(-1, 2))]
    for (x, y) in quiet:
        m.set(x, y, 'silt')
    tidy(m, 'silt', passes=1)
    mud_pattern(m, 0)
    m.write()


# ---------------------------------------------------------------------------
def gate():
    m = fort_map('fort_gate', music='SONG_SHOALS', encounters='shoals_quiet', flags='night', seed=2)
    props(m, [(12, 13, 'brazier'), (27, 13, 'brazier'), (6, 16, 'crate'), (33, 15, 'keg'), (34, 16, 'crate')])
    for x in range(13, 21):
        m.warp(x, 29, 'shoals', SHOALS_FROM_FORT[0], SHOALS_FROM_FORT[1] + 1, 'down')
    for x in range(16, 24):
        m.trigger(x, 15, 'f5_capture', 'unless CAPTURED')
    for x in range(14, 26):
        m.trigger(x, 21, 'f5_talk_walls', 'unless TALK_WALLS')    # party talk on the causeway (Ch5 r2)
    m.init = 'f5_gate_init'
    m.write()


def yard():
    m = fort_map('fort_yard', encounters='fort_quiet', flags='night beam', seed=3)   # the beam is the only source of yard fights
    # copytile sources (rows 0-1 are never on screen): the keep's raised portcullis
    m.set(0, 0, 'fort_yard_open_23_7'); m.set(1, 0, 'fort_yard_open_24_7')
    m.set(0, 1, 'fort_yard_open_23_8'); m.set(1, 1, 'fort_yard_open_24_8')
    # guns along the walls, shot, crates whose shadows hide you from the Argus
    props(m, [(4, 11, 'cannon'), (5, 11, 'shot'), (19, 10, 'cannon'), (28, 10, 'cannon'), (29, 10, 'shot'),
              (44, 17, 'cannon'), (44, 27, 'cannon'), (3, 27, 'cannon'), (4, 28, 'shot'),
              (13, 13, 'keg'), (18, 15, 'crate'),
              (9, 26, 'sacks'),
              (16, 30, 'crate'), (17, 30, 'keg'), (38, 26, 'sacks'),
              (40, 25, 'crate'), (29, 18, 'crate'), (20, 21, 'brazier'), (28, 21, 'brazier'),
              (21, 32, 'brazier'), (26, 32, 'brazier')])
    for (cx, cy) in ((12, 12), (35, 12), (8, 25), (31, 29)):
        pic(m, 'crates', cx, cy)
    for y in (18, 19):
        m.warp(0, y, 'fort_cells_1', CELLS_FROM_YARD[0], CELLS_FROM_YARD[1], 'left')
    m.warp(7, 8, 'fort_chartroom', 12, 14, 'up')
    m.warp(10, 21, 'fort_barracks', 15, 16, 'up')
    m.warp(37, 21, 'fort_armoury', 10, 12, 'up')
    m.warp(39, 12, 'fort_signal_1', 9, 16, 'up')
    m.trigger(39, 13, 'f5_sigdoor', 'unless SIGNAL_DONE')
    m.warp(23, 8, 'fort_keep_1', 16, 22, 'up')
    m.warp(24, 8, 'fort_keep_1', 17, 22, 'up')
    for y in (13, 14):
        m.warp(47, y, 'fort_seagate', 4, 2, 'down')
        m.trigger(45, y, 'f5_seagate_shut', 'unless ARGUS_BEATEN')
    for x in (23, 24):
        m.trigger(x, 9, 'f5_keepgate', 'unless SIGNAL_DONE')
    for x in range(22, 26):
        m.trigger(x, 34, 'f5_maingate')
    # after the Argus fight: the turret stair beside the keep door, and the lever
    for x in (22, 25):
        m.trigger(x, 9, 'f5_lever', 'if ARGUS_BROKEN')
    for y in (17, 18, 19, 20):
        m.trigger(3, y, 'f5_argus', 'if HOB_FREED')
    for x in range(5, 10):
        m.trigger(x, 10, 'f5_talk_tower', 'unless TALK_TOWER')    # party talk below the chart room door (Ch5 r2)
    m.trigger(2, 18, 'f5_yard_first', 'unless YARD_SEEN')
    m.trigger(2, 19, 'f5_yard_first', 'unless YARD_SEEN')
    m.npc(24, 16, 'marine', 'right', 'pace_h+watch', 'f5_yard_marine')        # 1
    m.npc(14, 27, 'marine', 'down', 'pace_v+watch', 'f5_yard_marine')         # 2
    m.npc(41, 28, 'marine', 'left', 'pace_v+watch', 'f5_yard_marine')         # 3
    m.init = 'f5_yard_init'
    m.write()


def cells_1():
    m = fort_map('fort_cells_1', encounters='fort_solo', seed=4)
    # Mira's cell door: copied open from the hidden painted alternate in Tamsin's scene
    m.set(34, 0, 'fort_cells_1_open_4_8'); m.set(35, 0, 'fort_cells_1_open_4_9')   # row 0: seen only from the kennel door
    props(m, [(3, 5, 'bucket'), (6, 7, 'chains'), (9, 5, 'bucket'), (25, 5, 'chains'), (20, 13, 'brazier'),
              (8, 13, 'bench'), (28, 14, 'brazier')])                # the guards' table is painted (ts_fort)
    # the grate at the head of the lower stair (opened with the Cell Key)
    props(m, [(29, 17, 'bars'), (30, 17, 'bars'), (31, 17, 'bars_door'), (32, 17, 'bars')])
    m.reach_open = [(31, 17)]
    m.set(30, 18, 'fstairs_dn'); m.set(31, 18, 'fstairs_dn'); m.set(32, 18, 'fstairs_dn')
    for x in (30, 31, 32):
        m.warp(x, 18, 'fort_cells_2', 4, 1, 'down')
    m.trigger(31, 16, 'f5_grate')
    m.sign(13, 9, 'f5_rota'); m.sign(14, 9, 'f5_rota')
    m.warp(30, 7, 'fort_kennels', 12, 14, 'up')
    for y in (11, 12, 13):
        m.warp(35, y, 'fort_yard', YARD_FROM_CELLS[0], YARD_FROM_CELLS[1], 'right')
    m.sign(10, 9, 'f5_prisoner1'); m.sign(17, 9, 'f5_prisoner2')          # talk through the bars
    m.sign(20, 13, 'f5_brazier')                    # the guards' brazier: heal + save (whole-game review r1)
    m.npc(10, 6, 'sailor', 'down', 'still', 'f5_prisoner1')             # 1 a Gallow mud-salvager
    m.npc(18, 5, 'elder', 'down', 'still', 'f5_prisoner2')              # 2 an old lamp-keeper from Skerry
    m.npc(12, 12, 'marine', 'right', 'pace_h+watch', 'f5_guard', 'unless GUARDS_GONE')      # 3
    m.npc(24, 11, 'marine', 'left', 'pace_h+watch', 'f5_guard', 'unless GUARDS_GONE')       # 4
    m.init = 'f5_cells_init'
    m.write()
    reach_skip(m, [(10, 6), (18, 5)])


def kennels():
    m = fort_map('fort_kennels', encounters='fort_solo', seed=5)
    props(m, [(4, 6, 'bowl'), (8, 6, 'bowl'), (15, 6, 'bowl'), (2, 10, 'sacks'), (20, 11, 'bucket'),
              (5, 12, 'brazier'), (16, 12, 'brazier')])
    for x in (11, 12, 13):
        m.warp(x, 15, 'fort_cells_1', 30, 8, 'down')
    m.npc(19, 5, 'osk', 'down', 'still', 'f5_osk', 'unless OSK_FREED')   # 1
    # the watch hounds (gone after the kennel fight, f5_osk hides them)
    m.npc(5, 5, 'hound', 'down', 'still', 'f5_hound', 'unless OSK_FREED')     # 2 at a cage door
    m.npc(14, 5, 'hound', 'down', 'face', 'f5_hound', 'unless OSK_FREED')     # 3
    m.npc(10, 9, 'hound', 'right', 'pace_h', 'f5_hound', 'unless OSK_FREED')  # 4 loose on its chain
    m.init = 'f5_kennels_init'
    m.write()


def cells_2():
    m = fort_map('fort_cells_2', music='SONG_FORT', encounters='fort_solo', seed=6)
    props(m, [(6, 6, 'brazier'), (13, 8, 'bucket')])                  # furniture is painted (ts_fort dress)
    for x in (4, 5):
        m.warp(x, 0, 'fort_cells_1', 31, 16, 'up')
    m.npc(19, 17, 'hob', 'up', 'still', 'f5_hob', 'unless HOB_FREED')     # 1
    for x in (16, 17, 18):
        # the side cells step Mira onto column 17 first (the reunion is staged over the pit mouth, 17,16)
        m.trigger(x, 11, {16: 'f5_oub_l', 18: 'f5_oub_r'}.get(x, 'f5_oubliette'), 'unless HOB_FREED')
    m.write()


def chartroom():
    m = fort_map('fort_chartroom', seed=7)
    # the sea table, the code-book desk and the rest are painted into the room (ts_fort dress)
    m.sign(16, 5, 'f5_codebook')
    m.sign(12, 7, 'f5_maptable'); m.sign(13, 7, 'f5_maptable'); m.sign(12, 8, 'f5_maptable'); m.sign(13, 8, 'f5_maptable')
    for x in (12, 13):
        m.warp(x, 15, 'fort_yard', 7, 9, 'down')
        m.trigger(x, 12, 'f5_pell', 'unless PELL_FREED')
    m.npc(10, 6, 'pell', 'down', 'still', 'f5_pell_talk', 'unless PELL_FREED')       # 1
    m.npc(8, 7, 'marine', 'right', 'still', 'f5_pell_talk', 'unless PELL_FREED')     # 2
    m.npc(15, 9, 'marine', 'left', 'still', 'f5_pell_talk', 'unless PELL_FREED')     # 3
    m.write()


def barracks():
    m = fort_map('fort_barracks', seed=8)
    # bunks, lockers, the mess and card tables are painted into the room (ts_fort dress); the signs sit
    # on the painted bunks
    m.sign(28, 9, 'f5_tamsin_bunk')
    m.sign(28, 8, 'f5_slops')                       # the sea chest at the bunk's head: the Ch5 shop (economy r1)
    m.sign(11, 3, 'f5_roster'); m.sign(20, 3, 'f5_orders')
    for (x, y), sc in zip(((3, 5), (24, 5), (7, 13), (26, 13)), ('f5_bunk_letter', 'f5_bunk_dice', 'f5_bunk_boots', 'f5_bunk_lamp')):
        m.sign(x, y, sc)                                            # the marines' bunks: night nought, from below
    for x in (15, 16):
        m.warp(x, 17, 'fort_yard', 10, 22, 'down')
    m.npc(5, 9, 'marine', 'right', 'still', 'f5_sleeper')      # 1 a marine on watch, asleep at his post
    m.init = 'f5_barracks_init'                                 # Crake sits on his stool
    m.write()


def armoury():
    m = fort_map('fort_armoury', seed=9)
    # kegs, the gun, shot, racks, crates and the bench are painted into the room (ts_fort dress)
    m.chest(3, 9, 'naval_pistol')
    m.chest(18, 9, 'officer_coat')
    m.chest(11, 5, 'firecracker', 3)
    for x in (10, 11):
        m.warp(x, 13, 'fort_yard', 37, 22, 'down')
        m.trigger(x, 10, 'f5_drone', 'unless DRONE_BEATEN')
    m.write()


def signal(n):
    nm = ('fort_signal_1', 'fort_signal_2', 'fort_signal_top')[n]
    m = fort_map(nm, encounters='fort' if n < 2 else 'fort_quiet', seed=10 + n)
    if n == 0:
        m.set(15, 9, 'fstairs_up'); m.warp(15, 9, 'fort_signal_2', 15, 10, 'left')
        props(m, [(5, 7, 'siglamp'), (7, 6, 'siglamp'), (12, 6, 'siglamp'), (14, 7, 'siglamp')])
        m.sign(5, 4, 'f5_sigboard'); m.sign(6, 4, 'f5_sigboard')
        m.sign(7, 6, 'f5_siglamps'); m.sign(12, 6, 'f5_siglamps')
        for x in (9, 10):
            m.warp(x, 17, 'fort_yard', 39, 13, 'down')
    elif n == 1:
        m.set(16, 10, 'fstairs_dn'); m.warp(16, 10, 'fort_signal_1', 14, 9, 'left')
        m.set(3, 10, 'fstairs_up'); m.warp(3, 10, 'fort_signal_top', 4, 10, 'right')
        for i, x in enumerate((5, 7, 9, 11, 13)):
            m.set(x, 6, f'halyard_{i}')                 # each with its flag folded on the cleat
            m.sign(x, 6, f'f5_halyard{i}')
    else:
        m.set(3, 10, 'fstairs_dn'); m.warp(3, 10, 'fort_signal_2', 4, 10, 'right')
        props(m, [(8, 6, 'siglamp'), (11, 6, 'siglamp'), (14, 8, 'telescope')])
        m.sign(14, 8, 'f5_telescope')
        m.sign(8, 6, 'f5_argus_engine'); m.sign(11, 6, 'f5_argus_engine')
    m.init = ('f5_sig1_init', 'f5_sig2_init', 'f5_sigtop_init')[n]
    m.write()


def keep_1():
    m = fort_map('fort_keep_1', music='SONG_FORT', seed=13)
    # the long table, braziers, hearth corner and card game are painted into the room (ts_fort dress)
    for i, x in enumerate((5, 11, 22, 28)):
        m.sign(x, 4, 'f5_portrait_keeper' if x == 22 else f'f5_portrait{i}')
    for x in (16, 17):
        m.warp(x, 23, 'fort_yard', 23 + (x - 16), 9, 'down')
    for y in (11, 12):
        m.warp(33, y, 'fort_keep_2', 3, 16, 'up')
        m.trigger(30, y, 'f5_vash', 'unless VASH_BEATEN')
    m.init = 'f5_keep1_init'
    m.write()


def keep_2():
    m = fort_map('fort_keep_2', music='SONG_CORVANE', seed=14)
    # the sea table, desk, stove, cot and the rest are painted into the room (ts_fort dress)
    for i, x in enumerate((4, 10, 14, 20)):
        m.sign(x, 3, 'f5_starchart')
    m.sign(19, 6, 'f5_letter')
    m.sign(12, 7, 'f5_corvane_map'); m.sign(13, 7, 'f5_corvane_map'); m.sign(12, 8, 'f5_corvane_map')
    m.sign(13, 8, 'f5_corvane_map')
    for x in (2, 3, 4):
        m.warp(x, 17, 'fort_keep_1', 32, 12, 'left')
    m.init = 'f5_keep2_init'
    m.write()


def seagate():
    m = fort_map('fort_seagate', music='SONG_FORT', encounters='fort_quiet', flags='night', seed=15)
    pic(m, 'crates', 8, 6)
    props(m, [(20, 6, 'keg'), (21, 6, 'sacks'), (25, 7, 'brazier'),
              (5, 7, 'brazier')])
    for x in (3, 4, 5):
        m.warp(x, 1, 'fort_yard', 45, 13, 'left')
    m.init = 'f5_seagate_init'
    m.write()


def kestrel():
    """The Kestrel's cabin (Ch5 r2 side area): Tamsin's first command, beached
    on the Shoals and stripped. Her log (the crew's home ports: the Kestrel crew
    quest, PLAN_CH5-8), a cot, a lamp somebody keeps lit, and a nest of shoal
    things that moved in when the sea went out."""
    # painted whole (ts_fort 'kestrel', Ch5 r2 art): the furniture is in the room's cells
    m = fort_map('kestrel', music='SONG_SHOALS', encounters='wreck_quiet', flags='night', title='The Kestrel')
    m.sign(8, 5, 's5_k_log')
    m.sign(12, 5, 's5_k_chest')
    m.sign(3, 8, 's5_k_cot')
    m.npc(5, 5, 'lantern', 'down', 'still', 's5_k_lamp')                 # 1 someone keeps it lit
    m.chest(13, 8, 'storm_jar', 2)
    for x in (5, 6, 7, 8, 9, 10):
        m.trigger(x, 7, 's5_k_nest', 'unless K_NEST')
    for x in (7, 8):
        m.warp(x, 11, 'shoals', KESTREL_HATCH[0], KESTREL_HATCH[1] + 1, 'down')
    m.write()


def main():
    shoals()
    kestrel()
    gate()
    yard()
    cells_1()
    kennels()
    cells_2()
    chartroom()
    barracks()
    armoury()
    for n in range(3):
        signal(n)
    keep_1()
    keep_2()
    seagate()


if __name__ == '__main__':
    main()
