# Audio review, round 1 (music, instruments, driver, SFX)

Reviewed on `dev` at `1288ddc` (13 Dec 2026). I'm an independent reviewer, not the builder, and I changed no game code.

**How I checked.** I can't listen, so everything here comes from measurements and from reading the source:
- I rendered every song for 250 s through snes9x, patching the title's song number the same way `tools/audio/song_report.py` does. Each render covers the intro plus at least two passes of the loop. The WAVs were in `/tmp/aud` and aren't kept, but `/tmp/ana/*.py` re-renders them in about 3 minutes.
- I measured each render: RMS and peak, loudness range, spectral centroid, energy above 5 kHz, stereo width, dips in 100 ms windows, and a spectral comparison plus click and level-step check at every loop seam.
- I decoded every BRR sample with `tools/brr.py` and measured its length, its tail, its loop and its SNR.
- I expanded every MML channel into notes with a small interpreter over `mml.Track` output. From that I checked pitch range against the driver's pitch table, how long one-shot samples ring against the written note length, gate gaps, vertical clashes, chord vocabulary, melody statistics and melodic phrases shared between songs.
- I read `driver.asm`, `spc.asm`, `synth.py`, `mml.py`, `soundbank.py`, `sfx.mml` and every SFX call site.

Severity uses the repo's convention: **C** critical, **M** major, **m** minor. Scores are against the SNES RPG benchmark the project is aiming at: Uematsu (FF4–6), Mitsuda (Chrono Trigger), Kikuta (Secret of Mana).

**Overall: about 4/10.** The composition is mostly correct, and in places it's thoughtful. The keys are sensible, the abbey's Tide Hymn is a real leitmotif reused well in the Bellwraith and road themes, and the port shanty, abbey and flats have proper A/B/C forms. What holds it back is the sound itself. The instruments are static single-cycle waves, and the bells, harps and marimbas are cut off after 0.15–0.5 s. Every sustained note goes silent for its last eighth. The vibrato runs at about 1 Hz. The echo is unfiltered, and the mix is almost mono and very dark. On top of that, sound effects silence the boss melody. Most of the biggest wins are in the tools and the driver, not in the notes.

| Area | Score | One line |
|---|---|---|
| Composition (melody, harmony, form) | 5.5 | Correct and singable, but plain harmony, few rhythms, and nearly every song uses the same arpeggio template |
| Instruments (samples) | 2.5 | Static waves with no attacks; one-shots truncated; samples pitched far above where they're played |
| Driver and DSP use | 4 | Solid basics, but tempo-locked vibrato, a q7 gap on every note, a flat echo FIR, no slides or fades |
| Mix (levels, stereo, spectrum) | 4 | Levels between songs are now good. The mix is mono-ish and dark (centroid 200–1,100 Hz) and nearly undynamic |
| Variety and fit to scene | 5.5 | Good intentions per area; too much D minor, too many flute leads, cave = battle ostinato |
| SFX | 3 | 12 effects, one hit and one spell sound for everything, no door sound on warps, no jingles, no ambience |

Attached: `01_spectrograms_all_songs.png` (60 s of each loop), `02_loop_seams.png`, `03_levels.png`, `04_sfx_spectrograms.png`, `05_instrument_samples.png`, `sfx_all_offline.wav` (an offline approximation of the 12 SFX in a row).

---

## Critical

### C1. The victory fanfare is Final Fantasy's victory fanfare
`victory.mml` ch1 bars 1–4: `c c c c4. r4 | g+4. a+4. > c4 | r < a+ > c2.`. That's C C C C, A♭, B♭, C, (rest), B♭, C(long). Pitch and rhythm both match Uematsu's Final Fantasy "Victory Fanfare", one of the most recognisable game cues there is. The bass and timpani double it, so the quotation is exact. This breaks the project's "original game" rule and is a real IP problem.
- *Fix:* write a new fanfare from scratch. It shouldn't start with repeated notes into a ♭VI–♭VII–I. A good original option is a two-bar figure built from the title theme's opening (`c f a | g2 e`) in brass over a I–IV–V–I, ending on a held tonic. That also gives the main theme its first reprise (see M9).
- I compared every other melody's interval shapes against well-known themes and found nothing else close. Still, check every new song against famous game themes before it goes in.

