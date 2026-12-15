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
from playkit import Detour, GameOver, Play, save_state  # noqa: E402
from drive import Driver  # noqa: E402
from nav import Nav  # noqa: E402
from nav import ROOT  # noqa: E402

BRINDLE_DOCK = (268, 924)
PAD = 5                     # tools/maps/ch7.py SLUICE_PAD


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
    use(*lev['3'])                               # Lock: the water runs off east through Turn
    need('G7_L3', 'the lock shutting')
    use(*lev['2'])                               # back over the east walk: undo Turn
    need('G7_SN', 'the north walk rising')
    sunk('e')
    opened('w')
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
    if n.map_name() != 'brindle_bay':
        raise GameOver(f'docked at {n.map_name()}, not Brindle')
    p.warp_to(20, 2, 'brindle')                       # up the harbour stair into the village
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
    if n.map_name() == 'brindle_bay':
        warp_to(20, 2, 'brindle')                     # up the harbour stair
    warp_to(41, 7, 'lh_base')
    warp_to(3, 8, 'gull_1')
    warp_to(33, 27, 'gull_2') or warp_to(34, 27, 'gull_2')
    p.open_cells('gull_2', [(x, y) for x in range(29, 32) for y in (21, 22)])   # the cut, drained in Ch1 (g2_init)
    warp_to(21, 30, 'gull_3') or warp_to(22, 30, 'gull_3')
    warp_to(19, 29, 'gull_boss') or warp_to(20, 29, 'gull_boss')


def play_meridian(p):
    """Milestone 2: the gangway, the gun deck (Brask), the stern battery, the
    quarterdeck (Corvane), the Gate's mouth camp (C7_END)."""
    d, n, S = p.d, p.n, p.S
    go, warp_to, low = p.go, p.warp_to, p.low

    def flag(name):
        f = S['F_' + name]
        return bool(d.r8('flags', f // 8) & (1 << (f % 8)))

    def need(name, what):
        if not flag(name):
            raise GameOver(f'{what} did not happen (at {n.map_name()} {d.pos()})')

    def scene(limit=300):
        for _ in range(limit):
            if d.r8('spc_song') in p.FIGHT:
                p.battle()
                continue
            if not n.busy():
                return
            d.tap('a', after=30)

    def shrine_heal(x, y):
        for _ in range(3):
            if go(x, y + 1):
                p.talk_through('up', presses=60)
            if not low(99):
                return

    if n.map_name() == 'gate_sluice':
        warp_to(17, 11 + PAD, 'gate_meridian_1', then='up')
    scene()
    print(f'  gun deck: {d.pos()}')
    # Brask on the quarterdeck ladder (28, 13): talk from below (the deck grew 8 cells west for her bow)
    for _ in range(3):
        if go(28, 14):
            p.talk_through('up', presses=80)
        if flag('G7_DECK'):
            break
    need('G7_DECK', 'Brask standing his marines down')
    shrine_heal(15, 16)
    # the hold: down the grate (26-27, 14), lay Mattock and Varley to rest, the Starwater chest
    for _ in range(3):
        if go(26, 15):
            p.talk_through('up', presses=40)
        if n.map_name() == 'gate_meridian_hold':
            break
    if n.map_name() != 'gate_meridian_hold':
        raise GameOver(f'the grate did not open (at {n.map_name()} {d.pos()})')
    scene()
    for _ in range(3):
        if go(9, 12):                            # Mattock stands at (8, 12)
            p.talk_through('left', presses=120)
        scene(400)
        if flag('G7_HOLD'):
            break
    need('G7_HOLD', 'the drowned marines in the hold')
    print(f'  hold: drowned marines laid to rest, lv {[p.lv(m) for m in p.party()]}')
    if go(19, 13):
        p.talk_through('right')
    warp_to(12, 9, 'gate_meridian_1', then='up')
    scene()
    shrine_heal(15, 16)
    # the stern battery, across the ladder foot (38, 14-15)
    for _ in range(4):                          # a random fight on the way can eat the step
        go(36, 15)
        try:
            d.step('right')
        except Detour:                          # (or send the bot home first)
            continue
        d.wait(40)
        scene(400)
        if flag('C7_GUNS'):
            break
    need('C7_GUNS', 'the stern battery')
    print(f'  battery beaten: lv {[p.lv(m) for m in p.party()]}')
    shrine_heal(15, 16)
    warp_to(37, 15, 'gate_meridian_top', then='right')
    scene()
    # the duel: the lamp's foot
    for _ in range(4):
        go(10, 15)
        d.step('right')
        d.wait(40)
        scene(600)
        if flag('C7_DUEL'):
            break
    need('C7_DUEL', 'the duel with Corvane')
    for _ in range(60):
        if n.map_name() == 'gate_mouth' and not n.busy():
            break
        if d.r8('spc_song') in p.FIGHT:
            p.battle()
        d.tap('a', after=30)
    scene(400)
    need('C7_END', 'the camp at the Gate\'s mouth')
    print(f'  camp: {n.map_name()} {d.pos()} lv {[p.lv(m) for m in p.party()]}')
    p.buy('Deepwater Fork', 'Lantern Edge', 'Gunner Coat', 'Abyssal Mail', 'Sea Salve', 'Sea Salve',
          'Deep Tonic', 'Deep Tonic')                                          # the sutler (gate_camp)


def _door(src, dest):
    """The first warp cell on map `src` that leads to `dest` (from its .map file)."""
    import mapc
    s = mapc.parse(os.path.join(ROOT, 'assets', 'maps', f'{src}.map'))
    for w in s.get('warps', []):
        parts = w.split()
        if parts[2] == dest:
            return int(parts[0]), int(parts[1]), dest
    raise GameOver(f'no warp from {src} to {dest}')


def standalone_m2():
    """LS_CH7_M2=1: a New Game set up as the sluice halls leave the party (play_ch8's fixture at L40),
    warped onto the gangway: tests milestone 2 without the whole chain."""
    import play_ch8 as P8
    P8.LEVEL = int(os.environ.get('CH7_LEVEL') or 40)
    P8.GEAR[3] = ('Sea Carbine', 'Officer Coat', 'Gull Feather')
    P8.GEAR[0] = ('Keeper Blade', 'Coral Mail', 'Anchor Pin')
    d = Driver()
    n = Nav(d)
    p = Play(d, n)
    d.wait(200)
    d.tap('start', after=30)
    d.tap('a', after=60)
    n.finish(limit=200)
    P8.setup_party(p)
    for f in ('CH6_END', 'C7_HOME', 'C7_M1', 'G7_MARINE'):
        P8.setflag(p, f)
    p.f0 = p.frames()
    P8.warp(p, 'gate_meridian_1', 24, 21, 'up')
    return p


if __name__ == '__main__' and os.environ.get('LS_CH7_M2'):
    p = standalone_m2()
    p.auto_heal_pct = 40
    ok = True
    try:
        play_meridian(p)
        save_state(p.d, 'build/ch7.state', 'build/ch7.rom')
    except GameOver as e:
        ok = False
        print('stopped:', e)
        p.snap('STOPPED')
    p.report(ok, 'build/play_ch7.png')
    sys.exit(0 if ok else 1)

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
        play_meridian(p)
        save_state(d, 'build/ch7.state', 'build/ch7.rom')
    except GameOver as e:
        ok = False
        print('stopped:', e)
        p.snap('STOPPED')
    p.report(ok, 'build/play_ch7.png')
    sys.exit(0 if ok else 1)
