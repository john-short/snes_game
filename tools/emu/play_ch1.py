#!/usr/bin/env python3
"""Normal-settings playthrough of Chapter 1 in the emulator.

Plays from New Game at level 1 with no test overrides, the way a player
would: reads the note, gets Rhee's tonics, levels up on the drained seabed
(resting at the inn when hurt), climbs the lighthouse, goes down through the
trapdoor, turns the sluice on floor 2, beats the Hermit King, reads the
journal and leaves by the cave mouth.

Battles use a simple policy: under 40% HP Mend (or a Tonic without LP),
otherwise Glimmer while LP lasts (keeping 4 for Mend), then Fight. Prints a log and saves build/play_ch1.png (key moments).
Exit status 0 = reached the end of the chapter.

Run from the repo root after a plain build:  python3 tools/emu/play_ch1.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import Driver  # noqa: E402
from nav import Nav  # noqa: E402

d = Driver()
n = Nav(d)
S = d.sym
import playkit  # noqa: E402
reading = playkit.Reading(d.e, S)
playkit._READING[0] = reading
FIGHT_SONGS = {S['SONG_BATTLE'], S['SONG_BATTLE2'], S['SONG_SKIRMISH'], S['SONG_BOSS']}
stats = {'battles': 0, 'won': 0, 'lost': 0, 'tonics': 0, 'inn': 0, 'frames0': 0}
fights = playkit.Fights(d, FIGHT_SONGS, stats, n.map_name)
shots = []
t_start = time.time()


def lv():
    return d.r8('chars', 0)


def hp():
    return d.r16('chars', 6), d.r16('chars', 8)


def snap(tag):
    shots.append((tag, d.e.image().copy()))
    print(f'  [snap {len(shots)}] {tag}: {n.map_name()} {d.pos()} lv {lv()} hp {hp()}')


GameOver = playkit.GameOver


def list_to(idx):
    """Battle Arts/Item list: cursor to row idx (the list opens on the last pick: command memory)."""
    for _ in range(40):
        c = d.r16('bt_cursor')
        if c == idx:
            return
        d.tap('down' if c < idx else 'up', after=10)


def command(row):
    for _ in range(6):
        if d.r16('bt_cursor') == row:
            break
        d.tap('down', after=10)
    d.tap('a', after=24)


def battle():
    """Fight one battle, seeded and replayed after a loss like every chain script
    (playkit.Fights; docs/WORKFLOW.md "Deterministic tests")."""
    return fights.run(battle_once, d.r16('bt_form'), lambda: [0], lambda m: hp(), lambda m: lv(),
                      boss=d.r8('spc_song') == S['SONG_BOSS'])


def battle_once():
    """Fight one battle to the end. Returns True if won."""
    stats['battles'] += 1
    boss = d.r8('spc_song') == S['SONG_BOSS']
    idle = 0
    acted_at = -1000
    f = 0
    waited = 0
    while True:
        song = d.r8('spc_song')
        if song == S['SONG_GAMEOVER']:
            stats['lost'] += 1
            raise GameOver()
        if song not in FIGHT_SONGS and song != S['SONG_VICTORY']:
            if hp()[0] == 0:
                stats['lost'] += 1
                raise GameOver()
            idle += 1
            if idle > 12:
                break
            d.tap('a', after=8); f += 10
            continue
        idle = 0
        if song in FIGHT_SONGS and d.r16('bt_mcur') and f - acted_at > 30:
            h, mh = d.r16('b_hp', 0), d.r16('b_mhp', 0)
            if os.environ.get('PLAY_LOG'):
                print(f'    turn: mira {h}/{mh} enemies {[d.r16("b_hp", 8 + 2 * i) for i in range(4)]} '
                      f'tonics {d.r8("inventory", S["ITEM_TONIC"])}')
            lp = d.r16('b_lp', 0)
            heal_at = 55 if n.map_name().startswith('gull') else 40   # no inn down there
            if h * 100 < mh * heal_at and lp >= 4 and lv() >= 3:
                command(1)                 # Arts
                list_to(1)                 # Mend
                d.tap('a', after=24)
                d.tap('a', after=24)       # on Mira
                stats['mend'] = stats.get('mend', 0) + 1
            elif h * 100 < mh * heal_at and d.r8('inventory', S['ITEM_TONIC']) > 0:
                command(2)                 # Item
                list_to([i for i in range(1, 50) if d.r8('inventory', i)].index(S['ITEM_TONIC']))
                d.tap('a', after=24)       # Tonic
                d.tap('a', after=24)       # on Mira
                stats['tonics'] += 1
            elif lp >= 7:
                command(1)                 # Arts: Glimmer (light; bats are weak to it)
                list_to(0)
                d.tap('a', after=24)
                d.tap('a', after=24)       # first enemy
            else:
                command(0)                 # Fight
                d.tap('a', after=24)       # first enemy
            acted_at = f
            f += 70
            waited = 0
            continue
        if song in FIGHT_SONGS and waited < 40:
            # don't tap blindly during the round: a stray A could pick a
            # command the moment the menu opens. Messages advance by themselves.
            d.wait(10); f += 10; waited += 1
            continue
        d.tap('a', after=8); f += 10
    if hp()[0] == 0 or d.r8('spc_song') == S['SONG_GAMEOVER']:      # field record: b_hp is reused after a fight
        stats['lost'] += 1
        raise GameOver()
    stats['won'] += 1
    print(f'  battle {stats["battles"]} won on {n.map_name()} {d.pos()}: lv {lv()} hp {hp()}')
    if boss:
        print(f'  boss beaten: lv {lv()} hp {hp()}')
    n.finish()
    return True


orig_step = d.step


class Retreat(Exception):
    pass


CAREFUL = [False]


def step(dn, *a, **k):
    r = orig_step(dn, *a, **k)
    if d.r8('spc_song') in FIGHT_SONGS:
        battle()
        # retreat to heal: HP, or LP for Mend (the field copy in chars+10; b_lp is the battle's)
        # (keep one Mend in hand in the cave: the walk back to a shrine has fights too)
        cave = n.map_name().startswith('gull')
        # out of tonics in the cave: any real damage sends her back to a shrine
        dry = cave and d.r8('inventory', S['ITEM_TONIC']) == 0
        if CAREFUL[0] and (low(88 if dry else 72 if cave else 45) or d.r16('b_lp', 0) < 4
                           or d.r16('chars', 10) < (8 if cave else 4)):
            raise Retreat()
    return r


d.step = step


def go(x, y, tries=10, careful=False):
    """Walk to (x, y), fighting on the way. careful: give up after a fight
    that leaves Mira hurt, so the caller can go and heal."""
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
        cave = n.map_name().startswith('gull')
        dry = cave and d.r8('inventory', S['ITEM_TONIC']) == 0
        if careful and stats['battles'] > b0 and low(88 if dry else 72 if cave else 45):
            return False
        if stats['battles'] > b0:
            continue
        n.finish()
        if d.pos() == (x, y):
            return True
    return d.pos() == (x, y)


def warp_to(x, y, expect):
    go(x, y)
    d.wait(80)
    n.finish()
    ok = n.map_name() == expect
    print(f'warp -> {n.map_name()} {d.pos()}' + ('' if ok else f'  (expected {expect})'))
    return ok


STAIR_UP, STAIR_DOWN = (20, 2), (20, 22)   # the harbour stair through the sea wall (ts_brindle.STAIRS)


def to_village():
    """Brindle is two maps cut at the sea wall: from the bay, up the harbour stair."""
    if n.map_name() == 'brindle_bay':
        warp_to(*STAIR_UP, 'brindle')


def to_bay():
    if n.map_name() == 'brindle':
        warp_to(*STAIR_DOWN, 'brindle_bay')


def rest_at_inn():
    """From anywhere in Brindle (village or bay): Rhee's inn (free), back out to where we were."""
    stats['inn'] += 1
    bay = n.map_name() == 'brindle_bay'
    to_village()
    go(*INN_DOOR); d.wait(80); n.finish()
    go(11, 8); n.talk('up', 1, 50); n.finish()   # Rhee behind her bar
    go(7, 12); d.wait(80); n.finish()
    if bay:
        to_bay()


