#!/usr/bin/env python3
"""MML music compiler for the LANTERN SEA sound driver.

Song file syntax
  ; comment
  #title Name            #tempo 120 (bpm)        #echo delay feedback volume
  #def NAME text         (text macro, used as {NAME})
  #ch N                  start channel N (1-8)
Channel commands
  c d e f g a b [+|#|-][len][.]   note        r[len]  rest     ^[len]  tie
  o4 > <  octave       l8 default length       q7 gate (1-8)
  @name   instrument   v100 volume (0-127)     p10 pan (0 left .. 20 right)
  t120    tempo        k-2 transpose            y4 detune
  V40,7,30 vibrato depth,rate[,delay]  (rate and delay in 5 ms ticks:
          rate 7 = 5.5 Hz; depth 48 = about +-20 cents)   V0 off
  E1/E0   echo on/off  w80,96 slide volume to 80 over 96 ticks (may sit
          between a note and its ^ tie: c1 w20,192 ^1 swells a held note)
  s20,-12 every following note glides -12 semitones over 20 x 5 ms (s0 off)
  n12     following notes use the noise generator at clock 12 (n99 off)
  [ ... ]3  loop        L  song loop point
Song directives
  #echo delay feedback volL [volR [fir]]   delay 0-6 (x 16 ms), fir preset
          0 flat, 1 soft, 2 hall, 3 deep (driver FirTable). volR defaults to volL.
  #slot battle    compile for song slot B (battle, boss, victory, game over),
          so the field song in slot A survives the battle and resumes after it.
  #dyn 192 0:1 8:0.5,192 14:1.2  song-wide dynamics (audio review r3 M5): at
          loop bar 8 every channel slides to 0.5 x its volume over 192 ticks
          (ramp default 96, at most 255). The first number is the bar length
          in ticks (192 = 4/4, 144 = 6/8). Later v and w values are scaled by
          the scale in force. Loops in the looping part are unrolled, so
          watch the slot size. Bar 0 is the loop point (1.0 if not given).
  #gain -2.5      song-wide gain in dB (game-wide loudness pass): every v and w
          value, #dyn included, is multiplied by it. A value that would go
          over 127 is an error. Set it from `song_report.py --loud`.
  #mute 3 4 5     channels that start muted: they keep time but don't key on until
          the game lifts the mute (driver cmd $08, SpcMute): the Sing verses.
  #sfxvoices 7 8  channels sound effects may borrow (default: two unused
          channels, else 7 and 8). Never list a lead or a melody channel.
Lengths: 1 2 4 8 16 32 (whole = 192 ticks), 3/6/12/24 triplets, dots allowed.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

WHOLE = 192
NOTE_BASE = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}


# Multi-sampled instruments (compile-time key zones): a song names the instrument
# (@flute) and each note plays the zone recorded nearest to it, so no note is
# stretched far from a real recording (audio r3 M2; the flute was one A4 note
# across three octaves). Entries: (zone instrument, highest note it plays, in
# MML note numbers o*12+n before k); the last zone takes everything above. An
# instrument switch is emitted only when the zone changes, and again after
# loop marks (the state there depends on the pass). Zones missing from the
# bank are skipped.
ZONES = {
    'flute': [('flute_lo', 63), ('flute', 72), ('flute_hi', None)],   # C5 | A5 | E6 recordings
    'strings': [('strings_lo', 46), ('strings', 66), ('strings_hi', None)],   # D3 cello to A#3 | F#4 strings | dark violin from G5
    'cello': [('cello', 49), ('cello_hi', 67), ('cello_top', None)],   # D3 cello to C#4 | A4 violin | dark violin from G#5
    'fiddle': [('fiddle', 67), ('fiddle_hi', None)],      # the A4 violin to G5 | the same, low-passed, from G#5
}


# Highest note (o*12+n, with k) each bright recording may play: above it over 25 %
# of the note's energy is over 4 kHz and the centroid 6-9 kHz (Ch7/8 music review
# P1: the violin at o5g 16 %, o5g+ 39 %, o6c up ~46 %). Measured in the emulator.
ZONE_HYST = 2
TOP = {'choir': 67, 'fiddle': 67, 'strings': 66, 'cello_hi': 67}   # checked on the zone a note resolves to
NAMES12 = ['c', 'c+', 'd', 'd+', 'e', 'f', 'f+', 'g', 'g+', 'a', 'a+', 'b']


class MMLError(Exception):
    pass


def tempo_byte(bpm):
    v = round(bpm * 48 / 60 / 200 * 256)
    if not 1 <= v <= 255:
        raise MMLError(f'tempo {bpm} out of range')
    return v


class Track:
    """Compiles one channel's MML into a list of byte values and label refs."""

    def __init__(self, text, inst_names, name='?'):
        self.text = text
        self.inst = {n: i for i, n in enumerate(inst_names)}
        self.name = name
        self.out = []          # ints or ('ref', label)
        self.labels = {}
        self.pos = 0
        self.octave = 4
        self.deflen = WHOLE // 8
        self.cur_dur = None
        self.loop_stack = []
        self.loop_point = None
        self.time = 0          # ticks played (loops expanded)
        self.time_at_loop = 0
        self.dyn = []          # [(loop tick, scale, ramp)] from #dyn
        self.dyn_i = 0
        self.spans = []        # loops: (text start, text end, tick start, tick end)
        self.scale = 1.0
        self.gain = 1.0        # song-wide gain from #gain (loudness pass)
        self.vol = None        # last v (unscaled)
        self.natives = None    # instrument index -> native note, for the pitch-range check
        self.cur_inst = None
        self.hw_inst = None    # instrument the driver last got (a zone of cur_inst)
        self.transp = 0
        self.used = []         # (instrument, semitones over its native note) per note, with natives

    def zone_for(self, note):
        """The zone instrument index for a note of the current instrument, or None."""
        name = getattr(self, 'cur_name', None)
        if name not in ZONES:
            return None
        n = note + self.transp
        zones = [(self.inst[z], top) for z, top in ZONES[name] if z in self.inst]
        if not zones:
            return self.inst.get(name)
        # 2 semitones of hysteresis, coming down only: a line that dips just under a
        # boundary stays in the upper zone, so the timbre doesn't flip every note. Going
        # up a line always changes zone (review ch7m2-ending P1-3: up-hysteresis left
        # the violin's G#5-A5 on the bright recording, 37 % over 4 kHz).
        for j, (zi, top) in enumerate(zones):
            if zi == self.hw_inst:
                lo = zones[j - 1][1] if j else None
                if (top is None or n <= top) and (lo is None or n > lo - ZONE_HYST):
                    return zi
        for zi, top in zones:
            if top is None or n <= top:
                return zi
        return zones[-1][0]

    def level(self, v):
        """v scaled by #dyn and #gain. Over 127 is an error rather than a
        silent clamp, so a #gain that would flatten the loud notes fails."""
        x = round(v * self.scale * self.gain)
        if x > 127:
            self.err(f'v{v} x dyn {self.scale:g} x gain {self.gain:.3f} = {x} > 127 (lower the #gain or the v)')
        return x

    def err(self, msg):
        line = self.text.count('\n', 0, self.pos) + 1
        raise MMLError(f'{self.name} line {line}: {msg}')

    def peek(self):
        return self.text[self.pos] if self.pos < len(self.text) else ''

    def number(self, signed=False, required=True):
        m = re.compile(r'-?\d+' if signed else r'\d+').match(self.text, self.pos)
        if not m:
            if required:
                self.err('number expected')
            return None
        self.pos = m.end()
        return int(m.group())

    def length(self):
        n = self.number(required=False)
        if n is None:
            ticks = self.deflen
        else:
            if WHOLE % n:
                self.err(f'bad length {n}')
            ticks = WHOLE // n
        add = ticks
        while self.peek() == '.':
            self.pos += 1
            add //= 2
            ticks += add
        return ticks

    def next_is_tie(self):
        i = self.pos
        while i < len(self.text):
            if self.text[i].isspace() or self.text[i] == '|':
                i += 1
                continue
            m = re.compile(r'w\d+,\d+').match(self.text, i)   # a slide inside a held note
            if not m:
                break
            i = m.end()
        return i < len(self.text) and self.text[i] in '^&'

    def emit_timed(self, code, ticks, tie_code=0xE1):
        """Emit a note, rest or tie of `ticks`, split into segments of at most
        127 ticks joined by ties. A note that goes on past one segment (a long
        note, or one followed by '^') is held: $F3 before it stops the driver
        gating each segment, $F4 before its last segment gates that one
        (GOTCHAS: without this a whole note at a slow tempo cut out early)."""
        if self.loop_point is not None:
            rel = self.time - self.time_at_loop
            while self.dyn_i < len(self.dyn) and self.dyn[self.dyn_i][0] <= rel:
                _, self.scale, ramp = self.dyn[self.dyn_i]
                self.dyn_i += 1
                if self.vol is not None:
                    self.out += [0xF5, max(1, self.level(self.vol)), ramp]
        self.time += ticks
        segs = []
        while ticks > 0:
            segs.append(min(ticks, 127))
            ticks -= segs[-1]
        is_note = 0x80 <= code < 0xE0
        tied_on = (is_note or code == 0xE1) and self.next_is_tie()
        for i, d in enumerate(segs):
            last = i == len(segs) - 1 and not tied_on
            if is_note and i == 0 and not last:
                self.out.append(0xF3)
                self.holding = True
            if getattr(self, 'holding', False) and last and (i > 0 or code == 0xE1):
                self.out.append(0xF4)
                self.holding = False
            if d != self.cur_dur:
                self.out.append(d)
                self.cur_dur = d
            self.out.append(code if i == 0 else tie_code)

    def compile(self):
        t = self.text
        while self.pos < len(t):
            c = t[self.pos]
            if c.isspace() or c == '|':
                self.pos += 1
                continue
            if c == ';':
                while self.pos < len(t) and t[self.pos] != '\n':
                    self.pos += 1
                continue
            self.pos += 1
            lc = c.lower() if c not in 'EVL' else c
            if lc in NOTE_BASE:
                n = NOTE_BASE[lc]
                while self.peek() in ('+', '#', '-'):
                    n += -1 if self.peek() == '-' else 1
                    self.pos += 1
                note = self.octave * 12 + n
                if not 0 <= note < 96:
                    self.err('note out of range')
                z = self.zone_for(note)
                # the recording this note really plays (its zone), against its top
                played = next((k for k, v in self.inst.items() if v == z), None) if z is not None else getattr(self, 'cur_name', None)
                top = TOP.get(played)
                if top is not None and self.natives and note + self.transp > top:   # not the dev songs
                    self.err(f'@{self.cur_name} ({played}) above o{top // 12} {NAMES12[top % 12]} (here o{(note + self.transp) // 12} '
                             f'{NAMES12[(note + self.transp) % 12]}, k included) is shrill: over 25 % of its energy above 4 kHz '
                             f'(mml.TOP); take the line down an octave or give it to the flute')
                slur = getattr(self, 'slur', False)
                self.slur = False
                if z is not None and z != self.hw_inst:
                    self.out += [0xE2, z]
                    self.hw_inst = z
                    slur = False             # a new recording must key on
                if slur:
                    self.out.append(0xF8)    # pitch only: no key-on, no click
                    self.holding = False
                if self.natives and self.cur_inst is not None:
                    idx = note + 72 - self.natives[z if z is not None else self.cur_inst] + self.transp
                    self.used.append((z if z is not None else self.cur_inst, idx - 72))
                    if idx > 96:
                        self.err(f'note o{note // 12} {["c","c+","d","d+","e","f","f+","g","g+","a","a+","b"][note % 12]} is {idx - 72} semitones over the sample\'s pitch: the DSP '
                                 'pitch register stops at +24 (PitchTable clamps, so the note plays flat); move it down')
                self.emit_timed(0x80 + note, self.length())
            elif c == '&':
                self.slur = True             # slur: the next note glides on from this one
            elif lc == 'r':
                self.emit_timed(0xE0, self.length(), 0xE0)
            elif lc == '^':
                self.emit_timed(0xE1, self.length())
            elif lc == 'o':
                self.octave = self.number()
            elif c == '>':
                self.octave += 1
            elif c == '<':
                self.octave -= 1
            elif lc == 'l':
                self.deflen = self.length()
            elif lc == 'q':
                self.out += [0xEE, self.number()]
            elif c == '@':
                m = re.compile(r'[A-Za-z_]\w*|\d+').match(t, self.pos)
                if not m:
                    self.err('instrument name expected')
                self.pos = m.end()
                name = m.group()
                idx = int(name) if name.isdigit() else self.inst.get(name)
                if idx is None:
                    self.err(f'unknown instrument {name}')
                self.cur_inst = idx
                self.cur_name = name
                if name not in ZONES:
                    self.out += [0xE2, idx]
                    self.hw_inst = idx
                else:
                    self.hw_inst = None        # the first note picks its zone
            elif lc == 'v':
                self.vol = min(127, self.number())
                self.out += [0xE3, max(1, self.level(self.vol)) if self.vol else 0]
            elif lc == 'p':
                self.out += [0xE4, max(0, min(20, self.number()))]
            elif lc == 't':
                self.out += [0xE5, tempo_byte(self.number())]
            elif lc == 'k':
                self.transp = self.number(signed=True)
                self.out += [0xED, self.transp & 0xFF]
            elif lc == 'y':
                self.out += [0xF1, self.number(signed=True) & 0xFF]
            elif c == 'E':
                self.out += [0xEF, self.number()]
            elif c == 'V':
                d = self.number()
                if d == 0:
                    self.out.append(0xEC)
                else:
                    if self.peek() != ',':
                        self.err('V depth,rate[,delay]')
                    self.pos += 1
                    rate = self.number()
                    delay = 0
                    if self.peek() == ',':
                        self.pos += 1
                        delay = self.number()
                    if not (1 <= d <= 127 and 1 <= rate <= 64 and delay <= 255):
                        self.err('V depth 1-127, rate 1-64, delay 0-255')
                    self.out += [0xEB, d, rate, delay]
            elif lc == 'w':
                tgt = self.number()
                if self.peek() != ',':
                    self.err('w target,ticks')
                self.pos += 1
                n = self.number()
                if not (0 <= tgt <= 127 and 1 <= n <= 255):
                    self.err('w target 0-127, ticks 1-255')
                self.vol = tgt
                self.out += [0xF5, self.level(tgt), n]
            elif lc == 's':
                n = self.number()
                semis = 0
                if n:
                    if self.peek() != ',':
                        self.err('s len,semis')
                    self.pos += 1
                    semis = self.number(signed=True)
                    if not (1 <= n <= 255 and -48 <= semis <= 48):
                        self.err('s len 1-255, semis -48..48')
                self.out += [0xF6, n, semis & 0xFF]
            elif lc == 'n':
                clk = self.number()
                if clk == 99:
                    clk = 0xFF
                elif clk > 31:
                    self.err('n clock 0-31 (n99 off)')
                self.out += [0xF7, clk]
            elif c == '[':
                self.out += [0xE6, None]
                if getattr(self, 'cur_name', None) in ZONES:
                    self.hw_inst = None
                self.loop_stack.append((len(self.out) - 1, self.cur_dur, self.time, self.pos - 1))
                if len(self.loop_stack) > 2:
                    self.err('loops nest at most 2 deep')
            elif c == ']':
                if not self.loop_stack:
                    self.err('] without [')
                idx, dur_at_start, t0, tpos = self.loop_stack.pop()
                n = self.number(required=False) or 2
                self.spans.append((tpos, self.pos, t0, t0 + (self.time - t0) * n))
                self.time = t0 + (self.time - t0) * n
                self.out[idx] = n
                self.out.append(0xE7)
                # duration state after a loop is ambiguous; force re-emit
                self.cur_dur = None
                if getattr(self, 'cur_name', None) in ZONES:
                    self.hw_inst = None
            elif c == 'L':
                self.loop_point = len(self.out)
                self.time_at_loop = self.time
                self.cur_dur = None
                if getattr(self, 'cur_name', None) in ZONES:
                    self.hw_inst = None
            else:
                self.err(f'unexpected {c!r}')
        if self.loop_stack:
            self.err('unclosed [')
        return self


