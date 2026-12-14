"""Path-finding walker for scripted playtests.

    from drive import Driver
    from nav import Nav
    d = Driver(); n = Nav(d)
    n.goto(10, 5)            # BFS over the current map's solid cells and NPCs
    n.talk('up')             # face a direction and press A
    n.map_name()             # current map

Collision comes from the map source (assets/maps/<name>.map) and the tileset's
metatile attributes (build/gfx/ts_<tileset>.json); NPC positions are read from
WRAM each time a path is planned.
"""
import json
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import mapc  # noqa: E402

BLOCK = 0x01 | 0x02 | 0x04     # solid, water, counter
DIRS = {'down': (0, 1), 'up': (0, -1), 'left': (-1, 0), 'right': (1, 0)}


class Nav:
    def __init__(self, driver):
        self.d = driver
        self.ids = {}
        for line in open(os.path.join(ROOT, 'build', 'maps', 'map_ids.inc')):
            k, _, v = line.partition('=')
            self.ids[int(v)] = k.strip()[4:].lower()
        self._cache = {}

    def map_name(self):
        return self.ids.get(self.d.r16('map_id'))

    def grid(self, name):
        if name in self._cache:
            return self._cache[name]
        s = mapc.parse(os.path.join(ROOT, 'assets', 'maps', f'{name}.map'))
        ts = s['tileset'][0]
        tsd = json.load(open(os.path.join(ROOT, 'build', 'gfx', f'ts_{ts}.json')))
        legend = {}
        for entry in s.get('legend', []):
            ch, _, nm = entry.partition(' ')
            legend[ch] = nm.strip()
        rows = s['map']
        g = [[legend.get(c) for c in r] for r in rows]
        for y, row in enumerate(g):
            for x, v in enumerate(row):
                if v and '|' in v:
                    opts = v.split('|')
                    row[x] = opts[((x * 73856093) ^ (y * 19349663)) % 97 % len(opts)]
        cells = mapc.cell_grid(name, g, tsd)
        solid = [[bool(c[2] & BLOCK) for c in row] for row in cells]
        self._cache[name] = solid
        # warp cells: never walked through on the way to somewhere else
        self._warps = getattr(self, '_warps', {})
        self._warps[name] = {(int(w.split()[0]), int(w.split()[1])) for w in s.get('warps', [])}
        return solid

    def npcs(self):
        out = set()
        for i in range(1, 16):
            fl = self.d.r16('actor_flags', i * 2)
            if fl & 0x05 == 0x05:          # active + solid
                out.add((self.d.r16('actor_tx', i * 2), self.d.r16('actor_ty', i * 2)))
        return out

    def path(self, tx, ty):
        solid = self.grid(self.map_name())
        h, w = len(solid), len(solid[0])
        occ = self.npcs() | self._warps.get(self.map_name(), set())
        start = self.d.pos()
        prev = {start: None}
        q = deque([start])
        while q:
            p = q.popleft()
            if p == (tx, ty):
                break
            for dn, (dx, dy) in DIRS.items():
                n = (p[0] + dx, p[1] + dy)
                if n in prev or not (0 <= n[0] < w and 0 <= n[1] < h):
                    continue
                if n != (tx, ty) and (solid[n[1]][n[0]] or n in occ):
                    continue
                prev[n] = (p, dn)
                q.append(n)
        if (tx, ty) not in prev:
            return None
        steps = []
        p = (tx, ty)
        while prev[p]:
            p, dn = prev[p]
            steps.append(dn)
        return steps[::-1]

    def goto(self, tx, ty, tries=4):
        """Walk to (tx, ty). Returns True on arrival (False if blocked or the map
        changed on the way, e.g. a warp)."""
        m0 = self.map_name()
        for _ in range(tries):
            steps = self.path(tx, ty)
            if steps is None:
                return False
            for dn in steps:
                if self.d.step(dn) == 0:
                    break
                if self.map_name() != m0:
                    return False
            if self.d.pos() == (tx, ty):
                return True
        return self.d.pos() == (tx, ty)

    def talk(self, d, presses=1, after=40):
        self.d.face(d)
        want = {'down': 0, 'up': 1, 'left': 2, 'right': 3}.get(d)
        for hold in (2, 4, 6):              # a 1-frame tap is lost when the field loop lags a frame
            if want is None or self.d.r16('actor_dir') & 0xFF == want:
                break
            self.d.tap(d, hold=hold, after=4)
        for _ in range(presses):
            self.d.tap('a', after=after)

    def busy(self):
        return ((self.d.r16('field_mode') & 0xFF) or (self.d.r16('warp_pending') & 0xFF)
                or self.d.r8('inidisp_shadow') != 0x0F)

    def finish(self, limit=60, after=30):
        """Press A through dialogue until the field is idle (no script, no warp,
        screen fully lit) for a few frames. Returns the number of presses."""
        n = 0
        calm = 0
        for _ in range(limit * 3):
            if self.busy():
                calm = 0
                if self.d.r16('text_open') & 0xFF:
                    self.d.tap('a', after=after)
                    n += 1
                else:
                    self.d.wait(10)
            else:
                calm += 1
                if calm >= 3:
                    break
                self.d.wait(10)
        return n
