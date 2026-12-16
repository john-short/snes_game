#!/usr/bin/env python3
"""Make a playtest scenario for the browser bench (docs/PLAYTEST.md).

A scenario = a ROM + an optional snes9x start state + meta.json (hashes, the WRAM variables the bench samples).
It is written into the bench's site folder (the files the artifact serves), then you publish the folder.

    # current build, new game from power-on, made the default scenario
    python3 tools/playtest/make_scenario.py ch1-open --rom build/lantern.sfc --default

    # ROM built from a commit (git worktree + tools/build.py), starting from a saved state
    python3 tools/playtest/make_scenario.py veil-gate --commit 7a53b8f9 --state /tmp/veil.state

    # start state made by a prep function: def prep(d): ... gets a tools/emu/drive.py Driver after boot
    python3 tools/playtest/make_scenario.py mawline --rom build/lantern.sfc --prep mymod:prep

Scenario ids are short neutral words (they show in the link): never name what is being tested in the id; keep
that in --note, which goes to the internal notes file outside the site.
"""
import argparse, base64, datetime, gzip, hashlib, importlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'emu'))
WEB = os.path.join(HERE, 'web')
DEFAULT_SITE = '/mnt/project-files/playtest/site'
CORE = 'snes9x e466fef5 (libretro, wasm + native)'
WEB_FILES = ['index.html', 'bench.js', 's9x.js', 's9x.wasm', 'LICENSE-snes9x.txt']

# WRAM variables the bench samples every few frames (word-sized, actor slot 0 = the player)
# (the first five are the route, text_open = a dialogue box is up; then music (battle/victory/game over songs), battle on/formation/result, menu
# cursors (browsing), gold)
WATCH = [('map_id', 2), ('actor_tx', 2), ('actor_ty', 2), ('actor_dir', 2), ('field_mode', 2), ('text_open', 2),
         ('spc_song', 2), ('bt_on', 2), ('bt_form', 2), ('bt_result', 2), ('m_main', 2), ('m_cur', 2), ('gold', 3),
         ('bt_member', 2), ('bt_cursor', 2), ('bt_mcur', 2)]
FLAGS = ('flags', 128)
# byte blocks diffed every sample: key, symbol, size. chr = character records (HP/LP/level, CHR_*), bst = battle
# b_hp/b_mhp/b_lp (8 words each), bcmd = battle b_cmd/b_arg/b_target (the command each combatant chose)
BLOCKS = [('flags', 'flags', 128), ('inv', 'inventory', 256), ('chr', 'chars', 256), ('bst', 'b_hp', 48),
          ('bcmd', 'b_cmd', 48)]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def write_blob(path, data):
    """Binary files go out as JSON (gzip + base64): the artifact host serves only web file types."""
    json.dump({'encoding': 'gzip+base64', 'size': len(data), 'sha256': sha(data),
               'data': base64.b64encode(gzip.compress(data, 9, mtime=0)).decode()}, open(path, 'w'))


