"""Hand-composed battle pictures for the Chapter 6 tower trash: the twelve
enemies of Skerry Light, Gale Rock, the Veil Lantern and the Mire that were
still drawn by the sculpt renderer (sprite review r1, P1-1).

Same style rules as painted_ch1.py: clean bands, light from the upper left,
a reflected rim lower right, selective outline, readable eyes, 1-2 sharp
accents. Pictures face right, toward the party. Each function returns
(Canvas, 16-colour palette). Normal enemies stay about 44-64 px so a
three-picture formation fits the 384 enemy tiles.

Run `python3 tools/art/painted_ch6b.py out.png` for a preview sheet (3x and
the 1x play size underneath).
"""

import math

from painted_ch1 import Paint, _pal


def _arc(cx, cy, r, a0, a1, n):
    return [(cx + math.cos(a0 + (a1 - a0) * k / (n - 1)) * r,
             cy + math.sin(a0 + (a1 - a0) * k / (n - 1)) * r) for k in range(n)]


# ===========================================================================
# Skerry Light (fire)
# ===========================================================================
def magma_crab():
    """Magma Crab: a crab whose shell is a crust of black basalt split by
    glowing seams, the claw tips red-hot, smoke curling off the back.
    Lower and broader than the Shore Crab, both claws up and open."""
    pal = _pal(['#0c0606',                                   # 1 outline
                '#1c1416', '#2e2224', '#463436', '#62504c', '#86726a',   # 2-6 basalt
                '#6a1008', '#b8300a', '#f06a18', '#ffb040', '#fff2a8',   # 7-11 magma
                '#3a2a26',                                   # 12 underside
                '#4c4446', '#7a7070'])                       # 13-14 smoke
    B = [2, 3, 4, 5, 6]
    p = Paint(66, 48, [B])
    # smoke off the back
    for k, (x, y, r) in enumerate(((14, 8, 3.2), (10, 4, 2.6), (17, 3, 2.0), (7, 0.5, 1.6))):
        p.blob(x, y, r, r * 0.8, [13, 14], flat=0.2)
    # far legs
    for hx, kx, fx in ((14, 5, 2), (19, 10, 8), (24, 16, 15)):
        p.tube([(hx, 31), (kx, 21), (fx, 45)], 2.2, 0.7, [2, 2, 3])
    # shell: wide, low, with three plates
    p.blob(28, 28, 21, 10, B, rim=7)
    p.blob(25, 23, 11, 4.5, B[2:])
    for k in range(6):                                      # crusty knobs on the rim
        p.blob(11 + k * 6.5, 20 - math.sin(k / 5 * math.pi) * 3.5, 2.6, 2.0, B[1:])
    # glowing seams: plates split by magma, brightest at the crown
    seams = [[(10, 27), (16, 24), (22, 25), (27, 21), (31, 23)],
             [(31, 23), (36, 20), (42, 22)],
             [(22, 25), (24, 31), (21, 35)],
             [(36, 20), (38, 26), (44, 30)],
             [(16, 24), (14, 30)]]
    for s in seams:
        for (a, b) in zip(s, s[1:]):
            p.line(a[0], a[1], b[0], b[1], 8)
        for (x, y) in s[1:-1]:
            p.set(x, y, 10)
    for (x, y) in ((27, 21), (31, 23), (36, 20)):
        p.set(x, y - 1, 9); p.set(x, y, 11)
    p.poly([(9, 33), (46, 33), (42, 38), (13, 38)], lambda x, y: 12 if y > 35 else 2)
    for x in range(14, 42, 4):                               # heat glow under the belly
        p.set(x, 38, 7)
    # near legs
    for hx, kx, fx in ((18, 9, 6), (40, 51, 56)):
        p.tube([(hx, 35), (kx, 25), (fx, 47)], 2.7, 0.8, B[:4])
        p.line(kx - 1, 25, kx + 1, 25, 8)
    # eyestalks: short, eyes glowing coals
    for sx in (33, 39):
        p.tube([(sx, 19), (sx + 1, 12)], 1.4, 1.2, B[:3])
        p.blob(sx + 1.4, 10.5, 2.4, 2.4, [7, 9, 10], flat=0.0)
        p.set(sx + 2, 10, 11); p.set(sx + 1, 11, 1)
    # mouth: a molten drip
    p.line(44, 28, 46, 29, 9); p.set(46, 30, 8); p.set(46, 31, 7)

    # picker claw, low and forward
    p.tube([(41, 32), (48, 34)], 2.4, 2.2, B)
    p.blob(52, 34, 4.4, 3.4, B, rim=7)
    p.line(55, 32, 60, 31, 5); p.line(55, 36, 59, 37, 4)
    p.set(60, 31, 9); p.set(59, 37, 8)
    p.line(52, 32, 52, 36, 8)
    # crusher claw: arm up off the shell, heavy palm, open pincers, red-hot tips
    p.tube([(38, 24), (44, 18), (47, 14)], 3.4, 3.0, B)
    p.line(41, 21, 45, 17, 8)
    p.blob(52, 11, 8.5, 6.5, B, rot=-0.45, rim=7)
    p.line(48, 9, 51, 14, 8); p.line(51, 14, 55, 13, 8); p.set(51, 14, 10)
    for k in range(11):                                    # upper finger (dactyl), hooked
        a = k / 10
        p.blob(57 + a * 8, 4 - math.sin(a * 2.5) * 3 + a * 3, 2.6 - a * 1.6, 2.2 - a * 1.3, B)
    for k in range(9):                                     # lower finger
        a = k / 8
        p.blob(58 + a * 7, 14 - a * 3, 2.4 - a * 1.4, 2.0 - a * 1.1, B[:4])
    for k in range(8):                                     # the gap, glowing inside
        p.set(59 + k, 9 - k * 0.1, 1 if k > 4 else 7)
    p.blob(65, 5, 1.5, 1.4, [8, 9, 10]); p.blob(65, 11, 1.3, 1.2, [8, 9])
    return p.finish(), pal


def salamander():
    """Salamander: a long fire lizard low on splayed legs, head reared up with
    the jaw open, a ragged crest of flame running down the spine to a
    burning tail tip. Red back, yellow belly, black spots."""
    pal = _pal(['#120604',                                   # 1 outline
                '#4a0c08', '#7e1a0c', '#b83414', '#e8621e', '#ff9a3a',   # 2-6 red hide
                '#c88a1a', '#f0c040', '#fff090',             # 7-9 belly yellow
                '#ffd060', '#fff8d0',                        # 10-11 flame core
                '#ff7020',                                   # 12 flame
                '#1a0c0a',                                   # 13 spots
                '#fff0e0', '#40100a'])                       # 14 teeth / eye shine, 15 mouth
    R = [2, 3, 4, 5, 6]
    Y = [7, 8, 9]
    p = Paint(66, 40, [R, Y])
    # tail: long curl to the left, up at the tip
    tail = [(22, 30), (14, 33), (6, 31), (2, 25), (5, 19)]
    p.tube(tail, 4.2, 1.4, R)
    # far legs
    p.tube([(24, 30), (20, 36), (16, 38)], 2.2, 1.6, [2, 3, 3])
    p.tube([(44, 30), (42, 36), (39, 38)], 2.2, 1.6, [2, 3, 3])
    # body: long, low
    p.blob(34, 28, 15, 6.5, R, rim=7)
    p.blob(36, 32, 12, 2.6, Y)                                  # belly
    # neck and reared head
    p.tube([(46, 27), (51, 21), (54, 17)], 5.0, 4.2, R)
    p.blob(56, 15, 6.5, 4.6, R, rot=-0.25, rim=7)
    # open jaw: lower jaw yellow, teeth, dark mouth
    p.poly([(55, 18), (65, 16), (64, 19), (56, 22)], 15)
    p.poly([(55, 20), (64, 19), (62, 22), (55, 23)], lambda x, y: 8 if y < 22 else 7)
    for x in (58, 61, 63):
        p.set(x, 17, 14); p.set(x - 1, 19, 14)
    p.poly([(56, 12), (65, 14), (65, 16), (56, 17)], lambda x, y: 5 if y < 14 else 4)  # snout
    p.set(63, 14, 1)                                            # nostril
    # eye: yellow slit with a brow ridge
    p.blob(55, 12, 1.9, 1.7, [8, 9], flat=0.0)
    p.set(56, 12, 1); p.set(56, 11, 1); p.set(54, 11, 14)
    p.line(52, 10, 57, 9, 1)
    # spots
    for (x, y) in ((24, 25), (30, 24), (36, 23), (42, 24), (28, 29), (40, 28), (49, 22), (15, 30), (8, 29)):
        p.blob(x, y, 1.4, 1.0, [13, 13], flat=0.0)
    # near legs, splayed, clawed
    for (hx, hy, kx, ky, fx, fy) in ((28, 31, 24, 34, 22, 39), (44, 31, 48, 34, 51, 39)):
        p.tube([(hx, hy), (kx, ky), (fx, fy)], 2.8, 2.0, R[:4])
        for d in (-2, 0, 2):
            p.line(fx, fy, fx + d + 1, fy + 1, 2)
    # flame crest along the spine and tail: tongues leaning back (left)
    spine = [(54, 10), (50, 15), (46, 20), (40, 21), (34, 21), (28, 22), (22, 24), (16, 27), (9, 27), (4, 22)]
    H = [7, 4, 9, 5, 11, 6, 8, 3, 6, 4]
    for k, (x, y) in enumerate(spine):
        h = H[k]
        lean = 3 + h * 0.4
        wob = 1.5 if k % 2 else -1.0
        p.tube([(x, y + 1), (x - lean * 0.4 + wob, y - h * 0.55), (x - lean, y - h)],
               2.0 + h * 0.12, 0.5, [7, 12, 10] if h > 5 else [7, 12])
        if h > 6:
            p.tube([(x, y), (x - lean * 0.3, y - h * 0.45)], 1.0, 0.5, [10, 11])
        p.set(x - 1, y - 1, 8)
    # tail tip burning
    p.blob(5, 15, 3.2, 4.4, [12, 10, 11], flat=0.0)
    p.tube([(5, 13), (3, 8), (6, 3)], 1.8, 0.5, [12, 10])
    p.set(5, 15, 11)
    # a spark spat from the jaw
    for (x, y, c) in ((65, 22, 10), (63, 25, 12), (66, 19, 11)):
        p.set(x, y, c)
    return p.finish(), pal


