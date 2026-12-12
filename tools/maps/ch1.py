#!/usr/bin/env python3
"""Chapter 1 maps: Brindle village, its interiors, the lighthouse and Gull Cave.

Run: python3 tools/maps/ch1.py   (writes assets/maps/*.map; build.py runs it)
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map, house, lighthouse, boat, room  # noqa: E402


def forest(m, x, y, w, h):
    """Dense trees: canopy rows alternate with trunk rows (h should be even)."""
    for r in range(h):
        m.hline(x, y + r, w, 'tree_top' if r % 2 == 0 else 'tree_bot')


def scatter(m, rnd, tiles, n, x, y, w, h, on=('grass',)):
    for _ in range(n):
        xx, yy = rnd.randrange(x, x + w), rnd.randrange(y, y + h)
        if m.get(xx, yy) in on:
            m.set(xx, yy, rnd.choice(tiles))


# ---------------------------------------------------------------------------
# Brindle
# ---------------------------------------------------------------------------
def brindle():
    rnd = random.Random(11)
    m = Map('brindle', 'village', 48, 40, 'grass', music='SONG_VILLAGE', title='Brindle',
            flags='save')
    # ground variety
    for y in range(40):
        for x in range(48):
            if rnd.random() < 0.3:
                m.set(x, y, 'grass2')
    # forests
    forest(m, 0, 0, 2, 26)
    forest(m, 2, 0, 31, 2)
    forest(m, 46, 10, 2, 16)
    forest(m, 44, 10, 2, 4)
    forest(m, 31, 0, 2, 10)
    # lighthouse plateau (north-east)
    m.rect(33, 0, 15, 10, 'cliff')
    lx, ly = 40, 1
    lighthouse(m, lx, ly)
    m.path([(40, 8), (37, 8)], 'pave')
    m.set(41, 8, 'pave')
    m.set(37, 9, 'steps')
    m.set(36, 8, 'stone_marker')
    m.set(45, 6, 'bush'); m.set(34, 2, 'bush'); m.set(44, 2, 'rock')
    # houses
    tolle = house(m, 4, 4, 7, 3, windows=(1, 5), chimney=5)          # Mira's home
    chapel = house(m, 13, 3, 6, 3, windows=(1, 4))
    inn = house(m, 22, 4, 8, 4, windows=(1, 6), chimney=2)
    shop = house(m, 29, 12, 6, 2, windows=(4,))
    ha = house(m, 4, 12, 6, 2, windows=(4,), chimney=1)
    hb = house(m, 13, 12, 6, 3, windows=(1, 5))
    m.set(20, 6, 'bell')
    # roads
    m.path([(3, 10), (44, 10)], 'path')
    for (dx, dy) in (tolle, chapel, inn):
        m.path([(dx, dy + 1), (dx, 10)], 'path')
    m.path([(37, 10), (37, 10)], 'path')
    m.path([(3, 17), (40, 17)], 'path')
    m.path([(20, 10), (20, 22)], 'path')
    for (dx, dy) in (shop, ha, hb):
        m.path([(dx, dy + 1), (dx, 17)], 'path')
    # village dressing
    m.set(22, 13, 'well')
    for p in ((19, 11), (28, 11), (19, 18), (33, 9)):
        m.set(*p, 'lamppost')
    m.set(25, 8, 'sign')                     # inn sign
    m.set(33, 16, 'sign')                    # shop sign
    m.set(30, 16, 'barrel'); m.set(34, 15, 'crate'); m.set(35, 15, 'barrel')
    # Tolle garden
    m.frame(2, 11, 1, 1, 'grass')
    for x in range(11, 13):
        m.set(x, 8, 'fence')
    scatter(m, rnd, ['flowers_r', 'flowers_y'], 40, 2, 2, 44, 20, on=('grass', 'grass2'))
    scatter(m, rnd, ['bush'], 6, 2, 18, 40, 4, on=('grass', 'grass2'))
    # beach and the drained harbour
    m.rect(0, 22, 48, 4, 'sand')
    m.rect(0, 26, 48, 14, 'mud')
    m.rect(0, 36, 48, 4, 'sea')
    for x in range(3, 45):
        if rnd.random() < 0.15:
            m.set(x, 36, 'mud')
    # quay and pier
    m.hline(14, 22, 13, 'pave')
    m.path([(20, 23), (20, 33)], 'pier')
    m.set(19, 33, 'pier_post'); m.set(21, 33, 'pier_post')
    m.set(19, 26, 'pier_post'); m.set(21, 26, 'pier_post')
    # stranded boats and debris
    boat(m, 7, 28); boat(m, 31, 29); boat(m, 39, 26)
    m.set(14, 32, 'rowboat'); m.set(27, 34, 'rowboat')
    m.set(24, 30, 'anchor')
    for t, n in (('puddle', 14), ('mud_fish', 6), ('mud_debris', 8), ('mud2', 30), ('mud3', 20)):
        scatter(m, rnd, [t], n, 1, 27, 46, 9, on=('mud',))
    m.set(26, 23, 'bell')                    # harbour bell
    m.set(12, 23, 'crate'); m.set(13, 23, 'barrel'); m.set(28, 23, 'barrel')

    # warps (door cells -> interiors) and entities
    m.warp(*tolle, 'tolle_1f', 7, 11, 'up')
    m.warp(*chapel, 'chapel', 7, 12, 'up')
    m.warp(*inn, 'inn', 7, 11, 'up')
    m.warp(*shop, 'shop', 6, 10, 'up')
    m.warp(*ha, 'house_a', 6, 10, 'up')
    m.warp(*hb, 'house_b', 6, 10, 'up')
    m.warp(lx, ly + 6, 'lh_base', 7, 11, 'up')
    m.warp(lx + 1, ly + 6, 'lh_base', 7, 11, 'up')
    m.sign(25, 8, 'b_sign_inn')
    m.sign(33, 16, 'b_sign_shop')
    m.sign(36, 8, 'b_marker')
    m.sign(26, 23, 'b_harbour_bell')
    m.npc(18, 23, 'sailor', 'down', 'still', 'b_fisher')
    m.npc(23, 13, 'villager_f', 'left', 'still', 'b_well_woman')
    m.npc(10, 18, 'child', 'right', 'pace_h', 'b_child')
    m.npc(14, 8, 'elder', 'down', 'still', 'b_elder')
    m.npc(30, 27, 'villager_m2', 'up', 'wander', 'b_boatman')
    m.npc(37, 10, 'villager_m', 'down', 'still', 'b_guard_path')
    m.npc(26, 18, 'villager_f2', 'down', 'wander', 'b_gossip')
    m.chest(44, 8, 'tonic', 2)
    m.chest(2, 24, 'gold', 30)
    # the mud is too soft past the boats
    for x in range(48):
        m.trigger(x, 35, 'b_deep_mud')
    m.write()


# ---------------------------------------------------------------------------
# Interiors
# ---------------------------------------------------------------------------
def interior(name, w, h, title, music='SONG_HOME', exit_to=None, door_x=None, rw=None, rh=None,
             wall='wall', floor='floor', door=True):
    """Single room: floor area at (2,4) of size rw x rh; door in the bottom wall."""
    m = Map(name, 'interior', w, h, 'void', music=music, title=title)
    rw = rw or w - 4
    rh = rh or h - 5
    room(m, 2, 4, rw, rh, floor=floor, wall=wall)
    dx = door_x if door_x is not None else 2 + rw // 2
    if door:
        m.set(dx, 4 + rh, 'doorway')
        m.set(dx, 3 + rh, 'mat')
    if exit_to:
        dest, ex, ey = exit_to
        m.warp(dx, 4 + rh, dest, ex, ey, 'down')
    return m, dx


def tolle_house():
    # ground floor: kitchen and hearth
    m, dx = interior('tolle_1f', 15, 13, "Tolle House", exit_to=('brindle', 7, 8), door_x=7)
    m.set(3, 2, 'wall_win'); m.set(11, 2, 'wall_win')
    m.set(5, 2, 'wall_shelf'); m.set(8, 2, 'wall_pic')
    m.set(3, 4, 'fire_l'); m.set(4, 4, 'fire_r')
    m.set(9, 4, 'shelf_top'); m.set(9, 5, 'shelf_bot')
    m.set(12, 4, 'stairs_up')
    m.block(5, 6, [['table_l', 'table_meal', 'table_r']])
    m.set(5, 7, 'chair'); m.set(7, 7, 'chair')
    m.set(11, 8, 'barrel'); m.set(12, 8, 'sacks')
    m.set(3, 9, 'plant'); m.set(12, 6, 'pot')
    m.rect(5, 9, 4, 1, 'rug')
    m.warp(12, 4, 'tolle_2f', 12, 5, 'down')
    m.sign(9, 4, 'h_shelf')
    m.sign(3, 4, 'h_hearth')
    m.write()
    # upper floor: Mira's room and Father's room
    m = Map('tolle_2f', 'interior', 15, 13, 'void', music='SONG_HOME', title='Tolle House')
    room(m, 2, 4, 11, 7)
    m.set(7, 2, 'wall_win'); m.set(3, 2, 'wall_pic'); m.set(10, 2, 'wall_shelf')
    m.set(7, 4, 'shelf_top'); m.set(7, 5, 'shelf_bot')   # bookcase between the beds
    m.set(12, 4, 'stairs_down')
    # Mira's bed (left), Father's desk and bed (right)
    m.set(3, 4, 'bed_top'); m.set(3, 5, 'bed_bot')
    m.set(5, 4, 'dresser'); m.set(4, 8, 'plant')
    m.set(9, 4, 'bedr_top'); m.set(9, 5, 'bedr_bot')
    m.set(10, 4, 'table'); m.set(11, 4, 'chair')
    m.set(11, 8, 'crate'); m.rect(4, 7, 3, 2, 'rug')
    m.warp(12, 4, 'tolle_1f', 12, 5, 'down')
    m.sign(10, 4, 'h_father_desk')
    m.sign(5, 4, 'h_dresser')
    m.init = 'h_wake'
    m.write()


def small_interiors():
    # inn (Aunt Rhee)
    m, dx = interior('inn', 15, 13, 'Brindle Inn', exit_to=('brindle', 26, 8), door_x=7)
    m.set(3, 2, 'wall_win'); m.set(11, 2, 'wall_win'); m.set(7, 2, 'wall_pic')
    m.block(3, 5, [['counter_l', 'counter', 'counter_r']])
    m.set(3, 4, 'shelf_top'); m.set(5, 4, 'pot')
    for bx in (9, 11):
        m.set(bx, 4, 'bed_top'); m.set(bx, 5, 'bed_bot')
    m.set(10, 4, 'lamp')
    m.block(9, 8, [['table_l', 'table_r']]); m.set(11, 8, 'stool')
    m.set(3, 9, 'plant'); m.set(12, 9, 'barrel')
    m.npc(4, 4, 'rhee', 'down', 'still', 'i_rhee')
    m.npc(10, 9, 'sailor', 'left', 'still', 'i_sailor')
    m.write()
    # Bram's general store
    m, dx = interior('shop', 13, 12, "Bram's Store", exit_to=('brindle', 31, 16), door_x=6, music='SONG_HOME')
    m.set(3, 2, 'wall_shelf'); m.set(5, 2, 'wall_shelf'); m.set(9, 2, 'wall_win')
    m.block(3, 6, [['counter_l', 'counter_goods', 'counter_goods', 'counter_r']])
    m.set(3, 4, 'shelf_top'); m.set(4, 4, 'shelf_top'); m.set(3, 5, 'shelf_bot'); m.set(4, 5, 'shelf_bot')
    m.set(9, 4, 'barrel'); m.set(10, 4, 'crate'); m.set(10, 5, 'sacks')
    m.set(9, 8, 'pot'); m.set(3, 8, 'plant')
    m.npc(5, 5, 'villager_m', 'down', 'still', 's_bram')
    m.write()
    # chapel
    m, dx = interior('chapel', 15, 14, 'Chapel of the Tides', exit_to=('brindle', 16, 7), door_x=7,
                     wall='swall', floor='stone', music='SONG_HOME')
    m.set(4, 2, 'swall_win'); m.set(10, 2, 'swall_win'); m.set(7, 2, 'swall_pic')
    m.set(7, 4, 'altar')
    m.set(5, 4, 'lamp'); m.set(9, 4, 'lamp')
    for py in (6, 8):
        for px in (3, 4, 5, 9, 10, 11):
            m.set(px, py, 'pew')
    m.rect(7, 5, 1, 6, 'rug')
    m.npc(8, 5, 'tidewife', 'down', 'still', 'c_keeper')
    m.npc(4, 9, 'villager_f', 'up', 'still', 'c_mourner')
    m.sign(7, 4, 'c_altar')
    m.write()
    # two villager houses
    m, dx = interior('house_a', 13, 12, 'Fisher House', exit_to=('brindle', 6, 16), door_x=6)
    m.set(3, 2, 'wall_nets'); m.set(9, 2, 'wall_win')
    m.set(3, 4, 'bed_top'); m.set(3, 5, 'bed_bot')
    m.block(7, 5, [['table_l', 'table_r']]); m.set(9, 5, 'chair')
    m.set(10, 4, 'barrel'); m.set(10, 8, 'crate'); m.set(3, 8, 'pot')
    m.npc(8, 7, 'villager_m2', 'left', 'still', 'a_fisher_wife')
    m.chest(4, 4, 'lamp_oil', 1)
    m.write()
    m, dx = interior('house_b', 13, 12, 'Weaver House', exit_to=('brindle', 16, 16), door_x=6)
    m.set(5, 2, 'wall_pic'); m.set(9, 2, 'wall_win')
    m.set(9, 4, 'bed_top'); m.set(9, 5, 'bed_bot'); m.set(10, 4, 'bed_top'); m.set(10, 5, 'bed_bot')
    m.set(3, 4, 'dresser'); m.set(4, 4, 'shelf_top'); m.set(4, 5, 'shelf_bot')
    m.block(4, 7, [['table_l', 'table_r']])
    m.set(10, 8, 'plant')
    m.npc(6, 7, 'villager_f2', 'down', 'wander', 'b_weaver')
    m.npc(8, 8, 'child', 'up', 'still', 'b_weaver_kid')
    m.write()


def lighthouse_maps():
    # base: storeroom, stair up; a crack opens to the cave after the lamp-room scene
    m, dx = interior('lh_base', 15, 13, 'Lighthouse', exit_to=('brindle', 40, 8), door_x=7,
                     wall='swall', floor='stone', music='SONG_LIGHTHOUSE')
    m.set(4, 2, 'swall_win'); m.set(10, 2, 'swall_shelf')
    m.set(12, 4, 'stairs_up')
    m.set(3, 4, 'barrel'); m.set(4, 4, 'barrel'); m.set(3, 5, 'crate')
    m.set(10, 4, 'sacks'); m.set(11, 8, 'lamp')
    m.set(3, 8, 'stairs_down')                # hidden until the floor gives way
    m.warp(12, 4, 'lh_stair', 7, 8, 'up')
    m.warp(3, 8, 'gull_1', 4, 4, 'down')
    m.npc(3, 8, 'crates', 'down', 'still', 'l_crates', 'unless TRAPDOOR')
    m.write()
    # stair room: spiral landing with the keeper's bunk
    m, dx = interior('lh_stair', 15, 13, 'Lighthouse', exit_to=None, door_x=7,
                     wall='swall', floor='stone', music='SONG_LIGHTHOUSE', door=False)
    m.set(7, 9, 'stairs_down'); m.set(7, 8, 'stone')
    m.set(12, 4, 'stairs_up')
    m.set(4, 2, 'swall_win'); m.set(9, 2, 'swall_pic')
    m.set(3, 4, 'bedr_top'); m.set(3, 5, 'bedr_bot')
    m.block(9, 6, [['table_l', 'table_r']]); m.set(8, 6, 'stool')
    m.set(4, 8, 'shelf_top'); m.set(4, 9, 'shelf_bot')
    m.warp(7, 9, 'lh_base', 12, 5, 'down')
    m.warp(12, 4, 'lh_lamp', 7, 8, 'up')
    m.chest(11, 8, 'remedy', 1)
    m.sign(10, 6, 'l_logbook')
    m.write()
    # lamp room: the great lens
    m = Map('lh_lamp', 'interior', 15, 12, 'void', music='SONG_LIGHTHOUSE', title='Lamp Room')
    room(m, 2, 4, 11, 6, floor='stone', wall='swall')
    for x in range(2, 13):
        m.set(x, 2, 'swall_night')
    m.block(6, 4, [['lensx_tl', 'lensx_tr'], ['lensx_bl', 'lensx_br']])
    m.set(7, 9, 'stairs_down')
    m.hline(3, 7, 2, 'rail_s'); m.hline(10, 7, 2, 'rail_s')
    m.warp(7, 9, 'lh_stair', 12, 5, 'down')
    m.trigger(7, 7, 'l_lamp_scene', 'unless LAMP_SEEN')
    m.sign(6, 5, 'l_lens'); m.sign(7, 5, 'l_lens')
    m.write()


# ---------------------------------------------------------------------------
# Gull Cave
# ---------------------------------------------------------------------------
def carve(m, rnd, pts, width=2, t='floor'):
    """Wobbly corridor through points."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        x, y = x0, y0
        while (x, y) != (x1, y1):
            for dy in range(width):
                for dx in range(width):
                    m.set(x + dx, y + dy, t)
            if x != x1 and (y == y1 or rnd.random() < 0.6):
                x += 1 if x1 > x else -1
            elif y != y1:
                y += 1 if y1 > y else -1
        for dy in range(width):
            for dx in range(width):
                m.set(x1 + dx, y1 + dy, t)


