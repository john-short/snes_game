#!/usr/bin/env python3
"""Models of the Chapter 6 tower puzzles (Skerry Light floors 2-3, Gale Rock's wind hall) and a
breadth-first solver for them.

The models are the design: tests/test_tower_puzzles.py checks every one is solvable, has no dead end
(from every reachable state the goal can still be reached, so nothing softlocks) and needs the moves
the design says it needs. tools/emu/play_ch6.py drives the wind hall with `WindHall.plan`, re-planning
from where Mira actually stands after every step (a fight on the way can't throw it off).

Run: python3 tools/data/tower_puzzles.py   (prints each puzzle's shortest solution)

Coordinates are room coordinates (tools/art/ts_tower.py rooms()); add tools/maps/ch6.py PAD[room]
for map coordinates.
"""
from collections import deque


def bfs(start, succ, is_goal):
    """Shortest path from start; returns (path of (action, state), states seen, dead states)."""
    prev = {start: None}
    q = deque([start])
    while q:
        s = q.popleft()
        for a, t in succ(s):
            if t not in prev:
                prev[t] = (s, a)
                q.append(t)
    goals = [s for s in prev if is_goal(s)]
    rev = {}
    for s in prev:
        for _, t in succ(s):
            rev.setdefault(t, []).append(s)
    good, q = set(goals), deque(goals)
    while q:
        u = q.popleft()
        for p in rev.get(u, ()):
            if p not in good:
                good.add(p)
                q.append(p)
    dead = [s for s in prev if s not in good]
    if not goals:
        return None, prev, dead
    best = None
    for g in goals:
        path, s = [], g
        while prev[s]:
            s, a = prev[s]
            path.append(a)
        if best is None or len(path) < len(best):
            best = path[::-1]
    return best, prev, dead


# ---------------------------------------------------------------------------
# Gale Rock, the wind hall (gale_1)
class WindHall:
    """Two draughts across the hall, each blowing east or west by its own vane. Entering a draught
    cell slides you in its wind until the next cell is solid (a cask, the lever pillar, the wall).
    Levers are solid cells pressed from any side. State: (x, y, hi_east, lo_east)."""
    X0, X1 = 4, 26                       # draught columns
    HI, LO = (13, 14), (15, 16, 17)      # draught rows
    CASKS = ((4, 13), (9, 13), (23, 14))
    LEVER_HI = (8, 14)                   # on a pillar in the upper draught (q6_lever_hi)
    LEVER_LO = (26, 19)                  # by the east wall (q6_lever_lo)
    CHEST = (26, 12)
    START = (15, 24)
    GOAL = {(4, 11), (5, 11)}            # the stair to gale_2

    def __init__(self):
        f = set()
        f |= {(x, y) for x in range(self.X0, self.X1 + 1) for y in self.HI + self.LO}
        f |= {(x, y) for x in range(4, 27) for y in range(18, 24)}       # the south floor
        f |= {(14, 24), (15, 24), (4, 12), (5, 12)} | self.GOAL          # door, stair landing
        f -= set(self.CASKS) | {self.LEVER_HI, self.LEVER_LO}
        self.floor = f

    def wind(self, y, hi, lo):
        if y in self.HI:
            return 1 if hi else -1
        if y in self.LO:
            return 1 if lo else -1
        return 0

    def succ(self, s):
        x, y, hi, lo = s
        for d, (dx, dy) in (('up', (0, -1)), ('down', (0, 1)), ('left', (-1, 0)), ('right', (1, 0))):
            t = (x + dx, y + dy)
            if t == self.LEVER_HI:
                yield ('lever_hi', d), (x, y, not hi, lo)
                continue
            if t == self.LEVER_LO:
                yield ('lever_lo', d), (x, y, hi, not lo)
                continue
            if t not in self.floor:
                continue
            w = self.wind(t[1], hi, lo)
            if w:
                while (t[0] + w, t[1]) in self.floor:
                    t = (t[0] + w, t[1])
            yield ('go', d), (t[0], t[1], hi, lo)

    def solve(self, x=None, y=None, hi=False, lo=False):
        s0 = (x if x is not None else self.START[0], y if y is not None else self.START[1], hi, lo)
        return bfs(s0, self.succ, lambda s: (s[0], s[1]) in self.GOAL)

    def plan(self, x, y, hi, lo):
        """The shortest solution from this state (room coordinates)."""
        return self.solve(x, y, hi, lo)[0]


# ---------------------------------------------------------------------------
# The Skerry Light, floor 2 (skerry_2): the switch-back
def skerry2():
    """Areas: centre (door, wheel A), east strip (wheel B, past the east channel), west strip (stair
    landing, past the west channel). A swaps the lava west <-> east; B shuts the stair's steam.
    State: (area, a_turned, b_turned)."""
    def succ(s):
        area, a, b = s
        west_hot, east_hot = not a, a
        if area == 'centre':
            yield 'A', ('centre', not a, b)
            if not east_hot:
                yield 'cross east', ('east', a, b)
            if not west_hot:
                yield 'cross west', ('west', a, b)
        if area == 'east':
            yield 'B', ('east', a, not b)
            if not east_hot:
                yield 'cross back', ('centre', a, b)
        if area == 'west':
            if not west_hot:
                yield 'cross back', ('centre', a, b)
            if b:
                yield 'stair', ('stair', a, b)
    return bfs(('centre', False, False), succ, lambda s: s[0] == 'stair')


# ---------------------------------------------------------------------------
# The Skerry Light, floor 3 (skerry_3): three jets and the heat seam
def skerry3():
    """Every wheel shuts/reopens its jet and flips the seam hot <-> cold. West wheel (jet 1) is north
    of the seam, the middle (jet 2) and east (jet 3) wheels south with the door. The stair is north
    and opens when all three jets are shut. State: (side, w, m, e, hot)."""
    def succ(s):
        side, w, m, e, hot = s
        if side == 'south':
            yield 'middle wheel', ('south', w, not m, e, not hot)
            yield 'east wheel', ('south', w, m, not e, not hot)
        else:
            yield 'west wheel', ('north', not w, m, e, not hot)
            if w and m and e:
                yield 'stair', ('stair', w, m, e, hot)
        if not hot and side in ('south', 'north'):
            yield 'cross', ('north' if side == 'south' else 'south', w, m, e, hot)
    return bfs(('south', False, False, False, False), succ, lambda s: s[0] == 'stair')


if __name__ == '__main__':
    for name, (path, seen, dead) in (('gale_1 wind hall', WindHall().solve()), ('skerry_2', skerry2()),
                                     ('skerry_3', skerry3())):
        print(f'{name}: {len(path)} moves, {len(seen)} states, {len(dead)} dead ends')
        for a in path:
            print('   ', a)
