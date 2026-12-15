#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 4 (Veil and the Archive Tower) in
the emulator.

Continues from the end of Chapter 3 (build/ch3_end.state: the south end of
the pilgrim road; play_ch3.py is run first if the state is missing or stale).
Walks the road north (milestones, the pilgrim, the shelter lamp, two side
chests), meets Pell on the quay and hides him in the inn (Pell joins), walks through Veil to Solenne's garden door, gets the
Archive Pass, beats Proctor-General Ambry in the Stacks, lights the Reading
Room lamps in the order of the day, finds the Clockwright volumes behind the
Moon case, beats the Index Engine, reads the Codex, and walks out with
Solenne's send-off onto the Shoals (the state is saved there, on Chapter 5's
first map).
Exit status 0 = reached the end of the chapter (saves build/ch4_end.state).

Run from the repo root after a plain build:  python3 tools/emu/play_ch4.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, GameOver, save_state  # noqa: E402
import playkit  # noqa: E402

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
    if playkit.NOGRIND:
        return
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
    # ---- the pilgrim road ----
    snap('the pilgrim road')
    home_at(25, 33)                                      # hurt before the shelter: walk on to its lamp
    p.home_pct = 75                                      # two in the party: turn back early (the road packs hit hard)
    go(15, 65); p.talk_through('up')                     # milestone IX: Hob's chalk lantern
    go(27, 54); p.talk_through('up')                     # the barge's chest
    shrine(25, 33)                                       # the pilgrims' shelter
    home_at(25, 33)
    go(23, 34); p.talk_through('right')                  # the old pilgrim (sits at 24,34)
    go(9, 26); p.talk_through('up')                      # the whale's chest
    shrine(25, 33)
    p.home = None
    p.home_pct = 45
    go(25, 13); p.talk_through('up')                     # chest by the channel
    go(16, 16); p.talk_through('up')                     # milestone I: M. ACADEMY. ASK FOR S.
    for _ in range(8):                                   # north onto Veil's quay
        if n.map_name() == 'veil_quay':
            break
        go(18, 1)
        d.step('up'); d.wait(60)
    # the boy with the pages, the Proctors' whistles, the inn: Pell joins
    for _ in range(400):
        if n.map_name() == 'veil_inn' and not n.busy():
            break
        if d.r8('spc_song') in p.FIGHT:
            p.battle()
            continue
        d.tap('a', after=30)
    n.finish()
    if n.map_name() != 'veil_inn':
        raise GameOver(f'the Veil arrival did not end in the inn (at {n.map_name()})')
    if len(party()) != 3:
        raise GameOver(f'Pell did not join (party {party()})')
    snap('pell joins')
    go(4, 9); p.talk_through('up')                       # Corran, across his desk: rest
    # ---- Veil: across the square to Solenne's garden door ----
    warp_to(7, 10, 'veil', 'down')
    snap('veil')
    p.buy('Leviathan Tine', 'Coral Mail', 'Night Lamp', 'Coral Mail', 'Strong Tonic', 'Strong Tonic')   # Veil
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
    shrine(24, 27)
    # ---- the Pulping Room: the condemnation ledger, and what guards it ----
    warp_to(30, 11, 'archive_pulp', 'right')
    snap('the pulping room')
    go(10, 7); n.talk('up', 1, 50)
    scene(lambda: flag('PULP_FOUGHT'), 160)
    if not flag('PULP_FOUGHT'):
        raise GameOver('the pulping-room fight did not happen')
    for (x, y, f) in ((18, 6, 'up'), (17, 11, 'down'), (4, 11, 'down')):
        go(x, y); p.talk_through(f)
    shrine(5, 6)
    warp_to(1, 7, 'archive_1', 'left')
    shrine(24, 27)
    warp_to(15, 4, 'archive_2', 'up')
    # ---- the Reading Room: east, south, west, north ----
    snap('the reading room')
    shrine(4, 20)
    home_at(4, 20)
    for _ in range(4):                                   # a fight can eat a lamp's talk: retry each
        for (x, y, facing, f) in ((24, 13, 'right', 'LAMP_E'), (14, 21, 'up', 'LAMP_S'),
                                  (5, 13, 'left', 'LAMP_W'), (14, 7, 'up', 'GRILLE_OPEN')):
            for _ in range(3):
                if flag(f):
                    break
                go(x, y); p.talk_through(facing)
            if not flag(f):
                break                                    # put out: start again from the east
        if flag('GRILLE_OPEN'):
            break
    if not flag('GRILLE_OPEN'):
        raise GameOver('the reading-room grille did not open')
    p.open_cells('archive_2', [(22, 4)])
    snap('the lamps lit')
    shrine(4, 20)
    p.home = None
    go(22, 4)
    warp_to(22, 4, 'archive_3', 'up')
    # ---- the Orrery Gallery: the Moon case ----
    snap('the gallery')
    shrine(25, 22)
    home_at(25, 22)
    go(14, 14); p.talk_through('up')                     # the orrery
    for (x, y) in ((5, 17), (14, 20), (24, 17)):
        go(x, y); p.talk_through('up')                   # the catalogue
    for _ in range(3):                                   # a fight can eat the last talk
        if flag('CLUE_MOON'):
            break
        go(24, 17); p.talk_through('up')
    for _ in range(3):
        go(16, 3); p.talk_through('up')                  # the Moon case
        if flag('MOON_OPEN'):
            break
    if not flag('MOON_OPEN'):
        raise GameOver('the Moon case did not open')
    p.open_cells('archive_3', [(16, 2)])
    # ---- the Lost Works: Hob's letter, his old blade ----
    p.home = None
    warp_to(28, 18, 'archive_lost', 'right')
    go(10, 6); p.talk_through('up', presses=60)
    if not flag('HOB_LETTER'):
        raise GameOver("Hob's letter was not read")
    snap("hob's letter")
    for (x, y, f) in ((16, 8, 'down'), (4, 9, 'down')):
        go(x, y); p.talk_through(f)
    warp_to(1, 6, 'archive_3', 'left')
    shrine(25, 22)
    # The Index Engine is close at lv 20; a few more levels keep the run off RNG luck
    # (audio timing changes reshuffle every fight, GOTCHAS "RNG drift").
    home_at(25, 22)
    grind((22, 17), (20, 20), (25, 22), 22)
    shrine(25, 22)
    p.home = None
    warp_to(16, 3, 'archive_top', 'up')
    # ---- the Index ----
    snap('the index')
    shrine(4, 15)
    print(f'before boss: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]} '
          f'tonics {d.r8("inventory", S["ITEM_TONIC"])}+{d.r8("inventory", S["ITEM_STRONG_TONIC"])}')
    go(11, 13)
    d.step('up'); d.wait(60)
    scene(lambda: flag('ENGINE_DEAD'), 120)
    if not flag('ENGINE_DEAD'):
        raise GameOver('the Index Engine fight did not happen')
    snap('after the index engine')
    go(11, 6); p.talk_through('up', presses=80)          # the Codex
    # Solenne's send-off ends with the walk out onto the Shoals (Chapter 5's first map)
    scene(lambda: n.map_name() == 'shoals' and flag('S5_INTRO'), 250)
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
