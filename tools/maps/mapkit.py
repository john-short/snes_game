"""Map authoring kit: build maps in Python and write assets/maps/<name>.map.

Grids hold metatile names (or 'a|b' variant lists). Legend characters are
assigned automatically when the file is written."""

import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CHARS = ('.,:;!=+*%&@$?/\\|-_~^<>()[]{}0123456789'
         'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
         '¡¢£¤¥¦§¨©ª«¬®¯°'
         '±²³´µ¶·¸¹º»¼½¾¿'
         'ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎ'
         'ÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝ'
         + ''.join(chr(c) for c in range(0x391, 0x3AA) if c != 0x3A2)
         + ''.join(chr(c) for c in range(0x3B1, 0x3CA))
         + "".join(chr(c) for c in range(0x4E00, 0x4E00 + 1024))
         + ''.join(chr(c) for c in range(0x410, 0x450)))


class Map:
    def __init__(self, name, tileset, w, h, fill, music='SONG_NONE', encounters='ENC_NONE',
                 title=None, flags=''):
        self.name = name
        self.tileset = tileset
        self.w, self.h = w, h
        self.g = [[fill] * w for _ in range(h)]
        self.music = music
        self.encounters = encounters
        self.title = title or name.title()
        self.flags = flags
        self.npcs, self.warps, self.signs, self.chests, self.triggers = [], [], [], [], []
        self.init = None

    # ---- drawing ----
    def set(self, x, y, t):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = t

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def rect(self, x, y, w, h, t):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, t)

    def frame(self, x, y, w, h, t):
        for xx in range(x, x + w):
            self.set(xx, y, t); self.set(xx, y + h - 1, t)
        for yy in range(y, y + h):
            self.set(x, yy, t); self.set(x + w - 1, yy, t)

    def hline(self, x, y, w, t):
        self.rect(x, y, w, 1, t)

    def vline(self, x, y, h, t):
        self.rect(x, y, 1, h, t)

    def block(self, x, y, rows):
        for dy, row in enumerate(rows):
            for dx, t in enumerate(row):
                if t:
                    self.set(x + dx, y + dy, t)

    def replace(self, old, new, x=0, y=0, w=None, h=None):
        w = w or self.w
        h = h or self.h
        for yy in range(y, min(self.h, y + h)):
            for xx in range(x, min(self.w, x + w)):
                if self.g[yy][xx] == old:
                    self.g[yy][xx] = new

    def path(self, pts, t, width=1):
        """Orthogonal path through points."""
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 == x1:
                for y in range(min(y0, y1), max(y0, y1) + 1):
                    for k in range(width):
                        self.set(x0 + k, y, t)
            else:
                for x in range(min(x0, x1), max(x0, x1) + 1):
                    for k in range(width):
                        self.set(x, y0 + k, t)

    def curve(self, pts, t, width=2.0, on=None):
        """A winding path: a Catmull-Rom curve through pts (cell coords), every
        cell whose centre lies within width/2 of it set to t (only cells whose
        current value is in `on`, when given). With the auto-tiler's 45-degree
        pieces the result reads as a curve, not right-angle bends."""
        import math
        P = [pts[0]] + list(pts) + [pts[-1]]
        samples = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            n = max(4, int(4 * math.hypot(p2[0] - p1[0], p2[1] - p1[1])))
            for k in range(n + 1):
                u = k / n
                samples.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u
                                            + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                            + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3)
                                     for j in (0, 1)))
        r2 = (width / 2.0) ** 2
        for (sx, sy) in samples:
            for y in range(int(sy - width) - 1, int(sy + width) + 2):
                for x in range(int(sx - width) - 1, int(sx + width) + 2):
                    if (x + 0.5 - sx - 0.5) ** 2 + (y + 0.5 - sy - 0.5) ** 2 <= r2:
                        if on is None or self.get(x, y) in on:
                            self.set(x, y, t)

    def runs(self, start, steps, t, brush=2, on=None):
        """A path drawn with a brush x brush stamp moved one cell at a time:
        steps = [(n, dx, dy), ...] with dx, dy in -1..1. Straight and diagonal
        (45-degree) moves only, so the auto-tiler draws every edge as a straight
        run or a clean 45-degree slope (shallower angles would step)."""
        x, y = start
        cells = [(x, y)]
        for n, dx, dy in steps:
            for _ in range(n):
                x += dx; y += dy
                cells.append((x, y))
        for (cx, cy) in cells:
            for by in range(brush):
                for bx in range(brush):
                    if on is None or self.get(cx + bx, cy + by) in on:
                        self.set(cx + bx, cy + by, t)
        return (x, y)

    # ---- entities ----
    def npc(self, x, y, gfx, d, move, script, cond=''):
        self.npcs.append(f'{x} {y} {gfx} {d} {move} {script}' + (f' {cond}' if cond else ''))

    def warp(self, x, y, dest, dx, dy, d):
        self.warps.append(f'{x} {y} {dest} {dx} {dy} {d}')

    def sign(self, x, y, script):
        self.signs.append(f'{x} {y} {script}')

    def chest(self, x, y, item, n=1):
        self.chests.append(f'{x} {y} {item} {n}')

    def trigger(self, x, y, script, cond=''):
        self.triggers.append(f'{x} {y} {script}' + (f' {cond}' if cond else ''))

    # ---- output ----
    def write(self):
        floor_field(self)
        names = []
        for row in self.g:
            for t in row:
                if t not in names:
                    names.append(t)
        if len(names) > len(CHARS):
            raise ValueError(f'{self.name}: too many distinct cells ({len(names)})')
        ch = {t: CHARS[i] for i, t in enumerate(names)}
        L = [f'# generated by tools/maps ({self.name})'] + [f'# reach: open {x} {y}' for (x, y) in getattr(self, 'reach_open', [])]
        L += [f'tileset: {self.tileset}',
             f'music: {self.music}', f'encounters: {self.encounters}', f'name: {self.title}']
        if self.flags:
            L.append(f'flags: {self.flags}')
        L.append('legend:')
        for t in names:
            L.append(f'  {ch[t]} {t}')
        L.append('map:')
        for row in self.g:
            L.append('  ' + ''.join(ch[t] for t in row))
        for sec, items in (('npcs', self.npcs), ('warps', self.warps), ('triggers', self.triggers),
                           ('signs', self.signs), ('chests', self.chests)):
            if items:
                L.append(f'{sec}:')
                L += ['  ' + i for i in items]
        if self.init:
            L.append(f'init: {self.init}')
        path = os.path.join(ROOT, 'assets', 'maps', f'{self.name}.map')
        open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
        return path


