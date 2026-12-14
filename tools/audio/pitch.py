#!/usr/bin/env python3
"""Pitch of a held note from its harmonics (shared by tuning.py, the emulator
check, and recorded.py, which tunes each recording against it)."""
import math

import numpy as np

RATE = 32000


def peak_near(F, f, target, width_cents):
    lo, hi = target * 2 ** (-width_cents / 1200), target * 2 ** (width_cents / 1200)
    i0, i1 = np.searchsorted(f, lo), np.searchsorted(f, hi)
    if i1 - i0 < 3:
        return None, 0.0
    k = i0 + int(np.argmax(F[i0:i1]))
    if k <= 0 or k >= len(F) - 1:
        return None, 0.0
    a, b, c = np.log(F[k - 1] + 1e-20), np.log(F[k] + 1e-20), np.log(F[k + 1] + 1e-20)
    d = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
    d = max(-0.5, min(0.5, d))
    return f[k] + d * (f[1] - f[0]), F[k]


def spectrum(seg, pad=8, RATE=RATE):
    n = len(seg)
    w = np.hanning(n)
    F = np.abs(np.fft.rfft(seg * w, n * pad)) ** 2
    f = np.fft.rfftfreq(n * pad, 1 / RATE)
    return F, f


def harmonic_pitch(seg, f_exp, width=150, RATE=RATE, hmax=8):
    """Fit f0 from harmonics 1-8 near h*f_exp. Returns f0, inharmonicity, junk dB."""
    F, f = spectrum(seg, RATE=RATE)
    # first find the strongest harmonic to anchor (handles a missing fundamental)
    found = []
    for h in range(1, hmax + 1):
        t = h * f_exp
        if t > RATE / 2 * 0.9:
            break
        fh, mag = peak_near(F, f, t, width)
        if fh and fh > 0 and mag > 0:
            found.append((h, fh, mag))
    if not found:
        return None, None, None
    top = max(m for _, _, m in found)
    use = [(h, fh, m) for h, fh, m in found if m > top * 1e-3]
    w = np.array([m for _, _, m in use])
    if not w.sum() > 0:
        return None, None, None
    est = np.array([fh / h for h, fh, _ in use])
    f0 = float((est * w).sum() / w.sum())
    inh = [abs(1200 * math.log2(fh / (h * f0))) for h, fh, _ in use if h > 1]
    inh = float(np.mean(inh)) if inh else 0.0
    # junk: energy outside +-40 cents of each harmonic up to 12 kHz
    mask = np.zeros_like(F, dtype=bool)
    h = 1
    while h * f0 < min(12000, RATE / 2):
        lo, hi = h * f0 * 2 ** (-40 / 1200), h * f0 * 2 ** (40 / 1200)
        mask[np.searchsorted(f, lo):np.searchsorted(f, hi)] = True
        h += 1
    band = (f > 40) & (f < 12000)
    harm = F[band & mask].sum()
    junk = F[band & ~mask].sum()
    jdb = 10 * math.log10(max(junk, 1e-20) / max(harm, 1e-20))
    return f0, inh, jdb


def stray_partial_db(seg, f0, RATE=RATE):
    """Loudest spectral peak more than 40 cents from every harmonic of f0, in dB
    against the loudest harmonic (up to 12 kHz). Over 0 dB: an off-key partial
    leads the note (the music box's 5.69 x f0 ping, Ch6 audio review P2)."""
    F, f = spectrum(seg, RATE=RATE)
    mask = np.zeros_like(F, dtype=bool)
    h = 1
    while h * f0 < min(12000, RATE / 2):
        lo, hi = h * f0 * 2 ** (-40 / 1200), h * f0 * 2 ** (40 / 1200)
        mask[np.searchsorted(f, lo):np.searchsorted(f, hi)] = True
        h += 1
    band = (f > 0.6 * f0) & (f < 12000)
    hp, sp = F[band & mask], F[band & ~mask]
    if not len(hp) or not len(sp):
        return -99.0
    return 10 * math.log10(max(sp.max(), 1e-20) / max(hp.max(), 1e-20))


# Bells are heard at their nominal partial, which sits near 2 x the written note
# (an octave up), not at the series the harmonic fit finds: the fit left the bell
# 27 cents flat by ear (Veil review: partials 1.205, 1.970, 2.88, 3.94, 5.09).
PITCH_PARTIAL = {'bell': 2}


def instrument_pitch(name, seg, f_exp, width=150, RATE=RATE, hmax=8):
    """harmonic_pitch, but on the partial the ear tracks for instruments in
    PITCH_PARTIAL (returned divided back to the written note)."""
    k = PITCH_PARTIAL.get(name)
    if k:
        f, inh, jdb = harmonic_pitch(seg, f_exp * k, width=width, RATE=RATE, hmax=1)
        return (f / k if f else None), inh, jdb
    return harmonic_pitch(seg, f_exp, width=width, RATE=RATE, hmax=hmax)
