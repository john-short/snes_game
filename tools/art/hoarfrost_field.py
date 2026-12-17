#!/usr/bin/env python3
"""The Hoarfrost's field sheet, drawn by hand (sprite review r4 P1-3).

The fieldcast build (a hood over a robe) read as a glass diving helmet on a short body. This one is the battle
picture's figure at 16x24: a tall peaked frost hood with a cold blue glow and two bright eyes in its opening (r5: no scarf band),
a keeper's coat falling to the ground with no belt and no legs (only the boot tips show under the hem when it
walks), and the lamp it keeps, a brass lantern with a blue flame, hanging from its hand.

Palette 27 (sprites.py). Letters: o ink, h/H/L hood (frost ramp), b the dark of the opening, e the eyes, a/A scarf
and lantern brass, c/C coat, g/G the lamp's glow, w white. sprites.CUSTOM_FRAMES['hoarfrost'] uses `frames`;
emotes.py uses `sit` for the keeper's chair seen from behind (rime_top: `pose 10 sit` until it rises).
"""
from pixel import Canvas

K = {'.': 0, 'o': 1, 'g': 2, 'G': 3, 'h': 4, 'H': 5, 'L': 15, 'c': 6, 'C': 7, 'p': 8, 'P': 9, 'e': 10,
     'b': 11, 'w': 12, 'a': 13, 'A': 14}

DOWN = [
    "................",
    ".......oo.......",
    "......oLHo......",
    ".....oLhhHo.....",
    "....oLhhhhHo....",
    "....oLbbbbHo....",
    "...oLbbGGbbHo...",
    "...oLbgGGgbHo...",
    "...ohbbGGbbho...",
    "...oLhbbbbhHo...",
    "..oLhhhhhhhhHo..",
    "..ocLHHHHHHhCo..",
    "..ocLcccccccCo..",
    ".aoLLccccccCCo..",
    "oaaocLcccccCCo..",
    "awgaocLccccCCCo.",
    "aggaocLccccCCCo.",
    "oaaoocLcCccCCCo.",
    "....ocLcCcccCCo.",
    "...ocLccCccCCCCo",
    "...ocLccCcccCCCo",
    "...oCCCCCCCCCCCo",
    "....oobbooobboo.",
    "................",
]

UP = [
    "................",
    ".......oo.......",
    "......oLHo......",
    ".....oLhhHo.....",
    "....oLhhhhHo....",
    "....oLhhhhHo....",
    "...oLhhhhhhHo...",
    "...oLhhhhhhHo...",
    "...oLhhhhhhHo...",
    "...oLhhhhhhHo...",
    "..oLhhhhhhhhHo..",
    "..ocLhhhhhhHCo..",
    "..occLhhhhHCCo..",
    "..oLccccccccCo..",
    ".oLcccccccccCo..",
    ".oLcccccccccCCo.",
    ".oLccCcccCccCCo.",
    ".oLccCcccCccCCo.",
    ".oLccCcccCcccCo.",
    "oLcccCcccCcccCCo",
    "oLcccCcccCcccCCo",
    "oCCCCCCCCCCCCCCo",
    ".oobbooooobboo..",
    "................",
]

LEFT = [
    "................",
    "........oo......",
    ".......oLHo.....",
    "......oLhhHo....",
    ".....oLhhhhHo...",
    "....oLhhhhhHo...",
    "...obbbbLhhhHo..",
    "..obgGbbbLhhHo..",
    "..obbGbbbLhhHo..",
    "...obbbbLhhHo...",
    "...ohhhhhhhHo...",
    "..oLHHHHHHhCo...",
    "..oLcccccccCo...",
    ".a.occcccccCo...",
    "oaaocccccCCCo...",
    "awgaoccccCCCCo..",
    "aggaoccCCCCCCo..",
    "oaaoocCCCCCCCo..",
    "....oLccCCCCCCo.",
    "...oLcccCCCCCCo.",
    "...oLcccCCCCCCCo",
    "...oCCCCCCCCCCCo",
    "...oobbooooooo..",
    "................",
]

