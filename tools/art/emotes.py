#!/usr/bin/env python3
"""Body poses for cutscenes: 8 extra field frames per main character.

Each pose is derived from the character's own shipped frames (sprites.sheet_frames,
after the walk bob), so it keeps the sheet's palette, outline and costume:

  kneel     down view, on one knee 6 px lower (the party also has up and side frames: KneelDirFrame)
  sit       side view (facing left), lowered, the thighs out in front
  lie       on the back in profile, drawn by hand (HUMAN_LIE; sprite review r6)
  armsup    down view, both arms raised beside the head
  lookup    down view, eyes raised a pixel
  hurt      down view, head knocked a pixel aside and down, eyes squeezed shut
  bow       down view, the head dipped 3 px showing its crown (the up frame's head)
  surprise  down view, a 2 px hop with the arms flung out

Osk (WOLF_SHEETS) kneels and bows in profile and lies in a hand-drawn frame (WOLF_LIE): his big head and
long coat made the front-view versions read as a head on a lump (cutscene review r6).

The frames are appended after a sheet's 9 walk frames (frames 9-16), so the field
engine's `sheet base + frame*192` reaches them unchanged. `PoseFrame` (written into
build/gfx/sprites.asm by sprites.py) is one byte per sheet and pose,
PoseFrame[sheet*8 + pose] = frame number, $FF where a sheet has no poses; the
script op `pose ACTOR KIND` reads it. build/gfx/poses.inc holds POSE_* ids.
"""

POSES = ['kneel', 'sit', 'lie', 'armsup', 'lookup', 'hurt', 'bow', 'surprise']

# sheets that get poses (sprites.SHEETS names): the party and the key NPCs
POSE_SHEETS = ('mira', 'osk', 'pell', 'tamsin', 'hob', 'corvane', 'abbess', 'solenne', 'sallow', 'wren',
               'teo', 'rhee')
# People the cutscenes pose (staging r3) get only the poses their scenes use, to fit the sprite banks.
# A pose a sheet lacks is $FF in PoseFrame and `pose` leaves the actor standing.
NPC_POSE_SHEETS = {
    'vash': ('kneel',), 'orla': ('sit', 'armsup'), 'liss': ('sit', 'armsup'), 'robed': ('bow',),
    'tobiah': ('sit',), 'varrin_elder': ('sit',), 'senn': ('sit',), 'proctor': ('sit',), 'fenwick': ('sit',), 'soldier': ('sit',),
    'marine': ('sit',), 'elder': ('sit',), 'varrin_dark': ('sit',), 'tidewife': ('sit',), 'brannock': ('kneel',), 'wick': ('kneel',), 'hannah': ('kneel',),
    'ash': ('sit',), 'hoarfrost': ('sit', 'kneel', 'armsup', 'hurt', 'lookup'), 'gun_captain': ('sit',), 'imogen': ('sit',), 'gunner': ('sit',),
}


def _npc_poses(name):
    return sorted(POSES.index(p) for p in NPC_POSE_SHEETS[name])

W, H = 16, 24
INK, SKIN, SKIN_D, SLEEVE, SLEEVE_D, EYE = 1, 2, 3, 6, 7, 10
import fieldcast  # noqa: E402

HEAD_ROWS = fieldcast.HEAD_ROWS     # rows 0-9 are the head in every body frame (field cast r1)
WAIST = fieldcast.WAIST_ROW         # the belt row; legs below it
ARM_X = (0, 1, 2, 3, 12, 13, 14, 15)  # columns the hanging arms (and their ink) can take


def _blank():
    return [[0] * W for _ in range(H)]


def _copy(px):
    return [row[:] for row in px]


def _canvas(px):
    from pixel import Canvas
    c = Canvas(W, H)
    c.px = px
    return c


def _shift(px, dy=0, dx=0):
    out = _blank()
    for y in range(H):
        for x in range(W):
            sy, sx = y - dy, x - dx
            if 0 <= sy < H and 0 <= sx < W:
                out[y][x] = px[sy][sx]
    return out


