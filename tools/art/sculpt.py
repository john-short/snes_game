"""Shaded pixel-art 'sculpting' for battle enemies.

A creature is built from volumetric primitives (ellipsoids, tapered capsules,
bulged polygons). Each pixel takes the front-most primitive, is lit from the top
left using that primitive's surface normal and is quantised to a 4-shade ramp of
the primitive's material. Silhouettes get a dark outline and overlapping parts
get contour lines, which gives a hand-shaded look from a compact description.

Palette layout of a rendered sculpt (16 colours, index 0 transparent):
  1 outline, then 4 shades per material (dark -> light), then extra colours.
"""

import colorsys
import math

from pixel import Canvas, hexcol, BAYER4

LIGHT = (-0.55, -0.70, 0.45)


def _norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / l for c in v)


def shade_ramp(base, n=4, spread=0.5):
    """Hue-shifted ramp around a base colour: shadows cooler, highlights warmer."""
    r, g, b = [c / 255 for c in (hexcol(base) if isinstance(base, str) else base)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    out = []
    for i in range(n):
        t = i / (n - 1) - 0.5           # -0.5 .. 0.5
        hh = h + (-0.04 if t < 0 else 0.03) * abs(t) * 2 * spread * 2
        # shift hue toward blue in shadow, toward yellow in light
        if t < 0:
            target = 0.66
        else:
            target = 0.14
        dh = ((target - h + 0.5) % 1.0) - 0.5
        hh = (h + dh * abs(t) * 0.35 * spread * 2) % 1.0
        ll = min(0.95, max(0.06, l + t * 0.55 * spread * 2))
        ss = min(1.0, max(0.0, s * (1.0 + (0.15 if t < 0 else -0.1) * abs(t) * 2)))
        rr, gg, bb = colorsys.hls_to_rgb(hh, ll, ss)
        out.append((int(rr * 255), int(gg * 255), int(bb * 255)))
    return out


class Part:
    def __init__(self, mat, z, kind, data):
        self.mat = mat
        self.z = z
        self.kind = kind
        self.data = data

    def sample(self, x, y):
        """Return (depth, normal) or None for pixel centre (x+0.5, y+0.5)."""
        px, py = x + 0.5, y + 0.5
        d = self.data
        if self.kind == 'ball':
            cx, cy, rx, ry, rot, flat = d
            dx, dy = px - cx, py - cy
            if rot:
                c, s = math.cos(rot), math.sin(rot)
                dx, dy = dx * c + dy * s, -dx * s + dy * c
            u, v = dx / rx, dy / ry
            q = u * u + v * v
            if q > 1.0:
                return None
            nz = math.sqrt(1.0 - q)
            nx, ny = u, v
            if rot:
                c, s = math.cos(rot), math.sin(rot)
                nx, ny = nx * c - ny * s, nx * s + ny * c
            n = _norm((nx, ny, nz / flat))
            return self.z + nz * min(rx, ry), n
        if self.kind == 'cap':
            x0, y0, x1, y1, r0, r1 = d
            vx, vy = x1 - x0, y1 - y0
            ll = vx * vx + vy * vy
            t = 0.0 if ll == 0 else max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / ll))
            cx, cy = x0 + vx * t, y0 + vy * t
            r = r0 + (r1 - r0) * t
            dx, dy = px - cx, py - cy
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > r or r <= 0:
                return None
            q = dist / r
            nz = math.sqrt(max(0.0, 1.0 - q * q))
            n = _norm((dx / r, dy / r, nz))
            return self.z + nz * r, n
        if self.kind == 'poly':
            pts, bulge, tilt = d
            if not _inside(pts, px, py):
                return None
            e, ex, ey = _edge_dist(pts, px, py)
            k = max(0.0, 1.0 - e / bulge) if bulge > 0 else 0.0
            n = _norm((tilt[0] + ex * k * 1.2, tilt[1] + ey * k * 1.2, 1.0))
            return self.z + min(e, bulge) * 0.5, n
        raise ValueError(self.kind)


