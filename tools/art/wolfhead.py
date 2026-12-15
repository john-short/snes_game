#!/usr/bin/env python3
"""Wolf head armature for portraits (Osk Varr, Elder Maro).

Method (replaces the lit-volume facekit for wolf faces): a set of anatomical
landmarks measured from a real grey wolf's head, in centimetres, is turned to
the wanted view (yaw, pitch) and projected; flat, hand-toned planes are then
painted between the projected landmarks at 8x supersampling and reduced to the
48x48 grid. The reduction is only a starting point: the shipped portrait is the
hand-cleaned pixel map in osk_portrait.py.

Head space: x to the wolf's right as seen from the front (the near side in a
view turned to the viewer's right is x < 0), y down, z forward (out of the
face). Origin: the centre of the braincase.

Real proportions used (adult grey wolf, Canis lupus):
- head length, occiput to nose tip, about 25 cm; the muzzle (stop to nose)
  about 11 cm, a little under half of it;
- braincase about 14 cm wide across the cheekbones; muzzle 6 cm wide at the
  canines, the nose pad 3.5 cm;
- ears short and wide-set for a canid, about 9 cm, on the top corners of the
  skull, tipped a little outward;
- eyes set obliquely at the stop, 6.5 cm apart, the outer corner higher;
- the neck, with its mane, about as wide as the cheeks in front view.
"""
import math

# ---- landmarks (near/far pairs are mirrored: '_n' gets x < 0) -------------
_PAIRS = {
    'eye':      (3.2, -1.2, 5.6),     # eye centre
    'eye_in':   (2.0, -0.6, 6.4),     # inner corner, at the stop
    'eye_out':  (4.6, -2.1, 4.4),     # outer corner, higher
    'brow':     (3.4, -2.9, 5.4),
    'stop':     (2.3, -1.6, 7.0),     # the bridge's edge at the stop
    'bridge':   (1.7, 0.4, 15.2),     # the bridge's edge at the nose
    'nose':     (1.4, 1.5, 16.4),     # nose pad corner
    'lip':      (2.2, 3.6, 15.4),     # upper lip, front
    'mouth':    (3.6, 4.4, 7.6),      # corner of the mouth
    'jowl':     (4.4, 2.0, 7.0),      # top of the muzzle side at the cheek
    'cheek':    (6.6, 1.0, 2.0),      # cheekbone, widest
    'ruff':     (8.6, 4.4, -1.0),     # cheek ruff flare
    'ruff_lo':  (7.0, 8.4, -1.5),     # bottom of the ruff, under the jaw
    'jaw':      (4.4, 6.0, 1.0),      # angle of the jaw
    'temple':   (5.6, -4.4, 1.5),
    'ear_f0':   (2.0, -6.4, 0.6),     # ear base, inner edge
    'ear_b0':   (7.6, -3.0, -0.4),    # ear base, outer edge
    'ear_tip':  (7.0, -12.0, -1.4),
    'ear_mid':  (4.6, -6.0, 0.6),     # inside the ear cup
}
_SINGLE = {
    'crown':    (0.0, -6.7, 0.5),
    'occiput':  (0.0, -3.2, -8.0),
    'stop_c':   (0.0, -1.9, 7.2),
    'nose_top': (0.0, 0.6, 16.6),
    'nose_tip': (0.0, 1.5, 17.2),
    'nose_bot': (0.0, 2.3, 16.6),
    'lip_c':    (0.0, 3.8, 16.2),
    'chin':     (0.0, 5.4, 14.2),
    'throat':   (0.0, 7.4, 3.0),
    'neck_f':   (0.0, 12.0, 1.0),
}


def shape(p, k=None):
    """Per-character head knobs on a head-space point (None: Osk as measured).
    muzzle: muzzle length past the stop; mw / mdepth: muzzle width and depth;
    skull_w: braincase width; ear: ear height; ear_spread: ears' spread."""
    if not k:
        return p
    x, y, z = p
    if z > 6.5:
        t = min(1.0, (z - 6.5) / 8.0)
        z = 6.5 + (z - 6.5) * k.get('muzzle', 1.0)
        x *= 1 + (k.get('mw', 1.0) - 1) * t
        y = 1.0 + (y - 1.0) * (1 + (k.get('mdepth', 1.0) - 1) * t)
    else:
        x *= k.get('skull_w', 1.0)
    if y < -6.0:
        y = -6.0 + (y + 6.0) * k.get('ear', 1.0)
        x *= k.get('ear_spread', 1.0)
    return (x, y, z)


def landmarks():
    out = {}
    for k, (x, y, z) in _PAIRS.items():
        out[k + '_n'] = (-x, y, z)
        out[k + '_f'] = (x, y, z)
    out.update(_SINGLE)
    return out


def turn(p, yaw, pitch, roll=0.0):
    """Yaw > 0 turns the face to the viewer's right; pitch > 0 tips the nose
    down. Returns (screen x, screen y, depth toward the viewer)."""
    x, y, z = p
    a, b, r = math.radians(yaw), math.radians(pitch), math.radians(roll)
    # pitch about x
    y, z = y * math.cos(b) + z * math.sin(b), -y * math.sin(b) + z * math.cos(b)
    # yaw about y: +z goes to +screen x
    x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    # roll in the picture plane (head tilt)
    x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
    return x, y, z


def ellipsoid_hull(c, r, yaw, pitch, roll=0.0, n=48):
    """Screen outline (convex hull) of an ellipsoid centre c, radii r."""
    pts = []
    for i in range(n):
        th = math.pi * i / (n - 1)
        for j in range(n):
            ph = 2 * math.pi * j / n
            p = (c[0] + r[0] * math.sin(th) * math.cos(ph),
                 c[1] + r[1] * math.cos(th),
                 c[2] + r[2] * math.sin(th) * math.sin(ph))
            x, y, _ = turn(p, yaw, pitch, roll)
            pts.append((x, y))
    return hull(pts)


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]
