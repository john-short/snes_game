#!/usr/bin/env python3
"""Chapter 3 maps: the Sunken Abbey on its rock. The precinct court (the
Tidewife camp), the cloister, the chapter house, the scriptorium, the
refectory, the nave, the belfry, the crypt, the ossuary and the bell vault.

Run: python3 tools/maps/ch3.py   (writes assets/maps/*.map; build.py runs it)
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map, pic, tileset_data  # noqa: E402

FLOORS = ('flag',) * 6 + ('flag2',) * 4 + ('flag3', 'flag_wet')

# where the court connects (used by ch2/ch3 maps and scripts)
COURT_FROM_FLATS = (20, 35)
COURT_FROM_CLOISTER = (35, 12)
FLATS_FROM_COURT = (78, 30)


def floor(m, seed, x=0, y=0, w=None, h=None, on=('flag',)):
    """Vary plain flag cells with worn, cracked and wet slabs."""
    rnd = random.Random(seed)
    for yy in range(y, y + (h or m.h)):
        for xx in range(x, x + (w or m.w)):
            if m.get(xx, yy) in on:
                m.set(xx, yy, rnd.choice(FLOORS))


def blob(m, rnd, cx, cy, rx, ry, t, on=FLOORS):
    for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
        for xx in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
            if d < 1 + 0.3 * (rnd.random() - 0.5) and m.get(xx, yy) in on:
                m.set(xx, yy, t)


def scatter(m, rnd, tiles, n, x, y, w, h, on=FLOORS, clear=1):
    placed = 0
    for _ in range(n * 30):
        if placed >= n:
            break
        xx, yy = rnd.randrange(x, x + w), rnd.randrange(y, y + h)
        if all(m.get(xx + dx, yy + dy) in on + ('silt',)
               for dx in range(-clear, clear + 1) for dy in range(-clear, clear + 1)):
            m.set(xx, yy, rnd.choice(tiles))
            placed += 1


def place(m, nm, x, y):
    """Stamp a painted picture, its top-left snapped to the 4-cell grid of
    the 64-px paving pattern (x, y multiples of 4), only over floor."""
    x, y = x & ~3, y & ~3
    w, h = tileset_data(m.tileset)['pictures'][nm]
    if all(m.get(x + cx, y + cy) in FLOORS + ('silt',) for cy in range(h) for cx in range(w)):
        pic(m, nm, x, y)
        return True
    return False


def drifts(m, rnd, n, gap=10):
    """n painted silt drifts wherever the floor is wide enough, spread apart."""
    have = tileset_data(m.tileset)['pictures']
    kinds = [nm for nm in ('drift_a', 'drift_b', 'drift_c', 'drift_d') if nm in have]
    spots = [(nm, x, y) for y in range(0, m.h, 4) for x in range(0, m.w, 4) for nm in kinds]
    rnd.shuffle(spots)
    done = []
    for (nm, x, y) in spots:
        if len(done) < n and all(abs(x - a) + abs(y - b) > gap for a, b in done) and place(m, nm, x, y):
            done.append((x, y))


def face(m, x, y, kind):
    """Put a two-cell feature (window, arch, niche, plaque) in a wall face whose
    lower cell is (x, y)."""
    m.set(x, y - 1, kind + '2')
    m.set(x, y, kind)


def court():
    rnd = random.Random(31)
    m = Map('abbey_court', 'abbey', 40, 38, 'wall', music='SONG_CAMP', flags='save',
            title='The Sunken Abbey')
    # the abbey itself: slate roofs, the belfry spire, a tall west front
    for y in range(0, 6):
        for x in range(40):
            m.set(x, y, 'roof' if rnd.random() < 0.6 else 'roof2')
    m.hline(0, 6, 40, 'eave')
    for x in range(40):
        m.set(x, 7, 'ashlar')
        m.set(x, 8, 'ashlar_arc' if x % 4 == 1 else 'ashlar')
        m.set(x, 9, 'ashlar')
    pic(m, 'spire', 3, 1)
    pic(m, 'spire', 33, 2)
    m.rect(2, 12, 36, 24, 'flag')
    m.rect(18, 36, 4, 2, 'flag')                       # the precinct gate
    floor(m, 3)
    m.rect(19, 12, 2, 24, 'flag')                      # the processional way, swept
    # the sea's leavings: soft painted silt drifts (stamps on the 4-cell grid of
    # the 64-px paving, so the slabs run on under their edges), wrack, puddles
    for (nm, x, y) in (('drift_a', 4, 32), ('drift_b', 36, 24), ('drift_a', 28, 32), ('drift_b', 0, 24),
                       ('drift_a', 24, 16), ('drift_b', 32, 12), ('drift_a', 12, 20), ('drift_b', 24, 20)):
        place(m, nm, x, y)
    # one garden bed of dead sea-grass survives
    place(m, 'garden_bed', 8, 12)
    m.set(11, 15, 'urn')
    for (x, y) in ((26, 17), (29, 17), (27, 18)):
        m.set(x, y, 'puddle')
    for x in (16, 23):
        pic(m, 'pillar', x, 13)
    pic(m, 'pillar', 6, 13)
    pic(m, 'column', 31, 13)                           # its twin lies where it fell
    m.set(30, 13, 'rubble'); m.set(34, 13, 'block')
    # broken precinct walls: stubs that throw faces and shadows
    for (x, y, w, h) in ((2, 22, 4, 3), (35, 22, 3, 3)):
        m.rect(x, y, w, h, 'wall')
    # the facade: windows, niches, the barred great doors, the cloister arch
    for x in (11, 15, 24, 28):
        face(m, x, 11, 'window' if x in (11, 28) else 'window_r')
    for x in (7, 32):
        face(m, x, 11, 'niche')
    m.set(19, 10, 'gdoor2_0'); m.set(20, 10, 'gdoor2_1')
    m.set(19, 11, 'gdoor_0'); m.set(20, 11, 'gdoor_1')
    face(m, 35, 11, 'arch')
    face(m, 4, 11, 'plaque')
    m.warp(35, 11, 'abbey_cloister', 16, 26, 'up')
    m.sign(19, 11, 'c_doors'); m.sign(20, 11, 'c_doors')
    m.sign(4, 11, 'c_plaque')
    # the Tidewife camp, round its fire, pitched where the ground is driest
    pic(m, 'tent', 4, 28)
    pic(m, 'tent', 11, 31, flip=True)
    pic(m, 'tent', 24, 29)
    pic(m, 'tent', 32, 24, flip=True)
    m.set(20, 27, 'fire')
    pic(m, 'skiff', 13, 34)                            # the boat they rowed out in, before
    for (x, y, t) in ((17, 27, 'driftwood'), (23, 28, 'driftwood'), (17, 24, 'totem'), (23, 24, 'totem'),
                      (9, 26, 'rack'), (35, 29, 'rack'), (3, 32, 'crate'), (4, 32, 'crate'), (3, 31, 'barrel'),
                      (36, 21, 'brazier'), (3, 21, 'brazier'), (27, 35, 'shells'), (13, 21, 'shells'),
                      (16, 33, 'totem'), (29, 34, 'net'), (36, 34, 'driftwood'), (24, 26, 'kelp'),
                      (14, 27, 'kelp'), (8, 22, 'net'), (33, 20, 'block'), (6, 20, 'block'),
                      (10, 35, 'kelp'), (22, 34, 'puddle'), (8, 24, 'puddle'), (30, 24, 'puddle')):
        m.set(x, y, t)
    scatter(m, rnd, ('rubble', 'weeds', 'weeds', 'shells'), 10, 3, 20, 34, 4)
    scatter(m, rnd, ('weeds', 'shells', 'rubble', 'kelp'), 8, 3, 33, 34, 3)
    # the south-east curtain wall is down: its masonry fans into the court
    for x in range(30, 34):
        m.set(x, 36, 'rubble' if x in (30, 33) else 'flag')
    pic(m, 'fall_s', 28, 33)
    # the gate: back out to the flats
    for x in range(18, 22):
        m.warp(x, 37, 'flats', FLATS_FROM_COURT[0], FLATS_FROM_COURT[1], 'left')
    # people
    m.npc(22, 26, 'sallow', 'left', 'still', 'c_sallow', 'unless IA_STARTED')              # actor 1: beside the fire, not over it (cutscene review r25)
    m.npc(14, 31, 'wren', 'down', 'still', 'c_wren', 'unless IA_STARTED')                  # 2: Sister Wren
    m.npc(26, 33, 'tidewife', 'down', 'still', 'c_rest', 'unless IA_STARTED')               # 3: rest in her tent
    m.npc(29, 27, 'tidewife', 'left', 'still', 'c_trader', 'unless IA_STARTED')             # 4: trader
    m.npc(8, 30, 'tidewife', 'right', 'wander', 'c_sister1', 'unless IA_STARTED')           # 5
    m.npc(27, 21, 'tidewife', 'up', 'wander', 'c_sister2', 'unless IA_STARTED')             # 6
    m.npc(5, 17, 'villager_m2', 'down', 'still', 'c_pilgrim', 'unless IA_STARTED')          # 7: a Gallow man come to see
    m.npc(21, 13, 'tidewife', 'up', 'still', 'c_doorwatch', 'unless IA_STARTED')            # 8: watches the doors
    # Interlude A (Ch6): the camp as the tide comes in (assets/scripts/ch6_interlude.evt)
    m.npc(20, 25, 'sallow', 'down', 'still', 'a6_sallow', 'if IA_RACE')
    m.npc(14, 31, 'wren', 'right', 'still', 'a6_wren', 'if IA_RACE')
    m.npc(8, 30, 'tidewife', 'right', 'still', 'a6_sister', 'if IA_RACE')
    m.npc(30, 16, 'tidewife', 'up', 'still', 'a6_sister2', 'if IA_RACE')
    m.npc(26, 33, 'tidewife', 'down', 'still', 'a6_sister3', 'if IA_RACE')
    m.npc(2, 16, 'chest', 'down', 'still', 'a6_cache1', 'if IA_RACE')
    m.trigger(35, 12, 'a6_arch', 'if IA_RACE')        # the cloister arch waits for the three sisters
    m.chest(36, 13, 'remedy', 2)
    m.chest(3, 34, 'lamp_oil', 2)
    for x in range(18, 22):
        m.trigger(x, COURT_FROM_FLATS[1] - 2, 'c_arrive', 'unless COURT_SEEN')
    m.init = 'c_init'
    m.write()


CLOISTER_CHAPTER = (6, 4)      # the arch to the chapter house (north walk, west)
CLOISTER_REFECTORY = (27, 4)   # the arch to the refectory (north walk, east)


def cloister():
    rnd = random.Random(32)
    m = Map('abbey_cloister', 'abbey_cl', 34, 30, 'wall', music='SONG_ABBEY', encounters='abbey', flags='encall',
            title='The Cloister')
    m.rect(3, 5, 28, 22, 'flag')
    m.rect(15, 27, 3, 3, 'flag')                       # the way out to the court
    floor(m, 5)
    # the garth: paving gone over to a ragged bed of dead sea-grass and a drift
    place(m, 'garth', 16, 16)
    place(m, 'drift_a', 12, 12)
    for x in (8, 12, 16, 20, 25):                      # the arcade round the garth
        if x != 16:
            pic(m, 'pillar', x, 7)                     # (one bay of the north arcade is down)
        if x != 20:
            pic(m, 'pillar', x, 21)
    pic(m, 'col_down', 17, 22)                         # a south column lies where it fell
    m.set(15, 8, 'rubble'); m.set(17, 9, 'rubble')
    for y in (11, 15):
        pic(m, 'pillar', 7, y)
        pic(m, 'pillar', 26, y)
    m.set(16, 15, 'font')
    for (x, y) in ((11, 12), (22, 12), (11, 18)):
        pic(m, 'tomb', x, y)
    m.set(9, 19, 'block'); m.set(10, 20, 'rubble')
    for x in (10, 23):
        face(m, x, 4, 'window')
    face(m, CLOISTER_CHAPTER[0], 4, 'arch')
    face(m, CLOISTER_REFECTORY[0], 4, 'arch')
    face(m, 17, 4, 'arch')                              # into the nave
    face(m, 14, 4, 'niche')
    face(m, 20, 4, 'plaque')
    m.warp(17, 4, 'abbey_nave', 15, 37, 'up')
    m.warp(CLOISTER_CHAPTER[0], 4, 'abbey_chapter', 12, 19, 'up')
    m.warp(CLOISTER_REFECTORY[0], 4, 'abbey_refectory', 14, 15, 'up')
    m.sign(20, 4, 'cl_plaque')
    for (x, y, t) in ((29, 6, 'urn'), (29, 25, 'rubble'), (4, 25, 'urn'), (5, 25, 'rubble'), (30, 15, 'bones'),
                      (3, 14, 'weeds'), (30, 10, 'weeds'), (4, 9, 'puddle'), (28, 19, 'puddle'), (13, 24, 'kelp'),
                      (19, 6, 'pages'), (24, 24, 'weeds')):
        m.set(x, y, t)
    for x in range(15, 18):
        m.warp(x, 29, 'abbey_court', COURT_FROM_CLOISTER[0], COURT_FROM_CLOISTER[1], 'down')
    m.npc(4, 22, 'lantern', 'down', 'still', 'a_shrine')               # actor 1: a lantern shrine
    m.npc(4, 6, 'chest', 'down', 'still', 'a6_cache2', 'if IA_RACE')   # Interlude A (Ch6)
    m.npc(30, 20, 'child', 'left', 'still', 'a6_child', 'if IA_RACE')  # Bel, hiding in the east walk
    m.trigger(17, 5, 'a6_cl_door', 'if IA_RACE')                         # the church door waits for Bel
    m.chest(29, 21, 'strong_tonic')
    m.chest(13, 16, 'smelling_salts', 2)
    m.init = 'a6_cloister_init'                   # Interlude A's flood (ch6_interlude.evt); nothing in Ch3
    m.write()


def chapter():
    """The chapter house: where the sisters met. The Abbess's desk and daybook,
    the Admiralty writ; a stair up to the scriptorium."""
    rnd = random.Random(36)
    m = Map('abbey_chapter', 'abbey_in', 24, 22, 'wall', music='SONG_ABBEY', encounters='abbey', flags='encall',
            title='The Chapter House')
    m.rect(3, 5, 18, 14, 'flag')
    m.rect(11, 19, 3, 3, 'flag')
    floor(m, 13)
    for x in (5, 18):
        face(m, x, 4, 'window_g')
    face(m, 8, 4, 'shelf'); face(m, 9, 4, 'shelfb'); face(m, 15, 4, 'shelfb')
    face(m, 12, 4, 'niche')
    # stone benches round the walls, where the sisters sat in chapter
    for (x, y, t) in ((4, 8, 'pew_l'), (4, 11, 'pew_broken'), (5, 15, 'pew_l'),
                      (19, 9, 'pew_r'), (19, 12, 'pew_r'), (18, 16, 'pew_broken'),
                      (8, 17, 'pew'), (12, 16, 'pew_broken'), (6, 13, 'stool_tip'), (16, 9, 'stool')):
        m.set(x, y, t)
    pic(m, 'fall_e', 17, 13)                           # the vault's south-east corner came down
    # the Abbess's seat, her desk and daybook
    m.set(11, 7, 'desk'); m.set(13, 7, 'lectern')
    m.set(10, 7, 'candles'); m.set(14, 7, 'candles_out')
    m.sign(13, 7, 'cl_journal')
    m.sign(11, 7, 'ch_writ')
    m.set(12, 11, 'font')
    for (x, y, t) in ((5, 6, 'books'), (17, 6, 'urn'), (8, 13, 'pages'), (14, 12, 'puddle'), (6, 17, 'rubble'),
                      (10, 15, 'weeds')):
        m.set(x, y, t)
    m.set(20, 5, 'stairs_up')
    m.warp(20, 5, 'abbey_scriptorium', 4, 6, 'down')
    m.npc(17, 6, 'lantern', 'down', 'still', 'ch_lamp')               # actor 1: the Abbess's lamp
    for x in range(11, 14):
        m.warp(x, 21, 'abbey_cloister', CLOISTER_CHAPTER[0], 5, 'down')
    m.chest(3, 18, 'oil_cask')
    drifts(m, random.Random(73), 2)               # the sea's silt, painted
    m.write()


def scriptorium():
    """Up under the roof: desks, shelves, the hymnal, the precentor's key."""
    rnd = random.Random(37)
    m = Map('abbey_scriptorium', 'abbey_up', 30, 18, 'wall', music='SONG_ABBEY', encounters='abbey', flags='encall',
            title='The Scriptorium')
    m.rect(2, 5, 26, 11, 'boards')
    for y in range(5, 16):
        for x in range(2, 28):
            if rnd.random() < 0.3:
                m.set(x, y, 'boards2')
    for x in range(5, 27):
        if x in (13, 20):
            face(m, x, 4, 'window')
        else:
            face(m, x, 4, 'shelf' if (x * 7) % 3 else 'shelfb')
    # the roof came in over the east end: rubble and sky (a sunlight shaft, tools/art/shafts.py)
    pic(m, 'fall_e2', 17, 5, flip=True)
    # the copying desks as the sea left them: pairs turned to share a window, some knocked over, stools adrift
    for (x, y, t) in ((5, 7, 'desk'), (6, 8, 'desk~h'), (9, 6, 'desk'), (10, 9, 'desk_tip'), (6, 12, 'desk'),
                      (8, 13, 'desk~h'), (12, 12, 'desk'), (13, 8, 'desk~h'), (15, 14, 'desk_tip'),
                      (22, 13, 'desk'), (23, 11, 'desk~h'),
                      (7, 9, 'stool'), (11, 13, 'stool_tip'), (14, 9, 'stool'), (4, 13, 'stool_tip'),
                      (21, 14, 'stool'), (16, 7, 'stool_tip')):
        m.set(x, y, t)
    m.set(23, 7, 'lectern'); m.sign(23, 7, 'n_hymn')   # the great hymnal
    m.set(25, 10, 'desk'); m.sign(25, 10, 'sc_key')     # the precentor's desk
    m.set(25, 9, 'candles')
    m.sign(12, 12, 'sc_sluices')                       # a book on the bells' works
    for (x, y, t) in ((3, 9, 'books'), (3, 11, 'books'), (26, 14, 'books'), (8, 10, 'pages'), (11, 10, 'pages'),
                      (16, 13, 'pages'), (21, 12, 'pages'), (19, 12, 'pages'), (10, 15, 'puddle'), (24, 13, 'barrel')):
        m.set(x, y, t)
    m.set(4, 5, 'stairs_dn')
    m.warp(4, 5, 'abbey_chapter', 20, 6, 'down')
    m.chest(26, 6, 'kelp_wrap')
    m.chest(3, 15, 'lamp_oil', 3)
    m.write()


