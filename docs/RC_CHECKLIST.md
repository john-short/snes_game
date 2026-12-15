# Release-candidate checklist

The game is done only when every row below is at the bar (quality-bar policy, STATUS.md "Exit criteria").
This file is the one place that lists each area's **latest** review score against that bar. Update it
whenever a review lands or a fix round changes an area. It is a working list, never a "finished" claim.

**The bar for an area:** its latest independent review scored it **8.5 or higher**, with **no open P1**,
and that review was done **on the area's current content** (a fix round after the review makes it
"stale" until it is re-reviewed). Art rounds r10-r11 used 8.5-9 as "polished"; the Flats were the first
area to pass.

Status key: **AT BAR** / **STALE** (fixed since the last review, needs a re-review) / **BELOW** (reviewed
on current content and under 8.5 or has an open P1) / **NEVER** (no review of this aspect).

Last updated: Dec 15 (whole-game play r1 on dev c3dccee). Review reports are in project files `milestones/`
and `reviews/`; the memory notes named in the last column summarise them.

## Game-wide exit criteria

| Criterion | State | Evidence | What is missing |
|---|---|---|---|
| New Game to credits, no softlocks | Bot passes | whole-game play r1 (c3dccee): standard chain 0 retries; a never-grinds chain (grind loops removed) also reaches the credits, 1 Argus retry | No hand-play yet (bots path optimally); no softlock or sequence break found |
| 8-15 hours first playthrough | **MET** | whole-game play r1 (c3dccee): ~13.1 h first play (range 10.3-15.0), timed with fights + reading; 10.8 h even at bot speed | Back third is thin on play: reading 51% of Ch8, 63% of IB+Rime; Ch7/Ch8/Rime dungeons 4-8 bot min of field each |
| Every area own art + music, no placeholders | Mostly | All 32 battle backdrops painted (no legacy one-palette left); Ch6-8 sculpt enemies replaced (sprites-fix r1) | STATUS "Working" still says 31 placeholders / 71 enemies: stale text. Hoarfrost has no cue of its own. Meridian bow/stern not built |
| Save/load in bsnes | Partly | Ch6 save/load on bsnes 9.5 (story-music r1) | Never checked on bsnes after the UI file-screen rewrite, Options SRAM, Ch7-8; old .srm show wrong chapters when flag numbers move |
| Reviewers find only nits everywhere | BELOW | see tables | Only the Flats, Archive and (pending r12) abbey are near the bar |

## Areas, by chapter

