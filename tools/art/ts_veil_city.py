"""Veil, the island city of scholars, painted whole (city redraw, Dec 14; replaces the old cell kit).

The map `veil` (48x46 cells) is painted at pixel level in true colour by `paint()` with the kit in
vc_kit.py, then cut into cells: plain ground and roof cells repeat (their textures are periodic in
world coordinates), the rest are unique. tools/maps/ch4.py `veil()` lays the grid from
build/gfx/veil_city.json and adds the people, doors, signs and warps.

Key light: late-afternoon sea light from the upper left (docs/ART_STYLE.md): north roof bands and
west hips lit, east hips and south slopes in half shade, cast shadows down-right. Area key colours:
warm parchment plaster and honey marble, brass, blue slate; clay pantiles and green copper mark the
older quarters.

Districts (west/east are not mirrors):
  north   the Academy: a portico with the studded gate under the gilded dome, a west wing of tall
          arched windows, and on the east the Archivist's walled garden (Solenne's garden door).
  square  the Lantern Square: big random-ashlar flags, a ring of setts round the fountain, the
          processional way of pale slabs from the gate to the Great Bridge. West: Ottoline Vey's
          statue in a lime grove with benches; the Lamplighter's Rest and its lane (well, washing
          line, tables). East: the book market (three awnings) and the bookbinders' row; a stair
          down to the towpath.
  canal   the Little Canal, dry: cracked mud, the last puddles, a rowing boat on its keel, the lock
          (canalman's beat), a wooden footbridge west, the Great Bridge, an iron footbridge east.
  south   terraces of different heights and roofs (mansard, gable with a cross gable, a balconied
          house), a garden, the Sea Lane with steps, the copper-roofed Tide Guild hall with a
          cupola; a washing line across the lane.
  quay    the sea wall with its tide line, the fish quay with a derrick and nets, steps down to the
          dry sea bed: stranded boats, jetty piles.

Ambient animation (4 tile animations): fountain jets, washing on the lines, pigeons on the square,
chimney smoke. Colour cycle: lamp flames.
"""

import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from vc_kit import Scene, col, RGB, shade, to_tileset  # noqa: E402
from tileset import Tileset, SOLID, DOOR, COUNTER  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CW, CH = 48, 46
INK = RGB['ink'][0]


# ---------------------------------------------------------------------------
# periodic textures (arrays (h, w, 3), sampled at world position)
# ---------------------------------------------------------------------------
def tex_from_idx(ramp, idx):
    r = RGB[ramp]
    a = np.zeros(idx.shape + (3,), np.uint8)
    for i, c in enumerate(r):
        a[idx == i] = c
    return a


FLAG_LAYOUT = ((0, 0, 16, 16), (16, 0, 16, 8), (16, 8, 8, 8), (24, 8, 8, 8),
               (0, 16, 8, 16), (8, 16, 16, 8), (8, 24, 16, 8), (24, 16, 8, 16))
SLAB_LAYOUT = ((0, 0, 32, 10), (0, 10, 14, 12), (14, 10, 18, 12), (0, 22, 32, 10))


