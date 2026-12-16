#!/usr/bin/env python3
"""Chapter 1 maps: Brindle village, its interiors, the lighthouse and Gull Cave.

Run: python3 tools/maps/ch1.py   (writes assets/maps/*.map; build.py runs it)
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map, pic, door_of, room  # noqa: E402


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'))
from pixel import value_noise  # noqa: E402

DOORS = {}          # interior name -> door cell on the overworld (exit lands one below)


def out(name):
    x, y = DOORS[name]
    return ('brindle', x, y + 1)


def scatter(m, rnd, tiles, n, x, y, w, h, on=('grass',)):
    for _ in range(n):
        xx, yy = rnd.randrange(x, x + w), rnd.randrange(y, y + h)
        if m.get(xx, yy) in on:
            m.set(xx, yy, rnd.choice(tiles))


GRASSES = ('grass', 'grass_b', 'grass_c', 'grass_d')


def grass_field(m, seed):
    """Macro-varied grass: clusters of the four grass textures, sparse tufts."""
    rnd = random.Random(seed)
    nz = value_noise(m.w, m.h, 5, seed=seed, wrap=False)
    for y in range(m.h):
        for x in range(m.w):
            v = nz[y][x]
            t = 'grass' if v < 0.38 else 'grass_b' if v < 0.55 else 'grass_c' if v < 0.72 else 'grass_d'
            if rnd.random() < 0.05:
                t = rnd.choice(('tuft_a', 'tuft_b'))
            m.set(x, y, t)


def mass(m, rnd, x, y, w, h, t='forest', ragged=1):
    """Rectangle of terrain t with a ragged outline."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            edge = min(xx - x, x + w - 1 - xx, yy - y, y + h - 1 - yy)
            if edge >= ragged or rnd.random() < 0.55:
                m.set(xx, yy, t)


def road(m, pts, t='path', width=2):
    m.path(pts, t, width)


def lane(m, pts, t='path', width=2.0, keep=(), on=None):
    """A road that bends: a Catmull-Rom curve through pts (cell centres), stamped as a disc of
    `width` cells at small steps, so it runs at 2:1, 1:2 and between instead of straight legs and
    right angles (early-art r2). Cells named in keep are left alone."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    r = width / 2.0
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = int(max(abs(p2[0] - p1[0]), abs(p2[1] - p1[1])) * 4) + 1
        for k in range(n + 1):
            u = k / n
            u2, u3 = u * u, u * u * u
            x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * u + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * u2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * u3)
            y = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * u + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * u2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * u3)
            for yy in range(int(y - r) - 1, int(y + r) + 2):
                for xx in range(int(x - r) - 1, int(x + r) + 2):
                    if (xx + 0.5 - (x + 0.5)) ** 2 + (yy + 0.5 - (y + 0.5)) ** 2 <= r * r and \
                            0 <= xx < m.w and 0 <= yy < m.h and m.get(xx, yy) not in keep and \
                            (on is None or m.get(xx, yy) in on):
                        m.set(xx, yy, t)


# ---------------------------------------------------------------------------
# Brindle
# ---------------------------------------------------------------------------
def city(m, name):
    """Lay a painted-whole map's cells from build/gfx/<name>_city.json (tools/art/ts_brindle.py)."""
    import json
    grid = json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'build', 'gfx', f'{name}_city.json')))['grid']
    for y, row in enumerate(grid):
        for x, nm in enumerate(row):
            m.set(x, y, nm)


def brindle():
    """Brindle, painted whole (tools/art/ts_brindle.py) and cut in two at the sea wall: `brindle`
    (the village, rows 0-22: every door cell where the cell-kit village had it) and `brindle_bay`
    (the wall's face, the beach, the jetty and the drained seabed; y = village y - BAY_DY). The
    stairs through the wall (row 22) carry you between them."""
    import ts_brindle as TB
    dy = TB.BAY_DY
    m = Map('brindle', 'brindle', 48, TB.WINDOWS['brindle'][1], 'void', music='SONG_VILLAGE', title='Brindle',
            flags='save', encounters='ENC_NONE')
    city(m, 'brindle')
    for k, v in TB.DOORS.items():
        if k != 'net':
            DOORS[k] = v
    for dest in ('tolle_1f', 'chapel', 'inn', 'shop', 'house_a', 'house_b'):
        entry = {'tolle_1f': (7, 11), 'chapel': (7, 12), 'inn': (7, 11)}.get(dest, (6, 10))
        m.warp(*DOORS[dest], dest, *entry, 'up')
    m.warp(*DOORS['lh_base'], 'lh_base', 7, 11, 'up')
    for x in TB.STAIRS:                       # down the sea wall to the beach
        m.warp(x, TB.WALL_ROW, 'brindle_bay', x, TB.WALL_ROW + 1 - dy, 'down')
    m.sign(*TB.DOORS['net'], 'b_net_door')
    ix, iy = DOORS['inn']
    m.sign(ix + 2, iy, 'b_sign_inn')
    sx, sy = DOORS['shop']
    m.sign(sx + 1, sy, 'b_sign_shop')
    m.sign(*TB.MARKER, 'b_marker')
    m.npc(21, 12, 'villager_f', 'left', 'still', 'b_well_woman')
    m.npc(10, 20, 'child', 'right', 'pace_h', 'b_child')
    m.npc(11, 7, 'elder', 'left', 'still', 'b_elder')    # a few steps from the Tolle door, turned to it (ONBOARDING A5)
    m.npc(38, 11, 'villager_m', 'down', 'still', 'b_guard_path', 'unless NOTE')
    m.npc(39, 12, 'villager_m', 'left', 'still', 'b_guard_path', 'if NOTE')   # stands aside once Mira has the note
    m.npc(25, 19, 'villager_f2', 'down', 'wander', 'b_gossip')
    m.chest(44, 8, 'tonic', 2)
    m.write()

    b = Map('brindle_bay', 'brindle_bay', 48, TB.WINDOWS['brindle_bay'][1] - dy, 'void', music='SONG_VILLAGE',
            title='Brindle', flags='save encrare', encounters='brindle')   # fights on the seabed's ENCOUNT cells
    city(b, 'brindle_bay')
    for x in TB.STAIRS:                       # up the sea wall into the village
        b.warp(x, TB.WALL_ROW - dy, 'brindle', x, TB.WALL_ROW - 1, 'up')
    b.sign(25, 23 - dy, 'b_harbour_bell')
    b.npc(18, 27 - dy, 'sailor', 'down', 'still', 'b_fisher')        # on the mud below the jetty
    b.npc(32, 27 - dy, 'villager_m2', 'up', 'wander', 'b_boatman')
    b.npc(21, 30 - dy, 'teo', 'left', 'still', 'b6_teo', 'if S6_TOLD')   # Ch6: the Gristle beside the pier
    b.chest(1, 23 - dy, 'gold', 30)
    # the seabed's wrecks and flotsam answer A (human playtest r2: he tried the keel-up boat, a crate, a barrel)
    for x in (31, 32, 33):
        b.sign(x, 30 - dy, 'b_keel')
    for x in (8, 9, 10):
        for y in (29, 30):
            b.sign(x, y - dy, 'b_hull')
    for x in (38, 39, 40):
        b.sign(x, 26 - dy, 'b_smack')
    for x in (13, 14, 15):
        b.sign(x, 31 - dy, 'b_boat')
    for x in (27, 28):
        b.sign(x, 33 - dy, 'b_boat')
    for (x, y) in ((5, 31), (34, 34), (44, 31), (17, 35)):
        b.sign(x, y - dy, 'b_flotsam')
    for x in range(48):                       # the mud is too soft past the boats
        if x != 20:
            b.trigger(x, 34 - dy, 'b_deep_mud')
    b.write()


