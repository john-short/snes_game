#!/usr/bin/env python3
"""Chapter 1 maps: Brindle village, its interiors, the lighthouse and Gull Cave.

Run: python3 tools/maps/ch1.py   (writes assets/maps/*.map; build.py runs it)
"""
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


# ---------------------------------------------------------------------------
# Brindle
# ---------------------------------------------------------------------------
def brindle():
    rnd = random.Random(11)
    m = Map('brindle', 'village', 48, 40, 'grass', music='SONG_VILLAGE', title='Brindle',
            flags='save')
    grass_field(m, 7)
    isgrass = GRASSES + ('tuft_a', 'tuft_b')

    # ---- woods: the island's wooded spine wraps the village (north and west) ----
    mass(m, rnd, 0, 0, 33, 3, ragged=1)
    mass(m, rnd, 0, 0, 3, 24, ragged=1)
    mass(m, rnd, 3, 0, 6, 4)
    mass(m, rnd, 19, 0, 4, 4)
    mass(m, rnd, 29, 0, 5, 9)
    mass(m, rnd, 45, 13, 3, 10)
    mass(m, rnd, 42, 17, 4, 5)
    m.rect(0, 0, 33, 2, 'forest'); m.rect(0, 0, 2, 22, 'forest')

    # ---- headland: raised plateau with a two-tile cliff, lighthouse on top ----
    m.rect(34, 0, 14, 11, 'hill')
    m.rect(34, 9, 2, 2, 'grass')            # stepped west shoulder
    m.rect(34, 0, 1, 3, 'forest')
    for (x, y) in ((36, 2), (45, 4), (46, 8), (44, 2)):
        m.set(x, y, 'hill_b')
    lx, ly = 40, 0
    pic(m, 'lh', lx, ly)
    DOORS['lh_base'] = door_of(m, 'lh', lx, ly)
    m.hline(38, 8, 5, 'pave')                # walk from the door to the steps
    m.set(38, 9, 'steps2'); m.set(38, 10, 'steps')
    m.set(36, 7, 'stone_marker')
    m.set(46, 3, 'rock'); m.set(35, 5, 'bush'); m.set(47, 6, 'bush')

    # ---- houses: staggered, each its own kit ----
    houses = (
        ('tolle_1f', 'h_tolle', 5, 5),
        ('chapel', 'h_chapel', 13, 3),
        ('inn', 'h_inn', 22, 4),
        ('house_a', 'h_a', 4, 14),
        ('house_b', 'h_b', 11, 15),
        ('shop', 'h_shop', 28, 14),
        (None, 'h_net', 35, 15),
    )
    for dest, nm, x, y in houses:
        w, h = pic(m, nm, x, y)
        d = door_of(m, nm, x, y)
        if dest:
            DOORS[dest] = d
        # shade on the east side (light comes from the north-west)
        for yy in range(y + 1, y + h):
            if m.get(x + w, yy) in isgrass:
                m.set(x + w, yy, 'grass_sh')
        m.set(d[0], d[1] + 1, 'path')
    net_door = door_of(m, 'h_net', 35, 15)

    # ---- roads: a bent main street, the cobbled square, lanes to each door ----
    road(m, [(2, 11), (15, 11)])
    road(m, [(24, 11), (33, 11)])
    road(m, [(33, 11), (33, 12), (44, 12)], width=1)
    m.hline(33, 13, 12, 'path')
    road(m, [(37, 11), (37, 11)])
    m.rect(38, 11, 1, 2, 'path')            # foot of the steps
    m.rect(17, 9, 7, 5, 'cobble')           # square
    m.rect(16, 10, 1, 3, 'cobble'); m.rect(24, 10, 1, 2, 'cobble')
    m.rect(15, 8, 2, 1, 'cobble'); m.set(15, 7, 'cobble')
    for dest in ('tolle_1f', 'inn'):
        dx, dy = DOORS[dest]
        m.vline(dx, dy + 1, 11 - dy - 1, 'path')
    road(m, [(19, 15), (19, 21)])           # lane down to the harbour
    road(m, [(4, 19), (44, 19)], width=1)
    m.hline(9, 20, 12, 'path')
    for dest in ('house_a', 'house_b', 'shop'):
        dx, dy = DOORS[dest]
        m.vline(dx, dy + 1, 19 - dy - 1, 'path')
    m.vline(net_door[0], net_door[1] + 1, 19 - net_door[1] - 1, 'path')
    for x in range(2, 47):                  # trim the lane where the woods are
        if m.get(x, 19) == 'path' and m.get(x, 18) == 'forest':
            m.set(x, 19, 'grass')

    # ---- square dressing ----
    m.set(20, 11, 'well')
    m.set(17, 13, 'bell')
    for (x, y) in ((11, 9), (25, 9), (18, 17), (33, 9), (27, 17)):
        pic(m, 'lamp', x, y)
    # Tolle garden: fence and flowers
    for x in range(4, 12):
        m.set(x, 9, 'fence')
    m.set(7, 9, 'path')
    scatter(m, rnd, ['flowers_r', 'flowers_y', 'flowers_w'], 8, 4, 10, 8, 1, on=isgrass)
    m.set(2, 12, 'tallgrass')
    # trees: oaks in the clearings, pines along the wood edges
    for (x, y) in ((9, 3), (27, 6), (41, 14), (7, 17), (24, 15)):
        pic(m, 'oak', x, y)
    for (x, y) in ((3, 6), (12, 6), (19, 4), (34, 7), (3, 13), (32, 15), (40, 16), (17, 15)):
        pic(m, 'pine', x, y)
    scatter(m, rnd, ['flowers_r', 'flowers_y', 'flowers_w'], 30, 3, 3, 42, 18, on=isgrass)
    scatter(m, rnd, ['bush'], 5, 3, 16, 42, 5, on=isgrass)
    scatter(m, rnd, ['tallgrass'], 14, 3, 3, 42, 18, on=isgrass)
    # shop and inn clutter
    m.set(33, 15, 'barrel'); m.set(33, 16, 'crate'); m.set(27, 15, 'barrel')
    m.set(29, 7, 'barrel')

    # ---- beach and the drained harbour ----
    m.rect(0, 21, 48, 3, 'sand')
    for x in range(48):                     # ragged grass/sand line
        if rnd.random() < 0.4 and m.get(x, 20) in isgrass:
            m.set(x, 20, 'sand')
    m.hline(0, 24, 48, 'tideline')
    m.rect(0, 25, 48, 15, 'wet')
    nz = value_noise(48, 15, 4, seed=3, wrap=False)
    for y in range(25, 40):
        for x in range(48):
            v = nz[y - 25][x]
            if v > 0.68:
                m.set(x, y, 'wet_b')
            elif v < 0.25:
                m.set(x, y, 'wet_c')
    # the sea, far out now
    for x in range(48):
        top = 35 + (1 if (x * 7) % 5 < 2 else 0) + (1 if 12 < x < 30 else 0)
        m.rect(x, top, 1, 40 - top, 'sea')
    # tide pools where fish were stranded
    for (x, y, w, h) in ((4, 31, 3, 2), (5, 30, 2, 1), (11, 27, 2, 2), (12, 26, 2, 1), (25, 27, 3, 2),
                         (27, 28, 2, 2), (35, 32, 2, 2), (43, 29, 3, 3), (42, 31, 2, 2), (16, 33, 3, 1)):
        m.rect(x, y, w, h, 'pool')
    # quay and pier
    m.hline(13, 22, 15, 'pave')
    m.hline(13, 23, 15, 'pave')
    m.rect(20, 24, 1, 10, 'pier')
    m.set(19, 26, 'post'); m.set(21, 26, 'post'); m.set(19, 31, 'post'); m.set(21, 31, 'post')
    m.set(26, 22, 'bell')                    # harbour bell
    m.set(13, 22, 'crate'); m.set(14, 22, 'barrel'); m.set(27, 22, 'barrel')
    m.set(24, 23, 'lobster_pot')
    # net yard by the net-maker's shed
    pic(m, 'netframe', 37, 21); pic(m, 'fishline', 41, 21)
    m.set(40, 22, 'lobster_pot')
    # stranded boats and debris
    pic(m, 'hull', 7, 28); pic(m, 'hull', 30, 29); pic(m, 'hull', 39, 26)
    m.set(14, 31, 'rowboat'); m.set(27, 33, 'rowboat')
    m.set(24, 30, 'anchor')
    wets = ('wet', 'wet_b', 'wet_c')
    for t, n in (('fish', 7), ('kelp', 10), ('mussels', 8), ('bottle', 2), ('barrel_w', 2),
                 ('crate_w', 2)):
        scatter(m, rnd, [t], n, 1, 26, 46, 8, on=wets)

    # ---- warps and entities ----
    for dest in ('tolle_1f', 'chapel', 'inn', 'shop', 'house_a', 'house_b'):
        entry = {'tolle_1f': (7, 11), 'chapel': (7, 12), 'inn': (7, 11)}.get(dest, (6, 10))
        m.warp(*DOORS[dest], dest, *entry, 'up')
    m.warp(*DOORS['lh_base'], 'lh_base', 7, 11, 'up')
    m.sign(*net_door, 'b_net_door')
    ix, iy = DOORS['inn']
    m.sign(ix + 2, iy, 'b_sign_inn')
    sx, sy = DOORS['shop']
    m.sign(sx + 1, sy, 'b_sign_shop')
    m.sign(36, 7, 'b_marker')
    m.sign(26, 22, 'b_harbour_bell')
    m.npc(18, 24, 'sailor', 'down', 'still', 'b_fisher')
    m.npc(21, 12, 'villager_f', 'left', 'still', 'b_well_woman')
    m.npc(10, 20, 'child', 'right', 'pace_h', 'b_child')
    m.npc(14, 8, 'elder', 'down', 'still', 'b_elder')
    m.npc(32, 27, 'villager_m2', 'up', 'wander', 'b_boatman')
    m.npc(38, 11, 'villager_m', 'down', 'still', 'b_guard_path')
    m.npc(25, 19, 'villager_f2', 'down', 'wander', 'b_gossip')
    m.chest(44, 8, 'tonic', 2)
    m.chest(1, 23, 'gold', 30)
    # the mud is too soft past the boats
    for x in range(48):
        y = 34
        while m.get(x, y) == 'sea' or str(m.get(x, y)).startswith('pool'):
            y -= 1
        m.trigger(x, y, 'b_deep_mud')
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
    m, dx = interior('tolle_1f', 15, 13, "Tolle House", exit_to=out('tolle_1f'), door_x=7)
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
    m, dx = interior('inn', 15, 13, 'Brindle Inn', exit_to=out('inn'), door_x=7)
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
    m, dx = interior('shop', 13, 12, "Bram's Store", exit_to=out('shop'), door_x=6, music='SONG_HOME')
    m.set(3, 2, 'wall_shelf'); m.set(5, 2, 'wall_shelf'); m.set(9, 2, 'wall_win')
    m.block(3, 6, [['counter_l', 'counter_goods', 'counter_goods', 'counter_r']])
    m.set(3, 4, 'shelf_top'); m.set(4, 4, 'shelf_top'); m.set(3, 5, 'shelf_bot'); m.set(4, 5, 'shelf_bot')
    m.set(9, 4, 'barrel'); m.set(10, 4, 'crate'); m.set(10, 5, 'sacks')
    m.set(9, 8, 'pot'); m.set(3, 8, 'plant')
    m.npc(5, 5, 'villager_m', 'down', 'still', 's_bram')
    m.write()
    # chapel
    m, dx = interior('chapel', 15, 14, 'Chapel of the Tides', exit_to=out('chapel'), door_x=7,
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
    m, dx = interior('house_a', 13, 12, 'Fisher House', exit_to=out('house_a'), door_x=6)
    m.set(3, 2, 'wall_nets'); m.set(9, 2, 'wall_win')
    m.set(3, 4, 'bed_top'); m.set(3, 5, 'bed_bot')
    m.block(7, 5, [['table_l', 'table_r']]); m.set(9, 5, 'chair')
    m.set(10, 4, 'barrel'); m.set(10, 8, 'crate'); m.set(3, 8, 'pot')
    m.npc(8, 7, 'villager_m2', 'left', 'still', 'a_fisher_wife')
    m.chest(4, 4, 'lamp_oil', 1)
    m.write()
    m, dx = interior('house_b', 13, 12, 'Weaver House', exit_to=out('house_b'), door_x=6)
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
    m, dx = interior('lh_base', 15, 13, 'Lighthouse', exit_to=out('lh_base'), door_x=7,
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
