#!/usr/bin/env python3
"""Build the audio data: SPC program image (driver + sample bank + sfx) and songs.

Outputs (in build/audio/):
  spc_image.bin   bytes to upload to ARAM $0400 (driver padded to DIR_ADDR, then
                  tables and samples). Over 32 KB it continues in the next ROM bank.
  song_<name>.bin compiled songs (relocated to their slot: A $D800 field, B $E000 battle)
  audio.inc       65816 constants (SONG_*, SFX_*) and data includes
"""

import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))

import brr  # noqa: E402
import mml  # noqa: E402
import synth  # noqa: E402

# keep in step with src/audio/driver.asm
DRIVER_BASE = 0x0400
DRIVER_LIMIT = 0x1100     # channel arrays part 2 from here
DIR_ADDR = 0x1200
INST_TABLE = 0x1300
SFX_TABLE = 0x1450         # instruments: at most 56 (6 bytes each)
SAMPLE_BASE = 0x14B0       # SFX: at most 48 (2 bytes each)
MAX_INST, MAX_SFX = 56, 48
SAMPLE_LIMIT = 0xD800      # song slot A starts here (echo capped at EDL 3 for the room, Dec 15)


def sfx_demo_song(text, names, outdir):
    """Every SFX on channel 1, each padded to whole bars at the SFX tempo (160 =
    156 bpm), so song_report.py --sfx can render and cut them."""
    import json
    body, starts, acc = [], [], 0
    for name, src in mml.sfx_sources(text):
        src = 'q7 v100 p10 s0 n99 V0 k0 o4 l8 ' + src
        tr = mml.Track(src, names, name).compile()
        bars = tr.time // mml.WHOLE + 1
        starts.append((name, acc))
        body.append(src + ' r1' * bars + '\n')
        acc += tr.time + mml.WHOLE * bars
    full = '#title SFX demo\n#tempo 156\n#slot battle\n#ch 1\n' + ''.join(body)
    json.dump({'tempo_bpm': 156, 'starts_ticks': starts}, open(os.path.join(outdir, 'sfxdemo.json'), 'w'))
    return full


def audition_song(insts, outdir):
    """Every instrument: C3 C4 C5 C6 as half notes at q8, then a half rest, at
    120 bpm (audio review M2: see each attack, loop and tail). Rendered by
    song_report.py --audition."""
    import json
    lines = []
    for ins in insts:
        lines.append(f'@{ins.name} q8 v100 o3 c2 r2 o4 c2 r2 o5 c2 r2 o6 c2 r2')
    json.dump({'tempo_bpm': 120, 'per_inst_bars': 4, 'names': [i.name for i in insts]},
              open(os.path.join(outdir, 'audition.json'), 'w'))
    return '#title Audition\n#tempo 120\n#slot battle\n#ch 1\n' + '\n'.join(lines) + '\n'


TUNE_NOTES = ['o2 c', 'o2 g', 'o3 c', 'o3 g', 'o4 c', 'o4 g', 'o5 c', 'o5 g', 'o6 c', 'o6 g', 'o7 c', 'o7 g']


def tuning_song(insts, outdir):
    """Every instrument plays C2 G2 C3 ... G7 (MML octaves; o4 c = middle C,
    MIDI 60) as half notes with a quarter rest, at 120 bpm: song_report.py
    --tune measures each note's pitch in the emulator output."""
    import json
    lines = []
    for ins in insts:
        lines.append(f'@{ins.name} q8 v100 l4 ' + ' '.join(f'{n}2 r4' for n in TUNE_NOTES))
    json.dump({'tempo_bpm': 120, 'notes': TUNE_NOTES, 'names': [i.name for i in insts],
               'native': [i.native for i in insts]},
              open(os.path.join(outdir, 'tuning.json'), 'w'))
    return '#title Tuning\n#tempo 120\n#slot battle\n#ch 1\n' + '\n'.join(lines) + '\n'


VIB_NOTES = ['o4 c', 'o5 c']
VIB = (30, 7)          # V depth,rate as the leads use it


