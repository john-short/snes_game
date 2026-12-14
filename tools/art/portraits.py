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

def osk(expr='neutral'):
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
    t = lambda a, seed, amp=0.08: F.strands(a, along=0.5, across=1.8, seed=seed, amp=amp)
    mats = {
        'ruff': Material([4, 5, 6, 7, 8], amb=0.0, bias=-0.04, diff=1.0, tex=t(1.9, 6, 0.12), sel=4),
        'oil': Material(OIL, amb=0.05, diff=1.1, spec=0.25, spec_at=0.86, tex=F.weave(0.05, 11), sel=9),
        'strap': Material([INK, 9, 10], amb=0.2, diff=0.9, dither=0.0),
    }
    s = Scene()
    s.pillow([(-3, 49), (-2, 36), (3, 31.5), (12, 31), (32, 31), (42, 32.5), (48, 36), (51, 49)], 'oil', h=6, r=7, z0=-6, smooth=2)
    s.pillow([(3, 42), (6, 32), (11, 29), (14, 37), (10, 45)], 'oil', h=3, r=2.5, z0=-1, smooth=1)
    s.pillow([(33, 34), (39, 31), (43, 37), (38, 44), (33, 40)], 'oil', h=3, r=2.5, z0=-1, smooth=1)
    s.tube([(40, 37), (34, 43), (29, 49)], 3.4, 'strap', z0=2)
    s.pillow([(7, 29), (22, 33), (35, 29), (36, 35), (31, 40), (27, 38), (23, 43), (19, 39), (14, 42),
              (11, 37), (6, 36)], 'ruff', h=5, r=4, z0=-2)
    img = s.render(mats, outline=INK, inner=6.0)
    head = [[0] * F.W for _ in range(F.H)]

    # ---- far ear, a little smaller, on the right of the crown
    fillpoly(img, head, [(28, 8), (34.5, 1), (36.5, 12)], 4)
    fillpoly(img, head, [(31, 8), (34.2, 3), (35.3, 10)], PINK)
    # ---- head: broad skull, short foreshortened muzzle pointing down-right at us
    sil = [(9, 12), (12, 7.5), (17, 5), (23, 4.2), (29, 5), (34, 8), (37, 12), (39, 16), (42.5, 19.5),
           (41.5, 21.5), (42, 24), (41, 27), (38.5, 28.8), (36, 31), (32, 33), (27, 34), (23, 35.5),
           (21, 33.5), (17, 34.5), (15, 32.5), (11, 33), (10, 30.5), (6, 29.5), (7.5, 26.5), (4.5, 24),
           (7.5, 22.5), (5.5, 19), (8, 17.5)]
    fillpoly(img, head, sil, 5)
    # lit forehead and crown
    fillpoly(img, head, [(9.5, 12), (12, 8), (17, 5.5), (23, 4.8), (29, 5.6), (27, 9), (22, 12), (14, 14), (10, 15)], 6)
    fillpoly(img, head, [(13, 8), (17, 6), (23, 5.3), (20, 8), (15, 9.5)], 7)
    # far side of the head in shadow (beyond the far eye)
    fillpoly(img, head, [(33, 8), (37, 12), (39, 16), (41, 19), (39.5, 20), (37, 19), (35, 14)], 4)
    # near cheek: pale mask under the eye
    fillpoly(img, head, [(10, 19), (16, 19), (22, 20), (25, 24), (26, 28), (21, 30), (14, 29), (9.5, 24)], 7)
    # lower cheek and ruff fringe
    fillpoly(img, head, [(5, 24), (9.5, 23), (12, 27.5), (18, 29.8), (24, 29.5), (27, 30), (29, 33), (25, 34.5), (23, 35.6), (21, 33.6), (17, 34.6), (15, 32.6), (11, 33.1), (10, 30.6), (6, 29.6), (7.5, 26.5)], 5)
    F.put(img, [(9, 25), (11, 28), (14, 30), (17, 31), (20, 31), (23, 32), (8, 21), (10, 19)], 6)
    # muzzle: bridge (lit), near side (silver), the far side a sliver in shadow
    fillpoly(img, head, [(24, 14.5), (28, 14.2), (32, 16.2), (37, 20), (35, 21.5), (30, 19), (24, 17.5)], 8)
    fillpoly(img, head, [(22, 17), (24, 17.5), (30, 19), (35, 21.5), (36, 25.5), (35, 27.6), (29, 28), (25, 26.5), (22, 22)], 7)
    fillpoly(img, head, [(37, 20), (40, 22), (40, 26.5), (38, 27.8), (36.5, 25.5)], 5)
    # chin and lower jaw in shadow
    fillpoly(img, head, [(26, 28), (34, 28), (39, 28), (37.5, 30.5), (33, 32.2), (28.5, 31.5)], 4)
    F.put(img, [(30, 29), (31, 29), (32, 29), (33, 29), (34, 29)], 3)
    F.put(img, [(12, 28), (13, 29), (14, 29), (15, 30), (16, 30), (17, 30), (18, 30), (19, 30), (20, 30), (21, 30), (22, 30), (23, 29), (24, 29)], 4)
    F.put(img, [(27, 26), (28, 26), (29, 27), (30, 27), (31, 27), (32, 27), (33, 27), (34, 27), (35, 26), (36, 26)], 5)
    # brow ridges
    F.put(img, [(16, 14), (17, 14), (18, 13), (19, 13), (20, 13), (21, 13), (22, 13), (23, 14)], 3)
    F.put(img, [(30, 12), (31, 12), (32, 12), (33, 13)], 3)
    # ---- near ear in front, notched
    fillpoly(img, head, [(7, 15.5), (7.5, -1), (18.5, 7.5)], 6)
    fillpoly(img, head, [(8.5, 13), (8.7, 1), (11, 4), (10.5, 12)], 7)
    fillpoly(img, head, [(10.5, 11), (10.4, 3.5), (15, 8.5)], PINK)
    F.put(img, [(11, 10), (12, 10), (11, 9), (12, 11), (13, 10)], 6)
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
    # notch in the near ear
    # ---- eyes: near one bigger, far one smaller and narrower
    F.grid(img, 17, 14, ['.11111.', '1AA1Ah1', '.1AAA1.', '..111..'], {'1': INK, 'A': AMB, 'h': HI})
    F.grid(img, 30, 13, ['1111', '1Ah1', '.11.'], {'1': INK, 'A': AMB, 'h': HI})
    # stop between the eyes
    F.put(img, [(25, 13), (26, 13), (27, 14), (28, 14)], 4)
    # nose leather seen from the front: broad, two nostrils
    F.grid(img, 34, 21, ['.11111.', '1hb1111', '1b11111', '.11111.', '..111..', '...1...'], {'1': INK, 'b': 4, 'h': 6})
    # mouth: from under the nose, curving back on the near side, a short turn on the far side
    F.put(img, [(37, 27), (36, 27), (35, 28), (34, 28), (33, 28), (32, 28), (31, 28), (30, 28), (29, 28), (28, 27), (27, 27), (26, 26), (38, 27), (39, 26)], INK)
    # whisker pores
    F.put(img, [(27, 22), (29, 23), (27, 24), (30, 25)], 6)
    F.put(img, [(5, 37), (6, 38), (7, 39), (7, 40), (8, 41), (9, 42), (9, 43), (10, 44), (11, 45), (11, 46)], 9)
    F.put(img, [(6, 37), (7, 38), (8, 39), (8, 40), (9, 41)], 12)
    F.grid(img, 34, 41, ['.11.', '1AA1', '1hA1', '.11.'], {'1': INK, 'A': AMB, 'h': HI})
    F.background(img, BG, INK)
    return img, P