def flags_tex(seed=3, w=32, h=32, lo=4, hi=5, layout=FLAG_LAYOUT):
    """Square-cut flags in a 32-px pattern of big and small stones (the square; the processional way
    uses long slabs). Each stone has its own tone, a lit top-left lip and a joint one step darker on its
    lower right: stones, not bricks."""
    rnd = random.Random(seed)
    idx = np.full((h, w), lo - 1, np.int32)
    for (x, y, sw, sh) in layout:
        tone = rnd.choice((lo, lo, hi, hi, hi)) if hi > lo else lo
        idx[y:y + sh - 1, x:x + sw - 1] = tone
        idx[y, x:x + sw - 2] = min(7, tone + 1)
        idx[y:y + sh - 2, x] = min(7, tone + 1) if tone == lo else tone
        for _ in range(sw * sh // 90):                       # a few worn pits
            idx[y + rnd.randrange(2, sh - 2), x + rnd.randrange(2, sw - 2)] = tone - 1
    return tex_from_idx('sett', idx)


def setts_tex(seed=5, w=16, h=16, lo=4):
    """Small square setts (streets, lanes): 4-px rows of 4-5 px stones, two close tones, a lit corner."""
    rnd = random.Random(seed)
    idx = np.full((h, w), lo - 1, np.int32)
    for r in range(h // 4):
        x = (r % 2) * 2
        while x < w + 6:
            ww = rnd.choice((4, 5, 5))
            tone = rnd.choice((lo, lo, lo + 1))
            for yy in range(r * 4, r * 4 + 3):
                for k in range(ww - 1):
                    idx[yy, (x + k) % w] = tone
            idx[r * 4, (x) % w] = tone + 1
            idx[r * 4, (x + 1) % w] = tone + 1
            x += ww
    return tex_from_idx('sett', idx)


def slabs_tex(seed=7, w=32, h=32):
    """The processional way: long pale slabs, 32x10/12 px, a fine lit edge."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 5, np.int32)
    y = 0
    for ch_ in (11, 10, 11):
        off = rnd.randrange(0, 16)
        for yy in range(y, y + ch_):
            idx[yy, :] = rnd.choice((6, 6, 7)) if yy == y else idx[yy, :]
        tone = rnd.choice((6, 6, 5))
        idx[y + 1:y + ch_ - 1, :] = tone
        idx[y, :] = 7
        idx[y + ch_ - 1, :] = 4
        for x in (off, (off + 16) % w):
            idx[y:y + ch_, x] = 4
            idx[y + 1:y + ch_ - 1, (x + 1) % w] = 7
        for _ in range(10):
            idx[y + rnd.randrange(1, ch_ - 1), rnd.randrange(w)] = tone - 1
        y += ch_
    return tex_from_idx('sett', idx)


def granite_tex(seed=11, w=32, h=32):
    """Quay granite: big grey blocks 32x16 with chisel speckle."""
    rnd = random.Random(seed)
    idx = np.full((h, w), 1, np.int32)
    for r in range(2):
        off = r * 16 + rnd.randrange(4)
        for b in range(2):
            x0 = (off + b * 16) % w
            tone = rnd.choice((2, 3, 3))
            for yy in range(r * 16, r * 16 + 15):
                for k in range(15):
                    idx[yy, (x0 + k) % w] = tone
            for k in range(15):
                idx[r * 16, (x0 + k) % w] = tone + 1
            for yy in range(r * 16, r * 16 + 15):
                idx[yy, (x0 + 14) % w] = tone - 1
            for _ in range(20):
                yy, k = r * 16 + rnd.randrange(1, 15), rnd.randrange(14)
                idx[yy, (x0 + k) % w] = tone + rnd.choice((-1, 1))
    return tex_from_idx('ston', idx)


def mud_tex(seed=13, w=32, h=32):
    """Dried mud: Voronoi plates with dark crack lines, lit plate edges top-left."""
    rnd = random.Random(seed)
    pts = [(rnd.uniform(0, w), rnd.uniform(0, h)) for _ in range(9)]
    yy, xx = np.mgrid[0:h, 0:w]
    d = []
    for (px_, py_) in pts:
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                d.append(np.hypot(xx - px_ - ox, yy - py_ - oy))
    d = np.stack(d)
    srt = np.sort(d, axis=0)
    gap = srt[1] - srt[0]
    near = np.argmin(d, axis=0) % len(pts)
    tone = np.array([rnd.choice((2, 3, 3)) for _ in pts])[near]     # close tones: cracks, not a pelt
    idx = tone.copy()
    idx[gap < 1.1] = 1
    sh = np.roll(np.roll(gap < 1.1, 1, 0), 1, 1)
    idx[(gap >= 1.1) & sh] = np.maximum(tone[(gap >= 1.1) & sh] - 1, 1)
    hi_ = np.roll(np.roll(gap < 1.1, -1, 0), -1, 1)
    idx[(gap >= 1.1) & hi_ & (tone < 4)] = tone[(gap >= 1.1) & hi_ & (tone < 4)] + 1
    return tex_from_idx('mud', idx)


def grass_tex(seed=17, w=32, h=32):
    rnd = random.Random(seed)
    idx = np.full((h, w), 3, np.int32)
    for _ in range(70):
        x, y = rnd.randrange(w), rnd.randrange(h)
        t = rnd.choice((2, 2, 4, 4, 5))
        idx[y, x] = t
        idx[(y + 1) % h, x] = 2 if t >= 4 else 1
        if t == 5:
            idx[(y - 1) % h, x] = 4
    return tex_from_idx('grass', idx)


def roof_idx(mat, w, h, seed):
    """Material index texture (ramp steps) for a roof surface, period (h, w)."""
    rnd = random.Random(seed)
    idx = np.zeros((h, w), np.int32)
    if mat == 'slate':                     # 4-px courses of 8-px slates, staggered, one tone each
        for r in range(h // 4):
            off = (r % 2) * 4
            for s in range(w // 8 + 1):
                t = rnd.choice((3, 3, 3, 2, 4)) if rnd.random() > 0.04 else 4
                for k in range(8):
                    x = (off + s * 8 + k) % w
                    idx[r * 4:r * 4 + 3, x] = t
                    idx[r * 4 + 3, x] = 1
                idx[r * 4:r * 4 + 3, (off + s * 8 + 7) % w] = t - 1
                idx[r * 4, (off + s * 8 + 1) % w] = t + 1
    elif mat == 'clay':                    # pantiles: 8-px wide rolls (lit left, shade right), 8-px courses
        for r in range(h // 8):
            off = (r % 2) * 0
            tones = [rnd.choice((3, 3, 2, 4)) for _ in range(2)]
            for s in range(w // 8):
                t = tones[s % 2]
                for k in range(8):
                    x = (off + s * 8 + k) % w
                    v = t + (1 if k in (1, 2) else 0) - (1 if k in (5, 6) else 0) - (2 if k == 7 else 0)
                    idx[r * 8:r * 8 + 7, x] = v
                    idx[r * 8 + 7, x] = max(0, t - 2)
                idx[r * 8, (s * 8 + 2) % w] = t + 1
    elif mat == 'copper':                  # standing seams every 8 px, patina mottling
        for x in range(w):
            for y in range(h):
                k = x % 8
                idx[y, x] = 3 if k == 0 else 1 if k == 7 else 2
        for _ in range(w * h // 18):
            x, y = rnd.randrange(w), rnd.randrange(h)
            if x % 8 not in (0, 7):
                idx[y, x] = rnd.choice((1, 3, 3))
    elif mat == 'lead':                    # flat lead with rolls every 16 px
        idx[:] = 3
        for x in range(0, w, 16):
            idx[:, x] = 4
            idx[:, (x + 1) % w] = 2
        for _ in range(w * h // 24):
            idx[rnd.randrange(h), rnd.randrange(w)] = rnd.choice((2, 4))
    return np.clip(idx, 0, 5 if mat == 'slate' else 4)


MAT_RAMP = {'slate': 'slate', 'clay': 'clay', 'copper': 'copp', 'lead': 'slate'}
WALL_RAMP = {'cream': 'plas', 'ochre': 'ochr', 'rose': 'rose', 'marble': 'plas'}


def wall_idx(w, h, seed, base=4):
    rnd = random.Random(seed)
    idx = np.full((h, w), base, np.int32)
    for _ in range(w * h // 14):
        idx[rnd.randrange(h), rnd.randrange(w)] = base + rnd.choice((-1, 1, 1))
    return idx


def wall_col(wall, i):
    """Wall colours: cream/marble use the plaster ramp; ochre and rose are short ramps that borrow the
    plaster ramp's ends for deep shade and lit lips."""
    if wall in ('cream', 'marble'):
        return col('plas', i)
    r = RGB[WALL_RAMP[wall]]
    # map plaster steps 0..6 onto: 0,1 plaster darks, 2..5 own ramp, 6 plaster light
    if i <= 1:
        return col('plas', i)
    if i >= 6:
        return col('plas', 6)
    return r[i - 2]


# ---------------------------------------------------------------------------
# the painter
# ---------------------------------------------------------------------------
class Veil(Scene):
    def __init__(self):
        super().__init__(CW, CH)
        self.rnd = random.Random(1867)
        self.tex = {
            'flags': flags_tex(3), 'setts': setts_tex(5), 'slabs': flags_tex(7, lo=5, hi=6, layout=SLAB_LAYOUT), 'granite': granite_tex(11),
            'mud': mud_tex(13), 'grass': grass_tex(17), 'ring': setts_tex(23, lo=3),
            'lane': setts_tex(29, lo=4),
        }
        self.roof_tex = {m: roof_idx(m, 32, 16, 31 + i) for i, m in enumerate(('slate', 'clay', 'copper', 'lead'))}
        self.wall_tex = wall_idx(16, 16, 41)
        self.solid_px = np.zeros((self.h, self.w), bool)   # for shadows
        self.chimneys = []                                 # smoke animation spots

    # ---- ground ----
    def ground(self, cx, cy, cw, ch, kind, mask=None):
        self.fill_tex(cx * 16, cy * 16, cw * 16, ch * 16, self.tex[kind], mask)

    def ground_px(self, x, y, w, h, kind):
        self.fill_tex(x, y, w, h, self.tex[kind])

    # ---- buildings ----
    def roof(self, x0, y0, w, h, mat, form='gable', ridge=6, hip=None, seed=0, moss=0.0, patches=0):
        """A roof over pixel rect (x0, y0, w, h): north band above the ridge (lit), the ridge cap, the
        south slope darkening toward the eave, hips at the ends (west lit, east shaded) or barge boards
        (gable), and the eave lip with its gutter."""
        ramp = MAT_RAMP[mat]
        tex = self.roof_tex[mat]
        top_n = 5 if mat != 'slate' else 5
        ry = y0 + ridge
        ybot = y0 + h - 4                      # eave lip starts here
        hip = hip if hip is not None else (min(20, w // 4) if form == 'hip' else 0)
        rnd = random.Random(seed)
        moss, patches = 0, 0
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if not (0 <= x < self.w and 0 <= y < self.h):
                    continue
                t = int(tex[y % tex.shape[0], x % tex.shape[1]])
                plane = 'S'
                if y < ry:
                    plane = 'N'
                if hip:
                    dx_w, dx_e = x - x0, x0 + w - 1 - x
                    lim = hip * (ybot - y) / max(1, ybot - ry) if y >= ry else hip * (y - y0) / max(1, ry - y0)
                    if dx_w < lim:
                        plane = 'W'
                    elif dx_e < lim:
                        plane = 'E'
                if plane == 'N':
                    v = t + 1
                elif plane == 'W':
                    v = t + 1
                elif plane == 'E':
                    v = t - 1
                else:
                    v = t + (1 if y - ry < 7 else 0) - (1 if ybot - y <= 4 else 0)
                c = col(ramp, v)
                if mat == 'slate' and plane == 'N' and moss and rnd.random() < moss and t > 1:
                    c = col('grass', 2)
                self.px(x, y, c)
        # hip lines and ridge
        if hip:
            for y in range(y0, ybot):
                lw = int(round((ybot - y) * hip / max(1, ybot - ry))) if y >= ry else int(round(hip * (y - y0) / max(1, ry - y0)))
                self.px(x0 + lw, y, col(ramp, 5 if ramp == 'slate' else 4))
                self.px(x0 + w - 1 - lw, y, col(ramp, 1))
        rx0, rx1 = x0 + hip, x0 + w - hip
        for x in range(rx0, rx1):
            self.px(x, ry - 1, col(ramp, 5 if ramp == 'slate' else 4))
            self.px(x, ry, col(ramp, 4 if ramp == 'slate' else 3))
            self.px(x, ry + 1, col(ramp, 1))
            if mat == 'clay' and (x - rx0) % 6 == 0:
                self.px(x, ry - 1, col(ramp, 2))
        if form == 'gable':                       # barge boards: lit west verge, shaded east
            for y in range(y0, ybot):
                self.px(x0, y, col(ramp, 1))
                self.px(x0 + 1, y, col(ramp, 5 if ramp == 'slate' else 4))
                self.px(x0 + w - 1, y, col(ramp, 0))
                self.px(x0 + w - 2, y, col(ramp, 1))
        # replaced slates / tiles: a few patches of another tone
        for _ in range(patches):
            px_, py_ = rnd.randrange(x0 + hip + 4, x0 + w - hip - 8), rnd.randrange(ry + 3, ybot - 4)
            for k in range(rnd.choice((4, 6, 8))):
                self.px(px_ + k, py_, col(ramp, 4 if ramp == 'slate' else 2))
                self.px(px_ + k, py_ + 1, col(ramp, 4 if ramp == 'slate' else 2))
        # eave: lip (lit), fascia, gutter shadow
        for x in range(x0, x0 + w):
            self.px(x, ybot, col(ramp, 5 if ramp == 'slate' else 4))
            self.px(x, ybot + 1, col(ramp, 2))
            self.px(x, ybot + 2, col('iron', 1))
            self.px(x, ybot + 3, col('iron', 0))

    def face(self, x0, y0, w, h, wall='cream', seed=0, plinth=6, string=None, quoins=True):
        """A south wall face (pixel rect): eave shadow at the top, mottled plaster, a string course,
        a stone plinth with a lit top, quoins at the corners."""
        tex = self.wall_tex
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                t = int(tex[y % tex.shape[0], x % tex.shape[1]])
                dy = y - y0
                if dy < 3:
                    t = 2 + dy // 2
                self.px(x, y, wall_col(wall, t))
        if string:
            for x in range(x0, x0 + w):
                self.px(x, y0 + string, wall_col(wall, 6))
                self.px(x, y0 + string + 1, wall_col(wall, 3))
        if plinth:
            for y in range(y0 + h - plinth, y0 + h):
                for x in range(x0, x0 + w):
                    t = int(self.tex['granite'][y % 32, x % 32][0] > 120)
                    self.px(x, y, col('ston', 2 + t) if y > y0 + h - plinth else col('ston', 4))
            for x in range(x0, x0 + w):
                self.px(x, y0 + h - 1, col('ston', 1))
        if quoins:
            for y in range(y0 + 3, y0 + h - plinth, 8):
                for k in range(6):
                    for (xx, ww_) in ((x0, 4 if (y // 6) % 2 else 6), (x0 + w - (4 if (y // 6) % 2 else 6), 4 if (y // 6) % 2 else 6)):
                        pass
                ww_ = 5 if ((y - y0) // 8) % 2 else 7
                for yy in range(y, min(y + 7, y0 + h - plinth)):
                    for k in range(ww_):
                        self.px(x0 + k, yy, wall_col(wall, 5))
                        self.px(x0 + w - 1 - k, yy, wall_col(wall, 4))
                    self.px(x0 + ww_, yy, wall_col(wall, 3))
        for y in range(y0, y0 + h):              # corner edges: lit west, dark east
            self.px(x0, y, wall_col(wall, 6))
            self.px(x0 + w - 1, y, wall_col(wall, 1))

    def building(self, cx, cy, cw, rr, fr, mat='slate', wall='cream', form='gable', seed=0,
                 ridge=6, string=None, moss=0.0, patches=2, plinth=6, quoins=True, shadow=True):
        """A building with its top-left cell at (cx, cy): rr roof rows, fr face rows. Returns the pixel
        y of the face top. All its cells are solid."""
        x0, y0, w = cx * 16, cy * 16, cw * 16
        ridge = 6
        self.roof(x0, y0, w, rr * 16, mat, form, ridge=ridge, seed=seed, moss=moss, patches=patches)
        fy = y0 + rr * 16
        self.face(x0, fy, w, fr * 16, wall, seed, string=string, plinth=plinth, quoins=quoins)
        self.cells_attr(cx, cy, cw, rr + fr, SOLID)
        if shadow:
            self.cast(x0, y0, w, (rr + fr) * 16)
        self.solid_px[y0:y0 + (rr + fr) * 16, x0:x0 + w] = True
        return fy

    def cast(self, x0, y0, w, h, dx=8, dy=4):
        """Cast shadow of a block down-right: a band east of it with a 45-degree top, and a contact
        band along its foot."""
        m = np.zeros((self.h, self.w), bool)
        for y in range(y0 + 6, min(self.h, y0 + h + dy)):
            for x in range(x0 + w, min(self.w, x0 + w + dx)):
                if y - (y0 + 6) >= x - (x0 + w):
                    m[y, x] = True
        m[y0 + h:min(self.h, y0 + h + dy), x0 + 3:min(self.w, x0 + w)] = True
        for k in range(dy):                       # foot band tapers at its west end
            m[y0 + h + k, x0 + 3:x0 + 3 + k] = False
        self.add_shadow(m, 1)
        m2 = np.zeros_like(m)
        m2[y0 + h:min(self.h, y0 + h + 2), x0 + 2:min(self.w, x0 + w + 1)] = True
        self.add_shadow(m2, 2)

    # ---- roof furniture ----
    def chimney(self, *a, **k):
        m, self.mode = self.mode, 'mid'
        try:
            return self._chimney_impl(*a, **k)
        finally:
            self.mode = m

    def _chimney_impl(self, x, y, mat='brick', smoke=False, tall=14):
        """A chimney stack standing on a roof, base at pixel (x, y + tall)."""
        ramp = 'clay' if mat == 'brick' else 'ston'
        for yy in range(y + 3, y + tall):
            for xx in range(x, x + 9):
                v = 2 + (1 if xx < x + 3 else 0) - (1 if xx > x + 6 else 0)
                if mat == 'brick' and (yy - y) % 4 == 0:
                    v -= 1
                self.px(xx, yy, col(ramp, v))
        for xx in range(x - 1, x + 10):             # cap
            self.px(xx, y + 1, col(ramp, 4))
            self.px(xx, y + 2, col(ramp, 3))
            self.px(xx, y + 3, col(ramp, 1))
        for (px_, w_) in ((x + 1, 3), (x + 5, 3)):   # pots
            self.rect(px_, y - 2, w_, 3, col('clay', 2))
            self.px(px_, y - 2, col('clay', 4))
            self.rect(px_, y - 2, w_, 1, col('clay', 1)) if False else None
            self.px(px_ + 1, y - 2, INK)
        for k in range(1, 6):                       # its shadow on the roof, down-right
            for yy in range(y + 4 + k, y + tall + k):
                if (x + 8 + k + yy) % 2 == 0:
                    self.px(x + 8 + k, yy, col('slate', 1))
        if smoke:
            self.chimneys.append((x + 4, y - 2))

    def dormer(self, *a, **k):
        m, self.mode = self.mode, 'mid'
        try:
            return self._dormer_impl(*a, **k)
        finally:
            self.mode = m

    def _dormer_impl(self, x, y, mat='slate', lit=False, wall='cream'):
        """A dormer window, 12x13 px, standing on the slope with its own little gable."""
        ramp = MAT_RAMP[mat]
        for k in range(6):                             # gable roof
            for xx in range(x + 6 - k - 1, x + 6 + k + 1):
                self.px(xx, y + k, col(ramp, 4 if xx < x + 6 else 2))
        self.rect(x + 1, y + 6, 10, 7, wall_col(wall, 5))
        self.rect(x + 3, y + 7, 6, 5, col('litw', 1) if lit else col('glas', 1))
        self.px(x + 3, y + 7, col('litw', 2) if lit else col('glas', 2))
        self.rect(x + 5, y + 7, 1, 5, wall_col(wall, 4))
        self.rect(x + 1, y + 12, 10, 1, wall_col(wall, 2))
        self.px(x + 10, y + 6, wall_col(wall, 2))
        for yy in range(y + 3, y + 14):                 # shadow right (dithered)
            for xx in (x + 12, x + 13):
                if (xx + yy) % 2 == 0:
                    self.px(xx, yy, col('slate', 1))

    def skylight(self, *a, **k):
        m, self.mode = self.mode, 'mid'
        try:
            return self._skylight_impl(*a, **k)
        finally:
            self.mode = m

    def _skylight_impl(self, x, y):
        self.rect(x, y, 8, 6, col('iron', 1))
        self.rect(x + 1, y + 1, 6, 4, col('glas', 1))
        self.px(x + 1, y + 1, col('glas', 2))

    # ---- face features (x, y = top-left of a 16-px column on the face; h = face height) ----
    def window(self, *a, **k):
        m, self.mode = self.mode, 'mid'
        try:
            return self._window_impl(*a, **k)
        finally:
            self.mode = m

    def _window_impl(self, x, y, h=14, glass='dark', shutters=None, sill=True, box=None, arch=False, w=10, wall='cream'):
        wall = 'cream'                           # frames and sills are stone on every wall, so windows
        x = x // 16 * 16                         # share tiles; on the cell grid, at one of two heights,
        y = round((y - 6) / 16) * 16 + 6         # so windows repeat as whole tiles
        h = 12 if h <= 13 else 16
        gx = x + (16 - w) // 2
        frame = wall_col(wall, 6)
        self.rect(gx - 1, y - 1, w + 2, h + 2, frame)
        g0, g1, g2 = (col('litw', 0), col('litw', 1), col('litw', 2)) if glass == 'lit' else (col('glas', 0), col('glas', 1), col('glas', 2))
        self.rect(gx, y, w, h, g1)
        self.rect(gx, y, w, 2, g0)
        self.px(gx + 1, y + 2, g2)
        self.px(gx + 2, y + 3, g2)
        self.rect(gx + w // 2, y, 1, h, frame)            # mullion
        self.rect(gx, y + h // 2, w, 1, frame)            # transom
        if arch:
            for k in range(3):
                self.rect(gx + k, y - 3 + k, w - 2 * k, 1, frame)
                if k:
                    self.rect(gx + k, y - 3 + k + 1, w - 2 * k, 1, g0)
        if shutters:
            ramp = shutters
            for sx in (gx - 4, gx + w + 1):
                self.rect(sx, y, 3, h, col(ramp, 1))
                for yy in range(y + 1, y + h, 2):
                    self.px(sx + 1, yy, col(ramp, 2))
                self.px(sx + 2, y, col(ramp, 0))
        if sill:
            self.rect(gx - 2, y + h + 1, w + 4, 1, wall_col(wall, 6))
            self.rect(gx - 2, y + h + 2, w + 4, 1, wall_col(wall, 2))
        if box:
            self.rect(gx - 1, y + h - 2, w + 2, 4, col('wood', 2))
            self.rect(gx - 1, y + h - 2, w + 2, 1, col('wood', 3))
            rnd = random.Random(x * 7 + y)
            for k in range(w + 2):
                if rnd.random() < 0.8:
                    self.px(gx - 1 + k, y + h - 3, col('grass', rnd.choice((2, 3, 4))))
                if rnd.random() < 0.45:
                    self.px(gx - 1 + k, y + h - 4, col('flow', box if isinstance(box, int) else rnd.choice((0, 1, 2))))

    def door(self, *a, **k):
        m, self.mode = self.mode, 'mid'
        try:
            return self._door_impl(*a, **k)
        finally:
            self.mode = m

    def _door_impl(self, x, y, h, colour='wood', w=10, fan=True, step=True, wall='cream', arch=False):
        x = x // 16 * 16
        wall = 'cream'
        gx = x + (16 - w) // 2
        frame = wall_col(wall, 6)
        top = y + h - 24
        self.rect(gx - 2, top - 2, w + 4, 26, frame)
        self.rect(gx - 1, top - 1, w + 2, 25, wall_col(wall, 2))
        if fan:
            self.rect(gx, top, w, 4, col('glas', 1))
            self.px(gx + 1, top + 1, col('glas', 2))
            self.rect(gx + w // 2, top, 1, 4, frame)
            dt = top + 5
        else:
            dt = top
        ramp = colour
        self.rect(gx, dt, w, y + h - dt - (2 if step else 0), col(ramp, 1))
        self.rect(gx, dt, 1, y + h - dt, col(ramp, 2))
        for py in (dt + 2, dt + 9):                        # panels
            self.rect(gx + 2, py, w - 4, 5, col(ramp, 0))
            self.rect(gx + 2, py, w - 4, 1, col(ramp, 2))
        self.px(gx + w - 3, dt + 8, col('gold', 3))
        if step:
            self.rect(gx - 3, y + h - 2, w + 6, 2, col('ston', 3))
            self.rect(gx - 3, y + h - 2, w + 6, 1, col('ston', 4))

    def shopfront(self, *a, **k):
        m, self.mode = self.mode, 'mid'
        try:
            return self._shopfront_impl(*a, **k)
        finally:
            self.mode = m

    def _shopfront_impl(self, x, y, h, w=32, wall='cream', board='grn', goods='books', sign_col=None):
        """A shop window with a fascia board (scrawled gold letters) and goods behind the glass."""
        self.rect(x + 1, y + 1, w - 2, 7, col(board, 1))
        self.rect(x + 1, y + 1, w - 2, 1, col(board, 2))
        rnd = random.Random(x + y)
        for k in range(4, w - 4, 2):
            if rnd.random() < 0.7:
                self.px(x + k, y + 4 + rnd.choice((0, 1)), col('gold', 3))
        gy = y + 10
        gh = h - 12 - 6
        self.rect(x + 2, gy, w - 4, gh, col('glas', 1))
        self.rect(x + 2, gy, w - 4, 2, col('glas', 0))
        self.rect(x + 2, gy + gh, w - 4, 2, col(board, 1))
        for k in range(x + 4, x + w - 4):
            if goods == 'books':
                c = col(rnd.choice(('red', 'blu', 'grn', 'gold', 'wood')), rnd.choice((1, 2)))
                hh = rnd.choice((5, 6, 7))
                self.rect(k, gy + gh - hh, 1, hh, c)
            elif goods == 'jars':
                if (k - x) % 4 < 3:
                    self.rect(k, gy + gh - 5, 1, 5, col(rnd.choice(('litw', 'grn', 'blu')), 1))
        self.px(x + 3, gy + 2, col('glas', 2))
        self.px(x + 4, gy + 3, col('glas', 2))
        self.rect(x + w // 2, gy, 1, gh, col(board, 2))

    def awning(self, x, y, w, depth, colours=('red', 'plas'), over=True, scallop=True):
        """A striped awning sloping out from a face over the street (over layer: actors walk under)."""
        for yy in range(depth):
            for xx in range(w):
                stripe = (xx // 4) % 2
                c = col(colours[0], 2 if yy < 2 else 1) if stripe == 0 else (
                    col(colours[1], 6 if yy < 2 else 5) if colours[1] == 'plas' else col(colours[1], 2 if yy < 2 else 1))
                if yy == depth - 1 and scallop and xx % 4 in (0, 3):
                    continue
                self.px(x + xx, y + yy, c, over=over)
        for xx in range(w):
            if xx % 4 not in (0, 3):
                c = col(colours[0], 0) if (xx // 4) % 2 == 0 else (col('plas', 3) if colours[1] == 'plas' else col(colours[1], 0))
                self.px(x + xx, y + depth - 1, c, over=over)

    # ---- props on the ground ----
    def lamppost(self, cx, cy):
        """A street lamp standing in cell (cx, cy + 1): iron post, brass lantern (flame cycle) in the
        cell above, drawn over the actors."""
        x, y = cx * 16 + 7, cy * 16
        self.shadow_ellipse(x + 6, (cy + 1) * 16 + 14, 6, 2, 1)
        self._pending.append(('lamp', cx, cy))
        self.attr[cy + 1, cx] = SOLID

    def _draw_lamp(self, cx, cy):
        x, y = cx * 16 + 7, cy * 16
        base_y = (cy + 1) * 16 + 14
        for yy in range(y + 10, base_y):
            ov = yy < (cy + 1) * 16
            self.px(x, yy, col('iron', 2), over=ov)
            self.px(x + 1, yy, col('iron', 1), over=ov)
        self.rect(x - 2, base_y - 2, 6, 2, col('iron', 1))
        self.rect(x - 2, base_y - 2, 6, 1, col('iron', 2))
        # lantern
        self.rect(x - 3, y + 1, 8, 1, col('gold', 3), over=True)
        self.rect(x - 2, y + 2, 6, 7, col('gold', 1), over=True)
        self.rect(x - 1, y + 3, 4, 5, col('flam', 1), over=True)
        self.px(x, y + 4, col('flam', 2), over=True)
        self.px(x + 1, y + 6, col('flam', 0), over=True)
        self.rect(x - 2, y + 9, 6, 1, col('gold', 2), over=True)
        self.px(x, y, col('gold', 4), over=True)
        self.px(x - 2, y + 2, col('gold', 3), over=True)

    def tree(self, cx, cy, seed=0, kind='lime', r=19):
        """A lime tree: trunk in cell (cx, cy+2) (solid), canopy over the two cells above and the
        neighbours (over the actors), its shadow down-right."""
        ccx, ccy = cx * 16 + 8, cy * 16 + 14
        self.shadow_ellipse(ccx + 10, (cy + 2) * 16 + 12, r - 2, 7, 1)
        self.shadow_ellipse(ccx + 6, (cy + 2) * 16 + 14, 6, 2, 2)
        self._pending.append(('tree', cx, cy, seed, r))
        self.attr[cy + 2, cx] = SOLID

    def _draw_tree(self, cx, cy, seed, r):
        rnd = random.Random(seed)
        ccx, ccy = cx * 16 + 8, cy * 16 + 14
        tx = ccx
        for yy in range(ccy + 4, (cy + 2) * 16 + 14):
            for xx in range(tx - 2, tx + 3):
                c = col('wood', 3 if xx < tx else 1 if xx > tx else 2)
                self.px(xx, yy, c, over=yy < (cy + 2) * 16)
        self.px(tx - 3, (cy + 2) * 16 + 13, col('wood', 2))
        self.px(tx + 3, (cy + 2) * 16 + 13, col('wood', 1))
        # canopy: a dome of leaf clumps lit as a whole from the upper left, each clump with its own
        # lit cap and shaded underside
        oy = ccy - 9
        clumps = []
        for _ in range(30):
            a = rnd.uniform(0, 2 * math.pi)
            d = math.sqrt(rnd.uniform(0, 1)) * r * 0.62
            clumps.append((ccx + math.cos(a) * d, oy + math.sin(a) * d * 0.85, rnd.uniform(4.0, 6.5)))
        for k in range(14):                           # a ring of clumps: a round, scalloped outline
            a = 2 * math.pi * k / 14 + rnd.uniform(-0.12, 0.12)
            d = r * rnd.uniform(0.72, 0.8)
            clumps.append((ccx + math.cos(a) * d, oy + math.sin(a) * d * 0.85, rnd.uniform(4.5, 5.5)))
        val = {}
        for (qx, qy, qr) in sorted(clumps, key=lambda c: c[1] + c[0] * 0.2):
            for yy in range(int(qy - qr), int(qy + qr) + 1):
                for xx in range(int(qx - qr), int(qx + qr) + 1):
                    d = ((xx - qx) ** 2 + (yy - qy) ** 2) / (qr * qr)
                    if d <= 1:
                        lx = ((xx - qx) + (yy - qy) * 1.3) / qr           # local: lit cap upper left
                        g = ((xx - ccx) * 0.7 + (yy - oy) * 1.0) / r       # global: dome lit upper left
                        v = 3 + (1 if lx < -0.5 else 0) - (1 if lx > 0.45 else 0) - (1 if g > 0.2 else 0) \
                            - (1 if g > 0.6 else 0) + (1 if g < -0.35 else 0)
                        val[(xx, yy)] = max(1, min(5, v))
        for (xx, yy), v in val.items():
            self.px(xx, yy, col('grass', v), over=True)
        for (xx, yy) in list(val):                      # a dark rim on the shade side only
            for (ox, oy_) in ((1, 0), (0, 1), (1, 1)):
                if (xx + ox, yy + oy_) not in val:
                    self.px(xx + ox, yy + oy_, col('grass', 0), over=True)

    def put(self, kind, x, y, **kw):
        """Small props at pixel (x, y) (top-left), drawn on the base layer, with a shadow."""
        getattr(self, 'p_' + kind)(x, y, **kw)

    def p_barrel(self, x, y):
        x, y = x // 8 * 8, y // 8 * 8
        self.shadow_ellipse(x + 9, y + 13, 7, 3, 1)
        self._pending.append(('barrel', x, y))

    def _draw_barrel(self, x, y):
        for yy in range(y + 2, y + 14):
            for xx in range(x + 2, x + 13):
                k = xx - x - 2
                v = 3 if k < 3 else 2 if k < 7 else 1
                if yy in (y + 4, y + 11):
                    v = 0 if k > 7 else 1
                    self.px(xx, yy, col('iron', 2 if k < 4 else 1))
                    continue
                self.px(xx, yy, col('wood', v + 1))
        self.rect(x + 3, y + 1, 9, 2, col('wood', 3))
        self.rect(x + 4, y + 1, 7, 1, col('wood', 4))
        self.px(x + 2, y + 2, col('wood', 1)); self.px(x + 12, y + 2, col('wood', 1))
        self.rect(x + 3, y + 14, 9, 1, col('wood', 0))

    def p_crate(self, x, y, h=11):
        x, y = x // 8 * 8, y // 8 * 8
        self.shadow_ellipse(x + 9, y + 14, 8, 3, 1)
        self._pending.append(('crate', x, y, h))

    def _draw_crate(self, x, y, h):
        top = y + 15 - h
        self.rect(x + 1, top, 13, h, col('wood', 3))
        self.rect(x + 1, top, 13, 3, col('wood', 4))
        self.rect(x + 1, top + 3, 13, 1, col('wood', 1))
        for xx in (x + 1, x + 13):
            self.rect(xx, top + 3, 1, h - 3, col('wood', 1))
        self.line(x + 2, top + 4, x + 12, top + h - 1, col('wood', 2))
        self.rect(x + 1, top + h - 1, 13, 1, col('wood', 0))

    def line(self, x0, y0, x1, y1, c, over=False):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.px(int(round(x0 + (x1 - x0) * i / n)), int(round(y0 + (y1 - y0) * i / n)), c, over)

    def flush(self):
        """Draw the props whose shadows were registered: building shadows on the ground, prop shadows
        (dithered, mid layer), then the props on the mid layer."""
        self.apply_shadow()
        grass = set(RGB['grass']) | set(RGB['mud'])
        self.paint_pshadow(lambda c: col('grass', 0) if c in set(RGB['grass']) else col('mud', 0) if c in set(RGB['mud'])
                           else col('sett', 2))
        m, self.mode = self.mode, 'mid'
        for item in self._pending:
            getattr(self, '_draw_' + item[0])(*item[1:])
        self.mode = m
        self._pending = []


# ---------------------------------------------------------------------------
def paint():
    from veil_layout import layout
    v = Veil()
    v._pending = []
    layout(v)
    return v


# the painting is cut into two maps at the canal, each with its own tileset (1024 tiles, 512
# metatiles each): `veil` (the Academy, the Lantern Square and the north half of the canal) and
# `veil_quay` (the canal and its bridges again, Canal Street, the south quarter, the quay). The two
# rows of canal are in both, so the bridges carry you across without a seam.
WINDOWS = {'veil': (0, 23), 'veil_quay': (22, 46)}
QUAY_DY = WINDOWS['veil_quay'][0]          # veil_quay y = city y - QUAY_DY
_PAINT = {}


def painted():
    if 'v' not in _PAINT:
        _PAINT['v'] = paint()
    return _PAINT['v']


def build_veil(outdir=None, name='veil'):
    from vc_kit import sub_scene
    v = painted()
    ts = Tileset(name)
    pins = {7: [col('flam', 0), col('flam', 1), col('flam', 2)]}
    sub = sub_scene(v, *WINDOWS[name])
    grid, pals = to_tileset(sub, ts, 'vc', pins=pins)
    # lamp flames: rotate the three flame colours (palette 7, colours 1-3)
    ts.cycle(7, 1, 3, 9)
    ts.add('void', _blank(), attr=SOLID)
    try:
        from PIL import Image
        Image.fromarray(ts.shown).save(os.path.join(ROOT, 'build', f'room_{name}_snes.png'))
    except Exception:
        pass
    if outdir:
        ts.build(outdir)
        json.dump({'grid': grid}, open(os.path.join(outdir, f'{name}_city.json'), 'w'))
    ts.grid = grid
    return ts


def _blank():
    from pixel import Canvas
    c = Canvas(16, 16)
    c.px = [[1 * 16 + 1] * 16 for _ in range(16)]
    return c


def preview(path=None):
    from PIL import Image
    v = painted()
    img = v.base.copy()
    img[v.midm] = v.mid[v.midm]
    img[v.ovm] = v.over[v.ovm]
    path = path or os.path.join(ROOT, 'build', 'room_veil_city.png')
    Image.fromarray(img).save(path)
    # cell grid with solid cells marked
    dbg = img.copy()
    for cy in range(CH):
        for cx in range(CW):
            if v.attr[cy, cx] & SOLID:
                dbg[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = (dbg[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] * 0.6 + np.array([120, 0, 0]) * 0.4).astype(np.uint8)
            if v.attr[cy, cx] & DOOR:
                dbg[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = (dbg[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] * 0.6 + np.array([0, 120, 0]) * 0.4).astype(np.uint8)
    dbg[::16, :] = dbg[::16, :] // 2
    dbg[:, ::16] = dbg[:, ::16] // 2
    Image.fromarray(dbg).save(path.replace('.png', '_dbg.png'))
    return v


if __name__ == '__main__':
    import time
    t = time.time()
    if len(sys.argv) > 1 and sys.argv[1] == 'build':
        for nm in WINDOWS:
            build_veil(os.path.join(ROOT, 'build', 'gfx'), nm)
    else:
        preview()
    print(f'{time.time() - t:.1f}s')


def add_anim(v, name, cells, nframes, period, draw):
    """An over-layer animation on `cells`: draw(f) paints frame f with v.px(..., over=True). Frame 0
    stays in v.over (it is what the cells show when built)."""
    base_over, base_m = v.over.copy(), v.ovm.copy()
    frames = []
    for f in range(nframes):
        v.over, v.ovm = base_over.copy(), base_m.copy()
        for (cx, cy) in cells:
            v.over[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = 0
            v.ovm[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = False
        draw(f)
        keep = np.zeros_like(v.ovm)
        for (cx, cy) in cells:
            keep[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = True
        frames.append((v.over.copy(), v.ovm & keep))
    v.over, v.ovm = base_over, base_m
    for (cx, cy) in cells:                       # frame 0 into the static layer
        sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
        v.over[sl] = frames[0][0][sl]
        v.ovm[sl] = frames[0][1][sl]
    v.anims.append((name, list(cells), frames, period))
