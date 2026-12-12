"""Interior tileset: houses, inn, shop, chapel, lighthouse rooms.

Rooms are drawn in 3/4 view: a dark wall cap row, then wall faces (2 rows),
then floor. Furniture sits on the upper layer over a floor so it can be placed
on wood or stone floors (suffix _s = on stone)."""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
from tileset import Tileset, terrain_quadrants, SOLID, COUNTER, DOOR  # noqa: E402
import textures as T  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


# 1 floors, 2 walls, 3 furniture wood + cloth, 4 misc (fire, plants, glass, metal)
FLOOR = H('#140c10', '#5c3a24', '#7c5232', '#9c6c40', '#56565e', '#74747c', '#94949a',
          '#6c2430', '#94343c', '#b85048', '#d8b468', '#3c3c44', '#0c0808', '#c8a070', '#e8d0a0')
WALL = H('#140c10', '#a8927c', '#c8b49a', '#e2d2b8', '#5a3a22', '#7c5432', '#a07444',
         '#5e6270', '#7e8494', '#a2a8b6', '#3c5a7c', '#88b8dc', '#d8ecf8', '#0c0808', '#806848')
FURN = H('#140c10', '#4a2c1c', '#6c4428', '#8c5c34', '#b07c48', '#2c4c84', '#4870b0', '#78a0d8',
         '#a03838', '#c85a4a', '#e8e0d0', '#b8b0a4', '#d8b050', '#706858', '#3a6a3a')
MISC = H('#c83c1c', '#f08c28', '#f8d860', '#fff8d0', '#2c5a2c', '#3e7c34', '#6cac48',
         '#8c5030', '#b87850', '#5c6878', '#98a8bc', '#d0e4f4', '#9cd0ec', '#ffffff', '#140c10')

OUT = P(1, 1)
WD = [P(1, 2), P(1, 3), P(1, 4)]          # wood floor dark/mid/light
ST = [P(1, 5), P(1, 6), P(1, 7)]          # stone floor
RUG = [P(1, 8), P(1, 9), P(1, 10)]
RUG_GOLD = P(1, 11)
VOID = P(1, 13)


