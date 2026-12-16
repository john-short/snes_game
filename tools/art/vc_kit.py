"""Painting kit for whole-map outdoor scenes painted in true colour (Veil city, ts_veil_city.py).

A scene is painted at pixel level in RGB on two layers: `base` (the ground layer, opaque) and
`over` (drawn over the actors with BG priority: tree canopies, lamp heads, awnings, washing lines).
It is then cut into 16x16 cells. Cells with the same pixels and attribute share a metatile, so big
surfaces use periodic textures in world coordinates (a 32- or 64-px repeat) and dedupe to a few
metatiles; edges, props and buildings become unique cells.

Colour: every painted colour comes from a named ramp (RAMPS, dark to light; shadows lean violet,
lights lean warm, after docs/ART_STYLE.md). `pack_palettes` fits the 8x8 tiles into sub-palettes
1-7 (15 colours each): tiles are placed greedily by colour set, and a tile that fits nowhere is drawn
in its nearest palette's colours (the error is reported). `pin` reserves slots for colour cycles.
"""

import numpy as np

CELL = 16


def hx(s):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def q15(c):
    """Snap to the SNES's 5-bit channels (so the packer sees the colours the PPU shows)."""
    return tuple((v >> 3) << 3 | (v >> 5) for v in c)


STONE = ['#3e3444', '#544852', '#6c5e62', '#867672', '#a8957f', '#c4b296', '#ddcdb0', '#eee4ca']
SLATE = ['#252a3a', '#353e52', '#485468', '#5e6c80', '#788a9c', '#98aab8']
GOLD = ['#7a4020', '#b06a20', '#d49c38', '#e8c868', '#f4e8b8']
RED = ['#6c2428', '#9a3832', '#c45a48']
# Ramps share colours on purpose (setts and plaster are one warm stone; iron and glass borrow the slate
# darks; lit glass is the gold): 73 colours in all, so the seven 15-colour palettes can hold them.
RAMPS = {
    'stone': STONE,
    'sett': STONE[0:7],
    'plas': STONE[1:8],
    'mud': ['#4a3830', '#644a38', '#7e6046', '#987a58', '#b09470'],
    'pud': ['#4a6480', '#4a6480', '#8aa8b8'],
    'grass': ['#2c3c2c', '#3e5434', '#566e3e', '#728a4c', '#90a660', '#b0c07c'],
    'flow': [RED[2], '#e09098', GOLD[3]],
    'ochr': ['#7a5838', '#9c7646', '#bc9658', '#d4b474'],
    'rose': ['#7c5058', '#a07070', '#c0928a', '#d8b2a4'],
    'glas': [SLATE[0], SLATE[1], '#50709c'],
    'litw': GOLD[2:5],
    'wood': ['#3a2420', '#563428', '#744a30', '#966840', '#b88c5c'],
    'grn': ['#2e4838', '#456650', '#62846a'],
    'blu': ['#2e3a66', '#465a8c', '#6a84b4'],
    'red': RED,
    'slate': SLATE,
    'clay': ['#5a2a26', '#7c3c2e', '#9e5436', '#bc7044', '#d49058'],
    'copp': ['#244a48', '#34665e', '#4c8476', '#6ca494', '#98c8b4'],
    'gold': GOLD,
    'iron': SLATE[0:3],
    'ston': ['#665e5a', '#867c74', '#a89e90', '#c8bea8', '#ded6c2'],     # warm grey (parchment key)
    'flam': ['#e07028', '#f0b040', '#fff0a8'],
    'ink': [SLATE[0]],
}
RGB = {k: [q15(hx(c)) for c in v] for k, v in RAMPS.items()}


def col(ramp, i):
    r = RGB[ramp]
    return r[max(0, min(len(r) - 1, i))]


# shading: each colour knows its ramp and step, so a shadow is the same material one or two steps down
STEP = {}
for _k, _v in sorted(RGB.items(), key=lambda kv: kv[0] != 'stone'):
    for _i, _c in enumerate(_v):
        STEP.setdefault(_c, (_k, _i))


def add_ramps(ramps):
    """Register more named ramps (another painted scene's materials, e.g. the Halvard's timbers)."""
    for k, v in ramps.items():
        RAMPS[k] = v
        RGB[k] = [q15(hx(c)) for c in v]
        for i, c in enumerate(RGB[k]):
            STEP.setdefault(c, (k, i))


