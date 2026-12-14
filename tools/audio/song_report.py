#!/usr/bin/env python3
"""Render songs through the emulator and measure them (we can't listen).

    python3 tools/audio/song_report.py [--secs 120] [--wav DIR] [--spec DIR] abbey crypt ...
    python3 tools/audio/song_report.py --sfx [--wav DIR] [--spec DIR]     (every SFX in a row)

Patches the title screen's `lda #SONG_TITLE` to play each song, renders it and
prints, per song:
  dBFS / peak    RMS and peak level. Peaks above -1 dBFS leave no room for SFX.
  SHRILL         printed when over 2 % of the energy is above 8 kHz
  cent, >3k      spectral centroid (Hz) and % of energy above 3 kHz: the
                 brightness. Audio review r1 found 200-1,100 Hz and ~0 %; SNES
                 RPG field songs sit around 1.5-3 kHz.
  width          side/mid RMS: 0 = mono. Aim for 0.3+.
  dips           200 ms+ stretches more than 8 dB under the 2 s median around them:
                 the "every note goes silent for its last eighth" bug (review M1).
                 Anything listed is a hole in the music; times are printed.
  lra            loudness range: 95th minus 10th percentile of 3 s RMS, dB.
                 Audio review r2 M4: under ~3 dB means the song has no dynamics.
  clk a/b        clicks per minute (all / big over 0.05 FS) in the first 85 s: hard
                 steps whose HF burst ends within 2 ms (drum and bright attacks are
                 not counted). A voice keyed on at full level clicks (r2 M1, r3 M3).
  per 4s         loudness per 4 s window (x100 RMS).
  DARK           warning under a field song below 1.5 % above 3 kHz, or below a
                 700 Hz centroid with under 3 % above 3 kHz (r3 M1); a `; dark: why` line in the .mml opts out.
--spec writes a spectrogram PNG per song (PIL only). Needs a fresh build.
--tune runs the tuning check (tools/audio/tuning.py): every instrument's pitch in cents per octave,
pitch drift, inharmonicity and off-harmonic energy, measured in the emulator output; exit 1 past +-10 c.
"""
import argparse, json, math, os, re, struct, sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'emu'))
RATE = 32000          # samples per second of APU time (the core labels its stream 32040)


def song_ids():
    ids = {}
    for line in open(os.path.join(ROOT, 'build', 'audio', 'audio.inc')):
        m = re.match(r'SONG_(\w+) = (\d+)', line)
        if m:
            ids[m.group(1).lower()] = int(m.group(2))
    return ids


def sfx_ids():
    ids = {}
    for line in open(os.path.join(ROOT, 'build', 'audio', 'audio.inc')):
        m = re.match(r'SFX_(\w+) = (\d+)', line)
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


def to_array(pcm):
    n = len(pcm) // 4
    return np.frombuffer(pcm[:n * 4], dtype='<i2').reshape(-1, 2).astype(np.float64) / 32768


