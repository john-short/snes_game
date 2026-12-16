#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 5 (the Shoals and Fort Corvane) in
the emulator.

Continues from the end of Chapter 4 (build/ch4_end.state: on the Shoals after
Solenne's send-off; play_ch4.py is run first if the state is missing or
stale). Crosses the Shoals by the marker road (shrine, picket), is caught by
the Argus at the gate, sits through the interview and Tamsin's rescue, frees
Osk (kennels) and Pell (chart room), rests at Tamsin's bunk, takes the
armoury, raises the gate-open signal, beats Commodore Vash for the Cell Key,
finds Hob in the oubliette, beats the Argus (Mira, Pell and Tamsin; Osk stays
with Hob), walks the north wall under the broken beam to the turret lever and
reaches the sea-gate.
Exit status 0 = reached the end of the chapter (saves build/ch5_end.state).

Run from the repo root after a plain build:  python3 tools/emu/play_ch5.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, GameOver, save_state  # noqa: E402
import playkit  # noqa: E402

p = Play.from_state('build/ch4_end.state', 'build/ch4_end.rom', 'tools/emu/play_ch4.py')
d, n, S = p.d, p.n, p.S
go, warp_to, snap, low, party, lv = p.go, p.warp_to, p.snap, p.low, p.party, p.lv
p.auto_heal_pct = 40     # patch up from the menu after a fight (the Shoals' three-fight stretch wiped a worn party)


