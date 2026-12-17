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
| `python3 tools/emu/play_ch6.py` | Chapter 6 part 1 from `build/ch5_end.state`: Hob's bed, Teo and the Gristle, sailing the Mode 7 world map (path-finding bot, `Play.sail`), Hask's elders, the Skerry Light (the wheel puzzles, names, Cinder Matron), Gale Rock (sentry, wind hall: `wind_hall()` re-plans every step with tools/data/tower_puzzles.py, barracks, gallery, Tempest Roc, Corvane), Interlude A (the tide race, the flooding precinct, the chancel), the Mire Light (`play_ch6_mire.py`). `Play.sail` aims at the farthest waypoint in line of sight. `LS_SAVE_IA=1` saves `build/ch6_ia.state` at the race start and stops. Exit 0 = the Mire Light lit; `build/play_ch6.png` | ~15 min |
| `python3 tools/emu/play_ch6_rime.py` | Interlude B and the Rime Light from `build/ch6_lantern.state` (play_ch6_lantern.py writes it): aboard at Veil's quay, the Rime Shelf (the *Tern* talked down), the Brindle morning, over the ice to the Rime Light (braziers, the ice seal, Mira alone: the mirror floor, the sliding ice, Mend on the Hoarfrost, Liss's book, the five lights). Exit 0 = `CH6_END`, saves `build/ch6_rime.state`. `LS_IB_FIGHT=1` fights the *Tern* instead (no crew list; saves nothing) | ~1 min |
| `python3 tools/emu/play_ch7.py` | Chapter 7 (Seabed Gate) from `build/ch6_rime.state`. Exit 0 = pass | |
| `python3 tools/emu/boss_balance.py [names] [-n 20]` | boss difficulty over many seeds: replays each `build/bosses/<formation>.state` (saved by the chain at the boss's first menu) with N battle seeds and the chain's own battle policy; prints win %, party HP left at the victory jingle (median and 10th percentile), lowest HP, fight length. `--json OUT`; `--boss-hp/--boss-atk/--boss-mag X` for a what-if (WRAM only; scales every enemy slot, adds too); `--human` plays like a person (heals at 30% HP instead of 50%, tonics only on someone under 20%, at most 2 a fight; `Play.policy = 'human'`), the policy bosses are tuned against (docs/ECONOMY.md); both policies revive, rescue a swallowed ally and party-heal, `--human` also cures and buffs. Run it before calling a boss too hard or too easy | ~10 s a seed |
| `python3 tools/emu/test_battle_target.py` | regression: heal targeting in battle | seconds |
| `python3 tools/emu/test_battle_memory.py` | regression (after play_ch1-2): target bar + Look, command memory, victory panel waits (playtest p04) | seconds |
| `python3 tools/emu/bd_shots.py [names]` | screenshots of battle backdrops in a real fight (test ROM in Gull Cave, `battle_bg` poked per backdrop; two shots 2.5 s apart show the parallax). Writes `build/bd_shots/` and `build/bd_shots.png`, rebuilds the normal ROM | ~1 min + 20 s each |
| `python3 tools/data/balance.py` | battle math per encounter group and level (optimistic: full HP each fight) | seconds |

Run play_ch1 .. play_ch6, play_ch6_lantern, play_ch6_rime, play_ch7 and play_ch8 after any change to the field, battle, scripts, maps or balance. Each new chapter gets a playthrough script that starts from the previous one's end state (`play_chN.py` writes `build/chN_end.state` + `.rom` hash).
**Don't rebuild while an emulator script runs**: nav reads `build/` and `assets/maps`.

## Pre-push gate (mandatory for every push to dev)
About 17 threads merge into `dev`; one red push stalls all of them. Before **every** push to `dev`:
1. `git fetch origin dev && git merge origin/dev` on your branch (the gate must test what dev will become).
2. `python3 tools/gate.py`: `tools/check.sh` (build + pytest), then the smoke chain (play_ch1, play_ch2), about 8 minutes.
   A docs-only change may run `tools/check.sh` alone.
   Add `--full` (whole chain, about 35 minutes) or `--from play_chN` (the chapter you touched to the end) when you
   change the battle or field engine, scripts, maps, balance, the NMI/WaitFrame path, or anything that changes timing.
   Under `--full` the chain also runs the palette-leak check (`LS_PALCHECK=120`, tools/emu/emu.py `palcheck`): every
   120 frames of lit field it replays the frame with a forced whole-palette upload, and any pixel that differs (rows
   blacked by the extra upload aside) means CGRAM held a colour pal_buf doesn't. Each chapter with leaks gets one
   warning line ("first leak (+N more)"), frames in build/gate/palcheck_<script>/. Run it by hand with
   `LS_PALCHECK=N LS_PALCHECK_OUT=DIR python3 tools/emu/play_chN.py`. The same switch runs `boxcheck` every frame:
   BOXSTALE = while a field text box is up, the BG3 map in VRAM stayed 10+ frames behind bg3_buf (review r10: a
   face's hole left in the box under a whole narration page), and `topbandcheck`: TOPBAND = with a box up, the top
   screen lines black on a frame that follows a lit one (review r11: the NMI's uploads ran past vblank on a new
   speaker's page). The palette check skips frames with other uploads waiting (the field NMI's byte budget would
   hold them back in the replay only).
3. Push only on `gate PASS`. Quote the summary from `build/gate.txt` in your report or merge commit body.
   **Dev moved during your gate?** Fetch and merge again. If that merge is clean (no conflicts) and the new dev
   commits touch none of your files, push right away without a second gate, quoting the gate you ran. Don't loop
   gates against a moving dev. If it conflicts or overlaps your files, resolve and gate again. The dev-health
   thread runs full gates on dev itself and catches interactions between branches.
4. If dev was already red before your merge (the same step fails on plain `origin/dev`), say so to the dev-health
   thread (memory ownership.md) instead of pushing a fix for someone else's area.
The gate lists `retried:` and `lag:` lines as warnings. A retry means a fight was lost on its first seed: tell the
economy/difficulty owner if it's a boss, with `tools/emu/boss_balance.py` numbers.

## Deterministic tests
Fifteen threads merge into `dev`, and any timing change (audio, FX, enemy motion, menus) used to shift the one shared
RNG and flip scripted boss fights. The chain is now built so a fight's outcome depends only on the fight:
- **Two RNG streams in the game.** `Rand`/`RandRange` (rng_state) decide outcomes: encounters, battle rolls, enemy
  choices, drops. `RandFx`/`RandRangeFx` (rng_state+2) are for looks only: battle FX particles, NPC wander, storm
  flashes, title embers. New cosmetic code must use `RandFx` (GOTCHAS "Testing traps").
- **A seed per fight.** When a fight's first command menu opens (no battle roll happens before it), `playkit.Fights`
  writes rng_state from `PLAY_SEED` (default 1), the script, the formation and how many times that script has met it.
  After the fight it writes another, so later encounters don't depend on how many rolls the fight took. Normal play is
  unchanged: only the bots write the seed.
- **A lost fight is replayed like a player reloading.** The bot reloads the first-menu state and fights again with the
  next seed, up to `PLAY_TRIES` attempts (default 3). Every retry prints `** LOST <formation> ... replaying`, the
  result line counts `retries N`, and the chain ends with `retried: ...`. `PLAY_STRICT=1` allows one attempt (fails on
  the first loss). A retry is a balance signal, not noise: check that boss with boss_balance.py.
- **Taps wait for the game.** `Driver.tap` holds a button until the game loop has read it (`pad_held`) and releases
  until it has seen the release, so lag can't eat a menu press. Fights where a tap waited 4+ frames are listed on a
  `lag:` line: that battle runs well under 60 fps.
- **Logs.** Each chain script writes `build/fights/<script>.jsonl`: one line a fight (formation, boss, map, levels, HP
  before, each attempt's seed and result, HP left % at the victory jingle, lowest HP %, lag). Boss fights also save
  `build/bosses/<formation>.state` + `.json` (`PLAY_BOSS_STATES=0` turns that off) for boss_balance.py.
- **Difficulty is measured statistically.** `python3 tools/emu/boss_balance.py` replays each saved boss state with
  20 seeds (`-n`). The boss numbers belong to the economy/difficulty owner (docs/ECONOMY.md); test threads measure and
  report, they don't retune.
- **Play length.** The `result:` line's play time is `play_frames`, which counts field time only (battles and menus
  are left out, ~40% short per the whole-game review r1). The `emulated:` line counts every frame, this chapter and
  the chain total (carried in `<state>.emu` like `.read`); use it plus `reading:` for an honest length.
- **No grinding (default since Dec 15).** play_ch4 (archive_3) and play_ch5 (yard) no longer grind, so the chain shows
  the levels a player reaches by just playing on (the no-grind full chain reached the credits at L45 with 0 retries).
  `PLAY_GRIND=1` brings those loops back. play_ch1 keeps its seabed and gull_1 levelling (the chapter's design: a solo
  L2 Mira can't get through Gull Cave).
- **Watchdog.** A chain script that runs past `PLAY_WALL_LIMIT` seconds (default 2400) fails with `watchdog:` instead
  of hanging the gate.
- Other seeds: `PLAY_SEED=7 python3 tools/emu/play_ch3.py` replays the chapter with a different seed family; a chain
  that only passes on one family is luck.

- `BATTLE_SNAPS=1` makes the bots save battle frames to /tmp/bt (`NNN_FFFFF.png`, battle and frame);
  `BATTLE_SNAPS_EVERY=N` sets the spacing (default 60). The loop starts at the first command menu, so a battle's
  opening frames need a hook on `Emulator.run` instead (read `m7_t` or similar and save `image()`).

## Emulator harness (tools/emu/)
- Cores: libretro snes9x and bsnes, built in `/home/user/ext` (`make` in `ext/snes9x/libretro`; `make target=libretro` in `ext/bsnes`).
  Pick one with `SNES_CORE=snes9x|bsnes`. A fresh container needs them rebuilt:
  `git clone https://github.com/snes9xgit/snes9x /home/user/ext/snes9x && git -C /home/user/ext/snes9x checkout e466fef5 && make -C /home/user/ext/snes9x/libretro` (about 1 min; the pinned commit matches the browser playtest bench, PLAYTEST.md);
  bsnes from `https://github.com/bsnes-emu/bsnes` (`make -C bsnes target=libretro`).
- `emu.py`: `Emulator(rom)`, `.run(frames)`, `.set_buttons(...)`, `.press()`, `.screenshot(path, scale)`, `.wram[...]`, `.read16()`, `.save_wav()`.
  There's also a CLI for quick shots and WAV capture.
- `drive.py`: `Driver` with `r8/r16(sym)` (WRAM by symbol name from `build/lantern.sym`), `pos()`, `tap(button)` (waits until the game loop has read it; `lag_taps`/`lag_max` count the waits), `step(dir, n)`, `face`, `shot`.
- `nav.py`: `Nav(driver)` with `goto(x, y)` (BFS over map collision and NPCs), `talk(dir)`, `finish()` (advance dialogue), `busy()`, `map_name()`.
  Nav knows the map source, not runtime changes like copytile: mark opened cells passable in `n.grid(map)` (`Play.open_cells`).
  Paths never cross a warp cell unless it is the target (so walking past a stair doesn't change maps).
- Reading time: every play script prints a `reading:` line before `result:`, the dialogue a player reads on the way at
  `READ_WPM` 180 words a minute plus `READ_BOX` 1 s per box (playkit `Reading` watches `scr_ptr` for the `ScrT_n`
  labels in `build/scripts/text_ops.json`, one count per box shown, so repeats count). It carries through the chain in
  `build/chN_end.state.read`; add it to scripted time for an honest play length.
- `playkit.py`: `Play` wraps a Driver/Nav with the party battle policy (Lighthouse when two are hurt and Mira is L26+, Mend, tonics strongest first, Glimmer, Undertow; no Arts when silenced; Run from a random fight when no heal is left and everyone is under 35%), `go` (fights on the way, `careful` retreats), `warp_to`, `talk_through`, `open_cells`, `snap`, `report`, and `home` (a callable that walks to a healing spot whenever someone drops under `home_pct`). `ensure_state`/`save_state` chain chapter scripts by ROM hash.
- The bots use items in the field only through `Play.field_heal(pct)` (Items menu: Strong Tonic/Tonic, else Mira's Mend from Arts; reads HP from the `chars` records, not `b_hp`, which is stale outside battle). play_ch5 calls it before the kennel fight and rests at Tamsin's bunk before the chart room: those set fights cannot be retreated from, and the cell fights before them are a coin flip after any timing change. `Play.auto_heal_pct` (play_ch6 sets 40) runs it after every fight that leaves someone under that %, including a revive (Smelling Salts, else Mira's Restore). play_ch6 no longer grinds Gale Rock floor 2 (`grind_floor` runs only with `PLAY_GRIND=1`): the Roc and the Mire hold at the unground level (docs/ECONOMY.md). playkit auto-equips the best gear before each fight. The chapter scripts shop like a player: `Play.buy(...)` pays shop prices into WRAM at each shop point and `auto_charms` hands out charms; `PLAY_NOBUY=1` turns that off (docs/ECONOMY.md). play_ch2 still grinds near Gallow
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
1. `python3 tools/gate.py` passes on the tree merged with origin/dev (see "Pre-push gate"; `--full` for engine changes).
2. **Update the docs in the same commit**: the doc for the system you touched, STATUS.md (what works now, what's left),
   GOTCHAS.md for any trap you hit, and DESIGN.md or CONTENT.md if the content plan changed.
3. Commit to `dev` with the attribution trailer the session gives; push with `git push -u origin dev`.
4. At milestones, open a PR from `dev` to `main`.

## Reviews
Review rounds are run by fresh sessions. The findings live in `docs/reviews/<round>.md`, and fixes are logged in STATUS.md by finding id (C1, M3, m8...).
The game is done only when every exit criterion in STATUS.md is met. Never call a build "final".
