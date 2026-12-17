"""The plan of Port Gallow's town (tools/art/ts_gallow_town.py paints it). Cells are 16 px; (cx, cy) = cell.

Anchors the scripts and playthroughs rely on (tools/maps/ch2.py, assets/scripts/ch2.evt, ending.evt,
tools/emu/play_ch2.py):
  the doors on row 5: the Salt & Lantern 8, the chandlery 15, the harbourmaster's tower 20 (warps; out
  on row 6). The notice board 26,11 (read from 26,12). The harbour stairs 8 and 24, rows 24-25 (warps
  down to `gallow_harbour`; up from it onto row 23). The epilogue (ep_gallow) stands people on the quay
  at 12-19, 20-23 and floods from row 26.

West and east are not mirrors: west of the square a net yard on packed earth (the tarred net shed,
drying frames, lobster pots, an upturned boat, a wind-bent tree, oilskins on a line); east a boatyard on
a terrace behind a granite retaining wall (a hull on trestles with its ribs showing, a lean-to of
planks), reached by a stair. Seven building designs on the high street, no two alike.
"""

import math
import random

import numpy as np

from vc_kit import col, shade, RGB
from tileset import SOLID, DOOR, COUNTER
import veil_layout as VL

C = 16


def P(c):
    return c * C


# ---------------------------------------------------------------------------
# props (registered with a shadow; drawn on the mid layer at flush)
# ---------------------------------------------------------------------------
def pump(v, cx, cy):
    """The town pump (cell cx) and its granite trough (cx + 1)."""
    x, y = P(cx), P(cy)
    v.shadow_ellipse(x + 20, y + 14, 16, 3, 1)
    v._pending.append(('pump', cx, cy))
    v.attr[cy, cx:cx + 2] = SOLID


def _draw_pump(v, cx, cy):
    x, y = P(cx), P(cy)
    # trough: a granite box with dark water
    tx = x + 14
    v.rect(tx, y + 5, 16, 9, col('gran', 4))
    v.rect(tx, y + 5, 16, 1, col('gran', 6))
    v.rect(tx, y + 6, 2, 8, col('gran', 5))
    v.rect(tx + 14, y + 6, 2, 8, col('gran', 2))
    v.rect(tx + 2, y + 6, 12, 4, col('glas', 0))
    v.rect(tx + 3, y + 7, 5, 1, col('glas', 2))
    v.rect(tx, y + 13, 16, 1, col('gran', 1))
    # the iron pump: a fluted column, a cap, a spout over the trough, the handle up to the west
    for yy in range(y - 10, y + 13):
        v.rect(x + 6, yy, 2, 1, col('iron', 2))
        v.rect(x + 8, yy, 2, 1, col('iron', 1))
        v.px(x + 10, yy, col('iron', 0))
    v.rect(x + 5, y - 12, 7, 3, col('iron', 2))
    v.px(x + 7, y - 13, col('slate', 4))
    v.rect(x + 10, y - 4, 6, 2, col('iron', 1))
    v.px(x + 15, y - 2, col('iron', 1))
    v.line(x + 5, y - 9, x + 0, y - 15, col('iron', 2), over=True)
    v.px(x + 0, y - 16, col('slate', 4), over=True)
    v.rect(x + 4, y + 12, 9, 2, col('gran', 3))
    v.rect(x + 4, y + 12, 9, 1, col('gran', 5))


def crane(v, cx, cy):
    """A timber quay derrick: the post in cell (cx, cy + 2) (solid), the jib up to the north-east over
    the actors, a fall of rope to a sling of crates on the ground at (cx + 2, cy + 2)."""
    v.shadow_ellipse(P(cx) + 12, P(cy + 2) + 13, 9, 3, 1)
    v.shadow_ellipse(P(cx + 2) + 10, P(cy + 2) + 13, 9, 3, 1)
    v._pending.append(('crane', cx, cy))
    v.attr[cy + 2, cx] = SOLID
    v.attr[cy + 2, cx + 2] = SOLID


def _draw_crane(v, cx, cy):
    x, y = P(cx), P(cy)
    base = y + 46
    for yy in range(y + 2, base):                  # the mast: a squared baulk, lit west face
        ov = yy < y + 32
        v.px(x + 5, yy, col('wood', 4), over=ov)
        v.px(x + 6, yy, col('wood', 3), over=ov)
        v.px(x + 7, yy, col('wood', 2), over=ov)
        v.px(x + 8, yy, col('wood', 1), over=ov)
    v.rect(x + 2, base - 4, 11, 4, col('gran', 4))   # its granite step
    v.rect(x + 2, base - 4, 11, 1, col('gran', 6))
    v.line(x + 1, base - 4, x + 5, base - 16, col('wood', 2))   # struts
    v.line(x + 12, base - 4, x + 9, base - 16, col('wood', 1))
    # the jib from the mast foot up to the north-east
    for k in range(0, 34):
        jx, jy = x + 8 + k, y + 30 - int(k * 0.85)
        v.px(jx, jy, col('wood', 3), over=True)
        v.px(jx, jy + 1, col('wood', 1), over=True)
    tipx, tipy = x + 41, y + 2
    v.rect(tipx - 1, tipy - 1, 4, 3, col('iron', 2), over=True)      # the sheave
    v.line(x + 7, y + 4, tipx, tipy, col('wood', 0), over=True)     # topping lift
    # the winch drum on the mast
    v.rect(x + 1, y + 34, 12, 5, col('iron', 1), over=False)
    v.rect(x + 1, y + 34, 12, 1, col('iron', 2))
    # the fall down to the sling
    for yy in range(tipy + 2, y + 38):
        v.px(tipx + 1, yy, col('wood', 1), over=yy < y + 32)
    v.rect(tipx - 1, y + 38, 5, 2, col('iron', 2))
    # the sling of crates sitting on the quay under it
    cx0 = x + 33
    for (ox, oy, w, h) in ((0, 40, 13, 7), (2, 34, 9, 6)):
        v.rect(cx0 + ox, y + oy, w, h, col('wood', 3))
        v.rect(cx0 + ox, y + oy, w, 1, col('wood', 4))
        v.rect(cx0 + ox, y + oy + h - 1, w, 1, col('wood', 1))
        v.rect(cx0 + ox + w - 1, y + oy, 1, h, col('wood', 1))
    v.line(cx0 + 1, y + 40, tipx + 1, y + 39, col('wood', 1))
    v.line(cx0 + 12, y + 40, tipx + 1, y + 39, col('wood', 1))


def pots_stack(v, x, y, n=3):
    """Lobster pots: domed withy creels stacked in a pyramid (n at the bottom)."""
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + n * 6 + 3, y + 14, n * 6, 3, 1)
    v._pending.append(('creels', x, y, n))


