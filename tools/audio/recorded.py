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
    'piano':    ('oneshot', 65, 0.20, 0.040, 9, dict(sr=13), 2.0),
    'strings':  ('sus', 54, 0.14, 0.100, 8, dict(a=12), 3.0),
    'cello':    ('sus', 38, 0.14, 0.110, 17, dict(a=10), 2.4),
    # the flute: three non-vibrato recordings as key zones (mml.ZONES), a soft
    # 96 ms attack (a=8; at a=14 it spoke in 6 ms, "a drunk violin" with the loop warble)
    'flute_lo': ('sus', 60, 0.10, 0.070, 12, dict(a=8), 2.4),
    'flute':    ('sus', 69, 0.10, 0.070, 12, dict(a=8), 2.4),
    'flute_hi': ('sus', 76, 0.10, 0.070, 10, dict(a=8), 2.0),
    'reed':     ('sus', 65, 0.12, 0.080, 9, dict(a=9), 2.0),
    'horn':     ('sus', 48, 0.14, 0.100, 15, dict(a=9), 1.6),
    'brass':    ('sus', 55, 0.12, 0.090, 8, dict(a=12), 3.0),
    'fiddle':   ('sus', 57, 0.12, 0.080, 8, dict(a=14), 3.0),
    'fiddle_hi': ('sus', 57, 0.12, 0.080, 22, dict(a=14), 1.2),
    'harp':     ('oneshot', 47, 0.22, 0.032, 10, dict(sr=15), 2.0),
    'pizz':     ('oneshot', 36, 0.16, 0.024, 14, dict(sr=19), 1.8),
    'timpani':  ('oneshot', 30, 0.22, 0.040, 24, dict(sr=15), 1.8),
    'marimba':  ('oneshot', 60, 0.12, 0.016, 12, dict(sr=18), 1.6),
    'musicbox': ('oneshot', 67, 0.16, 0.016, 12, dict(sr=15), 2.4),
    'bell':     ('oneshot', 60, 0.24, 0.040, 12, dict(sr=12), 2.4),
}


# Inharmonic drums: the pitch heard is the principal mode, which the harmonic
# search can't find (timpani modes ~1 : 1.5 : 2 : 2.7). Measured from the spectrum.
FIXED_F0 = {'timpani': 90.0, 'musicbox': 788.0}
# Bars and drums whose overtones are not harmonics: tuned and measured on the
# fundamental alone (a glockenspiel's partials sit at 3.0x, 5.7x, 8.9x; the
# harmonic fit read the music box 46 cents flat).
FUNDAMENTAL_ONLY = {'musicbox', 'timpani'}
# Cut a bar's high inharmonic partials (low-pass from lo x f0 to hi x f0 on the
# recording): the music box's 5.69 x f0 partial (two octaves and a tritone, 30 c
# sharp) was 9-10 dB louder than its fundamental, a shrill off-key ping over every
# note (Ch6 audio review P2). Its 1.0 and 3.03 partials stay.
TOP_PARTIAL = {'musicbox': (4.2, 5.2),
               # the violin's top (Ch7/8 music review P1): over G5 the A4 recording, with its
               # treble emphasis, put 39-46 % of the note over 4 kHz. Harmonics 1-4 kept.
               'fiddle_hi': (4.5, 7.0)}


# Zones built from another zone's recording, with their own row (storage rate,
# emphasis) and TOP_PARTIAL cut.
SOURCE = {'fiddle_hi': 'fiddle'}


def read(name):
    w = wave.open(os.path.join(DIR, SOURCE.get(name, name) + '.wav'))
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


