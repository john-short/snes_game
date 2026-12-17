"""Shared helpers for the scripted chapter playthroughs (play_ch2.py, play_ch3.py, ...).

    from playkit import Play, GameOver
    p = Play.from_state('build/ch2_end.state', 'build/ch2_end.rom', 'tools/emu/play_ch2.py')
    p.go(x, y); p.warp_to(x, y, 'map', 'up'); p.talk_through('up'); p.snap('tag')

Battle policy for the party (a random fight with no heal left and everyone under
35% runs, as a player would): two or more under 50% and Mira at L26+: Lighthouse;
heal whoever is under 50% (Mira's Mend, otherwise
a Tonic or Strong Tonic), Mira casts Glimmer while LP lasts, Osk uses
Undertow (free), Pell casts Blaze (all foes) or Spark while LP lasts,
otherwise Fight. Silenced heroes don't use Arts. Every step checks for a fight.
"""
import hashlib
import os
import subprocess
import sys
import json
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


# ---- reading time -------------------------------------------------------
# The bots tap through dialogue, so play_frames ("scripted" time) leaves out the
# time a player spends reading. Reading counts every dialogue box the scripts
# show (scriptc labels each text op ScrT_n; build/scripts/text_ops.json gives
# its words and boxes) at READ_WPM words a minute plus READ_BOX seconds a box
# to take it in and press on, and carries the total from chapter to chapter in
# <state>.read beside each chain state.
READ_WPM = 180
READ_BOX = 1.0


POISONISH = 0x0021   # ST_POISON | ST_SWALLOW (battle.inc)


class ArtFxCheck:
    """Fails the chain when a hero's Art shows its number without its effect script having run (fx_on never set
    since that hero's turn began). PR 230 slipped an anonymous label into BtCastAnim and every hero Art skipped
    its script for a merge; nothing noticed (battle FX thread, Dec 16)."""
    def __init__(self, e, sym):
        a = lambda k: sym[k] & 0x1FFFF
        self.e, self.on, self.cur, self.cmd = e, a('bt_on'), a('bt_cur'), a('b_cmd')
        self.fx, self.pop, self.st, self.form = a('fx_on'), a('pop_t'), a('b_status'), a('bt_form')
        self.fxpc, self.last_pc = a('fx_pc'), None
        self.song, self.vic, self.hp = a('spc_song'), sym['SONG_VICTORY'], a('b_hp')
        self.last_cur, self.seen, self.prev, self.checked = None, False, [0] * 8, 0
        self.art_pop = self.silent = False
        self.form_id = self.art = 0
        orig = e.run

        def run(frames=1, buttons=None):
            if buttons is not None:
                e.set_buttons(*buttons)
            for _ in range(frames):
                orig(1)
                self.tick()
        e.run = run

    def tick(self):
        w = self.e.wram
        r16 = lambda o: w[o] | (w[o + 1] << 8)
        on = r16(self.on)
        cur = r16(self.cur) if on else None
        if cur != self.last_cur:          # a turn ended: judge it (numbers at the turn's start, such as a poison
            self.judge()                  # tick, come before the Art's script, so the whole turn counts)
            self.last_cur, self.seen, self.art_pop, self.silent = cur, False, False, False
        if not on:
            return
        pc = r16(self.fxpc)               # a script short enough to start and end inside one frame leaves fx_on
        if r16(self.fx) or pc != self.last_pc:   # clear at every sample: FxStart moving fx_pc counts too
            self.seen = True
        self.last_pc = pc
        pops = [r16(self.pop + 2 * k) for k in range(8)]
        new = any(p and not q for p, q in zip(pops, self.prev))
        self.prev = pops
        if cur < 8:
            if r16(self.st + cur) & (0x0008 | POISONISH) or not r16(self.hp + cur):   # silenced: no Art; poisoned:
                self.silent = True        # BtEndRound's tick sets bt_cur and shows a number with no script (a tick
                                          # that kills clears the status the same frame: hence HP 0 too)
            if new and (r16(self.cmd + cur) & 0xFF) == 1 and w[self.song] != self.vic:   # (the results panel's
                # level-up gains are popups over each hero with bt_cur set: BtVicPanel)
                self.art_pop, self.form_id, self.art = True, r16(self.form), r16(self.cmd + cur + 16) & 0xFF

    def judge(self):
        if self.last_cur is not None and self.last_cur < 8 and self.art_pop and not self.silent:
            self.checked += 1
            if not self.seen:
                sys.exit(f'ARTFX: hero slot {self.last_cur // 2} used Art {self.art} (formation {self.form_id}) and its number '
                         'came up with no effect script run in that turn (fx_on never set): BtCastAnim skipped the hero branch?')


class Reading:
    def __init__(self, e, sym):
        self.e = e
        info = json.load(open(os.path.join(os.path.dirname(ROM), 'scripts', 'text_ops.json')))
        self.cost = {}
        for lab, (words, boxes) in info.items():
            if lab in sym:
                self.cost[sym[lab] & 0xFFFFFF] = words * 60.0 / READ_WPM + boxes * READ_BOX
        self.ptr = sym['scr_ptr'] & 0x1FFFF
        self.secs = 0.0
        self.base = 0.0
        self.last = None
        orig = e.run

        def run(frames=1, buttons=None):
            if buttons is not None:
                e.set_buttons(*buttons)
            w = e.wram
            for _ in range(frames):
                orig(1)
                v = w[self.ptr] | (w[self.ptr + 1] << 8) | (w[self.ptr + 2] << 16)
                if v != self.last:
                    self.last = v
                    c = self.cost.get(v)
                    if c:
                        self.secs += c
        e.run = run
        ArtFxCheck(e, sym)

    def total(self):
        return self.base + self.secs