def wolf(expr='neutral', who='osk'):
    P = pal(['#120e16',                                   # 1 outline
             '#16243a', '#223652',                         # 2-3 background
             '#36343e', '#585761', '#83828b', '#b0aeb4', '#dcd8cf',   # 4-8 fur dark -> silver
             '#3e2a14', '#6c4e1e', '#9c7a32', '#d2ac58',   # 9-12 oilskin
             '#e89a1c',                                    # 13 amber (eyes, brass)
             '#9a6262',                                    # 14 inner ear, gum
             '#f8f0da'])                                   # 15 highlight
    if who == 'maro':      # an old Varrin elder: fur gone white, a kelp-dyed shawl, no harness
        P = pal(['#120e16', '#16243a', '#223652',
                 '#4a4850', '#76747c', '#a4a2a8', '#cecbcc', '#f0ece4',
                 '#1e3828', '#2e5a3e', '#4c8058', '#7aa87a',
                 '#c88a2a', '#8a5a5a', '#fcf8ec'])
    OUT, BGD, BGM = 1, 2, 3
    FUR = [4, 5, 6, 7]
    SILVER = [5, 6, 7, 8]
    OIL = [9, 10, 11, 12]
    AMB, PINK, HI = 13, 14, 15
    s = Scene()
    fur_dir = lambda x, y: 0.5 + (y - 10) * 0.05
    mats = {
        'fur': Material(FUR, amb=0.05, diff=1.05, tex=F.flow(fur_dir, along=0.5, across=1.9, seed=3, amp=0.24)),
        'furd': Material([4, 5, 6], amb=0.0, bias=-0.05, diff=0.95, tex=F.strands(1.2, along=0.5, across=1.8, seed=4, amp=0.25)),
        'ruff': Material(SILVER, amb=0.08, diff=1.0, tex=F.strands(1.75, along=0.45, across=1.7, seed=5, amp=0.3)),
        'muzzle': Material(SILVER, amb=0.3, bias=0.12, diff=1.0, tex=F.strands(0.2, along=0.5, across=2.0, seed=7, amp=0.12)),
        'ear_in': Material([PINK, 6], amb=0.25, diff=0.6, dither=0.0),
        'oil': Material(OIL, amb=0.04, diff=1.1, spec=0.22, spec_at=0.86, tex=F.weave(0.07, 11)),
        'strap': Material([9, 10], amb=0.2, diff=0.8, dither=0.0),
        'nose': Material([1, 4, 5], amb=0.0, diff=0.9, dither=0.0, out=1),
    }
    # coat and shoulders
    s.pillow([(-3, 49), (-1, 38), (5, 33), (12, 32), (24, 35), (33, 34), (42, 37), (48, 42), (51, 49)], 'oil',
             h=5, r=7, z0=0, smooth=2)
    # turned-up collar behind the neck (left) and the lapel in front (right)
    s.pillow([(26, 35), (32, 32), (39, 35), (37, 42), (31, 49), (24, 46)], 'oil', h=3, r=2.5, z0=7, smooth=1)
    s.pillow([(1, 40), (3, 30), (8, 26), (11, 29), (10, 37), (5, 42)], 'oil', h=2.5, r=2, z0=1, smooth=1)
    # neck
    s.pillow([(8, 24), (26, 26), (30, 36), (18, 40), (9, 38)], 'furd', h=5, r=5, z0=3, smooth=2)
    # chest fur in the coat's opening, ragged at the bottom
    s.pillow([(10, 31), (27, 33), (27, 39), (24, 42), (21, 40.5), (18, 43), (15, 40.5), (12, 41), (9, 37)],
             'ruff', h=4, r=3, z0=2)
    # harness strap
    if who == 'osk':
        s.tube([(40, 39), (34, 44), (30, 49)], 3.4, 'strap', z0=10)
    # far ear (behind the crown)
    s.pillow([(17, 10), (24, 0), (27, 10)], 'furd', h=2.5, r=2, z0=-3, smooth=1)
    s.pillow([(20, 9), (23.5, 3), (25.5, 9)], 'ear_in', h=1.5, r=1.4, z0=-2)
    # skull
    import math as _m

    def tufts(x, y):          # a ragged back-of-head silhouette
        a = _m.atan2(y - 17, x - 17)
        if -0.3 < a < 2.2:     # front and underside stay smooth
            return True
        d = _m.hypot((x - 17) / 10.5, (y - 17) / 9.5)
        tooth = abs(((a * 3.2) % 1.0) - 0.5) * 2
        return d < 0.9 + 0.1 * tooth
    s.ellipsoid(17, 17, 10.5, 9.5, 'fur', rz=9, z0=0, clip=tufts)
    # near ear, tilted back
    s.pillow([(6, 13), (6.5, -1), (15, 8)], 'fur', h=3, r=2, z0=6, smooth=1)
    s.pillow([(8, 11), (8, 3), (13, 8)], 'ear_in', h=1.5, r=1.4, z0=8)
    # cheek ruff: jagged tufts sweeping back and down
    ruff = [(13, 21), (20, 24), (26, 26), (29, 30), (27, 33), (28, 36), (24, 35), (22, 38), (19, 35),
            (15, 37), (14, 33), (10, 33), (12, 29), (9, 26)]
    s.pillow(ruff, 'ruff', h=4, r=3.5, z0=6)
    # muzzle: thick at the base, a soft stop under the brow, grey on top and
    # silver underneath, tapering to the nose
    mz = [(20, 13.5), (27, 15.5), (34, 18.5), (39.5, 20.5), (41.5, 23.5), (39.5, 27.5), (32, 29.5), (25, 30.5), (20, 26)]
    split = lambda x, y: y < 20.5 + (x - 20) * 0.12
    s.pillow(mz, 'fur', h=5, r=4, z0=7, smooth=1, clip=split, obj=50)
    s.pillow(mz, 'muzzle', h=5, r=4, z0=7, smooth=1, clip=lambda x, y: not split(x, y), obj=50)
    # lower jaw
    s.pillow([(23, 29), (36, 28.5), (33, 32.5), (26, 34)], 'muzzle', h=2.5, r=2, z0=6, smooth=1)
    # nose
    s.ellipsoid(39.6, 22.4, 2.6, 2.0, 'nose', rz=2, z0=13)
    img = s.render(mats, outline=OUT, inner=3.0)

    # ---- hand pass --------------------------------------------------------
    if who == 'osk':       # notch in the near ear's back edge
        F.put(img, [(6, 5), (7, 6), (6, 6)], BGM)
        F.put(img, [(7, 5), (8, 7), (7, 7)], OUT)
    # heavy brow over the eye
    F.put(img, [(22, 14), (23, 14), (24, 14), (25, 15), (26, 15), (27, 16)], 4)
    # the eye: amber, a dark pupil looking ahead, a catch-light
    F.grid(img, 23, 16, [
        '111111',
        '1A1Ah1',
        '.1AA1.',
        '..11..',
    ], {'1': OUT, 'A': AMB, 'h': HI})
    # mouth line, slight upturn at the corner (gruff but kind)
    F.put(img, [(27, 29), (28, 29), (29, 29), (30, 29), (31, 29), (32, 29), (33, 28), (34, 28), (35, 28),
                (36, 27), (37, 27)], OUT)
    F.put(img, [(26, 28), (25, 28)], OUT)
    # darker mask around the eye, pale spot over it
    F.put(img, [(21, 17), (22, 18), (22, 19), (29, 18), (30, 19)], 4)
    F.put(img, [(24, 12), (25, 12)], 7)
    # nose catch-light
    F.put(img, [(38, 21)], 6)
    # whisker pores
    F.put(img, [(33, 24), (35, 25), (31, 25)], 5)
    if who == 'osk':       # brass ring on the harness
        F.grid(img, 34, 41, ['.11.', '1AA1', '1hA1', '.11.'], {'1': OUT, 'A': AMB, 'h': HI})
    else:                  # a bone toggle on the shawl, and age lines under the eye
        F.grid(img, 30, 40, ['11', 'h1'], {'1': OUT, 'h': HI})
        F.put(img, [(24, 21), (25, 22), (27, 21)], 5)
    F.background(img, BGD, BGM, OUT)
    return img, P


