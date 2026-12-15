#!/usr/bin/env python3
"""PLACEHOLDER Mode 7 clock face for the Warden's phase 2 (battle/bt_mode7.asm, picture 1).

build.py runs this only while tools/art/m7_clock.py (the Deep Clock art thread's painted face) does not
exist; both write build/gfx/m7_clock.asm with the same labels and colour plan, so the real face drops in.

Writes build/gfx/m7_clock.asm (bank $EB):
  M7CLOCK_TILES  unique 8x8 chars (char 0 blank)
  M7ClockChr     chars, 64 bytes each (one byte a pixel)
  M7ClockMap     16x16 tile numbers (placed at plane tiles 40-55 like the Argus)
  M7ClockPal     colours 16-127 (224 bytes), lit gold
  M7ClockPalDark the same colours, the stopped dark face
and build/gfx/m7_clock_ph.png (preview).

Colour plan (as the Argus's segments, so the battle's flash/fade work per enemy slot):
  17-31 hands and boss (enemy slot 0, BG palette 1), 33-47 numerals (slot 1), 49-63 the minute track
  (slot 2), 65-79 enamel (slot 3), 81-95 bezel and 97-111 rim (never touched).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import m7_argus  # noqa: E402

SIZE = 128
BRASS = [(34, 22, 12), (62, 40, 18), (94, 62, 24), (128, 90, 36), (164, 124, 52), (200, 160, 80),
         (230, 198, 122), (252, 232, 176)]
ENAMEL = [(150, 140, 120), (176, 166, 144), (200, 190, 166), (222, 212, 188), (238, 230, 206), (248, 244, 226)]
IRON = [(14, 12, 18), (28, 26, 34), (46, 44, 54), (70, 66, 78), (98, 94, 108)]
INK = [(18, 14, 20), (40, 30, 34), (70, 52, 44)]
H0, N0, T0, E0, B0, R0 = 17, 33, 49, 65, 81, 97


def palette():
    pal = [(0, 0, 0)] * 128
    for i, c in enumerate(BRASS + [(255, 240, 190)]):
        pal[H0 + i] = c                         # hands and hub
    for i, c in enumerate(INK + BRASS[:4]):
        pal[N0 + i] = c                         # numerals
    for i, c in enumerate(INK + BRASS[2:6]):
        pal[T0 + i] = c                         # minute track
    for i, c in enumerate(ENAMEL):
        pal[E0 + i] = c
    for i, c in enumerate(BRASS):
        pal[B0 + i] = c
    for i, c in enumerate(IRON):
        pal[R0 + i] = c
    return pal


def dark(pal):
    return [(r // 4, g // 4, b // 3) for (r, g, b) in pal]


def draw():
    img = np.zeros((SIZE, SIZE), dtype=np.uint8)
    c = (SIZE - 1) / 2
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            a = (math.degrees(math.atan2(-dy, dx)) + 360) % 360
            light = (-dx - dy) / (r + 1e-6)          # lit from the upper left
            if r > 63:
                continue
            if r > 59:
                img[y, x] = R0 + int(2 + 2 * light)
            elif r > 54:
                img[y, x] = B0 + int(3.5 + 3.5 * light)
            elif r > 46:
                ticks = (a + 3) % 6 < 1.2
                hour = (a + 3) % 30 < 2.5
                if hour:
                    img[y, x] = T0 + 0
                elif ticks and r < 51:
                    img[y, x] = T0 + 1
                else:
                    img[y, x] = E0 + int(3 + 2 * light * (r / 54))
            else:
                img[y, x] = E0 + int(3 + 1.5 * light * (r / 54))
    # twelve hour marks as numeral blocks (placeholder: bars, a double bar at XII)
    for k in range(12):
        ang = math.radians(90 - 30 * k)
        for s in range(35, 44):
            for off in ((0,) if k else (-2.5, 2.5)):
                for wv in (-1, 0, 1):
                    px = c + s * math.cos(ang) - (off + wv) * math.sin(ang)
                    py = c - s * math.sin(ang) - (off + wv) * math.cos(ang)
                    img[int(round(py)), int(round(px))] = N0 + (1 if wv else 0)
    # hands: hour to about ten, minute to two (the clock stopped at ten to two), and the hub
    for ang, ln, wd in ((math.radians(150), 26, 3), (math.radians(30), 40, 2)):
        for s in np.arange(-6, ln, 0.5):
            for wv in np.arange(-wd, wd + 0.5, 0.5):
                px = c + s * math.cos(ang) - wv * math.sin(ang)
                py = c - s * math.sin(ang) - wv * math.cos(ang)
                img[int(round(py)), int(round(px))] = H0 + (6 if wv < 0 else 3)
    for y in range(SIZE):
        for x in range(SIZE):
            r = math.hypot(x - c, y - c)
            if r < 6:
                img[y, x] = H0 + (8 if r < 2 else 5 if (x - c) + (y - c) < 0 else 2)
    return img


def placeholder(art):
    """An enemy picture for 'm7:face': empty, with the hands' colour segment as its palette."""
    import gfx
    pal = palette()
    return dict(tiles=bytes(32), map=[0xFFFF] * 64, w=8, h=8,
                pal=gfx.palette_bytes(pal[16:32]), ntiles=1)


def main():
    import gfx
    img = draw()
    pal = palette()
    tiles, mp = m7_argus.to_tiles(img)
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)

    def db(data, per=32):
        return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per]) for i in range(0, len(data), per))
    L = ['; generated by tools/art/m7_clock_ph.py (placeholder face)', '.org $EB8000',
         f'M7CLOCK_TILES = {len(tiles)}', 'M7ClockChr:', db(b''.join(tiles)), 'M7ClockMap:', db(bytes(mp)),
         'M7ClockPal:', db(gfx.palette_bytes(pal[16:128])), 'M7ClockPalDark:', db(gfx.palette_bytes(dark(pal)[16:128]))]
    open(os.path.join(out, 'm7_clock.asm'), 'w').write('\n'.join(L) + '\n')
    try:
        from PIL import Image
        Image.fromarray(np.array(pal, dtype=np.uint8)[img], 'RGB').resize((256, 256), Image.NEAREST).save(
            os.path.join(out, 'm7_clock_ph.png'))
    except ImportError:
        pass
    print(f'm7 clock (placeholder): {len(tiles)} tiles')


if __name__ == '__main__':
    main()
