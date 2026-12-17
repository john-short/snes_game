#!/usr/bin/env python3
"""Chapter 4 maps: the pilgrim road north from the abbey, then Veil, the island city of scholars. The city, the
Lamplighter's Rest (where Pell hides), Archivist Solenne's study and the
Archive Tower (the Stacks, the Reading Room, the Orrery Gallery, the Index).

Run: python3 tools/maps/ch4.py   (writes assets/maps/*.map; build.py runs it)
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map, pic, room, ROOT  # noqa: E402
from ch1 import window_light  # noqa: E402

PAVES = ('pave',) * 6 + ('pave2',) * 3 + ('pave3',)
MARBLES = ('marble',) * 5 + ('marble2',)

# connections (scripts in assets/scripts/ch4.evt use these too)
VEIL_FROM_ROAD = (23, 21)          # arriving up the sea road from the abbey (on veil_quay)
ROAD_FROM_ABBEY = (17, 69)         # the pilgrim road's south end (the abbey's sea-gate)
ROAD_FROM_VEIL = (18, 2)           # its north end, below Veil's quay steps
VEIL_INN_DOOR = (4, 14)
VEIL_GARDEN_DOOR = (35, 7)
STUDY_STAIR = (12, 4)


def vary(m, seed, pool, on, x=0, y=0, w=None, h=None):
    rnd = random.Random(seed)
    for yy in range(y, y + (h or m.h)):
        for xx in range(x, x + (w or m.w)):
            if m.get(xx, yy) in on:
                m.set(xx, yy, rnd.choice(pool))


def face(m, x, y, kind):
    """A two-cell feature in a face whose lower cell is (x, y)."""
    m.set(x, y - 1, kind + '2')
    m.set(x, y, kind)


ROOF_MAT = {'slate': ('roof', 'roof2', 'eave'), 'clay': ('roofr', 'roofr2', 'eaver'),
            'copper': ('roofc', 'roofc2', 'eavec')}


def building(m, rnd, x, y, w, roof_rows, ivy=0.0, mat='slate'):
    """Roofs (roof_rows) of one material (ROOF_MAT: slate, clay pantiles, green copper), an
    eave, then two rows of marble that become the face. Returns the y of the face's lower row."""
    r1, r2, eave = ROOF_MAT[mat]
    for yy in range(y, y + roof_rows):
        for xx in range(x, x + w):
            m.set(xx, yy, r1 if rnd.random() < 0.65 else r2)
    if roof_rows >= 3 and mat == 'slate':
        m.hline(x, y + 1, w, 'ridge')
    for xx in range(x + 1, x + w - 1):
        if rnd.random() < 0.12:
            m.set(xx, y + roof_rows - 1, rnd.choice(('dormer', 'dormer', 'dormer_lit')))
        elif rnd.random() < 0.06 and roof_rows >= 3:
            m.set(xx, y, 'chimney')
    m.hline(x, y + roof_rows, w, eave)
    m.rect(x, y + roof_rows + 1, w, 2, 'stone')
    fy = y + roof_rows + 2
    if ivy:
        for xx in range(x, x + w):
            if rnd.random() < ivy:
                face(m, xx, fy, 'ivy')
    return fy


def shelves(m, rnd, x, y, w, kinds=('shelf', 'shelf', 'shelf', 'shelf_b', 'shelf_l')):
    """A free-standing run of bookcases two cells tall (top at y)."""
    for xx in range(x, x + w):
        k = rnd.choice(kinds)
        m.set(xx, y, k + '2')
        m.set(xx, y + 1, k)


# ---------------------------------------------------------------------------
# Veil is painted whole (tools/art/ts_veil_city.py, plan in tools/art/veil_layout.py) and cut at the
# Little Canal into two maps with a tileset each: `veil` (the Academy, the Lantern Square, the north half
# of the canal; city coordinates) and `veil_quay` (the canal again, Canal Street, the south quarter, the
# fish quay; y = city y - QUAY_DY). The bridges carry you across: the north map's bridge cells in row 22
# lead to row 2 of the quays, the quays' row 1 back to row 21 of the square.
QUAY_DY = 22
BRIDGES = (4, 23, 24, 43)