# ---------------------------------------------------------------------------
# People: one builder, a spec per character. Palette layout (indices):
#  1 outline, 2-3 background, 4-7 skin dark->light, 8-10 hair dark->light,
#  11-13 clothes dark->light, 14 accent (brass, braid, trim), 15 white/catch-light.
# Eyes use EYE (a colour from the spec, usually a hair or cloth index).
# ---------------------------------------------------------------------------
def human_pal(skin, hair, cloth, accent, white='#f4f0e6', bg=('#16243a', '#223652')):
    return pal(['#120e16', bg[0], bg[1]] + list(skin) + list(hair) + list(cloth) + [accent, white])


SKIN, HAIR, CLOTH = [4, 5, 6, 7], [8, 9, 10], [11, 12, 13]
ACC, WHITE, OUTL = 14, 15, 1


def _mats(extra=None, hair_tex=None, cloth_tex=None):
    m = {
        'skin': Material(SKIN, amb=0.12, diff=1.0, dither=0.12),
        'skin_s': Material(SKIN[:3], amb=0.05, diff=0.8, dither=0.1),
        'hair': Material(HAIR, amb=0.1, diff=1.0, spec=0.3, spec_at=0.88,
                         tex=hair_tex or F.strands(1.2, along=0.35, across=1.6, seed=21, amp=0.22)),
        'cloth': Material(CLOTH, amb=0.08, diff=1.05, tex=cloth_tex or F.weave(0.06, 31)),
        'acc': Material([OUTL, ACC, WHITE], amb=0.25, diff=0.9, dither=0.0),
        'white': Material([CLOTH[0], WHITE], amb=0.35, diff=0.8, dither=0.0),
    }
    if extra:
        m.update(extra)
    return m


def head_base(s, cx=23, cy=19, jaw=1.0, chin=0.0, nose=1.0, ear=True, neck=True, stoop=0):
    """Skull, face plane, jaw, nose, ear and neck for a 3/4 face looking right."""
    if neck:
        s.tube([(cx - 2, cy + 10 + stoop), (cx - 4, cy + 20 + stoop)], 9, 'skin_s', z0=-2)
    s.ellipsoid(cx, cy, 10, 11, 'skin', rz=10, z0=0, obj=90)
    # cheek and jaw toward the viewer's right, rounding into the chin
    s.ellipsoid(cx + 3.2 + chin * 0.3, cy + 4.5 * jaw, 6.6, 7.0 * jaw, 'skin', rz=8, z0=1.6, rot=-12, obj=90)
    # nose
    s.ellipsoid(cx + 9.2, cy + 3.4, 1.8 * nose, 2.4 * nose, 'skin', rz=2, z0=10, rot=-15)
    if ear:
        s.ellipsoid(cx - 5.5, cy + 3, 2.2, 3.2, 'skin', rz=2, z0=6)


