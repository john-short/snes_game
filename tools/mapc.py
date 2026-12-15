#!/usr/bin/env python3
"""Map compiler: assets/maps/*.map -> build/maps/maps.asm (+ map ids).

Map file format (sections start with 'name:' lines):
    tileset: village
    music: SONG_VILLAGE          (assembler symbol or number)
    encounters: 0                (encounter group id / symbol)
    name: Brindle                (location name shown on save slots)
    flags: encall save           (encall: encounters on every tile; encrare: half as many; save: can save from menu;
                                 dark night clouds shaft beam storm: see docs/FORMATS.md)
    legend:
      . grass
      T tree_top
    map:
      TTTT....
      T..T....
    npcs:
      <x> <y> <gfx> <dir> <move> <script> [if FLAG | unless FLAG]
    warps:
      <x> <y> <MAP_NAME> <dx> <dy> <dir>
    triggers:
      <x> <y> <script> [if FLAG | unless FLAG]
    signs:
      <x> <y> <script>
    chests:
      <x> <y> <item> [count]       or   <x> <y> gold <amount>
    init: <script>

dir: down up left right ; move: still wander pace_h pace_v face swing (a Deep Clock pendulum, field/clockfx.asm) (+watch: a guard with a sight cone, field/sight.asm)
Legend names refer to metatiles of the tileset (build/gfx/ts_<tileset>.json).
Legend entries may also be 'auto:<group>' (resolved by autotile rules).
"""

import glob
import json
import os
import sys

# the field maps' banks, packed first-fit biggest first (bank map: docs/ARCHITECTURE.md, owned by the
# main build thread). $FC was given to the maps on Dec 15 when $B0-$BF filled.
MAP_BANKS = list(range(0xB0, 0xC0)) + [0xFC]

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

DIRS = {'down': 0, 'up': 1, 'left': 2, 'right': 3}
MOVES = {'still': 0, 'wander': 1, 'pace_h': 2, 'pace_v': 3, 'face': 4, 'chest': 5, 'swing': 6}


class MapError(Exception):
    pass


def enc_sym(v):
    """encounter group: number, ENC_ symbol or bare group name"""
    if v.isdigit() or v.startswith('ENC_'):
        return v
    return 'ENC_' + v.upper()


def rle(data):
    out = bytearray()
    i = 0
    lit = bytearray()

    def flush():
        nonlocal lit
        while lit:
            chunk = lit[:128]
            out.append(len(chunk) - 1)
            out.extend(chunk)
            lit = lit[128:]
    while i < len(data):
        j = i
        while j < len(data) and data[j] == data[i] and j - i < 130:
            j += 1
        run = j - i
        if run >= 3:
            flush()
            out.append(0x80 + run - 3)
            out.append(data[i])
            i = j
        else:
            lit.append(data[i])
            i += 1
    flush()
    return bytes(out)


def unrle(data, n):
    out = bytearray()
    i = 0
    while len(out) < n:
        b = data[i]
        i += 1
        if b < 0x80:
            out += data[i:i + b + 1]
            i += b + 1
        else:
            out += bytes([data[i]]) * (b - 0x80 + 3)
            i += 1
    return bytes(out)


def parse(path):
    sections = {}
    cur = None
    for raw in open(path):
        line = raw.rstrip('\n')
        if line.strip().startswith('#') and cur != 'map':
            continue
        if line and not line[0].isspace() and ':' in line and line.split(':')[0].isidentifier():
            key, _, rest = line.partition(':')
            cur = key.strip()
            sections[cur] = [rest.strip()] if rest.strip() else []
        elif cur is not None:
            if cur == 'map':
                if line.strip():
                    sections[cur].append(line.strip())
            elif line.strip():
                sections[cur].append(line.strip())
    return sections


def cond(tokens, where):
    if not tokens:
        return '0'
    if len(tokens) != 2 or tokens[0] not in ('if', 'unless'):
        raise MapError(f'{where}: bad condition {tokens}')
    flag = tokens[1]
    if not (flag.startswith('F_') or flag[0].isdigit()):
        flag = 'F_' + flag                 # script flag symbols are F_<NAME>
    if tokens[0] == 'if':
        return flag
    return f'{flag} | $8000'


