"""Hand-composed battle pictures for the Chapter 1 enemies (Brindle Isle and
Gull Cave), replacing the sculpt-rendered versions (graphics review r1, P1-7).

Style rules for every picture here (and for later chapters):
  - clean shading bands (no Bayer noise); a checker seam only where two bands meet
  - light from the upper left; a thin reflected-light rim on the lower right
  - selective outline: the outline takes the darkest shade of the material on
    lit (top/left) edges and stays near-black on shadow edges
  - eyes at least 2x2 with a catchlight; 1-2 sharp accents (teeth, barbs, fins)
  - 48-64 px for normal enemies; pictures face right, toward the party

Each function returns (Canvas of colour indices 1-15, palette of 16 RGB).
"""

import math

from pixel import Canvas, hexcol

LIGHT = (-0.62, -0.78)


def _pal(cols):
    return [(0, 0, 0)] + [hexcol(c) for c in cols] + [(0, 0, 0)] * (15 - len(cols))


# Drawing scale for every Paint made while it is set (painted.scaled): the
# human enemies are composed at their old size and redrawn smaller (style
# review r1, S1: humans at most 1.35x the painted heroes' height). Positions
# and radii scale; single pixels (eyes, buttons) and line widths stay 1 px.
PAINT_SCALE = [1.0]


