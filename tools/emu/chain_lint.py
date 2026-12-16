#!/usr/bin/env python3
"""Overlap lint over the whole chain: run a play script (play_ch1.py ... play_ch8.py) with a per-frame check of
every actor on screen while a dialogue box is up, so every scene the bot plays is linted, not only the ones a
review sampled (cutscene review r14 kept finding unsampled scenes with stacked sprites).

  python3 tools/emu/chain_lint.py tools/emu/play_ch3.py [OUTDIR]

Reports OVERLAP: two visible actors that both stood still 8+ frames less than 16 px apart across and less than
24 px up/down (one drawn over the other: Mira a tile straight above Teo reads as standing on his head, review
r14). TALK OVERLAP: the same, where Mira already stood there before the box opened (she walked up and talked):
staging only matters if the scene goes on there with others. Each finding names the map, the script running (nearest event-script label at
scr_ptr) and the two sheets, once per (map, script, pair of sheets); OUTDIR gets a screenshot of its first frame.
Findings go to stdout as `LINT ...` lines after the play script's own output; the exit code is the play
script's.
"""
import json
import os
import re
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import emu  # noqa: E402


def consts(path, prefix):
    out = {}
    for ln in open(os.path.join(ROOT, path)):
        m = re.match(r'\s*' + prefix + r'(\w+)\s*=\s*\$?([0-9A-Fa-f]+)', ln)
        if m:
            v = m.group(2)
            out[int(v, 16) if '$' in ln.split('=')[1] else int(v)] = m.group(1)
    return out


def main():
    script = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    if out:
        os.makedirs(out, exist_ok=True)
    sym = {k: v for k, v in json.load(open(os.path.join(ROOT, 'build', 'lantern.sym'))).items()}
    ws = {k: v & 0x1FFFF for k, v in sym.items()}
    maps = consts('build/maps/map_ids.inc', 'MAP_')
    spr = consts('build/gfx/sprites.asm', 'SPR_')
    labels = sorted((v, k) for k, v in sym.items() if k.startswith('Scr_'))
    found = {}
    state = {'moved': {}}

    def r16(w, name, off=0):
        a = ws[name] + off
        return w[a] | (w[a + 1] << 8)

    def script_at(w):
        p = r16(w, 'scr_ptr') | (w[ws['scr_ptr'] + 2] << 16)
        best = '?'
        for v, k in labels:
            if v > p:
                break
            best = k
        return best[4:]

    def hook(e):
        w = e.wram
        f = e.frames_run
        mv = state['moved']
        if not (r16(w, 'field_mode') & 0xFF):
            mv.clear()
            return
        cx, cy = r16(w, 'cam_x'), r16(w, 'cam_y')
        vis = []
        for i in range(16):
            fl = r16(w, 'actor_flags', i * 2)
            if fl & 3 != 3:
                mv.pop(i, None)
                continue
            x, y = r16(w, 'actor_x', i * 2), r16(w, 'actor_y', i * 2)
            px, py, since = mv.get(i, (x, y, f))
            if (px, py) != (x, y):
                since = f
            mv[i] = (x, y, since)
            if f - since < 8 or not (-16 < x - cx < 256 and -16 < y - cy < 224):
                continue
            vis.append((i, x, y, r16(w, 'actor_gfx', i * 2)))
        if not (r16(w, 'text_open') & 0xFF):
            state['talk'] = {(x1, y1, x2, y2) for (i1, x1, y1, g1) in vis[:1] if i1 == 0
                             for (i2, x2, y2, g2) in vis[1:]}
        if r16(w, 'text_open') & 0xFF:
            state['tf'] = state.get('tf', 0) + 1
            state['mx'] = max(state.get('mx', 0), len(vis))
        if not (r16(w, 'text_open') & 0xFF) or len(vis) < 2:
            return
        for j in range(len(vis)):
            for k in range(j + 1, len(vis)):
                (i1, x1, y1, g1), (i2, x2, y2, g2) = vis[j], vis[k]
                if abs(x1 - x2) < 16 and abs(y1 - y2) < 24:
                    m = maps.get(r16(w, 'map_id'), '?').lower()
                    sc = script_at(w)
                    names = tuple(sorted((spr.get(g1, '?'), spr.get(g2, '?'))))
                    key = (m, sc, names)
                    if key in found:
                        continue
                    talk = i1 == 0 and (x1, y1, x2, y2) in state.get('talk', ())
                    found[key] = (f, i1, i2, x1 // 16, y1 // 16, x2 // 16, y2 // 16, talk)
                    if out:
                        e.screenshot(os.path.join(out, f'{m}_{sc}_{f}.png'), 2)

    real_run = emu.Emulator.run

    def run(self, frames=1, buttons=None):
        if buttons is not None:
            self.set_buttons(*buttons)
        for _ in range(frames):
            real_run(self, 1)
            hook(self)

    emu.Emulator.run = run
    rc = 0
    sys.argv = [script] + sys.argv[3:]
    try:
        runpy.run_path(script, run_name='__main__')
    except SystemExit as ex:
        rc = ex.code if isinstance(ex.code, int) else (0 if ex.code is None else 1)
    for (m, sc, names), (f, i1, i2, x1, y1, x2, y2, talk) in sorted(found.items(), key=lambda t: t[1][0]):
        print(f'LINT {"TALK " if talk else ""}OVERLAP f{f} {m} {sc}: actor {i1} ({x1},{y1}) / actor {i2} ({x2},{y2})'
              f' [{names[0]} {names[1]}]')
    print(f'LINT {len(found)} finding(s) ({state.get("tf", 0)} frames with a box up, up to {state.get("mx", 0)} actors still)')
    sys.exit(rc)


if __name__ == '__main__':
    main()
