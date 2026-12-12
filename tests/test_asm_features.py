"""Feature tests for the assembler: symbols, passes, directives, macros, mapping."""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'asm'))

from asm import Assembler, fix_lorom_checksum  # noqa: E402
from expr import AsmError  # noqa: E402


def asm(src, mapping='raw', base=0x8000, files=None, size=None):
    d = tempfile.mkdtemp()
    for name, content in (files or {}).items():
        mode = 'wb' if isinstance(content, bytes) else 'w'
        with open(os.path.join(d, name), mode) as f:
            f.write(content)
    path = os.path.join(d, 'main.asm')
    with open(path, 'w') as f:
        f.write(src)
    a = Assembler(mapping=mapping, base=base, size=size)
    out = a.assemble(path)
    return out, a.prev


class TestExpressions(unittest.TestCase):
    def test_numbers_and_ops(self):
        out, _ = asm(""".org $8000
 .db $10, %101, 12, 'A', 0x1f, 0b11
 .db 1+2*3, (1+2)*3, 10/3, 10%3, 1<<4, $80>>3, $f0&$3c, $f0|$0f, $ff^$0f
 .db <$1234, >$1234, ^$123456, -1 & $ff, ~0 & $ff, 3==3, 3!=3, 2<3, 2>3
 .db bank($7e1234), lo($abcd), hi($abcd), min(5,3), max(5,3), !0, 1&&0, 1||0
""")
        self.assertEqual(list(out), [0x10, 5, 12, 65, 0x1f, 3,
                                     7, 9, 3, 1, 16, 16, 0x30, 0xff, 0xf0,
                                     0x34, 0x12, 0x12, 0xff, 0xff, 1, 0, 1, 0,
                                     0x7e, 0xcd, 0xab, 3, 5, 1, 0, 1])

    def test_pc_star(self):
        out, _ = asm(".org $8000\n .dw *, *+2\n")
        self.assertEqual(out, b'\x00\x80\x02\x80')


class TestLabels(unittest.TestCase):
    def test_forward_and_local(self):
        out, syms = asm(""".org $8000
start:
 bra @skip
 nop
@skip:
 jmp start
other:
@skip:
 bra @skip
""")
        self.assertEqual(out, bytes([0x80, 0x01, 0xEA, 0x4C, 0x00, 0x80, 0x80, 0xFE]))
        self.assertEqual(syms['start@skip'], 0x8003)
        self.assertEqual(syms['other@skip'], 0x8006)

    def test_anonymous(self):
        out, _ = asm(""".org $8000
-
 dex
 bne -
 bra +
 nop
+
 bra -
 nop
""")
        # - at 8000; dex; bne -(8000); bra +(8006); nop; + at 8006: bra -- -> two back? only one '-' exists
        self.assertEqual(out[:6], bytes([0xCA, 0xD0, 0xFD, 0x80, 0x01, 0xEA]))

    def test_anonymous_families(self):
        # '--' and '++' are label families of their own (asar style)
        out, _ = asm(""".org $8000
--
 nop
-
 bra --
 bra -
 beq ++
 bne +
 nop
+
 nop
++
""")
        self.assertEqual(out, bytes([0xEA, 0x80, 0xFD, 0x80, 0xFC, 0xF0, 0x04, 0xD0, 0x01, 0xEA, 0xEA]))

    def test_anonymous_mixed(self):
        # '-' must skip over intervening '+' labels
        out, _ = asm(""".org $8000
-
 beq +
 nop
+
 inx
 bne -
""")
        self.assertEqual(out, bytes([0xF0, 0x01, 0xEA, 0xE8, 0xD0, 0xFA]))

    def test_constants(self):
        out, syms = asm("""FOO = $2100
BAR = FOO + 1
.org $8000
 sta FOO
 sta BAR
""")
        self.assertEqual(out, bytes([0x8D, 0x00, 0x21, 0x8D, 0x01, 0x21]))

    def test_undefined(self):
        with self.assertRaises(AsmError) as cm:
            asm(".org $8000\n lda nothere\n")
        self.assertIn('nothere', str(cm.exception))

    def test_redefined(self):
        with self.assertRaises(AsmError):
            asm(".org $8000\nx1:\nx1:\n nop\n")


