#!/usr/bin/env python3
"""Build the game: generate assets into build/, assemble, fix checksum."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, 'build')
PY = sys.executable


def run(*args):
    r = subprocess.run(args, cwd=ROOT)
    if r.returncode:
        sys.exit(r.returncode)


def main():
    os.makedirs(os.path.join(B, 'gfx'), exist_ok=True)
    run(PY, 'tools/art/font.py', 'build/gfx/font.chr')
    os.makedirs(os.path.join(B, 'audio'), exist_ok=True)
    run(PY, 'tools/asm/asm.py', 'src/audio/driver.asm', '-o', 'build/audio/driver.bin',
        '--map', 'raw', '--base', '0x400', '--sym', 'build/audio/driver.sym')
    run(PY, 'tools/audio/soundbank.py')
    run(PY, 'tools/art/build_tilesets.py')
    run(PY, 'tools/art/sprites.py')
    run(PY, 'tools/art/portraits.py')
    run(PY, 'tools/art/enemy_gfx.py')
    run(PY, 'tools/art/m7_argus.py')
    # the Warden's Mode 7 face (phase 2): the art thread's painted m7_clock.py, else the placeholder
    run(PY, 'tools/art/m7_clock.py' if os.path.exists(os.path.join(ROOT, 'tools', 'art', 'm7_clock.py'))
        else 'tools/art/m7_clock_ph.py')
    run(PY, 'tools/art/m7world.py')
    run(PY, 'tools/art/backdrops.py')
    run(PY, 'tools/art/title.py')
    run(PY, 'tools/art/battle_obj.py')
    run(PY, 'tools/art/battle_fx.py')
    run(PY, 'tools/art/wingrad.py')
    run(PY, 'tools/art/lantern.py')
    run(PY, 'tools/art/clouds.py')
    run(PY, 'tools/art/shafts.py')
    run(PY, 'tools/art/fog.py')
    run(PY, 'tools/art/battle_party.py')
    run(PY, 'tools/art/stage_art.py')
    run(PY, 'tools/art/hwfx.py')
    run(PY, 'tools/art/hwchart.py')
    run(PY, 'tools/data/datac.py')
    run(PY, 'tools/credits.py')        # credits pages (assets/scripts/credits.txt)
    run(PY, 'tools/maps/ch1.py')
    run(PY, 'tools/maps/ch2.py')
    run(PY, 'tools/maps/ch3.py')
    run(PY, 'tools/maps/ch4.py')
    run(PY, 'tools/maps/ch5.py')
    run(PY, 'tools/maps/ch6.py')
    run(PY, 'tools/maps/ch6_mire.py')
    run(PY, 'tools/maps/ch6_lantern.py')
    run(PY, 'tools/maps/ch7.py')
    # Chapter 8: the Deep Clock
    run(PY, 'tools/maps/ch8.py')
    run(PY, 'tools/maps/ch8_end.py')    # the ending's stages: copies of the maps above
    run(PY, 'tools/mapc.py', '--evt')
    # new-game start position (override for testing: LS_START=map,x,y,dir)
    smap, sx, sy, sd = (os.environ.get('LS_START') or 'prologue,7,7,0').split(',')
    with open(os.path.join(B, 'start.inc'), 'w') as f:
        f.write(f'START_MAP = MAP_{smap.upper()}\nSTART_X = {sx}\nSTART_Y = {sy}\nSTART_DIR = {sd}\n')
    run(PY, 'tools/mapc.py')        # before scriptc: scripts go in the bank after the last map
    run(PY, 'tools/scriptc.py')
    run(PY, 'tools/maps/reach.py')
    run(PY, 'tools/maps/render.py')
    run(PY, 'tools/asm/asm.py', 'src/main.asm', '-o', 'build/lantern.sfc', '--size', '4M',
        '--fix-checksum', '--sym', 'build/lantern.sym', '--list', 'build/lantern.lst',
        '-I', 'build', '-I', 'src')
    print('built build/lantern.sfc')


if __name__ == '__main__':
    main()