def refectory():
    """The sisters' hall and kitchen. A novice hides in the pantry."""
    rnd = random.Random(38)
    m = Map('abbey_refectory', 'abbey_in', 30, 18, 'wall', music='SONG_ABBEY', encounters='abbey', flags='encall',
            title='The Refectory')
    m.rect(2, 5, 26, 10, 'flag')
    m.rect(13, 15, 3, 3, 'flag')
    m.rect(23, 2, 4, 3, 'flag')                        # the pantry, up a step
    floor(m, 17)
    face(m, 6, 4, 'window'); face(m, 10, 4, 'window_g'); face(m, 16, 4, 'hearth'); face(m, 19, 4, 'niche')
    face(m, 23, 1, 'shelfb'); face(m, 24, 1, 'shelf'); face(m, 26, 1, 'shelfb')
    # the long tables: the west one still stands, set for a meal never eaten; the sea took the east one
    # apart and threw its ends against the wall
    m.set(4, 9, 'table_l')
    for x in range(5, 11):
        m.set(x, 9, 'table_bowls' if x in (6, 9) else 'table')
    m.set(11, 9, 'table_r')
    m.set(5, 12, 'table_l'); m.set(6, 12, 'table'); m.set(7, 12, 'table_r')       # a short board, pulled askew
    m.set(9, 13, 'table_tip')
    m.set(15, 11, 'table_l'); m.set(16, 11, 'table_bowls'); m.set(17, 11, 'table_r')
    for (x, y) in ((19, 12), (21, 13), (23, 10)):
        m.set(x, y, 'table_tip')
    for (x, y, t) in ((5, 8, 'stool'), (8, 10, 'stool'), (10, 8, 'stool'), (12, 11, 'stool_tip'),
                      (6, 13, 'stool'), (16, 10, 'stool'), (18, 12, 'stool_tip'), (20, 9, 'stool_tip')):
        m.set(x, y, t)
    pic(m, 'pew_heap', 22, 11)                         # benches piled where the water left them
    m.set(15, 6, 'cauldron'); m.set(17, 6, 'barrel')
    for (x, y, t) in ((26, 7, 'barrel'), (25, 8, 'barrel'), (3, 6, 'crate'), (24, 3, 'barrel'), (26, 3, 'crate'),
                      (8, 11, 'puddle'), (14, 13, 'kelp'), (3, 13, 'rubble'), (12, 6, 'bones')):
        m.set(x, y, t)
    for x in range(13, 16):
        m.warp(x, 17, 'abbey_cloister', CLOISTER_REFECTORY[0], 5, 'down')
    m.npc(25, 3, 'novice', 'down', 'still', 'rf_novice')              # actor 1: Novice Ama
    m.chest(23, 3, 'gull_feather')
    m.chest(3, 10, 'strong_tonic', 2)
    m.chest(26, 13, 'remedy', 3)
    drifts(m, random.Random(72), 2)               # the sea's silt, painted
    m.write()


