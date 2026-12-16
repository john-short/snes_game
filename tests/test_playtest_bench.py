"""The browser bench's emulator (tools/playtest/web/s9x.wasm) must run frame for frame like the headless core,
and their save states must load in each other, or recordings will not replay (docs/PLAYTEST.md)."""
import os, shutil, subprocess, sys, zlib
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(REPO, 'build', 'lantern.sfc')
sys.path.insert(0, os.path.join(REPO, 'tools', 'emu'))

NODE = r'''
const S9X = require(process.argv[2]); const fs = require('fs'); const zlib = require('zlib');
S9X().then(M => { M._s9_init(); const rom = fs.readFileSync(process.argv[3]); const p = M._s9_alloc(rom.length);
  M.HEAPU8.set(rom, p); M._s9_load(p, rom.length);
  const st = fs.readFileSync(process.argv[4]); const q = M._s9_alloc(st.length); M.HEAPU8.set(st, q);
  if (!M._s9_restore(q, st.length)) { console.log('REFUSED'); return; }
  for (let f = 0; f < 300; f++) M._s9_run(f % 50 < 10 ? 0x100 : (f % 50 < 30 ? 0x80 : 0));
  const w = M._s9_mem(2); console.log('CRC', zlib.crc32(Buffer.from(M.HEAPU8.subarray(w, w + M._s9_mem_size(2))))); });
'''


def test_wasm_matches_native(tmp_path):
    node = shutil.which('node')
    if not node or not os.path.exists(ROM):
        pytest.skip('needs node and build/lantern.sfc')
    try:
        from emu import Emulator
        e = Emulator(ROM, capture_audio=False)
    except OSError:
        pytest.skip('no native snes9x core')
    for f in range(400):
        e.buttons = 0x08 if f % 120 > 100 else 0
        e.run(1)
    st = tmp_path / 's.state'
    st.write_bytes(e.save_state())
    for f in range(300):
        e.buttons = 0x100 if f % 50 < 10 else (0x80 if f % 50 < 30 else 0)
        e.run(1)
    want = zlib.crc32(bytes(e.wram))
    js = tmp_path / 't.js'
    js.write_text(NODE)
    out = subprocess.run([node, str(js), os.path.join(REPO, 'tools', 'playtest', 'web', 's9x.js'), ROM, str(st)],
                         capture_output=True, text=True, timeout=120).stdout
    assert 'REFUSED' not in out, 'wasm core refused the native save state'
    assert f'CRC {want}' in out, out
