"""Hand-composed battle pictures for Chapter 8 (the Deep Clock): the five
clock enemies, the Regulator (docs/CH8_ENDING.md 7.1) and the Warden, Orla,
the first keeper (7.2), which were sculpt placeholders.

Style as painted_ch7b.py (style review r1): light upper left, rim lower
right, hue-shifted ramps, selective outline, ink #181018, humans at most
1.35x hero height. The Clock's key colour is brass and lantern gold on a
blue-black works; light-eating things are violet-black. Pictures face right.

Run `python3 tools/art/painted_ch8.py out.png [keys]` for a preview sheet.
"""

import math

from painted_ch1 import Paint, _pal

INK = '#181018'
BRASS = ['#583018', '#904820', '#c07828', '#e0b040', '#f0d890']   # lantern-gold ramp, darkest warm


def _gear(p, cx, cy, r, teeth, ramp, hub, rot=0.0, spokes=4):
    """A toothed wheel: a ring of teeth, the rim lit upper left, spokes and a hub."""
    for k in range(teeth):
        a = rot + k * 2 * math.pi / teeth
        x, y = cx + math.cos(a) * (r + 1.2), cy + math.sin(a) * (r + 1.2)
        p.blob(x, y, 1.3, 1.3, ramp[1:])
    p.blob(cx, cy, r, r, ramp)
    p.blob(cx, cy, r * 0.62, r * 0.62, [ramp[0], ramp[0]])        # the open centre
    for k in range(spokes):
        a = rot + k * 2 * math.pi / spokes + 0.4
        p.line(cx, cy, cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7, ramp[2])
    p.blob(cx, cy, max(1.2, r * 0.22), max(1.2, r * 0.22), hub)


# ===========================================================================
# The works
# ===========================================================================
def gear_sentinel(stray=False):
    """A clockwork guard built into the Clock's works: a heavy brass-and-iron
    body on short legs, a great open gear turning in its chest, a riveted
    helm with one lamp eye, a hammer-fist raised."""
    pal = _pal([INK,
                '#1c1c2c', '#2c3040', '#44505c', '#6a7880', '#98a4a8',   # 2-6 iron
                '#583018', '#904820', '#c07828', '#e0b040', '#f0d890',   # 7-11 brass
                '#80e0f0', '#e0f8f8',                                  # 12-13 lamp eye (cold)
                '#3a2418',                                             # 14 brass deep shade
                '#c0c8c8'])                                            # 15 rivet glints
    IR = [2, 3, 4, 5, 6]
    BR = [7, 8, 9, 10, 11]
    p = Paint(60, 62, [IR, BR])
    # legs: short, wide, iron
    p.tube([(22, 44), (18, 52), (17, 58)], 5, 4.4, IR[:4])
    p.tube([(34, 44), (38, 52), (40, 58)], 5.2, 4.6, IR)
    p.blob(16, 59, 6, 2.6, [1, 2, 3]); p.blob(41, 59, 6.2, 2.6, [1, 2, 3])
    # far arm, hanging, a clamp hand
    p.tube([(16, 24), (10, 34), (10, 42)], 4.4, 3.8, IR[:4])
    p.blob(10, 44, 4, 3.4, BR[:4])
    # torso: brass casing, wide shoulders
    p.blob(28, 30, 15, 15, BR, rim=6)
    p.blob(28, 18, 16, 6, IR, rim=6)                               # iron shoulder yoke
    for x in (16, 22, 34, 40):
        p.set(x, 15, 15); p.set(x, 21, 15)
    # the open chest gear
    _gear(p, 28, 32, 8, 12, [14, 8, 9, 10, 11], [5, 6], rot=0.2)
    p.blob(28, 32, 3, 3, [2, 3]); p.set(28, 32, 12)
    # helm: riveted iron dome, one lamp eye
    p.blob(30, 9, 7, 6.5, IR, rim=6)
    p.line(23, 10, 37, 10, 2)
    p.blob(34, 10, 2.2, 1.6, [12, 13]); p.set(35, 10, 13)
    for x in (25, 28, 31):
        p.set(x, 5, 15)
    if stray:
        # a stray: the hammer arm torn off at the shoulder, a sparking stump and loose cable, the helm knocked
        # askew (sprite review r2: it had the Gear Sentinel's exact pixels)
        p.blob(43, 22, 4.6, 4.0, IR, rim=6)
        p.blob(46, 23, 2.2, 2.4, [1, 14])
        p.line(46, 24, 50, 30, 3); p.line(50, 30, 49, 35, 2)
        for (x, y) in ((49, 20), (51, 22), (50, 18), (52, 25)):
            p.set(x, y, 13)
        p.set(48, 21, 12)
        p.line(22, 3, 36, 6, 1)                                   # a dent across the helm
        return p.finish(), pal
    # near arm: a hammer fist raised toward the party
    p.tube([(40, 22), (48, 18), (52, 10)], 4.6, 4.0, IR, rim=6)
    p.blob(53, 7, 6, 5, BR, rim=6)
    p.line(48, 5, 58, 5, 7); p.line(48, 9, 58, 9, 7)
    return p.finish(), pal


def clock_wisp():
    """A kept light gone wrong, caught in a watch-case: a pale gold flame
    inside a round glass with a tiny dial, the case's hinge lid flung open,
    a broken chain hanging. Floats."""
    pal = _pal([INK,
                '#583018', '#904820', '#c07828', '#e0b040',              # 2-5 case brass
                '#f0d890', '#f8f0d0',                                  # 6-7 flame light
                '#d08040', '#f0a850',                                  # 8-9 flame body
                '#2a2440', '#4a4870', '#8888b0',                       # 10-12 glass (cool)
                '#e8e0c0',                                             # 13 dial face
                '#301c20',                                             # 14 dial ink
                '#c8c8d0'])                                            # 15 glass glint
    p = Paint(40, 48, [[2, 3, 4, 5], [10, 11, 12]])
    # broken chain hanging below
    for k in range(5):
        p.blob(19 - k * 0.4, 36 + k * 2.4, 1.0, 1.2, [2, 4])
    # the case: a ring of brass around glass
    p.blob(20, 22, 13, 13, [2, 3, 4, 5, 6], rim=3)
    p.blob(20, 22, 10.5, 10.5, [10, 11, 12], flat=0.9)
    # the flame inside, rising, licking past the glass top
    # (sprite review r3 P3-16: a bigger, simpler flame with a white-hot heart; the tiny dial in it read as
    # noise at 1x and is gone)
    p.blob(20, 24, 7.5, 9, [8, 9, 6, 7], flat=0.3)
    p.poly([(15, 20), (20, 4), (25, 20)], 9)
    p.poly([(17.5, 21), (20.5, 8), (23, 21)], 6)
    p.blob(20, 25, 3.0, 4.0, [7, 7])
    # glass glint
    p.line(12, 17, 14, 14, 15); p.set(13, 19, 15)
    # winding crown and the flung-open lid (upper right, edge on)
    p.blob(20, 8, 2.4, 1.8, [3, 4, 5])
    p.poly([(29, 8), (38, 2), (39, 5), (31, 11)], 4)
    p.line(30, 9, 38, 3, 6)
    return p.finish(), pal


