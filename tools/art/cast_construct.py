#!/usr/bin/env python3
"""Dialogue portraits for the cast: humanhead.py armature -> flat planes at
8x -> 48x48 -> hand-placed eyes, brows, mouth -> per-face pixel edits.

    python3 tools/art/cast_construct.py            writes assets/portraits/<key>.png
    python3 tools/art/cast_construct.py OUTDIR     also previews (8x, hi-res planes, sheet)

Osk (and Elder Maro, his recolour) come from osk_portrait.py instead.
Palette layout of every human face (style guide ramps, per character colours
from the field sprites):
  1 ink, 2 window navy, 3 deep (hair or cloth shadow), 4-7 skin shadow ->
  highlight, 8-10 hair dark -> light, 11-13 clothes dark -> light,
  14 accent (brass, braid, trim), 15 white.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from PIL import Image, ImageChops, ImageDraw  # noqa: E402
import humanhead as HH
import hand_faces as HF  # noqa: E402
import wolfhead as WH  # noqa: E402

S, N = 8, 48
INK, BG, DEEP = 1, 2, 3
S0, S1, S2, S3 = 4, 5, 6, 7
H0, H1, H2 = 8, 9, 10
C0, C1, C2 = 11, 12, 13
ACC, WHITE = 14, 15
NAVY = '#424c66'                    # portrait backdrop: slate, so navy coats stand off it (was the box navy #203058)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def palette(skin, hair, cloth, accent, white='#f4f0e6', deep='#141020'):
    return ['#181018', NAVY, deep] + list(skin) + list(hair) + list(cloth) + [accent, white]


# ---------------------------------------------------------------------------
class View:
    def __init__(self, face, yaw=22, pitch=4, roll=0, scale=1.4, top=3.0, cx=25.5):
        self.yaw, self.pitch, self.roll, self.s = yaw, pitch, roll, scale
        self.face = face
        L = HH.landmarks(face)
        raw = {k: WH.turn(p, yaw, pitch, roll) for k, p in L.items()}
        SK = HH.skull(face)
        c3 = WH.turn(SK[0], yaw, pitch, roll)
        top_y = c3[1] - SK[1][1]
        self.o = (cx - scale * raw['bridge'][0] + scale * 0.0, top - scale * top_y)
        self.o = (cx - scale * c3[0] - scale * 2.0, self.o[1])
        self.P = {k: self.sc(x, y) for k, (x, y, z) in raw.items()}
        self.Z = {k: z for k, (x, y, z) in raw.items()}

    def sc(self, x, y):
        return (self.o[0] + self.s * x, self.o[1] + self.s * y)

    def pt(self, p3):
        x, y, _ = WH.turn(p3, self.yaw, self.pitch, self.roll)
        return self.sc(x, y)

    def pts(self, names):
        return [self.P[n] if isinstance(n, str) else self.pt(n) for n in names]

    def ell(self, c, r, ylim=None, n=40):
        """Screen hull of an ellipsoid; ylim: keep only points with head-space y < ylim."""
        pts = []
        for i in range(n):
            th = math.pi * i / (n - 1)
            for j in range(n):
                ph = 2 * math.pi * j / n
                p = (c[0] + r[0] * math.sin(th) * math.cos(ph), c[1] + r[1] * math.cos(th),
                     c[2] + r[2] * math.sin(th) * math.sin(ph))
                if ylim is not None and p[1] > ylim:
                    continue
                pts.append(self.pt(p))
        return WH.hull(pts)


class Paint:
    def __init__(self):
        self.im = Image.new('P', (N * S, N * S), 0)
        self.masks = {}

    def _mask(self, pts):
        m = Image.new('L', (N * S, N * S), 0)
        ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in pts], fill=255)
        return m

    def mask(self, tag):
        return self.masks.get(tag) or Image.new('L', (N * S, N * S), 0)

    def fill(self, pts, col, tag=None, clip=None, under=None):
        """clip: a tag (or list) the fill must stay inside; under: a tag it must stay out of."""
        m = self._mask(pts) if not isinstance(pts, Image.Image) else pts
        if clip:
            cm = Image.new('L', m.size, 0)
            for t in ([clip] if isinstance(clip, str) else clip):
                cm = ImageChops.lighter(cm, self.mask(t))
            m = ImageChops.multiply(m, cm)
        if under:
            for t in ([under] if isinstance(under, str) else under):
                m = ImageChops.subtract(m, self.mask(t))
        self.im.paste(col, (0, 0, N * S, N * S), m)
        if tag:
            self.masks[tag] = ImageChops.lighter(self.mask(tag), m)
        return m

    def line(self, pts, col, w=1.0, clip=None):
        m = Image.new('L', (N * S, N * S), 0)
        ImageDraw.Draw(m).line([(x * S, y * S) for x, y in pts], fill=255, width=max(1, int(w * S)))
        return self.fill(m, col, clip=clip)

    def blob(self, pts, ramp, tag, shift=1.0, hi=None, clip=None):
        """Cel-shaded mass lit from the upper left: dark, then mid offset
        up-left, then light offset further, each inside the shape."""
        d, m, l = ramp
        self.fill(pts, d, tag=tag, clip=clip)
        mv = [(x - shift, y - shift) for x, y in pts]
        self.fill(mv, m, clip=tag)
        cx = sum(x for x, _ in pts) / len(pts)
        cy = sum(y for _, y in pts) / len(pts)
        lv = [(cx + (x - cx) * 0.62 - 2.2 * shift, cy + (y - cy) * 0.62 - 2.2 * shift) for x, y in pts]
        self.fill(lv, l, clip=tag)
        if hi is not None:
            hv = [(cx + (x - cx) * 0.3 - 3.6 * shift, cy + (y - cy) * 0.3 - 3.6 * shift) for x, y in pts]
            self.fill(hv, hi, clip=tag)

    def reduce(self):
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


# ---------------------------------------------------------------------------
# Body: shoulders and collar (screen space). Shoulder line ~y 36 for every face.
def body(p, kind='coat', top=37.0, neck=(17.0, 30.0), open_v=True, lapel=True, wide=0.0):
    """Shoulders sloping up into a neck about two thirds of the head's width."""
    nl, nr = neck
    f = 1.5     # the neck leans forward: the head sits ahead of the shoulders, toward the facing side
    p.fill([(nl + f, 22), (nr + f, 22), (nr + 0.6, top + 5), (nl - 0.6, top + 5)], S1, tag='neck')
    p.fill([(nr + f - 3.6, 22), (nr + f, 22), (nr + 0.6, top + 5), (nr - 2.8, top + 5)], S0, clip='neck')
    lw = -2 - wide
    coat = [(lw, 48), (lw, top + 5), (4, top + 0.6), (10, top - 1.4), (nl - 0.5, top - 3.0), (nr + 0.5, top - 3.0),
            (37, top - 1.4), (44, top + 0.8), (50 + wide, top + 3.5), (50 + wide, 48)]
    p.fill(coat, C1, tag='coat')
    p.fill([(lw, top + 5), (4, top + 0.6), (10, top - 1.4), (nl - 0.5, top - 3.0), (nl + 0.5, top - 1.0),
            (10, top + 1.0), (4, top + 2.8), (lw, top + 7.5)], C2, clip='coat')          # lit near shoulder top
    p.fill([(nr + 1.0, top - 1.0), (37, top + 0.8), (50 + wide, top + 6), (50 + wide, 48), (30, 48)], C0,
           clip='coat')                                                                 # far side in shadow
    p.fill([(lw, 48), (lw, top + 10), (6, top + 8), (9, 48)], C0, clip='coat')          # near arm's underside
    if open_v:
        p.fill([(nl + 1.0, top - 2.5), (nr - 1.0, top - 2.5), (24.2, 47.5), (23.0, 47.5)], S1, tag='chest')
        p.fill([(nr - 3.0, top - 2.5), (nr - 1.0, top - 2.5), (24.2, 47.5)], S0, clip='chest')
    if lapel:
        p.line([(nl - 0.5, top - 2.6), (23.0, 47.5)], C2, 0.8)
        p.line([(nr + 0.5, top - 2.6), (24.6, 47.5)], C0, 0.8)


