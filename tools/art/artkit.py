"""Shared helpers for hand-tuned procedural tile art: dithered terrain edges,
lit shapes, textures and picture utilities. Colour indices are global
(palette * 16 + slot) as in pixel.Canvas."""

import math
import random

from pixel import Canvas, value_noise, BAYER4
from tileset import CASES, DIAG_CASES, VAR_CASES, boundary_distance


def bayer(x, y):
    return (BAYER4[y % 4][x % 4] + 0.5) / 16.0


def cheq(x, y):
    """Drop-in for bayer() in `cheq(x, y) < g` tests that follows STYLE_GUIDE.md: a ramp g gives
    none (g <= 0.25), a plain 50% checker (0.25 < g <= 0.75) or solid, so a gradient becomes a
    2-step transition band with one checker step, never a Bayer fill."""
    return 0.25 if (x + y) & 1 else 0.75


def soft_quadrants(inner, outer, depth=3, radius=5, soft=2.0, edge=None, edge2=None, seed=0,
                   variants=3, wobble=1.6, rim=None, rim_w=4.0, rim_out=None, rim_e=0.0, rim_e_tex=None):
    """Auto-tile pieces like tileset.terrain_quadrants, but the boundary is
    wobbly (noise) and dithered over `soft` pixels instead of a hard line.
    edge/edge2: optional colours drawn on the outermost terrain pixels.
    Also makes the 45-degree cases and `variants`-1 extra versions of the
    straight edges and corners (other noise, a bulge or a notch) that mapc
    picks by position. rim: optional texture drawn just outside the terrain
    (a wet band, a shadow) for rim_w pixels, so the band follows the
    boundary's shape instead of filling the square cell corner; with rim_out
    the band is solid and outlined in that colour (a rock ledge). rim_e: extra
    width of the ledge where the open side faces east (right), drawn with
    rim_e_tex: the plateau's east-facing wall, seen at a slant."""
    out = {}
    jobs = [(c, c, 0) for c in CASES + DIAG_CASES]
    for v in range(1, variants):
        jobs += [(f'{c}@{v}', c, v) for c in VAR_CASES]
    for name, case, v in jobs:
        n = value_noise(16, 16, 4, seed + 7 + v * 31)
        bump = {1: 1, 2: -1}.get(v, 0)   # variant 1 bulges out, 2 notches in
        c = Canvas(16, 16)
        for qy in range(2):
            for qx in range(2):
                for y in range(8):
                    for x in range(8):
                        lx = x if qx == 0 else 7 - x
                        ly = y if qy == 0 else 7 - y
                        gx, gy = qx * 8 + x, qy * 8 + y
                        d = boundary_distance(case, lx, ly, depth, radius)
                        d += (n[gy][gx] - 0.5) * wobble
                        if bump:
                            # a soft bump centred on the piece's free axis
                            t = (lx if case == 'hedge' else ly if case == 'vedge' else (lx + ly) / 2)
                            d += bump * 1.6 * max(0.0, 1 - abs(t - 3.5) / 3.5)
                        east = rim_e and qx == 1 and case in ('vedge', 'outer', 'dv', 'dout')
                        rw = rim_w + (rim_e if east else 0)
                        if d < 0 and east and rim_out is not None and -rw < d <= -rim_w:
                            col = rim_e_tex.px[gy][gx]
                        elif d < 0 and east and rim_out is not None and -rw - 1 < d <= -rw:
                            col = rim_out
                        elif d < 0 and east and rim_out is not None and d <= -rw - 1:
                            col = outer.px[gy][gx]
                        elif d < 0:
                            if rim is not None and rim_out is not None and -rim_w - 1 < d <= -rim_w:
                                col = rim_out
                            elif rim is not None and rim_out is not None and d > -rim_w:
                                col = rim.px[gy][gx]
                            elif rim is not None and (d > -rim_w + 1 or (d > -rim_w and bayer(gx, gy) < rim_w + d)):
                                col = rim.px[gy][gx]
                            else:
                                col = outer.px[gy][gx]
                        elif d < soft and bayer(gx, gy) > d / soft:
                            col = outer.px[gy][gx] if rim is None else rim.px[gy][gx]
                        elif edge is not None and d < soft + 1:
                            col = edge
                        elif edge2 is not None and d < soft + 2:
                            col = edge2
                        else:
                            col = inner.px[gy][gx]
                        c.px[gy][gx] = col
        out[name] = c
    return out