class TestAddressing(unittest.TestCase):
    def test_auto_sizes(self):
        out, _ = asm(""".org $8000
 lda $12
 lda $1234
 lda $7e1234
 lda.w $12
 lda.l $12
 lda $12,x
 lda $1234,y
 lda table,x
 ldx table
table:
""")
        self.assertEqual(out, bytes([
            0xA5, 0x12, 0xAD, 0x34, 0x12, 0xAF, 0x34, 0x12, 0x7E,
            0xAD, 0x12, 0x00, 0xAF, 0x12, 0x00, 0x00,
            0xB5, 0x12, 0xB9, 0x34, 0x12,
            0xBD, 0x1B, 0x80,  # forward ref to $801B fits in 16 bits -> abs,x
            0xAE, 0x1B, 0x80]))

    def test_forward_dp_converges(self):
        # forward-referenced zero-page symbol shrinks to dp after the first pass
        out, _ = asm(""".org $8000
 lda zp
 rts
zp = $10
""")
        self.assertEqual(out, bytes([0xA5, 0x10, 0x60]))

    def test_rep_sep_tracking(self):
        out, _ = asm(""".org $8000
 lda #1
 rep #$30
 lda #1
 ldx #2
 sep #$20
 lda #3
 ldx #4
 lda.w #5
 sep #$10
 ldy.b #6
""")
        self.assertEqual(out, bytes([0xA9, 1, 0xC2, 0x30, 0xA9, 1, 0, 0xA2, 2, 0,
                                     0xE2, 0x20, 0xA9, 3, 0xA2, 4, 0, 0xA9, 5, 0,
                                     0xE2, 0x10, 0xA0, 6]))

    def test_branch_relaxation(self):
        # out-of-range BRA becomes BRL; conditional becomes inverted branch + JMP
        out, _ = asm(".org $8000\n bra far\n .fill 200\nfar:\n")
        self.assertEqual(out[:3], bytes([0x82, 200, 0]))
        out, _ = asm(".org $8000\n beq far\n .fill 200\nfar:\n")
        self.assertEqual(out[:5], bytes([0xD0, 3, 0x4C, 0xCD, 0x80]))
        out, _ = asm(".org $8000\n beq near\n nop\nnear:\n")
        self.assertEqual(out, bytes([0xF0, 1, 0xEA]))

    def test_jsr_cross_bank_error(self):
        with self.assertRaises(AsmError):
            asm(".org $808000\n jsr sub\n.org $818000\nsub:\n rts\n", mapping='lorom')

    def test_jml_jsl(self):
        out, _ = asm(".org $808000\n jsl sub\n jml sub\n.org $818000\nsub:\n rtl\n", mapping='lorom')
        self.assertEqual(out[:8], bytes([0x22, 0x00, 0x80, 0x81, 0x5C, 0x00, 0x80, 0x81]))
        self.assertEqual(out[0x8000], 0x6B)


