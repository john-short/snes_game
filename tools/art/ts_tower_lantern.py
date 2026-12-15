"""The Veil Lantern (Chapter 6, tier 2): the Academy's own dome over Veil.

Painted whole room by room with the tower kit (ts_tower / ts_fort), dressed
in the Academy's pale marble, brass, navy and gold, with the Index Engine's
dead cables running up the walls into the dome (the Engine was this
lantern's catalogue mind: the same brass).

The puzzle is light: a beam falls from an oculus in the dome onto a fixed
brass deflector and runs across the floor; mirrors (turned with A: two
settings, '/' and '\\') and prisms (split a beam both ways) route it to
receivers (crystals in brass bowls). When every receiver on a floor burns,
the portcullis at the north stair lifts. The beam itself is not painted: it
is light, drawn by HDMA windows and colour math (field/light.asm, one shape
set per mirror setting, tools/maps/ch6_lantern.py traces it).

What this file adds to the kit:
  - decals: mirror (two settings), prism, receiver (dark and lit), the
    deflector under its oculus, marble columns, the Engine's cables, broken
    glass.
  - toggles: each mirror, each receiver and the gate is a pair of alternate
    states (`<room>_<toggle><0|1>_<x>_<y>` cells; tools/maps/ch6_lantern.py
    keeps them in hidden rows as copytile sources and writes the scripts).
Layout goes to build/gfx/lantern_rooms.json (same format as tower_rooms.json),
with `room:puzzle` (the cells of every element) and `room:alts`.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas  # noqa: E402
import ts_fort as TF  # noqa: E402
import ts_tower as TT  # noqa: E402
from ts_archive import grid, bayer_grid  # noqa: E402

ROOMS_JSON = 'lantern_rooms.json'
C = TF.C
P = TF.P
H = TT.H

DRESS = {
    'lantern': [
        # 1 ground (towers r1, style S3/S4): the Lantern by night, as its battle: polished indigo-black
        #   marble with glass-teal veins, joints, brass inlay pick-outs, glass glint
        H('#0c0a18', '#16142a', '#1e1c38', '#28264a', '#32325c', '#3c3c6a', '#484878', '#2a2840',
          '#3a3856', '#4c4a6a', '#3a6a8a', '#8ac8dc', '#201e34', '#4a5a6a', '#e8e8f0'),
        # 2 wall: white marble (granite slots: coping, plinth, columns), brass mullions and courses
        #   (brick slots), night glass (13-15: deep pane, lit pane, reflection/star)
        H('#0c0a14', '#3c3a4c', '#5e5c70', '#82808e', '#a8a6b2', '#cac8d0', '#e6e4ea', '#4a3418',
          '#6e5226', '#94722e', '#b8943e', '#d8b85a', '#141a3c', '#26306a', '#b4c4f0'),
        TF.PALS[2],
        # 4 wood: dark walnut, Academy reading-desk leather, parchment
        H('#0c0806', '#22160e', '#382418', '#4e3422', '#664630', '#7e5a40', '#986e52', '#7a7060',
          '#a89c84', '#d0c4a8', '#4a2014', '#6e3020', '#2e2a26', '#4a4638', '#ece2c8'),
        # 5 brass and glass: frames, mirrors, prisms, flame
        H('#100c08', '#4a3418', '#7a5a28', '#b08a3c', '#e0c070', '#f8b040', '#f8d878', '#fff8d0',
          '#1c1c24', '#3a3c48', '#a03020', '#a8dcec', '#5a7a88', '#e87a30', '#f4f0e4'),
        TF.PALS[5],
    ],
}

BRASS = TF.BRASS
GLASS = TF.GLASS              # [light, dark]
CREAM = TF.CREAM
FLAME = TF.FLAME
SOOT = TF.POWDER              # [near black, dark grey]
X_OUT = TF.X_OUT
G_OUT = P(1, 1)
MARB = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]
TEAL = [P(1, 11), P(1, 12)]


def marble_tex(seed):
    """(art r4: still a flat lavender sheet at play scale) big polished slabs, 32 px, laid in two tones
    like a hall floor (a darker and a paler marble, checkered), hairline joints, clouding, a long vein
    wandering across each slab and a few star glints caught in the polish. 32 px wide: ts_fort paints
    every floor cell (Tileset metatiles stay 16x16)."""
    import artkit as K
    r = random.Random(seed)
    c = Canvas(32, 32)
    dark = K.tex(32, 32, [MARB[1], MARB[2], MARB[2], MARB[3]], scale=8, seed=seed % 40, contrast=0.45)
    pale = K.tex(32, 32, [MARB[2], MARB[3], MARB[3], MARB[4]], scale=8, seed=(seed + 7) % 40, contrast=0.45)
    for y in range(32):
        for x in range(32):
            sx, sy = x // 16, y // 16
            src = pale if (sx + sy) % 2 == 0 else dark
            c.set(x, y, src.get(x, y))
            if x % 16 == 0 or y % 16 == 0:
                c.set(x, y, MARB[0] if (x + y) % 3 else MARB[1])       # hairline joint
            elif x % 16 == 1 or y % 16 == 1:
                c.set(x, y, MARB[4] if (sx + sy) % 2 == 0 else MARB[3])  # the polished lip
    for sx in range(2):                                               # a vein across each slab
        for sy in range(2):
            x, y = sx * 16 + r.randrange(2, 6), sy * 16 + r.randrange(3, 13)
            for i in range(r.randrange(9, 14)):
                if 2 <= x - sx * 16 < 15 and 2 <= y - sy * 16 < 15:
                    c.set(x, y, TEAL[0] if (sx + sy) % 2 else MARB[4])
                x += 1; y += r.choice((-1, 0, 0, 1))
    for _ in range(3):                                                # star glints in the polish
        x, y = r.randrange(3, 30), r.randrange(3, 30)
        if x % 16 > 2 and y % 16 > 2:
            c.set(x, y, MARB[4]); c.set(x + 1, y, TEAL[0]); c.set(x - 1, y, TEAL[0])
    return c


TF.FLOORS.setdefault('marble', marble_tex)


def marble_border_tex(seed):
    """(art r3) the darker band of marble round the hall's walls, a teal fillet line along it."""
    import artkit as K
    n = K.tex(16, 16, [MARB[0], MARB[1], MARB[1], MARB[2]], scale=6, seed=seed % 40, contrast=0.3)
    return n


