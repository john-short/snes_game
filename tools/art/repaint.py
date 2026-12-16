#!/usr/bin/env python3
"""Per-face repaints (the Osk method for humans): each character gets its own
head drawn as flat planes in screen space at 8x (Paint from cast_construct),
reduced to 48x48 and outlined; eyes, brows and mouth are then placed by hand.
The result is a starting map: the shipped face is the hand-cleaned map in
hand_faces.MAPS.

    python3 tools/art/repaint.py KEY [OUTDIR]   -> OUTDIR/KEY.txt and KEY_8x.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cast_construct as C  # noqa: E402
import skull as SK  # noqa: E402
from cast_construct import (INK, BG, DEEP, S0, S1, S2, S3, H0, H1, H2, C0, C1, C2, ACC, WHITE,  # noqa: E402,F401
                            EDIT_CHARS)


def put(img, x, y, ch):
    if 0 <= x < 48 and 0 <= y < 48:
        img[y][x] = EDIT_CHARS.index(ch)


def stamp(img, x0, y0, rows):
    """rows of chars from (x0, y0); '_' keeps."""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '_':
                put(img, x0 + i, y0 + j, ch)


def mira(p):
    """Mira: young, oval face with a soft pointed chin, long red hair parted on the far side and falling
    over the near cheek and shoulder, wide-set eyes, a small straight nose."""
    # hair behind: down past the near shoulder, and behind the neck on the far side
    p.fill([(13, 7), (8, 18), (6, 30), (5, 41), (9, 46), (15, 44), (16, 30), (17, 14)], H0, tag='hairback')
    p.fill([(10, 14), (8, 26), (8, 38), (11, 42), (12, 30), (14, 16)], H1, clip='hairback')
    p.fill([(31, 10), (36, 16), (37, 28), (35, 36), (31, 35), (32, 22)], H0, tag='hairback')
    # face
    face = [(16, 11), (23, 9), (30, 9.5), (33, 12), (34.2, 16), (33.4, 19), (33.6, 23), (32.6, 26.5), (30.6, 29.5),
            (27.6, 31.8), (24.0, 32.4), (20.6, 31.0), (17.6, 28.0), (16.0, 23.0), (15.2, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(17.6, 28.0), (20.6, 31.0), (24.0, 32.4), (27.6, 31.8), (30.6, 29.5), (28.6, 32.6), (23.6, 34.2),
            (19.6, 32.4)], S0, clip='neck')                                   # the jaw's shadow on the neck
    p.fill([(29.6, 15.0), (34.2, 16), (33.4, 19), (33.6, 23), (32.6, 26.5), (30.6, 29.5), (29.4, 27.0), (30.4, 22.0)],
           S1, clip='face')                                                  # far plane, turned from the light
    p.fill([(18.0, 27.0), (21.0, 30.2), (24.0, 31.4), (27.6, 30.8), (30.6, 29.5), (27.6, 31.8), (24.0, 32.4),
            (20.6, 31.0), (17.6, 28.0)], S1, clip='face')                    # under the jaw
    p.fill([(18.5, 10.5), (26.0, 9.5), (27.0, 12.0), (20.0, 13.6)], S3, clip='face')   # forehead light
    p.fill([(18.4, 20.6), (22.6, 20.2), (23.4, 22.6), (20.0, 24.0)], S3, clip='face')  # near cheekbone light
    # nose: lit bridge, shaded far side, a soft tip and nostril shadow
    p.fill([(28.0, 16.0), (29.4, 16.0), (30.6, 23.0), (29.6, 24.6), (28.4, 23.4)], S1, clip='face')
    p.line([(27.8, 16.4), (28.2, 22.4)], S3, 0.7, clip='face')
    p.fill([(26.6, 24.0), (30.4, 24.0), (30.0, 25.4), (27.0, 25.4)], S1, clip='face')
    # eye sockets
    p.fill([(19.0, 16.4), (25.6, 16.2), (25.4, 19.6), (19.4, 19.4)], S1, clip='face')
    p.fill([(29.4, 16.4), (32.6, 16.6), (32.4, 19.0), (29.6, 19.0)], S1, clip='face')
    # front hair: parted on the far side, swept over the forehead to the near side and down past the cheek
    p.fill([(13.6, 9.0), (17.0, 4.6), (24.0, 2.6), (30.6, 4.0), (34.6, 8.4), (35.0, 12.6), (32.6, 11.0),
            (30.0, 8.6), (26.0, 10.6), (21.0, 12.6), (18.0, 16.0), (17.0, 22.0), (17.4, 29.0), (16.6, 35.0),
            (13.0, 37.0), (12.4, 28.0), (12.6, 18.0)], H1, tag='hair')
    p.fill([(15.0, 9.0), (18.0, 5.4), (24.0, 3.6), (27.0, 4.6), (22.0, 6.6), (18.4, 10.4), (16.4, 16.0),
            (14.6, 24.0), (14.0, 18.0)], H2, clip='hair')                    # the lit sweep
    p.fill([(30.0, 8.6), (26.0, 10.6), (21.0, 12.6), (18.0, 16.0), (17.0, 22.0), (17.4, 29.0), (16.6, 35.0),
            (18.4, 28.0), (18.6, 20.0), (21.0, 14.4), (26.0, 12.0)], H0, clip='hair')   # shade under the sweep
    p.line([(29.6, 4.2), (30.2, 8.6)], H0, 0.8, clip='hair')                # the parting
    for pts in ([(20.0, 4.6), (16.0, 10.0), (14.6, 20.0)], [(24.6, 4.0), (19.6, 9.0), (16.6, 16.0)]):
        p.line(pts, H2, 0.6, clip='hair')
    p.line([(31.4, 5.4), (33.6, 10.4)], H2, 0.6, clip='hair')


def _clear(img, x0, y0, w, h, ch='l'):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            put(img, x, y, ch)


MIRA_EXPR = {   # near eye at (19, 16), far eye (29, 16), brows from (19, 13), mouth (23, 27)
    None: (['_kkkkkk', 'kWWyyWk', '_WyykW_', '__mmm__'], ['kkkk', 'Wyyk', '_kk_'],
           ['_______', '_aaaa__', 'a______'], ['aaa'], ['m_____m', '_sssss_', '__hhh__']),
    'happy': (['_kkkkkk', 'kWyyyWk', '_kmmmk_', '_______'], ['kkkk', 'kyyk', '____'],
              ['_aaaa__', 'a______', '_______'], ['aaa'], ['m_____m', '_kWWWk_', '__sss__']),
    'sad': (['___kkkk', 'kkWyyWk', '_WyykW_', '__mmm__'], ['kkkk', 'Wyyk', '_kk_'],
            ['____aa_', '__aa___', '_______'], ['a__'], ['_______', '_msssm_', 'm_____m']),
    'angry': (['kk_____', '_kkkkkk', '_WyykW_', '__mmm__'], ['kkkk', 'Wykk', '_kk_'],
              ['_______', 'aaa____', '___aaa_'], ['_aa'], ['_______', 'kkkkkkk', '_hhhhh_']),
    'surprised': (['_kkkkkk', 'kWyyWWk', 'kWykWWk', '_kkkkk_'], ['kkkk', 'Wyyk', 'kkk_'],
                  ['_aaaa__', 'a______', '_______'], ['aaa'], ['__kkk__', '_kDDDk_', '__kkk__']),
}


def mira_features(img, expr=None):
    near, far, brow, fbrow, mouth = MIRA_EXPR[expr]
    _clear(img, 19, 13, 7, 3)
    _clear(img, 23, 27, 7, 3)
    _clear(img, 29, 18, 4, 1)
    stamp(img, 19, 16, near)
    if expr is None:
        put(img, 22, 17, 'W')
    stamp(img, 29, 16, far)
    stamp(img, 19, 13, brow)
    stamp(img, 29, 14, fbrow)
    stamp(img, 23, 27, mouth)
    return img


def pell(p):
    """Pell: a boy of seventeen, broad round face, short soft jaw, snub nose, big grin, a shock of
    spiky blond hair falling in points over the brow, ears that stick out a little."""
    face = [(14.6, 11.0), (22.0, 8.6), (31.0, 9.4), (34.6, 13.6), (35.4, 19.0), (34.8, 24.4), (33.0, 28.6),
            (29.8, 31.6), (25.0, 33.0), (20.0, 31.8), (16.6, 28.8), (15.0, 23.4), (14.2, 17.0)]
    p.fill([(12.0, 17.6), (15.0, 16.8), (15.8, 24.0), (13.4, 23.6), (11.8, 20.6)], S2, tag='ear')       # near ear
    p.fill([(12.8, 18.8), (14.4, 18.6), (14.8, 22.2), (13.6, 22.0)], S1, clip='ear')
    p.fill(face, S2, tag='face')
    p.fill([(16.6, 28.8), (20.0, 31.8), (25.0, 33.0), (29.8, 31.6), (29.0, 34.6), (23.6, 35.0), (18.6, 33.0)],
           S0, clip='neck')
    p.fill([(31.0, 13.0), (34.6, 13.6), (35.4, 19.0), (34.8, 24.4), (33.0, 28.6), (29.8, 31.6), (30.6, 26.6),
            (31.6, 20.4)], S1, clip='face')                                                     # far plane
    p.fill([(18.0, 29.0), (21.6, 31.0), (25.0, 31.8), (29.8, 30.8), (29.8, 31.6), (25.0, 33.0), (20.0, 31.8)],
           S1, clip='face')                                                                     # under the jaw
    p.fill([(16.6, 20.4), (23.8, 20.0), (25.0, 22.2), (21.6, 25.4), (17.4, 25.0)], S3, clip='face')  # cheek
    p.fill([(28.6, 19.4), (30.0, 19.4), (30.8, 23.6), (28.6, 23.8)], S1, clip='face')                # snub nose
    p.fill([(27.4, 23.6), (31.0, 23.2), (30.4, 24.8), (28.0, 24.8)], S1, clip='face')
    # hair: one mass over the skull, spikes on top, a fringe of points over the brow
    hair = [(11.6, 15.0), (10.4, 9.6), (14.2, 10.0), (13.6, 4.6), (18.6, 7.4), (20.2, 2.0), (23.8, 6.4),
            (27.0, 1.8), (28.8, 6.4), (33.0, 3.2), (32.8, 8.4), (37.2, 7.6), (35.6, 11.8), (37.4, 14.4),
            (34.4, 14.2), (33.4, 16.4), (31.6, 13.6), (29.6, 16.2), (27.4, 13.6), (25.0, 16.0), (22.8, 13.6),
            (20.2, 16.4), (18.2, 14.0), (16.4, 17.4), (15.4, 18.6), (14.0, 17.0)]
    p.fill(hair, H1, tag='hair')
    p.fill([(10.4, 9.6), (14.2, 10.0), (13.6, 4.6), (18.6, 7.4), (20.2, 2.0), (22.6, 6.0), (19.6, 9.4),
            (16.0, 12.6), (13.0, 14.0)], H2, clip='hair')                                        # lit top
    p.fill([(37.4, 14.4), (34.4, 14.2), (33.4, 16.4), (31.6, 13.6), (29.6, 16.2), (27.4, 13.6), (25.0, 16.0),
            (22.8, 13.6), (20.2, 16.4), (18.2, 14.0), (16.4, 17.4), (17.0, 12.4), (24.0, 11.0), (31.0, 10.6),
            (35.6, 11.8)], H0, clip='hair')                                                     # fringe shade
    p.fill([(18.4, 12.6), (24.0, 11.6), (22.0, 13.0)], H1, clip='hair')
    p.fill([(25.6, 12.0), (30.4, 11.4), (28.0, 12.8)], H1, clip='hair')


PELL_EXPR = {     # near eye (19, 17), far eye (29, 17), brow row 16, mouth (22, 25)
    None: (['_kkkkk_', 'kWWxxWk', '_Wxkxk_', '__mmm__'], ['kkkk', 'Wxxk', '_kk_'], ['_aaaaa'], ['aaa'],
           ['_k_____k_', '__kWhWk__', '___kkk___', '_________']),
    'happy': (['_kkkkk_', 'k_____k', '_mmmmm_', '_______'], ['kkkk', 'k__k', '____'], ['_aaaaa'], ['aaa'],
              ['k_______k', '_kWWhWWk_', '__kDDDk__', '___kkk___']),
    'sad': (['___kkkk', '_kkxxWk', '_Wxkxk_', '__mmm__'], ['kkk_', 'Wxkk', '_kk_'], ['____aa'], ['a__'],
            ['_________', '_________', '__mkkkm__', '_m_____m_']),
    'angry': (['kk_____', '_kkkkkk', '_Wxkxk_', '__mmm__'], ['kkkk', 'Wxkk', '_kk_'], ['aaa_aa'], ['_aa'],
              ['_________', '_kkkkkkk_', '_kWhWhWk_', '__kkkkk__']),
    'surprised': (['_kkkkk_', 'kWWxxWk', 'kWxkxWk', '_kkkkk_'], ['kkkk', 'Wxxk', 'kkkk'], ['aaaaa_'], ['aaa'],
                  ['_________', '___kkk___', '__kDDDk__', '___kkk___']),
}


def pell_clean(img):
    """Hand cleanup of the reduced repaint: one cheekbone plane under the eye, a straight far-side shadow, a
    snub nose with a lit tip, a chin plane, no stray shade pixels (readers read cheek dither and freckles as
    dirt)."""
    for y in range(17, 31):
        for x in range(15, 31):
            if img[y][x] in (EDIT_CHARS.index('m'), EDIT_CHARS.index('h')):
                put(img, x, y, 'l')
    stamp(img, 16, 21, ['__hhhhh', '_hhhh__'])                        # near cheekbone plane
    for y in range(18, 29):
        for x in range(31, 34):
            if img[y][x] == EDIT_CHARS.index('l'):
                put(img, x, y, 'm')
    stamp(img, 29, 20, ['_m', 'mm', 'hm', 'hm'])                     # nose: shade on the far side, lit tip
    stamp(img, 27, 24, ['_kmm'])                                       # nostril + under-nose
    stamp(img, 24, 29, ['_hhh_', 'mmmmm'])                             # chin plane
    return img


def pell_features(img, expr=None):
    pell_clean(img)
    near, far, brow, fbrow, mouth = PELL_EXPR[expr]
    _clear(img, 19, 16, 7, 4)
    _clear(img, 22, 25, 9, 4)
    _clear(img, 29, 18, 3, 1)
    stamp(img, 19, 17, near)
    if expr is None:
        put(img, 21, 18, 'W')
    stamp(img, 29, 17, far)
    stamp(img, 19, 16, brow)
    stamp(img, 29, 16, fbrow)
    stamp(img, 22, 25, mouth)
    return img


def tamsin(p):
    """Tamsin: thirties, long narrow face, high cheekbones, a long straight nose, pointed chin, black hair
    scraped back into a high bun, a level stern mouth."""
    face = [(17.0, 11.0), (24.0, 9.4), (30.0, 10.0), (33.0, 13.0), (33.6, 17.0), (33.0, 21.0), (32.4, 25.0),
            (30.4, 29.0), (27.4, 32.4), (25.0, 33.2), (22.0, 32.0), (19.4, 29.0), (17.6, 25.0), (16.6, 19.0),
            (16.4, 14.0)]
    p.fill([(13.0, 9.0), (18.0, 4.6), (26.0, 3.6), (32.0, 6.0), (34.4, 10.6), (33.4, 13.6), (28.0, 10.4),
            (22.0, 10.4), (18.0, 13.0), (17.0, 20.0), (15.6, 24.0), (13.0, 22.0), (12.0, 15.0)], H1, tag='hair')
    p.fill([(20.0, 0.6), (26.6, 0.2), (28.4, 4.0), (25.0, 6.0), (20.6, 5.0)], H1, tag='hair')            # bun
    p.fill([(20.0, 0.6), (24.0, 0.4), (22.6, 3.0), (20.6, 4.0)], H2, clip='hair')
    p.fill([(15.0, 8.6), (18.0, 5.6), (22.0, 4.8), (18.4, 7.4), (16.0, 10.4)], H2, clip='hair')
    p.fill([(15.0, 16.2), (17.0, 16.0), (17.4, 22.6), (15.4, 22.0)], S2, tag='ear')
    p.fill([(15.6, 17.4), (16.6, 17.4), (16.8, 21.0), (15.8, 21.0)], S0, clip='ear')
    p.fill(face, S2, tag='face')
    p.fill([(19.4, 29.0), (22.0, 32.0), (25.0, 33.2), (27.4, 32.4), (30.4, 29.0), (28.0, 34.0), (23.0, 34.4)],
           S0, clip='neck')
    p.fill([(29.0, 15.0), (33.6, 17.0), (33.0, 21.0), (32.4, 25.0), (30.4, 29.0), (27.4, 32.4), (28.6, 27.0),
            (29.6, 21.0)], S1, clip='face')
    p.fill([(17.0, 22.0), (20.6, 21.4), (19.6, 26.6), (18.0, 26.0)], S1, clip='face')      # hollow under the cheekbone
    p.fill([(18.6, 19.4), (23.4, 19.4), (22.6, 21.0), (18.4, 21.4)], S3, clip='face')      # high cheekbone light
    p.fill([(19.0, 11.0), (26.0, 10.4), (26.4, 12.6), (20.0, 13.6)], S3, clip='face')
    p.fill([(27.4, 15.0), (28.8, 15.0), (30.2, 24.0), (28.0, 24.6)], S1, clip='face')      # long nose
    p.line([(27.2, 15.4), (27.6, 23.0)], S3, 0.6, clip='face')
    p.fill([(26.4, 24.4), (30.2, 24.0), (29.6, 25.6), (26.8, 25.6)], S1, clip='face')
    p.fill([(19.2, 15.6), (25.2, 15.4), (25.0, 18.4), (19.6, 18.4)], S1, clip='face')
    p.fill([(29.0, 15.6), (32.4, 15.8), (32.2, 18.2), (29.2, 18.2)], S1, clip='face')


TAMSIN_EXPR = {     # near eye (19, 16), far eye (29, 16), brows from (19, 13), mouth (24, 28)
    None: (['kkkkkk', '_WDDWk', '__mmm_'], ['kkkk', 'WDk_'], ['_____', 'aaaaa'], ['aaa'],
           ['m_____m', '_kkkkk_', '__hhh__']),
    'happy': (['_kkkk_', 'k____k', '_mmmm_'], ['_kk_', 'k__k'], ['_aaaa', 'a____'], ['aaa'],
              ['k_____k', '_kWWWk_', '__kkk__']),
    'sad': (['___kkk', '_kkDDk', '__mmm_'], ['kkkk', 'WDk_'], ['___aa', '_aa__'], ['a__'],
            ['__kkk__', '_k___k_', 'k_____k']),
    'angry': (['k_____', '_kkkkk', '_WDDk_'], ['kkkk', 'WDk_'], ['kk___', '__kkk', '_____'], ['kk_'],
              ['_______', '_kkkkk_', 'k_____k']),
    'surprised': (['kkkkkk', 'kWDDWk', '_kkkk_'], ['kkkk', 'WDk_'], ['aaaaa', '_____'], ['aaa'],
                  ['__kkk__', '_kDDDk_', '__kkk__']),
}


def tamsin_features(img, expr=None):
    near, far, brow, fbrow, mouth = TAMSIN_EXPR[expr]
    _clear(img, 19, 13, 6, 3)
    _clear(img, 24, 28, 7, 3)
    stamp(img, 19, 16, near)
    if expr is None:
        put(img, 21, 17, 'W')
    stamp(img, 29, 16, far)
    stamp(img, 19, 13, brow)
    stamp(img, 29, 14, fbrow)
    stamp(img, 24, 28, mouth)
    return img


def corvane(p):
    """Admiral Corvane: sixties, a long but full face, high cheekbones, a hooked nose, a thin mouth with age
    lines from the nose, close-cut grey hair at the temple and nape, a black bicorne worn athwart with a lit
    crown, gold lace at the brim ends and a cockade. Turned less than the heroes so both eyes read. Sad,
    polite, sure."""
    p.fill([(11.4, 13.0), (17.0, 12.6), (17.4, 20.0), (16.4, 27.0), (12.6, 27.4), (10.8, 21.0)], H1, tag='hair')
    p.fill([(12.0, 13.4), (16.4, 13.0), (14.0, 17.0), (12.0, 19.0)], H2, clip='hair')
    p.fill([(11.0, 22.0), (13.6, 23.0), (13.4, 27.4), (11.6, 26.0)], H0, clip='hair')
    p.fill([(13.8, 17.6), (16.8, 17.2), (17.4, 25.0), (15.2, 25.6), (13.6, 22.0)], S2, tag='ear')
    p.fill([(14.6, 18.8), (16.2, 18.6), (16.4, 23.4), (15.2, 23.6)], S0, clip='ear')
    face = [(16.6, 12.6), (24.0, 11.4), (31.0, 11.8), (34.0, 14.6), (34.6, 19.0), (34.0, 23.0), (33.2, 27.0),
            (31.0, 31.0), (27.6, 33.8), (24.4, 34.2), (21.4, 33.0), (18.8, 30.0), (17.4, 25.4), (16.8, 19.0)]
    p.fill(face, S2, tag='face')
    p.fill([(18.8, 30.0), (21.4, 33.0), (24.4, 34.2), (27.6, 33.8), (31.0, 31.0), (29.6, 35.4), (22.0, 35.6)],
           S0, clip='neck')
    p.fill([(32.0, 14.4), (34.0, 14.6), (34.6, 19.0), (34.0, 23.0), (33.2, 27.0), (31.0, 31.0), (27.6, 33.8),
            (30.6, 28.0), (32.0, 21.0)], S1, clip='face')                       # far edge, turned from the light
    p.fill([(18.2, 23.4), (20.4, 23.0), (20.4, 27.4), (18.6, 26.6)], S1, clip='face')   # hollow under the cheekbone
    p.fill([(18.4, 20.6), (23.4, 20.2), (22.4, 21.8), (18.4, 22.6)], S3, clip='face')   # cheekbone
    p.fill([(19.0, 12.6), (27.0, 12.0), (27.4, 14.0), (19.6, 14.4)], S3, clip='face')   # forehead light
    # hooked nose between the eyes: lit ridge with a bump, shaded far side, a deep nostril
    p.fill([(26.6, 16.2), (28.2, 16.2), (29.8, 21.4), (30.0, 24.4), (28.0, 25.4), (27.2, 22.0)], S1, clip='face')
    p.line([(26.4, 16.6), (27.0, 19.6), (27.6, 23.6)], S3, 0.6, clip='face')
    p.fill([(26.8, 24.8), (29.0, 25.0), (28.6, 26.0), (27.0, 26.0)], S0, clip='face')
    p.line([(25.0, 25.4), (23.6, 28.6)], S1, 0.6, clip='face')                  # age line to the mouth
    p.fill([(18.8, 16.4), (25.4, 16.2), (25.2, 19.6), (19.2, 19.6)], S1, clip='face')   # sockets
    p.fill([(28.8, 16.4), (33.0, 16.6), (32.8, 19.6), (29.0, 19.6)], S1, clip='face')
    p.fill([(23.4, 30.8), (26.4, 30.6), (26.0, 32.2), (23.8, 32.2)], S3, clip='face')   # chin light
    p.line([(17.4, 25.6), (18.8, 30.4), (21.2, 33.6)], S0, 1.0)                     # the jaw's edge on the neck
    # bicorne, worn athwart: a rounded felt crown rising from a swept brim, lit on top
    hat = [(4.6, 12.0), (10.0, 9.0), (15.0, 7.6), (18.0, 4.4), (23.0, 2.4), (29.0, 2.4), (33.6, 4.6),
           (36.0, 8.0), (40.0, 9.4), (43.6, 12.6), (37.0, 13.4), (30.0, 12.4), (23.0, 12.0), (16.0, 13.0),
           (10.0, 13.6)]
    p.fill(hat, DEEP, tag='hat')
    p.fill([(18.6, 5.4), (23.0, 3.4), (29.0, 3.4), (31.0, 4.6), (25.0, 5.2), (20.4, 7.0)], C1, clip='hat')
    p.fill([(17.0, 8.0), (34.6, 8.0), (35.4, 9.4), (16.4, 9.6)], C0, clip='hat')     # the crown's seam on the brim
    p.line([(5.0, 11.8), (10.0, 13.2), (15.0, 12.8)], ACC, 0.8, clip='hat')
    p.line([(33.0, 12.4), (38.0, 13.0), (43.0, 12.4)], ACC, 0.8, clip='hat')
    p.fill([(12.4, 8.6), (14.8, 8.0), (16.4, 9.4), (15.4, 11.6), (12.8, 11.8)], ACC, clip='hat')      # cockade


CORVANE_EXPR = {    # near eye (20, 17), far eye (29, 17), brows from (19, 14), mouth (22, 28)
    None: (['_kkkkk_', 'kWWyDk_', '_WWyyk_', '__mmm__'], ['kkkk', 'WyDk', '_mm_'], ['___aaa', 'aaa___'], ['aaa'],
           ['__mkkkk', '_______', '_______']),
    'happy': (['_kkkkk_', 'kWWyDk_', '_kmmmk_', '_______'], ['kkkk', 'kyDk', '____'], ['_aaaa_', 'a____a'], ['aaa'],
              ['m_____m', '_kkkkk_', '_______']),
    'sad': (['___kkk_', '_kkyDk_', '_WWyyk_', '__mmm__'], ['kkk_', 'WyDk', '_mm_'], ['____aa', 'aaaa__'], ['a__'],
            ['__kkk__', '_k___k_', '_______']),
    'angry': (['kk_____', '_kkkkkk', '_WyDk__', '__mmm__'], ['kkkk', 'yDkk', '_mm_'], ['aaa___', '___aaa'], ['_aa'],
              ['kkkkkkk', '_mmmmm_', '_______']),
    'surprised': (['_kkkkk_', 'kWWyDWk', 'kWWyyWk', '_kkkkk_'], ['kkkk', 'WyDk', 'kkkk'], ['aaaaaa', '______'], ['aaa'],
                  ['__kkk__', '_kDDDk_', '__kkk__']),
}


def corvane_features(img, expr=None):
    near, far, brow, fbrow, mouth = CORVANE_EXPR[expr]
    _clear(img, 19, 14, 7, 2)
    _clear(img, 22, 28, 7, 3)
    stamp(img, 20 if len(near[0]) == 6 else 19, 17, near)
    stamp(img, 29, 17, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 15, fbrow)
    stamp(img, 22, 28, mouth)
    return img


def orla(p):
    """Orla, the first keeper: young and proud, chin a little up, high cheekbones, a straight nose, a knowing
    half-smile, blond hair drawn back off the brow into one thick braid over the near shoulder."""
    p.fill([(14.0, 8.0), (10.6, 16.0), (11.0, 24.0), (15.0, 26.0), (17.0, 14.0)], H0, tag='hairback')
    p.fill([(31.0, 8.6), (35.6, 13.0), (36.0, 22.0), (33.4, 26.0), (32.6, 16.0)], H0, tag='hairback')
    face = [(16.6, 10.6), (23.0, 8.8), (30.0, 9.0), (33.2, 11.6), (34.2, 15.6), (33.6, 19.0), (33.6, 23.0),
            (32.4, 27.0), (30.2, 30.6), (27.0, 33.0), (23.6, 33.4), (20.4, 31.8), (17.8, 28.4), (16.4, 22.4),
            (15.8, 16.6)]
    p.fill([(14.4, 16.4), (17.0, 16.0), (17.6, 22.6), (15.2, 22.2)], S2, tag='ear')
    p.fill([(15.0, 17.6), (16.4, 17.4), (16.6, 21.2), (15.4, 21.0)], S0, clip='ear')
    p.fill(face, S2, tag='face')
    p.fill([(17.8, 28.4), (20.4, 31.8), (23.6, 33.4), (27.0, 33.0), (30.2, 30.6), (28.6, 34.4), (23.4, 35.0),
            (19.4, 33.2)], S0, clip='neck')
    p.fill([(29.8, 14.6), (34.2, 15.6), (33.6, 19.0), (33.6, 23.0), (32.4, 27.0), (30.2, 30.6), (29.2, 26.6),
            (30.2, 21.6)], S1, clip='face')                                    # far plane
    p.fill([(18.8, 29.6), (21.4, 31.8), (24.0, 32.4), (27.4, 32.0), (30.2, 30.6), (27.0, 33.0), (23.6, 33.4),
            (20.4, 31.8)], S1, clip='face')                                    # under the jaw
    p.fill([(18.8, 10.6), (26.6, 9.6), (27.2, 12.0), (20.0, 13.0)], S3, clip='face')    # forehead
    p.fill([(18.2, 20.0), (23.0, 19.6), (23.6, 21.6), (19.6, 23.4)], S3, clip='face')   # high cheekbone
    p.fill([(17.2, 22.6), (19.2, 23.2), (19.0, 26.4), (17.6, 25.6)], S1, clip='face')   # under the cheekbone
    p.fill([(28.0, 15.4), (29.4, 15.4), (30.6, 22.6), (29.6, 24.2), (28.4, 23.0)], S1, clip='face')  # nose
    p.line([(27.8, 15.8), (28.2, 22.0)], S3, 0.7, clip='face')
    p.fill([(26.6, 23.6), (30.4, 23.6), (30.0, 25.0), (27.0, 25.0)], S1, clip='face')
    p.fill([(19.0, 15.8), (25.6, 15.6), (25.4, 19.0), (19.4, 18.8)], S1, clip='face')   # sockets
    p.fill([(29.4, 15.8), (32.6, 16.0), (32.4, 18.4), (29.6, 18.4)], S1, clip='face')
    # hair drawn back: a smooth cap with a lit crown and comb lines toward the nape
    p.fill([(14.0, 9.0), (17.4, 4.6), (24.0, 2.8), (30.4, 3.8), (34.4, 8.0), (34.6, 12.6), (31.0, 10.6),
            (24.0, 10.2), (18.0, 11.8), (16.4, 14.6), (15.8, 18.4), (14.0, 18.0), (13.4, 13.0)], H1, tag='hair')
    p.fill([(16.0, 7.6), (20.0, 4.6), (26.0, 3.6), (22.0, 6.0), (18.0, 9.0)], H2, clip='hair')
    p.fill([(31.0, 9.4), (24.0, 9.0), (18.0, 10.8), (16.4, 14.6), (17.0, 11.0), (23.0, 8.0), (30.4, 7.8)],
           H0, clip='hair')
    for pts in ([(27.0, 4.0), (19.0, 7.4), (15.2, 12.0)], [(31.0, 5.6), (24.0, 6.6), (17.0, 10.0)]):
        p.line(pts, H0, 0.5, clip='hair')
    # the braid: plaited links from behind the near ear down over the shoulder
    for i in range(6):
        y = 18.0 + i * 3.4
        x = 13.4 - i * 0.6
        p.fill([(x - 2.2, y), (x + 1.4, y - 0.6), (x + 2.2, y + 2.0), (x - 1.0, y + 3.0)], H1, tag='braid')
        p.fill([(x - 1.6, y + 0.2), (x + 0.6, y - 0.2), (x + 0.2, y + 1.2), (x - 1.4, y + 1.4)], H2, clip='braid')
        p.line([(x - 1.0, y + 2.8), (x + 2.0, y + 2.0)], H0, 0.6, clip='braid')
    p.fill([(9.8, 38.6), (12.6, 38.4), (12.0, 40.6), (10.0, 40.6)], ACC, tag='tie')


ORLA_EXPR = {     # near eye (19, 16), far eye (29, 16), brows from (19, 13), mouth (23, 27)
    None: (['_kkkkkk', 'kWWyDWk', '_WyykW_', '__mmm__'], ['kkkk', 'WyDk', '_kk_'],
           ['_______', '_aaaaa_', 'a______'], ['aaa'], ['_____mk', '_mkkkk_', '_______']),
    'happy': (['_kkkkkk', 'kWyyyWk', '_kmmmk_', '_______'], ['kkkk', 'kyyk', '____'],
              ['_aaaa__', 'a______', '_______'], ['aaa'], ['m_____m', '_kWWWk_', '__sss__']),
    'sad': (['___kkkk', 'kkWyDWk', '_WyykW_', '__mmm__'], ['kkkk', 'WyDk', '_kk_'],
            ['____aa_', '__aa___', '_______'], ['a__'], ['_______', '_msssm_', 'm_____m']),
    'angry': (['kk_____', '_kkkkkk', '_WyDkW_', '__mmm__'], ['kkkk', 'WyDk', '_kk_'],
              ['_______', 'aaa____', '___aaa_'], ['_aa'], ['_______', 'kkkkkkk', '_hhhhh_']),
    'surprised': (['_kkkkkk', 'kWyDWWk', 'kWyyWWk', '_kkkkk_'], ['kkkk', 'WyDk', 'kkk_'],
                  ['_aaaa__', 'a______', '_______'], ['aaa'], ['__kkk__', '_kDDDk_', '__kkk__']),
}


def orla_features(img, expr=None):
    near, far, brow, fbrow, mouth = ORLA_EXPR[expr]
    _clear(img, 19, 13, 7, 3)
    _clear(img, 23, 27, 7, 3)
    stamp(img, 19, 16, near)
    if expr is None:
        put(img, 22, 17, 'W')
    stamp(img, 29, 16, far)
    stamp(img, 19, 13, brow)
    stamp(img, 29, 14, fbrow)
    stamp(img, 23, 27, mouth)
    return img


def hob(p):
    """Hob: a young smith, broad square head shaved to a bare dome with auburn at the temples, a full short
    auburn beard and moustache around a wide grin, a broad nose, small warm eyes. Nearly frontal."""
    p.fill([(12.6, 16.4), (15.6, 15.6), (16.2, 23.4), (13.4, 23.0), (12.2, 20.0)], S2, tag='ear')
    p.fill([(13.2, 17.6), (14.8, 17.4), (15.0, 21.6), (13.8, 21.4)], S0, clip='ear')
    face = [(15.4, 13.0), (17.4, 8.0), (22.6, 5.0), (29.6, 5.0), (34.4, 8.4), (36.0, 14.0), (35.8, 21.0),
            (34.4, 27.0), (31.0, 31.6), (25.4, 33.4), (19.8, 32.0), (16.6, 28.0), (15.2, 21.4)]
    p.fill(face, S2, tag='face')
    p.fill([(16.6, 28.0), (19.8, 32.0), (25.4, 33.4), (31.0, 31.6), (30.4, 35.6), (21.0, 35.6)], S0, clip='neck')
    p.fill([(32.4, 8.4), (34.4, 8.4), (36.0, 14.0), (35.8, 21.0), (34.4, 27.0), (31.0, 31.6), (32.4, 24.0),
            (33.0, 15.0)], S1, clip='face')                                     # far plane
    p.fill([(19.0, 7.4), (24.0, 5.6), (28.0, 6.0), (24.4, 8.0), (20.4, 9.6)], S3, clip='face')   # dome shine
    p.fill([(17.6, 19.8), (22.6, 19.6), (22.8, 21.6), (18.0, 22.2)], S3, clip='face')          # cheek
    p.fill([(18.6, 14.2), (24.8, 14.0), (24.6, 17.8), (19.0, 17.6)], S1, clip='face')          # sockets
    p.fill([(28.8, 14.2), (32.8, 14.4), (32.6, 17.6), (29.0, 17.6)], S1, clip='face')
    # broad nose: a wide lit tip, shaded far wing and nostrils
    p.fill([(26.2, 15.0), (28.0, 15.0), (29.6, 21.0), (30.2, 23.4), (25.2, 23.6), (25.6, 21.0)], S2, clip='face')
    p.fill([(28.0, 15.0), (29.0, 15.4), (30.6, 21.6), (30.4, 23.6), (28.8, 23.6), (29.0, 21.0)], S1, clip='face')
    p.fill([(25.6, 20.6), (27.6, 20.4), (27.8, 22.0), (25.8, 22.2)], S3, clip='face')
    p.fill([(25.0, 23.6), (30.4, 23.6), (29.6, 25.0), (25.6, 25.0)], S1, clip='face')    # under the nose
    p.fill([(24.6, 23.4), (26.2, 23.0), (26.4, 24.4), (24.8, 24.4)], S0, clip='face')
    p.fill([(28.6, 23.2), (30.6, 23.2), (30.4, 24.4), (28.8, 24.4)], S0, clip='face')
    # auburn at the temples
    p.fill([(14.4, 11.0), (17.0, 9.4), (17.6, 15.0), (16.4, 19.0), (14.6, 17.6)], H1, tag='temple')
    p.fill([(34.6, 9.4), (36.4, 12.0), (36.2, 17.6), (35.0, 16.0)], H0, tag='temple')
    # full short beard and moustache
    beard = [(15.4, 19.6), (17.2, 23.6), (20.0, 26.4), (23.0, 25.6), (29.0, 25.6), (32.6, 26.0), (34.8, 22.0),
             (35.8, 19.6), (35.6, 25.0), (34.2, 30.0), (31.0, 35.0), (25.4, 37.6), (19.6, 36.0), (16.2, 31.0),
             (15.0, 24.0)]
    p.fill(beard, H1, tag='beard')
    p.fill([(15.4, 19.6), (17.2, 23.6), (20.0, 26.4), (21.0, 30.0), (19.6, 33.0), (16.4, 29.4), (15.2, 24.0)],
           H2, clip='beard')                                                    # lit near cheek
    p.fill([(32.6, 26.0), (34.8, 22.0), (35.8, 19.6), (35.6, 25.0), (34.2, 30.0), (31.0, 35.0), (25.4, 37.6),
            (28.0, 33.0)], H0, clip='beard')                                    # far and underside
    p.fill([(21.0, 25.0), (25.4, 24.2), (30.0, 24.6), (31.0, 26.4), (26.0, 25.8), (21.6, 26.8)], H1, tag='tache')
    p.fill([(21.0, 25.0), (25.4, 24.2), (24.6, 25.4), (21.4, 26.0)], H2, clip='tache')


HOB_EXPR = {     # near eye (19, 15), far eye (29, 15), brows row 14, mouth (22, 27)
    None: (['_kkkkk', 'kWyDWk', '_WyyW_', '__mm__'], ['kkkk', 'WyDk', 'Wyy_'], ['aaaaaa'], ['aaaa'],
           ['k_______k', '_kWWhWWk_', '__kkkkk__']),
    'happy': (['_kkkkk', 'k____k', '_mmmm_'], ['kkkk', 'k__k', '_mm_'], ['_aaaa_'], ['aaaa'],
              ['k_______k', '_kWWhWWk_', '__kDDDk__']),
    'sad': (['___kkk', '_kkyDk', '_mmmm_'], ['kkk_', 'WyDk', '_mm_'], ['___aaa'], ['aa__'],
            ['_________', '__kkkkk__', '_k_____k_']),
    'angry': (['kk____', '_kkkkk', '_WyDk_'], ['kkkk', 'yDkk', '_mm_'], ['aaa_aa'], ['_aaa'],
              ['_________', '_kkkkkkk_', '_kWhWhWk_']),
    'surprised': (['_kkkkk', 'kWyDWk', 'kWyyWk', '_kkkk_'], ['kkkk', 'WyDk', 'kkkk'], ['aaaaaa'], ['aaaa'],
                  ['_________', '___kkk___', '__kDDDk__']),
}


def hob_features(img, expr=None):
    near, far, brow, fbrow, mouth = HOB_EXPR[expr]
    _clear(img, 19, 15, 6, 3, 'm')
    _clear(img, 29, 15, 4, 3, 'm')
    _clear(img, 22, 27, 9, 3, 'b')
    stamp(img, 19, 15, near)
    stamp(img, 29, 15, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 14, fbrow)
    stamp(img, 22, 27, mouth)
    return img


def solenne(p):
    """Solenne: a scholar in her fifties, an oval face narrowing to a neat chin, a long straight nose, a wry
    half-smile, silver hair swept up and back into a high bun, gold spectacles, head tipped slightly down."""
    p.fill([(13.0, 4.6), (18.0, 2.4), (21.6, 4.6), (19.6, 8.6), (14.4, 8.8)], H1, tag='bun')    # bun, high at the back
    p.fill([(13.8, 4.8), (17.0, 3.2), (17.6, 5.4), (14.6, 6.6)], H2, clip='bun')
    p.line([(14.6, 8.0), (20.6, 5.0)], H0, 0.6, clip='bun')
    p.fill([(14.6, 16.6), (17.4, 16.0), (18.0, 23.0), (15.6, 22.6)], S2, tag='ear')
    p.fill([(15.2, 17.8), (16.8, 17.6), (17.0, 21.4), (15.8, 21.2)], S0, clip='ear')
    face = [(16.8, 11.6), (23.6, 9.6), (30.4, 10.0), (33.4, 13.0), (34.0, 17.0), (33.4, 21.0), (33.0, 25.0),
            (31.0, 28.8), (27.8, 31.6), (24.6, 32.2), (21.4, 31.0), (18.6, 28.0), (17.0, 23.0), (16.4, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(18.6, 28.0), (21.4, 31.0), (24.6, 32.2), (27.8, 31.6), (31.0, 28.8), (29.4, 33.6), (23.0, 34.0)],
           S0, clip='neck')
    p.fill([(29.8, 13.6), (34.0, 17.0), (33.4, 21.0), (33.0, 25.0), (31.0, 28.8), (27.8, 31.6), (29.4, 26.6),
            (30.4, 20.0)], S1, clip='face')                                     # far plane
    p.fill([(19.0, 27.6), (21.8, 30.0), (24.6, 30.8), (28.0, 30.4), (31.0, 28.8), (27.8, 31.6), (24.6, 32.2),
            (21.4, 31.0)], S1, clip='face')                                     # under the jaw
    p.fill([(19.0, 11.4), (26.6, 10.4), (27.0, 12.6), (20.0, 13.4)], S3, clip='face')   # forehead
    p.fill([(18.6, 20.6), (23.0, 20.4), (23.4, 22.4), (19.6, 23.4)], S3, clip='face')   # cheek
    p.fill([(27.8, 15.0), (29.2, 15.0), (30.8, 23.0), (29.6, 24.4), (28.2, 23.2)], S1, clip='face')  # long nose
    p.line([(27.6, 15.4), (28.0, 22.4)], S3, 0.6, clip='face')
    p.fill([(26.6, 24.0), (30.4, 24.0), (30.0, 25.2), (27.0, 25.2)], S1, clip='face')
    p.line([(26.6, 25.4), (25.0, 28.4)], S1, 0.5, clip='face')                  # a soft age line
    p.fill([(19.2, 16.0), (25.6, 15.8), (25.4, 19.2), (19.6, 19.0)], S1, clip='face')
    p.fill([(29.6, 16.0), (32.6, 16.2), (32.4, 18.8), (29.8, 18.8)], S1, clip='face')
    # silver hair swept up from the temples and nape to the bun, combed lines catching light
    hair = [(14.4, 12.0), (16.4, 7.6), (21.0, 5.4), (27.0, 5.2), (32.0, 6.8), (34.6, 10.6), (34.4, 14.0),
            (31.6, 11.4), (26.0, 10.2), (20.6, 11.0), (17.6, 13.6), (17.0, 18.4), (15.2, 19.4), (14.2, 16.0)]
    p.fill(hair, H1, tag='hair')
    p.fill([(15.4, 11.0), (17.6, 7.8), (22.0, 6.0), (26.0, 6.0), (21.0, 7.6), (18.0, 10.0), (16.4, 14.0)], H2,
           clip='hair')
    p.fill([(31.6, 11.4), (26.0, 10.2), (20.6, 11.0), (17.6, 13.6), (19.0, 10.0), (25.0, 8.6), (32.0, 9.0)],
           H0, clip='hair')
    for pts in ([(16.0, 15.0), (18.6, 9.0), (23.0, 6.0)], [(29.0, 9.4), (28.4, 6.8), (25.6, 5.6)]):
        p.line(pts, H0, 0.5, clip='hair')


SOLENNE_EXPR = {     # near eye (20, 17), far eye (29, 17), brows from (19, 14), mouth (23, 27)
    None: (['_kkkk_', 'kWyDWk', '__mm__'], ['kkk', 'WDk'], ['_aaaa_', 'a_____'], ['aaa'],
           ['_____s_', '_ssss__', '__hh___']),
    'happy': (['_kkkk_', 'k____k', '_mmmm_'], ['kkk', 'k_k'], ['_aaaa_', 'a_____'], ['aaa'],
              ['s_____s', '_sssss_', '_______']),
    'sad': (['___kk_', '_kkDWk', '__mm__'], ['kkk', 'WDk'], ['____aa', '_aaa__'], ['a__'],
            ['_______', '__sss__', '_s___s_']),
    'angry': (['k_____', '_kkkkk', '_WyDk_'], ['kkk', 'Dkk'], ['aa____', '__aaaa'], ['_aa'],
              ['_______', '_kkkkk_', '_______']),
    'surprised': (['_kkkk_', 'kWyDWk', 'kWyyWk', '_kkkk_'], ['kkk', 'WDk', 'kkk'], ['_aaaa_', '______'], ['aaa'],
                  ['__kkk__', '_kDDDk_', '__kkk__']),
}


def solenne_features(img, expr=None):
    near, far, brow, fbrow, mouth = SOLENNE_EXPR[expr]
    _clear(img, 19, 14, 7, 2)
    _clear(img, 23, 27, 7, 3)
    stamp(img, 20, 17, near)
    stamp(img, 29, 17, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 15, fbrow)
    stamp(img, 23, 27, mouth)
    # gold spectacles: a round near rim, the bridge over the nose, a narrow far rim, the arm to the ear
    for x, y in ((19, 16), (20, 16), (21, 16), (22, 16), (23, 16), (24, 16), (25, 16), (18, 17), (18, 18),
                 (26, 17), (26, 18), (19, 19), (20, 19), (24, 19), (25, 19), (27, 17), (28, 16), (29, 16),
                 (30, 16), (31, 16), (32, 17), (32, 18), (29, 19), (30, 19), (31, 19), (17, 17), (16, 17)):
        put(img, x, y, '@')
    return img


def sallow(p):
    """Mother Sallow: old, a long lined face under a deep mauve hood, a big hooked nose, sunken cheeks, a small
    pursed mouth, grey wisps escaping at the brow, head tipped down and to one side. Sad."""
    hood = [(7.0, 30.0), (8.0, 16.0), (12.0, 6.6), (19.0, 2.0), (27.0, 1.6), (34.0, 4.6), (38.6, 11.0),
            (40.0, 22.0), (38.6, 34.0), (36.0, 40.0), (30.0, 36.0), (14.0, 38.0), (9.0, 38.0)]
    p.fill(hood, C1, tag='hood')
    p.fill([(8.0, 16.0), (12.0, 6.6), (19.0, 2.0), (23.0, 2.0), (16.0, 6.4), (12.4, 14.0), (10.6, 26.0),
            (9.6, 36.0), (7.0, 30.0)], C2, clip='hood')                          # lit near side
    p.fill([(34.0, 4.6), (38.6, 11.0), (40.0, 22.0), (38.6, 34.0), (36.0, 40.0), (35.0, 30.0), (36.4, 18.0)],
           C0, clip='hood')                                                     # far side
    p.fill([(16.0, 9.6), (24.0, 7.4), (31.0, 8.6), (35.0, 14.0), (35.6, 24.0), (34.0, 32.0), (28.0, 35.6),
            (20.0, 35.0), (15.6, 28.0), (14.6, 18.0)], C0, clip='hood')          # the hood's dark inside
    face = [(18.0, 13.0), (24.0, 11.0), (30.0, 11.6), (32.6, 15.0), (33.0, 19.0), (32.6, 23.0), (32.2, 27.0),
            (30.6, 30.8), (27.6, 33.8), (24.6, 34.6), (21.6, 33.4), (19.4, 30.0), (18.0, 25.0), (17.4, 18.0)]
    p.fill(face, S2, tag='face')
    p.fill([(18.0, 13.0), (24.0, 11.0), (30.0, 11.6), (32.0, 13.6), (26.0, 13.4), (19.0, 15.0)], S1, clip='face')
    p.fill([(29.0, 14.0), (32.6, 15.0), (33.0, 19.0), (32.6, 23.0), (32.2, 27.0), (30.6, 30.8), (27.6, 33.8),
            (29.0, 27.0), (29.6, 20.0)], S1, clip='face')                       # far plane
    p.fill([(18.4, 22.6), (21.4, 22.2), (21.0, 28.4), (19.0, 27.4)], S1, clip='face')   # sunken cheek
    p.fill([(18.6, 19.6), (23.4, 19.4), (22.6, 21.2), (18.6, 22.0)], S3, clip='face')   # cheekbone
    p.fill([(20.0, 15.4), (25.6, 15.2), (25.4, 18.4), (20.4, 18.4)], S1, clip='face')   # sockets
    p.fill([(29.4, 15.6), (32.4, 15.8), (32.2, 18.4), (29.6, 18.4)], S1, clip='face')
    # big hooked nose: a long lit ridge, a heavy shaded wing, the tip dipping over a deep nostril
    p.fill([(27.0, 15.4), (28.8, 15.2), (31.4, 21.6), (32.0, 25.4), (29.4, 26.8), (27.8, 22.0)], S1, clip='face')
    p.fill([(29.6, 23.0), (31.8, 23.4), (32.0, 25.4), (30.0, 26.2)], S0, clip='face')     # the nose's heavy wing
    p.line([(26.8, 15.8), (27.6, 20.0), (28.6, 24.6)], S3, 0.7, clip='face')
    p.fill([(26.8, 25.4), (29.6, 25.8), (29.0, 27.0), (27.2, 26.8)], S0, clip='face')
    p.line([(26.4, 26.0), (24.4, 30.4)], S1, 0.6, clip='face')                  # age line
    p.fill([(23.6, 31.6), (26.6, 31.4), (26.2, 33.0), (24.0, 33.0)], S3, clip='face')   # chin
    # grey wisps at the brow, under the hood's edge
    p.fill([(17.0, 12.6), (21.6, 10.6), (24.0, 11.0), (19.6, 12.6), (17.8, 15.0)], H1, tag='wisp')
    p.fill([(28.0, 10.6), (31.6, 11.2), (32.6, 13.6), (30.4, 12.4)], H0, tag='wisp')
    p.line([(17.6, 12.8), (20.6, 11.0)], H2, 0.6, clip='wisp')


SALLOW3D_VIEW = dict(yaw=14, pitch=9, roll=5, scale=1.24, at=(24.8, 17.6))


def sallow3d_features(img, expr=None):
    near, far, brow, fbrow, mouth = SALLOW_EXPR[expr]
    P = SK.project(C.CAST['sallow']['face'], **SALLOW3D_VIEW)
    ex, ey = round(P['eye_n'][0]) - 3, round(P['eye_n'][1]) - 1
    fx, fy = round(P['eye_f'][0]) - 1, round(P['eye_f'][1]) - 1
    mx, my = round((P['mouth_n'][0] + P['mouth_f'][0]) / 2) - 3, round(P['lip_up'][1])
    _clear(img, mx, my, 6, 3)
    if expr is not None:                  # the base map already carries the neutral eyes: sockets back to shade
        _clear(img, ex, ey, 6, 3, 'm')
        _clear(img, fx, fy, 4, 2, 'm')
    stamp(img, ex, ey, near)
    stamp(img, fx, fy, far)
    stamp(img, ex - 1, ey - 1, brow)
    stamp(img, fx, fy - 1, fbrow)
    stamp(img, mx, my, mouth)
    return img


def sallow3d(p):
    """Mother Sallow on the lit skull (skull.py): gaunt (sunken cheeks), long hooked nose, tipped down and to
    one side under the deep mauve hood; grey wisps at the brow."""
    hood = [(7.0, 30.0), (8.0, 16.0), (12.0, 6.6), (19.0, 2.0), (27.0, 1.6), (34.0, 4.6), (38.6, 11.0),
            (40.0, 22.0), (38.6, 34.0), (36.0, 40.0), (30.0, 36.0), (14.0, 38.0), (9.0, 38.0)]
    p.fill(hood, C1, tag='hood')
    p.fill([(8.0, 16.0), (12.0, 6.6), (19.0, 2.0), (23.0, 2.0), (16.0, 6.4), (12.4, 14.0), (10.6, 26.0),
            (9.6, 36.0), (7.0, 30.0)], C2, clip='hood')                          # lit near side
    p.fill([(34.0, 4.6), (38.6, 11.0), (40.0, 22.0), (38.6, 34.0), (36.0, 40.0), (35.0, 30.0), (36.4, 18.0)],
           C0, clip='hood')                                                     # far side
    opening = [(16.0, 9.6), (24.0, 7.4), (31.0, 8.6), (35.0, 14.0), (35.6, 24.0), (34.0, 32.0), (28.0, 35.6),
               (20.0, 35.0), (15.6, 28.0), (14.6, 18.0)]
    p.fill(opening, C0, clip='hood')                                            # the hood's dark inside
    SK.lit_head(p, C.CAST['sallow']['face'], tag='face', sunk=1.0, neck=0.8, limit=opening, clean=4, keep=2,
                ramp=(S1, S1, S2, S3), cuts=(0.3, 0.6, 0.98), **SALLOW3D_VIEW)
    # hooked nose: the tip overhangs a dark nostril; a lit bridge
    P = SK.project(C.CAST['sallow']['face'], **SALLOW3D_VIEW)
    tx, ty = P['nose_tip']
    p.fill([(tx - 1.6, ty - 0.4), (tx + 0.6, ty - 1.0), (tx + 1.0, ty + 0.6), (tx - 0.4, ty + 1.2), (tx - 1.8, ty + 0.8)], S1, clip='face')
    p.fill([(tx - 1.4, ty + 0.6), (tx + 0.4, ty + 0.8), (tx - 0.2, ty + 1.6), (tx - 1.6, ty + 1.4)], S0, clip='face')
    bx, by = P['bridge']
    p.line([(bx - 0.6, by), (tx - 1.4, ty - 0.8)], S3, 0.7, clip='face')
    # the hood shades the top of the forehead
    p.fill([(15.0, 8.0), (34.0, 8.0), (34.6, 14.2), (29.0, 12.6), (24.0, 12.4), (19.0, 13.0), (15.0, 15.0)], S1, clip='face')
    p.line([(16.4, 11.0), (15.2, 20.0), (16.0, 28.0), (19.6, 34.6)], C0, 0.9)     # the hood's inner shadow edge
    p.fill([(17.0, 12.6), (21.6, 10.6), (24.0, 11.0), (19.6, 12.6), (17.8, 15.0)], H1, tag='wisp')
    p.fill([(28.0, 10.6), (31.6, 11.2), (32.6, 13.6), (30.4, 12.4)], H0, tag='wisp')
    p.line([(17.6, 12.8), (20.6, 11.0)], H2, 0.6, clip='wisp')


SALLOW_EXPR = {     # near eye (20, 17), far eye (29, 17), brows from (19, 15), mouth (23, 29)
    None: (['__kkkk', '_kWDDk', 'k_mmm_'], ['kkk', 'WDk'], ['___aaa'], ['aa_'],
           ['__kkk_', '_s___s']),
    'happy': (['_kkkk_', 'k____k', '_mmmm_'], ['kkk', 'k_k'], ['_aaaa_'], ['aaa'],
              ['k____k', '_kWWk_', '__kk__']),
    'sad': (['___kkk', '_kkkkk', 'k_WDk_'], ['kkk', 'kDk'], ['____aa'], ['a__'],
            ['__kk__', '_k__k_', 'k____k']),
    'angry': (['k_____', '_kkkkk', '_WDDk_'], ['kkk', 'Dkk'], ['aa____'], ['_aa'],
              ['_kkkk_', '______']),
    'surprised': (['_kkkk_', 'kWDDWk', '_kkkk_'], ['kkk', 'WDk'], ['_aaaa_'], ['aaa'],
                  ['__kk__', '_kDDk_', '__kk__']),
}


def sallow_features(img, expr=None):
    near, far, brow, fbrow, mouth = SALLOW_EXPR[expr]
    _clear(img, 19, 15, 7, 1, 'm')
    _clear(img, 23, 29, 6, 3)
    stamp(img, 20, 16, near)
    stamp(img, 29, 16, far)
    stamp(img, 19, 15, brow)
    stamp(img, 29, 15, fbrow)
    stamp(img, 23, 29, mouth)
    return img


def rhee(p):
    """Rhee: a cheerful old innkeeper, a broad square face with soft jowls and round apple cheeks, a button nose,
    a wide warm smile with deep smile lines, grey hair in a topknot bun. Nearly frontal, head tilted."""
    p.fill([(20.0, 1.6), (26.6, 1.0), (28.6, 4.0), (26.0, 6.4), (20.6, 6.0), (19.0, 3.6)], H1, tag='bun')
    p.fill([(20.6, 2.0), (24.0, 1.6), (22.6, 4.0), (20.4, 4.4)], H2, clip='bun')
    p.line([(20.0, 5.4), (27.6, 3.6)], H0, 0.6, clip='bun')
    p.fill([(12.4, 17.0), (15.4, 16.4), (16.0, 24.0), (13.4, 23.6), (12.2, 20.4)], S2, tag='ear')
    p.fill([(13.0, 18.2), (14.6, 18.0), (14.8, 22.4), (13.6, 22.2)], S0, clip='ear')
    face = [(15.4, 12.0), (19.0, 8.0), (25.0, 6.6), (31.0, 7.4), (34.8, 11.0), (36.0, 16.0), (36.0, 22.0),
            (34.8, 27.6), (32.0, 31.4), (27.0, 33.4), (22.0, 33.0), (18.0, 30.4), (15.6, 26.0), (15.0, 18.0)]
    p.fill(face, S2, tag='face')
    p.fill([(18.0, 30.4), (22.0, 33.0), (27.0, 33.4), (32.0, 31.4), (31.0, 35.4), (20.0, 35.4)], S0, clip='neck')
    p.fill([(32.6, 11.0), (34.8, 11.0), (36.0, 16.0), (36.0, 22.0), (34.8, 27.6), (32.0, 31.4), (33.0, 24.0),
            (33.6, 16.0)], S1, clip='face')                                     # far plane
    p.fill([(18.6, 28.4), (22.0, 31.0), (27.0, 31.6), (31.6, 29.8), (32.0, 31.4), (27.0, 33.4), (22.0, 33.0),
            (18.0, 30.4)], S1, clip='face')                                     # jowl underside
    p.fill([(18.0, 20.8), (21.4, 20.4), (22.2, 22.4), (20.6, 23.8), (18.4, 23.4)], S3, clip='face')   # apple cheek
    p.fill([(30.2, 20.6), (32.6, 20.6), (32.6, 23.6), (30.4, 24.0)], S2, clip='face')            # far cheek
    p.fill([(19.6, 9.6), (27.0, 8.2), (27.4, 10.4), (20.4, 11.4)], S3, clip='face')              # forehead
    p.fill([(18.6, 14.6), (24.6, 14.4), (24.4, 18.0), (19.0, 17.8)], S1, clip='face')            # sockets
    p.fill([(28.6, 14.6), (32.8, 14.8), (32.6, 18.0), (28.8, 18.0)], S1, clip='face')
    p.fill([(26.0, 16.0), (27.6, 16.0), (29.0, 21.6), (26.0, 22.6)], S2, clip='face')            # button nose
    p.fill([(27.6, 16.0), (28.4, 16.4), (29.6, 21.4), (28.6, 22.4)], S1, clip='face')
    p.fill([(25.4, 22.4), (29.6, 22.0), (29.2, 23.6), (25.8, 23.6)], S1, clip='face')
    p.fill([(25.6, 20.4), (27.2, 20.2), (27.0, 21.6), (25.6, 21.6)], S3, clip='face')
    p.line([(23.0, 23.0), (21.6, 27.6)], S1, 0.6, clip='face')                  # smile lines
    p.line([(30.6, 23.0), (31.4, 27.0)], S1, 0.6, clip='face')
    # grey hair: centre parting, smoothed back over the crown to the bun
    hair = [(14.4, 14.0), (16.0, 8.0), (20.0, 4.4), (25.0, 3.6), (30.6, 4.4), (35.0, 8.4), (36.4, 13.6),
            (34.0, 11.4), (29.0, 7.8), (25.4, 7.4), (21.0, 8.4), (17.0, 11.6), (15.8, 17.0)]
    p.fill(hair, H1, tag='hair')
    p.fill([(15.4, 11.4), (17.4, 7.6), (21.0, 5.0), (24.0, 4.6), (20.0, 7.6), (16.6, 12.4)], H2, clip='hair')
    p.fill([(29.0, 7.8), (34.0, 11.4), (36.4, 13.6), (35.0, 9.4), (31.0, 6.0)], H0, clip='hair')
    p.line([(25.0, 3.8), (25.4, 7.4)], H0, 0.6, clip='hair')                    # the parting
    for pts in ([(22.0, 4.6), (18.0, 8.0), (15.6, 13.0)], [(28.6, 4.6), (32.0, 7.4)]):
        p.line(pts, H0, 0.5, clip='hair')


RHEE_EXPR = {     # near eye (19, 15), far eye (29, 15), brows row 13, mouth (22, 25)
    None: (['_kkkk_', 'kWDDk_', '_mmm__'], ['kkkk', 'kDDk', '_mm_'], ['_aaaa_'], ['aaa_'],
           ['k_______k', '_kWWWWWk_', '__kkkkk__']),
    'happy': (['_kkkk_', 'k____k', '_mmmm_'], ['kkkk', 'k__k', '_mm_'], ['_aaaa_'], ['aaa_'],
              ['k_______k', '_kWWWWWk_', '__kDDDk__']),
    'sad': (['___kk_', '_kkDDk', '_mmm__'], ['kkk_', 'kDDk', '_mm_'], ['___aa_'], ['a___'],
            ['_________', '___sss___', '__s___s__']),
    'angry': (['kk____', '_kkkkk', '_WDDk_'], ['kkkk', 'DDkk', '_mm_'], ['aa_aa_'], ['_aa_'],
              ['_________', '__kkkkk__', '_________']),
    'surprised': (['_kkkk_', 'kWDDWk', 'kWDDWk', '_kkkk_'], ['kkkk', 'WDDk', 'kkkk'], ['_aaaa_'], ['aaa_'],
                  ['_________', '___kkk___', '__kDDDk__']),
}


def rhee_features(img, expr=None):
    near, far, brow, fbrow, mouth = RHEE_EXPR[expr]
    _clear(img, 19, 13, 6, 1)
    _clear(img, 22, 25, 9, 3)
    stamp(img, 19, 15, near)
    stamp(img, 29, 15, far)
    stamp(img, 19, 13, brow)
    stamp(img, 29, 13, fbrow)
    stamp(img, 22, 25, mouth)
    return img


def ilse(p):
    """Abbess Ilse: stern, fifties, a broad square face with a strong jaw, heavy level brows, a straight nose, a
    down-set mouth; a grey veil over a soft grey wimple that frames the face (toned, never a white strip)."""
    veil = [(8.0, 34.0), (9.0, 16.0), (13.0, 6.4), (20.0, 2.0), (28.0, 1.6), (35.0, 4.6), (39.0, 11.0),
            (40.4, 24.0), (39.6, 36.0), (36.0, 40.0), (12.0, 40.0)]
    p.fill(veil, C1, tag='veil')
    p.fill([(9.0, 16.0), (13.0, 6.4), (20.0, 2.0), (24.0, 2.0), (16.6, 6.0), (12.6, 14.0), (11.0, 28.0),
            (10.4, 38.0), (8.0, 34.0)], C2, clip='veil')
    p.fill([(35.0, 4.6), (39.0, 11.0), (40.4, 24.0), (39.6, 36.0), (36.6, 38.0), (36.0, 24.0), (36.2, 12.0)],
           C0, clip='veil')
    wimple = [(14.0, 12.0), (18.0, 7.6), (25.0, 6.0), (31.0, 6.8), (35.0, 10.6), (36.0, 18.0), (35.6, 28.0),
              (33.0, 34.0), (28.0, 37.0), (20.0, 37.0), (15.4, 33.0), (13.4, 24.0)]
    p.fill(wimple, H1, tag='wimple')
    p.fill([(14.0, 12.0), (18.0, 7.6), (22.0, 6.6), (17.6, 9.6), (15.0, 14.0)], H2, clip='wimple')   # lit crown edge
    p.fill([(31.0, 6.8), (35.0, 10.6), (36.0, 18.0), (35.6, 28.0), (33.0, 34.0), (33.4, 22.0), (33.0, 11.0)],
           H0, clip='wimple')
    face = [(17.6, 12.6), (24.0, 10.8), (30.4, 11.4), (33.0, 14.6), (33.4, 19.0), (33.0, 24.0), (31.6, 28.4),
            (28.4, 31.4), (24.4, 32.2), (20.6, 31.0), (18.2, 27.6), (17.2, 22.0), (17.0, 16.4)]
    p.fill(face, S2, tag='face')
    p.fill([(29.6, 14.0), (33.0, 14.6), (33.4, 19.0), (33.0, 24.0), (31.6, 28.4), (28.4, 31.4), (29.4, 26.0),
            (30.2, 20.0)], S1, clip='face')
    p.fill([(19.6, 29.6), (21.6, 31.0), (24.4, 31.4), (28.4, 30.8), (28.4, 31.4), (24.4, 32.2), (20.6, 31.0)],
           S1, clip='face')                                                     # jaw underside
    p.fill([(19.0, 12.8), (26.6, 11.8), (27.0, 13.6), (19.6, 14.4)], S3, clip='face')
    p.fill([(18.4, 20.4), (23.0, 20.0), (23.2, 22.0), (19.0, 22.8)], S3, clip='face')
    p.fill([(19.0, 15.6), (25.6, 15.4), (25.4, 18.8), (19.4, 18.8)], S1, clip='face')
    p.fill([(29.4, 15.6), (32.6, 15.8), (32.4, 18.6), (29.6, 18.6)], S1, clip='face')
    p.fill([(27.4, 15.2), (29.0, 15.2), (30.4, 22.4), (29.2, 23.8), (27.8, 22.6)], S1, clip='face')  # nose
    p.line([(27.2, 15.6), (27.6, 21.8)], S3, 0.6, clip='face')
    p.fill([(26.2, 23.4), (30.0, 23.4), (29.6, 24.8), (26.6, 24.8)], S1, clip='face')
    p.line([(25.4, 24.6), (23.6, 28.0)], S1, 0.5, clip='face')


ILSE_EXPR = {     # near eye (20, 17), far eye (29, 17), brows from (19, 15), mouth (23, 27)
    None: (['kkkkkk', 'kWyDWk', '_mmmm_'], ['kkk', 'yDk'], ['aaaa___', '___aaaa'], ['aaa'], ['mkkkkkm', '_______']),
}


def ilse_features(img, expr=None):
    near, far, brow, fbrow, mouth = ILSE_EXPR[expr]
    _clear(img, 22, 27, 8, 2)
    stamp(img, 20, 17, near)
    stamp(img, 29, 17, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 15, fbrow)
    stamp(img, 22, 27, mouth)
    return img


def tidewife(p):
    """The Tidewife: a young shore priestess, dark warm skin, a soft heart-shaped face, full cheeks, a broad
    short nose, a calm warm smile, a long teal veil with a gold-edged hem framing the face and falling to the
    shoulders."""
    veil = [(7.0, 40.0), (8.0, 18.0), (12.0, 7.0), (19.0, 2.4), (28.0, 2.0), (35.0, 5.4), (39.4, 13.0),
            (41.0, 28.0), (40.0, 40.0), (33.0, 38.0), (15.0, 38.0)]
    p.fill(veil, H1, tag='veil')
    p.fill([(8.0, 18.0), (12.0, 7.0), (19.0, 2.4), (23.0, 2.4), (16.0, 6.6), (12.6, 15.0), (11.0, 28.0),
            (10.6, 40.0), (7.0, 40.0)], H2, clip='veil')
    p.fill([(35.0, 5.4), (39.4, 13.0), (41.0, 28.0), (40.0, 40.0), (37.0, 40.0), (37.0, 24.0), (36.0, 12.0)],
           H0, clip='veil')
    p.fill([(16.0, 9.4), (24.0, 7.0), (32.0, 8.0), (35.4, 13.0), (36.0, 24.0), (34.4, 33.0), (16.0, 34.0),
            (14.6, 22.0)], DEEP, clip='veil')                                    # the veil's shadowed inside
    p.line([(16.4, 9.6), (24.0, 7.4), (32.0, 8.4), (35.0, 12.6)], ACC, 0.7, clip='veil')   # gold hem at the brow
    face = [(17.6, 12.0), (24.0, 10.0), (30.4, 10.6), (33.4, 14.0), (34.0, 18.4), (33.4, 23.0), (32.0, 27.0),
            (29.4, 30.6), (25.6, 32.6), (21.8, 31.0), (19.0, 27.6), (17.6, 22.6), (17.0, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(19.0, 27.6), (21.8, 31.0), (25.6, 32.6), (29.4, 30.6), (28.4, 34.0), (22.6, 34.4)], S0, clip='neck')
    p.fill([(30.0, 13.6), (33.4, 14.0), (34.0, 18.4), (33.4, 23.0), (32.0, 27.0), (29.4, 30.6), (30.0, 25.0),
            (30.6, 19.0)], S1, clip='face')
    p.fill([(20.2, 29.6), (22.4, 31.0), (25.6, 31.8), (29.0, 30.4), (29.4, 30.6), (25.6, 32.6), (21.8, 31.0)],
           S1, clip='face')
    p.fill([(19.0, 12.4), (26.6, 11.0), (27.0, 13.0), (20.0, 14.0)], S3, clip='face')
    p.fill([(18.2, 20.4), (23.0, 20.0), (23.6, 22.6), (20.4, 24.4), (18.6, 23.6)], S3, clip='face')   # full cheek
    p.fill([(19.0, 15.6), (25.4, 15.4), (25.2, 18.6), (19.4, 18.6)], S1, clip='face')
    p.fill([(29.0, 15.6), (32.4, 15.8), (32.2, 18.4), (29.2, 18.4)], S1, clip='face')
    p.fill([(26.6, 16.0), (28.4, 16.0), (29.8, 21.6), (30.0, 23.6), (26.0, 23.8), (26.4, 21.4)], S2, clip='face')
    p.fill([(28.4, 16.0), (29.2, 16.4), (30.6, 22.0), (30.4, 23.8), (28.8, 23.8)], S1, clip='face')
    p.fill([(25.8, 23.4), (30.4, 23.4), (29.8, 24.8), (26.4, 24.8)], S1, clip='face')
    p.fill([(26.4, 20.6), (28.0, 20.4), (28.0, 21.8), (26.4, 21.8)], S3, clip='face')


TIDEWIFE_EXPR = {    # near eye (19, 16), far eye (29, 16), brows row 14, mouth (22, 27)
    None: (['_kkkkk', 'kWDDWk', '_mmmm_'], ['kkkk', 'WDDk', '_mm_'], ['_DDDD_'], ['DDD'],
           ['k______k', '_kkkkkk_', '________']),
}


def tidewife_features(img, expr=None):
    near, far, brow, fbrow, mouth = TIDEWIFE_EXPR[expr]
    _clear(img, 22, 27, 8, 3)
    stamp(img, 19, 16, near)
    stamp(img, 29, 16, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 14, fbrow)
    stamp(img, 22, 27, mouth)
    return img


def hannah(p):
    """Hannah: forties, kind and practical, a broad face with a rounded jaw, a straight short nose, a closed
    warm smile, chestnut hair parted on the near side and gathered in a bun high at the back."""
    p.fill([(11.6, 4.0), (17.6, 1.4), (22.4, 4.6), (20.4, 9.6), (14.0, 10.0), (11.0, 7.6)], H1, tag='bun')
    p.fill([(12.4, 4.0), (16.6, 2.2), (17.6, 4.6), (13.6, 6.4)], H2, clip='bun')
    p.line([(13.0, 9.0), (21.6, 5.6)], H0, 0.6, clip='bun')
    p.fill([(14.2, 14.0), (16.0, 13.0), (16.4, 20.0), (15.0, 26.0), (14.0, 22.0)], H1, tag='lock')   # a loose lock
    p.line([(15.4, 14.0), (15.2, 22.0)], H2, 0.5, clip='lock')
    p.fill([(13.6, 16.6), (16.6, 16.0), (17.2, 23.4), (14.6, 23.0), (13.4, 20.0)], S2, tag='ear')
    p.fill([(14.2, 17.8), (15.8, 17.6), (16.0, 21.8), (14.8, 21.6)], S0, clip='ear')
    face = [(16.6, 11.6), (23.0, 9.4), (30.0, 9.8), (33.8, 13.0), (34.8, 17.6), (34.4, 22.4), (33.0, 27.0),
            (30.2, 30.8), (25.6, 32.6), (21.0, 31.4), (17.8, 28.0), (16.4, 22.4), (16.0, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(17.8, 28.0), (21.0, 31.4), (25.6, 32.6), (30.2, 30.8), (29.4, 34.6), (21.0, 34.6)], S0, clip='neck')
    p.fill([(30.6, 12.6), (33.8, 13.0), (34.8, 17.6), (34.4, 22.4), (33.0, 27.0), (30.2, 30.8), (31.0, 24.0),
            (31.4, 17.0)], S1, clip='face')
    p.fill([(19.4, 29.4), (21.8, 31.0), (25.6, 31.8), (29.6, 30.4), (30.2, 30.8), (25.6, 32.6), (21.0, 31.4)],
           S1, clip='face')
    p.fill([(18.4, 20.4), (23.0, 20.0), (23.6, 22.4), (19.6, 23.6)], S3, clip='face')
    p.fill([(19.4, 11.4), (27.0, 10.4), (27.4, 12.4), (20.4, 13.4)], S3, clip='face')
    p.fill([(19.0, 15.2), (25.4, 15.0), (25.2, 18.4), (19.4, 18.4)], S1, clip='face')
    p.fill([(29.0, 15.2), (32.8, 15.4), (32.6, 18.2), (29.2, 18.2)], S1, clip='face')
    p.fill([(27.4, 15.6), (29.0, 15.6), (30.2, 21.6), (29.6, 23.2), (28.0, 22.2)], S1, clip='face')
    p.line([(27.2, 16.0), (27.6, 21.0)], S3, 0.6, clip='face')
    p.fill([(26.4, 22.8), (30.2, 22.8), (29.8, 24.2), (26.8, 24.2)], S1, clip='face')
    # chestnut hair: parted near, the near side swept across the brow, the rest smoothed back to the bun
    hair = [(14.6, 13.0), (16.0, 7.0), (21.0, 3.6), (28.0, 3.4), (33.6, 6.6), (35.6, 12.0), (35.0, 15.0),
            (32.0, 11.0), (27.0, 9.4), (22.6, 11.0), (18.6, 13.0), (17.2, 18.0), (15.4, 19.0)]
    p.fill(hair, H1, tag='hair')
    p.fill([(15.4, 11.0), (17.0, 7.0), (21.0, 4.6), (24.0, 4.4), (20.0, 7.4), (17.0, 12.0)], H2, clip='hair')
    p.fill([(32.0, 11.0), (27.0, 9.4), (22.6, 11.0), (18.6, 13.0), (21.0, 9.0), (27.0, 7.4), (34.6, 10.0)], H0,
           clip='hair')
    p.line([(20.6, 4.0), (19.6, 8.0)], H0, 0.6, clip='hair')                    # the parting


HANNAH_EXPR = {     # near eye (19, 16), far eye (29, 16), brows row 14, mouth (22, 27)
    None: (['_kkkkk', 'kWDDWk', '_mmmm_'], ['kkkk', 'WDDk', '_mm_'], ['_aaaa_'], ['aaa'],
           ['k_____k', '_kkkkk_', '_______']),
}


def hannah_features(img, expr=None):
    near, far, brow, fbrow, mouth = HANNAH_EXPR[expr]
    _clear(img, 22, 27, 7, 3)
    stamp(img, 19, 16, near)
    stamp(img, 29, 16, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 14, fbrow)
    stamp(img, 22, 26, mouth)
    return img


def brannock(p):
    """Sergeant Brannock: fifties, a slab of a face with a very broad square jaw, a thick neck, a broken
    boxer's nose, heavy brows over small hard eyes, a flat stern mouth, grey hair cropped to stubble, a
    scar through the near brow."""
    p.fill([(11.6, 16.4), (14.6, 15.6), (15.2, 24.0), (12.6, 23.6), (11.2, 20.4)], S2, tag='ear')
    p.fill([(12.2, 17.6), (13.8, 17.4), (14.0, 22.4), (12.8, 22.2)], S0, clip='ear')
    face = [(14.6, 12.0), (18.0, 7.0), (24.0, 5.0), (31.0, 5.4), (35.4, 9.4), (36.6, 15.0), (36.4, 22.0),
            (35.6, 28.6), (32.6, 32.4), (26.0, 34.0), (19.6, 33.2), (15.8, 29.6), (14.6, 22.0)]
    p.fill(face, S2, tag='face')
    p.fill([(15.8, 29.6), (19.6, 33.2), (26.0, 34.0), (32.6, 32.4), (32.0, 36.0), (17.0, 36.0)], S0, clip='neck')
    p.fill([(32.4, 9.0), (35.4, 9.4), (36.6, 15.0), (36.4, 22.0), (35.6, 28.6), (32.6, 32.4), (33.4, 24.0),
            (33.6, 15.0)], S1, clip='face')
    p.fill([(16.6, 29.4), (19.8, 31.8), (26.0, 32.6), (32.6, 31.0), (32.6, 32.4), (26.0, 34.0), (19.6, 33.2)],
           S1, clip='face')                                                     # jaw underside
    p.fill([(16.4, 24.0), (18.4, 23.4), (18.6, 29.0), (16.6, 28.4)], S1, clip='face')       # jaw corner plane
    p.fill([(17.6, 19.6), (23.0, 19.2), (22.6, 21.2), (18.0, 21.8)], S3, clip='face')       # cheekbone
    p.fill([(18.6, 8.6), (26.0, 7.2), (26.6, 9.4), (19.4, 10.6)], S3, clip='face')          # brow light
    p.fill([(18.6, 14.0), (25.0, 13.8), (24.8, 17.6), (19.0, 17.4)], S1, clip='face')       # deep sockets
    p.fill([(29.0, 14.0), (33.4, 14.2), (33.2, 17.4), (29.2, 17.4)], S1, clip='face')
    # broken nose: a kinked ridge, a wide flattened tip
    p.fill([(26.4, 15.0), (28.4, 15.0), (28.0, 18.0), (30.4, 21.4), (31.0, 24.0), (25.4, 24.4), (26.0, 21.0)],
           S2, clip='face')
    p.fill([(28.4, 15.0), (29.4, 15.4), (28.8, 18.0), (31.2, 21.4), (31.6, 24.0), (30.0, 24.2), (29.4, 21.0)],
           S1, clip='face')
    p.line([(26.2, 15.4), (26.4, 17.8), (27.6, 20.6)], S3, 0.6, clip='face')
    p.fill([(25.0, 24.0), (31.4, 24.0), (30.6, 25.6), (25.6, 25.6)], S1, clip='face')
    p.line([(24.6, 25.4), (22.8, 29.4)], S1, 0.6, clip='face')
    p.line([(31.4, 25.4), (32.6, 28.6)], S1, 0.6, clip='face')
    # cropped grey hair: a stubble cap, lit on the near side
    p.fill([(14.4, 13.0), (16.4, 7.0), (22.0, 3.4), (30.0, 3.0), (35.0, 6.4), (36.6, 11.0), (35.4, 10.0),
            (30.0, 6.6), (24.0, 6.4), (18.6, 8.6), (16.0, 13.0), (15.0, 17.0)], H1, tag='hair')
    p.fill([(15.0, 11.0), (17.0, 7.0), (22.0, 4.0), (25.0, 4.0), (20.0, 6.6), (16.6, 10.6)], H2, clip='hair')
    p.fill([(30.0, 6.6), (35.4, 10.0), (36.6, 11.0), (35.0, 7.0), (31.0, 4.6)], H0, clip='hair')


BRANNOCK_EXPR = {    # near eye (19, 15), far eye (29, 15), brows row 13, mouth (22, 27)
    None: (['kkkkkk', 'kWDDkk', '_mmmm_'], ['kkkk', 'DDkk', '_mm_'], ['aaaaaaa'], ['aaaa'], ['_kkkkkkk']),
}


def brannock_features(img, expr=None):
    near, far, brow, fbrow, mouth = BRANNOCK_EXPR[expr]
    _clear(img, 22, 27, 8, 1)
    stamp(img, 19, 15, near)
    stamp(img, 29, 15, far)
    stamp(img, 18, 13, brow)
    stamp(img, 29, 13, fbrow)
    stamp(img, 22, 27, mouth)
    for x, y in ((21, 12), (22, 13), (22, 14)):                       # the old scar through the near brow
        put(img, x, y, 'h')
    return img


def fenwick(p):
    """Proctor Fenwick: a thin, careful clerk-official in his thirties, a long narrow face tapering to a pointed
    chin, hollow cheeks, a long thin nose, a small pursed mouth, iron-grey hair at the temple, a flat-crowned
    proctor's cap with a short brim, round gold spectacles. Anxious, sad."""
    p.fill([(15.0, 13.0), (18.4, 12.6), (18.6, 20.0), (16.0, 21.0), (14.6, 17.0)], H1, tag='hair')
    p.fill([(15.4, 13.4), (17.6, 13.2), (16.2, 16.6)], H2, clip='hair')
    p.fill([(15.4, 17.0), (18.0, 16.6), (18.6, 23.6), (16.4, 24.0), (15.2, 20.6)], S2, tag='ear')
    p.fill([(16.0, 18.2), (17.6, 18.0), (17.8, 22.4), (16.6, 22.6)], S0, clip='ear')
    face = [(17.6, 12.0), (24.6, 10.6), (31.0, 11.2), (33.6, 14.6), (34.0, 19.0), (33.2, 23.4), (31.6, 27.6),
            (28.8, 31.6), (25.4, 33.8), (22.6, 33.0), (20.0, 30.0), (18.4, 25.0), (17.8, 18.0)]
    p.fill(face, S2, tag='face')
    p.fill([(20.8, 30.0), (23.0, 33.4), (25.4, 34.4), (28.4, 31.6), (28.0, 35.6), (22.0, 35.6)], S0, clip='neck')
    p.fill([(29.6, 13.6), (33.0, 14.6), (33.2, 19.0), (32.4, 23.4), (31.0, 27.6), (28.4, 31.6), (29.0, 26.0),
            (29.8, 19.6)], S1, clip='face')
    p.fill([(19.4, 22.6), (22.0, 22.0), (21.8, 28.0), (20.2, 27.0)], S1, clip='face')       # hollow cheek
    p.fill([(19.4, 20.0), (23.6, 19.6), (22.8, 21.4), (19.4, 22.0)], S3, clip='face')
    p.fill([(27.2, 15.4), (28.8, 15.4), (30.4, 23.4), (29.2, 25.0), (27.8, 23.6)], S1, clip='face')  # long nose
    p.line([(27.0, 15.8), (27.6, 23.0)], S3, 0.6, clip='face')
    p.fill([(26.4, 24.6), (30.0, 24.6), (29.6, 25.8), (26.8, 25.8)], S1, clip='face')
    p.fill([(19.8, 15.6), (25.6, 15.4), (25.4, 18.8), (20.2, 18.8)], S1, clip='face')
    p.fill([(29.4, 15.6), (32.4, 15.8), (32.2, 18.4), (29.6, 18.4)], S1, clip='face')
    p.fill([(23.6, 30.6), (26.4, 30.4), (26.0, 32.2), (24.0, 32.2)], S3, clip='face')       # chin point
    # flat-crowned cap: dark felt, a lit top edge, a short brim over the brow
    cap = [(15.4, 13.0), (15.0, 5.4), (19.0, 3.0), (27.0, 2.4), (33.0, 3.6), (35.0, 6.4), (35.0, 11.0),
           (38.6, 12.6), (36.0, 13.8), (26.0, 12.6), (18.6, 13.6)]
    p.fill(cap, INK, tag='cap')
    p.fill([(16.0, 5.4), (19.4, 3.6), (27.0, 3.0), (32.6, 4.2), (27.0, 4.8), (19.6, 5.6), (16.4, 8.0)], C1,
           clip='cap')
    p.fill([(15.8, 9.4), (35.0, 9.0), (35.0, 10.6), (16.0, 11.2)], C0, clip='cap')         # hat band


