#!/usr/bin/env python3
"""Render every map in full from the compiled tileset data, exactly as the ROM
draws it (same overlay/face/auto-tile code as tools/mapc.py), NPC and chest
markers included. Output: build/maps_png/<map>.png. Run by tools/build.py.

    python3 tools/maps/render.py [map ...]
"""
import glob
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import mapc  # noqa: E402

_ts = {}


def load_ts(ts):
    if ts not in _ts:
        g = os.path.join(ROOT, 'build', 'gfx', f'ts_{ts}')
        chr_ = open(g + '.chr', 'rb').read()
        pb = open(g + '.pal', 'rb').read()
        pal = [(0, 0, 0)] * 16
        for i in range(0, len(pb), 2):
            c = pb[i] | pb[i + 1] << 8
            pal.append(((c & 31) * 255 // 31, ((c >> 5) & 31) * 255 // 31, ((c >> 10) & 31) * 255 // 31))
        tiles = {}
        _ts[ts] = (chr_, pal, tiles, json.load(open(g + '.json')))
    return _ts[ts]


def tile_img(ts, w):
    chr_, pal, cache, _ = load_ts(ts)
    if w in cache:
        return cache[w]
    t, p = w & 0x3FF, (w >> 10) & 7
    b = chr_[t * 32:t * 32 + 32]
    im = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
    if len(b) == 32:
        for y in range(8):
            for x in range(8):
                bit = 7 - x
                c = (((b[y * 2] >> bit) & 1) | (((b[y * 2 + 1] >> bit) & 1) << 1)
                     | (((b[16 + y * 2] >> bit) & 1) << 2) | (((b[17 + y * 2] >> bit) & 1) << 3))
                if c:
                    im.putpixel((x, y), pal[p * 16 + c] + (255,))
    if w & 0x4000:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if w & 0x8000:
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    cache[w] = im
    return im


def render(name, out_dir, markers=True):
    path = os.path.join(ROOT, 'assets', 'maps', f'{name}.map')
    s = mapc.parse(path)
    ts = s['tileset'][0]
    tsd = load_ts(ts)[3]
    legend = {e[0]: e[1:].strip() for e in s.get('legend', [])}
    rows = s['map']
    w = max(len(r) for r in rows)
    h = len(rows)
    grid = [[legend.get(r[x] if x < len(r) else ' ') for x in range(w)] for r in rows]
    for y in range(h):
        for x in range(w):
            v = grid[y][x]
            if v and '|' in v:
                o = v.split('|')
                grid[y][x] = o[((x * 73856093) ^ (y * 19349663)) % 97 % len(o)]
    cells = mapc.cell_grid(name, grid, tsd)
    img = Image.new('RGBA', (w * 16, h * 16), (0, 0, 0, 255))
    for y, row in enumerate(cells):
        for x, (lo, up, _) in enumerate(row):
            for layer in (lo, up):
                for q in range(4):
                    if layer[q]:
                        t = tile_img(ts, layer[q])
                        img.alpha_composite(t, (x * 16 + (q & 1) * 8, y * 16 + (q >> 1) * 8))
    if markers:
        d = ImageDraw.Draw(img)
        for key, col in (('npcs', (255, 80, 200)), ('chests', (255, 220, 0)), ('signs', (80, 220, 255)),
                         ('warps', (80, 255, 80)), ('triggers', (255, 140, 0))):
            for e in s.get(key, []):
                t = e.split()
                x, y = int(t[0]), int(t[1])
                d.rectangle((x * 16 + 1, y * 16 + 1, x * 16 + 14, y * 16 + 14), outline=col)
    os.makedirs(out_dir, exist_ok=True)
    img.convert('RGB').save(os.path.join(out_dir, f'{name}.png'))


def main():
    names = sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, 'assets', 'maps', '*.map')))
    out = os.path.join(ROOT, 'build', 'maps_png')
    for n in names:
        render(n, out, markers=not os.environ.get('NOMARK'))
    print(f'render: {len(names)} maps -> build/maps_png/')


if __name__ == '__main__':
    main()
