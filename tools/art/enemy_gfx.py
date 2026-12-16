#!/usr/bin/env python3
"""Render every enemy picture and convert it to SNES 4bpp tiles.

Output build/gfx/enemies.asm:
  EnemyGfxTable (16 bytes per picture): .dl tiles (LZR chunks, tools/lzr.py), .dw raw tile bytes, .db w, h (tiles),
                                        .dl palette (32 bytes), .dl map, .db fly, pendulum pivot, k
  map: w*h words, tile index relative to the picture | flip bits, $FFFF = empty.
Also writes build/gfx/enemy_ids.inc (EGFX_* constants) and returns the art order
for datac.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'data'))

import gfx  # noqa: E402
import lzr  # noqa: E402
import enemy_art  # noqa: E402
import painted  # noqa: E402
from enemies import ENEMIES  # noqa: E402

BANKS = [0x91, 0x92, 0x93, 0xA6]   # LZR-packed since Dec 15 ($A7 went back to the bank map)
FIRST_BANK = BANKS[0]

# pictures whose hit flash leaves the first colours alone (ink, and the arms' mantle 2-4: painted_ch8._warden_arm)
FLASH_FROM = {f'warden_arm:{k}': 5 for k in ('brass', 'frost', 'iron', 'glass')}


# pictures that hover: their ground shadow is small and drawn below them
FLYERS = {'bat', 'gull', 'harpy', 'moth', 'owl', 'wisp', 'ghost', 'jelly', 'drone', 'imp',
          'roc_boss', 'wraith_boss', 'ray', 'crystal_boss'}


def art_list():
    seen = []
    for e in ENEMIES:
        if e['art'] not in seen:
            seen.append(e['art'])
    return seen


_RENDER = {}
_LOOKUP = {}     # art -> its own tiles' keys -> index (poses read their base's and earlier poses')
_NTILES = {}


def _render(art):
    if art not in _RENDER:
        if art in painted.PAINTED:
            _RENDER[art] = painted.PAINTED[art]()
        else:
            sc = enemy_art.build(art)
            _RENDER[art] = (sc.render(), sc.palette)
    return _RENDER[art]


def pose_arts():
    """Attack-pose pictures (painted.POSES), after every base picture in the gfx order."""
    return [q for b in art_list() for q in painted.POSES.get(b, [])]


def _pose_set(art):
    for b, ps in painted.POSES.items():
        if art == b or art in ps:
            return [b] + ps
    return [art]


def convert(art):
    if art == 'm7:face':                      # the Warden's Mode 7 face: the clock picture's colours
        import m7_clock
        return m7_clock.placeholder(art)
    if art.startswith('m7:'):                 # Mode 7 battle: an empty picture with the lens's colours
        import m7_argus
        return m7_argus.placeholder(art)
    c, palette = _render(art)
    if art in painted.POSES or any(art in v for v in painted.POSES.values()):
        palette = _render(_pose_set(art)[0])[1]   # a pose shares its base picture's palette slot
    # crop to bounding box, padded to 8x8 tiles (keep bottom edge, centre horizontally)
    # (a picture with attack poses: the box of all of them, so they swap in place)
    xs, ys = [], []
    for a_ in _pose_set(art):
        cc = _render(a_)[0]
        xs += [x for y in range(cc.h) for x in range(cc.w) if cc.px[y][x]]
        ys += [y for y in range(cc.h) for x in range(cc.w) if cc.px[y][x]]
    x0, x1, y0, y1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1
    w = (x1 - x0 + 7) // 8 * 8
    h = (y1 - y0 + 7) // 8 * 8
    ox = x0 - (w - (x1 - x0)) // 2
    oy = y1 - h
    grid = [[c.get(ox + x, oy + y) if 0 <= ox + x < c.w and 0 <= oy + y < c.h else 0
             for x in range(w)] for y in range(h)]
    tiles = []
    lookup = {}
    entries = []
    base = 0
    pset = _pose_set(art)
    if art != pset[0]:
        # a pose (sprite review r8): it reuses its base picture's tiles and the earlier poses' new ones, and
        # carries only its own new tiles; map indices count from the base picture's first tile (BtPlacePoses
        # loads each pose's new tiles right after the ones before it)
        for prev in pset[:pset.index(art)]:
            for k, v in _LOOKUP[prev].items():
                lookup.setdefault(k, v)
            base += _NTILES[prev]
    for _, _, px in gfx.tiles_of(grid):
        if not any(px):
            entries.append(0xFFFF)
            continue
        key = tuple(px)
        found = None
        if key in lookup:
            found = (lookup[key], 0)
        else:
            for fl, fx in ((1, gfx.hflip(px)), (2, gfx.vflip(px)), (3, gfx.vflip(gfx.hflip(px)))):
                if tuple(fx) in lookup:
                    found = (lookup[tuple(fx)], fl)
                    break
        if found is None:
            lookup[key] = base + len(tiles)
            tiles.append(gfx.encode_tile(px, 4))
            found = (base + len(tiles) - 1, 0)
        idx, fl = found
        entries.append(idx | (0x4000 if fl & 1 else 0) | (0x8000 if fl & 2 else 0))
    _LOOKUP[art] = {k: v for k, v in lookup.items() if v >= base}
    _NTILES[art] = len(tiles)
    pal = palette + [(0, 0, 0)] * (16 - len(palette))
    import painted_ch8
    pend = (0, 0)
    if art in painted_ch8.PENDULUM:               # a swinging part (bt_motion): pivot line in the tile grid
        pv, k = painted_ch8.PENDULUM[art]
        pend = (pv - oy, k)
    elif art in painted.SWAY:                     # a sway above the hips (bt_motion mode 3): pivot, $80 | k
        frac = painted.SWAY[art]
        pv = int(round(h * frac))
        k = max(2, min(12, round(3 * 512 / (8 * pv))))   # the head leans ~3 px at the top of the beat
        pend = (pv, 0x80 | k)
    opaque = [(x, y) for y in range(h) for x in range(w) if grid[y][x]]   # datac.layout keeps these off the party
    return dict(tiles=b''.join(tiles), map=entries, w=w // 8, h=h // 8,
                pal=gfx.palette_bytes(pal), ntiles=len(tiles), pend=pend, opaque=opaque)


def VERSE_PALS(art):
    """Orla sung (Ch8 art r15 P1-2: no visible progress across the Sing turns): 4 palettes after her own,
    one per verse sung (bt_draw BtEnemyPalPtr adds bt_verse * 32): her cold light warms toward skin and
    the brass of her hair brightens, a quarter of the way per verse."""
    import painted
    from pixel import hexcol
    c, pal = painted.PAINTED[art]()
    pal = [tuple(v) for v in pal] + [(0, 0, 0)] * (16 - len(pal))
    # sprite review r7 (the r6 long-way hue passed through pink: read as a costume change): never magenta.
    # Ch8 art r24 (the halfway blend of blue and parchment was a dead grey): one hand-picked colour per verse for
    # her light (12 lit, 13 highlight, 14 shade): ice, pale dawn, straw, lamp gold. Each step stays saturated.
    VERSE = [
        # (Ch8 art r31: her skin, 9 shade and 10 mid, warms with the gown: cool and pale at the start, lamp-lit gold)
        {12: '#cce8f4', 13: '#f4fcff', 14: '#8cb8d4', 9: '#a88c88', 10: '#e8ccc0'},   # verse 1: brighter ice
        {12: '#f4e6c8', 13: '#fffaf0', 14: '#d8b890', 9: '#b08870', 10: '#f0d0b4'},   # verse 2: clean cream
        {12: '#fcd890', 13: '#fff4d0', 14: '#e8a858', 9: '#b87c58', 10: '#f4c8a0'},   # verse 3: straw
        {12: '#ffc870', 13: '#fff0c0', 14: '#e89048', 9: '#c07848', 10: '#f8c088'},   # verse 4: lamp gold
    ]
    out = b''
    for v in VERSE:
        q = [hexcol(v[i]) if i in v else pal[i] for i in range(16)]
        out += gfx.palette_bytes(q)
    return out


def db(data, per=32):
    return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per])
                     for i in range(0, len(data), per))


def main():
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)
    arts = art_list() + pose_arts()
    conv = [convert(a) for a in arts]
    L = ['; generated by tools/art/enemy_gfx.py']
    bank = FIRST_BANK
    used = 16 * len(arts)
    L.append(f'.org ${bank:02X}8000')
    L.append('EnemyGfxTable:')
    for i, a in enumerate(arts):
        L.append(f' .dl EGfx{i}_t\n .dw {len(conv[i]["tiles"])}\n .db {conv[i]["w"]}, {conv[i]["h"]}'
                 f'\n .dl EGfx{i}_p, EGfx{i}_m\n .db {1 if a.split(":")[0] in FLYERS else 0}, '
                 f'{conv[i].get("pend", (0, 0))[0]}, {conv[i].get("pend", (0, 0))[1]}')
    # EnemyPoseTable: per picture, its wind-up and thrust picture ids (0 = no poses; id 0 is never a pose)
    L.append('EnemyPoseTable:')
    for a in arts:
        ps = painted.POSES.get(a, [])
        L.append(f' .db {arts.index(ps[0]) if ps else 0}, {arts.index(ps[1]) if ps else 0}')
    used += 2 * len(arts)
    # EnemyFlashFrom: the first palette colour a hit flash whitens (sprite review r9 P1-1: the Warden arms'
    # shared dark mantle went grey with the limb and read as a see-through box over the column)
    L.append('EnemyFlashFrom:')
    L.append(' .db ' + ', '.join(str(FLASH_FROM.get(a.split('#')[0], 1)) for a in arts))
    used += len(arts)
    for cv in conv:
        cv['lz'] = lzr.pack(cv['tiles'])      # LZR chunks (tools/lzr.py): BtPlaceEnemyGfx decodes them (LzrUpload)
    for i, cv in enumerate(conv):
        extra = VERSE_PALS(arts[i]) if arts[i] == 'warden_boss:song' else b''
        size = len(cv['lz']) + 32 + len(extra) + 2 * len(cv['map'])
        if used + size > 0x8000:
            if bank == BANKS[-1]:
                raise SystemExit('enemy graphics overflow')
            bank = BANKS[BANKS.index(bank) + 1]
            L.append(f'.org ${bank:02X}8000')
            used = 0
        used += size
        L.append(f'EGfx{i}_t:')
        L.append(db(cv['lz']))
        L.append(f'EGfx{i}_p:')
        L.append(db(cv['pal']))
        if extra:
            L.append(db(extra))
        L.append(f'EGfx{i}_m:')
        L.append(db(gfx.words_bytes(cv['map'])))
    open(os.path.join(out, 'enemies.asm'), 'w').write('\n'.join(L) + '\n')
    # a formation's pictures share BG tiles 640-1023 with nothing else (backdrops use 1-639)
    from enemies import FORMATIONS
    art_of = {e['name']: e['art'] for e in ENEMIES}
    ntiles = {a: c['ntiles'] for a, c in zip(arts, conv)}
    for f in FORMATIONS:
        need = sum(ntiles[a] + sum(ntiles[q] for q in painted.POSES.get(a, []))
                   for a in {art_of[n] for n in f['enemies']})   # pose tiles load with their picture
        if need > 384:
            raise SystemExit(f"formation {f['name']}: {need} enemy tiles > 384 (BT_ENEMY_TILE0 = 640)")
    total = sum(c['ntiles'] for c in conv)
    big = max(c['ntiles'] for c in conv)
    print(f'enemy gfx: {len(arts)} pictures, {total} tiles (largest {big}), banks ${FIRST_BANK:02X}-${bank:02X}'
          f' (${bank:02X} {used * 100 // 0x8000}% full)')


if __name__ == '__main__':
    main()