def shade(c, k=1):
    """c darkened k steps along its own ramp (lightened if k < 0)."""
    if c not in STEP:
        return c
    r, i = STEP[c]
    return col(r, i - k)


class Scene:
    def __init__(self, cw, ch):
        self.cw, self.ch = cw, ch
        self.w, self.h = cw * CELL, ch * CELL
        self.base = np.zeros((self.h, self.w, 3), np.uint8)
        self.over = np.zeros((self.h, self.w, 3), np.uint8)
        self.ovm = np.zeros((self.h, self.w), bool)
        # the 'mid' layer: props, windows, chimneys drawn on the upper BG under the actors. Its tiles do
        # not depend on the ground under them, so every copy of a prop shares the same tiles.
        self.mid = np.zeros((self.h, self.w, 3), np.uint8)
        self.midm = np.zeros((self.h, self.w), bool)
        self.pshadow = np.zeros((self.h, self.w), bool)     # prop shadows (dithered, on the mid layer)
        self.mode = 'base'
        self.attr = np.zeros((ch, cw), np.int32)
        self.shadow = np.zeros((self.h, self.w), np.int8)   # ground shadow depth (applied once)
        self.anims = []        # (name, cells [(cx, cy)], frames [over-layer arrays (h, w, 3) + masks], period)

    # ---- pixels ----
    def px(self, x, y, c, over=False):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            if over:
                self.over[y, x] = c
                self.ovm[y, x] = True
            elif self.mode == 'mid':
                self.mid[y, x] = c
                self.midm[y, x] = True
            else:
                self.base[y, x] = c

    def rect(self, x, y, w, h, c, over=False):
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        if over:
            self.over[y0:y1, x0:x1] = c
            self.ovm[y0:y1, x0:x1] = True
        elif self.mode == 'mid':
            self.mid[y0:y1, x0:x1] = c
            self.midm[y0:y1, x0:x1] = True
        else:
            self.base[y0:y1, x0:x1] = c

    def get(self, x, y):
        if self.mode == 'mid' and self.midm[y, x]:
            return tuple(int(v) for v in self.mid[y, x])
        return tuple(int(v) for v in self.base[y, x])

    def fill_tex(self, x, y, w, h, tex, mask=None):
        """Fill a pixel rect from a periodic texture (an (th, tw, 3) array sampled at world position)."""
        th, tw = tex.shape[:2]
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        ys = np.arange(y0, y1) % th
        xs = np.arange(x0, x1) % tw
        patch = tex[ys][:, xs]
        if mask is None:
            self.base[y0:y1, x0:x1] = patch
        else:
            m = mask[y0:y1, x0:x1]
            self.base[y0:y1, x0:x1][m] = patch[m]

    def cells_attr(self, x, y, w, h, a):
        self.attr[y:y + h, x:x + w] = a

    def add_shadow(self, mask, depth=1):
        np.maximum(self.shadow, np.where(mask, depth, 0).astype(np.int8), out=self.shadow)

    def shadow_ellipse(self, cx, cy, rx, ry, depth=1):
        """A prop's shadow: a checker-dithered oval on the mid layer (painted at flush time, under the
        props, never on buildings), so the prop and its shadow share tiles wherever the prop stands."""
        yy, xx = np.ogrid[:self.h, :self.w]
        m = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
        self.pshadow |= m

    def paint_pshadow(self, dark):
        """dark(base colour) -> the shadow colour over it (one per ground kind)."""
        yy, xx = np.indices(self.pshadow.shape)
        m = self.pshadow & ((xx + yy) % 2 == 0) & ~self.midm
        if hasattr(self, 'solid_px'):
            m &= ~self.solid_px
        for y, x in zip(*np.nonzero(m)):
            self.mid[y, x] = dark(tuple(int(v) for v in self.base[y, x]))
            self.midm[y, x] = True
        self.pshadow[:] = False

    def apply_shadow(self):
        """Darken the ground under the shadow mask along each colour's ramp; a one-pixel checker band
        softens the edge (style guide 6: dither only in a 2-step transition)."""
        sh = self.shadow.astype(np.int32)
        if hasattr(self, 'solid_px'):
            sh[self.solid_px] = 0            # shadows fall on the ground only
        edge = np.zeros_like(sh)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            edge = np.maximum(edge, np.roll(np.roll(sh, dy, 0), dx, 1))
        yy, xx = np.indices(sh.shape)
        chk = ((xx + yy) % 2 == 0)
        band = (sh == 0) & (edge > 0) & chk
        depth = np.where(band, 1, sh)
        cache = {}
        ys, xs = np.nonzero(depth)
        for y, x in zip(ys, xs):
            c = tuple(int(v) for v in self.base[y, x])
            k = int(depth[y, x])
            key = (c, k)
            if key not in cache:
                cache[key] = shade(c, k)
            self.base[y, x] = cache[key]
        self.shadow[:] = 0


