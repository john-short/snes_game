"""tools/lzr.py (battle art compression) round trips, including long runs and the
chunk that ends on a match (closing token 0)."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import lzr  # noqa: E402


class Lzr(unittest.TestCase):
    def roundtrip(self, data):
        c = lzr.compress(data)
        out, used = lzr.decompress(c, len(data))
        self.assertEqual(out, data)
        self.assertEqual(used, len(c))

    def test_cases(self):
        rnd = random.Random(5)
        self.roundtrip(b'')
        self.roundtrip(b'a')
        self.roundtrip(b'abcd' * 300)                      # ends on a long match (extension bytes)
        self.roundtrip(bytes(rnd.randrange(256) for _ in range(700)))   # long literal run
        self.roundtrip(bytes(rnd.choice(b'\0\x11\xff') for _ in range(5000)))
        self.roundtrip(b'xyz' + b'\0' * 4000 + b'q')

    def test_chunks(self):
        rnd = random.Random(9)
        data = bytes(rnd.choice(b'\0\x01\x02\x40') for _ in range(lzr.CHUNK * 2 + 77))
        old = lzr.CACHE
        lzr.CACHE = os.path.join(os.path.dirname(__file__), '..', 'build', 'lzr_cache_test')
        try:
            p = lzr.pack(data)
        finally:
            lzr.CACHE = old
        out, pos = bytearray(), 0
        while True:
            n = p[pos] | p[pos + 1] << 8
            pos += 2
            if not n:
                break
            self.assertLessEqual(n, lzr.CHUNK)
            d, used = lzr.decompress(p[pos:], n)
            out += d
            pos += used
        self.assertEqual(bytes(out), data)
        self.assertEqual(pos, len(p))


if __name__ == '__main__':
    unittest.main()
