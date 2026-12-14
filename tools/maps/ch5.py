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
    Admiralty's marker road (the old causeway) runs from Veil's dry harbour
    north to the fort's rock; off the road lie the beached cutter Kestrel,
    a whale's ribs, kelp and tide pools."""
    from ch2 import mud_field, scatter, tidy, MUDS, mud_pattern, al4
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'art'))
    from pixel import value_noise
    rnd = random.Random(51)
    m = Map('shoals', 'seabed_road', 60, 46, 'mud', music='SONG_SHOALS', encounters='shoals', flags='night',
            title='The Shoals')
    mud_field(m, 23)
    nz = value_noise(m.w, m.h, 5, seed=31, wrap=False)
    # the fort's rock across the north, cut by the causeway's ramp
    for x in range(m.w):
        depth = 4.5 + 1.8 * math.sin(x * 0.21) + 1.3 * math.sin(x * 0.53 + 2) + 2.2 * nz[2][x]
        if 26 <= x <= 34:
            depth = min(depth, 2 + abs(x - 30) * 0.9)
        for y in range(int(depth)):
            if not (28 <= x <= 32):
                m.set(x, y, 'isle')
    # the Veil cliffs in the south-east corner and a reef along the west
    for y in range(m.h):
        w = 3.5 + 2.2 * math.sin(y * 0.19 + 1) + 1.4 * math.sin(y * 0.47) + 1.5 * nz[y][4]
        for x in range(int(w)):
            m.set(x, y, 'isle')
    tidy(m, 'isle', passes=4)
    # the deep channel cutting across the south-west (straight and 45-degree runs)
    y0, runs = 46, [(5, 0), (3, -1), (4, 0), (3, -1), (6, 0), (2, -1), (5, 0)]
    x = 6
    for n, d in runs:
        for _ in range(n):
            for yy in range(y0 - 3, m.h):
                if m.get(x, yy) in MUDS:
                    m.set(x, yy, 'trench')
            x += 1
            y0 += d
    # the Admiralty marker road: the old causeway, three slabs wide, sunk in places
    pts = [(52, 45), (52, 38), (46, 32), (46, 25), (38, 17), (38, 10), (31, 3), (30, 2), (30, 0)]
    cells = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        for k in range(n + 1):
            cells.append((round(ax + (bx - ax) * k / n), round(ay + (by - ay) * k / n)))
    sunk = set(range(34, 36)) | set(range(20, 22))
    for (cx, cy) in cells:
        if cy in sunk:
            for dx in (-1, 0, 1):
                if rnd.random() < 0.35 and m.get(cx + dx, cy) in MUDS:
                    m.set(cx + dx, cy, rnd.choice(('slab', 'slab_1', 'slab_2')))
            continue
        for dx in (-1, 0, 1):
            m.set(cx + dx, cy, 'causeway')
    for (cx, cy) in cells[3::6]:                       # the Admiralty's marker posts
        if 3 < cy < 43 and cy not in sunk:
            for side in (-2, 2):
                if m.get(cx + side, cy) in MUDS:
                    m.set(cx + side, cy, 'post')
                    break
    # a side trail west to the beached cutter
    m.curve([(39, 15), (30, 14), (22, 17), (15, 20)], 'trail', width=2.0, on=MUDS)
    # painted stamps (64-px ground grid)
    for nm, (sx, sy) in (('islet_r', (20, 6)), ('islet_s', (48, 12)), ('islet_s', (10, 38)), ('pond_r', (24, 28)),
                         ('pond_c', (40, 36)), ('bar_a', (13, 31)), ('bar_b', (55, 22)), ('wetp_a', (32, 24)),
                         ('wetp_b', (44, 6)), ('wetp_a', (22, 40))):
        pic(m, nm, al4(sx), al4(sy))
    # the Kestrel (Tamsin's first cutter) beached on her side; a whale's ribs
    pic(m, 'smack', 12, 18)
    pic(m, 'whale', 30, 37)
    scatter(m, rnd, ('kelp', 'kelp', 'kelp_b', 'coral', 'staghorn', 'seafan', 'anemone', 'shells', 'fishbones'),
            90, 5, 4, 52, 38)
    scatter(m, rnd, ('boulder', 'spire', 'boulder'), 14, 6, 6, 50, 36, clear=2)
    for (cx, cy) in ((52, 44), (52, 45), (51, 44), (53, 44), (51, 45), (53, 45), (30, 1), (29, 1), (31, 1),
                     (30, 0), (29, 0), (31, 0), (39, 15), (38, 15)):
        m.set(cx, cy, 'causeway')
    # the halfway shrine: a lantern on a rock ring
    for (cx, cy) in ((42, 28), (44, 27), (41, 30), (45, 30)):
        m.set(cx, cy, 'boulder')
    m.set(43, 29, 'causeway'); m.set(43, 30, 'causeway'); m.set(42, 29, 'causeway'); m.set(44, 29, 'causeway')
    m.npc(43, 29, 'lantern', 'down', 'still', 'a_shrine')               # 1
    m.npc(36, 12, 'soldier', 'left', 'pace_h', 's5_patrol')             # 2 (an Admiralty picket)
    m.set(14, 21, 'mcairn'); m.sign(14, 21, 's5_kestrel')
    m.chest(16, 22, 'strong_tonic', 2)
    m.chest(9, 17, 'oil_cask')
    m.chest(57, 30, 'tide_draught')
    m.chest(22, 7, 'storm_jar', 2)
    for wx in range(49, 56):
        m.trigger(wx, 45, 's5_back')                   # Veil is behind them (Solenne sends them out by boat)
    for wx in (29, 30, 31):
        m.warp(wx, 0, 'fort_gate', GATE_FROM_SHOALS[0], GATE_FROM_SHOALS[1], 'up')
    m.init = 's5_init'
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
    m.trigger(2, 18, 'f5_yard_first', 'unless YARD_SEEN')
    m.trigger(2, 19, 'f5_yard_first', 'unless YARD_SEEN')
    m.npc(24, 16, 'soldier', 'right', 'pace_h', 'f5_yard_marine')        # 1
    m.npc(14, 27, 'soldier', 'down', 'pace_v', 'f5_yard_marine')         # 2
    m.npc(41, 28, 'soldier', 'left', 'pace_v', 'f5_yard_marine')         # 3
    m.init = 'f5_yard_init'
    m.write()


