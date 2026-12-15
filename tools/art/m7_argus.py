#!/usr/bin/env python3
"""The Argus on Mode 7: the great lens of Fort Corvane, drawn as one 128x128
8bpp picture for the Mode 7 plane (battle/bt_mode7.asm turns and zooms it).

Run: python3 tools/art/m7_argus.py   (build.py runs it)
Writes build/gfx/m7.asm (bank $E0):
  M7ArgusChr  ntiles * 64 bytes, one byte a pixel (Mode 7 "char" bytes)
  M7ArgusMap  16x16 tile numbers (placed at plane tiles 40-55, 40-55)
  M7ArgusPal  colours 16-127 (224 bytes), loaded over CGRAM 16-127
  M7Sin       256 signed words: sin(a * 2 pi / 256) * 256
  BeamCot     128 signed words for the yard searchlight (field/beam.asm)
  M7TurretHdma  HDMA ch3 table (WH0-WH3 per line): the turret that holds the
              lens, as a colour-window silhouette over the sky (bt_mode7.asm)
  M7WedgeHdma   the same for the lens's beam: a cone from the lens to the right
and build/gfx/m7_argus.png (preview, plus the picture turned and zoomed).

Colour plan (the battle code relies on it):
  17-31  the glass and the lamp: the Argus (enemy slot 0, BG palette 1). The
         battle's hit flash and death fade work on palette 1, so the lens
         flashes white when hit with no extra code.
  33-47, 49-63, 65-79  the three brass shutters, one per enemy slot 1-3 (BG
         palettes 2-4): a shutter flashes when hit and goes dark when broken.
  81-95, 97-111  the iron frame and the brass ring (never touched).
The enemy pictures 'm7:lens' and 'm7:shutter' are empty placeholders whose
16-colour palettes are these segments (enemy_gfx.py asks placeholder()).
Colours 0-15 stay free for the text layer under the mode split.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402

SIZE = 128
PLANE_T0 = 40                 # picture at plane tiles 40-55 (pixels 320-447): row 0 of the plane stays empty
CENTRE = PLANE_T0 * 8 + 64    # plane pixel of the lens centre (M7X / M7Y)

GLASS = [(10, 30, 44), (16, 46, 62), (24, 64, 82), (36, 86, 104), (52, 110, 126), (72, 136, 148),
         (98, 164, 170), (130, 192, 192), (168, 218, 212), (206, 238, 228), (240, 252, 242),
         (255, 240, 182), (255, 216, 124), (244, 170, 72), (255, 255, 255)]
BRASS = [(34, 22, 12), (62, 40, 18), (94, 62, 24), (128, 90, 36), (164, 124, 52), (200, 160, 80),
         (230, 198, 122), (252, 232, 176), (20, 14, 10)]
IRON = [(12, 12, 18), (24, 26, 34), (40, 44, 54), (60, 66, 78), (86, 94, 108), (118, 126, 138),
        (160, 166, 176), (204, 208, 214)]
RING = [(52, 34, 16), (84, 58, 24), (122, 88, 36), (162, 124, 56), (202, 166, 92), (236, 210, 140)]

G0, S0, I0, R0 = 17, 33, 81, 97      # first index of each group (shutter k adds 16 * k)
SHUTTERS = (90, 210, 330)            # plate centres (degrees, counter-clockwise from the right)
SHUTTER_HALF = 23                    # half-width in degrees


def palette():
    """CGRAM 0-127 as (r, g, b); 0-15 are left black (the text layer owns them)."""
    pal = [(0, 0, 0)] * 128
    for i, c in enumerate(GLASS):
        pal[G0 + i] = c
    for k in range(3):
        for i, c in enumerate(BRASS):
            pal[S0 + 16 * k + i] = c
    for i, c in enumerate(IRON):
        pal[I0 + i] = c
    for i, c in enumerate(RING):
        pal[R0 + i] = c
    return pal


def ang_diff(a, b):
    return (a - b + 180) % 360 - 180


def draw():
    c = (SIZE - 1) / 2
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(float)
    dx, dy = xx - c, c - yy
    r = np.hypot(dx, dy)
    th = np.degrees(np.arctan2(dy, dx)) % 360
    img = np.zeros((SIZE, SIZE), dtype=np.int32)
    light = np.cos(np.radians(th - 135))          # lit from the upper left

    # ---- the lamp ----
    core = r < 9
    t = np.clip(r / 9, 0, 1)
    img[core] = np.where(t[core] < 0.35, G0 + 14, np.where(t[core] < 0.6, G0 + 11,
                                                           np.where(t[core] < 0.85, G0 + 12, G0 + 13)))
    # ---- the glass: 8 panels of Fresnel prisms ----
    glass = (r >= 9) & (r < 45)
    band_w = 4.5
    tb = ((r - 9) % band_w) / band_w                 # 0 at a prism's inner edge
    band = np.floor((r - 9) / band_w)
    panel = np.floor(((th + 22.5) % 360) / 45)
    shade = 9.2 - band * 0.62 - tb * 3.2 + (panel % 2) * 0.9 + light * 0.9
    spec = (ang_diff(th, 128) > -16) & (ang_diff(th, 128) < 16) & (r > 14) & (r < 38)
    shade = shade + spec * (2.4 - np.abs(ang_diff(th, 128)) / 10)
    shade = np.clip(np.round(shade), 0, 10).astype(int)
    img[glass] = G0 + shade[glass]
    seam = glass & (np.abs(ang_diff((th % 45) + 22.5, 22.5 + 22.5)) * np.radians(1) * r < 0.85)
    img[seam] = I0 + 1 + (light[seam] > 0.3)
    burner = (r >= 9) & (r < 10.5)
    img[burner] = I0 + 2
    # ---- the iron ring ----
    iron = (r >= 45) & (r < 49.5)
    ish = 3 + light * 1.6 - (r - 47.2) * 0.45 * np.sign(light + 0.01)
    img[iron] = I0 + np.clip(np.round(ish[iron]), 1, 6).astype(int)
    for a in range(0, 360, 15):
        rx, ry = c + 47.2 * math.cos(math.radians(a)), c - 47.2 * math.sin(math.radians(a))
        d = np.hypot(xx - rx, yy - ry)
        img[d < 1.3] = I0 + 6
        img[(d >= 1.3) & (d < 1.9) & iron] = I0 + 1
    # ---- the brass ring with engraved ticks ----
    ring = (r >= 49.5) & (r < 62.5)
    rsh = 2.6 + light * 1.7 + np.where(r > 60.5, -1.2, 0) + np.where(r < 50.5, -0.8, 0)
    rsh = np.clip(np.round(rsh), 0, 5).astype(int)
    img[ring] = R0 + rsh[ring]
    tick = ring & (r > 55) & (r < 60) & (np.abs(ang_diff(th % 10 + 5, 10)) * np.radians(1) * r < 0.55)
    img[tick] = R0 + 0
    # mounting struts between the shutters
    for a in (30, 150, 270):
        strut = (r >= 58) & (r < 64) & (np.abs(ang_diff(th, a)) * np.radians(1) * r < 3.2)
        img[strut] = I0 + np.clip(np.round(3 + light[strut] * 2), 1, 6).astype(int)
    # ---- asymmetric marks, so the turn reads (Ch5 review r1): a crack across
    # the lower-left glass, a soot streak, a maker's plate on the ring and two
    # lost rivets on the iron ring ----
    rng = np.random.RandomState(5)
    pts, ang, rad = [], 205.0, 11.0
    while rad < 45:
        pts.append((rad, ang))
        rad += 2.2
        ang += rng.uniform(-4.5, 6.0)
    for (r0, a0), (r1, a1) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 8):
            rr, aa = r0 + (r1 - r0) * t, math.radians(a0 + (a1 - a0) * t)
            px, py = c + rr * math.cos(aa), c - rr * math.sin(aa)
            dd = np.hypot(xx - px, yy - py)
            img[(dd < 0.75) & glass] = I0 + 0
            img[(dd >= 0.75) & (dd < 1.4) & glass & (yy < py)] = G0 + 9
    for (r0, a0) in pts[5::4]:                                     # short side splinters
        for t in np.linspace(0, 1, 5):
            aa = math.radians(a0 + 2 + t * 10)
            rr = r0 + t * 3
            px, py = c + rr * math.cos(aa), c - rr * math.sin(aa)
            img[(np.hypot(xx - px, yy - py) < 0.6) & glass] = I0 + 0
    soot = glass & (np.abs(ang_diff(th, 300)) < 9) & (r > 20) & (r < 44)
    img[soot] = np.maximum(G0, img[soot] - 3)
    plate = (r >= 51) & (r < 60) & (np.abs(ang_diff(th, 52)) * np.radians(1) * r < 6)
    img[plate] = I0 + 5
    img[plate & ((r < 52) | (r > 59) | (np.abs(ang_diff(th, 52)) * np.radians(1) * r > 5))] = I0 + 2
    img[plate & (np.abs(r - 55.5) < 0.6) & (np.abs(ang_diff(th, 52)) * np.radians(1) * r < 3.5)] = I0 + 1
    for a in (195, 240):
        rx, ry = c + 47.2 * math.cos(math.radians(a)), c - 47.2 * math.sin(math.radians(a))
        d = np.hypot(xx - rx, yy - ry)
        img[(d < 1.9) & iron] = I0 + 1
    # ---- the three brass shutters ----
    for k, a in enumerate(SHUTTERS):
        base = S0 + 16 * k
        d = ang_diff(th, a)
        plate = (r >= 43.5) & (r < 62) & (np.abs(d) < SHUTTER_HALF)
        edge = plate & ((r < 44.7) | (r > 60.8) | (np.abs(d) > SHUTTER_HALF - 1.6))
        ps = 4.2 + light * 1.6 + (r - 52) * 0.08 - np.abs(d) / SHUTTER_HALF * 0.9
        img[plate] = base + np.clip(np.round(ps[plate]), 1, 7).astype(int)
        img[edge] = base + 0
        for lr in (49.0, 53.0, 57.0):                   # louvre slats
            sl = plate & ~edge & (np.abs(r - lr) < 0.7) & (np.abs(d) < SHUTTER_HALF - 4)
            img[sl] = base + 1
            hl = plate & ~edge & (np.abs(r - lr - 1.0) < 0.5) & (np.abs(d) < SHUTTER_HALF - 4)
            img[hl] = base + 7
        for dd in (-SHUTTER_HALF + 3.5, 0, SHUTTER_HALF - 3.5):   # rivets
            ra = math.radians(a + dd)
            rx, ry = c + 59.3 * math.cos(ra), c - 59.3 * math.sin(ra)
            dist = np.hypot(xx - rx, yy - ry)
            img[dist < 1.2] = base + 7
            img[(dist >= 1.2) & (dist < 1.8) & plate] = base + 8
    return img


def to_tiles(img):
    tiles, lookup, mp = [bytes(64)], {bytes(64): 0}, []
    for ty in range(SIZE // 8):
        for tx in range(SIZE // 8):
            px = bytes(int(v) for v in img[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8].flatten())
            if px not in lookup:
                lookup[px] = len(tiles)
                tiles.append(px)
            mp.append(lookup[px])
    if len(tiles) > 256:
        raise SystemExit(f'm7_argus: {len(tiles)} tiles > 256')
    return tiles, mp


def placeholder(art):
    """An empty enemy picture whose palette is the art's Mode 7 colour segment."""
    pal = palette()
    seg = 1 if art == 'm7:lens' else 2
    w, h = (8, 8) if art == 'm7:lens' else (4, 4)
    return dict(tiles=bytes(32), map=[0xFFFF] * (w * h), w=w, h=h,
                pal=gfx.palette_bytes(pal[16 * seg:16 * seg + 16]), ntiles=1)


