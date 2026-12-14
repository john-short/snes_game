"""Flat-plane portrait painting: the method that made Osk's face read.

facekit renders lit 3D volumes; at 48x48 those came out soft and ambiguous
(readers could not tell which way Osk faced). Classic 16-bit portraits are
instead painted as a few flat, hand-placed planes per form: a lit plane, a mid
plane and a shadow plane, an ink line on the shadow side, and hand-placed
features. This module is that kit:

- Canvas: a 48x48 index image plus a tag layer (which part each pixel belongs
  to), polygon fills that can be limited to a tag, lines, and the outline pass.
- bevel(): fills a shape with its mid tone, a lit band along the edges that face
  the light (upper left) and a shadow band along the edges that face away. That
  gives every shape a readable form in one call.
- human_face(): a three-quarter face turned to the viewer's right (style guide:
  every portrait faces right, same head size): near ear, face, nose, the far
  side in shadow, eyes (the far one narrower), brows, mouth, neck.
- shoulders(): the coat or robe across the bottom, with a collar.

Light comes from the upper left (STYLE_GUIDE.md). Index 1 is always the ink.
"""
import facekit as F

W, H = F.W, F.H
LIGHT_DX, LIGHT_DY = -1, -1          # the light comes from the upper left


class Canvas:
    def __init__(self):
        self.img = [[0] * W for _ in range(H)]
        self.tag = [[''] * W for _ in range(H)]

    def inside(self, x, y, poly):
        return F._inside(x + 0.5, y + 0.5, poly)

    def fill(self, poly, col, tag=None, only=None):
        """Fill a polygon. only: a tag or set of tags the fill is limited to."""
        if isinstance(only, str):
            only = {only}
        for y in range(H):
            for x in range(W):
                if only is not None and self.tag[y][x] not in only:
                    continue
                if self.inside(x, y, poly):
                    self.img[y][x] = col
                    if tag is not None:
                        self.tag[y][x] = tag

    def bevel(self, poly, ramp, tag, lit=2.0, shade=2.5, only=None, hi=None):
        """ramp = (shadow, mid, lit). A lit band on the edges facing the upper
        left, a shadow band on the edges facing the lower right; hi: an
        optional brightest colour for the lit band's outer pixel."""
        dark, mid, light = ramp
        if isinstance(only, str):
            only = {only}
        for y in range(H):
            for x in range(W):
                if only is not None and self.tag[y][x] not in only:
                    continue
                if not self.inside(x, y, poly):
                    continue
                c = mid
                if not self.inside(x + shade * -LIGHT_DX, y + shade * -LIGHT_DY, poly) or \
                        not self.inside(x + shade, y, poly) or not self.inside(x, y + shade, poly):
                    c = dark
                elif not self.inside(x + lit * LIGHT_DX, y + lit * LIGHT_DY, poly) or \
                        not self.inside(x - lit, y, poly) or not self.inside(x, y - lit, poly):
                    c = light
                    if hi is not None and (not self.inside(x - 1, y - 1, poly)):
                        c = hi
                self.img[y][x] = c
                self.tag[y][x] = tag

    def put(self, pts, col, only=None):
        for x, y in pts:
            if 0 <= x < W and 0 <= y < H and (only is None or self.tag[y][x] in only):
                self.img[y][x] = col

    def line(self, p0, p1, col, only=None):
        (x0, y0), (x1, y1) = p0, p1
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append((int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))))
        self.put(pts, col, only)

    def grid(self, x0, y0, rows, cmap):
        F.grid(self.img, x0, y0, rows, cmap)

    def outline(self, ink=1, lit_edge=None, tags=None):
        """Ink round the whole figure against the empty background. lit_edge: a
        dict tag -> colour used instead of ink on the edges that face the light
        (selective outline); tags: only outline these parts."""
        out = []
        for y in range(H):
            for x in range(W):
                if self.img[y][x]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = x + dx, y + dy
                    if 0 <= a < W and 0 <= b < H and self.img[b][a] and (tags is None or self.tag[b][a] in tags):
                        t = self.tag[b][a]
                        facing_light = dx > 0 or dy > 0       # the figure is to the right/below: its upper-left edge
                        c = lit_edge.get(t, ink) if (lit_edge and facing_light) else ink
                        out.append((x, y, c))
                        break
        for x, y, c in out:
            self.img[y][x] = c

    def seam(self, tag_a, tag_b, col):
        """Draw col on the tag_a pixels that touch tag_b below or to the right
        (an ink line where one part overlaps another)."""
        pts = []
        for y in range(H):
            for x in range(W):
                if self.tag[y][x] != tag_a:
                    continue
                for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    a, b = x + dx, y + dy
                    if 0 <= a < W and 0 <= b < H and self.tag[b][a] == tag_b:
                        pts.append((x, y))
                        break
        self.put(pts, col)

    def finish(self, bg=2, frame=1):
        F.background(self.img, bg, frame)
        return self.img


