# Lantern Sea: story and writing review, round 1

Reviewer: independent story/writing pass (not the builder). Build: `dev` at `1288ddc`.
Read: docs/DESIGN.md, docs/CONTENT.md, docs/STATUS.md, every line of
`assets/scripts/ch1.evt`–`ch4.evt` (632 text commands, about 10,700 words), title and
game-over strings in `src/menu/title.asm`, the ROM header, and the earlier review
`reviews/ch2-3-r1/ch2-3-r1.md` (so I don't repeat what it already fixed).
I also ran every line through the build's own wrapper (`tools/scriptc.wrap`) to check
window fit.

Line references are `file:line` in `assets/scripts/` unless another path is named.
I measure against Chrono Trigger, Final Fantasy VI and EarthBound, as I was asked to.

**Overall: 5.5/10.** The prose at line level is the strongest part of the game so far.
It is clean, warm, often funny, and nearly free of typos. The problems are structural.
The timeline breaks again in Chapter 4. The world's central rule (which lights wind the
Clock?) contradicts itself. The Mawline, the obstacle that Chapter 2 is built on,
stops nobody but Mira. Nearly every revelation comes from a document. And the main cast,
Mira especially, have no inner arc yet. The antagonist has not appeared on screen
in four chapters.

---

## Critical (fix before Chapter 5 is written, because Ch5-8 will build on it)

### C1. The Chapter 4 timeline is impossible, and Chapter 2's Teo timeline is too
The chronology comment at the top of `ch3.evt:5-10` is good: day 0 night the lamp dies;
Hob reaches the abbey on the night of day 1; Mira arrives on day 3. Chapter 4 ignores it:
- Hob leaves the abbey before dawn on day 2 (`ch3.evt:509`, "before I let the water up").
  Mira reaches Veil at dusk, at the earliest on day 3 (`ch4.evt:66`).
- Yet **Pell: "He was here! Four days ago."** (`ch4.evt:241`) and the **Canalman: "Marines came
  through four days ago with a man in irons"** (`ch4.evt:189`). Four days before day 3
  is *before the lights went out*.
- **Solenne: "Two Proctors went up last week"** (`ch4.evt:302`), but the Engine "went
  strange" only "when the lanterns failed" (`:302`), three days ago.
- **Old Pilgrim: Hob passed "two nights ago"** (`ch4.evt:46`). By the ledger it was
  the night before last at most, and more likely "yesterday before dawn".
- Hob's letter says "marines on the Academy steps tonight" (`ch4.evt:618`). So on the single
  night of day 2 Hob walked nine leagues, saw Solenne, got into a guarded archive past
  the Reading Room, wrote a letter, hid his blade, and was arrested.
- **Teo (Ch2):** "Teo went into the Halvard two days ago" (`ch2.evt:179`) and "Two days I
  listened to that thing" (`ch2.evt:388`). The sailor at the inn says the same (`ch2.evt:206`).
  But Mira reaches Gallow on day 1 ("I walked out of Gull Cave this morning", `ch2.evt:183`).
  So Teo went in on day −1, when Wreck Hollow was still under the sea.
- Hob also covers in **one day** what takes Mira two: the lighthouse, Gull Cave and a
  fight with the Hermit King, the flats, the Mawline, and "a day's walk" (`ch2.evt:69`)
  to the abbey.

