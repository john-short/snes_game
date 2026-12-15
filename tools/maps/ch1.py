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
def brindle():
    rnd = random.Random(11)
    m = Map('brindle', 'village', 48, 40, 'grass', music='SONG_VILLAGE', title='Brindle',
            flags='save clouds encrare', encounters='brindle')    # fights only on the drained seabed (ENCOUNT tiles)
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
    for y in range(0, 11):                  # a rounded headland, not a box: the cliff swings out and back
        for x in range(34, 48):
            edge = 10.6 - 2.6 * max(0, (37.5 - x) / 3.5) ** 1.6 - 1.4 * max(0, (x - 43.5) / 4.5) ** 1.3
            if y < edge:
                m.set(x, y, 'hill')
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
    ground = isgrass + ('grass_sh', 'path', 'hill')
    lane(m, [(1, 12.5), (6, 11.6), (11, 11.0), (16, 11.2)], on=ground)          # west road into the square
    lane(m, [(25, 11.0), (30, 11.8), (35, 12.4), (40, 12.6), (46, 13.4)], on=ground)   # east, under the cliff
    lane(m, [(37.5, 10.5), (38, 12)], width=1.6, on=ground + ('pave',))         # foot of the steps
    # the square: an octagon around the well, so its corners are clean 45-degree runs (the auto-tiler's
    # diagonal pieces), not cell steps; a worn earth rim one cell wide round it, so the grass meets dirt
    # (its own 45-degree pieces) instead of the cobbles' dirt corners showing as notches
    def octo(x, y, g):
        dx, dy = abs(x + 0.5 - 20.5), abs(y + 0.5 - 11)
        return dx <= 5.5 + g and dy <= 4 + g and dx + dy <= 6.5 + g
    for y in range(5, 17):
        for x in range(12, 29):
            if octo(x, y, 1) and not octo(x, y, 0) and m.get(x, y) in ground:
                m.set(x, y, 'path')
    for y in range(6, 16):
        for x in range(13, 28):
            if octo(x, y, 0) and m.get(x, y) in ground:
                m.set(x, y, 'cobble')
    for dest in ('tolle_1f', 'inn'):
        dx, dy = DOORS[dest]
        m.vline(dx, dy + 1, 11 - dy - 1, 'path')
    lane(m, [(19.5, 14), (18.6, 17), (19.4, 19.5), (20.5, 21.5)], on=ground)   # lane down to the harbour
    lane(m, [(3, 19.8), (9, 19.2), (15, 19.8), (21, 19.4), (28, 18.8), (35, 19.4), (44, 19.6)],
         width=1.4, on=ground)              # the lower lane, house to house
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
    m.rect(0, 25, 48, 15, 'wet')            # bay_ground() lays the 64-px seabed block over it, last
    # the sea has drained to the horizon: puddles out past the boats; rain pools where fish were
    # stranded (painted on the bay block: x and y on its 4-cell phase)
    for nm, (x, y) in (('tpool_b', (0, 36)), ('tpool_a', (8, 36)), ('tpool_b', (16, 36)), ('tpool_a', (28, 36)),
                       ('tpool_b', (32, 36)), ('tpool_a', (40, 36)), ('tpool_a', (44, 32)), ('tpool_b', (4, 28)),
                       ('tpool_a', (12, 28)), ('tpool_b', (24, 28)), ('tpool_a', (36, 32)), ('tpool_b', (40, 28)),
                       ('tpool_a', (16, 32))):
        pic(m, nm, x, y)
    # quay: paving, and its granite wall face down to the seabed; the pier on pilings
    m.hline(13, 22, 15, 'pave')
    m.hline(13, 23, 15, 'pave')
    for x in range(13, 28):
        m.set(x, 24, 'quay_fl' if x == 13 else 'quay_fr' if x == 27 else ('quay_f0', 'quay_f1')[x % 2])
    m.set(20, 24, 'pier')
    m.rect(20, 25, 1, 9, 'pierp')
    m.set(19, 26, 'post'); m.set(21, 26, 'post'); m.set(19, 31, 'post'); m.set(21, 31, 'post')
    m.set(26, 22, 'bell')                    # harbour bell
    m.set(13, 22, 'crate'); m.set(14, 22, 'barrel'); m.set(27, 22, 'barrel')
    m.set(24, 23, 'lobster_pot')
    # net yard by the net-maker's shed
    pic(m, 'netframe', 37, 21); pic(m, 'fishline', 41, 21)
    m.set(40, 22, 'lobster_pot')
    # stranded boats and debris
    pic(m, 'hull', 9, 29); pic(m, 'hull', 30, 29); pic(m, 'hull', 39, 26)
    m.set(14, 31, 'rowboat'); m.set(27, 33, 'rowboat')
    m.set(26, 32, 'anchor')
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
    m.npc(18, 25, 'sailor', 'down', 'still', 'b_fisher')   # on the mud below the quay wall
    m.npc(21, 12, 'villager_f', 'left', 'still', 'b_well_woman')
    m.npc(10, 20, 'child', 'right', 'pace_h', 'b_child')
    m.npc(14, 8, 'elder', 'down', 'still', 'b_elder')
    m.npc(32, 27, 'villager_m2', 'up', 'wander', 'b_boatman')
    m.npc(38, 11, 'villager_m', 'down', 'still', 'b_guard_path', 'unless NOTE')
    m.npc(39, 12, 'villager_m', 'left', 'still', 'b_guard_path', 'if NOTE')   # stands aside once Mira has the note
    m.npc(25, 19, 'villager_f2', 'down', 'wander', 'b_gossip')
    m.npc(21, 30, 'teo', 'left', 'still', 'b6_teo', 'if S6_TOLD')   # Ch6: the Gristle on the beach
    m.chest(44, 8, 'tonic', 2)
    m.chest(1, 23, 'gold', 30)
    # the mud is too soft past the boats
    for x in range(48):
        y = 34
        while m.get(x, y) == 'sea' or str(m.get(x, y)).startswith('pool'):
            y -= 1
        m.trigger(x, y, 'b_deep_mud')
    bay_ground(m)
    m.write()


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


