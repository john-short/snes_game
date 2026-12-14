"""A biped skeleton in three-quarter side view, facing left (toward the
enemy in battle, the usual SNES party view). Mirror at render time for a
right-facing figure.

Bones (f_ = the near/front side, b_ = the far/back side):
    pelvis (root, length 0)  spine  neck  head
    f_sh b_sh (rigid shoulder offsets on the spine's end)
    f_upper f_fore f_hand    b_upper b_fore b_hand
    f_hip b_hip (rigid hip offsets on the pelvis)
    f_thigh f_shin f_foot    b_thigh b_shin b_foot
    weapon (on f_hand)       tail (on the pelvis, optional)

Proportions are a dict (all lengths in output pixels); `build(prop)` makes
the skeleton, `stand(prop, root)` the rest pose with both feet planted on
`ground` via IK. Poses for actions are Pose.copy() overrides of it, so all
of a character's frames share one set of bone lengths.
"""
from .skeleton import Skeleton, Pose

HUMAN = dict(spine=10.5, neck=2.0, head=4.0, sh_up=1.2, sh_f=2.2, sh_b=2.6,
             upper=5.6, fore=5.0, hand=1.4, hip=1.8, thigh=7.6, shin=7.2, ankle=1.6, foot=3.0,
             weapon=0.0, tail=0.0, ground=46.0, ankle_a=90.0)


def build(prop=None):
    p = dict(HUMAN, **(prop or {}))
    sk = Skeleton()
    sk.bone('pelvis', None, 0.0, -90)
    sk.bone('spine', 'pelvis', p['spine'], -90)
    sk.bone('neck', 'spine', p['neck'], -90)
    sk.bone('head', 'neck', p['head'], -90)
    # shoulder offsets: (along the spine from its end, to its side); side + is
    # the bone's +90 normal = to the right for an upright spine (the back side)
    sk.bone('f_sh', 'spine', 0.0, -90, at=(-p['sh_up'], -p['sh_f']), rigid=True)
    sk.bone('b_sh', 'spine', 0.0, -90, at=(-p['sh_up'], p['sh_b']), rigid=True)
    for s in ('f', 'b'):
        sk.bone(s + '_upper', s + '_sh', p['upper'], 95)
        sk.bone(s + '_fore', s + '_upper', p['fore'], 100)
        sk.bone(s + '_hand', s + '_fore', p['hand'], 100)
    sk.bone('f_hip', 'pelvis', 0.0, -90, at=(0.0, -p['hip']), rigid=True)
    sk.bone('b_hip', 'pelvis', 0.0, -90, at=(0.0, p['hip']), rigid=True)
    for s in ('f', 'b'):
        sk.bone(s + '_thigh', s + '_hip', p['thigh'], 92)
        sk.bone(s + '_shin', s + '_thigh', p['shin'], 88)
        sk.bone(s + '_ankle', s + '_shin', p['ankle'], 90)
        sk.bone(s + '_foot', s + '_ankle', p['foot'], 180)
    if p['weapon']:
        sk.bone('weapon', 'f_hand', p['weapon'], 180)
    if p['tail']:
        sk.bone('tail', 'pelvis', p['tail'], 30, at=(0.0, 1.5))
    sk.prop = p
    return sk


def stand(sk, root=(24.0, 30.0), f_foot=None, b_foot=None, **kw):
    """Rest pose with the ankles planted (IK) a foot's height above ground;
    feet stay level (abs 180)."""
    p = sk.prop
    ff = f_foot if f_foot is not None else root[0] - 2.5
    bf = b_foot if b_foot is not None else root[0] + 3.5
    a = p['ankle_a']
    pose = Pose(root, ik={'f_shin': (ankle_target(sk, ff), 1), 'b_shin': (ankle_target(sk, bf), 1)},
                abs={'f_ankle': a, 'b_ankle': a, 'f_foot': 180, 'b_foot': 180})
    return pose.copy(**kw) if kw else pose


def plant(sk, pose, f_foot=None, b_foot=None, f_bend=1, b_bend=1):
    """Re-plant the feet at x positions on the ground (None keeps the IK)."""
    ik = {}
    if f_foot is not None:
        ik['f_shin'] = (ankle_target(sk, f_foot), f_bend)
    if b_foot is not None:
        ik['b_shin'] = (ankle_target(sk, b_foot), b_bend)
    return pose.copy(ik=ik)


def ankle_target(sk, x):
    """Where the shin must end so the ankle bone (at its abs angle ankle_a)
    puts the heel at (x, ground). For a digitigrade leg (ankle_a < 90 tilts
    the long foot bone forward-down) this is the raised hock."""
    import math
    p = sk.prop
    a = math.radians(p['ankle_a'])
    return (x - p['ankle'] * math.cos(a), p['ground'] - p['ankle'] * math.sin(a))