def build_commit(commit):
    tmp = tempfile.mkdtemp(prefix='pt-build-')
    subprocess.check_call(['git', '-C', REPO, 'worktree', 'add', '--detach', tmp, commit])
    try:
        ext = os.path.join(os.path.dirname(tmp), 'ext')   # emu tools find cores at ../ext
        if not os.path.exists(ext):
            os.symlink(os.path.join(os.path.dirname(REPO), 'ext'), ext)
        subprocess.check_call([sys.executable, 'tools/build.py'], cwd=tmp)
        out = tempfile.mkdtemp(prefix='pt-rom-')
        for f in ('lantern.sfc', 'lantern.sym'):
            shutil.copy(os.path.join(tmp, 'build', f), out)
        rev = subprocess.check_output(['git', '-C', tmp, 'rev-parse', 'HEAD'], text=True).strip()
        return os.path.join(out, 'lantern.sfc'), rev
    finally:
        subprocess.call(['git', '-C', REPO, 'worktree', 'remove', '--force', tmp])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('id')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--rom')
    g.add_argument('--commit')
    ap.add_argument('--state', help='snes9x state file (Emulator.save_state bytes) to start from')
    ap.add_argument('--prep', help='module:function(driver) that plays from power-on to the start point')
    ap.add_argument('--site', default=DEFAULT_SITE)
    ap.add_argument('--default', action='store_true', help='make it the scenario the bare link opens')
    ap.add_argument('--stop', help='end the session here: map:NAME, flag:F_NAME or tile:MAP,X,Y (the page then '
                    'shows a neutral end screen)')
    ap.add_argument('--expect', help='private expected-outcomes JSON (docs/PLAYTEST.md); kept out of the site')
    ap.add_argument('--protocol', help='private pre-registered test protocol (markdown, docs/PLAYTEST.md)')
    ap.add_argument('--note', default='', help='internal: what this scenario is for (kept out of the site)')
    a = ap.parse_args()

    rev = None
    if a.commit:
        rom_path, rev = build_commit(a.commit)
    else:
        rom_path = a.rom
        try:
            rev = subprocess.check_output(['git', '-C', REPO, 'rev-parse', 'HEAD'], text=True).strip()
        except Exception:
            pass
    sym_path = os.path.splitext(rom_path)[0] + '.sym'
    rom = open(rom_path, 'rb').read()
    sym = {k: v & 0x1FFFF for k, v in json.load(open(sym_path)).items()}

    state = None
    if a.state:
        state = open(a.state, 'rb').read()
    elif a.prep:
        from drive import Driver
        mod, fn = a.prep.split(':')
        sys.path.insert(0, os.getcwd())
        d = Driver(rom_path, sym_path)
        getattr(importlib.import_module(mod), fn)(d)
        d.e.set_buttons()
        state = d.e.save_state()

    sdir = os.path.join(a.site, 'scenarios', a.id)
    os.makedirs(sdir, exist_ok=True)
    for f in WEB_FILES:
        shutil.copy(os.path.join(WEB, f), os.path.join(a.site, f))
    write_blob(os.path.join(sdir, 'rom.json'), rom)
    meta = {'id': a.id, 'rom': 'rom.json', 'rom_sha256': sha(rom), 'core': CORE,
            'watch': [{'name': n, 'addr': sym[n], 'size': s} for n, s in WATCH],
            'flags': {'addr': sym[FLAGS[0]], 'size': FLAGS[1]},
            'blocks': [{'key': k, 'addr': sym[n], 'size': z} for k, n, z in BLOCKS]}
    if a.stop:
        kind, val = a.stop.split(':', 1)
        maps = {k[4:].lower(): v for k, v in sym.items() if k.startswith('MAP_') and v < 256}
        if kind == 'map':
            meta['stop'] = {'map': maps[val]}
        elif kind == 'flag':
            meta['stop'] = {'flag': sym[val]}
        elif kind == 'tile':
            m, x, y = val.split(',')
            meta['stop'] = {'tile': [maps[m], int(x), int(y)]}
        else:
            sys.exit('--stop must be map:, flag: or tile:')
    if state:
        write_blob(os.path.join(sdir, 'state.json'), state)
        meta['state'] = 'state.json'
        meta['state_sha256'] = sha(state)
    elif os.path.exists(os.path.join(sdir, 'state.json')):
        os.remove(os.path.join(sdir, 'state.json'))
    for old in ('rom.bin', 'state.bin'):
        if os.path.exists(os.path.join(sdir, old)):
            os.remove(os.path.join(sdir, old))
    json.dump(meta, open(os.path.join(sdir, 'meta.json'), 'w'), indent=1)
    # the sym file is for analysis only; it stays next to the site, not in it
    priv = os.path.join(os.path.dirname(a.site.rstrip('/')), 'scenarios', a.id)
    os.makedirs(priv, exist_ok=True)
    shutil.copy(sym_path, os.path.join(priv, 'lantern.sym'))
    shutil.copy(rom_path, os.path.join(priv, 'lantern.sfc'))
    if state:
        open(os.path.join(priv, 'start.state'), 'wb').write(state)
    if a.expect:
        exp = json.load(open(a.expect))          # validate before copying
        assert isinstance(exp.get('goals'), list), 'expect file needs a goals list'
        shutil.copy(a.expect, os.path.join(priv, 'expect.json'))
    if a.protocol:
        shutil.copy(a.protocol, os.path.join(priv, 'protocol.md'))

    idx_path = os.path.join(a.site, 'scenarios', 'index.json')
    idx = json.load(open(idx_path)) if os.path.exists(idx_path) else {'default': None, 'scenarios': []}
    idx['scenarios'] = [s for s in idx['scenarios'] if s['id'] != a.id] + [{'id': a.id}]
    if a.default or not idx['default']:
        idx['default'] = a.id
    json.dump(idx, open(idx_path, 'w'), indent=1)

    notes_path = os.path.join(os.path.dirname(a.site.rstrip('/')), 'scenarios.json')
    notes = json.load(open(notes_path)) if os.path.exists(notes_path) else {}
    notes[a.id] = {'created': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
                   'commit': rev, 'rom_sha256': meta['rom_sha256'], 'state_sha256': meta.get('state_sha256'),
                   'note': a.note}
    json.dump(notes, open(notes_path, 'w'), indent=1)

    files = WEB_FILES + ['scenarios/index.json'] + [f'scenarios/{a.id}/{f}' for f in os.listdir(sdir)]
    print(f'scenario {a.id}: rom {meta["rom_sha256"][:12]} state {meta.get("state_sha256", "-")[:12]} commit {rev}')
    print('publish with publish_files (slug in docs/PLAYTEST.md), files:')
    for f in files:
        print(f'  {{"as": "{f}", "path": "{os.path.join(a.site, f)}"}}')
    print(f'link: <artifact url>#{a.id}')


if __name__ == '__main__':
    main()