# ---------------------------------------------------------------------------
# palette packing and cutting
# ---------------------------------------------------------------------------
def _tiles(arr, mask=None):
    """Yield (ty, tx, set of colours) for every 8x8 tile (opaque pixels only when mask is given)."""
    h, w = arr.shape[:2]
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            blk = arr[ty:ty + 8, tx:tx + 8].reshape(-1, 3)
            if mask is not None:
                mb = mask[ty:ty + 8, tx:tx + 8].reshape(-1)
                if not mb.any():
                    continue
                blk = blk[mb]
            yield ty, tx, {tuple(int(v) for v in p) for p in np.unique(blk, axis=0)}


def _d2(a, b):
    return (a[0] - b[0]) ** 2 * 3 + (a[1] - b[1]) ** 2 * 4 + (a[2] - b[2]) ** 2 * 2


def pack_palettes(sets, pins=None, npal=7, size=15, merge=0):
    """sets: list of colour sets (one per tile, with a weight: (set, count)). pins: {palette: [colours]}
    whose order is kept (colour cycles). Returns palettes {1..npal: [colours]} and an assignment function.
    Greedy first-fit by growth, largest sets first; a set that fits nowhere goes to the palette that
    leaves the least error and its missing colours map to their nearest there."""
    pins = pins or {}
    pals = {p: list(pins.get(p, [])) for p in range(1, npal + 1)}
    pinned = {c: p for p, cs in pins.items() for c in cs}
    uniq = {}
    for s, n in sets:
        k = frozenset(s)
        uniq[k] = uniq.get(k, 0) + n
    order = sorted(uniq, key=lambda s: (-len(s), -uniq[s]))
    leftovers = []
    for s in order:
        need = [p for c, p in pinned.items() if c in s]
        cands = [need[0]] if need else list(pals)
        best = None
        for p in cands:
            grow = len(s - set(pals[p]))
            if len(pals[p]) + grow <= size:
                score = (grow, -len(pals[p]))
                if best is None or score < best[0]:
                    best = (score, p)
        if best is None:
            leftovers.append(s)
            continue
        p = best[1]
        for c in sorted(s - set(pals[p])):
            pals[p].append(c)
    # refinement: put every set in its best palette, rebuild each palette from the colours its sets use
    # (most used first; a colour that a palette's sets need badly wins over one that is close to another)
    def total(pl):
        return sum(best_palette(st, pl)[1] * uniq[st] for st in uniq)
    best_pals, best_err = {p: list(c) for p, c in pals.items()}, total(pals)
    for _ in range(8):
        groups = {p: [] for p in pals}
        for st in uniq:
            need = [p for c, p in pinned.items() if c in st]
            p = need[0] if need else best_palette(st, pals)[0]
            groups[p].append(st)
        newp = {}
        for p in pals:
            freq = {}
            for st in groups[p]:
                for c in st:
                    freq[c] = freq.get(c, 0) + uniq[st]
            keep = list(pins.get(p, []))
            for c in sorted(freq, key=lambda c: -freq[c]):
                if len(keep) >= size:
                    break
                if c not in keep:
                    keep.append(c)
            newp[p] = keep
        pals = newp
        err = total(pals)
        if err < best_err:
            best_pals, best_err = {p: list(c) for p, c in pals.items()}, err
        else:
            break
    left = [st for st in uniq if best_palette(st, best_pals)[1]]
    return best_pals, left


def nearest_in(c, pal):
    return min(pal, key=lambda q: _d2(c, q))


def best_palette(s, pals):
    """The palette that draws colour set s with the least error (0 when it holds them all)."""
    best = None
    for p, cs in pals.items():
        if not cs:
            continue
        err = sum(0 if c in cs else _d2(c, nearest_in(c, cs)) for c in s)
        if best is None or err < best[0]:
            best = (err, p)
    return best[1], best[0]