_READING = [None]


def save_reading(state):
    r = _READING[0]
    if r is not None:
        open(state + '.read', 'w').write(f'{r.total():.1f}')


# The chain no longer grinds in play_ch4 (archive_3) or play_ch5 (yard): it measures the levels a player
# gets by just playing on (no-grind full chain passed to the credits at L45, 0 retries, Dec 15).
# PLAY_GRIND=1 brings the old level-up loops back. play_ch1 keeps its seabed and gull_1 levelling: that is
# the chapter's design (a solo L2 Mira can't survive Gull Cave; the bot looped there).
NOGRIND = not os.environ.get('PLAY_GRIND')


# Watchdog: a chain script that runs longer than PLAY_WALL_LIMIT seconds (default 2400) raises GameOver
# from wherever it is (a walk/heal loop that never ends used to hang the gate instead of failing it).
def _arm_watchdog():
    import signal
    if not os.path.basename(sys.argv[0] or '').startswith('play_') or not hasattr(signal, 'SIGALRM'):
        return
    limit = int(os.environ.get('PLAY_WALL_LIMIT', 2400))

    def fire(*_):
        raise GameOver(f'watchdog: still running after {limit} s (PLAY_WALL_LIMIT); a loop that never ends?')
    signal.signal(signal.SIGALRM, fire)
    signal.alarm(limit)


_arm_watchdog()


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
    save_reading(state)
    save_emulated(d, state)


# ---- emulated time ------------------------------------------------------
# play_frames only counts field time (battles and menus leave it out), so it understates play.
# Emulator.frames_run counts every frame; <state>.emu carries the chain total like .read does.
_EMU = [0.0, 0]          # base frames carried in, emulator frames_run at the script's start


def save_emulated(d, state):
    open(state + '.emu', 'w').write(str(int(_EMU[0] + d.e.frames_run - _EMU[1])))


def load_emulated(d, state):
    _EMU[0] = float(open(state + '.emu').read() or 0) if os.path.exists(state + '.emu') else 0.0
    _EMU[1] = d.e.frames_run


def emulated_line(d):
    ch = (d.e.frames_run - _EMU[1]) / 3600
    return f'emulated: {ch:.1f} min this chapter, {_EMU[0] / 3600 + ch:.1f} min total (every frame: battles and menus too)'


# ---- deterministic fights (docs/WORKFLOW.md "Deterministic tests") ----------
# The game's Rand stream is shared by every battle roll and field encounter, so a
# timing change anywhere (audio, FX, menus, a new NPC) used to flip scripted boss
# fights. Now:
#  - looks (battle FX, NPC wander, storm, title) use their own stream (RandFx in
#    src/core/util.asm), so they never consume a battle roll;
#  - when a fight's first command menu opens (no battle roll happens before it)
#    the bot writes a seed made from PLAY_SEED, the script, the formation and how
#    many times this script has met it; after the fight it writes another, so later
#    encounters don't depend on how many rolls the fight took;
#  - a lost fight is replayed from that menu with the next seed, as a player
#    reloads after a Game Over, up to PLAY_TRIES attempts (default 3;
#    PLAY_STRICT=1 means 1). Every retry is printed, counted in the result line,
#    and logged with its seed in build/fights/<script>.jsonl;
#  - boss fights save build/bosses/<formation>.state for tools/emu/boss_balance.py,
#    which measures win rate and HP left over many seeds.
def seed16(*parts):
    """A nonzero 16-bit seed from any parts (the xorshift stream sticks at 0)."""
    h = hashlib.sha1('|'.join(str(t) for t in parts).encode()).digest()
    return (h[0] | h[1] << 8) or 1


