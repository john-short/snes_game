"""The Seabed Gate (Chapter 7): the deep basin under Brindle, the Drowned Stair,
the Clockwright causeway and the sluice halls.

The Mire kit (ts_tower_mire: water floor, islands from shapes, walks laid as
slabs across their line, sunken runs that rise) re-dressed: the water is the
held-back sea, clear and green-blue over pale silt; the islands are smooth
Clockwright stone (its own zone texture, swapped in for the Mire's peat while
these tilesets build); the walks are grey stone slabs.

What this file adds:
  - DRESS 'gate' (and 'gate_cave' for gull_4: wet black rock, old tide marks).
  - 'clockstone' zone texture: pale stone, soft veins, silt in the pores, no
    16 px joints (a joint grid reads as graph paper).
  - two-way runs ('sluice'): a group's slabs can sink again. room_cells writes
    each group's risen cells (`<g>1`) and sunken cells (`<g>0`), and cells two
    groups share get a variant for every risen set (`mix_<set>`, `mix_` for none).
    tools/maps/ch7.py writes `tw_<room>_sync`, which copies the state the
    group flags (`G7_<ROOM>_<G>`) ask for.
  - decals: sluice levers, the Meridian's hull (a picture across cells), glass
    dome ribs.
Layout goes to build/gfx/gate_rooms.json.
"""
import itertools
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas  # noqa: E402
import artkit as K  # noqa: E402
import ts_fort as TF  # noqa: E402
import ts_tower as TT  # noqa: E402
import ts_tower_mire as M  # noqa: E402

ROOMS_JSON = 'gate_rooms.json'
C = TF.C
P = TF.P
H = TT.H
B = M.B
BW = 30

DRESS = {
    'gate': [
        # 1 ground: outline, mortar, Clockwright stone (5, pale blue-grey), verdigris (3),
        #   held water + glint, deep water, silt, shell
        H('#060a0c', '#18222a', '#3a4650', '#56646c', '#728088', '#909ea2', '#b0bcbc', '#3a6a5e',
          '#4e8a76', '#76ae96', '#1e4a50', '#3a7a7c', '#102c34', '#2e5c5c', '#dce6dc'),
        # (towers r1 / Ch7 art: held water calmer and greyer, saturation ~0.45 not 0.65, as the battle;
        #  glint + silt flecks kept close to the water so the bay reads as water, not a starfield)
        # 2 wall: Clockwright ashlar (6), glass panes (5, sea green behind), mortar, verdigris (2)
        H('#06080a', '#182028', '#2e3a44', '#46545e', '#64727a', '#8694a0', '#aab8c0', '#0c2a30',
          '#14424a', '#1e5c62', '#2e7a7c', '#6ac2c0', '#101820', '#3a6a5e', '#76ae96'),
        TF.PALS[2],
        # 4 slabs: grey stone walk slabs, iron, rust, weed, pale
        H('#0a0c0e', '#1c2024', '#30363c', '#464e54', '#5e666c', '#787f84', '#949a9c', '#6e7470',
          '#9aa09a', '#c4c8c0', '#241e1a', '#4a3424', '#2a3a2a', '#4a6a44', '#e4e8e0'),
        TF.PALS[4],
        # 6 cloth: Admiralty navy (4), brass (2), red (3), sailcloth (3), grey (2)
        H('#06080e', '#101c34', '#1c2e50', '#2c446e', '#43608e', '#a88a3a', '#e0c46a', '#4a1414',
          '#7a2020', '#ac3628', '#8a8270', '#c8bea8', '#ece4d0', '#38403c', '#68706a'),
    ],
    'gate_cave': [
        # 1 ground: black wet rock (5), weed (3), drained pools + glint, deep, silt, tide-white
        H('#040506', '#121416', '#1c1f22', '#2a2e32', '#3a3f44', '#4c5258', '#60666c', '#22301e',
          '#34482a', '#4a6236', '#0e2a30', '#22545a', '#061418', '#1e3a3c', '#c8ccc0'),
        H('#040506', '#101214', '#1c1f22', '#2a2e32', '#3a3f44', '#4c5258', '#60666c', '#1a1a14',
          '#2a2a20', '#3c3c2e', '#545444', '#c8ccc0', '#0c0e10', '#22301e', '#34482a'),
        TF.PALS[2],
        H('#0a0c0e', '#1c2024', '#30363c', '#464e54', '#5e666c', '#787f84', '#949a9c', '#6e7470',
          '#9aa09a', '#c4c8c0', '#241e1a', '#4a3424', '#2a3a2a', '#4a6a44', '#e4e8e0'),
        TF.PALS[4],
        H('#06080e', '#101c34', '#1c2e50', '#2c446e', '#43608e', '#a88a3a', '#e0c46a', '#4a1414',
          '#7a2020', '#ac3628', '#8a8270', '#c8bea8', '#ece4d0', '#38403c', '#68706a'),
    ],
}
# the Meridian (gate_ship): slot 4 is the deck's oak (Admiralty-kept, salt-greyed at the edges) instead of slabs
DRESS['gate_ship'] = list(DRESS['gate'])
# (towers r1 / Ch7 art review: the warm-wood ramp of the style guide, mean saturation about 0.35, not 0.6)
DRESS['gate_ship'][3] = H('#0c0806', '#2a1c14', '#3e2c20', '#5a4230', '#765a40', '#927454', '#ae9070', '#6e665a',
                          '#9a9080', '#c4bca8', '#241e1a', '#4a3424', '#2a3a2a', '#4a6a44', '#e4e8e0')