def to_tileset(scene, ts, prefix, pins=None, report=print):
    """Pack the scene's palettes into ts, cut it into cells and add one metatile per distinct cell.
    Returns the grid of metatile names (rows of cells). Animated cells (scene.anims) get unique
    tiles on the over layer and one tile animation each (field/anim.asm: at most 4 per tileset)."""
    from pixel import Canvas
    import gfx
    anim_cells = {}
    for ai, (nm, cells, frames, period) in enumerate(scene.anims):
        for c in cells:
            anim_cells[c] = (ai, nm)
    # the upper layer: the priority 'over' pixels win over the 'mid' ones
    upper = np.where(scene.ovm[..., None], scene.over, scene.mid)
    um = scene.ovm | scene.midm
    sets = []
    tiles_base = list(_tiles(scene.base))
    for _, _, s in tiles_base:
        sets.append((s, 1))
    tiles_over = list(_tiles(upper, um))
    for _, _, s in tiles_over:
        sets.append((s, 1))
    # an animated over tile keeps one palette in every frame: pack the union of its frames
    anim_sets = {}
    for (nm, cells, frames, period) in scene.anims:
        for (cx, cy) in cells:
            for ty in (cy * 16, cy * 16 + 8):
                for tx in (cx * 16, cx * 16 + 8):
                    u = set()
                    for (arr, msk) in frames:
                        arr = np.where(msk[..., None], arr, scene.mid)
                        msk = msk | scene.midm
                        blk = arr[ty:ty + 8, tx:tx + 8].reshape(-1, 3)[msk[ty:ty + 8, tx:tx + 8].reshape(-1)]
                        u |= {tuple(int(v) for v in p) for p in blk}
                    if u:
                        anim_sets[(ty, tx)] = u
                        sets.append((u, 1))
    pals, left = pack_palettes(sets, pins)
    for p in pals:
        ts.palette(p, [(0, 0, 0)] + pals[p])
    cache = {}

    pinned = {c: p for p, cs in (pins or {}).items() for c in cs}

    def assign(s):
        # pinned (colour-cycled) colours: a tile that has them is drawn in their palette, so it cycles; a tile
        # that hasn't never borrows them as a nearest colour, so it holds still (playtest p03: Gallow's lit
        # windows were drawn in the lamp-flame colours and flashed with the lamps)
        k = frozenset(s)
        if k not in cache:
            need = [pinned[c] for c in s if c in pinned]
            if need:
                p = need[0]
                err = sum(0 if c in pals[p] else _d2(c, nearest_in(c, pals[p])) for c in s)
            else:
                p, err = best_palette(s, pals)
            free = [c for c in pals[p] if c not in pinned] or pals[p]
            lut = {c: pals[p].index(c) + 1 if c in pals[p] and (need or c not in pinned)
                   else pals[p].index(nearest_in(c, free)) + 1 for c in s}
            cache[k] = (p, err, lut)
        return cache[k]

    errs = []

    def index_layer(arr, mask, forced=None):
        h, w = arr.shape[:2]
        out = np.zeros((h, w), np.int32)
        for ty in range(0, h, 8):
            for tx in range(0, w, 8):
                blk = arr[ty:ty + 8, tx:tx + 8]
                mb = mask[ty:ty + 8, tx:tx + 8] if mask is not None else np.ones((8, 8), bool)
                if not mb.any():
                    continue
                s = forced.get((ty, tx)) if forced else None
                if s is None:
                    s = {tuple(int(v) for v in p) for p in blk.reshape(-1, 3)[mb.reshape(-1)]}
                p, err, lut = assign(s)
                if err:
                    errs.append(err)
                for y in range(8):
                    for x in range(8):
                        if mb[y, x]:
                            out[ty + y, tx + x] = p * 16 + lut[tuple(int(v) for v in blk[y, x])]
        return out

    ib = index_layer(scene.base, None)
    io = index_layer(upper, um, anim_sets)
    glob = np.zeros((128, 3), np.uint8)
    for p in pals:
        for i, c in enumerate(pals[p]):
            glob[p * 16 + 1 + i] = c
    shown = glob[ib]
    shown[io > 0] = glob[io][io > 0]
    ts.shown = shown                                   # what the PPU will show (palette errors included)
    report(f'{prefix}: palettes {[len(pals[p]) for p in pals]}, {len(left)} colour sets did not fit, '
           f'{len(errs)} tiles drawn with nearest colours (max err {max(errs) if errs else 0})')

    def canvas(a, x, y):
        c = Canvas(16, 16)
        c.px = [[int(v) for v in row] for row in a[y:y + 16, x:x + 16]]
        return c
    def add_cell(nm, lower, upperc, a, pri):
        lo_e = ts._entries(lower)
        if upperc is None:
            up_e = [0, 0, 0, 0]
        else:
            e0 = ts._entries(upperc, False)
            e1 = ts._entries(upperc, True)
            up_e = [e1[i] if pri[i] else e0[i] for i in range(4)]
            for i in range(4):                       # an empty quarter stays tile 0
                qx, qy = (i % 2) * 8, (i // 2) * 8
                if not any(upperc.px[qy + yy][qx + xx] % 16 for yy in range(8) for xx in range(8)):
                    up_e[i] = 0
        ts.metatiles[nm] = [lo_e, up_e, a]
        ts.order.append((nm, lower, upperc))

    names = {}
    grid = []
    for cy in range(scene.ch):
        row = []
        for cx in range(scene.cw):
            x, y = cx * 16, cy * 16
            lo = ib[y:y + 16, x:x + 16]
            up = io[y:y + 16, x:x + 16]
            a = int(scene.attr[cy, cx])
            pri = tuple(bool(scene.ovm[y + ty:y + ty + 8, x + tx:x + tx + 8].any()) for ty in (0, 8) for tx in (0, 8))
            if (cx, cy) in anim_cells:
                nm = f'{prefix}_a{cx}_{cy}'
                add_cell(nm, canvas(ib, x, y), canvas(io, x, y), a, (True,) * 4)
                row.append(nm)
                continue
            key = (lo.tobytes(), up.tobytes() if up.any() else b'', a, pri if up.any() else ())
            if key not in names:
                nm = f'{prefix}{len(names)}'
                names[key] = nm
                add_cell(nm, canvas(ib, x, y), canvas(io, x, y) if up.any() else None, a, pri)
            row.append(names[key])
        grid.append(row)
    # tile animations: the animated cells' over tiles become unique, consecutive tiles
    for (nm, cells, frames, period) in scene.anims:
        first = len(ts.chr) // 32
        chrs = [bytearray() for _ in frames]
        for (cx, cy) in cells:
            ent = []
            for ty in range(2):
                for tx in range(2):
                    x0, y0 = cx * 16 + tx * 8, cy * 16 + ty * 8
                    s = anim_sets.get((y0, x0))
                    p, _, lut = assign(s) if s else (1, 0, {})
                    for f, (arr, msk) in enumerate(frames):
                        loc = []
                        for y in range(8):
                            for x in range(8):
                                if msk[y0 + y, x0 + x]:
                                    loc.append(lut[tuple(int(v) for v in arr[y0 + y, x0 + x])])
                                else:
                                    loc.append(0)
                        chrs[f] += gfx.encode_tile(loc, 4)
                    idx = len(ts.chr) // 32
                    ts.chr += chrs[0][-32:]
                    ts.lookup[('anim', idx)] = idx
                    ent.append(idx | (p << 10) | 0x2000)
            mn = f'{prefix}_a{cx}_{cy}'
            ts.metatiles[mn] = [ts.metatiles[mn][0], ent, ts.metatiles[mn][2]]
        ts.anims.append((first, [bytes(c) for c in chrs], period))
    report(f'{prefix}: {len(names)} distinct cells + {len(anim_cells)} animated, {len(ts.chr) // 32} tiles')
    return grid, pals


def sub_scene(scene, cy0, cy1):
    """Rows cy0..cy1-1 of a scene as a scene of their own (one map's window of a painting that is cut
    into several maps, each with its own tileset). Animations keep the cells inside the window."""
    from types import SimpleNamespace
    y0, y1 = cy0 * CELL, cy1 * CELL
    anims = []
    for (nm, cells, frames, period) in scene.anims:
        inside = [(cx, cy - cy0) for (cx, cy) in cells if cy0 <= cy < cy1]
        if inside:
            anims.append((nm, inside, [(a[y0:y1], m[y0:y1]) for (a, m) in frames], period))
    return SimpleNamespace(base=scene.base[y0:y1], over=scene.over[y0:y1], ovm=scene.ovm[y0:y1],
                           mid=scene.mid[y0:y1], midm=scene.midm[y0:y1], attr=scene.attr[cy0:cy1],
                           cw=scene.cw, ch=cy1 - cy0, w=scene.w, h=y1 - y0, anims=anims)
