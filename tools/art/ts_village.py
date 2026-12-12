"""Village tileset: coastal grass, paths, water, sand, trees, houses, docks."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, hexcol  # noqa: E402
from tileset import Tileset, terrain_quadrants, SOLID, WATER, COUNTER, DOOR, ENCOUNT  # noqa: E402
import textures as T  # noqa: E402


def P(i, s):
    return i * 16 + s


def H(*cs):
    return [(0, 0, 0)] + [hexcol(c) for c in cs]


GROUND = H('#4a7a3a', '#62983e', '#84b44c', '#7c5834', '#a8824e', '#c8a46c', '#2a5a9c', '#3a78c0',
           '#64a0dc', '#d8ecf8', '#e0cc90', '#c4ac70', '#2c4434', '#d84c4c', '#f0d850')
TREES = H('#1c2c1c', '#2c5a2c', '#3e7c34', '#5ea040', '#8cc858', '#5a3a22', '#7c5430',
          '#4a7a3a', '#62983e', '#84b44c', '#c04040', '#5a5a64', '#8a8a94', '#b4b4bc', '#f0f0f0')
BUILD = H('#24181c', '#b49c84', '#dccab0', '#f4ead8', '#5c3c24', '#8c6038', '#b48450',
          '#7c2c2c', '#a8443c', '#cc6c54', '#3c5c7c', '#8cc0e0', '#6c6470', '#948c98', '#c0b8c4')
LIGHT = H('#141420', '#e8e6ee', '#b8bcd0', '#7c809c', '#c8424c', '#943038', '#5c2030', '#3a3e5a',
          '#5a5e7c', '#8a8eaa', '#ffd870', '#fff6c8', '#6c7084', '#9498ac', '#c4c8d8')
MUD = H('#1a1410', '#4a3a2a', '#5e4a34', '#76603e', '#8e7850', '#3a2e22', '#2a3a4a', '#e0cc90',
        '#7a5a38', '#a07848', '#c8a060', '#5a7a3c', '#c87c8c', '#e8d0b0', '#90a0b0')
DOCKS = H('#1c1c28', '#2c4c74', '#3c6ca0', '#64a0cc', '#4c3420', '#7c5c38', '#a4804c',
          '#2a5a9c', '#3a78c0', '#64a0dc', '#d8ecf8', '#d4b47c', '#f8d860', '#e08c30', '#f8f8f8')

G_DARK, G_MID, G_LIGHT = P(1, 1), P(1, 2), P(1, 3)
D_DARK, D_MID, D_LIGHT = P(1, 4), P(1, 5), P(1, 6)
W_DEEP, W_MID, W_LIGHT, W_FOAM = P(1, 7), P(1, 8), P(1, 9), P(1, 10)
S_MID, S_DARK = P(1, 11), P(1, 12)
SHORE = P(1, 13)


def build_village(outdir=None):
    ts = Tileset('village')
    ts.palette(1, GROUND)
    ts.palette(2, TREES)
    ts.palette(3, BUILD)
    ts.palette(4, DOCKS)

    grass = T.grass([G_DARK, G_MID, G_LIGHT], seed=1)
    grass2 = T.grass([G_DARK, G_MID, G_LIGHT], seed=7)
    ts.add('void', Canvas(16, 16, P(1, 13)), attr=SOLID)
    ts.add('grass', grass)
    ts.add('grass2', grass2)
    ts.add('tallgrass', T.grass([G_DARK, G_MID, G_DARK], seed=3), attr=ENCOUNT)
    ts.add('flowers_r', T.flowers(grass, P(1, 14), P(1, 15), seed=2))
    ts.add('flowers_y', T.flowers(grass2, P(1, 15), P(1, 6), seed=5))

    dirt = T.dirt([D_DARK, D_MID, D_LIGHT], seed=4)
    ts.add_terrain('path', terrain_quadrants(dirt, grass, edge_col=G_DARK, depth=2, radius=4))
    water = T.water([W_DEEP, W_MID, W_LIGHT, W_FOAM], seed=1)
    ts.cycle(1, 7, 3, 14)          # shimmer (placeholder until the water is redrawn)
    ts.add_terrain('water', terrain_quadrants(water, grass, edge_col=SHORE, edge2_col=W_FOAM,
                                              depth=3, radius=4), attr=SOLID | WATER)
    sand = T.sand([S_DARK, S_MID, W_FOAM], seed=2)
    ts.add_terrain('sand', terrain_quadrants(sand, grass, edge_col=G_DARK, depth=2, radius=4))
    # water meeting sand (beach)
    ts.add_terrain('sea', terrain_quadrants(water, sand, edge_col=W_FOAM, edge2_col=W_LIGHT,
                                            depth=3, radius=4), attr=SOLID | WATER)

    # ---- trees ----
    tree = T.round_tree([P(2, 2), P(2, 3), P(2, 4), P(2, 5)], [P(2, 6), P(2, 7)], P(2, 1))
    top = tree.sub(0, 0, 16, 16)
    bot = tree.sub(0, 16, 16, 16)
    grass_t = T.grass([P(2, 8), P(2, 9), P(2, 10)], seed=1)   # grass in tree palette
    bot_l = grass_t.copy()
    bot_l.blit(bot, 0, 0)
    # little shadow under the trunk
    for x in range(3, 13):
        if bot_l.px[15][x] in (P(2, 9), P(2, 10)):
            bot_l.px[15][x] = P(2, 8)
    ts.add('tree_top', grass, upper=top)
    ts.add('tree_bot', bot_l, attr=SOLID)
    # tree top over another tree's bottom (dense forest)
    stacked = bot_l.copy()
    ts.add('tree_top_over', stacked, upper=top, attr=SOLID)
    # bush
    b = Canvas(16, 16)
    b.ellipse(7.5, 9, 7, 6, P(2, 3))
    b.ellipse(6, 8, 4, 3, P(2, 4))
    b.ellipse(5, 7, 1.5, 1.2, P(2, 5))
    b.set(10, 9, P(2, 11)); b.set(4, 11, P(2, 11)); b.set(11, 12, P(2, 11))
    b.outline(P(2, 1))
    ts.add('bush', grass_t, upper=b, attr=SOLID, upper_pri=False, base='grass')
    # rock
    r = Canvas(16, 16)
    r.ellipse(7.5, 9.5, 6.5, 5, P(2, 13))
    r.ellipse(6, 8, 3.5, 2.5, P(2, 14))
    for x in range(3, 13):
        r.set(x, 13, P(2, 12))
    r.outline(P(2, 1))
    ts.add('rock', grass_t, upper=r, attr=SOLID, upper_pri=False, base='grass')

    # ---- buildings ----
    O = P(3, 1)
    plaster = [P(3, 2), P(3, 3), P(3, 4)]
    wood = [P(3, 5), P(3, 6), P(3, 7)]
    roof = [P(3, 8), P(3, 9), P(3, 10)]
    wall = Canvas(16, 16, plaster[1])
    for y in range(16):
        for x in range(16):
            if (x * 7 + y * 13) % 23 == 0:
                wall.px[y][x] = plaster[0]
    wall.hline(0, 15, 16, plaster[0])
    wall.hline(0, 0, 16, P(3, 1))
    # timber frame
    walltim = wall.copy()
    walltim.vline(0, 0, 16, wood[0])
    walltim.vline(15, 0, 16, wood[0])
    ts.add('wall', wall.copy(), attr=SOLID)
    wl = wall.copy(); wl.vline(0, 0, 16, wood[1]); wl.vline(1, 0, 16, wood[0])
    wr = wall.copy(); wr.vline(15, 0, 16, wood[1]); wr.vline(14, 0, 16, wood[0])
    ts.add('wall_l', wl, attr=SOLID)
    ts.add('wall_r', wr, attr=SOLID)
    win = wall.copy()
    win.rect(3, 3, 10, 9, wood[0])
    win.rect(4, 4, 8, 7, P(3, 11))
    win.rect(4, 4, 3, 3, P(3, 12)); win.set(5, 7, P(3, 12))
    win.vline(7, 4, 7, wood[1]); win.hline(4, 7, 8, wood[1])
    win.hline(2, 12, 12, wood[2]); win.hline(2, 13, 12, wood[0])
    ts.add('window', win, attr=SOLID)
    door = wall.copy()
    door.rect(3, 2, 10, 14, O)
    door.rect(4, 3, 8, 13, wood[1])
    for x in (6, 9):
        door.vline(x, 3, 13, wood[0])
    door.hline(4, 3, 8, wood[2])
    door.set(10, 9, P(3, 15))
    ts.add('door', door, attr=DOOR)
    # roof
    rf = T.shingles(roof, seed=1)
    ts.add('roof', rf, attr=SOLID)
    rl = rf.copy(); rl.vline(0, 0, 16, O); rl.vline(1, 0, 16, roof[2])
    rr = rf.copy(); rr.vline(15, 0, 16, O); rr.vline(14, 0, 16, roof[0])
    ts.add('roof_l', rl, attr=SOLID)
    ts.add('roof_r', rr, attr=SOLID)
    ridge = rf.copy(); ridge.rect(0, 0, 16, 3, roof[0]); ridge.hline(0, 0, 16, O); ridge.hline(0, 3, 16, roof[2])
    ts.add('roof_top', ridge, attr=SOLID)
    rtl = ridge.copy(); rtl.vline(0, 0, 16, O); rtl.vline(1, 1, 15, roof[2])
    rtr = ridge.copy(); rtr.vline(15, 0, 16, O); rtr.vline(14, 1, 15, roof[0])
    ts.add('roof_top_l', rtl, attr=SOLID)
    ts.add('roof_top_r', rtr, attr=SOLID)
    eave = rf.copy(); eave.rect(0, 12, 16, 4, roof[0]); eave.hline(0, 12, 16, roof[2]); eave.hline(0, 15, 16, O)
    ts.add('eave', eave, attr=SOLID)
    el = eave.copy(); el.vline(0, 0, 16, O)
    er = eave.copy(); er.vline(15, 0, 16, O)
    ts.add('eave_l', el, attr=SOLID)
    ts.add('eave_r', er, attr=SOLID)
    # chimney on roof
    ch = rf.copy()
    ch.rect(5, 0, 6, 12, P(3, 14)); ch.rect(5, 0, 6, 2, P(3, 15)); T.outline_rect(ch, 5, 0, 6, 12, O)
    ts.add('chimney', ch, attr=SOLID)
    # stone walls / foundations
    stone = T.stone_wall([P(3, 13), P(3, 14), P(3, 15), P(3, 13)])
    ts.add('stonewall', stone, attr=SOLID)
    # wooden floor (interiors use another tileset, but porches here)
    ts.add('porch', T.planks(wood, seed=3))

    # ---- props ----
    fence = grass.copy()
    fz = Canvas(16, 16)
    fz.rect(0, 6, 16, 2, wood[2]); fz.rect(0, 10, 16, 2, wood[1])
    fz.rect(2, 3, 3, 12, wood[1]); fz.rect(11, 3, 3, 12, wood[1])
    fz.vline(2, 3, 12, wood[2]); fz.vline(11, 3, 12, wood[2])
    fz.outline(O)
    fence_t = T.grass([P(2, 8), P(2, 9), P(2, 10)], seed=1)
    # fence uses building palette: draw over plain colour grass from building palette? no grass there:
    # put fence on upper layer instead so the grass below stays in the ground palette.
    ts.add('fence', grass, upper=fz, attr=SOLID, upper_pri=False)
    sign = Canvas(16, 16)
    sign.rect(2, 2, 12, 8, wood[1]); sign.hline(2, 2, 12, wood[2])
    sign.hline(4, 5, 8, wood[0]); sign.hline(4, 7, 6, wood[0])
    sign.rect(7, 10, 2, 5, wood[0])
    sign.outline(O)
    ts.add('sign', grass, upper=sign, attr=SOLID, upper_pri=False)
    barrel = Canvas(16, 16)
    barrel.ellipse(7.5, 8, 6, 7, wood[1])
    barrel.rect(3, 4, 10, 1, wood[0]); barrel.rect(3, 11, 10, 1, wood[0])
    barrel.vline(5, 2, 12, wood[2])
    barrel.outline(O)
    ts.add('barrel', grass, upper=barrel, attr=SOLID, upper_pri=False)
    crate = Canvas(16, 16)
    crate.rect(2, 3, 12, 12, wood[1]); crate.line(2, 3, 13, 14, wood[0]); crate.line(13, 3, 2, 14, wood[0])
    crate.rect(2, 3, 12, 2, wood[2])
    crate.outline(O)
    ts.add('crate', grass, upper=crate, attr=SOLID, upper_pri=False)
    well = Canvas(16, 16)
    # stone drum with brick courses
    well.rect(2, 8, 12, 7, P(3, 14))
    for yy in (10, 12):
        well.hline(2, yy, 12, P(3, 13))
    for yy, xs in ((8, (5, 10)), (10, (3, 8, 12)), (12, (5, 10))):
        for xx in xs:
            well.vline(xx, yy + 1, 1, P(3, 13))
    well.vline(2, 8, 7, P(3, 13))
    # rim and dark water
    well.ellipse(7.5, 7.5, 6, 2.6, P(3, 15))
    well.ellipse(7.5, 7.5, 4, 1.4, P(3, 11))
    well.set(6, 7, P(3, 12))
    # wooden frame: two posts, crossbeam, rope and bucket
    well.vline(2, 1, 7, P(3, 6)); well.vline(13, 1, 7, P(3, 6))
    well.hline(1, 1, 14, P(3, 5)); well.hline(2, 2, 12, P(3, 7))
    well.vline(8, 3, 2, P(3, 2))
    well.rect(7, 5, 3, 2, P(3, 5))
    well.outline(O)
    ts.add('well', grass, upper=well, attr=SOLID, upper_pri=False)

    # ---- docks (palette 4 includes water colours) ----
    dw = [P(4, 5), P(4, 6), P(4, 7)]
    dock = T.planks(dw, vertical=True, seed=5)
    ts.add('dock', dock)
    dock_h = T.planks(dw, vertical=False, seed=6)
    ts.add('dock_h', dock_h)
    post = T.water([P(4, 8), P(4, 9), P(4, 10), P(4, 11)], seed=3)
    pz = Canvas(16, 16)
    pz.ellipse(7.5, 8, 3.5, 3.5, dw[1]); pz.ellipse(7, 7, 2, 2, dw[2]); pz.outline(P(4, 1))
    post.blit(pz, 0, 0)
    ts.add('dock_post', post, attr=SOLID)
    ts.add('water_plain', T.water([P(4, 8), P(4, 9), P(4, 10), P(4, 11)], seed=1), attr=SOLID | WATER)
    lamp = Canvas(16, 16)
    lamp.rect(7, 6, 2, 10, P(4, 1))
    lamp.rect(5, 1, 6, 6, P(4, 13)); lamp.rect(6, 2, 4, 3, P(4, 15)); lamp.outline(P(4, 1))
    ts.add('lamppost', grass, upper=lamp, attr=SOLID, upper_pri=False)
    add_harbour(ts, grass)
    if outdir:
        ts.build(outdir)
    return ts


def add_harbour(ts, grass):
    """Lighthouse, cliffs, the drained harbour (mud, stranded boats), chapel bits."""
    import math
    import random
    from tileset import terrain_quadrants as TQ
    ts.palette(5, LIGHT)
    ts.palette(6, MUD)
    LO = P(5, 1)
    WHT = [P(5, 2), P(5, 3), P(5, 4)]
    RED = [P(5, 5), P(5, 6), P(5, 7)]
    IRN = [P(5, 8), P(5, 9), P(5, 10)]
    LMP = [P(5, 11), P(5, 12)]
    STN = [P(5, 13), P(5, 14), P(5, 15)]

    # ---- lighthouse: 32 x 112 picture -> 2 x 7 metatiles (upper layer over grass) ----
    lh = Canvas(32, 112)
    cx = 15.5
    for y in range(30, 108):
        u = (y - 30) / 78
        hw = 9 + 4 * u
        band = ((y - 30) // 16) % 2
        for x in range(int(cx - hw), int(cx + hw) + 1):
            s_ = (x - (cx - hw)) / (2 * hw)
            k = 0 if s_ < 0.3 else (1 if s_ < 0.68 else 2)
            lh.set(x, y, (WHT if band == 0 else RED)[k])
    # door and windows
    lh.rect(12, 94, 8, 14, LO); lh.rect(13, 95, 6, 13, IRN[1]); lh.vline(15, 95, 13, IRN[0])
    lh.set(17, 101, LMP[0])
    for wy in (52, 76):
        lh.rect(14, wy, 3, 5, IRN[0]); lh.set(14, wy, IRN[2])
    # gallery
    lh.rect(3, 24, 26, 6, IRN[1]); lh.hline(3, 24, 26, IRN[2]); lh.hline(3, 29, 26, LO)
    for x in range(3, 29, 3):
        lh.vline(x, 18, 6, IRN[0])
    lh.hline(3, 18, 26, IRN[2])
    # lantern room (dark: the light has died) and roof
    lh.rect(9, 8, 14, 16, IRN[0])
    for x in (9, 14, 18, 22):
        lh.vline(x, 8, 16, LO)
    lh.rect(10, 10, 4, 12, P(5, 8)); lh.rect(15, 10, 3, 12, P(5, 9)); lh.rect(19, 10, 3, 12, P(5, 8))
    for y in range(0, 9):
        hw = y * 1.1
        for x in range(int(cx - hw), int(cx + hw) + 1):
            lh.set(x, y, RED[0] if x < cx - 1 else RED[1])
    lh.set(15, 0, IRN[2]); lh.set(16, 0, IRN[2])
    lh.outline(LO)
    # a lit version for the ending
    lit = lh.copy()
    lit.rect(10, 10, 12, 12, LMP[0]); lit.rect(13, 12, 6, 8, LMP[1])
    for r_ in range(7):
        for c_ in range(2):
            ts.add(f'lh_{r_}{c_}', grass, upper=lh.sub(c_ * 16, r_ * 16, 16, 16),
                   attr=(DOOR if r_ == 6 else SOLID) if r_ >= 2 else 0, upper_pri=True)
            ts.add(f'lhl_{r_}{c_}', grass, upper=lit.sub(c_ * 16, r_ * 16, 16, 16),
                   attr=(DOOR if r_ == 6 else SOLID) if r_ >= 2 else 0, upper_pri=True)
    # lighthouse door cell: a door attribute on the bottom middle
    door = grass.copy()
    ts.add('lh_door', grass, upper=Canvas(16, 16), attr=DOOR)

    # ---- stone ground / paving (palette 5 greys) ----
    pave = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            ly, lx = y % 8, (x + (4 if (y // 8) % 2 else 0)) % 8
            pave.px[y][x] = STN[0] if (ly == 7 or lx == 7) else (STN[2] if (ly == 0 or lx == 0) else STN[1])
    ts.add('pave', pave)

    # ---- cliffs: raised grass with rock faces (palette 2 has greys and greens) ----
    TG = [P(2, 8), P(2, 9), P(2, 10)]
    RK = [P(2, 12), P(2, 13), P(2, 14)]
    top = T.grass(TG, seed=11)
    ts.add_terrain('cliff', TQ(top, T.grass(TG, seed=1), edge_col=P(2, 1), edge2_col=RK[1], depth=1, radius=3),
                   attr=SOLID)

    def cliff_face(le, re_):
        c = Canvas(16, 16)
        r = random.Random(3 + le + 2 * re_)
        for y in range(16):
            for x in range(16):
                band = (y + (x * 3) % 5) // 5
                c.px[y][x] = [RK[2], RK[1], RK[1], RK[0]][band % 4]
                if (x * 7 + y * 5) % 19 == 0:
                    c.px[y][x] = P(2, 1)
        for x in range(16):
            c.set(x, 0, TG[2]); c.set(x, 1, TG[1] if x % 3 else TG[0])
            if r.random() < 0.4:
                c.set(x, 2, TG[0])
        c.hline(0, 15, 16, P(2, 1))
        if le:
            for y in range(16):
                for x in range(2):
                    c.set(x, y, TG[1])
                c.set(2, y, P(2, 1))
        if re_:
            for y in range(16):
                for x in range(14, 16):
                    c.set(x, y, TG[1])
                c.set(13, y, P(2, 1))
        return c
    ts.add('cliff_face', cliff_face(0, 0), attr=SOLID)
    ts.add('cliff_face_l', cliff_face(1, 0), attr=SOLID)
    ts.add('cliff_face_r', cliff_face(0, 1), attr=SOLID)
    ts.add('cliff_face_lr', cliff_face(1, 1), attr=SOLID)
    # stone steps cut into a cliff
    steps = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            steps.px[y][x] = RK[2] if y % 4 == 0 else (RK[1] if y % 4 < 3 else RK[0])
    steps.vline(0, 0, 16, P(2, 1)); steps.vline(15, 0, 16, P(2, 1))
    ts.add('steps', steps)

    # ---- the drained harbour: cracked mud ----
    M = [P(6, 2), P(6, 3), P(6, 4), P(6, 5)]
    WET = P(6, 6)
    def mud_tex(seed, wet=False):
        c = Canvas(16, 16)
        r = random.Random(seed)
        for y in range(16):
            for x in range(16):
                c.px[y][x] = M[1] if r.random() < 0.75 else M[2]
        # crack polygons
        for _ in range(3):
            x, y = r.randrange(16), r.randrange(16)
            for k in range(r.randrange(5, 10)):
                c.set(x, y, M[0] if not wet else WET)
                x += r.choice((-1, 0, 1)); y += r.choice((0, 1))
        for _ in range(4):
            c.set(r.randrange(16), r.randrange(16), M[3])
        return c
    mud = mud_tex(1)
    msand = T.sand([M[3], P(6, 7), P(6, 13)], seed=2)
    ts.add('msand', msand)
    ts.add_terrain('mud', TQ(mud, msand, edge_col=M[0], depth=1, radius=3))
    ts.add('mud2', mud_tex(5))
    ts.add('mud3', mud_tex(9))
    # flat details are overlays on whatever mud surrounds them
    puddle = Canvas(16, 16)
    puddle.ellipse(8, 9, 5, 3, P(6, 6)); puddle.ellipse(7, 8, 2, 1, P(6, 15))
    ts.add('puddle', mud, upper=puddle, upper_pri=False, base='mud')
    debris = Canvas(16, 16)
    for (x, y) in ((4, 4), (11, 10)):
        debris.ellipse(x, y, 1.6, 1.1, P(6, 13)); debris.set(x, y - 1, P(6, 14))
    for y in range(6, 14):
        debris.set(6 + (y % 3 == 0), y, P(6, 12))
    ts.add('mud_debris', mud, upper=debris, upper_pri=False, base='mud')
    # stranded fish (flavour)
    fish = Canvas(16, 16)
    fish.ellipse(8, 9, 3.5, 1.5, P(6, 15)); fish.set(4, 8, P(6, 15)); fish.set(4, 10, P(6, 15))
    fish.set(10, 9, P(6, 1))
    ts.add('mud_fish', mud, upper=fish, upper_pri=False, base='mud')

    # ---- beached boats: 48 x 32 picture -> 3 x 2 metatiles over mud ----
    WD = [P(6, 8), P(6, 9), P(6, 10), P(6, 11)]
    boat = Canvas(48, 32)
    for y in range(4, 30):
        for x in range(2, 46):
            # tilted hull: ellipse-ish, deck lighter
            dx, dy = (x - 24) / 22, (y - 18) / 11
            if dx * dx + dy * dy <= 1:
                k = 3 if y < 12 else (2 if y < 18 else (1 if y < 24 else 0))
                boat.px[y][x] = WD[k]
    for x in range(6, 42, 5):
        for y in range(9, 27):
            if boat.get(x, y) % 16:
                boat.set(x, y, WD[0])
    boat.rect(22, 0, 2, 14, WD[0]); boat.hline(14, 3, 20, WD[1])   # broken mast and yard
    boat.outline(P(6, 1))
    for r_ in range(2):
        for c_ in range(3):
            ts.add(f'boat_{r_}{c_}', mud, upper=boat.sub(c_ * 16, r_ * 16, 16, 16), attr=SOLID, upper_pri=False)
    # rowboat (single tile)
    row = Canvas(16, 16)
    row.ellipse(7.5, 9, 7, 4.5, WD[1]); row.ellipse(7.5, 8, 5.5, 2.8, WD[3]); row.hline(3, 8, 10, WD[0])
    row.outline(P(6, 1))
    ts.add('rowboat', mud, upper=row, attr=SOLID, upper_pri=False)
    # mooring rope post on mud and an anchor
    anc = Canvas(16, 16)
    anc.vline(7, 2, 11, P(6, 14)); anc.vline(8, 2, 11, P(6, 15)); anc.hline(4, 5, 8, P(6, 14))
    for x in range(3, 13):
        anc.set(x, 12 - int(2 * math.sin((x - 3) / 9 * math.pi)), P(6, 14))
    anc.outline(P(6, 1))
    ts.add('anchor', mud, upper=anc, attr=SOLID, upper_pri=False)
    # dock planks over mud (the harbour piers now stand on dry ground)
    dk = T.planks([P(6, 8), P(6, 9), P(6, 10)], vertical=True, seed=5)
    ts.add('pier', dk)
    dkh = T.planks([P(6, 8), P(6, 9), P(6, 10)], vertical=False, seed=6)
    ts.add('pier_h', dkh)
    pz = Canvas(16, 16)
    pz.ellipse(7.5, 8, 3.5, 3.5, P(6, 9)); pz.ellipse(7, 7, 2, 2, P(6, 10)); pz.outline(P(6, 1))
    ts.add('pier_post', mud, upper=pz, attr=SOLID, upper_pri=False, base='mud')
    # chapel bell (upper over roof) and a stone cross marker
    bell = Canvas(16, 16)
    bell.rect(3, 1, 10, 2, P(5, 9)); bell.ellipse(7.5, 8, 4, 5, P(5, 11)); bell.ellipse(6.5, 7, 1.5, 3, P(5, 12))
    bell.rect(3, 12, 10, 2, P(5, 11)); bell.outline(LO)
    ts.add('bell', grass, upper=bell, attr=SOLID, upper_pri=False)
    grave = Canvas(16, 16)
    grave.rect(5, 3, 6, 11, STN[1]); grave.rect(5, 3, 6, 1, STN[2]); grave.rect(3, 13, 10, 2, STN[0])
    grave.rect(7, 6, 2, 5, STN[0]); grave.hline(6, 7, 4, STN[0]); grave.outline(LO)
    ts.add('stone_marker', grass, upper=grave, attr=SOLID, upper_pri=False)


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    ts = build_village(os.path.join(root, 'build', 'gfx'))
    ts.preview(os.path.join(root, 'build', 'ts_village.png'), scale=3)
    print('tiles', len(ts.chr) // 32)
