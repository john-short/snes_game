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


# ---------------------------------------------------------------------------
# Body types and costume pieces (graphics review: child / adult / heavy bodies,
# unique silhouettes for named characters, a ground shadow under everyone).
# ---------------------------------------------------------------------------
HAIR['hood'] = {           # tidewife hood framing the face (clothes colours)
    'down': [
        "....oooooooo....",
        "...occccccccco..",
        "..occcccccccco..",
        ".occcccccccccco.",
        ".occCssssssCcco.",
        ".occCs.....Ccco.",
        ".occo......occo.",
        ".occo......occo.",
        ".oCCo......oCCo.",
        ".oCCCo....oCCCo.",
        "..oCCo....oCCo..",
    ],
    'up': [
        "....oooooooo....",
        "...occccccccco..",
        "..occcccccccco..",
        ".occcccccccccco.",
        ".occcccccccccco.",
        ".occcccccccccco.",
        ".occcCccccCccco.",
        ".occcCccccCccco.",
        ".oCCcCccccCcCCo.",
        ".oCCCCccccCCCCo.",
        "..oCCCCCCCCCCo..",
    ],
    'left': [
        ".....oooooooo...",
        "....occcccccco..",
        "...occcccccccco.",
        "..oCcccccccccco.",
        "..oCsscccccccco.",
        "..o.sssCcccccco.",
        "..o...oCcccccco.",
        "......oCCccccco.",
        "......oCCCcccco.",
        ".......oCCCcCco.",
        "........oCCCCo..",
    ],
}
HAIR['bicorne'] = {        # Corvane's admiralty hat (pants = black felt, accent = braid)
    'down': [
        "................",
        "..oo........oo..",
        ".opPoooooooooPpo",
        ".oppppppappppppo",
        "..oPPPPPPPPPPPo.",
        "..ohhsssssshho..",
    ],
    'up': [
        "................",
        "..oo........oo..",
        ".opPoooooooooPpo",
        ".oppppppppppppo.",
        "..oPPPPPPPPPPPo.",
        "..ohhhhhhhhhho..",
        "..ohhhhhhhhhho..",
        "..oHhhhhhhhhHo..",
    ],
    'left': [
        "......oooo......",
        "....oopppPoo....",
        "...opppppppPo...",
        "..oppapppppppo..",
        "..oPPPPPPPPPPo..",
        "..ohsshhhhhhho..",
        "..o..sshhhHHo...",
    ],
}
BEARD = {
    'down': [(4, 8, "..hhhhhhh"), (3, 9, "ohhhhhhhhho"), (4, 10, "ohhhhhhho"), (5, 11, "ohhhhho")],
    'left': [(2, 8, "ohhhh"), (2, 9, "ohhhhh"), (3, 10, "ohhhh"), (4, 11, "ooo")],
    'up': [],
}
COAT = {                   # long coat skirts replacing the legs (rows 19-23)
    'down': [
        "...occcCcccco...",
        "...occcCcccco...",
        "..occccCccccco..",
        "..oCCCoooCCCCo..",
        "...obbo..obbo...",
    ],
    'left': [
        "....occcccco....",
        "....occcccCco...",
        "...occcccccCco..",
        "...oCCCCooCCCo..",
        "....obbo.obbo...",
    ],
}


def _overlay_rows(c, rows, x0, y0, slotmap):
    for (dx, dy, txt) in rows:
        for i, ch in enumerate(txt):
            if ch != '.':
                c.set(x0 + dx + i, y0 + dy, slotmap[ch])


def _widen(rows):
    out = []
    for s in rows:
        l, r = s[:8], s[8:]
        out.append(l[1:] + l[-1] + r[0] + r[:-1])
    return out


def _shadow(c, cx=8, w=6, y=23, col=1):
    """Dithered oval under the feet."""
    for x in range(cx - w, cx + w):
        if c.px[y][x] == 0 and (x + y) % 2 == 0:
            c.px[y][x] = col
    for x in range(cx - w + 2, cx + w - 2):
        if c.px[y - 1][x] == 0 and (x + y) % 2 == 1:
            c.px[y - 1][x] = col