def _inside(pts, x, y):
    c = False
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        if (y0 > y) != (y1 > y):
            xi = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if x < xi:
                c = not c
    return c


def _edge_dist(pts, x, y):
    best = (1e9, 0.0, 0.0)
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        vx, vy = x1 - x0, y1 - y0
        ll = vx * vx + vy * vy
        t = 0.0 if ll == 0 else max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / ll))
        cx, cy = x0 + vx * t, y0 + vy * t
        dx, dy = x - cx, y - cy
        dist = math.sqrt(dx * dx + dy * dy)
        if dist < best[0]:
            # outward direction = from point toward the edge
            l = dist or 1.0
            best = (dist, -dx / l, -dy / l)
    return best


class Sculpt:
    def __init__(self, w, h, materials, extras=(), outline='#1a1020', light=LIGHT,
                 ambient=0.22, dither=0.35, shades=None):
        """materials: list of base colours (or explicit 4-colour lists)."""
        self.w, self.h = w, h
        self.parts = []
        self.decos = []
        self.light = _norm(light)
        self.ambient = ambient
        self.dither = dither
        self.palette = [(0, 0, 0), hexcol(outline)]
        self.mat_base = []
        self.mat_n = []
        if shades is None:
            # fit the palette: drop to 3 shades per material when needed
            need = 2 + len(extras) + 4 * len(materials)
            shades = 4 if need <= 16 else 3
        for m in materials:
            ramp = m if isinstance(m, list) else shade_ramp(m, shades)
            self.mat_base.append(len(self.palette))
            self.mat_n.append(len(ramp))
            self.palette += [hexcol(c) if isinstance(c, str) else c for c in ramp]
        self.extra = {}
        for name, col in extras:
            self.extra[name] = len(self.palette)
            self.palette.append(hexcol(col))
        if len(self.palette) > 16:
            raise ValueError(f'sculpt palette too large: {len(self.palette)}')

    # -- primitives ---------------------------------------------------------
    def ball(self, cx, cy, rx, ry=None, mat=0, z=0.0, rot=0.0, flat=1.0):
        self.parts.append(Part(mat, z, 'ball', (cx, cy, rx, ry or rx, math.radians(rot), flat)))
        return self

    def cap(self, x0, y0, x1, y1, r0, r1=None, mat=0, z=0.0):
        self.parts.append(Part(mat, z, 'cap', (x0, y0, x1, y1, r0, r0 if r1 is None else r1)))
        return self

    def limb(self, pts, r0, r1, mat=0, z=0.0):
        """Chain of tapered capsules through pts."""
        n = len(pts) - 1
        for i in range(n):
            ra = r0 + (r1 - r0) * i / n
            rb = r0 + (r1 - r0) * (i + 1) / n
            self.cap(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], ra, rb, mat, z)
        return self

    def poly(self, pts, mat=0, z=0.0, bulge=3.0, tilt=(0.0, 0.0)):
        self.parts.append(Part(mat, z, 'poly', (pts, bulge, tilt)))
        return self

    def mirror(self, axis_x, fn):
        """Call fn(sign, mx) twice: for the left side and mirrored right side."""
        fn(1, lambda x: x)
        fn(-1, lambda x: 2 * axis_x - x)
        return self

    # -- decorations drawn after shading ------------------------------------
    def col(self, c):
        if isinstance(c, int):
            return c
        if c == 'outline':
            return 1
        if isinstance(c, tuple):
            return self.mat_base[c[0]] + min(c[1], self.mat_n[c[0]] - 1)
        if c not in self.extra and c == 'white':
            return self.mat_base[-1] + self.mat_n[-1] - 1
        return self.extra[c]

    def dot(self, x, y, c):
        self.decos.append(('dot', x, y, c))
        return self

    def line(self, x0, y0, x1, y1, c):
        self.decos.append(('line', x0, y0, x1, y1, c))
        return self

    def disc(self, cx, cy, r, c):
        self.decos.append(('disc', cx, cy, r, c))
        return self

    def eye(self, x, y, size=1, white='white', pupil='outline', glint=None):
        """Simple eye: size 1 = 2x2, 2 = 3x3 with pupil, 3 = 4x4."""
        if size <= 1:
            self.decos.append(('rect', x, y, 2, 2, pupil))
            if glint:
                self.decos.append(('dot', x, y, glint))
        elif size == 2:
            self.decos.append(('rect', x, y, 3, 3, white))
            self.decos.append(('rect', x + 1, y + 1, 2, 2, pupil))
            if glint:
                self.decos.append(('dot', x + 1, y + 1, glint))
        else:
            self.decos.append(('disc', x + 2, y + 2, 2.2, white))
            self.decos.append(('rect', x + 1, y + 1, 2, 3, pupil))
            if glint:
                self.decos.append(('dot', x + 1, y + 1, glint))
        return self

    def glow_eye(self, x, y, c, core='white'):
        self.decos.append(('rect', x, y, 2, 2, c))
        self.decos.append(('dot', x, y, core))
        return self

    # -- render ------------------------------------------------------------
    def render(self):
        w, h = self.w, self.h
        idx = [[None] * w for _ in range(h)]   # (part index, depth)
        out = Canvas(w, h)
        L = self.light
        for y in range(h):
            for x in range(w):
                best = None
                for pi, p in enumerate(self.parts):
                    s = p.sample(x, y)
                    if s is None:
                        continue
                    depth, n = s
                    if best is None or depth >= best[1]:
                        best = (pi, depth, n)
                if best is None:
                    continue
                pi, depth, n = best
                idx[y][x] = (pi, depth)
                p = self.parts[pi]
                lam = max(0.0, n[0] * L[0] + n[1] * L[1] + n[2] * L[2])
                v = self.ambient + (1 - self.ambient) * lam
                # specular-ish boost near the light direction
                if lam > 0.93:
                    v = min(1.0, v + 0.15)
                t = (BAYER4[y % 4][x % 4] + 0.5) / 16 - 0.5
                v += t * self.dither * 0.25
                n_sh = self.mat_n[p.mat]
                shade = int(max(0, min(n_sh - 1, math.floor(v * n_sh))))
                out.px[y][x] = self.mat_base[p.mat] + shade
        # contours between overlapping parts: the farther pixel gets the darkest shade
        res = out.copy()
        for y in range(h):
            for x in range(w):
                a = idx[y][x]
                if a is None:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and 0 <= yy < h and idx[yy][xx] is not None:
                        b = idx[yy][xx]
                        if b[0] != a[0] and b[1] > a[1] + 1.5:
                            res.px[y][x] = self.mat_base[self.parts[a[0]].mat]
                            break
        # silhouette outline
        res.outline(1)
        # decorations
        for d in self.decos:
            k = d[0]
            if k == 'dot':
                res.set(int(d[1]), int(d[2]), self.col(d[3]))
            elif k == 'rect':
                res.rect(int(d[1]), int(d[2]), d[3], d[4], self.col(d[5]))
            elif k == 'line':
                res.line(int(d[1]), int(d[2]), int(d[3]), int(d[4]), self.col(d[5]))
            elif k == 'disc':
                cx, cy, r, c = d[1:]
                for yy in range(int(cy - r - 1), int(cy + r + 2)):
                    for xx in range(int(cx - r - 1), int(cx + r + 2)):
                        if (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= r * r:
                            res.set(xx, yy, self.col(c))
        return res

    def image(self, scale=1, bg=(36, 44, 60)):
        c = self.render()
        pal = self.palette + [(0, 0, 0)] * (16 - len(self.palette))
        return c.to_image(pal, scale, bg)
