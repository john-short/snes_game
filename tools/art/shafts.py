"""Light-shaft shapes for field/light.asm (art review r5 R7).

Sunlight through the Archive Tower's windows falls across the floor as warm
shafts: HDMA channel 3 draws windows 1 and 2 line by line and colour math adds
a warm colour inside them (light.asm @shafts). Each window holds one span per
line, so a room has at most two shafts that share screen lines (one in each
window). Shapes are fixed in the map (no drift, unlike the clouds).

Output build/shafts.inc:
  ShaftShape_<n>: a row count, then a (left, right) signed-byte pair per 2-line
                  row, relative to the entry's x; the first row is at its y.
  ShapeSets continued: one set (four 8-byte entries x, y, window, pointer) per
                  map, set 0 being the clouds in light.asm.
  ShaftMaps:      (map id, set * 32, extra brightness) words, $FFFF-terminated.
                  BRIGHT adds to SUN_R/G/B (light.asm) for maps whose floor is dark.
"""
import math
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


def beam(w0, w1, length, drift, end=14):
    """A shaft falling from a window: w0 wide at the top, w1 at the bottom,
    drifting `drift` px right over `length` lines, the foot rounded off over
    `end` lines (the pool it makes on the floor). Rows relative to the top
    centre."""
    rows = []
    for i in range(0, length, 2):
        t = i / max(1, length - 1)
        c = drift * t
        hw = (w0 + (w1 - w0) * t) / 2
        k = length - i
        if k < end:                       # rounded foot
            hw *= math.sqrt(max(0.0, 1 - ((end - k) / end) ** 2))
        if hw < 1:
            break
        rows.append((int(round(c - hw)), int(round(c + hw))))
    return rows