def stone_floor(seed=0):
    c = Canvas(16, 16)
    r = random.Random(seed)
    for y in range(16):
        for x in range(16):
            ly, lx = y % 8, (x + (4 if (y // 8) % 2 else 0)) % 8
            if ly == 7 or lx == 7:
                col = ST[0]
            elif ly == 0 or lx == 0:
                col = ST[2]
            else:
                col = ST[1] if r.random() > 0.1 else ST[0]
            c.px[y][x] = col
    return c


def wood_floor(seed=0):
    return T.planks(WD, vertical=False, seed=seed)


def build_interior(outdir=None):
    ts = Tileset('interior')
    ts.palette(1, FLOOR)
    ts.palette(2, WALL)
    ts.palette(3, FURN)
    ts.palette(4, MISC)
    wood = wood_floor(1)
    stone = stone_floor(2)
    floors = {'': wood, '_s': stone}

    ts.add('void', Canvas(16, 16, VOID), attr=SOLID)
    ts.add('floor', wood)
    ts.add('floor2', wood_floor(5))
    ts.add('stone', stone)
    ts.add('stone2', stone_floor(9))
    # rug terrain on wood
    rug = Canvas(16, 16, RUG[1])
    for y in range(16):
        for x in range(16):
            if (x + y) % 6 == 0:
                rug.px[y][x] = RUG[0]
            elif (x - y) % 6 == 3:
                rug.px[y][x] = RUG[2]
    ts.add_terrain('rug', terrain_quadrants(rug, wood, edge_col=RUG_GOLD, edge2_col=RUG[0], depth=1, radius=2))

    # ---- walls (palette 2) ----
    PL = [P(2, 2), P(2, 3), P(2, 4)]
    TW = [P(2, 5), P(2, 6), P(2, 7)]
    SW = [P(2, 8), P(2, 9), P(2, 10)]
    GL = [P(2, 11), P(2, 12), P(2, 13)]
    WO = P(2, 1)
    BR = P(2, 15)

    def plaster(lower=False):
        c = Canvas(16, 16, PL[1])
        r = random.Random(3 if lower else 4)
        for _ in range(10):
            c.set(r.randrange(16), r.randrange(16), PL[0])
        for _ in range(6):
            c.set(r.randrange(16), r.randrange(16), PL[2])
        if lower:
            c.rect(0, 11, 16, 5, TW[1])     # wainscot / baseboard
            c.hline(0, 11, 16, TW[2])
            c.hline(0, 15, 16, TW[0])
            for x in range(0, 16, 4):
                c.vline(x, 12, 3, TW[0])
        else:
            c.hline(0, 0, 16, TW[0])
            c.hline(0, 1, 16, TW[1])
        return c

    def stonewall(lower=False):
        c = T.stone_wall([SW[0], SW[1], SW[2], SW[0]], brick_h=4, brick_w=8)
        if lower:
            c.hline(0, 15, 16, WO)
        else:
            c.hline(0, 0, 16, WO)
        return c

    V2 = P(2, 14)
    cap = Canvas(16, 16, V2)
    cap.hline(0, 14, 16, BR)
    cap.hline(0, 15, 16, TW[0])
    ts.add('wallcap', cap, attr=SOLID)
    for nm, fn in (('wall', plaster), ('swall', stonewall)):
        hi, lo = fn(False), fn(True)
        ts.add(nm + '_hi', hi, attr=SOLID)
        ts.add(nm + '_lo', lo, attr=SOLID)
        # window in the upper row
        w = hi.copy()
        w.rect(3, 3, 10, 11, TW[0])
        w.rect(4, 4, 8, 9, GL[1])
        w.rect(4, 4, 3, 4, GL[2])
        w.vline(7, 4, 9, TW[1]); w.hline(4, 8, 8, TW[1])
        w.hline(2, 13, 12, TW[2])
        ts.add(nm + '_win', w, attr=SOLID)
        # painting / chart
        pt = hi.copy()
        pt.rect(3, 4, 10, 8, TW[2]); pt.rect(4, 5, 8, 6, GL[0])
        pt.rect(5, 8, 6, 2, BR); pt.set(9, 6, GL[2]); pt.set(6, 6, GL[1])
        ts.add(nm + '_pic', pt, attr=SOLID)
        # shelf with jars on the lower row
        sh = lo.copy()
        sh.rect(1, 4, 14, 2, TW[1]); sh.hline(1, 6, 14, TW[0])
        for x, col in ((2, GL[1]), (6, BR), (10, GL[0])):
            sh.rect(x, 1, 3, 3, col); sh.set(x + 1, 1, PL[2])
        ts.add(nm + '_shelf', sh, attr=SOLID)
    # side walls: thin dark strips with a light edge facing the room
    sl = Canvas(16, 16, V2); sl.vline(14, 0, 16, BR); sl.vline(15, 0, 16, TW[0])
    sr = Canvas(16, 16, V2); sr.vline(1, 0, 16, BR); sr.vline(0, 0, 16, TW[0])
    ts.add('side_l', sl, attr=SOLID)
    ts.add('side_r', sr, attr=SOLID)
    # bottom wall edge (room seen from above)
    bt = Canvas(16, 16, V2); bt.hline(0, 0, 16, TW[0]); bt.hline(0, 1, 16, BR)
    ts.add('wall_bot', bt, attr=SOLID)

    # exit mat (warp at the bottom of a room)
    for sfx, fl in floors.items():
        mat = fl.copy()
        mat.rect(2, 4, 12, 10, RUG[0]); mat.rect(3, 5, 10, 8, RUG[1])
        for x in range(4, 12, 2):
            mat.vline(x, 6, 6, RUG_GOLD)
        ts.add('mat' + sfx, mat, attr=DOOR)
    # doorway in a wall row (lower), walkable
    dw = Canvas(16, 16, P(1, 12))
    dw.vline(0, 0, 16, WD[0]); dw.vline(15, 0, 16, WD[0])
    for y in range(8, 16):
        for x in range(1, 15):
            dw.px[y][x] = WD[0] if (x + y) % 3 else P(1, 12)
    ts.add('doorway', dw, attr=DOOR)

    # stairs
    def stairs(down):
        c = Canvas(16, 16)
        for y in range(16):
            step = y // 4
            for x in range(16):
                if down:
                    col = [ST[2], ST[1], ST[0], P(1, 12)][step] if y % 4 else ST[2]
                else:
                    col = [ST[0], ST[1], ST[1], ST[2]][step] if y % 4 != 3 else ST[0]
                c.px[y][x] = col
        c.vline(0, 0, 16, OUT); c.vline(15, 0, 16, OUT)
        return c
    ts.add('stairs_up', stairs(False), attr=DOOR)
    ts.add('stairs_down', stairs(True), attr=DOOR)
    # ladder
    lad = stone.copy()
    lad.vline(4, 0, 16, WD[0]); lad.vline(11, 0, 16, WD[0])
    lad.vline(5, 0, 16, WD[2]); lad.vline(12, 0, 16, WD[2])
    for y in range(1, 16, 4):
        lad.hline(5, y, 6, WD[1])
    ts.add('ladder', lad, attr=DOOR)

    # ---- furniture (palette 3 / 4 on the upper layer) ----
    F = [P(3, 2), P(3, 3), P(3, 4), P(3, 5)]          # dark .. light wood
    BL = [P(3, 6), P(3, 7), P(3, 8)]
    RD = [P(3, 9), P(3, 10)]
    LIN = [P(3, 12), P(3, 11)]
    GOLD = P(3, 13)
    MET = P(3, 14)
    GRN = P(3, 15)
    O3 = P(3, 1)
    O4 = P(4, 15)

    def obj(name, canvas, attr=SOLID, on=('', '_s'), top=False):
        for sfx in on:
            ts.add(name + sfx, floors[sfx], upper=canvas, attr=attr, upper_pri=top)

    def bed(color):
        top = Canvas(16, 16)
        top.rect(1, 1, 14, 15, F[2]); top.rect(1, 1, 14, 3, F[3])
        top.rect(3, 5, 10, 5, LIN[1]); top.rect(3, 9, 10, 1, LIN[0])
        top.rect(2, 11, 12, 5, color[1]); top.hline(2, 11, 12, color[2])
        top.outline(O3)
        bot = Canvas(16, 16)
        bot.rect(2, 0, 12, 12, color[1])
        for y in range(2, 12, 3):
            bot.hline(3, y, 10, color[0])
        bot.rect(1, 12, 14, 3, F[2]); bot.hline(1, 12, 14, F[3])
        bot.vline(2, 0, 12, color[2])
        bot.outline(O3)
        return top, bot
    bt, bb = bed(BL)
    obj('bed_top', bt)
    obj('bed_bot', bb)
    rt, rb = bed([RD[0], RD[1], LIN[1]])
    obj('bedr_top', rt)
    obj('bedr_bot', rb)

    def table(w_left, w_right):
        c = Canvas(16, 16)
        x0 = 0 if not w_left else 1
        x1 = 16 if not w_right else 15
        c.rect(x0, 3, x1 - x0, 8, F[3]); c.hline(x0, 3, x1 - x0, LIN[1])
        c.rect(x0, 11, x1 - x0, 2, F[1])
        if w_left:
            c.rect(2, 13, 2, 3, F[1])
        if w_right:
            c.rect(12, 13, 2, 3, F[1])
        c.outline(O3)
        return c
    obj('table', table(True, True))
    obj('table_l', table(True, False))
    obj('table_r', table(False, True))
    # table with a meal / candle
    tm = table(True, True)
    tm.ellipse(6, 6.5, 2.5, 1.6, LIN[1]); tm.ellipse(6, 6.5, 1.2, 0.8, RD[1])
    tm.rect(11, 2, 1, 4, LIN[1]); tm.set(11, 1, P(3, 12))
    obj('table_meal', tm)
    ch = Canvas(16, 16)
    ch.rect(4, 2, 8, 4, F[2]); ch.rect(4, 6, 8, 5, F[3]); ch.rect(4, 11, 2, 4, F[1]); ch.rect(10, 11, 2, 4, F[1])
    ch.outline(O3)
    obj('chair', ch, attr=0)
    st = Canvas(16, 16)
    st.ellipse(7.5, 8, 4.5, 3, F[3]); st.rect(5, 10, 2, 4, F[1]); st.rect(9, 10, 2, 4, F[1])
    st.outline(O3)
    obj('stool', st, attr=0)

    def bookshelf(top):
        c = Canvas(16, 16)
        c.rect(0, 0, 16, 16, F[1])
        rows = (2, 9) if top else (1, 8)
        r = random.Random(7 if top else 8)
        for ry in rows:
            x = 1
            while x < 15:
                wdt = r.choice((1, 2, 2))
                col = r.choice((BL[1], RD[0], GRN, F[3], BL[0], RD[1]))
                c.rect(x, ry, wdt, 5, col)
                c.set(x, ry, LIN[1]) if r.random() < 0.3 else None
                x += wdt
            c.hline(0, ry + 5, 16, F[2])
        if top:
            c.hline(0, 0, 16, F[3])
        c.outline(O3)
        return c
    # bookshelves stand against the wall: top half replaces the lower wall row
    ts.add('shelf_top', plaster(True), upper=bookshelf(True), attr=SOLID)
    obj('shelf_bot', bookshelf(False))
    # cupboard / dresser
    cb = Canvas(16, 16)
    cb.rect(1, 2, 14, 13, F[2]); cb.hline(1, 2, 14, F[3]); cb.hline(1, 8, 14, F[1])
    cb.set(7, 5, GOLD); cb.set(8, 11, GOLD); cb.outline(O3)
    obj('dresser', cb)
    # fireplace (two halves on the lower wall row)
    def fire_half(right):
        c = plaster(True).copy()
        c.rect(0, 2, 16, 14, SW[1]); c.hline(0, 2, 16, SW[2])
        c.rect(0, 0, 16, 2, SW[0])
        x0 = 0 if right else 4
        c.rect(x0, 6, 12, 10, V2)
        f = Canvas(16, 16)
        for y in range(9, 16):
            for x in range(x0 + 1, x0 + 11):
                d = abs(x - (x0 + (0 if right else 11))) + (15 - y) * 0.6
                f.set(x, y, P(4, 3) if d > 7 else (P(4, 2) if d > 4 else P(4, 1)))
        return c, f
    lo_, up_ = fire_half(False)
    ts.add('fire_l', lo_, upper=up_, attr=SOLID, upper_pri=False)
    lo_, up_ = fire_half(True)
    ts.add('fire_r', lo_, upper=up_, attr=SOLID, upper_pri=False)
    # counter (shop / inn): talk across it
    def counter(kind):
        c = Canvas(16, 16)
        c.rect(0, 2, 16, 6, F[3]); c.hline(0, 2, 16, LIN[1])
        c.rect(0, 8, 16, 8, F[2])
        for x in range(2, 16, 5):
            c.vline(x, 9, 6, F[1])
        if kind == 'l':
            c.vline(0, 2, 14, O3)
        if kind == 'r':
            c.vline(15, 2, 14, O3)
        c.hline(0, 15, 16, O3); c.hline(0, 1, 16, O3)
        return c
    for k in ('', 'l', 'r'):
        obj('counter' + ('_' + k if k else ''), counter(k), attr=SOLID | COUNTER)
    # counter with goods
    cg = counter('')
    cg.ellipse(4, 4.5, 2, 1.5, RD[1]); cg.rect(9, 2, 4, 3, BL[1]); cg.set(10, 2, LIN[1])
    obj('counter_goods', cg, attr=SOLID | COUNTER)
    # barrel, crate, sacks, pots, plant, lamp, nets
    bar = Canvas(16, 16)
    bar.ellipse(7.5, 8.5, 6, 7, F[2]); bar.rect(2, 5, 12, 1, F[1]); bar.rect(2, 12, 12, 1, F[1])
    bar.ellipse(7.5, 3, 5, 1.6, F[3]); bar.vline(5, 3, 11, F[3]); bar.outline(O3)
    obj('barrel', bar)
    cr = Canvas(16, 16)
    cr.rect(1, 3, 14, 12, F[2]); cr.rect(1, 3, 14, 2, F[3]); cr.line(1, 5, 14, 14, F[1]); cr.line(14, 5, 1, 14, F[1])
    cr.outline(O3)
    obj('crate', cr)
    sk = Canvas(16, 16)
    sk.ellipse(5, 10, 4, 5, LIN[0]); sk.ellipse(11, 11, 4, 4, LIN[0]); sk.ellipse(5, 8, 2, 1.5, LIN[1])
    sk.hline(3, 5, 4, F[1]); sk.outline(O3)
    obj('sacks', sk)
    pot = Canvas(16, 16)
    pot.ellipse(7.5, 10, 5, 5, P(4, 8)); pot.ellipse(7.5, 5, 3, 1.3, P(4, 9)); pot.ellipse(6, 9, 1.5, 2, P(4, 9))
    pot.outline(O4)
    obj('pot', pot)
    pl = Canvas(16, 16)
    pl.rect(5, 10, 6, 5, P(4, 8)); pl.hline(5, 10, 6, P(4, 9))
    for (x, y, rr) in ((7.5, 6, 4), (4.5, 7, 2.5), (10.5, 7, 2.5), (7.5, 3, 2.5)):
        pl.ellipse(x, y, rr, rr * 0.8, P(4, 6))
    pl.set(6, 4, P(4, 7)); pl.set(9, 6, P(4, 7)); pl.set(4, 7, P(4, 7))
    pl.outline(O4)
    obj('plant', pl)
    lp = Canvas(16, 16)
    lp.rect(7, 7, 2, 8, P(4, 10)); lp.rect(5, 14, 6, 2, P(4, 10))
    lp.rect(5, 1, 6, 6, P(4, 3)); lp.rect(6, 2, 4, 4, P(4, 4)); lp.outline(O4)
    obj('lamp', lp)
    nets = plaster(False).copy()
    for y in range(3, 15):
        for x in range(1, 15):
            if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                nets.set(x, y, BR)
    nets.ellipse(4, 12, 1.5, 1.5, GL[0]); nets.ellipse(11, 9, 1.5, 1.5, GL[0])
    ts.add('wall_nets', nets, attr=SOLID)
    # chest of the village chapel: altar + candles
    alt = Canvas(16, 16)
    alt.rect(1, 5, 14, 10, LIN[1]); alt.rect(1, 5, 14, 2, GOLD); alt.rect(6, 8, 4, 5, BL[1])
    alt.rect(3, 1, 1, 4, LIN[1]); alt.rect(12, 1, 1, 4, LIN[1]); alt.set(3, 0, GOLD); alt.set(12, 0, GOLD)
    alt.outline(O3)
    obj('altar', alt)
    pew = Canvas(16, 16)
    pew.rect(0, 4, 16, 4, F[2]); pew.hline(0, 4, 16, F[3]); pew.rect(0, 9, 16, 3, F[3]); pew.hline(0, 12, 16, F[1])
    pew.rect(1, 12, 2, 3, F[1]); pew.rect(13, 12, 2, 3, F[1])
    obj('pew', pew)

    # ---- lighthouse lamp room: the great lens (2x2) and brass rail ----
    lens = Canvas(32, 32)
    lens.ellipse(15.5, 15.5, 14, 14, P(4, 11))
    lens.ellipse(15.5, 15.5, 11, 11, P(4, 12))
    lens.ellipse(15.5, 15.5, 7, 7, P(4, 13))
    lens.ellipse(15.5, 15.5, 3, 3, P(4, 14))
    for r in (13, 10, 6):
        lens.ellipse(15.5, 15.5, r, r, P(4, 10), fill=False)
    lens.outline(O4)
    for (qx, qy, nm) in ((0, 0, 'lens_tl'), (16, 0, 'lens_tr'), (0, 16, 'lens_bl'), (16, 16, 'lens_br')):
        ts.add(nm, stone, upper=lens.sub(qx, qy, 16, 16), attr=SOLID, upper_pri=False)
    # cracked lens variant (after the storm)
    cl = lens.copy()
    cl.line(4, 6, 27, 25, O4); cl.line(10, 26, 20, 9, O4); cl.line(15, 16, 28, 12, O4)
    for (qx, qy, nm) in ((0, 0, 'lensx_tl'), (16, 0, 'lensx_tr'), (0, 16, 'lensx_bl'), (16, 16, 'lensx_br')):
        ts.add(nm, stone, upper=cl.sub(qx, qy, 16, 16), attr=SOLID, upper_pri=False)
    rail = Canvas(16, 16)
    rail.hline(0, 6, 16, GOLD); rail.hline(0, 7, 16, P(3, 13))
    for x in (2, 8, 14):
        rail.vline(x, 6, 9, P(3, 13))
    obj('rail', rail, on=('_s',))
    # night window ring (lamp room upper walls)
    nw = stonewall(False).copy()
    nw.rect(2, 3, 12, 11, WO); nw.rect(3, 4, 10, 9, GL[0])
    nw.set(5, 6, GL[2]); nw.set(10, 8, GL[2]); nw.set(8, 5, GL[1])
    ts.add('swall_night', nw, attr=SOLID)

    if outdir:
        ts.build(outdir)
    return ts


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    ts = build_interior(os.path.join(root, 'build', 'gfx'))
    ts.preview(os.path.join(root, 'build', 'ts_interior.png'), scale=3)
    print('tiles', len(ts.chr) // 32)
