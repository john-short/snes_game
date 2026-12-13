#!/usr/bin/env python3
"""Add an ambience bed to a song: a channel of shaped noise under the music
(audio review r3: the field had no sense of place between the notes).

    python3 tools/audio/ambience.py SONG CH KIND [VOL]

KIND is surf (slow swells of low hiss, a wave every two bars), wind (long,
uneven gusts of thin hiss) or fire (sparse crackles: a hi-hat sample at random pitches; noise
clicks). The channel is appended
as `#ch CH` with intro rests and a loop exactly as long as the song's, so the
channels stay in step; edit it by hand afterwards if needed. The noise
generator's clock is global: a bed and a noise SFX share it for a moment.
SFX may borrow the bed's voice (list it in #sfxvoices, never a melody)."""
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mml  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
SIZES = [(192, '1'), (144, '2.'), (96, '2'), (72, '4.'), (48, '4'), (36, '8.'), (24, '8'),
         (18, '16.'), (12, '16'), (6, '32')]


def lengths(ticks):
    out = []
    for t, s in SIZES:
        while ticks >= t:
            out.append(s)
            ticks -= t
    if ticks:
        raise SystemExit(f'cannot write {ticks} ticks')
    return out


def held(ticks, first='c'):
    """One note of `ticks`, written as a note and ties."""
    ls = lengths(ticks)
    return ' '.join([first + ls[0]] + ['^' + x for x in ls[1:]])


def rest(ticks):
    return ' '.join('r' + x for x in lengths(ticks)) if ticks else ''


def song_times(text):
    meta, chans = mml.parse_song(text, [], 'song')
    ch = min(chans)
    tr = mml.Track(chans[ch], [], 'probe')
    tr.inst = mml._AnyInst()
    tr.compile()
    return tr.time_at_loop, tr.time - tr.time_at_loop


def surf(loop, vol, rng):
    """A wave per 2 x 192 ticks: rise, crest, long fall."""
    out, t = [], 0
    while t < loop:
        n = min(384, loop - t)
        rise = max(6, n * 3 // 8 // 6 * 6)
        fall = n - rise
        top = vol + rng.randint(-4, 4)
        part = f'w{top},{min(255, rise)} ' + held(rise)
        if fall:
            part += f' w{max(2, vol // 6)},{min(255, fall)} ' + ' '.join('^' + x for x in lengths(fall))
        out.append(part)
        t += n
    return f'@square q8 v{max(2, vol // 6)} n26 l4 E1', out


def wind(loop, vol, rng):
    out, t = [], 0
    while t < loop:
        n = min(rng.choice((288, 384, 480)), loop - t)
        n -= n % 6
        rise = n // 2 // 6 * 6
        top = max(4, vol + rng.randint(-8, 4))
        part = f'w{top},{min(255, rise)} ' + held(rise)
        if n - rise:
            part += f' w{max(2, vol // 4)},{min(255, n - rise)} ' + ' '.join('^' + x for x in lengths(n - rise))
        out.append(part)
        t += n
    return f'@square q8 v{max(2, vol // 4)} n28 l4 E1', out


def fire(loop, vol, rng):
    out, t = [], 0
    while t < loop:
        gap = min(rng.choice((24, 36, 48, 72, 96, 120)), loop - t)
        if gap >= 12 and rng.random() < 0.8:
            out.append(f'v{max(2, vol + rng.randint(-6, 6))} {rng.choice("cdefgab")}32 ' + rest(gap - 6))
        else:
            out.append(rest(gap))
        t += gap
    return f'@hihat v{vol} o5 l32 E1', out


def main():
    song, ch, kind = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    vol = int(sys.argv[4]) if len(sys.argv) > 4 else {'surf': 22, 'wind': 22, 'fire': 30}[kind]
    path = os.path.join(ROOT, 'assets', 'audio', 'songs', song + '.mml')
    text = open(path).read()
    if re.search(rf'(?m)^#ch {ch}\b', text):
        raise SystemExit(f'{song}: channel {ch} already exists')
    intro, loop = song_times(text)
    rng = random.Random(f'{song}{ch}{kind}')
    head, body = {'surf': surf, 'wind': wind, 'fire': fire}[kind](loop, vol, rng)
    lines = [f'#ch {ch}', f'; ambience bed: {kind} (tools/audio/ambience.py)', head]
    if intro:
        lines.append(rest(intro))
    lines.append('L')
    row = []
    for part in body:
        row.append(part)
        if len(' '.join(row)) > 90:
            lines.append(' '.join(row))
            row = []
    if row:
        lines.append(' '.join(row))
    open(path, 'w').write(text.rstrip('\n') + '\n' + '\n'.join(lines) + '\n')
    print(f'{song}: #ch {ch} {kind}, intro {intro} + loop {loop} ticks')


if __name__ == '__main__':
    main()