NAVE_CRYPT = (26, 30)          # left cell of the two-wide crypt stair (flooded until the bells ring)
NAVE_OSSUARY = (4, 30)         # the collapsed ossuary stair: the dry-stairs source for copytile


def nave():
    rnd = random.Random(33)
    m = Map('abbey_nave', 'abbey_in', 30, 40, 'wall', music='SONG_ABBEY', encounters='abbey', flags='encall',
            title='The Nave')
    m.rect(9, 5, 12, 34, 'flag')                       # the nave proper
    m.rect(5, 12, 4, 24, 'flag')                       # aisles
    m.rect(21, 12, 4, 24, 'flag')
    m.rect(14, 39, 3, 1, 'flag')                       # the south door
    # side chapels cut into the walls, each with its own window
    for (x, y) in ((2, 15), (2, 23), (25, 15), (25, 23)):
        m.rect(x, y, 3, 4, 'flag')
    m.rect(1, 30, 4, 4, 'flag')                        # SW: the ossuary stair, belfry stair
    m.rect(25, 30, 4, 4, 'flag')                       # SE: the crypt stair
    floor(m, 7)
    for x in (10, 19):
        face(m, x, 4, 'window')
    face(m, 3, 14, 'window_r'); face(m, 26, 14, 'window_r')
    face(m, 3, 22, 'window_g'); face(m, 26, 22, 'window_g')
    face(m, 6, 11, 'niche'); face(m, 23, 11, 'niche')
    m.set(13, 3, 'rose2_0'); m.set(14, 3, 'rose2_1'); m.set(15, 3, 'rose2_2')
    m.set(13, 4, 'rose_0'); m.set(14, 4, 'rose_1'); m.set(15, 4, 'rose_2')
    pic(m, 'altar', 13, 6)
    m.set(11, 7, 'candles'); m.set(17, 7, 'candles_out')
    m.set(12, 10, 'lectern')
    m.sign(12, 10, 'n_missal')
    m.sign(14, 7, 'n_altar')
    for y in range(9, 36):                             # the runner up the middle
        m.set(14, y, 'runner_l'); m.set(15, y, 'runner_r')
    # pews: the west rows broken off where the sea shoved them into a heap,
    # the east rows a row out of step, gaps where benches were carried off
    for y in range(13, 34, 3):
        if y in (25, 28):
            continue
        m.set(10, y, 'pew_l'); m.set(11, y, 'pew' if y != 22 else 'pew_broken'); m.set(12, y, 'pew_r')
    for y in range(14, 34, 3):
        if y == 20:
            continue
        m.set(17, y, 'pew_l'); m.set(18, y, 'pew' if y != 29 else 'pew_broken'); m.set(19, y, 'pew_r')
    pic(m, 'pew_heap', 9, 25)
    for y in (13, 18, 23, 28):                         # the arcades between nave and aisles
        pic(m, 'pillar', 8, y)
        if y != 18:
            pic(m, 'pillar', 21, y)                    # (one pier went down with the breach)
    # the breach: the sea came through the east aisle wall; masonry fans inward
    for y in range(19, 23):
        m.set(25, y, 'flag')
    pic(m, 'fall_e', 22, 18)
    for (x, y) in ((13, 15), (16, 19), (13, 24), (16, 12)):
        m.set(x, y, 'glow')
    # chapels: the crypt stair (flooded), belfry stair, the collapsed ossuary
    m.set(NAVE_CRYPT[0], NAVE_CRYPT[1], 'stairs_flood'); m.set(NAVE_CRYPT[0] + 1, NAVE_CRYPT[1], 'stairs_flood')
    for dx in (0, 1):
        m.sign(NAVE_CRYPT[0] + dx, NAVE_CRYPT[1], 'n_cryptstair')
        m.warp(NAVE_CRYPT[0] + dx, NAVE_CRYPT[1], 'abbey_crypt', 17 + dx, 4, 'down')
    m.reach_open = [NAVE_CRYPT, (NAVE_CRYPT[0] + 1, NAVE_CRYPT[1])]
    m.set(NAVE_OSSUARY[0], NAVE_OSSUARY[1], 'stairs_dn')
    m.set(NAVE_OSSUARY[0], NAVE_OSSUARY[1] + 1, 'rubble')
    m.sign(NAVE_OSSUARY[0], NAVE_OSSUARY[1], 'n_ossuary')
    m.set(2, 30, 'stairs_up')
    m.warp(2, 30, 'abbey_belfry', 12, 16, 'up')
    m.trigger(2, 31, 'n_belfrylock', 'unless RINGER_KEY')
    for (x, y, t) in ((3, 16, 'tomb_0_0'), (3, 17, 'tomb_0_1'), (26, 16, 'tomb_0_0'), (26, 17, 'tomb_0_1'),
                      (3, 24, 'urn'), (26, 24, 'font'), (4, 26, 'candles_out'), (25, 26, 'bones'),
                      (22, 33, 'rubble'), (28, 33, 'urn'), (6, 34, 'bones'), (9, 37, 'urn'), (20, 37, 'urn'),
                      (5, 13, 'weeds'), (24, 35, 'weeds'), (6, 20, 'puddle'), (22, 27, 'puddle'),
                      (10, 36, 'kelp'), (23, 14, 'pages')):
        m.set(x, y, t)
    for x in range(14, 17):
        m.warp(x, 39, 'abbey_cloister', 17, 5, 'down')
    m.npc(11, 36, 'lantern', 'down', 'still', 'a_shrine')              # actor 1: by the south door
    m.npc(27, 15, 'chest', 'down', 'still', 'a6_cache3', 'if IA_RACE')  # Interlude A (Ch6)
    for x in range(9, 21):                                              # Interlude A: the chancel steps
        m.trigger(x, 11, 'a6_safe', 'if IA_RACE')
    m.chest(2, 18, 'oil_cask')
    m.chest(27, 25, 'strong_tonic', 2)
    for x in range(13, 17):
        m.trigger(x, 34, 'n_acolytes', 'unless NAVE_FOUGHT')
    m.init = 'n_init'
    drifts(m, random.Random(71), 4)               # the sea's silt, painted
    m.write()


