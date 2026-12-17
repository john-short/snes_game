"""Hand-composed (pixel-by-pixel) battle pictures for bosses that need more
character than the sculpt renderer gives. Each function returns
(Canvas of local colour indices 1-15, palette list of 16 RGB tuples).

Pictures face right, toward the party.
"""

import math
import random

from pixel import Canvas, hexcol
import artkit as K


class _Off(Canvas):
    """Canvas drawn with a coordinate offset (so a composition can be nudged)."""
    def __init__(self, w, h, ox, oy):
        super().__init__(w, h)
        self.ox, self.oy = ox, oy

    def get(self, x, y):
        return super().get(int(x) + self.ox, int(y) + self.oy)

    def set(self, x, y, col):
        super().set(int(x) + self.ox, int(y) + self.oy, col)

    def plain(self):
        c = Canvas(self.w, self.h)
        c.px = [row[:] for row in self.px]
        return c


def _pal(cols):
    return [(0, 0, 0)] + [hexcol(c) for c in cols] + [(0, 0, 0)] * (15 - len(cols))


def _shade_blob(c, cx, cy, rx, ry, ramp, light=(-0.65, -0.75), rot=0.0, mask=None, rim=None):
    """Lit ellipse: ramp dark -> light, ordered dither between steps.
    rim: colour for a thin reflected-light rim on the side away from the light."""
    ca, sa = math.cos(rot), math.sin(rot)
    lx, ly = light
    n = len(ramp)
    for y in range(int(cy - ry - rx) - 1, int(cy + ry + rx) + 2):
        for x in range(int(cx - rx - ry) - 1, int(cx + rx + ry) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            d = u * u + v * v
            if d > 1 or (mask and not mask(x, y)):
                continue
            z = math.sqrt(max(0.0, 1 - d))
            nx, ny = u, v
            lum = max(0.0, (-(nx * lx + ny * ly) + z * 0.6) / 1.6) + 0.12
            if rim is not None and d > 0.78 and (nx * lx + ny * ly) > 0.25:
                c.set(x, y, rim)
                continue
            t = min(0.999, lum) * (n - 1)
            b = int(t)
            i = b + (1 if (t - b) > K.bayer(x, y) else 0)
            c.set(x, y, ramp[min(n - 1, i)])


def hermit_king():
    """The Hermit King: a rowboat-sized hermit crab in a whelk shell crusted
    with a green bottle, a brass bell and a cracked lantern. One huge crusher
    claw, a smaller picker, eyestalks, four jointed walking legs."""
    pal = _pal(['#140a10',                                  # 1 outline
                '#3e2430', '#6a3c40', '#9a6450', '#c89468', '#ecc898',   # 2-6 whelk shell
                '#5e1418', '#9a2c22', '#d0542e', '#f08a52',            # 7-10 crab red
                '#f4e0b4',                                            # 11 cream (belly, teeth, lip)
                '#8a8a86',                                            # 12 barnacle grey
                '#1e5a3e', '#62bc7a',                                  # 13-14 bottle green
                '#e8b23c'])                                           # 15 brass / lantern glow
    OUT, SH, CR, CRM, CRL, CRH, CREAM, BARN, BG1, BG2, BRASS = 1, [2, 3, 4, 5, 6], 7, 8, 9, 10, 11, 12, 13, 14, 15
    RED = [7, 8, 9, 10]
    W_, H_ = 132, 100
    c = _Off(W_, H_, 6, 6)

    # ---- walking legs behind (left pair darker) ----
    def leg(pts, wid, ramp):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for k in range(n + 1):
                t = k / n
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                w = wid * (1 - 0.35 * t)
                _shade_blob(c, x, y, w, w, ramp)
        for (x, y) in pts[1:-1]:                    # joint lines
            c.set(int(x) - 1, int(y), OUT); c.set(int(x), int(y), OUT); c.set(int(x) + 1, int(y), OUT)
    leg([(66, 70), (58, 80), (52, 90)], 3.2, [CR, CR, CRM])
    leg([(74, 72), (70, 82), (66, 91)], 3.4, [CR, CRM, CRM])
    leg([(82, 72), (88, 81), (90, 91)], 3.6, RED[:3])
    leg([(90, 70), (99, 78), (104, 90)], 3.6, RED[:3])

    # ---- the whelk: body whorl, then a spire of smaller whorls to the upper left ----
    def whorl_mask(x, y):
        return True
    _shade_blob(c, 46, 54, 37, 30, SH, rot=-0.35)
    spire = [(26, 28, 21, 15, -0.6), (14, 14, 13, 9, -0.7), (7, 6, 7, 5, -0.75), (3, 2, 3.5, 2.5, -0.8)]
    for (x, y, rx, ry, rot) in spire:
        _shade_blob(c, x, y, rx, ry, SH, rot=rot)
    # sutures between whorls: dark curves along the lower edge of each upper whorl
    for (x, y, rx, ry, rot) in spire:
        ca, sa = math.cos(rot), math.sin(rot)
        for k in range(60):
            a = math.pi * (0.05 + 0.9 * k / 59)
            u, v = math.cos(a) * rx, math.sin(a) * ry
            px, py = x + u * ca - v * sa, y + u * sa + v * ca
            c.set(int(px), int(py), OUT)
            c.set(int(px), int(py) + 1, SH[0])
    # spiral ribs (axial growth lines) on the body whorl
    for k in range(9):
        a0 = -2.4 + k * 0.38
        for t in range(26):
            r = 0.45 + t / 60
            px = 46 + math.cos(a0 + t * 0.03) * 37 * r
            py = 54 + math.sin(a0 + t * 0.03) * 30 * r
            if c.get(int(px), int(py)) in SH[1:4]:
                c.set(int(px), int(py), SH[c.get(int(px), int(py)) - 3] if c.get(int(px), int(py)) > 3 else SH[0])
    # knobs along the shoulder of the body whorl
    for k in range(6):
        a = -2.7 + k * 0.42
        kx, ky = 46 + math.cos(a) * 31, 54 + math.sin(a) * 25
        _shade_blob(c, kx, ky, 3.2, 2.6, SH[1:])

    # ---- encrusted junk ----
    # green bottle, stuck neck-first into the spire
    for t in range(20):
        x, y = 22 + t * 0.8, 44 - t * 0.55
        w = 3.6 if t < 13 else 1.6
        _shade_blob(c, x, y, w, w * 0.9, [BG1, BG1, BG2])
    c.set(26, 39, CREAM); c.set(27, 39, CREAM); c.set(28, 38, CREAM); c.set(31, 36, BG2)   # specular streak
    c.set(38, 33, BRASS); c.set(39, 33, BRASS)                                               # cork
    # brass bell on the shoulder
    for y in range(18, 31):
        hw = 3 + (y - 18) * 0.42
        for x in range(int(54 - hw), int(54 + hw) + 1):
            col = BRASS if x < 54 - hw * 0.2 else (SH[3] if x < 54 + hw * 0.5 else SH[2])
            c.set(x, y, col)
    for x in range(48, 61):
        c.set(x, 31, OUT)
    c.set(54, 32, SH[2]); c.set(54, 33, OUT)                                                 # clapper
    c.set(51, 21, CREAM); c.set(51, 22, CREAM)
    c.rect(53, 15, 3, 3, SH[1]); c.set(54, 16, OUT)                                          # loop
    # cracked lantern wedged in the lower whorl, still glowing
    c.rect(17, 60, 13, 17, OUT)
    c.rect(18, 61, 11, 15, SH[0])
    c.rect(19, 63, 9, 11, BRASS); c.rect(21, 65, 5, 7, CREAM)
    c.line(20, 64, 26, 72, SH[1]); c.line(23, 66, 27, 63, SH[1])                            # crack
    c.hline(17, 59, 13, SH[2]); c.hline(19, 57, 9, SH[1]); c.rect(22, 54, 3, 3, SH[1]); c.set(23, 55, OUT)
    c.hline(17, 77, 13, SH[1])
    # barnacles
    r = random.Random(4)
    for (bx, by) in ((10, 22), (34, 20), (40, 72), (60, 40), (12, 40), (46, 82), (32, 58), (64, 26), (8, 30),
                     (52, 66), (38, 48)):
        for _ in range(3):
            x, y = bx + r.randrange(-3, 4), by + r.randrange(-2, 3)
            if c.get(x, y):
                c.set(x, y, BARN); c.set(x + 1, y, BARN); c.set(x, y + 1, OUT); c.set(x + 1, y - 1, CREAM)

    # ---- aperture: the opening where the crab emerges ----
    _shade_blob(c, 74, 60, 14, 20, [OUT, OUT, SH[0]], rot=0.25)
    for k in range(50):                       # glossy cream lip
        a = -1.2 + k * 0.07
        x, y = 74 + math.cos(a) * 14, 60 + math.sin(a) * 20
        c.set(int(x), int(y), CREAM if k % 7 else SH[4])
        c.set(int(x) + 1, int(y), SH[3])

    # ---- crab body, eyestalks ----
    _shade_blob(c, 80, 58, 13, 11, RED)                 # carapace front
    for x in range(70, 92, 3):                          # segment plates
        c.set(x, 60, CR); c.set(x + 1, 61, CR)
    for (sx, sy, tx, ty) in ((79, 49, 76, 30), (86, 50, 91, 31)):
        n = 22
        for k in range(n + 1):
            t = k / n
            x, y = sx + (tx - sx) * t, sy + (ty - sy) * t
            _shade_blob(c, x, y, 1.7, 1.7, [CR, CRM, CRL])
        _shade_blob(c, tx, ty - 2, 3.6, 3.4, [OUT, CR, CR])
        c.set(int(tx) + 1, int(ty) - 3, CREAM); c.set(int(tx), int(ty) - 3, CREAM)     # catchlight
        c.set(int(tx) - 1, int(ty) - 1, OUT)
    # antennae sweeping toward the party
    c.line(83, 50, 110, 30, CRM); c.line(84, 51, 112, 38, CR)
    # mouthparts
    for x in range(84, 92, 2):
        c.set(x, 64, CREAM); c.set(x, 65, CR)

    # ---- the small picker claw (low) ----
    for k in range(10):
        _shade_blob(c, 82 + k, 70 + k * 0.3, 2.6, 2.4, RED[:3])
    _shade_blob(c, 95, 74, 6, 4, RED)
    c.line(99, 72, 104, 69, CRL); c.line(99, 76, 104, 77, CRM); c.set(104, 69, CREAM); c.set(104, 77, CREAM)

    # ---- the great crusher claw (raised, open, toward the party) ----
    for k in range(12):                                  # forearm
        _shade_blob(c, 87 + k * 0.9, 60 - k * 0.8, 5.2, 4.6, RED)
    _shade_blob(c, 103, 44, 14, 11.5, RED, rot=-0.45)    # palm
    for k in range(7):                                   # knobbly ridge along the top
        c.set(93 + k * 3, 37 - k * 1.2, CRH); c.set(94 + k * 3, 37 - k * 1.2, CREAM)
    for k in range(5):                                   # spots
        c.set(98 + k * 4, 47 + (k % 2) * 2, CR)
    # dactyl (upper, hinged) curving up and over; fixed finger (lower) straight
    for k in range(18):
        a = k / 17
        x = 110 + a * 13
        y = 36 - math.sin(a * 2.2) * 9 + a * 4
        _shade_blob(c, x, y, 4.0 - a * 2.6, 3.6 - a * 2.2, RED)
    for k in range(16):
        a = k / 15
        x = 112 + a * 12
        y = 51 - a * 5
        _shade_blob(c, x, y, 3.8 - a * 2.4, 3.2 - a * 2.0, RED[:3])
    # the gap between the fingers
    for k in range(12):
        a = k / 11
        c.set(113 + a * 9, 44 - a * 2, OUT); c.set(113 + a * 9, 45 - a * 2, OUT)
    for k in range(0, 10, 2):                            # teeth on both edges of the gap
        a = k / 11
        c.set(114 + a * 9, 42 - a * 2, CREAM)
        c.set(114 + a * 9, 47 - a * 2, CREAM)
    c.set(123, 30, CRH); c.set(124, 46, CRH)

    c = c.plain()
    c.outline(OUT)
    return c, pal


PAINTED = {
    'crab_boss:gold': hermit_king,
}

# Chapter 1 normals (clean-band style, see painted_ch1.py)
from painted_ch1 import PAINTED_CH1  # noqa: E402
PAINTED.update(PAINTED_CH1)
from painted_ch2 import PAINTED_CH2  # noqa: E402
PAINTED.update(PAINTED_CH2)
from painted_ch3 import PAINTED_CH3  # noqa: E402
PAINTED.update(PAINTED_CH3)
from painted_ch4 import PAINTED_CH4  # noqa: E402
PAINTED.update(PAINTED_CH4)
from painted_ch5 import PAINTED_CH5  # noqa: E402
PAINTED.update(PAINTED_CH5)
from painted_ch6 import PAINTED_CH6  # noqa: E402
PAINTED.update(PAINTED_CH6)
from painted_ch6b import PAINTED_CH6B  # noqa: E402
PAINTED.update(PAINTED_CH6B)
from painted_ch7 import PAINTED_CH7  # noqa: E402
PAINTED.update(PAINTED_CH7)
from painted_ch7b import PAINTED_CH7B  # noqa: E402
PAINTED.update(PAINTED_CH7B)
from painted_ch8 import PAINTED_CH8  # noqa: E402
PAINTED.update(PAINTED_CH8)


# ---------------------------------------------------------------------------
# Human scale (style review r1, S1; docs/ART_STYLE.md 4): people and
# person-sized foes stand at about 1.2x the painted heroes (about 40 px, so
# 48 px), named human bosses 1.35x (54 px); the final human boss may loom to 1.5x (60 px) but are drawn at the same
# pixel density. The pictures are re-painted smaller through Paint's drawing
# scale (painted_ch1.PAINT_SCALE), not resampled. Values: target height (px).
HUMAN_HEIGHT = {
    # sprite review r3 P1-5: at 52-54 px the rank and file still read as 1.4-2x the heroes (whose painted
    # figures are about 40 px with the head); now ordinary people 48 (1.2x), armoured knights 50, the named
    # human bosses 54 (1.35x) and only Corvane, the last chapter's boss, keeps 60
    'robed:tide': 48, 'robed:proctor': 48,
    'ghost:sea': 48, 'ghost:pilgrim': 48,
    'knight:barnacle': 50, 'knight:reef': 50, 'knight:coral': 50,
    'knight:mirror': 50, 'knight:ice': 50,
    'soldier:navy': 48, 'soldier:red': 48, 'bosun:signal': 48, 'sailor:bosun': 48, 'soldier:drowned': 48,
    'robed:hollow': 48, 'robed:lost': 48,
    'soldier_boss:gold': 54, 'robed:ambry': 54, 'captain:orme': 54, 'captain:marine': 50,
    'admiral_boss:navy': 60,   # Corvane keeps the 1.5x boss allowance (the Gun Captain is rank and file)
}


def _height(c):
    ys = [y for y in range(c.h) if any(c.px[y])]
    return ys[-1] - ys[0] + 1 if ys else 0


def scaled(fn, target):
    """Wrap a picture function so it is drawn at `target` px tall."""
    import painted_ch1

    def run():
        painted_ch1.PAINT_SCALE[0] = 1.0
        c, pal = fn()
        k = target / max(1, _height(c))
        if k >= 1:
            return c, pal
        painted_ch1.PAINT_SCALE[0] = k
        try:
            c, pal = fn()
        finally:
            painted_ch1.PAINT_SCALE[0] = 1.0
        return c, pal
    run.__name__ = getattr(fn, '__name__', 'scaled')
    return run


def _width(c):
    xs = [x for x in range(c.w) if any(c.px[y][x] for y in range(c.h))]
    return xs[-1] - xs[0] + 1 if xs else 0


def scaled_w(fn, target):
    """Wrap a picture function so it is drawn at most `target` px wide (re-painted, not resampled)."""
    import painted_ch1

    def run():
        painted_ch1.PAINT_SCALE[0] = 1.0
        c, pal = fn()
        k = target / max(1, _width(c))
        if k >= 1:
            return c, pal
        painted_ch1.PAINT_SCALE[0] = k
        try:
            c, pal = fn()
        finally:
            painted_ch1.PAINT_SCALE[0] = 1.0
        return c, pal
    run.__name__ = getattr(fn, '__name__', 'scaled_w')
    return run


# Wide beasts that crowd the party in two- and three-enemy formations (sprite review r3 follow-up): drawn at
# most this wide (px), so datac.layout can fit them beside each other left of the party.
WIDE_MAX = {
    'hound:black': 58, 'ray:sand': 56, 'ray:night': 56, 'lizard:fire': 48, 'picker:wreck': 62, 'crab:sand': 62,
    'beetle:sexton': 46, 'drone:iron': 50, 'sledgegun:iron': 62, 'golem:paper': 54, 'gull:storm': 50,
    'crab:magma': 62, 'gull:cinder': 62, 'crab:abyss': 62, 'ray:caustic': 62, 'jelly:violet': 40, 'angler:abyss': 62,
}

UNSCALED = dict(PAINTED)
for _k, _t in HUMAN_HEIGHT.items():
    PAINTED[_k] = scaled(UNSCALED[_k], _t)
for _k, _t in WIDE_MAX.items():
    PAINTED[_k] = scaled_w(UNSCALED[_k], _t)

# Attack poses (sprite review r7 P1-2: bosses slid forward in their idle picture): art -> its pose pictures, the
# wind-up then the thrust. enemy_gfx crops each set to one shared box, gives the poses their own EnemyGfxTable
# entries and an EnemyPoseTable row; BtPlaceEnemyGfx loads their tiles after the base picture's and
# BtEnemyLunge swaps the BG1 map (BtEnemyPose). A pose is drawn at its base picture's scale.
POSES = {
    'admiral_boss:navy': ['admiral_boss:navy#1', 'admiral_boss:navy#2'],
    **{f'warden_arm:{k}': [f'warden_arm:{k}#1', f'warden_arm:{k}#2'] for k in ('brass', 'frost', 'iron', 'glass')},
    # sung Orla (sprite review r11 P1-2: her head never moved): two singing heads, BtActSing alternates them
    'warden_boss:song': ['warden_boss:song#1', 'warden_boss:song#2'],
}


def scaled_as(fn, base, target):
    """Draw `fn` at the scale `scaled(base, target)` picks for the base picture."""
    import painted_ch1

    def run():
        painted_ch1.PAINT_SCALE[0] = 1.0
        k = target / max(1, _height(base()[0]))
        if k >= 1:
            return fn()
        painted_ch1.PAINT_SCALE[0] = k
        try:
            return fn()
        finally:
            painted_ch1.PAINT_SCALE[0] = 1.0
    return run


for _b, _ps in POSES.items():
    for _q in _ps:
        PAINTED[_q] = scaled_as(UNSCALED[_q], UNSCALED[_b], HUMAN_HEIGHT[_b]) if _b in HUMAN_HEIGHT else UNSCALED[_q]

# ---------------------------------------------------------------------------
# One changed detail per late recolour (sprite review r3 P3-14: the ray, louse and knight families were the
# same picture in new colours). Drawn on the finished picture: positions come from its own silhouette.
def _luma(c):
    return c[0] * 3 + c[1] * 6 + c[2]


def _brightest(pal):
    return max(range(2, len(pal)), key=lambda i: _luma(pal[i]))


def _darkest(pal):
    return min(range(2, len(pal)), key=lambda i: _luma(pal[i]))


def _spots(c, pal):
    """Glowing spots in rows across the body (bioluminescence)."""
    k = _brightest(pal)
    ys = [y for y in range(c.h) if any(c.px[y])]
    for y in range(ys[0] + 3, ys[-1] - 2, 4):
        xs = [x for x in range(c.w) if c.px[y][x] not in (0, 1)]
        if len(xs) < 6:
            continue
        for x in range(xs[0] + 3, xs[-1] - 2, 6):
            if c.px[y][x] not in (0, 1) and c.px[y][x + 1] not in (0, 1):
                c.px[y][x] = k
                c.px[y][x + 1] = k


def _spines(c, pal, step=4, tall=2):
    """Barbs along the top edge: a short dark spike every `step` columns with a lit tip."""
    k, d = _brightest(pal), _darkest(pal)
    for x in range(1, c.w - 1, step):
        col = [y for y in range(c.h) if c.px[y][x] not in (0,)]
        if not col or col[0] < tall + 1:
            continue
        y0 = col[0]
        for t in range(1, tall + 1):
            c.px[y0 - t][x] = d if t < tall else k
            for xx in (x - 1, x + 1):
                if c.px[y0 - t][xx] == 0:
                    c.px[y0 - t][xx] = 1
        if c.px[y0 - tall - 1][x] == 0:
            c.px[y0 - tall - 1][x] = 1


def _crest(c, pal):
    """A fan crest on the topmost part (a helm): three spikes, the middle tallest."""
    k, d = _brightest(pal), _darkest(pal)
    ys = [y for y in range(c.h) if any(c.px[y])]
    y0 = ys[0]
    xs = [x for x in range(c.w) if c.px[y0][x]]
    cx = (xs[0] + xs[-1]) // 2
    if y0 < 5:                                       # no room above: grow the picture's canvas downwards is not
        return                                       # possible here, so skip (the caller's picture is padded)
    for dx, hgt in ((-2, 2), (0, 4), (2, 2)):
        x = cx + dx
        for t in range(1, hgt + 1):
            c.px[y0 - t][x] = k if t == hgt else d
            for xx in (x - 1, x + 1):
                if 0 <= xx < c.w and c.px[y0 - t][xx] == 0:
                    c.px[y0 - t][xx] = 1
        c.px[y0 - hgt - 1][x] = 1


def _pad_top(c, n):
    from pixel import Canvas
    out = Canvas(c.w, c.h + n)
    for y in range(c.h):
        out.px[y + n] = c.px[y][:]
    return out


def with_detail(fn, kind):
    def run():
        c, pal = fn()
        pal = [tuple(v) for v in pal]
        c = _pad_top(c, 6)
        {'spots': _spots, 'spines': _spines, 'crest': _crest}[kind](c, pal)
        return c, pal
    run.__name__ = getattr(fn, '__name__', 'detail')
    return run


DETAILS = {
    'ray:night': 'spots',        # the night ray glows along its wings
    'ray:caustic': 'spines',     # the caustic ray's back is barbed
    'louse:brine': 'spines',     # salt-crusted spines on the brine louse
    'knight:coral': 'crest',     # a coral fan on the coral knight's helm
}
for _k, _v in DETAILS.items():
    PAINTED[_k] = with_detail(PAINTED[_k], _v)

# ---------------------------------------------------------------------------
# 1x clarity (sprite review r3 P3-16: Pilgrim Shade, Book Moth, Hollow Keeper, Rot Heron and Clock Wisp turned
# to mush at 1x): a despeckle that folds lone dither pixels into the colour around them, so the forms read as
# clean value bands, and a lift of the dark ramp steps so dark-on-dark pictures separate from the backdrops.
def _despeckle(c, passes=2):
    for _ in range(passes):
        src = [r[:] for r in c.px]
        for y in range(1, c.h - 1):
            for x in range(1, c.w - 1):
                v = src[y][x]
                if v in (0, 1):
                    continue
                n = [src[y - 1][x], src[y + 1][x], src[y][x - 1], src[y][x + 1]]
                for u in set(n):
                    if u not in (0, 1, v) and n.count(u) == 4:
                        c.px[y][x] = u
                        break


def _lift(pal, amount):
    out = list(pal)
    for i in range(2, len(pal)):
        r, g, b = pal[i]
        k = amount * (1 - _luma(pal[i]) / 2550.0)
        out[i] = (int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k))
    return out