TF.FLOORS['marble_border'] = marble_border_tex


def compass_decal(seed=0, r=22):
    """(art r3) an inlaid compass star in the hall's floor: glass-teal points over dark marble, a
    pale ring, in the ground palette only so no tile mixes palettes."""
    w = 2 * r + 3
    out = np.zeros((w, w), int)
    ys, xs = np.mgrid[0:w, 0:w].astype(float)
    dx, dy = xs - r - 1, (ys - r - 1) * 1.0
    d = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    ring = np.abs(d - r) < 1.2
    out[(d < r - 1)] = MARB[1]
    for k, ln in ((0, 1.0), (1, 0.55)):
        a0 = np.pi / 4 * k
        frac = np.abs(((ang - a0) / (np.pi / 2) + 0.5) % 1 - 0.5)
        star = (d < r * ln) & (frac * d < 2.2 + (r * ln - d) * 0.18)
        out[star] = TEAL[0] if k else TEAL[1]
        out[star & (((ang - a0) % (np.pi / 2)) > np.pi / 4)] = TEAL[0] if not k else MARB[3]
    out[ring] = MARB[4]
    out[np.abs(d - r + 3) < 0.7] = TEAL[0]
    out[d < 2.2] = P(1, 15)
    return TT._np_canvas(out)


# ---------------------------------------------------------------------------
# the glass wall (towers r1): the Lantern is a glasshouse round its lens. Tall panes of night glass in
# brass mullions over a white marble plinth; stars and a pale reflection in the panes, as in the battle
# dome. Wall kind 'glass' (ts_tower.WALLS: build_lantern installs ts_tower's wall dispatcher).
NGLASS = [P(2, 13), P(2, 14), P(2, 15)]          # deep pane, lit pane, star / reflection


