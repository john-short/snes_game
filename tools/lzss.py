"""LZSS for tileset tiles (tools/art/build_tilesets.py), decoded by LzTilesUpload
(src/field/map.asm) into a 16 KB WRAM buffer at $7FC000.

Stream: a control byte, then 8 tokens (bit n set = token n is a match).
Literal: one byte. Match: two bytes `lo`, `hi`: offset = (lo | (hi >> 4) << 8) + 1
(1-4096 back), length = (hi & 15) + 3 (3-18). A tileset is stored as chunks of at
most 16 KB, each compressed on its own (back-references never cross a chunk),
each preceded by its decoded length (a word); a zero word ends the list.
"""
def compress(data, win=4096, minm=3, maxm=18):
    out=bytearray(); i=0; n=len(data)
    # hash chains on 3-byte prefixes
    from collections import defaultdict
    heads=defaultdict(list)
    while i<n:
        ctl_pos=len(out); out.append(0); ctl=0
        for bit in range(8):
            if i>=n: break
            best=0; boff=0
            if i+minm<=n:
                key=bytes(data[i:i+3])
                cand=heads.get(key,[])
                for j in reversed(cand[-64:]):
                    if i-j>win: break
                    l=0
                    while l<maxm and i+l<n and data[j+l]==data[i+l]: l+=1
                    if l>best: best=l; boff=i-j
                    if l==maxm: break
            if best>=minm:
                ctl|=1<<bit
                out.append(((boff-1)&0xFF)); out.append((((boff-1)>>8)<<4)|(best-minm))
                for k in range(best):
                    if i+k+3<=n: heads[bytes(data[i+k:i+k+3])].append(i+k)
                i+=best
            else:
                out.append(data[i])
                if i+3<=n: heads[bytes(data[i:i+3])].append(i)
                i+=1
        out[ctl_pos]=ctl
    return bytes(out)
def decompress(src, n):
    out=bytearray(); p=0
    while len(out)<n:
        ctl=src[p]; p+=1
        for bit in range(8):
            if len(out)>=n: break
            if ctl&(1<<bit):
                a=src[p]; b=src[p+1]; p+=2
                off=(a|((b>>4)<<8))+1; l=(b&15)+3
                for k in range(l): out.append(out[-off])
            else:
                out.append(src[p]); p+=1
    return bytes(out)


CHUNK = 16384


def pack_tiles(data):
    """The chunked form LzTilesUpload reads."""
    out = bytearray()
    for k in range(0, len(data), CHUNK):
        ch = data[k:k + CHUNK]
        c = compress(ch)
        assert decompress(c, len(ch)) == ch
        out += len(ch).to_bytes(2, 'little') + c
    out += b'\0\0'
    return bytes(out)
