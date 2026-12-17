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

PALETTE = ['#181018', '#424c66',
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
k..........adddcccccYHkkcddddcckkk.............k
k..........addcccccccYYckweddccYYk.............k
k........addddedccccccccdeeeedddcc.............k
k........adddddeddcccccdwweeeddccbk............k
k.........dddddeddddccwwwwwweeddcbk............k
k........addddedddddeewwwwwwwweddk.............k
k.......adddddddddddeewwwwwwwwedkkk............k
k........addddddddddeewwwwwwwwwwkckkk..........k
k.........adddddddddeewwwwwwwwwwwkkkk..........k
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



# Expression variants for `Osk[expr]:` headers, as edits on the map above.
# Near eye: rows 20-22, columns 20-23; far eye row 22, columns 31-32; brow
# row 19; mouth line row 32, lower jaw row 33.
OSK_EXPR = {
    # happy: eyes open under a lifted brow, mouth corner curled up, jaw dropped in an open smile (p04: the old
    # closed-eye squint over a pink strip read as "what is this expression?").
    'happy': [(19, 20, 'cccc'), (18, 20, 'bbbb'), (31, 23, 'kk'), (32, 23, 'k'),
              (33, 24, 'kkPPPPPkk'), (34, 25, 'kkkkkkk')],
    'sad': [(2, 13, '.....'), (3, 13, '.....'), (4, 13, '.cddk'), (5, 13, 'cdbadk'), (3, 35, '.'), (4, 34, '..'), (5, 34, 'ak'), (19, 18, 'aabc'), (18, 21, 'aaa'), (17, 23, 'aa'), (21, 20, 'kkkk'), (22, 20, 'kYYc'), (23, 20, 'bbb'), (22, 31, 'kY'),
            (32, 22, 'kk'), (33, 21, 'kk'), (31, 33, 'kc'), (32, 33, 'c')],
    'angry': [(2, 13, '.....'), (3, 13, '.....'), (4, 13, '.cddk'), (5, 13, 'cdbadk'), (3, 35, '.'), (4, 34, '..'), (5, 34, 'ak'), (24, 23, 'dd'), (25, 25, 'dd'), (26, 27, 'd'),
              # heavy brows in a steep V, inner ends driven down onto the eyes, a furrow between them (John,
              # Dec 17: the flat brow read too mild to be angry)
              (17, 18, 'kk'), (18, 18, 'akkk'), (19, 20, 'akkkk'), (20, 20, 'kkkkkk'), (21, 23, 'kkk'), (22, 23, 'k'),
              (21, 29, 'kkk'), (20, 30, 'kkk'), (19, 32, 'kk'), (18, 26, 'bb'), (19, 26, 'b'),
              # stern closed mouth, lip lifted over one fang (p04: the black box with two teeth read as a
              # broken mouth, and a full snarl was too much for his dry lines)
              (22, 30, 'kkY'), (31, 28, 'kk'), (32, 30, 'k'), (33, 29, 'kwwk'), (33, 24, 'k')],
    'surprised': [(17, 20, 'aaaa'), (18, 19, 'cccccc'), (19, 19, 'ckkkkc'), (20, 19, 'kwYYwk'), (21, 19, 'kwYkwk'),
                  (22, 20, 'kkkk'), (21, 31, 'kk'), (22, 30, 'wYY'), (32, 24, 'kkkkkkkkkk'),
                  (33, 24, 'kkkkkkkkk'), (34, 24, 'kPPPPkk'), (35, 25, 'kkkkk')],
}


def pixels_expr(expr, img=None):
    img = img or pixels()
    for y, x, s in OSK_EXPR[expr]:
        for i, ch in enumerate(s):
            img[y][x + i] = CHARS.index(ch)
    return img


# Maro and Ash have heads of their own, built like Osk's (osk_construct.py CANDIDATES 'MARO'/'ASH':
# wolfhead.shape knobs): Maro old and heavy with a short blunt muzzle and low ears, Ash lean with a long
# fine muzzle, tall ears and a notched one. The maps below are those reductions plus hand pixels.
MARO_MAP = """
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
kk............................................kk
k..............................................k
k..............................................k
k............dk................................k
k............dadk..............................k
k............daadk....................ak.......k
k............dPPadk..................akk.......k
k............dPPPadk................abk........k
k............dPPPPaadaaaak........aabbk........k
k............dPPPPPaadccccaak....acbbbk........k
k............aPPPPPPaddcceeccaaaacbbbkk........k
k............aaPaaddeeeeeeedcccccbbbbk.........k
k...........daadddddeeeeeeedddccccbbbk.........k
k..........adddddddddeeeeeeedddccccbck.........k
k..........acddddcccddeeeeeeddddcccbkk.........k
k.........dddddddccccdddddddddddccckk..........k
k........ddddddddccccccdddddddddccck...........k
k.......ddddddddcccccccccddddddcccck...........k
k......kddddddddccccckkkcccddddcccck...........k
k.......dddddddcccccccYkkkccccdcccck...........k
k......ddddddddccccccccYYkkwwwwdckkk...........k
k....ddddddddddcccccccccckwwwwwwdYYk...........k
k...kddddddddddeeccccccccwwwwwwwwddk...........k
k....ddddddddddeeeecccccwwwwwwwwwwdk...........k
k....ddddddddddeeeeeecccwwwwwwwwwwddk..........k
k..kkddddddddddeeeeeeeewwwwwwwwwwwwddk.........k
k....kdddddddddeeeeeeeewwwwwwwwwwkwwddk........k
k.....dddddddddeeeeeeeewwwwwwwwwwkkHkck........k
k.....kkkddddddeeeeeeeewwwwwwwwwwwkkkkk........k
k........kkkkddcebbbbbekwwwwwwwwwcckkkk........k
k............ddceeebbbbbkkwwwwwwccccckk........k
k............acceeeddbbbbbkkkwwcccccck.........k
k............acceeedddddbbbbcccckkckkk.........k
k............acceeeddddddddddbccccbk...........k
k...........rocceeddddddddddddbbbcok...........k
k........rrrrroceeddddddddddddbbbboqok.........k
k.....rrrrrrrqqoeedwwwwwwwwddddbboqqqqok.......k
k..rrrrrrooqqqqqoddwwwwwwwdddddbbopppqqqook....k
k.rrrrrqqooqqqqqqoddwwwwwwddddbboppppppqqqqook.k
krrrqqqqqqoqqqqqqoddwwwwwdddkkboppppppppppqqqqok
krrqqqqqqqooqqqqqqoddwwwwddkk.oppppppppppppppqqk
kqqqqqqqqqqrrqqqqqoddwwwddkk.oppoppppppppppppppk
kqqqqppppqrHorqqqqqoddwwddk.opppoppppppppppppppk
kqpppppppqroorqqqqqoddwddkkopppooppppppppppppppk
kpppppppppqrrrqqqqqqoddddk.oppoooppppppppppppppk
kkppppppppqqqoqqqqqqoddddooppoooooppppppppppppkk
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
"""

ASH_MAP = """
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
kk............................................kk
k.........k....................................k
k.........k....................................k
k.........ak..........ak.......................k
k.........ak..........ak.......................k
k.........aak.........ak.......................k
k.........kaak.......abk.......................k
k..........aak.......abk.......................k
k..........aPak......abk.......................k
k........daPPak.....abbk.......................k
k........dPPPPadaak.abbk.......................k
k........dPPPPPdceeaccbk.......................k
k.......adPPPPdeeeedccck.......................k
k......acdPPadeeeeeeddck.......................k
k.....accdaddddeeeeeeddck......................k
k.....accaddccddeeeedddck......................k
k....acccdccdcccddddddddck.....................k
k....acccccddcccccPdddddck.....................k
k....accccdddcccckcPcddddbk....................k
k....kccccdddcccckkkkcccdkkk...................k
k.....accddddcccccYYkkceeYYk...................k
k.....kccddddcccccccYkwwekeek..................k
k......acdddcccccccccPwwwweeeek................k
k......kccddcccccccccwPwwwwweeedk..............k
k.......adddeeccccccwwwwwwwwwweeek.............k
k.......ddddeeeeecccwwwwwwwwwwwweeek...........k
k.......kdddeeeeeeewwwwwwwwwwwwwwwkHk..........k
k........dddeeeeeeeewwwwwwwwwwwwwwwkkk.........k
k.......ddddeeeeeeeewwwwwwwwwwwwwwwckk.........k
k.......kdddeeeeeeeeewwwwwwwwwwwwwcck..........k
k........ddddeeeeeebbbbkkkkkkkkkkkkkk..........k
k........dddkkkbbbbbbbbbbbbbccckkkk............k
k........kkkk..abbbbbbbbbbbbbbbk...............k
k..............accebbbddddddbbbk...............k
k............rrocceeddddddddbbbbok.............k
k.........rrrrrroceeddddddddbbbboqook..........k
k.....rrrrrrrrrqqceewwwwwddddbboqqqqqook.......k
k..rrrrrrooqqqqqqoddwwwwwddddbbopppqqqqqook....k
k.rrrrrqqooqqqqqqqoddwwwwdddbboppppppppqqqqook.k
krrrqqqqqqoqqqqqqqqodwwwddkkkoppppppppppppqqqqok
krrqqqqqqqooqqqqqqqodwwwddk..opppppppppppppppqqk
kqqqqqqqqqqrrqqqqqqoddwwdkk.oppopppppppppppppppk
kqqqqppppqrHorqqqqqqodwddk.oppoopppppppppppppppk
kqpppppppqroorqqqqqqodwddk.oppoooppppppppppppppk
kpppppppppqrrrqqqqqqodddddoppooooppppppppppppppk
kkppppppppqqqoqqqqqqqodddopppoooooppppppppppppkk
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
"""


def _map(m):
    return [[CHARS.index(ch) for ch in r] for r in m.strip('\n').split('\n')]


def pixels_maro():
    return _map(MARO_MAP)


def image(palette=PALETTE, img=None):
    from PIL import Image
    cols = [(0, 0, 0)] + [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in palette]
    im = Image.new('RGB', (48, 48))
    im.putdata([cols[c] for r in (img or pixels()) for c in r])
    return im


# Elder Maro of the Varrin: Osk's build, fur gone white, a kelp-dyed shawl for the oilskin.
MARO = ['#181018', '#56506a',   # backdrop tint (r17)
        '#4a4850', '#76747c', '#a4a2a8', '#cecbcc', '#f0ece4', '#fcf8ec',
        '#1e3828', '#2e5a3e', '#4c8058', '#7aa87a', '#c88a2a', '#8a5a5a', '#fcf8ec']


# Hask's other two elders. Senn: sandy fur, a heavy chin ruff and the good
# blanket; Ash: charcoal fur, both ears up, a grey muzzle.
SENN = ['#181018', '#405a66',   # backdrop tint (r17)
        '#4a3420', '#7a5834', '#a6804e', '#c8a46c', '#e4c896', '#f4e8cc',
        '#4a1a1a', '#7c2c26', '#a84a34', '#d07a48', '#d89a30', '#9a6670', '#fcf4e0']
SENN_EDITS = [(34, 26, 'wwwwwk'), (35, 26, 'ewwwk'), (36, 27, 'ewk'), (2, 13, '.....'), (3, 13, '.....'),
              (4, 13, '.cddk'), (5, 13, 'cdbadk')]
ASH = ['#181018', '#4a6a6a',   # backdrop tint (r17)
       '#2a2420', '#443a34', '#605248', '#7e6c5e', '#a08c7a', '#cabca8',   # grizzled ash-brown: not Osk's grey
       '#2a1416', '#4a2224', '#6e3632', '#94523e', '#e0a020', '#8a5a64', '#f0ece4']   # oxblood coat: not Osk's brown or the slate



def shift_rows(img, rows, x0, dx):
    """Move each row's pixels from column x0 rightward by dx (negative: left),
    so a muzzle grows or shortens; uncovered columns take the background."""
    bg = CHARS.index('.')
    for y in rows:
        r = img[y][:]
        for x in range(x0, 47):
            sx = x - dx
            img[y][x] = r[sx] if 0 <= sx < 47 else bg
            if dx < 0 and sx >= 47:
                img[y][x] = bg
    return img


def pixels_edit(edits, base=None):
    img = base or pixels()
    for y, x, st in edits:
        for i, ch in enumerate(st):
            img[y][x + i] = CHARS.index(ch)
    return img


def pixels_senn():
    """Senn: heavy and short in the face: the muzzle 2 px shorter, a broad
    cheek ruff, ears cropped round, a white chin."""
    img = shift_rows(pixels(), range(23, 35), 28, -4)
    return pixels_edit(SENN_EDITS + [(23, 7, 'add'), (24, 6, 'addd'), (25, 6, 'addd'), (26, 6, 'adde'),
                                     (27, 5, 'adddd'), (28, 6, 'addd'), (29, 7, 'add'), (3, 35, '.'),
                                     (4, 34, '..'), (5, 34, 'ak')], img)


def pixels_ash():
    """Ash: lean, long narrow muzzle, tall ears (one notched), a scar through the near eye."""
    return _map(ASH_MAP)


if __name__ == '__main__':
    import os
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    jobs = [('osk', PALETTE, None), ('maro', MARO, pixels_maro()), ('senn', SENN, pixels_senn()),
            ('ash', ASH, pixels_ash())]
    jobs += [('osk_' + e, PALETTE, pixels_expr(e)) for e in OSK_EXPR]
    for key, pal, img in jobs:
        out = os.path.join(root, 'assets', 'portraits', key + '.png')
        image(pal, img).save(out)
        print('wrote', out)
