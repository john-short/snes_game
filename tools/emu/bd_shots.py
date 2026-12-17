#!/usr/bin/env python3
"""Screenshots of battle backdrops in the emulator.

Builds a test ROM that starts in Gull Cave (encounters everywhere), then for
each backdrop: reloads the start state, sets battle_bg, walks until a fight
starts and takes two shots 2 s apart (the parallax sway and drifts move
between them). Writes build/bd_shots/<name>_a.png, _b.png and a contact sheet
build/bd_shots.png. Rebuilds the normal ROM afterwards.

  python3 tools/emu/bd_shots.py [names...]      (default: every backdrop)
  SNES_CORE=bsnes works too (no WRAM access is needed except battle_bg...
  so it falls back to snes9x for the poke; use it for a plain look instead).
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'art'))
os.chdir(ROOT)


def build(env=None):
    r = subprocess.run([sys.executable, 'tools/build.py'], env=dict(os.environ, **(env or {})),
                       capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        sys.exit('build failed')


def main():
    from backdrops import ORDER
    names = [a for a in sys.argv[1:] if not a.startswith('-')] or ORDER
    keep = '--keep' in sys.argv            # reuse the current (test) ROM
    if not keep:
        build({'LS_START': 'gull_1,3,4,0', 'LS_LEVEL': '30'})
    out = os.path.join(ROOT, 'build', 'bd_shots')
    os.makedirs(out, exist_ok=True)
    try:
        from drive import Driver
        from PIL import Image
        d = Driver()
        S = d.sym
        d.wait(200); d.tap('start', after=30); d.tap('a', after=60); d.wait(120)
        start = d.e.save_state()
        fights = {S['SONG_BATTLE'], S['SONG_BATTLE2'], S['SONG_SKIRMISH'], S['SONG_BOSS']}
        shots = []
        for n in names:
            d.e.load_state(start)
            bd = ORDER.index(n)
            d.e.wram[S['battle_bg']] = bd
            d.e.wram[S['battle_bg'] + 1] = 0
            ok = False
            for k in range(400):
                d.step('right' if k % 2 else 'left')
                if d.r8('spc_song') in fights:
                    ok = True
                    break
            if not ok:
                print(n, 'no fight'); continue
            d.wait(240)
            f0 = d.r16('bt_frame')
            d.wait(120)
            lag = 120 - ((d.r16('bt_frame') - f0) & 0xFFFF)
            a = os.path.join(out, f'{n}_a.png'); d.shot(a)
            d.wait(150)
            b = os.path.join(out, f'{n}_b.png'); d.shot(b)
            shots.append((n, a, b))
            print(n, 'ok', f'(lag frames in 2 s: {lag})', flush=True)
        sheet = Image.new('RGB', (512 + 4, 228 * len(shots)))
        for i, (n, a, b) in enumerate(shots):
            sheet.paste(Image.open(a).convert('RGB').resize((256, 224)), (0, i * 228))
            sheet.paste(Image.open(b).convert('RGB').resize((256, 224)), (260, i * 228))
        sheet.save(os.path.join(ROOT, 'build', 'bd_shots.png'))
    finally:
        if not keep:
            build()


if __name__ == '__main__':
    main()
