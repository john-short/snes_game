"""Shared helpers for the scripted chapter playthroughs (play_ch2.py, play_ch3.py, ...).

    from playkit import Play, GameOver
    p = Play.from_state('build/ch2_end.state', 'build/ch2_end.rom', 'tools/emu/play_ch2.py')
    p.go(x, y); p.warp_to(x, y, 'map', 'up'); p.talk_through('up'); p.snap('tag')

Battle policy for the party: heal whoever is under 50% (Mira's Mend, otherwise
a Tonic or Strong Tonic), Mira casts Glimmer while LP lasts, Osk uses
Undertow (free), Pell casts Blaze (all foes) or Spark while LP lasts,
otherwise Fight. Silenced heroes don't use Arts. Every step checks for a fight.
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


class GameOver(Exception):
    pass


class Retreat(Exception):
    pass


class Detour(Exception):
    pass


def rom_hash():
    return hashlib.sha1(open(ROM, 'rb').read()).hexdigest()


def ensure_state(state, stamp, script):
    """Run `script` first unless `state` was written for this exact ROM."""
    h = rom_hash()
    if os.path.exists(state) and os.path.exists(stamp) and open(stamp).read() == h:
        return
    print(f'running {script} first (no {state} for this ROM)')
    r = subprocess.run([sys.executable, script], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-400:])
    if r.returncode:
        sys.exit(f'{script} failed')


def save_state(d, state, stamp):
    open(state, 'wb').write(d.e.save_state())
    open(stamp, 'w').write(rom_hash())


class Play:
    def __init__(self, d, n):
        self.d, self.n, self.S = d, n, d.sym
        S = self.S
        self.FIGHT = {S['SONG_BATTLE'], S['SONG_BOSS']}
        self.stats = {'battles': 0, 'won': 0, 'tonics': 0, 'inn': 0, 'mend': 0}
        self.shots = []
        self.t0 = time.time()
        self.careful = False
        self.home = None            # callable: walk to a healing spot (set per area)
        self.home_pct = 45
        self.homing = False
        self._step = d.step
        d.step = self.step

    @classmethod
    def from_state(cls, state, stamp, script):
        ensure_state(state, stamp, script)
        d = Driver()
        n = Nav(d)
        d.e.load_state(open(state, 'rb').read())
        d.wait(10)
        return cls(d, n)

    # ---- party ----
    def lv(self, i=0):
        return self.d.r8('chars', i * 64)

    def hp(self, i=0):
        return self.d.r16('chars', i * 64 + 6), self.d.r16('chars', i * 64 + 8)

    def party(self):
        return [m for m in (self.d.r8('party', k) for k in range(4)) if m != 0xFF]

    def low(self, pct=50):
        return any(self.hp(m)[0] * 100 < self.hp(m)[1] * pct for m in self.party())

    def snap(self, tag):
        self.shots.append((tag, self.d.e.image().copy()))
        print(f'  [snap {len(self.shots)}] {tag}: {self.n.map_name()} {self.d.pos()} '
              f'lv {[self.lv(m) for m in self.party()]} hp {[self.hp(m) for m in self.party()]}')

    # ---- battle ----
    def command(self, row):
        d = self.d
        for _ in range(6):
            if d.r16('bt_cursor') == row:
                break
            d.tap('down', after=10)
        d.tap('a', after=24)

    def battle(self):
        d, S = self.d, self.S
        self.stats['battles'] += 1
        boss = d.r8('spc_song') == S['SONG_BOSS']
        try:
            self.form = d.r16('bt_form')
        except Exception:
            self.form = -1
        idle, acted_at, f, waited = 0, -1000, 0, 0
        while True:
            song = d.r8('spc_song')
            if song == S['SONG_GAMEOVER']:
                raise GameOver(f'game over song (hp {[d.r16("b_hp", 2 * k) for k in range(4)]})')
            if song not in self.FIGHT and song != S['SONG_VICTORY']:
                idle += 1
                if idle > 12:
                    break
                d.tap('a', after=8); f += 10
                continue
            idle = 0
            if os.environ.get('BATTLE_SNAPS') and f % 60 == 0:
                os.makedirs('/tmp/bt', exist_ok=True)
                d.e.image().save(f'/tmp/bt/{self.stats["battles"]:03d}_{f:05d}.png')
            if song in self.FIGHT and d.r16('bt_mcur') and f - acted_at > 30:
                if boss and acted_at < 0:
                    self.snap('boss fight')
                me = d.r16('bt_member') // 2
                size = len(self.party())
                hurt = [k for k in range(size) if d.r16('b_hp', 2 * k) and
                        d.r16('b_hp', 2 * k) * 100 < d.r16('b_mhp', 2 * k) * 50]
                who = self.party()[me]
                lp = d.r16('b_lp', 2 * me)
                if d.r16('b_status', 2 * me) & 0x0008:          # silenced: no Arts
                    lp = 0
                tonic = next((t for t in ('ITEM_TONIC', 'ITEM_STRONG_TONIC')
                              if d.r8('inventory', S[t]) > 0), None)
                if hurt and who == 0 and lp >= 4:
                    self.command(1); d.tap('down', after=12); d.tap('a', after=24)     # Arts: Mend
                    for _ in range((hurt[0] - me) % size):
                        d.tap('down', after=12)
                    d.tap('a', after=24)
                    self.stats['mend'] += 1
                elif hurt and tonic and (who != 0 or lp < 4):
                    self.command(2)                                                  # Item
                    if tonic == 'ITEM_STRONG_TONIC':
                        self.pick_item(S[tonic])
                    d.tap('a', after=24)
                    for _ in range((hurt[0] - me) % size):
                        d.tap('down', after=12)
                    d.tap('a', after=24)
                    self.stats['tonics'] += 1
                elif who == 0 and lp >= 12:
                    self.command(1); d.tap('a', after=24); d.tap('a', after=24)       # Glimmer
                elif who == 1 and not d.r16('b_status', 2 * me) & 0x0008:
                    self.command(1); d.tap('a', after=24); d.tap('a', after=24)       # Undertow (0 LP)
                elif who == 2 and lp >= 10:
                    self.command(1)                                                   # Blaze (4th art)
                    for _ in range(3):
                        d.tap('down', after=12)
                    d.tap('a', after=24); d.tap('a', after=24)
                elif who == 2 and lp >= 3:
                    self.command(1); d.tap('a', after=24); d.tap('a', after=24)       # Spark
                else:
                    self.command(0); d.tap('a', after=24)                             # Fight
                acted_at = f
                f += 70
                waited = 0
                continue
            if song in self.FIGHT and waited < 40:
                d.wait(10); f += 10; waited += 1
                continue
            d.tap('a', after=8); f += 10
        if all(d.r16('b_hp', 2 * k) == 0 for k in range(len(self.party()))) or \
                d.r8('spc_song') == S['SONG_GAMEOVER']:
            raise GameOver(f'party down after battle (b_hp {[d.r16("b_hp", 2 * k) for k in range(4)]}, '
                           f'song {d.r8("spc_song")}, formation {self.form_name()})')
        self.stats['won'] += 1
        print(f'  battle {self.stats["battles"]} ({self.form_name()}) won on {self.n.map_name()} {d.pos()}: '
              f'lv {[self.lv(m) for m in self.party()]} hp {[self.hp(m) for m in self.party()]}'
              + ('  (boss)' if boss else ''))
        self.n.finish()
        return True

    def form_name(self):
        """Name of the formation fought last (from tools/data/enemies.py order)."""
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
            import enemies
            return enemies.FORMATIONS[self.form]['name']
        except Exception:
            return str(self.form)

    def pick_item(self, item_id):
        """In the battle item list, move the cursor down to item_id (the list
        shows owned consumables in id order)."""
        d, S = self.d, self.S
        owned = [i for i in range(1, 50) if d.r8('inventory', i) > 0]
        for _ in range(owned.index(item_id) if item_id in owned else 0):
            d.tap('down', after=10)

    # ---- walking ----
    def step(self, dn, *a, **k):
        r = self._step(dn, *a, **k)
        if self.d.r8('spc_song') in self.FIGHT:
            self.battle()
            if self.careful and self.low(55):
                raise Retreat()
            if self.home and not self.homing and self.low(self.home_pct):
                self.homing = True
                try:
                    self.home()
                finally:
                    self.homing = False
                raise Detour()
        return r

    def go(self, x, y, tries=10, careful=False):
        d, n = self.d, self.n
        for _ in range(tries):
            b0 = self.stats['battles']
            self.careful = careful
            try:
                arrived = n.goto(x, y)
            except Retreat:
                return False
            except Detour:
                continue
            finally:
                self.careful = False
            if arrived:
                return True
            if d.r8('spc_song') in self.FIGHT:
                self.battle()
            if self.stats['battles'] > b0:
                continue
            n.finish()
            if d.pos() == (x, y):
                return True
        return d.pos() == (x, y)

    def warp_to(self, x, y, expect, then=None):
        d, n = self.d, self.n
        for _ in range(4):                       # a fight on the way can eat the step
            self.go(x, y)
            if then:
                try:
                    d.step(then)
                except Detour:
                    continue
            d.wait(80)
            n.finish()
            if n.map_name() == expect:
                break
        ok = n.map_name() == expect
        print(f'warp -> {n.map_name()} {d.pos()}' + ('' if ok else f'  (expected {expect})'))
        if not ok:
            raise GameOver(f'expected {expect}')
        return ok

    def talk_through(self, facing, actor=1, presses=30):
        """Talk to what's in front (facing), tapping A through text, prompts
        (the default answer is Yes / File 1) and saves."""
        d, n = self.d, self.n
        n.talk(facing, actor, 50)
        for _ in range(presses):
            if not n.busy():
                break
            d.tap('a', after=40)
        n.finish()

    def open_cells(self, name, cells):
        g = self.n.grid(name)
        for (x, y) in cells:
            g[y][x] = False

    # ---- results ----
    def frames(self):
        return self.d.r16('play_frames') + (self.d.r16('play_frames', 2) << 16)

    def report(self, ok, sheet):
        st = self.stats
        print(f'result: {"END OF CHAPTER" if ok else "FAILED"}  lv {[self.lv(m) for m in self.party()]}  '
              f'battles {st["battles"]} (won {st["won"]})  tonics {st["tonics"]}  mends {st["mend"]}  '
              f'inn {st["inn"]}  play time {self.frames() / 60 / 60:.1f} min (total, scripted)  '
              f'wall {time.time() - self.t0:.0f}s')
        try:
            from PIL import Image
            o = Image.new('RGB', (256 * 4, 224 * ((len(self.shots) + 3) // 4)))
            for i, (_, im) in enumerate(self.shots):
                o.paste(im, ((i % 4) * 256, (i // 4) * 224))
            o.save(sheet)
        except Exception as e:                   # noqa: BLE001
            print('no contact sheet:', e)