def glass_strip(w, seed, fh):
    P_ = 48
    r = random.Random(seed + 11)
    c = TF._Wrap(P_, fh)
    plinth = fh - 7
    for x in range(P_):
        c.set(x, 0, TF.GRAN[5]); c.set(x, 1, TF.GRAN[4]); c.set(x, 2, TF.GRAN[2]); c.set(x, 3, TF.W_OUT)
        for y in range(4, plinth):
            px = x % 12
            if px == 0:
                col = TF.BRICK[1]                          # mullion, shaded side
            elif px == 1:
                col = TF.BRICK[4]                          # mullion, lit (light from the upper left)
            elif y in (4, 13):
                col = TF.BRICK[3] if y == 4 else TF.BRICK[2]   # head rail, transom
            else:
                # night glass: lighter low down (the sky near the horizon), a pale diagonal reflection
                t = (y - 4) / (plinth - 4) + TF.K.bayer(x, y) * 0.35
                col = NGLASS[1] if t > 0.75 else NGLASS[0]
                if 2 <= ((x + y * 0.6 - 3) % 24) < 3.2 and y > 5:
                    col = NGLASS[2] if y % 3 else NGLASS[1]
            c.set(x, y, col)
        c.set(x, plinth, TF.GRAN[5])
        for y in range(plinth + 1, fh - 1):
            c.set(x, y, TF.GRAN[3] if (x + 4 * (y > plinth + 3)) % 16 else TF.GRAN[1])
        c.set(x, fh - 1, TF.W_OUT)
    for _ in range(5):                                     # stars in the panes
        x, y = r.randrange(P_), r.randrange(6, plinth - 2)
        if x % 12 > 1 and y != 13 and c.get(x, y) == NGLASS[0]:
            c.set(x, y, NGLASS[2])
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_]
    return out


TT.WALLS['glass'] = glass_strip


# ---------------------------------------------------------------------------
# decals (all in the brass-and-glass palette, so a cell holding one maps to it cleanly)
def mirror_decal(setting):
    """A standing oval mirror in a brass fork: setting 0 = '/', 1 = '\\' (the glass
    turned to face down-right or down-left). 16x28, foot on the cell's bottom."""
    c = Canvas(16, 28)
    c.ellipse(8, 25, 6, 2.2, SOOT[0])                        # its shadow
    c.ellipse(8, 24, 4.5, 1.6, BRASS[1]); c.hline(5, 23, 6, BRASS[3])
    c.rect(7, 16, 2, 8, BRASS[1]); c.vline(7, 16, 8, BRASS[3])
    sgn = 1 if setting == 0 else -1
    for y in range(0, 20):
        for x in range(16):
            # an oval 13 x 17 sheared by the setting: the glass seen turned
            u = (x - 8) - sgn * (y - 9) * 0.55
            v = (y - 9)
            e = (u / 3.6) ** 2 + (v / 8.2) ** 2
            if e <= 1.0:
                inner = (u / 2.4) ** 2 + (v / 7.0) ** 2
                if inner <= 1.0:
                    lit = (u * -sgn + v * 0.3) < -0.3
                    c.set(x, y, CREAM if lit and inner < 0.5 else GLASS[0] if lit or inner < 0.35 else GLASS[1])
                else:
                    c.set(x, y, BRASS[3] if v < 0 else BRASS[2])
    c.set(8 + sgn * -5, 9, BRASS[0]); c.set(8 - sgn * -5, 9, BRASS[0])      # the fork's pins
    c.outline(X_OUT)
    return c


def cabinet_decal(seed):
    """A card-catalogue cabinet on a marble plinth (the Engine's drawers; it stops a beam)."""
    r = random.Random(seed)
    c = Canvas(16, 28)
    c.ellipse(8, 25, 7, 2.2, SOOT[0])
    c.rect(1, 6, 14, 18, P(4, 3)); c.hline(1, 6, 14, P(4, 5)); c.vline(14, 6, 18, P(4, 2))
    for y in (8, 12, 16, 20):
        for x in (2, 8):
            c.rect(x, y, 5, 3, P(4, 4)); c.set(x + 2, y + 1, BRASS[3])
            if r.random() < 0.3:
                c.set(x + 1, y - 1, P(4, 9))              # a card sticking up
    c.rect(0, 23, 16, 2, P(2, 5))
    c.outline(X_OUT)
    return c


def prism_decal():
    """A glass prism on a fluted brass stand, throwing a fleck of colour."""
    c = Canvas(16, 28)
    c.ellipse(8, 25, 6, 2.2, SOOT[0])
    c.ellipse(8, 24, 4.5, 1.6, BRASS[1]); c.hline(5, 23, 6, BRASS[3])
    c.rect(6, 15, 4, 9, BRASS[2]); c.vline(6, 15, 9, BRASS[3]); c.vline(9, 15, 9, BRASS[1])
    c.rect(4, 13, 8, 2, BRASS[3])
    for y in range(2, 13):                                   # the triangle, apex up
        hw = (y - 2) * 0.55 + 0.5
        for x in range(16):
            if abs(x - 8) <= hw:
                c.set(x, y, CREAM if x < 8 - hw + 1.5 else GLASS[1] if x > 8 + hw - 1.5 else GLASS[0])
    c.set(10, 9, FLAME[0]); c.set(11, 10, P(5, 10)); c.set(9, 11, GLASS[0])
    c.outline(X_OUT)
    return c


