#!/usr/bin/env python3
"""Lit 3D skulls for human portraits (the wolves' method for people).

humanhead.py gives each face its landmarks (Face knobs: jaw, chin, nose, length,
width, age, crown, cheek, brow, nose_w, jaw_drop, square). Here those landmarks
place a smooth solid: cranium, face mass, cheekbones, brow ridge, eye sockets,
nose, lips, jaw, chin, ears and neck, blended with a smooth minimum (signed
distance fields). The solid is ray-marched orthographically at 8x, and the skin
tone of each pixel comes from its surface normal and a cavity term (Lambert, light
from the upper left in front) quantised to the four skin steps S0..S3. So the
cheekbone, socket, nose-side and jaw-underside planes come from the skull, not
from hand-placed bands.

    lit_head(p, face, yaw=28, pitch=6, roll=0, scale=1.3, at=(25, 19), tag='face')

paints into a cast_construct.Paint (48x48 space at 8x) and returns a dict of the
projected landmarks (screen px) so a painter can place hair, hats and features.
Used by repaint.py painters (skull-based keys in repaint.SKULL_KEYS).
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import humanhead as HH  # noqa: E402
import wolfhead as WH  # noqa: E402
from cast_construct import N, S, S0, S1, S2, S3  # noqa: E402

LIGHT = np.array([-0.55, -0.62, 0.56])          # screen space, toward the light (upper left, in front)
LIGHT = LIGHT / np.linalg.norm(LIGHT)
FRONT = (-0.22, -0.38, 0.9)                       # mostly frontal: one shadow plane on the far side


# --- signed distance primitives (vectorised over (..., 3) arrays) ------------------------------------------------
def ell(p, c, r):
    """Approximate signed distance to an ellipsoid (centre c, radii r)."""
    q = (p - np.asarray(c, float)) / np.asarray(r, float)
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / np.asarray(r, float), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def cap(p, a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0.0, 1.0)
    return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - r


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def mixp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


class Skull:
    """The solid for one Face, as ellipsoids (added) and dents (pressed in), all in head space (cm)."""
    def __init__(self, face, sunk=0.0, cheek_fill=1.0, jowl=0.0, neck=1.0):
        self.f = face
        self.L = HH.landmarks(face)
        self.sk = HH.skull(face)
        self.sunk, self.cheek_fill, self.jowl, self.neck = sunk, cheek_fill, jowl, neck

    def parts(self):
        L, f = self.L, self.f
        E, D = [], []                     # E: (centre, radii); D: (centre, radius, depth)

        def capsule(a, b, r, n=6, det=False):
            for i in range(n + 1):
                E.append((mixp(a, b, i / n), (r, r, r), det))
        E.append(self.sk + (False,))                                                    # braincase
        w = 5.9 * f.width * f.cheek * self.cheek_fill
        E.append(((0.0, 0.4, 3.0), (w, 5.4, 6.2), False))                           # upper face
        E.append(((0.0, 3.4, 3.6), (5.2 * f.width * (0.7 + 0.3 * f.cheek), 3.8, 5.4), False))   # maxilla
        E.append(((0.0, 5.0 + 0.3 * f.jaw_drop, 1.6), (5.4 * f.jaw * f.width, 4.0 * f.length, 5.8), False))   # lower face
        # jaw along the landmark line: angle -> chin corner -> chin
        jr = 1.0 + 0.5 * max(0.0, f.square)
        chin = mixp(L['chin'], L['chin_lo'], 0.5)
        chin = (chin[0], chin[1], chin[2] - 1.0)
        for s in ('n', 'f'):
            a_ = L['jaw_' + s]
            a_ = (a_[0] * 0.84, a_[1] - 0.3, a_[2] + 0.6)
            b_ = L['jaw_f_' + s]
            b_ = (b_[0] * 0.9, b_[1], b_[2] - 0.8)
            capsule(a_, b_, jr, 4)
            capsule(b_, chin, jr, 4)
            mm = mixp(mixp(L['cheek_' + s], L['jaw_' + s], 0.5), L['ear_bot_' + s], 0.25)
            E.append(((mm[0] * 0.8 * f.jaw, mm[1], mm[2] + 0.4), (1.7 * f.jaw, 3.0, 2.6), False))      # masseter: cheek to jaw angle
            c = L['cheek_' + s]
            E.append(((c[0] * 0.86, c[1], c[2] + 0.4), (1.5, 1.0, 1.6), False))    # cheekbone
            capsule(L['brow_out_' + s], L['brow_in_' + s], 0.8, 4)           # brow ridge
            cm = mixp(L['ear_top_' + s], L['ear_bot_' + s], 0.5)
            E.append(((cm[0], cm[1], cm[2] - 0.4), (0.7, 2.9, 1.5), False))         # ear
            e = L['eye_' + s]
            D.append(((e[0], e[1] + 0.1, e[2]), 1.5, 0.9))                   # socket
            if self.sunk:
                q = mixp(L['cheek_' + s], L['cheek_lo_' + s], 0.65)
                D.append((q, 1.6 * self.sunk, 0.7 * self.sunk))
            if self.jowl:
                j = L['cheek_lo_' + s]
                E.append(((j[0], j[1] + 1.4, j[2] - 0.8), (1.6 * self.jowl, 1.7 * self.jowl, 1.8), False))
        E.append((mixp(L['chin'], L['chin_lo'], 0.3), (1.5 + 0.8 * max(0.0, f.square), 1.3, 1.3), False))
        capsule(L['brow_in_n'], L['brow_in_f'], 0.8, 3)
        # nose
        capsule(L['bridge'], L['nose_tip'], 0.75 * f.nose_w, 16, True)
        E.append((L['nose_tip'], (0.95 * f.nose_w, 0.9, 0.85), True))
        for s in ('n', 'f'):
            a = L['alar_' + s]
            E.append(((a[0] * 0.85, a[1], a[2]), (0.7, 0.55, 0.55), True))
        # mouth
        E.append((mixp(L['nose_base'], L['lip_lo'], 0.5), (2.0, 1.4, 0.8), False))
        E.append((L['lip_lo'], (1.2, 0.4, 0.35), False))
        # neck
        nr = 4.3 * self.neck * (0.7 + 0.3 * f.jaw)
        E.append(((0.0, 13.0, -2.4), (nr, 9.0, nr * 0.95), False))
        return E, D


def gaussian_filter(a, sig):
    """Separable Gaussian blur (edges clamped), numpy only."""
    r = max(1, int(3 * sig))
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sig * sig))
    k /= k.sum()
    a = np.pad(a, r, mode='edge')
    a = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, a)


def _rot(yaw, pitch, roll):
    """Rows: head-space basis vectors in screen space (turn is linear)."""
    return np.array([WH.turn(v, yaw, pitch, roll) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])


def render(sk, yaw, pitch, roll, scale, at, size=N * S, sub=S, blur=0.85):
    """Union of ellipsoids as a depth map (front surfaces), dents pressed in, the depth smoothed (a soft
    union), normals from its slope. Returns (mask, shade 0..1, depth)."""
    R = _rot(yaw, pitch, roll)            # head -> screen: s = h @ R
    px = np.arange(size) / sub + 0.5 / sub
    X, Y = np.meshgrid((px - at[0]) / scale, (px - at[1]) / scale)
    E, D = sk.parts()

    def union(prims, K):
        acc = np.zeros(X.shape)
        hit = np.zeros(X.shape, bool)
        for c, r, _ in prims:
            c = np.asarray(c, float) @ R
            M = (R / np.asarray(r, float)[:, None]).T     # screen offset -> normalised ellipsoid coords
            ox, oy = X - c[0], Y - c[1]
            b0 = ox[..., None] * M[0] + oy[..., None] * M[1]
            m2 = M[2]
            A = m2 @ m2
            B = 2 * (b0 @ m2)
            disc = B * B - 4 * A * ((b0 * b0).sum(-1) - 1.0)
            ok = disc >= 0
            zf = (-B + np.sqrt(np.maximum(disc, 0))) / (2 * A) + c[2]      # the front surface
            acc += np.where(ok, np.exp(np.clip(zf / K, -200, 60)), 0.0)
            hit |= ok
        return hit, np.where(hit, K * np.log(np.maximum(acc, 1e-300)), -1e9)

    def smooth(hit, Z, sig):
        w = gaussian_filter(hit.astype(float), sig)
        return np.where(hit, gaussian_filter(np.where(hit, Z, 0.0), sig) / np.maximum(w, 1e-3), -1e9)
    hit, Z = union([e for e in E if not e[2]], 0.7)
    for c, r, dep in D:
        c = np.asarray(c, float) @ R
        g = np.exp(-((X - c[0]) ** 2 + (Y - c[1]) ** 2) / (2 * (r * 0.6) ** 2))
        Z = np.where(hit, Z - dep * g, Z)
    Z = smooth(hit, Z, blur * scale * sub)
    dh, dZ = union([e for e in E if e[2]], 0.35)          # nose and brow: small, not blurred away
    dZ = smooth(dh, dZ, 0.4 * scale * sub)
    K = 0.3
    both = hit & dh
    Z = np.where(both, K * np.log(np.exp(np.clip((Z - 20) / K, -200, 60)) + np.exp(np.clip((dZ - 20) / K, -200, 60))) + 20,
                 np.where(dh, dZ, Z))
    hit = hit | dh
    Zs = np.where(hit, Z, -99.0)
    Zf = np.where(hit, Z, 0.0)
    sig = blur * scale * sub
    gy, gx = np.gradient(np.where(hit, Zs, np.nan) * scale * sub)
    gx = np.nan_to_num(gx); gy = np.nan_to_num(gy)
    # edges of the silhouette turn away from the viewer
    edge = gaussian_filter(hit.astype(float), 1.2 * scale * sub / 1.3)
    n = np.stack([-gx, -gy, np.full(gx.shape, 1.0)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lam = np.clip(n @ LIGHT, 0.0, 1.0)
    cav = gaussian_filter(Zf, 3 * sig) / np.maximum(gaussian_filter(hit.astype(float), 3 * sig), 1e-3) - Zs
    shade = np.clip(0.40 + 0.70 * lam - 0.25 * np.clip(cav, 0, 3) - 0.35 * np.clip(0.75 - edge, 0, 1), 0, 1.2)
    shade = np.where(hit, shade, 0.0)
    return hit, shade, Zs


def levels(face, yaw=28.0, pitch=6.0, roll=0.0, scale=1.3, at=(25.0, 19.0), cuts=(0.42, 0.64, 0.93), skull=None,
           clean=2, keep=1, light=None, **kw):
    """48x48 skin levels 0..3 (and the hit mask) of the lit skull, cleaned of lone pixels.
    light: direction toward the light in screen space (default LIGHT, upper left; FRONT for portraits)."""
    global LIGHT
    sk = skull or Skull(face, **kw)
    saved = LIGHT
    if light is not None:
        LIGHT = np.asarray(light, float) / np.linalg.norm(light)
    try:
        hit, shade, _ = render(sk, yaw, pitch, roll, scale, at)
    finally:
        LIGHT = saved
    # light per output pixel: the mean over its 8x8 block, so planes reduce to clean runs, not mode noise
    h8 = hit.reshape(N, S, N, S).mean(axis=(1, 3))
    s8 = (shade * hit).reshape(N, S, N, S).sum(axis=(1, 3)) / np.maximum(hit.reshape(N, S, N, S).sum(axis=(1, 3)), 1)
    hb = h8 >= 0.5
    lb = np.digitize(s8, cuts)
    for _ in range(clean):                               # a pixel few of whose skin neighbours agree joins the most
        nb = np.zeros((4,) + lb.shape)
        pad_l, pad_h = np.pad(lb, 1, constant_values=-1), np.pad(hb, 1)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy:
                    sl = (slice(1 + dy, 1 + dy + N), slice(1 + dx, 1 + dx + N))
                    for v in range(4):
                        nb[v] += (pad_l[sl] == v) & pad_h[sl]
        best = nb.argmax(0)
        lone = (nb[lb.clip(0, 3), np.arange(N)[:, None], np.arange(N)[None, :]] <= keep) & (nb.max(0) >= 4) & hb
        lb = np.where(lone, best, lb)
    return hb, lb, sk


def lit_head(p, face, tag='face', ramp=(S0, S1, S2, S3), limit=None, **view):
    """Paint the lit skull into Paint p under `tag` (limit: a polygon in 48-px coords it is clipped to)."""
    hb, lb, sk = levels(face, **view)
    hit = np.repeat(np.repeat(hb, S, 0), S, 1)
    lev = np.repeat(np.repeat(lb, S, 0), S, 1)
    out = np.zeros(hit.shape, np.uint8)
    for i, col in enumerate(ramp):
        out[(lev == i) & hit] = col
    m = Image.fromarray((hit * 255).astype(np.uint8), 'L')
    from PIL import ImageChops as IC
    if limit is not None:
        m = IC.multiply(m, p._mask(limit))
    p.im.paste(Image.frombytes('P', (out.shape[1], out.shape[0]), out.tobytes()), (0, 0), m)
    p.masks[tag] = IC.lighter(p.mask(tag), m)


def relight(p, face, tag='face', ramp=(S0, S1, S2, S3), levels_to=None, under=(), **view):
    """Re-shade a painted head from the lit skull: every skin pixel inside `tag` that the skull covers takes
    the skull's level; hair, hats, beards and lines painted in other colours stay as they are."""
    hb, lb, _ = levels(face, **view)
    hit = np.repeat(np.repeat(hb, S, 0), S, 1)
    lev = np.repeat(np.repeat(lb, S, 0), S, 1)
    cur = np.array(p.im)
    inside = np.array(p.mask(tag)) > 127
    for t in under:
        inside &= ~(np.array(p.mask(t)) > 127)
    skin = np.isin(cur, ramp) & inside & hit
    new = np.array(levels_to or ramp, np.uint8)[lev.clip(0, 3)]
    cur = np.where(skin, new, cur).astype(np.uint8)
    p.im = Image.frombytes('P', (cur.shape[1], cur.shape[0]), cur.tobytes())


