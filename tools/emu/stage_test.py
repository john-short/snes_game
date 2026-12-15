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
    --after A,B,...     flags to clear after the arrival (the map's init has run), before the script
    --lint              report sprites that overlap while a text box is up (see below)
The lint looks at every frame of the scene, at actors that have stood still for 8+ frames and are on screen,
and reports OVERLAP (under 16 px apart across and 24 px up/down: one hides the other) and TOUCH (side by side
with no gap, or one a tile straight below another); --strict also counts diagonal neighbours. With --lint, exit 3 when any pair overlaps.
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
    ap.add_argument('--flags', default=''); ap.add_argument('--clear', default=''); ap.add_argument('--after', default='')
    ap.add_argument('--lint', action='store_true'); ap.add_argument('--strict', action='store_true')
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
    for f in [x for x in a.after.split(',') if x]:
        n = sc['F_' + f]
        w[sym['flags'] + (n >> 3)] &= ~(1 << (n & 7)) & 0xFF
    poke16('dbg_script', sc['SCR_' + a.script] + 1)
    spr = {v: k for k, v in consts('build/gfx/sprites.asm', 'SPR_').items()}
    overlaps = {}
    moved = {}                               # actor -> (x, y, frame its position last changed)

    def lint(frame):
        """Every frame of the scene (not only with a box up): actors that have stood still for 8+ frames.
        OVERLAP: one hides the other (under 16 px apart across and 24 up/down). TOUCH: no gap between them
        (side by side 16 px apart on one row, or one a tile straight below the other): reviewers read both
        as a clump."""
        cx, cy = d.r16('cam_x'), d.r16('cam_y')
        vis = []
        for i in range(16):
            fl = d.r16('actor_flags', i * 2)
            if fl & 3 != 3:
                moved.pop(i, None)
                continue
            x, y = d.r16('actor_x', i * 2), d.r16('actor_y', i * 2)
            px, py, since = moved.get(i, (None, None, frame))
            if (px, py) != (x, y):
                moved[i] = (x, y, frame)
                continue
            if frame - since < 8:
                continue                     # walking, or just arrived: not a formation yet
            if -16 < x - cx < 256 and -16 < y - cy < 224:
                vis.append((i, x, y, spr.get(d.r16('actor_gfx', i * 2), '?')))
        for j in range(len(vis)):
            for k in range(j + 1, len(vis)):
                (i1, x1, y1, g1), (i2, x2, y2, g2) = vis[j], vis[k]
                dx, dy = abs(x1 - x2), abs(y1 - y2)
                if dx < 16 and dy < 24:
                    kind = 'OVERLAP'
                elif (dx <= 16 and dy < 8) or (dx < 8 and dy <= 16) or (dx <= 16 and dy <= 16 and a.strict):
                    kind = 'TOUCH'
                else:
                    continue
                key = (i1, i2, kind)
                if key not in overlaps and (i1, i2, 'OVERLAP') not in overlaps:
                    overlaps[key] = (frame, g1, x1, y1, g2, x2, y2)

    def report():
        if not a.lint:
            return 0
        for (i1, i2, kind), (fr, g1, x1, y1, g2, x2, y2) in sorted(overlaps.items(), key=lambda kv: kv[1]):
            print(f'{kind} (first at f{fr:05d}): actor {i1} {g1} ({x1 // 16},{y1 // 16}+{x1 % 16},{y1 % 16})'
                  f' and actor {i2} {g2} ({x2 // 16},{y2 // 16}+{x2 % 16},{y2 % 16})')
        print(f'lint: {len(overlaps)} pair(s) of actors too close')
        return 3 if overlaps else 0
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
            return report()
        if a.lint and started:
            lint(f)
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
    report()
    return 1


if __name__ == '__main__':
    sys.exit(main())
