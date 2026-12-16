"""Port Gallow's town, painted whole (Gallow redraw, Dec 15; replaces the old port cell kit above the
harbour wall). Same method as Veil (ts_veil_city.py / vc_kit.py): the town is painted in true colour on
three layers (base ground, mid props, over the actors), cut into 16x16 cells and deduped, and the
palettes are packed automatically. The plan is in tools/art/gallow_layout.py.

The painting covers the town and the quay down to the harbour wall (map `gallow`, 48x28: rows 26-27 are
the top of the dry harbour, out of reach). The harbour floor itself (the Merrow, the Gristle, the
launch and its `slide` scene) stays on the old `port` tileset as its own map, `gallow_harbour`
(tools/maps/ch2.py); the two meet at the harbour stairs.

Key light: grey salt-haze late morning from the upper left (docs/ART_STYLE.md). Area key colour:
granite grey (STYLE_GUIDE 2). Materials: granite setts and quay flags, whitewash over tarred plinths,
tarred weatherboard on the net lofts and the smokehouse, red brick on the bonded store and the
chandlery, granite ashlar on the harbourmaster's tower; slate and pantile roofs.
"""

import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import vc_kit  # noqa: E402
from vc_kit import Scene, col, RGB, shade, to_tileset, q15, hx  # noqa: E402
from tileset import Tileset, SOLID, DOOR, COUNTER  # noqa: E402
import ts_veil_city as TV  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CW, CH = 48, 26
INK = RGB['ink'][0]


def add_ramp(name, hexes):
    """Register a Gallow ramp with the kit (col/shade see it; nothing else changes)."""
    vc_kit.RAMPS[name] = hexes
    rgb = [q15(hx(c)) for c in hexes]
    vc_kit.RGB[name] = rgb
    for i, c in enumerate(rgb):
        vc_kit.STEP.setdefault(c, (name, i))


# Ramps share colours on purpose (as Veil's do): whitewash greys are granite greys, tar's darkest is
# granite's darkest, so an 8x8 tile that mixes them still fits one 15-colour palette.
# granite: cool blue-grey, shadows toward violet, lights toward warm (style guide 2)
GRAN = ['#1e1a24', '#363441', '#4a4954', '#5f5f69', '#77787e', '#919391', '#adaea6', '#cfccc2']
add_ramp('gran', GRAN)
# whitewash: a cool white that goes granite-grey in shade
add_ramp('lime', [GRAN[2], GRAN[3], GRAN[5], GRAN[6], GRAN[7], '#e6e2d6', '#f4f0e4'])
# tarred timber: near-black brown, a warm lit edge
# early-art r4: the square's setts warm, the quay's flags cool, so the ground stops being one grey
add_ramp('wset', ['#2e2624', '#463a34', '#5e4e44', '#786454', '#927c66', '#ac967c', '#c8b498'])
add_ramp('qgr', ['#1c1e24', '#2e3138', '#41454e', '#555a63', '#6b707a', '#858a92', '#a0a5aa', '#c2c6c8'])
add_ramp('gtar', [GRAN[0], '#2c2428', '#3c3234', '#4e4040', '#66544c'])
# the harbour mud (the port tileset's mud, so the two maps meet in one colour)
add_ramp('hmud', ['#2c2428', '#4a3e30', '#6c5c46', '#887656', '#a28e6a'])
add_ramp('yard', ['#3e342e', '#54483e', '#6c5e50', '#857664', '#9e8e78'])
# weed and the tide stain on granite
add_ramp('weed', ['#232c24', '#34402e', '#4a5a3a'])


def tex_from_idx(ramp, idx):
    r = RGB[ramp]
    idx = np.clip(idx, 0, len(r) - 1)
    a = np.zeros(idx.shape + (3,), np.uint8)
    for i, c in enumerate(r):
        a[idx == i] = c
    return a


# ---------------------------------------------------------------------------
# periodic ground textures (granite, not Veil's warm sandstone)
# ---------------------------------------------------------------------------
QUAY_LAYOUT = ((0, 0, 20, 12), (20, 0, 12, 12), (0, 12, 12, 10), (12, 12, 20, 10), (0, 22, 16, 10),
               (16, 22, 16, 10))


