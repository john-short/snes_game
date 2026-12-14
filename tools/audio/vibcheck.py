#!/usr/bin/env python3
"""Lint every song's vibrato (`V depth,rate,delay`) on wind, bowed and voice
instruments.

    python3 tools/audio/vibcheck.py [--fix]

The owner heard the flute as "a drunk violin" (Dec 14): its vibrato was too fast
and too deep for an elegant wind. A real flute or oboe vibrato runs about 4.5-5.5 Hz
and swings a few cents to about +-10 c, starting a little after the note speaks.
In the driver, rate r gives 1000 / (256 / r * 5) Hz (6 = 4.7 Hz, 7 = 5.5 Hz) and
depth d swings about +-0.42 d cents (48 = +-20 c). LIMITS gives the most each
instrument may use and the least delay (5 ms ticks). Exit 1 on any V past them.
--fix rewrites the offending V in place to the limits.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# instrument: (max depth, max rate, min delay)
LIMITS = {
    'flute': (22, 6, 30), 'reed': (24, 6, 24), 'whistle': (22, 6, 24),
    'fiddle': (30, 7, 24), 'strings': (26, 7, 24), 'cello': (26, 7, 24),
    'horn': (24, 7, 24), 'brass': (24, 7, 24), 'choir': (20, 6, 30),
}
TOK = re.compile(r'@([A-Za-z_]\w*)|V(\d+)(?:,(\d+)(?:,(\d+))?)?|^#ch\s+(\d+)', re.M)


def check(path, fix=False):
    text = open(path).read()
    out, last, bad = [], 0, []
    inst = None
    for m in TOK.finditer(text):
        if m.group(5):
            inst = None
            continue
        if m.group(1):
            inst = m.group(1)
            continue
        d = int(m.group(2))
        if d == 0 or inst not in LIMITS:
            continue
        r = int(m.group(3) or 0)
        dl = int(m.group(4) or 0)
        md, mr, mdl = LIMITS[inst]
        if d > md or r > mr or dl < mdl:
            line = text.count('\n', 0, m.start()) + 1
            bad.append(f'{os.path.basename(path)}:{line} @{inst} V{d},{r},{dl} (limit V{md},{mr},{mdl})')
            if fix:
                out.append(text[last:m.start()])
                out.append(f'V{min(d, md)},{min(r, mr)},{max(dl, mdl)}')
                last = m.end()
    if fix and bad:
        out.append(text[last:])
        open(path, 'w').write(''.join(out))
    return bad


def main():
    fix = '--fix' in sys.argv
    bad = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'assets', 'audio', 'songs', '*.mml'))):
        bad += check(p, fix)
    for b in bad:
        print(b)
    print(f'{len(bad)} vibrato settings past the wind/bowed limits' + (' (fixed)' if fix else ''))
    return 1 if bad and not fix else 0


if __name__ == '__main__':
    sys.exit(main())