FENWICK_EXPR = {     # near eye (20, 17), far eye (29, 17), brows row 15, mouth (24, 28)
    None: (['_kkkk_', 'kWDDWk', '__mm__'], ['kkk', 'WDk'], ['____aa', 'aaaa__'], ['a__'], ['_mkkkm', '______']),
}


def fenwick_features(img, expr=None):
    near, far, brow, fbrow, mouth = FENWICK_EXPR[expr]
    _clear(img, 23, 28, 6, 2)
    stamp(img, 20, 17, near)
    stamp(img, 29, 17, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 15, fbrow)
    stamp(img, 23, 28, mouth)
    for x, y in ((19, 16), (20, 16), (21, 16), (22, 16), (23, 16), (24, 16), (25, 16), (19, 17), (19, 18),
                 (26, 17), (26, 18), (20, 19), (21, 19), (22, 19), (23, 19), (24, 19), (25, 19), (27, 17),
                 (28, 16), (29, 16), (30, 16), (31, 16), (32, 17), (32, 18), (29, 19), (30, 19), (31, 19),
                 (18, 17), (17, 17)):
        put(img, x, y, '@')
    return img


def teo(p):
    """Teo: a teenage deckhand, a square jaw, a broad short nose, a lopsided grin, a red knit cap pulled low with
    a folded brim and dark hair poking out over the ear."""
    p.fill([(13.0, 16.8), (16.0, 16.0), (16.6, 23.6), (14.0, 23.2), (12.8, 20.4)], S2, tag='ear')
    p.fill([(13.6, 18.0), (15.2, 17.8), (15.4, 22.0), (14.2, 21.8)], S0, clip='ear')
    p.fill([(14.4, 13.0), (17.6, 12.6), (17.0, 17.4), (15.0, 18.0)], DEEP, tag='tuft')       # hair over the ear
    face = [(16.0, 12.0), (24.0, 10.0), (31.0, 10.6), (34.4, 14.0), (35.0, 19.0), (34.6, 24.0), (33.4, 28.4),
            (30.0, 32.0), (24.6, 33.4), (20.0, 32.0), (17.4, 28.6), (16.2, 22.0), (15.8, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(17.4, 28.6), (20.0, 32.0), (24.6, 33.4), (30.0, 32.0), (29.4, 35.6), (20.0, 35.6)], S0, clip='neck')
    p.fill([(31.0, 13.0), (34.4, 14.0), (35.0, 19.0), (34.6, 24.0), (33.4, 28.4), (30.0, 32.0), (31.4, 25.0),
            (31.8, 18.0)], S1, clip='face')
    p.fill([(18.6, 30.0), (21.0, 31.6), (24.6, 32.4), (29.6, 31.0), (30.0, 32.0), (24.6, 33.4), (20.0, 32.0)],
           S1, clip='face')
    p.fill([(19.0, 15.4), (25.0, 15.2), (24.8, 18.6), (19.4, 18.4)], S1, clip='face')
    p.fill([(29.4, 15.4), (33.0, 15.6), (32.8, 18.4), (29.6, 18.4)], S1, clip='face')
    p.fill([(26.8, 15.8), (28.4, 15.8), (30.4, 22.0), (30.6, 24.0), (26.0, 24.2), (26.4, 21.6)], S2, clip='face')
    p.fill([(28.4, 15.8), (29.2, 16.2), (31.0, 22.0), (30.8, 24.0), (29.2, 24.0)], S1, clip='face')
    p.fill([(25.6, 23.8), (30.8, 23.8), (30.2, 25.2), (26.2, 25.2)], S1, clip='face')
    # red knit cap: ribbed brim folded up, a rounded crown, lit on the near side
    cap = [(14.2, 14.6), (14.0, 8.6), (17.0, 4.6), (23.0, 2.4), (30.0, 2.8), (34.6, 6.0), (36.0, 11.0),
           (35.8, 14.0), (26.0, 12.6), (18.0, 13.6)]
    p.fill(cap, H1, tag='cap')
    p.fill([(14.4, 9.6), (17.0, 5.4), (22.6, 3.2), (25.0, 3.6), (19.6, 6.4), (16.4, 10.6)], H2, clip='cap')
    p.fill([(14.2, 11.0), (36.0, 10.0), (35.8, 14.0), (26.0, 12.6), (18.0, 13.6), (14.2, 14.6)], H0, clip='cap')
    for x in (17.0, 20.0, 23.0, 26.0, 29.0, 32.0):                              # ribs on the folded brim
        p.line([(x, 11.4), (x + 0.2, 13.4)], DEEP, 0.5, clip='cap')


