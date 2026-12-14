#!/usr/bin/env python3
"""Osk Varr's dialogue portrait: a hand-cleaned 48x48 pixel map.

How it was made (docs/PIPELINES.md, "Portraits"): wolfhead.py holds a wolf
head armature measured from a real grey wolf (muzzle a little under half the
head length, ears short and wide-set, eyes oblique at the stop, a neck about as
wide as the cheeks). osk_construct.py turns it to a three-quarter view (yaw 33,
pitch 13, roll 6), paints flat planes between the landmarks at 8x and reduces
them to 48x48 (candidate 'G'). The map below is that reduction cleaned by hand:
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
k..............................................k
k...............a..............................k
k...............ak...............b.............k
k...............ack.............ck.............k
k...............aak............cbk.............k
k..............aPack..........cabk.............k
k...............aPak..........cPbk.............k
k..............aPPPbk........caPbk.............k
k..............aPPPacccb....bcaabk.............k
k.............abPPPPddeddcbacbbbbk.............k
k.............aPPPPPcddeeccacbbbk..............k
k............acPPcddeeeeedcccbbbk..............k
k............accddddeeeeeddcccbbk..............k
k...........acdccdcddeeeeeddcccck..............k
k...........acccddccdddddddddcckk..............k
k...........accddccccdddddddccck...............k
k...........acdddccccccdddddccck...............k
k...........kcddcccccbbccdddbbck...............k
k............dddcccckkkkcccdkkkk...............k
k............addccccYYkkkeddYYkk...............k
k............addcccccYYckeddcYck...............k
k...........addeddcccccdwweddcbk...............k
k............addedddccdwwwweddcbk..............k
k...........adddedddddwwwwwwweddkk.............k
k...........adddddddeewwwwwwwwekckk............k
k...........adddddddeewwwwwwwwwkkkk............k
k............addddddeewwwwwwwwwwkk.............k
k...........kkddccccddwwwwwwwwwwk..............k
k.............abbbbbbbwwkkkkkkkk...............k
k.............aacdeebbkkccccccck...............k
k............krqcdeeddccbbbbbbk................k
k...........krqqoceedddddddccbbopk.............k
k...........orqqoceedddddddddbboppk............k
k........oorrrrqbceeddddeedddbbboqqook.........k
k....oorrrrrrrqqpbedeeeeeedddbbbpqqqqqok.......k
k..orrrrropqqqqqqpddeeeeeedddbboppppqqqqook....k
korrrrrqqpoqqqqqqqbdewwwwdddcboppppppppqqqqook.k
krrrqqqqqqopqqqqqqqbdwwweddkkbopppppppppppqqqqok
krrqqqqqqqooqqqqqqqodewweddk.opppppppppppppppqqk
kqqqqqqqqqprrqqqqqqpcewwddkkoppopppppppppppppppk
kqqqqppppqrHprqqqqqpcdweddk.oppooppppppppppppppk
kqpppppppqrporqqqqqqbdwdddcoppoooppppppppppppppk
kppppppppqqrrqqqqqqqodedddapppoooppppppppppppppk
kpppppppppqqpoqqqqqqpcdddcoppooooopppppppppppppk
kkppppppppqqpopqqqqqqbdddopppoooooppppppppppppkk
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
"""


def pixels():
    rows = [r for r in MAP.strip('\n').split('\n')]
    assert len(rows) == 48 and all(len(r) == 48 for r in rows), 'Osk map must be 48x48'
    return [[CHARS.index(ch) for ch in r] for r in rows]


def image(palette=PALETTE):
    from PIL import Image
    cols = [(0, 0, 0)] + [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in palette]
    im = Image.new('RGB', (48, 48))
    im.putdata([cols[c] for r in pixels() for c in r])
    return im


if __name__ == '__main__':
    import os
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    out = os.path.join(root, 'assets', 'portraits', 'osk.png')
    image().save(out)
    print('wrote', out)
