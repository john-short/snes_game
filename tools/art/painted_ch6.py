"""Hand-composed battle pictures for Chapter 6: the five basins' new enemies
and the five tower bosses. Same style rules as painted_ch1.py: clean bands,
light from the upper left, a reflected rim lower right, selective outline,
readable eyes. Pictures face right, toward the party. Each function returns
(Canvas, 16-colour palette).

Run `python3 tools/art/painted_ch6.py out.png` for a preview sheet (2x and the
1x play size underneath).
"""

import math
import random

from painted_ch1 import Paint, _pal


def _feather_row(p, pts, length, ang, ramp, w=2.2, taper=0.45, step=1):
    """A row of feathers along a wing edge: each a tapered tube from its root."""
    for k, (x, y) in enumerate(pts[::step]):
        a = ang(k) if callable(ang) else ang
        L = length(k) if callable(length) else length
        p.tube([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], w, w * taper, ramp)


# ---------------------------------------------------------------------------
# Cinder Gull (the Skerries)
# ---------------------------------------------------------------------------
def cinder_gull():
    """Cinder Gull: a gull that roosts on the steam vents until its plumage
    is soot, wings flung up, the feather edges still smouldering orange,
    a hot coal of an eye and a trail of smoke off the tail."""
    pal = _pal(['#0c0808',                                   # 1 outline
                '#1a1616', '#2a2424', '#3c3434', '#544a48', '#70625c',   # 2-6 soot
                '#5a1408', '#a8300c', '#e8601a', '#ffa040', '#fff0a0',   # 7-11 ember
                '#c89a3a', '#7a5a20',                        # 12-13 beak
                '#4a4446', '#8a807c'])                       # 14-15 smoke
    S = [2, 3, 4, 5, 6]
    p = Paint(68, 60, [S, [12, 13]])
    # a thin wisp of smoke off the tail
    for k in range(6):                                               # sparks of soot falling off
        p.set(6 + k * 3, 48 + (k * 5) % 7, 14 if k % 2 else 15)

    def wing(root, tip, back, ramp, nfeath, flen):
        """Wing as a fan: a leading edge root->tip and a feathered trailing
        edge from the tip back to `back`."""
        (rx, ry), (tx, ty), (bx, by) = root, tip, back
        p.poly([root, tip, back], ramp[1])
        p.tube([root, ((rx + tx) / 2, (ry + ty) / 2 - 2), tip], 3.0, 1.4, ramp)
        for k in range(nfeath):
            f = k / max(1, nfeath - 1)
            x = tx + (bx - tx) * f
            y = ty + (by - ty) * f
            a = math.atan2(by - ty, bx - tx) - 1.0
            L = flen * (1 - 0.5 * f)
            p.tube([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], 2.0, 0.8, ramp[:3])
    # far wing, up and back (dark)
    wing((28, 34), (6, 8), (22, 32), [2, 2, 3, 3], 6, 7)
    # body: plump, gliding
    p.blob(30, 38, 15, 8, S, rot=-0.15, rim=7)
    p.poly([(16, 36), (4, 38), (6, 44), (18, 42)], 3)               # tail wedge
    p.line(4, 38, 6, 44, 2)
    p.blob(48, 30, 7, 6.2, S, rim=7)                                 # head
    p.tube([(38, 35), (46, 31)], 5, 5, S)                            # neck
    p.blob(46, 28, 3.5, 2.5, S[2:])                                  # lit crown
    # near wing, flung up and forward
    wing((36, 34), (40, 2), (24, 28), [3, 4, 5, 6], 8, 9)
    # smouldering: ember along every top edge of the wings and crown, hot tips
    c = p.c
    for y in range(c.h):
        for x in range(c.w):
            if c.get(x, y) in S and c.get(x, y - 1) == 0 and y < 32:
                c.set(x, y, 9 if (x * 3 + y) % 4 else 10)
                if c.get(x, y + 1) in S:
                    c.set(x, y + 1, 8)
    for (x, y) in ((34, 3), (8, 5), (21, 9), (29, 10)):
        p.blob(x, y, 1.3, 1.3, [8, 9, 10])
    for (x, y, col) in ((38, 0, 10), (14, 0, 9), (42, 6, 11), (2, 12, 9), (24, 2, 11)):
        p.set(x, y, col)
    # beak: heavy, hooked, with the ember spot
    p.poly([(54, 25), (64, 27), (65, 29), (55, 30)], lambda x, y: 12 if y < 28 else 13)
    p.set(64, 30, 13); p.set(63, 30, 13)
    p.set(60, 29, 8)
    # eye: a coal
    p.blob(51, 23, 2.0, 1.8, [7, 9, 10], flat=0.0)
    p.set(52, 23, 1); p.set(50, 22, 11)
    p.line(48, 21, 53, 21, 1)                                # a fierce brow
    # legs tucked, talons glowing faintly
    p.tube([(34, 41), (36, 47)], 1.4, 1.2, [13, 12])
    p.tube([(40, 41), (43, 46)], 1.4, 1.2, [13, 12])
    for (x, y) in ((36, 48), (43, 47)):
        p.line(x - 1, y, x + 2, y + 1, 8)
    return p.finish(), pal