TEO_EXPR = {     # near eye (19, 16), far eye (29, 16), brows row 15, mouth (22, 26)
    None: (['_kkkk_', 'kWDDWk', '_mmmm_'], ['kkkk', 'WDDk', '_mm_'], ['DDDD__'], ['DDD'],
           ['k______m', '_kWWhWk_', '__kkkk__']),
}


def teo_features(img, expr=None):
    near, far, brow, fbrow, mouth = TEO_EXPR[expr]
    for x in range(16, 36, 2):                                          # knit ribs on the folded brim
        for y in range(9, 14):
            if img[y][x] == EDIT_CHARS.index('a'):
                put(img, x, y, 'b')
    _clear(img, 22, 26, 8, 3)
    stamp(img, 19, 16, near)
    stamp(img, 29, 16, far)
    stamp(img, 19, 15, brow)
    stamp(img, 29, 15, fbrow)
    stamp(img, 22, 26, mouth)
    return img


def wren(p):
    """Wren: a young novice, a soft oval face, a small upturned nose, big bright eyes, an open friendly smile,
    a pale grey veil edged in teal over dark hair that shows at the brow."""
    veil = [(10.0, 40.0), (8.4, 30.0), (9.0, 18.0), (12.6, 7.6), (19.0, 3.0), (27.0, 2.6), (34.0, 5.6),
            (38.0, 13.0), (39.0, 28.0), (38.0, 36.0), (35.0, 40.0)]
    p.fill(veil, H1, tag='veil')
    p.fill([(9.6, 16.0), (12.6, 7.6), (19.0, 3.0), (22.0, 3.0), (16.0, 6.4), (12.0, 13.0)], H2, clip='veil')
    for pts in ([(14.0, 14.0), (12.4, 26.0), (12.0, 39.0)], [(36.0, 16.0), (36.6, 30.0)]):    # folds
        p.line(pts, H0, 0.7, clip='veil')
    p.fill([(34.0, 5.6), (38.0, 13.0), (39.0, 28.0), (37.0, 40.0), (35.0, 40.0), (35.4, 24.0), (35.0, 12.0)],
           H0, clip='veil')
    p.fill([(15.6, 10.4), (24.0, 7.6), (32.0, 8.6), (35.0, 13.0), (35.4, 26.0), (33.0, 34.0), (17.0, 34.0),
            (14.6, 22.0)], C0, clip='veil')                                      # shadow inside the veil
    p.line([(15.8, 10.4), (24.0, 7.8), (32.0, 8.8), (35.0, 13.0)], ACC, 0.7, clip='veil')   # teal edge
    face = [(17.6, 12.4), (24.0, 10.4), (30.6, 11.0), (33.4, 14.4), (33.8, 18.6), (33.2, 23.0), (32.0, 26.8),
            (29.4, 30.2), (25.6, 31.8), (22.0, 30.6), (19.2, 27.6), (17.8, 22.6), (17.2, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(19.2, 27.6), (22.0, 30.6), (25.6, 31.8), (29.4, 30.2), (28.6, 34.0), (22.6, 34.0)], S0, clip='neck')
    p.fill([(30.0, 14.0), (33.4, 14.4), (33.8, 18.6), (33.2, 23.0), (32.0, 26.8), (29.4, 30.2), (30.0, 25.0),
            (30.6, 19.0)], S1, clip='face')
    p.fill([(19.0, 15.8), (25.4, 15.6), (25.2, 18.8), (19.4, 18.8)], S1, clip='face')
    p.fill([(29.0, 15.8), (32.4, 16.0), (32.2, 18.6), (29.2, 18.6)], S1, clip='face')
    p.fill([(27.4, 16.6), (28.8, 16.6), (29.8, 21.6), (28.8, 22.8), (27.6, 21.8)], S1, clip='face')
    p.fill([(26.2, 22.6), (29.8, 22.4), (29.4, 23.6), (26.6, 23.6)], S1, clip='face')
    # dark hair at the brow under the veil
    p.fill([(16.6, 12.6), (21.0, 10.4), (27.0, 9.8), (32.0, 10.6), (33.6, 13.2), (29.0, 12.0), (24.0, 12.4),
            (20.0, 14.0), (17.4, 17.0)], DEEP, tag='fringe')


