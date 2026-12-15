"""Hand-composed battle pictures for the Chapter 4 enemies (Veil and the
Archive Tower). Same style rules as painted_ch1.py: clean bands, light from
the upper left, a reflected rim lower right, selective outline, readable
eyes. Pictures face right, toward the party. Each function returns
(Canvas, 16-colour palette).
"""

import math

from painted_ch1 import Paint, _pal
from painted_ch2 import recolour


# ---------------------------------------------------------------------------
def inkling():
    """Inkling: a spilled inkwell that got up and walked. A glossy blue-black
    drop with a wet trail, little pseudopod arms, letters swimming inside it,
    two pale eyes like blots of chalk."""
    pal = _pal(['#06060e',                                    # 1 outline
                '#0e1030', '#1a2050', '#263478', '#3a52a8', '#6a8ae0',   # 2-6 ink
                '#d8e4ff',                                   # 7 gloss
                '#e8e0c8', '#b8ae90',                        # 8-9 chalk eyes, letters
                '#2a0e30'])                                  # 10 deep pool
    R = [2, 3, 4, 5, 6]
    p = Paint(44, 40, [R])
    p.blob(22, 35, 18, 4.5, [10, 2, 3])                       # the puddle it stands in
    def drop(x, y):                                           # a teardrop leaning toward the party
        t = (y - 4) / 30
        hw = 14 * math.sin(min(1.0, t * 1.15) * math.pi * 0.62) if t > 0 else 0
        return abs(x - (21 + (1 - t) * 6)) <= hw
    p.blob(22, 22, 15, 15, R, mask=drop, rim=2, gloss=0.08, flat=0.5)
    p.tube([(31, 26), (37, 22), (40, 24)], 2.8, 1.6, R)       # arm reaching
    p.tube([(13, 28), (7, 31), (5, 29)], 2.6, 1.4, R)
    for (x, y) in ((16, 26), (22, 30), (19, 21), (26, 29)):  # letters drifting inside
        p.set(x, y, 9); p.set(x + 1, y, 9); p.set(x, y + 1, 9)
    for ex in (24, 30):
        p.blob(ex, 17, 2.0, 2.4, [8, 8, 7])
        p.set(ex + 0.6, 17.6, 1)
    for (x, y) in ((40, 34), (3, 36), (36, 37)):              # spatters
        p.set(x, y, 3); p.set(x + 1, y, 2)
    return p.finish(), pal


def book_moth():
    """Book Moth: a moth whose wings are two open pages, text and all, with
    a furred grey body, feathered antennae and a scatter of paper dust."""
    pal = _pal(['#0c0a08',                                    # 1 outline
                '#7a6c58', '#a89678', '#cfc0a0', '#ece2c8', '#fbf6e8',   # 2-6 paper
                '#3a3630', '#5c564c', '#8a8274',             # 7-9 body fur
                '#2a2420',                                   # 10 ink text
                '#b03a2a', '#e06a40',                        # 11-12 rubricated capital, eye glow
                '#c8a050'])                                  # 13 gilt edge
    P = [2, 3, 4, 5, 6]
    F = [7, 8, 9]
    p = Paint(56, 48, [P, F])
    # back wing (left page), then front wing (right page)
    for (pts, shade) in (([(26, 22), (4, 6), (2, 26), (24, 30)], 0),
                         ([(28, 22), (50, 4), (54, 22), (32, 32)], 1)):
        # flat pages lit toward the spine (sprite review r3 P3-16: diagonal stripe shading and six dotted text
        # lines a page turned to noise at 1x); three solid lines of text a page, 2 px apart from the edges
        p.poly(pts, lambda x, y, s=shade: P[3 - s] if abs(x - 27) < 10 else P[2 - s + 1])
    for (x0, y0, x1, dy) in ((8, 11, 20, 4), (34, 11, 48, 4)):   # lines of text
        for k in range(3):
            y = y0 + k * dy
            for x in range(x0 + (k % 2) * 2, x1 - (k == 2) * 4):
                if p.get(x, y) in P:
                    p.set(x, y, 10)
    p.blob(9, 12, 2, 2, [11, 11, 12])                         # an illuminated capital
    p.line(4, 6, 26, 22, 13); p.line(50, 4, 28, 22, 13)
    # lower wings: small torn half-pages
    p.poly([(24, 30), (14, 40), (22, 42), (27, 33)], lambda x, y: 3)
    p.poly([(31, 31), (40, 42), (46, 36), (34, 29)], lambda x, y: 4)
    # body
    p.tube([(26, 18), (28, 28), (27, 40)], 4.2, 2.0, F, rim=7)
    p.blob(28, 16, 4.2, 3.8, F)
    p.eye(29, 14, 12, 1, 6, size=1)
    for (x0, side) in ((27, -1), (30, 1)):                    # feathered antennae
        pts = [(x0 + side * k * 1.6, 13 - k * 1.8) for k in range(6)]
        for (x, y) in pts:
            p.set(x, y, 8); p.set(x + side, y + 1, 9)
    for (x, y) in ((44, 44), (10, 44), (52, 30), (4, 34)):    # paper dust
        p.set(x, y, 5)
    return p.finish(), pal


