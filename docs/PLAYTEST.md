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

## John is a one-shot fresh player (Dec 16)

He has seen only the opening up to the first lighthouse (and some maps in art reviews). Once he learns a mechanic,
he can never again show us how a newcomer meets it; the next fresh player is far less available. So:
- **Every session must count**: record everything (below), analyse it, then debrief him.
- **A scenario ships only when every lesson it introduces is in its final form** (the onboarding thread signs it
  off). Fixing a lesson after he has met it can't be re-tested on him.
- **Scenarios run in order and join up**: each starts where the previous one ended, so earlier lessons carry
  forward and nothing he hasn't learned is skipped (see "Test schedule").
- Each scenario has a **private expected-outcomes file** (what we hope he does, with windows for "too early" and
  "late"); only we see it. He won't look at scenario files.

## Test schedule (draft for the onboarding thread to confirm; ladder = ONBOARDING.md section 5)

| # | id | starts | ends (`--stop`) | first meets (ladder) |
|---|---|---|---|---|
| 1 | p01 | power-on (title, new game) | entering `gull_1` (the cave under the lighthouse) | A1 move/turn/bump, A2 things respond to A, A3 the note, A4 the way forward, A5 talking, A6 chests, A7 shrine (show), A8 changing the world (crates, trapdoor); optional shop and inn in Brindle |
| 2 | p02 | where p01 ended | onto `flats` (end of Ch1) | B1 first fight, B2 light hurts dark things (Glimmer, weakness feedback B0), B3 healing, A7 shrines (confirm/twist), A8 twist (sluice), B4 bosses change, B5 show; first game over/retry if it happens |
| 3 | p03 | where p02 ended | Osk joins | A9 ways that open later, A10 trails, A5 test (talk to the right person), Gallow shop/inn, equipment |
| 4 | p04 | where p03 ended | end of Ch2 (Bilge Queen) | B6 a partner's verb, C5 Mawline crossing, C7 asking Osk, A8 test (capstan), B5 test (fire for shells) |

Later chapters follow the same pattern once their new mechanics are final (Ch3 Arts, Ch4 puzzles, Ch5 Mode 7, ...).
Between sessions: analyse, debrief, fix what failed (for the *next* fresh player), then ship the next scenario.

**Joining up.** If the ROM did not change, the next scenario starts from his own `final.state` (written by
`analyse.py --replay`). If it did change, a state from one build is NOT valid on another (RAM layout moves;
it loads and runs garbage): make the start state on the new build with a bot (`--prep`, or the `play_chN.py`
helpers) at the same point, and match what matters from his run (party level, key items) as closely as the bot
allows; note the differences in the scenario note.

## Pre-registered protocol (per scenario, private, written BEFORE he plays)

John asked for a scientific approach: if he fails, we must be able to tell *why* (e.g. lost a fight with a bag
of Tonics: didn't know items existed / didn't know what they do / chose wrong / saved them out of loss
aversion). So every scenario gets `protocol.md` (`make_scenario.py --protocol`) and `expect.json` before the
link goes out, and we don't edit them after seeing the data (add a dated "post-hoc" section instead).

```markdown
# Protocol p02 (written <date>, build <commit>)
## Hypotheses (one per lesson the scenario introduces)
H1. In the first fight at <35% HP he uses a healing item before dying.
## Observables (all from the recording)
- battle choices per member (Fight/Arts <name>/Item <name>/Guard/Run), command-list cursor moves (browsing),
  lowest HP, healing items held at battle start, Item commands used, result, game over
- menu visits and which main-menu rows he touched (Items, Arts, Equip, Status, Order, Options, Save)
- inventory changes with time and place, time split, idles, no-effect presses
## Competing explanations for a failure, and what tells them apart
| explanation | recording signature | debrief signal |
| didn't know items exist | never opened Item in battle, never touched Items in the menu | open answers never mention items |
| didn't know what they do | opened the Item list (cursor moves) but closed it | follow-up answer is unsure about effects |
| chose the wrong thing | used a non-healing item / Arts at low HP | describes a different goal |
| loss aversion | knew (used one earlier / viewed list) but held 3+ at death | says they were saving them |
## Pass / fail thresholds (also in expect.json)
H1 passes if an Item command with a healing item happens below 35% HP in fight 1 or 2.
## Debrief
Stage 1 (open, on screenshots): picked by analyse.py, neutral.
Stage 2 follow-ups (expect.json "followups"; shown only after stage 1 is answered and locked):
"What did you know about the things you were carrying?"  (asks about knowledge, names no item or action)
```

