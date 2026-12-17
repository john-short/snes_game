"""Enemy roster, enemy arts, formations and encounter groups.

Stats derive from a level and per-enemy multipliers so the whole game can be
rebalanced from the curves below (see tools/data/balance.py for the simulator).
"""

ELEMENTS = ['light', 'fire', 'frost', 'storm', 'water', 'dark', 'phys']   # 'phys' (bit 6): resist only = armour, Fight does half


def emask(names):
    m = 0
    for n in names.split():
        m |= 1 << ELEMENTS.index(n)
    return m


# ---------------------------------------------------------------------------
# Enemy-only arts. Appended after the party ARTS in the art table.
# name, kind, power, element, target, status
# kind: phys / dmg / heal / status / drain / buff
# status: poison sleep blind silence weak (or '-')
# ---------------------------------------------------------------------------
ENEMY_ARTS = [
    ('Pinch',        'phys', 130, 'none',  'one',  '-'),
    ('Peck',         'phys', 110, 'none',  'one',  '-'),
    ('Bubble Jet',   'dmg',   22, 'water', 'one',  '-'),
    ('Sting',        'phys', 100, 'none',  'one',  'poison'),
    ('Screech',      'status', 0, 'none',  'all',  'sleep'),
    ('Ink Spray',    'status', 0, 'dark',  'one',  'blind'),
    ('Toll',         'dmg',   40, 'dark',  'all',  '-'),
    ('Dirge',        'status', 0, 'dark',  'all',  'silence'),
    ('Drain',        'drain', 32, 'dark',  'one',  '-'),
    ('Tidal Rush',   'dmg',   60, 'water', 'all',  '-'),
    ('Volley',       'phys',  90, 'none',  'all',  '-'),
    ('Ember Spit',   'dmg',   50, 'fire',  'one',  '-'),
    ('Flame Wave',   'dmg',   70, 'fire',  'all',  '-'),
    ('Frost Breath', 'dmg',   70, 'frost', 'all',  '-'),
    ('Icicle',       'dmg',   65, 'frost', 'one',  '-'),
    ('Thunderclap',  'dmg',   55, 'storm', 'all',  '-'),
    ('Gale',         'dmg',   30, 'storm', 'all',  '-'),
    ('Bog Spit',     'phys',  90, 'water', 'one',  'poison'),
    ('Glare',        'dmg',   75, 'light', 'one',  '-'),
    ('Prism Ray',    'dmg',   90, 'light', 'all',  '-'),
    ('Crush',        'phys', 170, 'none',  'one',  '-'),
    ('Cannon',       'phys', 140, 'fire',  'all',  '-'),
    ('Regrow',       'heal',  80, 'none',  'self', '-'),
    ('Rally Cry',    'buff',   0, 'none',  'self', '-'),
    ('Gnaw',         'phys', 115, 'none',  'one',  'weak'),
    ('Lure',         'status', 0, 'light', 'one',  'sleep'),
    ('Abyss Gaze',   'dmg',  110, 'dark',  'all',  '-'),
    ('Tick',         'dmg',   60, 'dark',  'one',  '-'),
    ('Rewind',       'heal', 200, 'none',  'self', '-'),
    ('Starve Light', 'drain', 60, 'dark',  'all',  '-'),
    ('Pendulum',     'phys', 200, 'none',  'one',  '-'),
    ('Broadside',    'phys', 150, 'fire',  'all',  '-'),
    ('Command',      'buff',   0, 'none',  'self', '-'),
    ('Last Light',   'dmg',  160, 'dark',  'all',  '-'),
    ('Flutter',      'dmg',   30, 'storm', 'all',  '-'),
    ('Beam Sweep',   'dmg',  100, 'light', 'one',  '-'),
    ('Lens Flare',   'status', 0, 'light', 'all',  'blind'),
    ('Glint',        'dmg',   50, 'light', 'one',  '-'),
    ('Swallow',      'status', 0, 'water', 'one',  'swallow'),   # the Mire Mother: fire on her frees them
    ('Tend',         'heal',  40, 'light', 'ally', '-'),     # a drowned monk tends a brother; undead burn (ONBOARDING B5)
    ('Tonic',        'heal',  20, 'none',  'self', '-'),     # a slime gulps a washed-up Tonic (ONBOARDING B3)
    ('Flit',         'status', 0, 'none',  'self', '-'),     # the Roost Bat darts about: does nothing (p02b)
    ('Firecracker',  'dmg',   26, 'fire',  'self', '-'),     # a hurt Ship Rat gnaws a washed-up one: it goes off in its
                                                              # face, a weak hit (playtest p04: two Firecrackers carried
                                                              # to the Queen and never seen as an attack)
]


# ---------------------------------------------------------------------------
# Enemies.
#   name, level, art (archetype:variant), mults (hp atk def mag res agi),
#   weak, resist, ai [(weight, action)], drop (item, chance/256), flags
# action: 'attack' or an enemy art name. ai2 (optional) is used below 50% HP.
# ---------------------------------------------------------------------------
def E(name, level, art, mult=(1, 1, 1, 1, 1, 1), weak='', resist='', ai=None, drop=None,
      ai2=None, boss=False, xp=1.0, gold=1.0, undead=False, last=None):
    """last: a boss's last line, shown in a story box after its death (the Warden's arms; up to two
    lines of ~38 characters, '\n' between them)."""
    return dict(name=name, level=level, art=art, mult=mult, weak=weak, resist=resist,
                ai=ai or [(1, 'attack')], ai2=ai2, drop=drop, boss=boss, xp=xp, gold=gold,
                undead=undead, last=last)


