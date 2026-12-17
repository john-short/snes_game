#!/usr/bin/env python3
"""Battle heroes built with the rig tool (tools/art/rig, docs/PIPELINES.md
"Rig tool"): one skeleton per hero with fixed bone lengths, posed per frame,
rendered at 8x in cel tones, reduced to 48x48, cleaned, then hand-edited.

    python3 tools/art/battle_rig.py [OUTDIR]     process sheets + pose grid

battle_party.py calls frames() for the art and keeps the palettes, tint,
masks and bank layout. The poses come from battle_party's skeleton table
(the joint points the reviews tuned), converted to rotations and IK targets
here, so limb lengths stay the same in every frame.

Stages per frame:
  1. solve the skeleton (rig.skeleton) for the pose;
  2. draw volumes on the 8x canvas (rig.render): tubes for limbs, domes for
     heads and fists, lit planes for coat panels;
  3. reduce (rig.reduce.average, material-aware);
  4. clean: stray pixels, selective outline, lit skin edges;
  5. stamp 1 px details at their joints: eyes, brows, nose, mouth, buttons,
     weapons (thin lines are pixel work, not something to reduce);
  6. hand edits from assets/art/rig/battle_party.edits (rig/edit.py).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))

from rig import humanoid, render, reduce, cleanup, edits, head3d  # noqa: E402
from rig.armature import wolfhead  # noqa: E402
from rig.skeleton import Pose  # noqa: E402
import battle_party as BP  # noqa: E402

W = H = 48
O, SK, HR, CO, TR, AC, LT = BP.O, BP.SK, BP.HR, BP.CO, BP.TR, BP.AC, BP.LT
GROUPS = [SK, HR, CO, TR, AC, [LT], [O]]
RIG_EDITS = os.path.join(HERE, '..', '..', 'assets', 'art', 'rig', 'battle_party.edits')

# Bone lengths per hero (output pixels). Osk: taller, broader, digitigrade
# (a long foot bone tilted forward from a raised hock).
PROP = {
    'mira': dict(spine=10.0, neck=1.6, head=4.6, upper=5.2, fore=4.6, hand=0.8,
                 thigh=6.8, shin=6.4, ankle=1.4, foot=3.0, weapon=12.0),
    'pell': dict(spine=9.6, neck=1.6, head=4.6, upper=5.0, fore=4.4, hand=0.8,
                 thigh=6.6, shin=6.2, ankle=1.4, foot=2.8, weapon=9.0),
    'tamsin': dict(spine=10.0, neck=1.7, head=4.6, upper=5.2, fore=4.6, hand=0.8,
                   thigh=6.8, shin=6.4, ankle=1.4, foot=3.0, weapon=7.0),
    'osk': dict(spine=10.8, neck=2.0, head=4.6, sh_f=3.0, sh_b=3.4, upper=5.8, fore=5.2, hand=0.9,
                hip=2.4, thigh=6.6, shin=5.4, ankle=4.2, ankle_a=62.0, foot=2.6, weapon=20.0, tail=11.0),
}
SKEL = {n: humanoid.build(p) for n, p in PROP.items()}


def _ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def _bend(sk, J0, upper, lower, target, want):
    """Pick the IK bend (+1/-1) that puts the middle joint nearest `want`."""
    best = None
    for b in (1, -1):
        J = sk.solve(Pose(J0.root, rot=J0.rot, abs=J0.abs, ik={lower: (target, b)}))
        d = math.dist(J[upper], want)
        if best is None or d < best[0]:
            best = (d, b)
    return best[1]


def pose_of(name, i):
    """battle_party skeleton points -> a rig Pose for this hero."""
    sk = SKEL[name]
    pr = sk.prop
    p = BP.skeleton_points(name, i)
    pel, nk, hd = p['pel'], p['nk'], p['hd']
    tilt = math.degrees(p['tilt'])
    a_spine = _ang(pel, nk)
    J = sk.solve(Pose(pel, abs={'spine': a_spine}))
    sp_end = J['spine']
    a_head = -90 + tilt
    hv = (pr['head'] * math.cos(math.radians(a_head)), pr['head'] * math.sin(math.radians(a_head)))
    a_neck = _ang(sp_end, (hd[0] - hv[0], hd[1] - hv[1]))
    ab = {'spine': a_spine, 'neck': a_neck, 'head': a_head,
          'f_ankle': pr['ankle_a'], 'b_ankle': pr['ankle_a'], 'f_foot': 180, 'b_foot': 180}
    w = p.get('w')
    if w is not None and 'weapon' in sk.bones:
        ab['weapon'] = 180 + w
    base = Pose(pel, abs=ab)
    ik = {}
    for s in ('f', 'b'):
        hand, elbow = p[s + 'h'], p[s + 'e']
        ik[s + '_fore'] = (hand, _bend(sk, base, s + '_upper', s + '_fore', hand, elbow))
        foot, knee = p[s + 'f'], p[s + 'k']
        tgt = humanoid.ankle_target(sk, foot[0] + 0.8)
        if i == 6:                      # lying: the legs lie along the ground, feet as drawn
            tgt = (foot[0] - 1.0, foot[1] - 1.4)
        ik[s + '_shin'] = (tgt, _bend(sk, base, s + '_thigh', s + '_shin', tgt, knee))
    if w is None and 'weapon' in sk.bones:
        pass
    misc = {k: p[k] for k in ('eyes', 'mouth', 'tail', 'glow', 'flash', 'wb', 'trail', 'smear', 'streak', 'lines', 'sweat', 'smoke',
                               'brow', 'drop')
            if k in p}
    pose = Pose(pel, abs=ab, ik=ik, tilt=p['tilt'], w=w, pose_i=i, **misc)
    if i == 6:                          # lying: feet point along the body, not level
        pose.abs['f_foot'] = pose.abs['b_foot'] = -60
        pose.abs['f_ankle'] = pose.abs['b_ankle'] = 0
    return pose


# ---------------------------------------------------------------------------
class Fig:
    def __init__(self, name, i):
        self.name, self.i = name, i
        self.sk = SKEL[name]
        self.pose = pose_of(name, i)
        self.J = self.sk.solve(self.pose)
        self.hi = render.Hi(W, H)
        self.roll = self.pose.get('tilt', 0.0)
        self.pre = []           # 1x stamps before the outline (weapons: they get outlined too)
        self.post = []          # 1x stamps after it (eyes, brows, buttons)
        self.big = name == 'osk'
        J = self.J
        a = math.radians(J.angle('spine'))
        self.up = (math.cos(a), math.sin(a))
        self.side = (-self.up[1], self.up[0])     # toward the back (right when upright)

    def H(self, dx, dy):
        """Head-local point: dx < 0 toward the face (left), y down."""
        c, s = math.cos(self.roll), math.sin(self.roll)
        hx, hy = self.J['head']
        return (hx + dx * c - dy * s, hy + dx * s + dy * c)

    def hpts(self, pts):
        return [self.H(*q) for q in pts]

    def along(self, p, k, side=0.0):
        return (p[0] + self.up[0] * k + self.side[0] * side, p[1] + self.up[1] * k + self.side[1] * side)


def back_ramp(r):
    return [r[0], r[0], r[1]] if len(r) >= 2 else r


def arm(f, s, sleeve, skin, r0=2.2, fist=1.7, cuff=None):
    J, hi = f.J, f.hi
    back = s == 'b'
    sl = back_ramp(sleeve) if back else sleeve
    sk = back_ramp(skin) if back else skin
    a, e, w = J.start[s + '_upper'], J[s + '_upper'], J[s + '_fore']
    hi.tube([a, e], r0, r0 - 0.3, sl)
    wr = J.local(s + '_fore', -1.2, 0, at_end=True)
    hi.tube([e, wr], r0 - 0.3, r0 - 0.6, sl)
    if cuff:
        hi.ellipse(wr, r0 - 0.4, r0 - 0.4, back_ramp(cuff) if back else cuff)
    hi.ellipse(w, fist, fist, sk)


def leg(f, s, trouser, boot, r0=2.6, digi=False, paw=None):
    J, hi = f.J, f.hi
    back = s == 'b'
    tr = back_ramp(trouser) if back else trouser
    bt = back_ramp(boot) if back else boot
    hip, knee, ank = J.start[s + '_thigh'], J[s + '_thigh'], J[s + '_shin']
    if digi:
        pw = back_ramp(paw) if back else paw
        hi.tube([hip, knee], r0, r0 - 0.5, tr)
        hi.tube([knee, ank], r0 - 0.6, 1.5, tr)
        heel = J[s + '_ankle']
        hi.tube([ank, heel], 1.5, 1.3, pw)
        toe = J[s + '_foot']
        hi.ellipse(((heel[0] + toe[0]) / 2, (heel[1] + toe[1]) / 2 - 0.9), 2.4, 1.3, pw)
        return
    hi.tube([hip, knee], r0, r0 - 0.4, tr)
    bt_top = J.local(s + '_shin', 2.6, 0)
    hi.tube([knee, bt_top], r0 - 0.4, r0 - 0.6, tr)
    heel = J[s + '_ankle']
    hi.tube([bt_top, heel], r0 - 0.5, r0 - 0.7, bt)
    toe = J[s + '_foot']
    hi.ellipse(((heel[0] + toe[0]) / 2 - 0.2, (heel[1] + toe[1]) / 2 - 1.0), 2.6, 1.5, bt)


def torso(f, ramp, top_r, bot_r):
    J = f.J
    a = f.along(J.start['spine'], 1.0)
    b = f.along(J['spine'], -0.6)
    f.hi.tube([a, b], bot_r, top_r, ramp, flat=0.1)


def coat_skirt(f, ramp, length, flare, front=True, hem=None, edge=None):
    """Coat tails / robe below the belt: three lit planes hanging from the
    hips along the body axis (front panel lit, back panel in shadow)."""
    pel = f.J.start['spine']
    d = (-f.up[0], -f.up[1])
    w0 = 3.4 if not f.big else 4.4
    def at(t, k, s):
        return (pel[0] + d[0] * k + f.side[0] * s, pel[1] + d[1] * k + f.side[1] * s)
    ff = flare if front else flare * 0.2
    edges = [(-w0, -w0 - ff), (-w0 * 0.33, -(w0 + ff) * 0.3), (w0 * 0.33, (w0 + flare) * 0.3), (w0, w0 + flare)]
    for j, col in enumerate((ramp[2], ramp[1], ramp[0])):
        (t0, b0), (t1, b1) = edges[j], edges[j + 1]
        f.hi.poly([at(0, -0.5, t0), at(0, -0.5, t1), at(0, length, b1), at(0, length, b0)], col)
    if hem is not None:
        f.hi.line([at(0, length - 0.5, -w0 - ff), at(0, length - 0.5, w0 + flare)], hem, 1.0)
    if edge is not None:                         # the tail's front edge, so it reads as a wedge over the leg
        f.hi.line([at(0, -0.5, -w0), at(0, length - 0.5, -w0 - ff)], edge, 0.9)


# ---------------------------------------------------------------------------
# 1x detail stamps (after reduction)
def ray(fr, start, u, a, b, col, side=None, col2=None):
    for k in range(int(a * 2), int(b * 2) + 1):
        x, y = start[0] + u[0] * k / 2, start[1] + u[1] * k / 2
        cleanup.put(fr, x, y, col)
        if side is not None:
            cleanup.put(fr, x + side[0], y + side[1], col2 if col2 is not None else col)


def weapon_post(f, kind):
    J = f.J
    if 'weapon' in J:
        a = math.radians(J.angle('weapon'))
        u = (math.cos(a), math.sin(a))
    else:
        u = (-1.0, 0.0)
    hand = J['f_fore']
    if f.pose.get('drop'):                       # KO: the weapon lies on the ground a little way from the hand
        dx, dy = f.pose.get('drop')
        hand = (hand[0] + dx, hand[1] + dy)
    if f.pose.get('wb'):                         # cast: the weapon in the back hand, raised out of the way
        hand = J['b_fore']
        a = math.radians(180 + f.pose.get('w', 80))
        u = (math.cos(a), math.sin(a))
    perp = (u[1], -u[0])
    if perp[1] > 0:
        perp = (-perp[0], -perp[1])
    # the second line of a 2 px weapon sits one pixel off along the axis nearest the perpendicular:
    # a diagonal offset left a gap every other pixel and read as a ladder (review r3)
    rp = (0, -1) if abs(perp[1]) >= abs(perp[0]) else ((1 if perp[0] > 0 else -1), 0)
    rn = (-rp[0], -rp[1])

    def go(fr):
        P = lambda p, k, q=(0, 0), j=0: (p[0] + u[0] * k + q[0] * j, p[1] + u[1] * k + q[1] * j)
        if kind == 'cutlass':
            guard = P(hand, 1.6)
            ray(fr, hand, u, -2.5, 0.5, AC[0])
            cleanup.put(fr, *P(hand, -3.0), AC[1])
            for k in (-1.5, -0.5, 0.5, 1.5):
                cleanup.put(fr, *P(guard, 0, perp, k), AC[1] if k < 0 else AC[0])
            ray(fr, guard, u, 1, 11, LT, rn, CO[2])
            cleanup.put(fr, *P(guard, 11.5), CO[2])
        elif kind == 'harpoon':
            ray(fr, hand, u, -9, 11, AC[0], rp, AC[1])     # r5: dark red wood, amber edge: apart from the grey fur and brown coat: wood vanished on the brown oilskin (r3)
            tip = P(hand, 11)
            ray(fr, tip, u, 0.5, 5, LT, rn, HR[1])
            cleanup.put(fr, *P(P(tip, 2.5), 0, perp, 2), LT)
            cleanup.put(fr, *P(P(tip, 1.5), 0, perp, 2.5), HR[1])
            cleanup.put(fr, *P(P(tip, 2.5), 0, perp, -2), HR[1])
            cleanup.put(fr, *P(P(tip, 1.5), 0, perp, -2.5), HR[0])
            cleanup.put(fr, *P(hand, -9.5), HR[2])
        elif kind == 'wand':
            ray(fr, hand, u, -1.5, 9, AC[0], rp, AC[1])
            tip = P(hand, 10.5)
            if f.pose.get('trail'):                  # strike: a green arc swept behind the tip
                for k in range(1, 6):
                    t = math.radians(-18 * k)
                    rx = (tip[0] - hand[0]) * math.cos(t) - (tip[1] - hand[1]) * math.sin(t)
                    ry = (tip[0] - hand[0]) * math.sin(t) + (tip[1] - hand[1]) * math.cos(t)
                    cleanup.put(fr, hand[0] + rx, hand[1] + ry, CO[2] if k < 4 else CO[1])
            for dx in (-1, 0, 1):                     # sea-glass crystal, 3x3 with a white core
                for dy in (-1, 0, 1):
                    cleanup.put(fr, tip[0] + dx, tip[1] + dy, CO[2])
            cleanup.put(fr, tip[0], tip[1], LT); cleanup.put(fr, tip[0] - 1, tip[1] - 1, LT)
            cleanup.put(fr, tip[0] - 2, tip[1] - 2, LT); cleanup.put(fr, tip[0] + 2, tip[1] - 2, CO[2])
        elif kind == 'pistol':
            # an L: steel barrel forward, brass lock on top, a wooden grip angled down and back
            # r6b (review: a 9 px white line read as a blade): a 7 px barrel, light top edge over a slate
            # underside (a cylinder), a dark muzzle, brass lock, and a 3 px reddish-wood grip
            BL = PISTOL_LEN()
            ray(fr, P(hand, 0, perp, 1), u, 0, BL, TR[0], rp, HR[1])
            cleanup.put(fr, *P(P(hand, 4.5), 0, perp, 1), LT); cleanup.put(fr, *P(P(hand, BL - 0.5), 0, perp, 1), LT)
            cleanup.put(fr, *P(P(hand, BL + 0.5), 0, perp, 1), O)
            if BL > 7:                                 # r14 (blind r13: a 3-4 px pistol): a heavier barrel
                ray(fr, P(hand, 1, perp, 2.2), u, 0, BL - 2, HR[0], rp, HR[0])
            cleanup.put(fr, *P(P(hand, 0.5), 0, perp, 2.4), AC[1]); cleanup.put(fr, *P(P(hand, 1.5), 0, perp, 2.2), AC[0])
            g = (-u[0] * 0.5 - perp[0] * 0.85, -u[1] * 0.5 - perp[1] * 0.85)
            ray(fr, P(hand, 0, perp, 0.5), g, 0, 3.5, SK[0])
            cleanup.put(fr, *P(P(hand, 0, perp, 0.5), 0, g, 3.6), O)
            if f.pose.get('flash'):                  # muzzle flash on the shot
                m = P(P(hand, PISTOL_LEN() + 2.0), 0, perp, 1)
                # r5: a 7 px star (the 3 px flash read as nothing)
                for dx, dy, c in ((0, 0, LT), (-1, 0, LT), (0, -1, LT), (-1, -1, LT), (1, 0, AC[1]), (0, 1, AC[1]),
                                  (-2, 0, AC[1]), (-1, 1, AC[1]), (-2, -1, AC[1]), (1, -1, AC[1]),
                                  (-3, 0, AC[1]), (-4, 0, AC[0]), (-5, 0, AC[0]), (0, -3, AC[1]), (0, 2, AC[1]),
                                  (-3, -3, AC[0]), (-3, 2, AC[0]), (2, -2, AC[0]), (2, 1, AC[0]), (0, -4, AC[0]),
                                  (-6, 0, AC[0]), (-2, -2, AC[1]), (-2, 1, AC[1]), (0, 3, AC[0]), (-4, -2, AC[0]), (-4, 1, AC[0])):   # r9: a bigger flash
                    cleanup.put(fr, m[0] + dx, m[1] + dy, c)
    f.pre.append(go)


def PISTOL_LEN():
    return (8.0 if BP.R15_SHORT else 10.0) if BP.R14_PISTOL else 7.0


def hset(f, dx, dy, col):
    f.post.append(lambda fr, p=f.H(dx, dy): cleanup.put(fr, p[0], p[1], col))


def eye_post(f, dx, dy, iris, closed=None):
    if closed == 'shut':
        hset(f, dx, dy + 1, O); hset(f, dx + 1, dy + 1, O)
        return
    if closed == 'tired':
        hset(f, dx, dy + 1, O); hset(f, dx + 1, dy + 1, O)
        hset(f, dx, dy, SK[0]); hset(f, dx + 1, dy, SK[0])
        return
    hset(f, dx, dy, LT); hset(f, dx + 1, dy, iris); hset(f, dx, dy + 1, iris); hset(f, dx + 1, dy + 1, O)


def human_head(f, kind='mira'):
    """r8 (reviews: the three humans shared one face): Mira a longer face with a pointed chin, Pell a round
    child's head with a soft short jaw, Tamsin a square jaw and a longer neck."""
    hi = f.hi
    rot = math.degrees(f.roll)
    if kind == 'pell':
        hi.ellipse(f.H(0, 0.0), 5.7, 5.6, SK, rot=rot)
        hi.ellipse(f.H(-2.6, 2.2), 3.0, 2.4, [SK[1], SK[2], SK[2]], rot=rot)
        hi.tube([f.H(0.8, 5.2), f.J['spine']], 1.7, 1.9, [SK[0], SK[0], SK[1]])
    elif kind == 'tamsin':
        hi.ellipse(f.H(0, 0.0), 5.0, 5.6, SK, rot=rot)
        hpoly(f, [(-5.4, 0.8), (-5.2, 4.4), (-2.6, 5.8), (1.4, 5.4), (2.4, 2.0)], SK[1])
        hpoly(f, [(-4.8, 1.2), (-4.6, 3.8), (-2.6, 5.0), (-1.0, 3.0)], SK[2])
        hi.tube([f.H(0.8, 6.2), f.J['spine']], 2.0, 2.2, [SK[0], SK[0], SK[1]])
    else:
        hi.ellipse(f.H(0, 0.2), 5.0, 6.0, SK, rot=rot)
        hi.ellipse(f.H(-3.3, 3.0), 2.5, 2.5, [SK[1], SK[2], SK[2]], rot=rot)
        hi.tube([f.H(0.8, 5.5), f.J['spine']], 1.9, 2.1, [SK[0], SK[0], SK[1]])


