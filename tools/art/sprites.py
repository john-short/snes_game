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
import fieldcast  # noqa: E402
import emotes  # noqa: E402
from pixel import Canvas  # noqa: E402

# Sprite palettes (ids). The field engine gives each id an OBJ palette slot when
# an actor using it spawns (8 slots per map); ids 0-3 are the heroes (the menu
# shows them in slots 0-3).
P = fieldcast.palette
PALETTES = [
    # 0 Mira (ramps from the battle party): auburn hair, sea-blue coat, dark trousers, brass
    P('#e09468', '#b0402c', '#3464ac', '#2c2434', '#e0b040', boots='#5c4c48', skin_d='#a04c3c',
      hair_d='#5c1c24', hair_l='#e47c4c', clothes_d='#1c2850', pants_d='#181420', accent_d='#8c4820'),
    # 1 Osk (Varrin wolf-folk): pale muzzle, grey fur, the portrait's brown oilskin (r2: one coat colour in field, battle and portrait), amber eyes
    P('#c4b8a8', '#848898', '#785030', '#242434', '#806040', boots='#48485c', skin_d='#7c7078',
      hair_d='#4c4c60', hair_l='#b8bcc8', clothes_d='#4a3020', pants_d='#141420', eyes='#e8a428'),
    # 2 Pell: blond, academy green robe, satchel leather
    P('#eaa880', '#dcbc58', '#357048', '#2c2830', '#b48850', boots='#5c5048', skin_d='#a85c48',
      hair_d='#8c6424', hair_l='#f8eca8', clothes_d='#183428', accent_d='#6c4428'),
    # 3 Tamsin: silver-grey hair like her portrait (sprite review r5 P2-6; was near-black), a darker, greyer naval navy (Dec 15: separates from Mira's sea-blue in value
    #   as well as hue; ART_STYLE 2 "Hero colour identities"), white breeches and collar, brass
    P('#eab894', '#8e8ab0', '#2c3550', '#e8e8e0', '#e8c050', boots='#141020', skin_d='#bc735a',
      hair_d='#4a4566', hair_l='#c8c6e0', clothes_d='#121626', pants_d='#9c9cb4', accent_d='#b8283c'),   # accent_d = the crimson waist sash
    # 4 villagers A: brown hair, moss green, tan
    P('#f0c49c', '#6c4428', '#6c8c3c', '#8c7458', '#c86c3c'),
    # 5 villagers B: straw hair, brick red, blue
    P('#e8b48c', '#c8b078', '#a43c3c', '#3c4c7c', '#e0d0a0'),
    # 6 Gallow harbour watch: brown hair, navy, a buff cap band
    P('#e4b088', '#3c2c24', '#34446c', '#2c2c3c', '#d4b048'),
    # 7 Tidewives (the tidewife portrait): weathered brown skin, a deep teal hood and robe, a brown
    #   under-dress; the sea-green accent also lights the blue lamp glow (extra_sheets)
    P('#a87050', '#e0e0e8', '#2e7470', '#4a3a2a', '#40c0b0', skin_d='#7e4a32', clothes_d='#1e4a48',
      eyes='#1e1410'),
    # 8 Hob (portrait, Dec 15): ginger beard, a brown leather keeper's coat, brass buttons
    P('#d89a76', '#c06c34', '#5a3c26', '#3a3a44', '#e8c050', boots='#2a1c18', hair_d='#8c4220',
      clothes_d='#2e1e16'),
    # 9 Rhee (portrait): grey bun, plum dress, cream apron, rust shawl
    P('#dca482', '#a6a0a0', '#7a3c5c', '#5a2c44', '#c8643c', hair_l='#d6d0cc', clothes_d='#4a1e38',
      accent_d='#6a2a18', white='#f4f0e6'),
    # 10 Commodore Vash (portrait): bald, iron-grey beard, deep navy coat, gold
    P('#bc866a', '#5e5468', '#222c5c', '#141018', '#f0c848', boots='#0e0c10', skin_d='#94604a',
      hair_d='#342e3a', clothes_d='#0e1430'),
    # 11 elders: white hair, faded brown, walking stick
    P('#e4b494', '#e8e8e4', '#7c6448', '#5c5048', '#a08a64', boots='#6a4a2a'),
    # 12 fishers (Teo's portrait): weathered skin, oilskin teal, a red knit cap
    P('#d29a72', '#6e3e2a', '#3c7470', '#3c3c48', '#b03a2a', skin_d='#a86e4c', clothes_d='#1e3e3c',
      accent_d='#7a1e18'),
    # 13 children: bright yellow tunic, chestnut hair
    P('#f8d0ac', '#8c5430', '#e0b830', '#5c6c8c', '#d05c3c'),
    # 14 Mother Sallow (portrait): a dusk-mauve hood and robe, kelp-green shawl
    P('#eec49c', '#e8e8e4', '#8c7690', '#5e4a5c', '#4c8c6c', boots='#3a2a3a', skin_d='#d4a07a',
      clothes_d='#5e4a5c', pants_d='#3a2a3a', accent_d='#24442e'),
    # 15 Proctors of Veil: black caps, slate-grey greatcoats, white bands, brass
    P('#e8b894', '#1c1c24', '#5c6474', '#2c303c', '#e8e4d8', boots='#18181c'),
    # 16 Archivist Solenne (portrait): white hair up, deep green scholar's robe, a gold chain
    P('#eec6ae', '#d0ccc8', '#2c5a44', '#142a20', '#d8b050', boots='#2a2420', skin_d='#d2a28c',
      hair_l='#f6f2ec', clothes_d='#142a20'),
    # 17 Abbess Ilse (portrait): white wimple, grey habit, a bronze ringer's cross
    P('#eeb69c', '#f4f0e6', '#8a8a90', '#5c5c64', '#c09048', boots='#2c2c30', skin_d='#d8957e',
      clothes_d='#5c5c64', white='#f4f0e6'),
    # 18 Sister Wren (portrait): white veil, sea-blue Tidewife habit, a teal band
    P('#f8d0b0', '#f0f0f4', '#3a6496', '#1e3458', '#40c0b0', boots='#2a2a38', skin_d='#e0aa86',
      hair_d='#c4c4cc', clothes_d='#1e3458'),
    # 19 Admiral Corvane (portrait): grey hair, admiral's navy, black bicorne, gold, white facings
    P('#e8bea4', '#a0a0ac', '#26306e', '#0c0a10', '#f4cc48', boots='#0c0c10', skin_d='#cc967e',
      hair_d='#6a6a76', clothes_d='#0e1230', pants_d='#0c0a10', white='#f4f0e6'),
    # 20 Admiralty marines (Ch5): black shako (accent), navy coat, white trousers and crossbelts
    P('#e4b494', '#3a2a20', '#2a3466', '#d8d4c8', '#26242e', boots='#121016'),
    # 21 the fort's watch hounds: black coat, grey muzzle, red collar with a brass tag, amber eyes
    chars.palette('#5a5650', '#2a2830', '#a02a20', '#2a2830', '#d8b048', boots='#0c0a0e', eyes='#e8a020'),
    # 22 Hask Varrin, brown: tawny muzzle, brown fur, a moss-green knit jumper, brown cord trousers
    P('#e0c8a8', '#8a5a34', '#5a7a3a', '#5a4434', '#c8a060', boots='#2a1c14', eyes='#e8b030'),
    # 23 Hask Varrin, silver: white muzzle, silver fur, a rust-red wool smock, slate trousers
    P('#f0ece4', '#b8bcc4', '#9a3a2a', '#4a4c58', '#e0c070', boots='#22222a', eyes='#70b0d8'),
    # 24 Hask Varrin, dark: grey muzzle, near-black fur, a sea-blue diving smock, black leggings
    P('#a8a098', '#3a3640', '#2a6a8a', '#22222a', '#e8d070', boots='#141418', eyes='#e8c040'),
    # 25 Elder Maro (portrait): white-grey fur, a deep green robe, bone beads
    P('#fcf8ec', '#a4a2a8', '#2e5a3e', '#1e3828', '#e8e0c8', boots='#2a2024', eyes='#c88a2a',
      hair_l='#cecbcc', hair_d='#76747c', clothes_d='#1e3828', skin_d='#cecbcc'),
    # 26 Proctor-General Ambry: grey hair, the crimson greatcoat of his battle picture, a black cap, gold
    P('#e8bea0', '#6e7686', '#8a2430', '#141418', '#e0b848', boots='#141418', skin_d='#cc9a7e'),
    # 27 the Hoarfrost (Ch6, the Rime lamp room): a keeper's coat and hood of frost, a cold blue glow
    # (sprite review r3 P1-2: the old all-pale ramp read as a faceless capsule; now the battle figure's
    # mid-blue coat and hood with dark folds, a glowing face in the hood, the brown scarf and a lit lamp)
    P('#c8f0ff', '#8cb4d8', '#5a7ca8', '#34507a', '#7a5034', boots='#1e3050', eyes='#4aa8e8',
      outline='#101828', skin_d='#78c8f0', clothes_d='#30507c', hair_l='#e0f0fc',
      accent_d='#4a2e1c'),   # (sprite review r11: the chair's panel was dark red under a brown rail: one brown wood)
    # --- Chapter 8: the Deep Clock (docs/CH8_ENDING.md) ---
    # 28 Orla, the first keeper, as the memories show her: pale gold, a coat of a cut nobody wears now
    #   (portrait): a deep sea-teal keeper's coat, gold braid and frogging
    P('#eeb48a', '#f0d488', '#22686a', '#123a3c', '#dcb450', boots='#5a3a24', eyes='#4c3c2c', white='#fff8e0',
      hair_d='#c8a040', clothes_d='#123a3c', skin_d='#c8865c'),
    # 29 Clockwrights: hooded brown robes; the memory keeps no faces, so the hood opening is a deep shadow
    # with a glint of eyes (sprite review r3 P2-11: a face the robe's colour read as no hood opening at all)
    P('#24180f', '#2c2018', '#5c4430', '#3a2a1e', '#c09048', boots='#1c140e', eyes='#c8a060', skin_d='#24180f'),
    # 30 Hollow Keepers: an old long keeper's coat, empty: a dark hood opening with two thin lights in it
    # (sprite review r3 P2-11: the old pale face read as a blank mask)
    P('#141820', '#3c4250', '#34405c', '#262c3c', '#8c98a8', boots='#181c24', eyes='#d8e0e8', skin_d='#141820'),
    # 31 Liss Tolle: Mira's auburn, the Rime Light's navy keeper's coat, a tin pin
    P('#f4cca4', '#a8442c', '#28406c', '#3a3a44', '#c8ccd4', boots='#2a1c18'),
    # 32 Novice Ama (portrait): dark skin, a pale grey veil (sprite review r7: the portrait's hood is grey), grey habit
    P('#96603e', '#c4c4cc', '#8a8a90', '#5c5c64', '#c09048', boots='#2c2c30', skin_d='#6c3e28',
      hair_d='#8a8a90', clothes_d='#5c5c64', eyes='#1e1410'),
    # 33 Captain Durrow (portrait): grey hair and beard, a black naval cap, dark navy, gold
    P('#e8b898', '#a4a2a0', '#1a1e2a', '#323a4e', '#d8b048', boots='#0e1018', skin_d='#cc9474',
      hair_d='#6c6a6a', clothes_d='#0e1018'),
    # 34 Wick Aldous (portrait): broad, grey hair and beard, navy coat, brass
    P('#d8a07a', '#8a8078', '#2a3a6c', '#141c3a', '#c8a048', boots='#0c1024', skin_d='#ae7652',
      hair_d='#5a504a', hair_l='#aaa298', clothes_d='#141c3a'),
    # 35 Lieutenant Brask (Ch7, the Meridian's deck): grizzled brown hair, the marines' navy, white breeches, gold
    P('#e0ac88', '#7a6656', '#2a3466', '#d8d4c8', '#e0b848', boots='#121016', skin_d='#b87c5c'),
    # 36 Elder Senn (portrait): tawny fur, a cream muzzle, a rust-red elder's coat
    P('#f4e8cc', '#c8a46c', '#7c2c26', '#4a3420', '#d07a48', boots='#2a1c14', eyes='#e8a428',
      hair_d='#a6804e', hair_l='#e4c896', skin_d='#e4c896', clothes_d='#4a1a1a'),
    # 37 Elder Ash (portrait r11): ash-brown fur, a pale muzzle, an oxblood coat
    P('#cabca8', '#7e6c5e', '#6e3632', '#2a2420', '#94523e', boots='#141010', eyes='#e0a020',
      hair_d='#605248', hair_l='#a08c7a', skin_d='#a08c7a', clothes_d='#4a2224'),
    # 38 Tobiah (portrait): bald, a white beard, a mustard coat, brown trousers
    P('#cc9a80', '#f4f4f0', '#c8a048', '#5e4634', '#6c4434', boots='#3a2a20', skin_d='#a4705a',
      hair_d='#c8c8cc', clothes_d='#8c6a2c'),
    # 39 Sergeant Brannock (portrait): cropped grey hair, a slate-grey coat, red chevrons
    P('#d09474', '#9c9ca2', '#4a525a', '#2a2e34', '#c83a2a', boots='#141418', skin_d='#a86a4e',
      hair_d='#6a6a70', hair_l='#cfcfd2', clothes_d='#2a2e34'),
    # 40 Captain Orme (portrait): dark hair, a black cap (the cap is the trouser colour: r7 read teal as green), dark teal, gold
    P('#d69e78', '#3a2618', '#24474c', '#16161c', '#e0b848', boots='#0c0a14', skin_d='#ae7452',
      hair_d='#1e140c', clothes_d='#14282c'),
    # 41 Hannah (portrait): brown hair, a sea-blue shawl over a brown dress
    P('#da9676', '#5e4236', '#4a7aa0', '#5a2a1a', '#7a3e30', boots='#2a1c14', skin_d='#b46a50',
      hair_d='#3a2620', clothes_d='#2e5070'),
    # 42 Nell the net-weaver (Brindle): chestnut hair up, a sea-blue dress, a net-twine apron
    P('#f0c49c', '#8a4e2c', '#3c6a8c', '#2c3a4c', '#c8b488', boots='#3a2a20'),
    # 43 village women: dark hair, a mustard-ochre dress, a rust apron string
    P('#e8b48c', '#3a2820', '#b08a3c', '#5a4a3a', '#a04a30', boots='#3a2a20'),
    # 44 Proctor Fenwick (portrait costume pass, Dec 15): a plum proctor's coat and cap, grey hair, spectacles
    P('#e8b894', '#9a96a0', '#4e3e56', '#2a2430', '#e8e4d8', boots='#18141c', clothes_d='#211a26',
      hair_l='#cfccd4', accent_d='#9488a4'),
    # 45 the Meridian's Gun Captain (his battle picture): a black bicorne with gold piping (sprite review r3: the red
    # piping read as a headband), the Admiralty navy, a white crossbelt
    P('#e0ac88', '#4a3a30', '#2a3466', '#1a1820', '#d8b048', boots='#121016', skin_d='#b87c5c',
      clothes_d='#141c3a', white='#e8e4d8'),
    # 46 the Meridian's gunners: powder-grimed, white duck shirts, navy slops, red knit caps
    P('#c8946e', '#3a2a20', '#d8d4c8', '#2a3466', '#b03a2a', boots='#2a1c18', skin_d='#8a5a40',
      clothes_d='#9a968c', accent_d='#7a1e18'),
    # 47 Imogen Corvane (the epilogue roof): her father's grey eyes, long near-black hair, a black mourning dress
    # with a white collar and a jet brooch
    # (charcoal, not ink black, so the folds and her hair read on the night roof)
    P('#ecc4a4', '#3c3038', '#403c4c', '#24222a', '#9a9ab4', boots='#121014', eyes='#4a5468', skin_d='#c09078',
      hair_d='#1c161c', hair_l='#6e6070', clothes_d='#211e28'),
    # 48 the Cinder Matron rising at the Skerry top (her battle picture's palette, painted_ch6.cinder_matron;
    #   matron_pieces checks they match)
    [(0, 0, 0), (16, 4, 4), (42, 8, 8), (78, 16, 10), (122, 28, 14), (168, 50, 18), (208, 80, 26), (240, 128, 48),
     (255, 176, 80), (255, 240, 160), (58, 42, 36), (90, 70, 58), (26, 20, 20), (58, 48, 48), (240, 224, 192), (255, 80, 32)],
]