def proctor():
    """Proctor: an Academy enforcer in a slate greatcoat with a white band
    and a black cap, a brass-shod staff of office held across the body, a
    ledger chained at the belt, a face of perfect disapproval."""
    pal = _pal(['#08080c',                                    # 1 outline
                '#1e222c', '#2e3442', '#444c5e', '#5e687e', '#8490a8',   # 2-6 coat
                '#ecebe2',                                   # 7 bands / collar
                '#9a6e50', '#c89a78', '#ecc6a4',             # 8-10 skin
                '#141418',                                   # 11 cap
                '#7a5a24', '#c09848', '#f0d890',             # 12-14 brass
                '#5a3a2a'])                                  # 15 ledger
    C = [2, 3, 4, 5, 6]
    S = [8, 9, 10]
    B = [12, 13, 14]
    p = Paint(48, 64, [C, S, B])
    # coat: a tall stiff bell
    p.poly([(14, 24), (32, 24), (38, 62), (8, 62)], lambda x, y: 0)
    p.blob(23, 44, 14, 19, C, rot=0.05, rim=2, flat=0.55)
    for x in (18, 23, 28):                                    # stiff pleats
        p.line(x, 34, x - 2 + (x - 23) * 0.3, 62, 2)
    p.line(23, 26, 23, 62, 7)                                 # the white facing
    for y in (32, 38, 44):
        p.set(24, y, 13)
    # shoulders and the arm holding the staff
    p.blob(23, 27, 11, 5, C, rim=2)
    p.tube([(30, 28), (34, 36), (30, 42)], 4, 3.4, C, rim=2)
    p.blob(29, 42, 2.4, 2, S)
    # the staff across the body
    p.line(16, 56, 40, 14, 12); p.line(17, 56, 41, 14, 13)
    p.blob(41, 12, 2.6, 2.6, B, gloss=0.2)
    # ledger on a chain at the hip
    p.line(17, 46, 14, 50, 13)
    p.poly([(9, 50), (16, 49), (17, 57), (10, 58)], lambda x, y: 15 if (x + y) % 6 else 1)
    p.line(10, 50, 16, 49, 13)
    # head, collar band, cap
    p.blob(24, 17, 6.5, 7.5, S)
    p.poly([(19, 23), (29, 23), (27, 26), (21, 26)], lambda x, y: 7)
    p.blob(23, 10, 8, 4.2, [11, 11, 2], rot=-0.08)
    p.poly([(15, 12), (33, 11), (31, 13), (16, 14)], lambda x, y: 11)
    p.line(16, 12, 32, 11, 2)
    for ex in (25, 29):                                       # narrowed eyes
        p.set(ex, 17, 1); p.set(ex + 1, 17, 1)
    p.line(24, 15, 27, 16, 2); p.line(28, 16, 31, 15, 2)      # brows, drawn down
    p.line(26, 21, 29, 21, 8)                                 # thin mouth
    return p.finish(), pal