# terrain joins: a terrain treats these legend names as 'same' when auto-tiling
JOINS = {
    'isle': {'isle', 'isle_b'},
    'water': {'water', 'sea', 'dock', 'dock_h', 'dock_post', 'water_plain', 'bridge_v', 'bridge_h'},
    'sea': {'sea', 'water', 'dock', 'dock_h', 'dock_post', 'water_plain', 'bridge_v', 'bridge_h',
            'pier', 'pier_h'},
    'path': {'path', 'door', 'porch', 'stairs', 'cobble', 'sand', 'pave', 'steps'},
    'cobble': {'cobble', 'path', 'pave', 'cobble_sht'},
    'sand': {'sand', 'tideline', 'wet', 'wet_b', 'wet_c', 'pave', 'pier', 'pier_h', 'path'},
    'hill': {'hill', 'hill_b', 'steps', 'steps2', 'pave'},
    'mud': {'mud', 'mud2', 'mud3', 'pier', 'pier_h'},
    # seabed: island plateaus; explicit stairs and the cave mouth sit in the face rows
    'isle': {'isle', 'isle_b', 'steps', 'steps2', 'cave_mouth', 'cave_mouth2'},
    # port: quay paving variants, and face pieces placed by hand (ladders, rings)
    'quay': {'quay', 'quay_b', 'quay_c', 'quay_sh', 'quay_sht', 'cobble', 'cobble_sht', 'steps', 'steps2', 'ladder', 'ladder2',
             'ring_face', 'quay_face', 'quay_face2'},
    # wreck: bulkhead features placed by hand in the face rows
    'wall': {'wall', 'window', 'window2', 'window_r', 'window_r2', 'window_g', 'window_g2', 'arch', 'arch2',
             'niche', 'niche2', 'plaque', 'plaque2', 'gdoor_0', 'gdoor_1', 'gdoor2_0', 'gdoor2_1',
             'rose_0', 'rose_1', 'rose_2', 'rose2_0', 'rose2_1', 'rose2_2'},
    # veil: marble buildings and archive walls; features placed by hand in the face rows
    'stone': {'stone', 'ivy', 'ivy2', 'window', 'window2', 'window_lit', 'window_lit2', 'window_ivy', 'window_ivy2',
              'door', 'door2', 'shop', 'shop2', 'arch', 'arch2', 'arch_in', 'arch_in2', 'banner', 'banner2',
              'vplaque', 'vplaque2', 'chart', 'chart2', 'shelf', 'shelf2', 'shelf_b', 'shelf_b2', 'shelf_l',
              'shelf_l2', 'cards', 'cards2', 'gears', 'gears2', 'gears_lit', 'gears_lit2',
              'gate_0', 'gate_1', 'gate2_0', 'gate2_1'},
    'hull': {'hull', 'breach', 'breach2', 'porthole', 'porthole2'},
}

MAX_MT = 512

QUADS = ((0, -1, -1, 0), (1, -1, 1, 0), (2, 1, -1, 0), (3, 1, 1, 0))  # (index, dy, dx)


def apply_faces(grid, ts_data):
    """Terrains with a '<name>_face' metatile get cliff faces on cells whose
    southern neighbour is open ground ('_l'/'_r'/'_lr' when the sides are open).
    With a '<name>_face2' metatile the face is two cells tall: the cell above
    the face becomes its upper half. Ground cells right below a face become
    their shadowed variant (tileset 'shadows': ground -> shaded ground)."""
    mtd = ts_data['metatiles']
    shadows = ts_data.get('shadows', {})
    h, w = len(grid), len(grid[0])
    out = [row[:] for row in grid]
    for t in ts_data['terrains']:
        if t + '_face' not in mtd:
            continue
        joins = JOINS.get(t, {t})
        tall = t + '_face2' in mtd

        def sides(x, y):
            le = x > 0 and grid[y][x - 1] not in joins
            re_ = x < w - 1 and grid[y][x + 1] not in joins
            return '_lr' if le and re_ else '_l' if le else '_r' if re_ else ''

        for y in range(h - 1):
            for x in range(w):
                if grid[y][x] != t or grid[y + 1][x] in joins:
                    continue
                sd = sides(x, y)
                # drawn variants ('<face>@1', '@2' ...) picked per column
                nv = 1 + sum(1 for k in range(1, 8) if f'{t}_face{sd}@{k}' in mtd)
                v = ((x * 73856093) ^ (y * 19349663)) % 97 % nv
                vs = f'@{v}' if v else ''
                out[y][x] = t + '_face' + sd + vs
                if tall and y > 0 and grid[y - 1][x] == t:
                    s2 = sides(x, y - 1)
                    out[y - 1][x] = t + '_face2' + s2 + (vs if f'{t}_face2{s2}{vs}' in mtd else '')
                g = grid[y + 1][x]
                if g in shadows:
                    out[y + 1][x] = shadows[g]
        if t + '_dl1' in mtd:
            diagonal_faces(grid, out, t, joins)
    return out


