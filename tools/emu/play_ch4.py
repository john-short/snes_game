#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 4 (Veil and the Archive Tower) in
the emulator.

Continues from the end of Chapter 3 (build/ch3_end.state: Pell has just
joined in the Lamplighter's Rest; play_ch3.py is run first if the state is
missing or stale). Walks through Veil to Solenne's garden door, gets the
Archive Pass, beats Proctor-General Ambry in the Stacks, lights the Reading
Room lamps in the order of the day, finds the Clockwright volumes behind the
Moon case, beats the Index Engine and reads the Codex.
Exit status 0 = reached the end of the chapter (saves build/ch4_end.state).

Run from the repo root after a plain build:  python3 tools/emu/play_ch4.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, GameOver, save_state  # noqa: E402

p = Play.from_state('build/ch3_end.state', 'build/ch3_end.rom', 'tools/emu/play_ch3.py')
d, n, S = p.d, p.n, p.S
go, warp_to, snap, low, party, lv = p.go, p.warp_to, p.snap, p.low, p.party, p.lv


def flag(name):
    f = S['F_' + name]
    return bool(d.r8('flags', f // 8) & (1 << (f % 8)))


def shrine(x, y):
    """A keeper's lamp NPC at (x, y): stand below it, heal and save."""
    for _ in range(4):
        go(x, y + 1); p.talk_through('up')
        if not low(99):
            return
    print('  (shrine did not heal)')


def home_at(x, y):
    p.home = lambda: shrine(x, y)


def grind(a, b, lamp, target, limit=600):
    t0 = time.time()
    while min(lv(m) for m in party()) < target and time.time() - t0 < limit:
        if not (go(*a, careful=True) and go(*b, careful=True)) or low(55):
            shrine(*lamp)
    print(f'grind done: lv {[lv(m) for m in party()]} after {p.stats["battles"]} battles')


def scene(until, limit=200):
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


ok = True
try:
    n.finish()
    snap('pell joins')
    go(4, 6); p.talk_through('up')                       # the innkeep: rest
    # ---- Veil: across the square to Solenne's garden door ----
    warp_to(7, 10, 'veil', 'down')
    snap('veil')
    go(27, 10); p.talk_through('up')                     # the wanted poster
    go(35, 8)
    d.step('up'); d.wait(60)
    scene(lambda: n.map_name() == 'veil_study', 40)
    if n.map_name() != 'veil_study':
        raise GameOver(f'the garden door did not open (at {n.map_name()})')
    snap("solenne's study")
    go(5, 5); p.talk_through('right', presses=60)        # Solenne: the Archive Pass
    if not flag('GOT_PASS'):
        raise GameOver('no Archive Pass')
    # ---- the Stacks: Proctor-General Ambry ----
    go(12, 5)
    d.step('up'); d.wait(80); n.finish()
    if n.map_name() != 'archive_1':
        raise GameOver(f'the study stair did not lead to the Stacks (at {n.map_name()})')
    snap('the stacks')
    d.step('up'); d.wait(20); d.step('up'); d.wait(30)
    scene(lambda: flag('AMBRY_FOUGHT'), 120)
    if not flag('AMBRY_FOUGHT'):
        raise GameOver('the Ambry fight did not happen')
    snap('after ambry')
    shrine(27, 28)
    home_at(27, 28)
    grind((4, 25), (27, 24), (27, 28), 16)
    shrine(27, 28)
    p.home = None
    warp_to(15, 4, 'archive_2', 'up')
    # ---- the Reading Room: east, south, west, north ----
    snap('the reading room')
    shrine(4, 21)
    home_at(4, 21)
    for (x, y, facing) in ((24, 13, 'right'), (14, 21, 'up'), (5, 13, 'left'), (14, 7, 'up')):
        go(x, y); p.talk_through(facing)
    if not flag('GRILLE_OPEN'):
        raise GameOver('the reading-room grille did not open')
    p.open_cells('archive_2', [(26, 4)])
    snap('the lamps lit')
    grind((6, 6), (24, 20), (4, 21), 17)
    shrine(4, 21)
    p.home = None
    go(26, 4)
    warp_to(26, 4, 'archive_3', 'up')
    # ---- the Orrery Gallery: the Moon case ----
    snap('the gallery')
    shrine(26, 23)
    home_at(26, 23)
    go(14, 14); p.talk_through('up')                     # the orrery
    for (x, y) in ((5, 17), (14, 20), (24, 17)):
        go(x, y); p.talk_through('up')                   # the catalogue
    go(16, 3); p.talk_through('up')                      # the Moon case
    if not flag('MOON_OPEN'):
        raise GameOver('the Moon case did not open')
    p.open_cells('archive_3', [(16, 2)])
    grind((4, 12), (25, 12), (26, 23), 18)
    shrine(26, 23)
    p.home = None
    warp_to(16, 3, 'archive_top', 'up')
    # ---- the Index ----
    snap('the index')
    shrine(3, 16)
    print(f'before boss: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]} '
          f'tonics {d.r8("inventory", S["ITEM_TONIC"])}+{d.r8("inventory", S["ITEM_STRONG_TONIC"])}')
    go(11, 13)
    d.step('up'); d.wait(60)
    scene(lambda: flag('ENGINE_DEAD'), 120)
    if not flag('ENGINE_DEAD'):
        raise GameOver('the Index Engine fight did not happen')
    snap('after the index engine')
    go(11, 6); p.talk_through('up', presses=80)          # the Codex
    scene(lambda: n.map_name() == 'veil_study' and flag('CH4_END'), 200)
    snap('end of chapter 4')
    if not flag('CH4_END'):
        raise GameOver(f'the chapter 4 ending did not play (at {n.map_name()})')
    save_state(d, 'build/ch4_end.state', 'build/ch4_end.rom')
except GameOver as e:
    ok = False
    print('stopped:', e)
    snap('STOPPED')

p.report(ok, 'build/play_ch4.png')
sys.exit(0 if ok else 1)
