"""Hand-composed battle pictures for the Chapter 3 enemies (the Sunken Abbey).
Same style rules as painted_ch1.py: clean bands, light from the upper left, a
reflected rim lower right, selective outline, readable eyes. Pictures face
right, toward the party. Each function returns (Canvas, 16-colour palette).
"""

import math

from painted_ch1 import Paint, _pal, glow_jelly
from painted_ch2 import recolour

abbey_jelly = recolour(glow_jelly, ['#120a1e', '#3a1c5a', '#5c2c8a', '#8a4ab8', '#b884e0', '#e4c8fa',
                                    '#fff4ff', '#3a8a8a', '#70c8c0', '#241040'])


# ---------------------------------------------------------------------------
def acolyte():
    """Acolyte: an entranced Tidewife in a kelp-dyed hooded robe, swaying, a
    shell censer swinging on a cord, eyes gone glassy sea-green under the hood."""
    pal = _pal(['#0a0c0c',                                    # 1 outline
                '#1e1428', '#2e1c3e', '#442a5a', '#5e3c78', '#7a5496',   # 2-6 robe (Tidewife purple)
                '#c8d8c0',                                   # 7 glint / pale trim
                '#8a7a62', '#c0ae8a',                        # 8-9 skin, shell
                '#80f0d0', '#e8fff8',                        # 10-11 glassy eyes
                '#6a5a3a', '#a08a5a',                        # 12-13 cord, censer
                '#18101e'])                                  # 14 hood shadow
    R = [2, 3, 4, 5, 6]
    p = Paint(48, 64, [R, [8, 9], [12, 13]])
    # robe: a long bell swaying back, hem wet and ragged
    p.poly([(14, 22), (32, 20), (40, 60), (6, 62)], lambda x, y: 0)
    p.blob(23, 44, 15, 19, R, rot=0.12, rim=2, flat=0.5)
    for x in range(8, 40, 3):                                 # ragged hem
        p.set(x, 62 + (x % 2), 2); p.set(x + 1, 61, 3)
    for k in range(4):                                        # folds
        p.line(16 + k * 5, 30, 13 + k * 6, 60, 2)
    # sleeves: hands folded forward, holding the censer cord
    p.tube([(26, 30), (33, 36), (36, 40)], 4.2, 3.4, R, rim=2)
    p.blob(37, 40, 2.6, 2.2, [8, 9])
    # hood and the face in shadow
    p.blob(24, 17, 10, 10.5, R, rot=0.2, rim=2)
    p.blob(28, 19, 5.5, 6.5, [14, 14, 2])
    p.blob(29, 21, 3.5, 4.2, [8, 8, 9])
    for ex in (27, 31):                                       # glassy, glowing eyes
        p.set(ex, 20, 10); p.set(ex + 1, 20, 11); p.set(ex, 21, 10)
    p.line(18, 9, 30, 8, 6)                                   # hood edge catching light
    p.line(31, 10, 34, 18, 7)
    # the censer: a scallop shell on a cord, trailing smoke
    p.line(37, 41, 41, 50, 12)
    p.blob(42, 52, 4, 3.2, [12, 13, 9])
    for k in range(4):
        p.line(39 + k * 2, 50, 42, 54, 12)
    for k, (x, y) in enumerate(((44, 47), (46, 44), (44, 40), (46, 36))):
        p.set(x, y, 7 if k % 2 else 6)
    # kelp-green cord belt with a shell token
    p.line(13, 34, 34, 33, 12); p.blob(21, 35, 1.6, 1.4, [9, 7])
    return p.finish(), pal