def epaulettes(p, top=37.0):
    p.fill([(3.0, top + 1.0), (10.5, top - 1.6), (11.5, top + 0.6), (4.0, top + 3.2)], ACC)
    p.fill([(36.0, top - 1.6), (43.5, top + 0.4), (43.0, top + 2.6), (35.5, top + 0.4)], ACC)
    p.line([(4.0, top + 3.2), (11.5, top + 0.6)], C0, 0.6)


# ---------------------------------------------------------------------------
def backhair(v, p, spec):
    """Long hair falls behind the neck and shoulders: painted before the body."""
    if spec.get('hair') == 'long':
        p.blob(v.pts(['temple_n', (-8.4, -3.0, -1.0), (-9.8, 6.0, -4.0), (-9.6, 15.0, -5.0), (-3.0, 17.5, -5.0),
                      (3.0, 16.0, -5.0), (8.0, 12.0, -4.0), (8.4, 2.0, -2.0), 'temple_f']), (H0, H1, H2), 'hairback', 0.8)


def head(v, p, spec):
    """Skin, features and hair planes for one face. spec: dict of options."""
    P = v.P
    hair = spec.get('hair', 'short')
    HR = (H0, H1, H2)
    # skull: hair cap (or skin when bald)
    sk_c, sk_r = HH.skull(v.face)
    grow = spec.get('hair_vol', 0.6)
    ry = sk_r[1] + grow - (0.8 if hair == 'bald' else 0.0)
    skull = v.ell((sk_c[0], sk_c[1] + (0.8 if hair == 'bald' else 0.0), sk_c[2]),
                  (sk_r[0] + grow, ry, sk_r[2] + grow), ylim=3.0)
    if hair in ('bald', 'balding'):
        p.blob(skull, (S0, S1, S2), 'skull', 1.0, hi=S3)
    elif hair in ('hood', 'veil', 'wimple'):
        pass
    else:
        p.blob(skull, HR, 'hair', 1.0)
    if hair == 'bun':
        bc = spec.get('bun_at', (-1.0, -10.6, -7.0))
        p.blob(v.ell(bc, (3.8, 3.6, 3.4)), HR, 'hair', 0.7)
    if hair in ('hood', 'veil', 'wimple'):
        VR = spec.get('veil_ramp', (C0, C1, C2))
        big = v.ell((sk_c[0], sk_c[1] + 0.5, sk_c[2] - 0.3), (sk_r[0] + 1.6, sk_r[1] + 1.4, sk_r[2] + 1.2), ylim=2.0)
        dl = spec.get('drape', 22.0)
        flare = 1.0 + (dl - 10.0) * 0.06
        drape = v.pts([(-9.4, 0.0, 0.0), (-10.4, 8.0, -2.0), (-10.0 * flare, dl, -2.0), (10.0 * flare, dl, -2.0),
                       (10.2, 6.0, -1.0), (9.2, 0.0, 0.0)])
        p.blob(WH.hull(big + drape), VR, 'veil', 1.0)
        # folds: two dark creases falling from the crown, a lit edge on the near side
        for pts, col in (([(-6.4, -9.0, 4.0), (-8.6, 0.0, 0.6), (-9.4, dl - 2.0, -1.0)], VR[0]),
                         ([(-3.2, -11.4, 4.0), (-7.2, -4.0, 3.0), (-6.4, dl - 1.0, 1.0)], VR[0]),
                         ([(-4.8, -10.6, 4.4), (-8.4, -3.0, 2.0), (-8.8, dl - 3.0, 0.0)], VR[2])):
            p.line(v.pts(pts), col, 0.8, clip='veil')
    # ear (near side), under the hair edge
    if hair not in ('hood', 'veil', 'wimple', 'long'):
        p.fill(v.pts(['ear_top_n', 'ear_back_n', (-7.6, 3.0, -2.0), 'ear_bot_n', (-6.6, 3.2, 0.6),
                      (-6.8, -1.0, 0.4)]), S1, tag='ear')
        p.fill(v.pts([(-7.2, -0.6, -0.8), (-7.6, 1.6, -1.8), (-7.0, 3.2, -0.8), (-6.8, 1.0, -0.2)]), S0, clip='ear')
    # the face
    face = WH.hull(v.pts(['fore_n', 'hairline', 'fore_f', 'temple_n', 'temple_f', 'cheek_n', 'cheek_f',
                          'jaw_n', 'jaw_f', 'jaw_f_n', 'jaw_f_f', 'chin', 'chin_lo', 'nose_tip']))
    p.fill(face, S2, tag='face')
    p.fill(v.pts(['jaw_n', 'jaw_f_n', 'chin_lo', 'jaw_f_f', 'jaw_f', (4.0, 13.0, 0.0), (-4.0, 13.0, 0.0)]), S0,
           clip='neck', under='face')                                                  # the jaw's shadow on the neck
    if hair == 'bald':
        p.fill(v.pts(['ear_top_n', 'ear_back_n', (-7.6, 3.0, -2.0), 'ear_bot_n', (-6.6, 3.2, 0.6),
                      (-6.8, -1.0, 0.4)]), S1, tag='ear')
        p.fill(v.pts([(-7.2, -0.6, -0.8), (-7.6, 1.6, -1.8), (-7.0, 3.2, -0.8), (-6.8, 1.0, -0.2)]), S0, clip='ear')
    # far plane: past the far eye's outer corner, turned from the light
    p.fill(v.pts(['brow_out_f', 'temple_f', 'cheek_f', 'jaw_f', 'jaw_f_f', 'cheek_lo_f', 'eye_out_f']), S1,
           clip='face')
    # under the cheekbone and the jaw on the near side
    if spec.get('age', 0) >= 1:     # hollows under the cheekbone come with age
        p.fill(v.pts(['cheek_n', 'jaw_n', 'jaw_f_n', 'cheek_lo_n']), S1, clip='face')
    p.fill(v.pts(['jaw_n', 'jaw_f_n', 'chin_lo', (0.0, 12.0, 4.0), (-5.0, 9.0, -0.5)]), S0, clip='face')
    # forehead and cheek highlight
    p.fill(v.pts([(-1.0, -7.4, 7.6), (-4.6, -7.0, 6.2), (-5.4, -4.6, 5.0), (-2.4, -4.2, 8.4)]), S3, clip='face')
    # nose: far side and the shadow under it
    p.fill(v.pts(['bridge', 'nose_tip', 'nose_base', 'alar_f', (1.2, 0.0, 9.0)]), S1, clip='face')
    p.fill(v.pts(['alar_n', 'nose_base', 'alar_f', (0.0, 5.0, 9.6)]), S0, clip='face')
    p.line(v.pts(['bridge', (0.0, 2.6, 10.8)]), S3, 0.7, clip='face')
    # eye sockets (soft)
    for s in ('n', 'f'):
        p.fill(v.pts(['eye_in_' + s, 'brow_in_' + s, 'brow_' + s, 'eye_out_' + s,
                      (3.2 if s == 'f' else -3.2, -0.2, 7.6)]), S1, clip='face')
    # age lines
    if spec.get('age', 0) >= 1:
        p.line(v.pts(['alar_n', (-2.8, 6.8, 7.6)]), S1, 0.6, clip='face')
    if spec.get('age', 0) >= 2:
        p.line(v.pts([(-2.0, -5.6, 8.6), (2.0, -5.6, 8.6)]), S1, 0.5, clip='face')
        p.line(v.pts([(-5.2, -0.8, 6.2), (-6.0, 0.4, 5.2)]), S1, 0.5, clip='face')
    if hair == 'wimple':
        for band in ([(-6.6, -8.8, 5.4), (0.0, -9.8, 8.2), (6.6, -8.8, 5.4), (6.8, -5.6, 5.0), (0.0, -6.2, 9.0),
                      (-6.8, -5.6, 5.0)],
                     [(-7.2, -6.0, 4.0), (-5.4, -5.6, 6.2), (-4.8, 3.0, 6.8), (-3.4, 9.0, 7.0), (-6.4, 8.0, 1.6),
                      (-7.4, 0.0, 3.0)],
                     [(7.2, -6.0, 4.0), (5.6, -5.6, 6.0), (5.0, 3.0, 6.4), (3.6, 9.0, 7.0), (6.4, 8.0, 1.6),
                      (7.4, 0.0, 3.0)]):
            p.fill(v.pts(band), WHITE, tag='wband')
        p.fill(v.pts([(4.6, -5.6, 6.0), (7.2, -6.0, 4.0), (7.4, 0.0, 3.0), (6.4, 8.0, 1.6), (3.6, 9.0, 7.0),
                      (5.0, 3.0, 6.4)]), C2, clip='wband')
    # beard
    beard = spec.get('beard')
    if beard:
        BR = spec.get('beard_ramp', HR)
        lo = 13.8 if beard == 'spade' else 12.2
        p.blob(v.pts(['cheek_lo_n', 'jaw_n', (-5.2, 9.4, 2.0), (-4.0, 10.6, 3.0), (-2.2, 11.4, 4.6),
                      (-1.0, lo - 0.6, 5.8), (0.0, lo, 6.4), (1.4, lo - 1.2, 6.0), (2.6, 11.0, 5.0),
                      (3.6, 10.6, 4.0), 'jaw_f', 'cheek_lo_f', 'mouth_f', 'lip_up', 'mouth_n']), BR, 'beard', 0.7)
        p.line(v.pts([(-4.6, 6.0, 5.6), (-3.4, 9.6, 5.8), (-1.2, 11.0, 7.0)]), BR[2], 0.6, clip='beard')
        p.line(v.pts([(1.0, 8.0, 8.6), (0.6, 11.6, 6.8)]), BR[2], 0.5, clip='beard')
        p.blob(v.pts([(-3.2, 5.6, 8.0), (0.0, 5.0, 9.6), (3.2, 5.6, 8.0), (2.6, 6.6, 8.4), (0.0, 6.0, 9.6),
                      (-2.6, 6.6, 8.4)]), BR, 'beard', 0.4)
    # front hair
    if hair in ('short', 'long', 'bun', 'spiky', 'cap_under'):
        sweep = spec.get('fringe', [(-6.0, -4.4, 4.8), (-5.4, -6.6, 6.4), (-2.0, -6.6, 8.2), (1.0, -7.4, 8.0),
                                    (4.0, -6.4, 6.8), (6.4, -4.8, 4.0), (6.6, -8.4, 3.0), (0.0, -10.4, 4.6),
                                    (-6.4, -8.4, 3.0)])
        p.blob(v.pts(sweep), HR, 'hair', 0.8)
        if hair in ('short', 'spiky', 'bun', 'cap_under'):
            # sideburn down to the ear top
            p.fill(v.pts([(-6.4, -4.6, 3.4), (-6.8, -1.0, 1.8), (-6.0, -0.8, 2.8), (-5.6, -4.0, 4.4)]), H0)
    if hair in ('short', 'long', 'bun', 'spiky', 'cap_under', 'balding'):
        # strands: two lit locks on the near-top, dark partings between, all following the skull
        for xo, col in ((-5.6, H0), (-3.6, H2), (-1.6, H0), (0.6, H2), (3.0, H0)):
            p.line(v.pts([(xo * 0.5, -12.4, 0.0), (xo * 0.85, -10.6, 4.6), (xo, -7.6, 7.4)]), col, 0.8, clip='hair')
    if hair == 'long':
        for xo, col in ((-7.6, H0), (-8.4, H2)):
            p.line(v.pts([(xo, -5.0, 2.0), (xo - 0.4, 2.0, -0.4), (xo + 0.2, 10.0, -2.0)]), col, 0.8, clip='hair')
        p.blob(v.pts([(-7.4, -6.0, 3.0), (-6.2, -8.6, 5.0), (-2.0, -9.0, 7.0), (-0.6, -6.4, 8.4),
                      (-4.8, -4.8, 6.2), (-7.0, -1.0, 2.6), (-8.0, 4.0, -1.0), (-8.6, 2.0, -2.0)]), HR, 'hair', 0.8)
        p.blob(v.pts([(3.0, -8.6, 6.6), (6.6, -7.0, 4.2), (7.4, -1.0, 2.0), (6.8, 3.0, 1.6), (6.0, -3.0, 4.6),
                      (4.4, -6.4, 6.6)]), HR, 'hair', 0.8)
    if hair == 'spiky':
        spikes = []
        for i in range(9):
            a = math.pi * (0.95 + 0.9 * i / 8)
            r = 1.0 if i % 2 else 1.32
            spikes.append((sk_c[0] + 8.6 * r * math.cos(a) * 1.0, sk_c[1] - 1.5 + 9.6 * r * math.sin(a) * 1.0,
                           3.0))
        p.blob(v.pts(spikes + [(6.0, -6.0, 5.0), (-6.0, -6.0, 5.0)]), HR, 'hair', 0.8)
    if hair == 'balding':
        p.blob(v.pts([(-7.0, -5.4, 2.0), (-8.0, -2.0, -2.0), (-7.6, 3.0, -4.0), (-6.0, 4.0, -2.0),
                      (-6.6, -1.0, 1.0), (-6.4, -4.0, 2.4)]), HR, 'hair', 0.5)
    if hair == 'wimple':
        p.fill(v.pts([(-6.6, -8.0, 5.0), (0.0, -9.6, 7.6), (6.6, -8.0, 5.0), (7.6, 4.0, 2.0), (7.0, 13.0, 3.0),
                       (0.0, 15.6, 6.0), (-7.0, 13.0, 3.0), (-7.6, 4.0, 2.0)]), WHITE, tag='wimple', under='face')
        p.fill(v.pts([(4.0, -9.0, 5.0), (7.4, 4.0, 2.0), (5.0, 12.0, 3.0), (3.0, 12.6, 4.0)]), C2,
               clip='wimple', under='face')
    if hair in ('veil', 'hood', 'wimple'):
        VR = spec.get('veil_ramp', (C0, C1, C2))
        # the veil's front edge over the brow
        p.blob(v.pts([(-7.4, -4.0, 4.0), (-6.6, -8.6, 5.4), (0.0, -10.4, 7.8), (6.6, -8.6, 5.4), (7.4, -4.0, 4.0),
                      (6.0, -7.2, 6.4), (0.0, -8.6, 8.6), (-6.0, -7.2, 6.4)]), VR, 'veil', 0.6)
        if spec.get('veil_fringe'):
            p.blob(v.pts([(-5.6, -7.0, 6.4), (0.0, -8.4, 8.7), (5.6, -7.0, 6.4), (4.0, -5.6, 7.6), (1.0, -6.4, 8.8),
                          (-2.0, -5.4, 8.6), (-5.0, -5.8, 6.6)]), (H0, H1, H2), 'hair', 0.5)
        if spec.get('veil_rim') is not None:
            p.line(v.pts([(-6.2, -7.0, 6.4), (0.0, -8.4, 8.7), (6.2, -7.0, 6.4)]), spec['veil_rim'], 0.8)
    # hats
    hat = spec.get('hat')
    if hat == 'knit':
        KR = spec.get('hat_ramp', HR)
        p.blob(v.ell((0.0, -4.4, -0.6), (8.4, 8.6, 10.0), ylim=-5.2), KR, 'hat', 1.0)
        p.blob(v.pts([(-8.4, -5.4, 1.0), (0.0, -6.4, 10.4), (8.4, -5.4, 1.0), (8.4, -3.6, 1.0), (0.0, -4.4, 10.6),
                      (-8.4, -3.6, 1.0)]), KR, 'hat', 0.4)
    if hat == 'bicorne':
        p.blob(v.ell((0.0, -6.6, -0.5), (7.9, 6.4, 9.4), ylim=-6.2), (INK, DEEP, H0), 'hat', 0.8)
        p.blob(v.pts([(-13.0, -7.0, -2.0), (-8.0, -12.0, -1.0), (0.0, -16.6, 0.0), (8.0, -12.0, 1.0),
                      (13.0, -7.0, 2.0), (6.0, -8.6, 2.0), (0.0, -8.0, 2.0), (-6.0, -8.6, -2.0)]),
               (DEEP, INK, S0) if False else (INK, DEEP, H0), 'hat', 0.8)
        p.line(v.pts([(-13.0, -7.0, -2.0), (-6.0, -8.6, -2.0), (0.0, -8.0, 2.0), (6.0, -8.6, 2.0),
                      (13.0, -7.0, 2.0)]), ACC, 0.8)
        p.line(v.pts([(-13.0, -7.0, -2.0), (-8.0, -12.0, -1.0), (0.0, -16.6, 0.0)]), H0, 0.6)
        cx, cy = v.pt((-1.0, -11.0, 6.0))
        p.fill([(cx - 1.0, cy - 1.0), (cx + 1.0, cy - 1.0), (cx + 1.0, cy + 1.0), (cx - 1.0, cy + 1.0)], WHITE)
        p.fill([(cx - 0.4, cy - 0.4), (cx + 0.4, cy - 0.4), (cx + 0.4, cy + 0.4), (cx - 0.4, cy + 0.4)], ACC)
    if hat in ('peaked', 'proctor'):
        HRm = spec.get('hat_ramp', (INK, DEEP, H0))
        p.blob(v.ell((0.0, -6.4, -0.4), (8.2, 6.0, 9.6), ylim=-6.0), HRm, 'hat', 1.0)
        top = -10.6 if hat == 'peaked' else -11.6
        p.blob(v.pts([(-8.2, -6.0, 0.0), (-8.0, top, -1.0), (8.0, top, 1.0), (8.2, -6.0, 0.0), (0.0, -6.2, 9.8)]),
               HRm, 'hat', 0.8)
        if spec.get('hat_top') is not None:
            p.fill(v.pts([(-8.0, top, -1.0), (0.0, top - 0.8, 6.0), (8.0, top, 1.0), (0.0, top + 0.6, -8.0)]),
                   spec['hat_top'])
        if hat == 'peaked':
            p.fill(v.pts([(-6.0, -6.4, 6.4), (0.0, -6.0, 13.6), (6.0, -6.4, 6.4), (0.0, -7.2, 9.8)]), INK)  # peak
        else:       # proctor's cap: a stiff band and a lit top edge, no peak
            p.line(v.pts([(-8.2, -7.4, 0.0), (0.0, -7.6, 9.9), (8.2, -7.4, 0.0)]), H1, 0.6)
            p.line(v.pts([(-8.0, top, -1.0), (0.0, top - 0.4, 8.0), (8.0, top, 1.0)]), H1, 0.6)
        if spec.get('badge'):
            p.fill(v.pts([(-0.8, -9.2, 9.6), (0.8, -9.2, 9.6), (0.8, -7.8, 9.8), (-0.8, -7.8, 9.8)]), ACC)