# The Proctor-General's battle picture is drawn in painted_ch6b.proctor_general (sprite review r1);
# this recolour is kept only as a reference.
proctor_general = recolour(proctor, ['#08080c', '#2a0e14', '#44141e', '#62202a', '#842e36', '#a8464a',
                                     '#f0e8c8', '#9a6e50', '#c89a78', '#ecc6a4', '#0c0c10',
                                     '#8a6a20', '#d8b048', '#fff0a0', '#6a2a2a'])


def brass_owl():
    """Brass Owl: a clockwork owl from the Academy's observatory, plates of
    brass feathers, a key turning in its back, lamp-glass eyes with iris
    shutters, talons like dividers."""
    pal = _pal(['#0c0804',                                    # 1 outline
                '#4a3010', '#7a5420', '#a87c34', '#d4a850', '#f4d888',   # 2-6 brass
                '#fff8d0',                                   # 7 shine
                '#2a2c34', '#50545e', '#8a909c',             # 8-10 steel
                '#40e0e8', '#d8ffff',                        # 11-12 lamp eyes
                '#6a3a1a'])                                  # 13 copper rivets
    B = [2, 3, 4, 5, 6]
    S = [8, 9, 10]
    p = Paint(48, 52, [B, S])
    # body: an egg of overlapping feather plates
    p.blob(22, 30, 13, 16, B, rot=-0.1, rim=2, gloss=0.08)
    for row in range(5):                                      # plate scallops
        y = 22 + row * 5
        for x in range(12, 34, 4):
            if p.get(x, y) in B:
                p.line(x, y, x + 3, y + 2, 2)
    # wing folded at the side
    p.blob(17, 32, 6, 12, B, rot=0.25, rim=2)
    for k in range(4):
        p.line(13 + k, 26 + k * 3, 19 + k, 42, 2)
    # head with ear tufts and the two lamp eyes
    p.blob(26, 14, 11, 9, B, rim=2, gloss=0.1)
    for (x0, side) in ((18, -1), (33, 1)):
        p.poly([(x0, 8), (x0 + side * 4, 0), (x0 + side * 5, 8)], lambda x, y: 5)
    for ex in (22, 31):
        p.blob(ex, 14, 4, 4, S)
        p.blob(ex, 14, 2.6, 2.6, [11, 11, 12])
        p.set(ex, 14, 1)
    p.poly([(26, 16), (28, 16), (27, 20)], lambda x, y: 9)    # beak
    # the winding key in its back
    p.line(8, 26, 3, 24, 9)
    p.blob(2, 22, 2.4, 3, S); p.blob(2, 27, 2.4, 3, S)
    # divider talons gripping a book spine
    p.poly([(14, 46), (36, 46), (36, 50), (14, 50)], lambda x, y: 13 if x % 4 else 2)
    for x in (19, 23, 27, 31):
        p.line(x, 42, x - 1, 47, 10); p.line(x, 42, x + 1, 47, 9)
    for (x, y) in ((16, 24), (28, 28), (20, 38)):            # rivets
        p.set(x, y, 13)
    return p.finish(), pal


