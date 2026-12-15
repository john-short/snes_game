#!/usr/bin/env python3
"""Costume accents for finished portrait maps (r16): the grey and navy uniforms told apart by facings, piping
and sashes instead of the shared coat. Each entry edits a hand_faces.MAPS map in place (the coat rows only);
run once to print the edited map, which is pasted back into MAPS (the shipped map is the source of truth).

    python3 tools/art/costume.py KEY > /tmp/KEY.txt

Map chars: x/y/z = coat C0/C1/C2 (dark, mid, lit), '@' = the face's accent colour, 'W' white.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import hand_faces as HF  # noqa: E402

COAT = 'xyz'


def _line(g, a, b, ch, w=1, only=COAT):
    """A 1-2 px line from a to b over coat pixels only."""
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        y = round(y0 + (y1 - y0) * i / n)
        for dx in range(w):
            if 0 <= y < 48 and 0 <= x + dx < 48 and g[y][x + dx] in only:
                g[y][x + dx] = ch


def brannock(g):
    """A red sash from the far shoulder to the near hip (the sergeant's red already rings his collar)."""
    _line(g, (37, 36), (15, 46), '@', 2)


def durrow(g):
    """Harbourmaster's gold piping down the coat's front edge and three brass buttons."""
    _line(g, (18, 35), (23, 46), '@', 1)
    for y in (39, 42, 45):
        g[y][29] = '@'


def wick(g):
    """Gold piping down the front edge of his tight lieutenant's coat."""
    _line(g, (18, 34), (22, 46), '@', 1)


def vash(g):
    """The commodore's gold sash, far shoulder to near hip: tells him from Corvane's plain navy."""
    _line(g, (36, 37), (16, 46), '@', 2)


EDITS = {'brannock': brannock, 'durrow': durrow, 'wick': wick, 'vash': vash}


def edited(key):
    g = [list(r) for r in HF.MAPS[key].strip('\n').split('\n')]
    EDITS[key](g)
    return '\n'.join(''.join(r) for r in g)


if __name__ == '__main__':
    print(edited(sys.argv[1]))
