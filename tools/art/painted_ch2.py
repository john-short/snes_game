"""Hand-composed battle pictures for the Chapter 2 enemies (the Dry Flats and
the Halvard). Same style rules as painted_ch1.py: clean bands, light from the
upper left, a reflected rim lower right, selective outline, readable eyes.

Recolours reuse a Chapter 1 drawing with a new palette (same indices); the new
creatures are drawn here. Each function returns (Canvas, 16-colour palette).
"""

import math

from painted_ch1 import Paint, _pal, shore_crab, gull_raider, tide_eel, brine_slime


def recolour(fn, cols):
    def f():
        c, _ = fn()
        return c, _pal(cols)
    return f


# ---- recolours: the flats versions of the shore animals ----
flats_crab = recolour(shore_crab, ['#1a120c', '#5a4026', '#86643a', '#b08a52', '#d4b072', '#f0d49a',
                                   '#f2e8cc', '#2a2a34', '#c8c8c0', '#6a5440'])
stranded_eel = recolour(tide_eel, ['#101214', '#3a4048', '#56606a', '#7a8590', '#a4b0b8',
                                   '#e0e4d8', '#f8f8ec', '#5a2a30', '#9a4a48', '#e0a030',
                                   '#4a3e30', '#6c5c46', '#a28e6a'])


def _skua():
    c, pal = gull_raider()
    # darken the white/grey plumage to skua browns; keep bill, eye and outline
    browns = ['#2a1e16', '#4a3626', '#6e5238', '#94724e', '#b89870', '#d8c0a0']
    new = list(pal)
    # gull palette: 2-7 plumage ramp (dark -> light) in painted_ch1.gull_raider
    from pixel import hexcol
    for i, col in enumerate(browns):
        if 2 + i < len(new):
            new[2 + i] = hexcol(col)
    return c, new


def _dune_slime():
    c, pal = brine_slime()
    from pixel import hexcol
    new = list(pal)
    sand = ['#5a4a2e', '#86703e', '#b0985a', '#d4be80', '#f0e0b0']
    for i, col in enumerate(sand):
        new[2 + i] = hexcol(col)
    return c, new


# ---------------------------------------------------------------------------
def mudskipper():
    """Mudskipper: a big goggle-eyed mud fish propped up on its front fins,
    tail curled, dorsal sail raised, wet speckled hide, mouth agape."""
    pal = _pal(['#120e0a',                                    # 1 outline
                '#3a2e1e', '#5a4a30', '#7e6a44', '#a48c5c', '#c8b080',   # 2-6 hide
                '#e8dcb8',                                   # 7 belly / glint
                '#2a4a5a', '#5a9ab0',                        # 8-9 sail blue
                '#e0b030', '#1a1410',                        # 10 eye gold, 11 pupil
                '#4a3a2a', '#6c5c46'])                       # 12-13 mud
    B = [2, 3, 4, 5, 6]
    p = Paint(64, 44, [B, [8, 9]])
    p.blob(28, 39, 26, 4, [12, 13, 13], flat=0.1)            # the mud it sits on
    # tail curling up behind
    p.tube([(8, 34), (4, 26), (8, 20)], 4.0, 1.6, B, rim=2)
    for k in range(5):                                        # tail fin rays
        p.line(8, 20, 3 + k * 2, 13 + k % 2, 3)
    # dorsal sail
    for k in range(9):
        x = 18 + k * 3
        h = 10 + 5 * math.sin(k / 8 * math.pi)
        p.line(x, 22, x - 2, 22 - h, 8)
        p.line(x + 1, 22, x - 1, 22 - h + 1, 9)
    p.line(16, 22 - 4, 43, 22 - 6, 8)
    # body
    p.blob(30, 28, 20, 9, B, rot=-0.08, rim=2)
    p.blob(36, 33, 12, 3.5, [6, 7, 7])                        # pale belly
    for (x, y) in ((20, 24), (26, 22), (32, 23), (24, 29), (38, 25), (16, 28)):
        p.set(x, y, 2); p.set(x + 1, y, 3)                    # speckles
    # front fins propping it up
    for fx in (38, 46):
        p.tube([(fx - 4, 32), (fx, 37), (fx + 2, 39)], 2.6, 1.6, B[:4])
    # head with the goggle eyes on top
    p.blob(48, 26, 10, 8, B, rot=0.1, rim=2)
    for ex in (44, 51):
        p.blob(ex, 17, 4, 4, B[1:])
        p.blob(ex + 0.5, 16.5, 2.6, 2.6, [10, 10, 10])
        p.set(ex + 1, 16, 11); p.set(ex + 1, 17, 11); p.set(ex, 15, 7)
    # mouth agape
    p.poly([(52, 29), (60, 27), (60, 32), (52, 32)], lambda x, y: 11 if y < 31 else 2)
    p.line(52, 28, 60, 26, 6)
    for x in (54, 57):
        p.set(x, 28, 7)
    return p.finish(), pal