def blob(m, rnd, cx, cy, rx, ry, t='floor'):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2
            if d < 1.0 - rnd.random() * 0.25:
                m.set(x, y, t)


def gull_cave():
    rnd = random.Random(5)
    # 1: entrance from the lighthouse crack, tide pools
    m = Map('gull_1', 'cave', 40, 30, 'rock', music='SONG_CAVE', encounters='gullcave', flags='encall',
            title='Gull Cave')
    blob(m, rnd, 5, 5, 3, 2)
    carve(m, rnd, [(5, 6), (10, 10), (18, 9), (24, 14), (30, 12), (34, 18), (33, 25)])
    blob(m, rnd, 18, 10, 4, 3)
    blob(m, rnd, 30, 13, 4, 3)
    blob(m, rnd, 33, 24, 4, 3)
    carve(m, rnd, [(18, 11), (14, 18), (8, 22)])       # side passage to a chest
    blob(m, rnd, 8, 22, 3, 2)
    blob(m, rnd, 19, 10, 2, 1, 'pool')
    m.hline(15, 9, 8, 'floor')                    # keep the pool's north shore walkable
    blob(m, rnd, 31, 14, 1, 1, 'pool')
    m.set(4, 3, 'ladder')
    for t, n in (('pebbles', 20), ('shells', 10), ('floor2', 40), ('stalagmite', 6), ('kelp', 5)):
        scatter(m, rnd, [t], n, 1, 1, 38, 28, on=('floor',))
    m.warp(4, 3, 'lh_base', 3, 9, 'down')
    m.warp(33, 27, 'gull_2', 4, 3, 'down')
    m.warp(34, 27, 'gull_2', 4, 3, 'down')
    m.set(33, 27, 'floor'); m.set(34, 27, 'floor')
    m.chest(7, 22, 'tonic', 2)
    m.chest(20, 8, 'gold', 40)
    m.write()
    # 2: the gull roost: a long chamber with a bridge over the pool
    m = Map('gull_2', 'cave', 44, 32, 'rock', music='SONG_CAVE', encounters='gullcave', flags='encall',
            title='Gull Cave')
    blob(m, rnd, 5, 4, 3, 2)
    carve(m, rnd, [(4, 5), (6, 12), (14, 14)])
    blob(m, rnd, 20, 15, 9, 6)
    blob(m, rnd, 20, 15, 6, 3, 'pool')
    m.hline(12, 15, 17, 'bridge_h')
    carve(m, rnd, [(28, 15), (36, 12), (38, 6)])
    blob(m, rnd, 38, 5, 3, 2)                     # dead end with a chest
    carve(m, rnd, [(26, 19), (30, 26), (22, 28)])
    blob(m, rnd, 22, 27, 4, 2)
    m.set(21, 29, 'floor'); m.set(22, 29, 'floor')
    for t, n in (('pebbles', 20), ('shells', 14), ('floor2', 40), ('moss', 10), ('crystal', 4)):
        scatter(m, rnd, [t], n, 1, 1, 42, 30, on=('floor',))
    m.warp(4, 2, 'gull_1', 33, 26, 'up')
    m.warp(5, 2, 'gull_1', 33, 26, 'up')
    m.set(4, 2, 'floor'); m.set(5, 2, 'floor')
    m.warp(21, 30, 'gull_3', 20, 3, 'down')
    m.warp(22, 30, 'gull_3', 20, 3, 'down')
    m.set(21, 30, 'floor'); m.set(22, 30, 'floor')
    m.chest(38, 4, 'smoke_pot', 1)
    m.chest(20, 12, 'remedy', 1)
    m.set(23, 26, 'stones')                       # lantern shrine (heal + save)
    m.npc(23, 26, 'lantern', 'down', 'still', 'g_shrine')
    m.write()
    # 3: approach to the Hermit King's den
    m = Map('gull_3', 'cave', 40, 30, 'rock', music='SONG_CAVE', encounters='gullcave', flags='encall',
            title='Gull Cave Depths')
    blob(m, rnd, 20, 3, 3, 2)
    carve(m, rnd, [(20, 4), (12, 10), (10, 18), (18, 22), (28, 20), (30, 12), (24, 8)])
    blob(m, rnd, 11, 14, 4, 4)
    blob(m, rnd, 29, 16, 4, 4)
    blob(m, rnd, 11, 14, 2, 2, 'pool')
    carve(m, rnd, [(18, 22), (19, 27)])
    blob(m, rnd, 19, 27, 3, 1)
    for t, n in (('pebbles', 16), ('shells', 20), ('floor2', 40), ('boulder', 6), ('kelp', 8)):
        scatter(m, rnd, [t], n, 1, 1, 38, 28, on=('floor',))
    m.warp(20, 1, 'gull_2', 21, 29, 'up')
    m.set(20, 1, 'floor'); m.set(21, 1, 'floor')
    m.warp(21, 1, 'gull_2', 21, 29, 'up')
    m.warp(19, 29, 'gull_boss', 10, 3, 'down')
    m.warp(20, 29, 'gull_boss', 10, 3, 'down')
    m.set(19, 29, 'floor'); m.set(20, 29, 'floor')
    m.chest(30, 17, 'shell_charm', 1)
    m.chest(24, 8, 'tonic', 3)
    m.write()
    # boss den and the way out to the dry seabed
    m = Map('gull_boss', 'cave', 22, 24, 'rock', music='SONG_CAVE', encounters='cave_quiet',
            title="Hermit King's Den")
    blob(m, rnd, 10, 4, 3, 2)
    blob(m, rnd, 10, 12, 8, 6)
    carve(m, rnd, [(10, 17), (10, 21)])
    m.rect(9, 21, 3, 3, 'floor')
    m.set(10, 23, 'mouth')
    for t, n in (('shells', 30), ('pebbles', 10), ('floor2', 20)):
        scatter(m, rnd, [t], n, 1, 1, 20, 22, on=('floor',))
    m.warp(10, 2, 'gull_3', 19, 28, 'up')
    m.set(10, 2, 'floor')
    m.npc(10, 10, 'lantern', 'down', 'still', 'g_journal')           # actor 1: shown after the fight
    m.npc(10, 10, 'shell_heap', 'down', 'still', 'g_heap', 'unless HERMIT_DEAD')   # actor 2
    m.init = 'g_den_init'
    for x in range(1, 21):
        if m.get(x, 7) != 'rock':
            m.trigger(x, 7, 'g_boss', 'unless HERMIT_DEAD')
    m.trigger(10, 23, 'g_exit')
    m.write()


def prologue():
    m = Map('prologue', 'interior', 16, 14, 'void', music='SONG_NONE', title=' ')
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
