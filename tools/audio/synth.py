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
    """One sample plus its envelope. `div` decimates a one-shot (its native note
    goes up an octave per halving); `maxlen` cuts AFTER decimation (it once cut
    before, which halved every one-shot: audio review C2). `ring`: the driver
    lets the note ring through gates and rests (one-shots with a decaying tail)."""

    def __init__(self, name, samples, loop, native, a=15, d=7, sl=7, sr=0, gain=0x7F, div=1,
                 maxlen=None, ring=False):
        self.name = name
        if div > 1:
            assert loop is None, 'decimate before adding a loop (use oneshot())'
            samples = to_i16(decimate(np.asarray(samples, dtype=np.float64) / 32767, div))
            native = native + 12 * int(math.log2(div))
        if maxlen:
            samples = samples[:maxlen]
        self.samples = samples
        self.loop = loop
        self.native = native
        self.adsr1, self.adsr2 = adsr(a, d, sl, sr)
        self.gain = gain
        self.ring = ring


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


def pluck(note, n, rolloff=1.5, pos=0.15, tau1=1.0, hdecay=0.6, fmax=9000, inharm=0.0,
          noise_amt=0.04, body=None, seed=1):
    """Additive plucked string (audio review r2 M2: Karplus-Strong from a random
    burst gave a noise-seeded spectrum with a weak fundamental). Harmonic h has
    amplitude |sin(pi h pos)| / h^rolloff (pluck position), decays with time
    constant tau1 / (1 + hdecay (h-1)) so the tone darkens as it rings, and is
    stretched by `inharm` (stiff strings). `body` = [(fc, bw, gain)] resonances.
    A short low-passed noise tick gives the finger/plectrum. Returns samples."""
    f = note_freq(note)
    t = np.arange(n) / SR
    rng = np.random.RandomState(seed)
    x = np.zeros(n)
    h = 1
    while True:
        fh = h * f * math.sqrt(1 + inharm * h * h)
        if fh > fmax:
            break
        a = abs(math.sin(math.pi * h * pos)) / h ** rolloff
        if body:
            a *= 1 + sum(g / (1 + ((fh - fc) / bw) ** 2) for fc, bw, g in body)
        tau = tau1 / (1 + hdecay * (h - 1))
        x += a * np.sin(2 * math.pi * fh * t + rng.uniform(0, 2 * math.pi)) * np.exp(-t / tau)
        h += 1
    x *= np.minimum(1.0, t / 0.0015)                 # 1.5 ms rise: no click at KON
    tick = lowpass(rng.uniform(-1, 1, n), 3000) * np.exp(-t / 0.004)
    x = normalize(x) + noise_amt * normalize(tick)
    return normalize(x)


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