def preview(img, pal, path):
    from PIL import Image
    rgb = np.array(pal, dtype=np.uint8)[img]
    a = Image.fromarray(rgb, 'RGB')
    sheet = Image.new('RGB', (SIZE * 4 + 30, SIZE * 2 + 10), (40, 30, 50))
    sheet.paste(a.resize((SIZE * 2, SIZE * 2), Image.NEAREST), (0, 0))
    for i, (ang, z) in enumerate(((40, 1.15), (100, 1.5))):
        rot = a.rotate(ang, resample=Image.NEAREST)
        rot = rot.resize((int(SIZE * z), int(SIZE * z)), Image.NEAREST)
        sheet.paste(rot, (SIZE * 2 + 10 + i * 10, i * SIZE))
    sheet.save(path)


SCREEN_X, SCREEN_Y, LENS_R = 88, 97, 63    # bt_mode7.asm M7_SCREEN_X/Y; the lens radius at rest zoom


def turret_lines():
    """Per screen line (WH0, WH1, WH2, WH3): window 1 and window 2 spans (left > right = empty).

    The turret is drawn by colour math on the backdrop only, so the lens (BG1)
    covers whatever of it lies behind the glass. Two spans a line at most: the
    yoke arms (square capitals, a trunnion pin at the lens's axis), then the gallery,
    its corbels and the tapering drum, with a mortar line every 7 rows."""
    E = (255, 0)
    cx, cy, r = SCREEN_X, SCREEN_Y, LENS_R
    rows = []
    for y in range(224):
        a = b = E
        if 80 <= y <= 123:                          # yoke arms
            out = r + 9 + max(0, y - cy) // 5
            inn = r + 2
            if y <= 83:                             # square capital
                out += 2
                inn -= 0 if y > 81 else -1
            elif y == 84:                           # a line of sky under the capital
                out, inn = out - 1, inn + 1
            if abs(y - cy) <= 2:                    # the trunnion pin into the lens's ring
                inn = r - 4
                out += 3
            a = (max(0, cx - out), cx - inn)
            b = (cx + inn, min(255, cx + out))
        elif 125 <= y <= 159:
            if y <= 129:
                hw = 84                             # gallery
            elif y <= 133:
                hw = 84 - (y - 129) * 6             # corbels
            else:
                hw = 50 + (y - 134) * 2 // 3        # drum, flaring to the ground
            if y in (130, 141, 148, 155):            # courses
                hw = -1
            if hw >= 0:
                a = (max(0, cx - hw), min(255, cx + hw))
        rows.append(a + b)
    return rows