def _feet_row(px):
    """The lowest non-empty row (the feet or the shadow)."""
    for y in range(H - 1, -1, -1):
        if any(px[y]):
            return y
    return H - 1


def _outline(px):
    """Ink round any filled pixel that touches the empty background."""
    out = _copy(px)
    for y in range(H):
        for x in range(W):
            if px[y][x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < W and 0 <= b < H and px[b][a] not in (0, INK):
                    out[y][x] = INK
                    break
    return out


KNEEL_DROP = 6     # sprite review r10: the kneel must read as a kneel (it was 2-3 px under standing)


def _leg_cols(px, feet):
    """(trouser, boot) colours from a standing frame's leg and boot rows."""
    trouser = next((c for c in px[feet - 3] if c not in (0, INK)), 8)
    boot = next((c for c in px[feet - 2] if c not in (0, INK)), 11)
    return trouser, boot


def kneel(down, side, up):
    """Down view, on one knee, KNEEL_DROP px lower: the head and torso to the belt, the coat tails spread on the
    ground with a boot toe out each side. (John's playtest: the first frame dropped the boots; sprite review r10:
    3 px lower still read as standing.) The side and up views are kneel_side / kneel_up (KneelDirFrame)."""
    feet = _feet_row(down)
    trouser, boot = _leg_cols(down, feet)
    out = _blank()
    d = KNEEL_DROP
    for y in range(WAIST + 1):
        if y + d < H:
            out[y + d][:] = down[y][:]
    row = down[WAIST + 1]
    xs = [x for x in range(W) if row[x] not in (0, INK)]
    if xs:
        x0, x1 = xs[0], xs[-1]
        tail = [row[x] for x in range(x0, x1 + 1)]
        for i, c in enumerate(tail):                  # the tails a pixel wider each side, resting on the ground
            out[22][x0 + i] = c
        out[22][x0 - 1] = tail[0]; out[22][x1 + 1] = tail[-1]
        for x in (x0 - 2, x0 - 1):                    # boot toes peeking out under the tails
            out[23][x] = boot
        for x in (x1 + 1, x1 + 2):
            out[23][x] = boot
        for x in range(x0, x1 + 1):
            out[23][x] = out[23][x] or (INK if x % 2 else 0)
    return _outline(out)


def kneel_side(down, side, up):
    """Side view (facing left), on the right knee: torso KNEEL_DROP px lower, the left thigh out in front, its
    shin down to a planted boot, the right knee on the ground and its boot trailing behind."""
    feet = _feet_row(side)
    trouser, boot = _leg_cols(side, feet)
    out = _blank()
    d = KNEEL_DROP
    for y in range(WAIST + 1):
        if y + d < H:
            out[y + d][:] = side[y][:]
    row = side[WAIST + 1]
    for x in range(W):                                # the coat tails just below the belt
        if row[x] not in (0, INK):
            out[22][x] = row[x]
    xs = [x for x in range(W) if out[21][x] not in (0, INK)]
    fx = max(1, (xs[0] if xs else 4) - 3)             # the front knee, ahead of the body
    for x in range(fx, fx + 4):
        out[21][x] = trouser                          # the thigh, level
    out[22][fx] = trouser; out[22][fx + 1] = trouser  # the shin
    for x in range(fx - 1, fx + 3):
        out[23][x] = boot                             # the planted boot
    bx = (xs[-1] if xs else 11) - 1
    out[23][bx - 2] = trouser; out[23][bx - 1] = trouser   # the back knee on the ground
    for x in range(bx, min(W - 1, bx + 3)):
        out[23][x] = boot                             # the back boot trailing
    return _outline(out)


def kneel_up(down, side, up):
    """Up view (back to the camera), on one knee: torso KNEEL_DROP px lower, the coat tails on the ground and the
    soles of both boots showing under them."""
    feet = _feet_row(up)
    trouser, boot = _leg_cols(up, feet)
    out = _blank()
    d = KNEEL_DROP
    for y in range(WAIST + 1):
        if y + d < H:
            out[y + d][:] = up[y][:]
    row = up[WAIST + 1]
    xs = [x for x in range(W) if row[x] not in (0, INK)]
    if xs:
        x0, x1 = xs[0], xs[-1]
        for x in range(x0, x1 + 1):
            out[22][x] = row[x]
        mid = (x0 + x1) // 2
        for x in (mid - 3, mid - 2, mid + 2, mid + 3):
            if 0 <= x < W:
                out[23][x] = boot
    return _outline(out)


def sit(down, side, up):
    feet = _feet_row(side)
    out = _blank()
    drop = 21 - (WAIST + 1)                           # the hips come down to row 20
    for y in range(WAIST + 1):
        out[y + drop][:] = side[y][:]
    # the thighs out in front (the frame faces left), a boot at the end, on the ground row
    trouser = next((c for c in side[feet - 3] if c not in (0, INK)), 8)
    boot = next((c for c in side[feet - 1] if c not in (0, INK)), 11)
    for y in (20, 21):
        for x in range(2, 10):
            if not out[y][x] or out[y][x] == INK:
                out[y][x] = trouser
    for y in (20, 21, 22):
        out[y][1] = boot
    for x in range(3, 13):
        out[22][x] = out[22][x] or 0
    return _outline(out)


def lie(down, side, up):
    # the front view laid down on its back, head to the right, seen from above: the whole width of the body
    # (face, both arms, both legs) runs along the cell (sprite review r3 P2-8: the turned side view was only
    # ~9 px deep, so at 1x it read as a block with a hair wedge). 24 rows squeeze to 16 columns: 7 head rows,
    # 5 of the torso, 4 of the legs and feet; a ground shadow under it.
    feet = _feet_row(down)
    legs = list(range(WAIST + 1, feet))
    keep = [0, 2, 3, 5, 6, 7, 9][:HEAD_ROWS] + [HEAD_ROWS + i for i in (0, 1, 3, 4)] + [WAIST] + \
        [legs[i] for i in (1, len(legs) // 2, len(legs) - 2, len(legs) - 1)]
    rows = [down[y] for y in keep]
    n = len(rows)                                        # 16
    xs = [x for x in range(W) if any(r[x] for r in rows)]
    lo, hi = (min(xs), max(xs)) if xs else (0, W - 1)
    depth = hi - lo + 1
    top = max(4, H - 3 - depth)                          # lie on the floor: the body's far side at the top
    out = _blank()
    for x in range(n):                                   # rows[i] becomes column n - 1 - i (head at the right)
        r = rows[n - 1 - x]
        for k in range(depth):
            v = r[lo + k]
            if v and top + k < H - 1:
                out[top + k][x] = v
    out = _outline(out)
    bottom = max((y for y in range(H) if any(out[y])), default=H - 2)
    if bottom + 1 < H:                                   # a 1-row shadow under the body
        for x in range(1, W - 1):
            if any(out[yy][x] for yy in range(bottom - 2, bottom + 1)) and not out[bottom + 1][x]:
                out[bottom + 1][x] = INK
    return out


def armsup(down, side, up):
    out = _copy(down)
    # take the hanging arms off: anything outside the torso columns below the head
    for y in range(HEAD_ROWS, WAIST + 1):
        for x in ARM_X:
            out[y][x] = 0
    for x0, x1, x2 in ((0, 1, 2), (15, 14, 13)):          # outline column, sleeve column, shoulder
        for y in range(3, HEAD_ROWS + 3):
            out[y][x0] = INK
            out[y][x1] = SLEEVE if y > 5 else SKIN
        out[2][x1] = INK
        out[HEAD_ROWS + 1][x2] = SLEEVE                  # the arm meets the shoulder
    return _outline(out)


def lookup(down, side, up):
    out = _copy(down)
    for x in range(W):
        ys = [y for y in range(1, HEAD_ROWS) if down[y][x] == EYE]
        if not ys:
            continue
        top, bot = min(ys), max(ys)
        out[top - 1][x] = EYE                          # each eye column one row higher
        out[bot][x] = down[top - 1][x]                  # its old lowest pixel takes the colour above
    return out


def hurt(down, side, up):
    out = _copy(down)
    head = _shift([row[:] if i < HEAD_ROWS else [0] * W for i, row in enumerate(down)], dy=1, dx=-1)
    for y in range(HEAD_ROWS + 1):
        for x in range(W):
            if head[y][x]:
                out[y][x] = head[y][x]
            elif y < HEAD_ROWS:
                out[y][x] = 0
    for y in range(HEAD_ROWS + 1):                      # eyes squeezed shut: a dark dash
        for x in range(W):
            if out[y][x] == EYE:
                out[y][x] = SKIN_D if (y + 1 < H and out[y + 1][x] == EYE) else INK
    return _outline(out)


def bow(down, side, up):
    out = _copy(down)
    for y in range(HEAD_ROWS):                         # clear the head, then the crown 3 px lower
        out[y] = [0] * W
    for y in range(HEAD_ROWS):
        for x in range(W):
            if up[y][x] and y + 3 < H:
                out[y + 3][x] = up[y][x]
    return _outline(out)


def surprise(down, side, up):
    out = _shift(down, dy=-2)
    for y in range(HEAD_ROWS - 2, WAIST - 1):
        for x in ARM_X:
            out[y][x] = 0
    for y in (HEAD_ROWS, HEAD_ROWS + 1):                # arms flung out, palms open
        for x in ARM_X:
            out[y][x] = SLEEVE if x in (2, 3, 12, 13) else SKIN
    return _outline(out)


# sprite review r6 P2 (6th round: the lie pose was the standing frame squeezed and turned): people lie on their
# backs drawn by hand in profile, like WOLF_LIE: boots at the left, legs and coat along the floor, an arm at the
# side, the head at the right with the face turned up (nose, closed eye) and the hair spread on the floor behind.
HUMAN_LIE = [
    "..........oo....",
    ".........osoo...",
    "........osssso..",
    "........osssshoo",
    "...ooooosesshhho",
    "..occccoSSsshhHo",
    "oooccCcsoSshhHHo",
    "obppccCCCoohhHo.",
    "obpPPCCCCCCooo..",
    "ooooooooooo.....",
]


def lie(down, side, up):
    out = _blank()
    y0 = H - 2 - len(HUMAN_LIE)
    for i, row in enumerate(HUMAN_LIE):
        for x, ch in enumerate(row):
            if ch != '.':
                out[y0 + i][x] = fieldcast.SLOT[ch]
    for x in range(1, 14):                              # a ground shadow
        if not out[H - 2][x]:
            out[H - 2][x] = INK
    return out


BUILDERS = [kneel, sit, lie, armsup, lookup, hurt, bow, surprise]


# ---- wolf-folk (Osk): his head is half his height and his coat a long slab, so the front-view kneel and bow
# read as "a floating head on a lump" (cutscene review r6 P1-3). His kneel, bow and lie use the profile, where
# the snout, the coat's line and the legs all show.
def wolf_kneel(down, side, up):
    out = _blank()
    # head and coat KNEEL_DROP px lower, the coat tails on the ground row (cutscene review r25: 3 px lower read
    # as standing, 3/3)
    d = KNEEL_DROP
    for y in range(H - 1 - d):
        out[y + d] = side[y][:]
    boot, trouser = 11, 8
    for x in range(1, 6):                               # the front foot planted ahead of him
        out[22][x] = boot
    for (x, y) in ((4, 21), (5, 21), (5, 20), (6, 20)):  # the raised knee and shin
        out[y][x] = trouser
    for x in range(8, 12):                              # the back knee on the ground
        out[22][x] = boot if x > 9 else trouser
    return _outline(out)


def wolf_bow(down, side, up):
    out = _blank()
    for y in range(HEAD_ROWS, H):
        out[y] = side[y][:]
    for y in range(HEAD_ROWS):                          # the head bent forward and down over the chest
        for x in range(W):
            v = side[y][x]
            if v and 0 <= x - 2 < W and y + 3 < H:
                out[y + 3][x - 2] = v
    return _outline(out)


# Osk on his back, drawn by hand (the turned profile read as a box with a head): body along the floor to the left,
# boots at the far left, the wolf head at the right with the snout up and the ears laid back, a tail tip under him.
WOLF_LIE = [
    "..........oo....",
    ".........ogho...",
    ".........oghho..",
    "...ooooooghhhooo",
    "..occccccohehhho",
    "oooccCccchhhHHo.",
    "obpccccccohHhhho",
    "obpcCCCCCoHHHHo.",
    "ooocCCCCCCooHo..",
    "..oooHhhooo.oo..",
    "....ooooo.......",
]


def wolf_lie(down, side, up):
    out = _blank()
    y0 = H - 2 - len(WOLF_LIE)
    for i, row in enumerate(WOLF_LIE):
        for x, ch in enumerate(row):
            if ch != '.':
                out[y0 + i][x] = fieldcast.SLOT[ch]
    for x in range(2, 14):                              # a ground shadow
        if not out[H - 2][x]:
            out[H - 2][x] = INK
    return out


WOLF_SHEETS = ('osk',)
WOLF_BUILDERS = {'kneel': wolf_kneel, 'bow': wolf_bow, 'lie': wolf_lie}


def pose_frames(name, frames):
    """frames: the sheet's 9 shipped frames (down 0-2, up 3-5, left 6-8).
    Returns 8 Canvas frames, or [] if the sheet has no poses."""
    if name not in POSE_SHEETS and name not in NPC_POSE_SHEETS:
        return []
    down, up, side = frames[0].px, frames[3].px, frames[6].px
    builders = BUILDERS if name in POSE_SHEETS else [BUILDERS[i] for i in _npc_poses(name)]
    if name in WOLF_SHEETS:
        builders = [WOLF_BUILDERS.get(b.__name__, b) for b in builders]
    if name == 'hoarfrost':                       # seated in the keeper's chair, seen from behind (hoarfrost_field)
        import hoarfrost_field
        builders = [hoarfrost_field.sit if b.__name__ == 'sit' else hoarfrost_field.sit_turn if b.__name__ == 'lookup'
                    else b for b in builders]
    return [_canvas(b(down, side, up)) for b in builders]


KNEEL_FACING_SHEETS = ('mira', 'osk', 'pell', 'tamsin')


def kneel_dir_frames(name, frames):
    """The kneel's up and side frames (sprites.py KneelDirFrame), or [] if the sheet has no kneel or draws its
    own frames (the Hoarfrost). frames: the sheet's shipped frames (down 0-2, up 3-5, left 6-8)."""
    if name not in KNEEL_FACING_SHEETS:      # the sprite banks are full: the party only (the scripts kneel the
        return []                            # player 12 times, Pell and Tamsin once; NPC kneels stay down view)
    down, up, side = frames[0].px, frames[3].px, frames[6].px
    sidef = wolf_kneel if name in WOLF_SHEETS else kneel_side
    return [_canvas(kneel_up(down, side, up)), _canvas(sidef(down, side, up))]


def pose_table(sheet_names):
    """PoseFrame bytes: per sheet 8 entries, frame 9+i or $FF."""
    out = []
    for name in sheet_names:
        if name in POSE_SHEETS:
            out += [9 + i for i in range(len(POSES))]
        elif name in NPC_POSE_SHEETS:
            have = _npc_poses(name)
            out += [(9 + have.index(i)) if i in have else 0xFF for i in range(len(POSES))]
        else:
            out += [0xFF] * len(POSES)
    return out


def write_inc(path):
    with open(path, 'w') as f:
        f.write('; generated by tools/art/emotes.py\n')
        for i, p in enumerate(POSES):
            f.write(f'POSE_{p.upper()} = {i}\n')
        f.write(f'POSE_COUNT = {len(POSES)}\n')