# ---------------------------------------------------------------------------
# Brows, eyes and mouths per expression, as pixel offsets from the eye centre
# (near eye: dx to the right is toward the nose) and the mouth row.
BROW_N = {'neutral': [(-1, -2), (0, -3), (1, -3), (2, -3)],
          'happy': [(-1, -3), (0, -4), (1, -4), (2, -3)],
          'angry': [(-1, -4), (0, -4), (1, -3), (2, -2), (3, -2)],
          'sad': [(-1, -2), (0, -2), (1, -3), (2, -4)],
          'surprised': [(-1, -3), (0, -4), (1, -4), (2, -4)]}
BROW_F = {'neutral': [(0, -3), (1, -3)], 'happy': [(0, -4), (1, -3)], 'angry': [(0, -2), (1, -3)],
          'sad': [(0, -4), (1, -3)], 'surprised': [(0, -4), (1, -4)]}


def _eye_n(expr, eye, big):
    lo = [(0, 1, eye), (1, 1, eye), (-1, 1, S1), (2, 1, S1)] if big else []
    if expr == 'happy':           # a smiling, half-closed eye: the lower lid rises
        return [(-1, -1, S1), (0, -1, INK), (1, -1, INK), (2, -1, S1), (-1, 0, INK), (0, 0, eye), (1, 0, S2),
                (2, 0, INK), (0, 1, S2), (1, 1, S2)]
    if expr == 'angry':           # the upper lid drops over the white
        return [(-1, -1, INK), (0, -1, INK), (1, -1, INK), (2, -1, INK), (-1, 0, INK), (0, 0, eye), (1, 0, INK),
                (2, 0, S1)] + lo
    if expr == 'surprised':       # white above and round the iris
        return [(-1, -2, INK), (0, -2, INK), (1, -2, INK), (2, -2, INK), (-1, -1, WHITE), (0, -1, eye),
                (1, -1, WHITE), (-1, 0, WHITE), (0, 0, eye), (1, 0, INK), (2, -1, S1), (2, 0, S1), (0, 1, S2)]
    if expr == 'sad':             # the outer lid droops
        return [(-1, -1, S0), (0, -1, INK), (1, -1, INK), (2, -1, INK), (-1, 0, WHITE), (0, 0, eye), (1, 0, INK),
                (2, 0, S1)] + lo
    # resting eye: lid line, white, a 2x2 iris with a catchlight above the pupil
    return [(-1, -1, INK), (0, -1, INK), (1, -1, INK), (2, -1, INK), (-2, -1, S0), (-1, 0, WHITE), (0, 0, eye),
            (1, 0, WHITE), (2, 0, S2)] + ([(-1, 1, S1), (0, 1, INK), (1, 1, eye), (2, 1, S1)] if big else [])


