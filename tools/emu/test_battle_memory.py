#!/usr/bin/env python3
"""Emulator regression test for the playtest p04 battle menu fixes, on the Bilge Queen's saved menu state
(build/bosses/bilge_queen.state, written by play_ch2 for this ROM):
  - the target bar shows the foe's level and HP and "X: Look"; X opens the Look page and costs no turn;
  - each member's command row and Art are remembered next turn (Osk's list opens on Undertow);
  - the victory panel stays up with no button pressed.
Run from the repo root after play_ch1 + play_ch2: python3 tools/emu/test_battle_memory.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import Driver  # noqa: E402


def main():
    d = Driver(); S = d.sym; w = d.e.wram
    d.e.load_state(open('build/bosses/bilge_queen.state', 'rb').read()); d.e.run(1)


    def msg():
        return bytes(w[S['bt_msg']:S['bt_msg'] + 64]).split(b'\0')[0].decode('latin1')


    assert d.r16('bt_member') == 0 and d.r16('bt_cursor') == 0
    d.tap('a', after=30)                                  # Mira: Fight -> foe cursor
    bar = msg()
    assert 'Lv 9' in bar and 'HP ' in bar and 'Look' in bar, bar
    d.tap('x', after=40)                                  # Look
    d.tap('a', after=30)                                  # close it: still choosing a target
    assert d.r16('bt_member') == 0 and 'Look' in msg(), msg()
    d.tap('a', after=30)                                  # attack
    assert d.r16('bt_member') == 2
    d.tap('down', after=12); d.tap('a', after=30)         # Osk: Arts
    assert d.r16('bt_cursor') == 0
    d.tap('a', after=30); d.tap('a', after=30)            # Undertow on the Queen
    for _ in range(400):
        d.wait(10)
        if d.r16('bt_mcur') and d.r16('bt_member') == 0:
            break
    assert d.r16('bt_cursor') == 0, 'Mira should start on Fight'
    d.tap('a', after=30); d.tap('a', after=30)
    for _ in range(100):
        d.wait(5)
        if d.r16('bt_member') == 2:
            break
    assert d.r16('bt_cursor') == 1, f'Osk should start on Arts, not row {d.r16("bt_cursor")}'
    d.tap('a', after=30)
    assert d.r16('bt_cursor') == 0                        # Undertow (first Art) remembered
    d.tap('a', after=30); d.tap('a', after=30)
    w[S['b_hp'] + 8] = 1; w[S['b_hp'] + 9] = 0            # the next hit wins
    for _ in range(3000):
        d.wait(1)
        if d.r8('spc_song') == S['SONG_VICTORY']:
            break
    assert d.r8('spc_song') == S['SONG_VICTORY']
    d.wait(1500)                                          # 25 s, no button: the panel must still be up
    assert d.r8('spc_song') == S['SONG_VICTORY'] and d.r16('bt_on'), 'victory panel closed by itself'
    print('PASS: target bar + Look, command/Art memory, victory panel waits')


if __name__ == '__main__':
    main()
