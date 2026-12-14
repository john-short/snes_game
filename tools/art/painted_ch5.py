"""Hand-composed battle pictures for the Chapter 5 enemies (the Shoals by
night and Fort Corvane, the Admiralty fortress). Same style rules as
painted_ch1.py: clean bands, light from the upper left, a reflected rim lower
right, selective outline, readable eyes. Pictures face right, toward the
party. Each function returns (Canvas, 16-colour palette).

Run `python3 tools/art/painted_ch5.py out.png` for a preview sheet (2x and
the 1x play size underneath).
"""

import math

from painted_ch1 import Paint, _pal
from painted_ch2 import recolour


# ---------------------------------------------------------------------------
# Admiralty marines: one figure, two uniforms
# ---------------------------------------------------------------------------
def _marine(captain):
    """Marine: an Admiralty marine at the charge, navy coat with white
    crossbelts and facings, white breeches and black gaiters, a cocked hat
    worn athwart, musket levelled with the bayonet toward the party.
    Captain: the same coat with a red sash, gold epaulettes and hat lace,
    a sabre raised, the other fist on the hip."""
    if captain:
        pal = _pal(['#08080e',                                    # 1 outline
                    '#0c1026', '#161e40', '#22305e', '#344884', '#5068aa',   # 2-6 navy coat
                    '#ecebe0', '#e2523e',                        # 7 white, 8 sash light
                    '#a06a4c', '#dca27a', '#f8d0a8',             # 9-11 skin
                    '#121016',                                   # 12 hat, gaiters
                    '#8a1a20', '#c8d0d8',                        # 13 sash red, 14 steel
                    '#e0b040'])                                  # 15 gold
    else:
        pal = _pal(['#08080e',                                    # 1 outline
                    '#0e1430', '#18244a', '#26386c', '#384e90', '#5470b4',   # 2-6 navy coat
                    '#ecebe0', '#a4a8b4',                        # 7-8 white belts and breeches
                    '#a06a4c', '#dca27a', '#f8d0a8',             # 9-11 skin
                    '#121016',                                   # 12 hat, gaiters
                    '#7a4a26', '#c8d0d8',                        # 13 musket wood, 14 steel
                    '#d8b048'])                                  # 15 brass
    N = [2, 3, 4, 5, 6]
    S = [9, 10, 11]
    WH = [8, 7, 7] if not captain else [7, 7]
    p = Paint(64, 66, [N, S])
    # ---- legs: rear leg back, front leg forward (white breeches, black gaiters)
    p.tube([(21, 40), (15, 50)], 4.2, 3.4, [8, 8, 7] if not captain else [3, 4, 4])
    p.tube([(15, 50), (12, 61)], 3.2, 2.8, [12, 12, 2])
    p.blob(13, 62, 4.2, 2.2, [12, 12, 2])
    # coat tails behind
    p.poly([(12, 34), (27, 35), (23, 53), (9, 51)], lambda x, y: 3 if x < 16 else 2)
    p.line(9, 51, 23, 53, 7 if not captain else 15)                # turned-back white (gold) hem
    p.line(10, 50, 16, 51, 7 if not captain else 15)
    # front leg
    p.tube([(27, 40), (32, 50)], 4.4, 3.6, WH if not captain else [3, 4, 5])
    p.tube([(32, 50), (34, 61)], 3.3, 2.9, [12, 12, 2])
    p.blob(36, 62, 4.6, 2.2, [12, 12, 2])
    for y in (52, 55, 58):                                          # gaiter buttons
        p.set(35, y, 14)
    # ---- torso
    p.blob(24, 30, 9.5, 11, N, rot=0.15, rim=2)
    p.poly([(27, 34), (34, 36), (31, 46), (25, 44)], lambda x, y: 4 if y < 40 else 3)   # front skirt
    p.line(31, 37, 31, 46, 7 if not captain else 15)                # white facing on the skirt edge
    p.line(26, 21, 29, 37, 7)                                       # lapel / facing line
    if not captain:
        # white crossbelts with a brass plate where they cross
        for d in (-1, 0, 1):
            p.line(17 + d, 21, 30 + d, 38, 7 if d < 1 else 8)
        for d in (-1, 0, 1):
            p.line(31 + d, 21, 18 + d, 38, 7 if d < 1 else 8)
        p.blob(24, 30, 2.0, 1.8, [15, 15], flat=0.0); p.set(23, 29, 7)
        p.blob(13, 38, 4, 3.2, [12, 12, 2])                         # cartridge box at the hip
        p.set(13, 37, 15)
    else:
        # red sash round the waist, knot and tails at the hip
        for k in range(4):
            p.line(15, 35 + k, 33, 36 + k, 13 if k in (0, 3) else 8)
        p.blob(17, 39, 2.6, 2.2, [13, 8])
        p.poly([(15, 40), (18, 40), (17, 48), (14, 47)], lambda x, y: 13 if (x + y) % 3 else 8)
        p.line(28, 23, 28, 34, 15)                                  # gold lace down the front
        for y in (25, 28, 31):
            p.set(29, y, 15)
    # ---- arms
    if not captain:
        p.tube([(18, 23), (15, 32), (21, 39)], 3.4, 3.0, N, rim=2)   # rear arm round to the stock
        p.blob(22, 39, 2.3, 2.0, S)
        # the musket, levelled: stock at the hip, bayonet toward the party
        p.line(10, 43, 33, 35, 1); p.line(10, 44, 33, 36, 13); p.line(10, 45, 33, 37, 13)
        p.line(10, 46, 22, 42, 1)
        p.poly([(7, 42), (13, 41), (14, 47), (8, 48)], lambda x, y: 13 if x > 8 else 1)   # butt
        p.line(33, 35, 53, 28, 13); p.line(33, 36, 53, 29, 13)     # fore-stock
        p.line(31, 34, 54, 26, 14); p.line(31, 33, 54, 25, 1)      # steel barrel on top
        p.line(23, 39, 26, 38, 15); p.set(24, 37, 14); p.set(25, 36, 1)   # lock and cock
        p.set(40, 32, 15); p.set(47, 29, 15)                       # barrel bands
        p.line(54, 26, 63, 23, 14); p.line(55, 27, 61, 25, 8)      # bayonet
        p.set(63, 23, 7)
        p.tube([(29, 23), (34, 30), (38, 33)], 3.4, 3.0, N, rim=2)   # front arm along the barrel
        p.line(35, 33, 37, 31, 7); p.line(36, 33, 38, 31, 7)        # white cuff
        p.blob(40, 32, 2.4, 2.0, S)
    else:
        p.tube([(18, 23), (12, 30), (16, 37)], 3.4, 3.0, N, rim=2)   # fist on the hip
        p.blob(17, 37, 2.4, 2.1, S)
        p.tube([(29, 23), (35, 27), (40, 26)], 3.4, 3.0, N, rim=2)   # sabre arm forward
        p.line(37, 28, 38, 24, 15); p.line(38, 28, 39, 24, 15)       # gold cuff
        # the sabre: a curved blade raised toward the party, gold guard
        for k in range(18):
            t = k / 17
            x = 43 + t * 17 + math.sin(t * 2.2) * -1.5
            y = 24 - t * 18 + t * t * 3
            p.set(x, y, 14); p.set(x + 1, y + 1, 14)
            p.set(x - 0.6, y - 0.6, 1)
        p.set(60, 7, 7)
        p.line(40, 29, 44, 23, 15); p.line(41, 30, 46, 25, 15)     # knuckle guard
        p.blob(41, 26, 2.4, 2.0, S)
        # gold epaulettes with fringe
        for (ex, ey) in ((18, 21), (30, 21)):
            p.blob(ex, ey, 4.0, 2.2, [15, 15, 7], flat=0.3)
            for k in range(-3, 4, 2):
                p.set(ex + k, ey + 2.5, 15); p.set(ex + k, ey + 3.5, 15 if k % 4 else 1)
    # ---- head: weathered face looking down the barrel
    p.blob(22, 17, 3.0, 3.4, [12, 12, 2])                           # queue of hair at the nape
    p.blob(26, 15, 5.6, 6.2, S, flat=0.9)
    p.poly([(20, 10), (25, 10), (24, 16), (21, 18)], lambda x, y: 12 if x < 23 else 2)   # dark hair at the back
    p.blob(26, 21, 4.2, 1.6, [7, 7])                                # stock (neck cloth)
    p.set(31.6, 15, 10); p.set(32, 16, 10); p.set(31, 17, 9)       # nose
    p.eye(27, 13, 7, 1, 7, size=1); p.set(28, 14, 1); p.set(27.5, 14, 1)
    p.line(26, 11.6, 30, 12, 9)                                     # brow
    p.line(28, 18.5, 30, 18.5, 9)                                   # mouth set hard
    p.set(22.5, 15, 9); p.set(22.5, 16, 9)                          # ear
    # cocked hat worn athwart: a dark crescent with lace and a cockade
    hat = [(15, 11), (18, 5), (24, 2), (30, 3), (35, 7), (37, 11), (32, 9), (26, 8.5), (20, 9.5)]
    p.poly(hat, lambda x, y: 12 if y > 5 or x > 26 else 2)
    lace = 15 if captain else 7
    p.line(15, 11, 18, 5, lace); p.line(18, 5, 24, 2, lace); p.line(24, 2, 30, 3, lace)
    p.line(30, 3, 35, 7, lace); p.line(35, 7, 37, 11, lace)
    p.blob(32, 7, 1.8, 1.8, [13, 13] if captain else [7, 8], flat=0.0)   # cockade
    p.set(32, 7, 15)
    return p.finish(), pal