def parse_song(text, inst_names, name='song'):
    defs = {}
    meta = {'tempo': 120, 'echo': (0, 0, 0), 'title': name, 'slot': 'field', 'sfxvoices': None}
    channels = {}
    cur = None
    for raw in text.split('\n'):
        line = raw.split(';', 1)[0].rstrip() if not raw.lstrip().startswith('#def') else raw.rstrip()
        s = line.strip()
        if s.startswith('#'):
            parts = s[1:].split(None, 1)
            key = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else ''
            if key == 'def':
                k, v = arg.split(None, 1)
                if v.count('>') != v.count('<'):    # a macro must leave the octave as it found it
                    raise MMLError(f'{name}: #def {k} shifts the octave ({v.count(">")} > vs {v.count("<")} <)')
                defs[k] = v
            elif key == 'tempo':
                meta['tempo'] = int(arg)
            elif key == 'echo':
                meta['echo'] = tuple(int(x) for x in arg.split())
            elif key == 'title':
                meta['title'] = arg
            elif key == 'slot':
                if arg not in ('field', 'battle'):
                    raise MMLError(f'{name}: #slot field|battle')
                meta['slot'] = arg
            elif key == 'dyn':
                f = arg.split()
                bar = int(f[0])
                pts = []
                for item in f[1:]:
                    b, rest = item.split(':')
                    sc, _, ramp = rest.partition(',')
                    pts.append((round(float(b) * bar), float(sc), int(ramp or 96)))
                if not pts or pts[0][0] != 0:
                    pts.insert(0, (0, 1.0, 96))
                if any(not 1 <= r <= 255 for _, _, r in pts):
                    raise MMLError(f'{name}: #dyn ramp 1-255 ticks')
                meta['dyn'] = pts
            elif key == 'gain':
                meta['gain'] = float(arg)
            elif key == 'sfxvoices':
                meta['sfxvoices'] = [int(x) for x in arg.split()]
            elif key == 'mute':
                meta['mute'] = [int(x) for x in arg.split()]
            elif key == 'ch':
                cur = int(arg)
                channels.setdefault(cur, [])
            else:
                raise MMLError(f'unknown directive #{key}')
            continue
        if cur is not None:
            channels[cur].append(line)
    # expand macros (repeat until stable)
    out = {}
    for ch, lines in channels.items():
        body = '\n'.join(lines)
        for _ in range(10):
            new = re.sub(r'\{(\w+)\}', lambda m: defs[m.group(1)], body)
            if new == body:
                break
            body = new
        if meta.get('dyn'):
            body = unroll_for_dyn(body, meta['dyn'], name, ch)
        out[ch] = body
    return meta, out


