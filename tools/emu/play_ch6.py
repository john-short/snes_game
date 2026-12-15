#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 6, part 1 (the sand-yacht, the
Skerry Light, Gale Rock Station) in the emulator.

Continues from the end of Chapter 5 (build/ch5_end.state: the sea-gate;
play_ch5.py is run first if the state is missing or stale). Sits through
Hob's bed scene in Brindle, boards the Gristle with Teo, sails to Hask (the
elders), sails to the Skerry Light (four vent valves, the names, the Cinder
Matron, the relighting), sails north to Gale Rock (the sentry, the wind hall
and its vane, the barracks, the gallery, the Tempest Roc, Corvane at the
telescope), then Interlude A (the tide call at the Gale landing, the race to
the abbey, the flooding court, cloister and nave with their three caches,
the chancel) and the Mire Light (tools/emu/play_ch6_mire.py). Fights on the
way are fought with the shared battle policy. LS_SAVE_IA=1 stops at the start
of the race and saves build/ch6_ia.state (for debugging the world map).
Exit status 0 = the Mire Light lit (saves build/ch6_end.state).

Run from the repo root after a plain build:  python3 tools/emu/play_ch6.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, GameOver, save_state  # noqa: E402
from play_ch6_mire import play_mire, leave_mire  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'maps'))
import tower_puzzles  # noqa: E402
from ch6 import PAD  # noqa: E402  (void rows over the puzzle rooms: map y = room y + PAD)

p = Play.from_state('build/ch5_end.state', 'build/ch5_end.rom', 'tools/emu/play_ch5.py')
p.auto_heal_pct = 40     # patch up from the menu after a fight (Gale jelly pairs and Mire packs wipe a worn party)
d, n, S = p.d, p.n, p.S
go, warp_to, snap, low, party, lv = p.go, p.warp_to, p.snap, p.low, p.party, p.lv

# world-map docks (tools/art/m7world.py DOCKS)
DOCK = {'brindle': (268, 924), 'gallow': (318, 668), 'hask': (712, 736), 'skerry': (876, 900), 'gale': (868, 236),
        'abbey': (562, 742), 'mire': (444, 932)}


