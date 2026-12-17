"""The Deep Clock (Chapter 8): the Clockwrights' machine under the seabed.

Its own kit (art fix r1, after ch8-art-r1 scored the first pass 4/10): the
rooms are still painted whole through the fort kit's room painter (ts_fort's
paint_room, wrapped as the towers do), but every material is the Clock's own.

Three dressings that get darker and warmer-to-colder the deeper the party goes
(docs/CH8_ENDING.md 4, STYLE_GUIDE 2): **brass** (the escapement and the gear
pit: lit, warm), **conduit** (the pendulum shaft, the Hall of Keepers, the
wells: dark bronze, the light carried by blue-green glass pipes), **ember**
(the crown and the heart: near black, low gold). Ground saturation stays near
0.3; saturated brass is kept for the things to look at (gears, winders, lamps).

Palettes (the same roles in every dressing):
  1 ground   ink, seam, plate ramp (5, quiet), brass (3, saturated), glow (2),
             shadow, polished wear, glint
  2 wall     outline, iron frame ramp (6), panel ramp (4), pipe light (4: cycled,
             the conduit pulse running along every pipe)
  3 machine  ink, dark iron (4), brass ramp (6: gears, winders, the pit's
             machinery), teeth (4: cycled, so the wall gears and the gears in the
             pit turn a quarter tooth at a time, the Clock's tick)
  4 stone    the keepers' statues and plinths: outline, stone ramp (6), bronze
             (3), the plinth flames (3: cycled), soot, two spare
  5 lamp     the fort's fire palette (lamp stands, the kept lamps)
  6 cloth    the Hall's runner and the heart's face gold
Tiles that mix palettes go to palette 7 (Tileset.unify).

What this file adds to the kit:
  - floor `plate` (16 px base, unused on maps) and the real floor, painted per
    room by `plate_floor`: 32x16 riveted plates, staggered, seams one step
    darker, rivets at the corners, a bevel lit upper left, polished wear by the
    doors and winders, quiet in the middle; `tread` (cast lozenge plate) for
    ramps and walkways; `runner` (the Hall's carpet).
  - mass `pit`: machinery falling away into the dark (big gears, shafts, chains)
    in place of the old diamond wallpaper; plain ink in rooms with no depth.
  - wall kinds `machine` (iron frames, brass panels, gauges, pipes),
    `pipes` (bundles of conduit pipes), `works` (exposed gear trains).
  - wall features `gearwall` (a turning gear in relief), `conduit` (a glowing
    pipe), `alcove` (a recess with a lit lip), `dialwall` (a small dial).
  - decals: shutters, partitions, great gears (rim with depth, teeth, six
    spokes, one spoke bridge, the pit seen between the spokes, a cast shadow),
    winders (person-sized crank wheels), pawls, statues (fourteen kinds),
    wells (lit and dark), the dial, the lift, the chair, the lamp stands, the
    clock face, the Regulator at rest.
  - alternate states with their own blocks (`alts` entries (name, changes,
    cells, 'set')): every listed cell is copied for every state, so a script
    can go from any state to any other (the gears' even/odd, tick/tock).
Layout goes to build/gfx/clock_rooms.json (+ ':alts').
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

ROOMS_JSON = 'clock_rooms.json'


C = TF.C
P = TF.P
H = TT.H


# ---------------------------------------------------------------------------
# the three dressings
def _dress(g, w, m, s, lamp, cl):
    return [H(*g), H(*w), H(*m), H(*s), H(*lamp), H(*cl)]


# lamp palette: the fort's fire palette (5) with its flames (6-8, cycled)
# art r35 ("the lamp core toggles on/off in the hold", 2/3): the flame cycle's three colours sit closer (amber-gold,
# gold, pale gold; were orange, gold, near-white) and step every 10 frames, so the core breathes instead of blinking;
# art r36 ("now reads static", 3/3): half a step wider (8 frames a step and a full step wider read as a blink, 0/3)
LAMP = ('#100804', '#4a2c10', '#7a5020', '#b08030', '#e0b850', '#f8ac48', '#f8d070', '#fdeeb0',
        '#1a1a1e', '#3a3a40', '#c03020', '#80d0e0', '#4a6a70', '#e86a20', '#f0f0e0')

DRESS = {
    'brass': _dress(
        # 1 ground: ink, seam, plate (5), brass (3), glow (2), shadow, wear, glint
        ('#100c18', '#2a221e', '#3e352e', '#51463b', '#65594a', '#7b6d5a', '#93836c', '#70481c',
         '#b0802e', '#e4be66', '#1a5a5e', '#5ccabc', '#1c1618', '#a49478', '#f0e0b0'),
        # 2 wall: outline, iron (6), panels (4), pipe light (4, cycled)
        ('#0c0a10', '#1a1820', '#2a2730', '#3c3840', '#524c52', '#6a6266', '#847a7a', '#4a3a26',
         '#5e4a30', '#76603e', '#92784e', '#164c52', '#24808a', '#58d0c8', '#24808a'),
        # 3 machine: ink, dark iron (4), brass (6), teeth (4, cycled)
        ('#100c18', '#1e1a22', '#2e2a2e', '#423c3a', '#5a5048', '#5a3a14', '#7e5520', '#a8762c',
         '#cc9a3e', '#e8c066', '#f8e4a4', '#e8c066', '#1a1620', '#100c18', '#5e3e16'),
        # 4 stone: outline, stone (6), bronze (3), flame (3, cycled), soot, spare
        ('#1a1418', '#3a343a', '#524c50', '#6c6668', '#888282', '#a6a09c', '#c8c2ba', '#3c2a1a',
         '#6a4a28', '#9a7444', '#f89838', '#f8d070', '#fff4c0', '#241c1c', '#7a5020'),
        LAMP,
        # 6 cloth: outline, runner (4: deep red), gold (2), spare
        ('#100810', '#3a1418', '#521e20', '#6e2a26', '#8a3a2e', '#a87a34', '#d8b05a', '#2a2a30',
         '#40404a', '#5a5a66', '#7a7a86', '#9a9aa6', '#c0c0ca', '#e0e0e8', '#f0e8d0'),
    ),
    'conduit': _dress(
        ('#0c0a14', '#1c1a1c', '#2a2726', '#373230', '#46403b', '#57504a', '#6a625a', '#5e3e18',
         '#987028', '#cca856', '#145a62', '#48d8d0', '#121014', '#7e7464', '#d8f0e8'),
        ('#08080e', '#121218', '#1c1c24', '#282830', '#36363e', '#46464e', '#585860', '#2e2a26',
         '#3c3630', '#4c443a', '#5e5446', '#0e4048', '#1a7078', '#50e0d8', '#1a7078'),
        ('#0c0a14', '#16141c', '#222026', '#302c2e', '#423c3a', '#4e3414', '#6c4c1c', '#906828',
         '#b08838', '#d0ac5c', '#ecd8a0', '#d0ac5c', '#906828', '#222026', '#0c0a14'),
        ('#121016', '#262c3a', '#3a4254', '#525c70', '#6e7a8c', '#929eae', '#bcc6d0', '#302418',   # art r11: stone cooler + lighter (statues read off the floor)
         '#5a4226', '#86683e', '#f89838', '#f8d070', '#fff4c0', '#1a1618', '#3e8676'),   # 15: verdigris (r8)
        LAMP,
        ('#0c0810', '#2a1018', '#3e161e', '#561e24', '#70282c', '#94702e', '#c8a050', '#202028',
         '#32323c', '#46465a', '#5e5e70', '#7a7a8a', '#9e9eac', '#c4c4d0', '#e0dcd0'),
    ),
    'ember': _dress(
        ('#0a0610', '#1a1210', '#251a16', '#30221c', '#3e2c22', '#4e382a', '#604632', '#6a3a10',
         '#b07024', '#f0b848', '#7a3a10', '#f0a040', '#0e0a0c', '#7a5c40', '#fff0b0'),
        ('#08060a', '#120c0e', '#1c1416', '#281c1c', '#342624', '#42302c', '#543e34', '#3a2414',
         '#4e301a', '#663e20', '#7e4e28', '#5a2a0e', '#9a5418', '#f0a840', '#9a5418'),
        ('#0a0610', '#160e10', '#221816', '#30221c', '#402e24', '#5a3410', '#7e4c18', '#a86c24',
         '#d0903a', '#f0b858', '#fff0b0', '#f0b858', '#a86c24', '#221816', '#0a0610'),
        ('#100c10', '#282024', '#3a3034', '#4e4446', '#665a58', '#80726c', '#9e8e84', '#30200e',
         '#5a3c1a', '#8a6230', '#f89838', '#f8d070', '#fff4c0', '#160e0e', '#6a4420'),
        LAMP,
        ('#0a0608', '#2a0e10', '#3e1416', '#561c1c', '#702822', '#a86a20', '#f0b848', '#1a1416',
         '#2a2024', '#3c3034', '#504246', '#685a5c', '#867674', '#a8968c', '#e8d8b8'),
    ),
}


def _desat(pals, k, keep=(4,)):
    """The dressing with every colour pulled k of the way to its grey (palettes in keep untouched)."""
    out = []
    for i, pal in enumerate(pals):
        if i in keep:
            out.append(pal)
            continue
        q = []
        for c in pal:
            l = 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
            q.append(tuple(int(round(l + (v - l) * (1 - k))) for v in c))
        out.append(q)
    return out


DRESS['ember_low'] = _desat(DRESS['ember'], 0.4)     # the crown: sat 0.60 in review r2, budget 0.35-0.40


def _grey_plates(pals, k, slots=(2, 3, 4, 5, 6, 7, 13, 14)):
    """The ground palette's plate, seam, shadow and wear slots pulled k toward grey (brass and glow stay)."""
    g = list(pals[0])
    for i in slots:
        c = g[i]
        l = 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
        g[i] = tuple(int(round(l + (v - l) * (1 - k))) for v in c)
    return [g] + list(pals[1:])


# review r2: the brass rooms' plate floors ran 0.36-0.41 saturation on screen (STYLE_GUIDE ground budget 0.35);
# grey the plates, keep the saturated brass for the things to look at
for _d in ('brass', 'ember', 'ember_low'):
    DRESS[_d] = _grey_plates(DRESS[_d], 0.45)
# review r4: the shaft's teal grilles competed with the bob: its own dressing with the pipe light a step lower
DRESS['conduit_q'] = [list(p) for p in DRESS['conduit']]
DRESS['conduit_q'][1][12:16] = [(10, 44, 50), (18, 82, 88), (44, 150, 146), (18, 82, 88)]
DRESS['conduit_q'] = [tuple(p) if isinstance(DRESS['conduit'][i], tuple) else p for i, p in enumerate(DRESS['conduit_q'])]
# Ch8 art r38b (Hall statues flat grey, 3/3): the Keepers' Hall gets its own stone, a warm lamp-lit limestone
# (the cool blue-grey of art r11 read as flat grey at 1x); value steps kept so they still stand off the floor,
# and the conduit's teal rim and verdigris now play against warm stone instead of grey
DRESS['conduit_h'] = [list(p) for p in DRESS['conduit']]
DRESS['conduit_h'][3][2:8] = [(40, 32, 34), (64, 52, 48), (96, 80, 66), (134, 114, 90), (176, 152, 118), (218, 200, 162)]
DRESS['conduit_h'] = [tuple(p) if isinstance(DRESS['conduit'][i], tuple) else p for i, p in enumerate(DRESS['conduit_h'])]
# ground palette roles (index into palette 1)
OUT, SEAM = P(1, 1), P(1, 2)
PL = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]       # plate, dark -> light (quiet)
BR = [P(1, 8), P(1, 9), P(1, 10)]                         # brass, saturated (things to look at)
GLOW = [P(1, 11), P(1, 12)]                               # conduit light
SH, WEAR, GLINT = P(1, 13), P(1, 14), P(1, 15)
# wall palette roles
W_OUT = P(2, 1)
IRONW = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6), P(2, 7)]
PANEL = [P(2, 8), P(2, 9), P(2, 10), P(2, 11)]
PULSE = [P(2, 12), P(2, 13), P(2, 14), P(2, 15)]          # cycled
# machine palette roles
M_INK = P(3, 1)
MI = [P(3, 2), P(3, 3), P(3, 4), P(3, 5)]                 # dark iron
MB = [P(3, 6), P(3, 7), P(3, 8), P(3, 9), P(3, 10), P(3, 11)]   # brass ramp
TEETH = [P(3, 12), P(3, 13), P(3, 14), P(3, 15)]          # cycled
# stone palette roles
S_OUT = P(4, 1)
ST = [P(4, 2), P(4, 3), P(4, 4), P(4, 5), P(4, 6), P(4, 7)]
BZ = [P(4, 8), P(4, 9), P(4, 10)]
FLM = [P(4, 11), P(4, 12), P(4, 13)]                      # cycled
SOOT = P(4, 14)
VERD = P(4, 15)                                           # art r8: verdigris/rim (conduit)
# lamp palette roles (the fort's fire palette)
L_OUT = P(5, 1)
LBR = [P(5, 2), P(5, 3), P(5, 4), P(5, 5)]
LFL = [P(5, 6), P(5, 7), P(5, 8)]                          # cycled
LIRON = [P(5, 9), P(5, 10)]
# cloth palette roles
CL_OUT = P(6, 1)
RUN = [P(6, 2), P(6, 3), P(6, 4), P(6, 5)]
GOLD = [P(6, 6), P(6, 7)]
FACE = [P(6, 8), P(6, 9), P(6, 10), P(6, 11), P(6, 12), P(6, 13), P(6, 14), P(6, 15)]

# palette cycles: (palette, first slot, count, period in frames)
CYCLES = [(2, 12, 4, 6),     # the conduit pulse along every pipe
          (3, 12, 4, 7),     # gear teeth: a quarter tooth a step (art r7: 20 frames a step read as a strobe)
          (4, 11, 3, 7),     # plinth flames
          (5, 6, 3, 10)]     # lamp flames (art r35: 7 -> 10 frames a step)


def _np_canvas(arr):
    cv = Canvas(arr.shape[1], arr.shape[0])
    cv.px = arr.astype(int).tolist()
    return cv


def _grid(h, w):
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    return xs + 0.5, ys + 0.5


BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def _bay(h, w):
    return np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]


def _shade(mask, xs, ys, cx, cy, rx, ry):
    """Light from the upper left on a rounded form: 0 (shadow) .. 1 (lit)."""
    nx = (xs - cx) / max(rx, 1)
    ny = (ys - cy) / max(ry, 1)
    return np.clip(0.55 - 0.5 * nx - 0.45 * ny, 0, 1)


# ---------------------------------------------------------------------------
# floors
def plate_tex(seed):
    """The ground metatile (16 px, rarely used: every room paints its own
    floor with plate_floor)."""
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            c.set(x, y, PL[2])
    for x in range(16):
        c.set(x, 15, PL[0])
    return c


