"""Exhaustive opcode tests: every one of the 256 opcodes of each CPU is assembled
from source text and checked against an independent reference table
(opcode names/modes/templates taken from the Mesen2 disassembler, tests/data/)."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'asm'))

from asm import Assembler  # noqa: E402
from expr import AsmError  # noqa: E402


def assemble(src, mapping='raw', base=0):
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.asm', delete=False) as f:
        f.write(src)
        path = f.name
    try:
        a = Assembler(mapping=mapping, base=base)
        return a.assemble(path), a
    finally:
        os.unlink(path)


def load(name):
    with open(os.path.join(HERE, 'data', name)) as f:
        return [l.rstrip('\n') for l in f]


class Test65816Opcodes(unittest.TestCase):
    def test_all_opcodes(self):
        names = load('65816_names.txt')
        modes = load('65816_modes.txt')
        ORG = 0x8000
        failures = []
        for op in range(256):
            mn = names[op].lower()
            mode = modes[op]
            # (operand text, expected operand bytes)
            if mode in ('Imp', 'Stk'):
                text, ob = '', b''
                if mn in ('wdm',):
                    text, ob = '#$12', b'\x12'
            elif mode == 'Acc':
                text, ob = 'a', b''
            elif mode == 'Imm8':
                text, ob = '#$12', b'\x12'
            elif mode in ('ImmM', 'ImmX'):
                text, ob = '#$1234', b'\x34\x12'
            elif mode == 'Imm16':
                text, ob = '$1234', b'\x34\x12'
            elif mode == 'Dir':
                text, ob = '$12', b'\x12'
            elif mode == 'DirIdxX':
                text, ob = '$12,x', b'\x12'
            elif mode == 'DirIdxY':
                text, ob = '$12,y', b'\x12'
            elif mode == 'DirInd':
                text, ob = '($12)', b'\x12'
            elif mode == 'DirIdxIndX':
                text, ob = '($12,x)', b'\x12'
            elif mode == 'DirIndIdxY':
                text, ob = '($12),y', b'\x12'
            elif mode == 'DirIndLng':
                text, ob = '[$12]', b'\x12'
            elif mode == 'DirIndLngIdxY':
                text, ob = '[$12],y', b'\x12'
            elif mode == 'StkRel':
                text, ob = '$12,s', b'\x12'
            elif mode == 'StkRelIndIdxY':
                text, ob = '($12,s),y', b'\x12'
            elif mode in ('Abs', 'AbsJmp'):
                text, ob = '$1234', b'\x34\x12'
            elif mode == 'AbsIdxX':
                text, ob = '$1234,x', b'\x34\x12'
            elif mode == 'AbsIdxY':
                text, ob = '$1234,y', b'\x34\x12'
            elif mode == 'AbsInd':
                text, ob = '($1234)', b'\x34\x12'
            elif mode == 'AbsIdxXInd':
                text, ob = '($1234,x)', b'\x34\x12'
            elif mode == 'AbsIndLng':
                text, ob = '[$1234]', b'\x34\x12'
            elif mode in ('AbsLng', 'AbsLngJmp'):
                text, ob = '$123456', b'\x56\x34\x12'
            elif mode == 'AbsLngIdxX':
                text, ob = '$123456,x', b'\x56\x34\x12'
            elif mode == 'Rel':
                text, ob = f'${ORG + 2 + 0x10:x}', b'\x10'
            elif mode == 'RelLng':
                text, ob = f'${ORG + 3 + 0x1234:x}', b'\x34\x12'
            elif mode == 'BlkMov':
                text, ob = '$12,$34', b'\x34\x12'  # mvn src,dst -> op dst src
            else:
                self.fail(f'unhandled mode {mode}')
            src = f'.org ${ORG:x}\n.a16\n.i16\n {mn} {text}\n'
            try:
                out, _ = assemble(src, base=ORG)
            except AsmError as e:
                failures.append(f'{op:02X} {mn} {text}: {e}')
                continue
            exp = bytes([op]) + ob
            if out != exp:
                failures.append(f'{op:02X} {mn} {text}: got {out.hex()} want {exp.hex()}')
        self.assertEqual(failures, [], '\n'.join(failures))


class TestSPC700Opcodes(unittest.TestCase):
    def test_all_opcodes(self):
        tmpl = load('spc700_templates.txt')
        ORG = 0x1000
        failures = []
        for op in range(256):
            t = tmpl[op]
            parts = t.split(' ', 1)
            mn = parts[0].lower()
            if mn == 'ret1':
                mn = 'reti'
            operands = parts[1].split(',') if len(parts) > 1 else []
            texts = []
            fields = {}
            size = 1
            for o in operands:
                o = o.strip()
                for key, val in (('d', '$12'), ('t', '$13'), ('s', '$14'), ('e', '$15'), ('u', '$16')):
                    pass
                # substitute placeholders
                if o in ('A', 'X', 'Y', 'YA', 'SP', 'PSW', 'C', '(X)', '(Y)', '(X)+', '(X)', ):
                    texts.append(o.lower())
                    continue
                if o == '#i':
                    texts.append('#$77'); fields['i'] = 0x77; continue
                if o in ('r', 'q'):
                    texts.append('target'); fields['r'] = True; continue
                if o == 'u':
                    texts.append('$16'); fields['u'] = 0x16; continue
                if o in ('t', 'e'):
                    texts.append('$13'); fields['t'] = 0x13; continue
                if o == 's':
                    texts.append('$14'); fields['s'] = 0x14; continue
                if o in ('m.b', '/m.b'):
                    texts.append(('/' if o[0] == '/' else '') + '$1234.5'); fields['m'] = 0x1234 | (5 << 13); continue
                if '!a' in o:
                    texts.append(o.replace('!a', '!$3456').lower()); fields['a'] = 0x3456; continue
                if 'd' in o:
                    texts.append(o.replace('d', '$12').lower()); fields['d'] = 0x12; continue
                if mn == 'tcall':
                    texts.append(o); continue
                self.fail(f'unhandled operand {o} in {t}')
            line = f' {mn} {", ".join(texts)}'
            # expected bytes per Mesen _opSize semantics and known operand orders
            exp = [op]
            if 'd' in fields:
                exp.append(0x12)
            if 's' in fields:
                exp.append(0x14)
            if 'i' in fields:
                exp.append(0x77)
            if 't' in fields:
                exp.append(0x13)
            if 'a' in fields:
                exp += [0x56, 0x34]
            if 'm' in fields:
                exp += [fields['m'] & 0xFF, fields['m'] >> 8]
            if 'u' in fields:
                exp.append(0x16)
            if 'r' in fields:
                exp.append(0x20)
            # target placed so that the branch offset is +$20 from the end of the instruction
            n = len(exp)
            src = f'.cpu spc700\n.org ${ORG:x}\n{line}\ntarget = ${ORG + n + 0x20:x}\n'
            try:
                out, _ = assemble(src, base=ORG)
            except AsmError as e:
                failures.append(f'{op:02X} {t} [{line.strip()}]: {e}')
                continue
            if out != bytes(exp):
                failures.append(f'{op:02X} {t} [{line.strip()}]: got {out.hex()} want {bytes(exp).hex()}')
        self.assertEqual(failures, [], '\n'.join(failures))


if __name__ == '__main__':
    unittest.main()