def diagonal_faces(grid, out, t, joins):
    """45-degree walls: a face cell on a staircase (open beside it and below,
    the plateau continuing one cell down on the other side and one cell up on
    the open side) becomes the foot piece '<t>_d?3', and the cells one and two
    steps up-across along the diagonal become pieces 2 and 1. 'dl' = wall
    running down-left (open to the right), 'dr' = its mirror. Single steps
    keep the classic faces."""
    h, w = len(grid), len(grid[0])

    def solid(x, y):
        return 0 <= x < w and 0 <= y < h and grid[y][x] in joins

    def stair(x, y, sx):                    # sx = +1: open to the right (dl)
        return (solid(x, y) and not solid(x, y + 1) and not solid(x + sx, y)
                and solid(x - sx, y + 1) and solid(x + sx, y - 1) and solid(x - sx, y))

    for sx, nm in ((1, 'dl'), (-1, 'dr')):
        cells = [(x, y) for y in range(2, h - 1) for x in range(w) if stair(x, y, sx)]
        cs = set(cells)
        for (x, y) in cells:
            if (x - sx, y + 1) not in cs and (x + sx, y - 1) not in cs:
                continue                    # a lone step
            out[y][x] = f'{t}_{nm}3'
            out[y + 1][x] = grid[y + 1][x]  # no blocky shadow under the slanted foot
            for (ax, ay, piece) in ((x, y - 1, 2), (x - sx, y, 2), (x, y - 2, 1), (x - sx, y - 1, 1),
                                    (x - 2 * sx, y, 1)):
                if solid(ax, ay) and not out[ay][ax].startswith(f'{t}_{nm}3'):
                    if piece == 1 and out[ay][ax].startswith(f'{t}_{nm}2'):
                        continue
                    out[ay][ax] = f'{t}_{nm}{piece}'


def resolve_overlays(grid, ts_data):
    """Overlay objects (tileset 'bases') stand on whatever ground surrounds them.
    Returns (ground, objects): ground has every overlay cell replaced by the
    most common ground among its neighbours (falling back to the object's own
    base); objects maps (x, y) -> overlay metatile name."""
    bases = ts_data.get('bases', {})
    mtd = ts_data['metatiles']
    terr = ts_data['terrains']
    h, w = len(grid), len(grid[0])
    ground = [row[:] for row in grid]
    objects = {}
    todo = []
    for y in range(h):
        for x in range(w):
            if grid[y][x] in bases:
                objects[(x, y)] = grid[y][x]
                if grid[y][x] in terr:          # upper terrain: always its own base
                    ground[y][x] = bases[grid[y][x]]
                    continue
                ground[y][x] = None
                todo.append((x, y))
    canon = ts_data.get('canon', {})

    def solid(nm):
        return bool((terr[nm]['attr'] if nm in terr else mtd[nm][2]) & 1)

    def is_ground(nm, want_solid):
        # plain cells (no upper layer) of the same kind as the object's base:
        # floor objects stand on floors, wall decorations hang on walls
        if nm is None:
            return False
        if nm in terr:
            return not terr[nm].get('upper') and solid(nm) == want_solid
        m = mtd.get(nm)
        return m is not None and not any(m[1]) and solid(nm) == want_solid

    while todo:
        left = []
        for (x, y) in todo:
            votes = {}
            ws = solid(bases[objects[(x, y)]])
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and is_ground(ground[ny][nx], ws):
                    g = canon.get(ground[ny][nx], ground[ny][nx])
                    votes[g] = votes.get(g, 0) + (2 if g in terr else 1) * (3 if dy == 0 else 2)
            if votes:
                own = bases[objects[(x, y)]]
                best = max(votes.items(), key=lambda kv: (kv[1], kv[0] == own))[0]
                ground[y][x] = best
            else:
                left.append((x, y))
        if len(left) == len(todo):
            for (x, y) in left:
                ground[y][x] = bases[objects[(x, y)]]
            break
        todo = left
    return ground, objects