# ---------------------------------------------------------------------------
# Wreck Picker (the Squall Banks)
# ---------------------------------------------------------------------------
def wreck_picker():
    """Wreck Picker: a long-legged spider crab that wears the wreck it picks:
    a split cask for a shell, a ship's bell lashed on with rope, barnacles,
    one long hooked picker arm reaching out and one dragging a lantern."""
    pal = _pal(['#0a0808',                                    # 1 outline
                '#2a1612', '#4a2a1e', '#6e4430', '#946446', '#ba8a62',   # 2-6 cask wood
                '#3a4a3a', '#5a6e52', '#86986e',             # 7-9 crab shell green-grey
                '#c8c0a8',                                   # 10 barnacle
                '#7a6a3a', '#c8a048',                        # 11-12 brass bell / bands
                '#d8c890',                                   # 13 rope
                '#ffd060', '#e8f0e0'])                       # 14 lantern glow, 15 eye shine
    WD = [2, 3, 4, 5, 6]
    SH = [7, 8, 9]
    p = Paint(76, 66, [WD, SH])
    # far legs: long, jointed, spidery
    for (hx, kx, ky, fx) in ((26, 12, 26, 4), (30, 18, 22, 12), (36, 30, 20, 26)):
        p.tube([(hx, 38), (kx, ky), (fx, 62)], 1.9, 1.0, [7, 7, 8])
    # body under the cask
    p.blob(36, 40, 15, 8, SH, rim=2)
    # the cask shell: staves and hoops, split open at the top
    p.blob(34, 30, 17, 12, WD, rot=-0.1)
    for k in range(-3, 4):                                      # stave lines
        x0 = 34 + k * 5
        p.line(x0 + k * 0.6, 19 + abs(k) * 0.8, x0 + k * 1.0, 41 - abs(k) * 0.6, 2)
    for yb in (24, 36):                                          # hoops
        for x in range(18, 51):
            dy = ((x - 34) / 17.0) ** 2 * 3
            if p.get(x, yb + dy) in WD:
                p.set(x, yb + dy, 11); p.set(x, yb + dy - 1, 12)
    p.poly([(28, 18), (32, 22), (36, 17), (40, 22), (44, 18), (42, 16), (30, 16)], 0)       # split top
    for (x, y) in ((22, 28), (25, 33), (44, 31), (47, 27), (30, 37)):                     # barnacles
        p.blob(x, y, 1.6, 1.4, [10, 10]); p.set(x, y, 1)
    # the ship's bell lashed to the side
    p.blob(23, 36, 5, 6, [11, 12, 12], rot=0.2, gloss=0.2)
    p.line(19, 40, 27, 41, 11)
    p.set(23, 43, 1); p.set(23, 44, 11)
    p.line(20, 30, 26, 30, 13); p.line(19, 33, 21, 30, 13)
    # near legs, in front
    for (hx, kx, ky, fx) in ((40, 52, 24, 60), (44, 60, 30, 68), (32, 36, 50, 30)):
        p.tube([(hx, 42), (kx, ky), (fx, 63)], 2.2, 1.1, SH)
        p.set(fx, 63, 1)
    # head and eyes on stalks peering from under the cask lip
    p.blob(50, 40, 6, 4.5, SH, rim=2)
    for sx in (51, 55):
        p.tube([(sx, 37), (sx + 1, 31)], 1.0, 0.9, [8, 9])
        p.blob(sx + 1.5, 30, 2.0, 2.0, [1, 1])
        p.set(sx + 1, 29, 15)
    # picker arm: long, reaching right, a hook at the end
    p.tube([(52, 42), (62, 38), (70, 30)], 2.0, 1.3, SH)
    p.line(70, 30, 73, 26, 9); p.line(73, 26, 71, 24, 9); p.set(70, 25, 8)
    # the other claw drags a lantern low
    p.tube([(46, 46), (54, 52)], 1.8, 1.4, SH)
    p.line(54, 52, 55, 55, 13)
    p.blob(56, 58, 2.6, 3.4, [11, 14, 14], flat=0.0)
    p.line(54, 56, 58, 56, 11); p.line(54, 61, 58, 61, 11)
    return p.finish(), pal


# ---------------------------------------------------------------------------
# Rot Heron (the Sump)
# ---------------------------------------------------------------------------
def rot_heron():
    """Rot Heron: a grey heron gone to the bog, draped in rotting kelp, neck
    coiled to strike, the dagger bill aimed at the party, a sick green eye,
    standing on one leg in black water."""
    pal = _pal(['#0a0c0a',                                    # 1 outline
                '#2a302c', '#424a44', '#5e6862', '#808a82', '#a8b2a8',   # 2-6 plumage grey-green
                '#e0e4d8',                                   # 7 pale neck
                '#2a3010', '#4a5418', '#6e7a26',             # 8-10 rotting kelp
                '#a88a2a', '#e0c050',                        # 11-12 bill
                '#b8f060', '#1a2a1a',                        # 13 eye glow, 14 water dark
                '#5a7a6a'])                                  # 15 water sheen
    G = [2, 3, 4, 5, 6]
    K = [8, 9, 10]
    p = Paint(62, 72, [G, K])
    # water ring at the foot
    for x in range(10, 50):
        dy = math.sqrt(max(0, 1 - ((x - 30) / 20.0) ** 2)) * 2.5
        p.set(x, 69 - dy, 15); p.set(x, 69 + dy, 15)
    p.blob(30, 69, 18, 2, [14, 14], flat=0.0)
    # leg: one long, the other folded up under the body
    p.line(30, 50, 31, 69, 11); p.line(29, 50, 30, 69, 11)
    p.line(31, 69, 36, 70, 11); p.line(31, 69, 26, 70, 11)
    p.line(26, 50, 22, 56, 11); p.line(22, 56, 27, 58, 11)
    # body: long, tilted, tail low at the left
    p.blob(26, 42, 14, 9, G, rot=0.35, rim=8)
    for k in range(5):                                         # long back plumes hanging
        p.tube([(18 + k * 2, 38 + k), (8 + k * 1.5, 52 + k * 1.2)], 1.6, 0.8, [3, 4, 4])
    p.blob(28, 38, 10, 5, G[2:], rot=0.35)                       # folded wing
    for k in range(4):
        p.line(20 + k * 4, 42 + k * 0.8, 34 + k * 2, 36 + k * 1.2, 3)
    # neck: an S, pale front
    neck = [(34, 36), (37, 28), (33, 20), (36, 13), (42, 10)]
    p.tube(neck, 4.2, 3.0, G)
    p.tube([(35.5, 35), (38.5, 28), (34.5, 20.5), (37.5, 14)], 1.6, 1.3, [7, 7])
    # head with a ragged crest
    p.blob(44, 10, 5.0, 4.0, G, rim=8)
    for k in range(3):
        p.tube([(41, 8), (33 - k * 2, 4 + k * 2)], 1.0, 0.5, [2, 2])
    # bill: long dagger to the right
    p.poly([(47, 9), (61, 11), (47, 13)], lambda x, y: 12 if y < 11 else 11)
    p.line(48, 11, 60, 11, 1)
    # eye
    p.blob(45, 9, 1.7, 1.7, [13, 13], flat=0.0); p.set(46, 9, 1); p.set(44, 8, 7)
    # rotting kelp draped over the back and neck, hanging in rags
    for (pts, w) in (([(20, 34), (26, 33), (32, 36), (34, 44), (33, 52)], 1.8),
                     ([(36, 22), (39, 26), (38, 32), (40, 38)], 1.5),
                     ([(14, 40), (12, 48), (14, 56)], 1.5),
                     ([(28, 36), (24, 46), (26, 54)], 1.4)):
        p.tube(pts, w, w * 0.7, K)
    for (x, y) in ((33, 53), (14, 57), (26, 55), (40, 39)):
        p.blob(x, y, 1.6, 1.2, [9, 10])
    # flies
    for (x, y) in ((8, 20), (12, 16), (52, 30)):
        p.set(x, y, 1)
    return p.finish(), pal


