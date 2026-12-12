import os, sys, unittest, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import gfx


class TestGfx(unittest.TestCase):
    def test_2bpp_known(self):
        # top row: colours 0,1,2,3,0,1,2,3
        px = [0, 1, 2, 3, 0, 1, 2, 3] + [0] * 56
        d = gfx.encode_tile(px, 2)
        self.assertEqual(d[0], 0b01010101)
        self.assertEqual(d[1], 0b00110011)
        self.assertEqual(len(d), 16)

    def test_4bpp_planes(self):
        px = [15] + [0] * 63
        d = gfx.encode_tile(px, 4)
        self.assertEqual((d[0], d[1], d[16], d[17]), (0x80, 0x80, 0x80, 0x80))

    def test_roundtrip(self):
        r = random.Random(3)
        for bpp in (2, 4, 8):
            px = [r.randrange(1 << bpp) for _ in range(64)]
            self.assertEqual(gfx.decode_tile(gfx.encode_tile(px, bpp), bpp), px)

    def test_map_dedup_flip(self):
        a = [[(x + y * 8) % 16 for x in range(8)] for y in range(8)]
        b = [row[::-1] for row in a]            # h-flipped copy
        c = [[v + 16 for v in row] for row in a]  # same tile, palette 1
        grid = [ra + rb + rc for ra, rb, rc in zip(a, b, c)]
        chr_, entries, w = gfx.convert_map(grid, 4)
        self.assertEqual(len(chr_), 32)
        self.assertEqual(entries, [0x0000, 0x4000, 0x0400])

    def test_palette(self):
        self.assertEqual(gfx.palette_bytes([(255, 0, 0), (0, 0, 255)]), b'\x1f\x00\x00\x7c')

    def test_mixed_palette_error(self):
        grid = [[1] * 8 for _ in range(7)] + [[17] * 8]
        with self.assertRaises(ValueError):
            gfx.convert_tiles(grid, 4)


if __name__ == '__main__':
    unittest.main()
