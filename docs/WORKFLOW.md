# Build, test and commit workflow

## Build
```
python3 tools/build.py            # -> build/lantern.sfc, .sym (JSON), .lst, previews, map renders
```
Test builds (**rebuild plainly afterwards**, and never commit or ship a test build):
- `LS_START=map,x,y,dir` starts New Game anywhere (dir 0 down, 1 up, 2 left, 3 right).
- `LS_LEVEL=n` starts every character at level n.

The build fails on: an assembler error or bank overflow, an unreachable map point (reach.py), stranded dialogue (scriptc),
an MML channel drift, a missing legend or metatile, or a failed `.assert`.

## Tests
| Command | What it proves | Time |
|---|---|---|
| `python3 -m pytest -q` | assembler opcodes and directives, BRR codec, gfx conversion | <1 s |
| `python3 tools/emu/play_ch1.py` | New Game to the end of Chapter 1 at normal settings, playing like a player (Arts, tonics, inn, shrines, retreats). Exit 0 = pass; `build/play_ch1.png` has key moments | ~30 s |
| `python3 tools/emu/play_ch2.py` | Chapter 2 from the end of Chapter 1 (loads `build/ch1_end.state`, which play_ch1 writes for the exact ROM; it runs play_ch1 itself when the state is stale) to the Mawline crossing, with a party of two. Exit 0 = pass; `build/play_ch2.png` | ~40 s (+30 s) |
| `python3 tools/emu/play_ch3.py` | Chapter 3 from the end of Chapter 2 (loads `build/ch2_end.state`, written by play_ch2 when it reaches the abbey court) through the bell puzzle, the Bellwraith, the Abbess and the road to Veil, ending when Pell joins in the inn. `CH3_STATES=1` also saves `build/ch3_nave.state` and `build/ch3_drained.state` for debugging. Exit 0 = pass; `build/play_ch3.png` | ~60 s (+70 s) |
| `python3 tools/emu/play_ch4.py` | Chapter 4 from the end of Chapter 3 (`build/ch3_end.state`: the south end of the pilgrim road) up the road, Pell in the inn, Solenne, Ambry, the reading-room lamps, the Moon case, the Index Engine, the Codex and Solenne's send-off (the state is saved on the Shoals). Exit 0 = pass; `build/play_ch4.png` | ~75 s |
| `python3 tools/emu/play_ch5.py` | Chapter 5 from `build/ch4_end.state` (the Shoals): the crossing, the capture, the interview, Tamsin, Osk, Pell, the bunk, the armoury, the signal flags, Vash, the oubliette, the Argus (Mode 7) and the sea-gate (`CH5_END`). Exit 0 = pass; `build/play_ch5.png` | ~10-20 min (yard grinding) |
| `python3 tools/emu/play_ch6.py` | Chapter 6 part 1 from `build/ch5_end.state`: Hob's bed, Teo and the Gristle, sailing the Mode 7 world map (path-finding bot, `Play.sail`), Hask's elders, the Skerry Light (valves, names, Cinder Matron), Gale Rock (sentry, wind hall, barracks, gallery, Tempest Roc, Corvane), Interlude A (the tide race, the flooding precinct, the chancel), the Mire Light (`play_ch6_mire.py`). `Play.sail` aims at the farthest waypoint in line of sight. `LS_SAVE_IA=1` saves `build/ch6_ia.state` at the race start and stops. Exit 0 = the Mire Light lit; `build/play_ch6.png` | ~15 min |
| `python3 tools/emu/play_ch6_rime.py` | Interlude B and the Rime Light from `build/ch6_lantern.state` (play_ch6_lantern.py writes it): aboard at Veil's quay, the Rime Shelf (the *Tern* talked down), the Brindle morning, over the ice to the Rime Light (braziers, the ice seal, Mira alone: the mirror floor, the sliding ice, Mend on the Hoarfrost, Liss's book, the five lights). Exit 0 = `CH6_END`, saves `build/ch6_rime.state`. `LS_IB_FIGHT=1` fights the *Tern* instead (no crew list; saves nothing) | ~1 min |
| `python3 tools/emu/test_battle_target.py` | regression: heal targeting in battle | seconds |
| `python3 tools/emu/bd_shots.py [names]` | screenshots of battle backdrops in a real fight (test ROM in Gull Cave, `battle_bg` poked per backdrop; two shots 2.5 s apart show the parallax). Writes `build/bd_shots/` and `build/bd_shots.png`, rebuilds the normal ROM | ~1 min + 20 s each |
| `python3 tools/data/balance.py` | battle math per encounter group and level (optimistic: full HP each fight) | seconds |

Run play_ch1 .. play_ch6, play_ch6_lantern and play_ch6_rime after any change to the field, battle, scripts, maps or balance. Each new chapter gets a playthrough script that starts from the previous one's end state (`play_chN.py` writes `build/chN_end.state` + `.rom` hash).
**Don't rebuild while an emulator script runs**: nav reads `build/` and `assets/maps`.

## Emulator harness (tools/emu/)
- Cores: libretro snes9x and bsnes, built in `/home/user/ext` (`make` in `ext/snes9x/libretro`; `make target=libretro` in `ext/bsnes`).
  Pick one with `SNES_CORE=snes9x|bsnes`. A fresh container needs them rebuilt:
  `git clone https://github.com/snes9xgit/snes9x /home/user/ext/snes9x && make -C /home/user/ext/snes9x/libretro` (about 1 min);
  bsnes from `https://github.com/bsnes-emu/bsnes` (`make -C bsnes target=libretro`).
