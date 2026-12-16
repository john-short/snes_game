"""Hand-composed battle pictures for Chapter 7 (the Seabed Gate): the four
trench enemies and Admiral Corvane, which were still drawn by the sculpt
renderer (sprite review r1 follow-up).

Style: docs/ART_STYLE (style review r1): light from the upper left, a
reflected rim lower right, hue-shifted ramps (shadows toward blue-violet,
lights toward warm), selective outline (painted_ch1.Paint.finish), ink
#181018 as the darkest colour. Humans stay at most 1.35x a hero's height
(about 50 px) in hero proportions. Pictures face right, toward the party.
Each function returns (Canvas, 16-colour palette).

The seabed's key colour is the drained sea floor: mud ochre over abyss navy,
with cold green phosphor for the deep things' lights.

Run `python3 tools/art/painted_ch7b.py out.png [keys]` for a preview sheet.
"""

import math

from painted_ch1 import Paint, _pal

INK = '#181018'


class _Shift:
    """A Paint seen through an offset (dx, dy, changeable between strokes): a posed picture moves whole parts
    (Corvane's upper body leaning) without redrawing their coordinates."""
    def __init__(self, p, dx, dy):
        self.p, self.dx, self.dy = p, dx, dy

    def set(self, x, y, c):
        self.p.set(x + self.dx, y + self.dy, c)

    def line(self, x0, y0, x1, y1, c):
        self.p.line(x0 + self.dx, y0 + self.dy, x1 + self.dx, y1 + self.dy, c)

    def blob(self, cx, cy, *a, **k):
        if k.get('mask'):
            m, dx, dy = k['mask'], self.dx, self.dy
            k['mask'] = lambda x, y: m(x - dx, y - dy)
        self.p.blob(cx + self.dx, cy + self.dy, *a, **k)

    def tube(self, pts, *a, **k):
        self.p.tube([(x + self.dx, y + self.dy) for x, y in pts], *a, **k)

    def poly(self, pts, f):
        dx, dy = self.dx, self.dy
        g = (lambda x, y: f(x - dx, y - dy)) if callable(f) else f
        self.p.poly([(x + dx, y + dy) for x, y in pts], g)

    def finish(self):
        return self.p.finish()


# ===========================================================================
# Trench enemies
# ===========================================================================
def abyss_angler():
    """A deep-sea angler stranded on the drained floor: a huge soft head that
    is mostly jaw, needle teeth, a tiny cold eye, ragged fins, and the lure
    on its rod glowing green over the party."""
    pal = _pal([INK,
                '#1a1830', '#24284a', '#30406a', '#4a6488', '#7890a8',   # 2-6 abyss skin (navy -> grey-blue)
                '#d8e0c8',                                             # 7 teeth
                '#3a2030', '#6a3040',                                  # 8-9 gullet
                '#40a070', '#90e0a0', '#e0f8d0',                       # 10-12 lure phosphor
                '#a0b8b0',                                             # 13 belly
                '#2c3858',                                             # 14 fin web
                '#e8d070'])                                            # 15 eye
    SK = [2, 3, 4, 5, 6]
    p = Paint(66, 52, [SK, [8, 9], [10, 11, 12]])
    # tail and tail fin (behind, left)
    p.tube([(18, 34), (10, 36), (5, 38)], 6, 3, SK[:4])
    p.poly([(6, 36), (0, 26), (3, 36), (0, 48), (7, 40)], 14)
    for k in range(4):
        p.line(5, 37, 0, 27 + k * 6, 3)
    # dorsal fin rags
    p.poly([(20, 16), (24, 8), (28, 15), (31, 9), (34, 15)], 14)
    # the body / head: one huge rounded mass
    p.blob(32, 30, 20, 16, SK, rim=13)
    # belly paler
    p.blob(32, 40, 14, 5, [4, 5, 13], flat=0.9)
    # pectoral fin, ragged
    p.poly([(26, 34), (16, 44), (22, 44), (20, 49), (30, 40)], 14)
    p.line(26, 35, 18, 44, 4)
    # the jaw: wide open, lower jaw jutting, gullet inside
    p.poly([(38, 26), (58, 20), (62, 28), (56, 42), (40, 38)], 1)
    p.poly([(40, 28), (56, 23), (59, 29), (54, 39), (41, 36)], lambda x, y: 9 if y < 31 else 8)
    p.poly([(40, 38), (56, 42), (63, 40), (60, 46), (42, 44)], lambda x, y: 4 if y < 43 else 3)
    for k, x in enumerate(range(42, 58, 3)):                       # upper teeth
        h = 3 + (k % 2) * 2
        p.line(x, 24 + (x - 40) * -0.25 + 1, x + 1, 24 + (x - 40) * -0.25 + h, 7)
    for k, x in enumerate(range(43, 60, 3)):                       # lower teeth, needles up
        h = 3 + ((k + 1) % 2) * 2
        p.line(x, 41 - (x - 42) * 0.1, x, 41 - (x - 42) * 0.1 - h, 7)
    # tiny cold eye high on the head
    p.blob(40, 18, 2.2, 2.2, [1, 15])
    p.set(40, 17, 12); p.set(41, 18, 1)
    # gill slits and spots
    for k in range(3):
        p.line(30 + k * 3, 22, 29 + k * 3, 30, 3)
    for (x, y) in ((24, 24), (22, 30), (35, 36), (28, 20), (44, 34)):
        p.set(x, y, 6)
    # the rod: from the brow, arching over to the lure
    pts = [(36, 14), (40, 6), (48, 2), (56, 4), (60, 9)]
    for a, b in zip(pts, pts[1:]):
        p.line(a[0], a[1], b[0], b[1], 4)
    p.blob(61, 12, 3.6, 3.6, [10, 11, 12], gloss=0.3)
    for (x, y) in ((57, 12), (65, 12), (61, 8), (61, 16)):
        p.set(x, y, 10)
    return p.finish(), pal