class Fights:
    TRIES = 1 if os.environ.get('PLAY_STRICT') else int(os.environ.get('PLAY_TRIES', 3))
    SEED = os.environ.get('PLAY_SEED', '1')

    def __init__(self, d, fight_songs, stats, map_name=lambda: '?', script=None):
        self.d, self.S, self.FIGHT, self.stats, self.map_name = d, d.sym, fight_songs, stats, map_name
        self.script = script or os.path.splitext(os.path.basename(sys.argv[0] or 'play'))[0]
        self.met = {}                 # formation -> times met in this script (part of its seed)
        self.retried = []             # formations lost and replayed
        self.laggy = []               # fights where a tap waited 4+ extra frames for the game loop
        self.log = []
        self.boss_states = os.environ.get('PLAY_BOSS_STATES', '1') != '0'
        self.path = os.path.join(os.path.dirname(ROM), 'fights', self.script + '.jsonl')
        try:
            os.remove(self.path)
        except FileNotFoundError:
            pass

    def seed_for(self, *tag):
        return seed16(self.SEED, self.script, *tag)

    def poke(self, v):
        """Write the game's battle/encounter RNG word (rng_state; rng_state+2 is RandFx's)."""
        a = self.S['rng_state'] & 0x1FFFF
        w = self.d.e.wram
        w[a], w[a + 1] = v & 255, v >> 8 & 255

    def await_menu(self, limit=1200):
        """Run the fight's intro until the first command menu opens. False if the fight ended or
        never offered a menu (a scripted fight)."""
        d = self.d
        for f in range(0, limit, 5):
            if d.r8('spc_song') not in self.FIGHT:
                return False
            if d.r16('bt_mcur'):
                return True
            if f >= 400 and f % 50 == 0:
                d.tap('a', after=8)                      # an intro line that waits for a press
            else:
                d.wait(5)
        return False

    @staticmethod
    def form_name(form):
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
            import enemies
            return enemies.FORMATIONS[form]['name']
        except Exception:
            return str(form)

    def run(self, once, form, party, hp, lv, boss=False):
        """Fight with once() (the bot's policy loop; raises GameOver on a loss), seeded and retried."""
        d = self.d
        name = self.form_name(form)
        self.met[form] = self.met.get(form, 0) + 1
        tag = (form, self.met[form])
        rec = {'script': self.script, 'form': name, 'boss': boss, 'map': self.map_name(),
               'lv': [lv(m) for m in party()], 'hp_before': [hp(m) for m in party()], 'attempts': []}
        start = d.e.save_state() if self.await_menu() else None
        if start is not None and boss and self.boss_states:
            self.save_boss(name, start, party, lv)
        attempt = 0
        while True:
            seed = self.seed_for(*tag, attempt) if start is not None else None
            if seed is not None:
                self.poke(seed)
            track = self.watch(party)
            try:
                r = once()
            except GameOver as ex:
                d.tap = self._tap0
                rec['attempts'].append({'seed': seed, 'won': False, 'why': str(ex)})
                if start is None or attempt + 1 >= self.TRIES:
                    self.write(rec)
                    raise
                attempt += 1
                self.stats['retries'] = self.stats.get('retries', 0) + 1
                self.retried.append(name)
                print(f'  ** LOST {name} (seed {seed:04x}): {ex}\n'
                      f'  ** replaying from its first menu with the next seed (attempt {attempt + 1}/{self.TRIES})')
                d.e.load_state(start)
                self.stats['battles'] = self.stats.get('battles', 1) - 1
                continue
            d.tap = self._tap0
            mx = sum(hp(m)[1] for m in party()) or 1
            left = track[0] if track[0] is not None else sum(hp(m)[0] for m in party())
            rec['attempts'].append({'seed': seed, 'won': True, 'hp_left_pct': round(100 * left / mx),
                                    'low_pct': round(100 * track[1] / mx) if track[1] is not None else None})
            rec['lag_taps'], rec['lag_max'] = track[2], track[3]
            if track[3] >= 4:                    # a menu press waited 4+ frames: the battle lags
                self.laggy.append(f'{name} ({track[3]} frames)')
            self.write(rec)
            self.poke(self.seed_for(*tag, 'field'))
            return r

    def watch(self, party):
        """Party HP total when the victory jingle starts, and the lowest during the fight
        (scenes after a boss heal, so end-of-script HP says nothing about the fight)."""
        d, S = self.d, self.S
        track = [None, None, 0, 0]       # HP at victory, lowest HP, lagged menu taps, worst wait
        orig = self._tap0 = d.tap
        n = max(1, len(party()))

        def tap(*a, **k):
            menu = d.r16('bt_mcur')
            in_fight = d.r16('bt_on')                    # bt_mcur stays set after a battle: a tap in the
            r = orig(*a, **k)                            # scene after it (a fade) is not battle lag
            if menu and in_fight and getattr(d, 'last_extra', 0):
                track[2] += 1
                track[3] = max(track[3], d.last_extra)
            song = d.r8('spc_song')
            if song in self.FIGHT or song == S['SONG_VICTORY']:
                tot = sum(d.r16('b_hp', 2 * m) for m in range(n))
                if song in self.FIGHT:
                    track[1] = tot if track[1] is None else min(track[1], tot)
                elif track[0] is None:
                    track[0] = tot
            return r
        d.tap = tap
        return track

    def save_boss(self, name, blob, party, lv):
        out = os.path.join(os.path.dirname(ROM), 'bosses')
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, name + '.state'), 'wb').write(blob)
        json.dump({'rom': rom_hash(), 'script': self.script, 'form': name,
                   'party': party(), 'lv': [lv(m) for m in party()]},
                  open(os.path.join(out, name + '.json'), 'w'))

    def write(self, rec):
        self.log.append(rec)
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, 'a') as fh:
            fh.write(json.dumps(rec) + '\n')

    def report(self):
        if self.laggy:
            print(f'lag: taps waited for the game loop in {", ".join(self.laggy[:8])}'
                  f'{" ..." if len(self.laggy) > 8 else ""} (the battle runs well under 60 fps)')
        if self.retried:
            print(f'retried: {", ".join(self.retried)} (lost on the first seed, won on a later one; '
                  f'run tools/emu/boss_balance.py to see how often)')