def window_light(m):
    """Daylight from each window: the first two plain floor cells below it go 'floor_lit'."""
    for y in range(m.h):
        for x in range(m.w):
            if m.get(x, y) == 'win':
                yy, n = y + 1, 0
                while yy < m.h and n < 2:
                    t = m.get(x, yy)
                    if t == 'floor':
                        m.set(x, yy, 'floor_lit'); n += 1
                    elif n or not str(t).startswith(('wall', 'swall')):
                        if t not in ('floor',) and n == 0 and not str(t).startswith(('wall', 'swall')):
                            break
                    yy += 1


# ---------------------------------------------------------------------------
# Interiors
# ---------------------------------------------------------------------------
def interior(name, w, h, title, music='SONG_HOME', exit_to=None, door_x=None, rw=None, rh=None,
             wall='wall', floor='floor', door=True, round_=False, tileset='interior'):
    """Single room: floor area at (2,4) of size rw x rh; door in the bottom wall. tileset: the
    town's interior set (ts_interior.STYLE: Brindle 'interior', Gallow 'interior_port', Veil
    'interior_veil')."""
    m = Map(name, tileset, w, h, 'void', music=music, title=title)
    rw = rw or w - 4
    rh = rh or h - 5
    room(m, 2, 4, rw, rh, floor=floor, wall=wall, round_=round_)
    dx = door_x if door_x is not None else 2 + rw // 2
    if door:
        m.set(dx, 4 + rh, ('s' if wall.startswith('s') else '') + 'doorway')
        m.set(dx, 3 + rh, 'mat')
    if exit_to:
        dest, ex, ey = exit_to
        m.warp(dx, 4 + rh, dest, ex, ey, 'down')
    return m, dx


def tolle_house():
    # ground floor: hearth, kitchen corner, family table
    m, dx = interior('tolle_1f', 15, 13, "Tolle House", exit_to=out('tolle_1f'), door_x=7)
    pic(m, 'hearth', 3, 2)
    m.set(5, 2, 'herbs'); m.set(6, 3, 'jars'); m.set(7, 2, 'pans')
    m.set(9, 2, 'win'); m.set(11, 2, 'clock')
    m.set(12, 2, 'wstairs3_t'); m.set(12, 3, 'wstairs3_m'); m.set(12, 4, 'wstairs3_b')
    m.rect(4, 6, 5, 3, 'rug')
    m.block(5, 7, [['table_l', 'table_meal', 'table_r']])
    m.set(5, 8, 'chair'); m.set(7, 8, 'chair'); m.set(6, 6, 'stool')
    # a keeper's house: lamp oil, wick rope and a spare lens wheel by the stair, not an inn's stores
    m.set(11, 9, 'barrel'); m.set(12, 9, 'oilcans'); m.set(12, 10, 'rope'); m.set(11, 10, 'wheel')
    m.set(9, 6, 'floor_lit')
    m.warp(12, 4, 'tolle_2f', 12, 6, 'down')
    # onboarding (docs/ONBOARDING.md): few free-standing props, each one answers with something worth
    # knowing; the kitchen things and the clock stay in the wall band as scenery
    m.sign(3, 3, 'h_hearth'); m.sign(4, 3, 'h_hearth')
    for x in (5, 6, 7):
        m.sign(x, 7, 'h_table')
    m.sign(5, 8, 'h_table'); m.sign(7, 8, 'h_table'); m.sign(6, 6, 'h_table')
    for xy in ((11, 9), (12, 9), (12, 10), (11, 10)):
        m.sign(*xy, 'h_stores')
    m.write()
    # upper floor: Mira's corner (left) and Father's (right)
    m = Map('tolle_2f', 'interior', 15, 11, 'void', music='SONG_HOME', title='Tolle House')
    room(m, 2, 4, 11, 5)          # a small room: nothing in it is filler (ONBOARDING P1.2)
    m.set(4, 2, 'pic'); m.set(7, 2, 'win'); m.set(10, 2, 'chart'); m.set(11, 3, 'jars')
    m.set(12, 4, 'wstairs2_t'); m.set(12, 5, 'wstairs2_b')     # the stairwell: two cells, rails
    m.set(3, 4, 'bed_top'); m.set(3, 5, 'bed_bot')
    m.set(4, 4, 'dresser_shells'); m.set(5, 3, 'wardrobe_top'); m.set(5, 4, 'wardrobe_bot')
    m.set(9, 4, 'bedr_top'); m.set(9, 5, 'bedr_bot')
    m.set(10, 4, 'desk'); m.set(11, 4, 'chair')
    m.rect(4, 7, 3, 2, 'rug_c')
    m.warp(12, 5, 'tolle_1f', 12, 5, 'down')
    # onboarding (docs/ONBOARDING.md): seven things to touch, each telling something; the rest is wall band
    m.sign(10, 4, 'h_father_desk')
    m.sign(9, 4, 's6_hob_bed'); m.sign(9, 5, 's6_hob_bed')
    m.sign(4, 4, 'h_dresser')
    m.sign(3, 4, 'h_mira_bed'); m.sign(3, 5, 'h_mira_bed')
    m.sign(5, 4, 'h_wardrobe'); m.sign(11, 4, 'h_chair'); m.sign(7, 3, 'h_window')
    # Father's note (ONBOARDING C3): a bright paper on the desk that stirs in the draught (actor 1, move
    # `face`). Reach the stair head without it and the draught carries it onto the top step, where it
    # blocks the way until it is picked up (h_note_blow; no words)
    m.npc(10, 4, 'note', 'down', 'face', 'h_note', 'unless NOTE')
    m.trigger(11, 5, 'h_note_blow', 'unless NOTE'); m.trigger(12, 6, 'h_note_blow2', 'unless NOTE')
    m.init = 'h_wake'
    m.write()


