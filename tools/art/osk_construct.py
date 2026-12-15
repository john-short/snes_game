#!/usr/bin/env python3
"""Osk portrait construction: turn the wolf armature (wolfhead.py), paint flat
planes between the projected landmarks at 8x, and reduce to 48x48.

    python3 tools/art/osk_construct.py OUTDIR   -> construction sheets + candidates

The 48x48 results are starting points; the shipped portrait is the
hand-cleaned map in osk_portrait.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from PIL import Image, ImageDraw  # noqa: E402
import wolfhead as WH  # noqa: E402

S = 8                     # supersample
N = 48

# palette indices (same layout as the old osk() so Elder Maro's recolour works)
INK, BG = 1, 2
F0, F1, F2, F3, F4, CREAM = 3, 4, 5, 6, 7, 8
O0, O1, O2, O3 = 9, 10, 11, 12
AMB, PINK, HI = 13, 14, 15
PAL = ['#000000', '#181018', '#203058',
       '#2a2a3c', '#4a4a5c', '#727484', '#9ea2ac', '#cacacc', '#ece6d6',
       '#3c2820', '#785030', '#a87848', '#d8b060', '#e0a020', '#9a6670', '#f8f0e0']


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class View:
    def __init__(self, yaw, pitch, roll=0.0, scale=1.55, top=2.5, cx=21.0, sx=1.0, head=None):
        """sx: extra horizontal scale (a broader head without a taller one); head: wolfhead.shape knobs."""
        self.yaw, self.pitch, self.roll, self.s, self.sx = yaw, pitch, roll, scale, sx
        self.head = head
        L = {k: WH.shape(p, head) for k, p in WH.landmarks().items()}
        raw = {k: WH.turn(p, yaw, pitch, roll) for k, p in L.items()}
        xs = [raw[k][0] for k in ('ear_tip_n', 'ruff_n', 'nose_tip')]
        ox = cx - scale * sx * (min(xs) + max(xs)) / 2
        oy = top - scale * min(raw['ear_tip_n'][1], raw['ear_tip_f'][1])
        self.o = (ox, oy)
        self.P = {k: (ox + scale * sx * x, oy + scale * y) for k, (x, y, z) in raw.items()}
        self.Z = {k: z for k, (x, y, z) in raw.items()}

    def pt(self, p3):
        x, y, z = WH.turn(WH.shape(p3, self.head), self.yaw, self.pitch, self.roll)
        return (self.o[0] + self.s * self.sx * x, self.o[1] + self.s * y)

    def pts(self, names):
        return [self.P[n] if isinstance(n, str) else self.pt(n) for n in names]

    def ell(self, c, r):
        h = self.head or {}
        r = (r[0] * h.get('skull_w', 1.0), r[1], r[2])
        return [(self.o[0] + self.s * self.sx * x, self.o[1] + self.s * y)
                for x, y in WH.ellipsoid_hull(c, r, self.yaw, self.pitch, self.roll)]


class Paint:
    def __init__(self):
        self.im = Image.new('P', (N * S, N * S), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, col):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=col)

    def line(self, pts, col, w=1.0):
        self.d.line([(x * S, y * S) for x, y in pts], fill=col, width=max(1, int(w * S)))

    def dot(self, p, r, col):
        x, y = p
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=col)

    def reduce_avg(self, bg=BG, keep=(INK, AMB, HI, PINK)):
        """8x8 block -> the palette colour nearest the block's mean (the
        background counted as navy), so edges pick up an in-between tone.
        Small saturated details (keep) win if they cover a quarter of it."""
        pal = [hexrgb(c) for c in PAL]
        px = self.im.load()
        out = [[0] * N for _ in range(N)]
        for by in range(N):
            for bx in range(N):
                cnt = {}
                for yy in range(by * S, by * S + S):
                    for xx in range(bx * S, bx * S + S):
                        c = px[xx, yy] or bg
                        cnt[c] = cnt.get(c, 0) + 1
                best = max(cnt.items(), key=lambda kv: kv[1])
                kk = [c for c in keep if cnt.get(c, 0) >= 16]
                if kk:
                    out[by][bx] = max(kk, key=lambda c: cnt[c]); continue
                if best[1] >= 52:
                    out[by][bx] = best[0]; continue
                m = [sum(pal[c][i] * n for c, n in cnt.items()) / 64 for i in range(3)]
                cands = [c for c in range(1, 16) if c not in (AMB, PINK, HI)]
                if all(c in (O0, O1, O2, O3, INK, bg) for c in cnt):
                    cands = [O0, O1, O2, O3, INK, bg]
                elif not any(c in (O0, O1, O2, O3) for c in cnt):
                    cands = [c for c in cands if c not in (O0, O1, O2, O3)]
                out[by][bx] = min(cands, key=lambda c: sum((pal[c][i] - m[i]) ** 2 * w for i, w in enumerate((3, 4, 2))))
        for y in range(N):
            for x in range(N):
                if out[y][x] == bg:
                    out[y][x] = 0
        return out

    def reduce(self):
        """8x8 block -> the colour covering most of it (ties: the later index)."""
        px = self.im.load()
        out = [[0] * N for _ in range(N)]
        for by in range(N):
            for bx in range(N):
                cnt = {}
                for yy in range(by * S + 1, by * S + S - 1):
                    for xx in range(bx * S + 1, bx * S + S - 1):
                        c = px[xx, yy]
                        cnt[c] = cnt.get(c, 0) + 1
                out[by][bx] = max(cnt.items(), key=lambda kv: (kv[1], kv[0]))[0]
        return out


def mid(a, b, t=0.5):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def paint_head(v, p, style):
    """style: dict of knobs per candidate."""
    P = v.P
    # far ear: back of the ear, in shadow
    p.poly(v.pts(['ear_f0_f', 'ear_tip_f', 'ear_b0_f']), F2)
    p.poly(v.pts([(3.0, -6.2, 0.8), (6.5, -10.8, -1.2), (6.6, -4.0, -0.4)]), F1)
    # braincase
    p.poly(v.ell((0, -1.6, -1.0), (6.6, 5.6, 7.4)), F2)
    # cheek ruff, near side: fur flaring behind the jaw, in tufts
    k = style.get('ruff', 1.0)
    ruff = v.pts(['temple_n'] + [(x * k, y, z) for x, y, z in (
                  (-6.6, -2.0, -1.6), (-7.9, 0.4, -1.6), (-7.5, 1.2, -1.0), (-9.2, 3.0, -1.6),
                  (-8.2, 3.8, -1.0), (-8.8, 5.6, -2.0), (-7.2, 5.8, -1.2), (-6.6, 7.4, -2.0),
                  (-4.6, 7.2, -0.6), (-3.2, 8.0, 0.0))] + ['jaw_n', 'mouth_n', 'jowl_n', 'cheek_n'])
    p.poly(ruff, F3)
    # far cheek, behind the muzzle
    p.poly(v.pts(['temple_f', 'cheek_f', 'ruff_f', 'ruff_lo_f', 'jaw_f', 'mouth_f', 'jowl_f']), F1)
    # crown: lit planes on the upper left of the skull
    p.poly(v.pts(['crown', (-4.6, -5.6, 1.0), 'temple_n', 'brow_n', 'stop_c', (1.8, -4.8, 3.6)]), F3)
    p.poly(v.pts(['crown', (-4.6, -5.6, 1.0), (-4.0, -4.0, 3.4), (-1.0, -4.6, 4.4)]), F4)
    # far side of the skull past the eye, in shadow
    p.poly(v.pts(['brow_f', 'temple_f', 'cheek_f', 'jowl_f', 'stop_f']), F1)
    # muzzle mass
    p.poly(v.pts(['stop_n', 'stop_c', 'stop_f', 'bridge_f', 'nose_f', 'lip_f', 'chin', 'mouth_n', 'jowl_n']), F2)
    # under-jaw
    p.poly(v.pts(['mouth_n', 'chin', 'lip_c', 'lip_f', (3.0, 6.6, 8.0), 'throat', 'jaw_n']), F1)
    # near side of the muzzle: silver/cream, lit
    p.poly(v.pts(['stop_n', 'bridge_n', 'nose_n', 'lip_n', 'mouth_n', 'jowl_n', 'eye_in_n']), CREAM)
    p.poly(v.pts(['jowl_n', 'mouth_n', 'jaw_n', 'cheek_n']), F4)
    # bridge: the top plane of the muzzle
    p.poly(v.pts(['stop_n', 'stop_c', 'stop_f', 'bridge_f', 'nose_top', 'bridge_n']), F3)
    p.poly(v.pts(['stop_n', 'stop_c', 'nose_top', 'bridge_n']), CREAM if style.get('silver_bridge') else F4)
    # nose pad
    p.poly(v.pts(['nose_top', 'nose_f', 'nose_bot', 'nose_n', 'bridge_n']), INK)
    # mouth line and lip
    p.line(v.pts(['lip_c', 'lip_n', (-3.0, 4.4, 11.0), 'mouth_n']), INK, 0.55)
    # near ear: outer rim lit, the cup dark with a warm inside
    p.poly(v.pts(['ear_f0_n', 'ear_tip_n', 'ear_b0_n', (-6.2, -3.0, -1.0)]), F3)
    p.poly(v.pts([(-3.0, -6.4, 0.8), (-6.7, -10.8, -1.2), (-7.2, -3.8, -0.4)]), F0)
    p.poly(v.pts([(-3.8, -6.2, 0.8), (-6.5, -9.4, -1.0), (-6.6, -4.6, -0.4)]), PINK)
    if style.get('notch', False):        # a bite out of the near ear's outer edge
        a = v.pt((-7.0, -8.4, -1.0))
        p.dot(a, 0.8, 0)
    # brows and eyes
    for side, near in (('n', True), ('f', False)):
        ei, eo, ec = P['eye_in_' + side], P['eye_out_' + side], P['eye_' + side]
        p.line([ei, eo], INK, 1.3 if near else 1.0)
        dx, dy = eo[0] - ei[0], eo[1] - ei[1]
        # almond: upper lid arched, lower lid flatter
        k = 1.0 if near else 0.8
        up = (ec[0] - 0.2, ec[1] - 1.25 * k)
        lo = (ec[0] + 0.2, ec[1] + 0.75 * k)
        p.poly([ei, up, eo, lo], AMB)
        p.line([ei, up, eo], INK, 0.8)
        p.dot((ec[0] + 0.12 * dx, ec[1] - 0.15), 0.6 if near else 0.5, INK)
    # brow ridge shadow over the near eye
    p.line(v.pts(['brow_n', 'stop_c']), F2, 0.8)


def paint_body(p, style):
    """Shoulders in a turned-up oilskin, a strong neck with a fur mane, the
    harness strap with its brass ring. Screen coordinates."""
    nl, nr = style.get('neck', (15.5, 30.5))
    top = style.get('shoulder', 35.5)
    # neck: as wide as the cheeks, darker under the jaw
    p.poly([(nl - 3.5, 22), (nr, 24), (nr + 1.5, top + 4), (nl - 1.0, top + 4)], F2)
    p.poly([(nr - 4.5, 26), (nr, 24), (nr + 1.5, top + 4), (nr - 3.5, top + 4)], F1)
    # chest mane: pale fur in the coat's open V
    p.poly([(nl + 1.0, 30), (nr - 3.0, 29), (nr - 2.0, top + 2), (24.5, 47.5), (21.5, 47.5), (nl + 1.5, top + 2)], F3)
    p.poly([(nl + 3.5, top + 0.5), (nr - 5.0, top), (22.5, 45)], CREAM)
    p.poly([(nl + 1.0, 30), (nl + 4.0, 29.5), (nl + 3.0, top + 1), (nl + 1.5, top + 2)], F4)
    # oilskin: near shoulder (left) lit, the far shoulder turned away
    coat = [(-2, 48), (-2, top + 5.5), (4, top + 1.5), (nl - 1.5, top - 1.5), (nl + 2.5, top + 3.5),
            (21.5, 48)]
    p.poly(coat, O2)
    p.poly([(-2, top + 5.5), (4, top + 1.5), (nl - 1.5, top - 1.5), (nl - 0.5, top + 0.5), (5, top + 3.5),
            (-2, top + 8)], O3)
    p.poly([(-2, 48), (-2, top + 9), (8, top + 6), (11, 48)], O1)
    far = [(24.5, 48), (nr - 0.5, top + 3.5), (nr + 2.5, top - 1.5), (40, top + 1.0), (50, top + 4.5),
           (50, 48)]
    p.poly(far, O1)
    p.poly([(nr + 2.5, top - 1.5), (40, top + 1.0), (50, top + 4.5), (50, top + 6.5), (40, top + 3.2),
            (nr + 1.5, top + 1.0)], O2)
    p.poly([(28, 48), (nr + 0.5, top + 5), (33, top + 8), (34, 48)], O0)
    # collar edges
    p.line([(nl - 1.5, top - 1.5), (nl + 2.5, top + 3.5), (21.5, 48)], O0, 0.8)
    p.line([(nr + 2.5, top - 1.5), (nr - 0.5, top + 3.5), (24.5, 48)], O0, 0.8)
    # harness strap from the near shoulder across the chest, a brass ring
    p.line([(9.5, top + 1.5), (14, 48)], O0, 1.6)
    ring = (12.2, top + 7.6)
    p.dot(ring, 1.9, O3)
    p.dot(ring, 0.9, O0)
    p.dot((ring[0] - 0.9, ring[1] - 0.9), 0.5, HI)


def render(view_args, style):
    v = View(**view_args)
    p = Paint()
    paint_body(p, style)
    paint_head(v, p, style)
    return v, p


def to_rgb(img, scale=1):
    pal = [hexrgb(c) for c in PAL]
    im = Image.new('RGB', (N, N))
    im.putdata([pal[c] if c else (255, 0, 255) for r in img for c in r])
    return im.resize((N * scale, N * scale), Image.NEAREST) if scale != 1 else im


DARKER = {F1: F0, F2: F0, F3: F1, F4: F2, CREAM: F3, O1: O0, O2: O0, O3: O1, PINK: F0, AMB: INK}


def outline(img):
    """Selective outline (style guide 3): ink where the figure meets the
    background on its right or lower side, the local darkest tone on its
    upper or left side."""
    src = [r[:] for r in img]
    for y in range(N):
        for x in range(N):
            c = src[y][x]
            if not c:
                continue
            def e(dx, dy):
                xx, yy = x + dx, y + dy
                return 0 <= xx < N and 0 <= yy < N and src[yy][xx] == 0
            if e(1, 0) or e(0, 1) or e(1, 1):
                img[y][x] = INK
            elif e(-1, 0) or e(0, -1):
                img[y][x] = DARKER.get(c, c) if c not in (F3, F4, CREAM, O3) else c
    return img


CHARS = ' k.abcdewopqrYPH'


def stamp(img, v, style):
    """Hand-placed pixels the 8x reduction cannot carry: the eyes (amber
    with a pupil looking ahead, an ink upper lid with the outer corner up),
    the nose's wet highlight."""
    def put(x, y, c):
        if 0 <= x < N and 0 <= y < N:
            img[y][x] = c
    ex, ey = v.P['eye_n']
    x, y = int(ex), int(ey)
    for dx, dy, c in style.get('eye_n', [(-2, -2, INK), (-1, -1, INK), (0, -1, INK), (1, -1, INK),
                                         (-1, 0, AMB), (0, 0, AMB), (1, 0, INK), (2, 0, INK)]):
        put(x + dx, y + dy, c)
    ex, ey = v.P['eye_f']
    x, y = int(ex), int(ey)
    for dx, dy, c in style.get('eye_f', [(-1, -1, INK), (0, -1, INK), (1, -1, INK), (-1, 0, AMB), (0, 0, AMB), (1, 0, INK)]):
        put(x + dx, y + dy, c)
    nx, ny = v.P['nose_top']
    put(int(nx) - 1, int(ny), HI)
    return img


