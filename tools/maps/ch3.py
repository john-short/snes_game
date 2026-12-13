#!/usr/bin/env python3
"""Chapter 3 maps: the Sunken Abbey. The precinct court (the Tidewife camp),
the cloister, the nave, the belfry and the crypt.

Run: python3 tools/maps/ch3.py   (writes assets/maps/*.map; build.py runs it)
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map, pic  # noqa: E402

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
    for y in range(0, 7):
        for x in range(40):
            m.set(x, y, 'roof' if rnd.random() < 0.6 else 'roof2')
    m.hline(0, 7, 40, 'eave')
    for x in range(40):
        m.set(x, 8, 'ashlar_arc' if x % 4 == 1 else 'ashlar')
        m.set(x, 9, 'ashlar')
    pic(m, 'spire', 3, 2)
    m.rect(2, 12, 36, 24, 'flag')
    m.rect(18, 36, 4, 2, 'flag')                       # the precinct gate
    floor(m, 3)
    m.rect(19, 12, 2, 24, 'flag')                      # the processional way, swept
    for (x, y, rx, ry) in ((5, 14, 2.5, 1.5), (34, 16, 2, 2.5), (8, 33, 3, 1.5), (31, 33, 3, 1.5)):
        blob(m, rnd, x, y, rx, ry, 'silt')
    # garden beds of dead sea-grass either side of the way, edged by the old porch
    m.rect(8, 14, 8, 6, 'garden')
    m.rect(24, 14, 8, 6, 'garden')
    for (x, y) in ((11, 16), (28, 16)):
        m.set(x, y, 'urn')
    for x in (7, 16, 23, 32):
        pic(m, 'pillar', x, 13)
    # broken precinct walls: stubs that throw faces and shadows
    for (x, y, w, h) in ((2, 22, 4, 3), (34, 22, 4, 3)):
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
    # the Tidewife camp, round its fire
    pic(m, 'tent', 6, 26)
    pic(m, 'tent', 11, 30)
    pic(m, 'tent', 26, 30)
    pic(m, 'tent', 30, 26)
    m.set(20, 27, 'fire')
    for (x, y, t) in ((17, 27, 'driftwood'), (23, 27, 'driftwood'), (17, 24, 'totem'), (22, 24, 'totem'),
                      (10, 25, 'rack'), (35, 30, 'rack'), (3, 31, 'crate'), (4, 31, 'crate'), (3, 30, 'crate'),
                      (36, 21, 'brazier'), (3, 21, 'brazier'), (27, 34, 'shells'), (13, 22, 'shells'),
                      (17, 33, 'totem'), (22, 33, 'totem'), (36, 33, 'driftwood')):
        m.set(x, y, t)
    scatter(m, rnd, ('rubble', 'weeds', 'weeds'), 8, 3, 20, 34, 4)
    scatter(m, rnd, ('weeds', 'shells', 'rubble'), 6, 3, 33, 34, 3)
    # the gate: back out to the flats
    for x in range(18, 22):
        m.warp(x, 37, 'flats', FLATS_FROM_COURT[0], FLATS_FROM_COURT[1], 'left')
    # people
    m.npc(20, 25, 'sallow', 'down', 'still', 'c_sallow')              # actor 1
    m.npc(14, 32, 'tidewife', 'down', 'still', 'c_wren')               # 2: Sister Wren
    m.npc(27, 33, 'tidewife', 'down', 'still', 'c_rest')               # 3: rest in her tent
    m.npc(29, 28, 'tidewife', 'left', 'still', 'c_trader')             # 4: trader
    m.npc(8, 29, 'tidewife', 'right', 'wander', 'c_sister1')           # 5
    m.npc(27, 21, 'tidewife', 'up', 'wander', 'c_sister2')             # 6
    m.npc(5, 17, 'villager_m2', 'down', 'still', 'c_pilgrim')          # 7: a Gallow man come to see
    m.npc(21, 13, 'tidewife', 'up', 'still', 'c_doorwatch')            # 8: watches the doors
    m.chest(36, 13, 'remedy', 2)
    m.chest(3, 34, 'lamp_oil', 2)
    for x in range(18, 22):
        m.trigger(x, COURT_FROM_FLATS[1] - 2, 'c_arrive', 'unless COURT_SEEN')
    m.init = 'c_init'
    m.write()


def cloister():
    rnd = random.Random(32)
    m = Map('abbey_cloister', 'abbey', 34, 30, 'wall', music='SONG_ABBEY', encounters='abbey', flags='encall',
            title='The Cloister')
    m.rect(3, 5, 28, 22, 'flag')
    m.rect(15, 27, 3, 3, 'flag')                       # the way out to the court
    floor(m, 5)
    m.rect(9, 10, 16, 11, 'garden')                    # the garth: dead sea-grass
    for x in (8, 12, 16, 20, 25):                      # the arcade round the garth
        pic(m, 'pillar', x, 7)
        pic(m, 'pillar', x, 21)
    for y in (11, 15):
        pic(m, 'pillar', 7, y)
        pic(m, 'pillar', 26, y)
    m.set(16, 15, 'font')
    for (x, y) in ((11, 12), (22, 12), (11, 18), (22, 18)):
        pic(m, 'tomb', x, y)
    for x in (6, 10, 23, 27):
        face(m, x, 4, 'window_g' if x in (6, 27) else 'window')
    face(m, 17, 4, 'arch')                              # into the nave
    face(m, 14, 4, 'niche')
    face(m, 20, 4, 'plaque')
    m.warp(17, 4, 'abbey_nave', 15, 37, 'up')
    m.sign(20, 4, 'cl_plaque')
    m.set(4, 6, 'lectern')
    m.sign(4, 6, 'cl_journal')
    for (x, y, t) in ((29, 6, 'urn'), (29, 25, 'rubble'), (4, 25, 'urn'), (5, 25, 'rubble'), (30, 15, 'bones'),
                      (3, 14, 'weeds'), (30, 10, 'weeds')):
        m.set(x, y, t)
    for x in range(15, 18):
        m.warp(x, 29, 'abbey_court', COURT_FROM_CLOISTER[0], COURT_FROM_CLOISTER[1], 'down')
    m.npc(4, 22, 'lantern', 'down', 'still', 'a_shrine')               # actor 1: a lantern shrine
    m.chest(29, 21, 'strong_tonic')
    m.chest(13, 16, 'smelling_salts', 2)
    m.write()


NAVE_CRYPT = (26, 30)          # left cell of the two-wide crypt stair (flooded until the bells ring)
NAVE_OSSUARY = (4, 30)         # the collapsed ossuary stair: the dry-stairs source for copytile


def nave():
    rnd = random.Random(33)
    m = Map('abbey_nave', 'abbey', 30, 40, 'wall', music='SONG_ABBEY', encounters='abbey', flags='encall',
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
    m.sign(12, 10, 'n_hymn')
    m.sign(14, 7, 'n_altar')
    for y in range(9, 36):                             # the runner up the middle
        m.set(14, y, 'runner_l'); m.set(15, y, 'runner_r')
    for y in range(13, 34, 3):                         # pews either side
        m.set(10, y, 'pew_l'); m.set(11, y, 'pew' if y != 22 else 'pew_broken'); m.set(12, y, 'pew_r')
        m.set(17, y, 'pew_l'); m.set(18, y, 'pew' if y != 25 else 'pew_broken'); m.set(19, y, 'pew_r')
    for y in (13, 18, 23, 28):                         # the arcades between nave and aisles
        pic(m, 'pillar', 8, y)
        pic(m, 'pillar', 21, y)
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
    m.warp(2, 30, 'abbey_belfry', 9, 14, 'up')
    for (x, y, t) in ((3, 16, 'tomb_0_0'), (3, 17, 'tomb_0_1'), (26, 16, 'tomb_0_0'), (26, 17, 'tomb_0_1'),
                      (3, 24, 'urn'), (26, 24, 'font'), (4, 26, 'candles_out'), (25, 26, 'bones'),
                      (22, 33, 'rubble'), (28, 33, 'urn'), (6, 34, 'bones'), (9, 37, 'urn'), (20, 37, 'urn'),
                      (5, 13, 'weeds'), (24, 35, 'weeds')):
        m.set(x, y, t)
    for x in range(14, 17):
        m.warp(x, 39, 'abbey_cloister', 17, 5, 'down')
    m.npc(11, 36, 'lantern', 'down', 'still', 'a_shrine')              # actor 1: by the south door
    m.chest(2, 18, 'oil_cask')
    m.chest(27, 25, 'strong_tonic', 2)
    for x in range(13, 17):
        m.trigger(x, 34, 'n_acolytes', 'unless NAVE_FOUGHT')
    m.init = 'n_init'
    m.write()


def belfry():
    m = Map('abbey_belfry', 'abbey', 20, 18, 'wall', music='SONG_ABBEY', encounters='belfry', flags='encall',
            title='The Belfry')
    m.rect(3, 4, 14, 12, 'boards')
    rnd = random.Random(34)
    for y in range(4, 16):
        for x in range(3, 17):
            if rnd.random() < 0.3:
                m.set(x, y, 'boards2')
    for x in (5, 14):
        face(m, x, 3, 'window_g')
    face(m, 9, 3, 'plaque')
    m.sign(9, 3, 'b_plaque')
    pic(m, 'bell_mother', 4, 6)
    pic(m, 'bell_sister', 9, 6)
    pic(m, 'bell_daughter', 14, 7)
    for (x, y) in ((4, 8), (5, 8)):
        m.set(x, y, 'ropes')
    m.set(9, 8, 'ropes'); m.set(14, 8, 'ropes')
    m.sign(4, 7, 'b_mother'); m.sign(5, 7, 'b_mother')
    m.sign(9, 7, 'b_sister')
    m.sign(14, 7, 'b_daughter')
    for (x, y, t) in ((3, 13, 'beam'), (16, 12, 'crate'), (12, 14, 'bell_small'), (16, 5, 'bones')):
        m.set(x, y, t)
    m.set(9, 15, 'stairs_dn')
    m.warp(9, 15, 'abbey_nave', 2, 31, 'down')
    m.chest(16, 14, 'oil_cask')
    m.write()


def crypt():
    rnd = random.Random(35)
    m = Map('abbey_crypt', 'abbey', 36, 34, 'wall', music='SONG_CRYPT', encounters='crypt', flags='encall dark',
            title='The Crypt')
    m.rect(16, 3, 4, 6, 'flag')                        # the stair landing
    m.rect(4, 9, 28, 3, 'flag')                        # the long gallery
    m.rect(4, 12, 3, 14, 'flag')                       # west walk
    m.rect(29, 12, 3, 10, 'flag')                      # east walk
    m.rect(9, 14, 8, 6, 'flag')                        # ossuary vault
    m.rect(7, 16, 2, 2, 'flag')
    m.rect(20, 14, 7, 5, 'flag')                       # the store (Admiralty snuffers)
    m.rect(27, 16, 2, 2, 'flag')
    m.rect(4, 26, 28, 3, 'flag')                       # the south gallery
    m.rect(29, 22, 3, 4, 'flag')
    m.rect(12, 29, 12, 4, 'flag')                      # the bell chamber
    floor(m, 9)
    for (x, y) in ((6, 10), (11, 10), (24, 10), (29, 10), (8, 27), (27, 27)):
        m.set(x, y, 'flag_wet')
    for (x, y) in ((5, 14), (5, 18), (5, 22), (30, 14), (30, 18)):
        m.set(x, y, 'silt')
    # tombs and bone shelves
    for x in (10, 12, 14):
        pic(m, 'tomb', x, 15)
    for (x, y, t) in ((9, 18, 'skulls'), (16, 18, 'skulls'), (16, 14, 'urn'), (9, 14, 'bones'),
                      (20, 14, 'snuffers'), (21, 14, 'snuffers'), (23, 14, 'snuffers'), (24, 14, 'crate'),
                      (25, 14, 'crate'), (26, 17, 'crate'), (20, 17, 'snuffers'), (13, 10, 'bones'),
                      (22, 10, 'skulls'), (4, 27, 'urn'), (31, 27, 'urn'), (18, 27, 'bones'), (12, 31, 'rubble'),
                      (23, 31, 'rubble'), (12, 29, 'candles_out'), (23, 29, 'candles_out'), (31, 12, 'bones')):
        m.set(x, y, t)
    for x in (8, 15, 21, 28):
        face(m, x, 8, 'niche')
    face(m, 18, 2, 'plaque')
    m.sign(18, 2, 'k_plaque')
    m.set(17, 3, 'stairs_up'); m.set(18, 3, 'stairs_up')
    for x in (17, 18):
        m.warp(x, 3, 'abbey_nave', NAVE_CRYPT[0] + (x - 17), NAVE_CRYPT[1] + 1, 'down')
    m.sign(22, 14, 'k_snuffers'); m.sign(21, 14, 'k_snuffers'); m.sign(23, 14, 'k_snuffers')
    m.sign(20, 17, 'k_snuffers')
    m.set(22, 14, 'snuffers')
    pic(m, 'bell_mother', 17, 29)                      # the great bell, fallen
    m.npc(16, 31, 'abbess', 'right', 'still', 'k_abbess')             # actor 1
    m.npc(30, 24, 'lantern', 'down', 'still', 'a_shrine')              # actor 2
    m.chest(26, 15, 'admiralty_seal')
    m.chest(7, 16, 'strong_tonic', 2)
    m.chest(31, 13, 'oil_cask')
    for x in range(12, 24):
        m.trigger(x, 28, 'k_wraith', 'unless WRAITH_DEAD')
    m.init = 'k_init'
    m.write()


def main():
    court()
    cloister()
    nave()
    belfry()
    crypt()


if __name__ == '__main__':
    main()