*Fix:* write a **day ledger** into CONTENT.md and make every "N days ago" obey it. The
cheapest repair is to slow time down rather than to edit numbers one by one:
the sea drains over **three nights** (the prologue already has "for five nights the
flame burned blue", so a slow death fits the tone). Or Mira loses a day at Gallow
because Durrow keeps her overnight, or Teo's rescue runs into the night. Then set:
Teo went in "yesterday at first light, when the hollow came dry"; Hob was at Veil "last
night" or "two nights ago"; and the Proctors went up "the night the lamps died".
Add a `#` chronology comment at the top of `ch2.evt` and `ch4.evt` like the one in ch3.

### C2. Which lights wind the Clock? The world's central rule contradicts itself
- Prologue: "every light, the old songs say, keeps the tide" (`ch1.evt:13`).
- Old Ennis: "The lanterns turn the key" (`ch1.evt:128`).
- Hob's letter: "**Every keeper's light** on the Lantern Sea winds the Clock" (`ch4.evt:616`).
- The Codex: "**Five lanterns on five towers** feed it" (`ch4.evt:561`). Solenne repeats it as
  "the towers" (`:283`). The orrery shows five lamps (`:486`). Ch6 is built on five towers.
- If only five towers matter, why did capping Brindle's lamp drain Brindle harbour?
  Why does the Admiralty need "a thousand" caps (`ch3.evt:186, 454`)?

*Fix:* state one rule and use it everywhere. A rule that fits everything written so far:
the five great towers wind the Clock, and every keeper's lamp is a link in a chain that
carries their light down to it, the way a bell-chain carries a note. One dark lamp
weakens the chain; all of them dark at once cuts it. Then Ch6 (relight the five
towers) still has a reason, and the keepers (Hob, Mira) matter. Have Solenne or the
Codex say it in one line.

### C3. The Mawline only blocks Mira
Chapter 2 is built on one obstacle. Durrow says "Only the Varrin ever crossed it on foot"
(`ch2.evt:228`), and Osk says nobody else even knew the stones were there (`ch2.evt:68`).
But all of these people are east of it:
- **Hob**, alone and with no Varrin, on day 1.
- **Sister Wren**: "I came straight across the sand from Brindle. You must have gone round
  by Gallow" (`ch3.evt:79`). Brindle is west of the Mawline, and Gallow is west of it too
  (`ch2.evt:253`, "The Mawline's due east of the harbour stair").
- **Every Tidewife from every port** (`ch3.evt:79`), and the **Gallow Man** who "walked out
  from Gallow to see it" (`ch3.evt:131`).
- Mother Sallow also praises Mira for crossing "on your own feet, as no one has in all of
  history" (`ch3.evt:55`), while standing in a camp of people who did the same.

*Fix (pick one):*
- (a) Hob crossed by the Varrin stones because he had a Varrin chart. Mira's dresser
  holds "Father's old sea charts" (`ch1.evt:50`), so pay that off: Osk finds Hob's chalk
  lantern on the cairn and is furious that a keeper knew the Varrin way. Give the
  Tidewives a different route: they came from the east by the pilgrim road and Veil,
  or Varrin ferried them over the trench for coin. Wren then says, "The Varrin took
  us over for a coin each. Your Osk's cousins, I'd wager."
- (b) Move the Mawline so that it blocks only the south-east, around the abbey's rock, and
  rewrite Wren's and the Gallow Man's lines to match.

### C4. The Abbess's daybook contradicts the prologue and the map
- "I did not look in the crates until the lamps on the coast began to go dark, **one each
  night**" (`ch3.evt:186`). The prologue says "**at the same moment**, every light went dark"
  (`ch1.evt:28`). Hob's letter repeats the error: "capping the lights **one by one**"
  (`ch4.evt:617`).
- "I went to the **crypt** to stop it, and found they had capped even the **altar lamp**"
  (`ch3.evt:187`). The altar lamp is in the **nave** (`ch3.evt:306`).
- "**God** forgive me" (`ch3.evt:186`). This world prays to the Lady of the Tides
  (`ch4.evt:12, 37, 201`). One stray "God" breaks the setting.
- The crypt is meant to be where the stores were "kept dry" (`ch3.evt:185`), but Osk
  says "Everything down here's been underwater for three hundred years. And somebody
  stored crates in it" (`ch3.evt:539`). The Abbess flooded it only two days ago.

*Fix:* "until the night every lamp on the sea went dark at once"; "I went down to the
nave and found..."; "Lady forgive me"; Osk: "Two days under black water, and the crates
are still dry. Lead seals. They meant these to keep."

### C5. Who capped the lamps, and how? The story's core mystery has no owner
A cap was clamped over Brindle's wick on a stormy night at the top of Hob's own tower
(`ch1.evt:357`), and the same thing happened to every lamp on the sea at the same moment.
Nothing in Ch1-4 suggests how. Were marines in every lighthouse? Was a keeper bribed?
Did the caps work by themselves? Meanwhile the "thousand" caps still sit in the abbey's
crypt (`ch3.evt:454`), so the ones that were used came from somewhere else. Ada's husband
saw "lights moving out there, far off" (`ch1.evt:153`), which is a good seed that is never
followed up.
*Fix:* decide it now and seed it. My suggestion: Admiralty "lamp inspectors" visited
every keeper in the week of the blue flame. Hob's logbook could mention it ("3rd night.
An Admiralty inspector came to look at the flame. Polite. Took notes."), and then the
lieutenant from Gallow (Tamsin) turns out to have been one of them. That gives Tamsin
her guilt and her reason to defect in Ch5, which today has no setup at all (see M4).

---

## Major

### M1. Mira has no inner arc, and the ending depends on one she doesn't have
In FF6, Terra's question ("what is love?") and in Chrono Trigger, Lucca's guilt over her
mother are each set up early and paid off. Mira's only want is "find Father", and
she meets each beat with the same steady resolve: "Hold on, Father. You're not doing this
alone" (`ch1.evt:361`), then "Hold on, Father. I'm coming" (`ch1.evt:373`, the same line
twelve lines later). She has no flaw, no fear we see her overcome, and no wrong choice.
The planned ending ("Mira chooses to become the new keeper's light for one night",
DESIGN §4.8) needs a Mira who has been learning what keeping a light costs.
*Seeds that already exist and go unused:*
- "a lantern pin from **her mother**" (`ch1.evt:50`). Her mother is never mentioned again.
- The memorial stone: "For those the sea kept, and the light that brought the rest home"
  (`ch1.evt:87`). That could be her mother, lost at sea, or a keeper who died at the lamp.
