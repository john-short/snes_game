#!/usr/bin/env python3
"""Screenshots of dialogue portraits while a playthrough script runs.

    python3 tools/emu/face_shots.py play_ch2.py [play_ch3.py ...]

Wraps Emulator.run: whenever a face is on show (WRAM face_cur != 0) and its
page has had 40 frames to type out, saves build/face_shots/<face>_<n>.png
(up to FACE_SHOTS_MAX per face, default 3, at least 240 frames apart), then
runs each named script as __main__ in order. Exit code is the last script's.
"""

import json
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)

import emu  # noqa: E402

OUT = os.path.join(ROOT, 'build', 'face_shots')
MAX = int(os.environ.get('FACE_SHOTS_MAX', '3'))
sym = json.load(open(os.path.join(ROOT, 'build', 'lantern.sym')))
FACE_CUR = sym['face_cur']
names = {}
for line in open(os.path.join(ROOT, 'build', 'gfx', 'faces.inc')):
    if line.startswith('FACE_') and '=' in line and not line.startswith(('FACE_COUNT', 'FACE_REC')):
        k, v = line.split('=')
        names[int(v)] = k.strip()[5:].lower()

_orig = emu.Emulator.run
state = {'cur': 0, 'since': 0, 'count': {}, 'last': {}}


def run(self, frames=1, buttons=None):
    for _ in range(frames):
        _orig(self, 1, buttons)
        buttons = None
        w = self.wram
        cur = w[FACE_CUR] | (w[FACE_CUR + 1] << 8)
        if cur != state['cur']:
            state['cur'], state['since'] = cur, 0
            continue
        state['since'] += 1
        if cur and state['since'] == 40:
            name = names.get(cur - 1, str(cur - 1))
            n = state['count'].get(name, 0)
            if n < MAX and self.frames_run - state['last'].get(name, -10 ** 9) > 240:
                os.makedirs(OUT, exist_ok=True)
                self.screenshot(os.path.join(OUT, f'{name}_{n}.png'), 2)
                state['count'][name] = n + 1
                state['last'][name] = self.frames_run


emu.Emulator.run = run
rc = 0
for script in sys.argv[1:]:
    sys.argv = [script]
    try:
        runpy.run_path(os.path.join(HERE, script), run_name='__main__')
    except SystemExit as e:
        rc = e.code or 0
print('face shots:', state['count'])
sys.exit(rc)
