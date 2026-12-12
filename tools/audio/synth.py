#!/usr/bin/env python3
"""Instrument synthesis. Every instrument sample in the game is generated here from
maths (additive, FM, Karplus-Strong, filtered noise, formants).

Each instrument: samples (int16 list at 32 kHz), loop start (or None), native note
(note number the sample plays at pitch $1000; C0 = 0, A4 = 57), ADSR/GAIN bytes."""

import math
import random

import numpy as np

SR = 32000


def note_freq(n):
    return 440.0 * 2 ** ((n - 57) / 12)


def find_loop(target_note, max_len=1024, min_len=32):
    """Find loop length L (multiple of 16) and cycle count k so 32000*k/L is
    within a few cents of the target note. Returns (L, k, cents_error)."""
    f = note_freq(target_note)
    best = None
    for L in range(min_len, max_len + 1, 16):
        k = round(f * L / SR)
        if k < 1:
            continue
        fr = SR * k / L
        cents = abs(1200 * math.log2(fr / f))
        if best is None or cents < best[2] - 0.01:
            best = (L, k, cents)
            if cents < 1.0:
                break
    return best


def normalize(x, peak=0.8):
    x = np.asarray(x, dtype=np.float64)
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def to_i16(x):
    return [int(v) for v in np.clip(np.round(np.asarray(x) * 32767), -32768, 32767)]


def adsr(a, d, sl, sr):
    return (0x80 | (d << 4) | a, (sl << 5) | sr)


class Instrument:
    def __init__(self, name, samples, loop, native, a=15, d=7, sl=7, sr=0, gain=0x7F, div=1, maxlen=None):
        self.name = name
        if maxlen:
            samples = samples[:maxlen]
        if div > 1:
            assert loop is None, 'decimation only for one-shot samples'
            samples = to_i16(decimate(np.asarray(samples, dtype=np.float64) / 32767, div))
            native = native + 12 * int(math.log2(div))
        self.samples = samples
        self.loop = loop
        self.native = native
        self.adsr1, self.adsr2 = adsr(a, d, sl, sr)
        self.gain = gain


def periodic(harmonics, note, max_len=1024, min_len=64, phases=None):
    """Static periodic wave from harmonic amplitudes, looped seamlessly.
    Returns (samples float, loop_len, native_note)."""
    L, k, _ = find_loop(note, max_len, min_len)
    t = np.arange(L)
    x = np.zeros(L)
    rng = random.Random(len(harmonics))
    for h, amp in enumerate(harmonics, start=1):
        if amp == 0:
            continue
        ph = phases[h - 1] if phases else rng.random() * 2 * math.pi
        x += amp * np.sin(2 * math.pi * h * k * t / L + ph)
    return normalize(x), L


def looped(name, harmonics, note, attack=None, **env):
    """Instrument whose sample is a short attack (optional) followed by a loop."""
    loop, L = periodic(harmonics, note)
    if attack is not None:
        att = attack(L)
        data = np.concatenate([att, loop])
        start = len(att)
    else:
        data = loop
        start = 0
    return Instrument(name, to_i16(data * 0.85), start, note, **env)


def saw_harmonics(n, rolloff=1.0):
    return [1.0 / (h ** rolloff) for h in range(1, n + 1)]