def relight_map(img, face, ramp=(S0, S1, S2, S3), protect=(), levels_to=None, light=None, **view):
    """relight() for a finished 48x48 map (a hand_faces.MAPS face): skin pixels the skull covers take its
    level, except inside protect boxes (x, y, w, h), e.g. where the features are restamped after."""
    hb, lb, _ = levels(face, light=light, **view)
    out = [r[:] for r in img]
    for y in range(N):
        for x in range(N):
            if hb[y, x] and img[y][x] in ramp and not any(bx <= x < bx + bw and by <= y < by + bh
                                                          for bx, by, bw, bh in protect):
                out[y][x] = (levels_to or ramp)[int(lb[y, x])]
    return out


def fit(face, near, far, yaw=16.0, pitch=6.0):
    """A view that puts the skull's eyes on two painted eye centres (48-px coords)."""
    L = HH.landmarks(face)
    n = WH.turn(L['eye_n'], yaw, pitch, 0.0)
    f = WH.turn(L['eye_f'], yaw, pitch, 0.0)
    d0 = math.hypot(f[0] - n[0], f[1] - n[1])
    d1 = math.hypot(far[0] - near[0], far[1] - near[1])
    roll = math.degrees(math.atan2(far[1] - near[1], far[0] - near[0]) - math.atan2(f[1] - n[1], f[0] - n[0]))
    scale = d1 / d0
    n = WH.turn(L['eye_n'], yaw, pitch, roll)
    return dict(yaw=yaw, pitch=pitch, roll=roll, scale=scale, at=(near[0] - n[0] * scale, near[1] - n[1] * scale))


def project(face, yaw=28.0, pitch=6.0, roll=0.0, scale=1.3, at=(25.0, 19.0), **kw):
    """Screen positions (48-px) of a face's landmarks in a view, for placing features."""
    out = {}
    for k, v in HH.landmarks(face).items():
        x, y, _ = WH.turn(v, yaw, pitch, roll)
        out[k] = (at[0] + x * scale, at[1] + y * scale)
    return out