WREN_EXPR = {     # near eye (19, 16), far eye (29, 16), brows row 15, mouth (23, 26)
    None: (['_kkkkk', 'kWyyWk', 'kWykWk', '_kkkk_'], ['kkkk', 'Wyyk', 'Wykk', '_kk_'], ['______'], ['___'],
           ['k_____k', '_kWhWk_', '__kkk__']),
}


def wren_features(img, expr=None):
    near, far, brow, fbrow, mouth = WREN_EXPR[expr]
    _clear(img, 23, 26, 7, 3)
    stamp(img, 19, 15, near)
    stamp(img, 29, 15, far)
    stamp(img, 23, 26, mouth)
    return img


def ama(p):
    """Ama: a girl of ten, a round face with a small pointed chin, full cheeks, a tiny nose, very big eyes, a
    shy smile, black hair in a fringe under a short grey head-cloth tied at the nape."""
    cloth = [(11.6, 24.0), (11.0, 14.0), (14.6, 7.0), (21.0, 3.0), (28.0, 3.0), (34.0, 6.4), (37.0, 13.0),
             (37.0, 24.0), (34.4, 26.0), (34.6, 14.0), (28.0, 9.6), (20.0, 9.6), (15.0, 14.0), (14.6, 26.0)]
    p.fill([(11.6, 20.0), (14.4, 21.0), (13.0, 31.0), (10.0, 32.0), (9.0, 27.0)], C1, tag='tails')   # knot tails
    p.line([(11.8, 21.6), (10.4, 30.4)], C0, 0.6, clip='tails')
    p.fill(cloth, C1, tag='cloth')
    p.fill([(11.0, 14.0), (14.6, 7.0), (21.0, 3.0), (24.0, 3.0), (17.0, 7.0), (13.4, 14.0), (12.6, 24.0),
            (11.6, 24.0)], C2, clip='cloth')
    p.fill([(34.0, 6.4), (37.0, 13.0), (37.0, 24.0), (35.4, 25.0), (35.6, 13.0)], C0, clip='cloth')
    p.fill([(15.0, 16.4), (17.6, 15.8), (18.2, 22.6), (15.8, 22.4)], S2, tag='ear')
    p.fill([(15.6, 17.6), (17.2, 17.4), (17.4, 21.2), (16.2, 21.0)], S0, clip='ear')
    face = [(17.6, 12.6), (24.0, 10.6), (30.6, 11.2), (33.8, 14.6), (34.4, 19.0), (33.6, 23.6), (31.6, 27.4),
            (28.4, 30.0), (25.0, 30.8), (21.6, 29.4), (19.0, 26.4), (17.6, 22.0), (17.2, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(19.0, 26.4), (21.6, 29.4), (25.0, 30.8), (28.4, 30.0), (27.6, 33.6), (22.0, 33.6)], S0, clip='neck')
    p.fill([(30.4, 14.0), (33.8, 14.6), (34.4, 19.0), (33.6, 23.6), (31.6, 27.4), (28.4, 30.0), (30.0, 24.6),
            (30.8, 19.0)], S1, clip='face')
    p.fill([(27.6, 18.6), (28.8, 18.6), (29.6, 21.8), (27.4, 22.2)], S1, clip='face')       # tiny nose
    p.fill([(26.8, 21.8), (29.6, 21.6), (29.2, 22.8), (27.2, 22.8)], S1, clip='face')
    # black fringe under the cloth
    p.fill([(16.8, 13.6), (19.0, 9.6), (28.0, 9.4), (33.6, 12.4), (34.2, 15.0), (31.0, 13.0), (28.4, 14.4),
            (26.0, 12.6), (23.4, 14.6), (21.0, 12.8), (18.6, 15.6), (17.4, 18.0)], H1, tag='fringe')
    p.fill([(18.0, 12.6), (20.0, 10.4), (24.0, 10.0), (20.4, 12.0)], H2, clip='fringe')


