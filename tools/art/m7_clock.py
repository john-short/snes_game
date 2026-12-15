#!/usr/bin/env python3
"""The Deep Clock's face on Mode 7: one 128x128 8bpp picture, laid out like the
Argus (m7_argus.py) so battle/bt_mode7.asm can load it in the Warden's second
phase, and so a field set piece can turn it.

Run: python3 tools/art/m7_clock.py   (build.py runs it)
Writes build/gfx/m7_clock.asm (included in bank $EF by src/main.asm):
  M7CLOCK_TILES     number of 64-byte chars (blank char 0 included, <= 256)
  M7ClockChr        chars, one byte a pixel
  M7ClockMap        16x16 char numbers (place at plane tiles 40-55, like the Argus)
  M7ClockPal        colours 16-127 (224 bytes): the face lit gold (the ending turn)
  M7ClockPalDark    the same 112 colours, the face stopped and dark (phase 2 start)
  M7ClockSteps      8 x 224 bytes: the dark-to-gold turn, step k = PalDark blended (k + 1) / 8 toward
                    Pal (step 7 = M7ClockPal), for a DMA one step at a time (no CPU blending in battle)
  M7ClockGlowHdma   HDMA ch2 table (sky format, mode 3 CGADD/CGDATA, colour 0 per line): the heart's floor glow
                    rising to black behind the face, for the Warden's Mode 7 phase (bt_mode7.asm points ch2 at it)
  M7ClockRingHdma   HDMA ch3 table (WH0-WH3 per line, like M7TurretHdma): a gold ring on the floor round the
                    face's foot; colour window XOR of the two ellipses, colour math adds M7_RING_R/G/B on the backdrop
and build/gfx/m7_clock.png (preview: lit, dark, turned).

Colour plan (same segments as the Argus, so the battle's per-palette hit flash
and death fade keep working):
  17-31   the hands and the centre boss: enemy slot 0 (BG palette 1)
  33-47   the twelve numerals (slot 1 / BG palette 2)
  49-63   the minute track and tick marks (slot 2 / BG palette 3)
  65-79   the enamel dial (slot 3 / BG palette 4)
  81-95   the iron bezel and its rivets
  97-111  the outer brass rim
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
H0, N0, T0, D0, I0, R0 = 17, 33, 49, 65, 81, 97
WI, WB = 112, 119          # art r7: the works' wall round the face, iron (7) and dark brass (8) ramps

BRASS = [(30, 18, 8), (58, 36, 14), (92, 60, 22), (128, 90, 34), (166, 124, 50), (204, 162, 78),
         (234, 200, 118), (252, 234, 172), (255, 250, 220)]
IRON = [(10, 10, 14), (22, 22, 30), (38, 38, 48), (58, 58, 70), (84, 84, 98), (116, 116, 130), (156, 156, 168)]
# art r10 (the face read as a cream pocket watch): the heart's dark gold, not cream enamel
ENAMEL_LIT = [(30, 18, 8), (54, 34, 14), (84, 54, 22), (116, 78, 30), (148, 104, 40), (178, 130, 54),
              (206, 160, 76), (236, 200, 120)]
# art r14 (the cream dial was the brightest thing on screen and read friendly): tarnished, a shade toward red
ENAMEL_LIT = [(int(r * 0.8), int(g * 0.66), int(b * 0.55)) for (r, g, b) in ENAMEL_LIT]
ENAMEL_DARK = [(6, 8, 14), (10, 12, 22), (14, 18, 30), (20, 24, 40), (26, 30, 50), (32, 38, 60),
               (40, 46, 70), (50, 56, 82)]
INK_LIT = [(20, 12, 6), (44, 28, 12), (84, 56, 22), (140, 100, 40), (200, 160, 80), (250, 226, 150)]
INK_DARK = [(4, 4, 8), (12, 12, 20), (30, 30, 44), (56, 56, 74), (90, 86, 100), (130, 122, 120)]

EMB = H0 + 9                      # art r11: 26-28 ember red (deep, hot, white-hot)
EMBER_LIT = [(120, 26, 8), (226, 84, 24), (255, 196, 110)]
EMBER_DARK = [(96, 20, 8), (196, 64, 18), (240, 150, 80)]

# 5x7 Roman letters
GLYPH = {
    'I': ['111', '010', '010', '010', '010', '010', '111'],
    'V': ['10001', '10001', '10001', '01010', '01010', '00100', '00100'],
    'X': ['10001', '01010', '01010', '00100', '01010', '01010', '10001'],
}
NUMERALS = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']


def palette(dark=False):
    pal = [(0, 0, 0)] * 128
    hands = BRASS if not dark else [tuple(int(v * 0.45) for v in c) for c in BRASS]
    for i, c in enumerate(hands):
        pal[H0 + i] = c
    # art r11 (no boss presence): the cracks and the hub burn with the trunk's red core (slot 0, so they flash
    # with the hands when hit); they glow even while the face is dark
    for i, cc in enumerate(EMBER_DARK if dark else EMBER_LIT):
        pal[EMB + i] = cc
    ink = INK_DARK if dark else INK_LIT
    for i, c in enumerate(ink):
        pal[N0 + i] = c
        pal[T0 + i] = c
    for i, c in enumerate(ENAMEL_DARK if dark else ENAMEL_LIT):
        pal[D0 + i] = c
    for i, c in enumerate(IRON):
        pal[I0 + i] = c if not dark else tuple(int(v * 0.7) for v in c)
    rim = BRASS if not dark else [tuple(int(v * 0.5) for v in c) for c in BRASS]
    for i, c in enumerate(rim):
        pal[R0 + i] = c
    k = 0.55 if dark else 1.0
    for i, c in enumerate(WALL_IRON):
        pal[WI + i] = tuple(int(v * k) for v in c)
    for i, c in enumerate(WALL_BRASS):
        pal[WB + i] = tuple(int(v * k) for v in c)
    return pal


WALL_IRON = [(12, 9, 10), (20, 15, 14), (30, 22, 19), (40, 30, 25), (54, 40, 32), (70, 52, 40), (90, 68, 52)]
WALL_BRASS = [(36, 20, 8), (60, 34, 12), (90, 54, 18), (122, 76, 26), (154, 100, 36), (186, 128, 50),
              (212, 156, 72), (232, 186, 100)]


def text_mask(word):
    rows = ['' for _ in range(7)]
    for k, ch in enumerate(word):
        # 2 px between unlike letters: the 2 px stroke widening below fused "IX" into "1x" (battle FX r5)
        gap = '' if not k else ('0' if word[k - 1] == ch else '00')
        for r in range(7):
            rows[r] += gap + GLYPH[ch][r]
    return np.array([[c == '1' for c in row] for row in rows])


def draw():
    c = (SIZE - 1) / 2
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(float)
    dx, dy = xx - c, c - yy
    r = np.hypot(dx, dy)
    th = np.degrees(np.arctan2(dy, dx)) % 360
    light = np.cos(np.radians(th - 135))
    img = np.zeros((SIZE, SIZE), dtype=np.int32)

    # enamel dial: radial gradient, a soft lit sheen upper left, guilloche rings
    dial = r < 50
    sh = 6.2 - r / 50 * 2.6 + light * 0.9 * (r / 50)
    sh += 0.6 * (np.sin(r * 1.3) > 0.7)
    img[dial] = D0 + np.clip(np.round(sh[dial]), 0, 7).astype(int)
    # minute track: two thin rings with 60 ticks; hour ticks are long
    track = dial & ((np.abs(r - 48.6) < 0.6) | (np.abs(r - 44.6) < 0.5))
    img[track] = T0 + 1
    for m in range(60):
        a = 90 - m * 6
        hour = m % 5 == 0
        r0 = 41.5 if hour else 44.6
        w = 1.1 if hour else 0.55
        ra = math.radians(a)
        for t in np.linspace(r0, 48.6, 14):
            px, py = c + t * math.cos(ra), c - t * math.sin(ra)
            img[(np.hypot(xx - px, yy - py) < w) & dial] = T0 + (0 if hour else 1)
    # numerals, upright (read the way a Mode 7 turn turns them)
    for h, word in enumerate(NUMERALS):
        mk = text_mask(word)
        # review r4: 1 px strokes broke up when the face zooms and turns; vertical strokes 2 px so each
        # numeral survives Mode 7's sampling
        mk = np.pad(mk, ((0, 0), (0, 1)))
        mk = mk | np.roll(mk, 1, 1)
        a = math.radians(90 - h * 30)
        cx, cy = c + 34 * math.cos(a), c - 34 * math.sin(a)
        hgt, wid = mk.shape
        x0, y0 = int(round(cx - wid / 2)), int(round(cy - hgt / 2))
        for j in range(hgt):
            for i in range(wid):
                if mk[j, i]:
                    img[y0 + j + 1, x0 + i + 1] = N0 + 2          # drop shadow
        for j in range(hgt):
            for i in range(wid):
                if mk[j, i]:
                    img[y0 + j, x0 + i] = N0 + 0
    # inner chapter ring
    ring2 = dial & (np.abs(r - 24.5) < 0.6)
    img[ring2] = T0 + 2

    # iron bezel with rivets
    bez = (r >= 50) & (r < 55)
    bsh = 3 + light * 1.6 - (r - 52.5) * 0.5 * np.sign(light + 0.01)
    img[bez] = I0 + np.clip(np.round(bsh[bez]), 0, 6).astype(int)
    for a in range(0, 360, 30):
        rx, ry = c + 52.5 * math.cos(math.radians(a + 15)), c - 52.5 * math.sin(math.radians(a + 15))
        d = np.hypot(xx - rx, yy - ry)
        img[d < 1.3] = I0 + 6
        img[(d >= 1.3) & (d < 1.9) & bez] = I0 + 0
    # outer brass rim, bevelled, with a crown at XII
    rim = (r >= 55) & (r < 62.5)
    rsh = 4 + light * 2.2 + np.where(r > 61, -1.5, 0) + np.where(r < 56, -1.2, 0)
    rsh += 0.8 * np.cos(np.radians(th * 24)) * (r > 57) * (r < 60)
    img[rim] = R0 + np.clip(np.round(rsh[rim]), 0, 8).astype(int)
    # art r12 (still read as a pocket watch, 3/3): no winding crown; the rim is a great gear's toothed ring
    # (the face is the Clock's own wheel), 30 teeth standing out from the brass, dark between them
    tooth = (np.floor(th / 6.0) % 2) == 0
    teeth = (r >= 60.5) & (r < 63.9) & tooth
    gaps = (r >= 60.5) & (r < 62.5) & ~tooth
    img[gaps] = 0
    img[teeth] = R0 + np.clip(np.round(4 + light[teeth] * 2.5 - (r[teeth] - 60.5) * 0.6), 1, 8).astype(int)
    img[teeth & (r >= 63)] = R0 + 1

    # hands: hour at a few minutes to XII, minute just short of it (the Clock
    # stopped at the last hour). Spade tips, counterweights, a centre boss.
    def hand(angle, length, tail, width, tipw):
        a = math.radians(angle)
        ux, uy = math.cos(a), -math.sin(a)
        px, py = xx - c, yy - c
        along = px * ux + py * uy
        across = px * -uy + py * ux
        w = np.where(along < length * 0.72, width, tipw * (1 - np.abs(along - length * 0.82) / (length * 0.18)))
        body = (along > -tail) & (along < length) & (np.abs(across) < np.maximum(w, 0.0))
        cw = np.hypot(px + ux * tail * 0.8, py + uy * tail * 0.8) < 3.2
        m = body | cw
        hs = 5 + np.sign(across) * light * 1.5
        img[m] = H0 + np.clip(np.round(hs[m]), 2, 7).astype(int)
        edge = m & (np.abs(across) > np.maximum(w, 0) - 0.7) & ~cw
        img[edge] = H0 + 1
    # art r10: heavy hands with claw tips (1-2 px read as needles), a glow round the hub
    glow = dial & (r >= 4.5) & (r < 11)
    img[glow] = D0 + np.clip(np.round(7.4 - (r[glow] - 4.5) * 0.45), 0, 7).astype(int)
    img[dial & (r >= 4.5) & (r < 8)] = EMB + 1                     # art r11: a red-hot eye round the hub
    img[dial & (r >= 8) & (r < 9.5)] = EMB + 0
    hand(90 + 9, 30, 8, 2.8, 5.6)          # hour
    hand(90 + 4, 44, 11, 2.1, 4.4)         # minute
    boss = r < 4.5
    img[boss] = H0 + np.clip(np.round(5 + light[boss] * 2 - r[boss] * 0.3), 1, 8).astype(int)
    img[r < 1.5] = H0 + 0
    # art r13 (no menace, 2/3): the hub is an eye. A red-hot iris over the hands' roots, a black slit pupil,
    # a white-hot glint; the cracks run out from it
    # art r14 (menace low-moderate, 3/3): a bigger eye, a dark red bloom round it (dithered), a taller slit
    bloom = dial & (r >= 12) & (r < 17) & (((xx + yy) % 2 == 0) | (r < 14))
    img[bloom & ~np.isin(img, [N0 + 0, N0 + 1])] = EMB + 0
    iris = r < 12.5
    img[iris] = EMB + 1
    img[(r >= 10.5) & (r < 12.5)] = EMB + 0
    img[iris & (np.hypot(dx / 1.0, dy / 1.0) < 8) & (light > 0.3)] = EMB + 2
    img[iris & (np.hypot(dx / 2.4, dy / 10.0) < 1)] = N0 + 0
    img[(np.hypot(dx + 3.2, dy - 3.6) < 1.3)] = EMB + 2
    # a crack in the enamel (asymmetry so the turn reads) at about VIII
    rng = np.random.RandomState(8)
    ang, rad = 215.0, 8.0
    while rad < 49:
        a = math.radians(ang)
        px, py = c + rad * math.cos(a), c - rad * math.sin(a)
        img[(np.hypot(xx - px, yy - py) < 0.7) & dial] = EMB + 0
        rad += 1.0
        ang += rng.uniform(-3, 3.5)
    # art r10: the crystal cracked from a blow at about two o'clock, a star of cracks across the face (a dark
    # line with a bright glass edge beside it), and a long glint on the glass, upper left
    ix, iy = c + 22, c - 20
    for k, (ang0, ln) in enumerate(((200, 46), (250, 34), (160, 40), (300, 18), (100, 22), (25, 14))):
        a_, rad_ = float(ang0), 0.0
        rng2 = np.random.RandomState(30 + k)
        while rad_ < ln:
            ar = math.radians(a_)
            px, py = ix + rad_ * math.cos(ar), iy - rad_ * math.sin(ar)
            d_ = np.hypot(xx - px, yy - py)
            img[(d_ < 0.65) & dial] = EMB + (1 if rad_ < ln * 0.55 else 0)     # art r11: lit from inside
            img[(np.hypot(xx - px - 0.9, yy - py - 0.9) < 0.5) & dial & (img < EMB)] = D0 + 7
            rad_ += 1.0
            a_ += rng2.uniform(-6, 6)
    gl = dial & (r > 41) & (r < 44.5) & (th > 112) & (th < 158)
    img[gl] = D0 + 7
    return img


# review r7 P1: the face phase sat on a near-empty gradient, cheaper than the arms phase's gear wall before it.
# The plane round the face (a Mode 7 picture can't have a second layer) now carries the works' wall: riveted iron
# panels, trains of meshing gears let into the wall, a dark foot where the floor starts (below that the
# plane is transparent, so the floor glow and the gold ring still show). Periodic in 32 px cells so its tiles repeat
# (256 chars in all). The face no longer turns (bt_mode7.asm), so the wall stays put; it scales with the face.
ML, MU = 6, 10             # tiles of wall left of and above the face (art r9: lines 0-39 show the plane too)
MW, MH = 40, 26            # the map: 40 x 26 tiles (the face at ML, MU)
WALL_ROWS = 22             # wall rows; the plane is transparent below (screen line ~124 at rest)
# art r8 (a regular square grid, gears only at the edges): odd panel rows stagger by half a panel, and a gear
# train runs over the face's head as well as down the sides
GEAR_CELLS = [(6, 2), (7, 2), (7, 3), (1, 2)]   # art r10: a meshing train right, one left, on the plain dark so tiles repeat
PILLARS = [24, 264]              # art r10: x of the two pillars (px)
CHAINS = [ML * 8 + 24, ML * 8 + 96]   # x of the two chains down to the face's rim
SHAFTS = [(76, 0, 64), (76, ML * 8 + 136, MW * 8), (108, ML * 8 + 136, MW * 8)]   # art r11: drive shafts (y, x0, x1) by the gear hubs, clear of the face's tiles
BEAM_Y = 48                       # art r11: the iron beam the chains hang from (screen line ~1)
# (col, row): side by side neighbours mesh (32 px apart, 15 px radius with teeth), so they read as trains


def _gear_cell(big=False):
    g = np.zeros((32, 32), dtype=np.int32)
    yy, xx = np.mgrid[0:32, 0:32].astype(float)
    dx, dy = xx - 15.5, yy - 15.5
    r = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    teeth = 12
    tooth = (np.floor((a + math.pi) / (2 * math.pi) * teeth * 2) % 2) == 0
    R = 13.0
    lit = np.clip(0.5 - 0.45 * dx / R - 0.45 * dy / R, 0, 1)
    disc = (r <= R) | ((r <= R + 2.2) & tooth)
    g[disc] = WB + np.clip(np.round(0.5 + lit[disc] * 4), 0, 7).astype(int)      # set back: dimmer than the face
    g[disc & (r > R - 0.8) & (r <= R + 0.2)] = WB + 1
    web = r <= R - 3.2
    g[web] = WI + 0
    for k in range(5):
        t = k * 2 * math.pi / 5 + 0.3
        across = np.abs(-dx * math.sin(t) + dy * math.cos(t))
        along = dx * math.cos(t) + dy * math.sin(t)
        sm = web & (across < 1.6) & (along > 0)
        g[sm] = WB + np.clip(np.round(0.5 + lit[sm] * 3), 0, 7).astype(int)
    hub = r <= 3.4
    g[hub] = WB + np.clip(np.round(2 + lit[hub] * 5), 0, 7).astype(int)
    g[r <= 1.2] = WI + 0
    # its shadow on the wall (down-right) is drawn by the caller where the panel shows
    return g, disc


def wall():
    """Art r10 (a flat brick wall with stamped gears read as a placeholder, 3/3): the dark of the works round
    the face. Near-black, lighter in three bands toward the floor, two fluted iron pillars with brass bands,
    the chains the face hangs from (down to its rim), two dim gears turning in the dark, the floor's lip.
    Tile-cheap (the face takes 217 of the 256 chars): every element repeats on an 8 px grid."""
    W_, H_ = MW * 8, MH * 8
    img = np.zeros((H_, W_), dtype=np.int32)
    yy, xx = np.mgrid[0:H_, 0:W_]
    wall_m = yy < WALL_ROWS * 8
    band = np.clip((yy - (WALL_ROWS * 8 - 72)) // 24, 0, 2)          # three steps of value toward the floor
    img[wall_m] = WI + band[wall_m]
    gc, disc = _gear_cell()
    # art r11 (the gears read as a floating clump): the drive shafts they turn on, iron rods from pillar to pillar
    # through the hubs (drawn first, the wheels and pillars over them), and a bearing collar at each hub
    for (sy, sx0, sx1) in SHAFTS:
        sm = wall_m & (np.abs(yy - sy) <= 2) & (xx >= sx0) & (xx < sx1)
        img[sm] = WI + np.array([1, 3, 4, 2, 1])[(yy[sm] - sy + 2)]
    # the beam the face's chains hang from, across the top (screen line ~0-8)
    bm = (yy >= BEAM_Y) & (yy < BEAM_Y + 7)
    img[bm] = WI + np.array([1, 4, 5, 3, 3, 2, 0])[yy[bm] - BEAM_Y]
    img[bm & (yy == BEAM_Y + 3) & (xx % 16 == 4)] = WB + 4          # rivets
    for (cx, cy) in GEAR_CELLS:                                 # the wheels over their shafts
        x0, y0 = cx * 32, cy * 32
        sub = img[y0:y0 + 32, x0:x0 + 32]
        hh, ww = sub.shape
        m = disc[:hh, :ww]
        g = gc[:hh, :ww]
        sub[m] = np.where(g[m] >= WB + 4, WB + 3, np.where(g[m] >= WB + 2, WB + 2, np.where(g[m] >= WB, WB + 0, WI + 2)))
        hy, hx = np.mgrid[0:hh, 0:ww]
        hub = (np.hypot(hx - 15.5, hy - 15.5) <= 4.5)
        sub[hub] = WB + 4
        sub[np.hypot(hx - 15.5, hy - 15.5) <= 2] = WI + 0
    # fluted pillars with brass bands every 32 px
    for px0 in PILLARS:
        pm = wall_m & (xx >= px0) & (xx < px0 + 16)
        fx = xx - px0
        img[pm] = WI + np.array([1, 3, 5, 4, 3, 2, 4, 5, 4, 3, 2, 3, 2, 1, 1, 0])[fx[pm]]
        bm = pm & ((yy % 32) < 3)
        img[bm] = WB + np.array([2, 4, 3])[(yy[bm] % 32)]
    # the chains the face hangs from: links 8 px long, alternately face-on and edge-on
    for cx in CHAINS:
        ly = yy % 8
        face_on = (ly < 5) & ((np.abs(xx - cx - 3.5) - 1.5).astype(int) == 0) | ((ly == 0) | (ly == 4)) & (np.abs(xx - cx - 3.5) < 2)
        edge_on = (ly >= 4) & (np.abs(xx - cx - 3.5) < 0.6)
        cm = wall_m & (yy >= BEAM_Y + 7) & (yy < MU * 8 + 40) & (face_on | edge_on) & (xx >= cx) & (xx < cx + 8)
        img[cm] = WB + 3
        img[cm & (xx < cx + 3.5)] = WB + 5
    # art r11 (a flat two-tone floor): the floor's plates, their seams opaque iron and the plates themselves left
    # transparent, so the floor glow and the gold ring show through plate by plate (seams wider apart toward the viewer)
    fy0 = WALL_ROWS * 8
    for sy, sh in ((fy0 + 6, 1), (fy0 + 15, 1), (fy0 + 27, 2)):          # receding plate seams (no verticals: they read as brick)
        img[(yy >= sy) & (yy < sy + sh)] = WI + 1   # r13: full width (the face covers its own; cut ends read as torn rows)
    # the foot of the wall: a dark plinth, a brass line on top (where the face's floor begins)
    fm = (yy >= WALL_ROWS * 8 - 8) & wall_m
    img[fm] = WI + 1
    img[(yy == WALL_ROWS * 8 - 8)] = WB + 3
    img[(yy == WALL_ROWS * 8 - 7)] = WB + 1
    img[(yy == WALL_ROWS * 8 - 1)] = WI + 0
    return img


def compose():
    big = wall()
    face = draw()
    sub = big[MU * 8:MU * 8 + SIZE, ML * 8:ML * 8 + SIZE]
    sub[face != 0] = face[face != 0]
    return big


# FX review r6 P1-2: the stop's zoom-out (inv ~400) and Last Light's (~360) showed black past the wall on the right
# (x ~215) and left. The plane round the picture is padded by repeating its edge tile columns/rows (the plain wall,
# the beam and shafts run on), so it covers the screen down to ~0.58x; no new chars.
PAD_L, PAD_R, PAD_T = 10, 12, 3


def pad(img):
    img = np.hstack([np.tile(img[:, :8], (1, PAD_L)), img, np.tile(img[:, -8:], (1, PAD_R))])
    return np.vstack([np.tile(img[:8, :], (PAD_T, 1)), img])


def to_tiles(img):
    tiles, lookup, mp = [bytes(64)], {bytes(64): 0}, []
    for ty in range(img.shape[0] // 8):
        for tx in range(img.shape[1] // 8):
            px = bytes(int(v) for v in img[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8].flatten())
            if px not in lookup:
                lookup[px] = len(tiles)
                tiles.append(px)
            mp.append(lookup[px])
    if len(tiles) > 256:
        raise SystemExit(f'm7_clock: {len(tiles)} tiles > 256')
    return tiles, mp


def blend(k):
    """Step k of 8 from the dark face to the lit one ((k + 1) / 8 of the way; k = 7 is the lit palette)."""
    t = (k + 1) / 8
    return [tuple(int(round(a + (b - a) * t)) for a, b in zip(dk, lt)) for dk, lt in zip(palette(True), palette())]


def placeholder(art):
    """An empty 8x8-cell enemy picture for 'm7:face' whose palette is colours 16-31 (the hands: slot 0),
    like m7_argus.placeholder, so the battle's hit flash and fade work on the face's hands."""
    pal = palette()
    return dict(tiles=bytes(32), map=[0xFFFF] * 64, w=8, h=8,
                pal=gfx.palette_bytes(pal[16:32]), ntiles=1)


def preview(img, path):
    from PIL import Image
    lit = Image.fromarray(np.array(palette(), dtype=np.uint8)[img], 'RGB')
    dark = Image.fromarray(np.array(palette(True), dtype=np.uint8)[img], 'RGB')
    sheet = Image.new('RGB', (SIZE * 6 + 20, SIZE * 2), (20, 16, 24))
    sheet.paste(lit.resize((SIZE * 2, SIZE * 2), Image.NEAREST), (0, 0))
    sheet.paste(dark.resize((SIZE * 2, SIZE * 2), Image.NEAREST), (SIZE * 2 + 10, 0))
    rot = lit.rotate(35, resample=Image.NEAREST).resize((SIZE * 2, SIZE * 2), Image.NEAREST)
    sheet.paste(rot, (SIZE * 4 + 20, 0))
    sheet.save(path)


# review r3: the Warden's Mode 7 phase sat on flat black. Colour 0 behind the face is HDMA ch2 (the backdrop sky
# channel), so a sky-format table gives the heart's dark warm floor glow rising to black, and a faint halo at the
# face's height (lens centre line 97, radius 62). Keys: (line, colour), linear between.
GLOW_KEYS = [(0, (4, 3, 8)), (32, (6, 4, 10)), (60, (14, 8, 10)), (97, (30, 18, 12)), (124, (40, 24, 12)),
             (138, (76, 44, 18)), (151, (104, 62, 24)), (223, (104, 62, 24))]
# art r14 (the floor read as flat orange stripes, 3/3): a dark iron floor lit red from below, so the gold ring
# reads as the dial's rim on it (like the arms' arena) instead of one more orange band
GLOW_KEYS = [(0, (4, 3, 8)), (32, (6, 4, 10)), (60, (14, 8, 10)), (97, (26, 14, 12)), (124, (30, 14, 12)),
             (138, (44, 18, 14)), (151, (60, 22, 16)), (223, (60, 22, 16))]
# review r4: luma 0.10 at the floor line read as a face on black; ~0.2 by line 140 (the status window covers
# the screen from line 152 down, so the floor that shows is lines 138-151)


def glow_table():
    """HDMA ch2 table, mode 3 to CGADD/CGDATA (bdkit.sky_table's format): colour 0 per line, 224 lines.
    A change never lands on a y % 4 == 0 line (window channels 4-7 transfer there)."""
    words = []
    for y in range(224):
        for (y0, c0), (y1, c1) in zip(GLOW_KEYS, GLOW_KEYS[1:]):
            if y0 <= y <= y1:
                t = (y - y0) / max(1, y1 - y0)
                c = [c0[i] + (c1[i] - c0[i]) * t for i in range(3)]
                break
        r, g, b = (int(round(v)) >> 3 << 3 for v in c)
        words.append(gfx.rgb_to_bgr555(r, g, b))
    for y in range(1, 224):
        if y % 4 == 0 and words[y] != words[y - 1]:
            words[y] = words[y - 1]
    out, y = bytearray(), 0
    while y < 224:
        n = 1
        while y + n < 224 and words[y + n] == words[y] and n < 127:
            n += 1
        out += bytes([n, 0, 0, words[y] & 0xFF, words[y] >> 8])
        y += n
    return bytes(out) + b'\x00'


# review r4: a warm gold ring on the floor round the face's foot (the heart's dial seen low), as an HDMA ch3
# colour window: window 1 = the outer ellipse, window 2 = the inner one, combined XOR (WOBJLOG colour bits = 2),
# with colour math adding gold on the backdrop only. The face (BG1) hides the ring's far half.
RING = dict(cx=88, cy=143, rxo=104, ryo=12, rxi=94, ryi=9)   # art r14: a thin rim (a thick band read as orange stripes)
RING_R10 = dict(cx=88, cy=143, rxo=104, ryo=12, rxi=80, ryi=6)   # art r10: wider, bolder (was 98x9 / 82x5)    # inside lines 135-152 (status window below)


# review r5: the stage still read as a bare gradient. Above the ring the two windows draw a great gear's
# toothed rim behind the face (XOR of its disc and its middle), lit by the same added gold.
# art r6: that gear was cropped by the screen's right edge and read as one bent bracket. Now a train of two:
# the great gear fully on screen and a smaller one meshing with it up and to the left. Window 1 per line is
# the span of both discs together (on the few lines both cross, the gap between them closes into the mesh);
# window 2 is the middle of whichever gear is open on that line (their middles share no line).
GEARS = []      # art r7: the plane's wall carries the gears now (was [(204, 94, 34, 14), (171, 53, 18, 9)])     # (cx, cy, r, teeth)
GEAR_RIM = 8                                       # rim width: window 2 is the disc of radius r - GEAR_RIM


def _gear_span(y, cx, cy, r, teeth):
    dy = y - cy
    xs = [x for x in range(-r - 4, r + 5)
          if math.hypot(x, dy) <= r + (3 if math.floor((math.atan2(dy, x) + math.pi) / (2 * math.pi) * teeth * 2) % 2 == 0 else 0)]
    if not xs:
        return None
    return (max(0, cx + min(xs)), min(255, cx + max(xs)))


def ring_lines():
    """Per line (WH0, WH1, WH2, WH3): the outer and inner ellipse spans (left > right = empty); above the
    ring, the two gears' spans."""
    E = (255, 0)
    r = RING
    rows = []
    for y in range(224):
        dy = y - r['cy']
        a = b = E
        if 32 <= y < r['cy'] - r['ryo'] - 2:
            spans = [sp for sp in (_gear_span(y, *g) for g in GEARS) if sp]
            if spans:
                a = (min(sp[0] for sp in spans), max(sp[1] for sp in spans))
            for (cx, cy, rg, tt) in GEARS:
                if abs(y - cy) < rg - GEAR_RIM:
                    hw = int(math.sqrt((rg - GEAR_RIM) ** 2 - (y - cy) ** 2))
                    b = (max(0, cx - hw), min(255, cx + hw))
            if a[0] > a[1]:
                a = E
            if b[0] > b[1]:
                b = E
        if abs(dy) < r['ryo']:
            hw = int(r['rxo'] * math.sqrt(1 - (dy / r['ryo']) ** 2))
            a = (max(0, r['cx'] - hw), min(255, r['cx'] + hw))
            if abs(dy) < r['ryi']:
                hi = int(r['rxi'] * math.sqrt(1 - (dy / r['ryi']) ** 2))
                b = (max(0, r['cx'] - hi), min(255, r['cx'] + hi))
        rows.append(a + b)
    return rows


def hdma4(rows):
    out, i = [], 0
    while i < len(rows):
        n = 1
        while i + n < len(rows) and rows[i + n] == rows[i] and n < 127:
            n += 1
        out += [n] + list(rows[i])
        i += n
    return bytes(out + [0])


def main():
    img = draw()
    tiles, mp = to_tiles(pad(compose()))
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)

    def db(data, per=32):
        return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per]) for i in range(0, len(data), per))
    L = ['; generated by tools/art/m7_clock.py (included in bank $EF)',
         f'M7CLOCK_TILES = {len(tiles)}',
         f'M7CLOCK_MW = {MW + PAD_L + PAD_R}', f'M7CLOCK_MH = {MH + PAD_T}', f'M7CLOCK_ML = {ML + PAD_L}',
         f'M7CLOCK_MU = {MU + PAD_T}',
         'M7ClockChr:', db(b''.join(tiles)), 'M7ClockMap:', db(bytes(mp)),
         'M7ClockPal:', db(gfx.palette_bytes(palette()[16:128])),
         'M7ClockPalDark:', db(gfx.palette_bytes(palette(True)[16:128])),
         'M7ClockSteps:', db(b''.join(gfx.palette_bytes(blend(k)[16:128]) for k in range(8))),
         'M7ClockGlowHdma:', db(glow_table()),
         '; the gold floor ring: ch3 WH0-WH3, WOBJSEL $A0, WOBJLOG $08 (colour XOR), CGWSEL $10, CGADSUB $20 (add,',
         '; backdrop), COLDATA R 18 G 11 B 3 (M7_RING_R/G/B); above the ring, two gear silhouettes',
         'M7_RING_R = 18', 'M7_RING_G = 11', 'M7_RING_B = 3',
         'M7ClockRingHdma:', db(hdma4(ring_lines()))]
    open(os.path.join(out, 'm7_clock.asm'), 'w').write('\n'.join(L) + '\n')
    preview(img, os.path.join(out, 'm7_clock.png'))
    print(f'm7 clock: {len(tiles)} tiles')


if __name__ == '__main__':
    main()
