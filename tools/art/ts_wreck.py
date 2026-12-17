"""Wreck tileset: inside the Halvard, an Admiralty supply hulk on her side.

Key light: none of her own. Daylight comes in through breaches in the hull as
pale shafts; everything else is warm dark timber going to black at the edges.
The deck is drawn with a list: planks lit on the high (left) side, sand and
bilge water collected on the low side.

Ground is deck planking ('deck', variants) with drifts of sand ('sand') and
bilge water ('bilge', solid). Walls are the hull mass ('hull', upper terrain,
the timbers seen from above) with two-cell faces ('hull_face2'/'hull_face'):
planked bulkheads, ribs, a tar line, barnacles where the sea came in. Holes
in the deck ('gap', solid) can be bridged by the cargo boom ('boom').

Palettes
  1 deck     planks, shadow, sand
  2 hull     hull mass and bulkhead faces, ribs, barnacles
  3 bilge    standing water, shimmer (cycled)
  4 cargo    crates, the fouled-anchor stamp, rope, nets, sacks
  5 iron     rust, cannon, dead lanterns, daylight shafts
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
from tileset import Tileset, SOLID, WATER, DOOR  # noqa: E402
import artkit as K  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


PALS = [
    # 1 deck
    H('#120c08', '#2a1c12', '#3e2a1a', '#583c24', '#74522e', '#906a3c', '#ac864e', '#1e140c',
      '#8a7452', '#ae966a', '#ccb688', '#e4d4a8', '#4a3a28', '#2c3a2c', '#46523a'),
    # 2 hull
    H('#0a0606', '#1a100a', '#2a1a10', '#3c2616', '#52361e', '#6c4a2a', '#8a6236', '#a87e48',
      '#16100c', '#cfc8b4', '#9a9282', '#2e3a2a', '#4e5e3a', '#c4b088', '#e8dcb4'),
    # 3 bilge
    H('#060a0a', '#102020', '#163030', '#1e4240', '#2a5852', '#3a7066', '#5a9a88', '#8cc4ae',
      '#c4ecd8', '#2a1c12', '#3e2a1a', '#583c24', '#74522e', '#000000', '#000000'),
    # 4 cargo
    H('#140e0a', '#5a4428', '#7a5e38', '#9c7c4a', '#c0a066', '#1a1410', '#a08858', '#c8b080',
      '#5a5a3e', '#7c7c56', '#d8ccb0', '#a89c80', '#2a3a5a', '#8a2a24', '#c0a040'),
    # 5 iron
    H('#0c0a0c', '#2a2428', '#44383a', '#6a4a3a', '#8e5e3e', '#b47a4a', '#3a4046', '#5a6470',
      '#e8dca0', '#c8b878', '#a49460', '#fff4c8', '#000000', '#000000', '#000000'),
]

D_OUT = P(1, 1)
PLANK = [P(1, 2), P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]   # dark .. light
D_SH = P(1, 8)
SAND = [P(1, 9), P(1, 10), P(1, 11), P(1, 12)]
SILT, ALG = P(1, 13), [P(1, 14), P(1, 15)]

H_OUT = P(2, 1)
HULL = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6), P(2, 7), P(2, 8)]
MASS = P(2, 9)
BARN = [P(2, 10), P(2, 11)]
WEED = [P(2, 12), P(2, 13)]
H_SAND = [P(2, 14), P(2, 15)]

W_OUT = P(3, 1)
WATER_C = [P(3, 2), P(3, 3), P(3, 4), P(3, 5), P(3, 6)]
SHIM = [P(3, 7), P(3, 8), P(3, 9)]
WPLANK = [P(3, 10), P(3, 11), P(3, 12), P(3, 13)]

C_OUT = P(4, 1)
PINE = [P(4, 2), P(4, 3), P(4, 4), P(4, 5)]
STAMP = P(4, 6)
ROPE = [P(4, 7), P(4, 8)]
NET = [P(4, 9), P(4, 10)]
SACK = [P(4, 12), P(4, 11)]
NAVY, RED, BRASS = P(4, 13), P(4, 14), P(4, 15)

I_OUT = P(5, 1)
IRON = [P(5, 2), P(5, 3)]
RUST = [P(5, 4), P(5, 5), P(5, 6)]
GLASS = [P(5, 7), P(5, 8)]
LIGHT = [P(5, 9), P(5, 10), P(5, 11), P(5, 12)]


DECK_KIND = {'wreck': None, 'wreck_tar': 'tar', 'wreck_wet': 'wet'}
_kind = [None]


def deck_tex(seed, wet=0.0):
    """Planks running across. On the flooded decks ('wet' kind) more of every plank is sodden and
    the planks run fore-and-aft (down the screen), so the lantern ring's dim band doesn't read as
    scanlines; the gun deck ('tar') keeps them across, tarred (early-art r2)."""
    if _kind[0] == 'wet':
        wet = min(0.7, wet + 0.18)
    if _kind[0] == 'wet':                    # fore-and-aft: dimmed by the lantern ring, planks
        c = _deck_rows(seed, wet)            # running across read as scanlines (recheck r2)
        out = Canvas(16, 16)
        for y in range(16):
            for x in range(16):
                out.px[y][x] = c.px[x][y]
        return out
    return _deck_rows(seed, wet)


def _deck_rows(seed, wet=0.0):
    c = Canvas(16, 16)
    r = random.Random(seed)
    for row in range(4):
        y0 = row * 4
        tone = r.choice((2, 3, 3, 4))
        seam = r.randrange(16)
        for y in range(y0, y0 + 4):
            for x in range(16):
                lit = 0                      # no per-tile light ramp: it repeated as 16-px bands (recheck r2)
                k = max(0, min(5, tone + lit - (1 if y == y0 + 3 else 0) - (1 if r.random() < wet else 0)))
                c.set(x, y, PLANK[k])
        c.hline(0, y0, 16, PLANK[min(5, tone + 1)] if row else PLANK[tone])
        c.hline(0, y0 + 3, 16, PLANK[0])
        c.set(seam, y0 + 1, PLANK[0]); c.set(seam, y0 + 2, PLANK[0])
        for _ in range(2):                   # nail heads and grain
            c.set(r.randrange(16), y0 + 1 + r.randrange(2), PLANK[1])
    return c


def mass_tex(seed):
    """The hull timbers seen from above, sinking into darkness."""
    c = K.tex(16, 16, [MASS, MASS, HULL[0], HULL[1]], scale=4, seed=seed, contrast=0.7)
    for x in range(0, 16, 8):
        c.vline(x + 3, 0, 16, HULL[1])
        c.vline(x + 4, 0, 16, HULL[2])
    return c


def face_col(le, re_, seed, breach=False, port=False):
    """Two-cell bulkhead (32 px): beam lip, vertical planks crossed by a rib,
    a tar line, barnacles at the foot where the sea stood."""
    r = random.Random(seed)
    c = Canvas(16, 32)
    for x in range(16):
        k = 3 + (1 if x % 4 == 0 else 0) - (1 if x % 4 == 3 else 0)
        for y in range(32):
            v = k - (1 if y > 22 else 0) - (1 if y > 28 else 0) + (1 if y < 8 else 0)
            c.px[y][x] = HULL[max(0, min(6, v))]
    for x in range(16):
        c.set(x, 0, HULL[6]); c.set(x, 1, HULL[5]); c.set(x, 2, HULL[2]); c.set(x, 3, H_OUT)
    rx = 6 + r.randrange(-1, 2)                       # a rib
    c.rect(rx, 4, 4, 26, HULL[4]); c.vline(rx, 4, 26, HULL[5]); c.vline(rx + 3, 4, 26, HULL[1])
    for y in range(4, 30, 7):
        c.set(rx + 1, y, HULL[0]); c.set(rx + 2, y, HULL[6])     # trenails
    for x in range(16):                               # tar line
        c.set(x, 20, HULL[0]); c.set(x, 21, MASS)
    for _ in range(7):
        x, y = r.randrange(0, 15), r.randrange(24, 29)
        c.set(x, y, BARN[0]); c.set(x + 1, y, BARN[1])
    for x in range(16):
        if r.random() < 0.5:
            c.set(x, 22 + r.randrange(2), WEED[r.randrange(2)])
    if port:                                          # a porthole, glass long gone
        c.ellipse(rx - 3 if rx > 7 else rx + 6, 11, 2.6, 2.6, H_OUT)
        c.ellipse(rx - 3 if rx > 7 else rx + 6, 11, 1.6, 1.6, LIGHT_H)
    if breach:                                        # stove-in planks, sand pouring through
        for y in range(6, 32):
            for x in range(16):
                d = ((x - 8) / 6.5) ** 2 + ((y - 20) / 13) ** 2
                if d < 0.6:
                    c.set(x, y, H_SAND[1] if (x + y) % 3 else H_SAND[0])
                elif d < 0.85:
                    c.set(x, y, HULL[0] if (x * 3 + y) % 4 else HULL[6])
    c.hline(0, 30, 16, HULL[0]); c.hline(0, 31, 16, H_OUT)
    for side, on in (('l', le), ('r', re_)):
        if not on:
            continue
        for y in range(32):
            for i in range(2):
                c.px[y][i if side == 'l' else 15 - i] = 0
            c.set(2 if side == 'l' else 13, y, H_OUT)
    return c


LIGHT_H = H_SAND[1]



def hole_floor():
    """What a hole in the deck looks down on: the joists of the lower deck in
    deep shade with black bilge between them, and a few dull ripple streaks.
    Tiles seamlessly; no lone bright pixels (they read as stars)."""
    c = Canvas(16, 16, D_OUT)
    for jx in (2, 10):                                # joists run fore-aft
        c.rect(jx, 0, 3, 16, D_SH)
        c.vline(jx, 0, 16, PLANK[0])
    for (x, y, w) in ((6, 3, 3), (13, 6, 2), (5, 11, 2), (14, 14, 2)):
        c.hline(x, y, w, SILT)                       # bilge ripples
    for y in (5, 13):                                 # cross beam shadows on the joists
        c.hline(2, y, 3, D_OUT); c.hline(10, y + 2 if y == 5 else y - 6, 3, D_OUT)
    return c


def gap_quadrants(deck):
    """Auto-tile pieces for 'gap' (same cases as K.soft_quadrants: the five
    straight cases, the 45-degree ones and two extra edge variants). The rim
    follows the plank rows: each 4-px plank breaks off at its own length, so
    side edges are toothed and top/bottom edges splinter. Inside the rim the
    lip throws a shadow, deepest under the north edge."""
    from tileset import CASES, DIAG_CASES, VAR_CASES, boundary_distance
    floor = hole_floor()
    out = {}
    jobs = [(c, c, 0) for c in CASES + DIAG_CASES]
    jobs += [(f'{c}@{v}', c, v) for v in (1, 2) for c in VAR_CASES]
    for name, case, v in jobs:
        n = K.value_noise(16, 16, 4, 31 + v * 17)
        r = random.Random(12 + v)
        # Offsets only pull the rim inward (the neighbour cell is plain deck,
        # so the hole can't cross the cell edge). Side edges break per plank
        # row (planks run across); top/bottom edges splinter per 1-2 px.
        row_off = [-4.5, -0.5, -3.0, -1.5]
        row_off = row_off[v:] + row_off[:v]
        col_off = [-r.choice((0.0, 0.5, 1.0, 2.0, 2.5)) for _ in range(16)]
        c = Canvas(16, 16)
        for qy in range(2):
            for qx in range(2):
                for y in range(8):
                    for x in range(8):
                        lx = x if qx == 0 else 7 - x
                        ly = y if qy == 0 else 7 - y
                        gx, gy = qx * 8 + x, qy * 8 + y
                        d = boundary_distance(case, lx, ly, 0, 3)
                        ro, co = row_off[gy // 4], col_off[gx]
                        d += {'vedge': ro, 'dv': ro, 'hedge': co, 'dh': co, 'full': 0}.get(case, min(ro, co))
                        d += (n[gy][gx] - 0.5) * 0.6
                        north = qy == 0 and case not in ('full', 'vedge', 'dv')
                        if d < 0:
                            col = deck.px[gy][gx]
                        elif d < 1:
                            col = PLANK[5] if (gy % 4) != 3 else PLANK[2]   # broken plank ends
                        elif d < 2:
                            col = PLANK[1]
                        elif d < (6 if north else 4):
                            col = D_OUT                          # the lip's shadow
                        elif d < (7.5 if north else 5) and K.bayer(gx, gy) > 0.5:
                            col = D_OUT
                        else:
                            col = floor.px[gy][gx]
                        c.px[gy][gx] = col
        out[name] = c
    return out


# per-deck plank colour: the gun deck tarred dark, the flooded decks grey-green with silt
DECK_PALS = {
    'tar': H('#0e0a08', '#1e1610', '#2c2018', '#3c2c20', '#4e3a28', '#624a32', '#7a5c3e', '#16100c',
             '#8a7452', '#ae966a', '#ccb688', '#e4d4a8', '#4a3a28', '#2c3a2c', '#46523a'),
    'wet': H('#0c0e0c', '#1e201a', '#2c2e24', '#3e3e30', '#52503c', '#686448', '#7e7a58', '#161812',
             '#7a7458', '#9a9272', '#b8ae8a', '#d4ccaa', '#3a3a2c', '#2c3e30', '#46583e'),
}


def build_wreck(outdir=None, name='wreck'):
    ts = Tileset(name)
    _kind[0] = DECK_KIND[name]
    for i, pal in enumerate(PALS, 1):
        if i == 1 and _kind[0]:
            pal = DECK_PALS[_kind[0]]
        ts.palette(i, pal)
    ts.cycle(3, 7, 3, 11)        # bilge shimmer
    ts.cycle(5, 9, 3, 13)        # dust turning in the light shafts

    deck = deck_tex(1)
    ts.add('void', Canvas(16, 16, MASS - MASS + D_OUT), attr=SOLID)
    ts.add('deck', deck)
    ts.add('deck2', deck_tex(5))
    ts.add('deck3', deck_tex(9, wet=0.25))
    sh = deck.copy()
    for y in range(7):
        for x in range(16):
            if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                sh.px[y][x] = D_SH if sh.px[y][x] != PLANK[0] else D_OUT
    ts.add('deck_sh', sh)
    sandt = K.tex(16, 16, [SAND[0], SAND[1], SAND[1], SAND[2]], scale=5, seed=3, contrast=0.7)
    for (x, y) in ((3, 4), (10, 9), (6, 13)):
        sandt.set(x, y, SAND[3]); sandt.set(x + 1, y, SAND[0])
    ts.add_terrain('sand', K.soft_quadrants(sandt, deck, depth=3, radius=5, soft=2.0, seed=4))
    silt = deck_tex(13, wet=0.6)
    for y in range(16):
        for x in range(16):
            if (x * 5 + y * 3) % 7 == 0:
                silt.px[y][x] = SILT
    ts.add('deck_silt', silt)

    # hull mass and bulkhead faces
    mass = mass_tex(2)
    ts.add_terrain('hull', K.soft_quadrants(mass, Canvas(16, 16), depth=2, radius=3, soft=0.6, edge=H_OUT,
                                            edge2=HULL[0], seed=6),
                   attr=SOLID, upper=True, pri=False, base='deck')
    for sfx, le, re_ in (('', 0, 0), ('_l', 1, 0), ('_r', 0, 1), ('_lr', 1, 1)):
        fc = face_col(le, re_, 3)
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add('hull_face2' + sfx, top, attr=SOLID)
        ts.add('hull_face' + sfx, deck, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='deck')
    for nm, kw in (('breach', dict(breach=True)), ('porthole', dict(port=True))):
        fc = face_col(0, 0, 11, **kw)
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add(nm + '2', top, attr=SOLID)
        ts.add(nm, deck, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='deck')
    ts.shadows = {'deck': 'deck_sh', 'deck2': 'deck_sh', 'deck3': 'deck_sh', 'deck_silt': 'deck_sh'}
    ts.canon = {'deck2': 'deck', 'deck3': 'deck', 'deck_sh': 'deck', 'deck_silt': 'deck', 'sand': 'deck'}

    # bilge water (palette 3) over a palette-3 copy of the deck
    wdeck = deck.copy().replace({PLANK[0]: WPLANK[0], PLANK[1]: WPLANK[0], PLANK[2]: WPLANK[1],
                                 PLANK[3]: WPLANK[2], PLANK[4]: WPLANK[3], PLANK[5]: WPLANK[3]})
    bil = K.tex(16, 16, [WATER_C[0], WATER_C[1], WATER_C[1], WATER_C[2]], scale=5, seed=7, contrast=0.8)
    for (x, y) in ((3, 3), (11, 7), (6, 12), (13, 13)):
        bil.set(x, y, SHIM[(x + y) % 3]); bil.set(x + 1, y, SHIM[(x + y + 1) % 3])
    ts.add_terrain('bilge', K.soft_quadrants(bil, wdeck, depth=3, radius=4, soft=1.0, edge=WATER_C[3],
                                             edge2=WATER_C[4], seed=9), attr=SOLID | WATER)

    # holes in the deck: ragged, splintered plank ends over a drop into the
    # dark lower deck (joists and black bilge, never a dotted 'starfield')
    ts.add_terrain('gap', gap_quadrants(deck), attr=SOLID)
    # the cargo boom laid across a gap (walkable), and lashed to it with net
    boom = Canvas(16, 16)
    boom.rect(0, 4, 16, 8, PINE_B[2]); boom.hline(0, 4, 16, PINE_B[3]); boom.hline(0, 11, 16, PINE_B[0])
    boom.hline(0, 3, 16, D_OUT); boom.hline(0, 12, 16, D_OUT)
    for x in (3, 12):
        boom.vline(x, 4, 8, PLANK[0]); boom.vline(x + 1, 4, 8, PLANK[5])
    ts.add('boom', Canvas(16, 16, D_OUT), upper=boom, attr=0, upper_pri=False)
    ts.add('boom_v', Canvas(16, 16, D_OUT), upper=rot90(boom), attr=0, upper_pri=False)

    # ladders and hatches
    lad = Canvas(16, 16)
    lad.vline(4, 0, 16, PLANK[1]); lad.vline(11, 0, 16, PLANK[1]); lad.vline(5, 0, 16, PLANK[5])
    lad.vline(12, 0, 16, PLANK[5])
    for y in range(1, 16, 4):
        lad.hline(5, y, 6, PLANK[4])
    ts.add('ladder', deck, upper=lad, attr=DOOR, upper_pri=False, base='deck')
    hatch = deck.copy()
    hatch.rect(2, 3, 12, 10, D_OUT); hatch.rect(3, 4, 10, 8, MASS - MASS + PLANK[0])
    hatch.hline(2, 3, 12, PLANK[5])
    for y in range(5, 12, 3):
        hatch.hline(5, y, 6, PLANK[3])
    hatch.vline(4, 4, 8, PLANK[2]); hatch.vline(11, 4, 8, PLANK[2])
    ts.add('hatch', hatch, attr=DOOR)

    # a daylight shaft lying across the deck (walkable overlay, dithered)
    shaft = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            u = (x + y * 0.5) % 16
            if 3 < u < 12 and K.bayer(x, y) < 0.55 - abs(u - 7.5) / 10:
                shaft.set(x, y, LIGHT[(x + y) % 3])
    ts.add('shaft', deck, upper=shaft, attr=0, upper_pri=True, base='deck')

    # ---- props ----
    def prop(nm, draw, attr=SOLID, out=C_OUT, shadow=True):
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(out)
        if shadow:
            K.drop_shadow(cv, None, out)
        ts.add(nm, deck, upper=cv, attr=attr, upper_pri=False, base='deck')

    def crate(cv, stamp=False, tipped=False):
        if tipped:
            for y in range(5, 14):
                for x in range(1, 15):
                    if abs((x - 8) + (y - 9) * 0.6) < 6 and abs((y - 9) - (x - 8) * 0.35) < 4:
                        cv.set(x, y, PINE[1])
            cv.line(3, 11, 12, 6, PINE[3]); cv.line(4, 12, 13, 7, PINE[0])
            return
        cv.rect(2, 3, 12, 12, PINE[1]); cv.rect(2, 3, 12, 3, PINE[3]); cv.vline(2, 3, 12, PINE[2])
        cv.vline(13, 3, 12, PINE[0]); cv.line(3, 6, 12, 14, PINE[0])
        if stamp:                                 # the fouled anchor, stencilled in black
            cv.vline(8, 7, 6, STAMP); cv.hline(6, 8, 5, STAMP)
            cv.set(5, 11, STAMP); cv.set(11, 11, STAMP); cv.hline(6, 12, 5, STAMP)
            cv.set(9, 7, ROPE[1]); cv.set(10, 9, ROPE[1]); cv.set(9, 10, ROPE[1])   # the rope round it
    prop('crate', crate)

    # the captain's cabin: his table and chart, a sea chest, his cot; all slid hard to starboard
    def captable(cv):
        cv.rect(1, 4, 14, 8, PINE[2]); cv.hline(1, 4, 14, PINE[3]); cv.hline(1, 11, 14, PINE[0])
        cv.rect(3, 5, 9, 5, SACK[1]); cv.hline(3, 9, 9, SACK[0])           # the chart
        for (x, y) in ((5, 6), (8, 7), (10, 6)):
            cv.set(x, y, NAVY)
        cv.set(12, 6, RED); cv.set(13, 6, BRASS)                         # wax seal, dividers
        cv.rect(2, 12, 2, 3, PINE[0]); cv.rect(12, 12, 2, 3, PINE[0])
    prop('captable', captable)

    def seachest(cv):
        cv.rect(2, 6, 12, 8, NAVY); cv.rect(2, 6, 12, 3, PINE[3]); cv.hline(2, 9, 12, PINE[0])
        cv.vline(4, 6, 8, BRASS); cv.vline(11, 6, 8, BRASS); cv.rect(7, 9, 2, 2, BRASS)
    prop('seachest', seachest)

    def cot(cv):
        cv.rect(1, 3, 14, 11, PINE[1]); cv.rect(2, 4, 12, 9, SACK[1]); cv.rect(2, 4, 4, 9, SACK[0])
        cv.rect(3, 5, 3, 3, NET[1])
    prop('cot', cot)

    def rack(cv):                                            # a gun-deck shot rack, half empty
        cv.rect(1, 9, 14, 4, PINE[1]); cv.hline(1, 9, 14, PINE[3])
        for x in (3, 7, 11):
            cv.rect(x, 6, 3, 3, PINE[0]); cv.set(x, 6, STAMP)
    prop('shotrack', rack)
    prop('crate_anchor', lambda cv: crate(cv, stamp=True))
    prop('crate_tipped', lambda cv: crate(cv, tipped=True))

    def crates(cv):
        cv.rect(1, 7, 9, 8, PINE[1]); cv.rect(1, 7, 9, 2, PINE[3]); cv.line(2, 9, 8, 14, PINE[0])
        cv.rect(6, 2, 9, 8, PINE[2]); cv.rect(6, 2, 9, 2, PINE[3]); cv.line(7, 4, 13, 9, PINE[0])
        cv.vline(10, 4, 3, STAMP); cv.hline(9, 5, 3, STAMP)
    prop('crates', crates)

    def barrel(cv):
        cv.ellipse(8, 9, 5, 5.5, PINE[1]); cv.vline(5, 5, 9, PINE[2]); cv.vline(10, 5, 9, PINE[0])
        cv.hline(4, 6, 9, C_OUT); cv.hline(4, 12, 9, C_OUT); cv.ellipse(8, 4.5, 4, 1.4, PINE[3])
    prop('barrel', barrel)

    def barrel_side(cv):
        cv.ellipse(8, 9, 6.5, 4, PINE[1]); cv.ellipse(13, 9, 2, 3.5, PINE[3]); cv.ellipse(13, 9, 1, 2, PINE[0])
        cv.vline(5, 6, 7, C_OUT); cv.vline(10, 6, 7, C_OUT)
    prop('barrel_side', barrel_side)

    def sacks(cv):
        for (x, y) in ((5, 10), (11, 10), (8, 6)):
            cv.ellipse(x, y, 3.5, 3, SACK[0]); cv.set(x - 1, y - 2, SACK[1]); cv.set(x, y - 3, ROPE[0])
    prop('sacks', sacks)

    def netheap(cv):
        for y in range(6, 15):
            for x in range(1, 15):
                if (x + y) % 2 == 0 and abs(x - 8) < 7 - (14 - y) * 0.4:
                    cv.set(x, y, NET[1] if (x * 3 + y) % 5 else NET[0])
        cv.set(4, 9, ROPE[1]); cv.set(10, 8, ROPE[1])
    prop('netheap', netheap, attr=0, shadow=False)

    def coil(cv):
        for rr in (5.5, 4, 2.5):
            cv.ellipse(8, 9, rr, rr * 0.7, ROPE[1] if rr != 4 else ROPE[0], fill=False)
    prop('coil', coil, attr=0)

    def capstan(cv):                              # turns the cargo boom
        cv.ellipse(8, 10, 5, 3.5, PINE[0]); cv.rect(4, 4, 8, 7, PINE[1]); cv.ellipse(8, 4, 4, 1.8, PINE[3])
        for k in range(4):
            a = k * 1.57 + 0.4
            cv.line(8, 4, int(8 + 7 * math.cos(a)), int(4 + 3 * math.sin(a)), PINE[2])
        cv.hline(4, 8, 8, BRASS)
    prop('capstan', capstan)

    def cable(cv):                                # the capstan's cable, taut across the deck to the boom
        for x in range(16):                       # (playtest p04: the capstan didn't look worth a look)
            y = 9 + (1 if 4 <= x <= 11 else 0)
            cv.set(x, y, ROPE[1]); cv.set(x, y + 1, ROPE[0])
            if x % 4 == 1:
                cv.set(x, y, ROPE[0])             # the lay of the strands
    prop('cable', cable, attr=0, shadow=False)

    def cannon(cv):
        cv.rect(2, 6, 11, 5, IRON[1]); cv.hline(2, 6, 11, IRON[0] + 0); cv.ellipse(13, 8, 2, 2.5, I_OUT)
        cv.ellipse(4, 11, 2.5, 2.5, RUST[0]); cv.ellipse(10, 11, 2.5, 2.5, RUST[0])
        for x in range(3, 12, 3):
            cv.set(x, 7, RUST[2])
    prop('cannon', cannon, out=I_OUT)

    def lantern(cv):                              # a ship's lantern on the deck, cold
        cv.rect(5, 4, 6, 9, I_OUT); cv.rect(6, 5, 4, 7, GLASS[0]); cv.vline(7, 6, 4, GLASS[1])
        cv.hline(4, 3, 8, RUST[1]); cv.hline(4, 13, 8, RUST[1]); cv.set(7, 2, RUST[2]); cv.set(8, 2, RUST[2])
    prop('lantern', lantern, out=I_OUT)

    def chain(cv):
        for k in range(7):
            x = 2 + k * 2
            cv.ellipse(x, 8 + (k % 2), 1.5, 1, RUST[1] if k % 2 else RUST[0], fill=False)
    prop('chain', chain, attr=0, out=I_OUT, shadow=False)

    def hammock(cv):                              # slung between two ribs, sagging, torn
        for x in range(1, 15):
            y = 6 + int(3 * math.sin((x - 1) / 13 * math.pi))
            cv.vline(x, y, 3, SACK[0] if x % 3 else SACK[1])
        cv.line(0, 5, 2, 6, ROPE[1]); cv.line(15, 5, 13, 6, ROPE[1])
    prop('hammock', hammock, attr=0)

    def bones(cv):                                # something the Bilge Queen left
        cv.line(3, 10, 12, 8, BONE_C); cv.ellipse(12, 7, 2, 1.6, BONE_C); cv.set(12, 7, C_OUT)
        for x in range(5, 11, 2):
            cv.line(x, 9, x - 1, 6, BONE_C)
    prop('bones', bones, attr=0, shadow=False)

    def shells(cv):                               # the isopod's moults
        for (x, y) in ((4, 6), (10, 10), (12, 4)):
            for k in range(4):
                cv.hline(x - 2 + k % 2, y + k - 1, 4, SACK[1] if k % 2 else NET[0])
    prop('moult', shells, attr=0, shadow=False)

    # ---- pictures ----
    # the mainmast stump, where the Bilge Queen coils (2x2)
    ms = Canvas(32, 32)
    K.lit_ellipse(ms, 16, 20, 11, 8, [PINE[0], PINE[1], PINE[2], PINE[3]])
    for rr in (3, 5.5, 8):
        ms.ellipse(16, 18, rr, rr * 0.7, PINE[0], fill=False)       # growth rings
    ms.ellipse(16, 18, 1.5, 1, PINE[3])
    for k in range(6):                            # splinters at the break
        a = k * 1.05
        ms.line(16 + int(9 * math.cos(a)), 18 + int(6 * math.sin(a)), 16 + int(12 * math.cos(a)),
                18 + int(8 * math.sin(a)) - 3, PINE[3])
    ms.hline(4, 27, 24, ROPE[1]); ms.hline(5, 28, 22, ROPE[0])
    ms.outline(C_OUT)
    K.drop_shadow(ms, None, C_OUT)
    ts.add_picture('mast', ms, attrs=['##', '##'], base='deck')
    # cargo net hung from the deck above (climbable look, walk-through at the top) 2x2
    cn = Canvas(32, 32)
    for y in range(32):
        for x in range(32):
            if (x + y) % 5 == 0 or (x - y) % 5 == 0:
                if y > 2 and abs(x - 16) < 15 - y * 0.15:
                    cn.set(x, y, NET[1] if y < 20 else NET[0])
    cn.hline(0, 1, 32, ROPE[1]); cn.hline(0, 2, 32, ROPE[0])
    cn.outline(C_OUT)
    ts.add_picture('cargonet', cn, attrs=['##', '##'], base='deck')

    if outdir:
        ts.build(outdir)
    return ts


PINE_B = [PLANK[1], PLANK[2], PLANK[4], PLANK[5]]
BONE_C = SACK[1]


def rot90(c):
    out = Canvas(c.h, c.w)
    for y in range(c.h):
        for x in range(c.w):
            out.px[x][c.h - 1 - y] = c.px[y][x]
    return out


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    t = build_wreck(os.path.join(root, 'build', 'gfx'))
    t.preview(os.path.join(root, 'build', 'ts_wreck.png'), scale=3)
    print('tiles', len(t.chr) // 32)
