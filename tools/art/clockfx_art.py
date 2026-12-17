#!/usr/bin/env python3
"""Data for the Deep Clock's field effects (src/field/clockfx.asm, bank $EB).

Run: python3 tools/art/clockfx_art.py   (build.py runs it)
Writes build/gfx/clockfx.asm (included after clockfx.asm in bank $EB):
  PendTab     256 x 8 bytes, one per phase of the swing (a full period):
                dx (signed px of the bob from the bottom of its arc),
                rise (px the bob is lifted at that angle),
                rod tile (0-12: the rod segment drawn at this slope),
                step (8.8 fixed: x change of the rod per 8 px going up)
  PendChr     the pendulum's OBJ tiles (4bpp, field sprite palette 0, the
              hero palette's browns and golds): the 32x32 bob as four rows of
              four tiles (VRAM rows at OBJ tiles 160, 176, 192, 208), then the
              17 rod segments (OBJ tiles 224-240), slope -8 .. +8 px per 8 px,
              then the pivot bracket (OBJ tiles 241-242, 16x8).
and build/gfx/clockfx_bob.png (a preview).

The pendulum: a pivot far above the ledge (L px), swinging +-THETA degrees.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402

L = 112                 # rod length, pivot to the bob's centre (px): the pivot sits on the face of the
                        # ledge (or wall) 7 rows above the bob's row, so it is a fixed point in the world
THETA = 42.0            # half swing (degrees)
KMAX = 8                # rod tiles for slopes -8 .. +8 px per 8 rows

# field sprite palette 0 (sprites.PALETTES[0]) indices, dark -> light
INK = 1
RAMP = [9, 11, 8, 14, 14, 13, 13, 3]


def pend_tab():
    out = bytearray()
    for p in range(256):
        th = math.radians(THETA) * math.sin(p * 2 * math.pi / 256)
        dx = int(round(L * math.sin(th)))
        rise = int(round(L * (1 - math.cos(th))))
        k = max(-KMAX, min(KMAX, int(round(8 * math.tan(th)))))
        step = int(round(8 * math.tan(th) * 256))
        out += (dx & 0xFFFF).to_bytes(2, 'little') + rise.to_bytes(2, 'little')
        out += (k + KMAX).to_bytes(2, 'little') + (step & 0xFFFF).to_bytes(2, 'little')
    return bytes(out)


def bob_pixels():
    """32x32: a lens-shaped bob of polished brass seen from the front (wide
    disc, thick rim, a raised boss, the rod's clevis at the top). Art r6: it
    read as an orange rock, so it is lit as metal now: hard bands from a peach
    highlight through gold and brown to a dark core, the floor's light thrown
    back on the lower right edge, a white streak upper left; ink outline."""
    S = 32
    px = [[0] * S for _ in range(S)]
    cx, cy = 15.5, 17.0
    rx, ry = 15.0, 13.0
    for y in range(S):
        for x in range(S):
            nx, ny = (x - cx) / rx, (y - cy) / ry
            d = math.hypot(nx, ny)
            if d > 1.0:
                continue
            # metal: a hard terminator, a dark core, the floor's light thrown back on the lower right
            lit = -0.62 * nx - 0.7 * ny
            if lit > 0.62:
                c = 2
            elif lit > 0.12:
                c = 13
            elif lit > -0.22:
                c = 14
            elif lit > -0.62:
                c = 8
            else:
                c = 14 if d < 0.8 else 13                          # reflected light near the far edge
            if d > 0.86:                                           # the rim: a dark lip, lit edge upper left
                c = 9 if lit < 0.35 else 14
                if lit < -0.75:
                    c = 13
            if d < 0.3:                                            # the boss: a small dome
                c = 13 if (nx + ny) < 0 else 14
                if d < 0.12 and nx < 0:
                    c = 2
            px[y][x] = c
    # the specular streak (white) across the upper left, and a glint on the boss
    for (x, y) in ((6, 10), (7, 9), (8, 8), (9, 8), (10, 7), (11, 7), (12, 7), (7, 10), (8, 9), (14, 15)):
        px[y][x] = 12
    # clevis at the top where the rod meets the bob
    for y in range(0, 6):
        for x in range(13, 19):
            if y < 2 and x in (13, 18):
                continue
            px[y][x] = 13 if x < 16 else 14
    px[2][15] = INK; px[2][16] = INK
    # outline
    out = [row[:] for row in px]
    for y in range(S):
        for x in range(S):
            if px[y][x] == 0 and any(0 <= y + dy < S and 0 <= x + dx < S and px[y + dy][x + dx]
                                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = INK
    return out


def rod_tile(k):
    """8x8: the rod crossing the tile with slope k px per 8 rows (positive: the bottom further right).
    Art r6: 1 px of it read; now 2 px of lit brass and a dark side, an ink edge where it is steep
    (shallow rods lose it: the rod would spill past the tile's edge at its corners)."""
    px = [[0] * 8 for _ in range(8)]
    for y in range(8):
        x0 = 3.5 + (y - 3.5) * k / 8.0
        for x in range(8):
            t = x - x0
            if -1.5 <= t < 0.5:
                px[y][x] = 13
            elif 0.5 <= t < 1.5:
                px[y][x] = 14
            elif (-2.5 <= t < -1.5 or 1.5 <= t < 2.5) and abs(k) < 5:
                px[y][x] = INK
    return px


# Ch8 art r14/r15: the heart's clock hands are sprites (clockfx.asm HandFrame), the same look from the first frame
# to the last (r15: they swapped between painted beams and a thin sprite rod). The minute hand hangs from the
# hub at HAND_R0 px and runs HAND_L px (its tip stops inside the chapter ring, off the XII numeral), leaning
# -HAND_AMAX..HAND_AMAX degrees (positive: left of XII; XI is 30). Segments are 8 rows tall.
HAND_AMAX = 42
HAND_R0 = 16            # art r22 (24: at the 42 rest the line stopped ~20 px short of the hub ring)
HAND_L = 78
# The hour hand (r15: at XII the two merged into one bar): a short broad dark-bronze wedge with an open
# loop near its point and an ink outline, wider than the minute hand on both sides. Six rows of 16 px strips
# from HOUR_R0 px above the hub, leaning HOUR_MIN..HOUR_MAX degrees; strips are drawn per slope HOUR_K.
HOUR_MIN = 0           # art r21: the hour hand rests at 15 (well left of XII) until the run carries it to XII
HOUR_MAX = 15
HOUR_R0 = 22
HOUR_ROWS = 5
HOUR_HEAD = 10.0        # the spade's half width at its widest (r18: 8.8 -> 10)


def hand_xb(k):
    """Where hand_tile(k) has the line's centre at its bottom edge (an integer column), so a segment's top
    meets the next one's bottom exactly (art r16: rounded offsets per segment left 1-2 px jogs)."""
    return 3 + (k + 1) // 2 if k >= 0 else 4 + (k - 1) // 2 + 1


# Art r26 ("the minute hand reads as two sprites", 3/3): a 3 px white-cored bar at XII, beaded white/gold diagonals
# after the step (the white core jumps columns at each jog). LIT_EDGE: every row is gold with one white pixel at its
# left (lit) edge, so the white runs as one unbroken edge at every lean and XII is the same material.
LIT_EDGE = True


def _lit_edge(px):
    if not LIT_EDGE:
        return px
    for row in px:
        xs = [x for x, v in enumerate(row) if v in (12, 13)]
        for x in xs:
            row[x] = 12 if x == xs[0] else 13
    return px


def hand_tile(k, tip=False):
    """8x8: the minute hand crossing the tile from column hand_xb(k) at its bottom edge to hand_xb(k) - k at its
    top edge (positive k: the bottom further right): 3 px of bright gold (a white-gold lit edge), ink both
    sides. The tip tile narrows to a point at its top."""
    px = [[0] * 8 for _ in range(8)]
    xb = hand_xb(k)
    for y in range(8):
        x0 = xb - (7.5 - y) * k / 8.0
        half = 1.5 if not tip or y > 0 else 0.5     # art r26: a taper over the tile bent the -22 tip; a 1 px point
        for x in range(8):
            t = x - x0
            if abs(t) <= half:
                px[y][x] = 12 if -0.5 <= t < 0.5 or half < 1 else 13   # art r23: the white core in the middle
            elif abs(t) <= half + 1:
                px[y][x] = INK
        if tip and y == 0:
            for x in range(8):
                if px[y][x] == 0 and abs(x - x0) < 1:
                    px[y][x] = INK
    return _lit_edge(px)


ROD_TILE = 224          # clockfx.asm: the minute segments' OBJ tiles (k = -KMAX..KMAX)
PEND_TILE = 160         # and the tips'
# Art r18 (near vertical the hand "stair-steps unevenly", 3/3): within EXACT_A degrees of XII each segment but the
# tip is drawn from the true line row by row (one of the patterns below, its own OBJ tile), so the 1 px steps
# fall where the line really crosses a column and come at an even spacing. Free field OBJ tiles in the heart:
# 106-115 and 120-127 (actors 0-95, storm 96-97, bubbles 100-103/116-119, sky 104-105, menu faces 128+).
EXACT_A = 10
# Art r22 (kinks at 6-18 degrees, 3/3, the run's rests): the true-line patterns go to the leans the hands rest on
# near XII (the run's minutes), not every lean within EXACT_A (those show only for a beat's frame); steeper rests
# don't fit a pattern in 8 px (3 px line, ink each side, 4+ px of travel).
EXACT_LEANS = (0, -6, -12, -18)
# Art r25 tried drawing the first lean (1:9.5) 2 px (white + gold, no bridges) so its jogs wouldn't bead: lost the
# blind A/B 0/3 (it broke into dashes); the 3 px bridged line stays. NARROW_LEANS lists leans drawn 2 px.
NARROW_LEANS = ()
EXACT_TILES = list(range(106, 116)) + list(range(120, 128))
# art r19 (the tip still stepped 14 px at f18276/18300): the tips near XII are true-line patterns too, with the
# point; OBJ 241-255 (the pendulum's bracket/shadow tiles, unused in the heart)
EXACT_TIP_TILES = list(range(241, 256))


def _seg_cols(u, ta):
    """The true line's column at each row of the segment whose bottom edge is u px above the hub, top row
    first."""
    return [int(math.floor(-(u + (7 - y) + 0.5) * ta + 0.5)) for y in range(8)]


def _seg_key(u, ta):
    """A pattern: the line's columns on rows -1..8 of the segment (the row above it, its 8 rows, the row below),
    relative to its bottom row's (art r24: the jog bridges need the neighbours)."""
    c = [int(math.floor(-(u + (7 - y) + 0.5) * ta + 0.5)) for y in range(-1, 9)]
    return tuple(v - c[8] for v in c)


def _pattern_rows(key, tip, bridge):
    """Per row of the tile: {x relative to the bottom row's centre: colour}. Art r24 ("hand-draw the near-vertical
    leans", 9th round: a 3 px line jogging 1 px read as a staircase with the white swapping sides): at each jog the
    two rows either side of it get one more gold pixel toward the other run, so the line steps through a 4 px
    bridge, and the white core stays in the middle of the gold; the tip is a 1 px white point on a full 3 px line
    (r23's tip narrowed to white + gold on one side, a notch)."""
    narrow, p = key
    rows = []
    for y in range(8):
        c = p[y + 1]
        if tip and y == 0:
            px = {c: 12}
        elif tip and y == 1 and not narrow:
            # art r33 ("tip jog / blunt cap", 2/3): a 2 px row under the point, its gold on the side the line
            # continues to, so the tip tapers 1-2-3 instead of capping a bridged 3-4 px row
            px = {c: 12, c + (-1 if p[y + 2] < c else 1): 13}
        elif narrow:
            px = {c: 12, c + 1: 13}
        else:
            px = {c - 1: 13, c: 12, c + 1: 13}
            if bridge:
                for n in (p[y], p[y + 2]):
                    if n != c and not (tip and y == 2):
                        px.setdefault(c + 2 * (1 if n > c else -1), 13)
        lo, hi = min(px), max(px)
        px[lo - 1] = INK
        px[hi + 1] = INK
        rows.append(px)
    return rows


def _pattern_fit(p, tip):
    for bridge in ((False,) if p[0] else (True, False)):
        rows = _pattern_rows(p, tip, bridge)
        lo = min(min(r) for r in rows)
        hi = max(max(r) for r in rows)
        if hi - lo <= 7:
            return rows, (7 - hi - lo) // 2
    raise AssertionError(p)


def exact_patterns(tip=False):
    pats = []
    for a in EXACT_LEANS:
        ta = math.tan(math.radians(a))
        n = hand_n(a)
        for i in ((n - 1,) if tip else range(n - 1)):
            p = (a in NARROW_LEANS, _seg_key(HAND_R0 + 8 * i, ta))
            if (tip or p[0] or any(p[1])) and p not in pats:
                pats.append(p)
    assert len(pats) <= len(EXACT_TIP_TILES if tip else EXACT_TILES), len(pats)
    return pats


def pattern_xc(p, tip=False):
    """The bottom row's centre column in a pattern tile (the line, bridges and ink kept inside 8 px)."""
    return _pattern_fit(p, tip)[1]


def pattern_tile(p, tip=False):
    """8x8: pattern p drawn (_pattern_rows), placed by pattern_xc."""
    rows, xc = _pattern_fit(p, tip)
    px = [[0] * 8 for _ in range(8)]
    for y, r in enumerate(rows):
        for x, col in r.items():
            px[y][x + xc] = col
    return _lit_edge(px)


HAND_SEGS = 10          # segments a row holds (HAND_L / 8)
HAND_ROW = 2 + 2 * HAND_SEGS


def hand_n(a):
    return max(1, int(round(HAND_L * math.cos(math.radians(a)) / 8)))


def hand_tab():
    """Per lean a = -HAND_AMAX..HAND_AMAX degrees (row a + HAND_AMAX, HAND_ROW bytes): n segments, then per segment
    its OBJ tile and that tile's x offset from the hub (signed byte), HAND_SEGS of them, then the tip glint's x offset
    from the tip tile. Segment i's top is HAND_R0 + 8 * (i + 1) px above the hub. Away from XII each segment's
    slope is where the true line crosses its bottom and top edges (rounded), so the segments join with no jogs;
    near XII (EXACT_A) they are the true line row by row (exact_patterns)."""
    pats = exact_patterns()
    out = bytearray()
    for a in range(-HAND_AMAX, HAND_AMAX + 1):
        ta = math.tan(math.radians(a))
        n = hand_n(a)
        row = [n]
        assert n <= HAND_SEGS
        for i in range(HAND_SEGS):
            u = HAND_R0 + 8 * i
            B = int(round(-u * ta))
            T = int(round(-(u + 8) * ta))
            k = max(-KMAX, min(KMAX, B - T))
            tile = (PEND_TILE if i == n - 1 else ROD_TILE) + k + KMAX
            off = B - hand_xb(k)
            if a in EXACT_LEANS and i < n:
                c = _seg_cols(u, ta)
                p = (a in NARROW_LEANS, _seg_key(u, ta))
                if i == n - 1:                            # the tip: a true-line pattern with its point
                    tile = EXACT_TIP_TILES[exact_patterns(True).index(p)]
                    off = c[7] - pattern_xc(p, True)
                elif p[0] or any(p[1]):
                    tile = EXACT_TILES[pats.index(p)]
                    off = c[7] - pattern_xc(p)
                else:
                    tile = ROD_TILE + KMAX
                    off = c[7] - hand_xb(0)
            if i == n - 1:
                # the glint centred on the point (glint tile centre 3,3; r19: 1-3 px clear of it read as floating)
                if a in EXACT_LEANS:
                    pc = pattern_xc((a in NARROW_LEANS, _seg_key(u, ta)), True) + (c[0] - c[7])
                else:
                    pc = hand_xb(k) - 7.5 * k / 8.0
                glint = int(round(pc - 3))
            row += [tile, off & 0xFF]
        out += bytes(row + [glint & 0xFF])
    return bytes(out)


def exact_chr(tip=False):
    out = bytearray()
    pats = exact_patterns(tip)
    for j in range(len(EXACT_TIP_TILES if tip else EXACT_TILES)):
        t = pattern_tile(pats[j], tip) if j < len(pats) else [[0] * 8 for _ in range(8)]
        out += gfx.encode_tile([t[y][x] for y in range(8) for x in range(8)], 4)
    return bytes(out)


def hour_ks():
    return sorted({int(round(8 * math.tan(math.radians(a)))) for a in range(HOUR_MIN, HOUR_MAX + 1)})


def hour_body(u, v):
    """The hour hand in its own space: u px above the hub, v px across (negative: its left). Returns a
    palette index or 0. Art r17 (at XII "one striped obelisk", the hour hand "a tombstone", fifth round): a
    classic spade hand, a slim bronze shaft and a broad spade head (19 px across) near its point, so the head
    stands well out on both sides of the gold minute hand; no hole. About 60% of the minute hand's length."""
    top = HOUR_R0 + 8 * HOUR_ROWS - 1                     # the point
    hc = top - 13                                         # the spade's widest line
    if u < HOUR_R0 or u > top:
        return 0
    sh, hd = 4.6, HOUR_HEAD
    if u <= hc - 9:
        half = sh                                         # the shaft (r17 A/B: wider than the minute hand, so the
                                                          # hand keeps its silhouette at XII)
    elif u <= hc:
        half = sh + (hd - sh) * ((u - (hc - 9)) / 9.0) ** 0.7               # the spade swelling out
    else:
        half = hd * (top - u) / (top - hc)                # to the point
    if abs(v) > half:
        return 0
    # art r19 tried a light copper spade (won a mock A/B on the dark face 3/3, lost in game 0/3: salmon sat too
    # close in value to the gold minute hand on the lit dial), so the maroon stays
    if v < -half + 1.2:
        return 14                                         # lit bronze edge
    if v > half - 1.2:
        # art r18: the head is rimmed in bronze on both sides, so it reads as one plate behind the minute hand
        # art r27: the shaft's dark edge (colour 8, a slate) read as navy notches on the maroon; the body runs to the ink
        return 14 if u > hc - 9 else 5
    return 5                                              # maroon body


# Art r20 slotted the upright spade so the minute hand lay in it at Tock: still one striped pillar at 1x (r21, 3/3),
# and the slot stayed on after the minute hand left (a black sheath). Art r21 changed the premise instead: the two
# hands never share an axis (the hour hand rests at 15, the minute hand passes it in the Tick-Tock snap, and the
# hour hand reaches XII only on the last minute of the run, as the dial blooms).


def hour_strip(i, k):
    """24x8: hour row i (its top HOUR_R0 + 8 * (i + 1) px above the hub) at slope k: three tiles."""
    def m(x, y):
        u = HOUR_R0 + 8 * i + 7.5 - y
        # art r32 ("ragged right-edge notches", 3/3): each row shifts by a whole pixel, so both edges step
        # together (runs of 4 at k 2, a straight strip at k 1) and the width never wobbles
        v = x - 11.5 - math.floor((y - 3.5) * k / 8.0 + 0.5)
        return hour_body(u, v)
    px = [[m(x, y) for x in range(24)] for y in range(8)]
    out = [r[:] for r in px]
    for y in range(8):
        for x in range(24):
            if px[y][x]:
                continue
            if any(m(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = INK
    return [[r[0:8] for r in out], [r[8:16] for r in out], [r[16:24] for r in out]]


def hour_tab():
    """Per lean a = HOUR_MIN..HOUR_MAX (row a - HOUR_MIN): the strip set (index into hour_ks), then per row
    the left tile's x offset from the hub (signed byte)."""
    ks = hour_ks()
    out = bytearray()
    for a in range(HOUR_MIN, HOUR_MAX + 1):
        ta = math.tan(math.radians(a))
        k = int(round(8 * ta))
        row = [ks.index(k)]
        # art r32: the rows step by exactly k (the strips' own slope), from the true lean at the bottom row, so
        # no strip joint jogs a pixel (round(-yc * ta) per row did, at 15 every few rows)
        # art r33 (the hands 1 px apart by the hub at Tick and Tock, 2/3): the spade turns about a point 4 px below
        # the hub, so at rest it stands 2 px further off the minute hand at XII (and still meets XII at lean 0)
        off0 = int(round(-(HOUR_R0 + 8) * ta - 11.5))
        for i in range(HOUR_ROWS):
            row.append((off0 - k * i) & 0xFF)
        out += bytes(row)
    return bytes(out)


def glint_tiles():
    """8x8 x2: the warm glint at the minute hand's tip as it lands (r15: no beat accent), big then small. Art r20
    tried a round flare in place of the star: lost the blind A/B 0/3 (the star reads as the deliberate shine)."""
    big = [[0] * 8 for _ in range(8)]
    for t in range(-3, 4):
        c = 12 if abs(t) < 2 else 13           # r18: gold highlight only
        big[3 + t][3] = big[3][3 + t] = c
    for d in (-1, 1):
        big[3 + d][3 + d] = big[3 + d][3 - d] = 13
    small = [[0] * 8 for _ in range(8)]
    for t in range(-1, 2):
        small[3 + t][3] = small[3][3 + t] = 13
    small[3][3] = 12
    return [big, small]


def hand_chr():
    out = bytearray()
    for tip in (False, True):
        for k in range(-KMAX, KMAX + 1):
            t = hand_tile(k, tip)
            out += gfx.encode_tile([t[y][x] for y in range(8) for x in range(8)], 4)
    return bytes(out)


def hour_chr():
    out = bytearray()
    for k in hour_ks():
        for i in range(HOUR_ROWS):
            for t in hour_strip(i, k):
                out += gfx.encode_tile([t[y][x] for y in range(8) for x in range(8)], 4)
    for t in glint_tiles():
        out += gfx.encode_tile([t[y][x] for y in range(8) for x in range(8)], 4)
    return bytes(out)


def tile_px(tile):
    """The pixels of a minute-hand OBJ tile, by its tile number (HandTab)."""
    if tile in EXACT_TIP_TILES:
        pats = exact_patterns(True)
        j = EXACT_TIP_TILES.index(tile)
        return pattern_tile(pats[j], True) if j < len(pats) else [[0] * 8 for _ in range(8)]
    if tile in EXACT_TILES:
        pats = exact_patterns()
        j = EXACT_TILES.index(tile)
        return pattern_tile(pats[j]) if j < len(pats) else [[0] * 8 for _ in range(8)]
    if tile >= ROD_TILE:
        return hand_tile(tile - ROD_TILE - KMAX)
    return hand_tile(tile - PEND_TILE - KMAX, True)


def hands_preview(path, pairs=((30, 10), (23, 7), (15, 5), (0, 0), (-18, -6), (-30, -10))):
    """The two hands at a few leans over the dial's black, 4x (for checking by eye)."""
    from PIL import Image
    sys.path.insert(0, HERE)
    import sprites
    pal = sprites.PALETTES[0]
    W = 120
    img = Image.new('RGB', (W * len(pairs), 130), (40, 30, 20))
    ks = hour_ks()
    ht, mt = hour_tab(), hand_tab()
    for j, (ma, ha) in enumerate(pairs):
        hx, hy = j * W + 60, 125
        R_ = HOUR_ROWS + 1
        row = ht[(ha - HOUR_MIN) * R_:(ha - HOUR_MIN) * R_ + R_]
        kk = ks[row[0]]
        draws = []
        r = mt[(ma + HAND_AMAX) * HAND_ROW:(ma + HAND_AMAX) * HAND_ROW + HAND_ROW]
        for i in range(r[0]):
            off = r[2 + 2 * i] - 256 if r[2 + 2 * i] > 127 else r[2 + 2 * i]
            draws.append((tile_px(r[1 + 2 * i]), hx + off, hy - HAND_R0 - 8 * (i + 1)))
        for i in range(HOUR_ROWS):
            off = row[1 + i] - 256 if row[1 + i] > 127 else row[1 + i]
            for j, t in enumerate(hour_strip(i, kk)):
                draws.append((t, hx + off + 8 * j, hy - HOUR_R0 - 8 * (i + 1)))
        for t, x0, y0 in draws:                         # minute first = in front (lower OAM index)
            for y in range(8):
                for x in range(8):
                    if t[y][x] and 0 <= x0 + x < img.width and 0 <= y0 + y < img.height:
                        if img.getpixel((x0 + x, y0 + y)) == (40, 30, 20):
                            img.putpixel((x0 + x, y0 + y), pal[t[y][x]])
    img.resize((img.width * 4, img.height * 4), Image.NEAREST).save(path)


def chr_bytes():
    bob = bob_pixels()
    out = bytearray()
    for ty in range(4):
        for tx in range(4):
            out += gfx.encode_tile([bob[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)], 4)
    for k in range(-KMAX, KMAX + 1):
        t = rod_tile(k)
        out += gfx.encode_tile([t[y][x] for y in range(8) for x in range(8)], 4)
    for t in bracket_tiles() + shadow_tiles():
        out += gfx.encode_tile([t[y][x] for y in range(8) for x in range(8)], 4)
    return bytes(out)


def shadow_tiles():
    """16x8, two tiles: the bob's shadow on the floor (art r4: the danger zone reads), a dithered ink
    ellipse, solid in its middle."""
    px = [[0] * 16 for _ in range(8)]
    for y in range(8):
        for x in range(16):
            e = ((x - 7.5) / 7.5) ** 2 + ((y - 3.5) / 3.2) ** 2
            if e <= 0.35 or (e <= 1 and (x + y) % 2 == 0):
                px[y][x] = INK
    return [[r[0:8] for r in px], [r[8:16] for r in px]]


def bracket_tiles():
    """16x8, two tiles: the iron bracket bolted to the ledge face that holds the pivot pin (brass,
    lit upper left), ink outline."""
    px = [[0] * 16 for _ in range(8)]
    for y in range(1, 7):
        for x in range(1, 15):
            px[y][x] = 9 if y > 4 else 11                  # dark iron plate, darker lower edge
    for x in range(1, 15):
        px[1][x] = 13
    for (bx, by) in ((3, 3), (12, 3)):                    # bolts
        px[by][bx] = 13
        px[by + 1][bx] = 1
    for y in range(2, 7):                                  # the pin's boss
        for x in range(6, 10):
            px[y][x] = 14 if (x < 8 and y < 5) else 8
    px[2][6] = px[2][9] = 11
    out = [row[:] for row in px]
    for y in range(8):
        for x in range(16):
            if px[y][x] == 0 and any(0 <= y + dy < 8 and 0 <= x + dx < 16 and px[y + dy][x + dx]
                                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = INK
    return [[r[0:8] for r in out], [r[8:16] for r in out]]


def preview(path):
    from PIL import Image
    sys.path.insert(0, HERE)
    import sprites
    pal = sprites.PALETTES[0]
    img = Image.new('RGB', (400, 260), (16, 12, 24))
    bob = bob_pixels()
    for i, p in enumerate(range(0, 128, 16)):
        th = math.radians(THETA) * math.sin(p * 2 * math.pi / 256)
        bx = 200 + L * math.sin(th) * 0.6
        by = 220 - L * (1 - math.cos(th)) * 0.6
        for y in range(32):
            for x in range(32):
                if bob[y][x]:
                    img.putpixel((int(bx - 16 + x), int(by - 16 + y)), pal[bob[y][x]])
    img.resize((800, 520), Image.NEAREST).save(path)


# Art r29 (a dark 8x8 notch by the XII lamp stayed unlit in the bloom): the heart's palette 7 (Tileset.unify, the
# tiles that mix the dial with the stands, the chair or the wall) holds copies of the dial's colours, and their slots
# move whenever any mixed tile changes (r29's 1 px lamp shift swapped 112+7 and 112+8, so the gold copies stopped
# blooming and the stands' dark outline bloomed instead). So the bloom table is built here from the tileset's own
# palette: each dial colour of palette 6, then every palette 7 slot holding the same colour, then, for a dial colour
# with no exact copy, the nearest palette 7 colour within one step a channel (the chapter band's (5,4,4) lands on
# (5,3,3) in the mixed tiles: the notch). BL_SNAP holds 12 rows (clk_tbl's 32 bytes, BL_HIST after them).
BLOOM_ROWS = [(11, 0, 15, 3),        # the hub halo and minute track (slot, ring, reach in sixteenths, BloomTgt row)
              (10, 1, 13, 0),        # the sunburst
              (9, 2, 12, 0),         # the chapter ring band
              (6, 3, 14, 0),         # the bars, numerals, bezel
              (7, 3, 16, 0),
              (8, 3, 5, 0)]          # the face's ground, a little
BLOOM_MAX = 12


def bloom_tab(pal_path=os.path.join(ROOT, 'build', 'gfx', 'ts_clock_face.pal')):
    import struct
    d = open(pal_path, 'rb').read()
    v = struct.unpack('<%dH' % (len(d) // 2), d)
    p6, p7 = v[5 * 16:6 * 16], v[6 * 16:7 * 16]        # the file holds CGRAM palettes 1-7
    rgb = lambda c: (c & 31, (c >> 5) & 31, (c >> 10) & 31)
    rows, used = [], set()
    for (slot, ring, reach, tgt) in BLOOM_ROWS:
        rows.append((96 + slot, ring, reach, tgt))
        copies = [j for j in range(1, 16) if p7[j] == p6[slot] and j not in used]
        if not copies:
            c = rgb(p6[slot])
            near = [j for j in range(1, 16) if j not in used and max(abs(a - b) for a, b in zip(rgb(p7[j]), c)) <= 1]
            copies = near[:1]
        for j in copies:
            used.add(j)
            rows.append((112 + j, ring | 0x80, reach, tgt))     # art r31: bit 7 = start from the row above's colour
    assert len(rows) <= BLOOM_MAX, f'bloom table {len(rows)} rows > {BLOOM_MAX} (BL_SNAP)'
    return rows


def main():
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)

    def db(data, per=32):
        return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per]) for i in range(0, len(data), per))
    ch = chr_bytes()
    L_ = ['; generated by tools/art/clockfx_art.py (the Deep Clock field effects; clockfx.asm)',
          f'PEND_L = {L}',
          'PendTab:', db(pend_tab()),
          f'PEND_CHR_BOB = {16 * 32}', f'PEND_CHR_ROD = {(2 * KMAX + 1) * 32 + 128}', f'PEND_KMAX = {KMAX}',
          'PendChr:', db(ch),
          f'HAND_AMAX = {HAND_AMAX}', f'HAND_R0 = {HAND_R0}', f'HAND_ROW = {HAND_ROW}', 'HandTab:', db(hand_tab(), HAND_ROW), 'HandChr:', db(hand_chr()),
          f'HOUR_MIN = {HOUR_MIN}', f'HOUR_MAX = {HOUR_MAX}', f'HOUR_ROWS = {HOUR_ROWS}',
          f'HOUR_R0 = {HOUR_R0}', f'HOUR_NK = {len(hour_ks())}',
          'HourTab:', db(hour_tab(), HOUR_ROWS + 1), 'HourChr:', db(hour_chr()),
          f'HAND_XN = {len(EXACT_TILES)}', 'HandXChr:', db(exact_chr()), 'HandXTipChr:', db(exact_chr(True))]
    bt = bloom_tab()
    L_ += [f'BLOOM_N = {len(bt)}', 'BloomTab:'] + [f' .db {a}, {b}, {c}, {d}' for (a, b, c, d) in bt]
    skip = [1 if any(r[0] == i for r in bt) else 0 for i in range(128)]      # art r31: FadeEmberPale's BG pass skips these
    L_ += ['BloomSkip:', db(bytes(skip))]
    open(os.path.join(out, 'clockfx.asm'), 'w').write('\n'.join(L_) + '\n')
    preview(os.path.join(out, 'clockfx_bob.png'))
    hands_preview(os.path.join(out, 'clockfx_hands.png'))
    print(f'clockfx: pendulum {len(ch)} bytes of tiles')


if __name__ == '__main__':
    main()