def flags_tex(seed, ramp='gran', lo=4, hi=5, layout=QUAY_LAYOUT, pits=1.0):
    """Big quay flags in a 32-px pattern: each stone its own tone, a lit top-left lip, a joint one step
    darker; a few worn pits."""
    rnd = random.Random(seed)
    idx = np.full((32, 32), lo - 1, np.int32)
    for (x, y, sw, sh) in layout:
        tone = rnd.choice((lo, lo, hi, hi, hi)) if hi > lo else lo
        idx[y:y + sh - 1, x:x + sw - 1] = tone
        idx[y, x:x + sw - 2] = tone + 1
        idx[y:y + sh - 2, x] = tone + 1 if tone == lo else tone
        for _ in range(int(sw * sh // 70 * pits)):
            idx[y + rnd.randrange(2, sh - 2), x + rnd.randrange(2, sw - 2)] = tone - 1
    return tex_from_idx(ramp, idx)


def ashlar_layout(seed, w=64, h=64, rows=(12, 10, 11, 10, 12, 9), wmin=10, wmax=24):
    """A random-ashlar stone layout with period (w, h): courses of uneven height, stones of uneven
    width, joints staggered (no straight joint runs through two courses)."""
    rnd = random.Random(seed)
    out, y, last = [], 0, set()
    rows = list(rows)
    assert sum(rows) == h
    for rh in rows:
        for _ in range(50):
            x0 = rnd.randrange(0, w)
            cuts, x = [], 0
            while x < w:
                sw = rnd.randrange(wmin, wmax + 1)
                if w - (x + sw) < wmin:
                    sw = w - x
                cuts.append((x, sw))
                x += sw
            joints = {(x0 + a) % w for a, _ in cuts}
            if not any(min(abs(j - k), w - abs(j - k)) < 4 for j in joints for k in last):
                break
        last = joints
        for a, sw in cuts:
            out.append(((x0 + a) % w, y, sw, rh))
        y += rh
    return out


def flags_tex_w(seed, ramp='gran', lo=4, hi=5, w=64, h=64, pits=1.0, **kw):
    """flags_tex on a wrapped random-ashlar layout (stones may wrap round the period)."""
    rnd = random.Random(seed)
    idx = np.full((h, w), lo - 1, np.int32)
    for (x, y, sw, sh) in ashlar_layout(seed, w, h, **kw):
        tone = rnd.choice((lo, lo, hi, hi, hi))
        xs = [(x + k) % w for k in range(sw - 1)]
        for yy in range(y, y + sh - 1):
            idx[yy, xs] = tone
        idx[y, xs[:-1]] = tone + 1
        idx[y:y + sh - 2, x] = tone + 1 if tone == lo else tone
        for _ in range(int(sw * sh // 70 * pits)):
            idx[y + rnd.randrange(2, sh - 2), (x + rnd.randrange(2, sw - 2)) % w] = tone - 1
    return tex_from_idx(ramp, idx)


def wsetts_tex(seed, w=32, h=32):
    """The market square's setts (early-art r4: not a brick bond): small squarish stones in staggered
    courses of 4 px, each its own tone, lit top-left, dark bottom edge, joints dark; warm granite."""
    # early-art r5: about 30% less contrast (tones 3-4 only, a one-step lit corner, a shade edge on
    # every other stone, joints a step lighter), so the square reads as one surface, not a busy tile
    rnd = random.Random(seed)
    idx = np.full((h, w), 2, np.int32)
    for r in range(h // 4):
        x = rnd.randrange(5) if r % 2 else 0
        x0 = x
        n = 0
        while x < x0 + w:
            sw = rnd.choice((4, 5, 5, 6))
            if x0 + w - (x + sw) < 4:
                sw = x0 + w - x
            tone = rnd.choice((3, 3, 4, 4, 4))
            for yy in range(r * 4, r * 4 + 3):
                for k in range(sw - 1):
                    idx[yy, (x + k) % w] = tone
            idx[r * 4, x % w] = tone + 1
            if n % 2:
                for k in range(1, sw - 1):
                    idx[r * 4 + 2, (x + k) % w] = tone - 1
            x += sw
            n += 1
    return tex_from_idx('wset', idx)


def slabs_tex(seed, w=32, h=32, lo=3):
    """Quay flags laid as random slabs (guillotine-cut, no running courses): cool granite."""
    rnd = random.Random(seed)
    idx = np.full((h, w), lo - 1, np.int32)
    rects = []

    def cut(x, y, sw, sh, depth):
        if depth > 3 or (sw <= 18 and sh <= 14):
            rects.append((x, y, sw, sh))
            return
        if sw >= sh * 1.2 or (sw > 18 and rnd.random() < 0.5):
            k = rnd.randrange(8, sw - 7)
            cut(x, y, k, sh, depth + 1); cut(x + k, y, sw - k, sh, depth + 1)
        else:
            k = rnd.randrange(6, sh - 5)
            cut(x, y, sw, k, depth + 1); cut(x, y + k, sw, sh - k, depth + 1)
    cut(rnd.randrange(w), rnd.randrange(h), w, h, 0)
    for (x, y, sw, sh) in rects:
        tone = rnd.choice((lo, lo + 1, lo + 1))
        for yy in range(sh - 1):
            for xx in range(sw - 1):
                idx[(y + yy) % h, (x + xx) % w] = tone
        for xx in range(sw - 2):
            idx[y % h, (x + xx) % w] = tone + 1
        for _ in range(sw * sh // 90):
            idx[(y + rnd.randrange(1, max(2, sh - 2))) % h, (x + rnd.randrange(1, max(2, sw - 2))) % w] = tone - 1
        for _ in range(sw * sh // 22):                 # granite fleck (early-art r5: the slabs read flat)
            idx[(y + rnd.randrange(1, max(2, sh - 2))) % h, (x + rnd.randrange(1, max(2, sw - 2))) % w] = \
                tone + 2 if rnd.random() < 0.45 else tone - 1
    return tex_from_idx('qgr', idx)


def setts_tex(seed, ramp='gran', lo=4, w=16, h=16, row=5):
    """Granite setts: rows of 5-px stones in two close tones, a lit corner, joints one step down."""
    rnd = random.Random(seed)
    idx = np.full((h, w), lo - 1, np.int32)
    for r in range(h // row + 1):
        x = (r % 2) * 3
        while x < w + 8:
            ww = rnd.choice((5, 6, 6, 7))
            tone = rnd.choice((lo, lo, lo + 1))
            for yy in range(r * row, min(h, r * row + row - 1)):
                for k in range(ww - 1):
                    idx[yy, (x + k) % w] = tone
            if r * row < h:
                idx[r * row, x % w] = tone + 1
                idx[r * row, (x + 1) % w] = tone + 1
            x += ww
    return tex_from_idx(ramp, idx)


def cobble_tex(seed, lo=4, w=32, h=32):
    """Round cobbles of the high street: 6-8 px pebbles, each lit top-left and dark bottom-right."""
    rnd = random.Random(seed)
    idx = np.full((h, w), lo - 1, np.int32)
    pts = []
    for r in range(0, h, 6):
        x = rnd.randrange(4)
        while x < w:
            pts.append((x + rnd.uniform(0, 1.5), r + rnd.uniform(0, 1.5), rnd.uniform(2.6, 3.4), rnd.choice((lo, lo, lo, lo + 1))))
            x += rnd.choice((6, 7, 7, 8))
    yy, xx = np.mgrid[0:h, 0:w]
    for (px_, py_, r, t) in pts:
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                d = ((xx - px_ - ox) ** 2 + (yy - py_ - oy) ** 2) / (r * r)
                m = d <= 1
                lit = ((xx - px_ - ox) + (yy - py_ - oy)) < -r * 0.6
                dk = ((xx - px_ - ox) + (yy - py_ - oy)) > r * 0.9
                idx[m] = t
                idx[m & lit] = t + 1
                idx[m & dk] = lo - 1
    return tex_from_idx('gran', idx)


def earth_tex(seed, w=32, h=32):
    """Packed earth of the yards: a quiet base with pebbles and a few dark pits."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 2, np.int32)
    for _ in range(90):
        x, y = rnd.randrange(w), rnd.randrange(h)
        t = rnd.choice((1, 3, 3, 3, 4))
        idx[y, x] = t
        if t >= 3:
            idx[(y + 1) % h, x] = 1
    for _ in range(10):                        # a few gravel pebbles in granite
        x, y = rnd.randrange(w), rnd.randrange(h)
        idx[y, x] = 7
    a = tex_from_idx('hmud', np.where(idx == 7, 2, idx))
    for y in range(h):
        for x in range(w):
            if idx[y, x] == 7:
                a[y, x] = col('gran', 5)
    return a


def hmud_tex(seed, w=32, h=32):
    """Harbour mud: soft value noise in the port tileset's mud colours, wet specks."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 2, np.int32)
    for _ in range(36):
        x, y, r = rnd.randrange(w), rnd.randrange(h), rnd.choice((2, 3, 4))
        t = rnd.choice((1, 3, 3))
        for yy in range(y - r, y + r):
            for xx in range(x - r * 2, x + r * 2):
                if ((xx - x) / (2 * r)) ** 2 + ((yy - y) / r) ** 2 <= 1:
                    idx[yy % h, xx % w] = t
    for _ in range(16):
        x, y = rnd.randrange(w), rnd.randrange(h)
        idx[y, x] = 4
        idx[y, (x + 1) % w] = 4
    return tex_from_idx('hmud', idx)


def grass_tex(seed, w=32, h=32):
    rnd = random.Random(seed)
    idx = np.full((h, w), 2, np.int32)
    for _ in range(80):
        x, y = rnd.randrange(w), rnd.randrange(h)
        t = rnd.choice((1, 3, 3, 4))
        idx[y, x] = t
        idx[(y + 1) % h, x] = 1 if t >= 3 else 0
    return tex_from_idx('grass', idx)


def lime_idx(seed, w=32, h=16):
    rnd = random.Random(seed)
    idx = np.full((h, w), 5, np.int32)
    for _ in range(w * h // 9):
        idx[rnd.randrange(h), rnd.randrange(w)] = rnd.choice((4, 4, 6))
    return idx


CUSTOM_WALLS = ('lime', 'brick', 'gtar', 'ashlar')


# ---------------------------------------------------------------------------
# the painter: Veil's kit (roofs, windows, doors, lamps, trees, flush) with Gallow's walls and ground
# ---------------------------------------------------------------------------
class Gallow(TV.Veil):
    def __init__(self):
        Scene.__init__(self, CW, CH)
        self.rnd = random.Random(1815)
        self.tex = {
            'street': wsetts_tex(5), 'setts': wsetts_tex(5),     # r5: one sett paving, no cobble patches
            'setts_lit': setts_tex(7, lo=5),
            'setts_dk': setts_tex(9, lo=3),
            'flags': slabs_tex(11),
            'pave': flags_tex(15, lo=5, hi=6, layout=((0, 0, 16, 10), (16, 0, 16, 10), (0, 10, 32, 6),
                                                       (0, 16, 12, 16), (12, 16, 20, 16))),
            'earth': earth_tex(17), 'grass': grass_tex(19), 'hmud': hmud_tex(21),
            'granite': TV.granite_tex(23),
        }
        self.roof_tex = {m: TV.roof_idx(m, 32, 16, 31 + i) for i, m in enumerate(('slate', 'clay', 'copper', 'lead'))}
        self.wall_tex = TV.wall_idx(16, 16, 41)
        self.lime_tex = lime_idx(43, w=16)
        self.solid_px = np.zeros((self.h, self.w), bool)
        self.chimneys = []
        self._pending = []

    # ---- walls ----
    def face(self, x0, y0, w, h, wall='cream', seed=0, plinth=6, string=None, quoins=True):
        if wall not in CUSTOM_WALLS:
            return super().face(x0, y0, w, h, wall, seed, plinth=plinth, string=string, quoins=quoins)
        rnd = random.Random(seed * 7 + 3)
        tones = {}
        for y in range(y0, y0 + h):
            dy = y - y0
            for x in range(x0, x0 + w):
                if wall == 'lime':
                    t = int(self.lime_tex[y % 16, x % 16])
                    if dy < 3:
                        t = 2 + dy
                    c = col('lime', t)
                elif wall == 'brick':
                    row = y // 4
                    off = (row % 2) * 4
                    if y % 4 == 3 or (x + off) % 8 == 7:
                        c = col('lime', 2) if dy >= 3 else col('clay', 0)
                    else:
                        k = ((row % 4) * 5 + ((x + off) // 8 % 4) * 3) % 7
                        t = 2 if k < 4 else 1 if k < 6 else 3
                        if (y % 4 == 0) and t < 3:
                            t += 1
                        if dy < 3:
                            t = max(0, t - 2)
                        c = col('clay', t)
                elif wall == 'gtar':                     # 8-px weatherboards, world-periodic (32 px)
                    k = y % 8
                    t = 2 if (y // 8) % 2 else 3
                    if k == 0:
                        t += 1
                    elif k >= 6:
                        t = 0 if k == 7 else 1
                    if (x + (y // 8) * 12) % 32 == 0 and k not in (0, 7):
                        t = 0
                    if dy < 3:
                        t = 1
                    c = col('gtar', t)
                else:                                   # ashlar: 16x8 granite blocks, world-periodic
                    course = y // 8
                    off = (course % 2) * 8
                    blk = ((x + off) // 16) % 2
                    t = 4 + ((course + blk * 3) % 4 == 1)
                    if y % 8 == 7 or (x + off) % 16 == 15:
                        t = 2
                    elif y % 8 == 0:
                        t += 1
                    if dy < 3:
                        t = 2
                    c = col('gran', t)
                self.px(x, y, c)
        if plinth:
            for y in range(y0 + h - plinth, y0 + h):
                for x in range(x0, x0 + w):
                    if wall == 'lime':                # the fishing-town black tar plinth
                        t = 3 if y == y0 + h - plinth else 1 if (x + y) % 11 else 2
                        c = col('gtar', t)
                    else:
                        t = int(self.tex['granite'][y % 32, x % 32][0] > 120)
                        c = col('gran', 4 + t) if y > y0 + h - plinth else col('gran', 6)
                    self.px(x, y, c)
            for x in range(x0, x0 + w):
                self.px(x, y0 + h - 1, col('gran', 1))
        lit, dark = {'lime': (col('lime', 6), col('lime', 2)), 'brick': (col('clay', 4), col('clay', 0)),
                     'gtar': (col('gtar', 4), col('gtar', 0)), 'ashlar': (col('gran', 6), col('gran', 2))}[wall]
        if quoins and wall in ('brick', 'lime'):       # granite quoins at the corners
            for y in range(y0 + 3, y0 + h - plinth, 8):
                ww = 5 if ((y - y0) // 8) % 2 else 8
                for yy in range(y, min(y + 7, y0 + h - plinth)):
                    for k in range(ww):
                        self.px(x0 + k, yy, col('gran', 6 if k < 2 else 5))
                        self.px(x0 + w - 1 - k, yy, col('gran', 4))
                    self.px(x0 + ww, yy, col('gran', 2))
                    self.px(x0 + w - 1 - ww, yy, col('gran', 2))
        for y in range(y0, y0 + h):
            self.px(x0, y, lit)
            self.px(x0 + w - 1, y, dark)

    # ---- ground ----
    def flush(self):
        self.apply_shadow()

        # one flat shadow colour per kind of ground (not per pixel under it): a prop's tiles, shadow
        # included, are then the same wherever it stands on that ground, so repeats cost nothing
        flat = {}
        for r, k in (('grass', 1), ('hmud', 1), ('weed', 0)):
            for c in RGB[r]:
                flat[c] = col(r, k)

        def dark(c):
            return flat.get(c, col('gran', 2))
        self.paint_pshadow(dark)
        m, self.mode = self.mode, 'mid'
        for item in self._pending:
            getattr(self, '_draw_' + item[0])(*item[1:])
        self.mode = m
        self._pending = []


# ---------------------------------------------------------------------------
MAX_COLOURS = 48
ALLOWED = ('gran', 'wset', 'qgr', 'lime', 'gtar', 'slate', 'clay', 'wood', 'grass', 'hmud', 'glas', 'gold', 'flam', 'red',
           'blu', 'grn', 'ochr', 'weed')


def quantize(v):
    """Snap every painted colour to Gallow's own ramps (Veil's helpers paint in plaster, sandstone and
    puddle blues; here those become whitewash, granite and glass), so the packer has fewer colours."""
    allowed = sorted({c for r in ALLOWED for c in RGB[r]} - {RGB['grass'][0], RGB['grass'][5]})
    cache = {}

    cache[RGB['grass'][0]] = RGB['grass'][1]          # leaves keep to four greens
    cache[RGB['grass'][5]] = RGB['grass'][4]

    def near(c):
        if c not in cache:
            cache[c] = min(allowed, key=lambda q: vc_kit._d2(c, q))
        return cache[c]

    def snap(arr, mask=None):
        flat = arr.reshape(-1, 3)
        cols, inv = np.unique(flat, axis=0, return_inverse=True)
        lut = np.array([near(tuple(int(t) for t in c)) for c in cols], np.uint8)
        out = lut[inv.reshape(-1)].reshape(arr.shape)
        if mask is not None:
            out[~mask] = arr[~mask]
        arr[...] = out
    snap(v.base)
    snap(v.mid, v.midm)
    snap(v.over, v.ovm)
    for (_, _, frames, _) in v.anims:
        for (a, m) in frames:
            snap(a, m)
    # then merge the least-used colours into their nearest neighbours until MAX_COLOURS are left (the
    # packer has 7 x 15 slots, but an 8x8 tile must find all its colours in one palette)
    import collections
    use = collections.Counter()
    layers = [(v.base, None), (v.mid, v.midm), (v.over, v.ovm)]
    for arr, m in layers:
        flat = arr.reshape(-1, 3) if m is None else arr[m]
        cs, n = np.unique(flat, axis=0, return_counts=True)
        for c, k in zip(cs, n):
            use[tuple(int(t) for t in c)] += int(k)
    keep = set(RGB['flam']) | set(RGB['grass'][1:5])
    remap = {}
    while len(use) > MAX_COLOURS:
        c = min((c for c in use if c not in keep), key=lambda c: use[c])
        # never into the cycled lamp colours: lit window glass merged into them and flashed (playtest p03)
        to = min((q for q in use if q != c and q not in RGB['flam']), key=lambda q: vc_kit._d2(c, q))
        use[to] += use.pop(c)
        for k_, t_ in list(remap.items()):
            if t_ == c:
                remap[k_] = to
        remap[c] = to
    if remap:
        def apply(arr, m=None):
            for c, t_ in remap.items():
                hit = np.all(arr == np.array(c, np.uint8), axis=-1)
                if m is not None:
                    hit &= m
                arr[hit] = t_
        apply(v.base)
        apply(v.mid, v.midm)
        apply(v.over, v.ovm)
        for (_, _, frames, _) in v.anims:
            for (a, m) in frames:
                apply(a, m)


def paint():
    from gallow_layout import layout
    v = Gallow()
    layout(v)
    quantize(v)
    return v


_PAINT = {}


def painted():
    if 'v' not in _PAINT:
        _PAINT['v'] = paint()
    return _PAINT['v']


def _blank():
    from pixel import Canvas
    c = Canvas(16, 16)
    c.px = [[1 * 16 + 1] * 16 for _ in range(16)]
    return c


def build_gallow(outdir=None, name='gallow'):
    v = painted()
    ts = Tileset(name)
    pins = {7: [col('flam', 0), col('flam', 1), col('flam', 2)],
            6: [col('grass', 1), col('grass', 2), col('grass', 3), col('grass', 4)]}   # leaves in one palette
    grid, pals = to_tileset(v, ts, 'gt', pins=pins)
    ts.cycle(7, 1, 3, 9)                    # lamp flames
    ts.add('void', _blank(), attr=SOLID)
    try:
        from PIL import Image
        os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
        Image.fromarray(ts.shown).save(os.path.join(ROOT, 'build', f'room_{name}_snes.png'))
    except Exception:
        pass
    if outdir:
        ts.build(outdir)
        json.dump({'grid': grid}, open(os.path.join(outdir, f'{name}_city.json'), 'w'))
    ts.grid = grid
    return ts


def preview(path=None):
    from PIL import Image
    v = painted()
    img = v.base.copy()
    img[v.midm] = v.mid[v.midm]
    img[v.ovm] = v.over[v.ovm]
    path = path or os.path.join(ROOT, 'build', 'room_gallow_town.png')
    Image.fromarray(img).save(path)
    dbg = img.copy()
    for cy in range(CH):
        for cx in range(CW):
            sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
            if v.attr[cy, cx] & DOOR:
                dbg[sl] = (dbg[sl] * 0.6 + np.array([0, 120, 0]) * 0.4).astype(np.uint8)
            elif v.attr[cy, cx] & SOLID:
                dbg[sl] = (dbg[sl] * 0.6 + np.array([120, 0, 0]) * 0.4).astype(np.uint8)
    dbg[::16, :] = dbg[::16, :] // 2
    dbg[:, ::16] = dbg[:, ::16] // 2
    Image.fromarray(dbg).save(path.replace('.png', '_dbg.png'))
    return v


if __name__ == '__main__':
    import time
    t = time.time()
    if len(sys.argv) > 1 and sys.argv[1] == 'build':
        build_gallow(os.path.join(ROOT, 'build', 'gfx'))
    else:
        preview()
    print(f'{time.time() - t:.1f}s')