def auto_cases(cells, same, has=lambda nm, case: False):
    """Quadrant cases for auto-tiled cells: {(x, y): terrain} -> {(x, y): [4 cases]}.
    First the classic five (full/inner/hedge/vedge/outer), then 45-degree runs:
    an 'outer' corner whose two neighbours along the slant (one cell across
    and one back) are the same terrain becomes 'dout', the edge pieces either
    side of it become 'dh'/'dv' (a slanted boundary from the cell edge to the
    centre), and the concave steps it leaves in the neighbours 'dinner'.
    Optional corner cases that a terrain may supply (else 'outer' is drawn):
    's2out' the outer corner of a 2:1 stair (runs 2 across per row), 's1out'
    of a 1:2 stair (1 across per 2 rows), 'dhout_a'/'dhout_b' an outer corner
    where a 45-degree run meets a straight edge (the run continues only on the
    across-down / across-up side). Quadrant qi is the corner (dx, dy) of QUADS:
    the open side faces (dx, dy). When the terrain supplies the case (has),
    the cell's edge quadrants beside it become '<case>_h' / '<case>_v' (else
    hedge/vedge) and the neighbours' matching inner steps 'dinner'."""
    out = {}
    for (x, y), nm in cells.items():
        cs = []
        for qi, dy, dx, _ in QUADS:
            v = same(nm, x, y + dy)
            hz = same(nm, x + dx, y)
            dg = same(nm, x + dx, y + dy)
            if v and hz:
                cs.append('full' if dg else 'inner')
            elif v:
                cs.append('vedge')
            elif hz:
                cs.append('hedge')
            else:
                cs.append('outer')
        out[(x, y)] = cs
    # quadrant index of the corner (dx, dy) and of its mirror images
    qidx = {(dx, dy): qi for qi, dy, dx, _ in QUADS}
    for (x, y), nm in cells.items():
        cs = out[(x, y)]
        for qi, dy, dx, _ in QUADS:
            if cs[qi] != 'outer':
                continue
            # the run continues one cell across (away from this corner
            # horizontally, toward it vertically) and one cell down/up
            a, b = same(nm, x - dx, y + dy), same(nm, x + dx, y - dy)
            if not (a and b):
                # optional pieces (fall back to 'outer', see pick_piece): the
                # corner of a 2:1 or 1:2 stair, or a diagonal meeting a straight edge
                if not a and same(nm, x - 2 * dx, y + dy) and same(nm, x + 2 * dx, y - dy):
                    case = 's2out'                   # 2 across per 1 down
                elif a and same(nm, x + dx, y - 2 * dy):
                    case = 's1out'                   # 1 across per 2 down
                elif a:
                    case = 'dhout_a'                 # the slant continues across-down only
                elif b:
                    case = 'dhout_b'                 # the slant continues across-up only
                else:
                    continue
                cs[qi] = case
                if has(nm, case):                    # its edges and the neighbours' steps follow the slant
                    hq, vq = qidx[(-dx, dy)], qidx[(dx, -dy)]
                    if cs[hq] == 'hedge':
                        cs[hq] = case + '_h'
                    if cs[vq] == 'vedge':
                        cs[vq] = case + '_v'
                    for nx, ny in ((x - dx, y), (x, y - dy)):
                        n = out.get((nx, ny))
                        if n is not None and cells.get((nx, ny)) == nm and n[qi] == 'inner':
                            n[qi] = 'dinner'
                continue
            hq, vq = qidx[(-dx, dy)], qidx[(dx, -dy)]
            if cs[hq] != 'hedge' or cs[vq] != 'vedge':
                continue
            cs[qi], cs[hq], cs[vq] = 'dout', 'dh', 'dv'
            for nx, ny in ((x - dx, y), (x, y - dy)):
                n = out.get((nx, ny))
                if n is not None and cells.get((nx, ny)) == nm and n[qi] == 'inner':
                    n[qi] = 'dinner'
    return out