AMA_EXPR = {     # near eye (19, 15), far eye (29, 15), mouth (23, 25)
    None: (['_kkkkk', 'kWDDWk', 'kDDkWk', '_kkkk_'], ['kkkk', 'WDDk', 'DDkk', '_kk_'], [], [],
           ['k___k', '_kkk_']),
}


def ama_features(img, expr=None):
    near, far, brow, fbrow, mouth = AMA_EXPR[expr]
    _clear(img, 22, 25, 7, 2)
    stamp(img, 19, 15, near)
    stamp(img, 29, 15, far)
    stamp(img, 23, 25, mouth)
    return img


class Scaled:
    """A Paint proxy that scales every point about (cx, cy): lets a painter enlarge a head without retyping it."""
    def __init__(self, p, k, cx=25.0, cy=20.0):
        self.p, self.k, self.cx, self.cy = p, k, cx, cy

    def _t(self, pts):
        return [(self.cx + (x - self.cx) * self.k, self.cy + (y - self.cy) * self.k) for x, y in pts]

    def fill(self, pts, *a, **kw):
        return self.p.fill(self._t(pts), *a, **kw)

    def line(self, pts, col, w, **kw):
        return self.p.line(self._t(pts), col, w * self.k, **kw)


def ambry(p):
    """Proctor Ambry: thirties, ambitious and cold, a strong square jaw, a straight nose, narrowed eyes, a thin
    one-sided smirk, black hair cut short at the temple, a black proctor's cap set square."""
    p = Scaled(p, 1.17, 25.0, 19.0)
    p.fill([(14.4, 13.0), (17.8, 12.6), (17.6, 19.0), (15.2, 19.6), (14.0, 16.0)], H1, tag='hair')
    p.fill([(13.8, 16.6), (16.8, 16.0), (17.4, 23.6), (14.8, 23.2), (13.6, 20.0)], S2, tag='ear')
    p.fill([(14.4, 17.8), (16.0, 17.6), (16.2, 21.8), (15.0, 21.6)], S0, clip='ear')
    face = [(16.8, 12.4), (24.0, 10.6), (31.0, 11.0), (34.0, 14.4), (34.4, 19.0), (33.6, 24.0), (32.4, 28.0),
            (29.6, 31.6), (25.6, 33.2), (21.6, 32.0), (19.0, 28.6), (17.6, 23.0), (17.0, 17.4)]
    p.fill(face, S2, tag='face')
    p.fill([(19.0, 28.6), (21.6, 32.0), (25.6, 33.2), (29.6, 31.6), (29.0, 35.6), (21.0, 35.6)], S0, clip='neck')
    p.fill([(30.6, 13.6), (34.0, 14.4), (34.4, 19.0), (33.6, 24.0), (32.4, 28.0), (29.6, 31.6), (30.6, 25.0),
            (31.4, 18.6)], S1, clip='face')
    p.fill([(18.4, 22.6), (21.0, 22.0), (20.8, 27.4), (19.0, 26.6)], S1, clip='face')       # hollow cheek
    p.fill([(19.0, 15.4), (25.4, 15.2), (25.2, 18.6), (19.4, 18.4)], S1, clip='face')
    p.fill([(29.4, 15.4), (33.0, 15.6), (32.8, 18.4), (29.6, 18.4)], S1, clip='face')
    p.fill([(27.4, 15.6), (29.0, 15.6), (30.6, 22.8), (29.4, 24.4), (28.0, 23.0)], S1, clip='face')
    p.fill([(26.4, 24.0), (30.4, 24.0), (30.0, 25.4), (26.8, 25.4)], S1, clip='face')
    cap = [(15.6, 13.4), (15.2, 5.6), (19.0, 3.0), (27.0, 2.4), (33.0, 3.6), (35.4, 6.4), (35.6, 11.0),
           (39.0, 12.6), (36.4, 14.0), (26.0, 12.8), (18.6, 13.8)]
    p.fill(cap, INK, tag='cap')
    p.fill([(16.2, 5.6), (19.4, 3.6), (27.0, 3.0), (32.6, 4.2), (27.0, 4.8), (19.6, 5.6), (16.6, 8.0)], H1,
           clip='cap')
    p.fill([(16.0, 9.4), (35.4, 9.0), (35.4, 10.6), (16.2, 11.2)], C1, clip='cap')         # crimson band
    p.line([(16.0, 9.6), (35.4, 9.2)], ACC, 0.5, clip='cap')                    # gold piping: rank