def frame(img):
    for y in range(N):
        for x in range(N):
            if not img[y][x]:
                img[y][x] = BG
            if x in (0, N - 1) or y in (0, N - 1):
                img[y][x] = INK
    for x, y in ((1, 1), (N - 2, 1), (1, N - 2), (N - 2, N - 2)):
        img[y][x] = INK
    return img


def construction(v, path, scale=10):
    """Guide drawing: braincase ellipse, muzzle box, eye line, ear triangles,
    landmarks."""
    im = Image.new('RGB', (N * scale, N * scale), (236, 232, 222))
    d = ImageDraw.Draw(im)

    def P(p):
        return (p[0] * scale, p[1] * scale)
    d.polygon([P(q) for q in v.ell((0, -1.6, -1.0), (6.6, 5.6, 7.4))], outline=(120, 120, 140))
    box = ['stop_n', 'stop_f', 'bridge_f', 'bridge_n']
    d.polygon([P(v.P[k]) for k in box], outline=(200, 80, 60))
    for a, b in (('bridge_n', 'lip_n'), ('lip_n', 'mouth_n'), ('mouth_n', 'stop_n'), ('lip_n', 'lip_f'),
                 ('bridge_f', 'lip_f'), ('lip_f', 'mouth_f'), ('chin', 'lip_c'), ('chin', 'mouth_n'),
                 ('eye_in_n', 'eye_out_n'), ('eye_in_f', 'eye_out_f'), ('eye_out_n', 'eye_out_f'),
                 ('crown', 'stop_c'), ('stop_c', 'nose_tip'), ('jaw_n', 'throat'), ('cheek_n', 'ruff_n'),
                 ('ruff_n', 'ruff_lo_n')):
        d.line([P(v.P[a]), P(v.P[b])], fill=(200, 80, 60), width=2)
    for s in ('n', 'f'):
        d.polygon([P(v.P['ear_f0_' + s]), P(v.P['ear_tip_' + s]), P(v.P['ear_b0_' + s])], outline=(60, 90, 160))
    for k, (x, y) in v.P.items():
        d.ellipse([x * scale - 3, y * scale - 3, x * scale + 3, y * scale + 3], fill=(30, 30, 30))
    im.save(path)


