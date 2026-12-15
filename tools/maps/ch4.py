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
VEIL_FROM_ROAD = (23, 43)          # arriving up the sea road from the abbey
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
def veil():
    rnd = random.Random(41)
    m = Map('veil', 'veil', 48, 46, 'roof', music='SONG_VEIL', encounters='veil_quiet', flags='save', title='Veil')
    # the Academy across the north, its gilded dome over the roofs
    fy = building(m, rnd, 8, 0, 32, 5)                 # face rows 6 (upper) and 7 (lower)
    for xx in range(8, 40):
        m.set(xx, 6, 'stone')
    m.rect(8, 6, 32, 2, 'stone')
    pic(m, 'dome', 22, 1)
    m.set(10, 2, 'chimney'); m.set(37, 1, 'chimney')
    m.rect(8, 8, 32, 14, 'pave')                       # the Lantern Square
    for (x, k) in ((11, 'window_lit'), (14, 'window'), (17, 'window_lit'), (30, 'window_lit'), (33, 'window'),
                   (20, 'banner'), (27, 'banner'), (19, 'vplaque')):
        face(m, x, 7, k)
    m.set(23, 6, 'gate2_0'); m.set(24, 6, 'gate2_1')
    m.set(23, 7, 'gate_0'); m.set(24, 7, 'gate_1')
    face(m, VEIL_GARDEN_DOOR[0], VEIL_GARDEN_DOOR[1], 'door')             # Solenne's garden door (east wing)
    m.sign(19, 7, 'v_acad_plaque')
    m.sign(23, 7, 'v_gate'); m.sign(24, 7, 'v_gate')
    m.trigger(23, 7, 'v_gate', 'if L6_ARRIVED'); m.trigger(24, 7, 'v_gate', 'if L6_ARRIVED')   # the doorway is open in Ch6
    # west: the Lamplighter's Rest; east: a bookbinder's, shut
    building(m, rnd, 0, 8, 8, 4)                       # faces rows 13-14... lower row 14
    m.rect(0, 15, 8, 7, 'pave')
    face(m, 4, 14, 'shop'); face(m, 2, 14, 'window_lit'); face(m, 6, 14, 'window')
    m.warp(4, 14, 'veil_inn', 7, 8, 'up')
    building(m, rnd, 40, 8, 8, 4, mat='clay')
    m.rect(40, 15, 8, 7, 'pave')
    face(m, 43, 14, 'shop'); face(m, 41, 14, 'window'); face(m, 46, 14, 'window_ivy')
    m.sign(43, 14, 'v_closed')
    # the square: fountain, the First Archivist, lamps, trees, benches, the wanted board
    pic(m, 'fountain', 22, 12)
    pic(m, 'statue', 11, 9)
    pic(m, 'tree', 35, 9)                              # the east side is a shady corner, not a mirror
    for (x, y) in ((18, 10), (30, 11), (17, 17), (29, 18)):
        pic(m, 'lamppost', x, y)
    pic(m, 'tree', 9, 16)
    for (x, y, t) in ((20, 16, 'bench'), (26, 16, 'bench'), (27, 9, 'notice'), (15, 13, 'planter'),
                      (34, 15, 'planter'), (14, 20, 'crate'), (15, 20, 'barrel'), (32, 20, 'crate'),
                      (35, 12, 'bench'), (37, 12, 'bench'), (38, 17, 'barrel'), (39, 17, 'crate'), (38, 18, 'crate'),
                      (12, 14, 'planter'), (31, 9, 'barrel')):
        m.set(x, y, t)
    m.sign(27, 9, 'v_wanted')
    m.sign(11, 11, 'v_statue'); m.sign(12, 11, 'v_statue')
    pic(m, 'stall', 11, 18)
    pic(m, 'stall', 32, 17)
    # the dry canal and its three bridges
    m.rect(0, 22, 48, 3, 'canal')
    for x in (4, 23, 24, 43):
        for y in range(22, 25):
            m.set(x, y, 'bridge_v')
    m.rect(0, 25, 48, 3, 'pave')                       # Canal Street
    for (x, y) in ((8, 21), (14, 21), (32, 21), (38, 21), (10, 25), (20, 25), (28, 25), (36, 25)):
        m.set(x, y, 'bollard')
    m.sign(16, 21, 'v_canal'); m.sign(30, 25, 'v_canal')
    # the south quarter: two terraces either side of the Sea Lane, a little garden
    fy = building(m, rnd, 0, 28, 9, 3, ivy=0.15, mat='clay')    # face lower row 33: three houses,
    building(m, rnd, 9, 28, 6, 3, ivy=0.1)                     # each its own roof
    building(m, rnd, 15, 28, 4, 3, mat='clay')
    m.rect(0, 34, 21, 4, 'pave')
    for (x, k) in ((2, 'window'), (5, 'door'), (8, 'window_ivy'), (12, 'window'), (15, 'door'), (17, 'window')):
        face(m, x, 33, k)
    m.sign(5, 33, 'v_house'); m.sign(15, 33, 'v_house')
    fy = building(m, rnd, 28, 28, 11, 3, ivy=0.15, mat='copper')   # the guild hall, copper-roofed
    building(m, rnd, 39, 28, 9, 3, mat='clay')
    m.rect(27, 34, 21, 4, 'pave')
    for (x, k) in ((30, 'window_ivy'), (33, 'door'), (36, 'window'), (40, 'window_lit'), (43, 'door'), (46, 'window')):
        face(m, x, 33, k)
    m.sign(33, 33, 'v_house'); m.sign(43, 33, 'v_house')
    m.rect(21, 28, 6, 12, 'pave')                      # the Sea Lane
    m.rect(19, 28, 2, 6, 'lawn')                       # one little garden, west of the lane
    pic(m, 'tree', 19, 28)
    m.set(19, 32, 'hedge')
    m.rect(27, 28, 1, 6, 'pave')
    for (x, y, t) in ((27, 29, 'barrel'), (27, 30, 'crate'), (27, 33, 'bollard')):
        m.set(x, y, t)
    for (x, y) in ((3, 36), (11, 36), (31, 36), (39, 36)):
        pic(m, 'lamppost', x, y - 1)
    for (x, y, t) in ((1, 36, 'barrel'), (18, 35, 'crate'), (46, 36, 'barrel'), (45, 36, 'crate'),
                      (25, 36, 'signpost')):
        m.set(x, y, t)
    m.sign(25, 36, 'v_signpost')
    # the island's edge: a sea wall, and below it the dry sea bed
    m.rect(0, 38, 48, 3, 'stone')
    m.rect(0, 41, 48, 5, 'canal')
    m.rect(14, 43, 6, 2, 'stone'); m.rect(28, 43, 6, 2, 'stone')
    # the south quay: steps down to the sea road
    m.rect(14, 38, 20, 5, 'pave')
    m.rect(20, 43, 8, 3, 'steps')
    for (x, y, t) in ((14, 38, 'bollard'), (33, 38, 'bollard'), (15, 41, 'crate'), (16, 41, 'barrel'),
                      (32, 41, 'crate'), (31, 42, 'barrel'), (18, 42, 'bollard'), (29, 42, 'bollard')):
        m.set(x, y, t)
    for x in range(20, 24):
        m.warp(x, 45, 'pilgrim_road', ROAD_FROM_VEIL[0], ROAD_FROM_VEIL[1], 'down')
    for x in range(24, 28):                            # east half of the steps: the road, or the Shoals once Ch4 is over
        m.trigger(x, 45, 'v4_south')
    # the open roofscape round the edges: separate houses (blocks of 4-7 cells), each its own
    # material, so it is not one slate sheet; the Academy keeps its slate
    bx = 0
    mats = ['clay', 'slate', 'clay', 'copper', 'slate', 'clay']
    k = 0
    while bx < m.w:
        bw = rnd.randrange(4, 8)
        by = 0
        while by < m.h:
            bh = rnd.randrange(3, 6)
            mat = mats[(k * 5 + bx + by) % len(mats)]
            k += 1
            r1, r2, _ = ROOF_MAT[mat]
            for yy in range(by, min(m.h, by + bh)):
                for xx in range(bx, min(m.w, bx + bw)):
                    if m.get(xx, yy) in ('roof', 'roof2') and not (8 <= xx < 40 and yy < 6):
                        m.set(xx, yy, r1 if rnd.random() < 0.65 else r2)
            by += bh
        bx += bw
    for yy in range(m.h):                              # chimneys on the open roofscape
        for xx in range(m.w):
            if m.get(xx, yy) in ('roof', 'roof2', 'roofr', 'roofr2') and rnd.random() < 0.025:
                m.set(xx, yy, 'chimney')
    vary(m, 5, PAVES, ('pave',))
    for t in ('pave2', 'pave3'):                       # the processional way, swept
        m.replace(t, 'pave', 23, 8, 2, 14)
    # people
    m.npc(23, 8, 'proctor', 'down', 'still', 'v_gateguard', 'unless IA_DONE')   # 1 (on the barricade from Ch6)
    m.npc(24, 8, 'proctor', 'down', 'still', 'v_gateguard', 'unless IA_DONE')   # 2
    m.npc(15, 15, 'elder', 'down', 'wander', 'v_scholar')              # 3
    m.npc(31, 15, 'scholar', 'left', 'wander', 'v_student')            # 4
    m.npc(10, 20, 'villager_f', 'right', 'still', 'v_vendor')          # 5: apothecary stall
    m.npc(36, 20, 'villager_m', 'left', 'still', 'v_outfitter')        # 6: outfitter stall
    m.npc(10, 26, 'proctor', 'right', 'wander', 'v_proctor')           # 7
    m.npc(34, 26, 'sailor', 'down', 'still', 'v_canalman')             # 8
    m.npc(5, 18, 'child', 'down', 'wander', 'v_child')                 # 9
    m.npc(18, 40, 'fishwife', 'right', 'still', 'v_quay')              # 10
    m.npc(40, 36, 'villager_f2', 'up', 'still', 'v_student2')              # 11
    m.trigger(VEIL_GARDEN_DOOR[0], VEIL_GARDEN_DOOR[1], 'v_garden')
    m.init = 'v_init'
    m.write()