LANTERN = ["oaao", "agwa", "agga", "oaao"]     # stamped at the hand in the back view (it hangs at the right)


def _grid(rows):
    return [[K[ch] for ch in r] for r in rows]


def _stamp(px, rows, x0, y0):
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch != '.':
                px[y0 + dy][x0 + dx] = K[ch]


def _step(px, d, s):
    """Walk step s (1, 2): the hem swings a pixel and one boot tip shows in front."""
    if s == 0:
        return px
    out = [r[:] for r in px]
    sx = -1 if s == 1 else 1
    for y in (19, 20, 21, 22):
        row = px[y]
        out[y] = [row[x - sx] if 0 <= x - sx < 16 else 0 for x in range(16)]
    # the boot tips: only the stepping one shows
    out[22] = [0] * 16
    if d == 'left':
        xs = (4, 5) if s == 1 else (9, 10)
    else:
        xs = (5, 6) if s == 1 else (9, 10)
    for x in range(xs[0] - 1, xs[1] + 2):
        out[22][x] = 1
    for x in xs:
        out[22][x] = 11
    return out


def frames(spec=None):
    out = []
    for d, rows in (('down', DOWN), ('up', UP), ('left', LEFT)):
        base = _grid(rows)
        if d == 'up':
            _stamp(base, LANTERN, 12, 13)
        for s in range(3):
            c = Canvas(16, 24)
            c.px = _step(base, d, s)
            for x in range(4, 13):                     # a thin shadow on the floor
                if c.px[23][x] == 0 and x % 2 == 0:
                    c.px[23][x] = 1
            out.append(c)
    return out


CHAIR = [   # the keeper's chair from behind: a wide solid back with a top rail and finials, in front of the figure
    # (sprite review r5 P2-4: the slatted back read as a ladder over the hood)
    ".oo..........oo.",
    "oaaooooooooooAAo",
    "oaaaaaaaaaaaaaAo",
    ".oaAAAAAAAAAAAo.",
    ".oaAAAAAAAAAAAo.",
    ".oaAAAaaaaAAAAo.",
    ".oaAAAAAAAAAAAo.",
    ".oaAAAAAAAAAAAo.",
    ".oaaaaaaaaaaaAo.",
    "..oA........Ao..",
    "..oo........oo..",
]


def sit(down, side, up):
    """Seated in the keeper's chair with its back to the camera: the back view 1 px lower, cut at the chair's
    rail (the chair prop, actor 15, stands in front and stays in every state). Above the rail: the hood and the
    shoulders; over the chair's sides: the ice hands on the armrests and the lantern hung from the right one
    (sprite review r8 P1-3: a bare hood tip read as a helmet on a dresser)."""
    px = [[0] * 16 for _ in range(24)]
    base = _grid(UP)
    for y in range(24 - 1):
        px[y + 1] = base[y][:]
    for y in range(24):                                # the back view's own lantern: hung again below
        for x in range(12, 16):
            if px[y][x] in (2, 12, 13):
                px[y][x] = 0
    for y in range(13, 24):
        px[y] = [0] * 16
    _stamp(px, ["oLo", "oLLo"], 0, 14)                 # the left hand on its armrest
    _stamp(px, ["oLo", "oLLo"], 12, 14)                # the right hand ...
    _stamp(px, LANTERN, 12, 16)                        # ... and the lantern below it, its blue flame lit
    return px


def sit_turn(down, side, up):
    """Still seated, the hood turned to its left so the cold glow shows in profile ("It turns its head",
    rime_top: `pose 10 lookup`; sprite review r11, 4th round): the seated frame with the side view's hood and
    shoulders (LEFT rows 1-11) in place of the back view's, 1 px lower like the rest of the seat."""
    px = sit(down, side, up)
    left = _grid(LEFT)
    for y in range(2, 13):
        px[y] = left[y - 1][:]
    return px