def vibrato_song(insts, outdir):
    """Every instrument holds C4 and C5 for a whole note with vibrato V30,7 (no
    delay), a quarter rest between: tuning.py --vib checks the mean pitch and the
    symmetry of the swing (the driver once bent only downward, 30-50 cents)."""
    import json
    lines = []
    for ins in insts:
        lines.append(f'@{ins.name} q8 v100 V{VIB[0]},{VIB[1]} ' + ' '.join(f'{n}1 r4' for n in VIB_NOTES))
    json.dump({'tempo_bpm': 120, 'notes': VIB_NOTES, 'names': [i.name for i in insts],
               'native': [i.native for i in insts], 'depth': VIB[0], 'rate': VIB[1]},
              open(os.path.join(outdir, 'vibrato.json'), 'w'))
    return '#title Vibrato\n#tempo 120\n#slot battle\n#ch 1\n' + '\n'.join(lines) + '\n'


SUSTAINED = ['flute', 'reed', 'horn', 'brass', 'fiddle', 'strings', 'cello', 'choir']   # wind, bowed, voice
SUS_NOTES = ['o4 c', 'o4 a', 'o5 e', 'o5 a+', 'o6 d']   # the top two: the dark top zones (sustain.py SHRILL)


def sustain_song(insts, outdir):
    """Every wind, bowed and voice instrument holds C4, A4 and E5 for two seconds
    with no V: sustain.py measures the attack time and any tremolo or pitch wobble
    the recording and its loop add by themselves (the flute's 66 ms loop warbled
    at 15 Hz: "a drunk violin")."""
    import json
    names = [i.name for i in insts if i.name in SUSTAINED]
    lines = [f'@{n} q8 v100 l4 ' + ' '.join(f'{t}1 ^1 r4' for t in SUS_NOTES) for n in names]
    json.dump({'tempo_bpm': 120, 'notes': SUS_NOTES, 'names': names}, open(os.path.join(outdir, 'sustain.json'), 'w'))
    return '#title Sustain\n#tempo 120\n#slot battle\n#ch 1\n' + '\n'.join(lines) + '\n'


