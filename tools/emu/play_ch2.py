#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 2 in the emulator.

Continues from the end of Chapter 1 (build/ch1_end.state, written by
play_ch1.py for the same ROM; play_ch1 is run first if the state is missing
or stale). Follows the shell trail to Port Gallow, hears about Osk from the
harbourmaster, recruits Osk at his boat, goes into the Halvard, swings the
cargo boom with the capstan, beats the Bilge Queen, carries Teo back to
Gallow, and crosses the Mawline on the Varrin stepping stones.

Battle policy for a party of two: heal whoever is under 45% (Mira's Mend,
otherwise a Tonic), Mira casts Glimmer while LP lasts, Osk uses Undertow
(free), otherwise Fight. Exit status 0 = reached the end of the chapter (the abbey court; saves
build/ch2_end.state for play_ch3.py).

Run from the repo root after a plain build:  python3 tools/emu/play_ch2.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, GameOver, save_state  # noqa: E402

p = Play.from_state('build/ch1_end.state', 'build/ch1_end.rom', 'tools/emu/play_ch1.py')
d, n, S = p.d, p.n, p.S
lv, hp, party, snap, low = p.lv, p.hp, p.party, p.snap, p.low
go, warp_to, open_cells, battle = p.go, p.warp_to, p.open_cells, p.battle
FIGHT_SONGS, stats = p.FIGHT, p.stats


def to_inn():
    go(62, 13); warp_to(62, 11, 'gallow_harbour', 'up'); gallow_inn(); to_flats()


# Port Gallow is two maps since the Gallow redraw: `gallow` (the town, painted) and `gallow_harbour`
# (the harbour floor below the wall, y = old y - 22); the stairs at x 8 and 24 join them.
def to_town():
    if n.map_name() == 'gallow_harbour':
        warp_to(24, 4, 'gallow', 'up')


def to_harbour():
    if n.map_name() == 'gallow':
        warp_to(24, 23, 'gallow_harbour', 'down')


def to_flats():
    to_harbour()
    warp_to(24, 15, 'flats', 'down')


def open_cells(name, cells):
    g = n.grid(name)
    for (x, y) in cells:
        g[y][x] = False


def gallow_inn():
    """From anywhere in Port Gallow: the Salt & Lantern, rest, back out."""
    stats['inn'] += 1
    to_town()
    warp_to(8, 6, 'gallow_inn', 'up')
    go(5, 6); n.talk('up', 1, 50)           # across the long bar
    for _ in range(30):                      # greeting, price, Yes
        if not n.busy():
            break
        d.tap('a', after=40)
    n.finish()
    warp_to(8, 11, 'gallow', 'down')


def follow_trail(goal):
    """Walk the Flats' shell trail (cells whose metatile name starts 'trail'):
    its shape changes with the art, so the route is found, not listed. Off-trail
    cells cost 20 steps (a salt pan or stamp can sit across the trail)."""
    import heapq
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    import mapc
    s = mapc.parse(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'maps', 'flats.map'))
    leg = {e.split(' ', 1)[0]: e.split(' ', 1)[1] for e in s['legend']}
    rows = s['map']
    solid = n.grid('flats')
    start = d.pos()
    dist, prev = {start: 0}, {start: None}
    q = [(0, start)]
    while q:
        k, c = heapq.heappop(q)
        if c == goal:
            break
        if k > dist[c]:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            t = (c[0] + dx, c[1] + dy)
            if not (0 <= t[1] < len(rows) and 0 <= t[0] < len(rows[0])) or solid[t[1]][t[0]]:
                continue
            nk = k + (1 if leg.get(rows[t[1]][t[0]], '').startswith('trail') else 20)
            if nk < dist.get(t, 1 << 30):
                dist[t], prev[t] = nk, c
                heapq.heappush(q, (nk, t))
    if goal not in prev:
        raise GameOver(f'no way from {start} to {goal}')
    path = []
    c = goal
    while c:
        path.append(c)
        c = prev[c]
    for c in reversed(path[:-1]):
        go(*c)


