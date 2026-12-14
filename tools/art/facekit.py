"""Portrait kit: paints 48x48 bust portraits (dialogue box and menus).

A portrait is modelled as a few lit volumes (ellipsoids and "pillow" polygons
whose edges round off), rendered at 4x4 supersampling with a z-buffer, shaded
from the game's upper-left light, and quantised to each material's colour ramp
with sparse ordered dither. Edges get the dark outline the painted enemies use
(selective: the lit top-left rim takes the ramp's darkest colour instead).
Then each portrait's function places its eyes, mouth and small marks by hand,
because features at this size have to be placed pixel by pixel.

Pure Python (PIL only for previews). Colour indices are 1-15 of the portrait's
own palette; 0 is never left in a finished portrait (the background is opaque).
"""

import math

W = H = 48
SS = 4                       # supersampling per axis
LIGHT = (-0.62, -0.68, 0.40)  # towards the light: up-left and toward the viewer
_l = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _l for v in LIGHT)

BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def bayer(x, y):
    return (BAYER4[y & 3][x & 3] + 0.5) / 16.0


def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def noise(x, y, seed=0):
    """Smooth value noise in 0..1."""
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    a = _hash(ix, iy, seed)
    b = _hash(ix + 1, iy, seed)
    c = _hash(ix, iy + 1, seed)
    d = _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def strands(angle, along=0.35, across=2.2, seed=0, amp=0.22):
    """Texture: streaks that run at `angle` (radians, 0 = right, pi/2 = down).
    Fur and hair: short along the strand, fine across it."""
    ca, sa = math.cos(angle), math.sin(angle)

    def f(x, y):
        u = x * ca + y * sa
        v = -x * sa + y * ca
        n = noise(u * along, v * across, seed) * 0.7 + noise(u * along * 2.3, v * across * 2.1, seed + 9) * 0.3
        return (n - 0.5) * 2 * amp
    return f


def flow(field, along=0.45, across=2.4, seed=0, amp=0.22):
    """Texture: streaks following an angle field(x, y) (fur that turns)."""
    def f(x, y):
        a = field(x, y)
        ca, sa = math.cos(a), math.sin(a)
        u = x * ca + y * sa
        v = -x * sa + y * ca
        n = noise(u * along, v * across, seed) * 0.7 + noise(u * along * 2.3, v * across * 2.1, seed + 9) * 0.3
        return (n - 0.5) * 2 * amp
    return f


def weave(amp=0.08, seed=0):
    def f(x, y):
        return (noise(x * 0.9, y * 0.9, seed) - 0.5) * 2 * amp
    return f


class Material:
    """ramp: palette indices dark -> light. amb/diff shape the light response;
    spec adds a hard highlight (the last ramp colour) where N.L is high;
    tex(x, y) adds to the luminance (pixel coordinates)."""

    def __init__(self, ramp, amb=0.18, diff=0.95, spec=0.0, spec_at=0.93, tex=None, bias=0.0,
                 dither=0.16, out=None, sel=None):
        self.ramp = list(ramp)
        self.amb, self.diff, self.spec, self.spec_at = amb, diff, spec, spec_at
        self.tex, self.bias, self.dither = tex, bias, dither
        self.out = out          # outline colour override for this material
        self.sel = sel          # lit-rim outline colour (default: ramp[0])


def _norm(x, y, z):
    l = math.sqrt(x * x + y * y + z * z) or 1.0
    return x / l, y / l, z / l


def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    qx, qy = ax + dx * t - px, ay + dy * t - py
    return math.sqrt(qx * qx + qy * qy)


def _inside(px, py, pts):
    c = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def smooth_poly(pts, n=3):
    """Chaikin corner cutting: round a hand-placed polygon into an organic outline."""
    for _ in range(n):
        out = []
        m = len(pts)
        for i in range(m):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % m]
            out.append((x0 * 0.75 + x1 * 0.25, y0 * 0.75 + y1 * 0.25))
            out.append((x0 * 0.25 + x1 * 0.75, y0 * 0.25 + y1 * 0.75))
        pts = out
    return pts