def flag(name):
    f = S['F_' + name]
    return bool(d.r8('flags', f // 8) & (1 << (f % 8)))


def scene(until, limit=300):
    """Tap through a scene until `until()` is true and the field is idle."""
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


def shrine(x, y):
    for _ in range(4):
        go(x + 1, y); p.talk_through('left')       # from the east: the rock ring closes the south side
        if not low(99):
            return
    print('  (shrine did not heal)')


def bunk():
    """Tamsin's bunk in the barracks: heal and save (walks there from the yard)."""
    here = n.map_name()
    if here == 'fort_yard':
        # the beam sweeps the barracks door (no shadow there): since the repeat catch is one line and a
        # fight (cutscene review r17), four tries could all end in catches
        warp_to(10, 22, 'fort_barracks', 'up', tries=10)
    if n.map_name() != 'fort_barracks':
        print(f'  (bunk: not reachable from {here})')
        return
    for _ in range(3):
        go(28, 10); p.talk_through('up', presses=60)
        if not low(99):
            break
    warp_to(15, 16, 'fort_yard', 'down')


def grind_yard(target, limit=600):
    """Walk the yard's south half until everyone is at `target`; rest at the bunk."""
    if playkit.NOGRIND:
        return
    t0 = time.time()
    p.home = bunk
    while min(lv(m) for m in party()) < target and time.time() - t0 < limit:
        if not (go(14, 24, careful=True) and go(34, 24, careful=True)) or low(55):
            bunk()
    p.home = None
    print(f'grind done: lv {[lv(m) for m in party()]} after {p.stats["battles"]} battles')


ok = True
try:
    n.finish()
    # ---- the Shoals ----
    if n.map_name() != 'shoals':
        scene(lambda: n.map_name() == 'shoals' and flag('S5_INTRO'))
    snap('the shoals')
    print(f'start: lv {[lv(m) for m in party()]} at {d.pos()}')
    p.home = lambda: shrine(44, 32)
    p.home_pct = 50
    shrine(44, 32)
    go(14, 22); p.talk_through('left')                   # the Kestrel's cairn
    go(16, 24); p.talk_through('up')                     # chest by the cutter
    # the Kestrel's cabin (side area): the nest fight, the log (KESTREL_LOG), the chest
    warp_to(11, 20, 'kestrel', 'up')
    go(8, 6)                                             # crosses the nest trigger (row 7): a fight
    n.finish()
    go(8, 6); p.talk_through('up')                       # the log on the captain's table
    go(12, 8); p.talk_through('right')                   # the chest by the hull
    if not flag('KESTREL_LOG'):
        print('  (the Kestrel log was not read)')
    warp_to(7, 10, 'shoals', 'down')
    shrine(44, 32)
    go(37, 13)
    go(30, 3)
    p.home = None
    warp_to(30, 1, 'fort_gate', 'up')
    # ---- the gate: the Argus finds them ----
    snap('fort gate')
    go(17, 16)
    d.step('up'); d.wait(30)
    scene(lambda: flag('TAMSIN_JOINED'), 500)
    need('TAMSIN_JOINED', 'the capture, interview and Tamsin scenes')
    snap('tamsin joins')
    print(f'party now {party()} lv {[lv(m) for m in party()]}')
    # ---- the cells: out of Mira's cell, the kennels ----
    p.open_cells('fort_cells_1', [(4, 8), (4, 9)])
    go(4, 10)
    warp_to(30, 8, 'fort_kennels', 'up')
    go(19, 6)
    print(f'  field heal before the kennel fight: {p.field_heal()} dose(s)')   # a set fight, no retreat
    p.talk_through('up', presses=60)
    scene(lambda: flag('OSK_FREED'))
    need('OSK_FREED', 'Osk')
    snap('osk freed')
    warp_to(12, 14, 'fort_cells_1', 'down')
    warp_to(34, 12, 'fort_yard', 'right')
    # ---- the yard: the chart room and Pell ----
    go(2, 18)
    scene(lambda: flag('YARD_SEEN'))
    snap('the yard')
    if low(60):
        bunk()                                            # rest before the chart room's set fight
    warp_to(7, 9, 'fort_chartroom', 'up')
    go(12, 13)
    print(f'  field heal before the chart room fight: {p.field_heal()} dose(s)')
    d.step('up'); d.wait(30)
    scene(lambda: flag('PELL_FREED'))
    need('PELL_FREED', 'Pell')
    snap('pell freed')
    go(12, 14)
    warp_to(12, 14, 'fort_yard', 'down')
    # ---- barracks: the roster, Tamsin's bunk ----
    warp_to(10, 22, 'fort_barracks', 'up')
    go(11, 4); p.talk_through('up')                      # the roster: today's code
    go(28, 10); p.talk_through('up', presses=80)         # Tamsin's bunk (Osk and Tamsin), heal, save
    p.buy('Deep Tonic', 'Deep Tonic', 'Deep Tonic', 'Deep Tonic', 'Tide Draught')   # Tamsin's sea chest (shop kestrel)
    warp_to(15, 16, 'fort_yard', 'down')
    # ---- armoury ----
    warp_to(37, 22, 'fort_armoury', 'up')
    go(10, 11)
    d.step('up'); d.wait(30)
    scene(lambda: flag('DRONE_BEATEN'))
    for (x, y, f) in ((3, 8, 'down'), (18, 8, 'down'), (11, 6, 'up')):
        go(x, y); p.talk_through(f)
    p.auto_equip()
    warp_to(10, 12, 'fort_yard', 'down')
    bunk()
    grind_yard(21)
    # ---- the signal tower ----
    go(39, 14)
    warp_to(39, 13, 'fort_signal_1', 'up')
    scene(lambda: flag('SIG_SEEN'))
    warp_to(14, 9, 'fort_signal_2', 'right')
    code = (3, 0, 4) if flag('CODE2') else (4, 1, 2)
    for k in code:
        go((5, 7, 9, 11, 13)[k], 7)
        p.talk_through('up', presses=60)
        scene(lambda: True)
    need('SIGNAL_DONE', 'the gate-open signal')
    snap('signal raised')
    warp_to(4, 10, 'fort_signal_top', 'left')
    scene(lambda: flag('MERIDIAN_SEEN'))
    go(13, 8); p.talk_through('right')                   # the telescope
    warp_to(4, 10, 'fort_signal_2', 'left')
    warp_to(15, 10, 'fort_signal_1', 'right')
    warp_to(9, 16, 'fort_yard', 'down')
    bunk()
    grind_yard(25)          # off by default (playkit.NOGRIND); PLAY_GRIND=1 runs it
    bunk()
    # ---- the keep: Vash ----
    warp_to(23, 9, 'fort_keep_1', 'up')
    scene(lambda: flag('KEEP_SEEN'))
    go(22, 5); p.talk_through('up')                      # the keeper's portrait
    go(29, 11)
    print(f'before Vash: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]}')
    d.step('right'); d.wait(30)
    scene(lambda: flag('VASH_BEATEN'))
    need('VASH_BEATEN', 'the Vash fight')
    snap('vash beaten')
    go(16, 22)
    warp_to(16, 22, 'fort_yard', 'down')
    bunk()
    # ---- the oubliette: Hob ----
    warp_to(1, 18, 'fort_cells_1', 'left')
    go(31, 15)
    d.step('down'); d.wait(30)
    scene(lambda: flag('GRATE_OPEN'))
    need('GRATE_OPEN', 'the grate')
    p.open_cells('fort_cells_1', [(31, 17)])
    warp_to(31, 17, 'fort_cells_2', 'down')
    for _ in range(3):                                    # a fight on (16, 10) can eat the step down
        go(16, 10)
        d.step('down'); d.wait(30)
        scene(lambda: flag('HOB_FREED'))
        if flag('HOB_FREED'):
            break
    need('HOB_FREED', 'the Hob scene')
    snap('hob')
    warp_to(4, 1, 'fort_cells_1', 'up')
    warp_to(34, 12, 'fort_yard', 'right')
    # ---- the Argus ----
    print(f'before the Argus: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]}')
    for attempt in range(3):
        # a lost Argus fight puts the party back in the passage mouth, healed (the fight can be lost);
        # the bot's loss check reads the field HP, which the retry has already restored, so look at the flag
        go(2, 18)
        d.step('right'); d.wait(30)
        scene(lambda: flag('ARGUS_BROKEN'))
        if flag('ARGUS_BROKEN'):
            break
        print(f'  ** the Argus fight was lost (attempt {attempt + 1}/3): walking in again')
    need('ARGUS_BROKEN', 'the Argus fight')
    snap('argus broken')
    # the broken beam still sweeps: up the west wall (out of its reach), then
    # along the north wall (its own shadow) to the turret stair by the keep door
    for _ in range(4):
        go(2, 10); go(21, 9); go(22, 9)            # the stair's trigger: Yes, then three held-A hauls
        for _ in range(160):                       # hold A (the haul bar), tap through the text between
            if flag('ARGUS_BEATEN') and not n.busy():
                break
            d.e.set_buttons('a'); d.e.run(40); d.e.set_buttons(); d.e.run(4)
        scene(lambda: flag('ARGUS_BEATEN'))
        if flag('ARGUS_BEATEN'):
            break
    need('ARGUS_BEATEN', 'the lever')
    snap('argus beaten')
    # ---- the sea-gate ----
    go(46, 13)
    d.step('right'); d.wait(80)               # the sea-gate scene ends with the walk home (warp tolle_2f)
    scene(lambda: flag('CH5_END') and n.map_name() == 'tolle_2f')
    snap('end of chapter 5')
    need('CH5_END', 'the chapter 5 ending')
    save_state(d, 'build/ch5_end.state', 'build/ch5_end.rom')
except GameOver as e:
    ok = False
    print('stopped:', e)
    snap('STOPPED')

p.report(ok, 'build/play_ch5.png')
sys.exit(0 if ok else 1)
