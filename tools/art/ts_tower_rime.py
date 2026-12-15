"""The Rime Light (Chapter 6, last tower): Liss Tolle's tower on the Rime Shelf.

Painted whole room by room with the tower kit (ts_tower / ts_fort), dressed
in snow, blue-white ice, frost-grey granite and the Admiralty's old navy and
brass (it was an Admiralty-supplied station when Liss kept it).

What this file adds to the kit:
  - snow and ice floors by palette: the kit's 'sand' floor in the ground
    palette's snow tones, the 'sea' mass as the frozen sea round the isle.
  - ice walls (decal + block) that a lit brazier thaws: an alternate state
    like ts_tower's alts (the wall painted as a thaw puddle, walkable), kept
    in hidden rows as copytile sources (tools/maps/ch6.py writes
    `tw_<room>_<alt>`).
  - the ice seal over the last stair (rime_2), the frozen lamp dais.
Layout goes to build/gfx/tower_rooms.json's sibling rime_rooms.json.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas  # noqa: E402
import ts_fort as TF  # noqa: E402
import ts_tower as TT  # noqa: E402

ROOMS_JSON = 'rime_rooms.json'
C = TF.C
P = TF.P
H = TT.H

DRESS = {
    'rime': [
        # 1 ground: outline, mortar, snow (5: blue shadow to white), frost flags (3), ice blues (2),
        # deep blue shadow, lichen, pale glint
        H('#0a0e16', '#2a3444', '#5a6a82', '#7e8ea6', '#a2b2c8', '#c6d2e2', '#e8eef6', '#3a4658',
          '#52607a', '#6c7c96', '#30506e', '#5a86a8', '#1c2638', '#4a5a4a', '#f4f8ff'),
        # 2 wall: frost-grey granite (6), navy-painted courses (5), mortar, rime (2)
        H('#080a10', '#1a1e28', '#2c323e', '#424a58', '#5c6676', '#7a8496', '#9aa4b6', '#1a2440',
          '#24345a', '#304676', '#42609a', '#5a7cb6', '#6a7488', '#b8c8dc', '#e4eef8'),
        TF.PALS[2],
        # 4 wood: grey weathered timber, sailcloth, tar, olive, linen
        H('#0e0c0a', '#221e1a', '#383228', '#4e4638', '#665c4a', '#80765e', '#9c9276', '#7a7468',
          '#a8a294', '#d0ccc0', '#241c16', '#3e3226', '#36382e', '#56583e', '#eae6dc'),
        TF.PALS[4],
        # 6 cloth: navy (4), brass gold (2), keeper red (3), sail (3), grey (2)
        H('#0a0a12', '#141c3a', '#1e2c5a', '#2c4080', '#4060a8', '#c09838', '#e8c860', '#6a1a1a',
          '#a02a24', '#d04a3a', '#8a8070', '#c8bea8', '#ece4d0', '#3a3a44', '#6a6a74'),
    ],
}
def polar_night(c):
    """The Rime Shelf's night, baked (it was the map's colour-math night over the day palette, which
    read lavender at S 0.47 beside the Rime isle's 0.30: ch5-6 field art r1): the same snow, a step
    darker and a little greyer, so the two snowfields are one ramp."""
    r, g, b = c
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    r, g, b = (r * 2 + lum) / 3, (g * 2 + lum) / 3, (b * 2 + lum) / 3
    return (int(r * 0.74), int(g * 0.76), int(b * 0.82) + 6)


TF.NIGHT_FNS['rime_shelf'] = polar_night

ICE = [P(1, 11), P(1, 12), P(1, 15)]           # ice blues + glint
SNOW = [P(1, 5), P(1, 6), P(1, 7)]


def _np_canvas(arr):
    cv = Canvas(arr.shape[1], arr.shape[0])
    cv.px = arr.tolist()
    return cv


def ice_wall_decal(w, h, seed):
    """A wall of old blue ice across a passage: faceted blocks, lit on the upper left, glints."""
    rng = random.Random(seed)
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    out = np.zeros((h, w), int)
    pts = [(rng.uniform(0, w), rng.uniform(0, h)) for _ in range(max(4, w * h // 140))]
    d = np.full((h, w), 1e9); k = np.zeros((h, w), int)
    for i, (px, py) in enumerate(pts):
        dd = np.hypot(xs - px, ys - py)
        closer = dd < d
        k[closer] = i; d[closer] = dd[closer]
    tone = np.array([rng.choice((0, 0, 1)) for _ in pts])[k]
    out[:] = np.where(tone == 0, ICE[0], ICE[1])
    gy, gx = np.gradient(k.astype(float))
    edge = (np.abs(gx) + np.abs(gy)) > 0
    out[edge] = P(1, 13)
    for _ in range(w * h // 90):
        out[rng.randrange(h), rng.randrange(w)] = ICE[2]
    out[:2, :] = SNOW[1]                               # snow on the top
    out[-1, :] = P(1, 1)
    return _np_canvas(out)


def thaw_decal(w, h, seed):
    """Where an ice wall stood: a meltwater puddle on the flags, a rim of slush."""
    rng = random.Random(seed)
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    out = np.zeros((h, w), int)
    d = np.hypot((xs - w / 2) / (w / 2 - 1), (ys - h / 2) / (h / 2 - 1))
    d += np.sin(xs * 0.5 + seed) * 0.06
    out[d <= 1.0] = P(1, 12)
    out[(d <= 0.8)] = P(1, 11)
    out[(d > 0.92) & (d <= 1.0)] = SNOW[0]
    for _ in range(4):
        out[rng.randrange(h), rng.randrange(w)] = 0
    return _np_canvas(out)


def seal_decal(w, h, seed, open_=False):
    """The ice seal over the last stair: a curtain of icicles, or (open) a lamp-shaped hole thawed through it."""
    rng = random.Random(seed)
    out = np.zeros((h, w), int)
    for x in range(w):
        ln = int(h * (0.55 + 0.45 * abs(math.sin(x * 0.7 + seed))) * rng.uniform(0.85, 1.0))
        for y in range(ln):
            out[y, x] = ICE[1] if x % 4 == 0 else P(1, 13) if x % 4 == 3 and y < ln - 2 else ICE[0]   # (art r3) icicles, not a hatch
        if ln > 0:
            out[ln - 1, x] = ICE[2]
    if open_:
        cx = w // 2
        for y in range(h):
            half = int(5 + 3 * math.sin(math.pi * y / h))
            out[y, max(0, cx - half):cx + half] = 0
    return _np_canvas(out)


SHEET = 64                                              # the ice sheet repeats every 4x4 cells


def ice_sheet(seed=0):
    """Polished floor ice, SHEET px square and seamless: dark steel-blue ice under broad soft
    sheen bands (2:1, lit from the north-west windows) that fade through an ordered dither, a few
    long hair cracks with a pale lip, rare glints. Ground palette only."""
    rng = random.Random(900 + seed)
    n = SHEET
    ys, xs = np.mgrid[0:n, 0:n].astype(float)
    bay = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0)[
        ys.astype(int) % 4, xs.astype(int) % 4]
    # (art r3) the sheen was 2:1 sine bands, so the 64 px repeat showed as diagonal stripes across
    # the gallery: now soft periodic value noise (a wrapped 4x4 and 8x8 grid, smoothstepped), no
    # direction for the eye to follow, still seamless at SHEET
    def vn(g, sd):
        gr = np.random.RandomState(sd).rand(g, g)
        fx, fy = xs / n * g, ys / n * g
        x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
        tx, ty = fx - x0, fy - y0
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        a, b = gr[y0 % g, x0 % g], gr[y0 % g, (x0 + 1) % g]
        c, d = gr[(y0 + 1) % g, x0 % g], gr[(y0 + 1) % g, (x0 + 1) % g]
        return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty
    sheen = (vn(4, 910 + seed) * 0.7 + vn(8, 911 + seed) * 0.3) * 2.2 - 1.0
    out = np.full((n, n), P(1, 11), int)
    out[sheen + 0.5 * bay > 0.55] = P(1, 12)
    out[(sheen > 0.78) & (bay < 0.2)] = P(1, 10)
    # hair cracks: long thin walks, wrapped so the repeat stays seamless; a pale lip below
    for _ in range(4):
        x, y = rng.randrange(n), rng.randrange(n)
        dx = rng.choice((1, -1))
        for _ in range(rng.randrange(10, 22)):
            out[y % n, x % n] = P(1, 13)
            if out[(y + 1) % n, x % n] != P(1, 13):
                out[(y + 1) % n, x % n] = P(1, 10)
            x += dx if rng.random() < 0.7 else 0
            y += rng.choice((0, 0, 1, -1))
    for _ in range(6):
        out[rng.randrange(n), rng.randrange(n)] = ICE[2]
    return out


def pane_joints(sheet):
    """The mirror hall's floor as laid panes of ice (ch5-6 field art r1: the floor read as a strict
    16 px grid of identical squares): 32 px panes in courses 32 px high, each course offset half a
    pane, dark seams with frost gathered along them and thickest where seams meet. Keeps the sheet's
    period, so pure-sheet cells are still shared."""
    out = sheet.copy()
    n = out.shape[0]
    for y in range(n):
        course = (y // 32) % 2
        for x in range(n):
            vx = (x + 16 * course) % 32 == 0
            hy = y % 32 == 0
            if vx or hy:
                out[y, x] = P(1, 13)
                if (x * 7 + y * 3) % 11 == 0:
                    out[y, x] = P(1, 12)                        # frost here and there along the seam
                ny, nx = (y + 1) % n, (x + 1) % n
                if hy and out[ny, x] != P(1, 13):
                    out[ny, x] = P(1, 12)                       # the next pane's lit lip
                if vx and out[y, nx] != P(1, 13):
                    out[y, nx] = P(1, 12)
    for y in range(0, n, 32):                                   # frost thickest where seams meet
        for x in range(0, n, 32):
            for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (16, 0), (17, 0), (15, 0), (16, 1)):
                out[(y + dy) % n, (x + dx) % n] = ICE[2]
    return out


def ice_pillar(seed):
    """An ice pillar standing on the sheet, 18x32 px: frosted, lit on the left, snow on its
    head, a dark contact shadow round its foot (the decal sits one cell up from its cell)."""
    rng = random.Random(seed)
    w, h = 18, 32
    out = np.zeros((h, w), int)
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    shadow = ((xs - 9.5) / 8.5) ** 2 + ((ys - 29) / 2.6) ** 2 <= 1
    out[shadow] = P(1, 13)
    for y in range(3, 30):
        wob = int(round(math.sin(y * 0.6 + seed) * 0.6))
        x0, x1 = 3 + wob, 15 + wob
        for x in range(x0, x1):
            f = (x - x0) / (x1 - x0)
            c = P(1, 6) if f < 0.18 else P(1, 5) if f < 0.36 else P(1, 12) if f < 0.7 else P(1, 11)
            if 0.36 <= f < 0.7 and (x + y * 3 + seed) % 7 == 0:
                c = P(1, 10)
            out[y, x] = c
        out[y, x0] = P(1, 13); out[y, x1 - 1] = P(1, 1)
    for _ in range(3):                                   # facets
        y = rng.randrange(8, 26); x = rng.randrange(6, 12)
        out[y, x:x + 3] = P(1, 10)
    out[1:4, 4:14] = P(1, 7); out[0, 6:12] = P(1, 7); out[4, 4:14] = P(1, 6)
    out[1, 4] = out[1, 13] = 0
    out[29, 3:15] = P(1, 1)
    return _np_canvas(out)


# ---- the mirror floor (rime_glass): the ice remembers the room ----
# The safe path across the frozen hall, cell by cell from the entry (12,20) to the stair recess (16,10).
# On it the ice shows the gallery as Liss kept it: a red runner, brass lamp-light, reflected and
# rippled; everywhere else the ice is thin (tools/maps/ch6.py puts a drop-back trigger on each cell).
GLASS_PATH = [(12, 20), (12, 19), (12, 18), (11, 18), (10, 18), (9, 18), (8, 18), (7, 18), (6, 18), (6, 17),
              (6, 16), (6, 15), (6, 14), (7, 14), (8, 14), (9, 14), (10, 14), (10, 15), (10, 16), (11, 16),
              (12, 16), (13, 16), (14, 16), (15, 16), (15, 15), (15, 14), (15, 13), (16, 13), (17, 13), (18, 13),
              (18, 12), (18, 11), (17, 11), (16, 11)]
GLASS_FLOOR = [(x, y) for y in range(11, 21) for x in range(3, 21)]     # the frozen hall


def glass_cell(cx, cy, path, seed=0):
    """One cell of the remembered runner, in the cloth palette (6): the reflection is deeper and
    warmer than the ice round it. The runner joins the neighbouring path cells; ripples break it
    into short horizontal dashes, brass lamp-light glints at its edges."""
    rng = random.Random(seed * 1000 + cx * 37 + cy)
    # cloth palette: 2-5 navy, 6-7 brass, 8-10 keeper red
    out = np.full((16, 16), P(6, 4), int)                 # the ice round the runner, near the hall's own blue
    ys, xs = np.mgrid[0:16, 0:16]
    rip = ((ys + (cx * 5 + cy * 3)) % 4 == 0)
    out[rip & ((xs + ys * 3 + cx) % 5 < 3)] = P(6, 5)
    n = {(dx, dy) for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)) if (cx + dx, cy + dy) in path}
    run = np.zeros((16, 16), bool)
    run[4:12, 4:12] = True                                # a narrow runner, ghosted, not a pipe
    if (0, -1) in n: run[0:4, 4:12] = True
    if (0, 1) in n: run[12:16, 4:12] = True
    if (-1, 0) in n: run[4:12, 0:4] = True
    if (1, 0) in n: run[4:12, 12:16] = True
    # seen through the ice: the runner's red comes up in ripple-broken bands over the dark
    band = ((ys + cx * 3 + cy) % 4 < 2)
    red = np.where(band, np.where((xs + ys) % 2 == 0, P(6, 9), P(6, 8)), np.where((xs + ys) % 2 == 0, P(6, 8), P(6, 4)))
    out[run] = red[run]
    edge = run & ~np.roll(run, 1, 0) | run & ~np.roll(run, -1, 0) | run & ~np.roll(run, 1, 1) | run & ~np.roll(run, -1, 1)
    out[edge & band] = P(6, 6)                            # the brass binding, broken by ripples
    out[edge & ~band] = P(6, 3)
    for _ in range(2):
        y, x = rng.randrange(16), rng.randrange(16)
        if not run[y, x]:
            out[y, x] = P(6, 7)                           # lamp-light caught in the ice

    return _np_canvas(out)


ICE_CH = 'ABCDEFGHIJKLMNOP'                             # layout chars of the shared sheet cells


def lay_ice(spec, rows, cells, rn):
    """Lay the ice sheet over the room's 'ice' cells: pixels of plain floor become ice, the rest
    (contact shadows, the foot of a wall, a pillar's base) stay as painted. Cells that come out as
    pure sheet share SHEET/16 squared metatiles (ICE_CH letters in the layout rows); edge cells keep their own.
    Every ice cell gets the ICE attribute (field.asm PlayerSlide)."""
    from tileset import ICE as A_ICE
    ice = set(spec.get('ice', ()))
    if not ice:
        return rows, cells
    r = TF.paint_room({k: v for k, v in spec.items() if k not in ('alts', 'ice', 'glass', 'slick', 'panes')})
    col, plain, floor0 = r['col'], r['plain'], r['floor0']
    sheet = ice_sheet(spec.get('seed', 0))
    if spec.get('panes'):
        sheet = pane_joints(sheet)
    slick = A_ICE if spec.get('slick', True) else 0
    k = SHEET // 16
    rows = [list(row) for row in rows]
    for j in range(k * k):
        ox, oy = (j % k) * 16, (j // k) * 16
        cells[f'{rn}_ice_{ICE_CH[j]}'] = (_np_canvas(sheet[oy:oy + 16, ox:ox + 16]), slick)
    for (cx, cy) in sorted(ice):
        if rows[cy][cx] == 'm':
            continue
        sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
        j = (cy % k) * k + cx % k
        ox, oy = (cx % k) * 16, (cy % k) * 16
        sh = sheet[oy:oy + 16, ox:ox + 16]
        floorish = plain[sl] & ((col[sl] == floor0[sl]) | (col[sl] == floor0[sl][:, ::-1]))
        px = np.where(floorish, sh, col[sl])
        nm = f'{rn}_{cx}_{cy}'
        if (px == sh).all():
            rows[cy][cx] = ICE_CH[j]
            cells.pop(nm, None)
        else:
            attr = cells[nm][1] if nm in cells else 0
            cells[nm] = (_np_canvas(px), attr | slick)
            rows[cy][cx] = 'p'
    glass = list(spec.get('glass', ()))
    for (cx, cy) in glass:                                    # the remembered runner (walkable, no ICE)
        sl = (slice(cy * 16, cy * 16 + 16), slice(cx * 16, cx * 16 + 16))
        gc = np.array(glass_cell(cx, cy, set(glass), spec.get('seed', 0)).px)
        floorish = plain[sl] & ((col[sl] == floor0[sl]) | (col[sl] == floor0[sl][:, ::-1]))
        if not floorish.all():                                # a wall's foot or shadow: keep it, in pal 1
            gc = np.where(floorish, gc, col[sl])
        nm = f'{rn}_{cx}_{cy}'
        cells[nm] = (_np_canvas(gc), cells[nm][1] if nm in cells else 0)
        rows[cy][cx] = 'p'
    return [''.join(row) for row in rows], cells


def ice_cliff(w, h, seed=0):
    """The Rime Shelf's edge seen from the drained seabed below it: the shelf top (snow, a lip of
    icicles), a face of old blue ice in vertical flutes lit from the left, a dark crevice or two, the
    foot ragged where it meets the snow, a cold shadow on the snow. Repeats every 128 px across so
    its tiles are shared. Ground palette only."""
    rng = random.Random(400 + seed)
    out = np.zeros((h, w), int)
    xs = np.arange(w)
    ph = 2 * math.pi * xs / 128
    foot = (h - 14 + 5 * np.sin(ph + seed) + 3 * np.sin(2 * ph + 1.7) + 2 * np.sin(4 * ph + 0.3)).astype(int)
    lip = (26 + 3 * np.sin(ph * 1 + 2.2) + 2 * np.sin(3 * ph)).astype(int)
    # flutes of uneven width (6-22 px), the pattern wrapping every 128 px
    fpos = np.zeros(128)
    x, widths = 0, []
    while x < 128:
        fw = rng.choice((6, 8, 10, 12, 14, 18, 22))
        fw = min(fw, 128 - x) if 128 - x >= 6 else fw
        widths.append((x, fw)); x += fw
    for x0, fw in widths:
        for k in range(fw):
            if x0 + k < 128:
                fpos[x0 + k] = k / fw
    for x in range(w):
        out[:lip[x], x] = P(1, 6) if (x // 3 + seed) % 5 else P(1, 7)          # the shelf top, snow
        out[max(0, lip[x] - 2):lip[x], x] = P(1, 5)
        f = fpos[x % 128]
        for y in range(lip[x], foot[x]):
            depth = (y - lip[x]) / max(1, foot[x] - lip[x])
            if f < 0.18:
                c = P(1, 5)
            elif f < 0.5:
                c = P(1, 12)
            elif f < 0.85:
                c = P(1, 11)
            else:
                c = P(1, 13)
            if depth > 0.75 and c == P(1, 12):
                c = P(1, 11)
            if depth > 0.85 and c == P(1, 11) and (x + y) % 2:
                c = P(1, 13)
            out[y, x] = c
        # icicles off the lip
        ln = int(3 + 6 * abs(math.sin(x * 0.9 + seed))) if x % 3 else 0
        for y in range(lip[x], min(foot[x], lip[x] + ln)):
            out[y, x] = P(1, 7) if y < lip[x] + ln - 1 else P(1, 15)
        out[foot[x]:foot[x] + 2, x] = P(1, 13)                                  # the foot
        for y in range(foot[x] + 2, min(h, foot[x] + 8)):                         # cold shadow, dithered
            if (x + y) % 2 == 0 or y < foot[x] + 4:
                out[y, x] = P(1, 9)
    for _ in range(2):                                                          # crevices
        x0 = rng.randrange(0, 128)
        for k in range(2):
            x = x0 + k * 128
            if x >= w:
                continue
            y = lip[x] + 4
            while y < foot[min(w - 1, x)] - 2:
                out[y, x] = P(1, 1)
                if x + 1 < w:
                    out[y, x + 1] = P(1, 13)
                y += 1
                if rng.random() < 0.2:
                    x = min(w - 2, x + rng.choice((-1, 1)))
    for x in range(0, w, 1):                                                    # glints
        if (x * 37) % 53 == 0:
            out[lip[x] + 10, x] = P(1, 15)
    return _np_canvas(out), foot


def sand_runner(seed=0):
    """The Tern: a Kestrel tender, a sand-runner lying hove to on the ice with her sail furled on
    the boom. Seen from the south and above (3/4), bow to the west: a long hull on a cross-plank
    whose ends ride on two iron runners, a third runner under the bow, a tall mast with stays."""
    import fort_dress as D
    W_, H_ = 120, 92
    cv = Canvas(W_, H_)
    cy = 66                                                           # the hull's waterline
    # the cross-plank (runs north-south under the hull), its runners at each end
    cv.rect(62, cy - 22, 6, 36, D.WOOD[2]); cv.vline(62, cy - 22, 36, D.WOOD[4]); cv.vline(67, cy - 22, 36, D.WOOD[1])
    for ry in (cy - 24, cy + 13):
        cv.rect(46, ry, 38, 3, D.IRON[1]); cv.hline(46, ry, 38, D.IRON[3])
        cv.set(45, ry + 1, D.IRON[2]); cv.set(84, ry + 1, D.IRON[2])
    cv.rect(6, cy + 6, 22, 3, D.IRON[1]); cv.hline(6, cy + 6, 22, D.IRON[3])      # the bow runner
    # hull: a long narrow boat, bow west
    for x in range(4, 116):
        t = (x - 4) / 112
        half = int(11 * math.sin(math.pi * min(1, t * 1.1 + 0.06)) ** 0.55)
        if half < 1:
            continue
        for y in range(cy - half, cy + half):
            u = (y - (cy - half)) / (2 * half)
            c = D.WOOD[4] if u < 0.25 else D.WOOD[3] if u < 0.6 else D.WOOD[2] if u < 0.85 else D.WOOD[1]
            if (y - cy) % 4 == 0 and 0.2 < u < 0.8 and x % 23:
                c = D.WOOD[2]
            cv.set(x, y, c)
        cv.set(x, cy - half, D.WOOD[5])
        cv.set(x, cy + half - 1, D.TAR[0])
        if 0.15 < t < 0.85:
            cv.set(x, cy + half - 3, D.NAVY[2] if x % 11 else D.GOLD[0])
    cv.rect(80, cy - 5, 22, 9, D.WOOD[1]); cv.rect(81, cy - 4, 20, 7, D.WOOD[0])   # the cockpit
    # mast, stays, boom with the furled sail
    mx = 50
    cv.ellipse(mx, cy - 2, 3, 2, D.IRON[2])
    cv.vline(mx, 2, cy - 3, D.WOOD[2]); cv.vline(mx + 1, 2, cy - 3, D.WOOD[1]); cv.vline(mx - 1, 3, cy - 4, D.WOOD[3])
    cv.hline(mx - 6, 20, 13, D.WOOD[2])                                             # the crosstree
    cv.line(mx, 3, 5, cy - 4, D.CANVAS[0]); cv.line(mx + 1, 3, 114, cy - 4, D.CANVAS[0])
    cv.line(mx - 6, 20, mx - 9, cy - 6, D.CANVAS[0]); cv.line(mx + 6, 20, mx + 9, cy - 6, D.CANVAS[0])
    for x in range(mx + 1, 104):
        y = cy - 8 + (x - mx) // 14
        cv.set(x, y, D.WOOD[2])
        for k in range(1, 5):
            cv.set(x, y - k, D.SAIL[2] if k < 2 else D.SAIL[1] if k < 4 else D.SAIL[0])
        if (x - mx) % 9 == 0:
            for k in range(0, 5):
                cv.set(x, y - k, D.CANVAS[1])
    for y in range(3, 9):                                             # a Kestrel pennant, streaming east
        for x in range(mx + 2, mx + 16 - y):
            cv.set(x, y + int(math.sin(x * 0.5 + seed)), D.RED[1] if y < 6 else D.RED[0])
    return D.Piece(cv, block=(4, cy - 26, 116, cy + 17), sh=6)


def tent(seed=0):
    """A ridge tent of sailcloth, its door flap tied back, snow on the windward side."""
    import fort_dress as D
    cv = Canvas(40, 30)
    for y in range(4, 28):
        half = int((y - 4) * 0.75) + 2
        for x in range(20 - half, 20 + half):
            c = D.SAIL[2] if x < 20 else D.SAIL[1]
            if x < 20 - half + 2:
                c = D.SAIL[0]
            cv.set(x, y, c)
    for y in range(14, 28):
        cv.set(20, y, D.TAR[0]); cv.set(21, y, D.TAR[0])
    for y in range(18, 28):
        for x in range(21, 21 + (y - 18) // 2):
            cv.set(x, y, D.WOOD[0])
    cv.vline(20, 1, 4, D.WOOD[2])
    return D.Piece(cv, block=(2, 10, 38, 29), sh=4)


def frozen_lamp(seed=5):
    """The Rime Light's great lens, white with frost: the kit's clear lens (ts_tower.great_lamp) with
    every prism furred over, frost thickest on the upper rings, rime on the brass cage."""
    pc = TT.great_lamp('clear', seed)
    arr = np.array(pc.cv.px)
    h = arr.shape[0]
    solid = (arr != 0) & (arr % 16 != 1)
    ys = np.arange(h)[:, None] * np.ones_like(arr)
    # (ch5-6 field art r1: per-pixel random frost read as TV static) frost in a few soft clusters,
    # thickest at the crown and down the west side, with clear facets between that still catch light
    w = arr.shape[1]
    xs = np.ones((h, 1)) * np.arange(w)[None, :]
    cl = [(w * 0.35, h * 0.12, w * 0.32, h * 0.14), (w * 0.22, h * 0.36, w * 0.18, h * 0.16),
          (w * 0.7, h * 0.3, w * 0.16, h * 0.1)]
    fz = np.zeros(arr.shape)
    for (cx, cy, rx, ry) in cl:
        fz = np.maximum(fz, 1 - ((xs - cx) / rx) ** 2 - ((ys - cy) / ry) ** 2)
    bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[
        ys.astype(int) % 4, xs.astype(int) % 4] / 16.0
    lens = solid & (ys < 0.62 * h)
    arr[lens & (fz > 0.75) & (bay < 0.75)] = SNOW[2]
    arr[lens & (fz > 0.15) & (fz <= 0.75) & (bay < fz * 0.9)] = SNOW[1]
    for (fx, fy) in ((0.55, 0.22), (0.45, 0.48), (0.62, 0.5)):       # lit facets, clear of frost
        x0, y0 = int(w * fx), int(h * fy)
        for dy in range(3):
            for dx in range(3 - dy):
                if lens[y0 + dy, x0 + dx]:
                    arr[y0 + dy, x0 + dx] = ICE[2]
    pc.cv.px = arr.tolist()
    return pc


def dais_frozen(r=20):
    """The Rime Light's lamp dais, rimed over: a ring of brass under frost."""
    c = TT.dais_decal(r)
    arr = np.array(c.px)
    rng = random.Random(7)
    mask = arr != 0
    frost = (np.random.RandomState(3).rand(*arr.shape) < 0.3) & mask
    arr[frost] = SNOW[2]
    return _np_canvas(arr)


