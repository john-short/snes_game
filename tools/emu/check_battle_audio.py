#!/usr/bin/env python3
"""Audio check around a real battle: field song -> battle (with SFX) -> victory
-> the field song resuming where it stopped (audio review M7, C3).

    python3 tools/emu/check_battle_audio.py [--wav build/battle_audio.wav] [--spec build/battle_audio.png]

Starts from play_ch1's end state (the Dry Flats), walks until a fight, fights
it with playkit's policy, then stays in the field for 8 s. Prints the song
bookkeeping (spc_song, spc_song_a, spc_slot) at each stage and the music level
before and after the battle. Exit 0 if the field song came back resumed (slot A
kept the same song) and there was sound after the battle.
"""
import argparse
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'audio'))
from playkit import Play  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wav', default='build/battle_audio.wav')
    ap.add_argument('--spec', default='build/battle_audio.png')
    a = ap.parse_args()
    p = Play.from_state('build/ch1_end.state', 'build/ch1_end.rom', 'tools/emu/play_ch1.py')
    d = p.d
    marks = []

    def mark(tag):
        t = len(d.e.audio or b'') // 4 / 32000
        marks.append((tag, t))
        print(f'{t:7.2f} s  {tag:16s} spc_song {d.r8("spc_song")}  slot A {d.r8("spc_song_a")}  '
              f'slot {d.r8("spc_slot")}')

    d.e.audio = bytearray() if d.e.audio is not None else d.e.audio
    d.wait(240)
    mark('field')
    field_song = d.r8('spc_song')
    # walk out onto the flats (where play_ch2 meets its first fights) until one starts
    orig = p.battle

    class Fought(Exception):
        pass

    def battle():
        mark('battle')
        d.wait(240)                       # let the battle song and a few SFX play
        orig()
        mark('after battle')
        raise Fought()
    p.battle = battle
    try:
        for x, y in ((57, 24), (43, 36), (20, 14), (57, 24), (43, 36)):
            p.go(x, y)
        print('no fight found')
        return 1
    except Fought:
        pass
    d.wait(480)
    mark('field +8 s')
    pcm = bytes(d.e.audio or b'')
    d.e.save_wav(a.wav)
    x = np.frombuffer(pcm[:len(pcm) // 4 * 4], dtype='<i2').reshape(-1, 2).astype(np.float64) / 32768
    m = x.mean(1)

    def level(t0, t1):
        seg = m[int(t0 * 32000):int(t1 * 32000)]
        return 20 * math.log10(max(1e-9, math.sqrt((seg ** 2).mean()))) if len(seg) else -99
    tb = dict(marks)
    before = level(tb['field'] - 3, tb['field'])
    after = level(tb['after battle'] + 2, tb['field +8 s'])
    print(f'field music before the battle {before:.1f} dBFS, after {after:.1f} dBFS')
    try:
        import song_report
        song_report.spectrogram_png(x, a.spec, 'field -> battle -> field: ' +
                                    ', '.join(f'{k} {v:.1f}s' for k, v in marks), secs=len(x) // 32000 + 1)
    except Exception as ex:  # noqa: BLE001
        print('no spectrogram:', ex)
    ok = d.r8('spc_song') == field_song and d.r8('spc_song_a') == field_song and after > -40
    print('resumed' if ok else 'NOT resumed')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
