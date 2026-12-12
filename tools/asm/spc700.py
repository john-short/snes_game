"""Sony SPC-700 instruction encoder (standard Sony syntax).

Operand shapes:
  A X Y YA SP PSW C      registers
  #i                     immediate
  (X) (Y) (X)+           indirect via X/Y
  d  !a                  direct page / absolute ('!' forces absolute)
  d+X d+Y !a+X !a+Y      indexed
  [d+X] [d]+Y [!a+X]     indirect
  d.b  m.b  /m.b         bit addressing
  r                      relative branch target
"""

import re
from expr import AsmError, split_top

T = []  # (mnemonic, (shape, ...), opcode, emit) ; emit lists operand indices in byte order


def op(mn, shapes, code, emit=None):
    shapes = tuple(shapes.split(',')) if shapes else ()
    if emit is None:
        emit = tuple(i for i, s in enumerate(shapes) if s not in REGS)
    T.append((mn, shapes, code, emit))


REGS = {'A', 'X', 'Y', 'YA', 'SP', 'PSW', 'C', '(X)', '(Y)', '(X)+'}

ALU = [('or', 0x00), ('and', 0x20), ('eor', 0x40), ('cmp', 0x60), ('adc', 0x80), ('sbc', 0xA0)]
for mn, b in ALU:
    op(mn, 'A,d', b + 0x04)
    op(mn, 'A,d+X', b + 0x14)
    op(mn, 'A,!a', b + 0x05)
    op(mn, 'A,!a+X', b + 0x15)
    op(mn, 'A,(X)', b + 0x06)
    op(mn, 'A,!a+Y', b + 0x16)
    op(mn, 'A,[d+X]', b + 0x07)
    op(mn, 'A,[d]+Y', b + 0x17)
    op(mn, 'A,#i', b + 0x08)
    op(mn, 'd,#i', b + 0x18, emit=(1, 0))
    op(mn, 'd,d', b + 0x09, emit=(1, 0))
    op(mn, '(X),(Y)', b + 0x19)

# MOV variants
op('mov', 'd,A', 0xC4); op('mov', 'd+X,A', 0xD4); op('mov', 'A,d', 0xE4); op('mov', 'A,d+X', 0xF4)
op('mov', '!a,A', 0xC5); op('mov', '!a+X,A', 0xD5); op('mov', 'A,!a', 0xE5); op('mov', 'A,!a+X', 0xF5)
op('mov', '(X),A', 0xC6); op('mov', '!a+Y,A', 0xD6); op('mov', 'A,(X)', 0xE6); op('mov', 'A,!a+Y', 0xF6)
op('mov', '[d+X],A', 0xC7); op('mov', '[d]+Y,A', 0xD7); op('mov', 'A,[d+X]', 0xE7); op('mov', 'A,[d]+Y', 0xF7)
op('cmp', 'X,#i', 0xC8); op('mov', 'd,X', 0xD8); op('mov', 'A,#i', 0xE8); op('mov', 'X,d', 0xF8)
op('mov', '!a,X', 0xC9); op('mov', 'd+Y,X', 0xD9); op('mov', 'X,!a', 0xE9); op('mov', 'X,d+Y', 0xF9)
op('mov', 'd,Y', 0xCB); op('mov', 'd+X,Y', 0xDB); op('mov', 'Y,d', 0xEB); op('mov', 'Y,d+X', 0xFB)
op('mov', '!a,Y', 0xCC); op('mov', 'Y,!a', 0xEC)
op('mov', 'X,A', 0x5D); op('mov', 'A,X', 0x7D); op('mov', 'Y,#i', 0x8D); op('mov', 'X,SP', 0x9D)
op('mov', 'SP,X', 0xBD); op('mov', 'X,#i', 0xCD); op('mov', 'A,Y', 0xDD); op('mov', 'Y,A', 0xFD)
op('mov', 'd,d', 0xFA, emit=(1, 0)); op('mov', 'd,#i', 0x8F, emit=(1, 0))
op('mov', '(X)+,A', 0xAF); op('mov', 'A,(X)+', 0xBF)

op('cmp', 'X,!a', 0x1E); op('cmp', 'X,d', 0x3E); op('cmp', 'Y,!a', 0x5E); op('cmp', 'Y,d', 0x7E)
op('cmp', 'Y,#i', 0xAD)

for mn, b in (('asl', 0x00), ('rol', 0x20), ('lsr', 0x40), ('ror', 0x60), ('dec', 0x80), ('inc', 0xA0)):
    op(mn, 'd', b + 0x0B)
    op(mn, 'd+X', b + 0x1B)
    op(mn, '!a', b + 0x0C)
