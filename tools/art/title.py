#!/usr/bin/env python3
"""Title screen art: dusk sea with a lighthouse, and the LANTERN SEA logo.

BG2 (back): sky (palette 1) + sea (palette 2), horizon on a tile boundary.
BG1 (front): lighthouse and rocks (palette 3), transparent elsewhere.
OBJ: logo as 16x16 sprites (sprite palette 7).
Output: build/gfx/title.asm (TitleChr/TitleBg1Map/TitleBg2Map/TitlePal,
TitleLogoChr/TitleLogoPal/TitleLogoOam) and build/title_preview.png.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402
from pixel import Canvas, hexcol, BAYER4  # noqa: E402

W, H = 256, 224
HORIZON = 128

SKY = ['#060920', '#0a0f2d', '#0f163b', '#151e4a', '#1d2858', '#283265', '#353b70', '#463f77',
       '#5a457b', '#714c7b', '#8d5577']
SKY_EXTRA = ['#fff2d2', '#d9c9a2', '#ffffff', '#8f9ad0']      # moon light, moon shade, star, dim star
MOON_L, MOON_S, STAR, STAR_D = 12, 13, 14, 15
SEA = ['#04060f', '#070b1c', '#0b1229', '#101a38', '#172449', '#20305a', '#2c3d6a', '#3d4b78',
       '#574f80', '#7a5a86', '#9b6a88']
SEA_EXTRA = ['#6f86b8', '#c8d4ec', '#fff4d6', '#ffcc70']
WAVE, MREF, MREF2, LREF = 12, 13, 14, 15
LH = ['#0b0d1c', '#252840', '#44486a', '#ece9f2', '#b6bad2', '#7a7e9c', '#cc434c', '#953139',
      '#5c2130', '#fffbe2', '#ffd870', '#e8963e', '#4d5172', '#30344f', '#1b1d31']
(OUT, IRON, IRON2, WH, WH2, WH3, RD, RD2, RD3, LAMP, LAMP2, LAMP3, RK, RK2, RK3) = range(1, 16)
LOGO = ['#120a06', '#0a0c26', '#fff8d4', '#ffe79a', '#ffd666', '#f7bb45', '#e39d31', '#c77d24',
        '#a35d19', '#ffffff', '#7a4412']
(L_OUT, L_SHADOW, L_HI, L_1, L_2, L_3, L_4, L_5, L_6, L_SPARK, L_EDGE) = range(1, 12)

LAMP_X, LAMP_Y = 207, 52
MOON_X, MOON_Y, MOON_R = 62, 100, 11


def bayer(x, y):
    return (BAYER4[y % 4][x % 4] + 0.5) / 16


def sky_level(x, y):
    """Continuous gradient position 0..10 at pixel (x,y), with beam and halo."""
    t = (y / (HORIZON - 1)) ** 1.25 * 10
    # moon halo
    d = math.hypot(x - MOON_X, (y - MOON_Y) * 1.1)
    if d < 34:
        t += 1.6 * (1 - d / 34) ** 1.5
    # lighthouse beam: wedge from the lamp towards the upper left
    dx, dy = LAMP_X - x, LAMP_Y - y
    if dx > 0:
        ang = math.atan2(dy, dx)            # positive when above the lamp
        centre, half = 0.30, 0.08 + 0.12 * min(1.0, math.hypot(dx, dy) / 110)   # narrow at the lens, widening
        off = abs(ang - centre)
        dist = math.hypot(dx, dy)
        if off < half:
            edge = 1 - off / half
            fall = max(0.0, 1 - dist / 260)
            t += 8.0 * (edge ** 0.6) * (0.35 + 0.65 * fall ** 1.2)
    # glow near the lamp
    d2 = math.hypot(x - LAMP_X, y - LAMP_Y)
    if d2 < 26:
        t += 2.5 * (1 - d2 / 26) ** 2
    return min(10.0, t)


def draw_sky(c):
    for y in range(HORIZON):
        for x in range(W):
            t = sky_level(x, y)
            base = int(t)
            frac = t - base
            v = base + (1 if frac > bayer(x, y) and base < 10 else 0)
            c.px[y][x] = 16 + 1 + v
    rnd = random.Random(11)
    # stars (fewer near the horizon and inside the beam/glow)
    for _ in range(140):
        x, y = rnd.randrange(W), int(rnd.random() ** 1.6 * 96)
        if sky_level(x, y) > (y / HORIZON) ** 1.25 * 10 + 0.8:
            continue
        col = STAR if rnd.random() < 0.3 else STAR_D
        c.px[y][x] = 16 + col
        if col == STAR and rnd.random() < 0.25 and 1 <= x < W - 1 and y >= 1:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c.px[y + oy][x + ox] = 16 + STAR_D
    # moon with soft shading and craters
    for y in range(MOON_Y - MOON_R - 1, MOON_Y + MOON_R + 2):
        for x in range(MOON_X - MOON_R - 1, MOON_X + MOON_R + 2):
            d = math.hypot(x - MOON_X, y - MOON_Y)
            if d <= MOON_R:
                shade = (x - MOON_X + (y - MOON_Y) * 0.4) / MOON_R
                col = MOON_S if shade > 0.35 + bayer(x, y) * 0.3 else MOON_L
                c.px[y][x] = 16 + col
    for cx, cy, r in ((-4, -3, 2.2), (3, 3, 1.6), (-1, 5, 1.2), (5, -4, 1.3)):
        for y in range(-3, 4):
            for x in range(-3, 4):
                if x * x + y * y <= r * r:
                    c.px[MOON_Y + cy + y][MOON_X + cx + x] = 16 + MOON_S
    # distant islands on the horizon
    def island(x0, x1, hgt, seed):
        r = random.Random(seed)
        ph = r.random() * 6
        for x in range(x0, x1):
            u = (x - x0) / (x1 - x0)
            h = hgt * math.sin(u * math.pi) ** 0.7 + 1.5 * math.sin(x * 0.4 + ph)
            for y in range(int(HORIZON - h), HORIZON):
                c.px[y][x] = 16 + 1 + (1 if (y - (HORIZON - h)) < 1 else 0)
    island(0, 54, 9, 1)
    island(96, 132, 5, 2)
    island(140, 162, 3, 3)


def sea_level(x, y):
    u = (y - HORIZON) / (H - HORIZON)
    return 10 * (1 - u) ** 2.2


def draw_sea(c):
    rnd = random.Random(5)
    for y in range(HORIZON, H):
        for x in range(W):
            t = sea_level(x, y)
            base = int(t)
            v = base + (1 if t - base > bayer(x, y) and base < 10 else 0)
            c.px[y][x] = 32 + 1 + v
    # wave highlights: short dashes, longer and sparser near the viewer
    y = HORIZON + 2
    while y < H:
        u = (y - HORIZON) / (H - HORIZON)
        n = int(18 - 10 * u)
        for _ in range(n):
            ln = int(3 + 14 * u + rnd.random() * 6 * u)
            x = rnd.randrange(-ln, W)
            lv = sea_level(x, y)
            col = WAVE if lv < 4.5 else min(11, int(lv) + 2)
            for k in range(ln):
                if 0 <= x + k < W:
                    c.px[y][x + k] = 32 + col
        y += 2 + int(u * 5)
    # moon reflection: broken column widening towards the viewer
    for y in range(HORIZON + 1, H):
        u = (y - HORIZON) / (H - HORIZON)
        half = MOON_R * (0.35 + 0.75 * u)          # no wider than the moon near the horizon
        if rnd.random() < 0.5 + 0.2 * (1 - u):
            ln = max(1, int(half * (0.3 + rnd.random() * 0.7)))
            x0 = int(MOON_X - ln + rnd.uniform(-half, half) * 0.6)
            col = MREF2 if rnd.random() < 0.35 and u < 0.6 else MREF
            for k in range(ln * 2):
                if 0 <= x0 + k < W:
                    c.px[y][x0 + k] = 32 + col
    # warm lamp glints under the beam near the rocks
    for y in range(HORIZON + 1, HORIZON + 30):
        if rnd.random() < 0.4:
            x0 = int(150 + rnd.uniform(-12, 20))
            for k in range(rnd.randint(2, 6)):
                c.px[y][x0 + k] = 32 + LREF


def draw_lighthouse(c):
    P = 48                                  # palette 3 base
    base_y, top_y = 160, 70
    wb, wt = 15, 10                         # half widths at base / top
    cx = LAMP_X
    # tower body
    for y in range(top_y, base_y):
        u = (y - top_y) / (base_y - top_y)
        hw = wt + (wb - wt) * u
        band = ((y - top_y) // 18) % 2      # red / white stripes
        for x in range(int(cx - hw), int(cx + hw) + 1):
            s = (x - (cx - hw)) / (2 * hw)  # 0 left .. 1 right
            lit = s < 0.25 + bayer(x, y) * 0.12
            mid = s < 0.62 + bayer(x, y) * 0.12
            if band == 0:
                col = WH if lit else (WH2 if mid else WH3)
            else:
                col = RD if lit else (RD2 if mid else RD3)
            c.set(x, y, P + col)
        c.set(int(cx - hw) - 1, y, P + OUT)
        c.set(int(cx + hw) + 1, y, P + OUT)
    # small windows and a door
    for wy in (88, 112, 136):
        for y in range(wy, wy + 5):
            for x in range(cx - 1, cx + 2):
                c.set(x, y, P + LAMP2 if wy == 112 else P + IRON)
    for y in range(146, 160):
        for x in range(cx - 4, cx + 4):
            c.set(x, y, P + (IRON if y > 147 or abs(x - cx + 0.5) < 3 else OUT))
    # gallery (balcony) with railing
    for y in range(64, 70):
        for x in range(cx - 15, cx + 16):
            col = IRON2 if y == 64 else (IRON if y < 68 else OUT)
            c.set(x, y, P + col)
    for x in range(cx - 15, cx + 16, 3):
        for y in range(58, 64):
            c.set(x, y, P + IRON)
    for x in range(cx - 15, cx + 16):
        c.set(x, 58, P + IRON2)
    # lantern room: glowing glass between iron frames
    for y in range(44, 64):
        for x in range(cx - 7, cx + 8):
            if x in (cx - 7, cx + 7) or (x - cx) % 5 == 0 and y < 58:
                col = IRON
            else:
                d = math.hypot(x - cx, (y - LAMP_Y) * 1.3)
                col = LAMP if d < 3.5 else (LAMP2 if d < 7 + bayer(x, y) * 2 else LAMP3)
            c.set(x, y, P + col)
    # roof cone and finial
    for y in range(32, 45):
        hw = (y - 32) / 12 * 10
        for x in range(int(cx - hw), int(cx + hw) + 1):
            s = (x - (cx - hw)) / (2 * hw + 0.01)
            c.set(x, y, P + (RD if s < 0.35 else (RD2 if s < 0.7 else RD3)))
        c.set(int(cx - hw) - 1, y, P + OUT)
        c.set(int(cx + hw) + 1, y, P + OUT)
    for y in range(26, 32):
        c.set(cx, y, P + IRON2)
    c.set(cx, 25, P + LAMP2)
    # rocks: jagged mass under and around the tower
    rnd = random.Random(9)

    def ridge(x):
        return (170 - 22 * math.exp(-((x - cx) / 40) ** 2) + 3.5 * math.sin(x * 0.09)
                + 2 * math.sin(x * 0.23 + 1) + 1.2 * math.sin(x * 0.61) + max(0, 168 - x) * 0.75)
    # three rock planes, back to front; each has a moonlit lip (the moon is
    # to the left: left-facing slopes catch it), a mid band and a dark body
    planes = [
        (ridge, 100, RK3),
        (lambda x: ridge(x) + 15 + 4 * math.sin(x * 0.13 + 2) + 2 * math.sin(x * 0.37), 112, RK3),
        (lambda x: ridge(x) + 32 + 5 * math.sin(x * 0.07 + 4) + 2.5 * math.sin(x * 0.29 + 1), 126, RK3),
    ]
    for pi, (rf, x_start, body) in enumerate(planes):
        for x in range(x_start, W):
            top = rf(x)
            if top >= H:
                continue
            slope = rf(x + 1) - rf(x - 1)
            lit = slope > 0.15
            for y in range(max(0, int(top)), H):
                dy = y - top
                if dy < 1.5:
                    col = RK if lit else RK2
                elif dy < 5 + (2 if lit else 0):
                    col = RK2
                else:
                    col = body
                    # vertical fissures
                    if (x * 13 + pi * 7) % 23 == 0 and dy < 30:
                        col = OUT
                    elif (x * 13 + pi * 7) % 23 == 1 and dy < 26:
                        col = RK2
                c.set(x, y, P + col)
            c.set(x, int(top) - 1, P + OUT)
    # surf foam along the waterline at the foot of the rocks
    for x in range(100, W):
        top = ridge(x)
        if 196 < top < H - 1:
            for k in range(3):
                if rnd.random() < 0.5 - k * 0.15:
                    c.set(x - k - 1, int(min(H - 1, top + 2 + rnd.random() * 3)), P + (WH if k == 0 else WH2))


# ---------------------------------------------------------------------------
# Logo
# ---------------------------------------------------------------------------
LETTERS = {
    'L': ["#####.....", ".###......", ".###......", ".###......", ".###......", ".###......",
          ".###......", ".###......", ".###......", ".###......", ".###.....#", ".###....##",
          ".###...###", "##########"],
    'A': ["....##....", "....##....", "...####...", "...####...", "..##.###..", "..##.###..",
          "..#...###.", ".##...###.", ".########.", ".#.....###", "##.....###", "#......###",
          "#......###", "###...####"],
    'N': ["####...###", ".###....#.", ".####...#.", ".####...#.", ".#.###..#.", ".#.###..#.",
          ".#..###.#.", ".#..###.#.", ".#...####.", ".#...####.", ".#....###.", ".#....###.",
          ".#.....##.", "###.....#."],
    'T': ["##########", "#..####..#", "...####...", "...####...", "...####...", "...####...",
          "...####...", "...####...", "...####...", "...####...", "...####...", "...####...",
          "...####...", "..######.."],
    'E': ["##########", ".###....##", ".###.....#", ".###......", ".###...#..", ".###..##..",
          ".#######..", ".###..##..", ".###...#..", ".###......", ".###.....#", ".###....##",
          ".###...###", "##########"],
    'R': ["########..", ".###..###.", ".###...###", ".###...###", ".###...###", ".###..###.",
          ".######...", ".###.###..", ".###..###.", ".###..###.", ".###...###", ".###...###",
          ".###...###", "####....##"],
    'S': ["..#####.#.", ".###..####", "###....###", "###.....##", "####......", ".#####....",
          "..######..", "....#####.", "......####", "#......###", "##.....###", "###....###",
          "####..###.", "#.#####..."],
}


def scale2x(rows):
    """EPX / Scale2x pixel art upscaler on a list of strings."""
    h, w = len(rows), len(rows[0])

    def P(x, y):
        if 0 <= x < w and 0 <= y < h:
            return rows[y][x] == '#'
        return False
    out = [[False] * (w * 2) for _ in range(h * 2)]
    for y in range(h):
        for x in range(w):
            p = P(x, y)
            a, b, cc, d = P(x, y - 1), P(x + 1, y), P(x - 1, y), P(x, y + 1)
            e0 = e1 = e2 = e3 = p
            if cc == a and cc != d and a != b:
                e0 = a
            if a == b and a != cc and b != d:
                e1 = b
            if d == cc and d != b and cc != a:
                e2 = cc
            if b == d and b != a and d != cc:
                e3 = d
            out[y * 2][x * 2] = e0
            out[y * 2][x * 2 + 1] = e1
            out[y * 2 + 1][x * 2] = e2
            out[y * 2 + 1][x * 2 + 1] = e3
    return out


def logo_canvas():
    lines = ['LANTERN', 'SEA']
    lw, lh, gap = 20, 28, 2
    width = len(lines[0]) * lw + (len(lines[0]) - 1) * gap + 4
    height = lh * 2 + 6 + 4
    body = [[False] * width for _ in range(height)]
    for li, word in enumerate(lines):
        ww = len(word) * lw + (len(word) - 1) * gap
        x0 = (width - 4 - ww) // 2 + 1
        y0 = 1 + li * (lh + 6)
        for k, ch in enumerate(word):
            g = scale2x(LETTERS[ch])
            for y in range(lh):
                for x in range(lw):
                    if g[y][x]:
                        body[y0 + y][x0 + k * (lw + gap) + x] = True
    c = Canvas(width, height)
    # shadow first (offset 2,2), then outline, then gradient body
    for y in range(height):
        for x in range(width):
            if body[y][x]:
                for ox, oy in ((2, 2), (1, 2), (2, 1)):
                    if 0 <= x + ox < width and 0 <= y + oy < height:
                        c.px[y + oy][x + ox] = L_SHADOW
    for y in range(height):
        for x in range(width):
            if body[y][x]:
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        if 0 <= x + ox < width and 0 <= y + oy < height and not body[y + oy][x + ox]:
                            c.px[y + oy][x + ox] = L_OUT
    ramp = [L_HI, L_1, L_2, L_3, L_4, L_5, L_6]
    for y in range(height):
        for x in range(width):
            if body[y][x]:
                ly = (y - 1) % (lh + 6)
                t = min(0.999, ly / lh)
                v = t * (len(ramp) - 1)
                i = int(v) + (1 if v - int(v) > bayer(x, y) else 0)
                col = ramp[min(i, len(ramp) - 1)]
                # bevel: top edges bright, right edges dark
                if y > 0 and not body[y - 1][x]:
                    col = L_HI
                elif x + 1 < width and not body[y][x + 1]:
                    col = L_EDGE if t > 0.5 else L_5
                c.px[y][x] = col
    # a few sparkles
    for (sx, sy) in ((26, 3), (110, 6), (88, 37)):
        if sx < width and sy < height:
            c.px[sy][sx] = L_SPARK
    return c


def db(data, per=32):
    return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per])
                     for i in range(0, len(data), per))


def main():
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)
    back = Canvas(W, H)
    draw_sky(back)
    draw_sea(back)
    front = Canvas(W, H)
    draw_lighthouse(front)
    # tiles: front layer first (tile 0 stays transparent)
    lookup = {tuple([0] * 64): 0}
    t1, m1, _ = gfx.convert_map(front.px, 4, tile_base=0, existing=lookup)
    t2, m2, _ = gfx.convert_map(back.px, 4, tile_base=0, existing=lookup)
    chr_bytes = bytes(32) + t1 + t2
    ntiles = len(chr_bytes) // 32
    assert ntiles <= 1024, ntiles
    pal = [(0, 0, 0)] * 16
    pal += [(0, 0, 0)] + [hexcol(h) for h in SKY + SKY_EXTRA]
    pal += [(0, 0, 0)] + [hexcol(h) for h in SEA + SEA_EXTRA]
    pal += [(0, 0, 0)] + [hexcol(h) for h in LH]
    assert len(pal) == 64
    # logo -> 16x16 sprite cells
    logo = logo_canvas()
    lwid, lhgt = logo.w, logo.h
    cw, chh = (lwid + 15) // 16, (lhgt + 15) // 16
    lc = Canvas(cw * 16, chh * 16)
    for y in range(lhgt):
        for x in range(lwid):
            lc.px[y][x] = logo.px[y][x]
    logo_tiles = bytearray(bytes(32 * 16 * 2 * ((cw * chh + 7) // 8)))
    oam = []
    lx0, ly0 = 22, 22                 # 22 px from the top (review: the logo crowded the edge)
    k = 0
    for cy in range(chh):
        for cx in range(cw):
            cell = [lc.px[cy * 16 + y][cx * 16:cx * 16 + 16] for y in range(16)]
            if not any(any(r) for r in cell):
                continue
            base = (k % 8) * 2 + (k // 8) * 32
            for ty in range(2):
                for tx in range(2):
                    px = [cell[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)]
                    ti = base + ty * 16 + tx
                    logo_tiles[ti * 32:(ti + 1) * 32] = gfx.encode_tile(px, 4)
            oam.append((lx0 + cx * 16, ly0 + cy * 16, base))
            k += 1
    logo_pal = [(0, 0, 0)] + [hexcol(h) for h in LOGO]
    logo_pal += [(0, 0, 0)] * (16 - len(logo_pal))
    assert len(chr_bytes) <= 0x8000, 'title tiles exceed one bank'
    L = ['; generated by tools/art/title.py', '.org $9E8000', 'TitleChr:', db(chr_bytes), 'TitleChrEnd:',
         '.org $9F8000', 'TitleBg1Map:', db(gfx.words_bytes(m1)), 'TitleBg2Map:', db(gfx.words_bytes(m2)),
         'TitlePal:', db(gfx.palette_bytes(pal)),
         'TitleLogoChr:', db(bytes(logo_tiles)), 'TitleLogoChrEnd:',
         'TitleLogoPal:', db(gfx.palette_bytes(logo_pal)),
         f'TITLE_LOGO_SPRITES = {len(oam)}', 'TitleLogoOam:']
    for x, y, t in oam:
        L.append(f' .db {x}, {y}\n .dw {t}')
    open(os.path.join(out, 'title.asm'), 'w').write('\n'.join(L) + '\n')
    if '--preview' in sys.argv or True:
        from PIL import Image
        img = Image.new('RGB', (W, H))
        pb = back.to_image(pal)
        pf = front.to_image(pal)
        img.paste(pb)
        mask = Image.new('L', (W, H))
        mask.putdata([255 if front.px[y][x] % 16 else 0 for y in range(H) for x in range(W)])
        img.paste(pf, (0, 0), mask)
        li = logo.to_image(logo_pal)
        lm = Image.new('L', (lwid, lhgt))
        lm.putdata([255 if logo.px[y][x] else 0 for y in range(lhgt) for x in range(lwid)])
        img.paste(li, (lx0, ly0), lm)
        img.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(ROOT, 'build', 'title_preview.png'))
    print(f'title: {ntiles} bg tiles, logo {len(oam)} sprites')


if __name__ == '__main__':
    main()
