import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import brr


class TestBRR(unittest.TestCase):
    def snr(self, a, b):
        sig = sum(x * x for x in a) or 1
        noise = sum((x - y) ** 2 for x, y in zip(a, b)) or 1
        return 10 * math.log10(sig / noise)

    def test_sine_roundtrip(self):
        s = [int(12000 * math.sin(2 * math.pi * i / 32)) for i in range(512)]
        data = brr.encode(s)
        self.assertEqual(len(data), 512 // 16 * 9)
        out = brr.decode(data)
        self.assertEqual(len(out), 512)
        self.assertGreater(self.snr(s, out), 30)

    def test_noise_roundtrip(self):
        import random
        r = random.Random(1)
        s = [r.randint(-20000, 20000) for _ in range(256)]
        self.assertGreater(self.snr(s, brr.decode(brr.encode(s))), 8)

    def test_flags(self):
        data = brr.encode([0] * 64, loop_start=16)
        self.assertEqual(data[-9] & 3, 3)
        self.assertEqual(data[0] & 3, 0)
        self.assertEqual(data[0] & 0x0C, 0)  # first block filter 0
        data = brr.encode([0] * 64)
        self.assertEqual(data[-9] & 3, 1)

    def test_decoder_known_values(self):
        # shift 12, filter 0, nibble 7 -> (7<<12)>>1 = 14336, *2 -> int16 wrap 28672
        blk = bytes([0xC0, 0x77] + [0] * 7)
        out = brr.decode(blk)
        self.assertEqual(out[0], 28672)
        # nibble -8 shift 12: (-8<<12)>>1 = -16384 *2 = -32768
        out = brr.decode(bytes([0xC0, 0x80] + [0] * 7))
        self.assertEqual(out[0], -32768)


if __name__ == '__main__':
    unittest.main()
