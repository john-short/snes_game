#!/usr/bin/env python3
"""Analyse a playtest recording from the browser bench (docs/PLAYTEST.md).

Input: the session's documents as db_list/db_get save them with as_file (JSON lines with id + data), or one
combined JSON {"session": {...}, "chunks": [...]}. Pass every file; the tool sorts sessions and chunks out.

    python3 tools/playtest/analyse.py SID FILE... [--out DIR] [--replay] [--every 30] [--idle 5]

Writes DIR/report.md (default /mnt/project-files/playtest/recordings/SID/):
  - summary: real time, frames, pauses, buttons used, input device
  - route: every map visit with its real time and the tiles walked, plus route_<map>.png over build/maps_png
  - idle spots: no button held for --idle seconds or more (where, what was on screen when replayed)
  - repeated no-effect presses: A pressed in free roam that started nothing (field_mode stayed 0), by tile+facing
  - wall pushes: a direction held 20+ frames while the player did not move
  - flags set, in order (F_* names)
With --replay the inputs are run in the headless snes9x (tools/emu/emu.py, the same core as the bench) from the
scenario's ROM + state; WRAM CRCs recorded in the browser are checked (a mismatch = desync, reported), and
screenshots are saved at every map change, every idle spot, every no-effect press cluster and every --every s.
"""
import argparse, json, os, sys, zlib
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'emu'))
PT = '/mnt/project-files/playtest'
BTN = ['B', 'Y', 'Select', 'Start', 'Up', 'Down', 'Left', 'Right', 'A', 'X', 'L', 'R']
DIRS = {4: 'up', 5: 'down', 6: 'left', 7: 'right'}
FACING = {0: 'down', 1: 'up', 2: 'left', 3: 'right'}
FPS = 60.0988


def load(sid, files):
    session, chunks = None, {}
    for path in files:
        txt = open(path).read().strip()
        objs = []
        if txt.startswith('{') and '\n' not in txt:
            o = json.loads(txt)
            objs = [o]
        else:
            objs = [json.loads(l) for l in txt.splitlines() if l.strip()]
        for o in objs:
            if 'session' in o and 'chunks' in o:       # combined file
                session = o['session']
                for c in o['chunks']:
                    chunks[c['n']] = c
                continue
            d = o.get('data', o)
            if d.get('sid') == sid or o.get('id') == sid:
                session = d
            elif 'inputs' in d and 'n' in d:
                chunks[d['n']] = d
    if session is None:
        sys.exit(f'no session document for {sid} in the files given')
    cs = [chunks[k] for k in sorted(chunks)]
    missing = [k for k in range(cs[-1]['n'] + 1) if k not in chunks] if cs else []
    return session, cs, missing


def mask_str(m):
    return '+'.join(BTN[i] for i in range(12) if m >> i & 1) or '-'


class Rec:
    def __init__(self, session, chunks):
        self.s = session
        self.inputs, self.state, self.flags, self.sync, self.wall, self.events, self.shots = [], [], [], [], [], [], []
        for c in chunks:
            for k in ('inputs', 'state', 'flags', 'sync', 'wall', 'events', 'shots'):
                getattr(self, k).extend(c.get(k, []))
        self.frames = max([c.get('to', 0) for c in chunks] + [session.get('frames', 0)])
        self.names = [w['name'] for w in session.get('watch', [])]
        self.wall.sort()

    def mask_at(self):
        """per-frame mask list"""
        out = [0] * self.frames
        cur, i = 0, 0
        ins = sorted(self.inputs)
        for f in range(self.frames):
            while i < len(ins) and ins[i][0] <= f:
                cur = ins[i][1]; i += 1
            out[f] = cur
        return out

    def t(self, frame):
        """real seconds since start at this frame (from the wall clock samples)"""
        w = self.wall
        if not w:
            return frame / FPS
        lo = None
        for fr, ms in w:
            if fr > frame:
                if lo is None:
                    return ms / 1000
                f0, m0 = lo
                return (m0 + (ms - m0) * (frame - f0) / max(1, fr - f0)) / 1000
            lo = (fr, ms)
        f0, m0 = lo
        return m0 / 1000 + (frame - f0) / FPS

    def state_at(self, frame):
        """latest watch sample at or before frame, as a dict"""
        best = None
        for row in self.state:
            if row[0] <= frame:
                best = row
            else:
                break
        return dict(zip(['frame'] + self.names, best)) if best else {}


