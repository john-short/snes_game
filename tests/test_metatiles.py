"""Every field metatile is one 16x16 cell: 4 lower + 4 upper tile words (art r4 P1, Dec 15).

A 32 px floor texture once went in as a metatile of 16 words. mapc writes 8 words a metatile, so every
later metatile in the room's table shifted and Rime floors 1-2 drew garbled in game, while
build/maps_png (which renders straight from the cell words) looked right. Tileset.add now refuses such a
metatile; this checks the built tilesets too (skipped before the first build)."""
import glob
import json
import os

import pytest

GFX = os.path.join(os.path.dirname(__file__), '..', 'build', 'gfx')


def test_metatiles_are_one_cell():
    files = sorted(glob.glob(os.path.join(GFX, 'ts_*.json')))
    if not files:
        pytest.skip('no build/gfx yet')
    bad = []
    for f in files:
        for name, (lo, up, *_) in json.load(open(f)).get('metatiles', {}).items():
            if len(lo) != 4 or len(up) != 4:
                bad.append(f'{os.path.basename(f)}:{name} {len(lo)}+{len(up)}')
    assert not bad, bad