def _creel(v, x, y):
    for yy in range(7):
        hw = 5 if yy > 1 else 3 + yy
        for xx in range(-hw, hw + 1):
            t = 3 if xx < -1 else 2 if xx < 3 else 1
            if (xx + yy) % 3 == 0:
                t -= 1
            v.px(x + 6 + xx, y + yy, col('wood', max(0, t)))
    v.rect(x + 1, y + 7, 11, 2, col('gtar', 2))
    v.rect(x + 1, y + 7, 11, 1, col('gtar', 3))
    v.px(x + 6, y + 3, col('gtar', 0))


def _draw_creels(v, x, y, n):
    for row in range(n):
        for k in range(n - row):
            _creel(v, x + k * 12 + row * 6, y + 6 - row * 8)


def coil(v, x, y):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 9, y + 12, 7, 3, 1)
    v._pending.append(('coil', x, y))


def _draw_coil(v, x, y):
    for r, t in ((6, 3), (4, 2), (2, 1)):
        for a in range(0, 360, 6):
            px_ = x + 8 + int(round(math.cos(math.radians(a)) * r))
            py_ = y + 8 + int(round(math.sin(math.radians(a)) * r * 0.55))
            lit = math.cos(math.radians(a)) + math.sin(math.radians(a)) < 0
            v.px(px_, py_, col('ochr', t if lit else t - 1))
    v.px(x + 8, y + 8, col('gtar', 0))


def fishbox(v, x, y, fish=True):
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 9, y + 13, 7, 2, 1)
    v._pending.append(('fishbox', x, y, fish))


def _draw_fishbox(v, x, y, fish):
    v.rect(x + 1, y + 5, 14, 8, col('wood', 3))
    v.rect(x + 1, y + 5, 14, 1, col('wood', 4))
    v.rect(x + 1, y + 12, 14, 1, col('wood', 1))
    v.rect(x + 14, y + 5, 1, 8, col('wood', 1))
    if fish:
        for k in range(x + 3, x + 13):
            v.px(k, y + 6 + (k % 2), col('ston', 3 if k % 3 else 4))
        v.px(x + 4, y + 7, col('lime', 6))
    else:
        v.rect(x + 2, y + 6, 12, 2, col('wood', 1))


def cannon(v, x, y):
    """An old gun buried muzzle-down as a bollard, its breech ring up."""
    x, y = x // 8 * 8, y // 8 * 8
    v.shadow_ellipse(x + 10, y + 13, 5, 2, 1)
    v._pending.append(('cannon', x, y))


def _draw_cannon(v, x, y):
    for yy in range(y + 2, y + 14):
        w = 5 if yy < y + 5 else 4
        for k in range(-w, w):
            t = 2 if k < -2 else 1 if k < 1 else 0
            v.px(x + 8 + k, yy, col('iron', t))
    v.rect(x + 3, y + 1, 10, 2, col('iron', 2))
    v.rect(x + 6, y, 4, 1, col('iron', 1))
    v.px(x + 5, y + 4, col('ston', 3))


