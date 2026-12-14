#!/usr/bin/env python3
"""Look at a cutscene without playing up to it: boot the ROM, put the party,
flags and position in place, run one event script and record it.

  python3 tools/emu/stage_test.py OUTDIR MAP X Y SCRIPT [options]
    --flags A,B,...     event flags to set first (names as in the .evt files)
    --clear A,B,...     flags to clear
    --party mira,osk    party (default mira,osk,pell,tamsin)
    --dir down          facing on arrival
    --every N           keep every Nth frame (default 6; frames that equal the last kept are dropped)
    --max N             stop after N frames (default 6000)
    --text N            frames between A presses while a text box is open (default 40)
    --scale S           screenshot scale (default 1)
It uses the FieldMain test hook `dbg_script` (stage RAM, field/stage.asm docs).
Writes OUTDIR/fNNNNN.png and prints a line per kept frame with the script's state.
Exit 0 when the script ran to its end.
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
os.chdir(ROOT)
from drive import Driver  # noqa: E402

DIRS = {'down': 0, 'up': 1, 'left': 2, 'right': 3}


def consts(path, prefix):
    out = {}
    for line in open(path):
        m = re.match(r'^(' + prefix + r'\w+) = (\d+)', line)
        if m:
            out[m.group(1)] = int(m.group(2))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('map'); ap.add_argument('x', type=int); ap.add_argument('y', type=int)
    ap.add_argument('script')
    ap.add_argument('--flags', default=''); ap.add_argument('--clear', default='')
    ap.add_argument('--party', default='mira,osk,pell,tamsin')
    ap.add_argument('--dir', default='up')
    ap.add_argument('--every', type=int, default=6); ap.add_argument('--max', type=int, default=6000)
    ap.add_argument('--text', type=int, default=40); ap.add_argument('--scale', type=int, default=1)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sc = consts('build/scripts/scripts.asm', '(?:SCR_|F_)')
    maps = consts('build/maps/map_ids.inc', 'MAP_')
    d = Driver()
    sym = d.sym
    w = d.e.wram

    def poke16(name, v, off=0):
        addr = sym[name] + off
        w[addr] = v & 0xFF
        w[addr + 1] = (v >> 8) & 0xFF

    # title -> new game -> the prologue
    d.wait(200); d.tap('start', after=30); d.tap('a', after=60); d.wait(120)
    for _ in range(40):
        if not (d.r16('field_mode') & 0xFF):
            break
        d.tap('a', after=20)
    d.wait(30)
    members = {'mira': 0, 'osk': 1, 'pell': 2, 'tamsin': 3}
    party = [members[p] for p in a.party.split(',') if p] + [0xFF] * 4
    for i in range(4):
        w[sym['party'] + i] = party[i]
    for f in [x for x in a.flags.split(',') if x]:
        n = sc['F_' + f]
        w[sym['flags'] + (n >> 3)] |= 1 << (n & 7)
    for f in [x for x in a.clear.split(',') if x]:
        n = sc['F_' + f]
        w[sym['flags'] + (n >> 3)] &= ~(1 << (n & 7)) & 0xFF
    poke16('warp_map', maps['MAP_' + a.map.upper()])
    poke16('warp_x', a.x); poke16('warp_y', a.y); poke16('warp_dir', DIRS[a.dir])
    poke16('warp_pending', 1)
    d.wait(90)
    for _ in range(40):                      # an init script on arrival: read through it
        if not (d.r16('field_mode') & 0xFF):
            break
        d.tap('a', after=20)
    d.wait(20)
    poke16('dbg_script', sc['SCR_' + a.script] + 1)
    last = None
    kept = 0
    started = False
    since_a = 0
    for f in range(a.max):
        mode = d.r16('field_mode') & 0xFF
        if mode:
            started = True
        elif started:
            print(f'script ended at frame {f}')
            d.e.screenshot(os.path.join(a.out, f'f{f:05d}.png'), a.scale)
            return 0
        if d.r16('text_open') & 0xFF:
            since_a += 1
            if since_a >= a.text:
                d.e.set_buttons('a'); d.e.run(2); d.e.set_buttons(); since_a = 0
                continue
        else:
            since_a = 0
        d.e.set_buttons(); d.e.run(1)
        if f % a.every == 0:
            img = d.e.image()
            h = hashlib.md5(img.tobytes()).hexdigest()
            if h != last:
                last = h
                img.resize((img.width * a.scale, img.height * a.scale), 0).save(os.path.join(a.out, f'f{f:05d}.png'))
                kept += 1
    print('script did not end')
    return 1


if __name__ == '__main__':
    sys.exit(main())
