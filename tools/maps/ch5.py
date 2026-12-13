#!/usr/bin/env python3
"""Chapter 5 maps: the Shoals (the dry sea between Veil, the Abbey and the
fort) and Fort Corvane: the gate, the cells, the yard, the barracks, the keep.

Run: python3 tools/maps/ch5.py   (writes assets/maps/*.map; build.py runs it)
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map, pic  # noqa: E402
from ch2 import MUDS, mud_field, shape, tidy, scatter  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'))
from pixel import value_noise  # noqa: E402

# connections (assets/scripts/ch5.evt uses these too)
SHOALS_FROM_VEIL = (52, 40)
SHOALS_FROM_ABBEY = (8, 40)
SHOALS_FROM_FORT = (31, 3)
GATE_FROM_SHOALS = (20, 29)
YARD_FROM_CELLS = (40, 16)
YARD_FROM_BARRACKS = (7, 16)
YARD_FROM_KEEP = (24, 8)
FLAGS = ('flags',) * 5 + ('flags2',) * 2
COBS = ('cobble',) * 6 + ('cobble2',) * 3 + ('cobble3', 'cobble_wet')


def face(m, x, y, kind):
    m.set(x, y - 1, kind + '2')
    m.set(x, y, kind)


def vary(m, seed, pool, on):
    rnd = random.Random(seed)
    for y in range(m.h):
        for x in range(m.w):
            if m.get(x, y) == on:
                m.set(x, y, rnd.choice(pool))


# ---------------------------------------------------------------------------
def shoals():
    rnd = random.Random(51)
    m = Map('shoals', 'seabed', 64, 44, 'mud', music='SONG_FLATS', encounters='shoals', title='The Shoals')
    mud_field(m, 11)
    nz = value_noise(m.w, m.h, 5, seed=13, wrap=False)
    nz2 = value_noise(m.w, m.h, 3, seed=29, wrap=False)
    # the fort's rock (north), Veil's cliffs (south-east), the abbey reef (south-west), sandbank islets
    shape(m, 'isle', lambda x, y: ((x - 31) / 16) ** 2 + ((y + 4) / 6.5) ** 2, nz, 0.4)
    shape(m, 'isle', lambda x, y: ((x - 66) / 12) ** 2 + ((y - 46) / 10) ** 2, nz, 0.5)
    shape(m, 'isle', lambda x, y: ((x + 2) / 9) ** 2 + ((y - 47) / 9) ** 2, nz, 0.5)
    for (ix, iy, rx, ry) in ((14, 16, 4.5, 3.5), (47, 18, 4, 3.2), (24, 30, 3.6, 3), (40, 31, 3.4, 2.8),
                             (6, 6, 4, 4), (58, 7, 4, 3.6)):
        shape(m, 'isle', lambda x, y, ix=ix, iy=iy, rx=rx, ry=ry: ((x - ix) / rx) ** 2 + ((y - iy) / ry) ** 2,
              nz, 0.6)
    tidy(m, 'isle')
    for (x, y, rx, ry) in ((20, 22, 4, 2.5), (36, 12, 3.5, 2.2), (52, 28, 3, 2.5), (10, 30, 3, 2)):
        shape(m, 'salt', lambda xx, yy, x=x, y=y, rx=rx, ry=ry: ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2,
              nz2, 0.7, keep=('isle',))
    for (x, y, rx, ry) in ((30, 22, 5, 3), (45, 38, 4, 2.5), (16, 36, 4, 2.5)):
        shape(m, 'wet', lambda xx, yy, x=x, y=y, rx=rx, ry=ry: ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2,
              nz2, 0.7, keep=('isle',))
    # the causeway steps up to the fort, the quay steps to Veil, the pilgrim road
    fx, fy = SHOALS_FROM_FORT
    m.rect(fx - 2, 0, 5, fy - 1, 'isle')
    m.set(fx, fy - 2, 'steps2'); m.set(fx, fy - 1, 'steps')
    m.rect(fx - 1, fy, 3, 2, 'mud_flat')
    vx, vy = SHOALS_FROM_VEIL
    m.rect(vx - 2, vy, 6, 4, 'mud_flat')
    ax, ay = SHOALS_FROM_ABBEY
    m.rect(ax - 2, ay, 5, 4, 'mud_flat')
    # the Admiralty's marked road: trail from Veil to the fort, a branch to the abbey road
    m.path([(vx, vy), (vx, 34), (34, 34), (34, 10), (fx, 10), (fx, fy)], 'trail', 2)
    m.path([(34, 34), (ax, 34), (ax, ay)], 'trail', 2)
    # kelp beds (fights), coral, rock, wreckage of the Admiralty's beached patrol
    for (x, y, w, h) in ((8, 22, 6, 4), (40, 22, 7, 3), (22, 38, 6, 3), (50, 12, 5, 4), (18, 8, 6, 3)):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if m.get(xx, yy) in MUDS and rnd.random() < 0.6:
                    m.set(xx, yy, 'kelp')
    pic(m, 'smack', 42, 25)
    pic(m, 'whale', 12, 25)
    pic(m, 'buoy', 37, 14)
    scatter(m, rnd, ('coral', 'staghorn', 'seafan', 'anemone'), 24, 2, 4, 60, 34)
    scatter(m, rnd, ('boulder', 'spire', 'boulder'), 10, 2, 4, 60, 34)
    scatter(m, rnd, ('shells', 'fishbones', 'shells'), 26, 2, 4, 60, 38, clear=0)
    scatter(m, rnd, ('anchor', 'barrel', 'crate'), 6, 26, 8, 16, 26)
    irnd = random.Random(78)
    for y in range(1, m.h - 3):
        for x in range(1, m.w - 1):
            if all(m.get(x + dx, y + dy) == 'isle' for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2, 3)):
                r = irnd.random()
                m.set(x, y, 'gorse' if r < 0.05 else 'thrift' if r < 0.1 else 'cairn' if r < 0.11
                      else 'isle_b' if r < 0.28 else 'isle')
    # Durrow's sand-yacht waits under the fort rock once Hob is free
    pic(m, 'smack', fx + 3, fy + 1)
    m.npc(fx + 2, fy + 3, 'officer', 'left', 'still', 's_durrow', 'if HOB_FREED')      # actor 1
    m.npc(44, 34, 'soldier', 'left', 'wander', 's_patrol')                              # 2
    m.chest(14, 15, 'strong_tonic', 2)
    m.chest(47, 17, 'oil_cask')
    m.chest(58, 6, 'tide_draught')
    m.chest(6, 5, 'storm_jar', 2)
    for x in range(vx - 2, vx + 4):
        m.warp(x, m.h - 1, 'veil', 23, 43, 'up')
    for x in range(ax - 2, ax + 3):
        m.warp(x, m.h - 1, 'abbey_court', 20, 35, 'up')
    m.warp(fx, fy - 2, 'fort_gate', GATE_FROM_SHOALS[0], GATE_FROM_SHOALS[1], 'up')
    m.init = 's_init'
    m.write()


def gate():
    rnd = random.Random(52)
    m = Map('fort_gate', 'fort', 40, 32, 'rampart', music='SONG_FORT', title='Fort Corvane')
    # the curtain wall: merlons on top, two bastions, the gatehouse in the middle
    m.hline(0, 0, 40, 'merlons')
    m.rect(0, 1, 40, 9, 'rampart')
    m.rect(2, 10, 36, 22, 'cobble')
    m.rect(2, 10, 7, 6, 'rampart'); m.rect(31, 10, 7, 6, 'rampart')      # bastions
    m.hline(2, 10, 7, 'merlons'); m.hline(31, 10, 7, 'merlons')
    m.set(19, 8, 'fgate2_0'); m.set(20, 8, 'fgate2_1')
    m.set(19, 9, 'fgate_0'); m.set(20, 9, 'fgate_1')
    for x in (12, 27):
        face(m, x, 9, 'fbanner')
    for x in (10, 15, 24, 29):
        face(m, x, 9, 'slit')
    for x in (4, 34):
        face(m, x, 15, 'slit')
    # the dry ditch in front, and the causeway over it
    m.rect(2, 20, 36, 4, 'ditch')
    m.rect(18, 20, 4, 4, 'walk')
    for (x, y) in ((11, 17), (28, 17), (6, 26), (33, 26)):
        m.set(x, y, 'cannon')
    for (x, y, t) in ((12, 17, 'shot'), (27, 17, 'shot'), (5, 26, 'keg'), (34, 26, 'keg'), (17, 12, 'brazier'),
                      (22, 12, 'brazier'), (9, 27, 'crate'), (10, 27, 'crate'), (30, 27, 'sacks')):
        m.set(x, y, t)
    vary(m, 3, COBS, 'cobble')
    m.sign(19, 9, 'fg_gate'); m.sign(20, 9, 'fg_gate')
    for x in range(18, 22):
        m.warp(x, m.h - 1, 'shoals', SHOALS_FROM_FORT[0], SHOALS_FROM_FORT[1], 'down')
    for x in range(18, 22):
        m.trigger(x, 25, 'fg_capture', 'unless CAPTURED')
    m.write()


def cells():
    m = Map('fort_cells', 'fort', 30, 20, 'rampart', music='SONG_KEEP', title='The Cells')
    m.rect(2, 3, 26, 12, 'flags')
    # four cells along the north wall, split by short walls, barred along row 6
    for x in (7, 13, 19):
        m.rect(x, 3, 1, 3, 'rampart')
    m.rect(25, 3, 1, 3, 'rampart')
    for x in range(2, 25):
        if m.get(x, 6) == 'flags' and x not in (7, 13, 19):
            m.set(x, 6, 'bars')
    for x in (7, 13, 19):
        m.set(x, 6, 'rampart')
    for x in (4, 10, 16, 22):
        m.set(x, 6, 'bars_door')
    m.set(27, 13, 'bars_open')                          # reference: an open cell door (copytile source)
    for (x, y, t) in ((3, 4, 'straw'), (5, 3, 'bucket'), (9, 4, 'straw'), (11, 3, 'chains'), (15, 4, 'straw'),
                      (21, 3, 'chains'), (23, 4, 'straw'), (17, 3, 'bucket')):
        m.set(x, y, t)
    # the guard room (east) and the corridor
    for x in range(2, 28):
        face(m, x, 2, 'rampart') if False else None
    face(m, 27, 2, 'musket'); face(m, 26, 2, 'board')
    m.set(26, 9, 'fdesk'); m.set(27, 10, 'seachest'); m.set(24, 12, 'brazier_f'); m.set(3, 12, 'brazier_f')
    m.set(27, 3, 'fstairs_up')
    m.warp(27, 3, 'fort_yard', YARD_FROM_CELLS[0], YARD_FROM_CELLS[1], 'down')
    vary(m, 4, FLAGS, 'flags')
    m.npc(16, 4, 'varrin', 'down', 'still', 'fc_brannoc')               # 1: Osk's cousin
    m.npc(26, 8, 'soldier', 'down', 'still', 'fc_guard', 'unless TAMSIN_JOINED')   # 2: the turnkey (gone after)
    m.chest(22, 3, 'cell_key')
    m.chest(28 - 3, 13, 'strong_tonic', 2)
    m.reach_open = [(4, 6), (10, 6), (16, 6), (22, 6)]
    m.init = 'fc_init'
    m.write()


def yard():
    rnd = random.Random(53)
    m = Map('fort_yard', 'fort', 48, 36, 'rampart', music='SONG_FORT', encounters='fort', flags='encall',
            title='Fort Corvane')
    m.hline(0, 0, 48, 'merlons')
    m.rect(2, 8, 44, 24, 'cobble')
    # the keep across the north
    face(m, 24, 7, 'fdoor_iron')
    for x in (16, 32):
        face(m, x, 7, 'fbanner')
    for x in (12, 20, 28, 36):
        face(m, x, 7, 'fwindow_lit')
    m.sign(24, 7, 'fy_keepdoor')
    m.warp(24, 7, 'fort_keep', 16, 27, 'up')
    # the barracks (west) and the cell block (east)
    m.rect(2, 10, 12, 6, 'rampart'); m.hline(2, 10, 12, 'merlons')
    face(m, 7, 15, 'fdoor'); face(m, 4, 15, 'fwindow'); face(m, 11, 15, 'fwindow_lit')
    m.warp(7, 15, 'fort_barracks', 16, 18, 'up')
    m.rect(34, 10, 12, 6, 'rampart'); m.hline(34, 10, 12, 'merlons')
    face(m, 40, 15, 'fdoor'); face(m, 37, 15, 'slit'); face(m, 43, 15, 'slit')
    m.warp(40, 15, 'fort_cells', 27, 4, 'down')
    # the drill ground: the signal mast with its capped lantern, guns on the south wall
    pic(m, 'mast', 24, 16)
    m.sign(24, 18, 'fy_mast')
    pic(m, 'gunboat', 4, 22)
    pic(m, 'ftent', 30, 22); pic(m, 'ftent', 34, 22); pic(m, 'ftent', 38, 22)
    for x in (10, 16, 32, 38):
        m.set(x, 30, 'cannon')
    for (x, y, t) in ((11, 30, 'shot'), (17, 30, 'shot'), (33, 30, 'keg'), (39, 30, 'shot'), (20, 20, 'target'),
                      (28, 20, 'target'), (14, 12, 'brazier'), (34, 12, 'brazier'), (3, 17, 'crate'),
                      (4, 17, 'crate'), (44, 17, 'sacks'), (44, 18, 'keg'), (22, 25, 'pole'), (12, 26, 'keg'),
                      (42, 27, 'crate')):
        m.set(x, y, t)
    vary(m, 5, COBS, 'cobble')
    m.npc(23, 12, 'soldier', 'right', 'wander', 'fy_marine1')          # 1
    m.npc(30, 27, 'soldier', 'left', 'still', 'fy_marine2')            # 2
    m.chest(45, 29, 'oil_cask', 2)
    m.chest(2, 29, 'firecracker', 3)
    m.trigger(24, 8, 'fy_keepstep', 'unless KEEP_KEY')
    m.init = 'fy_init'
    m.reach_open = [(24, 7)]
    m.write()


def barracks():
    m = Map('fort_barracks', 'fort', 34, 22, 'rampart', music='SONG_FORT', encounters='fort', flags='encall',
            title='The Barracks')
    m.rect(2, 3, 11, 9, 'planks')                       # bunk room
    m.rect(15, 3, 9, 9, 'planks')                       # mess
    m.rect(26, 3, 6, 9, 'flags')                        # the quartermaster's office
    m.rect(2, 14, 30, 4, 'planks')                      # corridor
    for x in (6, 9, 19, 28):                            # doorways from the corridor
        m.rect(x, 12, 2 if x != 28 else 1, 2, 'planks' if x != 28 else 'flags')
    m.rect(16, 18, 1, 2, 'planks')                      # the way out
    for x in (3, 5, 8, 10):
        m.set(x, 2, 'rampart')
    face(m, 4, 2, 'fwindow'); face(m, 10, 2, 'musket'); face(m, 18, 2, 'board'); face(m, 21, 2, 'fwindow')
    face(m, 27, 2, 'seachart'); face(m, 30, 2, 'musket')
    for y in (4, 6, 8, 10):
        m.set(3, y, 'bunk'); m.set(11, y, 'bunk')
    for y in (5, 8):
        m.set(17, y, 'table'); m.set(18, y, 'table'); m.set(19, y, 'table'); m.set(20, y, 'table')
        m.set(17, y + 1, 'bench'); m.set(18, y + 1, 'bench'); m.set(19, y + 1, 'bench'); m.set(20, y + 1, 'bench')
    m.set(28, 5, 'fdesk'); m.set(30, 8, 'seachest'); m.set(26, 10, 'crate_f'); m.set(31, 10, 'crate_f')
    m.set(7, 4, 'keg'); m.set(23, 10, 'keg'); m.set(22, 4, 'sacks')
    m.sign(28, 5, 'fb_desk')
    m.warp(16, 19, 'fort_yard', YARD_FROM_BARRACKS[0], YARD_FROM_BARRACKS[1], 'down')
    m.set(16, 19, 'planks')
    vary(m, 6, ('planks', 'planks', 'planks2'), 'planks')
    m.npc(28, 7, 'officer', 'down', 'still', 'fb_qm', 'unless QM_BEATEN')          # 1: the quartermaster
    m.chest(4, 11, 'strong_tonic', 2)
    m.chest(22, 11, 'naval_pistol')
    m.chest(31, 4, 'coral_mail')
    for x in (28,):
        m.trigger(x, 12, 'fb_office', 'unless QM_BEATEN')
    m.write()


def keep():
    m = Map('fort_keep', 'fort', 32, 30, 'rampart', music='SONG_KEEP', encounters='fort_keep', flags='encall',
            title='The Keep')
    m.rect(6, 16, 20, 12, 'flags')                     # the great hall
    m.rect(15, 16, 2, 12, 'rug')
    m.rect(15, 14, 2, 2, 'flags')                      # the door to the war room
    m.rect(10, 4, 12, 10, 'flags')                     # the war room
    m.rect(14, 4, 4, 10, 'rug')
    m.rect(2, 4, 6, 9, 'flags')                        # Corvane's study (west)
    m.rect(8, 7, 2, 2, 'flags')
    m.rect(24, 4, 6, 9, 'flags')                       # the questioning room (east)
    m.rect(22, 7, 2, 2, 'flags')
    for x in (12, 19):
        face(m, x, 3, 'fbanner')
    face(m, 16, 3, 'seachart')
    face(m, 4, 3, 'fwindow'); face(m, 27, 3, 'fwindow')
    for x in (9, 13, 18, 22):
        face(m, x, 15, 'fwindow_lit')
    pic(m, 'maptable', 15, 6)
    m.sign(15, 7, 'fk_map'); m.sign(16, 7, 'fk_map')
    m.set(3, 6, 'fdesk'); m.set(6, 5, 'seachest'); m.set(2, 11, 'crate_f')
    m.sign(3, 6, 'fk_journal')
    m.set(25, 5, 'chains'); m.set(28, 10, 'bucket'); m.set(29, 5, 'brazier_f'); m.set(24, 11, 'straw')
    for (x, y) in ((7, 17), (24, 17), (7, 26), (24, 26), (11, 5), (20, 5)):
        m.set(x, y, 'brazier_f')
    vary(m, 7, FLAGS, 'flags')
    m.set(16, 28, 'flags')
    m.warp(16, 28, 'fort_yard', YARD_FROM_KEEP[0], YARD_FROM_KEEP[1], 'down')
    m.npc(16, 9, 'vash', 'down', 'still', 'fk_vash', 'unless VASH_DEAD')            # 1
    m.npc(27, 7, 'hob', 'left', 'still', 'fk_hob')                                  # 2
    m.chest(7, 11, 'tide_draught')
    m.chest(29, 11, 'keeper_blade')
    for x in (15, 16):
        m.trigger(x, 13, 'fk_warroom', 'unless VASH_DEAD')
    m.write()


def main():
    shoals()
    gate()
    cells()
    yard()
    barracks()
    keep()


if __name__ == '__main__':
    main()
