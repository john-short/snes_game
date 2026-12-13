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
    'piano':    ('oneshot', 65, 0.20, 0.040, 9, dict(sr=13), 2.8),
    'strings':  ('sus', 54, 0.14, 0.100, 8, dict(a=12), 3.0),
    'cello':    ('sus', 38, 0.14, 0.110, 17, dict(a=12), 2.4),
    'flute':    ('sus', 69, 0.12, 0.080, 7, dict(a=14), 3.0),
    'reed':     ('sus', 65, 0.12, 0.080, 9, dict(a=14), 2.6),
    'horn':     ('sus', 48, 0.14, 0.100, 15, dict(a=13), 2.4),
    'brass':    ('sus', 55, 0.12, 0.090, 8, dict(a=15), 3.0),
    'fiddle':   ('sus', 57, 0.12, 0.080, 7, dict(a=14), 3.0),
    'harp':     ('oneshot', 47, 0.22, 0.032, 10, dict(sr=15), 2.8),
    'pizz':     ('oneshot', 36, 0.16, 0.024, 14, dict(sr=19), 2.6),
    'timpani':  ('oneshot', 30, 0.22, 0.040, 24, dict(sr=15), 1.8),
    'marimba':  ('oneshot', 60, 0.12, 0.016, 12, dict(sr=18), 2.4),
    'musicbox': ('oneshot', 67, 0.16, 0.016, 12, dict(sr=15), 2.4),
    'bell':     ('oneshot', 60, 0.24, 0.040, 12, dict(sr=12), 2.4),
}


# Inharmonic drums: the pitch heard is the principal mode, which the harmonic
# search can't find (timpani modes ~1 : 1.5 : 2 : 2.7). Measured from the spectrum.
FIXED_F0 = {'timpani': 90.0}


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


def envelope(x, period):
    """RMS over two periods, per sample."""
    w = max(8, int(round(2 * period)))
    c = np.convolve(x * x, np.ones(w) / w, mode='same')
    return np.sqrt(np.maximum(c, 1e-12))


def flatten(y, lo, hi, period):
    """Even out the level of y[lo:hi] (the stretch the loop is cut and cross-faded
    from), fading the correction in over its first half. An 80-140 ms loop of a
    recorded note repeats whatever swell or beat it caught: a 4-6 dB tremolo at the
    loop rate on every held note (audio review r3 M4). Pitch movement stays."""
    y = np.array(y, dtype=np.float64)
    env = envelope(y, period)[lo:hi]
    g = env.mean() / env
    ramp = np.clip(np.arange(hi - lo) / max(1, (hi - lo) // 2), 0, 1)
    y[lo:hi] *= 1 + (g - 1) * ramp
    return y


def short_xfade_loop(y, a, L, period):
    """Loop y[a:a+L], blending only its last quarter into the samples just before
    `a` (equal power), so the jump back is seamless and most of the loop is the
    recording itself. synth.tail_loop cross-fades the whole loop: two unaligned
    stretches of a recorded note half-cancel in the middle, a level dip once per
    loop (part of the r3 M4 warble). The loop start is nudged (within one period)
    to where the stretch before it best matches the loop's end."""
    y = np.asarray(y, dtype=np.float64)
    F = max(16, (L // 4) // 16 * 16)
    best = (None, a)
    for d in range(-int(period), int(period) + 1):
        st = a + d
        if st - F < 0 or st + L > len(y) + 0:
            continue
        p, q = y[st - F:st], y[st + L - F:st + L]
        c = np.dot(p, q) / (np.linalg.norm(p) * np.linalg.norm(q) + 1e-12)
        if best[0] is None or c > best[0]:
            best = (c, st)
    st = best[1] // 16 * 16
    if st + L > len(y):
        st -= 16
    out = y[:st + L].copy()
    w = np.arange(F) / F
    tail = out[st + L - F:st + L]
    pre = y[st - F:st]
    out[st + L - F:st + L] = tail * np.cos(w * np.pi / 2) + pre * np.sin(w * np.pi / 2)
    return out, st


def flutter_db(inst, period):
    """Level movement (p95 - p5, dB) over two passes of the loop."""
    x = np.asarray(inst.samples, dtype=np.float64)
    if inst.loop is None:
        return 0.0
    lp = x[inst.loop:]
    e = envelope(np.concatenate([lp, lp]), period)
    d = 20 * np.log10(e[len(lp) // 2:len(lp) * 3 // 2] + 1e-9)
    return float(np.percentile(d, 95) - np.percentile(d, 5))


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
        y = flatten(y[:a + L], a - L, a + L, period)
        y, start = short_xfade_loop(y, a, L, period)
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
                      f'({len(inst.samples) // 16 * 9} B BRR), loop {inst.loop}'
                      + (f', loop flutter {flutter_db(inst, period):.1f} dB' if kind == 'sus' else ''))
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
