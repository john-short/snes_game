"""Tileset builder.

A tileset is a pool of 8x8 tiles plus named *pieces*:
  - metatiles: 16x16 lower layer + optional upper layer + attribute
  - terrains: auto-tiling terrains made of 8x8 quadrant pieces for 5 cases
    (full, inner, hedge, vedge, outer) x 4 quadrant positions
The map compiler assembles per-map metatile tables from these pieces.

Output: ts_<name>.chr, ts_<name>.pal, ts_<name>.json
json = {"metatiles": {name: [lower4, upper4, attr]}, "terrains": {name: {case: [TL,TR,BL,BR]}, attr}}
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.dirname(__file__))
import gfx  # noqa: E402
from pixel import Canvas  # noqa: E402

SOLID, WATER, COUNTER, ENCOUNT, DOOR = 0x01, 0x02, 0x04, 0x08, 0x10
CASES = ('full', 'inner', 'hedge', 'vedge', 'outer')


class Tileset:
    def __init__(self, name):
        self.name = name
        self.palettes = {}
        self.metatiles = {}
        self.order = []
        self.terrains = {}
        self.bases = {}
        self.lookup = {tuple([0] * 64): 0}
        self.chr = bytearray(32)

    def palette(self, idx, colors):
        assert 1 <= idx <= 7
        cols = list(colors) + [(0, 0, 0)] * (16 - len(colors))
        self.palettes[idx] = cols[:16]

    def global_palette(self):
        pal = [(0, 0, 0)] * 128
        for i, cols in self.palettes.items():
            for c in range(16):
                pal[i * 16 + c] = cols[c]
        return pal

    def _entries(self, canvas, priority=False):
        try:
            data, entries, _ = gfx.convert_map(canvas.px, 4, existing=self.lookup, priority=priority)
        except ValueError as e:
            raise ValueError(f'{self.name}: {e}')
        self.chr += data
        return entries

    def add(self, name, lower, upper=None, attr=0, upper_pri=True, lower_pri=False, base=None):
        if name in self.metatiles:
            raise ValueError(f'duplicate metatile {name}')
        lo = self._entries(lower, lower_pri)
        up = self._entries(upper, upper_pri) if upper is not None else [0, 0, 0, 0]
        self.metatiles[name] = [lo, up, attr]
        # An object drawn over a plain ground metatile (or a terrain's interior)
        # is an *overlay*: the map compiler replaces its ground with whatever
        # terrain surrounds it, auto-tiled, so objects never cut holes in it.
        if upper is not None and not upper_pri and base is None:
            for other, (olo, oup, _) in self.metatiles.items():
                if other != name and olo == lo and not any(oup):
                    base = other
                    break
        if base:
            self.bases[name] = base
        self.order.append((name, lower, upper))
        return name

    def add_terrain(self, name, quadrants, attr=0):
        """quadrants: dict case -> 16x16 canvas whose 4 quadrants are the TL/TR/BL/BR
        pieces for that case."""
        t = {'attr': attr}
        for case in CASES:
            t[case] = self._entries(quadrants[case])
        self.terrains[name] = t
        # also expose the interior as a plain metatile
        self.metatiles[name] = [t['full'], [0, 0, 0, 0], attr]
        self.order.append((name, quadrants['full'], None))
        for case in CASES[1:]:
            self.order.append((f'{name}:{case}', quadrants[case], None))

    def build(self, outdir):
        ntiles = len(self.chr) // 32
        if ntiles > 1024:
            raise ValueError(f'{self.name}: {ntiles} tiles > 1024')
        pal = bytearray()
        for i in range(1, 8):
            pal += gfx.palette_bytes(self.palettes.get(i, [(0, 0, 0)] * 16))
        os.makedirs(outdir, exist_ok=True)
        base = os.path.join(outdir, f'ts_{self.name}')
        open(base + '.chr', 'wb').write(self.chr)
        open(base + '.pal', 'wb').write(pal)
        json.dump({'metatiles': self.metatiles, 'terrains': self.terrains, 'bases': self.bases},
                  open(base + '.json', 'w'))
        return ntiles

    def preview(self, path, cols=16, scale=2):
        from PIL import Image
        pal = self.global_palette()
        n = len(self.order)
        rows = (n + cols - 1) // cols
        img = Image.new('RGB', (cols * 17, rows * 17), (40, 0, 40))
        for i, (name, lower, upper) in enumerate(self.order):
            tile = lower.copy()
            if upper is not None:
                tile.blit(upper, 0, 0)
            img.paste(tile.to_image(pal), ((i % cols) * 17, (i // cols) * 17))
        img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        img.save(path)


def terrain_quadrants(inner_tex, outer_tex, edge_col=None, edge2_col=None, depth=3, radius=5):
    """Generate the 5 case canvases for an auto-tiling terrain.

    inner_tex/outer_tex: 16x16 canvases (terrain texture, surrounding texture).
    The boundary is drawn `depth` pixels in from the cell edge with an edge colour
    line (edge_col) and an optional second line (edge2_col) inside it.
    Quadrant layout inside each returned 16x16 canvas: TL, TR, BL, BR pieces,
    each built for its own corner orientation."""
    out = {}
    for case in CASES:
        c = Canvas(16, 16)
        for qy in range(2):
            for qx in range(2):
                for y in range(8):
                    for x in range(8):
                        # local coords measured from the cell's outer corner of this quadrant
                        lx = x if qx == 0 else 7 - x
                        ly = y if qy == 0 else 7 - y
                        gx, gy = qx * 8 + x, qy * 8 + y
                        d = boundary_distance(case, lx, ly, depth, radius)
                        if d < 0:
                            col = outer_tex.px[gy][gx]
                        elif d < 1 and edge_col is not None:
                            col = edge_col
                        elif d < 2 and edge2_col is not None:
                            col = edge2_col
                        else:
                            col = inner_tex.px[gy][gx]
                        c.px[gy][gx] = col
        out[case] = c
    return out


def boundary_distance(case, lx, ly, depth, radius):
    """Signed distance (pixels) inside the terrain for a quadrant pixel at local
    coordinates measured from the cell's outer corner (0,0 = corner)."""
    if case == 'full':
        return 99
    if case == 'hedge':   # boundary along the outer horizontal edge
        return ly - depth
    if case == 'vedge':
        return lx - depth
    if case == 'outer':   # rounded convex corner
        cx = cy = depth + radius
        if lx >= cx or ly >= cy:
            return min(lx - depth, ly - depth)
        return radius - math.hypot(cx - lx - 0.5, cy - ly - 0.5) + 0.5
    if case == 'inner':   # concave notch at the very corner
        r = depth + 0.0
        dist = math.hypot(lx + 0.5, ly + 0.5)
        return dist - r - 0.5
    raise ValueError(case)
