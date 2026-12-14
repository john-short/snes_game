"""Skeletons and poses for rigged characters.

A Skeleton is a tree of bones with fixed lengths. Each bone has a rest
direction (a world angle in the rest pose). A Pose rotates bones away from
rest; a rotation carries everything further down the chain with it, so a
torso lean takes the head and arms along and no limb ever changes length.

Units are output pixels on the 1x frame (floats). Angles are degrees on the
screen: 0 points right (+x), 90 points down (+y), -90 points up.

    sk = Skeleton()
    sk.bone('spine', None, 11, -90, root_offset=(0, 0))
    sk.bone('neck', 'spine', 3, -90)
    sk.bone('f_upper', 'spine', 6, 100, at=(-2.5, 1))   # 'at' = offset on the parent's end
    ...
    J = sk.solve(Pose(root=(24, 31), rot={'spine': -10}, ik={'f_hand': ((14, 25), -1)}))
    J['f_hand'], J.angle('spine')

Pose fields:
    root  (x, y) of the root bones' start (usually the pelvis).
    rot   {bone: degrees} added to the bone's rest angle; children follow.
    abs   {bone: world degrees}: that bone points exactly there (children follow
          it from there on). Handy for weapons.
    ik    {end_bone: ((x, y), bend)}: aim a two-bone chain (end_bone and its
          parent) so its end lands on (x, y); bend +1 or -1 picks the elbow or
          knee side. Lengths never stretch: an unreachable target gets a
          straight limb pointed at it.
    misc  anything else (expressions, tail modes): ignored here, read by the
          drawing code via pose.get().
"""
import math


def _dir(a):
    r = math.radians(a)
    return math.cos(r), math.sin(r)


def _ang(dx, dy):
    return math.degrees(math.atan2(dy, dx))


class Bone:
    __slots__ = ('name', 'parent', 'length', 'rest', 'at', 'rigid')

    def __init__(self, name, parent, length, rest, at=(0.0, 0.0), rigid=False):
        self.name, self.parent, self.length, self.rest = name, parent, length, rest
        self.at = at          # offset from the parent's end, in the parent's frame (along, side)
        self.rigid = rigid    # rigid bones ignore rot/ik (shoulder and hip offsets)


class Pose:
    def __init__(self, root=(24.0, 32.0), rot=None, abs=None, ik=None, **misc):
        self.root = root
        self.rot = dict(rot or {})
        self.abs = dict(abs or {})
        self.ik = dict(ik or {})
        self.misc = misc

    def get(self, k, default=None):
        return self.misc.get(k, default)

    def copy(self, root=None, rot=None, abs=None, ik=None, **misc):
        """A new pose: these fields merged over this one's."""
        p = Pose(self.root if root is None else root,
                 {**self.rot, **(rot or {})}, {**self.abs, **(abs or {})},
                 {**self.ik, **(ik or {})}, **{**self.misc, **misc})
        return p


class Joints(dict):
    """bone name -> end point; .start[bone], .angle(bone) also available."""
    def __init__(self):
        super().__init__()
        self.start = {}
        self.angles = {}

    def angle(self, b):
        return self.angles[b]

    def mid(self, b, t=0.5):
        (x0, y0), (x1, y1) = self.start[b], self[b]
        return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t

    def local(self, b, along, side, at_end=False):
        """A point in bone b's frame: 'along' the bone from its start (or end),
        'side' to its left-hand normal (+90 degrees)."""
        a = self.angles[b]
        ux, uy = _dir(a)
        sx, sy = _dir(a + 90)
        x0, y0 = self[b] if at_end else self.start[b]
        return x0 + ux * along + sx * side, y0 + uy * along + sy * side


class Skeleton:
    def __init__(self):
        self.bones = {}
        self.order = []

    def bone(self, name, parent, length, rest, at=(0.0, 0.0), rigid=False):
        self.bones[name] = Bone(name, parent, length, rest, at, rigid)
        self.order.append(name)
        return self

    def children(self, name):
        return [b for b in self.order if self.bones[b].parent == name]

    def scaled(self, k, only=None):
        """A copy with bone lengths and offsets scaled (only: a set of names)."""
        s = Skeleton()
        for n in self.order:
            b = self.bones[n]
            f = k if (only is None or n in only) else 1.0
            s.bone(n, b.parent, b.length * f, b.rest, (b.at[0] * f, b.at[1] * f), b.rigid)
        return s

    # ---------------------------------------------------------------
    def solve(self, pose):
        J = Joints()
        world = {}                      # bone -> world angle
        for n in self.order:
            b = self.bones[n]
            if b.parent is None:
                pa, px, py = 0.0, pose.root[0], pose.root[1]
                delta = 0.0
            else:
                pa = world[b.parent]
                px, py = J[b.parent]
                delta = world[b.parent] - self._rest_world(b.parent)
            if b.at != (0.0, 0.0):
                base = pa if b.parent is not None else 0.0
                ux, uy = _dir(base)
                sx, sy = _dir(base + 90)
                px += ux * b.at[0] + sx * b.at[1]
                py += uy * b.at[0] + sy * b.at[1]
            a = b.rest + delta
            if not b.rigid:
                a += pose.rot.get(n, 0.0)
                if n in pose.abs:
                    a = pose.abs[n]
            world[n] = a
            J.start[n] = (px, py)
            ux, uy = _dir(a)
            J[n] = (px + ux * b.length, py + uy * b.length)
        J.angles = world
        if pose.ik:
            self._apply_ik(pose, J, world)
        return J

    def _rest_world(self, n):
        return self.bones[n].rest

    def _apply_ik(self, pose, J, world):
        for end, (target, bend) in pose.ik.items():
            b2 = self.bones[end]
            b1 = self.bones[b2.parent]
            l1, l2 = b1.length, b2.length
            sx, sy = J.start[b1.name]
            tx, ty = target
            d = math.hypot(tx - sx, ty - sy)
            base = _ang(tx - sx, ty - sy)
            d = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-3, d))
            c1 = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
            a1 = math.degrees(math.acos(max(-1.0, min(1.0, c1))))
            new1 = base + bend * a1
            self._set_world(b1.name, new1, J, world)
            jx, jy = J[b1.name]
            new2 = _ang(tx - jx, ty - jy)
            self._set_world(end, new2, J, world)
        for n, a in pose.abs.items():          # absolute bones keep their angle after IK moved a parent
            if n in world and abs(world[n] - a) > 1e-6:
                self._set_world(n, a, J, world)

    def _set_world(self, n, a, J, world):
        """Point bone n at world angle a and carry its subtree along."""
        da = a - world[n]
        pivot = J.start[n]
        stack = [n]
        while stack:
            m = stack.pop()
            world[m] += da
            for pt_map in (J.start, J):
                if m == n and pt_map is J.start:
                    continue
                x, y = pt_map[m]
                pt_map[m] = _rot((x, y), pivot, da)
            stack += self.children(m)


def _rot(p, c, deg):
    r = math.radians(deg)
    co, si = math.cos(r), math.sin(r)
    x, y = p[0] - c[0], p[1] - c[1]
    return c[0] + x * co - y * si, c[1] + x * si + y * co