BAY_PROPS = ('barrel_w', 'crate_w', 'kelp', 'mussels', 'fish', 'bottle', 'anchor', 'post', 'rowboat', 'pierp')


def bay_ground(m):
    """Brindle's drained bay: the 64-px seabed block (ts_village.bay64_tex) laid continuously
    as cells 'bay<x%4><y%4>', and every prop on it as a combo over the exact cell under it."""
    for y in range(m.h):
        for x in range(m.w):
            t = m.get(x, y)
            b = f'bay{x % 4}{y % 4}'
            if t == 'wet':
                m.set(x, y, b)
            elif t in BAY_PROPS or (isinstance(t, str) and t.startswith('hull_')):
                m.set(x, y, f'{b}+{t}')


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
    m.set(9, 2, 'win'); m.set(11, 2, 'clock'); m.set(12, 2, 'pegs')
    m.set(9, 3, 'shelf_top'); m.set(9, 4, 'shelf_bot')
    m.set(12, 4, 'wstairs_up')
    m.rect(4, 6, 5, 3, 'rug')
    m.block(5, 7, [['table_l', 'table_meal', 'table_r']])
    m.set(5, 8, 'chair'); m.set(7, 8, 'chair'); m.set(6, 6, 'stool')
    # a keeper's house: lamp oil, wick rope and a spare lens wheel by the stair, not an inn's stores
    m.set(11, 9, 'barrel'); m.set(12, 9, 'oilcans'); m.set(12, 10, 'rope'); m.set(11, 10, 'wheel')
    m.set(3, 10, 'plant'); m.set(12, 6, 'pot'); m.set(3, 5, 'basket')
    m.set(9, 6, 'floor_lit')
    m.warp(12, 4, 'tolle_2f', 12, 5, 'down')
    m.sign(9, 4, 'h_shelf')
    m.sign(3, 3, 'h_hearth'); m.sign(4, 3, 'h_hearth')
    m.write()
    # upper floor: Mira's corner (left) and Father's (right)
    m = Map('tolle_2f', 'interior', 15, 13, 'void', music='SONG_HOME', title='Tolle House')
    room(m, 2, 4, 11, 7)
    m.set(4, 2, 'pic'); m.set(7, 2, 'win'); m.set(10, 2, 'chart'); m.set(11, 3, 'jars')
    m.set(12, 4, 'wstairs_down')
    m.set(3, 4, 'bed_top'); m.set(3, 5, 'bed_bot')
    m.set(4, 4, 'dresser_shells'); m.set(5, 3, 'wardrobe_top'); m.set(5, 4, 'wardrobe_bot')
    m.set(7, 3, 'shelf_top'); m.set(7, 4, 'shelf_bot')
    m.set(9, 4, 'bedr_top'); m.set(9, 5, 'bedr_bot')
    m.set(10, 4, 'desk'); m.set(11, 4, 'chair')
    m.rect(4, 7, 3, 2, 'rug_c'); m.set(3, 9, 'plant')
    m.set(11, 9, 'trunk'); m.set(12, 9, 'crate'); m.set(8, 9, 'lamp')
    m.set(7, 6, 'floor_lit')
    m.warp(12, 4, 'tolle_1f', 12, 5, 'down')
    m.sign(10, 4, 'h_father_desk')
    m.sign(9, 4, 's6_hob_bed'); m.sign(9, 5, 's6_hob_bed')
    m.sign(4, 4, 'h_dresser')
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
    m.set(3, 6, 'lamp'); m.set(4, 4, 'trunk')
    m.block(10, 7, [['counter_l', 'counter_taps', 'counter_r']])   # Rhee's bar
    m.set(10, 6, 'keg'); m.set(12, 6, 'jars'); m.set(12, 4, 'barrel'); m.set(12, 5, 'keg')
    m.set(5, 8, 'table_mugs'); m.set(5, 9, 'stool')
    m.set(12, 9, 'plant'); m.set(3, 9, 'basket')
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
    m.set(10, 8, 'fishbox'); m.set(9, 9, 'rope'); m.set(3, 9, 'oilcans'); m.set(3, 8, 'lobster_pot')
    m.set(10, 9, 'bucket')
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
    m.set(3, 11, 'plant'); m.set(11, 11, 'plant')
    m.npc(8, 5, 'wren', 'down', 'still', 'c_keeper', 'unless JOURNAL')    # gone to the abbey after Ch1 (ch1: "I leave today")
    m.npc(4, 10, 'villager_f', 'up', 'still', 'c_mourner')
    m.sign(7, 4, 'c_altar')
    m.write()
    # the fisher's house: whitewash and blue trim, nets and rods
    m, dx = interior('house_a', 13, 12, 'Fisher House', exit_to=out('house_a'), door_x=6, wall='wallw')
    m.set(3, 2, 'nets'); m.set(5, 2, 'rods'); m.set(9, 2, 'win'); m.set(7, 3, 'jars')
    m.set(3, 4, 'bed_top'); m.set(3, 5, 'bed_bot')
    m.block(7, 5, [['table_l', 'table_r']]); m.set(9, 5, 'chair')
    m.set(10, 4, 'barrel'); m.set(10, 8, 'crate'); m.set(3, 8, 'lobster_pot'); m.set(3, 9, 'fishbox')
    m.set(10, 9, 'rope')
    m.npc(8, 7, 'fishwife', 'left', 'still', 'a_fisher_wife')
    m.chest(4, 4, 'lamp_oil', 1)
    m.write()
    # the weaver's house: loom, wheel, yarn, a tapestry
    m, dx = interior('house_b', 13, 12, 'Weaver House', exit_to=out('house_b'), door_x=6)
    m.set(4, 2, 'tapestry'); m.set(6, 2, 'tapestry'); m.set(9, 2, 'win')
    m.set(9, 4, 'bed_top'); m.set(9, 5, 'bed_bot'); m.set(10, 4, 'bedr_top'); m.set(10, 5, 'bedr_bot')
    pic(m, 'loom', 3, 4)
    m.set(5, 5, 'basket'); m.set(3, 8, 'wheel')
    m.block(5, 8, [['table_l', 'table_r']])
    m.set(10, 8, 'plant'); m.set(10, 9, 'basket')
    m.npc(6, 7, 'villager_f3', 'down', 'wander', 'b_weaver')
    m.npc(8, 9, 'child', 'up', 'still', 'b_weaver_kid')
    m.write()


