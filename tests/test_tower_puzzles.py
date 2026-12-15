"""The Chapter 6 tower puzzles (tools/data/tower_puzzles.py): solvable, no dead ends, and as deep as
the design says (docs/DESIGN.md "Tower puzzles")."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools', 'data'))
import tower_puzzles as T  # noqa: E402


def test_wind_hall():
    path, seen, dead = T.WindHall().solve()
    assert path and not dead
    throws = [a for a in path if a[0].startswith('lever')]
    assert len(throws) == 4 and {a[0] for a in throws} == {'lever_hi', 'lever_lo'}


def test_wind_hall_chest_reachable():
    h = T.WindHall()
    _, seen, _ = h.solve()
    x, y = h.CHEST
    assert any((s[0], s[1]) == (x, y + 1) and s[2] for s in seen)     # below the nook, upper draught east


def test_skerry2():
    path, _, dead = T.skerry2()
    assert not dead and path == ['cross east', 'B', 'cross back', 'A', 'cross west', 'stair']


def test_skerry3():
    path, _, dead = T.skerry3()
    assert not dead and path[-2:] == ['west wheel', 'stair'] and len(path) == 5
