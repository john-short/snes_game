#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 8, the Deep Clock, in the emulator.

Chains from build/ch7.state (Chapter 7's end at the gate_mouth camp) when it
exists for this ROM. Until Chapter 7's way down is built, it starts a New Game,
lets the prologue's opening play, then sets the party up as Chapter 7 leaves
it (all four, level CH8_LEVEL (default 41), tier-6 gear, a bag of medicine)
and warps them to the foot of the escapement stair. That set-up is a test
fixture, not a save: the flags of Chapters 1-7 are not set.

Plays: the escapement (three winders, tick and tock doors), the gears (one
winder, two pawls: wind, cross A, drop pawl A, back, wind, cross A and B, drop
pawl B, back, wind, cross all three; the first Hollow Keeper), the pendulum
shaft (bob ledges, the Regulator), the Hall of Keepers (Orla, Tobiah, Liss,
Hob, the empty plinth), the light wells (each hero alone down their own well,
a fight on the way), the crown (shrine), the heart (Orla, the Warden).
Exit status 0 = the Warden beaten (WARDEN_BEATEN); saves build/ch8.state just
before the heart.

Run from the repo root after a plain build:  python3 tools/emu/play_ch8.py
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'data'))
from drive import Driver  # noqa: E402
from nav import Nav  # noqa: E402
import playkit  # noqa: E402
from playkit import Play, GameOver, save_state, rom_hash  # noqa: E402

LEVEL = int(os.environ.get('CH8_LEVEL') or 41)
GEAR = {0: ('Keeper Blade', 'Coral Mail', 'Keeper Ring'), 1: ('Leviathan Tine', 'Coral Mail', 'Anchor Pin'),
        2: ('Archivist Rod', 'Lumen Robe', 'Ember Bead'), 3: ('Corvane Arms', 'Officer Coat', 'Gull Feather')}
BAG = {'Strong Tonic': 12, 'Tide Draught': 6, 'Oil Cask': 6, 'Smelling Salts': 6, 'Remedy': 4, 'Starwater': 2}