def tex(w, h, cols, scale=4, seed=0, bias=0.0, contrast=1.0, dither=True):
    """Noise texture through an ordered colour list (dark -> light)."""
    c = Canvas(w, h)
    n = value_noise(w, h, scale, seed)
    k = len(cols)
    for y in range(h):
        for x in range(w):
            t = (n[y][x] - 0.5) * contrast + 0.5 + bias
            t = min(0.999, max(0.0, t))
            if dither:
                v = t * (k - 1)
                b = int(v)
                f = v - b
                i = b + (1 if f > bayer(x, y) else 0)
            else:
                i = int(t * k)
            c.px[y][x] = cols[min(k - 1, i)]
    return c


def speckle(c, col, n, seed=0, on=None, region=None):
    r = random.Random(seed)
    x0, y0, w, h = region or (0, 0, c.w, c.h)
    for _ in range(n):
        x, y = x0 + r.randrange(w), y0 + r.randrange(h)
        if on is None or c.get(x, y) in on:
            c.set(x, y, col)
    return c


def lit_ellipse(c, cx, cy, rx, ry, ramp, light=(-0.6, -0.8), bumps=0.0, seed=0, outline=None):
    """Filled ellipse shaded with a light from `light` (dx, dy); ramp dark->light."""
    r = random.Random(seed)
    ph = r.random() * 6.28
    k = len(ramp)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1 - d))
            v = -(dx * light[0] + dy * light[1]) * 0.7 + nz * 0.5
            if bumps:
                v += (math.sin(x * 1.3 + ph) * math.sin(y * 1.1 - ph)) * bumps
            t = min(0.999, max(0.0, v * 0.6 + 0.35))
            vv = t * (k - 1)
            b = int(vv)
            i = b + (1 if vv - b > bayer(x, y) else 0)
            c.set(x, y, ramp[min(k - 1, i)])
    if outline is not None:
        c.outline(outline)
    return c


def clump_mass(c, x0, y0, w, h, ramp, outline, seed=0, density=1.0, r_min=3.0, r_max=5.5, light=(-0.6, -0.8)):
    """Foliage mass: overlapping lit leaf clumps filling a rectangle."""
    r = random.Random(seed)
    pts = []
    n = int(w * h / 18 * density) + 2
    for _ in range(n):
        pts.append((x0 + r.uniform(0, w), y0 + r.uniform(0, h), r.uniform(r_min, r_max)))
    pts.sort(key=lambda p: p[1])
    for (px, py, rad) in pts:
        lit_ellipse(c, px, py, rad, rad * 0.85, ramp, light=light, bumps=0.15, seed=int(px * 7 + py))
    return c


def outline_inside(c, col, region_cols):
    """Draw col on pixels of region_cols that touch a pixel outside the region."""
    src = c.copy()
    for y in range(c.h):
        for x in range(c.w):
            if src.px[y][x] not in region_cols:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v = src.get(x + dx, y + dy)
                if v not in region_cols:
                    c.px[y][x] = col
                    break
    return c


def stamp(c, other, x, y):
    c.blit(other, x, y)
    return c


def drop_shadow(c, region, col, dx=1, dy=1):
    """Shadow colour one pixel right/down of non-transparent pixels, onto
    transparent ones (for overlay pictures that carry their own shadow)."""
    src = c.copy()
    for y in range(c.h):
        for x in range(c.w):
            if src.px[y][x] % 16 == 0 and src.get(x - dx, y - dy) % 16 != 0:
                if region is None or src.get(x - dx, y - dy) in region:
                    c.px[y][x] = col
    return c


def diag_faces(face, top, ground=None, ledge=None, lip=None):
    """45-degree cliff pieces from a straight two-cell face (16x32; colour 0 =
    ground showing through). Returns three 16x16 canvases for a wall running
    down-left (plateau up-left, floor down-right) that repeat along the
    diagonal: 1 plateau top with the face starting in the lower-right half,
    2 all face, 3 the foot in the upper-left half and floor below. The face
    is sampled by (along, depth) so its lip, strata and foot follow the slant.
    ground=None leaves the floor as colour 0 (for overlay pieces). Mirror the
    canvases (flip_h) for walls running down-right."""
    out = []
    for k in (2, 1, 0):
        c = Canvas(16, 16)
        for py in range(16):
            for px in range(16):
                v = px + py - 16 * k + 16                  # depth below the lip
                if v < -4 or (v < 0 and ledge is None):
                    col = top.px[py][px]
                elif v < 0:
                    col = ledge.px[py][px] if (v < -1 or lip is None) else lip
                elif v < 32:
                    col = face.px[v][px]                # vertical face: columns stay upright
                    if col == 0 and ground is not None:
                        col = ground.px[py][px]
                else:
                    col = ground.px[py][px] if ground is not None else 0
                c.px[py][px] = col
        out.append(c)
    return out
