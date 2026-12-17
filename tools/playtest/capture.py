#!/usr/bin/env python3
"""Save scenario start states from a bot playthrough (docs/PLAYTEST.md "Start points from the bots").

Runs one of the chain bots (tools/emu/play_ch*.py) unchanged and saves a snes9x state the first time each
start point is reached with the player in free roam (no event, no text box, no battle, buttons released):

    python3 tools/playtest/capture.py tools/emu/play_ch1.py --at map:gull_1=/tmp/p02.state --at map:flats=/tmp/p03.state
    python3 tools/playtest/capture.py tools/emu/play_ch2.py --at flag:F_OSK_JOINED=/tmp/p04.state

Then: make_scenario.py p02 --rom build/lantern.sfc --state /tmp/p02.state ...  (same ROM build as the bot ran on).
The bot keeps running to its end after the last capture unless --stop-after is given (exit 0 once all are saved).
Optionally --merge-from REC.json copies a tester's own progress (party, inventory, gold, flags at the end of
their recording) into each saved state, so the next scenario continues from what HE did, not from the bot's run.
"""
import argparse
import json
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'emu'))
import drive  # noqa: E402


class Done(Exception):
    pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--at', action='append', required=True, help='map:NAME=OUT.state | flag:F_NAME=OUT.state')
    ap.add_argument('--stop-after', action='store_true', help='stop the bot once every point is saved')
    ap.add_argument('--merge-from', help='a tester recording (analyse.py input) whose end progress to copy in')
    ap.add_argument('--merge-sym', help="the .sym of the ROM the recording was made on: flags are then copied BY NAME "
                    "(flag numbers move between builds); required with --merge-from unless the builds match")
    ap.add_argument('--since', help="flag:F_NAME | map:NAME where the tester's recording stopped: flags the bot sets "
                    "after that point (scenes past his stop) are kept on top of his merged flags")
    a = ap.parse_args()

    sym = {k: v & 0x1FFFF for k, v in json.load(open('build/lantern.sym')).items()}
    maps = {k[4:].lower(): v for k, v in sym.items() if k.startswith('MAP_') and v < 256}
    points = []
    for spec in a.at:
        what, out = spec.split('=', 1)
        kind, val = what.split(':', 1)
        if kind == 'map':
            points.append({'kind': 'map', 'val': maps[val], 'out': out, 'name': what})
        elif kind == 'flag':
            n = sym[val]
            points.append({'kind': 'flag', 'byte': n >> 3, 'bit': 1 << (n & 7), 'out': out, 'name': what})
        else:
            sys.exit('unknown point ' + spec)

    merge = load_merge(a.merge_from) if a.merge_from else None
    if merge:
        old = {k: v & 0x1FFFF for k, v in json.load(open(a.merge_sym)).items()} if a.merge_sym else sym
        for k in ('chars', 'inventory', 'gold', 'flags'):
            if old.get(k) != sym.get(k):
                sys.exit(f'WRAM layout differs between builds ({k}); cannot merge')
        if any(old.get(k) != sym.get(k) for k in sym if k.startswith('ITEM_')):
            sys.exit('item ids differ between builds; cannot merge')
        fb = merge['flags']
        merge['flag_names'] = {k: bool(fb[v >> 3] >> (v & 7) & 1) for k, v in old.items()
                               if k.startswith('F_') and k in sym and (v >> 3) < len(fb)}
        del merge['flags']
    since = None
    if a.since:
        kind, val = a.since.split(':', 1)
        since = {'kind': kind, 'val': maps[val] if kind == 'map' else sym[val], 'snap': None}
    orig_wait = drive.Driver.wait

    def wait(self, n):
        orig_wait(self, n)
        w = self.e.wram
        r16 = lambda name: w[sym[name]] | w[sym[name] + 1] << 8
        if since and since['snap'] is None:
            v = since['val']
            if (r16('map_id') == v) if since['kind'] == 'map' else (w[sym['flags'] + (v >> 3)] >> (v & 7) & 1):
                since['snap'] = bytes(w[sym['flags'] + i] for i in range(128))
        if r16('field_mode') or r16('text_open') or r16('bt_on'):
            return
        for p in points:
            if p.get('saved'):
                continue
            if p['kind'] == 'map':
                hit = r16('map_id') == p['val']
            else:
                hit = w[sym['flags'] + p['byte']] & p['bit']
            if hit and settle(self.e, sym, r16):
                if merge:
                    newer = None
                    if since:
                        if since['snap'] is None:
                            sys.exit('capture: --since point was never reached before ' + p['name'])
                        newer = bytes(w[sym['flags'] + i] & ~since['snap'][i] & 0xFF for i in range(128))
                    apply_merge(self.e, sym, merge, newer)
                open(p['out'], 'wb').write(self.e.save_state())
                p['saved'] = True
                print(f'capture: {p["name"]} -> {p["out"]} (map {r16("map_id")} at {r16("actor_tx")},{r16("actor_ty")})',
                      flush=True)
        if a.stop_after and all(p.get('saved') for p in points):
            raise Done()

    drive.Driver.wait = wait
    sys.argv = [a.script]
    code = 0
    try:
        runpy.run_path(a.script, run_name='__main__')
    except Done:
        pass
    except SystemExit as e:
        code = e.code or 0
    missing = [p['name'] for p in points if not p.get('saved')]
    if missing:
        print('capture: NOT reached:', ', '.join(missing))
        sys.exit(1)
    sys.exit(0 if a.stop_after else code)


