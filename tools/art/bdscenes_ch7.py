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


OAK = ['#24160e', '#3a2616', '#563a20', '#74522e', '#946c40', '#b48c58']        # the field's gate_ship deck


def meridian(quarter=False):
    """The Meridian's gun deck (towers r1, Ch7 art), as gate_meridian_1/top show her: oak planking
    aground in the held sea under the Gate's sea-glass hall. She lists to starboard: the bulwark
    runs down to the right. Guns run out at the ports, the mainmast and its shrouds on the left,
    caustic light from the glass over everything."""
    s = Scene('meridian_qd' if quarter else 'meridian')
    FL = 112
    s.sky = [(0, '#1a6a72'), (30, '#145a66'), (70, '#0e4452'), (FL - 1, '#0c3a46'),
             (FL, '#0c3a46'), (223, '#0c3a46')]
    # ---- far back: the hall's glass wall, pale ashlar piers between tall panes, held water at its foot
    far = Y < 58
    ph = 154 if quarter else 128                    # (Ch7 art r2) the quarterdeck sees the wall a half bay along
    pier = far & (np.abs(((X - ph) / 52) % 1 - 0.5) > 0.36)
    s.put(pier, ramp(np.clip(0.45 + (vnoise(12, 721) - .5) * .3, 0, 1), STONE), dith=0.5, hint=1)
    s.put(pier & ((np.floor((Y + 3) / 9) % 2 == 0) & (np.abs(((X - ph) / 52) % 1 - 0.5) > 0.47)), STONE[1], hint=1)
    s.put(pier & (((Y + 3) % 9) < 1), STONE[1], hint=1)
    pane = far & ~pier
    bars = pane & ((np.abs(((X - ph) / 9) % 1 - 0.5) > 0.42) | (np.abs(((Y + 2) / 14) % 1 - 0.5) > 0.45))
    s.put(bars, VERD[1], hint=0)
    # (Ch7 art r2) no two bays alike: one pane cracked through (a dark star of breaks, the sea pressing
    # darker behind), one silted half up and weed-grown, one dimmed by a slick of weed on the glass
    bay = np.floor((X - ph) / 52).astype(int)
    kinds = {-2: 'weed', -1: 'crack', 1: 'silt', 2: 'dim'} if not quarter else {-2: 'silt', 0: 'crack', 2: 'weed'}
    for b, kind in kinds.items():
        cx = ph + 52 * b + 26
        m = pane & (bay == b)
        if kind == 'crack':
            # (battle FX r5: the caption box, screen rows 1-4, covered a crack centred at y 30, so it
            # vanished every turn) the impact low in the pane, below the box
            cy = 47
            s.put(m & (ell_d(cx, cy, 5, 6) < 1), '#0a2a30', hint=0)
            rc = __import__('random').Random(cx)
            for a in range(0, 360, 51):
                px_, py_ = cx, cy
                pts = [(px_, py_)]
                for k in range(4):
                    ang = np.radians(a + rc.uniform(-25, 25))
                    px_ += 5 * np.cos(ang); py_ += 5 * np.sin(ang)
                    pts.append((px_, py_))
                s.put(m & line_mask(pts, 1, wrap=False), '#8ac8c0', hint=0)   # (art r3) not pure white
        elif kind == 'silt':
            sl = m & (Y > 40 + 3 * np.sin(X / 5))
            s.put(sl, ramp(np.clip((Y - 40) / 18, 0, 1), ['#3a5a4a', '#2a4436']), dith=0.5, hint=0)
        elif kind == 'weed':
            for k in range(-12, 13, 4):
                fr = m & (np.abs(X - cx - k - 2.5 * np.sin(Y / 5 + k)) < 1.3) & (Y > 18 + (k * 7) % 13)
                s.put(fr, '#2e6a3a' if k % 8 else '#4a8a46', hint=0)
        else:
            s.shade(m, ('#0a2a24', 0.35))
    for kx in (20, 70, 120, 176, 226):
        k = pane & (np.abs(X - kx - 3 * np.sin(Y / 8 + kx)) < 1.2) & (Y > 26 + (kx * 5) % 14) & (kx % 2 == 0)
        s.put(k, '#1e5a3a', hint=0)
    s.put((Y >= 58) & (Y < 61), STONE[0], hint=1)
    held = (Y >= 61) & (Y < FL)
    s.put(held, ramp(np.clip((Y - 61) / 50, 0, 1), ['#2a7680', '#1c5e6a', '#144c58']), dith=0.5, hint=1)
    s.put(held & (np.abs(np.sin(X / 7 + Y * 1.3)) > 0.985), '#4a9aa4', hint=1)
    # ---- the bulwark, listing: its cap runs from y 70 on the left to 84 on the right
    slope = 0.055
    capy = 77 + (X - 128) * slope
    bw = (Y >= capy) & (Y < FL)
    s.put(bw, ramp(np.clip(0.35 + (Y - capy) / 120 + (hash01(np.floor((Y - capy) / 5).astype(int) * 7 + np.floor(X / 40).astype(int), 722) - .5) * .2, 0, 1),
                   OAK[:5]), dith=0.4, hint=1)
    s.put(bw & (((Y - capy) % 5) < 1), OAK[0], hint=1)                         # strakes
    s.put((Y >= capy - 3) & (Y < capy), ramp(np.clip((Y - capy + 3) / 3, 0, 1), [OAK[5], OAK[4], OAK[2]]), hint=1)  # the rail cap
    s.put((Y >= capy) & (Y < capy + 1.5), OAK[0], hint=1)
    # gun ports with the guns run out: dark square, the barrel's rear and a carriage on the deck
    for gx in ((204, 250) if quarter else (96, 150, 204, 250)):
        gy = 77 + (gx - 128) * slope + 9
        port = (np.abs(X - gx) < 9) & (np.abs(Y - gy) < 7)
        s.put(port, '#06100e', hint=1)
        s.put(port & (np.abs(Y - gy + 7) < 1), OAK[4], hint=1)
        bar = (ell_d(gx, gy + 1, 6, 5) < 1)
        s.put(bar, ramp(np.clip(1 - ell_d(gx - 2, gy - 1, 6, 5), 0, 1), ['#101418', '#2a3038', '#4a525c', '#7a8490']), hint=1)
        car = (np.abs(X - gx) < 11) & (Y > gy + 5) & (Y < gy + 14)
        s.put(car & (Y < FL), ramp(np.clip((Y - gy - 5) / 9, 0, 1), [OAK[3], OAK[2], OAK[1]]), hint=1)
        s.put((ell_d(gx - 8, gy + 13, 3, 3) < 1) | (ell_d(gx + 8, gy + 13, 3, 3) < 1), OAK[0], hint=1)
    # ---- the mainmast on the left, iron hoops, shrouds to the rail
    MX = 230 if quarter else 46
    mast = np.abs(X - MX) < 8
    s.put(mast & (Y < FL + 4), ramp(np.clip(0.5 + (MX - X) / 16 * -0.8 + 0.3, 0, 1), OAK[1:]), dith=0.4, hint=1)
    s.put(mast & ((Y % 26) < 3), '#3a4048', hint=1)
    s.put(mast & ((Y % 26) == 0), '#7a8490', hint=1)
    for (x0, x1) in (((MX - 8, 150), (MX - 8, 176), (MX + 8, 254)) if quarter else ((MX + 8, 118), (MX + 8, 92), (MX - 8, 6), (MX + 8, 140))):
        y1 = 77 + (x1 - 128) * slope
        s.put(line_mask([(x0, 0), (x1, y1)], 1, wrap=False), '#3a2a1a', hint=1)
    s.put(line_mask([(0, 18), (256, 30)], 1, wrap=False), '#3a2a1a', hint=1)           # a stay across
    caustics(s, (Y < 61), 723, col='#a8f0e0', a=0.16)
    caustics(s, (Y >= 61) & (Y < FL), 728, col='#a8f0e0', a=0.08, scale=0.8)
    s.shade(bw, ('#2a8a88', 0.12))
    s.band(0, FL, depth=2)
    # ---- the deck: oak strakes across the view, butt joints, salt grey at the edges, caustics
    fl = Y >= FL
    p = persp(Y, FL)
    row = np.floor(np.sqrt(np.maximum(Y - FL, 0)) * 2.2)
    rf = np.sqrt(np.maximum(Y - FL, 0)) * 2.2 - row
    tone = 0.45 + (hash01(row.astype(int) * 13 + np.floor((X + row * 29) / (44 + 40 * p)).astype(int), 724) - .5) * .25
    s.put(fl, ramp(np.clip(tone + p * 0.2 + (vnoise((48, 6), 725, 2) - .5) * .15, 0, 1), OAK[1:]), dith=0.6, hint=2)
    s.put(fl & (rf < 0.1), OAK[0], hint=2)
    s.put(fl & (np.abs(((X + row * 29) % (44 + 40 * p)) - 0.5) < 0.6) & (rf >= 0.1), OAK[0], hint=2)
    s.put(fl & (hash01(X.astype(int) * 5 + Y.astype(int) * 77, 726) > 0.996) & (Y > FL + 20), '#9a9080', hint=2)   # salt
    s.shade(fl & (Y < FL + 5), ('#0c0806', 0.45 * (1 - (Y - FL) / 5)))
    caustics(s, fl, 727, col='#a8f0e0', a=0.07, scale=1.4)
    if quarter:
        # the quarterdeck: the great lamp in its brass cage above the wheel, upper left of the stage, lit
        LX, LY = 74, 52
        s.shade(np.ones((H, W), bool), ('#ffb050', 0.42 * smooth(np.clip(1 - np.hypot(X - LX, (Y - LY - 30) * 1.3) / 150, 0, 1))))
        post = (np.abs(X - LX) < 3) & (Y > LY + 22) & (Y < FL + 8)
        s.put(post, ramp(np.clip((X - LX + 3) / 6, 0, 1), ['#e0c46a', '#a88a3a', '#6a5420']), hint=1)
        glass = ell_d(LX, LY, 17, 22) < 1
        s.put(glass, ramp(np.clip(1 - ell_d(LX - 3, LY - 4, 17, 22), 0, 1), ['#d88a30', '#ffd070', '#fff4c0', '#ffffff']), dith=0.5, hint=1)
        cage = glass & ((np.abs(((X - LX) / 6) % 1 - 0.5) > 0.4) | (np.abs(((Y - LY) / 8) % 1 - 0.5) > 0.42))
        s.put(cage, '#a88a3a', hint=1)
        s.put((np.abs(ell_d(LX, LY, 17, 22) - 1) < 0.06), '#e0c46a', hint=1)
        s.put((np.abs(X - LX) < 14) & (np.abs(Y - (LY + 24)) < 2.5), ramp(np.clip((Y - LY - 21.5) / 5, 0, 1), ['#e0c46a', '#a88a3a', '#4a3a18']), hint=1)
        s.put((np.abs(X - LX) < 9) & (np.abs(Y - (LY - 23)) < 2), '#a88a3a', hint=1)
        # the wheel below it, rim and spokes, its pedestal on the deck
        WX, WY, WR = 120, 92, 15
        wd = np.hypot(X - WX, Y - WY)
        s.put((np.abs(wd - WR) < 1.8), OAK[4], hint=1)
        s.put((np.abs(wd - WR) < 0.8) & (Y < WY), OAK[5], hint=1)
        ang = np.arctan2(Y - WY, X - WX)
        spk = (wd < WR + 5) & (np.abs(((ang / (2 * np.pi) * 8) + 0.5) % 1 - 0.5) < 0.09 * 15 / np.maximum(wd, 1))
        s.put(spk & (wd > 3), OAK[3], hint=1)
        s.put(spk & (wd > WR + 1.5), OAK[5], hint=1)
        s.put(wd < 3.5, '#a88a3a', hint=1)
        s.put((np.abs(X - WX) < 6) & (Y > WY + 4) & (Y < FL + 10), ramp(np.clip((X - WX + 6) / 12, 0, 1), OAK[2:]), hint=1)
    # her own lamps: a warm glow from upper left over the deck and the bulwark (key light, style guide)
    s.shade(Y >= 61, ('#ffb860', 0.2 * smooth(np.clip(1 - np.hypot(X - 20, (Y - 70) * 1.6) / 220, 0, 1))))
    s.floor = FL
    stage_light(s, 0.12, '#ffe8c8')
    return s