# sheets: name -> (palette id, fieldcast spec)
SHEETS = [
    ('mira', 0, dict(hair='long', lower='tails', extras=('buttons',))),
    ('osk', 1, dict(head='wolf', body='broad', lower='coat', extras=('tail-wolf',))),     # Varrin diver
    ('pell', 2, dict(hair='swept', lower='robe', extras=('satchel',))),
    ('tamsin', 3, dict(hair='topknot', extras=('epaulettes', 'crossbelt', 'waistsash'))),   # crimson sash (battle r8)
    ('hob', 8, dict(hair='bald', body='broad', lower='coat', extras=('beard', 'buttons'))),  # Mira's father
    ('rhee', 9, dict(hair='bun', lower='dress', extras=('apron', 'shawl'))),             # aunt Rhee
    ('villager_m', 4, dict(hair='short')),
    ('fishwife', 12, dict(hair='long', lower='dress', extras=('apron',))),                # Ada, Jory's wife
    ('villager_f3', 42, dict(hair='bun', lower='dress', extras=('apron',))),                                 # Nell the net-weaver
    ('villager_f', 43, dict(hair='long', lower='dress')),
    ('imogen', 47, dict(hair='long', lower='dress', extras=('collar',))),   # Corvane's daughter (epilogue)
    ('villager_m2', 5, dict(hair='cap', body='broad')),
    ('villager_f2', 5, dict(hair='bun', lower='dress', extras=('shawl',))),
    ('child', 13, dict(hair='spiky', body='child')),
    ('elder', 11, dict(hair='bald', body='stooped', extras=('beard', 'cane'))),
    ('sailor', 12, dict(hair='cap', body='broad', extras=('beard',))),
    ('teo', 12, dict(hair='knit', body='broad')),                    # Osk's diving partner, red knit cap
    ('soldier', 6, dict(hair='cap')),
    ('officer', 6, dict(hair='short', lower='tails', extras=('epaulettes', 'buttons'))),
    ('corvane', 19, dict(hair='bicorne', lower='coat', extras=('epaulettes', 'facings'))),
    ('tidewife', 7, dict(hair='hood', lower='robe')),
    ('sallow', 14, dict(hair='hood', lower='robe', extras=('shawl',))),    # Mother Sallow of the Tidewives
    ('abbess', 17, dict(hair='wimple', lower='robe', body='stooped')),     # Abbess Ilse
    ('wren', 18, dict(hair='veil', lower='robe')),                         # Sister Wren of Brindle
    ('novice', 32, dict(hair='veil', lower='robe')),                         # Novice Ama of the abbey
    ('scholar', 2, dict(hair='crop', lower='coat', extras=('collar',))),
    ('proctor', 15, dict(hair='cap', lower='coat', extras=('collar',))),
    ('ambry', 26, dict(hair='capback', body='broad', lower='coat', extras=('epaulettes', 'collar'))),
    ('solenne', 16, dict(hair='bun', lower='robe', body='stooped', extras=('shawl',))),
    ('marine', 20, dict(hair='shako', extras=('xbelts',))),               # Admiralty marine (Ch5 field)
    ('hound', 21, dict()),                                                # a fort watch hound (hound_frames)
    ('vash', 10, dict(hair='bald', body='broad', lower='coat', extras=('beard', 'epaulettes', 'buttons'))),   # no sash: at 16 px the gold sash between the trims read as a 'Z'
    # Hask townsfolk (Ch6): grey and brown and silver, slimmer than Osk and not in his oilskin
    ('varrin', 22, dict(head='wolf', extras=('apron', 'tail-wolf'))),                     # brown: the fisher
    ('varrin_elder', 25, dict(head='wolf', lower='robe', body='stooped', extras=('cane', 'tail-wolf'))),  # Maro
    ('varrin_silver', 23, dict(head='wolf', extras=('shawl', 'tail-wolf'))),             # silver: the netmender
    ('varrin_dark', 24, dict(head='wolf', extras=('buttons', 'tail-wolf'))),             # dark: the diver
    ('hoarfrost', 27, dict()),   # the thing in the keeper's chair (Ch6): hand-drawn frames, tools/art/hoarfrost_field.py
    ('varrin_elder2', 22, dict(head='wolf', lower='robe', body='stooped', extras=('shawl', 'cane', 'tail-wolf'))),
    # Chapter 8: the Deep Clock
    ('orla', 28, dict(hair='long', lower='coat', extras=('lamp',))),                         # the first keeper (Hall memories)
    ('robed', 29, dict(hair='hood', lower='robe')),                        # the Clockwrights (memory)
    ('hollow', 30, dict(hair='hood', lower='coat')),                       # a Hollow Keeper: an empty coat
    ('liss', 31, dict(hair='bun', body='broad', lower='coat', extras=('buttons', 'collar'))),   # a grown woman, hair up    # Liss Tolle (the Rime memory)
    ('durrow', 33, dict(hair='cap', lower='tails', extras=('beard', 'epaulettes', 'buttons'))),   # Captain Durrow
    ('wick', 34, dict(hair='short', body='broad', lower='tails', extras=('beard', 'epaulettes', 'buttons'))),            # Wick Aldous
    ('brask', 35, dict(hair='crop', lower='tails', extras=('moustache', 'epaulettes', 'crossbelt'))),   # Lt Brask (Ch7)
    # named NPCs that had shared a generic sheet; each now matches its portrait (field cast r3)
    ('senn', 36, dict(head='wolf', lower='robe', body='stooped', extras=('shawl', 'cane', 'tail-wolf'))),
    ('ash', 37, dict(head='wolf', lower='coat', extras=('buttons', 'tail-wolf'))),
    ('tobiah', 38, dict(hair='bald', body='stooped', extras=('beard', 'cane'))),
    ('brannock', 39, dict(hair='crop', lower='tails', extras=('sash',))),        # red sash (portrait costume pass)
    ('orme', 40, dict(hair='cap', lower='tails', extras=('epaulettes', 'buttons'))),
    ('hannah', 41, dict(hair='bun', lower='dress', extras=('shawl',))),   # her portrait's bun (sprite review r3)
    ('fenwick', 44, dict(hair='flatcap', lower='coat', extras=('collar', 'specs'))),   # Proctor Fenwick
    ('gun_captain', 45, dict(hair='bicorne', lower='tails', extras=('crossbelt',))),   # Ch7 deck: the Gun Captain
    ('gunner', 46, dict(hair='knit', body='broad', extras=('ramrod',))),          # Ch7 deck: his gun crews
]