| Area | Aspect | Latest score | Review (commit) | State | Open / what's below the bar |
|---|---|---|---|---|---|
| Title + prologue | art | title 7.5, prologue 6 | early-art r2 (320d887) | STALE | storm fixes d5e305f unreviewed; title credits on moon reflection |
| Brindle village, bay, rooms | art | top 5.5, bay 7, rooms 6 | early-art r2 | STALE | 7bf37de lanes/plaza/boards unreviewed; house shadows (tileset full); scale (style S16) |
| Chapel, lighthouse | art | 5 / 5 | early-art r2 | STALE | shafts + stone floor added 7bf37de |
| Gull Cave | art | 6 | art-r4 / early-art r2 | BELOW | wet/dry floor, taller north faces, gull_1 vs `cave` backdrop colour; 1-cell rim jogs |
| Ch1-2 | play/story | story 7.5 whole-game | story-music r1 | STALE | story items 1-21 fixed 9166200; no Ch1-4 play review since revision round 1 |
| Dry Flats | art | 9 | art-r11 (0175f56) | AT BAR | nits: arm-end hook, mirrored funnel, straight trail |
| Port Gallow town / quay / rooms | art | 6 / 7 / 6 | early-art r2 | STALE | Gallow drop shadows 7bf37de; checker paving; quay tide mark |
| Corvane quay scene | art/staging | 6 | art-r4 | BELOW | hulk off-frame; never re-reviewed after r4 fixes 6b92d38 (so STALE too) |
| Sunken Abbey | art | 8.5 | art-r11 (0175f56) | STALE | belfry empty hanger (r11 blocker) needs r12 to confirm |
| Pilgrim road | art | 6.5 | early-art r2 | STALE | curve + clustered props 7bf37de |
| Halvard | art | 5 | early-art r2 | STALE | wreck_tar/wet variants 7bf37de |
| Veil city / inn / study | art | 5 / 5.5 | early-art r2 | STALE | full redraw by Veil-city thread (painted-whole kit) never reviewed |
| Archive Tower | art | 9 | art-r11 | AT BAR | Pulp line fix in r11; A1 thin (nit) |
| Ch3-4 | play/balance | - | economy r1 covers curve | NEVER (since rev 1) | no Ch3-4 play review since revision round 1 |
| Ch5 Shoals + Fort | story 8, field art 5.5, battle art 7.5, HW 7.5, music 7.5, balance 6, bugs 7 | ch5-r2 (0175f56) | STALE | huge fix rounds since (sight cones, Hob follower, Kestrel, Shoals redraw, interiors, night bake); open: Hob mid-fight wound, keep runner ladder read, causeway repeat |
| Ch6 Skerry isle / floors | art | 4.5 / 3.5 | ch6-art r1 (88cbab1) | STALE | towers r1 identity pass + isle dressing unreviewed |
| Ch6 Hask | art | 5 | ch6-art r1 | STALE | thatch/shore props 430fe55 |
| Ch6 Gale Rock | art | 6.5 | ch6-art r1 | STALE | Gale art pass; turret roofs open (tileset full) |
| World map (Mode 7) | art | 6.5 | early-art r2 | STALE | rim fog/horizon fix d5e305f; terrain still blocky (ch6 open list) |
| Ch6 tier 1 | play/balance | 5.5 | ch6-review r1 | STALE | all P1s fixed; boss HP pass 0dda61f |
| Ch6 | story | 6.5 | ch6-story r1 | STALE | P1s fixed (STATUS "Ch6 story review r1 fixes") |
| Ch6 | music | 5 | ch6-audio r1 | STALE | vibrato bug fixed game-wide; partials/clashes worked by audio thread |
| Veil Lantern | art | siege 4, floors 4.5, lens 6, battles 8.5 | veil-mire-art r2 (ac670e1) | STALE | phantom tiles, siege, beams fixed after; never re-reviewed |
| Mire Light | art | isle 5, floors 6, lamp room 3.5, battles 8 | veil-mire-art r2 | STALE | towers r1 identity; lamp room lamp |
| Lantern / Mire / Interlude A | play | 6 | veil-mire-play r2 | STALE | race garbage screen, fog chests, order wipe fixed after |
| Lantern / Mire | audio | 7 | veil-mire-audio r2 | STALE | fixes milestone veil-mire-audio-r2-fixes |
| Interlude B + Rime Light | all | 5.5 | rime r1 (b81da70) | STALE | P1s fixed 5697757/7ac1121; Rime art post-pass; chain wipe on rime1 fixed |
| Ch7 Seabed Gate M1 (stair, causeway, sluice) | art | - | none dedicated | NEVER | only M2 rooms had an art review |
| Ch7 | play/balance | 6 | ch7-play r1 (78d57da) | STALE | fixed 4ee3610 (sluice redesign, encrare/calm, boss buffs, Brask gate) + hold room and 3 more chests (this round) |
| Ch7 Meridian / duel / camp | art | 4.5 | ch7-m2-art r1 (78d57da) | STALE | hull redraw 878b5b7, deck/qd backdrops; open: bow/stern, guns showcase #10, field list |
| Ch7 M2 | script | 7 | ch7-m2-script r1 | STALE | all P1s fixed |
| Ch7 M2 + Warden + ending | audio | 6.5 | audio-ch7m2-ending r1 (3f99f32) | BELOW | verse lead-in gaps, medley hard cuts, fiddle zone (sent to audio thread) |
| Ch8 Deep Clock | art | 4 | ch8-art r1 (22cecaa) | STALE | PR #7 art fix (Mode 7 face, swing pendulums, dim, backdrops) unreviewed |
| Ch8 | play/puzzles | 5.5 | ch8-play r1 | STALE | M2 + fixes since; pendulum, wells, gear puzzle reworked? needs re-check |
| Ch8 + ending + credits | script | 7.5 (ending 8.5-9.5, credits 9.5) | ch8-script r1 | STALE | P1s fixed 5b11f9c |
| Ch7-8 | music | 7.5 | music-ch78 r1 | STALE | fiddle shrill / clicks sent to audio thread |

