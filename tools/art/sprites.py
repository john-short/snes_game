#!/usr/bin/env python3
"""Field sprite sheets: builds every character sheet and the 8 sprite palettes.

Output: build/gfx/sprites.chr (all frames, 192 bytes each), build/gfx/sprpal.bin,
        build/gfx/sprites.asm (SpriteSheetTable + SPR_* constants)."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))

import gfx  # noqa: E402
import chars  # noqa: E402
import emotes  # noqa: E402
from pixel import Canvas  # noqa: E402

# Sprite palettes (ids). The field engine gives each id an OBJ palette slot when
# an actor using it spawns (8 slots per map); ids 0-3 are the heroes (the menu
# shows them in slots 0-3).
PALETTES = [
    # 0 Mira: auburn hair, sea-blue coat, dark trousers, brass accent
    chars.palette('#f4cca4', '#b4442c', '#3c6cb4', '#4c3c34', '#e0b040'),
    # 1 Osk (Varrin wolf-folk): pale muzzle/chest, grey fur, oilskin yellow-brown, amber eyes
    chars.palette('#d8cfc0', '#8a8a96', '#b08a3c', '#585860', '#806040', eyes='#e8a020'),
    # 2 Pell: blond, academy green robe
    chars.palette('#f8d8b8', '#e8cc70', '#4c8c5c', '#3c4c44', '#d0d0e0'),
    # 3 Tamsin: black hair, a lieutenant's brighter admiralty blue (not the marines' navy), white, gold
    chars.palette('#e8b890', '#202030', '#3a56a8', '#e8e8e0', '#d8b048'),
    # 4 villagers A: brown hair, green / tan
    chars.palette('#f0c49c', '#6c4428', '#6c8c3c', '#8c7458', '#c86c3c'),
    # 5 villagers B: grey/blond, red/blue
    chars.palette('#e8b48c', '#a8a8a0', '#a43c3c', '#3c4c7c', '#e0d0a0'),
    # 6 soldiers / admiralty
    chars.palette('#e4b088', '#3c2c24', '#34446c', '#2c2c3c', '#d4b048'),
    # 7 tidewives / mystics: purple robes, pale
    chars.palette('#dcc0b0', '#e0e0e8', '#6c3c7c', '#4c2c5c', '#40c0b0'),
    # 8 Hob: grizzled ginger beard, keeper's navy coat, brass buttons
    chars.palette('#e8b48c', '#c87848', '#28406c', '#3a3a44', '#e8c050', boots='#2a1c18'),
    # 9 Rhee: grey bun, plum dress, cream apron, rust shawl
    chars.palette('#f0c8a4', '#b8b0b0', '#7a3c5c', '#5a2c44', '#c8643c'),
    # 10 Corvane: black hair, long admiralty coat, gold braid
    chars.palette('#e0b49c', '#18161e', '#1c2448', '#14141c', '#f0c848', boots='#0c0c10'),
    # 11 elders: white hair, faded brown, walking stick
    chars.palette('#e4b494', '#e8e8e4', '#7c6448', '#5c5048', '#a08a64', boots='#6a4a2a'),
    # 12 sailors / fishers: weathered skin, oilskin teal, knit cap red
    chars.palette('#d49c74', '#5c4434', '#3c7470', '#3c3c48', '#b84030'),
    # 13 children: bright yellow tunic, chestnut hair
    chars.palette('#f8d0ac', '#8c5430', '#e0b830', '#5c6c8c', '#d05c3c'),
    # 14 Mother Sallow: white hair, storm-grey hood and robe, kelp-green shawl
    chars.palette('#e0b494', '#e8e8e4', '#8c9098', '#4c5058', '#4c8c6c', boots='#3a3a40'),
    # 15 Proctors of Veil: black caps, slate-grey greatcoats, white bands, brass
    chars.palette('#e8b894', '#1c1c24', '#5c6474', '#2c303c', '#e8e4d8', boots='#18181c'),
    # 16 Archivist Solenne: white hair, deep green scholar's robe, ink-stained, a gold chain
    chars.palette('#ecc0a0', '#f0ece4', '#2c5a44', '#1c3a2c', '#d8b050', boots='#2a2420'),
    # 17 Abbess Ilse: white wimple, the abbey's grey habit, a bronze ringer's cross
    chars.palette('#e4bca4', '#f4f4f0', '#7c7c80', '#4c4c54', '#c09048', boots='#2c2c30'),
    # 18 Sister Wren and the novice: young, sea-blue Tidewife habit, white veil
    chars.palette('#f0c8a8', '#f0f0f4', '#4c78a8', '#2c4468', '#40c0b0', boots='#2a2a38'),
    # 19 Admiral Corvane: grey hair, deep admiral's navy, black felt bicorne, gold braid, white facings
    chars.palette('#e0b49c', '#b8b8c4', '#26306e', '#16141c', '#f4cc48', boots='#0c0c10'),
    # 20 Admiralty marines (Ch5): black shako (the cap is drawn in the accent), navy coat, white trousers and crossbelts
    chars.palette('#e4b494', '#3a2a20', '#2a3466', '#d8d4c8', '#26242e', boots='#121016'),
    # 21 the fort's watch hounds: black coat, grey muzzle, red collar with a brass tag, amber eyes
    chars.palette('#5a5650', '#2a2830', '#a02a20', '#2a2830', '#d8b048', boots='#0c0a0e', eyes='#e8a020'),
    # 22 Hask Varrin, brown: tawny muzzle, brown fur, a moss-green knit jumper, brown cord trousers
    chars.palette('#e0c8a8', '#8a5a34', '#5a7a3a', '#5a4434', '#c8a060', boots='#2a1c14', eyes='#e8b030'),
    # 23 Hask Varrin, silver: white muzzle, silver fur, a rust-red wool smock, slate trousers
    chars.palette('#f0ece4', '#b8bcc4', '#9a3a2a', '#4a4c58', '#e0c070', boots='#22222a', eyes='#70b0d8'),
    # 24 Hask Varrin, dark: grey muzzle, near-black fur, a sea-blue diving smock, black leggings
    chars.palette('#a8a098', '#3a3640', '#2a6a8a', '#22222a', '#e8d070', boots='#141418', eyes='#e8c040'),
    # 25 Hask elders: grey muzzle, grizzled grey-brown fur, a heather-plum robe, bone beads
    chars.palette('#d8d0c4', '#8a8074', '#6a3a5a', '#4a3040', '#e8e0c8', boots='#2a2024', eyes='#d8a030'),
    # 26 Proctor-General Ambry: grey hair, the crimson greatcoat of his battle picture, a black cap, gold
    chars.palette('#e8b894', '#9a9aa2', '#8a2430', '#141418', '#e0b848', boots='#141418'),
    # 27 the Hoarfrost (Ch6, the Rime lamp room): a keeper's coat and hood of frost, a cold blue glow for a face
    chars.palette('#5ab0e8', '#d8e8f4', '#b4cce0', '#6a8aa8', '#9adcff', boots='#2a4058', eyes='#f0ffff',
                  outline='#142030'),
    # --- Chapter 8: the Deep Clock (docs/CH8_ENDING.md) ---
    # 28 Orla, the first keeper, as the memories show her: pale gold, a coat of a cut nobody wears now
    chars.palette('#f8e4c4', '#f0d488', '#e0cc94', '#8c7448', '#fff8e0', boots='#6c5438', eyes='#4c3c2c'),
    # 29 Clockwrights: hooded brown robes; the memory keeps no faces (skin and eyes one shadow)
    chars.palette('#4c3828', '#2c2018', '#5c4430', '#3a2a1e', '#c09048', boots='#1c140e', eyes='#4c3828'),
    # 30 Hollow Keepers: an old long keeper's coat, empty; a thin grey light where the face was
    chars.palette('#b4c0cc', '#3c4250', '#34405c', '#262c3c', '#8c98a8', boots='#181c24', eyes='#d8e0e8'),
    # 31 Liss Tolle: Mira's auburn, the Rime Light's navy keeper's coat, a tin pin
    chars.palette('#f4cca4', '#a8442c', '#28406c', '#3a3a44', '#c8ccd4', boots='#2a1c18'),
]

# sheets: name -> (palette id, body spec)
SHEETS = [
    ('mira', 0, dict(hair='long')),
    ('osk', 1, dict(hair='short', body='broad', head='wolf')),     # Varrin wolf-folk diver
    ('pell', 2, dict(hair='spiky')),
    ('tamsin', 3, dict(hair='bun')),
    ('hob', 8, dict(hair='bald', extras=('beard', 'coat', 'buttons'))),     # Mira's father
    ('rhee', 9, dict(hair='bun', dress=True, extras=('apron', 'shawl'))),    # aunt Rhee
    ('villager_m', 4, dict(hair='short')),
    ('fishwife', 12, dict(hair='long', dress=True, extras=('apron',))),    # Ada, Jory's wife
    ('villager_f3', 4, dict(hair='bun', dress=True)),                     # Nell the net-weaver
    ('villager_f', 4, dict(hair='long', dress=True)),
    ('villager_m2', 5, dict(hair='cap', body='broad')),
    ('villager_f2', 5, dict(hair='bun', dress=True, extras=('shawl',))),
    ('child', 13, dict(hair='spiky', body='child')),
    ('elder', 11, dict(hair='bald', body='stooped', extras=('beard', 'cane'))),
    ('sailor', 12, dict(hair='cap', body='broad', extras=('beard',))),
    ('teo', 12, dict(hair='short', body='broad')),                        # Osk's diving partner (teo_frames: goggles)
    ('soldier', 6, dict(hair='cap')),
    ('officer', 6, dict(hair='short', extras=('epaulettes',))),
    ('corvane', 19, dict(hair='bicorne', extras=('coat', 'epaulettes', 'buttons'))),
    ('tidewife', 7, dict(hair='hood', dress=True)),
    ('sallow', 14, dict(hair='hood', dress=True, extras=('shawl',))),   # Mother Sallow of the Tidewives
    ('abbess', 17, dict(hair='hood', dress=True, body='stooped')),     # Abbess Ilse
    ('wren', 18, dict(hair='long', dress=True)),                       # Sister Wren of Brindle (wren_frames: veil band)
    ('novice', 18, dict(hair='hood', dress=True, body='child')),      # Novice Ama of the abbey
    ('scholar', 2, dict(hair='short', extras=('coat',))),
    ('proctor', 15, dict(hair='cap', extras=('coat',))),
    ('ambry', 26, dict(hair='cap', body='broad', extras=('coat', 'epaulettes'))),   # Proctor-General Ambry
    ('solenne', 16, dict(hair='bun', dress=True, body='stooped', extras=('shawl',))),
    ('marine', 20, dict(hair='cap', extras=('buttons',))),            # Admiralty marine (Ch5 field)
    ('hound', 21, dict(hair='short')),                                 # a fort watch hound (hound_frames)
    ('vash', 10, dict(hair='bald', body='broad', extras=('beard', 'coat', 'epaulettes'))),   # Commodore Vash (Ch5)
    # Hask townsfolk (Ch6): 'grey and brown and silver', slimmer than Osk and not in his oilskin (sprite review r1)
    ('varrin', 22, dict(hair='short', head='wolf', extras=('apron',))),                # brown: the fisher
    ('varrin_elder', 25, dict(hair='short', dress=True, body='stooped', head='wolf', extras=('cane',))),   # Hask elders (Ch6)
    ('varrin_silver', 23, dict(hair='short', head='wolf', extras=('shawl',))),        # silver: the netmender
    ('varrin_dark', 24, dict(hair='short', head='wolf', extras=('buttons',))),        # dark: the diver
    ('hoarfrost', 27, dict(hair='hood', dress=True, extras=('coat',))),   # the thing in the keeper's chair (Ch6)
    ('varrin_elder2', 22, dict(hair='short', dress=True, body='stooped', head='wolf', extras=('shawl', 'cane'))),   # brown elder
    # Chapter 8: the Deep Clock
    ('orla', 28, dict(hair='long', extras=('coat',))),                 # the first keeper (Hall memories)
    ('robed', 29, dict(hair='hood', dress=True)),                      # the Clockwrights (memory)
    ('hollow', 30, dict(hair='hood', extras=('coat',))),               # a Hollow Keeper: an empty coat
    ('liss', 31, dict(hair='long', extras=('coat', 'buttons'))),       # Liss Tolle (the Rime memory)
]

FRAMES_PER_SHEET = 9
# banks the sheets are packed into, in order (a sheet never straddles two); $F6 (taken from the backdrops) holds
# the overflow since the cutscene poses (emotes.py) ($AB is the battle party, $A2-$A5 songs, $FE battle FX)
SPRITE_BANKS = [0xA8, 0xA9, 0xAA, 0xF6]

# slot indices in a character palette (chars.palette / chars.SLOT)
_CLOTH, _CLOTHD, _FELTD, _WHITE, _GOLD = 6, 7, 9, 12, 13


def corvane_frames(spec):
    """Admiral Corvane must read at a glance among his marines (art r3 C3):
    grey hair under a gold-piped bicorne with a white cockade, white facings
    on the coat, gold buttons and epaulettes, a gold-trimmed long coat hem."""
    frames = chars.body_frames(spec)
    for i, f in enumerate(frames):
        d = ('down', 'up', 'left')[i // 3]
        px = f.px
        for x in range(16):                                   # gold piping on the brim
            if px[4][x] == _FELTD:
                px[4][x] = _GOLD
            if px[22][x] == _CLOTHD:                         # gold hem
                px[22][x] = _GOLD
        if d in ('down', 'up'):                              # a taller crown: he tops the marines
            for x in range(6, 10):
                px[0][x] = 1
            px[1][5] = 1; px[1][10] = 1
            for x in range(6, 10):
                px[1][x] = 8
        if d == 'down':
            px[3][8] = _WHITE; px[3][7] = _GOLD               # cockade
            for (x, y) in ((6, 14), (10, 14), (6, 15), (10, 15), (6, 16), (10, 16)):
                if px[y][x] in (_CLOTH, _CLOTHD):
                    px[y][x] = _WHITE                         # white facings
        elif d == 'left':
            px[3][5] = _WHITE
            for (x, y) in ((6, 14), (6, 15)):
                if px[y][x] in (_CLOTH, _CLOTHD):
                    px[y][x] = _WHITE
    return frames


def tamsin_frames(spec):
    """The lieutenant: a white crossbelt over the brighter blue coat, so she
    doesn't read as one more marine."""
    frames = chars.body_frames(spec)
    for i, f in enumerate(frames):
        d = ('down', 'up', 'left')[i // 3]
        belt = {'down': ((5, 13), (6, 14), (7, 15), (8, 16), (9, 17)),
                'up': ((10, 13), (9, 14), (8, 15), (7, 16), (6, 17)),
                'left': ((7, 13), (7, 14), (8, 15), (8, 16), (9, 17))}[d]
        for (x, y) in belt:
            if f.px[y][x] in (_CLOTH, _CLOTHD):
                f.px[y][x] = _WHITE
    return frames


def marine_frames(spec):
    """An Admiralty marine: white crossbelts in an X over the navy coat."""
    frames = chars.body_frames(spec)
    for i, f in enumerate(frames):
        d = ('down', 'up', 'left')[i // 3]
        if d == 'left':
            pts = ((7, 13), (7, 14), (8, 15), (8, 16))
        else:
            pts = ((5, 13), (6, 14), (7, 15), (9, 16), (10, 17), (10, 13), (9, 14), (8, 15), (6, 16), (5, 17))
        for (x, y) in pts:
            if f.px[y][x] in (_CLOTH, _CLOTHD):
                f.px[y][x] = _WHITE
    return frames


def hound_frames(spec):
    """A black Admiralty watch hound, drawn by hand (low to the ground: rows
    8-23 of the 16x24 frame). Down: facing the camera; up: from behind, tail
    up; left: in profile. Three walk steps each (legs move)."""
    O, S_, B, F, FD, FL, E, C_, A_, W = 1, 2, 11, 4, 5, 15, 10, 6, 13, 12
    frames = []
    for d in ('down', 'up', 'left'):
        for step in range(3):
            c = Canvas(16, 24)
            lift = (0, 1, -1)[step]
            if d in ('down', 'up'):
                for (x, up_) in ((5, lift == 1), (10, lift == -1)):         # front/back legs
                    c.rect(x, 19, 2, 4 - (1 if up_ else 0), FD)
                c.ellipse(8, 17.5, 4.6, 3.4, F)
                c.ellipse(9.5, 18.5, 2.6, 2.2, FD)                          # shade on the right
                if d == 'down':
                    # a dog, not a cat (sprite review r1): a broad skull, ears
                    # folded down at the sides, a long muzzle toward the camera
                    c.ellipse(8, 11.5, 4.2, 3.0, F)
                    for (x0, sx) in ((3, 1), (12, -1)):                     # drop ears
                        c.line(x0 + sx, 9, x0, 13, FD); c.line(x0 + 2 * sx, 9, x0 + sx, 13, FD)
                        c.set(x0, 14, FD)
                    c.ellipse(8, 14.8, 1.9, 2.6, S_)                        # the muzzle
                    c.set(7, 16, B); c.set(8, 16, B)                        # nose at its tip
                    c.hline(6, 9, 5, FL)                                    # light on the skull
                    c.set(8, 10, FL)
                    c.set(5, 11, E); c.set(11, 11, E)
                    c.set(5, 10, FL); c.set(11, 10, FL)                     # brows
                    c.hline(4, 17, 2, C_); c.hline(11, 17, 2, C_); c.set(5, 18, A_)   # collar either side
                else:
                    c.ellipse(8, 12.5, 4.0, 3.2, F)
                    for (x0, sx) in ((4, 1), (12, -1)):                     # ears
                        c.line(x0, 8, x0 + sx, 11, FD); c.line(x0 + sx, 8, x0 + 2 * sx, 11, FD)
                        c.set(x0, 9, FD); c.set(x0, 10, FD)
                if d == 'down':
                    pass
                else:
                    c.line(8, 17, 9, 13 + (step % 2), FL)                     # the tail, wagging
                    c.set(9, 12 + (step % 2), FL)
                    c.hline(5, 15, 7, C_)
            else:
                legs = ((4, 0), (6, 1), (11, 1), (13, 0))
                for (x, ph) in legs:
                    off = lift if ph else -lift
                    c.rect(x, 19, 2, 4, FD if ph else F)
                    if off > 0:
                        c.set(x, 22, 0); c.set(x + 1, 22, 0)
                    elif off < 0:
                        c.set(x - 1, 22, FD if ph else F)
                c.ellipse(9, 17, 5.6, 3.0, F)
                c.hline(5, 19, 9, FD)
                c.ellipse(4.5, 13, 3.0, 2.6, F)
                c.rect(0, 13, 3, 2, S_); c.set(0, 13, B)
                c.line(5, 9, 6, 11, FD); c.line(6, 9, 7, 11, FD)
                c.set(3, 12, E)
                c.vline(6, 13, 3, C_); c.set(6, 15, A_)
                c.line(14, 16, 15, 12 + (step % 2), FL)
                c.set(4, 11, FL); c.set(9, 15, FL); c.set(11, 15, FL)
            c.outline(O)
            frames.append(c)
    return frames


def _hairline(frames, rows, paint):
    """Overlay a band across the hairline: rows = {dir: y}, paint(dir, x) ->
    slot or None, applied only where hair (h, H, g) is."""
    hair = {chars.SLOT['h'], chars.SLOT['H'], chars.SLOT['g']}
    for i, f in enumerate(frames):
        d = ('down', 'up', 'left')[i // 3]
        y = rows[d]
        for x in range(16):
            if f.px[y][x] in hair:
                v = paint(d, x)
                if v is not None:
                    f.px[y][x] = v
    return frames


def teo_frames(spec):
    """Teo, Osk's diving partner: a diver's mask pushed up on the forehead
    (two pale lenses on a dark strap), so he no longer shares Pell's sheet."""
    W, B, O = chars.SLOT['w'], chars.SLOT['b'], chars.SLOT['o']

    def paint(d, x):
        if d == 'down':
            return W if x in (4, 5, 10, 11) else (O if x in (3, 6, 9, 12) else B)
        if d == 'left':
            return W if x in (3, 4) else (O if x == 5 else B)
        return B
    return _hairline(chars.body_frames(spec), {'down': 4, 'up': 4, 'left': 4}, paint)


def wren_frames(spec):
    """Sister Wren: a young Tidewife in a white veil (the hair slots) with a
    sea-blue band at the brow, not Mother Sallow's grey hood and shawl."""
    C, A = chars.SLOT['c'], chars.SLOT['a']
    frames = _hairline(chars.body_frames(spec), {'down': 4, 'up': 4, 'left': 4},
                       lambda d, x: A if (d == 'down' and x in (7, 8)) else C)
    return frames


def vash_frames(spec):
    """Commodore Vash: a full black beard read as a bandit's mask (sprite
    review r1), so open it at the mouth: a moustache, skin and a 2 px mouth,
    then the beard on the chin and jaw."""
    frames = chars.body_frames(spec)
    sk, S, h = chars.SLOT['s'], chars.SLOT['S'], chars.SLOT['h']
    f = frames
    for i in range(3):                                         # down frames
        px = f[i].px
        for x in range(5, 11):
            if px[9][x] in (h, chars.SLOT['H']):
                px[9][x] = sk
        px[9][7] = S; px[9][8] = S
    for i in range(6, 9):                                      # profile: a gap below the nose
        px = f[i].px
        for x in (3, 4):
            if px[9][x] in (h, chars.SLOT['H']):
                px[9][x] = sk
    return frames


def ambry_frames(spec):
    """Proctor-General Ambry: the yellow cap read as a builder's hard hat, so
    it becomes the tall black scholar's cap of his battle picture with a gold
    band and no brim, and his coat turns crimson by palette 26."""
    frames = chars.body_frames(spec)
    a, A, p_, o = chars.SLOT['a'], chars.SLOT['A'], chars.SLOT['p'], chars.SLOT['o']
    for i, f in enumerate(frames):
        d = ('down', 'up', 'left')[i // 3]
        px = f.px
        for y in range(0, 4):
            for x in range(16):
                if px[y][x] == a:
                    px[y][x] = p_
        for x in range(16):                                     # brim -> gold band, no overhang
            if px[4][x] == A:
                px[4][x] = a
        if d == 'down':
            px[4][1] = 0; px[4][14] = 0; px[4][2] = o; px[4][13] = o
        elif d == 'left':
            px[4][0] = 0; px[4][1] = 0; px[4][2] = o
        else:
            pass
        for x in range(5, 11):                                  # taller crown
            if px[0][x] == o:
                px[0][x] = p_
        for x in range(4, 12):
            if px[0][x] == 0:
                pass
    return frames


CUSTOM_FRAMES = {'vash': vash_frames, 'ambry': ambry_frames, 'teo': teo_frames, 'wren': wren_frames, 'corvane': corvane_frames, 'tamsin': tamsin_frames, 'marine': marine_frames,
                 'hound': hound_frames}


NO_BOB = {'hound'}


def sheet_frames(name, spec):
    """A sheet's 9 frames as they ship: the body (or custom) frames, then the
    1 px walk bob on the step frames (chars.bob) for grown-up bodies."""
    frames = CUSTOM_FRAMES.get(name, chars.body_frames)(spec)
    if name not in NO_BOB and spec.get('body') != 'child':
        for i, f in enumerate(frames):
            if i % 3:
                chars.bob(f)
    return frames


def frame_bytes(canvas):
    """16x24 canvas (palette-local indices 0-15) -> 192 bytes: 3 rows of 2 tiles."""
    out = bytearray()
    for ty in range(3):
        for tx in range(2):
            px = []
            for y in range(8):
                px += canvas.px[ty * 8 + y][tx * 8:tx * 8 + 8]
            out += gfx.encode_tile(px, 4)
    return bytes(out)


def extra_sheets():
    """Non-human field objects drawn by hand: chest, sparkle, boat... (one frame
    repeated to fill 9)."""
    sheets = []
    # treasure chest (palette 1 - Osk's browns/brass): frame 0 closed, frame 3 open
    O, WD, WDD, BD, BDD, WH, IN = 1, 13, 14, 6, 7, 12, 9

    def chest_closed():
        c = Canvas(16, 24)
        c.rect(1, 11, 14, 12, WD)
        c.hline(1, 11, 14, WD)
        c.hline(2, 12, 12, BD)            # lid highlight band
        c.rect(1, 15, 14, 1, WDD)         # lid seam
        c.hline(1, 22, 14, WDD)
        for x in (3, 12):
            c.vline(x, 11, 12, BD)
            c.vline(x + 1, 11, 12, BDD)
        c.rect(6, 14, 4, 4, BD)           # lock plate
        c.hline(6, 17, 4, BDD)
        c.set(7, 15, O); c.set(8, 15, O); c.set(7, 16, O)
        c.set(2, 12, WH)
        c.outline(O)
        return c

    def chest_open():
        c = Canvas(16, 24)
        c.rect(1, 6, 14, 6, WD)           # raised lid seen from the front
        c.hline(1, 6, 14, BD)
        c.hline(1, 11, 14, WDD)
        for x in (3, 12):
            c.vline(x, 6, 6, BD)
        c.rect(2, 12, 12, 4, IN)          # dark interior
        c.set(5, 13, WH); c.set(9, 14, WH); c.set(11, 13, BD)
        c.rect(1, 16, 14, 7, WD)
        c.hline(1, 16, 14, BD)
        c.hline(1, 22, 14, WDD)
        for x in (3, 12):
            c.vline(x, 16, 7, BD)
            c.vline(x + 1, 16, 7, BDD)
        c.rect(6, 16, 4, 3, BD)
        c.outline(O)
        return c
    closed, opened = chest_closed(), chest_open()
    chest = closed
    sheets.append(('chest', 1, [closed, closed, closed, opened, opened, opened, closed, closed, closed]))
    # sparkle / save lantern glow (palette 0 accent)
    glow = Canvas.from_text([
        "................",
        "................",
        "................",
        "................",
        ".......aa.......",
        "......awwa......",
        ".......aa.......",
        "......oooo......",
        ".....oAaaAo.....",
        "....oAawwaAo....",
        "....oawwwwao....",
        "....oawwwwao....",
        "....oAawwaAo....",
        ".....oAaaAo.....",
        "......oooo......",
        ".......oo.......",
        "......oAAo......",
        ".....oAAAAo.....",
        ".....oooooo.....",
        "................",
        "................",
        "................",
        "................",
        "................",
    ], chars.SLOT)
    sheets.append(('lantern', 0, [glow] * 9))
    # the great lamp burning, seen from outside (prologue): drawn over the
    # lamp room of the 'lhn' lighthouse picture; gold (pal 0) or blue (pal 7)
    lamp = Canvas.from_text([
        "................",
        "................",
        "...A.A.AA.A.A...",
        "..AaAaaaaaaAaA..",
        "..Aaaawwwwaaaa..",
        "..aaawwwwwwaaa..",
        "..aawwwwwwwwaa..",
        "..aawwwwwwwwaa..",
        "..aawwwwwwwwaa..",
        "..aaawwwwwwaaa..",
        "..Aaaawwwwaaaa..",
        "..AaAaaaaaaAaA..",
        "...A.A.AA.A.A...",
        "................",
    ] + ["................"] * 10, chars.SLOT)
    sheets.append(('lampglow', 0, [lamp] * 9))
    # a street fire (palette 0, gold): the Veil under the frigate's guns (Ch6 siege)
    fire = Canvas.from_text([
        "................",
        "................",
        ".......a........",
        "......aA........",
        "......aAa...a...",
        "...a.aAwAa..aa..",
        "...aaAwwAa.aAa..",
        "..aAAwwwwAaaAa..",
        "..aAwwwwwwAAAa..",
        "..aAwwwwwwwwAa..",
        "...aAwwwwwwAa...",
        "...aAAwwwwAAa...",
        "....aAAwwAAa....",
        "..oooaAAAAaooo..",
        ".oooooooooooooo.",
        "..oo.oo..oo.oo..",
    ] + ["................"] * 8, chars.SLOT)
    sheets.append(('fire', 0, [fire] * 9))
    sheets.append(('lampglow_blue', 7, [lamp] * 9))
    # stacked cargo crates (palette 1 browns): block a trapdoor until moved
    def crates():
        c = Canvas(16, 24)
        for (x0, y0, w, h) in ((1, 13, 14, 10), (3, 4, 10, 9)):
            c.rect(x0, y0, w, h, WD)
            c.hline(x0, y0, w, BD)
            c.hline(x0, y0 + h - 1, w, WDD)
            c.line(x0, y0 + 1, x0 + w - 1, y0 + h - 2, WDD)
            c.vline(x0, y0, h, WDD)
            c.vline(x0 + w - 1, y0, h, WDD)
        c.set(4, 14, WH)
        c.outline(O)
        return c
    cr = crates()
    sheets.append(('crates', 1, [cr] * 9))
    # a fallen chimney and charred beams across the street (palette 1)
    def rubble():
        c = Canvas(16, 24)
        c.ellipse(8, 20, 7, 3, BDD)
        for (x, y, r) in ((4, 18, 3), (10, 19, 3), (7, 16, 3), (12, 16, 2), (3, 21, 2)):
            c.ellipse(x, y, r, r - 0.6, BD)
            c.set(x - 1, y - 1, WH)
        c.line(1, 13, 14, 19, WDD); c.line(1, 14, 14, 20, WDD)      # a burnt beam across the heap
        c.line(3, 21, 13, 11, WD); c.line(4, 21, 14, 11, WDD)
        c.outline(O)
        return c
    sheets.append(('rubble', 1, [rubble()] * 9))

    # the Hermit King asleep under its hoard: a mound of shells, a bottle and
    # a lantern, with two eyestalks peeking out (palette 1)
    def shell_heap():
        c = Canvas(16, 24)
        c.ellipse(8, 19, 7, 5, WDD)
        c.ellipse(8, 18, 6, 4, WD)
        for (x, y, r) in ((4, 18, 2), (11, 19, 2), (8, 16, 2), (6, 21, 1), (12, 16, 1)):
            c.ellipse(x, y, r, r, BD)
            c.set(x - 1, y - 1, WH)
            c.set(x, y, BDD)
        c.rect(9, 11, 2, 4, IN)           # bottle neck poking out
        c.set(9, 11, WH)
        c.vline(5, 10, 4, BDD)            # eyestalks
        c.vline(7, 9, 5, BDD)
        c.set(5, 9, IN); c.set(7, 8, IN)
        c.set(5, 10, WH); c.set(7, 9, WH)
        c.outline(O)
        return c
    hp_ = shell_heap()
    sheets.append(('shell_heap', 1, [hp_] * 9))

    # Hob's journal lying in the wreck of the hoard: a soaked leather book
    # with a strap and brass clasp, a claw tip beside it (palette 1)
    def journal():
        c = Canvas(16, 24)
        c.rect(3, 13, 10, 8, WDD)         # cover
        c.rect(4, 13, 9, 7, WD)
        c.hline(4, 13, 9, BD)             # top edge catching the light
        c.vline(3, 13, 8, IN)             # spine
        c.rect(12, 14, 1, 6, WH)          # page edges
        c.rect(7, 16, 6, 1, IN)           # strap
        c.set(11, 16, BD); c.set(12, 16, BD)
        c.set(5, 14, WH)
        c.set(13, 21, BDD); c.set(14, 20, BDD); c.set(14, 21, WH)   # claw tip
        c.outline(O)
        return c
    jn = journal()
    sheets.append(('journal', 1, [jn] * 9))

    # a mud crab picking over the dry seabed (palette 12: accent red shell);
    # two leg poses, claws up when it faces you, a side view for walking
    RD, RDD, EY, WT = 13, 14, 10, 12

    def crab(pose, view):
        c = Canvas(16, 24)
        cy = 19
        if view == 'side':
            c.ellipse(8, cy, 5, 2.6, RD)
            c.hline(4, cy - 2, 8, RDD if pose else RD)
            for k, x in enumerate((4, 7, 10)):
                f = (k + pose) % 2
                c.line(x, cy + 2, x - 1 + 2 * f, cy + 4, RDD)
            c.ellipse(3, cy - 1, 1.6, 1.4, RD); c.set(2, cy - 2, WT)      # claw forward
            c.vline(6, cy - 5, 3, RDD); c.set(6, cy - 6, EY)
        else:
            c.ellipse(8, cy, 5.5, 3, RD)
            c.hline(5, cy - 2, 6, WT if view == 'front' else RDD)       # shell shine / back
            for side in (-1, 1):
                for k in range(3):
                    x = 8 + side * (4 + k)
                    lift = (k + pose) % 2
                    c.line(x, cy + 1, x + side, cy + 3 - lift, RDD)
                cx = 8 + side * 6
                up = 2 if pose and view == 'front' else 0
                c.ellipse(cx, cy - 3 - up, 1.8, 1.5, RD); c.set(cx, cy - 4 - up, WT)
            if view == 'front':
                c.vline(6, cy - 5, 2, RDD); c.vline(10, cy - 5, 2, RDD)
                c.set(6, cy - 6, EY); c.set(10, cy - 6, EY)
        c.outline(O)
        return c
    frames = [crab(0, 'front'), crab(1, 'front'), crab(0, 'front'),
              crab(0, 'back'), crab(1, 'back'), crab(0, 'back'),
              crab(0, 'side'), crab(1, 'side'), crab(0, 'side')]
    sheets.append(('crab', 12, frames))

    # the Deep Clock's pendulum bob riding its rod (palette 0 gold): a brass
    # ball with a rod going up out of the frame; frames rock the shine
    def bob(k):
        c = Canvas(16, 24)
        c.rect(7, 0, 2, 10, 14)                      # the rod
        c.set(7, 0, 13)
        c.ellipse(8, 15, 7, 7, 14)
        c.ellipse(8, 15, 6, 6, 13)
        c.ellipse(8 - (1 if k else 0), 13, 3, 3, 12)
        c.set(5 + k, 11, 12)
        c.hline(3, 20, 10, 14)
        c.outline(1)
        return c
    b0, b1 = bob(0), bob(1)
    sheets.append(('bob', 0, [b0, b1, b0, b0, b1, b0, b0, b1, b0]))
    return sheets


def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    data = bytearray()
    table = []
    for name, pal, spec in SHEETS:
        frames = sheet_frames(name, spec)
        frames = frames + emotes.pose_frames(name, frames)     # cutscene poses: frames 9-16 (emotes.py)
        table.append((name, pal, len(data)))
        for f in frames:
            data += frame_bytes(f)
    for name, pal, frames in extra_sheets():
        table.append((name, pal, len(data)))
        for f in frames:
            data += frame_bytes(f)
    open(os.path.join(outdir, 'sprites.chr'), 'wb').write(data)
    pal = bytearray()
    for p in PALETTES:
        pal += gfx.palette_bytes(p)
    open(os.path.join(outdir, 'sprpal.bin'), 'wb').write(pal)
    # sprite data may exceed a bank: split into 32 KB chunks
    banks = (len(data) + 0x7FFF) // 0x8000
    with open(os.path.join(outdir, 'sprites.asm'), 'w') as f:
        f.write('; generated by tools/art/sprites.py\n')
        for i, (name, _, _) in enumerate(table):
            f.write(f'SPR_{name.upper()} = {i}\n')
        f.write(f'SPRITE_BANK0 = $A8\n')
        f.write('.org $A88000\nSpritePalettes:\n .incbin "gfx/sprpal.bin"\n')
        f.write('SpriteSheetTable:\n')
        # pointer to frame 0 of each sheet + palette (sheets never straddle banks)
        layout = []
        bank_used = 32 * len(PALETTES) + 4 * len(table) + 8 * len(table)
        banks = list(SPRITE_BANKS)
        bank = banks.pop(0)
        chunks = []
        cur = bytearray()
        start_bank_off = bank_used
        offsets = {}
        ends = [off for (_, _, off) in table[1:]] + [len(data)]
        for (name, pal, off), end in zip(table, ends):
            size = end - off                     # 9 frames, or 17 with poses
            if bank_used + size > 0x8000:
                chunks.append((bank, cur))
                if not banks:
                    raise SystemExit('sprites: out of sprite banks (SPRITE_BANKS)')
                bank = banks.pop(0)
                bank_used = 0
                cur = bytearray()
            addr = (bank << 16) | (0x8000 + bank_used)
            offsets[name] = addr
            cur += data[off:off + size]
            bank_used += size
        chunks.append((bank, cur))
        for (name, pal, off) in table:
            f.write(f' .dl ${offsets[name]:06X}\n .db {pal}\n')
        # cutscene poses: PoseFrame[sheet*8 + pose] = frame, $FF none (emotes.py)
        f.write('PoseFrame:\n')
        pt = emotes.pose_table([name for (name, _, _) in table])
        for i in range(0, len(pt), 8):
            f.write(' .db ' + ', '.join(f'${v:02X}' for v in pt[i:i + 8]) + '\n')
        for i, (bank, chunk) in enumerate(chunks):
            fn = f'sprites_{i}.chr'
            open(os.path.join(outdir, fn), 'wb').write(chunk)
            if i == 0:
                f.write(f".org ${bank:02X}{0x8000 + 32 * len(PALETTES) + 12 * len(table):04X}\n")
            else:
                f.write(f'.org ${bank:02X}8000\n')
            f.write(f' .incbin "gfx/{fn}"\n')
    return len(table)


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(HERE, '..', '..'))
    n = build(os.path.join(root, 'build', 'gfx'))
    emotes.write_inc(os.path.join(root, 'build', 'gfx', 'poses.inc'))
    print(f'sprites: {n} sheets')
