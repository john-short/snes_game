#!/usr/bin/env python3
"""The Veil Lantern section of the Chapter 6 playthrough (tools/maps/ch6_lantern.py).

play_lantern(p) plays it from the Gristle docking at Veil's south quay to the
Sable's landing party beaten: Veil under the guns, Solenne at the Academy
doors, the four mirror floors (each mirror is turned to the setting the
floor's one solution needs, read from build/gfx/lantern_rooms.json and
checked with the map script's own trace), Ambry on the Catalogue Stair, the
Prime Lens, the relighting and the fight in the Lantern Square.

It can be run on its own, from build/ch6_mire.state (the Mire lit): it walks
down the Mire, boards, sets IA_DONE (Interlude A is the Ch6 builder's), moves
the yacht near Veil and docks. Exit status 0 = the Lantern lit and the square
held (saves build/ch6_lantern.state).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'maps'))
from playkit import GameOver, save_state  # noqa: E402
from nav import ROOT  # noqa: E402

VEIL_DOCK = (604, 386)


def rooms():
    return json.load(open(os.path.join(ROOT, 'build', 'gfx', 'lantern_rooms.json')))


def solution(data, room):
    """The mirror flags (set = turned from default) that light every receiver."""
    import itertools
    import ch6_lantern as L
    pz = data[room + ':puzzle']
    names = sorted(pz['mirrors'])
    for bits in itertools.product((0, 1), repeat=len(names)):
        st = {m: pz['mirrors'][m][2] ^ b for m, b in zip(names, bits)}
        _, hits = L.trace(data, room, st)
        if hits >= set(pz['receivers']):
            return dict(zip(names, bits))
    raise GameOver(f'{room}: no mirror setting lights every receiver')


def play_lantern(p):
    d, n, S = p.d, p.n, p.S
    go, warp_to, low, party, lv = p.go, p.warp_to, p.low, p.party, p.lv
    data = rooms()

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
        grid = n.grid(n.map_name())
        for (dx, dy, face) in ((0, 1, 'up'), (-1, 0, 'right'), (1, 0, 'left'), (0, -1, 'down')):
            if 0 <= y + dy < len(grid) and 0 <= x + dx < len(grid[0]) and not grid[y + dy][x + dx]:
                yield x + dx, y + dy, face

    def use(x, y):
        """Walk next to cell (x, y) and press A at it."""
        for (sx, sy, face) in beside(x, y):
            if go(sx, sy):
                p.talk_through(face, presses=60)
                return True
        return False

    def shrine(x, y):
        for _ in range(3):
            use(x, y)
            if not low(99):
                return

    def floor(room):
        """Turn this floor's mirrors to the solution, then open the gate in the walker's grid."""
        pz = data[room + ':puzzle']
        want = solution(data, room)
        fl = floor_no = room.split('_')[1]
        for m in sorted(pz['mirrors']):
            mx, my, _ = pz['mirrors'][m]
            name = f'L6_{floor_no}_{m.upper()}'
            for _ in range(4):
                if flag(name) == bool(want[m]):
                    break
                use(mx, my)
            if flag(name) != bool(want[m]):
                raise GameOver(f'{room}: mirror {m} would not turn')
        need(f'L6_{fl}_OPEN', f'the {room} gate')
        grid = n.grid(room)
        for (x, y) in data[room + ':gate']:
            grid[y][x] = False
        print(f'  {room} solved {want}  lv {[lv(m) for m in party()]}')

    def heal_at(x, y):
        if low(75):
            shrine(x, y)

    # ---- Veil under the guns ----
    scene(lambda: flag('L6_ARRIVED'), 200)
    need('L6_ARRIVED', 'the Veil arrival')
    p.snap('veil under the guns')
    cross_canal(p, 'veil')                               # the quays -> over the Great Bridge -> the square
    go(23, 8)
    for _ in range(3):
        p.go(23, 7)                                      # the open doorway: Solenne, then "Climb?" -> yes
        scene(lambda: n.map_name() == 'lantern_1', 200)
        if n.map_name() == 'lantern_1':
            break
        go(23, 8)
    if n.map_name() != 'lantern_1':
        raise GameOver(f'the Academy doors did not lead up (at {n.map_name()} {d.pos()})')
    n.finish()
    # ---- floor 1 ----
    go(14, 26)
    scene(lambda: flag('L6_F1'), 60)
    p.snap('lantern floor 1')
    use(12, 27)                                          # Proctor Fenwick
    p.home = lambda: shrine(17, 27)
    heal_at(17, 27)
    floor('lantern_1')
    p.snap('lantern floor 1 solved')
    warp_to(14, 10, 'lantern_2', 'up')
    # ---- floor 2 ----
    p.home = lambda: shrine(18, 28)               # four mirrors to walk between: rest when low
    heal_at(18, 28)
    use(12, 16)
    floor('lantern_2')
    heal_at(18, 28)
    p.snap('lantern floor 2 solved')
    warp_to(14, 10, 'lantern_3', 'up')
    # ---- floor 3: Ambry ----
    go(14, 24)
    scene(lambda: flag('L6_AMBRY'), 200)
    need('L6_AMBRY', 'Ambry on the stair')
    p.home = lambda: shrine(14, 25)
    heal_at(14, 25)
    floor('lantern_3')
    p.snap('lantern floor 3 solved')
    warp_to(16, 10, 'lantern_4', 'up')
    # ---- floor 4: the Four Lights ----
    scene(lambda: flag('L6_F4'), 60)
    p.home = lambda: shrine(12, 27)
    heal_at(12, 27)
    floor('lantern_4')
    p.snap('lantern floor 4 solved')
    shrine(12, 27)                                   # full HP for the Prime Lens
    p.home = None
    warp_to(9, 10, 'lantern_top', 'up')
    # ---- the lantern room ----
    go(9, 26)
    p.snap('prime lens')
    go(9, 25)
    scene(lambda: flag('VEIL_LIT'), 700)
    need('PRIME_LENS_BEATEN', 'the Prime Lens fight')
    need('VEIL_LIT', 'the relighting')
    # ---- the Lantern Square ----
    scene(lambda: flag('L6_FRIGATE'), 500)
    need('L6_FRIGATE', 'the fight in the Lantern Square')
    p.snap('lantern lit, square held')


def cross_canal(p, to):
    """Walk over the Great Bridge between the square (`veil`) and the quays (`veil_quay`)."""
    d, n = p.d, p.n
    for _ in range(4):
        if n.map_name() == to:
            return
        if n.map_name() == 'veil':
            p.go(23, 21)
            d.step('down')
        else:
            p.go(23, 2)
            d.step('up')
        d.wait(60)
    if n.map_name() != to:
        raise GameOver(f'could not cross the canal to {to} (at {n.map_name()} {d.pos()})')


def leave_veil(p):
    """From the Lantern Square over the Great Bridge, down Sea Lane to the quay steps and aboard."""
    d, n = p.d, p.n
    cross_canal(p, 'veil_quay')
    p.go(25, 22)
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
    p.auto_heal_pct = 40                                   # patch up from the menu after a hard fight
    d, n = p.d, p.n
    ok = True
    try:
        # ch6_end.state: Interlude A done, the Mire lit, the party back aboard the yacht.
        print(f'  sailing to Veil from {d.r16("w_x") // 64},{d.r16("w_y") // 64}')
        d.wait(10)
        p.sail(*VEIL_DOCK)
        d.wait(60)
        n.finish()
        print(f'  ashore: {n.map_name()} {d.pos()}  lv {[p.lv(m) for m in p.party()]}')
        play_lantern(p)
        save_state(d, 'build/ch6_lantern.state', 'build/ch6_lantern.rom')
    except GameOver as e:
        ok = False
        print('stopped:', e)
        p.snap('STOPPED')
    p.report(ok, 'build/play_ch6_lantern.png')
    sys.exit(0 if ok else 1)
