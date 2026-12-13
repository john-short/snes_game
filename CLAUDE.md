# LANTERN SEA: notes for AI sessions and contributors

An original SNES JRPG. The engine, toolchain, story, art and music are all
AI-generated from scratch in this repo. There are no third-party assets and no
external SNES toolchain.

**Start at [docs/README.md](docs/README.md).** It is the knowledge base: what's
where, how to build and test, formats, and the gotchas that cost time before.

Quick facts:
- Build: `python3 tools/build.py` writes `build/lantern.sfc` (LoROM FastROM 4 MB, 8 KB SRAM).
- Test: `python3 -m pytest -q`, then `python3 tools/emu/play_ch1.py`, `play_ch2.py`, `play_ch3.py`, `play_ch4.py` (exit 0 = that chapter completable; each chains from the previous one's saved state).
- Current state and known weaknesses: [docs/STATUS.md](docs/STATUS.md). Story and design: [docs/DESIGN.md](docs/DESIGN.md).
- Branch `dev` is the working branch; PRs go from `dev` to `main` at milestones.

Rules:
- **Docs are part of every change.** When you add or change a system, format,
  tool or convention, update the matching doc in `docs/` in the same commit.
  Add each new gotcha to [docs/GOTCHAS.md](docs/GOTCHAS.md) as soon as you find it.
- Make every tool, story, art and sound asset ourselves. Don't add external assets or toolchains.
- Credits must say plainly that the game is entirely AI-generated, credit
  Claude (Anthropic) first, and name no human (DESIGN.md 6b).
- Never call the game "finished". Review rounds decide that (STATUS.md).