AMBRY_EXPR = {     # near eye (19, 16), far eye (29, 16), brows row 15, mouth (23, 27)
    None: (['_kkkkk', 'kkWaDk', '__mmm_'], ['kkk', 'aDk'], ['aaaa__', '____aa'], ['aaa'], ['_____k_', '_mkkk__']),
}


def ambry_features(img, expr=None):
    near, far, brow, fbrow, mouth = AMBRY_EXPR[expr]
    _clear(img, 22, 28, 8, 2)
    stamp(img, 18, 16, near)
    stamp(img, 29, 16, far)
    stamp(img, 18, 14, brow)
    stamp(img, 29, 15, fbrow)
    stamp(img, 23, 28, mouth)
    return img


def vash(p):
    """Captain Vash: thirties, a big bald dome, a heavy brow ridge, a broad flat nose, a black spade beard
    cut to a point, teeth bared in a grimace through it. A hard, angry naval officer."""
    p = Scaled(p, 1.05)
    p.fill([(13.4, 16.6), (16.4, 16.0), (17.0, 23.6), (14.4, 23.2), (13.2, 20.0)], S2, tag='ear')
    p.fill([(14.0, 17.8), (15.6, 17.6), (15.8, 21.8), (14.6, 21.6)], S0, clip='ear')
    face = [(16.0, 12.6), (18.4, 7.4), (24.0, 4.6), (30.6, 5.0), (34.6, 9.0), (35.6, 15.0), (35.0, 21.0),
            (33.6, 26.0), (30.0, 30.0), (24.0, 31.0), (19.6, 29.0), (17.0, 24.0), (16.2, 18.0)]
    p.fill(face, S2, tag='face')
    p.fill([(31.6, 8.4), (34.6, 9.0), (35.6, 15.0), (35.0, 21.0), (33.6, 26.0), (32.0, 20.0), (32.4, 13.0)],
           S1, clip='face')
    p.fill([(19.6, 6.6), (25.0, 5.2), (28.6, 5.8), (24.4, 7.8), (20.6, 9.4)], S3, clip='face')   # dome shine
    p.fill([(18.4, 12.6), (32.0, 12.0), (32.4, 13.6), (18.8, 14.6)], S1, clip='face')           # brow ridge shadow
    p.fill([(19.0, 11.2), (26.0, 10.6), (26.0, 12.0), (19.2, 12.6)], S3, clip='face')           # brow ridge light
    p.fill([(18.8, 14.6), (25.0, 14.2), (24.8, 17.6), (19.2, 17.6)], S1, clip='face')
    p.fill([(29.0, 14.4), (32.6, 14.6), (32.4, 17.4), (29.2, 17.4)], S1, clip='face')
    p.fill([(26.4, 15.4), (28.4, 15.4), (30.6, 21.0), (31.0, 23.4), (25.4, 23.6), (26.0, 21.0)], S2, clip='face')
    p.fill([(28.4, 15.4), (29.2, 15.8), (31.4, 21.0), (31.6, 23.4), (29.8, 23.4)], S1, clip='face')
    p.fill([(25.0, 22.8), (27.0, 22.6), (27.0, 24.0), (25.2, 24.0)], S0, clip='face')
    p.fill([(29.4, 22.8), (31.6, 22.8), (31.4, 24.0), (29.6, 24.0)], S0, clip='face')
    # spade beard: from the cheeks down to a point below the jaw, lit on the near side
    beard = [(16.4, 21.0), (18.4, 24.0), (21.0, 25.6), (24.0, 24.6), (29.0, 24.6), (32.4, 25.0), (34.6, 21.0),
             (35.0, 24.0), (33.0, 30.0), (29.0, 35.0), (25.6, 39.0), (22.0, 35.6), (18.0, 30.6)]
    p.fill(beard, H1, tag='beard')
    p.fill([(16.4, 21.0), (18.4, 24.0), (21.0, 25.6), (21.6, 30.0), (22.6, 35.6), (18.0, 30.6)], H2, clip='beard')
    p.fill([(32.4, 25.0), (34.6, 21.0), (35.0, 24.0), (33.0, 30.0), (29.0, 35.0), (25.6, 39.0), (28.0, 32.0)], H0,
           clip='beard')
    p.fill([(20.6, 24.4), (24.6, 23.6), (29.6, 23.8), (31.6, 25.6), (26.0, 25.0), (21.4, 26.0)], H1, tag='tache')


