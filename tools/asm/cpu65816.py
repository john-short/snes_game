"""WDC 65C816 instruction encoder."""

from expr import AsmError, split_top

# --- opcode table ---------------------------------------------------------
OPS = {}


def _add(mn, **modes):
    OPS.setdefault(mn, {}).update(modes)


# group 1 ALU ops share a layout
for mn, b in (('ora', 0x00), ('and', 0x20), ('eor', 0x40), ('adc', 0x60),
              ('sta', 0x80), ('lda', 0xA0), ('cmp', 0xC0), ('sbc', 0xE0)):
    m = dict(dp=b + 0x05, dpx=b + 0x15, abs=b + 0x0D, absx=b + 0x1D, absy=b + 0x19,
             long=b + 0x0F, longx=b + 0x1F, ind=b + 0x12, indx=b + 0x01, indy=b + 0x11,
             indl=b + 0x07, indly=b + 0x17, sr=b + 0x03, sry=b + 0x13)
    if mn != 'sta':
        m['imm'] = b + 0x09
    _add(mn, **m)

for mn, b in (('asl', 0x00), ('rol', 0x20), ('lsr', 0x40), ('ror', 0x60)):
    _add(mn, acc=b + 0x0A, dp=b + 0x06, dpx=b + 0x16, abs=b + 0x0E, absx=b + 0x1E)

_add('dec', acc=0x3A, dp=0xC6, dpx=0xD6, abs=0xCE, absx=0xDE)
_add('inc', acc=0x1A, dp=0xE6, dpx=0xF6, abs=0xEE, absx=0xFE)
_add('bit', imm=0x89, dp=0x24, dpx=0x34, abs=0x2C, absx=0x3C)
_add('cpx', imm=0xE0, dp=0xE4, abs=0xEC)
_add('cpy', imm=0xC0, dp=0xC4, abs=0xCC)
_add('ldx', imm=0xA2, dp=0xA6, dpy=0xB6, abs=0xAE, absy=0xBE)
_add('ldy', imm=0xA0, dp=0xA4, dpx=0xB4, abs=0xAC, absx=0xBC)
_add('stx', dp=0x86, dpy=0x96, abs=0x8E)
_add('sty', dp=0x84, dpx=0x94, abs=0x8C)
_add('stz', dp=0x64, dpx=0x74, abs=0x9C, absx=0x9E)
_add('trb', dp=0x14, abs=0x1C)
_add('tsb', dp=0x04, abs=0x0C)
_add('jmp', abs=0x4C, absind=0x6C, absindx=0x7C, long=0x5C, absindl=0xDC)
_add('jml', long=0x5C, absindl=0xDC)
_add('jsr', abs=0x20, absindx=0xFC)
_add('jsl', long=0x22)
for mn, op in (('bpl', 0x10), ('bmi', 0x30), ('bvc', 0x50), ('bvs', 0x70), ('bcc', 0x90),
               ('bcs', 0xB0), ('bne', 0xD0), ('beq', 0xF0), ('bra', 0x80),
               ('blt', 0x90), ('bge', 0xB0)):
    _add(mn, rel=op)
_add('brl', rell=0x82)
_add('per', rell=0x62)
_add('pea', abs=0xF4)
_add('pei', ind=0xD4)
_add('mvn', mv=0x54)
_add('mvp', mv=0x44)
_add('rep', imm=0xC2)
_add('sep', imm=0xE2)
_add('brk', imp=0x00, imm=0x00)
_add('cop', imm=0x02)
_add('wdm', imp=0x42, imm=0x42)
IMPLIED = dict(
    clc=0x18, cld=0xD8, cli=0x58, clv=0xB8, sec=0x38, sed=0xF8, sei=0x78,
    dex=0xCA, dey=0x88, inx=0xE8, iny=0xC8, nop=0xEA,
    pha=0x48, phb=0x8B, phd=0x0B, phk=0x4B, php=0x08, phx=0xDA, phy=0x5A,
    pla=0x68, plb=0xAB, pld=0x2B, plp=0x28, plx=0xFA, ply=0x7A,
    rti=0x40, rtl=0x6B, rts=0x60, stp=0xDB, wai=0xCB,
    tax=0xAA, tay=0xA8, tcd=0x5B, tcs=0x1B, tdc=0x7B, tsc=0x3B, tsx=0xBA,
    txa=0x8A, txs=0x9A, txy=0x9B, tya=0x98, tyx=0xBB, xba=0xEB, xce=0xFB,
    tad=0x5B, tas=0x1B, tda=0x7B, tsa=0x3B, swa=0xEB, ina=0x1A, dea=0x3A,
)
for mn, op in IMPLIED.items():
    _add(mn, imp=op)

