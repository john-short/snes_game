"""script.asm hard-codes a few opcode numbers that scriptc.OPS defines."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import scriptc  # noqa: E402


def test_opbattle_peek_opcodes():
    src = open(os.path.join(ROOT, 'src', 'field', 'script.asm')).read()
    assert int(re.search(r'(?m)^OP_MUSIC = (\d+)', src).group(1)) == scriptc.OP['music']
    assert scriptc.OP['setflag'] == 3 and scriptc.OP['clrflag'] == 4
    # the ScrOps table lists handlers in OPS order
    table = re.search(r'ScrOps:\n(.*?)ScrOpsEnd', src, re.S).group(1)
    names = re.findall(r'Op\w+', table)
    assert names[scriptc.OP['music']] == 'OpMusic'