ENEMIES = [
    # ---- chapter 1: Brindle Isle and Gull Cave (lv 1-4) ----
    # xp=2.0: half as many fights to the same levels (whole-game flow review r1: ~60 fights in Ch1's first hour)
    E('Shore Crab',   1, 'crab:red',      (1.0, 0.9, 1.4, 0.5, 0.6, 0.7), weak='fire', ai=[(3, 'attack'), (1, 'Pinch')], drop=('Tonic', 40), xp=2.0),
    E('Gull Raider',  1, 'gull:white',    (0.8, 1.0, 0.7, 0.5, 0.8, 1.4), weak='storm', ai=[(3, 'attack'), (1, 'Peck')], drop=('Tonic', 30), xp=2.0),
    E('Brine Slime',  2, 'slime:green',   (1.2, 0.8, 0.8, 0.8, 1.0, 0.6), weak='fire', resist='water', ai=[(4, 'attack'), (1, 'Bubble Jet')], ai2=[(1, 'Tonic'), (4, 'attack')], drop=('Lamp Oil', 20), xp=2.0),
    E('Cave Bat',     3, 'bat:brown',     (0.8, 0.85, 0.7, 0.6, 0.8, 1.6), weak='light', ai=[(6, 'attack'), (1, 'Screech')], drop=('Remedy', 16), xp=2.0),
    E('Glow Jelly',   3, 'jelly:blue',    (1.0, 0.8, 0.8, 1.2, 1.2, 0.8), weak='storm', resist='water', ai=[(2, 'attack'), (2, 'Sting')], drop=('Lamp Oil', 20), xp=2.0),
    E('Tide Eel',     4, 'eel:teal',      (1.0, 1.0, 0.9, 0.8, 0.8, 1.1), weak='storm', resist='water', ai=[(3, 'attack'), (1, 'Bubble Jet')], drop=('Tonic', 50), xp=2.0),
    # boss 1
    E('Hermit King',  5, 'crab_boss:gold', (2.3, 1.0, 1.1, 0.8, 1.0, 0.7), weak='fire', resist='water', boss=True, xp=6, gold=5,
      ai=[(3, 'attack'), (2, 'Pinch'), (1, 'Bubble Jet')], ai2=[(3, 'attack'), (3, 'Pinch'), (1, 'Bubble Jet'), (1, 'Rally Cry')], drop=('Shell Charm', 256)),

    # ---- chapter 2: Dry Flats (lv 4-7) ----
    # playtest p03: solo L6 Mira fell to 29% in two Mudskippers, 4% in Eel + Mudskipper (3 Tonics): hits eased
    E('Mudskipper',   4, 'fish:mud',      (1.0, 0.8, 0.9, 0.6, 0.8, 1.2), weak='frost', ai=[(1, 'attack')], drop=('Tonic', 40)),
    E('Flats Crab',   5, 'crab:sand',     (1.0, 1.0, 1.5, 0.5, 0.6, 0.7), weak='fire', ai=[(3, 'attack'), (1, 'Pinch')], drop=('Tonic', 40)),
    E('Skua',         5, 'gull:brown',    (0.8, 1.0, 0.8, 0.5, 0.8, 1.5), weak='storm', ai=[(4, 'attack'), (2, 'Peck'), (1, 'Screech')], drop=('Remedy', 16)),
    E('Sand Ray',     6, 'ray:sand',      (1.1, 1.0, 1.0, 1.0, 1.0, 1.0), weak='frost', ai=[(2, 'attack'), (1, 'Sting')], drop=('Lamp Oil', 20)),
    E('Stranded Eel', 6, 'eel:grey',      (1.15, 0.95, 0.9, 0.9, 0.8, 1.0), weak='storm', ai=[(3, 'attack'), (1, 'Bubble Jet')], drop=('Strong Tonic', 20)),
    E('Dune Slime',   6, 'slime:sand',    (1.2, 0.95, 0.8, 0.8, 1.0, 0.6), weak='frost', ai=[(3, 'attack'), (1, 'Gnaw')], drop=('Remedy', 16)),
    # the Halvard
    # p04: a rat under half HP gnaws a Firecracker at once (a non-boss takes its ai2's first entry once, like the
    # Brine Slime's Tonic): the item's name and a big fire weak hit, the lesson the Bilge Queen tests
    E('Ship Rat',     7, 'rat:brown',     (0.9, 0.95, 0.8, 0.5, 0.7, 1.5), weak='fire', ai=[(3, 'attack'), (1, 'Gnaw')],
      ai2=[(1, 'Firecracker'), (6, 'attack'), (2, 'Gnaw')], drop=('Remedy', 16)),
    E('Sea Louse',    7, 'louse:grey',    (1.1, 0.95, 1.2, 0.5, 0.8, 0.9), weak='fire', resist='water', ai=[(3, 'attack'), (1, 'Bubble Jet')], drop=('Tonic', 60)),
    E('Barnacle Lurker', 8, 'lurker:barnacle', (1.35, 0.95, 1.3, 0.8, 1.0, 0.5), weak='light storm', resist='water phys', ai=[(4, 'attack'), (1, 'Pinch'), (1, 'Regrow')], drop=('Strong Tonic', 40), xp=1.3, gold=1.3),   # light: p04 (Glimmer had no target in the Halvard)
    # boss 2
    # p04: "none of the arts made any difference compared to just spamming fight" (Glimmer 27 vs Fight 33, Undertow
    # resisted, 2 Firecrackers unused). Now a bilge-dark thing hates light too (Glimmer ~2x Fight, a weak flash on
    # the first cast) and she is tougher, so Fight-and-Tonic is the slow way, Glimmer/Firecrackers the quick one.
    E('Bilge Queen',  9, 'isopod_boss:bilge', (4.13, 1.38, 1.2, 1.3, 1.0, 0.7), weak='fire light', resist='water', boss=True, xp=10, gold=6,
      ai=[(3, 'attack'), (2, 'Gnaw'), (1, 'Bubble Jet')], ai2=[(4, 'attack'), (2, 'Gnaw'), (1, 'Tidal Rush')], drop=('Anchor Pin', 256)),

    # ---- chapter 3: Sunken Abbey (party arrives L10, leaves ~L13) ----
    E('Acolyte',      10, 'robed:tide',    (1.0, 0.9, 0.9, 1.0, 1.1, 1.0), weak='light', ai=[(2, 'attack'), (2, 'Bubble Jet'), (1, 'Dirge')], drop=('Lamp Oil', 20)),
    E('Sexton Beetle', 9, 'beetle:sexton', (0.9, 0.85, 1.1, 0.5, 0.7, 1.1), weak='fire', ai=[(3, 'attack'), (1, 'Pinch')], drop=('Remedy', 16)),
    E('Bell Imp',     9,  'imp:bronze',    (0.8, 0.85, 1.1, 0.95, 1.1, 1.2), weak='storm', ai=[(3, 'attack'), (1, 'Toll')], drop=('Lamp Oil', 20)),
    E('Drowned Monk', 10, 'ghost:sea',     (1.0, 0.85, 0.8, 1.1, 1.4, 0.9), weak='light', resist='dark water', undead=True, ai=[(2, 'attack'), (1, 'Drain'), (1, 'Dirge'), (1, 'Tend')], drop=('Smelling Salts', 40)),
    E('Barnacle Knight', 11, 'knight:barnacle', (1.25, 0.95, 1.3, 0.6, 0.8, 0.7), weak='storm', resist='water phys', ai=[(3, 'attack'), (1, 'Crush')], drop=('Strong Tonic', 50)),
    E('Abbey Jelly',  10, 'jelly:violet', (1.0, 0.8, 0.8, 1.05, 1.2, 0.8), weak='storm', resist='water dark', ai=[(2, 'attack'), (1, 'Sting'), (1, 'Drain')], drop=('Oil Cask', 20)),
    # boss 2
    E('Bellwraith',   12, 'wraith_boss:bell', (2.8, 1.0, 1.15, 1.15, 1.25, 0.9), weak='light', resist='dark water', boss=True, undead=True, xp=6, gold=5,
      ai=[(2, 'attack'), (2, 'Toll'), (1, 'Dirge')], ai2=[(1, 'attack'), (2, 'Toll'), (1, 'Drain'), (1, 'Dirge')], drop=('Night Lamp', 256)),

    # ---- chapter 4: Veil and the Archive Tower (party arrives L14 with Pell, leaves ~L18) ----
    # ---- the pilgrim road, between the abbey and Veil (lv 15-16) ----
    E('Mire Ray',     15, 'ray:mire',      (1.05, 0.85, 1.0, 1.0, 1.0, 1.0), weak='frost', ai=[(3, 'attack'), (1, 'Sting')], drop=('Remedy', 16)),
    E('Silt Louse',   15, 'louse:silt',    (1.0, 0.9, 1.2, 0.6, 0.8, 0.9), weak='fire', ai=[(3, 'attack'), (1, 'Pinch')], drop=('Strong Tonic', 30)),
    E('Pilgrim Shade', 15, 'ghost:pilgrim', (0.85, 0.8, 0.8, 0.9, 1.2, 1.0), weak='light', resist='dark water', undead=True, ai=[(3, 'attack'), (1, 'Drain'), (1, 'Dirge')], drop=('Smelling Salts', 40)),
    E('Reef Knight',  16, 'knight:reef',   (1.2, 0.95, 1.3, 0.6, 0.8, 0.7), weak='storm', resist='water phys', ai=[(3, 'attack'), (1, 'Crush')], drop=('Strong Tonic', 50)),
    E('Inkling',      16, 'slime:ink',    (1.0, 0.9, 0.8, 1.1, 1.1, 0.9), weak='light fire', resist='dark', ai=[(3, 'attack'), (1, 'Ink Spray')], drop=('Remedy', 16)),
    E('Book Moth',    16, 'moth:paper',   (0.8, 0.85, 0.7, 1.0, 1.0, 1.5), weak='fire', ai=[(4, 'attack'), (1, 'Screech'), (1, 'Flutter')], drop=('Lamp Oil', 20)),
    E('Proctor',      17, 'robed:proctor', (1.1, 1.0, 1.1, 1.0, 1.1, 1.0), weak='dark storm', ai=[(3, 'attack'), (1, 'Glare'), (1, 'Rally Cry')], drop=('Strong Tonic', 50)),
    E('Brass Owl',    17, 'owl:brass',    (0.9, 0.95, 1.4, 0.9, 1.0, 1.3), weak='storm water', ai=[(2, 'attack'), (1, 'Peck'), (1, 'Screech')], drop=('Gull Feather', 12)),
    E('Folio Golem',  18, 'golem:paper',  (1.5, 1.05, 1.2, 0.6, 0.8, 0.6), weak='fire', ai=[(3, 'attack'), (1, 'Crush')], drop=('Strong Tonic', 60)),
    E('Proctor-General', 16, 'robed:ambry', (4.2, 1.4, 1.2, 1.54, 1.2, 1.0), weak='dark storm', boss=True, xp=4, gold=3,
      ai=[(3, 'attack'), (2, 'Glare'), (1, 'Rally Cry')], drop=('Anchor Pin', 256)),
    # boss 3
    E('Index Engine', 18, 'engine_boss:brass', (5.07, 1.0, 1.3, 1.1, 1.2, 0.9), weak='storm water', resist='light dark', boss=True, xp=6, gold=5,
      ai=[(2, 'attack'), (2, 'Glare'), (1, 'Tick')], ai2=[(2, 'attack'), (2, 'Prism Ray'), (1, 'Tick'), (1, 'Regrow')], drop=('Ember Bead', 256)),

    # ---- chapter 5: the Shoals and Fort Corvane (the bots arrive L24 and the yard's only fights are the beam's, so xp 1.0: ~5 fights a level, L24 -> ~28; PLAN_CH5-8.md 2) ----
    E('Shoal Ray',    21, 'ray:night',     (1.05, 0.9, 1.0, 1.0, 1.0, 1.05), weak='frost', ai=[(3, 'attack'), (1, 'Sting')], drop=('Remedy', 16), xp=1.0),
    E('Brine Louse',  21, 'louse:brine',   (1.0, 0.9, 1.25, 0.6, 0.8, 0.9), weak='fire', resist='water', ai=[(3, 'attack'), (1, 'Pinch')], drop=('Strong Tonic', 30), xp=1.0),
    E('Coral Knight', 22, 'knight:coral',  (1.2, 0.95, 1.3, 0.6, 0.8, 0.7), weak='storm', resist='water phys', ai=[(3, 'attack'), (1, 'Crush')], drop=('Deep Tonic', 20), xp=1.0),
    E('Shoal Shark',  23, 'shark:shoal',   (1.5, 1.1, 1.0, 0.7, 0.9, 1.1), weak='storm', resist='water', ai=[(3, 'attack'), (1, 'Gnaw'), (1, 'Tidal Rush')], drop=('Kelp Wrap', 30), xp=1.25),
    E('Marine',       23, 'soldier:navy', (1.1, 1.0, 1.1, 0.8, 0.9, 1.0), weak='storm', ai=[(3, 'attack'), (1, 'Volley')], drop=('Deep Tonic', 20), xp=1.0),
    E('Watch Hound',  22, 'hound:black',  (0.95, 1.05, 0.85, 0.5, 0.8, 1.4), weak='fire', ai=[(3, 'attack'), (1, 'Gnaw')], drop=('Remedy', 16), xp=1.0),
    E('Gun Drone',    24, 'drone:iron',   (1.0, 1.0, 1.4, 1.0, 1.0, 1.1), weak='storm water', ai=[(3, 'attack'), (1, 'Cannon')], drop=('Storm Jar', 30), xp=1.0),
    E('Marine Captain', 25, 'soldier:red', (1.4, 1.1, 1.15, 1.0, 1.0, 1.05), weak='storm', ai=[(2, 'attack'), (1, 'Volley'), (1, 'Rally Cry')], drop=('Oil Cask', 40), xp=1.1),
    E('Signal Bosun', 24, 'bosun:signal', (1.3, 1.05, 1.0, 1.0, 1.0, 0.9), weak='storm', ai=[(3, 'attack'), (1, 'Lens Flare'), (1, 'Rally Cry')], drop=('Lamp Oil', 20), xp=1.1),
    # boss 4: he spends his marines to rally himself
    E('Commodore Vash', 23, 'soldier_boss:gold', (6.32, 1.1, 1.2, 1.05, 1.05, 1.05), weak='storm', boss=True, xp=3.5, gold=4,
      ai=[(3, 'attack'), (1, 'Volley'), (1, 'Rally Cry')], ai2=[(2, 'attack'), (2, 'Broadside'), (1, 'Rally Cry')], drop=('Anchor Pin', 256)),
    # boss 5: the great lens on its turret (Mode 7 in battle, see battle/bt_mode7.asm)
    E('The Argus',    26, 'm7:lens', (4.0, 1.15, 1.2, 1.26, 1.1, 0.9), weak='storm water', resist='light fire', boss=True, xp=4, gold=4,
      ai=[(2, 'attack'), (2, 'Beam Sweep'), (1, 'Lens Flare')], ai2=[(1, 'attack'), (3, 'Beam Sweep'), (1, 'Cannon'), (1, 'Lens Flare')], drop=('Argus Prism', 256)),
    # the lens's three brass shutters (Mode 7 picture regions, see tools/art/m7_argus.py): each throws its own glint
    E('Argus Shutter', 23, 'm7:shutter', (0.55, 0.8, 1.2, 0.7, 1.0, 0.8), weak='storm', resist='light', xp=0.5,
      ai=[(3, 'attack'), (1, 'Glint')]),

    # ---- chapter 6: the five towers (lv 18-28) ----
    # Ember Reef
    E('Magma Crab',   26, 'crab:magma',   (1.1, 1.1, 1.5, 0.8, 0.9, 0.7), weak='frost water', resist='fire phys', ai=[(3, 'attack'), (1, 'Ember Spit')], drop=('Deep Tonic', 24)),
    E('Salamander',   26, 'lizard:fire',  (1.1, 1.1, 1.0, 1.2, 1.0, 1.2), weak='frost water', resist='fire', ai=[(2, 'attack'), (2, 'Ember Spit')], drop=('Storm Jar', 30)),
    E('Coral Golem',  27, 'golem:coral',  (1.7, 1.2, 1.4, 0.6, 0.9, 0.5), weak='storm', resist='fire water phys', ai=[(3, 'attack'), (1, 'Crush')], drop=('Sea Salve', 20)),
    E('Cinder Matron', 28, 'matron_boss:fire', (4.5, 1.15, 1.25, 0.72, 1.25, 1.0), weak='frost water', resist='fire', boss=True, xp=5, gold=5,
      ai=[(3, 'attack'), (2, 'Ember Spit'), (1, 'Flame Wave')], ai2=[(2, 'attack'), (1, 'Flame Wave'), (1, 'Ember Spit'), (1, 'Regrow')], drop=('Cinder Scale', 256)),
    # Frost Spire
    E('Ice Wisp',     38, 'wisp:ice',     (0.8, 0.8, 1.0, 1.15, 1.4, 1.3), weak='fire', resist='frost', ai=[(1, 'attack'), (2, 'Icicle')], drop=('Oil Cask', 40)),
    E('Rime Seal',    39, 'seal:white',   (1.15, 0.95, 1.1, 0.9, 1.0, 0.8), weak='fire storm', resist='frost water', ai=[(4, 'attack'), (1, 'Frost Breath')], drop=('Sea Salve', 20)),
    E('Rime Walker',  39, 'knight:ice',   (1.4, 1.2, 1.4, 0.8, 1.0, 0.8), weak='fire', resist='frost', ai=[(3, 'attack'), (1, 'Icicle')], drop=('Deep Tonic', 24)),
    # The Hoarfrost (the Rime Light, Mira alone): a light-taker; blows and light barely touch it, and it is
    # undead to the engine, so a heal burns it (Mend on a foe: Left from the ally cursor, bt_menu.asm)
    E('The Hoarfrost', 40, 'golem_boss:ice', (0.96, 0.6, 4.0, 0.7, 4.0, 0.7), weak='fire', resist='frost water', boss=True, undead=True, xp=5, gold=5,
      ai=[(2, 'attack'), (2, 'Drain'), (1, 'Icicle')], ai2=[(2, 'Drain'), (1, 'Icicle'), (1, 'attack')], drop=('Rime Heart', 256)),
    # the Rime Light's top floors, Mira alone: one small foe at a time
    E('Snow Wisp',    36, 'wisp:ice',     (0.5, 0.5, 0.8, 0.6, 1.0, 1.2), weak='fire light', resist='frost', ai=[(2, 'attack'), (1, 'Icicle')], drop=('Deep Tonic', 40), xp=1.5),
    E('Hoar Hare',    36, 'hare:frost',   (0.45, 0.5, 0.7, 0.6, 0.9, 1.4), weak='fire', resist='frost', ai=[(3, 'attack'), (1, 'Icicle')], drop=('Deep Tonic', 40), xp=1.5),
    # Interlude B: the Tern's company on the Rime Shelf edge (fought only without the Kestrel's crew list)
    E('Kestrel Hand', 38, 'soldier:navy', (1.1, 0.9, 1.1, 0.9, 1.0, 1.0), weak='storm', ai=[(3, 'attack'), (1, 'Volley')], drop=('Deep Tonic', 32), xp=0.6),
    E('Kestrel Bosun', 39, 'soldier:red', (2.4, 1.0, 1.2, 1.0, 1.0, 1.0), weak='storm', boss=True, ai=[(2, 'attack'), (1, 'Volley'), (1, 'Rally Cry')], drop=('Oil Cask', 256), xp=2),
    # Gale Rock
    E('Storm Gull',   27, 'gull:storm',   (0.9, 1.1, 0.8, 1.0, 1.0, 1.3), resist='storm', weak='frost', ai=[(3, 'attack'), (1, 'Gale'), (1, 'Peck')], drop=('Gull Feather', 20)),
    E('Volt Jelly',   27, 'jelly:yellow', (1.1, 0.8, 0.9, 1.0, 1.3, 0.9), weak='frost', resist='storm water', ai=[(4, 'Sting'), (1, 'Thunderclap')], drop=('Storm Jar', 30)),
    E('Gale Harpy',   28, 'harpy:storm',  (1.2, 1.2, 1.0, 1.1, 1.0, 1.4), weak='frost', resist='storm', ai=[(3, 'attack'), (1, 'Gale'), (1, 'Peck')], drop=('Oil Cask', 40)),
    E('Station Marine', 28, 'soldier:navy', (1.2, 1.1, 1.15, 0.9, 1.0, 1.0), weak='storm', ai=[(3, 'attack'), (1, 'Volley')], drop=('Deep Tonic', 20), xp=0.6),
    E('Station Sergeant', 29, 'soldier:red', (1.6, 1.15, 1.2, 1.0, 1.0, 1.05), weak='storm', ai=[(2, 'attack'), (1, 'Volley'), (1, 'Rally Cry')], drop=('Oil Cask', 100), xp=0.8),
    E('Tempest Roc',  30, 'roc_boss:storm', (5.85, 1.44, 1.2, 1.02, 1.2, 1.05), weak='frost', resist='storm', boss=True, xp=5, gold=5,
      ai=[(3, 'attack'), (1, 'Gale'), (2, 'Peck')], ai2=[(3, 'attack'), (2, 'Thunderclap'), (1, 'Gale'), (1, 'Peck')], drop=('Rifled Pistol', 256)),
    # Mire Light
    E('Bog Toad',     31, 'toad:bog',     (1.3, 1.1, 1.0, 1.0, 1.0, 0.9), weak='fire', resist='water', ai=[(2, 'attack'), (2, 'Bog Spit')], drop=('Remedy', 16), xp=0.7),
    E('Mire Leech',   32, 'eel:mire',     (1.2, 1.1, 0.9, 1.0, 1.0, 1.0), weak='fire', resist='water', ai=[(2, 'attack'), (2, 'Drain')], drop=('Sea Salve', 20), xp=0.7),
    E('Peat Shambler', 33, 'golem:peat',  (1.8, 1.2, 1.2, 0.8, 1.0, 0.5), weak='fire', resist='water', ai=[(2, 'attack'), (1, 'Crush'), (1, 'Regrow')], drop=('Deep Tonic', 28), xp=0.7),
    E('Mire Mother',  33, 'toad_boss:mire', (6.88, 1.54, 1.1, 1.28, 1.2, 0.9), weak='fire', resist='water', boss=True, xp=5, gold=5,
      ai=[(2, 'attack'), (2, 'Bog Spit'), (1, 'Tidal Rush'), (1, 'Swallow')], ai2=[(1, 'attack'), (2, 'Tidal Rush'), (2, 'Swallow'), (1, 'Regrow')], drop=('Reed Ring', 256)),
    # The Veil Lantern (Ch6 tier 2; either order with the Mire: the bots arrive L32-36)
    E('Prism Wisp',   33, 'wisp:prism',   (0.8, 0.8, 0.9, 0.85, 1.2, 1.2), weak='dark', resist='light', ai=[(2, 'attack'), (1, 'Glare')], drop=('Oil Cask', 50)),
    E('Glass Golem',  35, 'golem:glass',  (1.5, 1.1, 1.4, 0.8, 0.6, 0.6), weak='storm', resist='light phys', ai=[(3, 'attack'), (1, 'Crush')], drop=('Deep Tonic', 28)),
    E('Mirror Knight', 34, 'knight:mirror', (1.1, 0.95, 1.05, 0.7, 1.0, 1.0), weak='dark', resist='light', ai=[(4, 'attack'), (1, 'Prism Ray')], drop=('Tide Draught', 8)),
    # boss: the Index Engine's master lens; its Reflection takes the blows meant for it
    E('The Prime Lens', 36, 'crystal_boss:glass', (3.92, 1.1, 1.0, 0.88, 1.0, 0.9), weak='dark', resist='light', boss=True, xp=5, gold=5,
      ai=[(2, 'attack'), (2, 'Glare'), (1, 'Prism Ray')], ai2=[(2, 'Glare'), (1, 'Prism Ray'), (1, 'Lens Flare'), (1, 'attack')], drop=('Aurora Staff', 256)),
    E('Reflection',   34, 'wisp:prism',   (0.6, 0.7, 0.9, 1.0, 1.1, 1.1), weak='dark', resist='light', ai=[(2, 'Glint'), (1, 'Glare')], xp=0.3),
    # the frigate Sable's landing party in the Lantern Square (minor boss)
    E('Sable Marine', 34, 'soldier:navy', (1.2, 1.1, 1.15, 0.9, 1.0, 1.0), weak='storm', ai=[(3, 'attack'), (1, 'Volley')], drop=('Deep Tonic', 20), xp=0.6),
    E('Captain Orme', 35, 'captain:orme', (3.44, 1.32, 1.2, 1.2, 1.1, 1.05), weak='storm', boss=True, xp=3, gold=4,
      ai=[(2, 'attack'), (1, 'Volley'), (1, 'Rally Cry')], ai2=[(2, 'attack'), (1, 'Command'), (1, 'Volley')], drop=('Tide Draught', 256)),
    E('Bombard',      34, 'sledgegun:iron',(1.5, 1.2, 1.6, 1.0, 1.0, 0.6), weak='storm water', ai=[(1, 'attack'), (2, 'Cannon')], xp=0.8),

    # World-map basins (sand-yacht fights; pictures in tools/art/painted_ch6.py)
    E('Cinder Gull',  24, 'gull:cinder',  (0.9, 1.1, 0.8, 1.1, 1.0, 1.5), weak='frost water', resist='fire', ai=[(2, 'attack'), (1, 'Ember Spit'), (1, 'Peck')], drop=('Storm Jar', 16)),
    E('Wreck Picker', 24, 'picker:wreck', (1.3, 1.1, 1.4, 0.7, 0.9, 0.8), weak='storm', resist='water', ai=[(3, 'attack'), (1, 'Pinch'), (1, 'Gnaw')], drop=('Deep Tonic', 20)),
    E('Rot Heron',    30, 'heron:rot',    (1.1, 1.2, 0.9, 1.0, 1.0, 1.3), weak='fire', resist='water', ai=[(2, 'attack'), (1, 'Peck'), (1, 'Bog Spit')], drop=('Remedy', 16)),
    E('Glass Scorpion', 31, 'scorpion:glass', (1.1, 1.1, 1.5, 1.0, 0.7, 1.0), weak='storm dark', resist='light', ai=[(2, 'attack'), (1, 'Sting'), (1, 'Glare')], drop=('Tide Draught', 8)),
    E('Frost Hare',   38, 'hare:frost',   (1.0, 1.1, 0.9, 1.0, 1.1, 1.6), weak='fire', resist='frost', ai=[(2, 'attack'), (1, 'Icicle'), (1, 'Frost Breath')], drop=('Oil Cask', 40)),

    # ---- chapter 7: Seabed Gate (lv 38-41: the party comes down at 39-41) ----
    E('Abyss Angler', 38, 'angler:abyss', (1.25, 0.9, 1.1, 0.85, 1.1, 1.0), weak='light', resist='water dark', ai=[(4, 'attack'), (1, 'Lure'), (1, 'Abyss Gaze')], drop=('Oil Cask', 50)),
    E('Trench Crab',  39, 'crab:abyss',   (1.25, 0.95, 1.5, 0.8, 0.9, 0.7), weak='storm', resist='water phys', ai=[(3, 'attack'), (1, 'Crush')], drop=('Tide Draught', 8)),
    E('Drowned Marine', 39, 'soldier:drowned', (1.15, 0.95, 1.0, 1.0, 1.1, 0.9), weak='light', resist='dark water', undead=True, ai=[(2, 'attack'), (1, 'Volley'), (1, 'Drain')], drop=('Smelling Salts', 60)),
    E('Deep Eel',     40, 'eel:abyss',    (1.15, 1.0, 1.0, 0.8, 1.0, 1.1), weak='storm', resist='water', ai=[(3, 'attack'), (1, 'Tidal Rush')], drop=('Kelp Wrap', 50)),
    E('Caustic Ray',  39, 'ray:caustic',  (1.0, 0.95, 0.9, 1.1, 1.2, 1.3), weak='frost dark', resist='water light', ai=[(3, 'attack'), (1, 'Glare')], drop=('Tide Draught', 8)),
    # the Meridian's loyal crew (gun deck, encounter group 'meridian')
    E('Deck Captain', 39, 'captain:marine', (1.3, 1.05, 1.1, 1.0, 1.0, 1.0), weak='storm', ai=[(3, 'attack'), (1, 'Volley'), (1, 'Rally Cry')], drop=('Deep Tonic', 30), xp=0.9),
    E('Meridian Bosun', 38, 'sailor:bosun', (1.15, 1.0, 1.0, 1.0, 1.0, 1.0), weak='storm', ai=[(3, 'attack'), (1, 'Lens Flare')], drop=('Oil Cask', 40), xp=0.9),
    E('Meridian Marine', 38, 'soldier:navy', (1.1, 1.0, 1.1, 0.9, 1.0, 1.0), weak='storm', ai=[(3, 'attack'), (1, 'Volley')], drop=('Tide Draught', 8), xp=0.9),
    # boss 1: the Meridian's starboard battery, run out at the gangway (three guns, a gun captain behind them)
    E('Long Gun',     40, 'navalgun:long',  (2.12, 1.25, 1.4, 1.0, 1.0, 0.6), weak='storm water', boss=True, xp=1.2, gold=1.5,
      ai=[(2, 'attack'), (1, 'Cannon')], drop=('Keeper Ring', 256)),
    E('Gun Captain',  40, 'captain:marine', (2.62, 1.3, 1.1, 1.0, 1.0, 1.0), weak='storm', boss=True, xp=1.5, gold=1.5,
      ai=[(2, 'attack'), (1, 'Command'), (1, 'Rally Cry')], drop=('Deep Tonic', 256)),
    # boss 2: the duel on the quarterdeck (the Corvane Arms come from the scene after it)
    E('Admiral Corvane', 41, 'admiral_boss:navy', (4.38, 1.35, 1.15, 1.1, 1.15, 1.2), boss=True, xp=6, gold=6,
      ai=[(3, 'attack'), (1, 'Volley'), (1, 'Command')], ai2=[(3, 'attack'), (1, 'Broadside'), (1, 'Rally Cry')], drop=('Tidewarden', 256)),

    # ---- chapter 8: the Deep Clock (lv 41-45; docs/CH8_ENDING.md 8). The party arrives ~L41 ----
    E('Gear Sentinel', 41, 'golem:gear',  (1.2, 1.15, 1.5, 0.8, 1.0, 0.6), resist='phys', weak='storm water', ai=[(3, 'attack'), (1, 'Crush')], drop=('Tide Draught', 8), xp=0.55),
    E('Clock Wisp',   41, 'wisp:clock',   (0.8, 0.9, 1.1, 1.0, 1.5, 1.5), weak='light', resist='dark', ai=[(2, 'attack'), (2, 'Tick')], drop=('Oil Cask', 70), xp=0.55),
    E('Pendulum',     42, 'pendulum:brass', (1.1, 1.1, 1.3, 0.8, 1.0, 0.8), weak='storm', ai=[(3, 'attack'), (1, 'Pendulum')], drop=('Tide Draught', 8), xp=0.55),
    E('Hollow Keeper', 42, 'robed:hollow', (1.1, 1.1, 1.2, 0.9, 1.4, 1.0), weak='light', resist='dark', undead=True, ai=[(2, 'attack'), (2, 'Drain'), (1, 'Tick')], drop=('Starwater', 4), xp=0.55),
    E('Light Eater',  43, 'slime:void',   (1.1, 1.1, 1.1, 0.9, 1.4, 0.9), weak='light', resist='dark water', ai=[(3, 'attack'), (1, 'Starve Light')], drop=('Tide Draught', 8), xp=0.55),
    # the light wells: one hero alone (like the Rime's solo foes, made for one)
    E('Stray Wisp',   40, 'wisp:stray',   (0.45, 0.7, 0.8, 0.7, 1.0, 1.2), weak='light', resist='dark', ai=[(2, 'attack'), (1, 'Tick')], drop=('Oil Cask', 60), xp=0.6),
    E('Stray Cog',    40, 'golem:cog',   (0.5, 0.75, 1.0, 0.6, 0.8, 0.6), weak='storm water', ai=[(3, 'attack'), (1, 'Crush')], drop=('Deep Tonic', 30), xp=0.6),
    E('Lost Keeper',  40, 'robed:lost', (0.5, 0.75, 0.9, 0.7, 1.0, 0.9), weak='light', resist='dark', undead=True, ai=[(2, 'attack'), (1, 'Drain')], drop=('Starwater', 4), xp=0.6),
    # the governor at the foot of the pendulum shaft (boss; storm fouls it)
    E('The Regulator', 43, 'engine_boss:governor', (4.2, 1.2, 1.3, 1.1, 1.2, 0.9), weak='storm', resist='dark', boss=True, xp=4, gold=4,
      ai=[(2, 'attack'), (1, 'Pendulum'), (1, 'Crush')], ai2=[(2, 'Pendulum'), (1, 'Tick'), (1, 'Rewind'), (1, 'Crush')], drop=('Starwater', 256)),
    E('The Warden',   45, 'm7:face', (2.2, 0.95, 1.3, 0.7, 1.4, 1.0), weak='light', resist='dark', boss=True, xp=0, gold=0,
      ai=[(2, 'attack'), (2, 'Tick'), (1, 'Abyss Gaze'), (1, 'Pendulum')], ai2=[(2, 'Starve Light'), (1, 'Abyss Gaze'), (2, 'Pendulum'), (1, 'Last Light'), (1, 'Rewind')]),   # below half: the face stops ticking and starts striking (whole-game play r1)
    # The Warden's phases (CH8_ENDING.md 7.2): 1 the four arms (any three broken ends it), 2 the face (The Warden
    # above, stopped at 25%), 3 the song (Orla: she doesn't act; Mira sings four verses). Each arm guards
    # against one hero's best damage: brass vs Osk's blows, frost vs Pell's elements, iron vs Tamsin's shot,
    # glass vs Mira's light.
    E('Wheel Arm', 45, 'warden_arm:brass', (0.6, 0.5, 2.2, 0.6, 1.0, 0.8), weak='storm', resist='water', boss=True, xp=0, gold=0,
      ai=[(3, 'attack'), (1, 'Crush')], last="Orla: The wheel. That one wound the\nsprings. I made it myself."),
    E('Claw Arm', 45, 'warden_arm:frost', (0.6, 0.6, 1.0, 0.75, 2.0, 0.9), weak='light', resist='fire frost storm', boss=True, xp=0, gold=0,
      ai=[(2, 'attack'), (2, 'Icicle'), (1, 'Frost Breath')], last="Orla: The claw. It kept the frost out\nof the gears for a thousand winters."),
    E('Hook Arm',  45, 'warden_arm:iron',  (0.6, 0.6, 2.0, 0.6, 1.2, 0.7), weak='water', resist='fire', boss=True, xp=0, gold=0,
      ai=[(3, 'attack'), (1, 'Pendulum')], last="Orla: The hook. Nobody was ever\nmeant to get past the hook."),
    E('Blade Arm', 45, 'warden_arm:glass', (0.6, 0.6, 0.9, 0.85, 1.6, 1.0), weak='storm', resist='light dark', boss=True, xp=0, gold=0,
      ai=[(2, 'attack'), (2, 'Glare'), (1, 'Lens Flare')], last="Orla: Not the blade. That one cut\nthe light true. That one was mine."),
    E('Orla',         45, 'warden_boss:song', (9.0, 0.1, 9.0, 0.1, 9.0, 0.1), boss=True, xp=0, gold=0, ai=[(1, 'attack')]),
    # Ch7 hold (play r2 P2-3): the two drowned marines Tamsin knew, a little tougher than the stair's pair.
    # Appended at the end so no other enemy's id moves.
    E('Mattock', 40, 'soldier:drowned', (1.5, 1.05, 1.05, 1.0, 1.1, 0.9), weak='light', resist='dark water', undead=True, xp=1.5, gold=1.5,
      ai=[(2, 'attack'), (1, 'Volley'), (1, 'Drain')], drop=('Smelling Salts', 100)),
    E('Varley', 40, 'soldier:drowned', (1.35, 1.1, 0.95, 1.0, 1.0, 1.05), weak='light', resist='dark water', undead=True, xp=1.5, gold=1.5,
      ai=[(2, 'attack'), (2, 'Volley')], drop=('Smelling Salts', 60)),
    # Gull Cave's fixed first fight (ONBOARDING B1/B2, playtest p02): Fight barely scratches it and it barely
    # scratches back, so spamming Fight is safe but slow; Glimmer (light, its weakness) drops it in one
    E('Roost Bat',    2, 'bat:brown',     (0.8, 0.45, 6.5, 0.6, 0.8, 1.2), weak='light', ai=[(1, 'attack'), (2, 'Flit')], xp=3.0),   # p02b: Fight 2 a hit, ~15 hits; it mostly flits
]