class Scene:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        n = w * SS * h * SS
        self.z = [-1e9] * n
        self.nx = [0.0] * n
        self.ny = [0.0] * n
        self.nz = [1.0] * n
        self.mat = [None] * n
        self.obj = [0] * n
        self.mats = {}
        self._obj = 0

    # --- primitives -------------------------------------------------------
    def _write(self, i, z, nrm, mat, obj):
        if z > self.z[i]:
            self.z[i] = z
            self.nx[i], self.ny[i], self.nz[i] = nrm
            self.mat[i] = mat
            self.obj[i] = obj

    def _new_obj(self, obj):
        if obj is None:
            self._obj += 1
            return self._obj
        return obj

    def ellipsoid(self, cx, cy, rx, ry, mat, rz=None, z0=0.0, rot=0.0, clip=None, obj=None, flat=1.0):
        """An ellipsoid's front half. rot in degrees. clip(x, y) -> False skips.
        flat < 1 flattens the normals (a gentler, broader light)."""
        rz = rz if rz is not None else min(rx, ry)
        obj = self._new_obj(obj)
        a = math.radians(rot)
        ca, sa = math.cos(a), math.sin(a)
        r = max(rx, ry)
        S = SS
        x0, x1 = max(0, int((cx - r - 1) * S)), min(self.w * S, int((cx + r + 1) * S))
        y0, y1 = max(0, int((cy - r - 1) * S)), min(self.h * S, int((cy + r + 1) * S))
        for sy in range(y0, y1):
            py = (sy + 0.5) / S
            for sx in range(x0, x1):
                px = (sx + 0.5) / S
                dx, dy = px - cx, py - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                d = u * u + v * v
                if d > 1.0:
                    continue
                if clip and not clip(px, py):
                    continue
                w_ = math.sqrt(1.0 - d)
                lnx, lny, lnz = u / rx, v / ry, max(w_, 1e-3) / rz
                lnx *= flat
                lny *= flat
                nx = lnx * ca - lny * sa
                ny = lnx * sa + lny * ca
                self._write(sy * self.w * S + sx, z0 + rz * w_, _norm(nx, ny, lnz), mat, obj)
        return obj

    def pillow(self, pts, mat, h=4.0, r=3.0, z0=0.0, smooth=0, clip=None, obj=None, tilt=(0.0, 0.0)):
        """A polygon whose edges round off over r pixels to height h (cloth,
        ears, hair locks, collars). tilt = (dz/dx, dz/dy) leans the whole plane."""
        if smooth:
            pts = smooth_poly(pts, smooth)
        obj = self._new_obj(obj)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        S = SS
        x0, x1 = max(0, int(min(xs) * S) - 1), min(self.w * S, int(max(xs) * S) + 2)
        y0, y1 = max(0, int(min(ys) * S) - 1), min(self.h * S, int(max(ys) * S) + 2)
        segs = [(pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0], pts[(i + 1) % len(pts)][1])
                for i in range(len(pts))]

        def height(px, py):
            d = min(_seg_dist(px, py, *s) for s in segs)
            t = min(1.0, d / r)
            return h * math.sqrt(max(0.0, 1 - (1 - t) ** 2))

        e = 0.35
        for sy in range(y0, y1):
            py = (sy + 0.5) / S
            for sx in range(x0, x1):
                px = (sx + 0.5) / S
                if not _inside(px, py, pts):
                    continue
                if clip and not clip(px, py):
                    continue
                hc = height(px, py)
                if hc < h:
                    gx = (height(px + e, py) - height(px - e, py)) / (2 * e)
                    gy = (height(px, py + e) - height(px, py - e)) / (2 * e)
                else:
                    gx = gy = 0.0
                gx += tilt[0]
                gy += tilt[1]
                z = z0 + hc + tilt[0] * px + tilt[1] * py
                self._write(sy * self.w * S + sx, z, _norm(-gx, -gy, 1.0), mat, obj)
        return obj

    def tube(self, path, width, mat, z0=0.0, h=None, obj=None, taper=None):
        """A rounded tube along a polyline (straps, shafts, locks of hair).
        width: px; taper: (w_start, w_end) overrides width."""
        obj = self._new_obj(obj)
        S = SS
        xs = [p[0] for p in path]
        ys = [p[1] for p in path]
        wmax = max(taper) if taper else width
        x0, x1 = max(0, int((min(xs) - wmax) * S)), min(self.w * S, int((max(xs) + wmax) * S) + 1)
        y0, y1 = max(0, int((min(ys) - wmax) * S)), min(self.h * S, int((max(ys) + wmax) * S) + 1)
        segs = list(zip(path, path[1:]))
        lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
        total = sum(lens) or 1.0
        for sy in range(y0, y1):
            py = (sy + 0.5) / S
            for sx in range(x0, x1):
                px = (sx + 0.5) / S
                best = None
                acc = 0.0
                for (a, b), L in zip(segs, lens):
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    l2 = dx * dx + dy * dy or 1e-9
                    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
                    qx, qy = a[0] + dx * t, a[1] + dy * t
                    d = math.hypot(px - qx, py - qy)
                    if best is None or d < best[0]:
                        best = (d, (acc + t * L) / total, px - qx, py - qy)
                    acc += L
                d, s, ox, oy = best
                rad = (taper[0] + (taper[1] - taper[0]) * s if taper else width) / 2.0
                if d > rad or rad <= 0:
                    continue
                w_ = math.sqrt(max(0.0, 1 - (d / rad) ** 2))
                nrm = _norm(ox / rad, oy / rad, max(w_, 0.05))
                hh = h if h is not None else rad
                self._write(sy * self.w * S + sx, z0 + hh * w_, nrm, mat, obj)
        return obj

    # --- render -----------------------------------------------------------
    def render(self, mats, bg=None, outline=1, inner=0.0, inner_col=None):
        """-> 48x48 list of rows of palette indices (0 = background).
        mats: name -> Material. inner: z jump (px) between objects that draws a
        dark inner line on the farther side (0 = off)."""
        S = SS
        W_, H_ = self.w, self.h
        out = [[0] * W_ for _ in range(H_)]
        zmap = [[-1e9] * W_ for _ in range(H_)]
        omap = [[0] * W_ for _ in range(H_)]
        mmap = [[None] * W_ for _ in range(H_)]
        lum_map = [[0.0] * W_ for _ in range(H_)]
        for y in range(H_):
            for x in range(W_):
                counts = {}
                for j in range(S):
                    row = (y * S + j) * W_ * S
                    for i in range(S):
                        k = row + x * S + i
                        m = self.mat[k]
                        counts.setdefault(m, []).append(k)
                # majority material (ties: the nearer one)
                best_m, best_n, best_z = None, -1, -1e9
                for m, ks in counts.items():
                    zz = max(self.z[k] for k in ks) if m is not None else -1e9
                    if len(ks) > best_n or (len(ks) == best_n and zz > best_z):
                        best_m, best_n, best_z = m, len(ks), zz
                if best_m is None:
                    continue
                ks = counts[best_m]
                mat = mats[best_m]
                lum = 0.0
                zsum = 0.0
                ocount = {}
                for k in ks:
                    ndl = self.nx[k] * LIGHT[0] + self.ny[k] * LIGHT[1] + self.nz[k] * LIGHT[2]
                    l = mat.amb + mat.diff * max(0.0, ndl)
                    if mat.spec and ndl > mat.spec_at:
                        l += mat.spec
                    lum += l
                    zsum += self.z[k]
                    ocount[self.obj[k]] = ocount.get(self.obj[k], 0) + 1
                lum /= len(ks)
                px, py = x + 0.5, y + 0.5
                if mat.tex:
                    lum += mat.tex(px, py)
                lum += mat.bias
                lum_map[y][x] = lum
                zmap[y][x] = zsum / len(ks)
                omap[y][x] = max(ocount, key=ocount.get)
                mmap[y][x] = best_m
                n = len(mat.ramp)
                t = max(0.0, min(0.999, lum)) * n
                b = int(t)
                f = t - b
                if b < n - 1 and f > 1 - mat.dither and (f - (1 - mat.dither)) / mat.dither > bayer(x, y):
                    b += 1
                elif b > 0 and f < mat.dither and (mat.dither - f) / mat.dither > bayer(x + 2, y + 1) + 0.5:
                    b -= 1
                out[y][x] = mat.ramp[max(0, min(n - 1, b))]
        self.zmap, self.omap, self.mmap, self.lum = zmap, omap, mmap, lum_map
        # outline against the background
        if outline:
            res = [r[:] for r in out]
            for y in range(H_):
                for x in range(W_):
                    if mmap[y][x] is None:
                        continue
                    edge = []
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < W_ and 0 <= yy < H_ and mmap[yy][xx] is None:
                            edge.append((dx, dy))
                    if not edge:
                        continue
                    mat = mats[mmap[y][x]]
                    lit = all(d in ((-1, 0), (0, -1)) for d in edge) and lum_map[y][x] > 0.55
                    if lit:
                        res[y][x] = mat.sel if mat.sel is not None else mat.ramp[0]
                    else:
                        res[y][x] = mat.out if mat.out is not None else outline
            out = res
        # inner lines where a nearer object overlaps a farther one
        if inner:
            res = [r[:] for r in out]
            for y in range(H_):
                for x in range(W_):
                    if mmap[y][x] is None:
                        continue
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        xx, yy = x + dx, y + dy
                        if not (0 <= xx < W_ and 0 <= yy < H_) or mmap[yy][xx] is None:
                            continue
                        if omap[yy][xx] != omap[y][x] and zmap[yy][xx] - zmap[y][x] > inner:
                            mat = mats[mmap[y][x]]
                            res[y][x] = inner_col if inner_col is not None else (mat.out if mat.out is not None else outline)
                            break
            out = res
        return out