def pendulum():
    """One of the Clock's great pendulums come loose: a long rod swinging from
    a hanger, a heavy brass bob with a knife edge, caught mid-swing toward the
    party with a blur of the arc behind it."""
    pal = _pal([INK,
                '#583018', '#904820', '#c07828', '#e0b040', '#f0d890',   # 2-6 brass bob
                '#2c3040', '#44505c', '#6a7880', '#98a4a8',              # 7-10 steel rod/hanger
                '#d8e0e8',                                             # 11 knife edge
                '#3a3450', '#5a5478',                                  # 12-13 motion arc
                '#80e0f0',                                             # 14 a cold jewel
                '#3a2418'])
    BR = [2, 3, 4, 5, 6]
    p = Paint(48, 66, [BR, [7, 8, 9, 10]])
    # motion arc: a dithered trail of the bob's path behind it (pivot 22,4)
    for k in range(26):
        a = math.radians(64 + k * 1.6)
        x, y = 22 + math.cos(a) * 52, 4 + math.sin(a) * 52
        if k % 2 == 0:
            p.set(x, y, 13 if k < 12 else 12); p.set(x, y + 1, 12)
    # hanger: an iron bracket with a pivot
    p.poly([(14, 0), (30, 0), (27, 5), (17, 5)], 8)
    p.line(14, 0, 30, 0, 10)
    p.blob(22, 4, 2.4, 2.4, [7, 9, 10]); p.set(22, 4, 1)
    # rod: angled toward the party (swinging right)
    x0, y0, x1, y1 = 22, 5, 34, 46
    # a gridiron rod (Ch7-8 quality pass): two outer bars and a lit centre bar, tied by cross straps
    for dx, c in ((-3, 8), (0, 10), (3, 8)):
        p.line(x0 + dx, y0 + 2, x1 + dx, y1, c)
    p.line(x0 + 1, y0 + 1, x1 + 1, y1, 9)
    for k in range(1, 6):
        f = k / 6
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        p.line(round(x - 4), round(y), round(x + 4), round(y), 7)
        p.set(round(x - 4), round(y), 10)
    # the bob: a heavy lens of brass, knife edge forward, a clock face that has woken
    p.blob(35, 53, 12, 12, BR, rim=3, gloss=0.3)
    # a pale steel dial with its hands and one cold jewel at the pivot (Ch8 art r6: the orange face with
    # two eyes and a slot mouth read as a jack-o'-lantern)
    p.blob(35, 53, 8, 8, [9, 10, 11])
    for k in range(12):                                            # hour marks
        a = k * math.pi / 6
        p.set(round(35 + math.cos(a) * 6.5), round(53 + math.sin(a) * 6.5), 7 if k % 3 else 1)
    p.line(35, 53, 35, 47, 1); p.line(35, 53, 39, 55, 1)            # the hands, stopped
    p.blob(35, 53, 1.4, 1.4, [14, 14])
    p.line(46, 46, 45, 60, 11); p.line(47, 48, 46, 58, 11); p.line(48, 50, 47, 56, 6)
    return p.finish(), pal


def hollow_keeper(lost=False):
    """A keeper who went into the Clock and never came out: a long grey keeper's
    coat gone threadbare, hood up and empty but for two cold lights, holding a
    lantern with no flame in it, the other hand reaching. Hero proportions."""
    pal = _pal([INK,
                '#1c1828', '#2c2840', '#443e5c', '#625c7c', '#8a86a0',   # 2-6 grey-violet coat
                '#100c18',                                             # 7 hood void
                '#80e0f0', '#e0f8f8',                                  # 8-9 eye lights
                '#583018', '#904820', '#c07828', '#e0b040',              # 10-13 lantern brass
                '#3a4460',                                             # 14 lantern glass, dark
                '#b0a8c0'])                                            # 15 hand (pale)
    C = [2, 3, 4, 5, 6]
    p = Paint(40, 52, [C, [10, 11, 12, 13]])
    # coat: long, ragged hem, slightly hunched
    p.poly([(12, 18), (26, 18), (32, 48), (28, 46), (25, 50), (21, 46), (17, 50), (13, 46), (8, 49)],
           lambda x, y: 3 if x < 19 else 4)
    p.blob(19, 24, 8, 10, C, rot=0.15, rim=6)
    for y in range(28, 48, 5):                                      # fold lines
        p.line(18, y, 20, y + 4, 2)
    # far arm reaching forward, pale hand
    p.tube([(14, 20), (10, 28), (8, 34)], 2.8, 2.4, C[:4])
    # hood: up, empty, two lights
    p.blob(21, 10, 7, 8, C, rim=6)
    p.blob(23, 11, 4.2, 5, [7, 7])
    p.set(23, 10, 8); p.set(26, 10, 8); p.set(23, 9, 9); p.set(26, 9, 9)
    if lost:
        # a Lost Keeper: the lantern held high and still burning (a sick green), the coat torn short on the
        # near side (sprite review r2: it had the Hollow Keeper's exact pixels)
        for x in range(22, 33):
            for y in range(40, 52):
                p.set(x, y, 0)
        p.poly([(20, 38), (31, 38), (30, 42), (27, 40), (25, 44), (22, 41), (20, 44)], lambda x, y: 4)
        p.tube([(26, 18), (31, 12), (32, 5)], 3.0, 2.6, C, rim=6)
        p.blob(32, 4, 1.8, 1.6, [15, 15])
        p.line(32, 6, 32, 8, 10)
        p.blob(32, 14, 3.6, 4.6, [10, 11, 12, 13])
        p.blob(32, 14, 2.2, 3.0, [8, 9])
        p.line(29, 10, 35, 10, 12); p.line(29, 19, 35, 19, 11)
        p.set(8, 35, 15); p.set(7, 35, 15)
        return p.finish(), pal
    # near arm: the lantern held out, unlit
    p.tube([(26, 18), (31, 25), (32, 31)], 3.0, 2.6, C, rim=6)
    p.blob(32, 32, 1.8, 1.6, [15, 15])
    p.line(32, 33, 32, 35, 10)
    p.blob(32, 40, 3.6, 4.6, [10, 11, 12, 13])
    p.blob(32, 40, 2.2, 3.0, [14, 14])
    p.line(29, 36, 35, 36, 12); p.line(29, 45, 35, 45, 11)
    p.set(8, 35, 15); p.set(7, 35, 15)
    return p.finish(), pal


def light_eater():
    """A thing that lives on kept light: a heavy violet-black mass pooled on
    the floor, a ring of mouths along its front, glints of swallowed light
    showing through its skin, and motes of gold being drawn into it."""
    pal = _pal([INK,
                '#140c1c', '#22142c', '#341c40', '#4a2a58', '#6a4478',   # 2-6 void skin
                '#100c18',                                             # 7 mouths
                '#e0b040', '#f0d890', '#f8f0d0',                       # 8-10 swallowed light
                '#8a6aa0',                                             # 11 sheen
                '#c07828', '#583018', '#2a1830', '#c8b8d8'])
    V = [2, 3, 4, 5, 6]
    p = Paint(60, 44, [V])
    # the mass: a slumped dome with a lobe forward
    p.blob(28, 28, 22, 14, V, rim=11)
    p.blob(44, 32, 10, 9, V, rim=11)
    p.blob(28, 39, 22, 4, [1, 2], flat=0.9)
    # sheen on the lit top left
    p.line(16, 17, 24, 14, 11); p.set(14, 19, 11)
    # swallowed lights inside (glimmering through)
    for (x, y, c) in ((20, 26, 8), (30, 22, 9), (25, 32, 8), (36, 28, 10), (14, 30, 8)):
        p.set(x, y, c); p.set(x + 1, y, 12)
    # a pseudopod rising from the forward lobe toward the party, a gaping mouth at its tip (Ch7-8 pass:
    # the mass read as a plain blob)
    p.tube([(42, 30), (48, 20), (52, 10)], 6.0, 3.6, V, rim=11)
    p.blob(53, 8, 5.4, 4.6, V, rim=11)
    p.blob(55, 8, 3.2, 2.6, [7, 7])
    for x in (53, 55, 57):
        p.set(x, 6, 15); p.set(x + 1, 10, 15)
    p.set(56, 8, 9)
    # mouths along the front: dark ovals with pale teeth
    for (x, y) in ((40, 26), (47, 32), (52, 37), (44, 38), (34, 34)):
        p.blob(x, y, 3.0, 1.8, [7, 7])
        p.set(x - 2, y - 1, 15); p.set(x, y - 1, 15); p.set(x + 1, y + 1, 15)
    # motes of gold drawn in from the right, smaller as they near
    for (x, y, c) in ((58, 18, 10), (55, 22, 9), (53, 26, 8), (59, 27, 9), (56, 31, 8)):
        p.set(x, y, c)
    p.set(59, 17, 9)
    return p.finish(), pal


