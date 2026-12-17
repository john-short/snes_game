#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 3 (the Sunken Abbey) in the emulator.

Continues from the end of Chapter 2 (build/ch2_end.state, written by
play_ch2.py for the same ROM; play_ch2 is run first if the state is missing
or stale). It does NOT grind: it walks the abbey the way a player would
(every room, the optional refectory and ossuary for their chests) and fights
whatever it meets, so a pass means the natural route is fair.
Route: the Tidewife camp; the chapter house (daybook, writ); the scriptorium
(hymn, ringer's manual, the key and the scribes); the refectory (Novice Ama);
the nave (acolytes); the belfry (deep, bright, between); the crypt (snuffers);
the ossuary; the bell vault (lamp, Bellwraith, the Abbess); the ending.
Exit status 0 = reached the end of the chapter (saves build/ch3_end.state).

Run from the repo root after a plain build:  python3 tools/emu/play_ch3.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, GameOver, save_state  # noqa: E402

p = Play.from_state('build/ch2_end.state', 'build/ch2_end.rom', 'tools/emu/play_ch2.py')
d, n, S = p.d, p.n, p.S
go, warp_to, snap, low, party, lv = p.go, p.warp_to, p.snap, p.low, p.party, p.lv
p.auto_heal_pct = 40     # patch up from the menu after a fight, as a player would (a worn pair walked into the refectory and wiped)


def checkpoint(name):
    """With CH3_STATES=1, save a state per checkpoint to build/ch3_<name>.state (for debugging)."""
    if os.environ.get('CH3_STATES'):
        open(f'build/ch3_{name}.state', 'wb').write(d.e.save_state())


def court_rest():
    go(26, 34); p.talk_through('up')
    p.stats['inn'] += 1


def talk_fight(facing, presses=60):
    """Talk to what's in front, tapping through text and any fight it starts."""
    n.talk(facing, 1, 50)
    for _ in range(presses):
        if d.r8('spc_song') in p.FIGHT:
            p.battle()
            continue
        if not n.busy():
            break
        d.tap('a', after=30)
    n.finish()


def flag(name):
    f = S['F_' + name]
    return d.r8('flags', f // 8) & (1 << (f % 8))


def shrine(x, y):
    """A keeper's lamp NPC at (x, y): stand below it, heal and save."""
    for _ in range(4):
        go(x, y + 1); p.talk_through('up')
        if not low(99):
            return
    print('  (shrine did not heal)')


def home_at(x, y):
    """From now on, walk back to the lamp at (x, y) whenever someone is low
    (only while on the lamp's map)."""
    where = n.map_name()
    p.home = lambda: shrine(x, y) if n.map_name() == where else None




ok = True
try:
    n.finish()
    snap('the abbey court')
    print(f'arrival: lv {[lv(m) for m in party()]}')
    # ---- the Tidewife camp ----
    go(20, 33); n.finish()
    go(21, 26); p.talk_through('right')
    snap('mother sallow')
    go(14, 32); p.talk_through('up')                     # Sister Wren
    p.buy('Reef Sabre', 'Whaler Spear', 'Scale Jerkin', 'Scale Jerkin', 'Strong Tonic', 'Strong Tonic', 'Clean Locket')   # the abbey trader
    court_rest()
    # ---- the cloister, the chapter house, the scriptorium ----
    warp_to(35, 12, 'abbey_cloister', 'up')
    snap('the cloister')
    shrine(4, 22)
    home_at(4, 22)
    warp_to(6, 5, 'abbey_chapter', 'up')
    snap('the chapter house')
    go(13, 8); p.talk_through('up')                      # the daybook
    go(11, 8); p.talk_through('up')                      # the writ
    shrine(17, 6)                                        # the Abbess's lamp
    home_at(17, 6)
    warp_to(20, 6, 'abbey_scriptorium', 'up')
    snap('the scriptorium')
    go(23, 8); p.talk_through('up')                      # the hymn
    go(12, 12); p.talk_through('up')                     # the ringer's manual
    if low(80):
        warp_to(4, 6, 'abbey_chapter', 'up')
        shrine(17, 6)
        warp_to(20, 6, 'abbey_scriptorium', 'up')
    go(25, 11); talk_fight('up')                         # the key, and the scribes
    for _ in range(3):                                   # a fight on the way can eat the talk
        if flag('RINGER_KEY'):
            break
        d.wait(60); n.finish()
        go(25, 11); talk_fight('up')
    if not flag('RINGER_KEY'):
        raise GameOver('no ringer key')
    go(26, 7); p.talk_through('up')                      # chests
    go(3, 14); p.talk_through('down')
    warp_to(4, 6, 'abbey_chapter', 'up')
    shrine(17, 6)
    go(3, 17); p.talk_through('down')                    # chest
    warp_to(12, 20, 'abbey_cloister', 'down')
    shrine(4, 22)
    # ---- the refectory: Novice Ama, chests ----
    warp_to(27, 5, 'abbey_refectory', 'up')
    snap('the refectory')
    go(25, 4); p.talk_through('up')
    go(23, 4); p.talk_through('up')
    go(3, 11); p.talk_through('up')
    go(26, 14); p.talk_through('up')
    warp_to(14, 16, 'abbey_cloister', 'down')
    shrine(4, 22)
    go(29, 22); p.talk_through('up')
    # ---- the nave: the entranced acolytes ----
    warp_to(17, 5, 'abbey_nave', 'up')
    p.home = None
    checkpoint('nave')
    go(15, 33); n.finish()
    for _ in range(40):
        if d.r8('spc_song') in p.FIGHT:
            p.battle()
            break
        if not n.busy():
            break
        d.tap('a', after=20)
    n.finish()
    snap('the nave')
    shrine(11, 36)
    home_at(11, 36)
    go(25, 31); p.talk_through('right')                  # the drowned crypt stair (hint)
    shrine(11, 36)
    # ---- the belfry: the deep bell, the bright one, the one between ----
    p.home = None
    warp_to(2, 31, 'abbey_belfry', 'up')
    snap('the belfry')
    shrine(4, 12)
    for (x, y) in ((9, 9), (4, 10), (18, 9)):          # ropes under the great, treble and middle bells
        go(x, y); talk_fight('up')
    if not flag('CRYPT_DRAINED'):
        raise GameOver('the bells did not drain the crypt')
    go(14, 11); p.talk_through('up')                     # the cracked bell, after
    warp_to(12, 16, 'abbey_nave', 'down')
    checkpoint('drained')
    shrine(11, 36)
    home_at(11, 36)
    # ---- the crypt, the ossuary ----
    p.open_cells('abbey_nave', [(26, 30), (27, 30)])
    p.home = None
    warp_to(26, 31, 'abbey_crypt', 'up')
    home_at(34, 24)                                      # crypt fights: retreat to the crypt lamp
    snap('the crypt')
    go(22, 15); p.talk_through('up')                     # the Admiralty snuffers
    go(26, 15); p.talk_through('right')                  # the chest with the seal
    snap('the snuffers')
    shrine(34, 24)
    home_at(34, 24)
    warp_to(6, 9, 'abbey_ossuary', 'up')
    snap('the ossuary')
    p.home = None
    for (x, y, f) in ((14, 4, 'up'), (3, 7, 'up'), (26, 7, 'up'), (15, 6, 'up')):   # plaque, chests
        if low(75):                                      # a dead end: back to the crypt lamp
            warp_to(15, 22, 'abbey_crypt', 'down')
            shrine(34, 24)
            warp_to(6, 9, 'abbey_ossuary', 'up')
        go(x, y); p.talk_through(f)
    warp_to(15, 22, 'abbey_crypt', 'down')
    shrine(34, 24)
    p.home = None
    # ---- the bell vault ----
    warp_to(17, 29, 'abbey_vault', 'down')
    shrine(15, 5)
    print(f'before boss: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]} '
          f'tonics {d.r8("inventory", S["ITEM_TONIC"])}+{d.r8("inventory", S["ITEM_STRONG_TONIC"])}')
    go(12, 10)
    d.step('down'); d.wait(60)
    for _ in range(60):
        if d.r8('spc_song') in p.FIGHT:
            p.battle()
            break
        d.tap('a', after=20)
    n.finish()
    snap('after the bellwraith')
    go(11, 18); p.talk_through('left', presses=60)       # the Abbess
    d.wait(120); n.finish()
    # the court scene, out through the sea-gate onto the pilgrim road
    for _ in range(400):
        if n.map_name() == 'pilgrim_road' and not n.busy():
            break
        d.tap('a', after=30)
    n.finish()
    snap('end of chapter 3 (the pilgrim road)')
    if n.map_name() != 'pilgrim_road':
        raise GameOver(f'the chapter 3 ending did not reach the pilgrim road (at {n.map_name()})')
    save_state(d, 'build/ch3_end.state', 'build/ch3_end.rom')
except GameOver as e:
    ok = False
    print('stopped:', e)
    snap('STOPPED')

p.report(ok, 'build/play_ch3.png')
sys.exit(0 if ok else 1)