def city(m, name):
    grid = json.load(open(os.path.join(ROOT, 'build', 'gfx', f'{name}_city.json')))['grid']
    for y, row in enumerate(grid):
        for x, nm in enumerate(row):
            m.set(x, y, nm)


def veil():
    m = Map('veil', 'veil', 48, 23, 'void', music='SONG_VEIL', encounters='veil_quiet', flags='save', title='Veil')
    city(m, 'veil')
    # the Academy: its plaque, the studded gate (open in Ch6), Solenne's garden door
    m.sign(19, 7, 'v_acad_plaque')
    m.sign(23, 7, 'v_gate'); m.sign(24, 7, 'v_gate')
    m.trigger(23, 7, 'v_gate', 'if L6_ARRIVED'); m.trigger(24, 7, 'v_gate', 'if L6_ARRIVED')   # the doorway is open in Ch6
    m.trigger(VEIL_GARDEN_DOOR[0], VEIL_GARDEN_DOOR[1], 'v_garden')
    m.warp(VEIL_INN_DOOR[0], VEIL_INN_DOOR[1], 'veil_inn', 7, 8, 'up')
    m.sign(27, 9, 'v_wanted')
    m.sign(11, 11, 'v_statue'); m.sign(12, 11, 'v_statue')
    m.sign(43, 14, 'v_closed')
    m.sign(16, 22, 'v_canal')
    for x in BRIDGES:                                  # over the canal to Canal Street
        m.warp(x, 22, 'veil_quay', x, 24 - QUAY_DY, 'down')
    # people (nine at most: the Ch6 scenes put party members in slots 10-11 and spawn 12-15)
    m.npc(23, 8, 'proctor', 'down', 'still', 'v_gateguard', 'unless IA_DONE')   # 1 (on the barricade from Ch6)
    m.npc(24, 8, 'proctor', 'down', 'still', 'v_gateguard', 'unless IA_DONE')   # 2
    m.npc(13, 13, 'elder', 'down', 'wander', 'v_scholar')              # 3: by Ottoline's statue
    m.npc(31, 17, 'scholar', 'left', 'wander', 'v_student')            # 4: in the book market
    m.npc(10, 18, 'villager_f', 'down', 'still', 'v_vendor')           # 5: the apothecary's stall
    m.npc(36, 18, 'villager_m', 'down', 'still', 'v_outfitter')        # 6: the outfitter's stall
    m.npc(4, 17, 'child', 'down', 'wander', 'v_child')                 # 7: by the well
    m.npc(30, 15, 'villager_m2', 'down', 'still', 'v_bookseller')      # 8: the book stall
    m.npc(6, 16, 'villager_m', 'left', 'still', 'v_lamplighter')       # 9: the lamplighter, by his cart
    m.init = 'v_init'
    m.write()


def veil_quay():
    dy = QUAY_DY
    m = Map('veil_quay', 'veil_quay', 48, 24, 'void', music='SONG_VEIL', encounters='veil_quiet', flags='save',
            title='Veil Quays')
    city(m, 'veil_quay')
    for x in BRIDGES:                                  # back over the canal to the square
        m.warp(x, 23 - dy, 'veil', x, 21, 'up')
    m.sign(30, 25 - dy, 'v_canal')
    for (x, y) in ((5, 33), (15, 33), (33, 33), (43, 33)):
        m.sign(x, y - dy, 'v_house')
    m.sign(25, 36 - dy, 'v_signpost')
    # the quay steps down to the pilgrim road (west half) or, after Chapter 4, the Shoals and the yacht
    for x in range(20, 24):
        m.warp(x, 45 - dy, 'pilgrim_road', ROAD_FROM_VEIL[0], ROAD_FROM_VEIL[1], 'down')
    for x in range(24, 28):
        m.trigger(x, 45 - dy, 'v4_south')
    m.npc(12, 26 - dy, 'proctor', 'right', 'wander', 'v_proctor')      # 1: Canal Street
    m.npc(31, 25 - dy, 'sailor', 'up', 'still', 'v_canalman')          # 2: at his lock
    m.npc(18, 40 - dy, 'fishwife', 'right', 'still', 'v_quay')         # 3: the fish quay
    m.npc(40, 36 - dy, 'villager_f2', 'up', 'still', 'v_student2')     # 4
    m.npc(30, 40 - dy, 'sailor', 'left', 'still', 'vq_nets')           # 5: mending nets
    m.npc(24, 31 - dy, 'child', 'down', 'wander', 'vq_child')          # 6: under the washing
    m.init = 'vq_init'
    m.write()