def lighthouse_maps():
    # base: round storeroom; a crack opens to the cave after the lamp-room scene
    m, dx = interior('lh_base', 15, 13, 'Lighthouse', exit_to=out('lh_base'), door_x=7,
                     wall='swall', floor='stone', music='SONG_LIGHTHOUSE', round_=True)
    m.set(4, 2, 'swin'); m.set(10, 2, 'swin'); m.set(7, 3, 'jars')
    m.set(11, 4, 'stairs_up')
    m.set(3, 5, 'barrel'); m.set(4, 4, 'barrel'); m.set(3, 6, 'crate')
    m.set(9, 4, 'sacks'); m.set(10, 4, 'oilcans'); m.set(11, 9, 'lamp'); m.set(4, 10, 'rope')
    m.set(3, 8, 'stairs_down')                # hidden until the floor gives way
    m.warp(11, 4, 'lh_stair', 7, 8, 'up')
    m.warp(3, 8, 'gull_1', 4, 4, 'down')
    m.npc(3, 8, 'crates', 'down', 'still', 'l_crates', 'unless TRAPDOOR')
    m.npc(9, 9, 'lantern', 'down', 'still', 'l_shrine')   # keepers' shrine: heal + save before the cave
    m.write()
    # stair room: the keeper's bunk and logbook
    m, dx = interior('lh_stair', 15, 13, 'Lighthouse', exit_to=None, door_x=7,
                     wall='swall', floor='stone', music='SONG_LIGHTHOUSE', door=False, round_=True)
    m.set(7, 9, 'stairs_down')
    m.set(11, 4, 'stairs_up')
    m.set(4, 2, 'swin'); m.set(8, 2, 'chart'); m.set(10, 2, 'swin')
    m.set(3, 4, 'bedr_top'); m.set(3, 5, 'bedr_bot'); m.set(4, 4, 'trunk')
    m.set(10, 6, 'desk'); m.set(9, 6, 'stool'); m.set(11, 6, 'candles')
    m.set(4, 9, 'crate'); m.set(3, 9, 'bucket')
    m.warp(7, 9, 'lh_base', 11, 5, 'down')
    m.warp(11, 4, 'lh_lamp', 7, 8, 'up')
    m.chest(11, 8, 'remedy', 1)
    m.sign(10, 6, 'l_logbook')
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
    m.set(3, 4, 'oilcans'); m.set(11, 4, 'bucket')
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
    pic(m, 'pools_a', 17, 10)                     # painted tide pools (ts_cave stamps)
    m.hline(15, 9, 8, 'floor')                    # keep the pool's north shore walkable
    pic(m, 'pools_b', 29, 13)
    m.rect(3, 4, 4, 1, 'floor')                   # the ladder's foot stays open
    m.set(4, 3, 'ladder')
    floor_zones(m, 11, 12)
    cave_dress(m, rnd, (('pebbles', 16), ('shells', 10), ('driftwood', 5), ('stalagmite', 4), ('kelp', 6),
                        ('mussels', 6), ('bottle', 2)))
    m.warp(4, 3, 'lh_base', 3, 9, 'down')
    m.warp(33, 27, 'gull_2', 4, 3, 'down')
    m.warp(34, 27, 'gull_2', 4, 3, 'down')
    m.set(33, 27, 'floor'); m.set(34, 27, 'floor')
    m.chest(7, 22, 'tonic', 2)
    m.chest(20, 8, 'gold', 40)
    # floor 1's identity: daylight through cracks in the roof, gulls nesting,
    # a wrecked rowboat, and a sign that Father came this way
    for (x, y) in ((5, 5), (17, 10), (30, 12), (32, 23)):
        if all(m.get(x + dx, y + dy) not in ('rock',) and not str(m.get(x + dx, y + dy)).startswith('pool')
               for dx in (0, 1) for dy in (0, 1)):
            pic(m, 'shaft', x, y)
    for (x, y) in ((22, 12), (9, 21), (28, 14), (36, 24)):
        if m.get(x, y) in ('floor', 'floor2', 'floor3', 'pebbles', 'shells'):
            m.set(x, y, 'nest')
    pic(m, 'wreck', 34, 23)
    m.set(11, 10, 'oilcan')
    m.sign(11, 10, 'g_oilcan')
    floor_blocks(m, 1)
    m.write()
    # 2: the gull roost: a long chamber with a bridge over the pool
    m = Map('gull_2', 'cave', 44, 32, 'rock', music='SONG_CAVE', encounters='gullcave', flags='encall dark early encrare',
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
    pic(m, 'lake', 14, 11)                        # S-shaped lake, bridge across its narrows (row 15)
    floor_zones(m, 12, 12, keep={(x, y) for x in range(25, 36) for y in range(16, 27)})   # the flooded cut
    cave_dress(m, rnd, (('pebbles', 16), ('shells', 14), ('moss', 10), ('crystal', 4), ('driftwood', 4),
                        ('mussels', 8), ('kelp', 6), ('bottle', 2)))
    m.warp(4, 2, 'gull_1', 33, 26, 'up')
    m.warp(5, 2, 'gull_1', 33, 26, 'up')
    m.set(4, 2, 'floor'); m.set(5, 2, 'floor')
    m.warp(21, 30, 'gull_3', 20, 3, 'down')
    m.warp(22, 30, 'gull_3', 20, 3, 'down')
    m.set(21, 30, 'floor'); m.set(22, 30, 'floor')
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
    floor_blocks(m, 2)
    m.write()
    # 3: approach to the Hermit King's den
    m = Map('gull_3', 'cave_deep', 40, 30, 'rock', music='SONG_CAVE', encounters='gullcave', flags='encall dark early encrare',
            title='Gull Cave: The Depths')
    blob(m, rnd, 20, 3, 3, 2)
    carve(m, rnd, [(20, 4), (12, 10), (10, 18), (18, 22), (28, 20), (30, 12), (24, 8)])
    blob(m, rnd, 11, 14, 4, 4)
    blob(m, rnd, 29, 16, 4, 4)
    carve(m, rnd, [(18, 22), (19, 27)])
    blob(m, rnd, 19, 27, 3, 1)
    tidy_rock(m)
    pic(m, 'pools_c', 8, 12)
    floor_zones(m, 13, 11)
    cave_dress(m, rnd, (('pebbles', 14), ('shells', 20), ('boulder', 5), ('kelp', 8), ('junk', 6),
                        ('bottle', 4), ('mussels', 6)))
    m.warp(20, 1, 'gull_2', 21, 29, 'up')
    m.set(20, 1, 'floor'); m.set(21, 1, 'floor')
    m.warp(21, 1, 'gull_2', 21, 29, 'up')
    m.warp(19, 29, 'gull_boss', 10, 3, 'down')
    m.warp(20, 29, 'gull_boss', 10, 3, 'down')
    m.set(19, 29, 'floor'); m.set(20, 29, 'floor')
    m.chest(30, 17, 'shell_charm', 1)
    m.chest(24, 8, 'tonic', 3)
    m.set(22, 4, 'stones'); m.npc(22, 4, 'lantern', 'down', 'still', 'g_shrine')      # top of the depths
    m.set(22, 27, 'stones'); m.npc(22, 27, 'lantern', 'down', 'still', 'g_shrine')    # last light before the den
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
    m.set(10, 23, 'mouth')
    pic(m, 'hoard', 9, 9)                         # the heap the Hermit King sleeps in
    cave_dress(m, rnd, (('shells', 24), ('pebbles', 8), ('junk', 8), ('bottle', 5)))
    m.warp(10, 2, 'gull_3', 19, 28, 'up')
    m.set(10, 2, 'floor')
    m.npc(10, 10, 'journal', 'down', 'still', 'g_journal')           # actor 1: shown after the fight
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
            if d > half or y >= 12:                 # violet-rimmed boxes in both lower corners)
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