def measure(x, rate=RATE):
    m = x.mean(1)
    s = (x[:, 0] - x[:, 1]) / 2
    nz = np.nonzero(np.abs(m) > 200 / 32768)[0]
    first = int(nz[0]) if len(nz) else len(m)
    body, side = m[first:], s[first:]
    if len(body) < rate:
        return None
    rms = math.sqrt((body ** 2).mean())
    peak = np.abs(x[first:]).max()
    seg = body[:rate * 60]
    F = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / rate)
    cent = (F * f).sum() / F.sum()
    hi3 = F[f > 3000].sum() / F.sum() * 100
    hi8 = F[f > 8000].sum() / F.sum() * 100
    width = math.sqrt((side ** 2).mean() / max(1e-12, (body ** 2).mean()))
    hop = rate // 10
    r = np.array([math.sqrt((body[i:i + hop] ** 2).mean()) for i in range(0, len(body) - hop, hop)])
    rdb = 20 * np.log10(np.maximum(r, 1e-5))
    dips = []
    low = [rdb[i] < np.median(rdb[max(0, i - 10):i + 10]) - 8 and rdb[i] < 20 * math.log10(rms) - 6
           for i in range(len(rdb))]
    for i in range(1, len(low)):
        if low[i] and low[i - 1]:              # 200 ms or more: a hole, not a phrase breath
            t = round((first + (i - 1) * hop) / rate, 1)
            if not dips or t - dips[-1] > 0.5:
                dips.append(t)
    # hard steps: 2nd difference over 25x its local (20 ms block) median and over
    # 0.01 FS, merged within 50 ms; then sorted (audio review r3 M3): a click is an
    # isolated discontinuity whose high-frequency burst is over within 2 ms; a drum
    # or bright attack keeps its HF energy for 10 ms or more and is not counted.
    seg85 = body[:rate * 85]
    d2 = np.abs(np.diff(seg85, 2))
    blk = rate // 50
    nb = len(d2) // blk
    loc = np.repeat(np.median(d2[:nb * blk].reshape(nb, blk), axis=1), blk)
    d2 = d2[:nb * blk]
    hits = np.nonzero((d2 > 25 * np.maximum(loc, 2e-5)) & (d2 > 0.01))[0]
    hf = np.abs(np.diff(np.diff(seg85)))             # crude high-pass
    clk = []
    for i in hits:
        if clk and i - clk[-1] <= rate // 20:
            continue
        if i < 1600 or i + 656 > len(hf):
            continue
        base = np.median(hf[i - 1600:i - 160]) + 1e-6
        post = np.lib.stride_tricks.sliding_window_view(hf[i:i + 656], 16)
        above = np.nonzero(np.median(post, axis=1) > 4 * base)[0]
        burst = (above[-1] + 1) / rate * 1000 if len(above) else 0.0
        if burst < 2.0:
            clk.append(i)
    mins = max(len(d2) / rate / 60, 1e-6)
    big = sum(1 for i in clk if d2[i] > 0.05)
    # loudness range: 95th minus 10th percentile of 3 s RMS (dB). Under ~3 dB = no dynamics.
    w3 = [20 * math.log10(max(1e-6, math.sqrt((body[i:i + rate * 3] ** 2).mean())))
          for i in range(0, len(body) - rate * 3, rate)]
    lra = float(np.percentile(w3, 95) - np.percentile(w3, 10)) if w3 else 0.0
    win = [math.sqrt((body[i:i + rate * 4] ** 2).mean()) * 32768
           for i in range(0, len(body) - rate * 4, rate * 4)]
    import loudness
    return dict(lufs=loudness.lufs(x[first:], rate), db=20 * math.log10(max(rms, 1e-9)), peak=20 * math.log10(max(peak, 1e-9)),
                intro=first / rate, cent=cent, hi3=hi3, hi8=hi8, width=width, dips=dips, windows=win,
                clicks=len(clk) / mins, big=big / mins, lra=lra)


