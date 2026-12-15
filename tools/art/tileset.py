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
ICE = 0x20   # sliding ice (field.asm PlayerSlide)
CASES = ('full', 'inner', 'hedge', 'vedge', 'outer')
# 45-degree cases (mapc picks them along diagonal staircases): dh/dv are the
# hedge/vedge pieces cut by a slanted boundary that runs from the cell edge to
# the cell centre, dout is the empty corner beyond it, dinner the straight-cut
# concave step between two diagonal cells.
DIAG_CASES = ('dh', 'dv', 'dout', 'dinner')
# edge variants picked by position hash: '<case>@<n>'
VAR_CASES = ('hedge', 'vedge', 'outer')


def night_colour(c):
    """A colour as the night sees it (tilesets with ts.night = True: the night is
    baked into the palette, so field/light.asm keeps colour math free for the
    searchlight and lamp pools). Values keep their order and most of their
    range: red and green dimmed hard, blue less, shadows lifted to a deep navy."""
    r, g, b = c
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    r, g, b = (r + lum) / 2, (g + lum) / 2, (b + lum) / 2        # half the saturation
    k = (lum / 255) ** 0.25                                     # darks go darker: contrast kept
    return (min(255, int(r * 0.62 * k + 4)), min(255, int(g * 0.70 * k + 6)), min(255, int(b * 0.92 * k + 16)))


def grey_night_colour(c):
    """night_colour with less of the blue cast: the fort's stone at night reads navy grey, not violet
    (ch5-6 field art r1: the fort floors sat at mean saturation 0.43-0.52 against the 0.35 budget)."""
    r, g, b = c
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    r, g, b = (r + 2 * lum) / 3, (g + 2 * lum) / 3, (b + 2 * lum) / 3    # a third of the saturation
    k = (lum / 255) ** 0.25
    return (min(255, int(r * 0.70 * k + 9)), min(255, int(g * 0.74 * k + 10)), min(255, int(b * 0.86 * k + 15)))


def storm_night_colour(c):
    """The prologue's storm night (ts.night = storm_night_colour): darker than night_colour and
    leaning violet, so it follows on from the title's purple night instead of reading as a dim
    teal day (style r1 S15). Lightning (map flag `storm`) lifts it in flashes."""
    r, g, b = c
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    r, g, b = (r + lum) / 2, (g + lum) / 2, (b + lum) / 2        # half the saturation: the tower's red,
    k = (lum / 255) ** 0.30                                     # the pines' green, the sea's green survive
    return (min(255, int(r * 0.60 * k + 8)), min(255, int(g * 0.58 * k + 5)), min(255, int(b * 0.78 * k + 14)))