def face_post(f, brow, iris):
    st = f.pose.get('eyes')
    st = st if st != 'open' else None
    # expression at battle scale (r4): the near brow's two pixels carry it. 'angry' slopes down to the nose
    # (inner pixel low), 'pain' lifts the inner end (worry), 'happy' arches both up a pixel
    bw = f.pose.get('brow')
    if bw == 'angry':
        hset(f, -4.6, -0.8, brow)
        hset(f, -1.6, -0.6, brow); hset(f, -0.6, -1.6, brow)
    elif bw == 'pain':
        hset(f, -4.6, -1.8, brow)
        hset(f, -1.6, -2.0, brow); hset(f, -0.6, -1.0, brow)
    elif bw == 'happy':
        hset(f, -4.6, -1.8, brow)
        hset(f, -1.6, -2.0, brow); hset(f, -0.6, -2.0, brow)
    else:
        hset(f, -4.6, -1.2, brow)
        hset(f, -1.6, -1.4, brow); hset(f, -0.6, -1.4, brow)
    if st:
        hset(f, -4.3, 1, O)
    else:
        hset(f, -4.3, 0, iris); hset(f, -4.3, 1, O)
    eye_post(f, -1.4, 0, iris, st)
    hset(f, -6.0, 2.2, SK[1])
    m = f.pose.get('mouth')
    if m == 'open':
        hset(f, -4.4, 4.2, O); hset(f, -3.4, 4.2, O); hset(f, -4.0, 5.0, SK[0])
    elif m == 'grit':                            # clenched: a light tooth line between two dark lips
        hset(f, -4.6, 4.2, O); hset(f, -3.6, 4.2, LT); hset(f, -2.6, 4.2, O)
    elif m == 'shout':                           # wide open, a dark 2x2 mouth
        hset(f, -4.4, 4.0, O); hset(f, -3.4, 4.0, O); hset(f, -4.4, 5.0, O); hset(f, -3.4, 5.0, SK[0])
    elif m == 'smile':
        hset(f, -4.8, 3.8, SK[0]); hset(f, -3.8, 4.3, O); hset(f, -2.8, 4.0, SK[0])
    else:
        hset(f, -4.2, 4.2, SK[0]); hset(f, -3.2, 4.2, SK[0])
    hset(f, -1.0, 3.2, SK[2])