def face_marks(img, cx=23, cy=19, eye=None, brow=None, mouth='neutral', lash=False, wrinkle=0, blush=False):
    """Eyes, brows, nose shadow, mouth. eye: iris colour; brow: brow colour."""
    eye = eye or HAIR[0]
    brow = brow or HAIR[0]
    ex, ey = cx + 1, cy + 2          # near eye (left of the nose)
    fx = cx + 7                      # far eye
    # near eye: lash line, white, iris, catch-light
    F.grid(img, ex - 1, ey - 1, [
        '1111.',
        '1WEh1' if not lash else '1WEh11',
        '.WEE.',
    ], {'1': OUTL, 'W': WHITE, 'E': eye, 'h': WHITE})
    # far eye: narrower
    F.grid(img, fx - 1, ey - 1, [
        '111',
        'Eh1',
        'E..',
    ], {'1': OUTL, 'E': eye, 'h': WHITE})
    # brows
    F.put(img, [(ex - 1, ey - 3), (ex, ey - 3), (ex + 1, ey - 3), (ex + 2, ey - 3)], brow)
    F.put(img, [(fx - 1, ey - 3), (fx, ey - 3)], brow)
    # nose shadow on the near side
    F.put(img, [(cx + 6, ey + 2), (cx + 6, ey + 3)], SKIN[1])
    F.put(img, [(cx + 7, ey + 5)], SKIN[0])
    # mouth
    my = cy + 9
    if mouth == 'neutral':
        F.put(img, [(cx + 3, my), (cx + 4, my), (cx + 5, my)], SKIN[0])
        F.put(img, [(cx + 6, my - 1)], SKIN[0])
    elif mouth == 'smile':
        F.put(img, [(cx + 2, my - 1), (cx + 3, my), (cx + 4, my), (cx + 5, my), (cx + 6, my - 1)], SKIN[0])
    elif mouth == 'none':
        pass
    elif mouth == 'stern':
        F.put(img, [(cx + 2, my), (cx + 3, my), (cx + 4, my), (cx + 5, my), (cx + 6, my)], OUTL)
    if blush:
        F.put(img, [(cx, ey + 3), (cx + 1, ey + 3)], SKIN[1])
    for k in range(wrinkle):
        F.put(img, [(ex - 2, ey + 1 + k), (cx + 2, my - 3 + k)], SKIN[1])


# ---------------------------------------------------------------------------
# Mira Tolle, 17: the keeper's daughter. Auburn hair, long, tied back loosely
# with loose strands at the cheek; sea-blue coat, brass toggles.
# ---------------------------------------------------------------------------
def mira(expr='neutral'):
    P = human_pal(['#7a4030', '#b8704c', '#e2a07a', '#f6cca8'],
                  ['#5a1e18', '#9a3a26', '#cc6040'],
                  ['#1e3a6e', '#2e5ca0', '#5a8cc8'], '#e0b040')
    s = Scene()
    mats = _mats(hair_tex=F.strands(1.35, along=0.3, across=2.2, seed=21, amp=0.3))
    cx, cy = 23, 19
    # long hair behind (falls to the shoulders)
    s.pillow([(10, 14), (14, 6), (24, 5), (30, 9), (28, 20), (24, 34), (16, 40), (10, 36), (8, 24)], 'hair',
             h=4, r=5, z0=-6, smooth=2)
    # coat: shoulders, high collar, lapel
    s.pillow([(-3, 49), (-1, 41), (6, 36), (16, 34), (28, 35), (38, 37), (46, 42), (51, 49)], 'cloth',
             h=5, r=6, z0=-4, smooth=2)
    s.pillow([(14, 34), (21, 31), (31, 33), (28, 40), (20, 42)], 'cloth', h=3, r=2.5, z0=2, smooth=1)
    s.pillow([(22, 37), (26, 36.5), (29, 41), (25, 47)], 'white', h=2, r=1.5, z0=3, smooth=1)
    head_base(s, cx, cy, jaw=0.92, nose=0.85)
    # fringe sweeping right, a lock in front of the ear
    s.pillow([(12, 15), (13, 8), (19, 4), (27, 5), (33, 9), (34.5, 13), (30, 12), (24, 13), (19, 16), (15, 18)],
             'hair', h=6, r=7, z0=10, smooth=1)
    # a swept bang falling to the far brow, and a shorter one
    s.pillow([(17, 10), (25, 8), (31, 11), (33.5, 18), (30, 15.5), (26, 13.5), (21, 14)], 'hair', h=2.5, r=2,
             z0=14, smooth=1)
    s.pillow([(16, 12), (21, 12), (23, 17.5), (20, 15.5), (17, 16)], 'hair', h=2, r=1.5, z0=14, smooth=1)
    s.pillow([(14, 15), (18, 16), (18, 26), (16, 33), (13, 30), (13, 22)], 'hair', h=2.5, r=2, z0=8, smooth=1)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=CLOTH[1], brow=HAIR[0], mouth='smile' if expr == 'happy' else 'neutral',
               lash=True)
    # brass toggles on the collar
    F.put(img, [(27, 37), (26, 40)], ACC)
    F.background(img, 2, 3, OUTL)
    return img, P


