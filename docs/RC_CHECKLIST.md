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

Last updated: Dec 15 (whole-game play r1; early-art r3, Ch5-6 field art r1, Ch7+towers art r3, Ch8 art r3 + play r2, UI r3, battle FX r3, cutscene r3, sprites r2, economy r2). Review reports are in project files `milestones/`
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
| Title + prologue | art | title 8, prologue 6.5 | early-art r3 (Dec 15) | BELOW | prologue light; title close to the bar |
| Brindle village, bay, rooms | art | top 6, bay 7, rooms 6.5 | early-art r3 | STALE | Brindle repainted whole and split village/bay (PR #59) after r3 |
| Chapel, lighthouse | art | 6 / 6.5 | early-art r3 | BELOW | chapel flag floor wallpaper; lighthouse lens |
| Gull Cave | art | 6.5 | early-art r3 | BELOW | north faces still short; gull_4 |
| Ch1-2 | play/story | story 7.5 whole-game | story-music r1 | STALE | story items 1-21 fixed 9166200; no Ch1-4 play review since revision round 1 |
| Dry Flats | art | 9 | art-r11 (0175f56) | AT BAR | nits: arm-end hook, mirrored funnel, straight trail |
| Port Gallow town / quay / rooms | art | 6 / 7 / 6.5 | early-art r3 | STALE | Gallow town redraw (PR 56) after r3 |
| Corvane quay scene | art/staging | 6 | art-r4 | BELOW | hulk off-frame; never re-reviewed after r4 fixes 6b92d38 (so STALE too) |
| Sunken Abbey | art | 8.5 | art-r11 (0175f56) | STALE | belfry empty hanger (r11 blocker) needs r12 to confirm |
| Pilgrim road | art | 6.5 | early-art r2 | STALE | curve + clustered props 7bf37de |
| Halvard | art | 5 | early-art r2 | STALE | wreck_tar/wet variants 7bf37de |
| Veil city / inn / study | art | 5 / 5.5 | early-art r2 | STALE | full redraw by Veil-city thread (painted-whole kit) never reviewed |
| Archive Tower | art | 9 | art-r11 | AT BAR | Pulp line fix in r11; A1 thin (nit) |
| Ch3-4 | play/balance | - | economy r1 covers curve | NEVER (since rev 1) | no Ch3-4 play review since revision round 1 |
| Ch5 Shoals + Fort | field art 6 (Shoals 6.5, Kestrel 6, fort outdoors 5.5); story 8, battle art 7.5, HW 7.5, music 7.5, balance 6, bugs 7 (r2) | ch56-field-art r1 (Dec 15) + ch5-r2 | BELOW (art) / STALE (rest) | yard roofs slabs, Kestrel too dark, fort ground saturated; fort outdoors r1 in progress |
| Ch6 Skerry isle / floors | art | isle 6 / floors 6.5 | ch56-field-art r1 + ch7-towers-art r3 | BELOW | isle ground no ember key colour |
| Ch6 Hask | art | 6.5 | ch56-field-art r1 | BELOW | six identical longhouses, empty south half |
| Ch6 Gale Rock | art | isle 6.5 / floors 7 | ch56-field-art r1 + ch7-towers-art r3 | BELOW | one-value ground, wind hall streaks read as water |
| World map (Mode 7) | art | 6.5 | early-art r2 | STALE | rim fog/horizon fix d5e305f; terrain still blocky (ch6 open list) |
| Ch6 tier 1 | play/balance | 5.5 | ch6-review r1 | STALE | all P1s fixed; boss HP pass 0dda61f |
| Ch6 | story | 6.5 | ch6-story r1 | STALE | P1s fixed (STATUS "Ch6 story review r1 fixes") |
| Ch6 | music | 5 | ch6-audio r1 | STALE | vibrato bug fixed game-wide; partials/clashes worked by audio thread |
| Veil Lantern | art | floors 6, battles 8.5 | ch7-towers-art r3 | BELOW | see ch7-towers-art-r3 part 2 |
| Mire Light | art | floors 6, battles 8 | ch7-towers-art r3 | BELOW | stepped fog edge; isle not scored |
| Lantern / Mire / Interlude A | play | 6 | veil-mire-play r2 | STALE | race garbage screen, fog chests, order wipe fixed after |
| Lantern / Mire | audio | 7 | veil-mire-audio r2 | STALE | fixes milestone veil-mire-audio-r2-fixes |
| Interlude B + Rime Light | art 5.5-6.5 (isle 5.5, shelf 6.5, glass 6, top 6); all else 5.5 (r1) | ch56-field-art r1 + rime r1 | BELOW (art) / STALE | Rime isle = Skerry template recoloured; 63% reading over a 4-min dungeon |
| Ch7 Seabed Gate M1 (stair, causeway, sluice) | art | gate fields 7, sluice 7 | ch7-towers-art r3 | BELOW | oval pads in M1 |
| Ch7 | play/balance | 6 | ch7-play r1 (78d57da) | STALE | fixed 4ee3610 (sluice redesign, encrare/calm, boss buffs, Brask gate) + hold room and 3 more chests (this round) |
| Ch7 Meridian / duel / camp | art | overall 7: gun deck 7.5, quarterdeck 7.5, hold 6, battery 7.5, duel 8, camp (r2) 4.5, broadside FX 6.5 | ch7-towers-art r3 | BELOW | hold fight on the sluice backdrop; broadside white frame; camp fire unlit |
| Ch7 M2 | script | 7 | ch7-m2-script r1 | STALE | all P1s fixed |
| Ch7 M2 + Warden + ending | audio | 6.5 | audio-ch7m2-ending r1 (3f99f32) | BELOW | verse lead-in gaps, medley hard cuts, fiddle zone (sent to audio thread) |
| Ch8 Deep Clock | art | 7.5 | ch8-art r3 (Dec 15) | BELOW | see ch8-art-r3 |
| Ch8 | play/puzzles | 6.5 | ch8-play r2 (Dec 15) | BELOW | see ch8-play-r2; Warden too easy (whole-game r1) |
| Ch8 + ending + credits | script | 7.5 (ending 8.5-9.5, credits 9.5) | ch8-script r1 | STALE | P1s fixed 5b11f9c |
| Ch7-8 | music | 7.5 | music-ch78 r1 | STALE | fiddle shrill / clicks sent to audio thread |

## Cross-cutting systems

| System | Latest score | Review | State | Open |
|---|---|---|---|---|
| Menus / UI / file screen | 7.5 | ui r3 (Dec 15) | BELOW | ui-fix r4-r6 in flight |
| Battle presentation / FX | 6.5 (now covers Ch7-8) | battle-fx r3 (Dec 15) | BELOW | finale fights; boss intro letterbox bars mid-screen |
| Cutscene staging | 6.5 (readability 8.5, relights 8, Hask elders 4.5, Ch8 Hall 4) | cutscene r3 (Dec 15) | BELOW | Hask garbled cast, Hall pop-ins, Orla off screen; top-edge junk fixed since (PR 35) |
| Hardware showcase | 6 | presentation r1 | STALE | many set pieces since (hwfx, Codex chart, Ch8 Mode 7 face, Argus turret); never scored as a whole |
| Character + enemy sprites | 7 | sprites r2 (Dec 15) | BELOW | all r1 P1s fixed, no placeholders; Drowned Marine plain |
| Battle party (painted heroes) | - | none | NEVER | redraw merged; no independent review |
| Portraits + emotes | - | portraits-r1/r2 milestones only | NEVER (independent) | |
| Whole-game style cohesion | 5 | style r1 (390b4ee) | STALE | S1/S3/S4 worked; r2 needed |
| Economy / level curve | 6.5 | economy r2 (Dec 15) | BELOW | Ch1 now 19 fights (was 57, xp x2 + encrare); Ch4-5 bots no longer grind |
| Soundtrack as a whole | 7 | story-music r1 | STALE | many audio passes since |
| SFX set | - | sfx-r1 milestone (builder) | NEVER (independent) | |
| Whole story read | 7.5 | story-music r1; read-through f42c72e | STALE | |
| Docs accuracy | 8 (Ch5 only) | ch5-r2 | NEVER (whole) | STATUS "Working" section is stale (song/enemy counts) |
| Length | 13.1 h (10.3-15.0) | whole-game play r1 (c3dccee) | MET | see exit criteria |
| Whole-game flow / pacing / curve | 7 (per chapter 5.5-7.5) | whole-game play r1 (c3dccee) | BELOW | P1: final boss easiest since Ch5 (Warden face low 64% human policy vs Corvane 37%); Gale Rock has no save inside; nothing points to Veil after the Mire; Ch8 Hall 11 min reading in one room. Report: milestones/whole-game-play-r1/report.md |

## Suggested review queue (highest value first)

Dec 15 round done: whole-game play r1, early-art r3, Ch5-6 field art r1, Ch7 + towers art r3, Ch8 art r3 + play r2,
UI r3, battle FX r3, cutscene r3, sprites r2, economy r2. Every scored area is now between 6 and 8; only the Flats
and the Archive are at the bar. Still never or long-ago reviewed, in order:

1. **Ch7 play r2 + script r2** (hold, chests, sluice redesign, boss buffs since play r1 / script r1).
2. **Audio r2 for Ch7-8 + ending** (verse gaps, medley cuts, fiddle zone sent to the audio thread) and the
   **soundtrack as a whole** (many passes since story-music r1).
3. **Art re-checks of today's redraws**: Brindle painted whole and split (PR #59), Gallow town (PR 56), Veil city,
   Halvard, fort outdoors; **abbey r12** (belfry hanger) to move it AT BAR.
4. **Ch6 play + story r2** (relights now take you out, Gale gallery shrine, story P1 fixes).
5. **bsnes save/load r2** (file screen, Options SRAM, Ch7-8), **style r2**, **docs accuracy**, **SFX set**,
   **portraits** (independent), **battle party** (independent).