class Paint:
    def __init__(self, w, h, ramps, out=1):
        self.k = k = PAINT_SCALE[0]
        self.c = Canvas(int(math.ceil(w * k)) + 1, int(math.ceil(h * k)) + 1) if k != 1 else Canvas(w, h)
        self.ramps = ramps          # lists of colour indices, dark -> light
        self.out = out

    # ---- primitives (public ones take composition coordinates) ----
    def set(self, x, y, col):
        k = self.k
        self.c.set(int(round(x * k)), int(round(y * k)), col)

    def get(self, x, y):
        k = self.k
        return self.c.get(int(round(x * k)), int(round(y * k)))

    def blob(self, cx, cy, rx, ry, ramp, rot=0.0, light=LIGHT, rim=None, gloss=0.0, mask=None, flat=0.6):
        k = self.k
        if k != 1 and mask is not None:
            m0 = mask
            mask = lambda x, y: m0(x / k, y / k)  # noqa: E731
        self._blob(cx * k, cy * k, max(0.6, rx * k), max(0.6, ry * k), ramp, rot, light, rim, gloss, mask, flat)

    def _blob(self, cx, cy, rx, ry, ramp, rot=0.0, light=LIGHT, rim=None, gloss=0.0, mask=None, flat=0.6):
        """Lit ellipse in clean bands. rim: colour for reflected light on the
        far side. gloss > 0 adds a hard specular spot of ramp[-1]."""
        ca, sa = math.cos(rot), math.sin(rot)
        n = len(ramp)
        R = int(max(rx, ry)) + 2
        for y in range(int(cy) - R, int(cy) + R + 1):
            for x in range(int(cx) - R, int(cx) + R + 1):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                d = u * u + v * v
                if d > 1 or (mask and not mask(x, y)):
                    continue
                z = math.sqrt(max(0.0, 1 - d))
                # normal back in screen space
                nx, ny = u * ca - v * sa, u * sa + v * ca
                lam = -(nx * light[0] + ny * light[1])
                lum = max(0.0, (lam + z * flat) / (1 + flat))
                if rim is not None and d > 0.8 and lam < -0.45:
                    self.c.set(x, y, rim)
                    continue
                t = min(0.999, lum * 1.08) * n
                b = int(t)
                f = t - b
                if 0.42 < f < 0.58 and (x + y) % 2:
                    b += 1
                col = ramp[min(n - 1, b)]
                if gloss and lam > 0.55 and z > 0.55 and lum > 1 - gloss:
                    col = ramp[-1]
                self.c.set(x, y, col)

    def tube(self, pts, r0, r1, ramp, steps=None, **kw):
        """Tapered limb through points (radius r0 -> r1)."""
        k = self.k
        if k != 1:
            pts = [(x * k, y * k) for x, y in pts]
            r0, r1 = max(0.6, r0 * k), max(0.6, r1 * k)
            if kw.get('mask') is not None:
                m0 = kw['mask']
                kw['mask'] = lambda x, y: m0(x / k, y / k)  # noqa: E731
        segs = list(zip(pts, pts[1:]))
        total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs) or 1
        acc = 0.0
        for (x0, y0), (x1, y1) in segs:
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, int(L * 1.5))
            for i in range(n + 1):
                t = i / n
                r = r0 + (r1 - r0) * (acc + L * t) / total
                self._blob(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, ramp, **kw)
            acc += L

    def poly(self, pts, col_fn):
        """Fill polygon; col_fn(x, y) -> colour (or a constant)."""
        k = self.k
        if k != 1:
            pts = [(x * k, y * k) for x, y in pts]
            if callable(col_fn):
                f0 = col_fn
                col_fn = lambda x, y: f0(x / k, y / k)  # noqa: E731
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            yc = y + 0.5
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b))):
                    col = col_fn(x, y) if callable(col_fn) else col_fn
                    if col:
                        self.c.set(x, y, col)

    def line(self, x0, y0, x1, y1, col):
        k = self.k
        x0, y0, x1, y1 = x0 * k, y0 * k, x1 * k, y1 * k
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / n
            self.c.set(int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)), col)

    def eye(self, x, y, iris, pupil, glint, size=2):
        """Eye: size x size iris with a pupil and a catchlight (stays full size
        when scaled, so faces keep their eyes)."""
        k = self.k
        x, y = int(round(x * k)), int(round(y * k))
        c = self.c
        for yy in range(size + 1):
            for xx in range(size + 1):
                c.set(x + xx, y + yy, iris)
        c.set(x + size, y + 1, pupil)
        c.set(x + size, y + size, pupil)
        c.set(x + size - 1, y + size, pupil)
        c.set(x, y, glint)

    # ---- finish ----
    def finish(self):
        c = self.c
        c.outline(self.out)
        # selective outline: lit edges (open to the upper left) take the
        # darkest shade of the material they wrap
        dark = {}
        for r in self.ramps:
            for col in r:
                dark[col] = r[0]
        src = c.copy()
        for y in range(c.h):
            for x in range(c.w):
                if src.px[y][x] != self.out:
                    continue
                open_ul = src.get(x - 1, y) == 0 or src.get(x, y - 1) == 0
                if not open_ul:
                    continue
                inner = [src.get(x + 1, y), src.get(x, y + 1)]
                inner = [v for v in inner if v and v != self.out]
                if inner and inner[0] in dark and src.get(x + 1, y + 1) != 0:
                    c.px[y][x] = dark[inner[0]]
        return c


