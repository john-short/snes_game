#!/usr/bin/env python3
"""Battle effect capture: force a formation from a saved state and cast named Arts.

usage: fx_shots.py STATE FORMATION BACKDROP OUT 'mira:Glimmer,Radiance;osk:Riptide' [options]
  --rom R        ROM to patch (default build/lantern.sfc; its .sym next to it)
  --levels N     poke every party member to level N first (so late Arts are known)
  --party a,b,c  poke the party order (names: mira osk pell tamsin) before the fight
  --frames N     stop after N frames (default 9000)
  --every K      keep every K-th frame (default 2)
  --strip        after the fight, write OUT/strip_<n>_<art>.png: 12 frames from each cast
  --enemy-art A  every enemy uses enemy Art A on its turns (RAM test hook dbg_eart)

The ROM copy gets one encounter group rewritten to hold FORMATION on BACKDROP; the
fight is forced by poking the encounter counter, then the bot picks the listed Arts
in turn per member (Fight when its list runs out) and confirms the first target.
Frames are written as OUT/NNNNN.png; OUT/log.txt has frame numbers of each cast.
"""
import argparse
import json
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ('tools/emu', 'tools/data', 'tools/art', 'tools'):
    sys.path.insert(0, os.path.join(R, p))
import enemies as E      # noqa: E402
import gamedata as G     # noqa: E402
from backdrops import ORDER   # noqa: E402

NAMES = ['mira', 'osk', 'pell', 'tamsin']