def trench_crab():
    """A crab of the deep trench seen three-quarter from the front: a wide
    armoured shell crusted with barnacles, legs splayed both ways, eyes on
    short stalks, phosphor spots, and two open claws held up at the party,
    the near one a great crusher."""
    pal = _pal([INK,
                '#2a1828', '#4a2438', '#723448', '#9a5058', '#c08070',   # 2-6 shell (plum -> coral)
                '#e0c8a8',                                             # 7 claw tips / highlight
                '#584860', '#8a8090', '#b8b0b0',                       # 8-10 barnacles
                '#40a070', '#a0f0b0',                                  # 11-12 phosphor
                '#1e1424',                                             # 13 underside
                '#e8d070',                                             # 14 eye
                '#3a2a38'])                                            # 15 leg shade
    SH = [2, 3, 4, 5, 6]
    p = Paint(70, 48, [SH, [8, 9, 10]])
    # legs splayed out to both sides (three each), jointed, tips on the floor
    for k in range(3):
        y = 28 + k * 3
        p.tube([(20, y), (11 - k * 2, y - 2), (6 - k * 2, y + 10 + k * 2)], 3.0, 1.6, [13, 15, 2, 3])
        p.tube([(42, y), (51 + k * 2, y - 2), (56 + k * 2, y + 10 + k * 2)], 3.2, 1.8, [15, 2, 3, 4])
    # shell: a wide oval, flattened, front edge serrated
    # a high domed carapace, lit on top, with a dark underside (sprite review r2: it read as a flat slab)
    p.blob(31, 34, 17, 5.0, [13, 13, 1], flat=0.9)
    p.blob(31, 25, 18, 12, SH, rim=7, gloss=0.25)
    p.blob(26, 19, 8, 4, [4, 5, 6])                                 # top light on the dome
    p.blob(31, 34, 15, 3.0, [13, 2], flat=0.9)
    for x in range(16, 47, 4):                                      # serrations on the front rim
        p.set(x, 35, 2); p.set(x + 1, 36, 1)
    for k in (-1, 1):                                               # carapace grooves
        p.line(31 + k * 4, 18, 31 + k * 9, 30, 3)
    # barnacle crust on the lit upper left
    for (x, y, r) in ((19, 21, 2.4), (23, 18, 2.0), (28, 17, 1.6), (16, 26, 1.8), (24, 23, 1.3)):
        p.blob(x, y, r, r, [8, 9, 10]); p.set(x, y, 1)
    for (x, y) in ((36, 21), (41, 24), (33, 28), (45, 28)):
        p.set(x, y, 11); p.set(x - 1, y - 1, 12)
    # eyes on stalks, front centre
    for x, t in ((27, -1), (36, 1)):                                # eyes on tall stalks, splayed
        p.line(x, 18, x + t * 2, 8, 3); p.line(x + 1, 18, x + 1 + t * 2, 9, 4)
        p.blob(x + t * 2, 7, 2.0, 2.0, [1, 14]); p.set(x + t * 2 - 1, 6, 7)
    # claws: arms up from the front corners, pincers open, the near (right) one big
    p.tube([(20, 30), (14, 22), (14, 14)], 2.8, 2.4, SH[:4])
    p.blob(14, 10, 5, 4, SH, rim=7)
    p.poly([(11, 7), (8, 0), (13, 2), (15, 7)], 5); p.poly([(16, 7), (20, 1), (19, 6), (17, 9)], 4)
    p.set(9, 1, 7); p.set(19, 2, 7)
    p.tube([(42, 30), (50, 22), (54, 14)], 3.6, 3.2, SH)
    p.blob(56, 10, 8, 6, SH, rot=-0.4, rim=7)
    p.poly([(55, 5), (60, -1), (67, 0), (62, 5)], 6)                # fixed finger, lit
    p.poly([(60, 11), (68, 10), (66, 14), (60, 14)], 4)             # moving finger, open
    p.line(58, 4, 66, 0, 7); p.line(61, 12, 67, 11, 2)
    for x in (59, 62, 65):
        p.set(x, 6, 7)
    for (x, y) in ((52, 7), (55, 5)):
        p.blob(x, y, 1.3, 1.3, [8, 9, 10])
    return p.finish(), pal


