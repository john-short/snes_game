"""Battle party against every battle backdrop (battle party r3: "do the heroes read
against every backdrop's tint?").

Renders each backdrop as the game shows it (bdkit.convert + render, the same
path backdrops.py previews), draws the four heroes over it at their battle
places (battle.asm PartyPosX / PartyPosFeet) in the palette the game picks for
that backdrop (battle_party.tinted + key_light + the dark-scene step), and
measures how well each hero separates from what is behind it:

  ring   mean luma contrast between the hero's outline ring and the backdrop
         pixels just outside it (the edge the eye uses to find the figure)
  body   luma contrast between the hero's mid tones and the backdrop under the
         figure's bounding box
  hue    mean RGB distance hero body vs backdrop box (colour separation)

usage: python3 tools/art/party_backdrop_check.py OUTDIR [pose] [backdrop ...]
writes OUTDIR/party_backdrops.png (all backdrops, 1x full screens),
OUTDIR/party_backdrops_crops.png (party area at 3x) and OUTDIR/party_backdrops.txt.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools')]

import backdrops as BD          # noqa: E402
import bdkit                    # noqa: E402
import battle_party as BP       # noqa: E402
import battle_rig as BR         # noqa: E402

POS_X = tuple(int(v) for v in os.environ.get('POSX', '160,212,186,238').split(','))   # battle.asm PartyPosX (frame centre)
POS_FEET = tuple(int(v) for v in os.environ.get('FEET', '134,138,150,152').split(','))   # battle.asm PartyPosFeet (FEET=a,b,c,d to try others)


def luma(c):
    c = np.asarray(c, float)
    return (c[..., 0] * 3 + c[..., 1] * 6 + c[..., 2]) / 10


def game_palette(name, key):
    return BP.scene_palette(name, key)


def compose(bg, frames, pose, key):
    """bg (224,256,3) -> image with the party drawn, and per-hero metrics."""
    img = bg.copy()
    stats = []
    # ground shadows first (bt_draw BtDrawShadows: 32 px dithered ellipse at b_x-14, feet-4; under the party)
    for hi in range(len(BP.HEROES)):
        sx, sy = POS_X[hi] - 14, POS_FEET[hi] - 23 + 19
        for y in range(8):
            for x in range(32):
                dx, dy = (x + 0.5 - 16) / 16, (y + 0.5 - 4) / 3.4
                d = dx * dx + dy * dy
                if d < 0.9:                      # r8: solid (battle_obj.py)
                    if 0 <= sy + y < img.shape[0] and 0 <= sx + x < img.shape[1]:
                        img[sy + y, sx + x] = (24, 16, 32)
    bg = img.copy()
    for hi, name in enumerate(BP.HEROES):
        pal = np.array(game_palette(name, key), float)
        f = np.array(frames[hi][pose])
        x0 = POS_X[hi] - 24
        y0 = POS_FEET[hi] - 23 - 24
        m = f > 0
        ys, xs = np.nonzero(m)
        sub = img[y0:y0 + 48, x0:x0 + 48]
        hh, ww = sub.shape[:2]
        mm = m[:hh, :ww]
        under = bg[y0:y0 + 48, x0:x0 + 48][:hh, :ww]
        # outline ring: figure pixels next to an empty one; outside ring: empty next to figure
        pad = np.pad(mm, 1)
        nb = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
        nb_in = ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        ring_in = mm & nb_in
        ring_out = (~mm) & nb
        colours = pal[f[:hh, :ww]]
        sub[mm] = colours[mm]
        ring = abs(luma(colours[ring_in]).mean() - luma(under[ring_out]).mean()) if ring_out.any() else 0
        body_px = mm & ~ring_in
        body = abs(luma(colours[body_px]).mean() - luma(under).mean())
        hue = float(np.sqrt(((colours[body_px].mean(0) - under.reshape(-1, 3).mean(0)) ** 2).sum()))
        # local contrast: fraction of outline-ring pixels whose outside neighbour is within 24 luma
        lo = 0.0
        if ring_out.any():
            lo_vals = []
            for y, x in zip(*np.nonzero(ring_out)):
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < hh and 0 <= xx < ww and ring_in[yy, xx]:
                        lo_vals.append(abs(luma(colours[yy, xx]) - luma(under[y, x])) < 24)
            lo = float(np.mean(lo_vals)) if lo_vals else 0.0
        stats.append((name, ring, body, hue, lo))
    return img, stats


def main():
    out = sys.argv[1]
    pose = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    only = sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    keys = BP.scene_keys(os.path.join(ROOT, 'build'))
    frames = BR.frames()
    from PIL import Image, ImageDraw
    shots, crops, lines = [], [], []
    for i, n in enumerate(BD.ORDER):
        if only and n not in only:
            continue
        s = BD.scene(n)
        cv = bdkit.convert(s)
        bg = np.array(bdkit.render(cv, s), float)
        key = keys[i] if i < len(keys) else tuple(int(v) for v in bg.reshape(-1, 3).mean(0))
        img, st = compose(bg, frames, pose, key)
        shots.append((n, img))
        crops.append((n, img[40:164, 150:256]))
        for name, ring, body, hue, lo in st:
            # LOW only when neither the figure's tones nor its outline separate from what is behind it
            flag = '  LOW' if body < 18 and ring < 25 else ''
            lines.append(f'{n:14s} {name:7s} ring {ring:5.1f}  body {body:5.1f}  hue {hue:5.1f}  '
                         f'weak-edge {lo:4.0%}{flag}')
    cols = 5
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (256 * cols, 236 * rows), (16, 16, 24))
    d = ImageDraw.Draw(sheet)
    for k, (n, img) in enumerate(shots):
        x, y = (k % cols) * 256, (k // cols) * 236
        sheet.paste(Image.fromarray(img.astype(np.uint8)), (x, y + 12))
        d.text((x + 2, y), n, fill=(255, 255, 255))
    sheet.save(os.path.join(out, 'party_backdrops.png'))
    cw, ch, sc = 106, 124, 3
    cols = 6
    rows = (len(crops) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * sc * cols, (ch * sc + 14) * rows), (16, 16, 24))
    d = ImageDraw.Draw(sheet)
    for k, (n, img) in enumerate(crops):
        x, y = (k % cols) * cw * sc, (k // cols) * (ch * sc + 14)
        im = Image.fromarray(img.astype(np.uint8)).resize((cw * sc, ch * sc), Image.NEAREST)
        sheet.paste(im, (x, y + 14))
        d.text((x + 2, y + 1), n, fill=(255, 255, 255))
    sheet.save(os.path.join(out, 'party_backdrops_crops.png'))
    open(os.path.join(out, 'party_backdrops.txt'), 'w').write('\n'.join(lines) + '\n')
    low = [l for l in lines if l.endswith('LOW')]
    print(f'{len(shots)} backdrops, {len(low)} hero/backdrop pairs flagged LOW')
    for l in low:
        print(' ', l)


if __name__ == '__main__':
    main()
