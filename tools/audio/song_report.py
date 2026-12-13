#!/usr/bin/env python3
"""Render songs through the emulator and measure them (we can't listen).

    python3 tools/audio/song_report.py [--secs 120] [--wav DIR] abbey crypt ...

Patches the title screen's `lda #SONG_TITLE` to play each song, renders it,
and prints loudness (RMS, dBFS), the longest near-silent stretch and the
loudness per 4 s window. Use it after writing or changing a song: look for
dead air (silence inside a phrase) and for big level jumps between songs that
follow each other in play (field -> battle should be about +4-6 dB).
Needs a fresh `python3 tools/build.py`.
"""
import argparse, json, math, os, re, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'emu'))


def song_ids():
    ids = {}
    for line in open(os.path.join(ROOT, 'build', 'audio', 'audio.inc')):
        m = re.match(r'SONG_(\w+) = (\d+)', line)
        if m:
            ids[m.group(1).lower()] = int(m.group(2))
    return ids


def title_patch_offset(rom, ids):
    sym = json.load(open(os.path.join(ROOT, 'build', 'lantern.sym')))
    target = sym['SpcPlaySong']
    pat = bytes([0xA9, ids['title'], 0x00, 0x22]) + struct.pack('<I', target)[:3]
    off = rom.find(pat)
    assert off >= 0 and rom.find(pat, off + 1) < 0, 'title song load not found exactly once'
    return off + 1


def measure(pcm, rate=32040):
    n = len(pcm) // 4
    samples = struct.unpack(f'<{n * 2}h', pcm[:n * 4])
    mono = [(samples[2 * i] + samples[2 * i + 1]) / 2 for i in range(n)]
    def rms(a):
        return math.sqrt(sum(x * x for x in a) / max(1, len(a)))
    first = next((i for i, x in enumerate(mono) if abs(x) > 200), n)
    body = mono[first:]
    half = rate // 2
    blocks = [rms(body[i:i + half]) for i in range(0, len(body) - half, half)]
    quiet = best = 0
    for b in blocks:
        quiet = quiet + 1 if b < 150 else 0
        best = max(best, quiet)
    total = rms(body)
    win = [rms(body[i:i + rate * 4]) for i in range(0, len(body) - rate * 4, rate * 4)]
    return dict(rms=total, db=20 * math.log10(max(total, 1) / 32768), intro=first / rate,
                silence=best / 2, windows=win)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('songs', nargs='*')
    ap.add_argument('--secs', type=int, default=120)
    ap.add_argument('--wav')
    a = ap.parse_args()
    from emu import Emulator
    ids = song_ids()
    rom = open(os.path.join(ROOT, 'build', 'lantern.sfc'), 'rb').read()
    off = title_patch_offset(rom, ids)
    tmp = '/tmp/song_report.sfc'
    for name in a.songs or [k for k in ids if k not in ('none', 'test')]:
        b = bytearray(rom); b[off] = ids[name]
        open(tmp, 'wb').write(b)
        e = Emulator(tmp)
        e.run(60 * a.secs)
        pcm = bytes(e.audio or b'')
        if a.wav:
            os.makedirs(a.wav, exist_ok=True)
            e.save_wav(os.path.join(a.wav, name + '.wav'))
        e.close()
        m = measure(pcm)
        w = ' '.join(f'{int(x / 100):d}' for x in m['windows'])
        print(f'{name:11s} {m["db"]:6.1f} dBFS  rms {m["rms"]:6.0f}  intro {m["intro"]:4.1f}s  '
              f'longest silence {m["silence"]:4.1f}s  | per 4s (x100): {w}', flush=True)


if __name__ == '__main__':
    main()
