#!/usr/bin/env python3
"""Chapter 2 maps: the Dry Flats, Port Gallow and its interiors, the Halvard.

Run: python3 tools/maps/ch2.py   (writes assets/maps/*.map; build.py runs it)
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map, pic, door_of, tileset_data, slope_run, bank_cols, river, ROOT  # noqa: E402
from ch1 import interior, window_light  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'))
from pixel import value_noise  # noqa: E402

MUDS = ('mud', 'mud_b', 'mud_c', 'mud_flat') + tuple(f'mud{v}{qx}{qy}' for v in range(4) for qx in range(2)
                                                     for qy in range(2) if (v, qx, qy) != (0, 0, 0))


def mud_pattern(m, seed=5):
    """Lay the seabed ground: one 64-px tileable mud texture (its crack
    network joins across cells) laid continuously in 4x4-cell blocks
    (ts_seabed.mud64_tex). `seed` shifts the block origin per map. Call last,
    after everything else is placed."""
    ox, oy = seed % 4, (seed // 4) % 4
    for y in range(m.h):
        for x in range(m.w):
            if m.get(x, y) in MUDS:
                bx, by = (x + ox) % 4, (y + oy) % 4
                v, qx, qy = (by // 2) * 2 + bx // 2, bx % 2, by % 2
                m.set(x, y, 'mud' if (v, qx, qy) == (0, 0, 0) else f'mud{v}{qx}{qy}')


def even(v):
    return v & ~1


def al4(v):
    """Round to the 4-cell grid of the 64-px mud block (mud_pattern seed 0),
    so a stamp's painted ground continues the crack network."""
    return (v + 2) & ~3

# where the flats connect to other maps (used by ch2 maps and scripts)
FLATS_FROM_CAVE = (9, 14)          # below Gull Cave's mouth
FLATS_FROM_GALLOW = (62, 12)       # below the quay steps
FLATS_FROM_WRECK = (38, 50)        # below the Halvard's breach
WEST_DY = 1                        # the Hollow's west arm sits this many rows below the east one
MAWLINE_Y = 30                     # row of the Varrin stepping stones
MAWLINE_X = (70, 71, 72, 73)


def mud_field(m, seed):
    rnd = random.Random(seed)
    nz = value_noise(m.w, m.h, 6, seed=seed, wrap=False)
    for y in range(m.h):
        for x in range(m.w):
            v = nz[y][x]
            t = 'mud_flat' if v < 0.42 else 'mud' if v < 0.62 else 'mud_b' if v < 0.78 else 'mud_c'
            if rnd.random() < 0.04:
                t = rnd.choice(MUDS)
            m.set(x, y, t)


