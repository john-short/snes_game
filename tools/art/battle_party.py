#!/usr/bin/env python3
"""Battle sprites for the four playable characters (32x32, facing left).

Each figure is a small puppet: the field sprite's side-view head and hair on
top of a taller body whose arms and legs are drawn as outlined limb segments
between joint points, so every pose is just a list of joints. Weapons follow
the front forearm. Uses the same palette slots as the field sheets
(see chars.py), so a member keeps its field palette in battle.

Poses (frame index = b_pose):
  0 idle  1 ready  2 wind-up  3 strike  4 cast  5 hurt  6 KO  7 victory
  8 guard 9 weak (kneeling, low HP)

Output: build/gfx/battle_party.chr (4 chars x 10 frames x 512 bytes; each
frame is 4 rows of 4 tiles, row-major), build/gfx/battle_party.asm,
build/battle_party_preview.png
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402
import chars  # noqa: E402
from pixel import Canvas  # noqa: E402

O, SK, SKS, HR, HRS, CL, CLS, PA, PAS, EYE, BT, WH, AC, ACS, HRL = range(1, 16)

NPOSES = 10
HEROES = [
    # name, hair, palette index, weapon, coat tails
    ('mira', 'long', 0, 'knife', True),
    ('osk', 'short', 1, 'hook', True),
    ('pell', 'spiky', 2, 'wand', True),
    ('tamsin', 'bun', 3, 'pistol', False),
]

TORSO = [
    "..occcco..",
    ".occaacco.",
    "occcccccCo",
    "occcccccCo",
    "occcccccCo",
    "occcccCCCo",
    "oCccccCCCo",
    "oaaaaaaAAo",
    "opppppppPo",
    ".oppppPPo.",
]
TAILS = [          # coat tails over the hips (drawn after legs)
    "occcccCCCo",
    "oCccccCCCCo",
    ".oCCCCCCCCo",
    "..ooooooooo",
]
LETTER = {'o': O, 's': SK, 'S': SKS, 'h': HR, 'H': HRS, 'c': CL, 'C': CLS, 'p': PA,
          'P': PAS, 'e': EYE, 'b': BT, 'w': WH, 'a': AC, 'A': ACS, 'g': HRL}

# Joints per pose (body shift applied by dx/dy). Points: (x, y) on the 32x32
# canvas before the shift. fa/ba = front/back arm (shoulder, elbow, hand),
# fl/bl = front/back leg (hip, knee, foot). head = head offset from (8, 0).
BASE = {
    'dx': 0, 'dy': 0, 'head': (0, 0), 'eyes': 'open', 'tails': True,
    'fa': ((14, 14), (11, 18), (8, 20)),
    'ba': ((19, 14), (21, 18), (20, 22)),
    'fl': ((14, 22), (12, 26), (11, 30)),
    'bl': ((18, 22), (19, 26), (21, 30)),
    'weapon_angle': None,
}


def pose(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


POSES = [
    pose(),                                                            # 0 idle
    pose(dx=-2, fa=((14, 14), (10, 16), (6, 16)),                     # 1 ready
         fl=((14, 22), (11, 26), (9, 30)), bl=((18, 22), (20, 26), (23, 30))),
    pose(dx=1, head=(1, 0), fa=((15, 14), (17, 10), (20, 7)),         # 2 wind-up
         ba=((19, 14), (22, 17), (24, 20)),
         fl=((14, 22), (12, 26), (10, 30)), bl=((18, 22), (20, 26), (22, 30))),
    pose(dx=-3, dy=1, head=(-1, 1), fa=((13, 14), (9, 16), (5, 17)),  # 3 strike
         ba=((18, 14), (21, 17), (23, 19)),
         fl=((14, 22), (9, 25), (6, 30)), bl=((18, 22), (21, 26), (25, 30))),
    pose(fa=((14, 14), (10, 11), (8, 7)), ba=((18, 14), (15, 10), (12, 7)),  # 4 cast
         fl=((14, 22), (12, 26), (11, 30)), bl=((18, 22), (19, 26), (21, 30))),
    pose(dx=2, head=(1, 1), eyes='shut', fa=((15, 14), (12, 12), (10, 9)),   # 5 hurt
         ba=((19, 14), (22, 12), (25, 10)),
         fl=((15, 22), (14, 26), (12, 30)), bl=((19, 22), (21, 26), (22, 30))),
    None,                                                              # 6 KO (rotated hurt)
    pose(fa=((14, 14), (13, 9), (12, 4)), ba=((19, 14), (21, 18), (21, 22)),  # 7 victory
         fl=((14, 22), (13, 26), (12, 30)), bl=((18, 22), (19, 26), (20, 30))),
    pose(dy=2, head=(-1, 0), fa=((14, 14), (10, 16), (11, 12)),       # 8 guard
         ba=((18, 14), (15, 18), (11, 15)),
         fl=((14, 22), (10, 25), (9, 30)), bl=((18, 22), (21, 25), (23, 30))),
    pose(dy=5, head=(-1, 1), eyes='tired', fa=((14, 14), (12, 18), (9, 21)),  # 9 weak
         ba=((18, 14), (20, 18), (19, 21)),
         fl=((14, 22), (10, 22), (9, 26)), bl=((18, 22), (19, 26), (24, 26)),
         tails=False),
]


# Each hero's own idle stance (sprite review r1, P2-9: all four shared one
# silhouette). Merged over pose 0; the other poses stay shared.
IDLE = {
    'mira': dict(dy=1, fa=((14, 14), (12, 19), (9, 21)),             # knife low and ready, knees bent
                 fl=((14, 22), (11, 26), (9, 30)), bl=((18, 22), (21, 26), (23, 30))),
    'osk': dict(dy=2, head=(-2, 1), fa=((13, 14), (11, 19), (8, 23)),  # hunched, the hook held low
                ba=((18, 14), (20, 19), (18, 23)),
                fl=((14, 22), (10, 26), (8, 30)), bl=((18, 22), (21, 26), (24, 30))),
    'pell': dict(head=(1, 0), fa=((14, 14), (12, 11), (10, 7)),        # wand up, ready to cast
                 ba=((19, 14), (20, 18), (18, 21)),
                 fl=((14, 22), (13, 26), (12, 30)), bl=((18, 22), (19, 26), (20, 30))),
    'tamsin': dict(dx=1, fa=((13, 14), (9, 14), (5, 13)),              # side-on, pistol levelled
                   ba=((18, 14), (19, 18), (17, 21)),
                   fl=((14, 22), (12, 26), (10, 30)), bl=((18, 22), (20, 26), (22, 30))),
}


def limb(c, pts, width, col, end_col, end_len, outline=True):
    """Draw a limb through the joint points on a temp layer, outline it, blit."""
    t = Canvas(c.w, c.h)
    r = width / 2.0
    segs = list(zip(pts, pts[1:]))
    for si, ((x0, y0), (x1, y1)) in enumerate(segs):
        n = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
        for i in range(n + 1):
            f = i / n
            x = x0 + (x1 - x0) * f
            y = y0 + (y1 - y0) * f
            for yy in range(int(y - r - 1), int(y + r + 2)):
                for xx in range(int(x - r - 1), int(x + r + 2)):
                    if (xx + 0.5 - (x + 0.5)) ** 2 + (yy + 0.5 - (y + 0.5)) ** 2 <= r * r + 0.25:
                        t.set(xx, yy, col)
    # end cap (hand / boot)
    if end_col is not None:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        for k in range(end_len):
            x = x1 - ux * k
            y = y1 - uy * k
            for yy in range(int(y - r), int(y + r + 1)):
                for xx in range(int(x - r), int(x + r + 1)):
                    if t.get(xx, yy):
                        t.set(xx, yy, end_col)
    if outline:
        t.outline(O)
    c.blit(t, 0, 0)


def boot(c, foot, back, front_dir=-1):
    """Boot at the foot point, toes pointing left."""
    x, y = foot
    col = BT
    t = Canvas(c.w, c.h)
    t.rect(x - 2, y - 2, 4, 3, col)
    t.rect(x - 3, y - 1, 2, 2, col)
    t.outline(O)
    c.blit(t, 0, 0)


def paint(c, rows, x0, y0):
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '.':
                continue
            if ch == 'x':
                c.set(x0 + x, y0 + y, 0)
                continue
            c.set(x0 + x, y0 + y, LETTER[ch])


def head_canvas(hair, eyes, wolf=False):
    if wolf:        # Osk: Varrin wolf-folk; ears lie flat when he's hurt or down
        h = chars.wolf_head('left', flat=(eyes != 'open'))
    else:
        h = Canvas(16, 12)
        paint(h, chars.HEAD['left'], 0, 0)
        paint(h, chars.HAIR[hair]['left'], 0, 0)
    if eyes != 'open':
        for y in range(12):
            for x in range(16):
                if h.get(x, y) == EYE:
                    h.set(x, y, SKS if (eyes == 'tired' and y == 6) else O if eyes == 'shut' else SK)
        if eyes == 'tired':
            pass
    return h


def weapon(c, kind, elbow, hand):
    ex, ey = elbow
    hx, hy = hand
    L = math.hypot(hx - ex, hy - ey) or 1
    ux, uy = (hx - ex) / L, (hy - ey) / L
    t = Canvas(c.w, c.h)

    # weapons are 2 px wide (sprite review r1, P2-9: 1 px lines vanished):
    # the lit side takes `col`, the side away from the upper-left light `shade`
    nx, ny = (-uy, ux) if ux * -uy + uy * ux <= 0 else (uy, -ux)
    if nx + ny < 0:
        nx, ny = -nx, -ny

    def ray(length, col, start=1, tipcol=None, shade=None):
        pts = []
        for k in range(start, start + length):
            x, y = int(round(hx + ux * k)), int(round(hy + uy * k))
            pts.append((x, y))
            sx, sy = int(round(x + nx)), int(round(y + ny))
            if t.get(sx, sy) == 0:
                t.set(sx, sy, shade if shade is not None else col)
            t.set(x, y, col)
        if tipcol and pts:
            t.set(*pts[-1], tipcol)
        return pts
    if kind == 'knife':
        ray(1, BT, 1, shade=BT)
        ray(5, WH, 2, shade=ACS)
    elif kind == 'hook':
        # long pole held in the middle: extends both ways
        for k in range(-7, 9):
            x, y = int(round(hx + ux * k)), int(round(hy + uy * k))
            t.set(x, y, ACS if k < 0 else AC)
            sx, sy = int(round(x + nx)), int(round(y + ny))
            if t.get(sx, sy) == 0:
                t.set(sx, sy, ACS)
        x, y = int(round(hx + ux * 8)), int(round(hy + uy * 8))
        # hook: two pixels bent back perpendicular
        px, py = -uy, ux
        t.set(int(round(x + px)), int(round(y + py)), WH)
        t.set(int(round(x + px * 2 - ux)), int(round(y + py * 2 - uy)), WH)
        t.set(x, y, WH)
    elif kind == 'wand':
        ray(5, AC, 1, shade=ACS)
        ray(2, WH, 6, shade=WH)
    elif kind == 'pistol':
        ray(2, BT, 0, shade=BT)
        ray(4, ACS, 2, tipcol=AC, shade=BT)
        # grip down from the hand
        t.set(hx, hy + 1, BT)
    t.outline(O)
    c.blit(t, 0, 0)


def wolf_tail(c, dx, dy, mode):
    """Bushy tail out behind the hip (heroes face left, so it trails right).
    mode: 'rest' hangs low, 'lash' whips up (crits / victory), 'tuck' (hurt)."""
    t = Canvas(32, 32)
    path = {'rest': [(19, 20), (22, 22), (25, 24), (27, 27)],
            'lash': [(19, 19), (22, 17), (24, 14), (25, 10)],
            'tuck': [(19, 20), (21, 23), (22, 26), (21, 28)]}[mode]
    path = [(x + dx, y + dy) for x, y in path]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(path, path[1:])):
        t.line(x0, y0, x1, y1, HR)
        t.line(x0, y0 + 1, x1, y1 + 1, HRS)
        if i:                      # fuller in the middle
            t.line(x0 + 1, y0, x1 + 1, y1, HR)
    ex, ey = path[-1]
    for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        t.set(ex + ox, ey + oy, HRL)               # pale tip
    t.outline(O)
    c.blit(t, 0, 0)


def draw_pose(hero, p, pi=0):
    name, hair, pal, wkind, coat = hero
    c = Canvas(32, 32)
    dx, dy = p['dx'], p['dy']
    wolf = name == 'osk'
    if wolf:
        wolf_tail(c, dx, dy, 'lash' if pi in (3, 7) else 'tuck' if pi in (5, 9) else 'rest')

    def sh(pts):
        return [(x + dx, y + dy) for x, y in pts]
    fa, ba, fl, bl = sh(p['fa']), sh(p['ba']), sh(p['fl']), sh(p['bl'])
    # back arm and back leg (shaded)
    limb(c, ba, 3, CLS, SKS, 2)
    limb(c, bl, 3, PAS, BT, 2)
    boot(c, bl[-1], True)
    # front leg
    limb(c, fl, 3, PA, BT, 2)
    boot(c, fl[-1], False)
    # torso (x 11-20, rows 12-21)
    t = Canvas(32, 32)
    paint(t, TORSO, 11 + dx, 12 + dy)
    if coat and p['tails']:
        paint(t, TAILS, 11 + dx, 20 + dy)
    c.blit(t, 0, 0)
    # head
    hx, hy = p['head']
    c.blit(head_canvas(hair, p['eyes'], wolf), 8 + dx + hx, 0 + dy + hy)
    # weapon (behind the front hand) then the front arm
    weapon(c, wkind, fa[1], fa[2])
    limb(c, fa, 3, CL, SK, 2)
    return c


def rotate_cw(c):
    r = Canvas(c.h, c.w)
    for y in range(c.h):
        for x in range(c.w):
            r.set(c.h - 1 - y, x, c.get(x, y))
    return r


def ko_frame(hero):
    p = dict(POSES[5])
    p['eyes'] = 'shut'
    base = draw_pose(hero, p, 5)
    r = rotate_cw(base)
    # move to the bottom of the canvas
    ys = [y for y in range(32) for x in range(32) if r.get(x, y)]
    xs = [x for y in range(32) for x in range(32) if r.get(x, y)]
    out = Canvas(32, 32)
    out.blit(r, (32 - (max(xs) - min(xs) + 1)) // 2 - min(xs), 31 - max(ys))
    return out


def frame_bytes(c):
    out = bytearray()
    for ty in range(4):
        for tx in range(4):
            px = []
            for y in range(8):
                px += c.px[ty * 8 + y][tx * 8:tx * 8 + 8]
            out += gfx.encode_tile(px, 4)
    return bytes(out)


def build():
    frames = []
    for hero in HEROES:
        fr = []
        for i, p in enumerate(POSES):
            if i == 0:
                p = pose(**IDLE.get(hero[0], {}))
            fr.append(ko_frame(hero) if p is None else draw_pose(hero, p, i))
        frames.append(fr)
    return frames


def main():
    import sprites
    frames = build()
    out = os.path.join(HERE, '..', '..', 'build')
    data = b''.join(frame_bytes(f) for fr in frames for f in fr)
    open(os.path.join(out, 'gfx', 'battle_party.chr'), 'wb').write(data)
    with open(os.path.join(out, 'gfx', 'battle_party.asm'), 'w') as f:
        f.write('; generated by tools/art/battle_party.py\n.org $AB8000\n')
        f.write('BattlePartyChr:\n.incbin "gfx/battle_party.chr"\n')
        f.write('BattleHurtPal:\n.incbin "gfx/battle_hurt.pal"\n')
        f.write(f'BP_FRAME_SIZE = 512\nBP_CHAR_SIZE = {512 * NPOSES}\n')
    # hurt flash palette: every slot a red tone by brightness (outline stays dark)
    base = sprites.PALETTES[0]
    hurt = [(0, 0, 0)]
    for i, (r, g, b) in enumerate(base[1:], 1):
        lum = (r * 3 + g * 6 + b) / 10
        hurt.append((min(255, int(90 + lum * 0.75)), int(lum * 0.25), int(lum * 0.2)) if i != O else (40, 0, 0))
    open(os.path.join(out, 'gfx', 'battle_hurt.pal'), 'wb').write(gfx.palette_bytes(hurt))
    # preview (3x)
    try:
        from PIL import Image
        S = 3
        im = Image.new('RGB', (32 * NPOSES * S, 32 * len(HEROES) * S), (120, 150, 190))
        for hi, fr in enumerate(frames):
            pal = sprites.PALETTES[HEROES[hi][2]]
            for fi, f in enumerate(fr):
                for y in range(32):
                    for x in range(32):
                        v = f.px[y][x]
                        if v:
                            for yy in range(S):
                                for xx in range(S):
                                    im.putpixel(((fi * 32 + x) * S + xx, (hi * 32 + y) * S + yy), tuple(pal[v]))
        im.save(os.path.join(out, 'battle_party_preview.png'))
    except ImportError:
        pass
    print(f'battle party: {len(data)} bytes')


if __name__ == '__main__':
    main()