def _eye_f(expr, eye):
    if expr == 'happy':
        return [(0, -1, INK), (1, -1, INK), (0, 0, S1), (1, 0, eye)]
    if expr == 'surprised':
        return [(0, -2, INK), (1, -2, INK), (0, -1, eye), (1, -1, WHITE), (0, 0, eye), (1, 0, INK)]
    if expr == 'angry':
        return [(0, -1, INK), (1, -1, INK), (0, 0, eye), (1, 0, INK), (-1, -1, INK)]
    return [(0, -1, INK), (1, -1, INK), (2, -1, INK), (0, 0, eye), (1, 0, INK), (0, 1, eye), (1, 1, S1)]


def _mouth(img, xs, y, shape, put, lip=True, col=S0):
    """xs: the mouth's pixel columns (near corner first)."""
    a, b = xs[0], xs[-1]
    mid = list(xs)[1:-1]
    if shape in ('happy', 'grin'):          # open smile: corners up, teeth, a dark lower edge
        put(a - 1, y - 1, col)
        put(b + 1, y - 1, col)
        for x in xs:
            put(x, y, INK)
        for x in mid:
            put(x, y, WHITE if shape == 'grin' or x != mid[-1] else INK)
        put(a, y, INK)
        put(b, y, INK)
        for x in mid:
            put(x, y + 1, INK if shape == 'happy' else col)
        return
    if shape == 'surprised':                # a small round open mouth
        cx = (a + b) // 2
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            put(cx + dx, y + dy, INK)
        put(cx, y + 2, S3)
        return
    if shape == 'angry':                    # bared teeth, corners down
        for x in xs:
            put(x, y, INK)
        for x in mid:
            put(x, y + 1, WHITE)
        put(a, y + 1, INK)
        put(b, y + 1, INK)
        for x in mid:
            put(x, y + 2, INK)
        put(a - 1, y + 2, col)
        put(b + 1, y + 2, col)
        return
    for x in xs:
        put(x, y, col)
    if shape == 'smile':
        put(a - 1, y - 1, col)
        put(b + 1, y - 1, col)
    elif shape == 'smirk':                  # one corner up (the far one)
        put(b + 1, y - 1, col)
    elif shape in ('stern', 'sad'):
        put(a - 1, y + 1, col)
        if shape == 'sad':
            put(b + 1, y + 1, col)
    elif shape == 'pursed':                 # a short, pressed mouth with lines at the corners
        put(a, y, S1)
        put(a - 1, y - 1, S1)
    elif shape == 'grimace':
        put(a - 1, y + 1, col)
        put(b + 1, y + 1, col)
        for x in mid:
            put(x, y, INK)
    if lip:
        for x in mid:
            put(x, y + 1, S3 if img[y + 1][x] in (S1, S2) else img[y + 1][x])


