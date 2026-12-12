#!/usr/bin/env python3
"""Reachability check for every map: from where the player lands, can they
walk to every warp and trigger, and stand next to every chest, sign and NPC?

A chest counts as reachable only from an adjacent walkable cell; a sign or
NPC also across one cell (shopkeepers behind counters, signs on walls). Run by tools/build.py after mapc;
exits non-zero listing what is cut off.

Maps can opt out of single points with  '# reach: skip x y'  comments, and
mark cells that a puzzle opens up (drained water...) with '# reach: open x y'.
"""
import glob
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'emu'))
import mapc  # noqa: E402
from nav import Nav  # noqa: E402

N4 = ((0, 1), (0, -1), (1, 0), (-1, 0))


def load(name):
    return mapc.parse(os.path.join(ROOT, 'assets', 'maps', f'{name}.map'))


def main():
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, 'assets', 'maps', '*.map')))
    nav = Nav(None)
    srcs = {n: load(n) for n in names}
    # landing cells per map
    lands = {n: [] for n in names}
    for n, s in srcs.items():
        for w in s.get('warps', []):
            t = w.split()
            dst = t[2].lower()
            if dst in lands:
                lands[dst].append((int(t[3]), int(t[4]), n))
    start = os.environ.get('LS_START', 'prologue,7,7,0').split(',')
    lands.setdefault(start[0], []).append((int(start[1]), int(start[2]), 'start'))
    bad = []
    for n in names:
        s = srcs[n]
        skip = set()
        opened = set()
        for line in open(os.path.join(ROOT, 'assets', 'maps', f'{n}.map')):
            if line.startswith('# reach: open'):          # cells a puzzle makes walkable
                x, y = line.split()[3:5]
                opened.add((int(x), int(y)))
            if line.startswith('# reach: skip'):
                x, y = line.split()[3:5]
                skip.add((int(x), int(y)))
        if not lands[n]:
            continue
        g = [row[:] for row in nav.grid(n)]
        for (ox, oy) in opened:
            g[oy][ox] = False
        h, w = len(g), len(g[0])
        objs = []
        for key in ('chests', 'signs', 'npcs'):
            for e in s.get(key, []):
                t = e.split()
                x, y = int(t[0]), int(t[1])
                objs.append((key, x, y))
                if key == 'chests':                 # NPCs move or step aside
                    g[y][x] = True
        counters = set()
        try:
            import json
            ts = s['tileset'][0]
            tsd = json.load(open(os.path.join(ROOT, 'build', 'gfx', f'ts_{ts}.json')))
        except Exception:
            tsd = None
        lx, ly, frm = lands[n][0]
        seen = {(lx, ly)}
        q = deque([(lx, ly)])
        while q:
            x, y = q.popleft()
            for dx, dy in N4:
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and not g[ny][nx]:
                    seen.add((nx, ny))
                    q.append((nx, ny))
        # warps are stepped on (their cell may be a door); triggers too
        for key in ('warps', 'triggers'):
            for e in s.get(key, []):
                t = e.split()
                x, y = int(t[0]), int(t[1])
                if (x, y) in skip:
                    continue
                if (x, y) not in seen and not any((x + dx, y + dy) in seen for dx, dy in N4):
                    bad.append(f'{n}: {key[:-1]} at ({x},{y}) unreachable from ({lx},{ly}) [from {frm}]')
        for key, x, y in objs:
            if (x, y) in skip:
                continue
            far = 1 if key == 'chests' else 2      # chests can't be opened across a wall
            ok = any((x + dx, y + dy) in seen or (far == 2 and (x + 2 * dx, y + 2 * dy) in seen)
                     for dx, dy in N4)
            if not ok:
                bad.append(f'{n}: {key[:-1]} at ({x},{y}) unreachable from ({lx},{ly}) [from {frm}]')
    for b in bad:
        print('reach:', b)
    print(f'reach: {len(names)} maps checked, {len(bad)} problems')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
