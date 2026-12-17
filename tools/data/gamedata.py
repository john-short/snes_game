"""Game database: items, equipment, arts, characters, enemies, formations, shops.
Single source of truth; compiled to assembly tables by tools/data/datac.py."""

# ---------------------------------------------------------------------------
# Items. id ranges: 1-49 consumables, 50-79 key items, 80-159 weapons,
# 160-219 armour, 220-254 charms.
# ---------------------------------------------------------------------------
# kind: heal_hp, heal_lp, revive, cure, escape, damage, full, key
CONSUMABLES = [
    # name,           price, kind,      power, target
    ('Tonic',           20, 'heal_hp',    60, 'ally'),
    ('Strong Tonic',    90, 'heal_hp',   240, 'ally'),
    ('Tide Draught',   900, 'heal_hp',  9999, 'ally'),
    ('Lamp Oil',        60, 'heal_lp',    20, 'ally'),
    ('Oil Cask',       250, 'heal_lp',    80, 'ally'),
    ('Smelling Salts', 120, 'revive',     25, 'ally'),
    ('Remedy',          40, 'cure',        0, 'ally'),
    ('Kelp Wrap',      150, 'heal_hp',   120, 'party'),
    ('Smoke Pot',       50, 'escape',      0, 'none'),
    ('Firecracker',     80, 'damage',     90, 'enemies'),
    ('Storm Jar',      400, 'damage',    400, 'enemies'),
    ('Starwater',     3000, 'full',        0, 'party'),
    # economy r1 (P1-3): heals that keep pace with Ch5+ HP; appended so older item ids stay put
    ('Deep Tonic',     300, 'heal_hp',   600, 'ally'),
    ('Sea Salve',      700, 'heal_hp',   300, 'party'),
]
# element of each 'damage' item (ItemTable p2 byte; bt_action.asm @damage reads it)
DAMAGE_ELEM = {'Firecracker': 'fire', 'Storm Jar': 'storm'}
KEY_ITEMS = [
    "Hob's Journal", "Ringer's Key", 'Admiralty Seal', 'Archive Pass', 'Cell Key',
    'Skerry Shard', 'Rime Shard', 'Gale Shard', 'Mire Shard', 'Veil Shard',
    'Tower Lens', 'Old Chart', 'Brass Whistle', 'Capstan Bar',
]

# weapons: name, price, attack, users (bitmask: 1 Mira 2 Osk 4 Pell 8 Tamsin)
WEAPONS = [
    ('Gaff Knife',      0,   6, 1), ('Cutlass',       240, 14, 1), ('Reef Sabre',   900, 26, 1),
    ('Keeper Blade',  2600, 40, 1), ('Dawnsteel',     0,  58, 1),
    ('Boat Hook',       0,   9, 2), ('Harpoon',       300, 18, 2), ('Whaler Spear', 1100, 31, 2),
    ('Leviathan Tine',3000, 46, 2), ('Abyss Trident',  0,  64, 2),
    ('Chalk Wand',      0,   3, 4), ('Ash Rod',       260,  8, 4), ('Prism Staff',  1000, 15, 4),
    ('Archivist Rod', 2800, 24, 4), ('Starglass',      0,  34, 4),
    ('Flintlock',       0,  12, 8), ('Naval Pistol', 1200, 28, 8), ('Rifled Pistol', 2900, 42, 8),
    ('Corvane Arms',    0,  60, 8),
    # economy r1: tier 5 (Hask trader, Ch6) and tier 6 (Ch7 gate camp; Aurora Staff is the Prime Lens's drop)
    ('Squall Sabre',  4200, 48, 1), ('Narwhal Pike',  4400, 52, 2), ('Lamplight Rod', 3800, 28, 4),
    ('Long Musket',   4000, 48, 8),
    ('Lantern Edge',  7000, 54, 1), ('Deepwater Fork', 7400, 58, 2), ('Aurora Staff',  6500, 31, 4),
    ('Sea Carbine',   7000, 55, 8),
]
# armour: name, price, defense, resist, users
ARMOUR = [
    ('Wool Coat',       0,   4,  2, 15), ('Oilskin',      150,  9,  4, 15), ('Padded Vest', 500, 15,  7, 15),
    ('Scale Jerkin',  1300, 23, 10, 3), ('Scholar Robe', 600, 10, 16, 4), ('Officer Coat', 1500, 22, 14, 8),
    ('Coral Mail',    2800, 32, 16, 3), ('Lumen Robe',   2700, 20, 30, 4), ('Tidewarden',     0, 46, 40, 15),
    # economy r1: tier 5 (Veil outfitter after Interlude A) and tier 6 (Ch7 gate camp)
    ('Reefplate',     3800, 36, 18, 3), ('Tidesilk Robe', 3600, 24, 36, 4), ('Signal Coat',  3600, 30, 22, 8),
    ('Abyssal Mail',  6800, 41, 22, 3),
    ('Gunner Coat', 6400, 37, 26, 8),   # boss round 2: Tamsin's tier 6 (her weapon is Corvane's gift)
]
# charms: name, price, effect, value
CHARMS = [
    ('Shell Charm',   200, 'def', 5), ('Gull Feather', 400, 'agi', 6), ('Ember Bead',  600, 'mag', 8),
    ('Anchor Pin',    600, 'str', 8), ('Clean Locket', 800, 'nopoison', 0), ('Night Lamp', 900, 'nosleep', 0),
    ('Lucky Coin',    900, 'luck', 20), ('Keeper Ring',   0, 'all', 6),
    ('Argus Prism',     0, 'mag', 12),
    # economy r1: unique Ch6 boss drops and the Veil late stock
    ('Cinder Scale',    0, 'def', 10), ('Reed Ring',       0, 'str', 10), ('Rime Heart',    0, 'all', 4),
    ('Gale Charm',   2500, 'agi', 12), ('Steady Hand',  3000, 'str', 14),
]