def meridian_hold():
    """The Meridian's hold (art r3: the hold fought on the sluice hall): inside her hull, oak frames
    curving up out of the bilge into the deck beams overhead, planking between, a lantern hung from a
    beam throwing a warm pool, the bilge flooded aft (right) and black. No Gate windows."""
    s = Scene('meridian_hold')
    FL = 108
    s.sky = [(0, '#0c0806'), (223, '#0c0806')]
    up = Y < FL
    # the hull's inner face: strakes running fore and aft, darker toward the top and the edges
    strake = np.floor(Y / 7)
    tone = 0.32 + (hash01(strake.astype(int) * 11 + np.floor((X + strake * 37) / 60).astype(int), 741) - .5) * .18
    tone = tone - np.abs(X - 128) / 128 * 0.18 - (FL - Y) / FL * 0.12
    s.put(up, ramp(np.clip(tone, 0, 1), OAK[:5]), dith=0.5, hint=1)
    s.put(up & ((Y % 7) < 1), OAK[0], hint=1)
    # frames (ribs): heavy curved timbers every 46 px, bending in toward the top
    for fx in range(-20, 290, 46):
        bend = (FL - Y) ** 2 / 900.0 * (1 if fx < 128 else -1)
        rib = up & (np.abs(X - fx - bend) < 6)
        s.put(rib, ramp(np.clip(0.55 - (X - fx - bend) / 14 - (FL - Y) / FL * 0.2, 0, 1), OAK[:6]), dith=0.4, hint=1)
        s.put(up & (np.abs(X - fx - bend - 6) < 1), OAK[0], hint=1)
    # deck beams overhead: two dark bands across the top with knees
    for by in (8, 30):
        beam = (Y >= by) & (Y < by + 9)
        s.put(beam, ramp(np.clip((Y - by) / 9, 0, 1), [OAK[3], OAK[2], OAK[1], OAK[0]]), hint=1)
    # the lantern on its beam, upper left of the stage, and its warm light
    LX, LY = 96, 52
    s.put((np.abs(X - LX) < 1) & (Y >= 38) & (Y < LY - 8), '#2a2018', hint=1)
    glass = ell_d(LX, LY, 6, 8) < 1
    s.put(glass, ramp(np.clip(1 - ell_d(LX - 1, LY - 2, 6, 8), 0, 1), ['#c87a28', '#ffc860', '#fff0c0']), hint=1)
    s.put(glass & ((np.abs(X - LX) < 0.6) | (np.abs(Y - LY) < 0.6)), '#5a4020', hint=1)
    s.put((np.abs(X - LX) < 7) & (np.abs(Y - (LY - 9)) < 1.5), '#a88a3a', hint=1)
    s.shade(np.ones((H, W), bool), ('#ffa040', 0.38 * smooth(np.clip(1 - np.hypot(X - LX, (Y - LY - 40) * 1.2) / 170, 0, 1))))
    # the floor: deck planks of the orlop, the bilge flooded aft and black, a waterline on the frames
    fl = Y >= FL
    p = persp(Y, FL)
    row = np.floor(np.sqrt(np.maximum(Y - FL, 0)) * 2.2)
    rf = np.sqrt(np.maximum(Y - FL, 0)) * 2.2 - row
    tn = 0.4 + (hash01(row.astype(int) * 13 + np.floor((X + row * 29) / (44 + 40 * p)).astype(int), 744) - .5) * .22
    s.put(fl, ramp(np.clip(tn + p * 0.15, 0, 1), OAK[1:]), dith=0.6, hint=2)
    s.put(fl & (rf < 0.1), OAK[0], hint=2)
    wet = (X > 236 - (Y - FL) * 0.5) & (Y > FL - 10)
    s.put(wet, ramp(np.clip((Y - FL + 10) / 120, 0, 1), ['#0a1c20', '#0e262a', '#123036']), dith=0.4, hint=2)
    s.put(wet & (np.abs(np.sin(X / 6 + Y * 1.7)) > 0.97), '#3a5a58', hint=2)
    s.put(up & (np.abs(Y - (FL - 10)) < 1) & (X > 200), '#3a4a3a', hint=1)       # the tide line on the frames
    s.shade(fl & (Y < FL + 5), ('#0c0806', 0.45 * (1 - (Y - FL) / 5)))
    stage_light(s, 0.22, '#e0b070')
    s.band(0, FL, depth=2)
    s.floor = FL
    return s


SCENES['meridian'] = meridian
SCENES['meridian_qd'] = lambda: meridian(quarter=True)
SCENES['meridian_hold'] = meridian_hold