def loop_fit(period, lo, hi, kmin=1, tol=1.0):
    """A loop length L (a multiple of 16 samples, lo..hi) holding a whole number
    of periods k. The loop's repeat rate sets the pitch (k * rate / L), so the
    error is measured in cents, not in samples: 0.1 period off over 3 periods is
    +-50 cents (the owner heard the pizzicato, timpani and marimba out of tune;
    tools/audio/tuning.py). Takes the shortest L within `tol` cents, else the
    best. Returns (L, k)."""
    best = None
    lo = max(16, lo // 16 * 16)
    for L in range(lo, max(lo, hi) + 1, 16):
        k = round(L / period)
        if k < kmin:
            continue
        c = abs(1200 * math.log2(k * period / L))
        if c <= tol:
            return L, k
        if best is None or c < best[2]:
            best = (L, k, c)
    return best[0], best[1]


def tail_loop(x, period, L_target=512, exact=False):
    """Loop the end of a decaying one-shot so it can ring on under the ADSR
    sustain-rate fade instead of stopping dead (audio review C2). The loop is a
    whole number of periods, a multiple of 16 samples, and cross-faded into the
    stretch just before it, so the seam is continuous. Returns (x, loop_start)."""
    x = np.asarray(x, dtype=np.float64)
    N = len(x) // 16 * 16
    if exact:
        L = L_target
    else:
        L, _ = loop_fit(period, max(64, L_target // 2) // 16 * 16, (N - 16) // 2)
    N = len(x) // 16 * 16
    assert N >= 2 * L + 16, 'one-shot too short for its tail loop'
    x = x[:N]
    start = N - L
    w = np.arange(L) / L
    seg = x[start:N] * (1 - w) + x[start - L:start] * w
    return np.concatenate([x[:start], seg]), start


def oneshot(name, x, gen_note, div, secs, loop_len=512, sr=14, d=7, sl=7, peak=0.85, emph=3.0, **kw):
    """A decaying pitched (or noisy) one-shot: decimate, keep `secs`, loop the tail
    and let ADSR sustain-rate `sr` fade it. Native note = gen_note + 12*log2(div).
    `emph` caps the treble pre-emphasis gain."""
    x = normalize(emphasize(np.asarray(x, dtype=np.float64), div, emph))
    if div > 1:
        x = decimate(x, div)
    rate = SR / div
    x = x[:int(secs * rate) // 16 * 16 + 16]
    period = rate / note_freq(gen_note)
    x, start = tail_loop(x, period, loop_len)
    native = gen_note + 12 * int(math.log2(div))
    return Instrument(name, to_i16(normalize(x) * peak), start, native, a=15, d=d, sl=sl, sr=sr,
                      ring=True, **kw)


def emphasis(f):
    """Treble pre-emphasis: the S-DSP's Gaussian interpolation and BRR dull the top
    end, and r1 measured every song as dark (audio review M2/M3). About +4 dB at
    3.5 kHz, capped at +9.5 dB."""
    return np.minimum(3.0, 1 + (np.asarray(f, dtype=np.float64) / 3500.0) ** 1.4)


def emphasize(x, rate_scale=1.0, cap=3.0):
    """Apply emphasis() to a one-shot through the FFT; rate_scale = playback /
    generation speed at the native note (2 for div=2). `cap` limits the gain
    (plucks use about +4 dB: audio review r2 M2)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR) * rate_scale
    return np.fft.irfft(X * np.minimum(cap, emphasis(f)), len(x))


def wave(note, L_target, att_n, amp_fn, detunes=((0, 1.0),), fmax=14000, seed=1, bright=True):
    """Additive attack + seamless loop in one pass. amp_fn(h, t) gives harmonic h's
    amplitude over sample times t (scalar or array) and must be constant from
    t >= att_n on, so the loop [att_n, att_n + L) is exactly periodic.
    `detunes` = (cycles offset, gain) components: offsets beat slowly (chorus).
    Returns (float samples, loop_start, L).
    Detune with care: a component dc cycles off in a loop of k periods is
    1200*log2(1 + dc/k) cents off, and loops hold only 7-20 periods, so dc=1 is
    a whole semitone, not a chorus (the choir, pad and accordion were clusters
    of notes 1-3 semitones apart until the owner heard it; none use it now)."""
    f = note_freq(note)
    L, k = loop_fit(SR / f, max(64, L_target * 3 // 4) // 16 * 16, L_target * 2, kmin=2)
    att_n = (att_n + 15) // 16 * 16
    n = att_n + L
    t = np.arange(n)
    x = np.zeros(n)
    rng = random.Random(seed)
    for dc, g in detunes:
        kk = k + dc
        h = 1
        while SR * kk * h / L < fmax:
            a = amp_fn(h, t)
            if bright:
                a = a * emphasis(SR * kk * h / L)
            if np.any(a):
                x += g * a * np.sin(2 * math.pi * h * kk * t / L + rng.random() * 2 * math.pi)
            h += 1
    return x, att_n, L


def ramp(t, n):
    """0 -> 1 over n samples, then 1."""
    return np.clip(t / max(1, n), 0, 1)


def build_instruments():
    """Audio review M2/M3: every sustained instrument has an attack transient and
    a longer loop (detuned components beat for movement); one-shots ring on a
    looped tail; native notes sit in the middle of where songs play them."""
    I = []

    def sustained(name, x, start, note, peak=0.85, **env):
        I.append(Instrument(name, to_i16(normalize(x) * peak), start, note, **env))

    def att_noise(n, total, tau, cutoff_lo, cutoff_hi, seed, level):
        """Band-passed noise burst that has died away by sample n."""
        z = noise(total, seed)
        z = lowpass(highpass(z, cutoff_lo), cutoff_hi)
        e = np.exp(-np.arange(total) / (tau * SR)) * (np.arange(total) < n)
        e *= np.clip((n - np.arange(total)) / 64.0, 0, 1)
        return normalize(z * e) * level

    # 0 piano: hammer thump + inharmonic-ish bright partials decaying into a 10-partial loop
    def piano_amp(h, t):
        base = 1.0 / (h ** 1.1) * (0.6 if h % 7 == 0 else 1.0)
        bright = 1.6 * np.exp(-t / (SR * (0.05 / (1 + h * 0.25))))
        return base * (0.55 + bright * (t < 4096)) if np.ndim(t) else base * 0.55
    x, st, L = wave(60, 1024, 2400, lambda h, t: (1.0 / h ** 1.1) * (0.55 + 1.4 * np.exp(-t / (SR * 0.035 / (1 + 0.3 * h))) * (np.clip(2400 - t, 0, 64) / 64)) if h <= 14 else 0,
                    fmax=12000, seed=11)
    x[:st] += att_noise(600, st, 0.004, 200, 3000, 21, 0.25)
    sustained('piano', x, st, 60, a=15, d=4, sl=3, sr=14)
    # 1 strings: rosin noise and a slower rise, 3 detuned saws, loop 2048
    rise = 1600
    x, st, L = wave(57, 2048, rise, lambda h, t: (1.0 / h ** 1.05) * (0.3 + 0.7 * ramp(t, rise * (0.5 + h / 20))) if h <= 18 else 0,
                    detunes=((0, 1.0), (1, 0.7), (-1, 0.6)), seed=12)
    x[:st] += att_noise(rise, st, 0.02, 2000, 8000, 22, 0.12)
    sustained('strings', x, st, 57, a=12, d=7, sl=7, sr=0)
    # 2 flute: breath chiff, octave overblow at the start, airy partials
    att = 1200
    x, st, L = wave(69, 1024, att, lambda h, t: [1.0, 0.32, 0.12, 0.06, 0.03, 0.015][h - 1] * (1 + (0.8 * (1 - ramp(t, att)) if h == 2 else 0)) if h <= 6 else 0, seed=13)
    x[:st] += att_noise(att, st, 0.012, 1500, 9000, 23, 0.35)
    sustained('flute', x, st, 69, a=13, d=7, sl=7, sr=0)
    # 3 bass: rounded saw with a plucky bright start
    att = 1600
    x, st, L = wave(36, 1024, att, lambda h, t: (1.0 / h ** 1.4) * (1 + 1.5 * (h > 2) * (1 - ramp(t, att))) if h <= 16 else 0, seed=14)
    sustained('bass', x, st, 36, a=15, d=5, sl=5, sr=10)
    # 4 harp: additive pluck (fundamental strongest, highs die first), native C4
    x = pluck(36, 16000, rolloff=1.15, pos=0.11, tau1=1.4, hdecay=0.45, fmax=7000, noise_amt=0.03, seed=2)
    I.append(oneshot('harp', x, 36, 2, 0.24, 512, sr=15, emph=1.6))
    # 5 bell: FM with fast inharmonic shimmer over a slow harmonic hum; native C5
    n = 20000
    f = note_freq(48)
    t = np.arange(n) / SR
    mod = 2.8 * np.exp(-t * 6) * np.sin(2 * math.pi * f * 3.5 * t)
    x = np.sin(2 * math.pi * f * t + mod) * np.exp(-t * 1.2)
    x += 0.35 * np.sin(2 * math.pi * f * 2 * t) * np.exp(-t * 2.0)
    x += 0.25 * np.sin(2 * math.pi * f * 2.76 * t) * np.exp(-t * 9)
    x += 0.15 * np.sin(2 * math.pi * f * 5.4 * t) * np.exp(-t * 14)
    I.append(oneshot('bell', x, 48, 2, 0.27, 512, sr=13))
    # 6 square lead (soft square, odd harmonics) with a tiny pulse-width sweep in
    att = 512
    x, st, L = wave(60, 512, att, lambda h, t: (1.0 / h) if h % 2 else 0.08 * (1 - ramp(t, att)) / h, seed=16)
    sustained('square', x, st, 60, a=15, d=7, sl=6, sr=0)
    # 7 choir 'ah': formants, breathy onset (no in-loop detune: see wave())
    def choir_amp(h, t, f0=note_freq(57)):
        fh = h * f0
        a = sum(g / (1 + ((fh - fc) / bw) ** 2) for fc, bw, g in ((700, 130, 1.0), (1220, 140, 0.5), (2600, 220, 0.3), (3300, 300, 0.12)))
        return a * (0.4 + 0.6 * ramp(t, 2000))
    x, st, L = wave(57, 2048, 2000, choir_amp, fmax=6000, seed=17)
    x[:st] += att_noise(1500, st, 0.03, 1500, 6000, 27, 0.08)
    sustained('choir', x, st, 57, a=9, d=7, sl=7, sr=0)
    # 8 brass: "blat" attack, the spectrum opens up over ~60 ms
    att = 2000
    x, st, L = wave(55, 1024, att, lambda h, t: (1.0 / h ** 0.85) * ramp(t, att * (0.15 + h / 24.0)) * (1 + 0.4 * (1 - ramp(t, att))) if h <= 24 else 0,
                    detunes=((0, 1.0), (1, 0.35)), seed=18)
    sustained('brass', x, st, 55, a=14, d=6, sl=6, sr=0)
    # 9 organ: drawbars with a key-click chiff
    att = 400
    x, st, L = wave(60, 1024, att, lambda h, t: {1: 1.0, 2: 0.8, 3: 0.25, 4: 0.6, 6: 0.3, 8: 0.4, 10: 0.12, 12: 0.15}.get(h, 0.0), seed=19)
    x[:st] += att_noise(att, st, 0.003, 1000, 10000, 29, 0.3)
    sustained('organ', x, st, 60, a=15, d=7, sl=7, sr=0)
    # 10 kick: pitch-swept sine
    n = 4000
    t = np.arange(n) / SR
    fsw = 45 + 120 * np.exp(-t * 35)
    ph = 2 * math.pi * np.cumsum(fsw) / SR
    x = np.sin(ph) * np.exp(-t * 14) + 0.3 * noise(n, 5) * np.exp(-t * 300)
    I.append(Instrument('kick', to_i16(normalize(x) * 0.9), None, 60, div=2, ring=True))
    # 11 snare: tone + noise, longer tail
    n = 6400
    t = np.arange(n) / SR
    x = 0.5 * np.sin(2 * math.pi * 190 * t) * np.exp(-t * 30) + highpass(noise(n, 9), 900) * np.exp(-t * 13)
    I.append(Instrument('snare', to_i16(normalize(x) * 0.85), None, 60, div=2, maxlen=2400, ring=True))
    # 12 hihat (closed)
    n = 1600
    x = highpass(noise(n, 11), 5000) * env_exp(n, 0.012)
    I.append(Instrument('hihat', to_i16(normalize(x) * 0.7), None, 60, ring=True))
    # 13 open hat: bright noise ringing on a looped tail
    n = 6000
    x = highpass(noise(n, 31), 4500) * env_exp(n, 0.06)
    xx = normalize(x)[:2048]
    loop = 1024
    I.append(Instrument('openhat', to_i16(xx * 0.6), len(xx) - loop, 60, a=15, d=7, sl=7, sr=18, ring=True))
    # 14 tom
    n = 8000
    t = np.arange(n) / SR
    fsw = 90 + 60 * np.exp(-t * 20)
    x = np.sin(2 * math.pi * np.cumsum(fsw) / SR) * np.exp(-t * 8)
    # maxlen 2200 (after div 2) = 4400 source samples cut the tail at a third of
    # full level: a click on every tom (audio Ch7 M2 review P2-5). Fade it out first.
    x[3000:4400] *= 0.5 + 0.5 * np.cos(np.linspace(0, math.pi, 1400))
    x[4400:] = 0
    I.append(Instrument('tom', to_i16(normalize(x) * 0.85), None, 60, div=2, maxlen=2200, ring=True))
    # 15 pizzicato: short pluck, native A3
    x = pluck(45, 9000, rolloff=0.9, pos=0.13, tau1=0.25, hdecay=0.5, fmax=7000, noise_amt=0.06,
              body=((300, 120, 0.8), (1100, 300, 0.8)), seed=4)
    I.append(oneshot('pizz', x, 45, 2, 0.14, 256, sr=20, emph=1.4))
    # 16 timpani: native C2, mallet thump, ringing body
    n = 16000
    t = np.arange(n) / SR
    f0 = note_freq(24)
    x = (np.sin(2 * math.pi * f0 * t) + 0.5 * np.sin(2 * math.pi * f0 * 1.5 * t) * np.exp(-t * 3) +
         0.3 * np.sin(2 * math.pi * f0 * 1.98 * t) * np.exp(-t * 4)) * np.exp(-t * 2.5)
    x += 0.5 * lowpass(noise(n, 17), 900) * np.exp(-t * 40)
    I.append(oneshot('timpani', x, 24, 2, 0.18, 512, sr=15))
    # 17 oboe/reed: nasal, with a reedy buzz onset
    att = 1000
    x, st, L = wave(64, 1024, att, lambda h, t: [0.5, 1.0, 0.85, 0.65, 0.5, 0.35, 0.28, 0.18, 0.12, 0.09, 0.06, 0.04][h - 1] * ramp(t, att * (0.3 + h / 14)) if h <= 12 else 0, seed=20)
    x[:st] += att_noise(att, st, 0.01, 1200, 7000, 30, 0.12)
    sustained('reed', x, st, 64, a=13, d=7, sl=7, sr=0)
    # 18 guitar: nylon pluck, native E3; body resonances around 100 and 220 Hz
    x = pluck(28, 16000, rolloff=1.0, pos=0.17, tau1=1.2, hdecay=0.35, fmax=7000, inharm=0.00004,
              noise_amt=0.05, body=((110, 40, 0.8), (230, 80, 0.6), (2500, 900, 0.3)), seed=8)
    I.append(oneshot('guitar', x, 28, 2, 0.24, 512, sr=15, emph=1.6))
    # 19 cello: darker chorus with bow noise
    rise = 1600
    x, st, L = wave(45, 2048, rise, lambda h, t: (1.0 / h ** 1.3) * (0.3 + 0.7 * ramp(t, rise * (0.4 + h / 16))) if h <= 16 else 0,
                    detunes=((0, 1.0), (1, 0.6)), fmax=9000, seed=21)
    x[:st] += att_noise(rise, st, 0.02, 800, 5000, 31, 0.1)
    sustained('cello', x, st, 45, a=11, d=7, sl=7, sr=0)
    # 20 pad: warm and slow (its 'chorus' was a note 150 cents sharp and one 300 flat)
    x, st, L = wave(57, 2048, 0, lambda h, t: 1.0 / h ** 1.9 if h <= 8 else 0, seed=22)
    sustained('pad', x, st, 57, a=8, d=7, sl=7, sr=0)
    # 21 marimba: wooden bar, native C5
    n = 9000
    f = note_freq(48)
    t = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * t) + 0.35 * np.sin(2 * math.pi * f * 4 * t) * np.exp(-t * 25) +
         0.1 * np.sin(2 * math.pi * f * 9.2 * t) * np.exp(-t * 60)) * np.exp(-t * 5)
    I.append(oneshot('marimba', x, 48, 2, 0.16, 256, sr=19))
    # 22 horn: round, dark brass with a soft swell (the heroic voice)
    att = 2400
    x, st, L = wave(53, 1024, att, lambda h, t: (1.0 / h ** 1.5) * ramp(t, att * (0.3 + h / 16.0)) if h <= 14 else 0,
                    detunes=((0, 1.0), (1, 0.3)), seed=23)
    sustained('horn', x, st, 53, a=12, d=7, sl=7, sr=0)
    # 23 fiddle: solo violin, bright body resonances, bow scratch onset
    def fiddle_amp(h, t, f0=note_freq(67)):
        fh = h * f0
        body = sum(g / (1 + ((fh - fc) / bw) ** 2) for fc, bw, g in ((450, 150, 0.7), (2800, 600, 1.0), (4500, 900, 0.5)))
        return (0.35 + body) / h ** 0.7 * (0.4 + 0.6 * ramp(t, 900))
    x, st, L = wave(67, 1024, 900, fiddle_amp, fmax=12000, seed=24)
    x[:st] += att_noise(700, st, 0.008, 2500, 10000, 34, 0.25)
    sustained('fiddle', x, st, 67, a=14, d=7, sl=7, sr=0)
    # 24 whistle: tin whistle, near-sine with a breathy chiff
    att = 800
    x, st, L = wave(76, 512, att, lambda h, t: [1.0, 0.12, 0.05][h - 1] if h <= 3 else 0, seed=25)
    x[:st] += att_noise(att, st, 0.01, 3000, 11000, 35, 0.3)
    sustained('whistle', x, st, 76, a=14, d=7, sl=7, sr=0)
    # 25 music box: bright tine, native C6
    n = 12000
    f = note_freq(60)
    t = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * t) * np.exp(-t * 2.2) + 0.4 * np.sin(2 * math.pi * f * 3 * t) * np.exp(-t * 6) +
         0.3 * np.sin(2 * math.pi * f * 5.9 * t) * np.exp(-t * 30))
    I.append(oneshot('musicbox', x, 60, 2, 0.18, 256, sr=15))
    # 26 woodblock: hollow knock
    n = 1104
    t = np.arange(n) / SR
    x = (np.sin(2 * math.pi * 1100 * t) + 0.5 * np.sin(2 * math.pi * 1720 * t)) * np.exp(-t * 70)
    x += 0.2 * noise(n, 36) * np.exp(-t * 400)
    I.append(Instrument('woodblock', to_i16(normalize(x) * 0.8), None, 60, ring=True))
    # 27 shaker: soft filtered noise swish
    n = 2400
    t = np.arange(n) / SR
    x = lowpass(highpass(noise(n, 37), 3500), 9000) * np.sin(math.pi * np.arange(n) / n) ** 2
    I.append(Instrument('shaker', to_i16(normalize(x) * 0.6), None, 48, div=2, ring=True))
    # 28 accordion: reed partials (one reed: a detuned second reed in a loop this
    # short sat 120 cents off, see wave())
    att = 600
    x, st, L = wave(60, 2048, att, lambda h, t: [1.0, 0.7, 0.75, 0.5, 0.45, 0.3, 0.25, 0.18, 0.12, 0.08][h - 1] * ramp(t, att) if h <= 10 else 0,
                    seed=26)
    sustained('accordion', x, st, 60, a=14, d=7, sl=7, sr=0)
    return I


INSTRUMENTS = None


def instruments():
    global INSTRUMENTS
    if INSTRUMENTS is None:
        import recorded                     # CC0 recordings replace synth voices by name
        INSTRUMENTS = recorded.apply(build_instruments())
    return INSTRUMENTS


def names():
    return [i.name for i in instruments()]
