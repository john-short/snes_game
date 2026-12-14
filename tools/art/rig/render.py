"""Hi-res cel rendering for rigged characters.

Draw at S times the output size (default 8x: a 48x48 frame is drawn on a
384x384 index map) with flat cel tones, then reduce.py turns each S x S block
into one pixel. Coordinates passed in are output-pixel floats, so drawing code
reads the same as at 1x.

Shading is cel, not gradient: a shape's surface normal (a tube's cross
section, an ellipsoid's dome, a plane's given facing) is lit by LIGHT and cut
into the ramp's bands. LIGHT comes from the upper left and a little toward the
viewer (STYLE_GUIDE.md: lit upper left, rim lower right).

    c = Hi(48, 48)
    c.tube([(20, 20), (22, 30)], 2.6, 2.2, ramp)   # ramp = [dark, mid, light] palette slots
    c.ellipse((24, 14), 5, 6, ramp, rot=10)
    c.plane([(..)...], ramp, normal=(-0.5, -0.3, 0.8))
    c.poly([(..)...], col); c.line(pts, col, w); c.dot((x, y), r, col)
    im = c.index      # numpy uint8 [H*S, W*S]; 0 = empty
"""
import math

import numpy as np
from PIL import Image, ImageDraw

S = 8
LIGHT = (-0.55, -0.62, 0.56)          # x left, y up, toward the viewer (normalised below)
_l = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _l for v in LIGHT)

# lum = n . LIGHT, in [-1, 1]; band edges for 2-, 3- and 4-tone ramps
BANDS = {1: (), 2: (0.28,), 3: (0.05, 0.55), 4: (-0.15, 0.3, 0.7)}


def tone(ramp, lum, bands=None):
    """Pick a ramp slot (dark first) for a light value."""
    if isinstance(ramp, int):
        return ramp
    b = bands or BANDS[min(len(ramp), 4)]
    i = 0
    for edge in b:
        if lum >= edge:
            i += 1
    return ramp[min(i, len(ramp) - 1)]


