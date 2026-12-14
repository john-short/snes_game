"""Painted battle backdrops for Chapter 7 (the Seabed Gate). Registered into
bdscenes.SCENES on import (backdrops.py imports this file).

seabed (towers r1 / Ch7 art): a sluice hall of the Gate as the field shows it
(tools/art/ts_tower_gate.py): pale blue-grey Clockwright ashlar, tall glass
panes holding back the sea (green-blue, kelp and a passing shoal, the light
from above), held water over pale silt on the floor (colour 0: the sky table
below the floor line is the water), a round slab platform with verdigris
rings, and caustic light drifting over stone and water.

gate_cave (gull_4, the drained deep of Gull Cave): no daylight mouth as the upper cave
has, only black-grey wet rock under a pale old tide line, weed below it, a cut
Clockwright arch at the back with the Gate's sea-green glow beyond, and the
drained pools in the floor (colour 0: the sky table below the floor line).
"""
import math

import numpy as np

from bdkit import *  # noqa: F401,F403
from bdscenes import SCENES, light_cone, stalactites  # noqa: F401
from bdscenes_ch6 import tower_room, skyarr

STONE = ['#1a2830', '#283a44', '#3a5058', '#52686e', '#6e8488', '#90a4a4']   # the field's gate palette 2
VERD = ['#1e3a34', '#3a6a5e', '#4e8a76', '#76ae96']


def caustics(s, mask, seed, col='#8ae0d0', a=0.22, scale=1.0):
    """The sea's light through the glass: a net of bright wavy lines (dithered), as the field's
    `caustic` map flag draws them with colour math."""
    n1 = np.sin(X / (9 * scale) + 2.2 * np.sin(Y / (13 * scale) + seed))
    n2 = np.sin(Y / (7 * scale) + 2.0 * np.sin(X / (11 * scale) + seed * 2))
    net = np.clip(1 - np.abs(n1 + n2) * 1.6, 0, 1)
    s.shade(mask & (net > 0.2), (col, a * net))