def bell_imp():
    """Bell Imp: a mischief spirit living in a hand bell: a bronze bell body
    with stubby bat wings, clawed feet, a grinning mouth where the mouth of
    the bell is and the clapper for a tongue."""
    pal = _pal(['#100a06',                                    # 1 outline
                '#4a2c12', '#6e4618', '#98682a', '#c49442', '#ecc670',   # 2-6 bronze
                '#fff2c0',                                   # 7 shine
                '#2e6a5a', '#5aa48a',                        # 8-9 verdigris
                '#3a1e2a', '#6a3448',                        # 10-11 wings
                '#ff5a3a', '#200808',                        # 12 eyes/tongue, 13 mouth dark
                '#e0e0c8'])                                  # 14 teeth
    B = [2, 3, 4, 5, 6]
    p = Paint(52, 52, [B, [10, 11]])
    # wings behind
    for side, x0 in ((-1, 16), (1, 34)):
        pts = [(x0, 18), (x0 + side * 12, 8), (x0 + side * 15, 18), (x0 + side * 10, 16), (x0 + side * 9, 24)]
        p.poly(pts, lambda x, y: 10 if (x + y) % 5 else 11)
        p.line(x0, 18, x0 + side * 12, 8, 11)
    # the bell body
    def bell_mask(x, y):                                      # crown, straight waist, flared lip
        t = (y - 8) / 30
        hw = 8 + 3.5 * t + 26 * max(0.0, t - 0.62) ** 2
        if y < 13:
            hw = 8 * math.sqrt(max(0.0, 1 - ((13 - y) / 6) ** 2))
        return 7 <= y <= 38 and abs(x - 25.5) <= hw
    p.blob(25, 25, 18, 18, B, mask=bell_mask, rim=2, gloss=0.08)
    p.blob(25, 6, 2.5, 2, B)                                  # the crown loop
    for x in range(8, 44):                                    # lip, verdigris streaks
        if bell_mask(x, 37):
            p.set(x, 37, 6); p.set(x, 38, 3)
    for (x, y) in ((14, 28), (15, 31), (34, 26), (35, 30), (22, 33)):
        p.set(x, y, 8); p.set(x, y + 1, 9)
    # face: eyes and the grin
    for ex in (20, 29):
        p.blob(ex, 22, 2.4, 2.2, [12, 12, 7])
        p.set(ex + 1, 22, 13)
    p.poly([(15, 29), (36, 29), (31, 34), (20, 34)], 13)
    for x in range(17, 35, 3):
        p.set(x, 29, 14); p.set(x + 1, 30, 14)
    p.tube([(26, 33), (27, 39), (29, 43)], 2.0, 2.4, [12, 12, 7])           # clapper tongue
    # clawed feet under the lip
    for fx in (18, 32):
        p.line(fx, 39, fx - 2, 45, 3); p.line(fx, 39, fx + 2, 45, 3)
        p.set(fx - 2, 46, 14); p.set(fx + 2, 46, 14)
    return p.finish(), pal


def drowned_monk():
    """Drowned Monk: a ringer who went down with the abbey. A waterlogged
    cowl over nothing but two cold lights; the robe thins to drifting
    tatters; a rosary of shells; hands of bone reaching."""
    pal = _pal(['#06080c',                                    # 1 outline
                '#1a2630', '#28404a', '#3a5c64', '#567e84', '#7aa4a6',   # 2-6 sodden cloth
                '#c4e8e4',                                   # 7 spectral glow
                '#9ad8d4', '#e8fff8',                        # 8-9 eyes
                '#d0ccb8', '#8e8a78',                        # 10-11 bone
                '#c8b490', '#7a6a50',                        # 12-13 shells
                '#0c141a'])                                  # 14 void in the cowl
    C = [2, 3, 4, 5, 6]
    p = Paint(52, 64, [C, [11, 10]])
    # tatters drifting down and back
    for i, x0 in enumerate((10, 16, 22, 28, 34)):
        pts = [(x0 + math.sin(t * 0.7 + i) * 2, 40 + t * 2.4) for t in range(9)]
        p.tube(pts, 3.2 - i * 0.2, 0.8, C[:3])
    # robe body
    p.blob(24, 34, 15, 15, C, rot=0.1, rim=2, flat=0.4)
    # cowl
    p.blob(26, 15, 11, 11, C, rot=0.25, rim=2)
    p.blob(30, 17, 6.5, 7, [14, 14, 2])
    for ex in (28, 33):                                       # the cold lights
        p.set(ex, 16, 8); p.set(ex + 1, 16, 9); p.set(ex, 17, 8); p.set(ex + 1, 17, 8)
    p.line(19, 6, 31, 5, 6); p.line(33, 7, 37, 15, 7)
    # bone hands reaching toward the party
    p.tube([(28, 30), (36, 33), (42, 32)], 4.0, 3.0, C, rim=2)
    for k in range(4):
        p.line(42, 31 + k, 47, 28 + k * 2, 10)
    p.set(47, 28, 11)
    # rosary of shells
    for k in range(7):
        a = 0.3 + k * 0.32
        x, y = 22 + 9 * math.cos(a), 30 + 7 * math.sin(a)
        p.blob(x, y, 1.6, 1.3, [13, 12])
    # drips and a halo of cold
    for (x, y) in ((12, 26), (38, 44), (8, 40), (44, 18)):
        p.set(x, y, 7); p.set(x, y + 1, 5)
    return p.finish(), pal