def deep_eel():
    """A deep eel reared up out of a silt pool in an S, long fanged jaw open,
    a fin ridge along its back, a line of green lights down its flank."""
    pal = _pal([INK,
                '#141830', '#1e2a48', '#2a4060', '#3e6078', '#6a8c98',   # 2-6 eel skin
                '#c0c8b0',                                             # 7 belly
                '#40a070', '#a0f0b0',                                  # 8-9 photophores
                '#d8e0c8',                                             # 10 teeth
                '#4a2030',                                             # 11 mouth
                '#e8d070',                                             # 12 eye
                '#586040', '#887850', '#b0a070'])                      # 13-15 silt
    SK = [2, 3, 4, 5, 6]
    p = Paint(64, 56, [SK, [13, 14, 15]])
    # silt pool it rises from
    p.blob(24, 50, 22, 4.5, [13, 14, 15], flat=0.9)
    p.blob(24, 50, 12, 2.2, [2, 3])
    # body: an S curve rising from the pool to the head at upper right
    pts = [(16, 50), (12, 42), (16, 34), (26, 30), (32, 24), (30, 16), (36, 9)]
    p.tube(pts, 6.2, 4.6, SK, rim=7)
    # belly stripe (inside of the curve, lit)
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        p.line(x0 + 3, y0, x1 + 3, y1, 7) if k in (1, 2) else None
    # fin ridge along the back
    for k in range(12):
        t = k / 11
        x = 10 + t * 22 - math.sin(t * 3.1) * 4
        y = 46 - t * 36
        p.line(x - 3, y, x - 6, y - 2, 3)
    # photophores down the flank
    for (x, y) in ((14, 44), (15, 38), (21, 33), (28, 28), (33, 21)):
        p.set(x, y, 8); p.set(x, y - 1, 9)
    # head: long, jaw open to the right
    p.blob(40, 9, 8, 5.5, SK, rot=-0.15, rim=7)
    p.poly([(42, 8), (60, 3), (62, 6), (46, 11)], 3)                # upper jaw
    p.poly([(43, 12), (58, 13), (60, 17), (44, 15)], 2)             # lower jaw, dropped
    p.poly([(44, 10), (59, 6), (57, 13), (45, 13)], 11)             # mouth
    for x in range(47, 59, 3):
        p.line(x, 6 + (59 - x) * 0.25, x, 8 + (59 - x) * 0.25, 10)
        p.line(x + 1, 13, x + 1, 11, 10)
    p.blob(41, 6, 1.8, 1.6, [1, 12]); p.set(41, 5, 9)
    return p.finish(), pal