def sand_ray():
    """Sand Ray: a stingray gliding low over the flats, seen from above and
    behind its near wing so the whole kite of the body shows (sprite review
    r1: the side-on hull read as a boat or a hat): a rounded diamond with a
    pointed snout toward the party, the near wingtip curling up mid-beat,
    eyes and spiracles on the head, sand-speckled back, the long whip tail
    trailing with the barb raised."""
    pal = _pal(['#14100c',                                    # 1 outline
                '#4a3c28', '#6e5a3c', '#968058', '#bca67a', '#dcc89c',   # 2-6 back
                '#f2e8d0',                                   # 7 underside / glint
                '#2a2018', '#e0d040',                        # 8 eye dark, 9 eye
                '#8a3a2a', '#c86040',                        # 10-11 barb
                '#5e5040', '#c8b8a0'])                       # 12 shadow on the mud, 13 underside shade
    B = [2, 3, 4, 5, 6]
    p = Paint(80, 56, [B, [10, 11]])
    cx, cy = 44, 26
    L, Wd = 30.0, 17.0                     # half-length along the body, half-span (foreshortened)
    p.blob(cx - 2, 51, 26, 3.5, [12, 12], flat=0.0)          # its shadow on the mud below

    def half_span(u):                      # kite profile: pointed wingtips at u = 0.1
        if u > 1 or u < -0.78:
            return 0.0
        if u >= 0.1:
            return ((1 - u) / 0.9) ** 0.75
        return ((u + 0.78) / 0.88) ** 1.5

    def to_screen(u, v):                   # seen from above and in front: near side (v > 0) lower
        x = cx + u * L + v * 7.0
        y = cy - u * 5.0 + v * 15.0
        if v > 0.6:                        # the near wingtip curls up mid-beat
            y -= (v - 0.6) ** 1.3 * 12
        return x, y

    # tail first (behind): from the rear point, trailing left and arching up, barb raised
    tx, ty = to_screen(-0.78, 0)
    tail = [(tx + 2, ty), (tx - 8, ty + 3), (tx - 16, ty + 1), (tx - 21, ty - 6)]
    p.tube(tail, 2.2, 0.9, B[:3])
    p.poly([(tx - 20, ty - 7), (tx - 22, ty - 14), (tx - 17, ty - 8)], lambda x, y: 11 if x < tx - 19 else 10)
    p.set(tx - 21, ty - 12, 7)

    # the disc: forward-render a fine (u, v) grid so the outline is the true kite
    for iu in range(-100, 101):
        u = iu / 100
        hs = half_span(u)
        if hs <= 0:
            continue
        for iv in range(-100, 101):
            v = iv / 100
            if abs(v) > hs:
                continue
            x, y = to_screen(u, v)
            n = v / hs if hs else 0                 # -1 far edge .. 1 near edge
            dome = math.sqrt(max(0.0, 1 - n * n)) * (1 - abs(u) ** 2 * 0.5)
            curl = max(0.0, v - 0.55) * 1.4         # the raised tip turns its back to the light
            t = 0.18 + dome * 0.62 - n * 0.22 - u * 0.08 + curl
            k = 4 if t > 0.78 else 3 if t > 0.6 else 2 if t > 0.44 else 1 if t > 0.3 else 0
            col = B[k]
            if n > 0.9 and v < 0.6:
                col = 13                            # pale underside showing at the near edge
            p.c.set(int(round(x)), int(round(y)), col)
    # leading-edge ripple on the far wing (lit) and a darker trailing edge
    for k in range(9):
        u = 0.9 - k * 0.2
        x, y = to_screen(u, -half_span(u) * 0.96)
        p.set(x, y + 1, 6)
    # head: a low bulge at the front, eyes set on top, spiracles behind them
    hx, hy = to_screen(0.55, 0)
    p.blob(hx, hy, 8, 4.5, B, rim=2, flat=0.9)
    for dv in (-0.28, 0.24):
        ex, ey = to_screen(0.58, dv)
        p.blob(ex, ey, 1.9, 1.5, [8, 8])
        p.set(ex, ey - 1, 9); p.set(ex + 1, ey - 1, 9); p.set(ex - 1, ey - 1, 7)
        sx, sy = to_screen(0.38, dv * 1.1)
        p.set(sx, sy, 1); p.set(sx + 1, sy, 2)
    # a ridge down the spine to the tail
    for k in range(10):
        x, y = to_screen(0.3 - k * 0.13, 0)
        p.set(x, y, 2)
    # sand speckles on the back
    for (u, v) in ((-0.5, -0.4), (-0.2, -0.6), (0.1, -0.3), (-0.6, 0.3), (0.2, 0.45), (-0.3, 0.2), (0.0, 0.7), (-0.75, -0.1)):
        x, y = to_screen(u, v)
        p.set(x, y, 2); p.set(x + 1, y, 6)
    return p.finish(), pal


