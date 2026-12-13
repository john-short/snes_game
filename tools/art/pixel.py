"""Tiny pixel-art toolkit: indexed canvases, palettes, drawing helpers.

Colour indices on canvases are *global*: sub-palette * 16 + colour (0-127 for BG,
for sprites the sub-palette is local to the sprite set). Index 0 (or any
multiple of 16) is transparent."""

import math
import random


def hexcol(s):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def ramp(c1, c2, n):
    """n colours blending c1 -> c2 (inclusive)."""
    a, b = hexcol(c1) if isinstance(c1, str) else c1, hexcol(c2) if isinstance(c2, str) else c2
    out = []
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0
        out.append(tuple(int(round(a[k] + (b[k] - a[k]) * t)) for k in range(3)))
    return out


class Canvas:
    def __init__(self, w, h, fill=0):
        self.w = w
        self.h = h
        self.px = [[fill] * w for _ in range(h)]

    def copy(self):
        c = Canvas(self.w, self.h)
        c.px = [row[:] for row in self.px]
        return c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return 0

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        # Bresenham needs whole-number spans: with a fractional span the ends
        # never compare equal and the loop never stops, so round those (spans
        # that are already whole are left alone, so old art is unchanged)
        if abs((x1 - x0) - round(x1 - x0)) > 1e-9 or abs((y1 - y0) - round(y1 - y0)) > 1e-9:
            x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx, cy, rx, ry, c, fill=True):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x + 0.5 - cx) / (rx + 0.01)) ** 2 + ((y + 0.5 - cy) / (ry + 0.01)) ** 2
                if fill and d <= 1.0:
                    self.set(x, y, c)
                elif not fill and 0.75 <= d <= 1.15:
                    self.set(x, y, c)

    def blit(self, other, x, y, transparent=True):
        for yy in range(other.h):
            for xx in range(other.w):
                c = other.px[yy][xx]
                if transparent and c % 16 == 0:
                    continue
                self.set(x + xx, y + yy, c)

    def sub(self, x, y, w, h):
        c = Canvas(w, h)
        for yy in range(h):
            for xx in range(w):
                c.px[yy][xx] = self.get(x + xx, y + yy)
        return c

    def flip_h(self):
        c = self.copy()
        c.px = [row[::-1] for row in self.px]
        return c

    def flip_v(self):
        c = self.copy()
        c.px = self.px[::-1]
        c.px = [row[:] for row in c.px]
        return c

    def replace(self, mapping):
        for row in self.px:
            for i, v in enumerate(row):
                if v in mapping:
                    row[i] = mapping[v]
        return self

    def outline(self, c, only_transparent=True):
        """Draw outline colour c around non-transparent pixels."""
        src = self.copy()
        for y in range(self.h):
            for x in range(self.w):
                if src.px[y][x] % 16 != 0:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    v = src.get(x + dx, y + dy)
                    if v % 16 != 0 and v != c:
                        self.px[y][x] = c
                        break
        return self

    def noise(self, colors, weights=None, seed=0, x=0, y=0, w=None, h=None):
        r = random.Random(seed)
        w = w or self.w
        h = h or self.h
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, r.choices(colors, weights)[0])

    @staticmethod
    def from_text(rows, mapping):
        """rows: list of strings; mapping: char -> colour index ('.' -> 0)."""
        h = len(rows)
        w = max(len(r) for r in rows)
        c = Canvas(w, h)
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch in mapping:
                    c.px[y][x] = mapping[ch]
                elif ch not in '. ':
                    raise ValueError(f'unmapped pixel char {ch!r}')
        return c

    def to_image(self, palette, scale=1, bg=(255, 0, 255)):
        """palette: list of (r,g,b) indexed globally."""
        from PIL import Image
        img = Image.new('RGB', (self.w, self.h))
        for y in range(self.h):
            for x in range(self.w):
                v = self.px[y][x]
                col = palette[v] if v % 16 else bg
                img.putpixel((x, y), col)
        if scale != 1:
            img = img.resize((self.w * scale, self.h * scale), Image.NEAREST)
        return img


def value_noise(w, h, scale, seed=0, wrap=True):
    """Smooth tileable noise in [0,1)."""
    r = random.Random(seed)
    gw, gh = max(1, w // scale), max(1, h // scale)
    grid = [[r.random() for _ in range(gw)] for _ in range(gh)]
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            fx, fy = x / scale, y / scale
            x0, y0 = int(fx) % gw, int(fy) % gh
            x1, y1 = (x0 + 1) % gw, (y0 + 1) % gh
            tx, ty = fx - int(fx), fy - int(fy)
            tx = tx * tx * (3 - 2 * tx)
            ty = ty * ty * (3 - 2 * ty)
            a = grid[y0][x0] * (1 - tx) + grid[y0][x1] * tx
            b = grid[y1][x0] * (1 - tx) + grid[y1][x1] * tx
            out[y][x] = a * (1 - ty) + b * ty
    return out


BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither_pick(colors, t, x, y):
    """Pick from an ordered colour list by t in [0,1] with 4x4 Bayer dithering."""
    n = len(colors)
    v = t * (n - 1)
    base = int(v)
    frac = v - base
    if base >= n - 1:
        return colors[-1]
    thresh = (BAYER4[y % 4][x % 4] + 0.5) / 16
    return colors[base + 1] if frac > thresh else colors[base]