def flag(name):
    f = S['F_' + name]
    return bool(d.r8('flags', f // 8) & (1 << (f % 8)))


def scene(until, limit=400):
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


def out_with_scene(where):
    """A relight scene ends by taking the party out to the isle (whole-game review r1)."""
    scene(lambda: n.map_name() == where, 300)
    if n.map_name() != where:
        raise GameOver(f'the relight scene did not end on {where} (at {n.map_name()} {d.pos()})')
    print(f'  out with the scene: {where} {d.pos()}')


def need(name, what):
    if not flag(name):
        raise GameOver(f'{what} did not happen (at {n.map_name()} {d.pos()})')


def shrine(x, y, facing='up'):
    """A shrine lamp at (x, y): stand south of it (or as `facing` says), heal and save."""
    dx, dy = {'up': (0, 1), 'down': (0, -1), 'left': (1, 0), 'right': (-1, 0)}[facing]
    for _ in range(3):
        go(x + dx, y + dy)
        p.talk_through(facing, presses=60)
        if not low(99):
            return
    print('  (shrine did not heal)')


def grind_floor(target, a, b, rest, limit=420):
    """Walk between a and b on this floor until everyone is at `target` (the world-map
    grind points can't be sailed to); `rest` when someone is low."""
    t0 = time.time()
    p.home = rest
    while min(lv(m) for m in party()) < target and time.time() - t0 < limit:
        if not (go(*a, careful=True) and go(*b, careful=True)) or low(55):
            rest()
    p.home = None
    rest()
    print(f'  floor grind done: lv {[lv(m) for m in party()]}')


def board(x0, x1, y):
    """Walk onto a landing row (its trigger asks to board the Gristle; yes)."""
    go((x0 + x1) // 2, y - 1)
    for _ in range(3):
        d.step('down')
        for _ in range(40):
            if d.r16('world_on'):
                break
            d.tap('a', after=20)
        if d.r16('world_on'):
            d.wait(60)
            return
    raise GameOver(f'could not board at {n.map_name()} {d.pos()}')


def sail(where):
    print(f'  sailing to {where} from {d.r16("w_x") // 64},{d.r16("w_y") // 64}')
    p.sail(*DOCK[where])
    d.wait(60)
    n.finish()
    print(f'  ashore: {n.map_name()} {d.pos()}  lv {[lv(m) for m in party()]}')


def grind_world(target, limit=900):
    """Sail back and forth on the Skerries basin until everyone is at `target`."""
    t0 = time.time()
    pts = [(780, 820), (700, 860), (820, 760)]
    k = 0
    while min(lv(m) for m in party()) < target and time.time() - t0 < limit:
        try:
            p.sail(*pts[k % len(pts)], dock=False)
        except GameOver as e:
            if 'no way' not in str(e):
                raise
            print('  (grind point not sailable:', e, ')')
        k += 1
        if k > 30:
            break
    print(f'  grind done: lv {[lv(m) for m in party()]}')


def wind_hall():
    """Gale Rock's wind hall: re-plan with tools/data/tower_puzzles.WindHall from where Mira stands after
    every step (a slide, a fight or a text box can't throw it off): first to the chest nook at the upper
    draught's east end, then to the stair."""
    hall, P = tower_puzzles.WindHall(), PAD['gale_1']
    g = n.grid('gale_1')
    for (x, y) in hall.floor:                                 # nav must not walk into a draught
        if y in hall.HI + hall.LO:
            g[y + P][x] = True
    nook = (hall.CHEST[0], hall.CHEST[1] + 1)
    got_chest = False
    for _ in range(400):
        if n.map_name() != 'gale_1':                         # up the stair: through
            return
        x, y = d.pos()
        y -= P
        hi, lo = flag('G6_HI_E'), flag('G6_LO_E')
        if (x, y) in hall.GOAL:
            return
        if not got_chest and (x, y) == nook and hi:
            p.talk_through('up')
            got_chest = True
            continue
        goal = (lambda s: (s[0], s[1]) == nook and s[2]) if not got_chest else (lambda s: (s[0], s[1]) in hall.GOAL)
        path = tower_puzzles.bfs((x, y, hi, lo), hall.succ, goal)[0]
        if not path:
            raise GameOver(f'wind hall: no way on from {x},{y} hi={hi} lo={lo}')
        act, dirn = path[0]
        if act == 'go':
            d.step(dirn)
        else:
            p.talk_through(dirn)
            snap(f'wind hall: {act} hi={flag("G6_HI_E")} lo={flag("G6_LO_E")}')
        for _ in range(80):
            if d.r8('spc_song') in p.FIGHT:
                p.battle()
                continue
            if not n.busy():
                break
            d.tap('a', after=10)
        n.finish()
    raise GameOver(f'wind hall: lost at {d.pos()}')


ok = True
try:
    # ---- Brindle: Hob's bed ----
    scene(lambda: flag('S6_TOLD'), 300)
    need('S6_TOLD', "Hob's bed scene")
    snap('hob bed')
    warp_to(12, 4, 'tolle_1f')
    warp_to(7, 12, 'brindle')
    warp_to(20, 22, 'brindle_bay')          # down the harbour stair (Brindle is cut at the sea wall)
    go(20, 10)
    p.talk_through('right', presses=60)
    for _ in range(60):
        if d.r16('world_on'):
            break
        d.tap('a', after=20)
    if not d.r16('world_on'):
        raise GameOver('did not board the Gristle with Teo')
    d.wait(60)
    snap('world map')
    # ---- Hask ----
    sail('hask')
    scene(lambda: flag('HASK_SEEN'), 200)
    go(18, 24)
    p.talk_through('up', presses=80)
    scene(lambda: flag('ELDERS_DONE'), 200)
    need('ELDERS_DONE', 'the elders')
    snap('hask elders')
    p.buy('Narwhal Pike', 'Squall Sabre', 'Long Musket', 'Lamplight Rod', 'Deep Tonic', 'Deep Tonic', 'Deep Tonic',
          'Sea Salve', 'Sea Salve')   # the Hask smith (shop hask)
    board(14, 22, 35)
    # ---- the Skerry Light ----
    grind_world(27)
    sail('skerry')
    scene(lambda: flag('K6_ARRIVED'), 200)
    shrine(15, 14)
    warp_to(17, 10, 'skerry_1', 'up')
    go(4, 23); p.talk_through('up')
    need('SK_V1', 'valve 1')
    p.open_cells('skerry_1', [(x, y) for x in range(2, 25) for y in (17, 18)])
    go(21, 23); p.talk_through('up')                          # chest
    shrine(8, 25)
    warp_to(12, 11, 'skerry_2', 'up')
    # floor 2, the switch-back (docs/DESIGN.md "Tower puzzles"): wheel B past the cold east channel
    # first (the stair's steam), back across, then wheel A (the lava goes east, the west channel cools)
    P2 = PAD['skerry_2']
    shrine(16, 24 + P2)
    go(22, 17 + P2); p.talk_through('up')                     # wheel B (22,16)
    need('K6_B', 'wheel B')
    snap('skerry 2: stair steam shut')
    p.open_cells('skerry_2', [(3, 12 + P2), (4, 12 + P2)])    # the stair vent is shut
    go(23, 22 + P2); p.talk_through('up')                     # chest (23,21)
    go(13, 15 + P2); p.talk_through('up')                     # wheel A (13,14)
    need('K6_A', 'wheel A')
    snap('skerry 2: lava sent east')
    p.open_cells('skerry_2', [(x, y + P2) for x in (6, 7) for y in range(11, 26)])  # row 26 is the rim
    g = n.grid('skerry_2')
    for y in range(11, 27):
        for x in (18, 19):
            g[y + P2][x] = True
    warp_to(3, 11 + P2, 'skerry_3', 'up')
    # floor 3, the three jets: both south wheels (the seam goes hot, then cold), cross, the west wheel
    P3 = PAD['skerry_3']
    seam = [(x, y + P3) for x in range(1, 23) for y in (19, 20)]

    def seam_hot(hot):
        g = n.grid('skerry_3')
        for (x, y) in seam:
            g[y][x] = hot
    go(6, 23 + P3); p.talk_through('left')                    # middle wheel (5,23)
    need('K6_M', 'the middle wheel')
    snap('skerry 3: seam hot')
    seam_hot(True)
    go(18, 23 + P3); p.talk_through('right')                  # east wheel (19,23)
    need('K6_E', 'the east wheel')
    seam_hot(False)
    shrine(18, 17 + P3)                                       # the lamp north of the seam
    go(3, 18 + P3); p.talk_through('up')                      # west wheel (3,17)
    need('K6_W', 'the west wheel')
    snap('skerry 3: jets shut, seam hot')
    seam_hot(True)
    p.open_cells('skerry_3', [(x, y + P3) for x in range(9, 15) for y in (11, 12)])
    go(12, 15 + P3); scene(lambda: flag('SK_NAMES'), 120)
    for _ in range(4):                                        # heal, walk to the stair; a fight on the way: back
        shrine(18, 17 + P3)
        go(11, 12 + P3)
        if not low(80):
            break
    print(f'before the Matron: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]}')
    warp_to(11, 11 + PAD['skerry_3'], 'skerry_top', 'up')
    go(10, 20)
    d.step('up'); d.wait(30)
    scene(lambda: flag('SKERRY_LIT'), 600)
    need('SKERRY_LIT', 'the Skerry relighting')
    snap('skerry lit')
    out_with_scene('skerry_isle')                             # the relight scene takes the party out
    board(14, 21, 29)
    # ---- Gale Rock Station ----
    sail('gale')
    scene(lambda: flag('G6_ARRIVED'), 200)
    shrine(12, 13)
    go(17, 13); p.talk_through('up', presses=80)
    scene(lambda: flag('G6_M1'), 200)
    need('G6_M1', 'the sentry')
    if low(70):                                               # the stove is upstairs and the hall is one-way-ish
        shrine(12, 13)
    warp_to(17, 10, 'gale_1', 'up')
    scene(lambda: flag('G6_F1'), 100)
    wind_hall()                                               # two draughts, two vane levers (DESIGN "Tower puzzles")
    d.wait(30); n.finish()
    if n.map_name() != 'gale_2':
        raise GameOver(f'the wind hall did not end on gale_2 ({n.map_name()} {d.pos()})')
    scene(lambda: flag('G6_F2'), 100)
    shrine(8, 12)
    go(6, 11); p.talk_through('up')
    need('G6_ORDERS', 'the order book')
    go(12, 15); p.talk_through('up', presses=60)
    scene(lambda: flag('G6_M2'), 100)
    if low(60):
        shrine(8, 12)                                         # gale2 packs hit hard: full HP before the chest run
    go(24, 19); p.talk_through('up')                          # chest
    shrine(8, 12)
    go(21, 13); p.talk_through('up', presses=60)
    scene(lambda: flag('G6_M3'), 100)
    need('G6_M3', 'the sergeant')
    shrine(8, 12)
    grind_floor(31, (9, 13), (20, 13), lambda: shrine(8, 12))   # the Mire wants ~31-33
    warp_to(21, 10, 'gale_gallery', 'up')
    scene(lambda: flag('G6_GALLERY'), 100)
    snap('gallery')
    go(18, 16); p.talk_through('up')                          # chest
    for _ in range(4):                                        # back to the stove before the Roc
        if not low(80):
            go(30, 10)
            if not low(80):
                break
        warp_to(3, 9, 'gale_2', 'up')
        shrine(8, 12)
        warp_to(21, 10, 'gale_gallery', 'up')
    warp_to(31, 9, 'gale_top', 'up')
    print(f'before the Roc: lv {[lv(m) for m in party()]} hp {[p.hp(m) for m in party()]}')
    go(10, 20)
    d.step('up'); d.wait(30)
    scene(lambda: flag('G6_CORVANE') and flag('GALE_LIT'), 700)
    need('GALE_LIT', 'the Gale relighting')
    snap('gale lit')
    print(f'  field heal after the Roc: {p.field_heal(70)} dose(s)')

    # ---- Interlude A: the tide comes back ----
    out_with_scene('gale_isle')                               # the relight scene takes the party out
    shrine(12, 13)
    board(14, 21, 27)                                         # the tide call, then aboard
    need('IA_RACE', 'the tide call')
    if os.environ.get('LS_SAVE_IA'):                          # debugging: a state at the start of the race
        save_state(d, 'build/ch6_ia.state', 'build/ch6_ia.rom')
        sys.exit(0)
    t_race = p.frames()
    sail('abbey')
    scene(lambda: flag('IA_LEAD'), 200)
    need('IA_LEAD', 'the camp scene')
    print(f'  race: {(p.frames() - t_race) / 60:.0f} s, tide {"first" if flag("IA_SLOW") else "behind"}')
    snap('camp')
    go(26, 34); p.talk_through('up')                          # the three sisters in the camp
    go(9, 30); p.talk_through('left')
    go(3, 16); p.talk_through('left')                         # a sister's bundle (lost if slow)
    go(30, 17); p.talk_through('up')
    need('IA_R3', 'rousing the sisters')
    warp_to(35, 11, 'abbey_cloister', 'up')
    scene(lambda: flag('IA_CLOISTER'), 60)
    snap('cloister flood')
    go(29, 20); p.talk_through('right')                       # Bel
    need('IA_CHILD', 'finding Bel')
    go(4, 7); p.talk_through('up')                            # the oil cask
    warp_to(17, 4, 'abbey_nave', 'up')
    scene(lambda: flag('IA_NAVE'), 60)
    go(26, 15); p.talk_through('right')                       # the medicine chest
    go(15, 12)
    d.step('up'); d.wait(30)
    scene(lambda: flag('IA_DONE') and d.r16('world_on'), 400)
    need('IA_DONE', 'the chancel scene')
    p.buy('Reefplate', 'Reefplate', 'Signal Coat', 'Tidesilk Robe', 'Steady Hand', 'Deep Tonic', 'Deep Tonic',
          'Sea Salve')   # a sail back to Veil (shop veil_late)
    print(f'  caches: {[flag("IA_GOT%d" % i) for i in (1, 2, 3)]}')
    d.wait(60)

    # ---- the Mire Light (tools/emu/play_ch6_mire.py) ----
    sail('mire')
    play_mire(p)
    leave_mire(p)
    save_state(d, 'build/ch6_end.state', 'build/ch6_end.rom')
except GameOver as e:
    ok = False
    print('stopped:', e)
    snap('STOPPED')

p.report(ok, 'build/play_ch6.png')
sys.exit(0 if ok else 1)
