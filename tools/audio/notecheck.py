#!/usr/bin/env python3
"""Per-note tuning check of the notes songs actually play, measured in the emulator.

    python3 tools/audio/notecheck.py [--tol 4] SONG [SONG ...]

tuning.py checks each instrument at C and G in every octave. This checks every
distinct (instrument, sounding note) the named songs use, transposes (`k`) and
all: it writes them into a temporary dev song (as test.mml: half notes at 120
bpm, echo off), rebuilds the sound bank and the ROM, renders it through
song_report and fits each note's pitch like tuning.py (harmonic fit, A4 =
440). Prints cents per note and exits 1 if any pitched note is off by more than
--tol cents (default 4, the tuning pass's result). test.mml is restored and the
ROM rebuilt afterwards. Needs a full build first (tools/build.py)."""
import argparse
import collections
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'emu'))
import numpy as np            # noqa: E402
import mml                    # noqa: E402
import synth                  # noqa: E402
import song_report as SR      # noqa: E402
import tuning as TU           # noqa: E402
from pitch import harmonic_pitch, instrument_pitch  # noqa: E402
from recorded import FUNDAMENTAL_ONLY as FUND   # noqa: E402

PCS = ['c', 'c+', 'd', 'd+', 'e', 'f', 'f+', 'g', 'g+', 'a', 'a+', 'b']
TEST = os.path.join(ROOT, 'assets', 'audio', 'songs', 'test.mml')


def rebuild():
    py = sys.executable
    subprocess.check_call([py, 'tools/audio/soundbank.py'], cwd=ROOT, stdout=subprocess.DEVNULL)
    subprocess.check_call([py, 'tools/asm/asm.py', 'src/main.asm', '-o', 'build/lantern.sfc', '--size', '4M',
                           '--fix-checksum', '--sym', 'build/lantern.sym', '--list', 'build/lantern.lst',
                           '-I', 'build', '-I', 'src'], cwd=ROOT, stdout=subprocess.DEVNULL)


def used_notes(songs):
    insts = synth.instruments()
    names = [i.name for i in insts]
    nat = [i.native for i in insts]
    use = collections.defaultdict(set)
    for nm in songs:
        meta, ch = mml.parse_song(open(os.path.join(ROOT, 'assets', 'audio', 'songs', nm + '.mml')).read(), names, nm)
        for c, body in ch.items():
            tr = mml.Track(body, names, nm)
            tr.natives = nat
            tr.compile()
            for i, semi in tr.used:
                use[names[i]].add(nat[i] + semi)      # MML note number (o4 c = 48)
    return {k: sorted(v) for k, v in use.items() if k not in TU.UNPITCHED and k != 'square'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('songs', nargs='+')
    ap.add_argument('--tol', type=float, default=4.0)
    a = ap.parse_args()
    use = used_notes(a.songs)
    order = sorted(use)
    lines = [f'@{n} q8 v100 l4 E0 ' + ' '.join(f'o{x // 12} {PCS[x % 12]}2 r4' for x in use[n]) for n in order]
    song = '#title Notecheck\n#tempo 120\n#slot battle\n#ch 1\n' + '\n'.join(lines) + '\n'
    orig = open(TEST).read()
    total = sum(len(v) for v in use.values())
    try:
        open(TEST, 'w').write(song)
        rebuild()
        ids = SR.song_ids()
        rom = open(os.path.join(ROOT, 'build', 'lantern.sfc'), 'rb').read()
        e = SR.render(rom, SR.title_patch_offset(rom, ids), ids['test'], int(1.5 * total) + 6)
        pcm = bytes(e.audio or b'')
        e.close()
    finally:
        open(TEST, 'w').write(orig)
        rebuild()
    x = SR.to_array(pcm).mean(1)
    t0 = int(np.nonzero(np.abs(x) > 1e-3)[0][0])
    rate = SR.RATE
    k, worst, bad, count = 0, 0.0, [], 0
    for n in order:
        cells = []
        for m48 in use[n]:
            m = m48 + 12
            f_exp = 440 * 2 ** ((m - 69) / 12)
            s0 = t0 + int(k * 1.5 * rate)
            k += 1
            seg = x[s0 + int(0.12 * rate):s0 + int(0.62 * rate)]
            f0, _, _ = instrument_pitch(n, seg, f_exp, hmax=1 if n in FUND else 8)
            tag = f'o{m48 // 12}{PCS[m48 % 12]}'
            if f0 is None:
                cells.append(f'{tag}:?')
                bad.append((n, tag, 'silent'))
                continue
            c = 1200 * math.log2(f0 / f_exp)
            count += 1
            worst = max(worst, abs(c))
            if abs(c) > a.tol:
                bad.append((n, tag, round(c, 1)))
            cells.append(f'{tag}:{c:+.1f}')
        print(f'{n:9s} ' + ' '.join(cells))
    print(f'{count} distinct notes measured, worst {worst:.1f} cents; over {a.tol:g} c: {bad or "none"}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