def cells_1():
    m = fort_map('fort_cells_1', encounters='fort_solo', seed=4)
    # Mira's cell door: copied open from the hidden painted alternate in Tamsin's scene
    m.set(34, 0, 'fort_cells_1_open_4_8'); m.set(35, 0, 'fort_cells_1_open_4_9')   # row 0: seen only from the kennel door
    props(m, [(3, 5, 'bucket'), (6, 7, 'chains'), (9, 5, 'bucket'), (25, 5, 'chains'), (20, 13, 'brazier'),
              (8, 13, 'bench'), (16, 11, 'table'), (17, 11, 'chair'), (28, 14, 'brazier')])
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
    m.npc(10, 6, 'sailor', 'down', 'still', 'f5_prisoner1')             # 1 a Gallow mud-salvager
    m.npc(18, 5, 'elder', 'down', 'still', 'f5_prisoner2')              # 2 an old lamp-keeper from Skerry
    m.npc(12, 12, 'soldier', 'right', 'pace_h', 'f5_guard', 'unless GUARDS_GONE')      # 3
    m.npc(24, 11, 'soldier', 'left', 'pace_h', 'f5_guard', 'unless GUARDS_GONE')       # 4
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
    m.init = 'f5_kennels_init'
    m.write()


def cells_2():
    m = fort_map('fort_cells_2', music='SONG_FORT', encounters='fort_solo', seed=6)
    props(m, [(6, 6, 'brazier'), (13, 8, 'bucket'), (5, 14, 'table'), (6, 14, 'chair'), (8, 13, 'seachest'),
              (13, 14, 'chains')])
    for x in (4, 5):
        m.warp(x, 0, 'fort_cells_1', 31, 16, 'up')
    m.npc(19, 17, 'hob', 'up', 'still', 'f5_hob', 'unless HOB_FREED')     # 1
    for x in (16, 17, 18):
        m.trigger(x, 11, 'f5_oubliette', 'unless HOB_FREED')
    m.init = 'f5_cells2_init'
    m.write()


