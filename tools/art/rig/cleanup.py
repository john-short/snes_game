"""Pixel cleanup after reduce.py: the passes that make a reduced render read
as drawn pixels, then the hand edits.

Frames are lists of rows of palette indices (0 = transparent).

    f = orphans(f, protect={INK, EYE})     single stray pixels take the neighbours' colour
    f = outline(f, ink=1, ramps=[...])     selective outline
    f = jaggies(f, ink=1)                  drop doubled corner pixels from the outline
    stamp(f, (x, y), PATTERN, palette={'o': 1, 'e': 13})
    f = apply_edits(f, edits.get('osk 3'))

Hand edits live in text files (see edits.py) and always run last, so a
hand-placed pixel is never undone by an automatic pass.
"""


def copy(f):
    return [row[:] for row in f]


def get(f, x, y):
    if 0 <= y < len(f) and 0 <= x < len(f[0]):
        return f[y][x]
    return 0


def orphans(f, protect=(), min_same=1):
    """A pixel with fewer than min_same 4-neighbours of its own colour and a
    clear majority colour among its 8 neighbours takes that colour. Pixels in
    protect (eyes, ink details, glints) are left alone."""
    out = copy(f)
    for y in range(len(f)):
        for x in range(len(f[0])):
            c = f[y][x]
            if c in protect:
                continue
            n4 = [get(f, x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if sum(1 for v in n4 if v == c) >= min_same:
                continue
            n8 = n4 + [get(f, x + dx, y + dy) for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
            if c == 0:
                cnt = {}
                for v in n4:
                    cnt[v] = cnt.get(v, 0) + 1
                v, k = max(cnt.items(), key=lambda kv: kv[1])
                if v and k == 4:            # a hole inside a shape
                    out[y][x] = v
                continue
            cnt = {}
            for v in n8:
                cnt[v] = cnt.get(v, 0) + 1
            v, k = max(cnt.items(), key=lambda kv: kv[1])
            if k >= 5 and v != 0:
                out[y][x] = v
            elif k >= 6 and v == 0:
                out[y][x] = 0
    return out


def outline(f, ink=1, ramps=(), lit_dark=True, skip=()):
    """Ink on every empty pixel next to the figure (4-neighbour), then on the
    lit side (the edge open to the upper left) swap the ink for the darkest
    tone of the material it wraps: the style guide's selective outline. skip:
    slots that never take a selective edge (skin uses its mid tone instead,
    see `lit_edge`)."""
    h, w = len(f), len(f[0])
    out = copy(f)
    for y in range(h):
        for x in range(w):
            if f[y][x]:
                continue
            if any(get(f, x + dx, y + dy) not in (0,) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = ink
    if not lit_dark:
        return out
    dark = {}
    for r in ramps:
        for c in r:
            dark[c] = r[0]
    src = copy(out)
    for y in range(h):
        for x in range(w):
            if src[y][x] != ink or f[y][x] == ink:
                continue
            if not (get(src, x - 1, y) == 0 or get(src, x, y - 1) == 0):
                continue
            inner = [get(f, x + 1, y), get(f, x, y + 1)]
            inner = [v for v in inner if v and v != ink]
            if inner and inner[0] in dark and inner[0] not in skip and get(f, x + 1, y + 1) != 0:
                out[y][x] = dark[inner[0]]
    return out


def lit_edge(f, slot, to):
    """Recolour `slot` pixels on the figure's upper-left edge to `to` (skin:
    the darkest tone there reads as a beard, battle-party review r1)."""
    out = copy(f)
    for y in range(len(f)):
        for x in range(len(f[0])):
            if f[y][x] == slot and (get(f, x - 1, y) in (0,) or get(f, x, y - 1) in (0,)):
                out[y][x] = to
    return out


def jaggies(f, ink=1):
    """Remove the inner pixel of an outline 'L' (three ink pixels in a 2x2
    corner where one diagonal step would do), when the pixel it frees is
    empty on the outside."""
    out = copy(f)
    h, w = len(f), len(f[0])
    for y in range(h):
        for x in range(w):
            if f[y][x] != ink:
                continue
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                a, b, d = get(f, x + dx, y), get(f, x, y + dy), get(f, x + dx, y + dy)
                if a == ink and b == ink and d not in (0, ink) and get(f, x - dx, y - dy) == 0 \
                        and get(f, x - dx, y) == 0 and get(f, x, y - dy) == 0:
                    out[y][x] = 0
                    break
    return out


def stamp(f, at, rows, palette, anchor=(0, 0)):
    """Paste a small pattern. rows: strings; palette maps a char to a slot;
    '.' (or any char not in palette) leaves the pixel. anchor: the pattern
    cell that lands on `at` (rounded)."""
    ax, ay = int(round(at[0])) - anchor[0], int(round(at[1])) - anchor[1]
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in palette:
                x, y = ax + i, ay + j
                if 0 <= y < len(f) and 0 <= x < len(f[0]):
                    f[y][x] = palette[ch]
    return f


def put(f, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= y < len(f) and 0 <= x < len(f[0]):
        f[y][x] = c


def apply_edits(f, ops):
    """ops from edits.load(): [(x, y, slot)], applied in order."""
    if not ops:
        return f
    out = copy(f)
    for x, y, c in ops:
        if 0 <= y < len(out) and 0 <= x < len(out[0]):
            out[y][x] = c
    return out