ENEMY_IDS = {e['name']: i for i, e in enumerate(ENEMIES)}

# Picture families with claws, pincers, teeth or beaks: their basic attack plays
# SFX_CLAW instead of SFX_THUD (enemy flag 4, BF_BEAST; audio review r3 M7).
BEAST_ARTS = {'crab', 'crab_boss', 'rat', 'bat', 'gull', 'hound', 'owl', 'harpy',
              'lizard', 'louse', 'beetle', 'roc_boss', 'isopod_boss'}


def is_beast(e):
    return e['art'].split(':')[0] in BEAST_ARTS


# Sword and cutlass carriers: their basic attack plays SFX_SLASH (enemy flag 8, BF_BLADE).
BLADE_ARTS = {'admiral_boss', 'bosun', 'captain', 'knight', 'sailor', 'soldier', 'soldier_boss'}


def is_blade(e):
    return e['art'].split(':')[0] in BLADE_ARTS


def curve(level):
    """Base stats for a normal enemy of a level."""
    L = level
    return dict(
        hp=18 + 9 * L + 0.35 * L * L,
        atk=8 + 2.5 * L,
        df=3 + 1.6 * L,
        mag=8 + 2.0 * L,
        res=3 + 1.5 * L,
        agi=6 + 1.5 * L,
        xp=6 + 3 * L + 0.25 * L * L,
        gold=5 + 3 * L,
    )


