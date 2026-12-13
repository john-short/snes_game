#!/usr/bin/env python3
"""Battle backdrop kit: paint in true colour, convert to SNES BG2 data.

A backdrop is a 256x224 `Scene`:
- `rgb` (float, 0-255) and `op` (opaque mask). Pixels left transparent show
  CGRAM colour 0, which an HDMA channel rewrites per scan line from the scene's
  `sky` gradient (stops of (line, colour)). That gives a smooth sky (or sea, or
  void) gradient that costs no palette entries and no tiles.
- `dith` (0-1 per pixel): ordered-dither strength used when the picture is
  reduced to its palettes. Use it on haze and soft gradients, not on outlines.
- Per-line parallax: `depth[y]` (signed px of camera sway at full swing),
  `drift[y]` (class 0-3; `drifts` gives each class a speed in 1/16 px a frame)
  and `wob[y]` (wobble amplitude 0-3 px) with `wobf[y]` (phase step per line).
  Everything a band holds must sit inside its lines, because each band slides
  on its own.

`convert()` reduces the scene to 3 sub-palettes of 15 colours (BG palettes
5-7, chosen per 8x8 tile by k-means), dedups tiles with flips, and if the
picture needs more than the tile budget, merges the most similar tiles until it
fits. Every picture is horizontally periodic (x wraps at 256), so parallax can
slide it. Paint with the wrap helpers (`X` is 0..255, shapes are drawn at x,
x-256 and x+256).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402

W, H = 256, 224
TW, TH = W // 8, H // 8
BUDGET = 639                 # BG tiles 1-639; enemies start at 640 (BT_ENEMY_TILE0)
STAGE = 160                  # lines 0-159 are the visible stage: the command and
                             # status windows cover 160-223 (finish() fills them cheaply)
STILL = 100                  # battlers stand from about here down: no sway, drift or
                             # wobble on these lines, so the floor stays locked to the sprites
MISFIT = 30                  # a tile whose mean colour moves more than this (RGB sum)
                             # in conversion is a tile-palette misfit
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32.0
Y, X = np.mgrid[0:H, 0:W].astype(float)


def hexc(h):
    if not isinstance(h, str):
        return np.array(h, float)
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def ramp(t, cols):
    """Colours along a list of hex stops, t (array) in 0..1 -> (...,3)."""
    cs = np.array([hexc(c) for c in cols])
    t = np.clip(np.asarray(t, float), 0, 1) * (len(cs) - 1)
    i = np.minimum(t.astype(int), len(cs) - 2)
    f = (t - i)[..., None]
    return cs[i] * (1 - f) + cs[i + 1] * f


def mix(a, b, t):
    t = np.asarray(t, float)
    if t.ndim:
        t = t[..., None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- noise
def wave(x, seed, terms=((1, 1.0), (2, 0.5), (3, 0.33), (5, 0.2), (8, 0.12))):
    """Periodic 1D noise in about -1..1: sines with whole cycles per 256 px."""
    r = np.random.default_rng(seed)
    v = np.zeros_like(np.asarray(x, float))
    tot = 0
    for k, a in terms:
        v = v + a * np.sin(2 * np.pi * k * np.asarray(x, float) / W + r.uniform(0, 2 * np.pi))
        tot += a
    return v / tot


def ridge(x, seed, scale=1.0, sharp=0.0, terms=None):
    """Mountain-like periodic profile in 0..1 (sharp > 0 makes crests pointed)."""
    t = terms or ((1, 1.0), (2, 0.6), (3, 0.4), (5, 0.25), (7, 0.18), (11, 0.1), (17, 0.06))
    v = wave(x, seed, t) * 0.5 + 0.5
    if sharp:
        v = (1 - sharp) * v + sharp * (1 - np.abs(wave(x, seed + 99, t)))
    return v * scale


def vnoise(cell, seed, octaves=3, wrapx=True, persist=0.5, shape=(H, W)):
    """2D value noise in 0..1, periodic in x. cell = size or (cell_x, cell_y);
    cell_x must divide 256."""
    r = np.random.default_rng(seed)
    out = np.zeros(shape)
    cx, cy = (cell, cell) if np.isscalar(cell) else cell
    cx, cy = float(cx), float(cy)
    amp, tot = 1.0, 0.0
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    for _ in range(octaves):
        gw = max(1, int(round(w / cx)))
        gh = int(h / cy) + 2
        g = r.random((gh + 1, gw))
        fx, fy = xx / (w / gw), yy / cy
        x0, y0 = fx.astype(int), fy.astype(int)
        tx, ty = smooth(fx - x0), smooth(fy - y0)
        x1 = (x0 + 1) % gw
        x0 = x0 % gw
        a = g[y0, x0] * (1 - tx) + g[y0, x1] * tx
        b = g[y0 + 1, x0] * (1 - tx) + g[y0 + 1, x1] * tx
        out += amp * (a * (1 - ty) + b * ty)
        tot += amp
        amp *= persist
        cx /= 2
        cy /= 2
        if cx < 1 or cy < 1:
            break
    return out / tot


def wrapdx(x, cx):
    """Signed horizontal distance from cx with wrap at 256."""
    return (np.asarray(x, float) - cx + W / 2) % W - W / 2


# ---------------------------------------------------------------- scene
class Scene:
    def __init__(self, name):
        self.name = name
        self.rgb = np.zeros((H, W, 3))
        self.op = np.zeros((H, W), bool)
        self.dith = np.zeros((H, W))
        self.sky = [(0, '#000000'), (H - 1, '#000000')]
        self.depth = np.zeros(H, int)
        self.drift = np.zeros(H, int)
        self.wob = np.zeros(H, int)
        self.wobf = np.zeros(H, int)
        self.drifts = [0, 0, 0, 0]
        self.hint = np.full((H, W), -1)      # optional palette hint per pixel (0-2)
        self.floor = STILL                   # first floor line (calm() works from here to STAGE)
        self.outdoor = False                 # interiors never sway (see finish())
        self.calm_k = 0.55                   # floor detail kept by finish() (1 = untouched)
        self.sky_rows = None                 # per-line colour 0 (set by finish())

    def put(self, mask, col, dith=None, hint=None):
        """Paint col (hex, rgb or (H,W,3) array) where mask is true."""
        mask = np.asarray(mask, bool)
        c = col if isinstance(col, np.ndarray) and col.ndim == 3 else np.broadcast_to(hexc(col), (H, W, 3))
        self.rgb[mask] = c[mask]
        self.op[mask] = True
        if dith is not None:
            self.dith[mask] = dith if np.isscalar(dith) else np.asarray(dith)[mask]
        if hint is not None:
            self.hint[mask] = hint

    def clear(self, mask):
        mask = np.asarray(mask, bool)
        self.op[mask] = False

    def shade(self, mask, k):
        """Multiply (k<1 darkens) or, with a colour, blend toward it."""
        mask = np.asarray(mask, bool) & self.op
        if isinstance(k, tuple):
            col, a = k
            self.rgb[mask] = mix(self.rgb[mask], hexc(col), a if np.isscalar(a) else np.asarray(a)[mask])
        else:
            kk = k if np.isscalar(k) else np.asarray(k)[mask][:, None]
            self.rgb[mask] = self.rgb[mask] * kk

    def band(self, y0, y1, depth=0, drift=0, wob=0, wobf=0):
        y0, y1 = max(0, y0), min(H, y1)
        self.depth[y0:y1] = depth
        self.drift[y0:y1] = drift
        self.wob[y0:y1] = wob
        self.wobf[y0:y1] = wobf

    def ramp_band(self, y0, y1, d0, d1):
        """Perspective floor: depth runs from d0 at y0 to d1 at y1."""
        for y in range(y0, y1):
            self.depth[y] = int(round(d0 + (d1 - d0) * (y - y0) / max(1, y1 - y0 - 1)))

    def sky_lines(self):
        if self.sky_rows is not None:
            return self.sky_rows
        cols = []
        for y in range(H):
            for (y0, c0), (y1, c1) in zip(self.sky, self.sky[1:]):
                if y0 <= y <= y1:
                    t = (y - y0) / max(1, y1 - y0)
                    cols.append(mix(hexc(c0), hexc(c1), t))
                    break
            else:
                cols.append(hexc(self.sky[-1][1]))
        return np.array(cols)


# ---------------------------------------------------------------- staging
def stage_light(s, a=0.3, col='#d8d0b8', party=True, enemies=True):
    """A soft pool of light on the floor where the battlers stand, so dark
    scenes don't swallow their silhouettes: party around x 200, y 140 and the
    enemy line around x 88, y 144 (tools/data/datac.layout)."""
    for on, cx, cy, rx, ry in ((party, 202, 142, 44, 20), (enemies, 88, 144, 80, 18)):
        if not on:
            continue
        d = ell_d(cx, cy, rx, ry)
        s.shade((d < 1) & (Y >= s.floor), (col, a * smooth(1 - d) ** 0.7))


def calm(s, k=None, y0=None):
    """Halve (k) the value spread of the floor under the battlers: every pixel
    from the floor line to STAGE moves toward a blurred copy of the floor, and
    loses its dither. Big shapes stay, busy speckle and mortar contrast go."""
    k = s.calm_k if k is None else k
    y0 = max(s.floor, 0) if y0 is None else y0
    if k >= 1:
        return
    rows = slice(y0, STAGE)
    m = s.op[rows]
    rgb = s.rgb[rows]
    wts = m.astype(float)
    num = np.stack([blur(rgb[..., c] * wts, 3) for c in range(3)], -1)
    den = blur(wts, 3)[..., None]
    b = np.where(den > 1e-3, num / np.maximum(den, 1e-3), rgb)
    out = b + (rgb - b) * k
    s.rgb[rows] = np.where(m[..., None], out, rgb)
    s.dith[rows] = np.where(m, 0, s.dith[rows])


def finish(s):
    """Stage rules every painted backdrop gets after painting (backdrops.scene):
    - calm() the floor under the battlers;
    - lines STILL and below never sway, drift or wobble, and interiors don't
      sway at all (the old 1 px sway read as a twitch);
    - lines STAGE-223, hidden behind the battle windows, become row 19 (lines
      152-159) mirrored up and down: seamless, and no new tiles."""
    calm(s)
    s.depth[STILL:] = 0
    s.drift[STILL:] = 0
    s.wob[STILL:] = 0
    if not s.outdoor:
        s.depth[:] = 0
    else:                            # outdoor far layers: at least 4 px, so a step reads as motion
        d = s.depth[:STILL]
        s.depth[:STILL] = np.where(d != 0, np.sign(d) * np.maximum(4, np.round(np.abs(d) * 4 / 3)), 0)
    sky = s.sky_lines().copy()
    for y in range(STAGE, H):
        k = (y - STAGE) % 16
        src = STAGE - 1 - k if k < 8 else STAGE - 16 + k
        s.rgb[y], s.op[y], s.dith[y], s.hint[y] = s.rgb[src], s.op[src], s.dith[src], s.hint[src]
        sky[y] = sky[src]
        s.depth[y], s.drift[y], s.wob[y], s.wobf[y] = 0, 0, 0, 0
    s.sky_rows = sky
    return s


# ---------------------------------------------------------------- shapes
def poly_mask(pts, wrap=True):
    """Filled polygon (list of (x, y)) as a mask, drawn with x wrap."""
    from PIL import Image, ImageDraw
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    offs = (-W, 0, W) if wrap else (0,)
    for o in offs:
        d.polygon([(x + o, y) for x, y in pts], fill=255)
    return np.array(im) > 0


def line_mask(pts, width=1, wrap=True):
    from PIL import Image, ImageDraw
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for o in ((-W, 0, W) if wrap else (0,)):
        d.line([(x + o, y) for x, y in pts], fill=255, width=width)
    return np.array(im) > 0


def ellipse(cx, cy, rx, ry):
    return (wrapdx(X, cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1


def ell_d(cx, cy, rx, ry):
    """Normalised elliptical distance (1 at the rim)."""
    return np.sqrt((wrapdx(X, cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)


# ---------------------------------------------------------------- conversion
def _snap(c):
    return (np.clip(np.round(np.asarray(c) / 255 * 31), 0, 31) * 255 / 31)


def _kmeans(px, wts, k, init, iters=12):
    c = init.copy()
    for _ in range(iters):
        d = ((px[:, None, :] - c[None]) ** 2).sum(-1)
        a = d.argmin(1)
        for j in range(len(c)):
            m = a == j
            if m.any():
                c[j] = (px[m] * wts[m, None]).sum(0) / wts[m].sum()
    return c


def _palette(px, k=15, pw=None):
    """15 colours for a set of pixels (weighted unique colours, k-means++ init).
    pw: optional weight per pixel (misfit tiles get more say)."""
    if len(px) == 0:
        return np.zeros((k, 3))
    u, inv = np.unique(_snap(px).astype(int), axis=0, return_inverse=True)
    inv = inv.ravel()
    u = u.astype(float)
    w = np.bincount(inv, weights=None if pw is None else pw, minlength=len(u)).astype(float)
    if len(u) <= k:
        out = np.zeros((k, 3))
        out[:len(u)] = u
        out[len(u):] = u[0]
        return out
    # deterministic farthest-point init weighted by population
    c = [u[w.argmax()]]
    for _ in range(k - 1):
        d = np.min([((u - cc) ** 2).sum(1) for cc in c], axis=0)
        c.append(u[(d * np.sqrt(w)).argmax()])
    return _kmeans(u, w, k, np.array(c))


def _tile_err(tpx, top, pal):
    """Squared error of every tile against a palette: tpx (N,64,3), top (N,64)."""
    d = ((tpx[:, :, None, :] - pal[None, None]) ** 2).sum(-1).min(-1)
    return (d * top).sum(1)


def convert(s, budget=BUDGET, npal=3, verbose=False):
    """Scene -> dict(tiles bytes, map words (32x28), palette bytes (3x16 colours),
    preview image, tile count)."""
    rgb, op = s.rgb, s.op.copy()
    tiles = rgb.reshape(TH, 8, TW, 8, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 64, 3)
    tops = op.reshape(TH, 8, TW, 8).transpose(0, 2, 1, 3).reshape(-1, 64).astype(float)
    hint = s.hint.reshape(TH, 8, TW, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    used = tops.sum(1) > 0
    N = len(tiles)
    means = np.array([(tiles[i][tops[i] > 0].mean(0) if used[i] else np.zeros(3)) for i in range(N)])
    inits = []
    if (hint >= 0).any():
        g0 = np.zeros(N, int)
        for i in range(N):
            h = hint[i][hint[i] >= 0]
            g0[i] = np.bincount(h, minlength=npal).argmax() if len(h) else -1
        miss = g0 < 0
        if miss.any():
            cents = np.array([means[(g0 == g) & used].mean(0) if ((g0 == g) & used).any() else np.zeros(3)
                              for g in range(npal)])
            g0[miss] = ((means[miss][:, None] - cents[None]) ** 2).sum(-1).argmin(1)
        inits.append(g0)
    lum = means @ np.array([0.3, 0.5, 0.2])
    g1 = np.zeros(N, int)
    idx = np.where(used)[0][np.argsort(lum[used])]
    for g in range(npal):
        g1[idx[g * len(idx) // npal:(g + 1) * len(idx) // npal]] = g
    inits.append(g1)
    # k-means on tile mean colour (chroma weighted), a few seeds
    for seed in range(3):
        rr = np.random.default_rng(seed)
        um = means[used]
        c = um[rr.choice(len(um), npal, replace=False)]
        for _ in range(10):
            a_ = ((um[:, None] - c[None]) ** 2).sum(-1).argmin(1)
            c = np.array([um[a_ == g].mean(0) if (a_ == g).any() else c[g] for g in range(npal)])
        g2 = np.zeros(N, int)
        g2[used] = a_
        inits.append(g2)

    def solve(grp, tw=None):
        pals = [None] * npal
        tw = np.ones(N) if tw is None else tw
        for it in range(10):
            for g in range(npal):
                m = (grp == g) & used
                px = tiles[m][tops[m] > 0] if m.any() else np.zeros((0, 3))
                pw = np.repeat(tw[m], 64)[tops[m].ravel() > 0] if m.any() else None
                pals[g] = _palette(px, pw=pw) if len(px) else (pals[g] if pals[g] is not None else np.zeros((15, 3)))
            errs = np.stack([_tile_err(tiles, tops, pals[g]) for g in range(npal)], 1)
            new = errs.argmin(1)
            if (new == grp).all() and it:
                break
            grp = new
        return errs.min(1).sum(), grp, pals
    best = min((solve(g) for g in inits), key=lambda r: r[0])
    _, grp, pals = best

    def shifts(grp, pals):
        """Mean colour shift (RGB sum) of every tile against its palette."""
        out = np.zeros(N)
        for i in np.where(used)[0]:
            pal = _snap(pals[grp[i]])
            o = tops[i] > 0
            q = pal[((tiles[i][o][:, None] - pal[None]) ** 2).sum(-1).argmin(1)]
            out[i] = np.abs(tiles[i][o].mean(0) - q.mean(0)).sum()
        return out
    # misfit refinement: tiles whose colour the palettes lack get more weight
    tw = np.ones(N)
    sh = shifts(grp, pals)
    for _ in range(4):
        bad = sh > MISFIT
        if not bad.any():
            break
        tw[bad] *= 8
        e2, g2, p2 = solve(grp.copy(), tw)
        sh2 = shifts(g2, p2)
        if (sh2 > MISFIT).sum() >= bad.sum():
            break
        grp, pals, sh = g2, p2, sh2
    misfits = [(int(i) // TW, int(i) % TW, float(sh[i])) for i in np.where(sh > MISFIT)[0] if i // TW < STAGE // 8]
    pals = [_snap(p) for p in pals]
    # map pixels with ordered dithering
    bay = np.tile(BAYER4, (H // 4, W // 4)) - 0.5
    bay_t = bay.reshape(TH, 8, TW, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    dt = s.dith.reshape(TH, 8, TW, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    idxs = np.zeros((N, 64), int)
    qrgb = np.zeros((N, 64, 3))
    for i in range(N):
        if not used[i]:
            continue
        pal = pals[grp[i]]
        p = tiles[i] + (bay_t[i] * dt[i] * 40)[:, None]
        d = ((p[:, None, :] - pal[None]) ** 2).sum(-1)
        j = d.argmin(1)
        idxs[i] = np.where(tops[i] > 0, j + 1, 0)
        qrgb[i] = pal[j]
    # dedup (with flips)
    def key(a):
        return a.tobytes()
    uniq = {}
    reps = []           # (indices, group, count, rgb, alpha)
    ent = [None] * N
    for i in range(N):
        if not used[i] or not idxs[i].any():
            ent[i] = (0, 0, 0)
            continue
        a = idxs[i].reshape(8, 8)
        found = None
        for fl, v in ((0, a), (1, a[:, ::-1]), (2, a[::-1]), (3, a[::-1, ::-1])):
            k = (grp[i], key(v))
            if k in uniq:
                found = (uniq[k], fl)
                break
        if found is None:
            uniq[(grp[i], key(a))] = len(reps)
            reps.append([a.copy(), grp[i], 0, qrgb[i].reshape(8, 8, 3), a > 0])
            found = (len(reps) - 1, 0)
        reps[found[0]][2] += 1
        ent[i] = (found[0] + 1, found[1], grp[i])
    n0 = len(reps)
    # lossy merge down to the budget
    alias = list(range(len(reps)))
    live = list(range(len(reps)))
    while len(live) > budget:
        F = np.array([np.concatenate([reps[r][3].ravel(), reps[r][4].ravel() * 400.0]) for r in live])
        sq = (F ** 2).sum(1)
        D = sq[:, None] + sq[None] - 2 * F @ F.T
        cnt = np.array([reps[r][2] for r in live], float)
        D = D * np.minimum(cnt[:, None], cnt[None])
        np.fill_diagonal(D, np.inf)
        need = len(live) - budget
        iu = np.triu_indices(len(live), 1)
        order = np.argsort(D[iu])[:max(need * 4, 16)]
        gone = set()
        touched = set()
        for o in order:
            a, b = iu[0][o], iu[1][o]
            if a in touched or b in touched:
                continue
            ra, rb = live[a], live[b]
            keep, drop = (ra, rb) if reps[ra][2] >= reps[rb][2] else (rb, ra)
            alias[drop] = keep
            reps[keep][2] += reps[drop][2]
            gone.add(drop)
            touched.update((a, b))
            if len(gone) >= need:
                break
        live = [r for r in live if r not in gone]

    def root(r):
        while alias[r] != r:
            r = alias[r]
        return r
    number = {r: k + 1 for k, r in enumerate(live)}
    words = []
    for i in range(N):
        t, fl, g = ent[i]
        if t == 0:
            words.append(0)
            continue
        r = root(t - 1)
        g = reps[r][1]
        words.append(number[r] | ((5 + g) << 10) | (0x4000 if fl & 1 else 0) | (0x8000 if fl & 2 else 0))
    chr_ = b''.join(gfx.encode_tile([int(v) for v in reps[r][0].ravel()], 4) for r in live)
    cols = []
    for g in range(npal):
        cols += [(0, 0, 0)] + [tuple(int(v) for v in c) for c in pals[g]]
    palb = gfx.palette_bytes(cols)
    if verbose:
        print(f'  {s.name}: {n0} unique tiles -> {len(live)}, {len(misfits)} misfit tiles')
    return dict(tiles=chr_, map=words, pal=palb, ntiles=len(live), nuniq=n0,
                reps=reps, live=live, pals=pals, misfits=misfits)


def render(conv, s):
    """What the SNES shows: the converted tiles over the sky gradient."""
    sky = s.sky_lines()
    img = np.repeat(_snap(sky)[:, None, :], W, 1)
    reps, pals = conv['reps'], conv['pals']
    lookup = {k + 1: r for k, r in enumerate(conv['live'])}
    for i, wd in enumerate(conv['map']):
        if not wd & 0x3FF:
            continue
        ty, tx = divmod(i, TW)
        a = reps[lookup[wd & 0x3FF]][0]
        if wd & 0x4000:
            a = a[:, ::-1]
        if wd & 0x8000:
            a = a[::-1]
        pal = pals[(wd >> 10 & 7) - 5]
        blk = img[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
        m = a > 0
        blk[m] = pal[a[m] - 1]
    return img


def sky_table(s):
    """HDMA table for channel 2 (mode 3 to CGADD/CGDATA): colour 0 per line.
    Changes never land on lines y % 4 == 0, where the window-gradient channels
    4-7 already transfer, to keep each H-blank short."""
    cols = _snap(s.sky_lines())
    words = [gfx.rgb_to_bgr555(*[int(v) for v in c]) for c in cols]
    for y in range(1, H):            # a change that lands on a y%4==0 line waits one line
        if y % 4 == 0 and words[y] != words[y - 1]:
            words[y] = words[y - 1]
    out = bytearray()
    y = 0
    while y < H:
        n = 1
        while y + n < H and words[y + n] == words[y] and n < 127:
            n += 1
        out += bytes([n, 0, 0, words[y] & 0xFF, words[y] >> 8])
        y += n
    out += b'\x00'
    return bytes(out)


def para_table(s):
    """Parallax data: 4 drift speeds, then per line (224): depth (signed byte),
    mode byte (bits 0-1 drift class, 2-3 wobble amplitude, 4-7 wobble phase step)."""
    out = bytearray(int(v) & 0xFF for v in s.drifts[:4])
    for y in range(H):
        out.append(int(s.depth[y]) & 0xFF)
    for y in range(H):
        out.append((int(s.drift[y]) & 3) | ((int(s.wob[y]) & 3) << 2) | ((int(s.wobf[y]) & 15) << 4))
    return bytes(out)


# ---------------------------------------------------------------- floor helpers
def persp(y, hz, y_near=STAGE):
    """0 at the horizon line hz, 1 at y_near (linear in screen y)."""
    return np.clip((np.asarray(y, float) - hz) / (y_near - hz), 0, 1)


def voronoi_strip(y0, y1, ncells, seed, jitter=0.9, rows=None):
    """Periodic (x wraps) Voronoi over lines y0..y1 with ncells per 256 px across.
    Returns (d1, d2, id) arrays for the strip lines (H, W) with inf outside."""
    r = np.random.default_rng(seed)
    cw = W / ncells
    rows = rows or max(1, int(round((y1 - y0) / cw * 2.2)))
    ch = (y1 - y0) / rows
    pts = []
    for j in range(rows + 2):
        for i in range(ncells):
            pts.append(((i + 0.5 + r.uniform(-jitter, jitter) * 0.5) * cw,
                        y0 + (j - 0.5 + r.uniform(-jitter, jitter) * 0.5) * ch))
    pts = np.array(pts)
    ys = slice(y0, y1)
    xx, yy = X[ys], Y[ys]
    d = np.stack([np.hypot(wrapdx(xx, px), (yy - py) * (cw / ch) * 0.5) for px, py in pts], 0)
    srt = np.sort(d, 0)
    ida = d.argmin(0)
    D1 = np.full((H, W), np.inf)
    D2 = np.full((H, W), np.inf)
    ID = np.full((H, W), -1)
    D1[ys], D2[ys], ID[ys] = srt[0], srt[1], ida + seed * 1000
    return D1, D2, ID


def hash01(a, seed=0):
    """Deterministic pseudo-random 0..1 per integer id (array)."""
    with np.errstate(over='ignore'):
        a = np.asarray(a, np.int64) * 2654435761 + seed * 40503
        a ^= a >> 13
        a = (a * 1274126177) & 0xFFFFFFFF
    return (a % 10007) / 10007.0


def blur(a, r):
    """Box blur (x wraps, y clamps), applied twice: a cheap soft falloff."""
    a = np.asarray(a, float)
    if r < 1:
        return a
    for _ in range(2):
        k = 2 * r + 1
        c = np.cumsum(np.concatenate([a[:, -r - 1:], a, a[:, :r]], 1), 1)
        a = (c[:, k:] - c[:, :-k]) / k
        p = np.concatenate([np.repeat(a[:1], r + 1, 0), a, np.repeat(a[-1:], r, 0)], 0)
        c = np.cumsum(p, 0)
        a = (c[k:] - c[:-k]) / k
    return a


def relief(mask, seed, cell=24, bulge=6, rough=0.6, light=(-0.6, -0.8)):
    """Lambert shade (0..1) of a lumpy surface filling mask: a blurred-mask dome
    plus noise, lit from `light` (screen x, y direction toward the light)."""
    h = blur(mask, bulge) * 2 + vnoise(cell, seed, 4) * rough + vnoise(cell / 4, seed + 1, 2) * rough * 0.4
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 4
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 4
    lx, ly = light
    nz = 1.0
    l = (-gx * lx - gy * ly + nz * 0.6) / np.sqrt(gx ** 2 + gy ** 2 + nz) / np.sqrt(lx * lx + ly * ly + 0.36)
    return np.clip(l, 0, 1)