## Cross-cutting systems

| System | Latest score | Review | State | Open |
|---|---|---|---|---|
| Menus / UI / file screen | 5 | ui r1 (b81da70) | STALE | three fix rounds (Options, VWF menus, battle relayout, file screen) never re-reviewed |
| Battle presentation / FX | 7 | presentation r2 (1f0b6f1) | STALE | r3 lag cut + per-enemy FX; open P1s Lighthouse heal visibility, Hermit King blob, victory clip |
| Cutscene staging | 6 | cutscene r2 (1038db8) | BELOW | duplicate cast in r6_seal, b6_tern slots, Hask garbled cast, box hides speakers |
| Hardware showcase | 6 | presentation r1 | STALE | many set pieces since (hwfx, Codex chart, Ch8 Mode 7 face, Argus turret); never scored as a whole |
| Character + enemy sprites | 6 | sprites r1 (8896417) | STALE | fix parts 1-3, field cast r1-r2 unreviewed |
| Battle party (painted heroes) | - | none | NEVER | redraw merged; no independent review |
| Portraits + emotes | - | portraits-r1/r2 milestones only | NEVER (independent) | |
| Whole-game style cohesion | 5 | style r1 (390b4ee) | STALE | S1/S3/S4 worked; r2 needed |
| Economy / level curve | 4.5 | economy r1 (b81da70) | STALE | fix pass 06415b8 + boss pass 0dda61f; open: Arts after L36, Ch8 levels 43-47 |
| Soundtrack as a whole | 7 | story-music r1 | STALE | many audio passes since |
| SFX set | - | sfx-r1 milestone (builder) | NEVER (independent) | |
| Whole story read | 7.5 | story-music r1; read-through f42c72e | STALE | |
| Docs accuracy | 8 (Ch5 only) | ch5-r2 | NEVER (whole) | STATUS "Working" section is stale (song/enemy counts) |
| Length | 13.1 h (10.3-15.0) | whole-game play r1 (c3dccee) | MET | see exit criteria |
| Whole-game flow / pacing / curve | 7 (per chapter 5.5-7.5) | whole-game play r1 (c3dccee) | BELOW | P1: final boss easiest since Ch5 (Warden face low 64% human policy vs Corvane 37%); Gale Rock has no save inside; nothing points to Veil after the Mire; Ch8 Hall 11 min reading in one room. Report: milestones/whole-game-play-r1/report.md |

## Suggested review queue (highest value first)

1. ~~Whole-game length + human-style playthrough~~ done: whole-game play r1 (c3dccee), 7/10, 13.1 h,
   length criterion met. Re-run after the P1 fixes (final boss, Gale save, Veil pointer, Ch8 pacing).
2. **Ch7 whole chapter** (M1 art never reviewed; M2 art/play/script all stale after fixes).
3. **Ch8 art r2 + play r2** (art PR #7 and M2 fixes unreviewed; 4/10 and 5.5/10 on record).
4. **Ch6 combined re-review** (Skerry/Hask/Gale/world, Lantern, Mire, Interludes, Rime): most stale
   scores in the game are here, all under 6.5.
5. **UI r2** and **sprites/battle party/portraits r2** (cross-cutting, players see them every minute).
6. **Early-game art r3** (Ch1-4 towns, Veil city redraw, Gull Cave) and **abbey r12** (confirm the
   hanger fix to move it AT BAR).
7. **Ch5 r3** (many fixes since r2), **style r2**, **cutscene r3**, **economy r2**, **soundtrack r2**,
   **bsnes save/load r2** (file screen, Options, late chapters), **docs accuracy**.
