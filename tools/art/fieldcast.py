"""Field cast sprites (16x24), redrawn to the style guide (field cast r1).

About 2.4 heads: a 10-row head (rows 0-9), shoulders to belt on rows 10-15,
legs 16-22, the ground shadow on 22-23. Key light from the upper left: hair
and cloth carry their light on the left, the shade steps sit on the right and
under the chin, and the shadow falls 1 px to the right. A full 1 px ink
outline (style guide section 3: field actors).

Pixel letters (palette slots, same meaning as chars.SLOT so the pose frames
in emotes.py keep working):
  o ink  s skin  S skin shade  e eye  w white
  h hair  H hair shade  g hair light
  c cloth  C cloth shade  a accent  A accent shade
  p trousers  P trousers shade  b boots
Frames: 0-2 down (stand, step 1, step 2), 3-5 up, 6-8 left (the engine
mirrors left for right).

A character is a spec dict:
  hair    short long bun topknot spiky cap flatcap bald hood frosthood bicorne knit veil wimple
          shako crop mane swept capback
  body    adult broad slim child stooped
  lower   trousers dress robe coat tails
  extras  beard moustache apron shawl cane epaulettes buttons crossbelt ramrod
          xbelts satchel facings sash waistsash goggles specs collar tail-wolf
  head    human wolf
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas  # noqa: E402

SLOT = {'o': 1, 's': 2, 'S': 3, 'h': 4, 'H': 5, 'c': 6, 'C': 7, 'p': 8, 'P': 9,
        'e': 10, 'b': 11, 'w': 12, 'a': 13, 'A': 14, 'g': 15}

HEAD_ROWS = 10        # rows 0-9 are the head in every grown-up body frame
WAIST_ROW = 15        # the belt row; legs start on the next row
FEET_ROW = 22

DIRS = ('down', 'up', 'left')


def _rows(c, rows, x0, y0, keep=False):
    """Paint letter rows; '.' is skipped, 'x' erases."""
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '.':
                continue
            if ch == 'x':
                c.set(x0 + x, y0 + y, 0)
                continue
            if keep and c.get(x0 + x, y0 + y):
                continue
            c.set(x0 + x, y0 + y, SLOT[ch])


def _check(table):
    for k, v in table.items():
        rows = v if isinstance(v, list) else None
        if rows is None:
            continue
        for r in rows:
            assert len(r) == 16, (k, r, len(r))


# ---------------------------------------------------------------------------
# Heads (bald; hair overlays on top). Face 8 px wide inside the ink.
# ---------------------------------------------------------------------------
HEAD = {
    'down': [
        "................",
        ".....oooooo.....",
        "....osssssso....",
        "...osssssssso...",
        "...osssssssso...",
        "...osesssseso...",
        "...osesssseso...",
        "...osssssssso...",
        "....osssssso....",
        ".....oooooo.....",
    ],
    'up': [
        "................",
        ".....oooooo.....",
        "....osssssso....",
        "...osssssssso...",
        "...osssssssso...",
        "...osssssssso...",
        "...osssssssso...",
        "...osssssssso...",
        "....osssssso....",
        ".....oooooo.....",
    ],
    'left': [
        "................",
        ".....ooooo......",
        "....osssssoo....",
        "...ossssssssoo..",
        "...osssssssssoo.",
        "..osssssssssso..",
        "..osesssssssso..",
        "..osessssssso...",
        "...osssssssoo...",
        "....oooooooo....",
    ],
}

def M(half):
    """A symmetric row from its left half (8 chars)."""
    assert len(half) == 8, half
    return half + half[::-1]


def MR(*halves):
    return [M(h) for h in halves]


# The left (profile) head: nose bump at x2, one eye at x5.
HEAD['left'] = [
    "................",
    ".....oooooo.....",
    "....osssssso....",
    "...osssssssso...",
    "...osssssssso...",
    "...osesssssso...",
    "..ossesssssso...",
    "...osssssssso...",
    "....osssssso....",
    ".....oooooo.....",
]

# ---------------------------------------------------------------------------
# Hair. Flat letters: the lighting pass (light()) adds the light and shade
# steps. Fringes stop at row 4 so the eyes (rows 5-6) always show.
# ---------------------------------------------------------------------------
_CROWN = ("......oo", "....oohh", "...ohhhh", "..ohhhhh")
_BACK = ("..ohhhhh", "..ohhhhh", "..ohhhhh", "..ohhhhh", "...ohhhh", "....ohhh")
HAIR = {}
HAIR['short'] = {
    'down': MR(*_CROWN, "..ohhhsh", "..oh....") ,
    'up': MR(*_CROWN, *_BACK[:4], "...ohhhh", "....oooo"),
    'left': [
        "......oooo......",
        "....oohhhhoo....",
        "...ohhhhhhhho...",
        "..ohhhhhhhhhho..",
        "...ohshhhhhhho..",
        "...o...hhhhhho..",
        "........hhhhho..",
        ".........hhho...",
        "..........oo....",
    ],
}
HAIR['crop'] = {
    'down': MR(*_CROWN[:3], "...ohhhh", "...o...."),
    'up': MR(*_CROWN[:3], "...ohhhh", "...ohhhh", "...ohhhh", "...ohhhh", "....oooo"),
    'left': [
        "......oooo......",
        "....oohhhhoo....",
        "...ohhhhhhhho...",
        "...ohhhhhhhho...",
        "...os...hhhho...",
        ".........hhho...",
        "..........oo....",
    ],
}
HAIR['long'] = {
    'down': MR(*_CROWN, "..ohhhsh", "..oh....", "..oh....", "..ohh...", "..ohho..",
               "..ohho..", "..ohho..", "..ohho..", "...oo..."),
    'up': MR(*_CROWN, *_BACK[:4], "..ohhhhh", "..ohhhhh", "..ohhhhh", "...ohhhh", "....oooo"),
    'left': [
        "......oooo......",
        "....oohhhhoo....",
        "...ohhhhhhhho...",
        "..ohhhhhhhhhho..",
        "...ohshhhhhhho..",
        "...o...hhhhhho..",
        ".......ohhhhho..",
        ".......ohhhhho..",
        ".......ohhhhho..",
        ".......ohhhhho..",
        "........ohhhho..",
        "........ohhho...",
        ".........ooo....",
    ],
}
HAIR['mane'] = HAIR['long']
HAIR['bun'] = {
    'down': MR("......oo", ".....ohh", "....oohh", "...ohhhh", "..ohhhhh", "..ohhhsh", "..oh...."),
    'up': MR("......oo", ".....ohh", "....oohh", "...ohhhh", "..ohhhhh", *_BACK[:4], "...ohhhh",
             "....oooo"),
    'left': [
        "...........oo...",
        "......ooooohho..",
        "....oohhhhohho..",
        "...ohhhhhhhoo...",
        "..ohhhhhhhhhho..",
        "...ohshhhhhhho..",
        "...o...hhhhhho..",
        "........hhhhho..",
        ".........hhho...",
        "..........oo....",
    ],
}
HAIR['topknot'] = {
    'down': MR(".......o", "......oh", "....oooh", "...ohhhh", "..ohhhhh", "..ohhhhh", "..oh...."),
    'up': MR(".......o", "......oh", "....oooh", "...ohhhh", "..ohhhhh", *_BACK[:4], "...ohhhh",
             "....oooo"),
    'left': [
        "..........oo....",
        ".........ohho...",
        "......oooohho...",
        "....oohhhhoo....",
        "...ohhhhhhhho...",
        "..ohhhhhhhhhho..",
        "...ohshhhhhhho..",
        "...o...hhhhhho..",
        "........hhhhho..",
        ".........ooo....",
    ],
}
HAIR['spiky'] = {
    'down': MR("...o..o.", "..ohooho", "..ohhhhh", ".ohhhhhh", "..ohhhhh", "..ohhsho", "...o...."),
    'up': MR("...o..o.", "..ohooho", "..ohhhhh", ".ohhhhhh", "..ohhhhh", "..ohhhhh", "..ohhhhh",
             "...ohhhh", "....oooo"),
    'left': [
        "....o..o.o......",
        "...ohoohohoo....",
        "...ohhhhhhhhoo..",
        "..ohhhhhhhhhhho.",
        ".ohhhhhhhhhhho..",
        "...ohshhhhhhhoo.",
        "...o...hhhhhho..",
        "........hhhhho..",
        ".........ooo....",
    ],
}
HAIR['swept'] = {   # Pell (portrait r9): windswept, lifted off the brow and swept to his left
    'down': [
        "......oooooo....",
        "....oohhhhhhoo..",
        "...ohhhhhhhhhhho",
        "..ohhhhhhhhhhhho",
        "..ohh......hhho.",
        "..oh........ho..",
    ],
    'up': MR("......oo", "....oohh", "...ohhhh", "..ohhhhh", "..ohhhhh", "..ohhhhh", "..ohhhhh",
             "...ohhhh", "....oooo"),
    'left': [
        "......oooo......",
        "....oohhhhooo...",
        "...ohhhhhhhhhoo.",
        "...o..hhhhhhhhho",
        "........hhhhhho.",
        ".........hhhho..",
        ".........hhho...",
        "..........oo....",
    ],
}
HAIR['bald'] = {
    'down': ["", "", "......gs"],
    'up': MR("........", "........", "........", "........", "........", "..ohh...", "..ohhh.."),
    'left': [
        "................",
        "................",
        ".....gs.........",
        "................",
        "................",
        ".........hhho...",
        ".........hhho...",
    ],
}
HAIR['bald']['down'] = ["................", "................", "......gs........"]
# caps: crown in the trousers colours (p), band in the accent (a)
HAIR['cap'] = {
    'down': MR("......oo", "....oopp", "...opppp", "...opppp", "..oaaaaa", "..oh...."),
    'up': MR("......oo", "....oopp", "...opppp", "...opppp", "..oaaaaa", "..ohhhhh", "...ohhhh",
             "....oooo"),
    'left': [
        "......oooo......",
        "....oopppppo....",
        "...opppppppppo..",
        "...opppppppppo..",
        ".oaaaaaaaaaaao..",
        "...o....hhhho...",
        ".........hho....",
        "..........o.....",
    ],
}
# Fenwick's flat proctor's cap: the officer's cap with a dark brim, not a gold band (sprite review r4 P2-6)
HAIR['flatcap'] = {k: [row.replace('a', 'P') for row in v] for k, v in HAIR['cap'].items()}
HAIR['capback'] = {   # Ambry's black bowler with its red band (portrait r9; sprite review r3 P2-10: the old gold
    # accent band read as a headband), the brim over his grey hair
    'down': MR("......oo", "....oopp", "...opppp", "..occccc", ".opppppp", "..oh...."),
    'up': MR("......oo", "....oopp", "...opppp", "..occccc", ".opppppp", "..ohhhhh", "...ohhhh",
             "....oooo"),
    'left': [
        ".......oooo.....",
        ".....oopppppo...",
        "....oppppppppo..",
        "...occcccccccco.",
        "..opppppppppppo.",
        "........hhhho...",
        ".........hho....",
        "..........o.....",
    ],
}
HAIR['knit'] = {   # a knit fisher's cap with a rolled brim (accent colours)
    'down': MR("......oo", "....ooaa", "...oaaaa", "...oaaaa", "..oAaAaA", "..ohhhhh", "..oh...."),
    'up': MR("......oo", "....ooaa", "...oaaaa", "...oaaaa", "..oAaAaA", "..ohhhhh", "..ohhhhh",
             "...ohhhh", "....oooo"),
    'left': [
        "......oooo......",
        "....ooaaaaoo....",
        "...oaaaaaaaao...",
        "...oaaaaaaaaao..",
        "..oAaAaAaAaAao..",
        "...ohshhhhhhho..",
        "...o...hhhhhho..",
        ".........hhho...",
        "..........oo....",
    ],
}
HAIR['shako'] = {   # a marine's tall black shako (accent), brass plate (white)
    'down': MR("....oooo", "....oaaa", "....oaaw", "....oaaa", "...oAAAA", "..oh...."),
    'up': MR("....oooo", "....oaaa", "....oaaa", "....oaaa", "...oAAAA", "..ohhhhh", "...ohhhh",
             "....oooo"),
    'left': [
        "....oooooo......",
        "....oaaaaaao....",
        "....owaaaaao....",
        "....oaaaaaao....",
        "..oAAAAAAAAAo...",
        "...o....hhhho...",
        ".........hho....",
        "..........o.....",
    ],
}
HAIR['bicorne'] = {   # the admiral's black felt bicorne (trousers), gold piping (accent)
    'down': MR("........", ".oo.....", ".opooooo", ".opppppp", "..oaaaaa", "..ohh...", "..oh...."),
    'up': MR("........", ".oo.....", ".opooooo", ".opppppp", "..oaaaaa", "..ohhhhh", "..ohhhhh",
             "...ohhhh", "....oooo"),
    'left': [
        ".......oo.......",
        ".....oopPoo.....",
        "....opppppPo....",
        "...opwppppppo...",
        "..oaaaaaaaaaao..",
        "...ohshhhhhho...",
        "...o...hhhhho...",
        ".........hhho...",
        "..........oo....",
    ],
}
HAIR['hood'] = {   # a hood in the cloth colours framing the face
    'down': MR(".....ooo", "....oocc", "...occcc", "..occccc", "..occsss", "..oco...", "..oco...",
               "..oco...", "..occo..", "..occo..", "..occo..", "...ooo.."),
    'up': MR(".....ooo", "....oocc", "...occcc", "..occccc", "..occccc", "..occccc", "..occccc",
             "..occccc", "..occccc", "..occccc", "..occccc", "...ooooo"),
    'left': [
        "......oooooo....",
        "....ooccccccoo..",
        "...occcccccccco.",
        "..occcccccccccco",
        "...ocssccccccco.",
        "...o.ssocccccco.",
        "...o...occccco..",
        ".......occcccco.",
        ".......occcccco.",
        ".......occcccco.",
        "........occccco.",
        ".........ooooo..",
    ],
}
# the Hoarfrost: the hood in the frost-light hair ramp over a darker coat (sprite review r3 P1-2)
HAIR['frosthood'] = {k: [row.replace('c', 'h') for row in v] for k, v in HAIR['hood'].items()}
HAIR['veil'] = {   # a white veil (the hair slots) with a coloured band at the brow (accent)
    'down': MR(".....ooo", "....oohh", "...ohhhh", "..ohaaaa", "..oho...", "..oho...", "..oho...",
               "..ohho..", "..ohho..", "..ohhho.", "..ohhho.", "...ooo.."),
    'up': MR(".....ooo", "....oohh", "...ohhhh", "..ohhhhh", "..ohhhhh", "..ohhhhh", "..ohhhhh",
             "..ohhhhh", "..ohhhhh", "..ohhhhh", "..ohhhhh", "...ooooo"),
    'left': [
        "......oooooo....",
        "....oohhhhhhoo..",
        "...ohhhhhhhhhho.",
        "..oaaaaahhhhhhho",
        "...o.ssohhhhhho.",
        "...o...ohhhhhho.",
        ".......ohhhhhho.",
        ".......ohhhhhho.",
        ".......ohhhhhho.",
        "........ohhhhho.",
        "........ohhhhho.",
        ".........ooooo..",
    ],
}
HAIR['wimple'] = {   # the abbess: a white wimple round the face under a grey hood
    'down': MR(".....ooo", "....oocc", "...occcc", "..occwww", "..ocwsss", "..ocw...", "..ocw...",
               "..ocww..", "..occwww", "..occcow", "..occo..", "...ooo.."),
    'up': HAIR['hood']['up'],
    'left': [
        "......oooooo....",
        "....ooccccccoo..",
        "...occcccccccco.",
        "..owwwwccccccco.",
        "..owsswccccccco.",
        "...o.ssowcccco..",
        "...o...owcccco..",
        ".....wwwwccccco.",
        "......owwwcccco.",
        "........occccco.",
        "........occccco.",
        ".........ooooo..",
    ],
}
_check({f'{k}.{d}': v[d] for k, v in HAIR.items() for d in DIRS})
_check({f'head.{d}': v for d, v in HEAD.items()})


# ---------------------------------------------------------------------------
# Torsos (rows 10-15) and lower bodies (rows 16-22). Arms at x2-3 / x12-13.
# ---------------------------------------------------------------------------
TORSO = {
    'down': MR("....occa", "...occcc", "..occccc", "..ocoCcc", "..ocoCcc", "..osoaaa"),
    'up': MR("....occc", "...occcc", "..occccc", "..ocoCcc", "..ocoCcc", "..osoaaa"),
    'left': [
        ".....occcco.....",
        "....occcccco....",
        "....occcccco....",
        "....occCcccco...",
        "....ossCccco....",
        "....oaaaaaao....",
    ],
}
TORSO_WALK = {   # arms swinging: left arm forward (lower hand), right arm back
    'down': [
        "....occaacco....",
        "...occccccccco..",
        "..occcccccccco..",
        "..ocoCccccCoco..",
        "..ocoCccccCoso..",
        "..osoaaaaaaoo...",
    ],
    'up': [
        "....occccccc....",
        "..occcccccccco..",
        "..occcccccccco..",
        "..ocoCccccCoco..",
        "..osoCccccCoco..",
        "...ooaaaaaaoso..",
    ],
    'left': [
        ".....occcco.....",
        "....occcccco....",
        "...occcccccco...",
        "...ocCCcccccco..",
        "...ossoCccccso..",
        "....ooaaaaaao...",
    ],
}
TORSO_WALK['up'][0] = M("....occc")

# legs rows 16-22 (7 rows); row 22 = soles
_LEGS_D = MR("....oppp", "....oppo", "....oppo", "....oppo", "....oppo", "...obbbo", "...oooo.")


def _lift(rows, side):
    """A walk step facing the camera: one leg (side 0 = left x<8) lifts 1 px."""
    out = [list(r) for r in rows]
    xs = range(0, 8) if side == 0 else range(8, 16)
    for y in range(1, len(rows) - 1):
        for x in xs:
            out[y][x] = rows[y + 1][x]
    for x in xs:
        out[-1][x] = '.'
    return [''.join(r) for r in out]


LEGS = {
    ('down', 0): _LEGS_D,
    ('down', 1): _lift(_LEGS_D, 1),
    ('down', 2): _lift(_LEGS_D, 0),
    ('left', 0): [
        ".....opppo......",
        ".....opppo......",
        ".....opppo......",
        ".....opppo......",
        ".....opppo......",
        "....obbbbo......",
        "....oooooo......",
    ],
    ('left', 1): [
        ".....oppppo.....",
        "....opppoppo....",
        "....oppo.oppo...",
        "...oppo..oppo...",
        "...oppo...oppo..",
        "..obbbo..obbbo..",
        "..ooooo..ooooo..",
    ],
    ('left', 2): [
        ".....opppo......",
        ".....opppo......",
        ".....opppo......",
        ".....oppo.......",
        ".....oppo.......",
        "....obbbo.......",
        "....ooooo.......",
    ],
}
LEGS[('up', 0)] = LEGS[('down', 0)]
LEGS[('up', 1)] = LEGS[('down', 2)]
LEGS[('up', 2)] = LEGS[('down', 1)]

# skirts to the ankle (dress: cloth; robe: cloth, the same but straighter)
DRESS = {
    'down': MR("...occcc", "...occcc", "...occcc", "..occccc", "..occccc", "..oooooo", "...obbo."),
    'left': [
        "....occccco.....",
        "....occccco.....",
        "...occcccco.....",
        "...occccccco....",
        "...occcccccco...",
        "...oooooooooo...",
        "....obbo.obbo...",
    ],
}
# coat skirts to the knee over trousers (rows 16-19), legs below
COAT = {
    'down': MR("...occcc", "...occcc", "...occcc", "..oooooo"),
    'left': [
        "....occcccco....",
        "....occccccco...",
        "...occcccccco...",
        "...ooooooooo....",
    ],
}
_check({f'torso.{d}': v for d, v in TORSO.items()})
_check({f'walk.{d}': v for d, v in TORSO_WALK.items()})
_check({f'legs.{k}': v for k, v in LEGS.items()})
_check({f'dress.{k}': v for k, v in DRESS.items()})
_check({f'coat.{k}': v for k, v in COAT.items()})


# ---------------------------------------------------------------------------
# Palettes: hue-shifted ramps (style guide section 2)
# ---------------------------------------------------------------------------
def _hsv(c):
    import colorsys
    r, g, b = c
    return colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)


def _rgb(h, s, v):
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0, min(1, s)), max(0, min(1, v)))
    return (int(round(r * 255)) & 0xF8, int(round(g * 255)) & 0xF8, int(round(b * 255)) & 0xF8)


def _toward(h, target, amt):
    d = ((target - h + 0.5) % 1.0) - 0.5
    return h + d * amt


def shade(c, depth=0.30):
    """A shadow step: darker, hue toward blue-violet, a little more saturated."""
    h, s, v = _hsv(c)
    if s < 0.08:                      # greys and whites shade toward cool slate
        h = 0.66
        s = s + 0.10
    return _rgb(_toward(h, 0.70, 0.18 * depth / 0.30), s + 0.10 * depth / 0.30, v * (1 - depth))


def light(c, amt=0.30):
    """A light step: lighter, hue toward warm yellow, less saturated."""
    h, s, v = _hsv(c)
    return _rgb(_toward(h, 0.14, 0.25 * amt / 0.30), s * (1 - 0.45 * amt / 0.30), v + (1 - v) * amt * 1.6)


def palette(skin, hair, clothes, pants, accent, boots='#3a2a20', eyes='#20203a',
            outline='#181018', white='#f8f8f0', skin_d=None, hair_d=None, hair_l=None,
            clothes_d=None, pants_d=None, accent_d=None):
    """16 colours from base colours; shade/light steps are hue-shifted unless
    given (the heroes take theirs from the battle party ramps)."""
    from pixel import hexcol
    H = lambda v: hexcol(v) if isinstance(v, str) else tuple(v)   # noqa: E731
    pal = [(0, 0, 0)] * 16
    pal[1] = H(outline)
    pal[2] = H(skin)
    pal[3] = H(skin_d) if skin_d else shade(H(skin), 0.22)
    pal[4] = H(hair)
    pal[5] = H(hair_d) if hair_d else shade(H(hair), 0.30)
    pal[15] = H(hair_l) if hair_l else light(H(hair), 0.30)
    pal[6] = H(clothes)
    pal[7] = H(clothes_d) if clothes_d else shade(H(clothes), 0.30)
    pal[8] = H(pants)
    pal[9] = H(pants_d) if pants_d else shade(H(pants), 0.30)
    pal[10] = H(eyes)
    pal[11] = H(boots)
    pal[12] = H(white)
    pal[13] = H(accent)
    pal[14] = H(accent_d) if accent_d else shade(H(accent), 0.30)
    return pal


# ---------------------------------------------------------------------------
# The body
# ---------------------------------------------------------------------------
def _widen(rows):
    """Broad build: push the right half 1 px out (16 px frame)."""
    out = []
    for s in rows:
        l, r = s[:8], s[8:]
        out.append(l[1:] + l[-1] + r[0] + r[:-1])
    return out


def _shadow(c, cx=8, w=5, y=23):
    """Dithered oval of ink under the feet, 1 px right of centre (light from
    the upper left)."""
    o = SLOT['o']
    for x in range(cx - w + 1, cx + w + 1):
        if 0 <= x < 16 and c.px[y][x] == 0 and (x + y) % 2 == 0:
            c.px[y][x] = o
    for x in range(cx - w + 3, cx + w - 1):
        if 0 <= x < 16 and c.px[y - 1][x] == 0 and (x + y) % 2 == 1:
            c.px[y - 1][x] = o


def _mouth(c, d, hy, dx=0, kind='plain'):
    S = SLOT['S']
    if d == 'down':
        c.set(7 + dx, hy + 8, S)
        if kind == 'wide':
            c.set(8 + dx, hy + 8, S)
    elif d == 'left':
        c.set(3 + dx, hy + 8, S)


def _pt(c, pts, ch, only=None):
    v = SLOT[ch]
    for (x, y) in pts:
        if only is None or c.get(x, y) in only:
            c.set(x, y, v)


CLOTHY = None


def _cloth_slots():
    return {SLOT['c'], SLOT['C']}


def make_frame(d, step, spec, _finish=True):
    """One 16x24 frame. d = down, up, left or right. 'right' is the profile
    drawn facing left, mirrored, and only then lit, so its light still comes
    from the upper left (the engine used to H-flip the left frames)."""
    if d == 'right':
        c = make_frame('left', step, spec, _finish=False)
        c.px = [row[::-1] for row in c.px]
        unshade = {v: k for k, v in _BASE_SHADE.items()}       # the drawn folds sat on the old side
        unshade[SLOT['g']] = SLOT['h']
        if 'waistsash' in spec.get('extras', ()):              # the sash is its own colour, not a shade
            unshade.pop(SLOT['A'], None)
        c.px = [[unshade.get(v, v) for v in row] for row in c.px]
        lightpass(c, 'right')
        _shadow(c, w=4 if spec.get('body') == 'child' else 5)
        return c
    body = spec.get('body', 'adult')
    hair = spec.get('hair', 'short')
    lower = spec.get('lower', 'trousers')
    extras = set(spec.get('extras', ()))
    wolf = spec.get('head') == 'wolf'
    c = Canvas(16, 24)
    hy, ty, ly = 0, 10, 16
    hdx = 0
    torso = (TORSO_WALK if step else TORSO)[d]
    legs = LEGS[(d, step)]
    if body == 'child':
        hy, ty, ly = 5, 14, 18
        torso = [torso[i] for i in (0, 2, 4, 5)]
        legs = [legs[i] for i in (0, 2, 5, 6)] + []
    elif body == 'broad':
        torso = _widen(torso)
        if d != 'left':
            legs = _widen(legs)
    elif body == 'stooped':
        hy = 2
        hdx = -2 if d == 'left' else 0
    dd = 'down' if d == 'up' else d

    # the tail sits behind the body (down/left)
    if 'tail-wolf' in extras and d != 'up':
        c.blit(wolf_tail(d, step), 0, 0)

    def draw_head(cv):
        if wolf:
            cv.blit(wolf_head(d), hdx, hy)
            return
        _rows(cv, HEAD[d], hdx, hy)
        if d != 'up':
            _mouth(cv, d, hy, hdx, spec.get('mouth', 'plain'))
        if 'beard' in extras:
            _beard(cv, d, hy, hdx, full=True)
        elif 'moustache' in extras:
            _beard(cv, d, hy, hdx, full=False)
        _rows(cv, HAIR[hair][d], hdx, hy)
        if 'goggles' in extras:
            _goggles(cv, d, hy, hdx)
        if 'specs' in extras and d != 'up':
            _specs(cv, d, hy, hdx)

    stooped = body == 'stooped'
    if not stooped:
        draw_head(c)
    _rows(c, torso, 0, ty)
    if stooped:
        _hunch(c, d, ty)

    # lower body
    if lower in ('dress', 'robe'):
        rows = DRESS[dd]
        if body == 'broad':
            rows = _widen(rows)
        if body == 'child':
            rows = [rows[i] for i in (0, 4, 6)]
        _rows(c, rows, 0, ly)
        if step:
            _hem_step(c, ly + len(rows) - 5, dd, step)
    elif lower in ('coat', 'tails'):
        _rows(c, legs, 0, ly)
        rows = COAT[dd]
        if body == 'broad':
            rows = _widen(rows)
        if lower == 'tails' and d == 'down':     # open coat: trousers show between the skirts
            rows = [r[:6] + 'o..o' + r[10:] for r in rows]
        _rows(c, rows, 0, ly)
        if step and d != 'left':
            _coat_swing(c, ly, step)
    else:
        _rows(c, legs, 0, ly)

    _costume(c, d, step, spec, extras, ty, ly)
    if stooped:
        hc = Canvas(16, 24)
        draw_head(hc)
        c.blit(hc, 0, 0)
    if 'tail-wolf' in extras and d == 'up':
        c.blit(wolf_tail(d, step), 0, 0)
    if 'cane' in extras:
        x = {'down': 13, 'up': 2, 'left': 2}[d]
        for y in range(ty + 2, 23):
            c.set(x, y, SLOT['b'])
        c.set(x, ty + 1, SLOT['o'])
        c.set(x + (1 if d == 'down' else -1), ty + 2, SLOT['b'])
    if not _finish:
        return c
    lightpass(c, d)
    _shadow(c, w=4 if body == 'child' else 5)
    return c


_BASE_SHADE = {SLOT['s']: SLOT['S'], SLOT['h']: SLOT['H'], SLOT['c']: SLOT['C'],
               SLOT['p']: SLOT['P'], SLOT['a']: SLOT['A']}


def lightpass(c, d, y0=0, y1=24):
    """One light from the upper left: a base colour becomes its shade step on
    the right rim of a form (the pixel right of it is ink or empty) and on its
    lower-right underside; hair gets its light step along the upper-left of
    the crown. Pixels already drawn as shade or light are left alone."""
    o = SLOT['o']
    px = c.px
    src = [r[:] for r in px]

    def dark(x, y):
        return not (0 <= x < 16 and 0 <= y < 24) or src[y][x] in (0, o)
    for y in range(y0, y1):
        for x in range(16):
            v = src[y][x]
            if v not in _BASE_SHADE:
                continue
            if (dark(x + 1, y) and (not dark(x - 1, y) or x >= 8)) or (dark(x, y + 1) and x >= 8) or \
                    (x >= 10 and v != SLOT['s'] and dark(x + 2, y) and not dark(x + 1, y)):
                px[y][x] = _BASE_SHADE[v]
            elif v == SLOT['h'] and y < 6 and x <= (9 if d == 'left' else 8) and \
                    (dark(x, y - 1) or dark(x - 1, y)) and not dark(x + 1, y):
                px[y][x] = SLOT['g']


def _beard(c, d, hy, dx, full):
    o, h, H = SLOT['o'], SLOT['h'], SLOT['H']
    if d == 'down':
        if full:
            for (x0, y, txt) in ((4, 6, "h......H"), (4, 7, "hh.....H"), (3, 8, "ohhhSSHHo"),
                                 (4, 9, "ohhhHHo"), (5, 10, "oHHo")):
                for i, ch in enumerate(txt):
                    if ch != '.':
                        c.set(x0 + i + dx, hy + y, SLOT[ch])
        else:
            for x in (5, 6, 9, 10):
                c.set(x + dx, hy + 8, h if x < 8 else H)
            c.set(7 + dx, hy + 8, SLOT['S']); c.set(8 + dx, hy + 8, SLOT['S'])
    elif d == 'left' and full:
        for (x0, y, txt) in ((2, 7, "ohhh"), (2, 8, "ohhhH"), (3, 9, "ohHH"), (4, 10, "oo")):
            for i, ch in enumerate(txt):
                c.set(x0 + i + dx, hy + y, SLOT[ch])
        c.set(4 + dx, hy + 6, h)
    elif d == 'left':
        c.set(3 + dx, hy + 7, h); c.set(4 + dx, hy + 7, H)


def _specs(c, d, hy, dx):
    """Spectacles: pale rims either side of each eye and a bridge (accent colour; sprite review r4 P2-6,
    Fenwick's portrait wears them)."""
    a = SLOT['a']
    y = hy + 6
    if d == 'down':
        for x in (4, 6, 7, 8, 9, 11):
            c.set(x + dx, y, a)
    else:
        for x in (3, 6):
            c.set(x + dx, y, a)
        c.set(7 + dx, y, a)


def _goggles(c, d, hy, dx):
    """A diver's mask pushed up on the forehead: two pale lenses on a strap."""
    w, b, o = SLOT['w'], SLOT['b'], SLOT['o']
    y = hy + 4
    if d == 'down':
        for x in range(3, 13):
            c.set(x + dx, y, b)
        for x in (5, 9):
            c.set(x + dx, y, w); c.set(x + 1 + dx, y, w)
        c.set(7 + dx, y, o); c.set(8 + dx, y, o)
    elif d == 'up':
        for x in range(3, 13):
            c.set(x + dx, y, b)
    else:
        for x in range(4, 13):
            c.set(x + dx, y, b)
        c.set(3 + dx, y, w); c.set(4 + dx, y, w); c.set(5 + dx, y, o)


def _hunch(c, d, ty):
    """Raised, rounded shoulders: the head sinks into them (stooped bodies)."""
    cl, cd, o = SLOT['c'], SLOT['C'], SLOT['o']
    if d == 'left':
        for (x, y) in ((10, ty - 1), (11, ty - 1), (11, ty), (12, ty), (12, ty + 1)):
            c.set(x, y, cd)
        for (x, y) in ((10, ty - 2), (11, ty - 2), (12, ty - 1), (13, ty), (13, ty + 1), (13, ty + 2)):
            c.set(x, y, o)
    else:
        for x in range(4, 12):
            c.set(x, ty - 1, cl if x < 9 else cd)
        for x in range(4, 12):
            c.set(x, ty - 2, o)
        c.set(3, ty - 1, o); c.set(12, ty - 1, o)


def _coat_swing(c, ly, step):
    """Coat hem shifts toward the planted foot on walk frames."""
    dx = -1 if step == 1 else 1
    y = ly + 3
    row = c.px[y][:]
    c.px[y] = [0] * 16
    for x in range(16):
        if row[x] and 0 <= x + dx < 16:
            c.px[y][x + dx] = row[x]
    # fill behind with legs from below untouched


def _hem_step(c, ly, d, step):
    """Long skirts walk: facing the camera the hem leans toward the planted
    foot and the other foot lifts under the hem; in profile step 1 strides
    (feet apart, hem flared), step 2 passes (feet together)."""
    o, b = SLOT['o'], SLOT['b']
    px = c.px
    if d == 'down':
        dx = -1 if step == 1 else 1
        for y in (ly + 3, ly + 4):
            row = px[y][:]
            px[y] = [0] * 16
            for x in range(16):
                if row[x] and 0 <= x + dx < 16:
                    px[y][x + dx] = row[x]
        feet = px[ly + 5][:]
        keep = range(0, 8) if step == 1 else range(8, 16)
        px[ly + 5] = [feet[x] if x in keep else 0 for x in range(16)]
    else:
        if step == 1:
            for y in (ly + 3, ly + 4):
                row = px[y][:]
                xs = [x for x in range(16) if row[x]]
                if not xs:
                    continue
                mid = (xs[0] + xs[-1]) // 2
                px[y] = [0] * 16
                for x in xs:
                    nx = x - 1 if x <= mid else x + 1
                    if 0 <= nx < 16:
                        px[y][nx] = row[x]
                for x in range(xs[0], xs[-1] + 1):
                    if px[y][x] == 0:
                        px[y][x] = row[mid] or o
            px[ly + 5] = [0] * 16
            for x, v in zip(range(2, 6), (o, b, b, o)):
                px[ly + 5][x] = v
            for x, v in zip(range(10, 14), (o, b, b, o)):
                px[ly + 5][x] = v
        else:
            px[ly + 5] = [0] * 16
            for x, v in zip(range(5, 11), (o, b, b, b, b, o)):
                px[ly + 5][x] = v


def _costume(c, d, step, spec, extras, ty, ly):
    """Costume pieces over the torso (ty = shoulder row) and legs (ly)."""
    cs = _cloth_slots()
    if 'shawl' in extras:
        # sprite review r7 (Rhee's portrait shawl is the big orange shape; the field one read as a thin collar):
        # the shawl covers the shoulders and the chest, a point at the front
        sh = {'down': [(3, 0, "oaaaaaaAAo"), (2, 1, "oaaaaaaaAAAo"), (2, 2, "oAaaaaaaaAAo"),
                       (3, 3, "oAaaaaaAAo"), (5, 4, "oAAAAo"), (6, 5, "oAAo")],
              'up': [(3, 0, "oaaaaaaAAo"), (2, 1, "oaaaaaaaAAAo"), (2, 2, "oaaaaaaaaAAo"),
                     (3, 3, "oAaaaaaAAo"), (5, 4, "oAAAAo")],
              'left': [(4, 0, "oaaaaAo"), (3, 1, "oaaaaaAAo"), (3, 2, "oAaaaaAAo"), (4, 3, "oAaaAAo"),
                       (5, 4, "oAAo")]}[d]
        for (x0, y, txt) in sh:
            for i, ch in enumerate(txt):
                if ch != '.':
                    c.set(x0 + i, ty + y, SLOT[ch])
    if 'collar' in extras and d != 'up':          # a white collar / bands
        if d == 'down':
            _pt(c, ((6, ty), (9, ty), (7, ty + 1), (8, ty + 1)), 'w')
        else:
            _pt(c, ((6, ty), (5, ty + 1)), 'w')
    if 'epaulettes' in extras:
        ep = {'down': ((2, ty + 1), (3, ty + 1), (12, ty + 1), (13, ty + 1)),
              'up': ((2, ty + 1), (3, ty + 1), (12, ty + 1), (13, ty + 1)),
              'left': ((6, ty + 1), (7, ty + 1))}[d]
        _pt(c, ep, 'a')
        if d != 'left' and 'waistsash' not in extras:   # (a waist sash takes the accent shade slot)
            _pt(c, ((2, ty + 2), (13, ty + 2)), 'A', only=cs)
    if 'buttons' in extras and d != 'up':
        x = 7 if d == 'down' else 5
        _pt(c, ((x, ty + 2), (x, ty + 4)), 'a')
    if 'facings' in extras and d != 'up':          # white lapels down the coat front
        if d == 'down':
            _pt(c, ((5, ty + 1), (6, ty + 2), (10, ty + 1), (9, ty + 2)), 'w', only=cs)
        else:
            _pt(c, ((5, ty + 1), (5, ty + 2), (5, ty + 3)), 'w', only=cs)
    if 'crossbelt' in extras:                      # one white belt, left shoulder to right hip
        pts = {'down': ((4, ty + 1), (5, ty + 2), (6, ty + 3), (7, ty + 4), (8, ty + 4)),
               'up': ((11, ty + 1), (10, ty + 2), (9, ty + 3), (8, ty + 4), (7, ty + 4)),
               'left': ((6, ty + 1), (7, ty + 2), (8, ty + 3), (8, ty + 4))}[d]
        _pt(c, pts, 'w', only=cs | {SLOT['s']})
    if 'xbelts' in extras:                         # marines: white belts in an X
        if d == 'left':
            pts = ((6, ty + 1), (7, ty + 2), (7, ty + 3), (8, ty + 4))
        else:
            pts = ((4, ty + 1), (5, ty + 2), (6, ty + 3), (9, ty + 3), (10, ty + 2), (11, ty + 1),
                   (7, ty + 4), (8, ty + 4))
        _pt(c, pts, 'w', only=cs)
    if 'waistsash' in extras:                      # a sash round the waist in the accent shade slot, knotted at the
        # back hip with a short tail (Tamsin's crimson sash, battle party r8)
        y = WAIST_ROW
        for x in range(16):
            if c.get(x, y) in cs or c.get(x, y) in (SLOT['a'], SLOT['A']):
                c.set(x, y, SLOT['A'])
        knot = {'down': None, 'up': (11, ((11, y + 1), (12, y + 2))), 'left': (10, ((11, y + 1), (11, y + 2)))}[d]
        if knot:
            for (x, yy) in knot[1]:
                c.set(x, yy, SLOT['A'])
                for xx in (x - 1, x + 1):
                    if not c.get(xx, yy):
                        c.set(xx, yy, SLOT['o'])
            if not c.get(knot[1][-1][0], y + 3):
                c.set(knot[1][-1][0], y + 3, SLOT['o'])
    if 'sash' in extras and d != 'up':             # a gold sash shoulder to hip
        pts = {'down': ((10, ty + 1), (9, ty + 2), (8, ty + 3), (7, ty + 4)),
               'left': ((8, ty + 1), (8, ty + 2), (7, ty + 3), (7, ty + 4))}[d]
        # two pixels wide (the shade under the lit edge): a 1 px diagonal between epaulettes and the belt
        # read as a 'Z' glyph (field cast r5)
        _pt(c, tuple((x + 1, y) for x, y in pts), 'A', only=cs)
        _pt(c, pts, 'a', only=cs)
    if 'satchel' in extras:                        # a strap and a bag on the right hip
        if d == 'down':
            _pt(c, ((4, ty + 1), (5, ty + 2), (6, ty + 3), (9, ty + 4), (10, ty + 4)), 'A', only=cs)
            _pt(c, ((11, ly), (12, ly), (11, ly + 1), (12, ly + 1)), 'A')
            _pt(c, ((13, ly), (13, ly + 1), (11, ly + 2), (12, ly + 2)), 'o')
        elif d == 'up':
            _pt(c, ((11, ty + 1), (10, ty + 2), (9, ty + 3), (8, ty + 4)), 'A', only=cs)
        else:
            _pt(c, ((9, ly), (10, ly), (9, ly + 1), (10, ly + 1)), 'A')
            _pt(c, ((11, ly), (11, ly + 1), (9, ly + 2), (10, ly + 2)), 'o')
    if 'ramrod' in extras:                         # a gunner's rammer held upright beside him (sprite review r3 P3-17)
        x = {'down': 13, 'up': 2, 'left': 3}[d]
        for y in range(ty - 4, ly + 5):
            c.set(x, y, SLOT['H'])
        for y in (ty - 5, ty - 4):
            c.set(x, y, SLOT['w'])                    # the sponge head, whitened with powder
        for y in range(ty - 5, ly + 5):
            for xx in (x - 1, x + 1):
                if not c.get(xx, y):
                    c.set(xx, y, SLOT['o'])
        c.set(x, ty - 6, SLOT['o']); c.set(x, ly + 5, SLOT['o'])
    if 'lamp' in extras and d != 'up':               # a keeper's hand lamp: brass frame, lit glass
        x = 12 if d == 'down' else 4
        y = ty + 6
        for (dx, dy, ch) in ((0, 0, 'o'), (-1, 1, 'o'), (0, 1, 'a'), (1, 1, 'o'), (-1, 2, 'o'), (0, 2, 'w'),
                             (1, 2, 'o'), (-1, 3, 'o'), (0, 3, 'A'), (1, 3, 'o'), (0, 4, 'o')):
            c.set(x + dx, y + dy, SLOT[ch])
    if 'apron' in extras and d != 'up':
        if d == 'down':
            for y in range(ty + 4, ly + 3):
                for x in range(6, 10):
                    if c.get(x, y) in cs | {SLOT['p'], SLOT['P'], SLOT['a'], SLOT['A']}:
                        c.set(x, y, SLOT['w'])
        else:
            for y in range(ty + 4, ly + 3):
                for x in range(4, 6):
                    if c.get(x, y) in cs | {SLOT['p'], SLOT['P'], SLOT['a'], SLOT['A']}:
                        c.set(x, y, SLOT['w'])


def bob(c):
    """Walk bob: on step frames everything above the hips sits 1 px lower."""
    px = c.px
    hip, waist = px[WAIST_ROW + 1][:], px[WAIST_ROW][:]
    for y in range(WAIST_ROW, 0, -1):
        px[y] = px[y - 1][:]
    px[0] = [0] * 16
    px[WAIST_ROW + 1] = [waist[x] if waist[x] else hip[x] for x in range(16)]


def frames(spec):
    out = []
    for d in DIRS:
        for step in (0, 1, 2):
            out.append(make_frame(d, step, spec))
    return out


def right_frames(spec):
    """The three right-facing frames (stand, step 1, step 2), lit from the
    upper left like the rest (sprites.py appends them after the poses)."""
    return [make_frame('right', step, spec) for step in (0, 1, 2)]


# ---------------------------------------------------------------------------
# Wolf-folk (the Varrin): 16x10 head, fur in the hair slots, muzzle in skin.
# ---------------------------------------------------------------------------
WOLF = {
    'down': [
        "..oo........oo..",
        "..ogo......oHo..",
        "..ohgooooooHHo..",
        "..ohgghhhhhhHo..",
        "..ohhhhhhhhhHo..",
        "..oheohhhoeHHo..",
        "..ogheshsheHgo..",
        "...oghssssHgo...",
        "....oSsbbSSo....",
        ".....oSSSSo.....",
    ],
    'up': [
        "..oo........oo..",
        "..ohgo....oHHo..",
        "..ohhgooooHHHo..",
        "..ohgghhhhhhHo..",
        "..ohhhhhhhhhHo..",
        "..ohhhhhhhhhHo..",
        "..ohhhhhhhhHHo..",
        "...oHhhhhhHHo...",
        "....oHHHHHHo....",
        ".....oooooo.....",
    ],
    'left': [
        ".........oo.....",
        "........ogHo....",
        "......oohgHHo...",
        ".....ohgghhHo...",
        "..oooohhhhhHHo..",
        ".obssshhhhhHHo..",
        ".obsseoghhhHHo..",
        "..osssshghHHo...",
        "...oSSSSghHo....",
        "....oooogHo.....",
    ],
}
_check({f'wolf.{d}': v for d, v in WOLF.items()})


def wolf_head(d):
    c = Canvas(16, 10)
    _rows(c, WOLF[d], 0, 0)
    return c


def wolf_tail(d, step=0):
    """Tail on a 16x24 canvas: behind (down/left) or over (up) the body."""
    h, H, g, o = SLOT['h'], SLOT['H'], SLOT['g'], SLOT['o']
    c = Canvas(16, 24)
    sway = (0, 1, -1)[step]
    if d == 'down':
        c.line(12, 15, 14, 18 + sway, h); c.line(13, 15, 15, 18 + sway, H)
        c.set(14, 19 + sway, g); c.set(15, 19 + sway, g)
    elif d == 'up':                       # curves out to his left side (sprite review r3 P2-13: hanging
        # straight down between the feet it read as a third leg in the back walk)
        rows = [(14, 7, 2), (15, 7, 3), (16, 8, 3), (17, 8, 4), (18, 9 + sway, 4), (19, 10 + sway, 4), (20, 11 + sway, 3)]
        for (y, x, w) in rows:                           # a bushy brush, widening toward the tip
            c.hline(x, y, w, h)
            c.set(x + w - 1, y, H)
        c.hline(12 + sway, 20, 2, g); c.set(13 + sway, 19, g)
    else:
        pts = [(10, 15), (12, 16), (14, 17 + sway)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            c.line(x0, y0, x1, y1, h); c.line(x0, y0 + 1, x1, y1 + 1, H)
        c.set(pts[-1][0] + 1, pts[-1][1], g); c.set(pts[-1][0] + 1, pts[-1][1] + 1, g)
    c.outline(o)
    return c