ITEM_NAMES = {}


def _register():
    ids = {}
    for i, it in enumerate(CONSUMABLES):
        ids[it[0]] = 1 + i
    for i, n in enumerate(KEY_ITEMS):
        ids[n] = 50 + i
    for i, it in enumerate(WEAPONS):
        ids[it[0]] = 80 + i
    for i, it in enumerate(ARMOUR):
        ids[it[0]] = 160 + i
    for i, it in enumerate(CHARMS):
        ids[it[0]] = 220 + i
    return ids


ITEM_IDS = _register()


def norm(s):
    return s.lower().replace(' ', '_').replace("'", '')


ITEM_BY_KEY = {norm(k): v for k, v in ITEM_IDS.items()}


def item_id(name):
    k = norm(name)
    if k not in ITEM_BY_KEY:
        raise KeyError(f'unknown item {name}')
    return ITEM_BY_KEY[k]


# ---------------------------------------------------------------------------
# Arts (skills). kind: dmg (elemental damage), heal, buff, debuff, status, revive, phys
# element: none light fire frost storm water dark
# ---------------------------------------------------------------------------
ARTS = [
    # name,          lp, kind,     power, element, target, user, level
    ('Glimmer',       3, 'dmg',      26, 'light', 'enemy',   0, 1),      # 22 -> 26 (p04: by L9-11 it hit less than Fight)
    ('Mend',          4, 'heal',     45, 'light', 'ally',    0, 3),
    ('Beacon',        6, 'buff',      0, 'light', 'party',   0, 9),      # def up
    ('Radiance',     12, 'dmg',      55, 'light', 'enemies', 0, 15),
    ('Restore',      10, 'revive',   50, 'light', 'ally',    0, 18),
    ('Lighthouse',   24, 'heal',    140, 'light', 'party',   0, 26),
    ('Keeper Flame', 30, 'dmg',     150, 'light', 'enemy',   0, 33),
    ('Undertow',      0, 'phys',    150, 'water', 'enemy',   1, 1),      # 1.5x attack, 0 lp (uses hp?)
    ('Brace',         4, 'buff',      0, 'none',  'self',    1, 6),
    ('Riptide',       8, 'phys',    120, 'water', 'enemies', 1, 12),
    ('Anchor Drop',  14, 'phys',    260, 'none',  'enemy',   1, 20),
    ('Maelstrom',    28, 'phys',    200, 'water', 'enemies', 1, 30),
    ('Spark',         3, 'dmg',      26, 'fire',  'enemy',   2, 1),
    ('Rime',          3, 'dmg',      26, 'frost', 'enemy',   2, 2),
    ('Gust',          4, 'dmg',      20, 'storm', 'enemies', 2, 5),
    ('Blaze',        10, 'dmg',      70, 'fire',  'enemies', 2, 13),
    ('Hailfall',     10, 'dmg',      70, 'frost', 'enemies', 2, 16),
    ('Thunderhead',  12, 'dmg',      85, 'storm', 'enemies', 2, 19),
    ('Lull',          6, 'status',    0, 'none',  'enemies', 2, 8),      # sleep
    ('Starfall',     36, 'dmg',     180, 'light', 'enemies', 2, 32),
    ('Aim',           0, 'phys',    130, 'none',  'enemy',   3, 1),
    ('Rally',         6, 'buff',      0, 'none',  'party',   3, 1),      # atk up
    ('Hamstring',     5, 'debuff',    0, 'none',  'enemy',   3, 4),      # agi/def down
    ('Smoke Shot',    6, 'status',    0, 'none',  'enemy',   3, 9),      # blind -> weak
    ('Field Dressing',8, 'heal',     80, 'none',  'ally',    3, 11),
    ('Broadside',    16, 'phys',    140, 'fire',  'enemies', 3, 22),
    ('Deadeye',      22, 'phys',    320, 'none',  'enemy',   3, 29),
    # economy r2 (P2): Arts past L33, one per hero (appended: learned-mask bits and menu order stay put)
    ('Grapeshot',    26, 'phys',    200, 'fire',  'enemies', 3, 36),
    ('Leviathan',    30, 'phys',    380, 'water', 'enemy',   1, 37),
    ('Tidesong',     34, 'heal',    220, 'light', 'party',   0, 38),
    ('Tempest',      40, 'dmg',     220, 'storm', 'enemies', 2, 39),
]
ART_IDS = {norm(a[0]): i for i, a in enumerate(ARTS)}


