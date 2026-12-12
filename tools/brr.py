#!/usr/bin/env python3
"""BRR (Bit Rate Reduction) encoder/decoder for the SNES S-DSP.

The decoder is bit-exact with the hardware (mirrors blargg's SPC_DSP). The encoder
searches all 4 filters x 13 shifts per 16-sample block, quantising each sample
against the exact decoder so error never accumulates.

    brr.py in.wav out.brr [--loop N]      (N = loop start sample, multiple of 16)
"""

import argparse
import struct
import sys
import wave


def clamp16(v):
    return -32768 if v < -32768 else (32767 if v > 32767 else v)


def to_i16(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def decode_sample(nib, shift, filt, p1, p2raw):
    """Decode one nibble (signed 4-bit). p1 = last output, p2raw = output before that."""
    s = (nib << shift) >> 1
    if shift >= 13:
        s = -0x800 if nib < 0 else 0
    p2 = p2raw >> 1
    if filt >= 2:
        s += p1
        s -= p2
        if filt == 2:
            s += p2 >> 4
            s += (p1 * -3) >> 6
        else:
            s += (p1 * -13) >> 7
            s += (p2 * 3) >> 4
    elif filt == 1:
        s += p1 >> 1
        s += (-p1) >> 5
    s = clamp16(s)
    return to_i16(s * 2)


def decode(data, prev=(0, 0)):
    """Decode BRR bytes (ignores loop flags, decodes linearly). Returns list of int16."""
    out = []
    p1, p2 = prev
    for b in range(0, len(data) - 8, 9) if len(data) % 9 == 0 else ():
        pass
    for b in range(0, len(data), 9):
        hdr = data[b]
        shift = hdr >> 4
        filt = (hdr >> 2) & 3
        for i in range(8):
            byte = data[b + 1 + i]
            for nib in (byte >> 4, byte & 0xF):
                n = nib - 16 if nib & 8 else nib
                s = decode_sample(n, shift, filt, p1, p2)
                p2, p1 = p1, s
                out.append(s)
        if hdr & 1:
            break
    return out


def _encode_block(block, p1, p2, filters):
    best = None
    for filt in filters:
        for shift in range(13):
            err = 0
            q1, q2 = p1, p2
            nibs = []
            for x in block:
                # predicted value with nibble 0
                base = decode_sample(0, shift, filt, q1, q2)
                # estimate nibble: decoded ~ base + ((n << shift) >> 1) * 2 = base + n << shift
                if shift == 0:
                    est = 0
                else:
                    est = int(round((x - base) / (1 << shift)))
                bn, bs, be = None, None, None
                for n in (est - 1, est, est + 1):
                    if n < -8:
                        n = -8
                    elif n > 7:
                        n = 7
                    s = decode_sample(n, shift, filt, q1, q2)
                    e = (s - x) * (s - x)
                    if be is None or e < be:
                        bn, bs, be = n, s, e
                if shift == 0:
                    for n in range(-8, 8):
                        s = decode_sample(n, shift, filt, q1, q2)
                        e = (s - x) * (s - x)
                        if e < be:
                            bn, bs, be = n, s, e
                err += be
                if best is not None and err >= best[0]:
                    break
                nibs.append(bn)
                q2, q1 = q1, bs
            else:
                if best is None or err < best[0]:
                    best = (err, filt, shift, nibs, q1, q2)
    return best


def encode(samples, loop_start=None):
    """Encode a list of int16 samples to BRR bytes. Pads to a multiple of 16.
    If loop_start is given (multiple of 16), the last block gets the loop flag."""
    samples = [clamp16(int(s)) for s in samples]
    if len(samples) % 16:
        samples += [0] * (16 - len(samples) % 16)
    if loop_start is not None and loop_start % 16:
        raise ValueError('loop start must be a multiple of 16')
    nblocks = len(samples) // 16
    out = bytearray()
    p1 = p2 = 0
    for bi in range(nblocks):
        block = samples[bi * 16:(bi + 1) * 16]
        filters = (0,) if bi == 0 or (loop_start is not None and bi * 16 == loop_start) else (0, 1, 2, 3)
        err, filt, shift, nibs, p1, p2 = _encode_block(block, p1, p2, filters)
        hdr = (shift << 4) | (filt << 2)
        if bi == nblocks - 1:
            hdr |= 1
            if loop_start is not None:
                hdr |= 2
        out.append(hdr)
        for i in range(0, 16, 2):
            out.append(((nibs[i] & 0xF) << 4) | (nibs[i + 1] & 0xF))
    return bytes(out)


def read_wav(path):
    with wave.open(path, 'rb') as w:
        ch = w.getnchannels()
        sw = w.getsampwidth()
        rate = w.getframerate()
        raw = w.readframes(w.getnframes())
    if sw != 2:
        raise ValueError('only 16-bit WAV supported')
    vals = struct.unpack(f'<{len(raw) // 2}h', raw)
    if ch > 1:
        vals = [sum(vals[i:i + ch]) // ch for i in range(0, len(vals), ch)]
    return list(vals), rate


def write_wav(path, samples, rate=32000):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(struct.pack(f'<{len(samples)}h', *samples))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input')
    ap.add_argument('output')
    ap.add_argument('--loop', type=int, default=None)
    a = ap.parse_args()
    s, _ = read_wav(a.input)
    data = encode(s, a.loop)
    with open(a.output, 'wb') as f:
        f.write(data)
    print(f'{len(s)} samples -> {len(data)} bytes')


if __name__ == '__main__':
    sys.exit(main())