FRAMES_PER_SHEET = 9
# banks the sheets are packed into, in order (a sheet never straddles two); $F6 (taken from the backdrops) holds
# the overflow since the cutscene poses (emotes.py) ($AB is the battle party, $A2-$A5 songs, $FE battle FX)
SPRITE_BANKS = [0xA8, 0xA9, 0xAA, 0xF6, 0x87, 0xA7]   # $87 from TS_BANKS for the right-facing frames (field cast r2);
# $A7 from TS_BANKS for the Meridian gun crews and NPC poses (main build thread's OK, Dec 15)

# slot indices in a character palette (chars.palette / chars.SLOT)
_CLOTH, _CLOTHD, _FELTD, _WHITE, _GOLD = 6, 7, 9, 12, 13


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


import hoarfrost_field  # noqa: E402
CUSTOM_FRAMES = {'hound': hound_frames, 'hoarfrost': hoarfrost_field.frames}   # hoarfrost: drawn by hand (sprite review r4 P1-3)


def _rig_hero(name):
    # field_rig.py: rig-built facings where they read better (Osk's back and profile, Pell's front and profile)
    def run(spec):
        import field_rig
        return field_rig.shipped_frames(name, spec)
    return run


# Osk and Pell were shipped with rig profiles (field_rig.SHIP) next to fieldcast fronts: two body systems in one
# sheet, and no relit right frames (sprite review r2 P1-1). All four heroes are fieldcast now; _rig_hero stays
# for trying rig facings again, but only for all four facings at once.