Rules for questions: stage 1 never names anything; stage 2 may name a broad category the player has
certainly seen (the things you carried, the menu) but never the intended action, the answer, or that it was
expected. Stage 1 answers lock before stage 2 appears (funnel debriefing), so specific questions can't colour the
open answers.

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
| analysed recordings | `/mnt/project-files/playtest/recordings/<session id>/` (report.md, route_*.png, replay/, final.state, debrief.json, debrief_notes.json) |
| expected outcomes + protocol (private) | `/mnt/project-files/playtest/scenarios/<id>/expect.json`, `protocol.md` |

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
- **Snapshot** (bench-3, John asked Dec 16): a bar button that pauses the game and opens a picture of the screen
  at 2x (512x448). He draws on it with a finger or the mouse (red/yellow/blue, Undo, Clear), writes a comment and
  presses Save; the game resumes. Saved to `notes/<sid>-<nn>` (`sid, n, frame, t_ms, at, comment, strokes,
  watch` (the latest watch values: map and tile), `img` = JPEG data URL of picture + drawing, ~100 KB), or to
  localStorage `pt-note-<id>` if the db fails. The chunk events log `snap_open`, `snap` / `snap_cancel` and a
  pause/resume with reason `snap`. While it is open the page state is `snap` (the loop keeps running, paused).
  Landscape phones put the picture left and the tools right.

## What is recorded (db of the artifact)

`sessions/<sid>` (one per page visit): scenario id, ROM/state sha256 (as loaded) and the expected ROM hash,
core, bench version, browser, screen, language, the watch list, `frames`, `chunks`, `ended`, `comment` (the
"Anything to add?" text), timestamps.

`sessions/<sid>/chunks/cNNNNN` (one per 20 s): `from`/`to` frame and
- `inputs`: `[frame, mask]` whenever the pad mask changes (libretro bits: B0 Y1 Select2 Start3 Up4 Down5
  Left6 Right7 A8 X9 L10 R11). Frame 0 = the first frame after the ROM (and state) load. This alone replays
  the session.
- `state`: one row of the session's `watch` list (in order) whenever any value changes, sampled every 6 frames.
  bench-2 watches `map_id, actor_tx, actor_ty, actor_dir, field_mode, text_open, spc_song, bt_on, bt_form,
  bt_result, m_main, m_cur, gold` (player = actor 0). `field_mode` 1 = an event script runs, `text_open` = a
  dialogue box is up, `bt_on` = in battle, `spc_song` tells victory/game over, `m_main`/`m_cur` = menu cursors.
  Also `bt_member, bt_cursor, bt_mcur` (who is choosing a battle command, command-list cursor).
  `map_id` is stale (0) on the title screen: the analysis counts play from the first map change.