CANDIDATES = {
    'H': (dict(yaw=33, pitch=13, roll=6, scale=1.58, sx=1.1, cx=22.0, top=1.5),
          dict(silver_bridge=False, neck=(15.5, 32), ruff=0.8, shoulder=36.5)),
    # Elder Maro: an old, heavy head: broad skull, short blunt deep muzzle, low wide-set ears, big ruff
    'MARO': (dict(yaw=33, pitch=13, roll=6, scale=1.58, sx=1.1, cx=22.0, top=3.0,
                  head=dict(muzzle=0.82, mw=1.2, mdepth=1.2, skull_w=1.12, ear=0.78, ear_spread=1.15)),
             dict(silver_bridge=True, neck=(15.0, 32.5), ruff=1.2, shoulder=36.5)),
    # Elder Ash: lean and long: narrow skull, long fine muzzle, tall close ears, a notched ear
    'ASH': (dict(yaw=44, pitch=10, roll=-3, scale=1.58, sx=1.0, cx=22.0, top=1.0,      # turned further, head level
                 head=dict(muzzle=1.18, mw=0.85, mdepth=0.88, skull_w=0.9, ear=1.22, ear_spread=0.9)),
            dict(silver_bridge=False, neck=(16.5, 30.5), ruff=0.75, shoulder=36.5, notch=True)),
    'G': (dict(yaw=33, pitch=13, roll=6, scale=1.44, cx=22.0, top=3.0), dict(silver_bridge=False, neck=(16.5, 31), ruff=0.8)),
    'F': (dict(yaw=44, pitch=8, roll=5, scale=1.44, cx=21.5), dict(silver_bridge=False, neck=(16, 30.5), ruff=0.9)),
    'D': (dict(yaw=36, pitch=12, roll=6, scale=1.44, cx=22.0), dict(silver_bridge=False, neck=(16.5, 30.5), ruff=0.9)),
    'E': (dict(yaw=30, pitch=14, roll=7, scale=1.42, cx=22.5, top=3.5), dict(silver_bridge=False, neck=(16.5, 31), ruff=0.85)),
    'A': (dict(yaw=40, pitch=10), dict(silver_bridge=False)),
    'B': (dict(yaw=52, pitch=6, roll=-4, scale=1.48, cx=20.5), dict(silver_bridge=False, neck=(15, 30))),
    'C': (dict(yaw=30, pitch=14, roll=3, scale=1.52, cx=22.5), dict(silver_bridge=False, neck=(15.5, 31.5))),
}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/osk'
    os.makedirs(out, exist_ok=True)
    for name, (va, st) in CANDIDATES.items():
        v, p = render(va, st)
        construction(v, os.path.join(out, f'construct_{name}.png'))
        img = frame(stamp(outline(p.reduce_avg() if os.environ.get('AVG') else p.reduce()), v, st))
        to_rgb(img, 8).save(os.path.join(out, f'cand_{name}_8x.png'))
        pal = [hexrgb(c) for c in PAL]
        big = p.im.copy()
        big.putpalette([c for rgb in pal for c in rgb])
        big.convert('RGB').save(os.path.join(out, f'paint_{name}_hi.png'))
        with open(os.path.join(out, f'cand_{name}.txt'), 'w') as f:
            f.write('\n'.join(''.join(CHARS[c] for c in r) for r in img) + '\n')
        to_rgb(img, 2).save(os.path.join(out, f'cand_{name}_2x.png'))