def lorom(a):
    return ((a >> 16) & 0x7F) * 0x8000 + (a & 0x7FFF)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('state'); ap.add_argument('form'); ap.add_argument('backdrop')
    ap.add_argument('out'); ap.add_argument('plan')
    ap.add_argument('--rom', default=os.path.join(R, 'build/lantern.sfc'))
    ap.add_argument('--levels', type=int, default=0)
    ap.add_argument('--party', default='')
    ap.add_argument('--frames', type=int, default=9000)
    ap.add_argument('--near-level', action='store_true', help='set each member a few EXP short of the next level')
    ap.add_argument('--entry', action='store_true', help='also record the battle entry wipe (OUT/entry/)')
    ap.add_argument('--every', type=int, default=2)
    ap.add_argument('--strip', action='store_true')
    ap.add_argument('--enemy-hp', type=int, default=0, help='set every enemy to this HP once the fight starts')
    ap.add_argument('--enemy-art', default='', help='every enemy uses this enemy Art (test hook dbg_eart)')
    a = ap.parse_args()
    S = json.load(open(a.rom[:-4] + '.sym'))
    os.makedirs(a.out, exist_ok=True)
    F = E.FORMATIONS
    fi = [f['name'] for f in F].index(a.form)
    rom = bytearray(open(a.rom, 'rb').read())
    tbl = lorom(S['EncGroupTable']); bank = S['EncGroupTable'] & 0xFF0000
    g = 0
    while True:
        p = lorom(bank | int.from_bytes(rom[tbl + 2 * g:tbl + 2 * g + 2], 'little'))
        if rom[p + 1] >= 1:
            break
        g += 1
    rom[p] = ORDER.index(a.backdrop); rom[p + 1] = 1; rom[p + 2] = fi
    romf = f'/tmp/fxshots_{os.getpid()}.sfc'
    open(romf, 'wb').write(rom)
    from drive import Driver
    d = Driver(rom=romf, sym=a.rom[:-4] + '.sym')
    d.e.load_state(open(a.state, 'rb').read())
    w = d.e.wram
    if 'fx_h6on' in S:   # states saved by an older ROM can hold junk in the FX NMI bytes,
        w[S['fx_h6on']] = 0   # and the old four-channel window gradient on ch5-7 (poke
        w[S['hdmaen_shadow']] &= 0x1F   # before any frame runs: it scribbles CGRAM)
    if 'hw_live' in S:   # the field hardware effects' RAM (hwfx.asm) may be junk in an older state
        for adr in range(S['hw_live'], S['hw_ram_end']):
            w[adr] = 0
    d.wait(5)

    def poke16(n, v, off=0):
        w[S[n] + off] = v & 255; w[S[n] + off + 1] = (v >> 8) & 255
    if a.party:
        names = a.party.split(',')
        for k in range(4):
            w[S['party'] + k] = NAMES.index(names[k]) if k < len(names) else 0xFF
    if a.levels:
        for m in range(4):
            w[S['chars'] + m * 64] = a.levels
    if a.near_level:
        for m in range(4):
            lvl = w[S['chars'] + m * 64]
            if 0 < lvl < G.MAX_LEVEL:
                xp = G.xp_for_level(lvl + 1) - 3
                for k in range(4):
                    w[S['chars'] + m * 64 + 2 + k] = (xp >> (8 * k)) & 255
    want = {}
    for part in a.plan.split(';'):
        if part:
            k, v = part.split(':'); want[NAMES.index(k)] = v.split(',')

    def lv(m):
        return d.r8('chars', m * 64)

    def artidx(m, name):
        lst = [x[0] for x in sorted((x for x in G.ARTS if x[6] == m and x[7] <= lv(m)),
                                    key=lambda x: x[7])]   # the menu lists them by level learned
        return lst.index(name) if name in lst else None
    fr = [0]
    dump = [k for k in os.environ.get('FXDUMP', '').split(',') if k]
    dumpf = open(f'{a.out}/dump.txt', 'w') if dump else None

    def rec(n):
        for _ in range(n):
            d.e.run(1); fr[0] += 1
            if fr[0] % a.every == 0:
                d.e.screenshot(f'{a.out}/{fr[0]:05d}.png')
            if dump:   # FXDUMP=sym,sym,...: their 16-bit values every frame in OUT/dump.txt
                dumpf.write(f'{fr[0]} ' + ' '.join(f'{k}={d.r16(k.split("+")[0], int(k.split("+")[1]) if "+" in k else 0):04x}' for k in dump) + '\n')
    poke16('enc_table', g); poke16('enc_counter', 1); poke16('battle_bg', ORDER.index(a.backdrop))
    if a.enemy_art:   # ArtTable = the party's Arts, then the enemies' (datac.py); the AI byte is index + 1
        poke16('dbg_eart', len(G.ARTS) + [x[0] for x in E.ENEMY_ARTS].index(a.enemy_art) + 1)
    w[S['map_flags']] |= 1
    fight = {S['SONG_BATTLE'], S['SONG_BATTLE2'], S['SONG_SKIRMISH'], S['SONG_BOSS']} | {S['SONG_' + f['song'].upper()] for f in F if f.get('song')}
    fight |= {v for k, v in S.items() if k.startswith('SONG_KEEPER_V')}   # the Warden's song adds a layer a verse
    if a.entry:   # record the field-to-battle transition too, every frame, in OUT/entry/
        os.makedirs(f'{a.out}/entry', exist_ok=True)
        run0, ef = d.e.run, [0]

        def run_rec(n):
            for _ in range(n):
                run0(1); ef[0] += 1
                d.e.screenshot(f'{a.out}/entry/{ef[0]:05d}.png')
        d.e.run = run_rec
    for k in range(80):
        d.step(['left', 'right', 'up', 'down'][k % 4])
        if d.r8('spc_song') in fight:
            break
    else:
        print('no fight'); sys.exit(1)
    if a.entry:
        for _ in range(150):
            d.e.run(1)
        d.e.run = run0
    party = [m for m in (d.r8('party', k) for k in range(4)) if m != 0xFF]
    if a.enemy_hp:
        rec(40)
        for k in range(4, 8):
            if d.r16('b_hp', 2 * k):
                poke16('b_hp', a.enemy_hp, 2 * k)
    print('party', party, 'levels', [lv(m) for m in party], 'form', d.r16('bt_form'))
    log = open(f'{a.out}/log.txt', 'w')
    turn = {m: 0 for m in party}
    casts = []

    def tap(b, after):
        d.e.set_buttons(b); rec(2); d.e.set_buttons(); rec(after)
    idle = 0
    while fr[0] < a.frames:
        rec(2)
        idle += 2
        if idle > 400:   # a target cursor the bot missed: confirm it
            tap('a', 10); idle = 0
        song = d.r8('spc_song')
        if song not in fight:
            if song == S['SONG_VICTORY']:
                rec(30); tap('a', 40); continue
            rec(200); break
        if d.r16('bt_mcur'):
            idle = 0
            me = d.r16('bt_member') // 2; m = party[me]
            lst = want.get(m, []); t = turn[m]; turn[m] += 1
            name = lst[t] if t < len(lst) else None
            idx = artidx(m, name) if name else None
            log.write(f'{fr[0]} member {m} turn {t} -> {name} idx {idx}\n'); log.flush()
            if idx is None:
                for _ in range(6):
                    if d.r16('bt_cursor') == 0:
                        break
                    tap('up', 8)
                tap('a', 20); tap('a', 10); rec(20)
            else:
                for _ in range(6):
                    if d.r16('bt_cursor') == 1:
                        break
                    tap('down', 8)
                tap('a', 24)
                for _ in range(40):            # the list opens on the last pick (command memory): rows are absolute
                    c = d.r16('bt_cursor')
                    if c == idx:
                        break
                    tap('down' if c < idx else 'up', 8)
                tap('a', 20); tap('a', 10); rec(20)
                casts.append(name)
    print('frames', fr[0]); log.close()
    if a.strip:
        strips(a.out)


def strips(out, n=12, step=4):
    """One strip per art cast: the bot's commands are all chosen first, so find
    each cast in the frames by the art name in the log order and the message bar
    change; simpler: every frame range where the screen differs from its
    neighbours most. Here: fixed windows after each 'Art' log entry's round."""
    from PIL import Image
    frames = sorted(f for f in os.listdir(out) if f[0].isdigit())
    if not frames:
        return
    imgs = [os.path.join(out, f) for f in frames]
    k = 0
    for i in range(0, len(imgs), n * step):
        sel = imgs[i:i + n * step:step]
        if len(sel) < 2:
            break
        ims = [Image.open(p) for p in sel]
        wd, ht = ims[0].size
        s = Image.new('RGB', (wd * min(6, len(ims)), ht * ((len(ims) + 5) // 6)))
        for j, im in enumerate(ims):
            s.paste(im, ((j % 6) * wd, (j // 6) * ht))
        s.save(os.path.join(out, f'sheet_{k:03d}.png')); k += 1


if __name__ == '__main__':
    main()
