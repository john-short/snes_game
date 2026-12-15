#!/usr/bin/env python3
"""Painted battle backdrops for Chapter 6 (the five towers and their basins).

Same kit and rules as bdscenes.py (true colour, converted by bdkit). The five
tower scenes share one round-tower interior (`tower_room`): a curved masonry
wall seen from inside (courses bow, stones narrow toward the sides), a stair
spiralling up the wall, tall windows whose openings are left transparent so the
per-line colour-0 HDMA sky shows the weather outside, and a floor of curved
flagstone rings. Each tower then gets its own dressing. The five basin scenes
are the open sea floor seen from the sand-yacht's landing places.

Hardware notes (all per-line, no extra cost): heat shimmer = bdkit `wob` on
lines over lava and vents; driven cloud / fog / snow banks = `drift` classes;
the aurora ripples with `wob`; lava and meltwater cracks are transparent so the
colour-0 gradient (the sky table) shows through them as glow.

Registered into bdscenes.SCENES on import (backdrops.py imports this file).
"""
import math

from bdkit import *  # noqa: F401,F403
from bdscenes import (SCENES, clouds, cumulus, rock, rubble, stars, vignette, candle, light_cone,
                      stalactites, coral_head, sky_beam)

SKY0 = None


# =====================================================================
# Shared pieces
# =====================================================================
def only(s, mask, fn, *a, **k):
    """Run a painter but keep its result only inside mask."""
    rgb, op, dith, hint = s.rgb.copy(), s.op.copy(), s.dith.copy(), s.hint.copy()
    r = fn(s, *a, **k)
    keep = ~np.asarray(mask, bool)
    s.rgb[keep], s.op[keep], s.dith[keep], s.hint[keep] = rgb[keep], op[keep], dith[keep], hint[keep]
    return r


def skyarr(s):
    return np.repeat(s.sky_lines()[:, None, :], W, 1)


def tower_room(s, FL, cols, mortar, seed, windows=(), stair=(-1.25, 0.55, 104, 1), R=150, course=11, stone=0.16, hint=1,
               light=(96, 50), lamp_col='#ffd090', lamp_a=0.3):
    """The round tower seen from inside. Returns (wall mask, window mask, u, yy).
    windows: list of (u_centre, top, bottom, half_width_px) in tower angle
    (radians from the centre of view) and screen lines; their openings stay
    transparent so colour 0 (the sky table) is the weather outside."""
    dx = wrapdx(X, 128)
    u = np.arcsin(np.clip(dx / R, -0.995, 0.995))
    cosu = np.cos(u)
    bow = 0.0011 * dx ** 2                      # courses bow upward toward the sides
    yy = Y + bow
    wall = Y < FL
    # irregular courses (heights vary row to row) of stones of uneven length,
    # measured round the tower so they narrow toward the sides
    rng = np.random.default_rng(seed)
    edges = [-8.0]
    while edges[-1] < H + 60:
        edges.append(edges[-1] + course * rng.uniform(0.65, 1.35))
    edges = np.array(edges)
    row = np.clip(np.searchsorted(edges, yy, side='right') - 1, 0, len(edges) - 2)
    ch = (edges[row + 1] - edges[row])
    fy = yy - edges[row]
    sid = np.zeros((H, W), int)
    sf = np.zeros((H, W))
    sl = np.zeros((H, W))
    su = (u + 3) / stone
    for rr in range(len(edges) - 1):
        m = row == rr
        if not m.any():
            continue
        br = np.cumsum(rng.uniform(0.55, 1.6, 200)) - rng.uniform(0, 1.5)
        k = np.searchsorted(br, su[m])
        lo = br[np.maximum(k - 1, 0)]
        hi = br[np.minimum(k, len(br) - 1)]
        sid[m] = rr * 1000 + k
        sf[m] = su[m] - lo
        sl[m] = hi - su[m]
    tone = 0.25 + hash01(sid, seed + 1) * 0.35 + vnoise((32, 16), seed + 2, 3) * 0.3
    # roundness: the wall darkens as it turns away, lighter where the light falls
    lx, ly = light
    glow = smooth(1 - ell_d(lx, ly, 120, 90))
    # each stone is slightly domed: lighter toward its upper left
    dome = np.clip(0.5 - fy / ch * 0.6 + np.minimum(sf, 1.0) * 0.15, 0, 1) * 0.25
    t = np.clip(tone * (0.45 + 0.55 * cosu ** 2) + glow * 0.35 + dome - 0.18, 0, 1)
    s.put(wall, ramp(t, cols), dith=0.35, hint=hint)
    s.shade(wall & (fy < 1.2), (cols[-1], 0.22))
    s.shade(wall & (fy > ch - 2.6) & (fy <= ch - 1.2), 0.72)
    jw = 0.07 / np.maximum(cosu, 0.25)
    corner = (np.minimum(sf, sl) < jw * 2.2) & ((fy > ch - 2.6) | (fy < 1.6))      # rounded corners
    jm = wall & ((fy > ch - 1.2) | (sf < jw) | corner)
    s.put(jm, mortar, hint=hint)
    win = np.zeros((H, W), bool)
    for (uc, top, bot, hw) in windows:
        cx = 128 + R * math.sin(uc)
        w = hw * math.cos(uc)
        # a lancet: straight jambs, a pointed head
        ddx = np.abs(X - cx)
        head = top + w * 1.4
        op = (ddx < w) & (Y < bot) & ((Y >= head) | (np.hypot(ddx + w * 0.9, Y - head) < w * 1.9))
        rev = (ddx < w + 5 * math.cos(uc) + 2) & (Y < bot + 3) & \
            ((Y >= head - 3) | (np.hypot(ddx + w * 0.9, Y - head) < w * 1.9 + 4)) & ~op
        # the splayed reveal: lit on the far side, dark on the near side
        side = np.sign(X - cx) * -np.sign(math.sin(uc) or 1)
        s.put(rev & wall, ramp(np.clip(0.45 + 0.3 * side, 0, 1), cols), hint=hint)
        s.put(rev & wall & (Y >= bot) & (Y < bot + 3), cols[-1], hint=hint)            # sill
        s.clear(op)
        win |= op
    if stair:
        # a stair climbing the wall: a helix from u0 (foot, line y0) to u1.
        # dirn 1 climbs left to right, -1 right to left
        u0, u1, y0s, dirn = stair
        uu = u if dirn > 0 else -u
        sy = y0s - (uu - u0) * 52
        tread = wall & (Y > sy) & (Y < sy + 12) & (uu > u0) & (uu < u1)
        step = np.floor((uu - u0) / 0.085)
        sf2 = (uu - u0) / 0.085 - step
        ty = Y - sy
        s.put(tread, ramp(np.clip(0.75 - ty / 16 + (sf2 < 0.15) * -0.3, 0, 1), cols), hint=hint)
        s.put(tread & (ty < 1.5), cols[-1], hint=hint)
        s.put(tread & (sf2 < 0.07), mortar, hint=hint)
        s.shade(wall & (Y >= sy + 12) & (Y < sy + 18) & (uu > u0) & (uu < u1) & ~win, 0.6)
    return wall, win, u, yy


def ring_floor(s, FL, cols, mortar, seed, cy=230, rx_k=3.2, ring=12, hint=2, dith=0.4):
    """Curved flagstone rings round the tower's centre (behind the viewer):
    no straight grid anywhere on the floor."""
    p = persp(Y, FL)
    fl = (Y >= FL)
    dx = wrapdx(X, 128)
    r = np.hypot(dx / rx_k, (Y - cy))
    rg = np.floor(r / ring)
    rf = r / ring - rg
    ang = np.arctan2(Y - cy, dx / rx_k)
    na = 18 + rg * 3
    sa = ang / (2 * np.pi) * na + hash01(rg.astype(int), seed) * 3
    sid = (rg * 257 + np.floor(sa)).astype(int)
    saf = sa - np.floor(sa)
    tone = 0.25 + p * 0.35 + hash01(sid, seed + 1) * 0.25 + (vnoise((32, 8), seed + 2, 3) - 0.5) * 0.2
    s.put(fl, ramp(np.clip(tone, 0, 1), cols), dith=dith, hint=hint)
    s.put(fl & ((rf > 1 - 0.08 - (1 - p) * 0.1) | (saf < 0.04 + (1 - p) * 0.04)), mortar, hint=hint)
    s.shade(fl & (rf < 0.12), (cols[-1], 0.2))
    return fl, p


def fire_coral(s, x0, y0, ang, length, seed, cols, width=3.0, depth=0, mask=None, hint=1, spread=0.55):
    """A fan of fire coral from (x0, y0): thick lobed branches, dark at the
    root and hot at the tips, each branch shaded round with a dark outline."""
    rng = np.random.default_rng(seed)
    segs = []

    def grow(x, y, a, L, w, d):
        if L < 2.5 or d > 4:
            return
        nx, ny = x + math.cos(a) * L, y + math.sin(a) * L
        segs.append((x, y, nx, ny, w, d))
        n = 2 if d < 3 else rng.integers(1, 3)
        for k in range(n):
            da = (k - (n - 1) / 2) * spread * 2 + rng.uniform(-0.25, 0.25)
            grow(nx, ny, a + da, L * rng.uniform(0.6, 0.8), w * 0.78, d + 1)
    grow(x0, y0, ang, length, width, depth)
    shape = np.zeros((H, W), bool)
    heat = np.zeros((H, W))
    for (x, y, nx, ny, w, d) in segs:
        L = math.hypot(nx - x, ny - y) or 1
        t = np.clip(((X - x) * (nx - x) + (Y - y) * (ny - y)) / (L * L), 0, 1)
        dd = np.hypot(wrapdx(X, x + (nx - x) * t), Y - (y + (ny - y) * t))
        r = w * (1 - 0.25 * t)
        m = dd < r
        shape |= m
        heat = np.where(m, np.maximum(heat, (d + t) / 5 + (1 - dd / r) * 0.25), heat)
        if d >= 2:                                         # knobbly lobes at the tips
            lob = ell_d(nx, ny, w * 1.25, w * 1.1) < 1
            shape |= lob
            heat = np.where(lob, np.maximum(heat, (d + 1) / 5 + 0.1), heat)
    if mask is not None:
        shape &= mask
    lit = shape & ~np.roll(shape, 1, 1) | shape & ~np.roll(shape, 1, 0)
    s.put(shape, ramp(np.clip(heat * 0.85, 0, 1), cols), hint=hint)
    s.shade(lit, (cols[-1], 0.5))
    edge = shape & ~(np.roll(shape, -1, 0) & np.roll(shape, -1, 1))
    s.put(edge & ~lit, cols[0], hint=hint)
    pol = shape & (hash01(X.astype(int) * 17 + Y.astype(int) * 331, seed) > 0.93) & (heat > 0.5)
    s.put(pol, cols[-1], hint=hint)
    return shape