### C2. Bells, harp, marimba and guitar are cut off mid-ring (one-shot samples are far too short)
In `synth.Instrument`, `maxlen` is applied **before** `div`. So `maxlen=8000` means 0.25 s of 32 kHz source, and decimating halves it to 4,000 samples. These samples don't loop, so when one ends the DSP mutes the voice instantly, with a click. Measured from the decoded BRR:

| Sample | Length at its native note | Level when it's cut | Real ring time where it's used |
|---|---|---|---|
| bell (native C7) | 125 ms | **65 % of peak** | 0.25 s at o6 (title, crypt, lighthouse, cave, wreck, road); 0.5 s at o5 (abbey "great bell", Bellwraith, boss) |
| harp (C6) | 125 ms | 25 % | 0.5 s at o4 (title, home, inn, camp, gameover), 0.25 s at o5 (flats glints) |
| marimba (C7) | 78 ms | 35 % | 0.16 s at o6 (Veil's C-section melody: **every one of its 58 notes** is cut short) |
| guitar (E5) | 141 ms | 24 % | ~0.4 s at o4 (flats: 112 of 252 notes end early) |
| timpani, crash, tom | 125–141 ms | 27–30 % | The crash is a 0.14 s burst |

So the abbey's "great bell tolling every four bars", written as a 3 s dotted half, is a 0.45 s ping that clicks off at 65 % volume. Echo hides part of the click, but that also makes the click repeat. See `05_instrument_samples.png`. This is the single biggest reason the score will sound cheap.
- *Fix:* give one-shots a real decay, then a short **loop on the decaying tail**, and let ADSR decay/sustain-rate or GAIN fade it out. That's the standard SNES approach, and FF6's bells are sampled this way. Practically, change `maxlen` to apply after decimation, sample 1–2 s for bell, harp and guitar, and add a loop over the last ~256 periodic samples with `sr` around 10–14 so it fades naturally. A bell at native C6, sampled for 1.5 s at 16 kHz with a 512-sample tail loop, costs about 1 KB of BRR plus the attack. There's room: see M10 on ARAM budget.

### C3. Sound effects silence the boss melody, and the battle and Bellwraith parts too
The driver plays SFX on logical channels 8/9, which take **voices 6/7 (MML `#ch 7` and `#ch 8`)**. `CmdSfx` keys off the music note, and the music voice comes back only at that channel's *next note*. DESIGN.md promises "6 for music and 2 for sound effects", but four songs write to ch7/8:
- **boss** ch7 is the **brass theme itself** (`@brass ... V12,40`). It's whole and half notes, so one heal (slot 0, `ldx #0`) or step SFX mutes the boss melody for up to a bar.
- **boss** ch8 is the bell: every `SFX_HIT`/`SFX_MAGIC`/`SFX_MISS` uses slot 1.
- **battle** ch7 is the second string line and ch8 the marimba ostinato. Both get chopped on every attack.
- **bellwraith** ch7 is the strings, which carry the **C-section melody** (`v115 o5 g2 a4 | b-2 > d4 <`).
- **victory** ch7/8 are strings and harp. The menu cursor during the victory screen cuts them.
- *Fix (choose one):* (a) Keep music to ch1–6 and move these parts down, folding drums together (kick and snare can share a channel). (b) Better: let the driver steal voices by **priority**. SFX take voice 7, then 6, only if that music channel is marked low priority, and lead channels are never stolen. Also restore the music voice right after the SFX ends, by re-keying the current note if it's still sounding (N-SPC style). At minimum, write the rule into GOTCHAS ("ch7/8 are SFX voices: only doubled or decorative parts") and make `mml.py` warn when ch7/8 carry anything else.

---

## Major

### M1. Every sustained note goes silent for its last eighth (`q7` default)
`ResetChannel` sets quant to 7, and not one song sets `q8` (I grepped all 20). So every note keys off at 7/8 of its length. That's right for articulated melody and wrong for pads, choirs, organ chords, drones and string beds. Measured from the scores, every sustained channel is silent **12 % of the time** (25 % for the Bellwraith organ, set to q6, and the boss organ). In the renders:
- **crypt** drops 10–12 dB for about 0.3 s at every chord change (14.0 s, 18.5 s and so on, every 4.4 s), even with the echo. This is the old review's M1 "dead air" coming back by another route. The tie fix (Hold/Unhold) cured tied notes but not plain whole notes.
- **abbey** and **lighthouse** have the same dips at each bar line. The dark vertical stripes are visible in `01_spectrograms_all_songs.png`.
- *Fix:* `q8` on every pad, choir, organ, string-bed, drone and bass-pedal channel. Better, give the driver a legato flag that skips key-off when the next event is a note on the same instrument. Then make `song_report.py` flag any 100 ms window more than 8 dB below the 2 s median, so this can't come back silently.

### M2. The instruments are static single-cycle waves with no attack
Sustained instruments are one periodic loop of 12–50 ms that starts at sample 0. Flute is 400 samples with 4 harmonics; piano 672 samples with 4 harmonics; brass and reed are 26–32 ms saw/formant loops. The attack generators `ep_attack` and `flute_attack` exist in `synth.py` but are **never used** (`attack=None`). A static spectrum is what gives away chiptune organ against the sampled orchestra of FF6 and Chrono Trigger. Their samples have a real attack transient: breath, bow, hammer or lip, followed by a 100–400 ms loop with some movement in it.
- Measured: energy above 5 kHz is **0.0–0.06 % in 17 of 20 songs**. Spectral centroid is 199 Hz (wreck) to 1,093 Hz (road); Veil is the one exception at 2.4 kHz. FF6 and Chrono Trigger field tracks typically sit around 1.5–3 kHz.
- *Fix, in order of payoff:*
  1. Turn the attacks on: breath noise into flute, a chiff into organ, a hammer thump plus fast upper-partial decay into piano (`ep_attack` already does this), rosin noise and a slower rise into strings, a brass "blat" where the spectrum brightens over 60 ms.
  2. Make loops longer and evolving: 2–4 detuned cycles, plus a slow spectral change inside a 200–400 ms loop, so sustained notes shimmer instead of buzzing.
  3. Add more harmonics to flute (with a breath-noise floor) and piano (8–12 partials with inharmonicity).
  4. Run every instrument through an "audition" render: one note per octave at q8, spectrogram saved to `build/`, so the builder can see attack, sustain and loop for each.

### M3. Samples are pitched far above where they're played, so they lose their top end
Bell is native C7 and marimba C7; harp native C6, and both were also decimated to 16 kHz. They're played at o4–o6, which is 1–3 octaves down. Played two octaves below native, a 16 kHz sample has nothing above 2 kHz. The title's harp and the abbey's bell are muffled for this reason, and it's a second cause of the dark spectrum.
- *Fix:* set each sample's native note at the middle of its real range: bell C5, harp C4, marimba C5, guitar E3. Keep 32 kHz for anything played above its native note.

### M4. Vibrato is tied to song tempo, about 1 Hz on melodies and 16–19 Hz in fights, and starts flat
`Effects` advances the vibrato phase once per *music tick*, and tick rate is 48 per quarter note. So rate in Hz = tempo × 48 / 60 × rate / 256:

| Song | Setting | Result |
|---|---|---|
| title flute | `V18,5` at 84 bpm | **1.3 Hz**, ±7.6 cents |
| lighthouse, gameover flute | `V20,5`/`V16,5` at 66 bpm | **1.0 Hz** |
| abbey, archive, inn, road, veil, wreck | | 1.0–1.6 Hz |
| battle brass | `V10,40` at 152 bpm | **19 Hz**, ±4 cents |
| boss brass | `V12,40` at 132 bpm | **16.5 Hz** |

Natural vibrato is about 5–6 Hz at ±15–40 cents. At 1 Hz a sustained note just drifts slowly out of tune, which reads as "detuned" rather than expressive. At 16–19 Hz it's a buzz. Two more problems: the phase resets to 0 on every note, so each note starts at the **bottom** of the triangle (tri = −64, full depth flat), and there's no delay.
- *Fix:* run the vibrato from a fixed-rate timer (call `Effects` from the 5 ms loop, not `MusicTick`). Add a delay parameter, the standard `V depth,rate,delay`, and start the phase at the zero crossing. Then re-tune every `V` to roughly 5.5 Hz and ±20 cents.

### M5. The echo is unfiltered slapback, the same on both sides
- The FIR is a passthrough (C0 = $7F, the rest 0), and header byte +4 ("echo FIR preset") is reserved but unused. Echo repeats are full-bandwidth copies, so the crypt (`#echo 7 80 48`: 224 ms delay, 63 % feedback) gives a train of distinct repeats instead of a wash. Nintendo's own drivers, and Square's, low-pass the echo with the FIR. That low-passed echo is what gives FF6 and Chrono Trigger their "hall" sound.
- EVOL is written the same to L and R. One negative side, or different L/R, is the classic SNES way to get width.
- *Fix:* implement header +4 as a preset index, with at least a flat preset, a gentle low-pass (`$0C $21 $2B $2B $13 $FE $F3 $F9` is the well-known one) and a dark hall. Allow `#echo d fb volL volR fir`. Use the low-pass in the abbey, crypt, wreck, lighthouse and archive.
- *Latent bug:* the ARAM map says the echo buffer is `$C000-$DFFF` (8 KB, EDL ≤ 4), but songs use EDL 5–7 (crypt 7 = 14 KB, up to `$F7FF`). That's harmless today because nothing lives there, but nothing checks it either. EDL ≥ 9 would wrap into the direct page and crash the driver. Make `mml.py` reject EDL above the budget and fix the ARAM table in the driver header and ARCHITECTURE.md.
- Also: on a song change the echo buffer isn't cleared, so a song with a longer delay than the last one can briefly replay stale echo. Clear it, or ramp EVOL up over about 250 ms.

### M6. The mix is nearly mono and almost undynamic
- **Stereo width** (side/mid RMS) is 0.11–0.26. Pans mostly sit between 5 and 15 out of 20, and echo is centred. Spread accompaniment wider (harp and arps at 3/17, pads 4/16) and use the stereo echo from M5.
- **Loudness range** is 0.5 dB (battle), 1.2 (home), 1.4 (inn), and at most 5.7 (lighthouse). The driver has no volume slide, no crescendo and no per-note velocity, so every phrase is flat. B sections are only "louder" when the composer changes `v` in a step.
- *Fix:* add channel volume slides (`v` to target over n ticks) and a per-note accent (`&` or `v+n` for the next note only). Then shape the phrases: swell into cadences, a crescendo in boss section C ("build: drums roll"), and a fall at the crypt's half-cadence.
- **Peaks:** boss −0.2 dBFS and Bellwraith −0.4 dBFS. A v110 hit SFX on top will clip at the DSP. Lower the fight songs about 2 dB, or the SFX master.

### M7. Field music restarts after every battle, so players rarely hear the B and C sections
`field.asm:719` zeroes `spc_song` after a battle, so the map song restarts from bar 1. The Ch1 scripted run had 28 fights in 3.9 minutes. With encounter rates like that, players mostly hear the intro and the A section of the flats, abbey, wreck and archive themes, and the best material (the abbey's flute descant, the flats' C-section lift, the archive "gears") goes unheard.
- *Fix (one of):* (a) Resume after the battle. Keep the field song resident (ARAM has room, see M10) in a second song slot or with the channel state saved, then resume with a short fade-in, the way Chrono Trigger does it. (b) Cheaper: let the field song restart at its `L` point, not its intro, and move each song's strongest hook into the first 16 bars.

### M8. Harmony, rhythm and texture are plain and samey across songs
- **Chords:** across all songs, 60–80 % of three-note sonorities are plain major or minor triads. Sevenths, add9s and suspensions together are under 15 % in most songs. The harmonic rhythm is one chord per bar almost everywhere. Benchmarks: Mitsuda leans on sus2/add9, parallel fourths and modal mixture; Uematsu on secondary dominants, chromatic bass lines and ii–V motion.
- **Rhythm:** melodies use 3–5 note lengths. Distinct rhythm cells per bar are 4 over 32 bars in the abbey (one cell 12 times), 4 over 32 in the title (17 times), 4 over 40 in port (24 times), and 2 over 48 in the Bellwraith choir (36 times). There are no grace notes, turns, mordents, triplet pickups or syncopation, though those ornaments are the signature of Mitsuda's Celtic-flavoured writing and of FF6's character themes.
- **Texture template:** about ten songs (title, village, home, flats, inn, camp, veil, victory, gameover, cave) are built the same way. A harp or guitar plays a six-note 1–5–8–10–8–5 or 1–3–5–8–5–3 arpeggio of the bar's triad, under a whole-note pad, a root-note bass, and a quarter-note melody. Variety comes only from changing instrument names.
- *Fix:* for each song, choose one signature texture that isn't the arpeggio. For example: walking bass and counter-melody in Veil; a call-and-response shanty with a fiddle in port; a pedal and parallel-fourth organum in the abbey; a music-box ostinato at home; an off-beat pizzicato in the archive instead of the marimba copy. Add one ornament vocabulary per culture: Varrin (grace notes, drones), Tidewife (sus chords, hummed parallel thirds), Veil (chromatic passing chords, waltz bass with inversions).

### M9. The main theme never comes back, and the cave and battle themes are the same piece
- The title melody (`c f a | g2 e | f a > d <`) shares no seven-note shape with any other song. A Lantern Sea main theme should come back in the home theme, the victory fanfare (C1), the lighthouse, and eventually the ending. Uematsu and Mitsuda do this throughout.
- **cave and battle:** the battle's ch8 marimba (`MDM/MBB/MCC/MAA`) is note for note the cave's ch1 ostinato (`OS/OB/OC/OA`), in the same key (D minor) over the same progression (Dm–B♭–C–A). In Gull Cave, a fight starts and the same pattern simply continues, louder.
- **Too much D:** battle, cave, abbey, crypt, Bellwraith and gameover are D minor, flats is D dorian, and port and inn are D major. That's 9 of 20 songs. The flute leads 9 of 20.
- *Fix:* rewrite the cave in another key and texture (E♭ minor or C♯ minor, water drips on harp harmonics, a low choir). Give the boss and battle themes a hook that isn't shared. When the new Chapter 5–8 songs are written, keep a key and lead-instrument table in CONTENT.md so this stays balanced.

### M10. Sample memory is under-used: there's room for twice the instruments
The sample bank ends at `$76F4`, about 25 KB of BRR. Free space: `$76F4-$9FFF` is 10.5 KB, and the song area at `$A000-$BFFF` holds at most 1.5 KB of song (the biggest is bellwraith at 1,523 bytes), which leaves about 6.5 KB if `SONG_BASE` moves up. Commercial SNES RPGs carry 35–50 KB of samples. That leaves room for the longer one-shots in C2, the attacks in M2, and the instruments that are missing:
- a real acoustic piano
- French horn: the Uematsu heroic voice, and the boss theme needs it
- fiddle or violin solo, for the port shanty and the Varrin
- tin whistle or bagpipe drone: Varrin and Tidewife colour, Mitsuda's trademark
- music box or celesta, for home, Solenne and the lighthouse
- an accordion or concertina, for the port
- a **woodblock**: `archive.mml` says "woodblock tock" but plays `@hihat`
- a shaker or tambourine
- a low string ensemble
- an orchestral hit for the bosses

### M11. Missing cues for story and system moments
CONTENT.md plans `sorrow`, `fanfare (item get)`, `ending` and `credits`. None exists yet, and Chapters 1–4 already need several:
- a **sorrow** cue (Hob's journal, the drowned town, Solenne's study)
- a **mystery or tension** cue (the Archive, the Proctors, the night prologue, which plays `SONG_NONE`, i.e. silence)
- a **key-item fanfare** of 2–3 s (Ringer's Key, Capstan Bar, Codex)
- an **inn and rest** jingle
- a **save** chime
- a **level-up** sting
- a short **lose and retry** sting
- character themes, at least Osk (Varrin) and Solenne

The inn song plays in Veil's Lamplighter's Rest too, so the scholars' city inn gets the Port Gallow shanty. Give Veil its own quiet arrangement, of the Veil waltz.

---

## Minor

- **m1. Loop seams.** All 19 looping songs are click-free at the seam: the peak sample delta within ±50 ms is 0.36–1.09× the song's 99.9th percentile, and spectral correlation is 0.80–0.96. Two have a hole right before the loop. **village** drops about 12 dB for 1.8 s (59.0–60.3 s: the flute's `g2. | r2.` plus thin accompaniment), and **inn** drops 7 dB for 1.2 s. Fill the last bar with a pickup or fill. See `02_loop_seams.png`.
- **m2. Probable wrong note in gameover.** In bar 2 the harp plays `< a- > c f a`, an A♭2 against A3, a minor ninth inside one arpeggio, while the cello also holds A♭. If the chord is meant to be F minor or A♭ major, drop the A; if it's F major, use A♮ in the bass.
- **m3. Short loops for long areas.** Cave is 41.7 s for a four-map dungeon plus boss; lighthouse 43.6 s; battle **25.3 s**, heard dozens of times per chapter; victory 13.7 s. Chrono Trigger and FF6 battle loops run about 60–90 s. Double the battle theme with a B section and a different bridge.
- **m4. No transitions.** Every song change is a hard cut, including the echo tail. `SpcFade` exists but is never called. Fade the field song for 0.5 s on warps between different songs, and let the boss-to-victory change wait for the last hit's SFX.
- **m5. Bellwraith and boss are mechanical.** The Bellwraith says "generated once from a chord list": its organ is `r4 x x` for all 48 bars, and its choir uses three note lengths. The boss organ riff plays in 24 of 32 bars. Both work as loops but won't hold up for a 3-minute fight. Add a real countermelody and vary the riff between sections.
- **m6. Unused synth code.** `ep_attack`, `flute_attack` and `decaying_tail_loop` (which just returns `x`) are dead code. Either use them for M2 and C2, or delete them.
- **m7. Drums.** BRR SNR is about 21 dB on the snare, hihat and crash, which is normal for noise. But the hihat is a single 50 ms sample on straight eighths in battle, boss, port and village, with no open hat and no velocity variation. Add an open hat and alternate the volume (v60/v40) on the off-beats. The crash is 0.14 s (C2), so it's unusable as a cymbal.
- **m8. Docs.** `soundbank.py`/TOOLCHAIN say instruments have "a loop point", but 14 of 22 are one-shots. DESIGN.md §Audio says "6 music + 2 SFX" (C3). The driver's ARAM map says the echo is `$C000-$DFFF` (M5). STATUS says "Chapter 1 songs have only been checked by compile metrics": this review covers them now.

---

## SFX

There are 12 effects in `sfx.mml`, all short MML phrases on the music instruments. An offline approximation is in `04_sfx_spectrograms.png` and `sfx_all_offline.wav`.

| SFX | What it is | Verdict |
|---|---|---|
| cursor, confirm, cancel | square blips, 96–144 ms | Fine, if generic. Confirm and cancel are mirror images, which is good |
| step | 42 ms hihat tick | Only used in battle (`bt_action` 529). There are no field footsteps, which is acceptable for the era |
| hit | one snare, 84 ms | **Every** physical hit from every weapon, party or enemy, crit or not, is the same snare. **M** |
| miss | hihat, 50 ms | OK |
| magic | descending bell arpeggio, 330 ms | **Every** art, and also the battle transition swoosh. No element identity. **M** |
| heal | ascending bell arpeggio | OK, but it shares the truncated bell (C2) |
| door | two tom hits | Used only by 2 scripts. **Warps play no sound**, so every door, stair and ladder is silent. **M** |
| chest | marimba arpeggio | Used 70 times, also as item get, shop buy and save. It's carrying too many jobs |
| rumble | low tom figure | OK; 14 uses |
| bell | three-note bell | The belfry puzzle's bells go through the 0.25–0.5 s truncated sample (C2) |

**Missing, against an SNES RPG of this scope:**
- weapon hit variants: blade, blunt, claw (Osk), critical
- enemy attack and party-member hurt
- enemy death and dissolve, which matters, as it's the most-heard sound in a JRPG
- element families for arts: fire crackle, water splash or bubble, wind sweep (noise channel `NON` plus a pitch sweep), light shimmer
- buff and debuff, status inflicted, revive
- level up, run away, the encounter swoosh (its own sound, not `magic`)
- an error buzz for invalid menu choices
- save
- inn rest, as a jingle
- gold and purchase
- a puzzle solved chime
- a text blip, optional

**Ambience is missing entirely.** For a game set on a drained sea, a few looped ambience beds would add more atmosphere than any song: distant surf for Brindle and the lighthouse, wind on the flats, creaking timbers in the Halvard, drips in the crypt, page rustle in the Archive. They can use the noise generator, which costs no ARAM, or an SFX slot on a loop. The driver doesn't support looping SFX yet: `compile_sfx_file` rejects `L`.

**SFX engine notes:**
- SFX play at a fixed tempo of 160, with no pitch slides. A slide command would make the magic and wind sounds far better.
- The two slots are assigned by hand at each call site, so the same SFX lands in different slots in different places. A priority-based allocator (C3) would fix this along with the music muting.

---

## Recommended order for the revision round
1. **C1:** replace the victory fanfare, then sweep every theme for borrowing.
2. **C2 + M3:** rebuild the one-shot samples with long, looped tails and sensible native notes. This one change will transform the bells, harp, guitar and marimba everywhere.
3. **C3:** keep music to ch1–6, or add priority voice stealing with re-key after the SFX.
4. **M1:** `q8` or legato on every sustained part, and a dip check in `song_report.py`.
5. **M4 + M5:** fixed-rate vibrato with delay, then the echo FIR preset, stereo EVOL and the EDL bound.
6. **M2:** attacks and longer evolving loops for flute, strings, brass, reed, organ and piano. Then re-render and compare against `01_spectrograms_all_songs.png`: the goal is energy above 3 kHz and visible attacks.
7. **SFX:** door on warps, hit and death variants, element families, level-up and save jingles.
8. **M7:** resume field music after battle, or at least restart at `L`.
9. **M8, M9, M11:** composition pass (cave rewrite, main theme reprises, signature textures, missing cues), with the new instruments from M10.
10. Minors.

Please re-run this review after steps 1–6. Most of the rest of the score can only be judged once the instruments sound right.

---

## Fix status (builder, audio revision round 1)
Steps 1-6 of the recommended order are done; see STATUS.md "Audio revision round 1" for detail. The rest of the
order (SFX, M7 extras, composition pass, minors) is in progress. Re-render with
`python3 tools/audio/song_report.py --spec build/spec` and `--audition`.