NO_BOB = {'hound'}


def sheet_frames(name, spec):
    """A sheet's 9 frames as they ship: the body (or custom) frames, then the
    1 px walk bob on the step frames (fieldcast.bob) for grown-up bodies."""
    frames = CUSTOM_FRAMES.get(name, fieldcast.frames)(spec)
    if name not in NO_BOB and spec.get('body') != 'child':
        for i, f in enumerate(frames):
            if i % 3:
                fieldcast.bob(f)
    return frames


def right_frames(name, spec):
    """The sheet's 3 right-facing frames, relit (fieldcast.right_frames), with
    the same walk bob as the left ones."""
    frames = fieldcast.right_frames(spec)
    if name not in NO_BOB and spec.get('body') != 'child':
        for i, f in enumerate(frames):
            if i % 3:
                fieldcast.bob(f)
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
    # the keeper's coat hook by the stair head (epilogue ep_hook): a brass-armed peg post; '_m' has the small
    # red mitten hanging from its right arm (Mira's palette: hair reds, white cuff). Review r6: the mitten
    # was only narrated.
    post = [
        "................",
        "................",
        ".......oo.......",
        "......oaAo......",
        ".......oo.......",
        "....oaaobaao....",
        "....oo.ob.oo....",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        ".......ob.......",
        "......obbo......",
        ".....obbbbo.....",
        "....oobbbboo....",
        "....oooooooo....",
        "................",
    ]
    mit = [list(r) for r in post]
    for y, row in enumerate([
            "..........oo....",
            ".........ohho...",
            "........ohhgho..",
            "........ohhhho..",
            "........oHhhHo..",
            ".........ohhHo..",
            ".........owwwo..",
            ".........ooooo..",
    ]):
        for x, c in enumerate(row):
            if c != '.':
                mit[6 + y][x] = c
    hook = Canvas.from_text(post, chars.SLOT)
    hook_m = Canvas.from_text([''.join(r) for r in mit], chars.SLOT)
    sheets.append(('coathook', 0, [hook] * 9))
    sheets.append(('coathook_m', 0, [hook_m] * 9))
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
    # the lighthouse store's crates (lh_base, ONBOARDING C4): facing down = stacked; facing up = knocked
    # over by the thrum, a dark seam of trapdoor showing under them and cold air (pale specks) rising
    def crates_down():
        c = Canvas(16, 24)
        c.rect(2, 19, 12, 2, BDD)                         # the seam of a trapdoor in the floor
        c.hline(2, 18, 12, IN)
        for (x0, y0, w, h) in ((0, 14, 8, 7), (8, 16, 8, 6)):   # two crates lying on their sides
            c.rect(x0, y0, w, h, WD)
            c.hline(x0, y0, w, BD)
            c.hline(x0, y0 + h - 1, w, WDD)
            c.vline(x0, y0, h, WDD); c.vline(x0 + w - 1, y0, h, WDD)
        c.line(1, 15, 6, 19, WDD)
        c.outline(O)
        for (x, y) in ((5, 11), (9, 9), (12, 12), (7, 6)):      # draught specks
            c.set(x, y, WH)
        return c
    cd = crates_down()
    sheets.append(('crates_lh', 1, [cr] * 3 + [cd] * 3 + [cr] * 3))
    # one upturned fish crate with a net heaped on it, a cork float on the corner (ep_gallow: Bessa mends her net
    # at it, cutscene review r11: the net and the crate were only narrated)
    def netcrate():
        c = Canvas(16, 24)
        c.rect(2, 15, 12, 8, WD)
        c.hline(2, 15, 12, BD)
        c.hline(2, 22, 12, WDD)
        c.vline(2, 15, 8, WDD)
        c.vline(13, 15, 8, WDD)
        c.hline(3, 18, 10, WDD)
        # the net: a loose heap over the top, hanging down the front and the right side in a mesh
        for y in range(11, 21):
            x0 = 3 if y < 15 else 9
            x1 = 12 if y < 13 else 14
            if y in (11, 12):
                x0, x1 = 5 + (y == 11), 11 - (y == 11)
            for x in range(x0, x1 + 1):
                if (x + y) % 2 == 0 and y < 15:
                    c.set(x, y, WDD)
                elif (x + y) % 2 == 0 and y >= 15 and (x + y) % 4 == 0:
                    c.set(x, y, BD)
            if y < 15:
                c.set(x0, y, WDD)
                c.set(x1, y, WDD)
        c.ellipse(12, 13, 1.6, 1.4, WH)
        c.outline(O)
        return c
    sheets.append(('netcrate', 1, [netcrate()] * 9))
    # a fish basket with a baby in it, a great deal of hair and one foot in the air (Hob's palette 8, so it
    # costs no slot beside him; cutscene review r13: Hob's memory narrated the baby on an empty floor)
    def babybasket():
        S, SD, HR, HD, BR, BRD, WT, ST, STD = 2, 3, 4, 5, 6, 7, 12, 13, 14
        c = Canvas(16, 24)
        c.ellipse(8, 18, 7, 4.2, BRD)                 # the basket, wicker rows in straw and brown
        c.ellipse(8, 17.5, 6, 3.4, BR)
        for y in (17, 19, 21):
            for x in range(2, 15):
                if (x + y) % 3 == 0 and c.px[y][x]:
                    c.set(x, y, ST)
        c.hline(3, 15, 11, STD)                       # the rim
        c.hline(4, 14, 9, ST)
        c.rect(4, 14, 9, 2, WT)                       # the blanket in the mouth of it
        c.ellipse(7, 12, 3.2, 2.8, S)                 # the head
        c.set(6, 12, 10); c.set(8, 12, 10)            # eyes
        c.set(9, 13, SD); c.set(7, 14, SD)
        for (x, y) in ((4, 10), (5, 9), (6, 9), (7, 8), (8, 9), (9, 9), (10, 10), (5, 10), (9, 10), (6, 8), (8, 8)):
            c.set(x, y, HR)                           # the hair, a great deal of it
        c.set(7, 7, HD); c.set(4, 11, HD); c.set(10, 11, HD)
        c.rect(11, 10, 2, 3, S)                       # the foot, on its way to the mouth
        c.set(12, 10, SD)
        c.outline(1)
        return c
    sheets.append(('babybasket', 8, [babybasket()] * 9))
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
    def shell_heap(stage=0):
        # stage 0 asleep; 1 the heap lifts on its legs; 2 up on its legs, claws raised (g_boss acts the rise
        # out with these as facings, playtest p02b: "narrated, I'd like it animated")
        c = Canvas(16, 24)
        lift = (0, 3, 6)[stage]
        if stage:
            for side in (-1, 1):                    # legs splayed under the mound
                for k in range(3):
                    x0 = 8 + side * (2 + 2 * k)
                    c.line(x0, 20 - lift, x0 + side * 2, 22, BDD)
        if stage == 2:
            for side in (-1, 1):                    # claws up either side
                cx = 8 + side * 7
                c.line(8 + side * 5, 15 - lift, cx, 9 - lift, BDD)
                c.ellipse(cx, 8 - lift, 1.8, 1.6, WD); c.set(cx, 7 - lift, WH)
        c.ellipse(8, 19 - lift, 7, 5, WDD)
        c.ellipse(8, 18 - lift, 6, 4, WD)
        for (x, y, r) in ((4, 18, 2), (11, 19, 2), (8, 16, 2), (6, 21, 1), (12, 16, 1)):
            c.ellipse(x, y - lift, r, r, BD)
            c.set(x - 1, y - 1 - lift, WH)
            c.set(x, y - lift, BDD)
        c.rect(9, 11 - lift, 2, 4, IN)           # bottle neck poking out
        c.set(9, 11 - lift, WH)
        c.vline(5, max(0, 10 - lift - stage), 4 + stage, BDD)            # eyestalks, up as it wakes
        c.vline(7, max(0, 9 - lift - stage), 5 + stage, BDD)
        c.set(5, max(0, 9 - lift - stage), IN); c.set(7, max(0, 8 - lift - stage), IN)
        c.outline(O)
        return c
    sheets.append(('shell_heap', 1, [shell_heap(0)] * 3 + [shell_heap(1)] * 3 + [shell_heap(2)] * 3))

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

    # Father's note (tolle_2f, ONBOARDING C3): a folded sheet, the brightest thing in the room. Move type
    # `face` turns it every second or two, and its three facings are three ways the draught lifts it
    # (flat / near corner up / far corner up), so it flutters with no engine work. On the desk, or blown
    # onto the stairwell's top step by the draught (h_note_blow).
    def note(lift):
        c = Canvas(16, 24)
        c.ellipse(8, 20, 5, 1.4, BDD)                     # its shadow
        pts = [(3, 14), (12, 13), (13, 19), (4, 20)]
        # only the far corner stirs, a pixel or two: the near corner popping up read as a flicker (playtest r2)
        if lift == 1:
            pts[1] = (12, 12)
        elif lift == 2:
            pts[1] = (11, 11)
        for y in range(9, 21):                            # fill the quad (convex: same side of every edge)
            for x in range(2, 15):
                if all((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) >= 0
                       for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1])):
                    c.set(x, y, WH)
        c.line(5, 16, 10, 15, IN); c.line(5, 18, 9, 17, IN)  # Father's square hand
        c.outline(O)
        return c
    # cave bats roosting by Gull Cave's first oil can (ONBOARDING C8): frame 0 folded, 1/2 wings up/down,
    # so a moving bat (walk frames 1,0,2,0) flaps; they take flight from Mira's lantern (g_bats)
    def bat(pose):
        c = Canvas(16, 24)
        cx, cy = 8, 12
        c.ellipse(cx, cy, 2.2, 3, BDD)                     # body
        c.set(cx - 1, cy - 3, BDD); c.set(cx + 1, cy - 3, BDD)   # ears
        c.set(cx - 1, cy - 1, WH); c.set(cx + 1, cy - 1, WH)     # eyes catching the light
        if pose == 0:
            c.line(cx - 2, cy - 2, cx - 3, cy + 3, BD); c.line(cx + 2, cy - 2, cx + 3, cy + 3, BD)
        else:
            dy = -4 if pose == 1 else 3
            for side in (-1, 1):
                c.line(cx + side * 2, cy, cx + side * 7, cy + dy, BD)
                c.line(cx + side * 7, cy + dy, cx + side * 4, cy + 2, BD)
                c.line(cx + side * 3, cy + 1, cx + side * 6, cy + dy + (1 if dy < 0 else -1), BDD)
        c.outline(O)
        return c
    bf = [bat(0), bat(1), bat(2)]
    sheets.append(('bat', 1, bf * 3))
    sheets.append(('note', 1, [note(0)] * 3 + [note(1)] * 3 + [note(2)] * 3))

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
    # the Rime keeper's chair from behind, empty (sprite review r6 P2: it was part of the Hoarfrost's seated
    # frame and vanished when it stood): palette 27, the same rail and panel as hoarfrost_field.CHAIR plus a seat
    import hoarfrost_field
    ch = Canvas(16, 24)
    ch.px = [[0] * 16 for _ in range(24)]
    hoarfrost_field._stamp(ch.px, hoarfrost_field.CHAIR, 0, 12)
    sheets.append(('keeper_chair', 27, [ch] * 9))
    # the Cinder Matron rising (Skerry top, k6_matron): matron_0..1 the top row, matron_2..3 the row below
    for i, pc in enumerate(matron_pieces()[0]):
        sheets.append((f'matron_{i}', 48, [pc] * 9))
    return sheets