def marine():
    return _marine(False)


def marine_captain():
    return _marine(True)


# ---------------------------------------------------------------------------
def watch_hound():
    """Watch Hound: a lean black mastiff from the fort's kennels, ribs
    showing, hackles up, jaws open in a snarl, amber eyes, a spiked iron
    collar and a length of broken chain dragging from it."""
    pal = _pal(['#060608',                                    # 1 outline
                '#121218', '#20202c', '#30323f', '#474a60', '#6c7290',   # 2-6 black fur, blue sheen
                '#f0ead8',                                   # 7 teeth
                '#7a1c2a', '#d05068',                        # 8-9 gums, tongue
                '#ffb030',                                   # 10 amber eye
                '#34343c', '#62646e', '#a4a8b4',             # 11-13 iron
                '#6a3a22'])                                  # 14 rust
    F = [2, 3, 4, 5, 6]
    I = [11, 12, 13]
    p = Paint(76, 50, [F, I])
    # far legs, darker
    p.tube([(48, 30), (50, 39), (49, 46)], 3.0, 2.0, [2, 2, 3])
    p.blob(51, 47, 3.0, 1.6, [2, 2])
    p.tube([(15, 28), (11, 37), (14, 46)], 3.4, 2.0, [2, 2, 3])
    p.blob(16, 47, 3.0, 1.6, [2, 2])
    # tail up and stiff
    p.tube([(8, 22), (4, 15), (5, 7)], 2.2, 1.0, F[:4], rim=2)
    # body: deep chest, tucked waist, hard haunch
    p.blob(17, 25, 10, 9, F, rim=2)
    p.blob(31, 23, 13, 6.5, F, rim=2)
    p.blob(45, 24, 11, 10.5, F, rot=0.2, rim=2)
    for k in range(4):                                         # ribs
        p.line(36 + k * 3, 26, 34 + k * 3, 31, 2)
    for k in range(6):                                         # hackles
        p.set(30 + k * 3, 16 - (k % 2), 4); p.set(31 + k * 3, 15, 2)
    # near legs
    p.tube([(20, 26), (24, 34), (18, 40), (20, 46)], 4.0, 2.2, F, rim=2)
    p.blob(22, 47, 3.8, 1.8, F[:3])
    p.tube([(49, 30), (54, 38), (54, 46)], 4.2, 2.4, F, rim=2)
    p.blob(56, 47, 4.0, 1.8, F[:3])
    for x in (19, 21, 53, 55, 58):                            # claws
        p.set(x + 2, 48, 13)
    # thick neck and the big square mastiff head, lips drawn back in a snarl
    p.blob(53, 17, 8.5, 9.5, F, rot=0.4, rim=2)
    p.blob(59, 11, 8.5, 7.5, F, rim=2, gloss=0.08)
    p.poly([(62, 7), (73, 9), (74, 15), (63, 17)], lambda x, y: 4 if y < 10 else (3 if y < 13 else 2))   # deep muzzle
    p.line(63, 7, 73, 9, 5)                                    # light along the bridge
    p.poly([(63, 17), (74, 15), (73, 22), (66, 23), (62, 21)], lambda x, y: 1)   # open mouth
    p.poly([(62, 20), (72, 20), (71, 24), (63, 24)], lambda x, y: 3 if y < 22 else 2)   # lower jaw
    p.line(65, 21, 70, 21, 9); p.line(66, 22, 69, 22, 8)      # tongue
    for x in (64, 66, 68, 70):                                 # upper teeth
        p.set(x, 17, 7); p.set(x + 1, 16 + (x % 4 == 0), 7)
    p.set(72, 16, 7); p.set(72, 17, 7); p.set(72, 18, 7)       # fangs
    p.set(65, 20, 7); p.set(70, 20, 7); p.set(70, 19, 7)
    p.line(62, 16, 71, 15, 8)                                  # drawn-back gum
    p.poly([(60, 16), (64, 17), (62, 22), (58, 20)], lambda x, y: 3)   # heavy jowl
    p.blob(73, 10, 1.8, 1.6, [1, 1]); p.set(73, 9, 6)          # nose
    for (x, y) in ((64, 9), (65, 10), (67, 11), (68, 10)):     # snarl wrinkles
        p.set(x, y, 2)
    p.poly([(53, 3), (57, 1), (59, 7), (55, 9)], lambda x, y: 3 if x < 56 else 4)   # cropped ear
    p.line(54, 4, 57, 2, 5)
    p.eye(60, 8, 10, 1, 7, size=2); p.set(62, 9, 1)
    p.line(59, 6.6, 64, 7.6, 1)                                # heavy brow
    p.line(59, 6, 63, 6.6, 5)
    # spiked iron collar
    for k in range(9):
        t = k / 8
        x, y = 50 + t * 6, 11 + t * 12
        p.blob(x, y, 2.4, 2.4, I, flat=0.4)
    for (x, y, dx, dy) in ((48, 10, -4, -3), (49, 15, -5, -1), (51, 20, -5, 2), (54, 24, -2, 5)):
        p.line(x, y, x + dx, y + dy, 13); p.line(x, y + 1, x + dx * 0.6, y + dy * 0.6 + 1, 12)
        p.set(x + dx, y + dy, 7)
    for k in range(1, 8, 2):                                   # rivets
        p.set(50 + k * 0.75 + 1, 11 + k * 1.5, 7)
    p.blob(56, 24, 2.0, 2.0, [11, 14, 12])                     # ring
    # the chain: links sagging down to the ground and trailing back
    pts = [(56, 26), (54, 32), (50, 38), (45, 42), (40, 45), (33, 47), (26, 48)]
    for k, (x, y) in enumerate(pts):
        if k % 2:
            p.blob(x, y, 2.4, 1.4, [11, 12, 13], flat=0.2)
            p.set(x, y, 1)
        else:
            p.blob(x, y, 1.3, 2.2, [11, 12, 13], flat=0.2)
        if k > 3:
            p.set(x + 1, y + 1, 14)
    return p.finish(), pal


