"""The plan of Veil (tools/art/ts_veil_city.py paints it). Cells are 16 px; (cx, cy) = cell.

Anchors the scripts and playthroughs rely on (tools/maps/ch4.py, assets/scripts/ch4.evt,
ch6_lantern.evt, tools/emu/play_ch4.py, play_ch6_lantern.py):
  Academy gate 23-24,7 (DOOR) with the square open below it (23-24, 8-12); the Ch6 party stands at
  22-24,10-11 and the marines come up to 21-25,12; Ambry walks down from 25,7.
  Solenne's garden door 35,7 (DOOR, reached from 35,8); the wanted board 27,9 (read from 27,10).
  The Lamplighter's Rest door 4,14 (warp; back out at 4,15).
  Canal Street 25-27 (siege rubble at 20,26); the south terrace roof at 14,29 and the guild hall roof
  at 35,30 (siege fires); the Sea Lane x 21-26 walkable from 28 to 40 (Pell runs down x 23 from 34).
  The quay steps 20-27, 43-45 (arrival 23,43; boarding from 25,44).
"""

import math
import random

import numpy as np

from vc_kit import col, shade, RGB, add_ramps

# standing water (early-art r4: the dry canal and fountain read as paving): the lock still holds a channel
# down the canal's middle, and rain stands in the fountain basin. 5-bit safe (vc_kit.q15).
add_ramps({'cwat': ['#283848', '#304860', '#3c5878', '#507090', '#7898b0']})