for mn, code in (('asl', 0x1C), ('rol', 0x3C), ('lsr', 0x5C), ('ror', 0x7C), ('dec', 0x9C), ('inc', 0xBC)):
    op(mn, 'A', code)
op('dec', 'X', 0x1D); op('inc', 'X', 0x3D); op('dec', 'Y', 0xDC); op('inc', 'Y', 0xFC)

op('decw', 'd', 0x1A); op('incw', 'd', 0x3A); op('cmpw', 'YA,d', 0x5A); op('addw', 'YA,d', 0x7A)
op('subw', 'YA,d', 0x9A); op('movw', 'YA,d', 0xBA); op('movw', 'd,YA', 0xDA)

op('or1', 'C,m.b', 0x0A); op('or1', 'C,/m.b', 0x2A); op('and1', 'C,m.b', 0x4A); op('and1', 'C,/m.b', 0x6A)
op('eor1', 'C,m.b', 0x8A); op('mov1', 'C,m.b', 0xAA); op('mov1', 'm.b,C', 0xCA); op('not1', 'm.b', 0xEA)

op('push', 'PSW', 0x0D); op('push', 'A', 0x2D); op('push', 'X', 0x4D); op('push', 'Y', 0x6D)
op('pop', 'PSW', 0x8E); op('pop', 'A', 0xAE); op('pop', 'X', 0xCE); op('pop', 'Y', 0xEE)

op('tset1', '!a', 0x0E); op('tclr1', '!a', 0x4E)
op('cbne', 'd,r', 0x2E); op('cbne', 'd+X,r', 0xDE); op('dbnz', 'd,r', 0x6E); op('dbnz', 'Y,r', 0xFE)
op('div', 'YA,X', 0x9E); op('mul', 'YA', 0xCF); op('xcn', 'A', 0x9F); op('das', 'A', 0xBE); op('daa', 'A', 0xDF)
op('das', '', 0xBE); op('daa', '', 0xDF); op('xcn', '', 0x9F)

for mn, code in (('bpl', 0x10), ('bmi', 0x30), ('bvc', 0x50), ('bvs', 0x70), ('bcc', 0x90),
                 ('bcs', 0xB0), ('bne', 0xD0), ('beq', 0xF0), ('bra', 0x2F)):
    op(mn, 'r', code)

op('jmp', '!a', 0x5F); op('jmp', '[!a+X]', 0x1F); op('call', '!a', 0x3F); op('pcall', 'u', 0x4F)

for mn, code in (('nop', 0x00), ('clrp', 0x20), ('setp', 0x40), ('clrc', 0x60), ('setc', 0x80),
                 ('ei', 0xA0), ('di', 0xC0), ('clrv', 0xE0), ('notc', 0xED), ('brk', 0x0F),
                 ('ret', 0x6F), ('reti', 0x7F), ('sleep', 0xEF), ('stop', 0xFF)):
    op(mn, '', code)

# bit-indexed families handled specially: set1/clr1 d.b, bbs/bbc d.b,r, tcall n
SPECIAL = {'set1', 'clr1', 'bbs', 'bbc', 'tcall'}

MNEMONICS = {e[0] for e in T} | SPECIAL


def is_mnemonic(mn):
    return mn in MNEMONICS


BIT_RE = re.compile(r'^(.*)\.([0-7])$')


def classify(asm, text):
    """Return list of (shape, value) alternatives for an operand (smallest first)."""
    t = text.strip()
    low = t.lower().replace(' ', '')
    if low in ('a', 'x', 'y', 'ya', 'sp', 'psw', 'c', '(x)', '(y)', '(x)+'):
        return [(low.upper(), None)]
    if t.startswith('#'):
        return [('#i', asm.eval(t[1:]))]
    if t.startswith('/'):
        m = BIT_RE.match(t[1:].strip())
        if not m:
            raise AsmError(f"bad bit operand {text!r}")
        return [('/m.b', (asm.eval(m.group(1)), int(m.group(2))))]
    if t.startswith('['):
        if low.endswith(']+y'):
            inner = t[1:t.rindex(']')]
            return [('[d]+Y', asm.eval(inner))]
        if low.endswith('+x]'):
            inner = t[1:t.rindex('+')].strip()
            if inner.startswith('!'):
                return [('[!a+X]', asm.eval(inner[1:]))]
            v = asm.eval(inner)
            return [('[d+X]', v), ('[!a+X]', v)]
        raise AsmError(f"bad indirect operand {text!r}")
    force_abs = t.startswith('!')
    if force_abs:
        t = t[1:].strip()
        low = low[1:]
    idx = None
    if low.endswith('+x') or low.endswith('+y'):
        idx = low[-1].upper()
        t = t[:t.rindex('+')].strip()
    m = BIT_RE.match(t) if idx is None else None
    if m and not force_abs:
        v = asm.eval(m.group(1))
        return [('d.b', (v, int(m.group(2)))), ('m.b', (v, int(m.group(2))))]
    v = asm.eval(t)
    known = asm.value_known
    small = known and 0 <= v <= 0xFF
    if idx:
        if force_abs:
            return [('!a+' + idx, v)]
        if small:
            return [('d+' + idx, v), ('!a+' + idx, v)]
        return [('!a+' + idx, v), ('d+' + idx, v)] if known else [('!a+' + idx, v), ('d+' + idx, v)]
    if force_abs:
        return [('!a', v)]
    alts = []
    if small:
        alts.append(('d', v))
    alts += [('!a', v), ('r', v), ('u', v)]
    if not small:
        alts.append(('d', v))
    return alts