def stamp_features(img, v, spec, expr=None):
    """Eyes, brows, mouth and nostril as hand-placed pixels. expr: one of
    BROW_N's keys; None draws the face's own resting look (spec 'mood' for the
    brows and eyes, spec 'mouth' for the mouth shape)."""
    def put(x, y, c):
        if c is not None and 0 <= x < N and 0 <= y < N:
            img[y][x] = c
    mood = expr or spec.get('mood', 'neutral')
    eye = spec.get('eye', 12)
    brow = spec.get('brow', H0)
    ex, ey = v.P['eye_n']
    x, y = int(round(ex - 0.5)), int(round(ey - 0.5))
    for dx, dy, c in _eye_n(mood, eye, spec.get('big_eyes', True)):
        put(x + dx, y + dy, c)
    for dx, dy in BROW_N.get(mood, BROW_N['neutral']):
        put(x + dx, y + dy, brow)
    if spec.get('brow_thick'):
        for dx, dy in BROW_N.get(mood, BROW_N['neutral'])[1:]:
            put(x + dx, y + dy - 1, brow)
    fx, fy = v.P['eye_f']
    x, y = int(round(fx - 0.5)), int(round(fy - 0.5))
    for dx, dy, c in _eye_f(mood, eye):
        put(x + dx, y + dy, c)
    for dx, dy in BROW_F.get(mood, BROW_F['neutral']):
        put(x + dx, y + dy, brow)
    ax, ay = v.P['alar_n']
    put(int(round(ax)), int(round(ay - 0.5)), S0)
    mn, mf = v.P['mouth_n'], v.P['mouth_f']
    y = int(round((mn[1] + mf[1]) / 2 - 0.5)) + spec.get('mouth_dy', 0)
    w0 = int(round(mn[0])) - spec.get('mouth_w', 0)
    xs = list(range(w0, int(round(mf[0]))))
    shape = expr if expr in ('happy', 'surprised', 'angry', 'sad') else spec.get('mouth', 'neutral')
    if expr == 'neutral':
        shape = spec.get('mouth', 'neutral')
    _mouth(img, xs, y, shape, put, lip=spec.get('lip', True),
           col=INK if spec.get('ink_mouth') else spec.get('mouth_col', S0))
    if spec.get('age', 0) >= 3:             # crow's feet and a deeper fold
        x, y = int(round(ex - 0.5)), int(round(ey - 0.5))
        put(x - 2, y + 1, S0)
        put(x - 3, y, S1)


def outline(img):
    src = [r[:] for r in img]
    dark = {S1: S0, S2: S1, S3: S2, H1: H0, H2: H1, C1: C0, C2: C1, WHITE: C2}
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
                img[y][x] = dark.get(c, c) if c in (H0, C0, S0, DEEP) else c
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


# Coat folds: two broad wedge-shaped creases (one tone darker), not single-pixel hatching, which read as
# dither noise at 1x.
FOLD_WEDGES = [((9.0, 39.0), (4.0, 48.0), (10.5, 48.0)), ((38.0, 39.5), (34.0, 48.0), (39.5, 48.0))]


def cloth_folds(img):
    """Creases in the coat, so the bust is not one flat block: each wedge steps the cloth one tone darker."""
    from PIL import Image as _I, ImageDraw as _D
    dark = {C1: C0, C2: C1}
    m = _I.new('L', (N, N), 0)
    d = _D.Draw(m)
    for tri in FOLD_WEDGES:
        d.polygon(tri, fill=255)
    px = m.load()
    for y in range(N):
        for x in range(N):
            if px[x, y] and img[y][x] in dark and y > 36:
                img[y][x] = dark[img[y][x]]
    return img


def rims(img):
    """Edge light: the shoulder line under the outline one cloth tone lighter, and the
    back edge of the face (skin against the outline) lifted to the mid skin tone."""
    up = {C0: C1, C1: C2}
    for y in range(30, N - 1):
        for x in range(1, N - 1):
            if img[y][x] in up and img[y - 1][x] == INK and img[y - 2][x] == BG:
                img[y][x] = up[img[y][x]]
    for y in range(6, 36):
        for x in range(2, N - 2):
            if img[y][x] in (S0, S1) and img[y][x - 1] == INK and img[y][x - 2] == BG and img[y][x + 1] in (S0, S1, S2):
                img[y][x] = S2
    for y in range(18, 36):                  # form shadow on the underside of the jaw and chin
        for x in range(2, N - 2):
            if img[y][x] == S2 and img[y + 1][x] == INK and img[y - 1][x] in (S2, S3) \
                    and img[y + 2][x] not in (S0, S1, S2, S3):    # ink with skin under it is a mouth, not the jaw
                img[y][x] = S1
    return img


def edit(img, edits):
    """Hand edits: (y, x, string) with characters from EDIT_CHARS ('_' keeps)."""
    for y, x, s in edits:
        for i, ch in enumerate(s):
            if ch != '_':
                img[y][x + i] = EDIT_CHARS.index(ch)
    return img


EDIT_CHARS = ' k.Dsmlhabcxyz@W'     # 0..15: ink k, bg ., deep D, skin s m l h, hair a b c, cloth x y z, accent @, white W