def make_body_frame(direction, step, spec, slotmap=None):
    """spec keys: hair, dress, body ('adult', 'child', 'broad', 'stooped'),
    extras (set of 'beard', 'coat', 'epaulettes', 'apron', 'shawl', 'cane')."""
    slotmap = slotmap or SLOT
    d = direction
    body = spec.get('body', 'adult')
    hair = spec.get('hair', 'short')
    extras = set(spec.get('extras', ()))
    c = Canvas(16, 24)
    hy, ty, ly = 0, 12, 19
    head_dx = 0
    torso = (TORSO_WALK if step else TORSO)[d]
    legs = LEGS[(d, step)]
    if body == 'child':
        hy, ty, ly = 5, 17, 20
        torso = [torso[i] for i in (0, 3, 5)]
        legs = [legs[i] for i in (0, 3, 4)]
    elif body == 'broad':
        torso = _widen(torso)
        legs = _widen(legs) if d != 'left' else legs
    elif body == 'stooped':
        # a real stoop (sprite review r1, P2-5): the head sinks 3 px into raised
        # shoulders and, in profile, juts 2 px forward of a rounded back
        hy, ty, ly = 3, 12, 19
        head_dx = -2 if d == 'left' else 0
        legs = legs[:4] + [legs[4]]
    # head and hair
    def paint_shift(rows, y0, dx, cv=None):
        cv = cv or c
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch == '.':
                    continue
                if ch == 'x':
                    cv.set(x + dx, y0 + y, 0)
                    continue
                cv.set(x + dx, y0 + y, slotmap[ch])
    wolf = spec.get('head') == 'wolf'

    def draw_head(cv):
        if wolf:
            cv.blit(wolf_head(d, slotmap=slotmap), head_dx, hy)
            return
        paint_shift(HEAD[d], hy, head_dx, cv)
        if d == 'down':                                    # a 2 px mouth (sprite review r1, P2-5)
            cv.set(7 + head_dx, hy + 9, slotmap['S']); cv.set(8 + head_dx, hy + 9, slotmap['S'])
            if hair == 'hood':                             # eyes in from the hood's edge, or they merge with it
                for y in (hy + 6, hy + 7):
                    cv.set(5, y, slotmap['s']); cv.set(10, y, slotmap['s'])
                    cv.set(6, y, slotmap['e']); cv.set(9, y, slotmap['e'])
        if 'beard' in extras and BEARD[d]:
            _overlay_rows(cv, BEARD[d], head_dx, hy, slotmap)
        paint_shift(HAIR[hair][d], hy, head_dx, cv)
    if wolf and d != 'up':
        c.blit(wolf_tail(d, step, slotmap), 0, 0)              # behind the body
    stooped = body == 'stooped'
    if not stooped:
        draw_head(c)
    paint_shift(torso, ty, 0)
    if stooped:                                            # hunched shoulders, rounded back
        cl, o = slotmap['c'], slotmap['o']
        if d == 'left':
            for (x, y) in ((11, ty - 1), (12, ty - 1), (12, ty), (13, ty), (13, ty + 1), (13, ty + 2)):
                c.set(x, y, cl)
            for (x, y) in ((11, ty - 2), (12, ty - 2), (13, ty - 1), (14, ty), (14, ty + 1), (14, ty + 2)):
                c.set(x, y, o)
        else:
            for x in range(4, 12):
                c.set(x, ty - 1, cl)
            for x in range(3, 13):
                c.set(x, ty - 2, o)
            c.set(3, ty - 1, o); c.set(12, ty - 1, o)
    if 'shawl' in extras:
        sh = {'down': [(3, 0, "oaaaaaaaaao"), (2, 1, "oaAaaaaaaAao"), (2, 2, "oA........Ao")],
              'up': [(3, 0, "oaaaaaaaaao"), (2, 1, "oaaaaaaaaaao"), (2, 2, "oAaaaaaaaaAo"), (4, 3, "oAAAAAAo")],
              'left': [(4, 0, "oaaaaaao"), (3, 1, "oaaaaaaAo"), (3, 2, "oA....Ao")]}[d]
        _overlay_rows(c, sh, 0, ty, slotmap)
    if 'epaulettes' in extras:
        ep = {'down': [(2, 1, "aa"), (12, 1, "aa")], 'up': [(2, 1, "aa"), (12, 1, "aa")],
              'left': [(4, 1, "aa")]}[d]
        _overlay_rows(c, ep, 0, ty, slotmap)
    if 'buttons' in extras and d != 'up':
        x = 8 if d == 'down' else 7
        for y in (1, 3):
            c.set(x, ty + y, slotmap['a'])
    if 'apron' in extras and d != 'up':
        ap = {'down': [(5, 2, "wwwwww"), (5, 3, "wwwwww"), (5, 4, "wwwwww")],
              'left': [(4, 2, "www"), (4, 3, "www"), (4, 4, "www")]}[d]
        _overlay_rows(c, ap, 0, ty, slotmap)
    if stooped:                                            # the head over the raised shoulders
        hc = Canvas(16, 24)
        draw_head(hc)
        c.blit(hc, 0, 0)
    # lower body
    dd = 'down' if d == 'up' else d
    if 'coat' in extras or spec.get('dress'):
        rows = (COAT if 'coat' in extras else DRESS)[dd]
        if body == 'broad':
            rows = _widen(rows)
        paint_shift(rows, ly, 0)
        if step:
            _hem_step(c, ly, dd, step, slotmap)
        if 'apron' in extras and d != 'up':
            ap = [(5, 0, "wwwwww"), (5, 1, "wwwwww"), (5, 2, "wwwwww")] if d == 'down' else \
                 [(4, 0, "www"), (4, 1, "www"), (4, 2, "www")]
            _overlay_rows(c, ap, 0, ly, slotmap)
    else:
        paint_shift(legs, ly, 0)
    if wolf and d == 'up':
        c.blit(wolf_tail(d, step, slotmap), 0, 0)              # seen from behind: over the coat
    if 'cane' in extras:
        x = {'down': 13, 'up': 2, 'left': 2}[d]
        for y in range(ty + 1, 23):
            c.set(x, y, slotmap['b'])
        c.set(x, ty, slotmap['o']); c.set(x + (1 if d == 'down' else -1), ty, slotmap['b'])
    # nothing may stick out below row 22; then the shadow
    for x in range(16):
        c.px[23][x] = 0 if c.px[23][x] == slotmap['o'] and body != 'adult' else c.px[23][x]
    _shadow(c, w=5 if body == 'child' else 6)
    return c