def art_id(name):
    return ART_IDS[norm(name)]


# ---------------------------------------------------------------------------
# Characters: base stats at level 1 and growth per level
# hp, lp, str, def, mag, res, agi, luck
# ---------------------------------------------------------------------------
CHARACTERS = [
    ('Mira',   (48, 12, 9, 8, 9, 8, 10, 8),   (11.0, 2.6, 1.8, 1.6, 1.8, 1.7, 1.7, 1.2), 'Gaff Knife', 'Wool Coat'),
    ('Osk',    (70, 4, 12, 11, 3, 6, 7, 6),   (15.0, 1.0, 2.3, 2.1, 0.6, 1.2, 1.2, 1.0), 'Boat Hook', 'Wool Coat'),
    ('Pell',   (38, 18, 5, 6, 13, 11, 9, 10), (8.0, 3.6, 0.9, 1.1, 2.6, 2.2, 1.6, 1.4), 'Ash Rod', 'Scholar Robe'),
    ('Tamsin', (56, 10, 11, 9, 7, 8, 13, 11), (11.5, 2.0, 2.0, 1.6, 1.3, 1.5, 2.2, 1.6), 'Flintlock', 'Oilskin'),
]
MAX_LEVEL = 50
# level a companion already has when joining (their record is built at this level)
JOIN_LEVEL = {'Mira': 1, 'Osk': 6, 'Pell': 16, 'Tamsin': 20}


def xp_for_level(lv):
    """total experience needed to reach level lv"""
    if lv <= 1:
        return 0
    return int(14 * (lv - 1) ** 2.35 + 10 * (lv - 1))


# ---------------------------------------------------------------------------
# Enemies and formations are defined in enemies.py (larger) and imported here.
# ---------------------------------------------------------------------------
from enemies import ENEMIES, FORMATIONS, ENCOUNTER_GROUPS, ENEMY_ARTS  # noqa: E402,F401

FORMATION_IDS = {}


def formation_id(name):
    for i, f in enumerate(FORMATIONS):
        if norm(f['name']) == norm(name):
            return i
    raise KeyError(f'unknown formation {name}')


SHOPS = {
    'brindle': ['Tonic', 'Lamp Oil', 'Remedy', 'Smoke Pot', 'Cutlass', 'Oilskin', 'Shell Charm'],
    'gallow': ['Tonic', 'Strong Tonic', 'Lamp Oil', 'Remedy', 'Smelling Salts', 'Firecracker',
               'Oilskin', 'Padded Vest', 'Gull Feather', 'Anchor Pin'],   # no Harpoon: three chests hold it
    'abbey': ['Tonic', 'Strong Tonic', 'Lamp Oil', 'Oil Cask', 'Remedy', 'Smelling Salts', 'Kelp Wrap',
              'Reef Sabre', 'Whaler Spear', 'Scale Jerkin', 'Clean Locket'],
    'veil': ['Tonic', 'Strong Tonic', 'Lamp Oil', 'Oil Cask', 'Remedy', 'Smelling Salts', 'Kelp Wrap', 'Storm Jar',
             'Night Lamp', 'Ember Bead'],
    # economy r1: no Keeper Blade / Prism Staff here (the Archive's chests give both)
    'veil_arms': ['Leviathan Tine', 'Scholar Robe', 'Coral Mail', 'Gull Feather', 'Lucky Coin'],
    # Ch5: the purser's slops in Tamsin's sea chest (fort barracks, after Tamsin joins)
    'kestrel': ['Coral Mail', 'Lumen Robe', 'Officer Coat', 'Strong Tonic', 'Deep Tonic', 'Oil Cask', 'Smelling Salts', 'Remedy', 'Storm Jar', 'Tide Draught'],
    # Ch6 tier 1: Hask's whaler-smith (from the Ch6 start)
    'hask': ['Squall Sabre', 'Narwhal Pike', 'Lamplight Rod', 'Long Musket', 'Deep Tonic', 'Sea Salve', 'Oil Cask',
             'Tide Draught', 'Smelling Salts', 'Smoke Pot'],
    # Ch6 tier 2: the Veil outfitter's late stock (after Interlude A, IA_DONE)
    'veil_late': ['Reefplate', 'Tidesilk Robe', 'Signal Coat', 'Leviathan Tine', 'Coral Mail', 'Gale Charm',
                  'Steady Hand', 'Lucky Coin'],
    # Ch7: the gate camp sutler (gate_mouth)
    'gate_camp': ['Lantern Edge', 'Deepwater Fork', 'Abyssal Mail', 'Gunner Coat', 'Deep Tonic', 'Sea Salve',
                  'Oil Cask', 'Tide Draught', 'Starwater', 'Smelling Salts'],
    # boss round 2 (economy r2 P2): the keepers' cache in clock_crown (Ch8 save room), an honesty box; late gold's sink
    'clock_cache': ['Deep Tonic', 'Sea Salve', 'Tide Draught', 'Starwater', 'Oil Cask', 'Smelling Salts', 'Remedy',
                    'Gale Charm', 'Steady Hand'],
}