# ---- the human face ---------------------------------------------------------
# Skin ramp indices: SK = (shadow, mid, light, highlight)
FACE = [(15.4, 13), (17.8, 9), (22, 6.8), (27.5, 7), (31.5, 9.5), (33.6, 13.5), (33.8, 17.2), (33, 19.4),
        (33.8, 21.8), (33.2, 25.2), (31.6, 28.6), (29.4, 31.6), (27.2, 33.3), (25, 33.2), (21.8, 30.8),
        (18.6, 28), (16.4, 24.6), (15.4, 20)]


def human_face(c, SK, eye, white, brow, ink=1, expr='neutral', age=0, lash=False, nose=1.0, jaw=1.0,
               neck=True, ear=True, eye_y=19, mouth_col=None, chin=0.0):
    """Paint a 3/4 face turned to the viewer's right. Returns nothing; tags:
    'neck', 'ear', 'face'. age: 0 young, 1 lined, 2 old. jaw: >1 broader."""
    s0, s1, s2, s3 = SK
    face = [(x if x < 25 else 25 + (x - 25) * jaw, y) for x, y in FACE] if jaw != 1.0 else FACE
    if chin:                                   # longer (+) or shorter, rounder (-) lower face
        face = [(x, y + chin * max(0.0, (y - 22) / 11.6)) for x, y in face]
    if neck:
        c.fill([(19.5, 27), (28, 29), (29, 39), (18.5, 39)], s1, 'neck')
        c.fill([(19.5, 27), (28, 29), (28.5, 34), (24, 35.5), (19, 33)], s0, 'neck')
    if ear:
        c.fill([(16.5, 17.5), (14, 17), (12.6, 19), (13, 22.5), (14.8, 25.2), (17.2, 25)], s2, 'ear')
        c.fill([(15.2, 19), (14.2, 19.8), (14.6, 22.6), (16, 23.4)], s0, 'ear')
        c.put([(14, 18), (13, 19)], s3)
    c.fill(face, s2, 'face')
    # forehead and near cheekbone catch the light
    c.fill([(17, 12.5), (19, 9.5), (23, 7.6), (26, 8), (23, 11), (19.5, 14)], s3, only='face')
    c.fill([(19, 21.5), (23.5, 21.4), (23.5, 23.2), (20.5, 24.6), (18.5, 24)], s3, only='face')
    # the far side of the face, past the far eye, turns into shadow (a thin plane)
    far = [(30.5, 8.6), (31.5, 9.5), (33.6, 13.5), (33.8, 17.2), (33, 19.4), (33.8, 21.8), (33.2, 25.2),
           (31.6, 28.6), (30.4, 30), (31.6, 25.6), (32.2, 22.3), (31.8, 17)]
    far = [(x if x < 25 else 25 + (x - 25) * jaw, y) for x, y in far]
    c.fill(far, s1, only='face')
    # the jaw: a thin mid plane along the near jawline, the underside in shadow
    c.fill([(16.4, 24.6), (18.6, 28), (21.8, 30.8), (25, 33.2), (27.2, 33.3), (29.4, 31.6), (26.5, 32),
            (22.6, 29.8), (19.6, 27.2), (17.4, 24.2)], s1, only='face')
    # eye socket under the near brow
    c.put([(20, eye_y - 1), (21, eye_y - 1), (22, eye_y - 1), (23, eye_y - 1)], s1, only={'face'})
    # nose: a shadow line down its near side, the tip and nostril, a shadow under it
    nx = 31.2 + (nose - 1.0) * 1.5
    c.line((28, eye_y + 1), (nx, eye_y + 5), s1)
    c.put([(int(nx) + 1, eye_y + 5), (int(nx) + 2, eye_y + 6)], s1)
    c.put([(int(nx) - 1, eye_y + 6), (int(nx), eye_y + 6)], s0)
    c.put([(int(nx) + 1, eye_y + 6)], s1)
    c.put([(29, eye_y + 3), (29, eye_y + 2)], s3)
    # eyes: near eye 5 px, far eye 3 px (narrower, turned away)
    ey = eye_y
    near = ['.1111', '1wIh1', '.wII.']
    c.grid(20, ey, near, {'1': ink, 'w': white, 'I': eye, 'h': white})
    c.grid(30, ey, ['111' if lash else '.11', 'I1.', '1..'], {'1': ink, 'I': eye, 'h': white})
    # brows
    if expr == 'stern' or expr == 'angry':
        c.put([(19, ey - 2), (20, ey - 2), (21, ey - 2), (22, ey - 1), (23, ey - 1), (24, ey - 1)], brow)
        c.put([(30, ey - 1), (31, ey - 2), (32, ey - 2)], brow)
    elif expr == 'sad' or expr == 'worried':
        c.put([(20, ey - 1), (21, ey - 2), (22, ey - 2), (23, ey - 2), (24, ey - 3)], brow)
        c.put([(30, ey - 3), (31, ey - 2), (32, ey - 2)], brow)
    else:
        c.put([(19, ey - 1), (20, ey - 2), (21, ey - 2), (22, ey - 2), (23, ey - 2), (24, ey - 1)], brow)
        c.put([(30, ey - 2), (31, ey - 2), (32, ey - 1)], brow)
    # mouth
    m = mouth_col if mouth_col is not None else s0
    my = ey + 9
    MX = 1
    if expr in ('happy', 'smile'):
        c.put([(26 + MX, my - 1), (27 + MX, my), (28 + MX, my), (29 + MX, my), (30 + MX, my - 1)], m)
        c.put([(27 + MX, my + 1), (28 + MX, my + 1)], s1)
    elif expr in ('stern', 'angry', 'sad', 'worried'):
        c.put([(26 + MX, my + 1), (27 + MX, my), (28 + MX, my), (29 + MX, my), (30 + MX, my + 1)], m)
    else:
        c.put([(26 + MX, my), (27 + MX, my), (28 + MX, my), (29 + MX, my)], m)
        c.put([(27 + MX, my + 1), (28 + MX, my + 1)], s1)
    c.seam('neck', 'face', s0)
    # age: lines under the eye and from the nose to the mouth
    if age >= 1:
        c.put([(21, ey + 3), (22, ey + 3), (23, ey + 3)], s1)
        c.put([(25, ey + 6), (25, ey + 7), (25, ey + 8)], s1)
    if age >= 2:
        # old: a hollow under the cheekbone, a soft fold from nose to mouth, heavier lids
        c.fill([(18.4, 24.4), (23, 25.2), (25.4, 27.6), (22, 28.2), (19, 26.6)], s1, only={'face'})
        c.put([(21, ey + 3), (22, ey + 3), (23, ey + 3), (24, ey + 3)], s1)
        c.put([(26, ey + 6), (26, ey + 7), (25, ey + 8)], s1)
        c.put([(20, ey - 1), (21, ey - 1), (22, ey - 1), (23, ey - 1), (24, ey - 1)], s1)


