#!/usr/bin/env python3
"""Where songs play each instrument, against the native pitch of its recording
(audio review r3 M2: one sample stretched over 4-5 octaves slows its attack and
slides its formants). Prints lowest / 10th pct / median / 90th pct / highest in
semitones from the recording, and warns past -12 / +19 at the 10th/90th pct.

    python3 tools/audio/ranges.py"""
import collections
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mml        # noqa: E402
import recorded   # noqa: E402
import synth      # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))


def used_notes(names):
    use = collections.defaultdict(list)
    for p in sorted(glob.glob(os.path.join(ROOT, 'assets', 'audio', 'songs', '*.mml'))):
        nm = os.path.basename(p)[:-4]
        if nm == 'test':
            continue
        meta, ch = mml.parse_song(open(p).read(), names, nm)
        for c, body in ch.items():
            out = mml.Track(body, names, nm).compile().out
            inst, tr, i = None, 0, 0
            while i < len(out):
                b = out[i]
                if b == 0xE2:
                    inst = names[out[i + 1]]; i += 2; continue
                if b == 0xED:
                    v = out[i + 1]; tr = v - 256 if v > 127 else v; i += 2; continue
                if isinstance(b, int) and 0x80 <= b < 0xE0 and inst:
                    use[inst].append(b - 0x80 + tr)
                i += 1
    return use


def main():
    names = synth.names()
    use = used_notes(names)
    bad = 0
    for n, row in recorded.TABLE.items():
        u = sorted(use.get(n, []))
        if not u:
            continue
        rec = recorded.TABLE[n][1]
        p = lambda q: u[min(len(u) - 1, int(q * len(u)))] - rec
        warn = p(0.1) < -12 or p(0.9) > 19
        bad += warn
        print(f'{n:9s} rec {rec:3d}  {u[0] - rec:+4d} {p(0.1):+4d} {p(0.5):+4d} {p(0.9):+4d} {u[-1] - rec:+4d}'
              f'{"   <-- stretched" if warn else ""}')
    return bad


if __name__ == '__main__':
    main()