def steam(s, cx, base, h, w, seed, col='#e8e0d8', a=0.55, hint=0, lean=0.0):
    """A plume of steam: soft puffs that widen as they rise (blended on top)."""
    r = np.random.default_rng(seed)
    m = np.zeros((H, W))
    for k in range(9):
        t = k / 8
        px = cx + math.sin(t * 3 + seed) * w * 0.6 * t + r.uniform(-2, 2) + lean * h * t * t
        py = base - t * h
        pr = w * (0.35 + t * 0.8)
        m = np.maximum(m, smooth(1 - ell_d(px, py, pr, pr * 0.8)) * (1 - t * 0.6))
    m = m * (0.6 + 0.4 * vnoise(8, seed, 2))
    base_rgb = np.where(s.op[..., None], s.rgb, skyarr(s))
    sel = m > 0.08
    s.put(sel, mix(base_rgb, hexc(col), np.clip(m * a * 1.6, 0, a)), dith=0.8, hint=hint)
    return sel


def plume(s, cx, base, h, w, seed, cols, lean=0.0, hint=0):
    """A solid smoke column: billows widening as they rise and lean with the
    wind, shaded as volumes (cols dark..light, lit from the upper left)."""
    r = np.random.default_rng(seed)
    m = np.zeros((H, W), bool)
    for k in range(14):
        t = k / 13
        px = cx + lean * h * t * t + r.uniform(-1.5, 1.5) * (1 + t * 3)
        py = base - t * h
        pr = w * (0.25 + t * 0.9) * r.uniform(0.8, 1.15)
        m |= ell_d(px, py, pr * 1.2, pr * 0.85) < 1
    m &= Y <= base
    l = relief(m, seed, 8, 3, 0.35, (-0.6, -0.8))
    s.put(m, ramp(np.clip(l, 0, 1), cols), dith=0.3, hint=hint)
    return m


def lava_ribbon(s, pts, width, seed, hot=('#fff4a0', '#ffb030', '#e85010', '#801808'), crust='#1a0e0c',
                mask=None, hint=2, clear_core=False):
    """A lava channel along a curve: glowing core, cooling crust plates that
    drift on it, dark banks. With clear_core the hottest line stays
    transparent so the sky table's colour 0 glows through it."""
    m = np.zeros((H, W), bool)
    core = np.zeros((H, W))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / (L * L), 0, 1)
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        wy = width * (0.4 + 0.6 * (y0 + (y1 - y0) * t - 90) / 70)
        d = np.hypot(X - px, (Y - py) * 2.2) / np.maximum(wy, 1)
        core = np.maximum(core, 1 - d)
    if mask is not None:
        core = np.where(mask, core, 0)
    m = core > 0
    n = vnoise(6, seed, 3)
    plates = m & (n > 0.55) & (core < 0.8)
    s.put(m, ramp(np.clip(core * 1.3 + (n - 0.5) * 0.4, 0, 1), list(hot)[::-1]), dith=0.5, hint=hint)
    s.put(plates, crust, hint=hint)
    s.put(plates & (n < 0.58), '#4a2018', hint=hint)
    bank = (core <= 0) & (np.roll(core, 2, 0) > 0)
    s.shade(bank, 0.5)
    glow = blur(m.astype(float), 6)
    s.shade(~m & (glow > 0.02) & s.op, (hot[1], np.clip(glow * 1.5, 0, 0.55)))
    if clear_core:
        s.clear(core > 0.88)
    return m


# =====================================================================
# The Skerry Light: the Varrin reef tower, grown over with fire coral
# =====================================================================
def skerry():
    """Inside the Skerry Light: black basalt courses sweating heat, fire coral
    grown in fans over the wall where the shard was taken, a lava channel
    breaking through the floor rings, and through the lancets a smoke-red
    evening over the Skerries. Heat shimmer (wobble) above the channel."""
    s = Scene('skerry')
    FL = 108
    s.sky = [(0, '#3a0c10'), (24, '#7a1c14'), (52, '#c8441c'), (72, '#f08a34'), (88, '#ffc060'),
             (FL - 1, '#ffd890'),
             # below the floor line colour 0 is the lava's hottest core
             (FL, '#ff9a30'), (130, '#ffc050'), (STAGE, '#fff0a0'), (223, '#fff0a0')]
    BAS = ['#0a0808', '#161214', '#221c1e', '#30282a', '#423838', '#5a4c48']
    wall, win, u, yy = tower_room(s, FL, BAS, '#060404', 601,
                                  windows=[(-0.62, 18, 70, 9), (0.22, 12, 66, 10), (0.98, 22, 74, 8)],
                                  light=(150, 80))
    # beyond the windows: a far volcanic skerry under smoke, a vent glowing on its flank
    crest = 50 + 12 * ridge(X, 603, sharp=0.6)
    isle = win & (Y > crest)
    s.put(isle, ramp(np.clip((Y - crest) / 18, 0, 1), ['#3a1410', '#1a0a0a']), hint=0)
    s.put(win & (np.abs(Y - crest) < 1.0), '#ff8a30', hint=0)
    smoke = win & (vnoise((32, 12), 602, 4) * smooth((Y - 8) / 30) > 0.42) & (Y < crest)
    s.put(smoke, ramp(np.clip((Y - 10) / 50, 0, 1), ['#4a1610', '#8a3018', '#d06424']), dith=0.7, hint=0)
    # the wall sweats heat: warm light from below, strongest near the floor
    heat = smooth((Y - 40) / (FL - 40))
    s.shade(wall & ~win, ('#ff6a20', 0.28 * heat))
    # fire coral grown over the wall in fans (left and right of the centre lancet)
    CC = ['#2a0806', '#6a1410', '#a82c12', '#e05a1c', '#f89038', '#ffc860']
    fire_coral(s, 34, FL - 1, -1.8, 20, 604, CC, width=5, mask=wall & ~win)
    fire_coral(s, 62, FL - 1, -1.3, 16, 605, CC, width=4, mask=wall & ~win)
    fire_coral(s, 200, FL - 1, -1.6, 22, 606, CC, width=5.5, mask=wall & ~win)
    fire_coral(s, 238, FL - 1, -2.1, 14, 607, CC, width=4, mask=wall & ~win)
    fire_coral(s, 150, 0, 1.3, 12, 608, CC, width=3.5, mask=wall & ~win, spread=0.7)
    fire_coral(s, 108, 0, 1.9, 10, 614, CC, width=3, mask=wall & ~win, spread=0.7)
    # the empty lamp bracket over the centre window, coral crusting it
    br = line_mask([(140, 8), (148, 4), (162, 4), (170, 8)], 2, wrap=False)
    s.put(br, '#6a5a50', hint=1)
    s.band(0, 100, depth=0)
    s.band(56, 100, wob=1, wobf=3)            # heat shimmer over the channel
    # floor: basalt rings, a lava channel breaking through, steam vents
    fl, p = ring_floor(s, FL, ['#0c0808', '#1a1414', '#2a2220', '#3a302c', '#4e423a'], '#060404', 609)
    lava_ribbon(s, [(-10, 120), (40, 116), (90, 122), (140, 117), (200, 126), (266, 120)], 13, 610,
                mask=fl, clear_core=True)
    for (vx, vy, sd) in ((22, 134, 611), (232, 112, 612), (118, 112, 613)):
        s.put(ell_d(vx, vy, 5 + (vy - FL) / 8, 2 + (vy - FL) / 20) < 1, '#060404', hint=2)
        s.put((ell_d(vx, vy, 5 + (vy - FL) / 8, 2 + (vy - FL) / 20) < 1) & (Y > vy), '#c03a14', hint=2)
    for (vx, vy, sd) in ((22, 134, 611), (232, 112, 612)):
        steam(s, vx, vy - 2, 40, 7, sd, col='#f0d8c8', a=0.5)
    # floor glows from the lava
    s.shade(fl, ('#ff7020', 0.22 * smooth(1 - np.abs(Y - 120) / 30)))
    vignette(s, 0.35, cx=128, cy=80, rx=200, ry=140)
    s.floor = FL
    s.calm_k = 0.6
    stage_light(s, 0.1, '#ffb070')
    return s


SCENES['skerry'] = skerry