ok = True
try:
    snap('start of chapter 2')
    # ---- the shell trail to Port Gallow (no fights on the trail) ----
    go(9, 16); n.finish()
    follow_trail((62, 13))                   # keep to the trail, as the text suggests (no fights on it)
    warp_to(62, 11, 'gallow_harbour', 'up')
    snap('port gallow harbour')
    to_town()
    snap('port gallow')
    go(20, 11); snap('the market square')
    # ---- the harbourmaster ----
    warp_to(20, 6, 'gallow_office', 'up')
    go(9, 5); n.talk('left', 1, 50); n.finish()   # from his side: no stack on the first frame (review r22)
    warp_to(6, 10, 'gallow', 'down')
    # ---- Osk at the moorings ----
    to_harbour()
    go(9, 9); n.talk('left', 1, 50); n.finish()
    snap('osk joins')
    print('party', party())
    if 1 not in party():
        raise GameOver('Osk did not join')
    p.buy('Cutlass', 'Padded Vest', 'Padded Vest', 'Strong Tonic', 'Strong Tonic', 'Gull Feather', 'Oilskin')   # a buyer (Brindle + Gallow stock)
    gallow_inn()
    # ---- out to Wreck Hollow (no grinding: the fights on the way are enough) ----
    to_flats()
    print(f'flats: lv {[lv(m) for m in party()]} after {stats["battles"]} battles')
    if low(90):
        to_inn()
    # see the sights a first-time player would: the dead buoy, the whale (fights on the way)
    for lap in range(3):                     # (a curious player wanders until about L8)
        for wp in ((52, 15), (44, 16), (31, 17), (22, 30), (27, 38)):
            if not go(*wp, careful=True) or low(70):
                to_inn()
        if min(lv(m) for m in party()) >= 8:
            break
    for _ in range(4):                       # don't walk into the wreck worn down
        go(38, 37)
        if low(60):
            to_inn()
            continue
        break
    warp_to(38, 50, 'wreck_1', 'up')
    snap('the halvard')

    def w1_lantern():
        for _ in range(3):                   # a fight can start on the last step: win it, then talk
            go(13, 24)
            if d.r8('spc_song') in FIGHT_SONGS:
                battle()
                continue
            p.talk_through('down')
            if not low(90):
                break
    while not go(10, 13, careful=True):     # back to the breach lantern when hurt
        w1_lantern()
    n.finish()
    if low(70):
        w1_lantern()
    def talk(facing, presses=40):
        n.talk(facing, 1, 50)
        for _ in range(presses):
            if d.r8('spc_song') in FIGHT_SONGS:
                battle()
                continue
            if not n.busy():
                break
            d.tap('a', after=40)
        n.finish()

    def flag(name):
        f = S['F_' + name]
        return d.r8('flags', f // 8) & (1 << (f % 8))
    # ---- the gun deck and the captain's cabin: the manifest, the capstan bar ----
    for _ in range(4):                       # reach the stairs down healthy (lantern if not)
        if low(75):
            w1_lantern()
        go(17, 5)
        if not low(75):
            break
    warp_to(17, 5, 'wreck_gun', 'up')
    for _ in range(3):                       # a fight on the stair can leave someone on a sliver
        if not low(50):
            break
        warp_to(3, 5, 'wreck_1', 'up'); w1_lantern()
        warp_to(17, 5, 'wreck_gun', 'up')
    snap('the gun deck')
    go(18, 10); talk('down')                 # chest
    go(33, 6); talk('up')                    # chest
    warp_to(34, 8, 'wreck_cabin', 'right')
    go(8, 7); talk('up')                     # the sealed manifest
    snap('the manifest')
    go(3, 6); talk('up')                     # heal at the captain's lamp first: the chest fight is
                                             # marginal at lv 7 and RNG drifts with any timing change
    for _ in range(4):
        go(14, 6); talk('up')                # the sea chest, and what nests behind it
        if flag('GOT_BAR'):
            break
    if not flag('GOT_BAR'):
        raise GameOver('no capstan bar')
    go(3, 6); talk('up')                     # the captain's lamp: heal and save
    warp_to(1, 7, 'wreck_gun', 'left')
    warp_to(3, 5, 'wreck_1', 'up')
    w1_lantern()
    while not go(19, 8, careful=True):
        w1_lantern()
    # ---- the orlop: the stamped crates, the hatch ----
    warp_to(19, 8, 'wreck_2', 'up')
    # ---- the flooded deck below: two chests of arms ----
    warp_to(6, 13, 'wreck_flood', 'down')
    snap('the flooded deck')
    for (x, y, f) in ((13, 13, 'down'), (24, 11, 'down'), (27, 13, 'down')):
        go(x, y); talk(f)
    warp_to(4, 5, 'wreck_2', 'up')
    # ---- the lower deck: the capstan swings the boom ----
    for _ in range(5):                       # a fight on the way can eat the talk
        go(10, 10); n.talk('up', 1, 50)
        for _ in range(30):
            if not n.busy():
                break
            d.tap('a', after=40)
        n.finish()
        if flag('BOOM_SET'):
            break
    open_cells('wreck_2', [(13, 10), (14, 10), (15, 10)])
    snap('boom across')

    def lantern():
        go(24, 15); n.talk('up', 1, 50)
        for _ in range(30):                  # text, heal, Yes, File 1, saved
            if not n.busy():
                break
            d.tap('a', after=40)
        n.finish()
    for _ in range(12):                      # careful walk; a retreat just tries again
        if go(24, 15, careful=True):
            break
    else:
        go(24, 15)
    lantern()
    warp_to(25, 16, 'wreck_hold', 'up')
    # ---- the Bilge Queen ----
    print(f'before boss: lv {[lv(m) for m in party()]} hp {[hp(m) for m in party()]} '
          f'tonics {d.r8("inventory", S["ITEM_TONIC"])}')
    go(10, 7)                                # the Queen wakes at the mast stump's ring (p04)
    d.step('down'); d.wait(60)
    for _ in range(40):
        if d.r8('spc_song') in FIGHT_SONGS:
            battle()
            break
        d.tap('a', after=20)
    snap('after boss')
    go(14, 12); n.talk('down', 1, 50); n.finish(); d.wait(60); n.finish()
    if n.map_name() != 'gallow_office':
        raise GameOver('Teo scene did not end in the harbourmaster office')
    go(9, 5); n.talk('left', 1, 50); n.finish()   # from his side: no stack on the first frame (review r22)
    for _ in range(6):                       # Durrow, then Corvane on the quay (gallow's init)
        d.wait(60); n.finish()
    if n.map_name() != 'gallow_harbour':
        raise GameOver('Durrow scene did not move to the harbour')
    if n.busy() or d.pos() != (16, 10):          # g_init stages the party on the mud by the launch
        raise GameOver(f'Corvane scene: Mira should end at (16, 10) on the mud, is at {d.pos()}')
    snap('corvane on the quay')
    # ---- the Mawline ----
    warp_to(24, 15, 'flats', 'down')
    go(69, 30); n.finish(); d.wait(30); n.finish()
    n.talk('right'); n.finish()                # cross: face the water and press A (f_cross)
    open_cells('flats', [(70, 30), (71, 30), (72, 30), (73, 30)])
    snap('the mawline')
    go(76, 30)
    go(79, 30); d.wait(30)
    snap('east of the mawline')
    n.finish(); d.wait(90); n.finish()
    if n.map_name() != 'abbey_court':
        raise GameOver('walking east did not reach the abbey')
    save_state(d, 'build/ch2_end.state', 'build/ch2_end.rom')
except GameOver as e:
    ok = False
    print('stopped:', e)
    snap('STOPPED')

p.report(ok, 'build/play_ch2.png')
sys.exit(0 if ok else 1)