def ship_rat():
    """Ship Rat: a wharf rat grown fat on Admiralty biscuit, hunched, ragged
    ear, long naked tail, yellow incisors, a scrap of sailcloth on its back."""
    pal = _pal(['#120c0e',                                    # 1 outline
                '#3a2a24', '#5a4034', '#7e5a46', '#a07a5e', '#c49c7c',   # 2-6 fur
                '#e8d8c0',                                   # 7 glint / cloth light
                '#c07a7a', '#e0a4a0',                        # 8-9 tail and ear skin
                '#e8c040', '#1a1010',                        # 10 teeth, 11 eye
                '#a89a7a', '#7a6e56'])                       # 12-13 sailcloth
    F = [2, 3, 4, 5, 6]
    p = Paint(56, 44, [F, [8, 9], [13, 12]])
    # tail sweeping behind
    p.tube([(14, 34), (6, 36), (3, 28), (8, 20)], 2.4, 0.8, [8, 8, 9])
    for k in range(5):
        p.set(5 + k, 35 - k * 0.5, 8)
    # hind leg and haunch
    p.blob(18, 30, 10, 9, F, rim=2)
    p.tube([(18, 36), (14, 41)], 2.6, 2.0, F[:3])
    # body hunched
    p.blob(28, 26, 14, 10, F, rot=-0.3, rim=2)
    # sailcloth scrap
    p.poly([(20, 18), (32, 15), (34, 24), (22, 26)], lambda x, y: 12 if (x + y) % 5 else 13)
    p.line(20, 18, 32, 15, 7)
    # fur tufts along the spine
    for k in range(6):
        x = 14 + k * 4
        p.line(x, 20 - k * 0.6, x - 2, 17 - k * 0.6, 3)
    # forelegs
    for fx in (34, 40):
        p.tube([(fx, 30), (fx + 2, 38), (fx + 4, 40)], 2.0, 1.4, F[:4])
        for k in range(3):
            p.set(fx + 3 + k, 41, 9)
    # head and snout
    p.blob(42, 22, 8, 6.5, F, rot=0.35, rim=2)
    p.blob(50, 26, 4, 3, F[1:])
    p.blob(53, 26, 1.5, 1.4, [8, 9])                         # nose
    for k in range(3):                                        # whiskers
        p.line(51, 26 + k, 55, 24 + k * 2, 7)
    # ragged ear
    p.blob(38, 14, 4, 4.5, [8, 9, 9]); p.set(39, 11, 0); p.set(40, 12, 0); p.set(38, 10, 0)
    p.c.outline(1) if False else None
    # eye and teeth
    p.c.rect(44, 19, 2, 2, 11); p.set(44, 19, 7)
    p.set(50, 29, 10); p.set(51, 29, 10); p.set(50, 30, 10); p.set(51, 30, 10)
    return p.finish(), pal


def sea_louse():
    """Sea Louse: a dog-sized marine isopod, armoured in overlapping grey
    plates, antennae swept forward, many legs, a pale wet sheen."""
    pal = _pal(['#0c0e12',                                    # 1 outline
                '#2a3038', '#424a56', '#5e6874', '#808a96', '#a8b2bc',   # 2-6 plates
                '#e0e8ec',                                   # 7 sheen
                '#6a5a4a', '#9a8670',                        # 8-9 legs
                '#c03a2a', '#1a1010'])                       # 10 eye, 11 dark
    S = [2, 3, 4, 5, 6]
    p = Paint(60, 40, [S, [8, 9]])
    # legs underneath, two rows
    for k in range(7):
        x = 12 + k * 5.5
        p.line(x, 28, x - 3, 36, 8); p.line(x + 1, 28, x - 2, 36, 9)
    # body plates: overlapping segments, back to front
    for k in range(7):
        x = 12 + k * 5.8
        ry = 9 + 2.5 * math.sin((k + 1) / 8 * math.pi)
        p.blob(x, 24 - ry * 0.2, 5.4, ry, S, rim=2, gloss=0.08)
        p.line(x - 4, 24 - ry + 2, x - 4, 24 + ry * 0.7, 1)
    # tail fan (uropods)
    p.poly([(4, 22), (9, 18), (10, 30), (3, 30)], lambda x, y: 3 if x < 7 else 4)
    p.line(2, 30, 6, 33, 3); p.line(4, 31, 9, 34, 3)
    # head
    p.blob(52, 25, 6, 6.5, S, rim=2)
    p.c.rect(53, 21, 2, 2, 10); p.set(53, 21, 7)
    # antennae swept forward
    p.line(54, 19, 59, 8, 3); p.line(55, 19, 59, 12, 4)
    p.line(56, 28, 59, 33, 8)
    # sheen streaks
    for k in range(6):
        p.set(14 + k * 6, 17 + (k % 2), 7)
    return p.finish(), pal