- Hob "sang to the lamp, as his mother had" (`ch1.evt:14`), and Mira notices that he isn't
  singing (`:45`). The Abbess dies **singing** to hold the ringers (`ch3.evt:20, 489`).
  A keeper's song is the motif that is already there. Mira should learn it and sing it
  at the end.
- The Codex: an unwound Warden "will take its light... **from the living**" (`ch4.evt:562`).
  That is the exact opposite of Mira's ending, where she **gives** her light. Make the
  contrast explicit: a light taken versus a light given.

*Fix:* give Mira one flaw that the plot tests. A good fit: she wants to be the
keeper and resents that Hob keeps her out of it ("Don't follow", `ch1.evt:58`;
"Don't come after me", `ch4.evt:618`). Each chapter could then show her taking the
keeper's job a step further. Two concrete steps:
- In the abbey, she is the one who decides to ring the bells despite "No one rings!"
- In Ch5, Hob is wounded and **she** has to finish his work.

### M2. Almost every revelation is a document
Ch1-4 deliver their plot through Hob's note, Hob's logbook, Hob's journal, the Admiralty
notice, the Halvard manifest, the daybook, the writ, the hymn, the ringer's manual, the
ringers' plaque, the bell plaque, the condemnation ledger, Hob's letter to Solenne, Hob's
letter to Mira, the Codex, and Corvane's dispatch. That is at least 16 documents. The
Ch5 plan adds one more: "Corvane's plan revealed **by his journal**" (CONTENT Ch5).
CT and FF6 reveal through people who want something in the scene (Magus at the Cape,
Kefka at Doma). Reading is fine in the Archive, where it is the theme, but not everywhere.
*Fix:* turn at least three into scenes with a person:
- The Halvard manifest: Teo saw it and tells it, or the lieutenant confesses it.
- Hob's letter to Mira: Solenne gives it to her and says what she thinks of it.
- Ch5 must **not** reveal Corvane through a journal. Have him explain himself
  face to face, to Hob, while the party listens.

### M3. The same facts are told again and again; Chapter 4 repeats Chapter 3's M8 problem
- "Hob is at Fort Corvane" is told **six** times in Ch4: the Canalman (`:189`), Pell (`:242`),
  Ambry (`:347`), Hob's letter (`:618`, Mira even remarks "so Ambry told the truth",
  `:622`), the dispatch (`:566`) and Solenne (`:284, :318`).
- "The lanterns wind the Clock" is told five times before the Codex: Ennis (`ch1:128`),
  Pell's pages (`ch4:244`), Hob's desk letter (`:322`), Hob's letter (`:616`), then the
  Codex (`:561`). The only new information in the Codex is "it hungers". So the chapter's
  climax tells the player something they already know.
- Osk: "Corvane. The Admiral himself." appears twice, word for word (`ch3.evt:210`,
  `ch4.evt:567`).