def pick_piece(t, case, x, y, qi):
    """Tile entry for one quadrant: falls back to the classic cases when the
    terrain has no 45-degree pieces, and picks an edge variant by position."""
    if case not in t:
        if case.endswith(('_h', '_v')):
            case = 'hedge' if case.endswith('_h') else 'vedge'
        else:
            case = {'dh': 'hedge', 'dv': 'vedge', 'dout': 'outer', 'dinner': 'inner', 's2out': 'outer',
                    's1out': 'outer', 'dhout_a': 'outer', 'dhout_b': 'outer'}[case]
    if case + '@1' in t:
        nv = 1 + sum(1 for k in t if k.startswith(case + '@'))
        v = ((x * 73856093) ^ (y * 19349663)) % 97 % nv   # one variant per cell keeps metatiles few
        if v:
            case = f'{case}@{v}'
    return t[case][qi]


def cell_grid(name, grid, ts_data):
    """Final (lower4, upper4, attr) per cell after overlays, faces and auto-tiling."""
    add_mirrored(grid, ts_data)
    mtd = ts_data['metatiles']
    terr = ts_data['terrains']
    ground, objects = resolve_overlays(grid, ts_data)
    # ground patterns (tileset 'patterns'): every member cell, including the
    # ground resolved under an overlay, becomes the block cell for its position
    for pat in ts_data.get('patterns', {}).values():
        members, pw, ph, names = set(pat['members']), pat['w'], pat['h'], pat['names']
        mirror = pat.get('mirror', False)
        alts = pat.get('alts', {})
        for y in range(len(ground)):
            for x in range(len(ground[0])):
                if ground[y][x] in members:
                    bx = x // pw
                    # 'mirror': block columns chosen by a hash are laid mirrored
                    # left-right (seamless: a mirrored block meets its
                    # neighbours edge to matching edge; same choice down a
                    # column so the vertical joins still match). Breaks the
                    # exact repeat for no tiles (art-r7).
                    if mirror and ((bx * 2654435761) >> 7) & 1:
                        ground[y][x] = names[(y % ph) * pw + (pw - 1 - x % pw)] + '~h'
                    else:
                        nm = names[(y % ph) * pw + x % pw]
                        # 'alts': an alternate fill of the block (same edge
                        # cells, so any mix is seamless), taken per block where
                        # a hash of the block position says so
                        by = y // ph
                        if nm in alts and (((bx * 73856093) ^ (by * 19349663)) * 2654435761 >> 9) & 1:
                            nm = alts[nm]
                        ground[y][x] = nm
        add_mirrored(ground, ts_data)
    # upper terrains with faces (cave rock): faces replace the overlay
    faced = {(x, y): ob for (x, y), ob in objects.items() if ob in terr and ob + '_face' in mtd}
    for (x, y), ob in faced.items():
        ground[y][x] = ob
    ground = apply_faces(ground, ts_data)
    for (x, y), ob in faced.items():
        if ground[y][x] == ob:
            ground[y][x] = ts_data['bases'][ob]
        else:
            del objects[(x, y)]
    h, w = len(ground), len(ground[0])

    def same(t, x, y):
        if not (0 <= x < w and 0 <= y < h):
            return True
        g = ground[y][x]
        if g in JOINS.get(t, {t}):
            return True
        # slanted face pieces carry the plateau top in their corner: the
        # plateau beside them is interior, not an edge (no rim staircase)
        # (and 2:1 / 1:2 trail edge cells are the trail itself)
        return g.startswith((t + '_dl', t + '_dr', t + '_s1', t + '_s2'))

    def same_orig(t, x, y):
        if not (0 <= x < w and 0 <= y < h):
            return True
        return grid[y][x] in JOINS.get(t, {t})

    def has(nm, case):
        return case in terr[nm]

    low_cases = auto_cases({(x, y): ground[y][x] for y in range(h) for x in range(w)
                            if ground[y][x] in terr}, same, has)
    up_cases = auto_cases({p: ob for p, ob in objects.items() if ob in terr}, same_orig, has)
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            nm = ground[y][x]
            if nm in terr:
                t = terr[nm]
                lo = [pick_piece(t, c, x, y, qi) for qi, c in enumerate(low_cases[(x, y)])]
                up, at = [0, 0, 0, 0], t['attr']
            elif nm in mtd:
                lo, up, at = mtd[nm]
            else:
                raise MapError(f'{name}: unknown metatile {nm!r}')
            ob = objects.get((x, y))
            if ob and ob in terr:
                # upper terrain: auto-tile on BG1 against the original grid
                t = terr[ob]
                up = [pick_piece(t, c, x, y, qi) for qi, c in enumerate(up_cases[(x, y)])]
                at = t['attr'] | (at & ~0x1F & 0xFF)
            elif ob:
                _, up, oat = mtd[ob]
                at = oat | (at & ~0x1F & 0xFF)
            row.append((tuple(lo), tuple(up), at))
        out.append(row)
    return out


