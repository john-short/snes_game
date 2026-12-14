"""The Deep Clock (Chapter 8): the Clockwrights' machine under the seabed.

Painted whole room by room with the fort kit (ts_fort, through ts_tower's
wrappers), like the five towers. Three dressings that dim as the party goes
down (docs/CH8_ENDING.md 4): **brass** (the escapement and the gear pit: warm
brass plate, verdigris), **conduit** (the pendulum shaft, the Hall of Keepers,
the wells: darker bronze, blue-green light in the pipes), **ember** (the
crown and the heart: low gold, the clock face).

Everything painted on a floor (shutters, gear discs, winders, statues, wells,
the dial, the face) is drawn in the ground palette (1) so tiles never mix
palettes; the ground palette carries brass plate tones (COB slots), stone
greys for the statues (FLAG slots) and the conduit glow (PUD slots).

What this file adds to the kit:
  - floor `plate` (riveted brass plate, staggered seams), mass `pit` (the dark
    under the machine, with a faint glint), wall kind `machine` (brass panels
    in iron frames, rivets, a verdigris/glow line at the foot).
  - wall features `gearwall` (a gear in relief) and `conduit` (a glowing pipe).
  - decals: shutters (the escapement's doors), gear discs with one spoke
    bridge (N-S or E-W), winders, pawls, statues on plinths, light wells, the
    dial and the lift, the keeper's chair, the clock face.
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
import artkit as K  # noqa: E402
import ts_fort as TF  # noqa: E402
import ts_tower as TT  # noqa: E402

ROOMS_JSON = 'clock_rooms.json'
C = TF.C
P = TF.P
H = TT.H

# ---- the three dressings (the fort kit's six palette roles) ----
DRESS = {
    'brass': [
        # 1 ground: outline, seam, brass plate (5: dark to bright), stone greys (3), conduit glow (2),
        # shadow, verdigris, glint
        H('#0c0804', '#2c1e0e', '#4a3418', '#6a4c22', '#8c6a30', '#b08a42', '#d4b060', '#4a4642',
          '#6a6660', '#8e8a82', '#1e5a5a', '#4ab0a0', '#1e1408', '#3e7a5a', '#f8e8b0'),
        # 2 wall: iron frames (6 dark to light), brass panels (5), seam, verdigris (2)
        H('#06050a', '#14121a', '#24202a', '#36303a', '#4a424a', '#625860', '#7e7478', '#4a3418',
          '#6a4c22', '#8c6a30', '#b08a42', '#d0aa58', '#2a1e10', '#3e6a52', '#5e9a72'),
        TF.PALS[2],
        TF.PALS[3],
        TF.PALS[4],
        TF.PALS[5],
    ],
    'conduit': [
        H('#06080a', '#1a1a16', '#2e2a20', '#463c28', '#605030', '#806a3c', '#a08850', '#3e4448',
          '#5a6268', '#7e868a', '#14505a', '#48c0c0', '#0e100e', '#2e6a5a', '#c8f0e8'),
        H('#040608', '#0e1016', '#1a1c24', '#282a34', '#383a46', '#4c4e5a', '#646672', '#2e2a20',
          '#463c28', '#605030', '#806a3c', '#a08850', '#1c1a14', '#1e7a80', '#58d0d0'),
        TF.PALS[2],
        TF.PALS[3],
        TF.PALS[4],
        TF.PALS[5],
    ],
    'ember': [
        H('#0a0604', '#2a1608', '#46280c', '#6a3e12', '#90581c', '#b8782a', '#e0a844', '#3e3430',
          '#5a4c44', '#7a6a5c', '#5a3a10', '#f0c050', '#140a04', '#6a4a1a', '#fff0b0'),
        H('#060404', '#140e0c', '#221814', '#32241c', '#463226', '#5c4430', '#765a3e', '#46280c',
          '#6a3e12', '#90581c', '#b8782a', '#d89a3a', '#24140a', '#a0701c', '#f0c050'),
        TF.PALS[2],
        TF.PALS[3],
        TF.PALS[4],
        TF.PALS[5],
    ],
}

# ground palette roles (index into palette 1)
OUT, SEAM = P(1, 1), P(1, 2)
BR = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]      # brass plate, dark -> bright
ST = [P(1, 8), P(1, 9), P(1, 10)]                        # stone greys
GLOW = [P(1, 11), P(1, 12)]                              # conduit light
SH, VERD, GLINT = P(1, 13), P(1, 14), P(1, 15)
# wall palette roles
W_OUT = P(2, 1)
IRONW = [P(2, 2), P(2, 3), P(2, 4), P(2, 5), P(2, 6), P(2, 7)]
PANEL = [P(2, 8), P(2, 9), P(2, 10), P(2, 11), P(2, 12)]
WSEAM = P(2, 13)
WGLOW = [P(2, 14), P(2, 15)]


def _np_canvas(arr):
    cv = Canvas(arr.shape[1], arr.shape[0])
    cv.px = arr.astype(int).tolist()
    return cv


# ---------------------------------------------------------------------------
# floor, mass, wall
def plate_tex(seed):
    """Cast brass tread plate: raised lozenges in staggered diagonal rows (period 8,
    so it never shows the 16-px grid), lit on their upper left, over a softly
    mottled ground; a little wear."""
    r = random.Random(seed)
    n = K.tex(16, 16, [BR[1], BR[1], BR[2], BR[2], BR[2], BR[3]], scale=6, seed=seed, contrast=0.5)
    c = Canvas(16, 16)
    c.px = [row[:] for row in n.px]
    for y in range(16):
        for x in range(16):
            lx, ly = x % 8, y % 8
            if (y // 8) % 2:
                lx = (x + 4) % 8
            # a lozenge leaning NE: two pixels long, on a diagonal
            if (lx, ly) in ((2, 4), (3, 3), (4, 2)):
                c.set(x, y, BR[4] if (lx, ly) == (2, 4) else BR[3])
            elif (lx, ly) in ((3, 4), (4, 3), (5, 2)):
                c.set(x, y, BR[0])
    for _ in range(3):
        c.set(r.randrange(16), r.randrange(16), SEAM)
    return c


def pit_tex():
    """The dark under the machine: near-black iron with the odd far glint."""
    n = K.tex(16, 16, [W_OUT, W_OUT, W_OUT, IRONW[0], IRONW[0], IRONW[1]], scale=4, seed=11, contrast=0.5)
    n.set(5, 9, WGLOW[0])
    return n


def machine_strip(w, seed, fh):
    """A wall of the Clock: brass panels in iron frames, rivets along the frames,
    a pipe every so often, a glow line at the foot (verdigris in the brass rooms,
    conduit light in the deep ones)."""
    P_ = 64
    r = random.Random(seed + 9)
    c = TT._wrap(P_, fh)
    for x in range(P_):
        c.set(x, 0, IRONW[5]); c.set(x, 1, IRONW[4]); c.set(x, 2, IRONW[2]); c.set(x, 3, W_OUT)
    x = 0
    while x < P_:
        pw = r.choice((14, 16, 18, 20))
        if P_ - x - pw < 12:
            pw = P_ - x
        for yy in range(4, fh - 3):
            for xx in range(x, x + pw):
                lx = xx - x
                if lx in (0, 1) or yy in (4, 5, fh - 5, fh - 4):
                    col = IRONW[3] if lx == 1 or yy == 5 else IRONW[1]
                else:
                    t = 2 + (1 if lx == 2 or yy == 6 else 0) - (1 if lx == pw - 1 or yy == fh - 6 else 0)
                    col = PANEL[max(0, min(4, t))]
                c.set(xx, yy, col)
        for yy in range(8, fh - 6, 6):                       # rivets down the frame
            c.set(x + 1, yy, PANEL[4])
        if r.random() < 0.4 and pw >= 16:                     # a gauge or a grille on some panels
            gx, gy = x + pw // 2, 4 + (fh - 8) // 2
            for a in range(0, 360, 30):
                c.set(int(gx + 3 * math.cos(math.radians(a))), int(gy + 3 * math.sin(math.radians(a))), IRONW[4])
            c.set(gx, gy, IRONW[0]); c.set(gx + 1, gy - 1, IRONW[0])
        x += pw
    for k in range(2):                                          # pipes
        px = r.randrange(P_)
        for yy in range(4, fh - 2):
            c.set(px, yy, IRONW[2]); c.set(px + 1, yy, IRONW[4]); c.set(px + 2, yy, IRONW[1])
    for x in range(P_):
        c.set(x, fh - 3, WGLOW[1] if (x // 3) % 2 else WGLOW[0])
        c.set(x, fh - 2, IRONW[0])
        c.set(x, fh - 1, W_OUT)
    out = Canvas(w, fh)
    for y in range(fh):
        for x in range(w):
            v = c.px[y][x % P_]
            out.px[y][x] = v if v else PANEL[1]
    return out


# ---------------------------------------------------------------------------
# wall features (32 px tall)
def gearwall_face(seed):
    """A great gear in relief in the wall: rim, teeth, spokes, a dark hub."""
    c = Canvas(32, 32)
    cx, cy = 16, 16
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - cx + 0.5, y - cy + 0.5)
            a = math.atan2(y - cy + 0.5, x - cx + 0.5)
            tooth = (math.cos(a * 12) > 0.3)
            if d <= 13 + (2 if tooth else 0):
                if d > 11:
                    col = PANEL[3] if (x + y) < 30 else PANEL[1]
                elif d > 9.5:
                    col = IRONW[1]
                elif d < 3.5:
                    col = IRONW[0] if d < 2 else PANEL[2]
                elif min(abs(math.sin(a * 3)), 1) < 0.22:
                    col = PANEL[2] if x < cx else PANEL[1]
                else:
                    col = IRONW[0]
                c.set(x, y, col)
    c.outline(W_OUT)
    return c


def conduit_face(seed):
    """A glass pipe of conduit light running up the wall in an iron clamp."""
    c = Canvas(12, 32)
    for y in range(32):
        c.set(2, y, IRONW[1]); c.set(9, y, IRONW[1])
        for x in range(3, 9):
            c.set(x, y, WGLOW[1] if 4 <= x <= 6 else WGLOW[0])
    for y in (6, 18, 28):
        for x in range(1, 11):
            c.set(x, y, IRONW[3]); c.set(x, y + 1, IRONW[1])
    return c


TF.FEATURES['gearwall'] = gearwall_face
TF.FEATURES['conduit'] = conduit_face


# ---------------------------------------------------------------------------
# decals (ground palette)
def shutter_decal(w, h, horizontal=False, open_=False):
    """A brass shutter across a doorway: heavy bars in a frame; open = only the
    frame's two posts (or lintels) and a slot in the floor."""
    out = np.zeros((h, w), int)
    if horizontal:
        out[:3, :] = BR[1]; out[h - 3:, :] = BR[1]
        out[0, :] = OUT; out[h - 1, :] = OUT
        if open_:
            out[3:h - 3, :] = 0
            out[h // 2, :] = SH
        else:
            for x in range(0, w, 4):
                out[3:h - 3, x:x + 3] = BR[3]
                out[3:h - 3, x + 2] = BR[1]
                out[3, x:x + 3] = BR[4]
    else:
        out[:, :3] = BR[1]; out[:, w - 3:] = BR[1]
        out[:, 0] = OUT; out[:, w - 1] = OUT
        if open_:
            out[:, 3:w - 3] = 0
            out[:, w // 2] = SH
        else:
            for y in range(0, h, 4):
                out[y:y + 3, 3:w - 3] = BR[3]
                out[y + 2, 3:w - 3] = BR[1]
                out[y, 3:w - 3] = BR[4]
    return _np_canvas(out)


def partition_decal(h):
    """A fixed brass grille across the hall (16 px wide): posts, bars, a sill."""
    out = np.zeros((h, 16), int)
    out[:, 1:15] = SH
    for y in range(0, h, 6):
        out[y:y + 4, 2:14] = BR[2]
        out[y, 2:14] = BR[4]
        out[y + 3, 2:14] = BR[0]
    out[:, 0] = OUT; out[:, 15] = OUT
    out[:, 1] = BR[1]; out[:, 14] = BR[1]
    return _np_canvas(out)


def gear_disc(r_cells=2.5, spoke='ns'):
    """A great gear lying flat in the pit, seen from above: toothed rim, a dark
    grating you can't stand on, one spoke bridge through the hub (one cell wide)."""
    R = int(r_cells * 16)
    w = h = 2 * R
    ys, xs = np.mgrid[0:h, 0:w].astype(float) + 0.5
    d = np.hypot(xs - R, ys - R)
    a = np.arctan2(ys - R, xs - R)
    out = np.zeros((h, w), int)
    tooth = np.cos(a * 16) > 0.2
    rim = (d <= R - 1) & ((d > R - 7) | ((d > R - 9) & ~tooth))
    inner = d <= R - 7
    out[inner] = SH
    grate = inner & ((((xs.astype(int)) % 6) == 0) | (((ys.astype(int)) % 6) == 0))
    out[grate] = OUT
    out[rim] = np.where((xs[rim] + ys[rim]) < 2 * R, BR[3], BR[1])
    out[(d > R - 1.6) & (d <= R)] = OUT
    if spoke == 'ns':
        sm = (np.abs(xs - R) < 8) & (d <= R)
    else:
        sm = (np.abs(ys - R) < 8) & (d <= R)
    out[sm] = BR[2]
    if spoke == 'ns':
        edge = sm & ((np.abs(xs - R) > 6.5))
        lit = sm & (xs - R < -5.5) & (xs - R > -6.5)
        rivet = sm & (np.abs(xs - R) < 4.6) & (np.abs(xs - R) > 3.4) & ((ys.astype(int) % 8) == 3)
    else:
        edge = sm & ((np.abs(ys - R) > 6.5))
        lit = sm & (ys - R < -5.5) & (ys - R > -6.5)
        rivet = sm & (np.abs(ys - R) < 4.6) & (np.abs(ys - R) > 3.4) & ((xs.astype(int) % 8) == 3)
    out[edge] = OUT
    out[lit] = BR[4]
    out[rivet] = BR[0]
    hub = d <= 5
    out[hub] = BR[4]
    out[d <= 2.5] = BR[0]
    return _np_canvas(out)


def winder_decal():
    """A brass winding crank on a pedestal: the drum, the arm, the handle."""
    c = Canvas(16, 20)
    c.rect(5, 12, 6, 7, BR[1]); c.rect(4, 18, 8, 2, BR[0])
    for a in range(0, 360, 15):
        x = 8 + 4.5 * math.cos(math.radians(a)); y = 9 + 3.5 * math.sin(math.radians(a))
        c.set(int(round(x)), int(round(y)), BR[3] if a > 180 else BR[2])
    c.rect(7, 8, 3, 3, BR[4])
    for k in range(6):
        c.set(9 + k, 9 - k // 2, BR[2])
    c.rect(14, 4, 2, 4, ST[2])
    c.outline(OUT)
    return c


def pawl_decal(down=False):
    """A pawl lever beside a gear: a curved iron tooth on a post, up or dropped."""
    c = Canvas(16, 20)
    c.rect(6, 10, 4, 8, ST[0]); c.rect(4, 17, 8, 3, ST[0])
    ang = 250 if down else 300
    for r in range(1, 9):
        x = 8 + r * math.cos(math.radians(ang)); y = 11 + r * math.sin(math.radians(ang))
        c.set(int(round(x)), int(round(y)), ST[2]); c.set(int(round(x)) + 1, int(round(y)), ST[1])
    x = 8 + 9 * math.cos(math.radians(ang)); y = 11 + 9 * math.sin(math.radians(ang))
    c.rect(int(round(x)) - 1, int(round(y)) - 1, 3, 3, BR[4])
    c.outline(OUT)
    return c


def statue_decal(seed, big=False, empty=False, lamp=False):
    """A keeper in stone on a plinth (seen from the front, 3/4 view): coat, hood
    or hair, one arm holding a lamp up or a book; a little brass flame cup at
    the foot of the plinth. empty=True: the plinth only."""
    r = random.Random(seed)
    W, Hh = (32, 52) if big else (24, 40)
    c = Canvas(W, Hh)
    py = Hh - 14                                      # plinth top
    c.rect(1, py, W - 2, 11, ST[1])
    c.rect(1, py, W - 2, 2, ST[2])
    c.rect(1, py + 9, W - 2, 2, ST[0])
    c.rect(3, py + 4, W - 6, 3, ST[0])                 # the name band
    c.rect(4, py + 5, W - 8, 1, ST[1])
    if not empty:
        cx = W // 2
        top = 2 if big else 1
        hd = 4 if big else 3
        # head
        for y in range(top, top + hd * 2):
            for x in range(cx - hd, cx + hd):
                if (x - cx + 0.5) ** 2 + (y - top - hd + 0.5) ** 2 <= hd * hd:
                    c.set(x, y, ST[2] if x < cx else ST[1])
        if r.random() < 0.5:                           # hood or hair
            for x in range(cx - hd - 1, cx + hd + 1):
                c.set(x, top, ST[0]); c.set(x, top + 1, ST[0])
        # coat: a long trapezoid
        y0 = top + hd * 2
        for y in range(y0, py):
            t = (y - y0) / max(1, py - y0)
            half = int((hd + 1) + t * (hd + 2))
            for x in range(cx - half, cx + half):
                c.set(x, y, ST[2] if x < cx - half + 2 else (ST[0] if x > cx + half - 3 else ST[1]))
        # arm: a lamp held high, or a book held at the chest
        if lamp or big or r.random() < 0.5:
            for y in range(top - 1 if top else 0, y0 + 4):
                c.set(cx + hd + 1, y, ST[2]); c.set(cx + hd + 2, y, ST[1])
            c.rect(cx + hd, max(0, top - 2), 4, 4, BR[3])
            c.set(cx + hd + 1, max(0, top - 1), GLINT)
        else:
            c.rect(cx - 3, y0 + 3, 6, 4, ST[0])
            c.rect(cx - 2, y0 + 4, 4, 2, ST[2])
    # the flame cup
    fx = W // 2 - 2
    c.rect(fx, Hh - 3, 5, 3, BR[1])
    c.set(fx + 2, Hh - 4, BR[4]); c.set(fx + 1, Hh - 4, BR[3]); c.set(fx + 3, Hh - 4, BR[3])
    c.set(fx + 2, Hh - 5, GLINT)
    if lamp and empty:                                 # the clear save: a small lamp on Mira's plinth
        c.rect(W // 2 - 3, py - 8, 6, 8, BR[2]); c.rect(W // 2 - 2, py - 7, 4, 4, GLINT)
    c.outline(OUT)
    return c


def well_decal(lit=True):
    """A light well seen from above: a brass collar round a shaft of dark, a chain."""
    w = h = 32
    ys, xs = np.mgrid[0:h, 0:w].astype(float) + 0.5
    d = np.hypot(xs - 16, (ys - 16) * 1.15)
    out = np.zeros((h, w), int)
    out[d <= 15] = BR[1]
    out[d <= 13] = BR[3]
    out[(d <= 13) & (ys < 14)] = BR[4]
    out[d <= 11] = OUT
    if lit:
        out[d <= 7] = GLOW[0]
        out[d <= 3.5] = GLOW[1]
    else:
        out[d <= 9] = SH
    out[(np.abs(xs - 16) < 1.1) & (d <= 11)] = ST[2]
    out[(d > 14.4) & (d <= 15)] = OUT
    return _np_canvas(out)


def dial_decal(r=40, lift_open=False):
    """The wells' great dial in the floor: rings of Clockwright figures (tick
    marks) round the lift's square cage; the cage drops when the lift rises."""
    w = h = 2 * r
    ys, xs = np.mgrid[0:h, 0:w].astype(float) + 0.5
    d = np.hypot(xs - r, ys - r)
    a = np.arctan2(ys - r, xs - r)
    out = np.zeros((h, w), int)
    out[d <= r - 1] = BR[1]
    out[d <= r - 4] = BR[2]
    for ring, nmarks in ((r - 7, 48), (r - 14, 24)):
        band = (d <= ring) & (d > ring - 4)
        out[band] = BR[1]
        mk = band & ((np.floor((a + math.pi) / (2 * math.pi) * nmarks * 2) % 2) == 0)
        out[mk] = BR[4]
    out[(d > r - 1.5) & (d <= r)] = OUT
    sq = (np.abs(xs - r) <= 14) & (np.abs(ys - r) <= 14)
    out[sq] = SH if not lift_open else OUT
    bars = sq & ((np.abs(xs - r) > 12) | (np.abs(ys - r) > 12) | ((xs.astype(int) % 5) == 0))
    if not lift_open:
        out[bars] = BR[3]
        out[sq & (np.abs(xs - r) <= 4) & (np.abs(ys - r) <= 4)] = BR[4]
    else:
        out[sq & ((np.abs(xs - r) > 12) | (np.abs(ys - r) > 12))] = BR[0]
        out[sq & (np.abs(xs - r) <= 10) & (np.abs(ys - r) <= 10)] = GLOW[0]
    return _np_canvas(out)


def lift_decal(down=False):
    """The crown's lift cage, seen from above: a brass box of bars over a shaft."""
    out = np.zeros((32, 32), int)
    out[:, :] = BR[1]
    out[3:29, 3:29] = OUT if down else SH
    for x in range(3, 29, 5):
        out[3:29, x] = BR[3]
    out[0, :] = OUT; out[-1, :] = OUT; out[:, 0] = OUT; out[:, -1] = OUT
    out[1, 1:31] = BR[4]
    return _np_canvas(out)


def chair_decal():
    """The keeper's chair at the heart: a plain wooden chair worn pale on the arms,
    drawn in the ground palette's brass and stone so it sits on the gold face."""
    c = Canvas(20, 24)
    c.rect(4, 2, 12, 10, BR[1]); c.rect(5, 3, 10, 8, BR[2])          # back
    for x in (6, 9, 12):
        c.rect(x, 3, 1, 8, BR[0])
    c.rect(3, 11, 14, 5, BR[3]); c.rect(3, 11, 14, 1, BR[4])         # seat
    c.rect(2, 9, 2, 7, ST[2]); c.rect(16, 9, 2, 7, ST[2])           # the arms, worn pale
    for x in (3, 15):
        c.rect(x, 16, 2, 7, BR[0])
    c.outline(OUT)
    return c


def lampstand_decal(lit=False):
    """An iron lamp stand at a quarter of the face, its lamp dark or lit."""
    c = Canvas(12, 26)
    c.rect(5, 8, 2, 16, ST[0]); c.rect(2, 23, 8, 3, ST[0])
    c.rect(3, 2, 6, 7, BR[2])
    c.rect(4, 3, 4, 5, GLINT if lit else SH)
    c.rect(4, 1, 4, 1, BR[3])
    c.outline(OUT)
    return c


def face_decal(r=128):
    """The clock face the Warden fights on: gold and black, a ring of hour marks
    (bars, not numerals, so the four quadrants mirror and share tiles), the minute
    ticks, a rim of brass. Symmetric about both axes."""
    w = h = 2 * r
    ys, xs = np.mgrid[0:h, 0:w].astype(float) + 0.5
    dx, dy = np.abs(xs - r), np.abs(ys - r)
    d = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)                               # 0..pi/2 in the quadrant: mirrored
    out = np.zeros((h, w), int)
    out[d <= r - 1] = BR[1]
    out[d <= r - 5] = SH
    out[d <= r - 22] = BR[0]
    inner_ring = (d <= r - 40) & (d > r - 44)
    out[inner_ring] = BR[2]
    out[d <= r - 44] = SH
    # hour bars: at 0, 30, 60, 90 degrees in the quadrant
    for deg in (0, 30, 60, 90):
        t = math.radians(deg)
        along = dx * math.cos(t) + dy * math.sin(t)
        across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
        bar = (along > r - 20) & (along < r - 7) & (across < (5 if deg % 90 == 0 else 3))
        out[bar] = BR[4]
        out[bar & (across > (3.5 if deg % 90 == 0 else 2))] = BR[2]
    ticks = (d > r - 12) & (d < r - 6) & ((np.floor(a / (math.pi / 2) * 15) % 1) == 0) & \
        ((np.floor(a / (math.pi / 2) * 30) % 2) == 0)
    out[ticks & (out == SH)] = BR[3]
    out[(d > r - 1.6) & (d <= r)] = OUT
    # the centre boss (the chair stands on it)
    out[d <= 20] = BR[2]
    out[d <= 16] = BR[3]
    out[(d <= 16) & (d > 14)] = BR[1]
    return _np_canvas(out)


def spindle_decal():
    """The Regulator at rest (field): a brass spindle with two balls hanging slack."""
    c = Canvas(40, 48)
    c.rect(18, 0, 4, 40, BR[2]); c.rect(19, 0, 1, 40, BR[4])
    c.rect(12, 38, 16, 8, BR[1]); c.rect(12, 38, 16, 2, BR[3])
    for side in (-1, 1):
        for k in range(14):
            c.set(20 + side * (2 + k // 2), 10 + k, ST[1])
        bx = 20 + side * 10
        for y in range(22, 32):
            for x in range(bx - 5, bx + 5):
                if (x - bx + 0.5) ** 2 + (y - 27 + 0.5) ** 2 <= 22:
                    c.set(x, y, BR[3] if x < bx else BR[2])
    c.outline(OUT)
    return c


# ---------------------------------------------------------------------------
def rooms():
    R = {}
    # ==== the escapement: the stair foot at the west, three gates across the hall (T1 tick, K1 tock,
    # T2 tick), an alcove north of chamber 1 behind K2 (tock), the way on to the gear pit at the east ====
    gates = {'T1': 10, 'K1': 17, 'T2': 24}
    partitions = []
    for nm, gx in gates.items():
        partitions += [(C(gx), C(13), partition_decal(C(13) - C(13) + C(3))),          # rows 13-15 above the door
                       (C(gx), C(18), partition_decal(C(6)))]                          # rows 18-23 below it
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
    R['clock_escapement'] = dict(
        w=36, h=26, seed=811, kind='plate', wall='machine', mass='pit', void_mass='pit',
        floor=[('rect', C(1), C(13), C(32), C(24)), ('rect', C(12), C(9), C(16), C(13)),
               ('rect', C(32), C(16), C(36), C(18)), ('rect', C(2), C(10), C(5), C(13))],
        features=[(C(2), 'arch', C(13)), (C(6), 'gearwall'), (C(19), 'gearwall'), (C(27), 'gearwall'),
                  (C(8), 'conduit'), (C(21), 'conduit'), (C(30), 'conduit'), (C(12) + 8, 'conduit', C(9))],
        decals=partitions + tick_dec + [(C(5), C(14) - 4, winder_decal()), (C(15), C(19) - 4, winder_decal()),
                                        (C(22), C(14) - 4, winder_decal())],
        block=blocks + tick_blk + [(C(5), C(14), C(6), C(15)), (C(15), C(19), C(16), C(20)), (C(22), C(14), C(23), C(15))],
        inlays=[('glow', C(3), C(15), 30, 14)],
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
    winders = [(4, 18)]                                  # one winder, at the entrance (review r1)
    for (x, y) in winders:
        decals.append((C(x), C(y) - 4, winder_decal()))
        block.append((C(x), C(y), C(x + 1), C(y + 1)))
    pawls = {'pa': (13, 18), 'pb': (22, 18)}
    for nm, (x, y) in pawls.items():
        decals.append((C(x), C(y) - 4, pawl_decal(False)))
        block.append((C(x), C(y), C(x + 1), C(y + 1)))
    decals.append((C(2), C(18) - 8, TT.lever_decal(5, False)))          # the reset lever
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
        w=37, h=34, seed=821, kind='plate', wall='machine', mass='pit', void_mass='pit', drop=(24, 'machine'),
        face_in=[('rect', C(25), C(11), C(30), C(13.5))],
        floor=[('rect', C(0), C(17), C(7), C(22)), ('rect', C(12), C(17), C(16), C(22)),
               ('rect', C(21), C(17), C(25), C(22)), ('rect', C(30), C(17), C(37), C(22)),
               ('rect', C(8), C(13), C(11), C(17)), ('rect', C(26), C(13), C(29), C(17)),
               # south islands under A and C, joined to the entrance and to BC by walkways along the pit
               ('rect', C(8), C(22), C(11), C(25)), ('rect', C(3), C(22), C(8), C(24)),
               ('rect', C(26), C(22), C(29), C(25)), ('rect', C(22), C(22), C(26), C(24))]
              + [('ell', C(G[g] + 0.5), C(19.5), C(2.5), C(2.5)) for g in G],
        features=[(C(26) + 8, 'arch', C(13))],
        decals=decals, block=block,
        alts=alts,
    )
    # ==== the pendulum shaft: three ledges joined by ramps, alcoves in the wall, the Regulator's floor ====
    R['clock_pendulum'] = dict(
        w=26, h=40, seed=831, kind='plate', wall='machine', mass='pit', void_mass='pit', drop=(20, 'machine'),
        floor=[('rect', C(3), C(9), C(23), C(13)), ('rect', C(19), C(13), C(23), C(18)),
               ('rect', C(3), C(18), C(23), C(22)), ('rect', C(3), C(22), C(7), C(27)),
               ('rect', C(3), C(27), C(23), C(31)), ('rect', C(19), C(31), C(23), C(34)),
               ('rect', C(6), C(34), C(23), C(39)), ('rect', C(0), C(36), C(6), C(38)),
               # alcoves: safe from the swing
               ('rect', C(8), C(7), C(10), C(9)), ('rect', C(15), C(7), C(17), C(9)),
               ('rect', C(9), C(16), C(11), C(18)), ('rect', C(14), C(25), C(16), C(27)),
               ('rect', C(3), C(6), C(5), C(9))],
        features=[(C(12), 'conduit'), (C(20), 'conduit'), (C(3) + 4, 'arch', C(6))],
        decals=[(C(14) - 4, C(34) - 20, spindle_decal())],
        block=[(C(14) - 4 + 12, C(34) + 12, C(14) - 4 + 28, C(34) + 28)],
        inlays=[('glow', C(14), C(36), 40, 20)],
    )
    # ==== the Hall of Keepers: two rows of statues, THE FIRST at the west, the empty plinth at the east,
    # the great door (shut until the plinth) at the east end ====
    statues = []
    sblock = []
    top_row = [(x, 12) for x in range(8, 33, 4)]
    bot_row = [(x, 19) for x in range(8, 33, 4)]
    for i, (x, y) in enumerate(top_row + bot_row):
        empty = (x, y) == (32, 19)
        cv = statue_decal(900 + i, empty=empty)
        statues.append((C(x) - 4, C(y) + 16 - cv.h, cv))
        sblock.append((C(x) - 2, C(y) - 8, C(x) + 18, C(y) + 14))
    big = statue_decal(899, big=True, lamp=True)
    statues.append((C(4) - 8, C(16) + 4 - big.h, big))
    sblock.append((C(4) - 6, C(16) - 24, C(4) + 22, C(16) + 2))
    door_shut = [(C(37), C(14), shutter_decal(16, 32, open_=False))]
    door_open = [(C(37), C(14), shutter_decal(16, 32, open_=True))]
    R['clock_keepers'] = dict(
        w=40, h=26, seed=841, kind='plate', wall='machine', mass='pit', void_mass='pit',
        floor=[('rect', C(1), C(10), C(38), C(23)), ('rect', C(0), C(14), C(1), C(16)),
               ('rect', C(38), C(14), C(40), C(16))],
        features=[(C(x) - 4, 'conduit') for x in range(6, 36, 4)],
        decals=statues + door_shut,
        block=sblock + [(C(37), C(14), C(38), C(16))],
        inlays=[('glow', C(4), C(15), 40, 24)] + [('glow', C(x) + 8, C(y) + 12, 20, 10) for (x, y) in top_row + bot_row],
        alts=[('open', dict(decals=door_open, block=sblock), [(37, 14), (37, 15)], 'set'),
              ('clear', dict(decals=[(C(32) - 4, C(19) + 16 - 40, statue_decal(913, empty=True, lamp=True))]),
               [(32, 17), (32, 18), (32, 19), (33, 17), (33, 18), (33, 19)], 'set')],
    )
    # ==== the light wells: a round chamber round the dial, four corridors to the four wells ====
    wells = {'n': (15, 10), 'e': (26, 19), 's': (20, 28), 'w': (4, 19)}   # S sits in an alcove off the entry corridor
    wdec = [(C(x) - 8, C(y) - 8, well_decal(lit=(k != 'w'))) for k, (x, y) in wells.items()]
    wblk = [(C(x) - 6, C(y) - 6, C(x) + 22, C(y) + 20) for (x, y) in wells.values()]
    R['clock_wells'] = dict(
        w=32, h=34, seed=851, kind='plate', wall='machine', mass='pit', void_mass='pit', drop=(16, 'machine'),
        floor=[('ell', C(16), C(20), C(6.5), C(6.5)),
               ('rect', C(14), C(9), C(18), C(14)), ('rect', C(14), C(26), C(18), C(31)),
               ('rect', C(3), C(18), C(10), C(22)), ('rect', C(22), C(18), C(29), C(22)),
               ('rect', C(14), C(31), C(18), C(34)), ('rect', C(18), C(26), C(23), C(31))],
        features=[(C(14) + 4, 'conduit', C(9)), (C(13), 'gearwall', C(14))],
        decals=wdec + [(C(16) - 40, C(20) - 40, dial_decal(40))],
        block=wblk + [(C(15), C(19), C(17), C(21))],
        alts=[('lift', dict(decals=[(C(16) - 40, C(20) - 40, dial_decal(40, lift_open=True))],
                            block=wblk), [(x, y) for x in range(14, 18) for y in range(18, 22)], 'set')],
    )
    # ==== the crown: the last shrine, the lift, the door to the heart ====
    R['clock_crown'] = dict(
        w=22, h=22, seed=861, kind='plate', wall='machine', mass='pit', void_mass='pit',
        floor=[('ell', C(11), C(15), C(8), C(5.5)), ('rect', C(10), C(8), C(12), C(11))],
        features=[(C(10), 'arch', C(9)), (C(4), 'gearwall'), (C(15), 'gearwall'), (C(8), 'conduit'),
                  (C(13) + 4, 'conduit')],
        decals=[(C(5), C(15) - 8, lift_decal())],
        block=[(C(5), C(15), C(7), C(17))],
        inlays=[('glow', C(11), C(15), 60, 30)],
    )
    # ==== the heart: the clock face, the keeper's chair, four lamp stands ====
    face = face_decal(128)
    stands = [(16, 9), (24, 18), (16, 26), (8, 18)]
    R['clock_heart'] = dict(
        w=32, h=34, seed=871, kind='plate', wall='machine', mass='pit', void_mass='pit',
        floor=[('ell', C(16.5), C(18.5), C(9), C(9)), ('rect', C(15), C(27), C(18), C(34))],
        features=[(C(9), 'gearwall'), (C(21), 'gearwall'), (C(15), 'conduit'), (C(17) + 4, 'conduit')],
        decals=[(C(16.5) - 128, C(18.5) - 128, face), (C(16) + 6, C(18) - 8, chair_decal())]
               + [(C(x) + 2, C(y) - 10, lampstand_decal()) for (x, y) in stands],
        block=[(C(16) + 6, C(18), C(17) + 10, C(19) + 8)] + [(C(x), C(y), C(x + 1), C(y + 1)) for (x, y) in stands],
    )
    return R


TF.FLOORS['plate'] = plate_tex
TF.MASSES['pit'] = pit_tex
TT.WALLS['machine'] = machine_strip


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
DRESSING = {'clock_esc': 'brass', 'clock_gear': 'brass', 'clock_pend': 'conduit', 'clock_hall': 'conduit',
            'clock_well': 'conduit', 'clock_top': 'ember', 'clock_face': 'ember'}
PROPS = {k: set() for k in ROOM_SETS}


def build_clock(name, outdir=None):
    """Build one Deep Clock tileset with the fort kit under this file's rooms and dressing."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells)
    saved2 = (TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'])
    TF.wall_strip = TT._wall_strip_z(saved2[0])
    TF.paint_room = TT._paint_room_z(saved2[1])
    TF.PALS = DRESS[DRESSING[name]]
    TF.DARK, TF.LIGHT = TF._shift_maps()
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
    try:
        ts = TF.build_fort(name, outdir)
        if outdir:
            import json
            path = os.path.join(outdir, ROOMS_JSON)
            data = json.load(open(path))
            for rn in ROOM_SETS[name]:
                data[rn + ':alts'] = ALTS.get(rn, {})
            json.dump(data, open(path, 'w'), indent=0)
        return ts
    finally:
        TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells = saved
        TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'] = saved2


def preview(names=None, out=None):
    """Paint rooms to build/room_<name>.png for a look without the full build."""
    from PIL import Image
    out = out or os.path.join(os.path.dirname(__file__), '..', '..', 'build')
    for set_name, rns in ROOM_SETS.items():
        TF.PALS = DRESS[DRESSING[set_name]]
        TF.DARK, TF.LIGHT = TF._shift_maps()
        saved = TF.paint_room
        TF.paint_room = TT._paint_room_z(saved)
        saved_ws = TF.wall_strip
        TF.wall_strip = TT._wall_strip_z(saved_ws)
        specs = rooms()
        for rn in rns:
            if names and rn not in names:
                continue
            r = TF.paint_room({k: v for k, v in specs[rn].items() if k != 'alts'})
            col = r['col']
            img = Image.new('RGB', (col.shape[1], col.shape[0]))
            pal = TF.PALS
            px = img.load()
            for y in range(col.shape[0]):
                for x in range(col.shape[1]):
                    v = int(col[y, x])
                    px[x, y] = pal[v // 16 - 1][v % 16] if v % 16 else (0, 0, 0)
            img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(os.path.join(out, f'room_{rn}.png'))
            print('wrote', rn)
        TF.paint_room = saved
        TF.wall_strip = saved_ws


if __name__ == '__main__':
    preview(sys.argv[1:] or None)