def clarified(fn, lift=0.0, passes=2):
    def run():
        c, pal = fn()
        pal = [tuple(v) for v in pal]
        _despeckle(c, passes)
        if lift:
            pal = _lift(pal, lift)
        return c, pal
    run.__name__ = getattr(fn, '__name__', 'clarified')
    return run


CLARIFY = {   # art: value lift of the dark steps (0 = despeckle only); the others were repainted at the source
    'robed:hollow': 0.1,
}
for _k, _v in CLARIFY.items():
    PAINTED[_k] = clarified(PAINTED[_k], _v)

def grown(fn, k):
    """Wrap a picture function so it is re-painted k times larger (k > 1; Paint's drawing scale)."""
    import painted_ch1

    def run():
        painted_ch1.PAINT_SCALE[0] = k
        try:
            return fn()
        finally:
            painted_ch1.PAINT_SCALE[0] = 1.0
    run.__name__ = getattr(fn, '__name__', 'grown')
    return run


GROW = {   # bosses that read small for their fight (Ch8 art r6: the Regulator, 2 of 3 readers)
    'engine_boss:governor': 1.3,
}
for _k, _v in GROW.items():
    PAINTED[_k] = grown(PAINTED[_k], _v)

# Human and humanoid bosses sway above the hips instead of breathing (sprite review r4 P1-4: they held one pose):
# art -> the pivot line as a fraction of the picture height from its top. bt_motion mode 3 also leans them back
# in an attack's wind-up and forward in the lunge. enemy_gfx writes it into the pendulum bytes (pivot, $80 | k).
SWAY = {
    'admiral_boss:navy': 0.55, 'soldier_boss:gold': 0.55, 'captain:orme': 0.55, 'captain:marine': 0.55,
    'robed:ambry': 0.55, 'robed:proctor': 0.55, 'soldier:red': 0.55, 'golem_boss:ice': 0.5,
}
