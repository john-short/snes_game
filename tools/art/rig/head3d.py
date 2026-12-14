"""Turned 3D heads for rigged art: project a landmark armature
(armature/wolfhead.py, armature/humanhead.py) to the frame.

    from rig.armature import wolfhead
    v = View(wolfhead.landmarks(), yaw=-35, pitch=8, roll=0, scale=0.42, at=J['head'], angle=J.angle('head') + 90)
    hi.plane(v.pts(['stop_n', 'nose_n', 'lip_n']), ramp, normal=v.normal(['stop_n', 'nose_n', 'lip_n']))

Landmarks are in centimetres, head space (x right, y down, z out of the face);
`scale` is output pixels per centimetre. `at` is where the armature origin
lands; `angle` rolls the projection with the head bone (screen degrees, 0 =
upright), so a rigged head can be turned in 3D and tilted by the skeleton.
"""
import math

from .armature import wolfhead as _wh

turn = _wh.turn


class View:
    def __init__(self, landmarks, yaw, pitch, roll=0.0, scale=1.0, at=(0, 0), angle=0.0, sx=1.0):
        self.yaw, self.pitch, self.roll, self.s, self.sx = yaw, pitch, roll, scale, sx
        self.at = at
        self.ca, self.sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        self.L = landmarks
        self.P, self.Z = {}, {}
        for k, p in landmarks.items():
            x, y, z = turn(p, yaw, pitch, roll)
            self.P[k] = self._scr(x, y)
            self.Z[k] = z

    def _scr(self, x, y):
        x, y = x * self.s * self.sx, y * self.s
        return (self.at[0] + x * self.ca - y * self.sa, self.at[1] + x * self.sa + y * self.ca)

    def pt(self, p3):
        x, y, z = turn(p3, self.yaw, self.pitch, self.roll)
        return self._scr(x, y)

    def pts(self, names):
        return [self.P[n] if isinstance(n, str) else self.pt(n) for n in names]

    def ell(self, c, r, n=48):
        return [self._scr(x, y) for x, y in _wh.ellipsoid_hull(c, r, self.yaw, self.pitch, self.roll, n)]

    def normal(self, names):
        """Facing of the plane through three landmarks, in screen space with
        z toward the viewer (for render.Hi.plane)."""
        a, b, c = [turn(self.L[n] if isinstance(n, str) else n, self.yaw, self.pitch, self.roll) for n in names[:3]]
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        if n[2] < 0:
            n = [-q for q in n]
        x, y = n[0] * self.ca - n[1] * self.sa, n[0] * self.sa + n[1] * self.ca
        return (x, y, n[2])