# ---- shared outfit and hair pieces -----------------------------------------
def coat(s, collar='high', lapel=True, open_v=None):
    """Shoulders in CLOTH, a collar, an optional lapel; open_v: material of a V at the throat."""
    s.pillow([(-3, 49), (-1, 41), (6, 36), (16, 34), (28, 35), (38, 37), (46, 42), (51, 49)], 'cloth',
             h=5, r=6, z0=-4, smooth=2)
    if collar == 'high':
        s.pillow([(14, 34), (21, 31), (31, 33), (28, 40), (20, 42)], 'cloth', h=3, r=2.5, z0=2, smooth=1)
    elif collar == 'stand':
        s.pillow([(15, 33), (22, 31.5), (30, 32.5), (29, 37), (17, 37.5)], 'cloth', h=2.5, r=2, z0=2, smooth=1)
    if open_v:
        s.pillow([(22, 37), (26, 36.5), (29, 41), (25, 47)], open_v, h=2, r=1.5, z0=3, smooth=1)


def robe(s, hood=False):
    s.pillow([(-3, 49), (0, 40), (8, 35), (18, 34), (28, 35), (37, 38), (45, 43), (51, 49)], 'cloth',
             h=6, r=8, z0=-4, smooth=2)
    # a fold from the shoulder
    s.pillow([(26, 38), (34, 39), (38, 49), (29, 49)], 'cloth', h=3, r=3, z0=0, smooth=1)


def hood(s, cx=23, cy=19, mat='cloth', z0=-7):
    """A hood framing the head (drawn behind), with a front rim (drawn after the head)."""
    s.pillow([(cx - 14, cy + 22), (cx - 15, cy + 2), (cx - 9, cy - 11), (cx + 3, cy - 14), (cx + 12, cy - 9),
              (cx + 15, cy + 2), (cx + 13, cy + 16), (cx + 6, cy + 22)], mat, h=5, r=6, z0=z0, smooth=2)


def hood_rim(s, cx=23, cy=19, mat='white', z0=11, low=13):
    s.tube([(cx - 7, cy + low), (cx - 9, cy + 2), (cx - 7, cy - 7), (cx + 1, cy - 11.5), (cx + 9, cy - 8),
            (cx + 12, cy - 1)], 2.8, mat, z0=z0)


def beard(s, cx=23, cy=19, mat='hair', length=1.0, z0=9):
    s.pillow([(cx - 5, cy + 3), (cx + 1, cy + 7), (cx + 8.5, cy + 6), (cx + 9, cy + 10 * length),
              (cx + 5, cy + 14 * length), (cx - 1, cy + 14 * length), (cx - 6, cy + 9)], mat, h=3.5, r=3,
             z0=z0, smooth=2)


# ---------------------------------------------------------------------------
# Pell Quine, 15: runaway Academy student. Spiky blond, academy green robe with
# a white collar band; big eyes, a bit of mischief.
# ---------------------------------------------------------------------------
def pell(expr='neutral'):
    P = human_pal(['#8a5038', '#c8865e', '#ecb48a', '#fcdcbc'],
                  ['#9c7428', '#d4b04c', '#f4dc84'],
                  ['#1e4a30', '#357050', '#5e9c6c'], '#c8c8dc')
    s = Scene()
    mats = _mats(hair_tex=F.strands(1.1, along=0.4, across=1.5, seed=41, amp=0.25))
    cx, cy = 24, 21
    robe(s)
    s.pillow([(16, 34), (23, 32), (31, 34), (29, 38), (18, 38.5)], 'white', h=2, r=1.5, z0=3, smooth=1)
    head_base(s, cx, cy, jaw=0.86, nose=0.8)
    # spiky crown: one zigzag outline, domed
    s.pillow([(13, 20), (8, 18), (12, 14), (8, 9), (14, 8), (13, 2), (19, 5), (22, 0), (25, 5), (30, 1), (31, 7),
              (37, 5), (35, 10), (40, 12), (35, 14), (33, 18), (30, 14), (28, 18.5), (25, 14), (22, 17.5),
              (19, 14), (17, 20)], 'hair', h=6, r=7, z0=10)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=CLOTH[1], brow=HAIR[0], mouth='smile' if expr == 'happy' else 'neutral')
    F.put(img, [(cx + 1, cy + 5), (cx + 2, cy + 5)], SKIN[2])          # freckles: a lighter dab and a dot
    F.put(img, [(cx + 3, cy + 5)], SKIN[1])
    F.put(img, [(22, 36), (21, 40), (20, 44)], ACC)                     # silver clasp chain
    F.background(img, 2, 3, OUTL)
    return img, P


# ---------------------------------------------------------------------------
# Tamsin Hale, 28: Admiralty lieutenant who defects. Black hair in a tight bun,
# a lieutenant's bright admiralty blue, white facings, gold epaulette.
# ---------------------------------------------------------------------------
def tamsin(expr='neutral'):
    P = human_pal(['#7a4a34', '#b67c58', '#dca680', '#f2caa4'],
                  ['#1e1c28', '#3a3848', '#625e72'],
                  ['#1c2c64', '#3a56a8', '#6a88d0'], '#d8b048')
    s = Scene()
    mats = _mats(hair_tex=F.strands(0.4, along=0.3, across=1.8, seed=51, amp=0.18))
    cx, cy = 24, 19
    # bun at the back of the head
    s.ellipsoid(12, 13, 5, 4.6, 'hair', rz=4, z0=2)
    coat(s, collar='stand')
    # white facings crossing the chest and a gold epaulette on the near shoulder
    s.pillow([(18, 37), (24, 35), (30, 37), (27, 49), (21, 49)], 'white', h=2, r=1.5, z0=4, smooth=1)
    s.pillow([(2, 37), (10, 35), (14, 38), (8, 41), (1, 41)], 'acc', h=2, r=1.5, z0=4, smooth=1)
    head_base(s, cx, cy, jaw=0.95, nose=0.95, chin=0.5)
    # hair pulled back: a smooth cap with a side part
    s.pillow([(13, 21), (12, 10), (18, 4.5), (28, 5), (34, 10), (34, 15), (30, 13), (25, 13.5), (20, 15),
              (17, 20)], 'hair', h=6, r=7, z0=10, smooth=2)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=HAIR[1], brow=OUTL, mouth='neutral' if expr != 'stern' else 'stern', lash=True)
    F.put(img, [(cx + 5, cy + 9)], SKIN[0])                                       # wry corner
    F.put(img, [(6, 38), (8, 38), (10, 38)], WHITE)                               # epaulette fringe glints
    F.put(img, [(23, 40), (24, 44)], ACC)                                         # buttons
    F.background(img, 2, 3, OUTL)
    return img, P