def receiver_decal(lit=False):
    """A crystal in a brass bowl on a short column: dark, or burning white."""
    c = Canvas(16, 28)
    c.ellipse(8, 25, 6, 2.2, SOOT[0])
    c.rect(5, 17, 6, 8, BRASS[1]); c.vline(5, 17, 8, BRASS[3]); c.vline(10, 17, 8, BRASS[0])
    c.ellipse(8, 15, 6, 2.5, BRASS[2]); c.ellipse(8, 14.5, 4.5, 1.4, BRASS[0])
    for y in range(3, 15):                                   # the crystal: a long hexagon
        hw = 3.2 - abs(y - 8.5) * 0.45
        for x in range(16):
            if abs(x - 8) <= hw:
                if lit:
                    c.set(x, y, FLAME[2] if abs(x - 8) < hw - 1.2 else FLAME[1])
                else:
                    c.set(x, y, GLASS[1] if x > 8 else SOOT[1] if x > 7 else GLASS[0] if y < 7 else SOOT[1])
    if lit:
        for (x, y) in ((2, 6), (13, 5), (3, 12), (12, 11), (8, 1)):
            c.set(x, y, FLAME[1])
    c.outline(X_OUT)
    return c


def lens_decal(lit=False):
    """The Veil Lantern's great lens in its brass cage, 40x52, standing on the dais:
    rings of glass (a Fresnel lens) behind six cage bars; dark, or burning white-gold."""
    c = Canvas(40, 52)
    cx, cy = 20, 22
    c.ellipse(cx, 48, 17, 4, SOOT[0])                                     # shadow on the dais
    c.ellipse(cx, 46, 15, 3.4, BRASS[1]); c.ellipse(cx, 45.4, 13, 2.4, BRASS[2])   # the cage's foot ring
    for y in range(4, 42):                                                # the lens: an upright oval
        for x in range(40):
            u, v = (x - cx) / 13.0, (y - cy) / 18.0
            e = u * u + v * v
            if e > 1.0:
                continue
            ring = int((e ** 0.5) * 5)                                    # Fresnel rings
            if lit:
                col = FLAME[2] if ring <= 1 else FLAME[1] if ring % 2 == 0 else CREAM
            else:
                shade = (x - cx) * 0.6 + (y - cy) * 0.4
                col = GLASS[0] if ring % 2 == 0 and shade < 0 else GLASS[1] if shade < 4 else SOOT[1]
                if ring == 0 and y < cy:
                    col = CREAM
            c.set(x, y, col)
    for bx in (5, 11, 17, 23, 29, 35):                                    # cage bars over the glass
        top = 6 + abs(bx - cx) // 3
        c.vline(bx, top, 46 - top, BRASS[1])
        c.vline(bx, top, 3, BRASS[3])
    c.ellipse(cx, 4, 10, 2.2, BRASS[2]); c.hline(cx - 9, 3, 18, BRASS[3])   # the cage's crown
    c.hline(cx - 15, 24, 30, BRASS[1]); c.hline(cx - 15, 23, 30, BRASS[3])  # a band round its middle
    if lit:
        for (x, y) in ((1, 10), (38, 12), (2, 32), (37, 30), (20, 0), (8, 2), (32, 3)):
            c.set(x, y, FLAME[1])
    c.outline(X_OUT)
    return c


def deflector_decal():
    """The fixed brass deflector under the oculus, where the dome's light comes down."""
    c = Canvas(16, 28)
    c.ellipse(8, 25, 7, 2.4, SOOT[0])
    c.rect(3, 19, 10, 6, BRASS[1]); c.hline(3, 19, 10, BRASS[3]); c.vline(12, 19, 6, BRASS[0])
    c.ellipse(8, 13, 6, 6, BRASS[2]); c.ellipse(8, 13, 4.5, 4.5, CREAM); c.ellipse(9, 14, 2.5, 2.5, GLASS[0])
    c.outline(X_OUT)
    return c