def wedge_lines():
    """The beam: lines 32-159 (the Mode 7 band), a 22-degree cone opening right from the lens."""
    E = (255, 0)
    t = math.tan(math.radians(22))
    rows = []
    for y in range(224):
        a = E
        if 32 <= y <= 159:
            x0 = SCREEN_X + int(abs(y - SCREEN_Y) / t)
            if x0 <= 255:
                a = (x0, 255)
        rows.append(a + E)
    return rows


def hdma4(rows):
    """HDMA mode 4 table: runs of equal lines (count, 4 bytes), 0 at the end."""
    out = []
    i = 0
    while i < len(rows):
        n = 1
        while i + n < len(rows) and rows[i + n] == rows[i] and n < 127:
            n += 1
        out += [n] + list(rows[i])
        i += n
    return bytes(out + [0])


def main():
    img = draw()
    pal = palette()
    tiles, mp = to_tiles(img)
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)

    def db(data, per=32):
        return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per]) for i in range(0, len(data), per))
    sin = [int(round(math.sin(i * 2 * math.pi / 256) * 256)) & 0xFFFF for i in range(256)]
    L = ['; generated by tools/art/m7_argus.py', '.org $E08000',
         f'M7ARGUS_TILES = {len(tiles)}', f'M7_PLANE_T0 = {PLANE_T0}', f'M7_CENTRE = {CENTRE}',
         'M7ArgusChr:', db(b''.join(tiles)), 'M7ArgusMap:', db(bytes(mp)),
         'M7ArgusPal:', db(gfx.palette_bytes(pal[16:128])), 'M7Sin:', db(gfx.words_bytes(sin)),
         '; the yard searchlight (field/beam.asm): cot(a * 2 pi / 256) * 16 for a = 0..127, clamped to +-64',
         'BeamCot:', db(gfx.words_bytes([max(-64, min(64, int(round(16 * math.cos(a * math.pi / 128) /
                                                                       max(1e-6, math.sin(a * math.pi / 128))))))
                                         & 0xFFFF for a in range(128)])),
         '; the turret under the lens and the beam cone (HDMA ch3, WH0-WH3; bt_mode7.asm)',
         'M7TurretHdma:', db(hdma4(turret_lines())), 'M7WedgeHdma:', db(hdma4(wedge_lines())),
         '; no turret (the Warden\'s face): every window empty', 'M7NoTurretHdma:', db(hdma4([(255, 0, 255, 0)] * 224))]
    open(os.path.join(out, 'm7.asm'), 'w').write('\n'.join(L) + '\n')
    preview(img, pal, os.path.join(out, 'm7_argus.png'))
    print(f'm7 argus: {len(tiles)} tiles')


if __name__ == '__main__':
    main()