MFLAG_IMM = {'ora', 'and', 'eor', 'adc', 'lda', 'cmp', 'sbc', 'bit'}
XFLAG_IMM = {'cpx', 'cpy', 'ldx', 'ldy'}

SIZE = dict(imp=0, acc=0, dp=1, dpx=1, dpy=1, abs=2, absx=2, absy=2, long=3, longx=3,
            ind=1, indx=1, indy=1, indl=1, indly=1, sr=1, sry=1,
            absind=2, absindx=2, absindl=2, rel=1, rell=2, mv=2)

# candidate modes per syntactic form, smallest first
FORMS = {
    'plain': ('dp', 'abs', 'long'),
    'x': ('dpx', 'absx', 'longx'),
    'y': ('dpy', 'absy'),
    'paren': ('ind', 'absind'),
    'parenx': ('indx', 'absindx'),
    'brack': ('indl', 'absindl'),
}
WIDTH = dict(dp=1, dpx=1, dpy=1, ind=1, indx=1, indl=1,
             abs=2, absx=2, absy=2, absind=2, absindx=2, absindl=2,
             long=3, longx=3)


def is_mnemonic(mn):
    return mn in OPS


def parse_operand(text):
    """Return (form, expr_text[, expr2]) describing operand syntax."""
    t = text.strip()
    if t == '':
        return ('none', None)
    low = t.lower()
    if low == 'a':
        return ('acc', None)
    if t.startswith('#'):
        return ('imm', t[1:].strip())
    if t.startswith('('):
        # find matching close paren of the leading '('
        depth = 0
        for i, c in enumerate(t):
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    break
        inner, rest = t[1:i], t[i + 1:].strip().lower()
        parts = split_top(inner)
        if rest == '':
            if len(parts) == 2 and parts[1].lower() == 'x':
                return ('parenx', parts[0])
            if len(parts) == 1:
                return ('paren', parts[0])
        elif rest.replace(' ', '') == ',y':
            if len(parts) == 2 and parts[1].lower() == 's':
                return ('sry', parts[0])
            if len(parts) == 1:
                return ('indy', parts[0])
        # not an indirect form after all: an expression starting with '('
    if t.startswith('['):
        i = t.index(']')
        inner, rest = t[1:i], t[i + 1:].strip().lower().replace(' ', '')
        if rest == '':
            return ('brack', inner)
        if rest == ',y':
            return ('indly', inner)
        raise AsmError(f"bad operand {text!r}")
    parts = split_top(t)
    if len(parts) == 2:
        r = parts[1].lower()
        if r == 'x':
            return ('x', parts[0])
        if r == 'y':
            return ('y', parts[0])
        if r == 's':
            return ('sr', parts[0])
        return ('two', parts[0], parts[1])
    if len(parts) == 1:
        return ('plain', t)
    raise AsmError(f"bad operand {text!r}")


