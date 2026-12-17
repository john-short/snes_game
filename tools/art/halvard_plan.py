"""Cell plans of the Halvard's six decks (Ch2), shared by the painter (ts_halvard.py) and the maps
(tools/maps/ch2.py wreck_maps). A plan names what each 16x16 cell is: 'deck', 'sand', 'bilge',
'gap', 'shaft', 'boom', 'ladder', 'hatch', a prop ('crate', 'cannon', ...), a picture cell
('mast_0_1') or 'hull' (the timbers round the decks). The painter turns the plan into one picture;
faces, rims and edges are worked out from the plan, so moving a room here moves its walls too.
Portholes and breaches sit on the bulkhead face above the given (x, y) deck-edge cell.

Keep warps, chests, NPCs and triggers in ch2.py: they only need the coordinates below.
"""

import random

PICTURES = {'mast': (2, 2), 'cargonet': (2, 2)}


class Plan:
    def __init__(self, name, tileset, w, h):
        self.name, self.tileset, self.w, self.h = name, tileset, w, h
        self.cells = [['hull'] * w for _ in range(h)]
        self.ports = []        # (x, y): a porthole in the face whose bottom row is y (the cell above deck y + 1)
        self.breaches = []     # (x, y): a stove-in plank breach, same convention
        self.booms = []        # (x0, y, x1): a spar lying across cells x0..x1-1 (walkable over gap/bilge)

    def set(self, x, y, v):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.cells[y][x] = v

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.cells[y][x]
        return 'hull'

    def rect(self, x, y, w, h, v):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, v)

    def pic(self, name, x, y):
        w, h = PICTURES[name]
        for cy in range(h):
            for cx in range(w):
                self.set(x + cx, y + cy, f'{name}_{cx}_{cy}')


def wreck_1():
    """The orlop: in through the breach, up to the cargo hold."""
    m = Plan('wreck_1', 'wreck', 24, 28)
    m.rect(7, 20, 7, 7, 'deck')                         # breach room
    m.rect(9, 27, 3, 1, 'deck')                         # the hole in her side (exit)
    m.rect(9, 14, 3, 6, 'deck')                         # passage
    m.rect(3, 4, 18, 10, 'deck')                        # cargo hold
    m.rect(15, 18, 6, 6, 'deck')                        # crew berth
    m.rect(14, 21, 1, 2, 'deck')                        # its doorway
    for (x, y) in ((8, 24), (9, 25), (10, 26), (11, 26), (12, 25), (4, 12), (5, 13), (5, 12), (19, 12),
                   (20, 12), (20, 13)):
        m.set(x, y, 'sand')
    m.breaches.append((8, 19))                          # the breach wall: sand pouring through
    # (the daylight through the breach is a colour-math shaft onto the sand drift: tools/art/shafts.py)
    m.ports += [(16, 3), (6, 3)]
    m.rect(17, 9, 3, 2, 'bilge'); m.set(18, 11, 'bilge')
    for (x, y, t) in ((4, 5, 'crate_anchor'), (5, 5, 'crate_anchor'), (4, 6, 'crates'), (7, 5, 'crate'),
                      (12, 5, 'crate_anchor'), (13, 5, 'crate_tipped'), (13, 6, 'crate_anchor'),
                      (4, 9, 'barrel'), (4, 10, 'barrel_side'), (8, 10, 'sacks'), (14, 10, 'coil'),
                      (16, 6, 'cannon'), (20, 5, 'barrel'), (11, 9, 'chain'), (15, 12, 'crate_tipped'),
                      (7, 21, 'crate_tipped'), (13, 21, 'barrel_side'), (12, 20, 'netheap'),
                      (15, 18, 'hammock'), (17, 18, 'hammock'), (19, 18, 'hammock'), (20, 22, 'lantern'),
                      (16, 23, 'bones')):
        m.set(x, y, t)
    m.pic('cargonet', 9, 4)
    m.set(17, 4, 'ladder')                              # up to the gun deck
    m.set(19, 7, 'hatch')                               # down to the lower deck
    return m


def wreck_2():
    """The lower deck, split by a hole; the capstan swings the boom across (w_capstan copies the
    spar cell at 14,18 onto 13-15,10)."""
    m = Plan('wreck_2', 'wreck_wet', 30, 22)
    m.rect(2, 4, 26, 15, 'deck')
    m.rect(3, 3, 3, 1, 'deck')
    m.rect(13, 4, 3, 15, 'gap')
    m.set(14, 18, 'boom')                               # a fallen spar: the source for the crossing
    m.set(4, 3, 'ladder')
    m.set(10, 9, 'capstan')
    m.set(11, 9, 'cable'); m.set(12, 9, 'cable')         # its cable leads the eye to the gap and the boom
    for (x, y) in ((22, 12), (23, 12), (24, 13), (3, 15), (4, 16), (3, 16)):
        m.set(x, y, 'bilge')
    for (x, y) in ((6, 17), (7, 17), (20, 17), (21, 16)):
        m.set(x, y, 'sand')
    for (x, y, t) in ((3, 6, 'cannon'), (3, 10, 'cannon'), (8, 5, 'crate'), (9, 5, 'crate_anchor'),
                      (11, 14, 'barrel'), (6, 12, 'coil'), (18, 5, 'cannon'), (26, 6, 'crates'),
                      (26, 9, 'barrel_side'), (19, 14, 'sacks'), (25, 17, 'crate_tipped'), (17, 10, 'chain'),
                      (8, 16, 'moult'), (23, 8, 'lantern'), (21, 5, 'bones')):
        m.set(x, y, t)
    m.ports.append((10, 3))
    m.breaches.append((22, 3))
    # no daylight shaft here: the deck is lantern-dark, and a painted beam the dark swallowed read as noise (p04)
    m.set(25, 15, 'hatch')
    m.set(6, 14, 'hatch')
    return m