def matron_pieces():
    """The Cinder Matron on the field (cutscene review r13: "a great crusted queen lifts out of it" over an empty
    cage): her battle picture from the crown to the gown's flare, rising out of the coral, at 32x40 in four 16x24
    actors (2 across, 2 rows a tile apart: the top row's pieces overlap the bottom row's empty top 8 lines; the
    sprite banks are nearly full, so not 3 across).
    Returns ([pieces left to right, top row first], palette)."""
    from PIL import Image
    import painted_ch6
    img, pal = painted_ch6.cinder_matron()
    x0, ow, oh = 12, 92, 100                                   # crown to the gown's flare, the arm tips cut
    src = Image.new('RGBA', (ow, oh))
    for y in range(oh):
        for x in range(ow):
            i = img.px[y][x0 + x]
            if i:
                src.putpixel((x, y), tuple(pal[i]) + (255,))
    small = src.resize((32, 40), Image.BOX)
    c = Canvas(32, 40)
    for y in range(40):
        for x in range(32):
            r, g, b, a = small.getpixel((x, y))
            if a < 110:
                continue
            r, g, b = r * 255 // max(a, 1), g * 255 // max(a, 1), b * 255 // max(a, 1)
            best = min(range(2, 16), key=lambda k: (pal[k][0] - r) ** 2 + (pal[k][1] - g) ** 2 + (pal[k][2] - b) ** 2)
            c.set(x, y, best)
    c.outline(1)
    pieces = []
    for row, (y0, h, top) in enumerate(((0, 24, 0), (24, 16, 8))):
        for col in range(2):
            p = Canvas(16, 24)
            for y in range(h):
                for x in range(16):
                    v = c.px[y0 + y][col * 16 + x]
                    if v:
                        p.set(x, top + y, v)
            pieces.append(p)
    return pieces, pal


