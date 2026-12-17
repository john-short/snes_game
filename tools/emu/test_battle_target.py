#!/usr/bin/env python3
"""Emulator regression test: single-target commands must hit the chosen target.

Builds a test ROM that starts in the Hermit King's den at level 4, starts the
boss fight, lets Mira take a hit, then uses a Tonic on Mira. Passes when
Mira's battle HP goes up and the boss's HP does not (round 2 review C1:
the target came back as enemy slot 0 for every command).

Run from the repo root: python3 tools/emu/test_battle_target.py
(rebuilds the normal ROM afterwards).
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))

def build(env=None):
    r = subprocess.run([sys.executable, 'tools/build.py'], env=dict(os.environ, **(env or {})),
                       capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr); sys.exit('build failed')

def main():
    build({'LS_START': 'gull_boss,10,4,0', 'LS_LEVEL': '4'})
    try:
        from drive import Driver
        from nav import Nav
        d = Driver(); n = Nav(d); S = d.sym
        d.wait(200); d.tap('start', after=30); d.tap('a', after=60); d.wait(100); n.finish(); d.wait(30)
        d.e.wram[S['inventory'] + S['ITEM_TONIC']] = 5
        fights = {S['SONG_BATTLE'], S['SONG_BATTLE2'], S['SONG_SKIRMISH'], S['SONG_BOSS']}
        for _ in range(10):
            d.step('down')
            if d.r8('spc_song') in fights: break
            n.finish()
        assert d.r8('spc_song') in fights, 'boss fight did not start'
        d.wait(300)
        hp = lambda: (d.r16('b_hp', 0), d.r16('b_hp', 8))
        def command(row):
            for _ in range(5):
                if d.r16('bt_cursor') == row: break
                d.tap('down', after=12)
            d.tap('a', after=30)
        def wait_menu():
            for _ in range(100):           # menu closes while the round plays...
                if not d.r16('bt_mcur'): break
                d.wait(5)
            for _ in range(200):           # ...and comes back for the next turn
                d.wait(10)
                if d.r16('bt_mcur') and d.r8('spc_song') in fights: return
            raise AssertionError('battle menu never came back')
        start = hp()
        command(3)                         # Guard: take one round of hits
        wait_menu()
        hurt = hp()
        assert hurt[0] < start[0], f'Mira took no damage: {start} -> {hurt}'
        command(2)                         # Item
        d.tap('a', after=30)               # first item: Tonic
        d.tap('a', after=30)               # target: Mira (default for a heal)
        for _ in range(60):
            d.wait(5)
            if hp()[0] > hurt[0]: break
        after = hp()
        print(f'start {start} hurt {hurt} after {after}')
        assert after[0] > hurt[0], 'Tonic did not heal Mira'
        assert after[1] <= hurt[1], 'Tonic healed the enemy'
        print('PASS: single-target heal hits the chosen target')
    finally:
        build()

if __name__ == '__main__':
    main()
