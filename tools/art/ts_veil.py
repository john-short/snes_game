"""Veil tileset: the island city of scholars and its Archive Tower.

Key light: clear, high sea-light from the upper left. Veil is built of pale
marble gone honey-coloured with age, roofed in blue slate, with brass
everywhere a scholar could find an excuse for it. The canals that ran between
its quarters are dry now: mud beds with the last puddles, spanned by little
bridges that cross nothing. Inside the Archive the light turns warm: lamp
brass, mahogany cases, book spines in red, blue and green, a checkered marble
floor.

Ground is pale setts ('pave', variants, 'pave_sh') with lawns ('lawn') and
the dry canals ('canal', solid). Interiors use the checkered marble
('marble', 'marble_sh'), parquet ('parquet') and a blue carpet ('carpet').
Buildings are the marble mass ('stone', upper terrain) with two-cell faces
('stone_face2'/'stone_face'); roofs are slate ('roof', 'roof2', 'eave').
Face features (placed by hand, '<name>2' above '<name>'): window, window_lit,
door (DOOR), shop (DOOR), banner, vplaque, arch (DOOR, dark), gate_0/gate_1
(the Academy gate), shelf, shelf_b, shelf_l (with a ladder), cards (catalogue
drawers), chart (a star chart), gears (the Index Engine's wall works).

Palettes
  1 pave    setts, checkered marble, gold inlay, contact shade
  2 stone   marble ashlar, slate roofs, ivy
  3 green   lawns, hedges, trees, fountain water (cycled), canal mud
  4 wood    mahogany, parquet, book spines, paper
  5 brass   lamps, orrery, gears, iron, flames (cycled), ink, a cold glow
  6 glass   window glass (dark and lit), banners, awnings, a marble copy
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
from tileset import Tileset, SOLID, DOOR, COUNTER  # noqa: E402
import artkit as K  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


PALS = [
    # 1 pave
    H('#121218', '#34343c', '#5e5c5a', '#7c7872', '#9a958c', '#b8b2a4', '#d6d0c0', '#545a6c',
      '#686e80', '#7e8596', '#c8a048', '#ecd480', '#3c3c44', '#5a6a3c', '#ece6d6'),
    # 2 stone
    H('#14141c', '#24242e', '#3a3a46', '#6c6a6a', '#8e8a86', '#aea8a0', '#ccc6ba', '#e4dfd2',
      '#f6f2e8', '#33394c', '#4e566e', '#6e7890', '#98a2b8', '#2e5034', '#4e7c44'),
    # 3 green
    H('#0c140e', '#24401e', '#3a6228', '#5a8a38', '#84b04c', '#18301a', '#3a2e22', '#5a4632',
      '#7a6448', '#1e4a5a', '#2e7080', '#8e8a86', '#b8b2a4', '#d6d0c0', '#d86a8a'),
    # 4 wood
    H('#140a08', '#3a1e14', '#5a3020', '#7a462c', '#9c6038', '#c08452', '#8c2a2a', '#c04a3a',
      '#2a3c78', '#4a68b0', '#2a5a3a', '#4a8a52', '#d8b050', '#e8dcc0', '#b8a888'),
    # 5 brass
    H('#100c08', '#4a3414', '#7a5a24', '#b08a3a', '#e0c068', '#fff0b0', '#2a2c34', '#4c5060',
      '#8a90a0', '#f89838', '#f8d070', '#fff4c0', '#1a1c3a', '#3a4a9a', '#80e0f0'),
    # 6 glass
    H('#10101a', '#1e3a5a', '#3a6a94', '#f0d890', '#f8f0c8', '#243a7a', '#3a5ab0', '#d0a840',
      '#a83a34', '#e8dcc4', '#3a7a52', '#8e8a86', '#ccc6ba', '#f6f2e8', '#2a2a36'),
]

# pave (1)
F_OUT, GROUT = P(1, 1), P(1, 2)
SETT = [P(1, 3), P(1, 4), P(1, 5), P(1, 6), P(1, 7)]
SLATEF = [P(1, 8), P(1, 9), P(1, 10)]
INLAY = [P(1, 11), P(1, 12)]
F_SH, MOSSF, CREAM = P(1, 13), P(1, 14), P(1, 15)
# stone (2)
S_OUT = P(2, 1)
MASS = [P(2, 2), P(2, 3)]
MARB = [P(2, 4), P(2, 5), P(2, 6), P(2, 7), P(2, 8), P(2, 9)]
SLATE = [P(2, 10), P(2, 11), P(2, 12), P(2, 13)]
IVY = [P(2, 14), P(2, 15)]
# green (3)
G_OUT = P(3, 1)
GRASS = [P(3, 2), P(3, 3), P(3, 4), P(3, 5)]
HEDGE = P(3, 6)
MUD = [P(3, 7), P(3, 8), P(3, 9)]
WAT = [P(3, 10), P(3, 11)]
KERB = [P(3, 12), P(3, 13), P(3, 14)]                   # pale stone (canal kerbs, fountain rim)
BLOOM = P(3, 15)
# wood (4)
D_OUT = P(4, 1)
WOOD = [P(4, 2), P(4, 3), P(4, 4), P(4, 5), P(4, 6)]
BRED = [P(4, 7), P(4, 8)]
BBLUE = [P(4, 9), P(4, 10)]
BGREEN = [P(4, 11), P(4, 12)]
GILT = P(4, 13)
PAPER = [P(4, 15), P(4, 14)]
# brass (5)
B_OUT = P(5, 1)
BRASS = [P(5, 2), P(5, 3), P(5, 4), P(5, 5), P(5, 6)]
IRON = [P(5, 7), P(5, 8), P(5, 9)]
FLAME = [P(5, 10), P(5, 11), P(5, 12)]                   # cycled
INK = [P(5, 13), P(5, 14)]
COLD = P(5, 15)
# glass (6)
L_OUT = P(6, 1)
GLASS = [P(6, 2), P(6, 3)]
LIT = [P(6, 4), P(6, 5)]
BAN = [P(6, 6), P(6, 7)]
BGOLD = P(6, 8)
AWN = [P(6, 9), P(6, 10)]
AWN_G = P(6, 11)
GMARB = [P(6, 12), P(6, 13), P(6, 14)]
GDARK = P(6, 15)


def _rgb(i):
    return PALS[i // 16 - 1][i % 16]


def pal_fix_block(cv, bx, by, pal):
    targets = [P(pal, s) for s in range(1, 16) if PALS[pal - 1][s] != (0, 0, 0)]
    for y in range(by, min(cv.h, by + 8)):
        for x in range(bx, min(cv.w, bx + 8)):
            v = cv.px[y][x]
            if v and v // 16 != pal:
                rgb = _rgb(v)
                cv.px[y][x] = min(targets, key=lambda t: sum((a - c) ** 2 for a, c in zip(_rgb(t), rgb)))


def one_pal(cv, prefer):
    """Where an 8x8 block mixes palettes, recolour it into the palette that
    covers most of its pixels (ties go to `prefer`)."""
    for by in range(0, cv.h, 8):
        for bx in range(0, cv.w, 8):
            counts = {}
            for y in range(by, by + 8):
                for x in range(bx, bx + 8):
                    v = cv.px[y][x]
                    if v:
                        counts[v // 16] = counts.get(v // 16, 0) + 1
            if len(counts) < 2:
                continue
            best = max(counts, key=lambda p: (counts[p], p == prefer))
            pal_fix_block(cv, bx, by, best)
    return cv


def force_pal(cv, pal):
    """Move every block that uses `pal` wholly into it (glass in a marble face)."""
    for by in range(0, cv.h, 8):
        for bx in range(0, cv.w, 8):
            if any(cv.px[y][x] and cv.px[y][x] // 16 == pal for y in range(by, by + 8) for x in range(bx, bx + 8)):
                pal_fix_block(cv, bx, by, pal)
    return cv


# ---------------------------------------------------------------------------
# textures
# ---------------------------------------------------------------------------
def sett_tex(seed, worn=0.0):
    """Small pale setts in staggered courses (4 px), each stone its own tone,
    lit on its top edge, joints in grout rather than black."""
    r = random.Random(seed)
    c = Canvas(16, 16, SETT[2])
    for row in range(4):
        y0 = row * 4
        off = r.randrange(0, 6)
        x = -off
        while x < 16:
            w = r.choice((4, 5, 6))
            tone = r.choice((1, 2, 2, 3, 3))
            for y in range(y0, y0 + 4):
                for xx in range(x, x + w):
                    k = tone + (1 if y == y0 + 1 else 0) - (1 if y == y0 + 3 else 0)
                    c.set(xx % 16, y, SETT[max(0, min(4, k))])
            for y in range(y0, y0 + 4):
                c.set(x % 16, y, GROUT)
            x += w
        c.hline(0, y0, 16, GROUT)
    for _ in range(int(3 * worn)):
        x, y = r.randrange(16), r.randrange(16)
        c.set(x, y, MOSSF); c.set((x + 1) % 16, y, MOSSF)
    return c


def marble_tex(seed, dark_first=True):
    """Checkered marble (two 8 px squares per row): cream and slate-blue, a
    vein or two, a gold inlay dot where four squares meet."""
    r = random.Random(seed)
    c = Canvas(16, 16)
    for qy in range(2):
        for qx in range(2):
            dark = (qx + qy) % 2 == (0 if dark_first else 1)
            cols = SLATEF if dark else SETT[2:]
            for y in range(8):
                for x in range(8):
                    k = 1 + (1 if y < 2 and x < 6 else 0) - (1 if y == 7 or x == 7 else 0)
                    c.set(qx * 8 + x, qy * 8 + y, cols[max(0, min(len(cols) - 1, k))])
            vx = r.randrange(1, 6)
            for k in range(6):                       # a vein
                c.set(qx * 8 + min(6, vx + k // 2), qy * 8 + 1 + k, cols[0] if not dark else cols[2])
    c.set(7, 7, INLAY[1]); c.set(8, 8, INLAY[0]); c.set(7, 8, INLAY[0]); c.set(8, 7, INLAY[1])
    return c


def ashlar(cv, x0, y0, w, h, seed, cols=MARB):
    """Marble courses (5 px high), each block lit on top and dark at the foot."""
    r = random.Random(seed)
    for row in range((h + 4) // 5):
        y = y0 + row * 5
        off = r.randrange(0, 8)
        bx = x0 - off
        while bx < x0 + w:
            bw = r.choice((7, 8, 10, 11))
            tone = r.choice((2, 3, 3, 4))
            for yy in range(y, min(y + 5, y0 + h)):
                for xx in range(max(bx, x0), min(bx + bw, x0 + w)):
                    k = tone + (1 if yy == y + 1 else 0) - (1 if yy == y + 4 else 0)
                    cv.set(xx, yy, cols[max(0, min(len(cols) - 1, k))])
            if x0 <= bx < x0 + w:
                cv.vline(bx, y, min(5, y0 + h - y), cols[1])
            bx += bw
        if y < y0 + h:
            cv.hline(x0, y, w, cols[1])


def _sides(c, le, re_):
    for side, on in (('l', le), ('r', re_)):
        if not on:
            continue
        for y in range(c.h):
            for i in range(2):
                c.px[y][i if side == 'l' else 15 - i] = 0
            c.set(2 if side == 'l' else 13, y, S_OUT)
            c.set(3 if side == 'l' else 12, y, MARB[5] if side == 'l' else MARB[1])


def face_col(le, re_, seed, ivy=0.0):
    """Two-cell marble face (32 px): a cornice, courses, a plinth."""
    r = random.Random(seed)
    c = Canvas(16, 32)
    ashlar(c, 0, 5, 16, 22, seed)
    for x in range(16):
        c.set(x, 0, MARB[5]); c.set(x, 1, MARB[4]); c.set(x, 2, MARB[2]); c.set(x, 3, MARB[0]); c.set(x, 4, S_OUT)
    for x in range(16):
        c.set(x, 27, MARB[4]); c.set(x, 28, MARB[3]); c.set(x, 29, MARB[2]); c.set(x, 30, MARB[0])
        c.set(x, 31, S_OUT)
    if ivy:
        for x in range(16):
            top = int(14 + 10 * (1 - ivy) + 4 * math.sin(x * 0.9 + seed))
            for y in range(top, 27):
                if r.random() < 0.75:
                    c.set(x, y, IVY[(x + y) % 3 == 0])
    _sides(c, le, re_)
    return c


# ---------------------------------------------------------------------------
# face features
# ---------------------------------------------------------------------------
def window_face(seed, lit=False, ivy=0.0):
    """A tall sash window with a stone surround, shutters and a flower box."""
    c = face_col(0, 0, seed, ivy=ivy)
    c.rect(3, 6, 10, 18, MARB[5]); c.rect(4, 7, 8, 16, S_OUT)
    for y in range(8, 22):
        for x in range(5, 11):
            if lit:
                col = LIT[1] if (x < 7 and y < 14) else LIT[0]
            else:
                col = GLASS[1] if (x - 5) + (y - 8) // 2 < 3 else GLASS[0]
            c.set(x, y, col)
    c.vline(7, 8, 14, L_OUT); c.vline(8, 8, 14, L_OUT); c.hline(5, 14, 6, L_OUT)
    c.rect(1, 7, 2, 15, BAN[0]); c.rect(13, 7, 2, 15, BAN[0])         # shutters
    for y in range(8, 22, 3):
        c.set(1, y, BAN[1]); c.set(13, y, BAN[1])
    c = force_pal(c, 6)
    c.rect(3, 23, 10, 3, WOOD[2])                                       # flower box
    for x in range(3, 13):
        c.set(x, 22, BLOOM if x % 3 else GRASS[2])
        c.set(x, 21, GRASS[3] if x % 2 else 0) if x % 2 else None
    return one_pal(c, 6)


def door_face(seed, shop=None):
    """A panelled door under a fanlight; a shop door hangs a sign."""
    c = face_col(0, 0, seed)
    c.rect(3, 8, 10, 23, MARB[5]); c.rect(4, 9, 8, 22, S_OUT)
    for y in range(10, 31):
        for x in range(5, 11):
            c.set(x, y, WOOD[2] if x < 8 else WOOD[1])
    for y in range(10, 14):
        for x in range(5, 11):
            if ((x - 7.5) / 3) ** 2 + ((y - 14) / 4) ** 2 < 1:
                c.set(x, y, LIT[0] if (x + y) % 3 else LIT[1])
    c.hline(5, 14, 6, D_OUT)
    for (x, y) in ((6, 17), (9, 17), (6, 24), (9, 24)):
        c.rect(x - 1, y, 2, 5, WOOD[3])
    c.set(10, 22, BRASS[3])
    if shop:
        sx = 12
        c.hline(9, 9, 6, IRON[1]); c.vline(13, 9, 3, IRON[1])
        c.rect(sx - 1, 12, 5, 6, shop[0]); c.rect(sx, 13, 3, 4, shop[1])
    return one_pal(c, 4)


def arch_face(seed):
    """A round-headed archway into darkness (a passage)."""
    c = face_col(0, 0, seed)
    for y in range(6, 32):
        for x in range(2, 14):
            if y >= 13 and abs(x - 7.5) <= 6 or ((x - 7.5) / 6) ** 2 + ((y - 13) / 7) ** 2 < 1:
                inner = (y >= 13 and abs(x - 7.5) <= 4.5) or ((x - 7.5) / 4.5) ** 2 + ((y - 13) / 5.5) ** 2 < 1
                c.set(x, y, MASS[0] if inner else (MARB[5] if x < 7 else MARB[2]))
    c.set(7, 6, MARB[1]); c.set(8, 6, MARB[1])
    return c


def banner_face(seed):
    """The Academy banner: blue, a gold open book over a lantern."""
    c = face_col(0, 0, seed)
    c.hline(2, 5, 12, BRASS[3])
    for y in range(6, 27):
        for x in range(4, 12):
            if y < 23 or abs(x - 7.5) > (y - 23) * 1.1:
                c.set(x, y, BAN[1] if x < 6 else BAN[0])
    c.hline(4, 6, 8, BGOLD)
    for x in range(5, 11):                           # the open book
        c.set(x, 11 - (1 if x in (5, 10) else 0), BGOLD); c.set(x, 12, BGOLD)
    c.vline(7, 14, 4, BGOLD); c.vline(8, 14, 4, BGOLD); c.hline(6, 18, 4, BGOLD)
    c = force_pal(c, 6)
    c.hline(2, 5, 12, BRASS[3])
    return one_pal(c, 6)


def plaque_face(seed):
    c = face_col(0, 0, seed)
    c.rect(3, 9, 10, 11, BRASS[2]); c.rect(4, 10, 8, 9, BRASS[3])
    c.hline(3, 9, 10, BRASS[4]); c.vline(12, 9, 11, BRASS[1]); c.hline(3, 19, 10, BRASS[1])
    for y in (12, 14, 16):
        for x in range(5, 11):
            if (x * 5 + y) % 4:
                c.set(x, y, BRASS[1])
    return one_pal(c, 5)


def books_row(c, y0, h, seed, x0=2, x1=14, lean=True):
    """One shelf of book spines (book heights vary, a gap, maybe a leaning book)."""
    r = random.Random(seed)
    x = x0
    while x < x1:
        w = r.choice((1, 2, 2, 2, 3))
        if r.random() < 0.08 and x + 3 < x1:
            x += 2
            continue
        bh = h - r.choice((0, 0, 1, 2))
        pair = r.choice((BRED, BBLUE, BGREEN, BRED, BBLUE, (WOOD[3], WOOD[4]), (PAPER[0], PAPER[1])))
        for xx in range(x, min(x + w, x1)):
            for yy in range(y0 + h - bh, y0 + h):
                c.set(xx, yy, pair[1] if xx == x else pair[0])
            if bh > 3:
                c.set(xx, y0 + h - bh + 1, GILT if r.random() < 0.6 else pair[1])
        x += w


def shelf_face(seed, kind='a'):
    """A mahogany bookcase standing against the wall (two cells tall)."""
    c = Canvas(16, 32)
    c.rect(0, 0, 16, 32, WOOD[1])
    c.hline(0, 0, 16, WOOD[4]); c.hline(0, 1, 16, WOOD[3]); c.hline(0, 2, 16, D_OUT)
    c.vline(0, 0, 32, WOOD[3]); c.vline(1, 0, 32, WOOD[2]); c.vline(15, 0, 32, D_OUT); c.vline(14, 0, 32, WOOD[2])
    shelves = (3, 10, 17, 24)
    for k, y in enumerate(shelves):
        c.rect(2, y, 12, 6, WOOD[0])
        if kind == 'c' and k == 3:                   # bottom: closed doors
            c.rect(2, y, 12, 6, WOOD[2]); c.vline(7, y, 6, D_OUT); c.vline(8, y, 6, WOOD[3])
            c.set(6, y + 3, GILT); c.set(9, y + 3, GILT)
        else:
            books_row(c, y, 6, seed * 7 + k)
        c.hline(2, y + 6, 12, WOOD[3])
    c.hline(0, 31, 16, D_OUT); c.hline(0, 30, 16, WOOD[2])
    if kind == 'l':                                  # a rolling ladder
        for y in range(1, 32):
            c.set(4, y, WOOD[4]); c.set(11, y, WOOD[4])
        for y in range(4, 31, 4):
            c.hline(4, y, 8, WOOD[3])
        c.hline(3, 0, 10, BRASS[3])
    return one_pal(c, 4)


def cards_face(seed):
    """Catalogue cabinet: rows of little drawers with brass pulls and labels."""
    c = Canvas(16, 32)
    c.rect(0, 0, 16, 32, WOOD[2])
    c.hline(0, 0, 16, WOOD[4]); c.hline(0, 1, 16, WOOD[3]); c.hline(0, 2, 16, D_OUT)
    for y in range(3, 30, 5):
        for x in (1, 8):
            c.rect(x, y, 7, 4, WOOD[3]); c.hline(x, y, 7, WOOD[4]); c.hline(x, y + 4, 7, D_OUT)
            c.set(x + 2, y + 2, PAPER[1]); c.set(x + 3, y + 2, PAPER[1]); c.set(x + 5, y + 2, GILT)
    c.vline(0, 0, 32, WOOD[3]); c.vline(15, 0, 32, D_OUT); c.hline(0, 31, 16, D_OUT)
    return c


def chart_face(seed):
    """A star chart framed on the marble wall: constellations and a tide dial."""
    c = face_col(0, 0, seed)
    c.rect(2, 6, 12, 18, BRASS[2]); c.rect(3, 7, 10, 16, INK[0])
    r = random.Random(seed)
    for _ in range(12):
        c.set(r.randrange(3, 13), r.randrange(7, 23), BRASS[4] if r.random() < 0.6 else COLD)
    c.line(4, 9, 8, 12, INK[1]); c.line(8, 12, 11, 10, INK[1]); c.line(8, 12, 9, 17, INK[1])
    c.ellipse(8, 18, 3, 3, INK[1], fill=False)
    return one_pal(c, 5)


def gears_face(seed, glow=False):
    """The Index Engine's wall works: brass gears and conduits in the wall."""
    c = Canvas(16, 32)
    c.rect(0, 0, 16, 32, IRON[0])
    c.hline(0, 0, 16, IRON[2]); c.hline(0, 1, 16, IRON[1]); c.hline(0, 2, 16, B_OUT)

    def gear(cx, cy, rr):
        for a in range(0, 360, 30):
            x = cx + (rr + 1) * math.cos(math.radians(a))
            y = cy + (rr + 1) * math.sin(math.radians(a))
            c.set(int(round(x)), int(round(y)), BRASS[2])
        K.lit_ellipse(c, cx, cy, rr, rr, BRASS[1:5])
        c.ellipse(cx, cy, max(1, rr / 3), max(1, rr / 3), IRON[0])
    gear(5, 9, 3.5)
    gear(11, 15, 2.5)
    gear(6, 22, 3)
    c.vline(13, 3, 28, COLD if glow else IRON[2]); c.vline(14, 3, 28, IRON[1])
    c.hline(0, 30, 16, IRON[1]); c.hline(0, 31, 16, B_OUT)
    return c