def small_interiors():
    # inn (Aunt Rhee): a fisher cottage's front room. Hearth in the middle of the back wall with
    # the fireside chairs, guest beds tucked along the west wall, Rhee's little bar in the
    # east corner by the door (the three inns each have their own plan: early-art r2)
    m, dx = interior('inn', 15, 13, 'Brindle Inn', exit_to=out('inn'), door_x=7)
    m.set(3, 2, 'win'); m.set(5, 2, 'wlamp')
    pic(m, 'hearth', 7, 2)
    m.set(9, 2, 'wlamp'); m.set(10, 2, 'pic'); m.set(12, 2, 'win')
    m.rect(6, 4, 4, 2, 'rug_b')
    m.set(6, 5, 'chair'); m.set(9, 5, 'chair'); m.block(7, 5, [['table_l', 'table_r']])
    for by in (4, 7):                                        # two guest beds along the west wall
        m.set(3, by, 'bed_top'); m.set(3, by + 1, 'bed_bot')
    m.set(4, 4, 'trunk')
    m.block(10, 7, [['counter_l', 'counter_taps', 'counter_r']])   # Rhee's bar
    m.set(10, 6, 'keg'); m.set(12, 6, 'jars'); m.set(12, 4, 'barrel'); m.set(12, 5, 'keg')
    m.set(5, 8, 'table_mugs'); m.set(5, 9, 'stool')
    # ONBOARDING: every prop answers, with something worth hearing; the lamp, plant and basket went
    for xy in ((3, 4), (3, 5), (3, 7), (3, 8)):
        m.sign(*xy, 'i_beds')
    for xy in ((7, 5), (8, 5), (5, 8)):
        m.sign(*xy, 'i_tables')
    for xy in ((10, 6), (12, 5), (12, 4)):
        m.sign(*xy, 'i_kegs')
    m.sign(4, 4, 'i_trunk')
    window_light(m)
    m.npc(11, 6, 'rhee', 'down', 'still', 'i_rhee')
    m.npc(4, 9, 'sailor', 'up', 'still', 'i_sailor')
    m.write()
    # Bram's general store: shelves of goods behind the counter
    m, dx = interior('shop', 13, 12, "Bram's Store", exit_to=out('shop'), door_x=6, music='SONG_HOME',
                     floor='floord')
    m.set(3, 3, 'goods'); m.set(4, 3, 'goods'); m.set(5, 3, 'goods')
    m.set(6, 2, 'clock'); m.set(8, 2, 'rods'); m.set(9, 2, 'win'); m.set(10, 2, 'nets')
    m.block(3, 6, [['counter_l', 'counter_goods', 'counter_scale', 'counter_r']])
    m.set(3, 4, 'sacks')
    m.set(9, 4, 'barrel'); m.set(10, 4, 'crate'); m.set(10, 5, 'sacks')
    m.set(10, 8, 'fishbox'); m.set(3, 9, 'oilcans'); m.set(3, 8, 'lobster_pot')
    for xy in ((3, 4), (9, 4), (10, 4), (10, 5), (3, 9)):
        m.sign(*xy, 's_stock')
    m.sign(10, 8, 's_pots'); m.sign(3, 8, 's_pots')
    m.npc(5, 5, 'villager_m', 'down', 'still', 's_bram')
    m.write()
    # chapel: cool stone, stained glass, pews either side of the runner
    m, dx = interior('chapel', 15, 14, 'Chapel of the Tides', exit_to=out('chapel'), door_x=7,
                     wall='swall', floor='stone', music='SONG_HOME')   # flagstones (r2), shaft in shafts.py
    pic(m, 'arch', 4, 1); pic(m, 'arch', 10, 1)
    m.set(7, 2, 'banner'); m.set(3, 2, 'swin'); m.set(11, 3, 'jars')
    pic(m, 'altar', 6, 4)
    m.set(5, 4, 'candles'); m.set(9, 4, 'candles')
    m.rect(7, 5, 1, 7, 'runner')
    for py in (7, 9):
        m.block(3, py, [['pew_l', 'pew', 'pew_r']])
        m.block(9, py, [['pew_l', 'pew', 'pew_r']])
    m.sign(5, 4, 'c_candles'); m.sign(9, 4, 'c_candles')
    for py in (7, 9):
        for px in (3, 4, 5, 9, 10, 11):
            m.sign(px, py, 'c_pews')
    m.npc(8, 5, 'wren', 'down', 'still', 'c_keeper', 'unless JOURNAL')    # gone to the abbey after Ch1 (ch1: "I leave today")
    m.npc(4, 10, 'villager_f', 'up', 'still', 'c_mourner')
    m.sign(7, 4, 'c_altar')
    m.write()
    # the fisher's house: whitewash and blue trim, nets and rods
    m, dx = interior('house_a', 13, 12, 'Fisher House', exit_to=out('house_a'), door_x=6, wall='wallw')
    m.set(3, 2, 'nets'); m.set(5, 2, 'rods'); m.set(9, 2, 'win'); m.set(7, 3, 'jars')
    m.set(3, 4, 'bed_top'); m.set(3, 5, 'bed_bot')
    # the table out in the room on a rug, chairs either side (early-art r4: props lined on the walls)
    m.rect(5, 6, 4, 2, 'rug_b')
    m.block(6, 6, [['table_l', 'table_r']]); m.set(5, 6, 'chair'); m.set(8, 6, 'chair')
    m.set(3, 8, 'lobster_pot'); m.set(3, 9, 'fishbox')
    m.sign(3, 4, 'a_bed'); m.sign(3, 5, 'a_bed'); m.sign(6, 6, 'a_table'); m.sign(7, 6, 'a_table')
    m.sign(3, 8, 'a_pots'); m.sign(3, 9, 'a_pots')
    m.npc(9, 7, 'fishwife', 'left', 'still', 'a_fisher_wife')
    m.chest(4, 4, 'lamp_oil', 1)
    m.write()
    # the weaver's house: loom, wheel, yarn, a tapestry
    m, dx = interior('house_b', 13, 12, 'Weaver House', exit_to=out('house_b'), door_x=6)
    m.set(4, 2, 'tapestry'); m.set(6, 2, 'tapestry'); m.set(9, 2, 'win')
    m.set(9, 4, 'bed_top'); m.set(9, 5, 'bed_bot'); m.set(10, 4, 'bedr_top'); m.set(10, 5, 'bedr_bot')
    pic(m, 'loom', 3, 4)
    m.set(5, 5, 'basket'); m.set(3, 8, 'wheel')
    m.rect(5, 7, 3, 2, 'rug_b')
    m.block(6, 7, [['table_l', 'table_r']])
    m.set(6, 4, 'dresser'); m.set(8, 8, 'stool')   # r5: the room was half empty
    m.sign(5, 5, 'w_yarn'); m.sign(3, 8, 'w_wheel'); m.sign(6, 4, 'w_dresser')
    for xy in ((9, 4), (9, 5), (10, 4), (10, 5)):
        m.sign(*xy, 'w_beds')
    m.sign(6, 7, 'w_table'); m.sign(7, 7, 'w_table')
    m.npc(5, 8, 'villager_f3', 'down', 'wander', 'b_weaver')
    m.npc(8, 9, 'child', 'up', 'still', 'b_weaver_kid')
    m.write()