# ---------------------------------------------------------------------------
# Pictures (multi-cell objects sliced by the tileset: <name>_<cx>_<cy>)
# ---------------------------------------------------------------------------
_TS = {}


FIELD_OF = {'floor': 'fw', 'floor_sh': 'fws', 'floor_lit': 'fwl', 'floord': 'fd', 'floord_sh': 'fds',
            'stone': 'fs', 'stone_sh': 'fss', 'stone_lit': 'fsl'}


def floor_field(m):
    """Interior sets (ts_interior.board_field): plain board cells become the painted field cell
    for their map position ('fw<x%4><y%2>' ...), and a prop on boards becomes the combo
    '<field cell>+<prop>', so floors stop repeating every 16 px. A no-op on other tilesets."""
    try:
        mt = tileset_data(m.tileset)['metatiles']
    except (OSError, ValueError):
        return
    if 'fw00' not in mt:
        return
    flo = mt['floor'][0]
    terr = tileset_data(m.tileset)['terrains']
    orig = [row[:] for row in m.g]

    def near(x, y):
        return [orig[yy][xx] for (xx, yy) in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                if 0 <= xx < m.w and 0 <= yy < m.h and isinstance(orig[yy][xx], str)]
    for y in range(m.h):
        for x in range(m.w):
            t = orig[y][x]
            if not isinstance(t, str):
                continue
            pos = f'{x % 4}{y % 2}'
            if t in FIELD_OF and FIELD_OF[t] + pos in mt:
                m.set(x, y, FIELD_OF[t] + pos)
            elif t in mt and mt[t][0] == flo and t != 'floor':
                # a prop on boards: over the field cell its neighbours use (dark boards, top-row shade)
                nb = near(x, y)
                if any(n in terr for n in nb):
                    continue                    # on a rug: mapc's overlay ground (the rug) is right
                pre = 'fd' if any(n.startswith('floord') for n in nb) else \
                    'fs' if any(n.startswith('stone') for n in nb) else 'fw'
                sfx = 's' if any(n.endswith('_sh') for n in (orig[y][x - 1] if x else '', orig[y][x + 1] if x + 1 < m.w else '')
                                 if isinstance(n, str)) else ''
                c = f'{pre}{sfx}{pos}+{t}'
                if c in mt:
                    m.set(x, y, c)


