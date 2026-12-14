"""Process sheets for rigged art: for each frame, the hi-res render, the raw
reduction, the cleaned frame and the hand-edited final, side by side, so the
hand-cleanup step can see what the automatic passes did."""
from PIL import Image


def frame_image(f, pal, scale=4, bg=(120, 150, 190)):
    h, w = len(f), len(f[0])
    im = Image.new('RGB', (w, h), bg)
    px = im.load()
    for y in range(h):
        for x in range(w):
            if f[y][x]:
                px[x, y] = tuple(pal[f[y][x]])
    return im.resize((w * scale, h * scale), Image.NEAREST)


def process_row(hi, stages, pal, scale=4, bg=(120, 150, 190)):
    """hi: render.Hi; stages: list of frames (raw, cleaned, final...)."""
    w, h = hi.w * scale, hi.h * scale
    hr = hi.image(pal, bg).resize((w, h), Image.LANCZOS)
    out = Image.new('RGB', (w * (1 + len(stages)) + 4 * len(stages), h), (40, 40, 48))
    out.paste(hr, (0, 0))
    for i, f in enumerate(stages):
        out.paste(frame_image(f, pal, scale, bg), ((w + 4) * (i + 1), 0))
    return out


def stack(rows, gap=4, bg=(40, 40, 48)):
    w = max(r.width for r in rows)
    h = sum(r.height for r in rows) + gap * (len(rows) - 1)
    out = Image.new('RGB', (w, h), bg)
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height + gap
    return out


def grid(frames, pal, cols, scale=3, bg=(120, 150, 190)):
    ims = [frame_image(f, pal, scale, bg) for f in frames]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    out = Image.new('RGB', (w * cols, h * rows), bg)
    for i, im in enumerate(ims):
        out.paste(im, ((i % cols) * w, (i // cols) * h))
    return out