def tread_tex(seed):
    """Cast tread plate (ramps, walkways): raised lozenges in staggered rows."""
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            c.set(x, y, PL[1])
            lx, ly = x % 8, y % 8
            if (y // 8) % 2:
                lx = (x + 4) % 8
            if (lx, ly) in ((2, 4), (3, 3), (4, 2)):
                c.set(x, y, PL[3] if (lx, ly) != (2, 4) else PL[4])
            elif (lx, ly) in ((3, 4), (4, 3), (5, 2)):
                c.set(x, y, PL[0])
    return c


def plate_floor(H_, W_, seed, pw=32, ph=32, wear_pts=(), quiet=None, stagger=False, mottle=False):
    """A whole room's floor: riveted plates pw x ph in staggered rows, seams one
    step darker than the plate, rivets at the corners (lit dot over a dark
    dot), a bevel (top and left edges one step lighter, bottom and right one
    darker), a few plates a step darker or lighter, polished wear round
    wear_pts ((x, y, radius) in px)."""
    r = random.Random(seed)
    xs, ys = _grid(H_, W_)
    bay = _bay(H_, W_)
    out = np.full((H_, W_), PL[2], int)
    row = (ys // ph).astype(int)
    off = np.where(row % 2 == 1, pw // 2 if stagger else 0, 0)
    lx = ((xs + off) % pw).astype(int)
    ly = (ys % ph).astype(int)
    col = ((xs + off) // pw).astype(int)
    # per-plate tone: mostly the middle step, some a step off
    tones = {}
    for rr in range(H_ // ph + 2):
        for cc in range(W_ // pw + 3):
            t = r.random()
            tones[(rr, cc)] = 3 if t < 0.12 else 2      # review r4: fewer dark squares; art r18: none (lone dark plates read as misplaced shadow tiles in the Hall)
            if mottle:                  # Ch8 art r13 (escapement/gears a wide plain grid, 3/3): long staggered plates
                tones[(rr, cc)] = 1 if t < 0.22 else (3 if t < 0.40 else 2)   # in a worn patchwork of three tones
    tone = np.vectorize(lambda a, b: tones.get((a, b), 2))(row, col)
    base = np.array(PL)[tone]
    lighter = np.array(PL)[np.minimum(tone + 1, 4)]
    darker = np.array(PL)[np.maximum(tone - 1, 0)]
    out[:] = base
    out[(ly == 1) | (lx == 1)] = lighter[(ly == 1) | (lx == 1)]
    out[(ly == ph - 2) | (lx == pw - 2)] = darker[(ly == ph - 2) | (lx == pw - 2)]
    out[(ly == 0) | (lx == 0)] = SEAM
    # rivets just inside each corner
    for (rx, ry) in ((3, 3), (pw - 4, 3), (3, ph - 4), (pw - 4, ph - 4), (pw // 2, 3), (pw // 2, ph - 4)):
        m = (lx == rx) & (ly == ry)
        out[m] = PL[4]
        m2 = (lx == rx + 1) & (ly == ry + 1)
        out[m2] = PL[0]
    # review r4: plate variants: studded tread plate, an oil stain, a crack
    for rr in range(H_ // ph + 1):
        for cc in range(W_ // pw + 1):
            v = r.random()
            x0, y0 = cc * pw, rr * ph
            if v > 0.2 or (quiet is not None and quiet[min(H_ - 1, y0 + ph // 2), min(W_ - 1, x0 + pw // 2)]):
                continue
            sub = out[y0:y0 + ph, x0:x0 + pw]
            if sub.shape != (ph, pw):
                continue
            sx, sy = np.mgrid[0:ph, 0:pw][1], np.mgrid[0:ph, 0:pw][0]
            inside = (sx > 2) & (sx < pw - 3) & (sy > 2) & (sy < ph - 3)
            if v < 0.08:                                    # tread: raised lozenges
                m = inside & (((sx + 2 * sy) % 8) == 0) & ((sy % 4) == 1)
                sub[m] = PL[4]
                sub[np.roll(m, 1, 0) & inside] = PL[1]
            elif v < 0.12:                                  # (r5: a brass inlay band read as an orphan gold dash)
                continue
            elif v < 0.135:                                 # an oil stain (art r9: a ragged smear, not a stamped disc)
                cx, cy = r.uniform(9, pw - 9), r.uniform(9, ph - 9)
                m = np.zeros_like(inside)
                for _ in range(4):
                    ox, oy = cx + r.uniform(-5, 5), cy + r.uniform(-3, 3)
                    m |= np.hypot((sx - ox) / r.uniform(1.5, 4.5), (sy - oy) / r.uniform(1, 2.5)) < 1
                sub[inside & m] = PL[1]
            else:                                           # a crack
                yy = r.randrange(6, ph - 6)
                for i in range(r.randrange(8, pw - 6)):
                    x = 4 + i
                    y = yy + (i // 4) * (1 if r.random() < 0.6 else -1) // 2
                    if 0 <= y < ph and x < pw:
                        sub[y, x] = SEAM
    # wear: polished where feet go (dithered edge)
    for (wx, wy, wr) in wear_pts:
        d = np.hypot((xs - wx) / wr, (ys - wy) / (wr * 0.7))
        m = (d < 1) & (bay < (1 - d) * 1.2) & (out != SEAM)
        out[m] = np.where(out[m] >= PL[3], WEAR, np.array(PL)[np.minimum(np.searchsorted(PL, out[m]) + 1, 4)])
    # a few scratches and dents on some plates, never in the quiet middle
    for _ in range(W_ * H_ // 2200):
        x0, y0 = r.randrange(W_), r.randrange(H_)
        if quiet is not None and quiet[min(H_ - 1, y0), min(W_ - 1, x0)]:
            continue
        ln = r.randrange(3, 7)
        for i in range(ln):
            x, y = x0 + i, y0 + (i // 3)
            if 0 <= x < W_ and 0 <= y < H_ and out[y, x] != SEAM:
                out[y, x] = PL[0] if i % 2 else PL[1]
    return out


def runner_paint(col, F, xs, ys, x0, x1, y0, y1):
    """The Hall's runner: deep red with a gold border and a woven step."""
    m = F & (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)
    e = np.minimum(np.minimum(xs - x0, x1 - xs), np.minimum(ys - y0, y1 - ys))
    field = np.where(((xs.astype(int) // 4 + ys.astype(int) // 4) % 2) == 0, RUN[1], RUN[2])
    field = np.where((ys.astype(int) % 16) == 8, RUN[3], field)
    col[m] = field[m]
    col[m & (e < 4)] = RUN[0]
    col[m & (e < 3) & (e >= 2)] = GOLD[1]
    col[m & (e < 2) & (e >= 1)] = GOLD[0]
    col[m & (e < 1)] = CL_OUT
    return m


def pit_tex():
    """The 16 px void (out-of-map mass in rooms without depth): plain ink."""
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            c.set(x, y, OUT)
    return c


def gear_px(R, teeth, spokes=6, hub=None, rim=None, depth=0, cycling=False, dim=0, spoke_w=3):
    """A gear seen from above, as (colour array, mask): toothed rim lit upper
    left, spokes, hub with an axle cap; depth px of rim side showing below
    (the gear's thickness, seen a little from the south). dim steps the brass
    down (for gears deep in the pit). cycling: teeth in the TEETH slots so the
    palette cycle turns it."""
    hub = hub or max(3, R // 5)
    rim = rim or max(3, R // 6)
    S = 2 * R + 6
    h = S + depth
    xs, ys = _grid(h, S)
    cx = cy = S / 2
    dx, dy = xs - cx, ys - cy
    d = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    out = np.zeros((h, S), int)
    B = [MB[max(0, i - dim)] for i in range(6)]
    tooth_t = (np.floor((a + math.pi) / (2 * math.pi) * teeth * 2) % 2) == 0
    toothm = (d > R - 0.5) & (d <= R + 2.5) & tooth_t
    body = d <= R
    # the side of the gear (its thickness) below the face
    if depth:
        for k in range(depth, 0, -1):
            m = (np.hypot(dx, dy - k) <= R + (2.5 if True else 0)) & ~(body | toothm)
            tt = (np.floor((np.arctan2(dy - k, dx) + math.pi) / (2 * math.pi) * teeth * 2) % 2) == 0
            m &= (np.hypot(dx, dy - k) <= R) | tt
            out[m & (out == 0)] = MI[1] if k < depth else M_INK
    lit = _shade(body, xs, ys, cx, cy, R, R)
    ring = body & (d > R - rim)
    out[ring] = np.where(lit[ring] > 0.62, B[4], np.where(lit[ring] > 0.4, B[3], np.where(lit[ring] > 0.22, B[2], B[1])))
    out[ring & (d > R - 1.2)] = B[1]
    out[ring & (d < R - rim + 1.2)] = B[0]
    if cycling:
        k4 = (np.floor((a + math.pi) / (2 * math.pi) * teeth * 4) % 4).astype(int)
        tc = np.array(TEETH)[k4]
        tz = (d > R - 0.5) & (d <= R + 2.5)
        out[tz] = tc[tz]
    else:
        out[toothm] = np.where(lit[toothm] > 0.45, B[3], B[1])
    # spokes
    inner = body & (d <= R - rim)
    sp = np.zeros_like(inner)
    for k in range(spokes):
        t = k * 2 * math.pi / spokes + 0.3
        across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
        along = dx * math.cos(t) + dy * math.sin(t)
        sp |= inner & (across < spoke_w / 2 + 0.3) & (along > 0)
    out[sp] = np.where(lit[sp] > 0.5, B[3], B[2])
    edge = sp & ~(np.roll(sp, 1, 0) & np.roll(sp, -1, 0) & np.roll(sp, 1, 1) & np.roll(sp, -1, 1))
    out[edge & (ys > cy)] = B[1]
    hubm = d <= hub
    out[hubm] = np.where(lit[hubm] > 0.5, B[4], B[2])
    out[d <= hub * 0.45] = MI[0]
    out[(d <= hub * 0.45) & (dx < 0) & (dy < 0)] = B[5]
    mask = out != 0
    return out, mask


def pit_mass(H_, W_, seed, lights=(), stagger=False):
    """The dark under the machine: big gears and shafts falling away into ink,
    a cool glint here and there. Periodic in 128 px so it costs few tiles.
    lights: (x, y, r) of conduit glow seen far below."""
    P_ = 128
    r = random.Random(seed)
    tile = np.full((P_, P_), M_INK, int)
    xs, ys = _grid(P_, P_)
    # shafts and chains (vertical), far down
    for k in range(3):
        x0 = r.randrange(P_)
        for dxx, cc in ((0, MI[0]), (1, MI[1]), (2, MI[0])):
            tile[:, (x0 + dxx) % P_] = cc
    # gears at three depths: far (dim, small), mid, near (big)
    placed = []
    for depth_, n, rmin, rmax in ((2, 4, 8, 12), (1, 3, 14, 20), (0, 2, 22, 30)):
        for _ in range(n):
            R = r.randrange(rmin, rmax)
            gx, gy = r.randrange(P_), r.randrange(P_)
            arr, m = gear_px(R, teeth=max(8, R // 2), spokes=r.choice((4, 5, 6)), dim=min(5, 3 + depth_),
                             cycling=False)
            # everything down there is in shadow: iron, the near ones' teeth still catch light
            if depth_ == 2:
                arr = np.where(m, MI[0], 0)
                arr[m & (np.roll(m, 1, 0) == 0)] = MI[1]
            elif depth_ == 1:
                arr = np.where(m & ~np.isin(arr, TEETH), np.where(arr >= MB[3], MI[1], MI[0]), arr)
                arr[m & np.isin(arr, TEETH)] = MI[0]
            else:
                arr = np.where(m & ~np.isin(arr, TEETH), np.where(arr >= MB[4], MI[3], np.where(arr >= MB[2], MI[2], MI[1])), arr)
            hh, ww = arr.shape
            for oy in (0, -P_, P_):
                for ox in (0, -P_, P_):
                    y0, x0 = gy - hh // 2 + oy, gx - ww // 2 + ox
                    ya, yb = max(0, y0), min(P_, y0 + hh)
                    xa, xb = max(0, x0), min(P_, x0 + ww)
                    if ya >= yb or xa >= xb:
                        continue
                    sub = arr[ya - y0:yb - y0, xa - x0:xb - x0]
                    sm = m[ya - y0:yb - y0, xa - x0:xb - x0]
                    tile[ya:yb, xa:xb][sm] = sub[sm]
            placed.append((gx, gy, R))
    # a few far glints
    for _ in range(6):
        tile[r.randrange(P_), r.randrange(P_)] = MI[2]
    # art r11 (the wheels tiled in an obvious grid, 2/3): each 128 px band of rows is shifted sideways by a
    # different multiple of 8 px and every other band mirrored, so the repeat no longer lines up (same 8x8 tiles,
    # flips included)
    if not stagger:                    # (the gear pit kept the plain repeat: it lost the blind A/B 1/3)
        return np.tile(tile, (H_ // P_ + 2, W_ // P_ + 2))[:H_, :W_]
    wide = np.tile(tile, (1, W_ // P_ + 3))
    out = np.zeros((H_, W_), int)
    for b in range(H_ // P_ + 1):
        band = wide[:, ::-1] if b % 2 else wide
        sh = (b * 40 + (seed % 5) * 16) % P_
        y0 = b * P_
        out[y0:y0 + P_] = band[:min(P_, H_ - y0), sh:sh + W_]
    return out


# ---------------------------------------------------------------------------
# walls (fh tall strips, periodic)
def machine_strip(w, seed, fh):
    """A wall of the Clock: brass panels in iron frames, rivets along the frames,
    gauges on some panels, a pipe of conduit light every so often (its light
    pulses: PULSE is cycled), a dark plinth at the foot."""
    P_ = 96
    r = random.Random(seed + 9)
    c = TT._wrap(P_, fh)
    for x in range(P_):
        c.set(x, 0, IRONW[5]); c.set(x, 1, IRONW[4]); c.set(x, 2, IRONW[2]); c.set(x, 3, W_OUT)
    x = 0
    while x < P_:
        pw = r.choice((14, 18, 20, 24))
        if P_ - x - pw < 12:
            pw = P_ - x
        for yy in range(4, fh - 4):
            for xx in range(x, x + pw):
                lx = xx - x
                if lx in (0, 1) or yy in (4, 5, fh - 6, fh - 5):
                    col = IRONW[3] if (lx == 1 or yy == 5) else IRONW[1]
                else:
                    t = 1 + (1 if lx == 2 or yy == 6 else 0) - (1 if lx == pw - 1 or yy == fh - 7 else 0)
                    if (yy - 6) < (fh - 12) * 0.4:
                        t += 1                                   # the upper half catches the light
                    col = PANEL[max(0, min(3, t))]
                c.set(xx, yy, col)
        for yy in range(8, fh - 7, 5):
            c.set(x + 1, yy, IRONW[5])
        kind = r.random()
        if kind < 0.3 and pw >= 18:                             # a gauge: glass, needle, bezel
            gx, gy = x + pw // 2, 4 + (fh - 8) // 2 - 1
            for yy in range(gy - 5, gy + 6):
                for xx in range(gx - 5, gx + 6):
                    dd = math.hypot(xx - gx, yy - gy)
                    if dd <= 5.2:
                        c.set(xx, yy, IRONW[1] if dd > 4.2 else (PANEL[3] if dd > 3.4 else IRONW[5]))
            for k in range(4):
                c.set(gx - k // 2, gy - k, IRONW[0])
            c.set(gx, gy, W_OUT)
        elif kind < 0.5 and pw >= 16:                           # a louvred grille
            for yy in range(8, fh - 9, 3):
                for xx in range(x + 4, x + pw - 3):
                    c.set(xx, yy, IRONW[0]); c.set(xx, yy + 1, PANEL[2])
        x += pw
    for k in range(2):                                          # pipes with light in them
        px = r.randrange(P_)
        for yy in range(3, fh - 3):
            c.set(px - 1, yy, IRONW[1]); c.set(px + 3, yy, W_OUT)
            for j in range(3):
                c.set(px + j, yy, PULSE[(yy + 3 - j) % 4] if j == 1 else PULSE[(yy + j) % 4 // 2])
        for yy in (6, fh - 8):
            for xx in range(px - 2, px + 5):
                c.set(xx, yy, IRONW[4]); c.set(xx, yy + 1, IRONW[1])
    for x in range(P_):
        c.set(x, fh - 4, IRONW[2])
        c.set(x, fh - 3, IRONW[1])
        c.set(x, fh - 2, IRONW[0])
        c.set(x, fh - 1, W_OUT)
    return _tile_strip(c, w, fh, P_)


def pipes_strip(w, seed, fh):
    """A wall of conduit pipes: glass tubes in iron clamps, side by side, the
    light pulsing along them (the deep rooms: the light is the pipes')."""
    P_ = 64
    r = random.Random(seed + 5)
    c = TT._wrap(P_, fh)
    for x in range(P_):
        for y in range(fh):
            c.set(x, y, IRONW[0] if y > 3 else IRONW[3 - min(3, y)])
        c.set(x, 3, W_OUT)
    x = 1
    while x < P_ - 3:
        tw = r.choice((4, 5, 6))
        if x + tw > P_ - 1:
            break
        ph = r.randrange(4)
        for y in range(4, fh - 4):
            c.set(x, y, IRONW[2])
            for j in range(1, tw - 1):
                core = j == (tw - 1) // 2
                c.set(x + j, y, PULSE[(y // 2 + ph + (0 if core else 2)) % 4] if core else PULSE[0])
            c.set(x + tw - 1, y, W_OUT)
        x += tw + r.choice((1, 2, 3))
    for yy in (7, 8, fh // 2, fh // 2 + 1, fh - 9, fh - 8):
        for xx in range(P_):
            if yy in (7, fh // 2, fh - 9):
                c.set(xx, yy, IRONW[4])
            else:
                c.set(xx, yy, IRONW[1])
    for x in range(P_):
        c.set(x, fh - 4, IRONW[2]); c.set(x, fh - 3, IRONW[1]); c.set(x, fh - 2, IRONW[0]); c.set(x, fh - 1, W_OUT)
    return _tile_strip(c, w, fh, P_)


def works_strip(w, seed, fh):
    """Exposed clockwork in the wall: a train of gears meshing behind an iron
    frame, their teeth turning with the tick (TEETH cycle). 384 px before it
    repeats (review r2: the 128 px train read as one strip)."""
    P_ = 384
    r = random.Random(seed + 2)
    c = TT._wrap(P_, fh)
    for x in range(P_):
        for y in range(fh):
            c.set(x, y, IRONW[0])
        c.set(x, 0, IRONW[5]); c.set(x, 1, IRONW[4]); c.set(x, 2, IRONW[2]); c.set(x, 3, W_OUT)
    arr = np.zeros((fh, P_), int)
    x = 6
    while x < P_ - 6:
        R = r.choice((5, 7, 9, 11, 12, 12))
        g, m = gear_px(R, teeth=max(8, R), spokes=r.choice((3, 4, 5, 6)), cycling=True, spoke_w=2)
        hh, ww = g.shape
        y0 = 4 + (fh - 8 - hh) // 2 + r.randrange(-2, 3)
        for yy in range(hh):
            for xx in range(ww):
                if m[yy, xx] and 4 <= y0 + yy < fh - 4:
                    arr[y0 + yy, (x + xx) % P_] = g[yy, xx]
        x += ww - 2
    for y in range(fh):
        for x in range(P_):
            if arr[y, x]:
                c.set(x, y, int(arr[y, x]))
    for x in range(P_):
        c.set(x, fh - 4, IRONW[3]); c.set(x, fh - 3, IRONW[1]); c.set(x, fh - 2, IRONW[0]); c.set(x, fh - 1, W_OUT)
    x = 0
    while x < P_ - 2:                                           # frame posts at uneven spacing
        for y in range(4, fh - 4):
            c.set(x, y, IRONW[3]); c.set(x + 1, y, IRONW[1])
        x += r.choice((24, 32, 40, 56))
    return _tile_strip(c, w, fh, P_)


def shaft_strip(w, seed, fh):
    """The light wells' wall (review r3: they had the shaft's teal grille): the same ashlar as the Hall,
    with a tall lancet of pale glass every 64 px where the light comes down the wells."""
    return niche_strip(w, seed, fh, glass=True)


def niche_strip(w, seed, fh, glass=False):
    """The Hall of Keepers' wall: dark ashlar in courses, an arched niche every 48 px with a
    small lamp burning in it (flames cycle: FLM), soot above each flame, a plinth course at the foot.
    glass=True: the wells' wall, a leaded lancet of pale glass in each niche instead of the lamp."""
    P_ = 128 if glass else 96
    r = random.Random(seed + 4)
    c = TT._wrap(P_, fh)
    for x in range(P_):
        c.set(x, 0, ST[4]); c.set(x, 1, ST[3]); c.set(x, 2, ST[1]); c.set(x, 3, S_OUT)
    y = 4
    row = 0
    while y < fh - 5:
        bh = min(7, fh - 5 - y)
        x = (row * 7) % 13
        x = -x
        while x < P_:
            bw = r.choice((12, 14, 16, 18))
            tone = r.choice((1, 2, 2, 3))
            for yy in range(y, y + bh):
                for xx in range(x, x + bw):
                    if 0 <= xx < P_:
                        lx, ly = xx - x, yy - y
                        if lx == 0 or ly == bh - 1:
                            col = ST[0]                                  # mortar
                        elif ly == 0:
                            col = ST[min(5, tone + 2)]                   # lit top edge
                        else:
                            col = ST[tone]
                        c.set(xx, yy, col)
            x += bw
        y += bh
        row += 1
    for nx in range(24, P_, 64 if glass else 48):                        # the niches
        top, bot = (4, fh - 6) if glass else (6, fh - 7)
        for yy in range(top, bot):
            for xx in range(nx - 8, nx + 8):
                ax = abs(xx - nx + 0.5)
                inside = (yy - top) >= 7 - math.sqrt(max(0.0, 49 - ax * ax)) if ax < 7 else False
                rim = ax < 8.5 and not inside and (yy - top) >= 6 - math.sqrt(max(0.0, 64 - ax * ax))
                if inside and glass:
                    # leaded glass: a mullion down the middle, a lead every 5 lines, bright at the top
                    lead = abs(xx - nx + 0.5) < 1 or (yy - top) % 5 == 0 or ax > 5.5
                    c.set(xx, yy, ST[1] if lead else (ST[5] if yy < top + (bot - top) // 2 else ST[4]))
                elif inside:
                    c.set(xx, yy, S_OUT if ax > 4 or yy < top + 4 else ST[0])
                elif rim:
                    c.set(xx, yy, BZ[0] if xx < nx else ST[0])
        for xx in range(nx - 7, nx + 7):                                 # the sill
            c.set(xx, bot, BZ[1]); c.set(xx, bot - 1, BZ[2] if xx < nx else BZ[1])
        if glass:
            for xx in range(nx - 6, nx + 6):                             # the glass's light on the sill
                c.set(xx, bot - 1, ST[5])
            continue
        for xx in range(nx - 3, nx + 3):                                 # the lamp bowl
            c.set(xx, bot - 2, BZ[1]); c.set(xx, bot - 3, BZ[2])
        for yy, half, col in ((bot - 4, 2, FLM[0]), (bot - 5, 2, FLM[1]), (bot - 6, 1, FLM[2]),
                              (bot - 7, 1, FLM[1]), (bot - 8, 0, FLM[2]), (bot - 9, 0, FLM[0])):
            for xx in range(nx - half - 1, nx + half):
                c.set(xx, yy, col)
        for yy in range(top + 2, bot - 10):                              # soot above the flame
            if r.random() < 0.6:
                c.set(nx - 1 + r.randrange(2), yy, SOOT)
    for x in range(P_):
        c.set(x, fh - 4, ST[3]); c.set(x, fh - 3, ST[2]); c.set(x, fh - 2, ST[1]); c.set(x, fh - 1, S_OUT)
    if not glass:
        # art r6 P2 (the Hall read as a stone castle, not part of the clock): a riveted bronze band under the
        # cap and over the plinth course, and a toothed bronze wheel let into the wall between each two niches
        for x in range(P_):
            c.set(x, 4, BZ[2]); c.set(x, 5, BZ[0] if x % 8 else BZ[2])
            c.set(x, fh - 5, BZ[1] if x % 8 else BZ[2])
        gy = (6 + fh - 7) // 2 + 1
        for gx in range(0, P_, 48):
            for yy in range(gy - 8, gy + 9):
                for xx in range(gx - 8, gx + 9):
                    dx, dy = xx - gx, yy - gy
                    d = math.hypot(dx, dy)
                    tooth = (math.floor((math.atan2(dy, dx) + math.pi) / (2 * math.pi) * 20) % 2) == 0
                    X_ = xx % P_
                    if d <= 5.2 or (d <= 6.6 and tooth):
                        lit = dx + dy < 0
                        col = BZ[2] if lit else BZ[1]
                        if d <= 3.6:
                            col = ST[0]                                  # the web, dark
                        if (d <= 3.6) and (abs(dx) < 0.8 or abs(dy) < 0.8):
                            col = BZ[0]                                  # four spokes
                        if d <= 1.4:
                            col = BZ[2]
                        c.set(X_, yy, col)
                    elif d <= 7.6 and (dx + dy > 0):
                        c.set(X_, yy, ST[0])                             # its shadow in the wall
    return _tile_strip(c, w, fh, P_)


def _tile_strip(c, w, fh, P_):
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            v = c.px[y][x % P_]
            out.px[y][x] = v if v else IRONW[0]
    return out


# ---------------------------------------------------------------------------
# wall features (32 px tall)
def gearwall_face(seed):
    """A great gear turning in a round housing in the wall (its teeth cycle)."""
    c = Canvas(32, 32)
    g, m = gear_px(12, teeth=14, spokes=6, cycling=True)
    ox = (32 - g.shape[1]) // 2
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - 15.5, y - 15.5)
            if d <= 15.5:
                c.set(x, y, IRONW[0] if d < 14.5 else (IRONW[4] if x + y < 31 else IRONW[1]))
    for y in range(g.shape[0]):
        for x in range(g.shape[1]):
            if m[y, x] and 0 <= y + 1 < 32:
                c.set(x + ox, y + 1, int(g[y, x]))
    return c


def governor_face(seed):
    """A flyball governor on the wall: a brass spindle, two balls flung out on arms, the collar."""
    c = Canvas(32, 32)
    for y in range(32):
        for x in range(32):
            c.set(x, y, IRONW[0])
    for y in range(2, 30):                                       # the spindle
        c.set(15, y, MB[4]); c.set(16, y, MB[2]); c.set(17, y, MB[1])
    for x in range(9, 24):                                       # the head and the collar
        c.set(x, 3, MB[3]); c.set(x, 4, MB[1])
    for x in range(12, 21):
        c.set(x, 19, MB[4]); c.set(x, 20, MB[2])
    for side in (-1, 1):                                         # the arms and the balls
        for k in range(11):
            ax, ay = 16 + side * (1 + k * 0.85), 5 + k * 1.1
            c.set(int(ax), int(ay), MB[3])
            bx, by = 16 + side * (1 + k * 0.6), 19 - k * 0.9
            c.set(int(bx), int(by), MB[1])
        bcx, bcy = 16 + side * 10, 16
        for y in range(bcy - 4, bcy + 5):
            for x in range(bcx - 4, bcx + 5):
                d = math.hypot(x - bcx, y - bcy)
                if d <= 4.2:
                    lit = (bcx - x) * 0.18 + (bcy - y) * 0.18 + 2.6 - d * 0.25
                    c.set(x, y, MB[max(0, min(5, int(round(lit))))])
    for x in range(10, 23):                                      # the base
        c.set(x, 29, IRONW[3]); c.set(x, 30, IRONW[1])
    return c


def gauge_face(seed):
    """A pressure gauge in a brass bezel: pale dial, ticks, a needle in the red."""
    c = Canvas(32, 32)
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - 15.5, y - 14.5)
            if d <= 12:
                c.set(x, y, MB[1] if d > 11 else (MB[4] if (d > 10 and x + y < 30) else (MB[2] if d > 10 else PANEL[3])))
    for k in range(9):                                           # ticks round 270 degrees
        t = math.radians(225 - k * 33.75)
        for rr in (8.2, 9.2):
            c.set(int(round(15.5 + rr * math.cos(t))), int(round(14.5 - rr * math.sin(t))), IRONW[0])
    t = math.radians(-20)
    for rr in range(0, 9):
        c.set(int(round(15.5 + rr * math.cos(t))), int(round(14.5 - rr * math.sin(t))), M_INK)
    c.set(15, 14, MB[4]); c.set(16, 14, MB[2])
    for y in range(26, 31):                                      # the pipe it hangs on
        c.set(15, y, IRONW[3]); c.set(16, y, IRONW[1])
    return c


def conduit_face(seed):
    """A fat glass pipe of conduit light up the wall, in iron clamps; its light
    pulses upward (PULSE cycled)."""
    c = Canvas(12, 32)
    for y in range(32):
        c.set(1, y, W_OUT); c.set(2, y, IRONW[2]); c.set(9, y, IRONW[1]); c.set(10, y, W_OUT)
        for x in range(3, 9):
            core = 4 <= x <= 6
            c.set(x, y, PULSE[(y // 2 + (0 if core else 2)) % 4] if core else PULSE[0])
        c.set(4, y, PULSE[(y // 2 + 1) % 4])
    for y in (4, 16, 27):
        for x in range(0, 12):
            c.set(x, y, IRONW[4]); c.set(x, y + 1, IRONW[2]); c.set(x, y + 2, W_OUT)
    return c


def alcove_face(seed):
    """A recess in the shaft wall: dark inside, an iron arch lit on its upper
    left (the pendulum swings past it)."""
    c = Canvas(32, 32)
    for y in range(32):
        for x in range(32):
            dx = x - 15.5
            top = 6 + (dx * dx) / 30
            if y >= top and 3 <= x <= 28:
                c.set(x, y, W_OUT if (y > top + 2 and 5 <= x <= 26) else (IRONW[5] if dx < 0 else IRONW[2]))
            if y >= top + 3 and 6 <= x <= 25:
                c.set(x, y, W_OUT if y < 20 else IRONW[0])
    return c


def dialwall_face(seed):
    """A small dial set in the wall: twelve ticks and two hands."""
    c = Canvas(24, 32)
    for y in range(32):
        for x in range(24):
            d = math.hypot(x - 11.5, y - 14.5)
            if d <= 10.5:
                c.set(x, y, IRONW[1] if d > 9.5 else (PANEL[3] if d > 8.5 else PANEL[1]))
    for k in range(12):
        a = k * math.pi / 6
        c.set(int(11.5 + 7.5 * math.cos(a)), int(14.5 + 7.5 * math.sin(a)), PANEL[3])
    for t in range(6):
        c.set(11, 14 - t, IRONW[0])
    for t in range(4):
        c.set(11 + t, 14 + t // 2, IRONW[0])
    return c


TF.FEATURES['gearwall'] = gearwall_face
TF.FEATURES['governor'] = governor_face
TF.FEATURES['gauge'] = gauge_face
TF.FEATURES['conduit'] = conduit_face
TF.FEATURES['alcove'] = alcove_face
TF.FEATURES['dialwall'] = dialwall_face


# ---------------------------------------------------------------------------
# decals
def shutter_decal(w, h, horizontal=False, open_=False):
    """A brass shutter across a doorway: heavy bars in a frame; open = only the
    frame's two posts (or lintels) and a slot in the floor."""
    out = np.zeros((h, w), int)
    if horizontal:
        out[:3, :] = MB[1]; out[h - 3:, :] = MB[1]
        out[0, :] = M_INK; out[h - 1, :] = M_INK
        out[1, :] = MB[3]
        if open_:
            out[3:h - 3, :] = 0
            out[h // 2, :] = SEAM
        else:
            for x in range(0, w, 4):
                out[3:h - 3, x:x + 3] = MB[2]
                out[3:h - 3, x + 2] = MB[0]
                out[3, x:x + 3] = MB[4]
    else:
        out[:, :3] = MB[1]; out[:, w - 3:] = MB[1]
        out[:, 0] = M_INK; out[:, w - 1] = M_INK
        out[:, 1] = MB[3]
        if open_:
            out[:, 3:w - 3] = 0
            out[:, w // 2] = SEAM
        else:
            for y in range(0, h, 4):
                out[y:y + 3, 3:w - 3] = MB[2]
                out[y + 2, 3:w - 3] = MB[0]
                out[y, 3:w - 3] = MB[4]
            out[h // 2 - 1:h // 2 + 2, 5:w - 5] = MI[3]            # the shutter's lock bar
    return _np_canvas(out)


def partition_decal(h):
    """A fixed iron grille across the hall (16 px wide): posts, bars, a sill."""
    out = np.zeros((h, 16), int)
    out[:, 1:15] = MI[0]
    for y in range(0, h, 6):
        out[y:y + 4, 2:14] = MI[2]
        out[y, 2:14] = MI[3]
        out[y + 3, 2:14] = MI[1]
    out[:, 0] = M_INK; out[:, 15] = M_INK
    out[:, 1] = MB[2]; out[:, 14] = MB[0]
    return _np_canvas(out)


def gear_disc(r_cells=2.5, spoke='ns'):
    """A great gear lying flat in the pit, seen from above: a thick toothed rim
    with its side showing below, six spokes, the pit seen between them, the
    hub, and one wide spoke bridge (one cell, plated, railed) through the hub
    that the party walks. Its shadow falls down-right onto the machinery."""
    R = int(r_cells * 16)
    w = h = 2 * R
    xs, ys = _grid(h, w)
    dx, dy = xs - R, ys - R
    d = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    out = np.zeros((h, w), int)
    lit = np.clip(0.55 - 0.5 * dx / R - 0.45 * dy / R, 0, 1)
    rim_in = R - 8
    teeth = 21                        # review r4: 84 cycle stripes round a 40 px rim, 3 px each (22 gave uneven ones)
    tooth = (np.floor((a + math.pi) / (2 * math.pi) * teeth * 2) % 2) == 0
    face = d <= R - 3
    out[face & (d > rim_in)] = np.where(lit[face & (d > rim_in)] > 0.6, MB[4],
                                        np.where(lit[face & (d > rim_in)] > 0.38, MB[3], MB[2]))
    out[face & (d > rim_in) & (d < rim_in + 1.3)] = MB[1]
    out[face & (d > R - 4.3)] = MB[1]
    tz = (d > R - 3) & (d <= R) & tooth
    out[tz] = np.where(lit[tz] > 0.5, MB[3], MB[1])
    out[(d > R - 3) & (d <= R) & ~tooth] = 0
    # review r3: the great wheels never moved. Their teeth take the TEETH cycle (a quarter tooth a step, like
    # the racks), so the rim turns; the bridge stays still on top
    k4 = (np.floor((a + math.pi) / (2 * math.pi) * teeth * 4) % 4).astype(int)
    tc = np.array(TEETH)[k4]
    tz = (d > R - 3.2) & (d <= R)
    out[tz] = tc[tz]
    # spokes. Art r6: a band of light sliding across each spoke strobed (whole spokes went dark for two
    # frames). Now four sets of six spokes 15 degrees apart, set k in TEETH slot k: each step of the cycle
    # one set is bright, the one behind it a dim trail (anim.asm rotates right, so 'brass' orders the slots
    # bright, dark, ink, trail; art r7: a mid trail read as 12 spokes 30 degrees
    # apart, so a 15 degree step had no direction), the other two (near ink in 'brass') sink into the wheel's
    # dark web, so the spokes turn 15
    # degrees a step, the same way as the rim, and some spoke is always lit. Inside r 11 a solid brass
    # collar (the sets crowd together there).
    inner = (d <= rim_in) & (d > 11)
    out[inner] = M_INK                     # the wheel's web is dark: the two dark sets sink into it
    bridge_t = math.pi / 2 if spoke == 'ns' else 0.0
    for k4s in range(4):
        for k in range(6):
            t = bridge_t + k * math.pi / 3 + k4s * math.pi / 12
            across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
            along = dx * math.cos(t) + dy * math.sin(t)
            sm = inner & (across < 2.1) & (along > 0)
            out[sm] = TEETH[k4s]
    collar = (d <= 11) & (d > 7)
    out[collar] = np.where(lit[collar] > 0.5, MB[3], MB[2])
    out[(d <= 11) & (d > 10)] = MB[1]
    # the bridge: a full-width plated spoke through the hub, railed both sides
    if spoke == 'ns':
        along, across = dy, dx
    else:
        along, across = dx, dy
    bm = (np.abs(across) < 8) & (d <= R - 1)
    out[bm] = PL[2]
    out[bm & (((along + 64).astype(int) % 16) == 0)] = SEAM
    out[bm & (np.abs(across) > 6.5)] = MB[1]
    out[bm & (across < -6.5) & (across > -7.5)] = MB[4]
    out[bm & (np.abs(across) > 7.5)] = M_INK
    # art r7 (the walkway ran through the hub with nothing holding the wheel): an iron axle housing bolted
    # over the hub, the bridge's plates meeting it, the axle's brass end in the middle
    cap = d <= 9.5
    out[cap] = np.where(lit[cap] > 0.5, MI[3], MI[2])
    out[cap & (d > 8.4)] = MI[0]
    out[(d <= 8.4) & (d > 7.4) & (dx + dy < 0)] = MI[3]
    for k in range(6):
        bx, by = 6.6 * math.cos(k * math.pi / 3 + 0.5), 6.6 * math.sin(k * math.pi / 3 + 0.5)
        out[np.hypot(dx - bx, dy - by) < 1.0] = MB[4]
    hub = d <= 4.2
    out[hub] = np.where(lit[hub] > 0.5, MB[4], MB[2])
    out[d <= 1.8] = MB[0]
    out[(d <= 3.2) & (d > 1.8) & (dx < 0) & (dy < 0)] = MB[5]
    return _np_canvas(out)


def crown_pit_decal(w=64, h=48):
    """Art r7 (escapement floors a sea of grey plate): a pit in the floor with the escapement's crown wheel
    turning in it, seen from above: an iron coaming, the dark below, a toothed brass wheel whose teeth and
    spokes ride the TEETH cycle like the great wheels, the pallet arm reaching over it. All in the machine
    palette (keep_cycles keeps its tiles there)."""
    xs, ys = _grid(h, w)
    out = np.full((h, w), M_INK)
    out[(xs < 3) | (ys < 3) | (xs >= w - 3) | (ys >= h - 3)] = MI[2]          # the coaming
    out[(ys < 1) | (xs < 1)] = MI[3]
    out[(xs >= w - 1) | (ys >= h - 1)] = M_INK
    out[(ys >= 3) & (ys < 6) & (xs >= 3) & (xs < w - 3)] = MI[0]             # its inner lip in shadow
    cx, cy = w / 2 - 0.5, h / 2 + 1
    dx, dy = xs - cx, ys - cy
    d = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    R = min(w, h) / 2 - 6
    teeth = 15
    k4 = (np.floor((a + math.pi) / (2 * math.pi) * teeth * 4) % 4).astype(int)
    rimz = (d <= R) & (d > R - 3)
    out[rimz] = np.array(TEETH)[k4][rimz]
    face = (d <= R - 3) & (d > R - 6)
    lit = np.clip(0.55 - 0.5 * dx / R - 0.45 * dy / R, 0, 1)
    out[face] = np.where(lit[face] > 0.5, MB[3], MB[2])
    web = (d <= R - 6) & (d > 4)
    out[web] = M_INK
    for k4s in range(4):
        for k in range(5):
            t = k * 2 * math.pi / 5 + k4s * math.pi / 10
            across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
            along = dx * math.cos(t) + dy * math.sin(t)
            sm = web & (across < 1.4) & (along > 0)
            out[sm] = TEETH[k4s]
    out[d <= 4] = MB[4]
    out[d <= 1.5] = MB[0]
    # the pallet arm over the wheel from the coaming (still: it rocks in the tick)
    arm = (np.abs(ys - 7) < 1.6) & (xs > 6) & (xs < cx + 2)
    out[arm] = MI[3]
    out[(np.abs(ys - 7) < 0.6) & (xs > 6) & (xs < cx + 2)] = MB[1]
    pal_ = (np.abs(xs - cx) < 2.5) & (ys >= 6) & (ys < cy - R + 5)
    out[pal_] = MB[3]
    return _np_canvas(out)


def escape_pit_decal(w=64, h=48):
    """Art r9 (the escapement's floors flat, 3/3): the escapement itself in a pit, its hero piece. The escape
    wheel's hooked teeth (riding the TEETH cycle) and, over it, the anchor: an iron bow on a brass arbor with
    a pallet down into the teeth at each end. Coaming and dark as crown_pit_decal; machine palette."""
    xs, ys = _grid(h, w)
    out = np.full((h, w), M_INK)
    out[(xs < 3) | (ys < 3) | (xs >= w - 3) | (ys >= h - 3)] = MI[2]          # the coaming
    out[(ys < 1) | (xs < 1)] = MI[3]
    out[(xs >= w - 1) | (ys >= h - 1)] = M_INK
    out[(ys >= 3) & (ys < 6) & (xs >= 3) & (xs < w - 3)] = MI[0]             # its inner lip in shadow
    cx, cy = w / 2 - 0.5, h / 2 + 5
    dx, dy = xs - cx, ys - cy
    d = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    R = 15.0
    teeth = 15
    # hooked teeth: each a sawtooth ramp out to R + 4, a straight back
    ph = ((a + math.pi) / (2 * math.pi) * teeth) % 1
    tip = R + 4.5 * (1 - ph)
    tz = (d > R - 2) & (d <= tip)
    k4 = (np.floor((a + math.pi) / (2 * math.pi) * teeth * 4) % 4).astype(int)
    out[tz] = np.array(TEETH)[k4][tz]
    lit = np.clip(0.55 - 0.5 * dx / R - 0.45 * dy / R, 0, 1)
    rim = (d <= R - 2) & (d > R - 4.5)
    out[rim] = np.where(lit[rim] > 0.5, MB[3], MB[2])
    web = (d <= R - 4.5) & (d > 3.5)
    out[web] = M_INK
    for k in range(4):
        t = k * math.pi / 2 + 0.4
        across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
        sm = web & (across < 1.5) & ((dx * math.cos(t) + dy * math.sin(t)) > 0)
        out[sm] = MB[2]
    out[d <= 3.5] = MB[4]
    out[d <= 1.4] = MB[0]
    # the anchor: arbor above the wheel, a bow out to two pallets dipping into the teeth at +-50 degrees
    ax, ay = cx, cy - R - 7
    for sgn in (-1, 1):
        t = math.radians(-90 + sgn * 50)
        px_, py_ = cx + (R + 1) * math.cos(t), cy + (R + 1) * math.sin(t)
        for i in range(41):
            u = i / 40
            bx = ax + (px_ - ax) * u
            by = ay + (py_ - ay) * u - 5 * math.sin(u * math.pi)
            m = np.hypot(xs - bx, ys - by) < 2.0
            out[m] = MI[3]
            out[m & (ys < by - 0.6)] = MB[1]
        pm = np.hypot(xs - px_, ys - py_) < 2.4                                # the pallet: a brass jewel
        out[pm] = MB[4]
        out[pm & (xs > px_) & (ys > py_)] = MB[2]
    out[np.hypot(xs - ax, ys - ay) < 3.6] = MI[3]
    out[np.hypot(xs - ax, ys - ay) < 2.2] = MB[4]
    out[np.hypot(xs - ax + 0.6, ys - ay + 0.6) < 0.9] = MB[5]
    return _np_canvas(out)


def gear_shadow(R):
    """The pixels a great gear's face shades on the pit below it (down-right)."""
    return R


def winder_decal():
    """A winding crank as tall as a person: a spoked hand wheel on an iron
    column, its handle out to the side, a brass ratchet drum at the foot."""
    c = Canvas(24, 28)
    cx, cy = 12, 9
    for y in range(28):
        for x in range(24):
            d = math.hypot(x - cx + 0.5, (y - cy + 0.5) * 1.15)
            if 6.2 <= d <= 8.2:
                lit = (x - cx) + (y - cy) < 0
                c.set(x, y, MB[4] if (lit and d < 7.4) else (MB[2] if lit else MB[1]))
    for k in range(4):
        t = k * math.pi / 2 + 0.4
        for rr in range(1, 7):
            c.set(int(round(cx + rr * math.cos(t))), int(round(cy + rr * math.sin(t) / 1.15)), MB[2])
    c.rect(cx - 2, cy - 2, 4, 4, MB[4]); c.set(cx - 1, cy - 1, MB[5])
    c.rect(cx + 7, cy - 6, 2, 5, MI[3]); c.rect(cx + 7, cy - 7, 3, 2, MB[3])       # the handle
    c.rect(cx - 2, cy + 6, 4, 14, MI[2]); c.rect(cx - 2, cy + 6, 1, 14, MI[3])       # the column
    c.rect(cx - 6, 20, 12, 5, MB[1]); c.rect(cx - 6, 20, 12, 1, MB[3])              # ratchet drum
    for x in range(cx - 5, cx + 6, 2):
        c.set(x, 22, MB[0])
    c.rect(cx - 7, 25, 14, 2, MI[1])
    c.outline(M_INK)
    return c


def pawl_decal(down=False):
    """A pawl lever beside a gear: a heavy curved iron tooth on a post, up
    (raised, the gear free) or dropped into the teeth (locked)."""
    c = Canvas(16, 20)
    c.rect(6, 9, 4, 9, MI[2]); c.rect(6, 9, 1, 9, MI[3]); c.rect(3, 17, 10, 3, MI[1])
    ang = 250 if down else 300
    for rr in range(1, 9):
        x = 8 + rr * math.cos(math.radians(ang)); y = 10 + rr * math.sin(math.radians(ang))
        c.set(int(round(x)), int(round(y)), MB[3]); c.set(int(round(x)) + 1, int(round(y)), MB[1])
    x = 8 + 9 * math.cos(math.radians(ang)); y = 10 + 9 * math.sin(math.radians(ang))
    c.rect(int(round(x)) - 1, int(round(y)) - 1, 3, 3, MB[4])
    c.rect(5, 8, 6, 3, MB[2]); c.set(5, 8, MB[4])
    c.outline(M_INK)
    return c


def lever_decal(thrown=False):
    """The reset lever: an iron quadrant on a post, a brass handle."""
    c = Canvas(16, 24)
    c.rect(6, 12, 4, 10, MI[2]); c.rect(4, 21, 8, 3, MI[1])
    for a in range(200, 341, 10):
        x = 8 + 6 * math.cos(math.radians(a)); y = 13 + 6 * math.sin(math.radians(a))
        c.set(int(round(x)), int(round(y)), MB[2])
    ang = 240 if thrown else 300
    for rr in range(1, 10):
        x = 8 + rr * math.cos(math.radians(ang)); y = 13 + rr * math.sin(math.radians(ang))
        c.set(int(round(x)), int(round(y)), MI[3]); c.set(int(round(x)) + 1, int(round(y)), MI[1])
    x = 8 + 10 * math.cos(math.radians(ang)); y = 13 + 10 * math.sin(math.radians(ang))
    c.rect(int(round(x)) - 1, int(round(y)) - 1, 3, 3, MB[4])
    c.outline(M_INK)
    return c


# ---- the keepers in stone -------------------------------------------------
STATUE_KINDS = {
    # name: (coat flare, hood, hat, arm, extra, tall)
    'orla':    dict(flare=7, hood=False, hat=None, arm='lamp_high', extra='crown', tall=1.0),
    'edda':    dict(flare=3, hood=False, hat=None, arm='lamp', extra='shawl', tall=0.95, lamp2=True),   # a lamp in each hand
    'gale':    dict(flare=2, hood=False, hat='bicorne', arm='glass', extra='epaulette', tall=1.0),
    'tobiah':  dict(flare=2, hood=False, hat='cap', arm='rope', extra='beard', tall=0.9),
    'varrin':  dict(flare=3, hood=False, hat='ears', arm=None, extra='tail', tall=1.05, neck=True),  # lamp on a rope
    'liss':    dict(flare=5, hood=True, hat=None, arm='lamp', extra='scarf', tall=0.95),
    'veil':    dict(flare=6, hood=True, hat=None, arm='book', extra=None, tall=1.0),
    'mire':    dict(flare=5, hood=False, hat='shawl', arm='lamp', extra=None, tall=0.88),
    'ilse':    dict(flare=6, hood=False, hat='wimple', arm='staff', extra='cord', tall=1.0),
    'hob':     dict(flare=2, hood=False, hat=None, arm='stick', extra='young', tall=0.92),
    'k1':      dict(flare=4, hood=False, hat='brim', arm='lamp', extra=None, tall=0.95),
    'k2':      dict(flare=3, hood=True, hat=None, arm='book', extra='beard', tall=0.9),
    'k3':      dict(flare=5, hood=False, hat=None, arm='child', extra='shawl', tall=0.95),
    'k4':      dict(flare=2, hood=False, hat='cap', arm='oar', extra=None, tall=1.0),
    # the bottom row's plaques (ch8.evt k8_statue1-4)
    'maren':   dict(flare=1, hood=False, hat=None, arm='polelamp', extra='shawl', tall=0.9),     # boathook, pole lamp
    'pip':     dict(flare=8, hood=False, hat='cap', arm='lamp', extra='young', tall=0.76),       # coat far too big
    'sisters': dict(flare=2, hood=False, hat=None, arm='lamp_high', extra='shawl', tall=0.95, twin=True),
    'bran':    dict(flare=3, hood=False, hat=None, arm='lamp', extra=None, tall=1.0, baby=True),
}


# ---- art r8: the keepers redrawn: each its own pose (arms off the body, the plinth's relic in hand), a
# four-step stone ramp per form (no grooves: the 3-px fold grooves read as checker dither at 1x), a face,
# a teal rim from the hall's conduit light and verdigris at the hem and under the bronze
# pose: arms as (elbow, hand) in units from the shoulder joint (y down; +x is the shadow side), or None
# (down the side); held: list of (kind, where) with where 'R'/'L' (that hand) or a point (u from shoulder mid)
POSES = {
    'orla':    dict(R=((3, -1), (3.4, -6.5)), L=None, held=[('lamp', 'R')]),
    'edda':    dict(R=((1.8, 4), (4.2, 6.6)), L=((-1.8, 4), (-4.2, 6.6)), held=[('lantern', 'R'), ('lantern', 'L')],
                    hat='souwester'),
    'gale':    dict(R=((3.2, 1.6), (1.4, -2.6)), L=((-3.6, 3.2), (-1.2, 6.2)), held=[('telescope', 'R')]),
    'tobiah':  dict(R=((2.6, 3.4), (0.8, 0.2)), L=((-1.2, 4.5), (-1.6, 8.5)), held=[('tucked', 'L'), ('pipe', 'R')]),
    'varrin':  dict(R=((2.6, 4.4), (2.6, 7.4)), L=((-1.4, 4.4), (-0.4, 9.6)), held=[('oar', 'R')]),
    'liss':    dict(R=((2.2, 4.4), (3.6, 7.2)), L=((-2.6, 2.6), (-1.4, -0.6)), held=[('lantern', 'R')]),
    'veil':    dict(R=((3.4, 2.8), (1.4, 0.6)), L=((-3.4, 2.8), (-1.4, 0.6)), held=[('book_up', (0, 0.4))]),
    'mire':    dict(R=((3.6, 2.0), (6.6, 1.6)), L=((-1.6, 5.0), (1.2, 5.2)), held=[('lantern', 'R'), ('basket', 'L')]),
    'maren':   dict(R=((2.4, 3.6), (2.8, 2.2)), L=None, held=[('pole', 'R')]),
    'k2':      dict(R=((1.6, 4.4), (0.6, 4.8)), L=((-1.6, 4.4), (-0.6, 4.8)), held=[('candle', (0, 3.6))]),
    'pip':     dict(R=((2.8, -0.6), (3.0, -4.6)), L=None, held=[]),
    'sisters': dict(R=((3, -1), (3.4, -6.5)), L=None, held=[('lamp', 'R')]),
    'hob':     dict(R=((2.2, 3.4), (2.0, 2.0)), L=None, held=[('rod', 'R')]),
    'bran':    dict(R=((0.8, 5.0), (1.0, 9.4)), L=((-2.4, 4.6), (1.4, 5.0)), held=[('lantern', 'R'), ('baby', 'L')]),
    'ilse':    dict(R=None, L=((-2.6, 3.0), (-3.4, 5.0)), held=[('staff', 'L')]),
    'k1':      dict(R=((1.8, 4.2), (3.4, 7.0)), L=None, held=[('lantern', 'R')]),
    'k3':      dict(R=None, L=((-2.4, 4.6), (1.4, 5.0)), held=[('baby', 'L')]),
    'k4':      dict(R=((2.4, 3.6), (2.8, 2.2)), L=None, held=[('oarup', 'R')]),
}


def _seg(xs, ys, ax, ay, bx, by, r):
    dx, dy = bx - ax, by - ay
    t = np.clip(((xs - ax) * dx + (ys - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
    return np.hypot(xs - ax - t * dx, ys - ay - t * dy) <= r


def _run_t(mask):
    """Each pixel's place across its row's run of the mask: 0 at the run's left end .. 1 at its right."""
    h, w = mask.shape
    t = np.zeros((h, w))
    for y in range(h):
        row = mask[y]
        x = 0
        while x < w:
            if row[x]:
                x1 = x
                while x1 < w and row[x1]:
                    x1 += 1
                n = x1 - x
                t[y, x:x1] = (np.arange(n) + 0.5) / n
                x = x1
            else:
                x += 1
    return t


def _edge(mask):
    return mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))


def _ramp(mask, t, top_lit):
    """Four steps across a form, lit from the left: ST[4], ST[3], ST[2], ST[1]; top edges a step up."""
    tone = np.where(t < 0.3, 4, np.where(t < 0.56, 3, np.where(t < 0.8, 2, 1)))
    up = mask & ~np.roll(mask, 1, 0) & top_lit
    tone = np.where(up, np.minimum(tone + 1, 5), tone)
    return tone


def keeper_figure(cv, kind, W, py, big, seed):
    """Paint a keeper standing on the plinth top py into cv (stone palette)."""
    k = STATUE_KINDS.get(kind, STATUE_KINDS['k1'])
    pose = POSES.get(kind, POSES['k1'])
    Hh = cv.shape[0]
    xs, ys = _grid(Hh, W)
    foot = py
    Hf = (py - (2 if big else 3)) * k['tall']
    u = Hf / 30.0
    top = foot - Hf
    cx = W / 2.0
    wf = 1.0 if big else 1.3                                 # the small row: broader, or they read as sticks
    hr = 2.55 * u * (1.0 if big else 1.12)
    if k['extra'] == 'young':
        hr = 2.85 * u                                       # the young keepers: bigger heads, a child's build
    hx, hy = cx, top + hr + (1.2 * u if k['hat'] in ('bicorne', 'cap', 'brim', 'ears') or pose.get('hat') else 0.3 * u)
    sh_y = hy + hr + 0.6 * u
    sw = (3.5 * u if k['extra'] != 'young' else 3.0 * u) * wf
    body = np.zeros((Hh, W), bool)
    # the coat: rounded shoulders, a waist, the hem flaring to the plinth
    tt = np.clip((ys - sh_y) / max(1, foot - sh_y), 0, 1)
    half = sw * (1 - 0.12 * np.sin(tt * math.pi)) + k['flare'] * 0.5 * u * wf * tt ** 1.4
    body |= (ys >= sh_y + 1.2 * u) & (ys < foot) & (np.abs(xs - cx) <= half)
    body |= (np.hypot((xs - cx) / sw, (ys - sh_y - 1.4 * u) / (1.6 * u)) <= 1)
    body |= (np.abs(xs - cx) < 1.1 * u) & (ys >= hy) & (ys < sh_y + 1)                # neck
    head = np.hypot(xs - hx, (ys - hy) * 1.06) <= hr
    hat = pose.get('hat', k['hat'])
    hood = k['hood'] or hat in ('wimple', 'shawl')
    hatm = np.zeros_like(body)
    if hood:                                                # a peaked hood round the head, falling to the shoulders
        hatm |= (np.hypot(xs - hx, ys - hy) <= hr + 1.3 * u) & (ys < sh_y + 2 * u)
        hatm |= (np.abs(xs - hx + 0.6 * u) <= (ys - (hy - hr - 2.4 * u)) * 0.7) & (ys >= hy - hr - 2.4 * u) & (ys < hy)
        if hat == 'wimple':
            hatm |= (np.abs(xs - hx) <= hr + 1.8 * u) & (ys >= hy) & (ys < sh_y + 3 * u)
    if hat == 'bicorne':
        hatm |= (np.abs(xs - hx) <= hr + 3.4 * u) & (ys >= hy - hr - 1.6 * u) & \
                (ys < hy - hr + 0.8 * u + np.abs(xs - hx) * 0.22) & (ys > hy - hr - 1.6 * u + np.abs(xs - hx) * 0.18)
        hatm |= (np.hypot(xs - hx, ys - (hy - hr + 0.2 * u)) <= 1.6 * u) & (ys < hy - hr + 0.6 * u)
    elif hat == 'souwester':                                # oilskin: a crown and a brim long down the back
        hatm |= (np.hypot(xs - hx, (ys - (hy - hr * 0.35)) * 1.15) <= hr + 0.5 * u) & (ys < hy - 0.2 * u)
        hatm |= (ys >= hy - 0.8 * u) & (ys < hy + 0.6 * u + np.clip(xs - hx, 0, None) * 0.35) & \
                (np.abs(xs - hx - 0.6 * u) <= hr + 2.4 * u) & (ys > hy - 1.8 * u + np.abs(xs - hx) * 0.15)
    elif hat == 'cap':
        big_cap = k['extra'] == 'young' and k['flare'] >= 8      # Pip: his father's cap, far too big
        cw = hr + (2.6 if big_cap else 1.0) * u
        hatm |= (np.hypot((xs - hx) / cw, (ys - (hy - hr * 0.45)) / (hr * 0.85)) <= 1) & (ys < hy - hr * 0.1)
        hatm |= (xs >= hx - cw - 1.6 * u) & (xs < hx) & (np.abs(ys - (hy - hr * 0.15)) < 0.7 * u)
    elif hat == 'brim':
        hatm |= (np.abs(xs - hx) <= hr + 2.8 * u) & (np.abs(ys - (hy - hr * 0.55)) < 0.6 * u)
        hatm |= (np.abs(xs - hx) <= hr * 0.85) & (ys >= hy - hr - 1.8 * u) & (ys < hy - hr * 0.5)
    elif hat == 'ears':                                     # wolf-folk: tall ears and a muzzle
        for sx in (-1, 1):
            ex = hx + sx * hr * 0.62
            hatm |= (np.abs(xs - ex) <= (ys - (hy - hr - 3.6 * u)) * 0.5) & (ys >= hy - hr - 3.6 * u) & (ys < hy - hr * 0.4)
        head |= (np.hypot((xs - (hx - hr * 0.95)) / (1.5 * u), (ys - hy - 0.6 * u) / (1.0 * u)) <= 1)
    if k['extra'] == 'crown':
        for kx in (-1.6, 0, 1.6):
            hatm |= (np.abs(xs - hx - kx * u) < 0.6 * u) & (ys >= hy - hr - 2.2 * u) & (ys < hy - hr + 0.6)
    if k['extra'] == 'tail':                                # a heavy tail curling out at the hem
        p0 = (cx - sw * 0.6, foot - 1.5 * u)
        p1 = (cx - sw - 2.6 * u, foot - 3.5 * u)
        p2 = (cx - sw - 2.2 * u, foot - 8.5 * u)
        body |= (_seg(xs, ys, *p0, *p1, 1.5 * u) | _seg(xs, ys, *p1, *p2, 1.1 * u)) & (ys < foot)
    if k['extra'] == 'beard':
        head |= (np.hypot((xs - hx + 0.2 * u) / (hr * 0.8), (ys - hy - hr * 0.7) / (hr * 0.9)) <= 1)
    if k['extra'] == 'scarf':                              # the scarf's end blown out to the side
        body |= _seg(xs, ys, cx - 0.5 * u, sh_y + 0.6 * u, cx - sw - 3.2 * u, sh_y + 2.4 * u, 0.9 * u)
    # the arms: shoulder joint -> elbow -> hand, each a rounded limb of its own (negative space by the body)
    arms = np.zeros_like(body)
    hands = {}
    ar = 1.25 * u * wf
    for side, sgn in (('R', 1), ('L', -1)):
        a = pose.get(side)
        jx, jy = cx + sgn * (sw - 0.9 * u), sh_y + 1.0 * u
        if a is None:
            a = ((sgn * 0.7, 4.6), (sgn * 0.5, 9.0))
        (ex, ey), (qx, qy) = a
        ex, ey, qx, qy = cx + sgn * (sw - 0.9 * u) + ex * u, jy + ey * u, cx + sgn * (sw - 0.9 * u) + qx * u, jy + qy * u
        arms |= _seg(xs, ys, jx, jy, ex, ey, ar) | _seg(xs, ys, ex, ey, qx, qy, ar * 0.9)
        arms |= np.hypot(xs - qx, ys - qy) <= ar * 1.05
        hands[side] = (qx, qy)
    # what they hold
    held = np.zeros_like(body)
    glass = np.zeros_like(body)                             # lamp lights
    page = np.zeros_like(body)                              # stone-white things (pages, candles, the baby)
    for what, at in pose['held']:
        if isinstance(at, str):
            px_, py_ = hands[at]
        else:
            px_, py_ = cx + at[0] * u, sh_y + 1.0 * u + at[1] * u
        if what in ('lantern', 'lamp'):
            lw, lh = 1.5 * u, 1.9 * u
            ly = py_ + 0.6 * u + lh if what == 'lantern' else py_ - 0.6 * u - lh
            held |= (np.abs(xs - px_) <= lw) & (np.abs(ys - ly) <= lh)
            held |= (np.abs(xs - px_) <= lw * 0.6) & (np.abs(ys - (ly - lh - 0.5 * u)) <= 0.6 * u)
            held |= (np.abs(xs - px_) < 0.45 * u + 0.3) & (ys >= min(py_, ly)) & (ys <= max(py_, ly))
            glass |= (np.abs(xs - px_) <= lw - 0.9) & (np.abs(ys - ly) <= lh - 1.1)
        elif what == 'telescope':
            held |= _seg(xs, ys, px_ - 0.6 * u, py_ + 0.3 * u, px_ + 6.8 * u, py_ - 2.0 * u, 0.75 * u)
            held |= _seg(xs, ys, px_ + 4.8 * u, py_ - 1.4 * u, px_ + 6.8 * u, py_ - 2.0 * u, 0.95 * u)
        elif what == 'tucked':                              # the logbook under the arm
            held |= (np.abs(xs - (px_ - 0.6 * u)) <= 1.1 * u) & (ys >= py_ - 5.2 * u) & (ys < py_ - 0.4 * u)
        elif what == 'pipe':
            held |= _seg(xs, ys, px_, py_, px_ + 1.6 * u, py_ + 0.4 * u, 0.4 * u + 0.2)
            held |= (np.abs(xs - (px_ + 1.8 * u)) <= 0.7 * u) & (np.abs(ys - (py_ - 0.2 * u)) <= 0.8 * u)
        elif what == 'oar':                                 # a diver's short oar across the body
            ax_, ay_ = px_ - 6.4 * u, py_ + 6.4 * u
            bx_, by_ = px_ + 3.2 * u, py_ - 7.8 * u
            held |= _seg(xs, ys, ax_, ay_, bx_, by_, 0.5 * u + 0.25)
            held |= _seg(xs, ys, bx_ - 0.9 * u, by_ + 1.4 * u, bx_ + 0.5 * u, by_ - 1.0 * u, 1.3 * u)
        elif what == 'oarup':
            held |= (np.abs(xs - px_) < 0.5 * u + 0.25) & (ys >= top - 1.5 * u) & (ys < foot)
            held |= (np.abs(xs - px_) < 1.3 * u) & (ys >= top - 1.5 * u) & (ys < top + 3 * u)
        elif what == 'book_up':                             # open and held up to the face, reading
            bw = 3.4 * u
            m = (np.abs(xs - px_) <= bw) & (ys >= py_ - 1.6 * u) & (ys < py_ + 1.4 * u + np.abs(xs - px_) * 0.12)
            held |= m
            page |= m & (ys < py_ + 0.8 * u + np.abs(xs - px_) * 0.12) & (np.abs(xs - px_) > 0.5)
        elif what == 'basket':                              # a reed basket hung on the forearm
            bxc, byc = px_ - 1.6 * u, py_ + 2.0 * u
            held |= (np.hypot((xs - bxc) / (2.8 * u), (ys - byc) / (2.0 * u)) <= 1) & (ys >= byc - 0.6 * u)
            held |= (np.hypot((xs - bxc) / (2.4 * u), (ys - byc + 0.6 * u) / (2.4 * u)) <= 1) & \
                    (np.hypot((xs - bxc) / (2.4 * u), (ys - byc + 0.6 * u) / (2.4 * u)) > 0.7) & (ys < byc)
        elif what == 'pole':                                # the Shoals buoy lamp on its pole
            held |= (np.abs(xs - px_) < 0.45 * u + 0.25) & (ys >= top - 1 * u) & (ys < foot)
            held |= _seg(xs, ys, px_, top - 0.5 * u, px_ + 2.6 * u, top - 0.5 * u, 0.4 * u + 0.2)
            lw, lh, lx, ly = 1.3 * u, 1.6 * u, px_ + 2.6 * u, top + 2.4 * u
            held |= (np.abs(xs - lx) <= lw) & (np.abs(ys - ly) <= lh)
            glass |= (np.abs(xs - lx) <= lw - 0.9) & (np.abs(ys - ly) <= lh - 1.1)
        elif what == 'candle':
            page |= (np.abs(xs - px_) <= 0.7 * u) & (ys >= py_ - 2.8 * u) & (ys < py_ + 0.4 * u)
            glass |= (np.abs(xs - px_) <= 0.5 * u) & (ys >= py_ - 4.0 * u) & (ys < py_ - 2.8 * u)
        elif what == 'rod':                                 # Hob's fishing rod over the shoulder
            held |= _seg(xs, ys, px_ - 1.6 * u, py_ + 3.0 * u, px_ + 5.4 * u, top - 1.0 * u, 0.4 * u + 0.2)
        elif what == 'staff':
            held |= (np.abs(xs - px_) < 0.55 * u + 0.25) & (ys >= top - 2.5 * u) & (ys < foot)
            held |= np.hypot(xs - px_, ys - (top - 2.5 * u)) <= 1.2 * u
        elif what == 'baby':                                # asleep in the crook of the arm
            page |= (np.hypot((xs - (px_ - 1.8 * u)) / (2.4 * u), (ys - (py_ - 1.0 * u)) / (1.4 * u)) <= 1)
            page |= np.hypot(xs - (px_ - 3.6 * u), ys - (py_ - 1.8 * u)) <= 1.2 * u
    if k.get('neck'):                                       # Varrin: the diver's lamp round the neck
        held |= (np.abs(xs - cx + 0.4 * u) <= 1.2 * u) & (ys >= sh_y + 2.2 * u) & (ys < sh_y + 4.6 * u)
        glass |= (np.abs(xs - cx + 0.4 * u) <= 0.5 * u) & (ys >= sh_y + 3.0 * u) & (ys < sh_y + 4.0 * u)
    # paint: body, then head, hat, arms, held things, each its own ramp
    fig = body | head | hatm | arms | held | page | glass
    out = np.zeros((Hh, W), int)
    t = _run_t(body)
    tone = _ramp(body, t, True)
    tone = np.where(body & (ys > foot - 3.2 * u), np.maximum(tone - 1, 1), tone)         # the hem in shadow
    # one long fold: a darker crease from the waist to the hem, on the shadow side
    crease = body & (np.abs((xs - cx) - 0.38 * (half)) < 0.55) & (ys > sh_y + 5 * u)
    tone = np.where(crease, np.maximum(tone - 1, 1), tone)
    out[body] = np.array(ST)[tone][body]
    for part, lit in ((hatm & ~head, True), (head, True)):
        tp = _run_t(part | (head if part is not head else part))
        tn = _ramp(part, tp, lit)
        out[part] = np.array(ST)[tn][part]
    if hood:                                                # the face deep in the hood: darker, no top light
        face = head & (np.hypot(xs - hx + 0.5 * u, ys - hy - 0.4 * u) <= hr * 0.8)
        out[face] = np.where(xs[face] < hx, ST[3], ST[2])
    th = _run_t(hatm)
    tnh = _ramp(hatm, th, True)
    out[hatm & ~(head & hood)] = np.array(ST)[tnh][hatm & ~(head & hood)]
    if hood:
        face = head & (np.hypot(xs - hx + 0.5 * u, ys - hy - 0.4 * u) <= hr * 0.8)
        out[face] = np.where(xs[face] < hx, ST[3], ST[2])
    # a face: two eyes set to the light side (3/4 view), a lit nose and brow
    ey = int(hy - 0.05 * hr)
    for ex in (hx - 0.62 * hr, hx + 0.25 * hr):
        ix = int(ex)
        if 0 <= ix < W and fig[ey, ix]:
            out[ey, ix] = ST[1] if not hood else ST[0]
            if big:
                out[ey, ix + 1] = ST[1] if not hood else ST[0]
    if big:
        nx_, ny_ = int(hx - 0.25 * hr), int(hy + 0.3 * hr)
        out[ny_, nx_] = ST[5] if not hood else ST[4]
        out[ny_ + 1, nx_ + 1] = ST[1]
    if k['extra'] == 'beard':
        bm = head & (ys > hy + hr * 0.35)
        out[bm] = np.where((xs[bm].astype(int) + ys[bm].astype(int)) % 4 == 0, ST[1], np.where(xs[bm] < hx, ST[3], ST[2]))
    ta = _run_t(arms)
    tna = _ramp(arms, ta, True)
    out[arms] = np.array(ST)[tna][arms]
    # where an arm crosses the body: a dark line along its lower/right edge, so the limb reads as in front
    ae = arms & ((np.roll(body & ~arms, -1, 0)) | (np.roll(body & ~arms, -1, 1)))
    out[ae] = ST[0]
    tb = _run_t(held)
    out[held] = np.where(tb[held] < 0.5, BZ[2], BZ[1])
    he = _edge(held)
    out[he & (tb > 0.5)] = BZ[0]
    out[page] = np.where(_run_t(page)[page] < 0.6, ST[5], ST[4])
    out[glass] = FLM[1]
    # the silhouette: the darkest stone all round (style 3: its own darkest step, not ink)
    e = _edge(fig)
    out[e] = S_OUT
    # the conduit light behind them: a teal rim just inside the right edge, head to the waist
    rim = fig & ~e & np.roll(e, -1, 1) & ~np.roll(fig & ~e, -1, 1) & (ys < sh_y + 0.55 * (foot - sh_y)) & ~glass
    rim |= fig & ~e & np.roll(e, 1, 0) & (xs > hx) & (ys < hy) & ~glass
    out[rim] = VERD
    # verdigris: the hem greened where the damp sits, and streaks run down from the bronze
    rng = np.random.RandomState(seed)
    hl = rng.choice([0.5, 1, 1, 2], W) * 0.9 * u                      # a ragged line of green at the hem, longer here and there
    hem = body & ~e & (ys > foot - 1.0 - hl[np.clip(xs.astype(int), 0, W - 1)])
    out[hem] = VERD
    for x in range(W):
        col_h = np.nonzero(held[:, x])[0]
        if len(col_h) and rng.rand() < 0.35:
            y0 = col_h.max() + 1
            for y in range(y0, min(foot, y0 + 2 + rng.randint(4))):
                if body[y, x] and not e[y, x] and not arms[y, x]:
                    out[y, x] = VERD
    cv[out != 0] = out[out != 0]
    return fig


def statue_decal(kind='k1', big=False, empty=False, lamp=False):
    """A keeper in stone on a plinth (3/4 view, lit from the upper left): each
    kind its own silhouette (hood, hat, wolf ears, what they hold), a flame in
    a cup carved in the plinth's face (FLM cycled). empty=True: the plinth only
    (lamp=True: the small lamp left on Mira's plinth for the clear save)."""
    k = STATUE_KINDS.get(kind, STATUE_KINDS['k1'])
    W, Hh = (40, 84) if big else (28, 58)
    pl_h = 14 if big else 12
    cv = np.zeros((Hh, W), int)
    xs, ys = _grid(Hh, W)
    py = Hh - pl_h                                         # plinth top
    # plinth: a lit top, the face, a name band, a dark foot
    cv[py:Hh - 1, 1:W - 1] = ST[2]
    cv[py:py + 2, 1:W - 1] = ST[4]
    cv[py + 2, 1:W - 1] = ST[3]
    cv[py:Hh - 1, 1:3] = ST[3]
    cv[py:Hh - 1, W - 3:W - 1] = ST[1]
    cv[Hh - 3:Hh - 1, 1:W - 1] = ST[0]
    cv[py + pl_h - 6, 4:W - 4] = ST[0]                   # the name band
    # art r6 P2: bronze bands bind the plinth (its top edge and foot), the name band a bronze plate
    cv[py, 1:W - 1] = BZ[2]
    cv[py + 1, 1:W - 1] = BZ[1]
    cv[Hh - 4, 1:W - 1] = BZ[1]
    cv[py + pl_h - 6, 4:W - 4] = BZ[0]
    cv[py + pl_h - 7, 4:W - 4] = BZ[1]
    # the flame cup, carved in the plinth's face
    fx = W // 2
    fy = py + 4
    cv[fy + 2:fy + 5, fx - 3:fx + 3] = BZ[1]
    cv[fy + 2, fx - 3:fx + 3] = BZ[2]
    cv[fy + 4, fx - 3:fx + 3] = BZ[0]
    cv[fy + 1, fx - 2:fx + 2] = FLM[0]
    cv[fy, fx - 1:fx + 1] = FLM[1]
    cv[fy - 1, fx - 1] = FLM[2]
    cv[fy + 1, fx - 1] = FLM[2]
    if not empty:
        keeper_figure(cv, kind, W, py, big, sum(map(ord, kind)))
    elif lamp:
        cv[py - 9:py, W // 2 - 3:W // 2 + 3] = BZ[1]
        cv[py - 8:py - 3, W // 2 - 2:W // 2 + 2] = FLM[1]
        cv[py - 7, W // 2 - 1] = FLM[2]
    if not empty and k.get('twin'):
        # the Sisters Coll: two keepers back to back, one facing each way (the figure and its mirror)
        fig = cv[:py].copy()
        mir = fig[:, ::-1]
        out = np.zeros_like(fig)
        out[:, :W - 5] = np.where(fig[:, 5:] != 0, fig[:, 5:], 0)
        m2 = mir[:, :W - 5] != 0
        tgt = out[:, 5:]
        tgt[m2 & (tgt == 0)] = mir[:, :W - 5][m2 & (tgt == 0)]
        cv[:py] = out
    # plinth outline
    cv[py:Hh, 0] = S_OUT; cv[py:Hh, W - 1] = S_OUT; cv[Hh - 1, :] = S_OUT
    return _np_canvas(cv)


# ---------------------------------------------------------------------------
# relics left by the keepers' plinths (play r2: identical statues, no props). 16x16, one cell, drawn in the
# floor's own palette (brass, greys, glint) so the tiles never mix palettes and Tileset.unify leaves them be;
# the two red things (Liss's mitten, Maren's buoy) sit on a full 16x16 block of the cloth palette instead.
# Canon: ch8.evt k8_* plaques and CH8_ENDING.md 4.1.
_CLOTH_GREY = [P(6, 9), P(6, 10), P(6, 11), P(6, 12), P(6, 13)]


def _relic_px():
    return np.zeros((16, 16), int), _grid(16, 16)


def relic_decal(name):
    a, (xs, ys) = _relic_px()
    D, B0, B1, B2 = OUT, BR[0], BR[1], BR[2]
    g = PL

    def box(x0, y0, x1, y1, c):
        a[y0:y1, x0:x1] = c

    def outline():
        m = a != 0
        e = (np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~m
        e[0, :] = e[0, :] & m[1, :]
        a[e] = D
    if name == 'sou_wester':           # Edda: her oilskin hat and a storm lantern, from the great storm
        box(1, 9, 9, 13, B1); box(2, 7, 8, 9, B2); box(1, 12, 9, 13, B0); a[7, 2] = GLINT
        box(10, 5, 15, 14, B0); box(11, 6, 14, 13, GLINT); box(11, 9, 14, 10, B1); box(11, 4, 14, 5, B1)
        a[3, 12] = B1; box(10, 14, 15, 15, B0)
    elif name == 'anchor_board':       # Gale Rock: a little board with the fouled anchor, as in the mess
        box(1, 2, 15, 14, g[1]); box(2, 3, 14, 13, g[2]); box(2, 3, 14, 4, g[3])
        box(7, 4, 9, 11, B1); box(5, 5, 11, 6, B1); box(4, 10, 12, 11, B1); a[9, 4] = B1; a[9, 11] = B1
        a[6, 10] = B2; a[7, 11] = B2; a[8, 12] = B2; a[4, 7] = B2
        box(1, 14, 15, 15, g[0])
    elif name == 'logbook':            # Tobiah Wake: the Rime station log, open, and his pipe
        box(1, 6, 15, 14, g[0]); box(2, 6, 8, 13, WEAR); box(8, 6, 14, 13, GLINT); box(7, 6, 9, 13, g[2])
        for yy in (8, 10, 12):
            box(3, yy, 7, yy + 1, g[3]); box(9, yy, 13, yy + 1, g[4])
        box(11, 2, 15, 4, B0); a[1, 11] = B1; a[2, 11] = B1
    elif name == 'oar':                # the Varrin keeper: a diver's short oar and a coil of line
        for t in range(13):
            a[1 + t, 2 + t] = B1; a[1 + t, 3 + t if 3 + t < 16 else 15] = B0
        box(10, 10, 15, 15, B1); box(11, 11, 14, 14, B0); a[12, 12] = B2; a[10, 13] = B2
        a[1, 2] = B2; a[2, 3] = B2
    elif name == 'mitten':             # Liss Tolle: the red mitten on the stair (palette 6 block)
        box(0, 0, 16, 16, _CLOTH_GREY[1]); box(0, 0, 16, 2, _CLOTH_GREY[3]); box(0, 8, 16, 10, _CLOTH_GREY[3])
        box(0, 7, 16, 8, CL_OUT); box(0, 15, 16, 16, CL_OUT); box(0, 10, 16, 15, _CLOTH_GREY[0])
        box(4, 3, 11, 7, RUN[2]); box(4, 3, 11, 4, RUN[3]); box(10, 2, 13, 5, RUN[2]); a[2, 11] = RUN[3]
        box(3, 3, 4, 7, RUN[0]); box(4, 6, 11, 7, RUN[0]); a[5, 6] = RUN[3]; box(4, 5, 6, 6, GOLD[1])
        return _np_canvas(a)
    elif name == 'books':              # the Veil Lantern's keepers: a stack of books with slips in them
        box(1, 10, 14, 14, g[1]); box(1, 10, 14, 11, WEAR); box(2, 6, 13, 10, B0); box(2, 6, 13, 7, B1)
        box(3, 2, 12, 6, g[2]); box(3, 2, 12, 3, GLINT); a[1, 6] = GLINT; a[0, 6] = GLINT; a[5, 10] = GLINT
        box(1, 14, 14, 15, g[0])
    elif name == 'basket':             # Odile Sallow: a reed basket, the kind she taught her daughter
        m = (np.hypot((xs - 7.5) / 6.8, (ys - 10) / 4.5) <= 1) & (ys >= 7)
        a[m] = np.where(((xs + ys) % 3 == 0)[m], B0, np.where((ys % 2 == 0)[m], B2, B1))
        box(2, 6, 14, 8, B1); box(2, 6, 14, 7, B2)
        for t in range(-4, 5):
            yy = int(round(5 - math.sqrt(max(0, 16 - t * t)))) + 1
            a[yy, 8 + t] = B0
    elif name == 'buoy':               # Maren Holt: a striped buoy on its float (palette 6 block)
        box(0, 0, 16, 16, _CLOTH_GREY[0]); box(0, 12, 16, 16, _CLOTH_GREY[1]); box(0, 15, 16, 16, CL_OUT)
        m = np.hypot((xs - 7.5) / 5.5, (ys - 7) / 6) <= 1
        a[m] = np.where(((ys // 3) % 2 == 0)[m], RUN[2], FACE[6])
        a[m & (xs < 6) & (ys < 6)] = np.where(((ys // 3) % 2 == 0)[m & (xs < 6) & (ys < 6)], RUN[3], FACE[7])
        box(7, 0, 9, 2, GOLD[0]); a[0, 7] = GOLD[1]
        return _np_canvas(a)
    elif name == 'candles':            # the keeper Mira reads past: candle stubs left by somebody
        for (x0, h) in ((3, 6), (7, 9), (11, 4)):
            box(x0, 14 - h, x0 + 3, 14, WEAR); box(x0, 14 - h, x0 + 1, 14, GLINT); a[13 - h, x0 + 1] = B2
            a[12 - h, x0 + 1] = B1
        box(2, 14, 15, 15, B0)
    elif name == 'cap':                # Pip Avery: his father's cap, too big, and a wick trimmer
        box(2, 7, 12, 11, g[1]); box(3, 5, 11, 7, g[1]); box(3, 5, 11, 6, g[3]); box(1, 10, 13, 12, g[0])
        box(5, 7, 9, 8, B1); box(9, 13, 15, 14, g[3]); a[12, 14] = g[4]; a[14, 9] = g[3]
    elif name == 'lamp_one':           # the Sisters Coll: the one lamp they shared, set down between them
        box(5, 3, 11, 14, B0); box(6, 5, 10, 12, GLINT); box(6, 8, 10, 9, B1); box(4, 13, 12, 15, B1)
        box(6, 2, 10, 3, B1); a[1, 7] = B1; a[1, 8] = B1; a[0, 7] = B2
    elif name == 'fish_basket':        # Hob: the fish basket from the memory (the baby was Mira)
        m = (np.abs(xs - 7.5) <= 6.5) & (ys >= 6) & (ys < 14)
        a[m] = np.where(((xs // 2 + ys) % 2 == 0)[m], B1, B0)
        box(1, 6, 15, 7, B2); box(1, 13, 15, 14, B0)
        box(5, 4, 11, 6, g[3]); box(5, 4, 11, 5, GLINT)   # a folded blanket
    elif name == 'bundle':             # Bran Eske: a swaddling blanket, folded, a wooden rattle on it
        box(2, 8, 14, 14, WEAR); box(2, 8, 14, 9, GLINT); box(2, 11, 14, 12, g[3]); box(2, 13, 14, 14, g[2])
        box(9, 5, 12, 8, B1); a[5, 10] = B2; box(7, 7, 9, 8, B0)
    elif name == 'chisel':             # the empty plinth: the mason's mallet and chisel, white dust
        box(2, 9, 8, 13, B0); box(2, 9, 8, 10, B1); box(8, 10, 14, 12, B1)
        for t in range(6):
            a[4 + t, 9 + t // 2] = g[4]
        a[3, 9] = GLINT
        for (x0, y0) in ((1, 14), (4, 15), (10, 14), (13, 13), (6, 14)):
            a[y0, x0] = WEAR
    outline()
    return _np_canvas(a)


def medallion_decal(r=15):
    """The crown's floor medallion (review r4: the floor was empty): a brass ring set in the plates with
    the twelve hour marks and a four-point star, floor palette only."""
    w = 2 * r + 2
    xs, ys = _grid(w, w)
    dx, dy = xs - (r + 1), (ys - (r + 1)) * 1.25
    d = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    out = np.zeros((w, w), int)
    out[d <= r] = PL[1]
    out[(d <= r) & (d > r - 3)] = BR[1]
    out[(d <= r) & (d > r - 1)] = BR[0]
    out[(d <= r - 2) & (d > r - 3) & (dy < 0)] = BR[2]
    hm = (d <= r - 4) & (d > r - 7) & ((np.floor((a + math.pi) / (2 * math.pi) * 24 + 0.5) % 2) == 0)
    out[hm] = BR[1]
    star = (np.abs(dx) * 3 + np.abs(dy) <= r - 6) | (np.abs(dy) * 3 + np.abs(dx) <= r - 6)
    out[star] = np.where((dx + dy < 0)[star], BR[2], BR[0])
    out[d <= 1.5] = GLINT
    return _np_canvas(out)


# by the plinth at statue column x (top row first, as in rooms()): relic name per column
RELICS_TOP = {8: 'sou_wester', 12: 'anchor_board', 16: 'logbook', 20: 'oar', 24: 'mitten', 28: 'books', 32: 'basket'}
RELICS_BOT = {8: 'buoy', 12: 'candles', 16: 'cap', 20: 'lamp_one', 24: 'fish_basket', 28: 'bundle', 32: 'chisel'}


def relic_slab():
    """22x8: a low iron slab with a brass rim under a relic, so the relics read as laid out, not dropped
    (art r6 P2; floor palette only)."""
    xs, ys = _grid(8, 22)
    xs, ys = xs.astype(int), ys.astype(int)
    out = np.full((8, 22), PL[1])
    out[ys <= 1] = BR[1]
    out[ys == 0] = BR[2]
    out[(ys >= 2) & (ys <= 4)] = PL[2]
    out[ys >= 6] = SH
    out[(xs == 0) | (xs == 21)] = OUT
    out[(ys == 3) & ((xs == 2) | (xs == 19))] = GLINT
    return _np_canvas(out)


def statue_shadow(col, F, x0, y0, w, h):
    """The statue's cast shadow on the floor, down-right of the plinth."""
    pass


def well_decal(lit=True, kind=None, size=48):
    """A light well seen from above: a brass collar round a shaft going down,
    the counterweight chain; lit = conduit light rising out of it (pulsing),
    dark = nothing at all, the collar only. Play r2: the wells were small mouths in corridors, so they are
    48 px now and each is its companion's: kind 'flood' (Osk: water to the brim, lit from below), 'rings'
    (Pell: the Clockwright dial lock, twelve engraved rings on a wide collar), 'grate' (Tamsin: iron bars
    with the Admiralty's fouled anchor seal on the hasp), None/dark (Mira's: nothing at all)."""
    w = h = size
    c = size / 2
    k = size / 32
    xs, ys = _grid(h, w)
    d = np.hypot(xs - c, (ys - c) * 1.15) / k
    a = np.arctan2(ys - c, xs - c)
    out = np.zeros((h, w), int)
    out[d <= 15] = MB[1]
    out[(d <= 14) & (xs + ys < 2 * c - 2)] = MB[3]
    out[(d <= 14) & (xs + ys >= 2 * c - 2)] = MB[2]
    out[(d <= 13.2) & (d > 12.2)] = MB[4]
    if kind == 'rings':                                   # twelve rings of figures round a wide collar
        col = (d <= 14) & (d > 9.5)
        out[col & ((d * 3).astype(int) % 2 == 0)] = MB[1]
        out[col & ((np.floor((a + math.pi) / (2 * math.pi) * 48) % 4) == 0) & (d > 11)] = MB[5]
        out[(d <= 9.5) & (d > 8.8)] = MB[4]
        out[d <= 8.6] = M_INK
    else:
        out[d <= 12] = M_INK
    if kind == 'flood':                                   # Osk's: brimful, the conduit light under the water
        out[d <= 12] = PULSE[0]
        out[d <= 9] = PULSE[1]
        out[(d <= 6)] = PULSE[2]
        ring = (np.abs(d - 4) < 0.5) | (np.abs(d - 8) < 0.5) | (np.abs(d - 11.2) < 0.45)
        out[ring & (ys < c)] = PULSE[3]
        out[(np.abs(xs - c + 4 * k) < 1.5) & (np.abs(ys - c + 5 * k) < 0.8)] = MB[5]   # a glint
    elif lit:
        r0 = 8.6 if kind == 'rings' else 11
        out[d <= r0] = MI[0]
        out[d <= r0 - 2.5] = PULSE[0]
        out[d <= r0 - 5] = PULSE[1]
        out[d <= r0 - 7.5] = PULSE[2]
    else:
        # just the inner lip, then nothing (r5: it read unshaded): the far wall of the shaft a little way down
        out[(d <= 11.5) & (ys < c - 4 * k)] = MI[0]
        out[(d <= 11.5) & (ys < c - 7 * k)] = MI[1]
        out[(d <= 11.5) & (ys < c - 9.5 * k)] = MI[2]
        out[(d <= 12.2) & (d > 11.5) & (ys > c)] = MI[0]
    if kind != 'flood':
        out[(np.abs(xs - c) < 1.1) & (d <= 12)] = MI[3] if lit else MI[1]
    if kind == 'grate':                                   # Tamsin's: bars across, the seal on the hasp
        bars = (d <= 12.6) & ((((xs - c) / k + 40).astype(int) % 5 == 0) | (((ys - c) / k + 40).astype(int) % 5 == 0))
        out[bars] = MI[2]
        out[bars & ((xs + ys) % 4 == 0)] = MI[3]
        hb = (np.abs(xs - c) <= 3.5 * k) & (np.abs(ys - c - 9 * k) <= 2.5 * k)
        out[hb] = MB[3]
        out[hb & (np.abs(xs - c) < 0.9)] = MB[1]          # the anchor's shank on the seal
        out[hb & (np.abs(ys - c - 9 * k - 1) < 0.6) & (np.abs(xs - c) <= 2.5 * k)] = MB[1]
        out[hb & (np.abs(ys - c - 9 * k + 1.6) < 0.6) & (np.abs(xs - c) <= 1.2 * k)] = MB[5]
    out[(d > 14.4) & (d <= 15)] = M_INK
    return _np_canvas(out)


def puddle_decal(w, h, seed):
    """Water out of Osk's well on the plates: teal glow sheen with a glint edge (floor palette only)."""
    r = random.Random(seed)
    xs, ys = _grid(h, w)
    m = np.zeros((h, w), bool)
    for _ in range(4):
        cx, cy = r.uniform(w * 0.25, w * 0.75), r.uniform(h * 0.3, h * 0.7)
        m |= np.hypot((xs - cx) / (w * r.uniform(0.18, 0.3)), (ys - cy) / (h * r.uniform(0.18, 0.3))) <= 1
    out = np.zeros((h, w), int)
    out[m] = GLOW[0]
    e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    out[e] = PL[1]
    top = m & ~np.roll(m, 1, 0)
    out[top & (xs % 3 != 0)] = GLINT
    inner = m & np.roll(m, 2, 0) & np.roll(m, -2, 0) & np.roll(m, 2, 1) & np.roll(m, -2, 1)
    out[inner & ((xs + 2 * ys) % 7 == 0)] = GLOW[1]
    return _np_canvas(out)


def grate_decal(w, h, vertical=False):
    """Art r6 (big empty plate floors): an iron floor grate over a conduit, the teal light coming up
    between its bars (floor palette only). Bars run across the long side."""
    xs, ys = _grid(h, w)
    xs, ys = xs.astype(int), ys.astype(int)
    out = np.full((h, w), PL[1])
    along = ys if vertical else xs
    across = xs if vertical else ys
    n_across = w if vertical else h
    gap = ((along % 4) != 0) & (across >= 2) & (across < n_across - 2)
    out[gap] = GLOW[0]
    out[gap & (np.abs(across - (n_across - 1) / 2) < n_across * 0.18)] = GLOW[1]     # brightest down the middle
    out[gap & ((along % 4) == 1)] = OUT                                              # the bar's shadow on the light
    out[(xs == 0) | (ys == 0)] = PL[4]                                               # frame, lit upper left
    out[(xs == w - 1) | (ys == h - 1)] = SH
    out[((xs == 1) | (xs == w - 2)) & ((ys == 1) | (ys == h - 2))] = GLINT           # corner bolts
    return _np_canvas(out)


def hatch_decal(s=24):
    """Art r6: a riveted inspection hatch in the plates with a brass ring pull (floor palette only)."""
    xs, ys = _grid(s, s)
    xs, ys = xs.astype(int), ys.astype(int)
    out = np.full((s, s), PL[2])
    out[(xs == 0) | (ys == 0)] = SEAM
    out[(xs == s - 1) | (ys == s - 1)] = SEAM
    out[((xs == 1) | (ys == 1)) & (xs < s - 1) & (ys < s - 1)] = PL[4]
    out[((xs == s - 2) | (ys == s - 2)) & (xs > 0) & (ys > 0)] = PL[0]
    out[((xs == 3) | (xs == s - 4)) & ((ys - 3) % 6 == 0) & (ys > 1) & (ys < s - 2)] = GLINT
    d = np.hypot(xs - s / 2 + 0.5, ys - s / 2 + 1.5)
    out[(d >= 3.2) & (d < 5)] = BR[1]
    out[(d >= 3.2) & (d < 5) & (ys < s / 2 - 2) & (xs < s / 2)] = BR[2]
    out[(d >= 5) & (d < 5.9) & (ys >= s / 2 - 1)] = SH                  # the ring's shadow
    out[(ys >= 2) & (ys < 5) & (np.abs(xs - s / 2 + 0.5) < 2)] = BR[0]  # its hinge
    return _np_canvas(out)


def sweep_decal(w):
    """Art r6 (pendulum floors empty, the danger unreadable): the groove the bob's shadow runs along,
    scuffed bright where the bob has passed for centuries, brass hazard ticks every 16 px (8 px repeat
    tiles, floor palette only)."""
    h = 6
    xs, ys = _grid(h, w)
    xs, ys = xs.astype(int), ys.astype(int)
    out = np.zeros((h, w), int)
    out[ys == 0] = SH
    out[(ys >= 1) & (ys <= 3)] = PL[0]
    out[(ys == 2) & (xs % 8 < 5)] = WEAR
    out[ys == 4] = PL[4]
    tick = (xs % 16 >= 6) & (xs % 16 < 9)
    out[tick & (ys >= 1) & (ys <= 3)] = BR[1]
    out[tick & (ys == 1)] = BR[2]
    return _np_canvas(out)


def beat_plate_decal(rx=84, ry=34):
    """Art r9 (pendulum floors flat, 3/3): the beat plate under each pendulum, its set piece. A fan of brass
    graduations let into the plates behind the groove, spanning the swing (+-42 degrees), a long ray at
    each 6 degrees and a longer at each 18, an arc rim, the zero ray bright, two stops at the ends. Seen in
    the floor's perspective (squashed rx:ry). Floor palette only."""
    w, h = 2 * rx + 4, ry + 4
    xs, ys = _grid(h, w)
    cx, cy = w / 2, h - 1.0
    u, v = (xs - cx) / rx, (cy - ys) / ry
    rr = np.hypot(u, v)
    ang = np.degrees(np.arctan2(u, v))                 # 0 straight up the plates (away from the viewer)
    out = np.zeros((h, w), int)
    fan = (rr <= 1) & (np.abs(ang) <= 44)
    out[fan & (rr > 0.12)] = PL[0]                     # the plate's sunk face, a step down
    out[fan & (np.abs(rr - 0.97) < 0.03)] = BR[0]      # the rim
    out[fan & (np.abs(rr - 0.3) < 0.04)] = BR[0]
    out[fan & (np.abs(np.abs(ang) - 43) < 1.2) & (rr > 0.12)] = BR[0]
    for deg in range(-42, 43, 6):
        long_ = deg % 18 == 0
        r0 = 0.5 if long_ else 0.66
        m = fan & (rr > r0) & (rr < 0.95) & (np.abs(ang - deg) * np.pi / 180 * rr * rx < (0.9 if long_ else 0.6))
        out[m] = BR[2] if deg == 0 else (BR[1] if long_ else BR[0])
    for deg in (-42, 42):                              # the stops
        t = math.radians(deg)
        sx, sy = cx + rx * 0.97 * math.sin(t), cy - ry * 0.97 * math.cos(t)
        out[np.hypot(xs - sx, (ys - sy) * 1.6) < 3.2] = BR[1]
        out[np.hypot(xs - sx + 0.8, (ys - sy) * 1.6 + 0.8) < 1.4] = BR[2]
    return _np_canvas(out)


def chalk_decal(w, h, seed):
    """Pell's working, chalked across the plates round the dial lock: columns of figures, a ring
    diagram, a long sum that runs out of floor (glint on the plate, floor palette only)."""
    r = random.Random(seed)
    out = np.zeros((h, w), int)
    for x0 in range(2, w - 6, 6):                          # columns of little figures
        for y0 in range(2, h - 6, 6):
            if r.random() < 0.8:
                gl = r.choice(_CHALK)
                for (dx, dy) in gl:
                    out[y0 + dy, x0 + dx] = WEAR if r.random() < 0.3 else GLINT
    for t in range(0, w - 4):                              # the line under the sum
        if t % 9 != 8:
            out[h - 3, t + 2] = WEAR
    cx, cy, rr = w - 12, 7, 5                              # a ring diagram, half finished
    for k in range(0, 270, 12):
        x = int(round(cx + rr * math.cos(math.radians(k)))); y = int(round(cy + rr * math.sin(math.radians(k))))
        if 0 <= x < w and 0 <= y < h:
            out[y, x] = GLINT
    return _np_canvas(out)


_CHALK = [[(0, 0), (1, 0), (2, 0), (2, 1), (1, 2), (0, 3), (1, 3), (2, 3)],          # 2
          [(1, 0), (1, 1), (1, 2), (1, 3), (0, 1)],                                   # 1
          [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (2, 3)],           # 4
          [(0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (2, 2), (0, 3), (1, 3), (2, 3)],   # 3
          [(1, 0), (0, 1), (2, 1), (0, 2), (2, 2), (1, 3)],                           # 0
          [(0, 1), (1, 1), (2, 1), (1, 0), (1, 2)]]                                   # +


def well_prop(name):
    """Small things by the wells (16 px wide), floor palette only."""
    if name == 'rope_lamp':                               # Osk: a coil of diving line and a diver's lamp
        return _rope_lamp()
    if name == 'notice':                                  # Tamsin: the Admiralty notice on its post
        a = np.zeros((28, 16), int)
        a[10:28, 7:9] = BR[0]; a[10:28, 7] = BR[1]
        a[0:12, 1:15] = PL[0]; a[1:11, 2:14] = WEAR; a[1, 2:14] = GLINT
        for yy in (3, 5, 7):
            a[yy, 3:13 - (yy == 7) * 4] = PL[2]
        a[8:10, 10:13] = BR[1]; a[8, 11] = BR[2]            # the seal at the foot of the notice
        a[27, 5:11] = OUT
        return _np_canvas(a)
    if name == 'plaque':                                  # Pell: the dial lock's key plate, engraved (review r5:
        a = np.zeros((14, 48), int)                       # chalk digits read as debug text)
        xs, ys = _grid(14, 48)
        a[:, :] = BR[1]
        a[0, :] = BR[2]; a[:, 0] = BR[2]; a[13, :] = BR[0]; a[:, 47] = BR[0]
        for (cx, rr) in ((9, 5), (39, 5)):                 # two ring diagrams, twelve marks each
            d = np.hypot(xs - cx, (ys - 7) * 1.0)
            a[np.abs(d - rr) < 0.5] = BR[0]
            a[np.abs(d - (rr - 2.5)) < 0.45] = BR[0]
            a[(d < 0.8)] = GLINT
        for yy in (4, 7, 10):                               # engraved lines of figures between them
            for xx in range(17, 32):
                if (xx * 7 + yy * 3) % 5 != 0:
                    a[yy, xx] = BR[0]
            a[yy - 1, 17:32] = np.where(a[yy - 1, 17:32] == BR[1], BR[2], a[yy - 1, 17:32])
        return _np_canvas(a)
    if name == 'hook':                                    # Mira's: a lamp hook with nothing on it
        a = np.zeros((28, 16), int)
        a[4:28, 6:8] = BR[0]; a[4:28, 6] = BR[1]
        a[4, 6:13] = BR[1]; a[5:9, 12] = BR[0]; a[9, 11] = BR[0]
        a[27, 3:11] = OUT
        return _np_canvas(a)
    raise KeyError(name)


def _rope_lamp():
    a = np.zeros((16, 16), int)
    xs, ys = _grid(16, 16)
    d = np.hypot(xs - 6, (ys - 10) * 1.3)
    a[(d <= 5.5) & (d > 1.5)] = BR[1]
    a[((d <= 5.5) & (d > 1.5)) & ((np.round(d * 2).astype(int) % 2) == 0)] = BR[0]
    a[(d <= 5.5) & (d > 4.6) & (ys < 9)] = BR[2]
    a[3:12, 11:15] = PL[0]; a[4:10, 12:14] = GLOW[1]; a[2, 12:14] = BR[1]; a[11, 11:15] = BR[0]
    m = a != 0
    e = (np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~m
    a[e] = OUT
    return _np_canvas(a)


def dial_decal(r=40, lift_open=False):
    """The wells' great dial in the floor: rings of Clockwright figures (tick
    marks) round the lift's square cage; the cage drops when the lift rises."""
    w = h = 2 * r
    xs, ys = _grid(h, w)
    d = np.hypot(xs - r, ys - r)
    a = np.arctan2(ys - r, xs - r)
    lit = np.clip(0.55 - 0.5 * (xs - r) / r - 0.45 * (ys - r) / r, 0, 1)
    out = np.zeros((h, w), int)
    out[d <= r - 1] = MB[1]
    out[d <= r - 4] = np.where(lit[d <= r - 4] > 0.5, MB[2], MB[1])
    for ring, nmarks in ((r - 7, 48), (r - 14, 24)):
        band = (d <= ring) & (d > ring - 4)
        out[band] = MI[1]
        mk = band & ((np.floor((a + math.pi) / (2 * math.pi) * nmarks * 2) % 2) == 0)
        out[mk] = MB[4]
    for k in range(4):                                       # the four quarter marks: the four wells
        t = k * math.pi / 2
        m = (np.abs(-(xs - r) * math.sin(t) + (ys - r) * math.cos(t)) < 2.5) & \
            ((xs - r) * math.cos(t) + (ys - r) * math.sin(t) > r - 18) & (d < r - 3)
        out[m] = MB[5]
    out[(d > r - 1.5) & (d <= r)] = M_INK
    sq = (np.abs(xs - r) <= 14) & (np.abs(ys - r) <= 14)
    out[sq] = MI[0] if not lift_open else M_INK
    bars = sq & ((np.abs(xs - r) > 12) | (np.abs(ys - r) > 12) | ((xs.astype(int) % 5) == 0))
    if not lift_open:
        out[bars] = MB[2]
        out[sq & (np.abs(ys - r) > 12) & (ys < r)] = MB[4]
        out[sq & (np.abs(xs - r) <= 4) & (np.abs(ys - r) <= 4)] = MB[4]
    else:
        out[sq & ((np.abs(xs - r) > 12) | (np.abs(ys - r) > 12))] = MB[0]
        out[sq & (np.abs(xs - r) <= 10) & (np.abs(ys - r) <= 10)] = PULSE[1]
        out[sq & (np.abs(xs - r) <= 5) & (np.abs(ys - r) <= 5)] = PULSE[2]
    return _np_canvas(out)


def lift_decal(down=False):
    """The crown's lift cage, seen from above: a brass box of bars over a shaft."""
    out = np.zeros((32, 32), int)
    out[:, :] = MB[1]
    out[3:29, 3:29] = M_INK if down else MI[0]
    for x in range(3, 29, 5):
        out[3:29, x] = MB[2]
    out[0, :] = M_INK; out[-1, :] = M_INK; out[:, 0] = M_INK; out[:, -1] = M_INK
    out[1, 1:31] = MB[4]
    out[2:31, 1] = MB[3]
    return _np_canvas(out)


def chair_decal():
    """The keeper's chair at the heart: a plain high-backed wooden chair worn
    pale on the arms (stone palette's bronze and greys)."""
    c = Canvas(22, 28)
    c.rect(5, 1, 12, 13, BZ[0]); c.rect(6, 2, 10, 11, BZ[1])
    for x in (8, 11, 14):
        c.rect(x, 3, 1, 10, BZ[0])
    c.rect(6, 2, 10, 1, BZ[2])
    c.rect(3, 13, 16, 6, BZ[1]); c.rect(3, 13, 16, 1, BZ[2])
    c.rect(2, 10, 3, 8, ST[4]); c.rect(17, 10, 3, 8, ST[3])
    c.rect(2, 10, 3, 1, ST[5])
    for x in (4, 16):
        c.rect(x, 19, 2, 8, BZ[0])
    c.outline(S_OUT)
    return c


# each stand's foot (px) on the heart's face (centre C(16.5), C(18.5) = 264, 296)
STAND_FEET = [(329, 239), (356, 318), (290, 406), (172, 318)]    # art r9: on the XII, III, VI, IX axes (r14: XII's beside
#   its axis, so the hands meeting at twelve don't run into its post; r17: 64 px right, clear of the minute hand's run to I;
#   art r29: 329, not 328, so the lamp head's outline starts on a tile edge: at 328 its one left column dragged the dial
#   tile beside it into palette 7 (unify), where the dial's dark mapped onto the lamp outline and stayed black in the bloom;
#   art r30: 239, not 240, so the cage's bottom outline ends on a tile row: at 240 one outline pixel took the dial tile
#   below the head's right corner into palette 7, a flat block in the bloom)
CROWN_STANDS = [(5, 12), (17, 12), (8, 19), (14, 19)]                  # art r15: the crown's cold stands
STAND_CELLS = [(20, 14), (22, 19), (18, 25), (10, 19)]           # the cell each foot stands in (blocked)


def lampstand_decal(lit=False):
    """An iron lamp stand at a quarter of the face (art r8: 20x48, was 14x34 and read as a stub): a tripod
    foot, a tall post with a brass collar, a big caged lantern head whose glass is dark (or lit: its flame
    cycles), a ring on top to carry it by."""
    c = Canvas(20, 48)
    c.rect(9, 16, 3, 27, LIRON[1]); c.rect(9, 16, 1, 27, LBR[1])                 # the post, lit edge
    for x in list(range(3, 9)) + list(range(12, 18)):                            # tripod feet
        y = 46 - abs(x - 10) // 2 + 2
        c.set(x, min(y, 46), LIRON[0]); c.set(x, min(y, 46) - 1, LIRON[1])
    c.rect(7, 41, 7, 2, LIRON[0]); c.rect(7, 41, 7, 1, LBR[1])
    c.rect(7, 26, 7, 2, LBR[2]); c.rect(7, 26, 3, 1, LBR[3])                    # brass collar
    c.rect(8, 14, 5, 2, LBR[1])
    c.rect(3, 3, 15, 12, LBR[1])                                                # the lantern: brass cage
    # art r34 ("the lamp glass flashes white in the hold", 3/3): the glass is fixed colours (deep orange
    # rim, warm gold); only the 3x3 flame core runs the cycle (the whole glass took the cycle's white one step in three)
    c.rect(5, 5, 11, 8, P(5, 14) if lit else LIRON[0])                         # glass
    if lit:
        c.rect(7, 6, 7, 6, LBR[3]); c.rect(8, 7, 5, 5, LFL[1]); c.rect(9, 8, 3, 3, LFL[0])   # r38 (static, 3/3): a
        # 5x5 halo one step behind the core, so the breath covers 25 px, not 9     # (r34: a fixed warm gold, the core flickers)
    else:
        c.rect(6, 6, 2, 3, LIRON[1])                                            # a cold glint on the glass
    for x in (5, 10, 15):
        c.rect(x, 5, 1, 8, LBR[0])                                              # the cage's bars
    c.rect(3, 3, 15, 1, LBR[3]); c.rect(3, 3, 1, 12, LBR[2])
    c.rect(2, 2, 17, 1, LBR[2]); c.rect(5, 1, 11, 1, LBR[3])                    # its roof
    c.rect(8, 0, 5, 1, LBR[2])
    c.outline(L_OUT)
    return c


_LETTER = {'I': ['XXX', '.X.', '.X.', 'XXX'], 'V': ['X...X', 'X...X', '.X.X.', '..X..'],
           'X': ['X..X', '.XX.', '.XX.', 'X..X']}


def _roman(word):
    return ['.'.join(_LETTER[ch][j] for ch in word) for j in range(4)]


GLYPH9 = {'I': ['XX'] * 9,
          'V': ['XX....XX', 'XX....XX', '.XX..XX.', '.XX..XX.', '.XX..XX.', '..XXXX..', '..XXXX..', '...XX...', '...XX...'],
          'X': ['XX....XX', 'XX....XX', '.XX..XX.', '..XXXX..', '...XX...', '..XXXX..', '.XX..XX.', 'XX....XX', 'XX....XX']}
HOURS = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
ROMAN = {w: _roman(w) for w in HOURS}


def face_decal(r=128, minute=-120, hour=-100, hands=True):
    """The clock face the Warden fights on: a brass bezel, a black ground with
    a gold chapter ring with all twelve Roman numerals, an hour bar inside
    the ring at each hour, minute ticks, the two hands stopped at a quarter to
    twelve, the centre boss the chair stands on. Mostly symmetric so the
    quarters share tiles."""
    w = h = 2 * r
    xs, ys = _grid(h, w)
    dx, dy = xs - r, ys - r
    adx, ady = np.abs(dx), np.abs(dy)
    d = np.hypot(dx, dy)
    a = np.arctan2(ady, adx)
    out = np.zeros((h, w), int)
    lit = np.clip(0.55 - 0.5 * dx / r - 0.45 * dy / r, 0, 1)
    out[d <= r - 1] = np.where(lit[d <= r - 1] > 0.5, GOLD[1], GOLD[0])     # the bezel
    out[(d <= r - 1) & (d > r - 3)] = RUN[0]
    out[d <= r - 6] = FACE[0]
    ring = (d <= r - 8) & (d > r - 22)
    out[ring] = FACE[1]
    out[(d <= r - 9) & (d > r - 10)] = GOLD[0]
    out[(d <= r - 21) & (d > r - 22)] = GOLD[0]
    # minute ticks in the chapter ring
    tk = ring & (d > r - 13) & (d < r - 10) & ((np.floor(a / (math.pi / 2) * 15 + 0.5) % 1) == 0) & \
        (np.abs((a / (math.pi / 2) * 15) - np.round(a / (math.pi / 2) * 15)) < 0.12 * 15 / np.maximum(d, 1) * 3)
    out[tk] = GOLD[1]
    # hour bars inside the chapter ring at every hour (review r2: only III/IX read)
    for deg in range(0, 360, 30):
        t = math.radians(deg)
        along = dx * math.cos(t) + dy * math.sin(t)
        across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
        bar = (along > r - 32) & (along < r - 24) & (across < 2.6)
        out[bar] = GOLD[1]
        out[bar & (across > 1.6)] = GOLD[0]
    # inner field. Art r7: even rings every 6 px read as a vinyl record / a target. Now a dark field with a
    # sunburst engraved in its outer band (a line every 6 degrees), one gold track, a seconds-style minute
    # track of 60 ticks round the inner field, and the middle plain, lit warm round the chair (below)
    inner = d <= r - 24
    out[inner] = FACE[0]
    ang = np.arctan2(dy, dx)
    burst = inner & (d > r - 44) & (d < r - 26) & \
        (np.abs(((ang + math.pi) / (2 * math.pi) * 60 + 0.5) % 1 - 0.5) * 2 * math.pi * d / 60 < 0.55)
    out[burst] = FACE[2]
    out[(d <= r - 44) & (d > r - 46)] = GOLD[0]
    mt = (d <= r - 48) & (d > r - 53) & \
        (np.abs(((ang + math.pi) / (2 * math.pi) * 60 + 0.5) % 1 - 0.5) * 2 * math.pi * d / 60 < 0.6)
    out[mt] = FACE[3]
    out[mt & (np.abs(((ang + math.pi) / (2 * math.pi) * 12 + 0.5) % 1 - 0.5) * 2 * math.pi * d / 12 < 1.1)] = GOLD[1]
    out[(d <= r - 54) & (d > r - 55)] = FACE[2]
    # art r8: a faint guilloche engraved in the plain inner field (it read as an empty black disc)
    for k in range(5):
        gl = inner & (out == FACE[0]) & (d > 34) & (d < r - 56) & \
            (np.abs(d - (r - 74 + 9 * np.sin(8 * ang + k * 0.63))) < 0.55)
        out[gl] = FACE[1]
    # the chair's light: a warm halo on the dark field round the boss (dithered toward the field's lighter greys)
    halo = inner & (d > 22) & (d < 46) & ~burst & ~mt & (out == FACE[0])
    bay8 = ((xs.astype(int) * 3 + ys.astype(int) * 5) % 8) / 8.0
    out[halo & (bay8 < np.clip((46 - d) / 24 * 0.9, 0, 1))] = FACE[2]
    out[halo & (d < 32) & (bay8 < np.clip((32 - d) / 10 * 0.8, 0, 1))] = FACE[3]
    # numerals (not mirrored)
    # art r8: numerals in 2 px strokes, 9 px tall, 2 px apart (the 2x-scaled serif font ran IIII and VIII
    # together into bars at 1x)
    def stamp(word, cx, cy):
        rows = ['  '.join(GLYPH9[ch][j] for ch in word) for j in range(9)]
        ww = len(rows[0])
        x0, y0 = int(cx - ww / 2), int(cy - 4.5)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == 'X':
                    out[y0 + j, x0 + i] = GOLD[1]
                    if j + 1 < 9 and rows[j + 1][i] != 'X' or j == 8:
                        out[y0 + j, x0 + i] = GOLD[0]           # the stroke's foot a shade down
    for k, word in enumerate(HOURS):                     # all twelve, upright, in the chapter ring
        t = math.radians(k * 30 - 90)
        stamp(word, r + (r - 15) * math.cos(t), r + (r - 15) * math.sin(t))
    # hands: hour hand to XII-ish, minute hand to IX (a quarter to twelve)
    def hand(ang_deg, length, width, col, colk):
        t = math.radians(ang_deg)
        along = dx * math.cos(t) + dy * math.sin(t)
        across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
        wid = width * np.clip(1 - along / length, 0.25, 1)
        m = (along > -10) & (along < length) & (across < wid)
        out[m] = col
        out[m & (across > wid - 1)] = colk
    # art r14: the minute hand stops at XI (five to twelve) and is as long as the finale's sprite hand
    # (clockfx_art HAND_R0 + HAND_L), which takes over from it on screen (minute=None: the face without it)
    ML_ = 24 + 90
    if hands:
        hand(hour, r - 50, 7.5, GOLD[1], GOLD[0])     # art r7: heavier hands (they read as needles)
        if minute is not None:
            hand(minute, ML_, 4, GOLD[1], GOLD[0])
    for (ang_deg, L_) in (() if not hands else ((hour, r - 50),) if minute is None or hour == minute else ((hour, r - 50), (minute, ML_))):   # a dark spine (one when they lie together)
        t = math.radians(ang_deg)
        along = dx * math.cos(t) + dy * math.sin(t)
        across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
        out[(along > 24) & (along < L_ - 14) & (across < 0.7)] = GOLD[0]
    # the centre boss
    out[d <= 22] = GOLD[0]
    out[(d <= 20) & (lit > 0.5)] = GOLD[1]
    out[d <= 14] = FACE[3]
    out[(d > r - 1.6) & (d <= r)] = CL_OUT
    return _np_canvas(out)


def beam_decal(w=168, post=(12, 156), drop=12):
    """An iron girder across the shaft, the top pendulum's bracket hung under it (review r3: it floated
    in the ink), on two short posts down onto the niche towers."""
    h = 10 + drop
    c = Canvas(w, h)
    c.rect(0, 0, w, 10, M_INK)
    c.rect(1, 1, w - 2, 8, MI[1])
    c.rect(1, 1, w - 2, 1, MI[3])
    c.rect(1, 4, w - 2, 2, MI[2])
    c.rect(1, 8, w - 2, 1, MI[0])
    for x in range(6, w - 4, 12):
        c.set(x, 2, MB[3]); c.set(x, 7, MB[1])
    for x0 in post:
        c.rect(x0 - 1, 9, 8, drop + 1, M_INK)
        c.rect(x0, 9, 6, drop, MI[1])
        c.rect(x0, 9, 1, drop, MI[3])
    return c


def spindle_decal():
    """The Regulator at rest (field): a flyball governor as tall as two people (art r6 P2: the 40x48 post
    read as a tiny prop for a boss). An iron housing with a dial, a brass collar, the spindle, two arms
    with heavy brass balls hanging slack, a toothed crown wheel at the top. Machine palette, no cycled slots."""
    W_, H_ = 64, 80
    a = np.zeros((H_, W_), int)
    xs, ys = _grid(H_, W_)
    cx = 32
    # the housing: an iron drum, lit left
    hm = (np.abs(xs - cx + 0.5) < 15) & (ys >= 60) & (ys < 78)
    t = (xs - cx + 15) / 30.0
    a[hm] = np.where(t < 0.25, MI[3], np.where(t < 0.7, MI[2], MI[1]))[hm]
    a[hm & (ys < 62)] = MI[3]
    a[(np.abs(xs - cx + 0.5) < 15) & (ys >= 76) & (ys < 78)] = MI[0]
    dial = np.hypot(xs - cx + 0.5, ys - 69) < 5
    a[dial] = MB[5]
    a[dial & (np.hypot(xs - cx + 0.5, ys - 69) > 4)] = MB[1]
    a[(np.abs(xs - cx + 0.5) < 0.6) & (ys >= 66) & (ys < 69)] = M_INK            # the needle
    a[(np.abs(xs - cx + 0.5) < 15) & (np.abs(ys - 60) < 1)] = MB[3]               # the collar band
    a[(np.abs(xs - cx + 0.5) < 15) & (np.abs(ys - 74) < 0.6)] = MB[1]
    # the spindle
    sp = (np.abs(xs - cx + 0.5) < 2.5) & (ys >= 8) & (ys < 60)
    a[sp] = MB[2]
    a[sp & (xs < cx - 1)] = MB[4]
    a[sp & (xs >= cx + 1)] = MB[1]
    # the sleeve on the spindle the arms pull up and down, and its link arms
    sl = (np.abs(xs - cx + 0.5) < 5) & (ys >= 40) & (ys < 46)
    a[sl] = np.where(xs < cx, MB[3], MB[1])[sl]
    for side in (-1, 1):
        bx, by = cx + side * 18, 34
        for k in range(30):                                       # the arm: hinge at the top to the ball
            f = k / 29.0
            x = int(round(cx + side * (2 + f * (abs(bx - cx) - 2)))); y = int(round(12 + f * (by - 12)))
            a[y, x] = MI[3]; a[y + 1, x] = MI[1]
        for k in range(12):                                       # the link from the ball's arm to the sleeve
            f = k / 11.0
            x = int(round(cx + side * (4 + f * 9))); y = int(round(42 - f * 14))
            a[y, x] = MI[2]
        d = np.hypot(xs - bx + 0.5, ys - by)
        ball = d <= 7.5
        lit = -(xs - bx) - (ys - by)
        a[ball] = np.where(lit > 5, MB[5], np.where(lit > 0, MB[4], np.where(lit > -6, MB[2], MB[1])))[ball]
        a[ball & (np.hypot(xs - bx + 3, ys - by + 3) < 1.5)] = MB[5]
    # the crown wheel at the top: a toothed bronze disc seen edge-on, and the bevel gear driving it
    cw = (np.abs(xs - cx + 0.5) < 11) & (ys >= 4) & (ys < 10)
    a[cw] = MB[3]
    a[cw & (ys == 4) & ((xs % 3) == 0)] = 0
    a[cw & (ys >= 8)] = MB[1]
    a[(np.abs(xs - cx + 0.5) < 4) & (ys >= 0) & (ys < 4)] = MB[2]
    c = _np_canvas(a)
    c.outline(M_INK)
    return c


# ---------------------------------------------------------------------------
# post-paint: the real floors, the pit's machinery, shadows of the big things
def _post(spec, r):
    col, walk, cls = r['col'], r['walk'], r['cls']
    H_, W_ = col.shape
    floor0 = r['floor0']
    F = cls == 1
    xs, ys = _grid(H_, W_)
    # 1. the floor: replace the base texture by riveted plates, keeping each
    #    pixel's light (floor shadow = DARK, light pools = LIGHT)
    pk = spec.get('plates', {})
    big = plate_floor(H_, W_, spec.get('seed', 1) + 5, wear_pts=spec.get('wear', ()),
                      quiet=None, **pk)
    for z in spec.get('treads', ()):
        m = TF.shape_mask(z, xs, ys)
        tt = TF.tiled(tread_tex(0), H_, W_)
        big[m] = tt[m]
    DK, LT = TF.DARK, TF.LIGHT
    m0 = F & (col == floor0)
    m1 = F & (col == DK[floor0]) & ~m0
    m2 = F & (col == LT[floor0]) & ~m0
    col[m0] = big[m0]
    col[m1] = DK[big[m1]]
    col[m2] = LT[big[m2]]
    # art r8 (the crown's floor bare round its medallion): a radial inlay, dark brass lines from the middle out
    # to the edge and two rings, and the shadow of the great crown ring hanging overhead (cx, cy, rx, ry, n)
    for (rcx, rcy, rrx, rry, n) in spec.get('radial', ()):
        e = np.hypot((xs - rcx) / rrx, (ys - rcy) / rry)
        ang = np.arctan2((ys - rcy) * rrx / rry, xs - rcx)
        fl = F & ((col // 16) == 1) & (e < 0.97)
        sh = fl & (e > 0.6) & (e < 0.74)
        col[sh] = DK[col[sh]]
        spoke = fl & (e > 0.26) & (np.abs(((ang / (2 * math.pi) * n) + 0.5) % 1 - 0.5) * 2 * math.pi * e * rrx / n < 0.6)
        col[spoke] = BR[0]
        for er in (0.42, 0.88):
            col[fl & (np.abs(e - er) * rry < 0.6)] = BR[0]
            col[fl & (np.abs(e - er - 1.0 / rry) * rry < 0.5)] = PL[4]
    # review r4: a shadow along each wall's foot (floor pixels just below a wall)
    wall = cls == 2
    foot = np.zeros_like(F)
    for k in range(1, 4):
        foot |= np.roll(wall, k, 0)
    fm = foot & F & ((col // 16) == 1)
    col[fm] = DK[col[fm]]
    # art r6: the kept lamps' light. A 28x12 inlay under each did not read (lit and taken looked the same):
    # an 88x44 pool, one step lighter (LIGHT) dithered out to its edge, two steps in its middle, drawn on the
    # finished plate floor so the seams and rivets show through
    bay = _bay(H_, W_)
    # Ch8 art r40 (the Hall's pools showed as hard pale rectangles beside the statues at 2x): a pool's light in an
    # 8x8 cell that also holds a statue went into the stone palette with the statue, as a flat block; 'pool_r' sizes
    # the pools to fit between them and no pool pixel lands in a cell under a decal box listed in 'pool_avoid'
    prx, pry = spec.get('pool_r', (44.0, 22.0))
    avoid = np.zeros_like(F)
    for (ax0, ay0, ax1, ay1) in spec.get('pool_avoid', ()):
        avoid[(ay0 // 8) * 8:((ay1 + 7) // 8) * 8, (ax0 // 8) * 8:((ax1 + 7) // 8) * 8] = True
    for (cx, cy) in spec.get('pools', ()):
        e = np.hypot((xs - cx) / prx, (ys - cy) / pry)
        fl = F & ((col // 16) == 1) & ~avoid
        m = fl & (e <= 1) & (bay < np.clip((1 - e) * 3.0, 0, 1))
        col[m] = LT[col[m]]
        m = fl & (e <= 0.6) & (bay < np.clip((0.6 - e) * 4.0, 0, 1))
        col[m] = LT[col[m]]
    # art r7: bands of light across the plates from the high slits (x0, y0, width, length, slant px per px)
    for (bx, by, bw, bl, sl) in spec.get('bands', ()):
        u = (xs - bx) - (ys - by) * sl
        m = F & ((col // 16) == 1) & (u >= 0) & (u < bw) & (ys >= by) & (ys < by + bl)
        edge = (u < 2) | (u >= bw - 2)
        m &= ~edge | (bay < 0.5)
        col[m] = LT[col[m]]
    if spec.get('runner'):
        x0, y0, x1, y1 = spec['runner']
        runner_paint(col, F & (m0 | m1 | m2), xs, ys, x0, x1, y0, y1)
    # 2. the pit: machinery below in every mass cell (or plain ink)
    mass = cls == 0
    if spec.get('mass') == 'pit_deep':
        pm = pit_mass(H_, W_, spec.get('seed', 1) + 11, stagger=spec.get('pit_stagger', False))
        if spec.get('pit_lift'):
            # art r8 (the Hall's top 40% read as flat black): the far works a step up, so the gears show
            lift = {MI[0]: MI[1], MI[1]: MI[2], MI[2]: MI[3], MI[3]: MB[1]}
            pm = np.vectorize(lambda v: lift.get(v, v))(pm)
        mass = mass & (col == OUT)                 # not the drop faces under the ledges
        col[mass] = pm[mass]
        # depth: the machinery fades toward the ink a little way from any edge
        near = np.zeros_like(mass)
        solid = ~mass
        for k in range(1, 9):
            near |= mass & (np.roll(solid, k, 0) | np.roll(solid, k, 1) | np.roll(solid, -k, 1))
        fade = mass & near & (_bay(H_, W_) < 0.7)
        col[fade] = M_INK
    # 3. decals drawn after the floor so they keep their own colours
    for (x0, y0, cv) in spec.get('post_decals', ()):
        a = np.array(cv.px, dtype=np.int32)
        hh, ww = a.shape
        sub = col[y0:y0 + hh, x0:x0 + ww]
        m = (a % 16) != 0
        sub[m[:sub.shape[0], :sub.shape[1]]] = a[:sub.shape[0], :sub.shape[1]][m[:sub.shape[0], :sub.shape[1]]]
    for (ccx, ccy, crx, cry) in spec.get('contact', ()):
        m = F & ((col // 16) == 1) & (np.hypot((xs - ccx) / crx, (ys - ccy) / cry) <= 1)
        col[m] = DK[col[m]]
    for (x0, y0, w, h, strength) in spec.get('cast', ()):
        # a cast shadow (down-right), only on floor and pit
        sh = (xs >= x0 + 3) & (xs < x0 + w + 3) & (ys >= y0 + 3) & (ys < y0 + h + 3)
        # review r3: a dithered shadow read as a speckle halo by the plinths; solid, one step darker, on every
        # 8x8 tile of plain floor. Tiles the statue shares stay dithered: solid there, the shadow's colours
        # outvote the statue's own in Tileset.unify's palette 7 and the stone turns gold
        if strength < 0.4:
            sh &= (_bay(H_, W_) < strength)
        else:
            nf = (~F | ((col // 16) != 1) & ((col % 16) != 0)).reshape(H_ // 8, 8, W_ // 8, 8).any(axis=(1, 3))
            mixed = np.repeat(np.repeat(nf, 8, 0), 8, 1)
            # art r7: the dithered shadow on those tiles read as leftover checker patches by each statue. On a
            # tile the stone shares, the shadow is painted in the stone's own darkest grey (ST[0], close to the
            # plates' shadow tone), which adds no colour for Tileset.unify to count against the stone
            stone = ((col // 16) == 4).reshape(H_ // 8, 8, W_ // 8, 8).any(axis=(1, 3))
            stone = np.repeat(np.repeat(stone, 8, 0), 8, 1)
            st_sh = sh & mixed & stone & F & ((col // 16) == 1)
            sh &= ~mixed | (_bay(H_, W_) < strength)
            sh &= ~st_sh
            col[st_sh] = ST[0]
        sh &= (F | mass)
        # art r8: only the floor's own pixels darken. DK on the statue standing in its own shadow dithered the
        # stone over every floor tile (the "checker-dithered cones" of reviews r6-r8)
        sh &= ~F | ((col // 16) == 1)
        col[sh & F] = DK[col[sh & F]]
        col[sh & mass] = M_INK
    keep_cycles(col)
    r['plain'][:] = False
    return r


CYCLED = {3: range(12, 16), 2: range(12, 16), 4: range(11, 14), 5: range(6, 9)}   # CYCLES' slots


def keep_cycles(col):
    """A tile that mixes palettes is redrawn in palette 7 (Tileset.unify), which does not cycle,
    so gear teeth on the floor's edge never turned (review r2). Every 8x8 tile holding cycled slots
    is pulled into that palette: its other pixels take the nearest still colour of the palette."""
    pals = TF.PALS
    rgb = np.zeros((128, 3))
    for v in range(16, 112):
        if v % 16:
            rgb[v] = pals[v // 16 - 1][v % 16]
    H_, W_ = col.shape
    for ty in range(0, H_ - 7, 8):
        for tx in range(0, W_ - 7, 8):
            t = col[ty:ty + 8, tx:tx + 8]
            nz = (t % 16) != 0
            best, bn = None, 0
            for pal, slots in CYCLED.items():
                n = int((((t // 16) == pal) & np.isin(t % 16, list(slots))).sum())
                if n > bn:
                    best, bn = pal, n
            if best is None:
                continue
            other = nz & ((t // 16) != best)
            if not other.any():
                continue
            still = [best * 16 + k for k in range(1, 16) if k not in CYCLED[best]]
            sr = rgb[still]
            for v in np.unique(t[other]):
                c = rgb[v]
                t[other & (t == v)] = still[int(np.argmin(((sr - c) ** 2).sum(1)))]


def pure_tiles(col, maxn=2):
    """Art r30 (a flat block in the heart's bloom): an 8x8 tile with one or two pixels of another palette (a lamp's
    outline corner, a wall pixel at the dial's rim) is redrawn whole in palette 7 by Tileset.unify, where the dial's
    colours are only near copies and bloom off-colour. Those few pixels take the nearest colour of the tile's own
    palette instead, so the tile stays in it."""
    pals = TF.PALS
    rgb = np.zeros((128, 3))
    for v in range(16, 112):
        if v % 16:
            rgb[v] = pals[v // 16 - 1][v % 16]
    H_, W_ = col.shape
    for ty in range(0, H_ - 7, 8):
        for tx in range(0, W_ - 7, 8):
            t = col[ty:ty + 8, tx:tx + 8]
            nz = (t % 16) != 0
            ps, cnt = np.unique((t // 16)[nz], return_counts=True)
            if len(ps) < 2 or cnt.sum() - cnt.max() > maxn:
                continue
            best = ps[np.argmax(cnt)]
            own = [best * 16 + k for k in range(1, 16)]
            sr = rgb[own]
            other = nz & ((t // 16) != best)
            for v in np.unique(t[other]):
                t[other & (t == v)] = own[int(np.argmin(((sr - rgb[v]) ** 2).sum(1)))]


def _paint_room_clock(orig):
    def pr(spec):
        sp = {k: v for k, v in spec.items() if k not in ('post_decals', 'cast', 'wear', 'treads', 'runner', 'pools')}
        if sp.get('mass') == 'pit_deep':
            sp['mass'] = 'pit'
        r = orig(sp)
        r = _post(spec, r)
        if spec.get('pure_tiles'):
            pure_tiles(r['col'])
        return r
    return pr


# ---------------------------------------------------------------------------
def rooms():
    R = {}
    # ==== the escapement: the stair foot at the west, three gates across the hall (T1 tick, K1 tock,
    # T2 tick), an alcove north of chamber 1 behind K2 (tock), the way on to the gear pit at the east ====
    gates = {'T1': 10, 'K1': 17, 'T2': 24}
    partitions = []
    for nm, gx in gates.items():
        partitions += [(C(gx), C(13), partition_decal(C(3))),          # rows 13-15 above the door
                       (C(gx), C(18), partition_decal(C(6)))]          # rows 18-23 below it
    blocks = []
    for gx in gates.values():
        blocks += [(C(gx), C(13), C(gx + 1), C(16)), (C(gx), C(18), C(gx + 1), C(24))]

    def door_decals(state):
        """The four doors' shutters for tick (T open, K shut) or tock."""
        dec, blk = [], []
        for nm, gx in gates.items():
            shut = (nm.startswith('K')) == (state == 'tick')
            dec.append((C(gx), C(16), shutter_decal(16, 32, open_=not shut)))
            if shut:
                blk.append((C(gx), C(16), C(gx + 1), C(18)))
        shut = state == 'tick'                                   # K2: the alcove's mouth, a tock door
        dec.append((C(13), C(12), shutter_decal(32, 16, horizontal=True, open_=not shut)))
        if shut:
            blk.append((C(13), C(12), C(15), C(13)))
        return dec, blk
    tick_dec, tick_blk = door_decals('tick')
    tock_dec, tock_blk = door_decals('tock')
    door_cells = [(gx, y) for gx in gates.values() for y in (16, 17)] + [(13, 12), (14, 12)]
    winders = [(5, 14), (15, 19), (22, 14)]
    R['clock_escapement'] = dict(
        plates=dict(pw=64, ph=32, stagger=True, mottle=True),   # Ch8 art r13: long staggered patchwork plates
        w=36, h=26, seed=811, kind='plate', wall='machine', mass='pit_deep', void_mass='pit_deep',
        floor=[('rect', C(1), C(13), C(32), C(24)), ('rect', C(12), C(9), C(16), C(13)),
               ('rect', C(32), C(16), C(36), C(18)), ('rect', C(2), C(10), C(5), C(13))],
        wall_zones=[(('rect', C(10), 0, C(26), C(13)), 'works')],
        features=[(C(2), 'arch', C(13)), (C(6), 'gearwall'), (C(27), 'gearwall'),
                  (C(17) + 8, 'governor', C(13)), (C(22), 'gauge', C(13)),
                  (C(8), 'conduit'), (C(30), 'conduit'), (C(12) + 8, 'conduit', C(9)), (C(32) + 4, 'dialwall')],
        # the alcove's mouth is the K2 door only: posts at (12,12) and (15,12) close its sides (Ch8 M2 leak)
        decals=partitions + tick_dec + [(C(x) - 4, C(y) - 12, winder_decal()) for (x, y) in winders]
               + [(C(12), C(12), partition_decal(C(1))), (C(15), C(12), partition_decal(C(1)))],
        block=blocks + tick_blk + [(C(5), C(14), C(6), C(15)), (C(15), C(19), C(16), C(20)), (C(22), C(14), C(23), C(15)),
                                   (C(12), C(12), C(13), C(13)), (C(15), C(12), C(16), C(13)),
                                   (C(26), C(19), C(30), C(22)), (C(11), C(20), C(15), C(23))],   # the crown pits
        inlays=[('glow', C(3), C(15), 30, 14)],
        # art r6: the chambers' middles were bare grid: conduit grates and inspection hatches, flat on the plates
        post_decals=[(C(26), C(19), crown_pit_decal()), (C(29), C(14) + 4, hatch_decal()),
                     (C(19), C(21), grate_decal(32, 16)), (C(20) + 4, C(15), hatch_decal()),
                     (C(11), C(20), escape_pit_decal()), (C(7), C(19), grate_decal(32, 16))],
        # art r7: light falling in bands from the slits in the works wall, across each chamber
        bands=[(C(2), C(13), 18, C(10), 0.6), (C(12) + 6, C(13), 14, C(10), 0.6),
               (C(19), C(13), 16, C(10), 0.6), (C(26) + 8, C(13), 20, C(10), 0.6)],
        wear=[(C(x) + 8, C(y) + 12, 20) for (x, y) in winders] + [(C(gx) + 8, C(17), 18) for gx in gates.values()]
             + [(C(3), C(14), 22), (C(34), C(17), 18)],
        treads=[('rect', C(32), C(16), C(36), C(18))],
        alts=[('tock', dict(decals=tock_dec, block=tock_blk), door_cells, 'set'),
              ('tick', dict(decals=tick_dec, block=tick_blk), door_cells, 'set')],
    )
    # ==== the gear pit: islands W, AB, BC, E on rows 17-21; gears A (cx 9), B (18), C (27) centred on row 19;
    # north islands over A (a chest) and C (the archive door); all else falls away into the dark ====
    G = {'a': 9, 'b': 18, 'c': 27}
    base_par = {'a': 'ns', 'b': 'ew', 'c': 'ns'}

    def gear_state(g, par):
        cx = G[g]
        disc = gear_disc(2.5, par)
        cells = [(x, y) for x in range(cx - 2, cx + 3) for y in range(17, 22)]
        spoke = [(cx, y) for y in range(17, 22)] if par == 'ns' else [(x, 19) for x in range(cx - 2, cx + 3)]
        blk = [(C(x), C(y), C(x + 1), C(y + 1)) for (x, y) in cells if (x, y) not in spoke]
        return (C(cx) + 8 - 40, C(19) + 8 - 40, disc), blk, cells
    decals, block = [], []
    for g in G:
        dec, blk, _ = gear_state(g, base_par[g])
        decals.append(dec)
        block += blk
    gw = [(4, 18)]                                       # one winder, at the entrance (review r1)
    for (x, y) in gw:
        decals.append((C(x) - 4, C(y) - 12, winder_decal()))
        block.append((C(x), C(y), C(x + 1), C(y + 1)))
    pawls = {'pa': (13, 18), 'pb': (22, 18)}
    for nm, (x, y) in pawls.items():
        decals.append((C(x), C(y) - 4, pawl_decal(False)))
        block.append((C(x), C(y), C(x + 1), C(y + 1)))
    decals.append((C(2), C(18) - 8, lever_decal(False)))          # the reset lever
    block.append((C(2), C(18), C(3), C(19)))
    alts = []
    for g in G:
        for par in ('ns', 'ew'):                             # alt per spoke direction: a_ns, a_ew, ...
            dec, blk, cells = gear_state(g, par)
            others = [b for b in block if not any(b[0] == C(x) and b[1] == C(y) for (x, y) in cells)]
            alts.append((f'{g}_{par}', dict(decals=[dec], block=others + blk), cells, 'set'))
    for nm, (x, y) in pawls.items():
        for down in (False, True):
            alts.append((f'{nm}_{"down" if down else "up"}', dict(decals=[(C(x), C(y) - 4, pawl_decal(down))]),
                         [(x, y - 1), (x, y)], 'set'))
    R['clock_gears'] = dict(
        plates=dict(pw=64, ph=32, stagger=True, mottle=True),   # Ch8 art r13: long staggered patchwork plates
        w=37, h=34, seed=821, kind='plate', wall='machine', mass='pit_deep', void_mass='pit_deep', drop=(24, 'works'),
        face_in=[('rect', C(25), C(11), C(30), C(13.5))],
        pools=[(C(1) + 8, C(21) + 14)],         # the kept lamp at the pit's edge (art r5, r6)
        floor=[('rect', C(0), C(17), C(7), C(22)), ('rect', C(12), C(17), C(16), C(22)),
               ('rect', C(21), C(17), C(25), C(22)), ('rect', C(30), C(17), C(37), C(22)),
               ('rect', C(8), C(13), C(11), C(17)), ('rect', C(26), C(13), C(29), C(17)),
               # south islands under A and C, joined to the entrance and to BC by walkways along the pit
               ('rect', C(8), C(22), C(11), C(25)), ('rect', C(3), C(22), C(8), C(24)),
               ('rect', C(26), C(22), C(29), C(25)), ('rect', C(22), C(22), C(26), C(24))]
              + [('ell', C(G[g] + 0.5), C(19.5), C(2.5), C(2.5)) for g in G],
        features=[(C(26) + 8, 'arch', C(13))],
        decals=decals, block=block,
        treads=[('rect', C(3), C(22), C(11), C(25)), ('rect', C(22), C(22), C(29), C(25)),
                ('rect', C(8), C(13), C(11), C(17)), ('rect', C(26), C(13), C(29), C(17))],
        wear=[(C(4) + 8, C(18) + 12, 18), (C(1), C(19), 20), (C(36), C(19), 20)],
        alts=alts,
    )
    # ==== the pendulum shaft: three ledges joined by ramps, alcoves in the wall, the Regulator's floor ====
    alc = [(C(8), C(7), C(10), C(9)), (C(15), C(7), C(17), C(9)), (C(9), C(16), C(11), C(18)),
           (C(14), C(25), C(16), C(27)), (C(3), C(6), C(5), C(9))]
    R['clock_pendulum'] = dict(
        w=26, h=40, seed=831, kind='plate', wall='pipes', mass='pit_deep', void_mass='pit_deep', drop=(28, 'works'),
        floor=[('rect', C(3), C(9), C(23), C(13)), ('rect', C(19), C(13), C(23), C(18)),
               ('rect', C(3), C(18), C(23), C(22)), ('rect', C(3), C(22), C(7), C(27)),
               ('rect', C(3), C(27), C(23), C(31)), ('rect', C(19), C(31), C(23), C(34)),
               ('rect', C(6), C(34), C(23), C(39)), ('rect', C(0), C(36), C(6), C(38)),
               # alcoves: safe from the swing
               ('rect', C(8), C(7), C(10), C(9)), ('rect', C(15), C(7), C(17), C(9)),
               ('rect', C(9), C(16), C(11), C(18)), ('rect', C(14), C(25), C(16), C(27)),
               ('rect', C(3), C(6), C(5), C(9))],
        features=[(C(12), 'conduit'), (C(20), 'conduit'), (C(3) + 4, 'arch', C(6))],
        decals=[(C(14) - 16, C(34) - 52, spindle_decal()), (C(8), C(4) - 8, beam_decal())],
        block=[(C(14) + 2, C(34) + 12, C(14) + 30, C(34) + 28)],
        pools=[(C(4) + 8, C(7) + 14), (C(22) + 8, C(33) + 14)],
        # art r6: each ledge's groove where its bob's shadow runs (rows 11, 20, 29: ch8.py), and a grate
        post_decals=[(C(13) + 8 - 86, C(y + 1) + 3 - 38, beat_plate_decal()) for y in (11, 20, 29)]
                    + [(C(3) + 4, C(y + 1) + 1, sweep_decal(C(20) - 8)) for y in (11, 20, 29)]
                    + [(C(5), C(9) + 6, grate_decal(32, 16)), (C(19), C(28) + 4, grate_decal(32, 16))],
        inlays=[('glow', C(14), C(36), 40, 20)] + [('glow', (a[0] + a[2]) // 2, (a[1] + a[3]) // 2 + 4, 18, 10)
                                                   for a in alc],
        treads=[('rect', C(19), C(13), C(23), C(18)), ('rect', C(3), C(22), C(7), C(27)),
                ('rect', C(19), C(31), C(23), C(34))] + [('rect',) + a for a in alc],
        wear=[(C(4), C(8), 14), (C(22), C(34), 16)],
    )
    # ==== the Hall of Keepers: two rows of statues, THE FIRST at the west, the empty plinth at the east,
    # the great door (shut until the plinth) at the east end ====
    statues = []
    sblock = []
    top_row = [(x, 12) for x in range(8, 33, 4)]
    bot_row = [(x, 19) for x in range(8, 33, 4)]
    top_k = ['edda', 'gale', 'tobiah', 'varrin', 'liss', 'veil', 'mire']
    # the plaques (ch8.evt): Maren Holt, a keeper Mira reads past looking for Ilse (who isn't here), Pip Avery,
    # the Sisters Coll, Hob, Bran Eske, the empty plinth
    bot_k = ['maren', 'k2', 'pip', 'sisters', 'hob', 'bran', None]
    for (x, y), kind in zip(top_row + bot_row, top_k + bot_k):
        empty = kind is None
        tall = y == 12 and not empty            # review r4: the back row stands tall against the wall (the Hall's
        cv = statue_decal(kind or 'k1', big=tall, empty=empty)     # top third was void; silhouettes read at size)
        statues.append((C(x) - (12 if tall else 6), C(y) + 16 - cv.h, cv))
        sblock.append((C(x) - 2, C(y) - 8, C(x) + 18, C(y) + 14))
    big = statue_decal('orla', big=True)
    statues.append((C(4) - 12, C(16) + 4 - big.h, big))
    sblock.append((C(4) - 6, C(16) - 24, C(4) + 22, C(16) + 2))
    door_shut = [(C(37), C(14), shutter_decal(16, 32, open_=False))]
    door_open = [(C(37), C(14), shutter_decal(16, 32, open_=True))]
    R['clock_keepers'] = dict(
        # art r30: mottle off (no tiles left for the light pools below; 1010/1024 before)
        plates=dict(pw=64, ph=32, stagger=True, mottle=False),   # Ch8 art r27 (big repeated square plates, 3/3): the patchwork
        # art r30 room nits: the pit's row of gear/frame shapes under the floor read as the letters "OHTI" (1/3):
        # staggered like the wells'
        w=40, h=26, seed=841, kind='plate', wall='niche', mass='pit_deep', void_mass='pit_deep', pit_lift=True,
        # art r30 (Hall 7.8, "no floor light", 2/3): the wall lamps' light on the floor, three pools along the
        # runner's south edge (each pool costs ~25 tiles)
        # (Ch8 art r40: between the front-row statues, clear of their cells)
        pools=[(C(x) + 8, C(17) + 6) for x in (10, 18, 26)], pool_r=(22.0, 16.0),
        pool_avoid=[(sx, sy, sx + cv.w, sy + cv.h) for (sx, sy, cv) in statues],
        pit_stagger=True,
        floor=[('rect', C(1), C(10), C(38), C(23)), ('rect', C(0), C(14), C(1), C(16)),
               ('rect', C(38), C(14), C(40), C(16))],
        features=[(C(2), 'conduit'), (C(37) + 8, 'conduit')],      # review r2: a hall wall, not the pipe grille
        decals=statues + door_shut,
        # art r6 P2: the relics in a row read as clutter; each sits on its own iron offering slab
        post_decals=[(C(x) + 29, C(y) + 11, relic_slab()) for x in RELICS_TOP for y in (12, 19)]
                    + [(C(x) + 32, C(12), relic_decal(n)) for x, n in RELICS_TOP.items()]
                    + [(C(x) + 32, C(19), relic_decal(n)) for x, n in RELICS_BOT.items()],
        block=sblock + [(C(37), C(14), C(38), C(16))]
              + [(C(x) + 34, C(y) + 4, C(x) + 46, C(y) + 14) for x in RELICS_TOP for y in (12, 19)],
        inlays=[('glow', C(4), C(15), 44, 26)] + [('glow', C(x) + 8, C(y) + 14, 22, 10) for (x, y) in top_row + bot_row],
        runner=(C(1), C(14) + 2, C(37), C(16) - 2),
        # art r9: the cast rectangles read as tile-shaped maroon backing (3/3); a contact shadow at each
        # plinth's foot, falling right (light from the upper left)
        contact=[(C(x) - 12 + 40 + 1, C(y) + 14, 9, 3) for (x, y) in top_row]
                + [(C(x) - 6 + 28 + 1, C(y) + 14, 7, 3) for (x, y) in bot_row],
        alts=[('open', dict(decals=door_open, block=sblock), [(37, 14), (37, 15)], 'set'),
              ('clear', dict(decals=[(C(32) - 6, C(19) + 16 - 58, statue_decal(empty=True, lamp=True))]),
               [(32, 17), (32, 18), (32, 19), (33, 17), (33, 18), (33, 19)], 'set')],
    )
    # ==== the light wells: a round chamber round the dial, four corridors to the four wells ====
    wells = {'n': (15, 10), 'e': (26, 19), 's': (20, 28), 'w': (4, 19)}   # S sits in an alcove off the entry corridor
    wkind = {'n': 'flood', 'e': 'rings', 's': 'grate', 'w': None}
    wdec = [(C(x) - 16, C(y) - 16, well_decal(lit=(k != 'w'), kind=wkind[k])) for k, (x, y) in wells.items()]
    wblk = [(C(x) - 6, C(y) - 6, C(x) + 22, C(y) + 20) for (x, y) in wells.values()]
    R['clock_wells'] = dict(
        # art r27 tried the long staggered patchwork here too: lost the A/B 0/3 (the round room reads better in 32 px plates)
        w=32, h=34, seed=851, kind='plate', wall='shaft', mass='pit_deep', void_mass='pit_deep', pit_lift=True, pit_stagger=True, drop=(16, 'machine'),   # art r11: machinery in the void (was flat ink)
        floor=[('ell', C(16), C(20), C(6.5), C(6.5)),
               ('rect', C(14), C(9), C(18), C(14)), ('rect', C(14), C(26), C(18), C(31)),
               ('rect', C(3), C(18), C(10), C(22)), ('rect', C(22), C(18), C(29), C(22)),
               ('rect', C(14), C(31), C(18), C(34)), ('rect', C(18), C(26), C(23), C(31))],
        features=[(C(14) + 4, 'conduit', C(9)), (C(13), 'gearwall', C(14))],
        decals=wdec + [(C(16) - 40, C(20) - 40, dial_decal(40))],
        # play r2: each well its keeper's place (wells are Osk N, Pell E, Tamsin S, Mira W: ch8.evt w8_dial)
        post_decals=[(C(16) - 8, C(26) + 4, grate_decal(16, 72, vertical=True)),     # art r6: the south corridor
                     (C(14), C(12) + 2, puddle_decal(32, 14, 1)), (C(17) - 4, C(11), puddle_decal(18, 12, 2)),
                     (C(17), C(9), well_prop('rope_lamp')),
                     (C(25) + 8, C(21) + 1, well_prop('plaque')),
                     (C(22), C(27) - 12, well_prop('notice')),
                     (C(6), C(18) - 12, well_prop('hook'))],
        block=wblk + [(C(15), C(19), C(17), C(21)), (C(17) + 2, C(9) + 4, C(18) - 2, C(10) - 2),
                      (C(22) + 4, C(27) + 2, C(23) - 4, C(27) + 14), (C(6) + 4, C(18) + 2, C(7) - 4, C(18) + 14)],
        cast=[(C(3) - 3, C(18) - 3, C(4), C(4), 0.5)],      # Mira's corridor: no light comes out of her well
        inlays=[('glow', C(x) + 8, C(y) + 8, 30, 22) for k, (x, y) in wells.items() if k != 'w'],
        pools=[(C(11) + 8, C(23) + 14)],        # the kept lamp's pool (art r5, r6)
        treads=[('rect', C(14), C(9), C(18), C(14)), ('rect', C(14), C(26), C(18), C(31)),
                ('rect', C(3), C(18), C(10), C(22)), ('rect', C(22), C(18), C(29), C(22))],
        alts=[('lift', dict(decals=[(C(16) - 40, C(20) - 40, dial_decal(40, lift_open=True))],
                            block=wblk), [(x, y) for x in range(14, 18) for y in range(18, 22)], 'set')],
    )
    # ==== the crown: the last shrine, the lift, the door to the heart ====
    R['clock_crown'] = dict(
        w=22, h=22, seed=861, kind='plate', wall='works', mass='pit', void_mass='pit',
        # art r30 room nits (Crown "a large dim empty floor", 1/3): the long staggered patchwork plates (won in the Hall)
        plates=dict(pw=64, ph=32, stagger=True, mottle=True),
        floor=[('ell', C(11), C(15), C(8), C(5.5)), ('rect', C(10), C(8), C(12), C(11))],
        features=[(C(10), 'arch', C(9)), (C(4), 'gearwall'), (C(15), 'gearwall'), (C(8), 'conduit'),
                  (C(13) + 4, 'conduit')],
        # art r15 (Crown "an empty oval", 3/3): four cold lamp stands round the medallion, the heart's four lamps
        # waiting at the top of the stair (CROWN_STANDS, blocked)
        decals=[(C(5), C(15) - 8, lift_decal())]
               + [(C(cx) + 8 - 10, C(cy) + 12 - 47, lampstand_decal()) for (cx, cy) in CROWN_STANDS],
        post_decals=[(C(11) + 8 - 27, C(15) - 22, medallion_decal(26))],
        block=[(C(5), C(15), C(7), C(17))] + [(C(x), C(y), C(x + 1), C(y + 1)) for (x, y) in CROWN_STANDS],
        inlays=[('glow', C(11), C(15), 60, 30)], pools=[(C(15) + 8, C(13) + 14), (C(11) + 8, C(15) + 6)],
        radial=[(C(11) + 8, C(15) + 5, C(7), C(5.5) - 10, 12)],
        wear=[(C(11), C(10), 14), (C(15), C(14), 16)],
    )
    # ==== the heart: the clock face, the keeper's chair, four lamp stands ====
    # art r15 (the hands swapped style mid-scene): the dial is painted without hands; both are sprites in the
    # heart from the first frame to the last (clockfx.asm HandFrame)
    face = face_decal(128, hands=False)
    stands = STAND_CELLS                                          # twelve, three, six, nine

    def stand_pool(fx, fy, face=face):
        # art r9 (the finale lamps never lit): a lit stand's warm pool on the dial, the face's own pixels two
        # or three steps up the cloth palette's warm greys (one, dithered, at the edge); same palette, so no mixed tiles
        pw, ph = 34, 12                  # art r13: smaller (was 48x20), so the alt cells leave room for the hands' sweep
        x0, y0 = fx - pw // 2, fy - ph // 2 + 2
        a = np.zeros((ph, pw), int)
        bay = _bay(ph, pw)
        for yy in range(ph):
            for xx in range(pw):
                e = math.hypot((xx - pw / 2 + 0.5) / (pw / 2), (yy - ph / 2 + 0.5) / (ph / 2))
                if e > 1:
                    continue
                v = face.px[y0 + yy - (C(18.5) - 128)][x0 + xx - (C(16.5) - 128)]
                if v in FACE:
                    k = FACE.index(v)
                    up = 3 if e < 0.35 else (2 if e < 0.65 else (1 if bay[yy, xx] < (1 - e) * 2.6 else 0))
                    if up:
                        a[yy, xx] = FACE[min(k + up, 7)]
                    if e < 0.32 and bay[yy, xx] < (0.32 - e) * 2.4:
                        a[yy, xx] = GOLD[0]                 # the flame's warmth right under the lamp
        return (x0, y0, _np_canvas(a))
    lit_dec, lit_cells = [], []
    for (fx, fy) in STAND_FEET:          # the map keeps 64 spare cells for alternate states: the lamp head's and
        lit_dec.append([stand_pool(fx, fy), (fx - 10, fy - 47, lampstand_decal(lit=True))])   # the pool's only
        lit_cells.append(sorted({(x // 16, y // 16) for x in range(fx - 7, fx + 9) for y in range(fy - 46, fy - 33)}
                                | {(x // 16, y // 16) for x in range(fx - 17, fx + 17) for y in range(fy - 4, fy + 8)}))
    R['clock_heart'] = dict(
        w=32, h=34, seed=871, kind='plate', wall='works', mass='pit', void_mass='pit', pure_tiles=True,
        floor=[('ell', C(16.5), C(18.5), C(9), C(9)), ('rect', C(15), C(27), C(18), C(34))],
        features=[(C(9), 'gearwall'), (C(21), 'gearwall'), (C(15), 'conduit'), (C(17) + 4, 'conduit')],
        decals=[(C(16.5) - 128, C(18.5) - 128, face), (C(16) + 5, C(18) - 12, chair_decal())]
               # art r7: the six o'clock stand a little right of its cell, so it no longer hides the VI. Art r8:
               # the stands moved in to the quarters of the inner field (twelve just under the XII, three and
               # nine 92 px out from the hub) so the camera sees them; foot px per stand
               + [(fx - 10, fy - 47, lampstand_decal()) for (fx, fy) in STAND_FEET],
        block=[(C(16) + 6, C(18), C(17) + 10, C(19) + 8)] + [(C(x), C(y), C(x + 1), C(y + 1)) for (x, y) in stands],
        treads=[('rect', C(15), C(27), C(18), C(34))],
        # the finale (ending.evt e8_after): three lamps lit, then Orla's at twelve
        # art r11: one alt per lamp (III, VI, IX in the order the party reach them), then Orla's XII, then the turn
        alts=[('lit_iii', dict(decals=lit_dec[1]), lit_cells[1], 'set'),
              ('lit_vi', dict(decals=lit_dec[2]), lit_cells[2], 'set'),
              ('lit_ix', dict(decals=lit_dec[3]), lit_cells[3], 'set'),
              ('lit4', dict(decals=lit_dec[0]), lit_cells[0], 'set')],      # Orla's at twelve
        # art r14 'nomin'/'turned' alts are gone (r15): the hands are sprites, they move in beats on their own
    )
    return R


TF.FLOORS['plate'] = plate_tex
TF.MASSES['pit'] = pit_tex
TF.MASSES['pit_deep'] = pit_tex
TT.WALLS['machine'] = machine_strip
TT.WALLS['pipes'] = pipes_strip
TT.WALLS['works'] = works_strip
TT.WALLS['niche'] = niche_strip
TT.WALLS['shaft'] = shaft_strip


ALTS = {}


def paint_alts(name, spec):
    """Alternate states ('set' mode): the room repainted with each state's decals
    (replacing the base decal at the same spot) and, when given, its own block
    list; every listed cell is emitted for every state."""
    out = []
    for (alt, changes, cells, mode) in spec.get('alts', ()):
        sp = {k: v for k, v in spec.items() if k != 'alts'}
        if 'decals' in changes:
            new = changes['decals']
            keep = [d for d in spec.get('decals', ()) if (d[0], d[1]) not in {(e[0], e[1]) for e in new}]
            sp['decals'] = keep + list(new)
        if 'block' in changes:
            sp['block'] = list(changes['block'])
        r = TF.paint_room(sp)
        for (cx, cy) in cells:
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            cv = Canvas(16, 16)
            cv.px = r['col'][sl].tolist()
            blocked = 1.0 - r['walk'][sl].mean()
            out.append((f'{name}_{alt}_{cx}_{cy}', cv, TF.SOLID if blocked > 0.3 else 0))
            ALTS.setdefault(name, {}).setdefault(alt, []).append((cx, cy))
    return out


ROOM_SETS = {
    'clock_esc': ('clock_escapement',),
    'clock_gear': ('clock_gears',),
    'clock_pend': ('clock_pendulum',),
    'clock_hall': ('clock_keepers',),
    'clock_well': ('clock_wells',),
    'clock_top': ('clock_crown',),
    'clock_face': ('clock_heart',),
}
DRESSING = {'clock_esc': 'brass', 'clock_gear': 'brass', 'clock_pend': 'conduit_q', 'clock_hall': 'conduit_h',
            'clock_well': 'conduit', 'clock_top': 'ember_low', 'clock_face': 'ember'}
PROPS = {k: set() for k in ROOM_SETS}


def _floor_top(spec):
    """The first cell row with floor in it (ch8.py hides alternates above it)."""
    ys = []
    for sh in spec['floor']:
        if sh[0] == 'rect':
            ys.append(sh[2])
        elif sh[0] == 'ell':
            ys.append(sh[2] - sh[4])
    return int(min(ys) // 16)


def _install(name):
    """Swap the fort kit's globals for this dressing; returns a restore function."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells)
    saved2 = (TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'])
    TF.wall_strip = TT._wall_strip_z(saved2[0])
    TF.paint_room = _paint_room_clock(TT._paint_room_z(saved2[1]))
    TF.PALS = DRESS[DRESSING[name]]
    TF.DARK, TF.LIGHT = TF._shift_maps()

    def restore():
        TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells = saved
        TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'] = saved2
    return saved, restore


def build_clock(name, outdir=None):
    """Build one Deep Clock tileset with the fort kit under this file's rooms and dressing."""
    saved, restore = _install(name)
    specs = rooms()
    base_cells = saved[6]

    def room_cells(rn, spec):
        sp = {k: v for k, v in spec.items() if k != 'alts'}
        rows, cells = base_cells(rn, sp)
        for nm, cv, attr in paint_alts(rn, spec):
            cells[nm] = (cv, attr)
        return rows, cells
    TF.rooms = lambda: specs
    TF.ROOM_SETS = ROOM_SETS
    TF.ROOMS_JSON = ROOMS_JSON
    TF.room_cells = room_cells
    TF.PROP_SETS[name] = PROPS.get(name, set())
    saved_cycle = TF.Tileset.cycle
    try:
        def cyc(self, pal, first, count, period):         # the fort's one cycle -> the Clock's four
            if (pal, first) == (5, 6) and not getattr(self, '_clock_cyc', False):
                self._clock_cyc = True
                for c in CYCLES:
                    saved_cycle(self, *c)
            elif (pal, first) != (5, 6):
                saved_cycle(self, pal, first, count, period)
        TF.Tileset.cycle = cyc
        ts = TF.build_fort(name, outdir)
        ts.void = [OUT, M_INK]
        if outdir:
            import json
            path = os.path.join(outdir, ROOMS_JSON)
            data = json.load(open(path))
            for rn in ROOM_SETS[name]:
                data[rn + ':alts'] = ALTS.get(rn, {})
                data[rn + ':top'] = _floor_top(specs[rn])
            json.dump(data, open(path, 'w'), indent=0)
        return ts
    finally:
        TF.Tileset.cycle = saved_cycle
        restore()


def preview(names=None, out=None, sheet=None):
    """Paint rooms to build/room_<name>.png for a look without the full build
    (the cycled colours shown at phase 0)."""
    from PIL import Image
    out = out or os.path.join(os.path.dirname(__file__), '..', '..', 'build')
    for set_name, rns in ROOM_SETS.items():
        for rn in rns:
            if names and rn not in names:
                continue
            saved, restore = _install(set_name)
            try:
                specs = rooms()
                r = TF.paint_room({k: v for k, v in specs[rn].items() if k != 'alts'})
            finally:
                restore()
            col = r['col']
            pal = DRESS[DRESSING[set_name]]
            lut = np.zeros((128, 3), np.uint8)
            for v in range(16, 112):
                if v % 16:
                    lut[v] = pal[v // 16 - 1][v % 16]
            img = Image.fromarray(lut[np.clip(col, 0, 127)])
            img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(os.path.join(out, f'room_{rn}.png'))
            print('wrote', rn)


if __name__ == '__main__':
    preview(sys.argv[1:] or None)