# ===========================================================================
# Bosses
# ===========================================================================
def regulator():
    """The Regulator, the Clock's governor (CH8_ENDING 7.1): a tall brass
    spindle on a pedestal, two flyball arms flung out on their linkages, a
    big balance wheel set across its middle, and a lamp-glass crown where the
    light of the works is kept regular."""
    pal = _pal([INK,
                '#3a2418', '#583018', '#904820', '#c07828', '#e0b040', '#f0d890',   # 2-7 brass
                '#1c1c2c', '#2c3040', '#44505c', '#6a7880', '#98a4a8',              # 8-12 iron
                '#80e0f0', '#e0f8f8',                                             # 13-14 lamp
                '#d0d8d8'])                                                       # 15 steel glint
    BR = [2, 3, 4, 5, 6, 7]
    IR = [8, 9, 10, 11, 12]
    p = Paint(76, 98, [BR, IR])
    cx = 38
    # pedestal: a stepped iron base
    p.poly([(18, 92), (58, 92), (54, 84), (22, 84)], lambda x, y: 9 if x < cx else 10)
    p.line(18, 92, 58, 92, 8); p.line(22, 84, 54, 84, 12)
    p.poly([(26, 84), (50, 84), (46, 78), (30, 78)], lambda x, y: 10 if x < cx else 11)
    # the spindle: a tall brass column
    p.tube([(cx, 80), (cx, 20)], 3.6, 3.0, BR)
    for y in range(26, 78, 8):
        p.line(cx - 3, y, cx + 3, y, 3)
    # the balance wheel across the middle (seen tilted: an ellipse ring)
    for k in range(48):
        a = k * 2 * math.pi / 48
        x, y = cx + math.cos(a) * 24, 56 + math.sin(a) * 6
        p.blob(x, y, 1.6, 1.6, BR[2:] if math.sin(a) < 0.2 else BR[1:4])
    for a in (0.3, 1.9, 3.5, 5.1):
        p.line(cx, 56, cx + math.cos(a) * 22, 56 + math.sin(a) * 5.5, 4)
    p.blob(cx, 56, 3, 2.4, [3, 5, 6])
    # the collar where the arms hinge
    p.blob(cx, 30, 6, 3.4, IR, rim=9)
    # flyball arms: linkages out from the collar, heavy brass balls flung wide
    for side in (-1, 1):
        bx, by = cx + side * 28, 30
        p.line(cx + side * 3, 28, bx, by - 6, 11)          # upper link
        p.line(cx + side * 3, 29, bx, by - 5, 10)
        p.line(cx + side * 2, 44, bx, by - 3, 10)          # lower link from the sleeve
        p.blob(cx, 44, 4, 2.2, IR)
        p.blob(bx, by - 4, 7, 7, BR, rim=3)
        p.set(bx - 2, by - 7, 7)
    # the crown: a lamp-glass held in brass claws, cold light
    p.blob(cx, 14, 6.5, 7.5, [13, 14], flat=0.2)
    for k in range(4):
        a = math.pi + k * math.pi / 3
        p.line(cx, 22, cx + math.cos(a) * 8, 14 + math.sin(a) * 8 - 2, 4)
    p.blob(cx, 22, 5, 2.2, BR)
    p.blob(cx, 5, 2.4, 2.0, BR)
    p.line(cx - 2, 11, cx - 1, 9, 15)
    return p.finish(), pal


def the_warden(variant='warden'):
    """The Warden (CH8_ENDING 7.2): Orla, the first keeper, a woman made of
    light and brass sitting very still in the keeper's chair at the heart of
    the Clock, hands on the arms, four arms of the Clock folded behind her
    like a beetle's legs. Kept lights glimmer in her body. The chair's back
    is a dial."""
    pal = _pal([INK,
                '#3a2418', '#583018', '#904820', '#c07828', '#e0b040', '#f0d890',   # 2-7 brass
                '#1c1c2c', '#2c3040', '#44505c', '#6a7880',                         # 8-11 iron arms
                # (sung, Ch8 art r31: 9-10 are her skin, shade and mid; enemy_gfx VERSE_PALS warms them per verse)
                '#d0e8f0', '#f8f8f0',                                             # 12-13 her light
                '#80b8e0',                                                        # 14 light shade (cool)
                '#e8e0c0' if variant != 'song' else '#788294'])                  # 15 dial face
    # (Ch8 art r30: the sung gold face read as a mask in the halo's own hue: the sung dial face is cool pewter, so
    # her face and the warming robe stand off it at every verse; r31: a mid pewter, darker than her skin)
    BR = [2, 3, 4, 5, 6, 7]
    IR = [8, 9, 10, 11]
    L = [14, 12, 13]
    if variant == 'song':
        pal[9] = (0xa0, 0x88, 0x88); pal[10] = (0xe0, 0xc8, 0xc0)   # cool pale skin (verse 0: the gown is blue)
        IR = [8, 8, 11, 11]                                            # the clamps keep to 8 and 11
    p = Paint(104, 100, [BR, IR, L])
    cx = 52
    # four Clock arms folded behind, like a beetle's legs (two each side)
    for side in (-1, 1):
        for j, (y0, ang) in enumerate(((30, -0.9), (52, 0.5))):
            sx = cx + side * 10
            ex = cx + side * (40 + j * 4)
            ey = y0 + ang * 14
            # Ch8 art r26 (sung: the navy legs read as cage bars across her shoulders): dark brass when sung
            LR = IR if variant != 'song' else [2, 3, 4, 5]
            p.tube([(sx, y0), ((sx + ex) / 2 + side * 6, y0 - 10 + j * 6), (ex, ey)], 3.2, 2.2, LR)
            p.tube([(ex, ey), (ex - side * 6, ey + 14)], 2.2, 1.4, LR)
            p.line(ex - side * 6, ey + 14, ex - side * 9, ey + 18, 11 if variant != 'song' else 5)
    # the chair back: a great dial behind her
    p.blob(cx, 40, 34, 34, BR, rim=3)
    p.blob(cx, 40, 30, 30, [15, 15])
    for k in range(12):                                             # hour marks
        if variant == 'song' and k in (0, 1, 5, 6):                 # r28: the 3/4/8/9 ticks ran into her head
            continue                                                # and sleeves
        a = k * math.pi / 6
        p.line(cx + math.cos(a) * 25, 40 + math.sin(a) * 25, cx + math.cos(a) * 28, 40 + math.sin(a) * 28, 2)
    for k in range(60):
        a = k * math.pi / 30
        p.set(cx + math.cos(a) * 29, 40 + math.sin(a) * 29, 4)
    # the dial's hands, stopped at the keeper's hour
    if variant == 'song':       # Ch8 art r23 (hands behind her head read as spokes through it): stopped at half
        p.line(cx, 40, cx - 2, 66, 2); p.line(cx, 40, cx + 3, 62, 2)   # past six, hidden behind her body
    else:
        p.line(cx, 40, cx - 18, 18, 2); p.line(cx, 40, cx + 24, 30, 2)
    # the chair: arms and seat in brass
    p.poly([(28, 70), (76, 70), (80, 92), (24, 92)], lambda x, y: 3 if x < cx else 4)
    p.line(24, 92, 80, 92, 2)
    p.tube([(26, 66), (30, 72), (30, 86)], 3.2, 3.0, BR)
    p.tube([(78, 66), (74, 72), (74, 86)], 3.4, 3.2, BR)
    p.blob(26, 64, 4, 3, BR); p.blob(78, 64, 4, 3, BR)
    # Orla: light given a body, sitting upright, robe falling over the seat
    # (Ch8 art r3: she read as a flat pale cut-out) the robe in four values, lit from the upper left, deep
    # folds in the iron grey, and a warm rim from the gold dial behind her on both edges
    def robe(x, y):
        t = (x - 34 - (y - 56) * 0.2) / 36.0
        return 13 if t < 0.18 else 12 if t < 0.5 else 14 if t < 0.82 else 11
    if variant == 'song':
        # Ch8 art r40 (the sung robe read as a stiff trapezoid with a hard hem): the lap swells over her knees,
        # the skirt falls and flares, and the hem dips at each fold's foot and pools at the sides
        import math as _m
        hem = [(x, 87.0 + 1.0 * _m.cos((x - cx) * 2 * _m.pi / 11.0 + 0.4) + 1.8 * (abs(x - cx) / 20.0) ** 2)
               for x in [33 + i * 0.5 for i in range(int((71 - 33) / 0.5) + 1)]]
        left, right = SUNG_SKIRT_L, SUNG_SKIRT_R
        p.poly(left + hem + right, robe)
    else:
        p.poly([(40, 56), (64, 56), (70, 86), (34, 86)], robe)
    folds = ((44, 60, 41, 85, 14), (50, 62, 49, 85, 14), (57, 61, 60, 85, 11), (62, 64, 66, 85, 11), (47, 70, 45, 85, 12))
    if variant == 'song':    # Ch8 art r24: the dark iron folds read as bars across the sung dress; two soft ones
        folds = ((44, 62, 42, 85, 14), (60, 64, 63, 85, 14))
    for (x0, y0, x1, y1, c) in folds:
        p.line(x0, y0, x1, y1, c)
    if variant != 'song':
        p.line(34, 86, 70, 86, 11)
    for y in range(57, 86, 2) if variant != 'song' else ():        # warm rim, both edges (the dial light)
        xl = 40 - (y - 56) * 6 / 30.0
        xr = 64 + (y - 56) * 6 / 30.0
        p.set(xr, y, 6); p.set(xl, y + 1, 5)
    p.blob(cx, 52, 10, 12, [14 if variant == 'song' else 11, 14, 12, 13], rim=6)   # r23: no cold grey chevron when sung (it stayed grey at gold)
    # brass at her: a keeper's collar and a lantern pin, seams of brass in her
    p.line(cx - 6, 43, cx + 6, 43, 5); p.set(cx, 44, 6)
    if variant != 'song':        # (Ch8 art r25: on the sung robe the dark seams read as blood drips)
        p.line(cx - 4, 60, cx - 1, 78, 5); p.line(cx + 5, 60, cx + 7, 80, 4)
    # kept lights glimmering inside her (gold motes; r26: not when sung, the specks read as noise on the dress)
    for (x, y) in () if variant == 'song' else ((cx - 3, 52), (cx + 4, 56), (cx - 6, 66), (cx + 2, 70), (cx + 8, 74), (cx - 2, 80)):
        p.set(x, y, 6); p.set(x + 1, y, 7)
    # her arms resting on the chair arms
    if variant == 'song':       # sprite review r13 (T-pose arms, 3/3): upper arms hang at her sides, the
        p.tube([(cx - 10, 46), (cx - 15, 55), (cx - 16, 61), (31, 66)], 2.8, 2.4, L)  # forearms rest along the
        p.tube([(cx + 10, 46), (cx + 15, 55), (cx + 16, 61), (73, 66)], 2.8, 2.4, L)  # chair arms
    else:
        p.tube([(cx - 9, 46), (cx - 18, 56), (30, 64)], 2.8, 2.4, L)
        p.tube([(cx + 9, 46), (cx + 18, 56), (74, 64)], 2.8, 2.4, L)
    # head: a calm face of light, hair of brass wire swept back
    if variant == 'song' and False:     # (r40: the curved sung robe gets its edge in _paint_sung_body)
        for y in range(57, 86):
            xl = 40 - (y - 56) * 6 / 30.0
            xr = 64 + (y - 56) * 6 / 30.0
            p.set(xl - 1, y, 8); p.set(xr + 1, y, 8)
    # Ch8 art r29 (the sung face still read small and minimal, 3/3): her head is drawn 1.3x about the chin, so
    # the face is ~17 px tall at 1x with room for lids, lashes, cheek and fringe
    k = 1.3 if variant == 'song' else 1.0
    ax, ay = cx + 1, 40

    def T(x, y):
        return ax + (x - ax) * k, ay + (y - ay) * k

    def S(x, y, c, w=1):                     # a feature mark: w px wide at the head's scale
        X, Y = T(x, y)
        for i in range(max(1, int(round(w * k)))):
            p.set(round(X) + i, round(Y), c)

    def L(x0, y0, x1, y1, c):
        (a0, b0), (a1, b1) = T(x0, y0), T(x1, y1)
        p.line(a0, b0, a1, b1, c)

    if variant != 'song':        # (the sung head is a hand-drawn map pasted after the paint: SUNG_HEAD)
        X, Y = T(cx + 1, 32)
        p.blob(X, Y, 6.5 * k, 8 * k, [14, 12, 13], rim=6)
        p.poly([T(*q) for q in [(cx - 7, 32), (cx - 5, 24), (cx + 4, 23), (cx + 8, 27), (cx + 1, 26), (cx - 3, 34)]], 5)
        for kk in range(4):                                         # brass-wire hair falling behind, lit strands
            x0 = cx - 5 + kk * 2
            L(x0, 26, x0 - 4, 42, 4 if kk % 2 else 5)
        L(cx - 4, 25, cx + 5, 24, 6); S(cx - 6, 30, 6)
        if variant == 'warden':                                     # the Warden: eyes open, cold
            p.line(cx + 1, 30, cx + 3, 30, 1); p.line(cx + 5, 30, cx + 7, 30, 1)
            p.set(cx + 2, 31, 11); p.set(cx + 6, 31, 11); p.set(cx + 3, 31, 13); p.set(cx + 7, 31, 13)
        S(cx + 5, 34, 14)                                           # nose shade
        p.line(cx + 3, 37, cx + 5, 37, 10)
    X, Y = T(cx + 1, 18)
    p.blob(X, Y, 3.4, 2.0, BR)                                      # a keeper's lamp-crown
    X, Y = T(cx + 1, 16)
    p.set(X, Y, 13)
    if variant == 'song':
        # Orla held in the machine (phase 3): iron clamps shut over her wrists, cables from the dial into her
        # back and collar, the kept lights crowding to the surface of her
        # (sprite review r13: the navy clamp blobs read as black lumps) narrow brass cuffs round her wrists
        for (x, y) in ((32, 66), (72, 66)):
            p.poly([(x - 1.5, y - 3.5), (x + 1.5, y - 3.5), (x + 1.5, y + 3), (x - 1.5, y + 3)], 4)
            p.line(x - 1, y - 3, x - 1, y + 2, 6); p.line(x + 1.5, y - 3, x + 1.5, y + 2, 3)
        # (Ch8 art r22: the two inner cables crossed her face and body like cracked glass) all four now run
        # from the dial rim to her shoulders and the chair arms, outside her silhouette
        # (Ch8 art r23: cables to her head and shoulders still read as dial spokes through her) two short cables
        # from the dial's sides to the wrist clamps, nowhere near her head
        # (r26: the cables read as cage bars and the kept-light specks as noise on the dress: clamps only)
    return p.finish(), pal