def folio_golem():
    """Folio Golem: the Stacks' rubbish given a body: a hulking figure of
    stacked folios and ledgers bound with chain, arms of rolled maps, a
    reading lamp burning in its chest, page-scraps flapping."""
    pal = _pal(['#0a0806',                                    # 1 outline
                '#3a1e14', '#5a3020', '#7a462c', '#9c6038',  # 2-5 leather
                '#2a3c78', '#4a68b0',                        # 6-7 blue bindings
                '#6a2424', '#a84040',                        # 8-9 red bindings
                '#b8a888', '#e8dcc0',                        # 10-11 page edges
                '#4c5060', '#8a90a0',                        # 12-13 chain
                '#f89838', '#fff4c0'])                       # 14-15 lamp
    L = [2, 3, 4, 5]
    p = Paint(64, 72, [L, [6, 7], [8, 9], [10, 11], [12, 13]])

    def rect(x0, y0, x1, y1, col):
        for yy in range(int(y0), int(y1)):
            for xx in range(int(x0), int(x1)):
                p.set(xx, yy, col)

    def flat_book(x, y, w, h, cover):
        """A book lying flat, its page block toward us: cover boards top and
        bottom, cream pages between (ruled), the spine end dark on the right."""
        rect(x, y, x + w, y + h, 10)
        for yy in range(y + 1, y + h - 1):
            if (yy - y) % 2 == 0:
                p.line(x + 1, yy, x + w - 2, yy, 11 if yy < y + h - 2 else 10)
        p.line(x, y, x + w - 1, y, cover[1])
        p.line(x, y + h - 1, x + w - 1, y + h - 1, cover[0])
        p.line(x + w - 1, y, x + w - 1, y + h - 1, cover[0])
        p.line(x - 1, y, x - 1, y + h - 1, 1)

    def spine(x, y, w, h, ramp):
        """A book standing up, spine toward us: a light edge on the left, two
        tooled bands near the ends, a dark gap on its right."""
        rect(x, y, x + w, y + h, ramp[0])
        p.line(x, y, x, y + h - 1, ramp[1])
        if w > 3:
            p.line(x + 1, y, x + 1, y + h - 1, ramp[1])
        for by in (y + 2, y + h - 3):
            p.line(x, by, x + w - 2, by, 11 if ramp[0] != L[3] else 13)
        p.line(x + w, y, x + w, y + h - 1, 1)
        p.line(x, y - 1, x + w - 1, y - 1, 1)
    RAMPS = [[L[0], L[2]], [6, 7], [8, 9], [L[1], L[3]]]
    # legs: two stacks of books lying flat, page blocks toward us, set askew
    for (x0, lean) in ((15, -1), (34, 1)):
        for k in range(5):
            w = 13 - (k % 3)
            flat_book(int(x0 + lean * (4 - k) * 0.7 + (k % 2)), 59 - k * 4, w, 4, RAMPS[(k + (lean > 0)) % 4])
    # torso: three shelves of books standing on end, a flat stack in each,
    # uneven tops (the silhouette is books, not a box)
    seq = [5, 3, 4, 6, 3, 5, 4, 3, 5, 6, 4]
    for t, (y0, y1, xa, xb) in enumerate(((18, 29, 19, 46), (30, 41, 16, 49), (42, 52, 18, 47))):
        x = xa
        i = t * 3
        while x < xb - 2:
            w = min(seq[i % len(seq)], xb - x)
            if i % 5 == 2 and w >= 4:                         # a short flat stack
                for k in range(2):
                    flat_book(x, y1 - 4 - k * 4, w + 3, 4, RAMPS[(i + k) % 4])
                x += w + 4
            else:
                drop = (i * 7) % 3                            # uneven tops
                spine(x, y0 + drop, w, y1 - y0 - drop, RAMPS[i % 4])
                x += w + 1
            i += 1
    p.line(17, 22, 48, 50, 12); p.line(48, 22, 17, 50, 13)    # chains across
    p.line(18, 22, 49, 50, 13)
    # the lamp in its chest
    p.blob(32, 34, 4.5, 4.5, [14, 14, 15])
    p.blob(32, 34, 2, 2, [15])
    # arms of rolled maps
    p.tube([(46, 22), (56, 30), (60, 44)], 5, 4.2, [10, 10, 11], rim=10)
    p.tube([(18, 22), (9, 32), (6, 46)], 4.6, 4.0, [10, 10, 11], rim=10)
    for (x, y) in ((60, 46), (6, 48)):
        p.blob(x, y, 4.5, 3.2, L)
    # head: a single heavy atlas with a slit of light
    flat_book(22, 6, 20, 11, [L[1], L[3]])
    rect(22, 7, 42, 16, L[1])                                 # its board cover toward us
    p.line(22, 7, 41, 7, L[3]); p.line(22, 7, 22, 15, L[3])
    p.line(41, 8, 41, 16, 1)
    p.line(26, 11, 38, 11, 14); p.line(27, 12, 37, 12, 15)
    p.line(22, 6, 42, 6, 13)
    for (x, y) in ((14, 16), (50, 14), (44, 4), (10, 26)):    # page scraps
        p.poly([(x, y), (x + 4, y - 1), (x + 3, y + 3)], lambda xx, yy: 11)
    return p.finish(), pal