def shrine(face='up'):
    """Talk to a shrine lamp: heal, then record the journey (save slot 1)."""
    n.talk(face, 1, 50)
    calm = 0
    for _ in range(40):                    # text, Yes, File 1, "saved", back to the field
        if n.busy():
            calm = 0
            d.tap('a', after=40)
        else:
            calm += 1
            if calm >= 3:
                break
            d.wait(10)
    stats['shrine'] = stats.get('shrine', 0) + 1


def low(p=45):
    h, mh = hp()
    return h * 100 < mh * p


# ---------------------------------------------------------------------------
d.wait(200); d.tap('start', after=30); d.tap('a', after=60)
d.wait(100); n.finish(); d.wait(30)
snap('prologue done, wake up')
go(10, 5); n.talk('up', 1, 60); n.finish(); print('note read')
warp_to(12, 5, 'tolle_1f')
warp_to(7, 12, 'brindle')
snap('village')
INN_DOOR = (25, 7)
warp_to(*INN_DOOR, 'inn')
go(11, 8); n.talk('up', 1, 50); n.finish()
print('tonics', d.r8('inventory', S['ITEM_TONIC']))
warp_to(7, 12, 'brindle')

# ---- level up on the seabed (the bay map: y = village y - 20) ----
to_bay()
g = n.grid('brindle_bay')
lane = [(x, 8) for x in range(22, 31) if not g[8][x]]
a, b = lane[0], lane[-1]
print('grinding between', a, b)
t0 = time.time()
while lv() < 4 and time.time() - t0 < 1500:
    go(*a, careful=True) and go(*b, careful=True)
    if low():
        rest_at_inn()
