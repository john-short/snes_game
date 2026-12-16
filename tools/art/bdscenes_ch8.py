"""Painted battle backdrops for Chapter 8 (the Deep Clock). Registered into
bdscenes.SCENES on import (backdrops.py imports this file). Each is a view
inside its own field rooms (tools/art/ts_clock.py), same materials, same key
colours, same light (STYLE_GUIDE 2), and they step down in value as the party
goes down:

clock          the escapement (brass dressing; r30: the escape wheel and anchor): a wall of
               brass panels in iron frames, a train of great gears turning in
               the dark behind it, conduit pipes, riveted plate underfoot,
               warm light from the upper left.
clock_conduit  the pendulum shaft, the Hall, the wells (conduit dressing): a
               ledge over the shaft, the far wall of pipes carrying the
               blue-green light, machinery falling away into the dark, the great
               pendulum's rod and bob crossing the shaft. The Regulator fights
               here.
clock_gears    the gear pit (art r29, r30): a bridge over the pit, chains and
               weights overhead, the great wheels turning below, lit from under.
heart          the heart (ember dressing): the clock face itself as the floor,
               gold numerals and chapter ring in perspective, the hands, two of
               the four lamp stands burning low, the works of the Clock all
               round in near-black and gold. The Warden fights here.
"""
import math

import numpy as np

from bdkit import *  # noqa: F401,F403
from bdscenes import SCENES, light_cone  # noqa: F401

# the field palettes (ts_clock.DRESS), as ramps for painting
BRASS_PLATE = ['#2a221e', '#3e352e', '#51463b', '#65594a', '#7b6d5a', '#93836c', '#a49478']
BRASS = ['#3a2410', '#70481c', '#9a6a26', '#b0802e', '#cc9a3e', '#e4be66', '#f8e4a4']
IRON = ['#0c0a10', '#1a1820', '#2a2730', '#3c3840', '#524c52', '#6a6266', '#847a7a']
PANEL = ['#3a2e20', '#4a3a26', '#5e4a30', '#76603e', '#92784e']
PIPE = ['#0e3c42', '#164c52', '#24808a', '#58d0c8', '#b8f0e8']
C_PLATE = ['#1c1a1c', '#2a2726', '#373230', '#46403b', '#57504a', '#6a625a', '#7e7464']
C_BRASS = ['#2e2010', '#5e3e18', '#7c5820', '#987028', '#b08838', '#cca856', '#ecd8a0']
C_IRON = ['#08080e', '#121218', '#1c1c24', '#282830', '#36363e', '#46464e', '#585860']
E_PLATE = ['#120c0c', '#1a1210', '#251a16', '#30221c', '#3e2c22', '#4e382a', '#604632']
E_GOLD = ['#3a1e08', '#6a3a10', '#a86a20', '#d0903a', '#f0b848', '#fff0b0']
E_FACE = ['#0a0608', '#140c0c', '#201416', '#2c1c1c']


def grey(cols, k):
    """A ramp pulled k toward its own luma (the field's _grey_plates, for the backdrop floors)."""
    out = []
    for c in cols:
        r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
        l = 0.299 * r + 0.587 * g + 0.114 * b
        out.append('#%02x%02x%02x' % tuple(int(round(l + (v - l) * (1 - k))) for v in (r, g, b)))
    return out


# review r3: the field's plate floors went grey (ts_clock._grey_plates); the backdrop floor follows
GREY_PLATE = grey(BRASS_PLATE, 0.55)
PANEL_G = grey(PANEL, 0.6)          # review r4: the wall band was warm tan against the field's grey walls


def gear(s, cx, cy, R, teeth, cols, spokes=6, depth=0, hint=1, rim=None, hub=None, dark=1.0, spoke_w=None, tilt=1.0):
    """A gear seen face on (tilt < 1 squashes it into an ellipse, a gear lying
    flat): toothed rim lit upper left, spokes, a hub; depth px of its
    thickness showing below. cols: a ramp dark -> light. Returns its mask."""
    rim = rim or max(3, R * 0.16)
    hub = hub or max(3, R * 0.2)
    spoke_w = spoke_w or max(1.5, R * 0.07)
    dx = wrapdx(X, cx)
    dy = (Y - cy) / tilt
    d = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    tooth = (np.floor((a + math.pi) / (2 * math.pi) * teeth * 2) % 2) == 0
    outer = (d <= R) | ((d <= R + max(2, R * 0.09)) & tooth)
    if depth:
        side = np.zeros((H, W), bool)
        for k in range(1, depth + 1):
            dyk = (Y - k - cy) / tilt
            dk = np.hypot(dx, dyk)
            ak = np.arctan2(dyk, dx)
            tk = (np.floor((ak + math.pi) / (2 * math.pi) * teeth * 2) % 2) == 0
            side |= (dk <= R) | ((dk <= R + max(2, R * 0.09)) & tk)
        side &= ~outer
        s.put(side, ramp(0.12 * dark, cols), hint=hint)
    lit = np.clip(0.55 - 0.45 * dx / R - 0.45 * dy / R, 0, 1)
    ringm = outer & (d > R - rim)
    s.put(ringm, ramp(np.clip((0.25 + lit * 0.75) * dark, 0, 1), cols), dith=0.4, hint=hint)
    s.put(ringm & (np.abs(d - (R - rim)) < 1.0), ramp(0.15 * dark, cols), hint=hint)
    inner = d <= R - rim
    sp = np.zeros((H, W), bool)
    for k in range(spokes):
        t = k * 2 * math.pi / spokes + 0.25
        across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
        along = dx * math.cos(t) + dy * math.sin(t)
        sp |= inner & (across < spoke_w) & (along > 0)
    s.put(sp, ramp(np.clip((0.2 + lit * 0.6) * dark, 0, 1), cols), dith=0.3, hint=hint)
    hm = d <= hub
    s.put(hm, ramp(np.clip((0.35 + lit * 0.65) * dark, 0, 1), cols), dith=0.3, hint=hint)
    s.put(d <= hub * 0.4, ramp(0.05, cols), hint=hint)
    return outer