def column_decal(h=40):
    """A marble column with a brass collar (solid)."""
    c = Canvas(16, h)
    c.ellipse(8, h - 3, 7, 2.4, SOOT[0])
    for y in range(4, h - 4):
        for x in range(3, 13):
            c.set(x, y, P(2, 7) if x < 6 else P(2, 6) if x < 9 else P(2, 5) if x < 11 else P(2, 4))
    c.rect(2, 1, 12, 4, P(2, 6)); c.hline(2, 4, 12, P(2, 4))
    c.rect(2, h - 6, 12, 3, P(2, 5)); c.hline(2, h - 4, 12, P(2, 3))
    c.hline(3, 10, 10, P(2, 11)); c.hline(3, 11, 10, P(2, 9))
    c.outline(P(2, 1))
    return c


def oculus_glow(spec, col, special, xs, ys, bay):
    """A soft pool under the oculus (painted lighter)."""
    cx, cy = spec['puzzle']['src'][:2]
    x0, y0 = C(cx) + 8, C(cy) + 10
    e = np.hypot((xs - x0) / 26.0, (ys - y0) / 16.0)
    m = (e <= 1) & (bay < np.clip((1 - e) * 1.6, 0, 0.8)) & (col != 0)
    col[m] = TF.LIGHT[col[m]]
    special |= e <= 1


def paint_cables(col, special, pts, xs, ys, seed):
    """The Index Engine's dead cables: a bundle of three, dark with a brass glint."""
    for k, off in enumerate((-3, 0, 3)):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L, dx / L
            ax, ay = x0 + nx * off, y0 + ny * off
            t = np.clip(((xs - ax) * dx + (ys - ay) * dy) / (L * L), 0, 1)
            d = np.hypot(xs - (ax + t * dx), ys - (ay + t * dy))
            m = d < 1.3
            col[m] = np.where(d[m] < 0.5, SOOT[0], SOOT[1])
            g = m & (((xs + ys + k * 5) % 11) == 0)
            col[g] = BRASS[2]
            special |= d < 2.2