# ---------------------------------------------------------------------------
# Hob Tolle: Mira's father, the lighthouse keeper. Bald crown, a grizzled
# ginger beard, a keeper's navy coat with brass buttons.
# ---------------------------------------------------------------------------
def hob(expr='neutral'):
    P = human_pal(['#784032', '#b0704e', '#d89a76', '#f0c09c'],
                  ['#4e200e', '#8c4220', '#c06c34'],
                  ['#141e38', '#28406c', '#4a68a0'], '#e8c050')
    s = Scene()
    mats = _mats(hair_tex=F.strands(1.5, along=0.4, across=1.9, seed=61, amp=0.32))
    cx, cy = 23, 18
    coat(s, collar='high')
    head_base(s, cx, cy, jaw=1.0, nose=1.15)
    beard(s, cx, cy, length=1.05, z0=11)
    # fringe of hair over the ear and the back of the head
    s.pillow([(12, 22), (12, 13), (16, 12), (17, 20)], 'hair', h=2.5, r=2, z0=9, smooth=1)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=CLOTH[1], brow=HAIR[1], mouth='none', wrinkle=2)
    # moustache over the mouth; grey streaks in the beard
    F.put(img, [(cx + 3, cy + 8), (cx + 4, cy + 8), (cx + 5, cy + 8), (cx + 6, cy + 8), (cx + 7, cy + 9)], HAIR[0])
    F.put(img, [(cx + 2, cy + 11), (cx + 5, cy + 12), (cx + 1, cy + 14), (cx + 4, cy + 15)], WHITE)
    F.put(img, [(cx - 4, cy - 6), (cx - 3, cy - 7), (cx - 2, cy - 7)], SKIN[3])   # shine on the crown
    F.put(img, [(25, 39), (24, 43), (23, 47)], ACC)
    F.background(img, 2, 3, OUTL)
    return img, P


# ---------------------------------------------------------------------------
# Admiral Corvane: grey hair, deep admiral's navy, black felt bicorne with gold
# braid, white facings. Cold, certain, not cruel.
# ---------------------------------------------------------------------------
def corvane(expr='neutral'):
    P = human_pal(['#6a3c34', '#a46c58', '#cc967e', '#e8bea4'],
                  ['#6a6a76', '#a0a0ac', '#d4d4dc'],
                  ['#0e1230', '#26306e', '#48549c'], '#f4cc48', bg=('#1a1628', '#2a2240'))
    s = Scene()
    mats = _mats(extra={'felt': Material([OUTL, 11, 12], amb=0.15, diff=0.9, spec=0.2, spec_at=0.9)})
    cx, cy = 23, 21
    coat(s, collar='stand')
    s.pillow([(18, 37), (24, 35), (31, 37), (28, 49), (20, 49)], 'white', h=2, r=1.5, z0=4, smooth=1)
    s.pillow([(1, 37), (11, 34), (15, 38), (8, 42), (0, 42)], 'acc', h=2, r=1.5, z0=4, smooth=1)
    head_base(s, cx, cy, jaw=1.0, nose=1.2, chin=0.6)
    s.pillow([(13, 21), (14, 14), (17, 14), (17, 20)], 'hair', h=2, r=2, z0=9, smooth=1)
    # bicorne worn athwart: a wide black crescent with a gold-braided edge
    s.pillow([(4, 15), (10, 5), (20, 0), (32, 1), (42, 7), (45, 13), (36, 11), (24, 10), (12, 13)], 'felt',
             h=4, r=3, z0=14, smooth=2)
    s.tube([(5, 14.5), (12, 12.5), (24, 10), (36, 11), (44, 12.5)], 1.6, 'acc', z0=17)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=HAIR[0], brow=HAIR[0], mouth='stern', wrinkle=2)
    F.put(img, [(25, 39), (24, 43)], ACC)
    F.put(img, [(30, 6), (31, 6), (30, 7)], ACC)                                  # cockade
    F.background(img, 2, 3, OUTL)
    return img, P


def maro(expr='neutral'):
    return wolf(expr, who='maro')


# ---------------------------------------------------------------------------
# Women of the church and the archive, and Rhee
# ---------------------------------------------------------------------------
def _veiled(P, veil='white', old=0, eye=None, mouth='neutral', cross=False, young=False):
    s = Scene()
    mats = _mats()
    cx, cy = 23, 20
    hood(s, cx, cy, mat=veil if veil != 'white' else 'white')
    robe(s)
    head_base(s, cx, cy, jaw=0.86 if young else 0.95, nose=0.8 if young else 1.0)
    hood_rim(s, cx, cy, mat='cloth' if veil == 'white' else 'white', z0=12)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=eye or CLOTH[1], brow=SKIN[0] if old else HAIR[0], mouth=mouth,
               lash=not old, wrinkle=old)
    if cross:
        F.grid(img, 24, 39, ['.1.', '1A1', '.A.', '.1.'], {'1': OUTL, 'A': ACC})
    F.background(img, 2, 3, OUTL)
    return img


def wren(expr='neutral'):
    # Sister Wren of Brindle: young Tidewife, sea-blue habit, white veil
    P = human_pal(['#7a4a3a', '#b8805e', '#e0aa86', '#f8d0b0'],
                  ['#8a8a96', '#c4c4cc', '#f0f0f4'],
                  ['#1e3458', '#3a6496', '#6a96c4'], '#40c0b0')
    return _veiled(P, eye=CLOTH[1], young=True), P


def ama(expr='neutral'):
    # Novice Ama of the abbey: a child in the same habit
    P = human_pal(['#7e4c38', '#bc845c', '#e6b088', '#fcd8b8'],
                  ['#8a8a96', '#c4c4cc', '#f0f0f4'],
                  ['#1e3458', '#3a6496', '#6a96c4'], '#40c0b0')
    return _veiled(P, eye=SKIN[0], young=True, mouth='smile'), P