def _clock_pendulum(w, h, cx, ramp_pal, iron=(8, 9, 10, 11)):
    """The case pendulum hung under the keeper's chair: an iron hanger, a gridiron rod and a lit brass bob.
    Drawn on its own strip so no other picture pixel shares its scanlines (bt_motion shears those lines)."""
    i8, i9, i10, i11 = iron                    # (sung: 9-10 are her skin, so the iron keeps to 8 and 11)
    p = Paint(w, h, [[2, 3, 4, 5, 6, 7], list(iron)])
    p.poly([(cx - 9, 0), (cx + 9, 0), (cx + 5, 4), (cx - 5, 4)], lambda x, y: i9 if x < cx else i10)
    p.blob(cx, 4, 2.6, 2.6, [i8, i10, i11]); p.set(cx, 4, 1)
    for dx, c in ((-2, i9), (0, i11), (2, i9)):
        p.line(cx + dx, 6, cx + dx, h - 14, c)
    for y in range(10, h - 14, 6):
        p.line(cx - 3, y, cx + 3, y, 4)
    p.blob(cx, h - 8, 7.5, 7.0, [2, 3, 4, 5, 6, 7], rim=3, gloss=0.3)
    p.blob(cx, h - 8, 3.2, 3.0, [3, 5, 6])
    p.set(cx, h - 8, 13); p.set(cx - 3, h - 11, 7)
    return p.finish()


# the swing for bt_motion (EnemyGfxTable bytes 14-15): pivot line from the picture top, shear k
WARDEN_SCALE = 1.1
WARDEN_PEND_H = 34
PENDULUM = {}


