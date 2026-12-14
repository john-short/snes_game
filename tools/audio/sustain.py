#!/usr/bin/env python3
"""Sustain check for wind, bowed and voice instruments, in the emulator output.

    python3 tools/audio/sustain.py [inst ...]

The owner heard the flute as "a drunk violin": a rapid attack and a vibrato far
too fast. The cause was in the instrument itself, not the songs: the recording
had its player's vibrato in it, and the instrument loops 66 ms of it, so every
held note wobbled at the loop rate (15 Hz at A4, faster higher up).

Renders the generated 'sustain' song (soundbank.sustain_song: C4, A4 and E5 held
two seconds, no V) and for each note measures
  attack   10 % to 90 % of the note's first peak (ms). A flute or a bowed note speaks in
           40-100 ms; under 20 ms reads as a synth or a pluck
  trem     level wobble over 0.4-1.9 s: p95 - p5 of the 10 ms RMS (dB), and its
           strongest rate between 3 and 25 Hz
  wob      pitch wobble over the same span: p95 - p5 of the 25 ms pitch frames
           (cents), and its strongest rate
A held note with no V should be steady: the songs' `V` adds the vibrato. Exit 1
if any note has trem over TREM_DB or wob over WOB_C, or (instruments in
SOFT_ATTACK) an attack under ATTACK_MS. tools/audio/vibcheck.py lints the songs'
V settings for these instruments.
"""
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
import mml  # noqa: E402
from pitch import harmonic_pitch  # noqa: E402
from tuning import onsets, midi_of  # noqa: E402

RATE = SR.RATE
TREM_DB = 1.5
WOB_C = 8.0
WOB_ENSEMBLE = 10.0    # sections (violins, cellos) chorus by nature
ENSEMBLE = {'strings', 'cello'}
ATTACK_MS = 30.0
SHRILL_PCT = 25.0   # share of a held note's energy above 4 kHz (Ch7/8 music review P1: violin o5g+ 39 %)
SOFT_ATTACK = {'flute', 'reed', 'strings', 'cello', 'choir', 'horn'}
STEP = 4.5          # two wholes + a quarter at 120 bpm


def rate_of(sig, fs):
    sig = np.asarray(sig) - np.mean(sig)
    if len(sig) < 16:
        return 0.0
    n = 1 << 12
    S = np.abs(np.fft.rfft(sig * np.hanning(len(sig)), n))
    f = np.fft.rfftfreq(n, 1 / fs)
    band = (f >= 3) & (f <= 25)
    return float(f[band][np.argmax(S[band])])


def true_start(x, s0):
    """Step back from the detected onset to where the note really starts (the
    last 5 ms block under -60 dB within 0.3 s before it)."""
    b = int(0.005 * RATE)
    j = s0
    while j > s0 - int(0.3 * RATE) and np.sqrt((x[j - b:j] ** 2).mean()) > 1e-3:
        j -= b
    return j


def measure_note(x, s0, f_exp):
    s0 = true_start(x, s0)
    blk = int(0.01 * RATE)
    seg = x[s0:s0 + int(2.0 * RATE)]
    n = len(seg) // blk
    r = np.sqrt((seg[:n * blk].reshape(n, blk) ** 2).mean(1)) + 1e-9
    held = np.median(r[40:190])
    top = max(held, r[:40].max())       # rise to the note's first peak (an accent may overshoot the hold)
    i10 = int(np.argmax(r > 0.1 * top))
    i90 = int(np.argmax(r > 0.9 * top))
    attack = max(0, i90 - i10) * 10.0
    db = 20 * np.log10(r[40:190])
    trem = float(np.percentile(db, 95) - np.percentile(db, 5))
    trate = rate_of(db, 100)
    fl, hop = int(0.025 * RATE), int(0.005 * RATE)
    tr = []
    for j in range(s0 + int(0.4 * RATE), s0 + int(1.9 * RATE) - fl, hop):
        g, _, _ = harmonic_pitch(x[j:j + fl], f_exp, width=100, hmax=6)
        tr.append(1200 * math.log2(g / f_exp) if g else np.nan)
    tr = np.array(tr)
    tr = tr[~np.isnan(tr)]
    wob = float(np.percentile(tr, 95) - np.percentile(tr, 5)) if len(tr) > 20 else 0.0
    wrate = rate_of(tr, 200) if len(tr) > 20 else 0.0
    held_seg = x[s0 + int(0.4 * RATE):s0 + int(1.9 * RATE)]
    P = np.abs(np.fft.rfft(held_seg * np.hanning(len(held_seg)))) ** 2
    f = np.fft.rfftfreq(len(held_seg), 1 / RATE)
    bright = float(100 * P[f > 4000].sum() / max(P[f > 30].sum(), 1e-12))
    return dict(attack=attack, trem=trem, trate=trate, wob=wob, wrate=wrate, bright=bright)


def render():
    ids = SR.song_ids()
    meta = json.load(open(os.path.join(ROOT, 'build', 'audio', 'sustain.json')))
    rom = open(os.path.join(ROOT, 'build', 'lantern.sfc'), 'rb').read()
    off = SR.title_patch_offset(rom, ids)
    secs = int(STEP * len(meta['notes']) * len(meta['names'])) + 6
    e = SR.render(rom, off, ids['sustain'], secs)
    x = SR.to_array(bytes(e.audio or b'')).mean(1)
    e.close()
    nz = np.nonzero(np.abs(x) > 1e-3)[0]
    t0 = int(nz[0]) if len(nz) else 0
    ons = onsets(x, t0, len(meta['names']) * len(meta['notes']), STEP)
    rows = []
    for i, name in enumerate(meta['names']):
        for k, tok in enumerate(meta['notes']):
            m = midi_of(tok)
            res = measure_note(x, ons[i * len(meta['notes']) + k], 440 * 2 ** ((m - 69) / 12))
            rows.append(dict(name=name, note=tok, **res))
    return rows


def main():
    only = set(sys.argv[1:])
    bad = 0
    for r in render():
        if only and r['name'] not in only:
            continue
        flags = []
        if r['trem'] > TREM_DB:
            flags.append('TREMOLO')
        if r['wob'] > (WOB_ENSEMBLE if r['name'] in ENSEMBLE else WOB_C):
            flags.append('WOBBLE')
        if r['name'] in SOFT_ATTACK and r['attack'] < ATTACK_MS:
            flags.append('HARD ATTACK')
        top = mml.TOP.get(r['name'])
        if r['bright'] > SHRILL_PCT and (top is None or midi_of(r['note']) - 12 <= top):
            flags.append('SHRILL')
        bad += bool(flags)
        print(f"{r['name']:8s} {r['note']:5s} attack {r['attack']:5.0f} ms  trem {r['trem']:4.1f} dB @{r['trate']:4.1f} Hz  "
              f"wob {r['wob']:5.1f} c @{r['wrate']:4.1f} Hz  >4k {r['bright']:4.1f} %  {' '.join(flags)}", flush=True)
    print(f'{bad} held notes unsteady or too hard')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
