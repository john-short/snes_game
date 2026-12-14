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
  stray   loudest partial more than 40 cents off every harmonic, dB against the
          loudest harmonic (pitch.stray_partial_db): over 0 fails
  --vib   (always run) the 'vibrato' song holds C4 and C5 with V30,7: the mean pitch
          must stay within 3 cents of the plain note and the swing centred (the
          driver once bent only downward, 30-50 cents: Ch6 audio review P1)

Exit 1 if any pitched note within two octaves of its sample's pitch is off by
more than --tol cents (default 10) or drifts more than 4 x tol (recorded
vibrato swings about +-20 cents), has a stray partial over 0 dB, or a vibrato note
is off-centre by more than 3 cents. Unpitched instruments (drums, shaker, woodblock) are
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
from pitch import harmonic_pitch, instrument_pitch, stray_partial_db  # noqa: E402
from recorded import FUNDAMENTAL_ONLY as FUND  # noqa: E402

RATE = SR.RATE
DRIFT_FREE = {'timpani', 'marimba'}   # struck: the pitch moves as it rings; natural, not judged
RANGE = (24, 24)      # judged: notes within 2 octaves of the recording's own pitch
VIB_SKIP = {'bell', 'musicbox', 'harp', 'pizz', 'piano', 'guitar'}   # plucked/struck: songs give them no V
STRAY_DB = 0.0   # a judged note fails when an off-harmonic partial is louder than its loudest harmonic
VIB_UP = 12      # vibrato is judged up to an octave over the sample's pitch: near the +24 limit the
                 # pitch register clamps at $3FFF and the swing can't go up
RANGE_UP = {'bell': 12, 'musicbox': 12}   # inharmonic struck bars: the strike pitch blurs higher up (songs stay within +9)
UNPITCHED = {'kick', 'snare', 'hihat', 'openhat', 'shaker', 'woodblock', 'tom', 'clap', 'crash', 'noise'}
NOTE_OFS = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}


def midi_of(tok):
    o, n = tok.split()
    acc = n.count('+') - n.count('-')
    return (int(o[1:]) + 1) * 12 + NOTE_OFS[n.rstrip('+-')] + acc


def acf_pitch(seg, lo=25, hi=3000):
    seg = seg - seg.mean()
    n = len(seg)
    F = np.fft.rfft(seg, 2 * n)
    r = np.fft.irfft(np.abs(F) ** 2)[:n]
    r /= max(r[0], 1e-20)
    a, b = int(RATE / hi), int(RATE / lo)
    k = a + int(np.argmax(r[a:b]))
    return RATE / k


def onset(x, s0, span=0.6):
    """The real start of the note expected at s0: the driver's tempo is not exactly
    120 bpm, so fixed steps drift by tenths of a second over a long render. Finds the
    first 5 ms block over -50 dB after a silent one within +-span s."""
    blk = int(0.005 * RATE)
    a = max(0, s0 - int(span * RATE))
    seg = x[a:s0 + int(span * RATE)]
    n = len(seg) // blk
    if n < 3:
        return s0
    r = np.sqrt((seg[:n * blk].reshape(n, blk) ** 2).mean(1))
    cand = [i for i in range(1, n) if r[i] > 10 ** (-50 / 20) and r[i - 1] < 10 ** (-70 / 20)]
    if not cand:
        return s0
    best = min(cand, key=lambda i: abs(a + i * blk - s0))
    return a + best * blk


def onsets(x, t0, count, step):
    """Start of every note in order, each found near the previous one + step s."""
    out, cur = [], t0
    for _ in range(count):
        cur = onset(x, cur, span=min(0.6, step / 3))
        out.append(cur)
        cur += int(step * RATE)
    return out


