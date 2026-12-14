"""Hand-edit files: per-frame pixel patches applied after the automatic passes.

Format (plain text, one file per character set, e.g.
assets/art/rig/battle_party.edits):

    # comment
    [osk 3]                 frame key (the art module decides what keys mean)
    @ 10 12                 a patch grid starts at x 10, y 12
    ..1.                    hex digit = palette slot ('0' = transparent),
    .1d1                    '.' = leave the pixel as it is
                            (a blank line or the next directive ends the grid)
    px 5 6 1                one pixel: x y slot

Workflow (tools/art/rig/edit.py):
    python3 tools/art/rig/edit.py dump battle_party "osk 3" > /tmp/osk3.txt
    ... edit the grid in a text editor (or by script) ...
    python3 tools/art/rig/edit.py diff battle_party "osk 3" /tmp/osk3.txt >> assets/art/rig/battle_party.edits
"""
import os


def load(path):
    """-> {key: [(x, y, slot), ...]}"""
    out = {}
    if not path or not os.path.exists(path):
        return out
    key = None
    grid = None
    with open(path) as fh:
        for raw in fh:
            line = raw.split('#', 1)[0].rstrip()
            s = line.strip()
            if not s:
                grid = None
                continue
            if s.startswith('['):
                key = s[1:s.index(']')].strip()
                out.setdefault(key, [])
                grid = None
            elif s.startswith('@'):
                _, x, y = s.split()
                grid = [int(x), int(y), 0]
            elif s.startswith('px '):
                _, x, y, c = s.split()
                out[key].append((int(x), int(y), int(c, 16)))
                grid = None
            elif grid is not None:
                x0, y0, j = grid
                for i, ch in enumerate(s):
                    if ch != '.':
                        out[key].append((x0 + i, y0 + j, int(ch, 16)))
                grid[2] += 1
            else:
                raise ValueError('%s: stray line %r' % (path, raw))
    return out


def dump(f):
    """A frame as a hex grid with a column ruler (the ruler lines start
    with '#', so the dump can be edited and diffed as is)."""
    w = len(f[0])
    lines = ['#  ' + ''.join(str(x // 10) for x in range(w)),
             '#  ' + ''.join(str(x % 10) for x in range(w))]
    for y, row in enumerate(f):
        lines.append('%2d ' % y + ''.join('%x' % c for c in row))
    return '\n'.join(lines) + '\n'


def parse_dump(text):
    rows = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        _, g = line.split(None, 1) if line[:3].strip().isdigit() else ('', line)
        rows.append([int(ch, 16) for ch in g.strip()])
    return rows


def diff(key, before, after):
    """The patch block that turns `before` into `after` ('' if none)."""
    ch = [(x, y) for y in range(len(before)) for x in range(len(before[0])) if before[y][x] != after[y][x]]
    if not ch:
        return ''
    x0 = min(x for x, _ in ch); x1 = max(x for x, _ in ch)
    y0 = min(y for _, y in ch); y1 = max(y for _, y in ch)
    out = ['[%s]' % key, '@ %d %d' % (x0, y0)]
    for y in range(y0, y1 + 1):
        out.append(''.join('%x' % after[y][x] if before[y][x] != after[y][x] else '.'
                           for x in range(x0, x1 + 1)))
    return '\n'.join(out) + '\n'