class Hi:
    def __init__(self, w, h, s=S, light=LIGHT):
        self.w, self.h, self.s = w, h, s
        self.index = np.zeros((h * s, w * s), np.uint8)
        self.light = light
        yy, xx = np.mgrid[0:h * s, 0:w * s]
        # sample at pixel centres, in output units
        self._x = (xx + 0.5) / s
        self._y = (yy + 0.5) / s

    # ---------------------------------------------------------------
    def _box(self, x0, y0, x1, y1):
        s = self.s
        a = max(0, int(math.floor(min(x0, x1) * s)) - 1)
        b = min(self.w * s, int(math.ceil(max(x0, x1) * s)) + 2)
        c = max(0, int(math.floor(min(y0, y1) * s)) - 1)
        d = min(self.h * s, int(math.ceil(max(y0, y1) * s)) + 2)
        return c, d, a, b

    def _lum(self, nx, ny, nz):
        lx, ly, lz = self.light
        return nx * lx + ny * ly + nz * lz

    def _fill_ramp(self, sl, mask, lum, ramp, bands=None):
        if not mask.any():
            return
        if isinstance(ramp, int):
            self.index[sl][mask] = ramp
            return
        b = bands or BANDS[min(len(ramp), 4)]
        idx = np.zeros(lum.shape, np.int32)
        for edge in b:
            idx += (lum >= edge)
        idx = np.minimum(idx, len(ramp) - 1)
        lut = np.array(ramp, np.uint8)
        sub = self.index[sl]
        sub[mask] = lut[idx[mask]]

    # ---------------------------------------------------------------
    def ellipse(self, c, rx, ry, ramp, rot=0.0, bands=None, flat=0.0, clip=None):
        """Ellipsoid dome. rot in degrees. flat 0..1 flattens the shading
        toward the mid tone (cloth over a broad shape)."""
        cx, cy = c
        r = max(rx, ry)
        y0, y1, x0, x1 = self._box(cx - r, cy - r, cx + r, cy + r)
        sl = (slice(y0, y1), slice(x0, x1))
        X, Y = self._x[sl] - cx, self._y[sl] - cy
        co, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        u = (X * co + Y * si) / rx
        v = (-X * si + Y * co) / ry
        d2 = u * u + v * v
        mask = d2 <= 1.0
        if clip is not None:
            mask &= clip[sl]
        nz = np.sqrt(np.clip(1 - d2, 0, 1))
        # back to screen-space normal
        nx = u * co - v * si
        ny = u * si + v * co
        lum = self._lum(nx, ny, nz) * (1 - flat)
        self._fill_ramp(sl, mask, lum, ramp, bands)
        return mask

    def tube(self, pts, r0, r1, ramp, bands=None, caps=True, flat=0.0):
        """A tapered tube along a polyline, radius r0 at the start to r1 at the
        end, with round caps. Shaded as a cylinder across its width."""
        total = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) or 1.0
        acc = 0.0
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            L = math.dist(a, b)
            ra = r0 + (r1 - r0) * acc / total
            acc += L
            rb = r0 + (r1 - r0) * acc / total
            self._segment(a, b, ra, rb, ramp, bands, caps or i > 0, caps or i < len(pts) - 2, flat)

    def _segment(self, a, b, ra, rb, ramp, bands, cap_a, cap_b, flat):
        (ax, ay), (bx, by) = a, b
        r = max(ra, rb)
        y0, y1, x0, x1 = self._box(min(ax, bx) - r, min(ay, by) - r, max(ax, bx) + r, max(ay, by) + r)
        sl = (slice(y0, y1), slice(x0, x1))
        X, Y = self._x[sl], self._y[sl]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1e-6
        t = ((X - ax) * dx + (Y - ay) * dy) / L2
        tc = np.clip(t, 0, 1)
        px, py = ax + dx * tc, ay + dy * tc
        ox, oy = X - px, Y - py
        rr = ra + (rb - ra) * tc
        d2 = (ox * ox + oy * oy) / (rr * rr)
        mask = d2 <= 1.0
        if not cap_a:
            mask &= t >= 0
        if not cap_b:
            mask &= t <= 1
        nz = np.sqrt(np.clip(1 - d2, 0, 1))
        nx, ny = ox / rr, oy / rr
        lum = self._lum(nx, ny, nz) * (1 - flat)
        self._fill_ramp(sl, mask, lum, ramp, bands)

    def plane(self, pts, ramp, normal=(0.0, 0.0, 1.0), bands=None):
        """A flat facet between points, one tone chosen by its facing."""
        nx, ny, nz = normal
        n = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
        col = tone(ramp, self._lum(nx / n, ny / n, nz / n), bands)
        self.poly(pts, col)

    def poly(self, pts, col):
        s = self.s
        im = Image.new('L', (self.w * s, self.h * s), 0)
        ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in pts], fill=255)
        m = np.asarray(im) > 0
        self.index[m] = col
        return m

    def line(self, pts, col, w=1.0):
        s = self.s
        im = Image.new('L', (self.w * s, self.h * s), 0)
        d = ImageDraw.Draw(im)
        d.line([(x * s, y * s) for x, y in pts], fill=255, width=max(1, int(round(w * s))), joint='curve')
        r = w * s / 2
        for x, y in (pts[0], pts[-1]):
            d.ellipse([x * s - r, y * s - r, x * s + r, y * s + r], fill=255)
        m = np.asarray(im) > 0
        self.index[m] = col
        return m

    def dot(self, p, r, col):
        x, y = p
        s = self.s
        im = Image.new('L', (self.w * s, self.h * s), 0)
        ImageDraw.Draw(im).ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=255)
        m = np.asarray(im) > 0
        self.index[m] = col
        return m

    def mask_of(self, cols):
        return np.isin(self.index, list(cols))

    def image(self, pal, bg=(0, 0, 0)):
        """RGB preview of the hi-res map (pal: list of 16 RGB tuples)."""
        lut = np.array([bg] + [tuple(c) for c in pal[1:16]] + [(0, 0, 0)] * (256 - 16), np.uint8)
        return Image.fromarray(lut[self.index], 'RGB')
