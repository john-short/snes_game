# LANTERN SEA: notes for AI sessions and contributors

An original SNES JRPG. The engine, toolchain, story, art and music are all
AI-generated from scratch in this repo. The one exception: some instruments are
CC0 recordings from VS Chamber Orchestra: Community Edition (allowed by the
project owner; `assets/audio/samples/SOURCES.md`). No external SNES toolchain.

**Start at [docs/README.md](docs/README.md).** It is the knowledge base: what's
where, how to build and test, formats, and the gotchas that cost time before.

Quick facts:
- Build: `python3 tools/build.py` writes `build/lantern.sfc` (LoROM FastROM 4 MB, 8 KB SRAM).
- Test: `python3 -m pytest -q`, then `python3 tools/emu/play_ch1.py`, `play_ch2.py`, `play_ch3.py`, `play_ch4.py`, `play_ch5.py`, `play_ch6.py`, `play_ch6_lantern.py`, `play_ch6_rime.py`, `play_ch7.py`, `play_ch8.py` (exit 0 = that chapter completable; each chains from the previous one's saved state; play_ch8 chains from ch7.state when it matches the ROM, else runs standalone; CH8_FROM picks a standalone start).
- Fights in the chain are seeded per fight and a loss is replayed with the next seed (max 3, `PLAY_STRICT=1` for 1); read the `retries`/`retried:`/`lag:` lines, and measure boss difficulty with `tools/emu/boss_balance.py`, not one run (docs/WORKFLOW.md "Deterministic tests"). Cosmetic randomness must use `RandFx`, never `Rand`.
- **Before every push to dev:** merge origin/dev, then `python3 tools/gate.py` (runs `tools/check.sh` = build + pytest, then the smoke chain play_ch1-2; `--full` for engine/battle/script/map/timing changes). Push only on `gate PASS`. A docs-only change may use `tools/check.sh` alone (docs/WORKFLOW.md "Pre-push gate"). New ROM banks: ask the main build thread, which owns the bank map in docs/ARCHITECTURE.md.
- Current state and known weaknesses: [docs/STATUS.md](docs/STATUS.md). Story and design: [docs/DESIGN.md](docs/DESIGN.md).
- Dialogue strings are pair-compressed by scriptc and expanded by `TextGetc` (docs/FORMATS.md "Event script bytecode"); never read `Str_n` bytes raw.
- Branch `dev` is the working branch; PRs go from `dev` to `main` at milestones.

Rules:
- **Docs are part of every change.** When you add or change a system, format,
  tool or convention, update the matching doc in `docs/` in the same commit.
  Add each new gotcha to [docs/GOTCHAS.md](docs/GOTCHAS.md) as soon as you find it.
- Make every tool, story, art and sound asset ourselves. The only outside assets allowed are CC0 samples
  (instrument or SFX recordings): verify the CC0 licence, import them with a script, list each file's source
  in `assets/audio/samples/SOURCES.md`, and credit the library. No external toolchains.
- Credits must say plainly that the game is AI-made (design, story, code, art, music composed by Claude),
  credit Claude (Anthropic) first, credit the CC0 instrument recordings by library, and name no human
  (DESIGN.md 6b).
- Never call the game "finished". Review rounds decide that (STATUS.md).