# ---------------------------------------------------------------------------
# towers r1 (style S3): the Rime Light's own architecture. The interiors were the fort's brick and
# flags in blue; now the walls are frost-glazed granite under a snow cap with icicles hanging from
# the coping and rime feathers at the foot, and the floors are big granite flags half glazed with ice.
def rimeflags_tex(seed):
    """(art r3: the Voronoi flags read as the Skerry's hex cobble) big rectangular granite flags,
    32 px period: two courses 16 px deep, flags 10-22 px long and staggered, close frost-grey tones lit
    on the upper left, rime white packed in some joints and a hair frost crack across a few flags."""
    r = random.Random(seed)
    FLAG = TF.FLAG
    c = Canvas(32, 32)
    for row in range(2):
        y0 = row * 16
        x = r.randrange(0, 8) + row * 9
        cuts = []
        while len(cuts) < 3:
            cuts.append(x % 32)
            x += r.randrange(10, 16)
        cuts = sorted(set(cuts))
        for k, cx in enumerate(cuts):
            nx = cuts[(k + 1) % len(cuts)] + (32 if k + 1 == len(cuts) else 0)
            t = r.choice((0, 1, 1, 1))
            crack = r.random() < 0.45
            cy = r.randrange(4, 12); slope = r.choice((-1, 1)) * r.uniform(0.15, 0.4)
            for xx in range(cx, nx):
                for yy in range(y0, y0 + 16):
                    X_ = xx % 32
                    if xx == cx or yy == y0:
                        c.set(X_, yy, SNOW[0] if r.random() < 0.18 else P(1, 2))
                    elif xx == cx + 1 or yy == y0 + 1:
                        c.set(X_, yy, FLAG[t + 1])
                    else:
                        c.set(X_, yy, FLAG[t])
                if crack and cx + 2 < xx < nx - 2:
                    yc = int(y0 + cy + (xx - cx) * slope)
                    if y0 + 2 < yc < y0 + 15:
                        c.set(xx % 32, yc, SNOW[0] if (xx % 3) else P(1, 2))
    return c


