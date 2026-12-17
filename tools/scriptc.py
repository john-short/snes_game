#!/usr/bin/env python3
"""Event script compiler: assets/scripts/*.evt -> build/scripts/scripts.asm

Syntax: one command per line, '#' comments, 'script NAME' starts a script,
'label:' defines a jump target local to the script. See src/field/script.asm
for the opcode semantics. Strings are word-wrapped to the dialogue box.

Dialogue strings are stored compressed (compress() below): recursive pair
substitution (Re-Pair, a multi-level DTE). Byte values that never occur in
text ($80-$FF and the unused control codes $01-$09, $0B, $0D, $10-$1F) are
codes; `TextDict` (256 words, at the start of the first string bank) gives
each code's two symbols, which may be codes again. $00, $0C, $0E and $0F are
never part of a pair, so they always sit raw in the stream (the renderer peeks
for $0E after a page break). The renderer, field/script.asm TextGetc, expands
codes with a small stack. The dictionary is rebuilt from all strings on every
build. text_ops.json is measured from the uncompressed text.
"""

import glob
import json
import os
import re
import shlex
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'data'))

import gamedata  # noqa: E402

SPILL_BANKS = [0x89, 0xFF, 0xFB]   # free banks scripts and strings continue in after $BF. Since the maps are LZR-packed (Dec 15) scripts start at $B9 and end in $89; $FA, $F9, $FD, $EC, $E8 went back to the bank map ($87 holds a tileset; $FE is battle FX; $ED is portraits)

OPS = ['end', 'text', 'close', 'setflag', 'clrflag', 'if', 'ifnot', 'goto',
       'give', 'take', 'ifitem', 'gold', 'ifgold', 'takegold', 'warp', 'battle',
       'choice', 'music', 'sfx', 'wait', 'join', 'leave', 'heal', 'shop',
       'inn', 'save', 'copytile', 'move', 'face', 'show', 'hide', 'fadeout',
       'fadein', 'spawn', 'call', 'ret', 'shake', 'ifresult', 'setpos', 'ask',
       'ifparty', 'gameover', 'ending', 'learn', 'speed', 'recalc', 'flash', 'setleader',
       'flood', 'drain', 'slide', 'haul', 'follow', 'rise', 'ifwet', 'relight',
       'stage', 'revive', 'checkpoint']
OP = {n: i for i, n in enumerate(OPS)}
DIRS = {'down': 0, 'up': 1, 'left': 2, 'right': 3}
MEMBERS = {'mira': 0, 'osk': 1, 'pell': 2, 'tamsin': 3}
# Cutscene staging (field/stage.asm): each is `stage SUB args`, written by its own name
STAGE = {'party': 0, 'emote': 1, 'pose': 2, 'pan': 3, 'fadewhite': 4, 'whitein': 5,
         'lightbeam': 6, 'vista': 7, 'tint': 8, 'boxtop': 9, 'ring': 10, 'sky': 11, 'calm': 12,
         'glow': 13, 'swell': 14, 'letterbox': 15, 'aurora': 16, 'memory': 17, 'chart': 18,
         'walk': 19, 'walkwait': 20, 'autoface': 21, 'standoff': 22, 'nudge': 23, 'nudgex': 24}   # 13+: hwfx.asm
BEAM_DIRS = {'east': 0, 'south': 1, 'west': 2, 'north': 3}   # lightbeam X Y DIR: still, pointing that way
GLOWS = {'off': 0, 'warm': 1, 'cold': 2, 'die': 3}
CHARTS = {'out': 0, 'in': 1, 'towers': 2, 'chain': 3, 'dark': 4}
EMOTES = {'excl': 0, 'question': 1, 'dots': 2, 'sweat': 3, 'anger': 4, 'music': 5, 'heart': 6, 'zzz': 7}
POSES = {'kneel': 0, 'sit': 1, 'lie': 2, 'armsup': 3, 'lookup': 4, 'hurt': 5, 'bow': 6, 'surprise': 7,
         'none': 255}    # PoseFrame order (tools/art/emotes.py, build/gfx/poses.inc)
