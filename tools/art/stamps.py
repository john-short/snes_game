"""Terrain stamps: organic shapes painted whole at pixel level (ponds,
plateaus with cliffs, sandbars) and sliced into metatiles with
Tileset.add_picture. The shapes ignore the 16-px grid; only the cell
attributes (solid/water/walkable) are per cell. Textures are sampled at the
picture's pixel position modulo 16, so interior and exterior tiles dedupe
with the plain terrain tiles and only the boundary costs new tiles.

Maps place a stamp with mapkit.pic(); the stamp's cells then replace the
auto-tiled terrain there. See docs/PIPELINES.md (terrain stamps)."""

import math

from pixel import Canvas, value_noise, BAYER4


def at(tex, x, y):
    """Texture pixel at picture position (x, y): textures tile with their own
    size (16 or 32 px), so a stamp placed on matching cell parity is seamless."""
    return tex.px[y % tex.h][x % tex.w]


def bayer(x, y):
    return (BAYER4[y % 4][x % 4] + 0.5) / 16.0


def blob_mask(w, h, lobes, seed=0, amp=0.35, scale=10):
    """Pixel mask (w x h) of a union of ellipses (cx, cy, rx, ry in pixels)
    whose outline is pushed in and out by smooth noise."""
    n = value_noise(w, h, scale, seed, wrap=False)
    n2 = value_noise(w, h, max(2, scale // 3), seed + 1, wrap=False)
    m = []
    for y in range(h):
        row = []
        for x in range(w):
            f = min(((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 for cx, cy, rx, ry in lobes)
            row.append(f + amp * (n[y][x] - 0.5) + amp * 0.35 * (n2[y][x] - 0.5) < 1.0)
        m.append(row)
    return m


def signed_dist(mask, cap=12):
    """Signed distance in pixels to the mask boundary: > 0 inside, < 0 outside
    (|d| capped at `cap`). Brute force over boundary pixels; fine for stamps."""
    h, w = len(mask), len(mask[0])
    edge_in, edge_out = [], []
    for y in range(h):
        for x in range(w):
            v = mask[y][x]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and mask[yy][xx] != v:
                    (edge_in if v else edge_out).append((x, y))
                    break
    d = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            pts = edge_out if mask[y][x] else edge_in
            best = cap * cap
            for (px, py) in pts:
                dd = (px - x) ** 2 + (py - y) ** 2
                if dd < best:
                    best = dd
            v = min(cap, math.sqrt(best) + 0.5)
            d[y][x] = v if mask[y][x] else -v
    return d


def cell_attrs(mask, cw, ch, solid_char, open_char, frac=0.4):
    """Per-cell attribute rows: solid_char where at least `frac` of the cell is
    inside the mask, else open_char."""
    rows = []
    for cy in range(ch):
        r = ''
        for cx in range(cw):
            n = sum(mask[y][x] for y in range(cy * 16, cy * 16 + 16) for x in range(cx * 16, cx * 16 + 16))
            r += solid_char if n >= frac * 256 else open_char
        rows.append(r)
    return rows


def water_stamp(cw, ch, lobes, seed, inner, outer, rim, edge, edge2, shallow, sparkle=(), rim_w=3.5,
                shallow_w=4.0, amp=0.4):
    """A pond cw x ch cells. lobes in cell units (cx, cy, rx, ry). inner/outer/
    rim: 16x16 textures (water, ground, wet ground band); edge/edge2: rim
    colours at the waterline; shallow: colour of the light band inside it
    (`sparkle` colours are sprinkled through the band). Returns (canvas, mask)."""
    w, h = cw * 16, ch * 16
    mask = blob_mask(w, h, [(a * 16, b * 16, c * 16, e * 16) for a, b, c, e in lobes], seed, amp)
    d = signed_dist(mask)
    cv = Canvas(w, h)
    for y in range(h):
        for x in range(w):
            v = d[y][x]
            tx, ty = x % 16, y % 16
            if v < 0:
                col = at(rim, x, y) if (v > -rim_w + 1 or (v > -rim_w and bayer(x, y) < rim_w + v)) \
                    else at(outer, x, y)
            elif v < 1:
                col = edge
            elif v < 2:
                col = edge2
            elif v < 2 + shallow_w and bayer(x, y) < (2 + shallow_w - v) / shallow_w:
                col = shallow
                if sparkle and (x * 7 + y * 13 + seed) % 23 == 0:
                    col = sparkle[(x + y) % len(sparkle)]
            else:
                col = at(inner, x, y)
            cv.px[y][x] = col
    return cv, mask


def plateau_stamp(cw, ch, lobes, seed, top, ground, ground_alt, out, lip, lip_hi, rock, shadow_of,
                  face_h=(22, 36), tuft=None, amp=0.45, foot_cols=None):
    """A rock plateau seen from the south: a scrub top (blob of `lobes`, cell
    units) whose south-facing outline drops as a cliff face of varying height
    (face_h px range, by column noise) onto the ground.
    top/ground: 16x16 textures; ground_alt: the same ground in the plateau's
    palette for tiles that mix ground and rock (the exterior tiles use `ground`
    so they dedupe with the plain mud). out: outline colour; lip/lip_hi: the top's
    edge colours; rock: 5 stone colours dark..light; shadow_of: dict colour ->
    darker colour (contact shadow on the ground below the foot); tuft: colour
    of the scrub hanging over the lip; foot_cols: (algae, barnacle) colours
    for the old tide line near the foot.
    Returns (canvas, attrs): attrs '#' for cells that are mostly rock."""
    w, h = cw * 16, ch * 16
    tmask = blob_mask(w, h, [(a * 16, b * 16, c * 16, e * 16) for a, b, c, e in lobes], seed, amp)
    hn = value_noise(w, 1, 9, seed + 3, wrap=False)[0]
    hn2 = value_noise(w, 1, 3, seed + 4, wrap=False)[0]
    fh = [int(face_h[0] + (face_h[1] - face_h[0]) * (0.75 * hn[x] + 0.25 * hn2[x])) for x in range(w)]
    # face: below a top pixel whose southern neighbour is not top, down fh[x]
    face = [[0] * w for _ in range(h)]     # 0 none, else depth into the face (1..)
    for x in range(w):
        y = 0
        while y < h:
            if tmask[y][x] and (y + 1 >= h or not tmask[y + 1][x]):
                for k in range(1, fh[x] + 1):
                    yy = y + k
                    if yy >= h or tmask[yy][x]:
                        break
                    if face[yy][x] == 0 or face[yy][x] > k:
                        face[yy][x] = k
            y += 1
    # taper the ends: near the left/right end of a face span the cliff is
    # shorter (the side slopes in toward the foot and crumbles), so islets
    # don't read as drums with vertical sides
    has = [any(face[y][x] for y in range(h)) for x in range(w)]
    en = value_noise(w, 1, 2, seed + 6, wrap=False)[0]
    for x in range(w):
        if not has[x]:
            continue
        dl = next((k for k in range(1, w) if x - k < 0 or not has[x - k]), w)
        dr = next((k for k in range(1, w) if x + k >= w or not has[x + k]), w)
        dist = min(dl, dr)
        if dist < 22:
            keep = fh[x] * (0.12 + 0.88 * (dist / 22.0) ** 0.8) + (en[x] - 0.5) * 5
            for y in range(h):
                if face[y][x] > keep:
                    face[y][x] = 0
            fh[x] = max(3, int(keep))
    rn = value_noise(w, h, 5, seed + 5, wrap=False)
    cv = Canvas(w, h)
    solid = [[tmask[y][x] or face[y][x] > 0 for x in range(w)] for y in range(h)]
    td = signed_dist(tmask, cap=4)
    for y in range(h):
        for x in range(w):
            tx, ty = x % 16, y % 16
            if tmask[y][x]:
                v = td[y][x]
                cv.px[y][x] = out if v < 1 else lip if v < 2 else (lip_hi if v < 3 and bayer(x, y) < 0.5
                                                                    else at(top, x, y))
            elif face[y][x]:
                k = face[y][x]
                f = fh[x]
                t = 1.0 - k / (f + 8) + (rn[y][x] - 0.5) * 0.45
                i = 4 if t > 0.85 else 3 if t > 0.66 else 2 if t > 0.45 else 1 if t > 0.28 else 0
                if (k + int(rn[y][x] * 6) + x // 6) % 7 == 0:      # bedding planes
                    i = max(0, i - 1)
                # sides: rock next to open ground on the left is lit, on the right shaded
                if x > 0 and not solid[y][x - 1]:
                    i = min(4, i + 1)
                if x < w - 1 and not solid[y][x + 1]:
                    i = max(0, i - 2)
                col = rock[i]
                if foot_cols and f - 9 <= k <= f - 7 + int(2 * math.sin(x * 0.4 + seed)):
                    col = foot_cols[0] if k == f - 9 or (x + k) % 3 else rock[0]
                elif foot_cols and f - 6 <= k <= f - 4 and (x * 5 + k * 3 + seed) % 7 == 0:
                    col = foot_cols[1]
                if k >= f - 1:
                    col = rock[0] if k == f - 1 else out                # the foot
                cv.px[y][x] = col
            else:
                cv.px[y][x] = at(ground_alt, x, y)
    # outline the rock against the ground (sides) and drop the lip shadow
    for y in range(h):
        for x in range(w):
            if solid[y][x] and not tmask[y][x]:
                if any(0 <= x + dx < w and not solid[y][x + dx] for dx in (-1, 1)):
                    cv.px[y][x] = out
                if y > 0 and tmask[y - 1][x]:
                    cv.px[y][x] = rock[0]
                    if tuft is not None and (x * 7 + seed) % 5 < 2:      # scrub hanging over
                        cv.px[y][x] = tuft
                        if y + 1 < h and face[y + 1][x] and (x * 3 + seed) % 4 == 0:
                            cv.px[y + 1][x] = tuft
    # contact shadow on the ground under the foot (and to the right of faces)
    for y in range(h):
        for x in range(w):
            if solid[y][x]:
                continue
            near = any(0 <= y - k < h and face[y - k][x] for k in (1, 2, 3)) or \
                any(0 <= x - k < w and face[y][x - k] for k in (1, 2))
            if near and bayer(x, y) < 0.8:
                cv.px[y][x] = shadow_of.get(cv.px[y][x], cv.px[y][x])
    # fallen blocks at the foot of the ends
    import random as _r
    rr = _r.Random(seed)
    ends = [x for x in range(1, w - 1) if has[x] and (not has[x - 1] or not has[x + 1])]
    for x0 in ends:
        foot = max((y for y in range(h) if face[y][x0]), default=None)
        if foot is None:
            continue
        for _ in range(2):
            bx = x0 + rr.randint(-6, 6)
            by = foot + rr.randint(1, 4)
            rad = rr.choice((1.6, 2.2, 2.8))
            for y in range(int(by - rad) - 1, int(by + rad) + 2):
                for x in range(int(bx - rad) - 1, int(bx + rad) + 2):
                    if 0 <= x < w and 0 <= y < h and not solid[y][x]:
                        dd = ((x - bx) / rad) ** 2 + ((y - by) / (rad * 0.8)) ** 2
                        if dd < 0.6:
                            cv.px[y][x] = rock[3] if (x - bx) + (y - by) < 0 else rock[2]
                        elif dd < 1.0:
                            cv.px[y][x] = out
    # tiles with no rock at all use the plain ground (they dedupe with it)
    for ty0 in range(0, h, 8):
        for tx0 in range(0, w, 8):
            if not any(solid[y][x] for y in range(ty0, ty0 + 8) for x in range(tx0, tx0 + 8)):
                shaded = any(cv.px[y][x] != at(ground_alt, x, y)
                             for y in range(ty0, ty0 + 8) for x in range(tx0, tx0 + 8))
                if not shaded:
                    for y in range(ty0, ty0 + 8):
                        for x in range(tx0, tx0 + 8):
                            cv.px[y][x] = at(ground, x, y)
    attrs = cell_attrs(solid, cw, ch, '#', 'e')
    return cv, attrs


def patch_stamp(cw, ch, lobes, seed, inner, outer, soft=4.0, edge=None, amp=0.5, halo=None, halo_w=0):
    """A soft-edged patch of one ground on another (wet sand, a salt crust):
    the boundary is dithered over `soft` pixels; `edge` is an optional colour
    on the patch's outermost pixels. halo: optional texture laid in a band
    halo_w px wide outside the patch, fading out (a bleached ring round a salt
    pan). Returns (canvas, mask)."""
    w, h = cw * 16, ch * 16
    mask = blob_mask(w, h, [(a * 16, b * 16, c * 16, e * 16) for a, b, c, e in lobes], seed, amp)
    d = signed_dist(mask, cap=max(int(soft) + 3, halo_w + 1))
    cv = Canvas(w, h)
    for y in range(h):
        for x in range(w):
            v = d[y][x]
            tx, ty = x % 16, y % 16
            if v < 0 or (v < soft and bayer(x, y) > v / soft):
                fade = (v + halo_w) / halo_w if halo is not None and v < 0 else 0
                cv.px[y][x] = at(halo, x, y) if fade > 0 and bayer(x, y) < 2 * fade else at(outer, x, y)
            elif edge is not None and v < soft + 1:
                cv.px[y][x] = edge
            else:
                cv.px[y][x] = at(inner, x, y)
    return cv, mask