def glaze_tex(seed):
    """A sheet of clear ice over the flags (meltwater frozen again): ice blue, the flags' joints a
    shade darker beneath it, a few glints."""
    base = rimeflags_tex(seed)
    r = random.Random(seed + 1)
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            v = base.px[y][x]
            c.set(x, y, P(1, 13) if v == P(1, 2) and (x + y) % 2 else ICE[0])
    for _ in range(2):
        c.set(r.randrange(16), r.randrange(16), ICE[2])
    return c


TF.FLOORS['glaze'] = glaze_tex
TF.FLOORS['rimeflags'] = rimeflags_tex


def icewall_strip(w, seed, fh):
    """Frost-glazed granite: a snow cap on the coping with icicles hanging from it, ashlar under a
    film of ice (navy-painted course showing through), rime feathers growing up from the foot."""
    P_ = 64
    r = random.Random(seed + 17)
    c = TF._Wrap(P_, fh)
    RIME = TF.WMOSS                                   # [rime blue-white, snow white] in this dressing
    for x in range(P_):
        bump = 1 if (x * 7 + seed) % 11 < 4 else 0
        c.set(x, 0, RIME[1]); c.set(x, 1, RIME[1]); c.set(x, 2, RIME[0] if not bump else RIME[1])
        c.set(x, 3, TF.W_OUT if not bump else RIME[0])
    # ashlar: courses of 7 px, block lengths 10-16, each block a tone, glazed (rime streak) on top
    y = 4
    row = 0
    while y < fh - 1:
        hgt = 7 if y + 7 < fh - 1 else fh - 1 - y
        x = r.randrange(8)
        end = x + P_
        while x < end:
            bw = r.choice((10, 12, 14, 16))
            if end - x - bw < 8:
                bw = end - x
            navy = row == 1
            t = r.choice((2, 3, 3, 4))
            for xx in range(x, x + bw):
                for yy in range(y, min(fh - 1, y + hgt)):
                    if xx == x or yy == y:
                        col = TF.GRAN[1]
                    elif navy:
                        col = TF.BRICK[2] if yy > y + 1 else TF.BRICK[4]
                    else:
                        col = TF.GRAN[t + 1] if yy == y + 1 or xx == x + 1 else TF.GRAN[t]
                    c.set(xx, yy, col)
            x += bw
        y += hgt
        row += 1
    # icicles from the coping: clusters, 2-11 px, lit on the left
    x = r.randrange(5)
    while x < P_:
        ln = r.choice((2, 3, 4, 6, 8, 11))
        for k in range(ln):
            wdt = 2 if k < ln * 0.5 else 1
            c.set(x, 4 + k, RIME[1] if k < ln - 1 else RIME[0])
            if wdt == 2:
                c.set(x + 1, 4 + k, RIME[0])
        x += r.choice((2, 3, 3, 5, 7))
    # rime feathers at the foot and the film of ice
    for x in range(P_):
        h_ = r.choice((0, 0, 1, 2, 3, 4))
        for k in range(h_):
            c.set(x + (k % 2), fh - 2 - k, RIME[0] if k else RIME[1])
        c.set(x, fh - 1, TF.W_OUT)
    out = Canvas(w, fh)
    for yy in range(fh):
        for xx in range(w):
            out.px[yy][xx] = c.px[yy][xx % P_] or TF.GRAN[3]
    return out