def shoulders(c, ramp, tag='cloth', collar=None, collar_ramp=None, top=35, hi=None):
    """The coat or robe across the bottom. collar: None, 'high' (a turned-up
    collar round the neck), 'v' (an open V at the throat), 'stand'."""
    body = [(-3, 49), (-2, top + 4), (4, top), (14, top - 1.5), (32, top - 1.5), (42, top + 0.5),
            (48, top + 4), (51, 49)]
    c.bevel(body, ramp, tag, lit=2.0, shade=3.0, hi=hi)
    cr = collar_ramp or ramp
    if collar == 'high':
        c.bevel([(13, top + 1), (17, top - 5), (21, top - 3.5), (23, top + 6), (16, top + 8)], cr, tag + '_c',
                lit=1.5, shade=2.0)
        c.bevel([(26, top - 3.5), (31, top - 5.5), (35, top), (31, top + 7), (27, top + 5)], cr, tag + '_c',
                lit=1.5, shade=2.0)
    elif collar == 'stand':
        c.bevel([(16, top - 3), (31, top - 3), (32, top + 2), (24, top + 3), (15, top + 2)], cr, tag + '_c',
                lit=1.2, shade=1.5)
    elif collar == 'v':
        c.bevel([(12, top - 1), (20, top - 2), (24, top + 9), (21, 49), (14, 49), (11, top + 4)], cr, tag + '_c',
                lit=1.5, shade=2.0)
        c.bevel([(27, top - 2), (35, top - 1), (37, top + 4), (33, 49), (27, 49), (25, top + 9)], cr, tag + '_c',
                lit=1.5, shade=2.0)