VASH_EXPR = {     # near eye (19, 15), far eye (29, 15), brows row 13, mouth (22, 26)
    None: (['kkkkkk', '_kWDkk', '__mm__'], ['kkk', 'Dkk'], ['aaa___', '___aaa'], ['aaa'],
           ['_________', '_kkkkkkk_', 'k_______k']),
}


def vash_features(img, expr=None):
    near, far, brow, fbrow, mouth = VASH_EXPR[expr]
    _clear(img, 22, 26, 9, 3, 'b')
    stamp(img, 19, 15, near)
    stamp(img, 29, 15, far)
    stamp(img, 19, 13, brow)
    stamp(img, 29, 13, fbrow)
    stamp(img, 22, 26, mouth)
    return img


def durrow(p):
    """Harbourmaster Durrow: fifties, tired and decent, a broad face with heavy cheeks, a large nose, sad
    drooping eyes, a short grey beard, a white-topped peaked cap with a black band, a gold badge and a peak."""
    p = Scaled(p, 1.15, 25.0, 19.0)
    p.fill([(13.4, 16.6), (16.4, 16.0), (17.0, 23.6), (14.4, 23.2), (13.2, 20.0)], S2, tag='ear')
    p.fill([(14.0, 17.8), (15.6, 17.6), (15.8, 21.8), (14.6, 21.6)], S0, clip='ear')
    p.fill([(14.4, 13.0), (17.6, 12.6), (17.0, 18.0), (15.0, 18.6)], H1, tag='temple')
    face = [(16.4, 12.0), (24.0, 10.4), (31.0, 10.8), (34.4, 14.0), (35.0, 19.0), (34.6, 24.0), (33.4, 28.4),
            (30.0, 32.0), (24.6, 33.4), (20.0, 32.0), (17.4, 28.6), (16.4, 22.0), (16.0, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(31.0, 13.0), (34.4, 14.0), (35.0, 19.0), (34.6, 24.0), (33.4, 28.4), (31.6, 24.0), (32.0, 18.0)],
           S1, clip='face')
    p.fill([(18.8, 15.4), (25.0, 15.2), (24.8, 18.6), (19.2, 18.4)], S1, clip='face')
    p.fill([(29.4, 15.4), (33.0, 15.6), (32.8, 18.4), (29.6, 18.4)], S1, clip='face')
    p.fill([(19.0, 19.0), (24.0, 19.0), (23.0, 20.0), (19.6, 20.0)], S1, clip='face')       # tired bags
    p.fill([(26.4, 15.6), (28.4, 15.6), (30.8, 21.8), (31.2, 24.0), (25.6, 24.2), (26.0, 21.4)], S2, clip='face')
    p.fill([(28.4, 15.6), (29.2, 16.0), (31.6, 21.8), (31.6, 24.0), (29.8, 24.0)], S1, clip='face')
    p.fill([(26.8, 21.0), (28.6, 20.8), (28.6, 22.4), (26.8, 22.4)], S3, clip='face')
    p.fill([(25.2, 23.6), (27.0, 23.4), (27.0, 24.6), (25.4, 24.6)], S0, clip='face')
    p.fill([(29.6, 23.6), (31.4, 23.6), (31.2, 24.6), (29.8, 24.6)], S0, clip='face')
    # short grey beard over the jaw, a moustache
    beard = [(16.4, 22.0), (18.4, 25.0), (21.0, 26.4), (24.0, 25.6), (29.0, 25.6), (32.4, 25.6), (34.6, 22.6),
             (34.6, 25.0), (33.4, 29.0), (30.0, 33.0), (24.6, 35.0), (19.6, 33.4), (17.0, 29.0)]
    p.fill(beard, H1, tag='beard')
    p.fill([(16.4, 22.0), (18.4, 25.0), (21.0, 26.4), (21.4, 31.0), (19.6, 33.4), (17.0, 29.0)], H2, clip='beard')
    p.fill([(32.4, 25.6), (34.6, 22.6), (34.6, 25.0), (33.4, 29.0), (30.0, 33.0), (24.6, 35.0), (28.0, 31.0)],
           H0, clip='beard')
    p.fill([(21.0, 25.0), (25.0, 24.4), (30.0, 24.6), (31.0, 26.0), (26.0, 25.6), (21.6, 26.4)], H1, tag='tache')
    # peaked cap: white crown, black band, gold badge, a dark peak over the brow
    p.fill([(14.4, 9.0), (16.0, 4.6), (22.0, 2.0), (30.0, 2.0), (35.6, 4.6), (36.6, 8.6), (25.0, 8.0)], C0,
           tag='crown')
    p.fill([(16.4, 5.0), (22.0, 2.6), (28.0, 2.6), (22.6, 4.4), (17.4, 7.0)], C1, clip='crown')
    p.fill([(14.6, 8.6), (36.6, 8.0), (36.6, 11.0), (15.0, 12.6)], INK, tag='band')
    p.fill([(23.4, 8.4), (26.0, 8.2), (26.0, 10.6), (23.6, 10.8)], ACC, clip='band')
    p.fill([(17.0, 12.0), (36.6, 10.6), (39.6, 12.6), (34.0, 14.0), (22.0, 14.2)], DEEP, tag='peak')


DURROW_EXPR = {     # near eye (19, 16), far eye (29, 16), brows row 14, mouth (23, 27)
    None: (['___kkk', '_kkDWk', '__mmm_'], ['kkk_', 'WDkk'], ['____aa', '_aaa__'], ['a__'], ['__kkkk_', '_k____k']),
}


def durrow_features(img, expr=None):
    near, far, brow, fbrow, mouth = DURROW_EXPR[expr]
    _clear(img, 22, 27, 8, 2, 'b')
    stamp(img, 19, 16, near)
    stamp(img, 29, 16, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 14, fbrow)
    stamp(img, 23, 27, mouth)
    return img


def wick(p):
    """Wick: a broad, weathered sailmaker in his fifties, a wide face, a big rounded nose, deep-set crinkled
    eyes, a full short grey-brown beard and moustache, thick dark-grey hair swept back, a knowing smirk."""
    p = Scaled(p, 1.05)
    p.fill([(13.0, 16.6), (16.0, 16.0), (16.6, 23.6), (14.0, 23.2), (12.8, 20.0)], S2, tag='ear')
    p.fill([(13.6, 17.8), (15.2, 17.6), (15.4, 21.8), (14.2, 21.6)], S0, clip='ear')
    face = [(15.8, 12.0), (24.0, 9.6), (31.4, 10.2), (35.0, 13.6), (35.8, 19.0), (35.2, 24.0), (33.8, 28.4),
            (30.4, 32.0), (24.6, 33.4), (19.6, 32.0), (16.8, 28.6), (15.8, 22.0), (15.4, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(31.6, 12.6), (35.0, 13.6), (35.8, 19.0), (35.2, 24.0), (33.8, 28.4), (32.0, 24.0), (32.4, 18.0)],
           S1, clip='face')
    p.fill([(18.4, 11.4), (26.0, 10.4), (26.4, 12.4), (19.0, 13.4)], S3, clip='face')
    p.fill([(18.6, 15.2), (25.0, 15.0), (24.8, 18.4), (19.0, 18.2)], S1, clip='face')
    p.fill([(29.4, 15.2), (33.4, 15.4), (33.2, 18.2), (29.6, 18.2)], S1, clip='face')
    p.fill([(26.0, 16.0), (28.4, 16.0), (31.0, 21.0), (31.6, 23.6), (28.6, 24.6), (25.4, 23.6), (25.8, 21.0)],
           S2, clip='face')                                                     # big rounded nose
    p.fill([(28.4, 16.0), (29.2, 16.4), (31.8, 21.0), (32.0, 23.6), (30.0, 24.4)], S1, clip='face')
    p.fill([(26.4, 20.8), (28.6, 20.6), (28.8, 22.4), (26.6, 22.6)], S3, clip='face')
    # beard and moustache: grey-brown, lit on the near cheek, strands in the darker tone
    beard = [(15.8, 21.0), (18.0, 24.4), (21.0, 26.0), (24.0, 25.6), (29.0, 25.6), (32.6, 25.6), (35.2, 22.0),
             (35.2, 25.0), (34.0, 29.0), (30.4, 33.4), (24.6, 35.6), (19.4, 34.0), (16.6, 29.0)]
    p.fill(beard, H1, tag='beard')
    p.fill([(15.8, 21.0), (18.0, 24.4), (21.0, 26.0), (21.4, 31.0), (19.4, 34.0), (16.6, 29.0)], H2, clip='beard')
    p.fill([(32.6, 25.6), (35.2, 22.0), (35.2, 25.0), (34.0, 29.0), (30.4, 33.4), (24.6, 35.6), (28.6, 31.4)],
           H0, clip='beard')
    for pts in ([(19.0, 27.0), (20.0, 32.0)], [(23.0, 29.6), (23.4, 34.0)], [(27.4, 29.6), (27.0, 34.0)]):
        p.line(pts, H0, 0.5, clip='beard')
    p.fill([(20.6, 25.0), (25.0, 24.2), (30.4, 24.4), (31.6, 26.4), (26.0, 25.8), (21.4, 26.6)], H1, tag='tache')
    p.fill([(20.6, 25.0), (25.0, 24.2), (24.4, 25.4), (21.0, 25.8)], H2, clip='tache')
    # thick hair swept back
    hair = [(14.2, 13.6), (15.6, 7.0), (21.0, 3.4), (28.0, 3.0), (34.0, 5.6), (36.4, 11.0), (35.4, 13.4),
            (31.4, 9.8), (25.0, 9.0), (19.0, 10.6), (16.4, 13.0), (15.6, 18.4)]
    p.fill(hair, H1, tag='hair')
    p.fill([(15.0, 11.0), (17.0, 6.6), (22.0, 4.0), (26.0, 4.0), (20.6, 6.6), (16.6, 11.0)], H2, clip='hair')
    p.fill([(31.4, 9.8), (25.0, 9.0), (19.0, 10.6), (21.0, 8.0), (28.0, 7.0), (35.4, 10.0)], H0, clip='hair')
    for pts in ([(18.0, 8.4), (25.0, 5.4), (31.0, 5.8)], [(17.0, 11.0), (22.0, 8.0)]):
        p.line(pts, H0, 0.5, clip='hair')


WICK_EXPR = {     # near eye (19, 16), far eye (29, 16), brows row 14, mouth (22, 27)
    None: (['_kkkkk', 'kWDDWk', '_mmmm_'], ['kkkk', 'WDDk', '_mm_'], ['aaaaaa'], ['aaaa'], ['_______k', '_kkkkkk_']),
}


def wick_features(img, expr=None):
    near, far, brow, fbrow, mouth = WICK_EXPR[expr]
    _clear(img, 22, 27, 9, 2, 'b')
    stamp(img, 19, 16, near)
    stamp(img, 29, 16, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 14, fbrow)
    stamp(img, 22, 26, mouth)
    put(img, 18, 17, 'm')                                               # crow's foot
    return img


def tobiah(p):
    """Tobiah: an old scholar-priest in his seventies, a high bald crown with white tufts at the sides, a long
    drooping nose, sorrowful heavy-lidded eyes, a short white beard, hollow temples."""
    p = Scaled(p, 1.14, 25.0, 18.0)
    p.fill([(13.4, 16.6), (16.4, 16.0), (17.0, 23.6), (14.4, 23.2), (13.2, 20.0)], S2, tag='ear')
    p.fill([(14.0, 17.8), (15.6, 17.6), (15.8, 21.8), (14.6, 21.6)], S0, clip='ear')
    face = [(16.2, 13.0), (18.2, 7.0), (24.0, 4.0), (30.4, 4.4), (34.4, 8.4), (35.4, 14.0), (35.0, 20.0),
            (34.0, 25.0), (31.0, 30.0), (25.0, 32.0), (20.0, 30.4), (17.4, 26.0), (16.4, 20.0)]
    p.fill(face, S2, tag='face')
    p.fill([(31.6, 8.0), (34.4, 8.4), (35.4, 14.0), (35.0, 20.0), (34.0, 25.0), (32.0, 20.0), (32.4, 13.0)],
           S1, clip='face')
    p.fill([(19.6, 6.6), (25.0, 5.0), (28.6, 5.6), (24.4, 7.6), (20.6, 9.0)], S3, clip='face')   # crown shine
    p.fill([(17.0, 11.0), (19.0, 10.6), (19.2, 15.0), (17.4, 15.4)], S1, clip='face')           # hollow temple
    p.line([(20.0, 10.0), (26.0, 9.4)], S1, 0.5, clip='face')                    # brow furrow
    p.fill([(18.4, 19.6), (21.0, 20.6), (25.0, 22.6), (24.0, 23.6), (19.6, 22.4), (17.8, 21.0)], S1, clip='face')
    p.fill([(19.6, 17.4), (24.6, 17.6), (24.0, 18.6), (20.0, 18.4)], S1, clip='face')       # eye bags
    p.fill([(19.0, 14.4), (25.0, 14.2), (24.8, 17.8), (19.4, 17.6)], S1, clip='face')
    p.fill([(29.4, 14.4), (33.0, 14.6), (32.8, 17.4), (29.6, 17.4)], S1, clip='face')
    p.fill([(26.6, 15.0), (28.4, 15.0), (31.2, 22.4), (30.6, 25.0), (28.0, 25.4), (27.4, 22.0)], S2, clip='face')
    p.fill([(28.4, 15.0), (29.2, 15.4), (31.8, 22.4), (31.2, 25.0), (29.8, 25.0)], S1, clip='face')
    p.line([(26.4, 15.4), (27.2, 21.4)], S3, 0.6, clip='face')
    p.fill([(26.4, 24.6), (28.6, 24.6), (28.4, 25.8), (26.6, 25.8)], S0, clip='face')
    # white tufts above the ears
    p.fill([(14.0, 15.0), (14.6, 10.6), (17.6, 9.0), (18.4, 13.0), (17.0, 17.0), (15.0, 18.0)], H1, tag='tuft')
    p.fill([(14.4, 12.0), (16.0, 10.0), (17.0, 11.6), (15.0, 14.0)], H2, clip='tuft')
    p.fill([(34.6, 10.0), (36.4, 12.6), (36.0, 17.0), (35.0, 15.0)], H0, tag='tuft2')
    # short white beard
    beard = [(17.4, 23.0), (19.4, 26.0), (22.0, 27.4), (25.0, 26.6), (29.6, 26.6), (32.6, 26.0), (34.4, 23.0),
             (34.0, 27.0), (31.6, 31.6), (26.0, 34.6), (21.0, 33.0), (18.0, 29.0)]
    p.fill(beard, H1, tag='beard')
    p.fill([(17.4, 23.0), (19.4, 26.0), (22.0, 27.4), (22.0, 31.6), (21.0, 33.0), (18.0, 29.0)], H2, clip='beard')
    p.fill([(32.6, 26.0), (34.4, 23.0), (34.0, 27.0), (31.6, 31.6), (26.0, 34.6), (29.0, 30.0)], H0, clip='beard')
    p.fill([(22.0, 26.4), (26.0, 25.8), (30.4, 26.0), (31.2, 27.4), (26.4, 27.0), (22.6, 27.6)], H1, tag='tache')
    p.fill([(23.6, 29.6), (28.4, 29.4), (27.0, 33.0), (25.0, 33.6)], H0, clip='beard')            # under-lip shade
    for x0 in (20.4, 30.4):                                                                      # beard strands
        p.line([(x0, 28.0), (x0 + 1.4, 32.0)], H0 if x0 > 25 else H1, 0.5, clip='beard')


TOBIAH_EXPR = {     # near eye (19, 15), far eye (29, 15), brows row 13, mouth (23, 28)
    None: (['___kkk', '_kkDWk', '__mmm_'], ['kkk_', 'WDkk'], ['____aa', '_aaa__'], ['a__'], ['__kkk__', '_k___k_']),
}


def tobiah_features(img, expr=None):
    near, far, brow, fbrow, mouth = TOBIAH_EXPR[expr]
    _clear(img, 22, 29, 8, 2, 'b')
    stamp(img, 18, 15, near)
    stamp(img, 29, 15, far)
    stamp(img, 18, 13, brow)
    stamp(img, 29, 13, fbrow)
    stamp(img, 23, 29, mouth)
    return img


