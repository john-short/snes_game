#!/usr/bin/env python3
"""Battle effects: effect sprite tiles, the FX palette, particle templates, effect
scripts per Art (party and enemy), boss death styles. Run by build.py.

Outputs (build/gfx/):
  battle_fx_a.chr   OBJ tiles 224-255 (2 tile rows: impact, crit burst, claw, crosshair)
  battle_fx_b.chr   OBJ tiles 352-511 (10 tile rows: flame, smoke, ice, water, bolt...)
  battle_fx_s.chr   8x8 OBJ tiles dropped into the gaps of battle_obj.py's block
                    (141-143, 157-159, 195-203, 206-207), uploaded one by one
  battle_fx.asm     FxPal (OBJ palette 4), FxHash, particle templates (Tp_*),
                    effect scripts (Fx_*), ArtFxTable (one word per ArtTable entry),
                    EnemyDeathTable (one byte per EnemyTable entry: boss death style)

The script bytecode is run by src/battle/bt_fx.asm (FxTick). Ops are listed in OPS
below with their argument layout; docs/FORMATS.md "Battle effect scripts" has
the reference. OBJ tile ownership in battle: party frames 0-127 and 256-351
(battle_party.py), battle_obj.py 128-223, this file 224-255 and 352-511.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'data'))
import gfx  # noqa: E402
from pixel import Canvas, hexcol  # noqa: E402

OUT = os.path.join(HERE, '..', '..', 'build', 'gfx')

# ---------------------------------------------------------------------------
# palette 4 (OBJ palettes 4-7 take colour math, so these can be translucent)
# ---------------------------------------------------------------------------
PAL = ['#000000', '#100c1c', '#fff070', '#f0a020', '#ffffff', '#fff8c0', '#f07018', '#c02010',
       '#c8f8ff', '#50c0f0', '#2050c0', '#c080ff', '#481c78', '#a8ffa8', '#30b040', '#9898a8']
O, GOLD, AMBER, W, PALE, ORANGE, RED, ICE, CYAN, BLUE, VIOLET, PURPLE, MINT, GREEN, GREY = range(1, 16)
PAL_FXO = 4


def radial(size, fn):
    """Canvas from fn(dx, dy, r) -> colour or 0, dx/dy from the centre."""
    c = Canvas(size, size)
    m = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            dx, dy = x - m, y - m
            v = fn(dx, dy, math.hypot(dx, dy))
            if v:
                c.set(x, y, v)
    return c


def impact(f):
    """hit spark: a star burst growing then breaking into specks"""
    rr = [4, 7, 7.5][f]
    def fn(dx, dy, r):
        a = math.atan2(dy, dx)
        spike = rr * (0.45 + 0.55 * abs(math.cos(a * 4)) ** 3)
        if f == 2:
            if rr - 2 < r < spike and (int(a * 8 / math.pi) % 2 == 0):
                return PALE
            return 0
        if r < spike * 0.45:
            return W
        if r < spike * 0.75:
            return PALE
        if r < spike:
            return GOLD
        return 0
    return radial(16, fn)


def critburst(f):
    rr = [6, 8][f]
    def fn(dx, dy, r):
        a = math.atan2(dy, dx)
        spike = rr * (0.3 + 0.7 * abs(math.cos(a * 4 + f * 0.4)) ** 6)
        if r < 2.5 - f:
            return W
        if r < spike * 0.6:
            return GOLD
        if r < spike:
            return AMBER if f == 0 else RED
        return 0
    return radial(16, fn)


def claw(f):
    c = Canvas(16, 16)
    for k in range(3):
        x0 = 3 + k * 4
        n = [6, 13][f]
        for t in range(n):
            x = x0 + t * 0.35
            y = 1 + t
            c.set(int(x), y, W if t > 2 else PALE)
            c.set(int(x) + 1, y, RED if f else PALE)
    return c


def crosshair():
    def fn(dx, dy, r):
        if 5.6 < r < 7.0 and not (abs(dx) < 1.5 or abs(dy) < 1.5):
            return RED
        if (abs(dx) < 0.6 and 1.5 < abs(dy) < 7.5) or (abs(dy) < 0.6 and 1.5 < abs(dx) < 7.5):
            return W
        return 0
    c = radial(16, fn)
    c.outline(O)
    return c


def flame(f):
    """flame tongue, 4 frames flickering; palette-cycled in game"""
    rnd = random.Random(10 + f)
    c = Canvas(16, 16)
    sway = [0, 1, 0, -1][f]
    for y in range(16):
        t = y / 15.0           # 0 top .. 1 bottom
        w = 1.0 + 5.8 * math.sin(min(1, t * 1.15) * math.pi * 0.62) ** 1.3
        cx = 7.5 + sway * (1 - t) * 2 + math.sin(t * 7 + f) * 0.8
        for x in range(16):
            d = abs(x - cx) / w
            if d < 1 and (y > 2 or d < 0.4):
                core = d + (1 - t) * 0.6 + rnd.random() * 0.15
                col = W if core < 0.35 else PALE if core < 0.6 else GOLD if core < 0.85 else ORANGE if core < 1.1 else RED
                c.set(x, y, col)
    return c


def fireball(f):
    def fn(dx, dy, r):
        rr = 5.5 + f * 0.6
        tail = dx > 0 and abs(dy) < (7 - dx) * 0.6
        if r < 2.4:
            return W
        if r < 4:
            return PALE
        if r < rr:
            return GOLD
        if tail and r < 8:
            return ORANGE if r < 7 else RED
        return 0
    return radial(16, fn)


def smoke(f):
    rnd = random.Random(30 + f)
    rr = [4.5, 6.2, 7.4][f]
    blobs = [(rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5), rnd.uniform(2.5, 4)) for _ in range(5)]
    def fn(dx, dy, r):
        for bx, by, br in blobs:
            q = math.hypot(dx - bx * rr / 7, dy - by * rr / 7)
            if q < br * rr / 6:
                if f == 2 and (int(dx + 8) + int(dy + 8)) % 2:
                    return 0
                return W if q < br * rr / 6 - 2.2 and dy < 0 else GREY
        return 0
    return radial(16, fn)


def shard(f, brass=False):
    """falling ice spike (point down), frame 1 tilted; brass: a splinter of the Warden's gilt face (FX review r6 P1-2:
    the face's shards read as icicles)"""
    c = Canvas(16, 16)
    hi, mid, lo, edge = (PALE, GOLD, AMBER, ORANGE) if brass else (W, ICE, CYAN, BLUE)
    for y in range(15):
        w = 3.2 * (1 - y / 15)
        cx = 7.5 + (y * 0.25 if f else 0)
        for x in range(16):
            d = x - cx
            if abs(d) < w:
                c.set(x, y + 1, hi if d < -w * 0.3 else mid if d < w * 0.4 else lo)
    c.outline(edge)
    return c


def crystal(f):
    rr = [3.5, 6, 7.5][f]
    def fn(dx, dy, r):
        a = math.atan2(dy, dx)
        k = abs(math.cos(a * 3))
        spike = rr * (0.35 + 0.65 * k ** 4)
        if f == 2:
            return ICE if rr - 2.5 < r < spike and k > 0.8 else 0
        if r < spike * 0.4:
            return W
        if r < spike * 0.8:
            return ICE
        if r < spike:
            return CYAN
        return 0
    return radial(16, fn)


def wave(f):
    """curling crest moving right"""
    c = Canvas(16, 16)
    for x in range(16):
        h = 9 + 4 * math.sin((x + f * 4) / 16 * math.pi * 2)
        top = int(16 - h)
        for y in range(top, 16):
            d = y - top
            c.set(x, y, W if d < 1 else ICE if d < 3 else CYAN if d < 7 else BLUE)
    # curl
    for t in range(10):
        a = t / 9 * math.pi * 1.3
        x = 9 + f * 2 + math.cos(a) * 4 - 2
        y = 6 + math.sin(-a) * 4 + 1
        c.set(int(x) % 16, int(y), W)
    return c