def ilse(expr='neutral'):
    # Abbess Ilse: white wimple, the abbey's grey habit, a bronze ringer's cross
    P = human_pal(['#6e443a', '#a67462', '#ceA088', '#e8c4ac'],
                  ['#8a8a8e', '#c4c4c8', '#f4f4f0'],
                  ['#34343c', '#5c5c64', '#8a8a90'], '#c09048')
    return _veiled(P, old=2, eye=CLOTH[0], mouth='stern', cross=True), P


def sallow(expr='neutral'):
    # Mother Sallow of the Tidewives: white hair under a storm-grey hood, kelp-green shawl
    P = human_pal(['#6a4236', '#a07060', '#c89a84', '#e4bea8'],
                  ['#9a9aa0', '#d0d0d4', '#f4f4f0'],
                  ['#3c4048', '#6a6e78', '#9a9ea8'], '#4c8c6c')
    s = Scene()
    mats = _mats()
    cx, cy = 23, 20
    hood(s, cx, cy, mat='cloth')
    robe(s)
    s.pillow([(4, 40), (12, 35), (24, 37), (34, 36), (42, 41), (40, 49), (6, 49)], 'acc', h=3, r=3, z0=2,
             smooth=2)
    head_base(s, cx, cy, jaw=0.95, nose=1.1)
    # white hair escaping the hood
    s.pillow([(13, 14), (18, 8), (27, 7), (32, 11), (26, 11), (19, 14), (16, 22), (13, 22)], 'hair', h=3, r=3,
             z0=12, smooth=1)
    hood_rim(s, cx, cy, mat='cloth', z0=13)
    mats['acc'] = Material([11, 14, 13], amb=0.1, diff=1.0, tex=F.weave(0.1, 7))
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=CLOTH[0], brow=HAIR[1], mouth='neutral', wrinkle=3)
    F.background(img, 2, 3, OUTL)
    return img, P


def solenne(expr='neutral'):
    # Archivist Solenne: white hair in a bun, deep green scholar's robe, a gold chain
    P = human_pal(['#6e4438', '#a8766a', '#d2a28c', '#eec6ae'],
                  ['#9a9898', '#d0ccc8', '#f6f2ec'],
                  ['#142a20', '#2c5a44', '#4e8a68'], '#d8b050')
    s = Scene()
    mats = _mats()
    cx, cy = 24, 20
    s.ellipsoid(12, 14, 5, 4.5, 'hair', rz=4, z0=2)
    robe(s)
    s.tube([(12, 37), (20, 42), (30, 40), (36, 36)], 1.4, 'acc', z0=6)
    head_base(s, cx, cy, jaw=0.95, nose=1.1)
    s.pillow([(13, 21), (12, 10), (18, 5), (28, 5.5), (34, 10), (34, 14), (28, 12), (21, 13), (17, 20)],
             'hair', h=6, r=7, z0=10, smooth=2)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=CLOTH[1], brow=HAIR[0], mouth='neutral', wrinkle=2)
    # spectacles on the near eye: a gold rim
    F.put(img, [(cx - 1, cy + 4), (cx + 4, cy + 4), (cx - 1, cy + 3), (cx + 4, cy + 3), (cx + 5, cy + 2),
                (cx + 6, cy + 2)], ACC)
    F.background(img, 2, 3, OUTL)
    return img, P


def rhee(expr='neutral'):
    # Aunt Rhee: grey bun, plum dress, cream apron straps, a rust shawl
    P = human_pal(['#7a4634', '#b4785a', '#dca482', '#f4c8a6'],
                  ['#6e6a6a', '#a6a0a0', '#d6d0cc'],
                  ['#4a1e38', '#7a3c5c', '#a8607e'], '#c8643c')
    s = Scene()
    mats = _mats()
    cx, cy = 23, 20
    s.ellipsoid(11, 13, 5, 4.5, 'hair', rz=4, z0=2)
    coat(s, collar=None)
    s.pillow([(2, 38), (12, 34), (22, 37), (34, 35), (44, 40), (40, 46), (26, 44), (12, 46)], 'acc', h=3,
             r=3, z0=2, smooth=2)
    head_base(s, cx, cy, jaw=1.0, nose=1.0)
    s.pillow([(13, 21), (12, 10), (18, 5), (28, 5.5), (34, 10), (34, 14), (28, 12), (21, 13), (17, 20)],
             'hair', h=6, r=7, z0=10, smooth=2)
    mats['acc'] = Material([11, 14, WHITE], amb=0.1, diff=1.0, tex=F.weave(0.1, 9))
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=HAIR[0], brow=HAIR[0], mouth='smile', wrinkle=1)
    F.background(img, 2, 3, OUTL)
    return img, P


# ---------------------------------------------------------------------------
# Men of the sea and the fort
# ---------------------------------------------------------------------------
def vash(expr='neutral'):
    # Commodore Vash: bald, broad, a black spade beard, navy coat, gold epaulettes
    P = human_pal(['#5c3428', '#94604a', '#bc866a', '#dcac90'],
                  ['#0e0c12', '#26222c', '#4a4452'],
                  ['#0e1430', '#222c5c', '#3e4a86'], '#f0c848')
    s = Scene()
    mats = _mats()
    cx, cy = 22, 18
    coat(s, collar='stand')
    s.pillow([(0, 36), (10, 33), (15, 37), (8, 41), (-1, 41)], 'acc', h=2, r=1.5, z0=4, smooth=1)
    s.pillow([(36, 37), (44, 37), (48, 42), (40, 42)], 'acc', h=2, r=1.5, z0=4, smooth=1)
    head_base(s, cx, cy, jaw=1.05, nose=1.25, chin=0.8)
    # beard: a spade on the chin with a moustache, clear of the cheek
    s.pillow([(cx + 1, cy + 8), (cx + 9, cy + 8), (cx + 9, cy + 12), (cx + 6, cy + 17), (cx + 2, cy + 15),
              (cx - 1, cy + 11)], 'hair', h=3, r=2.5, z0=11, smooth=1)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=HAIR[0], brow=HAIR[0], mouth='none', wrinkle=1)
    F.put(img, [(cx + 3, cy + 8), (cx + 4, cy + 8), (cx + 5, cy + 8), (cx + 6, cy + 8), (cx + 7, cy + 8)], HAIR[0])
    F.put(img, [(cx - 3, cy - 7), (cx - 2, cy - 8), (cx - 1, cy - 8)], SKIN[3])
    F.put(img, [(24, 41), (24, 45)], ACC)
    F.background(img, 2, 3, OUTL)
    return img, P