def hblob(f, dx, dy, rx, ry, ramp, rot=0.0):
    f.hi.ellipse(f.H(dx, dy), rx, ry, ramp, rot=rot + math.degrees(f.roll))


def hpoly(f, pts, col):
    f.hi.poly(f.hpts(pts), col)


def folds(f, bp, ramp, pleats=((-1.6, 1, 5), (1.8, 2, 5)), lit=(-2.8, 1, 4)):
    """r9 (reviews: flat 2-3 tone cloth): fold clusters below the belt, stamped only onto the cloth's own
    pixels: dark pleat lines (side offset, first and last row down from the belt) and one lit fold edge."""
    on = set(ramp)

    def st(fr, bp=bp):
        for sd, k0, k1 in pleats:
            for k in range(k0, k1):
                x, y = f.along(bp, -k, sd + 0.15 * k)
                xi, yi = int(x), int(y)
                if 0 <= xi < W and 0 <= yi < H and fr[yi][xi] in on and fr[yi][xi] != ramp[0]:
                    fr[yi][xi] = ramp[0]
        sd, k0, k1 = lit
        for k in range(k0, k1):
            x, y = f.along(bp, -k, sd - 0.1 * k)
            xi, yi = int(x), int(y)
            if 0 <= xi < W and 0 <= yi < H and fr[yi][xi] in on:
                fr[yi][xi] = ramp[2]
    f.post.append(st)