def unroll_for_dyn(body, dyn, name, ch):
    """Write out in full each loop that a #dyn point falls inside (a loop's
    bytes play every pass, so a slide inside it would repeat). A body that
    moves the octave or sets the default length would play differently
    written out, so it is refused."""
    for _ in range(64):
        tr = Track(body, [], f'{name} ch{ch}')
        tr.inst = _AnyInst()
        tr.compile()
        if tr.loop_point is None:
            return body
        hit = None
        for a, b, t0, t1 in tr.spans:
            if any(t0 < tr.time_at_loop + p < t1 for p, _, _ in dyn):
                hit = (a, b)
                break
        if hit is None:
            return body
        a, b = hit
        m = re.match(r'\[(.*)\](\d*)$', body[a:b], re.S)
        inner = m.group(1)
        if inner.count('>') != inner.count('<') or re.search(r'(?<![a-z])[lo]\d', inner):
            raise MMLError(f'{name} ch{ch}: #dyn cannot write out a loop that sets o or l or moves the octave: [{inner.strip()[:40]}]')
        body = body[:a] + ' ' + ' '.join([inner] * int(m.group(2) or 2)) + ' ' + body[b:]
    raise MMLError(f'{name} ch{ch}: #dyn unrolling did not settle')


class _AnyInst(dict):
    def get(self, k, d=None):
        return 0