def plate_floor(s, FL, cols, seed, pw=34, hint=2, rivet=True, quiet=0.5):
    """Riveted plates in perspective: rows get deeper toward the viewer, the
    vertical seams run to a vanishing point above the middle."""
    fl = Y >= FL
    p = persp(Y, FL)
    # rows: equal steps in 1/z
    z = 1.0 / np.maximum(0.06, p + 0.08)
    rowf = z * 1.6
    row = np.floor(rowf)
    fy = rowf - row
    xv = (X - 128) * z * 0.11 + 128
    colf = (xv + (row % 2) * 0.5 * pw * 0.11 * 0 + 1000) / (pw * 0.11 * 1.0)
    colf = (xv + 1000) / 3.4
    col = np.floor(colf)
    fx = colf - col
    sid = (row * 131 + col).astype(int)
    tone = 0.42 + (hash01(sid, seed) - 0.5) * 0.18 + (vnoise((48, 16), seed + 1, 2) - 0.5) * 0.12
    tone = tone + 0.18 * p                      # nearer is lighter (the light falls on the battlers)
    s.put(fl, ramp(np.clip(tone, 0, 1), cols), dith=0.35, hint=hint)
    seam_h = fl & ((fy < 0.06 + 0.05 * (1 - p)))
    seam_v = fl & ((fx < 0.03 + 0.03 * (1 - p)))
    s.put(seam_h | seam_v, cols[0], hint=hint)
    bevel = fl & (fy > 0.06) & (fy < 0.12 + 0.05 * (1 - p)) & ~seam_v
    s.shade(bevel, (cols[-1], 0.25))
    if rivet:
        rv = fl & (np.abs(fy - 0.2) < 0.05 + 0.03 * (1 - p)) & ((np.abs(fx - 0.1) < 0.02 + 0.01 * (1 - p)) |
                                                               (np.abs(fx - 0.9) < 0.02 + 0.01 * (1 - p)))
        s.put(rv, cols[-1], hint=hint)
    return fl


def grate_floor(s, FL, cols, glow, seed, hint=2):
    """Art r32 ("every Ch8 floor is the same riveted plate"): iron grating over the pit in perspective, the pit's
    glow showing through the gaps (brighter toward the middle and the back), a solid riveted plate path down the
    middle where the bridge's deck runs."""
    fl = Y >= FL
    p = persp(Y, FL)
    z = 1.0 / np.maximum(0.06, p + 0.08)
    rowf = z * 2.6
    fy = rowf - np.floor(rowf)
    xv = (X - 128) * z * 0.11 + 128
    colf = (xv + 1000) / 2.4
    fx = colf - np.floor(colf)
    g = np.clip(0.95 - 0.45 * np.abs(X - 128) / 128 - 0.5 * p, 0, 1)   # A/B: calmer in the battler band
    s.put(fl, ramp(g, glow), dith=0.4, hint=hint)                            # the glow under the grating
    bar = fl & ((fy < 0.3 + 0.1 * p) | (fx < 0.3 + 0.1 * p))
    tone = 0.38 + 0.2 * p + (vnoise((48, 16), seed, 2) - 0.5) * 0.12
    s.put(bar, ramp(np.clip(tone, 0, 1), cols), dith=0.3, hint=hint)
    s.put(bar & (fy < 0.1 + 0.06 * p) & (fx >= 0.3 + 0.1 * p), cols[-2], hint=hint)   # the bars' lit top edge
    # the deck: a plate path down the middle (the battlers stand on grating either side of it)
    deck = fl & (np.abs(xv - 128) < 3.6)
    s.put(deck, ramp(np.clip(tone + 0.06, 0, 1), cols), dith=0.3, hint=hint)
    s.put(deck & (np.abs(np.abs(xv - 128) - 3.6) < 0.25 + 0.2 * (1 - p)), cols[0], hint=hint)
    rv = deck & (np.abs(np.abs(xv - 128) - 3.0) < 0.2) & (fy > 0.4) & (fy < 0.4 + 0.18 * (1 - p) + 0.1)
    s.put(rv, cols[-1], hint=hint)
    return fl


def stone_floor(s, FL, cols, seed, wet='#58d0c8', hint=2):
    """Art r32: worn stone flags in perspective (the shaft ledge, the Hall's stone): staggered courses of uneven
    flags, dark joints, a lit front arris, a few damp patches holding the pipes' light."""
    fl = Y >= FL
    p = persp(Y, FL)
    z = 1.0 / np.maximum(0.06, p + 0.08)
    rowf = z * 1.25
    row = np.floor(rowf)
    fy = rowf - row
    xv = (X - 128) * z * 0.11 + 128
    w = 4.2 + hash01(row.astype(int), seed) * 1.6
    colf = (xv + 1000 + row * 2.3) / w
    col = np.floor(colf)
    fx = colf - col
    sid = (row * 97 + col).astype(int)
    tone = 0.36 + (hash01(sid, seed + 3) - 0.5) * 0.22 + (vnoise((24, 12), seed + 1, 3) - 0.5) * 0.16 + 0.16 * p
    s.put(fl, ramp(np.clip(tone, 0, 1), cols), dith=0.4, hint=hint)
    jh = fl & (fy < 0.05 + 0.05 * (1 - p))
    jv = fl & (fx < 0.025 + 0.02 * (1 - p))
    s.put(jh | jv, cols[0], hint=hint)
    s.put(fl & (fy >= 0.05 + 0.05 * (1 - p)) & (fy < 0.1 + 0.07 * (1 - p)) & ~jv, cols[4], hint=hint)
    damp = fl & (vnoise((20, 8), seed + 7, 2) > 0.7)
    s.shade(damp & ~jh & ~jv, (wet, 0.22))
    s.put(damp & (fy > 0.3) & (fy < 0.3 + 0.08) & (hash01(sid, seed + 9) > 0.5), wet, hint=hint)    # a wet glint
    return fl


def panel_wall(s, y0, y1, frame, panel, seed, hint=1, pw=(26, 40)):
    """Brass panels in iron frames across the back wall (periodic in x)."""
    rng = np.random.default_rng(seed)
    wall = (Y >= y0) & (Y < y1)
    s.put(wall, frame[2], hint=hint)
    edges = [0]
    while edges[-1] < 256:
        edges.append(edges[-1] + int(rng.integers(pw[0], pw[1])))
    edges[-1] = 256
    rows = [y0, y0 + (y1 - y0) * 0.45, y1]
    for i in range(len(edges) - 1):
        xa, xb = edges[i], edges[i + 1]
        for j in range(len(rows) - 1):
            ya, yb = rows[j] + 3, rows[j + 1] - 2
            m = (X >= xa + 3) & (X < xb - 2) & (Y >= ya) & (Y < yb)
            t = 0.45 + (1 - (Y - ya) / max(1, yb - ya)) * 0.35 - (X - xa) / max(1, xb - xa) * 0.1
            s.put(m, ramp(np.clip(t, 0, 1), panel), dith=0.3, hint=hint)
            s.put(m & (Y < ya + 1), panel[-1], hint=hint)
            s.put(m & (X >= xb - 3), panel[0], hint=hint)
            # rivets along the frame
            rv = (np.abs(X - (xa + 1.5)) < 0.8) & (((Y - ya) % 6) < 1) & (Y >= ya) & (Y < yb)
            s.put(rv, frame[5], hint=hint)
            if rng.random() < 0.3 and xb - xa > 28 and j == 0:
                gx, gy = (xa + xb) / 2, (ya + yb) / 2
                g = ell_d(gx, gy, 6, 6)
                s.put(g < 1, frame[1], hint=hint)
                s.put(g < 0.8, panel[-1], hint=hint)
                s.put(line_mask([(gx, gy), (gx + 3, gy - 3)], 1), frame[0], hint=hint)
    s.put(wall & (Y < y0 + 2), frame[5], hint=hint)
    s.put(wall & (Y >= y1 - 3), frame[1], hint=hint)
    return wall


