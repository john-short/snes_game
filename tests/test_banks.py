"""Every ROM bank list must be disjoint: two threads giving the same bank to two packers
overflows nothing at build time but overwrites data in the ROM. The bank map is
docs/ARCHITECTURE.md; ask its owner (the main build thread) before taking a bank."""
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), '..')
for p in ('tools', 'tools/art', 'tools/data'):
    sys.path.insert(0, os.path.join(ROOT, p))

# banks with fixed contents (not in any packer's list)
FIXED = {
    0x86: 'world map / storm code', 0x98: 'tileset table', 0xE0: 'Mode 7 Argus',
    0xE1: 'Mode 7 world', 0xE2: 'Mode 7 world', 0xE3: 'Mode 7 world', 0xE4: 'Mode 7 world',
    0xE5: 'Mode 7 world', 0xE6: 'Mode 7 world', 0xED: 'portraits', 0xF7: 'portraits', 0xFE: 'battle FX',
    0xDF: 'Codex Mode 7 chart', 0xEB: 'Deep Clock showcase (clockfx, Mode 7 clock)',
    0xF1: 'battle hero extra frames (battle party thread)',
}

# banks nobody holds: released to the bank map's owner (the main build thread), who hands them out. A packer
# that takes one must also take it out of here, so the hand-over is a deliberate edit.
FREE = {
    0xFC: 'field maps until LZR-packed (Dec 15)', 0xFA: 'dialogue spill (Dec 15)', 0xF9: 'dialogue spill (Dec 15)',
    0xFD: 'dialogue spill (Dec 15)', 0xEC: 'dialogue spill (Dec 15)', 0xE8: 'dialogue spill (Dec 15)',
}


def lists():
    import build_tilesets
    import backdrops
    import scriptc
    import sprites
    import enemy_gfx
    import mapc
    return {'TS_BANKS': build_tilesets.TS_BANKS, 'backdrops.BANKS': backdrops.BANKS,
            'SPILL_BANKS': scriptc.SPILL_BANKS, 'SPRITE_BANKS': sprites.SPRITE_BANKS,
            'enemy_gfx.BANKS': enemy_gfx.BANKS, 'mapc.MAP_BANKS': mapc.MAP_BANKS}


class Banks(unittest.TestCase):
    def test_disjoint(self):
        owner = {}
        for name, banks in lists().items():
            for b in banks:
                if b in FIXED:
                    self.fail(f'${b:02X} is in {name} but holds {FIXED[b]}')
                self.assertNotIn(b, owner, f'${b:02X} is in both {owner.get(b)} and {name}')
                owner[b] = name

    def test_free_unclaimed(self):
        for name, banks in lists().items():
            for b in banks:
                self.assertNotIn(b, FREE, f'${b:02X} is in {name} but tests/test_banks.py FREE lists it as free')
        for b in FREE:
            self.assertNotIn(b, FIXED)


if __name__ == '__main__':
    unittest.main()