def lighthouse_maps():
    # base: round storeroom; a crack opens to the cave after the lamp-room scene
    m, dx = interior('lh_base', 15, 13, 'Lighthouse', exit_to=out('lh_base'), door_x=7,
                     wall='swall', floor='stone', music='SONG_LIGHTHOUSE', round_=True)
    m.set(4, 2, 'swin'); m.set(10, 2, 'swin'); m.set(7, 3, 'jars')
    m.set(11, 4, 'stairs_up')
    m.set(3, 5, 'barrel'); m.set(4, 4, 'barrel'); m.set(3, 6, 'crate')
    m.set(9, 4, 'sacks'); m.set(10, 4, 'oilcans')
    # r5: the keeper's corner out in the room (desk, stool) instead of an empty floor. ONBOARDING: every
    # prop here answers (the stores tell the story of the missing oil; the desk, the night before)
    m.set(6, 6, 'desk'); m.set(6, 7, 'stool')
    for xy in ((3, 5), (4, 4), (3, 6), (9, 4), (10, 4)):
        m.sign(*xy, 'l_stores')
    m.sign(6, 6, 'l_desk')
    m.sign(7, 3, 'l_jars')
    m.set(3, 8, 'stairs_down')                # hidden until the floor gives way
    m.warp(11, 4, 'lh_stair', 7, 8, 'up')
    m.warp(3, 8, 'gull_1', 4, 4, 'down')
    m.npc(3, 8, 'crates_lh', 'down', 'still', 'l_crates', 'unless TRAPDOOR')   # toppled (faces up) after the thrum
    m.init = 'l_base_init'
    m.npc(9, 9, 'lantern', 'down', 'still', 'l_shrine')   # keepers' shrine: heal + save before the cave
    m.write()
    # stair room: the keeper's bunk and logbook
    m, dx = interior('lh_stair', 15, 13, 'Lighthouse', exit_to=None, door_x=7,
                     wall='swall', floor='stone', music='SONG_LIGHTHOUSE', door=False, round_=True)
    m.set(7, 9, 'stairs_down')
    m.set(11, 4, 'stairs_up')
    m.set(4, 2, 'swin'); m.set(8, 2, 'chart'); m.set(10, 2, 'swin')
    m.set(3, 4, 'bedr_top'); m.set(3, 5, 'bedr_bot'); m.set(4, 4, 'trunk')
    # the desk sits west of the stair foot: arriving from the lamp room at 11,5 you face open floor and the
    # chest, not a desk and candles that bounce you back up the stairs (human playtest r2)
    m.set(5, 7, 'desk'); m.set(6, 7, 'stool'); m.set(4, 7, 'candles')
    m.sign(3, 4, 'l_bunk'); m.sign(3, 5, 'l_bunk'); m.sign(4, 4, 'l_chest'); m.sign(4, 7, 'l_candles')
    m.warp(7, 9, 'lh_base', 11, 5, 'down')
    m.warp(11, 4, 'lh_lamp', 7, 8, 'up')
    m.chest(11, 8, 'remedy', 1)
    m.sign(5, 7, 'l_logbook')
    m.write()
    # lamp room: glass all round, the great lens on its pedestal, brass rail
    m = Map('lh_lamp', 'interior', 15, 12, 'void', music='SONG_LIGHTHOUSE', title='Lamp Room')
    room(m, 2, 4, 11, 6, floor='stone', wall='swall')
    m.hline(2, 1, 11, 'night_t'); m.hline(2, 2, 11, 'night')
    m.vline(1, 1, 9, 'gside_l'); m.vline(13, 1, 9, 'gside_r')
    pic(m, 'lensx', 6, 4)
    m.vline(5, 4, 3, 'rail_v'); m.vline(9, 4, 3, 'rail_v')
    m.set(5, 7, 'rail_bl'); m.set(6, 7, 'rail_h'); m.set(8, 7, 'rail_h'); m.set(9, 7, 'rail_br')
    m.set(7, 9, 'stairs_down')
    m.set(3, 4, 'oilcans'); m.sign(3, 4, 'l_lampoil')
    m.warp(7, 9, 'lh_stair', 11, 5, 'down')
    m.trigger(7, 7, 'l_lamp_scene', 'unless LAMP_SEEN')
    for x in (6, 7, 8):
        m.sign(x, 6, 'l_lens')
    m.write()


