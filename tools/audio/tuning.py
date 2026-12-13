#!/usr/bin/env python3
"""Tuning check in the real emulator output (the owner heard instruments badly
out of tune and harsh; the offline checks missed it).

    python3 tools/audio/tuning.py [--json OUT] [--wav OUT] [inst ...]

Renders the generated 'tuning' song (every instrument plays C2 G2 C3 ... C6 as
half notes, soundbank.tuning_song) through the emulator and, for each note:

  cents   error of the measured pitch against the written note (A4 = 440 Hz,
          MML o4 c = MIDI 60); the pitch is the weighted fit of harmonics 1-8
          found near the expected ones, so a weak fundamental does not matter
  drift   spread of the pitch across 40 ms frames of the held note (max-min, cents):
          a loop that is not a whole number of periods warbles or buzzes here
  inh     mean deviation of harmonics 2-8 from whole multiples (cents)
  junk    energy outside the harmonic bands, dB below the harmonic energy
          (aliasing, loop clicks, noise); above about -20 dB sounds harsh
  oct     the autocorrelation pitch disagrees by an octave or more (wrong root)

Exit 1 if any pitched note within two octaves of its sample's pitch is off by
more than --tol cents (default 10) or drifts more than 4 x tol (recorded
vibrato swings about +-20 cents). Unpitched instruments (drums, shaker, woodblock) are
reported but not judged."""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'emu'))
import song_report as SR  # noqa: E402
from pitch import harmonic_pitch  # noqa: E402
from recorded import FUNDAMENTAL_ONLY as FUND  # noqa: E402

RATE = SR.RATE
DRIFT_FREE = {'timpani', 'marimba'}   # struck: the pitch moves as it rings; natural, not judged
RANGE = (24, 24)      # judged: notes within 2 octaves of the recording's own pitch
RANGE_UP = {'bell': 12, 'musicbox': 12}   # inharmonic struck bars: the strike pitch blurs higher up (songs stay within +9)
UNPITCHED = {'kick', 'snare', 'hihat', 'openhat', 'shaker', 'woodblock', 'tom', 'clap', 'crash', 'noise'}
NOTE_OFS = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}


def midi_of(tok):
    o, n = tok.split()
    return (int(o[1:]) + 1) * 12 + NOTE_OFS[n]


def acf_pitch(seg, lo=25, hi=3000):
    seg = seg - seg.mean()
    n = len(seg)
    F = np.fft.rfft(seg, 2 * n)
    r = np.fft.irfft(np.abs(F) ** 2)[:n]
    r /= max(r[0], 1e-20)
    a, b = int(RATE / hi), int(RATE / lo)
    k = a + int(np.argmax(r[a:b]))
    return RATE / k


def measure(x, t0, names, natives, notes, only=None):
    beat = 0.5                       # 120 bpm quarter
    note_len, step = 4 * beat * 0.5 * 2 * 0.5 * 2, 3 * beat   # half note = 1.0 s, step 1.5 s
    note_len = 1.0
    per = step * len(notes)
    rows = []
    for i, name in enumerate(names):
        if only and name not in only:
            continue
        cells = []
        for k, tok in enumerate(notes):
            m = midi_of(tok)
            f_exp = 440 * 2 ** ((m - 69) / 12)
            s0 = t0 + int((i * per + k * step) * RATE)
            a, b = s0 + int(0.12 * RATE), s0 + int(0.62 * RATE)
            seg = x[a:b]
            if len(seg) < 1000 or np.sqrt((seg ** 2).mean()) < 1e-4:
                cells.append(dict(note=tok, midi=m, silent=True))
                continue
            hm = 1 if name in FUND else 8
            f0, inh, jdb = harmonic_pitch(seg, f_exp, hmax=hm)
            if f0 is None:
                cells.append(dict(note=tok, midi=m, silent=True))
                continue
            cents = 1200 * math.log2(f0 / f_exp)
            frames = []
            fl = int(0.04 * RATE)
            for j in range(a, b - fl, fl):
                g, _, _ = harmonic_pitch(x[j:j + fl], f0, width=60, hmax=hm)
                if g:
                    frames.append(1200 * math.log2(g / f0))
            drift = (max(frames) - min(frames)) if len(frames) > 2 else 0.0
            ac = acf_pitch(seg)
            octv = abs(1200 * math.log2(ac / f0)) > 600 and abs(1200 * math.log2(ac / f0) % 1200 - 1200) > 100 \
                and abs(1200 * math.log2(ac / f0) % 1200) > 100
            cells.append(dict(note=tok, midi=m, cents=cents, drift=drift, inh=inh, junk=jdb,
                              oct=bool(octv), off=m - (natives[i] + 12)))
        rows.append(dict(name=name, native=natives[i], pitched=name not in UNPITCHED, cells=cells))
    return rows


def render(only=None, wav=None):
    ids = SR.song_ids()
    tu = json.load(open(os.path.join(ROOT, 'build', 'audio', 'tuning.json')))
    rom = open(os.path.join(ROOT, 'build', 'lantern.sfc'), 'rb').read()
    off = SR.title_patch_offset(rom, ids)
    secs = int(1.5 * len(tu['notes']) * len(tu['names'])) + 6
    e = SR.render(rom, off, ids['tuning'], secs)
    pcm = bytes(e.audio or b'')
    if wav:
        e.save_wav(wav)
    e.close()
    x = SR.to_array(pcm).mean(1)
    nz = np.nonzero(np.abs(x) > 1e-3)[0]
    t0 = int(nz[0]) if len(nz) else 0
    return measure(x, t0, tu['names'], tu['native'], tu['notes'], only)


def table(rows, tol):
    bad = []
    print(f'{"inst":10s} nat  ' + ' '.join(f'{c["note"].replace(" ", ""):>6s}' for c in rows[0]['cells']) +
          '   | worst drift, inh, junk dB')
    for r in rows:
        cs = []
        worst_d = worst_i = 0.0
        worst_j = -99.0
        for c in r['cells']:
            if c.get('silent'):
                cs.append('     -')
                continue
            flag = ''
            judged = r['pitched'] and -RANGE[0] <= c['off'] <= RANGE_UP.get(r['name'], RANGE[1])
            if judged and (abs(c['cents']) > tol or (c['drift'] > 4 * tol and r['name'] not in DRIFT_FREE)):
                flag = '!'
                bad.append((r['name'], c['note'], c['cents'], c['drift']))
            if c['oct']:
                flag += 'o'
            cell = f'{c["cents"]:+.0f}{flag}' if judged or not r['pitched'] else f'({c["cents"]:+.0f})'
            cs.append(cell[:6].rjust(6))
            worst_d, worst_i, worst_j = max(worst_d, c['drift']), max(worst_i, c['inh']), max(worst_j, c['junk'])
        tag = '' if r['pitched'] else ' (unpitched)'
        print(f'{r["name"]:10s} {r["native"]:3d}  ' + ' '.join(cs) +
              f'   | {worst_d:5.0f} {worst_i:5.1f} {worst_j:6.1f}{tag}')
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('insts', nargs='*')
    ap.add_argument('--tol', type=float, default=10.0)
    ap.add_argument('--json')
    ap.add_argument('--wav')
    a = ap.parse_args()
    rows = render(set(a.insts) or None, a.wav)
    if a.json:
        json.dump(rows, open(a.json, 'w'), indent=1)
    bad = table(rows, a.tol)
    print(f'{len(bad)} pitched notes off by more than {a.tol:g} cents or drifting more than {4 * a.tol:g} '
          f'(notes in brackets are over 2 octaves from the sample\'s pitch and not judged)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
