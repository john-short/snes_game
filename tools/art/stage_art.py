#!/usr/bin/env python3
"""Cutscene staging data (field/stage.asm, script op `stage`).

Writes build/gfx/stage.asm (assembled into bank $86 after stage.asm):
  BubbleChr   8 emote bubbles, 16x16 4bpp, 128 bytes each (TL TR | BL BR):
              excl, question, dots, sweat, anger, music, heart, zzz.
              Colours are the field sheets' shared slots: 1 outline, 12 white
              (tools/art/chars.py SLOT), so a bubble takes its actor's palette.
  RelCot      256 signed words: 16 * cot(angle), angle in 256ths of a turn
              measured clockwise from screen-right (y down), clamped to +-4000.
              The lighthouse beam wedge (StageBuild) walks its edges with it.
  StageEase   256 bytes: smoothstep 0..255, the vista's camera easing.
  PoseFrame   only while the portraits thread's tools/art/emotes.py is not in
              the tree: a stub table [sheet * 8 + pose] of $FF (no pose frame:
              the actor stays standing). emotes.py writes the real one.
Preview: build/gfx/stage_bubbles.png
"""
import math
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import gfx  # noqa: E402

# o = outline (colour 1), w = white (colour 12), . = clear
BUBBLES = {
    'excl': [
        "................",
        "...oooooooooo...",
        "..owwwwwwwwwwo..",
        ".owwwwwoowwwwwo.",
        ".owwwwwoowwwwwo.",
        ".owwwwwoowwwwwo.",
        ".owwwwwoowwwwwo.",
        ".owwwwwoowwwwwo.",
        ".owwwwwwwwwwwwo.",
        ".owwwwwoowwwwwo.",
        "..owwwwoowwwwo..",
        "...ooowwwwooo...",
        ".....oowwoo.....",
        ".......oo.......",
        "................",
        "................"],
    'question': [
        "................",
        "...oooooooooo...",
        "..owwwwwwwwwwo..",
        ".owwwwoooowwwwo.",
        ".owwwoowwoowwwo.",
        ".owwwwwwwoowwwo.",
        ".owwwwwwoowwwwo.",
        ".owwwwwoowwwwwo.",
        ".owwwwwoowwwwwo.",
        ".owwwwwwwwwwwwo.",
        "..owwwwoowwwwo..",
        "...ooowoowooo...",
        ".....oowwoo.....",
        ".......oo.......",
        "................",
        "................"],
    'dots': [    # review r20: the square box with three 2x2 dots and a centre tail read as a skull (eyes, teeth,
                 # jaw) in solemn beats: now a rounded thought cloud, three small dots, a trail of bubbles to one side
        "................",
        "................",
        "....oooooooo....",
        "..oowwwwwwwwoo..",
        ".owwwwwwwwwwwwo.",
        ".owwwwwwwwwwwwo.",
        ".owwwowwowwowwo.",
        ".owwwwwwwwwwwwo.",
        "..oowwwwwwwwoo..",
        "....oooooooo....",
        "...ooo..........",
        "...owo..........",
        "...ooo..........",
        "..o.............",
        "................",
        "................"],
    'sweat': [
        "................",
        "..........o.....",
        ".........owo....",
        "........owwo....",
        ".......owwwo....",
        "......owwwwwo...",
        "......owwwwwo...",
        ".....owwwwwwwo..",
        ".....owwwwwwwo..",
        ".....owwwwwowo..",
        ".....owwwwowwo..",
        "......owwwwwo...",
        ".......ooooo....",
        "................",
        "................",
        "................"],
    'anger': [   # Ch8 art r18 P2: the bare white X read as a stray mark; now a bubble with the four-corner vein
        "................",
        "..oooooooooooo..",
        ".owwwwwwwwwwwwo.",
        ".owwwowwwwowwwo.",
        ".owwwowwwwowwwo.",
        ".owooowwwwooowo.",
        ".owwwwwwwwwwwwo.",
        ".owwwwwwwwwwwwo.",
        ".owooowwwwooowo.",
        ".owwwowwwwowwwo.",
        ".owwwowwwwowwwo.",
        ".owwwwwwwwwwwwo.",
        "..oooowwwooooo..",
        "......owwo......",
        ".......oo.......",
        "................"],
    'music': [
        "................",
        "...oooooooooo...",
        "..owwwwwwwwwwo..",
        ".owwwwwooowwwwo.",
        ".owwwwwowoowwwo.",
        ".owwwwwowwoowwo.",
        ".owwwwwowwwwwwo.",
        ".owwwwwowwwwwwo.",
        ".owwwoooowwwwwo.",
        ".owwooooowwwwwo.",
        "..owwoooowwwwo..",
        "...ooowwwwooo...",
        ".....oowwoo.....",
        ".......oo.......",
        "................",
        "................"],
    'heart': [
        "................",
        "...oooooooooo...",
        "..owwwwwwwwwwo..",
        ".owwwwwwwwwwwwo.",
        ".owwoowwwoowwwo.",
        ".owooooooooowwo.",
        ".owooooooooowwo.",
        ".owwoooooooowwo.",
        ".owwwoooooowwwo.",
        ".owwwwooooowwwo.",
        "..owwwwwoowwwo..",
        "...ooowwwwooo...",
        ".....oowwoo.....",
        ".......oo.......",
        "................",
        "................"],
    'zzz': [
        "................",
        "...oooooooooo...",
        "..owwwwwwwwwwo..",
        ".owwwwwwooooowo.",
        ".owwwwwwwwwowwo.",
        ".owwwwwwwwowwwo.",
        ".owooooowooooow.",
        ".owwwwowwwwwwwo.",
        ".owwwowwwwwwwwo.",
        ".owwoowwwwwwwwo.",
        "..ooooowwwwwwo..",
        "...ooowwwwooo...",
        ".....oowwoo.....",
        ".......oo.......",
        "................",
        "................"],
}
KINDS = ['excl', 'question', 'dots', 'sweat', 'anger', 'music', 'heart', 'zzz']
SLOT = {'.': 0, 'o': 1, 'w': 12}


