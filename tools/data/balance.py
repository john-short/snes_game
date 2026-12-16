#!/usr/bin/env python3
"""Battle balance simulator. Mirrors the formulas in src/battle/bt_action.asm:

  physical: (atk - def/2 + 2) * power/100, minus rand(dmg/8+1), crit (2+luck/8)/64 x1.5
  magic:    power * (mag + 24) / 32 - res/2, same randomising
  element:  weak x2, resist x0.5;  miss 1/32 on physical hits
  order:    agi + rand(agi/4 + 1), descending, every round

Party policy: heal with a Tonic below 35% HP (if any left), cast the best
damaging art the target is weak to while LP lasts, otherwise attack the
lowest-HP enemy. Enemy policy: weighted AI table (ai2 below 50% HP).

Usage:
  python3 tools/data/balance.py                 # chapter 1 report
  python3 tools/data/balance.py --group gullcave --level 4 --party mira
"""
import argparse
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gamedata as G  # noqa: E402
import enemies as EN  # noqa: E402

ELEM = {'none': -1, 'light': 0, 'fire': 1, 'frost': 2, 'storm': 3, 'water': 4, 'dark': 5}
ENEMY_BY_NAME = {e['name']: e for e in EN.ENEMIES}
FORM_BY_NAME = {f['name']: f for f in EN.FORMATIONS}
ART_BY_NAME = {a[0]: a for a in G.ARTS}
EART_BY_NAME = {a[0]: a for a in EN.ENEMY_ARTS}
WEAPON = {w[0]: w[2] for w in G.WEAPONS}
ARMOUR = {a[0]: (a[2], a[3]) for a in G.ARMOUR}
CHAR_IDX = {c[0].lower(): i for i, c in enumerate(G.CHARACTERS)}


def emask_has(spec, elem):
    return elem in spec.split() if spec else False


class Unit:
    def __init__(self, **kw):
        self.__dict__.update(kw)
        self.status = set()

    @property
    def alive(self):
        return self.hp > 0


def make_hero(name, level, weapon=None, armour=None, charm_def=0, noarts=False):
    ci = CHAR_IDX[name]
    nm, base, growth, w0, a0 = G.CHARACTERS[ci]
    s = [int(base[k] + growth[k] * (level - 1)) for k in range(8)]
    hp, lp, st, df, mg, rs, ag, lk = s
    w = WEAPON[weapon or w0]
    ad, ar = ARMOUR[armour or a0]
    arts = [] if noarts else [a for a in G.ARTS if a[6] == ci and a[7] <= level]
    return Unit(name=nm, hero=True, hp=hp, mhp=hp, lp=lp, mlp=lp, atk=st + w, df=df + ad + charm_def,
                mag=mg, res=rs + ar, agi=ag, luck=lk, arts=arts, weak='', resist='')


def make_enemy(name):
    e = ENEMY_BY_NAME[name]
    s = EN.stats(e)
    return Unit(name=name, hero=False, hp=s['hp'], mhp=s['hp'], atk=s['atk'], df=s['df'], mag=s['mag'],
                res=s['res'], agi=s['agi'], luck=4, xp=s['xp'], gold=s['gold'], ai=e['ai'], ai2=e['ai2'],
                weak=e['weak'], resist=e['resist'], undead=e['undead'])


