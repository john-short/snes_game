"""What Mira sees when she looks at a foe in battle (X/Y/Select on the target cursor; playtest p04 #7).

One observed line per enemy, at most 38 characters, or two lines joined by '\n'. A line says what she
notices and leaves the conclusion to the player ("She is flammable" was the tester's own example of the
right kind of hint: it lets you connect the dots, it never says "use Firecrackers"). Write a new
enemy's line here; anything missing falls back to look_line()'s line for its first weakness.
"""

LOOK = {
    # Chapter 1
    'Shore Crab':      'A sun-baked shell, dry as kindling.',
    'Gull Raider':     'Wet feathers, salt-crusted.\nIt flinches at thunder.',
    'Brine Slime':     'Seawater just soaks into it.\nIt shrinks back from a flame.',
    'Cave Bat':        'Pale eyes, screwed shut\nagainst your lantern.',
    'Glow Jelly':      'Seawater runs right through it.\nIts bell crackles in the damp air.',
    'Tide Eel':        'Slick, wet, gill-breathing.\nA wave only feeds it.',
    'Hermit King':     'Its shell is old and tar-black.\nWaves break off it like nothing.',
    'Roost Bat':       'It squints away from\nyour lantern light.',
    # Chapter 2
    'Mudskipper':      'Warm mud steams off its back.\nIt hates the cold.',
    'Flats Crab':      'A sand-dry shell, bleached\nand cracked by the sun.',
    'Skua':            'Rain-soaked, wings heavy.\nIt shies from the storm clouds.',
    'Sand Ray':        'Its skin is warm from the sand.',
    'Stranded Eel':    'Wet and slick on the dry flats.',
    'Dune Slime':      'Warm and soft; it would set hard\nin the cold.',
    'Ship Rat':        'Tarry fur. It smells of\nlamp oil and gunpowder.',
    'Sea Louse':       'Plates greased with lamp oil.\nSeawater beads off them.',
    'Barnacle Lurker': 'Crusted like a hull: blades skid.\nIt cringes from your lantern.',
    'Bilge Queen':     'Lamp oil drips from her plates.\nShe recoils from your light.',
    # Chapter 3
    'Acolyte':         'Its eyes are lost in its hood.\nIt keeps out of the light.',
    'Sexton Beetle':   'A dry, papery carapace.',
    'Bell Imp':        'Bronze skin. It hums like\na struck bell in the damp.',
    'Drowned Monk':    'It isn\'t breathing. It reaches\nfor your light, and burns.',
    'Barnacle Knight': 'Wet, barnacled armour: blades skid.\nA wave only polishes it.',
    'Abbey Jelly':     'Seawater runs through it.\nIt crackles in the damp air.',
    'Bellwraith':      'Nothing under the robe breathes.\nThe dark clings to it.',
    # bosses later
    'Index Engine':    'Brass and wet gears.\nLight slides off its lenses.',
    'Commodore Vash':  'A brass-buttoned coat, soaked\nand shining in the rain.',
    'The Argus':       'A giant lens. Light and fire\nonly feed it.',
    'Cinder Matron':   'She steams in the spray.\nFire runs off her.',
    'The Hoarfrost':   'It isn\'t breathing. Frost\nsheathes it; a spark would hiss.',
    'Tempest Roc':     'Storm-fed, wings crackling.\nIce rimes its feathers.',
    'Mire Mother':     'A bloated, oily bog-toad.\nShe stinks of marsh gas.',
    'The Prime Lens':  'All light, no shadow.\nIt drinks in every ray.',
    'Admiral Corvane': 'He gives nothing away.\nHe has fought this fight before.',
    'The Regulator':   'Wet brass gears, sparking\nwhere they mesh.',
    'The Warden':      'The face is dark.\nIt was made to hold a light.',
    'Orla':            'She is only singing.',
    'Reef Knight':     'Coral plate, wet through.\nSteel just scrapes it.',
    'Coral Knight':    'Coral plate, wet through.\nSteel just scrapes it.',
    'Magma Crab':      'A shell of cooling rock.\nIt steams; it hates the cold.',
    'Coral Golem':     'Solid coral. Steel just chips it.\nWet, salt-crusted.',
    'Trench Crab':     'A deep-sea shell, thick as stone.\nWet; it twitches at thunder.',
    'Glass Golem':     'Thick glass: blades skate off.\nLight goes right through it.',
    'Gear Sentinel':   'Iron plate and wet gears.\nSteel only rings on it.',
}

# first-weakness fallbacks: what you'd notice, not what to do
ELEM_LINE = {
    'fire':  'It looks dry. It would catch.',
    'light': 'It shrinks from your lantern.',
    'frost': 'Warm-blooded. It hates the cold.',
    'storm': 'Wet through. It flinches\nat thunder.',
    'water': 'Hot and dry. It hisses\nin the spray.',
    'dark':  'All glare, no shadow.',
}


def look_line(e):
    line = LOOK.get(e['name'])
    if line:
        return line
    if e.get('undead'):
        return "It isn't breathing."
    weak = e['weak'].split()
    if weak:
        return ELEM_LINE[weak[0]]
    return 'You see no weak spot.'