G_OUT = M.G_OUT
STONE = M.PEAT                     # the same ground slots, read as stone under this dress
VERD = M.MOSSP


def clockstone_tex(seed):
    """Smooth Clockwright stone: soft clouding, a hair vein on some cells, silt
    in a few pores. No joints."""
    n = K.tex(16, 16, [STONE[1], STONE[2], STONE[2], STONE[3], STONE[3]], scale=5, seed=seed % 50, contrast=0.55)
    r = random.Random(seed)
    if seed % 3 == 0:
        x, y = r.randrange(16), r.randrange(16)
        for i in range(6):
            n.set(x % 16, y % 16, STONE[1])
            x += 1; y += r.choice((0, 0, 1))
    for _ in range(2):
        n.set(r.randrange(16), r.randrange(16), STONE[1])
    if seed % 5 == 0:
        n.set(r.randrange(16), r.randrange(16), VERD[1])
    return n


def lever_decal(on=False):
    """A sluice lever: an iron post with a brass handle, thrown up (on) or down."""
    c = Canvas(16, 28)
    c.ellipse(8, 25, 6, 2.2, M.G_OUT)
    c.rect(6, 12, 4, 13, TF.WOOD[1] if hasattr(TF, 'WOOD') else STONE[1])
    c.vline(6, 12, 13, STONE[4])
    c.ellipse(8, 12, 4, 2, STONE[3])
    if on:
        c.line(8, 12, 13, 2, TF.GOLD[0]); c.line(9, 12, 14, 2, TF.GOLD[1])
        c.ellipse(14, 2, 1.5, 1.5, TF.GOLD[1])
    else:
        c.line(8, 12, 3, 20, TF.GOLD[0]); c.line(9, 12, 4, 20, TF.GOLD[1])
        c.ellipse(3, 20, 1.5, 1.5, TF.GOLD[1])
    c.outline(M.G_OUT)
    return c


