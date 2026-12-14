#!/usr/bin/env python3
"""Character portraits: 48x48 painted busts for the dialogue box and menus.

Each portrait function returns (rows of palette indices 1-15, 16-colour palette).
Portraits face right, toward the dialogue text. Light comes from the upper left,
as in every battle picture. See facekit.py for the renderer.

Output (build): build/gfx/faces.chr (36 tiles per face, in the order the
16x16-sprite grid wants: 3 rows of 3 sprites), build/gfx/faces.pal and
build/gfx/faces.inc (FACE_* ids, FaceTable). Previews: build/faces_preview.png.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import facekit as F  # noqa: E402
import planeface as PF  # noqa: E402
from facekit import Scene, Material  # noqa: E402
from pixel import hexcol  # noqa: E402


def pal(cols):
    p = [(0, 0, 0)] + [hexcol(c) for c in cols]
    return p + [(0, 0, 0)] * (16 - len(p))


# ---------------------------------------------------------------------------
# Osk Varr: Varrin wolf-folk diver. Grey fur gone silver at the muzzle, one
# notched ear, amber eyes, a yellow-brown oilskin with a brass-buckled harness.
# ---------------------------------------------------------------------------
def _line(img, p0, p1, col, keep=None):
    """Bresenham line between screen points; keep(x, y) -> False skips a pixel."""
    x0, y0 = int(round(p0[0] - 0.5)), int(round(p0[1] - 0.5))
    x1, y1 = int(round(p1[0] - 0.5)), int(round(p1[1] - 0.5))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        if 0 <= x0 < F.W and 0 <= y0 < F.H and (keep is None or keep(x0, y0)):
            img[y0][x0] = col
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fillpoly(img, mask, poly, col, tag=1):
    for y in range(F.H):
        for x in range(F.W):
            if F._inside(x + 0.5, y + 0.5, poly):
                img[y][x] = col
                if mask is not None: mask[y][x] = tag

def osk(expr='neutral', elder=False):
    """Osk Varr, Varrin wolf-folk diver, three-quarter view to the right.
    Painted as flat, hand-placed planes (classic 16-bit portrait method) rather
    than lit volumes: a lit crown, the far side of the skull in shadow, a short
    foreshortened muzzle (silver bridge on top, pale near side, shadow under),
    both eyes with the far one smaller, the far ear narrower. Grey fur with
    blue-violet shadows, amber eyes, a notch in the near ear, a yellow-brown
    oilskin with a brass-ringed harness strap."""
    P = pal(['#181018', '#203058',
                '#2a2a3c', '#4a4a5c', '#727484', '#9ea2ac', '#cacacc', '#ece6d6',
                '#3c2820', '#785030', '#a87848', '#d8b060', '#e0a020', '#a86868', '#f8f0e0'])
    INK, BG = 1, 2
    OIL = [9, 10, 11, 12]
    AMB, PINK, HI = 13, 14, 15
    # ---- body: a lean neck with throat fur, square shoulders in the oilskin,
    # its collar turned up either side of the neck, the harness strap
    c = PF.Canvas()
    # a lean furred neck (two thirds of the head's width), a pale pointed throat ruff
    c.fill([(19, 26), (27, 27), (27.5, 37), (19, 37)], 5, 'neck')
    c.fill([(24.5, 30), (27, 27.4), (27.5, 37), (25.5, 37)], 4, 'neck')
    c.fill([(18.5, 28), (25, 28.5), (23, 32), (21.8, 35), (20.6, 32)], 6, 'neck')
    c.put([(19, 29), (22, 30), (24, 29)], 7, only={'neck'})
    # the oilskin: square shoulders sloping out of frame, open at the chest in a V
    c.bevel([(-3, 49), (-3, 42.5), (5, 36.6), (15.5, 33.2), (29.5, 33.2), (40, 36), (50, 38.5), (51, 49)],
            OIL[:3], 'oil', lit=1.4, shade=2.2, hi=OIL[3])
    c.fill([(17.5, 33.4), (27.5, 33.4), (23.6, 49), (22, 49)], 3, 'shirt')
    c.fill([(19.5, 33.4), (25.5, 33.4), (23.2, 41), (22.2, 41)], 4, 'shirt')
    c.line((16.5, 34), (21.6, 48), OIL[3])                           # lapel edges, lit and shaded
    c.line((28.5, 34), (24, 48), OIL[0])
    c.line((8, 38), (11, 48), OIL[0], only={'oil'})                  # a fold on the near shoulder
    c.bevel([(18.5, 27), (27, 28), (27.5, 32), (28.5, 36.5), (26.5, 34.5), (25.2, 38.5), (23.5, 35), (21.8, 39),
             (20.4, 35), (18.8, 37.5), (18.5, 33)], (4, 5, 6), 'ruff', lit=1.2, shade=1.8)
    for a0, b0 in (((20.5, 31), (20.5, 36)), ((23.5, 30), (24, 34)), ((26, 29), (26.5, 33))):
        c.line(a0, b0, 4, only={'ruff'})
    c.put([(19, 28), (21, 29), (25, 28), (19, 32), (22, 32)], 6, only={'ruff'})
    if elder:                                                        # a kelp shawl knotted at the throat, tassels
        c.bevel([(-3, 46), (4, 38), (15, 35), (30, 35), (41, 37.5), (51, 45), (40, 44), (30, 46), (23, 49),
                 (15, 46), (5, 47)], OIL[:3], 'shawl', lit=1.2, shade=2.0, hi=OIL[3])
        for x in range(2, 46, 4):
            c.put([(x, 47), (x + 1, 48)], OIL[0])
    c.line((40, 38), (33, 48), INK, only={'oil'})                    # the harness strap
    c.line((41, 38), (34, 48), OIL[0], only={'oil'})
    c.line((39, 38), (32, 48), OIL[0], only={'oil'})
    c.outline(INK)
    img = c.img
    head = [[0] * F.W for _ in range(F.H)]

    # ---- far ear, a little smaller, on the right of the crown
    fillpoly(img, head, [(27.5, 8.5), (34.5, -0.5), (37, 12)], 5)
    fillpoly(img, head, [(30.2, 8.4), (34.2, 2), (35.6, 10.5)], PINK)
    fillpoly(img, head, [(27.5, 8.5), (33.5, 1), (29.5, 8)], 6)
    # ---- head: broad skull, short foreshortened muzzle pointing down-right at us
    sil = [(13.58, 12), (14.67, 7.5), (17.56, 5), (23, 4.2), (29, 5), (35, 8), (39, 12), (41, 16), (44.5, 19.5),
           (43.5, 21.5), (44, 24), (43, 27), (40.5, 28.6), (37, 29.4), (30.5, 29.6), (26.5, 29.2), (24, 29.4),
           (22, 30.6), (20.5, 29), (18.57, 29.6), (17.84, 27.4), (16.26, 27.6), (15.82, 25.4), (14.67, 25.2), (14.96, 22.6),
           (13.8, 20.6), (14.23, 17.6)]
    fillpoly(img, head, sil, 5)
    # lit forehead and crown
    fillpoly(img, head, [(12.14, 12), (13.94, 8), (17.56, 5.5), (23, 4.8), (29, 5.6), (27, 9), (22, 12), (15.39, 14), (12.5, 15)], 6)
    fillpoly(img, head, [(14.67, 8), (17.56, 6), (23, 5.3), (20, 8), (16.11, 9.5)], 7)
    _line(img, (29, 7.4), (35.5, 10.6), 3)
    # far side of the head in shadow (beyond the far eye)
    fillpoly(img, head, [(34, 8), (39, 12), (41, 16), (43, 19), (41.5, 20), (39, 19), (37, 14)], 4)
    # near cheek: pale mask under the eye
    fillpoly(img, head, [(14.67, 18.5), (16.83, 19), (20.5, 20), (21, 22.4), (17.56, 22.8), (14.96, 21.2)], 7)
    # the cheekbone: a shadow plane under it, so the face reads lean
    fillpoly(img, head, [(14.67, 22.6), (17.56, 24.2), (22, 25.6), (25.6, 26.6), (24.6, 29), (19, 28.4), (15.68, 25.4)], 4)
    # tufts along the cheek and under the jaw
    F.put(img, [(14.67, 25), (16.11, 27), (18.28, 28), (21, 29), (13.94, 20), (13.94, 21)], 3)
    # muzzle: bridge (lit), near side (silver), the far side a sliver in shadow
    fillpoly(img, head, [(24, 14.5), (28, 14.2), (33, 16.2), (39, 20), (37, 21.5), (30, 19), (24, 17.5)], 8)
    fillpoly(img, head, [(23, 17.4), (24, 17.5), (30, 19), (37, 21.5), (38, 25.5), (37, 27.6), (29, 28), (25.4, 26.2), (23.4, 22)], 7)
    fillpoly(img, head, [(25.4, 24.6), (38, 24.8), (37, 27.6), (29, 28), (25.4, 26.2)], 5)
    fillpoly(img, head, [(39, 20), (42, 22), (42, 26.5), (40, 27.8), (38.5, 25.5)], 5)
    # chin and lower jaw in shadow
    fillpoly(img, head, [(28, 28), (35, 28), (41, 28), (37, 29.6), (30.5, 29.8), (28, 29.4)], 4)
    F.put(img, [(32, 29), (33, 29), (34, 29)], 3)
    F.put(img, [(27, 26), (28, 26), (29, 27), (30, 27), (32, 27), (33, 27), (34, 27), (35, 27), (37, 26), (38, 26)], 5)
    _line(img, (15.39, 23), (21, 26), 3)
    _line(img, (21, 26), (28, 28), 3)
    # brow ridges
    F.put(img, [(16.83, 14), (17.56, 14), (18.28, 13), (19, 13), (20, 13), (21, 13), (22, 13), (23, 14)], 3)
    F.put(img, [(30, 12), (31, 12), (32, 12), (33, 13)], 3)
    # ---- near ear in front, notched
    fillpoly(img, head, [(12.5, 15.5), (9, -1), (19.5, 7.5)], 6)
    fillpoly(img, head, [(12.93, 13), (12.5, 1), (14.23, 4), (14.09, 12)], 7)
    fillpoly(img, head, [(14.23, 11), (13.8, 3.5), (16.98, 8.5)], PINK)
    F.put(img, [(14.67, 10), (15.39, 10), (14.67, 9), (15.39, 11), (16.11, 10)], 6)
    # ---- ink outline round the head (lit top-left edges in dark fur, the rest ink)
    out = []
    for y in range(F.H):
        for x in range(F.W):
            if head[y][x]:
                continue
            nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            hs = [(a, b) for a, b in nb if 0 <= a < F.W and 0 <= b < F.H and head[b][a]]
            if hs:
                out.append((x, y))
    for x, y in out:
        img[y][x] = INK
    # a shadow line under the jaw where the head sits on the neck
    for y in range(F.H - 1):
        for x in range(F.W):
            if head[y][x] and not head[y + 1][x] and img[y + 1][x] not in (0, INK):
                img[y][x] = INK if x >= 22 else 3
    # ---- eyes: near one bigger, far one smaller and narrower
    F.grid(img, 17, 14, ['.11111.', '1AA1Ah1', '.1AAA1.', '..111..'], {'1': INK, 'A': AMB, 'h': HI})
    F.grid(img, 30, 13, ['1111', '1Ah1', '.11.'], {'1': INK, 'A': AMB, 'h': HI})
    # stop between the eyes
    F.put(img, [(25, 13), (26, 13), (27, 14), (28, 14)], 4)
    # nose leather seen from the front: broad, two nostrils
    F.grid(img, 36, 21, ['.11111.', '1hb1111', '1b11111', '.11111.', '..111..', '...1...'], {'1': INK, 'b': 4, 'h': 6})
    # mouth: from under the nose, curving back on the near side, a short turn on the far side
    F.put(img, [(39, 27), (38, 27), (37, 28), (36, 28), (35, 28), (34, 28), (33, 28), (32, 28), (31, 28), (30, 27), (29, 27), (40, 27), (41, 26)], INK)
    # whisker pores
    F.put(img, [(28, 22), (31, 23), (29, 24), (33, 25)], 6)
    if elder:
        # white brows over heavy lids, a chin tuft, a bone toggle on the shawl
        F.put(img, [(17, 13), (18, 13), (19, 12), (20, 12), (21, 12), (22, 12), (23, 13), (30, 11), (31, 11), (32, 11)], 8)
        F.put(img, [(18, 15), (19, 15), (20, 15), (21, 15), (22, 15)], 4)
        F.put(img, [(30, 30), (31, 31), (32, 30), (33, 31)], 6)
        F.grid(img, 23, 40, ['11', 'h1'], {'1': INK, 'h': HI})
    else:
        F.grid(img, 34, 39, ['.11.', '1AA1', '1hA1', '.11.'], {'1': INK, 'A': AMB, 'h': HI})
    F.background(img, BG, INK)
    return img, P


# ---------------------------------------------------------------------------
# People, painted with planeface (flat planes, light from the upper left, a
# three-quarter view to the right). Palette layout (indices):
#  1 ink, 2 background (window navy), 3 a deep extra (hair or cloth shadow),
#  4-7 skin shadow->highlight, 8-10 hair dark->light, 11-13 clothes dark->light,
#  14 accent (brass, braid, trim), 15 white.
# ---------------------------------------------------------------------------
BG_NAVY = '#203058'


def human_pal(skin, hair, cloth, accent, white='#f4f0e6', deep='#141020'):
    return pal(['#181018', BG_NAVY, deep] + list(skin) + list(hair) + list(cloth) + [accent, white])


SK, HR, CL = (4, 5, 6, 7), (8, 9, 10), (11, 12, 13)
DEEP, ACC, WHITE, INK = 3, 14, 15, 1


def _strands(c, lines, col, tag='hair'):
    for a, b in lines:
        c.line(a, b, col, only={tag})


def _veil(c, ramp, tag='veil', low=40):
    """A hood or veil framing the face: the back falls behind the shoulders."""
    c.bevel([(11, 18), (12.5, 9), (17, 3.5), (24, 1.5), (31, 3), (36, 8), (38, 16), (37.5, 27), (35, 34),
             (30, low - 2), (20, low), (12, low - 1), (9.5, 30)], ramp, tag, lit=2.0, shade=2.5)


def _veil_rim(c, col, shade):
    """The band across the forehead and down the near cheek."""
    c.fill([(15, 16), (16, 10), (21, 6.5), (28, 6.2), (33, 8.5), (35.2, 13), (33, 11.6), (27, 9.8), (21, 10.6),
            (17.6, 14), (17.2, 27), (15.6, 30), (14.6, 24)], col, 'rim')
    c.line((17, 14), (17, 26), shade, only={'rim'})
    c.line((21, 10), (32, 11), shade, only={'rim'})


def _beard(c, ramp, spade=False, tag='beard'):
    pts = [(16.4, 23.5), (18.6, 27.4), (21.8, 30.6), (24.5, 34.8 if not spade else 37.5), (27.8, 35 if not spade else 38),
           (31.4, 31), (33.6, 25.5), (32.4, 26.6), (30.4, 27.8), (27, 27.8), (24.6, 28.6), (21.4, 27.6), (19, 24.6)]
    c.bevel(pts, ramp, tag, lit=1.2, shade=1.8)
    # moustache over the mouth
    c.bevel([(24.4, 27.2), (27, 26.4), (30.6, 26.4), (32.6, 27.6), (31, 28.6), (27.5, 28.2), (25, 29)], ramp, tag,
            lit=0.8, shade=1.0)


def _done(c):
    c.outline(INK)
    return c.finish(2, INK)


# ---- Mira Tolle, 17: the keeper's daughter. Auburn hair, long, loose strands at
# the cheek; sea-blue coat, brass toggles.
def mira(expr='neutral'):
    P = human_pal(['#7a4030', '#b8704c', '#e2a07a', '#f6cca8'],
                  ['#5a1e18', '#9a3a26', '#cc6040'],
                  ['#1e3a6e', '#2e5ca0', '#5a8cc8'], '#e0b040', deep='#3a1410')
    c = PF.Canvas()
    c.bevel([(12, 12), (17, 4), (26, 2.5), (33, 6.5), (35, 14), (31, 22), (27, 34), (20, 41), (12, 40), (9, 30),
             (9.5, 20)], (DEEP, 8, 9), 'hairb', lit=1.5, shade=2.5)
    c.line((12, 22), (14, 37), DEEP, only={'hairb'})
    PF.shoulders(c, CL, collar='high')
    PF.human_face(c, SK, eye=12, white=WHITE, brow=8, lash=True, expr=expr)
    c.bevel([(14, 16), (13.5, 9), (18, 3.5), (25, 2), (31.5, 4), (35, 10), (35.5, 16), (32, 13), (27, 12),
             (25, 15.5), (22, 12.5), (18, 14.5), (16.5, 19)], HR, 'hair', lit=1.5, shade=1.5)
    c.bevel([(14, 15), (17.5, 15), (18, 24), (16.5, 31), (14, 29), (13.5, 21)], HR, 'hair', lit=1.2, shade=1.5)
    c.bevel([(31, 6), (35.5, 10.5), (36.4, 17), (35.6, 23), (34, 18), (32.6, 13), (29.5, 11)], HR, 'hair',
            lit=1.0, shade=1.2)                                            # a lock down the far temple
    c.line((19, 7), (27, 5.5), 10, only={'hair'})
    _strands(c, [((21, 7), (19, 13)), ((26, 6), (24, 13)), ((30, 7), (32, 13)), ((28, 7), (27, 11)),
                 ((16, 17), (16, 28)), ((34, 12), (35, 19))], 8)
    c.put([(27, 37), (26, 40)], ACC)
    c.seam('hairb', 'cloth', INK)
    return _done(c), P


# ---- Pell Quine, 15: runaway Academy student. Spiky blond, academy green robe
# with a white collar band; big eyes, a bit of mischief, freckles.
def pell(expr='neutral'):
    P = human_pal(['#8a5038', '#c8865e', '#ecb48a', '#fcdcbc'],
                  ['#9c7428', '#d4b04c', '#f4dc84'],
                  ['#1e4a30', '#357050', '#5e9c6c'], '#c8c8dc', deep='#5c4418')
    c = PF.Canvas()
    PF.shoulders(c, CL, collar='stand', collar_ramp=(13, WHITE, WHITE), top=36)
    PF.human_face(c, SK, eye=12, white=WHITE, brow=8, expr=expr if expr != 'neutral' else 'smile', jaw=0.95)
    c.bevel([(14, 19), (9, 16.5), (13, 13), (8.5, 8), (14.5, 7.5), (13, 1.5), (19.5, 4.5), (22.5, -0.5), (25.5, 4.5),
             (31, 0.5), (31.5, 6), (37.5, 4.5), (35, 9.5), (39.5, 12.5), (35, 13.5), (34, 17), (31, 13.5),
             (28.5, 17), (26, 13), (23, 16.5), (20, 13), (17.5, 18)], HR, 'hair', lit=1.5, shade=1.6)
    _strands(c, [((16, 8), (19, 13)), ((22, 4), (23, 12)), ((29, 4), (28, 12)), ((34, 8), (32, 12))], 8)
    c.put([(21, 24), (23, 24), (28, 24)], 6)                    # freckles, a soft dusting
    c.put([(22, 38), (21, 41), (20, 44)], ACC)                  # silver clasp chain
    return _done(c), P


# ---- Tamsin Hale, 28: Admiralty lieutenant who defects. Black hair in a tight
# bun, admiralty blue, white facings, gold epaulette.
def tamsin(expr='neutral'):
    P = human_pal(['#7a4a34', '#b67c58', '#dca680', '#f2caa4'],
                  ['#1e1c28', '#3a3848', '#625e72'],
                  ['#1c2c64', '#3a56a8', '#6a88d0'], '#d8b048', deep='#0c0a12')
    c = PF.Canvas()
    c.bevel([(6, 12), (9, 7), (14, 6.5), (16, 11), (13, 15.5), (8, 16)], HR, 'hair', lit=1.2, shade=1.5)   # the bun
    PF.shoulders(c, CL, collar='stand', collar_ramp=(13, WHITE, WHITE))
    c.bevel([(-2, 40), (3, 35.5), (12, 34.5), (14, 38), (4, 41)], (ACC, ACC, WHITE), 'epaulette', lit=1, shade=1)
    c.put([(2, 41), (5, 41), (8, 41), (11, 40)], ACC)
    c.bevel([(35, 35), (43, 36), (49, 40), (40, 40.5)], (ACC, ACC, WHITE), 'epaulette', lit=1, shade=1)
    c.put([(39, 41), (42, 41), (45, 41)], ACC)
    PF.human_face(c, SK, eye=9, white=WHITE, brow=8, lash=True, expr=expr if expr != 'neutral' else 'stern')
    c.bevel([(14.6, 18), (13.8, 10), (18, 5), (25, 3.4), (31, 5), (34.4, 10), (34.6, 14), (30, 10.8), (24, 10.2),
             (19, 12), (16.4, 18.5)], HR, 'hair', lit=1.4, shade=1.4)
    _strands(c, [((18, 8), (28, 5.6)), ((17, 11), (24, 7.5))], 10)
    c.put([(27, 37), (27, 40), (27, 43)], ACC)
    return _done(c), P


# ---- Hob Tolle: Mira's father, the keeper. Bald crown, a grizzled ginger beard,
# keeper's navy coat with brass buttons.
def hob(expr='neutral'):
    P = human_pal(['#784032', '#b0704e', '#d89a76', '#f0c09c'],
                  ['#4e200e', '#8c4220', '#c06c34'],
                  ['#141e38', '#28406c', '#4a68a0'], '#e8c050', deep='#2a2420')
    c = PF.Canvas()
    PF.shoulders(c, CL, collar='high')
    PF.human_face(c, SK, eye=12, white=WHITE, brow=9, age=1, jaw=1.05, expr=expr, chin=1.0)
    # the bald crown, lit on top
    c.bevel([(15.4, 15), (15.6, 9), (19.5, 5.4), (25, 4.4), (30.5, 5.6), (33.4, 9.4), (33.8, 13.5), (31, 9.6),
             (25, 7.8), (19, 9.4)], (5, 6, 7), 'face', lit=1.6, shade=1.4)
    # close-cropped grizzled ginger above the ear
    c.bevel([(14.6, 13), (17.4, 12.4), (17.4, 16.8), (15, 17.2)], HR, 'hair', lit=1, shade=1.2)
    c.put([(16, 14)], 15)
    _beard(c, HR)
    c.put([(21, 29), (25, 32), (29, 31), (27, 34), (23, 30)], 10)
    c.put([(26, 33), (30, 29)], 15)
    c.put([(26, 38), (26, 42), (26, 46)], ACC)
    return _done(c), P


# ---- Admiral Corvane: grey hair, admiral's navy, black bicorne with gold
# braid, white facings. Cold, certain, not cruel.
def corvane(expr='neutral'):
    P = human_pal(['#6a3c34', '#a46c58', '#cc967e', '#e8bea4'],
                  ['#6a6a76', '#a0a0ac', '#d4d4dc'],
                  ['#0e1230', '#26306e', '#48549c'], '#f4cc48', deep='#0c0a10')
    c = PF.Canvas()
    PF.shoulders(c, CL, collar='stand', collar_ramp=(13, WHITE, WHITE))
    c.bevel([(-2, 40), (3, 35.5), (12, 34.5), (14, 38), (4, 41)], (ACC, ACC, WHITE), 'epaulette', lit=1, shade=1)
    c.put([(1, 41), (4, 42), (7, 42), (10, 41), (13, 39)], ACC)
    PF.human_face(c, SK, eye=12, white=WHITE, brow=8, age=2, expr=expr if expr != 'neutral' else 'stern')
    c.bevel([(14.4, 22), (14, 13), (18, 11.5), (17.2, 21)], HR, 'hair', lit=1, shade=1.2)     # grey at the temple
    # the bicorne, worn athwart: a wide dark crescent with a gold-braided edge
    c.bevel([(14.4, 13), (15.4, 7), (20, 3.6), (26, 2.8), (31.6, 4.4), (34.4, 9), (34.6, 13), (24, 11.6)],
            (DEEP, 3, 8), 'hat', lit=1.2, shade=1.6)                       # the crown, over the skull
    c.bevel([(4, 13.5), (9, 6.5), (17, 1.5), (25, 0), (33, 1.5), (41, 6.5), (45, 13), (36, 11.4), (28, 10.6),
             (20, 11), (11, 12.6)], (DEEP, 3, 8), 'hat', lit=1.2, shade=1.6)
    c.line((5, 13), (13, 11.4), ACC)
    c.line((13, 10.8), (24, 9.6), ACC)
    c.line((24, 9.6), (36, 10.2), ACC)
    c.line((36, 10.2), (44, 12.6), ACC)
    c.grid(23, 3, ['.1.', '1A1', '.1.'], {'1': ACC, 'A': WHITE})                           # cockade
    c.put([(27, 37), (27, 40), (27, 43)], ACC)
    return _done(c), P


# ---- Aunt Rhee: grey bun, plum dress, cream apron straps, a rust shawl.
def rhee(expr='neutral'):
    P = human_pal(['#7a4634', '#b4785a', '#dca482', '#f4c8a6'],
                  ['#6e6a6a', '#a6a0a0', '#d6d0cc'],
                  ['#4a1e38', '#7a3c5c', '#a8607e'], '#c8643c', deep='#6a2a18')
    c = PF.Canvas()
    c.bevel([(14, 8), (18, 1.5), (25, 0.5), (29, 3), (26, 7), (19, 8.5)], HR, 'hair', lit=1.2, shade=1.4)    # bun on top
    PF.shoulders(c, CL, collar=None)
    # the rust shawl round the shoulders
    c.bevel([(-2, 42), (2, 36), (12, 33.5), (22, 36), (34, 33), (44, 36), (49, 42), (36, 41), (24, 43), (10, 41)],
            (DEEP, ACC, 10), 'shawl', lit=1.4, shade=2)
    for x in range(3, 44, 3):
        c.put([(x, 42 if 8 < x < 40 else 43)], DEEP, only={'shawl'})
    c.put([(16, 45), (16, 47), (31, 45), (31, 47)], 13)                  # apron straps under the shawl
    PF.human_face(c, SK, eye=12, white=WHITE, brow=8, age=2, expr=expr if expr != 'neutral' else 'smile')
    c.bevel([(14.6, 18), (14.2, 10.5), (18, 6), (25, 4.8), (31, 6.4), (34, 11), (34.4, 14.5), (30, 10.4), (24, 9.6),
             (19, 11.6), (16.4, 18.5)], HR, 'hair', lit=1.4, shade=1.4)
    _strands(c, [((18, 8), (16, 14)), ((22, 7), (21, 10)), ((27, 6), (30, 9))], 8)
    return _done(c), P


# ---- Teo: Osk's diving partner, young, weathered, a red knit cap, teal oilskin.
def teo(expr='neutral'):
    P = human_pal(['#6e3e2a', '#a86e4c', '#d29a72', '#eebe96'],
                  ['#7a1e18', '#b03a2a', '#dc6a4a'],
                  ['#1e3e3c', '#3c7470', '#64a29a'], '#e0c070', deep='#2a1a14')
    c = PF.Canvas()
    PF.shoulders(c, CL, collar='high')
    PF.human_face(c, SK, eye=DEEP, white=WHITE, brow=DEEP, expr=expr if expr != 'neutral' else 'smile')
    c.bevel([(14.6, 20), (14, 12), (17.5, 11), (18, 18)], (DEEP, DEEP, 9), 'hairu', lit=1, shade=1)       # dark hair under the cap
    c.bevel([(13.6, 14.5), (14, 8), (18.5, 2.8), (25, 1), (31.5, 3), (35.4, 8.5), (35.6, 13), (30, 10.5), (24, 10),
             (18, 11.6)], HR, 'hat', lit=1.5, shade=1.6)
    c.bevel([(13, 16), (13.4, 10.2), (19, 8.2), (25, 7.4), (31, 8), (36, 10.6), (36, 15), (30, 12.8),
             (24, 12.4), (18.5, 13.6)], (8, 9, 10), 'band', lit=0.8, shade=1.2)
    for x in range(15, 36, 2):
        c.put([(x, 10), (x, 11), (x, 12)], 8, only={'band'})
    c.line((14, 10), (35, 9.4), 10, only={'band'})
    c.put([(22, 24), (23, 25), (27, 25)], 5)
    return _done(c), P


# ---- Women of the church and the archive
def _churchwoman(P, veil_ramp, rim, rim_shade, age=0, lash=True, expr='neutral', cross=False, wimple=False,
                 eye=12, child=False, chin=0.0):
    c = PF.Canvas()
    _veil(c, veil_ramp)
    PF.shoulders(c, CL, collar=None, top=37)
    PF.human_face(c, SK, eye=eye, white=WHITE, brow=SK[0], age=age, lash=lash, expr=expr,
                  jaw=0.9 if child else 1.0, chin=chin)
    if wimple:
        c.bevel([(16, 25), (18.6, 30), (24, 34.5), (29.6, 33), (33.4, 27), (35, 31), (32, 37), (24, 39), (15, 36),
                 (14, 29)], (rim_shade, rim, rim), 'wimple', lit=1, shade=1.5)
    _veil_rim(c, rim, rim_shade)
    if cross:
        c.grid(23, 40, ['.1.', '1A1', '.A.', '.1.'], {'1': INK, 'A': ACC})
    return c


def wren(expr='neutral'):
    # Sister Wren of Brindle: young Tidewife, sea-blue habit, white veil
    P = human_pal(['#7a4a3a', '#b8805e', '#e0aa86', '#f8d0b0'],
                  ['#8a8a96', '#c4c4cc', '#f0f0f4'],
                  ['#1e3458', '#3a6496', '#6a96c4'], '#40c0b0')
    c = _churchwoman(P, (11, 12, 13), 10, 9, expr=expr if expr != 'neutral' else 'smile', cross=True)
    return _done(c), P


def ama(expr='neutral'):
    # Novice Ama of the abbey: a child in the abbey's grey, a novice's white veil, freckled
    P = human_pal(['#7e4c38', '#bc845c', '#e6b088', '#fcd8b8'],
                  ['#9a9aa4', '#d0d0d8', '#f6f6f8'],
                  ['#34343c', '#5c5c64', '#8a8a90'], '#c09048')
    c = _churchwoman(P, (8, 9, 10), 13, 12, expr=expr if expr != 'neutral' else 'smile', child=True, chin=-1.6)
    c.put([(21, 23), (23, 24), (29, 23)], 6)
    return _done(c), P


def ilse(expr='neutral'):
    # Abbess Ilse: white wimple, the abbey's grey habit, a bronze ringer's cross
    P = human_pal(['#6e443a', '#a67462', '#cea088', '#e8c4ac'],
                  ['#8a8a8e', '#c4c4c8', '#f4f4f0'],
                  ['#34343c', '#5c5c64', '#8a8a90'], '#c09048')
    c = _churchwoman(P, (11, 12, 13), 10, 9, age=1, lash=False, expr=expr if expr != 'neutral' else 'stern',
                     cross=True, wimple=True)
    return _done(c), P


def sallow(expr='neutral'):
    # Mother Sallow of the Tidewives: white hair under a storm-grey hood, kelp-green shawl
    P = human_pal(['#6a4236', '#a07060', '#c89a84', '#e4bea8'],
                  ['#9a9aa0', '#d0d0d4', '#f4f4f0'],
                  ['#3c4048', '#6a6e78', '#9a9ea8'], '#4c8c6c', deep='#24442e')
    c = PF.Canvas()
    _veil(c, CL)
    PF.shoulders(c, (DEEP, ACC, ACC), collar=None, top=37)
    PF.human_face(c, SK, eye=12, white=WHITE, brow=9, age=2, lash=False, expr=expr)
    c.bevel([(15, 20), (15, 11), (20, 6.4), (28, 6), (34, 10), (35, 15), (30, 11), (24, 10.4), (19, 12.4), (17, 21)],
            HR, 'hair', lit=1.4, shade=1.2)
    _strands(c, [((19, 9), (17, 16)), ((25, 8), (29, 10))], 8)
    c.fill([(12, 18), (14, 7), (21, 3), (30, 3.6), (36, 8.6), (34, 9), (28, 5.6), (21, 5.8), (15.6, 10), (14.6, 21)],
           11, only={'veil'})
    return _done(c), P


def solenne(expr='neutral'):
    # Archivist Solenne: white hair in a bun, deep green scholar's robe, a gold chain, spectacles
    P = human_pal(['#6e4438', '#a8766a', '#d2a28c', '#eec6ae'],
                  ['#9a9898', '#d0ccc8', '#f6f2ec'],
                  ['#142a20', '#2c5a44', '#4e8a68'], '#d8b050')
    c = PF.Canvas()
    c.bevel([(8, 12), (10, 6.5), (15.5, 5.5), (18, 10), (15, 15.5), (9.5, 16)], HR, 'hair', lit=1.2, shade=1.5)
    PF.shoulders(c, CL, collar='v', collar_ramp=(11, 11, 12))
    PF.human_face(c, SK, eye=12, white=WHITE, brow=8, age=2, lash=False, expr=expr)
    c.bevel([(14.6, 18), (14, 10), (18, 5), (25, 3.4), (31, 5), (34.4, 10), (34.6, 14), (30, 10.8), (24, 10.2),
             (19, 12), (16.4, 18.5)], HR, 'hair', lit=1.4, shade=1.4)
    _strands(c, [((18, 8), (28, 5.6)), ((17, 11), (24, 7.5))], 8)
    # spectacles: a gold rim round the near eye, a bridge to the far one
    c.put([(19, 18), (20, 17), (21, 17), (22, 17), (23, 17), (24, 17), (25, 18), (25, 19), (25, 20), (24, 21),
           (23, 22), (22, 22), (21, 22), (20, 21), (19, 20), (19, 19), (26, 18), (27, 18), (28, 18), (29, 18),
           (30, 18), (31, 18), (32, 18), (32, 19), (32, 20), (31, 21)], ACC)
    c.put([(20, 18), (21, 18)], WHITE)                                    # glint on the lens
    c.line((20, 38), (24, 47), ACC)
    c.line((30, 37), (26, 47), ACC)
    return _done(c), P


# ---- Men of the sea and the fort
def vash(expr='neutral'):
    # Commodore Vash: bald, broad, a black spade beard, navy coat, gold epaulettes
    P = human_pal(['#5c3428', '#94604a', '#bc866a', '#dcac90'],
                  ['#141018', '#342e3a', '#5e5468'],
                  ['#0e1430', '#222c5c', '#3e4a86'], '#f0c848')
    c = PF.Canvas()
    PF.shoulders(c, CL, collar='stand', top=34)
    c.bevel([(-2, 39), (3, 34.5), (12, 33.5), (14, 37), (4, 40)], (ACC, ACC, WHITE), 'epaulette', lit=1, shade=1)
    c.bevel([(36, 34), (44, 35), (49, 39), (40, 39)], (ACC, ACC, WHITE), 'epaulette', lit=1, shade=1)
    PF.human_face(c, SK, eye=8, white=WHITE, brow=8, age=1, jaw=1.12, expr=expr if expr != 'neutral' else 'stern')
    c.bevel([(15.4, 15), (15.6, 8.5), (19.5, 4.2), (25, 3), (30.5, 4.6), (33.4, 9), (33.8, 13.5), (31, 9.2),
             (25, 7.2), (19, 9)], (5, 6, 7), 'face', lit=1.6, shade=1.4)
    _beard(c, HR, spade=True)
    _strands(c, [((22, 29), (25, 35)), ((26, 30), (27, 36)), ((30, 29), (29, 33))], 10, tag='beard')
    c.put([(26, 38), (26, 42)], ACC)
    return _done(c), P


def ambry(expr='neutral'):
    # Proctor-General Ambry: a black proctor's cap, slate greatcoat, white bands, brass
    P = human_pal(['#6c4232', '#a4705a', '#cc9a7e', '#e8bea0'],
                  ['#121018', '#2a2832', '#4a4856'],
                  ['#22262e', '#454c5a', '#6e7686'], '#e0b040', deep='#c6122a')
    c = PF.Canvas()
    PF.shoulders(c, CL, collar='high')
    c.bevel([(21, 33), (25, 33), (26, 42), (23.5, 44), (21, 42)], (13, WHITE, WHITE), 'bands', lit=1, shade=1)  # white bands
    PF.human_face(c, SK, eye=8, white=WHITE, brow=8, age=1, expr=expr if expr != 'neutral' else 'stern')
    c.bevel([(14.6, 20), (14.2, 12), (17.5, 11), (17.4, 19)], HR, 'hair', lit=1, shade=1)
    # flat-topped cap with a short brim to the right
    c.bevel([(13.6, 13.5), (14.6, 3.6), (33.4, 2.6), (34.8, 11.6), (24, 11), (18, 12)], HR, 'hat', lit=1.4, shade=1.6)
    c.bevel([(24, 10.2), (35, 10.6), (40, 12.4), (39, 14.2), (32, 13.2), (24, 12.8)], (8, 8, 9), 'hat', lit=0.8, shade=1)
    c.line((15, 10), (34, 9.4), DEEP)
    c.line((15, 9), (34, 8.4), ACC)
    c.fill([(14, 36), (18, 34), (19, 38), (15, 39)], DEEP)                 # proctor's red collar tabs
    c.fill([(29, 34), (33, 35.5), (32, 39), (28.5, 38)], DEEP)
    c.put([(32, 41), (32, 44)], ACC)
    return _done(c), P


def durrow(expr='neutral'):
    # Captain Durrow of Port Gallow: harbour captain, grey beard, peaked cap, pea coat
    P = human_pal(['#6c3e30', '#a46a50', '#cc9474', '#e8b898'],
                  ['#6c6a6a', '#a4a2a0', '#d8d4d0'],
                  ['#1a1e2a', '#323a4e', '#566078'], '#d8b048', deep='#0e1018')
    c = PF.Canvas()
    PF.shoulders(c, CL, collar='high')
    PF.human_face(c, SK, eye=12, white=WHITE, brow=9, age=2, expr=expr)
    c.bevel([(14.4, 20), (14, 12), (17.8, 11.4), (17.4, 21)], HR, 'hair', lit=1, shade=1.2)
    _beard(c, HR)
    # peaked cap: a dark crown, a white top, a black peak to the right, a gold badge
    c.bevel([(13.4, 12.8), (14.2, 5.4), (20, 2.6), (30, 2.4), (34.6, 6.4), (35, 11.4), (24, 10.8), (18, 11.6)],
            (11, 12, 13), 'hat', lit=1.3, shade=1.5)
    c.bevel([(14, 6.4), (20, 2.6), (30, 2.4), (34.6, 6.4), (24, 6)], (14 - 1, WHITE, WHITE), 'hattop', lit=0.6, shade=0.8)
    c.bevel([(25, 10.4), (35.4, 10.6), (40.4, 13.4), (36, 14.6), (26, 13)], (DEEP, DEEP, 12), 'peak', lit=0.8, shade=1)
    c.grid(25, 7, ['1A1', '.1.'], {'1': INK, 'A': ACC})
    c.put([(26, 38), (26, 42), (31, 38), (31, 42)], ACC)
    return _done(c), P


def wick(expr='neutral'):
    # Wick: acting captain of the Tern, ex-Admiralty, a borrowed coat a size too big, sandy hair
    P = human_pal(['#74442e', '#ae7652', '#d8a07a', '#f2c6a0'],
                  ['#6e5430', '#a6844c', '#d4b47a'],
                  ['#141c3a', '#2a3a6c', '#4a5c94'], '#c8a048', deep='#0c1024')
    c = PF.Canvas()
    PF.shoulders(c, CL, collar='v', collar_ramp=(DEEP, 11, 12), top=37)
    c.bevel([(20, 34), (29, 34), (27, 44), (22, 44)], (12, WHITE, WHITE), 'shirt', lit=1, shade=1)
    c.bevel([(19, 34), (30, 34.5), (28, 38.5), (25, 43), (23, 38.5), (19.5, 37.5)], (DEEP, ACC, 13), 'scarf',
            lit=1, shade=1.2)                                               # a knotted neckerchief
    PF.human_face(c, SK, eye=12, white=WHITE, brow=8, expr=expr)
    c.bevel([(14.4, 19), (13.6, 10), (17, 4.4), (24, 2.4), (31, 3.8), (35, 9), (35.4, 14.6), (32, 11.4), (29, 13.6),
             (27, 10.6), (23, 12.6), (20, 11), (17, 13.6), (16.4, 20)], HR, 'hair', lit=1.4, shade=1.4)
    _strands(c, [((19, 6), (18, 11)), ((24, 5), (23, 11)), ((29, 5), (31, 10))], 8)
    c.put([(22, 30), (25, 31), (28, 30), (30, 29), (24, 29)], 5)              # stubble
    return _done(c), P


# ---- Elder Maro of the Varrin: Osk's build, fur gone white, a kelp-dyed shawl.
def maro(expr='neutral'):
    img, _ = osk(expr, elder=True)
    P = pal(['#181018', BG_NAVY,
             '#4a4850', '#76747c', '#a4a2a8', '#cecbcc', '#f0ece4',   # 3-7 fur, nearly white
             '#fcf8ec',                                             # 8 muzzle
             '#1e3828', '#2e5a3e', '#4c8058', '#7aa87a',            # 9-12 kelp shawl
             '#c88a2a', '#8a5a5a', '#fcf8ec'])
    return img, P


# Faces: (key, speaker names that use it, function, expression). Speaker
# names are matched exactly against the 'Name: ' header of a dialogue page
# (tools/scriptc.py); a page written 'Name[expr]: ' picks that expression.
FACES = [
    ('osk', ('Osk',), osk, 'neutral'),
    ('mira', ('Mira',), mira, 'neutral'),
    ('pell', ('Pell',), pell, 'neutral'),
    ('tamsin', ('Tamsin',), tamsin, 'neutral'),
    ('hob', ('Hob',), hob, 'neutral'),
    ('corvane', ('Corvane', 'Admiral', 'Admiral Corvane'), corvane, 'neutral'),
    ('rhee', ('Rhee',), rhee, 'neutral'),
    ('teo', ('Teo',), teo, 'neutral'),
    ('wren', ('Sister Wren',), wren, 'neutral'),
    ('sallow', ('Mother Sallow',), sallow, 'neutral'),
    ('solenne', ('Solenne',), solenne, 'neutral'),
    ('ilse', ('Abbess Ilse',), ilse, 'neutral'),
    ('ama', ('Novice Ama',), ama, 'neutral'),
    ('ambry', ('Ambry',), ambry, 'neutral'),
    ('vash', ('Vash',), vash, 'neutral'),
    ('durrow', ('Durrow', 'Captain Durrow'), durrow, 'neutral'),
    ('wick', ('Wick',), wick, 'neutral'),
    ('maro', ('Elder Maro',), maro, 'neutral'),
]

FACE_BANK = 0xF7          # one bank: a pool of unique 8x8 tiles + one table row per face
FACE_TILES = 36           # 6x6 tiles = 3x3 16x16 sprites


def _tiles(img):
    """48x48 rows -> 36 encoded 4bpp tiles, row-major (6 rows of 6)."""
    import gfx
    out = []
    for ty in range(6):
        for tx in range(6):
            px = [img[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)]
            out.append(gfx.encode_tile(px, 4))
    return out


def build(outdir):
    """Writes faces.chr / faces.pal / faces.asm / faces.inc / faces.json."""
    import json
    sys.path.insert(0, os.path.join(HERE, '..'))
    import gfx
    pool, index = [], {}
    pals, pal_index = [], {}
    rows = []
    names = {}
    for fid, (key, speakers, fn, expr) in enumerate(FACES):
        img, P = fn() if expr == 'neutral' else fn(expr)
        pb = gfx.palette_bytes(P)
        if pb not in pal_index:
            pal_index[pb] = len(pals)
            pals.append(pb)
        offs = []
        for t in _tiles(img):
            if t not in index:
                index[t] = len(pool)
                pool.append(t)
            offs.append(index[t])
        rows.append((key, expr, pal_index[pb], offs))
        for sp in speakers:
            names.setdefault(sp, {})[expr] = fid
    pal_bytes = b''.join(pals)
    head = 2 * len(rows) * (1 + FACE_TILES)
    tiles_addr = 0x8000 + len(pal_bytes) + head
    size = tiles_addr - 0x8000 + 32 * len(pool)
    if size > 0x8000:
        raise SystemExit(f'portraits: {size} bytes do not fit bank ${FACE_BANK:02X}')
    open(os.path.join(outdir, 'faces.chr'), 'wb').write(b''.join(pool))
    open(os.path.join(outdir, 'faces.pal'), 'wb').write(pal_bytes)
    with open(os.path.join(outdir, 'faces.asm'), 'w') as f:
        f.write('; generated by tools/art/portraits.py\n')
        f.write(f'.org ${FACE_BANK:02X}8000\nFacePals:\n .incbin "gfx/faces.pal"\nFaceTable:\n')
        for key, expr, pi, offs in rows:
            f.write(f' .dw {pi * 32}   ; {key} {expr}\n')
            f.write(' .dw ' + ', '.join(f'${tiles_addr + 32 * o:04X}' for o in offs) + '\n')
        f.write('FaceTiles:\n .incbin "gfx/faces.chr"\n')
    with open(os.path.join(outdir, 'faces.inc'), 'w') as f:
        f.write('; generated by tools/art/portraits.py\n')
        f.write(f'FACE_COUNT = {len(rows)}\nFACE_REC = {2 * (1 + FACE_TILES)}\n')
        for fid, (key, expr, _, _) in enumerate(rows):
            f.write(f'FACE_{key.upper()}{"" if expr == "neutral" else "_" + expr.upper()} = {fid}\n')
    json.dump(names, open(os.path.join(outdir, 'faces.json'), 'w'), indent=1, sort_keys=True)
    print(f'portraits: {len(rows)} faces, {len(pool)} unique tiles, {size} bytes in ${FACE_BANK:02X}')


def preview(path, scale=8):
    from PIL import Image
    ims = []
    for key, _, fn, expr in FACES:
        img, P = fn() if expr == 'neutral' else fn(expr)
        ims.append(F.to_image(img, P, scale))
    w = sum(i.width for i in ims) + 8 * (len(ims) - 1)
    out = Image.new('RGB', (w, ims[0].height), (40, 40, 40))
    x = 0
    for im in ims:
        out.paste(im, (x, 0))
        x += im.width + 8
    out.save(path)


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(HERE, '..', '..'))
    if len(sys.argv) > 1 and sys.argv[1] != 'build':
        preview(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    else:
        build(os.path.join(root, 'build', 'gfx'))
        preview(os.path.join(root, 'build', 'faces_preview.png'), 4)
