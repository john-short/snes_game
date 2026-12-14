#!/usr/bin/env python3
"""Human head armature for portraits (the cast besides Osk).

Same method as wolfhead.py: anatomical landmarks in centimetres, turned to the
view (wolfhead.turn) and projected; cast_construct.py paints flat planes
between them. Head space: x to the person's left as seen from the front (the
near side of a face turned to the viewer's right is x < 0), y down, z forward.
Origin: the middle of the skull at ear height.

Proportions (adult, after the classic canon checked against anthropometric
averages): head 23 cm from vertex to chin, 15 cm wide, 19 cm deep; eyes at
half the head's height, 3.2 cm either side of the midline; the brow ridge a
third of the way down the face, the nose base two thirds, the mouth a third of
the way from nose base to chin; ears from brow line to nose base, behind the
jaw's midline; the neck about two thirds of the head's width.
Per-person knobs (Face): jaw width, chin, nose length, face length, age; and for the skull
itself: crown height, cheekbone width, brow ridge, nose width, the jaw angle's drop.
"""

_PAIRS = {
    'eye':     (3.0, -1.2, 7.9),
    'eye_in':  (1.7, -1.1, 8.3),
    'eye_out': (4.7, -1.4, 6.9),
    'brow_in': (1.6, -3.0, 9.0),
    'brow':    (3.4, -3.4, 8.6),
    'brow_out': (5.4, -3.0, 6.8),
    'alar':    (1.5, 3.9, 8.8),       # wing of the nose
    'mouth':   (2.4, 6.6, 8.0),
    'cheek':   (6.0, 1.6, 4.8),       # cheekbone
    'cheek_lo': (5.0, 5.0, 5.6),      # the cheek's front edge, above the jaw
    'jaw':     (6.2, 7.2, 0.8),       # angle of the jaw
    'jaw_f':   (4.0, 9.2, 5.0),      # jaw line towards the chin
    'temple':  (6.8, -4.6, 3.2),
    'fore':    (4.8, -7.6, 6.2),      # forehead corner at the hairline
    'ear_top': (7.3, -1.8, -0.6),
    'ear_bot': (6.9, 4.2, -0.2),
    'ear_back': (7.9, 1.0, -2.6),
    'neck':    (4.6, 12.0, -1.6),
    'nape':    (4.0, 9.0, -6.0),
}
_SINGLE = {
    'crown':     (0.0, -11.5, -0.5),
    'hairline':  (0.0, -8.4, 7.4),
    'glabella':  (0.0, -2.4, 9.4),
    'bridge':    (0.0, -1.0, 9.3),
    'nose_tip':  (0.0, 3.4, 11.2),
    'nose_base': (0.0, 4.6, 9.7),
    'lip_up':    (0.0, 6.0, 9.5),
    'lip_lo':    (0.0, 7.5, 9.2),
    'chin':      (0.0, 9.2, 8.0),
    'chin_lo':   (0.0, 10.6, 6.0),
    'throat':    (0.0, 12.8, 3.0),
}

SKULL = ((0.0, -3.2, -0.6), (7.5, 8.6, 9.6))     # centre, radii


class Face:
    """Per-person shape knobs (multipliers around 1.0)."""
    def __init__(self, jaw=1.0, chin=1.0, nose=1.0, length=1.0, width=1.0, age=0, crown=1.0, cheek=1.0,
                 brow=0.0, nose_w=1.0, jaw_drop=0.0, square=0.0):
        self.jaw, self.chin, self.nose, self.length, self.width, self.age = jaw, chin, nose, length, width, age
        self.crown, self.cheek, self.brow, self.nose_w, self.jaw_drop = crown, cheek, brow, nose_w, jaw_drop
        self.square = square    # 0 tapered; 1 a broad square jaw and chin; negative: a narrow, pointed one


def skull(f=None):
    """SKULL for one face: a taller or lower crown, and the face's width."""
    f = f or Face()
    (cx, cy, cz), (rx, ry, rz) = SKULL
    return (cx, cy - (f.crown - 1.0) * 4.0, cz), (rx * f.width, ry + (f.crown - 1.0) * 4.0, rz)


def landmarks(f=None):
    f = f or Face()
    out = {}
    for k, (x, y, z) in _PAIRS.items():
        if k in ('jaw', 'jaw_f', 'cheek_lo'):
            x *= f.jaw
        if k in ('cheek', 'temple'):
            x *= f.cheek
        if k == 'alar':
            x *= f.nose_w
        if k == 'jaw':
            y += f.jaw_drop
        if k == 'jaw_f':                    # the chin's corners: wide and low on a square jaw
            x *= 1.0 + 0.45 * f.square
            y += 0.9 * f.square
            z -= 0.6 * f.square
        if k == 'cheek_lo':
            x *= 1.0 + 0.15 * f.square
        if k in ('brow_in', 'brow'):
            z += f.brow
        if y < -4:
            y = -4 + (y + 4) * f.crown
        x *= f.width * 1.04
        if y > 4:
            y = 4 + (y - 4) * f.length
        out[k + '_n'] = (-x, y, z)
        out[k + '_f'] = (x, y, z)
    for k, (x, y, z) in _SINGLE.items():
        if k in ('nose_tip',):
            z = 9.6 + (z - 9.6) * f.nose
            y = 1.0 + (y - 1.0) * f.nose
        if k in ('chin', 'chin_lo'):
            z = 7.0 + (z - 7.0) * f.chin
        if k == 'glabella':
            z += f.brow
        if y > 4:
            y = 4 + (y - 4) * f.length
        if y < -4:
            y = -4 + (y + 4) * f.crown
        out[k] = (x, y, z)
    return out