def hand_post(f, skin):
    """r9 (reviews: hands were 2x2 blobs): a lit knuckle pixel and a dark finger crease on the front fist."""
    if f.i == 6:
        return
    x, y = f.J['f_fore']

    def st(fr, x=x, y=y):
        for dx, dy, c in ((-1, -1, skin[2]), (0, 0, skin[0])):
            xi, yi = int(x + dx), int(y + dy)
            if 0 <= xi < W and 0 <= yi < H and fr[yi][xi] in skin:
                fr[yi][xi] = c
    f.post.append(st)


def belt(f, k, w_f, w_b, ramp, r=1.0):
    p = f.along(f.J.start['spine'], k)
    f.hi.tube([f.along(p, 0, -w_f), f.along(p, 0, w_b)], r, r, ramp)
    return p


# ---------------------------------------------------------------------------
def draw_mira(f):
    J, hi = f.J, f.hi
    sway = {3: 3, 5: -2, 2: 2, 6: 0}.get(f.i, 0)
    tx, ty = f.H(4, -1)
    hi.tube([(tx, ty), (tx + 3, ty + 4 - sway * 0.3), (tx + 5 + sway, ty + 9)], 2.6, 1.4, HR)
    arm(f, 'b', CO, SK, cuff=[AC[0], AC[0], AC[1]])
    leg(f, 'b', TR, [TR[0], TR[0], TR[1]])
    coat_skirt(f, CO, 9, 1.5, hem=CO[0])
    leg(f, 'f', TR, [TR[0], TR[1], TR[1]])
    torso(f, CO, 4.2, 3.6)
    b = belt(f, 1.5, 4, 3.5, [TR[0], TR[0], TR[1]])
    folds(f, b, CO, pleats=((-1.4, 1, 6), (2.0, 2, 7)), lit=(-2.8, 1, 5))
    f.post.append(lambda fr, p=f.along(b, 0, -2.5): cleanup.put(fr, *p, AC[1]))
    for k in (4.5, 7.5):
        f.post.append(lambda fr, p=f.along(J.start['spine'], k, -2.6): cleanup.put(fr, *p, AC[1]))
    c = f.along(J['spine'], -0.5)
    hi.ellipse((c[0] - 0.5, c[1]), 3.4, 1.6, CO)
    human_head(f)
    f.post.append(lambda fr, p=f.along(J['spine'], -2.5, -3): cleanup.put(fr, *p, AC[1]))
    hblob(f, 1.4, -3.2, 5.0, 3.6, HR, rot=14)
    hpoly(f, [(-5.6, -3.2), (-1, -6.8), (0.5, -2.8), (-2.5, -2.4), (-4.8, -1.8)], HR[1])
    hpoly(f, [(-5.2, -3.2), (-2.5, -5.8), (-2, -4.2), (-4.4, -2.6)], HR[2])
    hpoly(f, [(1, -3), (5.5, -2), (5.5, 4), (3, 6), (1.5, 2)], HR[0])
    hpoly(f, [(1.5, -3), (4, -2.6), (3, 1), (1.8, 0)], HR[1])
    face_post(f, HR[0], CO[0])
    weapon_post(f, 'cutlass')
    arm(f, 'f', CO, SK, cuff=[AC[0], AC[1], AC[1]])
    hand_post(f, SK)
    f.front_arm_last = True