def stats(e):
    c = curve(e['level'])
    m = e['mult']
    return dict(hp=int(c['hp'] * m[0]), atk=int(c['atk'] * m[1]), df=int(c['df'] * m[2]),
                mag=int(c['mag'] * m[3]), res=int(c['res'] * m[4]), agi=int(c['agi'] * m[5]),
                xp=int(c['xp'] * e['xp']), gold=int(c['gold'] * e['gold']))


# ---------------------------------------------------------------------------
# Formations: name, [(enemy, x, y) in tiles of the 32x20 battlefield], flags
# x,y = top-left tile of the enemy picture. Flags: boss (no escape). Every fight a script starts (`battle`) refuses Run too (BFL_NOFLEE, tests/test_story_fights.py).
# If x is None the compiler lays the enemies out automatically.
# ---------------------------------------------------------------------------
def F(name, enemies, boss=False, song=None, pos=None, m7=False, win=0, stop=False, sing=False, quiet=False, lamp=False,
      bottom=None):
    """pos: [(x, y)] top-left tiles to override datac.layout; m7: a Mode 7
    battle (battle/bt_mode7.asm, formation flag 2); m7='clock' uses the Warden's clock face
    (flag 4) in place of the Argus lens.
    End rules (the Warden's phases, CH8_ENDING.md 7.2; formation byte 3):
    win=n: won once n enemies are down (the rest withdraw); stop: won when the
    first enemy drops to 25% HP (it doesn't die); sing: Mira's only command is
    Sing, the others hold, the enemies don't act, won on the fourth verse;
    quiet: no fanfare, no EXP or gold (the script carries on); lamp: at half HP the first enemy lights a
    lamp (once): weak to light from then on, +25% attack (Corvane's duel, battle.asm BtCheckEnd).
    bottom=n: with pos, datac sets each y so the picture ends on tile row n (its height changes with its art)."""
    return dict(name=name, enemies=enemies, boss=boss, song=song, pos=pos, m7=m7, win=win, stop=stop,
                sing=sing, quiet=quiet, lamp=lamp, bottom=bottom)