def seabed():
    s = Scene('seabed')
    FL = 104
    # above the floor line colour 0 is the sea behind the panes; below it the held water on the floor
    s.sky = [(0, '#1a6a72'), (24, '#145a66'), (56, '#0e4452'), (FL - 1, '#0a3440'),
             (FL, '#2a7680'), (124, '#1c5e6a'), (STAGE, '#144c58'), (223, '#103e4a')]
    wall, win, u, yy = tower_room(s, FL, STONE, '#182028', 701,
                                  windows=[(-0.62, 10, 86, 10), (0.0, 6, 88, 12), (0.62, 10, 86, 10)],
                                  light=(110, 30), course=12, stair=None, R=170)
    # ---- the sea behind the glass: the light from far above, kelp, a shoal passing
    for (uc, top, bot, hw) in ((-0.62, 10, 86, 10), (0.0, 6, 88, 12), (0.62, 10, 86, 10)):
        cx = 128 + 170 * math.sin(uc)
        light_cone(s, cx - 6, top, cx - 10, cx + 14, bot, '#b8f0e8', strength=0.45, seed=702 + int(cx))
    kelp = np.zeros((H, W), bool)
    for kx in (30, 44, 96, 150, 170, 214, 232):
        kelp |= win & (np.abs(X - kx - 3 * np.sin(Y / 9 + kx)) < 1.4) & (Y > 40 + (kx * 7) % 22)
    s.put(kelp, '#1e5a3a', hint=0)
    s.put(kelp & (np.sin(Y / 3 + X) > 0.6), '#3a8a54', hint=0)
    shoal = np.zeros((H, W), bool)
    rng = np.random.default_rng(703)
    for _ in range(16):
        fx, fy = rng.uniform(100, 160), rng.uniform(22, 46)
        shoal |= (ell_d(fx, fy, 2.6, 1.0) < 1) | ((np.abs(Y - fy) < 1 - np.abs(X - fx - 3)) & (X > fx + 2))
    s.put(shoal & win, '#0a2a34', hint=0)
    # glazing bars over the panes (brass, verdigrised)
    bars = win & ((np.abs(((X - 128) / 8) % 1 - 0.5) > 0.44) | (np.abs(((Y + 2) / 16) % 1 - 0.5) > 0.46))
    s.put(bars, VERD[1], hint=0)
    s.put(bars & ~np.roll(bars, 1, 1), VERD[3], hint=0)
    # ---- the wall: wet toward the foot, a tide line, verdigris streaks from the bars, caustics
    s.shade(wall & ~win, ('#2a8a88', 0.22 + 0.2 * smooth((Y - 50) / 50)))
    tide = wall & ~win & (np.abs(Y - (FL - 14) + 0.0011 * wrapdx(X, 128) ** 2 * 0) < 1)
    s.put(tide & (hash01(X.astype(int), 704) > 0.2), '#ccd6d8', hint=1)
    s.shade(wall & ~win & (Y > FL - 14), 0.72)
    streak = wall & ~win & (hash01(np.floor(X / 3).astype(int), 705) > 0.86) & (Y > 70) & (Y < FL - 14)
    s.shade(streak, (VERD[2], 0.35))
    caustics(s, wall & ~win, 706, col='#a8f0e0', a=0.3)
    # a sluice lever on the right: a verdigris post and handle
    LX = 226
    post = (np.abs(X - LX) < 2.5) & (Y > 70) & (Y < FL + 6)
    s.put(post, ramp(np.clip((X - LX + 2.5) / 5, 0, 1), [VERD[3], VERD[2], VERD[1], VERD[0]]), hint=2)
    s.put(line_mask([(LX, 74), (LX - 12, 62)], 2, wrap=False), '#a88a3a', hint=2)
    s.put(ell_d(LX - 13, 61, 3, 3) < 1, '#e0c46a', hint=2)
    # ---- the floor: held water (colour 0) over silt, a round slab platform with verdigris rings
    fl = Y >= FL
    p = persp(Y, FL)
    s.clear(fl)
    silt = fl & (vnoise((48, 8), 707, 3) > 0.62)
    s.put(silt, mix(skyarr(s), hexc('#6a8a80'), 0.35), dith=0.7, hint=2)
    cxp, cyp, rxp, ryp = 128, FL + 52, 150, 34
    e = ell_d(cxp, cyp, rxp, ryp)
    plat = fl & (e < 1)
    ring = np.floor(e * 4)
    ang = np.arctan2((Y - cyp) * rxp / ryp, X - cxp)
    sid = (ring * 37 + np.floor(ang / (np.pi / (6 + ring * 3)))).astype(int)
    tone = 0.3 + p * 0.3 + hash01(sid, 708) * 0.2 + (vnoise((32, 8), 709, 2) - 0.5) * 0.15
    s.put(plat, ramp(np.clip(tone, 0, 1), STONE), dith=0.4, hint=2)
    s.put(plat & (np.abs(e * 4 - np.round(e * 4)) < 0.06 + 0.04 * (1 - p)), '#182028', hint=2)
    for rr in (0.5, 0.98):
        s.put(plat & (np.abs(e - rr) < 0.018 + 0.02 * (1 - p)), VERD[2], hint=2)
    s.put(fl & (e >= 1) & (e < 1.06), '#ccd6d8', hint=2)                  # the wet lip
    s.shade(fl & (e >= 1.06) & (e < 1.2), 0.7)                            # its shadow on the water
    caustics(s, plat, 710, a=0.16, scale=1.3)
    # ripples on the open water
    rip = fl & (e >= 1.2) & (np.abs(np.sin(X / (5 + p * 14) + Y * 0.9 + 3 * vnoise((64, 8), 711, 2))) > 0.96)
    s.put(rip, '#5ab4be', hint=2)
    vignette(s, 0.3, cy=80) if 'vignette' in globals() else None
    s.floor = FL
    stage_light(s, 0.14, '#c8f0e8')
    return s


SCENES['seabed'] = seabed