VISTAS = {'skerry': 0, 'gale': 1, 'mire': 2, 'lantern': 3, 'rime': 4, 'five': 5}
TINTS = {'off': 0, 'sepia': 1, 'night': 2, 'warm1': 3, 'warm2': 4, 'warm3': 5, 'warm4': 6}   # warm1-4: full add, BG only
# Dialogue box text area (variable-width font, tools/art/font.py)
LINE_PX = 206            # usable width in pixels
LINES_PER_PAGE = 3
SPEAKER = '\x0e'        # page starts with SPEAKER name SPEAKER_END: shown in gold above
SPEAKER_END = '\x0f'
_SPEAKER_RE = re.compile(r"^((?:[A-Z][A-Za-z']*)(?: [A-Z][A-Za-z']*)?)(?:\[([a-z]+)\])?: (.*)$", re.S)
# Dialogue portraits (tools/art/portraits.py -> build/gfx/faces.json, field/face.asm):
# a speaker with a face gets byte FACE_BASE + id after SPEAKER ($FF = no face),
# and the page's text wraps beside the 48 px face.
FACE_BASE = 0x80
FACE_NONE = 0xFF
FACE_LINE_PX = LINE_PX - 48          # text starts at canvas x 52 instead of 4 (face.asm FACE_TEXT_X0)
_FACES = None


def _faces():
    global _FACES
    if _FACES is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'gfx', 'faces.json')
        _FACES = json.load(open(p)) if os.path.exists(p) else {}
    return _FACES


def face_id(speaker, expr, where=''):
    """Face byte for a speaker header ('neutral' when no expression is named)."""
    f = _faces().get(speaker)
    if not f:
        if expr:
            raise ScriptError(f'{where}: {speaker} has no portrait for [{expr}]')
        return FACE_NONE
    e = expr or 'neutral'
    if e not in f:
        raise ScriptError(f'{where}: {speaker} has no [{e}] portrait (has {", ".join(sorted(f))})')
    return FACE_BASE + f[e]


class ScriptError(Exception):
    pass


def _font():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art'))
    import font
    return font


_SENT_RE = re.compile(r'(?<=[.!?\u2026])\s+|(?<=[.!?\u2026]["\')])\s+')
_SENT_END = ('.', '!', '?', '"', "'", ')', '\u2026', '-')


def _balanced(text, tw):
    """Wrap a box's text; when the last line would be a short stub, narrow the
    measure (keeping the line count) so the lines come out even."""
    ls = _lines(text, tw)
    if len(ls) < 2 or '\\n' in text or tw(ls[-1]) >= LINE_PX * 0.35:
        return ls
    best, width = ls, LINE_PX
    while width > LINE_PX // 2:
        width -= 4
        try:
            t = _lines(text, tw, width)
        except ScriptError:
            break
        if len(t) != len(ls):
            break
        best = t
    return best


def _lines(text, tw, width=None):
    """Greedy word wrap of one paragraph-structured text ('\\n' = new line)."""
    LINE_PX_ = width or LINE_PX
    lines = []
    for para in text.split('\\n'):
        cur = ''
        for w in para.split(' '):
            if not w:
                continue
            if tw(w) > LINE_PX_:
                raise ScriptError(f'word too long: {w}')
            if not cur:
                cur = w
            elif tw(cur + ' ' + w) <= LINE_PX_:
                cur += ' ' + w
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def _paginate(page, tw):
    """Split one manual page into boxes of LINES_PER_PAGE lines. Prefer breaks
    at sentence ends; a sentence too long for a box is split so that the
    continuation is never a stub of one or two words."""
    fits = lambda t: len(_lines(t, tw)) <= LINES_PER_PAGE
    if fits(page):
        return [page]
    if '\\n' in page:                      # hand-formatted: plain line chunks
        ls = _lines(page, tw)
        return ['\\n'.join(ls[i:i + LINES_PER_PAGE]) for i in range(0, len(ls), LINES_PER_PAGE)]
    boxes, cur = [], ''
    for sent in [x.strip() for x in _SENT_RE.split(page) if x.strip()]:
        cand = (cur + ' ' + sent).strip()
        if fits(cand):
            cur = cand
            continue
        if cur:
            boxes.append(cur)
        cur = sent
        while not fits(cur):                 # one sentence longer than a box
            words = cur.split(' ')
            n = len(words)
            while not fits(' '.join(words[:n])):
                n -= 1
            # don't strand a stub: move words over until the rest is a real line
            while n > 1 and tw(' '.join(words[n:])) < LINE_PX * 0.45 and len(_lines(' '.join(words[:n - 1]), tw)) >= 2:
                n -= 1
            boxes.append(' '.join(words[:n]))
            cur = ' '.join(words[n:])
    if cur:
        boxes.append(cur)
    return boxes


ORPHANS = []                                 # (box text) stubs found while compiling