# ---------------------------------------------------------------------------
# Glass Scorpion (Veil Reach)
# ---------------------------------------------------------------------------
def glass_scorpion():
    """Glass Scorpion: kiln glass come alive on the reach, its plates clear
    and faceted so the light splits in them, tail arched high over its back
    with a prism sting, pincers open toward the party."""
    pal = _pal(['#0a0814',                                    # 1 outline
                '#1e2a48', '#2e4670', '#4a70a0', '#7aa8d0', '#b8dcf0',   # 2-6 glass blue
                '#ffffff',                                   # 7 glint
                '#ff6a8a', '#ffd060', '#60f0c0', '#a070ff',  # 8-11 prism fire
                '#3a2a5a',                                   # 12 inner shadow
                '#ff4060',                                   # 13 eyes
                '#c8e8ff'])                                  # 14 pale facet
    GL = [2, 3, 4, 5, 6]
    p = Paint(72, 60, [GL])

    def facet(cx, cy, rx, ry, rot=0.0):
        p.blob(cx, cy, rx, ry, GL, rot=rot, rim=12, gloss=0.12)
        # a facet line and a prism fleck inside each plate
        p.line(cx - rx * 0.5, cy - ry * 0.2, cx + rx * 0.3, cy + ry * 0.4, 14)
        p.set(cx + rx * 0.2, cy - ry * 0.3, random.Random(int(cx * 7 + cy)).choice([8, 9, 10, 11]))
    # far legs
    for k in range(4):
        x = 22 + k * 7
        p.tube([(x, 44), (x - 6, 40), (x - 9, 54)], 1.6, 0.9, [2, 3, 3])
    # body: segmented plates from the head (right) back
    for k, (x, y, rx) in enumerate(((25, 44, 7), (31, 45, 7.5), (38, 45, 8), (46, 44, 8.5))):
        facet(x, y, rx, 6.5)
    # tail: segments arching up and over to the right
    tail = [(20, 42), (12, 36), (9, 26), (12, 16), (20, 9), (30, 6), (38, 8)]
    p.tube(tail, 3.6, 2.2, [12, 12, 2])                             # the glass core joining the segments
    for k, (x, y) in enumerate(tail):
        facet(x, y, 5.2 - k * 0.35, 4.6 - k * 0.3, rot=k * 0.4)
        if k:
            px, py = tail[k - 1]
            p.blob((x + px) / 2, (y + py) / 2, 3.2 - k * 0.2, 3.0 - k * 0.2, GL[1:4])
    # the sting: a prism, splitting colours
    p.poly([(40, 6), (47, 10), (42, 14)], lambda x, y: [8, 9, 10, 11][(x + y) % 4])
    p.line(40, 6, 47, 10, 7); p.set(48, 11, 7); p.set(49, 12, 14)
    # near legs
    for k in range(4):
        x = 26 + k * 7
        p.tube([(x, 47), (x + 3, 50), (x - 1, 58)], 1.8, 1.0, GL[1:4])
        p.set(x - 1, 58, 1)
    # head and pincers
    facet(53, 43, 5, 4.5)
    p.blob(56, 41, 1.2, 1.2, [13, 13]); p.blob(52, 40, 1.0, 1.0, [13, 13])
    p.set(56, 40, 7)
    for (ay, sgn) in ((38, -1), (48, 1)):
        p.tube([(54, ay + 2 * sgn), (60, ay - 2 * sgn), (63, ay - 4 * sgn)], 2.0, 1.6, GL[1:])
        p.blob(66, ay - 4 * sgn, 4.5, 3.4, GL, rot=-0.3 * sgn, gloss=0.2)
        p.line(68, ay - 6 * sgn, 72, ay - 8 * sgn, 5)        # open fingers
        p.line(68, ay - 2 * sgn, 71, ay - 1 * sgn, 4)
    # light split on the reach under it
    for x in range(20, 60, 3):
        p.set(x, 59, [8, 9, 10, 11][(x // 3) % 4])
    return p.finish(), pal


# ---------------------------------------------------------------------------
# Frost Hare (the Rime Shelf)
# ---------------------------------------------------------------------------
def frost_hare():
    """Frost Hare: a big white hare of the polar dark, its back grown with
    rime spikes, coiled to spring, ears laid back, pale blue eyes that
    shine, breath smoking in the cold."""
    pal = _pal(['#0c1018',                                    # 1 outline
                '#5a6a80', '#7a8ca4', '#a0b2c8', '#c8d6e6', '#eef4fa',   # 2-6 fur white-blue
                '#ffffff',                                   # 7 snow
                '#2a4a7a', '#4a80c0', '#8ac8f0', '#d0f0ff',  # 8-11 ice
                '#e89aa8',                                   # 12 inner ear pink
                '#3a3a4a',                                   # 13 nose / dark
                '#60d8ff'])                                  # 14 eye glow
    F = [2, 3, 4, 5, 6]
    I = [8, 9, 10, 11]
    p = Paint(64, 52, [F, I])
    # haunch and body, crouched low
    p.blob(22, 34, 15, 12, F, rim=8)
    p.blob(36, 32, 12, 10, F, rot=-0.2, rim=8)
    # big hind foot
    p.blob(18, 46, 12, 3.6, F, rim=8)
    # rime spikes along the back and haunch
    for k in range(9):
        a = math.pi * (0.95 + k * 0.08)
        x = 26 + math.cos(a) * 15 + k * 1.8
        y = 32 + math.sin(a) * 13
        L = 5 + (k % 3) * 2.5
        ang = -1.9 + k * 0.12
        p.poly([(x - 1.6, y + 1), (x + math.cos(ang) * L, y + math.sin(ang) * L), (x + 1.6, y + 1)],
               lambda xx, yy: 10 if xx < x else 9)
        p.set(x + math.cos(ang) * L, y + math.sin(ang) * L, 11)
    # head forward
    p.blob(48, 26, 8.5, 7.5, F, rim=8)
    p.blob(53, 29, 4, 3.5, F[1:])                                  # muzzle
    # ears laid back along the neck
    p.tube([(45, 20), (36, 14), (28, 14)], 3.2, 2.2, F)
    p.tube([(46, 20), (38, 15), (32, 15)], 1.4, 1.0, [12, 12])
    p.tube([(47, 21), (40, 10), (33, 6)], 3.0, 2.0, F[:4])
    p.set(28, 14, 1); p.set(33, 6, 1)
    # eye
    p.blob(50, 24, 2.2, 2.2, [14, 14, 10], flat=0.0)
    p.set(51, 25, 1); p.set(52, 24, 1); p.set(49, 23, 7)
    p.set(57, 29, 13); p.set(57, 30, 13)
    for k in range(3):                                            # whiskers
        p.line(55, 30 + k, 61, 28 + k * 2, 2)
    # forepaws planted
    p.tube([(42, 36), (46, 44), (50, 47)], 3.0, 2.4, F)
    p.blob(51, 47, 3.6, 2.0, F)
    # breath smoking off the muzzle
    for k in range(4):
        p.blob(60 + k * 1.2, 32 - k * 2.5, 1.2 + k * 0.4, 1.0 + k * 0.3, [4, 6], flat=0.9)
    # snow kicked up
    for (x, y) in ((4, 46), (8, 42), (2, 40), (10, 47)):
        p.set(x, y, 7)
    return p.finish(), pal


# ---------------------------------------------------------------------------
# Cinder Matron (boss, the Skerry Light)
# ---------------------------------------------------------------------------
def cinder_matron():
    """Cinder Matron: the fire-coral queen that grew over the Skerry Light's
    empty lamp. A coral trunk shaped like a woman in a spreading gown, a
    crown of burning branches, a mask-like face with molten eyes, arms of
    coral reaching out, an ember heart showing through the cracks of her
    bodice, and the old lamp's iron cage caught in her crown."""
    pal = _pal(['#100404',                                    # 1 outline
                '#2a0808', '#4e100a', '#7a1c0e', '#a83212', '#d0501a',   # 2-6 coral red
                '#f08030', '#ffb050', '#fff0a0',             # 7-9 ember / tips
                '#3a2a24', '#5a463a',                        # 10-11 lamp iron
                '#1a1414', '#3a3030',                        # 12-13 basalt
                '#f0e0c0',                                   # 14 bone-white polyps
                '#ff5020'])                                  # 15 molten
    C = [2, 3, 4, 5, 6]
    p = Paint(116, 120, [C, [12, 13]])
    rng = random.Random(901)

    def branch(x, y, a, L, w, d, ramp=C):
        if L < 3 or d > 4:
            p.blob(x, y, w + 0.8, w + 0.8, [6, 7, 8])
            return
        nx, ny = x + math.cos(a) * L, y + math.sin(a) * L
        p.tube([(x, y), (nx, ny)], w, w * 0.75, ramp)
        for k in range(2):
            branch(nx, ny, a + (k - 0.5) * 0.9 + rng.uniform(-0.2, 0.2), L * 0.7, w * 0.72, d + 1, ramp)
    # basalt plinth she grew from
    p.blob(58, 114, 40, 7, [12, 13, 13], flat=0.3)
    # gown: a spreading fan of coral ribs to the floor
    p.poly([(40, 60), (76, 60), (98, 112), (18, 112)], lambda x, y: 3 if (x * 3 + y) % 11 > 1 else 2)
    for k in range(9):
        x0 = 46 + k * 3
        x1 = 22 + k * 9.5
        p.tube([(x0, 62), ((x0 + x1) / 2 + rng.uniform(-3, 3), 88), (x1, 112)], 2.6, 3.4, C)
    for k in range(14):                                            # polyps along the ribs
        p.blob(rng.uniform(26, 92), rng.uniform(80, 110), 1.3, 1.2, [7, 8])
    # bodice: a cracked coral bust with the ember heart showing
    p.blob(58, 52, 15, 14, C, rim=10)
    for (x0, y0, x1, y1) in ((52, 44, 56, 54), (56, 54, 62, 50), (62, 50, 64, 58), (56, 54, 55, 62)):
        p.line(x0, y0, x1, y1, 15)
    p.blob(58, 53, 4, 3.5, [7, 8, 9], flat=0.0)
    # arms: coral limbs reaching right toward the party and back left
    p.tube([(70, 46), (84, 50), (96, 44)], 4.4, 3.0, C)
    for k in range(4):
        branch(96, 44, -0.9 + k * 0.45, 7, 2.0, 2)
    p.tube([(46, 46), (36, 54), (26, 50)], 4.0, 2.8, C)
    for k in range(3):
        branch(26, 50, 3.6 + k * 0.5, 6, 1.8, 2)
    # neck and head: a masklike face of smooth coral
    p.tube([(58, 40), (60, 32)], 4.0, 3.6, C)
    p.blob(61, 24, 9, 10, C, rim=10)
    p.blob(63, 22, 5, 6, [5, 6, 7])
    p.line(57, 30, 66, 30, 2)                                       # the mouth slit
    for (ex, ey) in ((60, 21), (67, 20)):
        p.blob(ex, ey, 1.9, 1.4, [15, 8, 9], flat=0.0)
        p.set(ex, ey, 9)
    p.line(58, 18, 62, 19, 2); p.line(65, 18, 69, 18, 2)
    # crown: burning branches, the old lamp cage caught in them
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.32
        branch(61 + (k - 3) * 2, 15, a, 13 - abs(k - 3) * 1.4, 3.0, 0)
    for k in range(5):                                              # lamp cage bars
        x = 54 + k * 4
        p.line(x, 4, x + (k - 2) * 0.8, 14, 11)
    p.line(52, 4, 72, 4, 11); p.line(53, 14, 71, 14, 10)
    p.blob(62, 9, 3, 3, [10, 11], flat=0.0)                          # the empty lamp
    # embers drifting up
    for _ in range(14):
        p.set(rng.uniform(30, 100), rng.uniform(0, 40), rng.choice([7, 8, 9]))
    return p.finish(), pal


# ---------------------------------------------------------------------------
# Tempest Roc (boss, Gale Rock Station)
# ---------------------------------------------------------------------------
def tempest_roc():
    """Tempest Roc: a storm bird big enough to nest on a lamp, wings spread
    the width of the gallery, slate and white with lightning crackling along
    the flight feathers, a yellow eye, a hooked beak open in a scream, and
    talons forward."""
    pal = _pal(['#06080e',                                    # 1 outline
                '#141a26', '#222c3e', '#344258', '#4c5e78', '#6a7e98',   # 2-6 slate
                '#a8b8cc', '#e4ecf4',                        # 7-8 pale breast
                '#c8e0ff', '#ffffff',                        # 9-10 lightning
                '#d8a830', '#8a6018',                        # 11-12 beak / feet
                '#ffd040', '#2a1a08',                        # 13 eye, 14 eye dark
                '#7aa0ff'])                                  # 15 spark blue
    S = [2, 3, 4, 5, 6]
    P = [6, 7, 8]
    p = Paint(128, 104, [S, P])
    def _feather_edges(x, y, a, L, ramp, k):
        # sprite review r2: the wings read as planks. Each feather gets a lit leading edge (upper left), an
        # ink parting on its trailing side so the fingers separate, and a darker tip every other feather.
        nx, ny = -math.sin(a), math.cos(a)                      # the feather's trailing-side normal
        if ny < 0:
            nx, ny = -nx, -ny
        x1, y1 = x + math.cos(a) * L, y + math.sin(a) * L
        p.line(round(x - nx), round(y - ny), round(x1 - nx * 0.5), round(y1 - ny * 0.5), min(ramp[-1] + 1, 7))
        p.line(round(x + nx * 2), round(y + ny * 2), round(x1 + nx), round(y1 + ny), 1)
        if k % 2:
            p.set(round(x1), round(y1), ramp[0])

    def wing(root, elbow, wrist, nprim, plen, spread, ramp, cov_ramp, base_ang, sec_ang=None):
        """A spread wing: arm (root-elbow-wrist), a covert mass, then long
        separate primaries fanned from the wrist and secondaries along the arm."""
        p.poly([root, elbow, wrist, (wrist[0] + math.cos(base_ang) * plen * 0.6, wrist[1] + math.sin(base_ang) * plen * 0.6),
                ((root[0] + elbow[0]) / 2 + math.cos(base_ang + 0.5) * plen * 0.5,
                 (root[1] + elbow[1]) / 2 + math.sin(base_ang + 0.5) * plen * 0.5)], cov_ramp[0])
        # secondaries along the arm
        for k in range(8):
            f = k / 7
            x = root[0] + (elbow[0] - root[0]) * f
            y = root[1] + (elbow[1] - root[1]) * f
            a = (base_ang + 0.6 if sec_ang is None else sec_ang) - f * 0.3
            L = plen * 0.55
            p.tube([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], 2.6, 1.6, ramp)
            _feather_edges(x, y, a, L, ramp, k)
        # primaries: long fingers fanned from the wrist, slight gaps between
        for k in range(nprim):
            f = k / (nprim - 1)
            x = elbow[0] + (wrist[0] - elbow[0]) * (0.4 + 0.6 * f)
            y = elbow[1] + (wrist[1] - elbow[1]) * (0.4 + 0.6 * f)
            a = base_ang + 0.3 - f * spread
            L = plen * (0.8 + 0.35 * math.sin(f * math.pi))
            p.tube([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], 2.4, 0.9, ramp)
            _feather_edges(x, y, a, L, ramp, k)
        p.tube([root, elbow, wrist], 3.2, 2.2, cov_ramp)                       # the arm's covert ridge
        for k in range(10):                                                    # covert scallops
            f = k / 9
            x = root[0] + (wrist[0] - root[0]) * f
            y = root[1] + (wrist[1] - root[1]) * f
            p.blob(x + math.cos(base_ang) * 4, y + math.sin(base_ang) * 4, 3.2, 2.4, cov_ramp[:3], rot=base_ang)
    # far wing: up and back to the upper left (dark)
    wing((54, 50), (38, 34), (24, 20), 6, 20, 1.4, [2, 2, 3], [2, 2, 3, 3], -1.9, sec_ang=-1.8)
    # tail fan, low left
    for k in range(6):
        a = math.pi - 0.2 + k * 0.12
        p.tube([(40, 66), (40 + math.cos(a) * 26, 66 + math.sin(a) * 26 * 0.6 + k * 2)], 3.0, 1.6, [2, 3, 4])
    # body
    p.blob(58, 62, 22, 14, S, rot=-0.3, rim=15)
    p.blob(66, 64, 12, 10, P, rot=-0.3)                             # pale breast
    for k in range(5):                                              # breast barring
        p.line(60 + k * 3, 58 + k, 64 + k * 3, 72 - k, 6)
    # near wing: huge, spread up and to the right
    wing((62, 52), (80, 34), (98, 20), 7, 26, -1.5, [3, 4, 5], [3, 4, 5, 6], -2.4, sec_ang=-2.3)
    # lightning crackling along the wing
    rng = random.Random(902)
    x, y = 66, 44
    for k in range(10):
        nx, ny = x + rng.uniform(1, 4), y - rng.uniform(2.5, 5)
        p.line(x, y, nx, ny, 9 if k % 3 else 10)
        if k % 4 == 1:
            p.line(nx, ny, nx - rng.uniform(3, 6), ny - rng.uniform(-1, 3), 15)
        x, y = nx, ny
    # neck and head, thrust forward and a little down
    p.tube([(72, 56), (84, 50), (94, 48)], 7.0, 6.0, S)
    p.blob(98, 46, 9, 7.5, S, rim=15)
    p.blob(96, 44, 5, 3.5, S[2:])
    for k in range(4):                                              # storm crest
        p.tube([(92, 40), (82 - k * 3, 30 + k * 2)], 1.6, 0.6, [4, 5])
    # beak: hooked, open
    p.poly([(104, 42), (116, 44), (120, 49), (114, 47), (104, 47)], lambda x, y: 11 if y < 46 else 12)
    p.poly([(104, 49), (114, 51), (106, 53)], 12)
    p.set(120, 50, 12); p.set(119, 51, 12)
    p.line(106, 48, 113, 49, 1)
    # eye
    p.blob(100, 43, 2.4, 2.0, [13, 13], flat=0.0)
    p.set(101, 43, 14); p.set(101, 44, 14); p.set(99, 42, 10)
    p.line(96, 40, 103, 40, 1)
    # talons forward
    for (hx, fx) in ((60, 74), (68, 84)):
        p.tube([(hx, 72), (fx, 86)], 3.0, 2.2, S[1:])
        p.tube([(fx, 86), (fx + 4, 90)], 1.8, 1.4, [12, 11])
        for k in range(3):
            p.line(fx + 2, 90, fx + 6 + k * 2, 92 + k, 12)
            p.set(fx + 7 + k * 2, 93 + k, 7)
    # sparks
    for _ in range(10):
        p.set(rng.uniform(70, 126), rng.uniform(0, 40), rng.choice([9, 10, 15]))
    return p.finish(), pal


# ---------------------------------------------------------------------------
# Mire Mother (boss, Mire Light)
# ---------------------------------------------------------------------------
def mire_mother():
    """Mire Mother: the great toad the Tidewives fed. Bloated and warty,
    reeds and kelp growing out of her back, the Tidewives' shell strings and
    a votive lamp still hung round her neck, a pale throat sac, eyes like
    lamps, mouth splitting open across her whole head."""
    pal = _pal(['#080a06',                                    # 1 outline
                '#1e2410', '#323a18', '#4a5422', '#66702e', '#86903e',   # 2-6 hide olive
                '#b8b07a', '#e0d8a8',                        # 7-8 belly / sac
                '#3a1a14', '#7a3024',                        # 9-10 mouth
                '#f0e070', '#2a2208',                        # 11 eye, 12 pupil
                '#e8e0cc',                                   # 13 shells
                '#9ae070',                                   # 14 lamp glow
                '#5a6a2a'])                                  # 15 reeds
    H_ = [2, 3, 4, 5, 6]
    B = [6, 7, 8]
    p = Paint(124, 100, [H_, B])
    rng = random.Random(903)
    # reeds and kelp growing from her back (behind)
    for k in range(14):
        x = 22 + k * 4 + rng.uniform(-2, 2)
        h = rng.uniform(14, 30)
        p.line(x, 34, x + rng.uniform(-6, 2), 34 - h, 15 if k % 3 else 4)
        if k % 4 == 0:
            p.blob(x - 2, 34 - h + 2, 1.2, 3, [9, 10])
    # bulk of the body
    p.blob(52, 62, 46, 30, H_, rim=9)
    # back legs, folded
    p.blob(20, 80, 18, 14, H_, rot=0.3, rim=9)
    p.blob(18, 94, 16, 5, H_[:4])
    for k in range(4):
        p.blob(4 + k * 6, 96, 3, 2.4, H_[1:4])
    # warts
    for _ in range(40):
        x, y = rng.uniform(14, 92), rng.uniform(36, 84)
        if p.get(x, y) in H_:
            p.blob(x, y, 1.8, 1.6, [3, 5, 6])
            p.set(x + 1, y + 1, 2)
    # pale throat sac swelling under the jaw
    p.blob(92, 74, 20, 15, B, rim=3)
    for k in range(4):
        p.line(80 + k * 6, 66 + k, 82 + k * 6, 84 - k, 6)
    # head: wide flat, mouth splitting across
    p.blob(92, 52, 28, 16, H_, rim=9)
    p.poly([(68, 60), (122, 56), (120, 64), (70, 64)], 9)
    p.line(68, 60, 122, 56, 1)
    p.line(72, 63, 118, 61, 10)
    # tongue tip curling out
    p.tube([(116, 62), (122, 68), (118, 74)], 2.2, 2.6, [10, 10, 8])
    # eyes: domed, lamplike, on top of the head
    for (ex, ey) in ((80, 38), (100, 36)):
        p.blob(ex, ey, 7, 6, H_, rim=9)
        p.blob(ex + 1, ey - 1, 4.4, 3.8, [11, 11, 8], flat=0.0)
        for yy in range(-2, 3):
            p.set(ex + 1, ey - 1 + yy, 12)
        p.set(ex - 1, ey - 3, 8)
    # the Tidewives' shell string round her neck, and a votive lamp
    for k in range(14):
        a = k / 13
        x = 66 + a * 40
        y = 68 + math.sin(a * math.pi) * 10
        p.blob(x, y, 1.6, 1.4, [13, 13]); p.set(x, y + 1, 7)
    p.line(84, 78, 84, 84, 9)
    p.blob(84, 87, 3, 3.6, [2, 14, 14], flat=0.0)
    p.set(84, 87, 8)
    # kelp draped over her shoulders
    for (pts, w) in (([(40, 34), (46, 44), (44, 56), (48, 66)], 2.0), ([(60, 36), (66, 46), (64, 56)], 1.8)):
        p.tube(pts, w, w * 0.7, [2, 15, 15])
    # forefoot planted at the front
    p.tube([(76, 80), (80, 92)], 5.0, 4.0, H_)
    for k in range(4):
        p.blob(76 + k * 4.5, 95, 2.6, 2.0, H_[1:4])
    return p.finish(), pal


# ---------------------------------------------------------------------------
# The Prime Lens (boss, the Veil Lantern)
# ---------------------------------------------------------------------------
def prime_lens():
    """The Prime Lens: the Index Engine's master lens, still keeping the
    light. A great faceted lens in brass gimbal rings, catalogue cables
    hanging from it like roots, a hard white focus at its heart, prism
    shards orbiting it."""
    pal = _pal(['#06060e',                                    # 1 outline
                '#1a2a4a', '#2a4472', '#4a6ea0', '#80a8d4', '#c0e0f8',   # 2-6 lens glass
                '#ffffff',                                   # 7 focus
                '#4a3010', '#8a5a1a', '#c89040', '#f0d080',  # 8-11 brass
                '#16141c', '#34303e',                        # 12-13 cables
                '#ff7aa0', '#80ffd0'])                       # 14-15 prism fire
    GL = [2, 3, 4, 5, 6]
    BR = [8, 9, 10, 11]
    p = Paint(104, 112, [GL, BR, [12, 13]])
    # cables hanging below like roots
    rng = random.Random(904)
    for k in range(7):
        x0 = 34 + k * 6
        pts = [(x0, 80)]
        for j in range(4):
            x, y = pts[-1]
            pts.append((x + rng.uniform(-6, 6), y + rng.uniform(6, 9)))
        p.tube(pts, 2.2, 1.4, [12, 13])
        p.set(pts[-1][0], pts[-1][1] + 1, 10)
    # outer gimbal ring (tilted ellipse), behind
    for t in range(360):
        a = math.radians(t)
        x = 52 + math.cos(a) * 46
        y = 52 + math.sin(a) * 20
        if math.sin(a) < 0:
            p.blob(x, y, 2.4, 2.4, [8, 9], flat=0.3)
    # the lens: a big disc of faceted glass
    p.blob(52, 52, 32, 34, GL, rim=14, gloss=0.08)
    # facets: concentric Fresnel rings and radial cuts
    for r in (10, 18, 26):
        for t in range(0, 360, 2):
            a = math.radians(t)
            x = 52 + math.cos(a) * r * 0.94
            y = 52 + math.sin(a) * r
            p.set(x, y, 2 if math.cos(a - 2.3) < 0 else 5)
    for k in range(12):
        a = k * math.pi / 6 + 0.13
        p.line(52 + math.cos(a) * 10, 52 + math.sin(a) * 10, 52 + math.cos(a) * 31, 52 + math.sin(a) * 33, 3)
    # the focus: a hard white star
    p.blob(52, 52, 6, 6, [5, 6, 7], flat=0.0)
    p.line(40, 52, 64, 52, 7); p.line(52, 40, 52, 64, 7)
    p.line(46, 46, 58, 58, 6); p.line(46, 58, 58, 46, 6)
    # inner ring (brass) round the lens rim
    for t in range(360):
        a = math.radians(t)
        x = 52 + math.cos(a) * 33
        y = 52 + math.sin(a) * 35
        col = 11 if math.cos(a + 2.3) > 0.4 else (10 if math.cos(a + 2.3) > -0.3 else 9)
        p.set(x, y, col); p.set(x + math.cos(a), y + math.sin(a), 8)
    # outer gimbal ring, in front
    for t in range(360):
        a = math.radians(t)
        x = 52 + math.cos(a) * 46
        y = 52 + math.sin(a) * 20
        if math.sin(a) >= 0:
            p.blob(x, y, 2.6, 2.6, BR, flat=0.3)
    # pivots
    for x in (6, 98):
        p.blob(x, 52, 4, 4, BR, gloss=0.2)
    # orbiting prism shards
    for (x, y, s) in ((10, 20, 5), (92, 16, 6), (96, 84, 4), (6, 86, 4)):
        p.poly([(x, y - s), (x + s * 0.7, y + s * 0.5), (x - s * 0.7, y + s * 0.5)],
               lambda xx, yy: [14, 6, 15, 5][(xx + yy) % 4])
        p.set(x, y - s, 7)
    return p.finish(), pal


# ---------------------------------------------------------------------------
# The Hoarfrost (boss, the Rime Light: Mira alone)
# ---------------------------------------------------------------------------
def hoarfrost():
    """The Hoarfrost: a light-taker grown in the Rime Light's dark lamp,
    wearing the shape of a keeper. A tall figure in a keeper's long coat
    gone to ice, the hood empty but for two cold points, icicle fingers,
    a lantern held out that drinks light (black core, pale rim), and frost
    spreading over the floor from its hem."""
    pal = _pal(['#04060c',                                    # 1 outline
                '#2a4a6c', '#46709a', '#6a98c2', '#94bcdc', '#bcd8ee',   # 2-6 frozen coat (frost white over ice blue)
                '#a8c4dc', '#e4f0fa',                        # 7-8 rime
                '#000000',                                   # 9 void (the lantern's core)
                '#8ad8ff', '#d0f4ff',                        # 10-11 cold light
                '#3a3a4a', '#6a6a7a',                        # 12-13 iron
                '#5a3a28',                                   # 14 old coat brown showing
                '#ffffff'])                                  # 15 glint
    CO = [2, 3, 4, 5, 6]
    RI = [6, 7, 8]
    p = Paint(84, 116, [CO, RI, [12, 13]])
    # frost spreading over the floor from the hem
    for k in range(18):
        a = math.pi * (k / 17)
        L = 14 + (k % 3) * 6
        p.line(40, 110, 40 + math.cos(a) * L * 1.6, 110 + math.sin(a) * 2 * 0 + 3, 7)
    p.blob(40, 111, 34, 3, [6, 7, 8], flat=0.0)
    # coat: long, flared, hanging stiff with ice
    p.poly([(30, 30), (50, 30), (60, 108), (40, 112), (18, 108)], lambda x, y: 3 if x < 36 else 4)
    for k in range(5):                                            # frozen folds
        x0 = 32 + k * 4
        p.line(x0, 36, 22 + k * 9, 108, 2)
        p.line(x0 + 1, 36, 23 + k * 9, 108, 5 if k > 1 else 4)
    # the old brown of the coat showing through at the breast
    p.poly([(36, 34), (46, 34), (44, 52), (38, 52)], 14)
    # rimed hem: icicles hanging
    for x in range(20, 60, 3):
        L = 3 + (x * 7 % 5)
        p.line(x, 108, x + 0.5, 108 + L, 8)
    # shoulders and the hood: empty, two cold points inside
    p.blob(40, 30, 14, 7, CO, rim=10)
    p.blob(42, 18, 10, 12, CO, rim=10)
    p.blob(44, 19, 6.4, 8, [10, 10, 11], flat=0.0)               # no face: the cold blue glow from the log
    p.blob(45, 19, 3.2, 4, [11, 15], flat=0.0)
    for x in range(34, 52, 2):                                    # rime on the hood's edge
        p.set(x, 8 + abs(x - 42) * 0.4, 8)
    # far arm hanging, icicle fingers
    p.tube([(30, 34), (24, 56), (24, 70)], 4.0, 3.0, CO[:4])
    for k in range(4):
        p.line(22 + k * 1.5, 70, 21 + k * 2, 78 + k, 7)
    # near arm held out toward the party with the lantern
    p.tube([(50, 34), (62, 46), (70, 50)], 4.4, 3.4, CO)
    for k in range(4):
        p.line(70, 50 + k, 75, 48 + k * 1.5, 7)
    p.line(73, 50, 73, 56, 12)
    # the lantern that drinks light: iron cage, black core, pale rim pulled inward
    p.blob(73, 66, 8, 10, [12, 13, 13], flat=0.2)
    p.blob(73, 66, 6, 8, [10, 11], flat=0.0)
    p.blob(73, 66, 4.6, 6.6, [9, 9])
    for x in (68, 73, 78):
        p.line(x, 57, x, 75, 12)
    p.line(66, 57, 80, 57, 13); p.line(66, 75, 80, 75, 13)
    # threads of light being drawn into it
    for (x0, y0) in ((84, 46), (84, 86), (60, 90), (82, 60)):
        p.line(x0, y0, 73 + (x0 - 73) * 0.4, 66 + (y0 - 66) * 0.4, 11)
        p.set(x0, y0, 15)
    return p.finish(), pal


# ---------------------------------------------------------------------------
# Bombard (Gale Rock basin): an Admiralty swivel gun on a salt sledge
# ---------------------------------------------------------------------------
def bombard():
    """Bombard: no drone, a crewless Admiralty swivel gun bolted to a salt
    sledge. Long curved runners, a plank bed, an iron barrel on a trunnion
    carriage, a powder keg and shot lashed behind, a lit fuse at the vent and
    a clockwork snuffer-drum that drives it. Faces right, muzzle at the party."""
    pal = _pal(['#0a0a0c',                                    # 1 outline
                '#1e2228', '#363c46', '#566070', '#7c8898', '#b4c0cc',   # 2-6 iron
                '#3a2414', '#5e3c22', '#86603a', '#b08a5a',   # 7-10 wood
                '#d8c490',                                   # 11 rope
                '#8a6a2a', '#d0a848',                        # 12-13 brass
                '#ff9030', '#fff0a0'])                       # 14 fuse glow, 15 spark
    IR = [2, 3, 4, 5, 6]
    WD = [7, 8, 9, 10]
    p = Paint(80, 60, [IR, WD])
    # far runner, behind
    p.tube([(8, 50), (40, 52), (66, 51)], 1.6, 1.6, [7, 7, 8])
    p.tube([(66, 51), (72, 48), (74, 44)], 1.6, 1.2, [7, 8])
    # sledge bed: a plank deck in 1:2 perspective with plank seams
    p.poly([(6, 46), (62, 44), (70, 48), (14, 51)], lambda x, y: 8 if (x // 9 + (y > 48)) % 2 else 9)
    for k in range(7):
        x = 12 + k * 8.5
        p.line(x, 45.5 - k * 0.2, x + 4, 50.5 - k * 0.2, 7)
    p.line(6, 46, 62, 44, 10)                                          # lit edge
    p.line(14, 51, 70, 48, 7); p.line(14, 52, 70, 49, 1)               # shadow edge
    # near runner, curling up at the front, iron shod
    p.tube([(4, 55), (40, 57), (64, 56)], 2.2, 2.2, WD)
    p.tube([(64, 56), (72, 53), (77, 47), (76, 43)], 2.2, 1.4, WD)
    p.line(6, 57.5, 64, 58.2, 3); p.line(64, 58, 73, 55, 3); p.line(73, 55, 78, 48, 4)
    for x in (16, 36, 56):                                              # stanchions
        p.tube([(x, 50), (x + 1, 55)], 1.3, 1.3, [7, 8])
    # carriage cheeks (trunnion block)
    p.poly([(26, 44), (30, 32), (44, 30), (50, 44)], lambda x, y: 8 if x < 38 else 9)
    p.line(26, 44, 30, 32, 7); p.line(30, 32, 44, 30, 10)
    p.blob(37, 37, 2.2, 2.2, [12, 13], gloss=0.3)                       # brass pivot boss
    # barrel: tapering iron tube, breech knob left, muzzle swell right
    p.tube([(16, 30), (40, 27), (64, 23)], 6.2, 4.0, IR, gloss=0.25)
    p.blob(66, 22.5, 3.2, 5.8, IR, rot=-0.15, rim=4)                   # muzzle swell
    p.blob(67.5, 22.2, 1.6, 3.4, [1, 1], rot=-0.15)                    # bore
    p.blob(11, 31, 3.2, 3.2, IR, gloss=0.3)                            # cascabel knob
    for (x, y) in ((22, 29.2), (34, 27.6), (52, 25)):                  # reinforcing bands
        for dx in (0, 1):
            for d in range(-7, 8):
                if p.get(x + dx, y + d) in IR:
                    p.set(x + dx, y + d, 13 if (d < -2 and dx == 0) else 12)
    for x in range(14, 62):                                            # top sheen
        y = 30 - (x - 16) * (7 / 48.0) - (5.6 - (x - 16) * 1.9 / 48.0)
        if p.get(x, y) in IR and p.get(x, y) != 12 and x % 7:
            p.set(x, y, 6 if x < 40 else 5)
    # touch-hole fuse: smoking, lit
    p.line(24, 23, 22, 18, 11); p.line(22, 18, 24, 14, 11)
    p.set(24, 13, 14); p.set(25, 12, 15); p.set(23, 12, 14); p.set(24, 11, 15)
    p.set(26, 10, 14); p.set(21, 10, 14)
    # powder keg + shot behind the carriage
    p.blob(13, 41, 6, 5, WD, rim=7)
    for yb in (38, 44):
        p.line(7, yb, 19, yb, 12)
    p.line(8, 36, 17, 46, 11); p.line(17, 36, 8, 46, 11)               # lashing
    for (x, y) in ((54, 41), (59, 42), (56.5, 38.5)):
        p.blob(x, y, 2.4, 2.4, IR, gloss=0.4)
    # clockwork snuffer drum: the thing that drives it (Clockwright work)
    p.blob(45, 40, 4.5, 4.5, [12, 12, 13], gloss=0.3)
    for a in range(8):
        t = a * math.pi / 4
        p.set(45 + 5.2 * math.cos(t), 40 + 5.2 * math.sin(t), 12)
    p.line(45, 40, 47, 37, 1); p.set(45, 40, 1)
    # tow rope trailing off the front runner
    p.line(76, 43, 79, 46, 11)
    return p.finish(), pal


PAINTED_CH6 = {
    'sledgegun:iron': bombard,
    'gull:cinder': cinder_gull,
    'picker:wreck': wreck_picker,
    'heron:rot': rot_heron,
    'scorpion:glass': glass_scorpion,
    'hare:frost': frost_hare,
    'matron_boss:fire': cinder_matron,
    'roc_boss:storm': tempest_roc,
    'toad_boss:mire': mire_mother,
    'crystal_boss:glass': prime_lens,
    'golem_boss:ice': hoarfrost,
}


if __name__ == '__main__':
    import sys
    from PIL import Image
    pics = [f() for f in PAINTED_CH6.values()]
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
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ch6_enemies.png'
    sheet.save(out)
    print('wrote', out)