class Tileset:
    def __init__(self, name):
        self.name = name
        self.palettes = {}
        self.metatiles = {}
        self.order = []
        self.terrains = {}
        self.bases = {}
        self.cycles = []          # (palette, first colour, count, period frames)
        self.pictures = {}        # name -> [cells wide, cells high] (add_picture)
        self.anims = []           # (first tile, [frame chr bytes], period frames)
        self.lookup = {tuple([0] * 64): 0}
        self.chr = bytearray(32)

    def palette(self, idx, colors):
        assert 1 <= idx <= 7
        cols = list(colors) + [(0, 0, 0)] * (16 - len(colors))
        self.palettes[idx] = cols[:16]

    def unify(self, canvases, pal_idx):
        """Make tiles that mix two sub-palettes legal: every 8x8 tile of the
        canvases (dict or list) that uses more than one palette is redrawn in
        palette pal_idx, which is built from the colours those tiles use
        (merged to the 15 most distinct, by count). Lets a water edge carry
        the real ground colours past its rim, so the band around a pool follows
        the pool's shape instead of filling the square cell corner. Call it
        once per palette with every canvas that needs it."""
        cvs = list(canvases.values()) if isinstance(canvases, dict) else list(canvases)
        gp = self.global_palette()
        mixed, count = [], {}
        for cv in cvs:
            for ty in range(0, cv.h, 8):
                for tx in range(0, cv.w, 8):
                    px = [cv.px[y][x] for y in range(ty, ty + 8) for x in range(tx, tx + 8)]
                    if len({v // 16 for v in px if v % 16}) > 1:
                        mixed.append((cv, tx, ty))
                        for v in px:
                            if v % 16:
                                count[gp[v]] = count.get(gp[v], 0) + 1
        if not mixed:
            return
        cols = sorted(count, key=lambda c: -count[c])

        def dist(a, b):
            return sum((x - y) ** 2 for x, y in zip(a, b))
        keep = []
        for c in cols:                       # greedy: most used first, skip near-duplicates
            if len(keep) < 15 and all(dist(c, k) > 120 for k in keep):
                keep.append(c)
        for c in cols:
            if len(keep) < 15 and c not in keep:
                keep.append(c)
        self.palette(pal_idx, [(0, 0, 0)] + keep)
        remap = {}
        for v in range(1, 128):
            if v % 16:
                c = gp[v]
                remap[v] = pal_idx * 16 + 1 + min(range(len(keep)), key=lambda i: dist(c, keep[i]))
        for cv, tx, ty in mixed:
            for y in range(ty, ty + 8):
                for x in range(tx, tx + 8):
                    v = cv.px[y][x]
                    if v % 16:
                        cv.px[y][x] = remap[v]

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
        if len(lo) != 4 or len(up) != 4:
            # a metatile is one 16x16 cell; a bigger canvas (a 32 px floor texture) gave 16 words and
            # shifted every later metatile in the map's table: the room drew garbled in game while
            # build/maps_png looked right (GOTCHAS.md, Dec 15)
            raise ValueError(f'{self.name}: metatile {name} is not 16x16 ({len(lo)}+{len(up)} tile words)')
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

    def add_picture(self, name, canvas, attrs=None, pri=None, base='grass', ground=None):
        """Slice a picture (multiple of 16 px) into metatiles name_<cx>_<cy>
        drawn on BG1 over the surrounding ground (transparent pixels show it).
        attrs: rows of chars per cell ('#' solid, '.' walkable, 'D' door,
        'w' water, 'c' counter); pri: rows of '1'/'0' (BG1 priority: '1' =
        over sprites, e.g. tree canopies). ground: optional canvas drawn on
        BG2 instead (for opaque pictures that need no overlay ground)."""
        cw, ch = canvas.w // 16, canvas.h // 16
        amap = {'#': SOLID, '.': 0, 'D': DOOR, 'w': SOLID | WATER, 'c': SOLID | COUNTER, 'e': ENCOUNT}
        names = []
        for cy in range(ch):
            for cx in range(cw):
                a = amap[attrs[cy][cx]] if attrs else SOLID
                p = (pri[cy][cx] == '1') if pri else False
                cell = canvas.sub(cx * 16, cy * 16, 16, 16)
                nm = f'{name}_{cx}_{cy}'
                if ground is not None:
                    lo = self._entries(ground.sub(cx * 16, cy * 16, 16, 16))
                else:
                    lo = [0, 0, 0, 0]
                up = self._entries(cell, p) if any(v % 16 for row in cell.px for v in row) else [0, 0, 0, 0]
                self.metatiles[nm] = [lo, up, a]
                if ground is None:
                    self.bases[nm] = base
                self.order.append((nm, cell, None))
                names.append(nm)
        self.pictures[name] = [cw, ch]
        return names

    def cycle(self, pal, first, count, period):
        """Rotate colours first..first+count-1 of sub-palette pal by one step
        every `period` frames (water shimmer, foam, flames, lamps)."""
        self.cycles.append((pal, first, count, period))

    def add_anim(self, name, frames, period, attr=0, upper=None, upper_pri=False, base=None):
        """Metatile whose lower layer cycles through `frames` (16x16 canvases)
        every `period` frames. Its 4 tiles are unique (never shared), so the
        engine can rewrite them in VRAM."""
        first = len(self.chr) // 32
        entries = []
        chrs = []
        for f, cv in enumerate(frames):
            data = bytearray()
            for ty in range(2):
                for tx in range(2):
                    px = [cv.px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)]
                    pal, local = gfx.split_palette(px, 4)
                    data += gfx.encode_tile(local, 4)
                    if f == 0:
                        idx = len(self.chr) // 32
                        self.chr += gfx.encode_tile(local, 4)
                        self.lookup[('anim', idx)] = idx
                        entries.append(idx | (pal << 10))
            chrs.append(bytes(data))
        up = self._entries(upper, True if upper_pri else False) if upper is not None else [0, 0, 0, 0]
        self.metatiles[name] = [entries, up, attr]
        if base:
            self.bases[name] = base
        self.order.append((name, frames[0], upper))
        self.anims.append((first, chrs, period))
        return name

    def add_terrain(self, name, quadrants, attr=0, upper=False, pri=False, base='grass'):
        """quadrants: dict case -> 16x16 canvas whose 4 quadrants are the TL/TR/BL/BR
        pieces for that case. upper=True: the pieces go on BG1 (transparent
        where the terrain ends) over the ground of the surrounding cells
        (`base` when nothing surrounds them); pri = BG1 priority (over sprites)."""
        t = {'attr': attr}
        for case in quadrants:
            t[case] = self._entries(quadrants[case], pri if upper else False)
        if upper:
            t['upper'] = True
            t['base'] = base
        self.terrains[name] = t
        # also expose the interior as a plain metatile
        if upper:
            self.metatiles[name] = [[0, 0, 0, 0], t['full'], attr]
            self.bases[name] = base
        else:
            self.metatiles[name] = [t['full'], [0, 0, 0, 0], attr]
        self.order.append((name, quadrants['full'], None))
        for case in quadrants:
            if case != 'full':
                self.order.append((f'{name}:{case}', quadrants[case], None))

    def build(self, outdir):
        ntiles = len(self.chr) // 32
        if ntiles > 1024:
            raise ValueError(f'{self.name}: {ntiles} tiles > 1024')
        pal = bytearray()
        for i in range(1, 8):
            cols = self.palettes.get(i, [(0, 0, 0)] * 16)
            if getattr(self, 'night', False) and i not in getattr(self, 'night_keep', ()):
                nf = self.night if callable(self.night) else night_colour
                cols = [nf(c) for c in cols]
            pal += gfx.palette_bytes(cols)
        os.makedirs(outdir, exist_ok=True)
        base = os.path.join(outdir, f'ts_{self.name}')
        open(base + '.chr', 'wb').write(self.chr)
        open(base + '.pal', 'wb').write(pal)
        anim = bytearray()
        for (first, frames, period) in self.anims:
            anim += bytes([len(frames), period]) + first.to_bytes(2, 'little') + (len(frames[0])).to_bytes(2, 'little')
        open(base + '.anim', 'wb').write(b''.join(f for (_, frs, _) in self.anims for f in frs))
        self.anim_header = (len(self.anims), [(len(frs), period, first, len(frs[0])) for (first, frs, period) in self.anims],
                            [(p, f, c, per) for (p, f, c, per) in self.cycles])
        json.dump({'metatiles': self.metatiles, 'terrains': self.terrains, 'bases': self.bases,
                   'pictures': self.pictures, 'shadows': getattr(self, 'shadows', {}),
                   'canon': getattr(self, 'canon', {}), 'patterns': getattr(self, 'patterns', {})},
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


def template_quadrants(tpl, inner=None):
    """Cut auto-tile pieces from a 48x48 template picture: a 3x3-cell blob of
    the terrain whose ring cells show its edges and corners (the centre cell is
    the plain interior). inner: optional 32x32 picture of the terrain with a
    one-cell notch at its top-left (cell (0,0) empty), used for concave
    corners; without it they are cut from the interior."""
    out = {}
    for case in CASES:
        c = Canvas(16, 16)
        for qy in range(2):
            for qx in range(2):
                if case == 'full':
                    cx, cy = 1, 1
                elif case == 'hedge':
                    cx, cy = 1, (0 if qy == 0 else 2)
                elif case == 'vedge':
                    cx, cy = (0 if qx == 0 else 2), 1
                elif case == 'outer':
                    cx, cy = (0 if qx == 0 else 2), (0 if qy == 0 else 2)
                else:
                    cx = cy = None
                if cx is not None:
                    piece = tpl.sub(cx * 16 + qx * 8, cy * 16 + qy * 8, 8, 8)
                elif inner is not None:
                    # concave corner pointing at quadrant (qx, qy): the notch is
                    # at the template's top-left; flip it into place
                    src = inner
                    if qx == 1:
                        src = src.flip_h()
                    if qy == 1:
                        src = src.flip_v()
                    # the quadrant of cell (1,1) touching the notch corner
                    piece = src.sub(16 if qx == 0 else 8, 16 if qy == 0 else 8, 8, 8)
                else:
                    piece = tpl.sub(16 + qx * 8, 16 + qy * 8, 8, 8)
                c.blit(piece, qx * 8, qy * 8, transparent=False)
        out[case] = c
    return out


def terrain_quadrants(inner_tex, outer_tex, edge_col=None, edge2_col=None, depth=3, radius=5):
    """Generate the 5 case canvases for an auto-tiling terrain.

    inner_tex/outer_tex: 16x16 canvases (terrain texture, surrounding texture).
    The boundary is drawn `depth` pixels in from the cell edge with an edge colour
    line (edge_col) and an optional second line (edge2_col) inside it.
    Quadrant layout inside each returned 16x16 canvas: TL, TR, BL, BR pieces,
    each built for its own corner orientation."""
    out = {}
    for case in CASES + DIAG_CASES:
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
    if case == 'dh':      # slanted: from (0, depth) at the cell edge to the centre
        b = depth + (8 - depth) * (lx + 0.5) / 8.0
        return (ly + 0.5 - b) * 0.85
    if case == 'dv':
        b = depth + (8 - depth) * (ly + 0.5) / 8.0
        return (lx + 0.5 - b) * 0.85
    if case == 'dout':
        return (lx + ly + 1 - 16) * 0.7
    if case == 'dinner':
        return (lx + ly + 1 - depth) * 0.7
    if case == 'inner':   # concave notch at the very corner
        r = depth + 0.0
        dist = math.hypot(lx + 0.5, ly + 0.5)
        return dist - r - 0.5
    raise ValueError(case)