# ---------------------------------------------------------------------------
def gun_drone():
    """Gun Drone: a Clockwright swivel gun that flies. A riveted brass globe
    on a gimbal ring, an iron barrel with a flared muzzle, a lamp-glass eye
    that turns to the target, a two-bladed clockwork rotor on a spindle, a
    rudder fin and a winding key behind, a plumb-bob swinging underneath."""
    pal = _pal(['#0a0804',                                    # 1 outline
                '#4a3010', '#7a5420', '#a87c34', '#d4a850', '#f4d888',   # 2-6 brass
                '#fff8d0',                                   # 7 shine
                '#1e2028', '#3c404e', '#6a7080', '#a0a8b8',  # 8-11 iron
                '#ff9a30', '#fff0b0',                        # 12-13 lamp
                '#8a4424', '#c06a3a'])                       # 14-15 copper
    B = [2, 3, 4, 5, 6]
    I = [8, 9, 10, 11]
    C = [14, 15]
    p = Paint(64, 58, [B, I, C])
    cx, cy = 27, 32

    def ring(front):
        for k in range(160):
            a = 2 * math.pi * k / 160
            if (math.sin(a) > 0) != front:
                continue
            u, v = math.cos(a) * 21, math.sin(a) * 6
            rot = -0.22
            x = cx + u * math.cos(rot) - v * math.sin(rot)
            y = cy + 2 + u * math.sin(rot) + v * math.cos(rot)
            lit = 0.5 + 0.5 * (-math.cos(a) * 0.6 - math.sin(a) * 0.3)
            p.set(x, y - 1, I[min(3, 1 + int(lit * 3))])
            p.set(x, y, I[min(3, int(lit * 3))])
            p.set(x, y + 1, 8)
    ring(False)                                                # gimbal ring, back half
    # rudder fin and winding key behind
    p.poly([(4, 22), (14, 28), (14, 36), (3, 40)], lambda x, y: 14 if y > 31 else 15)
    p.line(4, 22, 3, 40, 1)
    p.line(6, 31, 13, 31, 2)
    p.line(10, 18, 15, 24, 9)
    p.blob(8, 15, 2.4, 3.2, I[1:]); p.blob(12, 13, 3.2, 2.4, I[1:])
    # the globe
    p.blob(cx, cy, 13, 12.5, B, rim=2, gloss=0.1)
    p.line(cx - 13, cy + 1, cx + 13, cy - 1, 2)                # seam with rivets
    for k in range(-5, 6, 2):
        p.set(cx + k * 2.2, cy + 1 - k * 0.15 - abs(k) * 0.1, 6)
    for k in range(5):                                         # rivets on a meridian plate
        p.set(cx - 5 - k * 0.6, cy - 9 + k * 4.5, 6); p.set(cx - 5 - k * 0.6, cy - 8 + k * 4.5, 2)
    # the barrel on its swivel collar
    p.blob(cx + 11, cy + 2, 5, 5.5, I, flat=0.4)
    p.tube([(cx + 12, cy + 2), (cx + 30, cy - 2)], 4.6, 3.8, I, rim=8, gloss=0.15)
    for t in (0.35, 0.7):                                      # brass bands
        x = cx + 12 + 18 * t
        p.line(x, cy + 2 - 4 * t - 3.6, x, cy + 2 - 4 * t + 3.6, 4)
        p.line(x + 1, cy + 2 - 4 * t - 3.4, x + 1, cy + 2 - 4 * t + 3.4, 3)
    p.blob(cx + 31, cy - 2, 2.6, 5.2, B, flat=0.3)             # flared brass muzzle
    p.blob(cx + 32.5, cy - 2, 1.4, 3.2, [1, 1])                # bore
    # lamp-glass eye on the brow of the globe
    p.blob(cx + 6, cy - 7, 5.4, 5.4, I, flat=0.3)
    p.blob(cx + 6.6, cy - 7, 3.8, 3.8, [12, 12, 13])
    p.blob(cx + 7.5, cy - 7, 1.4, 1.6, [1, 1])                 # iris shutter
    p.set(cx + 5, cy - 9, 13); p.set(cx + 5, cy - 8, 13)
    # spindle and rotor
    p.line(cx - 1, cy - 13, cx - 1, cy - 21, 9); p.line(cx, cy - 13, cx, cy - 21, 10)
    p.blob(cx - 0.5, cy - 13, 3.4, 1.8, I[1:], flat=0.2)
    p.blob(cx - 0.5, cy - 22, 2.4, 2.0, B[1:])
    p.blob(cx - 12, cy - 23, 11, 2.0, B, rot=0.08, flat=0.3)   # blade going back
    p.blob(cx + 11, cy - 22, 11, 2.4, B, rot=-0.05, flat=0.3)  # blade coming forward
    p.line(cx - 21, cy - 24, cx - 4, cy - 22.5, 6)
    p.line(cx + 3, cy - 23, cx + 20, cy - 24, 7)
    p.set(cx - 0.5, cy - 23, 7)
    ring(True)                                                 # gimbal ring, front half
    p.blob(cx - 20, cy + 6.6, 1.8, 1.8, C); p.blob(cx + 20, cy - 3, 1.8, 1.8, C)   # pivots
    # plumb-bob on a chain below
    for k in range(4):
        p.set(cx - 1, cy + 13 + k * 2, 10); p.set(cx - 1, cy + 14 + k * 2, 9)
    p.poly([(cx - 4, cy + 21), (cx + 2, cy + 21), (cx - 1, cy + 26)], lambda x, y: 15 if x < cx - 1 else 14)
    return p.finish(), pal