- `emu.py`: `Emulator(rom)`, `.run(frames)`, `.set_buttons(...)`, `.press()`, `.screenshot(path, scale)`, `.wram[...]`, `.read16()`, `.save_wav()`.
  There's also a CLI for quick shots and WAV capture.
- `drive.py`: `Driver` with `r8/r16(sym)` (WRAM by symbol name from `build/lantern.sym`), `pos()`, `tap(button)`, `step(dir, n)`, `face`, `shot`.
- `nav.py`: `Nav(driver)` with `goto(x, y)` (BFS over map collision and NPCs), `talk(dir)`, `finish()` (advance dialogue), `busy()`, `map_name()`.
  Nav knows the map source, not runtime changes like copytile: mark opened cells passable in `n.grid(map)` (`Play.open_cells`).
  Paths never cross a warp cell unless it is the target (so walking past a stair doesn't change maps).
- Reading time: every play script prints a `reading:` line before `result:`, the dialogue a player reads on the way at
  `READ_WPM` 180 words a minute plus `READ_BOX` 1 s per box (playkit `Reading` watches `scr_ptr` for the `ScrT_n`
  labels in `build/scripts/text_ops.json`, one count per box shown, so repeats count). It carries through the chain in
  `build/chN_end.state.read`; add it to scripted time for an honest play length.
- `playkit.py`: `Play` wraps a Driver/Nav with the party battle policy (Lighthouse when two are hurt and Mira is L26+, Mend, tonics strongest first, Glimmer, Undertow; no Arts when silenced; Run from a random fight when no heal is left and everyone is under 35%), `go` (fights on the way, `careful` retreats), `warp_to`, `talk_through`, `open_cells`, `snap`, `report`, and `home` (a callable that walks to a healing spot whenever someone drops under `home_pct`). `ensure_state`/`save_state` chain chapter scripts by ROM hash.
- The bots use items in the field only through `Play.field_heal(pct)` (Items menu: Strong Tonic/Tonic, else Mira's Mend from Arts; reads HP from the `chars` records, not `b_hp`, which is stale outside battle). play_ch5 calls it before the kennel fight and rests at Tamsin's bunk before the chart room: those set fights cannot be retreated from, and the cell fights before them are a coin flip after any timing change. `Play.auto_heal_pct` (play_ch6 sets 40) runs it after every fight that leaves someone under that %, including a revive (Smelling Salts, else Mira's Restore). play_ch6 grinds Gale Rock floor 2 to level 31 (`grind_floor`) before the Mire because the world-map grind points can't be sailed to. playkit auto-equips the best gear before each fight. The chapter scripts shop like a player: `Play.buy(...)` pays shop prices into WRAM at each shop point and `auto_charms` hands out charms; `PLAY_NOBUY=1` turns that off (docs/ECONOMY.md). play_ch2 still grinds near Gallow
  to L7 before the Halvard; play_ch3 (since revision 1) and play_ch4's route do not grind except play_ch4's archive top-up.
- Battle effects: `python3 tools/emu/fx_shots.py STATE FORMATION BACKDROP OUT 'mira:Glimmer,Radiance;osk:Riptide'` forces a
  formation from a saved state and casts named Arts each turn (`--levels N`, `--enemy-hp N` to make a fight last or end,
  `--entry` records the field-to-battle wipe in OUT/entry/, `--near-level` sets everyone 3 EXP short of a level (victory panel), `--rom` another build, `--strip`). `FXDUMP=sym,sym+2` writes
  those words every frame to OUT/dump.txt (e.g. `bt_cur,fx_on,b_cmd+0`). It clears the FX NMI bytes and HDMA ch5-7 in
  states saved by builds before battle FX r1 (else the old gradient channels scribble CGRAM).
- Songs: `python3 tools/audio/song_report.py [--spec DIR] [names]` renders each through the emulator and prints level,
  peak, brightness, width, holes (`dips`) and loudness per 4 s; `--audition` and `--sfx` render every instrument and
  SFX. We can't listen, so check every new song with it (field about -19, fights 2-4 dB louder, no dips).
  `python3 tools/emu/check_battle_audio.py` checks a real field -> battle -> field round trip.
- `Emulator.save_state()` / `load_state(bytes)` snapshot the whole machine; a state only works with the ROM it was made on.
- **bsnes gives no WRAM access**: drive it with taps and screenshots only. Use it to check accuracy (save/load, timing); use snes9x for scripted runs.
- Look at screenshots yourself: a passing script doesn't prove the screen looks right.

## Commit checklist
1. Build passes, then pytest, then play_ch1 (and any chapter scripts).
2. **Update the docs in the same commit**: the doc for the system you touched, STATUS.md (what works now, what's left),
   GOTCHAS.md for any trap you hit, and DESIGN.md or CONTENT.md if the content plan changed.
3. Commit to `dev` with the attribution trailer the session gives; push with `git push -u origin dev`.
4. At milestones, open a PR from `dev` to `main`.

## Reviews
Review rounds are run by fresh sessions. The findings live in `docs/reviews/<round>.md`, and fixes are logged in STATUS.md by finding id (C1, M3, m8...).
The game is done only when every exit criterion in STATUS.md is met. Never call a build "final".