def shop_id(name):
    return list(SHOPS).index(name)


# ---------------------------------------------------------------------------
# Menu descriptions (max 28 characters). Equipment lines are generated.
# ---------------------------------------------------------------------------
ITEM_DESC = {
    'Tonic': 'Heals one ally 60 HP.',
    'Strong Tonic': 'Heals one ally 240 HP.',
    'Tide Draught': 'Fully restores one ally.',
    'Lamp Oil': 'Gives one ally 20 LP.',
    'Oil Cask': 'Gives one ally 80 LP.',
    'Smelling Salts': 'Revives a fallen ally.',
    'Remedy': 'Cures poison, sleep, blind.',
    'Kelp Wrap': 'Restores 120 HP to party.',
    'Smoke Pot': 'Escape from any battle.',
    'Firecracker': 'Blasts all foes with fire.',
    'Storm Jar': 'Lightning hits all foes.',
    'Starwater': 'Revives and heals allies.',
    'Deep Tonic': 'Heals one ally 600 HP.',
    'Sea Salve': 'Restores 300 HP to party.',
    "Hob's Journal": "Hob's notes. He hid them.",
    "Ringer's Key": 'Opens the abbey belfry.',
    'Admiralty Seal': 'A fouled anchor, in lead.',
    'Archive Pass': 'Admits you to the Archive.',
    'Cell Key': "Vash's key. The oubliette.",
    'Skerry Shard': "Skerry Light's heart. Warm.",
    'Rime Shard': "Rime Light's heart. Frosted.",
    'Gale Shard': "Gale Rock's heart. Cold.",
    'Mire Shard': "Mire Light's heart, in reed.",
    'Veil Shard': "Veil's heart. Prism-bright.",
    'Tower Lens': "Warms toward a dark shard.",
    'Old Chart': 'A chart of the drowned sea.',
    'Brass Whistle': 'Calls the ferry at docks.',
    'Capstan Bar': 'Levers a ship\'s capstan.',
    'Argus Prism': 'A shard of the Argus. Magic +12.',
}
ART_DESC = {
    'Glimmer': 'A dart of light. One foe.',
    'Mend': 'Heals one ally.',
    'Beacon': 'Raises party defense.',
    'Radiance': 'Light sears all foes.',
    'Restore': 'Revives a fallen ally.',
    'Lighthouse': 'A beam that heals allies.',
    'Keeper Flame': "A keeper's flame. One foe.",
    'Undertow': 'A heavy blow. Costs no LP.',
    'Brace': 'Raises own defense.',
    'Riptide': 'Sweeping blow, all foes.',
    'Anchor Drop': 'Crushing blow on one foe.',
    'Maelstrom': 'Whirlpool strikes all foes.',
    'Spark': 'Fire on one foe.',
    'Rime': 'Frost on one foe.',
    'Gust': 'Wind buffets all foes.',
    'Blaze': 'Flames engulf all foes.',
    'Hailfall': 'Hail pelts all foes.',
    'Thunderhead': 'Lightning on all foes.',
    'Lull': 'Puts all foes to sleep.',
    'Starfall': 'Falling stars, all foes.',
    'Aim': 'A careful shot. No LP.',
    'Rally': 'Raises party attack.',
    'Hamstring': 'Lowers a foe\'s speed, def.',
    'Smoke Shot': 'Blinds one foe.',
    'Field Dressing': 'Heals one ally well.',
    'Broadside': 'Fiery volley, all foes.',
    'Deadeye': 'A deadly shot on one foe.',
    'Grapeshot': 'Scattershot, all foes.',
    'Leviathan': 'Crushing tide, one foe.',
    'Tidesong': 'Heals the party greatly.',
    'Tempest': 'A storm on all foes.',
}
