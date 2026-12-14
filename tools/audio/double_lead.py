#!/usr/bin/env python3
"""Add a doubling channel to a song: a copy of channel SRC played by another
instrument (audio review r3 M1: the recorded leads are dark; a solo fiddle
doubling the tune adds the 3 kHz+ band without rewriting the arrangement).

    python3 tools/audio/double_lead.py SONG SRC DST INST VOLSCALE PAN [TRANSPOSE]

Volumes (v and w targets) in the copy are scaled by VOLSCALE; the copy gets its
own pan and an optional transpose (semitones). The new channel is appended with
a comment saying what it doubles, so it can be edited by hand afterwards."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    song, src, dst, inst, scale, pan = sys.argv[1:7]
    tr = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    path = os.path.join(ROOT, 'assets', 'audio', 'songs', song + '.mml')
    text = open(path).read()
    if re.search(rf'(?m)^#ch {dst}\b', text):
        raise SystemExit(f'{song}: channel {dst} already exists')
    m = re.search(rf'(?ms)^#ch {src}\n(.*?)(?=^#ch |\Z)', text)
    body = m.group(1)
    scale = float(scale)
    body = re.sub(r'@\w+', '@' + inst, body, count=1)
    body = re.sub(r'(?<![\w])v(\d+)', lambda g: f'v{max(1, min(127, round(int(g.group(1)) * scale)))}', body)
    body = re.sub(r'(?<![\w])w(\d+),', lambda g: f'w{max(1, min(127, round(int(g.group(1)) * scale)))},', body)
    body = re.sub(r'(?<![\w])p\d+', f'p{pan}', body, count=1)
    body = re.sub(r'(?<![\w])V\d+,\d+(,\d+)?', 'V24,7,40', body)
    if tr:      # on the instrument line (the body may open with a comment)
        body = re.sub(r'(?m)^(@\w+[^\n]*)', lambda g: g.group(1) + f' k{tr}', body, count=1)
    first, rest = body.split('\n', 1)
    if not text.endswith('\n'):
        text += '\n'
    text += f'#ch {dst}\n; {inst} doubling ch{src}' + (f' {tr:+d} semitones' if tr else '') + \
        ' for the bright band (r3 M1)\n' + first + '\n' + rest
    open(path, 'w').write(text)
    print(f'{song}: ch{dst} = {inst} x{scale} doubling ch{src}')


if __name__ == '__main__':
    main()