*Fix:* each fact gets one telling in each chapter, and the climax gets the twist:
- Cut the Canalman's lines down to "a man in irons", unnamed.
- Ambry says "the Admiral's guest" and doesn't name the place.
- Move "they wind the Clock" out of Pell's pages; his pages could hold the bell-score
  half instead, which the Abbess set up at `ch3.evt:510` and nothing pays off.
- Let the Codex carry both the rule (C2) and the hunger.
- Hob's letter then tells Mira something only Hob could know: the blue flame and
  what he thinks it means.

### M4. The antagonists are absent
Admiral Corvane has been named seven times in four chapters and has never appeared.
He signed a writ and a dispatch, and that is all. Commodore Vash is a name on a manifest.
Tamsin (the lieutenant, `ch2.evt:119-127`) has one scene and is not seen again.
Ambry is the only villain on screen, and he is a recolour with two speeches. By the end
of their fourth chapters, Kefka and Magus had each appeared, threatened someone, and
shown a personality.
*Fix:*
- Show Corvane once before Ch5. One option is a Gallow scene: his launch is dragged
  over the mud on runners, he inspects the confiscated lamps, and he says one line
  that makes him sympathetic, such as "Count the stars tonight, Captain. Then count them
  again next month." That also seeds his belief that the Clock eats starlight (DESIGN §3),
  which nothing in the game has set up yet.
- Put the lieutenant on the Academy steps in Ch4, leading the marines who take Hob. Pell
  saw it (`ch4.evt:242`), so he could describe "a young officer who wouldn't look at him".
- Give Vash a face in the Ch5 opener.