print(f'seabed done: lv {lv()} after {stats["battles"]} battles ({stats["inn"]} inn rests)')
snap('seabed')
h, mh = hp()
if h < mh:
    rest_at_inn()

# ---- lighthouse ----
to_village()
warp_to(41, 7, 'lh_base')
warp_to(11, 4, 'lh_stair')
go(10, 7); n.talk('up', 1, 50); n.finish()
warp_to(11, 4, 'lh_lamp')
go(7, 7); d.wait(30); n.finish(); snap('lamp room')
warp_to(7, 9, 'lh_stair')
warp_to(7, 9, 'lh_base')
go(3, 9); n.talk('up', 1, 50); n.finish(); snap('trapdoor')
go(9, 10); shrine('up')
warp_to(3, 8, 'gull_1')
snap('gull 1')
# level to 5 on floor 1 (at 4, a RNG drift left Mira out of tonics on floor 3: dev cb1c880), climbing back to the keepers' shrine when hurt
g1 = n.grid('gull_1')
t0 = time.time()
while lv() < 5 and time.time() - t0 < 1500:
    # RNG drifts with any timing change (audio included): heal whenever a careful
    # go() gave up after a costly fight, not only at the end of a full lap
    lap = go(15, 9, careful=True) and go(24, 12, careful=True) and go(15, 9, careful=True)
    if not lap or low(72):
        warp_to(4, 3, 'lh_base'); go(9, 10); shrine('up'); warp_to(3, 8, 'gull_1')
print(f'floor 1 done: lv {lv()}')
if low(80) or d.r16('chars', 10) < 10:          # HP or LP short: one more shrine visit
    warp_to(4, 3, 'lh_base'); go(9, 10); shrine('up'); warp_to(3, 8, 'gull_1')