def settle(e, sym, r16, need=90, limit=900):
    """Idle (no buttons) until the player has had control for `need` frames in a row on the same map, at full
    brightness (inidisp_shadow & 15 == 15). False if an event or text box takes over first (try again later)."""
    e.set_buttons()
    mid, ok = r16('map_id'), 0
    for _ in range(limit):
        e.run(1)
        if r16('field_mode') or r16('text_open') or r16('bt_on') or r16('map_id') != mid:
            return False
        ok = ok + 1 if e.wram[sym['inidisp_shadow']] & 15 == 15 else 0
        if ok >= need:
            return True
    return False


def load_merge(path):
    """End-of-recording blocks (flags, inv, chr, gold) from a combined {"session","chunks"} recording."""
    d = json.load(open(path))
    chunks = sorted(d['chunks'], key=lambda c: c['n'])
    out = {}
    for key in ('flags', 'inv', 'chr'):
        init = next((c[key + '0'] for c in chunks if c.get(key + '0')), None)
        if init is None:
            continue
        b = bytearray(init)
        for fr, i, v in sorted(x for c in chunks for x in c.get(key, []) or []):   # [frame, index, value]
            b[i] = v
        out[key] = bytes(b)
    names = ['frame'] + [w['name'] for w in d['session']['watch']]
    last = [dict(zip(names, r)) for c in chunks for r in c['state']]
    if last and 'gold' in last[-1]:
        out['gold'] = last[-1]['gold']
    return out


def apply_merge(e, sym, m, newer=None):
    for fname, on in m.get('flag_names', {}).items():        # by name: numbering differs between builds
        n = sym[fname]
        if on:
            e.wram[sym['flags'] + (n >> 3)] |= 1 << (n & 7)
        else:
            e.wram[sym['flags'] + (n >> 3)] &= ~(1 << (n & 7)) & 0xFF
    if newer:   # flags the bot set after the tester's stop point (the scenes he has not played past)
        for i, b in enumerate(newer):
            e.wram[sym['flags'] + i] |= b
    for key, name in (('inv', 'inventory'), ('chr', 'chars')):
        if key in m:
            base = sym[name]
            for i, v in enumerate(m[key]):
                e.wram[base + i] = v
    if 'gold' in m:
        g = m['gold']
        for i in range(3):
            e.wram[sym['gold'] + i] = g >> (8 * i) & 0xFF
    # game over "Try Again" restores CHECKPOINT (a copy of save_start..save_end taken on map entry), which still
    # holds the bot's progress: copy the merged save block into it (except the map/position fields it keeps)
    if 'CHECKPOINT' in sym and 'save_start' in sym:
        ss, se, cp = sym['save_start'], sym['save_end'], sym['CHECKPOINT']
        keep = {sym[k] - ss for k in ('save_map', 'save_x', 'save_y', 'save_dir') if k in sym}
        for i in range(se - ss):
            if i in keep or i - 1 in keep:
                continue
            e.wram[cp + i] = e.wram[ss + i]


if __name__ == '__main__':
    main()