def build(root, outdir):
    os.makedirs(outdir, exist_ok=True)
    insts = synth.instruments()
    names = [i.name for i in insts]

    cache_dir = os.path.join(outdir, 'brrcache')
    os.makedirs(cache_dir, exist_ok=True)

    if len(insts) > MAX_INST:
        raise SystemExit(f'{len(insts)} instruments: the table holds {MAX_INST} (soundbank.py / driver.asm ARAM map)')
    bank = bytearray(SAMPLE_BASE - DIR_ADDR)   # dir + inst + sfx tables
    data = bytearray()
    placed = {}
    for idx, ins in enumerate(insts):
        # cache BRR encodes keyed on sample content
        import hashlib
        h = hashlib.sha1(repr((ins.samples, ins.loop)).encode()).hexdigest()[:16]
        cp = os.path.join(cache_dir, f'{ins.name}_{h}.brr')
        if os.path.exists(cp):
            enc = open(cp, 'rb').read()
        else:
            enc = brr.encode(ins.samples, ins.loop)
            open(cp, 'wb').write(enc)
        if h in placed:               # a zone sharing another instrument's recording
            start, loop = placed[h]
        else:
            start = SAMPLE_BASE + len(data)
            loop = start + (ins.loop // 16) * 9 if ins.loop is not None else start
            data += enc
            placed[h] = (start, loop)
        o = idx * 4
        bank[o:o + 4] = bytes([start & 0xFF, start >> 8, loop & 0xFF, loop >> 8])
        shift = (72 - ins.native) & 0xFF
        io = INST_TABLE - DIR_ADDR + idx * 6
        flags = 1 if ins.ring else 0
        bank[io:io + 6] = bytes([idx, ins.adsr1, ins.adsr2, ins.gain, shift, flags])

    # sound effects
    sfx_path = os.path.join(root, 'assets', 'audio', 'sfx.mml')
    sfx = mml.compile_sfx_file(open(sfx_path).read(), names) if os.path.exists(sfx_path) else []
    if len(sfx) > MAX_SFX:
        raise SystemExit(f'{len(sfx)} SFX: the table holds {MAX_SFX}')
    sfx_names = []
    for i, (name, trk) in enumerate(sfx):
        addr = SAMPLE_BASE + len(data)
        data += trk
        so = SFX_TABLE - DIR_ADDR + i * 2
        bank[so:so + 2] = bytes([addr & 0xFF, addr >> 8])
        sfx_names.append(name)
    end = SAMPLE_BASE + len(data)
    if end > SAMPLE_LIMIT:
        raise SystemExit(f'sound bank too large: ends at ${end:04X}')

    driver = open(os.path.join(outdir, 'driver.bin'), 'rb').read()
    if DRIVER_BASE + len(driver) > DRIVER_LIMIT:
        raise SystemExit('driver too large')
    image = driver + bytes(DIR_ADDR - DRIVER_BASE - len(driver)) + bank + data
    open(os.path.join(outdir, 'spc_image.bin'), 'wb').write(image)

    # songs (+ 'sfxdemo': every SFX in a row, one bar each, for song_report.py --sfx)
    songs = []
    sdir = os.path.join(root, 'assets', 'audio', 'songs')
    order = [ln.strip() for ln in open(os.path.join(sdir, 'order.txt')) if ln.strip() and not ln.startswith('#')]
    have = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(sdir, '*.mml'))}
    order = [n for n in order if n in have] + sorted(have - set(order))   # unlisted: appended
    paths = [os.path.join(sdir, n + '.mml') for n in order]   # ids never shift
    demo = sfx_demo_song(open(sfx_path).read(), names, outdir) if os.path.exists(sfx_path) else None
    audition = audition_song(insts, outdir)
    tuning = tuning_song(insts, outdir)
    vibrato = vibrato_song(insts, outdir)
    sustain = sustain_song(insts, outdir)
    for path in paths + ([None] if demo else []) + ['__audition', '__tuning', '__vibrato', '__sustain']:
        if path == '__audition':
            name, text = 'audition', audition
        elif path == '__tuning':
            name, text = 'tuning', tuning
        elif path == '__vibrato':
            name, text = 'vibrato', vibrato
        elif path == '__sustain':
            name, text = 'sustain', sustain
        elif path is None:
            name, text = 'sfxdemo', demo
        else:
            name = os.path.splitext(os.path.basename(path))[0]
            text = open(path).read()
        binary, meta = mml.compile_song(text, names, None, name,
                                         natives=None if name in ('audition', 'tuning', 'vibrato', 'sustain') else [i.native for i in insts])
        open(os.path.join(outdir, f'song_{name}.bin'), 'wb').write(binary)
        songs.append((name, len(binary), meta['slot']))

    with open(os.path.join(outdir, 'audio.inc'), 'w') as f:
        f.write('; generated by tools/audio/soundbank.py\n')
        f.write('SONG_NONE = 0\n')
        for i, (name, _, _) in enumerate(songs):
            f.write(f'SONG_{name.upper()} = {i + 1}\n')
        for i, name in enumerate(sfx_names):
            f.write(f'SFX_{name.upper()} = {i}\n')
    with open(os.path.join(outdir, 'audio_data.asm'), 'w') as f:
        f.write('; generated by tools/audio/soundbank.py\n')
        # the image spans $A0 and $A1 (SpcBoot switches bank at 32 KB)
        if len(image) > 0x10000 - 0x400:
            raise SystemExit('SPC image too large')
        open(os.path.join(outdir, 'spc_image1.bin'), 'wb').write(image[:0x8000])
        open(os.path.join(outdir, 'spc_image2.bin'), 'wb').write(image[0x8000:] or b'\0')
        f.write(f'SPC_IMAGE_LEN = {len(image)}\n')
        f.write('.org $A08000\nSpcImage:\n .incbin "audio/spc_image1.bin"\n')
        f.write('.org $A18000\nSpcImage2:\n .incbin "audio/spc_image2.bin"\n')
        # song table: 3-byte pointer + length (bit 15 set = slot B)
        f.write('SongTable:\n .dl 0\n .dw 0\n')
        for name, ln, slot in songs:
            f.write(f' .dl Song_{name}\n .dw {ln | (0x8000 if slot == "battle" else 0)}\n')
        bank, used = 0xA2, 0x8000
        for name, ln, slot in songs:
            if used + ln > 0x8000:
                if bank > 0xA4:
                    raise SystemExit('songs overflow $A4 ($A5 holds battle party frames, enemy pictures start at $A6)')
                f.write(f'.org ${bank:02X}8000\n')
                bank += 1
                used = 0
            f.write(f'Song_{name}:\n .incbin "audio/song_{name}.bin"\n')
            used += ln
    print(f'audio: image {len(image)} bytes (samples end ${end:04X}), '
          f'{len(songs)} songs, {len(sfx_names)} sfx')


if __name__ == '__main__':
    root = os.path.normpath(os.path.join(HERE, '..', '..'))
    build(root, os.path.join(root, 'build', 'audio'))