class TestDirectives(unittest.TestCase):
    def test_data(self):
        out, _ = asm(""".org $8000
 .db "Hi", 0
 .dw $1234, label
 .dl $123456
 .dd $11223344
label:
 .fill 3, $aa
 .align 8, $55
 .res 2
""")
        self.assertEqual(out, b'Hi\x00\x34\x12\x0e\x80\x56\x34\x12\x44\x33\x22\x11'
                         + b'\xaa' * 3 + b'\x55' * 7 + b'\x00\x00')

    def test_virtual_and_struct(self):
        out, syms = asm(""".struct Actor
x: .res 2
y: .res 2
flags: .res 1
.ends
.virtual $0100
actors: .res Actor.SIZE * 4
count: .res 1
.endv
.org $8000
 lda actors + Actor.flags
 lda count
""")
        self.assertEqual(syms['Actor.y'], 2)
        self.assertEqual(syms['Actor.SIZE'], 5)
        self.assertEqual(syms['count'], 0x114)
        self.assertEqual(out, bytes([0xAD, 0x04, 0x01, 0xAD, 0x14, 0x01]))

    def test_macro(self):
        out, _ = asm(""".macro store val, addr
 lda #\\val
 sta \\addr
@m\\@:
.endm
.org $8000
glob:
 store 1, $10
 store 2, $11
""")
        self.assertEqual(out, bytes([0xA9, 1, 0x85, 0x10, 0xA9, 2, 0x85, 0x11]))

    def test_conditionals(self):
        out, _ = asm("""DEBUG = 1
.org $8000
.if DEBUG
 .db 1
.else
 .db 2
.endif
.ifdef NOPE
 .db 3
.elif 1
 .db 4
.endif
.ifndef NOPE
 .if 0
  .db 5
 .else
  .db 6
 .endif
.endif
""")
        self.assertEqual(out, bytes([1, 4, 6]))

    def test_include_incbin(self):
        out, _ = asm(""".org $8000
.include "inc.asm"
.incbin "data.bin", 1, 2
""", files={'inc.asm': ' .db $42\n', 'data.bin': b'\x01\x02\x03\x04'})
        self.assertEqual(out, b'\x42\x02\x03')

    def test_assert(self):
        with self.assertRaises(AsmError):
            asm(".org $8000\n.assert 1 == 2, \"nope\"\n")
        asm(".org $8000\n.assert 2 == 2\n")


class TestLoROM(unittest.TestCase):
    def test_mapping(self):
        out, _ = asm(""".org $808000
 .db 1
.org $818000
 .db 2
.org $80FFFF
 .db 3
""", mapping='lorom', size=0x20000)
        self.assertEqual(len(out), 0x20000)
        self.assertEqual(out[0], 1)
        self.assertEqual(out[0x8000], 2)
        self.assertEqual(out[0x7FFF], 3)

    def test_bank_overflow(self):
        with self.assertRaises(AsmError):
            asm(".org $80FFFF\n .dw 1\n", mapping='lorom')

    def test_overlap(self):
        with self.assertRaises(AsmError):
            asm(".org $808000\n .db 1\n.org $808000\n .db 2\n", mapping='lorom')

    def test_checksum(self):
        out, _ = asm(".org $808000\n .db 1,2,3\n", mapping='lorom', size=0x20000)
        rom = fix_lorom_checksum(out)
        chk = rom[0x7FDE] | rom[0x7FDF] << 8
        cpl = rom[0x7FDC] | rom[0x7FDD] << 8
        self.assertEqual(chk ^ cpl, 0xFFFF)
        self.assertEqual(sum(rom) & 0xFFFF, chk)


class TestSPC(unittest.TestCase):
    def test_program(self):
        out, _ = asm(""".cpu spc700
.org $0200
start:
 mov a,#$00
 mov x,#$ef
 mov sp,x
loop:
 mov $f4,a
 inc a
 cmp a,#$10
 bne loop
 mov !$1234,a
 mov a,!$00f4
 set1 $20.3
 bbc $20.3,start
 jmp !start
""", base=0x200)
        self.assertEqual(out, bytes([0xE8, 0x00, 0xCD, 0xEF, 0xBD,
                                     0xC4, 0xF4, 0xBC, 0x68, 0x10, 0xD0, 0xF9,
                                     0xC5, 0x34, 0x12, 0xE5, 0xF4, 0x00,
                                     0x62, 0x20, 0x73, 0x20, 0xE9, 0x5F, 0x00, 0x02]))


if __name__ == '__main__':
    unittest.main()


class TestDbank(unittest.TestCase):
    def test_dbank_check(self):
        src = """.dbank $80
.org $818000
 lda table,y
 rts
table: .db 1
"""
        with self.assertRaises(AsmError):
            asm(src, mapping='lorom')
        # RAM in a system bank is fine, as is long addressing
        asm(""".dbank $80
.org $818000
 lda $0100,y
 lda table,x
 rts
table: .db 1
""", mapping='lorom')