def hull(v, cx, cy, w=5):
    """A fishing boat on trestles in the boatyard (w x 2 cells, solid): planked aft, her bow still in
    bare ribs."""
    v.shadow_ellipse(P(cx) + P(w) // 2 + 8, P(cy + 1) + 14, P(w) // 2 + 4, 5, 1)
    v._pending.append(('hull', cx, cy, w))
    v.attr[cy:cy + 2, cx:cx + w] = SOLID


def _draw_hull(v, cx, cy, w):
    """Seen from above at the 3/4 angle: the open hull (pointed bow east, transom west), the planked
    south side below the gunwale, thwarts inside; the bow still in bare ribs. Trestles under her."""
    x0, y0 = P(cx), P(cy)
    W = P(w)
    cyc = y0 + 12                                     # centre line of the deck outline
    for k in (10, W - 22):                            # trestles
        v.rect(x0 + k, cyc + 10, 3, 12, col('wood', 1))
        v.rect(x0 + k - 4, cyc + 20, 11, 2, col('wood', 2))
        v.rect(x0 + k - 4, cyc + 20, 11, 1, col('wood', 3))
    def half(u):                                      # half-beam at u (0 stern .. 1 bow)
        return 9.0 * (1 - max(0.0, (u - 0.45) / 0.55) ** 1.8) * (0.8 if u < 0.04 else 1)
    for xx in range(x0 + 4, x0 + W - 3):
        u = (xx - x0 - 4) / (W - 8)
        hb = half(u)
        if hb < 0.6:
            continue
        top, bot = int(round(cyc - hb)), int(round(cyc + hb * 0.7))
        ribs = u > 0.66
        # the side planking (south, toward the viewer) under the gunwale
        for yy in range(bot, bot + 7):
            if ribs:
                if (xx - x0) % 5 in (0, 1):
                    v.px(xx, yy, col('wood', 2))
                continue
            t = 2 if (yy - bot) % 3 else 1
            v.px(xx, yy, col('wood', t))
        if not ribs:
            v.px(xx, bot + 4, col('red', 1))
            v.px(xx, bot + 5, col('red', 0))
            v.px(xx, bot + 7, col('gtar', 0))
        # the inside of the hull
        for yy in range(top + 1, bot):
            t = 0 if yy > top + (bot - top) * 0.55 else 1
            if ribs and (xx - x0) % 5 in (0, 1):
                t = 2
            v.px(xx, yy, col('wood', t) if not ribs else col('wood', t) if t == 2 else col('gtar', 0))
        v.px(xx, top, col('wood', 4))                 # gunwales: north lit, south mid
        v.px(xx, bot, col('wood', 3))
    for k in (W // 4, W // 2 - 4):                    # thwarts
        hb = int(half((k - 4) / (W - 8)))
        v.rect(x0 + k, cyc - hb + 1, 3, int(hb * 1.7), col('wood', 3))
        v.rect(x0 + k, cyc - hb + 1, 1, int(hb * 1.7), col('wood', 4))
    v.rect(x0 + W - 4, cyc - 3, 2, 12, col('wood', 3))   # stem post
    v.rect(x0 + 3, cyc - 8, 2, 20, col('wood', 1))       # transom
    v.rect(x0 + W // 2 + 4, cyc + 16, 5, 4, col('gtar', 1))   # tar pot under her
    v.px(x0 + W // 2 + 5, cyc + 15, col('gtar', 3))


def planks(v, cx, cy, w=3):
    v.shadow_ellipse(P(cx) + P(w) // 2 + 6, P(cy) + 14, P(w) // 2, 3, 1)
    v._pending.append(('planks', cx, cy, w))
    v.attr[cy, cx:cx + w] = SOLID


def _draw_planks(v, cx, cy, w):
    x, y = P(cx), P(cy)
    for k in range(5):
        yy = y + 2 + k * 2
        x0 = x + 2 + (k % 2) * 3
        v.rect(x0, yy, P(w) - 6, 2, col('wood', 3 if k % 2 == 0 else 2))
        v.rect(x0, yy, P(w) - 6, 1, col('wood', 4))
        v.px(x0 + P(w) - 7, yy, col('wood', 1))
    for k in (4, P(w) // 2, P(w) - 8):
        v.rect(x + k, y + 13, 3, 2, col('wood', 1))


def net_heap(v, cx, cy):
    """A heap of brown net drying on the flags (2 x 1 cells, walkable edge), cork floats along it."""
    x, y = P(cx), P(cy)
    v.shadow_ellipse(x + 18, y + 12, 15, 3, 1)
    v._pending.append(('net_heap', x, y))
    v.attr[cy, cx:cx + 2] = SOLID


def _draw_net_heap(v, x, y):
    for yy in range(y + 1, y + 14):
        for xx in range(x + 2, x + 30):
            u = (xx - x - 16) / 14.0
            top = y + 2 + int(6 * u * u + 2 * math.sin(xx * 0.7))
            if yy < top:
                continue
            if (xx + yy) % 2 == 0 or (xx * 3 + yy) % 5 == 0:
                t = 2 if yy - top < 2 else 1 if yy < y + 11 else 0
                v.px(xx, yy, col('ochr', t))
    for k in range(6):
        fx, fy = x + 5 + k * 4, y + 6 + int(6 * ((k * 4 - 11) / 14.0) ** 2) + (k % 2)
        v.px(fx, fy, col('red', 2)); v.px(fx + 1, fy, col('red', 1))


def skids(v, cx, cy, w):
    """Two timber skids laid down the quay to the edge of the wall: the ramp a boat is run off on."""
    v._pending.append(('skids', cx, cy, w))


def _draw_skids(v, cx, cy, w):
    """Two rails with sleepers across them, from under the boat to the coping."""
    x0, x1 = P(cx), P(cx + w) - 6
    y0 = P(cy) + 12
    for y in range(y0 + 4, P(24), 8):
        v.rect(x0, y, x1 - x0 + 6, 3, col('wood', 2))
        v.rect(x0, y, x1 - x0 + 6, 1, col('wood', 3))
    for x in (x0 + 2, x1 + 1):
        v.rect(x, y0, 3, P(24) - y0, col('wood', 3))
        v.rect(x, y0, 1, P(24) - y0, col('wood', 4))
        v.rect(x + 2, y0, 1, P(24) - y0, col('wood', 1))


def dinghy(v, cx, cy, trestles=False):
    """A clinker rowing boat hauled out, seen from above at the 3/4 angle (4 x 2 cells, solid); on
    trestles in the boatyard."""
    v.shadow_ellipse(P(cx) + 34, P(cy) + 22, 28, 5, 1)
    if trestles:
        v._pending.append(('trestles', cx, cy))
    v._pending.append(('dinghy', cx, cy))
    v.attr[cy:cy + 2, cx:cx + 4] = SOLID


def _draw_trestles(v, cx, cy):
    x0, y0 = P(cx), P(cy)
    for k in (14, 44):
        v.rect(x0 + k, y0 + 18, 3, 12, col('wood', 1))
        v.rect(x0 + k - 4, y0 + 28, 11, 2, col('wood', 2))
        v.rect(x0 + k - 4, y0 + 28, 11, 1, col('wood', 3))


def _draw_dinghy(v, cx, cy):
    x0, y0, W = P(cx) + 4, P(cy), 56
    cyc = y0 + 12
    def half(u):
        return 8.5 * (1 - max(0.0, (u - 0.5) / 0.5) ** 1.7) * (0.85 if u < 0.05 else 1)
    for xx in range(x0, x0 + W):
        u = (xx - x0) / (W - 1)
        hb = half(u)
        if hb < 0.6:
            continue
        top, bot = int(round(cyc - hb)), int(round(cyc + hb * 0.7))
        for yy in range(bot, bot + 6):                     # her side: blue strakes, a white sheer line
            t = 1 if (yy - bot) % 2 else 2
            v.px(xx, yy, col('blu', t))
        v.px(xx, bot + 1, col('lime', 5))
        v.px(xx, bot + 6, col('gtar', 0))
        for yy in range(top + 1, bot):
            v.px(xx, yy, col('wood', 1 if yy > top + (bot - top) * 0.5 else 2))
        v.px(xx, top, col('wood', 4))
        v.px(xx, bot, col('wood', 3))
    for k in (14, 30):                                     # thwarts
        hb = int(half(k / (W - 1)))
        v.rect(x0 + k, cyc - hb + 1, 3, int(hb * 1.6), col('wood', 3))
        v.rect(x0 + k, cyc - hb + 1, 1, int(hb * 1.6), col('wood', 4))
    v.rect(x0 + 1, cyc - 7, 2, 15, col('wood', 2))         # transom
    v.rect(x0 + 8, cyc - 1, 34, 1, col('wood', 4))         # an oar laid along her


def keel_up(v, cx, cy, w):
    """A boat turned bottom-up on two trestles, half tarred (w x 2 cells)."""
    v.shadow_ellipse(P(cx) + P(w) // 2 + 6, P(cy) + 26, P(w) // 2, 4, 1)
    v._pending.append(('keel_up', cx, cy, w))


def _draw_keel_up(v, cx, cy, w):
    x0, y0, W = P(cx), P(cy), P(w)
    for k in (8, W - 14):
        v.rect(x0 + k, y0 + 16, 3, 10, col('wood', 1))
        v.rect(x0 + k - 3, y0 + 25, 9, 2, col('wood', 2))
    for xx in range(x0 + 2, x0 + W - 2):
        u = (xx - x0 - 2) / (W - 5) * 2 - 1
        hb = 9 * math.sqrt(max(0.0, 1 - u ** 4))
        if hb < 1:
            continue
        top, bot = int(y0 + 12 - hb), int(y0 + 12 + hb * 0.8)
        tarred = xx < x0 + W * 0.55
        for yy in range(top, bot + 1):
            d = (yy - top) / max(1, bot - top)
            t = 3 if d < 0.25 else 2 if d < 0.6 else 1
            if (yy - top) % 4 == 3:
                t -= 1
            v.px(xx, yy, col('gtar', t + 1) if tarred else col('wood', t))
        v.px(xx, top, col('gtar', 4) if tarred else col('wood', 4))
        v.px(xx, int(y0 + 12), col('wood', 4))                 # the keel along her spine
    v.rect(x0 + int(W * 0.55), y0 + 22, 5, 4, col('gtar', 1))   # the tar pot
    v.px(x0 + int(W * 0.55) + 1, y0 + 21, col('gtar', 3))


def tree(v, cx, cy, seed=0, r=17):
    """Veil's lime tree with a salt-wind lean: the canopy pushed east, its shadow down-right."""
    v.tree(cx, cy, seed=seed, r=r)


def gull(v, x, y, f, flip=False):
    """A herring gull standing (6x6): white head and breast, grey back, frames 0-3 (bob, look round)."""
    s = -1 if flip else 1
    back = [(1, 2), (2, 2), (3, 2), (4, 2), (1, 3), (2, 3), (3, 3)]
    for (bx, by) in back:
        v.px(x + bx * s, y + by, col('ston', 2), over=True)
    for (bx, by) in ((4, 3), (5, 3), (5, 2), (4, 4), (3, 4)):
        v.px(x + bx * s, y + by, col('lime', 6), over=True)
    hx, hy = (5, 1) if f in (0, 1) else (6, 2) if f == 2 else (5, 0)
    v.px(x + hx * s, y + hy, col('lime', 6), over=True)
    v.px(x + (hx + 1) * s, y + hy, col('gold', 3), over=True)
    v.px(x + 0, y + 2, col('gtar', 0), over=True)
    v.px(x + 3 * s, y + 5, col('clay', 4), over=True)


# ---------------------------------------------------------------------------
# set pieces
# ---------------------------------------------------------------------------
def sign_board(v, x, y, ramp='gtar', glyph='lantern'):
    """A hanging sign on an iron bracket from the face (mid layer)."""
    m, v.mode = v.mode, 'mid'
    v.rect(x, y, 15, 2, col('iron', 1))
    v.px(x, y - 1, col('iron', 2))
    v.px(x + 3, y + 2, col('iron', 1)); v.px(x + 11, y + 2, col('iron', 1))
    v.rect(x + 2, y + 3, 12, 11, col(ramp, 1))
    v.rect(x + 2, y + 3, 12, 1, col(ramp, 3))
    v.rect(x + 13, y + 3, 1, 11, col(ramp, 0))
    if glyph == 'lantern':
        v.rect(x + 6, y + 6, 4, 6, col('gold', 2))
        v.rect(x + 7, y + 7, 2, 4, col('flam', 1))
        v.rect(x + 5, y + 5, 6, 1, col('gold', 3))
    elif glyph == 'anchor':
        v.rect(x + 7, y + 5, 2, 7, col('gold', 3))
        v.rect(x + 5, y + 6, 6, 1, col('gold', 3))
        v.rect(x + 4, y + 11, 8, 1, col('gold', 2))
        v.px(x + 4, y + 10, col('gold', 2)); v.px(x + 11, y + 10, col('gold', 2))
    elif glyph == 'fish':
        v.rect(x + 4, y + 8, 7, 3, col('ston', 4))
        v.rect(x + 4, y + 8, 7, 1, col('ston', 5))
        v.px(x + 11, y + 7, col('ston', 4)); v.px(x + 11, y + 11, col('ston', 4))
        v.px(x + 5, y + 9, col('ink', 0))
    v.mode = m


def loading_door(v, x, y, w=12, h=16, open_=True):
    """An upper-floor loading door in a face (mid layer): a dark opening with a leaf swung back."""
    m, v.mode = v.mode, 'mid'
    v.rect(x - 1, y - 1, w + 2, h + 2, col('gran', 5))
    v.rect(x, y, w, h, col('gtar', 0) if open_ else col('wood', 2))
    if open_:
        v.rect(x + w + 1, y, 4, h, col('wood', 2))
        v.rect(x + w + 1, y, 1, h, col('wood', 3))
        v.rect(x + 1, y + h - 4, w - 2, 3, col('wood', 3))    # a bale in the doorway
        v.rect(x + 1, y + h - 4, w - 2, 1, col('wood', 4))
    else:
        for k in range(x + 2, x + w, 3):
            v.rect(k, y, 1, h, col('wood', 1))
    v.rect(x - 1, y + h + 1, w + 2, 1, col('gran', 6))
    v.mode = m


def hoist(v, x, y, drop=22):
    """A hoist beam out over a loading door: the beam, a pulley, a rope with a hook (mid layer)."""
    m, v.mode = v.mode, 'mid'
    v.rect(x - 2, y, 14, 3, col('wood', 3))
    v.rect(x - 2, y, 14, 1, col('wood', 4))
    v.rect(x + 9, y + 3, 3, 3, col('iron', 2))
    for yy in range(y + 6, y + drop):
        v.px(x + 10, yy, col('wood', 1))
    v.rect(x + 9, y + drop, 3, 2, col('iron', 2))
    v.px(x + 11, y + drop + 2, col('iron', 2))
    v.mode = m


def cart_door(v, x, y, w=28, h=30):
    """A warehouse cart door: a granite arch, timber gates with iron straps (mid layer)."""
    m, v.mode = v.mode, 'mid'
    for yy in range(y - 4, y + h):
        for xx in range(x - 3, x + w + 3):
            dx = (xx - x - w / 2) / (w / 2 + 3)
            if yy < y + 6 and dx * dx + ((yy - y - 6) / 10) ** 2 > 1:
                continue
            v.px(xx, yy, col('gran', 6 if xx < x else 4 if xx < x + w else 3))
    for yy in range(y - 1, y + h):
        for xx in range(x, x + w):
            dx = (xx - x - w / 2) / (w / 2)
            if yy < y + 6 and dx * dx + ((yy - y - 6) / 7) ** 2 > 1:
                continue
            t = 2 if (xx - x) % 7 else 1
            if xx == x + w // 2:
                t = 0
            v.px(xx, yy, col('wood', t))
    for yy in (y + 6, y + h - 8):
        v.rect(x + 1, yy, w - 2, 2, col('iron', 1))
        v.rect(x + 1, yy, w - 2, 1, col('iron', 2))
    v.mode = m


def lane_arch(v, cx, cy):
    """The arch at the top of Ropewalk Lane: a granite arch over a dark passage, steps up to it."""
    x, y = P(cx), P(cy)
    for yy in range(y, y + 40):
        for xx in range(x - 4, x + 52):
            v.px(xx, yy, col('gran', 4 if (xx + (yy // 8) * 8) % 16 else 3) if (yy % 8) else col('gran', 2))
    for yy in range(y + 6, y + 40):
        for xx in range(x + 8, x + 40):
            dx = (xx - x - 24) / 16
            if yy < y + 16 and dx * dx + ((yy - y - 16) / 10) ** 2 > 1:
                continue
            v.px(xx, yy, col('ink', 0) if yy < y + 30 else col('gran', 1))
    for k in range(-16, 17):                           # voussoirs
        a = math.acos(max(-1, min(1, k / 16)))
        xx, yy = x + 24 + k, y + 16 - int(math.sin(a) * 10) - 2
        v.px(xx, yy, col('gran', 6))
        v.px(xx, yy - 1, col('gran', 5))
    for i in range(4):                                 # steps rising into it
        ty = y + 30 + i * 4
        v.rect(x + 2, ty, 44, 4, col('gran', 5 - (i % 2)))
        v.rect(x + 2, ty, 44, 1, col('gran', 7))


# ---------------------------------------------------------------------------
# the plan
# ---------------------------------------------------------------------------
def layout(v):
    import gallow_layout as G
    for fn in ('bench', 'notice', 'bollard', 'basket', 'boat', 'nets', 'pile', 'well', 'planter', 'pots'):
        setattr(type(v), '_draw_' + fn, (lambda f: (lambda self, *a: f(self, *a)))(getattr(VL, '_draw_' + fn)))
    for fn in ('pump', 'crane', 'creels', 'coil', 'fishbox', 'cannon', 'hull', 'planks', 'net_heap', 'skids',
               'keel_up', 'dinghy', 'trestles'):
        setattr(type(v), '_draw_' + fn, (lambda f: (lambda self, *a: f(self, *a)))(getattr(G, '_draw_' + fn)))
    setattr(type(v), '_draw_stall', lambda self, *a: _draw_stall_g(self, *a))
    W, H = v.cw, v.ch
    yy, xx = np.mgrid[0:v.h, 0:v.w]
    # edge wobbles that repeat (32 px down a vertical edge, 64 px along a horizontal one), so an organic
    # edge still dedupes to a few cells
    wy = np.sin(yy * 2 * math.pi / 32) * 3 + np.sin(yy * 2 * math.pi / 16 + 0.7) * 1.5
    wx = np.sin(xx * 2 * math.pi / 64) * 3 + np.sin(xx * 2 * math.pi / 32 + 1.1) * 2

    # ===================== ground =====================
    v.fill_tex(0, 0, v.w, v.h, v.tex['street'])
    # the square: warm setts running right up to the shopfronts (early-art r4: face the shop row onto a
    # real square); the street's cobbles only at its two ends. Straight kerbed edges, no sawtooth.
    sq = (xx >= P(10)) & (xx < P(32)) & (yy >= P(7)) & (yy < P(18))
    under = (xx >= P(32)) & (yy >= P(15)) & (yy < P(18))     # below the terrace wall: setts, not a cobble patch
    v.fill_tex(0, 0, v.w, v.h, v.tex['setts'], sq | under)
    # early-art r5 pattern breaks: a granite ring round the pump with the spilt water dark inside it, a
    # granite gutter running down the square through it, granite soldier courses along the square's sides
    pcx, pcy, prx, pry = P(21) + 2, P(13) + 11, 34, 19
    e = ((xx - pcx) / prx) ** 2 + ((yy - pcy) / pry) ** 2
    # (on the mid layer: the setts under it stay the periodic texture, so the ring costs only its own
    # stones, ~30 tiles, not every cell it crosses)
    ring = (e >= 0.82) & (e < 1.0)
    ang = np.arctan2((yy - pcy) * prx / pry, xx - pcx)

    def mid(mask, c):
        v.mid[mask] = c
        v.midm[mask] = True
    mid(ring, col('gran', 5))
    mid(ring & (np.round(ang * 12) % 2 == 0), col('gran', 4))           # the ring's stones
    mid(ring & (yy < pcy) & (e >= 0.97), col('gran', 6))               # lit outer lip at the back
    mid((e >= 0.78) & (e < 0.82), col('gran', 2))                       # the dark inner joint
    mid((e >= 1.0) & (e < 1.1) & (yy > pcy) & ((xx + yy) % 2 == 0), col('wset', 1))   # its shadow
    gx = P(21)                                                           # the gutter, both sides of the ring
    m_, v.mode = v.mode, 'mid'                                           # (mid: its tiles repeat every 8 px)
    for (y0_, y1_) in ((P(7) + 2, pcy - pry + 2), (pcy + pry - 1, P(18))):
        y0_ = y0_ // 8 * 8
        v.rect(gx - 3, y0_, 7, y1_ - y0_, col('gran', 4))
        v.rect(gx - 3, y0_, 1, y1_ - y0_, col('gran', 6))
        v.rect(gx + 3, y0_, 1, y1_ - y0_, col('gran', 2))
        v.rect(gx - 1, y0_, 3, y1_ - y0_, col('gran', 3))
        for y_ in range(y0_, y1_, 8):
            v.rect(gx - 2, y_, 5, 1, col('gran', 2))
    v.mode = m_
    v.rect(P(22) + 4, P(15) + 2, 8, 5, col('iron', 0))                 # the drain grate
    for k in range(3):
        v.rect(P(22) + 5 + k * 2, P(15) + 3, 1, 3, col('iron', 2))
    for (x0_, y0_, y1_) in ((P(10), P(7), P(18)), (P(32) - 4, P(7), P(14))):   # soldier courses
        for y_ in range(y0_, y1_, 4):
            t = 5 if (y_ // 4) % 2 else 4
            v.rect(x0_, y_, 4, 3, col('gran', t))
            v.rect(x0_, y_, 4, 1, col('gran', t + 1))
            v.rect(x0_, y_ + 3, 4, 1, col('gran', 2))
    # the net yard (west) and the boatyard terrace (east): packed earth, its edge on the square soft (dirt
    # trodden over the kerb in a wavering line that repeats every 32 px), a kerb against the street
    yard_w = (xx < P(10) - 3 + wy * 0.6) & (yy >= P(9)) & (yy < P(18) - 3)
    v.fill_tex(0, 0, v.w, v.h, v.tex['earth'], yard_w)
    spill = (xx >= P(10) - 3 + wy * 0.6) & (xx < P(10) + 1 + wy * 0.6) & (yy >= P(9)) & (yy < P(18) - 3) \
        & ((xx + yy) % 2 == 0)
    v.fill_tex(0, 0, v.w, v.h, v.tex['earth'], spill)
    yard_e = (xx >= P(32) + 1 - wy * 0.6) & (yy >= P(9)) & (yy < P(14))
    v.fill_tex(0, 0, v.w, v.h, v.tex['earth'], yard_e)
    spill = (xx < P(32) + 1 - wy * 0.6) & (xx >= P(32) - 3 - wy * 0.6) & (yy >= P(9)) & (yy < P(14)) \
        & ((xx + yy) % 2 == 0)
    v.fill_tex(0, 0, v.w, v.h, v.tex['earth'], spill)
    for (x0_, x1_) in ((0, P(10)), (P(32), v.w)):                         # kerb between street and yard
        v.rect(x0_, P(9) - 3, x1_ - x0_, 2, col('gran', 6))
        v.rect(x0_, P(9) - 1, x1_ - x0_, 1, col('gran', 3))
        v.rect(x0_, P(9), x1_ - x0_, 1, col('hmud', 1))
    grass = (yard_w & (xx < P(1) + 6 + wy))                  # a grass margin by the west wall
    v.fill_tex(0, 0, v.w, v.h, v.tex['grass'], grass)
    graze = yard_e & (yy < P(10) + 4 + wy * 0.5)             # and along the back of the terrace
    v.fill_tex(0, 0, v.w, v.h, v.tex['grass'], graze)
    # the pavement along the house fronts, its kerb and a gutter
    v.fill_tex(0, P(6), v.w, 9, v.tex['pave'])
    v.rect(0, P(6) + 9, v.w, 1, col('gran', 6))
    v.rect(0, P(6) + 10, v.w, 1, col('gran', 3))
    v.rect(0, P(6) + 11, v.w, 2, col('gran', 1))
    v.rect(0, P(6) + 13, v.w, 1, col('gran', 4))
    # the quay: big granite flags; the tide-darkened band and weed near the edge
    v.fill_tex(0, P(18), v.w, P(6), v.tex['flags'])
    # the tide line: an irregular edge (64-px repeat, four cells), checker-dithered
    tl = P(22) + 7 + np.sin(xx * 2 * math.pi / 32) * 2.5 + np.sin(xx * 2 * math.pi / 32 * 2 + 1.1) * 1.6 \
         + np.sin(xx * 2 * math.pi / 16 + 2.3) * 0.9
    wet = ((yy >= tl + 3) | ((yy >= tl) & ((xx + yy) % 2 == 0))) & (yy < P(24))
    for y_, x_ in zip(*np.nonzero(wet)):                     # the same flags, a step darker below the line
        c = tuple(int(k) for k in v.base[y_, x_])
        v.base[y_, x_] = shade(c, 1)
    for x_ in range(v.w):                                     # the wrack along the line: weed and shell
        y_ = int(round(tl[0, x_] if tl.ndim == 2 else tl[x_])) - 1
        if x_ % 16 in (1, 2, 5, 9, 10, 11, 14):
            v.base[y_, x_] = col('weed', 1 if x_ % 16 != 10 else 2)
    v.rect(0, P(18), v.w, 2, col('gran', 7))                # kerb between the setts and the quay
    v.rect(0, P(18) + 2, v.w, 1, col('gran', 3))
    wr = random.Random(29)
    weed = [(wr.randrange(32), wr.randrange(0, 12), wr.choice((1, 2))) for _ in range(5)]
    for x0 in range(0, v.w, 32):                             # weed in the joints near the edge (32-px repeat)
        for (dx, dy, t) in weed:
            v.px(x0 + dx, P(23) + dy, col('weed', t))
    # (no puddles: the tide line carries the wet)

    # ===================== the harbour wall (rows 24-25) =====================
    y0 = P(24)
    for x in range(v.w):
        v.rect(x, y0, 1, 2, col('gran', 7 if x % 32 else 5))       # coping, lit
        v.rect(x, y0 + 2, 1, 2, col('gran', 5))
        v.rect(x, y0 + 4, 1, 1, col('gran', 2))
        for y in range(y0 + 5, y0 + 32):
            d = y - y0 - 5
            course = d // 7
            joint = d % 7 == 6 or (x + course * 8) % 16 == 0
            t = 4 if d < 9 else 3 if d < 14 else 2
            if joint:
                t -= 2
            c = col('gran', max(0, t))
            if d >= 15:                                             # the tide stain below the old high-water line
                c = col('weed', 2 if not joint else 0) if d < 18 else col('weed', 1 if not joint else 0)
            if d >= 24:
                c = col('weed', 0) if (x + y) % 3 else col('weed', 1)
            v.px(x, y, c)
        if (x % 32) in (3, 11, 12, 22, 29):                         # drip streaks from the stain line (32-px repeat)
            for k in range(4 + (x % 32) % 5):
                v.px(x, y0 + 18 + k, col('weed', 0))
    v.cells_attr(0, 24, W, 2, SOLID)
    for rx in (P(4) + 5, P(19) + 5, P(29) + 5, P(44) + 5):          # mooring rings, chains slack on the mud
        v.rect(rx, y0 + 9, 5, 1, col('iron', 2)); v.rect(rx, y0 + 14, 5, 1, col('iron', 0))
        v.rect(rx - 1, y0 + 10, 1, 4, col('iron', 2)); v.rect(rx + 5, y0 + 10, 1, 4, col('iron', 0))
        v.rect(rx + 2, y0 + 6, 1, 3, col('iron', 1))
    # the two stairs down (8 and 24): treads with lit nosings, parapet edges
    for sx in (8, 24):
        x0 = P(sx)
        for y in range(y0, y0 + 32):
            d = (y - y0) % 5
            t = 7 if d == 0 else 5 if d < 3 else 4
            if y - y0 > 18:
                t -= 1
            v.rect(x0 + 1, y, 14, 1, col('gran', t))
        for y in range(y0 - 2, y0 + 34):
            v.px(x0, y, col('gran', 6)); v.px(x0 + 15, y, col('gran', 1))
        v.cells_attr(sx, 24, 1, 2, 0)
    # the iron ladder at 14
    lx = P(14) + 4
    for y in range(y0 - 3, y0 + 34):
        v.px(lx, y, col('iron', 2)); v.px(lx + 7, y, col('iron', 1))
        if (y - y0) % 4 == 0:
            v.rect(lx, y, 8, 1, col('iron', 1))
    # ===================== the high street (rows 0-5) =====================
    # A  the net loft (0-5): tarred weatherboard, slate, a loading door and hoist, big doors
    fy = v.building(0, 0, 6, 2, 4, mat='slate', wall='gtar', form='gable', seed=1, plinth=5)
    loading_door(v, P(2) + 2, fy + 6, w=12, h=16)
    hoist(v, P(2) + 4, fy + 1, drop=26)
    cart_door(v, P(3) + 2, fy + 34, w=26, h=29)
    v.window(P(0) + 2, fy + 38, h=12, glass='dark')
    v.window(P(5), fy + 10, h=12, glass='dark')
    v.chimney(P(4) + 4, 3)
    # B  the Salt & Lantern (6-11): whitewash on a tar plinth, pantiles, lit windows, the sign
    v.roof(P(6), 0, P(6), 16, 'slate', form='gable', ridge=3, seed=21)          # the roof behind
    fy = v.building(6, 1, 6, 2, 3, mat='clay', wall='lime', form='gable', seed=2, plinth=6)
    for cx in (6, 7, 9, 10, 11):
        v.window(P(cx), fy + 6, h=12, glass='lit' if cx in (7, 10) else 'dark', shutters='blu' if cx in (6, 11) else None)
    v.window(P(6), fy + 30, h=12, glass='lit', box=2)
    v.window(P(7), fy + 30, h=12, glass='lit')
    v.window(P(10), fy + 30, h=12, glass='lit')
    v.door(P(8), fy + 16, 32, colour='grn')
    sign_board(v, P(9) + 1, fy + 14, glyph='lantern')
    v.dormer(P(7) + 2, P(1) + 6, 'clay', lit=True)
    v.dormer(P(10) + 2, P(1) + 6, 'clay')
    v.chimney(P(11) + 2, P(1) - 6)
    v.cells_attr(8, 5, 1, 1, DOOR)
    # C  the chandlery (12-17): brick, a slate hip, a shopfront of lamps and line under an awning
    v.roof(P(12), 0, P(6), 16, 'slate', form='gable', ridge=3, seed=21)          # the roofs behind
    v.roof(P(18), 0, P(5), 32, 'slate', form='gable', ridge=3, seed=21)
    fy = v.building(12, 1, 6, 2, 3, mat='slate', wall='brick', form='hip', seed=3, plinth=5)
    for cx in (12, 13, 14, 16, 17):
        v.window(P(cx), fy + 6, h=12, glass='dark', shutters='blu' if cx in (12, 17) else None)
    v.shopfront(P(12) + 6, fy + 20, 28, w=34, board='blu', goods='jars')
    v.door(P(15), fy + 16, 32, colour='blu')
    v.window(P(16) + 4, fy + 30, h=12, glass='lit')
    v.awning(P(12) + 4, fy + 46, 38, 8, ('blu', 'plas'))
    v.skylight(P(14) + 4, P(1) + 8)
    v.cells_attr(15, 5, 1, 1, DOOR)
    # D  the harbourmaster's tower (18-22): granite ashlar; a clock tower on the middle three cells
    fy = v.building(18, 2, 5, 1, 3, mat='slate', wall='ashlar', form='hip', seed=4, plinth=0, quoins=False)
    tx0, tx1 = P(19), P(22)
    v.roof(tx0 - 2, 0, tx1 - tx0 + 4, 14, 'lead', form='hip', ridge=4, seed=41)
    v.face(tx0, 12, tx1 - tx0, P(2) + 6 - 12, 'ashlar', seed=42, plinth=0, quoins=False)
    v.cast(tx0, 0, tx1 - tx0, P(2) + 6, dx=6, dy=0)
    ccx, ccy = P(20) + 8, 25
    for y in range(ccy - 9, ccy + 10):                       # the clock face
        for x in range(ccx - 9, ccx + 10):
            d = (x - ccx) ** 2 + (y - ccy) ** 2
            if d <= 49:
                v.px(x, y, col('lime', 6 if (x - ccx) + (y - ccy) < 0 else 5))
            elif d <= 81:
                v.px(x, y, col('gran', 6 if (x - ccx) + (y - ccy) < 0 else 2))
    v.line(ccx, ccy, ccx, ccy - 5, col('ink', 0))
    v.line(ccx, ccy, ccx + 4, ccy + 1, col('ink', 0))
    for a in range(0, 360, 30):
        v.px(ccx + int(round(6 * math.cos(math.radians(a)))), ccy + int(round(6 * math.sin(math.radians(a)))), col('gran', 3))
    for cx in (18, 22):
        v.window(P(cx), fy + 6, h=12, glass='dark', arch=True)
        v.window(P(cx), fy + 30, h=12, glass='lit' if cx == 18 else 'dark')
    v.window(P(19), fy + 30, h=12, glass='dark')
    v.window(P(21), fy + 30, h=12, glass='dark')
    v.door(P(20), fy + 16, 32, colour='blu', w=12)
    sign_board(v, P(20), fy + 2, ramp='blu', glyph='anchor')
    v.cells_attr(20, 5, 1, 1, DOOR)
    # E  a tall merchant's house (23-26): whitewash, slate, shutters, a dormer
    fy = v.building(23, 0, 4, 2, 4, mat='slate', wall='lime', form='gable', seed=5, plinth=6)
    for cx in (23, 24, 26):
        v.window(P(cx), fy + 6, h=12, shutters='blu')
        v.window(P(cx), fy + 30, h=12, glass='lit' if cx == 26 else 'dark')
    v.door(P(25), fy + 32, 32, colour='red')
    # F  Ropewalk Lane (27-29): setts climbing north under an arch (the town goes on uphill)
    v.fill_tex(P(27), 0, P(3), P(6), v.tex['setts'])
    for i in range(3):                                # the lane climbs out of sight in three flights
        ty = P(1) + i * 12
        v.rect(P(27), ty, P(3), 12, col('gran', 4 if i % 2 else 5))
        v.rect(P(27), ty, P(3), 2, col('gran', 7))
        v.rect(P(27), ty + 10, P(3), 2, col('gran', 2))
    v.cells_attr(27, 0, 3, 3, SOLID)
    VL.ivy(v, P(29) + 6, 8, 10, 30, 4)
    # G  the bonded store (30-35): brick, slate hip, loading doors and a hoist, an arched cart door
    fy = v.building(30, 0, 6, 2, 4, mat='slate', wall='brick', form='hip', seed=6, plinth=5)
    loading_door(v, P(32) + 10, fy + 4, w=12, h=18, open_=False)
    hoist(v, P(32) + 12, fy, drop=28)
    cart_door(v, P(32) + 4, fy + 34, w=24, h=29)
    for cx in (30, 35):
        v.window(P(cx), fy + 6, h=12, glass='dark')
        v.window(P(cx), fy + 38, h=12, glass='dark')
    m_, v.mode = v.mode, 'mid'
    v.rect(P(30) + 3, fy + 26, P(6) - 6, 5, col('lime', 5))    # BONDED STORES in faded paint
    for k in range(P(30) + 6, P(36) - 6, 2):
        if (k // 2) % 4:
            v.px(k, fy + 28, col('gtar', 1))
    v.mode = m_
    # H  two cottages (36-41) under a grassy bank, one pantile, one slate (taller)
    v.ground(36, 0, 6, 2, 'grass')
    fy = v.building(36, 2, 3, 2, 2, mat='clay', wall='lime', form='gable', seed=7, plinth=5)
    v.window(P(36) + 2, fy + 8, h=12, glass='dark')
    v.door(P(37) + 4, fy, 32, colour='blu', w=9, fan=False)
    v.window(P(38) + 6, fy + 8, h=12, glass='lit')
    v.chimney(P(38) + 4, P(2) - 4)
    fy = v.building(39, 1, 3, 2, 3, mat='slate', wall='lime', form='gable', seed=8, plinth=6)
    v.window(P(39) + 2, fy + 6, h=12, shutters='red')
    v.window(P(41), fy + 6, h=12, shutters='red')
    v.window(P(39) + 2, fy + 30, h=12, glass='lit', box=2)
    v.door(P(41), fy + 16, 32, colour='red', w=9)
    v.chimney(P(40) + 2, P(1) - 6)
    # I  the smokehouse (42-47): tarred boards, a louvred vent on the ridge, a fire behind the hatch
    fy = v.building(42, 0, 6, 2, 4, mat='slate', wall='gtar', form='gable', seed=9, plinth=5)
    vx = P(44) + 4
    v.rect(vx, 0, 24, 9, col('gtar', 2))
    v.rect(vx - 2, 0, 28, 2, col('slate', 4))
    for k in range(vx + 2, vx + 22, 4):
        v.rect(k, 3, 2, 5, col('gtar', 0))
    v.chimneys.append((vx + 10, 0))
    loading_door(v, P(43), fy + 10, w=12, h=14, open_=False)
    m_, v.mode = v.mode, 'mid'
    v.rect(P(45) + 2, fy + 36, 22, 14, col('gran', 4))            # the firing hatch, glowing
    v.rect(P(45) + 4, fy + 38, 18, 10, col('flam', 0))
    v.rect(P(45) + 6, fy + 42, 14, 6, col('flam', 1))
    v.rect(P(45) + 2, fy + 36, 22, 1, col('gran', 6))
    v.mode = m_
    v.door(P(43), fy + 32, 32, colour='wood', fan=False)
    sign_board(v, P(44) + 2, fy + 30, glyph='fish')
    v.window(P(47), fy + 10, h=12, glass='dark')

    # ===================== the net yard (west, rows 9-17) =====================
    fy = v.building(0, 10, 4, 2, 2, mat='slate', wall='gtar', form='gable', seed=10, plinth=4)
    v.door(P(1) + 4, fy, 32, colour='wood', fan=False, w=12)
    v.window(P(3), fy + 8, h=12, glass='dark')
    v._pending.append(('nets', P(5), P(10) + 2))
    v.shadow_ellipse(P(5) + 20, P(11) + 12, 14, 3, 1)
    v.cells_attr(5, 10, 2, 2, SOLID)
    tree(v, 8, 12, seed=3, r=17)

    # ===================== the square (10-31, rows 9-17) =====================
    stall(v, 11, 10, 3, ('blu', 'plas'), 'fish')
    stall(v, 15, 10, 3, ('red', 'plas'), 'fish')                 # a second fish stall: same counter tiles
    coil(v, P(23), P(11))                              # the rope seller's coils
    v.attr[11, 23] = SOLID
    pump(v, 20, 13)
    VL.notice(v, 26, 11)
    for (cx, cy) in ((10, 15), (31, 9)):
        v.lamppost(cx, cy)

    # ===================== the boatyard terrace (east, rows 9-14) =====================
    for x in range(P(32), v.w):                       # retaining wall with a coping
        for y in range(P(14), P(15)):
            d = y - P(14)
            course = d // 6
            t = 7 if d == 0 else 5 if d < 3 else (4 if (d % 6 and (x + course * 9) % 18) else 2)
            if d > 12:
                t = 2
            v.px(x, y, col('gran', t))
        v.rect(x, P(15), 1, 3, col('gran', 2))
    v.cells_attr(32, 14, 16, 1, SOLID)
    for y in range(P(13) + 6, P(15) + 2):             # the stair up at 37
        d = (y - P(13) - 6) % 4
        v.rect(P(37) + 1, y, 14, 1, col('gran', 7 if d == 0 else 5 if d < 2 else 4))
    v.rect(P(37), P(13) + 6, 1, 28, col('gran', 6)); v.rect(P(38) - 1, P(13) + 6, 1, 28, col('gran', 2))
    v.cells_attr(37, 14, 1, 1, 0)
    planks(v, 44, 11, w=3)
    pots_stack(v, P(38), P(11) + 8, 3)                      # creels stacked for the winter (p04: 8 px lower, the
                                                            # top creel stood in row 10 under Mira's feet)
    v.attr[11:13, 38:41] = SOLID

    # ===================== the quay (rows 18-23) =====================
    crane(v, 20, 18)
    for cx in (3, 11, 18, 29, 36, 43):
        VL.bollard(v, P(cx), P(23))
        v.attr[23, cx] = SOLID
    for (cx, cy) in ((6, 20), (31, 20), (41, 20)):
        v.lamppost(cx, cy)
    # the working quay, in groups with walking room between (stairs at x 8 and 24 stay clear):
    # west: a heap of drying net with its floats, lobster pots, a coil
    net_heap(v, 1, 21)
    pots_stack(v, P(0), P(18), 3)
    v.attr[18:20, 0:3] = SOLID
    coil(v, P(4), P(18) + 4)
    # by the crane: cargo, crates stacked and loose, fishboxes
    for (x, y, h) in ((P(16), P(18), 11), (P(17), P(18), 11)):
        v.p_crate(x, y, h)
    v.attr[18, 16:18] = SOLID
    v.p_barrel(P(25), P(18))
    v.p_barrel(P(26), P(18) + 8)
    v.attr[18:20, 25:27] = SOLID
    # east: a second boat bottom-up on the flags for tarring, oars across a trestle, creels
    pots_stack(v, P(44), P(19), 3)
    v.attr[19:21, 44:47] = SOLID
    coil(v, P(40), P(22))
    v.attr[22, 40] = SOLID

    # building shadows are registered; draw everything
    v.flush()

    # (no animated gull: its 10 tiles went to the quay's boats and slipway; the lamps still flicker)


def stall(v, cx, cy, w, colours, goods):
    VL.stall(v, cx, cy, w, colours, goods)


def _draw_stall_g(v, cx, cy, w, colours, goods):
    """Veil's stall with Gallow's goods: fish on ice and line and creels."""
    if goods in ('books', 'fruit', 'jars', 'gear'):
        return VL._draw_stall(v, cx, cy, w, colours, goods)
    VL._draw_stall(v, cx, cy, w, colours, 'none')
    x, y = P(cx), P(cy)
    W = P(w)
    rnd = random.Random(7)                  # the same goods wherever the stall stands (shared tiles)
    for k in range(x + 4, x + W - 4):
        if goods == 'fish':
            v.px(k, y + 19, col('lime', 5))
            if (k - x) % 6 < 5:
                v.px(k, y + 18, col('ston', rnd.choice((3, 4))))
                if (k - x) % 6 == 0:
                    v.px(k, y + 17, col('ston', 2))
        elif goods == 'rope':
            if (k - x) % 8 == 0:
                for r in range(3):
                    v.rect(k + r, y + 14 + r, 6 - 2 * r, 1, col('ochr', 3 - r))
                v.rect(k, y + 17, 7, 3, col('ochr', 2))
                v.rect(k, y + 17, 7, 1, col('ochr', 3))
