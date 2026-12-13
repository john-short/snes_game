#!/usr/bin/env python3
"""Instruments made from CC0 recordings (assets/audio/samples, imported by
import_cc0.py; sources in assets/audio/samples/SOURCES.md).

Each recording is pitch-detected, resampled so its pitch lands exactly on a
semitone at a storage rate of 32000 * 2^(-k/12) Hz (so the native note stays a
whole number for the driver), and cut to fit ARAM:
  sus      attack + a cross-faded loop of whole periods (sustained instruments)
  oneshot  the first `keep` seconds, ringing on on a short tail loop (flag ring)
A table row replaces the synth instrument of the same name; delete the row (or
the .wav) to fall back to the synth version."""

import math
import os
import wave

import numpy as np

import synth

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, 'assets', 'audio', 'samples')

# Several VSCO sets name notes an octave low (C3 = middle C): `expected` is the
# sounding pitch, checked by detect_f0.
# name: (kind, expected note (C0 = 0), seconds: attack/keep, loop seconds, k semitones down
#        for the storage rate, envelope dict, treble emphasis cap)
TABLE = {
    'piano':    ('oneshot', 49, 0.20, 0.040, 12, dict(sr=13), 2.2),
    'strings':  ('sus', 54, 0.14, 0.100, 12, dict(a=12), 2.4),
    'cello':    ('sus', 38, 0.14, 0.110, 17, dict(a=12), 2.0),
    'flute':    ('sus', 69, 0.12, 0.080, 10, dict(a=14), 2.4),
    'reed':     ('sus', 65, 0.12, 0.080, 12, dict(a=14), 2.0),
    'horn':     ('sus', 48, 0.14, 0.100, 17, dict(a=13), 2.0),
    'brass':    ('sus', 55, 0.12, 0.090, 12, dict(a=15), 2.4),
    'fiddle':   ('sus', 57, 0.12, 0.080, 10, dict(a=14), 2.2),
    'harp':     ('oneshot', 53, 0.22, 0.032, 12, dict(sr=15), 2.4),
    'pizz':     ('oneshot', 45, 0.16, 0.024, 14, dict(sr=19), 2.2),
    'timpani':  ('oneshot', 35, 0.22, 0.040, 24, dict(sr=15), 1.6),
    'marimba':  ('oneshot', 77, 0.12, 0.016, 12, dict(sr=18), 2.0),
    'musicbox': ('oneshot', 67, 0.16, 0.016, 12, dict(sr=15), 1.8),
    'bell':     ('oneshot', 60, 0.24, 0.040, 12, dict(sr=12), 1.8),
}


# Inharmonic drums: the pitch heard is the principal mode, which the harmonic
# search can't find (timpani modes ~1 : 1.5 : 2 : 2.7). Measured from the spectrum.
FIXED_F0 = {'timpani': 122.0}


def read(name):
    w = wave.open(os.path.join(DIR, name + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64) / 32768
    return x


def detect_f0(x, expected, steady):
    """Harmonic-sum pitch search within +-6 semitones of `expected` on the
    steady part (seconds a, b), then refined. Returns Hz."""
    a, b = steady
    seg = x[int(a * synth.SR):int(b * synth.SR)]
    seg = seg * np.hanning(len(seg))
    n = 1 << 17
    P = np.abs(np.fft.rfft(seg, n))
    df = synth.SR / n
    best = None
    f_exp = synth.note_freq(expected)
    for c in range(-600, 601, 5):
        f = f_exp * 2 ** (c / 1200)
        s = 0.0
        for h in range(1, 6):
            k = int(round(h * f / df))
            if k + 3 < len(P):
                s += P[k - 2:k + 3].max() / h ** 0.5
        if best is None or s > best[0]:
            best = (s, f)
    f = best[1]
    k = int(round(f / df))
    lo, hi = max(1, k - 4), k + 5
    j = lo + int(np.argmax(P[lo:hi]))
    if 1 <= j < len(P) - 1:                          # parabolic peak
        y0, y1, y2 = np.log(P[j - 1:j + 2] + 1e-12)
        j = j + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
    return j * df


def resample(x, ratio):
    """Band-limited: output length len(x) * ratio."""
    n = int(round(len(x) * ratio))
    X = np.fft.rfft(x)
    m = n // 2 + 1
    Y = np.zeros(m, complex)
    k = min(m, len(X))
    Y[:k] = X[:k]
    return np.fft.irfft(Y, n) * (n / len(x))


def build(name, row, report=None):
    kind, expected, secs, loop_s, k, env, emph = row
    x = read(name)
    steady = (0.35, 1.2) if kind == 'sus' else (0.04, 0.35)
    f0 = FIXED_F0.get(name) or detect_f0(x, expected, steady)
    note = 57 + 12 * math.log2(f0 / 440.0)
    n = int(round(note))
    rate = synth.SR * 2 ** (-k / 12)
    x = synth.emphasize(x, 1.0, emph)
    # f0 -> note_freq(n) at the storage rate
    ratio = (rate / synth.SR) * (f0 / synth.note_freq(n))
    y = resample(x, ratio)
    period = rate / synth.note_freq(n)
    L0 = max(64, int(round(loop_s * rate / 16)) * 16)
    # a loop of whole periods (within 25 % of the asked length), multiple of 16 samples
    L = min(range(max(64, L0 * 3 // 4) // 16 * 16, L0 * 5 // 4 + 1, 16),
            key=lambda m: abs(m / period - round(m / period)))
    if kind == 'sus':
        a = max(int(secs * rate) // 16 * 16, L + 16)
        y = y[:a + L]
        y, start = synth.tail_loop(y, period, L, exact=True)
        loop_rms = math.sqrt((y[start:] ** 2).mean())
        gain = min(0.25 / max(loop_rms, 1e-6), 0.95 / np.abs(y).max())
        y = y * gain
        inst = synth.Instrument(name, synth.to_i16(y), start, n + k, a=env.get('a', 15), d=7, sl=7,
                                sr=env.get('sr', 0))
    else:
        keep = int(secs * rate) // 16 * 16 + 16
        y = y[:max(keep, 2 * L + 32)]
        y, start = synth.tail_loop(y, period, L, exact=True)
        y = synth.normalize(y, 0.85)
        inst = synth.Instrument(name, synth.to_i16(y), start, n + k, a=15, d=7, sl=7,
                                sr=env.get('sr', 15), ring=True)
    if report is not None:
        report.append(f'{name:9s} f0 {f0:7.1f} Hz = note {note:6.2f} -> {n} ({(note - n) * 100:+.0f} c), '
                      f'rate {rate:6.0f}, native {n + k}, {len(inst.samples)} samples '
                      f'({len(inst.samples) // 16 * 9} B BRR), loop {inst.loop}')
    return inst


def apply(insts, report=None):
    """Replace synth instruments by recorded ones where a sample exists."""
    out = []
    for ins in insts:
        row = TABLE.get(ins.name)
        if row and os.path.exists(os.path.join(DIR, ins.name + '.wav')):
            out.append(build(ins.name, row, report))
        else:
            out.append(ins)
    return out


if __name__ == '__main__':
    rep = []
    apply(synth.build_instruments(), rep)
    print('\n'.join(rep))