- `flags` / `inv` / `chr` / `bst` / `bcmd`: `[frame, byte, value]` when a byte changes in the event flags (128),
  inventory (256 item counts), character records (`chars`, 4 x 64, CHR_* offsets: HP, LP, level), battle
  HP/max HP/LP (`b_hp`.., 48) or battle commands (`b_cmd`/`b_arg`/`b_target`, 48: what each combatant chose);
  `<key>0` = the block at frame 0. The analysis reads a member's choice when `bt_member` moves on.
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
python3 tools/playtest/make_scenario.py p01 --commit d2b99615 --stop map:gull_1 --expect expect_p01.json --default
```

- `--stop map:NAME | flag:F_NAME | tile:MAP,X,Y` ends the session there: the game pauses and a neutral
  "That's the end of this session. Thank you!" + "Anything to add?" appears. Use it so he doesn't wander into
  the next scenario's lessons.
- `--expect FILE` (private, copied to `playtest/scenarios/<id>/expect.json`, never into the site):

  ```json
  {"notes": "what this scenario is for",
   "goals": [{"id": "g1", "what": "reads the desk note", "flag": "F_NOTE", "early_s": 20, "late_s": 240},
             {"id": "g2", "what": "leaves the house", "map": "brindle", "late_s": 420},
             {"id": "g3", "what": "stands at the stair head", "tile": ["tolle_2f", 12, 5]}]}
  ```
  Goal kinds: `flag`, `map`, `tile` [map,x,y] (stands there), `talk` [map,x,y] (a text box opens while facing
  that cell: NPCs, chests, shrines, props), `battle_map` NAME (a fight starts there), `choice` REGEX (a party member's battle command, matched
  case-insensitively against e.g. `Arts glimmer`, `Item tonic`, `Fight`; narrow it with `form` FORM_X, `map_of` NAME,
  `member` N), `gameover: true` (first game over), and `metric`:
  `first_a_effect` (first A press in free roam that something answers) or `silent_a` (count of A presses in free
  roam that nothing answers within 40 frames, over `window_s`, pass if at most `max`) or `talk_count` (distinct cells
  that opened a text box on `map`, pass if at least `min`: "does he still try furniture here?").
  Modifiers: `after: <id>` (time measured from that goal instead of t0), `before: <id>` (only counts if hit
  before that goal), `bad: true` (hitting it is a failure signal, e.g. a fallback hint fired), `optional: true`
  (not reaching it is fine), `early_s` / `late_s` (the window). Order matters: `after`/`before` refer to goals
  listed earlier. Top-level `"t0": {goal}` sets time zero (e.g. `{"flag": "F_WOKE"}` = first control); without
  it t0 is the first map change.
  The report marks each goal as expected, too early, LATE, NOT REACHED, skipped (optional), or SIGNAL/ok for
  `bad` goals. Both directions matter: too early can mean the game gave it away. A real example:
  `/mnt/project-files/playtest/scenarios/p01/expect.json`.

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

## Start points from the bots

`tools/playtest/capture.py` runs a chain bot unchanged and saves a state the first time each point is reached
with the player in control (no event, text box or battle; then it idles until 90 frames of control at full
brightness on the same map, so a map-entry cutscene or fade is not captured):

```
python3 tools/build.py
python3 tools/playtest/capture.py tools/emu/play_ch1.py --at map:gull_1=/tmp/p02.state --at map:flats=/tmp/p03.state
python3 tools/playtest/capture.py tools/emu/play_ch2.py --at flag:F_OSK_JOINED=/tmp/p04.state   # chains from build/ch1_end.state
python3 tools/playtest/make_scenario.py p02 --rom build/lantern.sfc --state /tmp/p02.state --stop map:flats ...
```

All scenarios of a batch must come from the same build as the bot run (a state is only valid on its own ROM).
`--merge-from REC.json` (a combined `{"session","chunks"}` recording) copies the tester's own end-of-session
party block, inventory, gold and flags into each saved state, so the next scenario continues from what he did
(his levels, items kept or spent), not from the bot's run. Pass `--merge-sym` = the .sym of the ROM he played (`playtest/scenarios/<id>/lantern.sym`): flag NUMBERS move
between builds (PR 222 shifted 323 of them), so flags are copied by name; the tool refuses if `chars`, `inventory`,
`gold`, `flags` or the `ITEM_*` ids moved.
The merged save block is also copied into `CHECKPOINT` (`$7E3800`, game over "Try Again"); without that a game over
restored the bot's progress (p02, Dec 16: he came back at the bot's level 6).
Checked Dec 16 on dev 2cf8627: gull_1 (4,4), flats (9,14 at the cave mouth), gallow_harbour after Osk joins (9,9).

`--since flag:F_X | map:NAME` (with `--merge-from`): the point where his recording stopped. Flags the bot sets
after that point (the scenes past his stop, e.g. Teo carried back after the Queen) are kept on top of his merged
flags; without it his end flags clear them (p05 first capture had TEO_INN cleared and replayed the rescue).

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
   The report also has: time split (free roam / text box / event / battle), battles (formation, length, result,
   inputs, each member's choices with Art/item names, command-list browsing, lowest HP, healing items held vs
   Item commands used when HP fell below 35%), game overs, menu visits (Start in free roam, cursor moves before walking on), items gained/used,
   expected outcomes (with `expect.json`) and the debrief moments.
   His snapshots: `db_list` collection `notes`, `as_file: true`, and pass the file with `--notes FILE`; the
   report lists this session's ones right after his note (time, map + tile, comment) and writes the pictures to
   `notes/NN.jpg`. They are his own words: read them before anything inferred, and keep them out of debrief
   questions (he already told us).
4. Watch for: long idle in free roam (lost), repeated no-effect A on one spot (expects interaction), wall
   pushes (misread the map), going back into a room (looking for something), early menu visits (looking for
   help), fast text paging (not reading), the note.

## Debrief (after every session)

John can answer questions about his choices afterwards; only we know what each scenario tested, so the questions
must not reveal it (never "why didn't you find the stairs?", which names the test and biases the answer).

1. `analyse.py --replay` picks up to `--moments` (8) notable moments: long idles in free roam, repeated
   no-effect presses, repeated wall pushes, going back into a room, menu visits, game overs, long stays in one
   map. Each gets a screenshot from the replay and one of four neutral open questions ("What were you thinking
   at this point?", "What were you trying to do here?", "What did you expect to happen here?", "What was going
   on for you here?"), plus a closing "Anything else you remember about this session?". The internal reason
   for each moment stays in `debrief_notes.json` and the report, never in what he sees.
2. Read the moments; drop any whose screenshot itself gives the answer away (e.g. the solution on screen with a
   pointer-like framing), and re-run with `--moments` if needed. Never add questions that name an object,
   place or mechanic.
3. Publish: `db_write` slug `42be2a99-...`, op `set`, path `debriefs/<sid>`, data = the contents of
   `debrief.json` (under 256 KB; images are half-size JPEGs).
4. The coordinator sends John the link `https://claude.ai/artifact/9F23eGwspbkuw59Enzrr59#debrief-<sid>` with a
   neutral line ("A few questions about your last session"). The page shows each screenshot with its question
   and a text box; answers save as he types to `debrief_answers/<sid>` (`{answers: {m1: ..., closing: ...}}`).
   If `expect.json` has `followups`, a Next button locks the stage-1 answers and shows them (`f1`, ...;
   `answers._stage` = 2 once he moved on).
5. Read them with `db_get` `debrief_answers/<sid>`, add them to the report, and only then decide fixes.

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
