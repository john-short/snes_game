#!/usr/bin/env python3
"""Pre-push gate for dev: run it on the merged tree before every push to dev.
It runs tools/check.sh (build + pytest) first, then the chain scripts.

    git fetch origin dev && git merge origin/dev     # merge first: the gate tests what dev will be
    python3 tools/gate.py                            # check.sh, then the smoke chain (Ch1-2), ~8 min
    python3 tools/gate.py --full                     # build, pytest, the whole chain, ~35 min
    python3 tools/gate.py --from play_ch5 --to play_ch6_rime   # build, pytest, a stretch of the chain
    python3 tools/gate.py --no-build                 # reuse build/lantern.sfc (only if nothing changed)

The smoke chain is the default for any push. Run --full (or the stretch from the
chapter you touched to the end) when you change the battle engine, field engine,
scripts, maps, balance, the NMI/WaitFrame path, or anything that changes timing.
A stretch that starts past play_ch1 chains from the saved state of the script
before it, which ensure_state runs first when it is stale.

Exit 0 = pass. Prints one summary block; writes build/gate.txt (commit, result,
each step's last line) so a push can quote it. A chain step counts as passed
only with exit 0; retries (a lost fight replayed with the next seed) and lag
lines are listed in the summary as warnings: read them, they're real signals.
--full also runs the palette-leak check (tools/emu/emu.py palcheck, LS_PALCHECK=120) and the stale box map check
(boxcheck: BOXSTALE = the BG3 map in VRAM 10+ frames behind bg3_buf while a box is up; topbandcheck: TOPBAND = the top lines black on one frame while a box is up, NMI past vblank). A PALLEAK warning means
CGRAM held a colour that is not in pal_buf (a stray CGRAM write); the two frames are in build/gate/palcheck_*.
See docs/WORKFLOW.md "Pre-push gate".
"""
import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CHAIN = ['play_ch1', 'play_ch2', 'play_ch3', 'play_ch4', 'play_ch5', 'play_ch6', 'play_ch6_lantern',
         'play_ch6_rime', 'play_ch7', 'play_ch8']
SMOKE = ['play_ch1', 'play_ch2']
PALCHECK = [0]      # --full: every Nth frame of the chain, compare the screen with and without a forced palette upload


def run(name, cmd, timeout):
    t0 = time.time()
    print(f'== {name}: {" ".join(cmd)}', flush=True)
    os.makedirs(os.path.join(ROOT, 'build', 'gate'), exist_ok=True)
    log = os.path.join(ROOT, 'build', 'gate', name + '.log')
    with open(log, 'w') as fh:
        try:
            env = dict(os.environ)
            if PALCHECK[0] and name.startswith('play_'):
                env.setdefault('LS_PALCHECK', str(PALCHECK[0]))   # emu.py palcheck: CGRAM vs pal_buf
                env.setdefault('LS_PALCHECK_OUT', os.path.join(ROOT, 'build', 'gate', 'palcheck_' + name))
            r = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, timeout=timeout, env=env)
            rc = r.returncode
        except subprocess.TimeoutExpired:
            rc = 'timeout'
    lines = open(log, errors='replace').read().splitlines()
    tail = next((ln for ln in reversed(lines) if ln.startswith(('result:', 'check:'))), lines[-1] if lines else '')
    warn = [ln for ln in lines if ln.startswith(('retried:', 'lag:'))]
    for tag in ('PALLEAK', 'BOXSTALE', 'TOPBAND'):   # one warning per chapter and kind: the first and how many more
        leaks = [ln for ln in lines if ln.startswith(tag)]
        if leaks:
            warn.append(f'{leaks[0]} (+{len(leaks) - 1} more)')
    ok = rc == 0
    print(f'   {"ok" if ok else "FAILED (" + str(rc) + ")"} in {time.time() - t0:.0f}s: {tail[:200]}', flush=True)
    if not ok:
        print('   last lines:\n     ' + '\n     '.join(lines[-12:]) + f'\n   full log: {log}', flush=True)
    return ok, tail, warn


def main():
    ap = argparse.ArgumentParser(description='pre-push gate for dev')
    ap.add_argument('--full', action='store_true', help='the whole chain, play_ch1 .. play_ch8')
    ap.add_argument('--from', dest='start', help='first chain script of a stretch (e.g. play_ch5)')
    ap.add_argument('--to', dest='end', help='last chain script of a stretch (default: the end)')
    ap.add_argument('--no-build', action='store_true')
    a = ap.parse_args()

    if a.full:
        chain = CHAIN
        PALCHECK[0] = 120
    elif a.start or a.end:
        i = CHAIN.index(a.start) if a.start else 0
        j = CHAIN.index(a.end) + 1 if a.end else len(CHAIN)
        chain = CHAIN[i:j]
    else:
        chain = SMOKE
    commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    steps = []
    py = sys.executable
    if a.no_build:
        steps.append(('pytest', [py, '-m', 'pytest', '-q'], 300))
    else:
        steps.append(('check', ['sh', 'tools/check.sh'], 1500))     # build + pytest (the quick required step)
    steps += [(s, [py, f'tools/emu/{s}.py'], 3600) for s in chain]

    results, warns, ok_all = [], [], True
    t0 = time.time()
    for name, cmd, to in steps:
        ok, tail, warn = run(name, cmd, to)
        results.append((name, ok, tail))
        warns += [f'{name}: {w}' for w in warn]
        if not ok:
            ok_all = False
            break
    verdict = 'PASS' if ok_all else 'FAIL'
    summary = [f'gate {verdict} on {commit}{" (+ uncommitted changes)" if dirty else ""} '
               f'({"full chain" if chain == CHAIN else ", ".join(chain)}) in {(time.time() - t0) / 60:.0f} min']
    summary += [f'  {"ok  " if ok else "FAIL"} {name}: {tail[:160]}' for name, ok, tail in results]
    summary += [f'  warn {w[:200]}' for w in warns]
    print('\n'.join(summary))
    open(os.path.join(ROOT, 'build', 'gate.txt'), 'w').write('\n'.join(summary) + '\n')
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    main()
