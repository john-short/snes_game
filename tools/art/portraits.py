#!/usr/bin/env python3
"""Character portraits: 48x48 painted busts for the dialogue box and menus.

Each portrait function returns (rows of palette indices 1-15, 16-colour palette).
Portraits face right, toward the dialogue text. Light comes from the upper left,
as in every battle picture. See facekit.py for the renderer.

Output (build): build/gfx/faces.chr (36 tiles per face, in the order the
16x16-sprite grid wants: 3 rows of 3 sprites), build/gfx/faces.pal and
build/gfx/faces.inc (FACE_* ids, FaceTable). Previews: build/faces_preview.png.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import facekit as F  # noqa: E402
from facekit import Scene, Material  # noqa: E402
from pixel import hexcol  # noqa: E402


def pal(cols):
    p = [(0, 0, 0)] + [hexcol(c) for c in cols]
    return p + [(0, 0, 0)] * (16 - len(p))


# ---------------------------------------------------------------------------
# Osk Varr: Varrin wolf-folk diver. Grey fur gone silver at the muzzle, one
# notched ear, amber eyes, a yellow-brown oilskin with a brass-buckled harness.
# ---------------------------------------------------------------------------
def osk(expr='neutral'):
    P = pal(['#120e16',                                   # 1 outline
             '#16243a', '#223652',                         # 2-3 background
             '#36343e', '#585761', '#83828b', '#b0aeb4', '#dcd8cf',   # 4-8 fur dark -> silver
             '#3e2a14', '#6c4e1e', '#9c7a32', '#d2ac58',   # 9-12 oilskin
             '#e89a1c',                                    # 13 amber (eyes, brass)
             '#9a6262',                                    # 14 inner ear, gum
             '#f8f0da'])                                   # 15 highlight
    OUT, BGD, BGM = 1, 2, 3
    FUR = [4, 5, 6, 7]
    SILVER = [5, 6, 7, 8]
    OIL = [9, 10, 11, 12]
    AMB, PINK, HI = 13, 14, 15
    s = Scene()
    fur_dir = lambda x, y: 0.5 + (y - 10) * 0.05
    mats = {
        'fur': Material(FUR, amb=0.05, diff=1.05, tex=F.flow(fur_dir, along=0.5, across=1.9, seed=3, amp=0.24)),
        'furd': Material([4, 5, 6], amb=0.0, bias=-0.05, diff=0.95, tex=F.strands(1.2, along=0.5, across=1.8, seed=4, amp=0.25)),
        'ruff': Material(SILVER, amb=0.08, diff=1.0, tex=F.strands(1.75, along=0.45, across=1.7, seed=5, amp=0.3)),
        'muzzle': Material(SILVER, amb=0.3, bias=0.12, diff=1.0, tex=F.strands(0.2, along=0.5, across=2.0, seed=7, amp=0.12)),
        'ear_in': Material([PINK, 6], amb=0.25, diff=0.6, dither=0.0),
        'oil': Material(OIL, amb=0.04, diff=1.1, spec=0.22, spec_at=0.86, tex=F.weave(0.07, 11)),
        'strap': Material([9, 10], amb=0.2, diff=0.8, dither=0.0),
        'nose': Material([1, 4, 5], amb=0.0, diff=0.9, dither=0.0, out=1),
    }
    # coat and shoulders
    s.pillow([(-3, 49), (-1, 38), (5, 33), (12, 32), (24, 35), (33, 34), (42, 37), (48, 42), (51, 49)], 'oil',
             h=5, r=7, z0=0, smooth=2)
    # turned-up collar behind the neck (left) and the lapel in front (right)
    s.pillow([(26, 35), (32, 32), (39, 35), (37, 42), (31, 49), (24, 46)], 'oil', h=3, r=2.5, z0=7, smooth=1)
    s.pillow([(1, 40), (3, 30), (8, 26), (11, 29), (10, 37), (5, 42)], 'oil', h=2.5, r=2, z0=1, smooth=1)
    # neck
    s.pillow([(8, 24), (26, 26), (30, 36), (18, 40), (9, 38)], 'furd', h=5, r=5, z0=3, smooth=2)
    # chest fur in the coat's opening, ragged at the bottom
    s.pillow([(10, 31), (27, 33), (27, 39), (24, 42), (21, 40.5), (18, 43), (15, 40.5), (12, 41), (9, 37)],
             'ruff', h=4, r=3, z0=2)
    # harness strap
    s.tube([(40, 39), (34, 44), (30, 49)], 3.4, 'strap', z0=10)
    # far ear (behind the crown)
    s.pillow([(17, 10), (24, 0), (27, 10)], 'furd', h=2.5, r=2, z0=-3, smooth=1)
    s.pillow([(20, 9), (23.5, 3), (25.5, 9)], 'ear_in', h=1.5, r=1.4, z0=-2)
    # skull
    import math as _m

    def tufts(x, y):          # a ragged back-of-head silhouette
        a = _m.atan2(y - 17, x - 17)
        if -0.3 < a < 2.2:     # front and underside stay smooth
            return True
        d = _m.hypot((x - 17) / 10.5, (y - 17) / 9.5)
        tooth = abs(((a * 3.2) % 1.0) - 0.5) * 2
        return d < 0.9 + 0.1 * tooth
    s.ellipsoid(17, 17, 10.5, 9.5, 'fur', rz=9, z0=0, clip=tufts)
    # near ear, tilted back
    s.pillow([(6, 13), (6.5, -1), (15, 8)], 'fur', h=3, r=2, z0=6, smooth=1)
    s.pillow([(8, 11), (8, 3), (13, 8)], 'ear_in', h=1.5, r=1.4, z0=8)
    # cheek ruff: jagged tufts sweeping back and down
    ruff = [(13, 21), (20, 24), (26, 26), (29, 30), (27, 33), (28, 36), (24, 35), (22, 38), (19, 35),
            (15, 37), (14, 33), (10, 33), (12, 29), (9, 26)]
    s.pillow(ruff, 'ruff', h=4, r=3.5, z0=6)
    # muzzle: thick at the base, a soft stop under the brow, grey on top and
    # silver underneath, tapering to the nose
    mz = [(20, 13.5), (27, 15.5), (34, 18.5), (39.5, 20.5), (41.5, 23.5), (39.5, 27.5), (32, 29.5), (25, 30.5), (20, 26)]
    split = lambda x, y: y < 20.5 + (x - 20) * 0.12
    s.pillow(mz, 'fur', h=5, r=4, z0=7, smooth=1, clip=split, obj=50)
    s.pillow(mz, 'muzzle', h=5, r=4, z0=7, smooth=1, clip=lambda x, y: not split(x, y), obj=50)
    # lower jaw
    s.pillow([(23, 29), (36, 28.5), (33, 32.5), (26, 34)], 'muzzle', h=2.5, r=2, z0=6, smooth=1)
    # nose
    s.ellipsoid(39.6, 22.4, 2.6, 2.0, 'nose', rz=2, z0=13)
    img = s.render(mats, outline=OUT, inner=3.0)

    # ---- hand pass --------------------------------------------------------
    # notch in the near ear's back edge
    F.put(img, [(6, 5), (7, 6), (6, 6)], BGM)
    F.put(img, [(7, 5), (8, 7), (7, 7)], OUT)
    # heavy brow over the eye
    F.put(img, [(22, 14), (23, 14), (24, 14), (25, 15), (26, 15), (27, 16)], 4)
    # the eye: amber, a dark pupil looking ahead, a catch-light
    F.grid(img, 23, 16, [
        '111111',
        '1A1Ah1',
        '.1AA1.',
        '..11..',
    ], {'1': OUT, 'A': AMB, 'h': HI})
    # mouth line, slight upturn at the corner (gruff but kind)
    F.put(img, [(27, 29), (28, 29), (29, 29), (30, 29), (31, 29), (32, 29), (33, 28), (34, 28), (35, 28),
                (36, 27), (37, 27)], OUT)
    F.put(img, [(26, 28), (25, 28)], OUT)
    # darker mask around the eye, pale spot over it
    F.put(img, [(21, 17), (22, 18), (22, 19), (29, 18), (30, 19)], 4)
    F.put(img, [(24, 12), (25, 12)], 7)
    # nose catch-light
    F.put(img, [(38, 21)], 6)
    # whisker pores
    F.put(img, [(33, 24), (35, 25), (31, 25)], 5)
    # brass ring on the harness
    F.grid(img, 34, 41, ['.11.', '1AA1', '1hA1', '.11.'], {'1': OUT, 'A': AMB, 'h': HI})
    F.background(img, BGD, BGM, OUT)
    return img, P


# Faces: (key, speaker names that use it, function, expression). Speaker
# names are matched exactly against the 'Name: ' header of a dialogue page
# (tools/scriptc.py); a page written 'Name[expr]: ' picks that expression.
FACES = [
    ('osk', ('Osk',), osk, 'neutral'),
]

FACE_BANK = 0xF7          # one bank: a pool of unique 8x8 tiles + one table row per face
FACE_TILES = 36           # 6x6 tiles = 3x3 16x16 sprites


def _tiles(img):
    """48x48 rows -> 36 encoded 4bpp tiles, row-major (6 rows of 6)."""
    import gfx
    out = []
    for ty in range(6):
        for tx in range(6):
            px = [img[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)]
            out.append(gfx.encode_tile(px, 4))
    return out


def build(outdir):
    """Writes faces.chr / faces.pal / faces.asm / faces.inc / faces.json."""
    import json
    sys.path.insert(0, os.path.join(HERE, '..'))
    import gfx
    pool, index = [], {}
    pals, pal_index = [], {}
    rows = []
    names = {}
    for fid, (key, speakers, fn, expr) in enumerate(FACES):
        img, P = fn() if expr == 'neutral' else fn(expr)
        pb = gfx.palette_bytes(P)
        if pb not in pal_index:
            pal_index[pb] = len(pals)
            pals.append(pb)
        offs = []
        for t in _tiles(img):
            if t not in index:
                index[t] = len(pool)
                pool.append(t)
            offs.append(index[t])
        rows.append((key, expr, pal_index[pb], offs))
        for sp in speakers:
            names.setdefault(sp, {})[expr] = fid
    pal_bytes = b''.join(pals)
    head = 2 * len(rows) * (1 + FACE_TILES)
    tiles_addr = 0x8000 + len(pal_bytes) + head
    size = tiles_addr - 0x8000 + 32 * len(pool)
    if size > 0x8000:
        raise SystemExit(f'portraits: {size} bytes do not fit bank ${FACE_BANK:02X}')
    open(os.path.join(outdir, 'faces.chr'), 'wb').write(b''.join(pool))
    open(os.path.join(outdir, 'faces.pal'), 'wb').write(pal_bytes)
    with open(os.path.join(outdir, 'faces.asm'), 'w') as f:
        f.write('; generated by tools/art/portraits.py\n')
        f.write(f'.org ${FACE_BANK:02X}8000\nFacePals:\n .incbin "gfx/faces.pal"\nFaceTable:\n')
        for key, expr, pi, offs in rows:
            f.write(f' .dw {pi * 32}   ; {key} {expr}\n')
            f.write(' .dw ' + ', '.join(f'${tiles_addr + 32 * o:04X}' for o in offs) + '\n')
        f.write('FaceTiles:\n .incbin "gfx/faces.chr"\n')
    with open(os.path.join(outdir, 'faces.inc'), 'w') as f:
        f.write('; generated by tools/art/portraits.py\n')
        f.write(f'FACE_COUNT = {len(rows)}\nFACE_REC = {2 * (1 + FACE_TILES)}\n')
        for fid, (key, expr, _, _) in enumerate(rows):
            f.write(f'FACE_{key.upper()}{"" if expr == "neutral" else "_" + expr.upper()} = {fid}\n')
    json.dump(names, open(os.path.join(outdir, 'faces.json'), 'w'), indent=1, sort_keys=True)
    print(f'portraits: {len(rows)} faces, {len(pool)} unique tiles, {size} bytes in ${FACE_BANK:02X}')


def preview(path, scale=8):
    from PIL import Image
    ims = []
    for key, _, fn, expr in FACES:
        img, P = fn() if expr == 'neutral' else fn(expr)
        ims.append(F.to_image(img, P, scale))
    w = sum(i.width for i in ims) + 8 * (len(ims) - 1)
    out = Image.new('RGB', (w, ims[0].height), (40, 40, 40))
    x = 0
    for im in ims:
        out.paste(im, (x, 0))
        x += im.width + 8
    out.save(path)


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(HERE, '..', '..'))
    if len(sys.argv) > 1 and sys.argv[1] != 'build':
        preview(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    else:
        build(os.path.join(root, 'build', 'gfx'))
        preview(os.path.join(root, 'build', 'faces_preview.png'), 4)
