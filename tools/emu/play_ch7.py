#!/usr/bin/env python3
"""Chapter 7 playthrough (milestone 1): home after the five towers, down
through Gull Cave to the crack in the Hermit King's den, the drained deep
(gull_4), the Drowned Stair, the causeway, and the sluice halls' levers to
the gangway (C7_M1).

Chains from build/ch6_rime.state (play_ch6_rime.py: the Rime Light lit,
CH6_END, Mira at home in tolle_2f). Until the Rime Light is on dev it falls
back to build/ch6_lantern.state: it sets CH6_END and RIME_LIT by hand (the
only shortcut), boards at Veil and sails to Brindle.

Exit status 0 = the gangway reached (saves build/ch7_m1.state).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'maps'))
from playkit import GameOver, Play, save_state  # noqa: E402
from nav import ROOT  # noqa: E402

BRINDLE_DOCK = (268, 924)
PAD = 4                     # tools/maps/ch7.py pads the sluice halls by 4 rows


def play_gate(p):
    d, n, S = p.d, p.n, p.S
    go, warp_to, low, party, lv = p.go, p.warp_to, p.low, p.party, p.lv
    data = json.load(open(os.path.join(ROOT, 'build', 'gfx', 'gate_rooms.json')))

    def flag(name):
        f = S['F_' + name]
        return bool(d.r8('flags', f // 8) & (1 << (f % 8)))

    def need(name, what):
        if not flag(name):
            raise GameOver(f'{what} did not happen (at {n.map_name()} {d.pos()})')

    def beside(x, y):
        grid = n.grid(n.map_name())
        for (dx, dy, face) in ((0, 1, 'up'), (-1, 0, 'right'), (1, 0, 'left'), (0, -1, 'down')):
            if 0 <= y + dy < len(grid) and 0 <= x + dx < len(grid[0]) and not grid[y + dy][x + dx]:
                yield x + dx, y + dy, face

    def use(x, y):
        for (sx, sy, face) in beside(x, y):
            if go(sx, sy):
                p.talk_through(face, presses=60)
                return True
        raise GameOver(f'could not reach {x},{y} on {n.map_name()} from {d.pos()}')

    def shrine(x, y):
        for _ in range(3):
            use(x, y)
            if not low(99):
                return

    def heal_at(x, y):
        if low(75):
            shrine(x, y)

    def scene(limit=200):
        for _ in range(limit):
            if d.r8('spc_song') in p.FIGHT:
                p.battle()
                continue
            if not n.busy():
                return
            d.tap('a', after=30)

    p.home_pct = 60             # the Gate's packs hit hard: go back to a lamp early
    # ---- the den: the crack ----
    go(17, 14)
    d.step('up')
    d.wait(60)
    scene()
    d.wait(60)
    scene()
    if n.map_name() != 'gull_4':
        raise GameOver(f'the crack did not open (at {n.map_name()} {d.pos()})')
    print(f'  the deep  lv {[lv(m) for m in party()]}')

    # ---- gull_4 ----
    p.home = lambda: shrine(20, 11)
    shrine(20, 11)
    warp_to(17, 31, 'gate_stair') or warp_to(16, 31, 'gate_stair')
    scene()
    p.snap('drowned stair')

    # ---- the Drowned Stair ----
    p.home = lambda: shrine(22, 27)
    heal_at(22, 27)
    warp_to(13, 39, 'gate_causeway') or warp_to(14, 39, 'gate_causeway')
    scene()
    p.snap('causeway')

    # ---- the causeway ----
    p.home = lambda: shrine(21, 18)
    shrine(21, 18)
    use(10, 13)                                  # the marine: let him go home
    warp_to(8, 8, 'gate_sluice') or warp_to(9, 8, 'gate_sluice')
    scene()
    p.snap('sluice halls')

    # ---- the sluice halls ----
    def sluice_home():
        # the shrine by the gangway, while the risen walks still lead back to it
        for (sx, sy) in ((21, 30 + PAD), (4, 21 + PAD)):
            try:
                shrine(sx, sy)
                return
            except GameOver:
                pass
        print(f'  (no way back to a sluice shrine from {d.pos()})')

    p.home = sluice_home
    heal_at(21, 30 + PAD)
    alts = data['gate_sluice:alts']

    mt = json.load(open(os.path.join(ROOT, 'build', 'gfx', 'ts_gate_hi.json')))['metatiles']

    def opened(g):
        # the risen slabs: open only the cells the copied metatile leaves walkable
        p.open_cells('gate_sluice', [(x, y + PAD) for (x, y) in alts[g + '1']
                                     if not mt[f'gate_sluice_{g}1_{x}_{y}'][2] & 1])

    def sunk(g):
        # a walk going back under: its cells are water again in the walker's grid
        grid = n.grid('gate_sluice')
        for (x, y) in alts[g + '1']:
            grid[y + PAD][x] = True

    lev = {k: (x, y + PAD) for k, (x, y) in data['gate_sluice:levers'].items()}
    use(*lev['1'])
    need('G7_SW', 'the west walk rising')
    opened('w')
    use(*lev['2'])
    need('G7_SE', 'the east walk rising')
    sunk('w')                                    # Turn: the west walk goes under as the east one rises
    opened('e')
    use(*lev['3'])
    need('G7_SN', 'the north walk rising')
    opened('n')
    go(17, 11 + PAD)
    scene()
    need('C7_M1', 'the gangway')
    p.snap('gangway')
    print(f'  the gangway  lv {[lv(m) for m in party()]}')


def from_lantern(p):
    """The fallback start: ch6_lantern.state (the Lantern lit, in the square)."""
    from play_ch6_lantern import leave_veil
    d, n, S = p.d, p.n, p.S
    for name in ('CH6_END', 'RIME_LIT'):
        if 'F_' + name in S:
            f = S['F_' + name]
            d.e.wram[S['flags'] + f // 8] |= 1 << (f % 8)
    leave_veil(p)
    p.sail(*BRINDLE_DOCK)
    d.wait(60)
    n.finish()
    if n.map_name() != 'brindle':
        raise GameOver(f'docked at {n.map_name()}, not Brindle')
    # the Rime Light path wakes at home (c7_home heals); this one rests at the inn
    p.warp_to(25, 7, 'inn')
    p.go(11, 8)                                       # Rhee, behind her bar
    p.talk_through('up', presses=60)
    p.warp_to(7, 12, 'brindle')


def to_den(p):
    """Brindle (anywhere) -> the lighthouse trapdoor -> Gull Cave -> the den."""
    n, warp_to = p.n, p.warp_to
    if n.map_name() == 'tolle_2f':
        warp_to(*_door('tolle_2f', 'tolle_1f'))
    if n.map_name() == 'tolle_1f':
        warp_to(*_door('tolle_1f', 'brindle'))
    warp_to(41, 7, 'lh_base')
    warp_to(3, 8, 'gull_1')
    warp_to(33, 27, 'gull_2') or warp_to(34, 27, 'gull_2')
    p.open_cells('gull_2', [(x, y) for x in range(29, 32) for y in (21, 22)])   # the cut, drained in Ch1 (g2_init)
    warp_to(21, 30, 'gull_3') or warp_to(22, 30, 'gull_3')
    warp_to(19, 29, 'gull_boss') or warp_to(20, 29, 'gull_boss')


def _door(src, dest):
    """The first warp cell on map `src` that leads to `dest` (from its .map file)."""
    import mapc
    s = mapc.parse(os.path.join(ROOT, 'assets', 'maps', f'{src}.map'))
    for w in s.get('warps', []):
        parts = w.split()
        if parts[2] == dest:
            return int(parts[0]), int(parts[1]), dest
    raise GameOver(f'no warp from {src} to {dest}')


if __name__ == '__main__':
    rime = os.path.exists(os.path.join(HERE, 'play_ch6_rime.py'))
    if rime:
        p = Play.from_state('build/ch6_rime.state', 'build/ch6_rime.rom', 'tools/emu/play_ch6_rime.py')
    else:
        p = Play.from_state('build/ch6_lantern.state', 'build/ch6_lantern.rom', 'tools/emu/play_ch6_lantern.py')
    p.auto_heal_pct = 40                          # patch up from the menu after a hard fight
    d, n = p.d, p.n
    ok = True
    try:
        if rime:
            for _ in range(60):                  # the wake-up scene at home (s6_tolle_init, c7_home)
                if not n.busy():
                    break
                d.tap('a', after=30)
        else:
            from_lantern(p)
        print(f'  Brindle: {n.map_name()} {d.pos()}  lv {[p.lv(m) for m in p.party()]}')
        to_den(p)
        play_gate(p)
        save_state(d, 'build/ch7_m1.state', 'build/ch7_m1.rom')
    except GameOver as e:
        ok = False
        print('stopped:', e)
        p.snap('STOPPED')
    p.report(ok, 'build/play_ch7.png')
    sys.exit(0 if ok else 1)
