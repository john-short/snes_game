#!/usr/bin/env python3
"""Compile the game database (gamedata.py + enemies.py) into assembly tables.

Output: build/data/gamedata.asm (bank $88-), build/data/data_ids.inc

Table formats (all little-endian):
  CharInitTable   4 x 64-byte character records (level 1)
  CharStatTable   [char][level 1..50] 8 words: mhp mlp str def mag res agi luck
  XpTable         51 dwords: total xp needed to reach level n
  ItemTable       256 x 8: price.w, type.b, kind.b, power.w, p2.b, users/target.b
                  type: 0 none 1 consumable 2 key 3 weapon 4 armour 5 charm
  ItemNames       256 x 16 (zero padded)
  ArtTable        n x 8: lp, kind, power.w, element, target, status, user
                  kind: 0 magic 1 heal 2 buff 3 debuff 4 status 5 revive 6 phys 7 drain
                  target: 0 one foe 1 all foes 2 one ally 3 all allies 4 self
                  element: 0 none 1 light 2 fire 3 frost 4 storm 5 water 6 dark
                  status: 0 none 1 poison 2 sleep 3 blind 4 silence 5 weak 6 swallow (party, one at a time)
                         (buff/debuff: 1 atk 2 def 3 agi+def)
                  user: 0-3 party member, $FF enemy; learn level in ArtLevel
  ArtNames        n x 16
  EnemyTable      n x 32 (see ENEMY_* offsets in src/battle/battle.inc)
  EnemyNames      n x 16
  EnemyLastLine   n x 2: word pointer (same bank) to a boss's last line, 0 = none
  FormationTable  n x 16: count, flags(1 boss, 2 m7, 4 the m7 picture is the clock face), song, rule (bits 0-2 win count,
                  8 stop at 25%, 16 sing, 32 quiet), 4 x (enemy, x, y)
  EncGroupTable   word pointers (bank $88) to: backdrop, count, formation ids...
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'art'))
import gamedata as G  # noqa: E402
import enemies as EN  # noqa: E402

ELEM = {'none': 0, 'light': 1, 'fire': 2, 'frost': 3, 'storm': 4, 'water': 5, 'dark': 6}
STATUS = {'-': 0, 'none': 0, 'poison': 1, 'sleep': 2, 'blind': 3, 'silence': 4, 'weak': 5, 'swallow': 6}
ART_KIND = {'dmg': 0, 'heal': 1, 'buff': 2, 'debuff': 3, 'status': 4, 'revive': 5, 'phys': 6, 'drain': 7}
PARTY_TARGET = {'enemy': 0, 'enemies': 1, 'ally': 2, 'party': 3, 'self': 4}
ENEMY_TARGET = {'one': 0, 'all': 1, 'self': 4, 'ally': 5}
CONS_KIND = {'heal_hp': 0, 'heal_lp': 1, 'revive': 2, 'cure': 3, 'escape': 4, 'damage': 5, 'full': 6}
ITEM_TARGET = {'ally': 2, 'party': 3, 'enemies': 1, 'none': 4}
BACKDROPS = ['beach', 'cave', 'flats', 'abbey', 'archive', 'fort', 'skerry', 'rime', 'gale', 'mire',
             'lantern', 'seabed', 'clock', 'den', 'hold', 'crypt', 'belfry', 'road', 'gallow', 'veil', 'shoals',
             'skerries', 'squall', 'sump', 'veilreach', 'rimeshelf', 'gate_cave', 'archive_read',
             'clock_conduit', 'heart', 'meridian', 'meridian_qd', 'meridian_hold', 'clock_well', 'clock_gears']
CHARM_EFFECT = {'def': 1, 'agi': 2, 'mag': 3, 'str': 4, 'nopoison': 5, 'nosleep': 6, 'luck': 7, 'all': 8}

# special party art effects (status byte for buffs/debuffs/status arts)
PARTY_ART_STATUS = {'Beacon': 2, 'Brace': 2, 'Rally': 1, 'Hamstring': 3, 'Lull': 2, 'Smoke Shot': 3}


def char_stats(ci, lv):
    _, base, growth, _, _ = G.CHARACTERS[ci]
    return [int(base[k] + growth[k] * (lv - 1)) for k in range(8)]


def char_init(ci):
    name, base, growth, weapon, armour = G.CHARACTERS[ci]
    # test builds only: LS_LEVEL=n starts every character at level n
    lv = max(G.JOIN_LEVEL.get(name, 1), int(os.environ.get('LS_LEVEL') or 1))
    hp, lp, st, df, mg, rs, ag, lk = char_stats(ci, lv)
    rec = bytearray(64)
    struct.pack_into('<H', rec, 0, lv)
    struct.pack_into('<I', rec, 2, G.xp_for_level(lv))
    struct.pack_into('<HHHHHHHHHHH', rec, 6, hp, hp, lp, lp, st, df, mg, rs, ag, lk, 0)
    rec[26] = G.item_id(weapon)
    rec[27] = G.item_id(armour)
    mask = 0
    for i, a in enumerate(G.ARTS):
        if a[6] == ci and a[7] <= lv:
            mask |= 1 << i
    struct.pack_into('<I', rec, 30, mask)
    return bytes(rec)


def name16(s):
    b = s.encode('ascii')[:15]
    return b + bytes(16 - len(b))


def db(data, per=16):
    return '\n'.join(' .db ' + ', '.join(str(b) for b in data[i:i + per])
                     for i in range(0, len(data), per))


def all_arts():
    """Party arts then enemy arts as uniform tuples."""
    out = []
    for a in G.ARTS:
        name, lp, kind, power, elem, target, user, level = a
        out.append(dict(name=name, lp=lp, kind=ART_KIND[kind], power=power, elem=ELEM[elem],
                        target=PARTY_TARGET[target], status=PARTY_ART_STATUS.get(name, 0),
                        user=user, level=level))
    for a in EN.ENEMY_ARTS:
        name, kind, power, elem, target, status = a
        st = STATUS[status]
        if kind == 'buff':
            st = 3
        out.append(dict(name=name, lp=0, kind=ART_KIND[kind], power=power, elem=ELEM[elem],
                        target=ENEMY_TARGET[target], status=st, user=0xFF, level=0))
    return out


ARTS = all_arts()
ART_INDEX = {a['name']: i for i, a in enumerate(ARTS)}
assert len(G.ARTS) <= 32, 'party arts must fit the 32-bit learned mask'


def item_table():
    tab = bytearray(256 * 8)
    names = bytearray(256 * 16)

    def put(i, price, typ, kind, power, p2, ut, name):
        struct.pack_into('<HBBHBB', tab, i * 8, price, typ, kind, power, p2, ut)
        names[i * 16:(i + 1) * 16] = name16(name)
    for i, it in enumerate(G.CONSUMABLES):
        name, price, kind, power, target = it
        p2 = ELEM[G.DAMAGE_ELEM.get(name, 'none')]          # damage items: element
        put(1 + i, price, 1, CONS_KIND[kind], power, p2, ITEM_TARGET[target], name)
    for i, n in enumerate(G.KEY_ITEMS):
        put(50 + i, 0, 2, 0, 0, 0, 0, n)
    for i, it in enumerate(G.WEAPONS):
        name, price, atk, users = it
        put(80 + i, price, 3, 0, atk, 0, users, name)
    for i, it in enumerate(G.ARMOUR):
        name, price, df, rs, users = it
        put(160 + i, price, 4, 0, df, rs, users, name)
    for i, it in enumerate(G.CHARMS):
        name, price, eff, val = it
        put(220 + i, price, 5, CHARM_EFFECT[eff], val, 0, 15, name)
    return tab, names


def asm_str(t):
    assert len(t) <= 28, t
    return '"' + t.replace('"', "'") + '"'


def item_descs():
    d = {}
    for n, v in G.ITEM_IDS.items():
        if n in G.ITEM_DESC:
            d[v] = G.ITEM_DESC[n]
    for name, price, atk, users in G.WEAPONS:
        d[G.ITEM_IDS[name]] = f'Weapon. Attack +{atk}.'
    for name, price, df, rs, users in G.ARMOUR:
        d[G.ITEM_IDS[name]] = f'Armor. Def +{df}, Res +{rs}.'
    eff = {'def': 'Defense', 'agi': 'Agility', 'mag': 'Magic', 'str': 'Attack', 'luck': 'Luck'}
    for name, price, e, val in G.CHARMS:
        if e in eff:
            d[G.ITEM_IDS[name]] = f'Charm. {eff[e]} +{val}.'
        elif e == 'nopoison':
            d[G.ITEM_IDS[name]] = 'Charm. Wards off poison.'
        elif e == 'nosleep':
            d[G.ITEM_IDS[name]] = 'Charm. Wards off sleep.'
        else:
            d[G.ITEM_IDS[name]] = f'Charm. All stats +{val}.'
    return d


def ai_bytes(ai):
    out = bytearray()
    for wgt, act in ai:
        out.append(wgt)
        out.append(0 if act == 'attack' else 1 + ART_INDEX[act])
    out.append(0)
    return out


LARGE_W = 11          # tiles: a lone enemy this wide gets the large-boss layout
LARGE_RIGHT = 15      # tiles: its right edge at most x=120 (16 px clear of the party zone; sprite review r2 P3-11, r4 P2-9)


# The party's floor band that enemy pixels must stay out of (battle.asm PartyPosX/Feet 160/212/186/238, the
# battle party thread's spread line): Mira at the back (weapon tip x 136, frame top y 88 to feet 134) and Pell
# in front (frame from x 162, y 104-152).
# Rectangles of (x0, y0, x1, y1), screen pixels, inclusive.
PARTY_ZONE = ((136, 88, 255, 134), (162, 104, 255, 152))

# Sprite review r4 P2-9: big formations crowded the party. Pixels in the 16 px band left of PARTY_ZONE count
# GUTTER_W each in the packing score (a soft margin: a crowded formation still takes the best place it can).
GUTTER = 16
GUTTER_W = 0.25


LIFT_MAX = 4      # the back row may stand up to 4 tiles further back (base row 13, y 104: still floor on the backdrops)
LIFT_COST = 20    # a tile of lift is worth 20 party-zone pixels (sprite review r3 follow-up: crowded trios)


def _zone_hits(px, ox, oy):
    """How many of a picture's opaque pixels px (list of (x, y)) at pixel offset (ox, oy) fall in PARTY_ZONE."""
    n = 0
    for (x, y) in px:
        X, Y = x + ox, y + oy
        for (x0, y0, x1, y1) in PARTY_ZONE:
            if x0 <= X <= x1 and y0 <= Y <= y1:
                n += 1
                break
    return n


