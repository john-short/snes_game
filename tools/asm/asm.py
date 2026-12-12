#!/usr/bin/env python3
"""Multi-pass assembler for the WDC 65C816 and Sony SPC-700.

Usage:
  asm.py main.asm -o out.sfc [--map lorom|raw] [--base N] [--size 2M]
         [--sym out.sym] [--list out.lst] [--fix-checksum] [-I dir] [-D NAME=val]

Source syntax summary
  label:            global label           @name:   local to last global label
  -  / +            anonymous labels (reference as -, --, +, ++)
  NAME = expr       constant
  lda.b/.w/.l       force dp/absolute/long (or 8/16-bit immediate)
  .cpu 65816|spc700 .org addr .a8 .a16 .i8 .i16 .ai8 .ai16
  .db .dw .dl .dd   data (strings allowed in .db)   .ascii "txt"
  .fill n[,v] .res n .align n[,v] .incbin "f"[,off[,len]] .include "f"
  .macro name a,b ... \\a \\b \\@ ... .endm
  .if/.elif/.else/.endif .ifdef/.ifndef
  .virtual addr ... .endv     (reserve space without emitting)
  .struct Name ... .ends      (fields become Name.field, plus Name.SIZE)
  .assert expr[,"msg"]  .error "msg"  .warning "msg"  .print expr
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from expr import AsmError, Unresolved, evaluate, split_top, unescape  # noqa: E402
import cpu65816  # noqa: E402
import spc700  # noqa: E402

LABEL_RE = re.compile(r'^\s*([A-Za-z_@][A-Za-z0-9_.@]*):(?!:)')
ANON_RE = re.compile(r'^\s*(-+|\++)(?=\s|$)')
CONST_RE = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_.]*)\s*(?:=|\.equ\b|equ\b)\s*(.+)$', re.I)
WORD_RE = re.compile(r'^\s*(\S+)\s*(.*)$')


def strip_comment(line):
    out = []
    quote = None
    i = 0
    while i < len(line):
        c = line[i]
        if quote:
            out.append(c)
            if c == '\\' and i + 1 < len(line):
                out.append(line[i + 1])
                i += 1
            elif c == quote:
                quote = None
        elif c == '"':
            quote = c
            out.append(c)
        elif c == "'" and i + 2 < len(line) and (line[i + 2] == "'" or (line[i + 1] == '\\' and i + 3 < len(line) and line[i + 3] == "'")):
            # character literal
            n = 3 if line[i + 2] == "'" else 4
            out.append(line[i:i + n])
            i += n
            continue
        elif c == ';':
            break
        else:
            out.append(c)
        i += 1
    return ''.join(out).rstrip()


class Macro:
    def __init__(self, name, params, body, file, line):
        self.name = name
        self.params = params
        self.body = body  # list of (file, lineno, text)
        self.file = file
        self.line = line


class Assembler:
    def __init__(self, mapping='lorom', base=0, size=None, include_paths=(), defines=None):
        self.mapping = mapping
        self.base = base
        self.size = size
        self.include_paths = list(include_paths)
        self.defines = dict(defines or {})
        self.file_cache = {}
        self.prev = {}
        self.sizes_prev = {}
        self.listing = None
        self.warnings = []

    # ---------------- file handling ----------------
    def find_file(self, name, cur_file):
        cands = []
        if cur_file:
            cands.append(os.path.join(os.path.dirname(cur_file), name))
        cands += [os.path.join(p, name) for p in self.include_paths]
        cands.append(name)
        for c in cands:
            if os.path.isfile(c):
                return os.path.normpath(c)
        raise AsmError(f"file not found: {name}")

    def load(self, path):
        if path not in self.file_cache:
            with open(path, encoding='utf-8') as f:
                self.file_cache[path] = [(path, i + 1, l.rstrip('\n')) for i, l in enumerate(f)]
        return self.file_cache[path]

    # ---------------- symbol access (used by expr) ----------------
    def full_name(self, name):
        if name.startswith('@'):
            return (self.scope or '') + name
        return name

    def symbol(self, name):
        if name in self.cur_locals_alias:
            name = self.cur_locals_alias[name]
        fn = self.full_name(name)
        if fn in self.cur:
            return self.cur[fn]
        if fn in self.prev:
            self.used_prev = True
            return self.prev[fn]
        if fn in self.defines:
            return self.defines[fn]
        self.unresolved.add(fn)
        raise Unresolved(fn)

    def is_defined(self, name):
        fn = self.full_name(name)
        return fn in self.cur or fn in self.defines

    def pc_value(self):
        if self.pc is None:
            raise AsmError("no .org set")
        return self.pc

    def anon(self, tok):
        # Anonymous labels (asar style): each run of '-' or '+' is its own label
        # family. A '-'-family reference names the nearest preceding label of
        # that family, a '+'-family reference the nearest following one.
        fam = 'm' if tok[0] == '-' else 'p'
        cnt = self.anon_counts.get(tok, 0)
        if fam == 'm':
            key = f'__anon{fam}{len(tok)}_{cnt - 1}'
        else:
            key = f'__anon{fam}{len(tok)}_{cnt}'
        if key in self.cur:
            return self.cur[key]
        if key in self.prev:
            return self.prev[key]
        self.unresolved.add(key)
        raise Unresolved(key)

    def eval(self, text):
        self.value_known = True
        try:
            v = evaluate(text, self)
        except Unresolved:
            self.value_known = False
            self.pass_unresolved = True
            return 0
        return v

    def eval_strict(self, text):
        """Evaluate; value must be resolvable right now (for .org, .fill counts...)."""
        v = self.eval(text)
        if not self.value_known:
            raise AsmError(f"expression must be resolvable here: {text}")
        return v

    def error(self, msg):
        self.pass_errors.append((self.loc, msg))

    def record_size(self, w):
        self.sizes_cur[self.site] = w

    def size_guess(self):
        return self.sizes_prev.get(self.site)

    def track_rep_sep(self, mn, v):
        if not self.smart:
            return
        if v & 0x20:
            self.a8 = (mn == 'sep')
        if v & 0x10:
            self.i8 = (mn == 'sep')

    def num(self, v, size, signed_ok=True):
        if self.value_known:
            lo = -(1 << (8 * size - 1)) if signed_ok else 0
            hi = (1 << (8 * size)) - 1
            if not lo <= v <= hi:
                self.error(f"value {v:#x} does not fit in {size} byte(s)")
        return bytes((v >> (8 * i)) & 0xFF for i in range(size))

    # ---------------- definitions ----------------
    def define(self, name, value, is_label=False):
        in_struct = self.struct is not None and is_label
        if in_struct:
            name = f'{self.struct}.{name}'
        fn = name if in_struct else self.full_name(name)
        if fn in self.cur:
            raise AsmError(f"symbol redefined: {fn}")
        self.cur[fn] = value
        if is_label and not name.startswith('@') and not in_struct:
            self.scope = fn

    # ---------------- output ----------------
    def offset_of(self, addr):
        if self.mapping == 'lorom':
            if (addr & 0xFFFF) < 0x8000:
                raise AsmError(f"address {addr:06X} is not in LoROM space")
            return ((addr >> 16) & 0x7F) * 0x8000 + (addr & 0x7FFF)
        return addr - self.base

    def emit(self, data):
        if not data:
            return
        if self.pc is None:
            raise AsmError("no .org before data/code")
        n = len(data)
        if self.virtual or self.struct is not None:
            if any(data):
                raise AsmError("cannot emit data inside .virtual/.struct (use .res)")
            self.pc += n
            return
        if self.mapping == 'lorom':
            if (self.pc & 0xFFFF) + n > 0x10000:
                raise AsmError(f"bank overflow at {self.pc:06X}")
        off = self.offset_of(self.pc)
        if off < 0:
            raise AsmError(f"address {self.pc:X} below base")
        end = off + n
        if end > len(self.out):
            if self.size and end > self.size:
                raise AsmError(f"output exceeds ROM size at {self.pc:06X}")
            grow = end - len(self.out)
            self.out.extend(b'\x00' * grow)
            self.written.extend(b'\x00' * grow)
        for i in range(n):
            if self.written[off + i]:
                raise AsmError(f"overlapping output at {self.pc + i:06X}")
            self.written[off + i] = 1
        self.out[off:end] = data
        if self.listing is not None and self.final_candidate:
            self.list_entries.append((self.pc, bytes(data), self.loc))
        self.pc += n

    # ---------------- passes ----------------
    def assemble(self, path):
        path = os.path.normpath(path)
        for passno in range(1, 30):
            self.cur = {}
            self.sizes_cur = {}
            self.unresolved = set()
            self.pass_unresolved = False
            self.pass_errors = []
            self.used_prev = False
            self.pc = None
            self.cpu = '65816'
            self.a8 = True
            self.i8 = True
            self.smart = True
            self.dbank = None
            self.scope = None
            self.virtual = False
            self.virtual_saved = None
            self.struct = None
            self.struct_saved = None
            self.anon_counts = {}
            self.site = 0
            self.macros = {}
            self.macro_counter = 0
            self.cur_locals_alias = {}
            self.out = bytearray()
            self.written = bytearray()
            self.list_entries = []
            self.final_candidate = True
            self.loc = (path, 0, '')
            self.prints = []
            self.run_file(path, None)
            stable = (self.cur == self.prev and self.sizes_cur == self.sizes_prev)
            self.prev = self.cur
            self.sizes_prev = self.sizes_cur
            if stable and not self.pass_unresolved:
                if self.pass_errors:
                    (f, ln, txt), msg = self.pass_errors[0]
                    raise AsmError(f"{f}:{ln}: {msg}\n    {txt.strip()}")
                if self.size and len(self.out) < self.size:
                    pad = self.size - len(self.out)
                    self.out.extend(b'\x00' * pad)
                for p in self.prints:
                    print(p)
                return bytes(self.out)
            if stable and self.pass_unresolved:
                names = ', '.join(sorted(self.unresolved)[:20])
                raise AsmError(f"undefined symbol(s): {names}")
        raise AsmError("assembly did not converge")

    def run_file(self, path, from_file):
        lines = self.load(path)
        self.run_lines(lines)

    def run_lines(self, lines):
        cond = []  # stack of [active, taken, parent_active]
        i = 0
        n = len(lines)
        while i < n:
            f, ln, raw = lines[i]
            i += 1
            self.loc = (f, ln, raw)
            text = strip_comment(raw)
            if not text.strip():
                continue
            active = all(c[0] for c in cond)
            word = text.strip().split(None, 1)[0].lower()
            # conditional assembly (processed even when inactive)
            if word in ('.if', '.ifdef', '.ifndef'):
                if not active:
                    cond.append([False, True, False])
                    continue
                arg = text.strip()[len(word):].strip()
                try:
                    if word == '.if':
                        v = bool(self.eval_strict(arg))
                    elif word == '.ifdef':
                        v = self.is_defined(arg)
                    else:
                        v = not self.is_defined(arg)
                except AsmError as e:
                    raise AsmError(f"{f}:{ln}: {e}")
                cond.append([v, v, True])
                continue
            if word == '.elif':
                if not cond:
                    raise AsmError(f"{f}:{ln}: .elif without .if")
                c = cond[-1]
                if c[1] or not c[2]:
                    c[0] = False
                else:
                    v = bool(self.eval_strict(text.strip()[5:].strip()))
                    c[0] = v
                    c[1] = v
                continue
            if word == '.else':
                if not cond:
                    raise AsmError(f"{f}:{ln}: .else without .if")
                c = cond[-1]
                c[0] = (not c[1]) and c[2]
                c[1] = True
                continue
            if word == '.endif':
                if not cond:
                    raise AsmError(f"{f}:{ln}: .endif without .if")
                cond.pop()
                continue
            if word == '.macro':
                # collect body
                parts = text.strip()[6:].strip()
                m = re.match(r'([A-Za-z_][\w.]*)\s*(.*)$', parts)
                if not m:
                    raise AsmError(f"{f}:{ln}: bad .macro")
                name = m.group(1).lower()
                params = [p.strip() for p in m.group(2).split(',')] if m.group(2).strip() else []
                body = []
                depth = 1
                while i < n:
                    bl = lines[i]
                    i += 1
                    w = strip_comment(bl[2]).strip().split(None, 1)
                    w = w[0].lower() if w else ''
                    if w == '.macro':
                        depth += 1
                    elif w == '.endm':
                        depth -= 1
                        if depth == 0:
                            break
                    body.append(bl)
                else:
                    raise AsmError(f"{f}:{ln}: unterminated .macro")
                if active:
                    self.macros[name] = Macro(name, params, body, f, ln)
                continue
            if not active:
                continue
            try:
                self.statement(text)
            except Unresolved as e:  # should not escape eval, but be safe
                raise AsmError(f"{f}:{ln}: unresolved {e.name}")
            except AsmError as e:
                msg = str(e)
                if re.match(r'^\S+:\d+: ', msg):
                    raise
                raise AsmError(f"{f}:{ln}: {msg}\n    {raw.strip()}")
        if cond:
            raise AsmError(f"unterminated .if in {lines[-1][0] if lines else '?'}")

    # ---------------- statements ----------------
    def statement(self, text):
        # labels
        while True:
            m = LABEL_RE.match(text)
            if m:
                name = m.group(1)
                if self.pc is None:
                    raise AsmError("label before .org")
                self.define(name, self.pc, is_label=True)
                text = text[m.end():]
                continue
            m = ANON_RE.match(text)
            if m:
                if self.pc is None:
                    raise AsmError("label before .org")
                tok = m.group(1)
                fam = 'm' if tok[0] == '-' else 'p'
                cnt = self.anon_counts.get(tok, 0)
                self.cur[f'__anon{fam}{len(tok)}_{cnt}'] = self.pc
                self.anon_counts[tok] = cnt + 1
                text = text[m.end():]
                continue
            break
        if not text.strip():
            return
        m = CONST_RE.match(text)
        if m and not text.strip().startswith('.'):
            name, e = m.group(1), m.group(2)
            v = self.eval(e)
            if self.value_known:
                self.define(name, v)
            return
        m = WORD_RE.match(text)
        word, rest = m.group(1), m.group(2).strip()
        lw = word.lower()
        if lw.startswith('.'):
            return self.directive(lw, rest)
        if lw in self.macros:
            return self.expand_macro(self.macros[lw], rest)
        mn, suffix = lw, None
        if '.' in lw:
            base, suf = lw.rsplit('.', 1)
            if suf in ('b', 'w', 'l'):
                mn, suffix = base, suf
        if self.pc is None:
            raise AsmError("instruction before .org")
        self.site += 1
        if self.cpu == '65816':
            if not cpu65816.is_mnemonic(mn):
                raise AsmError(f"unknown instruction or macro: {word}")
            data = cpu65816.encode(self, mn, suffix, rest)
        else:
            if not spc700.is_mnemonic(mn):
                raise AsmError(f"unknown instruction or macro: {word}")
            data = spc700.encode(self, mn, suffix, rest)
        self.emit(data)

    def expand_macro(self, mac, rest):
        args = split_top(rest) if rest.strip() else []
        if len(args) > len(mac.params):
            raise AsmError(f"too many arguments to macro {mac.name}")
        args += [''] * (len(mac.params) - len(args))
        self.macro_counter += 1
        uid = str(self.macro_counter)
        body = []
        # replace longest param names first
        order = sorted(range(len(mac.params)), key=lambda k: -len(mac.params[k]))
        for (f, ln, t) in mac.body:
            for k in order:
                t = t.replace('\\' + mac.params[k], args[k])
            t = t.replace('\\@', uid)
            body.append((f, ln, t))
        saved_loc = self.loc
        self.run_lines(body)
        self.loc = saved_loc

    def data_items(self, rest, size):
        out = bytearray()
        for item in split_top(rest):
            if item.startswith('"'):
                if size != 1:
                    raise AsmError("strings only allowed in .db")
                out += unescape(item[1:-1]).encode('latin-1')
            else:
                v = self.eval(item)
                if size == 2 and 0 <= v <= 0xFFFFFF:
                    v &= 0xFFFF  # addresses: .dw takes the low 16 bits
                out += self.num(v, size)
        self.emit(bytes(out))

    def directive(self, d, rest):
        if d == '.org':
            v = self.eval_strict(rest)
            if self.virtual:
                raise AsmError(".org inside .virtual")
            self.pc = v
        elif d == '.cpu':
            c = rest.strip().lower()
            if c not in ('65816', 'spc700'):
                raise AsmError(f"unknown cpu {rest}")
            self.cpu = c
        elif d in ('.a8', '.a16', '.i8', '.i16', '.ai8', '.ai16'):
            if 'a' in d:
                self.a8 = d.endswith('8')
            if 'i' in d:
                self.i8 = d.endswith('8')
        elif d == '.dbank':
            self.dbank = self.eval_strict(rest) if rest.strip().lower() != 'none' else None
        elif d == '.smart':
            self.smart = rest.strip().lower() not in ('off', '0')
        elif d in ('.db', '.byte'):
            self.data_items(rest, 1)
        elif d in ('.dw', '.word', '.addr'):
            self.data_items(rest, 2)
        elif d in ('.dl', '.long', '.faraddr'):
            self.data_items(rest, 3)
        elif d in ('.dd', '.dword'):
            self.data_items(rest, 4)
        elif d == '.ascii':
            self.data_items(rest, 1)
        elif d == '.fill':
            parts = split_top(rest)
            cnt = self.eval_strict(parts[0])
            v = self.eval(parts[1]) if len(parts) > 1 else 0
            self.emit(bytes([v & 0xFF]) * cnt)
        elif d == '.res':
            cnt = self.eval_strict(rest)
            self.emit(b'\x00' * cnt)
        elif d == '.align':
            parts = split_top(rest)
            a = self.eval_strict(parts[0])
            v = self.eval(parts[1]) if len(parts) > 1 else 0
            pad = (-self.pc) % a
            self.emit(bytes([v & 0xFF]) * pad)
        elif d == '.incbin':
            parts = split_top(rest)
            name = unescape(parts[0].strip()[1:-1])
            path = self.find_file(name, self.loc[0])
            with open(path, 'rb') as fh:
                data = fh.read()
            off = self.eval_strict(parts[1]) if len(parts) > 1 else 0
            ln = self.eval_strict(parts[2]) if len(parts) > 2 else len(data) - off
            self.emit(data[off:off + ln])
        elif d == '.include':
            name = unescape(rest.strip()[1:-1])
            path = self.find_file(name, self.loc[0])
            saved = self.loc
            self.run_file(path, self.loc[0])
            self.loc = saved
        elif d in ('.virtual', '.enum'):
            if self.virtual:
                raise AsmError("nested .virtual")
            self.virtual_saved = self.pc
            self.virtual = True
            self.pc = self.eval_strict(rest)
        elif d in ('.endv', '.ende'):
            if not self.virtual:
                raise AsmError(".endv without .virtual")
            self.virtual = False
            self.pc = self.virtual_saved
        elif d == '.struct':
            if self.struct is not None:
                raise AsmError("nested .struct")
            self.struct = rest.strip()
            self.struct_saved = (self.pc, self.scope)
            self.pc = 0
        elif d == '.ends':
            if self.struct is None:
                raise AsmError(".ends without .struct")
            name = self.struct
            size = self.pc
            self.struct = None
            self.cur[f'{name}.SIZE'] = size
            self.pc, self.scope = self.struct_saved
        elif d == '.assert':
            parts = split_top(rest)
            v = self.eval(parts[0])
            if self.value_known and not v:
                msg = unescape(parts[1][1:-1]) if len(parts) > 1 else parts[0]
                self.error(f"assertion failed: {msg}")
        elif d == '.error':
            raise AsmError(unescape(rest.strip()[1:-1]))
        elif d == '.warning':
            self.warnings.append(f"{self.loc[0]}:{self.loc[1]}: {unescape(rest.strip()[1:-1])}")
        elif d == '.print':
            parts = split_top(rest)
            out = []
            for p in parts:
                if p.startswith('"'):
                    out.append(unescape(p[1:-1]))
                else:
                    v = self.eval(p)
                    out.append(f'${v:X}')
            self.prints.append(''.join(out))
        else:
            raise AsmError(f"unknown directive {d}")


def fix_lorom_checksum(rom):
    rom = bytearray(rom)
    hdr = 0x7FC0
    rom[hdr + 0x1C:hdr + 0x20] = b'\xff\xff\x00\x00'
    s = sum(rom) & 0xFFFF
    rom[hdr + 0x1C] = (s ^ 0xFFFF) & 0xFF
    rom[hdr + 0x1D] = ((s ^ 0xFFFF) >> 8) & 0xFF
    rom[hdr + 0x1E] = s & 0xFF
    rom[hdr + 0x1F] = s >> 8
    return bytes(rom)


def parse_size(s):
    s = s.upper()
    mult = 1
    if s.endswith('K'):
        mult, s = 1024, s[:-1]
    elif s.endswith('M'):
        mult, s = 1024 * 1024, s[:-1]
    return int(s, 0) * mult


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source')
    ap.add_argument('-o', '--output', required=True)
    ap.add_argument('--map', default='lorom', choices=['lorom', 'raw'])
    ap.add_argument('--base', default='0')
    ap.add_argument('--size')
    ap.add_argument('--sym')
    ap.add_argument('--list')
    ap.add_argument('--fix-checksum', action='store_true')
    ap.add_argument('-I', dest='include', action='append', default=[])
    ap.add_argument('-D', dest='define', action='append', default=[])
    a = ap.parse_args(argv)
    defines = {}
    for d in a.define:
        k, _, v = d.partition('=')
        defines[k] = int(v, 0) if v else 1
    asm = Assembler(mapping=a.map, base=int(a.base, 0),
                    size=parse_size(a.size) if a.size else None,
                    include_paths=a.include, defines=defines)
    if a.list:
        asm.listing = True
    try:
        rom = asm.assemble(a.source)
    except AsmError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    for w in asm.warnings:
        print(f"warning: {w}", file=sys.stderr)
    if a.fix_checksum:
        rom = fix_lorom_checksum(rom)
    with open(a.output, 'wb') as f:
        f.write(rom)
    if a.sym:
        syms = {k: v for k, v in asm.prev.items() if not k.startswith('__anon')}
        with open(a.sym, 'w') as f:
            json.dump(syms, f, indent=0, sort_keys=True)
    if a.list:
        with open(a.list, 'w') as f:
            for pc, data, (fn, ln, txt) in asm.list_entries:
                hexs = ' '.join(f'{b:02X}' for b in data[:8])
                f.write(f"{pc:06X}  {hexs:<24} {os.path.basename(fn)}:{ln}  {txt.strip()}\n")
    return 0


if __name__ == '__main__':
    sys.exit(main())
