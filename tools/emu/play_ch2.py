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
(free), otherwise Fight. Exit status 0 = reached the end of the chapter.

Run from the repo root after a plain build:  python3 tools/emu/play_ch2.py
"""
import hashlib
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import Driver  # noqa: E402
from nav import Nav  # noqa: E402

ROM = 'build/lantern.sfc'
rom_hash = hashlib.sha1(open(ROM, 'rb').read()).hexdigest()
if not (os.path.exists('build/ch1_end.state') and os.path.exists('build/ch1_end.rom')
        and open('build/ch1_end.rom').read() == rom_hash):
    print('running play_ch1.py first (no end-of-chapter-1 state for this ROM)')
    r = subprocess.run([sys.executable, 'tools/emu/play_ch1.py'], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-400:])
    if r.returncode:
        sys.exit('play_ch1 failed')

d = Driver()
n = Nav(d)
S = d.sym
d.e.load_state(open('build/ch1_end.state', 'rb').read())
d.wait(10)
FIGHT_SONGS = {S['SONG_BATTLE'], S['SONG_BOSS']}
stats = {'battles': 0, 'won': 0, 'tonics': 0, 'inn': 0, 'mend': 0}
shots = []
t_start = time.time()


def lv(i=0):
    return d.r8('chars', i * 64)


def hp(i=0):
    return d.r16('chars', i * 64 + 6), d.r16('chars', i * 64 + 8)


def party():
    return [m for m in (d.r8('party', k) for k in range(4)) if m != 0xFF]


def snap(tag):
    shots.append((tag, d.e.image().copy()))
    print(f'  [snap {len(shots)}] {tag}: {n.map_name()} {d.pos()} lv {[lv(m) for m in party()]} '
          f'hp {[hp(m) for m in party()]}')


class GameOver(Exception):
    pass


def command(row):
    for _ in range(6):
        if d.r16('bt_cursor') == row:
            break
        d.tap('down', after=10)
    d.tap('a', after=24)


def battle():
    stats['battles'] += 1
    boss = d.r8('spc_song') == S['SONG_BOSS']
    idle, acted_at, f, waited = 0, -1000, 0, 0
    while True:
        song = d.r8('spc_song')
        if song == S['SONG_GAMEOVER']:
            raise GameOver(f'game over song (hp {[d.r16("b_hp", 2 * k) for k in range(4)]})')
        if song not in FIGHT_SONGS and song != S['SONG_VICTORY']:
            idle += 1
            if idle > 12:
                break
            d.tap('a', after=8); f += 10
            continue
        idle = 0
        if song in FIGHT_SONGS and d.r16('bt_mcur') and f - acted_at > 30:
            if boss and acted_at < 0:
                snap('boss fight')
            me = d.r16('bt_member') // 2
            size = len(party())
            hurt = [k for k in range(size) if d.r16('b_hp', 2 * k) and
                    d.r16('b_hp', 2 * k) * 100 < d.r16('b_mhp', 2 * k) * 50]
            who = party()[me]
            lp = d.r16('b_lp', 2 * me)
            if hurt and who == 0 and lp >= 4:
                command(1); d.tap('down', after=12); d.tap('a', after=24)     # Arts: Mend
                for _ in range((hurt[0] - me) % size):
                    d.tap('down', after=12)
                d.tap('a', after=24)
                stats['mend'] += 1
            elif hurt and d.r8('inventory', S['ITEM_TONIC']) > 0 and (who != 0 or lp < 4):
                command(2); d.tap('a', after=24)                             # Item: Tonic
                for _ in range((hurt[0] - me) % size):
                    d.tap('down', after=12)
                d.tap('a', after=24)
                stats['tonics'] += 1
            elif who == 0 and lp >= 12:
                command(1); d.tap('a', after=24); d.tap('a', after=24)       # Glimmer
            elif who == 1:
                command(1); d.tap('a', after=24); d.tap('a', after=24)       # Undertow (0 LP)
            else:
                command(0); d.tap('a', after=24)                             # Fight
            acted_at = f
            f += 70
            waited = 0
            continue
        if song in FIGHT_SONGS and waited < 40:
            d.wait(10); f += 10; waited += 1
            continue
        d.tap('a', after=8); f += 10
    if all(d.r16('b_hp', 2 * k) == 0 for k in range(len(party()))) or d.r8('spc_song') == S['SONG_GAMEOVER']:
        raise GameOver(f'party down after battle (b_hp {[d.r16("b_hp", 2 * k) for k in range(4)]}, '
                       f'song {d.r8("spc_song")})')
    stats['won'] += 1
    print(f'  battle {stats["battles"]} won on {n.map_name()} {d.pos()}: lv {[lv(m) for m in party()]} '
          f'hp {[hp(m) for m in party()]}' + ('  (boss)' if boss else ''))
    n.finish()
    return True


orig_step = d.step
CAREFUL = [False]


class Retreat(Exception):
    pass


def step(dn, *a, **k):
    r = orig_step(dn, *a, **k)
    if d.r8('spc_song') in FIGHT_SONGS:
        battle()
        if CAREFUL[0] and low(55):
            raise Retreat()
    return r


d.step = step


def go(x, y, tries=10, careful=False):
    for _ in range(tries):
        b0 = stats['battles']
        CAREFUL[0] = careful
        try:
            arrived = n.goto(x, y)
        except Retreat:
            return False
        finally:
            CAREFUL[0] = False
        if arrived:
            return True
        if d.r8('spc_song') in FIGHT_SONGS:
            battle()
        if stats['battles'] > b0:
            continue
        n.finish()
        if d.pos() == (x, y):
            return True
    return d.pos() == (x, y)


def warp_to(x, y, expect, then=None):
    for _ in range(4):                       # a fight on the way can eat the step
        go(x, y)
        if then:
            d.step(then)
        d.wait(80)
        n.finish()
        if n.map_name() == expect:
            break
    ok = n.map_name() == expect
    print(f'warp -> {n.map_name()} {d.pos()}' + ('' if ok else f'  (expected {expect})'))
    if not ok:
        raise GameOver(f'expected {expect}')
    return ok


def low(p=50):
    return any(hp(m)[0] * 100 < hp(m)[1] * p for m in party())


def to_inn():
    go(62, 13); warp_to(62, 11, 'gallow', 'up'); gallow_inn(); warp_to(24, 37, 'flats', 'down')


def open_cells(name, cells):
    g = n.grid(name)
    for (x, y) in cells:
        g[y][x] = False


def gallow_inn():
    """From anywhere in Port Gallow: the Salt & Lantern, rest, back out."""
    stats['inn'] += 1
    warp_to(8, 6, 'gallow_inn', 'up')
    go(11, 6); n.talk('up', 1, 50)
    for _ in range(30):                      # greeting, price, Yes
        if not n.busy():
            break
        d.tap('a', after=40)
    n.finish()
    warp_to(8, 11, 'gallow', 'down')


ok = True
try:
    snap('start of chapter 2')
    # ---- the shell trail to Port Gallow (no fights on the trail) ----
    go(9, 16); n.finish()
    for wp in ((9, 17), (36, 17), (36, 14), (62, 14), (62, 13)):    # follow the trail, as the text suggests
        go(*wp)
    warp_to(62, 11, 'gallow', 'up')
    snap('port gallow')
    go(20, 11); snap('the market square')
    # ---- the harbourmaster ----
    warp_to(20, 6, 'gallow_office', 'up')
    go(8, 6); n.talk('up', 1, 50); n.finish()
    warp_to(6, 10, 'gallow', 'down')
    # ---- Osk at the moorings ----
    go(9, 31); n.talk('left', 1, 50); n.finish()
    snap('osk joins')
    print('party', party())
    if 1 not in party():
        raise GameOver('Osk did not join')
    gallow_inn()
    # ---- out to Wreck Hollow; level on the flats on the way ----
    warp_to(24, 37, 'flats', 'down')
    t0 = time.time()
    while min(lv(m) for m in party()) < 8 and time.time() - t0 < 900:
        if not (go(56, 19, careful=True) and go(46, 19, careful=True)) or low(55):
            to_inn()
    print(f'flats done: lv {[lv(m) for m in party()]} after {stats["battles"]} battles')
    if low(90):
        to_inn()
    go(38, 37)
    go(38, 50)
    warp_to(38, 50, 'wreck_1', 'up')
    snap('the halvard')

    def w1_lantern():
        go(13, 24); n.talk('down', 1, 50)
        for _ in range(30):
            if not n.busy():
                break
            d.tap('a', after=40)
        n.finish()
    while not go(10, 13, careful=True):     # back to the breach lantern when hurt
        w1_lantern()
    n.finish()
    if low(70):
        w1_lantern()
    while not go(19, 8, careful=True):
        w1_lantern()
    # ---- the orlop: the stamped crates, the hatch ----
    warp_to(19, 8, 'wreck_2', 'up')
    # ---- the lower deck: the capstan swings the boom ----
    go(10, 10); n.talk('up', 1, 50)
    for _ in range(30):
        if not n.busy():
            break
        d.tap('a', after=40)
    open_cells('wreck_2', [(13, 10), (14, 10), (15, 10)])
    snap('boom across')

    def lantern():
        go(24, 15); n.talk('up', 1, 50)
        for _ in range(30):                  # text, heal, Yes, File 1, saved
            if not n.busy():
                break
            d.tap('a', after=40)
        n.finish()
    while not go(24, 15, careful=True):
        pass
    lantern()
    warp_to(25, 16, 'wreck_hold', 'up')
    # ---- the Bilge Queen ----
    print(f'before boss: lv {[lv(m) for m in party()]} hp {[hp(m) for m in party()]} '
          f'tonics {d.r8("inventory", S["ITEM_TONIC"])}')
    go(10, 6)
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
    go(8, 6); n.talk('up', 1, 50); n.finish()
    snap('durrow')
    warp_to(6, 10, 'gallow', 'down')
    # ---- the Mawline ----
    warp_to(24, 37, 'flats', 'down')
    go(69, 30); n.finish(); d.wait(30); n.finish()
    open_cells('flats', [(70, 30), (71, 30), (72, 30), (73, 30)])
    snap('the mawline')
    go(76, 30)
    go(79, 30); d.wait(30)
    snap('east of the mawline')
    n.finish()
except GameOver as e:
    ok = False
    print('stopped:', e)
    snap('STOPPED')

frames = d.r16('play_frames') + (d.r16('play_frames', 2) << 16)
print(f'result: {"END OF CHAPTER" if ok else "FAILED"}  lv {[lv(m) for m in party()]}  battles {stats["battles"]} '
      f'(won {stats["won"]})  tonics {stats["tonics"]}  mends {stats["mend"]}  inn {stats["inn"]}  '
      f'play time {frames / 60 / 60:.1f} min (total, scripted)  wall {time.time() - t_start:.0f}s')
try:
    from PIL import Image
    o = Image.new('RGB', (256 * 4, 224 * ((len(shots) + 3) // 4)))
    for i, (_, im) in enumerate(shots):
        o.paste(im, ((i % 4) * 256, (i // 4) * 224))
    o.save('build/play_ch2.png')
except Exception as e:                       # noqa: BLE001
    print('no contact sheet:', e)
sys.exit(0 if ok else 1)