def build_cells(name, grid, ts_data):
    table = []
    index = {}
    data = []
    for row in cell_grid(name, grid, ts_data):
        for key in row:
            if key not in index:
                index[key] = len(table)
                table.append((list(key[0]), list(key[1]), key[2]))
            data.append(index[key])
    if len(table) > MAX_MT:
        raise MapError(f'{name}: {len(table)} unique metatiles (max {MAX_MT})')
    # two planes: low bytes, then high bytes (the engine keeps them $8000 apart)
    return bytes(v & 0xFF for v in data) + bytes(v >> 8 for v in data), table


def hflip_quad(q):
    """A metatile's four tile words (TL TR BL BR) mirrored left-right."""
    return [q[1] ^ 0x4000 if q[1] else 0, q[0] ^ 0x4000 if q[0] else 0,
            q[3] ^ 0x4000 if q[3] else 0, q[2] ^ 0x4000 if q[2] else 0]


def add_mirrored(grid, ts_data):
    """Cells named '<metatile>~h' (mapkit.pic(..., flip=True)) use that
    metatile mirrored left-right: new metatile entries, no new tiles."""
    mtd, bases = ts_data['metatiles'], ts_data.setdefault('bases', {})
    for row in grid:
        for nm in row:
            if nm and nm.endswith('~h') and nm not in mtd:
                lo, up, at = mtd[nm[:-2]]
                mtd[nm] = [hflip_quad(lo), hflip_quad(up), at]
                if nm[:-2] in bases:
                    bases[nm] = bases[nm[:-2]]