def beam_pool(w0, w1, length, drift, rx, ry):
    """A shaft that lands in a pool: beam() narrowing as it falls, then an ellipse rx by ry (2*ry lines tall)
    centred where the shaft meets the floor, wider than the shaft, so the light reads as lying on the planks
    (p04 playtest: "why doesn't the light beam cast light on the floor?")."""
    rows = beam(w0, w1, length, drift, end=1)
    top = length - ry                     # the pool's top line, relative to the beam top
    cx = drift
    out = []
    for k in range(0, length + ry, 2):
        span = rows[k // 2] if k // 2 < len(rows) else None
        t = (k + 1 - length) / ry
        if abs(t) < 1:
            hw = rx * math.sqrt(1 - t * t)
            if hw > 6:                    # a ragged rim, as pool(): the edge dithers instead of a drawn oval
                hw += (0, 3, 1, 2)[(k // 2) % 4] - 1.5
            if hw >= 2:
                e = (int(round(cx - hw)), int(round(cx + hw)))
                span = e if span is None else (min(span[0], e[0]), max(span[1], e[1]))
        if span is None:
            break
        out.append(span)
    return out


def pool(rx, ry):
    """A lamp's pool of light on a night map: an ellipse rx by ry, its rows
    relative to the top centre (the entry's y is the top of the pool)."""
    rows = []
    for i in range(0, 2 * ry, 2):
        t = (i + 1 - ry) / ry
        hw = rx * math.sqrt(max(0.0, 1 - t * t))
        # (Ch7 art r2) a ragged edge: alternate 2-line rows reach 3 px further out or 3 px less, so the
        # rim dithers like the style guide's checker band instead of stepping in 8 px stairs
        hw += 3 if (i // 2) % 2 else -3
        if hw >= 1:
            # a ragged rim (ch5-6 field art r1: the pools were hard ochre discs): each 2-line row steps
            # 0-3 px in or out, so the edge reads as a dithered band rather than a drawn ellipse
            j = (0, 3, 1, 2)[(i // 2) % 4] - 1 if hw > 6 else 0
            rows.append((-int(round(hw)) - j, int(round(hw)) + (1 - j)))
    return rows


def ripple(seed):
    """A caustic ripple: a thin curved rope of light 22-40 px long and 6-10 lines tall."""
    r = __import__('random').Random(seed)
    n = r.randint(3, 4)
    ln = r.randint(40, 72)
    bend = r.choice((-1, 1)) * r.uniform(4, 9)
    rows = []
    for i in range(n):
        t = (i + 0.5) / n
        c = bend * math.sin(math.pi * t) + (t - 0.5) * r.uniform(-14, 14)
        hw = ln / 2 * math.sqrt(max(0.15, 1 - (2 * t - 1) ** 2)) * (1.0 if 0 < i < n - 1 else 0.7)
        rows.append((int(round(c - hw)), int(round(c - hw + max(3, hw * 0.5)))) if i == 0 else (int(round(c - hw)), int(round(c + hw))))
    return rows


def _caustic():
    r = __import__('random').Random(7013)
    out = []
    for k in range(24):
        out.append((r.randrange(512), k * 21 + r.randrange(0, 4), 0 if k % 2 == 0 else 2, ripple(100 + k)))
    return out


def lamp(x, y, win, rx=34, ry=24):
    """A pool centred on map pixel (x, y)."""
    return (x, y - ry, win, pool(rx, ry))


# extra brightness per map (added to every channel of SUN_R/G/B)
BRIGHT = {'MAP_ABBEY_SCRIPTORIUM': 4, 'MAP_ABBEY_NAVE': 4,
          # Ch5 night maps (palettes baked dark): light.asm @bpool adds NPOOL_R/G + this
          'MAP_FORT_GATE': 1, 'MAP_FORT_SEAGATE': 1, 'MAP_SHOALS': 1, 'MAP_KESTREL': 1,
          # the Veil Lantern's light beams (tools/maps/ch6_lantern.py): bright on pale marble
          'MAP_LANTERN_1': 6, 'MAP_LANTERN_2': 6, 'MAP_LANTERN_3': 6, 'MAP_LANTERN_4': 6,   # art r4: brighter, near-white
          'MAP_GATE_MERIDIAN_TOP': 2,
          # the Halvard's lit decks: daylight on dark planks
          'MAP_WRECK_1': 4, 'MAP_WRECK_GUN': 4}

CAUSTIC = _caustic()

# map: list of (x, y, window, rows); x = the top centre in map pixels
SHAFTS = {
    # The Halvard (p04 playtest: the painted dither shafts read as broken streaks and lit no floor). Real
    # light now: from the breach (cell 8,19) onto the sand drift, and from three gun ports (6, 16, 31 on
    # row 3) across the gun deck. Each lands as a rounded pool on the planks and lights whoever walks
    # through it. Window 0 entries sit 400 px apart so one window never holds two shafts on screen.
    'MAP_WRECK_1': [(136, 320, 0, beam_pool(12, 30, 70, 30, 28, 14))],
    'MAP_WRECK_GUN': [(104, 64, 0, beam_pool(10, 26, 72, 30, 26, 12)),
                      (264, 64, 2, beam_pool(10, 26, 72, 30, 26, 12)),
                      (504, 64, 0, beam_pool(10, 26, 72, 30, 26, 12))],
    # The Reading Room: two of the four lit north windows (x 192-208, 352-368)
    'MAP_ARCHIVE_2': [(200, 26, 0, beam(14, 34, 150, 70)),
                      (360, 26, 2, beam(14, 34, 150, 70))],
    # The Stacks: the two north windows (x 144-160, 336-352), into the aisles
    'MAP_ARCHIVE_1': [(152, 26, 0, beam(14, 36, 168, 80)),
                      (344, 26, 2, beam(14, 36, 168, 80))],
    # The Orrery Gallery: a skylight high above, two rays onto the orrery dais
    # The nave: one long slanting shaft from the west chapel's red window (3, 14) down-right across the
    # aisle to the floor in front of the west pews, in two pieces (rows are signed bytes from the entry x),
    # ending in a soft pool. Light comes from the upper left game-wide (STYLE_GUIDE.md), so every shaft
    # drifts right (style r1 S6; was from the east breach, drifting left)
    'MAP_ABBEY_NAVE': [(58, 240, 0, beam(30, 46, 152, 76, end=1)),
                       (134, 392, 2, beam(46, 66, 156, 70, end=34))],
    # The Scriptorium: daylight from the west lancet of the north wall (x 208-224), narrow at the glass,
    # soft where it lands, drifting right (style r1 S6)
    'MAP_ABBEY_SCRIPTORIUM': [(216, 74, 0, beam(12, 42, 136, 54, end=28))],
    # Brindle's chapel: morning light from the west stained window (arch at cell 4) across the pews to the
    # runner (early-art r2; r4: it started under the tiny slit at x 3 and read as having no window)
    'MAP_CHAPEL': [(72, 50, 0, beam(12, 34, 120, 50, end=26))],
    # the lighthouse: thin slit windows (4, 2) and (10, 2), narrow shafts falling right (early-art r2)
    # (the east shaft is short so its foot stays on the floor, off the east wall)
    'MAP_LH_BASE': [(72, 52, 0, beam(6, 20, 84, 32, end=22)), (168, 52, 2, beam(6, 16, 60, 18, end=18))],
    'MAP_LH_STAIR': [(72, 52, 0, beam(6, 20, 84, 32, end=22)), (168, 52, 2, beam(6, 16, 60, 18, end=18))],
    # Fort Corvane at night (tilesets with the night baked in): the braziers' pools
    'MAP_FORT_GATE': [lamp(200, 214, 0, 40, 28), lamp(440, 214, 2, 40, 28)],
    # the Shoals: the halfway shrine's lantern (44, 32) and a lamp left burning on the Kestrel's hull
    'MAP_SHOALS': [lamp(712, 522, 0, 44, 30), lamp(200, 292, 0, 30, 20)],
    'MAP_FORT_SEAGATE': [lamp(88, 118, 0, 38, 26), lamp(408, 118, 2, 38, 26)],
    # the Skerry isle: ember light on the dark ground (ch5-6 field art r1: the isle sat at saturation
    # 0.13, no ember key colour): the shrine lamp (npc 15,14) and the lit door under the tower
    'MAP_SKERRY_ISLE': [lamp(248, 236, 0, 40, 26), lamp(288, 200, 2, 30, 18)],
    # the Kestrel's cabin: the lamp somebody keeps lit (npc 5,5), a wide pool over the log and cot
    'MAP_KESTREL': [lamp(92, 118, 0, 70, 44)],
    # the Meridian's quarterdeck: the great lamp in its cage (towers r1, Ch7 art review) throws a warm pool
    # on the deck round the wheel and Corvane's place, so the Key Light has a lamp that is visibly lit
    'MAP_GATE_MERIDIAN_TOP': [lamp(232, 222, 0, 84, 46)],
    # the camp at the Gate's mouth (Ch7 art r2): the fire throws a warm pool on the landing
    'MAP_ARCHIVE_3': [(214, 0, 0, beam(26, 54, 214, 30, end=22)),
                      (268, 0, 2, beam(8, 18, 206, 0, end=16))],
}


def beam_maps():
    """Light-beam maps (Veil Lantern): {map: (flags, states)}, states[i] the
    entry list for state i (bit k of i = flags[k] set). tools/maps/ch6_lantern.py."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'maps'))
    try:
        import ch6_lantern
    except ImportError:
        return {}
    return ch6_lantern.beam_sets()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'shafts.inc')
    a = ['; generated by tools/art/shafts.py (included in field/light.asm after ShapeSets set 0)']
    shapes = []
    maps = []
    beams = []
    off = 32                                   # set 0 = the clouds

    def emit(entries, n, tag):
        for j in range(n):
            if j < len(entries):
                x, y, win, rows = entries[j]
                assert all(-127 <= v <= 127 for r in rows for v in r), tag
                lab = f'ShaftShape_{tag}_{j}'
                shapes.append((lab, rows))
                a.append(f' .dw {x}, {y}, {win}, {lab} & $FFFF')
            else:
                a.append(' .dw 0, 0, 0, 0')

    for k, (mp, entries) in enumerate(SHAFTS.items(), 1):
        assert len(entries) <= 4
        emit(entries, 4, str(k))
        maps.append((mp, off, BRIGHT.get(mp, 0)))
        off += 32
    for k, (mp, (flags, states)) in enumerate(beam_maps().items()):
        assert len(flags) <= 4 and len(states) == 1 << len(flags), mp
        n = max(1, max(len(e) for e in states))
        base = off
        for i, entries in enumerate(states):
            emit(entries, n, f'b{k}_{i}')
            off += n * 8
        maps.append((mp, base, BRIGHT.get(mp, 0)))
        fl = list(flags) + ['$FFFF'] * (4 - len(flags))
        beams.append(f' .dw {mp}, {base}, {n * 8}, ' + ', '.join(fl))
    # (Ch7 art r2) the Drowned Stair's caustic: many small ripples drifting with the clouds code, not
    # the cloud plates. Window 0 and window 2 alternate in 32-line bands of the 512 px field, so a window
    # never holds two ripples on one line (CloudBuild merges same-window spans on a line)
    a.append(f'CausticSet = {off}')
    a.append(f'CausticLen = {len(CAUSTIC) * 8}')
    emit(CAUSTIC, len(CAUSTIC), 'c')
    off += len(CAUSTIC) * 8
    assert off < 0x8000
    a.append('ShaftMaps:')
    for mp, o, br in maps:
        a.append(f' .dw {mp}, {o}, {br}')
    a.append(' .dw $FFFF')
    a.append('BeamMaps:                   ; map, state-0 offset, bytes per state, mirror flags (bit 0 first)')
    a += beams
    a.append(' .dw $FFFF')
    for lab, rows in shapes:
        a.append(f'{lab}:')
        a.append(f' .db {len(rows)}')
        flat = [v & 0xFF for r in rows for v in r]
        for i in range(0, len(flat), 16):
            a.append(' .db ' + ', '.join(str(v) for v in flat[i:i + 16]))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as f:
        f.write('\n'.join(a) + '\n')


if __name__ == '__main__':
    main()
