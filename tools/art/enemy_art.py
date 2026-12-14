"""Battle enemy designs, built with the sculpt renderer.

Each archetype is a function (variant palette dict) -> Sculpt. Enemies refer to
'archetype:variant' in tools/data/enemies.py. All enemies face right (toward
the party, who stand on the right side of the battlefield).
"""

import math
import random
import zlib

from sculpt import Sculpt

OUT = '#180c18'


def V(**kw):
    return kw


# ---------------------------------------------------------------------------
# crabs
# ---------------------------------------------------------------------------
CRAB = {
    'red':   V(shell='#c0482a', belly='#e8c890'),
    'sand':  V(shell='#c89a58', belly='#f0e0b0'),
    'magma': V(shell='#383038', belly='#f07020', glow='#f8c040'),
    'abyss': V(shell='#3a4878', belly='#90a8c8', glow='#80f0e0'),
}


def crab(v, scale=1.0, big=False):
    w, h = (56, 40) if not big else (96, 72)
    k = scale if not big else 1.75
    mats = [v['shell'], v['belly']]
    extras = [('white', '#f8f8f0')]
    if 'glow' in v:
        extras.append(('glow', v['glow']))
    s = Sculpt(w, h, mats, extras=extras, outline=OUT)
    cx, cy = w / 2, h * 0.6
    for side in (1, -1):
        for i in range(3):
            x0 = cx + side * (6 + i * 4) * k
            y0 = cy + (1 + i) * k
            s.limb([(x0, y0), (x0 + side * 7 * k, y0 - 4 * k + i * k),
                    (x0 + side * 11 * k, y0 + 8 * k)], 2.1 * k, 1.0 * k, mat=0, z=-8)
    s.ball(cx, cy, 15 * k, 9.5 * k, mat=0, z=0)
    s.ball(cx, cy + 5 * k, 10 * k, 4 * k, mat=1, z=-3)
    for side in (1, -1):
        bx = cx + side * 15 * k
        s.limb([(cx + side * 9 * k, cy - 2 * k), (bx, cy - 9 * k)], 2.6 * k, 2.4 * k, mat=0, z=3)
        s.ball(bx + side * 2 * k, cy - 14 * k, 6.5 * k, 5 * k, mat=0, z=5, rot=side * 25)
        s.ball(bx + side * 6 * k, cy - 18 * k, 3 * k, 2.6 * k, mat=0, z=6, rot=side * 25)
    s.cap(cx - 4 * k, cy - 7 * k, cx - 5 * k, cy - 13 * k, 1.2 * k, mat=0, z=7)
    s.cap(cx + 4 * k, cy - 7 * k, cx + 5 * k, cy - 13 * k, 1.2 * k, mat=0, z=7)
    e = int(2 * k)
    s.eye(int(cx - 5 * k - e / 2), int(cy - 15 * k), 1 if not big else 2, glint='white')
    s.eye(int(cx + 5 * k - e / 2), int(cy - 15 * k), 1 if not big else 2, glint='white')
    if 'glow' in v:
        for i in range(-2, 3):
            s.dot(int(cx + i * 4 * k), int(cy - 2 * k + abs(i) * k), 'glow')
    return s


CRAB_BOSS = {'gold': V(shell='#d89830', belly='#f0e0b0', shell2='#8a6a5a')}


def crab_boss(v):
    """The Hermit King: a giant hermit crab in a barnacled spiral shell."""
    s = Sculpt(104, 88, [v['shell'], v['shell2'], v['belly']],
               extras=[('white', '#f8f8f0'), ('red', '#e03020')], outline=OUT)
    # spiral shell behind
    s.ball(40, 40, 30, 28, mat=1, z=-10)
    s.ball(34, 30, 18, 16, mat=1, z=-2)
    s.ball(30, 24, 9, 8, mat=1, z=6)
    for i, (x, y) in enumerate([(56, 22), (60, 46), (22, 56), (18, 38), (44, 62)]):
        s.ball(x, y, 4, 3.5, mat=2, z=8 + i)
    # legs
    for i in range(3):
        x0 = 56 + i * 8
        s.limb([(x0, 60), (x0 + 6, 70), (x0 + 3, 84)], 3.5, 1.8, mat=0, z=-6)
    # body / head
    s.ball(70, 56, 16, 12, mat=0, z=4)
    s.cap(70, 46, 74, 34, 1.8, mat=0, z=10)
    s.cap(78, 46, 84, 35, 1.8, mat=0, z=10)
    # big claw
    s.limb([(78, 58), (88, 50)], 5, 5, mat=0, z=12)
    s.ball(92, 40, 11, 9, mat=0, z=14, rot=-30)
    s.ball(97, 30, 5, 4.5, mat=0, z=15, rot=-30)
    # small claw
    s.limb([(64, 64), (76, 72)], 3.5, 3.5, mat=0, z=11)
    s.ball(82, 74, 6, 4.5, mat=0, z=12)
    s.eye(72, 31, 2, glint='white', pupil='red')
    s.eye(82, 32, 2, glint='white', pupil='red')
    return s


# ---------------------------------------------------------------------------
# birds
# ---------------------------------------------------------------------------
GULL = {
    'white': V(body='#e8e8f0', wing='#7888a0', beak='#e8a030'),
    'brown': V(body='#a88060', wing='#584038', beak='#d8b040'),
    'storm': V(body='#5868a0', wing='#283058', beak='#f8e040', glow='#f8f080'),
}


def gull(v):
    extras = [('white', '#ffffff')]
    if 'glow' in v:
        extras.append(('glow', v['glow']))
    s = Sculpt(48, 40, [v['body'], v['wing'], v['beak']], extras=extras, outline=OUT)
    s.poly([(22, 18), (2, 4), (5, 14), (13, 22)], mat=1, z=-4, bulge=3)
    s.poly([(26, 18), (46, 2), (43, 13), (33, 22)], mat=1, z=-4, bulge=3)
    s.poly([(18, 26), (10, 32), (17, 31)], mat=1, z=-6, bulge=2)
    s.ball(24, 23, 9, 7, mat=0)
    s.ball(28, 13, 5.5, 5, mat=0, z=3)
    s.poly([(32, 12), (40, 14), (32, 16)], mat=2, z=8, bulge=1)
    s.cap(22, 29, 21, 36, 1, 1, mat=2, z=-1)
    s.cap(27, 29, 28, 36, 1, 1, mat=2, z=-1)
    s.eye(29, 10, 1)
    if 'glow' in v:
        s.line(6, 8, 12, 14, 'glow')
        s.line(42, 6, 37, 12, 'glow')
    return s