# ---- the cave ----
ok = True
try:
    tries = 0
    while not go(33, 26, careful=True) or low(60):   # floor 1 to the stairs, retreating to the shrine when hurt
        tries += 1
        if tries > 25:
            raise GameOver(f'cannot cross Gull Cave floor 1 at lv {lv()}')
        warp_to(4, 3, 'lh_base'); go(9, 10); shrine('up'); warp_to(3, 8, 'gull_1')
    warp_to(33, 27, 'gull_2') or warp_to(34, 27, 'gull_2')
    snap('gull 2')
    def hub_heal():
        go(18, 10); shrine('up')

    def ready():                            # what a careful player wants before a long walk
        return not low(75) and d.r16('chars', 10) >= 10
    hub_heal()
    def drained():
        f = S['F_DRAINED']
        return bool(d.r8('flags', f // 8) & (1 << (f % 8)))
    for _ in range(4):                      # a fight on the wheel's cell can eat the talk
        tries = 0
        while not go(40, 4, careful=True):
            tries += 1
            if tries > 25:                  # fail fast instead of looping forever (a no-grind run at L2)
                raise GameOver(f'cannot reach the sluice wheel at lv {lv()}')
            hub_heal()
        n.talk('up', 1, 50); n.finish()
        if drained():
            break
        print('  sluice talk eaten, retrying')
    if not drained():
        raise GameOver('sluice not turned')
    if not ready():
        hub_heal()
    tries = 0
    while not go(30, 20, careful=True):
        tries += 1
        if tries > 25:
            raise GameOver(f'cannot reach the stair down at lv {lv()}')
        hub_heal()
    if low(70):
        hub_heal(); go(30, 20)
    for _ in range(4):
        d.step('down')
    warp_to(21, 30, 'gull_3') or warp_to(22, 30, 'gull_3')
    snap('gull 3')
    def top_heal():                        # the floor's top light; a fight on the way can eat the talk
        for _ in range(4):                 # from below: the cave dressing put a boulder at (21, 4)
            go(22, 5); shrine('up')
            if not low(90):
                return
        print('  (gull 3 shrine did not heal)')
    top_heal()
    tries = 0
    while not go(21, 27, careful=True):    # hurt: heal at the nearer shrine (top, or the last light below)
        tries += 1
        if tries > 25:
            raise GameOver(f'cannot reach the den at lv {lv()}')
        up, down = n.path(22, 5), n.path(21, 27)
        if up is not None and down is not None and len(down) < min(len(up), 8):
            go(21, 27)                     # the den's light is only a few steps on
            break
        top_heal()
    shrine('right')                        # the last light before the den
    go(19, 28)
    warp_to(19, 29, 'gull_boss') or warp_to(20, 29, 'gull_boss')
    print(f'before boss: lv {lv()} hp {hp()} tonics {d.r8("inventory", S["ITEM_TONIC"])}')
    go(10, 7); d.wait(60)
    for _ in range(40):
        if d.r8('spc_song') in FIGHT_SONGS:
            battle()
            break
        d.tap('a', after=20)
    snap('after boss')
    go(10, 12); n.talk('up', 1, 40); snap('journal'); n.finish()
    print('journal in bag:', d.r8('inventory', S['ITEM_HOBS_JOURNAL']) if 'ITEM_HOBS_JOURNAL' in S else '?')
    go(10, 22); d.step('down'); d.wait(60); n.finish(); d.wait(90); n.finish()
    snap('the flats')
    if n.map_name() != 'flats':
        raise GameOver('did not reach the Dry Flats')
    # hand over to play_ch2.py: the state is only valid for this exact ROM
    import hashlib
    rom_hash = hashlib.sha1(open('build/lantern.sfc', 'rb').read()).hexdigest()
    open('build/ch1_end.state', 'wb').write(d.e.save_state())
    open('build/ch1_end.rom', 'w').write(rom_hash)
    playkit.save_reading('build/ch1_end.state')
    playkit.save_emulated(d, 'build/ch1_end.state')
except GameOver:
    ok = False
    snap('GAME OVER')

frames = d.r16('play_frames') + (d.r16('play_frames', 2) << 16)
print(f'reading: {reading.secs / 60:.1f} min ({playkit.READ_WPM} wpm + {playkit.READ_BOX:.0f} s a box); '
      f'with reading {frames / 3600 + reading.secs / 60:.1f} min')
print(playkit.emulated_line(d))
print(f'result: {"END OF CHAPTER" if ok else "GAME OVER"}  lv {lv()}  battles {stats["battles"]} '
      f'(won {stats["won"]})  tonics used {stats["tonics"]}  inn {stats["inn"]}  retries {stats.get("retries", 0)}  '
      f'play time {frames / 60 / 60:.1f} min (scripted, text skipped)  wall {time.time() - t_start:.0f}s')
fights.report()
try:
    from PIL import Image
    o = Image.new('RGB', (256 * 4, 224 * ((len(shots) + 3) // 4)))
    for i, (_, im) in enumerate(shots):
        o.paste(im, ((i % 4) * 256, (i // 4) * 224))
    o.save(os.path.join(os.path.dirname(__file__), '..', '..', 'build', 'play_ch1.png'))
except Exception as e:
    print('png:', e)
sys.exit(0 if ok else 1)