### M5. Osk's arc has no destination in the game yet
DESIGN §3 says Osk's payoff is "standing in front of his own elders and telling the
truth". Ch1-4 never mention the elders or the clan, or that the Varrin went inland.
The best hook in Chapter 2 is left dangling: the Gallow gossip says "Half of them packed
up their boats **two days before the lights went**. Why would they do that?"
(`ch2.evt:152`). That says the Varrin elders **knew**: the Admiralty paid them to row the
crates, and then warned them. That is Osk's arc.
*Fix:*
- Have Osk answer Bessa once (he doesn't know why, and it bothers him).
- In Ch3 have him say "My elders took that coin. I want to know what else they took."
- Plan a Varrin reef-town in Ch6 for the confrontation, ideally near the tower nearest
  the outer reefs ("Tide Tables of the Outer Reefs" at `ch4.evt:356` is a free callback).

### M6. Pell's best line is a seed with no payoff planned
"I didn't do anything. I just watched." (`ch4.evt:242`) is the strongest character moment in
Chapter 4. It gives Pell a fear (cowardice) with a clear payoff: in Ch5, Pell acts when it
costs him. Write that into the Ch5 plan now. Today the Ch5 plan doesn't mention Pell.

### M7. The Ch5-8 plan
- **Ch6 "Five Towers" (Ember, Frost, Gale, Mire, Glass) is generic elemental theming** that
  fits nothing built so far. This world is keepers, bells, Varrin reefs, scholars and
  the Admiralty. Tie each tower to a person or a people:
  - the Varrin reef tower (Osk's elders);
  - an Admiralty tower (Tamsin's old posting, or Corvane's own);
  - a Tidewife tower (Sallow and Wren choose the tide);
  - Veil's lantern (the Index Engine ran on its light, `ch4.evt:301`);
  - a tower whose keeper is dead (Mira keeps it alone).
- **Relighting the towers should cost something.** Each one brings back some tide, so the
  party is racing water across a seabed they now depend on. The Mode 7 "map floods" idea
  (DESIGN 6c #8) fits this exactly.
- **The Warden twist is already set up, so protect it.** The blue flame burned for five nights
  *before* the caps (`ch1.evt:18`, `:211`). The Index Engine is a small Warden: a catalogue
  mind fed by lantern light that "went strange" and now "files" people "to keep them safe"
  (`ch4.evt:302`, `:544`). Make that parallel explicit late in the game: the Warden is a
  keeper that has gone wrong, as Mira could. It is a strong final-boss idea; don't lose it to
  a generic "machine god".
- **Corvane's sacrifice (Ch7) won't land** unless he has been on screen and been partly right
  (M4).
- **Hob is sent home wounded in Ch5.** That's fine, but give Mira and Hob a real scene first.
  They have not spoken to each other in the game yet.
- **The epilogue should pay off the side cast:** Rhee's soup (`ch1.evt:176`), Teo's leg,
  Durrow's tonics, Wren and Ama walking with the Tidewives, Solenne's "I'd like a word" with
  Hob (`ch4.evt:284`), the pilgrim's biscuit (`ch4.evt:52`), and the filed Proctors (m6).

### M8. Not enough words for an 8-15 hour game, and no party talk
Ch1-4 total about 10,700 words (1,560 / 2,212 / 3,057 / 3,878). From memory, and without
an exact count to cite, a full SNES RPG script is several times that over its length. The
STATUS file already flags length. Reading and NPC talk are the cheapest content there is.
*Fix:*
- Add a **party talk** command, or camp scenes like CT's campfire: one line from each
  companion per area and per story flag.
- Have every NPC change their line at each story flag, not only some of them.
- Add Osk and Pell interjections to signs and plaques (Ch4 already does this well with
  `v_wanted` and `v_acad_plaque`).

This also fixes M1, M5 and M6, because the arcs need room to breathe.

---

## Minor

- **m1. Placeholder text in the ROM:** "End of Chapter 4. The journey continues in the next
  build." (`ch4.evt:288`). This fails an exit criterion until Ch5 links up.
- **m2. "Forty years" is a tic.** Fisher Tam (`ch1:110`), the Gallow fishwife (`ch2:131`), the
  Veil scholar (`ch4:147`), and Solenne twice (`ch4:280, 312`). Add the Canalman's "thirty
  years" (`ch4:188`), Nell's "ten years" (`ch1:145`) and the pilgrim's "fifty years"
  (`ch4:43`). Keep one or two.
- **m3. "Child"** is how Wren (`ch3:78`), the Abbess (`:490, 511`) and Solenne (`ch4:306`) all
  address a 17-year-old. Give each a voice: Solenne could say "Miss Tolle", the Abbess
  "keeper's girl".
- **m4. Mira says "Father" in Ch1-3 and "Dad" in Ch4** (`ch4:16, 590, 608`). Pick one. "Father"
  matches her voice so far.
- **m5. Names drift:** "pilgrim road" (`ch3:28`, `ch4:5`) vs "the Sea Road" (`ch4:139, 189, 201`)
  vs "the Sea Lane" (`ch4:72`); "seabed" vs "sea bed" (`ch3:55`) vs "sea floor"; "Abbey" vs
  "abbey". Make a style sheet in CONTENT.md.
- **m6. A missed joke:** two Proctors "have been filed" (`ch4:302`), and after the Engine falls
  nobody finds them. Pull them out of a drawer, alphabetised and furious. This is cheap and very
  EarthBound.
- **m7. The pilgrim** walked the road "every spring for fifty years, and every spring it was
  under twenty fathoms of water" (`ch4:43`). This reads as a mistake rather than a joke. Make it
  "I've sailed over this road every spring for fifty years."
- **m8. Hob's journal never says "Mawline"**, but Mira quotes it: "Father wrote east, past the
  Mawline" (`ch2:22` vs `ch1:359`). Add the word to the journal.
- **m9. The Hermit King:** "The harbour lanterns... so that's where they went" (`ch1:323`).
  Nobody said the harbour lanterns were missing. Have one villager say so in Brindle.
- **m10. The bells:** Hob's journal says "The Abbey bells rang the night it died"
  (`ch1:358`), but Hob was on Brindle, a day's walk away, and the only ringing Sallow
  describes is after he arrived (`ch3:58`). Either the hum is how he "heard" them, or cut the line.
- **m11. "Fresh as Tuesday"** (`ch2:130`). Real weekday names are fine in a fantasy setting,
  but this world has its own calendar ("Year of the First Light", `ch3:478`). Optional.
- **m12. Weak beats:**
  - The Abbess's death gets "Mira: ..." (`ch3:514`), and Osk speaks the epitaph.
  - She sends a message to Hob ("Tell your father... I'm sorry", `ch3:511`). Mira should
    promise to deliver it, and in Ch5 deliver it.
- **m13. Window fit.** No line overflows (the wrapper handles it). Eight texts run to 3 boxes:
  `ch3:188, 456, 493`, `ch4:77, 239, 542, 561, 594`. Seventeen break mid-sentence between
  boxes. The worst are narration that splits a list across boxes: `ch2:66, 90, 170, 329`,
  `ch3:42, 187, 453, 469, 493`, `ch4:5, 67, 542, 561, 574, 583, 594`. Split them by hand with
  `\p` at a clause, or shorten them.
- **m14. Typos:** none found. The British spelling (harbour, armour) is consistent.

## Docs accuracy (living docs rule)
- STATUS.md says Pell joins at **L14** (line 155) and **L16** (line 179). The code says 16
  (`tools/data/gamedata.py:142`), and Tamsin is 20, not 18.
- CONTENT.md Ch2 beat 6 says Osk "admits the stamp is the same as on salvage his clan was
  paid to hide". In the game he deflects ("I've seen it. Around.", `ch2.evt:242`). The game is
  right; update the doc.
- CONTENT.md Ch4 cast: "Corran's inn". The innkeep is unnamed in the game.
- CONTENT.md Ch5 levels (18-21) don't follow from Ch4 ending at L20.
- DESIGN §4.3 "Learn the lanterns were snuffed deliberately" is now delivered in **Ch1**, by
  Hob's journal. Update the outline to what Ch3 actually reveals (the Abbess's complicity, Osk's
  oar).

## Credits rule (DESIGN 6b)
- **No credits roll exists yet** (STATUS "Not started"). So the rule can't be checked in the
  ROM. Flag it for the ending milestone.
- **The title screen doesn't carry the line.** DESIGN 6b says "the credits roll **and any title
  or brand screen**" say plainly that the game is entirely AI-generated. The title strings
  (`src/menu/title.asm:766-772`) have only Press Start, New Game and Continue. Add a small line
  such as "An entirely AI-generated game. Made by Claude (Anthropic)." under Press Start, or on
  a boot splash.
- **No human is named anywhere:** I grepped src/, tools/, assets/ and docs/; the ROM header
  is "LANTERN SEA" with developer id $00; every commit author is "Claude". This passes.
- *Suggested credits structure:*
  - Opening card: "LANTERN SEA. An entirely AI-generated game."
  - "Made by Claude (Anthropic)", followed by the roles: design, story, programming,
    toolchain, art, music and sound.
  - Then the cast list and "Thank you for playing". No other names.

## What is working (keep it)
- The premise and its images: a lamp that burns blue for five nights, a harbour that empties
  overnight, a drowned town lying bare, walking under the sea on a pilgrim road. It is a real hook.
- Osk's voice. "Osk says nothing, very loudly." (`ch2:332`); "I'd like to see the rope."
  (`ch2:116`); "I didn't ask. That's not the same thing." (`ch3:459`, the best line in the game).
- Osk and Teo ("You said easy money." / "I did say that."), Bessa and the net, the Gallow kid
  and the crab.
- Pell's introduction: the barrel, "I'm very good at theory", "former second-year, probably".
  It is economical and funny, and it hides the guilt line that follows.
- Solenne ("She once fined a ghost"; "The worst people usually are"), the Index Engine
  ("ALL KEPT THINGS ARE SAFE", the Academy's motto "What is read is kept" gone mad), and the
  pigeons' opinions of the statue.
- Ambry's line "The Admiral is trying to save every soul" and Pell rescuing *Tide Tables Vol. 9*
  ("That isn't the point."). That scene is a whole theme in two lines.
- Hob's chalk lantern on the milestones and "TO MIRA. WHEN SHE GETS HERE. SHE WILL." Hob is
  vivid without being on screen.

## Priority order for the builder
1. **C1-C4, one story pass:** a day ledger, one lighting rule, a Mawline that blocks
   everyone, and the daybook fixes. They touch about 30 lines in ch2-ch4.
2. **C5 + M4:** decide who capped the lamps; seed Tamsin and Corvane. Do it before writing Ch5.
3. **M1, M5, M6:** write each lead's arc into DESIGN §3, with a seed and payoff for each chapter.
   Then rewrite the Ch5-8 plan (M7, M2).
4. **M3:** cut the repeated tellings in Ch4.
5. **M8:** a party-talk system; NPC lines per flag.
6. Minors, the docs and the title line.