def tileset_data(name):
    if name not in _TS:
        import json
        _TS[name] = json.load(open(os.path.join(ROOT, 'build', 'gfx', f'ts_{name}.json')))
    return _TS[name]


def slope_run(m, x, y, n, sx, sy, t='trail', on=None):
    """n periods of a shallow (2:1, sy=+-1) or steep (1:2, sx=+-1 with sy=2)
    run of a 2-cell trail drawn with its edge pieces (ts_seabed.slope_pieces).
    (x, y) is the top-left of the 2x2 brush where the run starts, as
    Map.runs uses it; returns the brush position where it ends.
      shallow: sx=+1, sy=+1 down-right; sx=+1, sy=-1 up-right
      steep:   sy=2, sx=+1 drifting right; sy=2, sx=-1 drifting left"""
    mts = tileset_data(m.tileset)['metatiles']

    def put(cx, cy, nm):
        if on is None or m.get(cx, cy) in on or m.get(cx, cy) == t:
            # cell variants of an edge piece (<piece>@1.., e.g. the Shoals' causeway slabs) by position
            base, _, fl = nm.partition('~')
            nv = 1 + sum(1 for k in range(1, 8) if f'{base}@{k}' in mts)
            v = ((cx * 73856093) ^ (cy * 19349663)) % 97 % nv
            if v:
                nm = f'{base}@{v}' + ('~' + fl if fl else '')
            m.set(cx, cy, nm)
    for k in range(n):
        if sy == 1:                                    # shallow, descending
            cx, ry = x + 2 * k, y + k
            put(cx, ry, t + '_s2a'); put(cx + 1, ry, t + '_s2b')
            put(cx, ry + 1, t); put(cx + 1, ry + 1, t)
            put(cx, ry + 2, t + '_s2c'); put(cx + 1, ry + 2, t + '_s2d')
        elif sy == -1:                                 # shallow, ascending (mirrored)
            cx, ry = x + 2 * k, y - 1 - k
            put(cx, ry, t + '_s2b~h'); put(cx + 1, ry, t + '_s2a~h')
            put(cx, ry + 1, t); put(cx + 1, ry + 1, t)
            put(cx, ry + 2, t + '_s2d~h'); put(cx + 1, ry + 2, t + '_s2c~h')
        elif sx == 1:                                  # steep, drifting right
            rx, cy = x + k, y + 2 * k
            put(rx, cy, t + '_s1a'); put(rx, cy + 1, t + '_s1b')
            put(rx + 1, cy, t); put(rx + 1, cy + 1, t)
            put(rx + 2, cy, t + '_s1c'); put(rx + 2, cy + 1, t + '_s1d')
        else:                                          # steep, drifting left (mirrored)
            rx, cy = x - 1 - k, y + 2 * k
            put(rx, cy, t + '_s1c~h'); put(rx, cy + 1, t + '_s1d~h')
            put(rx + 1, cy, t); put(rx + 1, cy + 1, t)
            put(rx + 2, cy, t + '_s1a~h'); put(rx + 2, cy + 1, t + '_s1b~h')
    if sy in (1, -1):
        return (x + 2 * n, y + sy * n)
    return (x + sx * n, y + 2 * n)