def rnd_dmg(r, d):
    d = max(1, int(d))
    return max(1, d - r.randrange(min(255, d // 8 + 1)))


def elem_scale(d, elem, tgt):
    if elem and elem != 'none':
        if emask_has(tgt.weak, elem):
            d *= 2
        elif emask_has(tgt.resist, elem):
            d //= 2
    return d


def phys(r, a, t, power=100, elem='none'):
    if r.randrange(32) == 0 or ('blind' in a.status and r.randrange(2)):
        return 0
    atk = a.atk // 2 if 'weak' in a.status else a.atk
    d = max(0, atk - t.df // 2) + 2
    d = max(1, d * power // 100)
    d = rnd_dmg(r, d)
    if r.randrange(64) < 2 + a.luck // 8:
        d += d // 2
    return elem_scale(d, elem, t)


def magic(r, a, t, power, elem):
    d = max(1, power * (a.mag + 24) // 32 - t.res // 2)
    return elem_scale(rnd_dmg(r, d), elem, t)


def battle(r, party, foes, tonics):
    """Returns (won, rounds, tonics_left)."""
    for rnd in range(1, 60):
        order = sorted(party + foes, key=lambda u: -(u.agi + r.randrange(u.agi // 4 + 1)))
        for u in order:
            if not u.alive:
                continue
            if 'sleep' in u.status:
                if r.randrange(3) == 0:
                    u.status.discard('sleep')
                continue
            heroes = [h for h in party if h.alive]
            enemies = [e for e in foes if e.alive]
            if not heroes or not enemies:
                break
            if u.hero:
                low = min(heroes, key=lambda h: h.hp / h.mhp)
                if low.hp < low.mhp * 0.45 and tonics > 0:
                    tonics -= 1
                    low.hp = min(low.mhp, low.hp + 60)
                    continue
                mend = [a for a in u.arts if a[2] == 'heal' and a[1] <= u.lp]
                if low.hp < low.mhp * 0.35 and mend:
                    a = mend[0]
                    u.lp -= a[1]
                    low.hp = min(low.mhp, low.hp + magic(r, u, Unit(res=0, weak='', resist=''), a[3], 'none'))
                    continue
                t = min(enemies, key=lambda e: e.hp)
                best = None
                for a in u.arts:
                    if a[2] in ('dmg', 'phys') and a[1] <= u.lp and a[1] > 0:
                        tg = enemies if a[5] == 'enemies' else [t]
                        est = sum(elem_scale(10, a[4], x) for x in tg)
                        if best is None or est > best[0]:
                            best = (est, a, tg)
                if best and best[0] >= 20:
                    _, a, tg = best
                    u.lp -= a[1]
                    for x in tg:
                        if a[2] == 'phys':
                            x.hp -= phys(r, u, x, a[3], a[4])
                        else:
                            x.hp -= magic(r, u, x, a[3], a[4])
                else:
                    t.hp -= phys(r, u, t)
            else:
                table = u.ai2 if (u.ai2 and u.hp < u.mhp // 2) else u.ai
                tot = sum(w for w, _ in table)
                k = r.randrange(tot)
                for w, act in table:
                    if k < w:
                        break
                    k -= w
                t = r.choice(heroes)
                if act == 'attack':
                    t.hp -= phys(r, u, t)
                else:
                    nm, kind, power, elem, tgt, st = EART_BY_NAME[act]
                    tg = heroes if tgt == 'all' else ([u] if tgt in ('self', 'ally') else [t])
                    for x in tg:
                        if kind == 'phys':
                            x.hp -= phys(r, u, x, power, elem)
                        elif kind in ('dmg', 'drain'):
                            x.hp -= magic(r, u, x, power, elem)
                        elif kind == 'buff' and not getattr(x, 'buffed', False):
                            x.buffed = True
                            x.atk += x.atk // 2
                        elif kind == 'heal':
                            if getattr(x, 'undead', False):
                                x.hp -= power       # undead burn on healing (BtHeal)
                            else:
                                x.hp = min(x.mhp, x.hp + power)
                        if st != '-' and kind != 'heal' and r.randrange(3) == 0:
                            x.status.add(st)
            for x in party + foes:
                x.hp = max(0, x.hp)
        if not any(h.alive for h in party):
            return False, rnd, tonics
        if not any(e.alive for e in foes):
            return True, rnd, tonics
    return False, 60, tonics


def run_formation(fname, heroes, n=400, tonics=0, seed=1):
    r = random.Random(seed)
    wins = 0
    hp_left = 0.0
    rounds = 0
    used = 0
    for _ in range(n):
        party = [make_hero(**h) for h in heroes]
        foes = [make_enemy(e) for e in FORM_BY_NAME[fname]['enemies']]
        won, rd, tl = battle(r, party, foes, tonics)
        wins += won
        rounds += rd
        used += tonics - tl
        hp_left += sum(p.hp for p in party) / sum(p.mhp for p in party)
    xp = sum(EN.stats(ENEMY_BY_NAME[e])['xp'] for e in FORM_BY_NAME[fname]['enemies'])
    return wins / n, hp_left / n, rounds / n, used / n, xp


def report(group, heroes, tonics=0):
    _, forms = EN.ENCOUNTER_GROUPS[group]
    lv = heroes[0]['level']
    print(f'-- {group} | ' + ', '.join(f"{h['name']} L{h['level']}" for h in heroes) + f' | tonics {tonics}')
    for f in forms:
        w, hp, rd, used, xp = run_formation(f, heroes, tonics=tonics)
        print(f'   {f:12s} win {w*100:5.1f}%  hp left {hp*100:5.1f}%  rounds {rd:4.1f}  tonics {used:3.1f}  xp {xp}')
    return lv


def levels():
    print('-- level thresholds: ' + ', '.join(f'L{lv}:{G.xp_for_level(lv)}' for lv in range(2, 9)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--group')
    ap.add_argument('--formation')
    ap.add_argument('--level', type=int, default=1)
    ap.add_argument('--party', default='mira')
    ap.add_argument('--tonics', type=int, default=0)
    ap.add_argument('--weapon')
    ap.add_argument('--armour')
    ap.add_argument('--attack-only', action='store_true', help='no arts (like A-mashing)')
    a = ap.parse_args()
    heroes = [dict(name=p, level=a.level) for p in a.party.split(',')]
    if a.attack_only:
        for h in heroes:
            h['noarts'] = True
    if a.weapon:
        heroes[0]['weapon'] = a.weapon
    if a.armour:
        heroes[0]['armour'] = a.armour
    if a.formation:
        w, hp, rd, used, xp = run_formation(a.formation, heroes, tonics=a.tonics)
        print(f'{a.formation}: win {w*100:.1f}% hp left {hp*100:.1f}% rounds {rd:.1f} tonics {used:.1f} xp {xp}')
    elif a.group:
        report(a.group, heroes, a.tonics)
    else:
        levels()
        for lv in (1, 2, 3):
            report('brindle', [dict(name='mira', level=lv)])
        for lv in (3, 4, 5):
            report('gullcave', [dict(name='mira', level=lv)])
        for lv in (4, 5, 6):
            w, hp, rd, used, xp = run_formation('hermit_king', [dict(name='mira', level=lv)], tonics=6)
            print(f'-- hermit_king Mira L{lv} 6 tonics: win {w*100:.1f}% hp left {hp*100:.1f}% '
                  f'rounds {rd:.1f} tonics used {used:.1f}')


if __name__ == '__main__':
    main()
