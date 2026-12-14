"""Reduce a hi-res index map (render.Hi) to the output pixel grid.

Two reducers, after the portrait method (portraits r2):

majority(hi)        each S x S block takes the colour covering most of its
                    inner area. Crisp, keeps flat shapes flat; thin parts
                    vanish when they cover under half a block.
average(hi, pal, groups, keep)
                    a block that one colour covers almost fully (solid) keeps
                    it; otherwise its mean colour (empty counts as `bg_rgb`)
                    is snapped to the nearest palette colour of the material
                    groups present in the block, so edges take an in-between
                    tone of the same material instead of a foreign hue. Small
                    'keep' details (ink, eyes, steel glints) win a block they
                    cover by `keep_min` samples.

Both return a list of rows of palette indices (0 = transparent).
"""
import numpy as np


def _blocks(hi):
    s = hi.s
    a = hi.index.reshape(hi.h, s, hi.w, s).transpose(0, 2, 1, 3).reshape(hi.h, hi.w, s * s)
    return a, s


def majority(hi, inner=True):
    a, s = _blocks(hi)
    if inner and s >= 4:
        k = np.arange(s * s).reshape(s, s)[1:-1, 1:-1].ravel()
        a = a[:, :, k]
    out = []
    for y in range(hi.h):
        row = []
        for x in range(hi.w):
            cnt = np.bincount(a[y, x], minlength=16)
            # ties go to the later index (drawn on top in most part orders)
            row.append(int(len(cnt) - 1 - np.argmax(cnt[::-1])))
        out.append(row)
    return out


def average(hi, pal, groups, keep=(), keep_min=None, solid=None, bg_rgb=None, empty_min=None,
            weights=(3, 4, 2)):
    """pal: 16 RGB tuples (slot 0 unused). groups: list of slot lists (material
    ramps); a slot in no group forms its own group. keep: slots that win at
    keep_min samples. empty_min: a block with at least this many empty samples
    stays empty (default half the block)."""
    a, s = _blocks(hi)
    n = s * s
    keep_min = keep_min if keep_min is not None else n // 4
    solid = solid if solid is not None else int(n * 0.8)
    empty_min = empty_min if empty_min is not None else n // 2
    pal = np.array([tuple(c) for c in pal[:16]], float)
    if bg_rgb is None:
        bg_rgb = pal[1]
    gid = {}
    for gi, g in enumerate(groups):
        for c in g:
            gid[c] = gi
    w = np.array(weights, float)
    out = []
    for y in range(hi.h):
        row = []
        for x in range(hi.w):
            cnt = np.bincount(a[y, x], minlength=16)
            if cnt[0] >= empty_min:
                row.append(0)
                continue
            kk = [c for c in keep if cnt[c] >= keep_min]
            if kk:
                row.append(max(kk, key=lambda c: cnt[c]))
                continue
            best = int(np.argmax(cnt[1:])) + 1
            if cnt[best] >= solid:
                row.append(best)
                continue
            mean = (cnt[0] * np.array(bg_rgb, float) + (cnt[1:, None] * pal[1:16]).sum(0)) / n
            present = [c for c in range(1, 16) if cnt[c]]
            gs = {gid.get(c, 100 + c) for c in present if c not in keep}
            cands = [c for c in range(1, 16) if c not in keep and gid.get(c, 100 + c) in gs] or present
            d = [(((pal[c] - mean) ** 2) * w).sum() for c in cands]
            row.append(int(cands[int(np.argmin(d))]))
        out.append(row)
    return out