def coral_golem():
    """Coral Golem: a hulk of brain coral and fire coral built round a
    keeper's broken lamp: a hunched barrel body with no neck, huge knuckled
    arms of branching coral, sea fans for shoulder plates, anemones and kelp
    hanging, the lamp glowing in the chest."""
    pal = _pal(['#14060c',                                   # 1 outline
                '#5a1c2a', '#94384a', '#cc6062', '#f09078', '#ffc4a0',   # 2-6 coral pink-red
                '#c86a1a', '#f0a030',                        # 7-8 fire coral orange
                '#e8e0c0',                                   # 9 bleached tips
                '#1e4a3a', '#3a7a52',                        # 10-11 kelp
                '#ffe080', '#fff8d8',                        # 12-13 lamp glow
                '#5a2a6a', '#a05ab0'])                       # 14-15 anemone violet
    C = [2, 3, 4, 5, 6]
    O = [7, 8, 9]
    p = Paint(64, 64, [C, O, [10, 11]])
    # far arm (left), hanging to the ground
    p.tube([(18, 24), (11, 38), (10, 52)], 5.0, 4.4, [2, 3, 3, 4])
    p.blob(10, 55, 5.5, 4.8, [2, 3, 4])
    # legs: short stumps
    p.tube([(24, 46), (22, 60)], 6.0, 6.2, C[:4])
    p.tube([(38, 46), (40, 60)], 6.0, 6.2, C[:4])
    p.blob(22, 61, 7, 2.6, [2, 3]); p.blob(40, 61, 7, 2.6, [2, 3])
    # body: barrel, leaning forward
    p.blob(31, 34, 16, 15, C, rot=0.2, rim=14, flat=0.9)
    # brain-coral grooves on the body: wavy ridges
    for k in range(5):
        y0 = 24 + k * 5
        for x in range(18, 44):
            y = y0 + math.sin(x * 0.7 + k) * 1.3
            v = p.get(x, y)
            if v in (4, 5, 6):
                p.set(x, y, v - 1)
    # head: a low knob of coral sunk between the shoulders, two lamp-lit eyes
    p.blob(37, 18, 8, 6.5, C, rim=14)
    for k in range(3):
        for x in range(31, 44):
            y = 15 + k * 2.5 + math.sin(x * 0.9 + k) * 0.8
            if p.get(x, y) in (4, 5):
                p.set(x, y, 3)
    p.poly([(36, 17), (46, 16), (46, 21), (37, 21)], 1)          # deep brow socket
    p.blob(40, 19, 1.5, 1.2, [12, 13], flat=0.0)
    p.blob(44, 18.6, 1.3, 1.1, [12, 13], flat=0.0)
    p.set(40, 18, 13); p.set(44, 18, 13)
    p.line(39, 23, 45, 22, 2)                                    # a hard mouth line
    # sea-fan shoulder plate and fire-coral antlers
    p.blob(22, 20, 7, 5, O, rot=-0.4)
    for k in range(6):
        a = -2.4 + k * 0.28
        p.line(22, 21, 22 + math.cos(a) * 10, 21 + math.sin(a) * 9, 7)
    for (base, br) in (((26, 14), [(-0.6, 9), (-1.2, 7), (-0.2, 6)]), ((44, 13), [(-1.9, 8), (-1.4, 9), (-2.4, 5)])):
        for (a, L) in br:
            ex, ey = base[0] + math.sin(a) * -L * 0.6, base[1] - L
            ex = base[0] + math.cos(a) * L
            ey = base[1] + math.sin(a) * L
            p.tube([base, (ex, ey)], 1.8, 1.0, O)
            p.set(ex, ey, 9)
    # chest: the keeper's lamp grown into the coral, glowing
    p.blob(33, 34, 5.5, 5.5, [2, 2], flat=0.0)
    p.blob(33, 34, 4.0, 4.0, [7, 8, 12, 13], flat=0.0)
    p.set(32, 33, 13); p.set(31, 32, 13)
    # anemones on the belly and hip
    for (x, y) in ((22, 40), (42, 42), (27, 46)):
        p.blob(x, y, 2.6, 2.0, [14, 15])
        for d in (-2, 0, 2):
            p.set(x + d, y - 2, 15)
    # near arm: huge, branching coral club reaching forward
    p.tube([(44, 26), (52, 34), (54, 44)], 5.6, 5.0, C)
    p.blob(55, 49, 7.5, 6.5, C, rim=14)
    for (dx, dy) in ((-4, 5), (0, 6), (4, 5)):                   # knuckles
        p.blob(55 + dx, 52 + dy * 0.5, 2.4, 2.0, C[1:])
    for (a, L) in ((-0.9, 7), (-0.3, 8), (0.4, 6)):              # branches off the forearm
        bx, by = 52, 37
        p.tube([(bx, by), (bx + math.cos(a) * L, by + math.sin(a) * L)], 1.6, 0.9, O)
        p.set(bx + math.cos(a) * L, by + math.sin(a) * L, 9)
    # kelp hanging off the arms
    for pts in ([(18, 26), (15, 34), (17, 42)], [(48, 30), (46, 40), (48, 46)], [(30, 47), (29, 55)]):
        p.tube(pts, 1.2, 0.8, [10, 11])
    return p.finish(), pal


# ===========================================================================
# Gale Rock (storm)
# ===========================================================================
def storm_gull():
    """Storm Gull: a slate-dark petrel of the squalls, sleeker than the shore
    gulls, wings swept back in a stoop, white breast, the beak open, and
    static crawling along the wing edges in yellow-white sparks."""
    pal = _pal(['#0a0c14',                                   # 1 outline
                '#1a2234', '#2a3650', '#3e4e6e', '#5a6e90', '#8094b4',   # 2-6 slate
                '#c8d0dc', '#f4f6fa',                        # 7-8 white breast
                '#c89a2a', '#7a5a14',                        # 9-10 beak
                '#fff27a', '#ffffff', '#7ad8ff',             # 11-13 static
                '#20283a', '#e8f0ff'])                       # 14 wing tip, 15 eye
    S = [2, 3, 4, 5, 6]
    W = [7, 8]
    p = Paint(64, 50, [S, W])
    # far wing: swept up and back
    p.poly([(30, 22), (8, 2), (4, 6), (24, 26)], 3)
    for k in range(5):
        x, y = 8 + k * 4, 3 + k * 4.2
        p.tube([(x, y), (x - 6, y + 2)], 1.6, 0.6, [2, 3])
    # body: a torpedo, tilted down toward the party
    p.blob(32, 28, 14, 7, S, rot=0.22, rim=13)
    p.blob(35, 32, 10, 4.2, W, rot=0.22)                         # white breast
    # tail: forked, swept back
    p.poly([(20, 24), (6, 22), (12, 27), (4, 30), (20, 30)], 2)
    p.line(6, 22, 12, 27, 14); p.line(4, 30, 12, 27, 14)
    # head and neck
    p.blob(47, 31, 7, 6, S, rim=13)
    p.blob(45, 28, 4, 2.4, S[3:])
    # beak: hooked, open
    p.poly([(52, 30), (62, 32), (60, 34), (53, 33)], 9)
    p.poly([(53, 34), (60, 35), (58, 37), (53, 36)], 10)
    p.set(61, 33, 10); p.set(62, 33, 1)
    # eye: white ring with a black pupil, a scowl
    p.blob(49, 29, 1.8, 1.8, [15, 15], flat=0.0)
    p.set(50, 29, 1); p.set(50, 30, 1)
    p.line(46, 27, 51, 27, 1)
    # near wing: long, swept back over the body
    root = (38, 24)
    p.poly([root, (22, 4), (14, 2), (16, 10), (28, 26)], lambda x, y: 4 if y < 14 else 5)
    p.tube([root, (30, 12), (16, 1)], 2.8, 1.2, S[1:])
    for k in range(6):                                          # primaries
        x, y = 15 + k * 2.4, 3 + k * 3.6
        p.tube([(x, y), (x - 9 + k, y + 3)], 1.8, 0.6, [14, 2, 3])
    # legs tucked, talons forward
    p.line(36, 35, 40, 39, 10); p.line(40, 39, 43, 39, 9)
    # static crawling along the edges of both wings
    bolts = [[(30, 12), (27, 9), (29, 7), (25, 4)], [(22, 4), (19, 1), (21, 0)],
             [(10, 4), (7, 7), (9, 9)], [(18, 26), (15, 29), (17, 31), (14, 34)]]
    for b in bolts:
        for (a, c) in zip(b, b[1:]):
            p.line(a[0], a[1], c[0], c[1], 11)
        p.set(b[-1][0], b[-1][1], 12)
    for (x, y) in ((33, 10), (12, 0), (26, 19), (6, 12), (44, 22)):
        p.set(x, y, 13)
    return p.finish(), pal