TT.WALLS['icewall'] = icewall_strip


def rooms():
    import fort_dress as D
    R = {}
    # ==== the isle: a granite knuckle in the frozen sea, the tower's round foot at the north,
    # the keeper's station house set against it, the landing on the south shore ====
    tower = [('ell', C(18), C(8), C(6), C(4.6))]
    house = [('rrect', C(5), C(9), C(12.5), C(13.5), 8)]
    cut = tower + house
    R['rime_isle'] = dict(
        w=36, h=34, seed=131, kind='sand', wall='brick', mass='sea', void_mass='sea', fh=48,
        floor=[('poly', TT.smooth_outline([(2, 15), (3.4, 11.6), (6, 9.6), (9.4, 8.6), (12, 7.4), (24, 7.2),
                                           (27.4, 8.6), (30.6, 10.2), (33, 13.4), (33.6, 17), (32.6, 21.4),
                                           (31.4, 25), (28.6, 28.4), (25, 31), (25, 34.5), (16, 34.5), (16, 31),
                                           (11, 30.2), (7, 27.6), (4.4, 24), (2.6, 20)], 132, wob=3.0))],
        cut=cut, face_in=cut, drop=(12, 'rock'), coast=True,
        mass_zones=[(sh, 'roof') for sh in cut],
        zones=[(('path', [(C(18), C(12.6)), (C(18.5), C(18)), (C(20), C(26)), (C(20.5), C(34))], C(2.6)), 'flags', 133)],
        features=[(C(17), 'gate', C(12.6)), (C(14), 'slit', C(12.2)), (C(22), 'slit', C(12.2)),
                  (C(8), 'door', C(13.5)), (C(10.5), 'window', C(13.5))],
        doors=[(17, 12), (18, 12), (8, 13)],
        # (the small stores are props now, ch6.py rime(): their tiles pay for the shaft)
        dress=[(C(27), C(15) - 58, D.mast(2, 60)), (C(4) + 6, C(16) + 6, D.barrel(7, lying=True))],
        # the Rime Light's shaft rising out of the map (the flat drum top read as a pit)
        decals=[TT.tower_shaft(C(18), C(8), C(6) + 2, C(4.6) + 2, 48, bands=False, windows=((-26, 56), (22, 36)), style='rime')],
    )
    # ==== floor 1: the store and the stove; an ice wall over the stair, two braziers to thaw it ====
    wall1 = (C(20), C(11) - 4, C(26), C(13) + 2)           # x0, y0, x1, y1 of the ice wall over the stair
    R['rime_1'] = dict(
        w=30, h=26, seed=136, kind='flags', wall='brick',
        floor=[('ell', C(15), C(17.5), C(13.5), C(7.5)), ('rect', C(14), C(24), C(16), C(26)),
               ('rect', C(21), C(9), C(25), C(13))],
        features=[(C(4), 'window_moon'), (C(9), 'slit'), (C(14), 'banner'), (C(17), 'slit'), (C(22), 'arch', C(11))],
        decals=[(wall1[0], wall1[1], ice_wall_decal(wall1[2] - wall1[0], wall1[3] - wall1[1], 1))],
        block=[wall1],
        dress=[(C(4) + 4, C(14) + 6, D.tarp_stack(11)), (C(6) + 8, C(15) + 6, D.oil_cask(12)),
               (C(7) + 10, C(16) + 4, D.oil_cask(13)), (C(4) + 4, C(18) + 6, D.crate(20, 20, seed=14)),
               (C(9) + 2, C(20) + 4, D.sacks(15, n=3)), (C(24) + 6, C(19) + 6, D.barrel(16, lying=True)),
               (C(25) + 2, C(17) + 6, D.crate(18, 18, seed=17))],
        doors=[(22, 10), (23, 10)],
        alts=[('thaw', dict(decals=[(wall1[0], wall1[1], thaw_decal(wall1[2] - wall1[0], wall1[3] - wall1[1], 2))]),
               [(x, y) for x in range(20, 26) for y in (10, 11, 12, 13)], 'walk')],
    )
    # ==== floor 2: the keeper's rooms (Liss's coat on its stand, her bunk, the log desk);
    # the stair up is sealed with ice (the seal opens for a keeper's lamp: Mira goes on alone) ====
    seal = (C(20), C(9) - 4, C(25), C(11) + 4)
    R['rime_2'] = dict(
        w=28, h=24, seed=138, kind='flags', wall='brick',
        # (art r3: one non-oval room per tower) the keeper's study is a squared room with rounded corners
        floor=[('rrect', C(1.5), C(9.5), C(26.5), C(22.5), 40), ('rect', C(4), C(18), C(6), C(24)),
               ('rect', C(21), C(9), C(24), C(11))],
        features=[(C(21), 'arch', C(11)), (C(6), 'window_moon'), (C(10), 'banner'), (C(14), 'window_moon'),
                  (C(17), 'rack')],
        decals=[(seal[0], seal[1], seal_decal(seal[2] - seal[0], seal[3] - seal[1], 3))],
        block=[seal],
        inlays=[('puddle', C(9), C(19), 14, 5)],
        dress=[(C(7) - 2, C(12) - 28 - 22, D.stove(21, pipe=22)),
               (C(10) + 2, C(18) + 2, D.bunk(23, blanket=TF.RED[0:2], kind='made', things=[('book', 6, 22, TF.NAVY[1])])),
               (C(13) + 6, C(11) + 4, D.desk(34, 18, seed=24, things=[('openbook', 3, 2), ('ink', 16, 4), ('lamp', 24, -2)])),
               (C(14) + 6, C(10) + 2, D.chair('s')), (C(19) + 2, C(12) + 4, D.coatstand(coat=TF.NAVY)),
               (C(17) + 6, C(18) + 6, D.sea_chest(25, w=22)), (C(22), C(17) + 4, D.footlocker(26))],
        doors=[(21, 10), (22, 10), (23, 10)],
        alts=[('open', dict(decals=[(seal[0], seal[1], seal_decal(seal[2] - seal[0], seal[3] - seal[1], 3, open_=True))]),
               [(x, y) for x in range(20, 25) for y in (9, 10, 11)], 'walk')],
    )
    # ==== floor 3: the frozen gallery (Mira alone): the floor is one sheet of ice and a step on it
    # carries you until something stops you; eight ice pillars to stop against, the stair landing
    # (north-west) and the entry (south) are dry flags. The route (tools/emu/play_ch6_rime.py,
    # checked for dead ends by the bot): up, right, down, right, up, left, up, left, up, left. ====
    pillars = ((5, 12), (6, 17), (7, 11), (14, 18), (14, 19), (15, 19), (19, 13), (20, 16))
    gallery = dict(
        w=26, h=24, seed=140, kind='flags', wall='brick',
        floor=[('ell', C(13), C(16), C(11.5), C(6.5)), ('rect', C(12), C(22), C(14), C(24)),
               ('rect', C(3), C(9), C(6), C(12))],
        features=[(C(4), 'arch', C(11)), (C(9), 'window_moon'), (C(13), 'window_moon'), (C(17), 'window_moon'),
                  (C(21), 'window_moon')],
        decals=[(C(x) - 1, C(y) - 16, ice_pillar(10 + i)) for i, (x, y) in enumerate(pillars)],
        block=[(C(x), C(y) - 2, C(x) + 16, C(y) + 14) for (x, y) in pillars],
        doors=[(4, 10), (5, 10)],
    )
    R['rime_3'] = gallery
    R['rime_3']['ice'] = [(x, y) for y in range(10, 21) for x in range(2, 24)
                          if (x, y) not in pillars and not (x <= 5 and y <= 11)]
    # ==== the mirror floor (Mira alone, between the keeper's rooms and the gallery): a long frozen
    # hall whose ice remembers the room as Liss kept it; the remembered runner is the safe way ====
    R['rime_glass'] = dict(
        w=24, h=24, seed=144, kind='flags', wall='brick',
        floor=[('rect', C(3), C(11), C(21), C(21)), ('rect', C(11), C(21), C(13), C(24)),
               ('rect', C(15), C(9), C(18), C(11))],
        features=[(C(15), 'arch', C(11)), (C(5), 'window_moon'), (C(9), 'banner'), (C(19.5), 'window_moon')],
        doors=[(15, 10), (16, 10), (17, 10)],
    )
    R['rime_glass']['ice'] = [c for c in GLASS_FLOOR if c not in GLASS_PATH]
    R['rime_glass']['glass'] = GLASS_PATH
    R['rime_glass']['panes'] = True
    R['rime_glass']['slick'] = False                      # thin, not slippery: a wrong step drops you back
    # ==== Interlude B: the Rime Shelf edge. The drained seabed runs up to the foot of the ice
    # shelf; the Tern lies hove to under it, her crew camped by a fire ====
    cliff, _foot = ice_cliff(C(32), C(6) + 10, 3)
    R['shelf_edge'] = dict(
        w=32, h=24, seed=150, kind='sand', wall='brick',
        floor=[('rect', 0, 0, C(32), C(24))],
        decals=[(0, 0, cliff)],
        block=[(0, 0, C(32), C(5) + 6)],
        inlays=[('puddle', C(5), C(15), 30, 8), ('puddle', C(8), C(19), 18, 5), ('puddle', C(27), C(21), 22, 6)],
        dress=[(C(22), C(10) - 2, sand_runner(1)),
               (C(7), C(8) - 6, tent(2)), (C(10) - 4, C(7), tent(3)),
               (C(4), C(10), D.sacks(155, n=3)), (C(18) + 4, C(8), D.crate(20, 20, seed=156)),
               (C(19) + 6, C(8) + 10, D.barrel(157, lying=True)), (C(5), C(12), D.oil_cask(158))],
    )
    # ==== the lamp room: the frozen dais, the keeper's chair, Liss's log ====
    R['rime_top'] = dict(
        w=22, h=24, seed=142, kind='flags', wall='brick',
        floor=[('ell', C(11), C(16), C(9.5), C(6.5)), ('rect', C(10), C(22), C(12), C(24))],
        features=[(C(4), 'window_moon'), (C(8), 'window_moon'), (C(13), 'window_moon'), (C(17), 'window_moon')],
        inlays=[('puddle', C(6), C(18), 12, 4), ('puddle', C(16), C(19), 10, 4)],
        dress=[(C(11) - 32, C(14.6) - 76, frozen_lamp(5)),
               (C(14) + 1, C(15) - 2, D.chair('n')),            # the keeper's chair: the Hoarfrost sits in it
               (C(15) + 6, C(11) + 4, D.desk(34, 18, seed=54, things=[('openbook', 3, 2), ('lamp', 24, -2)])),
               (C(16) + 6, C(10) + 2, D.chair('s')), (C(3) + 6, C(14) - 4, D.oil_cask(51)),
               (C(4) + 8, C(15), D.oil_cask(52)), (C(6) + 6, C(15) + 6, D.wick_spool())],
    )
    # towers r1 (style S3): the Rime's own walls and floors: frost-glazed granite under a snow cap and
    # icicles, big frost-grey flags, sheets of glaze where meltwater froze again
    for rn in ('rime_1', 'rime_2'):
        R[rn]['kind'] = 'rimeflags'
    for rn in ('rime_1', 'rime_2', 'rime_3'):
        R[rn]['wall'] = 'icewall'
    R['rime_1']['zones'] = list(R['rime_1'].get('zones', ())) + [
        (('ell', C(9), C(19), C(4.6), C(2.2)), 'glaze', 151, 0.5), (('ell', C(21), C(16.5), C(3.8), C(1.9)), 'glaze', 152, 0.52)]
    R['rime_2']['zones'] = list(R['rime_2'].get('zones', ())) + [
        (('ell', C(14), C(16), C(4.8), C(2.4)), 'glaze', 153, 0.5)]
    return R


