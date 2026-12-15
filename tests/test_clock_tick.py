"""Art r12 regression: the Deep Clock's tick wave (HDMA ch7 writing INIDISP) must never run through a fade or a
map load, or it lifts forced blank and LoadMap's tile DMA is lost (garbled pendulum shaft tiles)."""
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), '..')


def _body(path, label):
    src = open(os.path.join(ROOT, path)).read()
    m = re.search(r'^' + label + r':\n(.*?)(?=^\S)', src, re.S | re.M)
    assert m, f'{label} not found in {path}'
    return m.group(1)


def test_fadeout_stops_tick():
    assert 'jsl ClockTickOff' in _body('src/core/util.asm', 'FadeOut')


def test_enter_map_stops_tick_and_hdma():
    body = _body('src/field/field.asm', 'FieldEnterMap')
    assert 'jsl ClockTickOff' in body
    assert body.index('stz HDMAEN') < body.index('jsl LoadMap')