def barnacle_lurker():
    """Barnacle Lurker: what looks like a barnacle-crusted lump of hull until
    it opens: a crab-like thing wearing a shell of barnacles and timber, one
    huge claw, eyes peering from under the crust, feathery feeding legs."""
    pal = _pal(['#0e0c0a',                                    # 1 outline
                '#2a2018', '#46362a', '#6a5440', '#8e7658', '#b29a78',   # 2-6 timber/crust
                '#e8e0cc', '#c8c0a8', '#9a9282',             # 7-9 barnacles light..dark
                '#4a6a3a', '#6e9a4a',                        # 10-11 weed
                '#c84a2a', '#f08a4a', '#ffd070'])            # 12-14 claw / eye glow
    T = [2, 3, 4, 5, 6]
    K = [12, 12, 13, 13]
    p = Paint(64, 52, [T, [9, 8, 7], K])
    # legs: thick, armoured
    for (hx, fx) in ((20, 10), (26, 18), (40, 46), (46, 54)):
        p.tube([(hx, 38), ((hx + fx) / 2, 34), (fx, 50)], 3.0, 1.6, [2, 3, 12])
    # the crust: a heap of timber and barnacles
    p.blob(32, 30, 22, 14, T, rim=2)
    p.poly([(12, 30), (24, 14), (30, 16), (18, 32)], lambda x, y: 4 if (x + y) % 6 else 3)   # a plank
    p.line(13, 30, 24, 14, 6)
    for (x, y, r) in ((22, 24, 3.5), (32, 19, 4), (40, 23, 3.2), (28, 30, 2.8), (44, 31, 3), (18, 34, 2.6),
                      (36, 34, 2.4), (30, 25, 2.2)):
        p.blob(x, y, r, r * 0.9, [9, 8, 7, 7])
        p.blob(x + 0.3, y - 0.2, r * 0.45, r * 0.4, [1, 2])  # the barnacle's mouth
    for (x, y) in ((16, 28), (38, 16), (48, 27), (26, 40)):
        p.line(x, y, x - 2, y + 6, 10); p.line(x + 1, y, x, y + 5, 11)   # weed
    # eyes glowing from under the crust
    for ex in (40, 45):
        p.c.rect(ex, 37, 2, 2, 14); p.set(ex, 37, 7)
    # the big claw, raised
    p.tube([(46, 36), (52, 30), (54, 22)], 3.4, 3.0, K)
    p.blob(56, 14, 7, 9, K, rot=0.2, gloss=0.08)
    p.poly([(55, 4), (62, 2), (60, 10)], lambda x, y: 13)
    p.poly([(58, 12), (63, 9), (62, 16)], lambda x, y: 12)
    for (x, y) in ((54, 12), (57, 18), (53, 16)):
        p.blob(x, y, 1.6, 1.4, [8, 7])                        # barnacles on the claw too
    # feathery feeding legs (cirri) curling out of the front
    for k in range(4):
        p.line(36 + k * 2, 40, 40 + k * 3, 46 - k, 7)
    return p.finish(), pal


