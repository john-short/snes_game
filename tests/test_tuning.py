"""Every instrument plays in tune at its native note (the owner heard many
badly out of tune; tools/audio/tuning.py measures the same in the emulator).
Offline: the instrument's own samples, loop repeated, at the native rate."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools', 'audio'))
import pitch      # noqa: E402
import recorded   # noqa: E402
import synth      # noqa: E402

UNPITCHED = {'kick', 'snare', 'hihat', 'openhat', 'tom', 'shaker', 'woodblock'}


def played(ins):
    x = np.asarray(ins.samples, dtype=np.float64) / 32768
    lp = x[ins.loop:]
    while len(x) < synth.SR:
        x = np.concatenate([x, lp])
    return x[int(0.12 * synth.SR):int(0.62 * synth.SR)]


def test_instruments_in_tune():
    bad = []
    for ins in synth.instruments():
        if ins.name in UNPITCHED or ins.loop is None:
            continue
        f_exp = synth.note_freq(ins.native)
        hm = 1 if ins.name in recorded.FUNDAMENTAL_ONLY else 8
        f, _, junk = pitch.instrument_pitch(ins.name, played(ins), f_exp, hmax=hm)
        c = 1200 * math.log2(f / f_exp)
        if abs(c) > 5:
            bad.append(f'{ins.name} {c:+.1f} c')
        if ins.name not in ('timpani', 'bell', 'musicbox') and junk > -6:
            bad.append(f'{ins.name} off-harmonic energy {junk:.1f} dB (detuned layers?)')
    assert not bad, bad


def test_loop_fit_cents():
    for period in (20.41, 54.48, 108.97, 194.16, 388.3):
        L, k = synth.loop_fit(period, 64, 2048)
        assert abs(1200 * math.log2(k * period / L)) <= 1.5, (period, L, k)
