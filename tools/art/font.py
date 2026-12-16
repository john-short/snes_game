#!/usr/bin/env python3
"""The game's 8x8 font, drawn by hand. Glyph body uses colour 1; a drop shadow in
colour 2 is added one pixel right and down. Output: 2bpp tiles for ASCII $20-$7F
followed by extra UI glyphs (window frame, cursor, icons)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import gfx  # noqa: E402

G = {}


def glyph(ch, *rows):
    G[ch] = rows


glyph(' ', '')
glyph('!', '..#', '..#', '..#', '..#', '..#', '', '..#')
glyph('"', '.#.#', '.#.#', '')
glyph('#', '.#.#.', '#####', '.#.#.', '.#.#.', '#####', '.#.#.')
glyph('$', '..#..', '.####', '#.#..', '.###.', '..#.#', '####.', '..#..')
glyph('%', '##..#', '##.#.', '..#..', '.#...', '#..##', '...##')
glyph('&', '.##..', '#..#.', '.##..', '#..#.', '#...#', '.###.#')
glyph("'", '..#', '..#', '.#.')
glyph('(', '...#', '..#.', '.#..', '.#..', '.#..', '..#.', '...#')
glyph(')', '.#..', '..#.', '...#', '...#', '...#', '..#.', '.#..')
glyph('*', '', '.#.#.', '..#..', '#####', '..#..', '.#.#.')
glyph('+', '', '..#..', '..#..', '#####', '..#..', '..#..')
glyph(',', '', '', '', '', '', '..#', '..#', '.#.')
glyph('-', '', '', '', '#####')
glyph('.', '', '', '', '', '', '', '..#')
glyph('/', '....#', '...#.', '...#.', '..#..', '.#...', '.#...', '#....')
glyph('0', '.###.', '#...#', '#..##', '#.#.#', '##..#', '#...#', '.###.')
glyph('1', '..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.')
glyph('2', '.###.', '#...#', '....#', '..##.', '.#...', '#....', '#####')
glyph('3', '.###.', '#...#', '....#', '..##.', '....#', '#...#', '.###.')
glyph('4', '...#.', '..##.', '.#.#.', '#..#.', '#####', '...#.', '...#.')
glyph('5', '#####', '#....', '####.', '....#', '....#', '#...#', '.###.')
glyph('6', '..##.', '.#...', '#....', '####.', '#...#', '#...#', '.###.')
glyph('7', '#####', '....#', '...#.', '..#..', '.#...', '.#...', '.#...')
glyph('8', '.###.', '#...#', '#...#', '.###.', '#...#', '#...#', '.###.')
glyph('9', '.###.', '#...#', '#...#', '.####', '....#', '...#.', '.##..')
glyph(':', '', '', '..#', '', '', '..#')
glyph(';', '', '', '..#', '', '', '..#', '.#.')
glyph('<', '...#', '..#.', '.#..', '#...', '.#..', '..#.', '...#')
glyph('=', '', '', '#####', '', '#####')
glyph('>', '#...', '.#..', '..#.', '...#', '..#.', '.#..', '#...')
glyph('?', '.###.', '#...#', '....#', '..##.', '..#..', '', '..#..')
glyph('@', '.###.', '#...#', '#.###', '#.#.#', '#.###', '#....', '.###.')
glyph('A', '..#..', '.#.#.', '#...#', '#...#', '#####', '#...#', '#...#')
glyph('B', '####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.')
glyph('C', '.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.')
glyph('D', '###..', '#..#.', '#...#', '#...#', '#...#', '#..#.', '###..')
glyph('E', '#####', '#....', '#....', '####.', '#....', '#....', '#####')
glyph('F', '#####', '#....', '#....', '####.', '#....', '#....', '#....')
glyph('G', '.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.####')
glyph('H', '#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#')
glyph('I', '.###.', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.')
glyph('J', '..###', '...#.', '...#.', '...#.', '...#.', '#..#.', '.##..')
glyph('K', '#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#')
glyph('L', '#....', '#....', '#....', '#....', '#....', '#....', '#####')
glyph('M', '#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#')
glyph('N', '#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#', '#...#')
glyph('O', '.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.')
glyph('P', '####.', '#...#', '#...#', '####.', '#....', '#....', '#....')
glyph('Q', '.###.', '#...#', '#...#', '#...#', '#.#.#', '#..#.', '.##.#')
glyph('R', '####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#')
glyph('S', '.###.', '#...#', '#....', '.###.', '....#', '#...#', '.###.')
glyph('T', '#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..')
glyph('U', '#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.')
glyph('V', '#...#', '#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..')
glyph('W', '#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#')
glyph('X', '#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#')
glyph('Y', '#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..')
glyph('Z', '#####', '....#', '...#.', '..#..', '.#...', '#....', '#####')
glyph('[', '.###', '.#..', '.#..', '.#..', '.#..', '.#..', '.###')
glyph('\\', '#....', '.#...', '.#...', '..#..', '...#.', '...#.', '....#')
glyph(']', '###.', '..#.', '..#.', '..#.', '..#.', '..#.', '###.')
glyph('^', '..#..', '.#.#.', '#...#')
glyph('_', '', '', '', '', '', '', '#####')
glyph('`', '.#.', '..#')
glyph('a', '', '', '.###.', '....#', '.####', '#...#', '.####')
glyph('b', '#....', '#....', '####.', '#...#', '#...#', '#...#', '####.')
glyph('c', '', '', '.###.', '#....', '#....', '#...#', '.###.')
glyph('d', '....#', '....#', '.####', '#...#', '#...#', '#...#', '.####')
glyph('e', '', '', '.###.', '#...#', '#####', '#....', '.###.')
glyph('f', '..##.', '.#...', '####.', '.#...', '.#...', '.#...', '.#...')
glyph('g', '', '', '.####', '#...#', '#...#', '.####', '....#', '.###.')
glyph('h', '#....', '#....', '####.', '#...#', '#...#', '#...#', '#...#')
glyph('i', '..#..', '', '.##..', '..#..', '..#..', '..#..', '.###.')
glyph('j', '...#.', '', '..##.', '...#.', '...#.', '...#.', '#..#.', '.##..')
glyph('k', '#....', '#....', '#..#.', '#.#..', '##...', '#.#..', '#..#.')
glyph('l', '.##..', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.')
glyph('m', '', '', '##.#.', '#.#.#', '#.#.#', '#.#.#', '#...#')
glyph('n', '', '', '####.', '#...#', '#...#', '#...#', '#...#')
glyph('o', '', '', '.###.', '#...#', '#...#', '#...#', '.###.')
glyph('p', '', '', '####.', '#...#', '#...#', '####.', '#....', '#....')
glyph('q', '', '', '.####', '#...#', '#...#', '.####', '....#', '....#')
glyph('r', '', '', '#.##.', '##..#', '#....', '#....', '#....')
glyph('s', '', '', '.####', '#....', '.###.', '....#', '####.')
glyph('t', '.#...', '.#...', '####.', '.#...', '.#...', '.#..#', '..##.')
glyph('u', '', '', '#...#', '#...#', '#...#', '#..##', '.##.#')
glyph('v', '', '', '#...#', '#...#', '.#.#.', '.#.#.', '..#..')
glyph('w', '', '', '#...#', '#.#.#', '#.#.#', '#.#.#', '.#.#.')
glyph('x', '', '', '#...#', '.#.#.', '..#..', '.#.#.', '#...#')
glyph('y', '', '', '#...#', '#...#', '#...#', '.####', '....#', '.###.')
glyph('z', '', '', '#####', '...#.', '..#..', '.#...', '#####')
glyph('{', '...#', '..#.', '..#.', '.#..', '..#.', '..#.', '...#')
glyph('|', '..#', '..#', '..#', '..#', '..#', '..#', '..#')
glyph('}', '#...', '.#..', '.#..', '..#.', '.#..', '.#..', '#...')
glyph('~', '', '', '.#..#', '#.##.', '')
glyph('\x7f', '')

# Extra UI tiles (raw, using colours 1-3 directly; no auto shadow).
# Window frames use BG3 palette 3: 1 = cream highlight, 2 = dark navy,
# 3 = window gradient. A 4-px frame: outer dark, cream, dithered mid, inner
# dark; brass studs in the corners.
def _frame():
    top = ['22222222', '11111111', '12121212', '22222222'] + ['33333333'] * 4
    left = [('2112' if y % 2 == 0 else '2122') + '3333' for y in range(8)]
    tl = [list(r) for r in left]
    for y in range(4):
        for x in range(4, 8):
            tl[y][x] = top[y][x]
    stud = ['.22.', '2112', '2122', '.22.']
    for y in range(4):
        for x in range(4):
            tl[y][x] = stud[y][x]
    tl = [''.join(r) for r in tl]
    hflip = lambda rows: [r[::-1] for r in rows]
    vflip = lambda rows: rows[::-1]
    return {
        'win_tl': tl, 'win_t': top, 'win_tr': hflip(tl),
        'win_l': left, 'win_c': ['33333333'] * 8, 'win_r': hflip(left),
        'win_bl': vflip(tl), 'win_b': vflip(top), 'win_br': vflip(hflip(tl)),
    }


UI = dict(_frame())
UI.update({
    # filled, as the VWF cursor ($7F) on the title and in battle (UI review r3 P3: hollow here)
    'cursor': ['13333333', '11333333', '11133333', '11113333', '11123333', '11233333', '12333333', '32333333'],
    # continue arrow (drawn in the gold palette), two frames for a 1-px bob
    'arrow_down': ['33333333', '33333333', '21111123', '32111233', '33212333', '33323333', '33333333', '33333333'],
    'blank_fill': ['33333333'] * 8,
    'arrow_right': ['31333333', '31133333', '31113333', '31111333', '31113333', '31133333', '31333333', '32333333'],
    'arrow_down2': ['33333333', '33333333', '33333333', '21111123', '32111233', '33212333', '33323333', '33333333'],
    # the haul bar (script op `haul`): a lit cell and an empty slot
    'bar_full': ['33333333', '22222222', '21111112', '21111112', '21212112', '21212122', '22222222', '33333333'],
    'bar_empty': ['33333333', '22222222', '23333332', '23232332', '23333332', '23232332', '22222222', '33333333'],
    # battle status icons (bt_draw BtDrawStatus col 30; UI review r1 P3: were letters P/Z/S/X)
    'ic_poison': ['33313333', '33313333', '33111333', '31121133', '31211133', '31111133', '33111333', '33333333'],
    'ic_sleep': ['33331113', '33333133', '33331113', '11111333', '33313333', '33133333', '31333333', '11111333'],
    'ic_swallow': ['33333333', '11111113', '13131313', '33333333', '33333333', '31313133', '11111113', '33333333'],
    'ic_ko': ['33111333', '31111133', '11111113', '13113113', '11111113', '31131133', '31313133', '33333333'],
    # list scroll markers (UI review r4 P2-8: were the letters ^ and v)
    'list_up': ['33333333', '33133333', '31112333', '11111233', '32222233', '33333333', '33333333', '33333333'],
    'list_down': ['33333333', '33333333', '11111233', '31112333', '33123333', '33323333', '33333333', '33333333'],
})
UI_ORDER = ['win_tl', 'win_t', 'win_tr', 'win_l', 'win_c', 'win_r', 'win_bl', 'win_b', 'win_br',
            'cursor', 'arrow_down', 'blank_fill', 'arrow_right', 'arrow_down2', 'bar_full', 'bar_empty',
            'ic_poison', 'ic_sleep', 'ic_swallow', 'ic_ko', 'list_up', 'list_down']
assert len(UI_ORDER) <= 31, 'UI tiles run into the clear-font copy at $80 ($7F stays empty)'


def glyph_pixels(rows, fill=0):
    """Return 64 indices: body=1, shadow=2, background=fill."""
    body = [[0] * 8 for _ in range(8)]
    for y, r in enumerate(rows[:8]):
        for x, c in enumerate(r[:8]):
            if c == '#':
                body[y][x] = 1
    px = [[fill] * 8 for _ in range(8)]
    for y in range(8):
        for x in range(8):
            if body[y][x]:
                px[y][x] = 1
            elif (x > 0 and y > 0 and body[y - 1][x - 1]) or (x > 0 and body[y][x - 1]):
                px[y][x] = 2
    return [p for row in px for p in row]


def build(fill=3):
    """Font glyphs are drawn on colour `fill` (window background) so text sits on
    windows seamlessly; the UI tiles follow."""
    out = bytearray()
    for code in range(0x20, 0x80):
        ch = chr(code)
        rows = G.get(ch, ('#####', '#...#', '#...#', '#...#', '#####'))
        px = glyph_pixels(rows, 0 if code == 0x7F else fill)
        out += gfx.encode_tile(px, 2)
    for name in UI_ORDER:
        rows = UI[name]
        px = [int(c) if c != '.' else 0 for r in rows for c in r]
        out += gfx.encode_tile(px, 2)
    # second copy of the glyphs on a transparent background at tile 128
    # (title, game over, captions): print with text_attr | $0080
    while len(out) < 128 * 16:
        out += bytes(16)
    for code in range(0x20, 0x80):
        rows = G.get(chr(code), ('#####', '#...#', '#...#', '#...#', '#####'))
        out += gfx.encode_tile(glyph_pixels(rows, 0), 2)
    # transparent cursor at $E9 (= cursor $69 | $80)
    while len(out) < 0xE9 * 16:
        out += bytes(16)
    cur = [int(c) if c not in '.3' else 0 for r in UI['cursor'] for c in r]
    out += gfx.encode_tile(cur, 2)
    return bytes(out)


FONT_UI_BASE = 0x60  # tile index of first UI tile (after 96 glyphs)

# ---------------------------------------------------------------------------
# Variable-width font (dialogue): the same glyphs with blank columns trimmed.
# vwf.bin: 100 entries x 9 bytes for $20-$83: advance (px), 8 rows (MSB = left); $80-$83 = status icons.
# ---------------------------------------------------------------------------
SPACE_ADVANCE = 3


def vwf_glyph(ch):
    rows = G.get(ch, ('#####', '#...#', '#...#', '#...#', '#####'))
    cols = [x for r in rows for x, c in enumerate(r) if c == '#']
    if not cols:
        return SPACE_ADVANCE, [0] * 8
    x0, x1 = min(cols), max(cols)
    bits = []
    for y in range(8):
        r = rows[y] if y < len(rows) else ''
        v = 0
        for x in range(x0, x1 + 1):
            if x < len(r) and r[x] == '#':
                v |= 0x80 >> (x - x0)
        bits.append(v)
    return (x1 - x0 + 1) + 1, bits      # +1: gap (the shadow falls in it)


def build_shift():
    """vwf_shift.bin: 8 x 256 little-endian words, (byte << 8) >> shift, for VwfPutChar
    (core/vwf.asm VwfShiftTab: offset shift * 512 + byte * 2)."""
    out = bytearray()
    for sh in range(8):
        for b in range(256):
            v = (b << 8) >> sh
            out += bytes((v & 255, v >> 8))
    return bytes(out)


def vwf_advance(ch):
    return vwf_glyph(ch)[0]


def text_width(s):
    """Width in pixels of s in the variable-width font."""
    return sum(vwf_advance(c) for c in s)


def build_vwf():
    out = bytearray()
    for code in range(0x20, 0x80):
        if code == 0x7F:                   # menu cursor (VWF only: tile $5F stays empty)
            rows = ['#...', '##..', '###.', '####', '###.', '##..', '#...']
            bits = [sum(0x80 >> x for x, c in enumerate(r) if c == '#') for r in rows] + [0]
            out.append(6)
            out += bytes(bits)
            continue
        adv, bits = vwf_glyph(chr(code))
        out.append(adv)
        out += bytes(bits)
    # $80-$83: battle status icons (poison, sleep, swallow, KO) for the battle
    # status canvas; same pictures as the fixed-font UI tiles, '1' = body
    for name in VWF_ICONS:
        if name in VWF_BADGE:
            bits = badge_bits(VWF_BADGE[name])
            out.append(9)
            out += bytes(bits)
            continue
        rows = UI.get(name) or VWF_ONLY[name]
        bits = [sum(0x80 >> x for x, c in enumerate(r) if c == '1') for r in rows]
        out.append(9)
        out += bytes(bits)
    return bytes(out)


VWF_ICONS = ['ic_poison', 'ic_sleep', 'ic_swallow', 'ic_ko',
             'ic_blind', 'ic_silence']   # VWF codes $80-$85
# icons only the VWF has (UI review r2 P2-3: Blind and Silence had none)
VWF_ONLY = {
    'ic_blind': ['33333333', '33333333', '13333313', '31333133', '33111333', '31313133', '33333333', '33333333'],  # a shut eye, lashes down (battle FX r5: the struck eye read as a stray glyph)
    'ic_silence': ['31111133', '13333313', '13131313', '13313313',   # a speech bubble with an X
                   '13131313', '31111133', '31333333', '13333333'],
}

# Ailments in the battle status window are tags: a solid 7x7 block with the letter cut
# out (the VWF shadow paints the cut dark), so they read as status badges and not as
# stray glyphs (battle FX r5 and r8: 3 of 3 readers read the small pictures as garbage).
# P poison, Z sleep, B blind, S silence; KO keeps its skull and swallow its jaws.
VWF_BADGE = {
    'ic_poison': ['##.', '#.#', '##.', '#..', '#..'],
    'ic_sleep': ['#####', '...#.', '..#..', '.#...', '#####'],   # 5 wide: at 3 wide the Z read as a 2 (FX review r10)
    'ic_blind': ['##.', '#.#', '##.', '#.#', '##.'],
    'ic_silence': ['.##', '#..', '.#.', '..#', '##.'],
}


def badge_bits(letter):
    rows = []
    x0 = (7 - len(letter[0])) // 2                             # centred in the block
    for y in range(7):
        b = 0x80 | 0x40 | 0x20 | 0x10 | 0x08 | 0x04 | 0x02     # 7 px block
        if 1 <= y <= 5:
            for x, c in enumerate(letter[y - 1]):
                if c == '#':
                    b &= ~(0x80 >> (x + x0))
        rows.append(b)
    return rows + [0]


def preview(path):
    from PIL import Image
    data = build()
    n = len(data) // 16
    cols = 16
    rows = (n + cols - 1) // cols
    img = Image.new('RGB', (cols * 8, rows * 8))
    pal = [(0, 0, 0), (255, 255, 255), (40, 40, 80), (60, 80, 160)]
    for t in range(n):
        px = gfx.decode_tile(data[t * 16:(t + 1) * 16], 2)
        for i, p in enumerate(px):
            img.putpixel(((t % cols) * 8 + i % 8, (t // cols) * 8 + i // 8), pal[p])
    img.resize((img.width * 3, img.height * 3), Image.NEAREST).save(path)


if __name__ == '__main__':
    out = sys.argv[1]
    open(out, 'wb').write(build())
    open(os.path.join(os.path.dirname(out), 'vwf.bin'), 'wb').write(build_vwf())
    open(os.path.join(os.path.dirname(out), 'vwf_shift.bin'), 'wb').write(build_shift())
    if len(sys.argv) > 2:
        preview(sys.argv[2])