def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    assert [tuple(c) for c in matron_pieces()[1]] == PALETTES[48], 'sprites: palette 48 != the Matron picture'
    data = bytearray()
    table = []
    right = {}                                                 # sheet -> first right-facing frame
    kneels = {}                                                # sheet -> its kneel up frame (side = +1)
    for name, pal, spec in SHEETS:
        frames = sheet_frames(name, spec)
        frames = frames + emotes.pose_frames(name, frames)     # cutscene poses: frames 9-16 (emotes.py)
        if name not in CUSTOM_FRAMES:                          # relit right-facing frames (field cast r2)
            right[name] = len(frames)
            frames = frames + right_frames(name, spec)
        kd = emotes.kneel_dir_frames(name, frames)             # kneel facing up and to the side (sprite review r10)
        if kd:
            kneels[name] = len(frames)
            frames = frames + kd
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
        bank_used = 32 * len(PALETTES) + 4 * len(table) + 8 * len(table) + len(table) + 2 * len(table)
        # first fit, biggest sheets first (a sheet never straddles banks): sequential packing left
        # each bank's tail empty and ran out once the cutscene poses grew (staging r3)
        used = {bk: 0 for bk in SPRITE_BANKS}
        used[SPRITE_BANKS[0]] = bank_used
        cur = {bk: bytearray() for bk in SPRITE_BANKS}
        offsets = {}
        ends = [off for (_, _, off) in table[1:]] + [len(data)]
        sheets = sorted(zip(table, ends), key=lambda t: -(t[1] - t[0][2]))
        for (name, pal, off), end in sheets:
            size = end - off
            bank = next((bk for bk in SPRITE_BANKS if used[bk] + size <= 0x8000), None)
            if bank is None:
                raise SystemExit('sprites: out of sprite banks (SPRITE_BANKS)')
            offsets[name] = (bank << 16) | (0x8000 + used[bank])
            cur[bank] += data[off:off + size]
            used[bank] += size
        chunks = [(bk, cur[bk]) for bk in SPRITE_BANKS if cur[bk]]
        if chunks[0][0] != SPRITE_BANKS[0]:
            chunks.insert(0, (SPRITE_BANKS[0], bytearray()))
        for (name, pal, off) in table:
            f.write(f' .dl ${offsets[name]:06X}\n .db {pal}\n')
        # cutscene poses: PoseFrame[sheet*8 + pose] = frame, $FF none (emotes.py)
        f.write('PoseFrame:\n')
        pt = emotes.pose_table([name for (name, _, _) in table])
        for i in range(0, len(pt), 8):
            f.write(' .db ' + ', '.join(f'${v:02X}' for v in pt[i:i + 8]) + '\n')
        # right-facing frames: RightFrame[sheet] = first of 3 (stand, step 1, step 2), $FF = mirror the left ones
        f.write('RightFrame:\n')
        rt = [right.get(name, 0xFF) for (name, _, _) in table]
        for i in range(0, len(rt), 16):
            f.write(' .db ' + ', '.join(f'${v:02X}' for v in rt[i:i + 16]) + '\n')
        # kneel facings: KneelDirFrame[sheet*2] = up frame, [sheet*2+1] = side frame, $FF none (stage.asm StPose)
        f.write('KneelDirFrame:\n')
        kt = []
        for (name, _, _) in table:
            kt += [kneels[name], kneels[name] + 1] if name in kneels else [0xFF, 0xFF]
        for i in range(0, len(kt), 16):
            f.write(' .db ' + ', '.join(f'${v:02X}' for v in kt[i:i + 16]) + '\n')
        for i, (bank, chunk) in enumerate(chunks):
            fn = f'sprites_{i}.chr'
            open(os.path.join(outdir, fn), 'wb').write(chunk)
            if i == 0:
                f.write(f".org ${bank:02X}{0x8000 + 32 * len(PALETTES) + 15 * len(table):04X}\n")
            else:
                f.write(f'.org ${bank:02X}8000\n')
            f.write(f' .incbin "gfx/{fn}"\n')
    return len(table)


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(HERE, '..', '..'))
    n = build(os.path.join(root, 'build', 'gfx'))
    emotes.write_inc(os.path.join(root, 'build', 'gfx', 'poses.inc'))
    print(f'sprites: {n} sheets')