HARPY = {'storm': V(body='#a8b8d8', feather='#384878', skin='#d8b8a0', hair='#e8e8f8')}


def harpy(v):
    s = Sculpt(56, 56, [v['feather'], v['skin'], v['hair']], extras=[('white', '#ffffff'), ('eye', '#f8e040')], outline=OUT)
    s.poly([(26, 20), (2, 4), (4, 20), (14, 30)], mat=0, z=-4, bulge=4)
    s.poly([(30, 20), (54, 2), (52, 18), (40, 30)], mat=0, z=-4, bulge=4)
    s.ball(28, 30, 7, 10, mat=1, z=0)
    s.ball(28, 42, 7, 6, mat=0, z=1)
    s.limb([(25, 46), (23, 52), (20, 54)], 2, 1.2, mat=1, z=0)
    s.limb([(31, 46), (33, 52), (36, 54)], 2, 1.2, mat=1, z=0)
    s.ball(28, 15, 6, 6, mat=1, z=4)
    s.poly([(20, 10), (28, 6), (37, 12), (36, 22), (22, 20)], mat=2, z=2, bulge=3)
    s.glow_eye(29, 14, 'eye')
    s.glow_eye(33, 14, 'eye')
    return s


OWL = {'brass': V(body='#c09048', dark='#6a4a30', lens='#80e0f0')}


def owl(v):
    s = Sculpt(48, 52, [v['body'], v['dark']], extras=[('lens', v['lens']), ('white', '#f8fff8')], outline=OUT)
    s.poly([(10, 22), (2, 40), (12, 44)], mat=1, z=-2, bulge=2)
    s.poly([(38, 22), (46, 40), (36, 44)], mat=1, z=-2, bulge=2)
    s.ball(24, 32, 13, 15, mat=0)
    s.ball(24, 16, 12, 10, mat=0, z=4)
    s.poly([(13, 9), (15, 2), (19, 8)], mat=1, z=8, bulge=1)
    s.poly([(35, 9), (33, 2), (29, 8)], mat=1, z=8, bulge=1)
    for y in range(26, 44, 5):
        s.line(16, y, 32, y, (0, 0))
    s.ball(18, 16, 5, 5, mat=1, z=9)
    s.ball(30, 16, 5, 5, mat=1, z=9)
    s.disc(18, 16, 3, 'lens')
    s.disc(30, 16, 3, 'lens')
    s.dot(17, 15, 'white')
    s.dot(29, 15, 'white')
    s.poly([(22, 20), (26, 20), (24, 25)], mat=1, z=10, bulge=1)
    s.cap(19, 46, 18, 51, 1.2, mat=1)
    s.cap(29, 46, 30, 51, 1.2, mat=1)
    return s


ROC_BOSS = {'storm': V(body='#40508a', wing='#1c2448', beak='#f0c040', glow='#f8f8a0')}


def roc_boss(v):
    s = Sculpt(112, 88, [v['body'], v['wing'], v['beak']],
               extras=[('white', '#ffffff'), ('glow', v['glow'])], outline=OUT)
    s.poly([(52, 36), (2, 2), (6, 22), (16, 34), (8, 44), (30, 50)], mat=1, z=-6, bulge=6)
    s.poly([(60, 36), (110, 0), (106, 20), (96, 32), (104, 42), (82, 50)], mat=1, z=-6, bulge=6)
    s.ball(56, 50, 18, 16, mat=0)
    s.poly([(44, 60), (30, 80), (46, 74), (56, 86), (62, 70)], mat=1, z=-4, bulge=4)
    s.ball(62, 28, 11, 10, mat=0, z=6)
    s.poly([(70, 24), (88, 30), (70, 34)], mat=2, z=12, bulge=2)
    s.limb([(50, 64), (48, 76), (44, 82)], 3, 2, mat=2, z=-2)
    s.limb([(62, 64), (64, 76), (68, 82)], 3, 2, mat=2, z=-2)
    s.glow_eye(64, 24, 'glow')
    for (x0, y0, x1, y1) in [(10, 8, 22, 22), (100, 6, 90, 20), (24, 40, 34, 44)]:
        s.line(x0, y0, x1, y1, 'glow')
    return s


# ---------------------------------------------------------------------------
# blobs, jellies, wisps
# ---------------------------------------------------------------------------
SLIME = {
    'green': V(body='#58b048', core='#c8f088'),
    'sand':  V(body='#c8a050', core='#f8e8a8'),
    'ink':   V(body='#303058', core='#7070b0'),
    'void':  V(body='#201830', core='#5838a0', glow='#f0e8ff'),
}


def slime(v):
    extras = [('white', '#ffffff')]
    s = Sculpt(40, 32, [v['body'], v['core']], extras=extras, outline=OUT, ambient=0.3)
    s.ball(20, 22, 16, 10, mat=0, flat=1.4)
    s.ball(20, 15, 10, 9, mat=0, z=1)
    s.ball(15, 13, 3, 3, mat=1, z=8)
    s.eye(16, 19, 2, glint='white')
    s.eye(24, 19, 2, glint='white')
    s.line(18, 25, 23, 25, 'outline')
    return s


JELLY = {
    'blue':   V(body='#58a0e0', frill='#c0e8ff', glow='#f8f080'),
    'violet': V(body='#9058c0', frill='#e0b8f8', glow='#80f8c8'),
    'yellow': V(body='#e0c030', frill='#fff8c0', glow='#ffffff'),
}


def jelly(v):
    s = Sculpt(40, 52, [v['body'], v['frill']], extras=[('white', '#ffffff'), ('glow', v['glow'])],
               outline=OUT, ambient=0.35)
    for i, x in enumerate((11, 16, 21, 26, 30)):
        d = 3 if i % 2 else -3
        s.limb([(x, 22), (x + d, 32), (x - d, 42), (x, 50)], 1.8, 0.7, mat=1, z=-4)
    s.ball(20, 18, 15, 12, mat=0)
    s.ball(20, 25, 12, 4, mat=1, z=2)
    s.glow_eye(14, 16, 'glow')
    s.glow_eye(24, 16, 'glow')
    return s


WISP = {
    'ice':   V(core='#a0d8f8', flame='#4878c8', glow='#ffffff'),
    'prism': V(core='#f8c8f0', flame='#8868d0', glow='#ffffff'),
    'clock': V(core='#f0d878', flame='#806040', glow='#ffffff'),
}