def inn():
    m = Map('veil_inn', 'interior_veil', 15, 13, 'void', music='SONG_VEILINN', title="The Lamplighter's Rest")
    # a scholars' lodging: bookcases along the back wall, a reading table under the lamp, the
    # guest beds in a row down the east wall, Corran's desk-and-taps by the door
    room(m, 2, 4, 11, 6, floor='floor', wall='wallw')
    m.set(7, 10, 'doorway'); m.set(7, 9, 'mat')
    m.warp(7, 10, 'veil', VEIL_INN_DOOR[0], VEIL_INN_DOOR[1] + 1, 'down')
    for x in (3, 4, 5):
        m.set(x, 3, 'shelf_top'); m.set(x, 4, 'shelf_bot')
    m.set(7, 2, 'win'); m.set(9, 2, 'clock'); m.set(11, 2, 'win')
    m.rect(6, 5, 4, 3, 'rug_c')
    m.block(6, 6, [['table_l', 'table', 'table_r']])
    m.set(7, 5, 'candles'); m.set(9, 5, 'chair')
    # one bed in the east corner by its nightstand, the second down on the lower floor with a
    # wardrobe and a trunk at its foot, the cider barrels Pell hides in beside it (early-art r4:
    # the lower floor was empty and the beds stood in one row down the east wall)
    m.set(12, 4, 'bedr_top'); m.set(12, 5, 'bedr_bot'); m.set(11, 4, 'night')
    m.set(12, 6, 'lamp')
    m.set(10, 8, 'bed_top'); m.set(10, 9, 'bed_bot'); m.set(11, 8, 'night_t')
    m.set(12, 8, 'wardrobe_top'); m.set(12, 9, 'wardrobe_bot'); m.set(11, 9, 'trunk')
    m.set(9, 9, 'barrel'); m.set(8, 9, 'stool')
    m.block(3, 8, [['counter_l', 'counter_taps', 'counter_r']])
    m.set(3, 7, 'keg'); m.set(3, 6, 'books'); m.set(3, 9, 'plant')
    # Corran at the right end of his counter, clear of the kegs (cutscene r31: by the barrel stack, readers took
    # him for the boy hiding in a barrel)
    m.npc(5, 7, 'villager_m2', 'down', 'still', 'vi_keeper')           # 1: Corran the innkeep
    m.npc(9, 8, 'pell', 'down', 'still', 'vi_pell', 'unless PELL_JOINED')   # 2
    m.init = 'vi_init'
    window_light(m)
    m.write()


