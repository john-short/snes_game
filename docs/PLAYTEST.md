# Human playtests: the browser bench

John (the project owner) is now the human playtester. He deliberately knows nothing about how the game works,
so the game has to teach him through play (docs/ONBOARDING.md). His time is short: we give him **tailored
scenarios** (a ROM + a start point) and record everything ourselves. He opens a link, presses Start, plays.

## Rules (from John, Dec 16)

- Tailored tests only: start exactly where the question is. Never make him replay the game to get there.
- **Double-blind.** Never tell him what is being tested, never ask leading questions. The page shows no internal
  info, scenario ids are neutral (`p01`, not `stairs-test`), and the only question is the optional
  "Anything to add?" at the end. Post the link with a neutral line ("A new playtest is ready").
- We record; he does nothing extra. Recording starts with the game and saves itself every 20 s.
- If a result is critical to the next step (e.g. can a new player get out of the first room), pause that work until
  the recording is in. If not (story, art), carry on meanwhile.
- No controls text inside the game (opening-playtest-fix memory). The bench's "Keys" panel only maps keyboard keys
  to Super Nintendo pad buttons (the hardware, like holding the pad); it says nothing about what buttons do.

## Where things are

| what | where |
|---|---|
| bench page (the artifact) | "Playtest", slug `42be2a99-ec70-4abe-aebc-3351fbf2e96c`, https://claude.ai/artifact/9F23eGwspbkuw59Enzrr59 (private to John; link per scenario: `...#<id>`) |
| page source | `tools/playtest/web/` (`index.html`, `bench.js`, `s9x.js` + `s9x.wasm`, snes9x licence) |
| emulator build | `tools/playtest/wasm/build_wasm.sh` + `frontend.c` (snes9x libretro core -> WebAssembly) |
| make a scenario | `tools/playtest/make_scenario.py` |
| analyse / replay | `tools/playtest/analyse.py` |
| site folder (what the artifact serves) | `/mnt/project-files/playtest/site/` |
| per-scenario private files (ROM, .sym, start state) | `/mnt/project-files/playtest/scenarios/<id>/` |
| scenario notes (what each is for: internal) | `/mnt/project-files/playtest/scenarios.json` |
| analysed recordings | `/mnt/project-files/playtest/recordings/<session id>/report.md` |

## How it works

- **Emulator**: snes9x's libretro core compiled to WebAssembly (emscripten) behind a 100-line frontend
  (`frontend.c`): load ROM, run one frame with a pad mask, framebuffer, audio, save/load state, WRAM. It is the
  **same core and commit** as the headless harness (`tools/emu/emu.py`, `/home/user/ext/snes9x`), so a browser
  session replays frame for frame headless, and save states made by our tools load in the browser.
  `tests/test_playtest_bench.py` checks both (native state -> wasm, same WRAM CRC after 300 frames).
  snes9x's licence allows free non-commercial use and distribution; `LICENSE-snes9x.txt` ships with the page.
- **Pinned core**: snes9x `e466fef5b122825090097eb78370638d554fd492`. A fresh container that clones snes9x
  for `tools/emu` must `git checkout` that commit, or replays may drift (the replay reports any desync).
- **Hosting**: an artifact published from files. The host serves only web file types, so ROMs and states go out
  as JSON (`rom.json`: gzip + base64, with size and sha256), decoded in the page.