# ---------------------------------------------------------------------------
# The cast. Colours from the field sprites (sprites.py PALETTES), stepped into
# hue-shifted ramps.
CAST = {
    'mira': dict(
        speakers=('Mira',),
        pal=palette(['#7a4030', '#b8704c', '#e2a07a', '#f6cca8'], ['#5a1e18', '#9a3a26', '#cc6040'],
                    ['#1e3a6e', '#2e5ca0', '#5a8cc8'], '#e0b040', deep='#3a1410'),
        face=HH.Face(jaw=0.92, chin=0.95, nose=0.85, length=0.92, width=1.0, crown=1.0, cheek=1.02, nose_w=0.9, square=-0.2), hair='long', eye=12, big_eyes=True,
        mouth='smile', body=dict(neck=(17.5, 29.5)), view=dict(yaw=20)),
    'pell': dict(
        speakers=('Pell',),
        pal=palette(['#8a5038', '#c8865e', '#ecb48a', '#fcdcbc'], ['#9c7428', '#d4b04c', '#f4dc84'],
                    ['#1e4a30', '#357050', '#5e9c6c'], '#c8c8dc', deep='#5c4418'),
        face=HH.Face(jaw=0.98, chin=0.82, nose=0.78, length=0.84, width=1.06, crown=1.12, cheek=0.94, nose_w=0.85, brow=-0.3, square=-0.3), hair='spiky', eye=11, big_eyes=True,
        mouth='grin', freckles=True, body=dict(neck=(18, 29)), view=dict(yaw=16)),
    'tamsin': dict(
        speakers=('Tamsin',),
        pal=palette(['#7a4a34', '#b67c58', '#dca680', '#f2caa4'], ['#1e1c28', '#3a3848', '#8e8ab0'],
                    ['#121626', '#2c3550', '#5a6684'], '#d8b048', deep='#0c0a12'),   # darker naval navy than Mira (ART_STYLE 2)
        face=HH.Face(jaw=0.94, chin=1.08, nose=1.0, length=0.98, width=0.98, crown=0.96, cheek=1.1, brow=0.3, jaw_drop=-0.4, square=0.5), hair='bun', eye=9, mouth='stern', brow_thick=True,
        body=dict(neck=(17.5, 29.5), open_v=False), white_collar=True, view=dict(yaw=24), epaulettes=True),
    'hob': dict(
        speakers=('Hob',),
        pal=palette(['#784032', '#b0704e', '#d89a76', '#f0c09c'], ['#4e200e', '#8c4220', '#c06c34'],
                    ['#2e1e16', '#5a3c26', '#86603c'], '#e8c050', deep='#2a2420'),
        face=HH.Face(jaw=1.16, chin=1.0, nose=1.15, length=1.0, width=1.1, crown=0.92, cheek=1.06, nose_w=1.25, jaw_drop=0.6, square=0.6), hair='balding', beard='short',
        age=1, eye=12, mouth='smile', mood='happy', body=dict(neck=(16.5, 30.5), wide=1.0), view=dict(yaw=12, pitch=2)),
    'corvane': dict(
        speakers=('Corvane', 'Admiral', 'Admiral Corvane'),
        pal=palette(['#6a3c34', '#a46c58', '#cc967e', '#e8bea4'], ['#6a6a76', '#a0a0ac', '#d4d4dc'],
                    ['#0e1230', '#26306e', '#48549c'], '#f4cc48', deep='#0c0a10'),
        face=HH.Face(jaw=0.94, chin=1.12, nose=1.25, length=1.1, width=0.95, crown=1.1, cheek=1.12, brow=0.6, nose_w=0.9, jaw_drop=-0.6), hair='short', hat='bicorne', age=2,
        eye=12, mouth='stern', mood='angry', lip=False, body=dict(neck=(17.5, 29.5), open_v=False), aiguillette=True, view=dict(yaw=24, top=6.0),
        epaulettes=True),
    'rhee': dict(
        speakers=('Rhee',),
        pal=palette(['#7a4634', '#b4785a', '#dca482', '#f4c8a6'], ['#6e6a6a', '#a6a0a0', '#d6d0cc'],
                    ['#4a1e38', '#7a3c5c', '#a8607e'], '#c8643c', deep='#6a2a18'),
        face=HH.Face(jaw=1.08, chin=0.9, nose=0.95, length=0.9, width=1.12, crown=0.94, cheek=1.0, nose_w=1.15, square=0.7), hair='bun',
        bun_at=(0.0, -12.6, -1.6), age=3, eye=DEEP, mouth='smile', mood='happy', body=dict(neck=(17.5, 29.5)), view=dict(yaw=12, roll=4),
        shawl=True),
    'teo': dict(
        speakers=('Teo',),
        pal=palette(['#6e3e2a', '#a86e4c', '#d29a72', '#eebe96'], ['#7a1e18', '#b03a2a', '#dc6a4a'],
                    ['#1e3e3c', '#3c7470', '#64a29a'], '#e0c070', deep='#2a1a14'),
        face=HH.Face(jaw=1.2, chin=1.05, nose=1.05, length=0.96, width=1.08, crown=0.9, cheek=1.0, nose_w=1.2, jaw_drop=0.8, square=1.0), hair='cap_under', hat='knit',
        eye=DEEP, mouth='grin', mouth_w=1, body=dict(neck=(16.5, 30.5)), view=dict(yaw=22, top=4.0)),
    'imogen': dict(                   # Corvane's daughter (epilogue roof): hand map, colours from field palette 47
        speakers=('Imogen',),
        pal=palette(['#8a5a48', '#c09078', '#dcac8c', '#f2ccae'], ['#1c161c', '#3c3038', '#6e6070'],
                    ['#16141c', '#2a2632', '#484456'], '#7c8498', deep='#0c0a10'),
        face=HH.Face(jaw=0.9, chin=0.95, nose=0.9, length=0.96, width=0.98, crown=1.0, cheek=0.96, nose_w=0.9), hair='long',
        eye=12, mouth='neutral', body=dict(neck=(17.5, 29.5)), view=dict(yaw=22)),
    'wren': dict(
        speakers=('Sister Wren',),
        pal=palette(['#7a4a3a', '#b8805e', '#e0aa86', '#f8d0b0'], ['#8a8a96', '#c4c4cc', '#f0f0f4'],
                    ['#1e3458', '#3a6496', '#6a96c4'], '#40c0b0'),
        face=HH.Face(jaw=0.9, chin=0.95, nose=0.9, length=0.96, width=0.98, crown=1.0, cheek=0.96, nose_w=0.9), hair='veil', veil_rim=ACC, drape=13.0,
        veil_ramp=(C1, H1, H2), eye=12, mouth='smile', mood='happy', body=dict(neck=(17.5, 29.5)), view=dict(yaw=22)),
    'sallow': dict(
        speakers=('Mother Sallow',),
        pal=palette(['#6a4430', '#a87454', '#d4a07a', '#eec49c'], ['#9a9aa0', '#d0d0d4', '#f4f4f0'],
                    ['#2a1c2c', '#5e4660', '#a084a4'], '#4c8c6c', deep='#24442e'),
        face=HH.Face(jaw=0.84, chin=1.12, nose=1.35, length=1.14, width=0.86, crown=1.06, cheek=1.12, brow=0.4, nose_w=1.0, jaw_drop=-0.8), hair='hood', veil_rim=H2, drape=11.0,
        age=3, eye=DEEP, mouth='pursed', mood='sad', mouth_dy=1, body=dict(neck=(17.5, 29.5)), view=dict(yaw=26, pitch=9, roll=5), shawl=True),
    'solenne': dict(
        speakers=('Solenne',),
        pal=palette(['#6e4438', '#a8766a', '#d2a28c', '#eec6ae'], ['#9a9898', '#d0ccc8', '#f6f2ec'],
                    ['#142a20', '#2c5a44', '#4e8a68'], '#d8b050'),
        face=HH.Face(jaw=0.9, chin=1.0, nose=1.1, length=1.02, width=0.96, crown=1.04, cheek=1.08, brow=0.2, nose_w=0.85, square=-0.3), hair='bun',
        bun_at=(0.0, -9.6, -7.4), age=2, eye=DEEP, spectacles=True, mouth='smirk', body=dict(neck=(17.5, 29.5), open_v=False),
        view=dict(yaw=16, pitch=6, roll=-3)),
    'ilse': dict(
        speakers=('Abbess Ilse',),
        pal=palette(['#7a4038', '#b46c5e', '#d8957e', '#eeb69c'], ['#8a8a8e', '#c4c4c8', '#f4f4f0'],
                    ['#34343c', '#5c5c64', '#8a8a90'], '#c09048'),
        face=HH.Face(jaw=1.16, chin=0.9, nose=1.0, length=0.9, width=1.14, crown=0.92, cheek=0.98, nose_w=1.1, jaw_drop=0.4, square=0.9), hair='wimple',
        veil_ramp=(C0, C1, C2), age=2, eye=12, mouth='stern', mood='angry', brow_thick=True, lip=False, body=dict(neck=(17.5, 29.5), open_v=False),
        view=dict(yaw=20), cross=True),
    'ama': dict(
        speakers=('Novice Ama',),
        pal=palette(['#3e2218', '#6c3e28', '#96603e', '#bc8458'], ['#1e1410', '#3a2618', '#5a3c24'],
                    ['#34343c', '#5c5c64', '#8a8a90'], '#c09048'),
        face=HH.Face(jaw=0.92, chin=0.8, nose=0.7, length=0.8, width=1.08, crown=1.06, cheek=0.96, nose_w=1.2, square=0.6), hair='veil', drape=7.0,
        veil_fringe=True, veil_ramp=(C1, C2, WHITE), eye=DEEP, big_eyes=True, mouth='smile', mood='surprised', brow=H0, body=dict(neck=(18, 29), top=38.0),
        view=dict(yaw=16, top=5.5, scale=1.34)),
    'ambry': dict(
        speakers=('Ambry',),
        pal=palette(['#6c4232', '#a4705a', '#cc9a7e', '#e8bea0'], ['#121018', '#2a2832', '#4a4856'],
                    ['#4a0c16', '#86182a', '#bc3442'], '#e0b040', deep='#1e0a10'),
        face=HH.Face(jaw=1.14, chin=1.05, nose=1.1, length=1.0, width=1.06, crown=1.04, cheek=1.0, brow=0.5, jaw_drop=0.8, square=0.9), hair='short', hat='proctor',
        hat_ramp=(INK, H0, H1), age=1, eye=H0, mouth='smirk', mood='angry', body=dict(neck=(16.5, 30.5), open_v=False),
        view=dict(yaw=22, top=4.0), bands=True, tabs=True),
    'vash': dict(
        speakers=('Vash',),
        pal=palette(['#5c3428', '#94604a', '#bc866a', '#dcac90'], ['#18120e', '#3c302a', '#6c5c52'],
                    ['#0a0f24', '#222c5c', '#4e67a8'], '#f0c848'),
        face=HH.Face(jaw=1.25, chin=1.0, nose=1.15, length=1.02, width=1.14, crown=1.12, cheek=1.08, brow=0.8, nose_w=1.3, jaw_drop=0.6), hair='bald', beard='spade',
        age=1, eye=DEEP, mouth='grimace', mood='angry', body=dict(neck=(16, 31), open_v=False, wide=1.5),
        buttons2=True, view=dict(yaw=30, pitch=-3), epaulettes=True),
    'durrow': dict(
        speakers=('Durrow', 'Captain Durrow'),
        pal=palette(['#6c3e30', '#a46a50', '#cc9474', '#e8b898'], ['#6c6a6a', '#a4a2a0', '#d8d4d0'],
                    ['#141620', '#323a4e', '#6c7d96'], '#d8b048', deep='#0e1018'),
        face=HH.Face(jaw=1.1, chin=1.0, nose=1.1, length=1.0, width=1.06, crown=0.96, cheek=1.04, brow=0.3, nose_w=1.15, square=0.6), hair='short', beard='short',
        hat='peaked', hat_ramp=(INK, DEEP, C0), hat_top=WHITE, badge=True, age=2, eye=DEEP, mouth='neutral', mood='sad',
        body=dict(neck=(17, 30)), view=dict(yaw=14, top=4.0, roll=2)),
    'wick': dict(                     # Interlude B: "broad and grey-bearded", a lieutenant's coat too tight
        speakers=('Wick',),
        pal=palette(['#74442e', '#ae7652', '#d8a07a', '#f2c6a0'], ['#2e2826', '#5a504a', '#8a8078'],
                    ['#0f152c', '#2a3a6c', '#6480b2'], '#c8a048', deep='#0c1024'),
        face=HH.Face(jaw=1.15, chin=1.0, nose=1.2, length=1.0, width=1.12, crown=1.0, cheek=1.04, brow=0.5, nose_w=1.15, jaw_drop=0.5, square=0.6),
        hair='short', beard='short', age=2, eye=DEEP, hair_vol=0.8, mouth='smirk', neckerchief=True,
        body=dict(neck=(16.5, 30.5), wide=2.6, open_v=False), view=dict(yaw=22)),
    # --- Ch6 to Ch8 speakers -------------------------------------------------
    'orla': dict(
        speakers=('Orla',),
        pal=palette(['#8a5438', '#c8865c', '#eeb48a', '#fde0c0'], ['#a07a28', '#dcb450', '#fae69a'],
                    ['#123a3c', '#22686a', '#3e9894'], '#f0c850', deep='#3a2810'),
        face=HH.Face(jaw=0.9, chin=1.0, nose=0.9, length=0.94, width=0.98, crown=1.02, cheek=1.08, nose_w=0.85, square=0.2), hair='long', eye=12, mouth='smirk',
        mood='happy', body=dict(neck=(17.5, 29.5), open_v=False), view=dict(yaw=26, pitch=-2), epaulettes=True),
    'tobiah': dict(
        speakers=('Tobiah',),
        pal=palette(['#6c4434', '#a4705a', '#cc9a80', '#e8c0a6'], ['#8e8e96', '#c8c8cc', '#f4f4f0'],
                    ['#3a2a20', '#5e4634', '#8a6c50'], '#c8a048', deep='#20160e'),
        face=HH.Face(jaw=1.0, chin=1.0, nose=1.3, length=1.04, width=1.0, crown=1.14, cheek=1.0, brow=0.5, nose_w=1.1), hair='balding', beard='short', age=3,
        eye=DEEP, mouth='neutral', mood='sad', shawl=True, body=dict(neck=(17, 30)), view=dict(yaw=16, roll=3)),
    'brannock': dict(
        speakers=('Brannock', 'Sergeant Brannock'),
        pal=palette(['#6e3c2c', '#a86a4e', '#d09474', '#eab896'], ['#6a6a70', '#9c9ca2', '#cfcfd2'],
                    ['#202327', '#4a525a', '#909ba1'], '#c83a2a', deep='#0c0a12'),
        face=HH.Face(jaw=1.22, chin=1.1, nose=1.15, length=1.04, width=1.12, crown=0.88, cheek=1.0, brow=0.9, nose_w=1.35, jaw_drop=1.0, square=1.2), hair='short', hair_vol=0.3, age=3,
        eye=DEEP, mouth='stern', mood='angry', brow_thick=True, brow=H1, lip=False,
        body=dict(neck=(16, 31), open_v=False, wide=1.5), chevrons=True, high_collar=True, view=dict(yaw=20), epaulettes=False),
    'hannah': dict(
        speakers=('Hannah',),
        pal=palette(['#7a3e30', '#b46a50', '#da9676', '#f2bc9a'], ['#4a2616', '#7a4628', '#a86e3e'],   # chestnut: not Tamsin's black
                    ['#2a4866', '#4a7aa0', '#7ca6c8'], '#5e5068', deep='#5a2a1a'),   # blue cape on the cloth ramp, dress in the accent
        face=HH.Face(jaw=1.08, chin=0.95, nose=1.0, length=0.96, width=1.1, crown=0.94, cheek=1.12, nose_w=1.15, square=0.7), hair='bun', bun_at=(0.0, -11.6, -4.4),
        age=2, eye=DEEP, mouth='smile', shawl=True, body=dict(neck=(17.5, 29.5)), view=dict(yaw=18)),
    'fenwick': dict(
        speakers=('Proctor Fenwick', 'Fenwick'),
        pal=palette(['#7a4a38', '#b47c60', '#dca686', '#f4caaa'], ['#2a2a30', '#5a5a62', '#9a9aa2'],
                    ['#211a26', '#4e3e56', '#9488a4'], '#d0a848', deep='#141018'),   # iron-grey hair: not Orme
        face=HH.Face(jaw=0.86, chin=1.1, nose=1.2, length=1.12, width=0.9, crown=1.16, cheek=0.92, nose_w=0.9, jaw_drop=-0.6, square=-0.6), hair='short', hat='proctor',
        hat_ramp=(INK, C0, C1), age=1, eye=DEEP, spectacles=True, mouth='pursed', mood='sad',
        body=dict(neck=(18, 29), open_v=False), view=dict(yaw=24), bands=True),
    'orme': dict(
        speakers=('Captain Orme',),
        pal=palette(['#74442e', '#ae7452', '#d69e78', '#eec29e'], ['#3a2618', '#5e4028', '#8a6440'],
                    ['#14282c', '#24474c', '#3e6e70'], '#e0b848', deep='#0c0a14'),
        face=HH.Face(jaw=1.06, chin=1.15, nose=1.1, length=1.06, width=1.0, crown=1.0, cheek=1.04, brow=0.4, jaw_drop=0.6, square=0.8), hair='short', hat='peaked',
        hat_ramp=(INK, DEEP, C0), hat_top=WHITE, badge=True, age=1, eye=DEEP, stubble=True, mouth='smirk', scar=True,
        mood='angry', body=dict(neck=(17, 30), open_v=False), buttons2=True, high_collar=True, view=dict(yaw=28, top=4.0, roll=-3)),
    'tidewife': dict(
        speakers=('Tidewife',),
        pal=palette(['#4e2c20', '#7e4a32', '#a87050', '#cc966c'], ['#1e4a48', '#2e7470', '#5aa29a'],
                    ['#4a3a2a', '#6e5a40', '#9a8460'], '#d8c070', deep='#142a28'),
        face=HH.Face(jaw=1.0, chin=0.95, nose=1.0, length=0.98, width=1.04, crown=1.0, cheek=1.1, nose_w=1.2, square=0.5), hair='veil', drape=16.0,
        veil_ramp=(H0, H1, H2), veil_rim=ACC, age=1, eye=DEEP, mouth='smile', mood='happy',
        body=dict(neck=(17.5, 29.5)), view=dict(yaw=14)),
}

