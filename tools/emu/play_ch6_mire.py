#!/usr/bin/env python3
"""The Mire Light section of the Chapter 6 playthrough (tools/maps/ch6_mire.py).

play_mire(p) plays it from the Gristle docking at the Mire isle to MIRE_LIT:
the jetty scene, the three fog floors (nine marker lamps; each one raises its
sunken boards, which this file opens in the walker's grid from the tileset's
attributes), the feeding room, Mother Sallow, the Mire Mother and the
relighting. play_ch6.py calls it after the world-map sail; it can also be run
on its own, from build/ch6_end.state (Gale Rock lit): it walks down Gale Rock,
boards, moves the yacht onto the Sump (the real route comes with Interlude A),
docks at the Mire and plays it.

Exit status 0 = the Mire Light lit (saves build/ch6_mire.state).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
from playkit import GameOver, save_state  # noqa: E402
import mapc  # noqa: E402
from nav import BLOCK, ROOT  # noqa: E402

MIRE_DOCK = (444, 932)
ROOMS = json.load(open(os.path.join(ROOT, 'build', 'gfx', 'mire_rooms.json'))) if os.path.exists(
    os.path.join(ROOT, 'build', 'gfx', 'mire_rooms.json')) else {}


def play_mire(p):
    d, n, S = p.d, p.n, p.S
    go, warp_to, low, party, lv = p.go, p.warp_to, p.low, p.party, p.lv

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

    def beside(x, y):
        """A free cell next to (x, y) and the way to face from it."""
        grid = n.grid(n.map_name())
        for (dx, dy, face) in ((0, 1, 'up'), (-1, 0, 'right'), (1, 0, 'left'), (0, -1, 'down')):
            if 0 <= y + dy < len(grid) and 0 <= x + dx < len(grid[0]) and not grid[y + dy][x + dx]:
                yield x + dx, y + dy, face

    def shrine(x, y):
        for _ in range(3):
            for (sx, sy, face) in beside(x, y):
                if go(sx, sy):
                    p.talk_through(face, presses=60)
                    break
            if not low(99):
                return
        print('  (shrine did not heal)')

    def rise(room, g):
        """Open the risen boards of group g in the walker's grid (solid or not, from the tileset)."""
        s = mapc.parse(os.path.join(ROOT, 'assets', 'maps', f'{room}.map'))
        tsd = json.load(open(os.path.join(ROOT, 'build', 'gfx', f'ts_{s["tileset"][0]}.json')))
        grid = n.grid(room)
        for (x, y) in ROOMS[room + ':alts'][g]:
            c = mapc.cell_grid(room, [[f'{room}_{g}_{x}_{y}']], tsd)
            grid[y][x] = bool(c[0][0][2] & BLOCK)

    def light(room, g):
        """Walk next to marker post g and light it."""
        px, py = ROOMS[room + ':posts'][g]
        nm = 'M6_' + room[5:].upper() + g.upper()
        for _try in range(4):                         # a battle can eat the first try
            if _try and room in SHRINES and low(60):  # ... and leave the party hurt: heal before trying again
                shrine(*SHRINES[room])
            for (x, y, face) in beside(px, py):
                if go(x, y):
                    p.talk_through(face, presses=60)
                    break
            if flag(nm):
                break
        need(nm, f'the marker lamp {room} {g}')
        rise(room, g)
        print(f'  lit {room} {g}: fog {d.r8("fog_lv")}  lv {[lv(m) for m in party()]}')

    SHRINES = {'mire_1': (17, 29), 'mire_2': (19, 25), 'mire_3': (15, 25)}

    def heal_at(x, y):
        if not low(75):
            return
        down = sum(1 for m in party() if p.hp(m)[0] == 0)
        if down < 2:
            shrine(x, y)
            return
        # most of the party fell in the last fight (mire4 can do that at L31 on an unlucky roll): a player
        # would limp back to the shrine with revives; the bot has no field items, so it walks there with
        # encounters held off (logged), instead of failing the chain on the RNG
        print(f'  ({down} down: walking to the shrine with encounters held off)')
        e = d.e
        orig = e.run
        w, at = e.wram, S['enc_table']
        keep = (w[at], w[at + 1])

        def run(frames=1, buttons=None):
            if buttons is not None:
                e.set_buttons(*buttons)
            for _ in range(frames):
                w[at] = 0; w[at + 1] = 0
                orig(1)
        e.run = run
        try:
            shrine(x, y)
        finally:
            e.run = orig
            w[at], w[at + 1] = keep

    # ---- the isle ----
    scene(lambda: flag('M6_ARRIVED'), 200)
    need('M6_ARRIVED', 'the Mire jetty scene')
    p.snap('mire jetty')
    go(16, 26)
    p.talk_through('left', presses=40)                # Sister Wren (on the jetty)
    shrine(15, 11)
    warp_to(17, 10, 'mire_1', 'up')
    # ---- floor 1 ----
    scene(lambda: flag('M6_F1'), 100)
    p.snap('mire floor 1 (fog)')
    light('mire_1', 'a')
    heal_at(17, 29)
    light('mire_1', 'b')
    heal_at(17, 29)
    heal_at(17, 29)
    light('mire_1', 'c')
    heal_at(17, 29)                                   # a fight while lighting c can leave the party down
    go(26, 25); p.talk_through('down')                # the chest at the end of the false spur
    p.snap('mire floor 1 (clear)')
    shrine(17, 29)
    warp_to(15, 12, 'mire_2', 'up')
    # ---- floor 2 ----
    scene(lambda: flag('M6_F2'), 100)
    light('mire_2', 'a')
    heal_at(19, 25)
    light('mire_2', 'b')
    heal_at(19, 25)
    light('mire_2', 'c')
    scene(lambda: flag('M6_FEED'), 100)
    if not flag('M6_FEED'):                           # walk onto the well's island for the baskets
        go(14, 16); scene(lambda: flag('M6_FEED'), 100)
    p.snap('the feeding room')
    shrine(19, 25)
    warp_to(4, 12, 'mire_3', 'up')
    # ---- floor 3 ----
    scene(lambda: flag('M6_F3'), 100)
    go(13, 24)
    scene(lambda: flag('M6_SALLOW'), 200)
    need('M6_SALLOW', 'Mother Sallow on the third floor')
    light('mire_3', 'a')
    heal_at(15, 25)
    light('mire_3', 'b')
    heal_at(15, 25)
    light('mire_3', 'c')
    for _ in range(4):                                # heal, then walk to the stair; fights on the way: back again
        shrine(15, 25)
        go(13, 13)
        if not low(80):
            break
    print(f'before the Mire Mother: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]}')
    warp_to(13, 12, 'mire_top', 'up')
    # ---- the lamp room ----
    scene(lambda: flag('M6_TOP'), 100)
    go(9, 17)
    d.step('up'); d.wait(30)
    scene(lambda: flag('MIRE_LIT'), 700)
    need('MIRE_LIT', 'the Mire relighting')
    p.snap('mire lit')