def pipe(s, x, y0, y1, w, cols, glow, hint=0, a=0.35, pulse=0):
    """A glass conduit pipe with light in it, iron clamps, a glow on the wall."""
    m = (np.abs(wrapdx(X, x)) <= w / 2) & (Y >= y0) & (Y < y1)
    t = 1 - np.abs(wrapdx(X, x)) / (w / 2)
    s.shade((np.abs(wrapdx(X, x)) <= w * 2.5) & (Y >= y0) & (Y < y1) & ~m,
            (glow[3], a * smooth(1 - np.abs(wrapdx(X, x)) / (w * 2.5))))
    s.put(m, ramp(np.clip(t * 0.9 + 0.1 * np.sin(Y / 5 + pulse), 0, 1), glow), dith=0.3, hint=hint)
    for cy in range(int(y0) + 6, int(y1), 22):
        cm = (np.abs(wrapdx(X, x)) <= w / 2 + 2) & (np.abs(Y - cy) < 2)
        s.put(cm, cols[4], hint=hint)
        s.put(cm & (Y > cy), cols[2], hint=hint)
    return m


def escape_wheel(s, cx, cy, R, teeth, cols, dark=1.0, hint=0):
    """An escape wheel seen face on: saw teeth (a slow ramp then a sheer drop, all leaning one way), a thin rim,
    four crossed spokes; lit upper left like gear()."""
    dx = wrapdx(X, cx)
    dy = Y - cy
    d = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    ph = ((a + math.pi) / (2 * math.pi) * teeth) % 1
    tip = R + 10 * ph ** 1.6
    outer = d <= tip
    lit = np.clip(0.55 - 0.45 * dx / R - 0.45 * dy / R, 0, 1)
    rim = outer & (d > R - 6)
    s.put(rim, ramp(np.clip((0.25 + lit * 0.75) * dark, 0, 1), cols), dith=0.4, hint=hint)
    s.put(outer & (d > R) & (ph > 0.9), ramp(0.6 * dark, cols), hint=hint)           # the sheer face catches light
    s.put(rim & (np.abs(d - (R - 6)) < 1.0), ramp(0.12 * dark, cols), hint=hint)
    inner = d <= R - 6
    sp = np.zeros(d.shape, bool)
    for k in range(4):
        t = k * math.pi / 2 + 0.4
        sp |= inner & (np.abs(-dx * math.sin(t) + dy * math.cos(t)) < 3.5) & (dx * math.cos(t) + dy * math.sin(t) > 0)
    s.put(sp, ramp(np.clip((0.2 + lit * 0.6) * dark, 0, 1), cols), dith=0.3, hint=hint)
    s.put(d <= 12, ramp(np.clip(0.5 * dark, 0, 1), cols), hint=hint)
    return outer