def draw_osk(f):
    J, hi = f.J, f.hi
    base = f.along(J.start['spine'], 0, 4)
    mode = f.pose.get('tail', 'rest')
    if mode == 'lash':                       # r5: swept up and curling, not a level rod at the waist
        path = [base, (base[0] + 3, base[1] - 2), (base[0] + 5, base[1] - 5), (base[0] + 5, base[1] - 8)]
    elif mode == 'tuck':
        path = [base, (base[0] + 3, base[1] + 4), (base[0] + 3, base[1] + 9)]
    elif mode == 'flat':
        path = [base, (base[0] + 4, base[1] - 1), (base[0] + 8, base[1] - 3)]
    else:
        path = [base, (base[0] + 3, base[1] + 2), (base[0] + 5, base[1] + 5), (base[0] + 6, base[1] + 8)]   # r5 shorter
    hi.tube(path, 1.0, 1.6, [HR[0], HR[0], HR[1]])   # r3: shadow-side fur, tapering (the pale tail outshone the figure)
    hi.ellipse(path[-1], 1.0, 1.0, [HR[0], HR[1], HR[1]])
    arm(f, 'b', CO, HR, r0=2.6, fist=2.0, cuff=[HR[0], HR[0], HR[1]])
    leg(f, 'b', TR, TR, r0=3.1, digi=True, paw=HR)
    coat_skirt(f, CO, 7, 1.0, hem=CO[0])
    leg(f, 'f', TR, TR, r0=3.1, digi=True, paw=HR)
    torso(f, CO, 5.4, 4.4)
    c = f.along(J['spine'], -2.5, -2)
    hi.ellipse(c, 2.4, 3.0, SK)
    b = belt(f, 1.5, 5, 4.5, [TR[0], TR[0], TR[1]], 1.1)
    f.post.append(lambda fr, p=f.along(b, 0, -1): cleanup.put(fr, *p, AC[1]))
    f.post.append(lambda fr, p=f.along(b, 0, 0): cleanup.put(fr, *p, AC[0]))
    r = f.along(J['spine'], -0.5)
    hi.ellipse((r[0] + 0.5, r[1]), 4.2, 2.2, HR)
    osk_head(f)
    weapon_post(f, 'harpoon')
    arm(f, 'f', CO, HR, r0=2.6, fist=2.0, cuff=[HR[0], HR[1], HR[1]])


WOLF = wolfhead.landmarks()
OSK_VIEW = dict(yaw=-58.0, pitch=6.0, scale=0.70, sx=1.04)
EAR_K = 1.3          # ears read at 1x only a little larger than life (style, not anatomy)


def osk_head(f):
    """Osk's head from the wolf armature the portraits use (rig/armature,
    real grey-wolf proportions), turned three-quarters toward the enemy and
    rolled with the head bone. Near side = the wolf's left ('_f' landmarks,
    x > 0) because he faces left. Planes after osk_construct.paint_head."""
    hi = f.hi
    flat = f.pose.get('eyes') == 'shut'
    L = dict(WOLF)
    for k in ('ear_tip_n', 'ear_tip_f'):
        x, y, z = L[k]
        L[k] = (x, -6.4 + (y + 6.4) * EAR_K, z)
        if f.pose.get('eyes') == 'tired':     # weary: ears half back
            L[k] = (x * 1.1, -10.6, -5.0)
    if flat:                                  # ears pinned back when hurt / down
        for s_ in ('n', 'f'):
            x = 1 if s_ == 'f' else -1
            L['ear_tip_' + s_] = (x * 6.0, -7.4, -8.5)
            L['ear_b0_' + s_] = (x * 7.0, -2.6, -2.4)
    v = head3d.View(L, OSK_VIEW['yaw'], OSK_VIEW['pitch'], 0.0, OSK_VIEW['scale'],
                    at=f.J['head'], angle=math.degrees(f.roll), sx=OSK_VIEW['sx'])
    X = lambda pts: v.pts([(-q[0], q[1], q[2]) if isinstance(q, tuple) else q for q in pts])
    # far ear and far side, in shadow
    hi.poly(v.pts(['ear_f0_n', 'ear_tip_n', 'ear_b0_n']), HR[0])
    hi.poly(v.ell((0, -1.6, -1.0), (6.6, 5.6, 7.4)), HR[1])
    # cheek ruff on the near side, flaring behind the jaw in tufts
    hi.poly(X(['temple_f'] + [(-x, y, z) for x, y, z in (
        (-6.6, -2.0, -1.6), (-7.9, 0.4, -1.6), (-7.5, 1.2, -1.0), (-9.2, 3.0, -1.6),
        (-8.2, 3.8, -1.0), (-8.8, 5.6, -2.0), (-7.2, 5.8, -1.2), (-6.6, 7.4, -2.0),
        (-4.6, 7.2, -0.6), (-3.2, 8.0, 0.0))] + ['jaw_f', 'mouth_f', 'jowl_f', 'cheek_f']), HR[2])
    hi.poly(v.pts(['temple_n', 'cheek_n', 'ruff_n', 'ruff_lo_n', 'jaw_n', 'mouth_n', 'jowl_n']), HR[0])
    # crown: lit planes on the upper left
    hi.poly(X(['crown', (-4.6, -5.6, 1.0), 'temple_f', 'brow_f', 'stop_c', (1.8, -4.8, 3.6)]), HR[1])
    hi.poly(X(['crown', (-4.6, -5.6, 1.0), (-4.0, -4.0, 3.4), (-1.0, -4.6, 4.4)]), HR[2])
    # muzzle mass, under-jaw
    hi.poly(v.pts(['stop_f', 'stop_c', 'stop_n', 'bridge_n', 'nose_n', 'lip_n', 'chin', 'mouth_f', 'jowl_f']), HR[1])
    hi.poly(v.pts(['mouth_f', 'chin', 'lip_c', 'lip_n', (-3.0, 6.6, 8.0), 'throat', 'jaw_f']), HR[0])
    # near side of the muzzle: the pale silver plane, lit
    hi.poly(v.pts(['stop_f', 'bridge_f', 'nose_f', 'lip_f', 'mouth_f', 'jowl_f', 'eye_in_f']), HR[2])
    hi.poly(v.pts(['lip_f', 'mouth_f', 'jowl_f', (3.0, 2.6, 12.0)]), SK[1])
    hi.poly(v.pts(['jowl_f', 'mouth_f', 'jaw_f', 'cheek_f']), SK[1])
    # bridge: the muzzle's top plane catches the light
    hi.poly(v.pts(['stop_f', 'stop_c', 'stop_n', 'bridge_n', 'nose_top', 'bridge_f']), HR[2])
    hi.poly(v.pts(['nose_top', 'nose_n', 'nose_bot', 'nose_f', 'bridge_f']), O)
    # near ear: lit rim, dark cup, warm inside
    if not flat:
        hi.poly(X(['ear_f0_f', 'ear_tip_f', 'ear_b0_f', (-6.2, -3.0, -1.0)]), HR[2])
        cup = lambda y: -6.4 + (y + 6.4) * EAR_K
        hi.poly(X([(-3.0, -6.4, 0.8), (-6.7, cup(-10.8), -1.2), (-7.2, -3.8, -0.4)]), HR[0])
        hi.poly(X([(-3.8, -6.2, 0.8), (-6.5, cup(-9.4), -1.0), (-6.6, -4.6, -0.4)]), SK[0])
    else:
        hi.poly(v.pts(['ear_f0_f', 'ear_tip_f', 'ear_b0_f']), HR[1])
    f.wolf = v
    # 1x features at the projected landmarks
    P = v.P
    nose = v.pt((0.0, 1.0, 17.4))
    f.post.append(lambda fr, p=nose: cleanup.put(fr, *p, O))
    mouth = f.pose.get('mouth')
    if mouth == 'open':
        pts = [P['lip_c'], P['lip_f'], P['mouth_f']]
        def m(fr, pts=pts, fang=v.pt((2.0, 4.2, 13.0))):
            for a_, b_ in zip(pts, pts[1:]):
                n = int(max(abs(b_[0] - a_[0]), abs(b_[1] - a_[1])) * 2) + 1
                for k in range(n + 1):
                    t = k / max(1, n)
                    cleanup.put(fr, a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t + 0.4, O)
            cleanup.put(fr, *fang, LT)
        f.post.append(m)
    else:
        def m(fr, a_=P['lip_f'], b_=P['mouth_f']):
            for k in range(5):
                t = k / 4
                cleanup.put(fr, a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t, HR[0])
        f.post.append(m)
    e = P['eye_f']
    if f.pose.get('eyes') == 'open':
        def eye(fr, e=e, br=P['brow_f']):
            x, y = int(round(e[0] - 0.5)), int(round(e[1] - 0.5))
            for dx, dy, c in ((0, 0, LT), (1, 0, AC[1]), (0, 1, AC[0]), (1, 1, O), (0, -1, HR[0]), (1, -1, HR[0])):
                cleanup.put(fr, x + dx, y + dy, c)
        f.post.append(eye)
    else:
        f.post.append(lambda fr, e=e: (cleanup.put(fr, e[0] - 0.5, e[1], O), cleanup.put(fr, e[0] + 0.5, e[1] - 0.3, O)))