# ---------------------------------------------------------------------------
def shore_crab():
    """Shore Crab: a squat red crab, one crusher claw raised and open, eyes on
    stalks, a barnacle on the shell, froth at the mouth."""
    pal = _pal(['#1a0c10',                                   # 1 outline
                '#5a1418', '#8e2620', '#c44a2c', '#ee7a44', '#ffb07a',   # 2-6 shell red
                '#f2e2c0',                                  # 7 cream (belly, teeth, froth)
                '#2a2a34', '#c8c8c0',                       # 8 eye dark, 9 barnacle
                '#7a4a36'])                                 # 10 underside
    R = [2, 3, 4, 5, 6]
    p = Paint(68, 48, [R])
    # far legs (behind the shell), darker: hip -> raised knee -> foot
    for hx, kx, fx in ((14, 6, 3), (19, 11, 9), (24, 17, 15)):
        p.tube([(hx, 30), (kx, 24), (fx, 44)], 2.4, 1.2, [2, 2, 3])
    for hx, kx, fx in ((30, 40, 44), (35, 46, 51)):
        p.tube([(hx, 30), (kx, 25), (fx, 44)], 2.4, 1.2, [2, 2, 3])
    # shell
    p.blob(26, 26, 20, 11, R, rim=10)
    p.blob(23, 21, 10, 4.5, R[2:])                          # lit crown
    for k in range(7):                                      # front ridge knobs
        p.blob(10 + k * 5, 19 - math.sin(k / 6 * math.pi) * 3, 2.0, 1.6, R[1:])
    p.blob(15, 22, 3, 2.4, [8, 9, 9, 7]); p.set(15, 21, 1)  # barnacle
    p.poly([(9, 31), (44, 31), (40, 36), (13, 36)], lambda x, y: 10 if y > 33 else 3)
    # near legs, in front
    for hx, kx, fx in ((18, 9, 6), (38, 50, 57)):
        p.tube([(hx, 33), (kx, 27), (fx, 46)], 2.8, 1.4, R[:4])
    # eyestalks
    for sx in (31, 37):
        p.tube([(sx, 17), (sx + 1, 8)], 1.4, 1.2, R[:4])
        p.blob(sx + 1.5, 6.5, 2.7, 2.7, [8, 8, 8])
        p.set(sx + 1, 5, 7); p.set(sx + 2, 5, 7)
    # froth
    for (x, y) in ((42, 27), (44, 26), (43, 29), (46, 28)):
        p.blob(x, y, 1.3, 1.3, [7, 7])
    # picker claw, low and forward
    p.tube([(40, 30), (47, 33)], 2.4, 2.2, R)
    p.blob(51, 33, 4.2, 3.2, R)
    p.line(54, 31, 58, 30, 6); p.line(54, 35, 57, 36, 4); p.set(58, 30, 7)
    # crusher claw: arm up from the shell, big palm, open pincers
    p.tube([(38, 22), (44, 16), (47, 12)], 3.2, 2.8, R)
    p.blob(52, 10, 8.5, 6.5, R, rot=-0.45, gloss=0.06)
    for k in range(11):                                    # upper finger (dactyl), hooked
        a = k / 10
        p.blob(57 + a * 9, 4 - math.sin(a * 2.5) * 3 + a * 3, 2.6 - a * 1.6, 2.2 - a * 1.3, R)
    for k in range(9):                                     # lower finger
        a = k / 8
        p.blob(58 + a * 8, 14 - a * 3, 2.4 - a * 1.4, 2.0 - a * 1.1, R[:4])
    for k in range(9):                                     # the dark gap between them
        p.set(59 + k, 9 - k * 0.1, 1)
    for x in (60, 63, 66):
        p.set(x, 8, 7); p.set(x - 1, 11, 7)                # teeth
    return p.finish(), pal