def bubble_chr(rows):
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), rows
    px = [[SLOT[ch] for ch in r] for r in rows]
    out = b''
    for ty in (0, 8):
        for tx in (0, 8):
            out += gfx.encode_tile([px[ty + y][tx + x] for y in range(8) for x in range(8)], 4)
    return out


def cot_table():
    out = []
    for a in range(256):
        t = a * 2 * math.pi / 256
        s, c = math.sin(t), math.cos(t)
        v = 4000 if abs(s) < 1e-6 else max(-4000, min(4000, int(round(16 * c / s))))
        if abs(s) < 1e-6:
            v = 4000 if c > 0 else -4000
        out.append(v & 0xFFFF)
    return out


def ease_table():
    out = []
    for i in range(256):
        t = i / 255
        out.append(int(round(255 * t * t * (3 - 2 * t))))
    return out


STAR = [
    "...w....",
    "...w....",
    ".wwwww..",
    "...w....",
    "...w....",
    "........",
    "........",
    "........"]
STAR_DIM = [
    "........",
    "...w....",
    "..www...",
    "...w....",
    "........",
    "........",
    "........",
    "........"]
# the Net: seven stars low in the east, as Mira sees them through the glass (screen px)
NET = [(86, 106), (102, 90), (115, 104), (131, 84), (146, 100), (162, 88), (174, 106)]
EYE_CX, EYE_CY, EYE_R = 128, 78, 64      # the telescope's round view (clear of the text box)
EYE_BOX = 150                            # from this line down: no clipping (the dialogue box)


def eye_table():
    """HDMA ch1 (WH0, WH1 a line, mode 1): window 1 = the eyepiece circle; lines from
    EYE_BOX down are all inside (not clipped), lines with no circle get $FF,$00."""
    out = bytearray()
    rows = []
    for y in range(224):
        if y >= EYE_BOX:
            rows.append((0, 255))
            continue
        dy = y + 0.5 - EYE_CY
        if abs(dy) >= EYE_R:
            rows.append((255, 0))
            continue
        hw = (EYE_R * EYE_R - dy * dy) ** 0.5
        rows.append((max(0, int(EYE_CX - hw)), min(255, int(EYE_CX + hw))))
    for start in (0, 112):
        out.append(0x80 | 112)
        for l, r in rows[start:start + 112]:
            out += bytes([l, r])
    out.append(0)
    return bytes(out)