def barnacle_knight():
    """Barnacle Knight: a templar's armour three hundred years under the sea,
    crusted with barnacles and hung with weed; something still walks inside.
    A rusted greatsword dragged point-down; one eye slit glows."""
    pal = _pal(['#0a0a0a',                                    # 1 outline
                '#22282c', '#363e42', '#4e585c', '#6c7678', '#929a98',   # 2-6 tarnished steel
                '#d8dccc',                                   # 7 shine
                '#7a4a2a', '#a8683a',                        # 8-9 rust
                '#e4e0cc', '#a8a290',                        # 10-11 barnacles
                '#2e4a30', '#4e7044',                        # 12-13 weed
                '#ff7a3a', '#3a3a30'])                       # 14 eye glow, 15 tabard
    A = [2, 3, 4, 5, 6]
    p = Paint(60, 72, [A, [8, 9], [12, 13]])
    # legs
    for (x0, x1) in ((22, 18), (32, 36)):
        p.tube([(x0, 46), (x1, 58), (x1, 66)], 5.0, 4.0, A, rim=2)
        p.blob(x1 + 2, 68, 5.5, 2.6, A)
    # the greatsword, point down in front, rusted
    p.poly([(44, 22), (48, 22), (47, 68), (45, 68)], lambda x, y: 9 if (x + y) % 6 < 2 else 5 if x < 46 else 3)
    p.poly([(40, 22), (52, 22), (52, 25), (40, 25)], 8)
    p.blob(46, 18, 2.4, 4, [8, 9])
    # torso and tabard
    p.blob(28, 34, 14, 15, A, rim=2, gloss=0.05)
    p.poly([(21, 30), (35, 30), (37, 52), (19, 52)], lambda x, y: 15 if (x // 3 + y // 4) % 2 else 2)
    p.line(28, 30, 28, 52, 9)                                 # the faded cross, in rust
    p.line(23, 37, 33, 37, 9)
    # pauldrons
    for (x, y) in ((16, 25), (40, 25)):
        p.blob(x, y, 7, 5.5, A, rim=2, gloss=0.08)
    # arms to the sword hilt
    p.tube([(40, 28), (44, 33), (45, 22)], 4.0, 3.4, A, rim=2)
    p.tube([(16, 28), (22, 36), (43, 24)], 3.8, 3.2, A, rim=2)
    # great helm
    p.blob(29, 13, 9, 10, A, rim=2, gloss=0.1)
    p.line(23, 13, 37, 13, 1); p.line(23, 14, 37, 14, 1)
    p.set(34, 13, 14); p.set(35, 13, 14); p.set(34, 14, 14)
    # barnacles and hanging weed everywhere
    # barnacles grow in crusts (clusters of small cones on the lower edges of the
    # plates), not scattered single dots: a lone pale dot with a dark centre read
    # as an extra eye (sprite review r1, P3-11)
    for (cx, cy, n) in ((17, 25, 4), (41, 26, 3), (21, 58, 4), (36, 61, 3), (25, 44, 3)):
        for k in range(n):
            x = cx + (k % 2) * 3 - (k // 2) * 1
            y = cy + (k // 2) * 2 - (k % 2)
            p.set(x, y, 10); p.set(x + 1, y, 10)
            p.set(x, y + 1, 11); p.set(x + 1, y + 1, 11)
            p.set(x + 1, y - 1, 11)                       # the cone's lit crown
            p.set(x + 2, y + 1, 2)                        # its shadow, down-right
    for (x0, y0, L) in ((15, 29, 9), (41, 29, 8), (23, 20, 6), (36, 18, 7), (30, 52, 8)):
        for k in range(L):
            p.set(x0 + math.sin(k * 0.9) * 1.2, y0 + k, 12 if k % 3 else 13)
    return p.finish(), pal


def bellwraith():
    """The Bellwraith: the grief of the drowned ringers, risen out of the
    abbey's great bell and wearing the bell as a hood. Tattered robes of
    drowned cloth, a void where the face should be with two cold lights, a
    crack down the bronze, a severed bell rope trailing, spectral hands.
    Drawn on a scale factor S (revision 1: 1.3, a chapter boss set piece)."""
    S = 1.3
    pal = _pal(['#06060a',                                    # 1 outline
                '#4a2e14', '#74501e', '#a07a30', '#cca450', '#f0d888',   # 2-6 bronze
                '#2e6a5e', '#5aa08a',                        # 7-8 verdigris
                '#141c26', '#22303e', '#34485a', '#4e6a7e',  # 9-12 drowned robe
                '#a8f0f0', '#f4fff8',                        # 13-14 spectral light
                '#b09060'])                                  # 15 rope
    B = [2, 3, 4, 5, 6]
    R = [9, 10, 11, 12]
    p = Paint(int(104 * S) + 2, int(92 * S) + 2, [B, R])

    def P(pts):
        return [(x * S, y * S) for (x, y) in pts]

    def dot(x, y, c):
        for dx in range(int(round(S))):
            for dy in range(int(round(S))):
                p.set(x * S + dx, y * S + dy, c)
    # trailing tatters, drifting left and down
    for i in range(7):
        x0 = 30 + i * 7
        pts = [(x0 - t * 1.6 + math.sin(t * 0.8 + i) * 2.5, 50 + t * 3.2) for t in range(11)]
        p.tube(P(pts), (6 - i * 0.3) * S, 1.0 * S, R)
    # robe body
    p.blob(52 * S, 52 * S, 26 * S, 22 * S, R, rot=0.1, rim=9, flat=0.4)
    # spectral arms reaching toward the party
    p.tube(P([(68, 46), (82, 52), (94, 48)]), 6.0 * S, 3.6 * S, R, rim=9)
    p.tube(P([(40, 48), (30, 58), (24, 70)]), 5.6 * S, 3.2 * S, R, rim=9)
    for k in range(5):                                        # fingers of light
        p.line(94 * S, (46 + k) * S, 101 * S, (41 + k * 2.4) * S, 13)
        p.line(24 * S, (69 + k * 0.5) * S, 18 * S, (76 + k) * S, 13)
    dot(101, 41, 14); dot(18, 80, 14)
    # the great bell worn as a hood
    def bell_mask(x, y):                                      # crown, straight waist, flared lip
        x, y = x / S, y / S
        t = (y - 4) / 40
        hw = 15 + 6 * t + 50 * max(0.0, t - 0.6) ** 2
        if y < 14:
            hw = 15 * math.sqrt(max(0.0, 1 - ((14 - y) / 11) ** 2))
        return 3 <= y <= 44 and abs(x - 56) <= hw
    p.blob(56 * S, 26 * S, 34 * S, 26 * S, B, mask=bell_mask, rim=2, gloss=0.06, flat=0.7)
    lip = int(43 * S)
    for x in range(int(18 * S), int(94 * S)):                 # the lip
        if bell_mask(x, lip):
            p.set(x, lip, 6); p.set(x, lip + 1, 3); p.set(x, lip + 2, 2)
    for (x, y, L) in ((36, 30, 10), (44, 22, 14), (70, 26, 12), (78, 34, 8)):
        for k in range(int(L * S)):                           # verdigris runs
            p.set(x * S + (k % 2), y * S + k, 7 if k % 3 else 8)
    for k in range(int(18 * S)):                              # the crack
        p.set(62 * S + math.sin(k * 1.3) * 1.5, 6 * S + k * 2, 1)
    p.blob(56 * S, 3 * S, 4 * S, 3 * S, B)                    # crown loop
    # the void under the bell and the two cold lights
    p.poly(P([(36, 44), (78, 44), (72, 54), (42, 54)]), 1)
    p.blob(57 * S, 49 * S, 14 * S, 5 * S, [9, 9, 1])
    for ex in (52, 63):
        p.blob(ex * S, 49 * S, 2.6 * S, 1.8 * S, [13, 13, 14])
    # the cut bell rope trailing from the crown
    p.tube(P([(56, 2), (40, 6), (28, 16), (22, 30)]), 1.6 * S, 1.2 * S, [15, 15, 5])
    for k in range(4):
        dot(20 + k, 31 + k % 2, 15)
    # motes of cold light
    for (x, y) in ((10, 40), (96, 20), (88, 80), (14, 62), (70, 86)):
        p.set(x * S, y * S, 13); p.set(x * S + 1, y * S, 12); p.set(x * S, y * S + 1, 12)
    return p.finish(), pal


def sexton_beetle():
    """Sexton Beetle: a carrion beetle the size of a dog, come up out of the
    drowned graves. Black-green wing cases with two rust bands, a broad
    shield-shaped head, hooked mandibles, clubbed feelers, six jointed legs."""
    pal = _pal(['#06080a',                                    # 1 outline
                '#0e1614', '#18282a', '#24403c', '#386058', '#5a8a7a',   # 2-6 shell
                '#a8d8c0',                                   # 7 gloss
                '#5a2410', '#8a3c18', '#c0642a',             # 8-10 rust bands
                '#2a2420', '#4a4038', '#6e6254',             # 11-13 legs, mandibles
                '#f0d060', '#e86020'])                       # 14-15 eyes
    S = [2, 3, 4, 5, 6]
    L = [11, 12, 13]
    p = Paint(64, 48, [S, [8, 9, 10], L])
    # legs first, behind the body: three pairs, jointed, splayed
    for (hx, hy, kx, ky, fx, fy) in ((22, 30, 14, 36, 8, 44), (30, 32, 26, 40, 22, 46), (38, 31, 42, 40, 40, 46),
                                     (24, 26, 16, 22, 6, 26), (32, 27, 34, 20, 30, 14), (40, 28, 48, 34, 54, 42)):
        p.tube([(hx, hy), (kx, ky)], 2.0, 1.6, L)
        p.tube([(kx, ky), (fx, fy)], 1.6, 1.0, L)
        p.set(fx, fy, 13)
    # the wing cases: one long glossy dome, split down the middle
    p.blob(27, 26, 19, 12, S, rot=-0.08, rim=4, gloss=0.12, flat=0.6)
    p.line(9, 27, 44, 24, 1)
    for (x0, x1) in ((14, 19), (28, 33)):                     # two rust bands across the shell
        for x in range(x0, x1):
            for y in range(15, 38):
                if p.get(x, y) in S:
                    p.set(x, y, 9 if y < 26 else 8)
                    if y == 16:
                        p.set(x, y, 10)
    # the pronotum and head, toward the party
    p.blob(46, 25, 7, 8, S, rim=4, gloss=0.08)
    p.blob(53, 26, 5, 5.5, S, rim=4)
    for ey in (22, 29):
        p.set(55, ey, 14); p.set(56, ey, 15)
    # mandibles: two hooked blades
    p.tube([(56, 23), (61, 21), (62, 25)], 1.6, 0.8, L)
    p.tube([(56, 29), (61, 31), (62, 27)], 1.6, 0.8, L)
    # clubbed feelers
    p.line(54, 21, 58, 12, 12); p.blob(59, 11, 2, 1.6, [8, 9, 10])
    p.line(53, 20, 52, 11, 12); p.blob(52, 10, 2, 1.6, [8, 9, 10])
    # grave dirt and a scrap of shroud on the shell
    p.line(18, 33, 24, 35, 12); p.set(36, 18, 13); p.set(37, 18, 13)
    return p.finish(), pal


PAINTED_CH3 = {
    'robed:tide': acolyte,
    'beetle:sexton': sexton_beetle,
    'imp:bronze': bell_imp,
    'ghost:sea': drowned_monk,
    'knight:barnacle': barnacle_knight,
    'jelly:violet': abbey_jelly,
    'wraith_boss:bell': bellwraith,
}


if __name__ == '__main__':
    import os
    import sys
    from PIL import Image
    pics = [f() for f in PAINTED_CH3.values()]
    W = sum(c.w * 2 + 8 for c, _ in pics)
    H = max(c.h * 2 for c, _ in pics)
    sheet = Image.new('RGB', (W, H), (36, 44, 60))
    x = 0
    for c, pal in pics:
        im = c.to_image(pal, scale=2, bg=(36, 44, 60))
        sheet.paste(im, (x, 0)); x += c.w * 2 + 8
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ch3_enemies.png'
    sheet.save(out)
    print('wrote', out)