def wreck_gun():
    """The gun deck, heeled over; everything loose slid to starboard."""
    rnd = random.Random(41)
    m = Plan('wreck_gun', 'wreck_tar', 36, 16)
    m.rect(2, 4, 32, 9, 'deck')
    m.rect(34, 7, 2, 3, 'deck')                         # aft, to the captain's cabin
    for x in range(6, 33, 5):                           # gun ports, and the guns run back from them
        m.ports.append((x, 3))
        m.set(x, 5, 'cannon' if x % 2 else 'shotrack')
    # what slid to the low side lies in heaps where it fetched up (early-art r5: one row along the
    # wall read as an inventory): deep piles at the frames, open deck between, strays left behind
    for (x0, x1, deep) in ((3, 7, 3), (11, 13, 2), (20, 24, 3), (29, 32, 2)):
        for x in range(x0, x1 + 1):
            edge = min(x - x0, x1 - x)                  # piles taper at their ends
            for k in range(min(deep, 1 + edge + rnd.randrange(2))):
                t = ('crates', 'sacks', 'crate', 'barrel_side', 'coil') if k == 0 else \
                    ('crate_tipped', 'barrel_side', 'sacks', 'chain')
                m.set(x, 12 - k, rnd.choice(t))
    for (x, y, t) in ((9, 11, 'barrel_side'), (16, 10, 'crate_tipped'), (26, 11, 'sacks'),
                      (33, 12, 'coil'), (15, 12, 'barrel_side')):
        m.set(x, y, t)
    m.rect(14, 7, 3, 2, 'gap')                          # a gun broke through her deck here
    m.rect(25, 8, 2, 2, 'gap')
    # (daylight from the gun ports at 6, 16 and 31 falls as colour-math shafts: tools/art/shafts.py)
    for (x, y) in ((5, 10), (6, 10), (22, 10), (23, 11)):
        m.set(x, y, 'bilge')
    for (x, y, t) in ((12, 9, 'bones'), (19, 10, 'moult'), (28, 6, 'chain'), (8, 7, 'coil')):
        m.set(x, y, t)
    m.set(3, 4, 'ladder')
    return m


def wreck_cabin():
    """The captain's cabin: the sealed manifest, the capstan bar."""
    m = Plan('wreck_cabin', 'wreck_tar', 18, 14)
    m.rect(2, 4, 14, 8, 'deck')
    m.rect(0, 6, 2, 3, 'deck')
    for x in (5, 9, 13):
        m.ports.append((x, 3))
    m.set(8, 6, 'captable')
    m.set(14, 5, 'seachest')
    m.set(14, 10, 'cot')
    for (x, y, t) in ((4, 10, 'bones'), (11, 10, 'barrel_side'), (12, 11, 'crate_tipped'),
                      (6, 9, 'chain'), (15, 8, 'sand')):
        m.set(x, y, t)
    return m


def wreck_flood():
    """The flooded deck below: planks between the pools, a side hold."""
    m = Plan('wreck_flood', 'wreck_wet', 30, 18)
    m.rect(2, 4, 26, 12, 'deck')
    for (x, y, w, h) in ((7, 4, 5, 6), (14, 8, 6, 8), (8, 12, 4, 4), (22, 4, 4, 5)):
        m.rect(x, y, w, h, 'bilge')
    for x in range(14, 20):                             # a spar laid over the deepest pool
        m.set(x, 11, 'boom')
    m.booms.append((14, 11, 20))
    m.rect(23, 11, 5, 5, 'deck')                        # the side hold
    for (x, y, t) in ((3, 9, 'crate_anchor'), (4, 9, 'crates'), (5, 14, 'barrel'), (13, 5, 'moult'),
                      (21, 13, 'netheap'), (27, 12, 'crate'), (26, 15, 'barrel_side'), (12, 10, 'bones'),
                      (3, 13, 'sacks')):
        m.set(x, y, t)
    m.set(4, 4, 'ladder')
    return m


def wreck_hold():
    """The hold: the mainmast stump, Teo pinned under cargo."""
    m = Plan('wreck_hold', 'wreck_wet', 22, 18)
    m.rect(2, 4, 18, 12, 'deck')
    m.rect(9, 3, 3, 1, 'deck')
    m.set(10, 3, 'ladder')
    m.pic('mast', 9, 9)
    for (x, y) in ((3, 14), (4, 14), (3, 13), (17, 5), (18, 5), (18, 6)):
        m.set(x, y, 'bilge')
    for (x, y, t) in ((6, 8, 'moult'), (13, 12, 'moult'), (5, 12, 'bones'), (15, 7, 'crate_anchor'),
                      (16, 7, 'crate_anchor'), (16, 8, 'crates'), (4, 6, 'barrel_side'), (7, 14, 'chain'),
                      (13, 14, 'crate_tipped'), (14, 14, 'crate_tipped'), (18, 11, 'sacks')):
        m.set(x, y, t)
    return m


PLANS = {'wreck_1': wreck_1, 'wreck_2': wreck_2, 'wreck_gun': wreck_gun, 'wreck_cabin': wreck_cabin,
         'wreck_flood': wreck_flood, 'wreck_hold': wreck_hold}
TILESETS = {'wreck': ['wreck_1'], 'wreck_tar': ['wreck_gun', 'wreck_cabin'],
            'wreck_wet': ['wreck_2', 'wreck_flood', 'wreck_hold']}