def wrap(text):
    """Word-wrap dialogue to the box by pixel width. '\\n' forces a new line,
    '\\p' a new page. A page that starts with 'Name: ' gets the name as a
    speaker header (repeated on continuation pages). Long pages are split at
    sentence ends where possible."""
    global LINE_PX
    f = _font()
    tw = f.text_width
    out_pages = []
    full = LINE_PX
    try:
        for page in text.split('\\p'):
            speaker = None
            face = FACE_NONE
            m = _SPEAKER_RE.match(page)
            if m and len(m.group(1)) > 14:
                raise ScriptError(f'{text[:40]!r}: speaker name {m.group(1)!r} is {len(m.group(1))} characters; '
                                  'the nameplate holds 14 (it would show as narration)')
            if m:
                speaker, page = m.group(1), m.group(3)
                face = face_id(speaker, m.group(2), repr(text[:40]))
            LINE_PX = FACE_LINE_PX if face != FACE_NONE else full
            boxes = _paginate(page, tw)
            for i, box in enumerate(boxes):
                if i and not boxes[i - 1].rstrip().endswith(_SENT_END) and tw(box) < LINE_PX * 0.3:
                    ORPHANS.append(box)
                body = '\n'.join(_balanced(box, tw))
                out_pages.append((SPEAKER + chr(face) + speaker + SPEAKER_END if speaker else '') + body)
    finally:
        LINE_PX = full
    return '\x0c'.join(out_pages)


# Dialogue compression (see the module docstring and src/field/script.asm TextGetc)
RAW_ONLY = (0x00, 0x0C, 0x0E, 0x0F)            # never inside a pair: always raw in the stream
CODES = list(range(0x80, 0x100)) + [c for c in range(0x01, 0x20) if c not in (0x0A, 0x0C, 0x0E, 0x0F)]
MAX_DEPTH = 12                               # pair nesting; TextGetc's stack holds TEXT_DSTK (16) bytes


def compress(strings):
    """Re-Pair: repeatedly replace the most frequent adjacent symbol pair with a
    new code. Returns (rules {code: (a, b)}, [encoded bytes per string, no 0])."""
    seqs = []
    for x in strings:
        q = list(x.encode('latin-1'))
        for i in range(len(q) - 1):           # the face byte after SPEAKER: a token no pair may use
            if q[i] == 0x0E:
                q[i + 1] += 0x100
        seqs.append(q)
    for q in seqs:
        for c in q:
            if c in CODES:
                raise ScriptError(f'byte ${c:02X} in a string collides with a text code')
    rules, depth = {}, {}
    dep = lambda c: depth.get(c, 0)
    for code in CODES:
        cnt = {}
        for q in seqs:
            for i in range(len(q) - 1):
                a, b = q[i], q[i + 1]
                if a in RAW_ONLY or b in RAW_ONLY or a > 0xFF or b > 0xFF:
                    continue
                cnt[(a, b)] = cnt.get((a, b), 0) + 1
        best = None
        for pair, n in cnt.items():
            if max(dep(pair[0]), dep(pair[1])) >= MAX_DEPTH:
                continue
            if best is None or n > best[1] or (n == best[1] and pair < best[0]):
                best = (pair, n)
        if best is None or best[1] < 3:              # a rule costs 2 bytes
            break
        (a, b), _ = best
        rules[code] = (a, b)
        depth[code] = 1 + max(dep(a), dep(b))
        for k, q in enumerate(seqs):
            out, i, n = [], 0, len(q)
            while i < n:
                if i + 1 < n and q[i] == a and q[i + 1] == b:
                    out.append(code)
                    i += 2
                else:
                    out.append(q[i])
                    i += 1
            seqs[k] = out
    return rules, [bytes(c & 0xFF for c in q) for q in seqs]


def decompress(rules, data):
    """Mirror of TextGetc: expand an encoded string (for tests and checks)."""
    out, stack, i = [], [], 0
    while True:
        if stack:
            c = stack.pop()
        else:
            if i >= len(data) or data[i] == 0:
                break
            c = data[i]
            i += 1
            if c == 0x0E and i < len(data):   # speaker: the face byte follows raw
                out.append(c)
                out.append(data[i])
                i += 1
                continue
        while c in rules:
            a, b = rules[c]
            stack.append(b)
            assert len(stack) <= 16
            c = a
        out.append(c)
    return bytes(out).decode('latin-1')


def save_stamp(flags):
    """16-bit stamp of what a save file's numbers mean in this build: the event flag numbers and the
    map ids (build/maps/map_ids.inc). The file screen (menu_save.asm) writes it into each save and
    marks a file whose stamp differs as made by an older build. Never 0."""
    import zlib
    text = ';'.join(f'{n}={i}' for n, i in sorted(flags.items()))
    ids = os.path.join(ROOT, 'build', 'maps', 'map_ids.inc')
    if os.path.exists(ids):
        text += '|' + open(ids).read()
    return (zlib.crc32(text.encode()) & 0xFFFF) or 1