def bilge_queen():
    """The Bilge Queen: a giant isopod coiled half around the mainmast stump,
    head and forelegs reared toward the party. Overlapping plates, a pale
    belly of many legs, antennae like oars, a brood of young on her back."""
    pal = _pal(['#0a0a0e',                                    # 1 outline
                '#222630', '#363c4a', '#4e5664', '#6a7482', '#8e98a4', '#b6c0c8',   # 2-7 plates
                '#e4ecee',                                   # 8 sheen
                '#5a4a3a', '#846e56', '#b09a7a',             # 9-11 legs / belly
                '#7a2a26', '#c0402e', '#ff8a50',             # 12-14 eyes, mouth
                '#6a4a2a'])                                  # 15 mast timber
    S = [2, 3, 4, 5, 6, 7]
    L = [9, 10, 11]
    p = Paint(104, 80, [S, L])
    # the mast stump behind her: a shaded timber, snapped off in a slant with
    # pale splinters, two iron hoops, and a shadow pooled at its foot
    p.blob(37, 61, 15, 4, [2, 2, 2])
    jag = [0, -3, 1, -5, -2, 2, -6, -1, 3, -4, 0, 2, -2, 4, 1, 3, 0, 5, 2]
    for i, x in enumerate(range(27, 46)):
        rel = i / 18
        col = 11 if rel < 0.18 else 10 if rel < 0.42 else 15 if rel < 0.72 else 9
        top = int(20 + 9 * rel + jag[i])
        for y in range(top, 61):
            c = col
            if i % 4 == 2 and 0.2 < rel < 0.9 and (y + i) % 7 != 0:
                c = 9 if col != 9 else 1                   # grain
            p.set(x, y, c)
        for y in range(top, top + 2):                      # fresh-broken wood is pale
            p.set(x, y, 11 if rel < 0.7 else 10)
        if jag[i] <= -4:                                   # long splinters
            p.line(x, top, x - 1, top - 4, 11)
    for hy in (34, 49):                                    # iron hoops
        for i, x in enumerate(range(27, 46)):
            rel = i / 18
            p.set(x, hy, 6 if rel < 0.25 else 4 if rel < 0.6 else 3)
            p.set(x, hy + 1, 3 if rel < 0.6 else 2)
    # the coil: tail segments around the base of the mast
    for k in range(9):
        a = math.pi * 0.95 - k * 0.32
        x = 36 + 30 * math.cos(a)
        y = 62 + 10 * math.sin(a)
        p.blob(x, y, 8, 7, S, rim=2, gloss=0.05)
        p.line(x - 6, y - 4, x - 5, y + 4, 1)
    # legs along the coil
    for k in range(10):
        x = 10 + k * 7
        p.line(x, 66, x - 3, 76, 9); p.line(x + 1, 66, x - 2, 76, 10)
    # the reared front: segments climbing up to the right
    rise = [(66, 60), (72, 52), (77, 44), (81, 36), (84, 29)]
    for i, (x, y) in enumerate(rise):
        r = 11 - i * 0.6
        # belly legs under each segment, reaching
        p.line(x + 4, y + 6, x + 12, y + 12 - i, 9)
        p.line(x + 5, y + 6, x + 13, y + 10 - i, 10)
        p.blob(x, y, r, r * 0.8, S, rot=-0.7, rim=2, gloss=0.06)
        p.line(x - r * 0.6, y - r * 0.5, x + r * 0.2, y + r * 0.7, 1)
    p.blob(78, 50, 5, 9, L, rot=-0.6)                         # pale underside showing
    # head
    p.blob(90, 22, 10, 9, S, rot=0.2, rim=2, gloss=0.05)
    for ex in (88, 94):                                       # compound eyes
        p.blob(ex, 18, 2.6, 2.2, [12, 13, 13])
        p.set(ex, 17, 14); p.set(ex - 1, 17, 8)
    # mandibles
    p.poly([(92, 28), (101, 30), (96, 33)], lambda x, y: 12)
    p.poly([(88, 29), (96, 34), (90, 34)], lambda x, y: 13)
    p.set(97, 30, 8)
    # antennae like oars, swept back over the mast
    p.line(86, 14, 64, 2, 3); p.line(87, 14, 66, 3, 4)
    p.line(93, 13, 103, 0, 3); p.line(94, 13, 103, 2, 4)
    # forelegs raised, hooked
    for (x0, y0, x1, y1) in ((84, 32, 98, 40), (80, 38, 94, 48)):
        p.tube([(x0, y0), ((x0 + x1) / 2 + 2, y0 - 2), (x1, y1)], 2.0, 1.2, L)
        p.set(x1 + 1, y1 + 1, 1)
    # her brood: small pale lice clinging to her back
    for (x, y) in ((20, 52), (48, 54), (70, 44), (60, 58)):
        p.blob(x, y, 3, 2, [6, 7, 8])
        p.line(x - 2, y, x + 2, y, 3)
    return p.finish(), pal


PAINTED_CH2 = {
    'crab:sand': flats_crab,
    'gull:brown': _skua,
    'eel:grey': stranded_eel,
    'slime:sand': _dune_slime,
    'fish:mud': mudskipper,
    'ray:sand': sand_ray,
    'rat:brown': ship_rat,
    'louse:grey': sea_louse,
    'lurker:barnacle': barnacle_lurker,
    'isopod_boss:bilge': bilge_queen,
}
