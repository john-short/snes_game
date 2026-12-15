#!/usr/bin/env python3
"""Character portraits: 48x48 busts for the dialogue box (and later the menus).

The art is made elsewhere and dropped in as PNG files; this tool only checks
and packs it. Source: assets/portraits/
  faces.txt          one line per face: `key: Speaker Name, Other Name`
                     (the names are matched exactly against a dialogue page's
                     `Name:` header; see tools/scriptc.py)
  <key>.png          the neutral face, 48x48
  <key>_<expr>.png   an expression, picked in a script with `Name[expr]: ...`
PNG rules: 48x48, opaque (the portrait draws its own background and frame),
at most 15 colours (OBJ colour 0 is transparent, so 15 are usable), the face
turned to the right, toward the text. See docs/PIPELINES.md "Add a portrait".

Output (build): build/gfx/faces.chr (deduped 4bpp tile pool), faces.pal,
faces.asm (FacePals, FaceTable: per face a palette offset + 36 tile addresses,
6 rows of 6), faces.inc (FACE_COUNT, FACE_REC, FACE_<KEY>[_<EXPR>]) and
faces.json ({speaker: {expr: id}}, read by scriptc). Bank $F7.
With no PNGs there are no faces: every speaker header gets face $FF (none).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'assets', 'portraits')

FACE_BANK = 0xF7
FACE_BANK2 = 0xED     # tiles of the faces that do not fit $F7 (bit 15 of a record's palette word)
FACE_TILES = 36
W = H = 48


def _load(path):
    """PNG -> (rows of indices 1-15, palette of 16 (r,g,b), index 0 unused)."""
    from PIL import Image
    im = Image.open(path).convert('RGBA')
    if im.size != (W, H):
        raise SystemExit(f'portraits: {path} is {im.size[0]}x{im.size[1]}, must be {W}x{H}')
    cols, rows = [], []
    for y in range(H):
        row = []
        for x in range(W):
            r, g, b, a = im.getpixel((x, y))
            if a < 128:
                raise SystemExit(f'portraits: {path} has a transparent pixel at {x},{y}; portraits are opaque')
            c = (r, g, b)
            if c not in cols:
                cols.append(c)
                if len(cols) > 15:
                    raise SystemExit(f'portraits: {path} has more than 15 colours')
            row.append(cols.index(c) + 1)
        rows.append(row)
    pal = [(0, 0, 0)] + cols + [(0, 0, 0)] * (15 - len(cols))
    return rows, pal


def _faces():
    """[(key, speakers, expr, png path)] from assets/portraits/faces.txt."""
    out = []
    man = os.path.join(SRC, 'faces.txt')
    if not os.path.exists(man):
        return out
    for ln in open(man, encoding='utf-8'):
        ln = ln.split('#', 1)[0].strip()
        if not ln:
            continue
        key, names = ln.split(':', 1)
        key = key.strip()
        speakers = tuple(n.strip() for n in names.split(',') if n.strip())
        base = os.path.join(SRC, key + '.png')
        if not os.path.exists(base):
            raise SystemExit(f'portraits: faces.txt names {key} but {base} is missing')
        out.append((key, speakers, 'neutral', base))
        for fn in sorted(os.listdir(SRC)):
            if fn.startswith(key + '_') and fn.endswith('.png'):
                out.append((key, speakers, fn[len(key) + 1:-4], os.path.join(SRC, fn)))
    return out


FACES = _faces()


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
    pools = [([], {}), ([], {})]      # tile pools for $F7 (after the tables) and FACE_BANK2
    pals, pal_index = [], {}
    rows = []
    names = {}
    loaded = []
    for fid, (key, speakers, expr, path) in enumerate(FACES):
        img, P = _load(path)
        pb = gfx.palette_bytes(P)
        if pb not in pal_index:
            pal_index[pb] = len(pals)
            pals.append(pb)
        loaded.append((key, expr, pal_index[pb], list(_tiles(img))))
        for sp in speakers:
            names.setdefault(sp, {})[expr] = fid
    pal_bytes = b''.join(pals)
    head = 2 * len(loaded) * (1 + FACE_TILES)
    tiles_addr = (0x8000 + len(pal_bytes) + head, 0x8000)
    room = (0x8000 - (tiles_addr[0] - 0x8000), 0x8000)
    for key, expr, pi, tiles in loaded:
        for b in (0, 1):
            pool, index = pools[b]
            new = len({t for t in tiles if t not in index})
            if 32 * (len(pool) + new) <= room[b]:
                break
        else:
            raise SystemExit(f'portraits: face {key} {expr} does not fit banks ${FACE_BANK:02X}/${FACE_BANK2:02X}')
        offs = []
        for t in tiles:
            if t not in index:
                index[t] = len(pool)
                pool.append(t)
            offs.append(index[t])
        rows.append((key, expr, pi, b, offs))
    for b, name in ((0, 'faces.chr'), (1, 'faces2.chr')):
        open(os.path.join(outdir, name), 'wb').write(b''.join(pools[b][0]))
    open(os.path.join(outdir, 'faces.pal'), 'wb').write(pal_bytes)
    with open(os.path.join(outdir, 'faces.asm'), 'w') as f:
        f.write('; generated by tools/art/portraits.py\n')
        f.write(f'.org ${FACE_BANK:02X}8000\nFacePals:\n .incbin "gfx/faces.pal"\nFaceTable:\n')
        for key, expr, pi, b, offs in rows:
            f.write(f' .dw {pi * 32 | (0x8000 if b else 0)}   ; {key} {expr}\n')
            f.write(' .dw ' + ', '.join(f'${tiles_addr[b] + 32 * o:04X}' for o in offs) + '\n')
        f.write('FaceTiles:\n .incbin "gfx/faces.chr"\n')
        f.write(f'.org ${FACE_BANK2:02X}8000\nFaceTiles2:\n .incbin "gfx/faces2.chr"\n')
    with open(os.path.join(outdir, 'faces.inc'), 'w') as f:
        f.write('; generated by tools/art/portraits.py\n')
        f.write(f'FACE_COUNT = {len(rows)}\nFACE_REC = {2 * (1 + FACE_TILES)}\n')
        for fid, (key, expr, _, _, _) in enumerate(rows):
            f.write(f'FACE_{key.upper()}{"" if expr == "neutral" else "_" + expr.upper()} = {fid}\n')
    size = (tiles_addr[0] - 0x8000 + 32 * len(pools[0][0]), 32 * len(pools[1][0]))
    json.dump(names, open(os.path.join(outdir, 'faces.json'), 'w'), indent=1, sort_keys=True)
    print(f'portraits: {len(rows)} faces, {len(pools[0][0]) + len(pools[1][0])} unique tiles, '
          f'{size[0]} bytes in ${FACE_BANK:02X}, {size[1]} in ${FACE_BANK2:02X}')


if __name__ == '__main__':
    build(os.path.join(ROOT, 'build', 'gfx'))
