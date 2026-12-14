#!/usr/bin/env python3
"""Chapter 6 maps: the sand-yacht chapter (Hask, the five towers).

Run: python3 tools/maps/ch6.py   (writes assets/maps/*.map; build.py runs it)

Each docking map has a row of `w6_sail_*` triggers on its shore: stepping on
one boards the Gristle (warp to MAP_WORLD at the dock's plane cell, see
tools/art/m7world.py DOCKS).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapkit import Map  # noqa: E402


def stub(name, title, sail):
    """First-pass island: mud with a landing row along the south edge."""
    m = Map(name, 'seabed_road', 24, 20, 'mud', music='SONG_FLATS', encounters='ENC_NONE', title=title)
    for x in range(8, 16):
        m.trigger(x, 19, sail)
    m.write()


def main():
    stub('hask', 'Hask', 'w6_sail_hask')
    stub('skerry_isle', 'The Skerry Light', 'w6_sail_skerry')
    stub('gale_isle', 'Gale Rock', 'w6_sail_gale')


if __name__ == '__main__':
    main()