class Play:
    def __init__(self, d, n):
        self.d, self.n, self.S = d, n, d.sym
        S = self.S
        # a formation may name its own song (enemies.py F(..., song=)): every one counts as a fight
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
        from enemies import FORMATIONS
        self.BOSS_SONGS = {S['SONG_BOSS']} | {S['SONG_' + f['song'].upper()] for f in FORMATIONS if f.get('song')}
        self.FIGHT = {S['SONG_BATTLE'], S['SONG_BATTLE2'], S['SONG_SKIRMISH']} | self.BOSS_SONGS
        self.stats = {'battles': 0, 'won': 0, 'tonics': 0, 'inn': 0, 'mend': 0}
        self.shots = []
        self.t0 = time.time()
        self.careful = False
        self.home = None            # callable: walk to a healing spot (set per area)
        self.home_pct = 45
        self.auto_heal_pct = None   # set: field_heal after any fight that leaves someone under this %
        self.homing = False
        self._step = d.step
        d.step = self.step
        self.reading = Reading(d.e, S)
        _READING[0] = self.reading
        self.f0 = None                # play_frames at the chapter's start (from_state)
        self.fights = Fights(d, self.FIGHT, self.stats, n.map_name)

    @classmethod
    def from_state(cls, state, stamp, script):
        ensure_state(state, stamp, script)
        d = Driver()
        n = Nav(d)
        d.e.load_state(open(state, 'rb').read())
        d.wait(10)
        p = cls(d, n)
        if os.path.exists(state + '.read'):
            p.reading.base = float(open(state + '.read').read() or 0)
        load_emulated(d, state)
        p.f0 = p.frames()
        return p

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
    def song_name(self, sid):
        """SONG_* name of a song id (the song playing after a boss: a script's
        `music` right after `battle` should be playing, not the map's song)."""
        return next((k[5:].lower() for k, v in self.S.items() if k.startswith('SONG_') and v == sid), str(sid))

    def command(self, row):
        d = self.d
        for _ in range(6):
            if d.r16('bt_cursor') == row:
                break
            d.tap('down', after=10)
        d.tap('a', after=24)

    def list_to(self, idx):
        """In an open battle Arts/Item list, move the cursor to row idx. The list opens on the entry this
        member picked last (battle command memory, playtest p04), so rows are absolute, never taps from 0."""
        d = self.d
        for _ in range(40):
            c = d.r16('bt_cursor')
            if c == idx:
                return
            d.tap('down' if c < idx else 'up', after=10)

    def auto_equip(self):
        """Equip the best weapon and armour in the bag for each member, the way a
        player would from the Equip menu (written straight to the character
        records; the old piece goes back in the bag). Runs before every fight."""
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
        import gamedata as G
        d, S = self.d, self.S
        w = d.e.wram
        inv = S['inventory']
        for m in self.party():
            rec = S['chars'] + m * 64
            for slot, table, ui in ((26, G.WEAPONS, 3), (27, G.ARMOUR, 4)):
                cur = w[rec + slot]
                power = {G.ITEM_IDS[it[0]]: it[2] for it in table if it[ui] & (1 << m)}
                best = cur
                for iid, pw in power.items():
                    if w[inv + iid] and pw > power.get(best, -1):
                        best = iid
                if best != cur:
                    w[inv + best] -= 1
                    if cur:
                        w[inv + cur] += 1
                    w[rec + slot] = best
                    name = next(k for k, v in G.ITEM_IDS.items() if v == best)
                    print(f'  (equipped {name} on member {m})')

    # charm scores per member (0 Mira, 1 Osk, 2 Pell, 3 Tamsin): what a player would wear
    CHARM_SCORE = {'str': (1, 1, 0.2, 1), 'mag': (0.6, 0.1, 1, 0.3), 'def': (0.8, 0.8, 0.8, 0.8),
                   'agi': (0.6, 0.6, 0.6, 0.7), 'all': (5, 5, 5, 5), 'luck': (0.1, 0.1, 0.1, 0.1),
                   'nopoison': (2, 2, 2, 2), 'nosleep': (3, 3, 3, 3)}

    def auto_charms(self):
        """Hand out the bag's charms the way a player would (best score first; the
        economy review r1 found the bots never wore any)."""
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
        import gamedata as G
        w, S = self.d.e.wram, self.S
        inv = S['inventory']
        info = {G.ITEM_IDS[c[0]]: c for c in G.CHARMS}
        party = self.party()
        for m in party:                                   # take everything off, then deal out again
            rec = S['chars'] + m * 64
            if w[rec + 28]:
                w[inv + w[rec + 28]] += 1
                w[rec + 28] = 0
        options = []
        for iid, (name, price, eff, val) in info.items():
            for _ in range(w[inv + iid]):
                for m in party:
                    options.append((self.CHARM_SCORE[eff][m] * max(val, 1), iid, m))
        options.sort(reverse=True)
        worn = set()
        for score, iid, m in options:
            if m in worn or not w[inv + iid]:
                continue
            w[inv + iid] -= 1
            w[S['chars'] + m * 64 + 28] = iid
            worn.add(m)

    def buy(self, *names):
        """Test shortcut for a player who shops: pay the shop price for each item that
        is still affordable, in order, straight into WRAM (the shop screen is the UI
        thread's; this models the purchase, not the menu). Used by the chain so the
        economy can be checked with gear a buyer would own. PLAY_NOBUY=1 skips it
        (a player who never shops)."""
        if os.environ.get('PLAY_NOBUY'):
            return
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
        import gamedata as G
        w, S = self.d.e.wram, self.S
        price = {it[0]: it[1] for it in G.CONSUMABLES + G.WEAPONS + G.ARMOUR + G.CHARMS}
        g = w[S['gold']] | w[S['gold'] + 1] << 8 | w[S['gold'] + 2] << 16
        got = []
        for n in names:
            if price[n] <= g and w[S['inventory'] + G.ITEM_IDS[n]] < 99:
                g -= price[n]
                w[S['inventory'] + G.ITEM_IDS[n]] += 1
                got.append(n)
        w[S['gold']], w[S['gold'] + 1], w[S['gold'] + 2] = g & 255, g >> 8 & 255, g >> 16
        print(f'  (bought {", ".join(got) or "nothing"}; {g} gold left)')
        self.auto_equip()
        self.auto_charms()

    def battle(self):
        """One fight, seeded and retried (Fights, below); the party policy is _battle_once."""
        try:
            form = self.d.r16('bt_form')
        except Exception:
            form = -1
        r = self.fights.run(self._battle_once, form, self.party, self.hp, self.lv,
                            boss=self.d.r8('spc_song') in self.BOSS_SONGS)
        # a fight won with two or more down: patch up before walking on, as a player would (gate on dev
        # cd6af68d: fort1 won with three down, the next step met fort3 with Mira alone, lost on every seed)
        try:
            pty = self.party()
            down = [m for m in pty if not self.hp(m)[0]]
            if len(down) >= 2 and self.hp(pty[0])[0] and self.d.r8('spc_song') not in self.FIGHT:
                self.d.wait(30)
                print(f'  (patching up after a fight: {len(down)} down)')
                self.field_heal(40)
            elif (self.auto_heal_pct and self.hp(pty[0])[0] and self.low(self.auto_heal_pct)
                  and self.d.r8('spc_song') not in self.FIGHT):
                # chapters that patch up after fights do it for every fight, not only those met in step()
                # (gate on dev a2a5d092: two fort yard fights by the barracks door left 0 and 6% HP, the
                # third lost on every seed)
                self.d.wait(30)
                self.field_heal(self.auto_heal_pct + 15)
        except Exception as ex:
            print(f'  (patch-up skipped: {ex})')
        return r

    def _battle_once(self):
        d, S = self.d, self.S
        self.auto_equip()
        self.stats['battles'] += 1
        boss = d.r8('spc_song') in self.BOSS_SONGS
        try:
            self.form = d.r16('bt_form')
        except Exception:
            self.form = -1
        idle, acted_at, f, waited = 0, -1000, 0, 0
        queued, last_me, items_used, first_turn = {}, 99, 0, set()
        snapped = -1
        lost = False                 # bt_result 1 seen while the battle still runs (bt_on): a 'canlose' fight
        on = 'bt_on' in S            # (Argus) sends the party back with HP restored, so field HP can't tell
        while True:
            song = d.r8('spc_song')
            if on and d.r16('bt_on') and d.r16('bt_result') == 1:
                lost = True
            if song == S['SONG_GAMEOVER']:
                raise GameOver(f'game over song (hp {[d.r16("b_hp", 2 * k) for k in range(4)]})')
            if song not in self.FIGHT and song != S['SONG_VICTORY']:
                idle += 1
                if idle > 12:
                    break
                d.tap('a', after=8); f += 10
                continue
            idle = 0
            every = int(os.environ.get('BATTLE_SNAPS_EVERY', '60'))   # frames between snaps
            if os.environ.get('BATTLE_SNAPS') and f // every != snapped:
                snapped = f // every
                os.makedirs('/tmp/bt', exist_ok=True)
                d.e.image().save(f'/tmp/bt/{self.stats["battles"]:03d}_{f:05d}.png')
            if song in self.FIGHT and d.r16('bt_mcur') and f - acted_at > 30:
                if boss and acted_at < 0:
                    self.snap('boss fight')
                me = d.r16('bt_member') // 2
                size = len(self.party())
                human = getattr(self, 'policy', 'bot') == 'human'   # boss_balance --human (docs/WORKFLOW.md)
                hurt = [k for k in range(size) if d.r16('b_hp', 2 * k) and
                        d.r16('b_hp', 2 * k) * 100 < d.r16('b_mhp', 2 * k) * (30 if human else 50)]
                who = self.party()[me]
                lp = d.r16('b_lp', 2 * me)
                if d.r16('b_status', 2 * me) & 0x0008:          # silenced: no Arts
                    lp = 0
                if me <= last_me:          # a new round: last round's queued tonics are spent or not
                    queued = {}
                last_me = me
                tonic = next((t for t in ('ITEM_DEEP_TONIC', 'ITEM_STRONG_TONIC', 'ITEM_TONIC')   # strongest first,
                              if d.r8('inventory', S[t]) > queued.get(t, 0)), None)   # not one queued this round
                if self._human_turn(me, who, lp, size, me not in first_turn, queued, human):
                    pass                                                             # revive/rescue/cure/buff
                elif len(hurt) >= 2 and who == 0 and lp >= 24 and self.lv(0) >= 26:
                    self.command(1)                                                  # Arts: Lighthouse
                    self.list_to(5)                                                  # (6th: party heal,
                    d.tap('a', after=24); d.tap('a', after=24)                       # as a player would)
                    self.stats['mend'] += 1
                elif hurt and who == 0 and lp >= 4:
                    self.command(1); self.list_to(1); d.tap('a', after=24)             # Arts: Mend
                    for _ in range((hurt[0] - me) % size):
                        d.tap('down', after=12)
                    d.tap('a', after=24)
                    self.stats['mend'] += 1
                elif hurt and tonic and (who != 0 or lp < 4) and not (human and (
                        items_used >= 2 or d.r16('b_hp', 2 * hurt[0]) * 100 >= d.r16('b_mhp', 2 * hurt[0]) * 20)):
                    self.command(2)                                                  # Item
                    self.pick_item(S[tonic])
                    d.tap('a', after=24)
                    for _ in range((hurt[0] - me) % size):
                        d.tap('down', after=12)
                    d.tap('a', after=24)
                    self.stats['tonics'] += 1
                    items_used += 1
                    queued[tonic] = queued.get(tonic, 0) + 1
                elif not (d.r16('bt_bflags') & 0x0101) and not tonic and (who != 0 or lp < 4) and any(
                        d.r16('b_hp', 2 * k) for k in range(size)) and all(
                        d.r16('b_hp', 2 * k) * 100 < d.r16('b_mhp', 2 * k) * 35
                        for k in range(size) if d.r16('b_hp', 2 * k)):    # any(): all([]) is True
                    self.command(4)                                                  # Run (never offered in a boss or story fight: BFL_NOFLEE): no heals left,
                    self.stats['runs'] = self.stats.get('runs', 0) + 1               # everyone under 35%
                elif who == 0 and lp >= 4 and self.form_name() == 'hoarfrost':
                    self.command(1); self.list_to(1); d.tap('a', after=24)             # Mend on the foe:
                    d.tap('left', after=12); d.tap('a', after=24)                      # a heal burns it
                    self.stats['mend'] += 1
                elif who == 0 and lp >= 12:
                    self.command(1); self.list_to(0); d.tap('a', after=24); d.tap('a', after=24)  # Glimmer
                elif who == 1 and not d.r16('b_status', 2 * me) & 0x0008:
                    self.command(1); self.list_to(0); d.tap('a', after=24); d.tap('a', after=24)  # Undertow (0 LP)
                elif who == 2 and lp >= 10:
                    self.command(1); self.list_to(3)                                  # Blaze (4th art)
                    d.tap('a', after=24); d.tap('a', after=24)
                elif who == 2 and lp >= 3:
                    self.command(1); self.list_to(0); d.tap('a', after=24); d.tap('a', after=24)  # Spark
                else:
                    self.command(0); d.tap('a', after=24)                             # Fight
                acted_at = f
                first_turn.add(me)
                f += 70
                waited = 0
                continue
            if song in self.FIGHT and waited < 40:
                d.wait(10); f += 10; waited += 1
                continue
            d.tap('a', after=8); f += 10
        # the fight is over: read the party's field records, not b_hp (battle RAM is .virtual $1800 and the
        # field reuses it, so b_hp after a fight is whatever the map put there)
        if lost or all(self.hp(m)[0] == 0 for m in self.party()) or d.r8('spc_song') == S['SONG_GAMEOVER']:
            raise GameOver(f'party down after battle ({"lost a canlose fight; " if lost else ""}hp {[self.hp(m) for m in self.party()]}, '
                           f'song {d.r8("spc_song")}, formation {self.form_name()})')
        self.stats['won'] += 1
        print(f'  battle {self.stats["battles"]} ({self.form_name()}) won on {self.n.map_name()} {d.pos()}: '
              f'lv {[self.lv(m) for m in self.party()]} hp {[self.hp(m) for m in self.party()]}'
              + (f'  (boss; then {self.song_name(d.r8("spc_song"))})' if boss else ''))
        if not getattr(self, 'keep_scene', False):   # play_ch8's heart: the scene after the last fight is
            self.n.finish()                          # the ending, which its own loop must watch map by map
        return True

    # ---- the Mode 7 world map (Chapter 6 on) ----
    W_OPEN = {0, 1, 2, 3, 7}          # terrain classes the yacht can cross (WorldClassMax > 0)

    def w_open(self):
        """Classes the yacht crosses now: shallow water once it has the float hull (w_float), ice with the
        lantern mast (w_mast)."""
        try:
            fl = self.d.r16('w_float')
        except Exception:
            fl = 0
        try:
            mast = self.d.r16('w_mast')
        except Exception:
            mast = 0
        return self.W_OPEN | ({4} if fl else set()) | ({9} if mast else set())   # ice with the lantern mast

    def world_path(self, tx, ty):
        """Cells (128x128, 8 px) from the yacht to world pixel (tx, ty), kept off the shore."""
        import heapq
        w = self.d.e.wram
        cls = [w[0x10000 + i] & 15 for i in range(128 * 128)]
        opn = self.w_open()
        ok = [c in opn for c in cls]

        def near(i):
            x, y = i % 128, i // 128
            return sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                       if not (0 <= x + dx < 128 and 0 <= y + dy < 128) or not ok[(y + dy) * 128 + x + dx])
        sx, sy = self.d.r16('w_x') // 512, self.d.r16('w_y') // 512
        goal = (ty // 8) * 128 + tx // 8
        dist, prev, q = {sy * 128 + sx: 0}, {}, [(0, sy * 128 + sx)]
        while q:
            c, i = heapq.heappop(q)
            if i == goal:
                break
            if c > dist[i]:
                continue
            x, y = i % 128, i // 128
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 128 and 0 <= ny < 128):
                    continue
                j = ny * 128 + nx
                if not ok[j] or (dx and dy and not (ok[y * 128 + nx] and ok[ny * 128 + x])):
                    continue
                nc = c + (14 if dx and dy else 10) + 6 * near(j) + (0 if cls[j] == 2 else 3)
                if nc < dist.get(j, 1 << 30):
                    dist[j], prev[j] = nc, i
                    heapq.heappush(q, (nc, j))
        if goal not in dist:
            raise GameOver(f'world: no way from {(sx, sy)} to cell {(tx // 8, ty // 8)}')
        path, i = [], goal
        while i in prev:
            path.append((i % 128 * 8 + 4, i // 128 * 8 + 4))
            i = prev[i]
        return path[::-1]

    def sail(self, tx, ty, dock=True, limit=20000):
        """Steer the yacht to world pixel (tx, ty) (fighting on the way); dock there with A."""
        import math
        d, S = self.d, self.S
        path = self.world_path(tx, ty)
        k, f = 0, 0
        while f < limit:
            if d.r8('spc_song') in self.FIGHT:
                d.e.set_buttons()
                self.battle()
                for _ in range(200):
                    if d.r16('world_on') and d.r8('inidisp_shadow') == 15:
                        break
                    d.wait(5)
                path, k = self.world_path(tx, ty), 0       # back from a fight: plan again from here
                continue
            if not d.r16('world_on'):
                d.e.set_buttons()
                return True
            x, y = d.r16('w_x') / 64, d.r16('w_y') / 64
            if f % 400 == 0:                                # stuck on a shore for 400 frames: plan again
                if f and math.hypot(x - sx, y - sy) < 6:
                    path, k = self.world_path(tx, ty), 0
                sx, sy = x, y
            while k < len(path) - 1 and math.hypot(path[k][0] - x, path[k][1] - y) < 14:
                k += 1
            # passed a waypoint without touching it: take the nearest one of the next few
            near = min(range(k, min(k + 10, len(path))), key=lambda j: math.hypot(path[j][0] - x, path[j][1] - y))
            if near > k and math.hypot(path[near][0] - x, path[near][1] - y) < 24:
                k = near
            # aim at the farthest waypoint a few ahead that a straight run reaches without touching
            # a blocked cell (3 px either side of the line), so the yacht doesn't cut a shore corner
            w = d.e.wram
            def clear(ax, ay, bx, by):
                dist = math.hypot(bx - ax, by - ay)
                steps = max(1, int(dist / 2))
                nx, ny = (-(by - ay) / dist, (bx - ax) / dist) if dist else (0, 0)
                for i in range(steps + 1):
                    cx, cy = ax + (bx - ax) * i / steps, ay + (by - ay) * i / steps
                    for o in (-3, 0, 3):
                        qx, qy = int(cx + nx * o) // 8, int(cy + ny * o) // 8
                        if not (0 <= qx < 128 and 0 <= qy < 128) or (w[0x10000 + qy * 128 + qx] & 15) not in self.w_open():
                            return False
                return True
            px, py = path[min(k, len(path) - 1)]
            for j in range(min(k + 6, len(path) - 1), k - 1, -1):
                if clear(x, y, *path[j]):
                    px, py = path[j]
                    break
            if math.hypot(tx - x, ty - y) < 16:
                d.e.set_buttons()
                d.wait(20)
                if not dock:
                    return True
                d.tap('a', after=30)
                for _ in range(120):
                    if not d.r16('world_on'):
                        break
                    d.wait(5)
                self.n.finish()
                return True
            want = math.degrees(math.atan2(px - x, -(py - y))) * 256 / 360
            diff = (want - d.r16('w_h') + 128) % 256 - 128
            b = []
            if diff < -3:
                b.append('left')
            elif diff > 3:
                b.append('right')
            if abs(diff) < 40 or d.r16('w_spd') < 20:
                b.append('b')
            elif abs(diff) > 70 and d.r16('w_spd') > 24:
                b.append('y')                                      # brake into a tight turn
            d.e.set_buttons(*b)
            d.e.run(4)
            f += 4
        d.e.set_buttons()
        raise GameOver(f'world: did not reach {(tx, ty)} (at {d.r16("w_x") // 64},{d.r16("w_y") // 64})')

    def form_name(self):
        """Name of the formation fought last (from tools/data/enemies.py order)."""
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
            import enemies
            return enemies.FORMATIONS[self.form]['name']
        except Exception:
            return str(self.form)

    def _human_turn(self, me, who, lp, size, first, queued, human=True):
        """Revive / rescue / party heal for every policy; with --human also cures and first-turn buffs
        (docs/WORKFLOW.md boss_balance):
        raise a KO'd ally (Mira's Restore, else Smelling Salts), free a swallowed ally with fire
        (Pell's Blaze, else a Firecracker), a party heal item when 2+ are under 30% and Mira can't
        Lighthouse, cure poison/blind (Remedy), and a buff on the first turn (Tamsin Rally, Mira
        Beacon). Returns True when it chose this member's action."""
        d, S = self.d, self.S
        hp = [d.r16('b_hp', 2 * k) for k in range(size)]
        mhp = [d.r16('b_mhp', 2 * k) or 1 for k in range(size)]
        st = [d.r16('b_status', 2 * k) for k in range(size)]
        have = lambda n: d.r8('inventory', S[n]) > queued.get(n, 0)   # noqa: E731

        def item(n, target=None):
            self.command(2)
            self.pick_item(S[n])
            d.tap('a', after=24)
            if target is not None:
                for _ in range((target - me) % size):
                    d.tap('down', after=12)
            d.tap('a', after=24)
            queued[n] = queued.get(n, 0) + 1
            self.stats['tonics'] += 1

        def art(downs, target=None):
            self.command(1)
            self.list_to(downs)
            d.tap('a', after=24)
            if target is not None:
                for _ in range((target - me) % size):
                    d.tap('down', after=12)
            d.tap('a', after=24)

        ko = [k for k in range(size) if not hp[k]]
        if ko:
            if who == 0 and lp >= 10 and self.lv(0) >= 18:
                art(4, ko[0]); self.stats['mend'] += 1; return True          # Restore
            if who != 0 and have('ITEM_SMELLING_SALTS'):
                item('ITEM_SMELLING_SALTS', ko[0]); return True
        if any(x & 0x0020 for x in st):                                     # ST_SWALLOW
            if who == 2 and lp >= 10 and self.lv(2) >= 13:
                art(3); return True                                         # Blaze: fire frees them
            if who != 0 and have('ITEM_FIRECRACKER'):
                item('ITEM_FIRECRACKER'); return True
        low = [k for k in range(size) if hp[k] and hp[k] * 100 < mhp[k] * 30]
        if len(low) >= 2 and who != 0:
            for n in ('ITEM_SEA_SALVE', 'ITEM_KELP_WRAP'):
                if have(n):
                    item(n); return True
        if low or not human:
            return False                                                    # single heals: the normal policy
                                                                            # (the chain bot stops here: it revives,
                                                                            # rescues and party-heals, no cures/buffs)
        sick = [k for k in range(size) if hp[k] and st[k] & 0x0005]         # poison, blind
        if sick and who != 0 and have('ITEM_REMEDY'):
            item('ITEM_REMEDY', sick[0]); return True
        if first and who == 3 and lp >= 6:
            art(1); return True                                             # Rally (party attack up)
        if first and who == 0 and lp >= 6 and self.lv(0) >= 9 and self.lv(0) < 26:
            art(2); return True                                             # Beacon (party defence up)
        return False

    def pick_item(self, item_id):
        """In the battle item list, move the cursor down to item_id (the list
        shows owned consumables in id order)."""
        d, S = self.d, self.S
        owned = [i for i in range(1, 50) if d.r8('inventory', i) > 0]
        self.list_to(owned.index(item_id) if item_id in owned else 0)

    def field_heal(self, pct=60):
        """Out of battle: a Deep / Strong Tonic or Tonic from the field menu (Items), else Mira's Mend (Arts),
        for each member under pct% HP, as a player would before a set fight. Returns doses used."""
        d, S = self.d, self.S
        used = 0
        party = self.party()
        for slot, m in enumerate(party):
          for _try in range(4):
            cur, mx = self.hp(m)
            if not cur and m != 0 and 0 in party and self.hp(0)[0]:
                if not self._field_revive(slot, m):
                    break
                used += 1
                continue
            if not cur or cur * 100 >= mx * pct:
                break
            tonic = next((t for t in ('ITEM_DEEP_TONIC', 'ITEM_STRONG_TONIC', 'ITEM_TONIC')
                          if d.r8('inventory', S[t]) > 0), None)
            before = cur
            if not tonic:                                                  # Mira's Mend (Arts, 4 LP)
                if 0 not in party:
                    return used
                d.tap('start', after=40); d.tap('down', after=10); d.tap('a', after=40)   # Arts
                for _ in range(party.index(0)):
                    d.tap('down', after=8)
                d.tap('a', after=40); d.tap('down', after=10); d.tap('a', after=40)       # Mira, Mend
                for _ in range(slot):
                    d.tap('down', after=8)
                d.tap('a', after=40)
                for _ in range(4):
                    d.tap('b', after=20)
                d.wait(30)
                if self.hp(m)[0] <= before:
                    return used
                used += 1
                continue
            owned = [i for i in range(1, 256) if d.r8('inventory', i) > 0]
            d.tap('start', after=40); d.tap('a', after=30)                 # Items
            for _ in range(owned.index(S[tonic])):
                d.tap('down', after=8)
            d.tap('a', after=30)                                           # the tonic
            for _ in range(slot):
                d.tap('down', after=8)
            d.tap('a', after=40)                                           # on this member
            for _ in range(4):
                d.tap('b', after=20)
            d.wait(30)
            if self.hp(m)[0] <= before:
                return used
            used += 1
        return used

    def _field_revive(self, slot, m):
        """A downed member: Smelling Salts from Items, else Mira's Restore (Arts row 5, 10 LP)."""
        d, S = self.d, self.S
        party = self.party()
        salts = S.get('ITEM_SMELLING_SALTS')
        if salts and d.r8('inventory', salts) > 0:
            owned = [i for i in range(1, 256) if d.r8('inventory', i) > 0]
            d.tap('start', after=40); d.tap('a', after=30)
            for _ in range(owned.index(salts)):
                d.tap('down', after=8)
            d.tap('a', after=30)
        elif self.d.r16('chars', 10) >= 10:                               # Mira's LP
            d.tap('start', after=40); d.tap('down', after=10); d.tap('a', after=40)
            for _ in range(party.index(0)):
                d.tap('down', after=8)
            d.tap('a', after=40)
            for _ in range(4):
                d.tap('down', after=8)
            d.tap('a', after=40)
        else:
            return False
        for _ in range(slot):
            d.tap('down', after=8)
        d.tap('a', after=40)
        for _ in range(4):
            d.tap('b', after=20)
        d.wait(30)
        return self.hp(m)[0] > 0

    # ---- walking ----
    def step(self, dn, *a, **k):
        r = self._step(dn, *a, **k)
        if self.d.r8('spc_song') in self.FIGHT:
            self.battle()
            if self.auto_heal_pct and self.low(self.auto_heal_pct):
                self.field_heal(self.auto_heal_pct + 15)        # patch up from the menu, as a player would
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

    def warp_to(self, x, y, expect, then=None, tries=4):
        d, n = self.d, self.n
        for _ in range(tries):                   # a fight on the way can eat the step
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
            if d.r8('spc_song') in self.FIGHT:   # a random fight that began on the last step
                self.battle()
                n.talk(facing, actor, 50)
                continue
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
        r = self.reading
        ch = (self.frames() - (self.f0 or 0)) / 3600
        print(f'reading: {r.secs / 60:.1f} min this chapter ({READ_WPM} wpm + {READ_BOX:.0f} s a box); '
              f'this chapter with reading {ch + r.secs / 60:.1f} min; '
              f'total with reading {self.frames() / 3600 + r.total() / 60:.1f} min')
        print(emulated_line(self.d))
        st = self.stats
        print(f'result: {"END OF CHAPTER" if ok else "FAILED"}  lv {[self.lv(m) for m in self.party()]}  '
              f'battles {st["battles"]} (won {st["won"]})  tonics {st["tonics"]}  mends {st["mend"]}  '
              f'inn {st["inn"]}  retries {st.get("retries", 0)}  play time {self.frames() / 60 / 60:.1f} min (total, scripted)  '
              f'wall {time.time() - self.t0:.0f}s')
        self.fights.report()
        try:
            from PIL import Image
            o = Image.new('RGB', (256 * 4, 224 * ((len(self.shots) + 3) // 4)))
            for i, (_, im) in enumerate(self.shots):
                o.paste(im, ((i % 4) * 256, (i // 4) * 224))
            o.save(sheet)
        except Exception as e:                   # noqa: BLE001
            print('no contact sheet:', e)