def glass_decal(seed, w=24, h=12):
    """Broken glass on the floor (from the shelling): glints."""
    r = random.Random(seed)
    c = Canvas(w, h)
    for _ in range(w * h // 14):
        x, y = r.randrange(w), r.randrange(h)
        c.set(x, y, GLASS[0] if r.random() < 0.6 else CREAM)
        if r.random() < 0.4 and x + 1 < w:
            c.set(x + 1, y, GLASS[1])
    return c


# ---------------------------------------------------------------------------
def room(w, h, seed, door, south, puzzle, top=12, **kw):
    """A lantern floor: a rounded marble hall from row `top`, a gated stair north
    (cells door, door+1), the way in at the bottom (south, south+1)."""
    d = dict(w=w, h=h, seed=seed, kind='marble', wall='glass', fh=32,
             floor=[('rrect', C(1.5), C(top), C(w - 1.5), C(h - 0.4), 64),
                    ('rect', C(door), C(top - 1), C(door + 2), C(top + 0.6)),
                    ('rect', C(south), C(h - 2), C(south + 2), C(h))],
             features=[(C(door), 'gate', C(top - 1))],
             doors=[], gate=[(door, top - 2), (door + 1, top - 2)], puzzle=puzzle)
    d.update(kw)
    # (art r3) a dark border band round the hall at the wall, and a compass star inlaid mid-floor
    d['zones'] = [(('rrect', C(1.5), C(top), C(w - 1.5), C(h - 0.4), 64), 'marble_border', seed + 1),
                  (('rrect', C(2.4), C(top + 0.9), C(w - 2.4), C(h - 1.3), 52), 'marble', seed + 2)] + list(d.get('zones', ()))
    cx, cy = kw.pop('compass', (C(w / 2), C((top + h) / 2)))
    d['decals'] = list(d.get('decals', ())) + [(int(cx) - 23, int(cy) - 23, compass_decal(seed))]
    return d


def rooms():
    R = {}
    # Floor 1, the Lens Gallery: one beam, two mirrors (the filed Proctor shows Pell how)
    R['lantern_1'] = room(30, 30, 201, 14, 14, dict(
        src=(3, 25, 'r'), mirrors={'m1': (20, 25, 1), 'm2': (20, 16, 0)}, prisms=[], receivers={'r1': (8, 16)},
        block=[]),
        columns=[(6, 20), (24, 20), (11, 28), (18, 28)],
        cables=[[(C(26.5), C(29)), (C(26.5), C(18)), (C(27.4), C(12.6))]],
        inlays=[('rug', C(15), C(21), C(1.2), C(5), 'rect', 'stripe')],
        glass=[(C(10), C(22)), (C(22), C(13.4))],
        wfeat=[(C(5), 'banner'), (C(9), 'window_moon'), (C(19), 'window_moon'), (C(24), 'banner')])
    # Floor 2, the Prism Hall: a prism splits the beam to two receivers. Four mirrors, laid out by a
    # search (veil-mire r2) so that no single turn from the start lights more: trying each mirror in turn fails
    R['lantern_2'] = room(30, 30, 203, 14, 14, dict(
        src=(26, 26, 'l'), mirrors={'m1': (4, 18, 0), 'm2': (18, 18, 1), 'm3': (8, 26, 0), 'm4': (18, 13, 0)}, prisms=[(8, 18)],
        receivers={'r1': (22, 13), 'r2': (4, 13)}, block=[(4, 19)]),
        columns=[(4, 19), (12, 22), (18, 22), (26, 21)],
        cables=[[(C(2.6), C(29)), (C(2.6), C(22)), (C(1.8), C(13))], [(C(27.4), C(29)), (C(27.6), C(16))]],
        inlays=[('compass', C(15), C(21), 22)],
        glass=[(C(16), C(14)), (C(6), C(24)), (C(23), C(23))],
        wfeat=[(C(6), 'window_moon'), (C(10), 'banner'), (C(19), 'banner'), (C(23), 'window_moon')])
    # Floor 3, the Catalogue Stair: two prisms, a column that eats a branch
    R['lantern_3'] = room(30, 28, 205, 16, 14, dict(
        src=(3, 24, 'r'), mirrors={'m1': (9, 24, 1), 'm2': (20, 14, 1), 'm3': (4, 18, 1)},
        prisms=[(9, 18), (20, 18)], receivers={'r1': (4, 13), 'r2': (25, 14)}, block=[(14, 14), (4, 19)]),
        columns=[(14, 14), (4, 19), (25, 22)],
        cables=[[(C(27.2), C(27)), (C(27.2), C(17)), (C(23), C(12.8))]],
        inlays=[('rug', C(15), C(21), C(5), C(1.2), 'rect', 'stripe')],
        glass=[(C(12), C(16)), (C(17), C(23))],
        wfeat=[(C(7), 'window_moon'), (C(11), 'banner'), (C(21), 'banner'), (C(24), 'window_moon')])
    # Floor 4, the Four Lights: one beam from the oculus, three prisms, four receivers at once.
    # (Ch6 play r2: the old symmetric floor fell to flip-keep-or-undo.) Now the north-west crystal is lit
    # as you arrive, and the way to the other two runs through the mirror that lights it: turn ma and it
    # goes dark (2 -> 1), turn mb and nothing new lights (-> 2), and only then does mc light the last two
    # (-> 4). md, at the top of that path, is already right (a decoy). No single flip from the start helps.
    R['lantern_4'] = room(28, 30, 207, 9, 13, dict(
        src=(14, 12, 'd'), mirrors={'ma': (4, 15, 1), 'mb': (4, 16, 0), 'mc': (8, 22, 0), 'md': (8, 13, 1)},
        prisms=[(14, 15), (8, 16), (12, 22)],
        receivers={'ra': (4, 13), 'rb': (24, 15), 'rc': (12, 19), 'rd': (12, 24)},
        block=[(6, 14), (22, 14), (11, 21), (17, 21)]),
        columns=[(6, 14), (22, 14), (11, 21), (17, 21)],
        cables=[[(C(1.8), C(28)), (C(2.4), C(16)), (C(5), C(12.6))], [(C(26.2), C(28)), (C(25.6), C(16)), (C(23), C(12.6))]],
        glass=[(C(8), C(25)), (C(19), C(18))],
        wfeat=[(C(4), 'window_moon'), (C(13), 'banner'), (C(17), 'window_moon'), (C(22), 'banner')])
    # The lantern room: the great lens in its cage, the Engine's cables coming up through the floor
    R['lantern_top'] = dict(
        # h 30 with the room in rows 8-29: rows 0-7 are never on screen and hold the lit lens's cells
        w=20, h=30, seed=209, kind='marble', wall='glass',
        floor=[('ell', C(10), C(22.5), C(8.5), C(6)), ('rect', C(9), C(27), C(11), C(30))],
        features=[(C(3.5), 'window_moon'), (C(7.5), 'window_moon'), (C(12), 'window_moon'), (C(15.5), 'window_moon')],
        decals=[(C(10) - 22, C(19.6) - 18, TT.dais_decal())],
        block=[(C(9), C(19), C(11), C(20.6))],
        cables=[[(C(3), C(25)), (C(7), C(22)), (C(9.4), C(21))], [(C(17), C(25)), (C(13), C(22)), (C(10.6), C(21))]],
        glass=[(C(5), C(24)), (C(13), C(26))],
        lens=(C(10), C(20.4)),
    )
    for k, v in R.items():
        if 'wfeat' in v:
            v['features'] = list(v['features']) + list(v.pop('wfeat'))
    for k, v in R.items():           # (towers r1) the glass wall is the window: no barred windows in it
        v['features'] = [f for f in v['features'] if f[1] != 'window_moon']
    return R


# ---------------------------------------------------------------------------
CUSTOM = {'puzzle', 'columns', 'cables', 'glass', 'gate', 'lens'}
_ORIG_PAINT = TF.paint_room


def paint_lantern(spec, sel=None):
    """Paint a lantern floor; sel: {toggle: 0/1} overriding the base state
    (mirrors at their default setting, receivers dark, gate shut)."""
    sel = sel or {}
    sp = {k: v for k, v in spec.items() if k not in CUSTOM}
    if spec.get('gate') and sel.get('gate'):
        sp['features'] = [(f[0], 'gate_open', f[2]) if f[1] == 'gate' else f for f in sp['features']]
    r = _ORIG_PAINT(sp)
    col, walk = r['col'], r['walk']
    Hh, W = col.shape
    xs, ys = grid(Hh, W)
    bay = bayer_grid(Hh, W)
    special = ~r['plain']
    pz = spec.get('puzzle')
    decals = []
    for pts in spec.get('cables', ()):
        paint_cables(col, special, pts, xs, ys, spec['seed'])
    for (x0, y0) in spec.get('glass', ()):
        decals.append((x0 - 12, y0 - 6, glass_decal(x0 * 3 + y0)))
    solid = []
    if spec.get('lens'):
        lx, ly = spec['lens']
        lc = lens_decal(bool(sel.get('lens')))
        decals.append((lx - lc.w // 2, ly - lc.h + 6, lc))
    if pz:
        oculus_glow(spec, col, special, xs, ys, bay)
        sx, sy = pz['src'][:2]
        decals.append((C(sx), C(sy) - 12, deflector_decal())); solid.append((sx, sy))
        for n, (mx, my, dflt) in pz['mirrors'].items():
            decals.append((C(mx), C(my) - 12, mirror_decal(sel.get(n, dflt)))); solid.append((mx, my))
        for (px, py) in pz['prisms']:
            decals.append((C(px), C(py) - 12, prism_decal())); solid.append((px, py))
        for n, (rx, ry) in pz['receivers'].items():
            decals.append((C(rx), C(ry) - 12, receiver_decal(bool(sel.get(n))))); solid.append((rx, ry))
    for (cx, cy) in spec.get('columns', ()):
        if pz and (cx, cy) in {tuple(b) for b in pz.get('block', ())}:
            decals.append((C(cx), C(cy) - 12, cabinet_decal(cx * 7 + cy)))
        else:
            decals.append((C(cx), C(cy) - 24, column_decal()))
        solid.append((cx, cy))
    for (x0, y0, cv) in sorted(decals, key=lambda d: d[1]):
        a = np.array(cv.px, dtype=np.int32)
        y1, x1 = min(Hh, y0 + a.shape[0]), min(W, x0 + a.shape[1])
        ya, xa = max(0, y0), max(0, x0)
        sub = a[ya - y0:y1 - y0, xa - x0:x1 - x0]
        m = (sub % 16) != 0
        col[ya:y1, xa:x1][m] = sub[m]
        special[ya:y1, xa:x1] |= m
    for (cx, cy) in solid:
        walk[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = False
    r['col'], r['walk'] = col, walk
    r['plain'] = r['plain'] & ~special
    return r


def toggles(spec):
    """(name, base value) of every toggle on a floor."""
    pz = spec.get('puzzle')
    if not pz:
        return [('lens', 0)] if spec.get('lens') else []
    t = [(n, v[2]) for n, v in sorted(pz['mirrors'].items())]
    t += [(n, 0) for n in sorted(pz['receivers'])]
    t.append(('gate', 0))
    return t


ALTS = {}                 # room -> group (toggle + value) -> [(x, y)] cells that change


def room_cells(name, spec):
    """The kit's room cells with paint_lantern, plus both states of every toggle's cells."""
    saved = TF.paint_room
    TF.paint_room = paint_lantern
    try:
        rows, cells = _BASE_CELLS(name, dict(spec))
    finally:
        TF.paint_room = saved
    gate = set(map(tuple, spec.get('gate', ())))
    for t, base in toggles(spec):
        ra = {v: paint_lantern(spec, {t: v}) for v in (0, 1)}
        diff = []
        for cy in range(spec['h']):
            for cx in range(spec['w']):
                sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
                if not (ra[0]['col'][sl] == ra[1]['col'][sl]).all() or (t == 'gate' and (cx, cy) in gate):
                    diff.append((cx, cy))
        for v in (0, 1):
            for (cx, cy) in diff:
                sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
                cv = Canvas(16, 16)
                cv.px = ra[v]['col'][sl].tolist()
                if t == 'gate' and (cx, cy) in gate:
                    attr = TF.DOOR if v else TF.SOLID
                else:
                    blocked = 1.0 - ra[v]['walk'][sl].mean()
                    low = 1.0 - ra[v]['walk'][cy * 16 + 6:cy * 16 + 16, cx * 16:cx * 16 + 16].mean()
                    attr = TF.SOLID if (blocked > 0.45 or low > 0.3) else 0
                cells[f'{name}_{t}{v}_{cx}_{cy}'] = (cv, attr)
            ALTS.setdefault(name, {})[f'{t}{v}'] = diff
    return rows, cells


_BASE_CELLS = TF.room_cells

ROOM_SETS = {                         # two floors to a tileset: the banks are nearly all spoken for
    'lantern_lo': ('lantern_1', 'lantern_2'),
    'lantern_hi': ('lantern_3', 'lantern_4'),
    'lantern_lamp': ('lantern_top',),
}
PROPS = {k: set() for k in ROOM_SETS}


def build_lantern(name, outdir=None):
    """Build one Veil Lantern tileset with the fort kit under this file's rooms and dressing."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells)
    TF.PALS = DRESS['lantern']
    TF.DARK, TF.LIGHT = TF._shift_maps()
    saved_ws = TF.wall_strip
    TF.wall_strip = TT._wall_strip_z(saved_ws)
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
                data[rn + ':puzzle'] = specs[rn].get('puzzle', {})
                data[rn + ':gate'] = specs[rn].get('gate', [])
                sp = specs[rn]
                xs, ys = grid(sp['h'] * 16, sp['w'] * 16)
                F = np.zeros(xs.shape, bool)
                for sh in sp['floor']:
                    F |= TF.shape_mask(sh, xs, ys)
                data[rn + ':beamfloor'] = [(cx, cy) for cy in range(sp['h']) for cx in range(sp['w'])
                                           if F[cy * 16 + 8, cx * 16 + 8]]
            json.dump(data, open(path, 'w'), indent=0)
        return ts
    finally:
        TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells = saved
        TF.wall_strip = saved_ws


if __name__ == '__main__':
    TF.wall_strip = TT._wall_strip_z(TF.wall_strip)
    # preview: python3 tools/art/ts_tower_lantern.py [room] -> /tmp/lantern_<room>.png
    from PIL import Image
    TF.PALS = DRESS['lantern']
    TF.DARK, TF.LIGHT = TF._shift_maps()
    specs = rooms()
    for rn in (sys.argv[1:] or list(specs)):
        r = paint_lantern(specs[rn])
        pal = [c for p in TF.PALS for c in p]
        col = r['col']
        rgb = np.zeros(col.shape + (3,), np.uint8)
        for i in np.unique(col):
            if i >= 16 and (i - 16) < len(pal):
                rgb[col == i] = pal[i - 16]
        for cy in range(specs[rn]['h']):
            for cx in range(specs[rn]['w']):
                wsl = r['walk'][cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16]
                low = 1.0 - r['walk'][cy * 16 + 6:cy * 16 + 16, cx * 16:cx * 16 + 16].mean()
                if not (1.0 - wsl.mean() > 0.45 or low > 0.3):
                    rgb[cy * 16 + 7:cy * 16 + 9, cx * 16 + 7:cx * 16 + 9] = (255, 255, 0)
        Image.fromarray(rgb).resize((rgb.shape[1] * 2, rgb.shape[0] * 2), Image.NEAREST).save(f'/tmp/lantern_{rn}.png')
        print(rn)
