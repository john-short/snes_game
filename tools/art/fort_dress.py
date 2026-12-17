"""Painted furniture for Fort Corvane's indoor rooms (ts_fort 'dress').

Each painter returns a Piece: a Canvas (transparent = 0) plus how it sits in
the room. ts_fort.paint_room() pastes the pieces after the floor and the wall,
lowest first, paints one union of their contact shadows into the floor (so two
shadows that overlap never stack darker), and blocks the footprint.

  Piece(cv, block=(x0, y0, x1, y1) in canvas pixels or None for the lower part
        of the canvas, flat=True for rugs and floor marks (no shadow, walkable),
        sh=shadow length in pixels (taller things cast longer shadows))

The light in the fort comes from the upper left, so shadows fall down-right.
Palettes are the ones in ts_fort (wood 4, iron 3, fire 5, cloth 6); after the
pieces are pasted every 8x8 tile is folded to the piece's commonest palette,
so a tile only ever mixes the floor and one other palette (Tileset.unify).
"""
import math
import random

from pixel import Canvas
import artkit as K
from ts_fort import (D_OUT, WOOD, CANVAS, TAR, OLIVE, LINEN, I_OUT, IRON, STEEL, RUST, X_OUT, BRASS, FLAME,
                     POWDER, SEAL, GLASS, EMBER, CREAM, C_OUT, NAVY, GOLD, RED, SAIL, GREY, F_OUT, COB, FLAG,
                     F_SH, PALE, PUD, GRAN, W_OUT)


class Piece:
    def __init__(self, cv, block=None, flat=False, sh=3, outline=True, out=D_OUT):
        if outline and not flat:
            cv.outline(out)
        self.cv, self.block, self.flat, self.sh = cv, block, flat, sh