def wisp(v):
    s = Sculpt(40, 48, [v['flame'], v['core']], extras=[('glow', v['glow'])], outline=OUT, ambient=0.45)
    s.poly([(20, 2), (30, 18), (34, 30), (28, 42), (12, 42), (6, 30), (10, 18)], mat=0, z=-2, bulge=5)
    s.poly([(26, 6), (32, 12), (30, 20)], mat=0, z=-1, bulge=2)
    s.ball(20, 30, 9, 10, mat=1, z=4)
    s.glow_eye(15, 28, 'glow')
    s.glow_eye(23, 28, 'glow')
    return s


# ---------------------------------------------------------------------------
# bats, moths
# ---------------------------------------------------------------------------
BAT = {'brown': V(body='#6a4a48', wing='#3a2838', ear='#c08080')}


def bat(v):
    s = Sculpt(48, 32, [v['body'], v['wing'], v['ear']], extras=[('eye', '#f8e040')], outline=OUT)
    s.poly([(22, 14), (2, 6), (6, 12), (2, 18), (10, 18), (8, 24), (18, 20)], mat=1, z=-2, bulge=3)
    s.poly([(26, 14), (46, 6), (42, 12), (46, 18), (38, 18), (40, 24), (30, 20)], mat=1, z=-2, bulge=3)
    s.ball(24, 16, 7, 8, mat=0)
    s.poly([(18, 10), (17, 3), (22, 9)], mat=2, z=3, bulge=1)
    s.poly([(30, 10), (31, 3), (26, 9)], mat=2, z=3, bulge=1)
    s.glow_eye(21, 13, 'eye')
    s.glow_eye(26, 13, 'eye')
    s.dot(23, 19, 'eye')
    s.dot(26, 19, 'eye')
    return s


MOTH = {'paper': V(body='#c8b898', wing='#f0e8d0', ink='#403848')}