def wind():
    c = Canvas(16, 16)
    for k, (y, x0, l) in enumerate(((3, 0, 14), (8, 3, 12), (12, 1, 10))):
        for x in range(l):
            c.set(x0 + x, y + int(math.sin(x / 3.0) * 0.8), W if x > l // 2 else ICE)
    return c


def bolt(f):
    """vertical lightning segment (tiles stack); frame 1 branches the other way"""
    rnd = random.Random(50 + f)
    c = Canvas(16, 16)
    x = 8.0
    for y in range(16):
        x += rnd.choice((-1, -1, 0, 1, 1)) * (1 if y % 4 else 1.5)
        x = max(3, min(12, x))
        for dx in (-1, 0, 1):
            c.set(int(x) + dx, y, W if dx == 0 else PALE)
        c.set(int(x) - 2, y, GOLD)
        c.set(int(x) + 2, y, VIOLET)
        if y == 6 + f * 3:
            bx = x
            for t in range(5):
                bx += 1 if f else -1
                c.set(int(bx), y + t, PALE)
    return c


def wisp(f):
    def fn(dx, dy, r):
        a = math.atan2(dy, dx) + f * 0.8
        rr = 4 + 2.5 * abs(math.sin(a * 1.5))
        if r < 2:
            return W
        if r < 3.4:
            return VIOLET
        if r < rr:
            return PURPLE if (int(dx) + int(dy) + f) % 2 == 0 or r < rr - 1 else 0
        return 0
    return radial(16, fn)


def chevron():
    c = Canvas(16, 16)
    for k in range(2):
        for x in range(13):
            y = 4 + k * 6 + abs(x - 6) // 1.5
            y = 4 + k * 6 + abs(x - 6) * 0.6
            c.set(x + 1, int(16 - y), GOLD if k else W)
            c.set(x + 1, int(16 - y) + 1, AMBER)
    return c


def muzzle(f, right=False):   # flash of a shot to the left (party); right=True for an enemy's
    def fn(dx, dy, r):
        a = math.atan2(dy, dx)
        rr = [6.5, 7.5][f] * (0.4 + 0.6 * abs(math.cos(a * 2.5)) ** 2)
        if (dx < -2) if right else (dx > 2):
            rr *= 0.5
        if r < rr * 0.5:
            return W
        if r < rr * 0.8:
            return PALE
        if r < rr:
            return ORANGE
        return 0
    return radial(16, fn)


def cog():
    """the Wheel Arm's thrown brass cog: eight teeth, a hub and a hole (sprite review r10: the old pale ring
    read as frost and not as a cog)"""
    def fn(dx, dy, r):
        a = math.atan2(dy, dx)
        lit = -dx - dy
        tooth = math.cos(a * 8) > 0.1
        if r < 1.6:
            return 0
        if r < 3.2:
            return AMBER
        if r < 5.6 or (r < 7.4 and tooth):
            return PALE if lit > 5 else GOLD if lit > -1 else AMBER if lit > -6 else ORANGE
        return 0
    c = radial(16, fn)
    c.outline(O)
    return c


def bob():
    """the great pendulum's brass bob (the Warden's Pendulum swings it at its target: sprite review r6 P1)"""
    def fn(dx, dy, r):
        if r < 6.6:
            lit = -dx - dy
            return PALE if lit > 6 else GOLD if lit > 0 else AMBER if lit > -5 else ORANGE
        return 0
    c = radial(16, fn)
    c.outline(O)
    return c


def splash(f):
    c = Canvas(16, 16)
    for k in range(7):
        a = math.pi * (0.15 + 0.7 * k / 6)
        l = [6, 9][f]
        for t in range(l):
            x = 7.5 + math.cos(a) * t * 1.0
            y = 15 - math.sin(a) * t * 1.1 - (t * t * 0.04 if f else 0)
            c.set(int(x), int(y), W if t > l - 3 else ICE if t > 2 else CYAN)
    return c


def star16(f):
    def fn(dx, dy, r):
        a = math.atan2(dy, dx) + (math.pi / 4 if f else 0)
        spike = [7, 5.5][f] * (0.18 + 0.82 * abs(math.cos(a * 2)) ** 8)
        if r < 1.6:
            return W
        if r < spike * 0.6:
            return PALE
        if r < spike:
            return GOLD
        return 0
    return radial(16, fn)


def glow(f):
    def fn(dx, dy, r):
        rr = [5, 7][f]
        if r < rr * 0.35:
            return W
        if r < rr * 0.7:
            return MINT if (int(dx + 8) + int(dy + 8)) % 2 == 0 or r < rr * 0.55 else 0
        if r < rr:
            return GREEN if (int(dx + 8) + int(dy + 8)) % 2 == 0 else 0
        return 0
    return radial(16, fn)


def anchor():
    c = Canvas(32, 32)
    # shank
    c.rect(14, 4, 4, 22, GREY)
    c.rect(15, 4, 1, 22, W)
    # ring
    for t in range(40):
        a = t / 40 * 2 * math.pi
        c.set(int(16 + math.cos(a) * 3.5), int(3 + math.sin(a) * 3), GREY)
    # stock
    c.rect(8, 8, 16, 3, GREY)
    c.rect(8, 8, 16, 1, W)
    # arms (curve) and flukes
    for t in range(60):
        a = math.pi * (0.1 + 0.8 * t / 59)
        x = 16 + math.cos(a) * 11
        y = 22 + math.sin(a) * 6
        for d in range(3):
            c.set(int(x), int(y) + d - 1, GREY if d else W)
    for sx in (-1, 1):
        for k in range(5):
            c.hline(16 + sx * 11 - (4 - k if sx < 0 else 0), 18 + k, 5 - k, GREY)
    c.outline(O)
    return c


# 8x8 sprites
def small(kind):
    c = Canvas(8, 8)
    if kind == 'bubble0':
        for (x, y) in ((3, 2), (4, 2), (2, 3), (5, 3), (2, 4), (5, 4), (3, 5), (4, 5)):
            c.set(x, y, ICE)
        c.set(3, 3, W)
    elif kind == 'bubble1':
        for t in range(24):
            a = t / 24 * 2 * math.pi
            c.set(int(3.5 + math.cos(a) * 3), int(3.5 + math.sin(a) * 3), CYAN)
        c.set(2, 2, W); c.set(3, 2, W)
    elif kind == 'star0':
        for d in range(-2, 3):
            c.set(3 + d, 3, PALE); c.set(3, 3 + d, PALE)
        c.set(3, 3, W)
    elif kind == 'star1':
        for d in range(-3, 4):
            c.set(3 + d, 3, GOLD if abs(d) > 1 else W); c.set(3, 3 + d, GOLD if abs(d) > 1 else W)
        for s in (-1, 1):
            c.set(3 + s, 3 + s, PALE); c.set(3 + s, 3 - s, PALE)
    elif kind == 'mote0':
        for d in range(-2, 3):
            c.set(3 + d, 3, MINT); c.set(3, 3 + d, MINT)
        c.set(3, 3, W)
    elif kind == 'mote1':
        c.set(3, 3, W); c.set(4, 3, MINT); c.set(3, 4, MINT); c.set(4, 4, GREEN)
    elif kind == 'note':
        c.rect(5, 0, 1, 6, W); c.rect(5, 0, 3, 1, W); c.rect(6, 1, 2, 1, W)
        c.rect(3, 5, 3, 2, W)
        c.outline(PURPLE)
    elif kind == 'zed':
        c.rect(1, 1, 6, 1, W); c.rect(1, 6, 6, 1, W)
        for k in range(4):
            c.set(5 - k, 2 + k, W)
        c.outline(BLUE)
    elif kind == 'drop':
        for y in range(7):
            w = [0, 1, 1, 2, 2, 2, 1][y]
            c.hline(3 - w // 2, y, max(1, w + (1 if y > 2 else 0)), CYAN if y > 1 else ICE)
        c.set(3, 3, W)
    elif kind == 'ember0':
        c.set(3, 3, W); c.set(4, 3, GOLD); c.set(3, 4, ORANGE); c.set(3, 2, PALE)
    elif kind == 'ember1':
        c.set(3, 3, GOLD); c.set(4, 4, ORANGE); c.set(2, 3, RED)
    elif kind == 'klight0':   # a kept light (Ch8 art r27: the ember's red pixel read as a speck on Orla's dress)
        c.set(3, 3, W); c.set(2, 3, PALE); c.set(4, 3, PALE); c.set(3, 2, PALE); c.set(3, 4, GOLD)
    elif kind == 'klight1':
        c.set(3, 3, PALE); c.set(2, 3, GOLD); c.set(4, 3, GOLD); c.set(3, 2, GOLD); c.set(3, 4, GOLD)
    elif kind == 'flake':
        for d in range(-3, 4):
            c.set(3 + d, 3, ICE); c.set(3, 3 + d, ICE)
        for s in (-2, 2):
            c.set(3 + s, 3 + s, ICE); c.set(3 + s, 3 - s, ICE)
        c.set(3, 3, W)
    return c


# slot -> (tile, drawing). 16x16 tile n uses n, n+1, n+16, n+17.
A16 = [  # region A: tiles 224-255 (one 16x16 row)
    ('IMPACT', [impact(0), impact(1), impact(2)]),
    ('CRIT', [critburst(0), critburst(1)]),
    ('CLAW', [claw(0), claw(1)]),
    ('CROSS', [crosshair()]),
]
B16 = [  # region B: tiles 352-511 (five 16x16 rows)
    ('FLAME', [flame(f) for f in range(4)]), ('FIREBALL', [fireball(0), fireball(1)]),
    ('SMOKE', [smoke(0), smoke(1), smoke(2)]),
    ('SHARD', [shard(0), shard(1)]), ('GSHARD', [shard(0, True), shard(1, True)]), ('CRYSTAL', [crystal(f) for f in range(3)]),
    ('WAVE', [wave(0), wave(1)]), ('WIND', [wind()]),
    ('BOLT', [bolt(0), bolt(1)]), ('WISP', [wisp(0), wisp(1)]), ('CHEVRON', [chevron()]),
    ('MUZZLE', [muzzle(0), muzzle(1)]), ('MUZZLER', [muzzle(0, True), muzzle(1, True)]), ('COG', [cog()]),
    ('ANCHOR', None),         # 32x32 at the start of row 4 (448/450 + 480/482)
    ('SPLASH', [splash(0), splash(1)]), ('STAR', [star16(0), star16(1)]),
    ('GLOW', [glow(0), glow(1)]), ('BOB', [bob()]),
]
SMALL = [('BUBBLE', ['bubble0', 'bubble1']), ('STARS', ['star0', 'star1']), ('MOTE', ['mote0', 'mote1']),
         ('NOTE', ['note']), ('ZED', ['zed']), ('DROP', ['drop']), ('EMBER', ['ember0', 'ember1']),
         ('FLAKE', ['flake']), ('LIGHT', ['klight0', 'klight1'])]
SHAPE_FRAMES = {n: len(f) for n, f in A16 + B16 + SMALL if f}
SMALL_TILES = [141, 142, 143, 157, 158, 159, 195, 196, 197, 198, 199, 200, 201, 202, 203, 206, 207]


def build_tiles():
    tiles = {}
    ca = Canvas(128, 16)
    col = 0
    for name, frames in A16:
        tiles[name] = 224 + col * 2
        for f in frames:
            ca.blit(f, col * 16, 0); col += 1
    assert col <= 8, 'region A full'
    cb = Canvas(128, 80)
    slots = [(r, c) for r in range(5) for c in range(8)]
    used = set()
    # anchor first: row 3 cols 0-1 top half, row 4 cols 0-1 bottom half
    an = anchor()
    cb.blit(an, 0, 48)
    tiles['ANCHOR'] = 352 + 6 * 16
    for s in ((3, 0), (3, 1), (4, 0), (4, 1)):
        used.add(s)
    free = [s for s in slots if s not in used]
    for name, frames in B16:
        if frames is None:
            continue
        # frames must be consecutive in one row
        for i in range(len(free) - len(frames) + 1):
            run = free[i:i + len(frames)]
            if all(run[k][0] == run[0][0] and run[k][1] == run[0][1] + k for k in range(len(run))):
                break
        else:
            raise SystemExit(f'battle_fx: no room for {name}')
        r, c0 = run[0]
        tiles[name] = 352 + r * 32 + c0 * 2
        for k, f in enumerate(frames):
            cb.blit(f, (c0 + k) * 16, r * 16)
        for s in run:
            free.remove(s)
    small_data = []
    runs = [[141, 142, 143], [157, 158, 159], list(range(195, 204)), [206, 207]]
    for name, kinds in SMALL:
        run = next(r for r in runs if len(r) >= len(kinds))
        tiles[name] = run[0]
        for kd in kinds:
            small_data.append((run.pop(0), gfx.convert_tiles(small(kd).px, 4)))
    return tiles, gfx.convert_tiles(ca.px, 4), gfx.convert_tiles(cb.px, 4), small_data, (ca, cb)


# ---------------------------------------------------------------------------
# particle templates
# ---------------------------------------------------------------------------
# origins
OR_TGT, OR_ABOVE, OR_CASTER, OR_SHOT, OR_DRAIN, OR_FEET, OR_SKY, OR_BURST, OR_RECT = range(9)
F_ONCE = 1      # play the frames once over the life (else loop by rate)
F_BLINK = 2     # blink in the last 8 frames
F_SMALL = 4     # 8x8 sprite (frames step 1 tile, not 2)
F_FLIPR = 8     # random horizontal flip
F_BACK = 16     # priority 2 (behind enemies on BG1)


class T:
    """particle template (36 bytes; layout in bt_fx.asm TP_*)"""
    def __init__(self, name, origin, tile, frames=1, rate=2, life=20, count=1, stagger=0,
                 vx=0, vy=0, ay=0, rx=0, ry=0, rvx=0, rvy=0, dx=0, dy=0, flags=0, pal=PAL_FXO, size=None):
        self.__dict__.update(locals())
        del self.__dict__['self']
        if size is None:
            self.size = 0 if flags & F_SMALL else 1


def s16(v):
    return v & 0xFFFF


def tmpl_bytes(t, tiles):
    tile = tiles[t.tile] if isinstance(t.tile, str) else t.tile
    if isinstance(t.tile, str) and t.tile in SHAPE_FRAMES:   # frame k is tile + 2k (+1 for 8x8): a template
        assert t.frames <= SHAPE_FRAMES[t.tile], (t.name, t.tile, t.frames)   # past the shape's frames shows
    pri = 0x2000 if t.flags & F_BACK else 0x3000
    attr = tile | (t.pal << 9) | pri
    words = [t.origin, t.count, t.stagger, attr, t.size | (t.flags << 8), t.frames, t.rate, t.life,
             s16(t.vx), s16(t.vy), s16(t.ay), t.rx, t.ry, t.rvx, t.rvy, s16(t.dx), s16(t.dy), 0]
    return words


# velocities are 1/16 px a frame; ay 1/16 px a frame squared
TEMPLATES = [
    # generic hits
    T('hit', OR_TGT, 'IMPACT', 3, 2, 8, ry=4, rx=4, flags=F_ONCE),
    T('hit2', OR_TGT, 'IMPACT', 3, 2, 8, count=2, stagger=3, rx=10, ry=8, flags=F_ONCE),
    T('hitbig', OR_TGT, 'IMPACT', 3, 2, 10, count=3, stagger=1, rx=7, ry=7, flags=F_ONCE),   # enemy blows' cluster (FX r20 P1-3)
    T('crit', OR_TGT, 'CRIT', 2, 3, 12, flags=F_ONCE),
    T('hitchip', OR_TGT, 'STARS', 2, 2, 12, count=4, vy=-20, ay=4, rvx=26, rvy=12, flags=F_SMALL),
    T('critspk', OR_TGT, 'STARS', 2, 2, 20, count=6, vy=-24, ay=3, rvx=28, rvy=10, flags=F_SMALL),
    T('claw', OR_TGT, 'CLAW', 2, 3, 12, flags=F_ONCE),
    T('volleyshot', OR_SHOT, 'WIND', 1, 2, 8, count=3, stagger=2, ry=4, dy=-8),   # musket balls' streaks (r19)
    T('pounceshot', OR_SHOT, 'WIND', 1, 2, 8, count=2, stagger=1, ry=3, dy=-4),   # a beast's blow travels (sprite r13)
    T('dust', OR_FEET, 'SMOKE', 2, 4, 16, count=3, stagger=2, rx=12, vy=-6, rvx=8, flags=F_ONCE),
    T('dustbig', OR_RECT, 'SMOKE', 3, 4, 20, count=6, stagger=4, vy=-8, rvx=6, flags=F_ONCE),
    # light
    T('glim_spk', OR_TGT, 'STAR', 2, 2, 22, count=5, stagger=2, rx=14, ry=14, vy=-4, flags=F_BLINK),
    # Orla's release (Ch8 art r29: a star sat on her chin): the same glints, kept on her robe below the face
    # (r33 P2: one or two still drifted up onto her face: lower and slower)
    T('release_spk', OR_TGT, 'STAR', 2, 2, 22, count=5, stagger=2, rx=14, ry=6, dy=18, vy=-2, flags=F_BLINK),
    # the song's kept lights leave Orla as warm round motes from her body (the '+' STARS at her feet read as loose
    # sparkles under her, Ch8 art r23 / sprite thread)
    # (Ch8 art r27: pale gold kept lights rising from her chest and head, no red ember pixels on the dress)
    # (Ch8 art r34 P2: from dy -14 rising 25 px they glinted on her hair: from the gown now, rising to the chest)
    T('sing_up', OR_TGT, 'LIGHT', 2, 3, 18, count=7, stagger=3, rx=10, ry=6, dy=12, vy=-16, rvx=4, flags=F_SMALL | F_BLINK),
    T('glim_up', OR_FEET, 'STARS', 2, 2, 28, count=8, stagger=2, rx=14, vy=-30, rvy=10, flags=F_SMALL | F_BLINK),
    # Orla's release: the lights rise out of her body, not off the floor (glim_up starts at the picture's feet, which
    # for her is the pedestal's base: Ch8 art r27 P1, two stars sat on the floor below it)
    # (Ch8 art r34 P2: rising 37 px from the centre they sat on her head and top-left as she faded: from the gown)
    T('release_up', OR_TGT, 'STARS', 2, 2, 18, count=8, stagger=2, rx=12, ry=6, dy=16, vy=-14, rvy=4, flags=F_SMALL | F_BLINK),
    T('rad_star', OR_SKY, 'STAR', 2, 2, 20, count=4, stagger=3, rx=28, vy=60, rvx=8, flags=F_BLINK),
    T('starfall', OR_SKY, 'STAR', 2, 1, 24, count=4, stagger=6, rx=24, vx=-20, vy=72, rvx=6, dx=40),
    T('starhit', OR_TGT, 'IMPACT', 3, 2, 10, count=4, stagger=6, rx=16, ry=12, flags=F_ONCE),
    T('keeper', OR_TGT, 'EMBER', 2, 3, 30, count=6, stagger=2, rx=16, ry=16, vy=-12, flags=F_BLINK | F_SMALL),   # (r7 P2-6: the green GLOW read as a heal on the boss)
    # heal / buff
    T('heal_up', OR_FEET, 'MOTE', 2, 3, 30, count=7, stagger=3, rx=10, vy=-22, rvx=4, flags=F_SMALL | F_BLINK),
    T('heal_glow', OR_TGT, 'GLOW', 2, 4, 24, count=2, stagger=6, ry=6, flags=F_ONCE),
    T('revive', OR_ABOVE, 'STAR', 2, 2, 30, count=6, stagger=3, rx=8, vy=24, flags=F_BLINK),
    T('buff_spk', OR_TGT, 'STAR', 2, 2, 22, count=4, stagger=4, rx=10, ry=12, vy=-10, flags=F_BLINK),
    T('buff_up', OR_FEET, 'CHEVRON', 1, 2, 24, count=3, stagger=6, vy=-28, flags=F_BLINK),
    T('debuff', OR_ABOVE, 'CHEVRON', 1, 2, 24, count=3, stagger=6, vy=28, flags=F_BLINK),
    # the Warden's pendulum: the bob swings down out of the face in an arc through its target and up the far
    # side (vy down, ay pulling back up: the lowest point at frame 16), two afterimages behind it
    # (sprite review r11: the arc swept through the whole party and off screen, then one number on Mira: now it
    # swings straight at its target and stops there for the hit)
    T('pendbob', OR_SHOT, 'BOB', 1, 2, 12, count=3, stagger=1, dy=-20),
    # the Warden arms' plain blows (FX_HIT_WHEEL..HOOK): a spinning cog, three frost talons, the hook on its chain
    T('cogshot', OR_SHOT, 'COG', 1, 2, 12, dy=-30),   # dy: from the wheel at the arm's top, not its post (sprite review r10)
    T('rakeshot', OR_SHOT, 'SHARD', 1, 2, 12, count=3, stagger=1, ry=6),
    T('eyeshot', OR_SHOT, 'GSHARD', 2, 2, 12, count=3, stagger=2, ry=6),
    T('tickhead', OR_SHOT, 'IMPACT', 2, 4, 12, count=1),   # Tick: a bright burst leads a close star trail (FX review r21 P1-3: 3 stars read as 2 glints)
    T('tickshot', OR_SHOT, 'STAR', 2, 2, 12, count=6, stagger=1),   # Tick: a trail of stars along one line to the target (r12 P1-1; r20: spread stars hid the target, one star read as nothing)
    T('thrustshot', OR_SHOT, 'WIND', 1, 2, 8, count=3, stagger=1, ry=3, dx=38, dy=-4),   # Corvane's sabre: from the tip
    T('hookswing', OR_SHOT, 'BOB', 1, 2, 14, dy=-10),   # straight at its target (sprite review r10: an
    # OR_CASTER throw with vx=+160 was mirrored for an enemy caster and flew off screen left; -160 fell short)
    # fire
    T('fireball', OR_SHOT, 'FIREBALL', 2, 2, 14),
    T('emberfly', OR_SHOT, 'EMBER', 2, 2, 16, count=4, stagger=2, ry=4, flags=F_SMALL),
    T('fireburst', OR_TGT, 'FLAME', 4, 2, 18, count=4, stagger=2, rx=10, ry=6, vy=-14),
    T('burn_up', OR_FEET, 'FLAME', 4, 2, 20, count=5, stagger=2, rx=10, vy=-26, rvx=4),   # the heal column catching fire
    T('flamecol', OR_FEET, 'FLAME', 4, 2, 26, count=6, stagger=3, rx=14, dy=-6, vy=-26, rvy=8),
    T('embers', OR_FEET, 'EMBER', 2, 2, 34, count=8, stagger=3, rx=16, vy=-30, rvx=6, rvy=12, flags=F_SMALL | F_BLINK),
    T('smokeup', OR_TGT, 'SMOKE', 2, 6, 24, count=2, stagger=8, rx=10, vy=-10, flags=F_ONCE),
    # frost
    T('iceshot', OR_SHOT, 'SHARD', 1, 2, 14),
    T('icehit', OR_TGT, 'CRYSTAL', 3, 3, 14, flags=F_ONCE),
    T('hail', OR_SKY, 'SHARD', 1, 2, 22, count=6, stagger=3, rx=24, vy=80, rvy=16),
    T('hailbreak', OR_TGT, 'CRYSTAL', 3, 2, 12, count=4, stagger=4, rx=8, ry=8, flags=F_ONCE),   # (rx/ry 16/14 left
    # crystals off thin targets: stray glints by the Warden arms, Ch8 art r32)
    T('flakes', OR_TGT, 'FLAKE', 1, 2, 40, count=8, stagger=2, rx=20, ry=20, vy=6, rvx=8, flags=F_SMALL | F_BLINK),
    T('breath', OR_CASTER, 'FLAKE', 1, 2, 30, count=10, stagger=2, ry=4, vx=-70, rvy=10, dx=-20, dy=-10, flags=F_SMALL),   # from the mouth (front, upper: sprite r12)
    # storm
    T('wind', OR_TGT, 'WIND', 1, 2, 18, count=4, stagger=2, rx=8, ry=18, dx=-48, vx=96, rvx=16),
    T('leaves', OR_TGT, 'STARS', 1, 2, 22, count=5, stagger=2, ry=16, dx=-30, vx=72, vy=-6, rvy=10, flags=F_SMALL),
    T('bolt0', OR_ABOVE, 'BOLT', 2, 1, 12, dy=-16),
    T('bolt1', OR_ABOVE, 'BOLT', 2, 1, 12, dy=0),
    T('bolt2', OR_ABOVE, 'BOLT', 2, 1, 12, dy=16),
    T('bolt3', OR_ABOVE, 'BOLT', 2, 1, 12, dy=32),
    T('zap', OR_TGT, 'IMPACT', 3, 2, 10, count=3, stagger=2, rx=12, ry=12, flags=F_ONCE),
    # water
    T('bubbles', OR_FEET, 'BUBBLE', 2, 3, 36, count=10, stagger=2, rx=18, vy=-28, rvx=6, rvy=10, flags=F_SMALL | F_BLINK),
    T('bubshot', OR_SHOT, 'BUBBLE', 2, 3, 16, count=5, stagger=2, ry=6, flags=F_SMALL),
    T('splash', OR_FEET, 'SPLASH', 2, 4, 16, count=2, stagger=4, rx=10, flags=F_ONCE),
    T('crest', OR_TGT, 'WAVE', 2, 3, 22, count=2, stagger=6, dx=-56, vx=88, ry=4),
    T('drops', OR_TGT, 'DROP', 1, 2, 24, count=6, vy=-30, ay=4, rvx=22, rvy=10, flags=F_SMALL),
    T('whirl', OR_TGT, 'WAVE', 1, 2, 30, count=3, stagger=8, flags=F_BLINK),   # (RING became the Wheel Arm's COG)
    # dark
    T('wisp_in', OR_DRAIN, 'WISP', 2, 3, 20, count=4, stagger=3, rx=8, ry=8),
    T('wisps', OR_TGT, 'WISP', 2, 3, 24, count=5, stagger=3, rx=18, ry=14, vy=-8, flags=F_BLINK),
    T('notes', OR_TGT, 'NOTE', 1, 2, 36, count=5, stagger=4, rx=18, ry=6, vy=-14, rvx=8, flags=F_SMALL | F_BLINK),
    T('zzz', OR_ABOVE, 'ZED', 1, 2, 40, count=3, stagger=8, rx=6, dy=24, vy=-10, vx=6, flags=F_SMALL | F_BLINK),
    T('ink', OR_TGT, 'WISP', 2, 3, 20, count=4, stagger=2, rx=10, ry=10, flags=F_ONCE),
    # physical arts
    T('anchor', OR_ABOVE, 'ANCHOR', 1, 2, 16, vy=60, ay=12, dy=-24, size=2),
    T('aim', OR_TGT, 'CROSS', 1, 2, 30, flags=F_BLINK),
    T('muzzle', OR_CASTER, 'MUZZLE', 2, 2, 8, dx=-14, dy=-2, flags=F_ONCE),
    # an enemy gun's flash and smoke (dx/vx are mirrored for an enemy caster: negative = toward the party)
    T('emuzzle', OR_CASTER, 'MUZZLER', 2, 2, 6, dx=-22, dy=-4, flags=F_ONCE),
    T('esmoke', OR_CASTER, 'SMOKE', 3, 4, 28, count=2, stagger=3, dx=-24, dy=-6, rx=4, ry=3, vx=-14, vy=-10,
      flags=F_ONCE),
    T('lgmuzzle', OR_CASTER, 'MUZZLER', 2, 2, 6, dx=-28, dy=-6, flags=F_ONCE),   # the Long Gun's barrel tip
    T('lgsmoke', OR_CASTER, 'SMOKE', 3, 4, 28, count=3, stagger=3, dx=-30, dy=-4, rx=4, ry=3, vx=-14, vy=-10,
      flags=F_ONCE),
    T('boom', OR_TGT, 'FIREBALL', 2, 2, 14, count=3, stagger=4, rx=14, ry=10, flags=F_ONCE),
    T('boomsmoke', OR_TGT, 'SMOKE', 3, 4, 20, count=3, stagger=4, rx=14, ry=10, vy=-8, flags=F_ONCE),
    # boss deaths
    T('bexplode', OR_RECT, 'FIREBALL', 2, 2, 14, count=1, flags=F_ONCE),
    T('bspark', OR_RECT, 'IMPACT', 3, 2, 10, count=1, flags=F_ONCE),
    T('bsmoke', OR_RECT, 'SMOKE', 3, 5, 24, count=1, vy=-10, flags=F_ONCE),
    T('bflame', OR_RECT, 'FLAME', 4, 2, 24, count=1, vy=-24),
    T('bshard', OR_RECT, 'SHARD', 2, 2, 30, count=1, vy=-50, ay=6, rvx=40, rvy=20),
    T('gshard', OR_RECT, 'GSHARD', 2, 2, 30, count=1, vy=-50, ay=6, rvx=40, rvy=20),
    T('bcog', OR_RECT, 'COG', 1, 2, 30, count=1, vy=-44, ay=6, rvx=36, rvy=20),   # Warden arm burst (Ch8 art r37)
    T('bwisp', OR_RECT, 'WISP', 2, 3, 30, count=1, vy=-20, flags=F_BLINK),
    T('bbubble', OR_RECT, 'BUBBLE', 2, 3, 30, count=2, vy=-24, flags=F_SMALL | F_BLINK),
    T('bfeather', OR_RECT, 'STARS', 1, 2, 40, count=2, vx=30, vy=-6, rvx=16, rvy=12, flags=F_SMALL | F_BLINK),
]
TMPL = {t.name: t for t in TEMPLATES}

# ---------------------------------------------------------------------------
# effect scripts
# ---------------------------------------------------------------------------
OPS = {   # name: (code, argument kinds: b = byte, w = word, t = template label)
    'end': (0, ''), 'wait': (1, 'b'), 'sfx': (2, 'b'), 'pose': (3, 'b'),
    'tint': (4, 'bbbbbb'),        # cgadsub, cgwsel, r, g, b, frames: ramp the fixed colour
    'untint': (5, 'b'),           # frames: ramp back to 0, then colour math off
    'spawn': (6, 't'),            # particle template, from each target (or the caster)
    'win': (7, 'bbbbb'),          # window, shape, p1, p2, p3 (see bt_fx.asm FxOpWin)
    'winoff': (8, ''),
    'quake': (9, 'bb'),           # amplitude px, frames
    'mosaic': (10, 'bb'),         # size 0-15, frames to ramp there
    'wave': (11, 'bb'),           # amplitude px, frames (BG1 per-line sine)
    'hitflash': (12, 'b'),        # flash the targets (enemy white / member red) n frames
    'cycle': (13, 'b'),           # 1 = cycle the fire colours of palette 4, 0 = stop
    'flash': (14, 'bb'),          # white flash on every layer: strength 0-31, frames
    'sub': (15, 'w'),             # call a script, returns at its 'end'
    'objblend': (16, 'b'),        # 1 = effect sprites translucent (half add over BG1+BG2), 0 = off
    'paltint': (17, 'bbbb'),      # r, g, b, frames: fade the slot's (death) palette toward a colour
    'shred': (18, 'bb'),          # frames, mode (0 random, 1 top down, 2 bottom up): scanline dissolve of fx_slot
    'erase': (19, ''),            # remove fx_slot's picture now
    'rect': (20, 'tbb'),          # template, count, stagger: particles at random points of fx_slot
    'flashslot': (21, 'b'),       # flash fx_slot white n frames
    'sink': (22, 'bb'),           # px, frames: BG1 lines of fx_slot slide down (needs the motion hook)
    'shake': (23, 'b'),           # b_shk on every target (frames)
    'm7jolt': (24, 'bbb'),        # Mode 7 only: zoom (+in), angle (signed), ease shift 0-7 (each frame loses 1/2^(n+1)); 8+ holds
    'subscr': (25, 'b'),          # TS layers (2 = BG2 backdrop) for a CW_SUB tint: BG1 adds onto the backdrop; 0 after
    'palset': (26, 'bbbb'),
    'impact': (27, ''),
    'm7fall': (28, ''),           # Mode 7: the plane topples out (spin, shrink, drop: the lens's death)           # the Art's numbers land now (BT_FXIMP; else after the script), r19       # r, g, b, amount 0-32: the slot's palette lerped that far toward the colour, now
}
# shapes for 'win'
W_COLUMN, W_BEAM, W_RAYS, W_LETTER, W_IRIS, W_CONE = 1, 2, 3, 4, 5, 6
W_OVAL = 5           # p1 half-width, p2 half-height, p3 centre line; centred on the first target, grows over 24 f
# CGADSUB values
ADD_STAGE = 0x23     # add: BG1 BG2 backdrop
ADD_ALL = 0x37       # add: BG1 BG2 BG3 OBJ backdrop
SUB_STAGE = 0xA3     # subtract: BG1 BG2 backdrop
ADD_BG1 = 0x21
ADD_BG1_ONLY = 0x01  # add: BG1 only (Ch8 art r37: the backdrop bit lit a band at Orla's seat line)
# CGWSEL: $10 = math only inside the colour window, $00 everywhere
CW_IN = 0x10
CW_OUT = 0x20        # math only outside the window: dim the stage, the shape keeps its light
CW_ALL = 0x00
QB1 = 0x40           # quake amplitude flag: BG1 only (the backdrop's per-line sky can't follow BG2)
CW_SUB = 0x02        # add the subscreen (see 'subscr') instead of the fixed colour

SFX = {}


def S(*ops):
    return list(ops)


# common pieces
HIT_SMALL = [('hitflash', 8)]
FX = {}
FX['none'] = S(('pose', 4), ('sfx', 'MAGIC'), ('wait', 16), ('pose', 0), ('end',))
FX['glimmer'] = S(   # (p2 1: the column narrows toward the top, a shaft, not a clipped rectangle: review r11 P2-4)
    ('pose', 4), ('sfx', 'SHIMMER'), ('win', 1, W_COLUMN, 14, 1, 0),
    ('tint', ADD_STAGE, CW_IN, 10, 10, 6, 6), ('spawn', 'glim_up'), ('wait', 10),
    ('spawn', 'glim_spk'), ('hitflash', 8), ('wait', 10), ('untint', 8), ('wait', 8),
    ('winoff',), ('pose', 0), ('end',))
FX['radiance'] = S(   # a shaft of light drops on each foe (Lighthouse has the turning rays: FX review r4 P2-10)
    ('pose', 4), ('sfx', 'SHIMMER'), ('win', 1, W_COLUMN, 16, 0, 0),
    ('tint', ADD_STAGE, CW_IN, 12, 12, 8, 6), ('spawn', 'rad_star'), ('wait', 12),
    ('spawn', 'glim_spk'), ('hitflash', 10), ('quake', 1, 10), ('wait', 14),
    ('untint', 10), ('wait', 10), ('winoff',), ('pose', 0), ('end',))
FX['starfall'] = S(
    ('pose', 4), ('tint', SUB_STAGE, CW_ALL, 10, 10, 6, 12), ('wait', 10), ('sfx', 'SHIMMER'),
    ('spawn', 'starfall'), ('wait', 16), ('spawn', 'starhit'), ('sfx', 'STORM'),
    ('quake', 2, 20), ('hitflash', 16), ('wait', 18), ('flash', 12, 1), ('wait', 6),
    ('untint', 12), ('wait', 12), ('pose', 0), ('end',))
FX['keeper'] = S(
    # a round firelit pool on the target while the stage darkens around it, then a warm
    # bloom (the old flat yellow W_BEAM rectangle read as debug art, and its white
    # flash washed the screen: FX review r4)
    ('pose', 4), ('sfx', 'SHIMMER'), ('win', 1, W_CONE, 18, 0, 0),
    ('tint', SUB_STAGE, 0x20, 12, 10, 6, 10), ('wait', 10),
    ('sfx', 'FIRE'), ('spawn', 'keeper'), ('wave', 3, 30), ('hitflash', 16), ('quake', 2, 16),
    ('wait', 16), ('untint', 6), ('wait', 6), ('tint', ADD_STAGE, CW_ALL, 8, 5, 1, 3), ('wait', 6),   # (r8: 14,8,1 saturated Corvane's coat into gold stripes)
   
    ('untint', 10), ('wait', 10), ('winoff',), ('pose', 0), ('end',))
FX['mend'] = S(
    ('pose', 4), ('sfx', 'SHIMMER'), ('win', 1, W_COLUMN, 12, 0, 0),
    ('tint', ADD_STAGE, CW_IN, 4, 10, 4, 6), ('spawn', 'heal_up'), ('spawn', 'heal_glow'),
    ('wait', 22), ('untint', 8), ('wait', 8), ('winoff',), ('pose', 0), ('end',))
FX['lighthouse'] = S(
    # the stage dims everywhere but the turning rays (on pale backdrops an added colour
    # saturates and the rays vanish: presentation review r2 P1)
    ('pose', 4), ('sfx', 'SHIMMER'), ('win', 1, W_RAYS, 3, 1, 0),
    # (r14 P1-4: 11,11,7 in 8 frames read as hard dark boxes as the rays opened, 3/3: lighter, over 16)
    # (FX review r21 P2-7, 2/3: on the dark clock stage the dimmed outside still read as a hard dark blob over the
    # left half: about half as deep, eased in over 20)
    ('tint', SUB_STAGE, CW_OUT, 4, 4, 2, 20), ('spawn', 'heal_up'), ('wait', 18),
    ('spawn', 'heal_glow'), ('wait', 30), ('untint', 10), ('wait', 10), ('winoff',),
    ('pose', 0), ('end',))
FX['revive'] = S(
    ('pose', 4), ('sfx', 'SHIMMER'), ('win', 1, W_COLUMN, 10, 0, 0),
    ('tint', ADD_STAGE, CW_IN, 12, 12, 8, 10), ('spawn', 'revive'), ('wait', 20),
    ('flash', 8, 4), ('spawn', 'heal_up'), ('wait', 16), ('untint', 8), ('wait', 8), ('winoff',),
    ('pose', 0), ('end',))
FX['buff'] = S(
    # (FX review r21 P2-1, 3/3: the whole-stage warm tint read as a palette glitch on Brace/Rally: the light
    # stays on the heroes now, chevrons and stars rising round each)
    ('pose', 4), ('sfx', 'SHIMMER'), ('spawn', 'buff_up'), ('spawn', 'buff_spk'),
    ('wait', 26), ('wait', 8), ('pose', 0), ('end',))
FX['debuff'] = S(
    ('pose', 4), ('sfx', 'DARK'), ('spawn', 'debuff'), ('hitflash', 8), ('wait', 22), ('pose', 0), ('end',))
FX['lull'] = S(
    ('pose', 4), ('sfx', 'MAGIC'), ('tint', SUB_STAGE, CW_ALL, 4, 4, 0, 10), ('spawn', 'zzz'),
    ('spawn', 'notes'), ('wait', 30), ('untint', 10), ('wait', 10), ('pose', 0), ('end',))
FX['smoke'] = S(   # the shot, then a rolling bank of smoke and ink over the foe, the air hazes
    ('pose', 3), ('sfx', 'MUSKET'), ('spawn', 'muzzle'), ('wait', 4), ('spawn', 'boomsmoke'),
    ('tint', SUB_STAGE, CW_ALL, 6, 6, 4, 8), ('wave', 2, 30), ('spawn', 'ink'), ('wait', 6),
    ('spawn', 'smokeup'), ('spawn', 'boomsmoke'), ('hitflash', 8), ('wait', 18), ('untint', 8), ('wait', 6),
    ('pose', 0), ('end',))
FX['spark'] = S(
    ('pose', 4), ('sfx', 'FIRE'), ('cycle', 1), ('spawn', 'fireball'), ('spawn', 'emberfly'),
    ('wait', 14), ('spawn', 'fireburst'), ('hitflash', 8), ('shake', 10), ('wait', 18), ('cycle', 0),
    ('pose', 0), ('end',))
FX['blaze'] = S(
    ('pose', 4), ('sfx', 'FIRE'), ('cycle', 1),   # a warm glow over the whole stage, not a hard column (review r3)
    ('tint', ADD_STAGE, CW_ALL, 8, 3, 0, 8), ('spawn', 'flamecol'), ('spawn', 'embers'),
    ('wave', 2, 40), ('wait', 12), ('hitflash', 12), ('shake', 12), ('wait', 18),
    ('spawn', 'smokeup'), ('untint', 10), ('wait', 12), ('cycle', 0), ('pose', 0), ('end',))
FX['rime'] = S(
    ('pose', 4), ('sfx', 'FROST'), ('spawn', 'iceshot'), ('wait', 14), ('spawn', 'icehit'),
    ('spawn', 'flakes'), ('hitflash', 8), ('shake', 8), ('wait', 18), ('pose', 0), ('end',))
FX['hailfall'] = S(   # (FX review r13 P2-5: the 4,8,12 wash held ~40 f read as bleached; Ch8 art r30: the small
    # 'flakes' read as stray white "x" sparks over the arms. A cooler, lower wash that eases out sooner, no flakes)
    ('pose', 4), ('sfx', 'FROST'), ('tint', ADD_STAGE, CW_ALL, 1, 4, 8, 10), ('spawn', 'hail'),
    ('wait', 18), ('spawn', 'hailbreak'), ('hitflash', 12), ('shake', 14), ('quake', 1, 12),
    ('untint', 16), ('wait', 18), ('wait', 10), ('pose', 0), ('end',))
FX['breath'] = S(
    ('sfx', 'FROST'), ('tint', ADD_STAGE, CW_ALL, 4, 8, 12, 10), ('spawn', 'breath'),
    ('wait', 20), ('spawn', 'flakes'), ('hitflash', 10), ('wait', 14), ('untint', 10),
    ('wait', 8), ('end',))
FX['gust'] = S(
    ('pose', 4), ('sfx', 'STORM'), ('spawn', 'wind'), ('spawn', 'leaves'), ('wave', 3, 24),
    ('wait', 14), ('hitflash', 8), ('wait', 14), ('pose', 0), ('end',))
FX['thunder'] = S(
    ('pose', 4), ('tint', SUB_STAGE, CW_ALL, 12, 12, 8, 10), ('wait', 10), ('sfx', 'STORM'),
    ('spawn', 'bolt0'), ('spawn', 'bolt1'), ('spawn', 'bolt2'), ('spawn', 'bolt3'),
    ('flash', 12, 1), ('wait', 4), ('flash', 6, 2), ('spawn', 'zap'), ('hitflash', 12),
    ('shake', 16), ('quake', 2, 14), ('wait', 16), ('untint', 10), ('wait', 10), ('pose', 0), ('end',))
FX['tempest'] = S(   # a squall: the stage sways under rain and wind, three bolts one after another, no white
    # flashes (Thunderhead has the two flashes: FX review r4 P2-10)
    ('pose', 4), ('tint', SUB_STAGE, CW_ALL, 14, 12, 4, 10), ('sfx', 'STORM'), ('wave', 5, 50),
    ('spawn', 'wind'), ('spawn', 'drops'), ('wait', 10), ('spawn', 'bolt0'), ('quake', 2, 4), ('wait', 6),
    ('spawn', 'bolt2'), ('spawn', 'leaves'), ('quake', 2, 4), ('wait', 6), ('sfx', 'STORM'), ('spawn', 'bolt3'),
    ('spawn', 'zap'), ('hitflash', 12), ('shake', 16), ('quake', 3, 14), ('wait', 16), ('untint', 10),
    ('wait', 10), ('pose', 0), ('end',))
FX['tidesong'] = S(   # the sea sings: the stage rolls like water, bubbles and notes rise, a sea-green glow
    ('pose', 4), ('sfx', 'WATER'), ('tint', ADD_STAGE, CW_ALL, 0, 4, 5, 10), ('wave', 3, 50),
    ('spawn', 'bubbles'), ('spawn', 'notes'), ('wait', 16), ('spawn', 'heal_up'), ('wait', 18),
    ('untint', 10), ('wait', 10), ('pose', 0), ('end',))
FX['bubble'] = S(
    ('sfx', 'WATER'), ('spawn', 'bubshot'), ('wait', 16), ('spawn', 'splash'), ('spawn', 'drops'),
    ('hitflash', 8), ('wait', 14), ('end',))
FX['tidal'] = S(
    ('pose', 4), ('sfx', 'WATER'), ('spawn', 'crest'), ('wave', 4, 30),
    ('tint', ADD_STAGE, CW_ALL, 0, 3, 6, 8), ('wait', 16), ('spawn', 'splash'), ('spawn', 'drops'),
    ('hitflash', 10), ('shake', 12), ('wait', 18), ('untint', 10), ('wait', 8),
    ('pose', 0), ('end',))
FX['tidal_e'] = S(   # an enemy's Tidal Rush (the Bilge Queen's ~85 to everyone): it sounded like a splash (p04)
    ('pose', 4), ('sfx', 'RUMBLE'), ('spawn', 'crest'), ('wave', 5, 36),
    ('tint', ADD_STAGE, CW_ALL, 0, 4, 8, 8), ('wait', 14), ('sfx', 'WATER'), ('spawn', 'splash'), ('spawn', 'drops'),
    ('sfx', 'THUD'), ('hitflash', 12), ('shake', 14), ('quake', 1, 14), ('wait', 18), ('untint', 10), ('wait', 8),
    ('pose', 0), ('end',))
FX['maelstrom'] = S(
    ('pose', 3), ('sfx', 'WATER'), ('tint', ADD_STAGE, CW_ALL, 0, 5, 12, 10),
    ('spawn', 'whirl'), ('spawn', 'bubbles'), ('wave', 6, 50), ('wait', 20), ('sfx', 'WATER'),
    ('spawn', 'crest'), ('spawn', 'splash'), ('hitflash', 14), ('shake', 16), ('quake', 1, 16),
    ('wait', 20), ('spawn', 'drops'), ('untint', 10), ('wait', 10), ('pose', 0), ('end',))
FX['undertow'] = S(
    ('pose', 2), ('wait', 6), ('pose', 3), ('sfx', 'WATER'), ('spawn', 'crest'), ('wait', 10),
    ('spawn', 'hit'), ('spawn', 'splash'), ('spawn', 'drops'), ('hitflash', 8), ('shake', 10),
    ('wait', 14), ('pose', 0), ('end',))
FX['dark'] = S(
    ('pose', 4), ('sfx', 'DARK'), ('tint', SUB_STAGE, CW_ALL, 8, 10, 4, 10), ('spawn', 'wisps'),
    ('wait', 16), ('hitflash', 10), ('shake', 8), ('wait', 14), ('untint', 10), ('wait', 8),
    ('pose', 0), ('end',))
FX['drain'] = S(
    # (FX review r21 P2-2: the number now lands with the hit ('impact'); the orbs then carry the life to the
    # caster, whose green gain shows as they arrive, BtHitDrain / BT_POPW)
    ('pose', 4), ('sfx', 'DARK'), ('tint', SUB_STAGE, CW_ALL, 8, 10, 4, 8), ('spawn', 'ink'),
    ('hitflash', 10), ('impact',), ('wait', 6), ('spawn', 'wisp_in'), ('wait', 22), ('untint', 8), ('wait', 8),
    ('pose', 0), ('end',))
FX['toll'] = S(
    ('sfx', 'DARK'), ('tint', SUB_STAGE, CW_ALL, 8, 10, 4, 6), ('wave', 4, 30), ('spawn', 'notes'),
    ('quake', 2, 20), ('wait', 16), ('hitflash', 10), ('wait', 14), ('untint', 8), ('wait', 8), ('end',))
FX['gaze'] = S(
    ('sfx', 'DARK'), ('win', 1, W_CONE, 20, 0, 0), ('tint', SUB_STAGE, 0x20, 14, 14, 10, 14),
    ('wait', 10), ('spawn', 'wisps'), ('wait', 12), ('hitflash', 12), ('quake', 2, 16), ('wait', 16),
    ('winoff',), ('untint', 12), ('wait', 10), ('end',))
FX['glare'] = S(
    ('sfx', 'SHIMMER'), ('win', 1, W_BEAM, 2, 14, 0), ('tint', SUB_STAGE, CW_OUT, 10, 10, 7, 6),
    ('wait', 12), ('spawn', 'glim_spk'), ('hitflash', 8), ('wait', 12), ('untint', 8), ('wait', 8),
    ('winoff',), ('end',))
FX['prism'] = S(
    ('sfx', 'SHIMMER'), ('win', 1, W_RAYS, 2, 0, 0), ('tint', SUB_STAGE, CW_OUT, 9, 10, 6, 8),
    ('wait', 14), ('flash', 10, 4), ('hitflash', 10), ('wait', 14), ('untint', 10), ('wait', 8),
    ('winoff',), ('end',))
FX['flare'] = S(
    ('sfx', 'SHIMMER'), ('tint', ADD_STAGE, CW_ALL, 9, 9, 7, 3), ('wait', 4), ('untint', 9), ('spawn', 'glim_spk'),
    ('wait', 16), ('end',))   # (r10: 10 full-white frames hid the arms; r14 P1-4: the 1-frame 'flash' showed as a
    # hard pale rectangle over 3/4 of the stage, 3/3 read a glitch: a warm swell that rises over 3 frames instead)
FX['flame_e'] = S(
    ('sfx', 'FIRE'), ('cycle', 1), ('spawn', 'fireball'), ('wait', 14), ('spawn', 'fireburst'),
    ('hitflash', 8), ('wait', 16), ('cycle', 0), ('end',))
FX['flamewave'] = S(
    ('sfx', 'FIRE'), ('cycle', 1), ('tint', ADD_STAGE, CW_ALL, 10, 3, 0, 8), ('spawn', 'flamecol'),
    ('wait', 16), ('hitflash', 10), ('wait', 14), ('untint', 8), ('wait', 8), ('cycle', 0), ('end',))
FX['icicle'] = S(
    ('sfx', 'FROST'), ('spawn', 'iceshot'), ('wait', 14), ('spawn', 'icehit'), ('hitflash', 8),
    ('wait', 16), ('end',))
FX['thunderclap'] = S(
    ('sfx', 'STORM'), ('spawn', 'bolt0'), ('spawn', 'bolt1'), ('spawn', 'bolt2'), ('spawn', 'bolt3'),
    ('flash', 12, 1), ('wait', 4), ('flash', 6, 2), ('spawn', 'zap'), ('hitflash', 10),
    ('quake', 2, 12), ('wait', 16), ('end',))
FX['wind_e'] = S(
    ('sfx', 'STORM'), ('spawn', 'wind'), ('spawn', 'leaves'), ('wait', 14), ('hitflash', 8),
    ('wait', 14), ('end',))
FX['status_e'] = S(
    ('sfx', 'DARK'), ('spawn', 'ink'), ('hitflash', 6), ('wait', 22), ('end',))
FX['song_e'] = S(
    ('sfx', 'DARK'), ('spawn', 'notes'), ('wait', 26), ('end',))
FX['sleep_e'] = S(
    ('sfx', 'MAGIC'), ('spawn', 'notes'), ('spawn', 'zzz'), ('wait', 30), ('end',))
FX['heal_e'] = S(
    ('sfx', 'SHIMMER'), ('spawn', 'heal_up'), ('spawn', 'heal_glow'), ('wait', 26), ('end',))
FX['buff_e'] = S(
    ('sfx', 'SHIMMER'), ('spawn', 'buff_up'), ('wait', 24), ('end',))
FX['swallow'] = S(
    ('sfx', 'WATER'), ('spawn', 'bubbles'), ('spawn', 'splash'), ('wait', 24), ('end',))
# physical arts
FX['anchor'] = S(
    ('pose', 2), ('wait', 6), ('pose', 3), ('spawn', 'anchor'), ('wait', 14), ('sfx', 'THUD'),
    ('quake', 4, 18), ('spawn', 'dust'), ('spawn', 'hit2'), ('hitflash', 10), ('shake', 18),
    ('wait', 18), ('pose', 0), ('end',))
FX['aim'] = S(
    ('pose', 2), ('spawn', 'aim'), ('wait', 22), ('pose', 3), ('sfx', 'MUSKET'), ('spawn', 'muzzle'),
    ('wait', 4), ('spawn', 'hit'), ('hitflash', 8), ('shake', 10), ('wait', 14), ('pose', 0), ('end',))
FX['deadeye'] = S(
    # the world narrows to the mark while she aims (a closing spotlight), then one shot
    ('pose', 2), ('win', 1, W_CONE, 26, 0, 0), ('tint', SUB_STAGE, 0x20, 10, 10, 8, 10),   # (lighter: r5 P2-10)
    ('spawn', 'aim'), ('wait', 28), ('pose', 3), ('sfx', 'MUSKET'), ('spawn', 'muzzle'),
    # (no stage flash: over the dimmed stage it strobed white, r7 P1-1; the muzzle and the hit flash carry it)
    ('wait', 3), ('spawn', 'crit'), ('spawn', 'critspk'), ('hitflash', 14), ('shake', 20), ('quake', 3, 10),
    ('wait', 18), ('untint', 8), ('wait', 8), ('winoff',), ('pose', 0), ('end',))
FX['broadside'] = S(
    ('pose', 3), ('sfx', 'CANNON'), ('spawn', 'muzzle'), ('wait', 4), ('spawn', 'muzzle'), ('wait', 6),
    ('cycle', 1), ('spawn', 'boom'), ('sfx', 'FIRE'), ('quake', 3, 20), ('hitflash', 12), ('shake', 16),
    ('wait', 10), ('spawn', 'boomsmoke'), ('wait', 14), ('cycle', 0), ('pose', 0), ('end',))
FX['volley'] = S(   # (FX review r19 P1-1: the marines' shots had no projectile: a muzzle flash, then shots fly)
    ('sfx', 'MUSKET'), ('spawn', 'emuzzle'), ('spawn', 'volleyshot'), ('wait', 8), ('sfx', 'THUD'), ('spawn', 'hit2'),
    ('hitflash', 8), ('quake', QB1 | 3, 12), ('wait', 16), ('end',))
# a gun fires (the Meridian's Long Guns, the fort's guns; towers r1 showcase #10): the muzzle flash as a warm
# cone window from the gun, the shock running down the screen as a per-line BG1 ripple (enemy-motion hook),
# a quake, a short white flash, smoke. ~40 frames
FX['cannon'] = S(   # muzzle flash at the barrel, a warm (not white) add, a kick, smoke; the shell bursts on the party
    ('sfx', 'CANNON'), ('spawn', 'emuzzle'), ('tint', ADD_STAGE, CW_ALL, 7, 4, 0, 2),   # (r7 P2-4: lower wash; r16: 2-frame rise)
    ('quake', 2, 6),
    ('spawn', 'esmoke'), ('wait', 3), ('untint', 8), ('wait', 6),
    ('cycle', 1), ('spawn', 'boom'), ('wave', 3, 16), ('quake', 3, 12), ('hitflash', 10), ('wait', 8),
    ('spawn', 'boomsmoke'), ('wait', 18), ('cycle', 0), ('end',))
FX['crush'] = S(
    ('sfx', 'THUD'), ('spawn', 'hit2'), ('spawn', 'dust'), ('quake', 3, 14), ('hitflash', 10),
    ('wait', 18), ('end',))
FX['bite'] = S(   # (FX review r18 P1-1: 18 f of claw marks before the number read as dead air; a jolt on the bite)
    ('sfx', 'CLAW'), ('spawn', 'claw'), ('hitflash', 8), ('quake', 3, 8), ('wait', 8), ('end',))
FX['sting'] = S(
    ('sfx', 'CLAW'), ('spawn', 'hit'), ('spawn', 'ink'), ('hitflash', 8), ('quake', 2, 8), ('wait', 8), ('end',))
FX['rewind'] = S(
    ('sfx', 'SHIMMER'), ('mosaic', 6, 10), ('spawn', 'heal_up'), ('wait', 16), ('mosaic', 0, 10),
    ('wait', 12), ('end',))
FX['pendulum'] = S(
    ('sfx', 'SWING'), ('wave', 4, 20), ('spawn', 'hit2'), ('quake', 3, 14), ('hitflash', 10),
    ('wait', 18), ('end',))
FX['lastlight'] = S(
    ('sfx', 'DARK'), ('win', 1, W_CONE, 26, 0, 0), ('tint', SUB_STAGE, 0x20, 20, 20, 16, 20),
    ('wait', 16), ('spawn', 'wisps'), ('wave', 4, 30), ('wait', 10), ('flash', 12, 1),
    ('hitflash', 14), ('quake', 3, 20), ('wait', 18), ('winoff',), ('untint', 14), ('wait', 12), ('end',))

# ---- Ch7: the Meridian's battery and Admiral Corvane (battle FX r3) ----
FX['long_gun'] = S(   # the Long Gun fires: a muzzle flash at the barrel, a warm 3-step add, a kick, smoke
    ('sfx', 'CANNON'), ('spawn', 'lgmuzzle'), ('tint', ADD_STAGE, CW_ALL, 11, 6, 0, 2), ('quake', 3, 8),
    ('spawn', 'lgsmoke'), ('wait', 3), ('untint', 4), ('wait', 6),
    ('cycle', 1), ('spawn', 'boom'), ('quake', 4, 14), ('wave', 3, 18), ('hitflash', 10), ('shake', 14),
    ('wait', 8), ('spawn', 'boomsmoke'), ('wait', 18), ('cycle', 0), ('end',))
FX['gun_command'] = S(   # the gun captain's order: a brass flash and the battery steadies
    ('sfx', 'BUFF'), ('tint', ADD_STAGE, CW_ALL, 6, 4, 0, 4), ('spawn', 'buff_up'),
    ('quake', 1, 8), ('wait', 18), ('untint', 8), ('wait', 6), ('end',))
FX['gun_rally'] = S(
    ('sfx', 'BUFF'), ('tint', ADD_STAGE, CW_ALL, 8, 6, 2, 3), ('spawn', 'buff_up'), ('spawn', 'glim_up'),
    ('quake', 2, 10), ('wait', 12), ('untint', 8), ('wait', 8), ('end',))   # (r16 P2-6: was a 2-frame white flash)
FX['corvane_volley'] = S(   # three quick shots, each finding someone
    ('sfx', 'THUD'), ('spawn', 'muzzle'), ('spawn', 'hit'), ('quake', 1, 4), ('wait', 6),
    ('sfx', 'THUD'), ('spawn', 'muzzle'), ('spawn', 'hit2'), ('quake', 1, 4), ('wait', 6),
    ('sfx', 'CANNON'), ('spawn', 'muzzle'), ('spawn', 'hit'), ('hitflash', 8), ('quake', 2, 8),
    ('shake', 10), ('wait', 16), ('end',))
FX['corvane_broadside'] = S(   # the Admiral's broadside: the deck holds its breath, then every gun
    ('win', 1, W_LETTER, 22, 0, 0), ('tint', SUB_STAGE, CW_ALL, 8, 8, 4, 12), ('sfx', 'CLASH'),
    ('wait', 16), ('untint', 2), ('flash', 12, 1), ('sfx', 'CANNON'), ('cycle', 1), ('spawn', 'boom'),
    ('quake', 5, 30), ('wave', 5, 32), ('hitflash', 14), ('shake', 20), ('wait', 7), ('sfx', 'CANNON'),
    ('spawn', 'boom'), ('flash', 6, 2), ('wait', 12), ('spawn', 'boomsmoke'), ('winoff',), ('wait', 16),
    ('cycle', 0), ('end',))
FX['corvane_command'] = S(
    ('sfx', 'CLASH'), ('tint', ADD_STAGE, CW_ALL, 10, 8, 2, 4), ('spawn', 'buff_up'),
    ('wait', 18), ('untint', 8), ('wait', 6), ('end',))
FX['corvane_rally'] = S(
    ('sfx', 'CLASH'), ('tint', ADD_STAGE, CW_ALL, 12, 8, 2, 4), ('spawn', 'buff_up'),   # (r16: no white flash first)
    ('spawn', 'glim_up'), ('quake', 2, 12), ('wait', 20), ('untint', 8), ('wait', 6), ('end',))
# ---- Ch8: the Warden (battle FX r3) ----
# In the face phase (Mode 7) mosaic and additive tints do nothing (bt_fx.asm FxOpMosaic/FxOpTint): each Art
# gets its own move of the face instead (m7jolt), so they stop sharing one look (FX review r4 P2-8). The
# mosaic/tint ops stay for the Warden outside Mode 7.
FX['warden_tick'] = S(   # the Clock ticks: two snaps of the face, a hand's twitch each way, the picture skips
    # (sprite review r12 P1-1: nothing travelled to the target, 3/3: the first tick sends gold pulses that arrive with
    # the second, which lands with a spark)
    ('sfx', 'SWING'), ('m7jolt', 30, 4, 0), ('mosaic', 3, 2), ('tint', ADD_STAGE, CW_ALL, 7, 6, 2, 2),
    ('quake', 2, 4), ('spawn', 'tickhead'), ('spawn', 'tickshot'), ('wait', 4), ('mosaic', 0, 4), ('untint', 4), ('wait', 10), ('sfx', 'SWING'),
    ('m7jolt', 40, -5, 0), ('mosaic', 3, 2), ('tint', ADD_STAGE, CW_ALL, 7, 6, 2, 2), ('spawn', 'hit2'), ('impact',), ('hitflash', 10),
    ('shake', 10), ('quake', 2, 4), ('wait', 4), ('mosaic', 0, 4), ('untint', 8), ('wait', 10), ('end',))
FX['warden_pendulum'] = S(   # the great pendulum passes: the face sways with it, then the blow (no 'flash': Mode 7
    # fights have no stage-only colour math, so a flash whitens the windows too)
    # (sprite review r6 P1: no pendulum ever swung; now the bob swings out of the face through the target)
    ('sfx', 'SWING'), ('m7jolt', 0, 10, 3), ('spawn', 'pendbob'), ('quake', 2, 10),   # (no wave: as the Hook Arm's it bent all four arms into S-curves, sprite review r7 P1) ('wait', 10),
    ('m7jolt', 0, -20, 3), ('wait', 12), ('sfx', 'THUD'), ('m7jolt', 24, 0, 1), ('spawn', 'hit2'), ('impact',),
    ('hitflash', 12), ('quake', 4, 14), ('shake', 14), ('wait', 6), ('end',))   # (the number came 24 f after the spark, r11 check)
FX['warden_gaze'] = S(   # the face leans in on the one it sees while the world goes dark round them
    ('sfx', 'DARK'), ('win', 1, W_CONE, 16, 0, 0), ('tint', SUB_STAGE, 0x20, 18, 18, 14, 14),
    ('mosaic', 2, 14), ('m7jolt', 8, 0, 5), ('wait', 3), ('m7jolt', 8, 0, 5), ('wait', 3),
    ('m7jolt', 8, 0, 5), ('wait', 3), ('m7jolt', 8, 0, 5), ('wait', 4), ('spawn', 'wisps'), ('wave', 3, 30),
    ('wait', 8), ('m7jolt', -40, 0, 1), ('hitflash', 12),
    ('quake', 2, 16), ('wait', 16), ('mosaic', 0, 8), ('winoff',), ('untint', 12), ('wait', 10), ('end',))
FX['warden_starve'] = S(   # it eats the light: the face draws back as everything dims but the victims
    ('sfx', 'DARK'), ('win', 1, W_CONE, 30, 0, 0), ('tint', SUB_STAGE, 0x20, 22, 22, 18, 24),
    ('m7jolt', -12, 0, 6), ('spawn', 'ink'), ('wait', 4), ('m7jolt', -12, 0, 6), ('wait', 4),
    ('m7jolt', -12, 0, 6), ('wait', 4), ('hitflash', 12), ('spawn', 'wisp_in'), ('wait', 30), ('winoff',),
    ('untint', 14), ('wait', 10), ('end',))
FX['warden_rewind'] = S(   # it winds itself back: the face turns back and the picture blurs
    ('sfx', 'SHIMMER'), ('m7jolt', 0, -24, 2), ('mosaic', 8, 12), ('wave', 4, 40), ('spawn', 'heal_up'),
    ('wait', 10), ('m7jolt', 0, 8, 2), ('wait', 8), ('mosaic', 0, 12), ('wait', 14), ('end',))
FX['warden_lastlight'] = S(   # every light goes out and the face falls away into the dark, then rushes in
    ('sfx', 'DARK'), ('tint', SUB_STAGE, CW_ALL, 24, 24, 20, 20), ('m7jolt', -30, 0, 7), ('wait', 10),
    ('m7jolt', -30, 0, 7), ('spawn', 'wisps'), ('wait', 14), ('sfx', 'THUD'), ('m7jolt', 80, 0, 2),
    ('untint', 4), ('hitflash', 14), ('quake', 3, 20), ('shake', 14), ('wait', 18), ('end',))
FX['arm_crush'] = S(   # a Clock arm comes down like a hammer (sprite review r9: its cog flies to the target first)
    ('sfx', 'SWING'), ('spawn', 'cogshot'), ('wait', 12), ('sfx', 'THUD'), ('spawn', 'hit2'), ('spawn', 'dust'), ('flash', 10, 2),
    ('quake', 4, 16), ('hitflash', 10), ('shake', 14), ('wait', 18), ('end',))
# the stop (RULE_STOP, FX_STOP): the Warden at 25%: the hands jar, tick slower, and stand still
FX['stop'] = S(   # the hands jar, the stage greys, three ticks each slower, stillness, then the face cracks
    # and falls away into the dark (the face phase ended on a plain fade: FX review r4 P2-9). No mosaic (r3).
    # (FX review r19 P1-2: ~70 f of still dim before the shards, and the whole clock stayed until the fade: the
    # ticks are shorter and bigger, and after the shards the face falls away into black)
    ('sfx', 'CLASH'), ('flashslot', 10), ('m7jolt', 30, 6, 1), ('quake', 4, 12), ('wait', 10),
    ('tint', SUB_STAGE, CW_ALL, 7, 9, 10, 24), ('sfx', 'SWING'), ('m7jolt', 20, -6, 2), ('quake', 3, 10), ('wait', 8),
    ('sfx', 'SWING'), ('m7jolt', 14, 5, 2), ('quake', 3, 10), ('wait', 8), ('sfx', 'SWING'), ('m7jolt', 8, -3, 2),
    ('quake', 2, 10), ('wait', 10),   # (FX review r20 P2-4: still ~40 f of still dim before the shards)
    # (FX review r21 P1-1: a comment had swallowed the first shard burst, and the room no longer spun: lost 0/3.
    # The girders tilt and collapse again, with three dense shard bursts)
    ('sfx', 'CLASH'), ('flashslot', 6), ('rect', 'gshard', 12, 2), ('rect', 'bspark', 10, 2), ('quake', 4, 12),
    ('rect', 'bspark', 8, 3), ('m7jolt', -40, 0, 8), ('wait', 8), ('m7fall',), ('rect', 'gshard', 12, 2),
    # (r21 round 2: the spin bared the plane's black corners and edges ~40 f in: the room fades out under the
    # subtract tint over 32 f as it topples, so only the falling shards are left by then; OBJ isn't in the math)
    ('tint', SUB_STAGE, CW_ALL, 31, 31, 31, 32),
    ('wait', 6), ('rect', 'gshard', 10, 3), ('rect', 'bspark', 8, 3),
    # and it stays dark into the fade-out: untinting brought the whole gold face back for a second (review r5 P1-3)
    ('wait', 50), ('end',))   # (r8: ~70 f near-black stall cut)
# the song (FX_SING1-4, BtActSing): each verse a bigger kept light leaves Orla
# FX review r6 P2-1: a whole-stage 'flash' in a verse lifted everything to flat grey for a frame; the verses swell
# their own (window) tint instead
# Ch8 art r38 (3/3, full-window brightness pops at each verse): the swells are about half as strong, warmer
# (no blue), and ramp in and out over 20-24 frames instead of 4-14, so a verse warms the room instead of popping
FX['sing1'] = S(
    ('spawn', 'sing_up'), ('tint', ADD_STAGE, CW_ALL, 3, 2, 0, 20), ('wait', 24),
    ('spawn', 'sing_up'), ('wait', 16), ('untint', 20), ('wait', 8), ('end',))
FX['sing2'] = S(
    # (Ch8 art r27: the W_COLUMN window was a hard-edged box through her face: a soft whole-stage swell)
    ('tint', ADD_STAGE, CW_ALL, 3, 2, 0, 20), ('spawn', 'sing_up'),
    ('wait', 26), ('spawn', 'sing_up'), ('wait', 16), ('untint', 20), ('wait', 8), ('end',))
FX['sing3'] = S(
    ('tint', ADD_STAGE, CW_ALL, 4, 3, 0, 20), ('spawn', 'sing_up'),
    ('tint', ADD_STAGE, CW_ALL, 5, 3, 1, 28), ('wave', 2, 40), ('wait', 20), ('spawn', 'sing_up'),
    ('wait', 20), ('untint', 24), ('wait', 8), ('end',))
FX['sing4'] = S(
    ('win', 1, W_RAYS, 2, 0, 0), ('tint', ADD_STAGE, CW_IN, 6, 4, 1, 20),   # (Ch8 art r26: the 17,14,7 peak
    ('spawn', 'sing_up'), ('wait', 18), ('tint', ADD_STAGE, CW_IN, 8, 6, 2, 12),   # washed her out to flat white)
    ('spawn', 'sing_up'), ('wait', 26), ('untint', 20), ('wait', 10), ('winoff',), ('end',))

ART_FX = {   # party arts
    'Glimmer': 'glimmer', 'Mend': 'mend', 'Beacon': 'buff', 'Radiance': 'radiance',
    'Restore': 'revive', 'Lighthouse': 'lighthouse', 'Keeper Flame': 'keeper',
    'Undertow': 'undertow', 'Brace': 'buff', 'Riptide': 'tidal', 'Anchor Drop': 'anchor',
    'Maelstrom': 'maelstrom', 'Spark': 'spark', 'Rime': 'rime', 'Gust': 'gust', 'Blaze': 'blaze',
    'Hailfall': 'hailfall', 'Thunderhead': 'thunder', 'Lull': 'lull', 'Starfall': 'starfall',
    'Aim': 'aim', 'Rally': 'buff', 'Hamstring': 'debuff', 'Smoke Shot': 'smoke',
    'Field Dressing': 'mend', 'Broadside': 'broadside', 'Deadeye': 'deadeye',
    'Grapeshot': 'broadside', 'Leviathan': 'anchor', 'Tidesong': 'tidesong', 'Tempest': 'tempest',   # L36-39 Arts
}
ENEMY_FX = {
    'Pinch': 'bite', 'Peck': 'bite', 'Bubble Jet': 'bubble', 'Sting': 'sting', 'Screech': 'sleep_e',
    'Ink Spray': 'status_e', 'Toll': 'toll', 'Dirge': 'song_e', 'Drain': 'drain', 'Tidal Rush': 'tidal_e',
    'Volley': 'volley', 'Ember Spit': 'flame_e', 'Flame Wave': 'flamewave', 'Frost Breath': 'breath',
    'Icicle': 'icicle', 'Thunderclap': 'thunderclap', 'Gale': 'wind_e', 'Bog Spit': 'sting',
    'Glare': 'glare', 'Prism Ray': 'prism', 'Crush': 'crush', 'Cannon': 'cannon', 'Regrow': 'heal_e', 'Tend': 'mend', 'Tonic': 'heal_e',
    'Rally Cry': 'buff_e', 'Gnaw': 'bite', 'Lure': 'sleep_e', 'Abyss Gaze': 'gaze', 'Tick': 'dark',
    'Rewind': 'rewind', 'Starve Light': 'drain', 'Pendulum': 'pendulum', 'Broadside': 'broadside',
    'Command': 'buff_e', 'Last Light': 'lastlight', 'Flutter': 'wind_e', 'Beam Sweep': 'glare',
    'Lens Flare': 'flare', 'Glint': 'glare', 'Swallow': 'swallow', 'Firecracker': 'spark',
}

ENEMY_ART_FX = {   # (enemy, Art) -> script: a boss's own version of a shared Art (EnemyArtFxTable)
    ('Long Gun', 'Cannon'): 'long_gun',
    ('Gun Captain', 'Command'): 'gun_command', ('Gun Captain', 'Rally Cry'): 'gun_rally',
    ('Admiral Corvane', 'Volley'): 'corvane_volley', ('Admiral Corvane', 'Broadside'): 'corvane_broadside',
    ('Admiral Corvane', 'Command'): 'corvane_command', ('Admiral Corvane', 'Rally Cry'): 'corvane_rally',
    ('The Warden', 'Tick'): 'warden_tick', ('The Warden', 'Pendulum'): 'warden_pendulum',
    ('The Warden', 'Abyss Gaze'): 'warden_gaze', ('The Warden', 'Starve Light'): 'warden_starve',
    ('The Warden', 'Rewind'): 'warden_rewind', ('The Warden', 'Last Light'): 'warden_lastlight',
    ('Wheel Arm', 'Crush'): 'arm_crush', ('Hook Arm', 'Pendulum'): 'warden_pendulum',
}

# ---------------------------------------------------------------------------
# hit sparks (physical attacks) and boss deaths
# ---------------------------------------------------------------------------
FX['hit_mira'] = S(('spawn', 'hit'), ('end',))
FX['hit_osk'] = S(('spawn', 'hit2'), ('quake', 1, 6), ('end',))
FX['hit_pell'] = S(('spawn', 'hit'), ('spawn', 'glim_spk'), ('end',))
FX['hit_tamsin'] = S(('spawn', 'muzzle'), ('wait', 3), ('spawn', 'hit'), ('end',))
FX['hit_enemy'] = S(('spawn', 'pounceshot'), ('wait', 8), ('spawn', 'hitbig'), ('spawn', 'hit2'), ('spawn', 'hitchip'), ('quake', QB1 | 3, 12), ('end',))   # (r19 P1-1: quake 3,8 was 1 px all through: FxQuake halves under 8 frames left)   # (r18: 1 px read as no shake at 1x)   # (r17 P1-1: a tiny spark, no weight: two sparks and a jolt)   # (FX review r15 P1-3b: chips fly off)
FX['hit_beast'] = S(('spawn', 'pounceshot'), ('wait', 8), ('spawn', 'claw'), ('spawn', 'hitbig'), ('spawn', 'hitchip'), ('quake', QB1 | 3, 12), ('end',))   # (wait = BtAttackAnim's 8 for BF_BEAST)
FX['hit_gun'] = S(   # a gun's plain shot (GUN_ENEMIES): muzzle flash and smoke at the gun, a spark on the target
    ('spawn', 'emuzzle'), ('tint', ADD_STAGE, CW_ALL, 7, 4, 0, 2), ('spawn', 'esmoke'), ('spawn', 'hit'),
    ('wait', 2), ('untint', 5), ('end',))
GUN_ENEMIES = ('Gun Drone', 'Bombard', 'Long Gun')   # plain attacks fire FX_HIT_GUN (EnemyHitTable)
# the Warden arms' plain blows travel to the target (sprite review r9 P1-2: the drawn strike stayed in each arm's
# column and reached no one): a thrown cog, flying frost talons, the hook flung out on its chain
FX['hit_wheel'] = S(('spawn', 'cogshot'), ('wait', 12), ('spawn', 'hit2'), ('quake', 2, 8), ('end',))
# (sprite review r11: the red and white talon slashes plus the crystal over Pell read as corrupt tiles at 1x:
# the standard double spark now)
FX['hit_claw'] = S(('spawn', 'rakeshot'), ('wait', 12), ('spawn', 'hit2'), ('end',))
# the Warden's plain blow (sprite review r11, 4th round: the eye flared and ~24 frames later a number landed with
# nothing travelling): brass shards fly from the face to the one it strikes
FX['hit_warden'] = S(('spawn', 'eyeshot'), ('wait', 12), ('spawn', 'hit2'), ('quake', 2, 8), ('end',))
FX['hit_hook'] = S(('spawn', 'hookswing'), ('wait', 14), ('spawn', 'hit2'), ('quake', 2, 8), ('end',))
# Corvane's thrust (sprite review r10/r11: the sabre points at the front hero while the spark lands on the one he
# strikes): the thrust's cut flies from the blade's tip to that hero
FX['hit_corvane'] = S(('spawn', 'thrustshot'), ('wait', 8), ('spawn', 'hit2'), ('end',))
ARM_HITS = {'Wheel Arm': 'hit_wheel', 'Claw Arm': 'hit_claw', 'Hook Arm': 'hit_hook', 'The Warden': 'hit_warden',
            'Admiral Corvane': 'hit_corvane'}   # FX_HIT_WHEEL..
ARM_ARRIVE = {'hit_wheel': 12, 'hit_claw': 12, 'hit_hook': 14, 'hit_warden': 12, 'hit_corvane': 8}   # each script's first wait: the shot's flight time (keep in step)
FX['item'] = S(('sfx', 'SHIMMER'), ('spawn', 'heal_up'), ('spawn', 'heal_glow'), ('wait', 24), ('end',))
FX['boss_intro'] = S(   # (no letterbox: with the status box below, a lone top bar read as a missing
    ('quake', 3, 30), ('wait', 30), ('end',))   # strip of backdrop, review r4 P1)
FX['boss_outro'] = S(('winoff',), ('untint', 1), ('wait', 2), ('end',))
FX['victory'] = S(('spawn', 'glim_up'), ('wait', 12), ('spawn', 'glim_spk'), ('wait', 12), ('end',))   # (r6 P2-4: 50-80 empty frames before Victory)
FX['burn'] = S(   # a heal on an undead foe (BtHeal): the light sears it. No green number, no text (John: no
    # mechanics captions): flames and embers rise off it with a hiss, then BtDealDamage's gold weakness number, hit
    # flash and recoil, as any fire hit (FX review r14 P1-3: the green number turning gold still read as a heal
    # hurting an ally; r13: the white sparkles read as a hit)
    # (FX review r15 P2-6: it read as a separate fire hit: the heal's green motes rise on, then flames climb the same
    # column from its feet, so the light visibly turns to fire)
    ('spawn', 'heal_up'), ('wait', 8), ('sfx', 'SIZZLE'), ('spawn', 'burn_up'),
    ('tint', ADD_STAGE, CW_ALL, 8, 3, 0, 3), ('wait', 6), ('spawn', 'fireburst'), ('spawn', 'embers'),
    ('wait', 8), ('untint', 10), ('wait', 4), ('end',))
FX['phase'] = S(   # a boss turns to its half-HP moves (BtPhaseSignal): the stage swells red while it shudders
    # (r12 P1-4: the white flash read as a hit with a missing number, 3 of 3)
    # (FX review r17 P2-4: the whole stage sunset red for ~28 f read as a palette glitch, 3/3, third round: only the
    # boss heats, part way toward red-orange (paltint over more frames than it runs keeps its shading), then its own
    # colours come back through a 1-frame flashslot's restore)
    # (FX review r18 P2-1: 2/3 saw nothing and the 1-frame restore snapped. A gold glow lost the A/B 2/3 as a palette
    # wash: it stays red, with a shudder, and eases back through palset steps)
    # (FX review r21 P2-3, carried: a 20 f pulse, then ~44 f of empty box: smoke and grit burst off the boss
    # twice while it holds the heat, with a second rumble, so the beat is filled and reads as it rousing)
    ('sfx', 'RUMBLE'), ('quake', 4, 16), ('paltint', 31, 6, 2, 48), ('spawn', 'dustbig'), ('wait', 14),
    ('spawn', 'boomsmoke'), ('sfx', 'RUMBLE'), ('quake', 3, 12), ('wait', 12),
    ('palset', 31, 6, 2, 13), ('wait', 2), ('palset', 31, 6, 2, 10), ('wait', 2), ('palset', 31, 6, 2, 7), ('wait', 2),
    ('palset', 31, 6, 2, 4), ('wait', 2), ('palset', 31, 6, 2, 2), ('wait', 2), ('palset', 31, 6, 2, 0), ('wait', 6),
    ('end',))
FX['crit'] = S(   # a warm stage add, not a white flash over everything: an enemy's Cannon criticals on the
    # party washed the screen near-white and strobed per target (Ch7 tower art r4, photosensitivity)
    # (FX review r16 P2-6: the 1-frame amber add read as a flash of the whole screen: up over 2 f, down over 5)
    ('tint', ADD_STAGE, CW_ALL, 10, 6, 1, 2), ('spawn', 'crit'), ('spawn', 'critspk'), ('quake', 2, 8),
    ('wait', 2), ('untint', 5), ('wait', 2), ('end',))   # (done inside BtDealDamage's 6-frame freeze)

# boss deaths run with fx_slot = the boss; each ends erased
def boss_common_end():
    # the white-out peaks for a frame, then a warm 2/3 white for 6 (14 frames of pure white over a blank
    # stage read as harsh: review r5 P2-7)
    # (r6 P2-2: still ~20 bright frames with bd_generic's ramp; the peak is now 1 + 4 frames over a lower ramp)
    return [('flash', 28, 1), ('wait', 1), ('erase',), ('flash', 16, 4), ('untint', 16), ('wait', 18),
            ('mosaic', 0, 1), ('end',)]


FX['slack'] = S(   # a win-rule fight's foes still standing (the fourth Warden arm) go slack and sink into the dark
    # when the rest are down (FX review r19 P2-4: the Hook Arm stood through Orla's line and the fade)
    # (a full paltint to near-black left a flat purple silhouette for frames, r19 fix A/B: dims under half way, its
    # shading kept, while it sinks and breaks up from the top)
    ('sfx', 'DISSOLVE'), ('palset', 4, 3, 6, 5), ('wait', 3), ('palset', 4, 3, 6, 9), ('wait', 3), ('palset', 4, 3, 6, 12),
    # (Ch8 art r40 P2-4: it sank ~25 px and was erased in one frame, still mostly up: it now sinks its whole
    # height under the floor line, dimming a little more on the way, before the erase)
    ('sink', 88, 44), ('wait', 22), ('palset', 4, 3, 6, 15), ('wait', 12), ('palset', 4, 3, 6, 18), ('wait', 12),
    ('erase',), ('end',))   # (no shred: its stripes read as scanline tears, Ch8 art r39)
FX['bd_generic'] = S(   # machine / soldier: explosions, it breaks up from the top, white-out
    # (no mosaic or big wave: they act on all of BG1, so living enemies beside it broke into blocks
    # on the gun deck; the white-out leaves BG3 alone so the windows don't wash: review r4 P1)
    ('flashslot', 40), ('sfx', 'CRIT'),
    ('rect', 'bspark', 6, 5), ('rect', 'bexplode', 6, 6), ('quake', 2, 60),
    ('wait', 20), ('sfx', 'FIRE'), ('rect', 'bsmoke', 6, 5), ('wait', 20), ('sfx', 'DISSOLVE'),
    ('shred', 40, 1), ('rect', 'bexplode', 6, 6), ('tint', ADD_STAGE, CW_ALL, 11, 9, 5, 30), ('wait', 30),
    *boss_common_end())
FX['bd_sink'] = S(      # crab / toad / isopod: shudders and sinks into sand or water
    # flashslot 18 (was 30): the white faded out as the sink began, so it read as going translucent then popping
    # back solid (FX review r13 P2-7); now it is back to full colour while it still shudders, before it sinks
    ('flashslot', 18), ('sfx', 'CRIT'), ('rect', 'bspark', 5, 6), ('quake', 2, 30), ('wait', 24),
    # (no palette tint: a full tint flattened it to a hard brown silhouette, presentation r2 P1)
    ('sfx', 'DISSOLVE'), ('shred', 52, 3), ('sink', 72, 52), ('quake', 1, 52), ('rect', 'dustbig', 2, 10),
    ('rect', 'bbubble', 10, 5), ('wait', 54), ('erase',), ('sink', 0, 1),
    ('wait', 20), ('end',))
FX['bd_burn'] = S(      # fire: flames climb it, it burns away from the feet up
    ('flashslot', 24), ('sfx', 'FIRE'), ('cycle', 1), ('rect', 'bflame', 12, 4),
    ('paltint', 31, 10, 2, 30), ('tint', ADD_STAGE, CW_ALL, 10, 3, 0, 20), ('wait', 30),
    ('sfx', 'DISSOLVE'), ('shred', 48, 2), ('rect', 'bsmoke', 8, 5), ('rect', 'bflame', 8, 5),
    ('wait', 50), ('untint', 20), ('cycle', 0), ('wait', 20), ('end',))
FX['bd_shatter'] = S(   # ice / glass: frosts over, cracks, bursts into shards
    # (Ch8 art r34 P1, 3/3: a 30-frame paltint all the way to pale blue plus a 30-frame flash made the arm a flat
    # pale-blue silhouette that shook for ~10 f, then a cold stage wash broke the warm room. Now the frost goes only
    # about half way by the burst (80-frame lerp, erased at t=41), so it keeps 2-3 tones; a 4-frame flash to start
    # and 2 at the burst; no full-screen flash or stage tint: the shards and the quake carry it, the room stays warm)
    ('sfx', 'FROST'), ('paltint', 20, 24, 31, 80), ('flashslot', 4), ('rect', 'bspark', 6, 4),
    ('wait', 30), ('sfx', 'CRIT'), ('quake', 3, 20), ('flashslot', 2), ('wait', 11),
    ('erase',), ('sfx', 'FROST'), ('rect', 'bshard', 14, 1), ('rect', 'hailbreak', 6, 2),
    ('wait', 51), ('end',))
FX['bd_brass'] = S(    # a Warden arm (brass works) breaks: it heats, jars, and bursts into gilt splinters and cogs
    # (Ch8 art r37 P1, 2-3/3: the arms used bd_shatter, and cyan ice shards after a fire kill broke the warm room;
    # the frost lerp also took the arm toward a dark blue-grey silhouette. Same beats as bd_shatter, warm all through)
    ('sfx', 'CLASH'), ('paltint', 31, 20, 8, 80), ('flashslot', 4), ('rect', 'bspark', 6, 4),
    ('wait', 30), ('sfx', 'CRIT'), ('quake', 3, 20), ('flashslot', 2), ('wait', 11),
    ('erase',), ('sfx', 'THUD'), ('rect', 'gshard', 12, 1), ('rect', 'bcog', 4, 3), ('rect', 'bspark', 4, 3),
    ('wait', 51), ('end',))
FX['bd_ghost'] = S(     # undead: fades to a pale ghost and unravels upward into wisps
    ('flashslot', 20), ('sfx', 'DARK'), ('paltint', 20, 22, 31, 30), ('wave', 3, 70),
    ('rect', 'bwisp', 10, 5), ('wait', 20), ('sfx', 'DISSOLVE'), ('shred', 60, 1),
    ('tint', SUB_STAGE, CW_ALL, 6, 6, 2, 20), ('wait', 62), ('untint', 20), ('wait', 20), ('end',))
FX['bd_yield'] = S(     # a duel lost, not a death: the blade knocked away, he sags and is gone
    # (review r5: the 22 px sink read as half-buried, the big dust as a checker dither, and the flash came after
    # he'd gone; ~80 idle frames after the number. Now a small drop, light dust, then a soft bottom-up fade
    # with the flash while he's half there; no palette dim: it read as a silhouette again)
    ('flashslot', 16), ('sfx', 'CLASH'), ('rect', 'bspark', 4, 3), ('quake', 2, 10), ('wait', 12),
    # (r7 P2-2: gone in ~18 frames read as underplayed: a slower drop to a knee, dust held, a longer fade)
    ('sfx', 'THUD'), ('sink', 10, 26), ('rect', 'dust', 3, 6), ('quake', 1, 10), ('wait', 30),
    # (FX review r21 P2-4: the shred squashed him to a 1 px sliver: he pales into light instead (his own colours
    # lifted toward warm white, never a dark silhouette) and is erased at the top of a soft stage lift)
    ('rect', 'dust', 2, 6), ('palset', 31, 30, 26, 6), ('wait', 4), ('palset', 31, 30, 26, 12), ('wait', 4),
    ('palset', 31, 30, 26, 18), ('tint', ADD_STAGE, CW_ALL, 7, 7, 6, 6), ('wait', 4), ('palset', 31, 30, 26, 24),
    ('wait', 3), ('erase',), ('sink', 0, 1), ('untint', 14), ('wait', 20), ('end',))   # (r6 P2-4: the stage sat empty before Victory)
def _release():
    """Orla gives the kept lights back: they rise out of her and she goes, as light (bd_release).
    History: r26-r32 a gold lerp washed her flat, a mosaic cut to the housing, a dark lerp under mosaic read as a
    brown slab and the shred after it as a tear; r33 the additive cross-fade (subscr 2 + CW_SUB adds her onto the
    backdrop, a fade to black leaves exactly the housing); r34 her bright robe clamped on the brass rail into a band,
    so she dimmed first; r35/r11 the dimming read as brown decay and the grey disc went lilac/khaki/mauve, and the
    switch still cut (r36). Now (palset steps, battle_fx computes the path): she gilds toward warm light G, 3/4 of
    the way over 48 frames (every colour, the disc too, goes the same warm way; features still show); then the blend
    switches on, which barely shows on a bright gilded figure, and the gilded colours fade to black over 64 frames
    under the blend, so the housing comes up through her light; the erase at the end changes nothing."""
    G = (30, 24, 14)
    A = 0.75
    ops = [('sfx', 'REVIVE'), ('rect', 'release_spk', 12, 4)]
    for k in range(1, 13):                       # gild: orig -> orig*(1-a) + G*a, a up to A
        a = A * k / 12
        ops += [('palset',) + G + (round(32 * a),), ('wait', 4)]
    # r37 (still a cut at the switch, 3/3: the housing came in at about half under a pale disc, a bright band at the
    # seat line, then the ghost went olive): she blooms on to 92% pale gold W in 8 frames, so her colours are near
    # the top when the blend switches on and most of the added housing clamps away; the add is BG1 only (the
    # backdrop bit lit the band); then the light fades along an ember path (green and blue go first: gold, amber,
    # red-brown, black), so the ghost never passes through olive
    W, AW = (31, 28, 20), 0.92                 # (a full bloom to white read as a white-out of her whole picture)
    for k in range(1, 5):
        b = k / 4
        a = A + (AW - A) * b
        X = tuple(min(31, round((G[i] * A + (W[i] * AW - G[i] * A) * b) / a)) for i in range(3))
        ops += [('palset',) + X + (round(32 * a),), ('wait', 2)]
    # r38b (the switch still read as one frame, r38 3/3; a line dither of the blend read as a scanline glitch,
    # 0/3): the blend opens out of her heart instead, an oval of the colour window growing over 24 frames, so the
    # housing comes up through her light from the middle out; once the oval covers her the blend goes whole-screen
    ops += [('sfx', 'SHIMMER'), ('subscr', 2), ('win', 1, W_OVAL, 80, 104, 80),
            ('tint', ADD_BG1_ONLY, CW_SUB | CW_IN, 0, 0, 0, 1),
            ('rect', 'release_spk', 6, 4), ('rect', 'release_up', 6, 5)]
    for k in range(1, 17):                       # fade: (orig*(1-AW) + W'*AW) * f, W' warming as f falls
        f = 1 - k / 16
        a2 = 1 - (1 - AW) * f
        Wf = (W[0], W[1] * f ** 0.6, W[2] * f ** 1.6)   # ember path: green and blue go first
        C = tuple(min(31, round(AW * Wf[i] * f / a2)) for i in range(3))
        ops += [('palset',) + C + (round(32 * a2),), ('wait', 4)]
        if k == 7:                               # 28 frames: the oval is whole
            ops += [('tint', ADD_BG1_ONLY, CW_SUB, 0, 0, 0, 1), ('winoff',)]
    ops += [('erase',), ('untint', 1), ('wait', 2), ('subscr', 0), ('wait', 40), ('end',)]
    return S(*ops)


FX['bd_release'] = _release()
FX['bd_arm'] = S(       # a Clock arm: sparks, it jars, and falls away out of the picture
    ('flashslot', 20), ('sfx', 'CLASH'), ('rect', 'bspark', 6, 3), ('quake', 3, 16), ('wait', 12),
    ('sfx', 'THUD'), ('shred', 36, 1), ('rect', 'dustbig', 2, 8), ('wait', 38), ('end',))
FX['bd_blown'] = S(     # birds: thrown about, scatters feathers and tears sideways
    ('flashslot', 24), ('sfx', 'STORM'), ('rect', 'bfeather', 10, 3), ('quake', 2, 24),
    ('wave', 4, 60), ('wait', 24), ('sfx', 'DISSOLVE'), ('wave', 12, 40), ('shred', 40, 0),
    ('rect', 'bfeather', 10, 3), ('wait', 44), ('end',))

DEATH_STYLE = {'generic': 'bd_generic', 'sink': 'bd_sink', 'burn': 'bd_burn', 'shatter': 'bd_shatter',
               'ghost': 'bd_ghost', 'blown': 'bd_blown', 'yield': 'bd_yield', 'release': 'bd_release',
               'arm': 'bd_arm', 'brass': 'bd_brass'}
BOSS_DEATH = {   # enemy name -> style (bosses not listed: generic)
    'Hermit King': 'sink', 'Bilge Queen': 'sink', 'Bellwraith': 'ghost', 'Index Engine': 'generic',
    'Commodore Vash': 'generic', 'Cinder Matron': 'burn', 'The Hoarfrost': 'shatter',
    'Tempest Roc': 'blown', 'Mire Mother': 'sink', 'The Prime Lens': 'shatter', 'The Warden': 'shatter', 'Orla': 'release',
    'Proctor-General': 'ghost', 'Admiral Corvane': 'yield', 'Captain Orme': 'generic',
    'Wheel Arm': 'arm', 'Hook Arm': 'arm', 'Claw Arm': 'brass', 'Blade Arm': 'brass',
    'Kestrel Bosun': 'generic',
}
STYLE_IDS = list(DEATH_STYLE)


def assemble_script(name, ops, tiles):
    out = [f'Fx_{name}:']
    for op in ops:
        code, kinds = OPS[op[0]]
        args = op[1:]
        assert len(args) == len(kinds), (name, op)
        b = [str(code)]
        for k, v in zip(kinds, args):
            if k == 'b':
                if isinstance(v, str):
                    v = f'SFX_{v}'
                elif v < 0:
                    v &= 0xFF     # signed bytes (m7jolt)
                b.append(str(v))
            elif k == 'w':
                b = None
                out.append(f' .db {code}\n .dw Fx_{v} & $FFFF')
                break
            elif k == 't':
                b.append(f'<Tp_{v}')
                b.append(f'>Tp_{v}')
                assert v in TMPL, v
        if b is not None:
            out.append(' .db ' + ', '.join(b))
    return out


def main():
    import gamedata as G
    import enemies as EN
    random.seed(7)
    os.makedirs(OUT, exist_ok=True)
    tiles, ra, rb, small_data, canv = build_tiles()
    open(os.path.join(OUT, 'battle_fx_a.chr'), 'wb').write(ra)
    open(os.path.join(OUT, 'battle_fx_b.chr'), 'wb').write(rb)
    L = ['; generated by tools/art/battle_fx.py']
    for name, t in sorted(tiles.items()):
        L.append(f'FXT_{name} = {t}')
    L.append('FxPal:')
    L.append(' .dw ' + ', '.join(f'${gfx.palette_bytes([hexcol(c)])[0] | (gfx.palette_bytes([hexcol(c)])[1] << 8):04X}' for c in PAL))
    # fire colours to cycle (indices 2, 3, 5, 6)
    L.append('FxSmall:')     # tile, 32 bytes
    for t, data in small_data:
        L.append(f' .dw {t}')
        L.append(' .db ' + ', '.join(str(x) for x in data))
    L.append(' .dw $FFFF')
    L.append('FxSin:')       # 256 signed bytes, one turn
    sv = [int(round(127 * math.sin(i / 256 * 2 * math.pi))) & 255 for i in range(256)]
    for i in range(0, 256, 16):
        L.append(' .db ' + ', '.join(str(x) for x in sv[i:i + 16]))
    L.append('FxTearSin:')   # FxTear: sin * amp / 128 (as FxScaleS: magnitude floored), a 256-byte row per amp/2
    for amp in range(0, 22, 2):
        row = []
        for x in sv:
            v = x - 256 if x >= 128 else x
            m = (abs(v) * amp * 2) >> 8
            row.append((-m if v < 0 else m) & 255)
        for i in range(0, 256, 32):
            L.append(' .db ' + ', '.join(str(x) for x in row[i:i + 32]))
    L.append('FxChrA:\n .incbin "gfx/battle_fx_a.chr"\nFxChrAEnd:')
    L.append('FxChrB:\n .incbin "gfx/battle_fx_b.chr"\nFxChrBEnd:')
    rnd = random.Random(3)
    perm = list(range(256)); rnd.shuffle(perm)
    L.append('FxHash:')
    for i in range(0, 256, 16):
        L.append(' .db ' + ', '.join(str(x) for x in perm[i:i + 16]))
    for t in TEMPLATES:
        L.append(f'Tp_{t.name}:')
        L.append(' .dw ' + ', '.join(f'${w:04X}' for w in tmpl_bytes(t, tiles)))
    for name, ops in FX.items():
        L += assemble_script(name, ops, tiles)
    L.append('ArtFxTable:')
    for a in G.ARTS:
        L.append(f' .dw Fx_{ART_FX.get(a[0], "none")} & $FFFF')
    for a in EN.ENEMY_ARTS:
        L.append(f' .dw Fx_{ENEMY_FX.get(a[0], "none")} & $FFFF')
    L.append('EnemyArtFxTable:')   # enemy id, Art (ArtTable index), script; $FFFF ends it
    enames = [a[0] for a in EN.ENEMY_ARTS]
    for (en, art), scr in ENEMY_ART_FX.items():
        L.append(f' .dw {EN.ENEMY_IDS[en]}, {len(G.ARTS) + enames.index(art)}, Fx_{scr} & $FFFF')
    L.append(' .dw $FFFF')
    L.append('HitFxTable:')   # party member 0-3, enemy, beast, crit
    for k in ('hit_mira', 'hit_osk', 'hit_pell', 'hit_tamsin', 'hit_enemy', 'hit_beast', 'crit', 'item',
              'boss_intro', 'boss_outro', 'victory', 'sing1', 'sing2', 'sing3', 'sing4', 'stop', 'hit_gun', 'burn', 'phase',
              'hit_wheel', 'hit_claw', 'hit_hook', 'hit_warden', 'hit_corvane', 'slack'):   # FX_* in battle.inc
        L.append(f' .dw Fx_{k} & $FFFF')
    # enemy id, FX_* of its plain attack, frames until it reaches the target (BtAttackAnim resolves the hit
    # then: the number lands with the cog, not as it leaves); $FFFF ends it
    L.append('EnemyHitTable:')
    for n in GUN_ENEMIES:
        L.append(f' .dw {EN.ENEMY_IDS[n]}, 16, 0')
    for k, (n, scr) in enumerate(ARM_HITS.items()):
        L.append(f' .dw {EN.ENEMY_IDS[n]}, {19 + k}, {ARM_ARRIVE[scr]}')
    L.append(' .dw $FFFF')
    L.append('DeathFxTable:')
    for s in STYLE_IDS:
        L.append(f' .dw Fx_{DEATH_STYLE[s]} & $FFFF')
    L.append('EnemyDeathTable:')
    vals = []
    for e in EN.ENEMIES:
        vals.append(STYLE_IDS.index(BOSS_DEATH.get(e['name'], 'generic')))
    L.append(' .db ' + ', '.join(map(str, vals)))
    open(os.path.join(OUT, 'battle_fx.asm'), 'w').write('\n'.join(L) + '\n')
    # preview
    try:
        pal = [hexcol(c) for c in PAL]
        ca, cb = canv
        im = Canvas(128, 96)
        im.blit(ca, 0, 0); im.blit(cb, 0, 16)
        im.to_image(pal, 4).save(os.path.join(OUT, '..', 'battle_fx_preview.png'))
    except Exception as ex:   # preview only
        print('battle_fx preview:', ex)
    print(f'battle fx: {len(TEMPLATES)} templates, {len(FX)} scripts, {len(ra) // 32 + len(rb) // 32 + len(small_data)} tiles')


if __name__ == '__main__':
    main()