# Per-face portrait backdrop (r17): slot 1 tinted to stand off each costume (navy coats sank into the shared
# slate). Each won its blind A/B; Osk, Brannock and Teo lost theirs and keep the slate NAVY.
BACKDROP = {
    'ama': '#6a5a44', 'ambry': '#3e5a5c', 'corvane': '#7a6a50', 'durrow': '#6a4a3a',
    'fenwick': '#5a6648', 'hannah': '#6a4a4a', 'hob': '#3e5a60', 'ilse': '#3a4058',
    'mira': '#2e4a52', 'orla': '#5a4460', 'orme': '#7a6440', 'pell': '#34406a',
    'rhee': '#3a5a5e', 'sallow': '#6a7a5a', 'solenne': '#4a3a52', 'tamsin': '#6e4e56',
    'tidewife': '#6a5040', 'tobiah': '#2e3a5a', 'vash': '#7a5a40', 'wick': '#5e6040',
    'wren': '#4a3c56', 'imogen': '#4a5878',
}
for _k, _c in BACKDROP.items():
    CAST[_k]['pal'][1] = _c

EXPR_CAST = ('mira', 'pell', 'tamsin', 'hob', 'solenne', 'sallow', 'corvane')     # the party (Osk's are hand maps in osk_portrait.py)
EXPRESSIONS = ('happy', 'sad', 'angry', 'surprised')