def leave_mire(p):
    """Back down the tower to the jetty and aboard the Gristle."""
    d, n = p.d, p.n

    def rest(x, y):                                   # the floor's shrine lamp at (x, y), if anyone is hurt
        for _ in range(3):
            if not p.low(90):
                return
            p.go(x, y + 1)
            p.talk_through('up', presses=60)
    for _ in range(300):                              # the relight scene takes the party out to the isle
        if d.r8('spc_song') in p.FIGHT:
            p.battle()
            continue
        if n.map_name() == 'mire_isle' and not n.busy():
            break
        d.tap('a', after=30)
    if n.map_name() != 'mire_isle':
        raise GameOver(f'the Mire relight did not end on the isle (at {n.map_name()} {d.pos()})')
    rest(15, 11)
    p.go(17, 26)
    for _ in range(3):
        d.step('down')
        for _ in range(40):
            if d.r16('world_on'):
                break
            d.tap('a', after=20)
        if d.r16('world_on'):
            d.wait(60)
            return
    raise GameOver(f'could not board at {n.map_name()} {d.pos()}')


if __name__ == '__main__':
    from playkit import Play
    p = Play.from_state('build/ch6_end.state', 'build/ch6_end.rom', 'tools/emu/play_ch6.py')
    d, n = p.d, p.n
    ok = True
    try:
        # down from Gale Rock's lamp room and aboard
        p.warp_to(10, 23, 'gale_gallery', 'down')
        p.warp_to(3, 9, 'gale_2', 'down')
        p.warp_to(4, 23, 'gale_1', 'down')
        p.warp_to(14, 25, 'gale_isle', 'down')
        for _ in range(3):                                   # the isle's shrine lamp: heal before sailing
            p.go(12, 14)
            p.talk_through('up', presses=60)
            if not p.low(99):
                break
        p.go(17, 26)
        for _ in range(3):
            d.step('down')
            for _ in range(40):
                if d.r16('world_on'):
                    break
                d.tap('a', after=20)
            if d.r16('world_on'):
                break
        if not d.r16('world_on'):
            raise GameOver('could not board at Gale Rock')
        d.wait(60)
        print(f'  sailing to the Mire from {d.r16("w_x") // 64},{d.r16("w_y") // 64}')
        # Standalone only: the route from Gale Rock to the Sump belongs to Interlude A
        # (the storm sail), so the test puts the yacht on the Sump sand west of the
        # tower and sails the last stretch.
        w = d.e.wram
        for nm, v in (('w_x', 404 * 64), ('w_y', 932 * 64)):
            a = d.sym[nm]
            w[a], w[a + 1] = v & 255, v >> 8
        d.wait(10)
        p.sail(*MIRE_DOCK)
        d.wait(60)
        n.finish()
        print(f'  ashore: {n.map_name()} {d.pos()}  lv {[p.lv(m) for m in p.party()]}')
        play_mire(p)
        save_state(d, 'build/ch6_mire.state', 'build/ch6_mire.rom')
    except GameOver as e:
        ok = False
        print('stopped:', e)
        p.snap('STOPPED')
    p.report(ok, 'build/play_ch6_mire.png')
    sys.exit(0 if ok else 1)