FORMATIONS = [
    F('crab1', ['Shore Crab']),
    F('crab2', ['Shore Crab', 'Shore Crab']),
    F('gull2', ['Gull Raider', 'Gull Raider']),
    F('gull1', ['Gull Raider']),
    F('crab_gull', ['Shore Crab', 'Gull Raider']),
    F('slime_crab', ['Brine Slime', 'Shore Crab']),
    F('bat3', ['Cave Bat', 'Cave Bat']),
    F('bat_slime', ['Cave Bat', 'Brine Slime']),
    F('jelly2', ['Glow Jelly', 'Glow Jelly']),
    F('eel_jelly', ['Tide Eel', 'Glow Jelly']),
    F('eel_bat', ['Tide Eel', 'Cave Bat']),
    F('slime1', ['Brine Slime']),
    F('eel1', ['Tide Eel']),
    F('hermit_king', ['Hermit King'], boss=True),
    F('flats1', ['Mudskipper', 'Mudskipper']),
    F('flats2', ['Flats Crab', 'Mudskipper']),
    F('flats3', ['Skua', 'Skua']),
    F('flats4', ['Sand Ray', 'Flats Crab']),
    F('flats5', ['Stranded Eel', 'Mudskipper']),
    F('flats6', ['Dune Slime', 'Mudskipper']),
    F('flats7', ['Sand Ray']),          # two rays wiped a solo L7 Mira at the start of Ch2 (poison + 15 a hit)
    F('wreck1', ['Ship Rat', 'Ship Rat']),
    F('wreck2', ['Sea Louse', 'Ship Rat']),
    F('wreck3', ['Barnacle Lurker']),
    F('wreck4', ['Sea Louse', 'Sea Louse']),
    F('wreck5', ['Ship Rat', 'Barnacle Lurker']),
    F('bilge_queen', ['Bilge Queen'], boss=True),
    F('abbey1', ['Acolyte', 'Acolyte']),                      # the nave scene only (entranced Tidewives)
    F('abbey2', ['Sexton Beetle', 'Sexton Beetle']),
    F('abbey3', ['Sexton Beetle', 'Bell Imp', 'Sexton Beetle']),
    F('abbey4', ['Drowned Monk', 'Sexton Beetle']),
    F('abbey5', ['Barnacle Knight']),
    F('abbey6', ['Abbey Jelly', 'Drowned Monk']),
    F('abbey7', ['Barnacle Knight', 'Sexton Beetle']),
    F('abbey8', ['Bell Imp', 'Bell Imp']),
    F('abbey9', ['Drowned Monk', 'Drowned Monk']),
    F('abbey10', ['Sexton Beetle', 'Sexton Beetle', 'Sexton Beetle']),
    F('crypt1', ['Sexton Beetle', 'Abbey Jelly', 'Sexton Beetle']),
    F('crypt2', ['Barnacle Knight', 'Sexton Beetle', 'Sexton Beetle']),
    F('scribes', ['Drowned Monk', 'Drowned Monk']),   # the scriptorium key
    F('belfry_imps', ['Bell Imp', 'Bell Imp', 'Bell Imp']),          # a wrong bell
    F('bellwraith', ['Bellwraith'], boss=True, song='bellwraith'),
    F('arch1', ['Inkling', 'Inkling', 'Inkling']),
    F('arch2', ['Book Moth', 'Book Moth']),
    F('arch3', ['Proctor', 'Proctor']),
    F('arch4', ['Brass Owl', 'Book Moth', 'Brass Owl']),
    F('arch5', ['Folio Golem']),
    F('arch6', ['Inkling', 'Folio Golem', 'Inkling']),
    F('index_engine', ['Index Engine'], boss=True, song='engine'),
    F('ambry', ['Proctor', 'Proctor-General'], boss=True, song='proctor'),
    F('archive_owls', ['Brass Owl', 'Brass Owl']),
    F('pulpers', ['Folio Golem', 'Inkling', 'Folio Golem']),
    F('road1', ['Mire Ray', 'Mire Ray']),
    F('road2', ['Silt Louse', 'Pilgrim Shade']),
    F('road3', ['Pilgrim Shade', 'Pilgrim Shade']),
    F('road4', ['Reef Knight', 'Silt Louse']),
    F('road5', ['Mire Ray', 'Silt Louse']),          # three wiped a two-member L17 party with no tonics left
    F('road6', ['Reef Knight']),
    F('arch7', ['Book Moth', 'Inkling']),
    F('fort1', ['Marine', 'Marine']),
    F('fort2', ['Watch Hound', 'Watch Hound', 'Watch Hound']),
    F('fort3', ['Gun Drone', 'Marine']),
    F('fort4', ['Marine', 'Marine Captain', 'Marine']),
    F('fort5', ['Watch Hound', 'Gun Drone', 'Watch Hound']),
    F('fort6', ['Signal Bosun', 'Marine']),
    F('solo1', ['Marine']),
    F('solo2', ['Watch Hound', 'Watch Hound']),
    F('sh1', ['Shoal Ray', 'Shoal Ray']),
    F('sh2', ['Brine Louse', 'Coral Knight']),
    F('sh3', ['Shoal Shark']),
    F('sh4', ['Marine', 'Marine']),
    F('sh5', ['Shoal Ray', 'Brine Louse', 'Shoal Ray']),
    F('cellguard', ['Marine']),
    F('kennel', ['Watch Hound', 'Watch Hound']),          # Mira and Tamsin alone
    F('pellguard', ['Marine', 'Marine Captain']),
    F('droneguard', ['Gun Drone', 'Gun Drone']),
    F('signalpatrol', ['Marine', 'Signal Bosun', 'Marine']),
    F('vash', ['Marine', 'Commodore Vash', 'Marine'], boss=True,
      pos=[(1, 13), (7, 10), (12, 13)]),               # Vash just behind his marines on the floor (Ch5 r2; feet re-set after each human rescale: battle-party r1, sprite review r3)
    # Mode 7: the lens at screen (88, 74), the shutters at 90, 210 and 330 degrees around it (bt_mode7.asm)
    F('argus', ['The Argus', 'Argus Shutter', 'Argus Shutter', 'Argus Shutter'], boss=True, song='argus',
      pos=[(7, 8), (9, 3), (3, 14), (15, 14)], m7=True),
    F('ember1', ['Magma Crab', 'Magma Crab']),
    F('ember2', ['Salamander', 'Salamander']),
    F('ember3', ['Coral Golem']),
    F('ember4', ['Salamander', 'Magma Crab', 'Salamander']),
    F('cinder_matron', ['Cinder Matron', 'Salamander'], boss=True, song='tower_boss'),
    F('sk1', ['Cinder Gull', 'Cinder Gull']),                     # the Skerries basin (world map)
    F('sk2', ['Wreck Picker', 'Cinder Gull']),
    F('sk3', ['Wreck Picker', 'Wreck Picker']),
    F('sk4', ['Cinder Gull', 'Magma Crab', 'Cinder Gull']),
    F('sq1', ['Storm Gull', 'Cinder Gull']),                      # the Squall basin (world map)
    F('sq2', ['Wreck Picker', 'Storm Gull', 'Wreck Picker']),
    F('frost1', ['Ice Wisp', 'Ice Wisp', 'Ice Wisp']),
    F('frost2', ['Rime Seal', 'Rime Seal']),
    F('frost3', ['Rime Walker', 'Ice Wisp']),
    F('frost4', ['Ice Wisp', 'Rime Seal', 'Ice Wisp']),
    F('hoarfrost', ['The Hoarfrost'], boss=True, song='hoarfrost'),
    F('kestrel_crew', ['Kestrel Hand', 'Kestrel Bosun', 'Kestrel Hand'], boss=True),
    F('rime1', ['Frost Hare', 'Frost Hare']),       # the Rime Shelf (world map) and the Rime Light
    F('rime2', ['Rime Seal', 'Ice Wisp']),
    F('rime_solo1', ['Snow Wisp']),                                 # the Rime Light's top floors: Mira alone
    F('rime_solo2', ['Hoar Hare']),
    F('gale1', ['Storm Gull', 'Storm Gull', 'Storm Gull']),
    F('gale2', ['Volt Jelly', 'Volt Jelly']),
    F('gale3', ['Gale Harpy', 'Storm Gull']),
    F('gale4', ['Volt Jelly', 'Gale Harpy']),
    F('gale_m1', ['Station Marine', 'Station Marine', 'Station Marine']),      # Gale Rock: talked down or fought
    F('gale_m2', ['Station Marine']),
    F('gale_m3', ['Station Marine', 'Station Sergeant', 'Station Marine']),
    F('tempest_roc', ['Storm Gull', 'Tempest Roc'], boss=True, song='tower_boss'),
    F('mire1', ['Bog Toad', 'Bog Toad']),
    F('mire2', ['Mire Leech', 'Mire Leech', 'Mire Leech']),
    F('mire3', ['Peat Shambler']),
    F('mire4', ['Bog Toad', 'Peat Shambler', 'Mire Leech']),
    F('mire_mother', ['Mire Mother'], boss=True, song='tower_boss'),
    F('glass1', ['Prism Wisp', 'Prism Wisp', 'Prism Wisp']),
    F('glass2', ['Glass Golem']),
    F('glass3', ['Mirror Knight', 'Prism Wisp']),
    F('glass4', ['Glass Golem', 'Mirror Knight']),
    F('prime_lens', ['Reflection', 'The Prime Lens'], boss=True, song='tower_boss'),
    F('frigate', ['Sable Marine', 'Captain Orme', 'Bombard'], boss=True, song='frigate'),
    F('gate1', ['Abyss Angler', 'Abyss Angler']),
    F('gate2', ['Trench Crab', 'Deep Eel']),
    F('gate3', ['Drowned Marine', 'Drowned Marine']),
    F('gate4', ['Abyss Angler', 'Trench Crab']),
    F('gate5', ['Caustic Ray', 'Caustic Ray']),
    F('gate6', ['Caustic Ray', 'Trench Crab']),
    F('meridian1', ['Meridian Marine', 'Deck Captain', 'Meridian Marine']),
    F('meridian2', ['Meridian Bosun', 'Meridian Marine']),
    F('meridian3', ['Deck Captain', 'Meridian Bosun']),
    F('meridian_guns', ['Long Gun', 'Gun Captain', 'Long Gun'], boss=True, song='meridian_guns'),   # the Captain between the guns (Ch7 art r2); datac.layout keeps them off the party (r3)
    F('corvane', ['Admiral Corvane'], boss=True, song='corvane_duel', lamp=True),
    F('drowned_watch', ['Mattock', 'Varley']),                # the hold (scripted): Tamsin's two marines
    F('clock1', ['Gear Sentinel', 'Clock Wisp']),
    F('clock2', ['Clock Wisp', 'Clock Wisp']),
    F('clock3', ['Pendulum', 'Pendulum']),
    F('clock4', ['Hollow Keeper', 'Light Eater']),
    F('clock5', ['Light Eater', 'Clock Wisp']),
    F('clock6', ['Hollow Keeper', 'Hollow Keeper']),
    F('clock_hollow', ['Hollow Keeper']),                     # the first one, on the gears (scripted)
    F('regulator', ['The Regulator'], boss=True, song='regulator'),
    F('clock_solo1', ['Stray Wisp']),                         # the light wells: one hero alone
    F('clock_solo2', ['Stray Cog']),
    F('clock_solo3', ['Lost Keeper']),
    F('warden_arms', ['Wheel Arm', 'Claw Arm', 'Hook Arm', 'Blade Arm'], boss=True, song='warden', win=3, quiet=True, pos=[(1, 0), (5, 0), (9, 0), (13, 0)], bottom=18),   # three of four (was two: too short to threaten); side by side on painted_ch8.WARDEN_ARM_TX columns, all ending on row 17, so their mantle pieces join into one body (Ch8 art r13)
    F('warden', ['The Warden'], boss=True, song='warden', stop=True, quiet=True, m7='clock', pos=[(7, 8)]),   # the face on Mode 7
    F('warden_song', ['Orla'], boss=True, song='keeper_v1', sing=True, quiet=True, pos=[(3, 2)]),   # sprite review r7: a tile off the left edge (the dark pillar there swallowed her arms)
    F('bat1', ['Roost Bat']),
    F('bat_one', ['Cave Bat']),
    F('slime_t', ['Brine Slime']),                                  # Gull Cave's first fight, fixed (ONBOARDING C10)
]

