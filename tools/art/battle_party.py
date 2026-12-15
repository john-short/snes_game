#!/usr/bin/env python3
"""Battle sprites for the four playable characters, painted (style review r1, S1).

Each hero is a painted figure about 38 px tall (3 heads) in a 48x48 frame,
facing left toward the enemies, drawn with the same rules as the painted
enemies (docs/ART_STYLE.md): lit volumes in 3-tone hue-shifted ramps, light
from the upper left, a reflected rim lower right, and a selective outline
(ink on shadow edges, the material's darkest tone on lit edges).

Every pose is a skeleton (pelvis, neck, head and its tilt, elbows and hands,
knees and feet). The body parts are painted along it with painted_ch1.Paint,
so the lying KO pose is just a skeleton laid on the ground. Heroes have their
own 15-colour battle palettes (BATTLE_PAL, not the field sheet palettes);
the same index layout in all four, so PAL_HURT works for every hero:
  1 ink | 2-4 skin (Osk: muzzle and chest) | 5-7 hair (Osk: fur) |
  8-10 coat | 11-12 trousers | 13-14 accent | 15 highlight / steel

Poses (frame index = b_pose):
  0 idle  1 ready  2 wind-up  3 strike  4 cast  5 hurt  6 KO  7 victory
  8 guard 9 weak (kneeling, low HP)  10 idle breath (BtMemberPose alternates
  it with 0 every 32 frames)

Scene light: tint_palettes() blends the hero palettes toward each backdrop's
key colour (bt_backdrop's BattleBgTint table, built by backdrops.py) -- the
blend is done at build time, one set of 4 palettes per backdrop.

Output: build/gfx/battle_party_<hero>.chr (11 frames x 1152 bytes; a frame is
6 rows of 6 tiles, row-major; Mira and Osk in bank $A5 with the tint table and
menu busts, Pell and Tamsin in $AB), build/gfx/battle_party.asm,
build/gfx/battle_party.pal, build/battle_party_preview.png
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import gfx  # noqa: E402
from pixel import Canvas, hexcol  # noqa: E402
from painted_ch1 import Paint as _Paint  # noqa: E402

# Paint.blob's default LIGHT actually lights normals pointing down-right
# (GOTCHAS, "Graphics traps"); the heroes follow the style guide instead:
# lit from the upper left, rim on the lower right.
HERO_LIGHT = (0.62, 0.78)


class Paint(_Paint):
    def _blob(self, cx, cy, rx, ry, ramp, rot=0.0, light=HERO_LIGHT, *a, **kw):
        super()._blob(cx, cy, rx, ry, ramp, rot, light, *a, **kw)

    def finish(self):
        # selective outline gives lit edges the material's darkest tone; on
        # skin that reads as a beard along the face, so lit skin edges take
        # the middle tone instead (battle-party review r1)
        c = super().finish()
        src = c.copy()
        for y in range(c.h):
            for x in range(c.w):
                if src.px[y][x] == SK[0] and (src.get(x - 1, y) == 0 or src.get(x, y - 1) == 0):
                    c.px[y][x] = SK[1]
        return c

W = H = 48
NPOSES = 14
PARTY_BANKS = [0xA5, 0xAB, 0xF1]   # $A5 Mira+Osk poses 0-10, tint, busts; $AB Pell+Tamsin 0-10; $F1 poses 11-13 of all four
FRAME_TILES = 6
FRAME_SIZE = FRAME_TILES * FRAME_TILES * 32

O = 1
SK = [2, 3, 4]
HR = [5, 6, 7]
CO = [8, 9, 10]
TR = [11, 12]
AC = [13, 14]
LT = 15

HEROES = ['mira', 'osk', 'pell', 'tamsin']

# Hue-shifted ramps (shadows toward blue-violet, lights toward warm yellow).
BATTLE_PAL = {
    'mira': ['#181018',
             '#a04c3c', '#e09468', '#f6d0a8',          # skin
             '#5c1c24', '#b0402c', '#e47c4c',          # auburn hair
             '#1c2850', '#3464ac', '#78a8d8',          # sea-blue coat
             '#2c2434', '#5c4c48',                     # trousers, boots
             '#8c4820', '#e0b040',                     # brass
             '#f4ecdc'],
    'osk': ['#181018',
            '#7c7078', '#c4b8a8', '#ece4d0',           # pale muzzle, chest, throat
            '#3a3e58', '#848898', '#c8ccd8',           # grey fur, silvering (r2: bluer shadow, brighter silver)
            '#3e2618', '#785030', '#b4885a',           # brown oilskin (r3: matches his portrait and field coat #785030)
            '#2c2226', '#54444a',                      # trousers (r5: warm dark, so the cool grey fur paws and tail part from them)
            '#5a2418', '#e8a428',                      # harpoon: dark red wood with an amber edge / amber eyes
            '#e8e8f0'],                                # silver muzzle, steel
    'pell': ['#181018',
             '#a85c48', '#eaa880', '#f8dcc0',          # skin
             '#8c6424', '#dcbc58', '#f8eca8',          # blond
             '#183428', '#357048', '#74ac68',          # academy green robe
             '#2c2830', '#5c5048',                     # trousers / boots / satchel
             '#6c4428', '#b48850',                     # wand wood, satchel leather
             '#e8fcf8'],                               # wand light
    'tamsin': ['#181018',
               '#bc735a', '#eab894', '#fadfc4',        # skin (r5: a step lighter so her face reads under the hair)
               '#221e34', '#4a4566', '#8e8ab0',        # black hair, boots (r5: a step lighter, coordinator Dec 15; ART_STYLE 2)
               '#121626', '#364268', '#66738f',        # naval navy (ART_STYLE 2); r7: mid lifted from #2c3550 so the coat reads on dark stages
               '#9c9cb4', '#e8e8e0',                   # white breeches
               '#8c5c1c', '#e8c050',                   # gold
               '#b8283c'],                             # r8: palette 15 = crimson sash (her highlight folds into breeches white)
}


def pal16(name):
    return [(0, 0, 0)] + [hexcol(c) for c in BATTLE_PAL[name]]


# ---------------------------------------------------------------------------
# skeleton
# ---------------------------------------------------------------------------
# Points on the 48x48 canvas. Feet rest on y 46. pel/nk = pelvis and neck base,
# hd = head centre, tilt = head roll (radians, + = forward/down toward the
# enemy), fe/fh = front elbow/hand (the near arm, weapon arm), be/bh = back
# arm, fk/ff = front knee/foot, bk/bf = back leg. w = weapon angle (deg,
# 0 = pointing left, 90 = up) or None to follow the forearm.
BASE = dict(pel=(25, 31), nk=(25, 20), hd=(24, 14), tilt=0.0,
            fe=(21, 26), fh=(18, 30), be=(29, 26), bh=(29, 31),
            fk=(22, 38), ff=(21, 46), bk=(28, 38), bf=(30, 46),
            w=None, eyes='open', mouth=None, tail='rest')


def P(base=None, **kw):
    p = dict(base or BASE)
    p.update(kw)
    return p


def shifted(p, dx, dy):
    q = dict(p)
    for k, v in p.items():
        if isinstance(v, tuple) and len(v) == 2 and k not in ('w',):
            q[k] = (v[0] + dx, v[1] + dy)
    return q


POSES = [
    # 0 idle: weight on both feet, weapon ready low
    P(),
    # 1 ready: lean in, weapon forward
    P(pel=(24, 33), nk=(22, 22), hd=(20, 16), fe=(17, 25), fh=(12, 24), be=(27, 28), bh=(25, 31),
      fk=(18, 39), ff=(14, 46), bk=(29, 40), bf=(34, 46), brow='angry'),
    # 2 wind-up: weapon raised behind the head, body coiled back
    P(pel=(26, 31), nk=(27, 20), hd=(26, 14), tilt=-0.1, fe=(28, 20), fh=(33, 15), be=(31, 26), bh=(33, 29),
      fk=(22, 38), ff=(19, 46), bk=(29, 39), bf=(32, 46), w=125, brow='angry', mouth='grit'),
    # 3 strike: lunge, weapon swept forward and down
    P(pel=(22, 32), nk=(18, 22), hd=(16, 16), tilt=0.15, fe=(13, 25), fh=(8, 28), be=(23, 27), bh=(27, 31),
      fk=(15, 38), ff=(10, 46), bk=(28, 40), bf=(34, 46), w=-25, tail='lash', mouth='shout', brow='angry'),
    # 4 cast: both hands raised forward, chin up
    # (r2: the free hand thrust forward, palm open, a glow at it; the weapon held low behind)
    P(pel=(26, 31), nk=(25, 20), hd=(24, 14), tilt=-0.12, fe=(19, 25), fh=(13, 25), be=(30, 23), bh=(33, 18),
      w=80, mouth='open', glow=True, wb=True, brow='angry'),
    # 5 hurt: knocked back, arms flung, eyes shut
    # (r2: real recoil: whole body thrown back to the right, head back, arms open)
    # (r2c: sold by the silhouette, not the red flash: torso thrown back, head snapped back, back arm flung up
    #  behind, weapon hand dropped low with the blade trailing down, the front foot off the ground.  The front
    #  arm stays below the chin: at chest height it crosses the 3/4 face)
    # (r4, acting pass: both arms flung back behind the body so nothing reaches toward the enemy (the forward arm
    #  read as an attack), head snapped back, front foot kicked up)
    P(pel=(28, 33), nk=(33, 23), hd=(37, 17), tilt=-0.45, fe=(31, 28), fh=(36, 32), be=(39, 24), bh=(44, 20),
      fk=(22, 36), ff=(17, 40), bk=(31, 39), bf=(34, 46), eyes='shut', tail='lash', w=200, mouth='grit',
      brow='pain'),
    # 6 KO: collapsed toward the enemy (r4 acting pass: the flat side-lying slab read as a lump with no head):
    #    propped on the forearms, head hung with the eyes shut, legs out behind, the weapon fallen from the hand
    P(pel=(27, 42), nk=(21, 33), hd=(17, 30), tilt=-0.9, fe=(17, 40), fh=(13, 45), be=(25, 38), bh=(27, 45),
      fk=(33, 40), ff=(40, 45), bk=(31, 44), bf=(39, 46), eyes='shut', tail='flat', w=178, drop=(-4, 1),
      brow='pain'),
    # 7 victory: weapon thrust up
    P(nk=(25, 20), hd=(24, 14), tilt=-0.08, fe=(19, 18), fh=(15, 13), be=(29, 25), bh=(31, 29), w=72,
      fk=(22, 38), ff=(20, 46), bk=(28, 38), bf=(31, 46), tail='lash', mouth='smile', brow='happy'),
    # 8 guard: crouched, forearm across the body, weapon up as a bar
    # (r2: lower, knees bent, the weapon held crosswise in front of the chest with both hands)
    P(pel=(25, 35), nk=(23, 25), hd=(21, 19), tilt=0.15, fe=(20, 31), fh=(17, 27), be=(26, 30), bh=(21, 30),
      fk=(18, 40), ff=(16, 46), bk=(31, 41), bf=(34, 46), w=45, brow='angry', mouth='grit'),
    # 9 weak: down on one knee, head bowed, eyes heavy
    P(pel=(26, 37), nk=(23, 27), hd=(21, 21), tilt=-0.22, fe=(20, 33), fh=(17, 38), be=(28, 32), bh=(27, 38),
      fk=(19, 38), ff=(18, 46), bk=(29, 45), bf=(37, 46), eyes='tired', tail='tuck', w=-70, brow='pain'),
    # 10 breath: built from IDLE in pose_for
    P(),
    # 11 smear (battle party r3): mid-swing between wind-up and strike, the weapon level with the
    #    shoulder and a blur arcing back over the head to where the wind-up held it (smear = that angle).
    #    Frames 11-13 live in bank $F1 (BattlePartyPtr2), the rest in $A5/$AB.
    P(pel=(24, 32), nk=(21, 21), hd=(19, 15), tilt=0.1, fe=(16, 23), fh=(10, 21), be=(27, 26), bh=(29, 30),
      fk=(18, 38), ff=(14, 46), bk=(29, 40), bf=(33, 46), w=5, smear=125, tail='lash', mouth='shout', brow='angry'),
    # 12 follow-through: the swing carried past the target, weapon low in front, weight over the front foot
    P(pel=(21, 33), nk=(16, 24), hd=(13, 19), tilt=0.3, fe=(13, 30), fh=(10, 36), be=(22, 28), bh=(26, 32),
      fk=(14, 39), ff=(9, 46), bk=(29, 41), bf=(35, 46), w=-75, tail='lash', brow='angry'),
    # 13 victory, second beat: built from 7 in pose_for (the weapon pumped down, body dipped, eyes shut)
    P(),
]
NPOSES_MAIN = 11      # poses 0-10 in $A5/$AB; 11-13 in $F1


# Each hero's own stance for idle (merged over pose 0 and the breath frame).
IDLE = {
    'mira': dict(pel=(25, 31), nk=(24, 20), hd=(23, 14), fe=(20, 26), fh=(16, 29), be=(28, 26), bh=(29, 31),
                 fk=(21, 38), ff=(19, 46), bk=(28, 39), bf=(31, 46), w=15),
    'osk': dict(pel=(25, 32), nk=(23, 21), hd=(20, 16), tilt=0.12, fe=(19, 28), fh=(16, 32), be=(28, 27),
                bh=(27, 32), fk=(21, 39), ff=(18, 46), bk=(29, 39), bf=(31, 46), w=28),
    'pell': dict(pel=(25, 31), nk=(25, 20), hd=(24, 14), tilt=-0.05, fe=(20, 26), fh=(16, 28), be=(29, 26),
                 bh=(29, 31), fk=(23, 38), ff=(22, 46), bk=(27, 38), bf=(28, 46), w=35),
    'tamsin': dict(pel=(26, 31), nk=(26, 20), hd=(25, 14), fe=(22, 26), fh=(19, 31), be=(29, 26),
                   bh=(28, 31), fk=(22, 38), ff=(20, 46), bk=(29, 38), bf=(32, 46), w=-40),
}

# Per-hero tweaks for some shared poses (weapon angles that suit the weapon).
POSE_EXTRA = {
    'mira': {12: dict(fe=(16, 30), fh=(12, 32), w=-20),   # r10 follow-through: blade carried on, near level (down read as sheathing)
             4: dict(fe=(20, 25), fh=(16, 23), w=88, wb=False, glow=True),     # r5 cast: blade held upright before her
             13: dict(fe=(22, 24), fh=(26, 21), w=150, eyes='shut', mouth='smile', brow='happy', tilt=0.05),   # sword to the shoulder
             1: dict(fe=(17, 25), fh=(12, 24), w=8)},
    'tamsin': {5: dict(pel=(26, 33), nk=(24, 23), hd=(21, 18), tilt=-0.2, fe=(22, 31), fh=(24, 33), be=(29, 28),
                       bh=(33, 35), fk=(21, 40), ff=(18, 46), bk=(29, 40), bf=(32, 46), wb=True, w=-80,
                       eyes='shut', mouth='grit', brow='pain'),   # r8 hurt: doubled over, a hand to her side
               4: dict(fe=(19, 22), fh=(13, 20), w=-70, wb=True, glow=True, flash=False, tilt=0.1),   # r6b cast: pistol lowered, open palm out with a light
             13: dict(fe=(21, 21), fh=(21, 16), wb=True, w=-70, be=(29, 26), bh=(30, 32), eyes='open', mouth='smile', smoke=False),  # a salute
             11: dict(pel=(26, 32), nk=(25, 21), hd=(24, 15), tilt=0.0, fe=(18, 21), fh=(12, 20), w=5, brow='angry', smear=None,
                      fk=(20, 39), ff=(16, 46), bk=(30, 40), bf=(34, 46)),   # r10b: the arm snapping out to aim (blind r10: a smear read as a pistol-whip)
               12: dict(pel=(28, 32), nk=(29, 21), hd=(29, 15), tilt=-0.25, fe=(21, 23), fh=(14, 18), w=40,
                        fk=(22, 39), ff=(19, 46), bk=(31, 40), bf=(34, 46),   # r9: the whole body rocked back by the recoil
                        smoke=True, mouth=None),                                   # recoil: arm kicked up, smoke
               1: dict(fe=(17, 22), fh=(11, 20), w=0),
               3: dict(pel=(24, 32), nk=(22, 21), hd=(20, 15), tilt=0.05, fe=(15, 22), fh=(9, 22), w=0, flash=True,
                       fk=(17, 39), ff=(13, 46), bk=(30, 40), bf=(35, 46), brow='angry'),   # r9 strike: leaning into the shot
               2: dict(pel=(29, 33), nk=(31, 22), hd=(31, 16), tilt=-0.25, fe=(35, 25), fh=(38, 19), w=98,
                       be=(25, 25), bh=(19, 24), fk=(23, 40), ff=(18, 46), bk=(32, 40), bf=(35, 46),
                       brow='angry', mouth='grit'),   # r7: weight back and low, pistol drawn by the ear, off hand sighting
               # victory: pistol up by the shoulder, smoke curling off it, clear of the face (r3)
               7: dict(fe=(29, 21), fh=(30, 14), w=95, be=(29, 26), bh=(28, 31))},   # r10: no smoke (read as a stray square)
    'pell': {5: dict(pel=(26, 32), nk=(29, 22), hd=(33, 16), tilt=0.3, fe=(26, 32), fh=(24, 30), be=(32, 30),
                     bh=(29, 31), fk=(21, 37), ff=(17, 42), bk=(28, 39), bf=(31, 46), w=-75, eyes='shut',
                     mouth='open', brow='pain'),   # r8 hurt: thrown back, wand clutched to his chest, a foot off the ground
             13: dict(fe=(19, 22), fh=(14, 20), w=40, be=(30, 19), bh=(32, 12), glow=True, eyes='shut', mouth='smile'),   # wand out, fist up
             3: dict(pel=(22, 32), nk=(21, 21), hd=(19, 15), tilt=0.0, fe=(16, 23), fh=(10, 22), w=20, smear=75),
             11: dict(smear=150),
             12: dict(fe=(14, 31), fh=(10, 35), w=-60), 1: dict(fe=(18, 24), fh=(13, 25), w=15),
             4: dict(fe=(21, 17), fh=(20, 9), w=92, be=(28, 18), bh=(26, 11), glow=True, wb=False, tilt=0.3, mouth='open'),   # r6b cast: wand raised high, both arms up, chin up
             8: dict(fe=(21, 29), fh=(18, 26), be=(26, 29), bh=(23, 27), w=62),
             7: dict(fe=(27, 17), fh=(29, 10), w=95)},       # r3: wand raised behind the head, clear of the face
    'osk': {5: dict(pel=(27, 33), nk=(23, 25), hd=(18, 22), tilt=-0.3, fe=(24, 31), fh=(22, 35), be=(29, 29),
                    bh=(27, 34), fk=(22, 39), ff=(19, 46), bk=(31, 40), bf=(34, 46), w=-60, tail='tuck',
                    eyes='shut', mouth='grit', brow='pain'),   # r8 hurt: doubles over the blow, harpoon across, muzzle still toward the foe
            13: dict(fe=(32, 26), fh=(35, 21), w=95, wb=False, tilt=0.15, eyes='shut', mouth='open'),   # r10: harpoon hoisted high behind the head, a howl (r9: too like the planted beat)
             11: dict(pel=(23, 32), nk=(19, 22), hd=(16, 17), tilt=0.15, fe=(19, 26), fh=(15, 27), w=-8,
                      fk=(17, 39), ff=(13, 46), bk=(29, 40), bf=(33, 46), smear=None, streak=1),   # r7: lunging thrust, a wake behind the head
            12: dict(pel=(20, 34), nk=(16, 24), hd=(13, 19), tilt=0.1, fe=(15, 28), fh=(11, 30), w=-7, tail='lash',
                     fk=(14, 40), ff=(9, 46), bk=(28, 41), bf=(35, 46)),   # r10b follow-through: overshoot, shaft level past the strike (a dropped tip read as tripping)
            3: dict(pel=(20, 33), nk=(16, 23), hd=(13, 18), tilt=0.15, fe=(15, 26), fh=(11, 27), w=-5,
                    fk=(13, 39), ff=(8, 46), bk=(28, 41), bf=(36, 46)),   # r9 strike: full extension, deep lunge
            1: dict(fe=(18, 25), fh=(13, 27), w=10),
            2: dict(pel=(31, 35), nk=(32, 25), hd=(30, 19), tilt=0.1, fe=(37, 29), fh=(41, 31), w=12, be=(25, 28),
                   bh=(20, 27), fk=(21, 41), ff=(15, 46), bk=(34, 41), bf=(38, 46), tail='lash', brow='angry',
                   mouth='grit'),   # r10 wind-up: harpoon drawn right back past the hip, body coiled back, off hand aiming
            # victory: the harpoon planted upright at his side, muzzle raised (r3: each hero their own)
            7: dict(fe=(20, 29), fh=(15, 27), be=(30, 27), bh=(33, 32), wb=True, w=90, tilt=0.1, mouth='open'),   # r8: fist raised, harpoon planted behind (r8c: a high tilt squashed the muzzle)
            4: dict(wb=True, w=90),   # r5 cast: harpoon planted in the back hand, palm out
            6: dict(pel=(28, 42), nk=(20, 36), hd=(15, 36), fe=(16, 42), fh=(11, 46), be=(25, 40), bh=(28, 46),
                    fk=(34, 41), ff=(41, 45), bk=(32, 44), bf=(40, 46), tilt=-1.1),   # lower: propped he read as a resting dog
            9: dict(fe=(20, 31), fh=(17, 30), w=95), 8: dict(fe=(21, 28), fh=(18, 25), be=(26, 28), bh=(24, 26), w=60)},
}


# r11 targeted asks (blind r3-r10), each A/B tested before it ships; keyed by ask so a loser can be dropped whole
_W = dict(pel=(27, 39), nk=(22, 30), hd=(18, 25), tilt=-0.4, fe=(19, 31), fh=(15, 34), w=-90, be=(25, 34),
          bh=(21, 37), fk=(19, 40), ff=(16, 46), bk=(30, 46), bf=(38, 46), eyes='shut', brow='pain')
_HURT = dict(pel=(28, 33), nk=(32, 23), hd=(35, 17), tilt=0.35, fe=(26, 29), fh=(21, 31), be=(35, 28), bh=(39, 31),
             fk=(22, 39), ff=(18, 46), bk=(31, 40), bf=(34, 46), eyes='shut', mouth='open', brow='pain')
R11 = {
    'follow': {   # 12: the swing carries past the strike, weight deeper on the front foot
        'mira': {12: dict(pel=(19, 35), nk=(14, 26), hd=(11, 21), tilt=0.3, fe=(13, 32), fh=(8, 36), w=-35,
                          fk=(12, 40), ff=(6, 46), bk=(29, 42), bf=(37, 46))},
        'osk': {12: dict(pel=(18, 35), nk=(14, 26), hd=(11, 21), tilt=0.1, fe=(14, 29), fh=(11, 31), w=-10,
                         fk=(11, 40), ff=(5, 46), bk=(27, 42), bf=(36, 46))},
        'pell': {12: dict(pel=(19, 35), nk=(14, 26), hd=(11, 21), tilt=0.3, fe=(12, 33), fh=(8, 37), w=-50,
                          fk=(12, 40), ff=(6, 46), bk=(29, 42), bf=(37, 46))},
        'tamsin': {12: dict(pel=(30, 32), nk=(32, 21), hd=(33, 15), tilt=-0.35, fe=(24, 20), fh=(18, 15), w=55,
                            fk=(22, 39), ff=(19, 46), bk=(33, 40), bf=(36, 46))},
    },
    'hurt': {     # 5: thrown back, chin up, face clear, arms flung (no arm over the face)
        'mira': {5: dict(_HURT, w=200)},
        'osk': {5: dict(_HURT, w=-30, tail='tuck')},
        'pell': {5: dict(_HURT, w=-40)},
        'tamsin': {5: dict(_HURT, w=-60, tilt=0.15)},
    },
    'states': {   # 4 cast = palm out with the light, weapon held back; 9 weak = one knee down, head hung
        'mira': {4: dict(wb=True, w=-60, fe=(18, 22), fh=(12, 20), be=(29, 27), bh=(30, 32), tilt=0.15, glow=True),
                 9: dict(_W)},
        'osk': {9: dict(_W, w=95, fh=(15, 32))},
        'pell': {9: dict(_W)},
        'tamsin': {9: dict(_W, w=-80)},
    },
}
R11['motion'] = {'tamsin': {11: dict(lines=1)}}
R11['pain'] = {n: {5: dict(tilt=0.15, eyes='shut', mouth='open', brow='pain')} for n in ('mira', 'osk', 'pell')}
R11['pain']['tamsin'] = {5: dict(tilt=0.1, eyes='shut', mouth='open', brow='pain')}
R11['tamsin'] = {'tamsin': {5: dict(be=(35, 25), bh=(40, 23), fe=(25, 30), fh=(20, 33)),
                            9: dict(pel=(28, 38), nk=(25, 29), hd=(22, 23), tilt=-0.3, fe=(21, 32), fh=(17, 34),
                                    be=(29, 33), bh=(26, 37))}}
R11['offline'] = {'mira': {5: dict(w=-110)}, 'osk': {5: dict(w=110)}, 'pell': {5: dict(w=-110)},
                  'tamsin': {5: dict(w=-100)}}     # r13: weapons knocked off the enemy line in hurt
R11['sweat'] = {n: {5: dict(sweat=1)} for n in ('mira', 'osk', 'pell', 'tamsin')}
R11['oskatk'] = {'osk': {   # r14: a real harpoon arc, coiled low, unwinding, thrust up through the strike
    2: dict(pel=(31, 35), nk=(32, 25), hd=(29, 19), tilt=0.0, fe=(36, 30), fh=(38, 33), w=-25, be=(26, 30),
            bh=(22, 32), fk=(22, 41), ff=(16, 46), bk=(34, 41), bf=(38, 46), tail='lash', brow='angry', mouth='grit'),
    11: dict(pel=(24, 33), nk=(21, 23), hd=(18, 18), tilt=0.1, fe=(23, 28), fh=(19, 29), w=-8,
             fk=(17, 40), ff=(12, 46), bk=(30, 41), bf=(36, 46)),
    3: dict(pel=(20, 33), nk=(16, 23), hd=(13, 18), tilt=0.15, fe=(15, 25), fh=(11, 24), w=12,
            fk=(12, 39), ff=(6, 46), bk=(28, 41), bf=(37, 46)),
    12: dict(pel=(19, 34), nk=(14, 24), hd=(11, 19), tilt=0.2, fe=(14, 23), fh=(11, 21), w=25,
             fk=(11, 40), ff=(5, 46), bk=(28, 42), bf=(37, 46), tail='lash')}}
R11['tamatk'] = {'tamsin': {   # r14: drawn from the hip, the body turning into a bladed stance
    2: dict(pel=(28, 33), nk=(29, 22), hd=(28, 16), tilt=0.05, fe=(30, 28), fh=(27, 33), w=-80, be=(23, 27),
            bh=(19, 29), fk=(22, 40), ff=(17, 46), bk=(32, 40), bf=(36, 46), brow='angry', mouth='grit'),
    11: dict(pel=(26, 32), nk=(25, 22), hd=(23, 16), fe=(20, 23), fh=(14, 24), w=-20, lines=1),
    3: dict(pel=(23, 32), nk=(21, 21), hd=(19, 15), fe=(15, 22), fh=(11, 22), w=0, be=(27, 24), bh=(31, 27))}}
R11['vic'] = {
    'osk': {7: dict(pel=(26, 36), nk=(24, 27), hd=(21, 21), tilt=0.2, fe=(17, 31), fh=(11, 29), be=(30, 29),
                    bh=(32, 33), wb=True, w=90, eyes='shut', mouth='grit', brow='happy'),     # a fist pump, crouched
            13: dict(pel=(25, 31), nk=(25, 20), hd=(23, 14), tilt=0.3, fe=(30, 23), fh=(33, 21), w=95, wb=False,
                     be=(19, 24), bh=(15, 22), fk=(22, 36), ff=(19, 41), bk=(30, 37), bf=(32, 42),
                     eyes='shut', mouth='open')},                                              # a leap and a howl
    'tamsin': {7: dict(fe=(22, 27), fh=(20, 31), w=-90, be=(31, 27), bh=(29, 32), tilt=0.1, mouth='smile',
                       smoke=True),                                                            # pistol down, smoking
               13: dict(fe=(18, 22), fh=(14, 17), w=80, wb=False, be=(30, 27), bh=(28, 32), tilt=0.25,
                        mouth='open', eyes='shut', smoke=False,
                        fk=(21, 36), ff=(18, 41), bk=(29, 37), bf=(32, 42))}}                  # pistol up, a jump
# r15 (blind 3D A/B: the 10 px pistol held low read as a sword or a club at real size): an 8 px barrel, and at
# idle she carries it raised at the chest, muzzle up and forward
R11['grip'] = {'tamsin': {0: dict(fe=(22, 28), fh=(16, 27), w=78)}}
_OFF = os.environ.get('R11_OFF', '').split(',')
R14_RIM = 'rim' not in _OFF            # r14: back-light rim on Tamsin and Mira
R14_PISTOL = 'pistol' not in _OFF      # r14: a longer pistol (10 px; r15: 8 px, flag 'short')
R15_SHORT = 'short' not in _OFF
R11_ON = tuple(a for a in ('follow', 'hurt', 'states', 'motion', 'pain', 'tamsin', 'offline', 'sweat',
                            'oskatk', 'tamatk', 'vic', 'grip')
               if a not in os.environ.get('R11_OFF', '').split(','))   # R11_OFF=ask,... : A/B builds only

# ---------------------------------------------------------------------------
# geometry helpers
# ---------------------------------------------------------------------------
def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    return dx / L, dy / L


def add(a, u, k):
    return (a[0] + u[0] * k, a[1] + u[1] * k)


class Hero:
    """Draws one hero in one pose."""
    def __init__(self, name, p, pose_i):
        self.name = name
        self.p = p
        self.pi = pose_i
        self.paint = Paint(W, H, [SK, HR, CO, TR, AC])
        big = name == 'osk'
        self.big = big
        self.brow = HR[0]
        u = unit(p['pel'], p['nk'])            # up the spine
        self.up = u
        self.side = (-u[1], u[0])              # toward the back (right when upright)
        sw = 3.6 if big else 2.6               # half shoulder span
        hw = 2.4 if big else 1.8
        nk, pel = p['nk'], p['pel']
        self.fs = add(add(nk, self.side, -sw * 0.6), u, -1.5)   # front shoulder
        self.bs = add(add(nk, self.side, sw), u, -1.5)          # back shoulder
        self.fhip = add(pel, self.side, -hw)
        self.bhip = add(pel, self.side, hw)

    # head-local transform: dx < 0 is the face side (toward the enemy)
    def H(self, dx, dy):
        t = self.p['tilt']
        c, s = math.cos(t), math.sin(t)
        hx, hy = self.p['hd']
        return (hx + dx * c - dy * s, hy + dx * s + dy * c)

    def hset(self, dx, dy, col):
        x, y = self.H(dx, dy)
        self.paint.set(x, y, col)

    def hblob(self, dx, dy, rx, ry, ramp, rot=0.0, **kw):
        x, y = self.H(dx, dy)
        self.paint.blob(x, y, rx, ry, ramp, rot=rot + self.p['tilt'], **kw)

    def hpoly(self, pts, col):
        self.paint.poly([self.H(*q) for q in pts], col)


# ---------------------------------------------------------------------------
# body parts
# ---------------------------------------------------------------------------
def leg(h, hip, knee, foot, back, trouser, boot, r0=2.7, digi=False):
    pt = h.paint
    tr = trouser if not back else [trouser[0]] * 2 + [trouser[-1]] if len(trouser) == 2 else trouser[:2]
    tr = [trouser[0], trouser[0], trouser[-1]] if back else trouser
    bt = [boot[0], boot[0], boot[-1]] if back else boot
    if digi:
        # Varrin hind leg: thigh to the knee, shin back to a raised hock, then the long foot
        hock = (foot[0] + 3, foot[1] - 4)
        pt.tube([hip, knee], r0, r0 - 0.5, tr)
        pt.tube([knee, hock], r0 - 0.6, 1.6, tr)
        pt.tube([hock, (foot[0] + 1, foot[1] - 1)], 1.6, 1.5, [HR[0], HR[0], HR[1]] if back else HR)
        pt.blob(foot[0] - 0.5, foot[1] - 0.8, 2.8, 1.5, [HR[0], HR[0], HR[1]] if back else HR)
        for k in (0, 2):                                    # claws
            pt.set(foot[0] - 3 + k * 0.0, foot[1] - 0.3 - k * 0.5, O)
        return
    pt.tube([hip, knee], r0, r0 - 0.4, tr)
    kx, ky = knee
    ux, uy = unit(knee, foot)
    boot_top = add(knee, (ux, uy), 3.0)
    pt.tube([knee, boot_top], r0 - 0.4, r0 - 0.6, tr)
    pt.tube([boot_top, (foot[0], foot[1] - 1.5)], r0 - 0.4, r0 - 0.5, bt)
    pt.blob(foot[0] - 1.2, foot[1] - 1.0, 3.0, 1.6, bt)       # boot foot, toe to the left


def arm(h, sh, elbow, hand, back, sleeve, skin, r0=2.2, fist=1.7, cuff=None):
    pt = h.paint
    sl = [sleeve[0], sleeve[0], sleeve[1]] if back else sleeve
    sk = [skin[0], skin[0], skin[1]] if back else skin
    pt.tube([sh, elbow], r0, r0 - 0.3, sl)
    wrist = add(hand, unit(hand, elbow), 1.4)
    pt.tube([elbow, wrist], r0 - 0.3, r0 - 0.6, sl)
    if cuff:
        x, y = wrist
        pt.blob(x, y, r0 - 0.5, r0 - 0.5, cuff)
    pt.blob(hand[0], hand[1], fist, fist, sk)


def torso(h, ramp, top_r, bot_r, rim=None):
    p = h.p
    h.paint.tube([add(p['nk'], h.up, -0.5), add(p['pel'], h.up, 1.0)], top_r, bot_r, ramp, rim=rim)


def coat_skirt(h, ramp, length, flare, front=True, back=True, hem=None):
    """Coat tails / robe below the belt: a trapezoid hanging from the hips along
    the body axis, banded by x (lit side left)."""
    p = h.p
    u = h.up
    d = (-u[0], -u[1])                       # down the body
    s = h.side
    w0 = 3.4 if not h.big else 4.4
    top_f = add(p['pel'], s, -w0)
    top_b = add(p['pel'], s, w0)
    bot_f = add(add(p['pel'], d, length), s, -w0 - flare * (1 if front else 0.2))
    bot_b = add(add(p['pel'], d, length), s, w0 + flare)
    cx = p['pel'][0]

    def col(x, y):
        rel = (x - cx) / (w0 + flare + 0.1)
        if rel < -0.35:
            return ramp[2]
        if rel < 0.35:
            return ramp[1]
        return ramp[0]
    h.paint.poly([top_f, top_b, bot_b, bot_f], col)
    if hem:
        h.paint.line(bot_f[0], bot_f[1] - 0.5, bot_b[0], bot_b[1] - 0.5, hem)


def eye(h, dx, dy, iris, closed=None):
    if closed == 'shut':
        h.hset(dx, dy + 1, O)
        h.hset(dx + 1, dy + 1, O)
        return
    if closed == 'tired':
        h.hset(dx, dy + 1, O)
        h.hset(dx + 1, dy + 1, O)
        h.hset(dx, dy, SK[0])
        h.hset(dx + 1, dy, SK[0])
        return
    h.hset(dx, dy, LT)                   # catchlight top-left
    h.hset(dx + 1, dy, iris)
    h.hset(dx, dy + 1, iris)
    h.hset(dx + 1, dy + 1, O)


def human_face(h):
    """Head volume for a person in three-quarter view facing left (the
    features go on after the hair: face_features)."""
    p = h.p
    h.hblob(0, 0.2, 5.2, 5.8, SK, rim=SK[1])
    h.hblob(-3.0, 2.6, 2.8, 2.6, [SK[1], SK[2], SK[2]])     # cheek and jaw forward, in the light
    h.hset(-2.0, 5.2, SK[0]); h.hset(-1.0, 5.0, SK[0])     # shadow under the chin only
    nx, ny = h.H(0.8, 5.5)
    h.paint.tube([(nx, ny), p['nk']], 1.9, 2.1, [SK[0], SK[0], SK[1]])


def face_features(h, iris=None):
    p = h.p
    iris = iris or O
    st = p['eyes'] if p['eyes'] != 'open' else None
    h.hset(-4.6, -1.2, h.brow)                                    # brows
    h.hset(-1.6, -1.4, h.brow); h.hset(-0.6, -1.4, h.brow)
    if st:                                                 # far eye: 1 px wide (three-quarter view)
        h.hset(-4.3, 1, O)
    else:
        h.hset(-4.3, 0, iris); h.hset(-4.3, 1, O)
    eye(h, -1.4, 0, iris, st)
    h.hset(-6.0, 2.2, SK[1])                               # nose tip
    m = p.get('mouth')
    if m == 'open':
        h.hset(-4.4, 4.2, O); h.hset(-3.4, 4.2, O); h.hset(-4.0, 5.0, SK[0])
    elif m == 'smile':
        h.hset(-4.8, 3.8, SK[0]); h.hset(-3.8, 4.3, O); h.hset(-2.8, 4.0, SK[0])
    else:
        h.hset(-4.2, 4.2, SK[0]); h.hset(-3.2, 4.2, SK[0])
    h.hset(-1.0, 3.2, SK[2])                               # cheek light


# ---------------------------------------------------------------------------
# weapons
# ---------------------------------------------------------------------------
def weapon_dir(h):
    p = h.p
    if p['w'] is None:
        return unit(p['fe'], p['fh'])
    a = math.radians(p['w'])
    return (-math.cos(a), -math.sin(a))


def ray(pt, start, u, a, b, col, width=1, side=None, col2=None):
    for k in range(int(a * 2), int(b * 2) + 1):
        x, y = add(start, u, k / 2)
        pt.set(x, y, col)
        if width > 1 and side is not None:
            pt.set(x + side[0], y + side[1], col2 if col2 is not None else col)


def draw_weapon(h, kind):
    pt = h.paint
    u = weapon_dir(h)
    hand = h.p['fh']
    perp = (u[1], -u[0])                    # 'upper' side of the blade for a left-pointing weapon
    if perp[1] > 0:
        perp = (-perp[0], -perp[1])
    if kind == 'cutlass':
        guard = add(hand, u, 1.6)
        ray(pt, hand, u, -2.5, 0.5, AC[0])                             # grip and pommel
        pt.set(*add(hand, u, -3.0), AC[1])
        for k in (-1.5, -0.5, 0.5, 1.5):                               # brass guard
            pt.set(*add(guard, perp, k), AC[1] if k < 0 else AC[0])
        ray(pt, guard, u, 1, 11, LT, 2, (round(-perp[0]), round(-perp[1])), CO[2])  # blade, lit edge up
        pt.set(*add(guard, u, 11.5), CO[2])
    elif kind == 'harpoon':
        ray(pt, hand, u, -9, 11, AC[0], 2, (round(perp[0]), round(perp[1])), AC[1])
        tip = add(hand, u, 11)
        ray(pt, tip, u, 0.5, 5, LT, 2, (round(-perp[0]), round(-perp[1])), HR[1])   # iron head
        pt.set(*add(add(tip, u, 2.5), perp, 2), LT)                   # barbs swept back
        pt.set(*add(add(tip, u, 1.5), perp, 2.5), HR[1])
        pt.set(*add(add(tip, u, 2.5), perp, -2), HR[1])
        pt.set(*add(add(tip, u, 1.5), perp, -2.5), HR[0])
        pt.set(*add(hand, u, -9.5), HR[2])                            # rope ring at the butt
    elif kind == 'wand':
        ray(pt, hand, u, -1.5, 7, AC[0], 2, (round(perp[0]), round(perp[1])), AC[1])
        tip = add(hand, u, 8.5)
        pt.blob(tip[0], tip[1], 1.6, 1.6, [CO[2], LT, LT])            # sea-glass light
        pt.set(tip[0] - 2, tip[1] - 2, LT)
        pt.set(tip[0] + 2, tip[1] - 2, CO[2])
    elif kind == 'pistol':
        ray(pt, hand, u, 0.5, 6.0, CO[2], 2, (round(-perp[0]), round(-perp[1])), HR[2])  # steel barrel
        pt.set(*add(hand, u, 6.5), O)                                  # muzzle
        lock = add(hand, u, 1.5)
        pt.set(*add(lock, perp, 1), AC[1])                             # brass lock
        pt.set(*add(lock, perp, 2), AC[0])
        ray(pt, hand, (-u[0] * 0.4 - perp[0] * 0.9, -u[1] * 0.4 - perp[1] * 0.9), 0, 3, AC[0])  # stock
    h.paint.c = h.paint.c


# ---------------------------------------------------------------------------
# heroes
# ---------------------------------------------------------------------------
def draw_mira(h):
    p, pt = h.p, h.paint
    # long auburn hair behind (ponytail swings back)
    sway = {3: 3, 5: -2, 2: 2, 6: 0}.get(h.pi, 0)
    tx, ty = h.H(4, -1)
    pt.tube([(tx, ty), (tx + 3, ty + 4 - sway * 0.3), (tx + 5 + sway, ty + 9)], 2.6, 1.4, HR)
    arm(h, h.bs, p['be'], p['bh'], True, CO, SK, cuff=[AC[0], AC[0], AC[1]])
    leg(h, h.bhip, p['bk'], p['bf'], True, TR, [TR[0], TR[0], TR[1]])
    coat_skirt(h, CO, 9, 1.5, hem=CO[0])
    leg(h, h.fhip, p['fk'], p['ff'], False, TR, [TR[0], TR[1], TR[1]])
    torso(h, CO, 4.2, 3.6, rim=CO[1])
    # belt and buttons
    bx, by = add(p['pel'], h.up, 1.5)
    pt.tube([add((bx, by), h.side, -4), add((bx, by), h.side, 3.5)], 1.0, 1.0, [TR[0], TR[0], TR[1]])
    pt.set(*add((bx, by), h.side, -2.5), AC[1])
    for k in (4.5, 7.5):
        pt.set(*add(add(p['pel'], h.up, k), h.side, -2.6), AC[1])
    # collar
    cx, cy = add(p['nk'], h.up, -0.5)
    pt.blob(cx - 0.5, cy, 3.4, 1.6, CO)
    human_face(h)
    # lantern pin on the collar
    pt.set(*add(add(p['nk'], h.up, -2.5), h.side, -3), AC[1])
    # hair: crown, side lock and fringe
    h.hblob(1.4, -3.2, 5.0, 3.6, HR, rot=0.25)
    h.hpoly([(-5.6, -3.2), (-1, -6.8), (0.5, -2.8), (-2.5, -2.4), (-4.8, -1.8)], HR[1])   # fringe
    h.hpoly([(-5.2, -3.2), (-2.5, -5.8), (-2, -4.2), (-4.4, -2.6)], HR[2])
    h.hpoly([(1, -3), (5.5, -2), (5.5, 4), (3, 6), (1.5, 2)], HR[0])               # hair over the ear
    h.hpoly([(1.5, -3), (4, -2.6), (3, 1), (1.8, 0)], HR[1])
    face_features(h, iris=CO[0])
    draw_weapon(h, 'cutlass')
    arm(h, h.fs, p['fe'], p['fh'], False, CO, SK, cuff=[AC[0], AC[1], AC[1]])


def draw_osk(h):
    p, pt = h.p, h.paint
    # bushy tail out behind the hip
    base = add(p['pel'], h.side, 4)
    mode = p.get('tail', 'rest')
    if mode == 'lash':
        path = [base, (base[0] + 5, base[1] - 2), (base[0] + 10, base[1] - 5), (base[0] + 14, base[1] - 6)]
    elif mode == 'tuck':
        path = [base, (base[0] + 3, base[1] + 4), (base[0] + 3, base[1] + 9)]
    elif mode == 'flat':
        path = [base, (base[0] + 4, base[1] - 1), (base[0] + 8, base[1] - 3)]
    else:
        path = [base, (base[0] + 5, base[1] + 1), (base[0] + 10, base[1] + 3), (base[0] + 13, base[1] + 8)]
    pt.tube(path, 1.5, 2.0, HR)
    ex, ey = path[-1]
    pt.blob(ex, ey, 1.4, 1.4, [HR[1], HR[2], LT])                    # pale tip
    arm(h, h.bs, p['be'], p['bh'], True, CO, HR, r0=2.6, fist=2.0, cuff=[HR[0], HR[0], HR[1]])
    leg(h, h.bhip, p['bk'], p['bf'], True, TR, TR, r0=3.1, digi=True)
    coat_skirt(h, CO, 7, 1.0, hem=CO[0])
    leg(h, h.fhip, p['fk'], p['ff'], False, TR, TR, r0=3.1, digi=True)
    torso(h, CO, 5.4, 4.4, rim=CO[1])
    # pale chest fur in the open collar
    cx, cy = add(add(p['nk'], h.up, -2.5), h.side, -2)
    pt.blob(cx, cy, 2.4, 3.0, SK)
    # oilskin seams and a knife belt
    bx, by = add(p['pel'], h.up, 1.5)
    pt.tube([add((bx, by), h.side, -5), add((bx, by), h.side, 4.5)], 1.1, 1.1, [TR[0], TR[0], TR[1]])
    pt.set(*add((bx, by), h.side, -1), AC[1])
    pt.set(*add((bx, by), h.side, 0), AC[0])
    # shoulder fur ruff
    rx, ry = add(p['nk'], h.up, -0.5)
    pt.blob(rx + 0.5, ry, 4.2, 2.2, HR)
    # --- wolf head ---
    flat = p['eyes'] != 'open'
    # ears (behind the skull): near ear notched
    if not flat:
        h.hpoly([(1.0, -3.5), (3.6, -10.5), (5.6, -3.0)], HR[0])       # far ear
        h.hpoly([(-2.5, -4.0), (-1.4, -11.0), (2.6, -4.2)], HR[1])     # near ear
        h.hpoly([(-1.6, -5.2), (-1.2, -9.0), (0.8, -5.2)], SK[0])      # inner ear
        h.hset(-1.4, -11.0, HR[2])
        h.hset(0.6, -8.6, 0); h.hset(1.2, -8.0, 0); h.hset(0.6, -8.0, 0)   # the notch, cut in the back edge
    else:
        h.hpoly([(0.5, -3.0), (7.0, -5.5), (5.0, -1.5)], HR[0])        # ears laid flat
        h.hpoly([(-1.5, -3.6), (5.5, -6.8), (3.0, -2.2)], HR[1])
    h.hblob(0.5, -0.4, 4.8, 4.8, HR, rim=HR[1])                        # skull, a stop above the eye
    h.hblob(-2.6, -1.8, 2.2, 1.6, HR)                                  # brow ridge
    h.hblob(2.6, 3.2, 3.6, 3.0, [HR[1], HR[2], LT])                    # silver cheek ruff
    # muzzle: tapered, forward and a little down; silver chin underneath
    h.hpoly([(-2.5, -0.6), (-8.2, 0.4), (-8.6, 1.6), (-7.5, 2.6), (-2.5, 3.4)], HR[1])
    h.hpoly([(-2.5, -0.6), (-7.6, 0.3), (-5.0, 1.0), (-2.5, 1.0)], HR[2])   # lit bridge
    h.hpoly([(-7.4, 2.4), (-2.5, 3.2), (-2.5, 4.4), (-5.5, 3.8)], [LT, SK[2]][0])   # silver chin
    h.hset(-8.8, 0.6, O)                                               # nose
    h.hset(-8.8, 1.4, O)
    h.hset(-8.2, 0.2, LT)
    if p.get('mouth') == 'open':
        for k in range(4):
            h.hset(-7.6 + k, 2.6 + k * 0.15, O)
        h.hset(-6.6, 3.4, LT)                                          # fang
    else:
        for k in range(3):
            h.hset(-7.2 + k, 2.4 + k * 0.2, HR[0])
    if p['eyes'] == 'open':                                            # amber eye, 2x2 with a lit pixel
        h.hset(-3.4, -0.6, AC[1]); h.hset(-2.4, -0.6, AC[1]); h.hset(-3.4, 0.4, AC[0]); h.hset(-2.4, 0.4, O)
        h.hset(-3.4, -0.6, LT)
        h.hset(-3.4, -1.6, HR[0]); h.hset(-2.4, -1.6, HR[0])
    else:
        h.hset(-3.4, 0.0, O); h.hset(-2.4, -0.2, O)
    draw_weapon(h, 'harpoon')
    arm(h, h.fs, p['fe'], p['fh'], False, CO, HR, r0=2.6, fist=2.0, cuff=[HR[0], HR[1], HR[1]])


def draw_pell(h):
    p, pt = h.p, h.paint
    # satchel on the back hip
    sx, sy = add(add(p['pel'], h.side, 4.5), h.up, 1)
    pt.blob(sx, sy, 2.6, 3.0, [TR[0], TR[0], AC[1]])
    arm(h, h.bs, p['be'], p['bh'], True, CO, SK, r0=2.3)
    leg(h, h.bhip, p['bk'], p['bf'], True, TR, [TR[0], TR[0], TR[1]], r0=2.3)
    leg(h, h.fhip, p['fk'], p['ff'], False, TR, [TR[0], TR[1], TR[1]], r0=2.3)
    coat_skirt(h, CO, 11, 2.8, hem=AC[1])                              # academy robe to the shins
    torso(h, CO, 3.8, 3.6, rim=CO[1])
    # satchel strap across the chest, sash
    a = add(add(p['nk'], h.up, -1), h.side, 2.5)
    b = add(add(p['pel'], h.up, 2), h.side, -3)
    pt.line(a[0], a[1], b[0], b[1], AC[0])
    bx, by = add(p['pel'], h.up, 1.5)
    pt.tube([add((bx, by), h.side, -3.5), add((bx, by), h.side, 3.5)], 0.9, 0.9, [AC[0], AC[1], AC[1]])
    # high collar
    cx, cy = add(p['nk'], h.up, -0.3)
    pt.blob(cx - 0.3, cy, 3.0, 1.5, CO)
    human_face(h)
    # spiky blond hair
    h.hblob(0.8, -2.8, 5.4, 3.8, HR, rot=0.1)
    for (bx_, by_, tx_, ty_) in ((-5, -2, -7.5, -3.5), (-2.5, -5, -4, -7.5), (1, -5.5, 2, -8),
                                 (4.5, -3, 7, -4), (4, 1, 6, 2)):
        h.hpoly([(bx_ - 1.6, by_ + 0.5), (tx_, ty_), (bx_ + 1.6, by_ + 0.8)], HR[1] if ty_ < -6 else HR[0])
    h.hpoly([(-6, -2.5), (-2, -6.0), (-1, -3), (-4.5, -1.2)], HR[2])
    h.hset(-3, -7, HR[2]); h.hset(1, -7.5, HR[2])
    face_features(h, iris=CO[0])
    draw_weapon(h, 'wand')
    arm(h, h.fs, p['fe'], p['fh'], False, CO, SK, r0=2.3)


def draw_tamsin(h):
    p, pt = h.p, h.paint
    arm(h, h.bs, p['be'], p['bh'], True, CO, SK, cuff=[LT, LT, LT])
    WB = [TR[0], TR[1], TR[1], TR[1]]
    BOOT = [HR[0], HR[1], HR[2]]
    leg(h, h.bhip, p['bk'], p['bf'], True, [TR[0], TR[0], TR[1], TR[1]], [HR[0], HR[0], HR[1]])
    coat_skirt(h, CO, 5, 0.5, front=False, hem=AC[0])                # cutaway jacket tails, above the knee
    leg(h, h.fhip, p['fk'], p['ff'], False, WB, BOOT)
    torso(h, CO, 4.0, 3.4, rim=CO[1])
    # white facings and gold buttons down the front
    for k in range(0, 9):
        q = add(add(p['nk'], h.up, -1.5 - k), h.side, -2.6)
        pt.set(*q, TR[1] if k < 7 else TR[0])
        if k in (2, 5):
            pt.set(*add(q, h.side, 1), AC[1])
    bx, by = add(p['pel'], h.up, 1.5)
    pt.tube([add((bx, by), h.side, -3.8), add((bx, by), h.side, 3.4)], 1.0, 1.0, [TR[0], TR[1], TR[1]])
    # epaulettes
    for s, r in ((h.fs, AC), (h.bs, [AC[0], AC[0], AC[1]])):
        pt.blob(s[0], s[1] - 0.5, 2.4, 1.3, [r[0], r[1], r[-1]])
    pt.set(h.fs[0] - 1, h.fs[1] + 1, AC[1]); pt.set(h.fs[0] + 1, h.fs[1] + 1, AC[0])
    # stock collar
    cx, cy = add(p['nk'], h.up, -0.4)
    pt.blob(cx - 0.4, cy, 2.6, 1.4, [TR[0], TR[1], TR[1]])
    human_face(h)
    # black hair, pinned in a bun at the back
    h.hblob(0.8, -2.4, 5.3, 3.9, HR, rot=0.15)
    h.hblob(5.4, -3.6, 2.4, 2.0, HR)                                   # bun, pinned high at the back
    h.hset(4.8, -4.6, HR[2]); h.hset(5.8, -4.6, HR[2])                 # its highlight
    h.hpoly([(-5.2, -2.0), (-2, -5.6), (1.5, -5.8), (-0.5, -2.6), (-3.5, -1.2)], HR[1])   # smooth swept crown
    h.hpoly([(-4.6, -2.6), (-2.0, -5.0), (0.5, -5.2), (-2.0, -4.0)], HR[2])
    h.hpoly([(1, -2.5), (4.5, -1), (3.5, 3.5), (1.6, 1)], HR[0])
    face_features(h, iris=CO[0])
    draw_weapon(h, 'pistol')
    arm(h, h.fs, p['fe'], p['fh'], False, CO, SK, cuff=[LT, LT, LT])


DRAW = {'mira': draw_mira, 'osk': draw_osk, 'pell': draw_pell, 'tamsin': draw_tamsin}


def pose_for(name, i):
    if i == 0 or i == 10:
        p = P(**IDLE.get(name, {}))
        for ask in R11_ON:                 # r15: idle overrides (key 0) carry into the breath frame
            p.update(R11[ask].get(name, {}).get(0, {}))
        if i == 10:            # breath: shoulders and head settle a pixel
            for k in ('nk', 'hd', 'fe', 'be', 'fh', 'bh'):
                x, y = p[k]
                p[k] = (x, y + 1)
        return p
    if i == 13 and 13 in POSE_EXTRA.get(name, {}):   # r5: each hero's own second victory key, built on beat 1
        p = pose_for(name, 7)
        p.update(POSE_EXTRA[name][13])
        p.pop('smoke', None) if 'smoke' not in POSE_EXTRA[name][13] else None
        for ask in R11_ON:
            p.update(R11[ask].get(name, {}).get(13, {}))
        return p
    if i == 13:                # victory pump: the raised hand comes down 3 px, the body dips 1, eyes shut
        p = pose_for(name, 7)
        # r3 review: 1-2 px read as jitter; a real dip (knees bend, 3 px) with the weapon pumped down 6
        for k, dy in (('fh', 6), ('fe', 4), ('hd', 3), ('nk', 3), ('pel', 3), ('fk', 2), ('bk', 2), ('be', 3), ('bh', 3)):
            x, y = p[k]
            p[k] = (x, y + dy)
        p['eyes'] = 'shut'
        p.pop('smoke', None)
        return p
    p = dict(POSES[i])
    p.update(POSE_EXTRA.get(name, {}).get(i, {}))
    for ask in R11_ON:
        p.update(R11[ask].get(name, {}).get(i, {}))
    return p


def skeleton_points(name, i):
    """The pose's joint points after the per-hero settles (battle_rig.py
    converts these to bone rotations and IK targets)."""
    p = pose_for(name, i)
    if i != 6:                             # settle the figure 2 px (about 40 px tall, style guide 4)
        for k, dy in (('hd', 2), ('nk', 2), ('fe', 2), ('be', 2), ('fh', 2), ('bh', 2), ('pel', 1),
                      ('fk', 0.5), ('bk', 0.5)):
            x, y = p[k]
            p[k] = (x, y + dy)
    if name == 'pell' and i != 6:          # the youngest stands a little shorter
        p = shifted(p, 0, 0)
        for k, dy in (('hd', 2), ('nk', 2), ('fe', 2), ('fh', 2), ('be', 2), ('bh', 2), ('pel', 1)):
            x, y = p[k]
            p[k] = (x, y + dy)     # r8 (review: one human template): 2 px shorter, short legs
    if name == 'tamsin' and i != 6:        # r8: the tallest human, long in the leg and neck
        for k in ('hd', 'nk', 'fe', 'be', 'fh', 'bh'):
            x, y = p[k]
            p[k] = (x, y - 1)
        x, y = p['hd']
        p['hd'] = (x, y - 1)
    if name == 'osk' and i not in (6,):    # the big one: head and shoulders a little higher
        for k in ('hd', 'nk', 'fe', 'be'):
            x, y = p[k]
            p[k] = (x, y - 1)
    if i == 13:                            # r8 full-body victory beat: knees tucked up in the hop (frames() lifts
        for k, dy in (('ff', -3), ('bf', -3), ('fk', -2), ('bk', -2)):   # the whole figure 3 px more)
            x, y = p[k]
            p[k] = (x - (1 if k[0] == 'f' else -1), y + dy)
    if i in (1, 3, 11, 12):                # forward poses: keep the reaching weapon inside the frame
        p = shifted(p, 4, 0)
    return p


def draw(name, i):
    p = skeleton_points(name, i)
    h = Hero(name, p, i)
    DRAW[name](h)
    return h.paint.finish()


def frame_bytes(c):
    out = bytearray()
    for ty in range(FRAME_TILES):
        for tx in range(FRAME_TILES):
            px = []
            for y in range(8):
                px += c.px[ty * 8 + y][tx * 8:tx * 8 + 8]
            out += gfx.encode_tile(px, 4)
    return bytes(out)


def build():
    """The shipped frames come from the rig (battle_rig.py: fixed bone
    lengths, 8x cel render, reduce, cleanup, hand edits). draw() is the
    earlier direct 1x painter, kept for before/after sheets."""
    import battle_rig
    out = []
    for fr in battle_rig.frames():
        row = []
        for f in fr:
            c = Canvas(W, H)
            c.px = f
            row.append(c)
        out.append(row)
    return out


def hurt_palette():
    """The hit flash, one palette for all four (PAL_HURT): the ink outline stays and every material ramp keeps
    its own dark / mid / light steps in red (r3, sprite review r2 P1: the old luma curve averaged the heroes and
    clipped most slots to one bright red, a flat silhouette that read as missing graphics)."""
    steps3 = [(104, 24, 36), (184, 52, 48), (240, 118, 96)]
    steps2 = [(132, 32, 40), (214, 86, 70)]
    hurt = [(0, 0, 0)] * 16
    hurt[O] = pal16(HEROES[0])[O]
    for grp in (SK, HR, CO):
        for k, i in enumerate(grp):
            hurt[i] = steps3[k]
    for grp in (TR, AC):
        for k, i in enumerate(grp):
            hurt[i] = steps2[k]
    hurt[LT] = (255, 214, 196)
    return hurt


def tinted(name, key, amount, darken=0.0):
    """Hero palette blended toward a backdrop key colour (style guide 7)."""
    out = [(0, 0, 0)]
    kr, kg, kb = key
    for i, (r, g, b) in enumerate(pal16(name)[1:], 1):
        a = amount if i != O else amount * 0.5
        r = r + (kr - r) * a
        g = g + (kg - g) * a
        b = b + (kb - b) * a
        f = 1 - darken
        out.append((int(r * f), int(g * f), int(b * f)))
    return out


def preview(frames, path, bg=(120, 150, 190), scale=3):
    from PIL import Image
    im = Image.new('RGB', (W * NPOSES * scale, H * len(HEROES) * scale), bg)
    for hi, fr in enumerate(frames):
        pal = pal16(HEROES[hi])
        for fi, f in enumerate(fr):
            for y in range(H):
                for x in range(W):
                    v = f.px[y][x]
                    if v:
                        im.paste(pal[v], ((fi * W + x) * scale, (hi * H + y) * scale,
                                          (fi * W + x + 1) * scale, (hi * H + y + 1) * scale))
    im.save(path)


TINT = 0.25          # share of the backdrop key colour in a hero palette


def scene_keys(out):
    import json
    path = os.path.join(out, 'gfx', 'bd_keys.json')
    if not os.path.exists(path):
        return [(128, 128, 128)]
    return [tuple(k) for k in json.load(open(path))['keys']]


def key_light(key):
    """Backdrop mean colour -> the colour the heroes are pulled toward: the
    scene's hue at its own brightness, nudged a little toward the middle so
    a black void doesn't crush the heroes and a white sky doesn't wash them."""
    r, g, b = key
    lum = (r * 3 + g * 6 + b) / 10
    tgt = 70 + lum * 0.55
    f = tgt / max(1.0, lum)
    return tuple(min(255, int(v * f)) for v in (r, g, b))


DARK_GAMMA = 0.72    # body colour lift on dark backdrops (r10)
INK_LIFT = 42        # outline luma on dark backdrops (r3): the ink outline vanished into the dark


def scene_palette(name, key):
    """The palette the game loads for this hero on a backdrop whose mean colour is key: blended toward the
    scene light (style guide 7) and a touch lower in dark scenes.  On dark backdrops (key luma < 70) the
    outline lifts to a dark tone of the scene's own hue instead of near-black, so the figure keeps an edge
    against the dark (party_backdrop_check.py measures it; r3 review: Tamsin vanished on dark stages)."""
    kl = key_light(key)
    lum = (key[0] * 3 + key[1] * 6 + key[2]) / 10
    dark = 0.04 if lum < 60 else 0.02 if lum < 90 else 0.0   # r3: was 0.12 / 0.06, which sank the dark heroes
    pal = tinted(name, kl, TINT, dark)
    if lum < 70:
        # r10 (blind r9: Tamsin's navy and Osk's grey-brown sank on den, gate_cave, rimeshelf...): on dark
        # stages lift every body colour on a gamma curve, darks most, so the ramps keep their steps
        for i in range(1, len(pal)):
            if i != O and pal[i] is not None:
                pal[i] = tuple(min(255, int(255 * (c / 255) ** DARK_GAMMA)) for c in pal[i])
        r, g, b = kl
        f = INK_LIFT / max(1.0, (r * 3 + g * 6 + b) / 10)
        pal[O] = tuple(min(255, int(c * f)) for c in (r, g, b))
    return pal


def cell_mask(c):
    """Bit per 16x16 cell (row-major) that has any pixel."""
    m = 0
    for cy in range(3):
        for cx in range(3):
            if any(c.px[y][x] for y in range(cy * 16, cy * 16 + 16) for x in range(cx * 16, cx * 16 + 16)):
                m |= 1 << (cy * 3 + cx)
    return m


def menu_bust(name, frame):
    """32x32 bust (head and shoulders) for the menu's big portrait, in the
    hero's FIELD palette (the menu loads those): nearest-colour remap.
    The portraits thread replaces these with painted faces."""
    import sprites
    fpal = sprites.PALETTES[HEROES.index(name)]
    bpal = pal16(name)
    remap = {0: 0}
    for i in range(1, 16):
        r, g, b = bpal[i]
        remap[i] = min(range(1, 16), key=lambda j: (fpal[j][0] - r) ** 2 * 3 + (fpal[j][1] - g) ** 2 * 4
                       + (fpal[j][2] - b) ** 2 * 2)
    hx, hy = pose_for(name, 0)['hd']
    x0 = max(0, min(W - 32, int(hx) - 15))
    y0 = max(0, int(hy) - 12 if name != 'osk' else int(hy) - 14)
    c = Canvas(32, 32)
    for y in range(32):
        for x in range(32):
            if y0 + y < H:
                c.px[y][x] = remap[frame.px[y0 + y][x0 + x]]
    out = bytearray()
    for ty in range(4):
        for tx in range(4):
            px = []
            for y in range(8):
                px += c.px[ty * 8 + y][tx * 8:tx * 8 + 8]
            out += gfx.encode_tile(px, 4)
    return bytes(out)


def main():
    frames = build()
    out = os.path.join(HERE, '..', '..', 'build')
    os.makedirs(os.path.join(out, 'gfx'), exist_ok=True)
    g = os.path.join(out, 'gfx')
    datas = [b''.join(frame_bytes(f) for f in fr[:NPOSES_MAIN]) for fr in frames]
    for n, d in zip(HEROES, datas):
        open(os.path.join(g, f'battle_party_{n}.chr'), 'wb').write(d)
    # attack smear, follow-through and the victory pump (r3) for all four, in $F1
    extra = [b''.join(frame_bytes(f) for f in fr[NPOSES_MAIN:]) for fr in frames]
    for n, d in zip(HEROES, extra):
        open(os.path.join(g, f'battle_party_{n}_x.chr'), 'wb').write(d)
    datas += extra
    open(os.path.join(g, 'battle_hurt.pal'), 'wb').write(gfx.palette_bytes(hurt_palette()))
    keys = scene_keys(out)
    tint = b''
    for k in keys:
        tint += b''.join(gfx.palette_bytes(scene_palette(n, k)) for n in HEROES)
    open(os.path.join(g, 'battle_party_tint.pal'), 'wb').write(tint)
    open(os.path.join(g, 'battle_party_menu.chr'), 'wb').write(
        b''.join(menu_bust(n, fr[0]) for n, fr in zip(HEROES, frames)))
    mask = b''.join(cell_mask(f).to_bytes(2, 'little') for fr in frames for f in fr)
    open(os.path.join(g, 'battle_party_mask.bin'), 'wb').write(mask)
    with open(os.path.join(g, 'battle_party.asm'), 'w') as f:
        f.write('; generated by tools/art/battle_party.py\n')
        f.write(f'BP_FRAME_SIZE = {FRAME_SIZE}\nBP_CHAR_SIZE = {FRAME_SIZE * NPOSES_MAIN}\n'
                f'BP_NPOSES = {NPOSES}\nBP_NMAIN = {NPOSES_MAIN}\n')
        f.write('.org $A58000\n')
        for n in HEROES[:2]:
            f.write(f'BattleParty_{n}:\n.incbin "gfx/battle_party_{n}.chr"\n')
        f.write('; hero palettes 0-3 tinted toward each backdrop\'s key colour, 128 bytes per backdrop\n')
        f.write('BattlePartyTint:\n.incbin "gfx/battle_party_tint.pal"\n')
        f.write('; 32x32 busts for the menu (field palettes), 512 bytes per hero\n')
        f.write('BattlePartyMenuChr:\n.incbin "gfx/battle_party_menu.chr"\n')
        f.write('.org $AB8000\n')
        for n in HEROES[2:]:
            f.write(f'BattleParty_{n}:\n.incbin "gfx/battle_party_{n}.chr"\n')
        f.write('BattleHurtPal:\n.incbin "gfx/battle_hurt.pal"\n')
        f.write('; per hero x pose: bit per 16x16 cell (row-major 3x3) that is not empty\n')
        f.write('BattlePartyMask:\n.incbin "gfx/battle_party_mask.bin"\n')
        f.write('; long pointers to each hero\'s frames (4 bytes per hero id)\nBattlePartyPtr:\n')
        for n in HEROES:
            f.write(f' .dl BattleParty_{n}\n .db 0\n')
        f.write('; poses BP_NMAIN.. (smear, follow-through, victory pump) of each hero, 4 bytes per hero id\n'
                'BattlePartyPtr2:\n')
        for n in HEROES:
            f.write(f' .dl BattlePartyX_{n}\n .db 0\n')
        f.write('.org $F18000\n')
        for n in HEROES:
            f.write(f'BattlePartyX_{n}:\n.incbin "gfx/battle_party_{n}_x.chr"\n')
    try:
        preview(frames, os.path.join(out, 'battle_party_preview.png'))
    except ImportError:
        pass
    print(f'battle party: {sum(len(d) for d in datas)} bytes, {len(keys)} backdrop tints')


if __name__ == '__main__':
    main()