- **Controls**: keyboard (arrows; X/Z = A/B, S/A = X/Y, Q/W = L/R, Enter = Start, Shift = Select), any standard
  gamepad (buttons by position, Nintendo layout: bottom = B, right = A, left = Y, top = X; left stick works too),
  and on phones/tablets a **touch pad** (d-pad with sliding and narrow diagonals, A/B/X/Y diamond, L/R,
  Start/Select) laid out under the game in portrait and either side of it in landscape. No zoom/scroll on touch.
  Up+down or left+right together cancel (a real pad can't press both).
- **Timing**: 60.0988 Hz by `requestAnimationFrame` with an accumulator (max 4 frames of catch-up); audio is
  32040 Hz resampled with a small rate nudge to keep about 60 ms buffered. The game pauses (and logs it) while the
  tab is hidden or the "Finish" box is open.

## What is recorded (db of the artifact)

`sessions/<sid>` (one per page visit): scenario id, ROM/state sha256 (as loaded) and the expected ROM hash,
core, bench version, browser, screen, language, the watch list, `frames`, `chunks`, `ended`, `comment` (the
"Anything to add?" text), timestamps.

`sessions/<sid>/chunks/cNNNNN` (one per 20 s): `from`/`to` frame and
- `inputs`: `[frame, mask]` whenever the pad mask changes (libretro bits: B0 Y1 Select2 Start3 Up4 Down5
  Left6 Right7 A8 X9 L10 R11). Frame 0 = the first frame after the ROM (and state) load. This alone replays
  the session.
- `state`: `[frame, map_id, actor_tx, actor_ty, actor_dir, field_mode]` (player = actor 0) when any changes,
  sampled every 6 frames. `field_mode` 1 = an event/text is running. Note: `map_id` is stale (0 =
  abbey_belfry) on the title screen before a game starts.
- `flags`: `[frame, byte, value]` when a byte of the 128-byte event flag block changes; `flags0` = the block at
  frame 0.
- `sync`: `[frame, crc32(WRAM)]` every 300 frames (after that frame ran): replay desync detector.
- `wall`: `[frame, ms since start]` every 60 frames (real time, for hesitation in seconds).
- `events`: `[frame, ms, kind, data]`: start, pause/resume (hidden, finish), blur/focus, input source changes
  (`key`, `pad`, `touch`, combinations), gamepad ids, keys panel, fullscreen, finish.
- `shots`: `[frame, jpeg data URL]` every 30 s (a sanity check; replay gives exact frames).

If saving fails, chunks are kept in the browser's localStorage and the status line says so.

## Make a scenario

```sh
python3 tools/build.py                                   # or --commit SHA below
python3 tools/playtest/make_scenario.py p01 --rom build/lantern.sfc --default --note "Ch1 opening, new game"
python3 tools/playtest/make_scenario.py p02 --commit 7a53b8f9 --state /path/start.state --note "..."
python3 tools/playtest/make_scenario.py p03 --rom build/lantern.sfc --prep mymod:prep  # prep(driver) plays to the start
```

- With no `--state`/`--prep` the scenario is a power-on (title screen -> new game).
- A start state is snes9x's own (`Emulator.save_state()`), so anything our bots reach (`tools/emu/play_ch*.py`,
  `stage_test.py` warps) can be a start point. Release all buttons before saving.
- The script copies the page files and writes `scenarios/<id>/{meta.json,rom.json,state.json}` into the site
  folder, updates `scenarios/index.json` (`--default` = what the bare link opens), keeps the ROM/.sym/state in
  `playtest/scenarios/<id>/` for analysis, and prints the `publish_files` list.
- **Publish**: `publish_files` with slug `42be2a99-ec70-4abe-aebc-3351fbf2e96c`, the printed files (only the
  changed ones are needed; it patches), base_version from `get_artifact`. The tool only attaches files under
  `/home/user`: copy the site folder there first (`cp -r /mnt/project-files/playtest/site /home/user/pt-site`).
  Do not redeclare capabilities (it declares `db` and `ui`); if you ever must, keep both.
- Link: `https://claude.ai/artifact/9F23eGwspbkuw59Enzrr59#<id>`.

## Read and analyse a recording

1. List sessions: `db_list` slug `42be2a99-ec70-4abe-aebc-3351fbf2e96c`, collection `sessions`, `as_file: true`.
2. For the session you want: `db_list` collection `sessions/<sid>/chunks`, `as_file: true`, `limit: 1000`
   (page with `cursor` if there are more).
3. `python3 tools/playtest/analyse.py <sid> <sessions file> <chunks file> [--replay] [--every 30] [--idle 5]`
   writes `playtest/recordings/<sid>/report.md`:
   summary (real/game time, presses per button, input device, pauses, their note), route (map visits with times),
   idle spots (no button for 5+ s, with tile, facing, free roam or text), A presses in free roam that started
   nothing (by tile + facing), wall pushes, flags set/cleared by name, and `route_<map>.png` over
   `build/maps_png/` (red path, green entry, yellow idle rings, blue no-effect boxes).
   `--replay` runs the inputs in the headless core from the scenario's ROM/state, checks every sync CRC
   (reports the first desync) and saves screenshots at map changes, idle spots, no-effect presses and every
   `--every` seconds into `replay/`, plus `final.state` (to continue from where they stopped).
4. Watch for: long idle in free roam (lost), repeated no-effect A on one prop (expects interaction), wall
   pushes (misread the map), Start/menu presses early (looking for help), the note.

## Changing the bench

- Edit `tools/playtest/web/*`, then rerun `make_scenario.py` for any scenario (it recopies the page files) or
  copy them into the site folder, and publish. Bump `VERSION` in `bench.js` when the recording format changes
  and update this doc and `analyse.py` together.
- Rebuild the emulator only with `build_wasm.sh` (pinned commit). Keep emscripten's in-memory FILESYSTEM:
  with `FILESYSTEM=0` snes9x believes an MSU-1 file exists and its states grow an MSU block that the native
  core refuses (GOTCHAS).
- Test locally: serve the site folder (`python3 -m http.server`), open it in Playwright with a stand-in
  `window.claude = {use: async () => ({doc: path => ({set, update})})}`, play with key/touch events, dump the
  store, and feed it to `analyse.py --replay` as `{"session": {...}, "chunks": [...]}`.