def chartroom():
    m = fort_map('fort_chartroom', seed=7)
    pic(m, 'maptable', 12, 7)
    props(m, [(4, 5, 'table'), (5, 5, 'chair'), (20, 5, 'table'), (21, 5, 'chair'), (3, 11, 'seachest'),
              (22, 11, 'candle'), (16, 5, 'fdesk'), (9, 11, 'chair')])
    m.sign(16, 5, 'f5_codebook')
    m.sign(12, 7, 'f5_maptable'); m.sign(13, 7, 'f5_maptable'); m.sign(12, 8, 'f5_maptable'); m.sign(13, 8, 'f5_maptable')
    for x in (12, 13):
        m.warp(x, 15, 'fort_yard', 7, 9, 'down')
        m.trigger(x, 12, 'f5_pell', 'unless PELL_FREED')
    m.npc(10, 6, 'pell', 'down', 'still', 'f5_pell_talk', 'unless PELL_FREED')       # 1
    m.npc(8, 7, 'soldier', 'right', 'still', 'f5_pell_talk', 'unless PELL_FREED')     # 2
    m.npc(15, 9, 'soldier', 'left', 'still', 'f5_pell_talk', 'unless PELL_FREED')     # 3
    m.write()


def barracks():
    m = fort_map('fort_barracks', seed=8)
    beds = [(3, 5), (5, 5), (7, 5), (24, 5), (26, 5), (28, 5), (3, 13), (5, 13), (7, 13), (24, 13), (26, 13), (28, 13)]
    for i, (x, y) in enumerate(beds):
        m.set(x, y, 'bunk_z' if i % 3 != 1 else 'bunk')
    props(m, [(12, 6, 'table'), (13, 6, 'bench'), (19, 6, 'table'), (18, 6, 'bench'), (10, 13, 'seachest'),
              (21, 13, 'seachest'), (16, 5, 'brazier')])
    m.set(28, 9, 'bunk'); m.sign(28, 9, 'f5_tamsin_bunk')
    m.sign(11, 3, 'f5_roster'); m.sign(20, 3, 'f5_orders')
    for (x, y), sc in zip(((3, 5), (24, 5), (7, 13), (26, 13)), ('f5_bunk_letter', 'f5_bunk_dice', 'f5_bunk_boots', 'f5_bunk_lamp')):
        m.sign(x, y, sc)                                            # the marines' bunks: night nought, from below
    for x in (15, 16):
        m.warp(x, 17, 'fort_yard', 10, 22, 'down')
    m.npc(5, 9, 'soldier', 'right', 'still', 'f5_sleeper')      # 1 a marine on watch, asleep at his post
    m.write()


def armoury():
    m = fort_map('fort_armoury', seed=9)
    props(m, [(4, 6, 'keg'), (5, 6, 'keg'), (16, 6, 'shot'), (17, 6, 'cannon'), (8, 9, 'crate'), (14, 9, 'crate')])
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
        props(m, [(5, 7, 'siglamp'), (7, 6, 'siglamp'), (12, 6, 'siglamp'), (14, 7, 'siglamp'), (4, 11, 'crate')])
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
        props(m, [(8, 6, 'siglamp'), (11, 6, 'siglamp'), (14, 8, 'telescope'), (6, 12, 'crate')])
        m.sign(14, 8, 'f5_telescope')
        m.sign(8, 6, 'f5_argus_engine'); m.sign(11, 6, 'f5_argus_engine')
    m.init = ('f5_sig1_init', 'f5_sig2_init', 'f5_sigtop_init')[n]
    m.write()


def keep_1():
    m = fort_map('fort_keep_1', music='SONG_FORT', seed=13)
    props(m, [(6, 7, 'brazier'), (27, 7, 'brazier'), (6, 18, 'brazier'), (27, 18, 'brazier'),
              (10, 6, 'chair'), (23, 6, 'chair')])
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
    pic(m, 'maptable', 12, 7)
    props(m, [(19, 6, 'fdesk'), (20, 6, 'chair'), (5, 6, 'seachest'), (21, 12, 'candle'), (4, 12, 'candle')])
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


def main():
    shoals()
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