# ---------------------------------------------------------------------------
def signal_bosun():
    """Signal Bosun: a barrel-chested bosun in a tarred pea jacket and a red
    knit cap, ginger beard, a striped shirt; a pole of signal flags over his
    shoulder and a lit storm lantern swung out toward the party."""
    pal = _pal(['#0a0808',                                    # 1 outline
                '#141a24', '#222c3c', '#344458', '#4e6278',  # 2-5 pea jacket
                '#8a5a40', '#c08a64', '#ecb890',             # 6-8 skin
                '#b0602a',                                   # 9 ginger beard
                '#c02a2a',                                   # 10 red (cap, flag)
                '#f0c030',                                   # 11 yellow (flag, lantern glow)
                '#ecebe0',                                   # 12 white
                '#7a5030',                                   # 13 wood
                '#2a2826',                                   # 14 iron, boots
                '#fff4c0'])                                  # 15 lamp core
    J = [2, 3, 4, 5]
    S = [6, 7, 8]
    p = Paint(60, 66, [J, S])
    # the flag pole and its flags, streaming back behind him
    p.line(12, 4, 12, 64, 13); p.line(13, 4, 13, 64, 13); p.line(11, 4, 11, 64, 1)
    p.blob(12.5, 3, 1.8, 1.8, [11, 11])

    def flag(y0, w, h, fn):
        x0 = 11 - w
        for yy in range(h):
            for xx in range(w):
                sag = round(math.sin((xx / w) * math.pi) * 1.2)
                p.set(x0 + xx, y0 + yy + sag, fn(xx, yy))
    flag(5, 11, 8, lambda x, y: 10 if x * 8 / 11 + y > 7 else 11)            # red / yellow diagonal
    flag(15, 11, 8, lambda x, y: 12 if ((x // 3) + (y // 3)) % 2 else 5)     # blue-white check
    flag(25, 9, 5, lambda x, y: 11 if 1 < y < 4 else 10)                     # pennant stripe
    # legs: short, wide stance, sea boots
    p.tube([(20, 44), (16, 54), (16, 61)], 5.0, 4.0, [2, 2, 3])
    p.blob(16, 62, 5.2, 2.4, [14, 14, 2])
    p.tube([(30, 44), (35, 53), (36, 61)], 5.2, 4.2, J[:3])
    p.blob(38, 62, 5.6, 2.4, [14, 14, 2])
    # barrel chest in a pea jacket over a striped shirt
    p.blob(25, 33, 14, 14, J, rim=2)
    p.poly([(26, 20), (34, 21), (33, 40), (28, 40)], lambda x, y: 12 if (y // 2) % 2 else 3)   # shirt
    p.line(26, 20, 28, 41, 5); p.line(34, 21, 33, 41, 2)       # jacket edges
    for y in (26, 32, 38):
        p.set(25, y, 11); p.set(35, y, 11)                     # brass buttons
    p.line(12, 43, 38, 44, 14)                                 # belt
    p.blob(30, 44, 1.6, 1.4, [11, 11])
    # bosun's call on a lanyard
    p.line(27, 22, 30, 31, 12); p.blob(31, 32, 1.6, 1.0, [12, 12]); p.set(32, 32, 14)
    # rear arm holding the pole
    p.tube([(16, 24), (11, 31), (11, 36)], 4.0, 3.4, J, rim=2)
    p.blob(11, 36, 3.0, 2.8, S)
    # head: broad face, ginger beard, red knit cap
    p.blob(29, 14, 7, 7.5, S)
    p.poly([(24, 16), (27, 24), (33, 27), (37, 22), (37, 18), (33, 19), (27, 18)],
           lambda x, y: 9 if (x * 2 + y) % 11 else 8)
    p.line(31, 17, 35, 17, 6)                                  # moustache shadow
    p.blob(34, 14, 1.6, 1.4, [7, 8])                           # nose
    p.set(35, 14, 7)
    p.eye(31, 11, 12, 1, 12, size=1); p.set(32, 12, 1); p.set(31, 12, 1)
    p.line(30, 9.5, 34, 10, 9)                                 # bushy brow
    p.blob(28, 7, 8, 4.4, [10, 10, 10], flat=0.0)              # knit cap
    p.line(20, 9, 36, 9, 10); p.line(20, 10, 36, 10, 1)        # rolled brim
    for x in range(22, 36, 3):
        p.set(x, 6, 1); p.set(x, 7, 1)                         # ribbing
    p.set(24, 4, 12); p.set(25, 4, 12)
    p.set(23, 13, 7); p.set(23, 14, 6)                         # ear
    # front arm swinging the lantern out
    p.tube([(34, 24), (41, 30), (45, 33)], 4.4, 3.6, J, rim=2)
    p.blob(46, 33, 3.0, 2.6, S)
    p.line(47, 35, 47, 38, 14)                                 # bail
    lx, ly = 47, 44
    p.poly([(lx - 4, ly - 6), (lx + 5, ly - 6), (lx + 5, ly + 5), (lx - 4, ly + 5)], lambda x, y: 14)
    p.poly([(lx - 3, ly - 5), (lx + 4, ly - 5), (lx + 4, ly + 4), (lx - 3, ly + 4)],
           lambda x, y: 15 if abs(x - lx) < 2 and abs(y - ly) < 3 else 11)
    p.line(lx - 3, ly, lx + 4, ly, 14)                         # guard wires
    p.line(lx, ly - 5, lx, ly + 4, 14)
    p.poly([(lx - 3, ly - 7), (lx + 4, ly - 7), (lx + 2, ly - 10), (lx - 1, ly - 10)], lambda x, y: 14)
    p.line(lx - 5, ly + 6, lx + 6, ly + 6, 14)
    for (x, y) in ((lx + 8, ly - 2), (lx + 9, ly + 2), (lx - 7, ly + 1), (lx + 8, ly + 6)):
        p.set(x, y, 11)                                        # glow flecks
    return p.finish(), pal


# ---------------------------------------------------------------------------
def shoal_shark():
    """Shoal Shark: a sand shark that swims through the dry mud of the Shoals
    and breaches under its prey: the front half bursting up out of a crown of
    mud, jaws wide, fin and gills streaked with wet silt, clods flying."""
    pal = _pal(['#0c0a08',                                    # 1 outline
                '#3a3a34', '#58584e', '#7a786a', '#9e9a86', '#c2bca4',   # 2-6 sand-grey hide
                '#ece6d2',                                   # 7 belly
                '#f8f4e8',                                   # 8 teeth
                '#4a1418', '#a83a3a',                        # 9-10 mouth
                '#2a1e14', '#4a3624', '#6e5236', '#94744c',  # 11-14 mud
                '#e8d040'])                                  # 15 eye glint
    G = [2, 3, 4, 5, 6]
    M = [11, 12, 13, 14]
    p = Paint(76, 58, [G, M])
    # mud thrown up behind
    for (x, y, r) in ((8, 30, 2.4), (14, 22, 1.8), (64, 34, 2.2), (70, 26, 1.6), (6, 40, 1.6), (58, 24, 1.4),
                      (20, 16, 1.2), (72, 40, 1.4)):
        p.blob(x, y, r, r * 0.9, M[1:])
    # the body bursting up at a slant, tail end still under the mud
    body = [(20, 52), (28, 40), (38, 28), (48, 19)]
    p.tube(body, 10, 8, G, rim=2)
    # pale belly along the underside (lower right of the body line)
    for k in range(40):
        t = k / 39
        x, y = 22 + t * 28, 50 - t * 30
        for d in range(2, 8):
            px, py = x + d * 0.75, y + d * 0.55
            if p.get(px, py) in G:
                p.set(px, py, 7 if d > 3 else 6)
    # dorsal fin swept back
    p.poly([(24, 36), (20, 16), (26, 20), (36, 30)], lambda x, y: 3 if x < 25 else 4)
    p.line(20, 16, 24, 36, 2); p.line(20, 16, 26, 20, 5)
    # pectoral fin
    p.poly([(42, 32), (52, 44), (46, 44), (38, 36)], lambda x, y: 3 if y > 40 else 4)
    # head and open jaws, pointing up and right
    p.blob(52, 16, 12, 8, G, rot=-0.62, rim=2)
    upper = [(48, 12), (62, 3), (68, 2), (66, 6), (56, 14)]
    p.poly(upper, lambda x, y: 5 if y < 6 else 4)
    lower = [(52, 22), (66, 14), (70, 15), (64, 20), (54, 25)]
    p.poly(lower, lambda x, y: 7 if y > 18 else 6)
    p.poly([(54, 15), (66, 6), (68, 14), (56, 20)], lambda x, y: 9 if x < 62 else 10)   # mouth
    for k in range(5):                                         # teeth, both rows
        t = k / 4
        x, y = 56 + t * 10, 14 - t * 7.5
        p.set(x, y + 1, 8); p.set(x + 1, y + 1.5, 8)
        x2, y2 = 57 + t * 10, 19.5 - t * 5.5
        p.set(x2, y2 - 1, 8); p.set(x2 + 0.5, y2 - 1.6, 8)
    p.set(68, 2, 6); p.set(70, 15, 7)
    # eye: black, with a gold catchlight so it reads
    p.blob(54, 9, 2.0, 2.0, [1, 1]); p.set(54, 8, 15); p.set(55, 9, 2)
    for k in range(3):                                         # gill slits
        p.line(43 + k * 2.4, 15 + k * 1.2, 46 + k * 2.4, 23 + k * 1.2, 2)
    # wet mud streaking the hide
    for (x0, y0, n) in ((30, 34, 6), (40, 26, 5), (34, 42, 7), (47, 22, 4), (26, 46, 5)):
        for k in range(n):
            if p.get(x0 + k * 0.4, y0 + k) in G:
                p.set(x0 + k * 0.4, y0 + k, 12 if k % 2 else 13)
    # the crown of mud it bursts through
    p.blob(36, 52, 33, 6.5, M, flat=0.3)
    for (x, y, rx, ry) in ((12, 47, 6, 4.5), (24, 45, 6, 5), (46, 46, 7, 5), (60, 48, 6, 4), (32, 48, 5, 3)):
        p.blob(x, y, rx, ry, M, rim=11)
    for (x, y) in ((14, 42), (26, 40), (50, 41), (62, 44), (40, 44)):
        p.set(x, y, 14); p.set(x + 1, y - 1, 14)
    for (x, y) in ((10, 38), (54, 38), (20, 36), (66, 42)):   # drips
        p.set(x, y, 13); p.set(x, y + 1, 12)
    return p.finish(), pal


# ---------------------------------------------------------------------------
def commodore_vash():
    """Commodore Vash: Corvane's commodore, a head taller than his marines.
    Bald, a square black-and-grey beard, a long navy frock coat laced with
    gold, a boarding axe raised in one fist, a pistol levelled in the other,
    and Mira's small brass lantern hanging at his belt like a trophy."""
    pal = _pal(['#08060a',                                    # 1 outline
                '#0e1022', '#1a1e3a', '#2a3256', '#3c4876', '#566498',   # 2-6 coat
                '#7a5418', '#c8962c', '#f8dc78',             # 7-9 gold (7 doubles as the axe haft)
                '#a0684a', '#d09a74', '#f4c8a0',             # 10-12 skin
                '#6e665c',                                   # 13 beard grey
                '#ece6d4',                                   # 14 white
                '#aab4c0'])                                  # 15 steel
    C = [2, 3, 4, 5, 6]
    S = [10, 11, 12]
    Gd = [7, 8, 9]
    p = Paint(88, 98, [C, S, Gd])
    # ---- the boarding axe, raised in the far fist behind his head
    p.line(18, 46, 25, 2, 1); p.line(19, 46, 26, 2, 7); p.line(20, 46, 27, 2, 8); p.line(21, 46, 28, 2, 1)
    p.poly([(27, 3), (33, 1), (37, 0), (40, 4), (41, 9), (39, 15), (35, 12), (27, 10)],
           lambda x, y: 5 if x < 31 or y > 11 else 15)
    p.line(37, 0, 40, 4, 14); p.line(40, 4, 41, 9, 14); p.line(41, 9, 39, 15, 14)   # bright edge
    p.line(31, 4, 31, 9, 1)                                    # socket line
    p.poly([(25, 5), (19, 2), (20, 9), (25, 9)], lambda x, y: 15 if y < 6 else 5)   # back spike
    p.blob(26.5, 2, 2.2, 1.6, Gd)                              # iron cap on the haft
    # ---- legs and tall boots
    p.tube([(34, 66), (30, 80), (28, 92)], 5.4, 4.6, [2, 3, 3])
    p.tube([(30, 79), (28, 93)], 5.0, 4.8, [1, 2, 2])
    p.blob(28, 94, 6.5, 3.0, [1, 2, 2])
    p.tube([(44, 66), (50, 80), (52, 92)], 5.6, 4.8, C[:3])
    p.tube([(50, 79), (52, 93)], 5.2, 5.0, [2, 2, 3], rim=1)
    p.blob(55, 94, 7.0, 3.0, [2, 2, 3])
    p.line(46, 79, 55, 79, 3); p.line(25, 79, 34, 79, 2)      # boot tops
    # ---- the long frock coat: tails flaring behind
    p.poly([(26, 40), (44, 42), (42, 80), (34, 84), (18, 82), (20, 60)], lambda x, y: 3 if x < 24 else 2)
    p.line(18, 82, 34, 84, 8); p.line(34, 84, 42, 80, 8)       # gold hem
    p.line(19, 81, 34, 83, 7)
    p.line(20, 60, 18, 82, 7)
    # torso
    p.blob(39, 46, 14, 19, C, rot=0.08, rim=2)
    p.poly([(44, 54), (54, 58), (52, 78), (44, 74)], lambda x, y: 4 if y < 66 else 3)   # front skirt
    p.line(52, 58, 52, 78, 8); p.line(53, 59, 53, 77, 7)
    # waistcoat and shirt front
    p.poly([(42, 30), (49, 31), (48, 54), (43, 54)], lambda x, y: 14 if x > 45 else 7)
    p.line(42, 30, 43, 55, 8); p.line(43, 30, 44, 55, 9)       # gold lace down the coat front
    for y in (36, 41, 46, 51):
        p.set(47, y, 8); p.set(41, y, 9)                       # buttons
    # belt, buckle, and Mira's lantern hanging from it
    p.line(26, 56, 54, 58, 1); p.line(26, 57, 54, 59, 2)
    p.blob(45, 58, 2.2, 1.8, Gd)
    p.line(31, 58, 31, 63, 7)                                  # hook and bail
    lx, ly = 31, 69
    p.poly([(lx - 3, ly - 5), (lx + 4, ly - 5), (lx + 4, ly + 4), (lx - 3, ly + 4)], lambda x, y: 7)
    p.poly([(lx - 2, ly - 4), (lx + 3, ly - 4), (lx + 3, ly + 3), (lx - 2, ly + 3)],
           lambda x, y: 14 if abs(x - lx - 0.5) < 1.5 and abs(y - ly) < 2 else 9)
    p.line(lx - 3, ly - 6, lx + 4, ly - 6, 8); p.line(lx - 1, ly - 7, lx + 2, ly - 7, 8)
    p.line(lx - 3, ly + 5, lx + 4, ly + 5, 8)
    p.set(lx + 6, ly - 1, 9); p.set(lx - 5, ly + 2, 9)
    # ---- far arm up to the axe haft
    p.tube([(32, 32), (20, 30), (22, 22)], 4.6, 4.0, C, rim=2)
    p.line(18, 25, 24, 26, 8); p.line(18, 26, 24, 27, 8)       # gold cuff
    p.blob(23, 21, 3.2, 3.0, S)
    p.line(21, 20, 25, 20, 10)
    # ---- epaulettes
    for (ex, ey) in ((30, 30), (48, 30)):
        p.blob(ex, ey, 5.5, 2.8, Gd, flat=0.3)
        for k in range(-4, 5, 2):
            p.line(ex + k, ey + 2.5, ex + k, ey + 5, 8)
            p.set(ex + k, ey + 5, 9 if k % 4 else 7)
    # ---- head: bald dome, heavy brow, square beard
    p.blob(45, 23, 4.6, 2.2, [14, 14])                         # stock
    p.blob(45, 15, 7.6, 8.6, S, light=(-0.5, 0.6), flat=1.6)
    p.line(42, 8, 46, 7, 12); p.set(43, 9, 12)                 # shine on the dome
    p.poly([(41, 19), (44, 21), (54, 21), (55, 24), (53, 31), (46, 32), (42, 27)],
           lambda x, y: 2 if x < 44 else (13 if (x + 2 * y) % 9 else 14))       # square beard
    p.line(47, 20, 54, 20, 2); p.line(48, 21, 53, 21, 13)      # moustache
    p.line(49, 23, 53, 23, 1)                                  # mouth in the beard
    p.line(43, 31, 52, 31, 1)
    p.blob(53, 16, 1.8, 1.6, [11, 12])                         # nose
    p.set(54.5, 17, 10)
    p.eye(49, 13, 14, 1, 14, size=1); p.set(50, 14, 1); p.set(49, 14, 1)
    p.line(47, 11.4, 52, 12.4, 1)                              # scowling brow
    p.line(47, 11, 51, 11.6, 10)
    p.set(39, 15, 10); p.set(39, 16, 10); p.set(40, 17, 11)   # ear
    p.line(38, 13, 38, 18, 13)                                 # grey fringe round the back
    # ---- near arm levelling the pistol at the party
    p.tube([(48, 32), (56, 39), (63, 39)], 4.6, 4.0, C, rim=2)
    p.line(59, 36, 60, 42, 8); p.line(60, 36, 61, 42, 8)       # gold cuff
    p.blob(64, 40, 3.2, 2.8, S)
    p.poly([(62, 42), (66, 41), (65, 46), (62, 47)], lambda x, y: 7)   # grip
    p.line(64, 37, 80, 36, 15); p.line(64, 38, 80, 37, 5); p.line(64, 36, 80, 35, 1)   # barrel
    p.line(64, 39, 72, 39, 7)                                  # stock under the barrel
    p.set(80, 35, 1); p.set(81, 36, 1); p.set(81, 37, 1)
    p.set(64, 35, 8); p.set(63, 34, 1)                         # cock
    p.set(70, 37, 8)
    return p.finish(), pal


# ---------------------------------------------------------------------------
# recolours: the Shoals at night (Ch4 drawings in darker, deeper palettes)
# ---------------------------------------------------------------------------
from painted_ch4 import mire_ray, silt_louse, reef_knight  # noqa: E402

night_ray = recolour(mire_ray, ['#06080e',
                                '#121a2a', '#1c283e', '#283a56', '#3a5070', '#567090',   # back, moonlit slate
                                '#c4d2e6',                                             # underside
                                '#0a0c14', '#7cf0e0',                                  # eye dark, eye glow
                                '#4a2a6a', '#9a5ac0',                                  # barb
                                '#121a26', '#8898b0'])                                 # shadow, underside shade
brine_louse = recolour(silt_louse, ['#06080a',
                                    '#1a1624', '#2a2238', '#3e3252', '#58486e', '#7a6890',   # plates
                                    '#dcd8f4',                                             # salt sheen
                                    '#3a4448', '#5c6c6a',                                  # legs
                                    '#5af0c0', '#0a0a10'])                                 # eye, dark
coral_knight = recolour(reef_knight, ['#060406',
                                      '#2a0c1a', '#401426', '#5a1e32', '#7a2c42', '#9c4456',   # coral plates
                                      '#f2cccc',                                             # shine
                                      '#3a2a5a', '#5a4084',                                  # violet crust
                                      '#f0a8b0', '#a86474',                                  # pale coral polyps
                                      '#123440', '#24566a',                                  # deep weed
                                      '#60e4ff', '#1a1020'])                                 # eye glow, tabard


PAINTED_CH5 = {
    'soldier:navy': marine,
    'soldier:red': marine_captain,
    'hound:black': watch_hound,
    'drone:iron': gun_drone,
    'bosun:signal': signal_bosun,
    'shark:shoal': shoal_shark,
    'ray:night': night_ray,
    'louse:brine': brine_louse,
    'knight:coral': coral_knight,
    'soldier_boss:gold': commodore_vash,
}


if __name__ == '__main__':
    import sys
    from PIL import Image
    pics = [f() for f in PAINTED_CH5.values()]
    BG = (30, 34, 52)
    W = sum(c.w * 2 + 8 for c, _ in pics)
    H = max(c.h * 2 for c, _ in pics) + max(c.h for c, _ in pics) + 12
    sheet = Image.new('RGB', (W, H), BG)
    x = 0
    top = max(c.h * 2 for c, _ in pics)
    for c, pal in pics:
        sheet.paste(c.to_image(pal, scale=2, bg=BG), (x, top - c.h * 2))
        sheet.paste(c.to_image(pal, scale=1, bg=BG), (x, H - c.h - 4))   # play size
        x += c.w * 2 + 8
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ch5_enemies.png'
    sheet.save(out)
    print('wrote', out)