def inn():
    m = Map('veil_inn', 'interior_veil', 15, 13, 'void', music='SONG_VEILINN', title="The Lamplighter's Rest")
    room(m, 2, 4, 11, 6, floor='floor', wall='wallw')
    m.set(7, 10, 'doorway'); m.set(7, 9, 'mat')
    m.warp(7, 10, 'veil', VEIL_INN_DOOR[0], VEIL_INN_DOOR[1] + 1, 'down')
    m.set(3, 2, 'win'); m.set(6, 2, 'pic'); m.set(9, 2, 'clock'); m.set(11, 2, 'win')
    m.block(3, 5, [['counter_l', 'counter_taps', 'counter_r']])
    m.set(3, 4, 'keg'); m.set(5, 4, 'jars')
    for bx in (9, 11):
        m.set(bx, 4, 'bed_top'); m.set(bx, 5, 'bed_bot')
    m.set(10, 4, 'lamp')
    m.rect(6, 7, 4, 2, 'rug_c')
    m.set(8, 8, 'table_mugs'); m.set(7, 8, 'stool'); m.set(9, 8, 'stool')
    m.set(3, 8, 'plant'); m.set(12, 8, 'barrel'); m.set(12, 7, 'crate'); m.set(11, 8, 'trunk')
    m.npc(4, 4, 'villager_m2', 'down', 'still', 'vi_keeper')           # 1: Corran the innkeep
    m.npc(10, 7, 'pell', 'down', 'still', 'vi_pell', 'unless PELL_JOINED')   # 2
    m.init = 'vi_init'
    window_light(m)
    m.write()