def lowpass(x, rate, f0, f1):
    """Raised-cosine low-pass from f0 to f1 Hz (FFT). Against imaging: the DSP's
    Gaussian interpolation is a weak filter, so a sample stored at 13-19 kHz and
    played at its own pitch leaves mirror images of its top octave above its
    Nyquist (horn, oboe, marimba, pizzicato were 6-15 dB over the recording at
    8-12 kHz in the emulator: fizz the tuning check can't hear)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / rate)
    g = np.clip((f1 - f) / max(1.0, f1 - f0), 0, 1)
    g = 0.5 - 0.5 * np.cos(np.pi * g)
    return np.fft.irfft(X * g, len(x))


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


def level_loop(y, start, period):
    """Make the loop's level flat, seam included (the envelope is taken round the
    loop as a circle). What the loop still held of the player's swell, or the dip
    of the cross-fade, came back every pass: a 2-3 dB tremolo at the loop rate on
    every held note (5-24 Hz, faster up the range: the flute's "drunk violin").
    sustain.py measures it in the emulator."""
    y = np.asarray(y, dtype=np.float64).copy()
    lp = y[start:]
    L = len(lp)
    w = max(8, int(round(4 * period)))
    ext = np.concatenate([lp[-w:], lp, lp[:w]])
    env = np.sqrt(np.maximum(np.convolve(ext * ext, np.ones(w) / w, mode='same'), 1e-12))[w:w + L]
    g = env.mean() / env
    y[start:] = lp * g
    return y


def flutter_db(inst, period):
    """Level movement (p95 - p5, dB) over two passes of the loop."""
    x = np.asarray(inst.samples, dtype=np.float64)
    if inst.loop is None:
        return 0.0
    lp = x[inst.loop:]
    e = envelope(np.concatenate([lp, lp]), period)
    d = 20 * np.log10(e[len(lp) // 2:len(lp) * 3 // 2] + 1e-9)
    return float(np.percentile(d, 95) - np.percentile(d, 5))


def played_cents(inst, kind):
    """Pitch error (cents) of the instrument played at its native note: the loop
    for a sustained one (what a held note sounds), the first 0.3 s for a one-shot.
    Matches tools/audio/tuning.py's emulator measurement within a cent."""
    from pitch import instrument_pitch
    x = np.asarray(inst.samples, dtype=np.float64) / 32768
    if inst.loop is not None:
        lp = x[inst.loop:]
        while len(x) < synth.SR:
            x = np.concatenate([x, lp])
    f_exp = synth.note_freq(inst.native)
    if kind == 'sus':
        lp = np.asarray(inst.samples[inst.loop:], dtype=np.float64)
        seg = np.tile(lp, max(2, int(synth.SR * 0.5 / len(lp)) + 1))
    else:
        seg = x[int(0.03 * synth.SR):int(0.33 * synth.SR)]
    f, _, _ = instrument_pitch(inst.name, seg, f_exp, hmax=1 if inst.name in FUNDAMENTAL_ONLY else 8)
    return 1200 * math.log2(f / f_exp) if f else 0.0


def flatten_attack(x, f0, until=0.6, taper=0.07):
    """Retune the start of a sustained recording to its steady pitch. Players scoop
    into a note: the brass starts 90 cents flat and the cello 70 flat, the flute 25
    sharp, for 50-150 ms, and the instrument plays the first ~0.13 s of the recording
    before its loop, so every note started out of tune (Ch6 audio review). The pitch
    is tracked in 20 ms frames; the samples are re-read at a varying speed (slower
    where sharp) so the pitch holds, with the correction faded out by `until` s.
    That span covers the loop too (it is cut from about 0.13-0.35 s): the player's
    own vibrato caught in a loop jumped 20-30 cents at every seam (flute, cello),
    so the loop holds one pitch and the songs' `V` supplies the vibrato."""
    from pitch import harmonic_pitch
    sr = synth.SR
    fl, hop = int(0.02 * sr), int(0.0025 * sr)
    ts, cs = [], []
    for j in range(0, int((until + 0.05) * sr), hop):
        g, _, _ = harmonic_pitch(x[j:j + fl], f0, width=150)
        ts.append((j + fl / 2) / sr)
        cs.append(1200 * math.log2(g / f0) if g else 0.0)
    cs = np.array(cs)      # to f0 itself: the loop is cut as whole periods of f0, so a
                           # loop that ran even 8 cents off it jumped phase at each seam
    cs = np.array([np.median(cs[max(0, i - 2):i + 3]) for i in range(len(cs))])   # smooth
    cs = np.clip(cs, -150, 150)
    ts = np.array(ts)
    w = np.clip((until - ts) / taper, 0, 1)
    cs = cs * w
    tau, out = 0.0, []
    n = len(x)
    while tau < n - 2:
        i = int(tau)
        fr = tau - i
        out.append(x[i] * (1 - fr) + x[i + 1] * fr)
        c = np.interp(tau / sr, ts, cs, right=0.0)
        tau += 2 ** (-c / 1200)
    return np.array(out)


def build(name, row, report=None):
    """Build, then measure the pitch actually played and rebuild with the
    detected pitch corrected, until it is within half a cent. A sustained
    recording's loop catches one point of the player's vibrato, so the detected
    average pitch of the note was 10-20 cents off what the loop plays (violin,
    oboe, strings); the music box's partials fooled the detector by 46 cents."""
    kind = row[0]
    x = read(name)
    steady = (0.35, 1.2) if kind == 'sus' else (0.04, 0.35)
    f0 = FIXED_F0.get(name) or detect_f0(x, row[1], steady)
    if kind == 'sus':
        x = flatten_attack(x, f0)
    if name in TOP_PARTIAL:
        lo, hi = TOP_PARTIAL[name]
        x = lowpass(x, synth.SR, lo * f0, hi * f0)
    first = best = None
    for _ in range(5):
        got = build_at(name, row, x, f0)
        c = played_cents(got[0], kind)
        if first is None:
            first = c
        if best is None or abs(c) < abs(best[0]):
            best = (c, got)           # an ensemble may not converge: keep the closest
        if abs(c) < 0.5:
            break
        f0 *= 2 ** (c / 1200)
    c, (inst, period, info) = best
    if report is not None:
        report.append(info + f', tuned {first:+.1f} -> {c:+.1f} c'
                      + (f', loop flutter {flutter_db(inst, period):.1f} dB' if kind == 'sus' else ''))
    return inst


def build_at(name, row, x, f0):
    kind, expected, secs, loop_s, k, env, emph = row
    note = 57 + 12 * math.log2(f0 / 440.0)
    n = int(round(note))
    rate = synth.SR * 2 ** (-k / 12)
    x = synth.emphasize(x, 1.0, emph)
    # f0 -> note_freq(n) at the storage rate
    ratio = (rate / synth.SR) * (f0 / synth.note_freq(n))
    y = resample(x, ratio)
    y = lowpass(y, rate, 0.36 * rate, 0.46 * rate)
    period = rate / synth.note_freq(n)
    L0 = max(64, int(round(loop_s * rate / 16)) * 16)
    # a loop of whole periods (in cents: synth.loop_fit), multiple of 16 samples
    hi = L0 * 2 if kind == 'sus' else (max(int(secs * rate) // 16 * 16 + 16, 64) - 48) // 2
    L, _ = synth.loop_fit(period, max(64, L0 * 3 // 4), max(hi, L0))
    if kind == 'sus':
        a = max(int(secs * rate) // 16 * 16, L + 16)
        y = flatten(y[:a + L], a - L, a + L, period)
        y, start = short_xfade_loop(y, a, L, period)
        y = level_loop(y, start, period)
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
    info = (f'{name:9s} f0 {f0:7.1f} Hz = note {note:6.2f} -> {n} ({(note - n) * 100:+.0f} c), '
            f'rate {rate:6.0f}, native {n + k}, {len(inst.samples)} samples '
            f'({len(inst.samples) // 16 * 9} B BRR), loop {inst.loop} (L {len(inst.samples) - inst.loop})')
    return inst, period, info


# Extra key zones with no synth counterpart, appended after the bank in this
# order (instrument numbers never shift).
EXTRA = ['flute_lo', 'flute_hi', 'fiddle_hi']
# Zones that borrow a recording already in the bank: name -> (recording, envelope
# from). Low strings were the D3 cello's range stretched 2 octaves down from F#3;
# the cello's top was its D3 recording a tenth up. Appended after EXTRA, in order.
ALIAS = {'strings_lo': ('cello', 'strings'), 'cello_hi': ('fiddle', 'cello'),
         'strings_hi': ('fiddle_hi', 'strings'), 'cello_top': ('fiddle_hi', 'cello')}   # over F#5 the strings were as shrill as the violin


def apply(insts, report=None):
    """Replace synth instruments by recorded ones where a sample exists, then
    append the extra key zones."""
    out = []
    for ins in insts:
        row = TABLE.get(ins.name)
        if row and os.path.exists(os.path.join(DIR, ins.name + '.wav')):
            out.append(build(ins.name, row, report))
        else:
            out.append(ins)
    for name in EXTRA:
        if os.path.exists(os.path.join(DIR, SOURCE.get(name, name) + '.wav')):
            out.append(build(name, TABLE[name], report))
    by = {i.name: i for i in out}
    for name, (src, env) in ALIAS.items():
        if src in by and env in by:
            out.append(alias(name, by[src], by[env]))
    return out


def alias(name, src, env):
    """A key zone that plays another instrument's recording (no ARAM for samples:
    soundbank.py shares the BRR) with this instrument's envelope."""
    import copy
    z = copy.copy(src)
    z.name = name
    z.adsr1, z.adsr2, z.gain, z.ring = env.adsr1, env.adsr2, env.gain, env.ring
    return z


if __name__ == '__main__':
    rep = []
    apply(synth.build_instruments(), rep)
    print('\n'.join(rep))