def hull_decal(w, h, seed):
    """The Meridian lying on her side in the held water, seen from above and the
    south: a long curved flank (planks following the curve), the black-and-white
    gun streak with closed ports, copper sheathing gone green at the turn of the
    bilge, a bow that sweeps up off the west end, weed and a wet line where she
    meets the water."""
    c = Canvas(w, h)
    r = random.Random(seed)
    import math
    for x in range(w):
        u = x / (w - 1)
        # the deck edge: low at the bow (west), rising aft; the bow curls in
        top = int(h * (0.10 + 0.22 * (1 - u) ** 3))
        bot = int(h * (0.86 - 0.08 * math.sin(u * math.pi)))      # the waterline bows outward
        if u < 0.12:                                               # the bow: the flank closes
            k = (0.12 - u) / 0.12
            top += int(k * k * h * 0.30)
            bot -= int(k * h * 0.12)
        for y in range(top, bot):
            v = (y - top) / max(1, bot - top)
            sag = int(3 * math.sin(u * math.pi))                   # planks follow the curve
            yy = y - sag
            if v < 0.06:
                col = STONE[4]                                     # the rail, lit
            elif v < 0.42:
                col = STONE[0] if (yy // 3) % 2 else STONE[1]      # tarred planking
                if 0.24 < v < 0.32:
                    col = STONE[4] if v < 0.29 else STONE[3]       # the gun streak
            elif v < 0.66:
                col = STONE[1] if (yy // 3) % 2 else STONE[0]
            elif v < 0.9:
                col = VERD[1] if (x * 3 + yy * 5) % 7 else VERD[2]   # sheathing, green
                if (x + (yy // 2) * 4) % 8 == 0:
                    col = VERD[0]                                  # sheet seams, staggered
            else:
                col = VERD[0] if r.random() < 0.7 else STONE[0]    # weed at the waterline
            c.set(x, y, col)
        c.set(x, bot, G_OUT)                                       # wet line
        if bot + 1 < h and r.random() < 0.5:
            c.set(x, bot + 1, STONE[4])                            # a glint where she meets the water
    for k in range(4):                                             # gun ports, lids shut
        u = 0.3 + 0.17 * k
        px = int(w * u) - 5
        top = int(h * (0.10 + 0.22 * (1 - u) ** 3))
        bot = int(h * (0.86 - 0.08 * math.sin(u * math.pi)))
        py = top + int((bot - top) * 0.33) - int(3 * math.sin(u * math.pi))
        c.rect(px, py, 9, 6, G_OUT)
        c.rect(px + 1, py + 1, 7, 4, STONE[1])
        c.hline(px + 1, py + 1, 7, STONE[3])
    for _ in range(w // 4):                                        # weed trailing down into the water
        x = r.randrange(int(w * 0.14), w)
        bot = int(h * (0.86 - 0.08 * math.sin(x / (w - 1) * math.pi)))
        for i in range(r.randrange(2, 5)):
            if bot - i > 0:
                c.set(x + (i % 2), bot - i, VERD[0])
    c.outline(G_OUT)
    return c


# ---------------------------------------------------------------------------
# Ch7 art (style guide): the Gate's own walls. Clockwright halls are ashlar with tall sea panes holding back
# the sea (verdigris glazing bars, the green-blue water behind, as the seabed battle backdrop); gull_4 is
# wet black rock with the old tide marks far up it. Wall kinds 'seapane' and 'tiderock' (ts_tower.WALLS,
# installed by build_gate). Periods of 48/64 px keep the faces cheap: gate_lo and gate_hi run near 1,024 tiles.
def seapane_strip(w, seed, fh):
    P_ = 48
    r = random.Random(seed + 19)
    c = TF._Wrap(P_, fh)
    GL = TF.BRICK                       # [deep sea .. light] glass slots of the gate wall palette
    VG = TF.WMOSS                       # verdigris [dark, light]
    base = fh - 9
    for x in range(P_):
        c.set(x, 0, TF.GRAN[5]); c.set(x, 1, TF.GRAN[4]); c.set(x, 2, TF.GRAN[2]); c.set(x, 3, TF.W_OUT)
        px = x % 16
        for y in range(4, base):
            if px in (0, 1, 2, 13, 14, 15):                       # ashlar pier between panes
                blk = ((y - 4) % 7 == 0) or ((x + 8 * (((y - 4) // 7) % 2)) % 16 == 0)
                col = TF.WMORT if blk else TF.GRAN[3] if px in (0, 1) else TF.GRAN[2]
            elif px == 3:
                col = VG[1]                                       # frame, lit side
            elif px == 12:
                col = VG[0]
            elif y < 7 and (px - 7.5) ** 2 / 20 + (7 - y) ** 2 / 9 > 1:
                col = TF.GRAN[3]                                  # the pane's rounded head
            elif y in (7, 15, 23) or px == 8:
                col = VG[0]                                       # glazing bars
            else:
                t = (y - 4) / max(1, base - 4) + TF.K.bayer(x, y) * 0.3
                col = GL[3] if t < 0.3 else GL[2] if t < 0.7 else GL[1]
                if (x * 3 + y * 5 + seed) % 29 == 0:
                    col = GL[4]                                   # a fleck of light in the sea
            c.set(x, y, col)
        for y in range(base, fh - 1):                             # the sill and wet plinth, tide-stained
            col = TF.GRAN[4] if y == base else TF.GRAN[1] if (x + y) % 5 else TF.GRAN[0]
            if y == base + 3 and r.random() < 0.6:
                col = VG[0]
            c.set(x, y, col)
        c.set(x, fh - 1, TF.W_OUT)
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_] or TF.GRAN[2]
    return out


def tiderock_strip(w, seed, fh):
    """gull_4: black wet rock in rough ledges, a pale tide line high up, weed below it, dripping."""
    P_ = 64
    r = random.Random(seed + 23)
    c = TF._Wrap(P_, fh)
    ledges = [r.randrange(6, 12), r.randrange(16, 22)]
    tide = 9
    for x in range(P_):
        c.set(x, 0, TF.GRAN[3]); c.set(x, 1, TF.GRAN[2]); c.set(x, 2, TF.W_OUT)
        for y in range(3, fh - 1):
            n = (math.sin(x * 0.7 + y * 0.3 + seed) + math.sin(x * 0.23 - y * 0.9)) * 0.5
            n2 = (math.sin(x * 0.7 + (y - 1) * 0.3 + seed) + math.sin(x * 0.23 - (y - 1) * 0.9)) * 0.5
            col = TF.GRAN[1] if n < -0.45 else TF.GRAN[2] if n < 0.05 else TF.GRAN[3]
            if n > 0.05 and n - n2 > 0.12:
                col = TF.GRAN[4]                                  # the lit top of a rock lump (key light above)
            if any(y == l + int(2 * math.sin(x / 7 + l)) for l in ledges):
                col = TF.GRAN[4]                                  # a ledge catching the light
            elif any(y == l + 1 + int(2 * math.sin(x / 7 + l)) for l in ledges):
                col = TF.W_OUT
            if y == tide:
                col = TF.BRICK[4] if x % 4 else TF.BRICK[3]       # the old tide line
            elif y > tide and y < tide + 4 and (x * 7 + y) % 5 < 2:
                col = TF.WMOSS[(x + y) % 2]                       # weed hanging under it
            c.set(x, y, col)
        if r.random() < 0.15:
            for k in range(r.randrange(2, 6)):
                c.set(x, tide + 4 + k, TF.BRICK[2])               # a wet streak
        c.set(x, fh - 1, TF.W_OUT)
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_] or TF.GRAN[2]
    return out


TT.WALLS['seapane'] = seapane_strip
TT.WALLS['tiderock'] = tiderock_strip


# ---------------------------------------------------------------------------
def deck_tex(seed):
    """The Meridian's deck: 4 px strakes running fore and aft, a butt joint in only some rows so the
    planks read 32 px and longer, seams a step darker than the wood (no outline ink)."""
    WD = TF.WOOD
    c = Canvas(16, 16)
    rr = random.Random(seed)
    for row in range(4):
        y0 = row * 4
        tone = rr.choice((2, 3, 3, 4, 4))
        for y in range(y0, y0 + 4):
            for x in range(16):
                c.set(x, y, WD[tone + (1 if y == y0 + 1 and tone < 5 else 0)])
        for x in range(16):
            c.set(x, y0 + 3, WD[max(0, tone - 2)])          # the seam: darker wood, not outline ink
        if rr.random() < 0.5:
            c.vline(rr.randrange(16), y0, 3, WD[max(0, tone - 2)])
    return c


def hatch_piece():
    """A hatch coaming on deck: a raised oak frame round a dark grating."""
    import fort_dress as D
    WD = TF.WOOD
    cv = Canvas(30, 18)
    cv.rect(0, 0, 30, 18, WD[2]); cv.rect(0, 0, 30, 2, WD[4]); cv.rect(0, 16, 30, 2, WD[1])
    cv.rect(3, 3, 24, 11, TF.D_OUT)
    for x in range(4, 27, 3):
        cv.vline(x, 3, 11, WD[1])
    for y in range(5, 14, 3):
        cv.hline(3, y, 24, WD[1])
    return D.Piece(cv, flat=True, block=(0, 0, 30, 18))   # solid: the grate is read like a sign, from beside it


def wheel_piece():
    """The ship's wheel on its pedestal, seen from above and astern."""
    import fort_dress as D
    WD = TF.WOOD
    cv = Canvas(22, 22)
    for a in range(0, 360, 6):
        x = 11 + 8 * math.cos(math.radians(a)); y = 9 + 7 * math.sin(math.radians(a))
        cv.set(int(round(x)), int(round(y)), WD[4] if y < 9 else WD[2])
    for a in range(0, 360, 45):
        for r_ in range(2, 11):
            x = 11 + r_ * math.cos(math.radians(a)); y = 9 + r_ * 0.87 * math.sin(math.radians(a))
            cv.set(int(round(x)), int(round(y)), WD[3] if r_ < 9 else WD[5])
    cv.rect(10, 8, 3, 3, WD[5])
    cv.rect(9, 15, 5, 6, WD[2]); cv.vline(9, 15, 6, WD[3])
    return D.Piece(cv, flat=True)


def clock_gate_face(seed):
    """The way down into the Deep Clock (gate_mouth's north wall): a 48 px Clockwright arch of
    dressed voussoirs, a geared ring for a keystone, the sea-green light of the Gate in the
    opening. Wall palette (2) only."""
    Q = lambda k: TF.P(2, k)
    c = Canvas(48, 32)
    cx = 23.5
    for y in range(32):
        for x in range(48):
            d = math.hypot((x - cx) / 22, (y - 14) / 14) if y < 14 else abs(x - cx) / 22
            di = math.hypot((x - cx) / 14, (y - 15) / 10) if y < 15 else abs(x - cx) / 14
            if di < 1:                                            # the opening: the Gate's light
                t = (y - 5) / 27
                k = 12 if t > 0.85 else 11 if t > 0.6 else 10 if t > 0.35 else 9
                if TF.K.bayer(x, y) < (t * 4) % 1 * 0.5:
                    k = min(12, k + 1)
                c.set(x, y, Q(k))
            elif d < 1:                                           # dressed voussoirs, lit upper left
                ang = math.atan2(y - 14, x - cx)
                joint = y < 14 and abs(((ang / math.pi * 9) % 1) - 0.5) > 0.45
                c.set(x, y, Q(2) if joint else Q(7) if x < cx - 12 and y < 20 else Q(4) if x > cx + 12 else Q(6))
                if y >= 14 and (y % 6 == 0):
                    c.set(x, y, Q(2))
    for a in range(0, 360, 10):                                     # the geared keystone ring
        x = cx + 5 * math.cos(math.radians(a)); y = 4 + 4 * math.sin(math.radians(a))
        c.set(int(round(x)), int(round(y)), Q(15) if y < 4 else Q(14))
        if a % 30 == 0:
            c.set(int(round(cx + 6.5 * math.cos(math.radians(a)))), int(round(4 + 5.2 * math.sin(math.radians(a)))), Q(14))
    c.set(int(cx), 4, Q(15)); c.set(int(cx) + 1, 4, Q(15))
    return c


TF.FEATURES['clock_gate'] = clock_gate_face


def campfire_piece(seed=0):
    """The camp's fire at the Gate's mouth: crossed driftwood, flames (palette 5's cycled flame
    slots, so it flickers), embers spilling, a ring of stones. Palette 5 only."""
    import fort_dress as D
    cv = Canvas(26, 22)
    r = random.Random(seed)
    for a in range(0, 360, 30):                                     # the stone ring (powder greys)
        x = 13 + 11 * math.cos(math.radians(a)); y = 15 + 5 * math.sin(math.radians(a))
        cv.rect(int(x) - 1, int(y) - 1, 3, 2, TF.POWDER[1] if y < 15 else TF.POWDER[0])
    cv.line(5, 17, 20, 12, TF.BRASS[0]); cv.line(5, 16, 20, 11, TF.BRASS[1])
    cv.line(6, 11, 21, 17, TF.BRASS[0]); cv.line(6, 10, 21, 16, TF.BRASS[1])
    for y in range(2, 15):
        w = int((15 - y) * 0.45) + (1 if y > 9 else 0)
        for x in range(13 - w, 14 + w):
            if r.random() < 0.85:
                cv.set(x, y, TF.FLAME[min(2, max(0, (y - 2) // 4 + r.randrange(-1, 2)))])
    for (x, y) in ((8, 14), (17, 15), (11, 16), (15, 13), (19, 14)):
        cv.set(x, y, TF.EMBER)
    return D.Piece(cv, flat=True)


def bedroll_piece(seed=0, red=False):
    """A rolled-out bedroll: navy or red blanket, the sailcloth pillow end. Palette 6 only."""
    import fort_dress as D
    NV = TF.NAVY
    cv = Canvas(14, 26)
    body = [NV[1], NV[2], NV[3]]
    for y in range(4, 26):
        for x in range(1, 13):
            cv.set(x, y, body[2] if x < 4 else body[1] if x < 10 else body[0])
    for y in range(10, 26, 5):
        cv.hline(1, y, 12, body[0])
    for y in range(0, 5):                                            # the pillow end: sailcloth
        for x in range(2, 12):
            cv.set(x, y, TF.C_OUT if y == 4 else TF.P(6, 12 if x > 4 else 11))
    return D.Piece(cv, flat=True, out=TF.C_OUT)


def _piece(name, seed=0):
    """Dress pieces for the Meridian and the camp (fort_dress, flipped where a ship needs it)."""
    import fort_dress as D
    if name == 'cannon_n':                      # run out through the north rail: muzzle up
        pc = D.cannon('s', seed)
        t = Canvas(pc.cv.w, pc.cv.h)
        for y in range(pc.cv.h):
            for x in range(pc.cv.w):
                t.set(x, pc.cv.h - 1 - y, pc.cv.get(x, y))
        return D.Piece(t, block=(2, 1, 20, 24), sh=3, outline=False)
    if name == 'shot':
        return D.shot_pile(4, seed)
    if name == 'barrel':
        return D.barrel(seed, powder=True)
    if name == 'coil':
        cv = Canvas(16, 12)
        D.coil(cv, 8, 6, 5)
        return D.Piece(cv, flat=True)
    if name == 'grating':
        return hatch_piece()
    if name == 'wheel':
        return wheel_piece()
    if name == 'fire':
        return campfire_piece(seed)
    if name == 'bedroll':
        return bedroll_piece(seed)
    if name == 'kit':
        return D.kitbag(seed)
    if name == 'lamp':
        return TT.lamp_decal('mire')
    raise KeyError(name)


def _dressed(items):
    return [(x, y, _piece(nm, i)) for i, (x, y, nm) in enumerate(items)]


def _hull(x0, x1, cy, hw, step=2):
    """A hull outline as a pixel polygon: half-width hw(x) for x from x0 to x1 (towers r1)."""
    xs = list(range(int(x0), int(x1) + 1, step))
    top = [(x, cy - hw(x)) for x in xs]
    bot = [(x, cy + hw(x)) for x in reversed(xs)]
    return ('poly', top + bot)


def rooms():
    R = {}
    # ---- gull_4: under the Depths, newly drained (the old tide marks far up the walls) ----
    R['gull_4'] = dict(
        w=36, h=32, seed=701, kind='bog', wall='tiderock', clock=False,   # wet rock, not Clockwright work
        floor=[('rrect', C(1.5), C(9), C(34.5), C(31), 80), ('rect', C(16), C(7), C(19), C(10)),
               ('rect', C(16), C(30), C(19), C(32))],
        land=[('ell', C(17.5), C(11.5), C(5), C(2.6)), ('rect', C(16), C(7), C(19), C(11)),
              ('rect', C(16), C(27), C(19), C(32)),
              ('ell', C(9), C(17), C(4.4), C(2.6)), ('ell', C(25), C(18.5), C(4.6), C(2.8)),
              ('ell', C(17.5), C(25), C(5.4), C(2.8))],
        boards=[(B((14, 13.4), (11, 15)), BW), (B((21, 13.6), (23.4, 16.2)), BW),
                (B((10.6, 19.2), (13.8, 23)), BW), (B((24.6, 21), (21.6, 22.8)), BW)],
        drowned=[(C(6), C(27)), (C(30), C(27))],
        features=[(C(16.5), 'arch', C(9))],
        doors=[(17, 8), (18, 8)],
    )
    # ---- the Drowned Stair: down under a dome of held-back sea ----
    R['gate_stair'] = dict(
        w=28, h=40, seed=703, kind='bog', wall='seapane',
        floor=[('rrect', C(1.5), C(9), C(26.5), C(39), 96), ('rect', C(12), C(38), C(16), C(40))],
        land=[('rect', C(12), C(9), C(16), C(14)), ('ell', C(14), C(14.5), C(4.5), C(2)),
              ('ell', C(14), C(37), C(5), C(2.4)), ('rect', C(12), C(37), C(16), C(40)),
              ('ell', C(6), C(22), C(3.4), C(2.4)), ('ell', C(22), C(28), C(3.4), C(2.4))],
        boards=[(B((14, 16), (14, 19), (8.4, 21)), BW + 2), (B((7, 24), (10, 26.5), (19.6, 27.4)), BW + 2),
                (B((22, 30.4), (20, 33), (15.2, 35.4)), BW + 2)],
        scum=[(C(20), C(19), 40, 10), (C(6), C(31), 36, 10)],
        drowned=[(C(21), C(16)), (C(7), C(33)), (C(23), C(36))],
        features=[(C(13), 'arch', C(9))],
        doors=[(13, 8), (14, 8)],
    )
    # ---- the Clockwright causeway; the Meridian's hull fills the east ----
    R['gate_causeway'] = dict(
        w=48, h=32, seed=705, kind='bog', wall='seapane',
        floor=[('rrect', C(1.5), C(9), C(46.5), C(31), 64), ('rect', C(4), C(30), C(7), C(32))],
        land=[('rect', C(2), C(26), C(8), C(32)), ('ell', C(5), C(25), C(3.4), C(1.8)),
              ('ell', C(21), C(19), C(4), C(2.4)), ('ell', C(9), C(12), C(4), C(2.4)),
              ('rect', C(7), C(9), C(11), C(12))],
        boards=[(B((5, 23.6), (5, 21), (9, 19.2), (17.4, 19.2)), BW + 4),
                (B((21, 16.8), (21, 14), (13, 12.4)), BW + 4),
                (B((24.8, 19.4), (36.6, 19.4)), BW + 4)],
        hull=(C(37), C(14), C(9), C(6)),
        scum=[(C(14), C(25), 36, 10), (C(28), C(27), 40, 12), (C(4), C(15), 24, 8)],
        drowned=[(C(30), C(27)), (C(16), C(28)), (C(42), C(26))],
        features=[(C(8), 'arch', C(9))],
        doors=[(8, 8), (9, 8)],
    )
    # ---- the sluice halls: three levers, two basins ----
    R['gate_sluice'] = dict(
        w=36, h=34, seed=707, kind='bog', wall='seapane',
        floor=[('rrect', C(1.5), C(9), C(34.5), C(33), 72), ('rect', C(17), C(32), C(19), C(34))],
        land=[('ell', C(18), C(30.5), C(5), C(2.2)), ('rect', C(17), C(31), C(19), C(34)),
              ('ell', C(6.5), C(21), C(3.4), C(2.6)),            # the west island (lever 2)
              ('ell', C(29.5), C(16.5), C(3.4), C(2.6)),         # the east island (lever 3)
              ('ell', C(18), C(11.6), C(4.4), C(2)), ('rect', C(17), C(9), C(19), C(12))],
        boards=[],
        sluice={'w': [(B((14.4, 29.4), (9, 26.2), (7, 23.8)), BW)],               # west basin full
                'e': [(B((9.6, 19.6), (18, 19.6), (26.4, 17.2)), BW)],            # east basin full
                'n': [(B((6.0, 18.2), (8.4, 14.6), (14.4, 12.6)), BW)]},          # the lock shut, Turn back: west island to the gate
        levers={'1': (20, 29), '2': (5, 19), '3': (31, 15)},
        drowned=[(C(27), C(27))],
        features=[(C(17), 'arch', C(11))],
        doors=[(17, 10), (18, 10)],
    )
    # ---- the Meridian's gun deck: aground across the Gate's mouth, her length east-west in the held sea ----
    ship1 = ('ell', C(25), C(15), C(15.6), C(5.2))
    # (towers r1) her hull: an ogive bow to the west (containing the old ellipse), the ellipse's run aft
    _c1, _t1, _e1, _h1 = C(25), C(2.6), C(40.6), C(5.2)
    bow1 = _hull(_t1, _e1, C(15), lambda x: _h1 * (max(0.0, 1 - ((_c1 - x) / (_c1 - _t1)) ** 2) ** 0.6 if x < _c1
                                               else max(0.0, 1 - ((x - _c1) / (_e1 - _c1)) ** 2) ** 0.5))
    R['gate_meridian_1'] = dict(
        w=42, h=24, seed=711, kind='bog', wall='seapane', clock=False, ship=True,
        floor=[('rrect', C(1.5), C(8), C(40.5), C(23), 64), ('rect', C(23), C(22), C(27), C(24))],
        land=[ship1, bow1, ('rect', C(23), C(19), C(27), C(24))],           # the gangway from the sluice halls
        hullmask=[bow1],
        gaps=[('rect', C(23), C(19), C(27), C(21))],
        boards=[],
        dress=_dressed([(C(14), C(11) + 4, 'cannon_n'), (C(18), C(11) - 2, 'cannon_n'), (C(22), C(10) + 6, 'cannon_n'),
               (C(28), C(10) + 6, 'cannon_n'), (C(32), C(11) - 2, 'cannon_n'), (C(36), C(11) + 4, 'cannon_n'),
               (C(16), C(16), 'shot'), (C(30), C(17), 'shot'), (C(20), C(17) + 4, 'barrel'),
               (C(34), C(16) + 4, 'coil'), (C(26), C(14), 'grating')]),
        doors=[],
    )
    # ---- the quarterdeck: the stern, the great lamp, Corvane ----
    ship2 = ('ell', C(14), C(15), C(12), C(6.2))
    # (towers r1) her square stern to the east: full beam, a little tumblehome, a straight transom
    _c2, _w2, _x2, _h2 = C(14), C(2), C(31), C(6.2)
    stern2 = _hull(_w2, _x2, C(15), lambda x: _h2 * (max(0.0, 1 - ((_c2 - x) / (_c2 - _w2)) ** 2) ** 0.5 if x < _c2
                                               else 1 - 0.22 * ((x - _c2) / (_x2 - _c2)) ** 2))
    R['gate_meridian_top'] = dict(
        w=36, h=24, seed=713, kind='bog', wall='seapane', clock=False, ship=True,
        floor=[('rrect', C(1.5), C(8), C(34.5), C(23), 64)],
        land=[ship2, stern2],
        hullmask=[stern2],
        gaps=[],
        boards=[],
        dress=_dressed([(C(13), C(9) + 8, 'lamp'), (C(12) - 6, C(13) + 2, 'wheel'), (C(7), C(17), 'coil'), (C(20), C(18), 'barrel'), (C(4), C(13), 'shot')]),
        doors=[],
    )
    # ---- the Meridian's hold (optional): under the gun deck's hatch; the bilge flooded aft, two drowned marines ----
    hold = ('ell', C(12), C(13), C(10.4), C(4.6))
    R['gate_meridian_hold'] = dict(
        w=24, h=20, seed=717, kind='bog', wall='tiderock', clock=False, ship=True,
        floor=[('rrect', C(1.5), C(8), C(22.5), C(19), 56)],
        land=[hold, ('rect', C(10), C(8), C(14), C(10))],              # the ladder well up to the hatch
        hullmask=[hold],
        gaps=[('rect', C(10), C(8), C(14), C(9.6))],
        boards=[],
        features=[],
        dress=_dressed([(C(4), C(11), 'barrel'), (C(5) + 6, C(14), 'barrel'), (C(7), C(16), 'coil'),
                        (C(16), C(10) + 6, 'shot'), (C(18), C(12), 'kit'), (C(9), C(15) + 4, 'kit')]),
        doors=[],
    )
    # ---- the Gate's mouth: the way down, opened; the last camp ----
    R['gate_mouth'] = dict(
        w=26, h=30, seed=715, kind='bog', wall='tiderock',
        floor=[('rrect', C(1.5), C(8), C(24.5), C(29), 72), ('rect', C(11), C(28), C(15), C(30))],
        land=[('ell', C(13), C(23), C(8), C(5)), ('rect', C(11), C(26), C(15), C(30)),
              ('ell', C(13), C(12.5), C(6), C(3.4)), ('rect', C(11), C(8), C(15), C(12))],
        boards=[(B((13, 17.6), (13, 15.6)), BW + 8)],
        dress=_dressed([(C(13) - 13, C(23) - 6, 'fire'), (C(7), C(22), 'kit'), (C(18), C(24), 'kit'),
                        (C(8) + 4, C(24) - 6, 'bedroll'), (C(17) + 2, C(22) - 10, 'bedroll'), (C(15) + 4, C(25), 'bedroll')]),
        features=[(C(12) - 16, 'clock_gate', C(8))],
        doors=[(12, 7), (13, 7)],
    )
    return R


# ---------------------------------------------------------------------------
CUSTOM = {'sluice', 'levers', 'hull', 'clock', 'ship', 'gaps', 'hullmask'}


def paint_gate(spec, risen=()):
    """The Mire paint with this file's extras: sluice runs (as Mire 'risen'
    groups), levers, the hull picture."""
    sp = {k: v for k, v in spec.items() if k not in CUSTOM}
    if 'sluice' in spec:
        sp['risen'] = spec['sluice']
    peat = TF.FLOORS.get('peat')
    if spec.get('ship'):
        TF.FLOORS['peat'] = deck_tex               # the deck: oak strakes fore and aft (no nail-head ink dots)
    pb = M.paint_boards
    # sunk slabs lie out of sight under the held water (a ghost per state costs
    # a tile per pixel row it crosses: the sluice hall ran 250 tiles over)
    M.paint_boards = lambda *a, **k: None if k.get('ghost') else pb(*a, **k)
    try:
        r = M.paint_mire(sp, risen=risen)
    finally:
        M.paint_boards = pb
        TF.FLOORS['peat'] = peat
    col, walk = r['col'], r['walk']
    Hh, W = col.shape
    special = ~r['plain']
    ys, xs = np.mgrid[0:Hh, 0:W]
    walkable = walk.copy()
    for sh in spec.get('land', ()):
        if sh[0] != 'ell' or sh[3] < C(3.2) or not spec.get('clock', True):
            continue
        _, cx, cy, rx, ry = sh
        d = np.hypot((xs - cx) / rx, (ys - cy) / ry)
        inside = d <= 1.0
        # a lit rim along the north edge and a dark cut face under the south one
        rim = inside & (d > 0.9) & (ys < cy)
        col[rim] = STONE[4]
        # the clock-face inlay: a verdigris ring and twelve hour marks
        ring = (np.abs(d - 0.7) < 0.035 * max(1.0, C(4) / ry)) & inside
        col[ring] = VERD[1]
        ang = np.arctan2((ys - cy) / ry, (xs - cx) / rx)
        hours = (np.abs(((ang / (2 * np.pi) * 12) + 0.5) % 1 - 0.5) < 0.06) & (d > 0.74) & (d < 0.86)
        col[hours] = VERD[0]
        special |= rim | ring | hours
    del walkable
    if spec.get('ship'):
        # the rail round the deck: a dark gunwale with a lit cap, closed except at the gangway gaps
        WD = TF.WOOD
        hull = spec['land'][0]
        _, cx, cy, rx, ry = hull
        hm = np.zeros_like(walk)
        for sh in spec.get('hullmask', spec['land'][:1]):         # the hull outline (not the gangway)
            hm |= TF.shape_mask(sh, xs, ys)
        for sh in spec.get('gaps', ()):
            hm |= TF.shape_mask(sh, xs, ys)
        def inner(m, k):
            for _ in range(k):
                m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
            return m
        e1, e2, e5 = inner(hm, 1), inner(hm, 2), inner(hm, 5)
        rail = hm & ~e5
        for g in spec.get('gaps', ()):
            rail &= ~TF.shape_mask(g, xs, ys)
        cap = rail & ~e2
        col[rail] = WD[1]
        col[cap & (ys < cy)] = WD[5]
        col[cap & (ys >= cy)] = WD[3]
        col[rail & ~e1] = TF.W_OUT
        walk[rail] = False
        special |= rail
    decals = []
    for g, (lx, ly) in spec.get('levers', {}).items():
        decals.append((C(lx), C(ly) - 12, lever_decal(False)))
        walk[C(ly):C(ly) + 16, C(lx):C(lx) + 16] = False
    if 'hull' in spec:
        x0, y0, w, h = spec['hull']
        decals.append((x0, y0, hull_decal(w, h, spec['seed'])))
        walk[y0:y0 + h, x0:x0 + w] = False
    for (x0, y0, cv) in decals:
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


ALTS = {}


def room_cells(name, spec):
    """Kit cells with paint_gate, plus each sluice group's risen and sunken cells,
    and cells two groups share in every risen set."""
    saved = TF.paint_room
    TF.paint_room = lambda s: paint_gate(s)
    try:
        rows, cells = _BASE_CELLS(name, dict(spec))
    finally:
        TF.paint_room = saved
    groups = sorted(spec.get('sluice', {}))
    if not groups:
        return rows, cells
    base = paint_gate(spec)['col']
    touched = {}
    for g in groups:
        ra = paint_gate(spec, risen=(g,))
        for cy in range(spec['h']):
            for cx in range(spec['w']):
                sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
                if not (ra['col'][sl] == base[sl]).all():
                    touched.setdefault((cx, cy), []).append(g)

    def put(key, risen, cell_list):
        ra = paint_gate(spec, risen=tuple(risen))
        for (cx, cy) in cell_list:
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            cv = Canvas(16, 16)
            cv.px = ra['col'][sl].tolist()
            blocked = 1.0 - ra['walk'][sl].mean()
            low = 1.0 - ra['walk'][cy * 16 + 6:cy * 16 + 16, cx * 16:cx * 16 + 16].mean()
            cells[f'{name}_{key}_{cx}_{cy}'] = (cv, TF.SOLID if (blocked > 0.45 or low > 0.3) else 0)
            ALTS.setdefault(name, {}).setdefault(key, []).append((cx, cy))
    for g in groups:
        own = sorted(c for c, t in touched.items() if t == [g])
        put(g + '1', (g,), own)
        put(g + '0', (), own)
    shared = sorted(c for c, t in touched.items() if len(t) > 1)
    if shared:
        for k in range(0, len(groups) + 1):
            for lit in itertools.combinations(groups, k):
                put('mix_' + ''.join(lit), lit, shared)
    return rows, cells


_BASE_CELLS = TF.room_cells

ROOM_SETS = {
    'gate_cave': ('gull_4',),
    'gate_lo': ('gate_stair',),
    'gate_mid': ('gate_causeway',),
    'gate_hi': ('gate_sluice',),
    'gate_ship': ('gate_meridian_1',),
    'gate_qd': ('gate_meridian_top',),          # (towers r1) split off: bow + stern ran gate_ship past 1024 tiles
    'gate_mouth': ('gate_mouth',),
    'gate_hold': ('gate_meridian_hold',),
}
PROPS = {k: set() for k in ROOM_SETS}


def build_gate(name, outdir=None):
    """Build one Seabed Gate tileset with the fort kit under this file's rooms and dressing."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells,
             TF.FLOORS.get('peat'))
    TF.PALS = DRESS['gate_ship' if name in ('gate_qd', 'gate_hold') else name if name in ('gate_cave', 'gate_ship') else 'gate']
    TF.DARK, TF.LIGHT = TF._shift_maps()
    saved_ws = TF.wall_strip
    TF.wall_strip = TT._wall_strip_z(M._ORIG_WS)
    if name != 'gate_cave':
        TF.FLOORS['peat'] = clockstone_tex       # the islands are Clockwright stone here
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
                data[rn + ':levers'] = specs[rn].get('levers', {})
                data[rn + ':groups'] = sorted(specs[rn].get('sluice', {}))
            json.dump(data, open(path, 'w'), indent=0)
        return ts
    finally:
        (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells, peat) = saved
        TF.FLOORS['peat'] = peat
        TF.wall_strip = saved_ws


if __name__ == '__main__':
    # preview: python3 tools/art/ts_tower_gate.py [room] -> /tmp/gate_<room>.png
    from PIL import Image
    TF.wall_strip = TT._wall_strip_z(M._ORIG_WS)
    specs = rooms()
    for rn in (sys.argv[1:] or list(specs)):
        TF.PALS = DRESS['gate_cave' if rn == 'gull_4' else 'gate_ship' if rn.startswith('gate_meridian') else 'gate']
        TF.DARK, TF.LIGHT = TF._shift_maps()
        peat = TF.FLOORS['peat']
        if rn != 'gull_4':
            TF.FLOORS['peat'] = clockstone_tex
        for tag, risen in (('base', ()), ('risen', tuple(specs[rn].get('sluice', {})))):
            r = paint_gate(specs[rn], risen=risen)
            pal = [c for p in TF.PALS for c in p]
            col = r['col']
            rgb = np.zeros(col.shape + (3,), np.uint8)
            for i in np.unique(col):
                if i >= 16 and (i - 16) < len(pal):
                    rgb[col == i] = pal[i - 16]
            Image.fromarray(rgb).save(f'/tmp/gate_{rn}_{tag}.png')
            print(rn, tag)
        TF.FLOORS['peat'] = peat