def _hem_step(c, ly, d, step, slotmap):
    """Walk frames for long skirts and coats (sprite review r1, P1-3): steps 1
    and 2 used to be the same picture, so the 1,0,2,0 cycle was a 2-frame
    twitch. Facing the camera: the hem swings toward the planted foot, the
    other foot lifts to the hem line. In profile: step 1 is a stride with the
    feet apart under a flared hem, step 2 the passing pose, feet together."""
    o, b = slotmap['o'], slotmap['b']
    px = c.px
    ly = min(ly + 4, c.h - 1) - 4             # child bodies are clipped at the bottom
    if d == 'down':
        dx = -1 if step == 1 else 1                    # hem leans toward the planted foot
        for y in (ly + 2, ly + 3):
            row = px[y][:]
            px[y] = [0] * 16
            for x in range(16):
                if row[x] and 0 <= x + dx < 16:
                    px[y][x + dx] = row[x]
        feet = px[ly + 4][:]
        keep = range(0, 8) if step == 1 else range(8, 16)
        lift = range(8, 16) if step == 1 else range(0, 8)
        px[ly + 4] = [feet[x] if x in keep else 0 for x in range(16)]
        for x in lift:                                 # the lifted boot shows at the hem
            if feet[x] == b:
                px[ly + 3][x] = b
            elif feet[x] == o and px[ly + 3][x] == 0:
                px[ly + 3][x] = o
    else:
        if step == 1:                                  # stride: hem flares, feet apart
            for y in (ly + 2, ly + 3):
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
                for x in range(xs[0], xs[-1] + 1):     # close the gap the spread left
                    if px[y][x] == 0:
                        px[y][x] = row[mid] or o
            px[ly + 4] = [0] * 16
            for x, v in zip(range(2, 7), (o, b, b, o, 0)):
                px[ly + 4][x] = v
            for x, v in zip(range(10, 14), (o, b, b, o)):
                px[ly + 4][x] = v
        else:                                          # passing: feet together under the hem
            px[ly + 4] = [0] * 16
            for x, v in zip(range(5, 11), (o, b, b, b, b, o)):
                px[ly + 4][x] = v


def bob(c, ly=19):
    """Walk bob: on the step frames the head and torso sit 1 px lower (the
    hips take it), so the cycle reads as weight, not sliding. Applied by
    sprites.build after any CUSTOM_FRAMES patching (which uses fixed rows)."""
    px = c.px
    hip, waist = px[ly][:], px[ly - 1][:]
    for y in range(ly - 1, 0, -1):
        px[y] = px[y - 1][:]
    px[0] = [0] * 16
    px[ly] = [waist[x] if waist[x] else hip[x] for x in range(16)]


def body_frames(spec):
    frames = []
    for d in ('down', 'up', 'left'):
        for step in (0, 1, 2):
            frames.append(make_body_frame(d, step, spec))
    return frames