def spectrogram_png(x, path, title, rate=RATE, secs=60):
    from PIL import Image, ImageDraw
    m = x.mean(1)[:rate * secs]
    n, hopn = 2048, 512
    cols = max(1, (len(m) - n) // hopn)
    w = np.hanning(n)
    f = np.fft.rfftfreq(n, 1 / rate)
    # log frequency rows 40 Hz .. 16 kHz
    H = 256
    edges = np.geomspace(40, 16000, H + 1)
    idx = [np.nonzero((f >= edges[i]) & (f < edges[i + 1]))[0] for i in range(H)]
    img = np.zeros((H, cols))
    for c in range(cols):
        S = np.abs(np.fft.rfft(m[c * hopn:c * hopn + n] * w)) ** 2 * (4 / w.sum() ** 2) + 1e-14
        for r in range(H):
            ii = idx[r]
            v = S[ii].mean() if len(ii) else S[np.searchsorted(f, edges[r])]
            img[H - 1 - r, c] = 10 * math.log10(v)
    img = np.clip((img + 100) / 85, 0, 1)    # -100 .. -15 dBFS per bin
    rgb = np.stack([np.clip(img * 2.2 - 0.3, 0, 1), np.clip(img * 1.6 - 0.6, 0, 1), np.clip(img * 0.9 + 0.1 - img ** 3, 0, 1)], -1)
    im = Image.fromarray((rgb * 255).astype(np.uint8)).resize((min(1200, cols), H * 2))
    canvas = Image.new('RGB', (im.width + 40, im.height + 18), (0, 0, 0))
    canvas.paste(im, (40, 18))
    d = ImageDraw.Draw(canvas)
    d.text((42, 2), title, fill=(255, 255, 255))
    for hz in (100, 500, 1000, 3000, 8000):
        y = 18 + int((1 - math.log(hz / 40) / math.log(16000 / 40)) * im.height)
        d.text((2, y - 5), f'{hz // 1000}k' if hz >= 1000 else str(hz), fill=(180, 180, 180))
    canvas.save(path)


SHRILL_8K = 2.0   # % of a song's energy above 8 kHz (Veil/Mire audio review r2 P1)


def brightness_warning(name, mm):
    """Audio review r3 M1: a looping field song under 1.5 % above 3 kHz, or under a
    700 Hz centroid without at least 3 % above 3 kHz (a low drone under a bright
    lead is fine), reads as dull. A song opts out with a `; dark: why` line."""
    p = os.path.join(ROOT, 'assets', 'audio', 'songs', name + '.mml')
    if not os.path.exists(p):
        return None
    text = open(p).read()
    if '#slot battle' in text or re.search(r'(?m)^; dark:', text):
        return None
    if mm['hi3'] < 1.5 or (mm['cent'] < 700 and mm['hi3'] < 3.0):
        return f'DARK: {mm["hi3"]:.2f} % above 3 kHz, centroid {mm["cent"]:.0f} Hz (gate 1.5 %, or 700 Hz unless 3 % above 3 kHz; add a bright layer or a "; dark:" line)'
    return None


def render(rom, off, value, secs):
    from emu import Emulator
    b = bytearray(rom)
    b[off] = value
    tmp = '/tmp/song_report.sfc'
    open(tmp, 'wb').write(b)
    e = Emulator(tmp)
    e.run(60 * secs)
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('songs', nargs='*')
    ap.add_argument('--secs', type=int, default=120)
    ap.add_argument('--wav')
    ap.add_argument('--spec')
    ap.add_argument('--sfx', action='store_true', help='render every SFX in a row')
    ap.add_argument('--audition', action='store_true', help='render every instrument at C3-C6')
    ap.add_argument('--tune', action='store_true', help='tuning check: cents per instrument and octave in the '
                    'emulator output (tools/audio/tuning.py); exit 1 past +-10 cents')
    ap.add_argument('--loud', action='store_true', help='loudness plan check: LUFS of each song against its band '
                    '(tools/audio/loudness.py) and the #gain that centres it; exit 1 if any is outside')
    a = ap.parse_args()
    ids = song_ids()
    rom = open(os.path.join(ROOT, 'build', 'lantern.sfc'), 'rb').read()
    off = title_patch_offset(rom, ids)
    if a.sfx:
        return render_sfx(rom, off, a)
    if a.audition:
        return render_audition(rom, off, a)
    if a.tune:
        import tuning
        bad = tuning.table(tuning.render(), 10.0)
        print(f'{len(bad)} pitched notes off by more than 10 cents')
        return 1 if bad else 0
    if a.loud:
        return loud_table(rom, off, ids, a)
    for name in a.songs or [k for k in ids if k not in ('none', 'test')]:
        e = render(rom, off, ids[name], a.secs)
        pcm = bytes(e.audio or b'')
        if a.wav:
            os.makedirs(a.wav, exist_ok=True)
            e.save_wav(os.path.join(a.wav, name + '.wav'))
        e.close()
        x = to_array(pcm)
        mm = measure(x)
        if mm is None:
            print(f'{name:11s} silent')
            continue
        w = ' '.join(f'{int(v / 100):d}' for v in mm['windows'])
        dips = ', '.join(f'{t:g}' for t in mm['dips'][:8]) + (' ...' if len(mm['dips']) > 8 else '')
        print(f'{name:11s} {mm["lufs"]:6.1f} LUFS {mm["db"]:6.1f} dBFS  peak {mm["peak"]:5.1f}  cent {mm["cent"]:5.0f}  >3k {mm["hi3"]:5.2f}%  '
              f'width {mm["width"]:.2f}  lra {mm["lra"]:4.1f}  clk {mm["clicks"]:4.1f}/{mm["big"]:.1f}  dips {len(mm["dips"])}{" at " + dips if dips else ""}  | per 4s: {w}', flush=True)
        warn = brightness_warning(name, mm)
        if warn:
            print(f'{"":11s} ^ {warn}', flush=True)
        if mm['hi8'] > SHRILL_8K:
            print(f'{"":11s} ^ SHRILL: {mm["hi8"]:.1f} % of the energy above 8 kHz (gate {SHRILL_8K:g} %): a lead too high '
                  f'for its sample (flood\'s fiddle at o6 was 4 %; songs sit at 0.3-1.4 %)', flush=True)
        if a.spec:
            os.makedirs(a.spec, exist_ok=True)
            spectrogram_png(x[int(mm['intro'] * RATE):], os.path.join(a.spec, name + '.png'),
                            f'{name}: {mm["db"]:.1f} dBFS, centroid {mm["cent"]:.0f} Hz, >3k {mm["hi3"]:.1f}%, width {mm["width"]:.2f}')


def song_gain(name):
    p = os.path.join(ROOT, 'assets', 'audio', 'songs', name + '.mml')
    if not os.path.exists(p):
        return 0.0
    for line in open(p):
        m = re.match(r'\s*#gain\s+(-?[\d.]+)', line)
        if m:
            return float(m.group(1))
    return 0.0


def loud_table(rom, off, ids, a):
    """Game-wide loudness check (story/music review r1): every song's LUFS
    against its band in loudness.py, and the #gain (dB) that would centre it."""
    import loudness
    bad = 0
    names = a.songs or sorted(k for k in ids if k not in loudness.SKIP)
    for name in names:
        e = render(rom, off, ids[name], min(a.secs, 90))
        x = to_array(bytes(e.audio or b''))
        e.close()
        mm = measure(x)
        if mm is None:
            print(f'{name:13s} silent', flush=True)
            bad += 1
            continue
        c, hw = loudness.band(name)
        g = song_gain(name)
        out = abs(mm['lufs'] - c) > hw
        bad += out
        print(f'{name:13s} {mm["lufs"]:6.1f} LUFS  band {c - hw:6.2f}..{c + hw:6.2f} ({loudness.GROUP.get(name, "field"):6s})  '
              f'#gain {g:+5.1f} -> {g + c - mm["lufs"]:+5.1f}  peak {mm["peak"]:5.1f}{"  OUT" if out else ""}', flush=True)
    print(f'{bad} songs outside their loudness band')
    return 1 if bad else 0


def render_audition(rom, off, a):
    ids = song_ids()
    au = json.load(open(os.path.join(ROOT, 'build', 'audio', 'audition.json')))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'audio'))
    import mml
    bar = 4 * 60 / (mml.tempo_byte(au['tempo_bpm']) * 200 / 256 * 60 / 48)
    per = bar * au['per_inst_bars']
    e = render(rom, off, ids['audition'], int(per * len(au['names'])) + 4)
    pcm = bytes(e.audio or b'')
    if a.wav:
        os.makedirs(a.wav, exist_ok=True)
        e.save_wav(os.path.join(a.wav, 'audition.wav'))
    e.close()
    x = to_array(pcm)
    m = x.mean(1)
    nz = np.nonzero(np.abs(m) > 100 / 32768)[0]
    t0 = int(nz[0]) if len(nz) else 0
    print('instrument   per note C3 C4 C5 C6: peak dBFS / ms to peak / ms above -30 dB of peak / centroid Hz')
    for i, name in enumerate(au['names']):
        cells = []
        for k in range(4):
            s0 = t0 + int((i * per + k * bar) * RATE)
            seg = m[s0:s0 + int(bar * 0.95 * RATE)]
            if not len(seg):
                continue
            env = np.array([np.abs(seg[j:j + 160]).max() for j in range(0, len(seg) - 160, 160)])
            pk = env.max() if len(env) else 0
            tp = int(np.argmax(env) * 5) if len(env) else 0
            above = np.nonzero(env > pk * 0.0316)[0]
            ring = int((above[-1] + 1) * 5) if len(above) else 0
            F = np.abs(np.fft.rfft(seg[:RATE // 2] * np.hanning(len(seg[:RATE // 2])))) ** 2
            f = np.fft.rfftfreq(len(seg[:RATE // 2]), 1 / RATE)
            c = (F * f).sum() / max(F.sum(), 1e-12)
            cells.append(f'{20 * math.log10(max(pk, 1e-9)):5.1f}/{tp:3d}/{ring:4d}/{c:5.0f}')
        print(f'{name:10s} ' + '  '.join(cells))
    if a.spec:
        os.makedirs(a.spec, exist_ok=True)
        spectrogram_png(x[t0:], os.path.join(a.spec, 'audition.png'), 'audition: ' + ' '.join(au['names']),
                        secs=len(x) // RATE + 1)


def a_weight_db(seg, rate=RATE):
    """RMS level (dB) after the IEC 61672 A-weighting curve: how loud a sound
    reads on a small speaker. Sub-bass counts for little (-50 dB at 20 Hz)."""
    F = np.fft.rfft(seg)
    f = np.fft.rfftfreq(len(seg), 1 / rate)
    f2 = f ** 2
    ra = (12194 ** 2 * f2 ** 2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) *
                                    (f2 + 12194 ** 2) + 1e-30)
    w = ra * 10 ** (2.0 / 20)
    y = np.fft.irfft(F * w, len(seg))
    return 20 * math.log10(max(math.sqrt((y ** 2).mean()), 1e-9))


def render_sfx(rom, off, a):
    """Render the generated 'sfxdemo' song (every SFX, padded to whole bars at the
    SFX tempo) and cut it per effect."""
    ids = song_ids()
    demo = json.load(open(os.path.join(ROOT, 'build', 'audio', 'sfxdemo.json')))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'audio'))
    import mml
    tick = 1 / (mml.tempo_byte(demo['tempo_bpm']) * 200 / 256)
    last = demo['starts_ticks'][-1][1]
    e = render(rom, off, ids['sfxdemo'], int(last * tick) + 5)
    pcm = bytes(e.audio or b'')
    if a.wav:
        os.makedirs(a.wav, exist_ok=True)
        e.save_wav(os.path.join(a.wav, 'sfx_all.wav'))
    e.close()
    x = to_array(pcm)
    nz = np.nonzero(np.abs(x.mean(1)) > 100 / 32768)[0]
    t0 = int(nz[0]) if len(nz) else 0
    starts = demo['starts_ticks']
    bad = []
    for i, (name, st) in enumerate(starts):
        s0 = t0 + int(st * tick * RATE)
        s1 = t0 + int(starts[i + 1][1] * tick * RATE) if i + 1 < len(starts) else len(x)
        seg = x[s0:s0 + int((s1 - s0) * 0.92)].mean(1)    # stop short of the next one
        pkv = np.abs(seg).max() if len(seg) else 0
        nzz = np.nonzero(np.abs(seg) > pkv * 0.01)[0]       # until 40 dB under its peak
        dur = (nzz[-1] - nzz[0]) / RATE if len(nzz) else 0
        pk = 20 * math.log10(max(np.abs(seg).max(), 1e-9)) if len(seg) else -99
        body = seg[nzz[0]:nzz[-1] + 1] if len(nzz) > 16 else seg
        rms = 20 * math.log10(max(math.sqrt((body ** 2).mean()), 1e-9)) if len(body) else -99
        aw = a_weight_db(body) if len(body) > 16 else -99
        flag = '  INAUDIBLE (A-weighted over 10 dB under its level: mostly sub-bass)' if rms - aw > 10 else ''
        if flag:
            bad.append(name)
        print(f'{name:10s} at {s0 / RATE:6.2f} s  lasts {dur:5.2f} s (to -40 dB)  peak {pk:5.1f} dBFS  '
              f'rms {rms:5.1f}  A-wtd {aw:5.1f}{flag}')
    if a.spec:
        os.makedirs(a.spec, exist_ok=True)
        spectrogram_png(x[t0:], os.path.join(a.spec, 'sfx_all.png'), 'every SFX in id order (song_report --sfx)',
                        secs=len(x) // RATE + 1)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
