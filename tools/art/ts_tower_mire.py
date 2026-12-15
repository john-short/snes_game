"""The Mire Light (Chapter 6, tier 2): the Tidewives' tower in the Sump.

Painted whole room by room with the tower kit (ts_tower / ts_fort), dressed
in peat, bog water, grey boardwalk timber, damp reed-matted stone and the
Tidewives' shell and kelp.

What this file adds to the kit:
  - floor kinds 'bog' (black water: the plain floor of every Mire room, so
    the open bog costs no tiles) and 'peat' (the islands, a texture zone).
  - boardwalks: thick polylines whose planks are laid ACROSS the line of the
    walk, with stringers, posts and a shadow on the water, at any angle.
  - walkability from shapes: the bog is floor to the kit but nobody can walk
    on it; a room's 'land' shapes and its boardwalks are the walkable part.
  - sunken boards ('risen'): a run of boardwalk under the water (a faint
    ghost of planks in the base room) that rises when a marker lamp is lit.
    Each group is an alternate state like ts_tower's alts: its cells go to
    hidden rows as copytile sources, and tools/maps/ch6_mire.py writes a
    `tw_<room>_<group>` script that copies them into place.
  - marker posts (unlit lamps on poles, solid): lit ones are the 'lantern'
    sprite standing on the post (field sprites in OBJ palettes 0-3 get no
    colour math, so a lit lamp shows through the fog; light.asm @fog).
Layout goes to build/gfx/mire_rooms.json (same format as tower_rooms.json).
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
import artkit as K  # noqa: E402
import ts_fort as TF  # noqa: E402
import ts_tower as TT  # noqa: E402
from ts_archive import grid, shift_from, bayer_grid  # noqa: E402

ROOMS_JSON = 'mire_rooms.json'
C = TF.C
P = TF.P
H = TT.H

DRESS = {
    'mire': [
        # 1 ground: outline, mortar, peat (5), moss-peat (3), bog water + glint, deep water, scum, reed
        H('#060806', '#141a12', '#1e1610', '#2e2218', '#423222', '#58442e', '#6e5a3e', '#2a3018',
          '#3c4622', '#56602e', '#101c18', '#3e5c4e', '#08100c', '#4e6a2a', '#aab494'),
        # 2 wall: damp green-grey stone (6), reed matting (5), mortar, moss (2)
        H('#070907', '#151a15', '#252b24', '#373f35', '#4c5649', '#646e5e', '#808a76', '#3a3218',
          '#544628', '#6e5e36', '#8a7848', '#a8945c', '#1c2018', '#3a5226', '#58742e'),
        TF.PALS[2],
        # 4 wood: weathered boardwalk timber, reed and rope, tar, olive, linen
        H('#0e0c08', '#1e1a12', '#302a1e', '#443c2c', '#5a523e', '#726a52', '#8e866a', '#6e6a52',
          '#9a9478', '#c4bea0', '#241c14', '#3e3022', '#363a26', '#56603a', '#e4dcc0'),
        TF.PALS[4],
        # 6 cloth: kelp greens (4), shell (2), rust (3), sailcloth (3), grey (2)
        H('#08100c', '#122a1c', '#1e4230', '#2e5c42', '#447a56', '#c8b890', '#ece0bc', '#4a1c12',
          '#7a3020', '#a84a2e', '#8a8070', '#c8bea8', '#ece4d0', '#38403c', '#68706a'),
    ],
}

# ground slots (same roles as ts_fort's palette 1)
G_OUT = P(1, 1)
PEAT = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]
MOSSP = [P(1, 8), P(1, 9), P(1, 10)]
BOG, GLINT = P(1, 11), P(1, 12)
DEEP, SCUM, REED = P(1, 13), P(1, 14), P(1, 15)
WOOD = TF.WOOD
D_OUT = TF.D_OUT
ROPE = TF.CANVAS
SHELL = TF.GOLD
KELP = TF.NAVY


def bog_tex(seed):
    """Black bog water: a slow dark swirl, a fleck of scum, one glint."""
    n = K.tex(16, 16, [DEEP, BOG, BOG, BOG, BOG], scale=6, seed=seed, contrast=0.5)
    r = random.Random(seed + 7)
    x, y = r.randrange(14), r.randrange(16)
    n.set(x, y, GLINT)
    n.set((x + 1) % 16, y, BOG)
    for _ in range(2):
        n.set(r.randrange(16), r.randrange(16), SCUM)
    return n


def peat_tex(seed):
    """Wet peat: dark fibrous brown, root threads, a moss fleck."""
    n = K.tex(16, 16, [PEAT[0], PEAT[1], PEAT[1], PEAT[2], PEAT[2], PEAT[3]], scale=4, seed=seed, contrast=0.8)
    r = random.Random(seed + 3)
    for _ in range(2):
        x, y = r.randrange(16), r.randrange(16)
        for _ in range(4):
            n.set(x % 16, y % 16, PEAT[0])
            x += r.choice((1, 1, 2)); y += r.choice((0, 0, 1, -1))
    for _ in range(3):
        n.set(r.randrange(16), r.randrange(16), MOSSP[r.randrange(3)])
    return n


TF.FLOORS.setdefault('bog', bog_tex)
TF.FLOORS.setdefault('peat', peat_tex)


# ---------------------------------------------------------------------------
# boardwalks
def _path_fields(pts, xs, ys):
    """For a polyline: distance to it, arc length at the nearest point, and the
    unit direction there."""
    best = np.full(xs.shape, 1e9)
    s = np.zeros(xs.shape)
    ux = np.zeros(xs.shape)
    uy = np.zeros(xs.shape)
    s0 = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1.0
        t = np.clip(((xs - x0) * dx + (ys - y0) * dy) / (L * L), 0, 1)
        d = np.hypot(xs - (x0 + t * dx), ys - (y0 + t * dy))
        m = d < best
        best[m] = d[m]
        s[m] = s0 + t[m] * L
        ux[m], uy[m] = dx / L, dy / L
        s0 += L
    return best, s, ux, uy


def board_mask(pts, width, xs, ys):
    d, _, _, _ = _path_fields(pts, xs, ys)
    return d <= width / 2


def paint_boards(col, pts, width, xs, ys, seed, ghost=False, water=None):
    """Paint a boardwalk into col (in place). ghost: only a faint outline of
    planks under the water (the sunken state). Returns the walkable mask."""
    d, s, ux, uy = _path_fields(pts, xs, ys)
    half = width / 2
    m = d <= half
    bay = bayer_grid(*xs.shape)
    PL = 4.0
    plank = np.floor(s / PL).astype(int)
    if ghost:
        # (art r4: the dithered glints read as square dither patches, a render bug) planks seen through
        # black water: the drowned boards a shade of deep water, the gaps between them the bog itself,
        # and only a few glints where the wet edge catches the light, no dither
        body = m & ((s % 4) >= 1) & (d <= half - 1)
        glint = m & (d > half - 1.6) & (d <= half - 0.6) & ((np.floor(s) % 7) < 2)
        if water is not None:
            body &= water; glint &= water
        col[body] = DEEP
        col[glint] = GLINT
        return np.zeros(xs.shape, bool)
    # the signed side of the line: -1 left (north/west when walking east/south)
    sx, sy = -uy, ux
    tone = np.array([2, 3, 2, 1])[plank % 4]
    joint = (s % PL) < 1.0
    # light from the upper left: a plank's lit edge is its leading edge when the
    # line runs down or right
    lead = (s % PL) < 2.0
    face = np.where(joint, 0, np.where(lead & ((ux + uy) > -0.2), np.minimum(tone + 1, 5), tone))
    c = np.array(WOOD)[face]
    edge = d > half - 2.2
    side = ((xs - xs) + 0)  # placeholder for shape
    # stringers: the lit side (facing up-left) brighter
    nside = np.sign(sx * -0.7 + sy * -0.7 + 1e-6)
    stringer = np.where(nside > 0, WOOD[3], WOOD[1])
    c = np.where(edge, stringer, c)
    c = np.where(d > half - 0.8, D_OUT, c)
    pm = m if water is None else (m & shift_from(water, 0, 0) | (m & ~shift_from(~water, 3, 0)))
    if water is not None:
        pm = m & water
    col[pm] = c[pm]
    # posts every 34 px on both sides
    L = s.max()
    k = 16.0
    while k < L:
        sel = np.abs(s - k) < 2.6
        post = m & sel & (d > half - 3.4)
        if water is not None:
            post &= water
        col[post] = WOOD[0]
        col[post & (np.abs(s - k + 1) < 1.0) & (d > half - 2.6)] = WOOD[4]
        k += 32.0
    # shadow on the water: below and right of the boards
    sh = (~m) & shift_from(m, -2, -1) & (bay < 0.75)
    sh |= (~m) & shift_from(m, -1, 0)
    if water is not None:
        sh &= water
    col[sh] = DEEP
    _ = side
    return m


def post_decal(lit=False):
    """A marker post: a grey pole with an iron lamp cage and a shell string."""
    c = Canvas(16, 32)
    c.rect(7, 10, 2, 20, WOOD[2]); c.vline(7, 10, 20, WOOD[4])
    c.rect(4, 2, 8, 9, TF.IRON[1]); c.rect(5, 3, 6, 7, TF.IRON[0])
    c.hline(4, 2, 8, TF.IRON[3]); c.set(8, 0, TF.IRON[2]); c.set(8, 1, TF.IRON[2])
    if lit:
        c.rect(6, 5, 4, 4, TF.FLAME[1]); c.rect(7, 6, 2, 2, TF.FLAME[2])
    else:
        c.rect(6, 6, 4, 3, TF.GLASS[0]); c.set(7, 6, TF.GLASS[1])
    for (x, y) in ((6, 13), (5, 15), (5, 17), (6, 19)):
        c.set(x, y, SHELL[1])
    c.set(9, 13, SHELL[0]); c.set(10, 15, SHELL[1])
    c.ellipse(8, 30, 5, 1.6, DEEP)
    c.rect(7, 28, 2, 2, WOOD[1])
    c.outline(D_OUT)
    return c


def reeds_decal(w, h, seed):
    """A clump of reeds standing in the water."""
    r = random.Random(seed)
    c = Canvas(w, h)
    for _ in range(int(w * 0.9)):
        x = r.uniform(1, w - 2)
        ht = r.uniform(h * 0.4, h - 2)
        lean = r.uniform(-0.25, 0.25)
        for k in range(int(ht)):
            xx, yy = int(x + lean * k), h - 2 - k
            if 0 <= xx < w and 0 <= yy < h:
                c.set(xx, yy, REED if k > ht - 4 else (MOSSP[2] if k > ht * 0.5 else MOSSP[1]))
    for x in range(1, w - 1):
        if r.random() < 0.6:
            c.set(x, h - 1, DEEP)
    return c


def stump_decal(seed):
    """A drowned stump standing out of the bog."""
    c = Canvas(16, 16)
    K.lit_ellipse(c, 8, 9, 5, 4, [WOOD[1], WOOD[2], WOOD[3], WOOD[4]])
    c.ellipse(8, 7, 3.5, 2, WOOD[4]); c.ellipse(8, 7, 2, 1, WOOD[2])
    c.ellipse(8, 13, 6, 1.5, DEEP)
    c.outline(D_OUT)
    return c


def drowned_column(seed, h=26):
    """A drowned column of the old tower standing out of the bog (towers r1): broken off jagged,
    furred with moss, a pale weed rim at the waterline, ripples round its foot. Ground palette only."""
    r = random.Random(seed)
    c = Canvas(16, h)
    c.ellipse(8, h - 3, 7, 2.2, DEEP)
    for y in range(3, h - 3):
        for x in range(4, 12):
            lx = x - 4
            c.set(x, y, REED if lx == 0 and y < h - 8 else MOSSP[2] if lx < 3 else MOSSP[1] if lx < 6 else MOSSP[0])
            if (x * 5 + y * 3 + seed) % 7 == 0:
                c.set(x, y, SCUM)
    tops = [r.randrange(0, 5) for _ in range(8)]
    for k, t in enumerate(tops):
        for y in range(3, 3 + t):
            c.set(4 + k, y, 0)
        c.set(4 + k, 3 + t, REED if k < 4 else MOSSP[2])
    c.hline(4, h - 8, 8, REED); c.hline(4, h - 7, 8, MOSSP[0])
    c.hline(3, h - 4, 10, GLINT); c.set(2, h - 3, GLINT); c.set(13, h - 3, GLINT)
    c.outline(G_OUT)
    return c


def scum_decal(w, h, seed):
    """Green scum and duckweed drifting on the water."""
    r = random.Random(seed)
    c = Canvas(w, h)
    for _ in range(w * h // 9):
        a, dd = r.uniform(0, 6.283), math.sqrt(r.random())
        x, y = int(w / 2 + math.cos(a) * dd * w / 2), int(h / 2 + math.sin(a) * dd * h / 2)
        if 0 <= x < w and 0 <= y < h:
            c.set(x, y, SCUM if r.random() < 0.7 else MOSSP[2])
    return c


def basket_decal(seed, tipped=False):
    """An offering basket of reed: fish heads and shells."""
    c = Canvas(16, 16)
    if tipped:
        K.lit_ellipse(c, 8, 10, 6, 4, [ROPE[0], ROPE[1], ROPE[2]])
        c.ellipse(4, 10, 2, 3, WOOD[0])
    else:
        c.rect(3, 6, 10, 8, ROPE[1]); c.hline(3, 6, 10, ROPE[2])
        for x in range(4, 13, 2):
            c.vline(x, 7, 7, ROPE[0])
        c.ellipse(8, 6, 4, 1.4, TF.IRON[3])
    c.set(6, 5, SHELL[1]); c.set(10, 5, SHELL[0])
    c.outline(D_OUT)
    return c


def totem_decal(seed):
    """A Tidewife shell totem: a pole hung with shell strings and kelp."""
    r = random.Random(seed)
    c = Canvas(16, 32)
    c.rect(7, 4, 2, 26, WOOD[3]); c.vline(7, 4, 26, WOOD[5])
    c.ellipse(8, 4, 4, 3, SHELL[1]); c.ellipse(8, 4, 2, 1.5, SHELL[0])
    for k in range(4):
        x = (4, 11, 5, 10)[k]
        for y in range(8 + k, 18 + k * 2, 2):
            c.set(x, y, SHELL[(y // 2) % 2])
    for y in range(9, 22):
        c.set(9 + (y % 3 == 0), y, KELP[2] if y % 4 else KELP[3])
    c.ellipse(8, 30, 5, 1.5, DEEP)
    c.outline(D_OUT)
    _ = r
    return c


def grate_decal(r=26):
    """The lamp room's cistern grate over the bog (the Mire Mother comes up through it)."""
    c = Canvas(r * 2 + 2, r * 2 + 2)
    for y in range(r * 2 + 2):
        for x in range(r * 2 + 2):
            dx, dy = x - r - 0.5, (y - r - 0.5) * 1.3
            dd = math.hypot(dx, dy)
            if dd > r:
                continue
            if dd > r - 2.5:
                c.set(x, y, TF.IRON[3] if dx + dy < 0 else TF.IRON[1])
            elif (x % 6 < 2) or (y % 6 < 2):
                c.set(x, y, TF.IRON[2] if (x + y) % 5 else TF.IRON[3])
            else:
                c.set(x, y, DEEP if dd > r * 0.4 else BOG)
    return c


