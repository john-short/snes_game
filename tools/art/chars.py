"""Field character sprites (16x24), composed from hand-drawn parts.

Semantic pixel letters (mapped to palette slots):
  o outline   s skin   S skin shade   e eye   w white
  h hair      H hair shade   g hair highlight
  c clothes   C clothes shade   a accent   A accent shade
  p pants     P pants shade   b boots
Palette slots: 1 o, 2 s, 3 S, 4 h, 5 H, 6 c, 7 C, 8 p, 9 P, 10 e, 11 b, 12 w, 13 a, 14 A, 15 g
Frames: 0-2 down (stand, walk1, walk2), 3-5 up, 6-8 left (right = flipped left).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas  # noqa: E402

SLOT = {'o': 1, 's': 2, 'S': 3, 'h': 4, 'H': 5, 'c': 6, 'C': 7, 'p': 8, 'P': 9,
        'e': 10, 'b': 11, 'w': 12, 'a': 13, 'A': 14, 'g': 15}

# ---- heads (rows 0-11), drawn bald; hair overlays paint on top ----
HEAD = {
    'down': [
        "................",
        "....oooooooo....",
        "...osssssssso...",
        "..osssssssssso..",
        "..osssssssssso..",
        "..osssssssssso..",
        "..ossesssseSso..",
        "..ossesssseSso..",
        "..oSssssssssSo..",
        "...oSssssssSo...",
        "....oSSSSSSo....",
        ".....oooooo.....",
    ],
    'up': [
        "................",
        "....oooooooo....",
        "...osssssssso...",
        "..osssssssssso..",
        "..osssssssssso..",
        "..osssssssssso..",
        "..osssssssssso..",
        "..osssssssssso..",
        "..oSssssssssSo..",
        "...oSssssssSo...",
        "....oSSSSSSo....",
        ".....oooooo.....",
    ],
    'left': [
        "................",
        ".....ooooooo....",
        "....osssssssso..",
        "...ossssssssso..",
        "..osssssssssso..",
        "..osssssssssso..",
        "..osesssssssso..",
        "..osesssssssSo..",
        "..oSssssssssSo..",
        "...oSsssssSSo...",
        "....oSSSSSSo....",
        ".....oooooo.....",
    ],
}

# ---- hair overlays (rows 0-11). 'x' erases to transparent ----
HAIR = {
    'short': {
        'down': [
            "....oooooooo....",
            "...ohhhhhhhho...",
            "..ohhgghhhhhho..",
            ".ohhhhhhhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohHhhssshhhHho.",
            "..oH.......Ho...",
        ],
        'up': [
            "....oooooooo....",
            "...ohhhhhhhho...",
            "..ohhgghhhhhho..",
            ".ohhhhhhhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohHhhhhhhhhHho.",
            "..oHhhhhhhhhHo..",
            "..oHHhhhhhhHHo..",
            "...ooHHHHHHoo...",
        ],
        'left': [
            ".....ooooooo....",
            "....ohhhhhhhoo..",
            "...ohhgghhhhhho.",
            "..ohhhhhhhhhhho.",
            "..ohhhhhhhhhhho.",
            "..ohsshhhhhhhho.",
            "..o..sshhhHHho..",
            "........oHHo....",
        ],
    },
    'long': {
        'down': [
            "....oooooooo....",
            "...ohhhhhhhho...",
            "..ohhgghhhhhho..",
            ".ohhhhhhhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohHhhssshhhHho.",
            ".ohH.......HHho.",
            ".ohH.......Hhho.",
            ".ohH.......HHho.",
            ".ohHo.....oHhho.",
            ".oHHo.....oHHo..",
            "..oo.......oo...",
        ],
        'up': [
            "....oooooooo....",
            "...ohhhhhhhho...",
            "..ohhgghhhhhho..",
            ".ohhhhhhhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohHhhhhhhhhHho.",
            ".ohHhhhhhhhhHho.",
            ".ohHHhhhhhhHHho.",
            ".oHHHHhhhhHHHHo.",
            "..oooooooooooo..",
        ],
        'left': [
            ".....ooooooo....",
            "....ohhhhhhhoo..",
            "...ohhgghhhhhho.",
            "..ohhhhhhhhhhho.",
            "..ohhhhhhhhhhho.",
            "..ohsshhhhhhhho.",
            "..o..sshhhHhhho.",
            "........oHhhhho.",
            "........oHHhhho.",
            ".........oHHhho.",
            ".........oHHHo..",
            "..........ooo...",
        ],
    },
    'bun': {
        'down': [
            ".....oooooo.....",
            "....ohhgghho....",
            "...ohhhhhhhho...",
            "..ohhhhhhhhhho..",
            "..ohhhhhhhhhho..",
            "..ohHhsssshHho..",
            "..oH........Ho..",
        ],
        'up': [
            ".....oooooo.....",
            "....ohhgghho....",
            "...ohhhhhhhho...",
            "..ohhhhhhhhhho..",
            "..ohhhHHHhhhho..",
            "..ohhHhhhHhhho..",
            "..ohhhHHHhhhho..",
            "..oHhhhhhhhhHo..",
            "..oHHhhhhhhHHo..",
            "...ooHHHHHHoo...",
        ],
        'left': [
            ".....ooooooo....",
            "....ohhhhhhhoooo",
            "...ohhgghhhhohho",
            "..ohhhhhhhhhohHo",
            "..ohhhhhhhhhhoo.",
            "..ohsshhhhhhho..",
            "..o..sshhhHHo...",
        ],
    },
    'bald': {'down': [], 'up': [], 'left': []},
    'cap': {
        'down': [
            "....oooooooo....",
            "...oaaaaaaaao...",
            "..oaaaaaaaaaao..",
            "..oaaaaaaaaaao..",
            ".oAAAAAAAAAAAAo.",
            "..ohhsssssshho..",
        ],
        'up': [
            "....oooooooo....",
            "...oaaaaaaaao...",
            "..oaaaaaaaaaao..",
            "..oaaaaaaaaaao..",
            "..oAAAAAAAAAAo..",
            "..ohhhhhhhhhho..",
            "..ohhhhhhhhhho..",
            "..oHhhhhhhhhHo..",
        ],
        'left': [
            ".....ooooooo....",
            "....oaaaaaaaao..",
            "...oaaaaaaaaao..",
            "...oaaaaaaaaao..",
            "oAAAAAAAAAAAAo..",
            "..ohsshhhhhhho..",
            "..o..sshhhHHo...",
        ],
    },
    'spiky': {
        'down': [
            "..o..o..o..o....",
            "..oho.ohoohoo...",
            "..ohhhhhhhhhho..",
            ".ohhhgghhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohHhshhhshhHho.",
            "..oH........Ho..",
        ],
        'up': [
            "..o..o..o..o....",
            "..oho.ohoohoo...",
            "..ohhhhhhhhhho..",
            ".ohhhgghhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohhhhhhhhhhhho.",
            ".ohHhhhhhhhhHho.",
            "..oHhhhhhhhhHo..",
            "..oHHhhhhhhHHo..",
            "...ooHHHHHHoo...",
        ],
        'left': [
            "...o..o..o......",
            "...oho.oho.oo...",
            "...ohhhhhhhhhoo.",
            "..ohhhgghhhhhhho",
            "..ohhhhhhhhhhho.",
            "..ohsshhhhhhhho.",
            "..o..sshhhHHo...",
        ],
    },
}

# ---- torsos (rows 12-18) ----
TORSO = {
    'down': [
        "....occcccco....",
        "...occcaacccco..",
        "..osocccccccoso.",
        "..osocCcccCcoso.",
        "..osoCCcccCCoso.",
        "...ooaaaaaaaoo..",
        "....opppppppo...",
    ],
    'up': [
        "....occcccco....",
        "...occcccccco...",
        "..osocccccccoso.",
        "..osocCcccCcoso.",
        "..osoCCcccCCoso.",
        "...ooaaaaaaaoo..",
        "....opppppppo...",
    ],
    'left': [
        ".....occcccoo...",
        "....occcccccco..",
        "....occcccccco..",
        "....oosscCccco..",
        "....oossCCCcco..",
        ".....oaaaaaaao..",
        ".....oppppppo...",
    ],
}
TORSO_WALK = {   # arms swinging
    'down': [
        "....occcccco....",
        "...occcaacccco..",
        "..ocoscccccccso.",
        "..osocCcccCcoso.",
        "..osoCCcccCCo.o.",
        "...ooaaaaaaaoo..",
        "....opppppppo...",
    ],
    'up': [
        "....occcccco....",
        "...occcccccco...",
        "..osocccccccoco.",
        "..osocCcccCcoso.",
        "..o.oCCcccCCoso.",
        "...ooaaaaaaaoo..",
        "....opppppppo...",
    ],
    'left': [
        ".....occcccoo...",
        "....occcccccco..",
        "...occcccccccco.",
        "...osscCccccsso.",
        "...ossCCCcccsso.",
        ".....oaaaaaaao..",
        ".....oppppppo...",
    ],
}

# ---- legs (rows 19-23) ----
LEGS = {
    ('down', 0): [
        "....opPppPpo....",
        "....opPo.oPpo...",
        "....oPPo.oPPo...",
        "....obbo.obbo...",
        "....oooo.oooo...",
    ],
    ('down', 1): [
        "....opPppPpo....",
        "....opPo.oPpo...",
        "....oPPo.obbo...",
        "....obbo.oooo...",
        "....oooo........",
    ],
    ('down', 2): [
        "....opPppPpo....",
        "...opPo..oPpo...",
        "...obbo..oPPo...",
        "...oooo..obbo...",
        "..........ooo...",
    ],
    ('left', 0): [
        ".....oppPPpo....",
        ".....opPoPPo....",
        ".....oPPoPPo....",
        "....obbbobbo....",
        "....oooooooo....",
    ],
    ('left', 1): [
        ".....oppPPpo....",
        "....opPPooPPo...",
        "...oPPo..oPPo...",
        "..obbbo..obbbo..",
        "..ooooo..ooooo..",
    ],
    ('left', 2): [
        ".....oppPPpo....",
        ".....opPPPo.....",
        ".....oPPPPo.....",
        ".....obbbbo.....",
        ".....oooooo.....",
    ],
}
LEGS[('up', 0)] = LEGS[('down', 0)]
LEGS[('up', 1)] = LEGS[('down', 2)]
LEGS[('up', 2)] = LEGS[('down', 1)]

# dress (skirt) variant replaces pants rows
DRESS = {
    'down': [
        "...occccccccco..",
        "...occCccCccco..",
        "..occCcccccCcco.",
        "...oooosssooo...",
        "...obbo...obbo..",
    ],
    'left': [
        "....occccccco...",
        "....occCcccCco..",
        "...occcccccCcco.",
        "....ooossooooo..",
        "....obbo.obbo...",
    ],
}


def _paint(canvas, rows, y0, slotmap, erase=True):
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '.':
                continue
            if ch == 'x':
                canvas.set(x, y0 + y, 0)
                continue
            canvas.set(x, y0 + y, slotmap[ch])


def make_frame(direction, step, hair='short', dress=False, slotmap=None):
    slotmap = slotmap or SLOT
    c = Canvas(16, 24)
    d = direction
    _paint(c, HEAD[d], 0, slotmap)
    _paint(c, HAIR[hair][d], 0, slotmap)
    torso = TORSO_WALK[d] if step else TORSO[d]
    _paint(c, torso, 12, slotmap)
    if dress and d in ('down', 'up', 'left'):
        dd = 'down' if d == 'up' else d
        rows = DRESS[dd]
        if step:
            rows = rows[:4] + ([rows[4].replace('obbo...obbo', '.obbo.obbo.')] if dd == 'down' else
                               [rows[4].replace('obbo.obbo', 'obbbobbbo')])
        _paint(c, rows, 19, slotmap)
    else:
        _paint(c, LEGS[(d, step)], 19, slotmap)
    if d == 'up':
        # no face from behind: eyes hidden already; nothing to do
        pass
    return c


def character_frames(hair='short', dress=False):
    frames = []
    for d in ('down', 'up', 'left'):
        for step in (0, 1, 2):
            frames.append(make_frame(d, step, hair, dress))
    return frames


def palette(skin, hair, clothes, pants, accent, boots='#3a2a20', eyes='#20203a',
            outline='#181018', white='#f8f8f0'):
    """Build a 16-colour palette from base colours (shades derived)."""
    from pixel import hexcol

    def shade(c, f):
        r, g, b = hexcol(c)
        return (int(r * f), int(g * f), int(b * f))

    def light(c, f):
        r, g, b = hexcol(c)
        return (min(255, int(r + (255 - r) * f)), min(255, int(g + (255 - g) * f)), min(255, int(b + (255 - b) * f)))
    pal = [(0, 0, 0)] * 16
    pal[1] = hexcol(outline)
    pal[2] = hexcol(skin)
    pal[3] = shade(skin, 0.78)
    pal[4] = hexcol(hair)
    pal[5] = shade(hair, 0.7)
    pal[15] = light(hair, 0.35)
    pal[6] = hexcol(clothes)
    pal[7] = shade(clothes, 0.72)
    pal[8] = hexcol(pants)
    pal[9] = shade(pants, 0.72)
    pal[10] = hexcol(eyes)
    pal[11] = hexcol(boots)
    pal[12] = hexcol(white)
    pal[13] = hexcol(accent)
    pal[14] = shade(accent, 0.72)
    return pal