def encode(asm, mn, suffix, operand):
    ops = split_top(operand) if operand.strip() else []
    if mn in SPECIAL:
        return encode_special(asm, mn, ops)
    alts = [classify(asm, o) for o in ops]
    entries = [e for e in T if e[0] == mn and len(e[1]) == len(ops)]
    if not entries:
        raise AsmError(f"bad operand count for {mn}")
    # try combinations in order of preference
    for e in entries_sorted(entries, alts):
        mnm, shapes, code, emit = e
        vals = []
        ok = True
        for i, s in enumerate(shapes):
            match = [v for (sh, v) in alts[i] if sh == s]
            if not match:
                ok = False
                break
            vals.append(match[0])
        if not ok:
            continue
        return emit_bytes(asm, code, shapes, vals, emit)
    raise AsmError(f"no {mn} form for operands {operand!r}")


def entries_sorted(entries, alts):
    """Order entries so that an earlier-alternative shape match is preferred."""
    def rank(e):
        r = 0
        for i, s in enumerate(e[1]):
            shapes = [sh for sh, _ in alts[i]]
            r = r * 16 + (shapes.index(s) if s in shapes else 15)
        return r
    return sorted(entries, key=rank)


def emit_bytes(asm, code, shapes, vals, emit):
    out = [code]
    size = 1 + sum(SHAPE_SIZE[shapes[i]] for i in emit)
    for i in emit:
        s, v = shapes[i], vals[i]
        if s in ('d', 'd+X', 'd+Y', '[d+X]', '[d]+Y', '#i', 'u'):
            if asm.value_known and s != '#i' and not 0 <= v <= 0xFF:
                asm.error(f"direct page operand out of range: {v:#x}")
            out.append(v & 0xFF)
        elif s in ('!a', '!a+X', '!a+Y', '[!a+X]'):
            out += [v & 0xFF, (v >> 8) & 0xFF]
        elif s in ('m.b', '/m.b'):
            a, b = v
            if asm.value_known and not 0 <= a <= 0x1FFF:
                asm.error(f"bit address out of range: {a:#x}")
            w = (a & 0x1FFF) | (b << 13)
            out += [w & 0xFF, w >> 8]
        elif s == 'r':
            off = v - (asm.pc + size)
            if asm.value_known and not -128 <= off <= 127:
                asm.error(f"branch out of range ({off})")
            out.append(off & 0xFF)
        else:
            raise AsmError(f"internal: shape {s}")
    return bytes(out)


SHAPE_SIZE = {'d': 1, 'd+X': 1, 'd+Y': 1, '[d+X]': 1, '[d]+Y': 1, '#i': 1, 'u': 1, 'r': 1,
              '!a': 2, '!a+X': 2, '!a+Y': 2, '[!a+X]': 2, 'm.b': 2, '/m.b': 2}


def encode_special(asm, mn, ops):
    if mn == 'tcall':
        n = asm.eval(ops[0])
        if not 0 <= n <= 15:
            raise AsmError("tcall index must be 0-15")
        return bytes([0x01 | (n << 4)])
    m = BIT_RE.match(ops[0].strip())
    if not m:
        raise AsmError(f"{mn} needs dp.bit operand")
    d = asm.eval(m.group(1))
    b = int(m.group(2))
    if asm.value_known and not 0 <= d <= 0xFF:
        asm.error(f"direct page operand out of range: {d:#x}")
    if mn == 'set1':
        return bytes([0x02 | (b << 5), d & 0xFF])
    if mn == 'clr1':
        return bytes([0x12 | (b << 5), d & 0xFF])
    target = asm.eval(ops[1])
    off = target - (asm.pc + 3)
    if asm.value_known and not -128 <= off <= 127:
        asm.error(f"branch out of range ({off})")
    code = (0x03 if mn == 'bbs' else 0x13) | (b << 5)
    return bytes([code, d & 0xFF, off & 0xFF])