def index_engine():
    """The Index Engine: the Academy's catalogue machine, a brass cabinet the
    height of a room with a hundred drawers, telescoping arms ending in
    card-sorting claws, an orrery of gears turning in its open chest, and a
    great lamp-glass eye that reads whatever it looks at."""
    pal = _pal(['#080604',                                    # 1 outline
                '#3a2810', '#64461c', '#94702e', '#c49c48', '#ecd078',   # 2-6 brass
                '#fff4c8',                                   # 7 shine
                '#3a1e14', '#6a3c22', '#9a6038',             # 8-10 mahogany drawers
                '#e8dcc0',                                   # 11 cards
                '#2a2c34', '#5a5e6a',                        # 12-13 iron
                '#60f0f8', '#e8ffff'])                       # 14-15 eye light
    B = [2, 3, 4, 5, 6]
    W = [8, 9, 10]
    p = Paint(112, 96, [B, W, [12, 13]])
    # the cabinet body (slightly turned toward the party)
    p.poly([(26, 20), (82, 14), (86, 88), (22, 92)], lambda x, y: 0)
    for row in range(9):                                      # rows of drawers
        y0 = 22 + row * 7.6
        for col in range(6):
            x0 = 26 + col * 9.5 + row * 0.1
            if 44 <= x0 <= 66 and 30 <= y0 <= 60:
                continue                                      # the open chest
            p.poly([(x0, y0), (x0 + 8.5, y0 - 0.6), (x0 + 8.5, y0 + 6.4), (x0, y0 + 7)],
                   lambda x, y, r=row, c=col: W[(r + c) % 3] if y > y0 + 1 else 10)
            p.set(x0 + 4, y0 + 3.5, 6)                        # brass pull
            if (row * 5 + col) % 4 == 0:
                p.set(x0 + 3, y0 + 2, 11); p.set(x0 + 5, y0 + 2, 11)   # label card
    for (x0, y0, x1, y1) in ((24, 20, 84, 14), (22, 92, 86, 88)):
        p.line(x0, y0, x1, y1, 5)
        p.line(x0, y0 + 1, x1, y1 + 1, 3)
    p.line(24, 20, 22, 92, 5); p.line(84, 14, 86, 88, 2)
    # the open chest: gears turning
    p.poly([(44, 30), (68, 29), (68, 62), (44, 63)], lambda x, y: 12)
    for (cx, cy, r) in ((52, 40, 7), (62, 48, 5), (51, 55, 5)):
        for a in range(0, 360, 30):
            p.set(cx + (r + 1.2) * math.cos(math.radians(a)), cy + (r + 1.2) * math.sin(math.radians(a)), 4)
        p.blob(cx, cy, r, r, B, gloss=0.1)
        p.blob(cx, cy, r * 0.35, r * 0.35, [12, 13])
    # crown: a pediment with the great lamp eye
    p.poly([(28, 18), (54, 2), (80, 14)], lambda x, y: B[2] if x < 54 else B[1])
    p.line(28, 18, 54, 2, 6); p.line(54, 2, 80, 14, 2)
    p.blob(54, 12, 8, 6.5, [12, 13, 13])
    p.blob(55, 12, 5.5, 4.5, [14, 14, 15])
    p.blob(56, 12, 2, 2, [1, 1, 12])
    p.set(53, 10, 15)
    # telescoping arms with sorting claws, one reaching for the party
    p.tube([(84, 34), (96, 30), (106, 38)], 3.6, 2.6, [12, 13, 13])
    for k in range(3):                                        # telescoping collars
        p.blob(88 + k * 6, 32 + k * 1.6, 2.8, 3.2, B)
    for d in (-1, 1):
        p.line(106, 38, 110, 38 + d * 5, 13); p.line(110, 38 + d * 5, 108, 38 + d * 8, 13)
    p.poly([(103, 42), (109, 41), (110, 47), (104, 48)], lambda x, y: 11)   # a card in its grip
    p.tube([(24, 40), (12, 50), (8, 62)], 3.4, 2.4, [12, 13, 13])
    for d in (-1, 1):
        p.line(8, 62, 4 + d * 3, 66, 13)
    # feet: four brass claws
    for x in (26, 40, 66, 82):
        p.blob(x, 92, 5, 2.6, B)
    # index cards fluttering
    for (x, y, a) in ((96, 60, 0.3), (12, 30, -0.4), (100, 12, 0.1), (90, 80, -0.2), (6, 80, 0.5)):
        dx, dy = math.cos(a) * 3, math.sin(a) * 3
        p.poly([(x - dx, y - dy), (x + dx, y + dy), (x + dx + 1, y + dy + 3), (x - dx + 1, y - dy + 3)],
               lambda xx, yy: 11)
    return p.finish(), pal


