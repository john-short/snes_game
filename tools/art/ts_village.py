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
    bush = Canvas(16, 16)
    bush.blit(grass_t, 0, 0)
    b = Canvas(16, 16)
    b.ellipse(7.5, 9, 7, 6, P(2, 3))
    b.ellipse(6, 8, 4, 3, P(2, 4))
    b.ellipse(5, 7, 1.5, 1.2, P(2, 5))
    b.set(10, 9, P(2, 11)); b.set(4, 11, P(2, 11)); b.set(11, 12, P(2, 11))
    b.outline(P(2, 1))
    bush.blit(b, 0, 0)
    ts.add('bush', bush, attr=SOLID)
    # rock
    rock = grass_t.copy()
    r = Canvas(16, 16)
    r.ellipse(7.5, 9.5, 6.5, 5, P(2, 13))
    r.ellipse(6, 8, 3.5, 2.5, P(2, 14))
    for x in range(3, 13):
        r.set(x, 13, P(2, 12))
    r.outline(P(2, 1))
    rock.blit(r, 0, 0)
    ts.add('rock', rock, attr=SOLID)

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
    well.ellipse(7.5, 9, 7, 5.5, P(3, 14)); well.ellipse(7.5, 8.5, 4.5, 3, P(3, 11))
    well.ellipse(7.5, 8, 3, 1.5, P(3, 12)); well.outline(O)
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
    if outdir:
        ts.build(outdir)
    return ts


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
    ts = build_village(os.path.join(root, 'build', 'gfx'))
    ts.preview(os.path.join(root, 'build', 'ts_village.png'), scale=3)
    print('tiles', len(ts.chr) // 32)