# ---------------------------------------------------------------------------
def gull_raider():
    """Gull Raider: a big herring gull stooping in, wings up, hooked yellow bill
    with the red spot open in a shriek, pale fierce eye, talons out."""
    pal = _pal(['#16141e',                                   # 1 outline
                '#7a8496', '#a8b2c2', '#d8dee8', '#ffffff',  # 2-5 white plumage
                '#3c4252', '#62708a', '#8e9cb4',            # 6-8 grey mantle
                '#20202a',                                  # 9 black wingtip
                '#c88a1c', '#f6c838',                       # 10-11 bill yellow
                '#d43c2c',                                  # 12 red spot / gape
                '#f2e8c8',                                  # 13 pale eye
                '#d8702c', '#f0a050'])                      # 14-15 legs orange
    W = [2, 3, 4, 5]
    G = [6, 7, 8]
    p = Paint(62, 54, [W, G, [10, 11], [14, 15]])

    def wing(shoulder, wrist, tip, back, shade):
        """Swept gull wing: grey coverts, white trailing edge, black primaries
        with white mirror spots."""
        pts = [shoulder, wrist, tip, back]
        sx, sy = shoulder
        tx, ty = tip
        L = math.hypot(tx - sx, ty - sy)

        def col(x, y):
            t = ((x - sx) * (tx - sx) + (y - sy) * (ty - sy)) / (L * L)
            # distance from the leading edge (shoulder->wrist->tip) ~ how far back
            if t > 0.72:
                return 9
            edge = abs((y - sy) * (tx - sx) - (x - sx) * (ty - sy)) / L
            if edge > 7 - t * 4:
                return W[2 - shade] if t < 0.6 else W[1]
            return G[2 - shade] if edge < 2 else G[1 - shade + 1] if edge < 4 else G[0 + (1 - shade)]
        p.poly(pts, col)
        # feather separations on the primaries + mirror spots
        for k in range(4):
            a = 0.74 + k * 0.06
            x, y = sx + (tx - sx) * a, sy + (ty - sy) * a
            p.line(x, y, x + (back[0] - tx) * 0.18, y + (back[1] - ty) * 0.18, 1)
        p.set(sx + (tx - sx) * 0.84 + 1, sy + (ty - sy) * 0.84 + 2, 5)
        p.set(sx + (tx - sx) * 0.92 + 1, sy + (ty - sy) * 0.92 + 2, 5)

    # far wing behind, raised steeply
    wing((34, 24), (40, 10), (36, 0), (28, 14), 1)
    # body, mantle, tail
    p.blob(30, 32, 15, 10, W, rot=-0.25, rim=2)
    p.blob(27, 27, 10, 5, G, rot=-0.3)
    p.poly([(14, 32), (3, 30), (4, 36), (14, 37)], lambda x, y: 3 if y < 34 else 2)
    p.line(3, 30, 4, 36, 9)
    # head
    p.blob(46, 22, 8, 7.5, W, rim=2)
    p.line(44, 18, 50, 20, 1); p.line(44, 19, 49, 20, 2)             # scowl
    p.eye(47, 20, 13, 1, 5, size=1)
    # bill: open shriek, upper hooked, red spot below
    p.poly([(52, 21), (61, 22), (59, 25), (52, 24)], lambda x, y: 11 if y < 23 else 10)
    p.set(60, 25, 10); p.set(59, 26, 10)
    p.poly([(52, 26), (58, 27), (57, 29), (52, 28)], 10)
    p.set(56, 27, 12); p.set(56, 28, 12)
    p.line(53, 25, 57, 26, 12)
    # near wing, raised and swept back over the body
    wing((30, 28), (30, 12), (12, 2), (16, 20), 0)
    # legs and talons thrust forward
    p.tube([(30, 40), (34, 46), (39, 49)], 1.6, 1.2, [14, 15])
    p.tube([(35, 40), (41, 45), (46, 47)], 1.6, 1.2, [14, 15])
    for (x, y) in ((39, 49), (46, 47)):
        p.set(x + 1, y + 1, 1); p.set(x + 2, y, 1); p.set(x + 1, y - 1, 13)
    return p.finish(), pal