def ambry(expr='neutral'):
    # Proctor-General Ambry: a black proctor's cap, slate greatcoat, white bands, brass
    P = human_pal(['#6c4232', '#a4705a', '#cc9a7e', '#e8bea0'],
                  ['#121018', '#2a2832', '#4a4856'],
                  ['#22262e', '#454c5a', '#6e7686'], '#e0b040')
    s = Scene()
    mats = _mats(extra={'felt': Material([OUTL, 8, 9], amb=0.15, diff=0.9, spec=0.25, spec_at=0.9)})
    cx, cy = 23, 20
    coat(s, collar='high')
    s.pillow([(21, 34), (26, 34), (26, 42), (23, 44), (21, 41)], 'white', h=2, r=1.5, z0=6, smooth=1)
    head_base(s, cx, cy, jaw=1.05, nose=1.15, chin=0.4)
    s.pillow([(13, 22), (13, 15), (17, 13), (18, 21)], 'hair', h=2, r=2, z0=9, smooth=1)
    # flat-topped cap with a short brim to the right
    s.pillow([(11, 13), (12, 4), (22, 1), (32, 3), (34, 9), (40, 11), (34, 13), (22, 12)], 'felt', h=4, r=3,
             z0=13, smooth=1)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=HAIR[1], brow=HAIR[0], mouth='stern', wrinkle=2)
    F.put(img, [(19, 7), (20, 7)], ACC)
    F.background(img, 2, 3, OUTL)
    return img, P


def teo(expr='neutral'):
    # Teo: Osk's diving partner, young, weathered, a red knit cap and teal oilskin
    P = human_pal(['#6e3e2a', '#a86e4c', '#d29a72', '#eebe96'],
                  ['#7a1e18', '#b03a2a', '#dc6a4a'],
                  ['#1e3e3c', '#3c7470', '#64a29a'], '#e0c070')
    s = Scene()
    mats = _mats(hair_tex=F.weave(0.12, 71))
    cx, cy = 23, 20
    coat(s, collar='high')
    head_base(s, cx, cy, jaw=0.95, nose=1.0)
    # dark hair under the cap, then the cap
    s.pillow([(13, 22), (13, 13), (18, 12), (19, 18)], 'skin_s', h=2, r=2, z0=9, smooth=1)
    s.pillow([(11, 14), (12, 6), (19, 2), (28, 2), (34, 7), (35, 13), (24, 11), (16, 14)], 'hair', h=5, r=5,
             z0=12, smooth=2)
    s.tube([(11, 14), (18, 12.5), (26, 11.5), (35, 12.5)], 2.6, 'hair', z0=15)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=SKIN[0], brow=SKIN[0], mouth='smile')
    F.put(img, [(cx + 2, cy + 6), (cx + 4, cy + 7), (cx + 1, cy + 8)], SKIN[1])   # stubble
    F.background(img, 2, 3, OUTL)
    return img, P


def durrow(expr='neutral'):
    # Captain Durrow of Port Gallow: harbour captain, grey beard, peaked cap, pea coat
    P = human_pal(['#6c3e30', '#a46a50', '#cc9474', '#e8b898'],
                  ['#6c6a6a', '#a4a2a0', '#d8d4d0'],
                  ['#1a1e2a', '#323a4e', '#566078'], '#d8b048')
    s = Scene()
    mats = _mats(extra={'felt': Material([OUTL, 11, 12], amb=0.15, diff=0.95, spec=0.2, spec_at=0.9)})
    cx, cy = 23, 20
    coat(s, collar='high')
    head_base(s, cx, cy, jaw=1.0, nose=1.2)
    beard(s, cx, cy, length=0.95, z0=11)
    s.pillow([(11, 13), (12, 5), (22, 2), (32, 4), (34, 10), (24, 12)], 'felt', h=4, r=3, z0=13, smooth=1)
    s.pillow([(24, 10), (34, 9), (40, 12), (33, 13.5)], 'felt', h=1.5, r=1, z0=16, smooth=1)
    s.tube([(13, 11), (24, 10.5), (33, 10)], 1.3, 'acc', z0=17)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=CLOTH[1], brow=HAIR[1], mouth='none', wrinkle=2)
    F.put(img, [(cx + 3, cy + 8), (cx + 4, cy + 8), (cx + 5, cy + 8), (cx + 6, cy + 8)], HAIR[0])
    F.put(img, [(24, 40), (24, 44)], ACC)
    F.background(img, 2, 3, OUTL)
    return img, P


def wick(expr='neutral'):
    # Wick: acting captain of the Tern, ex-Admiralty, a borrowed coat a size too big, sandy hair
    P = human_pal(['#74442e', '#ae7652', '#d8a07a', '#f2c6a0'],
                  ['#6e5430', '#a6844c', '#d4b47a'],
                  ['#141c3a', '#2a3a6c', '#4a5c94'], '#c8a048')
    s = Scene()
    mats = _mats(hair_tex=F.strands(1.0, along=0.4, across=1.7, seed=81, amp=0.25))
    cx, cy = 23, 20
    coat(s, collar='high', open_v='white')
    head_base(s, cx, cy, jaw=0.95, nose=1.05)
    s.pillow([(13, 21), (12, 10), (18, 4), (28, 5), (34, 11), (31, 12), (30, 15), (27, 12), (23, 15), (20, 12),
              (17, 20)], 'hair', h=6, r=7, z0=10, smooth=1)
    img = s.render(mats, outline=OUTL, inner=3.0)
    face_marks(img, cx, cy, eye=CLOTH[1], brow=HAIR[0], mouth='neutral')
    F.put(img, [(24, 41)], ACC)
    F.background(img, 2, 3, OUTL)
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
