#!/usr/bin/env python3
"""Build all tilesets and emit build/gfx/tilesets.asm (TilesetTable + TS_* ids)."""
import os
import hashlib
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'build', 'gfx')

import ts_village  # noqa: E402
import ts_interior  # noqa: E402
import ts_cave  # noqa: E402
import ts_seabed  # noqa: E402
import ts_wreck  # noqa: E402,F401
import ts_halvard  # noqa: E402
import ts_abbey  # noqa: E402
import ts_veil  # noqa: E402,F401  (its palettes and helpers serve the Archive)
import ts_veil_city  # noqa: E402
import ts_brindle  # noqa: E402
import ts_gallow_town  # noqa: E402
import ts_gallow_rooms  # noqa: E402
import ts_gallow_harbour  # noqa: E402   (after the Halvard: vc_kit ramps are global, last import wins)
import ts_archive  # noqa: E402
import ts_fort  # noqa: E402
import ts_tower  # noqa: E402
import ts_tower_mire  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..'))
import lzss  # noqa: E402
import ts_tower_gate  # noqa: E402
import ts_tower_lantern  # noqa: E402
import ts_tower_rime  # noqa: E402
import ts_clock  # noqa: E402   (Chapter 8)

TILESETS = [
    ('brindle', lambda out: ts_brindle.build_brindle(out, 'brindle')),           # Brindle painted whole, cut at the sea wall
    ('brindle_bay', lambda out: ts_brindle.build_brindle(out, 'brindle_bay')),
    ('interior', ts_interior.build_interior),
    ('cave', lambda out: ts_cave.build_cave('cave', 'sea', out)),
    ('cave_tide', lambda out: ts_cave.build_cave('cave_tide', 'tide', out)),
    ('cave_deep', lambda out: ts_cave.build_cave('cave_deep', 'deep', out)),
    ('seabed', ts_seabed.build_seabed),
    ('gallow_harbour', lambda out: ts_gallow_harbour.build_harbour(out)),   # Gallow's harbour floor, painted (r4; was `port`)
    ('wreck', lambda out: ts_halvard.build_halvard(out, 'wreck')),      # the Halvard, painted (halvard_plan.py)
    ('abbey', ts_abbey.build_abbey),
    ('abbey_cl', lambda out: ts_abbey.build_abbey(out, 'abbey_cl')),
    ('abbey_in', lambda out: ts_abbey.build_abbey(out, 'abbey_in')),
    ('abbey_dk', lambda out: ts_abbey.build_abbey(out, 'abbey_dk')),
    ('abbey_up', lambda out: ts_abbey.build_abbey(out, 'abbey_up')),
    ('veil', lambda out: ts_veil_city.build_veil(out, 'veil')),    # Veil painted whole, cut at the canal
    ('seabed_road', lambda out: ts_seabed.build_seabed(out, 'seabed_road')),
    ('seabed_shoals', lambda out: ts_seabed.build_seabed(out, 'seabed_shoals')),
    # the Archive Tower's rooms, painted whole (ts_archive.ROOM_SETS)
    ('archive', lambda out: ts_archive.build_archive('archive', out)),
    ('archive_read', lambda out: ts_archive.build_archive('archive_read', out)),
    ('archive_hi', lambda out: ts_archive.build_archive('archive_hi', out)),
    ('archive_top', lambda out: ts_archive.build_archive('archive_top', out)),
    ('archive_pulp', lambda out: ts_archive.build_archive('archive_pulp', out)),
    ('archive_lost', lambda out: ts_archive.build_archive('archive_lost', out)),
] + [
    # Fort Corvane (Chapter 5): rooms painted whole, one or a few rooms per tileset (ts_fort.ROOM_SETS)
    (nm, (lambda out, nm=nm: ts_fort.build_fort(nm, out))) for nm in ts_fort.ROOM_SETS
] + [
    # Chapter 6: Hask and the towers, the fort kit re-dressed (ts_tower.ROOM_SETS)
    (nm, (lambda out, nm=nm: ts_tower.build_tower(nm, out))) for nm in ts_tower.ROOM_SETS
] + [(nm, (lambda out, nm=nm: ts_tower_mire.build_mire(nm, out))) for nm in ts_tower_mire.ROOM_SETS
] + [(nm, (lambda out, nm=nm: ts_tower_lantern.build_lantern(nm, out))) for nm in ts_tower_lantern.ROOM_SETS
] + [(nm, (lambda out, nm=nm: ts_tower_rime.build_rime(nm, out))) for nm in ts_tower_rime.ROOM_SETS] + [
    ('headland', lambda out: ts_village.build_village(out, 'headland')),
    ('wreck_tar', lambda out: ts_halvard.build_halvard(out, 'wreck_tar')),   # the Halvard's gun deck + cabin
    ('wreck_wet', lambda out: ts_halvard.build_halvard(out, 'wreck_wet')),   # her flooded decks and hold
    ('interior_port', lambda out: ts_interior.build_interior(out, 'interior_port')),   # Gallow (early-art r1)
    ('interior_veil', lambda out: ts_interior.build_interior(out, 'interior_veil')),   # Veil (early-art r1)   # the prologue's storm night (early-art r1)
    ('veil_quay', lambda out: ts_veil_city.build_veil(out, 'veil_quay')),   # Veil south of the canal
] + [(nm, (lambda out, nm=nm: ts_tower_gate.build_gate(nm, out))) for nm in ts_tower_gate.ROOM_SETS
# Chapter 8: the Deep Clock (ts_clock.ROOM_SETS)
] + [(nm, (lambda out, nm=nm: ts_clock.build_clock(nm, out))) for nm in ts_clock.ROOM_SETS] + [
    ('gallow', lambda out: ts_gallow_town.build_gallow(out)),   # Port Gallow's town, painted whole (Dec 15)
] + [(nm, (lambda out, nm=nm: ts_gallow_rooms.build_gallow_rooms(out, nm))) for nm in ts_gallow_rooms.SETS] + [
]
FIRST_BANK = 0x98            # TilesetTable, palettes, animation headers
# one bank per tileset's tiles; $99-$9F first, then other free banks (see docs/ARCHITECTURE.md)
TS_BANKS = (list(range(0x99, 0xA0)) + list(range(0xAC, 0xB0)) + list(range(0x8A, 0x90)) + list(range(0x94, 0x98))
            + list(range(0xD0, 0xDF)) + [0xE7, 0xF8]
            + [0xF0] + list(range(0xF2, 0xF6)) + [0xEE, 0xEF, 0xE9, 0xEA, 0xA7]   # freed by LZR-packed backdrops/enemy pictures (Dec 15)  # $DF Codex Mode 7 chart; $E8, $EC dialogue spill; $E9 Meridian, $EA clock backdrops; $EB Deep Clock showcase (clockfx.asm, m7_clock.py); $ED portraits; backdrops $F0-F5, $EE-EF; $F9-FB, $FD script spill, $FE battle FX
            )                                                             # ($87 went to the sprite sheets, field cast r2; $F6 sprite sheets, $F7 portraits)


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = ['; generated by tools/art/build_tilesets.py']
    for i, (name, fn) in enumerate(TILESETS):
        lines.append(f'TS_{name.upper()} = {i}')
    lines.append(f'.org ${FIRST_BANK:02X}8000')
    lines.append('TilesetTable:')
    for name, _ in TILESETS:
        lines.append(f' .dl TsChr_{name}\n .dw TsChrEnd_{name} - TsChr_{name}\n .dl TsPal_{name}')
    lines.append('; animation headers: tile animations and palette cycles (see field/anim.asm)')
    lines.append('TsAnimTable:')
    for name, _ in TILESETS:
        lines.append(f' .dl TsAnim_{name}')
    for name, _ in TILESETS:
        lines.append(f'TsPal_{name}:\n .incbin "gfx/ts_{name}.pal"')
    built = []
    for name, fn in TILESETS:
        built.append((name, fn(OUT)))
    for name, ts in built:
        n, anims, cycles = ts.anim_header
        lines.append(f'TsAnim_{name}:\n .db {n}')
        off = 0
        for (nf, period, first, size) in anims:
            lines.append(f' .dw VRAM_BG12_TILES + {first * 16}, {size}\n .db {nf}, {period}\n'
                         f' .dl TsAnimChr_{name} + {off}')
            off += nf * size
        lines.append(f' .db {len(cycles)}')
        for (p, f, c, per) in cycles:
            lines.append(f' .db {p * 16 + f}, {c}, {per}, 0')
    # colours that are only the out-of-map void / wall mass: black on dark
    # maps, so the lantern circle doesn't light the void (field/light.asm)
    lines.append('TsVoidTable:')
    for name, ts in built:
        v = list(getattr(ts, 'void', []))
        assert len(v) <= 4, f'{name}: at most 4 void colours'
        lines.append(' .db ' + ', '.join(str(c) for c in v + [0] * (4 - len(v))))
    # 1 = the night is baked into this tileset's palettes (tileset.night_colour):
    # a night map on it uses colour math only for lamp pools (field/light.asm)
    lines.append('TsNightTable:')
    lines.append(' .db ' + ', '.join('1' if getattr(ts, 'night', False) else '0' for _, ts in built))
    # Pack the tiles first-fit, biggest first: a bank can hold two or three small tilesets
    # (lamp rooms, interiors), and TilesetTable points at each one with a long address.
    sizes = {}
    for name, ts in built:
        # tiles are LZSS-packed (tools/lzss.py; LzTilesUpload in field/map.asm decodes them at load)
        chr_ = bytes(ts.chr)
        lzp, keyp = os.path.join(OUT, f'ts_{name}.lz'), os.path.join(OUT, f'ts_{name}.lzkey')
        key = hashlib.sha1(chr_).hexdigest()
        if os.path.exists(lzp) and os.path.exists(keyp) and open(keyp).read() == key:
            lz = open(lzp, 'rb').read()             # unchanged tiles: skip the (slow) compressor
        else:
            lz = lzss.pack_tiles(chr_)
            open(lzp, 'wb').write(lz)
            open(keyp, 'w').write(key)
        size = len(lz) + os.path.getsize(os.path.join(OUT, f'ts_{name}.anim'))
        if size > 0x8000:
            raise SystemExit(f'tileset {name}: {size} bytes of tiles + animation frames > 32 KB')
        sizes[name] = size
    free = {bank: 0x8000 for bank in TS_BANKS}
    place = {}
    for name in sorted(sizes, key=lambda nm: -sizes[nm]):
        bank = next((b for b in TS_BANKS if free[b] >= sizes[name]), None)
        if bank is None:
            raise SystemExit(f'tileset {name}: no tileset bank has {sizes[name]} bytes free (TS_BANKS)')
        place[name] = (bank, 0x8000 - free[bank])
        free[bank] -= sizes[name]
    for name, ts in built:
        if os.environ.get('PREVIEW'):
            ts.preview(os.path.join(ROOT, 'build', f'ts_{name}.png'), scale=3)
        bank, off = place[name]
        lines.append(f'.org ${bank:02X}{0x8000 + off:04X}\nTsChr_{name}:\n .incbin "gfx/ts_{name}.lz"\nTsChrEnd_{name}:')
        lines.append(f'TsAnimChr_{name}:\n .incbin "gfx/ts_{name}.anim"')
    used = [b for b in TS_BANKS if free[b] < 0x8000]
    print(f'tileset banks: {len(used)} of {len(TS_BANKS)} used, {sum(free.values()) // 1024} KB free')
    open(os.path.join(OUT, 'tilesets.asm'), 'w').write('\n'.join(lines) + '\n')
    print(f'tilesets: {len(TILESETS)}')


if __name__ == '__main__':
    main()
