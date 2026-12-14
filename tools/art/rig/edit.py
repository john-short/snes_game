#!/usr/bin/env python3
"""Hand-edit helper for rigged art.

    python3 tools/art/rig/edit.py dump MODULE KEY            print the frame before hand edits
    python3 tools/art/rig/edit.py final MODULE KEY           print the frame after hand edits
    python3 tools/art/rig/edit.py diff MODULE KEY FILE       patch block from an edited dump
    python3 tools/art/rig/edit.py keys MODULE                list frame keys

MODULE is an art module in tools/art that defines rig_keys(), rig_auto(key)
(the frame after the automatic passes) and RIG_EDITS (its edits file path).
Append the diff output to RIG_EDITS; it is applied on the next build.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', '..'))

from rig import edits, cleanup  # noqa: E402


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, mod = argv[0], importlib.import_module(argv[1])
    if cmd == 'keys':
        print('\n'.join(mod.rig_keys()))
        return 0
    key = argv[2]
    auto = mod.rig_auto(key)
    if cmd == 'dump':
        sys.stdout.write(edits.dump(auto))
    elif cmd == 'final':
        sys.stdout.write(edits.dump(cleanup.apply_edits(auto, edits.load(mod.RIG_EDITS).get(key))))
    elif cmd == 'diff':
        after = edits.parse_dump(open(argv[3]).read())
        base = cleanup.apply_edits(auto, edits.load(mod.RIG_EDITS).get(key))
        sys.stdout.write(edits.diff(key, base, after))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