def drowned_marine():
    """An Admiralty marine drowned at the Gate and walking again: the
    sodden red coat gone brown-grey, kelp in the crossbelts, barnacles on the
    shoulder, a shako with a broken peak, a cutlass in a grey hand and a pale
    green lamp-light where the eyes should be. Hero proportions, ~48 px."""
    pal = _pal([INK,
                '#2a2028', '#443038', '#604448', '#806058',              # 2-5 rotted coat (brick -> grey-brown)
                '#6a7870', '#98a898', '#c0ccb8',                       # 6-8 dead skin / grey-green
                '#283828', '#406030', '#607838',                       # 9-11 kelp
                '#b8b0a0',                                             # 12 crossbelt (stained white)
                '#a0f0b0',                                             # 13 eye light
                '#9098a0', '#d0d8d8'])                                 # 14-15 steel
    C = [2, 3, 4, 5]
    F = [6, 7, 8]
    p = Paint(44, 52, [C, F, [9, 10, 11]])
    # legs: trousers ragged, boots
    p.tube([(18, 32), (16, 41), (14, 48)], 3.4, 2.8, [2, 3, 4])
    p.tube([(24, 32), (27, 41), (29, 48)], 3.6, 3.0, [2, 3, 4, 5])
    p.blob(13, 49, 3.6, 1.8, [1, 2]); p.blob(30, 49, 3.8, 1.8, [1, 2])
    # torso: coat, slumped forward a little
    p.blob(21, 24, 7.5, 10, C, rot=0.12, rim=6)
    p.poly([(14, 28), (28, 28), (30, 36), (21, 34), (13, 36)], lambda x, y: 3 if x < 21 else 4)   # coat skirts
    # crossbelts, kelp knotted through them
    p.line(15, 17, 27, 31, 12); p.line(27, 17, 16, 30, 12)
    p.set(21, 24, 14)
    for (x, y) in ((17, 20), (18, 21), (25, 26), (26, 27), (19, 28)):
        p.set(x, y, 10)
    p.line(16, 30, 14, 37, 9); p.line(17, 30, 16, 36, 11)            # kelp hanging from the belt
    # barnacles on the near shoulder
    for (x, y) in ((25, 15), (27, 16)):
        p.blob(x, y, 1.4, 1.2, [14, 15]); p.set(x, y, 1)
    # far arm hanging
    p.tube([(15, 17), (12, 25), (12, 31)], 2.8, 2.4, C)
    p.blob(12, 32, 2.0, 1.8, F)
    # head: grey-green, jaw slack, lamp-green eye
    p.blob(23, 10, 5, 5.5, F, rim=8)
    p.line(23, 14, 27, 14, 6)                                       # slack jaw line
    p.set(26, 9, 13); p.set(27, 9, 13); p.set(26, 8, 8)
    p.set(22, 9, 1)
    # shako with a broken peak, sodden
    p.poly([(17, 6), (19, 0), (28, 0), (29, 6)], lambda x, y: 2 if x < 23 else 3)
    p.line(17, 6, 30, 6, 12)
    p.poly([(28, 6), (33, 8), (29, 8)], 2)                          # the peak, bent down
    p.set(21, 2, 10); p.set(22, 3, 9)                                # weed on the hat
    # near arm: cutlass held low, point toward the party
    p.tube([(27, 17), (31, 24), (35, 27)], 3.0, 2.6, C, rim=6)
    p.blob(36, 27, 2.0, 2.0, F)
    p.line(37, 25, 43, 12, 15); p.line(38, 26, 44, 13, 14)
    p.set(36, 28, 14); p.set(37, 29, 1)
    # sprite review r2 (too plain): kelp hanging off the shako and both arms, barnacles on the chest and
    # cheek, a weed sash, water dripping from the coat hem
    for (x0, y0, L, c) in ((18, 5, 9, 9), (19, 5, 7, 10), (13, 22, 8, 9), (31, 23, 6, 10), (28, 30, 7, 11)):
        for k in range(L):
            p.set(x0 + (1 if (k // 2) % 2 else 0), y0 + k, c if k % 3 else c + 1)
    for (x, y) in ((19, 19), (24, 22), (20, 12), (26, 30)):
        p.blob(x, y, 1.3, 1.1, [14, 15]); p.set(x, y, 1)
    for (x, y) in ((15, 38), (23, 37), (28, 38)):
        p.set(x, y, 13); p.set(x, y + 2, 6)
    return p.finish(), pal


def admiral_corvane(pose=0):
    """Admiral Corvane at the Seabed Gate: the man from the field sprite (navy
    coat, white facings, gold piping, cockade bicorne) drawn in hero
    proportions at the human cap (~52 px). Gold epaulettes, a sash with the
    seven stars of the Net, the boat-cloak thrown back, a straight sword
    levelled at the party and the Meridian's lamp hooked at his belt, still dark.

    pose (sprite review r7 P1-2, he slid forward in his idle pose): 0 en garde, 1 the wind-up (leaning back, the
    sword raised over his shoulder), 2 the thrust (a long lunge, the arm and blade at full stretch). The three
    share one box (painted.POSES, enemy_gfx crops them together) and swap mid-battle (BtEnemyPose)."""
    pal = _pal([INK,
                '#141834', '#1e2650', '#2c3a70', '#405498',              # 2-5 navy coat
                '#c8c8c8', '#f0ecd8',                                  # 6-7 white facings
                '#904820', '#e0b040', '#f0e0a0',                       # 8-10 gold
                '#a06848', '#d09870', '#f0c8a0',                       # 11-13 skin
                '#701c24',                                             # 14 cloak lining (crimson)
                '#a8b0c0'])                                            # 15 steel / grey hair
    C = [2, 3, 4, 5]
    S = [11, 12, 13]
    G = [8, 9, 10]
    p = _Shift(Paint(78, 72, [C, S, G, [6, 7]]), 0, 14)   # room above for the raised sword, right for the lunge
    lean = (0, -3, 5)[pose]             # the upper body leans back for the wind-up, forward into the lunge
    drop = (0, 0, 2)[pose]
    p.dx, p.dy = lean, 14 + drop
    # boat-cloak thrown back and flaring out behind him in the wind off the Gate, crimson lining (sprite review r3
    # P3-15: a final boss read small at 59x58; the flare gives him mass without breaking the 1.5x human height)
    p.poly([(18, 15), (8, 13), (1, 22), (0, 38), (2, 52), (9, 56), (14, 50), (18, 44)],
           lambda x, y: 14 if x > 4 + (y - 18) * 0.10 else (2 if x > 1 + (y - 18) * 0.05 else 3))
    for (x0, y0, x1, y1) in ((6, 24, 4, 46), (11, 26, 9, 50)):          # folds in the lining
        p.line(x0, y0, x1, y1, 1)
    # legs: white breeches, black boots, a firm stance (the lunge: the near foot far forward, the far leg straight back)
    p.dx, p.dy = 0, 14
    if pose == 2:
        p.tube([(22 + lean, 38), (15, 46), (9, 53)], 3.6, 3.0, [6, 6, 7])
        p.tube([(30 + lean, 38), (40, 44), (45, 52)], 3.8, 3.2, [6, 7, 7])
        p.tube([(11, 47), (8, 54)], 3.4, 3.2, [1, 2, 2]); p.blob(7, 55, 4.2, 2.0, [1, 2])
        p.tube([(44, 46), (46, 53)], 3.6, 3.4, [1, 2, 2]); p.blob(48, 55, 4.4, 2.0, [1, 2])
    else:
        p.tube([(21 + lean, 36), (18, 45), (16, 52)], 3.6, 3.0, [6, 6, 7])
        p.tube([(28 + lean, 36), (32, 45), (34, 52)], 3.8, 3.2, [6, 7, 7])
        p.tube([(17, 46), (16, 53)], 3.4, 3.2, [1, 2, 2]); p.blob(15, 55, 4.2, 2.0, [1, 2])
        p.tube([(33, 46), (34, 53)], 3.6, 3.4, [1, 2, 2]); p.blob(36, 55, 4.4, 2.0, [1, 2])
    p.dx, p.dy = lean, 14 + drop
    # coat skirts and body
    p.poly([(17, 30), (32, 30), (37, 46), (30, 42), (24, 38), (18, 42), (13, 44)], lambda x, y: 2 if x < 24 else 3)
    p.blob(24, 25, 8, 10, C, rot=0.05, rim=5)
    # white facings (lapels) with gold piping
    p.poly([(23, 17), (28, 17), (27, 32), (24, 32)], lambda x, y: 7 if x < 26 else 6)
    p.line(22, 17, 23, 32, 9); p.line(29, 17, 28, 32, 9)
    for y in (20, 24, 28):
        p.set(25, y, 9)
    # sash across: crimson with the seven stars of the Net
    p.line(18, 20, 31, 33, 14); p.line(18, 21, 30, 34, 14)
    for k, (x, y) in enumerate(((19, 21), (21, 23), (23, 25), (25, 27), (27, 29), (29, 31), (30, 33))):
        p.set(x, y, 10 if k < 4 else 9)
    # belt, the Meridian's lamp hooked at the hip (dark brass, unlit)
    p.line(16, 33, 32, 33, 1); p.set(24, 33, 9)
    p.line(14, 34, 13, 37, 8)
    p.blob(12, 40, 2.6, 3.2, [8, 8, 9]); p.set(12, 40, 1); p.line(11, 37, 13, 37, 9)
    # epaulettes
    p.blob(18, 15, 3.4, 2.0, G); p.blob(31, 15, 3.6, 2.0, G)
    for x in (16, 18, 20):
        p.set(x, 17, 8)
    for x in (29, 31, 33):
        p.set(x, 17, 8)
    # far arm: hand on the sword's scabbard
    p.tube([(18, 17), (15, 25), (17, 31)], 3.0, 2.6, C)
    p.line(17, 30, 20, 33, 9); p.blob(17, 31, 1.8, 1.6, S)
    # head: grey at the temples, a hard face, facing right
    p.blob(26, 8, 4.8, 5.6, S, rim=11)
    p.poly([(30, 8), (33, 10), (30, 11)], 12)                       # nose
    p.set(28, 7, 1); p.line(27, 6, 29, 6, 15)                       # eye, brow (grey)
    p.line(27, 12, 30, 12, 11)                                      # set mouth
    p.line(22, 6, 22, 10, 15); p.set(23, 11, 15)                    # grey hair at the temple, side-whisker
    # sprite review r4 P2-6 (the portrait is grey; the bare face read blond): grey hair swept back under the hat
    # and a grey queue at the nape
    p.blob(22.5, 6.5, 2.6, 4.0, [15, 15, 6])
    p.line(21, 10, 20, 13, 15); p.set(20, 14, 6)
    p.line(24, 3, 28, 3, 15)
    # bicorne, athwartships, black with gold edge and a cockade
    p.poly([(16, 4), (24, -1), (32, -1), (37, 4), (26, 3)], 1)
    p.line(16, 4, 26, 3, 9); p.line(26, 3, 37, 4, 9)
    p.blob(27, 1, 1.6, 1.4, [14, 7]); p.set(27, 1, 9)
    # near arm and sword: levelled at the party (0), raised back over the shoulder (1), at full stretch (2)
    if pose == 1:
        p.tube([(31, 17), (36, 11), (34, 4)], 3.2, 2.8, C, rim=5)
        p.line(33, 6, 37, 5, 7)                                     # white cuff
        p.blob(34, 3, 2.0, 1.8, S)
        p.line(31, 1, 36, 4, 9)                                     # gold guard
        for t in range(16):                                         # the blade back over his head
            x, y = 33 - t * 0.85, 2 - t * 0.75
            p.set(x, y, 7); p.set(x + 1, y, 15)
    elif pose == 2:
        p.tube([(31, 17), (40, 19), (49, 20)], 3.2, 2.8, C, rim=5)
        p.line(45, 18, 46, 22, 7)
        p.blob(50, 20, 2.0, 1.8, S)
        p.line(51, 18, 51, 22, 9)
        for x in range(52, 72):
            p.set(x, 20, 7); p.set(x, 21, 15)
        p.set(72, 20, 7)
    else:
        p.tube([(31, 17), (37, 21), (42, 22)], 3.2, 2.8, C, rim=5)
        p.line(38, 20, 40, 24, 7)                                   # white cuff
        p.blob(43, 22, 2.0, 1.8, S)
        p.line(44, 20, 44, 24, 9)                                   # gold guard
        for x in range(45, 60):
            p.set(x, 22 - (x - 45) * 0.08, 7); p.set(x, 23 - (x - 45) * 0.08, 15)
    return p.finish(), pal


# ===========================================================================
# The Meridian's deck (Ch7 M2): the loyal marines
# ===========================================================================
def deck_captain():
    """The Meridian's marine captain, loyal to the ship: painted_ch5's marine
    captain, coat salt-faded after the drained-sea nights and sash darkened
    with spray, so he is not the fort's officer (who shares the drawing)."""
    from painted_ch5 import marine_captain
    c, pal = marine_captain()
    pal = list(pal)
    for i, h in {2: '#141a2a', 3: '#20304a', 4: '#30486a', 5: '#46628a', 6: '#6a88aa',
                 8: '#c06a50', 13: '#6a2028'}.items():
        pal[i] = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    return c, pal


def signal_bosun():
    """A signal bosun: a broad, short sailor in a tarred jacket and striped
    shirt, knitted cap, a bosun's call on a lanyard at his lips, a furled
    signal flag on its staff swung like a club. Hero proportions (~46 px)."""
    pal = _pal([INK,
                '#181820', '#262838', '#363c50', '#4a5470',              # 2-5 tarred jacket
                '#e8e0d0', '#283878',                                  # 6-7 shirt stripes (white, navy)
                '#a06848', '#d09870', '#f0c8a0',                       # 8-10 skin
                '#8a2a2a', '#c84a3a',                                  # 11-12 knitted cap, flag red
                '#e0b040', '#f0d890',                                  # 13-14 brass call, flag yellow
                '#604028'])                                            # 15 staff wood
    C = [2, 3, 4, 5]
    S = [8, 9, 10]
    p = Paint(50, 50, [C, S])
    # legs: wide-planted, canvas trousers, bare feet
    p.tube([(18, 32), (15, 41), (13, 46)], 3.8, 3.2, [3, 4, 5])
    p.tube([(26, 32), (29, 41), (31, 46)], 4.0, 3.4, [3, 4, 5])
    p.blob(12, 47, 3.4, 1.6, S); p.blob(32, 47, 3.6, 1.6, S)
    # body: broad, jacket open over a striped shirt
    p.blob(22, 24, 9.5, 10, C, rim=5)
    p.poly([(19, 16), (25, 16), (26, 32), (18, 32)], lambda x, y: 6 if y % 3 else 7)
    p.line(14, 31, 30, 31, 1)                                       # belt
    # head: weathered, side-whiskers, knitted cap
    p.blob(23, 9, 5.2, 5.4, S, rim=8)
    p.set(25, 8, 1); p.line(24, 7, 26, 7, 2)                        # eye, brow
    p.line(19, 9, 19, 13, 2); p.set(20, 13, 2)                      # side-whiskers
    p.blob(22, 4, 5.6, 3, [11, 11, 12]); p.set(21, 2, 12); p.line(17, 6, 27, 6, 11)
    # far arm up to the bosun's call at his lips (lanyard down to the chest)
    p.tube([(16, 17), (19, 20), (25, 15)], 2.8, 2.4, C)
    p.blob(26, 13, 1.8, 1.6, S)
    p.line(27, 11, 30, 11, 13); p.set(31, 10, 14); p.set(30, 12, 13)
    p.line(25, 14, 22, 20, 14)
    # near arm: the furled flag staff swung over the shoulder toward the party
    p.tube([(29, 18), (34, 21), (36, 16)], 3.2, 2.8, C, rim=5)
    p.blob(36, 15, 2.0, 1.8, S)
    p.line(33, 22, 46, 4, 15); p.line(34, 22, 47, 5, 1)
    p.poly([(40, 8), (47, 2), (48, 7), (43, 13)], lambda x, y: 12 if (x + y) % 6 < 3 else 14)
    return p.finish(), pal


def long_gun():
    """The Meridian's long gun (Ch7 art r2: it had been the Ch6 sledge bombard): a long iron barrel on a
    four-truck naval carriage, stepped oak cheeks, a quoin wedge under the breech, breeching rope through the
    cascabel, a lit match at the vent. Faces right, muzzle at the party; drawn small enough that two guns and
    the Gun Captain stand side by side (meridian_guns)."""
    pal = _pal([INK,
                '#1e2228', '#363c46', '#566070', '#7c8898', '#b4c0cc',   # 2-6 iron
                '#3a2414', '#5e3c22', '#86603a', '#b08a5a',              # 7-10 oak
                '#d8c490',                                             # 11 rope
                '#8a6a2a', '#d0a848',                                  # 12-13 brass
                '#ff9030', '#fff0a0'])                                 # 14 match glow, 15 spark
    IR = [2, 3, 4, 5, 6]
    WD = [7, 8, 9, 10]
    p = Paint(56, 40, [IR, WD])
    # far trucks (small, dark), then the carriage bed
    for x in (14, 36):
        p.blob(x + 3, 33, 4.2, 4.2, [1, 2, 7], rim=8)
    # cheeks: stepped, oak, seen from the near side
    p.poly([(8, 30), (8, 24), (14, 24), (14, 20), (22, 20), (22, 17), (34, 17), (40, 24), (44, 30)],
           lambda x, y: 8 if y > 26 else 9)
    p.line(8, 24, 14, 24, 10); p.line(14, 20, 22, 20, 10); p.line(22, 17, 34, 17, 10)
    p.line(8, 30, 44, 30, 7); p.line(8, 31, 44, 31, 1)
    p.blob(28, 22, 1.8, 1.8, [12, 13])                               # trunnion cap-square bolt
    for x in (12, 20, 32):
        p.set(x, 27, 7)
    # near trucks: four-spoked wooden wheels on iron axles
    for x in (12, 34):
        p.blob(x, 33, 5.0, 5.0, WD, rim=7)
        p.blob(x, 33, 1.6, 1.6, [2, 4])
        p.line(x - 4, 33, x + 4, 33, 7); p.line(x, 29, x, 37, 7)
    # quoin under the breech
    p.poly([(8, 20), (16, 22), (8, 23)], 10)
    # barrel: long, tapering, breech left, muzzle swell right
    p.tube([(6, 18), (28, 15), (50, 11)], 4.6, 3.0, IR, gloss=0.25)
    p.blob(51.5, 10.8, 2.2, 3.8, IR, rot=-0.15, rim=4)
    p.blob(52.6, 10.6, 1.0, 2.2, [1, 1], rot=-0.15)
    p.blob(3, 19, 2.4, 2.4, IR, gloss=0.3)                           # cascabel
    for (x, y) in ((12, 17), (24, 15.4), (40, 12.6)):                # reinforcing rings
        for d in range(-5, 6):
            if p.get(x, y + d) in IR:
                p.set(x, y + d, 5 if d < -1 else 3)
    # breeching rope from the cascabel to ring bolts at the bulwark (off left)
    p.line(3, 19, 0, 24, 11); p.line(3, 20, 1, 27, 11)
    # the match at the vent: lit
    p.line(11, 13, 10, 9, 11)
    p.set(10, 8, 14); p.set(11, 7, 15); p.set(9, 7, 14); p.set(10, 6, 15)
    return p.finish(), pal


PAINTED_CH7B = {
    'navalgun:long': long_gun,
    'angler:abyss': abyss_angler,
    'crab:abyss': trench_crab,
    'eel:abyss': deep_eel,
    'soldier:drowned': drowned_marine,
    'admiral_boss:navy': admiral_corvane,
    'admiral_boss:navy#1': lambda: admiral_corvane(1),
    'admiral_boss:navy#2': lambda: admiral_corvane(2),
    'captain:marine': deck_captain,
    'sailor:bosun': signal_bosun,
}


if __name__ == '__main__':
    import sys
    from PIL import Image
    keys = sys.argv[2:] or list(PAINTED_CH7B)
    pics = [(k,) + PAINTED_CH7B[k]() for k in keys]
    BG = (30, 34, 52)
    S = 4
    W = sum(c.w * S + 12 for _, c, _ in pics)
    top = max(c.h * S for _, c, _ in pics)
    H = top + max(c.h for _, c, _ in pics) + 16
    sheet = Image.new('RGB', (W, H), BG)
    x = 0
    for k, c, pal in pics:
        sheet.paste(c.to_image(pal, scale=S, bg=BG), (x, top - c.h * S))
        sheet.paste(c.to_image(pal, scale=1, bg=BG), (x, H - c.h - 4))
        x += c.w * S + 12
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ch7b.png'
    sheet.save(out)
    print('wrote', out)