def mass(m, rnd, x, y, w, h, t, ragged=1, keep=None):
    """Rectangle of terrain t with a ragged outline (cells in keep are left alone)."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if keep and m.get(xx, yy) in keep:
                continue
            edge = min(xx - x, x + w - 1 - xx, yy - y, y + h - 1 - yy)
            if edge >= ragged or rnd.random() < 0.55:
                m.set(xx, yy, t)


def shape(m, t, field, nz, amp=0.35, keep=()):
    """Set t where field(x, y) + noise wobble < 1 (organic coastlines)."""
    for y in range(m.h):
        for x in range(m.w):
            if m.get(x, y) not in keep and field(x, y) + amp * (nz[y][x] - 0.5) < 1:
                m.set(x, y, t)


def tidy(m, t, passes=3, fill=MUDS):
    """Remove one-cell spurs and slivers of t (cliff faces need two rows) and
    fill one-cell notches, so coastlines read as rock rather than crenels."""
    for _ in range(passes):
        for y in range(m.h):
            for x in range(m.w):
                n = sum(m.get(x + dx, y + dy) == t for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if m.get(x, y) == t:
                    vert = m.get(x, y - 1) == t or m.get(x, y + 1) == t or y in (0, m.h - 1)
                    if n < 2 or not vert:
                        m.set(x, y, fill[0])
                elif n >= 3 and m.get(x, y) in fill:
                    m.set(x, y, t)


def blob(m, rnd, cx, cy, rx, ry, t, on=MUDS, wob=0.25):
    for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
        for xx in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
            if d < 1 + wob * (rnd.random() - 0.5) and m.get(xx, yy) in on:
                m.set(xx, yy, t)


def scatter(m, rnd, tiles, n, x, y, w, h, on=MUDS, clear=1):
    """Place props on mud, keeping a free cell around each (so paths stay open)."""
    placed = 0
    for _ in range(n * 20):
        if placed >= n:
            break
        xx, yy = rnd.randrange(x, x + w), rnd.randrange(y, y + h)
        if all(m.get(xx + dx, yy + dy) in on + ('wet', 'salt')
               for dx in range(-clear, clear + 1) for dy in range(-clear, clear + 1)):
            m.set(xx, yy, rnd.choice(tiles))
            placed += 1


# Shape variants of the painted stamps without new tiles or metatiles (art-r9):
# a variant re-lays the stamp's own cells with columns / rows repeated or left
# out ('salt_a:long' = salt_a with its middle column three times). Cut through
# the middle, where the outline runs nearly straight, so the seams don't show.
SPLICE = {
    'salt_a': {'small': ([0, 1, 2, 4, 5, 6], [0, 1, 3, 4]), 'long': ([0, 1, 2, 3, 3, 3, 4, 5, 6], None),
               'tall': ([0, 1, 3, 5, 6], [0, 1, 2, 2, 3, 4])},
    'pond_c': {'small': ([0, 1, 3], [0, 2]), 'long': ([0, 1, 1, 2, 2, 3], None), 'tall': (None, [0, 1, 1, 2]),
               'big': ([0, 1, 1, 2, 2, 3], [0, 1, 1, 2]), 'wide': ([0, 1, 1, 1, 2, 2, 3], [0, 1, 1, 2])},
    'islet_b': {'wide': ([0, 1, 2, 2, 3, 4], None)},
    'islet_c': {'wide': ([0, 1, 2, 3, 3, 4, 5], None), 'narrow': ([0, 1, 4, 5], None)},
}


def stamp(m, nm, x, y, hf=False, vf=False, on=None, check=True):
    """Stamp picture nm centred near (x, y) on the 4-cell grid (so its painted
    ground continues the crack network), mirrored left-right (hf, mapc '~h')
    and/or upside down (vf, ts_seabed '~v' copies), all without new tiles. Its
    plain-ground cells are left out, so frames can overlap and the mud around
    a mirrored stamp stays the dry crack network. Returns False (placing
    nothing) when a painted cell would land on anything but open mud.
    nm may name a shape variant, 'stamp:variant' (SPLICE)."""
    d = tileset_data('seabed')
    mt = d['metatiles']
    nm, _, var = nm.partition(':')
    w, h = d['pictures'][nm]
    cols, rows = SPLICE[nm][var] if var else (None, None)
    cols, rows = cols or list(range(w)), rows or list(range(h))
    w, h = len(cols), len(rows)
    plain = {tuple(mt[n][0]) for n in mt if n.startswith('mud') and not n.startswith('mud_')}
    if hf or vf or var:     # a mirrored or spliced stamp's ground can't line up anyway: place it by the cell
        px, py = x - w // 2, y - h // 2
    else:
        px, py = al4(x - w // 2), al4(y - h // 2)
    cells = []
    for j, sj in enumerate(rows):
        for i, si in enumerate(cols):
            src = f'{nm}_{si}_{sj}'
            if tuple(mt[src][0]) in plain and not any(mt[src][1]):
                continue
            cells.append((px + (w - 1 - i if hf else i), py + (h - 1 - j if vf else j),
                          src + ('~v' if vf else '') + ('~h' if hf else '')))
    if check and not all(m.get(cx, cy) in (on or MUDS) for cx, cy, _ in cells):
        return False
    for cx, cy, c in cells:
        m.set(cx, cy, c)
    return True


def stamp_near(m, nm, x, y, hf=False, vf=False, reach=4):
    """stamp() at the nearest spot to (x, y) where it fits (mirrored stamps move
    by single cells, so they can nestle against a neighbour). Returns success."""
    step = 1 if (hf or vf or ':' in nm) else 4
    for (dx, dy) in sorted(((step * i, step * j) for i in range(-reach, reach + 1) for j in range(-reach, reach + 1)),
                           key=lambda p: math.hypot(*p)):
        if stamp(m, nm, x + dx, y + dy, hf, vf):
            return True
    return False


def hollow_caps(m):
    """The Hollow ring east wall's painted end caps (ts_seabed.HOLLOW_CAPS,
    art-r9): check the cells are the ones the caps were painted over, then set
    the cap cells."""
    from ts_seabed import HOLLOW_CAPS
    mt = tileset_data('seabed')['metatiles']
    def flip(n):
        return n[:-2] if n.endswith('~h') else n if n in ('mud', 'isle') else n + '~h'
    # the west wall is the east wall mirrored (x -> 77 - x, the same runs), so
    # its ends take the same caps flipped: no tiles
    for side in ('e', 'w'):
        for tag, sp in HOLLOW_CAPS.items():
            for cy, row in enumerate(sp['cells']):
                for cx, want in enumerate(row):
                    x, y = sp['x0'] + cx, sp['y0'] + cy
                    if want is None:
                        continue
                    if side == 'w':
                        x, y, want = 77 - x, y + WEST_DY, flip(want)
                    have = m.get(x, y)
                    ok = have in MUDS or have.startswith('mud') if want == 'mud' else have == want
                    assert ok, f'hollow cap {tag}/{side}: ({x},{y}) is {have}, painted over {want}: update HOLLOW_CAPS'
                    nm = f'isle_s2cap{tag}_{cx}_{cy}'
                    if nm in mt:
                        m.set(x, y, nm + ('~h' if side == 'w' else ''))


def damp_patches(m, spots):
    """The Flats' second mud tone (art-r4 F7): still-wet mud, the crack network
    a shade darker (ts_seabed DAMP_STAMPS), gathered by the last water. spots:
    (stamp, x, y, upside down) wishes; each goes to the nearest place on the 4-cell grid
    (so its cracks continue the dry ones) where it covers only open mud and
    keeps clear of the other patches."""
    for nm, x, y, vf in spots:
        stamp_near(m, nm, x, y, False, bool(vf), reach=3 if vf else 2)


def slope_faces(m, rows, mirror=False):
    """Slanted cliff faces at 2:1 and 1:2 (ts_seabed.isle_slope) along a coast
    whose edge is authored per row. rows: {y: (edge, kind, phase)}: kind 's2'
    (the edge moves 2 cells per row) or 's1' (1 cell per 2 rows; phase = 0 or 1
    for the first or second row of a pair). Not mirrored: plateau at x < edge
    (edge = first floor cell), the wall running down-left. mirror=True: plateau
    at x >= edge (edge = first plateau cell), the wall running down-right
    (pieces mirrored with '~h'). Pieces only replace plateau cells (and the one
    floor cell at the foot), so a thin plateau keeps its own edge.
    The lip of a slanted face sits ~2.5 cells inside the row's edge, so where
    a run starts below a wider row (a shelf), the run's face is carried one
    row up (the row above gets the next pieces up the slope) and the shelf is
    dropped one row so its classic straight face (mapc.apply_faces) meets the
    slant at the same height: a south face turning the corner into the slant.
    Plain plateau right above a piece becomes 'isle_b' (mapc would hang a
    face on 'isle')."""
    PLAT = ('isle', 'isle_b')

    def X(e, dx):
        return (e - 1 - dx) if mirror else (e + dx)

    def kof(kind, dx, ph):                  # piece for offset dx from the row's edge
        k = dx + 6 if kind == 's2' else 2 * dx + ph + 6
        return k if 0 <= k <= 6 else None

    pieces = {}
    for y, (e, kind, ph) in rows.items():
        for dx in range(-6, 1):
            k = kof(kind, dx, ph)
            if k is None:
                continue
            x = X(e, dx)
            cur = m.get(x, y)
            if cur is None or (k < 6 and cur not in PLAT) or (k == 6 and cur not in MUDS):
                continue
            pieces[(x, y)] = f'isle_{kind}f{k}'
    def opentop(kind, k):                   # does piece k's top row show face?
        d = k - 6
        return sum(1 for i in range(16) if (8 * d + i / 2 + 20 if kind == 's2' else 16 * d + 2 * i + 24) >= 0) >= 4

    shelf = []
    for y, (e, kind, ph) in rows.items():
        if y - 1 in rows:
            continue                        # not the first row of a run
        n = 0                               # how far the row above reaches past this edge
        while n < 8 and m.get(X(e, n), y - 1) in PLAT:
            n += 1
        n2 = 0                              # ... and the row above that
        while n2 < 8 and m.get(X(e, n2), y - 2) in PLAT:
            n2 += 1
        if n2 < n:
            pass                            # a ledge with open floor above: shelf
        else:
            n = min(n, 1)                   # plateau above: the face tapers up into it
        if n >= 2:
            # a shelf: it drops a row, so its straight face meets the slant
            for dx in range(n):
                x = X(e, dx)
                pieces.pop((x, y), None)
                shelf.append((x, y))
        # the run's face carried up the slope onto the plateau until its
        # pieces are plain turf at the top (beside a shelf: one row)
        n0 = max(n, 1)
        for r in range(1, 2 if n >= 2 else 5):
            reach = 0                       # only up through rows at least as wide
            while reach < n0 and m.get(X(e, reach), y - r) in PLAT:
                reach += 1
            if reach < n0:
                break
            voff, vph = (2 * r, 0) if kind == 's2' else ((r + 1) // 2, r % 2)
            more = False
            for dx in range(-6, 0 if n >= 2 else 8):
                k = kof(kind, dx - voff, vph)
                x = X(e, dx)
                if k is not None and k < 6 and m.get(x, y - r) in PLAT and (x, y - r) not in pieces:
                    pieces[(x, y - r)] = f'isle_{kind}f{k}'
                    more = more or opentop(kind, k)
            if not more:
                break
    # the run's face carried down past its last row onto the floor: the lip
    # sits inside the edge, so the face hangs on below it (coast_rows pulls
    # the coast back under the lip after a run)
    for y, (e, kind, ph) in rows.items():
        if y + 1 in rows:
            continue                        # not the last row of a run
        for r in (1, 2):
            if kind == 's2':
                voff, vph = -2 * r, 0
            else:
                vph = (ph + r) % 2
                voff = -((ph + r) // 2)
            for dx in range(-6, 1):
                k = kof(kind, dx - voff, vph)
                x = X(e, dx)
                if k is not None and k >= 2 and m.get(x, y + r) in MUDS and (x, y + r) not in pieces:
                    pieces[(x, y + r)] = f'isle_{kind}f{k}'
    for (x, y) in shelf:
        m.set(x, y, 'isle')
    for (x, y), nm in pieces.items():
        m.set(x, y, nm + ('~h' if mirror else ''))
    for (x, y) in pieces:
        if m.get(x, y - 1) == 'isle' and (x, y - 1) not in pieces:
            m.set(x, y - 1, 'isle_b')


def rim_slopes(m, rows, mirror=False):
    """Lip-only plateau edges where a coast widens down-right (plateau at
    x < edge): 1:2 ('r1', the edge one cell further every two rows) and 2:1
    ('r2', two cells per row) with the isle's own rim cells
    (ts_seabed: slope_pieces 'isle_s1c/d', 'isle_s2a/b'), so the run doesn't
    show the auto-tiler's 45-degree steps. rows: {y: (edge, kind, phase)}.
    mirror=True: plateau at x >= edge, widening down-left (cells mirrored)."""
    for y, (e, kind, ph) in rows.items():
        cells = [(-1, 'isle_s1' + 'cd'[ph])] if kind == 'r1' else [(-2, 'isle_s2a'), (-1, 'isle_s2b')]
        for dx, nm in cells:
            x = (e - 1 - dx) if mirror else (e + dx)
            if m.get(x, y) in ('isle', 'isle_b'):
                m.set(x, y, nm + ('~h' if mirror else ''))


def coast_rows(start, runs, lo=2, hi=12):
    """Edge column per row for a coast authored as runs: (kind, rows) with kind
    'dl' / 'dr' (45 degrees, edge -1 / +1 per row), 'dl2' / 'dr2' (2:1, -2 / +2),
    'dl12' / 'dr12' (1:2, -1 / +1 every second row), 'v' (straight), or
    ('bay', n): the edge jumps back n cells. Returns [(edge, slope tag)] per
    row; the tag is ('s2', 0) or ('s1', phase) on rows whose wall shows a face
    (slope_faces), ('r2', 0) or ('r1', phase) on rows widening down-right
    (rim_slopes)."""
    out, e = [], start
    LIP = {'dl2': (5, 1), 'dl12': (2, 2)}  # after a slanted run: cells back, rows held
    for kind, n in runs:
        if kind == 'bay':
            e = max(lo, min(hi, e - n))
            out.append((e, None))
            continue
        for i in range(n):
            tag = None
            if kind == 'dl':
                e -= 1
            elif kind == 'dr':
                e += 1
            elif kind == 'dl2':
                e -= 2
                tag = ('s2', 0)
            elif kind == 'dr2':
                e += 2
                tag = ('r2', 0)
            elif kind in ('dl12', 'dr12'):
                if i % 2 == 0:
                    e += -1 if kind == 'dl12' else 1
                tag = ('s1', i % 2) if kind == 'dl12' else ('r1', i % 2)
            e = max(lo, min(hi, e))
            out.append((e, tag))
        if kind in LIP:                     # the coast steps back under the face's lip
            back, held = LIP[kind]
            e = max(lo, e - back)
            out += [(e, None)] * held
    return out


def flats():
    rnd = random.Random(21)
    m = Map('flats', 'seabed', 80, 56, 'mud', music='SONG_FLATS', encounters='flats',
            title='The Dry Flats', flags='clouds')
    mud_field(m, 3)

    nz = value_noise(m.w, m.h, 5, seed=8, wrap=False)
    nz2 = value_noise(m.w, m.h, 3, seed=19, wrap=False)
    cx, cy = FLATS_FROM_CAVE
    gx, gy = FLATS_FROM_GALLOW
    wx, wy = FLATS_FROM_WRECK

    # ---- Brindle's cliff (north-west) and the reef wall down the west edge ----
    shape(m, 'isle', lambda x, y: min(((x + 2) / 19) ** 2 + ((y + 4) / 15) ** 2,
                                      (x / (6.5 + 1.5 * nz2[y][0])) ** 2), nz, 0.5)
    # ---- Port Gallow's island (north-east) ----
    shape(m, 'isle', lambda x, y: ((x - 82) / 30) ** 2 + ((y + 6) / 18) ** 2, nz, 0.5)
    # ---- Wreck Hollow (south): a ring of reef around the Halvard ----
    # its outer edge authored like the west coast (art-r4 F3): a straight north
    # rim, then 2:1 and 1:2 runs widening down to straight sides, drawn with
    # the isle's rim cells (rim_slopes) instead of the auto-tiler's 45-degree steps
    ring_w = coast_rows(44, [('v', 1), ('dr2', 5), ('dr12', 4), ('dr12', 4), ('v', 8)], lo=0, hi=78)  # mirrored: x = 78 - e
    ring_e = coast_rows(44, [('v', 1), ('dr2', 6), ('dr12', 4), ('v', 11)], lo=0, hi=78)
    ring_rim_w, ring_rim_e = {}, {}
    # the west arm sits one row lower than the east one (WEST_DY, art-r11):
    # the walls are mirror images, so they share the painted caps, but the
    # funnel no longer reads as an exact mirror
    def rw(y):
        return ring_w[min(max(y - 34 - WEST_DY, 0), len(ring_w) - 1)]
    for y in range(34, 56):
        (ew, tw), (ee, te) = rw(y), ring_e[y - 34]
        if y < 34 + WEST_DY:
            ew, tw = 39, None                                # (no west arm yet: x from 39)
        for x in range(78 - ew, ee):
            m.set(x, y, 'isle')
        if tw:
            ring_rim_w[y] = (78 - ew, tw[0], tw[1])
        if te:
            ring_rim_e[y] = (ee, te[0], te[1])
    shape(m, 'mud_flat', lambda x, y: ((x - 39) / 12) ** 2 + ((y - 50) / 11.5) ** 2, nz2, 0.4)
    m.rect(36, 32, 6, 10, 'mud_flat')                    # the gap in the north rim
    tidy(m, 'isle')
    # the hollow's inner walls: a funnel opening south from the gap. Each wall
    # bends once (art-r4 F3): the west one drops at 1:2 then 2:1, the east one
    # (mirrored) at 2:1 then 1:2, with the west coast's full-height slanted
    # faces (slope_faces) and a short straight jog at the bend; below the
    # bends the walls run straight down to the map edge
    west = coast_rows(36, [('dl2', 2)], lo=20, hi=40)
    east = coast_rows(36, [('dl2', 2)], lo=20, hi=40)                 # mirrored about x = 39
    wslope, eslope = {}, {}
    for y in range(36, 56):
        i = y - 38
        iw = i - WEST_DY
        wl, wt = west[min(max(iw, 0), len(west) - 1)] if iw >= 0 else (36, None)
        em, et = east[min(max(i, 0), len(east) - 1)] if i >= 0 else (36, None)
        wr = 78 - em                                     # first plateau cell east
        for x in range(wl - 8, wr + 8):
            cur = m.get(x, y)
            if wl <= x < wr:
                if cur == 'isle':
                    m.set(x, y, 'mud_flat')
            elif cur == 'mud_flat' and 78 - rw(y)[0] <= x < ring_e[y - 34][0]:
                m.set(x, y, 'isle')                      # inside the ring's outer edge only
        if 0 <= iw < len(west) and wt:
            wslope[y] = (wl, wt[0], wt[1])
        if 0 <= i < len(east) and et:
            eslope[y] = (wr, et[0], et[1])
    slope_faces(m, wslope)
    slope_faces(m, eslope, mirror=True)
    # end caps (art-r9): the ring's grass doesn't start as a square block at
    # the gap: the 2:1 rim starts one row higher, so the cap comes to a point;
    # and where the east face meets the plateau's straight west side, a short
    # 1:2 run (a narrower face, east wall in coast_rows) rounds the corner
    # instead of a vertical seam
    ring_rim_e[34] = (ring_e[0][0], 'r2', 0)
    ring_rim_w[34 + WEST_DY] = (78 - ring_w[0][0], 'r2', 0)
    rim_slopes(m, ring_rim_e)
    rim_slopes(m, ring_rim_w, mirror=True)
    # the reef wall's east edge below the cave: one continuous coast that
    # zigzags between down-left runs (their slanted faces show, full height,
    # mapc.diagonal_faces) and down-right runs (seen from above: lip only),
    # with two short south-facing bays where the edge jumps back; run lengths
    # vary so no tooth repeats. After tidy(), which would trim the steps.
    # 45-degree, 2:1 and 1:2 runs (art-r4 F3): the 2:1 / 1:2 down-left walls
    # get their own slanted faces (slope_faces), the down-right runs show the
    # lip only; headlands where the coast turns get the rim's chamfer corners
    coast = coast_rows(9, [('v', 1), ('dl12', 4), ('dr12', 4), ('dr2', 1), ('v', 3), ('dl2', 1), ('dr12', 2),
                           ('dr2', 2), ('dr12', 2), ('v', 3), ('dl12', 6), ('dr2', 1), ('dr12', 2)], hi=13)
    slopes = {}
    for y in range(22, 56):
        e, tag = coast[min(y - 22, len(coast) - 1)]
        for x in range(0, 13):
            if x < e:
                m.set(x, y, 'isle')
            elif m.get(x, y) == 'isle':
                m.set(x, y, 'mud')
        if tag and y - 22 < len(coast):
            slopes[y] = (e, tag[0], tag[1])
    slope_faces(m, {y: v for y, v in slopes.items() if v[1][0] == 's'})
    rim_slopes(m, {y: v for y, v in slopes.items() if v[1][0] == 'r'})
    m.rect(cx - 2, 0, 5, cy, 'isle')                     # solid rock around the cave mouth
    m.set(cx, cy - 2, 'cave_mouth2'); m.set(cx, cy - 1, 'cave_mouth')
    m.rect(cx - 1, cy, 3, 2, 'mud_flat')
    # Port Gallow's south-west cliff: one long 45-degree wall running down to
    # the quay steps (its slanted face shows, mapc.diagonal_faces), then a
    # straight south face that the steps cut into; replaces the ellipse's
    # blocky stair of short faces (art-r3 F5)
    for x in range(44, 65):
        b = min(gy - 1, x - 49)                          # last plateau row in this column
        for y in range(0, gy + 2):
            if y <= b:
                m.set(x, y, 'isle')
            elif m.get(x, y) == 'isle':
                m.set(x, y, 'mud')
    m.rect(gx - 2, 0, 5, gy, 'isle')
    m.set(gx, gy - 2, 'steps2'); m.set(gx, gy - 1, 'steps')
    m.rect(gx - 1, gy, 3, 2, 'mud_flat')
    for x in (gx - 1, gx + 1):                          # mooring posts either side of the steps
        m.set(x, gy, 'post')
    pic(m, 'hulk', wx - 2, wy - 4)

    # ---- the Mawline: the last deep water, a trench from Gallow's island south ----
    # each bank its own polyline of straight runs and 1:2 drifts (mapkit.river),
    # so the channel widens into bays and narrows at points; both banks run
    # straight through the crossing row (MAWLINE_Y = 30: water 70-73)
    left = bank_cols([('v', 3), ('r', 2), ('v', 2), ('l', 3), ('v', 3), ('r', 1), ('v', 6), ('l', 2), ('v', 3),
                      ('r', 3), ('v', 2), ('l', 2), ('v', 6)], 8, 70)
    right = bank_cols([('v', 2), ('r', 3), ('v', 1), ('l', 2), ('v', 2), ('l', 1), ('v', 2), ('r', 1), ('v', 6),
                       ('r', 2), ('v', 2), ('l', 3), ('v', 1), ('r', 2), ('v', 2), ('l', 1), ('v', 6)], 8, 72)
    assert left[MAWLINE_Y] == (MAWLINE_X[0], None) and right[MAWLINE_Y] == (MAWLINE_X[-1], None)
    island = {(x, y) for y in range(8, 13) for x in range(60, 80) if m.get(x, y) == 'isle'}
    river(m, 'trench', left, right)
    for (x, y) in island:                                # Gallow's island keeps its rock above row 12
        m.set(x, y, 'isle')
    for x in range(MAWLINE_X[0] - 2, MAWLINE_X[-1] + 3):  # the crossing row: straight banks
        if m.get(x, MAWLINE_Y) == 'trench' and x not in MAWLINE_X:
            m.set(x, MAWLINE_Y, 'mud_flat')
        if x in MAWLINE_X:
            m.set(x, MAWLINE_Y, 'trench')
    # stones further down the trench: never reachable; the source for the crossing
    m.set(71, 52, 'stepstone'); m.set(72, 47, 'stepstone')
    m.set(MAWLINE_X[0] - 2, MAWLINE_Y - 1, 'mcairn')          # marks the crossing
    m.reach_open = [(x, MAWLINE_Y) for x in MAWLINE_X]          # opened by f_mawline
    # the strip between the hollow and the trench ran off the bottom edge as open mud, so the edge felt like an
    # invisible wall (playtest p04, 63,55): a low reef shelf closes it, seen from above with its lip
    for x in range(48, 72):
        for y in (54, 55):
            if str(m.get(x, y)).startswith('mud'):
                m.set(x, y, 'isle')
    # ---- tide pools, salt pans, wet sand ----
    # ---- painted stamps: rock islets and tide pools (tools/art/stamps.py) ----
    # islet_b and islet_c stand twice each: one of each pair is mirrored (tilemap flip bit, no tiles,
    # art-r5 D3); its plain-ground border cells go back to mud so the crack network still continues
    mt = tileset_data('seabed')['metatiles']
    plain = {tuple(map(tuple, [mt[n][0]])) for n in mt if n.startswith('mud') and not n.startswith('mud_')}
    # islets stand in three outlines each way: a variant (SPLICE) re-lays the
    # islet's own columns, wider or narrower, so no two caps match (art-r9)
    for nm, (x, y), flip in (('islet_c:wide', (24, 24), False), ('islet_b', (47, 20), False),
                             ('islet_b', (13, 42), True), ('islet_c:narrow', (63, 46), True),
                             ('islet_d', (16, 31), False), ('islet_b:wide', (61, 24), False)):
        nm, _, var = nm.partition(':')
        w, h = tileset_data('seabed')['pictures'][nm]
        cols = (SPLICE[nm][var][0] if var else None) or list(range(w))
        w = len(cols)
        px, py = al4(x - w // 2), al4(y - h // 2)          # 4-cell grid: the 64-px ground lines up
        def put(i, j, cell):
            m.set(px + (w - 1 - i if flip else i), py + j, cell + ('~h' if flip else ''))
        for j in range(h):
            for i, si in enumerate(cols):
                put(i, j, f'{nm}_{si}_{j}')
        # two or three props on its turf, different on every islet (art-r5 D3)
        prnd = random.Random(px * 131 + py)
        tops = {tuple(map(int, k[len(nm) + 1:].split('+')[0].split('_'))) for k in mt
                if k.startswith(nm + '_') and k.endswith('+gorse')}
        spots = sorted((i, j) for j in range(h) for i, si in enumerate(cols) if (si, j) in tops)
        for (i, j) in prnd.sample(spots, min(len(spots), prnd.choice((2, 3)))):
            pr = prnd.choice(('gorse', 'gorse', 'thrift', 'cairn', 'ilichen'))
            put(i, j, f'{nm}_{cols[i]}_{j}+{pr}')
        if flip or var:
            for j in range(h):
                for i, si in enumerate(cols):
                    if tuple(map(tuple, [mt[f'{nm}_{si}_{j}'][0]])) in plain and not any(mt[f'{nm}_{si}_{j}'][1]):
                        m.set(px + (w - 1 - i if flip else i), py + j, 'mud')
    # (no wet-sand stamps here: their cells mixed two palettes and showed as grey boxes)
    # salt pans, pools and damp: each shape in four orientations (stamp: mirrored
    # and/or upside down, no tiles), clustered so sizes vary 1-3x: a double pan
    # in the north, pools in chains of two or three, damp seeping round them (art-r6)
    # (each orientation in use adds the stamp's cells to the map's 512 metatiles:
    # salt_a, pond_c and damp_a get two, the rest one; copies in a used
    # orientation are free). Mirrored copies go by the cell and nestle against
    # the first of their group, so a group reads as one larger pan or a chain.
    groups = [
        [('salt_a:long', 25, 9, False, False), ('salt_a:small', 32, 12, True, True)],     # the big double pan in the north
        [('salt_a:tall', 12, 25, False, False)],                                      # by the trail, alone (clear of it)
        [('salt_a', 47, 27, True, True)],                                       # under islet_b's south face
        [('pond_c:wide', 29, 28, False, False), ('pond_c:small', 33, 32, True, False)],    # a pool and its overflow
        [('pond_c:long', 54, 31, False, False)],
        [('pond_c:tall', 15, 51, False, False)],
        [('pond_c', 63, 52, True, False)],
        [('pond_c:big', 45, 7, False, False), ('pond_c:small', 40, 5, True, False), ('pond_c', 49, 9, True, False)],
        [('pond_c', 33, 45, False, False)],
        [('pond_c:long', 45, 50, True, False)],
    ]
    for grp in groups:
        for k, (nm, x, y, hf, vf) in enumerate(grp):
            if not stamp_near(m, nm, x, y, hf, vf, reach=1 if k == 0 else 3):
                print('flats: stamp skipped', nm, x, y)

    # ---- the trail: cave mouth -> Gallow steps, branching south to the hollow ----
    TR = MUDS + ('wet', 'salt', 'kelp', 'kelp_b', 'kelp_c', 'kelp_d', 'kelp_e', 'kelp_f')
    # a worn footpath: straight, 45-degree, and true 2:1 / 1:2 runs drawn with
    # their own edge pieces (mapkit.slope_run), kerbless and soft, ending at the
    # foot of the Gallow steps
    p = m.runs((cx, cy), [(3, 0, 1), (2, 1, 1), (3, 1, 0)], 'trail', on=TR)
    p = slope_run(m, *p, 2, 1, -1, on=TR)
    p = m.runs(p, [(8, 1, 0), (2, 1, -1), (5, 1, 0)], 'trail', on=TR)
    p = slope_run(m, *p, 2, 1, 1, on=TR)
    p = m.runs(p, [(6, 1, 0)], 'trail', on=TR)
    p = slope_run(m, *p, 3, 1, -1, on=TR)
    p = m.runs(p, [(6, 1, 0)], 'trail', on=TR)
    p = slope_run(m, *p, 2, 1, -1, on=TR)
    p = m.runs(p, [(3, 1, 0)], 'trail', on=TR)
    assert p == (gx, gy), p
    p = m.runs((36, 16), [(2, 0, 1)], 'trail', on=TR)    # the branch south to the hollow: a gentle S
    p = slope_run(m, *p, 2, 1, 2, on=TR)
    p = m.runs(p, [(2, 0, 1)], 'trail', on=TR)
    p = slope_run(m, *p, 3, -1, 2, on=TR)
    p = m.runs(p, [(1, 0, 1)], 'trail', on=TR)
    p = slope_run(m, *p, 1, 1, 2, on=TR)
    p = m.runs(p, [(4, 0, 1)], 'trail', on=TR)
    assert p == (36, 37), p

    # ---- landmarks ----
    pic(m, 'whale', 24, 34)
    pic(m, 'smack', 31, 5)
    pic(m, 'smack', 13, 46)
    m.sign(30, 16, 'f_buoy')                            # playtest p03: six A presses, no answer
    pic(m, 'buoy', 30, 15)                               # beside the trail: the dead lantern buoy

    damp_patches(m, [('damp_a', 26, 31, 0), ('damp_b', 35, 26, 0),               # round the west pools
                     ('damp_a', 46, 11, 1), ('damp_b', 39, 9, 0),                # the north chain
                     ('damp_a', 64, 16, 0), ('damp_b', 63, 21, 0), ('damp_b', 62, 37, 0), ('damp_a', 63, 42, 1),
                     ('damp_b', 21, 47, 0), ('damp_a', 36, 48, 1), ('damp_b', 56, 34, 0)])

    # ---- dressing: kelp beds (fights), coral and rock on the open mud ----
    for (x, y, w, h) in ((14, 26, 6, 3), (30, 31, 6, 3), (52, 33, 5, 3), (18, 48, 5, 3), (11, 34, 3, 5)):
        # a bed thins out from its middle (no visible rows)
        for yy in range(y - 1, y + h + 1):
            for xx in range(x - 1, x + w + 1):
                d = ((xx - x - w / 2 + 0.5) / (w / 2 + 0.5)) ** 2 + ((yy - y - h / 2 + 0.5) / (h / 2 + 0.5)) ** 2
                if m.get(xx, yy) in MUDS and rnd.random() < 0.75 - 0.75 * d:
                    # full heaps in the middle, lone off-centre tufts toward the rim (no lattice)
                    m.set(xx, yy, rnd.choice(('kelp', 'kelp_b', 'kelp_c') if d < 0.35 else
                                             ('kelp_b', 'kelp_d', 'kelp_e', 'kelp_f', 'kelp_f')))
    scatter(m, rnd, ('coral', 'staghorn', 'seafan', 'anemone'), 30, 6, 4, 60, 32)
    scatter(m, rnd, ('boulder', 'spire', 'boulder'), 14, 6, 4, 62, 34)
    scatter(m, rnd, ('shells', 'fishbones', 'shells'), 34, 6, 4, 62, 50, clear=0)
    scatter(m, rnd, ('anchor', 'barrel', 'crate'), 5, 40, 16, 26, 20)
    scatter(m, rnd, ('coral', 'seafan', 'shells', 'kelp'), 14, 31, 41, 16, 10, on=('mud_flat',))
    scatter(m, rnd, ('boulder', 'shells', 'spire', 'coral'), 8, 74, 14, 6, 40, on=MUDS + ('wet',))
    # island tops: turf variety plus gorse, thrift and cairns, kept off the cliff lip
    irnd = random.Random(77)
    for y in range(1, m.h - 3):
        for x in range(1, m.w - 1):
            if all(m.get(x + dx, y + dy) == 'isle' for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2, 3)):
                r = irnd.random()
                if r < 0.05:
                    m.set(x, y, 'gorse')
                elif r < 0.10:
                    m.set(x, y, 'thrift')
                elif r < 0.12:
                    m.set(x, y, 'ilichen')
                elif r < 0.13:
                    m.set(x, y, 'cairn')
                elif r < 0.30:
                    m.set(x, y, 'isle_b')

    # ---- people and treasure ----
    m.npc(34, 18, 'sailor', 'left', 'still', 'f_scav')            # actor 1: a Gallow mud-scavenger
    for (x, y) in ((46, 12), (58, 36), (35, 44)):                   # actors 2-4: crabs picking at the dead
        m.npc(x, y, 'crab', 'down', 'wander', 'f_crab')
    m.chest(25, 26, 'lamp_oil', 2)                      # at the islet's foot, not on its grass
    m.chest(60, 39, 'strong_tonic')
    m.chest(9, 48, 'gold', 120)
    m.chest(77, 40, 'smelling_salts')

    # ---- events ----
    for (x, y) in ((cx - 1, cy), (cx + 1, cy), (cx, cy + 1)):
        m.trigger(x, y, 'f_first', 'unless FLATS_SEEN')
    for x in range(36, 42):
        m.trigger(x, 38, 'f_hollow', 'unless OSK_JOINED')
    m.trigger(MAWLINE_X[0] - 1, MAWLINE_Y, 'f_mawline', 'if TEO_SAVED')
    m.sign(MAWLINE_X[0], MAWLINE_Y, 'f_cross')       # face the water at the edge and press A (ONBOARDING C5)
    for y in range(12, 56):                              # the rest of the west bank: point to the cairn
        if y == MAWLINE_Y:
            continue
        for x in range(MAWLINE_X[0] - 4, MAWLINE_X[0] + 1):
            if m.get(x, y) not in ('trench', 'isle') and m.get(x + 1, y) == 'trench':
                m.trigger(x, y, 'f_bank', 'if TEO_SAVED')
    for y in range(12, 56):
        if m.get(79, y) not in ('isle', 'trench'):
            m.trigger(79, y, 'f_east')
    m.warp(cx, cy - 1, 'gull_boss', 10, 22, 'up')
    m.warp(gx, gy - 2, 'gallow_harbour', GALLOW_FROM_FLATS[0], GALLOW_FROM_FLATS[1], 'up')
    m.warp(wx, wy - 1, 'wreck_1', 10, 26, 'up')
    m.warp(wx + 1, wy - 1, 'wreck_1', 10, 26, 'up')
    # the odd and the man-made answer A (playtest p04: boulders, coral and a crate drew silent presses)
    lines = {'boulder': 'f_rock', 'coral': 'f_coral', 'staghorn': 'f_coral', 'seafan': 'f_coral', 'spire': 'f_spire',
             'anchor': 'f_anchor', 'crate': 'f_crate', 'barrel': 'f_crate', 'post': 'f_post', 'cairn': 'f_cairn'}
    for y in range(m.h):
        for x in range(m.w):
            sc = lines.get(str(m.get(x, y)))
            if sc and any(str(m.get(x + dx, y + dy)).startswith(('mud', 'trail'))
                          for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))):     # only where Mira can stand by it
                m.sign(x, y, sc)
    m.init = 'f_init'
    hollow_caps(m)
    mud_pattern(m, 0)
    m.write()


# Port Gallow is two maps (Gallow redraw, Dec 15): `gallow`, the town above the harbour wall, painted
# whole (tools/art/ts_gallow_town.py, plan in gallow_layout.py; 48x26), and `gallow_harbour`, the dry
# harbour floor below it, painted the same way (tools/art/ts_gallow_harbour.py; 48x16 = rows 22-37 of
# the old one-map Gallow, so harbour y = old y - HARBOUR_DY). The harbour stairs (8 and 24) and the iron ladder (14) join them.
HARBOUR_DY = 22
GALLOW_FROM_FLATS = (24, 36 - HARBOUR_DY)          # on gallow_harbour
GALLOW_STAIRS = (8, 24)
DOORS = {}          # Gallow interior -> (map, door x, door y) (the exit lands one below)


def gout(name):
    # before gallow_town/gallow_harbour have run (ts_gallow_rooms reads the room plans at tileset build
    # time) the exits are placeholders; main() builds the real maps after both have filled DOORS
    mp, x, y = DOORS.get(name, ('gallow', 0, 0))
    return (mp, x, y + 1)


def gallow_town():
    """The town, painted whole: the high street (the Salt & Lantern, the chandlery, the harbourmaster's
    tower), the market square with its pump, the net yard west, the boatyard terrace east, the quay and
    the top of the harbour wall (tools/art/gallow_layout.py has the plan and its anchors)."""
    m = Map('gallow', 'gallow', 48, 26, 'void', music='SONG_PORT', encounters='gallow_quiet', title='Port Gallow',
            flags='save')
    grid = json.load(open(os.path.join(ROOT, 'build', 'gfx', 'gallow_city.json')))['grid']
    for y, row in enumerate(grid):
        for x, nm in enumerate(row):
            m.set(x, y, nm)
    DOORS['gallow_inn'] = ('gallow', 8, 5)
    DOORS['gallow_shop'] = ('gallow', 15, 5)
    DOORS['gallow_office'] = ('gallow', 20, 5)
    # people: nine (the town's three sprite palettes 12, 5, 13; don't add a fourth)
    m.npc(28, 13, 'soldier', 'down', 'still', 'g_marine')          # 1
    m.npc(25, 13, 'tamsin', 'up', 'still', 'g_lieut', 'unless TAMSIN_JOINED')              # 2 the young lieutenant (unnamed)
    m.npc(12, 10, 'fishwife', 'down', 'still', 'g_fishwife')       # 3 behind the fish stall
    m.npc(23, 21, 'villager_m2', 'down', 'pace_h', 'g_dockhand')   # 4
    m.npc(29, 16, 'sailor', 'down', 'still', 'g_elder')            # 5 an old salt
    m.npc(17, 16, 'child', 'down', 'wander', 'g_kid')              # 6
    m.npc(8, 9, 'villager_f2', 'right', 'still', 'g_gossip')       # 7 Bessa, in the net yard
    m.npc(32, 22, 'sailor', 'down', 'still', 'g_sailor')           # 8 the Merrow's mate, over her
    m.npc(24, 11, 'villager_m2', 'down', 'still', 'g_ropeseller')  # 9 by his coils
    m.sign(26, 11, 'g_notice')
    # things that look usable answer (playtest p03: shut doors read as broken, the pump drew A presses)
    m.sign(21, 13, 'g_pump')
    for (x, y, sc) in ((3, 5, 'g_shut_loft'), (4, 5, 'g_shut_loft'), (25, 5, 'g_shut_house'),
                       (32, 5, 'g_shut_bonded'), (33, 5, 'g_shut_bonded'), (37, 5, 'g_shut_cottage'),
                       (41, 5, 'g_shut_note'), (43, 5, 'g_shut_smoke'), (1, 13, 'g_shut_shed')):
        m.sign(x, y, sc)
    m.chest(2, 16, 'gold', 80)
    for x in GALLOW_STAIRS:                            # down the harbour stairs to the harbour floor
        for y in (24, 25):
            m.warp(x, y, 'gallow_harbour', x, 26 - HARBOUR_DY, 'down')
    return m


def gallow_harbour():
    """The dry harbour below the wall, painted whole like the town (tools/art/ts_gallow_harbour.py: the
    tide channel and pool, the brig, the Gristle, the Admiralty launch; its rows 0-3 are the town's 22-25).
    y = old one-map Gallow y - HARBOUR_DY."""
    dy = HARBOUR_DY
    m = Map('gallow_harbour', 'gallow_harbour', 48, 38 - dy, 'void', music='SONG_PORT', encounters='gallow_quiet',
            title='Port Gallow', flags='save')
    grid = json.load(open(os.path.join(ROOT, 'build', 'gfx', 'gallow_harbour_city.json')))['grid']
    for y, row in enumerate(grid):
        for x, nm in enumerate(row):
            m.set(x, y, nm)
    DOORS['gristle'] = ('gallow_harbour', 4, 9)           # ts_gallow_harbour.GRISTLE_DOOR
    m.npc(8, 31 - dy, 'osk', 'left', 'still', 'g_osk', 'unless OSK_JOINED')   # 1
    m.npc(6, 33 - dy, 'varrin', 'right', 'still', 'g6_shipwright', 'if S6_TOLD')   # Ch6: Kell by the Gristle's mooring
    m.chest(46, 35 - dy, 'kelp_wrap')
    # the boats and the launch answer (playtest p03: he checked the Gristle's hull and the rope team, got nothing)
    for x in range(15, 21):
        m.sign(x, 7, 'g_launch')                     # its rope team strides in place until the Corvane scene
    for x in (1, 2, 3, 5, 6):
        m.sign(x, 9, 'g_gristle')
    for x in range(9, 14):
        m.sign(x, 14, 'g_hulk')
    for x in range(30, 37):
        m.sign(x, 8, 'g_brig')
    for (x, y) in ((5, 7), (6, 7)):
        m.sign(x, y, 'g_gristle')
    m.sign(7, 6, 'g_mooring')
    for x in range(0, 4):
        m.sign(x, 10, 'g_oskgear')
    m.sign(45, 5, 'g_anchor'); m.sign(46, 5, 'g_anchor')
    for x in range(40, 43):
        m.sign(x, 6, 'g_keel')
    for x in range(18, 31):
        m.warp(x, 37 - dy, 'flats', FLATS_FROM_GALLOW[0], FLATS_FROM_GALLOW[1], 'down')
    for x in GALLOW_STAIRS + (14,):                    # up the stairs (and the ladder) to the quay
        for y in (24 - dy, 25 - dy):
            m.warp(x, y, 'gallow', x, 23, 'up')
    m.init = 'g_init'
    return m


def gallow_room_maps():
    """The four Gallow rooms as plans on the interior_port kit (names only, never written as they are):
    tools/art/ts_gallow_rooms.py paints them whole from these, and gallow_interiors lays its grids.
    Returns {name: (map, (entry x, entry y))}."""
    rooms = {}
    # The Salt & Lantern: a long tarry taproom. One long bar down the west half of the back wall,
    # the hearth in the east corner, and trestle tables with benches where the crews drink
    m, dx = interior('gallow_inn', 17, 13, 'The Salt & Lantern', exit_to=gout('gallow_inn'), door_x=8,
                     wall='wallp', floor='floord', music='SONG_INN', tileset='interior_port')
    rooms['gallow_inn'] = (m, (dx, 11))
    m.set(3, 2, 'bottles'); m.set(4, 2, 'wlamp'); m.set(5, 2, 'chart'); m.set(6, 2, 'bottles')
    m.set(8, 2, 'win'); m.set(10, 2, 'pic'); m.set(11, 2, 'wlamp')
    pic(m, 'hearth', 12, 2)
    m.block(3, 5, [['counter_l', 'counter_taps', 'counter', 'counter_taps', 'counter_r']])
    m.set(3, 4, 'keg'); m.set(7, 4, 'keg'); m.set(6, 4, 'bottles')
    m.rect(11, 4, 4, 2, 'rug_b')
    m.set(12, 5, 'stool'); m.set(14, 4, 'barrel'); m.set(14, 5, 'keg')
    for (tx, ty) in ((10, 7), (3, 8)):                       # two trestles, a bench either side
        m.block(tx, ty, [['table_l', 'table_mugs', 'table_r']])
        for bx in range(tx, tx + 3):
            m.set(bx, ty - 1, 'bench'); m.set(bx, ty + 1, 'bench')
    m.set(14, 9, 'stool'); m.set(14, 8, 'dresser')     # plates by the hearth, not crates
    # what answers A (ONBOARDING contract: every reachable prop says something; filler cut)
    for x in (3, 4, 6, 7):
        m.sign(x, 5, 'gi_bar')
    m.sign(11, 2, 'gi_lamp'); m.sign(8, 2, 'gi_window'); m.sign(10, 2, 'gi_pic')
    for x in (12, 13):
        m.sign(x, 3, 'gi_hearth')
    for (tx, ty) in ((10, 7), (3, 8)):
        for bx in range(tx, tx + 3):
            m.sign(bx, ty, 'gi_tables')
    m.sign(14, 4, 'gi_kegs'); m.sign(14, 5, 'gi_kegs'); m.sign(14, 8, 'gi_dresser')
    m.npc(5, 4, 'villager_f', 'down', 'still', 'gi_keeper')
    m.npc(6, 8, 'sailor', 'left', 'still', 'gi_drinker')
    m.npc(13, 7, 'villager_m2', 'left', 'still', 'gi_varrin_talk')
    window_light(m)
    # the chandlery: rope, lamps, oil, a diving helmet in the window
    m, dx = interior('gallow_shop', 13, 12, 'Chandlery', exit_to=gout('gallow_shop'), door_x=6, floor='floord',
                     music='SONG_PORT', tileset='interior_port')
    rooms['gallow_shop'] = (m, (dx, 10))
    m.set(3, 3, 'goods'); m.set(4, 3, 'goods'); m.set(8, 3, 'goods')
    m.set(5, 2, 'rods'); m.set(6, 2, 'clock'); m.set(7, 2, 'nets'); m.set(9, 2, 'win'); m.set(10, 2, 'chart')
    m.block(3, 6, [['counter_l', 'counter_goods', 'counter_scale', 'counter_r']])
    m.set(9, 4, 'oilcans'); m.set(10, 4, 'rope'); m.set(10, 5, 'barrel')
    m.set(3, 9, 'lobster_pot'); m.set(10, 9, 'crate'); m.set(10, 8, 'sacks')
    m.set(2, 4, 'keg'); m.set(8, 4, 'lamp'); m.set(10, 7, 'fishbox')
    for x in (3, 4, 6):
        m.sign(x, 6, 'gs_counter')
    m.sign(8, 3, 'gs_goods'); m.sign(8, 4, 'gs_lamp')
    for (x, y) in ((9, 4), (10, 4), (10, 5)):
        m.sign(x, y, 'gs_oil')
    for (x, y) in ((3, 9), (10, 9), (10, 8), (10, 7), (2, 4)):
        m.sign(x, y, 'gs_gear')
    m.npc(5, 5, 'villager_m', 'down', 'still', 'gs_keeper')
    # harbourmaster's office, the ground floor of the tower
    m, dx = interior('gallow_office', 13, 12, "Harbourmaster's Office", exit_to=gout('gallow_office'),
                     door_x=6, wall='swall', floor='stone', music='SONG_PORT', tileset='interior_port')
    rooms['gallow_office'] = (m, (dx, 10))
    m.set(3, 2, 'chart'); m.set(5, 2, 'clock'); m.set(7, 2, 'swin'); m.set(9, 2, 'chart'); m.set(10, 3, 'books')
    m.set(6, 5, 'desk'); m.set(6, 4, 'chair')
    m.set(3, 4, 'shelf_top'); m.set(3, 5, 'shelf_bot'); m.set(10, 5, 'trunk')
    # the floor: a compass rose let into the flags (ts_gallow_rooms), a chart table and a bench for
    # callers; no cargo in here
    m.set(10, 8, 'table'); m.set(10, 9, 'stool'); m.set(3, 9, 'bench')
    m.set(9, 4, 'lamp'); m.set(9, 9, 'wheel')
    m.sign(6, 5, 'go_desk'); m.sign(3, 4, 'go_ledgers'); m.sign(3, 5, 'go_ledgers')
    m.sign(10, 5, 'go_trunk'); m.sign(10, 8, 'go_chart')
    m.sign(9, 9, 'go_wheel'); m.sign(9, 4, 'go_lamp')
    m.npc(8, 5, 'durrow', 'down', 'still', 'go_durrow')
    m.init = 'go_init'
    # the Gristle's cabin: low, cluttered, everything lashed down
    m, dx = interior('gristle', 11, 10, 'The Gristle', exit_to=gout('gristle'), door_x=5, floor='floord',
                     music='SONG_PORT', tileset='interior_port')
    rooms['gristle'] = (m, (dx, 8))
    m.set(2, 2, 'nets'); m.set(4, 2, 'pegs'); m.set(6, 2, 'chart'); m.set(8, 2, 'rods')
    m.set(2, 4, 'bed_top'); m.set(2, 5, 'bed_bot')
    m.set(8, 4, 'trunk'); m.set(8, 5, 'rope'); m.set(6, 4, 'table'); m.set(8, 7, 'fishbox')
    m.set(2, 7, 'lobster_pot')
    m.set(8, 6, 'pot')
    m.sign(2, 4, 'gr_bed'); m.sign(2, 5, 'gr_bed'); m.sign(6, 4, 'gr_table')
    for (x, y) in ((8, 4), (8, 5), (8, 6), (8, 7), (2, 7)):
        m.sign(x, y, 'gr_gear')
    m.chest(7, 7, 'harpoon')
    m.npc(3, 6, 'teo', 'up', 'still', 'gr_teo', 'if TEO_INN')        # laid up after the Halvard; gone to Brindle in Ch6
    return rooms


def gallow_interiors(maps):
    """Lay the painted rooms (build/gfx/<room>_rooms.json from ts_gallow_rooms) over the plans, keep the
    plans' people, chests, warps and scripts, and point the Gallow doors at them."""
    for dest, (m, (x, y)) in gallow_room_maps().items():
        js = json.load(open(os.path.join(ROOT, 'build', 'gfx', f'{dest}_rooms.json')))
        grid = js['grid']
        m.tileset = js['tileset']
        for yy, row in enumerate(grid):
            for xx, nm in enumerate(row):
                m.set(xx, yy, nm)
        m.write()
        mp, dxx, dyy = DOORS[dest]          # one step inside the doorway
        maps[mp].warp(dxx, dyy, dest, x, y, 'up')


def halvard(m):
    """Lay a painted Halvard deck (tools/art/ts_halvard.py; plan in tools/art/halvard_plan.py)."""
    grid = json.load(open(os.path.join(ROOT, 'build', 'gfx', f'{m.name}_halvard.json')))['grid']
    for y, row in enumerate(grid):
        for x, nm in enumerate(row):
            m.set(x, y, nm)


HALVARD_LINES = {'crate': 'w_crate', 'crate_anchor': 'w_crate', 'crate_tipped': 'w_crate', 'crates': 'w_crate',
                 'barrel': 'w_barrel', 'barrel_side': 'w_barrel', 'sacks': 'w_sacks', 'cannon': 'w_cannon',
                 'shotrack': 'w_cannon', 'lantern': 'w_coldlamp', 'hammock': 'w_hammock', 'cot': 'w_cot'}


def halvard_lines(m):
    """The Halvard's loose cargo and fittings answer A (playtest p04: silent presses round the breach and the
    berth). Cells that already carry a sign keep it."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'art'))
    import halvard_plan as HP
    plan = HP.PLANS[m.name]()
    have = {tuple(map(int, e.split()[:2])) for e in m.signs}
    for y in range(plan.h):
        for x in range(plan.w):
            sc = HALVARD_LINES.get(plan.get(x, y))
            if sc and (x, y) not in have and any(plan.get(x + dx, y + dy) in ('deck', 'shaft', 'sand')
                                                 for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                m.sign(x, y, sc)


def wreck_maps():
    # ---- wreck_1: the orlop. In through the breach, up to the cargo hold ----
    m = Map('wreck_1', 'wreck', 24, 28, 'void', music='SONG_WRECK', encounters='wreck', flags='encall',
            title='The Halvard')
    halvard(m)
    m.warp(17, 4, 'wreck_gun', 3, 5, 'down')            # the ladder up to the gun deck
    m.warp(19, 7, 'wreck_2', 4, 4, 'down')              # the hatch down
    for x in (9, 10, 11):
        m.warp(x, 27, 'flats', FLATS_FROM_WRECK[0], FLATS_FROM_WRECK[1], 'down')
    for x in (9, 10, 11):
        m.trigger(x, 13, 'w_crates', 'unless SAW_STAMP')
    m.npc(13, 25, 'lantern', 'down', 'still', 'w_shrine')            # actor 1
    m.chest(20, 19, 'strong_tonic')
    m.chest(3, 13, 'firecracker', 2)
    halvard_lines(m)
    m.write()

    # ---- wreck_2: the lower deck, split by a hole; the capstan swings the boom ----
    m = Map('wreck_2', 'wreck_wet', 30, 22, 'void', music='SONG_WRECK', encounters='wreck', flags='encall dark dim',
            title='The Halvard')
    halvard(m)
    m.reach_open = [(13, 10), (14, 10), (15, 10)]               # the boom, set by w_capstan (copies 14,18)
    m.warp(4, 3, 'wreck_1', 19, 8, 'down')
    m.sign(10, 9, 'w_capstan')
    for y in range(4, 19):                                       # the gap's west edge: Osk sizes it up once
        m.trigger(12, y, 'w_gap', 'unless GAP_SEEN')
    m.warp(25, 15, 'wreck_hold', 10, 4, 'down')
    m.warp(6, 14, 'wreck_flood', 4, 5, 'down')                  # down to the flooded deck
    m.npc(24, 14, 'lantern', 'down', 'still', 'w_shrine')            # actor 1: the last light aboard
    m.chest(26, 18, 'oil_cask')
    m.init = 'w2_init'
    halvard_lines(m)
    m.write()

    # ---- wreck_gun: the gun deck, heeled over; everything loose slid to starboard ----
    m = Map('wreck_gun', 'wreck_tar', 36, 16, 'void', music='SONG_WRECK', encounters='wreck', flags='encall',
            title='The Gun Deck')
    halvard(m)
    m.warp(3, 4, 'wreck_1', 17, 5, 'down')
    for y in range(7, 10):
        m.warp(35, y, 'wreck_cabin', 1, 7, 'right')
    m.chest(33, 5, 'remedy', 2)
    m.chest(18, 11, 'tonic', 3)
    halvard_lines(m)
    m.write()

    # ---- wreck_cabin: the captain's cabin; the sealed manifest, the capstan bar ----
    m = Map('wreck_cabin', 'wreck_tar', 18, 14, 'void', music='SONG_WRECK', encounters='wreck_quiet', flags='dark',
            title="The Captain's Cabin")
    halvard(m)
    m.sign(8, 6, 'w_manifest')
    m.sign(14, 5, 'w_bar')
    m.npc(3, 5, 'lantern', 'down', 'still', 'w_shrine')               # the captain's own lamp, still lit
    for y in range(6, 9):
        m.warp(0, y, 'wreck_gun', 34, 8, 'left')
    halvard_lines(m)
    m.write()

    # ---- wreck_flood: the flooded deck below; planks between the pools, a side hold ----
    m = Map('wreck_flood', 'wreck_wet', 30, 18, 'void', music='SONG_WRECK', encounters='wreck', flags='encall dark dim',
            title='The Flooded Deck')
    halvard(m)
    m.warp(4, 4, 'wreck_2', 6, 15, 'down')
    m.chest(24, 12, 'cutlass')
    m.chest(27, 14, 'harpoon')
    m.chest(13, 14, 'oil_cask')
    halvard_lines(m)
    m.write()

    # ---- wreck_hold: the hold, the mainmast stump, Teo pinned under cargo ----
    m = Map('wreck_hold', 'wreck_wet', 22, 18, 'void', music='SONG_WRECK', encounters='wreck_quiet',
            flags='dark dim', title="The Halvard's Hold")
    halvard(m)
    m.warp(10, 3, 'wreck_2', 25, 16, 'down')
    m.npc(14, 13, 'teo', 'up', 'still', 'w_teo', 'unless TEO_SAVED')  # actor 1
    # the Queen wakes when Mira comes up to the mast stump or to Teo, not two steps off the ladder (playtest p04:
    # it fired while he was still looking round the hold), so the rest of the hold can be searched first
    ring = {(x, y) for x in range(8, 12) for y in range(8, 12)} - {(9, 9), (10, 9), (9, 10), (10, 10)}
    ring |= {(13, 12), (14, 12), (15, 12), (13, 13), (15, 13)}
    for (x, y) in sorted(ring):
        m.trigger(x, y, 'w_queen', 'unless QUEEN_DEAD')
    m.chest(3, 8, 'tonic', 2)                                     # something in the corner for the one who looks
    m.init = 'w_hold_init'
    halvard_lines(m)
    m.write()


def main():
    flats()
    town, harbour = gallow_town(), gallow_harbour()
    gallow_interiors({'gallow': town, 'gallow_harbour': harbour})
    town.write()
    harbour.write()
    wreck_maps()


if __name__ == '__main__':
    main()