# =====================================================================
# clock: the escapement and the gear pit
# =====================================================================
def clock():
    s = Scene('clock')
    FL = 102
    s.sky = [(0, '#0c0a10'), (40, '#120e10'), (FL - 1, '#1a1410'), (FL, '#1a1410'), (223, '#100c0c')]
    # ---- far (art r30: the gear band above the wall read as the gear pit's, 3/3 "siblings"): the escapement
    # itself, one great saw-toothed escape wheel rising behind the wall, the anchor's two pallets biting its
    # teeth and the crutch rod swinging down from the anchor's arbor; two beat rods either side
    # art r32 ("top third sparse, the wheel cut off by the top edge"): the movement's iron frame closes the top (a
    # cross plate, two pillars), the anchor hangs from a cock under the plate with its arbor in view, the wheel sits
    # lower (whole teeth, its rim over the wall), and a lamp hangs at the left: the room's warm light has a source
    WT = 70                                                                  # the wall's top (r30: 62)
    CX, CY, R = 128, 96, 58
    escape_wheel(s, CX, CY, R, 30, BRASS, dark=0.66, hint=0)
    top = (Y < 9)
    s.put(top, IRON[2], hint=0)
    s.put(top & (Y >= 7), IRON[1], hint=0)
    s.put(top & (Y == 6), IRON[5], hint=0)
    s.put(top & (np.abs(((X + 6) % 24) - 12) < 1) & (Y == 3), IRON[5], hint=0)   # bolt heads along the plate
    for x in (34, 222):                                                      # the pillars, turned, brass-capped
        pil = (np.abs(wrapdx(X, x)) < 5) & (Y >= 9) & (Y < WT)
        t = np.clip(0.5 - wrapdx(X, x) / 10, 0, 1)
        s.put(pil, ramp(0.15 + t * 0.4, IRON), hint=0)
        for cy in (12, 40):
            cap = (np.abs(wrapdx(X, x)) < 7) & (Y >= cy) & (Y < cy + 4)
            s.put(cap, ramp(0.55, BRASS), hint=0)
            s.put(cap & (Y == cy), BRASS[5], hint=0)
            s.put(cap & (Y == cy + 3), BRASS[1], hint=0)
    AX, AY = CX, 20
    cock = (np.abs(X - AX) < 6 - (Y - 9) * 0.25) & (Y >= 9) & (Y < AY)    # the cock: a tapered bracket
    s.put(cock, IRON[3], hint=0)
    s.put(cock & (X < AX - 2), IRON[5], hint=0)
    pr = R + 6
    pals = [(CX + pr * math.sin(t), CY - pr * math.cos(t)) for t in (-0.62, 0.62)]
    for (bx, by) in pals:                                                    # the anchor's arms
        arm = line_mask([(AX, AY), (bx, by - 4)], 4, wrap=False)
        s.put(arm, IRON[2], hint=0)
        s.put(arm & line_mask([(AX, AY - 1), (bx, by - 5)], 2, wrap=False), IRON[5], hint=0)
    for (px, py) in pals:                                                    # the pallets: dark jewels in the teeth
        pal = ell_d(px, py, 4, 5) < 1
        s.put(pal, '#6a1a1a', hint=0)
        s.put(pal & (ell_d(px - 1, py - 2, 1.5, 1.5) < 1), '#c85040', hint=0)
    s.put(ell_d(AX, AY, 7, 7) < 1, IRON[4], hint=0)
    s.put(ell_d(AX, AY, 3, 3) < 1, BRASS[5], hint=0)
    crutch = line_mask([(AX, AY), (AX + 10, WT)], 2, wrap=False)             # mid-swing, to the right
    s.put(crutch, IRON[4], hint=0)
    s.put(crutch & line_mask([(AX - 1, AY), (AX + 9, WT)], 1, wrap=False), IRON[6], hint=0)
    # the lamp: on a chain from the plate, between the left pillar and the wheel
    LX, LY = 62, 34
    s.put((np.abs(X - LX) < 1) & (Y >= 9) & (Y < LY - 6) & ((Y // 2) % 2 == 0), IRON[5], hint=0)
    s.shade((Y < WT) & ~top, ('#ffcf88', 0.22 * smooth(1 - ell_d(LX, LY, 46, 40))))
    cage = ell_d(LX, LY, 5, 7)
    s.put(cage < 1, '#e4a048', hint=0)
    s.put(cage < 0.55, '#fff0b0', hint=0)
    s.put((cage < 1) & (cage > 0.7) & (np.abs(X - LX) > 2), IRON[2], hint=0)
    s.put((np.abs(X - LX) < 4) & (np.abs(Y - (LY - 7)) < 1.2), IRON[3], hint=0)
    s.put((np.abs(X - LX) < 4) & (np.abs(Y - (LY + 7)) < 1.2), IRON[3], hint=0)
    s.shade((Y < WT) & (Y >= 9), ('#0c0a10', 0.2 * smooth((WT - Y) / WT) * smooth(ell_d(LX, LY, 30, 30) - 0.5)))
    # ---- the wall: brass panels in iron frames, the conduit pipes
    panel_wall(s, WT, FL, IRON, PANEL_G, 811)
    for x in (24, 102, 168, 236):
        pipe(s, x, WT - 4, FL, 5, IRON, PIPE, hint=0, a=0.3)
    # the wall's lip and the shadow at its foot
    s.put((Y >= WT - 4) & (Y < WT), IRON[4], hint=1)
    s.put((Y >= WT - 4) & (Y < WT - 3), IRON[6], hint=1)
    # warm light from the upper left: the room's lamp
    s.shade((Y < FL), ('#ffcf88', 0.12 * smooth(1 - ell_d(54, 70, 150, 70))))
    # ---- the floor: riveted plate, a brass inlay track, worn paths
    plate_floor(s, FL, GREY_PLATE, 812)
    p = persp(Y, FL)
    track = (Y >= FL) & (np.abs((X - 128) / (0.3 + p * 1.7) - 26) < 1.2 + p)
    s.put(track, BRASS[3], hint=2)
    s.shade((Y >= FL) & (Y < FL + 6), 0.6)
    s.shade(Y >= FL, ('#ffcf88', 0.07 * smooth(1 - ell_d(60, 130, 140, 40))))
    s.floor = FL
    stage_light(s, 0.16, '#f0e4cc')
    return s


# =====================================================================
# clock_conduit: the pendulum shaft (the Regulator), the Hall, the wells
# =====================================================================
def clock_conduit():
    s = Scene('clock_conduit')
    FL = 106
    s.sky = [(0, '#06080c'), (50, '#0a0e14'), (FL - 1, '#0c1418'), (FL, '#101418'), (223, '#0c1014')]
    # ---- far: the other side of the shaft, ledges zigzagging down, pipes of light, going dark
    for k, (y0, x0, x1) in enumerate(((14, -10, 150), (44, 90, 270), (74, -20, 120))):
        led = (Y >= y0) & (Y < y0 + 5) & (X >= x0 % 256 if x0 >= 0 else (X < x1)) & (X < x1)
        dk = 1 - k * 0.22
        s.put(led, ramp(0.5 * dk, C_PLATE), hint=0)
        s.put(led & (Y < y0 + 1), C_PLATE[-1], hint=0)
        s.put((Y >= y0 + 5) & (Y < y0 + 9) & (X >= max(0, x0)) & (X < x1), C_IRON[2], hint=0)
    for i, x in enumerate((16, 58, 70, 140, 198, 210, 250)):
        y1 = 100 - (i % 3) * 6
        pipe(s, x, 0, y1, 3 + (i % 2), C_IRON, PIPE, hint=0, a=0.22)
    # machinery deep in the shaft, smaller and darker the further down
    for (cx, cy, R, dk) in ((30, 60, 22, 0.45), (226, 72, 18, 0.4), (110, 92, 14, 0.32), (176, 96, 10, 0.28)):
        gear(s, cx, cy, R, max(10, R), C_BRASS, spokes=5, depth=2, dark=dk, hint=0)
    s.shade(Y < FL, ('#06080c', 0.55 * smooth((Y - 30) / 80)))      # falling away into the dark
    # ---- the great pendulum crossing the shaft (its rod from far above, the bob mid-swing)
    # (far off and high, above the fight: review r2 had it right behind Mira's head)
    BX, BY = 126, 30
    rod = line_mask([(150, -4), (BX + 3, BY - 8)], 3, wrap=False)
    s.put(rod, C_BRASS[3], hint=1)
    s.put(rod & line_mask([(149, -4), (BX + 2, BY - 8)], 1, wrap=False), C_BRASS[5], hint=1)
    bd = ell_d(BX, BY, 14, 11)
    bob = bd < 1
    lit = np.clip(0.6 - 0.5 * wrapdx(X, BX) / 14 - 0.5 * (Y - BY) / 11, 0, 1)
    s.put(bob, ramp(np.clip(0.15 + lit * 0.7, 0, 1), C_BRASS), dith=0.4, hint=1)
    s.put(bob & (bd > 0.86), C_BRASS[1], hint=1)
    s.put(ell_d(BX - 4, BY - 4, 3, 2) < 1, C_BRASS[5], hint=1)
    s.shade(bob, ('#58d0c8', 0.18 * smooth((wrapdx(X, BX) + 8) / 22)))       # the pipes' light on its side
    # motion: a faint smear behind the bob (it swings to the left)
    smear = (ell_d(BX + 14, BY - 2, 20, 10) < 1) & ~bob & (Y < FL)
    s.shade(smear, ('#ecd8a0', 0.08))
    # ---- the ledge's edge at the back of the floor: iron lip, then plate
    stone_floor(s, FL, W_STONE, 832)              # art r32: the ledge is worn stone, not the escapement's plate
    s.put((Y >= FL) & (Y < FL + 3), C_IRON[4], hint=2)
    s.put((Y >= FL) & (Y < FL + 1), C_IRON[6], hint=2)
    s.shade((Y >= FL + 3) & (Y < FL + 9), 0.65)
    # the pipes' light on the floor, cold, from the left
    s.shade(Y >= FL, ('#58d0c8', 0.14 * smooth(1 - ell_d(30, 124, 110, 34))))
    s.floor = FL
    stage_light(s, 0.14, '#c8f0e8')
    s.shade(Y >= 0, ('#2c3032', 0.38))          # greyer, to match the shaft in the field (r2: dS 0.24)
    return s


# =====================================================================
# clock_well: the light wells (review r4 P2: a third regular backdrop; the wells' solo fights)
# =====================================================================
W_STONE = ['#121016', '#2a282e', '#3c3a40', '#504e54', '#68666a', '#848082', '#a29e9c']   # the field's ST ramp


def clock_well():
    """Art r6: the first version (ashlar, two lancets, a small collar) read as "a generic grey brick wall with
    windows". Now the wells room seen from inside: the great brass dial rim of a well across the back of the
    floor, teal water lit from below, its light climbing a curved stone wall bound with brass bands and teal
    conduits, the works turning in the dark above. Key colours as the field: brass and teal on grey plate."""
    s = Scene('clock_well')
    FL = 104
    s.sky = [(0, '#08080c'), (FL - 1, '#14141a'), (FL, '#18171c'), (223, '#0e0e12')]
    # ---- far: the works in the dark above the shaft
    for (cx, cy, R, t, sp, dk) in ((44, 10, 34, 22, 6, 0.42), (132, -6, 30, 20, 5, 0.36), (210, 16, 38, 24, 6, 0.45),
                                   (98, 30, 14, 10, 4, 0.4), (250, 44, 16, 12, 4, 0.34), (168, 36, 12, 10, 4, 0.36)):
        gear(s, cx, cy, R, t, C_BRASS, spokes=sp, depth=3, dark=dk, hint=0)
    for x in (20, 76, 150, 188, 236):                 # shafts and chains down from the works
        s.put((np.abs(wrapdx(X, x)) < 1.2) & (Y < 56), C_IRON[3], hint=0)
    # ---- the wall: stone courses on a curve (the round chamber), bound by brass bands, teal conduits
    W0 = 46
    bow = 7 * ((X - 128) / 128.0) ** 2               # the curve: the courses rise toward the edges
    wy = Y + bow
    wall = (Y >= W0 - bow) & (Y < FL)
    course = np.floor((wy - W0) / 8).astype(int)
    bw = 20 + (course % 3) * 4
    bx = ((X + course * 11) % bw)
    tone = (hash01(course * 31 + ((X + course * 11) // bw).astype(int), 9) * 3).astype(int)
    s.put(wall, ramp(0.22 + tone * 0.08, W_STONE), hint=0)
    s.put(wall & (np.floor(wy) % 8 == 0), W_STONE[0], hint=0)
    s.put(wall & (bx == 0), W_STONE[0], hint=0)
    s.put(wall & (np.floor(wy) % 8 == 1) & (bx > 0), W_STONE[3], hint=0)
    # the wall's top: an iron lip, the dark above
    s.put((Y >= W0 - 3 - bow) & (Y < W0 - bow), C_IRON[4], hint=0)
    s.put((Y >= W0 - 4 - bow) & (Y < W0 - 3 - bow), C_IRON[6], hint=0)
    # brass bands round the chamber (riveted), following the curve
    for (b0, bh) in ((W0 + 6, 5), (FL - 20, 6)):
        band = (wy >= b0) & (wy < b0 + bh) & wall
        t = 1 - (wy - b0) / bh
        s.put(band, ramp(np.clip(0.3 + t * 0.6, 0, 1), C_BRASS), hint=0)
        s.put(band & (np.floor(wy) == b0), C_BRASS[6], hint=0)
        s.put(band & (np.floor(wy) == b0 + bh - 1), C_BRASS[1], hint=0)
        s.put(band & (np.abs(wy - b0 - bh / 2) < 0.8) & (X % 12 == 4), C_BRASS[0], hint=0)
    # the conduits: teal pipes up the wall, carrying the wells' light
    for x in (14, 62, 194, 242):
        pipe(s, x, W0 - 2 - 7 * ((x - 128) / 128.0) ** 2, FL, 4, C_IRON, PIPE, hint=0, a=0.28)
    # a brass dial plate on the wall between the conduits: the well's gauge
    for gx in (100, 156):
        g = ell_d(gx, 76, 9, 9)
        s.put(g < 1, C_BRASS[2], hint=0)
        s.put(g < 0.82, '#10282a', hint=0)
        s.put((g < 0.82) & (g > 0.7), C_BRASS[4], hint=0)
        s.put(line_mask([(gx, 76), (gx + (4 if gx < 128 else -3), 70)], 1, wrap=False), '#58d0c8', hint=0)
    s.shade(Y < W0, ('#08080c', 0.45 * smooth((W0 - Y) / W0)))
    # ---- the floor: grey plate, the shadow at the wall's foot
    plate_floor(s, FL, C_PLATE, 851)
    s.put((Y >= FL) & (Y < FL + 3), W_STONE[2], hint=2)
    s.shade((Y >= FL + 3) & (Y < FL + 8), 0.7)
    # ---- the well: a great brass dial rim across the back of the floor, behind the fight line
    WX, WY, RX, RY = 128, FL + 13, 108, 10     # feet at ~140: the battlers stand in front of it
    d = ell_d(WX, WY, RX, RY)
    ang = np.arctan2((Y - WY) / RY, (X - WX) / RX)
    side = (ell_d(WX, WY + 4, RX, RY) < 1) & (d >= 1)               # the rim's outer face below its top
    s.put(side, ramp(np.clip(0.35 + 0.3 * np.cos(ang - 2.2), 0, 1), C_BRASS), hint=2)
    s.put(side & (ell_d(WX, WY + 4, RX, RY) > 0.96), C_BRASS[0], hint=2)
    rim = (d < 1) & (d >= 0.84)
    lit = np.clip(0.55 - 0.45 * np.cos(ang + 0.6), 0, 1)             # the far rim catches the light
    s.put(rim, ramp(np.clip(0.35 + lit * 0.6, 0, 1), C_BRASS), dith=0.3, hint=2)
    ticks = rim & (d > 0.88) & (d < 0.97) & ((np.floor((ang + math.pi) / (2 * math.pi) * 48) % 4) == 0)
    s.put(ticks, C_BRASS[1], hint=2)
    figs = rim & (d > 0.88) & (d < 0.97) & ((np.floor((ang + math.pi) / (2 * math.pi) * 12 + 0.5) % 1) == 0) \
        & (np.abs(((ang + math.pi) / (2 * math.pi) * 12) % 1 - 0.5) > 0.46)
    s.put(figs, C_BRASS[6], hint=2)
    s.put((d < 0.84) & (d >= 0.78), C_IRON[1], hint=2)                # the iron lip inside the rim
    # the water: deep teal, light rising from below, rings
    water = d < 0.78
    s.put(water, ramp(np.clip(0.75 - d * 0.7, 0, 1), ['#06181c', '#0a2c30', '#145a60', '#1e8078', '#48a8a2']),
          dith=0.35, hint=2)
    for rr in (0.22, 0.42, 0.62):
        s.put(water & (np.abs(d - rr) < 0.025) & (np.cos(ang * 3 + rr * 9) > -0.2), '#58d0c8', hint=2)
    s.put(ell_d(WX - 30, WY - 3, 10, 1.6) < 1, '#b8f0e8', hint=2)     # a glint off the water
    # the light from the water climbs the wall and falls on the floor round the rim
    s.shade((Y < WY) & (Y > W0 - 10), ('#48a8a2', 0.22 * smooth(1 - ell_d(WX, FL - 4, 120, 60))))
    s.shade((Y >= FL) & ~(d < 1) & ~side, ('#48a8a2', 0.14 * smooth(1 - ell_d(WX, WY + 6, 150, 34))))
    light_cone(s, 128, -10, 80, 176, WY - 6, '#c8e8e4', strength=0.12, seed=5)
    # the chain the lanterns go down on, out of the dark into the water
    ch = (np.abs(X - 160) < 1.5) & (Y < WY - 2)
    s.put(ch & ((Y // 3) % 2 == 0), '#5a5048', hint=1)
    s.put(ch & ((Y // 3) % 2 == 1), '#2e2a2e', hint=1)
    s.floor = FL
    stage_light(s, 0.12, '#d8e4ea')
    s.shade(Y >= 0, ('#2c3032', 0.18))
    return s


# =====================================================================
# heart: the clock face (the Warden)
# =====================================================================
def heart():
    s = Scene('heart')
    FL = 92
    s.sky = [(0, '#060406'), (50, '#0a0606'), (FL - 1, '#120a08'), (FL, '#140c0a'), (223, '#0a0606')]
    # ---- the works all round, near-black with gold catching the light
    for (cx, cy, R, t, dk) in ((40, 40, 40, 26, 0.5), (110, 18, 26, 18, 0.42), (196, 30, 44, 28, 0.5),
                               (250, 70, 20, 14, 0.4), (150, 62, 16, 12, 0.38)):
        gear(s, cx, cy, R, t, E_GOLD, spokes=6, depth=3, dark=dk, hint=0)
    s.shade(Y < FL, ('#060406', 0.4 * smooth((Y - 20) / 70)))
    # the rim of the heart: a ring wall at the back, gold-lipped
    rimm = (Y >= FL - 14) & (Y < FL)
    s.put(rimm, ramp(np.clip(0.25 + (FL - Y) / 30, 0, 1), E_PLATE), dith=0.3, hint=1)
    s.put((Y >= FL - 14) & (Y < FL - 12), E_GOLD[2], hint=1)
    # two of the four lamp stands (IX and III), burning low
    for lx in (34, 222):
        post = (np.abs(wrapdx(X, lx)) < 1.6) & (Y >= 46) & (Y < FL + 6)
        s.put(post, '#2a1c18', hint=1)
        lamp = ell_d(lx, 44, 5, 7) < 1
        s.put(lamp, E_GOLD[3], hint=1)
        s.put(ell_d(lx, 45, 2.5, 4) < 1, E_GOLD[5], hint=1)
        s.shade(ell_d(lx, 46, 40, 34) < 1, ('#f0a040', 0.22 * smooth(1 - ell_d(lx, 46, 40, 34))))
    # ---- the face as the floor: the whole dial in perspective, the party standing on it (review r2:
    # the old one was too big to read as a clock)
    cx, cy, rx, ry = 150, FL + 64, 150, 56
    e = ell_d(cx, cy, rx, ry)
    fl = Y >= FL
    s.put(fl, E_FACE[1], hint=2)
    face = fl & (e < 1)
    ang = np.arctan2((Y - cy) * rx / ry, wrapdx(X, cx))            # 0 = III, -pi/2 = XII (the far side)
    s.put(face, ramp(np.clip(0.35 + 0.12 * (np.floor(e * 9) % 2), 0, 1), E_FACE), hint=2)
    ring = face & (e > 0.74) & (e < 0.95)
    s.put(ring, E_FACE[3], hint=2)
    s.put(face & (np.abs(e - 0.74) < 0.014), E_GOLD[3], hint=2)
    s.put(face & (np.abs(e - 0.95) < 0.016), E_GOLD[4], hint=2)
    # minute ticks at the ring's rim
    mins = ring & (e > 0.9) & (np.abs(((ang / (2 * math.pi) * 60) % 1) - 0.5) > 0.42)
    s.put(mins, E_GOLD[3], hint=2)
    # the bezel beyond the ring
    s.put(fl & (e >= 1) & (e < 1.05), E_GOLD[3], hint=2)
    s.put(fl & (e >= 1.05) & (e < 1.09), E_GOLD[1], hint=2)
    # all twelve numerals, upright, squashed by the perspective
    LET = {'I': ['XXX', '.X.', '.X.', 'XXX'], 'V': ['X...X', 'X...X', '.X.X.', '..X..'], 'X': ['X..X', '.XX.', '.XX.', 'X..X']}
    for k, word in enumerate(['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):
        rows = ['.'.join(LET[ch][j] for ch in word) for j in range(4)]
        t = math.radians(k * 30)
        nx = cx + 0.845 * rx * math.sin(t)
        ny = cy - 0.845 * ry * math.cos(t)
        sy = 1.0 + 0.6 * (ny - FL) / (2 * ry)                       # nearer is taller
        if ny - 2 * sy >= 152:          # under the battle windows: only its foot showed, as "1x" (battle FX r5)
            continue
        ww = len(rows[0])
        m = np.zeros_like(fl)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == 'X':
                    x0 = int(round(nx - ww / 2 + i)); y0 = int(round(ny - 2 * sy + j * sy))
                    m |= (X >= x0) & (X < x0 + 1) & (Y >= y0) & (Y < y0 + max(1, int(round(sy))))
        s.put(m & fl, E_GOLD[5], hint=2)
    # the hands, stopped at a quarter to twelve, from the hub
    hx, hy = cx, cy
    hand1 = line_mask([(hx, hy), (hx - 4, cy - 0.55 * ry)], 4, wrap=False) & fl
    hand2 = line_mask([(hx, hy), (hx - 0.8 * rx, hy - 2)], 3, wrap=False) & fl
    s.put(hand1 | hand2, E_GOLD[4], hint=2)
    s.put((hand1 | hand2) & ((Y + X) % 3 == 0), E_GOLD[5], hint=2)
    s.put(ell_d(hx, hy, 12, 5) < 1, E_GOLD[3], hint=2)
    s.put(ell_d(hx, hy - 1, 6, 2.5) < 1, E_GOLD[5], hint=2)
    # ---- art r8 (the Warden's arms floated with no body): the arms' housing. A brass collar let into the face
    # where the enemy line stands, open onto the dark works below (the arms rise out of it, glow from under),
    # a ribbed iron shoulder ring round its back, and two pistons and three chains coming down out of the
    # dark above to hold it, so the arms read as one machine reaching up out of the floor
    hcx, hcy, hrx, hry = 84, 141, 70, 11
    eh = ell_d(hcx, hcy, hrx, hry)
    for (px, top_x) in ((20, 4), (140, 150)):                      # pistons: a cylinder above, a bright rod below
        cyl = line_mask([(top_x, -4), (top_x + (px - top_x) * 0.55, 70)], 9, wrap=False)
        rod = line_mask([(top_x + (px - top_x) * 0.55, 70), (px, hcy - 8)], 4, wrap=False)
        s.put(cyl, IRON[2], hint=1)
        s.put(cyl & (wrapdx(X, top_x + (px - top_x) * Y.clip(0, 70) / 128) < -1.5), IRON[4], hint=1)
        for by in (18, 40, 62):
            s.put(cyl & (np.abs(Y - by) < 1.5), E_GOLD[2], hint=1)
        # (Ch8 art r27: the bright gold rod left of the Wheel Arm read as a sliver of the arm left behind once it
        # fell) an iron rod with a steel glint, like its cylinder
        s.put(rod, IRON[3], hint=1)
        s.put(rod & (wrapdx(X, top_x + (px - top_x) * (0.55 + 0.45 * (Y - 70).clip(0) / (hcy - 78))) < 0), IRON[4], hint=1)
    for chx in (48, 92, 128):                                      # chains: alternate links, catching the light
        for y in range(0, hcy - 14, 4):
            k = (y // 4) % 2
            lm = (ell_d(chx, y + 2, 2.2 if k else 1.0, 2.4) < 1) & ~(ell_d(chx, y + 2, 1.0 if k else 0, 1.2) < 1)
            s.put(lm, E_GOLD[2] if k else E_GOLD[1], hint=1)
    # the shoulder ring: the back half of a ribbed iron collar standing up behind the arms
    back = (Y < hcy) & (Y >= hcy - 22) & (ell_d(hcx, hcy, hrx + 2, 30) < 1) & (ell_d(hcx, hcy, hrx - 10, 22) >= 1)
    s.put(back, IRON[2], hint=1)
    rib = back & ((np.floor(np.arctan2(Y - hcy, X - hcx) / math.pi * 18) % 2) == 0)
    s.put(rib, IRON[3], hint=1)
    s.put(back & (np.abs(ell_d(hcx, hcy, hrx + 2, 30) - 0.96) < 0.035), E_GOLD[3], hint=1)
    s.put(back & (np.abs(ell_d(hcx, hcy, hrx - 10, 22) - 1.03) < 0.04), E_GOLD[1], hint=1)
    # art r10 (the arms still read as no body, 2/3): the Warden's trunk. A great dark iron drum rising out of the
    # collar behind the arms: near-black so the gold arms read against it, ribbed, a gold band and rivets at its
    # crown, four shoulder sockets where the arms join, and the red core glowing through a slot in its front
    # art r18/r19: the arms stand on 4-tile columns 32 px apart (shoulders at screen x 12/44/76/108, the mantle's
    # vent at x 64, painted_ch8 WARDEN_ARM_TX/_mantle_y): the drum and its core sit over the vent
    dcx, dcy, drx, dry = 64, hcy - 34, 50, 40
    drum = (ell_d(dcx, dcy, drx, dry) < 1) & (Y < hcy)
    s.put(drum, E_FACE[0], hint=1)
    side = drum & (wrapdx(X, dcx) > drx * 0.55)
    s.put(side & ((X % 4) == 0), IRON[1], hint=1)
    lit = drum & (wrapdx(X, dcx) < -drx * 0.45) & (wrapdx(X, dcx) > -drx * 0.8)
    s.put(lit, IRON[2], hint=1)
    s.put(lit & (wrapdx(X, dcx) > -drx * 0.62), IRON[3], hint=1)
    for ry_ in (0.35, 0.7):                                          # iron hoops round the drum
        s.put(drum & (np.abs(Y - (dcy - dry + 2 * dry * ry_)) < 1.2), IRON[3], hint=1)
    band = drum & (Y < dcy - dry * 0.62) & (Y >= dcy - dry * 0.78)
    s.put(band, E_GOLD[2], hint=1)
    s.put(band & (Y < dcy - dry * 0.72), E_GOLD[4], hint=1)
    s.put(drum & (np.abs(ell_d(dcx, dcy, drx, dry) - 0.97) < 0.035), E_GOLD[1], hint=1)
    for k in range(9):                                               # rivets on the band
        rx_ = dcx - drx * 0.8 + k * drx * 0.2
        s.put(ell_d(rx_, dcy - dry * 0.7, 1.0, 0.9) < 1, E_GOLD[5], hint=1)
    core = ell_d(dcx, dcy + 2, 9, 13) < 1                            # the red core, behind a slot
    s.put(core, E_GOLD[1], hint=1)
    s.shade(drum, ('#e04010', 0.65 * smooth(1 - ell_d(dcx, dcy + 2, 22, 26))))
    s.put(ell_d(dcx, dcy + 2, 5, 10) < 1, E_GOLD[3], hint=1)
    s.put(ell_d(dcx, dcy + 2, 2.2, 6) < 1, E_GOLD[5], hint=1)
    for (sx, sy) in ((12, dcy + 20), (44, dcy + 26), (76, dcy + 26), (108, dcy + 20)):
        s.put(ell_d(sx, sy, 7, 5) < 1, E_GOLD[2], hint=1)               # shoulder sockets
        s.put(ell_d(sx, sy, 5, 3.4) < 1, E_FACE[0], hint=1)
        s.put(ell_d(sx, sy - 1.5, 5, 1.6) < 1, E_GOLD[0], hint=1)
    # the opening: dark down into the works, a red-gold glow coming up from them
    hole = eh < 0.86
    s.put(hole, E_FACE[0], hint=2)
    s.shade(hole, ('#c05818', 0.55 * smooth(1 - ell_d(hcx, hcy + 3, hrx * 0.7, hry * 0.5))))
    s.put((eh >= 0.86) & (eh < 1.0), E_GOLD[2], hint=2)                    # the collar's lip
    s.put((eh >= 0.86) & (eh < 0.93) & (Y < hcy), E_GOLD[4], hint=2)
    s.put((eh >= 1.0) & (eh < 1.12) & (Y > hcy), E_GOLD[1], hint=2)       # its front wall, in shadow
    s.put((eh >= 1.12) & (eh < 1.2) & (Y > hcy), E_FACE[0], hint=2)
    for k in range(16):                                                    # rivets round the lip
        t = k / 16 * 2 * math.pi
        s.put(ell_d(hcx + 0.93 * hrx * math.cos(t), hcy + 0.93 * hry * math.sin(t), 1.0, 0.8) < 1, E_GOLD[5], hint=2)
    # warm light falling on the face from the lamps, the centre dark
    s.shade(fl, ('#f0a040', 0.12 * smooth(1 - ell_d(34, FL + 20, 90, 30))))
    s.shade(fl, ('#f0a040', 0.12 * smooth(1 - ell_d(222, FL + 20, 90, 30))))
    s.floor = FL
    stage_light(s, 0.12, '#ffd890')
    return s


# =====================================================================
# clock_gears: the gear pit (art r29: it shared 'clock' with the escapement, 3/3 noticed)
# =====================================================================
def clock_gears():
    """Art r30 (3/3 still read it as the escapement's sibling, "the same brass gear wall"): no gears in the sky at
    all. The pit seen from a bridge: overhead only the dark and the chains and counterweights hanging into it, a
    girder across the top; the great wheels turn BELOW the bridge, so only their upper arcs rise past the rail, lit
    from the pit's own glow under them (warm, from below), meshing; underfoot iron grating, not plate."""
    s = Scene('clock_gears')
    FL = 108
    s.sky = [(0, '#060508'), (50, '#08070a'), (FL - 30, '#120c0a'), (FL - 1, '#2a1a10'), (FL, '#1a1410'), (223, '#100c0c')]
    # ---- overhead: a girder, chains and counterweights hanging down into the pit
    gird = (Y >= 6) & (Y < 14)
    s.put(gird, IRON[2], hint=0)
    s.put(gird & (Y < 7), IRON[4], hint=0)
    s.put(gird & (np.abs(((X + 4) % 16) - 8 - (Y - 6)) < 1.2), IRON[3], hint=0)       # its lattice
    for (x, y1, wt) in ((22, 58, 1), (64, 34, 0), (150, 46, 1), (196, 28, 0), (238, 64, 1)):
        ch = (np.abs(wrapdx(X, x)) < 1.0) & (Y >= 14) & (Y < y1)
        s.put(ch & ((Y // 3) % 2 == 0), IRON[4], hint=0)
        s.put(ch & ((Y // 3) % 2 == 1), IRON[2], hint=0)
        if wt:
            w = (np.abs(wrapdx(X, x)) < 6) & (Y >= y1) & (Y < y1 + 14)
            s.put(w, IRON[3], hint=0)
            s.put(w & (wrapdx(X, x) < -3), IRON[5], hint=0)
            s.put(w & (Y >= y1 + 12), IRON[1], hint=0)
        else:
            hk = ell_d(x, y1 + 3, 3, 3)
            s.put((hk < 1) & (hk > 0.5), IRON[5], hint=0)
    # ---- the pit's glow rising from under the bridge
    s.shade(Y < FL, ('#e07a28', 0.45 * smooth((Y - (FL - 56)) / 56)))
    # ---- the great wheels below: upper arcs past the rail, lit from below
    gear(s, 72, FL + 34, 92, 48, BRASS, spokes=10, depth=0, dark=0.78, hint=1, rim=8, spoke_w=3.5)
    gear(s, 214, FL + 8, 50, 26, BRASS, spokes=6, depth=0, dark=0.6, hint=1, rim=6, spoke_w=3)
    s.shade((Y < FL) & (Y > FL - 70), ('#ffb060', 0.16 * smooth((Y - (FL - 70)) / 70)))
    # ---- the bridge: rail posts and bar, then iron grating
    rail = (Y >= FL - 12) & (Y < FL - 9)
    s.put(rail, IRON[4], hint=1)
    s.put(rail & (Y < FL - 11), IRON[6], hint=1)
    for x in range(10, 256, 32):
        post = (np.abs(wrapdx(X, x)) < 2) & (Y >= FL - 14) & (Y < FL)
        s.put(post, IRON[3], hint=1)
        s.put(post & (wrapdx(X, x) < -0.5), IRON[5], hint=1)
    grate_floor(s, FL, IRON, ['#140a06', '#2a1408', '#4a220c', '#7a3a12', '#b0601c'], 842)   # art r32: grating over the glow
    s.put((Y >= FL) & (Y < FL + 3), IRON[4], hint=2)
    s.put((Y >= FL) & (Y < FL + 1), IRON[6], hint=2)
    s.shade((Y >= FL + 3) & (Y < FL + 8), 0.6)
    s.shade(Y >= FL, ('#e07a28', 0.10 * smooth(1 - ell_d(128, 150, 160, 30))))      # the glow through the grating
    s.floor = FL
    stage_light(s, 0.18, '#f0e4cc')
    return s


SCENES['clock'] = clock
SCENES['clock_gears'] = clock_gears
SCENES['clock_conduit'] = clock_conduit
SCENES['heart'] = heart
SCENES['clock_well'] = clock_well
