#!/usr/bin/env python3
"""Osk Varr's dialogue portrait: a hand-cleaned 48x48 pixel map.

How it was made (docs/PIPELINES.md, "Portraits"): wolfhead.py holds a wolf
head armature measured from a real grey wolf (muzzle a little under half the
head length, ears short and wide-set, eyes oblique at the stop, a neck about as
wide as the cheeks). osk_construct.py turns it to a three-quarter view (yaw 33,
pitch 13, roll 6, head scale 1.58 and 1.1x wider: a smaller head read as too
narrow for the shoulders), paints flat planes between the landmarks at 8x and
reduces them to 48x48 (candidate 'H'). The map below is that reduction cleaned by hand:
ear shapes and the notch in the near ear, the eyes, nose and mouth line, the
cheek ruff tufts (kept a step darker than the muzzle so the silver muzzle is the
brightest mass and the facing reads at 1x), the jaw's shadow on the neck and the
turned-up oilskin collar.
Edit the map, not the generator, then run this file: it writes the drop-in
assets/portraits/osk.png that tools/art/portraits.py packs.

Characters (palette indices; keep the layout so a recolour, e.g. Elder Maro,
can reuse the map with another PALETTE):
  k ink   . background   a b c d e fur, dark to light   w silver/cream
  o p q r oilskin, dark to light   Y amber eye   P inner ear   H highlight
"""

CHARS = ' k.abcdewopqrYPH'

PALETTE = ['#181018', '#203058',
           '#2a2a3c', '#4a4a5c', '#727484', '#9ea2ac', '#cacacc', '#ece6d6',
           '#3c2820', '#785030', '#a87848', '#d8b060', '#e0a020', '#9a6670', '#f8f0e0']

MAP = """
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
kk............................................kk
k..............bk..............................k
k..............ak..................k...........k
k.............abck................ak...........k
k.............aaadk...............ak...........k
k.............aPPbk..............abk...........k
k..............aPack............aPbk...........k
k............abPPPadk..........aaPkk...........k
k............abPPPPadccb......acbbk............k
k............aPPPPPacddddccbaacbbbk............k
k............aPPPPPPbdddddcaacbbbbk............k
k...........abPPPPcdeeeeeedcccbbbbk............k
k..........acabcdddeeeeeeeddcccbbbk............k
k..........addddcdddeeeeeedddcccbck............k
k.........acccccdccddeeeeeddddcccck............k
k.........acccddccccddddddddddccckk............k
k.........acccddcccccdddddddddccck.............k
k.........accdddcccccccdddddddccck.............k
k.........acdddccccccbbcccddddccck.............k
k..........adddccccckkkkccccdccckk.............k
k..........adddcccccYYkkcddddcckkk.............k
k..........addcccccccYYckweddccYYk.............k
k........addddedccccccccdeeeedddcc.............k
k........adddddeddcccccdwweeeddccbk............k
k.........dddddeddddccwwwwwweeddcbk............k
k........addddedddddeewwwwwwwweddk.............k
k.......adddddddddddeewwwwwwwwedkkk............k
k........addddddddddeewwwwwwwwwwkckkk..........k
k.........adddddddddeewwwwwwwwwwwkkkkk.........k
k.........akkddcccccddwwwwwwwwwwwwkk...........k
k............adcccbbbbbwwwwwwwwwwkk............k
k............accdeecbbwwwkkkkkkkkkk............k
k............accdeedbbbckcccccccck.............k
k............accceeddddddbbbbbbbk..............k
k...........oqbcceedddddddddddbbbbok...........k
k.......oorrrrqbceeddddddeedddbbboqqok.........k
k....oorrrrrrrqpbedeeeeeeeedddbbbpqqqqok.......k
k..orrrrropqqqqqpddewwwwwwddddbbopppqqqqook....k
korrrrrqqpoqqqqqqbddwwwwwedddcbopppppppqqqqook.k
krrrqqqqqqopqqqqqqbdewwwwdddkkboppppppppppqqqqok
krrqqqqqqqpoqqqqqqpddwwweddkk.oppppppppppppppqqk
kqqqqqqqqqqrrqqqqqqbdewwdddk.oppoppppppppppppppk
kqqqqppppqrHprqqqqqoddwedddboppooppppppppppppppk
kqpppppppqrporqqqqqpcdedddcoppoooppppppppppppppk
kpppppppppqrrqqqqqqqodddddapppoooppppppppppppppk
kkppppppppqqpoqqqqqqpcdddbpppoooooppppppppppppkk
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
"""


def pixels():
    rows = [r for r in MAP.strip('\n').split('\n')]
    assert len(rows) == 48 and all(len(r) == 48 for r in rows), 'Osk map must be 48x48'
    return [[CHARS.index(ch) for ch in r] for r in rows]


# Maro is told from Osk by more than colour: the near ear's tip folds over
# (age), a long white chin tuft, no harness ring.
MARO_EDITS = [(2, 13, '.....'), (3, 13, '.....'), (4, 13, '.cddk'), (5, 13, 'cdbadk'),
              (34, 27, 'wwwwk'), (35, 27, 'ewwk'), (36, 28, 'wk')]


def pixels_maro():
    img = pixels()
    for y, x, s in MARO_EDITS:
        for i, ch in enumerate(s):
            img[y][x + i] = CHARS.index(ch)
    return img


def image(palette=PALETTE, img=None):
    from PIL import Image
    cols = [(0, 0, 0)] + [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in palette]
    im = Image.new('RGB', (48, 48))
    im.putdata([cols[c] for r in (img or pixels()) for c in r])
    return im


# Elder Maro of the Varrin: Osk's build, fur gone white, a kelp-dyed shawl for the oilskin.
MARO = ['#181018', '#203058',
        '#4a4850', '#76747c', '#a4a2a8', '#cecbcc', '#f0ece4', '#fcf8ec',
        '#1e3828', '#2e5a3e', '#4c8058', '#7aa87a', '#c88a2a', '#8a5a5a', '#fcf8ec']


if __name__ == '__main__':
    import os
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    for key, pal, img in (('osk', PALETTE, None), ('maro', MARO, pixels_maro())):
        out = os.path.join(root, 'assets', 'portraits', key + '.png')
        image(pal, img).save(out)
        print('wrote', out)
