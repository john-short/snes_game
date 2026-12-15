#!/usr/bin/env python3
"""Field sprites (16x24) of the four heroes from the rig tool, so the field
and battle versions share one body each (thread "Redraw the battle party").

    python3 tools/art/field_rig.py [OUT.png]     sheet: rig frames above the fieldcast ones

Same frame format as fieldcast.py (9 frames: down, up, left x stand, step 1,
step 2; SLOT letters; head rows 0-9, belt row 15, feet on 22, shadow 22-23,
full ink outline, arms in columns 0-3 / 12-15). sprites.py takes these for
mira/osk/pell/tamsin through CUSTOM_FRAMES.

Stages, as for the battle frames (docs/PIPELINES.md "Rig tool"):
  1. a three-view body (front, back, left profile) from one set of proportions
     (FIELD) with the walk as leg/arm swings on the skeleton;
  2. volumes drawn at 8x in two-step cel ramps (base + shade);
  3. majority reduction (crisp at this size), full ink outline;
  4. fieldcast's lightpass (right rims to the shade step, hair light) and 1 px
     stamps: eyes, mouths, buttons, epaulettes, belts;
  5. hand edits from assets/art/rig/field_party.edits.
Osk's head is the wolf armature again (rig/armature/wolfhead.py), turned to
each view.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pixel import Canvas  # noqa: E402
from rig import render, reduce, cleanup, edits, head3d  # noqa: E402
from rig.armature import wolfhead  # noqa: E402
import fieldcast as FC  # noqa: E402

W, H = 16, 24
L = FC.SLOT
o, s, S, h, Hh, c, C, p, P, e, b, w, a, A, g = (L[k] for k in 'osShHcCpPebwaAg')
RIG_EDITS = os.path.join(HERE, '..', '..', 'assets', 'art', 'rig', 'field_party.edits')
HEROES = ['mira', 'osk', 'pell', 'tamsin']
DIRS = ('down', 'up', 'left')

# one set of proportions per hero (output px); x centre 8
FIELD = {
    'mira':   dict(hw=4.5, hh=4.5, sh=3.1, waist=2.7, hip=1.6, leg_r=1.15, arm_r=1.0),
    'osk':    dict(hw=4.7, hh=4.6, sh=3.9, waist=3.4, hip=1.9, leg_r=1.5, arm_r=1.35, depth=3.4),
    'pell':   dict(hw=4.6, hh=4.5, sh=2.9, waist=2.6, hip=1.5, leg_r=1.1, arm_r=0.95),
    'tamsin': dict(hw=4.4, hh=4.5, sh=3.0, waist=2.5, hip=1.5, leg_r=1.1, arm_r=0.95),
}
HEAD_C = (8.0, 5.3)
SH_Y, WAIST_Y, HIP_Y, FOOT_Y = 10.6, 15.4, 16.2, 21.4


class F:
    def __init__(self, name, d, step):
        self.name, self.d, self.step = name, d, step
        self.pr = FIELD[name]
        self.hi = render.Hi(W, H)
        self.post = []
        self.swing = (0, 1, -1)[step]          # +1: near/left leg forward

    def put(self, x, y, col):
        self.post.append(lambda fr, x=x, y=y, col=col: cleanup.put(fr, x, y, col))


def R2(base, shade):
    """Flat base colour: at 16x24 the shading is fieldcast's lightpass (right
    rims and undersides to the shade step), like every other field actor; a
    cel band at this size only muddies the read (field rig r1)."""
    return base


# ---------------------------------------------------------------------------
# bodies
def legs(f, pants=(p, P), boot=b, coat=False):
    pr = f.pr
    if f.d == 'left':
        # profile: thighs swing from one hip; the near leg (drawn last) forward on step 1
        hip = (8.4, HIP_Y)
        for k, near in ((-1, False), (1, True)):
            sw = f.swing * k
            foot = (8.4 - sw * 2.2, FOOT_Y - (0.8 if sw < 0 else 0))
            knee = ((hip[0] + foot[0]) / 2 - 0.4 - sw * 0.3, (hip[1] + foot[1]) / 2)
            ramp = R2(pants[1], pants[1]) if not near else R2(*pants)
            f.hi.tube([hip, knee, (foot[0], foot[1] - 0.9)], pr['leg_r'], pr['leg_r'] - 0.1, ramp)
            f.hi.ellipse((foot[0] - 0.7, foot[1]), 1.6, 0.85, boot)
        return
    for side in (-1, 1):
        x = 8 + side * pr['hip']
        lift = 1.0 if f.swing == side else 0.0         # the stepping leg lifts a pixel
        foot_y = FOOT_Y - lift
        f.hi.tube([(x, HIP_Y - 0.5), (x, foot_y - 0.6)], pr['leg_r'], pr['leg_r'] - 0.1, R2(*pants))
        f.hi.ellipse((x, foot_y), pr['leg_r'] + 0.35, 0.85, boot)


def torso(f, cloth=(c, C)):
    pr = f.pr
    if f.d == 'left':
        dp = f.pr.get('depth', 2.4)                  # chest depth in profile (Osk: as bulky as his front)
        f.hi.tube([(8.3, SH_Y + 0.4 + (dp - 2.4) * 0.3), (8.4, WAIST_Y + 0.6)], dp, dp - 0.3, R2(*cloth))
        return
    top, bot = pr['sh'], pr['waist']
    f.hi.poly([(8 - top, SH_Y), (8 + top, SH_Y), (8 + bot + 0.2, WAIST_Y + 1), (8 - bot - 0.2, WAIST_Y + 1)], cloth[0])
    f.hi.poly([(8 + top * 0.45, SH_Y), (8 + top, SH_Y), (8 + bot + 0.2, WAIST_Y + 1), (8 + bot * 0.4, WAIST_Y + 1)],
              cloth[1])


def arms(f, sleeve=(c, C), skin=s, only=None):
    pr = f.pr
    if f.d == 'left':
        sw = -f.swing
        sh = (8.6, SH_Y + 0.6)
        hand = (8.6 - sw * 1.6, WAIST_Y - 0.2 + abs(sw) * -0.2)
        f.hi.tube([sh, hand], pr['arm_r'], pr['arm_r'] - 0.15, R2(*sleeve))
        f.hi.ellipse((hand[0], hand[1] + 0.5), 0.85, 0.85, skin)
        return
    for side in (-1, 1):
        if only and side != only:
            continue
        x0 = 8 + side * (pr['sh'] + 0.4)
        fwd = 0.6 if f.swing == -side else 0.0         # the arm opposite the stepping leg swings forward
        hand = (x0 + side * 0.2, WAIST_Y + 0.2 - fwd)
        f.hi.tube([(x0, SH_Y + 0.8), hand], pr['arm_r'], pr['arm_r'] - 0.1, R2(*sleeve))
        if f.d == 'down':
            f.hi.ellipse((hand[0], hand[1] + 0.5), 0.8, 0.8, skin)


def human_head(f):
    hx, hy = HEAD_C
    pr = f.pr
    f.hi.ellipse((hx - (0.6 if f.d == 'left' else 0), hy + 0.2), pr['hw'] - 0.3, pr['hh'] - 0.2, R2(s, S))
    if f.d == 'left':
        f.hi.ellipse((hx - 3.0, hy + 1.6), 1.6, 1.7, s)            # cheek and jaw forward
        f.hi.poly([(hx - 4.5, hy + 0.6), (hx - 5.4, hy + 1.6), (hx - 4.4, hy + 1.9)], s)   # nose


def face(f, eyes=e, mouth=True):
    hx, hy = HEAD_C
    if f.d == 'down':
        f.put(hx - 2, hy + 1, eyes); f.put(hx - 2, hy + 2, eyes)
        f.put(hx + 1, hy + 1, eyes); f.put(hx + 1, hy + 2, eyes)
        if mouth:
            f.put(hx - 1, hy + 3.6, S)
    elif f.d == 'left':
        f.put(hx - 3, hy + 1, eyes); f.put(hx - 3, hy + 2, eyes)
        if mouth:
            f.put(hx - 4, hy + 3.6, S)


# ---------------------------------------------------------------------------
# heroes
def hair_long(f, tail_sway=0.0):
    hx, hy = HEAD_C
    hi = f.hi
    if f.d == 'down':
        hi.ellipse((hx, hy - 2.2), 4.7, 2.9, R2(h, Hh))
        hi.poly([(hx - 4.8, hy - 1.5), (hx - 3.6, hy - 1), (hx - 3.8, hy + 4.6), (hx - 4.9, hy + 5.0)], h)   # side locks
        hi.poly([(hx + 4.8, hy - 1.5), (hx + 3.6, hy - 1), (hx + 3.8, hy + 4.6), (hx + 4.9, hy + 5.0)], Hh)
        hi.poly([(hx - 3.6, hy - 1.6), (hx - 0.4, hy - 3.2), (hx + 1.6, hy - 1.4), (hx - 2.4, hy - 0.8)], h)  # fringe
    elif f.d == 'up':
        hi.ellipse((hx, hy - 0.4), 4.7, 4.6, R2(h, Hh))
        hi.poly([(hx - 3.6, hy + 2), (hx + 3.6, hy + 2), (hx + 3.0, hy + 7.6), (hx - 2.6, hy + 7.4)], h)  # hair down the back
        hi.poly([(hx + 0.8, hy + 2), (hx + 3.6, hy + 2), (hx + 3.0, hy + 7.6), (hx + 0.8, hy + 7.4)], Hh)
    else:
        hi.ellipse((hx + 0.6, hy - 1.0), 4.6, 3.8, R2(h, Hh))
        hi.poly([(hx + 1.0, hy - 2), (hx + 4.6, hy - 0.4), (hx + 4.4 + tail_sway, hy + 7.4), (hx + 2.2, hy + 6.6),
                 (hx + 1.2, hy + 2)], h)
        hi.poly([(hx + 3.0, hy), (hx + 4.6, hy - 0.4), (hx + 4.4 + tail_sway, hy + 7.4), (hx + 3.2, hy + 7.0)], Hh)
        hi.poly([(hx - 4.4, hy - 1.6), (hx - 1.0, hy - 3.8), (hx + 0.4, hy - 1.2), (hx - 3.2, hy - 0.6)], h)   # fringe


def draw_mira(f):
    legs(f)
    if f.d != 'left':
        # open coat tails over the trousers
        for side in (-1, 1):
            x = 8 + side * 2.6
            f.hi.poly([(x - 1.4, WAIST_Y + 0.4), (x + 1.4, WAIST_Y + 0.4), (x + side * 0.6 + 1.3, 19.6),
                       (x + side * 0.6 - 1.3, 19.6)], C if side > 0 or f.d == 'up' else c)
        if f.d == 'up':
            f.hi.poly([(5.2, WAIST_Y + 0.4), (10.8, WAIST_Y + 0.4), (11.4, 19.6), (4.6, 19.6)], c)
    else:
        f.hi.poly([(6.6, WAIST_Y), (10.2, WAIST_Y), (11.6 + f.swing * 0.3, 19.8), (7.4, 19.8)], C)
    torso(f)
    human_head(f)
    hair_long(f, tail_sway=f.swing * 0.4)
    arms(f)
    face(f)
    if f.d == 'down':
        for y in (11.5, 13.5):
            f.put(7, y, a)
        f.put(5, 15, b); f.put(6, 15, b); f.put(9, 15, b); f.put(10, 15, b)      # belt
    elif f.d == 'left':
        f.put(6, 12.5, a); f.put(6, 14.5, a)
        for x in (6, 7, 8, 9):
            f.put(x, 15.2, b)


def draw_pell(f):
    hx, hy = HEAD_C
    legs(f)
    # long robe to the shins, hem swinging
    if f.d == 'left':
        f.hi.poly([(6.6, WAIST_Y - 1), (10.2, WAIST_Y - 1), (11.4 + f.swing * 0.5, 20.4), (6.0 - f.swing * 0.5, 20.4)],
                  c)
        f.hi.poly([(9.0, WAIST_Y - 1), (10.2, WAIST_Y - 1), (11.4 + f.swing * 0.5, 20.4), (9.6, 20.4)], C)
    else:
        f.hi.poly([(4.8, WAIST_Y - 1), (11.2, WAIST_Y - 1), (12.0, 20.4), (4.0, 20.4)], c)
        f.hi.poly([(8.8, WAIST_Y - 1), (11.2, WAIST_Y - 1), (12.0, 20.4), (9.2, 20.4)], C)
    torso(f)
    if f.d != 'up':                                   # satchel on the right hip
        x = 11.6 if f.d == 'down' else 10.6
        f.hi.ellipse((x, WAIST_Y + 0.6), 1.3, 1.5, R2(a, A))
    human_head(f)
    hi = f.hi
    # spiky blond hair: a cap with spikes
    if f.d == 'left':
        hi.ellipse((hx + 0.8, hy - 1.4), 4.5, 3.4, R2(h, Hh))
        spikes = [(-4.6, -1.2, -6.4, -2.6), (-2.4, -3.6, -3.4, -5.8), (0.6, -4.0, 1.2, -6.2), (3.4, -2.8, 5.6, -4.0),
                  (4.4, 0.4, 6.2, 1.4)]
    else:
        hi.ellipse((hx, hy - 1.6), 4.7, 3.4, R2(h, Hh))
        spikes = [(-4.2, -1.0, -5.8, -2.4), (-2.2, -3.4, -3.2, -5.6), (0.4, -4.0, 0.6, -6.0), (2.6, -3.4, 3.8, -5.4),
                  (4.2, -1.0, 5.8, -2.4)]
        if f.d == 'down':
            hi.poly([(hx - 4.0, hy - 1.4), (hx - 1.0, hy - 2.6), (hx + 0.4, hy + 0.2), (hx - 2.6, hy - 0.2)], h)
        else:
            hi.ellipse((hx, hy + 0.4), 4.5, 3.8, R2(h, Hh))
    for bx, by, tx, ty in spikes:
        hi.poly([(hx + bx - 1.2, hy + by + 0.6), (hx + tx, hy + ty), (hx + bx + 1.2, hy + by + 0.8)], h if tx <= 1 else Hh)
    arms(f)
    face(f)
    if f.d == 'down':                                 # satchel strap and sash
        for k in range(5):
            f.put(5 + k, 11 + k * 0.9, a)
        for x in range(5, 11):
            f.put(x, 15, A)


def draw_tamsin(f):
    hx, hy = HEAD_C
    legs(f, pants=(w, P), boot=Hh)                    # white breeches, black boots
    if f.d != 'down':                                 # cutaway tails behind
        if f.d == 'up':
            f.hi.poly([(5.2, WAIST_Y), (10.8, WAIST_Y), (10.4, 18.8), (5.6, 18.8)], C)
        else:
            f.hi.poly([(8.6, WAIST_Y - 0.4), (10.4, WAIST_Y - 0.4), (11.2 + f.swing * 0.3, 18.8), (9.0, 18.8)], C)
    torso(f)
    human_head(f)
    hi = f.hi
    if f.d == 'left':
        hi.ellipse((hx + 0.7, hy - 1.2), 4.5, 3.6, R2(h, Hh))
        hi.ellipse((hx + 3.6, hy - 4.6), 1.8, 1.6, R2(h, Hh))     # the topknot, pinned high at the back
        hi.poly([(hx - 4.4, hy - 1.0), (hx - 1.2, hy - 3.6), (hx + 0.6, hy - 1.0), (hx - 3.4, hy - 0.2)], h)
        hi.poly([(hx + 1.2, hy - 1.6), (hx + 4.4, hy - 0.4), (hx + 3.6, hy + 3.4), (hx + 1.6, hy + 1.6)], Hh)
    else:
        hi.ellipse((hx, hy - 1.4), 4.6, 3.5, R2(h, Hh))
        hi.ellipse((hx + 0.2, hy - 4.8), 1.9, 1.5, R2(h, Hh))
        if f.d == 'up':
            hi.ellipse((hx, hy + 0.2), 4.4, 3.8, R2(h, Hh))
        else:
            hi.poly([(hx - 4.0, hy - 1.0), (hx - 0.4, hy - 3.0), (hx + 2.8, hy - 1.2), (hx - 2.6, hy - 0.2)], h)
    arms(f)
    face(f)
    if f.d in ('down', 'up'):
        for x in (4, 5, 10, 11):                      # gold epaulettes
            f.put(x, SH_Y, a)
        f.put(4, SH_Y + 1, A); f.put(11, SH_Y + 1, A)
        if f.d == 'down':                             # white crossbelt
            for k in range(6):
                f.put(5 + k, 11 + k * 0.8, w)
                f.put(10 - k, 11 + k * 0.8, w)
        for x in range(5, 11):
            f.put(x, 15, w)
    else:
        f.put(9, SH_Y, a); f.put(10, SH_Y, a); f.put(10, SH_Y + 1, A)
        for x in range(6, 10):
            f.put(x, 15, w)


WOLF = wolfhead.landmarks()


def wolf_head(f):
    """Osk's head from the wolf armature at field size: front, back or the
    left profile, the same skull as the battle frames."""
    yaw = {'down': 0.0, 'up': 180.0, 'left': -82.0}[f.d]
    v = head3d.View(WOLF, yaw, 4.0 if f.d != 'up' else -4.0, 0.0, 0.39,
                    at=(8.2 if f.d == 'left' else 8.0, 5.9), angle=0.0)
    hi = f.hi
    Lm = dict(WOLF)
    near, far = ('f', 'n') if f.d == 'left' else ('n', 'f')
    for sd in ('n', 'f'):                     # ears read 1.3x at this size too
        x, y, z = Lm['ear_tip_' + sd]
        Lm['ear_tip_' + sd] = (x * 1.08, -6.4 + (y + 6.4) * 1.35, z)
    v = head3d.View(Lm, v.yaw, v.pitch, 0.0, v.s, at=v.at, sx=1.0 if f.d == 'left' else 1.25)   # front/back: as wide as the coat
    hi.poly(v.pts(['ear_f0_' + far, 'ear_tip_' + far, 'ear_b0_' + far]), Hh)
    hi.poly(v.ell((0, -1.6, -1.0), (6.6, 5.6, 7.4)), h)
    hi.poly(v.pts(['temple_' + near, 'cheek_' + near, 'ruff_' + near, 'ruff_lo_' + near, 'jaw_' + near]), h)
    hi.poly(v.pts(['temple_' + far, 'cheek_' + far, 'ruff_' + far, 'ruff_lo_' + far, 'jaw_' + far]), Hh)
    if f.d != 'up':
        hi.poly(v.pts(['stop_' + near, 'stop_c', 'stop_' + far, 'bridge_' + far, 'nose_' + far, 'lip_' + far, 'chin',
                       'lip_' + near, 'nose_' + near, 'bridge_' + near]), h)
        hi.poly(v.pts(['bridge_' + near, 'nose_' + near, 'lip_' + near, 'mouth_' + near, 'jowl_' + near,
                       'stop_' + near]), s)
        hi.poly(v.pts(['lip_c', 'lip_' + near, 'mouth_' + near, 'jaw_' + near, 'throat', 'chin']), S)
        if f.d == 'down':
            hi.poly(v.pts(['bridge_' + far, 'nose_' + far, 'lip_' + far, 'mouth_' + far, 'jowl_' + far,
                           'stop_' + far]), s)
    hi.poly(v.pts(['ear_f0_' + near, 'ear_tip_' + near, 'ear_b0_' + near]), h)
    if f.d != 'up':
        hi.poly(v.pts([(-3.4 if near == 'n' else 3.4, -6.0, 0.8), 'ear_tip_' + near,
                       (-6.6 if near == 'n' else 6.6, -4.4, -0.4)]), S)
        nose = v.pt((0.0, 1.0, 17.4))
        f.put(*nose, o)
        for sd in ((near,) if f.d == 'left' else ('n', 'f')):
            ex, ey = v.P['eye_' + sd]
            f.put(ex, ey, e)


def draw_osk(f):
    if f.d != 'up':
        tail(f)
    legs(f, boot=Hh)
    # oilskin coat to the knee
    if f.d == 'left':
        f.hi.poly([(4.8, WAIST_Y - 1), (11.8, WAIST_Y - 1), (12.6 + f.swing * 0.4, 19.6), (4.2, 19.6)], c)
        f.hi.poly([(9.4, WAIST_Y - 1), (11.8, WAIST_Y - 1), (12.6 + f.swing * 0.4, 19.6), (9.8, 19.6)], C)
    else:
        f.hi.poly([(4.0, WAIST_Y - 1), (12.0, WAIST_Y - 1), (12.6, 19.6), (3.4, 19.6)], c)
        f.hi.poly([(8.6, WAIST_Y - 1), (12.0, WAIST_Y - 1), (12.6, 19.6), (9.0, 19.6)], C)
    torso(f)
    if f.d == 'down':                                  # pale chest fur in the collar
        f.hi.poly([(6.4, SH_Y), (9.6, SH_Y), (8.0, SH_Y + 3.6)], s)
    wolf_head(f)
    arms(f, skin=h)
    if f.d == 'up':
        tail(f)
    if f.d != 'left':
        for x in range(4, 12):
            f.put(x, 15, b)
        f.put(7, 15, a)
    else:
        for x in range(6, 10):
            f.put(x, 15, b)


def tail(f):
    sw = f.swing * 0.8
    if f.d == 'down':
        f.hi.tube([(11.0, 15.4), (13.0, 17.2), (13.6 + sw, 19.6)], 1.0, 1.3, R2(h, Hh))
        f.hi.ellipse((13.6 + sw, 20.2), 1.0, 0.9, g)
    elif f.d == 'up':
        f.hi.tube([(8.0, 14.6), (8.2, 17.4), (8.0 + sw, 20.2)], 1.2, 1.5, R2(h, Hh))
        f.hi.ellipse((8.0 + sw, 20.8), 1.2, 0.9, g)
    else:
        f.hi.tube([(10.2, 15.0), (12.4, 16.2), (14.0, 17.8 + sw)], 1.0, 1.3, R2(h, Hh))
        f.hi.ellipse((14.4, 18.6 + sw), 1.0, 0.9, g)


DRAW = {'mira': draw_mira, 'osk': draw_osk, 'pell': draw_pell, 'tamsin': draw_tamsin}


# ---------------------------------------------------------------------------
def render_frame(name, d, step):
    f = F(name, d, step)
    DRAW[name](f)
    fr = reduce.majority(f.hi)
    fr = cleanup.orphans(fr)
    fr = cleanup.outline(fr, o, lit_dark=False)
    cv = Canvas(W, H)
    cv.px = fr
    FC.lightpass(cv, d, 0, 22)
    for st in f.post:
        st(cv.px)
    FC._shadow(cv)
    return f, cv


def key(name, d, step):
    return '%s %s %d' % (name, d, step)


def rig_keys():
    return [key(n, d, st) for n in HEROES for d in DIRS for st in (0, 1, 2)]


def rig_auto(k):
    n, d, st = k.split()
    return render_frame(n, d, int(st))[1].px


# Which facings ship from the rig; the rest stay fieldcast's hand letters.
# Fresh-eyes compare (milestones/battle-party-r1/field): the rig wins Osk's
# profile and back (a real snout and pricked ears from the wolf armature)
# and Pell's front and profile (robe outline, satchel strap, eyes clear of
# the fringe); the hand letters win Mira, Tamsin and the rest at 16x24.
SHIP = {'osk': ('up', 'left'), 'pell': ('down', 'left')}


def shipped_frames(name, spec):
    """The frames sprites.py ships for a hero: rig facings from SHIP, the
    others from fieldcast.frames(spec)."""
    rig = field_frames(name)
    hand = FC.frames(spec)
    return [rig[i] if DIRS[i // 3] in SHIP.get(name, ()) else hand[i] for i in range(9)]


def field_frames(name):
    """9 Canvases in fieldcast order, hand edits applied; the walk bob is NOT
    in them (sprites.sheet_frames adds it)."""
    ed = edits.load(RIG_EDITS)
    out = []
    for d in DIRS:
        for st in (0, 1, 2):
            cv = render_frame(name, d, st)[1]
            cv.px = cleanup.apply_edits(cv.px, ed.get(key(name, d, st)))
            out.append(cv)
    return out


def main():
    import sprites
    from rig import sheet
    from PIL import Image
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'build', 'field_rig.png')
    rows = []
    for pid, n in enumerate(HEROES):
        pal = [(0, 0, 0)] + [tuple(cc) for cc in sprites.PALETTES[pid][1:16]]
        spec = dict(sprites.SHEETS[pid][2])
        new = [f.px for f in field_frames(n)]
        old = [f.px for f in FC.frames(spec)]
        rows.append(sheet.grid(new, pal, 9, scale=6))
        rows.append(sheet.grid(old, pal, 9, scale=6))
    sheet.stack(rows, gap=6).save(out)
    print('wrote', out)


if __name__ == '__main__':
    main()