def draw_pell(f):
    J, hi = f.J, f.hi
    s = f.along(J.start['spine'], 1, 4.5)
    hi.ellipse(s, 2.6, 3.0, [TR[0], TR[0], AC[1]])
    arm(f, 'b', CO, SK, r0=2.3)
    leg(f, 'b', TR, [TR[0], TR[0], TR[1]], r0=2.3)
    leg(f, 'f', TR, [TR[0], TR[1], TR[1]], r0=2.3)
    coat_skirt(f, CO, 11, 2.8, hem=AC[1])
    torso(f, CO, 3.5, 3.6)       # r8: narrow young shoulders
    a = f.along(J['spine'], -1, 2.5)
    b = f.along(J.start['spine'], 2, -3)
    hi.line([a, b], AC[0], 1.0)
    pb = belt(f, 1.5, 3.5, 3.5, [AC[0], AC[1], AC[1]], 0.9)
    folds(f, pb, CO, pleats=((-1.8, 1, 8), (1.0, 2, 8), (3.0, 1, 6)), lit=(-3.0, 1, 7))
    c = f.along(J['spine'], -0.3)
    hi.ellipse((c[0] - 0.3, c[1]), 3.0, 1.5, CO)
    human_head(f, 'pell')
    hblob(f, 0.8, -2.8, 5.4, 3.8, HR, rot=6)
    for (bx_, by_, tx_, ty_) in ((-5, -2, -7.5, -3.5), (-2.5, -5, -4, -7.5), (1, -5.5, 2, -8),
                                 (4.5, -3, 7, -4), (4, 1, 6, 2)):
        hpoly(f, [(bx_ - 1.6, by_ + 0.5), (tx_, ty_), (bx_ + 1.6, by_ + 0.8)], HR[1] if ty_ < -6 else HR[0])
    hpoly(f, [(-6, -2.5), (-2, -6.0), (-1, -3), (-4.5, -1.2)], HR[2])
    hset(f, -3, -7, HR[2]); hset(f, 1, -7.5, HR[2])
    face_post(f, HR[0], CO[0])
    weapon_post(f, 'wand')
    arm(f, 'f', CO, SK, r0=2.3)
    hand_post(f, SK)


def draw_tamsin(f):
    J, hi = f.J, f.hi
    arm(f, 'b', CO, SK, cuff=[LT, LT, LT])
    leg(f, 'b', [TR[0], TR[0], TR[1]], [HR[0], HR[0], HR[1]])
    # r4 (navy mass): the coat's front edge shows its pale lining, and the hem is brass
    coat_skirt(f, CO, 6, 1.2, front=False, hem=AC[1], edge=TR[0])
    leg(f, 'f', [TR[0], TR[1], TR[1]], [HR[0], HR[1], HR[2]])
    torso(f, CO, 4.5, 3.4)       # r8: broad officer's shoulders
    # lapel facings: a lighter navy band down the coat front beside the white placket
    for k in range(0, 7):
        q = f.along(J['spine'], -1.5 - k, -1.4)
        f.post.append(lambda fr, q=q: cleanup.put(fr, *q, CO[2]))
    for k in range(0, 9):
        q = f.along(J['spine'], -1.5 - k, -2.6)
        f.post.append(lambda fr, q=q, c=(TR[1] if k < 7 else TR[0]): cleanup.put(fr, *q, c))
        if k in (2, 5):
            f.post.append(lambda fr, q=f.along(q, 0, 1): cleanup.put(fr, *q, AC[1]))
    bp = belt(f, 1.5, 3.8, 3.4, [TR[0], TR[1], TR[1]])
    folds(f, bp, CO)
    # r8 sash: a 2 px crimson band on the belt line, its knot and a short tail at the back hip
    f.sash = [f.along(bp, k, sd) for k in (0.4, -0.6) for sd in (-3.6, -2.6, -1.6, -0.6, 0.4, 1.4, 2.4, 3.2)]
    f.sash += [f.along(bp, -1.6 - k, 3.0 + 0.25 * k) for k in range(4)] + [f.along(bp, -1.6 - k, 2.0 + 0.25 * k) for k in range(3)]
    for s_, r in (('f', AC), ('b', [AC[0], AC[0], AC[1]])):
        sx, sy = J.start[s_ + '_upper']
        hi.ellipse((sx, sy - 0.5), 2.4, 1.3, [r[0], r[1], r[-1]])
    c = f.along(J['spine'], -0.4)
    hi.ellipse((c[0] - 0.4, c[1]), 2.6, 1.4, [TR[0], TR[1], TR[1]])
    human_head(f, 'tamsin')
    # r9 (reviews: her hair read as a helmet over the eyes): the mass sits higher and swept back, the brow
    # and eyes clear, two light clumps and a forelock break the block
    hblob(f, 1.4, -3.6, 5.0, 3.3, HR, rot=12)
    hblob(f, 5.2, -3.2, 2.4, 2.2, HR)
    hset(f, 4.8, -4.8, HR[2]); hset(f, 5.8, -4.4, HR[2])
    hpoly(f, [(-5.0, -2.8), (-2, -6.4), (1.5, -6.6), (-0.6, -3.6), (-3.4, -2.2)], HR[1])
    hpoly(f, [(-4.4, -3.4), (-2.0, -5.8), (0.5, -6.0), (-2.0, -4.8)], HR[2])
    hpoly(f, [(1.6, -6.2), (4.0, -5.6), (2.8, -4.6)], HR[2])
    hpoly(f, [(1, -2.5), (4.5, -1), (3.5, 3.5), (1.6, 1)], HR[0])
    face_post(f, HR[1], HR[1])       # r6b: slate brow/iris (near-black ones read as a visor band)
    weapon_post(f, 'pistol')
    arm(f, 'f', CO, SK, cuff=[LT, LT, LT])
    hand_post(f, SK)


