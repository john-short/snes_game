"""Dialogue compression (tools/scriptc.py compress/decompress, mirrored by field/script.asm TextGetc)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import scriptc  # noqa: E402

SAMPLE = [
    '\x0e\x81Mira\x0fThe lantern is lit. The lantern is lit.\nThe sea is quiet.\x0cThe lantern sleeps.',
    '\x0e\x80Osk\x0fThe lantern? The sea? The tide is turning, and the lantern is lit.',
    'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
    'The tide is turning.\x0c\x0e\xffPell\x0fThe tide is turning!',
    '\x0e\x80Osk\x0fface bytes next to text that pairs: \x0e\x80Osk\x0fagain',
    'x',
]


def test_round_trip_and_smaller():
    rules, enc = scriptc.compress(SAMPLE)
    assert rules
    for s, e in zip(SAMPLE, enc):
        assert scriptc.decompress(rules, e) == s
        assert 0 not in e
    assert sum(map(len, enc)) + 2 * len(rules) < sum(map(len, SAMPLE))


def test_raw_bytes_never_paired():
    rules, enc = scriptc.compress(SAMPLE * 3)
    for a, b in rules.values():
        assert a not in scriptc.RAW_ONLY and b not in scriptc.RAW_ONLY
    for e in enc:                        # a page break is always followed by the raw next byte
        for i, c in enumerate(e[:-1]):
            if c == 0x0C:
                assert e[i + 1] == 0x0E or e[i + 1] not in scriptc.RAW_ONLY


def test_depth_fits_renderer_stack():
    rules, _ = scriptc.compress(['a' * 5000])
    depth = {}

    def d(c):
        if c not in rules:
            return 0
        if c not in depth:
            depth[c] = 1 + max(d(x) for x in rules[c])
        return depth[c]
    assert max(d(c) for c in rules) <= scriptc.MAX_DEPTH
    assert scriptc.MAX_DEPTH <= 16       # TEXT_DSTK in src/inc/game.inc
    assert set(rules) <= set(scriptc.CODES)


def test_face_byte_after_speaker_is_raw():
    """The byte after $0E is a face id ($80+id or $FF): compress must leave it raw so TextGetc can copy it."""
    rules, enc = scriptc.compress(SAMPLE * 3)
    for s, e in zip(SAMPLE * 3, enc):
        assert scriptc.decompress(rules, e) == s
        faces = [s[i + 1] for i, c in enumerate(s) if c == '\x0e']
        got = [e[i + 1] for i, c in enumerate(e) if c == 0x0E]
        assert got == [ord(f) for f in faces]