def study():
    m = Map('veil_study', 'interior_veil', 15, 13, 'void', music='SONG_SOLENNE', title="Solenne's Study")
    # a working study (early-art r3): plaster and timber, bookcases either side, Solenne's desk under
    # the wall lamp, a chart table by the east window, a reading rug in front of the door
    room(m, 2, 4, 11, 6, floor='floor', wall='wall')
    m.set(7, 10, 'doorway'); m.set(7, 9, 'mat')
    m.warp(7, 10, 'veil', VEIL_GARDEN_DOOR[0], VEIL_GARDEN_DOOR[1] + 1, 'down')
    m.set(3, 2, 'chart'); m.set(5, 2, 'win'); m.set(7, 2, 'wlamp'); m.set(9, 2, 'pic'); m.set(11, 2, 'clock')
    m.set(6, 3, 'books'); m.set(7, 3, 'jars')
    for x in (3, 4, 8, 9, 10):
        m.set(x, 3, 'shelf_top'); m.set(x, 4, 'shelf_bot')
    m.set(STUDY_STAIR[0], STUDY_STAIR[1], 'wstairs_up')
    m.rect(5, 5, 3, 3, 'rug')            # clear of the shelves', dresser's, table's and mat's cells (an overlay
                                         # beside a rug can take the rug as its ground and open its border)
    m.set(6, 6, 'desk'); m.set(7, 6, 'chair'); m.set(5, 6, 'candles')
    m.block(9, 7, [['table_l', 'table', 'table_r']])
    m.set(10, 6, 'chair'); m.set(10, 8, 'stool')
    m.set(3, 6, 'dresser'); m.set(3, 8, 'plant'); m.set(3, 9, 'basket')
    m.set(12, 8, 'trunk'); m.set(12, 9, 'crate'); m.set(11, 4, 'lamp')
    m.npc(6, 5, 'solenne', 'down', 'still', 'vs_solenne', 'unless L6_SOLENNE_UP')  # 1
    m.sign(6, 6, 'vs_desk')
    m.trigger(STUDY_STAIR[0], STUDY_STAIR[1], 'vs_stair')
    m.init = 'vs_init'
    window_light(m)
    m.write()


ROOMS_JSON = os.path.join(ROOT, 'build', 'gfx', 'archive_rooms.json')
TERRAZZO = ('marble',) * 4 + ('marble2', 'marble3')


def shell(m, room):
    """Lay a painted Archive room (tools/art/ts_archive.py): its curved walls,
    stacks and inlays are cells <room>_<x>_<y>; the rest is plain floor
    ('f', or 'g' mirrored) or wall mass ('m')."""
    data = json.load(open(ROOMS_JSON))
    names = dict(data[room + ':names'], m='void')
    for y, row in enumerate(data[room]):
        for x, ch in enumerate(row):
            m.set(x, y, names.get(ch, f'{room}_{x}_{y}'))
    vary(m, len(room), TERRAZZO, ('marble',))
    for (x, y, nm) in data.get(room + ':furniture', ()):   # tables, chairs, carts... on their own floor
        m.set(x, y, nm)


def props(m, items):
    for (x, y, t) in items:
        m.set(x, y, t)


def stacks():
    """The Stacks: a round hall, curved stacks in two rings round a compass rose."""
    m = Map('archive_1', 'archive', 32, 32, 'void', music='SONG_ARCHIVE', encounters='archive', flags='encall',
            title='The Stacks')
    shell(m, 'archive_1')
    m.set(15, 3, 'stairs_up')
    m.warp(15, 3, 'archive_2', 15, 22, 'up')
    m.set(16, 29, 'stairs_dn')
    m.warp(16, 29, 'veil_study', STUDY_STAIR[0], STUDY_STAIR[1] + 1, 'down')
    # the south half's collapsed stack, fallen ladder and reading bench are painted (ts_archive.py)
    # the Stacks sits at the map's 512-metatile limit: its south half is the painted broken case,
    # collapsed stack and fallen ladder (ts_archive.py)
    props(m, ((7, 4, 'rlamp'), (24, 4, 'rlamp')))
    for y in (11, 12):
        m.warp(31, y, 'archive_pulp', 1, y - 4, 'right')
    m.npc(24, 27, 'lantern', 'down', 'still', 'a_shrine')              # 1
    m.chest(3, 12, 'strong_tonic', 2)
    m.chest(28, 9, 'oil_cask')
    m.chest(18, 16, 'smelling_salts', 2)
    m.chest(28, 21, 'ember_bead')
    for x in range(14, 19):
        m.trigger(x, 26, 'a1_ambry', 'unless AMBRY_FOUGHT')
    m.write()