def _gutter_hits(px, ox, oy):
    """Opaque pixels in the GUTTER px band left of PARTY_ZONE (and not in it)."""
    n = 0
    for (x, y) in px:
        X, Y = x + ox, y + oy
        if any(x0 <= X <= x1 and y0 <= Y <= y1 for (x0, y0, x1, y1) in PARTY_ZONE):
            continue
        if any(x0 - GUTTER <= X < x0 and y0 <= Y <= y1 for (x0, y0, x1, y1) in PARTY_ZONE):
            n += 1
    return n


def enemy_masks(cv):
    """(filled tile cells, opaque pixels) of a converted picture (enemy_gfx.convert) for layout()."""
    w = cv['w']
    cells = {(i % w, i // w) for i, t in enumerate(cv['map']) if t != 0xFFFF}
    return cells, cv.get('opaque', [])


def layout(fm, arts_info, masks=None):
    """Place up to 4 enemies on the 22x19-tile battlefield; returns [(x, y)]
    (top-left tile). Enemies stand on the floor in two depth rows: the back
    row's base is at tile row 17 (y=136), the front row's at row 19 (y=152);
    a lone enemy stands at row 18. Formations of two or more are packed so no
    opaque pixel lands on the party (PARTY_ZONE; sprite review r3 P1-1/P1-3:
    the Arm of Glass and wide trios drew over Mira); pictures may share tile
    columns where their filled cells don't collide (BtSetupEnemy skips empty
    cells). masks: art -> (filled cells {(col, row)}, opaque pixels [(x, y)]).
    When nothing clears the zone, the placement with the fewest pixels in it
    wins."""
    names = fm['enemies']
    arts = [EN.ENEMIES[EN.ENEMY_IDS[n]]['art'] for n in names]
    sizes = [arts_info[a] for a in arts]
    field_w = 21
    n = len(sizes)
    if n == 1:
        bases = [18 if sizes[0][1] < 10 else 19]
    else:
        bases = [17 if i % 2 == 0 else 19 for i in range(n)]
    if n == 1 and sizes[0][0] >= LARGE_W:
        # a lone large boss stands left of centre so its right edge (and the 15 px attack lunge) stays clear
        # of the party column (PartyPosX 186 is a 48 px frame's centre; the front hero's spear reaches ~164)
        w, h = sizes[0]
        return [(max(1, min((field_w - w) // 2 + 1, LARGE_RIGHT - w)), max(1, bases[0] - h))]
    if n == 1 or masks is None:
        return _layout_spread(sizes, bases, field_w)
    import itertools
    cellsets = [masks[a][0] for a in arts]
    pixels = [masks[a][1] for a in arts]
    hits = {}

    def hit(i, x, y):
        k = (i, x, y)
        if k not in hits:
            hits[k] = _zone_hits(pixels[i], x * 8, y * 8) + GUTTER_W * _gutter_hits(pixels[i], x * 8, y * 8)
        return hits[k]
    best = None
    for lift in range(LIFT_MAX + 1):  # raise the back row (further back on the floor) when the rows can't take them
        ys = [max(1, (b - (lift if b == 17 else 0)) - sizes[i][1]) for i, b in enumerate(bases)]
        for xs in itertools.combinations(range(1, field_w + 1), n):
            if any(x + sizes[i][0] > field_w + 1 for i, x in enumerate(xs)):
                continue
            bad = sum(hit(i, x, ys[i]) for i, x in enumerate(xs)) + LIFT_COST * lift
            if best is not None and bad > best[0][0]:
                continue
            used = set()
            ok = True
            for i, x in enumerate(xs):
                c = {(x + cx, ys[i] + cy) for (cx, cy) in cellsets[i]}
                if used & c:
                    ok = False
                    break
                used |= c
            if not ok:
                continue
            score = (bad, -min(xs[k + 1] - xs[k] for k in range(n - 1)), xs[0] - 1)
            if best is None or score < best[0]:
                best = (score, [(x, ys[i]) for i, x in enumerate(xs)])
        if best and best[0][0] <= LIFT_COST * (lift + 1):
            break
    return best[1] if best else _layout_spread(sizes, bases, field_w)


def _layout_spread(sizes, bases, field_w):
    """The plain layout: side by side across the field, or overlapped in steps when too wide."""
    n = len(sizes)
    total = sum(w for w, h in sizes)
    pos = []
    if total + (n - 1) <= field_w:
        gap = (field_w - total) // (n + 1)
        x = (field_w - total - gap * (n - 1)) // 2 + 1
        for i, (w, h) in enumerate(sizes):
            pos.append((x, max(1, bases[i] - h)))
            x += w + gap
    else:
        step = (field_w - sizes[-1][0]) // max(1, n - 1)
        x = 1
        for i, (w, h) in enumerate(sizes):
            pos.append((x, max(1, bases[i] - h - (2 if i % 2 == 0 else 0))))
            x += step
    return pos


def main():
    out = os.path.join(ROOT, 'build', 'data')
    os.makedirs(out, exist_ok=True)
    import enemy_gfx
    arts_order = enemy_gfx.art_list()
    arts_info = {}
    arts_masks = {}
    for a in arts_order:
        cv = enemy_gfx.convert(a)
        arts_info[a] = (cv['w'], cv['h'])
        arts_masks[a] = enemy_masks(cv)

    L = ['; generated by tools/data/datac.py', '.org $888000']
    I = ['; generated by tools/data/datac.py']
    L.append('CharInitTable:')
    for ci in range(4):
        L.append(db(char_init(ci)))
    L.append('CharStatTable:')
    for ci in range(4):
        for lv in range(1, G.MAX_LEVEL + 1):
            L.append(' .dw ' + ', '.join(str(v) for v in char_stats(ci, lv)))
    L.append('XpTable:')
    L.append(' .dd ' + ', '.join(str(G.xp_for_level(lv)) for lv in range(0, G.MAX_LEVEL + 2)))
    tab, names = item_table()
    L.append('ItemTable:')
    L.append(db(tab))
    L.append('ItemNames:')
    L.append(db(names))
    # menu descriptions (bank-local word pointers)
    descs = item_descs()
    L.append('ItemDescTable:')
    for i in range(256):
        L.append(f' .dw ItemDesc{i} & $FFFF' if descs.get(i) else ' .dw NoDesc & $FFFF')
    L.append('NoDesc:\n .db 0')
    for i, d in sorted(descs.items()):
        L.append(f'ItemDesc{i}:\n .db {asm_str(d)}, 0')
    L.append('ArtDescTable:')
    for i, a in enumerate(G.ARTS):
        L.append(f' .dw ArtDesc{i} & $FFFF')
    for i, a in enumerate(G.ARTS):
        L.append(f'ArtDesc{i}:\n .db {asm_str(G.ART_DESC[a[0]])}, 0')
    # shops: word pointers to (count, item ids...)
    L.append('ShopTable:')
    for i, (nm, items) in enumerate(G.SHOPS.items()):
        L.append(f' .dw Shop{i} & $FFFF')
        I.append(f'SHOP_{nm.upper()} = {i}')
    for i, (nm, items) in enumerate(G.SHOPS.items()):
        L.append(f'Shop{i}:')
        L.append(db(bytes([len(items)] + [G.item_id(n) for n in items])))
    L.append('ArtTable:')
    for a in ARTS:
        L.append(f' .db {a["lp"]}, {a["kind"]}\n .dw {a["power"]}\n .db {a["elem"]}, {a["target"]}, {a["status"]}, {a["user"]}')
    L.append('ArtLevel:')
    L.append(db(bytes(a['level'] for a in ARTS)))
    L.append('ArtNames:')
    L.append(db(b''.join(name16(a['name']) for a in ARTS)))
    I.append(f'NUM_PARTY_ARTS = {len(G.ARTS)}')
    I.append(f'NUM_ARTS = {len(ARTS)}')

    # enemies
    L.append('EnemyTable:')
    ai_blobs = []
    for i, e in enumerate(EN.ENEMIES):
        st = EN.stats(e)
        drop_item, drop_rate = (G.item_id(e['drop'][0]), min(255, e['drop'][1])) if e['drop'] else (0, 0)
        if e['drop'] and e['drop'][1] >= 256:
            drop_rate = 255
        flags = (1 if e['boss'] else 0) | (2 if e['undead'] else 0) | (4 if EN.is_beast(e) else 0) | (8 if EN.is_blade(e) else 0)
        weak = EN.emask(e['weak']) if e['weak'] else 0
        resist = EN.emask(e['resist']) if e['resist'] else 0
        gfx_id = arts_order.index(e['art'])
        ai2 = f'EnemyAi{i}b' if e['ai2'] else '0'
        L.append(f' .dw {st["hp"]}, 0, {st["atk"]}, {st["df"]}, {st["mag"]}, {st["res"]}, {st["agi"]}, {st["xp"]}, {st["gold"]}')
        L.append(f' .db {drop_item}, {drop_rate}, {weak}, {resist}, {gfx_id}, {flags}')
        L.append(f' .dw EnemyAi{i} & $FFFF\n .db {e["level"]}, 0\n .dw 0\n .dw {ai2} & $FFFF')
        ai_blobs.append((f'EnemyAi{i}', ai_bytes(e['ai'])))
        if e['ai2']:
            ai_blobs.append((f'EnemyAi{i}b', ai_bytes(e['ai2'])))
        I.append(f'ENEMY_{re.sub(r"[^A-Za-z0-9_]", "_", G.norm(e["name"])).upper()} = {i}')
    for lab, blob in ai_blobs:
        L.append(f'{lab}:')
        L.append(db(blob))
    L.append('EnemyNames:')
    L.append(db(b''.join(name16(e['name']) for e in EN.ENEMIES)))
    # a boss's last line (the Warden's arms): word pointers into this bank, 0 = none
    L.append('EnemyLastLine:')
    L.append(' .dw ' + ', '.join((f'EnemyLast{i} & $FFFF' if e.get('last') else '0') for i, e in enumerate(EN.ENEMIES)))
    for i, e in enumerate(EN.ENEMIES):
        if e.get('last'):
            parts = e['last'].split('\n')
            assert len(parts) <= 2 and all(len(x) <= 42 for x in parts), e['name']
            L.append(f'EnemyLast{i}:')
            L.append(' .db ' + ', $0A, '.join('"' + x.replace('"', "'") + '"' for x in parts) + ', 0')

    # what Mira sees when she looks at a foe (X/Y/Select on the target cursor, playtest p04 #7; enemy_look.py)
    import enemy_look
    L.append('EnemyLook:')
    L.append(' .dw ' + ', '.join(f'EnemyLook{i} & $FFFF' for i in range(len(EN.ENEMIES))))
    for i, e in enumerate(EN.ENEMIES):
        parts = enemy_look.look_line(e).split('\n')
        assert len(parts) <= 2 and all(len(x) <= 38 for x in parts), e['name']
        L.append(f'EnemyLook{i}:')
        L.append(' .db ' + ', $0A, '.join('"' + x.replace('"', "'") + '"' for x in parts) + ', 0')

    # formations
    def song_id(name):          # SONG_* numbers from the soundbank (built before us)
        for line in open(os.path.join(ROOT, 'build', 'audio', 'audio.inc')):
            if line.startswith(f'SONG_{name.upper()} = '):
                return int(line.split('=')[1])
        raise SystemExit(f'formation song {name!r} not found in audio.inc')
    L.append('FormationTable:')
    for i, fm in enumerate(EN.FORMATIONS):
        pos = fm.get('pos') or layout(fm, arts_info, arts_masks)
        if fm.get('bottom'):      # the Warden arms' mantle pieces must meet on one row whatever each picture's height
            arts_ = [EN.ENEMIES[EN.ENEMY_IDS[n]]['art'] for n in fm['enemies']]
            pos = [(x, fm['bottom'] - arts_info[a][1]) for (x, _), a in zip(pos, arts_)]
        rec = bytearray(16)
        rec[0] = len(fm['enemies'])
        rec[1] = (1 if fm['boss'] else 0) | (2 if fm.get('m7') else 0) | (4 if fm.get('m7') == 'clock' else 0)
        rec[2] = song_id(fm['song']) if fm['song'] else 0
        rec[3] = (fm.get('win', 0) & 7) | (8 if fm.get('stop') else 0) | (16 if fm.get('sing') else 0) | \
            (32 if fm.get('quiet') else 0) | (128 if fm.get('lamp') else 0)
        for k, nm in enumerate(fm['enemies']):
            rec[4 + k * 3] = EN.ENEMY_IDS[nm]
            rec[5 + k * 3] = pos[k][0]
            rec[6 + k * 3] = pos[k][1]
        L.append(db(rec))
        I.append(f'FORM_{fm["name"].upper()} = {i}')
    I.append(f'EGFX_ORLA_SONG = {arts_order.index("warden_boss:song")}   ; Orla sung: 4 more palettes follow hers (bt_verse)')

    # encounter groups
    L.append('EncGroupTable:')
    groups = list(EN.ENCOUNTER_GROUPS.items())
    for gi, (name, _) in enumerate(groups):
        L.append(f' .dw EncGroup{gi} & $FFFF')
        I.append(f'ENC_{name.upper()} = {gi}')
    for gi, (name, (bd, forms)) in enumerate(groups):
        ids = [G.formation_id(f) for f in forms]
        L.append(f'EncGroup{gi}:')
        L.append(db(bytes([BACKDROPS.index(bd), len(ids)] + ids)))
    for i, b in enumerate(BACKDROPS):
        I.append(f'BG_{b.upper()} = {i}')
    for i, n in enumerate(G.ITEM_IDS):
        pass
    for n, v in G.ITEM_IDS.items():
        I.append(f'ITEM_{G.norm(n).upper()} = {v}')
    open(os.path.join(out, 'gamedata.asm'), 'w').write('\n'.join(L) + '\n')
    open(os.path.join(out, 'data_ids.inc'), 'w').write('\n'.join(I) + '\n')
    print(f'data: {len(EN.ENEMIES)} enemies, {len(EN.FORMATIONS)} formations, {len(ARTS)} arts')


if __name__ == '__main__':
    main()
