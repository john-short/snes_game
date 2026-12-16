#!/usr/bin/env python3
"""Analyse a playtest recording from the browser bench (docs/PLAYTEST.md).

Input: the session's documents as db_list/db_get save them with as_file (JSON lines with id + data), or one
combined JSON {"session": {...}, "chunks": [...]}. Pass every file; the tool sorts sessions and chunks out.

    python3 tools/playtest/analyse.py SID FILE... [--out DIR] [--replay] [--every 30] [--idle 5]

--notes FILE...: his snapshots (db_list notes as_file); listed first in the report, pictures in DIR/notes/.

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
import argparse, json, os, re, sys, zlib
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
        self.inv = [x for c in chunks for x in c.get('inv', [])]
        self.inv0 = next((c['inv0'] for c in chunks if c.get('inv0')), None)
        self.blk = {}
        for k in ('chr', 'bst', 'bcmd'):
            init = next((c[k + '0'] for c in chunks if c.get(k + '0')), None)
            if init:
                self.blk[k] = (init, sorted(x for c in chunks for x in c.get(k, [])))
        self.frames = max([c.get('to', 0) for c in chunks] + [session.get('frames', 0)])
        self.names = [w['name'] for w in session.get('watch', [])]
        self.wall.sort()

    def block_at(self, key, frame):
        """a byte block as it was after the sample at `frame` (None if not recorded)"""
        if key not in self.blk:
            return None
        init, diffs = self.blk[key]
        b = bytearray(init)
        for fr, i, v in diffs:
            if fr > frame:
                break
            b[i] = v
        return b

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


def load_notes(sid, paths):
    """Snapshot docs the bench saves at notes/<sid>-<nn> (picture + his drawing + comment), from db_list/db_get
    as_file JSON lines ({id, data}) or plain JSON; only this session's, in order."""
    notes = []
    for p in paths:
        for line in open(p):
            if '{' not in line:
                continue
            try:
                o = json.loads(line[line.index('{'):])
            except ValueError:
                continue
            d = o.get('data', o) if isinstance(o, dict) else None
            if isinstance(d, dict) and d.get('sid') == sid and 'img' in d:
                notes.append(d)
    return sorted({n['n']: n for n in notes}.values(), key=lambda n: n['n'])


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
    ap.add_argument('--expect', help='expected outcomes file (default: the scenario folder\'s expect.json)')
    ap.add_argument('--moments', type=int, default=8, help='debrief moments to pick')
    ap.add_argument('--notes', nargs='*', default=[], help='his snapshot docs (db_list notes as_file); written to notes/')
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
    mname = lambda m: 'title' if m == 'title' else map_names.get(m, f'map{m}')

    masks = r.mask_at()
    # power-on scenarios start on the title screen, where map_id is a stale 0: count play from the first map change
    game_start = 0
    if not session.get('state_sha256') and r.state:
        m0 = r.state[0][1]
        game_start = next((row[0] for row in r.state if row[1] != m0), r.frames)
    ingame = lambda f: f >= game_start
    busy = lambda st: bool(st.get('field_mode') or st.get('text_open') or st.get('bt_on'))   # not free roam
    # the Start menu has no WRAM flag of its own: from a Start press in free roam until he walks again counts as
    # menu time, so A presses there are not "no effect" presses on the map
    menu_iv, prevm = [], 0
    for f, m in enumerate(masks):
        if m & 0x08 and not prevm & 0x08 and ingame(f):
            st0 = r.state_at(f)
            if st0 and not busy(st0):
                pos0 = (st0.get('map_id'), st0.get('actor_tx'), st0.get('actor_ty'))
                end0 = next((row[0] for row in r.state if row[0] > f and
                             (tuple(dict(zip(['frame'] + r.names, row)).get(k) for k in ('map_id', 'actor_tx', 'actor_ty'))
                              != pos0 or row[0] - f > 3600)), r.frames)
                menu_iv.append((f, end0))
        prevm = m
    in_menu = lambda f: any(a0 <= f < b0 for a0, b0 in menu_iv)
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
    notes = load_notes(a.sid, a.notes)
    if notes:   # his own words: first, before anything we inferred
        import base64
        os.makedirs(os.path.join(out, 'notes'), exist_ok=True)
        P(f'\n## His snapshots ({len(notes)})\n')
        for n in notes:
            fn = f'notes/{n["n"]:02d}.jpg'
            open(os.path.join(out, fn), 'wb').write(base64.b64decode(n['img'].split(',', 1)[1]))
            w = n.get('watch') or {}
            where = f'{mname(w.get("map_id"))} {w.get("actor_tx")},{w.get("actor_ty")}' if w else '?'
            comment = (n.get('comment') or '').strip().replace('\n', ' / ') or '(no comment)'
            P(f'- #{n["n"]} at {fmt_t(n.get("t_ms", 0) / 1000)} (frame {n.get("frame")}), {where}, '
              f'{n.get("strokes", 0)} strokes drawn: "{comment}" ![]({fn})')
    elif a.notes:
        P('\n- no snapshots from this session in the notes files')

    # ---- route ----
    P('\n## Route\n')
    P('| real time | game time | map | tiles visited | time there |')
    P('|---|---|---|---|---|')
    visits = []
    for row in r.state:
        d = dict(zip(['frame'] + r.names, row))
        m = d.get('map_id') if ingame(row[0]) else 'title'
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
            if dur >= a.idle and ingame(f):
                idle.append((f, g, dur))
            f = g
        else:
            f += 1
    for f, g, dur in idle:
        st = r.state_at(f)
        mode = ('battle' if st.get('bt_on') else 'text box' if st.get('text_open') else 'event' if st.get('field_mode') else 'free roam')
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
        if m & 0x100 and not prev & 0x100 and ingame(f):
            st = r.state_at(f)
            if st and not busy(st) and not in_menu(f):
                later = [r.state_at(min(r.frames - 1, f + k)) for k in (6, 20, 40)]
                if not any(busy(x) for x in later) and later[-1].get('map_id') == st.get('map_id'):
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
            if g - f >= 20 and ingame(f):
                s0, s1 = r.state_at(f + 2), r.state_at(g - 1)
                if s0 and not busy(s0) and not busy(s1) and \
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

    # ---- time split ----
    split = Counter()
    for i, row in enumerate(r.state):
        d = dict(zip(['frame'] + r.names, row))
        nxt = r.state[i + 1][0] if i + 1 < len(r.state) else r.frames
        if not ingame(row[0]):
            k = 'title'
        else:
            k = 'battle' if d.get('bt_on') else 'text box' if d.get('text_open') else 'event' if d.get('field_mode') else 'free roam'
        split[k] += r.t(nxt) - r.t(row[0])
    L.insert(next(i for i, l in enumerate(L) if l.startswith('## ') or l.startswith('\n## ')),
             '- time split: ' + ', '.join(f'{k} {fmt_t(v)}' for k, v in split.most_common()))

    # ---- battles ----
    song_go = sym.get('SONG_GAMEOVER', -1)
    P('\n## Battles\n')
    battles, cur, gameovers = [], None, []
    all_choices = []          # (frame, member, what, form, map) for expect.json 'choice' goals
    prev_song = None
    for row in r.state:
        d = dict(zip(['frame'] + r.names, row))
        if 'bt_on' not in d:
            break
        if d['bt_on'] and cur is None:
            cur = {'start': d['frame'], 'form': d.get('bt_form'), 'map': d.get('map_id')}
        elif not d['bt_on'] and cur is not None:
            cur['end'] = d['frame']; cur['result'] = d.get('bt_result'); battles.append(cur); cur = None
        if d.get('spc_song') == song_go and prev_song != song_go:
            gameovers.append(d['frame'])
        prev_song = d.get('spc_song')
    if cur:
        cur['end'] = r.frames; cur['result'] = None; battles.append(cur)
    form_names = {v: k for k, v in sym.items() if k.startswith('FORM_') and isinstance(v, int)}
    try:
        sys.path.insert(0, os.path.join(REPO, 'tools', 'data'))
        import gamedata as G
        art_name = {v: k for k, v in G.ART_IDS.items()}
        item_name = {v: k for k, v in G.ITEM_IDS.items()}
    except Exception:
        art_name, item_name = {}, {}
    heal_ids = {i for i, n in item_name.items() if any(w in n for w in ('Tonic', 'Draught', 'Remedy'))}
    CMDS = ['Fight', 'Arts', 'Item', 'Guard', 'Run', 'Sing']
    w16 = lambda b, o: b[o] | b[o + 1] << 8
    for b in battles:
        presses_in = sum(1 for f, m in r.inputs if b['start'] <= f < b['end'] and m)
        P(f'- {fmt_t(r.t(b["start"]))} {mname(b["map"])}: {form_names.get(b["form"], b["form"])}, '
          f'{r.t(b["end"]) - r.t(b["start"]):.0f} s, result {b["result"]}, {presses_in} inputs')
        if 'bcmd' not in r.blk:
            continue
        rows = [dict(zip(['frame'] + r.names, row)) for row in r.state if b['start'] <= row[0] < b['end']]
        choices, browse, prev_m, prev_c = [], 0, None, None
        low = {}
        for d in rows:
            if prev_c is not None and d.get('bt_cursor') != prev_c:
                browse += 1
            prev_c = d.get('bt_cursor')
            m = d.get('bt_member')
            if prev_m is not None and m != prev_m and prev_m < 8:
                bc = r.block_at('bcmd', d['frame'])
                cmd, arg = w16(bc, prev_m), w16(bc, 16 + prev_m)
                bs0 = r.block_at('bst', d['frame'])
                if cmd >= len(CMDS) or (bs0 and not w16(bs0, 16 + prev_m)):   # not a party member's choice
                    prev_m = m
                    continue
                what = CMDS[cmd] if cmd < len(CMDS) else f'cmd{cmd}'
                if cmd == 1:
                    what += ' ' + str(art_name.get(arg, arg))
                if cmd == 2:
                    what += ' ' + str(item_name.get(arg, arg))
                bs = r.block_at('bst', d['frame'])
                hp = [(w16(bs, 2 * k), w16(bs, 16 + 2 * k)) for k in range(4)] if bs else []
                choices.append((d['frame'], prev_m // 2, what, hp))
                all_choices.append((d['frame'], prev_m // 2, what, b['form'], b['map']))
            prev_m = m
            bs = r.block_at('bst', d['frame'])
            if bs:
                for k in range(4):
                    hp, mhp = w16(bs, 2 * k), w16(bs, 16 + 2 * k)
                    if mhp:
                        low[k] = min(low.get(k, 1.0), hp / mhp)
        if choices:
            P('  - choices: ' + '; '.join(f'{fmt_t(r.t(f))} member {mb}: {w}' for f, mb, w, hp in choices[:24]))
        P(f'  - command-list cursor moves: {browse}; lowest HP: ' + ', '.join(f'member {k} {v:.0%}' for k, v in low.items()))
        inv_at = defaultdict(int)
        if r.inv0:
            inv_at.update(enumerate(r.inv0))
        for fr, i, val in r.inv:
            if fr > b['start']:
                break
            inv_at[i] = val
        held = {item_name.get(i, i): n for i, n in inv_at.items() if n and i in heal_ids}
        used = sum(1 for f, mb, w, hp in choices if w.startswith('Item'))
        if low and min(low.values()) < 0.35:
            P(f'  - fell below 35% HP holding healing items {held or "none"}; Item commands used: {used}')
    for g in gameovers:
        P(f'- **game over** at {fmt_t(r.t(g))}')
    if not battles and not gameovers:
        P('- none')

    # ---- menus: Start in free roam, then cursor moves until the player walks again ----
    P('\n## Menu visits (Start in free roam)\n')
    menus = []
    prev = 0
    for f, m in enumerate(masks):
        if m & 0x08 and not prev & 0x08 and ingame(f):
            st = r.state_at(f)
            if st and not busy(st):
                pos = (st.get('map_id'), st.get('actor_tx'), st.get('actor_ty'))
                moves, end, seen_main = 0, None, {st.get('m_main')}
                last = (st.get('m_main'), st.get('m_cur'))
                for row in r.state:
                    if row[0] <= f:
                        continue
                    d = dict(zip(['frame'] + r.names, row))
                    if (d.get('map_id'), d.get('actor_tx'), d.get('actor_ty')) != pos or row[0] - f > 3600:
                        end = row[0]; break
                    if (d.get('m_main'), d.get('m_cur')) != last:
                        moves += 1; last = (d.get('m_main'), d.get('m_cur'))
                        seen_main.add(d.get('m_main'))
                end = end or r.frames
                menus.append((f, end, moves, st, seen_main))
        prev = m
    MAIN = ['Items', 'Arts', 'Equip', 'Status', 'Order', 'Options', 'Save']
    for f, end, moves, st, seen_main in menus:
        P(f'- {fmt_t(r.t(f))} {mname(st.get("map_id"))} ({st.get("actor_tx")},{st.get("actor_ty")}): '
          f'about {r.t(end) - r.t(f):.0f} s before walking on, {moves} cursor moves, main-menu rows touched: '
          + ', '.join(MAIN[x] if isinstance(x, int) and x < len(MAIN) else str(x) for x in sorted(seen_main, key=str)))
    if not menus:
        P('- none')

    # ---- items ----
    P('\n## Items gained / used\n')
    item_names = {v: k[5:].lower() for k, v in sym.items() if k.startswith('ITEM_') and isinstance(v, int) and v < 256}
    iprev = defaultdict(int)
    if r.inv0:
        iprev.update(enumerate(r.inv0))
    for fr, i, val in r.inv:
        dlt = val - iprev[i]; iprev[i] = val
        st = r.state_at(fr)
        P(f'- {fmt_t(r.t(fr))} {"battle" if st.get("bt_on") else mname(st.get("map_id"))}: '
          f'{item_names.get(i, i)} {dlt:+d} (now {val})')
    if not r.inv:
        P('- none')

    # ---- backtracking: maps entered again after leaving ----
    seen, back = set(), []
    for v in visits:
        if v['map'] in seen:
            back.append(v)
        seen.add(v['map'])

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

    # ---- expected outcomes (private: scenarios/<id>/expect.json, never on the test page) ----
    # goal kinds: flag | map | tile [map,x,y] | talk [map,x,y] (a text box opens while facing that cell) |
    # battle_map NAME | choice REGEX (battle command text, opt. form FORM_X / map_of NAME / member N) |
    # gameover true | metric first_a_effect / silent_a (window_s, max) / talk_count (map, min). Modifiers: after (time from another goal),
    # before (counts only if hit before that goal), bad (hitting it is a failure signal), optional, early_s/late_s.
    exp_path = a.expect or os.path.join(sdir, 'expect.json')
    goal_rows = []
    if os.path.exists(exp_path):
        exp = json.load(open(exp_path))
        map_ids = {n: i for i, n in map_names.items()}
        flag_first = {}
        fp = defaultdict(int)
        f0 = next((c.get('flags0') for c in chunks if c.get('flags0')), None)
        if f0:
            fp.update(enumerate(f0))
        for fr, byte, val in r.flags:
            for b in range(8):
                if val >> b & 1 and not fp[byte] >> b & 1:
                    flag_first.setdefault(byte * 8 + b, fr)
            fp[byte] = val
        rows = [dict(zip(['frame'] + r.names, row)) for row in r.state]
        FACE = {0: (0, 1), 1: (0, -1), 2: (-1, 0), 3: (1, 0)}

        def a_presses(f_from, f_to):
            out, prev = [], 0
            for f in range(max(0, f_from), min(r.frames, f_to)):
                m = masks[f]
                if m & 0x100 and not prev & 0x100:
                    st = r.state_at(f)
                    if st and not busy(st) and not in_menu(f):
                        later = [r.state_at(min(r.frames - 1, f + k)) for k in (6, 20, 40)]
                        out.append((f, any(busy(x) for x in later)))
                prev = m
            return out

        def hit(g, t0f):
            if 'flag' in g:
                return flag_first.get(sym.get(g['flag'], -1))
            if 'map' in g:
                mid = map_ids.get(g['map'])
                return next((d['frame'] for d in rows if ingame(d['frame']) and d.get('map_id') == mid), None)
            if 'tile' in g:
                mn, x, y = g['tile']; mid = map_ids.get(mn)
                return next((d['frame'] for d in rows if ingame(d['frame']) and d.get('map_id') == mid
                             and d.get('actor_tx') == x and d.get('actor_ty') == y), None)
            if 'talk' in g:
                mn, x, y = g['talk']; mid = map_ids.get(mn)
                for p0, d in zip(rows, rows[1:]):
                    if d.get('text_open') and not p0.get('text_open') and p0.get('map_id') == mid:
                        dx, dy = FACE.get(p0.get('actor_dir'), (9, 9))
                        if (p0.get('actor_tx') + dx, p0.get('actor_ty') + dy) == (x, y):
                            return d['frame']
                return None
            if 'battle_map' in g:
                mid = map_ids.get(g['battle_map'])
                return next((b['start'] for b in battles if b['map'] == mid), None)
            if 'choice' in g:                        # a battle command matching this regex ("Arts Glimmer", "Item Tonic")
                fid = sym.get(g['form']) if g.get('form') else None
                mid = map_ids.get(g['map_of']) if g.get('map_of') else None
                return next((f for f, mb, w, fo, mp in all_choices if re.search(g['choice'], w, re.I)
                             and (fid is None or fo == fid) and (mid is None or mp == mid)
                             and ('member' not in g or mb == g['member'])), None)
            if g.get('gameover'):
                return gameovers[0] if gameovers else None
            if g.get('metric') == 'first_a_effect':
                return next((f for f, ok in a_presses(t0f, r.frames) if ok), None)
            return None

        t0f = game_start
        if exp.get('t0'):
            t0f = hit(exp['t0'], game_start) or game_start
        t0 = r.t(t0f)
        P('\n## Expected outcomes (internal: never show or hint these to the tester)\n')
        if exp.get('notes'):
            P(exp['notes'] + '\n')
        P(f't0 = {fmt_t(t0)} real time ({exp.get("t0") or "first map change"}).\n')
        P('| goal | window (s) | reached at (s from t0 or ref) | verdict |')
        P('|---|---|---|---|')
        hits = {}
        for g in exp.get('goals', []):
            gid = g.get('id')
            if g.get('metric') == 'silent_a':
                win = g.get('window_s', 180)
                silent = [f for f, ok in a_presses(t0f, t0f + int(win * FPS)) if not ok]
                v = 'as expected' if len(silent) <= g.get('max', 0) else 'MISSED'
                goal_rows.append((g, len(silent), v))
                P(f'| {g.get("what", gid)} | first {win} s, max {g.get("max", 0)} | {len(silent)} silent A | {v} |')
                continue
            if g.get('metric') == 'talk_count':          # distinct cells that answered A (text box) on one map
                mid = map_ids.get(g['map'])
                cells = set()
                for p0, d in zip(rows, rows[1:]):
                    if d.get('text_open') and not p0.get('text_open') and p0.get('map_id') == mid:
                        dx, dy = FACE.get(p0.get('actor_dir'), (9, 9))
                        cells.add((p0.get('actor_tx') + dx, p0.get('actor_ty') + dy))
                v = 'as expected' if len(cells) >= g.get('min', 1) else 'BELOW'
                if not any(d.get('map_id') == mid for d in rows):
                    v = 'not visited'
                goal_rows.append((g, len(cells), v))
                P(f'| {g.get("what", gid)} | at least {g.get("min", 1)} | {len(cells)} cells {sorted(cells)} | {v} |')
                continue
            h = hit(g, t0f)
            if h is not None and g.get('before') and hits.get(g['before']) is not None and h > hits[g['before']]:
                h = None                                   # only counts before the other goal
            hits[gid] = h
            ref = t0
            if g.get('after'):
                rf = hits.get(g['after'])
                ref = r.t(rf) if rf is not None else None
            t = None if h is None or ref is None else r.t(h) - ref
            if g.get('bad'):
                v = 'ok (not seen)' if h is None else 'SIGNAL: seen'
            elif t is None:
                v = 'skipped (optional)' if g.get('optional') else 'NOT REACHED'
            elif 'early_s' in g and t < g['early_s']:
                v = 'too early'
            elif 'late_s' in g and t > g['late_s']:
                v = 'LATE'
            else:
                v = 'as expected'
            goal_rows.append((g, t, v))
            win = f'{g.get("early_s", 0)} to {g.get("late_s", "any")}' + (f' after {g["after"]}' if g.get('after') else '')
            P(f'| {g.get("what", gid)} | {win} | {"-" if t is None else f"{t:.0f}"} | {v} |')

    # ---- debrief moments (docs/PLAYTEST.md "Debrief") ----
    # notable moments to ask about afterwards, with a neutral open question each; the internal note is for us only
    QUESTIONS = ['What were you thinking at this point?', 'What were you trying to do here?',
                 'What did you expect to happen here?', 'What was going on for you here?']
    cand = []
    for f, g, dur in idle:
        st = r.state_at(f)
        if not busy(st):
            cand.append((dur * 2, f, f'idle {dur:.0f} s in free roam at {mname(st.get("map_id"))} ({st.get("actor_tx")},{st.get("actor_ty")})'))
    for (mp, x, y, d), fs in noeff.items():
        if len(fs) >= 2:
            cand.append((len(fs) * 6, fs[-1], f'A pressed {len(fs)}x with no effect at {mname(mp)} ({x},{y}) facing {FACING.get(d, d)}'))
    for (mp, x, y, d), n in pc.items():
        if n >= 2:
            fr = next(f for f, g, s0, dd in pushes if (s0['map_id'], s0['actor_tx'], s0['actor_ty']) == (mp, x, y))
            cand.append((n * 4, fr, f'pushed {d} {n}x into {mname(mp)} ({x},{y})'))
    for v in back:
        cand.append((8, v['start'] + 30, f'went back into {mname(v["map"])}'))
    for f, end, moves, st, _ in menus:
        cand.append((6 + moves / 4, f + 20, f'opened the menu at {mname(st.get("map_id"))}, {moves} cursor moves'))
    for g in gameovers:
        cand.append((30, g, 'game over'))
    for i, v in enumerate(visits):
        dur = r.t(v['end']) - r.t(v['start'])
        if dur > 90:
            cand.append((dur / 15, (v['start'] + v['end']) // 2, f'{dur:.0f} s in {mname(v["map"])}'))
    cand.sort(key=lambda c: -c[0])
    picked = []
    for sc, f, note in cand:
        if all(abs(r.t(f) - r.t(p[1])) > 8 for p in picked):
            picked.append((sc, f, note))
        if len(picked) >= a.moments:
            break
    picked.sort(key=lambda c: c[1])
    moments = [{'id': f'm{i + 1}', 'frame': f, 't': fmt_t(r.t(f)), 'note': note, 'q': QUESTIONS[i % len(QUESTIONS)]}
               for i, (sc, f, note) in enumerate(picked)]
    P('\n## Debrief moments (internal notes; the questions are what John sees)\n')
    for m in moments:
        P(f'- {m["id"]} {m["t"]}: {m["note"]} -> "{m["q"]}"')
    if not moments:
        P('- none')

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
        for m in moments:
            marks[m['frame']] = 'debrief_' + m['id']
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

    if moments:
        import base64, io
        deb = {'sid': a.sid, 'moments': [], 'closing': 'Anything else you remember about this session?'}
        if os.path.exists(exp_path):
            fu = json.load(open(exp_path)).get('followups', [])
            if fu:   # stage 2: shown only after stage 1 is answered and locked (funnel: open questions first)
                deb['followups'] = [{'id': f'f{i + 1}', 'q': q} for i, q in enumerate(fu)]
        for m in moments:
            item = {'id': m['id'], 't': m['t'], 'q': m['q']}
            shot = os.path.join(out, 'replay', f'{m["frame"]:07d}_debrief_{m["id"]}.png')
            if os.path.exists(shot):
                from PIL import Image
                buf = io.BytesIO()
                im = Image.open(shot).convert('RGB')
                im.resize((im.width // 2, im.height // 2), Image.NEAREST).save(buf, 'JPEG', quality=85)   # db docs <= 256 KB
                item['img'] = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
            deb['moments'].append(item)
        json.dump(deb, open(os.path.join(out, 'debrief.json'), 'w'))
        json.dump({m['id']: m['note'] for m in moments}, open(os.path.join(out, 'debrief_notes.json'), 'w'), indent=1)
        P(f'\nDebrief: {len(moments)} moments in debrief.json ({"with" if a.replay else "WITHOUT (run --replay)"} screenshots). '
          'Publish with db_write set debriefs/' + a.sid + ', then send John the link ...#debrief-' + a.sid)
    open(os.path.join(out, 'report.md'), 'w').write('\n'.join(L) + '\n')
    print(os.path.join(out, 'report.md'))


if __name__ == '__main__':
    main()