def reading_room():
    """The Reading Room: parquet, an oval rug ringed by reading tables, the
    four readers' lamps on its four sides, lit windows in the north wall."""
    m = Map('archive_2', 'archive_read', 30, 26, 'void', music='SONG_ARCHIVE', encounters='archive_read', flags='encall',
            title='The Reading Room')
    shell(m, 'archive_2')
    # reading tables, chairs, the desk and the carts: ts_archive.FURNITURE (laid by shell with their shadows)
    # the four readers' lamps: north, east, south, west (unlit; the puzzle lights them)
    for (x, y) in ((14, 6), (25, 13), (14, 20), (4, 13)):
        m.set(x, y, 'rlamp_out')
    m.set(6, 21, 'rlamp_out')                          # never lit: the copytile source of an unlit lamp
    m.sign(14, 6, 'r_lamp_n'); m.sign(25, 13, 'r_lamp_e'); m.sign(14, 20, 'r_lamp_s'); m.sign(4, 13, 'r_lamp_w')
    m.set(15, 4, 'rlamp')                              # the desk lamp: the copytile source of a lit lamp
    m.sign(14, 4, 'r_rules'); m.sign(14, 3, 'r_rules')
    # the way up: a stair behind an iron grille (north-east)
    m.set(22, 3, 'stairs_up')
    m.set(22, 4, 'grille')
    m.sign(22, 4, 'r_grille')
    m.warp(22, 3, 'archive_3', 22, 3, 'down')
    m.set(15, 23, 'stairs_dn')
    m.warp(15, 23, 'archive_1', 15, 4, 'down')
    m.npc(4, 20, 'lantern', 'down', 'still', 'a_shrine')               # 1
    m.chest(25, 20, 'strong_tonic', 2)
    m.chest(8, 4, 'archivist_rod')
    m.init = 'r_init'
    m.write()


def gallery():
    """The Orrery Gallery: the orrery on a round dais in a brass ring, curved
    cases on the diagonals, the six labelled cases in the north wall."""
    m = Map('archive_3', 'archive_hi', 30, 28, 'void', music='SONG_ARCHIVE', encounters='archive_hi', flags='encall',
            title='The Orrery Gallery')
    shell(m, 'archive_3')
    for k, x in enumerate((9, 11, 13, 16, 18, 20)):   # the six labelled cases (only one hides a door)
        m.sign(x, 2, ('ag_case_salt', 'ag_case_stars', 'ag_case_sun', 'ag_case_moon', 'ag_case_tide', 'ag_case_storm')[k])
    face(m, 22, 2, 'arch_in')                          # the way back down (also the Moon door's copytile source)
    m.warp(22, 2, 'archive_2', 22, 4, 'down')
    m.warp(16, 2, 'archive_top', 11, 17, 'up')         # behind the Moon case
    pic(m, 'orrery', 14, 11)
    m.sign(14, 13, 'ag_orrery'); m.sign(15, 13, 'ag_orrery')
    for (x, y, s) in ((5, 16, 'ag_cards_a'), (14, 19, 'ag_cards_b'), (24, 16, 'ag_cards_c')):
        v = 'b' if s == 'ag_cards_b' else 'a'          # two-cell cabinets drawn whole, one with a drawer out
        m.set(x, y - 1, f'cab{v}l2'); m.set(x, y, f'cab{v}l')
        m.set(x + 1, y - 1, f'cab{v}r2'); m.set(x + 1, y, f'cab{v}r')
        m.sign(x, y, s); m.sign(x + 1, y, s)
    props(m, ((8, 12, 'rlamp'), (21, 12, 'rlamp'), (13, 24, 'rlamp')))      # the rest: ts_archive.FURNITURE
    for y in (18, 19):
        m.warp(29, y, 'archive_lost', 1, y - 12, 'right')
    m.npc(25, 22, 'lantern', 'down', 'still', 'a_shrine')              # 1
    m.chest(24, 4, 'oil_cask', 2)
    m.chest(2, 11, 'lumen_robe')
    m.chest(17, 25, 'storm_jar', 2)
    m.init = 'ag_init'
    m.write()