# ---------------------------------------------------------------------------
# Gull Cave
# ---------------------------------------------------------------------------
def carve(m, rnd, pts, width=2, t='floor'):
    """Wobbly corridor through points. Each leg is a line (Bresenham): a
    near-45-degree leg makes slanted faces, a steeper or shallower one makes
    2:1 / 1:2 / 1:3 stairs of rounded face ends, so passages run at varied
    angles instead of only 0 and 45 degrees."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        x, y = x0, y0
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
        err = dx - dy
        while (x, y) != (x1, y1):
            e2 = 2 * err
            mx, my = e2 > -dy, e2 < dx
            wd = width + (1 if mx and my else 0)       # diagonal steps: one wider, no pinch
            for ddy in range(wd):
                for ddx in range(wd):
                    m.set(x + ddx, y + ddy, t)
            if mx:
                err -= dy
                x += sx
            if my:
                err += dx
                y += sy
        for ddy in range(width):
            for ddx in range(width):
                m.set(x1 + ddx, y1 + ddy, t)


def blob(m, rnd, cx, cy, rx, ry, t='floor'):
    if t == 'floor' and rx >= 2 and ry >= 2:
        # chambers: an organic outline (a radius pushed in and out by three
        # random harmonics, so every wall has a bay and a bulge and no two
        # corners mirror each other). At cell resolution the outline breaks
        # into straight runs, single steps (rounded face ends), 2:1 and 1:2
        # stairs and short 45-degree runs (slanted faces): varied angles, never
        # the old octagon whose two 45-degree corners made a roof gable.
        harm = [(k, rnd.uniform(0.06, 0.14), rnd.uniform(0, 2 * math.pi)) for k in (2, 3, 5)]
        for y in range(cy - ry - 2, cy + ry + 3):
            for x in range(cx - rx - 2, cx + rx + 3):
                dx, dy = (x - cx) / (rx + 0.5), (y - cy) / (ry + 0.5)
                a = math.atan2(dy, dx)
                r = min(1.08, 1 + sum(amp * math.sin(k * a + ph) for k, amp, ph in harm))   # bays cut in
                if math.hypot(dx, dy) < r:
                    m.set(x, y, t)
        return
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2
            if d < 1.0 - rnd.random() * 0.08:
                m.set(x, y, t)


def no_face_stubs(m, keep=()):
    """Early-art r5: a wall face only one cell wide (a step in a near-vertical wall) drew as a lone
    chunk with its own shadow, detached from the wall line. Such rock cells open to floor, so the
    wall there is a side rim and the faces left are runs of 2+ cells. Repeats with tidy_rock.
    Also opens a face whose two-cell column has open floor right above it (playtest p02b: a rock
    tongue two cells tall drew as a whole face slab with no rock behind it, 'floating')."""
    def rock(x, y):
        return not (0 <= x < m.w and 0 <= y < m.h) or m.get(x, y) == 'rock'
    def face(x, y):
        return rock(x, y) and not rock(x, y + 1)
    for _ in range(4):
        hit = [(x, y) for y in range(1, m.h - 1) for x in range(1, m.w - 1)
               if (x, y) not in keep and face(x, y) and not face(x - 1, y) and not face(x + 1, y)
               and rock(x, y - 1)]
        hit += [(x, y) for y in range(2, m.h - 1) for x in range(1, m.w - 1)
                if (x, y) not in keep and face(x, y) and rock(x, y - 1) and not rock(x, y - 2)]
        if not hit:
            break
        for (x, y) in hit:
            m.set(x, y, 'floor')
        tidy_rock(m, keep)


def tidy_rock(m, keep=()):
    """Open rock slivers left by carving (art review r3 G5): a rock cell with
    open floor on both sides, or above and below, would draw as a lone fence
    post of wall face. Repeats until stable; cells in `keep` stay rock."""
    def rock(x, y):
        return not (0 <= x < m.w and 0 <= y < m.h) or m.get(x, y) == 'rock'
    changed = True
    while changed:
        changed = False
        for y in range(1, m.h - 1):
            for x in range(1, m.w - 1):
                if m.get(x, y) != 'rock' or (x, y) in keep:
                    continue
                if (not rock(x - 1, y) and not rock(x + 1, y)) or (not rock(x, y - 1) and not rock(x, y + 1)):
                    m.set(x, y, 'floor')
                    changed = True


def floor_blocks(m, seed=0):
    """Lay plain floor as 32-px blocks (ts_cave.floor_block), each 2x2-cell
    block in one of four flips picked by hash: no 16-px wallpaper lattice."""
    for y in range(m.h):
        for x in range(m.w):
            if m.get(x, y) == 'floor':
                bx, by = x // 2, y // 2
                f = ((bx * 73856093) ^ (by * 19349663) ^ seed) % 89 % 4
                m.set(x, y, f'fb{f}{x % 2}{y % 2}')


ZONES = {'damp_a': (3, 2), 'damp_b': (2, 2), 'damp_c': (4, 3), 'dry_a': (5, 3), 'dry_b': (4, 3), 'dry_c': (3, 2)}


def floor_zones(m, seed, n=8, wet_r=4, keep=()):
    """Wet and dry ground on a cave floor (early-art r2): painted damp hollows
    (ts_cave damp_*) on the low ground within wet_r cells of water, painted
    dry shelves (dry_*) away from it. Only on plain open floor, never in the
    row under a wall (its face shadow) or on cells in `keep`."""
    rnd = random.Random(seed)
    def wet(x, y):
        return str(m.get(x, y)).startswith(('pool', 'deep', 'lake', 'water'))
    def near(x, y, w, h):
        return any(wet(x + dx, y + dy) for dx in range(-wet_r, w + wet_r) for dy in range(-wet_r, h + wet_r)
                   if 0 <= x + dx < m.w and 0 <= y + dy < m.h)
    def fits(x, y, w, h):
        return all(m.get(x + dx, y + dy) == 'floor' and (x + dx, y + dy) not in keep
                   for dx in range(-1, w + 1) for dy in range(-1, h + 1))   # a floor margin: walls keep their shapes
    want = n
    for _ in range(n * 120):
        if want <= 0:
            break
        dry = rnd.random() < 0.6
        nm = rnd.choice(('dry_a', 'dry_b', 'dry_c') if dry else ('damp_a', 'damp_b', 'damp_c'))
        w, h = ZONES[nm]
        x, y = rnd.randrange(1, m.w - w), rnd.randrange(2, m.h - h)
        if fits(x, y, w, h) and near(x, y, w, h) != dry:
            pic(m, nm, x, y)
            want -= 1


def cave_dress(m, rnd, props):
    """Floor variety (painted damp hollows, ts_cave damp_*) then props on open floor."""
    want = max(3, m.w * m.h // 220)
    for _ in range(want * 12):
        if want <= 0:
            break
        nm = rnd.choice(('damp_a', 'damp_b', 'damp_c'))
        w, h = ZONES[nm]
        x, y = rnd.randrange(1, m.w - w), rnd.randrange(1, m.h - h)
        if all(m.get(x + dx, y + dy) == 'floor' for dx in range(-1, w + 1) for dy in range(-1, h + 1)):
            pic(m, nm, x, y)
            want -= 1
    for t, n in props:
        scatter(m, rnd, [t], n, 1, 1, m.w - 2, m.h - 2, on=('floor', 'floor2'))


PROP_LINES = {'junk': 'g_junk', 'boulder': 'g_boulder', 'stalagmite': 'g_spire'}


def prop_lines(m):
    """Odd-looking cave props answer A (playtest p02b: a crushed lantern read as a 'flashing triangle', the
    round stones as 'big water droplets', and neither said anything)."""
    for y in range(m.h):
        for x in range(m.w):
            sc = PROP_LINES.get(m.get(x, y))
            if sc:
                m.sign(x, y, sc)


def gull_cave():
    rnd = random.Random(5)
    # 1: entrance from the lighthouse crack, tide pools
    m = Map('gull_1', 'cave_tide', 40, 30, 'rock', music='SONG_CAVE', encounters='gullcave1', flags='encall early encrare',
            title='Gull Cave: Tide Pools')
    blob(m, rnd, 5, 5, 3, 2)
    carve(m, rnd, [(4, 6), (10, 10)], width=3)    # wide enough for the oilcan and props
    carve(m, rnd, [(10, 10), (18, 9), (24, 14), (30, 12), (34, 18), (33, 25)])
    blob(m, rnd, 18, 10, 4, 3)
    blob(m, rnd, 30, 13, 4, 3)
    blob(m, rnd, 33, 24, 4, 3)
    carve(m, rnd, [(18, 11), (14, 18), (8, 22)])       # side passage to a chest
    blob(m, rnd, 8, 22, 3, 2)
    tidy_rock(m)
    no_face_stubs(m, keep={(4, 3)})
    pic(m, 'pools_a', 17, 10)                     # painted tide pools (ts_cave stamps)
    m.hline(15, 9, 8, 'floor')                    # keep the pool's north shore walkable
    pic(m, 'pools_b', 29, 13)
    m.rect(3, 4, 4, 1, 'floor')                   # the ladder's foot stays open
    m.set(4, 3, 'ladder')
    floor_zones(m, 11, 12)
    cave_dress(m, rnd, (('pebbles', 16), ('shells', 10), ('driftwood', 5), ('stalagmite', 4), ('kelp', 6),
                        ('mussels', 6), ('bottle', 2)))
    m.warp(4, 3, 'lh_base', 3, 9, 'down')
    # the way down is a dark hole in the floor, not a floor cell on the map's edge (human playtest p02: never
    # found, 15 min and 60 A presses on the walls beside it). Every Gull Cave exit is a hole (down) or a
    # ladder (up) now
    m.warp(33, 27, 'gull_2', 4, 3, 'down')
    m.set(33, 27, 'hole'); m.set(34, 27, 'floor')
    m.chest(7, 22, 'tonic', 2)
    m.chest(20, 8, 'gold', 40)
    # the first fight down here is always one Cave Bat, met leaving the ladder's chamber (ONBOARDING
    # C10: a safe first try at Fight and Glimmer before the mixed groups)
    for x in range(2, 11):
        m.trigger(x, 6, 'g_first_bat', 'unless G1_BAT')
    # bats roosting by the oil can take flight from Mira's lantern (ONBOARDING C8: light hurts dark
    # things, shown before Glimmer is needed; no words)
    for (bx, by) in ((12, 9), (13, 10), (14, 9)):
        m.npc(bx, by, 'bat', 'down', 'still', 'g_bat_roost', 'unless G1_BATS')
    for y in (9, 10, 11, 12):
        m.trigger(9, y, 'g_bats', 'unless G1_BATS')
    # the second fight is fixed too: one Brine Slime, which gulps a Tonic the first time it's hurt below half
    # (ONBOARDING B3 by example, playtest p02: he never used his Tonics)
    for y in range(6, 14):
        if m.get(15, y) not in ('rock',):
            m.trigger(15, y, 'g_first_slime', 'unless G1_SLIME')
    # floor 1's identity: daylight through cracks in the roof, gulls nesting,
    # a wrecked rowboat, and a sign that Father came this way
    for (x, y) in ((5, 5), (17, 10), (30, 12), (33, 25)):   # the last one lights the hole down (p02)
        if all(m.get(x + dx, y + dy) not in ('rock',) and not str(m.get(x + dx, y + dy)).startswith('pool')
               for dx in (0, 1) for dy in (0, 1)):
            pic(m, 'shaft', x, y)
    for (x, y) in ((22, 12), (9, 21), (28, 14), (36, 24)):
        if m.get(x, y) in ('floor', 'floor2', 'floor3', 'pebbles', 'shells'):
            m.set(x, y, 'nest')
            m.sign(x, y, 'g_nest')               # playtest p02: special-looking things drew A presses
    pic(m, 'wreck', 34, 23)
    for x in (34, 35, 36):
        for y in (23, 24):
            m.sign(x, y, 'g_wreck')
    m.set(11, 10, 'oilcan')
    m.sign(11, 10, 'g_oilcan')
    prop_lines(m)
    floor_blocks(m, 1)
    m.write()
    # 2: the gull roost: a long chamber with a bridge over the pool
    m = Map('gull_2', 'cave', 44, 32, 'rock', music='SONG_CAVE', encounters='gullcave', flags='encall dark dim early encrare',
            title='Gull Cave: Flooded Hall')
    blob(m, rnd, 5, 4, 3, 2)
    carve(m, rnd, [(4, 5), (6, 12), (14, 14)])
    blob(m, rnd, 20, 15, 10, 6)
    carve(m, rnd, [(28, 15), (36, 12), (38, 6)])
    blob(m, rnd, 38, 5, 3, 2)                     # dead end with a chest
    carve(m, rnd, [(26, 19), (30, 26), (22, 28)])
    blob(m, rnd, 22, 27, 4, 2)
    m.set(21, 29, 'floor'); m.set(22, 29, 'floor')
    cut_rock = [(x, y) for x in list(range(26, 29)) + list(range(32, 35)) for y in range(20, 24)]
    tidy_rock(m, keep=cut_rock)
    no_face_stubs(m, keep=set(cut_rock))         # p02b: no floating wall slabs in the dark hall
    pic(m, 'lake', 14, 11)                        # S-shaped lake, bridge across its narrows (row 15)
    floor_zones(m, 12, 12, keep={(x, y) for x in range(25, 36) for y in range(16, 27)})   # the flooded cut
    cave_dress(m, rnd, (('pebbles', 16), ('shells', 14), ('moss', 10), ('crystal', 4), ('driftwood', 4),
                        ('mussels', 8), ('kelp', 6), ('bottle', 2)))
    m.warp(4, 2, 'gull_1', 33, 26, 'up')
    m.set(4, 2, 'ladder'); m.set(5, 2, 'floor')
    m.warp(21, 30, 'gull_3', 20, 3, 'down')
    m.set(21, 30, 'hole'); m.set(22, 30, 'floor')
    m.chest(38, 4, 'smoke_pot', 1)
    m.chest(24, 11, 'remedy', 1)                  # on the lake's north-east shore (was on the water)
    m.set(18, 9, 'stones')                        # lantern shrine (heal + save) in the hub,
    m.npc(18, 9, 'lantern', 'down', 'still', 'g_shrine')   # reachable before and after the sluice
    # the flooded cut: sea water fills the passage south until the sluice on
    # the east ledge is turned (g_sluice); g2_init re-drains it on re-entry
    m.rect(29, 18, 3, 9, 'floor')
    m.rect(26, 20, 3, 4, 'rock'); m.rect(32, 20, 3, 4, 'rock')
    m.rect(29, 21, 3, 2, 'deep')
    # g2_init drains the cut by copying the floor two rows up (29-31, 19-20) over it
    m.reach_open = [(x, y) for x in range(29, 32) for y in (21, 22)]
    m.sign(30, 20, 'g_cut'); m.sign(29, 20, 'g_cut'); m.sign(31, 20, 'g_cut')
    m.set(40, 3, 'sluice')
    m.sign(40, 3, 'g_sluice')
    m.init = 'g2_init'
    prop_lines(m)
    floor_blocks(m, 2)
    m.write()
    # 3: approach to the Hermit King's den
    m = Map('gull_3', 'cave_deep', 40, 30, 'rock', music='SONG_CAVE', encounters='gullcave', flags='encall dark dim early encrare',
            title='Gull Cave: The Depths')
    blob(m, rnd, 20, 3, 3, 2)
    carve(m, rnd, [(20, 4), (12, 10), (10, 18), (18, 22), (28, 20), (30, 12), (24, 8)])
    blob(m, rnd, 11, 14, 4, 4)
    blob(m, rnd, 29, 16, 4, 4)
    carve(m, rnd, [(18, 22), (19, 27)])
    blob(m, rnd, 19, 27, 3, 1)
    tidy_rock(m)
    no_face_stubs(m)
    pic(m, 'pools_c', 8, 12)
    floor_zones(m, 13, 11)
    cave_dress(m, rnd, (('pebbles', 14), ('shells', 20), ('boulder', 5), ('kelp', 8), ('junk', 6),
                        ('bottle', 4), ('mussels', 6)))
    m.warp(20, 1, 'gull_2', 21, 29, 'up')
    m.set(20, 1, 'ladder'); m.set(21, 1, 'floor')
    m.warp(19, 29, 'gull_boss', 10, 3, 'down')
    m.set(19, 29, 'hole'); m.set(20, 29, 'floor')
    m.chest(30, 17, 'shell_charm', 1)
    m.chest(24, 8, 'tonic', 3)
    m.set(22, 4, 'stones'); m.npc(22, 4, 'lantern', 'down', 'still', 'g_shrine')      # top of the depths
    m.set(22, 27, 'stones'); m.npc(22, 27, 'lantern', 'down', 'still', 'g_shrine')    # last light before the den
    prop_lines(m)
    floor_blocks(m, 3)
    m.write()
    # boss den and the way out to the dry seabed
    m = Map('gull_boss', 'cave_deep', 22, 24, 'rock', music='SONG_CAVE', encounters='cave_quiet',
            title="Hermit King's Den", flags='early')
    blob(m, rnd, 10, 4, 3, 2)
    blob(m, rnd, 10, 13, 8, 5)
    m.rect(9, 5, 3, 4, 'floor')                   # a narrow neck into the den: the boss trigger is its 3 cells
    m.rect(1, 6, 8, 2, 'rock'); m.rect(12, 6, 9, 2, 'rock')
    carve(m, rnd, [(10, 17), (10, 21)])
    m.rect(9, 21, 3, 3, 'floor')
    tidy_rock(m)
    no_face_stubs(m, keep={(x, 6 + y) for x in list(range(1, 9)) + list(range(12, 21)) for y in (0, 1)})
    m.set(10, 23, 'mouth')
    pic(m, 'hoard', 9, 9)                         # the heap the Hermit King sleeps in
    cave_dress(m, rnd, (('shells', 24), ('pebbles', 8), ('junk', 8), ('bottle', 5)))
    m.warp(10, 2, 'gull_3', 19, 28, 'up')
    m.set(10, 2, 'ladder')
    m.npc(10, 11, 'journal', 'down', 'still', 'g_journal')           # actor 1: shown after the fight, spilled out
    # in front of the heap (review r20: talked to inside the heap, Mira stood in the nest)
    m.npc(10, 10, 'shell_heap', 'down', 'still', 'g_heap', 'unless HERMIT_DEAD')   # actor 2
    m.init = 'g_den_init'
    for x in range(9, 12):                        # the neck (rows 6-7 are rock either side)
        m.trigger(x, 7, 'g_boss', 'unless HERMIT_DEAD')
    m.trigger(10, 23, 'g_exit')
    floor_blocks(m, 4)
    # Chapter 7: the crack in the den floor that opens on the drained deep (gull_4)
    m.set(17, 13, 'mouth')
    m.trigger(17, 13, 'c7_crack')
    m.write()


def prologue():
    """The headland on the night of the storm: the lighthouse on a grass spur over an
    open, foaming sea, rain and lightning (map flag storm) and the night baked into the
    tileset's palettes (tileset `headland`, ts_village). The lamp is a sprite over the
    tower's lamp room, so it can turn blue and die."""
    rnd = random.Random(5)
    m = Map('prologue', 'headland', 16, 14, 'grass', music='SONG_MYSTERY', title=' ', flags='storm')
    grass_field(m, 5)
    # the spur: grass narrowing south of the tower, a sand rim, the sea round three sides
    for y in range(14):
        for x in range(16):
            half = 99 if y < 7 else 7.0 - (y - 7)   # the spur's sides fall at exactly 45 degrees, so the shore
            d = abs(x + 0.5 - 8.0)                  # uses the sea's diagonal pieces (early-art r3: cell-stepped
            if d > half:                            # violet-rimmed boxes in both lower corners; r4: the tip runs off the
                                                    # screen's foot, no flat end with stepped corners)
                m.set(x, y, 'sea')       # grass to surf: a one-cell shingle ring stacked into dark boxes (r2)
    pic(m, 'lhn', 6, 0)
    m.hline(6, 8, 3, 'pave')
    m.path([(7, 9), (7, 10)], 'path')
    for (x, y) in ((4, 1), (10, 2), (3, 4), (11, 5)):
        if m.get(x, y) in GRASSES:
            pic(m, 'pine', x, y)
    m.set(9, 6, 'stone_marker'); m.set(5, 7, 'rock'); m.set(10, 8, 'rock'); m.set(4, 3, 'bush')
    m.npc(7, 1, 'lampglow', 'down', 'still', 'p_none')         # actor 1: the lamp, burning gold
    m.npc(7, 1, 'lampglow_blue', 'down', 'still', 'p_none')    # actor 2: ...and burning blue
    m.init = 'p_prologue'
    m.write()


def main():
    prologue()
    brindle()
    tolle_house()
    small_interiors()
    lighthouse_maps()
    gull_cave()


if __name__ == '__main__':
    main()