# ---------------------------------------------------------------------------
# Wolf-folk (the Varrin): a furred head with pointed ears and a muzzle, and a
# tail. Fur uses the hair slots (h/H/g), the muzzle, chest and hands the skin
# slots (s/S), the nose the boot colour. Drawn with primitives, then outlined.
# ---------------------------------------------------------------------------
def wolf_head(direction, flat=False, slotmap=None):
    """16x12 head. flat: ears laid back (hurt)."""
    S_ = slotmap or SLOT
    h, H, g, s, Ss, e, b, w = (S_[k] for k in 'hHgsSebw')
    c = Canvas(16, 12)
    if direction in ('down', 'up'):
        c.ellipse(7.5, 6.5, 5.6, 4.6, h)
        for x0, sgn in ((3, 1), (12, -1)):                    # ears
            if flat:
                c.line(x0, 3, x0 - 2 * sgn, 2, h); c.line(x0, 4, x0 - 2 * sgn, 3, H)
            else:
                for i in range(4):
                    c.hline(x0 - (1 if sgn > 0 else 2 - i) + (0 if sgn > 0 else 0), 3 - i, max(1, 3 - i), h)
                c.set(x0, 2, H if direction == 'down' else h); c.set(x0 + sgn * 0, 1, h)
        if direction == 'down':
            c.ellipse(7.5, 3.5, 2.5, 1.2, g)                  # light brow blaze
            c.ellipse(7.5, 8.6, 2.6, 2.1, s)                  # muzzle
            c.hline(6, 10, 4, Ss)
            c.set(7, 7, b); c.set(8, 7, b)                    # nose
            c.set(4, 6, e); c.set(11, 6, e)                   # amber eyes
            c.set(4, 5, H); c.set(11, 5, H)                   # brows
            c.set(3, 8, g); c.set(12, 8, g)                   # cheek ruff
        else:
            c.ellipse(7.5, 9.2, 3.6, 1.6, H)                  # nape shadow
            c.hline(6, 3, 4, g)                               # light crown fur
            c.set(5, 4, g); c.set(10, 4, g)
            c.set(3, 2, H); c.set(12, 2, H)                   # ear backs
    else:  # left (right is mirrored by the engine)
        c.ellipse(9.0, 5.8, 4.6, 4.6, h)
        c.rect(2, 6, 6, 3, h)                                 # snout
        c.rect(2, 8, 6, 2, s)                                 # jaw / muzzle underside
        c.hline(3, 10, 4, Ss)
        c.set(1, 6, b); c.set(1, 7, b); c.set(2, 6, b)        # nose
        c.set(6, 4, e); c.set(5, 3, H)                        # eye, brow
        c.ellipse(10.5, 8.5, 2.2, 2.0, g)                     # cheek ruff
        if flat:
            c.line(11, 2, 14, 3, h); c.line(11, 3, 14, 4, H)
        else:
            for i in range(4):
                c.hline(10, 2 - i + 1, 3 - (i + 1) // 2, h)
            c.set(11, 0, h); c.set(11, 1, H)
    c.outline(S_['o'])
    return c


def wolf_tail(direction, step=0, slotmap=None, raised=False):
    """Tail on a 16x24 canvas, to be drawn behind (down/left) or over (up) the body."""
    S_ = slotmap or SLOT
    h, H, g = S_['h'], S_['H'], S_['g']
    c = Canvas(16, 24)
    sway = (0, 1, -1)[step]
    if direction == 'down':                                   # tip peeking past the hip
        c.line(12, 17, 14, 20 + sway, h); c.line(13, 17, 15, 20 + sway, H)
        c.set(14, 21 + sway, g); c.set(15, 21 + sway, g)
    elif direction == 'up':                                   # hangs down the back
        for y in range(15, 22):
            x = 6 + (sway if y > 18 else 0)
            wdt = 2 if y < 17 else 3
            c.hline(x + (1 if wdt == 2 else 0), y, wdt, h); c.set(x + 2, y, H)
        c.hline(6 + sway, 22, 3, g); c.set(7 + sway, 23, g)
    else:                                                     # out behind, to the right
        pts = [(10, 17), (12, 18), (14, 19 + sway)] if not raised else [(10, 16), (12, 14), (14, 12)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            c.line(x0, y0, x1, y1, h); c.line(x0, y0 + 1, x1, y1 + 1, H)
        c.set(pts[-1][0] + 1, pts[-1][1], g); c.set(pts[-1][0] + 1, pts[-1][1] + 1, g)
    c.outline(S_['o'])
    return c