def orme(p):
    """Captain Orme: thirties, a lean hard face, a long straight jaw shadowed with stubble, a scar across the far
    cheek, a straight nose, a cold smirk, dark brown hair under a peaked officer's cap with a gold badge."""
    p = Scaled(p, 1.16, 25.0, 19.0)
    p.fill([(13.8, 16.6), (16.8, 16.0), (17.4, 23.6), (14.8, 23.2), (13.6, 20.0)], S2, tag='ear')
    p.fill([(14.4, 17.8), (16.0, 17.6), (16.2, 21.8), (15.0, 21.6)], S0, clip='ear')
    p.fill([(14.6, 12.6), (17.8, 12.0), (17.6, 17.6), (15.4, 18.0)], H1, tag='temple')
    face = [(16.8, 12.0), (24.0, 10.4), (31.0, 10.8), (34.2, 14.0), (34.6, 19.0), (34.0, 24.0), (32.6, 28.4),
            (29.6, 32.0), (24.6, 33.6), (20.4, 32.2), (18.0, 28.6), (16.8, 22.0), (16.4, 17.0)]
    p.fill(face, S2, tag='face')
    p.fill([(18.0, 28.6), (20.4, 32.2), (24.6, 33.6), (29.6, 32.0), (29.0, 35.6), (20.0, 35.6)], S0, clip='neck')
    p.fill([(30.8, 13.0), (34.2, 14.0), (34.6, 19.0), (34.0, 24.0), (32.6, 28.4), (29.6, 32.0), (31.0, 25.0),
            (31.6, 18.0)], S1, clip='face')
    p.fill([(17.6, 22.6), (19.6, 22.0), (19.4, 28.0), (17.8, 27.0)], S1, clip='face')       # hollow cheek
    # stubble on the jaw and chin: one tone down, as a soft plane
    p.fill([(18.6, 25.0), (21.0, 26.6), (24.0, 26.6), (29.0, 26.2), (31.6, 25.6), (32.6, 28.4), (29.6, 32.0),
            (24.6, 33.6), (20.4, 32.2), (18.4, 28.6)], S1, clip='face')
    p.fill([(18.8, 15.4), (25.0, 15.2), (24.8, 18.6), (19.2, 18.4)], S1, clip='face')
    p.fill([(29.4, 15.4), (33.0, 15.6), (32.8, 18.4), (29.6, 18.4)], S1, clip='face')
    p.fill([(27.0, 15.6), (28.6, 15.6), (30.2, 22.6), (29.2, 24.0), (27.8, 22.6)], S1, clip='face')
    p.fill([(26.2, 23.6), (30.0, 23.6), (29.6, 25.0), (26.6, 25.0)], S1, clip='face')
    p.line([(31.4, 19.4), (33.6, 23.6)], S3, 0.6, clip='face')                  # scar on the far cheek
    # peaked cap: dark crown, black band, gold badge, peak
    p.fill([(15.0, 9.0), (16.6, 4.6), (22.0, 2.0), (30.0, 2.0), (35.0, 4.6), (36.0, 8.6), (25.0, 8.0)], C0,
           tag='crown')
    p.fill([(17.0, 5.0), (22.0, 2.6), (28.0, 2.6), (22.6, 4.4), (17.6, 7.0)], C1, clip='crown')
    p.fill([(15.0, 8.6), (36.0, 8.0), (36.0, 11.0), (15.4, 12.6)], INK, tag='band')
    p.fill([(23.4, 8.4), (26.0, 8.2), (26.0, 10.6), (23.6, 10.8)], ACC, clip='band')
    p.fill([(17.4, 12.0), (36.0, 10.6), (39.0, 12.6), (33.6, 14.0), (22.0, 14.2)], DEEP, tag='peak')


ORME_EXPR = {     # near eye (19, 16), far eye (29, 16), brows row 14, mouth (23, 28)
    None: (['kkkkkk', 'kWDDkk', '_mmmm_'], ['kkk', 'DDk'], ['aaaaa_', '_____a'], ['aa_'], ['______k', '_skkkk_']),
}


def orme_features(img, expr=None):
    near, far, brow, fbrow, mouth = ORME_EXPR[expr]
    _clear(img, 22, 28, 8, 2, 'm')
    stamp(img, 19, 16, near)
    stamp(img, 29, 16, far)
    stamp(img, 19, 14, brow)
    stamp(img, 29, 15, fbrow)
    stamp(img, 23, 28, mouth)
    return img


# Faces whose shipped map (hand_faces.MAPS) comes from a repaint here: their expressions are re-stamped
# on that map by the painter's features function, not merged from the shared generator.
DONE = {'ama', 'ambry', 'brannock', 'corvane', 'durrow', 'fenwick', 'hannah', 'hob', 'ilse', 'mira', 'orla', 'orme', 'pell', 'rhee', 'sallow', 'solenne', 'tamsin', 'teo', 'tidewife', 'vash', 'wick', 'wren'}


def express(key, base, expr):
    img = [r[:] for r in base]
    PAINTERS[key][1](img, expr)
    return img



# Sallow r17: a hand repaint (hand_faces.MAPS, won 3-0 over the skull face). Its expressions stamp on that map:
# near eye lid row 17 x 19-23, far eye x 28-30, brows row 16, mouth row 27 x 23-26.
SALLOW_HAND = {   # r19 redraw: near eye rows 17-19 x 21-25, far x 29-31, brows row 16, mouth row 28 x 25-28
    'happy': [(22, 19, ['hhh']), (24, 27, ['k____k']), (25, 28, ['kkkk']), (24, 29, ['l____l'])],
    'sad': [(24, 15, ['a']), (24, 16, ['l']), (28, 15, ['a']), (28, 16, ['l']), (23, 30, ['k______k'])],
    'angry': [(21, 15, ['aa']), (23, 16, ['aa']), (28, 16, ['a']), (29, 15, ['aa']), (24, 28, ['kDDDDk'])],
    'surprised': [(21, 14, ['aaaa']), (21, 15, ['llll']), (21, 16, ['llll']), (28, 14, ['aaa']), (28, 15, ['lll']),
                  (28, 16, ['lll']), (25, 27, ['_kk']), (25, 28, ['kDDk']), (25, 29, ['_kk']), (24, 29, ['l____l'])],
}


# Solenne r19: redrawn head (three-quarter, chin lifted, clear eyes inside the lenses, a warm smile; won 3-0).
# Lenses x 19-24 and 27-30 rows 15-19, brows row 14, mouth row 26 x 24-27 with its corners at (23|28, 25).
SOLENNE_HAND = {
    'happy': [(20, 20, ['hh']), (23, 25, ['k____k']), (24, 26, ['kDDk']), (25, 27, ['kk'])],
    'sad': [(22, 13, ['a']), (22, 14, ['l']), (28, 13, ['a']), (28, 14, ['l']), (23, 25, ['l____l']),
            (24, 26, ['lkkl']), (23, 27, ['k____k'])],
    'angry': [(20, 13, ['a']), (21, 14, ['aa']), (28, 14, ['a']), (29, 13, ['a']), (23, 25, ['l____l']),
              (23, 26, ['kkkkkk']), (23, 27, ['k____k'])],
    'surprised': [(20, 12, ['aaa']), (20, 13, ['lll']), (20, 14, ['lll']), (28, 12, ['aa']), (28, 13, ['ll']),
                  (28, 14, ['ll']), (23, 25, ['l____l']), (24, 26, ['lkkl']), (24, 27, ['kDDk']), (25, 28, ['kk'])],
}


# Pell r19: redrawn head (three-quarter, chin up, windswept hair, an open grin; won 3-0). Near eye rows 16-18
# x 20-24, far x 29-31, brows row 15, grin rows 24-27 x 23-30 (cleared first where the mouth changes).
_PELL_CLEAR = [(22, 24, ['llllllllll']), (22, 25, ['llllllllll']), (22, 26, ['llllllllll']), (22, 27, ['llllllllll'])]
PELL_HAND = {
    'happy': _PELL_CLEAR + [(21, 18, ['hhh']), (20, 14, ['aaaa']), (20, 15, ['llll']), (22, 24, ['kk______kk']),
                            (23, 25, ['kWWWWWWk']), (24, 26, ['kDDDDk']), (25, 27, ['kkkk'])],
    'sad': _PELL_CLEAR + [(23, 14, ['a']), (23, 15, ['l']), (29, 14, ['a']), (29, 15, ['l']), (25, 25, ['kkkk']),
                          (24, 26, ['k____k'])],
    'angry': _PELL_CLEAR + [(20, 14, ['aa']), (20, 15, ['llaa']), (29, 15, ['a']), (30, 14, ['aa']), (30, 15, ['l']),
                            (24, 25, ['kDDDDk']), (24, 26, ['k____k'])],
    'surprised': _PELL_CLEAR + [(20, 13, ['aaaa']), (20, 14, ['llll']), (20, 15, ['llll']), (29, 13, ['aaa']),
                                (29, 14, ['lll']), (29, 15, ['lll']), (26, 24, ['kk']), (25, 25, ['kDDk']),
                                (26, 26, ['kk'])],
}


# Tamsin r18: redrawn head (frontal, side-swept lock, high bun, a wry half-smile; won 3-0). Near eye rows 16-18
# x 18-22, far x 26-30, brows rows 14-15, mouth row 26 x 21-24 with the lifted corner at (25, 25).
TAMSIN_HAND = {
    'happy': [(19, 18, ['hhh']), (27, 18, ['hh']), (20, 24, ['k____k']), (20, 25, ['k____k']), (21, 26, ['kkkk']),
              (22, 27, ['ll'])],
    'sad': [(18, 15, ['aall']), (20, 14, ['aa']), (26, 13, ['aa']), (26, 14, ['llaa']), (25, 25, ['l']), (21, 26, ['lkkl']), (20, 27, ['_k__k'])],
    'angry': [(18, 14, ['aa']), (18, 15, ['__aa']), (21, 16, ['k']), (26, 14, ['llaa']), (26, 15, ['aa']),
              (26, 16, ['k']), (25, 25, ['l']), (20, 26, ['kDDDDk']), (20, 27, ['k____k'])],
    'surprised': [(18, 13, ['aaaa']), (18, 14, ['llll']), (18, 15, ['llll']), (26, 12, ['aaaa']), (26, 13, ['llll']),
                  (26, 14, ['llll']), (26, 15, ['ll']), (18, 18, ['_kkk']), (26, 18, ['kkk']), (25, 25, ['l']),
                  (21, 25, ['_kk_']), (21, 26, ['kDDk']), (21, 27, ['_kk_'])],
}


def _hand_features(table):
    def features(img, expr=None):
        for x, y, rows in table.get(expr, ()):
            stamp(img, x, y, rows)
        return img
    return features


# Mira r21 (reviewer: shipped face read older, stubble-like chin shadow): a younger hand map, its expressions
MIRA_HAND = {   # r21 redraw: near eye rows 16-19 x 17-23, far x 27-30, brows row 15, mouth row 27 x 23-27
    'happy': [(19, 14, ['bbbb']), (19, 15, ['llll']), (28, 14, ['bbb']), (28, 15, ['lll']), (17, 20, ['_hhh']),
              (23, 26, ['k___k']), (23, 27, ['lkkkl']), (24, 28, ['ll'])],
    'sad': [(21, 14, ['aa']), (19, 15, ['aall']), (28, 14, ['a']), (28, 15, ['laa']), (27, 26, ['l']),
            (23, 27, ['lkkkl']), (23, 28, ['k___k'])],
    'angry': [(18, 14, ['aa']), (18, 15, ['llaaa']), (21, 16, ['aa']), (24, 15, ['m']), (30, 14, ['a']),
              (28, 15, ['aal']), (27, 16, ['a']), (19, 17, ['k']), (30, 17, ['k']), (27, 26, ['l']),
              (22, 27, ['mkkkkkm']), (24, 28, ['ll'])],
    'surprised': [(20, 13, ['bbbb']), (19, 14, ['llll']), (19, 15, ['llll']), (28, 13, ['bbb']), (28, 14, ['lll']),
                  (28, 15, ['lll']), (18, 20, ['kkkkk']), (27, 20, ['kkk']), (27, 26, ['l']),
                  (23, 26, ['_kkk_']), (23, 27, ['kDDDk']), (23, 28, ['_kkk_'])],
}
mira_hand_features = _hand_features(MIRA_HAND)

sallow_hand_features = _hand_features(SALLOW_HAND)
solenne_hand_features = _hand_features(SOLENNE_HAND)
pell_hand_features = _hand_features(PELL_HAND)
tamsin_hand_features = _hand_features(TAMSIN_HAND)

PAINTERS = {'corvane': (corvane, corvane_features), 'orme': (orme, orme_features), 'tobiah': (tobiah, tobiah_features), 'wick': (wick, wick_features), 'durrow': (durrow, durrow_features), 'vash': (vash, vash_features), 'ambry': (ambry, ambry_features), 'ama': (ama, ama_features), 'wren': (wren, wren_features), 'teo': (teo, teo_features), 'fenwick': (fenwick, fenwick_features), 'brannock': (brannock, brannock_features), 'hannah': (hannah, hannah_features), 'tidewife': (tidewife, tidewife_features), 'ilse': (ilse, ilse_features), 'rhee': (rhee, rhee_features), 'sallow': (sallow3d, sallow_hand_features), 'solenne': (solenne, solenne_features), 'hob': (hob, hob_features), 'orla': (orla, orla_features), 'mira': (mira, mira_features), 'pell': (pell, pell_features), 'tamsin': (tamsin, tamsin_features)}


# Skull pass (r15): a face's own painter, then its skin re-shaded from the lit skull (skull.py) fitted to its
# painted eyes, with mostly frontal light (one shadow plane; the darkest level only S1) and a hand nose: a lit
# bridge stroke, a shaded underside and a dark nostril. Shipped where it won its blind A/B.
SKULL_EYES = {'solenne': ((20, 17), (29, 17)), 'rhee': ((19, 15), (29, 15)), 'brannock': ((19, 15), (29, 15)),
              'fenwick': ((20, 17), (29, 17)), 'vash': ((19, 15), (29, 15)), 'tobiah': ((19, 15), (29, 15)),
              'orme': ((19, 16), (29, 16)), 'ama': ((19, 15), (29, 15)), 'ambry': ((19, 16), (29, 16)),
              'corvane': ((20, 17), (29, 17)), 'durrow': ((19, 16), (29, 16)), 'hannah': ((19, 16), (29, 16)),
              'hob': ((19, 15), (29, 15)), 'orla': ((19, 16), (29, 16)), 'pell': ((19, 17), (29, 17)),
              'tamsin': ((19, 16), (29, 16)), 'teo': ((19, 16), (29, 16)), 'tidewife': ((19, 16), (29, 16)),
              'wick': ((19, 16), (29, 16)), 'wren': ((19, 16), (29, 16))}


def skull_over(key, paint, yaw=16, pitch=6, cuts=(0.5, 0.72, 0.97), extra=None):
    face = C.CAST[key]['face']
    (nx, ny), (fx, fy) = SKULL_EYES[key]
    v = SK.fit(face, (nx + 2, ny + 1), (fx + 1, fy + 1), yaw, pitch)

    def painter(p):
        paint(p)
        SK.relight(p, face, tag='face', levels_to=(S1, S2, S2, S3), light=SK.FRONT, cuts=cuts, clean=3, **v)
        P = SK.project(face, **v)
        tx, ty = P['nose_tip']
        bx, by = P['bridge']
        p.line([(bx - 0.4, by + 0.6), (tx - 1.0, ty - 0.8)], S3, 0.7, clip='face')
        p.fill([(tx - 1.6, ty + 0.2), (tx + 0.8, ty - 0.2), (tx + 0.6, ty + 1.2), (tx - 1.4, ty + 1.4)], S1, clip='face')
        p.fill([(tx - 0.8, ty + 0.7), (tx + 0.2, ty + 0.6), (tx, ty + 1.4), (tx - 0.8, ty + 1.4)], S0, clip='face')
        if extra:
            extra(p)
    return painter


for _k in ('rhee', 'fenwick', 'brannock', 'orme', 'solenne', 'tidewife'):     # won 3-0, 3-0, 2-1, 3-0, 3-0, 3-0
    PAINTERS[_k] = (skull_over(_k, PAINTERS[_k][0]), PAINTERS[_k][1])
# r18 hand-drawn heads: their expressions stamp from their own tables
PAINTERS['tamsin'] = (PAINTERS['tamsin'][0], tamsin_hand_features)
PAINTERS['solenne'] = (PAINTERS['solenne'][0], solenne_hand_features)
PAINTERS['pell'] = (PAINTERS['pell'][0], pell_hand_features)
PAINTERS['mira'] = (PAINTERS['mira'][0], mira_hand_features)


OVERRIDES = {'hannah': dict(shawl=False)}     # CAST extras a repaint replaces or drops


def build(key, expr=None):
    """cast_construct.build_face with this face's own head painter in place of the shared head(),
    so the body, collar and rank extras stay as specified in CAST."""
    spec = C.CAST[key]
    paint, feats = PAINTERS[key]
    saved = C.head, C.stamp_features, C.backhair
    try:
        C.head = lambda v, p, s: paint(p)
        C.stamp_features = lambda *a, **k: None
        C.backhair = lambda *a, **k: None
        img, v, p = C.build_face(key, dict(spec, spectacles=False, **OVERRIDES.get(key, {})), expr)   # painters draw their own
    finally:
        C.head, C.stamp_features, C.backhair = saved
    feats(img, expr)
    return C.frame(img), p


if __name__ == '__main__':
    key = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/rp'
    os.makedirs(out, exist_ok=True)
    img, p = build(key)
    pal = C.CAST[key]['pal']
    C.to_rgb(C.rims(C.cloth_folds([r[:] for r in img])), pal, 8).save(os.path.join(out, key + '_8x.png'))
    big = p.im.copy()
    cols = [(0, 0, 0)] + [C.hexrgb(c) for c in pal]
    big.putpalette([c for rgb in cols for c in rgb])
    big.convert('RGB').save(os.path.join(out, key + '_hi.png'))
    open(os.path.join(out, key + '.txt'), 'w').write(C.dump(img) + '\n')
