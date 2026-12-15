#!/usr/bin/env python3
"""Measure boss difficulty statistically: replay each boss fight from its first command
menu with many seeds and report the win rate and how much HP the party has left.

The chain scripts (play_ch*.py) save build/bosses/<formation>.state (+ .json) at the
first menu of every boss fight they reach, for the exact ROM they ran on. This tool
loads those states, writes a different battle seed each run (the same way playkit's
Fights does), fights with the chain bot's own policy (Play._battle_once), and reads the
party's HP when the victory jingle starts.

    python3 tools/emu/boss_balance.py                     # every saved boss, 20 seeds each
    python3 tools/emu/boss_balance.py bellwraith tern -n 50
    python3 tools/emu/boss_balance.py --json build/boss_balance.json
    python3 tools/emu/boss_balance.py hoarfrost --boss-hp 0.9    # what-if: boss HP x0.9

Columns: win% over N seeds; HP left = party HP at the victory jingle as % of max
(median, and the 10th percentile of wins = a bad-luck win); low = the lowest party HP
during the fight (median of wins); frames = fight length (median of wins, 60 = 1 s);
lag = the most frames a menu press had to wait for the game loop (4+ = the battle lags).
A boss the scripted chain has to retry shows up here as a win rate under 100%.

The numbers belong to the economy/difficulty owner (docs/ECONOMY.md); this tool only
measures. --boss-hp/--boss-atk/--boss-mag scale the boss slots in WRAM for a what-if
and change nothing in the game.
"""
import argparse
import contextlib
import glob
import io
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.normpath(os.path.join(HERE, '..', '..')))
import playkit  # noqa: E402
from drive import Driver  # noqa: E402
from nav import Nav  # noqa: E402


POLICY = 'bot'


def pct(xs, q):
    if not xs:
        return None
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def trial(d, blob, seed, scale):
    """One fight from the saved menu with this seed.
    Returns (won, hp_left_pct, low_pct, frames, worst frames a menu press waited for the game loop)."""
    d.e.load_state(blob)
    d.e.run(1)                                   # a frame for snapshots (the menu waits; no roll)
    p = playkit.Play(d, Nav(d))
    p.policy = POLICY
    p.n.finish = lambda *a, **k: None            # stop at the victory: skip the scene after it
    p.fights.poke(seed)
    if scale != (1, 1, 1):
        w = d.e.wram
        for s in range(4, 8):
            if d.r16('b_flags', 2 * s) & 1:
                for nm, f in zip(('b_hp', 'b_mhp', 'b_atk', 'b_mag'), (scale[0], scale[0], scale[1], scale[2])):
                    a = (d.sym[nm] & 0x1FFFF) + 2 * s
                    v = min(65535, int((w[a] | w[a + 1] << 8) * f))
                    w[a], w[a + 1] = v & 255, v >> 8
    track = p.fights.watch(p.party)
    f0 = d.e.frames_run
    mx = sum(p.hp(m)[1] for m in p.party()) or 1
    won = True
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            p._battle_once()
        except playkit.GameOver:
            won = False
        except Exception as ex:                  # noqa: BLE001
            won = False
            print('trial error', ex, file=sys.stderr)
    d.tap = p.fights._tap0
    left = (track[0] if track[0] is not None else 0) if won else 0
    low = track[1] if track[1] is not None else 0
    return won, 100 * left / mx, 100 * low / mx, d.e.frames_run - f0, track[3]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('bosses', nargs='*', help='formation names (default: every build/bosses/*.state)')
    ap.add_argument('-n', type=int, default=20, help='seeds per boss (default 20)')
    ap.add_argument('--seed', default=os.environ.get('PLAY_SEED', '1'), help='seed family (default PLAY_SEED or 1)')
    ap.add_argument('--json', help='write the results here too')
    ap.add_argument('--boss-hp', type=float, default=1.0)
    ap.add_argument('--boss-atk', type=float, default=1.0)
    ap.add_argument('--boss-mag', type=float, default=1.0)
    ap.add_argument('-v', action='store_true', help='print every trial')
    ap.add_argument('--human', action='store_true',
                    help='human-like policy: heal at 30%% not 50%%, tonics only under 20%% HP, at most 2 a fight')
    a = ap.parse_args()
    global POLICY
    POLICY = 'human' if a.human else 'bot'

    names = a.bosses or sorted(os.path.basename(f)[:-6] for f in glob.glob('build/bosses/*.state'))
    if not names:
        sys.exit('no boss states: run the chain (play_ch1.py ..) on this ROM first')
    h = playkit.rom_hash()
    d = Driver()
    scale = (a.boss_hp, a.boss_atk, a.boss_mag)
    rows = []
    print(f'{"boss":18} {"from":18} {"levels":14} {"win%":>5} {"HP left med/p10":>16} {"low":>5} {"frames":>7} {"lag":>4}')
    for name in names:
        meta_p = f'build/bosses/{name}.json'
        if not os.path.exists(meta_p):
            print(f'{name:18} no saved state')
            continue
        meta = json.load(open(meta_p))
        if meta['rom'] != h:
            print(f'{name:18} state is from another ROM: rerun {meta["script"]}.py')
            continue
        blob = open(f'build/bosses/{name}.state', 'rb').read()
        res = []
        for k in range(a.n):
            seed = playkit.seed16(a.seed, 'balance', name, k)
            r = trial(d, blob, seed, scale)
            res.append(r)
            if a.v:
                print(f'   seed {seed:04x}: {"won " if r[0] else "LOST"} hp left {r[1]:.0f}% low {r[2]:.0f}% '
                      f'{r[3]} frames', flush=True)
        wins = [r for r in res if r[0]]
        row = {'boss': name, 'script': meta['script'], 'lv': meta['lv'], 'n': a.n, 'wins': len(wins),
               'win_pct': round(100 * len(wins) / a.n),
               'hp_left_med': round(statistics.median(r[1] for r in wins)) if wins else None,
               'hp_left_p10': round(pct([r[1] for r in wins], 0.1)) if wins else None,
               'low_med': round(statistics.median(r[2] for r in wins)) if wins else None,
               'frames_med': int(statistics.median(r[3] for r in wins)) if wins else None,
               'lag_max': max(r[4] for r in res),
               'scale': scale}
        rows.append(row)
        hl = f'{row["hp_left_med"]}/{row["hp_left_p10"]}' if wins else '-'
        print(f'{name:18} {meta["script"]:18} {str(meta["lv"]):14} {row["win_pct"]:>5} {hl:>16} '
              f'{str(row["low_med"]):>5} {str(row["frames_med"]):>7} {row["lag_max"]:>4}', flush=True)
    if a.json:
        json.dump(rows, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
