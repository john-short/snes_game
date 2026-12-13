#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 3 (the Sunken Abbey) in the emulator.

Continues from the end of Chapter 2 (build/ch2_end.state, written by
play_ch2.py for the same ROM; play_ch2 is run first if the state is missing
or stale). Meets the Tidewives in the court, reads the Abbess's daybook in
the cloister, fights the entranced acolytes in the nave, reads the hymn,
rings the belfry bells in the hymn's order to drain the crypt, finds the
Admiralty snuffers, beats the Bellwraith and hears the Abbess out.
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


def checkpoint(name):
    """With CH3_STATES=1, save a state per checkpoint to build/ch3_<name>.state (for debugging)."""
    if os.environ.get('CH3_STATES'):
        open(f'build/ch3_{name}.state', 'wb').write(d.e.save_state())


def court_rest():
    go(27, 34); p.talk_through('up')
    p.stats['inn'] += 1


def shrine(x, y):
    """A keeper's lamp NPC at (x, y): stand below it, heal and save."""
    for _ in range(4):
        go(x, y + 1); p.talk_through('up')
        if not low(99):
            return
    print('  (shrine did not heal)')


def home_at(x, y):
    """From now on, walk back to the lamp at (x, y) whenever someone is low."""
    p.home = lambda: shrine(x, y)


def grind(a, b, lamp, target, limit=600):
    """Walk between a and b (careful) until everyone is level `target`,
    back to the lamp whenever someone is hurt."""
    t0 = time.time()
    while min(lv(m) for m in party()) < target and time.time() - t0 < limit:
        if not (go(*a, careful=True) and go(*b, careful=True)) or low(55):
            shrine(*lamp)
    print(f'grind done: lv {[lv(m) for m in party()]} after {p.stats["battles"]} battles')


ok = True
try:
    n.finish()
    snap('the abbey court')
    # ---- the Tidewife camp ----
    go(20, 33); n.finish()
    go(20, 26); p.talk_through('up')
    snap('mother sallow')
    go(14, 33); p.talk_through('up')
    court_rest()
    # ---- the cloister ----
    warp_to(35, 12, 'abbey_cloister', 'up')
    snap('the cloister')
    go(4, 7); p.talk_through('up')                       # the Abbess's daybook
    shrine(4, 22)
    home_at(4, 22)
    # ---- the nave: the entranced acolytes, the hymn ----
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
    grind((6, 14), (6, 33), (11, 36), 12)
    shrine(11, 36)
    go(12, 11); p.talk_through('up')                     # the hymn
    go(25, 31); p.talk_through('right')                  # the drowned crypt stair (hint)
    shrine(11, 36)
    # ---- the belfry: Mother, Daughter, Sister ----
    p.home = None
    warp_to(2, 31, 'abbey_belfry', 'up')
    snap('the belfry')
    for (x, y) in ((4, 8), (14, 8), (9, 8)):
        go(x, y); p.talk_through('up', presses=40)
        if d.r8('spc_song') in p.FIGHT:
            p.battle()
    if not d.r8('flags', S['F_CRYPT_DRAINED'] // 8) & (1 << (S['F_CRYPT_DRAINED'] % 8)):
        raise GameOver('the bells did not drain the crypt')
    warp_to(9, 14, 'abbey_nave', 'down')
    checkpoint('drained')
    shrine(11, 36)
    home_at(11, 36)
    # ---- the crypt ----
    p.open_cells('abbey_nave', [(26, 30), (27, 30)])
    p.home = None
    warp_to(26, 31, 'abbey_crypt', 'up')
    snap('the crypt')
    go(22, 15); p.talk_through('up')                     # the Admiralty snuffers
    go(25, 15); p.talk_through('right')                  # the chest with the seal
    snap('the snuffers')
    shrine(30, 24)
    home_at(30, 24)
    grind((30, 13), (30, 21), (30, 24), 13)
    shrine(30, 24)
    print(f'before boss: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]} '
          f'tonics {d.r8("inventory", S["ITEM_TONIC"])}+{d.r8("inventory", S["ITEM_STRONG_TONIC"])}')
    p.home = None
    go(17, 27)
    d.step('down'); d.wait(60)
    for _ in range(60):
        if d.r8('spc_song') in p.FIGHT:
            p.battle()
            break
        d.tap('a', after=20)
    n.finish()
    snap('after the bellwraith')
    go(16, 30); p.talk_through('down', presses=60)       # the Abbess
    d.wait(120); n.finish()
    # the court scene, the road to Veil, the boy with the pages, the inn: Pell joins
    for _ in range(400):
        if n.map_name() == 'veil_inn' and not n.busy():
            break
        d.tap('a', after=30)
    n.finish()
    snap('end of chapter 3 (Pell joined in Veil)')
    if n.map_name() != 'veil_inn':
        raise GameOver(f'the chapter 3 ending did not reach the Veil inn (at {n.map_name()})')
    if len(party()) != 3:
        raise GameOver(f'Pell did not join (party {party()})')
    save_state(d, 'build/ch3_end.state', 'build/ch3_end.rom')
except GameOver as e:
    ok = False
    print('stopped:', e)
    snap('STOPPED')

p.report(ok, 'build/play_ch3.png')
sys.exit(0 if ok else 1)
