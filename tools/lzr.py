"""LZR: an LZ4-style format for battle art (backdrops.py, enemy_gfx.py) and field tileset
tiles (build_tilesets.py), decoded by LzrUpload (src/battle/bt_backdrop.asm) with MVN block
moves, about 2.5x faster than the byte-by-byte LZSS it replaced, for about 3% more bytes.

A picture is a list of chunks, each decoded on its own into $7FC000 (at most CHUNK
bytes, so the 4-byte MVN stub at $7FFFF0 is never overwritten) and uploaded to VRAM:
    word decoded length (0 = end of list), then sequences until that many bytes are out.
A sequence:
    token byte: high nibble L = literal count, low nibble M = match length - MINM;
    a nibble of 15 is followed by extra bytes added to it (each 255 means another follows);
    L literal bytes;
    if the chunk is not complete yet: offset word (1-65535 back), match of M + MINM bytes.
A chunk ends right after the literals of the sequence that completes it (a chunk whose
last match ends it gets one more token, 0: no literals).
"""
import hashlib
import os
from collections import defaultdict

MINM = 4
CHUNK = 16368
DEPTH = 48
CACHE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'lzr_cache'))


def _ext(out, v):
    while v >= 255:
        out.append(255)
        v -= 255
    out.append(v)


def _parse(data):
    """Greedy with one step of lazy matching, hash chains on 3-byte prefixes."""
    n = len(data)
    heads = defaultdict(list)

    def best(i):
        if i + MINM > n:
            return 0, 0
        bl, bo = 0, 0
        for j in reversed(heads.get(data[i:i + 3], ())[-DEPTH:]):
            if bl and data[j + bl] != data[i + bl] if i + bl < n else False:
                continue                  # cannot beat the best so far
            l = 0
            while i + l < n and data[j + l] == data[i + l]:
                l += 1
            if l > bl:
                bl, bo = l, i - j
                if i + l == n:
                    break
        return bl, bo

    def add(i):
        if i + 3 <= n:
            heads[data[i:i + 3]].append(i)

    seqs, lit, i = [], bytearray(), 0
    while i < n:
        bl, bo = best(i)
        if bl >= MINM:
            add(i)
            bl2, _ = best(i + 1)
            if bl2 > bl + 1:              # a longer match one byte on: take this byte as a literal
                lit.append(data[i])
                i += 1
                continue
            seqs.append((bytes(lit), bl, bo))
            lit = bytearray()
            for k in range(1, bl):
                add(i + k)
            i += bl
        else:
            add(i)
            lit.append(data[i])
            i += 1
    seqs.append((bytes(lit), 0, 0))
    return seqs


def compress(data):
    data = bytes(data)
    out = bytearray()
    for lit, ml, off in _parse(data):
        if not ml and not lit and out:
            # the chunk ended on a match: one empty token closes it
            out.append(0)
            break
        L = len(lit)
        M = ml - MINM if ml else 0
        out.append((min(L, 15) << 4) | min(M, 15))
        if L >= 15:
            _ext(out, L - 15)
        out += lit
        if ml:
            out += off.to_bytes(2, 'little')
            if M >= 15:
                _ext(out, M - 15)
    return bytes(out)


def decompress(src, n):
    out = bytearray()
    p = 0
    while True:
        t = src[p]
        p += 1
        L, M = t >> 4, t & 15
        if L == 15:
            while True:
                b = src[p]
                p += 1
                L += b
                if b != 255:
                    break
        out += src[p:p + L]
        p += L
        if len(out) >= n:
            break
        off = src[p] | src[p + 1] << 8
        p += 2
        if M == 15:
            while True:
                b = src[p]
                p += 1
                M += b
                if b != 255:
                    break
        for _ in range(M + MINM):
            out.append(out[-off])
    assert len(out) == n
    return bytes(out), p


def pack(data):
    """The chunk list LzrUpload reads (cached in build/lzr_cache by content hash)."""
    data = bytes(data)
    key = hashlib.md5(data).hexdigest()
    path = os.path.join(CACHE, key + '.lzr')
    if os.path.exists(path):
        return open(path, 'rb').read()
    out = bytearray()
    for k in range(0, len(data), CHUNK):
        ch = data[k:k + CHUNK]
        c = compress(ch)
        dec, used = decompress(c, len(ch))
        assert dec == ch and used == len(c)
        out += len(ch).to_bytes(2, 'little') + c
    out += b'\0\0'
    os.makedirs(CACHE, exist_ok=True)
    open(path, 'wb').write(out)
    return bytes(out)