# =====================================================================
# Gale Rock Station: the Admiralty signal tower in a storm
# =====================================================================
def gale():
    """Inside Gale Rock Station: dressed grey granite with whitewash flaking
    off, Admiralty signal flags strung across the wall, a brass telescope on
    its tripod, and in the tall windows the squall: slate cloud, rain streaks
    and a fork of lightning standing on the sea floor."""
    s = Scene('gale')
    FL = 110
    s.sky = [(0, '#101a30'), (30, '#24385a'), (60, '#4a6a90'), (84, '#8aa8c8'), (FL - 1, '#c8d8e8'),
             (FL, '#2a3038'), (223, '#1a1e24')]
    GR = ['#1a1e24', '#2a3038', '#3c444e', '#525c66', '#6e7882', '#8e98a0']
    wall, win, u, yy = tower_room(s, FL, GR, '#101418', 621,
                                  # (art r3: one drum for four towers) Gale Rock's top is an open storm loggia:
                                  # four wide arches round the drum, the weather pouring through them
                                  windows=[(-1.02, 14, 92, 19), (-0.36, 8, 92, 23), (0.36, 8, 92, 23), (1.02, 14, 92, 19)],
                                  light=(128, 40), course=10, stair=(-1.3, -0.2, 106, -1))
    # whitewash: pale patches flaking from the granite, thicker up high
    ww = wall & ~win & (vnoise((16, 8), 622, 4) > 0.56 + Y / 300)
    s.shade(ww, ('#c8ccc8', 0.22))
    s.shade(ww & ~np.roll(ww, -1, 0), 0.75)
    # storm outside: heavy cloud, a far ridge with a wreck's mast, rain
    cl = vnoise((48, 14), 623, 5)
    cloud = win & (cl > 0.48 - (Y / 300))
    s.put(cloud, ramp(np.clip((cl - 0.4) * 2.4 + (Y - 40) / 160, 0, 1), ['#06080e', '#141c2a', '#2a3a58', '#6a86b0']),
          dith=0.7, hint=0)
    ridge_y = 70 + 6 * ridge(X, 624, sharp=0.4)
    s.put(win & (Y > ridge_y), ramp(np.clip((Y - ridge_y) / 12, 0, 1), ['#2a3240', '#161a22']), hint=0)
    s.put(win & line_mask([(160, 72), (162, 52)], 1) , '#161a22', hint=0)            # wreck mast
    s.put(win & line_mask([(156, 58), (168, 60)], 1), '#161a22', hint=0)
    # lightning in the centre window: a jagged fork with a glow
    rng = np.random.default_rng(625)
    pts = [(120, 14)]
    while pts[-1][1] < 72:
        x, y = pts[-1]
        pts.append((x + rng.uniform(-5, 5), y + rng.uniform(4, 9)))
    bolt = line_mask(pts, 1, wrap=False)
    br = [pts[3]]
    for k in range(4):
        x, y = br[-1]
        br.append((x + rng.uniform(1, 6), y + rng.uniform(3, 7)))
    bolt |= line_mask(br, 1, wrap=False)
    glow = blur(bolt.astype(float), 5)
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.put(win & (glow > 0.02), mix(base, hexc('#c8d8ff'), np.clip(glow * 4, 0, 0.6)), dith=0.7, hint=0)
    s.put(win & bolt, '#ffffff', hint=0)
    rain = win & ((((X * 2 + Y).astype(int)) % 11) == 0) & (hash01((X * 2 + Y).astype(int) // 11 * 31 + Y.astype(int) // 6, 626) > 0.45)
    s.put(rain, '#8a9ab0', hint=0)
    # rain running down the inside of the reveal: wet streaks under each window
    wet = wall & ~win & (blur(win.astype(float), 3) > 0.02) & (vnoise((4, 32), 627, 2) > 0.55)
    s.shade(wet, 0.7)
    # signal flags strung on a line across the wall, sagging between hooks
    FLAG = ['#c82a20', '#e8d040', '#2a4ea0', '#f0f0e8', '#1a1a20']
    for (xa, xb, ya, sd) in ((14, 98, 30, 628), (156, 244, 30, 629)):
        n = 7
        pts = [(xa + (xb - xa) * k / 20, ya + 8 * math.sin(math.pi * k / 20)) for k in range(21)]
        s.put(line_mask(pts, 1, wrap=False) & ~win, '#2a2420', hint=1)
        r2 = np.random.default_rng(sd)
        for k in range(n):
            fx = xa + (xb - xa) * (k + 0.5) / n
            fy = ya + 8 * math.sin(math.pi * (k + 0.5) / n) + 1
            c1, c2 = r2.choice(5, 2, replace=False)
            fm = poly_mask([(fx - 4, fy), (fx + 4, fy), (fx + 3, fy + 9), (fx - 3, fy + 10)], wrap=False) & ~win
            s.put(fm, FLAG[c1], hint=1)
            s.put(fm & ((X - fx + (Y - fy) * 0.3) > 0), FLAG[c2], hint=1)        # diagonal halves
            s.shade(fm & (np.abs(X - fx + (Y - fy) * 0.2) < 1), 0.8)             # a fold
    # brass telescope on a tripod, aimed at the right window
    TX, TY = 214, FL + 4
    for lx in (-9, 0, 8):
        s.put(line_mask([(TX, TY - 30), (TX + lx, TY + (6 if lx == 0 else 0))], 1, wrap=False), '#3a2a1a', hint=2)
    tube = line_mask([(TX - 16, TY - 26), (TX + 14, TY - 38)], 4, wrap=False)
    s.put(tube, '#b88a3a', hint=2)
    s.put(tube & ~np.roll(tube, 1, 0), '#f0d080', hint=2)
    s.put(tube & ~np.roll(tube, -1, 0), '#5a3a1a', hint=2)
    s.put(ell_d(TX + 14, TY - 38, 2, 3) < 1, '#3a2a1a', hint=2)
    # floor: granite rings, a brass compass inlay, puddles from the broken pane
    fl, p = ring_floor(s, FL, ['#14181c', '#222830', '#323a42', '#46505a', '#5c6670'], '#0c0e12', 630)
    e = ell_d(110, 136, 44, 9)
    s.put(fl & (np.abs(e - 1) < 0.07), '#a8803a', hint=2)
    s.put(fl & (np.abs(e - 0.8) < 0.06), '#7a5a2a', hint=2)
    ang = np.arctan2((Y - 136) * 44 / 9, X - 110)
    tick = (np.abs(((ang / (2 * np.pi) * 16) % 1) - 0.5) > 0.42) & (e > 0.8) & (e < 1)
    s.put(fl & tick, '#c89a48', hint=2)
    s.put(fl & (e < 0.8) & (np.abs(np.sin(ang * 2)) < 0.08 * (0.8 - e) * 6), '#c89a48', hint=2)
    for (px, py, rx) in ((60, 124, 16), (170, 144, 22)):
        d = ell_d(px, py, rx, rx * 0.18) + (vnoise(6, px, 2) - 0.5) * 0.4
        s.clear(fl & (d < 1))                       # colour 0 below the floor line: the dark sky, mirrored
    # cold light from the windows on the floor
    for uc in (-0.75, 0.0, 0.75):
        cx = 128 + 150 * math.sin(uc)
        s.shade(fl & (ell_d(cx, FL + 14, 26, 10) < 1), ('#a8b8d0', 0.25 * smooth(1 - ell_d(cx, FL + 14, 26, 10))))
    vignette(s, 0.3)
    s.floor = FL
    stage_light(s, 0.1, '#b8c8e0')
    return s


SCENES['gale'] = gale


def reeds(s, x0, x1, base, n, seed, cols, hmax=26, mask=None, hint=2):
    """A clump of reeds and bulrushes: thin curved blades, a few seed heads."""
    rng = np.random.default_rng(seed)
    m_all = np.zeros((H, W), bool)
    for k in range(n):
        x = rng.uniform(x0, x1)
        h = rng.uniform(0.4, 1.0) * hmax
        lean = rng.uniform(-0.5, 0.5)
        pts = [(x + lean * h * (t / 4) ** 2, base - h * t / 4) for t in range(5)]
        m = line_mask(pts, 1, wrap=True)
        if mask is not None:
            m &= mask
        s.put(m, cols[rng.integers(0, len(cols) - 1)], hint=hint)
        m_all |= m
        if rng.random() < 0.3:
            hx, hy = pts[-1]
            s.put(ell_d(hx, hy + 2, 1.2, 3) < 1, '#3a2414', hint=hint)
    return m_all


# =====================================================================
# Mire Light: the Tidewives' shrine tower over the Sump
# =====================================================================
def mire():
    """Inside Mire Light: green-black stone furred with moss and rotting kelp,
    the Tidewives' offerings (shell strings, reed dolls, votive lamps burning
    low and green) on the wall, a fog lying in the room, and a boardwalk ring
    over black bog water that holds the room's reflection."""
    s = Scene('mire')
    FL = 106
    s.sky = [(0, '#0a120e'), (40, '#18261c'), (80, '#2c4030'), (FL - 1, '#4a6248'),
             # below the floor line colour 0 is the bog water: dark, a green sheen near the far edge
             (FL, '#5a7058'), (118, '#2e4032'), (140, '#18241a'), (223, '#0e1610')]
    ST = ['#10140f', '#1e241c', '#2e3428', '#40463a', '#565c4c', '#727862']
    wall, win, u, yy = tower_room(s, FL, ST, '#060a08', 641,
                                  windows=[(-0.45, 22, 76, 7), (0.55, 18, 72, 7)],
                                  light=(128, 70), course=12, stair=(-1.3, -0.3, 102, 1))
    # (art r3) the Mire tower is half fallen in: its upper courses are gone in a ragged break, the fog
    # standing where the wall was, a broken beam end and the stumps of the floor joists against it
    brk = 30 + 22 * ridge(X, 649, sharp=0.6) + 12 * np.sin(X / 47 + 1.3)
    s.clear(wall & (Y < brk))
    s.put(wall & (Y >= brk) & (Y < brk + 2), ST[4], hint=1)
    s.put(wall & (Y >= brk + 2) & (Y < brk + 4), ST[1], hint=1)
    for (bx, by, ex, ey) in ((36, 46, 76, 30), (176, 40, 214, 52), (120, 34, 150, 22)):
        s.put(line_mask([(bx, by), (ex, ey)], 3, wrap=False) & (Y < brk + 4), '#2a2418', hint=1)
        s.put(line_mask([(bx, by - 1), (ex, ey - 1)], 1, wrap=False) & (Y < brk + 4), '#4a4030', hint=1)
    # outside: fog over the Sump, a dead tree
    s.put(win & (Y > 60 + 4 * ridge(X, 642)), '#2a3a2c', hint=0)
    s.put(win & line_mask([(104, 76), (102, 44), (96, 36)], 1) , '#141c14', hint=0)
    s.put(win & line_mask([(102, 52), (110, 44)], 1), '#141c14', hint=0)
    # moss on every ledge and kelp-rot hanging in rags
    moss = wall & ~win & (vnoise((16, 6), 643, 4) > 0.55)
    s.shade(moss, ('#5a7a32', 0.3))
    s.shade(moss & ~np.roll(moss, -1, 0), ('#8aa848', 0.4))
    rng = np.random.default_rng(644)
    for k in range(18):
        kx = rng.uniform(0, 256)
        ky = rng.uniform(0, 40)
        L = rng.uniform(10, 30)
        pts = [(kx + math.sin(t * 1.3 + k) * 1.5, ky + L * t / 6) for t in range(7)]
        m = line_mask(pts, 2, wrap=True) & wall & ~win
        s.put(m, '#2a3418', hint=1)
        s.put(m & ~np.roll(m, 1, 1), '#4a5a26', hint=1)
    # offerings: shell strings hung in loops, reed dolls, votive lamps
    for (xa, xb, ya) in ((12, 70, 40), (150, 206, 36), (214, 250, 46)):
        pts = [(xa + (xb - xa) * k / 16, ya + 10 * math.sin(math.pi * k / 16)) for k in range(17)]
        s.put(line_mask(pts, 1, wrap=False) & ~win, '#6a5a3a', hint=1)
        for k in range(1, 16, 2):
            x, y = pts[k]
            s.put((ell_d(x, y + 2, 1.6, 1.4) < 1) & ~win, '#d8ccb0', hint=1)
            s.put((ell_d(x - 0.5, y + 1.5, 0.6, 0.6) < 1) & ~win, '#f8f0e0', hint=1)
    for (dx_, dy_) in ((86, 58), (176, 62)):                # reed dolls in niches
        niche = (ell_d(dx_, dy_ - 6, 7, 10) < 1) & (Y < dy_ + 4) & wall & ~win
        s.put(niche, '#060a08', hint=1)
        body = poly_mask([(dx_ - 2, dy_ - 10), (dx_ + 2, dy_ - 10), (dx_ + 4, dy_ + 2), (dx_ - 4, dy_ + 2)], wrap=False)
        s.put(body & niche, ramp(np.clip((X - dx_ + 4) / 8, 0, 1), ['#b8a060', '#8a7444', '#5a4a2a']), hint=1)
        s.put(body & niche & (np.abs(Y - dy_ + 4) < 0.6), '#4a1a14', hint=1)            # a red binding
        s.put(ell_d(dx_, dy_ - 12, 2.2, 2.2) < 1, '#a8965a', hint=1)
        s.put(line_mask([(dx_ - 5, dy_ - 6), (dx_ + 5, dy_ - 6)], 1, wrap=False) & niche, '#8a7a4a', hint=1)
    # votive lamps on a ledge, burning low with a green flame
    for x in (30, 48, 120, 140, 200, 232):
        y = FL - 6 + (abs(x - 128) / 40)
        s.shade(ell_d(x, y - 6, 18, 14) < 1, ('#7ac860', 0.22 * smooth(1 - ell_d(x, y - 6, 18, 14))))
        s.put(ell_d(x, y, 3, 1.6) < 1, '#3a2a1a', hint=1)
        s.put(ell_d(x, y - 3, 1, 2) < 1, '#c8f0a0', hint=1)
        s.put(ell_d(x, y - 2.5, 0.6, 1) < 1, '#ffffff', hint=1)
    # fog lying in the room: a pale band over the lower wall, soft-edged and uneven
    fog = smooth(1 - np.abs(Y - 92) / 22) * (0.5 + 0.5 * vnoise((64, 8), 645, 3))
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.put((fog > 0.12) & (Y < FL), mix(base, hexc('#a8c0a0'), np.clip(fog * 0.6, 0, 0.55)), dith=0.8, hint=0)
    # floor: black bog water (transparent: colour 0) with a boardwalk ring of planks
    fl = Y >= FL
    s.clear(fl)
    dx = wrapdx(X, 128)
    r = np.hypot(dx / 3.0, (Y - 250) * 1.0)
    walk = fl & (r > 100) & (r < 136) & (Y < STAGE + 2)
    ang = np.arctan2(Y - 250, dx / 3.0)
    pid = np.floor(ang * 70).astype(int)
    pf = ang * 70 - np.floor(ang * 70)
    pl = ramp(np.clip(0.3 + hash01(pid, 646) * 0.4 + (vnoise((32, 4), 647, 3) - 0.5) * 0.3, 0, 1),
              ['#1a140c', '#2e2416', '#443622', '#5a4a30', '#726040'])
    s.put(walk, pl, dith=0.3, hint=2)
    s.put(walk & (pf < 0.12), '#0e0a06', hint=2)
    s.put(walk & ((np.abs(r - 101) < 1) | (np.abs(r - 135) < 1)), '#0e0a06', hint=2)
    s.shade(walk & (np.abs(r - 118) < 1), 0.8)
    # posts where the walk meets the water, reeds in the water
    for a in np.linspace(-2.4, -0.75, 9):
        for rr in (100, 136):
            px, py = 128 + math.cos(a) * rr * 3.0, 250 + math.sin(a) * rr
            if FL < py < STAGE:
                post = (np.abs(X - px) < 1.6) & (Y > py - 5) & (Y < py + 3)
                s.put(post, '#2a2014', hint=2)
                s.put(post & (X < px), '#4a3a24', hint=2)
    water = fl & ~walk
    reeds(s, 0, 60, FL + 6, 30, 648, ['#1e2a14', '#2e3e1c', '#46582a', '#6a7a3a'], hmax=20, mask=~walk)
    reeds(s, 196, 256, FL + 8, 30, 649, ['#1e2a14', '#2e3e1c', '#46582a', '#6a7a3a'], hmax=20, mask=~walk)
    # the room in the water: lamps reflected as broken green streaks, ripples
    for x in (30, 48, 120, 140, 200, 232):
        rf = water & (np.abs(X - x) < 1.5 + (Y - FL) / 20) & (Y > FL + 2) & (Y < FL + 16) & ((Y.astype(int) % 3) != 0)
        s.put(rf, '#6ab058', hint=2)
    rip = water & (np.abs(np.sin(X / 9 + Y * 0.9 + vnoise((32, 4), 650, 2) * 8)) < 0.06) & (hash01(Y.astype(int), 651) > 0.4)
    s.put(rip, '#2e4232', hint=2)
    vignette(s, 0.4)
    s.floor = FL
    stage_light(s, 0.12, '#b8d8a8')
    return s


SCENES['mire'] = mire


# =====================================================================
# The Veil Lantern: the Academy's glass dome
# =====================================================================
def lantern():
    """Under the Veil Lantern's dome: iron ribs curving up to an oculus, glass
    panes (open to the night sky, some cracked by the frigate's shot), pale
    Academy limestone below, brass mirrors on swivel stands that route the
    lamp's beams, and the Index Engine's dead cables climbing the wall."""
    s = Scene('lantern')
    FL = 112
    SPR = 64                         # the dome springs from this line
    s.sky = [(0, '#060818'), (30, '#0e1430'), (SPR, '#1e2a50'), (FL - 1, '#2a3660'),
             (FL, '#3a4668'), (130, '#262e48'), (223, '#141a2c')]
    LIME = ['#24222e', '#3e3c4c', '#5e5c70', '#82808e', '#a8a6b2', '#cac8d0']      # (towers r1: the field's white marble)
    wall, win, u, yy = tower_room(s, FL, LIME, '#1a1612', 661, windows=(), stair=(-1.25, -0.4, 108, 1),
                                  light=(128, 30), course=13, R=170)
    # the dome: everything above the springing line is glass between iron ribs
    dx = wrapdx(X, 128)
    spring = SPR - 0.0011 * dx ** 2             # the springing line bows up at the sides like the courses
    dome = (Y < spring) & (Y < FL)
    s.clear(dome)
    st = stars(s, dome, 662, density=0.01)
    # ribs: meridians converging on the oculus at (128, -40); rings of glazing bars
    oy = -70                       # the oculus, above the screen
    f = np.clip((Y - oy) / (SPR - oy), 0.05, 1) ** 0.55          # meridians curve in toward the oculus
    ang = np.arcsin(np.clip(dx / f / 170, -0.995, 0.995))
    ang = np.where(np.abs(dx / f) < 170, ang, np.sign(dx) * 1.6)
    rib = dome & (np.abs(((ang / 0.13) % 1) - 0.5) > 0.44 - (1 - f) * 0.1)
    rr = Y + 0.0011 * dx ** 2 * f
    bar = dome & (np.abs((((rr - oy) ** 0.8 / 9) % 1) - 0.5) > 0.44)
    s.put(bar, '#1a1c24', hint=0)
    s.put(rib, ramp(np.clip(0.5 - wrapdx(X, 128) / 300 + (Y / 200), 0, 1), ['#101218', '#2a2e3a', '#4a5060']), hint=0)
    s.put(rib & ((np.abs(((ang / 0.13) % 1) - 0.5) > 0.475)), '#6a7488', hint=0)
    # a few panes still hold a sheen; one is starred by a shot
    pane = dome & ~rib & ~bar
    pid = (np.floor(ang / 0.13) * 31 + np.floor((rr - oy) ** 0.8 / 9)).astype(int)
    sheen = pane & (hash01(pid, 663) > 0.7)
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.put(sheen, mix(base, hexc('#8aa0d0'), 0.18 + 0.1 * smooth(1 - np.abs(X - Y * 0.6 - 40) / 60)), dith=0.8, hint=0)
    cx_, cy_ = 70, 30
    crack = np.zeros((H, W), bool)
    for k in range(9):
        a = k * 0.7 + 0.3
        crack |= line_mask([(cx_, cy_), (cx_ + math.cos(a) * 14, cy_ + math.sin(a) * 10)], 1, wrap=False)
    s.put(crack & dome, '#c8d8f0', hint=0)
    s.clear(ell_d(cx_, cy_, 3, 2.4) < 1)
    # the dome's foot: a cornice of carved limestone with a brass rail
    corn = ~dome & np.roll(dome, 6, 0) & (Y < FL)
    s.put(corn, ramp(np.clip((Y - spring) / 6, 0, 1), ['#e8e0cc', '#a89e8a', '#5a5246']), hint=1)
    s.put(~dome & np.roll(dome, 7, 0) & ~np.roll(dome, 6, 0), '#c89a48', hint=1)
    # the Index Engine's cables: thick, sagging, climbing the wall into the dome
    for (pts, wdt) in (([(18, FL), (22, 90), (30, 70), (44, 56), (60, 40)], 4),
                       ([(30, FL), (36, 92), (46, 78), (70, 64), (90, 50)], 3),
                       ([(238, FL), (232, 86), (220, 66), (204, 50)], 4),
                       ([(226, FL), (224, 96), (214, 80), (186, 62)], 3)):
        m = line_mask(pts, wdt, wrap=False) & (Y < FL)
        s.put(m, '#16141a', hint=1)
        s.put(m & ~np.roll(m, 1, 1), '#3e3a44', hint=1)
        clamp = m & (((Y.astype(int)) % 14) < 2)
        s.put(clamp, '#b88a3a', hint=1)
    # brass mirrors on swivel stands, angled to throw the beam
    def mirror(mx, my, h, tilt):
        stand = (np.abs(X - mx) < 1) & (Y > my) & (Y < my + h)
        s.put(stand, '#6a4a22', hint=2)
        s.put(ell_d(mx, my + h, 6, 1.6) < 1, '#4a3418', hint=2)
        frame = ell_d(mx, my, 9 * abs(math.cos(tilt)) + 2, 11) < 1
        glass = ell_d(mx, my, 9 * abs(math.cos(tilt)), 9) < 1
        s.put(frame, '#b88a3a', hint=2)
        s.put(frame & (X > mx + 1), '#6a4a22', hint=2)
        s.put(glass, ramp(np.clip((Y - my + 9) / 18 + (X - mx) / 40, 0, 1), ['#e8f0ff', '#8aa0c8', '#3a4a6a']), hint=2)
        s.put(glass & (np.abs(X - mx + (Y - my) * 0.6 + 2) < 0.8), '#ffffff', hint=2)
    mirror(40, FL - 14, 14, 0.6)
    mirror(222, FL - 16, 16, -0.8)
    # a beam from the left mirror across the room (colour-math-like: painted additive)
    bm = poly_mask([(44, FL - 16), (220, FL - 20), (220, FL - 12), (44, FL - 12)], wrap=False)
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.put(bm, mix(base, hexc('#fff0c0'), 0.28), dith=0.7, hint=1)
    s.put(line_mask([(44, FL - 14), (220, FL - 16)], 1, wrap=False), '#fff8e0', hint=1)
    # prisms on the cornice glitter
    for x in (96, 128, 160):
        y = SPR - 0.0011 * (x - 128) ** 2 + 2
        pr = poly_mask([(x, y - 9), (x + 4, y), (x - 4, y)], wrap=False)
        s.put(pr, ramp(np.clip((X - x + 4) / 8, 0, 1), ['#ff6a8a', '#ffe070', '#70e0ff', '#a080ff']), hint=1)
        s.put(pr & ~np.roll(pr, 1, 0), '#ffffff', hint=1)
    # floor: cream and slate marble rings, a brass meridian line
    # (towers r1: the field's polished indigo marble with glass-teal veins)
    fl, p = ring_floor(s, FL, ['#16142a', '#22203e', '#32325c', '#44447a', '#5a5a8e'], '#0c0a18', 664, ring=9)
    s.put(fl & (np.abs(wrapdx(X, 128) - (Y - FL) * 0.4) < 0.4 + p * 0.8), '#c89a48', hint=2)
    s.shade(fl & bm.any() & (ell_d(140, FL + 8, 90, 6) < 1), ('#fff0c0', 0.2))
    vignette(s, 0.3, cy=70)
    s.floor = FL
    stage_light(s, 0.14, '#d0d8f0')
    return s


SCENES['lantern'] = lantern


def frost_fern(s, x0, y0, ang, length, seed, col, mask=None, hint=1):
    """Frost feathers growing over a surface: a stem with short side barbs."""
    rng = np.random.default_rng(seed)
    m = np.zeros((H, W), bool)

    def grow(x, y, a, L, d):
        if L < 2 or d > 3:
            return
        n = max(2, int(L / 3))
        px, py = x, y
        for k in range(n):
            nx, ny = px + math.cos(a) * 3, py + math.sin(a) * 3
            m[...] |= line_mask([(px, py), (nx, ny)], 1, wrap=True)
            if d < 3 and k % 2 == 0:
                for sgn in (-1, 1):
                    grow(nx, ny, a + sgn * rng.uniform(0.7, 1.1), L * 0.35 * (1 - k / n), d + 1)
            a += rng.uniform(-0.15, 0.15)
            px, py = nx, ny
    grow(x0, y0, ang, length, 0)
    if mask is not None:
        m &= mask
    s.put(m, col, hint=hint)
    return m


def icicles(s, xs, y_of_x, seed, cols, maxlen=14, mask=None, hint=1):
    rng = np.random.default_rng(seed)
    for x in xs:
        y0 = y_of_x(x)
        L = rng.uniform(0.3, 1.0) * maxlen
        w = rng.uniform(1.2, 2.4)
        m = (np.abs(wrapdx(X, x)) < w * (1 - (Y - y0) / L)) & (Y >= y0) & (Y < y0 + L)
        if mask is not None:
            m &= mask
        s.put(m, cols[1], hint=hint)
        s.put(m & (wrapdx(X, x) < -0.3), cols[2], hint=hint)
        s.put(m & (wrapdx(X, x) > w * 0.4), cols[0], hint=hint)


# =====================================================================
# The Rime Light: Liss Tolle's tower in the polar dark
# =====================================================================
def rime():
    """Inside the Rime Light: pale stone glazed in ice, frost feathers over the
    courses, icicles under the stair and the window heads, the keeper's coat
    still on its hook beside a cold brazier, and in the lancets the polar
    night with an aurora (its lines ripple: wobble). The ice floor holds a
    cold reflection (colour 0)."""
    s = Scene('rime')
    FL = 108
    s.sky = [(0, '#02040e'), (20, '#06102a'), (50, '#0c2448'), (80, '#123a5a'), (FL - 1, '#1e5068'),
             # under the floor line colour 0 is the reflection in the ice
             (FL, '#6a9ab8'), (124, '#3a6a90'), (STAGE, '#1e3a5a'), (223, '#1e3a5a')]
    ICE = ['#16202e', '#263648', '#3a5068', '#587090', '#8098b4', '#b0c4d8']
    wall, win, u, yy = tower_room(s, FL, ICE, '#0c121c', 681,
                                  windows=[(-0.5, 14, 74, 9), (0.42, 12, 72, 9)],
                                  light=(70, 70), course=12, stair=(-1.3, 0.2, 104, -1))
    # aurora in the windows: curtains of green and violet over stars and ice hills
    st = stars(s, win, 682, density=0.02)
    cur = np.sin(X / 13 + 2 * np.sin(X / 37)) * 6 + 34
    au = win & (Y > cur - 18) & (Y < cur + 6)
    k = np.clip(1 - np.abs(Y - cur + 4) / 14, 0, 1) * (0.6 + 0.4 * vnoise((16, 32), 683, 3))
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.put(au & (k > 0.15), mix(base, ramp(np.clip((cur - Y + 6) / 24, 0, 1), ['#60f0a0', '#40c8a0', '#8a60d8']),
                               np.clip(k * 0.8, 0, 0.75)), dith=0.8, hint=0)
    s.put(au & (k > 0.15) & (np.abs(np.sin(X / 2.3)) > 0.93), '#c8ffe0', hint=0)
    hill = win & (Y > 62 + 5 * ridge(X, 684, sharp=0.3))
    s.put(hill, ramp(np.clip((Y - 62) / 14, 0, 1), ['#a8c8e0', '#5a7a98']), hint=0)
    s.band(10, 56, wob=1, wobf=2)            # the aurora ripples
    # ice glaze: the wall is brighter and bluer toward the floor, a sheen on each stone's top
    s.shade(wall & ~win, ('#a0c8e8', 0.18 * smooth((Y - 30) / 70)))
    rng = np.random.default_rng(685)
    fern = np.zeros((H, W), bool)
    for k in range(14):                      # frost feathers creeping up from the floor
        fx = k * 18.3 + rng.uniform(-5, 5)
        fern |= frost_fern(s, fx, FL - 1, rng.uniform(-2.0, -1.1), rng.uniform(16, 30), 686 + k, '#7890aa',
                           mask=wall & ~win)
    s.put(fern & ~np.roll(fern, 1, 0) & (hash01(X.astype(int) * 7 + Y.astype(int) * 13, 5) > 0.5), '#c8dcf0', hint=1)
    # icicles under the window heads and under the stair
    for (uc, top, bot, hw) in ((-0.5, 14, 74, 9), (0.42, 12, 72, 9)):
        cx = 128 + 150 * math.sin(uc)
        icicles(s, np.arange(cx - 10, cx + 11, 3), lambda x: bot + 2, 687 + int(cx), ['#5a7898', '#c8dcf0', '#ffffff'],
                maxlen=10)
    uu = -u
    sy = 104 - (uu + 1.3) * 52 + 17
    xs = [x for x in range(0, 256, 4) if -1.3 < -math.asin(max(-0.99, min(0.99, (x - 128) / 150))) < 0.2]
    icicles(s, xs, lambda x: 104 - (-math.asin(max(-0.99, min(0.99, (x - 128) / 150))) + 1.3) * 52 + 16
            - 0.0011 * (x - 128) ** 2, 688, ['#5a7898', '#c8dcf0', '#ffffff'], maxlen=12, mask=wall & ~win)
    # floor: ice-glazed rings with transparent patches that mirror the cold
    fl, p = ring_floor(s, FL, ['#1a2a3a', '#2e4458', '#4a6680', '#7090ac', '#a0bcd4'], '#101a26', 689, ring=10)
    glaze = fl & (vnoise((64, 6), 690, 4) > 0.55)
    s.clear(glaze)
    s.put(glaze & ~np.roll(glaze, 1, 0), '#d8e8f4', hint=2)
    snow = fl & (vnoise((16, 4), 691, 3) > 0.62) & ~glaze
    s.shade(snow, ('#e0ecf8', 0.4))
    # the keeper's coat on its hook, a lantern pin catching the light; the cold brazier
    CX, CY = 86, 52
    s.put(line_mask([(CX - 1, CY - 6), (CX + 2, CY - 4)], 1, wrap=False), '#6a5a48', hint=1)
    coat = poly_mask([(CX - 5, CY - 4), (CX + 5, CY - 4), (CX + 9, CY + 30), (CX + 2, CY + 32), (CX - 3, CY + 31),
                      (CX - 9, CY + 29)], wrap=False)
    s.put(coat, ramp(np.clip((X - CX + 9) / 18 - (Y - CY) / 120, 0, 1), ['#3a2418', '#5a3a26', '#7a5236', '#9a6a46']), hint=1)
    s.put(coat & (np.abs(X - CX) < 0.6) & (Y > CY + 2), '#2a1a10', hint=1)
    s.put(coat & (np.abs(X - CX - 3 + (Y - CY) * 0.05) < 0.5), '#2a1a10', hint=1)
    s.put(ell_d(CX - 3, CY + 4, 1.2, 1.2) < 1, '#f0d070', hint=1)                     # the pin
    s.shade(coat & (Y > CY + 20), ('#c8dcf0', 0.25))                                  # rimed hem
    BX, BY = 200, FL + 16
    bowl = (ell_d(BX, BY - 14, 12, 4) < 1) | ((np.abs(X - BX) < 12 - (Y - BY + 14) * 0.8) & (Y > BY - 14) & (Y < BY - 6))
    s.put(bowl, ramp(np.clip((X - BX + 12) / 24, 0, 1), ['#1a1a20', '#3a3a44', '#5a5a64']), hint=2)
    s.put(ell_d(BX, BY - 14, 10, 3) < 1, '#1a1c22', hint=2)
    s.put(ell_d(BX, BY - 15, 6, 1.6) < 1, '#c8dcf0', hint=2)                           # snow in the dead coals
    for lx in (-8, 0, 8):
        s.put(line_mask([(BX + lx * 0.5, BY - 7), (BX + lx, BY + 2)], 2, wrap=False), '#2a2a32', hint=2)
    s.shade((ell_d(BX + 3, BY + 3, 14, 3) < 1) & ~bowl, 0.6)
    # (art r3) the Rime's own silhouette: a heavy fringe of icicles hanging off the top course, and
    # snow drifted in through the windows banked up the wall on both sides
    ic = stalactites(s, lambda x: 0, 46, 689, None, maxlen=44)
    s.put(ic & (Y < FL), ramp(np.clip((X % 7) / 7, 0, 1), ['#587090', '#8098b4', '#b0c4d8', '#e0ecf8']), hint=1)
    s.put(ic & ~np.roll(ic, -1, 0) & (Y < FL), '#e0ecf8', hint=1)
    dr = (Y < FL) & (Y > FL - 34 * smooth(np.clip((np.abs(X - 128) - 60) / 68, 0, 1)) - 2 * np.sin(X / 9))
    s.put(dr, ramp(np.clip((Y - FL + 34) / 34, 0, 1), ['#e0ecf8', '#b0c4d8', '#8098b4']), dith=0.5, hint=1)
    s.put(dr & ~np.roll(dr, 1, 0), '#f4f8ff', hint=1)
    vignette(s, 0.35)
    s.floor = FL
    stage_light(s, 0.12, '#c8dcf0')
    return s


SCENES['rime'] = rime


# =====================================================================
# The basins (world-map fights): open sea floor round each tower
# =====================================================================
def far_tower(s, x, base, h, w, col, rim=None, lamp=None, gallery=True, hint=0):
    """A lighthouse tower far off: tapering shaft, gallery, lantern cage."""
    t = np.clip((base - Y) / h, 0, 1)
    shaft = (np.abs(wrapdx(X, x)) < w * (1 - 0.35 * t)) & (Y <= base) & (Y > base - h)
    s.put(shaft, col, hint=hint)
    if rim:
        s.put(shaft & (wrapdx(X, x) < -w * (1 - 0.35 * t) + 1.2), rim, hint=hint)
    if gallery:
        s.put((np.abs(wrapdx(X, x)) < w * 0.85) & (np.abs(Y - (base - h)) < 1.2), col, hint=hint)
    cage = (np.abs(wrapdx(X, x)) < w * 0.45) & (Y <= base - h) & (Y > base - h - w * 0.9)
    s.put(cage, col, hint=hint)
    s.put(ell_d(x, base - h - w * 0.9, w * 0.5, w * 0.35) < 1, col, hint=hint)
    if lamp:
        s.put((np.abs(wrapdx(X, x)) < w * 0.3) & (Y <= base - h - 1) & (Y > base - h - w * 0.7), lamp, hint=hint)
    return shaft | cage


def sand_floor(s, HZ, cols, seed, ripple=0.08, hint=2, dith=0.6, haze=None):
    """Sea-floor sand in perspective with wind ripples that curve and fork."""
    fl = Y >= HZ
    p = persp(Y, HZ)
    z = 1 / (0.05 + p)
    warp = vnoise((64, 8), seed, 3) * 7
    rip = np.sin(z * 2.2 + warp + np.sin(X / 23 + z) * 0.8)
    tex = vnoise(16, seed + 1, 4)
    t = np.clip(0.2 + p * 0.55 + rip * ripple * (0.3 + p) + (tex - 0.5) * 0.25, 0, 1)
    col = ramp(t, cols)
    if haze is not None:
        col = mix(col, hexc(haze), smooth(1 - (Y - HZ) / 14) * 0.7)
    s.put(fl, col, dith=dith, hint=hint)
    crest = fl & (rip > 0.85) & (p > 0.15)
    s.shade(crest, (cols[-1], 0.25))
    return fl, p


def skerries():
    """The Skerries at sundown: black volcanic sand, steaming vents with fire
    coral round their mouths, Hask on its stilts and the Skerry Light on its
    rock at the horizon. Heat shimmer over the horizon and the vents."""
    s = Scene('skerries')
    HZ = 92
    s.sky = [(0, '#1a0c24'), (24, '#4a1a30'), (50, '#a03a2a'), (72, '#e07434'), (HZ, '#ffc070'),
             (HZ + 1, '#e08a40'), (110, '#a04a28'), (140, '#5a2418'), (223, '#3a1810')]
    # sun sinking behind smoke
    d = ell_d(70, 78, 10, 10)
    s.put(d < 1, ramp(np.clip((Y - 68) / 20, 0, 1), ['#fff4c0', '#ffc060']), hint=0)
    s.put((d >= 1) & (d < 1.4), '#ffd890', hint=0)
    clouds(s, 14, 60, 721, ['#2a1024', '#5a1a2a', '#a03a30', '#e0703a', '#ffb060'], cover=0.45, drift=1)
    # a long smoke plume leaning off the far vent island
    plume(s, 184, HZ - 12, 62, 12, 722, ['#1e0c12', '#3a161a', '#5a2420', '#8a3a28'], lean=-0.8)
    s.drifts = [0, 2, 0, 0]
    # the far skerry with the Skerry Light, and Hask's stilt houses
    isle = (Y < HZ + 1) & (Y > HZ - 18 * smooth(1 - np.abs(wrapdx(X, 196)) / 40) - 3 * ridge(X, 723))
    s.put(isle, '#2a1018', hint=0)
    s.put(isle & (Y < HZ - 4) & ~np.roll(isle, 1, 0), '#ff8a40', hint=0)
    far_tower(s, 204, HZ - 16, 20, 3.5, '#2a1018', rim='#c05a30', lamp='#1a0a10')
    for (hx, hw) in ((24, 10), (40, 8), (52, 12)):
        y0 = HZ - 8
        s.put((np.abs(wrapdx(X, hx)) < hw / 2) & (Y > y0 - 5) & (Y <= y0), '#2a1218', hint=0)
        s.put(poly_mask([(hx - hw / 2 - 1, y0 - 5), (hx, y0 - 10), (hx + hw / 2 + 1, y0 - 5)]), '#2a1218', hint=0)
        for sx in (-hw / 2 + 1, hw / 2 - 1):
            s.put((np.abs(wrapdx(X, hx + sx)) < 0.6) & (Y > y0) & (Y < HZ + 1), '#2a1218', hint=0)
        s.put((np.abs(wrapdx(X, hx + 1)) < 0.7) & (np.abs(Y - (y0 - 3)) < 0.7), '#ffc060', hint=0)
    s.band(56, HZ + 2, depth=3)
    s.band(HZ - 6, HZ + 4, depth=3, wob=1, wobf=3)
    # black sand flats, glowing fissures (transparent: colour 0 is the fire below)
    fl, p = sand_floor(s, HZ, ['#3a2018', '#1e1210', '#2a1c18', '#3a2a24', '#4e3a30', '#6a5040'], 724,
                       haze='#c86a3a')
    d1, d2, _ = voronoi_strip(HZ + 8, STAGE, 14, 725)
    with np.errstate(invalid='ignore'):
        fis = fl & np.isfinite(d1) & ((d2 - d1) < 0.4 + p * 0.8) & (vnoise((32, 8), 726, 2) > 0.62)
    s.clear(fis)
    glow = blur(fis.astype(float), 3)
    s.shade(fl & ~fis & (glow > 0.03), ('#ff7a30', np.clip(glow * 1.6, 0, 0.5)))
    # vents ringed with fire coral, steaming
    CC = ['#2a0806', '#6a1410', '#a82c12', '#e05a1c', '#f89038', '#ffc860']
    for (vx, vy, vr, sd) in ((30, 116, 10, 727), (236, 108, 7, 728), (150, 100, 5, 729)):
        cone = (ell_d(vx, vy, vr * 1.6, vr * 0.7) < 1) & (Y < vy + vr * 0.3)
        rock(s, cone, sd, ['#0e0808', '#221614', '#36261e', '#4a362a'], hint=2, crack=False)
        s.put(ell_d(vx, vy - vr * 0.3, vr * 0.6, vr * 0.18) < 1, '#ffb050', hint=2)
        for k in range(5):
            a = -math.pi + k * math.pi / 4 + 0.2
            fire_coral(s, vx + math.cos(a) * vr * 1.3, vy, -1.57 + (k - 2) * 0.35, vr * 0.9, sd + k, CC,
                       width=max(1.5, vr / 4), hint=2)
        steam(s, vx, vy - vr * 0.4, 30 + vr * 2, vr * 0.8, sd, col='#e8d0c0', a=0.45)
    s.floor, s.outdoor = HZ + 2, True
    s.calm_k = 0.5
    return s


SCENES['skerries'] = skerries


def squall():
    """The Squall Banks: a grey-green storm coming over wind-scoured sand
    ridges, the ribs of wrecks the gales uncovered, an Admiralty signal mast
    leaning with its flags torn, and Gale Rock Station on its stack. The cloud
    banks run fast (two drift classes)."""
    s = Scene('squall')
    HZ = 90
    s.sky = [(0, '#141c22'), (30, '#26343a'), (60, '#46585a'), (80, '#6a7c74'), (HZ, '#9aa89a'),
             (HZ + 1, '#5a6a64'), (120, '#3a4844'), (223, '#262e2c')]
    clouds(s, 2, 34, 741, ['#0c1216', '#1a2428', '#2e3c40', '#4a5a5a', '#6a7a76'], cover=0.6, cell=(128, 14), drift=1,
           light=-1)
    clouds(s, 30, 70, 742, ['#1a2426', '#2e3c3c', '#4a5a56', '#6e7e74', '#98a494'], cover=0.45, cell=(64, 10), drift=2,
           light=-1)
    s.drifts = [0, 5, 9, 0]
    # rain curtains slanting down from the cloud base far off
    rain = (Y > 50) & (Y < HZ) & (vnoise((32, 64), 743, 3) > 0.55) & ((((X + Y * 0.4).astype(int)) % 3) == 0)
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.put(rain, mix(base, hexc('#2a3434'), 0.35), hint=0)
    # Gale Rock: a sea stack with the station on top
    top = HZ - 30 + 4 * vnoise((8, 4), 744, 2)[0:1, :] * 0
    half = 9 + (Y - (HZ - 30)) * 0.45 + 4 * (vnoise((16, 8), 744, 3) - 0.5)
    stack = (Y < HZ + 1) & (np.abs(wrapdx(X, 176)) < half) & (Y > HZ - 30 - 2 * smooth(1 - np.abs(wrapdx(X, 176)) / 8))
    l = relief(stack, 744, 8, 2, 0.5, (-0.6, -0.8))
    s.put(stack, ramp(np.clip(l * 0.8, 0, 1), ['#1a2020', '#262e2e', '#3a4442', '#56605a']), dith=0.4, hint=0)
    s.put(stack & (np.abs(Y - HZ + 1) < 1.5), '#8a9a8a', hint=0)                         # surf of blown sand at its foot
    far_tower(s, 178, HZ - 30, 16, 4, '#1a2020', rim='#6a7a74', lamp='#0e1212')
    s.put((np.abs(wrapdx(X, 168)) < 6) & (Y > HZ - 37) & (Y <= HZ - 30), '#1a2020', hint=0)     # keeper's house
    s.band(40, HZ + 2, depth=3)
    # floor: scoured sand ridges (long dunes) with wind streaks
    fl, p = sand_floor(s, HZ, ['#6a7462', '#4e5648', '#646a58', '#80846c', '#9c9c80', '#bab69a'], 745, ripple=0.22,
                       haze='#9aa89a')
    dune = np.sin((Y - HZ) * 0.35 / (0.15 + p) + vnoise((64, 8), 746, 2) * 5)
    s.shade(fl & (dune > 0.6), 0.85)
    s.shade(fl & (dune < -0.7), ('#d8d4b4', 0.2))
    streak = fl & (vnoise((64, 2), 747, 3) > 0.62)
    s.shade(streak, ('#d8d6bc', 0.3))
    # wreck ribs half buried, mid left
    for k in range(6):
        x0 = 30 + k * 7
        rib = line_mask([(x0, 112), (x0 - 2 + k * 0.4, 98 - 3 * math.sin(k / 5 * math.pi)), (x0 + 3, 92)], 2, wrap=False)
        s.put(rib, '#2a2218', hint=1)
        s.put(rib & ~np.roll(rib, 1, 1), '#5a4a36', hint=1)
    keel = line_mask([(24, 112), (74, 110)], 2, wrap=False)
    s.put(keel, '#2a2218', hint=1)
    # a signal mast leaning in the wind, torn flags streaming right
    MX = 232
    mast = line_mask([(MX, 124), (MX - 10, 52)], 2, wrap=False)
    s.put(mast, '#2a2420', hint=1)
    s.put(line_mask([(MX - 14, 64), (MX - 2, 66)], 1, wrap=False), '#2a2420', hint=1)
    FLAG = ['#b82a20', '#e8d040', '#2a4ea0', '#e8e8e0']
    for k, (fy, c) in enumerate(((58, 0), (66, 1), (74, 3))):
        fx = MX - 10 + (124 - fy) * 0 - (fy - 52) * -0.14
        pts = [(fx, fy), (fx + 14, fy + 2 + k), (fx + 10, fy + 6 + k), (fx + 18, fy + 9 + k), (fx, fy + 6)]
        fm = poly_mask(pts, wrap=False)
        s.put(fm, FLAG[c], hint=1)
        s.shade(fm & ((X.astype(int) - int(fx)) % 6 < 2), 0.8)
    s.put(line_mask([(MX, 124), (MX + 12, 126)], 1, wrap=False) | line_mask([(MX - 4, 90), (MX + 12, 126)], 1, wrap=False),
          '#3a3430', hint=1)
    # tufts of salt grass bent flat by the wind
    for (gx, gy) in ((120, 106), (196, 134), (10, 142)):
        for k in range(9):                        # salt grass combed flat by the wind
            r0 = hash01(np.array([gx * 31 + k]), 748)[0]
            s.put(line_mask([(gx + k * 1.5 - 6, gy), (gx + k * 1.5 + 4 + r0 * 6, gy - 3 - r0 * 4),
                             (gx + k * 1.5 + 12 + r0 * 6, gy - 4 - r0 * 3)], 1, wrap=False),
                  ['#4a5430', '#6a7440', '#8a9050'][k % 3], hint=1)
    s.floor, s.outdoor = HZ + 2, True
    s.calm_k = 0.5
    return s


SCENES['squall'] = squall


def sump():
    """The Sump below the abbey: kelp-rot and bog, black pools holding a
    sickly sky, dead mangrove roots, the abbey rock and Mire Light dim in the
    fog. Fog banks drift across the far flats."""
    s = Scene('sump')
    HZ = 96
    s.sky = [(0, '#1a2420'), (40, '#3a4a3a'), (70, '#6a7a5a'), (HZ, '#a8b088'),
             (HZ + 1, '#8a9672'), (120, '#5a6a4c'), (150, '#3a4834'), (223, '#2a3426')]
    # the abbey rock, far left, and Mire Light on its tussock right
    ab = (Y < HZ + 1) & (Y > HZ - 34 * smooth(1 - np.abs(wrapdx(X, 46)) / 36) ** 0.6 - 2 * ridge(X, 761))
    s.put(ab, '#5a6450', dith=0.4, hint=0)
    for (bx, bh) in ((40, 12), (52, 18)):
        s.put((np.abs(wrapdx(X, bx)) < 3) & (Y > HZ - 34 - bh) & (Y < HZ - 26), '#5a6450', hint=0)
        s.put(poly_mask([(bx - 3, HZ - 34 - bh), (bx, HZ - 40 - bh), (bx + 3, HZ - 34 - bh)]), '#5a6450', hint=0)
    s.put((Y < HZ + 1) & (ell_d(196, HZ, 26, 6) < 1), '#4a5440', hint=0)
    far_tower(s, 196, HZ - 4, 22, 3.5, '#4a5440', lamp='#3a4232')
    # fog banks across the far flats (drifting)
    fogm = (Y > 70) & (Y < HZ + 10) & (vnoise((64, 6), 762, 3) > 0.45)
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.put(fogm, mix(base, hexc('#c8ccb0'), 0.45 * smooth(1 - np.abs(Y - 88) / 18)), dith=0.8, hint=0)
    s.band(60, HZ + 4, depth=3, drift=1)
    s.drifts = [0, 2, 0, 0]
    # the bog: rotting kelp mats over mud, pools of standing water
    fl = Y >= HZ
    p = persp(Y, HZ)
    t = np.clip(0.2 + p * 0.5 + (vnoise((32, 8), 763, 4) - 0.5) * 0.4, 0, 1)
    s.put(fl, ramp(t, ['#5a6248', '#3e4632', '#2e3424', '#3a3a24', '#4a4428', '#5e5430']), dith=0.6, hint=2)
    kelp = fl & (vnoise((24, 6), 764, 4) > 0.58)
    s.put(kelp, ramp(np.clip(p + (vnoise(8, 765, 2) - 0.5) * 0.5, 0, 1), ['#4a4a1e', '#3a3a16', '#2a2a10']), dith=0.4, hint=2)
    s.shade(kelp & ~np.roll(kelp, 1, 0), ('#8a8a3a', 0.5))
    for (cx, cy, rx, sd) in ((80, 104, 30, 766), (190, 116, 36, 767), (30, 136, 26, 768), (150, 146, 30, 769)):
        sc = 0.4 + persp(cy, HZ) * 0.8
        dd = ell_d(cx, cy, rx, rx * 0.14 * sc) + (vnoise(8, sd, 2) - 0.5) * 0.4
        s.put(fl & (dd >= 1) & (dd < 1.2), '#1e2418', hint=2)
        s.clear(fl & (dd < 1))
        s.put(fl & (dd < 0.95) & (hash01(X.astype(int) * 3 + Y.astype(int) * 101, sd) > 0.985), '#b8c090', hint=2)
    # dead mangrove roots arching out of the mud, left and right
    for (rx0, sd, sgn) in ((12, 770, 1), (244, 771, -1)):
        rng = np.random.default_rng(sd)
        trunk = line_mask([(rx0, 60), (rx0 + sgn * 4, 90), (rx0 + sgn * 2, 110)], 4, wrap=False)
        s.put(trunk, '#2a2618', hint=1)
        s.put(trunk & ~np.roll(trunk, sgn, 1), '#4a4430', hint=1)
        for k in range(6):
            a = rng.uniform(0.2, 1.2)
            x1 = rx0 + sgn * (6 + k * 6)
            root = line_mask([(rx0 + sgn * 2, 96 + k * 2), (rx0 + sgn * (4 + k * 3), 92 + k), (x1, 112 + k * 3)], 2,
                             wrap=False)
            s.put(root, '#2a2618', hint=1)
        for k in range(4):
            br = line_mask([(rx0 + sgn * 3, 66 + k * 6), (rx0 + sgn * (10 + k * 4), 54 + k * 5 - rng.uniform(0, 8))], 1,
                           wrap=False)
            s.put(br, '#2a2618', hint=1)
    s.floor, s.outdoor = HZ + 4, True
    s.calm_k = 0.5
    stage_light(s, 0.08, '#d8e0b8')
    return s


SCENES['sump'] = sump


def veilreach():
    """Veil Reach at dusk: a smooth drained reach strewn with broken glass
    from the Academy's kilns (each shard catches a different colour), the
    Veil skyline and the Lantern's dome on the horizon, a frigate's smoke
    above it. A cool violet evening, warm windows."""
    s = Scene('veilreach')
    HZ = 94
    s.sky = [(0, '#120e2a'), (30, '#2a2050'), (60, '#5a3a70'), (80, '#a05a78'), (HZ, '#e89a88'),
             (HZ + 1, '#c08088'), (120, '#7a5878'), (150, '#4a3a5a'), (223, '#2a2240')]
    st = stars(s, Y < 40, 781, density=0.005)
    clouds(s, 30, 74, 782, ['#2a1e44', '#4a3060', '#7a4a70', '#c06a78', '#f0a088'], cover=0.35, cell=(128, 8), drift=1)
    s.drifts = [0, 1, 0, 0]
    # Veil on the horizon: rooftops, towers, and the Lantern's dome with a lit lamp
    from bdscenes import town_skyline
    town_skyline(s, 120, 250, HZ, 783, ['#3a2a48', '#4a3858', '#5a4868'], win='#ffc870', hint=0, roofh=(4, 12))
    dome = (ell_d(176, HZ - 20, 18, 14) < 1) & (Y < HZ - 20)
    s.put(dome | ((np.abs(wrapdx(X, 176)) < 18) & (Y >= HZ - 20) & (Y < HZ)), '#3a2a48', hint=0)
    s.put(dome & (np.abs(np.sin(wrapdx(X, 176) / 3.5)) < 0.2), '#5a4a6a', hint=0)
    s.put(ell_d(176, HZ - 36, 2, 3) < 1, '#fff0c0', hint=0)
    halo = ell_d(176, HZ - 36, 14, 12)
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.put((halo < 1) & ~dome & (Y < HZ - 20), mix(base, hexc('#fff0c0'), 0.4 * smooth(1 - halo) ** 1.5), dith=0.8, hint=0)
    plume(s, 214, HZ - 6, 60, 9, 784, ['#1e1830', '#2e2440', '#46345a', '#6a4a70'], lean=0.6)
    s.band(30, HZ + 2, depth=3)
    # the reach: smooth pale mud with long curved tide marks
    fl, p = sand_floor(s, HZ, ['#a07a80', '#7a5a68', '#8a6a70', '#a08078', '#b89484', '#cca690'], 785, ripple=0.05,
                       haze='#e0a090')
    tide = fl & (np.abs(np.sin((Y - HZ) / (0.12 + p) * 0.2 + np.sin(X / 40) * 1.5)) < 0.05)
    s.shade(tide, ('#e8c8b0', 0.35))
    # glass shards: small bright facets in prism colours, bigger near the front
    rng = np.random.default_rng(786)
    PR = ['#ff8aa0', '#ffe080', '#80f0ff', '#b090ff', '#ffffff', '#a0ffb0']
    for k in range(70):
        gy = HZ + 3 + (STAGE - HZ - 3) * rng.random() ** 0.8
        gx = rng.uniform(0, 256)
        sz = 0.8 + persp(gy, HZ) * 3.2
        a = rng.uniform(0, math.pi)
        pts = [(gx + math.cos(a) * sz * 1.4, gy + math.sin(a) * sz * 0.5),
               (gx + math.cos(a + 2.2) * sz, gy + math.sin(a + 2.2) * sz * 0.5),
               (gx + math.cos(a + 4.0) * sz * 0.8, gy + math.sin(a + 4.0) * sz * 0.5)]
        m = poly_mask(pts)
        c = PR[rng.integers(0, len(PR))]
        s.put(m, mix(hexc(c), hexc('#6a5a70'), 0.35), hint=2)
        s.put(m & ~np.roll(m, 1, 0), c, hint=2)
        s.shade(fl & (ell_d(gx + sz, gy + sz * 0.4, sz * 1.4, sz * 0.4) < 1) & ~m, 0.75)
    s.floor, s.outdoor = HZ + 2, True
    s.calm_k = 0.6
    return s


SCENES['veilreach'] = veilreach


def rimeshelf():
    """The Rime Shelf in the polar dark: sand and snow under an aurora (its
    curtains ripple: wobble), pressure ridges of old sea ice breaking through
    the sand, and far north the Rime Light, dark."""
    s = Scene('rimeshelf')
    HZ = 96
    s.sky = [(0, '#02040c'), (30, '#061028'), (60, '#0c2244'), (84, '#163a5a'), (HZ, '#2a5a74'),
             (HZ + 1, '#4a7a98'), (120, '#2a4a6a'), (223, '#14243a')]
    sky = Y < HZ
    st = stars(s, sky, 801, density=0.012)
    # aurora: two curtains, folded, bright lower hem fading up into violet
    base = np.where(s.op[..., None], s.rgb, skyarr(s))
    for (y0, amp, fr, sd, a) in ((30, 10, 19, 802, 0.7), (52, 6, 31, 803, 0.5)):
        hem = y0 + amp * np.sin(X / fr + 2 * np.sin(X / (fr * 2.7))) + 4 * vnoise((32, 4), sd, 2)
        k = np.where(Y < hem, smooth(1 - (hem - Y) / 30), smooth(1 - (Y - hem) / 3)) * (0.5 + 0.5 * vnoise((8, 64), sd + 1, 3))
        m = sky & (k > 0.1)
        col = ramp(np.clip((hem - Y) / 30, 0, 1), ['#a0ffc8', '#40d0a0', '#3a8ab0', '#6a4ab0'])
        s.put(m, mix(base, col, np.clip(k * a, 0, 0.8)), dith=0.8, hint=0)
        base = np.where(s.op[..., None], s.rgb, skyarr(s))
    s.band(8, 64, depth=4, wob=1, wobf=2)
    # the far shelf and the Rime Light
    shelf = (Y < HZ + 1) & (Y > HZ - 6 - 6 * ridge(X, 804, sharp=0.5))
    s.put(shelf, ramp(np.clip((Y - HZ + 12) / 12, 0, 1), ['#8ab0c8', '#4a6a88']), hint=0)
    s.put(shelf & ~np.roll(shelf, 1, 0), '#c8e0f0', hint=0)
    far_tower(s, 150, HZ - 10, 26, 4, '#1a2a3a', rim='#6a9ab8', lamp='#0a1420')
    s.band(64, HZ + 2, depth=3)
    # floor: sand under drifted snow, ice ridges pushing up through it
    fl, p = sand_floor(s, HZ, ['#8aa8c0', '#5a7090', '#6a7e98', '#8a9ab0', '#aab8cc', '#d0dcea'], 805, ripple=0.06,
                       haze='#6a90b0')
    sast = fl & (np.abs(np.sin((X + vnoise((64, 8), 810, 3) * 40) / (3 + p * 6))) < 0.12) & (vnoise((32, 4), 811, 2) > 0.5)
    s.shade(sast, ('#ffffff', 0.25))                 # sastrugi: wind-cut snow ribs
    sandp = fl & (vnoise((32, 6), 806, 4) > 0.6)
    s.shade(sandp, ('#6a5a50', 0.45))
    for (cx, cy, w, h, sd) in ((40, 110, 30, 12, 807), (228, 104, 22, 9, 808), (130, 102, 14, 5, 809)):
        m = poly_mask([(cx - w, cy), (cx - w * 0.5, cy - h * 0.7), (cx - w * 0.1, cy - h), (cx + w * 0.3, cy - h * 0.6),
                       (cx + w * 0.6, cy - h * 0.8), (cx + w, cy)], wrap=True)
        m &= Y > cy - h - 2
        l = relief(m, sd, 8, 2, 0.3, (-0.6, -0.8))
        s.put(m, ramp(np.clip(l, 0, 1), ['#2a4a6a', '#4a7a9a', '#80b0d0', '#c0e0f0', '#f0f8ff']), dith=0.3, hint=1)
        s.put(m & ~np.roll(m, 1, 0), '#ffffff', hint=1)
        s.shade(fl & (ell_d(cx + w * 0.3, cy + 1, w * 1.1, 2.5) < 1) & ~m, 0.65)
    # the aurora's green on the snow
    s.shade(fl & (Y < HZ + 20), ('#60c8a0', 0.12 * (1 - (Y - HZ) / 20)))
    s.floor, s.outdoor = HZ + 2, True
    s.calm_k = 0.55
    stage_light(s, 0.1, '#c8e8f0')
    return s


SCENES['rimeshelf'] = rimeshelf