def study():
    m = Map('veil_study', 'interior_veil', 15, 13, 'void', music='SONG_SOLENNE', title="Solenne's Study")
    room(m, 2, 4, 11, 6, floor='floor', wall='wallp')
    m.set(7, 10, 'doorway'); m.set(7, 9, 'mat')
    m.warp(7, 10, 'veil', VEIL_GARDEN_DOOR[0], VEIL_GARDEN_DOOR[1] + 1, 'down')
    m.set(3, 2, 'chart'); m.set(5, 2, 'win'); m.set(8, 2, 'pic'); m.set(10, 2, 'clock')
    for x in (3, 4, 9):
        m.set(x, 3, 'shelf_top'); m.set(x, 4, 'shelf_bot')
    m.set(STUDY_STAIR[0], STUDY_STAIR[1], 'wstairs_up')
    m.set(6, 6, 'desk'); m.set(7, 6, 'chair')
    m.rect(5, 7, 4, 2, 'rug_b')
    m.set(3, 8, 'plant'); m.set(12, 8, 'trunk'); m.set(11, 8, 'crate'); m.set(10, 4, 'lamp')
    m.npc(6, 5, 'solenne', 'down', 'still', 'vs_solenne', 'unless L6_SOLENNE_UP')            # 1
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
    m = Map('pilgrim_road', 'seabed_road', 36, 72, 'mud', music='SONG_ROAD', encounters='road', flags='encall clouds',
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
    for (x, y) in cells:
        if y in sunk:
            m.set(x, y, 'mud')
            if rnd.random() < 0.3:                         # broken slabs tilted into the mud
                m.set(x, y, rnd.choice(('slab', 'slab_1', 'slab_2')))
    cells = [(x, y) for (x, y) in cells if y not in sunk and m.get(x, y) == 'causeway'
             and m.get(x - 1, y) != 'causeway']            # the road's west column, one per row
    for (x, y) in cells[::5]:                          # pier stumps beside the stones
        if y not in sunk and 2 < y < 69:
            for side in (-2, 3):
                if m.get(x + side, y) in MUDS:
                    m.set(x + side, y, 'post')
    # painted stamps: islets, a tide pool, sandbars by the channel, wet sand
    for nm, (x, y) in (('islet_r', (22, 3)), ('islet_s', (24, 61)), ('pond_r', (4, 39)), ('pond_c', (24, 42)),
                       ('bar_a', (26, 24)), ('bar_b', (28, 66)), ('wetp_a', (20, 13)), ('wetp_b', (7, 64)),
                       ('wetp_a', (22, 55))):
        pic(m, nm, al4(x), al4(y))                     # 4-cell grid: the 64-px ground lines up
    # dressing off the road
    # in clusters, not sprinkled evenly (early-art r2): reef patches and wrack lines
    for (cx, cy) in ((6, 8), (24, 7), (21, 19), (6, 30), (25, 27), (8, 44), (23, 46), (26, 58), (7, 56), (21, 66)):
        for t in rnd.sample(('kelp', 'kelp', 'coral', 'staghorn', 'seafan', 'anemone', 'shells', 'fishbones'), 6):
            for _ in range(6):
                x, y = cx + rnd.randint(-3, 3), cy + rnd.randint(-2, 2)
                if 1 <= x < 35 and 1 <= y < 71 and m.get(x, y) in MUDS:
                    m.set(x, y, t)
                    break
    scatter(m, rnd, ('boulder', 'spire'), 12, 5, 4, 25, 64, clear=2)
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
        m.warp(x, 0, 'veil', VEIL_FROM_ROAD[0], VEIL_FROM_ROAD[1], 'up')
    m.npc(25, 33, 'lantern', 'down', 'still', 'a_shrine')              # 1
    m.npc(24, 34, 'elder', 'left', 'still', 'pr_pilgrim')              # 2
    m.chest(27, 53, 'kelp_wrap', 2)
    m.chest(9, 25, 'whaler_spear')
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