def volt_jelly():
    """Volt Jelly: a box jelly charged like a storm jar: a squarish yellow
    bell lit from inside by a coiled filament, four heavy corner tentacles
    knotted with spark nodes, and an arc jumping between two of them."""
    pal = _pal(['#14100a',                                   # 1 outline
                '#5a4410', '#8a6a18', '#c0961e', '#e8c43a', '#fff07a',   # 2-6 bell amber-yellow
                '#fffbe0',                                   # 7 glint
                '#ffffff', '#9ae8ff', '#4aa8e8',             # 8-10 arc
                '#8a7430', '#c8b050', '#f0e090',             # 11-13 tentacles
                '#ff9a2a', '#3a2a10'])                       # 14 filament, 15 inner shadow
    Y = [2, 3, 4, 5, 6]
    T = [11, 12, 13]
    p = Paint(44, 60, [Y, T])
    # tentacles: four heavy corner ones and thin ones between, swaying right
    for k, x0 in enumerate((8, 16, 27, 35)):
        pts = [(x0, 26)]
        for j in range(1, 6):
            pts.append((x0 + math.sin(j * 1.1 + k) * 2.5 + j * 0.8, 26 + j * 6))
        p.tube(pts, 2.2, 1.0, T if k in (0, 3) else T[:2])
        for j in (2, 4):                                          # spark nodes
            p.blob(pts[j][0], pts[j][1], 1.6, 1.6, [5, 6, 7], flat=0.0)
    for x0 in (12, 22, 31):
        pts = [(x0, 27)] + [(x0 + math.sin(j * 1.3 + x0) * 2 + j * 0.6, 27 + j * 5) for j in range(1, 6)]
        for (a, b) in zip(pts, pts[1:]):
            p.line(a[0], a[1], b[0], b[1], 11)
    # bell: squarish box, flattened top, frilled bottom edge
    p.blob(22, 16, 16, 13, Y, flat=0.4, rim=15, mask=lambda x, y: y < 27)
    for x in range(6, 39):
        y = 26 + (1 if (x // 3) % 2 else 0)
        if p.get(x, y - 1):
            p.set(x, y, 3); p.set(x, y + 1, 2)
    # translucency: a darker inner bell and the coiled filament inside
    p.blob(22, 18, 10, 7.5, [4, 5, 5], flat=0.2, mask=lambda x, y: y < 26)
    coil = [(14 + k * 0.9, 18 + math.sin(k * 0.9) * 3.4) for k in range(18)]
    for (a, b) in zip(coil, coil[1:]):
        p.line(a[0], a[1], b[0], b[1], 14)
    for (x, y) in coil[::4]:
        p.set(x, y, 7)
    # gloss on the dome
    p.blob(14, 9, 4, 2.4, [6, 7], flat=0.0)
    p.set(12, 8, 8)
    # eye-spots along the rim (box jellies have them)
    for x in (10, 22, 34):
        p.blob(x, 24, 1.1, 1.1, [1, 1]); p.set(x, 23, 7)
    # arc between the two right tentacles and a spark off the bell
    arc = [(29, 38), (32, 36), (31, 40), (35, 39), (34, 43), (38, 42)]
    for (a, b) in zip(arc, arc[1:]):
        p.line(a[0], a[1], b[0], b[1], 9)
    for (x, y) in arc[1:-1]:
        p.set(x, y, 8)
    for (x, y, c) in ((40, 6, 9), (41, 4, 8), (42, 7, 10), (3, 12, 9), (2, 10, 8)):
        p.set(x, y, c)
    return p.finish(), pal


def _wing(p, root, tip, back, ramp, nfeath, flen, lead=None):
    """A wing as a fan: leading edge root->tip, feathered trailing edge from
    the tip back to `back` (shared by the harpy and the gulls)."""
    (rx, ry), (tx, ty), (bx, by) = root, tip, back
    p.poly([root, tip, back], ramp[1])
    for k in range(nfeath):
        f = k / max(1, nfeath - 1)
        x = tx + (bx - tx) * f
        y = ty + (by - ty) * f
        a = math.atan2(by - ty, bx - tx) + (1.1 if (bx - tx) < 0 else -1.1)
        a = math.atan2(by - ry, bx - rx) * 0 + math.atan2(y - ry, x - rx)
        L = flen * (1 - 0.45 * f)
        p.tube([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], 2.2, 0.7, ramp[:3])
    p.tube([root, ((rx + tx) / 2, (ry + ty) / 2 - 1.5), tip], 3.0, 1.3, lead or ramp)


def gale_harpy():
    """Gale Harpy: a storm-hag of the tower top: grey wings for arms flung
    wide, a pale fierce face in profile, a mane of white hair blown back,
    a feathered body and hooked yellow talons reaching for the party."""
    pal = _pal(['#0c0a12',                                   # 1 outline
                '#22263a', '#363c56', '#50587a', '#727c9e', '#9aa4c2',   # 2-6 storm feathers
                '#9a9eb4', '#d0d4e0', '#f8f8ff',             # 7-9 white hair
                '#b07a5e', '#e8b090',                        # 10-11 skin
                '#e0b030', '#8a6414',                        # 12-13 talons
                '#d02838',                                   # 14 eye / mouth red
                '#7a4a9a'])                                  # 15 violet crest
    F = [2, 3, 4, 5, 6]
    HR = [7, 8, 9]
    p = Paint(62, 62, [F, HR, [10, 11]])
    # far wing, up and back (dark)
    _wing(p, (28, 24), (6, 3), (14, 28), [2, 2, 3, 3], 6, 9)
    # tail feathers
    for k in range(4):
        p.tube([(28, 42), (16 - k, 48 + k * 3)], 2.6, 0.8, F[:4])
    # body: feathered torso, upright, leaning in
    p.blob(32, 35, 8.5, 11, F, rot=-0.3, rim=15)
    p.blob(35, 28, 5, 5, [10, 11], rot=-0.3)                     # bare chest / throat
    for k in range(4):                                            # feather scallops
        for x in range(26, 40, 3):
            y = 36 + k * 3 + (x % 2)
            if p.get(x, y) in (3, 4, 5, 6):
                p.set(x, y, 2)
    # legs and talons, reaching forward
    p.tube([(30, 44), (32, 51), (36, 56)], 2.4, 1.8, [2, 3, 3])
    p.tube([(35, 43), (41, 48), (47, 51)], 2.6, 2.0, F[:4])
    for (x, y) in ((47, 51), (36, 56)):
        for d in (-2, 0, 2):
            p.line(x, y, x + 3, y + d + 1, 12)
            p.set(x + 3, y + d + 1, 13)
    # near wing-arm, raised high behind the head and forward
    _wing(p, (36, 27), (60, 2), (54, 34), [3, 4, 5, 6], 7, 10)
    p.line(60, 2, 61, 0, 12); p.line(60, 2, 61, 5, 12); p.line(59, 3, 58, 6, 12)   # wrist claws
    # hair: thick locks streaming back in the wind
    for k, (dy, L) in enumerate(((-6, 18), (-3, 22), (0, 20), (3, 16), (6, 12))):
        y0 = 15 + dy
        p.tube([(42, y0), (33, y0 - 3 + k), (42 - L, y0 + 1 + k * 0.6)], 3.2, 0.7, HR)
    # head in profile facing right
    p.blob(44, 16, 6.0, 7.0, [10, 10, 11], rim=10)
    p.tube([(39, 10), (45, 8), (50, 11)], 2.6, 1.4, HR)          # hair over the brow
    p.poly([(49, 15), (53, 17), (49, 19)], 10)                    # sharp nose
    p.blob(47, 14.5, 1.4, 1.2, [14, 14], flat=0.0)                 # red eye
    p.set(48, 14, 9); p.set(47, 15, 1)
    p.line(45, 12, 49, 13, 1)                                     # brow
    p.line(46, 20, 50, 21, 14); p.set(49, 20, 9)                  # snarl and fang
    p.tube([(41, 9), (38, 2), (40, 0)], 1.4, 0.6, [15, 15])       # violet crest feather
    return p.finish(), pal

# ===========================================================================
# Veil Lantern (light)
# ===========================================================================
def prism_wisp():
    """Prism Wisp: a flame of split light that has come loose from the lens:
    a crystal shard at the heart, a teardrop of white fire around it with a
    rainbow fringe, two cold eye glints, sparks trailing below."""
    pal = _pal(['#100a20',                                   # 1 outline
                '#3a2a6a', '#6a4aa8', '#a07ad8', '#d0b0f4', '#f4e8ff',   # 2-6 violet flame
                '#ffffff',                                   # 7 white core
                '#ff6a8a', '#ffb050', '#fff070', '#70f0b0', '#60b0ff',   # 8-12 prism fringe
                '#2a2050', '#c8f0ff'])                       # 13 eye dark, 14 shard face
    V = [2, 3, 4, 5, 6]
    p = Paint(40, 52, [V])
    # trailing sparks below
    for k, (x, y) in enumerate(((18, 48), (22, 51), (15, 44), (26, 46), (20, 43), (12, 50))):
        p.set(x, y, (8, 9, 10, 11, 12, 6)[k])
    # the flame: a teardrop, tip flicking up and back (left)
    p.blob(20, 30, 12, 12, V, rim=12, flat=0.8)
    for k in range(14):
        f = k / 13
        x = 20 - f * 7 + math.sin(f * 5) * 2
        y = 22 - f * 20
        p.blob(x, y, 9.5 * (1 - f) + 1, 6 * (1 - f) + 1.2, V[1:], flat=0.8)
    for (x, y, h) in ((10, 26, 8), (28, 24, 7), (31, 32, 5)):  # side tongues
        p.tube([(x, y + 3), (x - 1, y - h * 0.5), (x - 3, y - h)], 2.2, 0.5, V[2:])
    # inner glow
    p.blob(20, 31, 7, 8, [5, 6, 7], flat=0.0)
    # the crystal shard at the heart: a tall hexagon, faces lit and dark
    sh = [(20, 21), (24, 26), (24, 36), (20, 41), (16, 36), (16, 26)]
    p.poly(sh, lambda x, y: 14 if x < 20 else 4)
    p.line(20, 21, 20, 41, 6)
    for (a, b) in zip(sh, sh[1:] + sh[:1]):
        p.line(a[0], a[1], b[0], b[1], 2)
    p.set(18, 25, 7); p.set(17, 27, 7)
    # rainbow fringe down the right side (the light splitting)
    for k, col in enumerate((8, 9, 10, 11, 12)):
        for t in range(9):
            a = -0.6 + t * 0.18
            x = 20 + math.cos(a) * (12.6 + k * 0.6)
            y = 30 + math.sin(a) * (12.6 + k * 0.6)
            if p.get(x, y) == 0 or k == 0:
                p.set(x, y, col)
    # eyes: two cold glints either side of the shard
    p.blob(13, 30, 1.6, 2.2, [13, 13], flat=0.0); p.set(13, 29, 7)
    p.blob(27, 30, 1.6, 2.2, [13, 13], flat=0.0); p.set(27, 29, 7)
    return p.finish(), pal


def glass_golem():
    """Glass Golem: a giant assembled from the tower's broken lens panes and
    kiln glass, held with lead: angular shard shoulders, a narrow waist,
    great slab fists, every pane catching the light differently, and one
    round lens for an eye."""
    pal = _pal(['#080c14',                                   # 1 outline
                '#1a3040', '#2a5060', '#3e7a86', '#68aab0', '#a8dcd8',   # 2-6 green-blue glass
                '#e8fff8',                                   # 7 glint
                '#3a3a48', '#6a6a7a',                        # 8-9 lead came
                '#ffd060', '#fff8c0',                        # 10-11 lens eye
                '#7a5ab0', '#b08ae0',                        # 12-13 violet pane
                '#c8f0ff', '#ff8aa0'])                       # 14 pale pane, 15 refraction pink
    G = [2, 3, 4, 5, 6]
    p = Paint(60, 64, [G, [12, 13]])

    def pane(pts, light, base=None):
        """A flat glass pane: lit by its facing (light 0..1), lead edges."""
        ramp = base or G
        col = ramp[min(len(ramp) - 1, int(light * len(ramp)))]
        p.poly(pts, col)
        for (a, b) in zip(pts, pts[1:] + pts[:1]):
            p.line(a[0], a[1], b[0], b[1], 8)
        # a glint stripe on the lit panes
        if light > 0.55:
            x0, y0 = pts[0]
            p.line(x0 + 2, y0 + 2, x0 + 4, y0 + 5, 7)

    # far arm: hanging slab
    pane([(14, 22), (20, 22), (16, 44), (8, 44)], 0.25)
    pane([(6, 44), (17, 44), (17, 54), (5, 54)], 0.2)
    # legs: two tapered columns
    pane([(22, 44), (30, 44), (29, 60), (21, 60)], 0.35)
    pane([(32, 44), (40, 44), (42, 60), (33, 60)], 0.55)
    pane([(19, 60), (31, 60), (31, 63), (18, 63)], 0.15)
    pane([(32, 60), (44, 60), (45, 63), (32, 63)], 0.25)
    # waist and torso: an inverted wedge of panes
    pane([(24, 38), (38, 38), (36, 46), (25, 46)], 0.3)
    pane([(16, 16), (30, 14), (28, 30), (20, 38)], 0.85)
    pane([(30, 14), (46, 18), (40, 38), (28, 30)], 0.6)
    pane([(20, 38), (28, 30), (40, 38), (30, 41)], 0.4)
    # shard shoulders jutting up
    pane([(14, 18), (18, 4), (24, 15)], 0.95)
    pane([(10, 20), (8, 10), (16, 17)], 0.7, [12, 12, 13, 13])
    pane([(42, 18), (50, 6), (48, 20)], 0.5)
    # head: a squat faceted block sunk between the shoulders, a lens eye
    pane([(26, 6), (36, 4), (40, 12), (30, 16), (24, 13)], 0.75)
    p.blob(34, 10, 3.2, 3.0, [10, 10, 11], flat=0.0)
    p.blob(34, 10, 1.2, 1.2, [1, 1]); p.set(33, 9, 7)
    p.line(30, 7, 38, 6, 8)
    # refraction: a little split light inside the chest panes
    for (x, y, c) in ((23, 22, 15), (24, 23, 10), (25, 24, 14), (36, 24, 15), (35, 25, 13)):
        p.set(x, y, c)
    # near arm: shard forearm and a great slab fist reaching forward
    pane([(44, 18), (50, 20), (52, 34), (45, 34)], 0.55)
    pane([(44, 34), (55, 33), (58, 44), (46, 46)], 0.8)
    pane([(55, 33), (59, 36), (58, 44)], 0.3)
    for y in (38, 41):                                            # knuckle seams
        p.line(47, y, 56, y - 1, 8)
    return p.finish(), pal


def mirror_knight():
    """Mirror Knight: armour polished to mirrors by the Lantern's keepers:
    a tall kite shield of looking-glass throwing back a white glare, the
    breastplate reflecting violet sky, a slit visor lit from inside, a
    long thin sword raised."""
    pal = _pal(['#0a0a14',                                   # 1 outline
                '#3a3c52', '#5e6280', '#8a90ac', '#b8bed4', '#e4e8f4',   # 2-6 steel
                '#ffffff',                                   # 7 glare
                '#5a3a8a', '#9a6ac8', '#d8b0f0',             # 8-10 reflected violet
                '#ffe080',                                   # 11 visor glow
                '#7ac8f0', '#c0ecff',                        # 12-13 mirror face blue
                '#8a2030', '#c84050'])                       # 14-15 plume red
    S = [2, 3, 4, 5, 6]
    M = [8, 9, 10]
    p = Paint(54, 64, [S, M, [12, 13]])
    # plume streaming back
    p.tube([(28, 6), (20, 4), (13, 8), (10, 14)], 2.6, 1.0, [14, 15])
    # far leg and near leg, armoured, stepping forward
    p.tube([(22, 42), (19, 52), (17, 62)], 3.4, 3.0, S[:3])
    p.tube([(29, 42), (33, 52), (35, 62)], 3.6, 3.2, S)
    p.blob(16, 62, 4.5, 1.6, S[:2]); p.blob(37, 62, 5, 1.8, S[:3])
    for (x, y) in ((19, 52), (33, 52)):                           # knee cops
        p.blob(x, y, 3, 2.4, S[1:])
    # torso: breastplate reflecting a violet sky band, horizon line
    p.blob(26, 30, 10, 13, S, rim=12)
    p.blob(27, 28, 7.5, 10, M, flat=0.2, mask=lambda x, y: y < 28)
    p.blob(27, 28, 7.5, 10, [3, 4, 5], flat=0.2, mask=lambda x, y: y >= 28)
    p.line(19, 28, 34, 28, 7)
    # fauld (skirt plates)
    for k in range(3):
        p.poly([(17 + k, 38 + k * 2), (35 - k, 38 + k * 2), (35 - k, 40 + k * 2), (17 + k, 40 + k * 2)], (4, 3, 2)[k])
    # helm: a tall bucket with a lit slit
    p.blob(29, 13, 6.5, 7.5, S, rim=12)
    p.poly([(23, 6), (35, 6), (35, 9), (23, 9)], 5)
    p.line(29, 4, 29, 21, 4)
    p.line(30, 13, 36, 13, 11); p.line(30, 14, 35, 14, 1)
    p.set(34, 13, 7)
    # pauldrons
    p.blob(18, 20, 6, 4.5, S, rim=12); p.blob(36, 20, 5.5, 4.2, S, rim=12)
    # sword arm raised: long thin blade up and forward
    p.tube([(37, 22), (42, 16), (44, 10)], 3, 2.6, S)
    p.blob(44, 9, 2.6, 2.6, S[1:])
    p.line(41, 8, 48, 9, 3)                                      # crossguard
    p.line(45, 7, 52, 0, 6); p.line(44, 7, 51, 0, 4)
    p.set(52, 0, 7)
    # mirror shield: tall kite on the far arm, held in front, throwing a glare
    sh = [(6, 18), (18, 18), (18, 40), (12, 50), (6, 40)]
    p.poly(sh, lambda x, y: 13 if (x - y * 0.45) < 0 else 12)
    for (a, b) in zip(sh, sh[1:] + sh[:1]):
        p.line(a[0], a[1], b[0], b[1], 3)
    p.line(7, 19, 17, 19, 5)
    for k in range(5):                                            # the glare: a starburst
        a = k * math.pi / 5 + 0.3
        p.line(11 + math.cos(a) * 1, 28 + math.sin(a) * 1, 11 + math.cos(a) * 5, 28 + math.sin(a) * 5, 7)
    p.blob(11, 28, 2, 2, [7, 7])
    p.line(9, 38, 14, 34, 12); p.line(8, 44, 12, 41, 12)
    return p.finish(), pal


# ===========================================================================
# The Mire (water / rot)
# ===========================================================================
def bog_toad():
    """Bog Toad: a squat, warty toad the colour of peat with an orange
    belly, throat sac swelling, gold eyes high on the head, a sticky tongue
    flicked out at the party, sitting in a ring of black water."""
    pal = _pal(['#0a0c06',                                   # 1 outline
                '#2a2a10', '#464418', '#6a6424', '#928a36', '#bcb058',   # 2-6 olive-brown hide
                '#a0501a', '#e08a30', '#ffc070',             # 7-9 orange belly / warts
                '#e8c030', '#fff4a0',                        # 10-11 gold eye
                '#c04050', '#f08090',                        # 12-13 tongue
                '#141a10', '#4a5a40'])                       # 14 water, 15 water sheen
    H = [2, 3, 4, 5, 6]
    O = [7, 8, 9]
    p = Paint(60, 40, [H, O])
    # water ring
    p.blob(28, 37, 24, 2.6, [14, 14], flat=0.0)
    for x in range(6, 52, 3):
        p.set(x, 35 + (x % 2), 15)
    # far hind leg folded
    p.blob(12, 30, 8, 6, H[:3], rot=0.3)
    # body: low dome
    p.blob(26, 25, 19, 12, H, rim=7)
    p.blob(31, 31, 13, 5, O)                                     # belly
    # warts: lit bumps with orange tips on the back
    for (x, y, r) in ((14, 20, 1.8), (20, 15, 2.0), (27, 14, 1.6), (17, 26, 1.6), (24, 20, 1.4),
                      (33, 18, 1.5), (10, 25, 1.4), (30, 22, 1.2)):
        p.blob(x, y, r, r, H[2:], flat=0.0)
        p.set(x, y - 1, 8)
    # mottling
    for (x, y) in ((18, 22), (22, 25), (12, 22), (28, 18), (35, 22)):
        p.blob(x, y, 1.8, 1.1, [2, 3], flat=0.0)
    # head: wide, flat
    p.blob(40, 19, 11, 8, H, rim=7)
    # eyes: gold, bulging high
    for (x, y) in ((37, 11), (44, 12)):
        p.blob(x, y, 3.4, 3.2, H[1:], flat=0.4)
        p.blob(x + 0.5, y - 0.4, 2.2, 2.0, [10, 10, 11], flat=0.0)
        p.line(x - 1, y, x + 2, y, 1)
        p.set(x - 1, y - 2, 11)
    # wide mouth line and throat sac
    p.line(34, 22, 51, 21, 1)
    p.blob(42, 26, 6, 3.6, O[1:], flat=0.3)
    # tongue flicking out to the right
    p.tube([(50, 21), (54, 19), (58, 20)], 1.4, 1.2, [12, 13])
    p.blob(58, 20, 1.8, 1.8, [12, 13])
    # front legs, splayed, toes spread
    for (hx, hy, fx, fy) in ((36, 28, 39, 36), (46, 26, 50, 35)):
        p.tube([(hx, hy), (fx, fy)], 2.6, 2.0, H[1:4])
        for d in (-2, 0, 2):
            p.line(fx, fy, fx + d + 1, fy + 1, 3)
    # near hind leg: big haunch
    p.blob(18, 31, 9, 6, H, rot=0.4, rim=7)
    p.line(14, 36, 24, 36, 3)
    return p.finish(), pal


def mire_leech():
    """Mire Leech: a man-long leech reared out of the black water, glossy
    and ringed, striped orange down the back, the round sucker mouth open
    toward the party with a ring of teeth."""
    pal = _pal(['#080608',                                   # 1 outline
                '#1a1018', '#2e1a26', '#4a2a38', '#6e4252', '#9a6a78',   # 2-6 glossy body
                '#d8a8b0',                                   # 7 gloss
                '#a04a1a', '#e08a3a',                        # 8-9 orange stripe
                '#3a0a14', '#f0e8d8',                        # 10 mouth, 11 teeth
                '#141a14', '#3a4a40', '#6a8070'])            # 12-14 water
    B = [2, 3, 4, 5, 6]
    p = Paint(48, 58, [B])
    # water ring at the base
    p.blob(18, 54, 15, 3, [12, 12], flat=0.0)
    for x in range(5, 32, 2):
        p.set(x, 52 + (x % 3 == 0), 13)
    p.line(10, 51, 26, 51, 14)
    # a coil of the body lying in the water behind
    p.tube([(4, 52), (8, 47), (14, 48)], 3.6, 4.4, B[:3])
    # the reared body: an S, thick at the base, ringed
    spine = [(16, 52), (14, 42), (18, 32), (26, 24), (32, 18), (36, 14)]
    p.tube(spine, 7.2, 5.2, B, rim=8)
    # rings: dark grooves across the body
    pts = []
    for (a, b) in zip(spine, spine[1:]):
        for t in range(4):
            pts.append((a[0] + (b[0] - a[0]) * t / 4, a[1] + (b[1] - a[1]) * t / 4))
    for k, (x, y) in enumerate(pts[1:-1], 1):
        nx, ny = pts[k + 1][0] - pts[k - 1][0], pts[k + 1][1] - pts[k - 1][1]
        L = math.hypot(nx, ny) or 1
        px_, py_ = -ny / L, nx / L
        r = 6.5 - k * 0.07
        if k % 2:
            p.line(x - px_ * r, y - py_ * r, x + px_ * r, y + py_ * r, 2)
    # orange stripe down the back (left-upper side)
    for k, (x, y) in enumerate(pts[:-2]):
        if k % 3 != 2:
            p.set(x - 4.5, y - 1.5 + (k % 2), 9 if k % 2 else 8)
    # gloss highlights
    for (x, y) in ((13, 40), (17, 31), (24, 23)):
        p.line(x, y, x + 2, y - 2, 7)
    # the sucker mouth: a disc facing right, open, teeth ringed
    p.blob(40, 13, 7, 8, B[1:], rim=8)
    p.blob(42, 13, 4.6, 5.6, [10, 10], flat=0.0)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        p.set(42 + math.cos(a) * 3.6, 13 + math.sin(a) * 4.4, 11)
    p.blob(42.5, 13, 1.6, 2.0, [1, 1])
    # small eyespots along the head
    for (x, y) in ((34, 9), (35, 7), (36, 5)):
        p.set(x, y, 1)
    # drips
    for (x, y) in ((44, 23), (45, 26), (38, 24)):
        p.set(x, y, 13)
    return p.finish(), pal


def peat_shambler():
    """Peat Shambler: the bog risen in a shape: a sloping mound of black
    peat with a turf cap of cotton-grass, root-tendril arms dragging, a
    skirt of roots for legs, a drowned lantern caught in the turf, and two
    marsh-light eyes in a hollow face."""
    pal = _pal(['#080604',                                   # 1 outline
                '#1e140c', '#32241a', '#4a3828', '#664e38', '#8a6c4e',   # 2-6 peat
                '#3a4a18', '#5a6e22', '#86983a',             # 7-9 turf green
                '#f0f0e0',                                   # 10 cotton grass
                '#b8f070', '#f0ffd0',                        # 11-12 marsh-light eyes
                '#6a4a2a', '#a07a46',                        # 13-14 roots
                '#e8b040'])                                  # 15 lantern
    P = [2, 3, 4, 5, 6]
    T = [7, 8, 9]
    R = [13, 14]
    p = Paint(60, 62, [P, T, R])
    # skirt of roots trailing on the ground
    for k in range(9):
        x = 12 + k * 4.5
        p.tube([(x, 50), (x - 2 + (k % 3), 57), (x - 4 + k % 2 * 3, 61)], 2.2, 0.6, R)
    # far arm: long, dragging roots on the ground
    p.tube([(16, 26), (8, 40), (6, 54)], 5.0, 3.0, P[:3])
    for d in (-3, 0, 3):
        p.tube([(6, 54), (4 + d, 61)], 1.4, 0.5, R)
    # body: a sloping mound, hunched forward
    p.blob(29, 37, 17, 17, P, rot=0.4, rim=13)
    # peat texture: fibrous streaks
    for k in range(18):
        x = 16 + (k * 7) % 28
        y = 30 + (k * 11) % 20
        if p.get(x, y) in (4, 5, 6):
            p.line(x, y, x + 2, y + 1, 3)
    # the turf cap: hunched shoulders of grass, cotton-grass tufts
    p.blob(28, 20, 15, 7, T, rot=0.2)
    for x in range(14, 44, 2):
        y = 14 + abs(x - 28) * 0.25 + (x % 4) * 0.5
        p.line(x, y + 4, x - 1, y, 8 if x % 4 else 9)
    for (x, y) in ((18, 12), (25, 10), (33, 11), (40, 14), (21, 15)):
        p.blob(x, y, 1.4, 1.4, [10, 10]); p.line(x, y + 1, x, y + 4, 7)
    # the head: a hollow sunk under the turf, two marsh-light eyes
    p.blob(40, 24, 7.5, 6.5, P[:4], rim=13)
    p.blob(42, 25, 5, 4, [1, 2], flat=0.0)
    p.blob(40, 24, 1.5, 1.5, [11, 12], flat=0.0)
    p.blob(45, 24, 1.3, 1.3, [11, 12], flat=0.0)
    p.line(39, 29, 45, 28, 1)                                    # slack mouth
    # a drowned lantern caught in the turf at the hip
    p.blob(22, 42, 3, 4, [15, 15], flat=0.0)
    p.line(19, 38, 25, 38, 1); p.line(19, 46, 25, 46, 1)
    p.line(22, 38, 22, 46, 13); p.set(21, 41, 12)
    # near arm: a thick root-limb reaching forward, finger roots grasping
    p.tube([(42, 32), (50, 40), (52, 48)], 5.0, 4.0, P)
    for (a, L) in ((0.3, 7), (0.9, 8), (1.5, 6), (-0.3, 6)):
        p.tube([(52, 48), (52 + math.cos(a) * L, 48 + math.sin(a) * L)], 1.6, 0.5, R)
    # moss hanging off the arm
    for x in (46, 49):
        p.line(x, 38, x - 1, 44, 7)
    return p.finish(), pal


# ===========================================================================
# The Rime Light (frost)
# ===========================================================================
def _icicles(c, cols, seed=3, every=3, maxlen=4):
    """Hang icicles under the lower edges of a finished picture."""
    import random
    r = random.Random(seed)
    src = c.copy()
    for x in range(c.w):
        for y in range(c.h - 1):
            if src.get(x, y) not in (0, 1) and src.get(x, y + 1) in (0, 1) and src.get(x, y + 2) == 0 \
                    and (x * 7 + y) % every == 0:
                L = r.randint(1, maxlen)
                for k in range(L):
                    if y + 1 + k < c.h and c.get(x, y + 1 + k) in (0, 1):
                        c.set(x, y + 1 + k, cols[0] if k < L - 1 else cols[1])
    return c


def ice_wisp():
    """Ice Wisp: the Prism Wisp's cold cousin: a flame of blue-white frost
    round a snowflake shard, frost motes trailing (a recolour with rime)."""
    c, _ = prism_wisp()
    pal = _pal(['#081020',                                   # 1 outline
                '#1a3a6a', '#2e64a0', '#5a9ad0', '#9ccaf0', '#e0f4ff',   # 2-6 frost flame
                '#ffffff',                                   # 7 white core
                '#c0e8ff', '#e8f8ff', '#a0d8f8', '#80c0f0', '#d8f0ff',   # 8-12 frost fringe
                '#0e1a3a', '#f4fcff'])                       # 13 eye dark, 14 shard face
    return c, pal


def rime_walker():
    """Rime Walker: a dead keeper's armour walking in a shell of rime, the
    mirror shield frosted blind, icicles hanging from every edge, the visor
    lit cold blue (the Mirror Knight's frame under ice)."""
    c, _ = mirror_knight()
    pal = _pal(['#080c18',                                   # 1 outline
                '#2a3a5a', '#46628a', '#7096b8', '#a8cae0', '#e0f0fa',   # 2-6 rimed steel
                '#ffffff',                                   # 7 glare
                '#3a5a8a', '#6a9ac8', '#c0e0f8',             # 8-10 ice over the breastplate
                '#80e0ff',                                   # 11 visor glow
                '#a8c8e0', '#e0f0ff',                        # 12-13 frosted shield
                '#2a3a6a', '#5a78a8'])                       # 14-15 frozen plume
    return _icicles(c, [10, 7], seed=5, every=3, maxlen=4), pal


def rime_seal():
    """Rime Seal: a bull seal of the ice shelf, huge and white with a crust
    of rime on its back, reared on its fore-flippers, head thrown up and
    back with the jaw open, black eyes, long tusks, frost smoking from it."""
    pal = _pal(['#0a0e18',                                   # 1 outline
                '#5a6a80', '#7a8ca2', '#a0b2c6', '#c8d6e4', '#eef4fa',   # 2-6 white pelt
                '#ffffff',                                   # 7 snow / glint
                '#3a5a7a', '#8ab8e0', '#c8e8ff',             # 8-10 rime crust ice
                '#101018', '#f0e8d0',                        # 11 eye/nose, 12 tusk
                '#5a2a3a', '#a85a6a',                        # 13-14 mouth
                '#8a9aaa'])                                  # 15 whiskers / frost breath
    W = [2, 3, 4, 5, 6]
    I = [8, 9, 10]
    p = Paint(64, 52, [W, I])
    # ice floe under it
    p.blob(30, 49, 28, 3, [8, 9, 10], flat=0.0)
    p.line(4, 49, 56, 49, 10)
    # tail flippers fanned at the left
    p.poly([(10, 40), (1, 34), (3, 44)], 3); p.poly([(10, 42), (2, 47), (9, 48)], 2)
    # body: a great teardrop, reared toward the right
    p.blob(24, 38, 18, 10, W, rot=-0.25, rim=8)
    p.tube([(34, 34), (40, 26), (44, 20)], 9.0, 7.0, W, rim=8)
    # rime crust along the back: ice plates and frost
    for (x, y, r) in ((14, 30, 3.2), (20, 27, 3.6), (27, 24, 3.2), (33, 20, 2.8), (38, 15, 2.4)):
        p.blob(x, y, r, r * 0.7, I, flat=0.2)
        p.set(x - 1, y - 1, 7)
    # fore-flipper planted
    p.tube([(38, 36), (42, 44), (48, 47)], 3.4, 2.4, W[:4])
    p.line(44, 47, 50, 48, 2)
    # head thrown up and back, jaw open
    p.blob(48, 14, 7.5, 6.5, W, rim=8)
    p.blob(54, 16, 4.5, 3.6, W[2:])                             # muzzle
    p.poly([(52, 18), (62, 15), (61, 21), (52, 22)], 13)        # open mouth
    p.poly([(52, 21), (60, 21), (58, 24), (52, 24)], lambda x, y: 4 if y < 23 else 3)   # lower jaw
    p.line(53, 19, 60, 17, 14)
    # tusks
    p.line(55, 20, 56, 27, 12); p.line(56, 20, 57, 27, 12); p.set(57, 28, 7)
    p.line(59, 20, 59, 25, 12)
    # eye and nose
    p.blob(49, 11, 1.8, 1.8, [11, 11], flat=0.0); p.set(48, 10, 7)
    p.blob(58, 13, 1.3, 1.0, [11, 11], flat=0.0)
    for (y, L) in ((15, 5), (17, 6)):                           # whiskers
        p.line(56, y, 56 + L, y - 2, 15)
    # frost breath curling out of the mouth
    for (x, y) in ((62, 12), (63, 9), (61, 7), (63, 5)):
        p.set(x, y, 15)
    p.set(62, 10, 7)
    return _icicles(p.finish(), [9, 10], seed=11, every=5, maxlen=2), pal


# ===========================================================================
# Bosses that read as bosses (sprite review r1, P2-8)
# ===========================================================================
def proctor_general():
    """Proctor-General Ambry: a head and a half taller and twice as broad as
    his Proctors. A crimson greatcoat to the ankles with an ermine collar and
    gold-fringed epaulettes, the gold chain of office with the Academy seal,
    a tall square scholar's cap with a gold tassel, grey side-whiskers. One
    hand raises the staff of office, its lens-lantern glaring at the party;
    the other clamps the great chained Register to his hip."""
    pal = _pal(['#0a0608',                                   # 1 outline
                '#2a0a12', '#4a121e', '#6e1e2a', '#962c36', '#c04a4a',   # 2-6 crimson coat
                '#f0ece0', '#b8b4a8',                        # 7-8 ermine, ermine shade
                '#9a6e50', '#c89a78', '#ecc6a4',             # 9-11 skin
                '#141018',                                   # 12 cap, boots
                '#8a6a20', '#d8b048', '#fff0a0'])            # 13-15 gold
    C = [2, 3, 4, 5, 6]
    S = [9, 10, 11]
    G = [13, 14, 15]
    p = Paint(66, 88, [C, S, G])
    # the hem of the greatcoat: a broad bell to the floor, boots peeking
    p.blob(22, 85, 6, 2.2, [12, 12, 2]); p.blob(36, 85, 6.5, 2.2, [12, 12, 2])
    p.poly([(16, 40), (40, 40), (48, 84), (8, 84)], 3)
    p.blob(28, 58, 18, 26, C, rot=0.03, rim=2, flat=0.5, mask=lambda x, y: y > 38)
    for x in (16, 22, 34, 40):                                    # heavy folds
        p.line(28 + (x - 28) * 0.5, 44, x + (x - 28) * 0.25, 84, 2)
    p.line(29, 38, 30, 84, 7)                                     # ermine-edged front
    p.line(30, 38, 31, 84, 8)
    for x in range(10, 47):                                       # gold hem lace
        if p.get(x, 83):
            p.set(x, 83, 14)
    # the Register: a huge book on a chain at the far hip
    p.poly([(6, 46), (20, 44), (21, 62), (7, 64)], lambda x, y: 4 if x > 8 else 2)
    p.line(7, 47, 7, 63, 7); p.line(8, 47, 8, 63, 8)               # page edges
    for y in (50, 58):
        p.line(9, y, 20, y - 1, 14)                               # brass corner bands
    p.line(20, 52, 26, 42, 13); p.line(21, 52, 27, 42, 14)         # the chain
    # torso and shoulders: broad
    p.blob(28, 34, 15, 11, C, rim=2)
    p.blob(13, 28, 6.5, 4.5, G, rim=13); p.blob(43, 28, 6.5, 4.5, G, rim=13)   # epaulettes
    for x in range(8, 19, 2):
        p.line(x, 31, x, 34, 14)                                  # gold fringe
    for x in range(38, 49, 2):
        p.line(x, 31, x, 34, 14)
    # ermine collar
    p.blob(28, 25, 11, 4.5, [8, 7, 7])
    for x in (22, 26, 30, 34):
        p.set(x, 25, 12)                                          # ermine tails
    # the chain of office and the seal
    for k in range(13):
        a = math.pi * (0.15 + 0.7 * k / 12)
        p.set(28 + math.cos(a) * 10, 27 + math.sin(a) * 8, 14 if k % 2 else 15)
    p.blob(28, 36, 3.4, 3.4, G, flat=0.0); p.set(27, 35, 15); p.set(28, 36, 13)
    # far arm clamping the book
    p.tube([(15, 30), (12, 40), (18, 46)], 4.4, 3.8, C, rim=2)
    p.blob(19, 46, 2.6, 2.2, S)
    # head: heavy-jowled, stern, grey whiskers, facing right
    p.blob(31, 17, 7.5, 8, S, rim=9)
    p.poly([(36, 17), (40, 19), (36, 21)], 10)                    # nose
    p.blob(26, 20, 3, 4, [8, 8, 7]); p.blob(36, 22, 3.6, 2.6, [8, 7])   # side-whiskers, moustache
    p.line(32, 14, 37, 15, 12)                                    # a hard brow
    p.set(35, 16, 12); p.set(36, 16, 1)
    p.line(34, 25, 38, 24, 9)                                     # thin mouth
    # the tall square cap with a gold band and a tassel
    p.poly([(23, 2), (39, 1), (39, 11), (23, 12)], lambda x, y: 12 if y < 9 else 14)
    p.line(22, 2, 40, 0, 12); p.line(22, 1, 40, -1, 12)
    p.tube([(24, 2), (19, 6), (18, 12)], 1.0, 0.8, [13, 14])
    p.blob(18, 13, 1.6, 1.6, G)
    # near arm raising the staff of office, lantern-lens at the top
    p.tube([(42, 30), (50, 28), (53, 18)], 4.6, 3.6, C, rim=2)
    p.blob(53, 17, 2.8, 2.4, S)
    p.line(50, 58, 57, 6, 13); p.line(51, 58, 58, 6, 14)
    p.blob(58, 7, 5.5, 6, [13, 13], flat=0.0)
    p.blob(58, 7, 4.0, 4.4, [14, 15, 15], flat=0.0)
    p.set(57, 5, 7)
    for (dx, dy) in ((7, -4), (8, 1), (7, 6), (1, -7)):            # the glare
        p.set(58 + dx, 7 + dy, 15)
    return p.finish(), pal


def captain_orme():
    """Captain Orme of the frigate Sable: a lean, weathered sea captain, not
    a marine. A long black-teal coat with silver frogging, a boat-cloak
    flung back on its chain showing the oxblood lining, a fore-and-aft
    bicorne with silver lace, a grizzled black beard, a cutlass raised high
    and a brass spyglass at the belt."""
    pal = _pal(['#06080a',                                   # 1 outline
                '#0a1a1c', '#12282c', '#1e3e42', '#2e5a5c', '#4a7c7a',   # 2-6 black-teal coat
                '#d8dce0', '#8a9098',                        # 7-8 silver lace, steel shade
                '#9a6a4c', '#c8946e', '#ecbe98',             # 9-11 skin
                '#141014',                                   # 12 hat, boots, beard
                '#4a1418', '#8a2a2a',                        # 13-14 oxblood lining
                '#d0a040'])                                  # 15 brass
    C = [2, 3, 4, 5, 6]
    S = [9, 10, 11]
    p = Paint(68, 80, [C, S, [13, 14]])
    # the boat-cloak flung back behind, billowing left, lining showing
    p.poly([(26, 22), (8, 26), (2, 62), (10, 70), (22, 60)], lambda x, y: 13 if x > 10 + (y - 26) * 0.1 else 2)
    p.poly([(22, 26), (12, 30), (8, 60), (16, 64), (22, 56)], 14)
    for y in range(30, 66, 6):
        p.line(4 + (y - 26) * 0.05, y, 14, y + 4, 13)
    # legs: a wide fighting stance, tall boots
    p.tube([(26, 50), (20, 62), (16, 74)], 4.2, 3.4, [3, 4, 4])
    p.tube([(34, 50), (40, 62), (44, 74)], 4.4, 3.6, C[:4])
    p.tube([(18, 66), (16, 75)], 3.8, 3.6, [12, 12, 2]); p.blob(14, 77, 5, 2.2, [12, 12, 2])
    p.tube([(42, 66), (44, 75)], 4.0, 3.8, [12, 12, 2]); p.blob(47, 77, 5.2, 2.2, [12, 12, 2])
    # long coat: body and skirts
    p.poly([(22, 40), (40, 40), (46, 64), (38, 60), (30, 54), (22, 60), (16, 62)], lambda x, y: 3 if x < 30 else 4)
    p.blob(30, 34, 9, 12, C, rot=0.1, rim=2)
    for y in (28, 32, 36, 40):                                    # silver frogging across the chest
        p.line(27, y, 34, y, 7); p.set(26, y, 8); p.set(35, y, 8)
    p.line(30, 42, 30, 54, 7)                                     # coat edge
    # belt, sword belt and the spyglass
    p.line(21, 44, 39, 45, 12); p.set(30, 44, 15)
    p.poly([(36, 46), (46, 50), (45, 52), (35, 48)], 15)
    p.set(45, 51, 12); p.set(36, 47, 7)
    # far arm, fist on the hip
    p.tube([(22, 28), (18, 37), (24, 43)], 3.6, 3.2, C, rim=2)
    p.blob(25, 43, 2.4, 2.0, S)
    # head: lean, weathered, beard, a scar, facing right
    p.blob(33, 18, 6, 7, S, rim=9)
    p.poly([(37, 17), (41, 20), (37, 21)], 10)                    # nose
    p.blob(34, 23, 4.6, 3.6, [12, 12, 2])                          # grizzled black beard
    for (x, y) in ((33, 22), (35, 24), (31, 24)):
        p.set(x, y, 8)
    p.set(36, 16, 12); p.set(37, 16, 1); p.line(34, 14, 38, 14, 12)
    p.line(32, 13, 35, 20, 9)                                     # an old scar
    # bicorne worn fore-and-aft with silver lace and a black cockade
    p.poly([(22, 12), (30, 3), (38, 2), (46, 11), (34, 9)], 12)
    p.line(22, 12, 34, 9, 7); p.line(34, 9, 46, 11, 7)
    p.line(33, 4, 33, 8, 7); p.set(32, 5, 8); p.set(34, 5, 8)    # silver loop and button
    # near arm: cutlass raised high over the head toward the party
    p.tube([(38, 28), (46, 22), (48, 12)], 3.8, 3.2, C, rim=2)
    p.line(43, 25, 46, 22, 7)                                     # silver cuff
    p.blob(48, 11, 2.6, 2.4, S)
    p.blob(49, 10, 3.2, 2.0, [15, 15], flat=0.0)                   # brass basket hilt
    for k in range(17):                                           # curved blade, edge lit
        t = k / 16
        x = 50 + t * 14
        y = 9 - t * 8 + t * t * 6
        p.set(x, y, 7); p.set(x, y + 1, 8)
    p.set(64, 7, 7)
    return p.finish(), pal


def index_engine():
    """The Index Engine in three-quarter view: a room-high brass catalogue
    cabinet turned toward the party. The front face is a wall of mahogany
    drawers with brass pulls; the side face recedes left, open on a turning
    orrery of gears; the top carries the great lamp-glass eye in a brass
    cowl; two telescoping arms reach out with card-sorting claws, index
    cards spilling. Replaces painted_ch4's flat front-on cabinet."""
    pal = _pal(['#080604',                                   # 1 outline
                '#3a2810', '#64461c', '#94702e', '#c49c48', '#ecd078',   # 2-6 brass
                '#fff4c8',                                   # 7 shine
                '#2a140c', '#4e2a18', '#7a4426', '#a8663a',  # 8-11 mahogany
                '#e8dcc0',                                   # 12 cards
                '#2a2c34',                                   # 13 iron / shadow
                '#60f0f8', '#e8ffff'])                       # 14-15 eye light
    B = [2, 3, 4, 5, 6]
    M = [8, 9, 10, 11]
    p = Paint(104, 100, [B, M])
    # the cabinet's corners: side face from x 14..42 (recedes up-left),
    # front face x 42..84, top face above both
    FL_, FR_ = 42, 84               # front face left/right
    top_f, bot = 30, 92             # front top / bottom (y)
    SK = 10                         # how much the side face rises as it recedes
    side = [(14, top_f - SK), (FL_, top_f), (FL_, bot), (14, bot - SK)]
    front = [(FL_, top_f), (FR_, top_f), (FR_, bot), (FL_, bot)]
    top = [(14, top_f - SK), (FL_ + 2, top_f - SK - 8), (FR_ + 0, top_f - 8 + 0), (FR_, top_f), (FL_, top_f)]
    top = [(14, top_f - SK), (42, top_f - SK - 6), (FR_ + 4, top_f - 6), (FR_, top_f), (FL_, top_f)]
    # side face: shadowed brass frame with an opening on the gears
    p.poly(side, 3)
    open_ = [(18, top_f - SK + 6), (FL_ - 4, top_f + 4), (FL_ - 4, bot - 8), (18, bot - SK - 6)]
    p.poly(open_, 13)
    for (gx, gy, r) in ((26, 46, 7), (34, 62, 6), (24, 70, 5), (36, 42, 4)):    # the orrery of gears
        for k in range(10):
            a = k * math.pi / 5
            p.set(gx + math.cos(a) * (r + 1), gy + math.sin(a) * (r + 1), 4)
        p.blob(gx, gy, r, r, [2, 3, 4, 5], flat=0.3)
        p.blob(gx, gy, r * 0.35, r * 0.35, [13, 13])
        p.set(gx - r * 0.5, gy - r * 0.5, 7)
    p.line(26, 46, 34, 62, 5); p.line(34, 62, 24, 70, 4)       # spindles
    # front face: a wall of drawers lit from the upper left
    p.poly(front, 4)
    for r_ in range(6):
        for col in range(4):
            x0 = FL_ + 3 + col * 10
            y0 = top_f + 4 + r_ * 9
            p.poly([(x0, y0), (x0 + 8, y0), (x0 + 8, y0 + 7), (x0, y0 + 7)], 10 if (r_ + col) % 3 else 9)
            p.line(x0, y0, x0 + 8, y0, 11)
            p.line(x0, y0 + 7, x0 + 8, y0 + 7, 8)
            p.set(x0 + 4, y0 + 3, 6); p.set(x0 + 4, y0 + 4, 3)       # brass pull
            if (r_, col) in ((1, 3), (3, 1), (4, 3)):                 # drawers jutting open, cards
                p.poly([(x0 + 1, y0 + 7), (x0 + 9, y0 + 7), (x0 + 10, y0 + 9), (x0 + 2, y0 + 9)], 11)
                p.line(x0 + 3, y0 + 6, x0 + 8, y0 + 6, 12)
    p.line(FL_, top_f, FL_, bot, 6)                              # the lit corner edge
    p.line(FR_, top_f, FR_, bot, 2)
    p.line(FL_, bot, FR_, bot, 2); p.line(14, bot - SK, FL_, bot, 2)
    # brass feet
    for (x, y) in ((16, bot - SK + 2), (FL_, bot + 3), (FR_ - 2, bot + 3)):
        p.blob(x, y, 4, 2.6, B)
    # top face and the eye's cowl
    p.poly(top, 5)
    p.line(14, top_f - SK, 42, top_f - SK - 6, 6); p.line(42, top_f - SK - 6, FR_ + 4, top_f - 6, 6)
    p.blob(56, 16, 17, 14, B, rim=13, mask=lambda x, y: y < 26)  # the cowl
    p.blob(60, 17, 12, 11, [13, 13, 2])
    p.blob(62, 18, 9.5, 9, [14, 14, 15], flat=0.0)               # the great lamp-glass eye
    p.blob(64, 18, 4.2, 6.5, [13, 13])                           # its iris shutter, looking right
    p.set(58, 13, 15); p.set(59, 12, 15); p.set(57, 14, 7)
    for a in range(0, 360, 30):                                   # cowl rivets
        r = math.radians(a)
        if math.sin(r) < 0.2:
            p.set(60 + math.cos(r) * 15, 17 + math.sin(r) * 13, 7)
    # telescoping arms reaching toward the party, card-sorting claws
    for (base, mid, tip, sz) in (((FR_ - 2, 44), (92, 38), (99, 46), 1.0), ((FR_ - 2, 70), (93, 74), (100, 66), 0.9)):
        p.tube([base, mid], 3.0 * sz, 2.6 * sz, B)
        p.tube([mid, tip], 2.2 * sz, 1.8 * sz, B)
        for (a, b) in ((base, mid), (mid, tip)):
            p.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 2, 7)
        tx, ty = tip
        p.line(tx, ty, tx + 4, ty - 3, 13); p.line(tx, ty, tx + 4, ty + 2, 13)
        p.poly([(tx + 2, ty - 5), (tx + 6, ty - 4), (tx + 5, ty + 1), (tx + 1, ty)], 12)   # a card in the claw
    for (x, y) in ((96, 86), (88, 94), (100, 92), (6, 90)):         # cards spilled on the floor
        p.poly([(x, y), (x + 5, y - 1), (x + 6, y + 2), (x + 1, y + 3)], 12)
    return p.finish(), pal


def bilge_queen():
    """The Bilge Queen: a giant sea-louse risen out of the bilge water, her
    plated body arched high over the party in a curl, the tail plates still
    in the water, the head reared at the top with two great compound eyes,
    grasping mandibles and a fringe of legs raking forward; a brood of young
    clinging to her back plates. Replaces painted_ch2's coil round the mast
    (it read as a centipede beside a fence post)."""
    pal = _pal(['#0a0a0e',                                   # 1 outline
                '#222630', '#363c4a', '#4e5664', '#6a7482', '#8e98a4', '#b6c0c8',   # 2-7 plates
                '#e4ecee',                                   # 8 sheen
                '#5a4a3a', '#846e56', '#b09a7a',             # 9-11 legs / belly
                '#7a2a26', '#c0402e', '#ff8a50',             # 12-14 eyes, mouth
                '#1a2a2a'])                                  # 15 bilge water
    S = [2, 3, 4, 5, 6, 7]
    L = [9, 10, 11]
    p = Paint(104, 84, [S, L])
    # bilge water at the base
    p.blob(44, 80, 44, 4, [15, 15], flat=0.0)
    for x in range(4, 86, 4):
        p.set(x, 77 + (x % 3), 4)
    # the body: plates along an arch from the tail (left, low) to the head (right, high)
    n = 11
    spine = []
    P0, P1, P2 = (10, 72), (26, 8), (76, 22)          # tail in the water, arching up to the head
    for k in range(n):
        t = k / (n - 1)
        spine.append(((1 - t) ** 2 * P0[0] + 2 * (1 - t) * t * P1[0] + t * t * P2[0],
                      (1 - t) ** 2 * P0[1] + 2 * (1 - t) * t * P1[1] + t * t * P2[1]))
    # legs first (under the body), raking forward toward the party
    for k in range(2, n - 1):
        x, y = spine[k]
        for side in (0, 1):
            L1 = 9 + k * 0.6
            ang = 0.4 + 0.12 * k + side * 0.35
            kx, ky = x + 4 + math.cos(ang) * L1 * 0.6, y + 6 + math.sin(ang) * L1 * 0.5
            p.tube([(x + 2, y + 6), (kx, ky), (kx + 6, ky + 4 - side * 2)], 1.5, 0.8, L if side else L[:2])
    # pale belly showing under the arch
    for k in range(1, n - 1):
        x, y = spine[k]
        p.blob(x + 3, y + 7, 7, 3.2, L, rot=0.3)
    # plates: overlapping, each with a lit front rim and a dark seam
    for k in range(n):
        x, y = spine[k]
        r = 7 + 5 * math.sin(math.pi * min(1, k / (n - 2)))
        ang = math.atan2(spine[min(k + 1, n - 1)][1] - spine[max(k - 1, 0)][1],
                         spine[min(k + 1, n - 1)][0] - spine[max(k - 1, 0)][0])
        p.blob(x, y, r * 0.62, r * 1.35, S, rot=ang, rim=2)
        # seam to the next plate
        sx, sy = x + math.cos(ang) * r * 0.55, y + math.sin(ang) * r * 0.55
        px_, py_ = -math.sin(ang), math.cos(ang)
        p.line(sx - px_ * r * 0.9, sy - py_ * r * 0.9, sx + px_ * r * 0.6, sy + py_ * r * 0.6, 1)
        p.set(x - px_ * r * 0.5, y - py_ * r * 0.5, 8)
    # the brood on her back
    for k in (3, 5, 7):
        x, y = spine[k]
        bx, by = x - 4, y - 10
        p.blob(bx, by, 3.4, 2.2, S[2:], rot=0.3)
        p.line(bx - 3, by, bx + 3, by, 3); p.set(bx + 3, by - 1, 12)
    # the head: reared at the top right, facing the party
    hx, hy = spine[-1][0] + 8, spine[-1][1] + 6
    p.blob(hx, hy, 11, 9, S, rim=2)
    p.blob(hx + 4, hy - 4, 4.2, 3.8, [12, 13, 14], flat=0.0)      # compound eyes
    p.blob(hx - 4, hy - 5, 3.4, 3.0, [12, 13, 14], flat=0.0)
    for (ex, ey) in ((hx + 4, hy - 4), (hx - 4, hy - 5)):
        p.set(ex - 1, ey - 1, 8); p.set(ex + 1, ey, 12)
    # antennae like oars, swept back
    p.tube([(hx - 2, hy - 8), (hx - 10, hy - 20), (hx - 24, hy - 24)], 1.4, 0.8, S[1:4])
    p.tube([(hx + 2, hy - 8), (hx + 6, hy - 20), (hx - 2, hy - 28)], 1.4, 0.8, S[1:4])
    # mandibles open toward the party
    p.tube([(hx + 7, hy + 4), (hx + 14, hy + 6), (hx + 16, hy + 2)], 2.2, 1.0, [12, 13])
    p.tube([(hx + 6, hy + 7), (hx + 13, hy + 11), (hx + 17, hy + 9)], 2.2, 1.0, [12, 13])
    p.blob(hx + 8, hy + 6, 2.4, 2.0, [12, 12])
    # forelegs raking at the party under the head
    for k, (dx, dy) in enumerate(((6, 12), (2, 15), (-3, 17))):
        x0, y0 = hx + dx - 6, hy + dy - 4
        p.tube([(x0, y0), (x0 + 10, y0 + 4), (x0 + 16, y0 + 12 + k)], 1.8, 1.0, L)
        p.set(x0 + 16, y0 + 13 + k, 1)
    return p.finish(), pal


PAINTED_CH6B = {
    'crab:magma': magma_crab,
    'lizard:fire': salamander,
    'golem:coral': coral_golem,
    'gull:storm': storm_gull,
    'jelly:yellow': volt_jelly,
    'harpy:storm': gale_harpy,
    'wisp:prism': prism_wisp,
    'golem:glass': glass_golem,
    'knight:mirror': mirror_knight,
    'toad:bog': bog_toad,
    'eel:mire': mire_leech,
    'golem:peat': peat_shambler,
    'wisp:ice': ice_wisp,
    'knight:ice': rime_walker,
    'seal:white': rime_seal,
    'robed:ambry': proctor_general,     # replaces painted_ch4's recoloured Proctor
    'captain:orme': captain_orme,
    'engine_boss:brass': index_engine,    # replaces painted_ch4's flat cabinet
    'isopod_boss:bilge': bilge_queen,     # replaces painted_ch2's coil round the mast
}


if __name__ == '__main__':
    import sys
    from PIL import Image
    keys = sys.argv[2:] or list(PAINTED_CH6B)
    pics = [(k,) + PAINTED_CH6B[k]() for k in keys]
    BG = (30, 34, 52)
    S = 3
    W = sum(c.w * S + 12 for _, c, _ in pics)
    top = max(c.h * S for _, c, _ in pics)
    H = top + max(c.h for _, c, _ in pics) + 16
    sheet = Image.new('RGB', (W, H), BG)
    x = 0
    for k, c, pal in pics:
        sheet.paste(c.to_image(pal, scale=S, bg=BG), (x, top - c.h * S))
        sheet.paste(c.to_image(pal, scale=1, bg=BG), (x, H - c.h - 4))
        x += c.w * S + 12
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ch6b.png'
    sheet.save(out)
    print('wrote', out)