def gate_cave():
    s = Scene('gate_cave')
    FL = 112
    s.sky = [(0, '#081418'), (60, '#0a1a20'), (FL - 1, '#06100e'),
             (FL, '#1a4a50'), (150, '#123a40'), (223, '#0c2a30')]          # the drained pools below
    fl_top = FL + 3 * wave(X, 41) + 2 * wave(X * 4 % W, 42)
    # the cut arch at the back: dressed stone round a dark way through, sea-green light beyond
    ax, ay, aw, ah = 128, 54, 26, 50
    inner = (np.abs(X - ax) < aw) & (Y > ay) & (Y < FL - 4) & ((Y > ay + aw) | (ell_d(ax, ay + aw, aw, aw) < 1))
    frame = (np.abs(X - ax) < aw + 7) & (Y > ay - 7) & (Y < FL - 2) & \
        ((Y > ay + aw) | (ell_d(ax, ay + aw, aw + 7, aw + 7) < 1)) & ~inner
    t = np.clip((Y - ay) / (FL - ay), 0, 1)
    s.put(inner, ramp(1 - t, ['#0a2a2c', '#145048', '#2a7a6a', '#5ab09a']), dith=0.7, hint=0)
    # wet rock walls and ceiling round it, weakly lit by that glow
    wall = (Y < fl_top + 4) & ~inner & ~frame
    l = relief(wall, 2, 26, 8, 0.9, (-0.5, -0.7))
    near = np.clip(1 - np.hypot(wrapdx(X, ax) * 0.75, (Y - 92)) / 150, 0, 1) ** 1.3
    tt = np.clip(l * 0.8 + near * 0.6 - 0.25, 0, 1)
    s.put(wall, ramp(tt, ['#040608', '#101416', '#1c2226', '#2c3438', '#44504e', '#6a8480']), dith=0.5, hint=1)
    # the old tide line high on the walls, weed hanging under it, wet below
    tide = 40 + 7 * wave(X, 43)
    s.put(wall & (np.abs(Y - tide) < 1.0) & (hash01(X.astype(int) // 5, 47) > 0.25), '#8e968c', hint=1)
    s.put(wall & (np.abs(Y - tide + 1) < 0.6) & (hash01(X.astype(int) // 3, 48) > 0.6), '#c8ccc0', hint=1)
    weed = wall & (Y > tide + 1) & (Y < tide + 6 + 5 * (hash01(X.astype(int) // 2, 44) > 0.6)) & \
        (hash01(X.astype(int), 45) > 0.45)
    s.put(weed, '#34482a', hint=1)
    s.put(weed & (hash01(X.astype(int) + Y.astype(int) * 7, 46) > 0.7), '#4a6236', hint=1)
    s.shade(wall & (Y > tide + 6), ('#1a4a50', 0.3 * np.clip((Y - tide) / 50, 0, 1)))
    # the arch's dressed stone, lit from the way through
    st = np.clip(1 - np.abs(X - ax) / (aw + 7), 0, 1)
    s.put(frame, ramp(np.clip(0.35 + 0.4 * st, 0, 1), ['#1c2024', '#30363c', '#464e54', '#5e666c', '#787f84']), dith=0.5, hint=1)
    joints = frame & ((((Y - ay) % 9) < 1) | ((np.abs(X - ax) - aw) % 7 < 0.8))
    s.put(joints, '#101214', hint=1)
    s.put(frame & ~np.roll(frame, 1, 1) & inner.any(), '#949a9c', hint=1)
    s.put(inner & (np.abs(X - ax) > aw - 2), '#3a7a6c', hint=0)
    sl = stalactites(s, lambda x: 4 + 8 * ridge(np.asarray(x, float), 14), 26, 15, None, maxlen=30)
    l2 = relief(sl, 16, 8, 2, 0.3, (-0.6, -0.8))
    s.put(sl & ~inner & ~frame, ramp(np.clip(l2 * 0.8, 0, 1), ['#040506', '#121416', '#2a2e32', '#4c5258']), hint=1)
    for xd in (40, 92, 200, 236):
        s.put((np.abs(wrapdx(X, xd)) < 0.6) & (Y > 36) & (Y < 39), '#8ab8b0', hint=1)
    s.band(0, FL, depth=2)
    # floor: drained black rock shelves, silt, pools holding the arch's green
    fl = Y >= fl_top
    p = persp(Y, FL)
    sh = (vnoise((64, 10), 17, 4) - 0.5) * 0.7
    s.put(fl, ramp(np.clip(0.5 - p * 0.3 + sh, 0, 1), ['#06080a', '#121416', '#1c1f22', '#2a2e32', '#4c5258']), dith=0.7, hint=2)
    v = vnoise((64, 10), 18, 3)
    lip = fl & (np.abs(v - 0.5) < 0.006 + p * 0.008)
    s.put(lip, '#3a4044', hint=2)
    s.put(fl & np.roll(lip, 1, 0) & ~lip, '#040506', hint=2)
    s.put(fl & (Y < fl_top + 1.5), '#4c5258', hint=2)
    sw = 16 + (Y - FL) * 1.0
    spill = fl & (np.abs(wrapdx(X, ax)) < sw)
    s.shade(spill, ('#5ab09a', 0.22 * (1 - p) * smooth(1 - np.abs(wrapdx(X, ax)) / sw) * 1.6))
    for (cx, cy, rx) in ((52, 136, 30), (226, 150, 22), (150, 196, 26)):
        sc = 0.5 + persp(cy, FL)
        dd = ell_d(cx, cy, rx, rx * 0.2 * sc) + (vnoise(8, cx) - 0.5) * 0.25
        s.put((dd < 1.15) & (dd >= 1), '#040506', hint=2)
        s.clear(dd < 1)
        s.put((dd < 0.9) & (np.abs(Y - cy) < 0.6) & (hash01(X.astype(int) // 2, cx) > 0.7), '#4a8c94', hint=2)
    s.floor = FL
    stage_light(s, 0.2, '#a8c8c0')
    return s


SCENES['gate_cave'] = gate_cave