ROOM_SETS = {
    'rime_out': ('rime_isle',),
    'rime_shelf': ('shelf_edge',),
    'rime_in': ('rime_1',),
    'rime_mid': ('rime_2',),
    'rime_glass': ('rime_glass',),
    'rime_hi': ('rime_3',),
    'rime_lamp': ('rime_top',),
}
PROPS = {'rime_out': {'crate', 'keg', 'crates'}, 'rime_shelf': {'brazier'}, 'rime_in': {'crate', 'keg', 'brazier'}, 'rime_mid': set(), 'rime_glass': set(), 'rime_hi': set(), 'rime_lamp': set()}


def build_rime(name, outdir=None):
    """Build one Rime Light tileset with the tower kit under this file's rooms and dressing."""
    saved = (TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells)
    saved2 = (TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'])
    TF.wall_strip = TT._wall_strip_z(saved2[0])
    TF.paint_room = TT._paint_room_z(saved2[1])
    TF.PALS = DRESS['rime']
    TF.DARK, TF.LIGHT = TF._shift_maps()
    specs = rooms()
    base_cells = saved[6]

    def room_cells(rn, spec):
        sp = {k: v for k, v in spec.items() if k not in ('alts', 'ice', 'glass', 'slick', 'panes')}
        rows, cells = base_cells(rn, sp)
        rows, cells = lay_ice(spec, rows, cells, rn)
        for nm, cv, attr in TT.paint_alts(rn, {k: v for k, v in spec.items() if k not in ('ice', 'glass', 'slick', 'panes')}):
            cells[nm] = (cv, attr)
        return rows, cells
    TF.rooms = lambda: specs
    TF.ROOM_SETS = ROOM_SETS
    TF.ROOMS_JSON = ROOMS_JSON
    TF.room_cells = room_cells
    TF.PROP_SETS[name] = PROPS.get(name, set())
    try:
        ts = TF.build_fort(name, outdir)
        if outdir:
            import json
            path = os.path.join(outdir, ROOMS_JSON)
            data = json.load(open(path))
            for rn in ROOM_SETS[name]:
                data[rn + ':alts'] = TT.ALTS.get(rn, {})
            json.dump(data, open(path, 'w'), indent=0)
        return ts
    finally:
        TF.PALS, TF.DARK, TF.LIGHT, TF.rooms, TF.ROOM_SETS, TF.ROOMS_JSON, TF.room_cells = saved
        TF.wall_strip, TF.paint_room, TF.mass_tex, TF.MASSES['void'] = saved2