def sky_table():
    """HDMA ch2 (mode 3: CGADD twice, CGDATA twice): colour 0 a night-sky gradient
    in the eyepiece, black from the dialogue box down."""
    out = bytearray()
    for y0 in range(0, 224, 8):
        if y0 >= EYE_BOX - 6:
            r, g, b = 0, 0, 0
        else:
            t = y0 / EYE_BOX
            r, g, b = int(1 + 3 * t), int(2 + 5 * t), int(7 + 7 * t)   # deep blue, paler to the horizon
        c = r | (g << 5) | (b << 10)
        out += bytes([8, 0, 0, c & 0xFF, c >> 8])
    out.append(0)
    return bytes(out)


def db(data, per=32):
    data = bytes(data)
    return '\n'.join(' .db ' + ', '.join(f'${b:02X}' for b in data[i:i + per]) for i in range(0, len(data), per))


# a face key whose field sprite has another name (faces.txt key -> sprites.SHEETS key)
FACE_SPRITE = {'ilse': 'abbess', 'ama': 'novice', 'maro': 'varrin_elder'}


def face_sprites(out):
    """FaceSpr: per face id (faces.inc), the sheet id of the speaker's field sprite, $FF if none.
    Turn-to-speaker (stage.asm StSpeaker) finds the actor that is talking by it."""
    ids, sprs = {}, {}
    for line in open(os.path.join(out, 'faces.inc')):
        m = re.match(r'^FACE_(\w+) = (\d+)', line)
        if m and m.group(1) not in ('COUNT', 'REC'):
            ids[int(m.group(2))] = m.group(1).lower()
    for line in open(os.path.join(out, 'sprites.asm')):
        m = re.match(r'^SPR_(\w+) = (\d+)', line)
        if m:
            sprs[m.group(1).lower()] = int(m.group(2))
    table = []
    for fid in range(max(ids) + 1 if ids else 0):
        name = ids.get(fid, '')
        key = next((k for k in sorted(set(FACE_SPRITE) | set(sprs), key=len, reverse=True)
                    if name == k or name.startswith(k + '_')), None)
        key = FACE_SPRITE.get(key, key)
        table.append(sprs.get(key, 0xFF))
    return bytes(table)


def main():
    out = os.path.join(ROOT, 'build', 'gfx')
    os.makedirs(out, exist_ok=True)
    chrs = b''.join(bubble_chr(BUBBLES[k]) for k in KINDS)
    L = ['; generated by tools/art/stage_art.py (cutscene staging: field/stage.asm)',
         f'STAGE_NBUBBLES = {len(KINDS)}',
         'BubbleChr:', db(chrs),
         'RelCot:']
    cot = cot_table()
    for i in range(0, 256, 16):
        L.append(' .dw ' + ', '.join(f'${v:04X}' for v in cot[i:i + 16]))
    L += ['StageEase:', db(ease_table())]
    star = lambda rows: gfx.encode_tile([SLOT[ch] for r in rows for ch in r], 4)
    L += ['StarChr:', db(star(STAR) + star(STAR_DIM)),
          '; the Net: x, y (screen px) of its seven stars',
          'SkyNet:'] + [f' .dw {x}, {y}' for x, y in NET]
    L += ['SkyEyeHdma:', db(eye_table()), 'SkyGradHdma:', db(sky_table())]
    fs = face_sprites(out)
    L += ['; per face id: the speaker\'s field sprite sheet ($FF none), for turn-to-speaker',
          f'FACE_SPR_N = {len(fs)}', 'FaceSpr:', db(fs or b'\xff')]
    if not os.path.exists(os.path.join(HERE, 'emotes.py')):
        import sprites
        n = len(sprites.SHEETS)
        L += ['; stub until tools/art/emotes.py (portraits thread) writes the real pose table',
              'PoseFrame:', db(b'\xff' * (n * 8))]
    open(os.path.join(out, 'stage.asm'), 'w').write('\n'.join(L) + '\n')
    try:
        from PIL import Image
        cols = {0: (60, 90, 120), 1: (24, 16, 24), 12: (248, 248, 240)}
        img = Image.new('RGB', (16 * len(KINDS) + 2 * len(KINDS), 16), (60, 90, 120))
        for i, k in enumerate(KINDS):
            for y, r in enumerate(BUBBLES[k]):
                for x, ch in enumerate(r):
                    img.putpixel((i * 18 + x, y), cols[SLOT[ch]])
        img.resize((img.width * 4, 64), 0).save(os.path.join(out, 'stage_bubbles.png'))
    except ImportError:
        pass


if __name__ == '__main__':
    main()