def moth(v):
    s = Sculpt(52, 44, [v['wing'], v['body']], extras=[('ink', v['ink']), ('eye', '#e03030')], outline=OUT)
    s.poly([(24, 20), (2, 2), (4, 18), (10, 24)], mat=0, z=-2, bulge=3)
    s.poly([(28, 20), (50, 2), (48, 18), (42, 24)], mat=0, z=-2, bulge=3)
    s.poly([(24, 24), (6, 30), (12, 40), (22, 32)], mat=0, z=-3, bulge=3)
    s.poly([(28, 24), (46, 30), (40, 40), (30, 32)], mat=0, z=-3, bulge=3)
    for x0, x1 in ((8, 18), (34, 44)):
        for y in (8, 12, 16):
            s.line(x0 + (y - 8) // 2, y, x1 - (y - 8) // 2, y + 2, 'ink')
    s.ball(26, 24, 4, 11, mat=1, z=2)
    s.ball(26, 12, 4, 4, mat=1, z=4)
    s.line(25, 9, 20, 3, 'ink')
    s.line(27, 9, 32, 3, 'ink')
    s.dot(25, 11, 'eye')
    s.dot(28, 11, 'eye')
    return s


# ---------------------------------------------------------------------------
# sea creatures
# ---------------------------------------------------------------------------
EEL = {
    'teal':  V(body='#308878', belly='#c0e0a0', fin='#a0d0f0'),
    'grey':  V(body='#686878', belly='#c8c0b0', fin='#a8a0b8'),
    'mire':  V(body='#485030', belly='#a8a060', fin='#783848'),
    'abyss': V(body='#283050', belly='#5878a0', fin='#40e8d8'),
}


def eel(v):
    s = Sculpt(48, 56, [v['body'], v['belly'], v['fin']], extras=[('white', '#ffffff'), ('eye', '#f8e040')], outline=OUT)
    pts = [(14, 52), (8, 44), (12, 34), (24, 30), (32, 22), (30, 12)]
    s.limb(pts, 3.0, 6.5, mat=0)
    s.poly([(10, 46), (2, 40), (6, 50)], mat=2, z=-3, bulge=1)
    s.poly([(20, 30), (22, 22), (28, 26)], mat=2, z=-3, bulge=1)
    s.ball(32, 12, 8, 7, mat=0, z=6, rot=-15)
    s.poly([(34, 15), (44, 15), (38, 19)], mat=1, z=10, bulge=1)
    s.line(35, 16, 43, 16, 'outline')
    s.glow_eye(34, 9, 'eye')
    return s


FISH = {'mud': V(body='#887050', belly='#d8c8a0', fin='#584838')}


def fish(v):
    """Mudskipper: goggle-eyed fish propped up on its fins."""
    s = Sculpt(48, 36, [v['body'], v['belly'], v['fin']], extras=[('white', '#f8f8f0')], outline=OUT)
    s.poly([(10, 18), (2, 10), (4, 24)], mat=2, z=-3, bulge=2)
    s.ball(24, 20, 16, 9, mat=0)
    s.ball(26, 25, 12, 4, mat=1, z=2)
    s.poly([(18, 12), (24, 4), (30, 12)], mat=2, z=-2, bulge=2)
    s.limb([(22, 26), (18, 33), (14, 34)], 2.2, 1.4, mat=2, z=4)
    s.limb([(30, 26), (34, 33), (38, 34)], 2.2, 1.4, mat=2, z=4)
    s.ball(34, 12, 3.5, 3.5, mat=0, z=8)
    s.ball(28, 12, 3.5, 3.5, mat=0, z=8)
    s.eye(33, 10, 2, glint='white')
    s.eye(27, 10, 2, glint='white')
    s.line(36, 21, 40, 20, 'outline')
    return s


RAY = {'sand': V(body='#b89868', belly='#e8d8b0', spot='#705838')}


def ray(v):
    s = Sculpt(56, 40, [v['body'], v['belly']], extras=[('spot', v['spot']), ('eye', '#f0f040')], outline=OUT)
    s.poly([(28, 6), (54, 18), (34, 26), (28, 28), (22, 26), (2, 18)], mat=0, bulge=8)
    s.limb([(28, 26), (24, 32), (14, 38)], 1.6, 0.8, mat=0, z=-2)
    for x, y in ((18, 16), (38, 16), (24, 20), (32, 20), (28, 13)):
        s.dot(x, y, 'spot')
        s.dot(x + 1, y, 'spot')
    s.glow_eye(24, 10, 'eye')
    s.glow_eye(31, 10, 'eye')
    return s


ANGLER = {'abyss': V(body='#283048', belly='#506078', lure='#a0fff0')}


def angler(v):
    s = Sculpt(56, 48, [v['body'], v['belly']], extras=[('lure', v['lure']), ('white', '#f0f0f0'), ('eye', '#f8f8a0')], outline=OUT)
    s.poly([(10, 26), (2, 16), (3, 36)], mat=0, z=-3, bulge=2)
    s.ball(26, 28, 17, 14, mat=0)
    s.ball(30, 34, 12, 6, mat=1, z=3)
    s.limb([(28, 14), (36, 4), (46, 6), (48, 12)], 1.1, 1.1, mat=0, z=2)
    s.disc(48, 14, 3, 'lure')
    s.dot(47, 13, 'white')
    # jaws with teeth
    s.line(30, 32, 44, 30, 'outline')
    for x in range(31, 44, 3):
        s.dot(x, 31 - (x - 31) // 7, 'white')
        s.dot(x + 1, 33 - (x - 31) // 7, 'white')
    s.glow_eye(34, 21, 'eye')
    return s


SEAL = {'white': V(body='#d8e0f0', dark='#7888a8')}


def seal(v):
    s = Sculpt(56, 40, [v['body'], v['dark']], extras=[('eye', '#202030'), ('white', '#ffffff')], outline=OUT)
    s.poly([(8, 30), (2, 22), (2, 36)], mat=1, z=-3, bulge=2)
    s.limb([(10, 30), (24, 26), (38, 20)], 7, 10, mat=0)
    s.ball(42, 14, 9, 8, mat=0, z=6)
    s.ball(48, 17, 4, 3, mat=1, z=10)
    s.poly([(28, 30), (34, 38), (24, 36)], mat=1, z=3, bulge=1)
    s.eye(44, 10, 1, pupil='eye', glint='white')
    s.line(48, 19, 54, 18, 'outline')
    return s


TOAD = {'bog': V(body='#5a7838', belly='#c8c890', wart='#a06838')}


def toad(v, big=False):
    w, h = (52, 40) if not big else (100, 80)
    k = 1.0 if not big else 1.9
    s = Sculpt(w, h, [v['body'], v['belly']], extras=[('wart', v['wart']), ('eye', '#f8c020'), ('dark', '#201010')], outline=OUT)
    cx, cy = w / 2, h * 0.58
    s.limb([(cx - 12 * k, cy + 4 * k), (cx - 20 * k, cy + 2 * k), (cx - 20 * k, cy + 12 * k)], 4 * k, 2.5 * k, mat=0, z=-4)
    s.ball(cx, cy, 18 * k, 13 * k, mat=0)
    s.ball(cx + 2 * k, cy + 6 * k, 13 * k, 6 * k, mat=1, z=3)
    s.limb([(cx + 10 * k, cy + 6 * k), (cx + 14 * k, cy + 14 * k), (cx + 18 * k, cy + 15 * k)], 3 * k, 2 * k, mat=0, z=4)
    s.ball(cx + 4 * k, cy - 11 * k, 5 * k, 4.5 * k, mat=0, z=6)
    s.ball(cx + 13 * k, cy - 9 * k, 5 * k, 4.5 * k, mat=0, z=6)
    r = random.Random(3)
    for _ in range(int(9 * k)):
        x = cx + r.uniform(-14, 10) * k
        y = cy + r.uniform(-8, 2) * k
        s.dot(int(x), int(y), 'wart')
    s.glow_eye(int(cx + 3 * k), int(cy - 13 * k), 'eye', core='dark')
    s.glow_eye(int(cx + 12 * k), int(cy - 11 * k), 'eye', core='dark')
    s.line(int(cx + 4 * k), int(cy - 2 * k), int(cx + 18 * k), int(cy - 3 * k), 'outline')
    return s


TOAD_BOSS = {'mire': V(body='#4a6030', belly='#b8b880', wart='#c06040')}


def toad_boss(v):
    return toad(v, big=True)


LIZARD = {'fire': V(body='#c04020', belly='#f0b040', spine='#f8e070')}


def lizard(v):
    s = Sculpt(56, 40, [v['body'], v['belly']], extras=[('spine', v['spine']), ('eye', '#f8f8a0'), ('dark', '#200808')], outline=OUT)
    s.limb([(4, 22), (12, 28), (20, 26)], 1.5, 4, mat=0, z=-2)
    s.ball(28, 26, 11, 7, mat=0)
    s.ball(28, 30, 8, 3, mat=1, z=2)
    s.limb([(22, 30), (20, 36), (17, 37)], 2.2, 1.4, mat=0, z=-3)
    s.limb([(34, 30), (37, 36), (40, 37)], 2.2, 1.4, mat=0, z=3)
    s.ball(42, 20, 8, 6, mat=0, z=5, rot=-15)
    s.ball(48, 22, 4, 3, mat=1, z=7)
    for x in range(14, 40, 4):
        s.dot(x, 19 + abs(x - 28) // 6, 'spine')
    s.glow_eye(43, 16, 'eye', core='dark')
    return s


# ---------------------------------------------------------------------------
# humanoids
# ---------------------------------------------------------------------------
ROBED = {
    'tide':    V(robe='#2a6870', trim='#c8b878', skin='#c8a890', hood=True),
    'proctor': V(robe='#384068', trim='#d8d8e8', skin='#e0b898', hood=False, hair='#3a2820'),
    'hollow':  V(robe='#302838', trim='#8070a0', skin='#000000', hood=True, glow='#a0f0ff'),
}


def robed(v):
    extras = [('white', '#f8f8f8'), ('eye', v.get('glow', '#201818'))]
    mats = [v['robe'], v['trim'], v['skin'] if v['skin'] != '#000000' else '#181020']
    if 'hair' in v:
        mats.append(v['hair'])
    s = Sculpt(40, 56, mats, extras=extras, outline=OUT)
    s.poly([(20, 14), (34, 54), (6, 54)], mat=0, bulge=5)
    s.limb([(12, 22), (8, 34), (12, 40)], 3.2, 2.6, mat=0, z=4)
    s.limb([(28, 22), (32, 32), (28, 38)], 3.2, 2.6, mat=0, z=4)
    s.ball(12, 41, 2.5, 2.5, mat=2, z=6)
    s.ball(28, 39, 2.5, 2.5, mat=2, z=6)
    s.poly([(18, 18), (22, 18), (24, 54), (16, 54)], mat=1, z=2, bulge=1)
    if v['hood']:
        s.ball(20, 12, 8, 9, mat=0, z=3)
        s.ball(21, 13, 5, 6, mat=2, z=6)
        if 'glow' in v:
            s.glow_eye(20, 12, 'eye')
            s.glow_eye(23, 12, 'eye')
        else:
            s.dot(20, 12, 'eye')
            s.dot(23, 12, 'eye')
    else:
        s.ball(20, 11, 6, 6.5, mat=2, z=5)
        s.poly([(14, 8), (20, 3), (27, 7), (26, 10), (15, 11)], mat=3, z=8, bulge=2)
        s.dot(20, 11, 'eye')
        s.dot(23, 11, 'eye')
        s.poly([(10, 4), (20, 0), (30, 4), (20, 6)], mat=0, z=9, bulge=1)   # mortarboard
    return s


SOLDIER = {
    'navy':    V(coat='#28386a', trim='#e8d070', skin='#d8a888', hat='#181c30'),
    'red':     V(coat='#a02828', trim='#f0e0a0', skin='#d0a080', hat='#301818'),
    'drowned': V(coat='#2a4a50', trim='#78a090', skin='#7a9890', hat='#182828', glow='#90f8e0'),
}


def soldier(v, big=False):
    w, h = (40, 56) if not big else (64, 88)
    k = 1.0 if not big else 1.55
    extras = [('steel', '#c8d0e0')] + ([('eye', v['glow'])] if 'glow' in v else [])
    s = Sculpt(w, h, [v['coat'], v['trim'], v['skin'], v['hat']], extras=extras, outline=OUT)
    cx = w / 2
    s.limb([(cx - 4 * k, 34 * k), (cx - 5 * k, 46 * k), (cx - 6 * k, 53 * k)], 3 * k, 2.6 * k, mat=3, z=-1)
    s.limb([(cx + 4 * k, 34 * k), (cx + 5 * k, 46 * k), (cx + 6 * k, 53 * k)], 3 * k, 2.6 * k, mat=3, z=-1)
    s.poly([(cx - 8 * k, 16 * k), (cx + 8 * k, 16 * k), (cx + 9 * k, 38 * k), (cx - 9 * k, 38 * k)], mat=0, bulge=4 * k)
    s.poly([(cx - 1 * k, 16 * k), (cx + 1 * k, 16 * k), (cx + 1.5 * k, 38 * k), (cx - 1.5 * k, 38 * k)], mat=1, z=2, bulge=1)
    s.ball(cx, 10 * k, 5.5 * k, 6 * k, mat=2, z=3)
    s.poly([(cx - 9 * k, 6 * k), (cx + 9 * k, 6 * k), (cx + 7 * k, 2 * k), (cx - 7 * k, 2 * k)], mat=3, z=6, bulge=1.5)
    s.limb([(cx + 7 * k, 18 * k), (cx + 12 * k, 26 * k), (cx + 15 * k, 22 * k)], 2.6 * k, 2.2 * k, mat=0, z=5)
    s.limb([(cx - 7 * k, 18 * k), (cx - 10 * k, 28 * k), (cx - 9 * k, 34 * k)], 2.6 * k, 2.2 * k, mat=0, z=-2)
    s.line(int(cx + 13 * k), int(24 * k), int(cx + 18 * k), int(4 * k), 'steel')   # musket / sabre
    s.line(int(cx + 14 * k), int(24 * k), int(cx + 19 * k), int(4 * k), 'steel')
    for y in (20, 25, 30):
        s.dot(int(cx + 3 * k), int(y * k), 'white')
    if 'glow' in v:
        s.glow_eye(int(cx + 1 * k), int(9 * k), 'eye')
    else:
        s.dot(int(cx + 1 * k), int(10 * k), 'outline')
        s.dot(int(cx + 4 * k), int(10 * k), 'outline')
    return s


SOLDIER_BOSS = {'gold': V(coat='#1c2850', trim='#f0c040', skin='#d8a888', hat='#101420')}


def soldier_boss(v):
    return soldier(v, big=True)


ADMIRAL_BOSS = {'navy': V(coat='#182040', trim='#f8d860', skin='#d8b090', hat='#0c0e1c', cape='#801820', hair='#d8d8e0')}


def admiral_boss(v):
    s = Sculpt(80, 96, [v['coat'], v['trim'], v['skin'], v['cape']],
               extras=[('eye', '#80c0ff'), ('steel', '#d8e0f0')], outline=OUT)
    s.poly([(26, 22), (54, 22), (64, 92), (16, 92)], mat=3, z=-6, bulge=4)
    s.limb([(34, 60), (32, 76), (31, 90)], 4.5, 4, mat=0, z=-1)
    s.limb([(46, 60), (48, 76), (49, 90)], 4.5, 4, mat=0, z=-1)
    s.poly([(28, 24), (52, 24), (54, 64), (26, 64)], mat=0, bulge=5)
    s.poly([(38, 24), (42, 24), (43, 64), (37, 64)], mat=1, z=2, bulge=1)
    s.ball(28, 26, 6, 3, mat=1, z=4)
    s.ball(52, 26, 6, 3, mat=1, z=4)
    s.ball(40, 15, 8, 9, mat=2, z=3)
    s.poly([(28, 10), (52, 10), (48, 2), (32, 2)], mat=0, z=6, bulge=2)
    s.line(30, 10, 50, 10, 'white')
    s.limb([(54, 28), (62, 42), (66, 36)], 4, 3.5, mat=0, z=5)
    s.line(66, 38, 76, 4, 'steel')
    s.line(67, 38, 77, 4, 'steel')
    s.limb([(26, 28), (22, 44), (24, 54)], 4, 3.5, mat=0, z=-2)
    for y in (32, 40, 48, 56):
        s.dot(44, y, 'white')
    s.dot(42, 15, 'eye')
    s.dot(46, 15, 'eye')
    return s


KNIGHT = {
    'barnacle': V(armor='#587080', crust='#c8b8a0', visor='#f04030'),
    'ice':      V(armor='#a8c8e8', crust='#f0f8ff', visor='#4080f0'),
    'mirror':   V(armor='#c8c8d8', crust='#f8f0ff', visor='#f040c0'),
}


def knight(v):
    s = Sculpt(48, 60, [v['armor'], v['crust']], extras=[('visor', v['visor']), ('white', '#ffffff')], outline=OUT)
    s.limb([(18, 40), (17, 50), (16, 58)], 4, 3.5, mat=0, z=-1)
    s.limb([(28, 40), (29, 50), (30, 58)], 4, 3.5, mat=0, z=-1)
    s.ball(23, 30, 11, 13, mat=0)
    s.ball(23, 12, 8, 8, mat=0, z=4)
    s.poly([(24, 10), (31, 10), (31, 13), (24, 13)], mat=0, z=12, bulge=0.5)
    s.line(25, 11, 30, 11, 'visor')
    s.ball(12, 20, 5, 5, mat=0, z=6)
    s.ball(34, 20, 5, 5, mat=0, z=6)
    s.poly([(4, 26), (14, 26), (14, 46), (9, 50), (4, 46)], mat=1, z=8, bulge=2)   # shield
    s.limb([(34, 24), (38, 32)], 3, 3, mat=0, z=7)
    s.line(39, 34, 46, 4, 'white')
    s.line(38, 34, 45, 4, (0, 2))
    r = random.Random(7)
    for _ in range(9):
        s.dot(r.randint(14, 32), r.randint(20, 42), (1, 3))
    return s


RAT = {'grey': V(fur='#787070', skin='#d89890', dark='#383038')}


def rat(v):
    s = Sculpt(48, 32, [v['fur'], v['skin']], extras=[('eye', '#f03030'), ('white', '#ffffff')], outline=OUT)
    s.limb([(8, 24), (4, 16), (6, 6), (10, 4)], 1.0, 1.6, mat=1, z=-3)
    s.ball(22, 22, 13, 8, mat=0)
    s.ball(36, 18, 7, 6, mat=0, z=4, rot=-15)
    s.ball(43, 20, 2, 2, mat=1, z=8)
    s.ball(32, 11, 3.5, 3.5, mat=1, z=5)
    s.cap(16, 28, 14, 31, 1.5, mat=1, z=-2)
    s.cap(30, 27, 32, 31, 1.5, mat=1, z=2)
    s.glow_eye(37, 15, 'eye')
    return s


HOUND = {'black': V(fur='#282830', light='#585868', collar='#c03030')}


def hound(v):
    s = Sculpt(56, 44, [v['fur'], v['light'], v['collar']], extras=[('eye', '#f8c030'), ('white', '#f8f8f8')], outline=OUT)
    s.limb([(10, 18), (4, 10), (6, 4)], 1.5, 2.5, mat=0, z=-3)
    s.limb([(14, 26), (12, 36), (12, 42)], 3, 2.2, mat=0, z=-2)
    s.limb([(34, 26), (36, 36), (36, 42)], 3, 2.2, mat=0, z=-2)
    s.ball(24, 22, 15, 8, mat=0)
    s.limb([(18, 27), (19, 36), (18, 42)], 3, 2.2, mat=1, z=2)
    s.limb([(38, 26), (41, 36), (41, 42)], 3, 2.2, mat=1, z=2)
    s.ball(42, 14, 7, 6.5, mat=0, z=5)
    s.ball(49, 17, 5, 3.2, mat=1, z=7)
    s.poly([(38, 10), (38, 2), (42, 8)], mat=0, z=8, bulge=1)
    s.cap(36, 20, 40, 22, 2, mat=2, z=9)
    s.glow_eye(43, 11, 'eye')
    s.line(46, 19, 53, 19, 'outline')
    s.dot(50, 20, 'white')
    return s


IMP = {'bronze': V(bell='#b08038', body='#6a3828', glow='#f8e080')}


def imp(v):
    s = Sculpt(40, 44, [v['bell'], v['body']], extras=[('glow', v['glow']), ('white', '#ffffff')], outline=OUT)
    s.poly([(8, 12), (2, 6), (6, 18)], mat=1, z=-2, bulge=1)
    s.poly([(32, 12), (38, 6), (34, 18)], mat=1, z=-2, bulge=1)
    s.poly([(20, 6), (30, 14), (34, 34), (6, 34), (10, 14)], mat=0, bulge=6)
    s.ball(20, 6, 3, 3, mat=0, z=4)
    s.ball(20, 36, 4, 4, mat=1, z=-2)
    s.limb([(14, 34), (12, 40)], 1.6, 1.2, mat=1, z=-3)
    s.limb([(26, 34), (28, 40)], 1.6, 1.2, mat=1, z=-3)
    s.glow_eye(14, 20, 'glow')
    s.glow_eye(23, 20, 'glow')
    s.line(15, 27, 25, 27, 'outline')
    return s


GHOST = {'sea': V(body='#6898a8', light='#c8f0f0', glow='#f8f8a0')}


def ghost(v):
    s = Sculpt(44, 56, [v['body'], v['light']], extras=[('glow', v['glow']), ('dark', '#102028')], outline=OUT, ambient=0.4)
    s.poly([(22, 4), (34, 14), (38, 34), (36, 52), (30, 46), (24, 54), (18, 46), (10, 52), (6, 34), (10, 14)],
           mat=0, bulge=6)
    s.ball(22, 16, 9, 10, mat=1, z=4)
    s.ball(22, 18, 6, 7, mat=0, z=6)
    s.limb([(10, 26), (4, 34), (6, 40)], 3, 2, mat=0, z=3)
    s.limb([(34, 26), (40, 30), (40, 36)], 3, 2, mat=0, z=3)
    s.glow_eye(19, 16, 'glow', core='dark')
    s.glow_eye(24, 16, 'glow', core='dark')
    return s


WRAITH_BOSS = {'bell': V(robe='#283848', bell='#b88838', light='#a0e0e8', glow='#f0f8a0')}


def wraith_boss(v):
    """The Bellwraith: a tattered spirit wearing the abbey's great bell as a hood."""
    s = Sculpt(96, 96, [v['robe'], v['bell'], v['light']], extras=[('glow', v['glow']), ('dark', '#080810')],
               outline=OUT, ambient=0.3)
    s.poly([(48, 26), (78, 44), (88, 92), (74, 80), (64, 94), (54, 82), (44, 94), (34, 80), (22, 94), (10, 90), (18, 44)],
           mat=0, z=-4, bulge=8)
    s.limb([(24, 50), (10, 66), (8, 78)], 5, 3, mat=0, z=2)
    s.limb([(72, 50), (86, 60), (90, 70)], 5, 3, mat=0, z=2)
    s.ball(48, 52, 14, 12, mat=2, z=2)
    s.ball(48, 54, 10, 9, mat=0, z=4)
    s.poly([(48, 4), (66, 18), (72, 44), (24, 44), (30, 18)], mat=1, z=6, bulge=8)
    s.ball(48, 4, 5, 4, mat=1, z=10)
    s.poly([(22, 42), (74, 42), (76, 48), (20, 48)], mat=1, z=8, bulge=2)
    s.glow_eye(42, 52, 'glow', core='dark')
    s.glow_eye(52, 52, 'glow', core='dark')
    for x in (30, 40, 56, 66):
        s.line(x, 22, x - 2 + (x > 48) * 4, 40, (1, 0))
    return s


MATRON_BOSS = {'fire': V(body='#802018', skin='#e87030', crown='#f8d040', glow='#fff0a0')}


def matron_boss(v):
    """Cinder Matron: a coral queen of smouldering embers."""
    s = Sculpt(88, 96, [v['body'], v['skin'], v['crown']], extras=[('glow', v['glow']), ('dark', '#200404')],
               outline=OUT)
    s.poly([(44, 30), (70, 50), (82, 94), (6, 94), (18, 50)], mat=0, z=-4, bulge=8)
    for i, x in enumerate((14, 26, 62, 74)):
        s.limb([(x, 60), (x + (-6 if x < 44 else 6), 46), (x + (-2 if x < 44 else 2), 34)], 3, 1.5, mat=0, z=-6)
    s.ball(44, 46, 12, 16, mat=1, z=2)
    s.ball(44, 24, 9, 10, mat=1, z=6)
    s.poly([(34, 18), (36, 6), (40, 14), (44, 2), (48, 14), (52, 6), (54, 18)], mat=2, z=10, bulge=2)
    s.limb([(34, 40), (22, 50), (16, 44)], 3.5, 2.5, mat=1, z=5)
    s.limb([(54, 40), (66, 48), (70, 40)], 3.5, 2.5, mat=1, z=5)
    s.disc(70, 36, 4, 'glow')
    s.glow_eye(40, 22, 'glow', core='dark')
    s.glow_eye(47, 22, 'glow', core='dark')
    r = random.Random(11)
    for _ in range(14):
        s.dot(r.randint(20, 68), r.randint(60, 90), 'glow')
    return s


# ---------------------------------------------------------------------------
# constructs
# ---------------------------------------------------------------------------
GOLEM = {
    'paper': V(body='#d8ccb0', dark='#6a5a48', glow='#e04040'),
    'coral': V(body='#e07068', dark='#80304a', glow='#f8f0a0'),
    'peat':  V(body='#5a4830', dark='#2a3820', glow='#c8f060'),
    'glass': V(body='#a8e0e8', dark='#4878a0', glow='#ffffff'),
    'gear':  V(body='#a88850', dark='#504038', glow='#80f0ff'),
}


def golem(v, big=False):
    w, h = (56, 64) if not big else (96, 104)
    k = 1.0 if not big else 1.6
    s = Sculpt(w, h, [v['body'], v['dark']], extras=[('glow', v['glow']), ('white', '#ffffff')], outline=OUT)
    cx = w / 2
    s.limb([(cx - 7 * k, 44 * k), (cx - 9 * k, 56 * k), (cx - 9 * k, 62 * k)], 5 * k, 4.5 * k, mat=1, z=-2)
    s.limb([(cx + 7 * k, 44 * k), (cx + 9 * k, 56 * k), (cx + 9 * k, 62 * k)], 5 * k, 4.5 * k, mat=1, z=-2)
    s.ball(cx, 30 * k, 16 * k, 16 * k, mat=0)
    s.ball(cx + 1 * k, 12 * k, 7 * k, 6 * k, mat=0, z=6)
    s.limb([(cx - 14 * k, 22 * k), (cx - 20 * k, 36 * k), (cx - 19 * k, 48 * k)], 5 * k, 6 * k, mat=0, z=3)
    s.limb([(cx + 14 * k, 22 * k), (cx + 21 * k, 34 * k), (cx + 22 * k, 46 * k)], 5 * k, 6 * k, mat=0, z=5)
    s.glow_eye(int(cx), int(11 * k), 'glow')
    s.glow_eye(int(cx + 4 * k), int(11 * k), 'glow')
    s.disc(cx + 1 * k, 30 * k, 3 * k, 'glow')
    r = random.Random(zlib.crc32(v["body"].encode()) & 0xffff)   # not hash(): it changes every run
    for _ in range(int(6 * k)):
        x = int(cx + r.uniform(-12, 12) * k)
        y = int(r.uniform(20, 42) * k)
        s.line(x, y, x + r.randint(-3, 3), y + r.randint(2, 5), (1, 0))
    return s


GOLEM_BOSS = {'ice': V(body='#b8d8f0', dark='#5070a8', glow='#f0ffff')}


def golem_boss(v):
    return golem(v, big=True)


DRONE = {'iron': V(body='#707888', dark='#383c48', glow='#f04030')}


def drone(v):
    s = Sculpt(48, 40, [v['body'], v['dark']], extras=[('glow', v['glow']), ('white', '#ffffff')], outline=OUT)
    s.poly([(4, 8), (20, 8), (20, 10), (4, 10)], mat=1, z=6, bulge=0.5)
    s.poly([(28, 8), (44, 8), (44, 10), (28, 10)], mat=1, z=6, bulge=0.5)
    s.cap(24, 10, 24, 16, 1.5, mat=1, z=4)
    s.ball(24, 24, 12, 10, mat=0)
    s.cap(30, 28, 44, 28, 3, 2.5, mat=1, z=6)
    s.glow_eye(24, 20, 'glow')
    s.line(14, 30, 34, 30, (1, 0))
    return s


ENGINE_BOSS = {'brass': V(body='#c09040', dark='#5a4030', glow='#80f0ff'),
               'governor': V(body='#a8783a', dark='#34463a', glow='#f8c860')}   # Ch8 the Regulator


def engine_boss(v):
    """The Index Engine: a brass catalogue machine with card-arms and a lens eye."""
    s = Sculpt(96, 88, [v['body'], v['dark'], '#e8e0c8'], extras=[('glow', v['glow']), ('white', '#ffffff')], outline=OUT)
    s.poly([(20, 24), (76, 24), (80, 84), (16, 84)], mat=0, bulge=6)
    for row in range(3):
        for col in range(3):
            x, y = 26 + col * 16, 44 + row * 12
            s.poly([(x, y), (x + 12, y), (x + 12, y + 8), (x, y + 8)], mat=1, z=4, bulge=1)
            s.dot(x + 6, y + 4, 'glow')
    s.ball(48, 22, 16, 14, mat=0, z=6)
    s.ball(48, 22, 9, 9, mat=1, z=10)
    s.disc(48, 22, 6, 'glow')
    s.disc(46, 20, 2, 'white')
    for side in (1, -1):
        x0 = 48 + side * 30
        s.limb([(x0, 32), (x0 + side * 10, 20), (x0 + side * 14, 6)], 3, 2, mat=1, z=2)
        s.poly([(x0 + side * 10, 0), (x0 + side * 18, 0), (x0 + side * 18, 10), (x0 + side * 10, 10)], mat=2, z=4, bulge=1)
    return s


PENDULUM = {'brass': V(body='#c8a050', dark='#605040', glow='#f8f0c0')}


def pendulum(v):
    s = Sculpt(40, 64, [v['body'], v['dark']], extras=[('glow', v['glow']), ('steel', '#e0e8f0')], outline=OUT)
    s.cap(20, 0, 20, 36, 1.5, mat=1)
    s.ball(20, 6, 6, 6, mat=0, z=4)
    s.poly([(4, 40), (36, 40), (20, 62)], mat=0, z=2, bulge=5)
    s.line(5, 41, 20, 61, 'steel')
    s.line(35, 41, 20, 61, 'steel')
    s.glow_eye(15, 46, 'glow')
    s.glow_eye(23, 46, 'glow')
    return s


CRYSTAL_BOSS = {'glass': V(body='#b8f0f8', dark='#5890c0', glow='#ffffff', hot='#f080f0')}


def crystal_boss(v):
    """The Faceted: a floating cluster of glass shards around a burning prism."""
    s = Sculpt(96, 96, [v['body'], v['dark']], extras=[('glow', v['glow']), ('hot', v['hot'])], outline=OUT, ambient=0.35)
    shards = [((48, 8), (60, 40), (36, 40)), ((20, 30), (36, 52), (14, 60)), ((76, 30), (82, 60), (60, 52)),
              ((30, 70), (46, 62), (38, 92)), ((66, 70), (58, 92), (50, 62)), ((8, 54), (18, 48), (10, 76)),
              ((88, 54), (86, 76), (78, 48))]
    for i, tri in enumerate(shards):
        s.poly(list(tri), mat=i % 2, z=i, bulge=4)
    s.poly([(48, 34), (62, 50), (48, 66), (34, 50)], mat=0, z=12, bulge=6)
    s.disc(48, 50, 5, 'hot')
    s.disc(47, 49, 2, 'glow')
    return s


WARDEN_BOSS = {'clock': V(body='#283050', gold='#d8b050', glow='#a0f0ff', face='#e8e0d0')}


def warden_boss(v):
    """The Warden: the Deep Clock's keeper, a robed figure with a clock-face head
    and a halo of hands."""
    s = Sculpt(112, 104, [v['body'], v['gold'], v['face']], extras=[('glow', v['glow']), ('dark', '#06060c')], outline=OUT)
    s.ball(56, 30, 30, 28, mat=1, z=-12)
    s.ball(56, 30, 26, 24, mat=0, z=-5, flat=2.0)
    for a in range(12):
        ang = a * math.pi / 6
        x, y = 56 + math.cos(ang) * 28, 30 + math.sin(ang) * 26
        s.dot(int(x), int(y), 'glow')
    s.poly([(56, 40), (86, 60), (100, 102), (12, 102), (26, 60)], mat=0, z=-2, bulge=8)
    s.poly([(52, 44), (60, 44), (62, 102), (50, 102)], mat=1, z=0, bulge=2)
    s.limb([(30, 58), (14, 74), (16, 88)], 5, 3.5, mat=0, z=2)
    s.limb([(82, 58), (98, 70), (100, 82)], 5, 3.5, mat=0, z=2)
    s.ball(56, 30, 13, 13, mat=2, z=6)
    s.line(56, 30, 56, 21, 'dark')
    s.line(56, 30, 63, 33, 'dark')
    s.glow_eye(50, 27, 'glow')
    s.glow_eye(60, 27, 'glow')
    for a in range(12):
        ang = a * math.pi / 6
        s.dot(int(56 + math.cos(ang) * 11), int(30 + math.sin(ang) * 11), 'dark')
    return s


ARCHETYPES = {
    'crab': (crab, CRAB), 'crab_boss': (crab_boss, CRAB_BOSS),
    'gull': (gull, GULL), 'harpy': (harpy, HARPY), 'owl': (owl, OWL), 'roc_boss': (roc_boss, ROC_BOSS),
    'slime': (slime, SLIME), 'jelly': (jelly, JELLY), 'wisp': (wisp, WISP),
    'bat': (bat, BAT), 'moth': (moth, MOTH),
    'eel': (eel, EEL), 'fish': (fish, FISH), 'ray': (ray, RAY), 'angler': (angler, ANGLER),
    'seal': (seal, SEAL), 'toad': (toad, TOAD), 'toad_boss': (toad_boss, TOAD_BOSS), 'lizard': (lizard, LIZARD),
    'robed': (robed, ROBED), 'soldier': (soldier, SOLDIER), 'soldier_boss': (soldier_boss, SOLDIER_BOSS),
    'admiral_boss': (admiral_boss, ADMIRAL_BOSS), 'knight': (knight, KNIGHT),
    'rat': (rat, RAT), 'hound': (hound, HOUND), 'imp': (imp, IMP), 'ghost': (ghost, GHOST),
    'wraith_boss': (wraith_boss, WRAITH_BOSS), 'matron_boss': (matron_boss, MATRON_BOSS),
    'golem': (golem, GOLEM), 'golem_boss': (golem_boss, GOLEM_BOSS), 'drone': (drone, DRONE),
    'engine_boss': (engine_boss, ENGINE_BOSS), 'pendulum': (pendulum, PENDULUM),
    'crystal_boss': (crystal_boss, CRYSTAL_BOSS), 'warden_boss': (warden_boss, WARDEN_BOSS),
}


def build(art):
    arch, var = art.split(':')
    fn, variants = ARCHETYPES[arch]
    return fn(variants[var])


if __name__ == '__main__':
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'data'))
    from PIL import Image
    from enemies import ENEMIES
    imgs = []
    for e in ENEMIES:
        imgs.append((e['name'], build(e['art']).image(2)))
    cols = 8
    cw, ch = 232, 216
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * ch), (36, 44, 60))
    for i, (n, im) in enumerate(imgs):
        sheet.paste(im, ((i % cols) * cw, (i // cols) * ch))
    out = sys.argv[1] if len(sys.argv) > 1 else 'build/enemies_preview.png'
    sheet.save(out)
    print('enemies:', len(imgs))
