#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 6's last part: Interlude B and the
Rime Light, in the emulator.

Continues from build/ch6_lantern.state (the Veil Lantern lit, the party in
the Lantern Square; boards at the quay steps; play_ch6_lantern.py is run first if the state is missing or stale).
Sails to the Rime Shelf edge (the Tern's picket: talked down with the
Kestrel's crew list, or fought), sits through Corvane's letter and the
morning at Brindle (Hob's third verse), boards at Brindle with Teo, sails
north over the ice with the lantern mast to the Rime Light: two braziers
thaw the ice wall on floor 1, the ice seal on floor 2 lets Mira through
alone, floor 3 and the lamp room alone, the Hoarfrost (Mend on the foe),
Liss's book and the relighting (RIME_LIT, CH6_END).
Exit status 0 = Chapter 6 complete (saves build/ch6_rime.state).

Run from the repo root after a plain build:  python3 tools/emu/play_ch6_rime.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, GameOver, save_state  # noqa: E402
from play_ch6_lantern import leave_veil  # noqa: E402

# tools/art/m7world.py DOCKS
DOCK = {'shelf': (424, 214), 'rime': (380, 100), 'brindle': (268, 924)}


def play_rime(p):
    d, n, S = p.d, p.n, p.S
    go, warp_to, low, party, lv, snap = p.go, p.warp_to, p.low, p.party, p.lv, p.snap

    def flag(name):
        f = S['F_' + name]
        return bool(d.r8('flags', f // 8) & (1 << (f % 8)))

    def scene(until, limit=400):
        for _ in range(limit):
            if d.r8('spc_song') in p.FIGHT:
                p.battle()
                continue
            if until() and not n.busy():
                return True
            d.tap('a', after=30)
        n.finish()
        return until()

    def need(name, what):
        if not flag(name):
            raise GameOver(f'{what} did not happen (at {n.map_name()} {d.pos()})')

    def sail(where):
        print(f'  sailing to {where} from {d.r16("w_x") // 64},{d.r16("w_y") // 64}')
        p.sail(*DOCK[where])
        d.wait(60)
        n.finish()
        print(f'  ashore: {n.map_name()} {d.pos()}  lv {[lv(m) for m in party()]}')

    def shrine(x, y, facing='up'):
        dx, dy = {'up': (0, 1), 'down': (0, -1), 'left': (1, 0), 'right': (-1, 0)}[facing]
        for _ in range(3):
            go(x + dx, y + dy)
            p.talk_through(facing, presses=60)
            if not low(99):
                return
        print('  (shrine did not heal)')

    # ---- Interlude B: the Rime Shelf edge ----
    if not d.r16('world_on'):
        leave_veil(p)                                         # ch6_lantern.state: the Lantern Square
    need('IB_READY', 'Interlude B opening (both tier-2 towers lit, then aboard)')
    sail('shelf')
    scene(lambda: True, 60)                                   # the ice cliff, the Tern
    go(16, 21)
    d.step('up'); d.wait(30)                                  # the picket hails them
    scene(lambda: flag('IB_STOOD') and n.map_name() == 'tolle_2f', 500)
    need('IB_STOOD', 'the Tern scene')
    print(f'  the Tern: {"talked down" if flag("IB_TALKED") else "fought"}')
    snap('brindle morning')
    scene(lambda: flag('IB_DONE'), 300)
    need('IB_DONE', 'the Brindle morning')
    warp_to(12, 4, 'tolle_1f')
    warp_to(7, 12, 'brindle')
    go(20, 30)
    p.talk_through('right', presses=60)                       # Teo: aboard
    for _ in range(60):
        if d.r16('world_on'):
            break
        d.tap('a', after=20)
    if not d.r16('world_on'):
        raise GameOver('did not board at Brindle')
    d.wait(60)

    sail('rime')
    play_tower(p)


def play_tower(p):
    """The Rime Light, from its landing (rime_isle) to CH6_END."""
    d, n, S = p.d, p.n, p.S
    go, warp_to, low, party, lv, snap = p.go, p.warp_to, p.low, p.party, p.lv, p.snap

    def flag(name):
        f = S['F_' + name]
        return bool(d.r8('flags', f // 8) & (1 << (f % 8)))

    def scene(until, limit=400):
        for _ in range(limit):
            if d.r8('spc_song') in p.FIGHT:
                p.battle()
                continue
            if until() and not n.busy():
                return True
            d.tap('a', after=30)
        n.finish()
        return until()

    def need(name, what):
        if not flag(name):
            raise GameOver(f'{what} did not happen (at {n.map_name()} {d.pos()})')

    def shrine(x, y, facing='up'):
        dx, dy = {'up': (0, 1), 'down': (0, -1), 'left': (1, 0), 'right': (-1, 0)}[facing]
        for _ in range(3):
            go(x + dx, y + dy)
            p.talk_through(facing, presses=60)
            if not low(99):
                return
        print('  (shrine did not heal)')

    # ---- the Rime Light ----
    scene(lambda: flag('R6_ARRIVED'), 200)
    snap('rime isle')
    shrine(23, 17)
    warp_to(17, 12, 'rime_1', 'up')
    scene(lambda: flag('R6_F1'), 100)
    def rest():
        # RNG drift (any audio timing change) can leave the party low after rime_1's
        # fights: walk back out to the isle's shrine rather than press on
        if not low(60):
            return
        print(f'  low on rime_1 (hp {[p.hp(m) for m in party()]}): back to the shrine')
        go(14, 24)
        d.step('down'); d.wait(80); n.finish()
        if n.map_name() != 'rime_isle':
            print(f'  (no way out from {n.map_name()} {d.pos()})')
            return
        shrine(23, 17)
        warp_to(17, 12, 'rime_1', 'up')

    def reach(x, y):
        for _ in range(8):                  # one fight at a time; rest when hurt
            if go(x, y, tries=1, careful=True) or d.pos() == (x, y):
                return
            rest()
        go(x, y)

    rest()
    reach(5, 14); p.talk_through('up')                        # brazier 1
    rest()
    reach(26, 16); p.talk_through('up')                       # brazier 2: the ice wall thaws
    need('R6_THAW', 'the thaw')
    p.open_cells('rime_1', [(x, y) for x in range(21, 25) for y in range(11, 14)] + [(22, 10), (23, 10)])   # copytiled in: nav can't see it
    warp_to(22, 10, 'rime_2', 'up')
    scene(lambda: flag('R6_F2'), 100)
    shrine(8, 20)
    go(22, 13)
    d.step('up'); d.wait(30)                                  # row 12: the seal
    scene(lambda: flag('R6_SEAL'), 300)
    need('R6_SEAL', 'the ice seal')
    p.open_cells('rime_2', [(x, y) for x in range(21, 24) for y in range(10, 12)])
    print(f'  alone: party {party()} lv {[lv(m) for m in party()]}')
    warp_to(22, 10, 'rime_3', 'up')
    scene(lambda: flag('R6_F3'), 100)
    shrine(13, 19)
    warp_to(4, 10, 'rime_top', 'up')
    scene(lambda: flag('R6_TOP'), 100)
    print(f'  before the Hoarfrost: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]}')
    go(10, 20)
    d.step('up'); d.wait(30)
    scene(lambda: flag('HOARFROST_BEATEN'), 600)
    need('HOARFROST_BEATEN', 'the Hoarfrost')
    go(17, 12); p.talk_through('up')                          # Liss's book: the last verse, the relighting
    scene(lambda: flag('CH6_END') and n.map_name() == 'tolle_2f', 600)
    need('RIME_LIT', 'the Rime relighting')
    need('CH6_END', 'the five lights')
    snap('rime lit')


if __name__ == '__main__':
    p = Play.from_state('build/ch6_lantern.state', 'build/ch6_lantern.rom', 'tools/emu/play_ch6_lantern.py')
    d = p.d
    ok = True
    try:
        play_rime(p)
        save_state(d, 'build/ch6_rime.state', 'build/ch6_rime.rom')
    except GameOver as e:
        ok = False
        print('stopped:', e)
        p.snap('STOPPED')
    p.report(ok, 'build/play_ch6_rime.png')
    sys.exit(0 if ok else 1)