def compile_map(path, autotile=None):
    name = os.path.splitext(os.path.basename(path))[0]
    s = parse(path)
    ts = s['tileset'][0]
    ts_data = json.load(open(os.path.join(ROOT, 'build', 'gfx', f'ts_{ts}.json')))
    legend = {}
    for entry in s.get('legend', []):
        ch, mt = entry[0], entry[1:].strip()
        legend[ch] = mt
    rows = s['map']
    w = max(len(r) for r in rows)
    h = len(rows)
    grid = [[legend.get(r[x] if x < len(r) else ' ', None) for x in range(w)] for r in rows]
    # 'a|b|c' legend entries pick a variant per cell (stable pseudo-random)
    for y in range(h):
        for x in range(w):
            v = grid[y][x]
            if v and '|' in v:
                opts = v.split('|')
                grid[y][x] = opts[((x * 73856093) ^ (y * 19349663)) % 97 % len(opts)]
    for y in range(h):
        for x in range(w):
            if grid[y][x] is None:
                ch = rows[y][x] if x < len(rows[y]) else ' '
                raise MapError(f'{name}: no legend for {ch!r} at {x},{y}')
    data, mts = build_cells(name, grid, ts_data)
    packed = rle(bytes(data))
    assert w * h <= 0x4000, f'{name}: map too large'
    assert unrle(packed, 2 * w * h) == bytes(data)

    a = []
    lab = f'Map_{name}'
    a.append(f'{lab}:')
    fl = 0
    for f in ' '.join(s.get('flags', [''])).split():
        fl |= {'encall': 1, 'save': 2, 'dark': 4, 'night': 8, 'clouds': 16, 'shaft': 32, 'beam': 64, 'fog': 128, 'storm': 256, 'caustic': 512, 'aurora': 1024, 'encrare': 2048, 'early': 4096}[f]
    a.append(f' .db {w}, {h}, TS_{ts.upper()}, {s.get("music", ["0"])[0]}, {enc_sym(s.get("encounters", ["0"])[0])}, {fl & 255}')
    a.append(f' .dl {lab}_rle, {lab}_npcs, {lab}_warps, {lab}_trigs, {lab}_signs')
    init = s.get('init', [None])[0]
    a.append(f' .dw {("SCR_" + init) if init else 0}')
    a.append(f' .dl {lab}_mt, {lab}_attr')
    a.append(f' .dw {len(mts)}')
    a.append(f' .db {fl >> 8}')  # +31 flags high byte (storm 256)
    # npcs (chests become NPCs using the chest sprite; their flag means "opened")
    npcs = list(s.get('npcs', []))
    for i, ch in enumerate(s.get('chests', [])):
        t = ch.split()
        npcs.append(f'{t[0]} {t[1]} chest down chest chest_{name}_{i} if F_CHEST_{name.upper()}_{i}')
    a.append(f'{lab}_npcs:\n .db {len(npcs)}')
    for n in npcs:
        t = n.split()
        x, y, gfx, d, mv, scr = t[:6]
        mvv = MOVES[mv.split('+')[0]] | (0x80 if mv.endswith('+watch') else 0)
        a.append(f' .db {x}, {y}, SPR_{gfx.upper()}, {DIRS[d]}, {mvv}')
        a.append(f' .dw {cond(t[6:], name)}, {"SCR_" + scr if scr != "-" else 0}')
    warps = s.get('warps', [])
    a.append(f'{lab}_warps:\n .db {len(warps)}')
    for wp in warps:
        t = wp.split()
        x, y, dest, dx, dy, d = t
        a.append(f' .db {x}, {y}\n .dw MAP_{dest.upper()}\n .db {dx}, {dy}, {DIRS[d]}')
    trigs = s.get('triggers', [])
    a.append(f'{lab}_trigs:\n .db {len(trigs)}')
    for tr in trigs:
        t = tr.split()
        x, y, scr = t[:3]
        a.append(f' .db {x}, {y}\n .dw {cond(t[3:], name)}, SCR_{scr}')
    signs = s.get('signs', [])
    a.append(f'{lab}_signs:\n .db {len(signs)}')
    for sg in signs:
        t = sg.split()
        x, y, scr = t
        a.append(f' .db {x}, {y}\n .dw SCR_{scr}')
    a.append(f'{lab}_mt:')
    for lo, up, at in mts:
        a.append(' .dw ' + ', '.join(f'${v:04X}' for v in lo + up))
    a.append(f'{lab}_attr:')
    a.append(' .db ' + ', '.join(str(at) for _, _, at in mts))
    a.append(f'{lab}_rle:')
    for i in range(0, len(packed), 32):
        a.append(' .db ' + ', '.join(str(b) for b in packed[i:i + 32]))
    size = 32 + 17 * len(mts) + 1 + 9 * len(npcs) + 1 + 7 * len(warps) + 1 + 6 * len(trigs) + 1 + 4 * len(signs) + len(packed)   # header: 6 + 15 + 2 + 6 + 2 + 1 (flags high byte) = 32
    return name, '\n'.join(a) + '\n', size


def chest_scripts():
    """Event scripts for every map's chests (build/scripts/gen_chests.evt)."""
    sys.path.insert(0, os.path.join(HERE, 'data'))
    import gamedata
    names = {v: k for k, v in gamedata.ITEM_IDS.items()}
    out = ['# generated by tools/mapc.py --evt']
    for p in sorted(glob.glob(os.path.join(ROOT, 'assets', 'maps', '*.map'))):
        name = os.path.splitext(os.path.basename(p))[0]
        for i, ch in enumerate(parse(p).get('chests', [])):
            t = ch.split()
            flag = f'CHEST_{name.upper()}_{i}'
            out.append(f'script chest_{name}_{i}')
            out.append(f'  if {flag} -> empty')
            out.append('  sfx chest')
            out.append('  face self up')
            out.append(f'  setflag {flag}')
            if t[2] == 'gold':
                out.append(f'  gold {int(t[3])}')
                out.append(f'  text "Found {int(t[3])} gold!"')
            else:
                n = int(t[3]) if len(t) > 3 else 1
                iname = names[gamedata.item_id(t[2])]
                out.append(f'  give {t[2]} {n}')
                out.append(f'  text "Found {iname}{" x" + str(n) if n > 1 else ""}!"')
            out.append('  end')
            out.append('empty:')
            out.append('  text "The chest is empty."')
            out.append('  end')
            out.append('')
    d = os.path.join(ROOT, 'build', 'scripts')
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'gen_chests.evt'), 'w').write('\n'.join(out) + '\n')