def hue_shift(fn, deg=0.0, sat=1.0, val=1.0):
    """A recolour by rotating the hue of every palette entry (keeps the shading ramps)."""
    import colorsys

    def f():
        c, pal = fn()
        out = [pal[0]]
        for (r, g, b) in pal[1:]:
            h, s_, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            r2, g2, b2 = colorsys.hsv_to_rgb((h + deg / 360) % 1.0, min(1, s_ * sat), min(1, v * val))
            out.append((round(r2 * 255), round(g2 * 255), round(b2 * 255)))
        return c, out
    return f


# ---- the pilgrim road (start of Chapter 4): stronger kin of the flats and the abbey ----
from painted_ch2 import sand_ray, sea_louse  # noqa: E402
from painted_ch3 import drowned_monk, barnacle_knight  # noqa: E402
mire_ray = hue_shift(sand_ray, 95, 0.9, 0.75)            # slate-green, darker
silt_louse = hue_shift(sea_louse, 25, 1.2, 0.85)
pilgrim_shade = hue_shift(drowned_monk, 70, 0.8, 1.3)   # ash and pale violet: a drowned pilgrim (r3 P3-16: lighter
#                                                          and less grey so it doesn't go to mush at 1x)
reef_knight = hue_shift(barnacle_knight, -15, 2.6, 1.25)    # coral-red plates


PAINTED_CH4 = {
    'ray:mire': mire_ray,
    'louse:silt': silt_louse,
    'ghost:pilgrim': pilgrim_shade,
    'knight:reef': reef_knight,
    'slime:ink': inkling,
    'moth:paper': book_moth,
    'robed:proctor': proctor,
    'owl:brass': brass_owl,
    'golem:paper': folio_golem,
    'engine_boss:brass': index_engine,
}


if __name__ == '__main__':
    import sys
    from PIL import Image
    pics = [f() for f in PAINTED_CH4.values()]
    W = sum(c.w * 2 + 8 for c, _ in pics)
    H = max(c.h * 2 for c, _ in pics)
    sheet = Image.new('RGB', (W, H), (36, 44, 60))
    x = 0
    for c, pal in pics:
        im = c.to_image(pal, scale=2, bg=(36, 44, 60))
        sheet.paste(im, (x, 0)); x += c.w * 2 + 8
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ch4_enemies.png'
    sheet.save(out)
    print('wrote', out)