class Compiler:
    def __init__(self):
        self.flags = {}
        self.flag_set = set()
        self.flag_used = {}
        self.scripts = []        # (name, [items])  items: bytes or ('label', n) or ('ref', n) or ('str', idx)
        self.strings = []
        self.text_ops = []
        self.string_index = {}

    def flag(self, name, where, setting=False):
        if not re.match(r'^[A-Z][A-Z0-9_]*$', name):
            raise ScriptError(f'{where}: bad flag name {name}')
        if name not in self.flags:
            self.flags[name] = len(self.flags) + 1   # flag 0 reserved (= always)
        if setting:
            self.flag_set.add(name)
        self.flag_used.setdefault(name, where)
        return self.flags[name]

    def string(self, s):
        s = wrap(s)
        for k, ch in enumerate(s):
            if k and s[k - 1] == '\x0e':
                continue                      # the face byte
            if ch not in '\n\x0c\x0e\x0f' and not (32 <= ord(ch) < 127):
                raise ScriptError(f'bad character {ch!r} in string')
        if s not in self.string_index:
            self.string_index[s] = len(self.strings)
            self.strings.append(s)
        return self.string_index[s]

    def actor(self, tok, where):
        if tok == 'player':
            return 0
        if tok == 'self':
            return 0xFE
        if tok == 'follower':                # the party's follower (field/sight.asm)
            return 0xFD
        if tok in ('osk', 'pell', 'tamsin'):     # the member's `cast` sprite (resolved at run time)
            return 0xE0 + MEMBERS[tok]
        try:
            v = int(tok)
        except ValueError:
            raise ScriptError(f'{where}: bad actor {tok}')
        if not 0 <= v <= 15:
            raise ScriptError(f'{where}: actor out of range')
        return v

    def compile_file(self, path):
        cur = None
        for ln, raw in enumerate(open(path), 1):
            where = f'{os.path.basename(path)}:{ln}'
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            try:
                toks = shlex.split(line, posix=True)
            except ValueError as e:
                raise ScriptError(f'{where}: {e}')
            if toks[0] == 'script':
                cur = (toks[1], [])
                self.scripts.append(cur)
                self._cast = []                         # `cast` names live within one script
                continue
            if cur is None:
                raise ScriptError(f'{where}: command outside script')
            out = cur[1]
            if len(toks) == 1 and toks[0].endswith(':'):
                out.append(('label', toks[0][:-1]))
                continue
            self.command(toks, out, where)

    def target(self, toks, i, where):
        if len(toks) <= i + 1 or toks[i] != '->':
            raise ScriptError(f'{where}: expected -> label')
        return ('ref', toks[i + 1])

    def steps(self, toks, where):
        """`move`/`walk` steps: up2, face_left, aside_up ... as bytes."""
        out = []
        for d in toks:
            if d.startswith('face_'):
                out.append(0x10 + DIRS[d[5:]])
            elif d.startswith('aside_'):          # that way, or the opposite if blocked
                out.append(0x20 + DIRS[d[6:]])
            else:
                n = 1
                m = re.match(r'^(\w+?)(\d+)?$', d)
                if m and m.group(2):
                    d, n = m.group(1), int(m.group(2))
                out += [DIRS[d]] * n
        return out

    def stage(self, t, out, where):
        c, a = t[0], t[1:]
        out.append(bytes([OP['stage'], STAGE[c]]))

        def b(v):
            if not 0 <= v <= 255:
                raise ScriptError(f'{where}: {c}: value {v} out of range')
            out.append(bytes([v]))
        try:
            if c == 'party':                       # party MEMBER SLOT X Y DIR | party MEMBER SLOT here DIR
                b(MEMBERS[a[0]]); b(int(a[1]))
                if a[2] == 'here':
                    b(255); b(0); b(DIRS[a[3]])
                elif a[2] == 'rel':                # party M SLOT rel DX DY DIR: offset from the player (-8..7)
                    dx, dy = int(a[3]), int(a[4])
                    if not (-8 <= dx <= 7 and -8 <= dy <= 7):
                        raise ScriptError(f'{where}: party rel: offsets are -8..7')
                    b(254); b((dx + 8) | (dy + 8) << 4); b(DIRS[a[5]])
                elif a[2] == 'near':               # the first free cell around the player; DIR or 'player'
                    b(253); b(0); b(4 if len(a) < 4 or a[3] == 'player' else DIRS[a[3]])
                else:
                    b(int(a[2])); b(int(a[3])); b(DIRS[a[4]])
            elif c == 'emote':                     # emote ACTOR KIND [FRAMES]
                b(self.actor(a[0], where)); b(EMOTES[a[1]]); b(int(a[2]) if len(a) > 2 else 60)
            elif c == 'pose':                      # pose ACTOR KIND
                b(self.actor(a[0], where)); b(POSES[a[1]])
            elif c == 'pan':                       # pan X Y [SPEED] | pan player [SPEED]
                if a[0] == 'player':
                    b(255); b(0); b(int(a[1]) if len(a) > 1 else 2)
                else:
                    b(int(a[0])); b(int(a[1])); b(int(a[2]) if len(a) > 2 else 2)
            elif c in ('fadewhite', 'whitein'):    # FRAMES
                b(int(a[0]) if a else 24)
            elif c == 'lightbeam':                 # lightbeam X Y [SPEED] | lightbeam off
                if a[0] == 'off':
                    b(255); b(0); b(0)
                elif a[0] == 'above':                # lightbeam above ROWS [SPEED]: down onto the player
                    b(254); b(int(a[1])); b(int(a[2]) if len(a) > 2 else 0)
                elif len(a) > 2 and a[2] in BEAM_DIRS:  # lightbeam X Y north: a still beam (speed 240-243)
                    b(int(a[0])); b(int(a[1])); b(240 + BEAM_DIRS[a[2]])
                else:
                    b(int(a[0])); b(int(a[1])); b(int(a[2]) if len(a) > 2 else 160)   # 256ths of a turn a frame / 256
            elif c == 'vista':
                b(VISTAS[a[0]])
            elif c == 'tint':
                b(TINTS[a[0]])
            elif c == 'ring':                      # ring X Y [AMP]: a bell's shock ring
                b(int(a[0])); b(int(a[1])); b(int(a[2]) if len(a) > 2 else 6)
            elif c == 'sky':                       # sky N [steady|fade|flicker] | sky off: the Net through a glass
                if a[0] == 'off':
                    b(0); b(0)
                else:
                    b(int(a[0])); b({'steady': 0, 'fade': 1, 'flicker': 2}[a[1] if len(a) > 1 else 'steady'])
            elif c == 'boxtop':                    # boxtop on|off|auto (auto: top when Mira is low on screen)
                b({'on': 1, 'off': 2, 'auto': 0}[a[0]])
            elif c in ('nudge', 'nudgex'):         # nudge ACTOR DY / nudgex ACTOR DX: the sprite moved px, tile kept
                b(self.actor(a[0], where)); b(int(a[1]) & 0xFF)
            elif c == 'autoface':                  # autoface on|off: listeners turn to each new speaker (default on)
                b({'on': 0, 'off': 1}[a[0]])
            elif c == 'glow':                      # glow X Y R KIND (X, Y map px / 4) | glow off | glow die
                if a[0] in ('off', 'die'):
                    b(0); b(0); b(0); b(GLOWS[a[0]])
                else:
                    b(int(a[0])); b(int(a[1])); b(int(a[2])); b(GLOWS[a[3]])
            elif c == 'swell':                     # swell ROW AMP (ROW map px / 4) | swell off
                if a[0] == 'off':
                    b(0); b(0)
                else:
                    b(int(a[0])); b(int(a[1]))
            elif c == 'letterbox':                 # letterbox H | letterbox off
                b(0 if a[0] == 'off' else int(a[0]))
            elif c in ('aurora', 'memory'):        # on|off (memory void: the map hidden, hwfx.asm)
                b({'on': 1, 'off': 0, 'void': 2}[a[0]])
            elif c == 'chart':                     # chart in|towers|chain|dark|out
                b(CHARTS[a[0]])
            elif c == 'walk':                      # walk ACTOR steps...: like move, but the script goes on
                b(self.actor(a[0], where))
                steps = self.steps(a[1:], where)
                if len(steps) > 11:
                    raise ScriptError(f'{where}: walk: at most 11 steps (stage.asm WK_SZ), got {len(steps)}')
                for v in steps:
                    b(v)
                b(0xFF)
            elif c in ('walkwait', 'standoff'):    # no arguments (standoff: step aside from a speaker straight above/below)
                pass
        except (IndexError, KeyError, ValueError) as e:
            raise ScriptError(f'{where}: bad arguments for {c}: {e}')

    def command(self, t, out, where):
        c = t[0]
        if c == 'cast':          # cast MEMBER... [@SLOT]: party members beside the player, facing her
            names = [x for x in t[1:] if not x.startswith('@')]
            base = [int(x[1:]) for x in t[1:] if x.startswith('@')]
            if not names or any(m not in ('osk', 'pell', 'tamsin') for m in names):
                raise ScriptError(f'{where}: cast: members are osk, pell, tamsin')
            for i, m in enumerate(names):          # slot 0 = the highest idle slot, found at run time
                self.stage(['party', m, str(base[0] + i if base else 0), 'near', 'player'], out, where)
                if m not in self._cast:
                    self._cast.append(m)
            return
        if c == 'uncast':        # hide every member the script has cast
            for m in self._cast:
                self.command(['hide', m], out, where)
            self._cast = []
            return
        if c in STAGE:
            return self.stage(t, out, where)
        if c not in OP:
            raise ScriptError(f'{where}: unknown command {c}')
        if c == 'call':          # resolved in expand(): local label, or another script inlined
            out.append(('call', t[1], where))
            return
        if c == 'ret':
            out.append(('ret',))
            return
        out.append(bytes([OP[c]]))
        a = t[1:]

        def b(v):
            out.append(bytes([v & 0xFF]))

        def w(v):
            out.append(bytes([v & 0xFF, (v >> 8) & 0xFF]))

        def sym16(name):
            out.append(('sym16', name))

        def sym8(name):
            out.append(('sym8', name))
        try:
            if c in ('end', 'close', 'heal', 'save', 'fadeout', 'fadein', 'ret', 'gameover',
                     'ending', 'recalc', 'flash', 'setleader', 'follow', 'relight', 'revive', 'checkpoint'):
                pass
            elif c in ('text', 'ask'):
                out.append(('str', self.string(a[0])))
            elif c in ('setflag', 'clrflag'):
                w(self.flag(a[0], where, setting=(c == 'setflag')))
            elif c in ('if', 'ifnot'):
                w(self.flag(a[0], where))
                out.append(self.target(a, 1, where))
            elif c == 'goto' or c == 'call':
                out.append(('ref', a[0]))
            elif c in ('give', 'take'):
                b(gamedata.item_id(a[0]))
                b(int(a[1]) if len(a) > 1 else 1)
            elif c == 'ifitem':
                b(gamedata.item_id(a[0]))
                out.append(self.target(a, 1, where))
            elif c in ('gold', 'takegold'):
                w(int(a[0]))
            elif c == 'ifgold':
                w(int(a[0]))
                out.append(self.target(a, 1, where))
            elif c == 'warp':
                sym16('MAP_' + a[0].upper())
                b(int(a[1])); b(int(a[2])); b(DIRS[a[3]])
            elif c == 'battle':
                # 'battle <formation> [canlose]': losing a battle is a game over
                # unless canlose is given (the script then checks ifresult lose)
                w(gamedata.formation_id(a[0]) | (0x8000 if 'canlose' in a[1:] else 0))
            elif c == 'ifresult':
                b({'win': 0, 'lose': 1, 'fled': 2}.get(a[0], None) if not a[0].isdigit() else int(a[0]))
                out.append(self.target(a, 1, where))
            elif c == 'choice':
                out.append(self.target(a, 0, where))
            elif c == 'music':                       # music SONG | none | fade (1.3 s fade out)
                if a[0] == 'fade':
                    b(255)
                else:
                    sym8('SONG_' + a[0].upper())
            elif c == 'sfx':
                sym8('SFX_' + a[0].upper())
            elif c in ('wait', 'shake'):
                b(int(a[0]))
            elif c == 'flood':                       # flood ROW | flood off
                b(255 if a[0] == 'off' else int(a[0]))
            elif c == 'rise':                        # rise ROW FRAMES_PER_PX (background)
                b(int(a[0]))
                b(int(a[1]))
            elif c == 'ifwet':                       # ifwet ROW -> label
                b(int(a[0]))
                out.append(self.target(a, 1, where))
            elif c == 'drain':                       # drain ROW [px per frame]
                b(int(a[0]))
                b(int(a[1]) if len(a) > 1 else 1)
            elif c == 'slide':                       # slide X0 X1 Y0 Y1 DIST SPEED
                for v in a[:4]:
                    b(int(v))
                w(int(a[4])); b(int(a[5]))
            elif c == 'haul':                        # haul GAIN KICK: hold A to fill a bar
                b(int(a[0])); b(int(a[1]))
            elif c in ('join', 'leave'):
                b(MEMBERS[a[0]])
            elif c == 'shop':
                b(gamedata.shop_id(a[0]))
            elif c == 'inn':
                w(int(a[0]))
            elif c == 'copytile':
                for v in a[:4]:
                    b(int(v))
            elif c == 'move':
                b(self.actor(a[0], where))
                for v in self.steps(a[1:], where):
                    b(v)
                b(0xFF)
            elif c == 'face':
                b(self.actor(a[0], where)); b(DIRS[a[1]])
            elif c in ('show', 'hide'):
                b(self.actor(a[0], where))
            elif c == 'spawn':
                b(int(a[0])); sym8('SPR_' + a[1].upper()); b(int(a[2])); b(int(a[3])); b(DIRS[a[4]])
            elif c == 'setpos':
                b(self.actor(a[0], where)); b(int(a[1])); b(int(a[2]))
            elif c == 'ifparty':
                b(MEMBERS[a[0]])
                out.append(self.target(a, 1, where))
            elif c == 'learn':
                b(MEMBERS[a[0]]); b(gamedata.art_id(a[1]))
            elif c == 'speed':
                b(self.actor(a[0], where)); b(int(a[1]))
        except (IndexError, KeyError, ValueError) as e:
            raise ScriptError(f'{where}: bad arguments for {c}: {e}')

    def expand(self):
        """Resolve `call X`. A label in the same script stays a real call; the name of another
        script is inlined (its labels renamed, its `ret` jumps past the inlined block)."""
        byname = {n: it for n, it in self.scripts}
        counter = [0]

        def exp(name, items, depth):
            if depth > 8:
                raise ScriptError(f'script {name}: call nesting too deep (recursive?)')
            labels = {it[1] for it in items if isinstance(it, tuple) and it[0] == 'label'}
            out = []
            for it in items:
                if isinstance(it, tuple) and it[0] == 'call':
                    tgt = it[1]
                    if tgt in labels:
                        out += [('lcall',), ('ref', tgt)]
                    elif tgt in byname:
                        counter[0] += 1
                        pre = f'_i{counter[0]}_'
                        sub = exp(tgt, byname[tgt], depth + 1)
                        sl = {x[1] for x in sub if isinstance(x, tuple) and x[0] == 'label'}
                        if ('lcall',) in sub:
                            raise ScriptError(f'{it[2]}: inlined script {tgt} uses local call')
                        end = pre + 'end'
                        for x in sub:
                            if isinstance(x, tuple) and x[0] in ('label', 'ref') and x[1] in sl:
                                out.append((x[0], pre + x[1]))
                            elif isinstance(x, tuple) and x[0] == 'ret':
                                out += [bytes([OP['goto']]), ('ref', end)]
                            else:
                                out.append(x)
                        out.append(('label', end))
                    else:
                        raise ScriptError(f'{it[2]}: call to unknown label or script {tgt}')
                elif isinstance(it, tuple) and it[0] == 'ret' and depth == 0:
                    out.append(bytes([OP['ret']]))
                else:
                    out.append(it)
            return out
        # inner expansions keep ('ret',) so the caller can rewrite them; mark local calls kept
        res = []
        for n, items in self.scripts:
            res.append((n, [bytes([OP['call']]) if x == ('lcall',) else x for x in exp(n, items, 0)]))
        self.scripts = res

    def size(self, items):
        n = 0
        for it in items:
            if isinstance(it, bytes):
                n += len(it)
            elif it[0] in ('ref', 'sym16'):
                n += 2
            elif it[0] == 'str':
                n += 3
            elif it[0] == 'sym8':
                n += 1
        return n

    def emit(self, path):
        self.expand()

        def nxt(b):
            # after $BF, scripts and strings spill into the free banks SPILL_BANKS (docs/ARCHITECTURE.md)
            if b == 0xBF:
                return SPILL_BANKS[0]
            if b in SPILL_BANKS:
                i = SPILL_BANKS.index(b)
                if i + 1 >= len(SPILL_BANKS):
                    raise ScriptError(f'scripts and strings run past ${b:02X} (the last spill bank)')
                return SPILL_BANKS[i + 1]
            return b + 1
        lines = ['; generated by tools/scriptc.py']
        for name, idx in self.flags.items():
            lines.append(f'F_{name} = {idx}')
        lines.append(f'SAVE_STAMP = ${save_stamp(self.flags):04X}')
        for i, (name, _) in enumerate(self.scripts):
            lines.append(f"SCR_{name} = {i + 1}")
        # scripts start in the bank after the maps (mapc writes build/maps/last_bank) and must end by $BF
        lb = os.path.join(ROOT, 'build', 'maps', 'last_bank')
        bank = int(open(lb).read()) + 1 if os.path.exists(lb) else 0xB8
        if bank > 0xBF:                       # the maps filled $B0-$BF: start in the first spill bank
            bank = SPILL_BANKS[0]
        lines.append(f'.org ${bank:02X}8000')
        lines.append('ScriptTable:')
        lines.append(' .dl 0                ; id 0 = no script')
        for name, _ in self.scripts:
            lines.append(f' .dl Scr_{name}')
        used = 3 * len(self.scripts) + 3
        for name, items in self.scripts:
            sz = self.size(items) + 1
            if used + sz > 0x8000:
                bank = nxt(bank)
                used = 0
                lines.append(f'.org ${bank:02X}8000')
            used += sz
            labels = {it[1] for it in items if isinstance(it, tuple) and it[0] == 'label'}
            lines.append(f'Scr_{name}:')
            for it in items:
                if isinstance(it, bytes):
                    lines.append(' .db ' + ', '.join(str(x) for x in it))
                elif it[0] == 'label':
                    lines.append(f'ScrL_{name}_{it[1]}:')
                elif it[0] == 'ref':
                    if it[1] not in labels:
                        raise ScriptError(f'script {name}: undefined label {it[1]}')
                    lines.append(f' .dw ScrL_{name}_{it[1]}')
                elif it[0] == 'str':
                    lines.append(f' .dl Str_{it[1]}')
                    # the address scr_ptr holds once this text op has fetched its string:
                    # playkit's reading-time measure counts the box when the script gets here
                    lines.append(f'ScrT_{len(self.text_ops)}:')
                    self.text_ops.append(it[1])
                elif it[0] == 'sym16':
                    lines.append(f' .dw {it[1]}')
                elif it[0] == 'sym8':
                    lines.append(f' .db {it[1]}')
            lines.append(' .db 0')
        # strings, compressed; the pair dictionary comes first in the first string bank
        bank = nxt(bank)
        lines.append(f'.org ${bank:02X}8000')
        rules, enc = compress(self.strings)
        for s, e in zip(self.strings, enc):
            if decompress(rules, e) != s:
                raise ScriptError(f'text compression round trip failed: {s!r}')
        lines.append(f'TEXT_DICT_RULES = {len(rules)}')
        lines.append('TextDict:                ; per byte value: two symbols (0 = a literal byte)')
        for k in range(0, 256, 8):
            lines.append(' .db ' + ', '.join(f'{rules[c][0]}, {rules[c][1]}' if c in rules else '0, 0'
                                            for c in range(k, k + 8)))
        used = 512
        self.text_stats = (sum(len(s) + 1 for s in self.strings), sum(len(e) + 1 for e in enc) + 512)
        for i, e in enumerate(enc):
            data = e + b'\x00'
            if used + len(data) > 0x8000:
                bank = nxt(bank)
                used = 0
                lines.append(f'.org ${bank:02X}8000')
            used += len(data)
            lines.append(f'Str_{i}:')
            for k in range(0, len(data), 40):
                lines.append(' .db ' + ', '.join(str(x) for x in data[k:k + 40]))
        open(path, 'w').write('\n'.join(lines) + '\n')
        # reading-time data (tools/emu/playkit.Reading): per text op, its words and boxes
        import json as _json
        info = {}
        for k, si in enumerate(self.text_ops):
            st = self.strings[si]
            body = re.sub('\x0e[^\x0f]*\x0f', '', st)
            info[f'ScrT_{k}'] = [len(body.split()), st.count('\x0c') + 1]
        _json.dump(info, open(os.path.join(os.path.dirname(path), 'text_ops.json'), 'w'))
        for name, where in self.flag_used.items():
            if name not in self.flag_set and not name.startswith('X_'):
                print(f'warning: flag {name} is tested but never set ({where})', file=sys.stderr)
        return bank


def main():
    c = Compiler()
    for p in (sorted(glob.glob(os.path.join(ROOT, 'assets', 'scripts', '*.evt'))) +
              sorted(glob.glob(os.path.join(ROOT, 'build', 'scripts', 'gen_*.evt')))):
        c.compile_file(p)
    out = os.path.join(ROOT, 'build', 'scripts')
    os.makedirs(out, exist_ok=True)
    last = c.emit(os.path.join(out, 'scripts.asm'))
    if ORPHANS:
        raise ScriptError('dialogue boxes holding a stranded sentence fragment (reword or add \\p):\n  '
                          + '\n  '.join(repr(o) for o in ORPHANS))
    raw, packed = c.text_stats
    print(f'scripts: {len(c.scripts)} scripts, {len(c.strings)} strings, {len(c.flags)} flags '
          f'(banks up to ${last:02X}); text {raw} -> {packed} bytes compressed ({raw - packed} saved)')


if __name__ == '__main__':
    try:
        main()
    except ScriptError as e:
        print(f'error: {e}', file=sys.stderr)
        sys.exit(1)