def water_tex(seed=3, w=32, h=16):
    r = random.Random(seed)
    t = np.zeros((h, w, 3), np.uint8)
    t[:] = col('cwat', 1)
    for y in range(h):
        for x in range(w):
            if (y // 4 + x // 8) % 3 == 0 and (x + y) % 2 == 0:
                t[y, x] = col('cwat', 2)
    for _ in range(6):                            # ripple strokes, a glint
        x, y = r.randrange(w), r.randrange(h)
        for i in range(r.choice((3, 4, 5))):
            t[y, (x + i) % w] = col('cwat', 3)
        t[y, (x + 1) % w] = col('cwat', 4)
    return t


def quay_tex(seed=19, w=64, h=32):
    """Fish-quay granite (early-art r5: the shared 16 px block texture read as stripes here): 32x16
    blocks in stretcher bond, one tone per block over a 64 px repeat, lit top lip, dark right joint,
    chisel speckle."""
    from ts_veil_city import tex_from_idx
    rnd = random.Random(seed)
    idx = np.full((h, w), 1, np.int32)
    for r in range(h // 16):
        for b in range(w // 32):
            x0 = b * 32 + (r % 2) * 16
            tone = (3, 2, 2, 3)[r * 2 + b]                 # ston has 5 steps: tones 2-3, lip and speckle 1-4
            for yy in range(r * 16, r * 16 + 15):
                for k in range(31):
                    idx[yy, (x0 + k) % w] = tone
            for k in range(31):
                idx[r * 16, (x0 + k) % w] = min(4, tone + 1)
            for yy in range(r * 16, r * 16 + 15):
                idx[yy, (x0 + 30) % w] = tone - 1
            for _ in range(30):
                yy, k = r * 16 + rnd.randrange(1, 15), rnd.randrange(30)
                idx[yy, (x0 + k) % w] = tone + rnd.choice((-1, 1))
    return tex_from_idx('ston', idx)


def silt_tex(seed=7, w=32, h=32):
    """Wet silt on a drained canal bed: soft, low contrast, no plates (plates read as paving)."""
    r = random.Random(seed)
    t = np.zeros((h, w, 3), np.uint8)
    t[:] = col('mud', 1)
    for _ in range(70):
        x, y = r.randrange(w), r.randrange(h)
        t[y, x] = col('mud', r.choice((0, 2, 2)))
        if r.random() < 0.4:
            t[y, (x + 1) % w] = col('mud', 2)
    return t
from tileset import SOLID, DOOR, COUNTER

INK = RGB['ink'][0]
C = 16


def P(c):
    return c * C


# ---------------------------------------------------------------------------
# set pieces
# ---------------------------------------------------------------------------
def gablet(v, x0, w, top, eave, mat, wall, oculus=True, lit=False):
    """A cross gable on a roof: a wing of width w px whose ridge runs north-south from `top` down to its
    gable end at the eave line `eave`. Two planes (west lit, east shaded) and the triangular gable wall
    facing the viewer, with an oculus."""
    from ts_veil_city import MAT_RAMP, wall_col
    ramp = MAT_RAMP[mat]
    cx = x0 + w / 2
    gh = int(w * 0.45)                        # height of the gable triangle
    gy = eave - gh                           # apex
    for y in range(top, eave):
        for x in range(x0, x0 + w):
            t = int(v.roof_tex[mat][y % 16, x % 32])
            west = x < cx
            vv = t + (1 if west else -1)
            if abs(x - cx) < 1:
                vv = 4 if ramp != 'slate' else 5
            v.px(x, y, col(ramp, vv))
    # verge boards down the two rakes and the wall triangle
    for y in range(gy, eave + 1):
        f = (y - gy) / max(1, gh)
        half = f * w / 2
        for x in range(int(cx - half) + 2, int(cx + half) - 1):
            k = 5 if y < gy + 3 else 4
            v.px(x, y, wall_col(wall, k if (x + y) % 7 else k - 1))
        v.px(int(cx - half), y, col(ramp, 4 if ramp != 'slate' else 5))
        v.px(int(cx - half) + 1, y, col(ramp, 2))
        v.px(int(cx + half), y, col(ramp, 0))
        v.px(int(cx + half) - 1, y, col(ramp, 1))
    if oculus:
        ocx, ocy = int(cx), eave - gh // 2 + 1
        for y in range(ocy - 3, ocy + 4):
            for x in range(ocx - 3, ocx + 4):
                d = (x - ocx) ** 2 + (y - ocy) ** 2
                if d <= 10:
                    v.px(x, y, col('litw', 1) if lit else col('glas', 1))
                elif d <= 16:
                    v.px(x, y, wall_col(wall, 6))
        v.px(ocx - 1, ocy - 1, col('litw', 2) if lit else col('glas', 2))


def mansard(v, cx, cy, cw, rows, mat='slate', seed=0, dormers=(), lit=()):
    """A mansard: a flat lead top with a lit coping, then a steep slate band carrying dormers."""
    x0, y0, w = P(cx), P(cy), P(cw)
    h = P(rows)
    band = 18
    for y in range(y0, y0 + h - band):
        for x in range(x0, x0 + w):
            t = int(v.roof_tex['lead'][y % 16, x % 32])
            v.px(x, y, col('slate', t))
    for x in range(x0, x0 + w):
        v.px(x, y0 + h - band, col('slate', 5))
        v.px(x, y0 + h - band + 1, col('slate', 4))
    tex = v.roof_tex[mat]
    for y in range(y0 + h - band + 2, y0 + h - 4):
        for x in range(x0, x0 + w):
            t = int(tex[y % 16, x % 32]) - (1 if y > y0 + h - 8 else 0)
            v.px(x, y, col('slate', t))
    for x in range(x0, x0 + w):
        v.px(x, y0 + h - 4, col('slate', 5))
        v.px(x, y0 + h - 3, col('slate', 2))
        v.px(x, y0 + h - 2, col('iron', 1))
        v.px(x, y0 + h - 1, col('iron', 0))
    for i, dx in enumerate(dormers):
        v.dormer(x0 + dx, y0 + h - band - 4, mat, lit=dx in lit)


def dome(v, cxp, base_y, r=44):
    """The Academy's gilded dome on its drum, lit from the upper left; a lantern on top."""
    # drum: piers and lit windows
    for y in range(base_y - 16, base_y):
        for x in range(cxp - r + 6, cxp + r - 6):
            t = (x - cxp) / r
            k = 4 if t < -0.45 else 3 if t < 0.15 else 2 if t < 0.6 else 1
            if (x - cxp + 200) % 9 in (3, 4, 5) and base_y - 13 <= y <= base_y - 4:
                v.px(x, y, col('litw', 1 if y > base_y - 9 else 0))
            else:
                v.px(x, y, col('plas', k + 1))
        v.px(cxp - r + 6, y, col('plas', 6))
    for x in range(cxp - r + 4, cxp + r - 4):
        v.px(x, base_y - 17, col('plas', 6))
        v.px(x, base_y - 16, col('plas', 3))
        v.px(x, base_y, col('plas', 2))
    # the dome: ribs converge to the lantern
    top = base_y - 17 - int(r * 0.78)
    for y in range(top, base_y - 16):
        dy = (base_y - 17 - y) / (r * 0.78)
        hw = r * math.sqrt(max(0, 1 - dy * dy)) - 4
        for x in range(int(cxp - hw), int(cxp + hw) + 1):
            u = (x - cxp) / max(1, hw)                     # -1..1 across
            lit = -u * 0.8 + dy * 0.5
            k = 2 + (1 if lit > 0.1 else 0) + (1 if lit > 0.55 else 0) - (1 if lit < -0.35 else 0) - (1 if lit < -0.7 else 0)
            # ribs: 12 meridians
            a = math.asin(max(-1, min(1, u)))
            if abs((a / (math.pi / 12)) - round(a / (math.pi / 12))) < 0.09 / max(0.3, math.sqrt(max(0, 1 - u * u))) * 0.6:
                k -= 1
            v.px(x, y, col('gold', k))
        if y == top:
            pass
    # highlight glint
    for (x, y) in ((cxp - r // 2, base_y - 17 - int(r * 0.45)), (cxp - r // 2 + 1, base_y - 17 - int(r * 0.45)),
                   (cxp - r // 2 + 2, base_y - 17 - int(r * 0.5))):
        v.px(x, y, col('gold', 4))
    # lantern cupola
    ly = top - 14
    v.rect(cxp - 6, ly + 4, 12, 11, col('plas', 5))
    v.rect(cxp - 6, ly + 4, 2, 11, col('plas', 6))
    v.rect(cxp + 4, ly + 4, 2, 11, col('plas', 2))
    v.rect(cxp - 3, ly + 6, 6, 7, col('litw', 1))
    v.px(cxp - 2, ly + 7, col('litw', 2))
    v.rect(cxp - 8, ly + 3, 16, 2, col('gold', 3))
    v.rect(cxp - 5, ly, 10, 3, col('gold', 2))
    v.rect(cxp - 1, ly - 4, 2, 4, col('gold', 3))
    v.px(cxp, ly - 5, col('gold', 4))
    # its shadow on the roof behind, down-right
    for y in range(top + 10, base_y - 16):
        dy = (base_y - 17 - y) / (r * 0.78)
        hw = r * math.sqrt(max(0, 1 - dy * dy)) - 4
        for x in range(int(cxp + hw) + 1, int(cxp + hw) + 9):
            c = v.get(min(v.w - 1, x), y)
            if c not in [RGB['gold'][i] for i in range(5)]:
                v.px(x, y, shade(c, 1))


def column(v, x, y, h):
    """A marble column (8 px) on the portico."""
    for yy in range(y, y + h):
        for k in range(8):
            t = 6 if k < 2 else 5 if k < 4 else 4 if k < 6 else 2
            v.px(x + k, yy, col('plas', t))
    v.rect(x - 1, y, 10, 2, col('plas', 6))
    v.rect(x - 1, y + 2, 10, 1, col('plas', 3))
    v.rect(x - 1, y + h - 3, 10, 3, col('plas', 5))
    v.rect(x - 1, y + h - 1, 10, 1, col('plas', 2))


def banner(v, x, y, h=26):
    """An Academy banner: blue with a gold lamp, hung from a brass rod."""
    m, v.mode = v.mode, 'mid'
    _banner(v, x, y, h)
    v.mode = m


def _banner(v, x, y, h):
    v.rect(x, y, 10, 1, col('gold', 3))
    v.rect(x + 1, y + 1, 8, h - 3, col('blu', 1))
    v.rect(x + 1, y + 1, 2, h - 3, col('blu', 2))
    v.rect(x + 8, y + 1, 1, h - 3, col('blu', 0))
    for k in range(4):
        v.px(x + 1 + k, y + h - 2 + (k % 2), col('blu', 1))
        v.px(x + 5 + k, y + h - 1 - (k % 2), col('blu', 1))
    v.rect(x + 4, y + 7, 2, 5, col('gold', 3))
    v.px(x + 4, y + 8, col('gold', 4))
    v.rect(x + 3, y + 6, 4, 1, col('gold', 2))


def gate(v, x, y):
    """The studded bronze gate of the Academy (2 cells x 2 rows), a fanlight over it."""
    from ts_veil_city import wall_col
    w, h = 26, 30
    gx = x + 3
    gy = y + 32 - h
    v.rect(gx - 3, gy - 6, w + 6, h + 6, col('plas', 6))
    for k in range(5):
        v.rect(gx + k * 2 - 1, gy - 6 + k, w - k * 4 + 2, 1, col('plas', 6))
    v.rect(gx - 1, gy - 1, w + 2, h + 1, col('plas', 2))
    v.rect(gx, gy, w, 6, col('glas', 1))
    for k in range(0, w, 4):
        v.px(gx + k, gy + 2, col('gold', 3))
    v.rect(gx, gy + 6, w, 1, col('gold', 2))
    for half in (0, 1):
        hx = gx + half * (w // 2)
        v.rect(hx, gy + 7, w // 2, h - 7, col('gold', 1))
        v.rect(hx, gy + 7, 1, h - 7, col('gold', 2))
        v.rect(hx + w // 2 - 1, gy + 7, 1, h - 7, col('gold', 0))
        for sy in range(gy + 10, gy + h - 2, 5):
            for sx in range(hx + 3, hx + w // 2 - 2, 4):
                v.px(sx, sy, col('gold', 3))
                v.px(sx + 1, sy + 1, col('gold', 0))
    v.px(gx + w // 2 - 3, gy + 19, col('gold', 4))
    v.px(gx + w // 2 + 2, gy + 19, col('gold', 4))
    v.rect(gx - 5, y + 30, w + 10, 2, col('ston', 4))


def well(v, cx, cy):
    """A round well with a timber winch frame and a bucket (2x2 cells; the lower row is solid)."""
    x, y = P(cx), P(cy)
    v.shadow_ellipse(x + 20, y + 27, 13, 5, 1)
    v._pending.append(('well', cx, cy))
    v.attr[cy + 1, cx:cx + 2] = SOLID


def _draw_well(v, cx, cy):
    x, y = P(cx), P(cy)
    ccx, ccy = x + 16, y + 22
    for yy in range(ccy - 6, ccy + 7):
        for xx in range(ccx - 12, ccx + 13):
            d = ((xx - ccx) / 12) ** 2 + ((yy - ccy) / 6.5) ** 2
            if d <= 1:
                inner = ((xx - ccx) / 8.5) ** 2 + ((yy - ccy + 1) / 3.6) ** 2
                if inner <= 1:
                    v.px(xx, yy, col('ink', 0) if yy > ccy - 2 else col('glas', 0))
                else:
                    t = 4 if (xx - ccx) < -4 and yy < ccy else 3 if yy < ccy + 2 else 2
                    if (xx * 3 + yy * 5) % 11 == 0:
                        t -= 1
                    v.px(xx, yy, col('ston', t))
    for yy in range(ccy + 1, ccy + 10):                    # the well's drum, facing the viewer
        hw = int(12 * math.sqrt(max(0, 1 - ((yy - ccy) / 9.5) ** 2 * 0)))
        for xx in range(ccx - 12, ccx + 13):
            if ((xx - ccx) / 12) ** 2 + ((yy - ccy) / 6.5) ** 2 > 1 and yy < ccy + 10:
                if abs(xx - ccx) <= 12:
                    t = 3 if xx < ccx - 4 else 2 if xx < ccx + 5 else 1
                    if (yy - ccy) % 4 == 0 or (xx + (yy // 4) * 3) % 6 == 0:
                        t -= 1
                    v.px(xx, yy, col('ston', max(0, t)))
    for px_ in (ccx - 11, ccx + 10):                        # timber posts and the winch
        v.rect(px_, y + 2, 2, 20, col('wood', 3 if px_ < ccx else 1))
    v.rect(ccx - 12, y + 2, 25, 2, col('wood', 3))
    v.rect(ccx - 12, y + 4, 25, 1, col('wood', 1))
    v.rect(ccx - 14, y, 29, 3, col('clay', 3))              # a little pantile hood
    v.rect(ccx - 14, y, 29, 1, col('clay', 4))
    v.line(ccx, y + 5, ccx, y + 13, col('wood', 1))
    v.rect(ccx - 2, y + 13, 5, 4, col('wood', 2))
    v.rect(ccx - 2, y + 13, 5, 1, col('iron', 2))


def bench(v, x, y, facing='down'):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 14, y + 13, 12, 3, 1)
    v._pending.append(('bench', x, y))


def _draw_bench(v, x, y):
    v.rect(x + 2, y + 5, 22, 3, col('wood', 3))
    v.rect(x + 2, y + 5, 22, 1, col('wood', 4))
    v.rect(x + 2, y + 8, 22, 1, col('wood', 1))
    v.rect(x + 2, y + 1, 22, 2, col('wood', 2))
    v.rect(x + 2, y + 1, 22, 1, col('wood', 3))
    for lx in (x + 3, x + 21):
        v.rect(lx, y + 3, 2, 9, col('iron', 1))
        v.px(lx, y + 3, col('iron', 2))


def stall(v, cx, cy, w, colours, goods, counter_row=1):
    """A market stall: an awning over row cy (walkable under it, drawn over the actors), a counter on
    row cy+1 (counter attribute: talk across it)."""
    x, y = P(cx), P(cy)
    W = P(w)
    v.shadow_ellipse(x + W // 2 + 6, y + 31, W // 2 + 2, 4, 1)
    v._pending.append(('stall', cx, cy, w, colours, goods))
    for k in range(w):
        v.attr[cy + 1, cx + k] = SOLID | COUNTER


def _draw_stall(v, cx, cy, w, colours, goods):
    x, y = P(cx), P(cy)
    W = P(w)
    rnd = random.Random(cx * 31 + cy)
    # counter
    v.rect(x + 2, y + 20, W - 4, 10, col('wood', 3))
    v.rect(x + 2, y + 20, W - 4, 1, col('wood', 4))
    v.rect(x + 2, y + 29, W - 4, 1, col('wood', 0))
    for k in range(x + 4, x + W - 4, 6):
        v.rect(k, y + 22, 1, 7, col('wood', 2))
    # goods on the counter
    for k in range(x + 4, x + W - 4):
        if goods == 'books':
            if rnd.random() < 0.85:
                hh = rnd.choice((3, 4, 5))
                v.rect(k, y + 20 - hh, 1, hh, col(rnd.choice(('red', 'blu', 'grn', 'wood')), rnd.choice((1, 2))))
        elif goods == 'fruit':
            if (k - x) % 5 < 4:
                c = col(rnd.choice(('red', 'gold', 'grn', 'flow')), 2)
                v.px(k, y + 18, c)
                v.px(k, y + 19, shade(c, 1))
                if rnd.random() < 0.5:
                    v.px(k, y + 17, c)
        elif goods == 'jars':
            if (k - x) % 4 < 3:
                c = col(rnd.choice(('grn', 'blu', 'litw', 'red')), 1)
                v.rect(k, y + 15, 1, 5, c)
                if (k - x) % 4 == 0:
                    v.px(k, y + 15, col('plas', 6))
        elif goods == 'gear':
            if (k - x) % 7 == 0:
                v.rect(k, y + 9, 1, 11, col('wood', 3))
                v.px(k, y + 8, col('iron', 2))
            elif (k - x) % 7 in (3, 4):
                v.rect(k, y + 16, 1, 4, col('iron', 2))
    # poles and the awning (over layer)
    for px_ in (x + 2, x + W - 4):
        v.rect(px_, y + 4, 2, 26, col('wood', 2), over=False)
    v.awning(x, y - 2, W, 12, colours)


def fountain(v, cxp, cyp):
    """The dry fountain of the Lantern Square: a round marble basin, the column with the First
    Archivist's bronze lantern spout, a last puddle (and its frog: see the animation)."""
    rx, ry = 30, 20
    v.shadow_ellipse(cxp + 6, cyp + 6, rx + 2, ry + 2, 1)
    v._pending.append(('fountain', cxp, cyp))


def axis_slabs(v, x0, y0, h):
    """The processional way: two files of long slabs, staggered, joints a soft mid tone (early-art r4:
    the slab texture's dark half-width joints read as broken stair treads)."""
    for f in range(2):
        x = x0 + f * 16
        y = y0 - (12 if f else 0)
        while y < y0 + h:
            ln = 24
            for yy in range(max(y, y0), min(y + ln, y0 + h)):
                for xx in range(x, x + 16):
                    k = 5
                    if yy == y or xx == x:
                        k = 6
                    if yy == y + ln - 1 or xx == x + 15:
                        k = 4
                    v.px(xx, yy, col('sett', k))
            y += ln


def _draw_fountain(v, cxp, cyp):
    rx, ry = 30, 20
    for y in range(cyp - ry, cyp + ry + 8):
        for x in range(cxp - rx, cxp + rx + 1):
            d = ((x - cxp) / rx) ** 2 + ((y - cyp) / ry) ** 2
            dside = ((x - cxp) / rx) ** 2 + ((y - cyp - 7) / ry) ** 2
            if d <= 1:
                inner = ((x - cxp) / (rx - 5)) ** 2 + ((y - cyp + 1) / (ry - 5)) ** 2
                if inner <= 1:
                    # basin floor: damp mud, darker near the far rim (its shadow)
                    t = 2
                    if ((x - cxp) / (rx - 5)) ** 2 + ((y - cyp + 5) / (ry - 5)) ** 2 > 1:
                        t = 3
                    if y < cyp - ry + 9:
                        t = 1
                    v.px(x, y, col('mud', t))
                else:
                    lit = (x - cxp) < -rx * 0.3 or y < cyp - ry * 0.5
                    v.px(x, y, col('plas', 6 if lit else 5 if y < cyp else 4))
            elif dside <= 1 and y > cyp:
                v.px(x, y, col('plas', 3 if x < cxp - rx * 0.4 else 2 if x < cxp + rx * 0.5 else 1))
    # inner rim shadow line
    for x in range(cxp - rx + 5, cxp + rx - 4):
        for y in range(cyp - ry, cyp + ry):
            if abs(((x - cxp) / (rx - 5)) ** 2 + ((y - cyp + 1) / (ry - 5)) ** 2 - 1) < 0.08 and y < cyp:
                v.px(x, y, col('plas', 2))
    # rainwater standing in the basin (early-art r4: the basin read as paving)
    for y in range(cyp - 6, cyp + ry - 4):
        for x in range(cxp - rx + 6, cxp + rx - 5):
            e = ((x - cxp) / (rx - 7)) ** 2 + ((y - cyp - 1) / (ry - 7)) ** 2
            if e <= 1:
                c = col('cwat', 1 if y > cyp + 4 else 2)
                if e > 0.82:
                    c = col('cwat', 3 if y > cyp else 0)
                v.px(x, y, c)
    for (x, y, n) in ((cxp - 16, cyp + 2, 5), (cxp + 8, cyp + 7, 4), (cxp - 6, cyp + 10, 6)):
        v.rect(x, y, n, 1, col('cwat', 3))
    v.rect(cxp - 9, cyp + 5, 4, 1, col('cwat', 4))
    # the column and the lantern spout
    for y in range(cyp - 26, cyp + 2):
        for k in range(8):
            v.px(cxp - 4 + k, y, col('plas', 6 if k < 2 else 5 if k < 4 else 4 if k < 6 else 2))
    v.rect(cxp - 6, cyp, 12, 3, col('plas', 4))
    v.rect(cxp - 6, cyp, 12, 1, col('plas', 6))
    v.rect(cxp - 7, cyp - 38, 14, 12, col('gold', 1))
    v.rect(cxp - 7, cyp - 38, 3, 12, col('gold', 2))
    v.rect(cxp - 4, cyp - 36, 8, 8, col('gold', 0))
    v.px(cxp - 3, cyp - 35, col('gold', 3))
    v.rect(cxp - 8, cyp - 40, 16, 2, col('gold', 3))
    v.rect(cxp - 3, cyp - 43, 6, 3, col('gold', 2))
    v.px(cxp, cyp - 44, col('gold', 4))
    v.rect(cxp + 7, cyp - 32, 4, 2, col('gold', 2))          # the dry spout
    v.px(cxp + 10, cyp - 30, col('grn', 2))
    v.px(cxp + 10, cyp - 29, col('grn', 1))


def statue(v, cx, cy):
    """Ottoline Vey, First Archivist (2x3 cells): a plinth with a brass plate, a robed figure holding up
    a lantern and a book. The top row is drawn over the actors."""
    v.shadow_ellipse(P(cx) + 22, P(cy) + 44, 15, 4, 1)
    m = np.zeros((v.h, v.w), bool)
    for k in range(18):
        m[P(cy) + 40 - k // 2:P(cy) + 46 - k // 2, P(cx) + 26 + k] = True
    v.add_shadow(m, 1)
    v._pending.append(('statue', cx, cy))
    v.attr[cy + 1:cy + 3, cx:cx + 2] = SOLID


def _draw_statue(v, cx, cy):
    x, y = P(cx), P(cy)
    # plinth
    v.rect(x + 3, y + 30, 26, 17, col('plas', 4))
    v.rect(x + 3, y + 30, 26, 2, col('plas', 6))
    v.rect(x + 3, y + 32, 3, 15, col('plas', 5))
    v.rect(x + 26, y + 32, 3, 15, col('plas', 2))
    v.rect(x + 1, y + 44, 30, 3, col('plas', 3))
    v.rect(x + 1, y + 44, 30, 1, col('plas', 5))
    v.rect(x + 10, y + 36, 12, 5, col('gold', 2))
    v.rect(x + 10, y + 36, 12, 1, col('gold', 3))
    for k in range(11, 21, 2):
        v.px(k + x, y + 38, col('gold', 0))
    # figure (bronze gone green: copper ramp)
    for yy in range(y + 8, y + 30):
        hw = 3 + (yy - y - 8) * 0.28
        for xx in range(int(x + 16 - hw), int(x + 16 + hw) + 1):
            u = (xx - (x + 16)) / max(1, hw)
            t = 3 if u < -0.4 else 2 if u < 0.3 else 1
            if (xx + yy) % 5 == 0 and u > -0.2:
                t -= 1
            ov = yy < y + 16
            v.px(xx, yy, col('grn', max(0, min(2, t - 1))), over=ov)
    for yy in range(y + 2, y + 9):
        for xx in range(x + 13, x + 20):
            if (xx - x - 16) ** 2 + (yy - y - 5.5) ** 2 <= 10:
                v.px(xx, yy, col('grn', 2 if xx < x + 16 else 1), over=True)
    v.line(x + 19, y + 13, x + 24, y + 3, col('grn', 1), over=True)       # raised arm
    v.rect(x + 22, y - 3 + 3, 5, 5, col('gold', 2), over=True)             # the lantern
    v.px(x + 23, y + 1, col('flam', 1), over=True)
    v.px(x + 24, y + 2, col('flam', 2), over=True)
    v.rect(x + 22, y - 1 + 3, 5, 1, col('gold', 3), over=True)
    v.rect(x + 9, y + 17, 5, 4, col('grn', 2))                            # the book
    v.rect(x + 9, y + 17, 5, 1, col('plas', 6))
    # pigeon droppings on her head (the critics)
    v.px(x + 15, y + 2, col('plas', 6), over=True)
    v.px(x + 17, y + 3, col('plas', 6), over=True)


def notice(v, cx, cy):
    """The notice board (solid cell): two posts, a little roof, pinned papers incl. the wanted poster."""
    x, y = P(cx), P(cy)
    v.shadow_ellipse(x + 11, y + 15, 8, 2, 1)
    v._pending.append(('notice', cx, cy))
    v.attr[cy, cx] = SOLID


def _draw_notice(v, cx, cy):
    x, y = P(cx), P(cy)
    for px_ in (x + 2, x + 12):
        v.rect(px_, y - 6, 2, 21, col('wood', 2 if px_ < x + 6 else 1))
    v.rect(x, y - 9, 16, 3, col('clay', 3))
    v.rect(x, y - 9, 16, 1, col('clay', 4))
    v.rect(x + 1, y - 5, 14, 12, col('wood', 3))
    v.rect(x + 1, y - 5, 14, 1, col('wood', 4))
    papers = ((x + 2, y - 4, 6, 7, 6), (x + 8, y - 3, 5, 5, 5), (x + 9, y + 3, 4, 3, 6))
    for (px_, py_, w, h, t) in papers:
        v.rect(px_, py_, w, h, col('plas', t))
        v.px(px_ + w // 2, py_, col('red', 1))
    for k in range(3):
        v.rect(x + 3, y - 2 + k * 2, 4, 1, col('plas', 2))
    v.rect(x + 3, y + 3, 1, 1, col('red', 2))


def bollard(v, x, y):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 9, y + 13, 5, 2, 1)
    v._pending.append(('bollard', x, y))


def _draw_bollard(v, x, y):
    v.rect(x + 5, y + 4, 6, 10, col('iron', 1))
    v.rect(x + 5, y + 4, 2, 10, col('iron', 2))
    v.rect(x + 4, y + 3, 8, 2, col('iron', 2))
    v.px(x + 5, y + 3, col('ston', 3))


def planter(v, x, y, kind=0):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 10, y + 14, 6, 2, 1)
    v._pending.append(('planter', x, y, kind))


def _draw_planter(v, x, y, kind):
    v.rect(x + 3, y + 8, 10, 7, col('clay', 2))
    v.rect(x + 3, y + 8, 10, 1, col('clay', 4))
    v.rect(x + 3, y + 9, 3, 6, col('clay', 3))
    v.rect(x + 11, y + 9, 2, 6, col('clay', 1))
    rnd = random.Random(x * 13 + y)
    for _ in range(26):
        px_, py_ = x + 3 + rnd.randrange(10), y + 2 + rnd.randrange(7)
        v.px(px_, py_, col('grass', rnd.choice((1, 2, 3, 3, 4))))
    for _ in range(6):
        v.px(x + 4 + rnd.randrange(8), y + 2 + rnd.randrange(5), col('flow', kind))


def pots(v, x, y):
    x, y = x // 8 * 8, y // 8 * 8
    v._pending.append(('pots', x, y))


def _draw_pots(v, x, y):
    for (ox, oy, k) in ((0, 6, 0), (6, 8, 1), (3, 10, 2)):
        v.rect(x + ox + 1, y + oy + 2, 5, 4, col('clay', 2))
        v.rect(x + ox + 1, y + oy + 2, 5, 1, col('clay', 4))
        v.px(x + ox + 2, y + oy, col('grass', 3))
        v.px(x + ox + 3, y + oy + 1, col('grass', 2))
        v.px(x + ox + 4, y + oy, col('flow', k))


def basket(v, x, y, goods='fish'):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 8, y + 12, 6, 2, 1)
    v._pending.append(('basket', x, y, goods))


def _draw_basket(v, x, y, goods):
    v.rect(x + 2, y + 6, 11, 7, col('wood', 3))
    for k in range(x + 2, x + 13, 2):
        v.rect(k, y + 7, 1, 6, col('wood', 2))
    v.rect(x + 2, y + 6, 11, 1, col('wood', 4))
    rnd = random.Random(x + 7 * y)
    for k in range(x + 3, x + 12):
        if goods == 'fish':
            v.px(k, y + 5, col('ston', rnd.choice((3, 4))))
            if k % 3 == 0:
                v.px(k, y + 4, col('ston', 2))
        elif goods == 'scrolls':
            v.px(k, y + 4 + (k % 2), col('plas', 6 if k % 2 else 5))
        else:
            v.px(k, y + 5, col(rnd.choice(('red', 'gold', 'grn')), 2))


def cart(v, x, y, load='books'):
    x, y = x // 8 * 8, y // 8 * 8
    """A handcart (2 cells wide)."""
    v.shadow_ellipse(x + 17, y + 14, 13, 3, 1)
    v._pending.append(('cart', x, y, load))


def _draw_cart(v, x, y, load):
    v.rect(x + 2, y + 4, 24, 7, col('wood', 3))
    v.rect(x + 2, y + 4, 24, 1, col('wood', 4))
    v.rect(x + 2, y + 10, 24, 1, col('wood', 1))
    v.line(x + 25, y + 8, x + 31, y + 12, col('wood', 2))
    for wx in (x + 6,):
        for yy in range(y + 7, y + 16):
            for xx in range(wx - 4, wx + 5):
                d = (xx - wx) ** 2 + (yy - y - 11.5) ** 2
                if 9 <= d <= 20:
                    v.px(xx, yy, col('wood', 1 if xx > wx else 2))
                elif d < 2:
                    v.px(xx, yy, col('iron', 1))
    rnd = random.Random(x * 3 + y)
    for k in range(x + 3, x + 25):
        if load == 'books':
            hh = rnd.choice((2, 3, 4))
            v.rect(k, y + 4 - hh, 1, hh, col(rnd.choice(('red', 'blu', 'grn', 'wood', 'gold')), 1))
        elif load == 'oil':
            if (k - x) % 6 < 4:
                v.rect(k, y, 1, 4, col('gold', 1 + (k % 2)))


def boat(v, x, y, w=40, heel=0, colour='blu', over_kerb=False):
    """A rowing boat sitting on its keel in the mud, seen from above at the 3/4 angle."""
    v.shadow_ellipse(x + w // 2 + 4, y + 13, w // 2, 5, 1)
    v._pending.append(('boat', x, y, w, heel, colour))


def _draw_boat(v, x, y, w, heel, colour):
    hh = 9
    for xx in range(x, x + w):
        u = (xx - x) / (w - 1) * 2 - 1
        half = int(round(hh * math.sqrt(max(0, 1 - u ** 4))))
        for yy in range(y + 8 - half // 2, y + 8 + half // 2 + 2):
            v.px(xx, yy, col('wood', 2))
        top = y + 8 - half // 2
        if half > 1:
            v.px(xx, top, col('wood', 4))
            v.px(xx, top + 1, col('wood', 3))
            v.px(xx, y + 8 + half // 2 + 1, col(colour, 1))
            v.px(xx, y + 8 + half // 2 + 2, col(colour, 0))
    for k in (w // 3, 2 * w // 3):                     # thwarts
        v.rect(x + k, y + 5, 2, 7, col('wood', 3))
    v.rect(x + w // 2 - 8, y + 7, 16, 1, col('wood', 4))   # an oar laid along


def steps(v, x, y, w, n=3, tread=5):
    """Stone steps going down to the south: n treads with lit nosings."""
    for i in range(n):
        ty = y + i * tread
        v.rect(x, ty, w, tread, col('sett', 5 - i % 2))
        v.rect(x, ty, w, 1, col('sett', 7))
        v.rect(x, ty + tread - 1, w, 1, col('sett', 3))


def laundry(v, x0, y0, x1, y1, f, items, sag=3):
    """A washing line from (x0, y0) to (x1, y1) (over layer) with things pegged on it; f = flutter
    frame (0-2)."""
    n = max(1, x1 - x0)
    def ly(x):
        t = (x - x0) / n
        return int(round(y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)))
    for x in range(x0, x1 + 1):
        v.px(x, ly(x), col('wood', 1), over=True)          # a dark rope (r5: a pale line vanished on the setts)
    rnd = random.Random(x0 * 7 + y0)
    for (px_, w, h, ramp, t) in items:
        top = ly(px_ + w // 2) + 1
        sway = (0, 1, 0, -1)[(f + px_ // 9) % 4]
        for yy in range(h):
            dx = sway * yy // max(1, h - 1)
            for xx in range(w):
                c = col(ramp, t if xx > 0 else t + 1)
                if yy == h - 1 and (xx + f) % 3 == 0:
                    continue
                if ramp == 'plas' and xx == w - 1:
                    c = col(ramp, t - 2)
                v.px(px_ + xx + dx, top + yy, c, over=True)
        v.px(px_, top - 1, col('wood', 3), over=True)
        v.px(px_ + w - 1, top - 1, col('wood', 3), over=True)


def pigeon(v, x, y, f, flip=False):
    """A pigeon (6x5) pecking: f = 0..3."""
    s = -1 if flip else 1
    body = [(1, 2), (2, 2), (3, 2), (4, 2), (2, 3), (3, 3), (1, 3), (4, 3), (2, 1), (3, 1)]
    for (bx, by) in body:
        v.px(x + bx * s, y + by, col('ston', 3 if by < 3 else 2), over=True)
    hx, hy = (5, 1) if f % 2 == 0 else (5, 3)
    v.px(x + hx * s, y + hy, col('ston', 1), over=True)
    v.px(x + hx * s, y + hy - 1 if f % 2 == 0 else y + hy, col('grn', 2), over=True)
    v.px(x + 0, y + 2, col('ston', 1), over=True)
    v.px(x + 2 * s, y + 4, col('clay', 3), over=True)
    v.px(x + 4 * s, y + 4, col('clay', 3), over=True)


def smoke(v, x, y, f):
    """A chimney's smoke wisp drifting up and right (frames 0-3)."""
    rnd = random.Random(x * 5 + y)
    for i in range(4):
        k = (i * 3 + f) % 12
        cx = x + k // 2 + int(2 * math.sin((k + i) * 0.9))
        cy = y - k * 1.5
        r = 1.5 + k * 0.18
        t = 4 if k < 6 else 3
        for yy in range(int(cy - r), int(cy + r) + 1):
            for xx in range(int(cx - r), int(cx + r) + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r and (k < 10 or (xx + yy + f) % 2 == 0):
                    v.px(xx, yy, col('ston', t if xx < cx else t - 1), over=True)


def ivy(v, x, y, w, h, seed):
    """Ivy climbing a face from the ground (organic, not cell-shaped)."""
    rnd = random.Random(seed)
    for _ in range(w * h // 5):
        px_ = x + int(rnd.triangular(0, w, w * 0.4))
        py_ = y + h - 1 - int(abs(rnd.gauss(0, h * 0.5)))
        if py_ < y:
            continue
        v.px(px_, py_, col('grass', rnd.choice((1, 2, 2, 3))))
        if rnd.random() < 0.3:
            v.px(px_ - 1, py_ - 1, col('grass', 4))


# ---------------------------------------------------------------------------
# the plan
# ---------------------------------------------------------------------------
def layout(v):
    from ts_veil_city import wall_col
    import ts_veil_city as T
    for fn in ('well', 'bench', 'stall', 'fountain', 'statue', 'notice', 'bollard', 'planter', 'pots',
               'basket', 'cart', 'boat'):
        setattr(type(v), '_draw_' + fn, (lambda f: (lambda self, *a: f(self, *a)))(globals()['_draw_' + fn]))
    for fn in ('signpost', 'nets', 'pile', 'frog_hide'):
        setattr(type(v), '_draw_' + fn, (lambda f: (lambda self, *a: f(self, *a)))(globals()['_draw_' + fn]))
    rnd = random.Random(7)
    W, H = v.cw, v.ch

    # ===================== ground =====================
    v.ground(0, 0, W, H, 'flags')
    v.ground(0, 15, 8, 7, 'lane')                         # the Lamplighter's lane
    v.ground(40, 15, 8, 7, 'lane')                        # the bookbinders' yard
    v.ground(0, 25, W, 3, 'setts')                        # Canal Street
    v.ground(0, 34, W, 4, 'setts')                        # the south street
    v.ground(21, 28, 6, 10, 'lane')                       # the Sea Lane
    v.fill_tex(P(14), P(38), P(20), P(5), quay_tex())       # the fish quay
    v.ground(0, 41, W, 5, 'mud')                          # the dry sea bed
    v.ground(0, 22, W, 3, 'mud')                          # the dry canal
    fcx, fcy = P(24), P(15)
    yy, xx = np.mgrid[0:v.h, 0:v.w]
    # a setts apron round the fountain (cell-aligned square: a kerb or cut corners cost 7-12 tiles),
    # and the processional slabs gate to apron, apron to bridge (early-art r3: no slab wallpaper
    # through the basin)
    ax0, ay0, ax1, ay1, cut = P(21), P(12), P(27), P(18), 0
    apron = ((xx >= ax0) & (xx < ax1) & (yy >= ay0) & (yy < ay1)
             & ((xx - ax0) + (yy - ay0) >= cut) & ((ax1 - 1 - xx) + (yy - ay0) >= cut)
             & ((xx - ax0) + (ay1 - 1 - yy) >= cut) & ((ax1 - 1 - xx) + (ay1 - 1 - yy) >= cut))
    v.fill_tex(0, 0, v.w, v.h, v.tex['setts'], apron)
    axis_slabs(v, P(23), P(8), P(4))
    axis_slabs(v, P(23), P(18), P(4))
    # garden lawn round the statue grove
    # a lawn bed (cells 9-14, 14-17) with rounded corners and a kerb
    lawn = np.zeros((v.h, v.w), bool)
    lx0, ly0, lx1, ly1 = P(9) + 4, P(14) + 4, P(15) - 4, P(18) - 4
    rr_ = 7
    qx = np.clip(xx, lx0 + rr_, lx1 - 1 - rr_)
    qy = np.clip(yy, ly0 + rr_, ly1 - 1 - rr_)
    lawn[(np.hypot(xx - qx, yy - qy) <= rr_) & (xx >= lx0) & (xx < lx1) & (yy >= ly0) & (yy < ly1)] = True
    v.fill_tex(0, 0, v.w, v.h, v.tex['grass'], lawn)
    edge = lawn & ~(np.roll(lawn, 1, 0) & np.roll(lawn, -1, 0) & np.roll(lawn, 1, 1) & np.roll(lawn, -1, 1))
    v.base[edge] = col('sett', 6)
    v.base[np.roll(edge, 1, 0) & ~lawn] = col('sett', 3)
    v.lawn = lawn
    # garden of the south terrace (19-20, 28-33)
    v.ground(19, 28, 2, 6, 'grass')

    # ===================== the canal =====================
    y0 = P(22)
    for x in range(v.w):
        v.rect(x, y0, 1, 2, col('sett', 7 if x % 16 else 4))          # kerb top, lit
        v.rect(x, y0 + 2, 1, 2, col('sett', 4))
        for y in range(y0 + 4, y0 + 16):                              # north wall face, ashlar
            t = 3 if (y - y0 - 4) % 6 in (0,) or (x + ((y - y0 - 4) // 6) * 8) % 16 == 0 else 4
            if y > y0 + 12:
                t -= 1
            v.px(x, y, col('sett', t))
        v.rect(x, y0 + 16, 1, 3, col('mud', 0))                       # its shadow on the bed
        v.rect(x, P(25) - 4, 1, 1, col('sett', 3))                    # south lip
        v.rect(x, P(25) - 3, 1, 3, col('sett', 6 if x % 16 else 5))
    # the bed: wet silt, and the channel of water the lock still holds down the middle (early-art r4:
    # the plate-cracked mud read as flagstones under the boat)
    # (early-art r5: a 14 px channel read as a thin flat strip; the water now fills the bed wall to wall
    # with a silt lip along the south wall)
    v.fill_tex(0, y0 + 19, v.w, P(25) - 5 - (y0 + 19), silt_tex())
    cy0, cy1 = y0 + 19, P(25) - 7
    v.fill_tex(0, cy0, v.w, cy1 - cy0, water_tex())
    for x in range(v.w):
        v.px(x, cy0, col('cwat', 0)); v.px(x, cy0 + 1, col('cwat', 3) if x % 16 not in (3, 11) else col('cwat', 4))
        v.px(x, cy1 - 1, col('cwat', 2)); v.px(x, cy1, col('mud', 0))
        if x % 3 == 0:
            v.px(x, cy1 + 1, col('mud', 0))
    # the sea bed past the quay: a strip of wet silt under the sea wall, then the harbour water the
    # boats ride on (early-art r4: boats on the cracked bed read as boats on paving)
    # (early-art r5: wall -> weed -> silt -> water read as a dirt bank; the sea now laps the wall foot)
    sy1 = P(41)
    v.fill_tex(0, sy1, v.w, v.h - sy1, water_tex())
    for x in range(v.w):
        v.px(x, sy1, col('cwat', 0)); v.px(x, sy1 + 1, col('cwat', 0))
        v.px(x, sy1 + 2, col('cwat', 3) if x % 16 not in (3, 11) else col('cwat', 4))
    v.fill_tex(P(14), P(41), P(20), P(2), quay_tex())       # the fish quay runs on to its face
    for y in range(P(41), v.h):                           # the pier's sides in the water: a dark
        v.px(P(14) - 1, y, col('cwat', 0))                # west edge, its shadow on the east water
        for k in range(4):
            if y > P(41) + k:
                v.px(P(34) + k, y, col('cwat', 0))
    wr = random.Random(5)
    weeds = [wr.random() for _ in range(6)]
    for x in range(0, v.w, 3):                                          # weeds at the foot of the walls (16-px repeat)
        if weeds[x % 16 % 6] < 0.35:
            v.px(x, y0 + 19, col('grass', 1 + x % 16 % 3))
            v.px(x, y0 + 20, col('grass', 1))
        if weeds[(x + 3) % 16 % 6] < 0.25:
            v.px(x, P(25) - 5, col('grass', 2))
    v.cells_attr(0, 22, W, 3, SOLID)
    for x in (P(6) + 5, P(41) + 5):              # mooring rings on the wall
        v.rect(x, y0 + 6, 3, 3, col('iron', 2))
        v.px(x + 1, y0 + 7, col('sett', 3))
    for x in range(P(36), P(37)):                                       # steps cut into the north wall
        pass

    # bridges ------------------------------------------------------------
    # west: a timber footbridge (x 4)
    bx = P(4)
    v.rect(bx - 2, y0 - 2, 20, P(3) + 4, col('wood', 3))
    for y in range(y0 - 2, P(25) + 2, 4):
        v.rect(bx - 2, y, 20, 1, col('wood', 1))
        v.rect(bx - 2, y + 1, 20, 1, col('wood', 4) if (y // 4) % 3 else col('wood', 3))
    for (rx, t) in ((bx - 3, 4), (bx + 17, 1)):
        v.rect(rx, y0 - 6, 2, P(3) + 8, col('wood', t))
        for y in range(y0 - 6, P(25) + 2, 12):
            v.rect(rx - 1, y, 4, 3, col('wood', 2))
    v.add_shadow(np.pad(np.zeros((1, 1), bool), 0), 0)
    for y in range(y0 + 4, P(25)):
        v.rect(bx + 19, y, 6, 1, col('mud', 0))
    v.cells_attr(4, 22, 1, 3, 0)
    # the Great Bridge (x 22-25): a stone arch, walkable on 23-24, balustrades on 22 and 25
    gx0, gx1 = P(22), P(26)
    v.fill_tex(gx0 + 6, y0 - 2, gx1 - gx0 - 12, P(3) + 4, v.tex['slabs'])
    for (bxx, lit) in ((gx0 + 2, True), (gx1 - 8, False)):
        for y in range(y0 - 10, P(25) + 4):
            for k in range(6):
                t = (6 if k < 2 else 5) if lit else (4 if k < 3 else 2)
                if (y - y0) % 6 in (0,) and 1 <= k <= 4:
                    t = 2 if lit else 1
                v.px(bxx + k, y, col('plas', t))
        v.rect(bxx - 1, y0 - 12, 8, 3, col('plas', 6))
        v.rect(bxx - 1, P(25) + 3, 8, 2, col('plas', 3))
    for y in range(y0 + 4, P(25)):                                      # the arch's shadow on the bed
        v.rect(gx1 - 2, y, 10, 1, col('mud', 0) if y % 2 else col('mud', 1))
    v.cells_attr(22, 22, 1, 3, SOLID)
    v.cells_attr(25, 22, 1, 3, SOLID)
    v.cells_attr(23, 22, 2, 3, 0)
    # east: an iron footbridge (x 43)
    ix = P(43)
    v.rect(ix, y0 - 1, 16, P(3) + 2, col('iron', 1))
    for y in range(y0, P(25), 3):
        v.rect(ix + 1, y, 14, 2, col('iron', 2))
    for rx in (ix - 1, ix + 15):
        v.rect(rx, y0 - 8, 2, P(3) + 9, col('iron', 0))
        for y in range(y0 - 8, P(25), 6):
            v.px(rx + 1, y, col('iron', 2))
    for y in range(y0 + 4, P(25)):
        v.rect(ix + 17, y, 5, 1, col('mud', 0))
    v.cells_attr(43, 22, 1, 3, 0)
    # the lock (x 31-32): two timber gates closed in a shallow V, balance beams on the kerbs
    lx = P(31)
    for k in range(P(2)):
        gy = y0 + 18 + abs(k - 16) // 3
        v.rect(lx + k, gy, 1, 12, col('wood', 2 if k < 16 else 1))
        v.px(lx + k, gy, col('wood', 4))
        if k % 6 == 0:
            v.rect(lx + k, gy + 1, 1, 11, col('wood', 0))
    for (bxx, by) in ((lx - 12, y0 - 3), (lx + 18, P(25) - 3)):
        v.rect(bxx, by, 26, 3, col('wood', 3))
        v.rect(bxx, by, 26, 1, col('wood', 4))
    for (wx, wy) in ((lx - 2, y0 + 6), (lx + 30, y0 + 6)):
        v.rect(wx, wy, 4, 6, col('iron', 1))
        v.px(wx + 1, wy, col('iron', 2))

    # ===================== buildings =====================
    # ---- north-west and north-east: the roofscape of the upper town (their fronts face north) ----
    for (x0, mat) in ((0, 'clay'), (40, 'clay')):
        v.roof(P(x0), 0, P(8), P(4), mat, form='gable', ridge=6, seed=3)
        v.roof(P(x0), P(4), P(8), P(4), 'slate' if x0 == 0 else mat, form='gable', ridge=6, seed=4)
        v.cells_attr(x0, 0, 8, 8, SOLID)
        v.solid_px[0:P(8), P(x0):P(x0 + 8)] = True
    v.chimney(P(2) + 3, 10)
    v.chimney(P(6) + 2, P(4) + 4)
    v.dormer(P(4) + 2, P(4) + 22, 'slate', lit=True)
    # ---- the Academy ----
    # west wing (8-19): a slate hip roof over a tall face of arched windows
    v.building(8, 0, 12, 4, 4, mat='slate', wall='marble', form='hip', seed=5, ridge=8, string=30, moss=0.04)
    fy = P(4)
    for cx in (9, 11, 13, 15, 17):
        v.window(P(cx), fy + 8, h=16, arch=True, glass='lit' if cx in (11, 17) else 'dark', wall='marble')
        v.window(P(cx), fy + 40, h=16, arch=True, glass='dark', wall='marble')
    for cx in (10, 14, 18):
        banner(v, P(cx) + 3, fy + 34)
    v.rect(P(19) + 2, fy + 40, 12, 10, col('gold', 2))                  # the Academy plaque (19,7)
    v.rect(P(19) + 2, fy + 40, 12, 1, col('gold', 3))
    for k in range(4, 12, 2):
        v.px(P(19) + k, fy + 44, col('gold', 0))
        v.px(P(19) + k + 1, fy + 46, col('gold', 0))
    for cx in (9, 13, 17):
        v.skylight(P(cx) + 4, 22)
    # east wing (28-31): the Archivist's wing, lower, slate
    v.building(28, 1, 4, 3, 4, mat='slate', wall='marble', form='hip', seed=6, ridge=6, string=30)
    fy = P(4)
    for cx in (28, 30):
        v.window(P(cx), fy + 8, h=14, arch=True, wall='marble')
        v.window(P(cx), fy + 40, h=14, glass='lit' if cx == 30 else 'dark', wall='marble')
    banner(v, P(29) + 3, fy + 34)
    # roofscape behind the east wing (row 0)
    v.roof(P(28), 0, P(4), 16, 'slate', form='gable', ridge=3, seed=8)
    # central pavilion (20-27): the portico and the pediment under the dome
    px0, px1 = P(20), P(28)
    v.roof(px0, 0, px1 - px0, P(4), 'slate', form='gable', ridge=6, seed=9)
    dome(v, P(24), 58, r=36)
    # pediment (the gable end of the portico, facing the square)
    pt, pb = P(3) - 2, P(5) + 2
    for y in range(pt, pb):
        f = (y - pt) / (pb - pt)
        half = int(f * (px1 - px0) / 2)
        for x in range(P(24) - half, P(24) + half):
            v.px(x, y, col('plas', 5))
        v.px(P(24) - half, y, col('plas', 6)); v.px(P(24) - half + 1, y, col('plas', 6))
        v.px(P(24) + half - 1, y, col('plas', 2)); v.px(P(24) + half - 2, y, col('plas', 3))
    v.rect(px0, P(5) + 2, px1 - px0, 3, col('plas', 6))                  # cornice
    v.rect(px0, P(5) + 5, px1 - px0, 2, col('plas', 2))
    for k in range(-7, 8):                                              # the lamp emblem in the tympanum
        v.px(P(24) + k, P(5) - 6, col('gold', 2))
    v.rect(P(24) - 3, P(5) - 14, 6, 7, col('gold', 2))
    v.rect(P(24) - 2, P(5) - 13, 4, 5, col('litw', 1))
    for k in range(1, 6):
        v.px(P(24) - 3 - k * 2, P(5) - 10 - k // 2, col('gold', 3))
        v.px(P(24) + 2 + k * 2, P(5) - 10 - k // 2, col('gold', 3))
    # the portico face (rows 5-7): shade behind the columns, the gate in the middle
    for y in range(P(5) + 7, P(8)):
        for x in range(px0, px1):
            v.px(x, y, col('plas', 2 if y < P(5) + 12 else 3))
    v.face(px0, P(5) + 7, px1 - px0, P(8) - P(5) - 7, 'marble', 4, plinth=6, quoins=False)
    for y in range(P(5) + 7, P(8) - 6):
        for x in range(px0, px1):
            v.px(x, y, shade(v.get(x, y), 1))
    gate(v, P(23), P(6))
    for cx in (20, 21, 22, 25, 26, 27):
        column(v, P(cx) + 4, P(5) + 7, P(8) - P(5) - 13)
    for x in range(px0 - 2, px1 + 2):                                   # three steps down to the square
        v.px(x, P(8) - 6, col('sett', 7))
    v.cells_attr(20, 0, 8, 8, SOLID)
    v.cells_attr(23, 7, 2, 1, DOOR)
    v.cells_attr(23, 6, 2, 1, SOLID)
    v.solid_px[0:P(8), px0:px1] = True
    # the Archivist's walled garden (32-39, rows 0-7): lawn, a glasshouse, trees over the wall
    v.ground(32, 0, 8, 6, 'grass')
    gh = (P(33) + 4, P(1) + 6, P(4) - 8, 34)
    v.rect(gh[0], gh[1], gh[2], gh[3], col('iron', 1))
    for y in range(gh[1] + 1, gh[1] + gh[3] - 1):
        for x in range(gh[0] + 1, gh[0] + gh[2] - 1):
            pane = ((x - gh[0]) % 8 == 0) or ((y - gh[1]) % 9 == 0)
            if pane:
                v.px(x, y, col('iron', 2))
            else:
                t = 2 if (x - gh[0]) < (y - gh[1]) * 1.2 + 6 and (x - gh[0]) > (y - gh[1]) * 1.2 - 6 else 1
                v.px(x, y, col('glas', t))
    for x in range(gh[0], gh[0] + gh[2]):
        v.px(x, gh[1] + 12, col('iron', 2))
        v.px(x, gh[1], col('plas', 6))
    v.rect(gh[0], gh[1] + 22, gh[2], 12, col('plas', 4))
    v.rect(gh[0], gh[1] + 22, gh[2], 1, col('plas', 6))
    for k in range(gh[0] + 3, gh[0] + gh[2] - 3, 5):
        v.rect(k, gh[1] + 25, 3, 6, col('glas', 1))
    v.cast(gh[0], gh[1], gh[2], gh[3], dx=6, dy=3)
    # garden wall (rows 6-7) with the garden door at 35
    for y in range(P(6), P(8)):
        for x in range(P(32), P(40)):
            t = 4 if ((y - P(6)) % 8 == 0 or (x + ((y - P(6)) // 8) * 8) % 16 == 0) else 5
            if y < P(6) + 3:
                t = 6 if y == P(6) else 3
            if y > P(8) - 5:
                t = 3
            v.px(x, y, wall_col('cream', t))
    v.door(P(35), P(6), 32, colour='grn', fan=False, wall='cream', w=11)
    v.cells_attr(32, 0, 8, 8, SOLID)
    v.cells_attr(35, 7, 1, 1, DOOR)
    v.solid_px[0:P(8), P(32):P(40)] = True
    v.cast(P(32), P(6), P(8), 32, dx=4, dy=4)
    v.chimney(P(44) + 4, 8)
    v.dormer(P(42) + 2, P(4) + 22, 'clay')

    # ---- the west side of the square: the Lamplighter's Rest (0-7, 8-14) ----
    v.building(0, 8, 8, 4, 3, mat='clay', wall='cream', form='gable', seed=14, ridge=7, string=24)
    fy = P(12)
    gablet(v, P(1), 48, P(8) + 9, P(12), 'clay', 'cream', lit=True)
    for cx in (1, 2, 3):
        pass
    v.window(P(1), fy + 6, h=12, glass='lit', box=2, wall='cream')
    v.window(P(3), fy + 6, h=12, glass='lit', box=0, wall='cream')
    v.window(P(5), fy + 6, h=12, glass='dark', shutters='grn', wall='cream')
    v.window(P(6) + 6, fy + 6, h=12, glass='dark', box=1, wall='cream')
    v.window(P(1), fy + 30, h=12, glass='lit', wall='cream')
    v.window(P(2) + 4, fy + 30, h=12, glass='lit', wall='cream')
    v.door(P(4), fy + 16, 32, colour='red', wall='cream')
    v.window(P(6), fy + 30, h=12, glass='lit', shutters='grn', wall='cream')
    # the inn sign: a brass lamp on a bracket
    v.rect(P(7) + 1, fy + 20, 14, 2, col('iron', 1))
    v.rect(P(7) + 4, fy + 22, 10, 10, col('wood', 1))
    v.rect(P(7) + 5, fy + 23, 8, 8, col('gold', 2))
    v.rect(P(7) + 7, fy + 25, 4, 4, col('flam', 1))
    v.chimney(P(6) + 4, P(8) + 6, smoke=True)
    v.cells_attr(4, 14, 1, 1, DOOR)
    # ---- the east side: the bookbinders' row (40-47, 8-14) ----
    v.building(40, 8, 5, 3, 4, mat='slate', wall='rose', form='hip', seed=16, ridge=6, plinth=6)
    mansard(v, 40, 8, 5, 3, seed=16, dormers=(6, 30, 54), lit=(30,))
    fy = P(11)
    v.shopfront(P(42), fy + 26, 38, w=32, wall='rose', board='grn', goods='books')
    v.window(P(40) + 2, fy + 6, h=12, shutters='grn', wall='rose')
    v.window(P(42), fy + 6, h=12, glass='lit', wall='rose', box=1)
    v.window(P(43) + 4, fy + 6, h=12, shutters='grn', wall='rose')
    v.window(P(40) + 2, fy + 34, h=12, shutters='grn', wall='rose', sill=True)
    v.awning(P(42), fy + 64 - 2, 32, 10, ('grn', 'plas'))
    v.building(45, 8, 3, 4, 3, mat='clay', wall='ochre', form='gable', seed=17, ridge=6)
    fy = P(12)
    v.window(P(45) + 4, fy + 6, h=12, shutters='blu', wall='ochre')
    v.window(P(45) + 4, fy + 28, h=12, wall='ochre')
    v.door(P(47) - 2, fy + 16, 32, colour='blu', wall='ochre', w=8)
    v.chimney(P(46), P(8) + 8)
    v.attr[14, 46] = SOLID
    # drying pages in the bookbinders' yard: posts (lines: animation)
    for (px_, py_) in ((P(40) + 4, P(15) + 2), (P(43) + 10, P(15) + 2)):
        v.rect(px_, py_, 2, 26, col('wood', 2))
        v.px(px_, py_, col('wood', 4))
    v.attr[16, 40] = SOLID
    v.attr[16, 43] = SOLID

    # ---- the south quarter: terraces (0-20) ----
    # S1: a tall townhouse with a mansard (0-6)
    v.building(0, 28, 7, 2, 4, mat='slate', wall='cream', seed=21, string=30)
    mansard(v, 0, 28, 7, 2, dormers=(8, 40, 74), lit=(40,))
    fy = P(30)
    for cx in (0, 2, 4, 6):
        v.window(P(cx) + 2, fy + 6, h=12, shutters='blu', wall='cream', box=0 if cx == 2 else None)
    for cx in (1, 3):
        v.window(P(cx), fy + 34, h=13, wall='cream', glass='lit' if cx == 3 else 'dark')
    v.door(P(5), fy + 32, 32, colour='blu', wall='cream')
    v.window(P(6) + 2, fy + 36, h=12, wall='cream', shutters='blu')
    for k in range(4):                                  # a balcony on the first floor
        pass
    v.rect(P(2) - 2, fy + 21, 38, 2, col('iron', 2))
    for k in range(P(2) - 2, P(2) + 36, 3):
        v.rect(k, fy + 23, 1, 5, col('iron', 1))
    v.rect(P(2) - 2, fy + 28, 38, 1, col('iron', 1))
    v.chimney(P(1) + 2, P(28) - 6)
    v.chimney(P(5) + 8, P(28) - 4)
    # S2: ochre house, clay gable with a cross gable (7-11)
    v.building(7, 28, 5, 3, 3, mat='clay', wall='ochre', form='gable', seed=22, ridge=6)
    gablet(v, P(8), 48, P(28) + 7, P(31), 'clay', 'ochre')
    fy = P(31)
    for cx in (7, 9, 11):
        v.window(P(cx), fy + 6, h=12, wall='ochre', shutters='grn', box=1 if cx == 9 else None)
    v.shopfront(P(7) + 8, fy + 24, 24, w=32, wall='ochre', board='red', goods='jars')
    v.window(P(10) + 4, fy + 28, h=13, wall='ochre')
    v.chimney(P(11), P(28) + 2)
    # S3: rose house with a balcony, slate hip (12-15); the siege burns its roof (14,29)
    v.building(12, 28, 4, 3, 3, mat='slate', wall='rose', form='hip', seed=23, ridge=7, moss=0.03)
    fy = P(31)
    v.window(P(12) + 2, fy + 6, h=13, wall='rose', glass='lit')
    v.window(P(13) + 8, fy + 6, h=13, wall='rose')
    v.rect(P(12), fy + 19, 48, 2, col('iron', 2))
    for k in range(P(12), P(15), 3):
        v.rect(k, fy + 21, 1, 5, col('iron', 1))
    v.window(P(12) + 2, fy + 30, h=13, wall='rose', shutters='blu')
    v.window(P(13) + 8, fy + 30, h=13, wall='rose', shutters='blu')
    v.door(P(15), fy + 16, 32, colour='grn', wall='rose')
    v.dormer(P(13) + 2, P(28) + 16, 'slate')
    v.chimney(P(12) + 6, P(28) + 1, smoke=True)
    # S4: a narrow, lower house (16-18)
    v.building(16, 29, 3, 3, 2, mat='clay', wall='cream', form='gable', seed=24, ridge=5)
    fy = P(32)
    v.window(P(16) + 6, fy + 5, h=11, wall='cream', box=2)
    v.window(P(17) + 10, fy + 5, h=11, wall='cream', shutters='red')
    v.roof(P(16), P(28), P(3), 16, 'clay', form='gable', ridge=3, seed=25)   # the roof behind it
    # the garden (19-20) with its tree, a hedge and a bench
    v.tree(19, 27, seed=11, r=19)
    for x in range(P(19), P(21)):
        v.rect(x, P(33) + 6, 1, 10, col('grass', 2 if x % 3 else 1))
        v.px(x, P(33) + 6, col('grass', 4))
    v.cells_attr(19, 33, 2, 1, SOLID)
    v.attr[28:33, 19:21] = np.maximum(v.attr[28:33, 19:21], 0)

    # ---- the east of the south quarter: the Tide Guild hall (28-38) and houses ----
    v.building(28, 28, 11, 3, 3, mat='copper', wall='marble', form='hip', seed=31, ridge=7, string=24)
    fy = P(31)
    for cx in (28, 30, 32, 34, 36, 38):
        if cx == 32 or cx == 34:
            continue
        v.window(P(cx), fy + 6, h=14, arch=True, wall='marble', glass='lit' if cx == 36 else 'dark')
        v.window(P(cx), fy + 30, h=12, wall='marble')
    v.door(P(33), fy + 16, 32, colour='wood', wall='marble', w=12)
    for cx in (32, 34):
        banner(v, P(cx) + 3, fy + 8, h=30)
    v.rect(P(33) - 6, fy + 4, 28, 9, col('copp', 2))                    # the guild's plaque
    v.rect(P(33) - 6, fy + 4, 28, 1, col('copp', 3))
    for k in range(0, 24, 3):
        v.px(P(33) - 4 + k, fy + 8, col('gold', 3))
    # its cupola (a little clock lantern on the ridge)
    cx_ = P(33) + 8
    v.rect(cx_ - 9, P(28) - 2, 18, 16, col('plas', 5))
    v.rect(cx_ - 9, P(28) - 2, 3, 16, col('plas', 6))
    v.rect(cx_ + 6, P(28) - 2, 3, 16, col('plas', 2))
    for y in range(P(28) - 2, P(28) + 6):
        for x in range(cx_ - 5, cx_ + 6):
            if (x - cx_) ** 2 + (y - P(28) - 4) ** 2 <= 16:
                v.px(x, y, col('plas', 6) if (x - cx_) ** 2 + (y - P(28) - 4) ** 2 > 9 else col('plas', 4))
    v.line(cx_, P(28) + 4, cx_, P(28) + 1, col('iron', 0))
    v.line(cx_, P(28) + 4, cx_ + 2, P(28) + 4, col('iron', 0))
    for k in range(10):
        v.rect(cx_ - 10 + k, P(28) - 12 + k, 20 - 2 * k, 1, col('copp', 3 if k < 5 else 2))
    v.px(cx_, P(28) - 14, col('gold', 3))
    v.px(cx_, P(28) - 13, col('gold', 2))
    # the alley (27) beside the hall: barrels and crates
    for (x, y) in ((P(27), P(29)), (P(27), P(30) + 2)):
        v.put('barrel', x, y)
    v.put('crate', P(27), P(32) + 2)
    v.attr[29:33, 27] = SOLID
    # S5 (39-43): clay gable, cream, door 43
    v.building(39, 28, 5, 3, 3, mat='clay', wall='cream', form='gable', seed=33, ridge=6)
    fy = P(31)
    v.window(P(39) + 4, fy + 6, h=12, shutters='red', wall='cream', box=0)
    v.window(P(41), fy + 6, h=12, wall='cream', glass='lit')
    v.window(P(42) + 6, fy + 6, h=12, shutters='red', wall='cream')
    v.window(P(40), fy + 30, h=12, wall='cream', glass='lit', box=2)
    v.door(P(43), fy + 16, 32, colour='red', wall='cream')
    v.chimney(P(40) + 6, P(28) + 4, smoke=True)
    # S6 (44-47): slate gable, ochre, tall
    v.building(44, 28, 4, 2, 4, mat='slate', wall='ochre', form='gable', seed=34, ridge=5, string=30)
    fy = P(30)
    for cx in (44, 46):
        v.window(P(cx) + 4, fy + 6, h=13, wall='ochre', shutters='grn')
        v.window(P(cx) + 4, fy + 36, h=13, wall='ochre', glass='lit' if cx == 46 else 'dark')
    v.dormer(P(45), P(28) + 10, 'slate')
    ivy(v, P(47), fy + 10, 16, 54, 9)

    # ===================== the sea wall, the quay, the sea bed =====================
    for (x0, x1) in ((0, P(14)), (P(34), v.w)):
        for x in range(x0, x1):
            for y in range(P(38), P(41)):
                d = y - P(38)
                if d < 3:
                    t = 4 if d == 0 else 3
                    v.px(x, y, col('ston', t))
                elif d < 6:
                    v.px(x, y, col('ston', 2))
                else:
                    blk = ((y - P(38) - 6) // 9, (x + ((y - P(38) - 6) // 9) * 11) // 22)
                    t = 2 if ((y - P(38) - 6) % 9 and (x + ((y - P(38) - 6) // 9) * 11) % 22) else 1
                    if y > P(40) + 2:
                        t = 1 if t == 2 else 0
                    v.px(x, y, col('ston', t))
            # the tide line and weed
            # wet dark stone below the high-water mark, a few weed strands (16 px repeat)
            for y in range(P(40) + 4, P(41)):
                weed = (x % 16 * 7 + y) % 5 == 0 and y > P(40) + 7
                v.px(x, y, col('grass', 0) if weed else col('ston', 0 if y > P(40) + 9 else 1))
            v.px(x, P(40) + 3, col('grass', 1) if x % 16 in (2, 3, 7, 11, 12, 14) else col('ston', 1))
        for x in range(x0 + 20, x1 - 10, 52):                       # drain outlets
            v.rect(x + 1, P(40) - 4, 4, 4, col('ink', 0))           # a small arched mouth
            v.rect(x + 2, P(40) - 5, 2, 1, col('ink', 0))
            v.rect(x + 1, P(40) - 6, 4, 1, col('ston', 3))           # its lit voussoir
            v.px(x, P(40) - 5, col('ston', 3)); v.px(x + 5, P(40) - 5, col('ston', 1))
            for k in range(7):                                        # a weed stain that thins out
                wd = 4 - k // 2
                if wd > 0:
                    v.rect(x + 3 - wd // 2, P(40) + k, wd, 1, col('grass', 0 if k < 3 else 1))
    v.cells_attr(0, 38, 14, 3, SOLID)
    v.cells_attr(34, 38, 14, 3, SOLID)
    v.cells_attr(0, 41, 14, 5, SOLID)
    v.cells_attr(34, 41, 14, 5, SOLID)
    # coping along the top of the sea wall: a low parapet on the street side
    for (x0, x1) in ((0, P(14)), (P(34), v.w)):
        v.rect(x0, P(38) - 2, x1 - x0, 2, col('ston', 3))
    # the quay's own face (x 14-19 and 28-33, rows 43-44) and the steps (20-27, 43-45)
    for (x0, x1) in ((P(14), P(20)), (P(28), P(34))):
        for x in range(x0, x1):
            for y in range(P(43), P(45)):
                d = y - P(43)
                t = 4 if d == 0 else 3 if d < 3 else (2 if (d % 8 and (x + (d // 8) * 9) % 18) else 1)
                if d > 22:
                    t = max(0, t - 1)
                v.px(x, y, col('ston', t))
            for y in range(P(45) - 4, P(45)):
                weed = (x % 16 * 7 + y) % 5 == 0
                v.px(x, y, col('grass', 0) if weed else col('ston', 0 if y > P(45) - 3 else 1))
    v.cells_attr(14, 43, 6, 2, SOLID)
    v.cells_attr(28, 43, 6, 2, SOLID)
    v.cells_attr(14, 45, 6, 1, SOLID)
    v.cells_attr(28, 45, 6, 1, SOLID)
    for y in range(P(43), P(46)):                                       # the steps down to the sea bed
        d = (y - P(43)) % 6
        for x in range(P(20), P(28)):
            t = 7 if d == 0 else 5 if d < 3 else 4
            if (y - P(43)) // 6 > 4:
                t -= 1
            v.px(x, y, col('sett', t))
    for y in range(P(43), P(46)):
        v.px(P(20), y, col('ston', 1)); v.px(P(28) - 1, y, col('ston', 1))
    # jetty piles in the mud past the quay
    for x in list(range(P(14) + 6, P(20), 22)) + list(range(P(28) + 10, P(34), 22)):
        pass
    # the Sea Lane steps (row 37): three treads down to the quay
    steps(v, P(21), P(37), P(6), n=3, tread=5)
    v.cells_attr(14, 41, 0, 0, 0)

    # ===================== props, trees, shadows =====================
    # the square
    statue(v, 11, 9)
    for (x, y) in ((P(9) + 4, P(12) + 2), (P(13) + 10, P(12) + 2)):
        bench(v, x, y)
    v.attr[12, 9:11] = SOLID
    v.attr[12, 14:16] = SOLID
    for (cx, cy) in ((9, 13), (15, 9), (15, 15), (37, 9)):
        v.tree(cx, cy, seed=11, r=19)
    fountain(v, fcx, fcy + 2)
    v.cells_attr(22, 14, 4, 3, SOLID)
    v.attr[13, 23:25] = SOLID
    notice(v, 27, 9)
    for (cx, cy) in ((18, 9), (30, 10), (19, 18), (33, 13), (25, 19), (22, 19), (8, 19), (41, 18)):
        v.lamppost(cx, cy)
    v.attr[20, 22] = 0                 # bridge-end lamps stand on the parapet line
    stall(v, 9, 18, 3, ('grn', 'plas'), 'jars')          # the apothecary
    stall(v, 29, 15, 3, ('red', 'plas'), 'books')        # the book stall
    stall(v, 35, 18, 3, ('blu', 'plas'), 'gear')         # the outfitter
    for (x, y) in ((P(32) + 2, P(18) + 3), (P(38) + 2, P(18) + 2)):
        v.put('crate', x, y)
    v.attr[18, 32] = SOLID
    v.attr[18, 38] = SOLID
    basket(v, P(31) + 8, P(18) + 4, 'fruit')
    basket(v, P(28) + 4, P(16) + 2, 'scrolls')
    v.attr[16, 28] = SOLID
    # the lane: well, tables, the lamplighter's cart, tubs
    well(v, 1, 17)
    bench(v, P(5) + 2, P(15) + 4)
    v.attr[15, 5:7] = SOLID
    for (x, y) in ((P(1) + 6, P(15) + 2),):
        v.put('barrel', x, y)
    v.attr[15, 1] = SOLID
    cart(v, P(5), P(19), 'oil')
    v.attr[19, 5:7] = SOLID
    # the bookbinders' yard
    cart(v, P(43), P(19) + 2, 'books')
    v.attr[19, 43:45] = SOLID
    # Canal Street: bollards and a lamp on the canal side, the lock-keeper's winch
    for cx in (8, 15, 30, 38):
        bollard(v, P(cx), P(25))
        v.attr[25, cx] = SOLID
    v.lamppost(11, 24)
    v.lamppost(35, 24)
    # the south street
    for (cx, cy) in ((2, 35), (13, 35), (31, 35), (41, 35)):
        v.lamppost(cx, cy)
    v.put('barrel', P(1), P(36) + 1)
    v.put('crate', P(18), P(35))
    v.put('barrel', P(46), P(36))
    v.put('crate', P(45), P(36) + 2)
    for (cx, cy) in ((1, 36), (18, 35), (46, 36), (45, 36)):
        v.attr[cy, cx] = SOLID
    # the signpost (25,36)
    v._pending.append(('signpost', 25, 36))
    v.shadow_ellipse(P(25) + 10, P(36) + 14, 5, 2, 1)
    v.attr[36, 25] = SOLID
    # the quay: fish crates, baskets, nets on a frame, the derrick
    basket(v, P(15) + 2, P(39) + 4, 'fish')
    basket(v, P(16) + 2, P(41) + 2, 'fish')
    v.put('crate', P(32), P(39))
    v.put('barrel', P(32), P(41))
    for (cx, cy) in ((15, 39), (16, 41), (32, 39), (32, 41)):
        v.attr[cy, cx] = SOLID
    v._pending.append(('nets', P(28), P(38) + 4))
    v.attr[38:40, 28:30] = SOLID
    for cx in (14, 33):
        bollard(v, P(cx), P(38) + 2)
        v.attr[38, cx] = SOLID
    # the sea bed: stranded boats, jetty piles
    boat(v, P(3), P(42) + 4, w=46, colour='red')
    boat(v, P(38) + 6, P(43), w=52, colour='blu')
    boat(v, P(8) + 4, P(23) + 2, w=36, colour='grn')          # the rowing boat in the canal
    # bollards along the sea-wall coping (early-art r4: moorings along the quay edge); 11 cells apart
    # so they all land on the same phase of the wall's 22 px block bond (one cell each), and the two
    # boats tied off to them with a sagging line
    for cx in (2, 13, 35, 46):
        bollard(v, P(cx), P(38))
    for (bx, by, ex, ey) in ((P(2) + 8, P(38) + 6, P(3) + 3, P(42) + 10),
                             (P(35) + 8, P(38) + 6, P(38) + 9, P(43) + 7)):
        n = max(abs(ex - bx), abs(ey - by)) * 2
        for i in range(n + 1):
            t = i / n
            x = bx + (ex - bx) * t
            y = by + (ey - by) * t + 6 * math.sin(math.pi * t)
            v.px(int(round(x)), int(round(y)), col('wood', 1))
    for x in (P(15), P(31) + 8, P(10)):
        v._pending.append(('pile', x, P(45) + 2 if 14 <= x // 16 <= 33 else P(43)))
    v._pending.append(('frog_hide',))

    # building shadows are registered; draw everything
    v.flush()

    # ===================== animation =====================
    # 1: pigeons on the square
    pig = ((P(20) + 2, P(11) + 9, False), (P(20) + 9, P(11) + 5, True), (P(26) + 4, P(12) + 9, False))
    cells = sorted({(x // 16, y // 16) for (x, y, _) in pig} | {((x + 6) // 16, y // 16) for (x, y, _) in pig})
    def draw_pig(f):
        for i, (x, y, fl) in enumerate(pig):
            pigeon(v, x, y, (f + i) % 4, flip=fl)
    from ts_veil_city import add_anim
    add_anim(v, 'pigeons', cells, 4, 14, draw_pig)
    # 2: washing across the Sea Lane and drying pages in the bookbinders' yard
    lines = [((P(20) + 8, P(28) + 1, P(28) - 4, P(28)),
              [(P(21) + 4, 8, 8, 'plas', 6), (P(22) + 6, 6, 7, 'blu', 2), (P(23) + 8, 10, 8, 'rose', 3),
               (P(25), 7, 9, 'plas', 5), (P(26) + 2, 9, 7, 'grn', 2)]),
             ((P(40) + 5, P(15) + 4, P(43) + 10, P(15) + 4),
              [(P(41) + k * 9, 6, 8, 'plas', 6 if k % 2 else 5) for k in range(5)])]
    lcells = set()
    for (x0, y0, x1, y1), items in lines:
        for x in range(x0, x1 + 1, 4):
            for y in (y0, y0 + 6, y0 + 13):
                lcells.add((x // 16, min(v.ch - 1, y // 16)))
    lcells = sorted(c for c in lcells if 0 <= c[0] < v.cw)
    def draw_lines(f):
        for (x0, y0, x1, y1), items in lines:
            laundry(v, x0, y0, x1, y1, f, items)
    add_anim(v, 'washing', lcells, 4, 18, draw_lines)
    # 3: chimney smoke
    spots = [c for c in v.chimneys if c[1] > P(23)][:1]       # smoke on the quays only (tile budget)
    scells = set()
    for (x, y) in spots:
        for yy in range(y - 20, y + 1, 8):
            for xx in range(x - 2, x + 10, 8):
                scells.add((xx // 16, max(0, yy // 16)))
    def draw_smoke(f):
        for (x, y) in spots:
            smoke(v, x, y, f)
    add_anim(v, 'smoke', sorted(scells), 4, 20, draw_smoke)
    # 4: the frog in the fountain's puddle (it blinks, the puddle ripples)
    fx, fy_ = fcx - 3, fcy + 2 + 6
    def draw_frog(f):
        for k in range(-10, 8):
            if (k + f) % 6 == 0:
                v.px(fx + k, fy_ - 1 + (k % 2), col('pud', 2), over=True)
        v.rect(fx + 4, fy_ - 2, 4, 2, col('grn', 1), over=True)
        v.px(fx + 4, fy_ - 3, col('grn', 2) if f != 2 else col('grn', 1), over=True)
        v.px(fx + 7, fy_ - 3, col('grn', 2) if f != 2 else col('grn', 1), over=True)
    add_anim(v, 'frog', sorted({((fx + k) // 16, (fy_ + d) // 16) for k in (-10, 0, 8) for d in (-3, 1)}), 4, 24, draw_frog)


def _draw_signpost(v, cx, cy):
    x, y = P(cx), P(cy)
    v.rect(x + 7, y - 10, 2, 25, col('wood', 2))
    v.rect(x + 7, y - 10, 1, 25, col('wood', 3))
    for (dy, dx, w) in ((-9, -5, 12), (-4, 3, 11), (1, -4, 10)):
        v.rect(x + 7 + dx, y + dy, w, 4, col('wood', 3))
        v.rect(x + 7 + dx, y + dy, w, 1, col('wood', 4))
        v.rect(x + 9 + dx, y + dy + 2, w - 4, 1, col('wood', 1))


def _draw_nets(v, x, y):
    v.shadow_ellipse(x + 20, y + 26, 14, 3, 1)
    for px_ in (x + 2, x + 28):
        v.rect(px_, y, 2, 26, col('wood', 2))
    v.rect(x + 1, y, 30, 2, col('wood', 3))
    for yy in range(y + 2, y + 22):
        for xx in range(x + 4, x + 28):
            if (xx + yy) % 3 == 0 or (xx - yy) % 3 == 0:
                if yy < y + 22 - abs(xx - x - 16) // 3:
                    v.px(xx, yy, col('wood', 1))
    for k in range(5):
        v.px(x + 6 + k * 5, y + 18, col('litw', 1))


def _draw_pile(v, x, y):
    v.rect(x, y, 5, 14, col('wood', 1))
    v.rect(x, y, 2, 14, col('wood', 2))
    v.rect(x, y, 5, 1, col('wood', 3))
    v.rect(x + 1, y + 10, 4, 4, col('grass', 1))


def _draw_frog_hide(v):
    pass


