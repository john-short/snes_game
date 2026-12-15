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

# the hold (art r4: its wall showed the Gate's fish-scale stone): palette 2 is the ship's own timber here,
# a dark oak ramp for the strakes and frames, tar, iron bolts and a little damp
DRESS['gate_hold'] = list(DRESS['gate_ship'])
DRESS['gate_hold'][1] = H('#070504', '#1a120c', '#2a1e14', '#3a2a1c', '#4e3a28', '#644c34', '#7c6244', '#0c0a08',
                          '#2a2826', '#4a4642', '#6e6860', '#8a8478', '#101210', '#2a3a2a', '#4a6a44')


# the camp at the Gate's mouth (towers r1 / Ch7 art r2): darker, warmer stone so the fire is the light;
# palette 5's powder/red/teal slots carry that stone, so the tiles round the fire stay in palette 5 (see
# paint_gate 'hearth') instead of falling into the unify palette, which greyed the flames
def _warm(c, k=0.72, w=10):
    r, g, b = c
    return (min(255, int(r * k + w)), min(255, int(g * k + w * 0.4)), max(0, int(b * k - w * 0.3)))


DRESS['gate_mouth'] = list(DRESS['gate'])
DRESS['gate_mouth'][0] = [_warm(c) if 3 <= i <= 7 else c for i, c in enumerate(DRESS['gate'][0])]
DRESS['gate_mouth'][4] = list(TF.PALS[4])
for _i, _j in ((9, 3), (10, 4), (11, 5), (13, 6)):
    DRESS['gate_mouth'][4][_i] = DRESS['gate_mouth'][0][_j]
HEARTH_STONE = [P(5, 9), P(5, 10), P(5, 11), P(5, 13)]      # = STONE[0..3] under DRESS['gate_mouth']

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


def granite_tex(seed):
    """(art r3: the camp's clockstone read as a loud two-grey diamond checker) the Gate's own granite:
    an even ground of one grey with fine flecks a shade either side and a rare pale crystal, so the
    16 px repeat has nothing large for the eye to catch."""
    r = random.Random(seed)
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            v = r.random()
            c.set(x, y, STONE[1] if v < 0.12 else STONE[3] if v < 0.24 else STONE[2])
    for _ in range(3):
        c.set(r.randrange(16), r.randrange(16), STONE[4])
    return c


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