def fmt_t(s):
    return f'{int(s // 60)}:{s % 60:04.1f}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sid')
    ap.add_argument('files', nargs='+')
    ap.add_argument('--out')
    ap.add_argument('--replay', action='store_true')
    ap.add_argument('--every', type=float, default=30, help='replay screenshot interval, real seconds')
    ap.add_argument('--idle', type=float, default=5, help='idle threshold, seconds')
    ap.add_argument('--scenario-dir', help='folder with lantern.sfc/.sym/start.state (default from the session)')
    a = ap.parse_args()

    session, chunks, missing = load(a.sid, a.files)
    r = Rec(session, chunks)
    out = a.out or os.path.join(PT, 'recordings', a.sid)
    os.makedirs(out, exist_ok=True)
    scen = session.get('scenario', '')
    sdir = a.scenario_dir or os.path.join(PT, 'scenarios', scen)
    sym = {}
    if os.path.exists(os.path.join(sdir, 'lantern.sym')):
        sym = json.load(open(os.path.join(sdir, 'lantern.sym')))
    map_names = {v: k[4:].lower() for k, v in sym.items() if k.startswith('MAP_') and isinstance(v, int) and v < 256}
    flag_names = {v: k for k, v in sym.items() if k.startswith('F_') and isinstance(v, int) and v < 1024}
    mname = lambda m: map_names.get(m, f'map{m}')

    masks = r.mask_at()
    L = []
    P = L.append
    P(f'# Playtest {a.sid}\n')
    P(f'- scenario `{scen}`, ROM `{str(session.get("rom_sha256"))[:12]}`, state `{str(session.get("state_sha256"))[:12]}`, '
      f'bench {session.get("bench")}, core {session.get("core")}')
    P(f'- started {session.get("started")}, ended={session.get("ended")}, {r.frames} frames = '
      f'{fmt_t(r.frames / FPS)} game time, {fmt_t(r.t(r.frames))} real time')
    P(f'- browser: {session.get("ua")} screen {session.get("screen")}')
    if missing:
        P(f'- **missing chunks {missing}**: inputs after the first gap are unreliable')
    if session.get('rom_expected') and session.get('rom_expected') != session.get('rom_sha256'):
        P('- **ROM hash differs from the scenario\'s**')
    src = [e[3] for e in r.events if e[2] == 'source']
    pads = [e[3] for e in r.events if e[2] in ('pad', 'padconnect')]
    P(f'- input: {", ".join(sorted(set(src))) or "none"}{"; pads: " + ", ".join(sorted(set(pads))) if pads else ""}')
    press = Counter()
    prev = 0
    for m in masks:
        for i in range(12):
            if m >> i & 1 and not prev >> i & 1:
                press[BTN[i]] += 1
        prev = m
    P('- presses: ' + ', '.join(f'{k} {v}' for k, v in press.most_common()))
    ev = [e for e in r.events if e[2] not in ('source', 'pad')]
    if ev:
        P('- events: ' + '; '.join(f'{fmt_t(e[1] / 1000)} {e[2]}{" " + json.dumps(e[3]) if e[3] is not None else ""}' for e in ev))
    if session.get('comment'):
        P('\n## Their note\n')
        P('> ' + session['comment'].replace('\n', '\n> '))

    # ---- route ----
    P('\n## Route\n')
    P('| real time | game time | map | tiles visited | time there |')
    P('|---|---|---|---|---|')
    visits = []
    for row in r.state:
        d = dict(zip(['frame'] + r.names, row))
        m = d.get('map_id')
        if not visits or visits[-1]['map'] != m:
            visits.append({'map': m, 'start': d['frame'], 'tiles': []})
        tile = (d.get('actor_tx'), d.get('actor_ty'))
        if not visits[-1]['tiles'] or visits[-1]['tiles'][-1] != tile:
            visits[-1]['tiles'].append(tile)
    for i, v in enumerate(visits):
        end = visits[i + 1]['start'] if i + 1 < len(visits) else r.frames
        v['end'] = end
        P(f'| {fmt_t(r.t(v["start"]))} | {fmt_t(v["start"] / FPS)} | {mname(v["map"])} | {len(set(v["tiles"]))} | '
          f'{fmt_t(r.t(end) - r.t(v["start"]))} |')

    # ---- idle spots ----
    P(f'\n## Idle spots (no button for {a.idle:g} s or more)\n')
    idle = []
    f = 0
    while f < r.frames:
        if masks[f] == 0:
            g = f
            while g < r.frames and masks[g] == 0:
                g += 1
            dur = r.t(g) - r.t(f)
            if dur >= a.idle:
                idle.append((f, g, dur))
            f = g
        else:
            f += 1
    for f, g, dur in idle:
        st = r.state_at(f)
        mode = 'event/text' if st.get('field_mode') else 'free roam'
        P(f'- {fmt_t(r.t(f))} for {dur:.1f} s: {mname(st.get("map_id"))} ({st.get("actor_tx")},{st.get("actor_ty")}) '
          f'facing {FACING.get(st.get("actor_dir"), "?")}, {mode}; '
          f'next input {mask_str(masks[g]) if g < r.frames else "(end)"}')
    if not idle:
        P('- none')

    # ---- no-effect A presses / wall pushes (need watch samples) ----
    P('\n## A pressed in free roam with no effect\n')
    noeff = defaultdict(list)
    prev = 0
    for f, m in enumerate(masks):
        if m & 0x100 and not prev & 0x100:
            st = r.state_at(f)
            if st and not st.get('field_mode'):
                later = r.state_at(min(r.frames - 1, f + 40))
                if not later.get('field_mode') and later.get('map_id') == st.get('map_id'):
                    noeff[(st.get('map_id'), st.get('actor_tx'), st.get('actor_ty'), st.get('actor_dir'))].append(f)
        prev = m
    rows = sorted(noeff.items(), key=lambda kv: -len(kv[1]))
    for (mp, x, y, d), fs in rows[:40]:
        P(f'- {mname(mp)} ({x},{y}) facing {FACING.get(d, d)}: {len(fs)}x at ' + ', '.join(fmt_t(r.t(f)) for f in fs[:8]))
    if not rows:
        P('- none')

    P('\n## Wall pushes (direction held 20+ frames without moving, free roam)\n')
    pushes = []
    f = 0
    while f < r.frames:
        dirs = masks[f] & 0xF0
        if dirs:
            g = f
            while g < r.frames and masks[g] & 0xF0 == dirs:
                g += 1
            if g - f >= 20:
                s0, s1 = r.state_at(f + 2), r.state_at(g - 1)
                if s0 and not s0.get('field_mode') and not s1.get('field_mode') and \
                        (s0.get('actor_tx'), s0.get('actor_ty'), s0.get('map_id')) == (s1.get('actor_tx'), s1.get('actor_ty'), s1.get('map_id')):
                    pushes.append((f, g, s0, dirs))
            f = g
        else:
            f += 1
    pc = Counter((s['map_id'], s['actor_tx'], s['actor_ty'], DIRS.get((d & -d).bit_length() - 1, '?')) for f, g, s, d in pushes)
    for (mp, x, y, d), n in pc.most_common(30):
        P(f'- {mname(mp)} ({x},{y}) pushing {d}: {n}x')
    if not pushes:
        P('- none')

    # ---- flags ----
    P('\n## Flags set\n')
    fprev = defaultdict(int)   # the bench logs a flag byte when it changes, against flags0 (sampled at frame 0)
    f0 = next((c.get('flags0') for c in chunks if c.get('flags0')), None)
    if f0:
        fprev.update(enumerate(f0))
    for fr, byte, val in r.flags:
        on = [byte * 8 + b for b in range(8) if val >> b & 1 and not fprev[byte] >> b & 1]
        off = [byte * 8 + b for b in range(8) if fprev[byte] >> b & 1 and not val >> b & 1]
        fprev[byte] = val
        P(f'- {fmt_t(r.t(fr))}: ' + ' '.join(['+' + flag_names.get(b, str(b)) for b in on] + ['-' + flag_names.get(b, str(b)) for b in off]))
    if not r.flags:
        P('- none')

    # ---- route pictures ----
    try:
        from PIL import Image, ImageDraw
        mp_dir = os.path.join(REPO, 'build', 'maps_png')
        by_map = defaultdict(list)
        for v in visits:
            by_map[v['map']].append(v['tiles'])
        pics = []
        for m, paths in by_map.items():
            p = os.path.join(mp_dir, mname(m) + '.png')
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert('RGB')
            dr = ImageDraw.Draw(im)
            for path in paths:
                pts = [(x * 16 + 8, y * 16 + 8) for x, y in path if x is not None]
                if len(pts) > 1:
                    dr.line(pts, fill=(255, 60, 60), width=3)
                if pts:
                    dr.ellipse([pts[0][0] - 4, pts[0][1] - 4, pts[0][0] + 4, pts[0][1] + 4], fill=(60, 255, 60))
            for f, g, dur in idle:
                st = r.state_at(f)
                if st.get('map_id') == m and st.get('actor_tx') is not None:
                    x, y = st['actor_tx'] * 16 + 8, st['actor_ty'] * 16 + 8
                    rad = min(16, 4 + dur)
                    dr.ellipse([x - rad, y - rad, x + rad, y + rad], outline=(255, 220, 0), width=2)
            for (mp, x, y, d), fs in noeff.items():
                if mp == m and x is not None:
                    dr.rectangle([x * 16 + 2, y * 16 + 2, x * 16 + 14, y * 16 + 14], outline=(80, 160, 255), width=2)
            name = f'route_{mname(m)}.png'
            im.save(os.path.join(out, name))
            pics.append(name)
        if pics:
            P('\n## Route pictures\n')
            P('Red line = path, green dot = entry, yellow ring = idle spot (bigger = longer), blue box = A with no effect.\n')
            for n in pics:
                P(f'![{n}]({n})')
    except Exception as e:
        P(f'\n(route pictures skipped: {e})')

    # ---- replay ----
    if a.replay:
        P('\n## Replay (headless snes9x)\n')
        from emu import Emulator
        rom = os.path.join(sdir, 'lantern.sfc')
        e = Emulator(rom, capture_audio=False)
        stp = os.path.join(sdir, 'start.state')
        if session.get('state_sha256'):
            e.load_state(open(stp, 'rb').read())
        sync = dict(r.sync)
        marks = {}
        for v in visits:
            marks.setdefault(v['start'] + 30, f'map_{mname(v["map"])}')
        for f, g, dur in idle:
            marks.setdefault(f + 1, f'idle_{int(r.t(f))}s')
        for (mp, x, y, d), fs in noeff.items():
            marks.setdefault(fs[0] + 20, f'noeffect_{mname(mp)}_{x}_{y}')
        step = int(a.every * FPS)
        if step:
            for f in range(0, r.frames, step):
                marks.setdefault(f, f'every_{int(r.t(f))}s')
        bad = None
        os.makedirs(os.path.join(out, 'replay'), exist_ok=True)
        for f in range(r.frames):
            e.buttons = masks[f]
            e.run(1)
            if f in sync and bad is None and zlib.crc32(bytes(e.wram)) != sync[f]:   # bench CRCs WRAM after frame f
                bad = f
            if f in marks:
                e.screenshot(os.path.join(out, 'replay', f'{f:07d}_{marks[f]}.png'), 2)
        P(f'- {len(sync)} sync points checked: ' + ('all match' if bad is None else f'**desync from frame {bad}** (screenshots after it are not what they saw)'))
        P(f'- {len(marks)} screenshots in replay/ (name = frame_reason)')
        open(os.path.join(out, 'final.state'), 'wb').write(e.save_state())

    open(os.path.join(out, 'report.md'), 'w').write('\n'.join(L) + '\n')
    print(os.path.join(out, 'report.md'))


if __name__ == '__main__':
    main()