def measure(x, t0, names, natives, notes, only=None):
    beat = 0.5                       # 120 bpm quarter
    note_len, step = 4 * beat * 0.5 * 2 * 0.5 * 2, 3 * beat   # half note = 1.0 s, step 1.5 s
    note_len = 1.0
    per = step * len(notes)
    rows = []
    ons = onsets(x, t0, len(names) * len(notes), step)
    for i, name in enumerate(names):
        if only and name not in only:
            continue
        cells = []
        for k, tok in enumerate(notes):
            m = midi_of(tok)
            f_exp = 440 * 2 ** ((m - 69) / 12)
            s0 = ons[i * len(notes) + k]
            a, b = s0 + int(0.12 * RATE), s0 + int(0.62 * RATE)
            seg = x[a:b]
            if len(seg) < 1000 or np.sqrt((seg ** 2).mean()) < 1e-4:
                cells.append(dict(note=tok, midi=m, silent=True))
                continue
            hm = 1 if name in FUND else 8
            f0, inh, jdb = instrument_pitch(name, seg, f_exp, hmax=hm)
            if f0 is None:
                cells.append(dict(note=tok, midi=m, silent=True))
                continue
            cents = 1200 * math.log2(f0 / f_exp)
            frames = []
            fl = int(0.04 * RATE)
            for j in range(a, b - fl, fl):
                g, _, _ = instrument_pitch(name, x[j:j + fl], f0, width=60, hmax=hm)
                if g:
                    frames.append(1200 * math.log2(g / f0))
            drift = (max(frames) - min(frames)) if len(frames) > 2 else 0.0
            ac = acf_pitch(seg)
            octv = abs(1200 * math.log2(ac / f0)) > 600 and abs(1200 * math.log2(ac / f0) % 1200 - 1200) > 100 \
                and abs(1200 * math.log2(ac / f0) % 1200) > 100
            stray = stray_partial_db(seg, f0)
            cells.append(dict(note=tok, midi=m, cents=cents, drift=drift, inh=inh, junk=jdb, stray=stray,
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


def render_vib(only=None):
    """The 'vibrato' song (soundbank.vibrato_song): C4 and C5 held 2 s with V30,7.
    Returns rows of per-note pitch tracks (cents vs the written note, 20 ms frames
    every 5 ms over 0.3-1.9 s)."""
    ids = SR.song_ids()
    vb = json.load(open(os.path.join(ROOT, 'build', 'audio', 'vibrato.json')))
    rom = open(os.path.join(ROOT, 'build', 'lantern.sfc'), 'rb').read()
    off = SR.title_patch_offset(rom, ids)
    step = 2.5
    secs = int(step * len(vb['notes']) * len(vb['names'])) + 6
    e = SR.render(rom, off, ids['vibrato'], secs)
    x = SR.to_array(bytes(e.audio or b'')).mean(1)
    e.close()
    nz = np.nonzero(np.abs(x) > 1e-3)[0]
    t0 = int(nz[0]) if len(nz) else 0
    rows = []
    ons = onsets(x, t0, len(vb['names']) * len(vb['notes']), step)
    for i, name in enumerate(vb['names']):
        if (only and name not in only) or name in UNPITCHED or name in DRIFT_FREE or name in VIB_SKIP:
            continue
        cells = []
        for k, tok in enumerate(vb['notes']):
            m = midi_of(tok)
            f_exp = 440 * 2 ** ((m - 69) / 12)
            s0 = ons[i * len(vb['notes']) + k]
            hm = 1 if name in FUND else 8
            fl, hop = int(0.02 * RATE), int(0.005 * RATE)
            tr = []
            for j in range(s0 + int(0.3 * RATE), s0 + int(1.9 * RATE) - fl, hop):
                g, _, _ = instrument_pitch(name, x[j:j + fl], f_exp, width=100, hmax=hm)
                if g:
                    tr.append(1200 * math.log2(g / f_exp))
            if len(tr) < 20:
                cells.append(dict(note=tok, silent=True))
                continue
            tr = np.array(tr)
            cells.append(dict(note=tok, midi=m, mean=float(tr.mean()), up=float(np.percentile(tr, 95)),
                              down=float(np.percentile(tr, 5)), off=m - (vb['native'][i] + 12)))
        rows.append(dict(name=name, cells=cells))
    return rows, vb


def vib_table(rows, base, vb, tol=3.0):
    """Fail when vibrato moves the mean pitch by more than tol cents from the same
    note without vibrato, or the middle of its swing sits more than 2 x tol off its mean
    (struck timpani and marimba are skipped: their pitch moves as they ring)."""
    nov = {(r['name'], c['note']): c.get('cents') for r in base for c in r['cells'] if not c.get('silent')}
    bad = []
    print(f'\nvibrato V{vb["depth"]},{vb["rate"]}: mean shift from the plain note, swing down/up (cents, 5th/95th pct)')
    for r in rows:
        cs = []
        for c in r['cells']:
            if c.get('silent'):
                cs.append(f'{c["note"]}: -')
                continue
            ref = nov.get((r['name'], c['note']))
            shift = c['mean'] - ref if ref is not None else c['mean']
            mid = (c['up'] + c['down']) / 2 - c['mean']
            judged = -RANGE[0] <= c['off'] <= VIB_UP
            flag = ''
            if judged and (abs(shift) > tol or abs(mid) > 2 * tol):
                flag = ' !'
                bad.append((r['name'], c['note'], shift, mid))
            cs.append(f'{c["note"].replace(" ", "")}: {shift:+5.1f} [{c["down"] - c["mean"]:+5.1f} {c["up"] - c["mean"]:+5.1f}]{flag}'
                      if judged else f'{c["note"].replace(" ", "")}: (not judged)')
        print(f'{r["name"]:10s} ' + '   '.join(cs))
    return bad


def table(rows, tol):
    bad = []
    print(f'{"inst":10s} nat  ' + ' '.join(f'{c["note"].replace(" ", ""):>6s}' for c in rows[0]['cells']) +
          '   | worst drift, inh, junk dB, stray dB')
    for r in rows:
        cs = []
        worst_d = worst_i = 0.0
        worst_j = worst_s = -99.0
        for c in r['cells']:
            if c.get('silent'):
                cs.append('     -')
                continue
            flag = ''
            judged = r['pitched'] and -RANGE[0] <= c['off'] <= RANGE_UP.get(r['name'], RANGE[1])
            if judged and (abs(c['cents']) > tol or (c['drift'] > 4 * tol and r['name'] not in DRIFT_FREE)
                           or c['stray'] > STRAY_DB):
                flag = '!'
                bad.append((r['name'], c['note'], c['cents'], c['drift']))
            if c['oct']:
                flag += 'o'
            cell = f'{c["cents"]:+.0f}{flag}' if judged or not r['pitched'] else f'({c["cents"]:+.0f})'
            cs.append(cell[:6].rjust(6))
            worst_d, worst_i, worst_j = max(worst_d, c['drift']), max(worst_i, c['inh']), max(worst_j, c['junk'])
            if judged:
                worst_s = max(worst_s, c['stray'])
        tag = '' if r['pitched'] else ' (unpitched)'
        print(f'{r["name"]:10s} {r["native"]:3d}  ' + ' '.join(cs) +
              f'   | {worst_d:5.0f} {worst_i:5.1f} {worst_j:6.1f} {worst_s:6.1f}{tag}')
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
    vrows, vb = render_vib(set(a.insts) or None)
    vbad = vib_table(vrows, rows, vb)
    print(f'{len(vbad)} vibrato notes off-centre by more than 3 cents')
    bad += vbad
    print(f'{len(bad)} pitched notes off by more than {a.tol:g} cents or drifting more than {4 * a.tol:g} '
          f'(notes in brackets are over 2 octaves from the sample\'s pitch and not judged)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