# ---------------------------------------------------------------------------
def build_veil(outdir=None):
    ts = Tileset('veil')
    for i, pal in enumerate(PALS, 1):
        ts.palette(i, pal)
    ts.cycle(5, 10, 3, 7)        # lamp flames

    pave = sett_tex(1)
    ts.add('void', Canvas(16, 16, F_OUT), attr=SOLID)
    ts.add('pave', pave)
    ts.add('pave2', sett_tex(5))
    ts.add('pave3', sett_tex(9, worn=1.0))

    def shaded(base, shade, keep):
        sh = base.copy()
        for y in range(7):
            for x in range(16):
                if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                    sh.px[y][x] = shade if sh.px[y][x] not in keep else F_OUT
        return sh
    ts.add('pave_sh', shaded(pave, F_SH, (GROUT,)))
    marble = marble_tex(2)
    ts.add('marble', marble)
    ts.add('marble2', marble_tex(6))
    msh = marble.copy()
    for y in range(7):
        for x in range(16):
            if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                v = msh.px[y][x]
                msh.px[y][x] = SLATEF[0] if v in SETT or v in INLAY else F_OUT
    ts.add('marble_sh', msh)
    ts.canon = {'pave2': 'pave', 'pave3': 'pave', 'pave_sh': 'pave', 'marble2': 'marble', 'marble_sh': 'marble'}
    ts.void = [MASS[0], MASS[1]]
    ts.shadows = {'pave': 'pave_sh', 'pave2': 'pave_sh', 'pave3': 'pave_sh',
                  'marble': 'marble_sh', 'marble2': 'marble_sh'}

    # lawn on setts (palette 3 over palette 1 can't share a block: soft edge uses
    # the lawn's own dark green as the 'outer' colour so the blocks stay green)
    lawn = K.tex(16, 16, [GRASS[0], GRASS[1], GRASS[1], GRASS[2]], scale=4, seed=3, contrast=0.8)
    r = random.Random(3)
    for _ in range(10):
        x, y = r.randrange(16), r.randrange(1, 16)
        lawn.set(x, y, GRASS[3]); lawn.set(x, y - 1, GRASS[2])
    for (x, y) in ((4, 5), (12, 11)):
        lawn.set(x, y, BLOOM)
    lawn_edge = Canvas(16, 16, HEDGE)
    for y in range(16):
        for x in range(16):
            lawn_edge.set(x, y, MUD[2] if (x * 3 + y * 5) % 7 else MUD[1])     # a gravel border
    ts.add_terrain('lawn', K.soft_quadrants(lawn, lawn_edge, depth=3, radius=5, soft=1.5, edge=HEDGE, seed=5),
                   base='pave')
    # the dry canal: mud bed with the last puddles, stone kerbs (palette 3 + kerb in green pal)
    mud = K.tex(16, 16, [MUD[0], MUD[1], MUD[1], MUD[2]], scale=4, seed=11, contrast=0.9)
    for (x, y) in ((3, 4), (10, 9), (6, 13)):
        mud.set(x, y, MUD[0]); mud.set(x + 1, y, MUD[0]); mud.set(x, y + 1, MUD[2])
    mud.ellipse(11, 4, 2.5, 1.2, WAT[0]); mud.set(10, 4, WAT[1])
    # the kerb outside the bed: the setts re-toned into palette 3 so a block
    # never mixes palettes (light mud tones for stone, the dark outline for joints)
    kmap = {SETT[0]: KERB[0], SETT[1]: KERB[0], SETT[2]: KERB[1], SETT[3]: KERB[1], SETT[4]: KERB[2], GROUT: MUD[0],
            MOSSF: GRASS[1]}
    kerb = pave.copy()
    for y in range(16):
        for x in range(16):
            kerb.px[y][x] = kmap.get(kerb.px[y][x], KERB[1])
    ts.add_terrain('canal', K.soft_quadrants(mud, kerb, depth=4, radius=4, soft=0.0, edge=KERB[2], edge2=MUD[0],
                                             seed=12), attr=SOLID, base='pave')
    # bridges over the canal (walkable)
    for nm, vert in (('bridge_v', True), ('bridge_h', False)):
        b = Canvas(16, 16)
        for y in range(16):
            for x in range(16):
                u, v = (x, y) if vert else (y, x)
                if 2 <= u <= 13:
                    k = 3 if (v % 4) == 1 else 2 if (v % 4) else 1
                    b.set(x, y, SETT[k])
                elif u in (1, 14):
                    b.set(x, y, SETT[4] if u == 1 else SETT[0])
                else:
                    b.set(x, y, F_OUT)
        ts.add(nm, b)

    # parquet and the archive carpet
    def parquet_tex(seed):
        c = Canvas(16, 16)
        for by in range(4):
            for bx in range(4):
                horiz = (bx + by) % 2 == 0
                tone = 2 + ((bx * 3 + by * 5 + seed) % 3)
                for y in range(4):
                    for x in range(4):
                        xx, yy = bx * 4 + x, by * 4 + y
                        line = (y == 0) if horiz else (x == 0)
                        c.set(xx, yy, WOOD[tone - 1] if line else WOOD[min(4, tone)] if (x + y) % 5 == 0 else WOOD[tone])
        return c
    parq = parquet_tex(1)
    ts.add('parquet', parq)
    psh = parq.copy()
    for y in range(7):
        for x in range(16):
            if y < 3 or K.bayer(x, y) > (y - 3) / 4:
                psh.px[y][x] = WOOD[0] if psh.px[y][x] != D_OUT else D_OUT
    ts.add('parquet_sh', psh)
    ts.canon['parquet_sh'] = 'parquet'
    ts.shadows['parquet'] = 'parquet_sh'
    carpet = Canvas(16, 16, BBLUE[0])
    for y in range(16):
        for x in range(16):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                carpet.set(x, y, BBLUE[1])
    carpet.set(4, 4, GILT); carpet.set(12, 12, GILT)
    cedge = Canvas(16, 16, GILT)
    ts.add_terrain('carpet', K.soft_quadrants(carpet, parq, depth=2, radius=2, soft=0.0, edge=GILT, edge2=BRED[0],
                                              seed=13), base='parquet')

    # the marble mass and its faces
    # only MASS colours (no lighter speck): black on dark maps (ts.void)
    mass = K.tex(16, 16, [MASS[0], MASS[0], MASS[1], MASS[1]], scale=4, seed=2, contrast=0.5)
    ts.add_terrain('stone', K.soft_quadrants(mass, Canvas(16, 16), depth=2, radius=3, soft=0.6, edge=S_OUT,
                                             edge2=MARB[0], seed=6),
                   attr=SOLID, upper=True, pri=False, base='pave')

    def face_pair(nm, fc, attr1=SOLID, ground=pave, base='pave'):
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add(nm + '2', top, attr=SOLID)
        ts.add(nm, ground, upper=fc.sub(0, 16, 16, 16), attr=attr1, upper_pri=False, base=base)

    for sfx, le, re_ in (('', 0, 0), ('_l', 1, 0), ('_r', 0, 1), ('_lr', 1, 1)):
        fc = face_col(le, re_, 3)
        top = mass.copy()
        top.blit(fc.sub(0, 0, 16, 16), 0, 0)
        ts.add('stone_face2' + sfx, top, attr=SOLID)
        ts.add('stone_face' + sfx, pave, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='pave')
    face_pair('ivy', face_col(0, 0, 4, ivy=0.8))
    face_pair('window', window_face(11))
    face_pair('window_lit', window_face(12, lit=True))
    face_pair('window_ivy', window_face(13, ivy=0.7))
    face_pair('door', door_face(14), attr1=DOOR)
    face_pair('shop', door_face(15, shop=(BRASS[2], BRASS[4])), attr1=DOOR)
    face_pair('arch', arch_face(16), attr1=DOOR)
    face_pair('banner', banner_face(17))
    face_pair('vplaque', plaque_face(18))
    face_pair('chart', chart_face(19), ground=marble, base='marble')
    # interior faces stand on marble
    for nm, fc in (('shelf', shelf_face(21)), ('shelf_b', shelf_face(22, 'c')), ('shelf_l', shelf_face(23, 'l')),
                   ('cards', cards_face(24)), ('gears', gears_face(25)), ('gears_lit', gears_face(26, glow=True))):
        top = fc.sub(0, 0, 16, 16)
        ts.add(nm + '2', top, attr=SOLID)
        ts.add(nm, marble, upper=fc.sub(0, 16, 16, 16), attr=SOLID, upper_pri=False, base='marble')
    ts.add('arch_in2', mass.copy().blit(arch_face(27).sub(0, 0, 16, 16), 0, 0) or _top(mass, arch_face(27)), attr=SOLID)
    ts.add('arch_in', marble, upper=arch_face(27).sub(0, 16, 16, 16), attr=DOOR, upper_pri=False, base='marble')
    # the Academy gate (2 cells wide): bronze-studded doors under a pediment
    gt = Canvas(32, 32)
    for cx in range(2):
        gt.blit(face_col(0, 0, 30 + cx), cx * 16, 0)
    for y in range(4, 32):
        for x in range(3, 29):
            if y >= 12 and abs(x - 15.5) <= 12.5 or ((x - 15.5) / 12.5) ** 2 + ((y - 12) / 8) ** 2 < 1:
                gt.set(x, y, MARB[5] if x < 8 else MARB[3])
            if y >= 13 and abs(x - 15.5) <= 10.5 or ((x - 15.5) / 10.5) ** 2 + ((y - 13) / 6.5) ** 2 < 1:
                gt.set(x, y, WOOD[2] if x < 16 else WOOD[1])
    gt.vline(15, 7, 25, D_OUT); gt.vline(16, 7, 25, WOOD[3])
    for y in range(14, 31, 4):
        for x in range(7, 26, 4):
            if gt.get(x, y) in (WOOD[1], WOOD[2]):
                gt.set(x, y, WOOD[4])
    for x in (13, 18):
        gt.ellipse(x, 21, 1.5, 1.5, WOOD[4], fill=False)
    gt = one_pal(gt, 4)
    for cx in range(2):
        top = mass.copy()
        top.blit(gt.sub(cx * 16, 0, 16, 16), 0, 0)
        ts.add(f'gate2_{cx}', top, attr=SOLID)
        ts.add(f'gate_{cx}', pave, upper=gt.sub(cx * 16, 16, 16, 16), attr=DOOR, upper_pri=False, base='pave')

    # slate roofs, an eave, a chimney
    def roof_tex(seed):
        """Blue-grey slates in courses of 4 px: each slate lit along its lower
        edge (light from above glancing off the overlap), dark joints between
        slates, the odd lighter or chipped slate."""
        c = Canvas(16, 16)
        rr = random.Random(seed)
        for row in range(4):
            y0 = row * 4
            off = (row * 3 + seed) % 5
            x = -off
            while x < 16:
                w = rr.choice((4, 5, 5, 6))
                tone = rr.choice((1, 1, 2, 2, 2, 3)) if rr.random() < 0.9 else 3
                for yy in range(y0, y0 + 4):
                    for xx in range(x, x + w):
                        k = tone - (1 if yy == y0 else 0) + (1 if yy == y0 + 3 and tone < 3 else 0)
                        c.set(xx % 16, yy, SLATE[max(0, min(3, k))])
                c.vline(x % 16, y0 + 1, 3, SLATE[0])
                x += w
            c.hline(0, y0, 16, SLATE[0])
        return c
    ts.add('roof', roof_tex(3), attr=SOLID)
    ts.add('roof2', roof_tex(8), attr=SOLID)
    ridge = roof_tex(5)
    for x in range(16):
        ridge.set(x, 5, SLATE[0]); ridge.set(x, 6, MARB[3]); ridge.set(x, 7, MARB[5]); ridge.set(x, 8, MARB[4])
        ridge.set(x, 9, MARB[2]); ridge.set(x, 10, S_OUT); ridge.set(x, 11, SLATE[0])
    ts.add('ridge', ridge, attr=SOLID)
    ev = roof_tex(3)
    for x in range(16):
        ev.set(x, 11, MARB[5]); ev.set(x, 12, MARB[3]); ev.set(x, 13, MARB[1]); ev.set(x, 14, MASS[0])
        ev.set(x, 15, S_OUT)
        if x % 4 == 1:
            ev.set(x, 14, MARB[3])                   # dentils
    ts.add('eave', ev, attr=SOLID)
    ch = roof_tex(4)
    ch.rect(4, 2, 8, 12, MARB[3]); ch.rect(4, 2, 8, 2, MARB[5]); ch.vline(11, 2, 12, MARB[1])
    ch.rect(5, 0, 6, 2, S_OUT); ch.hline(4, 14, 8, SLATE[0])
    ts.add('chimney', ch, attr=SOLID)
    dm = roof_tex(6)                                 # a dormer: little gable, lit window
    for y in range(2, 15):
        hw = min(6, (y - 1) * 1.2)
        for x in range(int(8 - hw), int(8 + hw) + 1):
            dm.set(x, y, SLATE[2] if x < 8 else SLATE[1])
    dm.line(2, 8, 8, 1, SLATE[3]); dm.line(9, 1, 14, 7, SLATE[0])
    dm.rect(4, 8, 8, 7, MARB[5]); dm.rect(5, 9, 6, 6, S_OUT)
    ts.add('dormer', dm, attr=SOLID)
    dl = dm.copy()
    for y in range(9, 15):
        for x in range(5, 11):
            dl.set(x, y, MARB[5] if (x in (7, 8) or y == 11) else MARB[3] if y > 11 else MARB[4])
    dl.vline(7, 9, 6, S_OUT); dl.hline(5, 11, 6, S_OUT)
    ts.add('dormer_lit', dl, attr=SOLID)
    # more roof materials, so the roofscape is not one slate sheet (early-art r1 P1 5): terracotta
    # pantiles (wood palette: rounded tiles in 4-px columns, lit on their left flank) and green
    # copper with standing seams (green palette), each with its own eave
    def pantile(seed):
        c = Canvas(16, 16)
        rr = random.Random(seed)
        R = [D_OUT, WOOD[1], BRED[0], BRED[1], WOOD[4]]
        for row in range(4):
            y0 = row * 4
            for x in range(16):
                col = (x + (2 if row % 2 else 0)) % 4
                k = (3, 2, 1, 0)[col] if rr.random() > 0.06 else 1
                for yy in range(y0, y0 + 4):
                    kk = k + (1 if yy == y0 + 3 and k == 3 else 0) - (1 if yy == y0 else 0)
                    c.set(x, yy, R[max(0, min(4, kk))])
        return c

    def copper(seed):
        c = Canvas(16, 16)
        rr = random.Random(seed)
        R = [G_OUT, WAT[0], WAT[1], KERB[0]]
        for y in range(16):
            for x in range(16):
                sx = (x + seed) % 8
                k = 3 if sx == 0 else 0 if sx == 1 else 2 if sx < 4 else 1
                if rr.random() < 0.05:
                    k = 2
                c.set(x, y, R[k])
        return c
    for nm, tex in (('roofr', pantile(1)), ('roofr2', pantile(6)), ('roofc', copper(0)), ('roofc2', copper(3))):
        ts.add(nm, tex, attr=SOLID)
    for nm, tex in (('eaver', pantile(2)), ('eavec', copper(1))):
        for x in range(16):
            tex.set(x, 11, MARB[5]); tex.set(x, 12, MARB[3]); tex.set(x, 13, MARB[1]); tex.set(x, 14, MASS[0])
            tex.set(x, 15, S_OUT)
        ts.add(nm, one_pal(tex, 4 if nm == 'eaver' else 3), attr=SOLID)
    ash = Canvas(16, 16)
    ashlar(ash, 0, 0, 16, 16, 41)
    ts.add('ashlar', ash, attr=SOLID)

    # stairs
    def stair(down, ground_cols=SETT):
        c = Canvas(16, 16)
        for k in range(4):
            y = k * 4
            tone = (3 - k) if down else (k + 1)
            tone = max(0, min(4, tone))
            c.rect(0, y, 16, 4, ground_cols[tone])
            c.hline(0, y, 16, ground_cols[min(4, tone + 1)])
            c.hline(0, y + 3, 16, F_OUT)
        if down:
            for y in range(8, 16):
                for x in range(16):
                    if K.bayer(x, y) < (y - 8) / 8:
                        c.set(x, y, F_OUT)
        c.vline(0, 0, 16, F_OUT); c.vline(15, 0, 16, F_OUT)
        return c
    ts.add('stairs_dn', stair(True), attr=DOOR)
    ts.add('stairs_up', stair(False), attr=DOOR)
    ts.add('steps', stair(False))                    # walkable street steps

    add_props(ts, pave, marble, parq)
    # ---- pictures ----
    # street lamp (1x2): iron post, brass lantern lit (flame cycled)
    lp = Canvas(16, 32)
    lp.vline(7, 8, 22, IRON[1]); lp.vline(8, 8, 22, IRON[0]); lp.hline(5, 29, 6, IRON[1])
    lp.rect(5, 1, 6, 7, BRASS[2]); lp.rect(6, 2, 4, 5, FLAME[1]); lp.set(7, 3, FLAME[2]); lp.set(8, 4, FLAME[0])
    lp.hline(4, 0, 8, BRASS[3]); lp.hline(5, 8, 6, BRASS[1])
    lp.outline(B_OUT)
    K.drop_shadow(lp, None, B_OUT)
    ts.add_picture('lamppost', lp, attrs=['.', '#'], pri=['1', '0'], base='pave')
    # a round lime tree (2x2) in a marble ring
    tr = Canvas(32, 32)
    tr.rect(14, 18, 4, 9, WOOD[2]); tr.vline(14, 18, 9, WOOD[3])
    K.clump_mass(tr, 1, 0, 30, 22, GRASS, G_OUT, seed=21, density=1.3, r_min=3.5, r_max=6)
    tr.ellipse(16, 28, 7, 2.5, MARB[3]); tr.ellipse(16, 28, 5, 1.5, MUD[1])
    tr.outline(G_OUT)
    tr = one_pal(tr, 3)
    ts.add_picture('tree', tr, attrs=['..', '##'], pri=['11', '00'], base='pave')
    # the fountain (3x3): a dry basin with a last pool, the First Archivist's lantern spout
    fn = Canvas(48, 48)
    fn.ellipse(24, 30, 22, 14, MARB[2]); fn.ellipse(24, 29, 21, 13, MARB[4])
    fn.ellipse(24, 30, 18, 10, MARB[1])
    fn.ellipse(24, 31, 17, 9, MUD[1])
    fn.ellipse(24, 33, 9, 4, WAT[0]); fn.ellipse(22, 32, 5, 2, WAT[1])
    for (x, y) in ((19, 32), (26, 34), (23, 31)):
        fn.set(x, y, WAT[1] if (x + y) % 2 else KERB[2])
    fn.rect(21, 6, 6, 22, MARB[3]); fn.rect(21, 6, 2, 22, MARB[5]); fn.vline(26, 6, 22, MARB[1])
    fn.rect(18, 2, 12, 5, BRASS[2]); fn.rect(20, 3, 8, 3, FLAME[1]); fn.hline(17, 1, 14, BRASS[3])
    fn.ellipse(24, 28, 6, 2, MARB[2])
    fn.outline(S_OUT)
    K.drop_shadow(fn, None, S_OUT)
    fn = one_pal(fn, 2)
    ts.add_picture('fountain', fn, attrs=['.#.', '###', '###'], pri=['010', '000', '000'], base='pave')
    # the statue of the First Archivist (2x3): robed, a lantern raised, a book
    st = Canvas(32, 48)
    st.rect(4, 36, 24, 11, MARB[2]); st.rect(4, 36, 24, 3, MARB[5]); st.vline(27, 36, 11, MARB[0])
    st.rect(10, 40, 12, 4, BRASS[2])
    for y in range(12, 36):
        hw = 4 + (y - 12) * 0.3
        for x in range(int(16 - hw), int(16 + hw) + 1):
            st.set(x, y, MARB[5] if x < 14 else MARB[3] if x < 18 else MARB[1])
    K.lit_ellipse(st, 16, 9, 3.5, 4, MARB[1:])
    st.line(19, 18, 24, 8, MARB[4]); st.rect(23, 3, 4, 5, BRASS[3]); st.set(24, 5, FLAME[1]); st.set(25, 5, FLAME[2])
    st.rect(9, 22, 5, 4, MARB[2]); st.hline(9, 22, 5, MARB[5])
    st.outline(S_OUT)
    K.drop_shadow(st, None, S_OUT)
    st = one_pal(st, 2)
    ts.add_picture('statue', st, attrs=['..', '##', '##'], pri=['11', '00', '00'], base='pave')
    # a market stall (3x2): striped awning, a counter of books and charts
    ms = Canvas(48, 32)
    for y in range(0, 12):
        for x in range(1, 47):
            if y < 10 or (x // 4) % 2 == 0 and y < 12:
                ms.set(x, y, AWN[0] if (x // 6) % 2 == 0 else AWN[1])
    ms.hline(1, 0, 46, AWN[0])
    ms = force_pal(ms, 6)
    ms.rect(2, 18, 44, 10, WOOD[2]); ms.hline(2, 18, 44, WOOD[4]); ms.hline(2, 27, 44, WOOD[0])
    books_row(ms, 13, 5, 31, x0=4, x1=20)
    ms.rect(24, 14, 8, 4, PAPER[1]); ms.rect(34, 15, 9, 3, PAPER[0])
    ms.vline(3, 10, 18, WOOD[1]); ms.vline(44, 10, 18, WOOD[1])
    ms.outline(D_OUT)
    K.drop_shadow(ms, None, D_OUT)
    ms = one_pal(ms, 4)
    ts.add_picture('stall', ms, attrs=['###', 'ccc'], base='pave')
    # the Academy dome seen over the rooftops (4x3): gilded copper, a lantern cupola
    dm = Canvas(64, 48)
    for y in range(36, 48):                          # the drum: a ring of piers and lit windows
        for x in range(6, 58):
            t = (x - 31.5) / 26
            k = 4 if t < -0.5 else 3 if t < 0.2 else 2
            if (x - 6) % 7 in (3, 4) and 38 <= y <= 44:
                dm.set(x, y, FLAME[1] if y > 40 else FLAME[0])
            else:
                dm.set(x, y, BRASS[k] if y in (36, 47) else IRON[2] if k > 2 else IRON[1])
    for y in range(12, 37):                          # the dome, ribbed, lit from the left
        for x in range(64):
            dy = (y - 36) / 25
            dx = (x - 31.5) / 26
            if dx * dx + dy * dy < 1:
                t = (x - 31.5) / 26
                k = 4 if t < -0.55 else 3 if t < -0.1 else 2 if t < 0.45 else 1
                if abs(((x - 31.5) / max(0.2, (1 - dy * dy) ** 0.5)) % 9) < 1:
                    k = max(0, k - 1)
                dm.set(x, y, BRASS[k])
    dm.rect(28, 4, 8, 9, MARB[4]); dm.rect(30, 6, 4, 6, FLAME[1]); dm.vline(31, 6, 6, MARB[3])   # lantern
    dm.hline(27, 3, 10, BRASS[3]); dm.hline(28, 2, 8, BRASS[4]); dm.rect(31, 0, 2, 2, BRASS[4])
    dm.outline(B_OUT)
    dm = one_pal(dm, 5)
    ts.add_picture('dome', dm, attrs=['####', '####', '####'], base='roof', ground=None)
    add_archive_pictures(ts)

    if outdir:
        ts.build(outdir)
    return ts


def add_props(ts, pave, marble, parq, only=None):
    """Furniture and props (overlays). only: a set of names to add (default all)."""
    def prop(nm, draw, attr=SOLID, out=D_OUT, shadow=True, base='pave', ground=None, prefer=None, contact=None):
        if only is not None and nm not in only:
            return
        cv = Canvas(16, 16)
        draw(cv)
        cv.outline(out)
        if shadow:
            K.drop_shadow(cv, None, out)
        if contact:                                  # a dithered contact shadow on the floor under it (art r8)
            cx, cy, rx, ry = contact
            for y in range(16):
                for x in range(16):
                    d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
                    if cv.px[y][x] % 16 == 0 and d <= 1 and K.bayer(x, y) < (0.62 if d < 0.45 else 0.3):
                        cv.px[y][x] = out
        if prefer:
            one_pal(cv, prefer)
        ts.add(nm, ground or (marble if base == 'marble' else parq if base == 'parquet' else pave),
               upper=cv, attr=attr, upper_pri=False, base=base)

    def bench(cv):
        cv.rect(1, 6, 14, 3, WOOD[3]); cv.hline(1, 6, 14, WOOD[4]); cv.rect(1, 10, 14, 2, WOOD[2])
        for x in (2, 13):
            cv.rect(x, 9, 1, 5, IRON[1])
    prop('bench', bench, prefer=4)

    def planter(cv):
        cv.rect(2, 9, 12, 6, MARB[3]); cv.hline(2, 9, 12, MARB[5]); cv.hline(2, 14, 12, MARB[1])
        K.clump_mass(cv, 2, 1, 12, 9, GRASS, G_OUT, seed=4)
        cv.set(5, 4, BLOOM); cv.set(10, 3, BLOOM); cv.set(8, 6, BLOOM)
    prop('planter', planter, out=S_OUT, prefer=3)

    def hedge(cv):
        K.clump_mass(cv, 0, 2, 16, 13, [HEDGE, GRASS[0], GRASS[1], GRASS[2]], G_OUT, seed=9, density=1.4)
    prop('hedge', hedge, out=G_OUT)

    def crate(cv):
        cv.rect(2, 4, 12, 11, WOOD[2]); cv.rect(2, 4, 12, 3, WOOD[4]); cv.vline(13, 4, 11, WOOD[1])
        cv.line(3, 7, 12, 14, WOOD[1])
    prop('crate', crate)

    def barrel(cv):
        K.lit_ellipse(cv, 8, 9, 5, 6, WOOD[1:], light=(-0.7, -0.5))
        cv.hline(3, 6, 10, IRON[1]); cv.hline(3, 12, 10, IRON[1])
    prop('barrel', barrel, prefer=4)

    def bookpile(cv):
        for k, (y, w, pair) in enumerate(((12, 10, BRED), (10, 9, BBLUE), (8, 10, BGREEN), (6, 8, BRED), (4, 7, BBLUE))):
            x0 = 3 + (k % 2)
            cv.rect(x0, y, w, 2, pair[0]); cv.hline(x0, y, w, pair[1]); cv.set(x0 + w - 1, y + 1, PAPER[1])
    prop('bookpile', bookpile, base='marble')
    prop('bookpile_p', bookpile, base='parquet')

    def papers(cv):                                  # scattered pages (walkable)
        for (x, y) in ((3, 4), (9, 7), (5, 11), (11, 12)):
            cv.rect(x, y, 3, 2, PAPER[1]); cv.set(x, y + 1, PAPER[0])
    prop('papers', papers, attr=0, shadow=False, base='marble')

    def ink(cv):                                     # an ink spill (walkable)
        cv.ellipse(8, 9, 5, 3, INK[0]); cv.ellipse(6, 8, 1.5, 1, INK[1]); cv.set(12, 6, INK[0])
    prop('ink', ink, attr=0, out=B_OUT, shadow=False, base='marble')

    def desk(cv):
        cv.rect(0, 3, 16, 8, WOOD[3]); cv.hline(0, 3, 16, WOOD[4]); cv.rect(0, 11, 16, 3, WOOD[1])
        cv.rect(2, 4, 5, 3, PAPER[1]); cv.set(3, 5, D_OUT)
        cv.rect(10, 4, 3, 4, BRED[0]); cv.hline(10, 4, 3, BRED[1])
    prop('desk', desk, attr=SOLID | COUNTER, base='marble', prefer=4)

    def table_books(cv):
        cv.rect(0, 5, 16, 7, WOOD[3]); cv.hline(0, 5, 16, WOOD[4]); cv.vline(1, 12, 3, WOOD[1]); cv.vline(14, 12, 3, WOOD[1])
        cv.rect(3, 6, 4, 3, PAPER[1]); cv.rect(8, 6, 5, 2, BBLUE[0]); cv.rect(8, 8, 4, 2, BGREEN[0])
    prop('rtable', table_books, base='marble', prefer=4)
    prop('rtable_p', table_books, base='parquet', prefer=4)

    def table_empty(cv):                             # a bare reading table (art r9: not one stamp)
        cv.rect(0, 5, 16, 7, WOOD[3]); cv.hline(0, 5, 16, WOOD[4]); cv.vline(1, 12, 3, WOOD[1]); cv.vline(14, 12, 3, WOOD[1])
        cv.hline(2, 8, 11, WOOD[2])
    prop('rtable_e', table_empty, base='marble', prefer=4)

    def table_open(cv):                              # an open ledger and an inkpot
        cv.rect(0, 5, 16, 7, WOOD[3]); cv.hline(0, 5, 16, WOOD[4]); cv.vline(1, 12, 3, WOOD[1]); cv.vline(14, 12, 3, WOOD[1])
        cv.rect(4, 6, 7, 4, PAPER[1]); cv.vline(7, 6, 4, PAPER[0]); cv.set(12, 7, INK[0]); cv.set(12, 6, D_OUT)
        cv.hline(5, 7, 2, PAPER[0]); cv.hline(8, 8, 2, PAPER[0])
    prop('rtable_o', table_open, base='marble', prefer=4)

    def table_toppled(cv):                           # a stack of books slid over the edge
        cv.rect(0, 5, 16, 7, WOOD[3]); cv.hline(0, 5, 16, WOOD[4]); cv.vline(1, 12, 3, WOOD[1]); cv.vline(14, 12, 3, WOOD[1])
        for k, (x, y, pair) in enumerate(((2, 6, BRED), (6, 5, BBLUE), (10, 7, BGREEN), (12, 10, BRED))):
            cv.rect(x, y, 4, 2, pair[0]); cv.hline(x, y, 4, pair[1])
        cv.rect(11, 13, 4, 2, BBLUE[0]); cv.set(14, 13, PAPER[1])                # one on the floor
    prop('rtable_t', table_toppled, base='marble', prefer=4)

    def chair_down(cv):                              # a chair knocked onto its back
        cv.rect(2, 8, 11, 4, WOOD[2]); cv.hline(2, 8, 11, WOOD[4]); cv.rect(10, 5, 4, 7, WOOD[3])
        cv.hline(3, 12, 2, WOOD[1]); cv.hline(9, 12, 2, WOOD[1]); cv.rect(11, 6, 2, 4, BRED[0])
    prop('chair_t', chair_down, base='marble', prefer=4)

    def chair(cv):
        cv.rect(4, 3, 8, 5, WOOD[2]); cv.hline(4, 3, 8, WOOD[4]); cv.rect(4, 8, 8, 3, WOOD[3])
        cv.vline(4, 11, 3, WOOD[1]); cv.vline(11, 11, 3, WOOD[1]); cv.rect(5, 9, 6, 1, BRED[0])
    prop('chair', chair, base='marble', prefer=4)

    def cart(cv):                                    # a book trolley
        cv.rect(2, 5, 12, 6, WOOD[2]); cv.hline(2, 5, 12, WOOD[4])
        books_row(cv, 1, 4, 7, x0=3, x1=13)
        cv.ellipse(4, 13, 1.5, 1.5, IRON[1]); cv.ellipse(12, 13, 1.5, 1.5, IRON[1])
    prop('cart', cart, base='marble', prefer=4)

    def globe(cv):
        cv.rect(7, 11, 2, 3, WOOD[2]); cv.hline(4, 14, 8, WOOD[1])
        K.lit_ellipse(cv, 8, 7, 4.5, 4.5, [BBLUE[0], BBLUE[1], BBLUE[1], PAPER[0]])
        cv.set(7, 5, BGREEN[1]); cv.set(9, 7, BGREEN[0]); cv.set(6, 8, BGREEN[1]); cv.set(8, 9, BGREEN[0])
        cv.ellipse(8, 7, 5.5, 5.5, GILT, fill=False)
    prop('globe', globe, base='marble', prefer=4)

    def lamp_table(cv):                              # a brass reading lamp, lit
        cv.rect(7, 7, 2, 6, BRASS[2]); cv.hline(4, 13, 8, BRASS[1])
        cv.ellipse(8, 5, 4, 2.5, BRASS[3]); cv.hline(5, 6, 6, BRASS[2])
        cv.set(7, 7, FLAME[1]); cv.set(8, 7, FLAME[2])
    prop('rlamp', lamp_table, out=B_OUT, base='marble')

    def lamp_out(cv):
        cv.rect(7, 7, 2, 6, BRASS[2]); cv.hline(4, 13, 8, BRASS[1])
        cv.ellipse(8, 5, 4, 2.5, IRON[1]); cv.hline(5, 6, 6, IRON[0])
    prop('rlamp_out', lamp_out, out=B_OUT, base='marble')

    def gearpile(cv):
        K.lit_ellipse(cv, 6, 10, 4, 3, BRASS[1:5]); cv.ellipse(6, 10, 1, 1, IRON[0])
        K.lit_ellipse(cv, 11, 7, 3, 2.5, BRASS[1:5]); cv.ellipse(11, 7, 1, 1, IRON[0])
        cv.line(2, 13, 13, 12, IRON[1])
    prop('gearpile', gearpile, out=B_OUT, base='marble')

    def candles(cv):
        cv.vline(8, 6, 8, BRASS[2]); cv.hline(4, 7, 9, BRASS[2]); cv.hline(5, 14, 6, BRASS[1])
        for x in (4, 8, 12):
            cv.rect(x, 3, 1, 4, BRASS[4]); cv.set(x, 2, FLAME[0]); cv.set(x, 1, FLAME[2])
    prop('candles', candles, out=B_OUT, base='marble')

    def sign_post(cv):                               # a street signpost
        cv.vline(7, 3, 12, WOOD[2]); cv.vline(8, 3, 12, WOOD[1])
        cv.rect(2, 4, 12, 3, WOOD[4]); cv.rect(3, 8, 10, 3, WOOD[3])
        cv.hline(4, 5, 7, D_OUT); cv.hline(5, 9, 6, D_OUT)
    prop('signpost', sign_post)

    def notice(cv):                                  # the wanted posters board
        cv.rect(1, 2, 14, 10, WOOD[2]); cv.hline(1, 2, 14, WOOD[4])
        cv.rect(2, 3, 5, 7, PAPER[1]); cv.rect(8, 4, 5, 6, PAPER[0])
        cv.rect(3, 4, 3, 2, D_OUT); cv.hline(3, 7, 3, BRED[0]); cv.hline(9, 6, 3, D_OUT)
        cv.vline(3, 12, 3, WOOD[1]); cv.vline(12, 12, 3, WOOD[1])
    prop('notice', notice)

    def grille(cv):                                  # an iron grille across a stair (solid)
        for x in range(1, 16, 3):
            cv.vline(x, 0, 16, IRON[1]); cv.vline(x + 1, 0, 16, IRON[0])
        for y in (2, 13):
            cv.hline(0, y, 16, IRON[2]); cv.hline(0, y + 1, 16, IRON[0])
        cv.rect(6, 6, 4, 4, BRASS[3]); cv.set(7, 7, B_OUT); cv.set(7, 8, B_OUT)
    prop('grille', grille, out=B_OUT, shadow=False, base='marble')

    def drybuoy(cv):                                 # a canal mooring post with a dry rope
        cv.rect(6, 3, 4, 11, WOOD[2]); cv.hline(6, 3, 4, WOOD[4]); cv.hline(5, 7, 6, D_OUT)
        cv.line(10, 8, 14, 12, PAPER[1])
    prop('bollard', drybuoy)



def add_archive_pictures(ts, only=('orrery', 'ledger')):
    """The orrery and the Index ledger (2x2 pictures on marble)."""
    # the orrery (2x2): brass rings and planets on a stand
    orr = Canvas(32, 32)
    orr.rect(14, 20, 4, 9, BRASS[2]); orr.ellipse(16, 29, 7, 2, BRASS[1])
    for (rx, ry) in ((13, 6), (9, 4), (5, 2.5)):
        orr.ellipse(16, 13, rx, ry, BRASS[3], fill=False)
    K.lit_ellipse(orr, 16, 13, 3, 3, [BRASS[2], BRASS[3], BRASS[4], BRASS[4]])
    for (x, y, c_) in ((4, 12, INK[1]), (24, 10, COLD), (12, 17, FLAME[0]), (27, 15, BRASS[4])):
        orr.ellipse(x, y, 1.5, 1.5, c_)
    orr.outline(B_OUT)
    K.drop_shadow(orr, None, B_OUT)
    if 'orrery' in only:
        ts.add_picture('orrery', orr, attrs=['##', '##'], base='marble')
    # the great lectern of the Index (2x2): an open ledger chained to a brass stand
    gl = Canvas(32, 32)
    gl.rect(13, 14, 6, 15, BRASS[2]); gl.vline(13, 14, 15, BRASS[3]); gl.ellipse(16, 29, 8, 2, BRASS[1])
    for y in range(4, 14):
        hw = 13 - (13 - y) * 0.3
        gl.hline(int(16 - hw), y, int(hw * 2), WOOD[2] if y > 11 else PAPER[1] if (y % 3) else PAPER[0])
    gl.vline(16, 4, 9, D_OUT)
    gl.line(4, 12, 10, 20, IRON[1]); gl.line(28, 12, 22, 20, IRON[1])
    gl.outline(D_OUT)
    K.drop_shadow(gl, None, D_OUT)
    gl = one_pal(gl, 4)
    if 'ledger' in only:
        ts.add_picture('ledger', gl, attrs=['##', '##'], base='marble')



def _top(mass, fc):
    t = mass.copy()
    t.blit(fc.sub(0, 0, 16, 16), 0, 0)
    return t


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    t = build_veil()
    t.preview(os.path.join(root, 'build', 'ts_veil.png'), scale=3)
    print('tiles', len(t.chr) // 32)