SMEAR_COL = {'mira': lambda: (LT, CO[2], CO[1]), 'osk': lambda: (LT, HR[2], HR[1]),
             'pell': lambda: (LT, CO[2], CO[1]), 'tamsin': lambda: (LT, TR[0], TR[0])}


def motion_post(f):
    """Motion accents of the attack frames (battle party r3), stamped before the weapon so it sits on top:
      smear=W   a filled arc swept from the weapon angle W (pose units: screen angle 180+W) to the
                weapon's angle now, brightest at the blade and breaking into a checker at its tail
      streak=N  thrust: N speed lines trailing behind the weapon tip along the shaft
      smoke=1   a powder puff drifting up from the muzzle (pistol follow-through)"""
    if 'weapon' not in f.J:
        return
    hand = f.J['f_fore']
    a_cur = f.J.angle('weapon')
    u = (math.cos(math.radians(a_cur)), math.sin(math.radians(a_cur)))
    core, mid, tail = SMEAR_COL[f.name]()
    length = {'mira': 13.0, 'osk': 20.0, 'pell': 11.5, 'tamsin': 9.5}[f.name]
    sm = f.pose.get('smear')
    if sm is not None:
        a_from = 180 + sm
        span = (a_cur - a_from + 180) % 360 - 180           # signed sweep, the short way round
        # r6b: r5's wedge read as an axe head, r6's 1 px dashed arc as a mistake. A solid crescent swept by
        # the tip, joined to the blade: 5 px at the blade with a light outer edge, tapering to 1 px, unlined

        def arc(fr, hand=hand, a_cur=a_cur, span=span):
            for y in range(H):
                for x in range(W):
                    dx, dy = x + 0.5 - hand[0], y + 0.5 - hand[1]
                    r = math.hypot(dx, dy)
                    d = (a_cur - math.degrees(math.atan2(dy, dx)) + 180) % 360 - 180   # behind the blade
                    t = d / span if span else 9
                    if not -0.02 < t <= 0.92:
                        continue
                    # r11 (blind r3-r10: the thin tip crescent floated off the blade): a filled sweep, as wide
                    # as the outer 60% of the blade where it leaves the blade, tapering to the tip's path
                    thick = (length * 0.6) * max(0.0, 1 - t) ** 1.3 + 1.0
                    if not length + 0.8 - thick <= r <= length + 0.8:
                        continue
                    # r11: a bright leading body (blind r10: the blue/green sweep sank into sky and grass)
                    edge = r > length - 3.0
                    if t < 0.45:
                        c = core if edge else mid
                    elif t < 0.75:
                        c = core if r > length - 0.6 else mid
                    else:
                        c = mid if r > length - 0.6 else tail
                    if fr[y][x] == 0:
                        fr[y][x] = c
        f.post.insert(0, arc)       # r6: after the outline, an unlined light trail
    n = f.pose.get('streak')
    if n:
        perp = (-u[1], u[0])

        def wake(fr, hand=hand, u=u, perp=perp):
            # r7 (review: two speed lines beside the shaft read as a doubled harpoon head, a fork): one solid
            # unlined wake round the shaft, 5 px wide just behind the head, tapering to the shaft 13 px back
            for y in range(H):
                for x in range(W):
                    dx, dy = x + 0.5 - hand[0], y + 0.5 - hand[1]
                    d = dx * u[0] + dy * u[1]
                    p_ = abs(dx * perp[0] + dy * perp[1])
                    # r13 (blind r12: the V wake read as an arrowhead): three speed streaks trailing back along
                    # the shaft from the head, the outer two shorter, each fading from light to mid
                    for off, ln in ((-3.0, 10.0), (3.0, 10.0), (-5.5, 6.0)):
                        q = dx * perp[0] + dy * perp[1]
                        back = 13.0 - d                       # 0 at the head, growing toward the hand
                        if abs(q - off) < 0.6 and 0.0 <= back <= ln and fr[y][x] == 0:
                            fr[y][x] = core if back < ln * 0.5 else mid
        f.post.insert(0, wake)
    if f.pose.get('lines'):
        # r12 (pistol snap; a swing smear read as a pistol-whip): three tapered speed lines trailing the forearm
        def lines(fr, hand=hand):
            for j, (oy, ln) in enumerate(((-4, 6), (3, 5))):
                yy = int(hand[1] + oy)
                for i in range(ln):
                    xx = int(hand[0] - 1 + i)
                    if 0 <= yy < H and 0 <= xx < W and fr[yy][xx] == 0:
                        fr[yy][xx] = core if i < ln * 0.4 else mid
        f.post.insert(0, lines)
    if f.pose.get('smoke'):
        tip = (hand[0] + u[0] * PISTOL_LEN(), hand[1] + u[1] * PISTOL_LEN())     # r10: at the real muzzle

        def smoke(fr, tip=tip):
            # r9 (reviews: the top puff floated off as a stray square): one connected plume rising off the muzzle
            for cx, cy, rr, c in ((0, -0.3, 1.3, TR[0]), (1.3, -1.8, 1.6, TR[0]), (2.8, -3.0, 1.3, TR[0]), (1.3, -1.9, 0.7, LT)):
                for y in range(H):
                    for x in range(W):
                        if math.hypot(x + 0.5 - tip[0] - cx, y + 0.5 - tip[1] - cy) <= rr and fr[y][x] == 0:
                            fr[y][x] = c
        f.post.append(smoke)


def sweat_post(f):
    """r13 hurt (blind r12: the pain faces change 2-3 px): two outlined sweat drops flying off the back of the head."""
    if not f.pose.get('sweat'):
        return
    hx, hy = f.J['head']
    def go(fr, hx=hx, hy=hy):
        for ox, oy in ((7, -6), (10, -2)):
            x, y = int(hx + ox), int(hy + oy)
            for dx, dy, c in ((0, -1, O), (-1, 0, O), (1, 0, O), (0, 0, LT), (0, 1, LT), (-1, 1, O), (1, 1, O), (0, 2, O)):
                if 0 <= x + dx < W and 0 <= y + dy < H and fr[y + dy][x + dx] == 0:
                    fr[y + dy][x + dx] = c
    f.post.append(go)