EDITS = {}    # per-face hand edits: key -> [(y, x, 'chars')], see EDIT_CHARS


def build_face(key, spec, expr=None):
    vargs = dict(spec.get('view', {}))
    v = View(spec['face'], **vargs)
    p = Paint()
    backhair(v, p, spec)
    body(p, **spec.get('body', {}))
    if spec.get('shawl'):
        p.blob([(-2, 48), (-2, 39), (8, 35.2), (18, 33.4), (29, 33.4), (40, 35.2), (50, 39), (50, 48), (36, 48),
                (24, 41), (12, 48)], (DEEP, ACC, ACC), 'shawl', 0.8)
    head(v, p, spec)
    if spec.get('epaulettes'):
        epaulettes(p)
    # rank and cut, so the navy coats differ
    if spec.get('buttons2'):        # double-breasted: two columns of brass buttons
        for x in (19.5, 28.5):
            for y in (40.5, 44.0, 47.5):
                p.fill([(x - 0.7, y - 0.7), (x + 0.7, y - 0.7), (x + 0.7, y + 0.7), (x - 0.7, y + 0.7)], ACC)
    if spec.get('chevrons'):        # sergeant's stripes on the near sleeve
        for dy in (0.0, 3.2):
            p.line([(3.0, 40.0 + dy), (7.5, 43.5 + dy), (12.0, 40.0 + dy)], ACC, 1.1)
    if spec.get('aiguillette'):     # the admiral's gold cords from the near shoulder
        p.line([(10.0, 37.5), (14.0, 43.0), (19.0, 45.0)], ACC, 0.9)
        p.line([(10.0, 37.5), (13.0, 41.0), (19.0, 42.0)], ACC, 0.8)
    if spec.get('high_collar'):
        p.fill([(17.0, 33.0), (31.5, 33.0), (32.0, 36.5), (16.5, 36.5)], C0)
        p.line([(16.5, 36.0), (32.0, 36.0)], ACC, 0.8)
    if spec.get('white_collar'):
        p.fill([(19.0, 34.0), (24.0, 38.5), (21.0, 40.5), (17.5, 35.5)], WHITE)
        p.fill([(29.5, 34.0), (24.5, 38.5), (27.5, 40.5), (31.0, 35.5)], WHITE)
    if spec.get('neckerchief'):
        p.fill([(19, 33.5), (28, 33.5), (27, 37), (23.5, 41), (20, 37)], DEEP)
        p.fill([(22, 35.5), (25.5, 35.5), (24.8, 38), (22.6, 38)], ACC)
    if spec.get('bands'):
        p.fill([(21.5, 36.5), (25.5, 36.5), (26, 44), (23.5, 45.5), (21, 44)], WHITE)
    if spec.get('tabs'):
        p.fill([(12, 38), (17, 35.5), (18, 39), (13, 41)], DEEP)
    if spec.get('cross'):
        p.fill([(22.6, 38), (24.2, 38), (24.2, 44), (22.6, 44)], ACC)
        p.fill([(21.0, 39.6), (25.8, 39.6), (25.8, 41.0), (21.0, 41.0)], ACC)
    img = outline(p.reduce())
    stamp_features(img, v, spec, expr)
    if spec.get('spectacles'):
        ex, ey = v.P['eye_n']
        x, y = int(round(ex - 0.5)), int(round(ey - 0.5))
        for dx, dy in ((-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
                       (-2, -1), (-2, 0), (3, -1), (3, 0)):
            img[y + dy][x + dx] = ACC
        fx, fy = v.P['eye_f']
        X = int(round(fx - 0.5))
        for xx in range(x + 4, X - 1):
            img[y - 1][xx] = ACC
        for dx, dy in ((-1, -2), (0, -2), (1, -2), (-1, 1), (0, 1), (1, 1), (-1, -1), (-1, 0), (2, -1), (2, 0)):
            img[y + dy][X + dx] = ACC
    if spec.get('freckles'):
        cx, cy = v.P['alar_n']
        for dx, dy in ((-3, -2), (-5, -1), (-2, -1)):
            img[int(cy) + dy][int(cx) + dx] = S1
    if spec.get('scar'):            # a pale scar through the near brow
        ex, ey = v.P['eye_n']
        x, y = int(round(ex - 0.5)), int(round(ey - 0.5))
        for dx, dy in ((-2, -4), (-1, -3), (0, -2), (-2, 1), (-3, 2)):
            if img[y + dy][x + dx] not in (INK, WHITE):
                img[y + dy][x + dx] = S3
    if spec.get('stubble'):
        for k in ('jaw_f_n', 'chin', 'jaw_f_f'):
            x, y = v.P[k]
            img[int(y) - 1][int(x)] = S1
    edit(img, EDITS.get(key if expr is None else key + '_' + expr, EDITS.get(key, [])))
    return frame(img), v, p


def to_rgb(img, pal, scale=1):
    cols = [(0, 0, 0)] + [hexrgb(c) for c in pal]
    im = Image.new('RGB', (N, N))
    im.putdata([cols[c] for r in img for c in r])
    return im.resize((N * scale, N * scale), Image.NEAREST) if scale != 1 else im


def dump(img):
    return '\n'.join(''.join(EDIT_CHARS[c] for c in r) for r in img)


def main(argv):
    import repaint as RP     # repainted faces (imports this module, so not at the top)
    out = argv[1] if len(argv) > 1 else None
    root = os.path.normpath(os.path.join(HERE, '..', '..'))
    shots = []
    for key, spec in CAST.items():
        img, v, p = build_face(key, spec)
        gen = img
        if key in HF.MAPS:              # hand-finished: the map replaces the generated face
            img = HF.pixels(key)
        base = HF.stamp_eyes(img, key)
        img = rims(cloth_folds([r[:] for r in base]))
        im = to_rgb(img, spec['pal'])
        im.save(os.path.join(root, 'assets', 'portraits', key + '.png'))
        for expr in EXPRESSIONS if key in EXPR_CAST else ():
            ei, _, _ = build_face(key, spec, expr)
            if key in RP.DONE:          # repainted face: its own expression stamps on its own map
                ei = RP.express(key, base, expr)
            elif key in HF.MAPS:        # keep the hand pixels wherever the expression left the face alone
                ei = [[h if e == g else e for h, e, g in zip(hr, er, gr)] for hr, er, gr in zip(base, ei, gen)]
            ei = rims(cloth_folds(HF.stamp_eyes(ei, key, expr)))
            eim = to_rgb(ei, spec['pal'])
            eim.save(os.path.join(root, 'assets', 'portraits', '%s_%s.png' % (key, expr)))
            if out:
                os.makedirs(out, exist_ok=True)
                eim.save(os.path.join(out, '%s_%s.png' % (key, expr)))
        shots.append((key, im))
        if out:
            os.makedirs(out, exist_ok=True)
            to_rgb(img, spec['pal'], 8).save(os.path.join(out, key + '_8x.png'))
            big = p.im.copy()
            cols = [(0, 0, 0)] + [hexrgb(c) for c in spec['pal']]
            big.putpalette([c for rgb in cols for c in rgb])
            big.convert('RGB').save(os.path.join(out, key + '_hi.png'))
            open(os.path.join(out, key + '.txt'), 'w').write(dump(base) + '\n')
    if out:
        sheet = Image.new('RGB', (len(shots) * 152 + 8, 160), (40, 40, 40))
        for i, (k, im) in enumerate(shots):
            sheet.paste(im.resize((144, 144), Image.NEAREST), (8 + i * 152, 8))
        sheet.save(os.path.join(out, 'sheet.png'))


if __name__ == '__main__':
    main(sys.argv)