# Encounter groups: name -> (backdrop, [formation names]); maps reference a group.
ENCOUNTER_GROUPS = {
    'none':      ('beach', []),
    'brindle':   ('beach', ['crab1', 'gull1', 'crab1', 'crab_gull', 'slime1', 'crab2', 'gull2']),
    'cave_quiet': ('den', []),                # boss rooms: cave backdrop, no random fights
    'gullcave1': ('cave', ['bat_one', 'slime1', 'slime_crab', 'bat_slime', 'crab2']),   # playtest p02: lv-1 safe   # floor 1: no jellies/eels
    'gullcave':  ('cave', ['bat3', 'bat_slime', 'jelly2', 'eel1', 'eel_bat', 'slime_crab']),
    'flats':     ('flats', ['flats1', 'flats2', 'flats3', 'flats4', 'flats5', 'flats6', 'flats7']),
    'wreck':     ('hold', ['wreck1', 'wreck2', 'wreck3', 'wreck4', 'wreck5', 'wreck2']),
    'wreck_quiet': ('hold', []),
    'abbey':     ('abbey', ['abbey2', 'abbey4', 'abbey3', 'abbey8', 'abbey2', 'abbey10', 'abbey5', 'abbey7']),
    'belfry':    ('belfry', []),                 # no random fights: a wrong bell is the danger
    'crypt':     ('crypt', ['abbey4', 'abbey6', 'abbey5', 'abbey9', 'crypt1', 'crypt2', 'abbey6']),
    'crypt_quiet': ('crypt', []),               # the bell vault: crypt backdrop, no random fights
    'archive':   ('archive', ['arch1', 'arch2', 'arch7', 'arch3', 'arch2', 'arch7']),
    'archive_read': ('archive_read', ['arch1', 'arch2', 'arch7', 'arch3', 'arch2', 'arch7']),   # archive_2: boards + ring rug
    'road':      ('road', ['road1', 'road2', 'road3', 'road6', 'road1', 'road4', 'road5']),
    'archive_quiet': ('archive', []),          # the Index: archive backdrop for the boss, no random fights
    'archive_hi': ('archive', ['arch4', 'arch5', 'arch7', 'arch6', 'arch3']),
    'fort':      ('fort', ['fort1', 'fort2', 'fort3', 'fort4', 'fort5', 'fort6', 'fort1']),
    'fort_solo': ('fort', ['solo1', 'solo2', 'solo1']),          # the cells and kennels while the party is split
    'fort_quiet': ('fort', []),                                   # keep, signal top, seagate: scripted fights only
    'shoals':    ('shoals', ['sh1', 'sh2', 'sh3', 'sh5', 'sh1', 'sh2', 'sh4']),
    'shoals_quiet': ('shoals', []),
    'ember':     ('skerry', ['ember1', 'ember2', 'ember3', 'ember4']),
    'frost':     ('rime', ['frost1', 'frost2', 'frost3', 'frost4']),        # the Rime Light, floors 1-2
    'rimeshelf': ('rimeshelf', ['rime1', 'frost2', 'rime2', 'rime1']),     # the Rime Shelf ice (world map)
    'rime_solo': ('rime', ['rime_solo1', 'rime_solo2', 'rime_solo1']),    # the Rime Light, Mira alone
    'rime_quiet': ('rime', []),
    'shelf_quiet': ('rimeshelf', []),                                  # shelf_edge: scripted fights only (the Tern)
    'gale':      ('gale', ['gale1', 'gale2', 'gale3', 'gale4']),
    'ember_quiet': ('skerry', []),            # the Skerry isle and lamp room: scripted fights only
    'gale_quiet':  ('gale', []),              # Gale Rock's isle and lamp room
    'mire_quiet':  ('mire', []),              # the Mire Light's isle and lamp room
    'lantern':   ('lantern', ['glass1', 'glass2', 'glass3', 'glass4']),     # the Veil Lantern's floors
    'lantern_quiet': ('lantern', []),          # the lantern room
    'skerries':  ('skerries', ['sk1', 'sk2', 'sk3', 'sk1', 'sk4']),     # world map basins (m7world REGIONS)
    'squall':    ('squall', ['sq1', 'sq2', 'gale1', 'sq1']),
    'mire':      ('mire', ['mire1', 'mire2', 'mire3', 'mire4']),
    'glass':     ('lantern', ['glass1', 'glass2', 'glass3', 'glass4']),
    'seabed':    ('seabed', ['gate1', 'gate2', 'gate3', 'gate4']),
    'gate':      ('seabed', ['gate1', 'gate5', 'gate2', 'gate6', 'gate3', 'gate4', 'gate5']),   # Ch7: the Seabed Gate
    'gate_cave': ('gate_cave', ['gate1', 'gate5', 'gate1', 'gate3']),       # gull_4, the drained deep of Gull Cave
    'gate_quiet': ('seabed', []),
    'hold_quiet': ('meridian_hold', []),     # the Meridian's hold (art r3): its own backdrop for the drowned marines
    'meridian_quiet': ('meridian_qd', []),      # the quarterdeck: Corvane's duel on his own deck
    'meridian':  ('meridian', ['meridian1', 'meridian2', 'meridian3', 'meridian2']),   # the Meridian's gun deck (loyal crew)
    'clock':     ('clock', ['clock1', 'clock2', 'clock3', 'clock4', 'clock5', 'clock6']),   # the escapement (brass)
    'clock_gear': ('clock_gears', ['clock1', 'clock2', 'clock3', 'clock4', 'clock5', 'clock6']),  # the gear pit (art r29)
    'clock_shaft': ('clock_conduit', ['clock1', 'clock2', 'clock3', 'clock4', 'clock5', 'clock6']),  # the pendulum shaft (the Regulator)
    'clock_solo': ('clock_well', ['clock_solo1', 'clock_solo2', 'clock_solo1']),   # the wells, one hero alone
    'clock_quiet': ('clock_conduit', []),       # Hall, crown: scripted fights only
    'well_quiet': ('clock_well', []),           # the wells: scripted solo fights on their own backdrop (art r5)
    'heart_quiet': ('heart', []),               # the heart: the Warden on the clock face
    'gallow_quiet': ('gallow', []),            # Port Gallow: scripted fights only
    'veil_quiet': ('veil', []),                # Veil streets and canals: scripted fights only
}