def belfry():
    """The ringing chamber: four bells, no names on them. The hymn says which
    voice rings when (b_* scripts)."""
    m = Map('abbey_belfry', 'abbey_up', 24, 20, 'wall', music='SONG_ABBEY', encounters='belfry',
            title='The Belfry')
    m.rect(3, 4, 18, 14, 'boards')
    rnd = random.Random(34)
    for y in range(4, 18):
        for x in range(3, 21):
            if rnd.random() < 0.3:
                m.set(x, y, 'boards2')
    for x in (4, 20):
        face(m, x, 3, 'window_g')
    face(m, 7, 3, 'plaque')
    m.sign(7, 3, 'b_plaque')
    # left to right: the bright voice, the deep voice, the cracked one, the middle voice. They hang at
    # different heights from beams of different ages, so they don't stand in a parade (art-r7)
    for (nm, x, y, sc) in (('bell_treble', 4, 7, 'b_treble'), ('bell_great', 8, 5, 'b_great'),
                           ('bell_cracked', 13, 8, 'b_cracked'), ('bell_mid', 17, 6, 'b_mid')):
        w, h = pic(m, nm, x, y)
        for cx in range(x, x + w):
            m.sign(cx, y + h - 1, sc)
        m.set(x + w // 2, y + h, 'ropes')
        m.sign(x + w // 2, y + h, sc)
    pic(m, 'fall_e2', 17, 13, flip=True)               # part of the louvre roof came down
    pic(m, 'bell_down', 13, 14)                        # a fifth bell, fallen with it long ago
    pic(m, 'boards_hole', 8, 12)                       # ... through the floor where it hung
    pic(m, 'hanger_empty', 8, 11)                      # and its hanger, empty, above the hole
    for (x, y, t) in ((3, 15, 'beam'), (10, 15, 'beam'), (20, 11, 'crate'), (7, 14, 'bell_small'), (20, 5, 'bones'),
                      (11, 12, 'pages'), (6, 11, 'stool_tip'), (16, 11, 'bones')):
        m.set(x, y, t)
    m.set(12, 17, 'stairs_dn')
    m.warp(12, 17, 'abbey_nave', 2, 31, 'down')
    m.npc(4, 12, 'lantern', 'down', 'still', 'a_shrine')               # actor 1: Hob left one here too
    m.chest(20, 16, 'oil_cask')
    m.write()


CRYPT_VAULT = (17, 30)         # left cell of the stair down to the bell vault


def crypt():
    rnd = random.Random(35)
    m = Map('abbey_crypt', 'abbey_dk', 40, 34, 'wall', music='SONG_CRYPT', encounters='crypt', flags='encall dark',
            title='The Crypt')
    m.rect(16, 3, 4, 6, 'flag')                        # the stair landing
    m.rect(4, 9, 32, 3, 'flag')                        # the long gallery
    m.rect(4, 12, 3, 14, 'flag')                       # west walk
    m.rect(33, 12, 3, 14, 'flag')                      # east walk
    m.rect(36, 17, 2, 8, 'flag')                       # where the vault fell the walk bulges east
    m.rect(9, 14, 8, 6, 'flag')                        # the old tombs
    m.rect(7, 16, 2, 2, 'flag')
    m.rect(20, 14, 9, 6, 'flag')                       # the store (Admiralty snuffers)
    m.rect(29, 16, 4, 2, 'flag')
    m.rect(4, 26, 32, 3, 'flag')                       # the south gallery
    m.rect(15, 29, 6, 2, 'flag')                       # the vault stair landing
    floor(m, 9)
    # silt and standing water: the crypt held the sea until the bells rang
    pic(m, 'fall_e', 34, 18)                           # a fallen vault: the path bends round it
    drifts(m, rnd, 5)
    for (x, y) in ((6, 10), (14, 10), (29, 10), (8, 27), (27, 27), (5, 23), (34, 14), (22, 27), (15, 17),
                   (24, 18), (31, 9), (18, 6)):
        m.set(x, y, 'puddle')
    for (x, y) in ((11, 28), (30, 26), (6, 13), (21, 9)):
        m.set(x, y, 'kelp')
    # tombs and bone shelves
    for (x, y) in ((10, 15), (13, 17), (15, 14)):     # the old tombs, shifted when the sea came in
        pic(m, 'tomb', x, y)
    for (x, y, t) in ((9, 18, 'skulls'), (16, 18, 'skulls'), (16, 14, 'urn'), (9, 14, 'bones'),
                      (20, 14, 'snuffers'), (21, 14, 'snuffers'), (23, 14, 'snuffers'), (24, 14, 'crate'),
                      (25, 14, 'crate'), (28, 17, 'crate'), (20, 17, 'snuffers'), (22, 18, 'snuffers'),
                      (26, 18, 'crate'), (27, 18, 'crate'), (13, 10, 'bones'),
                      (4, 27, 'urn'), (35, 27, 'urn'), (18, 27, 'bones'), (15, 30, 'rubble'),
                      (20, 30, 'rubble'), (35, 12, 'bones')):
        m.set(x, y, t)
    for x in (10, 15, 21, 27):
        face(m, x, 8, 'niche')
    face(m, 6, 8, 'arch')                               # to the ossuary
    m.warp(6, 8, 'abbey_ossuary', 15, 21, 'up')
    face(m, 18, 2, 'plaque')
    m.sign(18, 2, 'k_plaque')
    # the sea-gate: barred from the sea side, east end of the long gallery
    m.set(32, 7, 'gdoor2_0'); m.set(33, 7, 'gdoor2_1')
    m.set(32, 8, 'gdoor_0'); m.set(33, 8, 'gdoor_1')
    m.sign(32, 8, 'k_seagate'); m.sign(33, 8, 'k_seagate')
    m.set(17, 3, 'stairs_up'); m.set(18, 3, 'stairs_up')
    for x in (17, 18):
        m.warp(x, 3, 'abbey_nave', NAVE_CRYPT[0] + (x - 17), NAVE_CRYPT[1] + 1, 'down')
    for (x, y) in ((22, 14), (21, 14), (23, 14), (20, 17)):
        m.sign(x, y, 'k_snuffers')
    m.set(CRYPT_VAULT[0], CRYPT_VAULT[1], 'stairs_dn'); m.set(CRYPT_VAULT[0] + 1, CRYPT_VAULT[1], 'stairs_dn')
    for dx in (0, 1):
        m.warp(CRYPT_VAULT[0] + dx, CRYPT_VAULT[1], 'abbey_vault', 12 + dx, 4, 'down')
    m.npc(34, 24, 'lantern', 'down', 'still', 'a_shrine')              # actor 1
    m.chest(27, 15, 'admiralty_seal')
    m.chest(7, 16, 'strong_tonic', 2)
    m.chest(35, 13, 'oil_cask')
    m.init = 'k_crypt'                                 # the last of the flood running out
    m.write()


def ossuary():
    """The ringers' bones, shelved in the walls. Off the crypt to the north-west;
    a detour for treasure and the story of the Old Mother."""
    rnd = random.Random(39)
    m = Map('abbey_ossuary', 'abbey_dk', 30, 24, 'wall', music='SONG_CRYPT', encounters='crypt', flags='encall dark',
            title='The Ossuary')
    m.rect(13, 18, 5, 6, 'flag')                       # the passage up from the crypt
    m.rect(3, 13, 24, 5, 'flag')                       # the lower hall
    m.rect(3, 5, 6, 8, 'flag')                         # west bay
    m.rect(21, 5, 6, 8, 'flag')                        # east bay
    m.rect(11, 4, 8, 6, 'flag')                        # the ringers' chapel
    m.rect(9, 7, 2, 2, 'flag'); m.rect(19, 7, 2, 2, 'flag')
    floor(m, 19)
    for x in range(3, 9):
        face(m, x, 4, 'skullwall')
    for x in range(21, 27):
        face(m, x, 4, 'skullwall')
    for x in (4, 7, 22, 25):
        face(m, x, 12, 'skullwall') if False else None
    for x in range(11, 19):
        face(m, x, 3, 'skullwall' if x not in (14, 15) else 'plaque')
    m.sign(14, 3, 'o_ringers'); m.sign(15, 3, 'o_ringers')
    for x in (12, 17):
        pic(m, 'tomb', x, 6)
    # the east bay's vault came down: its north-east corner is buried to the ceiling
    m.rect(24, 5, 3, 2, 'wall'); m.rect(25, 7, 2, 2, 'wall')
    pic(m, 'fall_e2', 22, 6)
    for (x, y, t) in ((21, 9, 'rubble'), (23, 10, 'rubble'), (22, 11, 'skulls'), (24, 9, 'bones')):
        m.set(x, y, t)
    pic(m, 'fall_e', 4, 7, flip=True)                  # the west bay's shelves came away from the wall
    for (x, y, t) in ((8, 13, 'bones'), (9, 12, 'skulls'), (25, 12, 'bones'), (20, 13, 'skulls'), (8, 6, 'skulls'),
                      (12, 14, 'skulls'), (13, 15, 'bones'), (12, 16, 'bones'), (22, 16, 'skulls'), (23, 15, 'bones'),
                      (16, 13, 'urn'), (19, 15, 'candles_out'), (10, 13, 'rubble'), (21, 14, 'silt'), (5, 15, 'urn'),
                      (25, 16, 'urn'), (9, 15, 'bones'), (20, 16, 'bones'), (13, 8, 'candles_out'),
                      (16, 8, 'candles_out'), (11, 16, 'puddle'), (18, 14, 'puddle'), (6, 12, 'silt'),
                      (24, 6, 'rubble'), (3, 17, 'rubble'), (14, 21, 'kelp'), (17, 19, 'bones')):
        m.set(x, y, t)
    for x in range(13, 18):
        m.warp(x, 23, 'abbey_crypt', 6, 9, 'down')
    m.chest(3, 6, 'strong_tonic', 3)
    m.chest(26, 11, 'smelling_salts', 2)
    m.chest(15, 5, 'tide_draught')
    m.write()


def vault():
    """The bell vault under the crypt: no random fights. A lamp in the
    antechamber; the Old Mother and the Abbess in the chamber beyond."""
    m = Map('abbey_vault', 'abbey_dk', 26, 24, 'wall', music='SONG_CRYPT', encounters='crypt_quiet', flags='dark',
            title='The Bell Vault')
    m.rect(9, 3, 8, 6, 'flag')                         # the antechamber
    m.rect(11, 9, 4, 3, 'flag')
    m.rect(3, 12, 20, 10, 'flag')                      # the bell chamber
    floor(m, 21)
    face(m, 13, 2, 'plaque'); m.sign(13, 2, 'v_plaque')
    m.set(12, 3, 'stairs_up'); m.set(13, 3, 'stairs_up')
    for dx in (0, 1):
        m.warp(12 + dx, 3, 'abbey_crypt', CRYPT_VAULT[0] + dx, CRYPT_VAULT[1] - 1, 'up')
    pic(m, 'bell_fallen', 11, 16)
    for (x, y, t) in ((4, 13, 'urn'), (21, 13, 'urn'), (8, 14, 'candles_out'), (17, 14, 'candles_out'),
                      (5, 19, 'bones'), (20, 20, 'bones'), (4, 20, 'puddle'), (19, 15, 'puddle'),
                      (7, 17, 'silt'), (16, 20, 'kelp'), (10, 5, 'rubble'), (15, 7, 'puddle')):
        m.set(x, y, t)
    m.npc(10, 18, 'abbess', 'right', 'still', 'k_abbess')             # actor 1
    m.npc(15, 5, 'lantern', 'down', 'still', 'a_shrine')               # actor 2: the last of Hob's lamps
    for x in range(11, 15):
        m.trigger(x, 11, 'k_wraith', 'unless WRAITH_DEAD')
    m.init = 'k_init'
    m.write()


def main():
    court()
    cloister()
    chapter()
    scriptorium()
    refectory()
    nave()
    belfry()
    crypt()
    ossuary()
    vault()


if __name__ == '__main__':
    main()