# ---------------------------------------------------------------------------
def brine_slime():
    """Brine Slime: a sagging dome of seawater jelly with a skirt of drips,
    a swallowed periwinkle shell and bubbles inside, a sulky face."""
    pal = _pal(['#0c1a14',                                   # 1 outline
                '#1e5a3a', '#2e8a4a', '#4cb85a', '#86de70', '#d2ffb0',   # 2-6 jelly green
                '#1a3a2c',                                  # 7 deep core
                '#6a4a3a', '#a07858',                       # 8-9 shell
                '#f4fff0',                                  # 10 white glint
                '#0e2018'])                                 # 11 eye / mouth
    J = [2, 3, 4, 5, 6]
    p = Paint(52, 44, [J, [8, 9]])
    # puddle skirt with drips
    p.blob(26, 38, 23, 5, [2, 3, 3])
    for (x, h) in ((7, 4), (14, 6), (38, 5), (45, 3), (22, 3)):
        p.tube([(x, 36), (x - 1, 36 + h)], 2.2, 1.2, [2, 3])
    # dome
    p.blob(26, 26, 21, 17, J, rim=7, flat=0.9)
    # inner deep core (translucency)
    p.blob(28, 30, 11, 8, [2, 2, 3], flat=0.2)
    # swallowed periwinkle shell
    p.blob(32, 31, 4.5, 3.6, [8, 8, 9, 9])
    for k in range(10):
        a = k * 0.6
        p.set(32 + math.cos(a) * (3.4 - k * 0.3), 31 + math.sin(a) * (2.6 - k * 0.22), 1)
    # bubbles
    for (x, y, r) in ((18, 33, 1.6), (40, 26, 1.2), (24, 20, 1.0), (14, 27, 1.0)):
        p.blob(x, y, r + 0.5, r + 0.5, [3, 4])
        p.set(x - r * 0.5, y - r * 0.5, 10)
    # glossy highlight (hard, two-part)
    p.poly([(12, 16), (18, 11), (24, 9), (20, 13), (14, 18)], 6)
    p.set(27, 9, 6); p.set(28, 9, 6)
    # face: sulky eyes and a wobbling mouth
    for ex in (25, 35):
        p.c.rect(ex, 19, 3, 4, 11)
        p.set(ex, 19, 10)
        p.line(ex - 1, 17, ex + 3, 18 if ex == 25 else 16, 1)      # brows
    p.line(28, 26, 30, 27, 11); p.line(30, 27, 33, 26, 11)
    return p.finish(), pal


# ---------------------------------------------------------------------------
def cave_bat():
    """Cave Bat: a big-eared fruit-bat with membranous wings fully spread,
    finger bones showing, glowing amber eyes and needle fangs."""
    pal = _pal(['#120a10',                                   # 1 outline
                '#3a2228', '#5c3634', '#84503e', '#ad7454',  # 2-5 fur
                '#2a1a26', '#4a2e3e', '#6e4656',            # 6-8 membrane
                '#e8a020', '#fff0a0',                       # 9-10 eye glow
                '#f4ead8',                                  # 11 fangs
                '#c08870'])                                 # 12 ear inner
    F = [2, 3, 4, 5]
    M = [6, 7, 8]
    p = Paint(64, 44, [F, M])

    def wing(side):
        sx = 32
        tips = [(4, 6), (2, 22), (8, 34), (18, 34)] if side < 0 else [(60, 6), (62, 22), (56, 34), (46, 34)]
        tips = [(x, y) for x, y in tips]
        wrist = (14, 10) if side < 0 else (50, 10)
        pts = [(sx, 16), wrist] + tips + [(sx + 4 * side * -1, 28)]
        # membrane: scalloped between finger tips
        p.poly(pts, lambda x, y: M[0] if y > 26 else M[1] if y > 14 else M[2])
        for (tx, ty) in tips:
            p.line(wrist[0], wrist[1], tx, ty, 1)          # finger bones
        p.line(sx, 16, wrist[0], wrist[1], 1)
        p.line(sx, 15, wrist[0], wrist[1] - 1, 5)          # lit arm bone
        # scallops: cut notches between tips
        for (a, b) in list(zip(tips, tips[1:])) + [(tips[-1], (sx + 4 * side * -1, 28))]:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            r = math.hypot(b[0] - a[0], b[1] - a[1]) * 0.42
            # push the scallop centre outward (away from the wrist)
            ux, uy = mx - wrist[0], my - wrist[1]
            ul = math.hypot(ux, uy) or 1
            cx, cy = mx + ux / ul * r * 0.75, my + uy / ul * r * 0.75
            for yy in range(int(cy - r) - 1, int(cy + r) + 2):
                for xx in range(int(cx - r) - 1, int(cx + r) + 2):
                    if (xx - cx) ** 2 + (yy - cy) ** 2 < r * r and p.c.get(xx, yy) in M:
                        p.c.set(xx, yy, 0)
        p.set(wrist[0], wrist[1] - 1, 11)                  # thumb claw
        p.set(wrist[0] + side, wrist[1] - 2, 11)
    wing(-1)
    wing(1)
    # body and head
    p.blob(32, 24, 7, 10, F, rim=6)
    p.blob(32, 13, 7.5, 6.5, F)
    # ears
    for sgn in (-1, 1):
        p.poly([(32 + sgn * 3, 9), (32 + sgn * 8, 0), (32 + sgn * 7, 10)], 3)
        p.line(32 + sgn * 5, 7, 32 + sgn * 7, 2, 12)
    # fur tufts on the chest
    for (x, y) in ((30, 20), (33, 22), (31, 25), (34, 27)):
        p.set(x, y, 5)
    # eyes glowing
    for ex in (28, 34):
        p.c.rect(ex, 12, 3, 2, 9)
        p.set(ex + 1, 12, 10)
    # snout and fangs
    p.blob(32, 16.5, 2.4, 1.6, [3, 4])
    p.set(31, 16, 1); p.set(33, 16, 1)
    p.set(30, 18, 11); p.set(30, 19, 11); p.set(34, 18, 11); p.set(34, 19, 11)
    p.line(31, 18, 33, 18, 1)
    # feet tucked
    p.set(30, 34, 1); p.set(34, 34, 1); p.set(29, 35, 11); p.set(35, 35, 11)
    return p.finish(), pal