def _box(cv, x, y, w, h, front, ramp=WOOD, grain=True, seed=0):
    """A box seen from above and a little in front: top (h - front) and a front face."""
    r = random.Random(seed)
    top = h - front
    cv.rect(x, y, w, top, ramp[3])
    if grain:
        for yy in range(y + 2, y + top - 1, 3):
            cv.hline(x + 1, yy, w - 2, ramp[2])
            for _ in range(max(1, w // 24)):
                cv.set(x + 1 + r.randrange(max(1, w - 2)), yy, ramp[3])
    cv.hline(x, y, w, ramp[5]); cv.vline(x, y, top, ramp[4])
    cv.rect(x, y + top, w, front, ramp[1]); cv.hline(x, y + top, w, ramp[2])


# ---------------------------------------------------------------------------
# chairs: 'n' the sitter faces north (we see the back), 's' faces us,
# 'e'/'w' side on, 'x' knocked over on its back
def chair(face='s', ramp=WOOD, seat=None):
    cv = Canvas(14, 18)
    seat = seat if seat is not None else ramp[3]
    if face == 's':
        cv.rect(2, 1, 10, 6, ramp[2]); cv.hline(2, 1, 10, ramp[4])          # back
        cv.vline(4, 2, 4, ramp[1]); cv.vline(9, 2, 4, ramp[1])
        cv.rect(2, 7, 10, 5, seat); cv.hline(2, 7, 10, ramp[4])
        cv.rect(2, 12, 10, 2, ramp[1])
        cv.vline(2, 14, 3, ramp[1]); cv.vline(11, 14, 3, ramp[1])
        return Piece(cv, block=(1, 8, 13, 17), sh=2)
    if face == 'n':
        cv.rect(2, 2, 10, 5, seat); cv.hline(2, 2, 10, ramp[4])
        cv.rect(2, 7, 10, 7, ramp[2]); cv.hline(2, 7, 10, ramp[4])          # back towards us
        cv.vline(5, 8, 5, ramp[1]); cv.vline(8, 8, 5, ramp[1])
        cv.vline(2, 14, 3, ramp[1]); cv.vline(11, 14, 3, ramp[1])
        return Piece(cv, block=(1, 8, 13, 17), sh=2)
    if face in ('e', 'w'):
        c = Canvas(14, 18)
        c.rect(3, 7, 9, 5, seat); c.hline(3, 7, 9, ramp[4]); c.rect(3, 12, 9, 2, ramp[1])
        c.rect(2, 1, 3, 13, ramp[2]); c.vline(2, 1, 13, ramp[4])            # the back, on the west side
        c.vline(3, 14, 3, ramp[1]); c.vline(11, 14, 3, ramp[1])
        if face == 'w':                                                    # sitter faces west: back on the east
            c = c.flip_h()
        return Piece(c, block=(1, 8, 13, 17), sh=2)
    # knocked over: on its back, legs up and to the right
    cv = Canvas(20, 14)
    cv.rect(1, 5, 9, 6, ramp[2]); cv.hline(1, 5, 9, ramp[4])                # the back, flat on the floor
    cv.rect(10, 4, 6, 7, seat); cv.hline(10, 4, 6, ramp[4])
    for (x0, y0, x1, y1) in ((11, 4, 14, 0), (15, 4, 18, 1), (11, 10, 15, 8), (15, 10, 19, 8)):
        cv.line(x0, y0, x1, y1, ramp[1])
    return Piece(cv, block=(2, 6, 17, 12), sh=1)


def armchair(face='e', cloth=RED, ramp=WOOD):
    """A deep upholstered chair, side on (the back on the west when face='e')."""
    cv = Canvas(20, 22)
    cv.rect(2, 1, 6, 17, cloth[0]); cv.rect(3, 2, 4, 15, cloth[1]); cv.vline(3, 2, 15, cloth[2])
    cv.rect(6, 8, 12, 8, cloth[1]); cv.hline(6, 8, 12, cloth[2]); cv.rect(7, 10, 10, 4, cloth[0])
    cv.rect(6, 5, 12, 4, cloth[1]); cv.hline(6, 5, 12, cloth[2])            # far arm
    cv.rect(6, 15, 12, 3, cloth[0])                                        # near arm, in shade
    cv.rect(2, 18, 16, 2, ramp[1]); cv.set(3, 20, ramp[1]); cv.set(16, 20, ramp[1])
    if face == 'w':
        cv = cv.flip_h()
    return Piece(cv, block=(1, 9, 19, 21), sh=3, out=C_OUT)


# ---------------------------------------------------------------------------
def long_table(w, h=30, seed=1, things=()):
    """The keep's long oak table. things: (kind, x, y) on the top: plate, cup, cup_down, candles,
    chart, dagger, bread, bottle, stain, book, keys, cards."""
    cv = Canvas(w, h + 5)
    _box(cv, 0, 0, w, h, 5, seed=seed)
    for x in (2, w - 5) + tuple(range(40, w - 20, 56)):                   # legs under the front
        cv.rect(x, h, 3, 5, WOOD[1]); cv.vline(x, h, 5, WOOD[2])
    _things(cv, things, seed)
    return Piece(cv, block=(0, 4, w, h + 4), sh=4)


def _things(cv, things, seed):
    r = random.Random(seed * 7 + 1)
    for t in things:
        k, x, y = t[0], t[1], t[2]
        if k == 'plate':
            cv.ellipse(x, y, 3.6, 2.4, IRON[4]); cv.ellipse(x, y, 2.2, 1.3, IRON[5]); cv.set(x - 2, y - 1, IRON[5])
        elif k == 'cup':
            cv.rect(x, y, 3, 3, BRASS[2]); cv.hline(x, y, 3, BRASS[3]); cv.set(x + 1, y + 1, BRASS[0])
        elif k == 'cup_down':                                              # a goblet on its side, wine run out
            cv.rect(x, y, 4, 2, BRASS[2]); cv.set(x + 4, y, BRASS[3])
            for i in range(9):
                cv.set(x + 5 + i, y + (i % 3 == 0) + i // 4, RED[0] if i % 2 else RED[1])
            cv.rect(x + 9, y + 1, 5, 2, RED[0])
        elif k == 'candles':                                               # a three-branch candlestick
            cv.ellipse(x + 4, y + 8, 3.5, 1.5, BRASS[1]); cv.vline(x + 4, y + 2, 6, BRASS[2])
            cv.hline(x, y + 3, 9, BRASS[2]); cv.hline(x, y + 4, 9, BRASS[1])
            for xx in (x, x + 4, x + 8):
                cv.rect(xx, y - 1, 1, 4, CREAM); cv.set(xx, y - 2, FLAME[1]); cv.set(xx, y - 3, FLAME[2])
        elif k == 'chart':                                                 # an unrolled chart, corners curling
            cw, ch = t[3], t[4]
            cv.rect(x, y, cw, ch, CANVAS[2]); cv.rect(x + 1, y + 1, cw - 2, ch - 2, CANVAS[1])
            cv.rect(x + 2, y + 2, cw - 4, ch - 4, LINEN)
            for i in range(cw - 6):
                yy = y + ch // 2 + int(2.5 * math.sin(i * 0.35 + seed))
                cv.set(x + 3 + i, yy, TAR[0] if i % 3 else CANVAS[0])
            cv.set(x + 3, y + 3, TAR[1]); cv.set(x + cw - 5, y + ch - 4, TAR[1])
            cv.hline(x, y, 3, CANVAS[0]); cv.vline(x + cw - 1, y + ch - 3, 3, CANVAS[0])
        elif k == 'dagger':
            cv.line(x, y, x + 7, y + 3, IRON[5]); cv.line(x - 2, y - 1, x - 1, y + 1, BRASS[2])
        elif k == 'bread':
            K.lit_ellipse(cv, x, y, 3.5, 2.2, [WOOD[3], WOOD[4], WOOD[5]])
        elif k == 'bottle':
            cv.rect(x, y, 3, 5, OLIVE[0]); cv.set(x + 1, y - 1, OLIVE[1]); cv.set(x, y + 1, OLIVE[1])
        elif k == 'bottle_down':
            cv.rect(x, y, 6, 3, OLIVE[0]); cv.hline(x, y, 6, OLIVE[1]); cv.set(x + 6, y + 1, OLIVE[1])
        elif k == 'stain':
            cv.ellipse(x, y, t[3], t[3] * 0.6, RED[0])
        elif k == 'book':
            cv.rect(x, y, 7, 5, t[3] if len(t) > 3 else RED[1]); cv.hline(x, y, 7, CANVAS[2]); cv.vline(x, y, 5, D_OUT)
        elif k == 'openbook':
            cv.rect(x, y, 11, 6, LINEN); cv.vline(x + 5, y, 6, CANVAS[0])
            for yy in (y + 2, y + 4):
                cv.hline(x + 1, yy, 3, CANVAS[0]); cv.hline(x + 7, yy, 3, CANVAS[0])
        elif k == 'papers':
            for i in range(t[3] if len(t) > 3 else 3):
                px_, py_ = x + r.randrange(-3, 4), y + r.randrange(-2, 3)
                cv.rect(px_, py_, 5, 6, LINEN if i % 2 else CANVAS[2]); cv.hline(px_ + 1, py_ + 2, 3, CANVAS[0])
        elif k == 'ink':
            cv.rect(x, y, 3, 3, D_OUT); cv.set(x + 1, y - 1, TAR[0]); cv.line(x + 2, y - 1, x + 5, y - 5, LINEN)
        elif k == 'lamp':                                                  # a brass lamp with a lit chimney
            cv.ellipse(x + 2, y + 6, 3, 1.4, BRASS[1]); cv.rect(x + 1, y, 3, 6, GLASS[1])
            cv.set(x + 2, y + 2, FLAME[2]); cv.set(x + 2, y + 3, FLAME[1]); cv.hline(x, y, 5, BRASS[2])
        elif k == 'keys':
            cv.ellipse(x + 2, y + 2, 2, 2, IRON[4], fill=False); cv.line(x + 3, y + 3, x + 7, y + 5, IRON[4])
            cv.set(x + 7, y + 6, IRON[4]); cv.line(x + 1, y + 4, x - 2, y + 7, IRON[3])
        elif k == 'cards':
            for i in range(t[3] if len(t) > 3 else 4):
                px_, py_ = x + r.randrange(-6, 7), y + r.randrange(-3, 4)
                cv.rect(px_, py_, 3, 4, SAIL[2] if i % 3 else LINEN); cv.set(px_ + 1, py_ + 1, RED[1] if i % 2 else D_OUT)
        elif k == 'coins':
            for i in range(t[3] if len(t) > 3 else 4):
                cv.set(x + r.randrange(-4, 5), y + r.randrange(-2, 3), GOLD[1] if i % 2 else BRASS[3])
        elif k == 'dice':
            cv.rect(x, y, 2, 2, LINEN); cv.rect(x + 3, y + 1, 2, 2, LINEN); cv.set(x, y, D_OUT); cv.set(x + 4, y + 2, D_OUT)
        elif k == 'mug':
            cv.rect(x, y, 3, 4, WOOD[2]); cv.hline(x, y, 3, CANVAS[2]); cv.set(x + 3, y + 1, WOOD[1])
        elif k == 'dividers':
            cv.line(x, y, x + 3, y + 7, IRON[5]); cv.line(x, y, x - 3, y + 7, IRON[4]); cv.set(x, y, BRASS[3])
        elif k == 'ship':                                                  # a little ship model / marker
            cv.rect(x, y + 3, 6, 2, WOOD[4]); cv.vline(x + 3, y - 2, 5, WOOD[1]); cv.rect(x + 1, y - 1, 2, 3, SAIL[2])
        elif k == 'pipe':
            cv.line(x, y, x + 5, y + 1, WOOD[1]); cv.rect(x + 5, y - 1, 2, 3, WOOD[2]); cv.set(x + 5, y - 1, EMBER)
        elif k == 'rope':
            coil(cv, x, y, t[3] if len(t) > 3 else 4)
        elif k == 'hat':                                                   # an officer's bicorne
            cv.ellipse(x + 5, y + 2, 6, 2, NAVY[0]); cv.rect(x + 2, y, 7, 2, NAVY[1]); cv.set(x + 5, y, GOLD[1])
        elif k == 'tools':
            cv.line(x, y, x + 6, y, IRON[4]); cv.rect(x + 6, y - 1, 3, 3, IRON[3])
            cv.line(x + 2, y + 4, x + 9, y + 3, WOOD[4]); cv.set(x + 10, y + 3, IRON[5])
        elif k == 'musket':
            cv.line(x, y, x + t[3], y + 1, WOOD[3]); cv.line(x + 4, y - 1, x + t[3] + 3, y, IRON[4])
        elif k == 'rag':
            cv.rect(x, y, 5, 3, CANVAS[1]); cv.set(x + 5, y + 1, CANVAS[1]); cv.set(x + 1, y + 1, CANVAS[0])


def coil(cv, x, y, rr=4):
    """A coil of rope seen from above."""
    for k in range(int(rr), 0, -1):
        cv.ellipse(x, y, k + 0.6, (k + 0.6) * 0.7, WOOD[3] if k % 2 else WOOD[5], fill=False)
    cv.set(x, y, WOOD[1]); cv.line(x + rr, y, x + rr + 4, y + 2, WOOD[4])


# ---------------------------------------------------------------------------
def table(w=28, h=18, seed=2, things=(), ramp=WOOD, round_=False):
    cv = Canvas(w, h + 4)
    if round_:
        K.lit_ellipse(cv, w / 2, (h - 3) / 2, w / 2 - 0.5, (h - 3) / 2 - 0.5, [ramp[2], ramp[3], ramp[3], ramp[4]])
        for yy in range(h):
            for xx in range(w):
                if cv.get(xx, yy) and not cv.get(xx, yy - 3) and yy > h / 2:
                    pass
        cv.ellipse(w / 2, h - 3, w / 2 - 3, 2, ramp[1])
        K.lit_ellipse(cv, w / 2, (h - 4) / 2, w / 2 - 0.5, (h - 4) / 2 - 0.5, [ramp[2], ramp[3], ramp[3], ramp[4]])
        cv.rect(w // 2 - 1, h - 3, 3, 6, ramp[1])
    else:
        _box(cv, 0, 0, w, h, 3, ramp=ramp, seed=seed)
        cv.rect(1, h, 2, 4, ramp[1]); cv.rect(w - 3, h, 2, 4, ramp[1])
    _things(cv, things, seed)
    return Piece(cv, block=(0, 3, w, h + 3), sh=3)


def desk(w=40, h=22, seed=3, things=()):
    """A writing desk with drawers down its front."""
    cv = Canvas(w, h + 3)
    _box(cv, 0, 0, w, h, 7, seed=seed)
    for x in range(2, w - 6, 9):
        cv.rect(x, h - 6, 7, 5, WOOD[2]); cv.hline(x, h - 6, 7, WOOD[3]); cv.set(x + 3, h - 4, BRASS[3])
    cv.rect(0, h, 2, 3, WOOD[1]); cv.rect(w - 2, h, 2, 3, WOOD[1])
    _things(cv, things, seed)
    return Piece(cv, block=(0, 4, w, h + 2), sh=4)


def side_table(seed=4, things=()):
    return table(18, 14, seed, things)


def stool(seed=0):
    cv = Canvas(10, 11)
    cv.ellipse(5, 3.5, 4, 2.5, WOOD[4]); cv.ellipse(5, 3, 3, 1.6, WOOD[5])
    cv.line(2, 5, 1, 10, WOOD[1]); cv.line(8, 5, 9, 10, WOOD[1]); cv.vline(5, 6, 4, WOOD[2])
    return Piece(cv, block=(1, 4, 9, 10), sh=2)


def sea_chest(seed=0, open_=False, w=24, ramp=WOOD, band=IRON):
    cv = Canvas(w, 18)
    cv.rect(0, 4, w, 12, ramp[2]); cv.rect(0, 2, w, 5, ramp[4]); cv.hline(0, 2, w, ramp[5])
    cv.hline(0, 7, w, ramp[1])
    for x in (3, w - 5):
        cv.rect(x, 2, 2, 14, band[3]); cv.vline(x, 2, 14, band[4])
    cv.rect(w // 2 - 1, 8, 3, 4, BRASS[2]); cv.set(w // 2, 10, D_OUT)
    if open_:
        cv.rect(0, 0, w, 4, ramp[1]); cv.rect(1, 3, w - 2, 4, D_OUT); cv.rect(3, 4, w - 6, 2, CANVAS[1])
    return Piece(cv, block=(0, 4, w, 16), sh=3)


def footlocker(seed=0, things=()):
    p = sea_chest(seed, w=16)
    _things(p.cv, things, seed)
    return p


def crate(w=20, h=20, seed=0, stencil=None, lid_off=False, straw=False):
    cv = Canvas(w, h)
    _box(cv, 0, 0, w, h, 6, grain=False, seed=seed)
    top = h - 6
    for yy in range(3, top, 4):
        cv.hline(1, yy, w - 2, WOOD[2])
    cv.line(1, top + 1, w - 2, h - 2, WOOD[2]); cv.vline(0, top, 6, WOOD[2])
    if stencil:
        cv.rect(w // 2 - 3, top + 1, 6, 4, D_OUT); cv.rect(w // 2 - 2, top + 2, 4, 2, stencil)
    if lid_off:
        cv.rect(2, 2, w - 4, top - 3, D_OUT)
        if straw:
            r = random.Random(seed)
            for _ in range(w * 2):
                cv.set(3 + r.randrange(w - 6), 3 + r.randrange(max(1, top - 5)), CANVAS[r.randrange(3)])
    return Piece(cv, sh=4)


def barrel(seed=0, powder=False, lying=False):
    if lying:
        cv = Canvas(22, 15)
        cv.rect(2, 2, 18, 11, WOOD[3]); cv.hline(2, 2, 18, WOOD[5]); cv.rect(2, 10, 18, 3, WOOD[1])
        for x in (5, 16):
            cv.vline(x, 2, 11, IRON[2])
        cv.ellipse(19, 7, 2.5, 5.5, WOOD[2]); cv.ellipse(19, 7, 1.2, 4, WOOD[1])
        return Piece(cv, block=(2, 5, 21, 14), sh=2)
    cv = Canvas(16, 20)
    cv.rect(2, 6, 12, 12, WOOD[3]); cv.rect(10, 6, 4, 12, WOOD[2]); cv.vline(3, 6, 12, WOOD[4])
    cv.ellipse(8, 6, 6, 3, WOOD[4]); cv.ellipse(8, 6, 4.6, 2, WOOD[2]); cv.hline(4, 6, 8, WOOD[1])
    for y in (9, 15):
        cv.hline(2, y, 12, IRON[2])
    cv.ellipse(8, 18, 6, 1.4, WOOD[1])
    if powder:
        cv.rect(5, 11, 6, 3, POWDER[1]); cv.set(7, 12, POWDER[0]); cv.set(8, 12, POWDER[0])
    return Piece(cv, block=(1, 6, 15, 19), sh=3)


def shot_pile(n=3, seed=0):
    """A pyramid of round shot, n balls on the bottom row."""
    cv = Canvas(n * 6 + 4, n * 4 + 6)
    for row in range(n):
        for i in range(n - row):
            x = 4 + row * 3 + i * 6
            y = cv.h - 5 - row * 4
            K.lit_ellipse(cv, x, y, 3, 3, IRON[1:5])
    return Piece(cv, sh=2, out=I_OUT)


def cannon(face='s', seed=0):
    """A long gun on its truck carriage, muzzle south (or east)."""
    cv = Canvas(22, 34)
    cv.rect(3, 12, 16, 16, WOOD[3]); cv.hline(3, 12, 16, WOOD[5]); cv.rect(3, 24, 16, 4, WOOD[1])
    for (x, y) in ((4, 15), (17, 15), (4, 26), (17, 26)):
        cv.ellipse(x, y, 2.5, 3.2, WOOD[1]); cv.ellipse(x, y, 1.2, 2, WOOD[2])
    cv.rect(8, 3, 6, 27, IRON[2]); cv.vline(8, 3, 27, IRON[4]); cv.vline(13, 3, 27, IRON[1])
    cv.rect(7, 2, 8, 3, IRON[3]); cv.ellipse(11, 30, 3.5, 2, IRON[1]); cv.ellipse(11, 30, 2, 1.2, I_OUT)
    for y in (9, 18):
        cv.hline(7, y, 8, IRON[3])
    if face == 'e':
        t = Canvas(34, 22)
        for y in range(34):
            for x in range(22):
                t.set(33 - y, x, cv.get(x, y))
        cv = t
        return Piece(cv, block=(2, 6, 32, 21), sh=3, out=I_OUT)
    return Piece(cv, block=(2, 10, 20, 33), sh=3, out=I_OUT)


def rack(seed=0, muskets=5, gap=None):
    """A free-standing musket rack (seen from the front), a gap where one is missing."""
    cv = Canvas(34, 30)
    cv.rect(1, 22, 32, 4, WOOD[3]); cv.hline(1, 22, 32, WOOD[5]); cv.rect(1, 26, 32, 2, WOOD[1])
    cv.rect(1, 6, 32, 3, WOOD[3]); cv.hline(1, 6, 32, WOOD[5])
    for x in (2, 31):
        cv.rect(x, 4, 2, 26, WOOD[2])
    for i in range(muskets):
        if gap is not None and i == gap:
            continue
        x = 5 + i * 6
        cv.vline(x, 0, 23, WOOD[3]); cv.vline(x + 1, 0, 6, IRON[4]); cv.rect(x - 1, 17, 3, 5, WOOD[4])
    return Piece(cv, block=(0, 20, 34, 29), sh=4)


def workbench(w=44, seed=0, things=()):
    cv = Canvas(w, 26)
    _box(cv, 0, 0, w, 18, 4, seed=seed)
    cv.rect(2, 18, 3, 7, WOOD[1]); cv.rect(w - 5, 18, 3, 7, WOOD[1]); cv.rect(2, 22, w - 4, 2, WOOD[2])
    cv.rect(w - 10, 2, 8, 5, IRON[3]); cv.hline(w - 10, 2, 8, IRON[5])          # the vice
    _things(cv, things, seed)
    return Piece(cv, block=(0, 4, w, 25), sh=4)


def brazier(seed=0, big=True):
    cv = Canvas(18, 24)
    cv.line(4, 23, 7, 14, IRON[1]); cv.line(13, 23, 10, 14, IRON[1]); cv.vline(8, 14, 9, IRON[2])
    cv.ellipse(8.5, 13, 7, 3, IRON[2]); cv.ellipse(8.5, 12, 6, 2, EMBER); cv.hline(3, 13, 12, IRON[3])
    r = random.Random(seed)
    for (x, y) in ((6, 9), (8, 6), (10, 8), (7, 4), (9, 3), (11, 10), (5, 11), (8, 9), (10, 5)):
        cv.set(x, y, FLAME[r.randrange(3)]); cv.set(x, y + 1, FLAME[(x + y) % 3]); cv.set(x, y + 2, FLAME[2])
    return Piece(cv, block=(3, 14, 15, 23), sh=3, out=I_OUT)


def stove(seed=0, pipe=40):
    """A pot-bellied iron stove, fire showing through its door, a pipe up to the wall."""
    cv = Canvas(22, 28 + pipe)
    y0 = pipe
    cv.rect(9, 0, 4, pipe + 2, IRON[2]); cv.vline(9, 0, pipe + 2, IRON[4])
    for y in range(6, pipe, 12):
        cv.hline(8, y, 6, IRON[3])
    K.lit_ellipse(cv, 11, y0 + 13, 8, 10, IRON[1:5])
    cv.rect(4, y0 + 2, 14, 3, IRON[3]); cv.hline(4, y0 + 2, 14, IRON[5])
    cv.rect(7, y0 + 12, 8, 6, I_OUT); cv.rect(8, y0 + 13, 6, 4, EMBER)
    for (x, y) in ((9, 14), (11, 13), (12, 15), (10, 16)):
        cv.set(x, y0 + y, FLAME[(x + y) % 3])
    cv.line(5, y0 + 22, 3, y0 + 27, IRON[1]); cv.line(17, y0 + 22, 19, y0 + 27, IRON[1])
    return Piece(cv, block=(3, y0 + 8, 19, y0 + 27), sh=3, out=I_OUT)


def globe(seed=0):
    cv = Canvas(18, 26)
    cv.line(4, 25, 9, 18, WOOD[1]); cv.line(14, 25, 9, 18, WOOD[1]); cv.vline(9, 16, 9, WOOD[2])
    K.lit_ellipse(cv, 9, 9, 7, 7, [NAVY[1], NAVY[2], NAVY[3], NAVY[3]])
    for (x, y, w_) in ((5, 6, 4), (10, 9, 3), (6, 12, 3)):
        cv.hline(x, y, w_, SAIL[1]); cv.hline(x + 1, y + 1, w_ - 1, SAIL[0])
    cv.ellipse(9, 9, 8, 8, BRASS[2], fill=False)
    return Piece(cv, block=(3, 17, 15, 25), sh=4)


def telescope(seed=0):
    cv = Canvas(22, 22)
    cv.line(5, 21, 10, 12, WOOD[1]); cv.line(15, 21, 10, 12, WOOD[1]); cv.line(10, 12, 10, 21, WOOD[2])
    cv.line(2, 12, 19, 3, BRASS[2]); cv.line(2, 13, 19, 4, BRASS[1]); cv.line(3, 13, 19, 5, BRASS[0])
    cv.set(19, 3, GLASS[1]); cv.set(19, 4, GLASS[0])
    return Piece(cv, block=(4, 15, 17, 21), sh=3)


def coatstand(seed=0, coat=GREY):
    cv = Canvas(14, 34)
    cv.vline(7, 2, 30, WOOD[2]); cv.vline(6, 2, 30, WOOD[4])
    cv.line(2, 33, 7, 29, WOOD[1]); cv.line(12, 33, 7, 29, WOOD[1])
    cv.rect(2, 5, 10, 18, coat[0]); cv.rect(3, 6, 4, 16, coat[1]); cv.vline(7, 6, 16, coat[0])
    cv.rect(3, 3, 8, 3, coat[1])
    for y in (9, 13, 17):
        cv.set(8, y, GOLD[1])
    return Piece(cv, block=(2, 26, 12, 33), sh=5, out=C_OUT)


def cot(seed=0, blanket=GREY, made=True):
    """A narrow officer's cot, head to the north."""
    cv = Canvas(22, 38)
    cv.rect(0, 0, 22, 36, WOOD[2]); cv.hline(0, 0, 22, WOOD[4]); cv.rect(0, 33, 22, 3, WOOD[1])
    cv.rect(2, 2, 18, 30, LINEN); cv.rect(4, 3, 14, 6, SAIL[2]); cv.hline(4, 8, 14, SAIL[0])
    if made:
        cv.rect(2, 11, 18, 21, blanket[0]); cv.hline(2, 11, 18, LINEN); cv.hline(2, 12, 18, blanket[1])
    else:
        for y in range(11, 32):
            off = int(2 * math.sin(y * 0.5))
            cv.hline(2 + max(0, off), y, 18 - abs(off), blanket[(y // 3) % 2])
    cv.rect(1, 36, 2, 2, WOOD[1]); cv.rect(19, 36, 2, 2, WOOD[1])
    return Piece(cv, block=(0, 4, 22, 37), sh=3)


def bunk(seed=0, blanket=OLIVE, kind='made', things=()):
    """A marine's bunk, head to the north. kind: made, sleeper, rumpled, stripped, officer."""
    r = random.Random(seed)
    cv = Canvas(20, 34)
    cv.rect(0, 0, 20, 32, WOOD[2]); cv.hline(0, 0, 20, WOOD[4]); cv.vline(0, 0, 32, WOOD[3])
    cv.rect(0, 29, 20, 3, WOOD[1])
    cv.rect(2, 2, 16, 26, CANVAS[1]); cv.rect(3, 3, 14, 5, LINEN); cv.hline(3, 7, 14, CANVAS[0])
    if kind == 'made':
        cv.rect(2, 10, 16, 18, blanket[0]); cv.hline(2, 10, 16, blanket[1]); cv.hline(2, 11, 16, LINEN)
    elif kind == 'officer':                                             # Tamsin's: tight, her coat folded at the foot
        # cutscene r32: a navy blanket with a red block read as a locker (2/3); the same olive blanket as the room's
        # other bunks, the folded navy coat small at the foot
        cv.rect(2, 10, 16, 18, blanket[0]); cv.hline(2, 10, 16, blanket[1]); cv.hline(2, 11, 16, LINEN)
        cv.rect(5, 21, 10, 5, NAVY[1]); cv.hline(5, 21, 10, NAVY[3]); cv.set(7, 23, GOLD[1]); cv.set(12, 23, GOLD[1])
        cv.hline(5, 26, 10, D_OUT)
    elif kind == 'sleeper':
        cv.rect(2, 9, 16, 19, blanket[0]); cv.hline(2, 9, 16, blanket[1])
        K.lit_ellipse(cv, 9 + r.choice((-1, 0, 1)), 5, 3, 2.5, [WOOD[3], WOOD[4], WOOD[5]])
        cv.hline(6, 3, 6, r.choice((WOOD[1], TAR[0], CANVAS[0])))
        for y in range(12, 27, 2):
            cv.set(4 + (y % 5), y, blanket[1])
    elif kind == 'rumpled':
        for y in range(9, 28):
            off = int(3 * math.sin(y * 0.6 + seed))
            cv.hline(2 + max(0, off), y, 16 - abs(off), blanket[(y // 2 + seed) % 2])
        cv.rect(10, 4, 7, 4, LINEN)
    elif kind == 'stripped':
        cv.rect(2, 2, 16, 26, CANVAS[1])
        for y in range(4, 28, 4):
            cv.hline(3, y, 14, CANVAS[0])
        cv.rect(4, 18, 12, 5, blanket[0]); cv.hline(4, 18, 12, blanket[1])  # the blanket folded at the foot
    _things(cv, things, seed)
    return Piece(cv, block=(0, 2, 20, 33), sh=3)


def kitbag(seed=0):
    cv = Canvas(16, 12)
    K.lit_ellipse(cv, 8, 6, 7, 4.5, [CANVAS[0], CANVAS[1], CANVAS[1], CANVAS[2]])
    cv.line(1, 5, 4, 3, TAR[0]); cv.hline(5, 6, 6, TAR[0])
    return Piece(cv, block=(1, 4, 15, 11), sh=2)


def boots(seed=0):
    cv = Canvas(12, 10)
    for (x, y) in ((1, 2), (6, 3)):
        cv.rect(x, y, 4, 6, TAR[0]); cv.rect(x, y + 5, 5, 2, D_OUT); cv.hline(x, y, 4, TAR[1])
    return Piece(cv, flat=False, block=None, sh=1)


def bucket(seed=0, mop=False):
    cv = Canvas(14, 16)
    cv.rect(3, 6, 8, 9, WOOD[2]); cv.ellipse(7, 6, 4, 2, WOOD[4]); cv.ellipse(7, 6, 3, 1.2, PUD[0] if False else D_OUT)
    cv.hline(3, 10, 8, IRON[2]); cv.line(3, 6, 7, 1, IRON[3]); cv.line(7, 1, 11, 6, IRON[3])
    if mop:
        cv.line(9, 6, 13, 0, WOOD[3])
    return Piece(cv, block=(2, 7, 12, 15), sh=2)


def lantern(seed=0, lit=True):
    cv = Canvas(10, 12)
    cv.rect(2, 3, 6, 7, BRASS[1]); cv.rect(3, 4, 4, 5, GLASS[1] if not lit else FLAME[1])
    if lit:
        cv.set(4, 5, FLAME[2]); cv.set(5, 6, CREAM)
    cv.hline(1, 2, 8, BRASS[2]); cv.hline(1, 10, 8, BRASS[0]); cv.set(4, 0, BRASS[2]); cv.set(5, 1, BRASS[2])
    return Piece(cv, block=None, sh=1, out=X_OUT)


def straw_pile(rx=14, ry=7, seed=0):
    cv = Canvas(int(rx * 2 + 4), int(ry * 2 + 4))
    r = random.Random(seed)
    for _ in range(int(rx * ry * 2.2)):
        a, d = r.uniform(0, 6.283), math.sqrt(r.random())
        x, y = int(rx + 2 + math.cos(a) * d * rx), int(ry + 2 + math.sin(a) * d * ry)
        ln = r.choice((2, 3, 4))
        dx = r.choice((-1, 1))
        for i in range(ln):
            cv.set(x + i * dx, y - i // 2, (CANVAS[1], CANVAS[2], CANVAS[0])[(i + x + y) % 3])
    return Piece(cv, flat=True)


def rug(w, h, field=RED, border=GOLD, seed=0, worn=0.3, fringe=True, turned=None, pattern='diamond'):
    """A worn rug: field, a border band, fringe at the short ends, bare patches,
    one corner turned under (turned = 'ne'/'nw'/'se'/'sw')."""
    r = random.Random(seed)
    cv = Canvas(w + (4 if fringe else 0), h)
    ox = 2 if fringe else 0
    cv.rect(ox, 0, w, h, field[0])
    cv.rect(ox + 3, 3, w - 6, h - 6, field[1])
    for x in range(ox, ox + w):
        cv.set(x, 1, border[0]); cv.set(x, h - 2, border[0])
    for y in range(h):
        cv.set(ox + 1, y, border[0]); cv.set(ox + w - 2, y, border[0])
    cx, cy = ox + w / 2, h / 2
    for y in range(4, h - 4):
        for x in range(ox + 4, ox + w - 4):
            if pattern == 'diamond':
                d = abs((x - cx) / (w / 2 - 6)) + abs((y - cy) / (h / 2 - 5))
                if 0.9 < (d * 3) % 2 < 1.15:
                    cv.set(x, y, border[0])
            elif pattern == 'bands':
                if (x - ox) % 14 in (0, 1):
                    cv.set(x, y, field[0] if (x - ox) % 14 == 0 else border[0])
    for _ in range(int(worn * w * h / 30)):                                # threadbare patches
        x, y = ox + 4 + r.randrange(max(1, w - 8)), 4 + r.randrange(max(1, h - 8))
        for k in range(r.randrange(3, 9)):
            xx, yy = x + r.randrange(-3, 4), y + r.randrange(-2, 3)
            if cv.get(xx, yy) in (field[1], border[0]):
                cv.set(xx, yy, field[0])
    if fringe:
        for y in range(1, h - 1, 2):
            cv.set(0, y, CANVAS[2]); cv.set(1, y, CANVAS[1])
            cv.set(w + 2, y, CANVAS[1]); cv.set(w + 3, y, CANVAS[2])
    if turned:
        n = min(10, h // 2)
        for i in range(n):
            for j in range(n - i):
                x = (ox + j) if 'w' in turned else (ox + w - 1 - j)
                y = i if 'n' in turned else h - 1 - i
                cv.set(x, y, 0)
        for i in range(n):                                                 # the turned flap shows its back
            x = (ox + i) if 'w' in turned else (ox + w - 1 - i)
            y = (n - 1 - i) if 'n' in turned else (h - n + i)
            cv.set(x, y, field[0])
    return Piece(cv, flat=True)


def grating(rx=26, ry=18):
    """The oubliette's iron grate over the pit: a ring and bars over darkness."""
    cv = Canvas(rx * 2 + 4, ry * 2 + 4)
    cx, cy = rx + 2, ry + 2
    for y in range(cv.h):
        for x in range(cv.w):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if d <= 1:
                cv.set(x, y, I_OUT if d < 0.92 else IRON[3])
                if d > 0.97:
                    cv.set(x, y, IRON[1])
    for x in range(cx - rx + 4, cx + rx - 3, 6):
        for y in range(cv.h):
            if cv.get(x, y) == I_OUT:
                cv.set(x, y, IRON[3]); cv.set(x + 1, y, IRON[1])
    for y in (cy - ry // 2, cy + ry // 2):
        for x in range(cv.w):
            if cv.get(x, y) in (I_OUT, IRON[3], IRON[1]) and math.hypot((x - cx) / rx, (y - cy) / ry) < 0.95:
                cv.set(x, y, IRON[4])
    cv.rect(cx + rx - 10, cy - 2, 5, 4, IRON[5]); cv.set(cx + rx - 8, cy, I_OUT)    # the padlock
    return Piece(cv, flat=True)


def pen(w=40, h=30, seed=0, gate_open=False):
    """A hound pen: a timber fence round three sides (the wall is the fourth), straw inside."""
    cv = Canvas(w, h)
    r = random.Random(seed)
    for _ in range(w * h // 3):
        x, y = 3 + r.randrange(w - 6), 2 + r.randrange(h - 6)
        cv.set(x, y, CANVAS[r.randrange(3)])
    for y in range(0, h - 3):
        for x in (0, w - 3):
            cv.set(x, y, WOOD[3]); cv.set(x + 1, y, WOOD[2]); cv.set(x + 2, y, WOOD[1])
    for x in range(0, w):
        if gate_open and w // 2 - 6 < x < w // 2 + 6:
            continue
        cv.set(x, h - 5, WOOD[4]); cv.set(x, h - 4, WOOD[3]); cv.set(x, h - 3, WOOD[1])
    for x in range(0, w, 8):
        cv.rect(x, h - 8, 2, 8, WOOD[2]); cv.set(x, h - 8, WOOD[5])
    return Piece(cv, block=None, sh=2)


def shackles(seed=0):
    cv = Canvas(18, 10)
    for k in range(6):
        cv.ellipse(2 + k * 2, 4 + (k % 2), 1.2, 0.8, IRON[3], fill=False)
    cv.ellipse(14, 5, 2.5, 2, IRON[4], fill=False); cv.ellipse(15, 7, 2, 1.6, IRON[3], fill=False)
    return Piece(cv, flat=True)


def flag_bin(seed=0, cols=(RED, GOLD, NAVY)):
    """An open bin of rolled signal flags."""
    cv = Canvas(24, 20)
    _box(cv, 0, 4, 24, 15, 6, grain=False)
    cv.rect(2, 5, 20, 7, D_OUT)
    r = random.Random(seed)
    for i in range(7):
        c = cols[i % len(cols)]
        x = 2 + i * 3
        cv.rect(x, 2 + r.randrange(3), 3, 8, c[1]); cv.vline(x, 3, 6, c[0])
    return Piece(cv, block=(0, 8, 24, 19), sh=3)


def flags_on_table(seed=0):
    p = table(34, 18, seed)
    cv = p.cv
    for (x, y, c) in ((3, 3, RED), (14, 2, GOLD), (22, 5, NAVY)):
        cv.rect(x, y, 10, 7, c[1]); cv.hline(x, y, 10, c[0]); cv.vline(x + 9, y, 7, c[0])
    cv.rect(9, 8, 8, 4, SAIL[2]); cv.rect(9, 8, 4, 4, RED[1])
    return p


def lectern(seed=0):
    cv = Canvas(16, 24)
    cv.rect(1, 2, 14, 9, WOOD[3]); cv.hline(1, 2, 14, WOOD[5])
    cv.rect(2, 3, 12, 6, LINEN); cv.vline(8, 3, 6, CANVAS[0])
    for y in (5, 7):
        cv.hline(3, y, 4, CANVAS[0]); cv.hline(9, y, 4, CANVAS[0])
    cv.rect(6, 11, 4, 11, WOOD[2]); cv.rect(3, 21, 10, 2, WOOD[1])
    return Piece(cv, block=(2, 12, 14, 23), sh=4)


def dog_bed(seed=0):
    cv = Canvas(26, 18)
    K.lit_ellipse(cv, 13, 9, 12, 7.5, [WOOD[2], WOOD[3], WOOD[4], WOOD[4]])
    K.lit_ellipse(cv, 13, 9, 9, 5, [RED[0], RED[1], RED[1], RED[2]])
    cv.line(3, 14, 7, 12, LINEN); cv.set(2, 14, LINEN); cv.set(8, 12, LINEN)          # a gnawed bone
    return Piece(cv, block=(2, 6, 24, 16), sh=2)


def candle_stand(seed=0):
    cv = Canvas(12, 30)
    cv.vline(6, 8, 19, BRASS[2]); cv.vline(5, 8, 19, BRASS[3])
    cv.ellipse(6, 27, 4.5, 2, BRASS[1]); cv.ellipse(6, 8, 3.5, 1.5, BRASS[2])
    cv.rect(5, 2, 2, 6, CREAM); cv.set(5, 1, FLAME[1]); cv.set(6, 0, FLAME[2]); cv.set(6, 1, FLAME[0])
    return Piece(cv, block=(1, 24, 11, 29), sh=5, out=X_OUT)


def broom(seed=0):
    cv = Canvas(20, 8)
    cv.line(0, 2, 13, 4, WOOD[3]); cv.rect(13, 1, 6, 6, CANVAS[0]); cv.vline(13, 1, 6, TAR[0])
    return Piece(cv, flat=False, block=None, sh=1)


def sacks(seed=0, n=3):
    cv = Canvas(30, 18)
    for i, (x, y) in enumerate(((7, 10), (17, 11), (12, 6))[:n]):
        K.lit_ellipse(cv, x, y, 6, 5, [CANVAS[0], CANVAS[1], CANVAS[1], CANVAS[2]])
        cv.set(x, y - 4, TAR[0])
    return Piece(cv, block=(1, 7, 29, 17), sh=3)


def chart_rolls(seed=0):
    """A barrel full of rolled charts."""
    p = barrel(seed)
    cv = p.cv
    r = random.Random(seed)
    for i in range(6):
        x = 4 + i * 2
        cv.rect(x, 0 + r.randrange(3), 2, 7, CANVAS[2] if i % 2 else LINEN); cv.set(x, 0, CANVAS[0])
    return p


def map_table(w=54, h=40, seed=5, kind='sea'):
    """The big chart table: the drained sea in brown and the old sea in blue,
    soundings, a ruled course to the five towers, dividers and a lamp."""
    cv = Canvas(w, h + 5)
    _box(cv, 0, 0, w, h, 5, seed=seed)
    cv.rect(0, h, 3, 5, WOOD[1]); cv.rect(w - 3, h, 3, 5, WOOD[1])
    x0, y0, ww, hh = 3, 3, w - 6, h - 10
    cv.rect(x0, y0, ww, hh, CANVAS[2]); cv.rect(x0 + 1, y0 + 1, ww - 2, hh - 2, LINEN)
    r = random.Random(seed)
    for y in range(y0 + 2, y0 + hh - 2):                                   # coastlines (sinuous)
        e1 = int(x0 + 8 + 4 * math.sin(y * 0.4 + seed) + 2 * math.sin(y * 1.3))
        for x in range(x0 + 2, e1):
            cv.set(x, y, CANVAS[1])
        cv.set(e1, y, TAR[0])
    for (cx, cy, rr) in ((x0 + ww - 12, y0 + 8, 4), (x0 + ww - 18, y0 + hh - 7, 3)):
        cv.ellipse(cx, cy, rr, rr * 0.7, CANVAS[1]); cv.ellipse(cx, cy, rr, rr * 0.7, TAR[0], fill=False)
    for _ in range(14):                                                    # soundings
        cv.set(x0 + 14 + r.randrange(ww - 20), y0 + 3 + r.randrange(hh - 6), CANVAS[0])
    if kind == 'towers':                                                   # five towers ringed in red, pins in them
        cx, cy = x0 + ww // 2 + 3, y0 + hh // 2
        pts = [(int(cx + 15 * math.cos(a)), int(cy + 10 * math.sin(a))) for a in
               [math.radians(-90 + 72 * i + (7 if i % 2 else -5)) for i in range(5)]]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            cv.line(a[0], a[1], b[0], b[1], RED[0])
        for (x, y) in pts:
            cv.ellipse(x, y, 2, 1.6, RED[1], fill=False); cv.set(x, y, RED[2]); cv.set(x, y - 2, BRASS[3])
        _things(cv, [('dividers', x0 + 8, y0 + 3), ('papers', x0 + ww - 8, y0 + hh - 4, 2), ('ink', 4, h - 9)], seed)
    else:
        pts = [(x0 + 10, y0 + hh - 6), (x0 + 22, y0 + hh - 12), (x0 + ww - 12, y0 + 8)]
        for a, b in zip(pts, pts[1:]):
            cv.line(a[0], a[1], b[0], b[1], RED[1])
        for (x, y) in pts:
            cv.set(x, y, RED[2])
        _things(cv, [('dividers', x0 + 26, y0 + 4), ('ship', x0 + 16, y0 + hh - 9), ('lamp', w - 9, h - 13)], seed)
    return Piece(cv, block=(0, 3, w, h + 4), sh=4)


def trough(w=40, seed=0):
    """A stone water trough, the water dark and still."""
    cv = Canvas(w, 18)
    cv.rect(0, 2, w, 14, GRAN[3]); cv.hline(0, 2, w, GRAN[5]); cv.rect(0, 12, w, 4, GRAN[1])
    cv.rect(3, 4, w - 6, 7, PUD[0]); cv.hline(3, 4, w - 6, F_SH); cv.hline(6, 7, 6, PUD[1]); cv.hline(w - 14, 9, 5, PUD[1])
    return Piece(cv, block=(0, 4, w, 16), sh=3, out=W_OUT)


def chopping_block(seed=0):
    """The kennel-master's block: a round of oak, a cleaver in it, scraps."""
    cv = Canvas(20, 20)
    cv.rect(3, 9, 14, 8, WOOD[2]); cv.vline(3, 9, 8, WOOD[3])
    cv.ellipse(10, 9, 7, 3.5, WOOD[4]); cv.ellipse(10, 9, 4.5, 2, WOOD[3]); cv.ellipse(10, 9, 2, 1, WOOD[4])
    cv.line(9, 8, 13, 3, IRON[5]); cv.rect(12, 1, 4, 3, IRON[4]); cv.line(8, 9, 5, 12, WOOD[1])
    cv.rect(5, 7, 3, 2, RED[0]); cv.set(15, 10, RED[1])
    return Piece(cv, block=(3, 9, 17, 18), sh=3)


def chain_stake(seed=0):
    cv = Canvas(22, 10)
    cv.ellipse(3, 5, 2.5, 2, IRON[3]); cv.set(3, 4, IRON[5])
    for k in range(7):
        cv.ellipse(6 + k * 2, 5 + (k % 2), 1.2, 0.8, IRON[3], fill=False)
    cv.ellipse(20, 6, 1.8, 1.6, IRON[4], fill=False)
    return Piece(cv, flat=True)


def plank_bed(seed=0, blanket=GREY):
    """A prisoner's plank bed, a thin grey blanket kicked half off."""
    cv = Canvas(18, 30)
    cv.rect(0, 0, 18, 28, WOOD[2]); cv.hline(0, 0, 18, WOOD[4])
    for x in (5, 11):
        cv.vline(x, 1, 26, WOOD[1])
    cv.rect(0, 25, 18, 3, WOOD[1])
    for y in range(12, 25):
        off = int(2 * math.sin(y * 0.7 + seed))
        cv.hline(2 + max(0, off), y, 12 - abs(off), blanket[(y // 3) % 2])
    cv.rect(0, 28, 2, 2, WOOD[1]); cv.rect(16, 28, 2, 2, WOOD[1])
    return Piece(cv, block=(0, 3, 18, 29), sh=2)


def rowboat(seed=0, w=40):
    """A station boat hauled up on the rock, keel to the south-east, oars across the thwarts."""
    cv = Canvas(w, 20)
    for y in range(2, 18):
        half = (w / 2 - 2) * math.sqrt(max(0.0, 1 - ((y - 10) / 8.5) ** 2))
        for x in range(int(w / 2 - half), int(w / 2 + half)):
            cv.set(x, y, WOOD[2])
    for y in range(4, 16):
        half = (w / 2 - 5) * math.sqrt(max(0.0, 1 - ((y - 10) / 6.5) ** 2))
        for x in range(int(w / 2 - half), int(w / 2 + half)):
            cv.set(x, y, WOOD[1] if (x // 3) % 2 else D_OUT)
    for x in (w // 2 - 7, w // 2 + 6):
        cv.vline(x, 4, 12, WOOD[3]); cv.vline(x + 1, 4, 12, WOOD[4])
    cv.line(4, 6, w - 6, 13, WOOD[4]); cv.line(4, 7, w - 6, 14, WOOD[2])
    for x in range(2, w - 2):
        y = int(10 - 8 * math.sqrt(max(0.0, 1 - ((x - w / 2) / (w / 2 - 2)) ** 2)))
        cv.set(x, y + 1, WOOD[5])
    return Piece(cv, block=(2, 5, w - 2, 18), sh=3)


def mast(seed=0, h=60, flag=True):
    """The station's signal mast: a tarred spar, a yard, stays, the Admiralty colour streaming east."""
    cv = Canvas(36, h + 6)
    cv.vline(10, 0, h, WOOD[2]); cv.vline(11, 0, h, WOOD[1]); cv.vline(9, 0, h, WOOD[3])
    cv.hline(3, 12, 16, WOOD[2]); cv.hline(3, 13, 16, WOOD[1])
    cv.line(10, 2, 0, h, CANVAS[0]); cv.line(11, 2, 22, h, CANVAS[0])
    cv.ellipse(10, h + 1, 5, 2.5, IRON[2]); cv.rect(8, h - 2, 5, 3, IRON[3])
    if flag:
        for y in range(1, 9):
            for x in range(12, 33):
                wave = int(1.6 * math.sin((x - 12) * 0.45 + seed))
                if 1 <= y + wave <= 8:
                    cv.set(x, y + wave, NAVY[2] if y < 5 else NAVY[1])
        cv.set(17, 4, GOLD[1]); cv.set(18, 4, GOLD[1]); cv.set(17, 5, GOLD[0])
    return Piece(cv, block=(5, h - 3, 16, h + 4), sh=6)


def tarp_stack(seed=0):
    """Crates under a lashed tarpaulin, ropes over it."""
    cv = Canvas(34, 24)
    K.lit_ellipse(cv, 17, 11, 16, 9, [OLIVE[0], OLIVE[0], OLIVE[1], OLIVE[1]])
    cv.rect(2, 13, 30, 9, OLIVE[0]); cv.hline(2, 13, 30, OLIVE[1])
    for x in (9, 24):
        cv.vline(x, 2, 20, CANVAS[1])
    cv.line(2, 8, 32, 16, CANVAS[1])
    return Piece(cv, block=(1, 8, 33, 23), sh=4)


def lifebuoy(seed=0):
    cv = Canvas(14, 14)
    cv.ellipse(7, 7, 6, 6, RED[1]); cv.ellipse(7, 7, 3, 3, 0)
    for (x, y) in ((7, 1), (7, 12), (1, 7), (12, 7)):
        cv.rect(x - 1, y - 1, 2, 2, SAIL[2])
    return Piece(cv, flat=True)


def oil_cask(seed=0):
    p = barrel(seed)
    p.cv.rect(5, 11, 6, 3, GOLD[0]); p.cv.set(7, 12, D_OUT)
    return p


def wick_spool(seed=0):
    cv = Canvas(12, 10)
    cv.ellipse(6, 5, 5, 3.5, WOOD[3]); cv.ellipse(6, 5, 3.5, 2.2, LINEN); cv.ellipse(6, 5, 1.2, 0.8, WOOD[1])
    return Piece(cv, block=None, sh=1)


def merlon(seed=0):
    """A raised block of the gallery parapet: whitewashed top, its face dropping towards the sea."""
    cv = Canvas(14, 14)
    cv.rect(0, 0, 14, 7, GRAN[5]); cv.hline(0, 0, 14, GRAN[5]); cv.rect(0, 5, 14, 2, GRAN[3])
    cv.rect(0, 7, 14, 6, GRAN[2]); cv.vline(13, 1, 12, GRAN[1]); cv.hline(0, 13, 14, W_OUT)
    return Piece(cv, block=(0, 0, 14, 7), sh=2, out=W_OUT)


def handcart(seed=0, load='sacks'):
    """A two-wheeled hand cart, shafts to the west, loaded with sacks or kegs."""
    cv = Canvas(40, 26)
    _box(cv, 8, 6, 26, 14, 5, seed=seed)
    cv.hline(0, 12, 9, WOOD[2]); cv.hline(0, 15, 9, WOOD[2]); cv.hline(0, 13, 9, WOOD[4])
    for wx in (12, 30):
        K.lit_ellipse(cv, wx, 19, 4, 5, [WOOD[1], WOOD[2], WOOD[3], WOOD[4]])
        cv.ellipse(wx, 19, 1.2, 1.4, IRON[1])
    if load == 'sacks':
        for (x, y) in ((14, 6), (22, 5), (18, 2)):
            K.lit_ellipse(cv, x, y + 3, 5, 4, [CANVAS[0], CANVAS[0], CANVAS[1], CANVAS[2]])
            cv.set(x, y, TAR[0])
    else:
        for x in (14, 24):
            K.lit_ellipse(cv, x, 6, 5, 5, WOOD[1:], light=(-0.7, -0.5))
            cv.hline(x - 4, 4, 9, IRON[1]); cv.hline(x - 4, 8, 9, IRON[1])
    return Piece(cv, block=(6, 10, 36, 24), sh=4)


def dummy(seed=0, hit=False):
    """A drill dummy: a straw man on a post, a painted target on his chest."""
    cv = Canvas(18, 34)
    cv.vline(9, 14, 19, WOOD[2]); cv.vline(8, 14, 19, WOOD[3])
    cv.hline(2, 13, 14, WOOD[3]); cv.hline(2, 14, 14, WOOD[1])
    K.lit_ellipse(cv, 9, 16, 6, 7, [CANVAS[0], CANVAS[0], CANVAS[1], CANVAS[2]])
    K.lit_ellipse(cv, 9, 6, 4, 4, [CANVAS[0], CANVAS[1], CANVAS[2]])
    cv.ellipse(9, 16, 3, 3, RED[1], fill=False); cv.set(9, 16, RED[1])
    for (x, y) in ((4, 10), (14, 12), (6, 20)):
        cv.set(x, y, CANVAS[2]); cv.set(x - 1, y + 1, CANVAS[1])
    if hit:
        cv.line(12, 15, 17, 11, WOOD[4])
    cv.ellipse(9, 32, 4, 1.5, WOOD[1])
    return Piece(cv, block=(5, 26, 13, 34), sh=5)


def sandbags(w=36, rows=2, seed=0):
    """A low wall of sandbags, laid in staggered courses."""
    r = random.Random(seed)
    cv = Canvas(w, 6 + rows * 5)
    for row in range(rows):
        y = 3 + (rows - 1 - row) * 5
        x = 2 + (3 if row % 2 else 0)
        while x < w - 6:
            bw = r.choice((8, 9, 10))
            K.lit_ellipse(cv, x + bw // 2, y + 2, bw // 2, 3, [CANVAS[0], CANVAS[0], CANVAS[1], CANVAS[2]])
            cv.set(x + 1, y + 2, TAR[0])
            x += bw - 1
    return Piece(cv, block=(1, 2, w - 1, 6 + rows * 5), sh=3)


def bollard(seed=0):
    """An iron mooring post with a turn of rope round it."""
    cv = Canvas(12, 16)
    cv.rect(3, 3, 6, 10, IRON[2]); cv.vline(3, 3, 10, IRON[4]); cv.vline(8, 3, 10, IRON[1])
    K.lit_ellipse(cv, 6, 3, 4, 2, IRON[1:5])
    cv.hline(2, 8, 8, CANVAS[1]); cv.hline(2, 9, 8, CANVAS[0])
    return Piece(cv, block=(2, 8, 10, 14), sh=3)


def rope_coil(rr=6, seed=0):
    cv = Canvas(int(rr * 2 + 6), int(rr * 2 + 4))
    coil(cv, rr + 2, rr + 1, rr)
    return Piece(cv, flat=False, block=(0, 0, 1, 1), sh=1)


def net_heap(seed=0, w=34, h=16):
    """A fishing net heaped to dry, its cork floats along the top."""
    r = random.Random(seed)
    cv = Canvas(w, h)
    for y in range(h):
        for x in range(w):
            e = ((x - w / 2) / (w / 2 - 1)) ** 2 + ((y - h / 2) / (h / 2 - 1)) ** 2
            if e <= 1 + r.uniform(-0.15, 0.1):
                cv.set(x, y, CANVAS[0] if (x + y) % 3 == 0 or (x - y) % 3 == 0 else WOOD[1])
    for k in range(5):
        x = 4 + k * (w - 8) // 4
        cv.rect(x, 3 + (k % 2), 3, 2, CANVAS[2])
    return Piece(cv, block=(2, 4, w - 2, h - 2), sh=2)


def nest(seed=0, rx=20, ry=8):
    """A nest of shoal things in the straw: a ring of torn sailcloth and weed,
    a hollow in the middle, shells and bones round it (flat: walked over)."""
    r = random.Random(seed)
    cv = Canvas(int(rx * 2 + 4), int(ry * 2 + 4))
    cx, cy = rx + 2, ry + 2
    for y in range(cv.h):
        for x in range(cv.w):
            e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 0.35 < e <= 1.0 and r.random() < 0.8:
                cv.set(x, y, (CANVAS[0], CANVAS[1], WOOD[2], OLIVE[0])[(x * 3 + y * 5 + r.randrange(2)) % 4])
            elif e <= 0.35:
                cv.set(x, y, WOOD[1] if r.random() < 0.7 else WOOD[2])
    for _ in range(7):
        a = r.uniform(0, 6.283)
        x, y = int(cx + math.cos(a) * rx * 1.05), int(cy + math.sin(a) * ry * 1.05)
        cv.set(x, y, LINEN); cv.set(x + 1, y, CANVAS[2])
    return Piece(cv, flat=True)