def flag(p, name):
    f = p.S['F_' + name]
    return bool(p.d.r8('flags', f // 8) & (1 << (f % 8)))


def setflag(p, name):
    f = p.S['F_' + name]
    w = p.d.e.wram
    w[p.S['flags'] + f // 8] |= 1 << (f % 8)


def live_grid(p):
    """The current map's collision from WRAM (map buffer + metatile attributes),
    so the bot sees what copytile changed (doors, spokes, pawls, shutters)."""
    d, S = p.d, p.S
    w = d.e.wram
    mw, mh = d.r16('map_w'), d.r16('map_h')
    attr = S['mt_attr'] & 0x1FFFF
    g = []
    for y in range(mh):
        row = []
        for x in range(mw):
            i = y * mw + x
            mt = w[0x10000 + i] | (w[0x18000 + i] << 8)
            row.append(bool(w[attr + mt] & 1))
        g.append(row)
    name = p.n.map_name()
    if name not in getattr(p.n, '_warps', {}):
        p.n._cache.pop(name, None)
        p.n.grid(name)                       # reads the map's warps once
    p.n._cache[name] = g
    return g


def setup_party(p):
    """Chapter 7's end, as a fixture: four heroes at LEVEL with tier-6 gear."""
    import gamedata as G
    from datac import char_stats
    d, S = p.d, p.S
    w = d.e.wram
    for ci in range(4):
        hp, lp, st, df, mg, rs, ag, lk = char_stats(ci, LEVEL)
        rec = bytearray(64)
        struct.pack_into('<H', rec, 0, LEVEL)
        struct.pack_into('<I', rec, 2, G.xp_for_level(LEVEL))
        struct.pack_into('<HHHHHHHHHHH', rec, 6, hp, hp, lp, lp, st, df, mg, rs, ag, lk, 0)
        wpn, arm, charm = GEAR[ci]
        rec[26], rec[27], rec[28] = G.item_id(wpn), G.item_id(arm), G.item_id(charm)
        mask = 0
        for i, a in enumerate(G.ARTS):
            if a[6] == ci and a[7] <= LEVEL:
                mask |= 1 << i
        struct.pack_into('<I', rec, 30, mask)
        base = S['chars'] + ci * 64
        w[base:base + 64] = bytes(rec)
        w[S['party'] + ci] = ci
    for name, k in BAG.items():
        w[S['inventory'] + G.item_id(name)] = k


def warp(p, name, x, y, facing='down'):
    d, S = p.d, p.S
    w = d.e.wram

    def put16(sym, v):
        w[S[sym]] = v & 0xFF
        w[S[sym] + 1] = v >> 8
    put16('warp_map', S['MAP_' + name.upper()])
    put16('warp_x', x)
    put16('warp_y', y)
    put16('warp_dir', {'down': 0, 'up': 1, 'left': 2, 'right': 3}[facing])
    put16('warp_pending', 1)
    d.wait(60)


def start_standalone():
    d = Driver()
    n = Nav(d)
    p = Play(d, n)
    d.wait(200)
    d.tap('start', after=30)
    d.tap('a', after=60)
    n.finish(limit=200)
    setup_party(p)
    p.f0 = p.frames()
    warp(p, 'clock_escapement', 3, 12, 'down')
    return p


def play_clock(p):
    d, n = p.d, p.n
    go, snap = p.go, p.snap

    def scene(until, limit=400):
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
        if not flag(p, name):
            raise GameOver(f'{what} did not happen (at {n.map_name()} {d.pos()})')

    def walk(x, y):
        live_grid(p)
        if not go(x, y):
            live_grid(p)
            if not go(x, y):
                raise GameOver(f'could not reach {x},{y} on {n.map_name()} (at {d.pos()})')

    def use(x, y, facing):
        """Stand next to cell (x, y) facing it and read/press it (A through prompts: Yes)."""
        back = {'up': (0, 1), 'down': (0, -1), 'left': (1, 0), 'right': (-1, 0)}
        for f in [facing] + [k for k in back if k != facing]:     # the given side first, then any other
            dx, dy = back[f]
            live_grid(p)
            if go(x + dx, y + dy):
                break
        else:
            raise GameOver(f'could not stand next to {x},{y} on {n.map_name()} (at {d.pos()})')
        p.talk_through(f, presses=80)
        live_grid(p)

    def leave_by(x, y, step, expect):
        live_grid(p)
        p.warp_to(x, y, expect, step)
        d.wait(30)
        scene(lambda: True, 200)
        live_grid(p)

    def homing(x, y, facing):
        def home():
            print(f'  home: the kept lamp at {x},{y}')
            use(x, y, facing)
        return home

    # ---- the escapement ----
    scene(lambda: flag(p, 'C8_ARRIVED'), 200)
    need('C8_ARRIVED', 'the arrival')
    snap('escapement')
    use(2, 14, 'up')                                          # the kept lamp: heal, save
    p.home, p.home_pct = homing(2, 14, 'up'), 55
    walk(13, 17)                                              # through the open sun door (x10)
    p.home = None                                             # past the doors: the next kept lamp is at the gears
    use(15, 19, 'up')                                         # winder 2: tock (moon doors open)
    need('CL_TOCK', 'the second winder')
    walk(20, 17)                                              # through the moon door (x17)
    use(22, 14, 'up')                                         # winder 3: tick
    leave_by(34, 17, 'right', 'clock_gears')

    # ---- the gears ----
    need('GR_SEEN', 'the gears')
    snap('gears')
    p.home = homing(1, 21, 'left')                            # the kept lamp at the pit's edge
    use(1, 21, 'left')
    use(4, 18, 'up')                                          # wind: A E-W, B N-S, C E-W
    walk(13, 19)                                              # across A (the first Hollow Keeper)
    need('GR_HOLLOW', 'the Hollow Keeper')
    use(13, 18, 'up')                                         # pawl A down
    need('GR_PA', 'pawl A')
    use(4, 18, 'up')                                          # wind: B E-W, C N-S
    walk(22, 19)                                              # across A and B
    use(22, 18, 'up')                                         # pawl B down
    need('GR_PB', 'pawl B')
    use(4, 18, 'up')                                          # wind: C E-W
    snap('gears set')
    leave_by(35, 19, 'right', 'clock_pendulum')

    # ---- the pendulum shaft and the Regulator ----
    need('PD_SEEN', 'the pendulum shaft')
    p.home = None
    snap('pendulum')
    use(4, 7, 'up')                                         # the kept lamp at the top

    def pend_home():
        print('  home: the nearest kept lamp in the shaft')
        if d.pos()[1] >= 28:
            use(22, 33, 'right')
        else:
            use(4, 7, 'up')
    p.home = pend_home
    walk(21, 32)
    use(22, 33, 'right')                                      # the kept lamp before the Regulator
    walk(12, 36)
    walk(8, 36)                                               # x9: the Regulator
    scene(lambda: flag(p, 'REGULATOR_BEATEN'), 600)
    need('REGULATOR_BEATEN', 'the Regulator')
    snap('regulator beaten')
    leave_by(1, 36, 'left', 'clock_keepers')

    p.home = None
    # ---- the Hall of Keepers ----
    need('K8_SEEN', 'the Hall')
    use(5, 15, 'left')                                        # Orla (sign cells x4-5)
    need('K8_ORLA', 'the first memory')
    snap('memory: orla')
    use(16, 12, 'up')                                         # Tobiah
    need('K8_TOBIAH', 'Tobiah')
    use(24, 12, 'up')                                         # Liss
    need('K8_LISS', 'Liss')
    use(24, 19, 'up')                                       # Hob: verse 1
    need('VERSE1', 'the first verse')
    use(32, 19, 'up')                                       # the empty plinth
    need('K8_PLINTH', 'the plinth')
    leave_by(38, 14, 'right', 'clock_wells')

    # ---- the light wells ----
    need('W8_SEEN', 'the wells')
    snap('wells')
    for who, sign, face, done in (('osk', (15, 10), 'up', 'WL_OSK'), ('pell', (26, 19), 'right', 'WL_PELL'),
                                  ('tamsin', (20, 28), 'right', 'WL_TAM'), ('mira', (5, 19), 'left', 'WL_MIRA')):
        use(16, 20, 'up')                                     # the dial: the next hero goes
        if not flag(p, 'W8_ON'):
            raise GameOver(f'the dial did not send {who}')
        print(f'  {who} alone: party {p.party()}')
        use(*sign, face)
        need(done, f'{who}\'s well')
        if p.party() != [0, 1, 2, 3]:
            raise GameOver(f'party not rejoined after {who}: {p.party()}')
    need('CL_LIFT', 'the lift')
    use(16, 20, 'up')                                         # ride the lift down
    d.wait(60)
    scene(lambda: n.map_name() == 'clock_crown', 200)

    # ---- the crown ----
    need('CL_CROWN', 'the crown')
    snap('crown')
    use(15, 13, 'up')                                         # the last kept lamp
    save_state(d, 'build/ch8.state', 'build/ch8.rom')
    leave_by(10, 9, 'up', 'clock_heart')

    # ---- the heart ----
    snap('heart')
    print(f'  before the Warden: lv {[p.lv(m) for m in p.party()]} hp {[p.hp(m) for m in p.party()]}')
    walk(16, 28)
    d.step('up')
    d.wait(30)
    # the flag is set right after the fight; the scene then ends at the title (EndingSequence is
    # still a stub), which clears RAM, so look for it before tapping on
    won = False
    for _ in range(900):
        if d.r8('spc_song') in p.FIGHT:
            p.battle()                     # raises GameOver if the party falls
            if p.form_name() == 'warden':
                won = True                 # battle() taps on through the scene to the title
                break
            continue
        if flag(p, 'WARDEN_BEATEN'):
            won = True
            break
        d.tap('a', after=30)
    if not won:
        raise GameOver(f'the Warden did not happen (at {n.map_name()} {d.pos()})')
    snap('warden beaten')
    for _ in range(120):
        d.tap('a', after=30)
    snap('after the Warden')


if __name__ == '__main__':
    chain = os.path.exists('build/ch7.state') and os.path.exists('build/ch7.rom') \
        and open('build/ch7.rom').read() == rom_hash()
    if chain:
        p = Play.from_state('build/ch7.state', 'build/ch7.rom', 'tools/emu/play_ch7.py')
        raise SystemExit('chain from ch7.state: the gate_mouth -> escapement walk is not written yet')
    p = start_standalone()
    ok = True
    try:
        play_clock(p)
    except GameOver as e:
        ok = False
        print('stopped:', e)
        p.snap('STOPPED')
    p.report(ok, 'build/play_ch8.png')
    sys.exit(0 if ok else 1)