SONG_BASES = {'field': 0xD800, 'battle': 0xE000}
SONG_MAX = {'field': 0x800, 'battle': 0x800}
MAX_EDL = 3          # echo buffer $E800-$FFFF (driver.asm ARAM map; 5 until the flute zones, 4 until the sound bank
                     # filled again on Dec 15: the 2 KB went to samples)


def song_slot(text):
    m = re.search(r'^#slot\s+(\w+)', text, re.M)
    return m.group(1) if m else 'field'


def compile_song(text, inst_names, base=None, name='song', natives=None):
    """Header (24 bytes): tempo, EDL, EFB, EVOL L, FIR preset, EVOL R,
    8 channel pointers, sfx voice mask, 0. `base` defaults to the slot's."""
    meta, chans = parse_song(text, inst_names, name)
    if base is None:
        base = SONG_BASES[meta['slot']]
    header = bytearray(24)
    header[0] = tempo_byte(meta['tempo'])
    echo = list(meta['echo'])
    if len(echo) not in (3, 4, 5):
        raise MMLError(f'{name}: #echo delay feedback volL [volR [fir]]')
    d, fb, vol = echo[:3]
    volr = echo[3] if len(echo) > 3 else vol
    fir = echo[4] if len(echo) > 4 else 0
    if not 0 <= d <= MAX_EDL:
        raise MMLError(f'{name}: echo delay {d} > {MAX_EDL} would overrun the echo buffer')
    if not 0 <= fir <= 3:
        raise MMLError(f'{name}: echo FIR preset 0-3')
    header[1] = d
    header[2] = fb & 0xFF
    header[3] = vol & 0xFF
    header[4] = fir
    header[5] = volr & 0xFF
    used = [c for c in range(1, 9) if c in chans]
    sv = meta['sfxvoices']
    if sv is None:
        free = [c for c in range(8, 0, -1) if c not in chans]
        sv = free[:2] if len(free) >= 2 else [8, 7]
    mask = 0
    for c in sv:
        if not 1 <= c <= 8:
            raise MMLError(f'{name}: #sfxvoices takes channels 1-8')
        mask |= 1 << (c - 1)
    header[22] = mask
    meta['sfx_mask'] = mask
    mute = 0
    for c in meta.get('mute') or []:
        if not 1 <= c <= 8:
            raise MMLError(f'{name}: #mute takes channels 1-8')
        mute |= 1 << (c - 1)
    header[23] = mute
    meta['base'] = base
    body = bytearray()
    loops = {}
    for ch in range(1, 9):
        if ch not in chans:
            continue
        tr = Track(chans[ch], inst_names, f'{name} ch{ch}')
        tr.dyn = meta.get('dyn', [])
        tr.gain = 10 ** (meta.get('gain', 0.0) / 20)
        tr.natives = natives
        tr.compile()
        if tr.loop_point is not None:
            loops[ch] = (tr.time_at_loop, tr.time - tr.time_at_loop)
        start = base + len(header) + len(body)
        data = [0x00 if v is None else v for v in tr.out]
        if tr.loop_point is not None:
            data += [0xE8, (start + tr.loop_point) & 0xFF, (start + tr.loop_point) >> 8]
        else:
            data.append(0x00)
        body += bytes(data)
        header[6 + (ch - 1) * 2] = start & 0xFF
        header[7 + (ch - 1) * 2] = start >> 8
    if len({v for v in loops.values()}) > 1:
        detail = ', '.join(f'ch{c}: intro {a / WHOLE:g} + loop {b / WHOLE:g} bars' for c, (a, b) in loops.items())
        raise MMLError(f'{name}: channels drift apart ({detail})')
    meta['loop_bars'] = next(iter(loops.values()))[1] / WHOLE if loops else 0
    out = bytes(header + body)
    if len(out) > SONG_MAX[meta['slot']]:
        raise MMLError(f'{name}: {len(out)} bytes, its song slot holds {SONG_MAX[meta["slot"]]}')
    return out, meta


def sfx_sources(text):
    """[(name, mml text)] of every '#sfx name' section."""
    out, cur, buf = [], None, []
    for raw in text.split('\n') + ['#sfx __end']:
        s = raw.split(';', 1)[0].strip()
        if s.startswith('#sfx'):
            if cur is not None:
                out.append((cur, ' '.join(buf)))
            cur = s.split(None, 1)[1]
            buf = []
        elif cur is not None:
            buf.append(s)
    return out


def compile_sfx_file(text, inst_names):
    """Returns list of (name, track bytes) from '#sfx name' sections."""
    sfx = []
    cur = None
    buf = []
    for raw in text.split('\n') + ['#sfx __end']:
        s = raw.split(';', 1)[0].strip()
        if s.startswith('#sfx'):
            if cur is not None:
                tr = Track('\n'.join(buf), inst_names, cur).compile()
                if tr.loop_point is not None:
                    raise MMLError('sfx cannot loop')
                sfx.append((cur, bytes([0 if v is None else v for v in tr.out] + [0x00])))
            cur = s.split(None, 1)[1]
            buf = []
        elif cur is not None:
            buf.append(s)
    return sfx