def bank_cols(segs, y0, x0):
    """A river bank as a polyline: segs [('v', rows) straight down, ('r' | 'l',
    periods) drifting one cell right/left every two rows]. -> {y: (x, kind)}
    with kind None (straight) or (dir, row of the period 0/1)."""
    out, x, y = {}, x0, y0
    for k, n in segs:
        if k == 'v':
            for _ in range(n):
                out[y] = (x, None); y += 1
        else:
            for _ in range(n):
                for i in range(2):
                    out[y] = (x, (k, i)); y += 1
                x += 1 if k == 'r' else -1
    return out


def river(m, t, left, right, keep=()):
    """Fill terrain t between two banks (bank_cols dicts: left = first water
    column, right = last) and draw every drifting stretch with the terrain's
    1:2 edge cells (ts_seabed.slope_pieces '<t>_s1a-d', mirrored for drifting
    left), so the banks run at 1:2 and straight, never in 45-degree notches.
    Cells whose terrain is in keep are left alone."""
    def put(x, y, nm):
        if m.get(x, y) not in keep:
            m.set(x, y, nm)
    for y in sorted(set(left) & set(right)):
        (xl, kl), (xr, kr) = left[y], right[y]
        a = xl + 1 if kl and kl[0] == 'r' else xl
        b = xr - 1 if kr and kr[0] == 'l' else xr
        for x in range(a, b + 1):
            put(x, y, t)
        if kl:
            if kl[0] == 'r':
                put(xl, y, f'{t}_s1' + 'ab'[kl[1]])
            else:
                put(xl - 1, y, f'{t}_s1' + 'cd'[kl[1]] + '~h')
        if kr:
            if kr[0] == 'r':
                put(xr + 1, y, f'{t}_s1' + 'cd'[kr[1]])
            else:
                put(xr, y, f'{t}_s1' + 'ab'[kr[1]] + '~h')


def pic(m, name, x, y, flip=False):
    """Stamp picture `name` with its top-left cell at (x, y). Returns (w, h).
    flip=True mirrors it left-right (free: mapc reuses the tiles flipped)."""
    w, h = tileset_data(m.tileset)['pictures'][name]
    for cy in range(h):
        for cx in range(w):
            if flip:
                m.set(x + cx, y + cy, f'{name}_{w - 1 - cx}_{cy}~h')
            else:
                m.set(x + cx, y + cy, f'{name}_{cx}_{cy}')
    return w, h


def door_of(m, name, x, y):
    """Cell of the 'D' attribute in a stamped picture (attr bit from the json)."""
    d = tileset_data(m.tileset)
    w, h = d['pictures'][name]
    for cy in range(h):
        for cx in range(w):
            if d['metatiles'][f'{name}_{cx}_{cy}'][2] & 0x10:
                return (x + cx, y + cy)
    raise ValueError(f'{name} has no door')


# ---------------------------------------------------------------------------
# Interior rooms
# ---------------------------------------------------------------------------
def room(m, x, y, w, h, floor='floor', wall='wall', bottom=True, round_=False):
    """Room interior at (x,y) size w x h (floor area). Back wall three cells
    tall (cap at y-3, faces at y-2 and y-1), one-cell side walls, front strip.
    The first floor row gets the back wall's contact shadow. round_: diagonal
    stone corners (lighthouse)."""
    s = 's' if wall.startswith('s') else ''
    m.hline(x, y - 3, w, f'{wall}cap')
    m.hline(x, y - 2, w, f'{wall}_hi')
    m.hline(x, y - 1, w, f'{wall}_lo')
    m.rect(x, y, w, h, floor)
    sh = floor + '_sh'
    m.hline(x, y, w, sh if sh in tileset_data(m.tileset)['metatiles'] else floor)
    m.vline(x - 1, y - 3, h + 3, f'{s}side_l')
    m.vline(x + w, y - 3, h + 3, f'{s}side_r')
    if bottom:
        m.hline(x, y + h, w, f'{s}wall_bot')
        m.set(x - 1, y + h, f'{s}wall_bot_l')
        m.set(x + w, y + h, f'{s}wall_bot_r')
    if round_:
        for k in range(4):
            m.set(x, y - 3 + k, f'sdg_l{k}')
            m.set(x + w - 1, y - 3 + k, f'sdg_r{k}')
        m.set(x, y + h - 1, 'sdg_bl')
        m.set(x + w - 1, y + h - 1, 'sdg_br')