def encode(asm, mn, suffix, operand):
    """Encode one instruction. Returns bytes. `asm` gives eval(), pc, flags."""
    modes = OPS[mn]
    form = parse_operand(operand)
    kind = form[0]
    if mn == 'pei' and kind == 'plain':
        form = ('paren', form[1])
        kind = 'paren'

    def val(e):
        return asm.eval(e)

    if kind == 'none':
        if 'imp' in modes:
            return bytes([modes['imp']])
        if 'acc' in modes:
            return bytes([modes['acc']])
        raise AsmError(f"{mn} needs an operand")
    if kind == 'acc':
        if 'acc' not in modes:
            # maybe a symbol named 'a'... not supported
            raise AsmError(f"{mn} has no accumulator mode")
        return bytes([modes['acc']])
    if kind == 'imm':
        if 'imm' not in modes:
            raise AsmError(f"{mn} has no immediate mode")
        v = val(form[1])
        if mn in ('rep', 'sep'):
            asm.track_rep_sep(mn, v)
            size = 1
        elif mn in ('brk', 'cop', 'wdm'):
            size = 1
        elif suffix == 'b':
            size = 1
        elif suffix == 'w':
            size = 2
        elif mn in MFLAG_IMM:
            size = 1 if asm.a8 else 2
        elif mn in XFLAG_IMM:
            size = 1 if asm.i8 else 2
        else:
            size = 1
        return bytes([modes['imm']]) + asm.num(v, size, signed_ok=True)
    if kind == 'sr' or kind == 'sry':
        m = 'sr' if kind == 'sr' else 'sry'
        if m not in modes:
            raise AsmError(f"{mn} has no stack-relative mode")
        return bytes([modes[m]]) + asm.num(val(form[1]), 1)
    if kind == 'indy' or kind == 'indly':
        if kind not in modes:
            raise AsmError(f"{mn} has no {kind} mode")
        return bytes([modes[kind]]) + asm.num(val(form[1]), 1)
    if kind == 'two':
        if 'mv' not in modes:
            raise AsmError(f"bad operand for {mn}: {operand!r}")
        src = val(form[1])
        dst = val(form[2])
        # assembler syntax: mvn src,dst ; encoding: op dst src
        return bytes([modes['mv'], dst & 0xFF, src & 0xFF])

    expr = form[1]
    if 'rel' in modes or 'rell' in modes:
        if kind != 'plain':
            raise AsmError(f"bad operand for branch {mn}")
        target = val(expr)
        if 'rel' in modes:
            # Branch relaxation: a branch whose target is out of reach becomes
            # BRL (for BRA) or an inverted branch over a JMP. Once relaxed in a
            # pass it stays long, so the passes converge.
            op = modes['rel']
            long_size = 3 if op == 0x80 else 5
            off = target - (asm.pc + 2)
            relax = asm.size_guess() == long_size or \
                (asm.value_known and not -128 <= off <= 127)
            if not relax:
                asm.record_size(2)
                return bytes([op, off & 0xFF])
            asm.record_size(long_size)
            if op == 0x80:
                off = target - (asm.pc + 3)
                return bytes([0x82, off & 0xFF, (off >> 8) & 0xFF])
            return bytes([op ^ 0x20, 3, 0x4C, target & 0xFF, (target >> 8) & 0xFF])
        off = target - (asm.pc + 3)
        if asm.value_known and not -32768 <= off <= 32767:
            asm.error(f"long branch out of range ({off})")
        return bytes([modes['rell'], off & 0xFF, (off >> 8) & 0xFF])

    cands = [m for m in FORMS[kind] if m in modes]
    if not cands:
        raise AsmError(f"{mn} does not support this addressing mode: {operand!r}")
    v = val(expr)
    known = asm.value_known
    if suffix:
        want = {'b': 1, 'w': 2, 'l': 3}[suffix]
        sel = [m for m in cands if WIDTH[m] == want]
        if not sel:
            raise AsmError(f"{mn}.{suffix} not available for this operand")
        mode = sel[0]
    else:
        mode = None
        if mn in ('jmp', 'jsr') and kind == 'plain':
            # same-bank jump unless the target is plainly in another bank
            other_bank = known and v > 0xFFFF and ((v >> 16) & 0x7F) != ((asm.pc >> 16) & 0x7F)
            if other_bank and mn == 'jmp':
                mode = 'long'
            else:
                if other_bank:
                    asm.error(f"jsr to another bank (use jsl): {expr}")
                mode = 'abs'
        elif mn in ('jmp', 'jsr', 'jml') and kind in ('paren', 'parenx', 'brack'):
            mode = [m for m in cands if m.startswith('abs')][0]
        elif mn == 'pei':
            mode = 'ind'
        elif mn == 'pea':
            mode = 'abs'
        else:
            if not known:
                # forward reference: prefer the guess from last pass, else absolute
                guess = asm.size_guess()
                if guess is not None:
                    sel = [m for m in cands if WIDTH[m] == guess]
                    if sel:
                        mode = sel[0]
                if mode is None:
                    absm = [m for m in cands if WIDTH[m] == 2]
                    mode = absm[0] if absm else cands[-1]
            else:
                for m in cands:
                    w = WIDTH[m]
                    if w == 1 and 0 <= v <= 0xFF:
                        mode = m
                        break
                    if w == 2 and 0 <= v <= 0xFFFF:
                        mode = m
                        break
                    if w == 3:
                        mode = m
                        break
                if mode is None:
                    # value > $FFFF but no long mode: absolute using low 16 bits (DBR-relative)
                    absm = [m for m in cands if WIDTH[m] == 2]
                    if not absm:
                        raise AsmError(f"operand out of range for {mn}: {expr}")
                    mode = absm[0]
        asm.record_size(WIDTH[mode])
    w = WIDTH[mode]
    if w == 2 and known and v > 0xFFFF and asm.dbank is not None and \
            mode in ('abs', 'absx', 'absy') and mn not in ('jmp', 'jsr', 'pea'):
        bank = (v >> 16) & 0xFF
        low = v & 0xFFFF
        sysbank = bank < 0x40 or 0x80 <= bank < 0xC0
        if not (sysbank and low < 0x8000):
            if (bank & 0x7F) != (asm.dbank & 0x7F):
                asm.error(f"absolute access to ${v:06X} but data bank is ${asm.dbank:02X} "
                          f"(use long addressing or set DBR)")
    if w == 1:
        b = v & 0xFF
        if known and not suffix and not (0 <= v <= 0xFF) and mn != 'pei':
            asm.error(f"direct page operand out of range: {expr}")
        return bytes([modes[mode], b])
    if w == 2:
        return bytes([modes[mode], v & 0xFF, (v >> 8) & 0xFF])
    return bytes([modes[mode], v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF])
