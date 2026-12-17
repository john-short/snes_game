"""Integrated loudness (ITU-R BS.1770 LUFS) and the game's loudness plan.

Story/music review r1 found the songs unbalanced: random battles quieter than
the Dry Flats they interrupt, tower guardians no louder than their towers, field
songs spread over 5.3 LU. Every song now has a target band below; `song_report.py
--loud` renders each song, prints its LUFS against the band and the #gain (dB)
that would centre it, and exits 1 if any song is outside its band.

Bands (LUFS, louder is closer to 0). A fight sits 2-4 dB over the field it
interrupts, so the cut to battle lifts instead of sagging.
"""

import math

import numpy as np


def lfilter(b, a, x, axis=0):
    """Biquad applied by its magnitude response in the frequency domain (no
    scipy here). Only energy is measured, so the phase does not matter."""
    n = x.shape[0]
    X = np.fft.rfft(x, axis=0)
    z = np.exp(-1j * np.pi * np.arange(X.shape[0]) / (X.shape[0] - 1))
    H = np.abs((b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z))
    return np.fft.irfft(X * H[:, None] if x.ndim > 1 else X * H, n, axis=0)

# group: (centre, half width)
BANDS = {
    'quiet':  (-19.5, 1.0),    # inns, sorrow, small scene rooms
    'field':  (-17.25, 0.75),  # towns, roads, dungeons, towers
    'scene':  (-16.75, 1.0),   # set pieces over a field map (siege, flood, a character theme)
    'title':  (-16.0, 0.75),
    'battle': (-14.75, 0.6),   # random battle: 2.5 dB over the field band
    'boss':   (-14.0, 0.6),    # bosses and guardians: over random battles and towers
}
# The bands sit where the fights fit under the clip point: a fight's peaks run
# about 12 dB over its LUFS, and the driver clips at 0 dBFS.
_UNUSED = {
}

GROUP = {
    'inn': 'quiet', 'veilinn': 'quiet', 'sorrow': 'quiet', 'solenne': 'quiet', 'mystery': 'quiet',
    'title': 'title',
    'battle': 'battle', 'skirmish': 'battle',
    'boss': 'boss', 'proctor': 'boss', 'engine': 'boss', 'bellwraith': 'boss', 'frigate': 'boss',
    'tower_boss': 'boss', 'argus': 'boss', 'hoarfrost': 'boss',
    'flood': 'scene', 'keeper': 'scene', 'corvane': 'scene', 'siege': 'scene', 'tamsin': 'scene',
    'tidal': 'scene', 'osk': 'scene', 'relit': 'scene',
    'meridian_guns': 'boss', 'corvane_duel': 'boss', 'regulator': 'boss', 'warden': 'boss',
    'keeper_v1': 'quiet', 'keeper_v2': 'scene', 'keeper_v3': 'scene', 'keeper_v4': 'boss',
    'ending': 'scene', 'credits': 'scene',
}
SKIP = {'sfxdemo', 'none', 'test', 'victory', 'gameover', 'tuning', 'vibrato', 'audition', 'sustain'}   # jingles and tool songs


def band(name):
    return BANDS[GROUP.get(name, 'field')]


def kweight(x, sr):
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = math.tan(math.pi * f0 / sr)
    Vh = 10 ** (G / 20)
    Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    b = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    y = lfilter(b, a, x, axis=0)
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = math.tan(math.pi * f0 / sr)
    a0 = 1 + K / Q + K * K
    return lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], y, axis=0)


def lufs(x, sr):
    """Gated integrated loudness of a stereo float array (n, 2)."""
    y = kweight(x, sr)
    blk, hop = int(0.4 * sr), int(0.1 * sr)
    ms = np.array([np.mean(y[i:i + blk] ** 2, axis=0).sum() for i in range(0, len(y) - blk, hop)])
    if not len(ms):
        return -99.0
    L = -0.691 + 10 * np.log10(ms + 1e-12)
    g = ms[L > -70]
    if not len(g):
        return -99.0
    Lg = -0.691 + 10 * np.log10(g.mean())
    g2 = g[-0.691 + 10 * np.log10(g) > Lg - 10]
    return float(-0.691 + 10 * np.log10(g2.mean()))
