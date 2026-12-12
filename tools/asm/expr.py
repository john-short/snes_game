"""Expression tokenizer and evaluator shared by the 65816 and SPC-700 assemblers.

Grammar (lowest to highest precedence):
    ||  &&  |  ^  &  == !=  < > <= >=  << >>  + -  * / %  unary(- ~ ! < > ^)
Numbers: $hex, 0xhex, %bin, 0bbin, decimal, 'c' (char).
'*' in operand position is the current program counter.
Functions: bank(x) lo(x) hi(x) word(x) defined(sym) min(a,b) max(a,b)
"""

import re


class AsmError(Exception):
    pass


class Unresolved(Exception):
    """Raised when an expression refers to a symbol not yet known."""

    def __init__(self, name):
        super().__init__(name)
        self.name = name


TOKEN_RE = re.compile(r"""
    (?P<ws>\s+)
  | (?P<hex>\$[0-9A-Fa-f]+|0[xX][0-9A-Fa-f]+)
  | (?P<bin>%[01_]+|0[bB][01_]+)
  | (?P<dec>[0-9]+)
  | (?P<chr>'(?:\\.|[^'\\])')
  | (?P<str>"(?:\\.|[^"\\])*")
  | (?P<anon>[-+]{1,4}(?=\s*(?:$|[),])))
  | (?P<ident>[A-Za-z_@][A-Za-z0-9_.@]*)
  | (?P<op><<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^~!<>(),])
""", re.X)


def unescape(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            n = s[i + 1]
            out.append({'n': '\n', 't': '\t', '0': '\0', '\\': '\\', '"': '"', "'": "'"}.get(n, n))
            i += 2
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def tokenize(text):
    pos = 0
    toks = []
    while pos < len(text):
        m = TOKEN_RE.match(text, pos)
        if not m:
            raise AsmError(f"bad character in expression: {text[pos:]!r}")
        pos = m.end()
        kind = m.lastgroup
        val = m.group(kind)
        if kind == 'ws':
            continue
        if kind == 'hex':
            toks.append(('num', int(val[1:] if val[0] == '$' else val[2:], 16)))
        elif kind == 'bin':
            toks.append(('num', int((val[1:] if val[0] == '%' else val[2:]).replace('_', ''), 2)))
        elif kind == 'dec':
            toks.append(('num', int(val)))
        elif kind == 'chr':
            toks.append(('num', ord(unescape(val[1:-1]))))
        elif kind == 'str':
            toks.append(('str', unescape(val[1:-1])))
        elif kind == 'anon':
            toks.append(('anon', val))
        elif kind == 'ident':
            toks.append(('ident', val))
        else:
            toks.append(('op', val))
    toks.append(('end', None))
    return toks


BINARY = {
    '||': 1, '&&': 2, '|': 3, '^': 4, '&': 5,
    '==': 6, '!=': 6, '<': 7, '>': 7, '<=': 7, '>=': 7,
    '<<': 8, '>>': 8, '+': 9, '-': 9, '*': 10, '/': 10, '%': 10,
}


class Parser:
    """Pratt parser producing a value directly. `ctx` supplies symbols."""

    def __init__(self, toks, ctx):
        self.toks = toks
        self.i = 0
        self.ctx = ctx

    def peek(self):
        return self.toks[self.i]

    def next(self):
        t = self.toks[self.i]
        self.i += 1
        return t

    def expect(self, op):
        t = self.next()
        if t != ('op', op):
            raise AsmError(f"expected '{op}' in expression")

    def parse(self, minprec=0):
        left = self.unary()
        while True:
            t = self.peek()
            if t[0] != 'op' or t[1] not in BINARY:
                break
            prec = BINARY[t[1]]
            if prec < minprec:
                break
            self.next()
            right = self.parse(prec + 1)
            left = self.apply(t[1], left, right)
        return left

    @staticmethod
    def apply(op, a, b):
        if op == '+': return a + b
        if op == '-': return a - b
        if op == '*': return a * b
        if op == '/':
            if b == 0: raise AsmError("division by zero")
            return int(a / b) if (a < 0) != (b < 0) else a // b
        if op == '%':
            if b == 0: raise AsmError("division by zero")
            return a % b
        if op == '<<': return a << b
        if op == '>>': return a >> b
        if op == '&': return a & b
        if op == '|': return a | b
        if op == '^': return a ^ b
        if op == '==': return int(a == b)
        if op == '!=': return int(a != b)
        if op == '<': return int(a < b)
        if op == '>': return int(a > b)
        if op == '<=': return int(a <= b)
        if op == '>=': return int(a >= b)
        if op == '&&': return int(bool(a) and bool(b))
        if op == '||': return int(bool(a) or bool(b))
        raise AsmError(f"bad operator {op}")

    def unary(self):
        t = self.next()
        kind, val = t
        if kind == 'num':
            return val
        if kind == 'str':
            if len(val) == 1:
                return ord(val)
            raise AsmError("string used in numeric expression")
        if kind == 'anon':
            return self.ctx.anon(val)
        if kind == 'ident':
            low = val.lower()
            if self.peek() == ('op', '(') and low in ('bank', 'lo', 'hi', 'word', 'defined', 'min', 'max'):
                self.next()
                if low == 'defined':
                    nt = self.next()
                    if nt[0] != 'ident':
                        raise AsmError("defined() needs a symbol name")
                    self.expect(')')
                    return int(self.ctx.is_defined(nt[1]))
                args = [self.parse()]
                while self.peek() == ('op', ','):
                    self.next()
                    args.append(self.parse())
                self.expect(')')
                x = args[0]
                if low == 'bank': return (x >> 16) & 0xFF
                if low == 'lo': return x & 0xFF
                if low == 'hi': return (x >> 8) & 0xFF
                if low == 'word': return x & 0xFFFF
                if low == 'min': return min(args)
                if low == 'max': return max(args)
            return self.ctx.symbol(val)
        if kind == 'op':
            if val == '(':
                v = self.parse()
                self.expect(')')
                return v
            if val == '-': return -self.unary()
            if val == '+': return self.unary()
            if val == '~': return ~self.unary()
            if val == '!': return int(not self.unary())
            if val == '<': return self.unary() & 0xFF
            if val == '>': return (self.unary() >> 8) & 0xFF
            if val == '^': return (self.unary() >> 16) & 0xFF
            if val == '*': return self.ctx.pc_value()
        raise AsmError(f"unexpected token {val!r} in expression")


def evaluate(text, ctx):
    toks = tokenize(text)
    p = Parser(toks, ctx)
    v = p.parse()
    if p.peek()[0] != 'end':
        raise AsmError(f"junk after expression: {text!r}")
    return v


def split_top(text, sep=','):
    """Split on `sep` at parenthesis/bracket depth 0, ignoring quoted strings."""
    parts = []
    depth = 0
    cur = []
    i = 0
    quote = None
    while i < len(text):
        c = text[i]
        if quote:
            cur.append(c)
            if c == '\\' and i + 1 < len(text):
                cur.append(text[i + 1])
                i += 1
            elif c == quote:
                quote = None
        elif c in '"\'':
            # a lone apostrophe that is not a char literal is unusual; treat as quote
            quote = c
            cur.append(c)
        elif c in '([':
            depth += 1
            cur.append(c)
        elif c in ')]':
            depth -= 1
            cur.append(c)
        elif c == sep and depth == 0:
            parts.append(''.join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    tail = ''.join(cur).strip()
    if tail or parts:
        parts.append(tail)
    return parts