# ---------------------------------------------------------------------------
def glow_jelly():
    """Glow Jelly: a translucent blue bell lit from inside, a frilled rim,
    four long trailing tentacles and frilly oral arms, sparks in the water."""
    pal = _pal(['#0a1424',                                   # 1 outline
                '#1c3a6a', '#2c62a0', '#4a96d0', '#86c8f0', '#d4f4ff',   # 2-6 bell blue
                '#f8ffff',                                  # 7 core glow white
                '#7a5ac8', '#b090f0',                       # 8-9 violet frills
                '#3a2a6a'])                                 # 10 deep tentacle
    B = [2, 3, 4, 5, 6]
    p = Paint(48, 60, [B, [8, 9], [10, 8]])
    # tentacles (behind): long, wavy
    for i, x0 in enumerate((12, 19, 29, 36)):
        pts = [(x0 + math.sin(t * 0.55 + i) * 2.5, 22 + t * 2.4) for t in range(15)]
        p.tube(pts, 1.4, 0.8, [10, 8])
    # oral arms (frilly, centre)
    for i, x0 in enumerate((20, 26)):
        pts = [(x0 + math.sin(t * 0.8 + i * 2) * 3, 24 + t * 2.0) for t in range(11)]
        p.tube(pts, 2.6, 1.4, [8, 9])
        for t in range(1, 10, 2):
            x, y = pts[t]
            p.set(x + 3, y, 9); p.set(x - 3, y + 1, 8)
    # bell
    p.blob(24, 16, 19, 15, B, mask=lambda x, y: y <= 22, rim=2, flat=0.8)
    # inner glow core
    p.blob(24, 15, 8, 6, [5, 6, 7], flat=1.4)
    # four radial canals
    for a in (-2.3, -1.8, -1.35, -0.85):
        for r in range(6, 15):
            p.set(24 + math.cos(a) * r, 16 + math.sin(a) * r * 0.8, 3)
    # frilled rim
    for x in range(6, 43):
        y = 22 + (1 if (x // 2) % 2 else 0)
        p.set(x, y, 9 if x % 4 else 8)
        p.set(x, y + 1, 8 if (x // 2) % 2 else 0)
    # gloss
    p.poly([(11, 10), (16, 5), (21, 3), (17, 7), (12, 12)], 6)
    p.set(23, 3, 7)
    # sparks
    for (x, y) in ((4, 30), (42, 36), (8, 46), (40, 52), (24, 56)):
        p.set(x, y, 6); p.set(x + 1, y, 5); p.set(x, y + 1, 5)
    return p.finish(), pal


# ---------------------------------------------------------------------------
def tide_eel():
    """Tide Eel: a moray rearing out of a tide pool in an S-curve, jaw open
    with hooked teeth, frilled dorsal fin, pale belly, spotted back."""
    pal = _pal(['#0a1414',                                   # 1 outline
                '#164a46', '#22706a', '#349a8e', '#5cc4ac',  # 2-5 eel teal
                '#c8e8c0', '#f2ffe8',                       # 6-7 belly / teeth
                '#6a2a3a', '#b04a50',                       # 8-9 mouth
                '#e8d040',                                  # 10 eye
                '#1c3a4a', '#3a6e8a', '#8ac8e0'])           # 11-13 pool water
    E = [2, 3, 4, 5]
    p = Paint(58, 60, [E, [11, 12, 13]])
    # pool
    p.blob(24, 54, 22, 5, [11, 12, 12, 13], flat=0.2)
    for x in range(6, 44, 5):
        p.set(x, 52, 13); p.set(x + 1, 52, 13)
    # body S-curve rising from the pool
    path = [(14, 56), (10, 46), (14, 36), (24, 30), (30, 22), (32, 14), (38, 9)]
    # dorsal fin along the back (drawn first, offset up-left)
    for (x0, y0), (x1, y1) in zip(path[1:], path[2:]):
        for k in range(6):
            t = k / 6
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            p.line(x - 3, y - 3, x - 6, y - 7 + (k % 2) * 2, 3)
    p.tube(path, 6.0, 4.4, E, rim=2)
    # belly stripe on the inside of the curve
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        for k in range(8):
            t = k / 8
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            p.set(x + 3, y + 2, 6)
            p.set(x + 4, y + 2, 6)
    # spots
    for (x, y) in ((12, 44), (16, 37), (25, 31), (29, 25), (31, 18)):
        p.set(x, y, 2); p.set(x + 1, y, 2); p.set(x, y + 1, 2)
    # head
    p.blob(42, 10, 9, 6.5, E, rot=0.15, rim=2)
    # open jaw
    p.poly([(44, 13), (57, 15), (55, 19), (44, 17)], lambda x, y: 9 if y < 16 else 8)
    p.poly([(44, 17), (55, 19), (53, 22), (42, 20)], lambda x, y: 3)
    for x in range(46, 56, 2):                         # teeth, upper and lower
        p.set(x, 14, 7); p.set(x + 1, 15, 7)
        p.set(x - 1, 19, 7)
    # eye with brow ridge
    p.c.rect(43, 6, 3, 3, 10)
    p.set(45, 7, 1); p.set(45, 8, 1); p.set(43, 6, 7)
    p.line(41, 5, 47, 6, 1)
    # gill slit
    p.line(36, 12, 37, 16, 2)
    # splash where the body leaves the pool
    for (x, y) in ((8, 50), (20, 50), (6, 48), (22, 47)):
        p.set(x, y, 13); p.set(x, y - 1, 7)
    return p.finish(), pal


PAINTED_CH1 = {
    'crab:red': shore_crab,
    'gull:white': gull_raider,
    'slime:green': brine_slime,
    'bat:brown': cave_bat,
    'jelly:blue': glow_jelly,
    'eel:teal': tide_eel,
}


if __name__ == '__main__':
    import sys
    from PIL import Image
    S = 4
    pics = [f() for f in PAINTED_CH1.values()]
    W = sum(c.w for c, _ in pics) * S + 8 * len(pics)
    H = max(c.h for c, _ in pics) * S
    im = Image.new('RGB', (W, H), (40, 52, 60))
    x = 0
    for c, pal in pics:
        im.paste(c.to_image(pal, S, bg=(40, 52, 60)), (x, H - c.h * S))
        x += c.w * S + 8
    im.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/ch1_enemies.png')