def background(img, dark, mid, frame, light=None):
    """Fill the empty pixels: a vertical dither from `mid` (top) to `dark`
    (bottom) and a 1 px rounded frame in `frame`."""
    for y in range(H):
        for x in range(W):
            if img[y][x]:
                continue
            t = (y - 14) / 16.0
            img[y][x] = dark if t > bayer(x, y) else mid
    for y in range(H):
        for x in range(W):
            if x in (0, W - 1) or y in (0, H - 1):
                img[y][x] = frame
    for (x, y) in ((1, 1), (W - 2, 1), (1, H - 2), (W - 2, H - 2)):
        img[y][x] = frame
    return img


def put(img, pts, col):
    """Set pixels from a list of (x, y)."""
    for x, y in pts:
        if 0 <= x < W and 0 <= y < H:
            img[y][x] = col


def grid(img, x0, y0, rows, cmap):
    """Stamp a small hand-drawn patch: rows of chars; '.' = leave as is."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in cmap:
                xx, yy = x0 + i, y0 + j
                if 0 <= xx < W and 0 <= yy < H:
                    img[yy][xx] = cmap[ch]


def to_image(img, pal, scale=1):
    from PIL import Image
    h, w = len(img), len(img[0])
    im = Image.new('RGB', (w, h))
    im.putdata([pal[c] if c else (255, 0, 255) for r in img for c in r])
    if scale != 1:
        im = im.resize((w * scale, h * scale), Image.NEAREST)
    return im
