#!/usr/bin/env python3
"""SNES graphics conversion: indexed images -> planar tiles, palettes, tilemaps.

Images are indexed (PIL mode 'P') or given as 2D lists of colour indices. For 4bpp,
index p means sub-palette p // 16, colour p % 16; every 8x8 tile must use one
sub-palette. Colour 0 of each sub-palette is transparent.

CLI:
  gfx.py tiles in.png out.chr --bpp 4                 tiles in reading order
  gfx.py map in.png out.chr out.map --bpp 4 [--pal-base 0] [--tile-base 0] [--no-flip]
  gfx.py pal in.png out.pal [--colors 16]
"""

import argparse
import sys


def rgb_to_bgr555(r, g, b):
    return ((b >> 3) << 10) | ((g >> 3) << 5) | (r >> 3)


def bgr555_to_rgb(c):
    r = (c & 31) << 3
    g = ((c >> 5) & 31) << 3
    b = ((c >> 10) & 31) << 3
    return (r | r >> 5, g | g >> 5, b | b >> 5)


def encode_tile(pixels, bpp):
    """pixels: 64 colour indices (row-major), returns planar bytes."""
    out = bytearray(8 * bpp)
    for plane_pair in range(bpp // 2):
        for y in range(8):
            b0 = b1 = 0
            for x in range(8):
                p = pixels[y * 8 + x]
                b0 |= ((p >> (plane_pair * 2)) & 1) << (7 - x)
                b1 |= ((p >> (plane_pair * 2 + 1)) & 1) << (7 - x)
            out[plane_pair * 16 + y * 2] = b0
            out[plane_pair * 16 + y * 2 + 1] = b1
    return bytes(out)


def decode_tile(data, bpp):
    px = [0] * 64
    for plane_pair in range(bpp // 2):
        for y in range(8):
            b0 = data[plane_pair * 16 + y * 2]
            b1 = data[plane_pair * 16 + y * 2 + 1]
            for x in range(8):
                px[y * 8 + x] |= ((b0 >> (7 - x)) & 1) << (plane_pair * 2)
                px[y * 8 + x] |= ((b1 >> (7 - x)) & 1) << (plane_pair * 2 + 1)
    return px


def grid_from_image(img):
    if img.mode != 'P':
        raise ValueError('image must be indexed (mode P)')
    w, h = img.size
    data = list(img.getdata())
    return [data[y * w:(y + 1) * w] for y in range(h)]


def tiles_of(grid):
    """Yield (tx, ty, 64 indices) in reading order."""
    h = len(grid)
    w = len(grid[0])
    if w % 8 or h % 8:
        raise ValueError(f'image size {w}x{h} not a multiple of 8')
    for ty in range(h // 8):
        for tx in range(w // 8):
            px = []
            for y in range(8):
                px += grid[ty * 8 + y][tx * 8:tx * 8 + 8]
            yield tx, ty, px


def split_palette(px, bpp):
    ncol = 1 << bpp
    if bpp == 8:
        return 0, px
    pals = {p // ncol for p in px if p % ncol}
    if len(pals) > 1:
        raise ValueError(f'tile uses several sub-palettes: {sorted(pals)}')
    pal = pals.pop() if pals else 0
    return pal, [p % ncol for p in px]


def convert_tiles(grid, bpp):
    out = bytearray()
    for _, _, px in tiles_of(grid):
        _, local = split_palette(px, bpp)
        out += encode_tile(local, bpp)
    return bytes(out)


def hflip(px):
    return [px[y * 8 + 7 - x] for y in range(8) for x in range(8)]


def vflip(px):
    return [px[(7 - y) * 8 + x] for y in range(8) for x in range(8)]


def convert_map(grid, bpp, tile_base=0, pal_base=0, flips=True, priority=False, dedup=True,
                existing=None):
    """Returns (tile bytes, tilemap words list, map width in tiles).
    `existing` may be a dict of already-placed tiles (tuple(px) -> index) to share."""
    lookup = existing if existing is not None else {}
    tiles = []
    entries = []
    width = len(grid[0]) // 8
    next_index = tile_base + (len(lookup) if existing is not None else 0)
    for _, _, px in tiles_of(grid):
        pal, local = split_palette(px, bpp)
        key = tuple(local)
        found = None
        if dedup:
            if key in lookup:
                found = (lookup[key], 0)
            elif flips:
                for fl, fx in ((1, hflip(local)), (2, vflip(local)), (3, vflip(hflip(local)))):
                    k = tuple(fx)
                    if k in lookup:
                        found = (lookup[k], fl)
                        break
        if found is None:
            idx = next_index
            next_index += 1
            lookup[key] = idx
            tiles.append(encode_tile(local, bpp))
            found = (idx, 0)
        idx, fl = found
        e = (idx & 0x3FF) | (((pal + pal_base) & 7) << 10)
        if priority:
            e |= 0x2000
        if fl & 1:
            e |= 0x4000
        if fl & 2:
            e |= 0x8000
        entries.append(e)
    return b''.join(tiles), entries, width


def palette_bytes(colors):
    """colors: list of (r,g,b) -> little-endian BGR555 bytes"""
    out = bytearray()
    for r, g, b in colors:
        c = rgb_to_bgr555(r, g, b)
        out += bytes([c & 0xFF, c >> 8])
    return bytes(out)


def image_palette(img, count):
    pal = img.getpalette() or []
    cols = [tuple(pal[i * 3:i * 3 + 3]) for i in range(min(count, len(pal) // 3))]
    while len(cols) < count:
        cols.append((0, 0, 0))
    return cols


def words_bytes(words):
    out = bytearray()
    for w in words:
        out += bytes([w & 0xFF, w >> 8])
    return bytes(out)


def main():
    from PIL import Image
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    t = sub.add_parser('tiles')
    t.add_argument('input'); t.add_argument('output'); t.add_argument('--bpp', type=int, default=4)
    m = sub.add_parser('map')
    m.add_argument('input'); m.add_argument('chr'); m.add_argument('map')
    m.add_argument('--bpp', type=int, default=4)
    m.add_argument('--tile-base', type=int, default=0)
    m.add_argument('--pal-base', type=int, default=0)
    m.add_argument('--no-flip', action='store_true')
    m.add_argument('--priority', action='store_true')
    p = sub.add_parser('pal')
    p.add_argument('input'); p.add_argument('output'); p.add_argument('--colors', type=int, default=16)
    a = ap.parse_args()
    img = Image.open(a.input)
    if a.cmd == 'tiles':
        data = convert_tiles(grid_from_image(img), a.bpp)
        open(a.output, 'wb').write(data)
    elif a.cmd == 'map':
        chr_, entries, w = convert_map(grid_from_image(img), a.bpp, a.tile_base, a.pal_base,
                                       not a.no_flip, a.priority)
        open(a.chr, 'wb').write(chr_)
        open(a.map, 'wb').write(words_bytes(entries))
        print(f'{len(chr_) // (8 * a.bpp)} unique tiles, map {w} wide')
    else:
        open(a.output, 'wb').write(palette_bytes(image_palette(img, a.colors)))


if __name__ == '__main__':
    sys.exit(main())
