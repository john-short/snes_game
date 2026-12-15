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


# Ch8 art r14 ("the turn is never seen", third round): the finale's minute hand is a sprite that sweeps on
# screen (clockfx.asm HandFrame). It hangs from the hub at HAND_R0 px and runs HAND_L px, leaning HAND_AMAX
# degrees left at most (XI is 30). Segments are 8 rows tall; its tiles reuse the rod's slopes, wider.
HAND_AMAX = 42
HAND_R0 = 24
HAND_L = 90


def hand_tile(k, tip=False):
    """8x8: the minute hand crossing the tile with slope k px per 8 rows (positive: bottom further right):
    3 px of gold (lit left edge), ink both sides. The tip tile narrows to a point at its top."""
    px = [[0] * 8 for _ in range(8)]
    for y in range(8):
        x0 = 3.5 + (y - 3.5) * k / 8.0
        half = 1.5 if not tip else min(1.5, 0.25 + y * 0.32)
        for x in range(8):
            t = x - x0
            if abs(t) <= half:
                px[y][x] = 2 if t < -half + 1 else 13
            elif abs(t) <= half + 1 and (abs(k) < 6 or tip):
                px[y][x] = INK
        if tip and y == 0:
            for x in range(8):
                if px[y][x] == 0 and 0 <= x < 8 and abs(x - x0) < 1:
                    px[y][x] = INK
    return px


def hand_tab():
    """Per lean a = 0..HAND_AMAX degrees (left): n segments, tile k + KMAX, then per segment its tile's
    x offset from the hub (signed byte), up to 16. Segment i's top is HAND_R0 + 8 * (i + 1) px above the hub."""
    out = bytearray()
    for a in range(HAND_AMAX + 1):
        ta = math.tan(math.radians(a))
        n = max(1, int(round(HAND_L * math.cos(math.radians(a)) / 8)))
        k = max(-KMAX, min(KMAX, int(round(8 * ta))))
        row = [n, k + KMAX]
        for i in range(16):
            yc = HAND_R0 + 8 * i + 4                        # the segment's middle, px above the hub
            row.append(int(round(-yc * ta - 3.5)) & 0xFF)
        out += bytes(row)
    return bytes(out)


def hand_chr():
    out = bytearray()
    for tip in (False, True):
        for k in range(-KMAX, KMAX + 1):
            t = hand_tile(k, tip)
            out += gfx.encode_tile([t[y][x] for y in range(8) for x in range(8)], 4)
    return bytes(out)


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
          f'HAND_AMAX = {HAND_AMAX}', 'HandTab:', db(hand_tab(), 18), 'HandChr:', db(hand_chr())]
    open(os.path.join(out, 'clockfx.asm'), 'w').write('\n'.join(L_) + '\n')
    preview(os.path.join(out, 'clockfx_bob.png'))
    print(f'clockfx: pendulum {len(ch)} bytes of tiles')


if __name__ == '__main__':
    main()