# ---------------------------------------------------------------------------
def B(*pts):
    """A path in cell units -> pixels."""
    return [(C(x), C(y)) for (x, y) in pts]


BW = 30           # boardwalk width (px)


# ---------------------------------------------------------------------------
# the reed-bound wall (towers r1, style S3): the Tidewives bind their drowned tower in reed. Below the
# coping, bundles of reed stand on end lashed with rope bands; the old green stone shows at the foot,
# black with wet up to a tide line of weed, where the bog has risen. Wall kind 'reedbound'.
def reedbound_strip(w, seed, fh):
    P_ = 48
    r = random.Random(seed + 13)
    c = TF._Wrap(P_, fh)
    stone_top = fh - 11
    tide = fh - 7
    for x in range(P_):
        c.set(x, 0, TF.GRAN[4]); c.set(x, 1, TF.GRAN[3]); c.set(x, 2, TF.GRAN[1]); c.set(x, 3, TF.W_OUT)
    # reed bundles, 6-8 px each, each stalk a column with its own tone; lit on the west side
    x = 0
    while x < P_:
        bw = r.choice((6, 7, 8))
        if P_ - x - bw < 5:
            bw = P_ - x
        sag = r.randrange(0, 2)
        for xx in range(x, x + bw):
            lx = xx - x
            for y in range(4, stone_top + 2):
                if lx == 0:
                    col = TF.WMORT
                elif lx == 1:
                    col = TF.BRICK[4] if (y + xx) % 5 else TF.BRICK[3]
                elif lx == bw - 1:
                    col = TF.BRICK[0]
                else:
                    col = TF.BRICK[(xx * 7 + seed) % 2 + 1 + ((y + xx * 3) % 9 == 0)]
                c.set(xx, y, col)
        for by in (8 + sag, 16 + sag):                  # rope bands round the bundle
            if by < stone_top:
                for xx in range(x, x + bw):
                    c.set(xx, by, TF.GRAN[4] if xx - x > 0 else TF.WMORT)
                    c.set(xx, by + 1, TF.WMORT)
        x += bw
    # the drowned stone foot: dark wet blocks, weed hanging at the tide line, a pale salt rim above it
    for x in range(P_):
        for y in range(stone_top + 2, fh - 1):
            blk = ((x + (4 if (y - stone_top) // 4 % 2 else 0)) % 12) == 0 or (y - stone_top) % 4 == 1
            if y >= tide:
                col = TF.WMORT if blk else (TF.GRAN[0] if (x + y) % 3 else TF.GRAN[1])
            else:
                col = TF.GRAN[0] if blk else TF.GRAN[2]
            c.set(x, y, col)
        c.set(x, tide - 1, TF.GRAN[4] if x % 5 else TF.GRAN[3])
        if r.random() < 0.55:
            for k in range(r.randrange(1, 4)):
                c.set(x, tide + k, TF.WMOSS[(k + x) % 2])
        c.set(x, fh - 1, TF.W_OUT)
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_] or TF.GRAN[2]
    return out


TT.WALLS['reedbound'] = reedbound_strip


def rooms():
    R = {}
    # ---- the isle: the jetty, the reed boats, the tower foot ----
    R['mire_isle'] = dict(
        w=40, h=28, seed=101, kind='bog', wall='brick', mass='roof', fh=48,
        floor=[('rect', 0, 0, C(40), C(28))],
        cut=[('ell', C(18), C(5.2), C(7.5), C(4.6))],
        land=[('ell', C(18), C(12.5), C(10), C(3.2)), ('ell', C(7), C(15), C(5), C(2.6)),
              ('ell', C(31), C(14.5), C(5.5), C(2.8))],
        boards=[(B((17.5, 14), (17.5, 19), (19, 22.5), (18, 26.4)), BW),       # the causeway to the jetty
                (B((12.5, 27.0), (24, 27.0)), BW)],                               # the jetty head
        reeds=[(C(2), C(19), 28, 18), (C(27), C(20), 34, 18), (C(9), C(22), 20, 14), (C(33), C(24), 22, 14),
               (C(1), C(11), 20, 14), (C(36), C(11), 22, 16)],
        stumps=[(C(13), C(20)), (C(25), C(18)), (C(4), C(24))],
        scum=[(C(21), C(20), 40, 14), (C(6), C(20), 30, 10), (C(29), C(23), 36, 12)],
        totems=[(C(14), C(10.2)), (C(22), C(10.2)), (C(5), C(13)), (C(33), C(12.5))],
        features=[(C(17), 'door', C(10.4)), (C(13.5), 'slit', C(10.4)), (C(21.5), 'slit', C(10.4)),
                  (C(15.5), 'banner', C(10.4)), (C(20), 'banner', C(10.4))],
        doors=[(17, 9), (18, 9)],
    )
    # ---- floor 1: the causeway hall (three marker lamps) ----
    R['mire_1'] = dict(
        w=32, h=32, seed=103, kind='bog', wall='reedbound',
        floor=[('rrect', C(1.5), C(11), C(30.5), C(31), 72), ('rect', C(15), C(9), C(17), C(12.5)),
               ('rect', C(15), C(29), C(17), C(32))],
        land=[('ell', C(16), C(28.6), C(3.4), C(1.9)), ('rect', C(15), C(29), C(17), C(32)),
              ('ell', C(5), C(20.5), C(2.6), C(2.1)), ('ell', C(16), C(17), C(2.5), C(1.9)),
              ('ell', C(26.5), C(21.5), C(2.6), C(2.1)), ('ell', C(16), C(12.4), C(2.4), C(1.3)),
              ('rect', C(15), C(9), C(17), C(12.5)), ('ell', C(26), C(26.2), C(1.7), C(1.3))],
        boards=[(B((14.3, 28.2), (12.4, 26.5), (8, 26.5)), BW),
                (B((17.8, 28.2), (19.6, 26.4), (25, 26.4)), BW),            # a false spur (the chest)
                (B((18.4, 17.4), (23, 17.4), (25.2, 19.6)), BW),
                (B((14.4, 15.8), (12.6, 14), (8.4, 14)), BW)],              # a false spur (an ambush)
        risen={'a': [(B((8, 26.5), (5.5, 26.5), (5.5, 22.6)), BW)],
               'b': [(B((7.4, 20.2), (10, 20.2), (12.2, 17.6), (14, 17.6)), BW)],
               'c': [(B((16, 15.4), (16, 12.6)), BW)]},
        posts={'a': (19, 28), 'b': (4, 19), 'c': (28, 20)},
        reeds=[(C(3), C(25), 26, 16), (C(24), C(13), 30, 16), (C(9), C(19), 22, 14), (C(20), C(23), 24, 14)],
        stumps=[(C(12), C(21)), (C(21), C(14)), (C(28), C(24))],
        drowned=[(C(29), C(15))],
        scum=[(C(19), C(20), 36, 12), (C(6), C(15), 30, 10), (C(12), C(28), 22, 8)],
        features=[(C(15), 'arch', C(12)), (C(6), 'slit'), (C(25), 'slit'), (C(10.5), 'banner'), (C(20.5), 'banner')],
        doors=[(15, 11), (16, 11)],
    )
    # ---- floor 2: the feeding room (the well in the middle) ----
    R['mire_2'] = dict(
        w=36, h=28, seed=105, kind='bog', wall='reedbound',
        floor=[('rrect', C(1.5), C(10), C(34.5), C(27), 72), ('rect', C(17), C(26), C(19), C(28)),
               ('rect', C(4), C(9), C(6), C(13))],
        land=[('ell', C(18), C(25.2), C(3.2), C(1.6)), ('rect', C(17), C(26), C(19), C(28)),
              ('ell', C(8), C(22), C(3.2), C(2.0)), ('ell', C(18), C(15.5), C(4.6), C(2.4)),
              ('ell', C(29), C(20), C(3.0), C(2.2)), ('ell', C(5), C(13.2), C(2.4), C(1.6)),
              ('rect', C(4), C(9), C(6), C(13)), ('ell', C(29.5), C(13.3), C(2.2), C(1.5))],
        boards=[(B((16.4, 25), (14.6, 23.2), (10.4, 23.2)), BW),
                (B((19.6, 25), (21.4, 23.2), (26, 23.2), (27.4, 21.8)), BW),
                (B((29, 17.9), (29, 14.6)), BW)],                          # east isle to the shelf (a chest)
        risen={'a': [(B((8, 20.2), (8, 18.4), (10, 16.4), (13.6, 16.4)), BW)],
               'b': [(B((22.4, 16.4), (25, 16.4), (27.4, 18.6)), BW)],
               'c': [(B((13.6, 14.4), (11.4, 13.4), (6.6, 13.4)), BW)]},
        posts={'a': (6, 21), 'b': (31, 19), 'c': (21, 14)},
        well=(C(18), C(15.7), 22),
        baskets=[(C(14.6), C(14.4), False), (C(15.6), C(16.2), True), (C(20.4), C(16.4), False),
                 (C(19.2), C(14.0), True)],
        reeds=[(C(3), C(17), 26, 16), (C(31), C(23), 26, 14), (C(23), C(10.6), 30, 14)],
        stumps=[(C(13), C(20)), (C(24), C(20)), (C(10), C(11))],
        scum=[(C(9), C(16), 30, 10), (C(23), C(24), 34, 10), (C(31), C(15), 20, 8)],
        features=[(C(4), 'arch', C(12.5)), (C(10), 'slit'), (C(26), 'slit'), (C(15), 'banner'), (C(21), 'banner')],
        doors=[(4, 11), (5, 11)],
    )
    # ---- floor 3: Sallow's floor ----
    R['mire_3'] = dict(
        w=28, h=28, seed=107, kind='bog', wall='reedbound',
        floor=[('rrect', C(1.5), C(10), C(26.5), C(27), 64), ('rect', C(13), C(26), C(15), C(28)),
               ('rect', C(13), C(9), C(15), C(12))],
        land=[('ell', C(14), C(25.2), C(3.0), C(1.6)), ('rect', C(13), C(26), C(15), C(28)),
              ('ell', C(5), C(18.5), C(2.6), C(2.0)), ('ell', C(23), C(18.5), C(2.6), C(2.0)),
              ('ell', C(14), C(12.2), C(2.6), C(1.3)), ('rect', C(13), C(9), C(15), C(12)),
              ('ell', C(14), C(18), C(2.0), C(1.6))],
        boards=[(B((12.4, 24.6), (10.6, 22.8), (5, 22.8), (5, 20.4)), BW),
                (B((15.6, 24.6), (17.4, 22.8), (23, 22.8), (23, 20.4)), BW)],
        risen={'a': [(B((7.4, 18.2), (12.2, 18.2)), BW)],
               'b': [(B((15.8, 18.2), (20.6, 18.2)), BW)],
               'c': [(B((14, 16.4), (14, 12.8)), BW)]},
        posts={'a': (4, 17), 'b': (24, 17), 'c': (16, 18)},
        reeds=[(C(3), C(22), 24, 14), (C(22), C(22), 24, 14), (C(8), C(13), 26, 14), (C(18), C(13), 26, 14)],
        stumps=[(C(10), C(21)), (C(18), C(15))],
        drowned=[(C(9), C(15)), (C(20), C(15)), (C(20), C(26))],
        scum=[(C(10), C(15), 26, 8), (C(16), C(21), 26, 8)],
        features=[(C(13), 'arch', C(12)), (C(6), 'slit'), (C(21), 'slit'), (C(9.5), 'banner'), (C(17.5), 'banner')],
        doors=[(13, 11), (14, 11)],
    )
    # ---- the lamp room ----
    R['mire_top'] = dict(
        w=20, h=20, seed=109, kind='flags', wall='reedbound',
        floor=[('ell', C(10), C(12.5), C(8.5), C(6)), ('rect', C(9), C(18), C(11), C(20))],
        features=[(C(3.5), 'window_moon'), (C(7.5), 'window_moon'), (C(12), 'window_moon'), (C(15.5), 'window_moon')],
        decals=[(C(10) - 22, C(9.6) - 18, TT.dais_decal())],
        dress=[(C(10) - 32, C(9.6) - 66, TT.lamp_decal('mire'))],      # the great lens, bound in reed
        block=[(C(9), C(9), C(11), C(10.6))],
        grate=(C(10), C(13.6), 22),
    )
    return R


# ---------------------------------------------------------------------------
def _shapes_mask(shapes, xs, ys):
    m = np.zeros(xs.shape, bool)
    for sh in shapes:
        m |= TF.shape_mask(sh, xs, ys)
    return m


def paint_mire(spec, risen=()):
    """Paint a Mire room: the kit's room with peat islands as texture zones,
    then boardwalks, sunken-board ghosts, reeds, posts; walk = land + boards.
    `risen` names the sunken groups drawn up (an alternate state)."""
    sp = {k: v for k, v in spec.items() if k not in CUSTOM}
    sp['zones'] = list(spec.get('zones', ())) + [(sh, 'peat', spec['seed'] + i) for i, sh in enumerate(spec.get('land', ()))]
    decals = list(spec.get('decals', ()))
    r = _ORIG_PAINT(sp)
    col, walk = r['col'], r['walk']
    Hh, W = col.shape
    xs, ys = grid(Hh, W)
    bay = bayer_grid(Hh, W)
    F = np.zeros((Hh, W), bool)
    for sh in spec['floor']:
        F |= TF.shape_mask(sh, xs, ys)
    for sh in spec.get('cut', ()):
        F &= ~TF.shape_mask(sh, xs, ys)
    special = ~r['plain']
    if spec.get('kind') == 'bog':
        land = _shapes_mask(spec.get('land', ()), xs, ys) & F
        water = F & ~land
        # peat banks: a dark lip on the island's south edge, a deep line in the water under it
        lip = land & ~shift_from(land, 2, 0)
        col[lip & (bay < 0.7)] = PEAT[0]
        bank = water & shift_from(land, -2, 0)
        col[bank] = DEEP
        special |= lip | bank
        wk = land.copy()
        for g, runs in spec.get('risen', {}).items():
            for i, (pts, wd) in enumerate(runs):
                if g not in risen:
                    paint_boards(col, pts, wd, xs, ys, 0, ghost=True, water=water)
                special |= board_mask(pts, wd + 6, xs, ys)
        for i, (pts, wd) in enumerate(spec.get('boards', ())):
            wk |= paint_boards(col, pts, wd, xs, ys, spec['seed'] * 13 + i, water=water)
            special |= board_mask(pts, wd + 6, xs, ys)
        for g, runs in spec.get('risen', {}).items():
            for i, (pts, wd) in enumerate(runs):
                if g in risen:
                    wk |= paint_boards(col, pts, wd, xs, ys, spec['seed'] * 17 + i + ord(g), water=water)
        for (x0, y0, w, h) in spec.get('scum', ()):
            decals.append((x0 - w // 2, y0 - h // 2, scum_decal(w, h, x0 + y0)))
        for (x0, y0, w, h) in spec.get('reeds', ()):
            decals.append((x0 - w // 2, y0 - h + 4, reeds_decal(w, h, x0 * 7 + y0)))
        for (x0, y0) in spec.get('stumps', ()):
            decals.append((x0, y0, stump_decal(x0 + y0)))
        for (x0, y0) in spec.get('drowned', ()):
            decals.append((x0 - 8, y0 - 22, drowned_column(x0 + y0)))
        walk &= wk
    if 'well' in spec:
        cx, cy, rr = spec['well']
        d = np.hypot(xs - cx, (ys - cy) * 1.5)
        m = d <= rr
        col[m] = np.where(d[m] > rr - 2.5, np.where((xs[m] + ys[m]) % 7 < 1, MOSSP[0], PEAT[1]), np.where(d[m] > rr * 0.55, DEEP, BOG))
        col[m & (d <= rr - 2.5) & (d > rr - 4)] = G_OUT
        rung = m & (np.abs(xs - (cx - 3)) < 1) & (d < rr - 3) & (ys < cy)
        rung |= m & (np.abs(xs - (cx + 3)) < 1) & (d < rr - 3) & (ys < cy)
        rung |= m & ((ys % 4) < 1) & (np.abs(xs - cx) < 3) & (d < rr - 3) & (ys < cy)
        col[rung] = ROPE[1]
        walk &= ~m
        special |= m
    for (x0, y0, tipped) in spec.get('baskets', ()):
        decals.append((int(x0) - 8, int(y0) - 8, basket_decal(x0, tipped)))
    for (x0, y0) in spec.get('totems', ()):
        decals.append((int(x0) - 8, int(y0) - 28, totem_decal(x0)))
        walk[int(y0) - 4:int(y0) + 2, int(x0) - 5:int(x0) + 5] = False
    for g, (px, py) in spec.get('posts', {}).items():
        decals.append((px * 16, py * 16 - 16, post_decal()))
        walk[py * 16:py * 16 + 16, px * 16:px * 16 + 16] = False
    if 'grate' in spec:
        cx, cy, rr = spec['grate']
        decals.append((cx - rr - 1, cy - int(rr / 1.3) - 1, grate_decal(rr)))
    for (x0, y0, cv) in decals[len(spec.get('decals', ())):]:
        a = np.array(cv.px, dtype=np.int32)
        y1, x1 = min(Hh, y0 + a.shape[0]), min(W, x0 + a.shape[1])
        ya, xa = max(0, y0), max(0, x0)
        sub = a[ya - y0:y1 - y0, xa - x0:x1 - x0]
        m = (sub % 16) != 0
        col[ya:y1, xa:x1][m] = sub[m]
        special[ya:y1, xa:x1] |= m
    r['col'], r['walk'] = col, walk
    r['plain'] = r['plain'] & ~special
    return r


CUSTOM = {'land', 'boards', 'risen', 'posts', 'reeds', 'stumps', 'scum', 'totems', 'well', 'baskets', 'grate', 'drowned'}
_ORIG_PAINT = TF.paint_room
_ORIG_WS = TF.wall_strip
ALTS = {}                 # room -> group -> [(x, y)] cells that change


def room_cells(name, spec):
    """The kit's room cells with paint_mire, plus each sunken group's risen cells."""
    saved = TF.paint_room
    TF.paint_room = paint_mire
    try:
        rows, cells = _BASE_CELLS(name, {k: v for k, v in spec.items()})
    finally:
        TF.paint_room = saved
    base = paint_mire(spec)['col']
    groups = sorted(spec.get('risen', {}))
    touched = {}                                      # cell -> groups that change it
    for g in groups:
        ra = paint_mire(spec, risen=(g,))
        for cy in range(spec['h']):
            for cx in range(spec['w']):
                sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
                if not (ra['col'][sl] == base[sl]).all():
                    touched.setdefault((cx, cy), []).append(g)

    def put(key, risen, cell_list):
        ra = paint_mire(spec, risen=tuple(risen))
        for (cx, cy) in cell_list:
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            cv = Canvas(16, 16)
            cv.px = ra['col'][sl].tolist()
            blocked = 1.0 - ra['walk'][sl].mean()
            low = 1.0 - ra['walk'][cy * 16 + 6:cy * 16 + 16, cx * 16:cx * 16 + 16].mean()
            cells[f'{name}_{key}_{cx}_{cy}'] = (cv, TF.SOLID if (blocked > 0.45 or low > 0.3) else 0)
            ALTS.setdefault(name, {}).setdefault(key, []).append((cx, cy))
    # a cell only one group changes: that group's alt. A cell two or three groups share
    # (boards that meet) gets a variant per lit set ('mix_ab'...), or lighting the second
    # lamp would paint over the first one's boards (art review r1: the sawtooth tear)
    for g in groups:
        put(g, (g,), sorted(c for c, t in touched.items() if t == [g]))
    shared = sorted(c for c, t in touched.items() if len(t) > 1)
    if shared:
        import itertools
        for k in range(1, len(groups) + 1):
            for lit in itertools.combinations(groups, k):
                put('mix_' + ''.join(lit), lit, shared)
    return rows, cells


_BASE_CELLS = TF.room_cells

ROOM_SETS = {
    'mire_out': ('mire_isle',),
    'mire_in': ('mire_1',),
    'mire_mid': ('mire_2',),
    'mire_hi': ('mire_3',),
    'mire_lamp': ('mire_top',),
}
PROPS = {'mire_out': {'crate', 'sacks', 'bucket'}, 'mire_in': set(), 'mire_mid': {'bucket'}, 'mire_hi': set(), 'mire_lamp': set()}


def build_mire(name, outdir=None):
    """Build one Mire tileset with the fort kit under this file's rooms and dressing."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells)
    TF.PALS = DRESS['mire']
    TF.DARK, TF.LIGHT = TF._shift_maps()
    TF.wall_strip = TT._wall_strip_z(_ORIG_WS)
    specs = rooms()
    TF.rooms = lambda: specs
    TF.ROOM_SETS = ROOM_SETS
    TF.ROOMS_JSON = ROOMS_JSON
    TF.room_cells = room_cells
    TF.PROP_SETS[name] = PROPS.get(name, set())
    try:
        ts = TF.build_fort(name, outdir)
        if outdir:
            import json
            path = os.path.join(outdir, ROOMS_JSON)
            data = json.load(open(path))
            for rn in ROOM_SETS[name]:
                data[rn + ':alts'] = ALTS.get(rn, {})
                data[rn + ':posts'] = specs[rn].get('posts', {})
            json.dump(data, open(path, 'w'), indent=0)
        return ts
    finally:
        TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells = saved
        TF.wall_strip = _ORIG_WS


if __name__ == '__main__':
    # preview: python3 tools/art/ts_tower_mire.py [room] -> /tmp/mire_<room>.png
    from PIL import Image
    TF.PALS = DRESS['mire']
    TF.DARK, TF.LIGHT = TF._shift_maps()
    TF.wall_strip = TT._wall_strip_z(_ORIG_WS)
    specs = rooms()
    for rn in (sys.argv[1:] or list(specs)):
        st = tuple(sys.argv[2:]) if False else tuple(specs[rn].get('risen', {}))
        for tag, risen in (('base', ()), ('risen', st)):
            r = paint_mire(specs[rn], risen=risen)
            pal = [c for p in TF.PALS for c in p]
            col = r['col']
            rgb = np.zeros(col.shape + (3,), np.uint8)
            for i in np.unique(col):
                if i >= 16 and (i - 16) < len(pal):
                    rgb[col == i] = pal[i - 16]
            # walk overlay: blocked cells (kit rule) tinted red
            for cy in range(specs[rn]['h']):
                for cx in range(specs[rn]['w']):
                    wsl = r['walk'][cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16]
                    low = 1.0 - r['walk'][cy * 16 + 6:cy * 16 + 16, cx * 16:cx * 16 + 16].mean()
                    if not (1.0 - wsl.mean() > 0.45 or low > 0.3):
                        rgb[cy * 16 + 7:cy * 16 + 9, cx * 16 + 7:cx * 16 + 9] = (255, 255, 0)
            Image.fromarray(rgb).resize((rgb.shape[1] * 2, rgb.shape[0] * 2), Image.NEAREST).save(f'/tmp/mire_{rn}_{tag}.png')
            print(rn, tag)