def main():
    if '--evt' in sys.argv:
        chest_scripts()
        return
    outdir = os.path.join(ROOT, 'build', 'maps')
    os.makedirs(outdir, exist_ok=True)
    try:
        from autotile import autotile
    except ImportError:
        autotile = None
    paths = sorted(glob.glob(os.path.join(ROOT, 'assets', 'maps', '*.map')))
    ids = []
    names = []
    bodies = []
    sizes = []
    mt_owner = {}
    for p in paths:
        name, asm, size = compile_map(p, autotile)
        names.append(' '.join(parse(p).get('name', [name.title()])))
        ids.append(name)
        # maps that share a metatile table (ep_* ending copies of towns) point at the first copy's
        # table: the header holds long pointers, so the copy may sit in another bank (saves ~41 KB)
        lab = f'Map_{name}'
        i, j = asm.index(f'{lab}_mt:'), asm.index(f'{lab}_rle:')
        key = asm[i:j].replace(lab, 'X')
        if key in mt_owner:
            first = mt_owner[key]
            asm = asm[:i] + asm[j:]
            asm = asm.replace(f' .dl {lab}_mt, {lab}_attr', f' .dl Map_{first}_mt, Map_{first}_attr')
            size -= 17 * key.count('\n .dw ')
        else:
            mt_owner[key] = name
        bodies.append(asm)
        sizes.append(size)
    with open(os.path.join(outdir, 'map_ids.inc'), 'w') as f:
        for i, n in enumerate(ids):
            f.write(f'MAP_{n.upper()} = {i}\n')
        f.write(f'MAP_COUNT = {len(ids)}\n')
    bank = MAP_BANKS[0]
    with open(os.path.join(outdir, 'maps.asm'), 'w') as f:
        f.write(f'.org ${bank:02X}8000\nMapTable:\n')
        for n in ids:
            f.write(f' .dl Map_{n}\n')
        f.write('MapNameTable:\n')
        for n in ids:
            f.write(f' .dw MapName_{n} & $FFFF\n')
        for n, nm in zip(ids, names):
            f.write(f'MapName_{n}:\n .db "{nm}", 0\n')
        # first-fit, biggest first: in file order a map that just misses the room left in a bank
        # opened a new bank and wasted the rest (the maps crept into $BF, where scripts start)
        free = [0x8000 - (3 * len(ids) + sum(len(x) + 3 for x in names))]
        placed = [[]]
        for k in sorted(range(len(bodies)), key=lambda k: -sizes[k]):
            b = next((i for i, fr in enumerate(free) if fr >= sizes[k]), None)
            if b is None:
                if len(free) == len(MAP_BANKS):
                    raise SystemExit(f'mapc: the maps need more than {len(MAP_BANKS)} banks (MAP_BANKS): '
                                     'ask the main build thread for a bank, or LZ-pack the map bodies')
                free.append(0x8000)
                placed.append([])
                b = len(free) - 1
            free[b] -= sizes[k]
            placed[b].append(k)
        for i, ks in enumerate(placed):
            if i:
                f.write(f'.org ${MAP_BANKS[i]:02X}8000\n')
            for k in sorted(ks):
                f.write(bodies[k])
        bank = MAP_BANKS[len(placed) - 1]     # past $BF scriptc starts in its first spill bank
    with open(os.path.join(outdir, 'last_bank'), 'w') as f:     # scriptc starts in the next bank
        f.write(str(bank))
    print(f'maps: {len(ids)} compiled (banks ' + ', '.join(f'${b:02X}' for b in MAP_BANKS[:len(placed)]) + ')')


if __name__ == '__main__':
    try:
        main()
    except MapError as e:
        print(f'error: {e}', file=sys.stderr)
        sys.exit(1)