def hullribs_strip(w, seed, fh):
    """(art r4) the inside of the Meridian's hull for the hold: oak strakes 6 px deep with tarred seams,
    a heavy frame (rib) every 32 px lit on its west edge, a knee at its foot, iron bolts down the rib,
    damp darkening the lowest strakes. Wall palette only (palette 2, timber under DRESS['gate_hold'])."""
    P_ = 32
    r = random.Random(seed + 41)
    c = TF._Wrap(P_, fh)
    G = TF.GRAN
    tones = [r.choice((1, 2, 2, 3)) for _ in range(fh // 6 + 2)]
    for x in range(P_):
        for y in range(fh):
            k = y // 6
            col = G[tones[k]]
            if y % 6 == 0:
                col = TF.W_OUT                                    # tarred seam
            elif y % 6 == 1:
                col = G[min(5, tones[k] + 1)]                     # the strake's lit upper edge
            if (x * 5 + k * 11) % 23 == 0 and y % 6 == 3:
                col = G[0]                                        # a treenail
            if y > fh - 9 and (x + y) % 3 == 0:
                col = G[0]                                        # damp low down
            rx = x % P_
            if 12 <= rx < 19:                                     # the frame
                col = G[4] if rx == 12 else G[1] if rx == 18 else G[3]
                if y % 9 == 4 and rx in (14, 16):
                    col = TF.BRICK[2]                             # iron bolts
                if y > fh - 7 and rx < 19:
                    col = G[2]
            if fh - 7 <= y and 19 <= rx < 19 + (y - (fh - 7)):     # the knee at the foot
                col = G[2] if (rx + y) % 2 else G[3]
            c.set(x, y, col)
        c.set(x, 0, G[4]); c.set(x, 1, G[3]); c.set(x, fh - 1, TF.W_OUT)
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            out.px[y][x] = c.px[y][x % P_] or G[2]
    return out


TT.WALLS['hullribs'] = hullribs_strip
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
    """The ship's wheel on its binnacle post (Ch7 art r2: a 16 px pale decal before): 32 x 32, a thick
    dark rim lit on its upper arc, eight spokes running out to turned handles, an iron hub, the post
    and its foot below, and a contact shadow. The deck's own palette (4) only, so no tile mixes."""
    import fort_dress as D
    WD = TF.WOOD
    IRON, IRON_HI = P(4, 11), P(4, 9)
    cv = Canvas(34, 36)
    cx, cy, R0 = 17, 13, 12
    for y in range(22, 34):                                           # the post, the foot, its shadow
        for x in range(12, 21):
            if y < 30 and 13 <= x <= 19:
                cv.set(x, y, WD[3] if x == 13 else WD[0] if x == 19 else WD[1] if x > 16 else WD[2])
            elif y >= 30 and y < 33:
                cv.set(x, y, WD[2] if y == 30 else WD[0])
    for x in range(10, 23):
        cv.set(x, 33, P(4, 1) if 11 <= x <= 21 else 0)
    for a10 in range(0, 3600, 15):                                  # the rim: 2 px, lit along its top
        a = math.radians(a10 / 10)
        for rr in (R0, R0 - 1):
            x = int(round(cx + rr * math.cos(a))); y = int(round(cy + rr * 0.8 * math.sin(a)))
            top = math.sin(a) < -0.2
            cv.set(x, y, (WD[3] if rr == R0 else WD[2]) if top else (WD[0] if rr == R0 else WD[1]))   # (art r3) darker: it read pale
        x = int(round(cx + (R0 + 1) * math.cos(a))); y = int(round(cy + (R0 + 1) * 0.8 * math.sin(a)))
        if cv.get(x, y) == 0:
            cv.set(x, y, P(4, 1))
    for k in range(8):                                                # spokes and handles
        a = math.radians(k * 45 + 22.5)
        for rr in range(3, R0 - 1):
            cv.set(int(round(cx + rr * math.cos(a))), int(round(cy + rr * 0.8 * math.sin(a))), WD[1])
        for rr in (R0 + 1, R0 + 2, R0 + 3):
            x = int(round(cx + rr * math.cos(a))); y = int(round(cy + rr * 0.8 * math.sin(a)))
            cv.set(x, y, WD[2] if rr < R0 + 3 else WD[3])
    cv.rect(cx - 2, cy - 2, 5, 4, IRON); cv.set(cx - 1, cy - 2, IRON_HI); cv.set(cx, cy - 2, IRON_HI)
    return D.Piece(cv, block=(8, 20, 16, 12), sh=0, outline=False)


def shot_rack_piece(seed=0):
    """Round shot in a deck rack (Ch7 art r2: grey pyramids before): a wooden frame with a row of
    holes, iron balls sitting in them, each with a highlight. The deck's palette (4) only."""
    import fort_dress as D
    WD = TF.WOOD
    IRON, IRON_HI, IRON_SPEC = P(4, 11), P(4, 8), P(4, 9)
    n = 4 + seed % 2
    w = 8 * n + 4
    cv = Canvas(w, 16)
    cv.rect(0, 5, w, 9, WD[3]); cv.hline(0, 5, w, WD[5]); cv.rect(0, 12, w, 2, WD[1]); cv.hline(0, 14, w, P(4, 1))
    for k in range(n):
        x0 = 2 + 8 * k
        for y in range(1, 11):
            for x in range(x0, x0 + 8):
                d = (x - x0 - 3.5) ** 2 + (y - 5.5) ** 2
                if d < 12.5:
                    cv.set(x, y, IRON_SPEC if d < 1.6 and x < x0 + 4 and y < 5 else IRON_HI if (x - x0 - 2.5) ** 2 + (y - 4) ** 2 < 4 else IRON)
                elif d < 16:
                    cv.set(x, y, P(4, 1))
    return D.Piece(cv, block=(0, 4, w, 10), sh=2, outline=False)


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
    """The camp's hearth at the Gate's mouth, laid cold (Ch7 play r2 P2-4): a ring of the Gate's own
    stones round a bed of grey ash and two crossed driftwood logs, charred at the middle. No flame:
    the camp scene spawns the fire (actor `fire` at 13,23) when Osk lights it, so the scripted fire is
    the only flame. Palette 5 only; the room's 'hearth' rect keeps its tiles in palette 5 (the ring
    stones and the ash are HEARTH_STONE, the room's stone)."""
    import fort_dress as D
    W, Hh = 46, 34                                                    # (art r4: the ring read tiny on the field)
    cv = Canvas(W, Hh)
    r = random.Random(seed)
    cx, cy = 23, 24                                                   # the bed's centre
    for y in range(Hh):                                               # ash bed: grey ash on a black char
        for x in range(W):
            d = ((x - cx) / 16.5) ** 2 + ((y - cy) / 7.5) ** 2
            if d < 1:
                c = P(5, 1) if d > 0.75 and r.random() < 0.6 else HEARTH_STONE[3] if d < 0.45 else HEARTH_STONE[2]
                if r.random() < 0.22:
                    c = HEARTH_STONE[0] if d < 0.6 else P(5, 1)
                cv.set(x, y, c)
    for k, a in enumerate(range(0, 360, 20)):                       # the ring of stones, lit from the north-west
        x = cx + 19 * math.cos(math.radians(a)); y = cy + 8.4 * math.sin(math.radians(a))
        x0, y0 = int(round(x)) - 2, int(round(y)) - 1
        cv.rect(x0 - 1, y0 - 1, 6, 5, P(5, 1))                     # soot-dark joints so the ring reads on the granite
        cv.rect(x0, y0, 4, 3, HEARTH_STONE[2])
        cv.hline(x0, y0, 3, HEARTH_STONE[3])
        cv.hline(x0, y0 + 2, 4, HEARTH_STONE[0])
    for (x0, y0, x1, y1) in ((10, 28, 36, 20), (11, 20, 36, 28), (14, 24, 33, 23)):   # crossed logs, charred at the middle
        n = max(abs(x1 - x0), abs(y1 - y0))
        for t in range(n + 1):
            x = x0 + (x1 - x0) * t // n; y = y0 + (y1 - y0) * t // n
            mid = abs(t - n / 2) < n * 0.22
            cv.set(x, y, P(5, 1) if mid else TF.BRASS[1]); cv.set(x, y - 1, HEARTH_STONE[0] if mid else TF.BRASS[2])
    return D.Piece(cv, flat=True)


def pack_piece(seed=0):
    """(art r4: the kit bags read as grey plates) a sailcloth knapsack standing up: a rounded body, a navy
    flap with a buckle, two straps and a rolled blanket on top, a contact shadow at the foot. Palette 6."""
    import fort_dress as D
    r = random.Random(seed)
    cv = Canvas(18, 22)
    NV = TF.NAVY
    S11, S12, S13 = TF.P(6, 11), TF.P(6, 12), TF.P(6, 13)
    cv.ellipse(9, 20, 8, 1.6, NV[0])                               # shadow
    cv.rect(3, 7, 12, 13, S12); cv.vline(3, 8, 11, S13); cv.vline(14, 8, 11, S11); cv.hline(4, 19, 10, S11)
    cv.rect(4, 6, 10, 6, NV[2]); cv.hline(4, 6, 10, NV[3]); cv.hline(4, 11, 10, NV[1])     # the flap
    cv.rect(8, 10, 2, 2, TF.GOLD[0] if hasattr(TF, 'GOLD') else NV[3])                    # buckle
    for x in (5, 12):
        cv.vline(x, 12, 7, NV[1])                                                         # straps
    roll = TF.RED if r.random() < 0.5 else NV
    cv.rect(3, 2, 12, 4, roll[1]); cv.hline(3, 2, 12, roll[2]); cv.hline(3, 5, 12, roll[0])
    cv.vline(6, 2, 4, NV[0]); cv.vline(11, 2, 4, NV[0])
    return D.Piece(cv, flat=True)


def scree_piece(seed=0, w=56, h=30):
    """(art r4: the camp read as a big flat grey field) a patch of the throat's floor: wet darker rock
    in an organic blob, loose pebbles lit on the north-west and a rim of grit, all in the ground's own
    stone slots (palette 1), flat."""
    import fort_dress as D
    r = random.Random(seed)
    cv = Canvas(w, h)
    blobs = [(w * r.uniform(0.3, 0.7), h * r.uniform(0.35, 0.65), w * r.uniform(0.22, 0.38), h * r.uniform(0.25, 0.4))
             for _ in range(4)]
    for y in range(h):
        for x in range(w):
            d = min(((x - bx) / bw) ** 2 + ((y - by) / bh) ** 2 for (bx, by, bw, bh) in blobs)
            if d < 1:
                cv.set(x, y, STONE[1] if d < 0.6 or (x + y) % 2 else STONE[2])
            elif d < 1.35 and r.random() < 0.35:
                cv.set(x, y, STONE[3] if r.random() < 0.5 else STONE[1])
    for _ in range(w * h // 70):                                    # pebbles
        x, y = r.randrange(2, w - 3), r.randrange(2, h - 2)
        cv.rect(x, y, 2, 2, STONE[2]); cv.set(x, y, STONE[4]); cv.set(x + 1, y + 1, STONE[0])
    return D.Piece(cv, flat=True)


def boulder_piece(seed=0, w=30, h=22):
    """A fallen boulder of the Gate's rock (Ch7 art r2, the mouth's throat): lit from the north-west,
    a darker underside, a weed fringe at its foot. Palette 4 (the 'gate' slab greys) only; solid."""
    import fort_dress as D
    r = random.Random(seed)
    cv = Canvas(w, h)
    cx, cy, rx, ry = w / 2, h / 2 + 1, w / 2 - 1.5, h / 2 - 1.5
    G = [P(4, 2), P(4, 3), P(4, 4), P(4, 5), P(4, 6), P(4, 7)]
    for y in range(h):
        for x in range(w):
            dx, dy = (x - cx) / rx, (y - cy) / ry
            d = dx * dx + dy * dy + 0.12 * math.sin(x * 0.9 + seed) * math.cos(y * 0.7)
            if d < 1:
                lum = 0.55 - 0.45 * dx - 0.55 * dy + r.uniform(-0.12, 0.12)
                cv.set(x, y, G[max(0, min(5, int(lum * 4)))])
                if d > 0.82 and dy > 0.3:
                    cv.set(x, y, P(4, 13) if r.random() < 0.5 else P(4, 12))
    for _ in range(3):                                                # cracks
        x, y = r.randrange(w // 4, 3 * w // 4), r.randrange(h // 4, h // 2)
        for k in range(r.randrange(3, 7)):
            if cv.get(x, y) % 16:
                cv.set(x, y, G[0])
            x += r.choice((-1, 0, 1)); y += 1
    return D.Piece(cv, block=(2, h // 3, w - 4, h - h // 3 - 1), sh=3)


def bedroll_piece(seed=0, red=False):
    """A bedroll laid out on the stone (art r3: the 34 x 12 rolls read as blue pipes): a blanket
    28 x 18 seen from above, a red plaid over navy, rumpled into two soft ridges, the top edge
    turned back over a sailcloth pillow, a kit bag at its head. Palette 6 only."""
    import fort_dress as D
    NV, RD = TF.NAVY, TF.RED
    W, Hh = 36, 20
    cv = Canvas(W, Hh)
    flip = seed % 2
    def S(x, y, c):
        if 0 <= x < W and 0 <= y < Hh:
            cv.set(W - 1 - x if flip else x, y, c)
    x0, x1, y0, y1 = 8, 35, 2, 17
    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x in (x0, x1 - 1)) and y in (y0, y1 - 1):
                continue
            ridge = math.sin((y - y0) / (y1 - y0) * math.pi * 2 + x * 0.12)
            c = NV[3] if ridge > 0.55 else NV[1] if ridge < -0.5 else NV[2]
            if (x - x0) % 7 == 3 or (y - y0) % 6 == 2:
                c = RD[1] if ridge > 0 else RD[0]
            if y == y1 - 1:
                c = NV[0]
            S(x, y, c)
    for y in range(y0 + 1, y1 - 1):                                   # the top turned back: sailcloth lining
        S(x0 + 4, y, TF.P(6, 13)); S(x0 + 5, y, TF.P(6, 12)); S(x0 + 6, y, NV[0])
    for y in range(y0 + 3, y1 - 3):                                   # the pillow under it
        for x in range(x0 + 1, x0 + 4):
            S(x, y, TF.P(6, 13) if x == x0 + 1 else TF.P(6, 12))
    for y in range(5, 15):                                            # the kit bag at its head (sailcloth, tied)
        for x in range(1, 7):
            if (x, y) not in ((1, 5), (6, 5), (1, 14), (6, 14)):
                S(x, y, TF.P(6, 11) if y > 12 or x < 3 else TF.P(6, 12))
    S(3, 5, TF.P(6, 6)); S(4, 5, TF.P(6, 6))
    for x in range(x0, x1):
        S(x, y1, TF.C_OUT)
    return D.Piece(cv, flat=True, out=TF.C_OUT)


def camp_gear_piece(kind, seed=0):
    """By the fire (art r3): 'pot' a black cook pot on three stones, 'wood' a stack of driftwood.
    Palette 5, inside the room's hearth rect, so its tiles stay in palette 5."""
    import fort_dress as D
    r = random.Random(seed)
    if kind == 'pot':
        cv = Canvas(16, 16)
        for (sx, sy) in ((3, 12), (12, 12), (8, 14)):
            cv.rect(sx - 1, sy, 3, 2, HEARTH_STONE[2]); cv.hline(sx - 1, sy + 1, 3, HEARTH_STONE[0])
        cv.ellipse(8, 9, 5, 4, P(5, 1))
        cv.ellipse(8, 7, 5, 1.6, TF.POWDER[1] if hasattr(TF, 'POWDER') else P(5, 10))
        cv.ellipse(8, 7, 4, 1.0, P(5, 1))
        cv.set(6, 9, HEARTH_STONE[3]); cv.set(5, 10, HEARTH_STONE[2])
        return D.Piece(cv, flat=True)
    cv = Canvas(22, 14)
    for k, (yy, x0, x1) in enumerate(((10, 1, 20), (7, 2, 19), (4, 4, 17))):
        for x in range(x0, x1):
            cv.set(x, yy, TF.BRASS[2]); cv.set(x, yy + 1, TF.BRASS[1]); cv.set(x, yy + 2, P(5, 1))
        for x in (x0, x1 - 1):
            cv.rect(x, yy, 1, 3, TF.BRASS[3]); cv.set(x, yy + 1, TF.BRASS[0])
        for _ in range(3):
            cv.set(r.randrange(x0 + 2, x1 - 2), yy, TF.BRASS[3])
    return D.Piece(cv, flat=True)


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
    if name == 'cannon_w':                      # hauled round inboard at the stern ladder (play r2 P2-5): muzzle west
        pc = D.cannon('e', seed)
        t = Canvas(pc.cv.w, pc.cv.h)
        for y in range(pc.cv.h):
            for x in range(pc.cv.w):
                t.set(pc.cv.w - 1 - x, y, pc.cv.get(x, y))
        return D.Piece(t, block=(2, 6, 32, 21), sh=3, outline=False)
    if name == 'shot':
        return D.shot_pile(4, seed)
    if name == 'shotrack':
        return shot_rack_piece(seed)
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
    if name == 'boulder':
        return boulder_piece(seed, *((30, 22) if seed % 3 else (22, 16)))
    if name == 'scree':
        return scree_piece(seed, *((56, 30) if seed % 2 else (40, 24)))
    if name == 'tarp':
        return D.tarp_stack(seed)
    if name in ('pot', 'wood'):
        return camp_gear_piece(name, seed)
    if name == 'bedroll':
        return bedroll_piece(seed)
    if name == 'kit':
        return pack_piece(seed)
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
        # rock shelves, each two or three lobes, not perfect discs (early-art r4)
        land=[('ell', C(17.5), C(11.5), C(5), C(2.6)), ('ell', C(14.2), C(12.4), C(2.2), C(1.6)),
              ('ell', C(21.0), C(10.9), C(2.0), C(1.5)), ('rect', C(16), C(7), C(19), C(11)),
              ('rect', C(16), C(27), C(19), C(32)),
              ('ell', C(9), C(17), C(4.0), C(2.3)), ('ell', C(6.6), C(18.1), C(2.3), C(1.7)),
              ('ell', C(11.2), C(15.9), C(2.1), C(1.4)),
              ('ell', C(25), C(18.5), C(4.2), C(2.5)), ('ell', C(28.0), C(17.4), C(2.2), C(1.6)),
              ('ell', C(23.4), C(20.3), C(2.6), C(1.5)),
              ('ell', C(17.5), C(25), C(5.0), C(2.6)), ('ell', C(13.6), C(26.2), C(2.4), C(1.6)),
              ('ell', C(21.4), C(24.0), C(2.2), C(1.5))],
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
        # (art r3) square landings on the 16 px grid with a ledge face, not oval pads
        land=[('rect', C(12), C(9), C(16), C(14)), ('rect', C(9.5), C(12.5), C(18.5), C(16.5)),
              ('rect', C(9), C(34.5), C(19), C(39.5)), ('rect', C(12), C(37), C(16), C(40)),
              ('rect', C(2.5), C(19.5), C(9.5), C(24.5)), ('rect', C(18.5), C(25.5), C(25.5), C(30.5))],
        ledge=True,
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
        # (Ch7 art r2) lock platforms, not oval pads: dressed rectangles on the 16 px grid with a ledge face
        land=[('rect', C(13), C(28.5), C(23), C(32.5)), ('rect', C(17), C(31), C(19), C(34)),
              ('rect', C(3), C(18.5), C(10), C(23.5)),           # the west island (lever 2)
              ('rect', C(26), C(14), C(33), C(19)),               # the east island (lever 3)
              ('rect', C(14), C(10), C(22), C(13.5)), ('rect', C(17), C(9), C(19), C(12))],
        ledge=True,
        chains=[((20, 29), (34.4, 26)), ((5, 19), (2, 9.6)), ((31, 15), (33.6, 9.6))],
        sunk=[(C(10), C(13), 40, 16), (C(24), C(24), 48, 16), (C(27), C(29), 32, 16)],
        weed=[(C(3), C(10)), (C(12), C(31)), (C(33), C(24)), (C(24), C(10)), (C(2), C(28))],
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
        bulwark=9, hullside=13,
        ports=[C(k) + 12 for k in (14, 18, 22, 28, 32, 36)],
        mast=[(C(20) + 8, C(14) + 6, 9)],
        shrouds=[(C(20) + 8 + dx, y) for dx in (-44, -22, 22, 44) for y in (C(10) + 6, C(19) + 10)],
        boards=[],
        dress=_dressed([(C(14), C(11) + 4, 'cannon_n'), (C(18), C(11) - 2, 'cannon_n'), (C(22), C(10) + 6, 'cannon_n'),
               (C(28), C(10) + 6, 'cannon_n'), (C(32), C(11) - 2, 'cannon_n'), (C(36), C(11) + 4, 'cannon_n'),
               (C(16), C(16) + 4, 'shotrack'), (C(23), C(17) + 2, 'shotrack'), (C(20), C(17) + 4, 'barrel'),
               (C(26) + 4, C(16) + 10, 'coil'), (C(26), C(14), 'grating'),
               # three long guns hauled round to face inboard at the stern ladder's foot (the battery text,
               # Ch7 play r2 P2-5): south of the lane, so rows 13-15 to the ladder stay clear
               (C(29) + 4, C(15) + 12, 'cannon_w'), (C(31) + 12, C(16) + 6, 'cannon_w'), (C(34) + 4, C(15) + 12, 'cannon_w')]),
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
        bulwark=9, taffrail=C(29), hullside=10,
        ladders=[(C(1) + 6, C(13) + 6, 26, 36)],
        gaps=[],
        boards=[],
        dress=_dressed([(C(13), C(9) + 8, 'lamp'), (C(12) - 10, C(12) + 2, 'wheel'), (C(7), C(17), 'coil'), (C(20), C(18), 'barrel'), (C(5), C(11) + 2, 'shotrack')]),
        doors=[],
    )
    # ---- the Meridian's hold (optional): under the gun deck's hatch; the bilge flooded aft, two drowned marines ----
    hold = ('ell', C(12), C(13), C(10.4), C(4.6))
    R['gate_meridian_hold'] = dict(
        w=24, h=20, seed=717, kind='bog', wall='hullribs', clock=False, ship=True,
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
    # (towers r1 / Ch7 art r2) the mouth is a throat now, not a fifth oval pad on water: a ragged rock
    # passage climbing north to the Clockwright arch, widening into a landing where they camp. The cells
    # the scripts and bots use stay on it: arrival (11-14, 26-29), the arch (12-13, 8), the shrine (16, 21),
    # the sutler (8, 24), the party at the fire (11, 23), (15, 24), (14, 22)
    rr = random.Random(716)
    def rag(pts, j=5):
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) // 14))
            for k in range(n):
                t = k / n
                e = j if 0 < k else 0
                out.append((int(x0 + (x1 - x0) * t + rr.randint(-e, e)), int(y0 + (y1 - y0) * t + rr.randint(-e, e))))
        return out
    throat = ('poly', rag([(C(11), C(8)), (C(10), C(10.5)), (C(8.6), C(13.5)), (C(6.8), C(16.5)), (C(4.4), C(18.5)),
                           (C(3), C(21.5)), (C(3.2), C(25)), (C(5.5), C(27.6)), (C(11), C(28)), (C(11), C(30)),
                           (C(15), C(30)), (C(15), C(28)), (C(20.5), C(27.4)), (C(23), C(24.5)), (C(22.6), C(20.5)),
                           (C(20.2), C(17.6)), (C(18), C(14.5)), (C(16.4), C(11)), (C(15), C(8))]))
    R['gate_mouth'] = dict(
        w=26, h=30, seed=715, kind='bog', wall='tiderock', clock=False,
        floor=[('rrect', C(1.5), C(8), C(24.5), C(29), 72), ('rect', C(11), C(28), C(15), C(30))],
        land=[throat, ('rect', C(11), C(8), C(15), C(11)), ('rect', C(11), C(26), C(15), C(30))],
        boards=[],
        hearth=[(C(10.5), C(21.5), C(16.5), C(24.5))], ledge=True,
        dress=_dressed([(C(9), C(15), 'scree'), (C(15) + 4, C(12) + 6, 'scree'), (C(6) + 6, C(20), 'scree'),
                        (C(17), C(19) + 4, 'scree'), (C(9) + 8, C(26), 'scree'), (C(12), C(17), 'scree'),
                        (C(3) + 8, C(23) + 8, 'scree'), (C(18) + 8, C(23) + 4, 'scree'),
                        (C(11.5) + 1, C(22) - 2, 'fire'), (C(17) + 8, C(21) + 4, 'tarp'), (C(8), C(24) + 6, 'kit'), (C(10.5) + 2, C(22) + 4, 'pot'), (C(14) + 12, C(22) + 12, 'wood'), (C(7), C(21) + 4, 'kit'), (C(19), C(22), 'kit'),
                        (C(4) + 8, C(23) + 2, 'bedroll'), (C(16) + 6, C(25), 'bedroll'), (C(5) + 6, C(19) + 6, 'bedroll'),
                        (C(4), C(21), 'boulder'), (C(20.5), C(20), 'boulder'), (C(8.2), C(14.2), 'boulder'),
                        (C(16.6), C(13), 'boulder'), (C(4.2), C(25.2), 'boulder'), (C(21), C(25), 'boulder'),
                        (C(10.3), C(10.2), 'boulder'), (C(18.6), C(17.5), 'boulder')]),
        features=[(C(12) - 16, 'clock_gate', C(8))],
        doors=[(12, 7), (13, 7)],
    )
    return R


# ---------------------------------------------------------------------------
CUSTOM = {'sluice', 'levers', 'hull', 'clock', 'ship', 'gaps', 'hullmask', 'hearth', 'ledge', 'bulwark', 'ports', 'hullside', 'mast', 'shrouds', 'taffrail', 'ladders', 'chains', 'sunk', 'weed'}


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
        bw = spec.get('bulwark', 5)
        e1, e2, e5 = inner(hm, 1), inner(hm, 2), inner(hm, bw)
        rail = hm & ~e5
        for g in spec.get('gaps', ()):
            rail &= ~TF.shape_mask(g, xs, ys)
        cap = rail & ~e2
        col[rail] = WD[1]
        col[cap & (ys < cy)] = WD[5]
        col[cap & (ys >= cy)] = WD[3]
        col[rail & ~e1] = TF.W_OUT
        if bw > 5:                                              # (Ch7 art r2) a bulwark: inner face shaded, a lit lip
            face_in = rail & inner(hm, 3) & (ys < cy)
            col[face_in] = WD[2]
            col[face_in & ~inner(hm, bw - 1)] = WD[0]
            for x in range(0, W, 6):                            # the bulwark's stanchions
                col[:, x][face_in[:, x]] = WD[1]
        for px in spec.get('ports', ()):                       # gunports through the north bulwark, guns behind
            pm = rail & (np.abs(xs - px) <= 5) & (ys < cy) & inner(hm, 2)
            col[pm] = P(4, 1)
            col[pm & (np.abs(xs - px) == 5)] = WD[4]
        hs = spec.get('hullside', 0)
        if hs:                                                  # the hull's side below the rail, a wale, the waterline
            below = np.zeros_like(hm)
            for k in range(1, hs + 1):
                below |= np.roll(hm, k, 0)
            below &= ~hm & (ys > cy)
            for sh in spec['land']:
                below &= ~TF.shape_mask(sh, xs, ys)
            dep = np.zeros(col.shape, int)
            for k in range(hs, 0, -1):
                dep[np.roll(hm, k, 0) & below] = k
            col[below] = P(4, 11)
            col[below & (dep == 3)] = P(4, 8)                  # the wale
            col[below & (dep == 4)] = P(4, 9)
            for px in spec.get('ports', ()):                   # her lower gunports, shut
                col[below & (np.abs(xs - px) <= 3) & (dep >= 6) & (dep <= 9)] = P(4, 1)
            col[below & (dep >= hs - 2)] = P(4, 14)            # weed at the waterline
            col[below & (dep == hs)] = P(4, 13)
            sh_ = np.roll(below, 2, 0) & ~below & ~hm & (ys > cy)
            col[sh_] = G_OUT                                    # her shadow on the water
            walk[below] = False
            special |= below | sh_
        for (mx, my, mr) in spec.get('mast', ()):              # the mainmast's foot, its shrouds to the rail
            for (tx, ty) in spec.get('shrouds', ()):
                n = int(max(abs(tx - mx), abs(ty - my)))
                for t in range(n + 1):
                    x = mx + (tx - mx) * t // n; y = my + (ty - my) * t // n
                    if 0 <= y < Hh and 0 <= x < W:
                        col[y, x] = WD[0]; special[y, x] = True
            m = (xs - mx) ** 2 + ((ys - my) * 1.2) ** 2 <= mr * mr
            col[m] = WD[2]
            col[m & (xs < mx - mr * 0.3)] = WD[4]
            col[m & (xs > mx + mr * 0.4)] = WD[1]
            ring = ((xs - mx) ** 2 + ((ys - my) * 1.2) ** 2 <= (mr + 3) ** 2) & ~m
            col[ring] = P(4, 11)
            col[ring & (ys < my)] = P(4, 8)
            walk[ring | m] = False
            special |= ring | m
        if spec.get('taffrail'):                               # the stern's taffrail: balusters under a lit rail
            x0 = spec['taffrail']
            tr = rail & (xs >= x0)
            col[tr] = WD[1]
            col[tr & ((xs % 4) == 0) & (xs < x0 + C(1.6))] = WD[4]
            col[tr & ((ys % 4) == 0) & (xs >= x0 + C(1.6))] = WD[4]
            col[tr & ~e2] = WD[5]
            col[tr & ~e1] = TF.W_OUT
        walk[rail] = False
        special |= rail
    for (lx, ly, lw, lh) in spec.get('ladders', ()):         # (Ch7 art r2) a ladder down off the deck's end
        WD = TF.WOOD
        col[ly:ly + lh, lx:lx + lw] = P(4, 1)
        col[ly, lx:lx + lw] = WD[4]; col[ly + lh - 1, lx:lx + lw] = WD[2]
        for x in range(lx + 1, lx + lw, 3):
            col[ly + 1:ly + lh - 1, x] = WD[3]
            col[ly + 1:ly + lh - 1, x + 1] = WD[1] if x + 1 < lx + lw else col[ly + 1, x + 1]
        special[ly:ly + lh, lx:lx + lw] = True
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
    # (Ch7 art r2) a rock ledge: the land's edge gets a lit lip where it faces north and a dark rock face
    # dropping into the water on its south side, ragged, so the landing reads as rock above the sea
    if spec.get('ledge'):
        L = np.zeros_like(walk)
        for sh in spec['land']:
            L |= TF.shape_mask(sh, xs, ys)
        rr = np.random.default_rng(spec['seed'])
        depth = 4 + (rr.random(W) * 4).astype(int)
        face = np.zeros_like(L)
        for k in range(1, 9):
            face |= np.roll(L, k, 0) & (k <= depth)[None, :]
        face &= ~L
        col[face] = STONE[1]
        col[face & ~np.roll(face, -1, 0)] = G_OUT
        col[face & np.roll(L, 1, 0)] = STONE[2]
        lip = L & ~np.roll(L, 1, 0)
        col[lip] = STONE[4]
        col[L & ~np.roll(L, -1, 0) & ~face] = STONE[0]
        side = L & (~np.roll(L, 1, 1) | ~np.roll(L, -1, 1))
        col[side & ~lip] = STONE[3]
        special |= face | lip | side
    # (Ch7 art r2) the sluice's water: lever chains running to the wall, slabs sunk under the surface, weed
    water = (col == P(1, 11))
    for (x0, y0, w, h) in spec.get('sunk', ()):
        m = water & (xs >= x0) & (xs < x0 + w) & (ys >= y0) & (ys < y0 + h)
        col[m] = P(1, 14)
        col[m & ((xs == x0) | (ys == y0))] = P(1, 13)
        col[m & ((xs - x0) % 16 == 0) & (ys > y0)] = P(1, 13)
        special |= m
    for (a_, b_) in spec.get('chains', ()):
        (ax, ay), (bx, by) = (C(a_[0]) + 8, C(a_[1]) + 8), (int(C(b_[0])), int(C(b_[1])))
        n = int(max(abs(bx - ax), abs(by - ay)))
        for t in range(n + 1):
            x = ax + (bx - ax) * t // n; y = ay + (by - ay) * t // n
            if 0 <= y < Hh and 0 <= x < W and (col[y, x] // 16) == 1 and not walk[y, x]:
                col[y, x] = G_OUT if (t // 2) % 2 else STONE[2]
                special[y, x] = True
        if 0 <= by - 3 and by + 3 < Hh and 0 <= bx - 3 and bx + 3 < W:      # (art r3) its ring-bolt in the wall
            col[by - 3:by + 3, bx - 3:bx + 3] = G_OUT
            col[by - 2:by + 2, bx - 2:bx + 2] = STONE[3]
            col[by - 1:by + 1, bx - 1:bx + 1] = G_OUT
            special[by - 3:by + 3, bx - 3:bx + 3] = True
    rw = random.Random(spec['seed'])
    for (wx, wy) in spec.get('weed', ()):
        for _ in range(26):
            x = wx + rw.randrange(-10, 11); y = wy + rw.randrange(-6, 7)
            for k in range(rw.randrange(2, 5)):
                if 0 <= y - k < Hh and 0 <= x < W and col[y - k, x] in (P(1, 11), P(1, 12), P(1, 14)):
                    col[y - k, x] = VERD[0] if k else P(1, 8)
                    special[y - k, x] = True
    # (towers r1 / Ch7 art r2) a hearth: every 8x8 tile in the rect that holds palette-5 pixels (the fire,
    # its logs and stones) is redrawn wholly in palette 5, nearest colour, so it never mixes palettes
    # (a mixed tile falls into the unify palette, built from floor and water, and the flames went grey)
    if spec.get('hearth'):
        pal = [c for pl in TF.PALS for c in pl]
        p5 = [(80 + i, pal[64 + i]) for i in range(1, 16) if i not in (6, 7, 8)]
        near = {}
        for (hx0, hy0, hx1, hy1) in spec['hearth']:
            for ty in range(hy0 - hy0 % 8, hy1, 8):
                for tx in range(hx0 - hx0 % 8, hx1, 8):
                    t = col[ty:ty + 8, tx:tx + 8]
                    if not ((t // 16) == 5).any():
                        continue
                    for v in np.unique(t):
                        if v // 16 == 5 or v % 16 == 0:
                            continue
                        if v not in near:
                            c = pal[v - 16]
                            near[v] = min(p5, key=lambda e: sum((a - b) ** 2 for a, b in zip(c, e[1])))[0]
                        t[t == v] = near[v]
                    special[ty:ty + 8, tx:tx + 8] = True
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
    TF.PALS = DRESS['gate_ship' if name == 'gate_qd' else name if name in ('gate_cave', 'gate_ship', 'gate_mouth', 'gate_hold') else 'gate']
    TF.DARK, TF.LIGHT = TF._shift_maps()
    saved_ws = TF.wall_strip
    TF.wall_strip = TT._wall_strip_z(M._ORIG_WS)
    if name != 'gate_cave':
        TF.FLOORS['peat'] = granite_tex if name == 'gate_mouth' else clockstone_tex   # Clockwright stone; the camp granite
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
        TF.PALS = DRESS['gate_cave' if rn == 'gull_4' else 'gate_hold' if rn == 'gate_meridian_hold' else 'gate_ship' if rn.startswith('gate_meridian') else 'gate_mouth' if rn == 'gate_mouth' else 'gate']
        TF.DARK, TF.LIGHT = TF._shift_maps()
        peat = TF.FLOORS['peat']
        if rn != 'gull_4':
            TF.FLOORS['peat'] = granite_tex if rn == 'gate_mouth' else clockstone_tex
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