# Sung Orla's head (sprite review r11 P1, 3/3: the bronze-haired near-profile read as a different woman from her
# blonde, braided field sprite and portrait; the face read flat): hand-drawn in screen pixels, pasted over the
# painted picture at SUNG_HEAD_AT. A 3/4 head like the portrait: blonde hair (brass 5, lit 6, shade 4) parted and
# swept right, the braid down her right side, dark brass edge (3) against the pewter dial, skin 9/10 (the verses
# warm them), dark irises with a catch-light, brows, a nose shadow and the open singing mouth.
# o 3 edge, d 4, h 5, H 6 hair, S 9 / s 10 skin, k 1 iris, w 13 catch-light, m 2 mouth; ' ' = the dial (15).
SUNG_HEAD_AT = (44, 19)
# sprite review r13 (3/3: dot eyes, flat skin oval, stalk neck): a taller face (chin at y 40, so the neck is 3 rows),
# shaped brows, 4 px eyes (lash line, white, iris, lower lid), a nose bridge and tip shadow, a soft jaw
SUNG_HEAD = [
    "         oooooooo         ",
    "       oohhHHHHHhhoo      ",
    "      ohhHHHHHHHHHhho     ",
    "     ohhHHHHhhhhHHHhho    ",
    "    ohhHHhhhhhhhhhHHhho   ",
    "    ohHhhhhddddddhhhHhho  ",
    "   ohhhhhddsssssddhhhhho  ",
    "   ohhhhdSsssssssssddhhho ",
    "   ohhhdSsssssssssssssdho ",
    "   ohhdSssssssssssssssdho ",
    "   ohhdSsdddsssssdddssso  ",
    "   ohhdSsssssssssssssssso ",
    "   ohhdSkkkksssssskkkksso ",
    "   ohhdSwmwmSsssssmwmwsso ",
    "   ohhdSsmmSsssssssSmmsso ",
    "   ohhhdSsssssssssssssso  ",
    "   ohhhdSssssssSssssssso  ",
    "   ohhhdSsssssSSssssssso  ",
    "   ohhhodSsssssssssssso   ",
    "   ohhho dSssssssssSSo    ",
    "   ohhho  oSssssssSSo     ",
    "   ohhho   ooSSSSSoo      ",
    "   ohhho    oSsssSo       ",
    "   ohhho    oSsssSo       ",
    "    ohho   oSssssSSo      ",
]
# the braid's continuation over her right shoulder, below the map: (x, y, colour)
SUNG_BRAID = [(x + (y - 44) // 4, y, c) for y in range(44, 53)
              for x, c in zip(range(48, 52), (3,) + ((6, 5), (4, 6), (4, 4))[(y - 44) % 3] + (3,))]
SUNG_PLAIT = ('oHhdo', 'ohdHo', 'odhdo')
SUNG_CODES = {'o': 3, 'd': 4, 'h': 5, 'H': 6, 'S': 9, 's': 10, 'k': 1, 'w': 13, 'm': 2, ' ': 15}
# the expressions, as (row, column, text) patches on the map. r13: 2-3 expressions that build across the verses:
# 0 at rest (lips closed), 1 sorrowful (a held note, brows tilted in; verses 1-2), 2 joyful (open, cheeks lifting
# the lower lids; verses 3-4). The eyes keep their place (r36/r38: moved or closed eyes read as winks and turns).
SUNG_FACES = {
    0: [(18, 12, 'smms')],
    1: [(18, 12, 'mmm'), (19, 12, 'mmm'), (20, 12, 'SSS'), (9, 11, 'd'), (10, 8, 'ddds'), (9, 16, 'd'), (10, 16, 'sddd')],
    2: [(17, 11, 'm'), (17, 15, 'm'), (18, 11, 'smmms'), (19, 12, 'SSS')],
}


def _sung_head_rows(pose):
    """The map for an expression (SUNG_FACES). BtActSing shows 1 or 2 (by verse) on alternate pages, 0 between."""
    rows = [r for r in SUNG_HEAD]
    # sprite review r12 (the braid read as flat stripes): lobes of plait, each lit at its top, shaded below
    for j in range(18, 25):
        k = rows[j].index('o')
        rows[j] = rows[j][:k] + SUNG_PLAIT[(j - 18) % 3] + rows[j][k + 5:]
    for j, i, t in SUNG_FACES[pose]:
        rows[j] = rows[j][:i] + t + rows[j][i + len(t):]
    return rows


# the sung robe's sides in paint coordinates (x1.1 = picture pixels): the lap over her knees, the skirt flaring
SUNG_SKIRT_L = [(40, 56), (39, 60), (37.8, 64), (37, 67.5), (37.2, 71), (35.8, 77), (34.2, 82), (33, 86)]
SUNG_SKIRT_R = [(71, 86), (69.8, 82), (68.4, 77), (67.2, 71), (67.4, 67.5), (66.6, 64), (65.2, 60), (64, 56)]


def _skirt_edges(y):
    """The robe's left and right edge on picture row y (from SUNG_SKIRT_L/R), or None above or below them."""
    def at(pts, Y):
        pts = sorted(pts, key=lambda q: q[1])
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if y0 <= Y <= y1:
                return x0 + (x1 - x0) * (Y - y0) / max(1e-6, y1 - y0)
        return None
    Y = (y + 0.5) / WARDEN_SCALE
    l, r = at(SUNG_SKIRT_L, Y), at(SUNG_SKIRT_R, Y)
    return None if l is None or r is None else (l * WARDEN_SCALE, r * WARDEN_SCALE)


SUNG_ROBE = (11, 14, 12, 13)               # her robe ramp, dark to light (the verses warm all four)
SUNG_HANDS_AT = ((29, 73), (80, 73))       # left, right: just under the wrist clamps, over the chair arms' fronts
SUNG_HAND = [                              # her left hand (screen left), fingers curled over the arm; mirrored
    " oooo  ",
    "osssSo ",
    "osssSSo",
    "oSsSsSo",
    " oSoSo ",
]


def _paint_sung_body(c):
    """Sprite review r12 P1 (sung Orla the crudest boss painting: slab robe with a white blob, no hands): her
    robe re-shaded inside its painted silhouette, lit from the upper left. Shoulders, a brass girdle at the
    waist, the lap catching light, the dip between her knees and folds fanning down the skirt, each fold in
    every step of the ramp; the sleeves shaded as tubes; her hands (skin 9/10, warmed with the face) resting
    over the chair arms' fronts below the wrist clamps."""
    import math
    cx = 57
    ROBE = set(SUNG_ROBE)
    def q(v):
        return SUNG_ROBE[max(0, min(3, int(v * 4)))]
    for y in range(44, 96):
        row = c.px[y]
        # the body run: the robe pixels joined to the centre column
        if row[cx] not in ROBE and row[cx] not in (5, 6, 7):
            continue
        xl = cx
        while xl > 0 and (row[xl - 1] in ROBE or row[xl - 1] in (5, 6) and y < 48):
            xl -= 1
        xr = cx
        while xr < c.w - 1 and (row[xr + 1] in ROBE or row[xr + 1] in (5, 6) and y < 48):
            xr += 1
        if y >= 48:
            # (shoulders: the arms join the body here; keep the body to the bodice width)
            hw = min(cx - xl, xr - cx, 9 + (y - 48) * 1.2 if y < 56 else 99)
            xl, xr = max(xl, int(cx - hw)), min(xr, int(cx + hw))
            e = _skirt_edges(y)
            if e:                                               # (r40: and the forearms off the lap)
                xl, xr = max(xl, int(round(e[0]))), min(xr, int(round(e[1])) - 1)
        for x in range(xl, xr + 1):
            if row[x] not in ROBE:
                continue
            t = (x - xl) / max(1.0, xr - xl)
            v = 0.95 - 0.8 * t if y < 63 else 0.9 - 0.72 * t
            if y < 52:                                          # shoulders take the light
                v += 0.12
            if 63 <= y <= 69:                                   # the lap, the thighs coming forward
                v += 0.08 - 0.02 * (y - 63)
                if y == 69:
                    v -= 0.15                                   # under the knees
            dl = 0
            if 64 <= y <= 72 and x == cx:   # the dip between her knees
                dl = -1
            if 68 <= y <= 73 and abs(abs(x - cx) - 6) <= 2:     # r40: her knees catch the light
                dl = 1
            for y0, sag, hw in ((73, 4.0, 7.5), (77, 6.0, 9.5)):  # r40: the cloth sags in U folds between them
                if abs(x - cx) < hw:
                    yu = round(y0 + sag * (1 - ((x - cx) / hw) ** 2))
                    dl = -1 if y == yu else 1 if y == yu - 1 else dl
            if y >= 70:                                         # skirt folds fanning from the knees: each a
                for d, y0 in ((-12, 74), (-7, 71), (4, 72), (9, 71), (13, 76)):   # shadow line one step down
                    if y >= y0:                                 # with a lit edge one step up on its left
                        fx = round(cx + d * (1.0 + (y - 70) / 34.0))
                        dl = -1 if x == fx else 1 if x == fx - 1 else dl
            if 52 <= y <= 60:                                   # bodice: one soft crease each side of the chest
                v -= 0.22 * math.exp(-((abs(x - cx) - 6) / 1.2) ** 2) * (1 if y > 54 else 0.5)
            row[x] = SUNG_ROBE[max(0, min(3, int(v * 4) + dl))] if y > 62 else q(v)
        if y in (61, 62):                                       # the keeper's brass girdle
            for x in range(xl + 1, xr):
                if row[x] in ROBE:
                    row[x] = (6 if x < cx - 6 else 5 if x < cx + 6 else 4) if y == 61 else 3
        # the sleeves: the robe pixels left and right of the body run, shaded as tubes lit from above-left
        for side, rng in ((-1, range(xl - 1, 20, -1)), (1, range(xr + 1, c.w - 20))):
            run = [x for x in rng if row[x] in ROBE]
            if not run:
                continue
            a, b = min(run), max(run)
            for x in run:
                t = (x - a) / max(1.0, b - a)
                v = (0.9 - 0.7 * t) if side < 0 else (0.75 - 0.65 * t)
                if y < 58:
                    v += 0.1
                if 62 <= y <= 64:                               # the elbow crease
                    v -= 0.3
                row[x] = q(v)
    # r40: the curved skirt's edges and hem (the paint draws none for the sung robe): a dark line outside the
    # left edge, the dial's warm light on the right edge, and the hem's underside in shadow
    for y in range(63, 98):
        row = c.px[y]
        if row[cx] not in ROBE:
            continue
        xl = cx
        while row[xl - 1] in ROBE:
            xl -= 1
        xr = cx
        while row[xr + 1] in ROBE:
            xr += 1
        e = _skirt_edges(y)
        if e:
            xl, xr = max(xl, int(round(e[0]))), min(xr, int(round(e[1])) - 1)
        row[xl - 1] = 8
        row[xr] = 6 if y % 2 else 5
    for x in range(30, 86):
        ys = [y for y in range(80, 99) if c.px[y][x] in ROBE]
        if ys:
            c.px[ys[-1]][x] = 11
    codes = {'o': 1, 's': 10, 'S': 9}
    for k, (hx, hy) in enumerate(SUNG_HANDS_AT):
        for j, r in enumerate(SUNG_HAND):
            if k:
                r = r[::-1]                             # her right hand: the same hand mirrored
            for i, ch in enumerate(r):
                if ch != ' ':
                    c.px[hy + j][hx + i] = codes[ch]


def _paste_sung_head(c, pose=0):
    x0, y0 = SUNG_HEAD_AT
    for j, r in enumerate(_sung_head_rows(pose)):
        for i, ch in enumerate(r):
            if 0 <= x0 + i < c.w and 0 <= y0 + j < c.h:
                c.px[y0 + j][x0 + i] = SUNG_CODES[ch]
    for x, y, col in SUNG_BRAID:
        if c.px[y][x]:
            c.px[y][x] = col


def _warden_picture(variant, pose=0):
    """The Warden / Orla held, 100+ px (Ch8 art r2): the chair picture re-painted at WARDEN_SCALE, the case
    pendulum on a strip below it; bt_motion swings the strip (PENDULUM)."""
    import painted_ch1
    from pixel import Canvas
    painted_ch1.PAINT_SCALE[0] = WARDEN_SCALE
    try:
        top, pal = the_warden(variant)
    finally:
        painted_ch1.PAINT_SCALE[0] = 1.0
    if variant == 'song':
        _paint_sung_body(top)
        _paste_sung_head(top, pose)
    ys = [y for y in range(top.h) if any(top.px[y])]
    y1 = ys[-1] + 1
    xs = [x for x in range(top.w) if any(top.px[y][x] for y in range(top.h))]
    cx = (xs[0] + xs[-1]) // 2
    pend = _clock_pendulum(top.w, WARDEN_PEND_H, cx, pal, (8, 9, 10, 11) if variant == 'warden' else (8, 8, 11, 11))
    c = Canvas(top.w, y1 + WARDEN_PEND_H)
    for y in range(y1):
        c.px[y] = top.px[y][:]
    for y in range(WARDEN_PEND_H):
        c.px[y1 + y] = pend.px[y][:]
    # pivot line (in this canvas) and shear k: ~10 px at the bob (offset = dy * k * 8 / 512)
    PENDULUM['warden_boss:clock' if variant == 'warden' else 'warden_boss:song'] = (y1, 20)
    return c, pal, y1


def warden_boss():
    c, pal, pivot = _warden_picture('warden')
    return c, pal


def orla_held(pose=0):
    c, pal, pivot = _warden_picture('song', pose)
    return c, pal


# ===========================================================================
# Light-well strays (recolours: smaller, plainer kin of the works' guards)
# ===========================================================================
def _recolour(fn, cols):
    """fn's picture with palette entries replaced ({index: '#rrggbb'})."""
    c, pal = fn()
    pal = list(pal)
    for i, h in cols.items():
        pal[i] = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    return c, pal


def stray_wisp():
    """A kept light that slipped its case: cooler, greener flame, tarnished case."""
    return _recolour(clock_wisp, {2: '#303828', 3: '#506040', 4: '#788860', 5: '#a0b080',
                                  6: '#d0f0c0', 7: '#f0f8e8', 8: '#60a070', 9: '#90d090'})


def stray_cog():
    """A works wheel that broke loose and walks on its own (sprite review r3 P2-9: the torn-arm Gear Sentinel
    recolour kept its silhouette): one great blued-steel cog, upright, a cracked copper hub with a lamp eye,
    walking on three spindly copper spoke-legs, a broken spoke trailing."""
    pal = _pal([INK,
                '#141828', '#1e2a44', '#2e4466', '#4a6890', '#7898b8',   # 2-6 blued steel
                '#401c18', '#703020', '#a04c30', '#c87448', '#e0a878',   # 7-11 copper
                '#a0f0b0', '#e8fff0',                                  # 12-13 lamp eye (green: a stray)
                '#0c0e18',                                             # 14 the open dark
                '#b8d0e0'])                                            # 15 glints
    ST = [2, 3, 4, 5, 6]
    CU = [7, 8, 9, 10, 11]
    p = Paint(48, 50, [ST, CU])
    # spoke legs: three thin copper rods splayed out under the wheel
    for (x0, y0, x1, y1, x2, y2) in ((16, 30, 9, 40, 6, 48), (24, 34, 25, 42, 23, 48), (32, 30, 39, 39, 43, 47)):
        p.tube([(x0, y0), (x1, y1), (x2, y2)], 1.8, 1.4, CU[:4])
        p.blob(x2, y2, 2.6, 1.2, [1, 7, 8])
    # the wheel: big, many teeth, rim lit upper left
    _gear(p, 24, 22, 15, 14, [2, 4, 5, 6, 15], [8, 9], rot=0.15, spokes=5)
    # a crack through the rim and a missing tooth gap
    p.line(33, 10, 29, 17, 1); p.line(29, 17, 31, 20, 1)
    # the cracked copper hub with one lamp eye
    p.blob(24, 22, 5, 5, CU, rim=6)
    p.blob(24, 22, 2.2, 2.0, [12, 13]); p.set(25, 21, 13)
    p.line(21, 25, 27, 19, 7)
    # a broken spoke trailing a loose cable
    p.line(39, 26, 45, 31, 4); p.line(45, 31, 46, 36, 2)
    for (x, y) in ((8, 12), (10, 9), (41, 16)):
        p.set(x, y, 15)
    return p.finish(), pal


def lost_keeper():
    """A keeper lost in the wells: a brown oilskin coat instead of keeper's grey."""
    return _recolour(lambda: hollow_keeper(lost=True), {2: '#20181c', 3: '#3a2c28', 4: '#58402e', 5: '#785a3c',
                                                         6: '#a08058', 8: '#a0e070', 9: '#e8ffc0'})


# ===========================================================================
# The Warden's four arms (phase 1, CH8_ENDING 7.2): each guards against one
# hero's best damage type. Separate pictures for the phase system.
# ===========================================================================
_ARM_RAMPS = {
    'brass': ['#3a2418', '#583018', '#904820', '#c07828', '#e0b040', '#f0d890'],
    'frost': ['#28385a', '#3a5884', '#5a88b0', '#88b8d8', '#b8d8e8', '#e8f4f8'],
    'iron':  ['#141420', '#24283a', '#3a4454', '#5a6878', '#8494a0', '#b8c4c8'],
    'glass': ['#2a2050', '#463c84', '#6a64b8', '#9a9ce0', '#c8d0f0', '#f4f8ff'],
}


# Ch8 art r13 (the arms read as three tentacles with nothing joining them to the drum): the four arm pictures
# stand side by side (tile columns WARDEN_ARM_TX, all ending on screen row 17) and each paints its own stretch of
# one plated mantle, an arc across the front of the heart's drum, so together they make one body that the
# limbs grow out of. A fallen arm takes its stretch with it. enemies.py warden_arms pos must match WARDEN_ARM_TX.
# Ch8 art r18 (still one small clump at 1x, 6th round): 4-tile columns 32 px apart (was 3 tiles, 24 px), the
# limbs and tools ~1.4x, each limb its own material (copper, steel, gunmetal, glass) over the shared dark
# mantle, and a double ink outline so they stand off the brass room.
WARDEN_ARM_TX = {'brass': 1, 'frost': 5, 'iron': 9, 'glass': 13}   # x 8..135 (Ch8 art r23: the Wheel Arm was cut by the screen edge at 0)
_ARM_MID = 72                           # screen x of the mantle's crown and the core vent (between the inner two)
_ARM_W = 32
_ARM_BOTTOM = 136                       # screen y below the mantle (picture bottoms on tile row 17)
_ARM_H = 112
_ARM_OFS = _ARM_BOTTOM - _ARM_H          # screen y = canvas y + _ARM_OFS (canvas _ARM_W x _ARM_H)
_ARM_LIMB = {   # each limb's own material, dark -> light (r18: "one material/colour per arm")
    'brass': ['#36302c', '#625a52', '#9a9084', '#cec4b4', '#f4eee2'],   # ivory enamel (Ch8 art r32: the copper sank
    # into the bronze gears behind it; a pale enamel stands off them by value)
    'frost': ['#16243c', '#2c4a72', '#4a78a8', '#80acd4', '#c8e6f8'],   # rimed steel
    'iron':  ['#10302a', '#1e5446', '#2e8068', '#58b490', '#b0e8cc'],   # verdigris bronze (r29: grey gunmetal blended
    # into the grey pillar behind it; r20: a dark one sank into the backdrop)
    'glass': ['#22163a', '#46306e', '#6e58a8', '#a090d8', '#e0d8fc'],   # violet glass
}


def _mantle_y(X):
    """Screen y of the mantle's centre line at screen x: an arch, a back hunched highest in the middle."""
    return 116 + 0.006 * (X - _ARM_MID) ** 2   # r6: a higher hunched back, so the arms read as one creature


def _warden_arm(kind, pose=0):
    """One of the Warden's four arms, growing from a plated shoulder out of the shared dark mantle (see
    WARDEN_ARM_TX), its red core glowing in the joints. Each limb has its own material and build, and the tool
    it is named for is big at its tip: the Wheel Arm a copper piston under a brass wheel, the Claw Arm a crouched
    steel elbow with three talons fanned open, the Hook Arm a gunmetal crane with the hook on a chain, the Blade
    Arm a short glass neck under a sword standing tallest of all.

    pose (sprite review r8 P1-1, the arms only blinked): 0 at rest, 1 the wind-up, 2 the strike, each inside the
    arm's own 4 columns (the arms stand side by side): the wheel turns and its piston drives, the claw rears and
    rakes, the hook swings back and up, the sword tilts back then cuts forward. painted.POSES; BtEnemyLunge."""
    pal = _pal([INK] + ['#24180e', '#5a3c1e', '#a07038'] +   # r37: lighter, warmer mantle (it read as a dark box)
               _ARM_LIMB[kind] +
               ['#801c0c', '#e04010', '#ffb070'] + ['#d09a30', '#fff080', '#f8f8ff'])
    MN = [2, 3, 4]                       # the mantle
    M = [5, 6, 7, 8, 9]                  # this limb's material
    RED = [10, 11, 12]
    BR = [2, 13, 14]                     # brass
    p = Paint(_ARM_W, _ARM_H, [MN, M, RED, [13, 14]])
    X0 = WARDEN_ARM_TX[kind] * 8
    for x in range(_ARM_W):              # the mantle: its stretch of the arc, ribbed every 6 px, a rivet every 12
        X = X0 + x
        yc = _mantle_y(X) - _ARM_OFS
        half = 10.5 - 3.0 * abs(X - _ARM_MID) / 64   # thickest over the core
        end = min(X - _ARM_MID + 62, _ARM_MID + 62 - X)
        if end < 6:
            half *= math.sqrt(max(0.0, 1 - ((6 - end) / 6.5) ** 2))
        pe = min(x, _ARM_W - 1 - x)          # Ch8 art r36 (2/3: once the others fell, a lone arm's stretch of the
        if pe < 7:                           # mantle was a hard dark box): each stretch is a plate whose ends
            half *= 0.45 + 0.55 * math.sqrt(1 - ((7 - pe) / 7.0) ** 2)   # taper, so a lone one ends softly
        top, bot = int(round(yc - half)), min(_ARM_H - 1, int(round(yc + half)))
        for y in range(top, bot + 1):
            t = (y - top) / max(1, bot - top)
            c = MN[2] if t < 0.25 else MN[1] if t < 0.65 else MN[0]
            if X % 6 == 0:
                c = MN[0] if t > 0.15 else MN[1]
            elif X % 6 == 1 and 0.1 < t < 0.7:   # Ch8 art r37 (the Claw's base still a dark block, 3/3): each plate
                c = MN[2]                        # has a lit bevel beside its seam and a gilt top edge
            if y == top and half > 2:
                c = 13
            p.set(x, y, c)
        if half > 2:
            p.set(x, int(round(yc + 1)), 11 if X % 12 == 2 else 10)
    if kind in ('frost', 'iron'):        # the core's vent where the two inner pieces meet (screen x 64)
        vy = _mantle_y(_ARM_MID) - _ARM_OFS
        for x in range(_ARM_W):
            for y in range(int(vy) - 6, int(vy) + 6):
                d = ((X0 + x + 0.5 - _ARM_MID) / 7.5) ** 2 + ((y - vy + 0.5) / 5.0) ** 2
                if d < 1:
                    p.set(x, y, 12 if d < 0.15 else 11 if d < 0.5 else 10)
    sx = {'glass': 12, 'frost': 14}.get(kind, 12)   # r20: the Blade Arm stands back from Mira (r28: 11, clear of the
    # hook); r33 (still crowded, 3/3): the Claw 2 px right, off the wheel; the Blade 1 px right, narrower guard
    yb = _mantle_y(X0 + sx) - _ARM_OFS
    B = _ARM_H - 1
    for (dx0, dx1, w0) in ((-4, -8, 3.0), (4, 6, 2.6)):            # two roots down into the drum's foot
        x0, y0 = sx + dx0, _mantle_y(X0 + sx + dx0) - _ARM_OFS + 3
        p.tube([(x0, y0), (sx + (dx0 + dx1) / 2, (y0 + B) / 2), (sx + dx1, B)], w0, 1.4, MN)
    p.blob(sx - 1, yb - 6, 8.5, 6.0, M, rim=8)                      # the shoulder, in the limb's material

    def collar(x, y, r=3.6):
        p.blob(x, y, r, r * 0.9, BR, rim=2)
        p.blob(x, y, 1.4, 1.4, [10, 11])
        p.set(round(x), round(y), 12)
    j1 = (sx, yb - 7)
    if kind == 'brass':                                             # Wheel Arm: copper piston, brass wheel
        lift = (0, 16, -8)[pose]   # Ch8 art r37 (wind-ups small at 1x, 3/3): 9 -> 16          # the piston draws down, then drives up (sprite r10: a bigger wind-up)
        top = (sx + 1, yb - 36 + lift)
        p.tube([j1, top], 5.6, 5.0, M, rim=8)
        for t in (0.3, 0.65):
            y = j1[1] + (top[1] - j1[1]) * t
            p.line(sx - 4, round(y), sx + 5, round(y), 5)
        collar(top[0], top[1], 4.6)
        p.tube([top, (sx + 3, yb - 50 + lift)], 2.4, 2.4, [6, 7, 8, 9])  # the bright piston rod
        cx, cy, R = 17, yb - 62 + lift, 9.0    # r33: 1 px smaller, a gap to the Claw; r23: inside its own 4 columns, clear of the Claw (r31: 2 px in from
        # the screen's left edge, which cut its teeth)
        turn = (0.0, -math.pi / 7, math.pi / 4)[pose]             # r8: the wheel turns a step per frame (r10: back
        # against its spin for the wind-up, then forward)
        # Ch8 art r26 (the gold wheel sank into the gold gears behind it): copper teeth, a dark iron rim and
        # bright brass spokes, so its value stands apart from the room's brass
        if pose == 2:
            # sprite review r11 P2-5 (3/3: the cog "just spawns" and the wheel stays on the arm while it flies):
            # on the throw the wheel has left the arm, only the bare axle and its red core are left
            ax_, ay_ = sx + 3, yb - 52 + lift
            p.blob(ax_, ay_, 3.0, 3.0, BR, rim=2)                   # the empty hub on the rod's end
            p.blob(ax_, ay_, 1.5, 1.5, [10, 11]); p.set(ax_, ay_, 12)
        else:
            for k in range(14):
                a_ = 0.1 + turn + k * 2 * math.pi / 14
                p.blob(cx + math.cos(a_) * (R + 1.1), cy + math.sin(a_) * (R + 1.1), 1.7, 1.7, [6, 7, 8])
            p.blob(cx, cy, R, R, [1, 2, 3, 4])
            p.blob(cx, cy, R - 3.2, R - 3.2, [1, 1])
            for k in range(6):
                a_ = 0.3 + turn + k * math.pi / 3
                for w_ in (-0.06, 0.06):
                    p.line(cx, cy, round(cx + math.cos(a_ + w_) * (R - 2.5)), round(cy + math.sin(a_ + w_) * (R - 2.5)), 14)
            p.blob(cx, cy, 3.4, 3.4, [10, 11]); p.set(cx, cy, 12)
            if pose == 1:
                # r11: the spin-up reads at 1x: bright arcs chasing round the rim, the spokes blurred to a disc
                p.blob(cx, cy, R - 3.4, R - 3.4, [2, 3])
                p.blob(cx, cy, 3.4, 3.4, [10, 11, 12])
                for k in range(3):
                    a0 = k * 2 * math.pi / 3
                    for t in range(7):
                        a_ = a0 + t * 0.12
                        p.set(round(cx + math.cos(a_) * (R + 3.2)), round(cy + math.sin(a_) * (R + 3.2)), 14 if t > 3 else 13)
    elif kind == 'frost':                                           # Claw Arm: low, a wide open steel hand
        el, wr = [((sx - 3, yb - 24), (sx, yb - 38)), ((sx - 4, yb - 33), (sx - 3, yb - 55)),   # r37: rears higher
                  ((sx - 1, yb - 22), (sx + 4, yb - 32))][pose]       # r8: rears up, then rakes down and in
        p.tube([j1, el], 6.0, 5.0, M, rim=8)
        p.tube([el, wr], 4.8, 4.0, M, rim=8)
        collar(*el)
        hx, hy = [(15, yb - 41), (12, yb - 60), (18, yb - 35)][pose]
        sp = (1.0, 1.3, 0.6)[pose]                                # talons fan wide, then close on the rake
        fan = ([(0, -3), (1, -12), (4, -19), (8, -22)],                                   # r23: the fan
               [(3, -1), (8, -3), (12, -3), (14, 0)],                                      # stays inside
               [(1, 3), (4, 9), (8, 13), (11, 13)])                                        # its columns
        for f in fan:
            pts = [(min(25, hx + dx * (1 if dx < 3 else sp)), hy + dy * sp) for dx, dy in f]
            p.tube(pts, 2.6, 1.0, [8, 9, 15], rim=15)               # pale rimed talons, apart from the arm
            p.blob(pts[1][0], pts[1][1], 1.8, 1.8, BR)
            ex, ey = pts[-1]
            p.set(round(ex), round(ey), 15)
            p.set(round((ex + pts[-2][0]) / 2), round((ey + pts[-2][1]) / 2), 15)
        p.blob(hx, hy, 5.0, 4.6, BR, rim=2)
        p.blob(hx, hy, 1.6, 1.6, [10, 11]); p.set(hx, hy, 12)
    elif kind == 'iron':                                            # Hook Arm: a gunmetal crane
        mt = (sx, yb - 62)
        p.tube([j1, (sx - 1, yb - 34), mt], 4.8, 3.6, M, rim=8)
        for y in range(int(mt[1]) + 5, int(yb) - 10, 6):
            p.line(sx - 3, y, sx + 3, y + 2, 5)
        jt = (25, yb - 66)               # r28: the hook touched the sword's column: crane tip 4 px in
        p.tube([mt, jt], 3.0, 2.4, M, rim=8)
        collar(*mt, 4.0)
        collar(jt[0], jt[1], 2.8)
        # the chain from the crane's tip to the hook's eye (r9: the poses differed by a few pixels): straight down
        # at rest, swung back 40 degrees for the wind-up, reeled up short and out for the strike
        # r28: inside its own columns (the swing back read as reaching over the Claw): hanging, drawn up and
        # back, flung out and up
        top = [(24.0, yb - 43), (15.5, yb - 68), (26.0, yb - 57)][pose]   # r37: hauled higher, right up to the crane   # r30: less swing back (touched the Claw);
        # r11 P2-5 (the hook didn't pull back before it threw): hauled up and back hard for the wind-up
        n = int(math.hypot(top[0] - 24.5, top[1] - jt[1] - 3))
        for k in range(n):
            x = 24.5 + (top[0] - 24.5) * k / n
            y = jt[1] + 3 + (top[1] - jt[1] - 3) * k / n
            p.set(x, y, 1 if k % 3 == 0 else 13)
            p.set(x + 1, y, 1 if k % 3 == 1 else 2)
        bx, by = top[0], top[1] - 7
        HK = [10, 10, 11, 12]            # r27: the gold hook vanished on the gold gears: red-hot iron
        p.tube([(bx, by), (bx, by + 7)], 2.6, 2.6, HK)
        cx, cy, rr = bx - 6.5, by + 13, 6.8
        arc = [(cx + math.cos(k * math.pi / 8) * rr, cy + math.sin(k * math.pi / 8) * rr) for k in range(0, 9)]
        p.tube([(bx, by + 7)] + arc, 3.2, 2.2, HK)
        p.tube([arc[-1], (cx - rr, cy - 4), (cx - rr + 2, cy - 7.5)], 2.2, 1.0, HK)
        p.set(round(cx - rr + 2), round(cy - 7.5), 14)
        p.set(round(cx + rr - 1), round(cy + 1), 14)
    else:                                                           # Blade Arm: a glass sword standing tallest
        nk = (sx, yb - 28)
        p.tube([j1, nk], 5.6, 4.6, M, rim=8)
        collar(*nk, 4.4)
        gy = nk[1] - 5
        for dy, c in ((0, 14), (1, 13), (2, 13), (3, 2)):          # the brass crossguard
            p.line(sx - 6, round(gy + dy), sx + 6, round(gy + dy), c)
        base, tip = (sx + 0.5, gy - 1), [(sx + 1.5, 20), (sx - 12, 29), (sx + 12, 28)][pose]   # r24: the tip clear of
        # the message window; r8: it tilts back for the wind-up and cuts forward on the strike
        L = math.hypot(tip[0] - base[0], tip[1] - base[1])
        ux, uy = (tip[0] - base[0]) / L, (tip[1] - base[1]) / L
        w0 = 4.4
        pts = [(base[0] - w0, base[1]), (base[0] + w0, base[1]),
               (tip[0] - ux * 9 + 1.6, tip[1] - uy * 9), tip, (tip[0] - ux * 9 - 2.0, tip[1] - uy * 9)]
        p.poly(pts, lambda x, y: 9 if x < base[0] + (y - base[1]) * ux / uy - 1 else 15 if x < base[0] + (y - base[1]) * ux / uy + 1 else 7)
        p.blob(base[0], base[1] + 2, 2.2, 2.2, [10, 11]); p.set(round(base[0]), round(base[1]) + 2, 12)
    c = p.finish()
    src = c.copy()                     # r18: a second ink ring so the limb stands off the brass room
    for y in range(c.h):
        for x in range(c.w):
            if src.px[y][x] == 0 and any(src.get(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                c.px[y][x] = 1
    return c, pal


def warden_arm_brass():
    return _warden_arm('brass')


def warden_arm_frost():
    return _warden_arm('frost')


def warden_arm_iron():
    return _warden_arm('iron')


def warden_arm_glass():
    return _warden_arm('glass')


PAINTED_CH8 = {
    'golem:gear': gear_sentinel,
    'wisp:clock': clock_wisp,
    'pendulum:brass': pendulum,
    'robed:hollow': hollow_keeper,
    'slime:void': light_eater,
    'engine_boss:governor': regulator,
    'warden_boss:clock': warden_boss,
    'warden_boss:song': orla_held,
    'warden_boss:song#1': lambda: orla_held(1),
    'warden_boss:song#2': lambda: orla_held(2),
    'wisp:stray': stray_wisp,
    'golem:cog': stray_cog,
    'robed:lost': lost_keeper,
    'warden_arm:brass': warden_arm_brass,
    'warden_arm:frost': warden_arm_frost,
    'warden_arm:iron': warden_arm_iron,
    'warden_arm:glass': warden_arm_glass,
    **{f'warden_arm:{k}#{q}': (lambda k=k, q=q: _warden_arm(k, q)) for k in ('brass', 'frost', 'iron', 'glass') for q in (1, 2)},
}


if __name__ == '__main__':
    import sys
    from PIL import Image
    keys = sys.argv[2:] or list(PAINTED_CH8)
    pics = [(k,) + PAINTED_CH8[k]() for k in keys]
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
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ch8.png'
    sheet.save(out)
    print('wrote', out)