def glow_post(f):
    """Cast: a light gathered in the open free hand (3x3, white core)."""
    if not f.pose.get('glow'):
        return
    x, y = f.J['f_fore']
    # r13 (blind r12: one pasted burst for all, Pell's on his hair): each hero's own light; Pell's at the wand tip
    col = {'mira': CO[2], 'osk': AC[1], 'pell': CO[2], 'tamsin': AC[1]}[f.name]
    if f.name == 'pell':
        a = math.radians(f.J.angle('weapon'))
        x, y = f.J['f_fore'][0] + math.cos(a) * 11.5 + 2.0, f.J['f_fore'][1] + math.sin(a) * 11.5 + 1.0
    def small(fr, x=x - 2.0, y=y - 1.0):
        # Ch8 art r34 (3/3: Mira's held cast light read as a stray white star at the screen's edge): a small warm
        # glow, a cream core in a brass cross, no white and no long rays
        for dx, dy, c in ((0, 0, SK[2]), (-1, 0, AC[1]), (1, 0, AC[1]), (0, -1, AC[1]), (0, 1, AC[1]),
                          (-2, 0, AC[1]), (2, 0, AC[1]), (0, -2, AC[1]), (0, 2, AC[1])):
            cleanup.put(fr, x + dx, y + dy, c)
    if f.name == 'mira':
        f.post.append(small)
        return

    def go(fr, x=x - 2.0, y=y - 1.0):
        # r12 (blind r11: a 3-4 px spark): a 3x3 white core, a ring, and long rays
        pts = [(dx, dy, LT) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        pts += [(dx, dy, col) for dx, dy in ((-2, -1), (-2, 1), (2, -1), (2, 1), (-1, -2), (1, -2), (-1, 2), (1, 2))]
        for r in (2, 3, 4, 5):
            c = LT if r < 4 else col
            pts += [(-r, 0, c), (r, 0, c), (0, -r, c), (0, r, c)]
        pts += [(-2, -2, col), (2, -2, col), (-2, 2, col), (2, 2, col), (-3, -3, LT), (3, -3, col), (-3, 3, col), (3, 3, LT)]
        for dx, dy, c in pts:
            cleanup.put(fr, x + dx, y + dy, c)
    f.post.append(go)


DRAW = {'mira': draw_mira, 'osk': draw_osk, 'pell': draw_pell, 'tamsin': draw_tamsin}
KEEP = (O, LT)


# ---------------------------------------------------------------------------
def rim_light(c, back2=False):
    """Tamsin (r3 review: hair, coat and outline merged into one dark mass): her dark hair and coat pixels
    just inside the outline on the lit upper-left side go up one ramp step, a 1 px rim of light.
    back2 (r14, blind r13: Tamsin and Mira sink on dark stages): the back (right) edge goes up two steps, a
    back-light rim that holds against the dark."""
    up = {HR[0]: HR[1], HR[1]: HR[2], CO[0]: CO[1], CO[1]: CO[2]}
    up2 = {HR[0]: HR[2], HR[1]: HR[2], CO[0]: CO[2], CO[1]: CO[2]}
    out = cleanup.copy(c)
    for y in range(1, H):
        for x in range(1, W - 1):
            v = c[y][x]
            if v not in up:
                continue
            for dx, dy in ((-1, 0), (0, -1), (1, 0)):     # r7: the back edge too (dark stages)
                if cleanup.get(c, x + dx, y + dy) == O and cleanup.get(c, x + 2 * dx, y + 2 * dy) == 0:
                    out[y][x] = (up2 if back2 and dx == 1 else up)[v]
                    break
    return out


def render_frame(name, i):
    """-> (Fig, raw reduced, cleaned before stamps, auto frame before hand edits)"""
    f = Fig(name, i)
    DRAW[name](f)
    glow_post(f)
    motion_post(f)
    sweat_post(f)
    pal = BP.pal16(name)
    raw = reduce.average(f.hi, pal, GROUPS, keep=KEEP, bg_rgb=pal[O])
    c = cleanup.orphans(raw, protect=KEEP)
    # the arm in front is drawn over the weapon grip: stamp the weapon, then
    # put the front fist's pixels back from the reduced frame
    fist = [(x, y) for y in range(H) for x in range(W)
            if math.dist((x + 0.5, y + 0.5), f.J['f_fore']) < (2.0 if f.big else 1.7) and raw[y][x]]
    for st in f.pre:
        st(c)
    for x, y in fist:
        c[y][x] = raw[y][x]
    c = cleanup.outline(c, O, [SK, HR, CO, TR, AC])
    c = cleanup.lit_edge(c, SK[0], SK[1])
    if name == 'tamsin':
        c = rim_light(c, back2=BP.R14_RIM)
    elif name == 'mira' and BP.R14_RIM:
        c = rim_light(c, back2=True)
    clean = cleanup.copy(c)
    for st in f.post:
        st(c)
    if name == 'tamsin':
        # r8 (coordinator: a small red accent): her near-white highlight folds into the breeches' white,
        # which frees palette 15 for a crimson sash knotted at the hip
        c = [[TR[1] if v == LT else v for v in r] for r in c]
        for x, y in f.sash:
            xi, yi = int(x), int(y)
            if 0 <= xi < W and 0 <= yi < H and c[yi][xi] not in (0, O, SK[0], SK[1], SK[2]):
                c[yi][xi] = LT
    return f, raw, clean, c


def rig_keys():
    return ['%s %d' % (n, i) for n in BP.HEROES for i in range(BP.NPOSES)]


def rig_auto(key):
    n, i = key.split()
    return render_frame(n, int(i))[3]


def frames():
    """[[48x48 rows per pose] per hero] with hand edits applied."""
    ed = edits.load(RIG_EDITS)
    out = []
    for n in BP.HEROES:
        out.append([hop(cleanup.apply_edits(render_frame(n, i)[3], ed.get('%s %d' % (n, i))), i)
                    for i in range(BP.NPOSES)])
    return out


HOP = 3     # r6b: victory beat 2 lifts the whole figure off its shadow (review: the beats moved only the weapon)


SAFE_R = 15  # r6c: no pixel right of centre+15, so the rightmost slot (x 238) plus the 2 px hurt shake stays on screen


def hop(fr, i):
    if i == 13:
        fr = [list(r) for r in fr[HOP:]] + [[0] * len(fr[0]) for _ in range(HOP)]
    xs = [x for r in fr for x, v in enumerate(r) if v]
    over = max(xs) - 24 - SAFE_R if xs else 0
    if over > 0:     # hurt/KO lean back past the screen edge (sprite review r3): slide the frame left
        fr = [list(r[over:]) + [0] * over for r in fr]
    return fr


def main():
    from rig import sheet
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'build', 'rig')
    os.makedirs(outdir, exist_ok=True)
    ed = edits.load(RIG_EDITS)
    allf = []
    for n in BP.HEROES:
        rows = []
        fr = []
        pal = BP.pal16(n)
        for i in range(BP.NPOSES):
            f, raw, clean, auto = render_frame(n, i)
            fin = cleanup.apply_edits(auto, ed.get('%s %d' % (n, i)))
            fr.append(fin)
            rows.append(sheet.process_row(f.hi, [raw, clean, auto, fin], pal, scale=4))
        sheet.stack(rows).save(os.path.join(outdir, 'process_%s.png' % n))
        allf.append(fr)
    # pose grid
    from PIL import Image
    ims = [sheet.grid(fr, BP.pal16(n), BP.NPOSES, scale=3) for n, fr in zip(BP.HEROES, allf)]
    g = Image.new('RGB', (ims[0].width, sum(i.height for i in ims)))
    y = 0
    for im in ims:
        g.paste(im, (0, y)); y += im.height
    g.save(os.path.join(outdir, 'poses.png'))
    print('rig sheets in', outdir)


if __name__ == '__main__':
    main()