def chorus_wave(note, n_harm, detune_cycles=1, L_target=2048, odd_only=False, rolloff=1.0):
    """Two/three detuned saw-like waves that are all periodic within the loop."""
    f = note_freq(note)
    best = None
    for L in range(L_target // 2, L_target * 2 + 1, 16):
        k = round(f * L / SR)
        cents = abs(1200 * math.log2(SR * k / L / f))
        if best is None or cents < best[2]:
            best = (L, k, cents)
    L, k, _ = best
    t = np.arange(L)
    x = np.zeros(L)
    for kk, amp in ((k, 1.0), (k + detune_cycles, 0.7), (k - detune_cycles, 0.7)):
        for h in range(1, n_harm + 1):
            if odd_only and h % 2 == 0:
                continue
            ph = (h * 1.7 + kk * 0.31) % (2 * math.pi)
            x += amp / (h ** rolloff) * np.sin(2 * math.pi * h * kk * t / L + ph)
    return normalize(x), L


def karplus(note, length, decay=0.996, brightness=0.5, seed=1):
    f = note_freq(note)
    period = SR / f
    N = int(round(period))
    rng = np.random.RandomState(seed)
    buf = rng.uniform(-1, 1, N)
    # soften initial burst
    for _ in range(int(3 * (1 - brightness)) + 1):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.zeros(length)
    idx = 0
    for i in range(length):
        out[i] = buf[idx]
        nxt = (idx + 1) % N
        buf[idx] = decay * 0.5 * (buf[idx] + buf[nxt])
        idx = nxt
    # resample so the string sounds exactly at `note`
    ratio = (SR / N) / f
    out = resample(out, ratio)
    return normalize(out), note


def resample(x, ratio):
    """Change pitch/speed by `ratio` (>1 = higher/shorter) with linear interpolation."""
    n = int(len(x) / ratio)
    src = np.arange(n) * ratio
    return np.interp(src, np.arange(len(x)), x)


def decimate(x, div):
    if div == 1:
        return x
    y = lowpass(lowpass(x, SR / (2 * div) * 0.8), SR / (2 * div) * 0.8)
    return y[::div]


def decaying_tail_loop(x, note, tail_cycles_len):
    """Append a seamless periodic loop matching the end of a decaying sample."""
    return x


def lowpass(x, cutoff):
    """Simple one-pole lowpass (cutoff in Hz)."""
    a = math.exp(-2 * math.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def noise(n, seed=7):
    return np.random.RandomState(seed).uniform(-1, 1, n)


def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def formant_vowel(note, formants, L_target=1024):
    """Additive 'ah' vowel: harmonics weighted by formant resonances."""
    f0 = note_freq(note)
    L, k, _ = find_loop(note, L_target, 256)
    f0 = SR * k / L
    t = np.arange(L)
    x = np.zeros(L)
    h = 1
    while h * f0 < 6000:
        fh = h * f0
        amp = 0.0
        for (fc, bw, g) in formants:
            amp += g / (1 + ((fh - fc) / bw) ** 2)
        x += amp * np.sin(2 * math.pi * h * k * t / L + h * 0.9)
        h += 1
    return normalize(x), L


def build_instruments():
    I = []
    # 0 piano-ish electric piano: harmonics decaying faster at the top, baked attack
    def ep_attack(L):
        n = L * 6
        f = note_freq(60)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for h, a in ((1, 1.0), (2, 0.5), (3, 0.25), (4, 0.15), (7, 0.08)):
            x += a * np.exp(-t * (2 + h * 4)) * np.sin(2 * math.pi * f * h * t)
        x += 0.3 * np.exp(-t * 60) * np.sin(2 * math.pi * f * 14 * t)
        return normalize(x) * 1.0
    I.append(looped('piano', [1.0, 0.35, 0.12, 0.05], 60, attack=None, a=15, d=4, sl=3, sr=14))
    # 1 strings: chorused saw
    w, L = chorus_wave(57, 14, 1, 2048, rolloff=1.1)
    I.append(Instrument('strings', to_i16(w * 0.85), 0, 57, a=10, d=7, sl=7, sr=0))
    # 2 flute
    def flute_attack(L):
        n = 512
        return normalize(noise(n, 3) * env_exp(n, 0.006) * 0.4)
    I.append(looped('flute', [1.0, 0.18, 0.06, 0.02], 69, a=11, d=7, sl=7, sr=0))
    # 3 bass: rounded saw
    I.append(looped('bass', saw_harmonics(10, 1.4), 36, a=15, d=5, sl=5, sr=10))
    # 4 harp (Karplus-Strong, non-looped decay plus quiet loop)
    x, nat = karplus(60, 9000, 0.9975, 0.6, seed=2)
    x = x * np.linspace(1, 0.6, len(x))
    I.append(Instrument('harp', to_i16(x * 0.85), None, nat, a=15, d=7, sl=7, sr=0, div=2, maxlen=8000))
    # 5 bell (FM, decaying, non-looped)
    n = 12000
    f = note_freq(72)
    t = np.arange(n) / SR
    mod = 3.5 * np.exp(-t * 3) * np.sin(2 * math.pi * f * 3.5 * t)
    x = np.sin(2 * math.pi * f * t + mod) * np.exp(-t * 2.2)
    I.append(Instrument('bell', to_i16(normalize(x) * 0.85), None, 72, a=15, d=7, sl=7, sr=0, div=2, maxlen=8000))
    # 6 square lead (soft square, odd harmonics)
    I.append(looped('square', [1 / h if h % 2 else 0 for h in range(1, 16)], 60, a=15, d=7, sl=6, sr=0))
    # 7 choir 'ah'
    w, L = formant_vowel(57, [(700, 110, 1.0), (1220, 120, 0.5), (2600, 200, 0.25)])
    I.append(Instrument('choir', to_i16(w * 0.85), 0, 57, a=9, d=7, sl=7, sr=0))
    # 8 brass: bright saw
    I.append(looped('brass', saw_harmonics(16, 0.9), 55, a=12, d=6, sl=6, sr=0))
    # 9 organ (drawbar-ish)
    I.append(looped('organ', [1.0, 0.8, 0.0, 0.6, 0.0, 0.3, 0.0, 0.4], 60, a=15, d=7, sl=7, sr=0))
    # 10 kick: pitch-swept sine
    n = 3200
    t = np.arange(n) / SR
    fsw = 45 + 110 * np.exp(-t * 35)
    ph = 2 * math.pi * np.cumsum(fsw) / SR
    x = np.sin(ph) * np.exp(-t * 14) + 0.3 * noise(n, 5) * np.exp(-t * 300)
    I.append(Instrument('kick', to_i16(normalize(x) * 0.9), None, 60, a=15, d=7, sl=7, sr=0, div=2))
    # 11 snare: tone + noise
    n = 4800
    t = np.arange(n) / SR
    x = 0.5 * np.sin(2 * math.pi * 190 * t) * np.exp(-t * 30) + \
        highpass(noise(n, 9), 900) * np.exp(-t * 16)
    I.append(Instrument('snare', to_i16(normalize(x) * 0.85), None, 60, a=15, d=7, sl=7, sr=0, div=2))
    # 12 hihat
    n = 1600
    x = highpass(noise(n, 11), 5000) * env_exp(n, 0.012)
    I.append(Instrument('hihat', to_i16(normalize(x) * 0.7), None, 60, a=15, d=7, sl=7, sr=0))
    # 13 crash
    n = 16000
    x = highpass(noise(n, 13), 3000) * env_exp(n, 0.25)
    I.append(Instrument('crash', to_i16(normalize(x) * 0.7), None, 60, a=15, d=7, sl=7, sr=0, div=2, maxlen=9000))
    # 14 tom
    n = 4800
    t = np.arange(n) / SR
    fsw = 90 + 60 * np.exp(-t * 20)
    x = np.sin(2 * math.pi * np.cumsum(fsw) / SR) * np.exp(-t * 9)
    I.append(Instrument('tom', to_i16(normalize(x) * 0.85), None, 60, a=15, d=7, sl=7, sr=0, div=2))
    # 15 pizzicato (short pluck)
    x, nat = karplus(57, 4000, 0.993, 0.3, seed=4)
    x = x * env_exp(len(x), 0.08)
    I.append(Instrument('pizz', to_i16(normalize(x) * 0.85), None, nat, a=15, d=7, sl=7, sr=0, div=2))
    # 16 timpani
    n = 9000
    t = np.arange(n) / SR
    f0 = note_freq(36)
    x = (np.sin(2 * math.pi * f0 * t) + 0.5 * np.sin(2 * math.pi * f0 * 1.5 * t) +
         0.3 * np.sin(2 * math.pi * f0 * 1.98 * t)) * np.exp(-t * 3.5)
    x += 0.4 * lowpass(noise(n, 17), 800) * np.exp(-t * 30)
    I.append(Instrument('timpani', to_i16(normalize(x) * 0.85), None, 36, a=15, d=7, sl=7, sr=0, div=2, maxlen=8000))
    # 17 oboe/reed
    I.append(looped('reed', [0.5, 1.0, 0.8, 0.6, 0.5, 0.3, 0.25, 0.15, 0.1, 0.08], 64, a=12, d=7, sl=7, sr=0))
    # 18 guitar (pluck, brighter)
    x, nat = karplus(52, 9000, 0.998, 0.8, seed=8)
    I.append(Instrument('guitar', to_i16(x * 0.85), None, nat, a=15, d=7, sl=7, sr=0, div=2))
    # 19 cello (darker chorus)
    w, L = chorus_wave(45, 10, 1, 2048, rolloff=1.4)
    I.append(Instrument('cello', to_i16(w * 0.85), 0, 45, a=10, d=7, sl=7, sr=0))
    # 20 pad (warm, slow)
    w, L = chorus_wave(57, 6, 2, 2048, odd_only=False, rolloff=2.0)
    I.append(Instrument('pad', to_i16(w * 0.85), 0, 57, a=8, d=7, sl=7, sr=0))
    # 21 marimba
    n = 5000
    f = note_freq(72)
    t = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * t) + 0.25 * np.sin(2 * math.pi * f * 4 * t) * np.exp(-t * 20)) * np.exp(-t * 6)
    I.append(Instrument('marimba', to_i16(normalize(x) * 0.85), None, 72, a=15, d=7, sl=7, sr=0, div=2))
    return I


INSTRUMENTS = None


def instruments():
    global INSTRUMENTS
    if INSTRUMENTS is None:
        INSTRUMENTS = build_instruments()
    return INSTRUMENTS


def names():
    return [i.name for i in instruments()]