def index_room():
    """The Index: the Engine's gear works all round the wall, brass rings in the floor."""
    m = Map('archive_top', 'archive_top', 24, 20, 'void', music='SONG_ARCHIVE', encounters='archive_quiet', flags='dark',
            title='The Index')
    shell(m, 'archive_top')
    pic(m, 'ledger', 11, 4)
    m.sign(11, 5, 'x_ledger'); m.sign(12, 5, 'x_ledger')
    props(m, ((6, 3, 'cards2'), (6, 4, 'cards'), (17, 3, 'cards2'), (17, 4, 'cards')))
    m.set(11, 18, 'stairs_dn')
    m.warp(11, 18, 'archive_3', 16, 3, 'down')
    m.npc(4, 15, 'lantern', 'down', 'still', 'a_shrine')               # 1
    for x in range(2, 22):
        m.trigger(x, 12, 'x_engine', 'unless ENGINE_DEAD')
    m.write()


def pilgrim_road():
    """The old pilgrim causeway under the dry sea, from the abbey's sea-gate
    (south) to Veil's quay (north): broken stones on drowned piers, a pilgrims'
    shelter with a lamp halfway, a keeled-over barge and a whale's ribs off the
    road, Hob's chalk marks on the milestones."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ch2 import mud_field, mass, scatter, tidy, MUDS, mud_pattern, al4
    rnd = random.Random(61)
    m = Map('pilgrim_road', 'seabed_road', 36, 72, 'mud', music='SONG_ROAD', encounters='road', flags='encall',
            title='The Pilgrim Road')
    mud_field(m, 11)
    from pixel import value_noise
    nz = value_noise(m.w, m.h, 5, seed=13, wrap=False)
    # the deep channel along the east side: straight and 45-degree runs (clean diagonal banks)
    x0, runs = 31, [(6, 0), (3, -1), (5, 0), (2, 1), (6, 0), (3, -1), (4, 0), (4, 1), (7, 0), (2, -1), (6, 0),
                    (3, 1), (5, 0), (2, -1), (6, 0), (8, 0)]
    y = 0
    for n, d in runs:
        for _ in range(n):
            if y < 72:
                for x in range(x0, 36):
                    m.set(x, y, 'trench')
            x0 += d
            y += 1
    # rock along the west: an organic reef wall with bays
    for y in range(72):
        wdt = 4.2 + 2.6 * __import__('math').sin(y * 0.15) + 1.6 * __import__('math').sin(y * 0.43 + 1) + nz[y][3]
        for x in range(0, 11):
            f = x / max(1.5, wdt)
            if f < 1:
                m.set(x, y, 'isle')
    tidy(m, 'isle', passes=4)
    # the causeway: a curve through the old waypoints drawn as straight and 1:2 runs of a 2-cell road
    # with their own edge pieces (mapkit.slope_run, ts_seabed slope pieces), so its edges never step at
    # cell corners (early-art r2 re-check); sunk in places
    from mapkit import slope_run
    pts = [(18, 0), (18, 5), (15, 10), (13, 16), (14.5, 24), (18, 30), (17.5, 38), (13, 44), (11.5, 50), (13, 57),
           (17, 64), (17, 71)]
    def want_x(y):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if ya <= y <= yb:
                return xa + (xb - xa) * (y - ya) / max(1, yb - ya)
        return pts[-1][0]
    on = set(MUDS) | {'causeway'}
    p = (17, 0)                                        # top-left of the 2x2 brush
    while p[1] < 72:
        x, y = p
        d = want_x(y + 2) - 0.5 - x
        if d >= 0.75:
            p = slope_run(m, x, y, 1, 1, 2, t='causeway', on=on)
        elif d <= -0.75:
            p = slope_run(m, x, y, 1, -1, 2, t='causeway', on=on)
        else:
            m.runs((x, y), [(1, 0, 1)], 'causeway', on=on)
            p = (x, y + 2)
    cells = [(x, y) for y in range(72) for x in range(36) if str(m.get(x, y)).startswith('causeway')]
    sunk = set()
    for (y0, y1) in ((65, 67), (48, 51), (31, 34), (16, 18)):
        sunk.update(range(y0, y1 + 1))
    # sunk stretches break only one lane of the road (alternating sides) with tilted slabs, so the
    # causeway stays one continuous worn road (early-art r4: ribbons that stopped mid-field)
    for k, (y0, y1) in enumerate(((65, 67), (48, 51), (31, 34), (16, 18))):
        for y in range(y0, y1 + 1):
            row = sorted(x for (x, yy) in cells if yy == y)
            if not row:
                continue
            x = row[0] if (k + (y > (y0 + y1) // 2)) % 2 == 0 else row[-1]
            m.set(x, y, rnd.choice(('slab', 'slab_1', 'slab_2', 'mud')))
    cells = [(x, y) for (x, y) in cells if m.get(x, y) == 'causeway' and m.get(x - 1, y) != 'causeway']
    # the old pier stumps: a few short runs beside the road, not one every fifth row
    for (y0, side, n) in ((6, -2, 3), (12, 3, 2), (23, -2, 2), (27, 3, 3), (40, -2, 3), (45, 3, 2), (55, -2, 2),
                          (60, 3, 3)):
        for (x, y) in cells:
            if y0 <= y < y0 + n + 1 and m.get(x + side, y) in MUDS:      # a ruined fence line, post by post
                m.set(x + side, y, 'post')
    # painted stamps: islets, a tide pool, sandbars by the channel, wet sand
    for nm, (x, y) in (('islet_r', (22, 3)), ('islet_s', (24, 61)), ('pond_r', (4, 39)), ('pond_c', (24, 42)),
                       ('bar_a', (26, 24)), ('bar_b', (28, 66))):   # no wet patches: they read as dirt blobs (r4)
        pic(m, nm, al4(x), al4(y))                     # 4-cell grid: the 64-px ground lines up
    # dressing off the road
    # in clusters, not sprinkled evenly (early-art r2): reef patches and wrack lines
    for (cx, cy) in ((6, 8), (24, 7), (21, 19), (6, 30), (25, 27), (8, 44), (23, 46), (26, 58), (7, 56), (21, 66)):
        # heath (the road set's kelp tufts are heather and samphire there), stones, a few bones
        for t in rnd.sample(('kelp', 'kelp_d', 'kelp_e', 'kelp_f', 'kelp_b', 'boulder', 'shells', 'fishbones'), 6):
            for _ in range(6):
                x, y = cx + rnd.randint(-3, 3), cy + rnd.randint(-2, 2)
                if 1 <= x < 35 and 1 <= y < 71 and m.get(x, y) in MUDS:
                    m.set(x, y, t)
                    break
    scatter(m, rnd, ('boulder', 'spire'), 12, 5, 4, 25, 64, clear=2)
    # a waymark cairn on every screen of the road (early-art r5: one landmark per screen)
    for (x, y) in ((22, 8), (9, 20), (24, 47), (8, 60)):
        if m.get(x, y) in MUDS:
            m.set(x, y, 'mcairn')
    # the pilgrims' shelter, halfway: a ring of stones, the lamp, an old pilgrim
    for (x, y) in ((23, 31), (26, 31), (22, 34), (27, 34), (24, 36)):
        m.set(x, y, 'boulder')
    for (x, y) in ((24, 32), (25, 32), (23, 33), (24, 33), (25, 33), (26, 33), (24, 34), (25, 34), (23, 35), (26, 35)):
        m.set(x, y, 'causeway')
    m.set(21, 31, 'mcairn'); m.sign(21, 31, 'pr_shelter_stone')
    # a pilgrim barge keeled over east of the road; a whale's ribs to the west
    pic(m, 'smack', 23, 50)
    pic(m, 'whale', 5, 22)
    # Hob's milestones
    m.set(15, 64, 'mcairn'); m.sign(15, 64, 'pr_mile1')
    m.set(16, 15, 'mcairn'); m.sign(16, 15, 'pr_mile2')
    for (x, y) in ((17, 69), (17, 70), (16, 69), (18, 69), (16, 70), (18, 70), (18, 2), (17, 2), (19, 2), (18, 1)):
        m.set(x, y, 'causeway')                        # keep the ends clear
    for x in range(15, 20):
        m.warp(x, 71, 'abbey_court', 20, 35, 'up')
    for x in range(16, 21):
        m.warp(x, 0, 'veil_quay', VEIL_FROM_ROAD[0], VEIL_FROM_ROAD[1], 'up')
    m.npc(25, 33, 'lantern', 'down', 'still', 'a_shrine')              # 1
    m.npc(24, 34, 'elder', 'left', 'still', 'pr_pilgrim')              # 2
    m.chest(27, 53, 'kelp_wrap', 2)
    m.chest(9, 25, 'oil_cask', 2)
    m.chest(25, 12, 'strong_tonic', 2)
    m.init = 'pr_init'
    mud_pattern(m, 0)
    m.write()


def pulping_room():
    """Off the Stacks: where the Proctors feed condemned books to the pulping
    engine (its works fill the middle of the north wall). The condemnation
    ledger is guarded by what the ink became."""
    m = Map('archive_pulp', 'archive_pulp', 22, 16, 'void', music='SONG_ARCHIVE', encounters='archive', flags='encall',
            title='The Pulping Room')
    shell(m, 'archive_pulp')
    m.sign(10, 2, 'ap_engine'); m.sign(11, 2, 'ap_engine')
    m.sign(10, 6, 'ap_ledger'); m.sign(10, 5, 'ap_ledger')   # desks are COUNTERs: talk reaches past them
    m.set(11, 6, 'rlamp')
    # the vat, the soaking trough and the drying line are painted in (ts_archive.py)
    # the desk (10,6) and the clutter: ts_archive.FURNITURE
    for y in (7, 8):
        m.warp(0, y, 'archive_1', 29, y + 4, 'left')
    m.npc(5, 6, 'lantern', 'down', 'still', 'a_shrine')                # 1: a lamp by the door
    m.chest(18, 5, 'prism_staff')
    m.chest(4, 12, 'oil_cask', 2)
    m.chest(17, 12, 'starwater')
    m.write()


def lost_works():
    """Off the Orrery Gallery: the Lost Works, where the Archive keeps the
    books it may not lend. Hob worked here, two nights ago, and left a letter."""
    m = Map('archive_lost', 'archive_lost', 20, 14, 'void', music='SONG_ARCHIVE', encounters='archive_quiet', flags='dark',
            title='The Lost Works')
    shell(m, 'archive_lost')
    m.sign(10, 5, 'al_letter'); m.sign(10, 4, 'al_letter')
    m.set(11, 5, 'rlamp'); m.sign(11, 5, 'al_lamp')
    # the desk (10,5), books, cart, globe, chair: ts_archive.FURNITURE
    for y in (6, 7):
        m.warp(0, y, 'archive_3', 27, y + 12, 'left')
    m.chest(16, 9, 'keeper_blade')
    m.chest(4, 10, 'storm_jar', 2)
    m.write()


def main():
    pilgrim_road()
    veil()
    veil_quay()
    inn()
    study()
    stacks()
    reading_room()
    gallery()
    index_room()
    pulping_room()
    lost_works()


if __name__ == '__main__':
    main()
