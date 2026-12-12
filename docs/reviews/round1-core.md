# Review round 1: core systems

Independent playtest of `dev` at `80cca00` ("Update status and design docs").
Built with `python3 tools/build.py`, played in snes9x (libretro, via `tools/emu`)
with spot checks in bsnes. Screenshots are in `docs/reviews/round1/`.

Scope: title, field, NPC dialogue, shop, inn, scripted battle (solo Mira and a
4-member party forced by writing `party` = 0,1,2,3 at `$1088`), Arts/Item/Guard/Run,
level-up, game over, field menu (every page), save to file 1, Continue + load
in a fresh emulator instance with the SRAM copied over.

Not covered: random encounters (the test village has `encounters: 0`), story
content (none yet), music by ear (only levels and stereo were measured).

## Summary

The engine is solid: no crashes or softlocks in about 40 scripted runs, walking
starts on the first frame of input (2 px/frame), menus open instantly, and
save/load works. Title art is the strongest thing in the build. The problems
are battle readability and UI polish. The most serious one: **you can't see
which enemy you're targeting**.

| # | Severity | Issue |
|---|----------|-------|
| C1 | Critical | Enemy target cursor is drawn under the command window, so it's invisible |
| M1 | Major | Party KO flashes the field map for ~1 s before the game-over screen |
| M2 | Major | Party sprites stand in the surf; they're tiny next to the enemies, have no poses, and overlap when stepping forward |
| M3 | Major | Battle status box has no HP/LP headers and nothing marks whose turn it is |
| M4 | Major | Enemy turns are hard to read: normal attacks have no message, damage numbers are tiny white digits over the light sea |
| M5 | Major | Menus are flat solid blue with single-spaced 8x8 rows everywhere; reads as placeholder |
| M6 | Major | Dialogue has no "press A" indicator, and a new page after an automatic break starts with a space |
| m1-m12 | Minor | See the list below |

---

## Critical

### C1. Enemy target cursor is invisible
**Repro:** Start any battle and choose Fight (or an offensive Art). Nothing on
screen changes: the command cursor stays on "Fight", and no cursor appears over
an enemy. Press Right/Down and the selection changes silently (the SFX plays).
Then press A and *some* enemy gets hit.

**Evidence:** During selection, RAM reads `cursor_on=1`, `cursor_x=88`,
`cursor_y=158` (the crab), and `x=152, y=158` after pressing Down (the gull).
Y=158 is the top border of the command window. Only 1-2 pixels of the cursor
show (`06-target-cursor-hidden.png`: top is in targeting mode, bottom is the
plain command menu; the only difference is the yellow speck on the border).

**Likely cause:** `BtSelectTarget` (`src/battle/bt_menu.asm`, foe loop) works
out `cursor_y = ty*8 + (ty+h)*4 - 2h - 8`, which is `12*ty + 2h - 8`. That's
about `4*ty` pixels too low. It probably wanted the enemy's top or middle, e.g.
`ty*8 - 8` (above the head) or `ty*8 + h*4` (middle). Please also check the ally
cursor path (`@ally_loop`, `b_y+4`) on screen. I couldn't get there because the
inventory was empty.

**Also:** show the target's name in the message bar while choosing (e.g.
"Shore Crab"), and dim or hide the command cursor so the player can tell the
mode has changed.

---

## Major

### M1. Game over shows the field map before fading out
**Repro:** Lose any battle (I set Mira to 2 HP and chose Guard). After "The
lights go out...", the battle fades to black. Then the **village map fades
in for about 40 frames**, fades out, and only then does "The lantern gutters out."
appear (`08-gameover-field-flash.png`, row 3 last frame and row 4 first two).
It looks like a crash or a wrong scene. Defeat should go straight from the
battle fade to the game-over screen.

### M2. Party placement and scale in battle
`05-battle-4party.png`, `13-solo-battle-flow.png`
- Mira (slot 1) stands **in the surf/horizon line** on the beach backdrop.
  Slots 2-4 stand on the sand. Party y positions need to sit on the ground band
  for each backdrop, or the whole formation should move down about 24 px.
- Party members are 16x24 field sprites facing left, next to 48-64 px enemies.
  The fight reads as tiny people far away. STATUS.md already lists missing
  poses. I'd add that the formation needs to be bigger (or use 2x battle
  sprites), with attack/hurt/KO frames. A KO'd member still stands upright
  (only an "X" in the status row shows they're down).
- The member whose turn it is steps forward about 8 px, which makes them
  overlap the member diagonally in front (Osk steps into Mira).
  Try a larger step, a different diagonal, or a highlight instead.

### M3. Battle status box: no labels, no active-member highlight
`05-battle-4party.png`: "Mira 48/ 48 12" has no HP or LP header, the
HP fraction has a stray gap ("48/ 48"), and the four rows sit on adjacent 8 px
lines. Nothing in the box shows whose command you are entering. Suggest:
- headers "HP" and "LP" (or small yellow labels as in the field menu),
- 16 px row pitch (the box has room: it is 7 rows tall and uses 4),
- highlight the active member's name (yellow) or put a small cursor beside it,
- the left box is an empty blue panel outside command input. Hide it or use
  it for the active member's portrait.

### M4. Enemy turns are hard to read
`07-enemy-turns.png` (crops every 4 frames through a round)
- Normal attacks show **no message**. The only sign of who acted is a one-frame
  white flash on the attacker. Specials do show "Gull Raider: Peck". Show
  "Shore Crab attacks" (or at least the name) for every enemy action, and lunge
  the enemy sprite a few pixels.
- Damage numbers are plain 8x8 white digits. Over the light-blue sea and
  foam behind the party they're nearly unreadable (the "6" beside Mira). Use
  bigger bordered digits, bounce them, and colour healing green.
- The HP figure in the status box updates about 20 frames after the number
  pops. Move it closer to the hit, or tick it down.
- The member being hit blinks (vanishes on alternate frames). That's fine, but
  with the small sprites it reads as flicker. A shake plus a red tint would read better.
- Enemy deaths: the sprite turns dark for about 8 frames and pops out. A
  dissolve or fade (palette fade or mosaic) would look much better.

### M5. Menu look and density
`10-field-menu.png`, `04-shop.png`
- Every window is one flat mid-blue (`#4850A0`-ish) with a white frame. SNES
  RPGs of this style nearly always use a vertical gradient (HDMA or a per-row
  palette) and often let the player pick the window colour. As it is, it reads
  as placeholder.
- Rows are packed at 8 px pitch: "HP 48/48" sits right on top of "LP 12/12",
  the shop list's 7 items form a solid block of text, and "Restores 60 HP to one
  ally." touches "Owned 0" below it. Use 16 px pitch for lists (or 12 px with a
  custom VWF row), and a blank row between description and owned count.
- Greyed (unaffordable/unusable) items are low contrast on the blue, e.g. the
  shop list at 10G and "Glimmer" in field Arts. The grey looks almost the same
  as the window.
- Empty states: Items with no items, Equip slot with nothing to equip, and Sell
  with nothing left all show a big empty window. Show "No items." etc.

### M6. Dialogue box: no continue prompt, leading space after page break
- When a page finishes, nothing on screen invites a press (`13-solo-battle-flow.png`,
  "Kid: Watch out, crabs!" sat for 120+ frames with no marker). Add a blinking
  arrow or triangle in the bottom-right corner.
- Automatic page breaks keep the space: the elder's lighthouse line
  splits as "...star, long before the" / " tides were kept." with the second
  page indented by one character. Strip leading spaces at a page/line wrap.
- The 3-line box breaks mid-sentence ("before the | tides were kept."). That's
  acceptable, but for story scenes the writers should break pages by hand
  (`\p`) at sentence ends.

---

## Minor

- **m1. Inn "can't afford" message overflows its window.** Talk to the inn kid
  with less than 30G: the one-line box is too narrow, and "room." runs over the
  right border (`09-inn-text-overflow.png`, right).
- **m2. Inn gives no feedback.** It takes about 2.5 s of black and then drops
  you back with no "HP and LP restored" message or jingle. It also charges when
  the party is already full; ask first, or say "You're already rested."
- **m3. Title cursor over the moon's reflection.** The white ▷ beside "New Game"
  lands on the bright reflection column and vanishes on some frames
  (`12-title-cursor-reflection.png`). Move the menu right by 2-3 tiles, or give
  it a dark backing.
- **m4. "Press  Start" has two spaces** (`MStrPress`). If that's for centring,
  centre it by position instead.
- **m5. Title menu text is low contrast** over the rocks and sea. The greyed
  "Continue" is very hard to see (`02-title-menu.png`).
- **m6. Battle intro text.** "Shore Crab and friends attack!" for a crab and a
  gull sounds odd. Try "Shore Crab and Gull Raider appear!", or "Enemies
  appear!" for 3+.
- **m7. Battle transition** is a plain fade. Even a short mosaic or a swirl
  would help feel.
- **m8. Victory is bare.** "Victory!" then "Got 18 XP and 16 gold." There's no
  party victory pose, and the level-up message ("Mira reached level 2!") doesn't
  show stat gains or newly learned Arts.
- **m9. Run is a per-member command.** Each member who picks Run spends their
  own turn on an escape roll, so a party can see "Couldn't get away!" several
  times in one round. Make Run one party-wide attempt taken on the first runner's
  turn.
- **m10. Game-over screen** is two lines of text on black, near the top third,
  with the To Title / Continue options off to the right. Centre the layout and
  add a dim lantern or sea graphic.
- **m11. Field grass** pattern (already in STATUS.md) is very visible in
  `03-field-start.png`. The well also reads as a small grey rock.
- **m12. File select** leaves an 8 px black band under the third file window
  (`11-continue-load.png`, middle).

## What works well (keep)
- Title screen art, logo and palette animation are good and look like a real
  SNES game (`01-title.png`).
- Responsiveness: walking starts on the first held frame at 8 frames/tile.
  Menu open/close is instant, and battle commands show up about 1 s after the
  intro text.
- Save/load: saved to file 1, copied SRAM into a fresh emulator, Continue
  defaulted to the saved file, and it loaded at the right tile with the right
  gold (`11-continue-load.png`). The file card (portrait, place, time) is clear.
  bsnes boots and renders the same as snes9x.
- Shop flow (buy/sell, quantity box, owned count, description) is complete.
- Audio: no clipping (peaks about 27k), real stereo spread in battle and title
  music, and the title fades in nicely. I didn't judge timbre or composition by ear.

## Balance notes (one fight, not a simulation)
- Solo Mira at Lv1 vs Shore Crab + Gull Raider: she kills each in 2 hits
  (13-15 damage) and takes 5-6 per enemy hit. She ended at 25/48 HP. That's
  48% HP lost in the first scripted fight. That's fine if inns and Tonics are
  close by, but harsh for a tutorial.
- With 4 members the same fight is trivial (everyone at full HP).
- Starting gold is 50, the inn costs 30 and a Tonic costs 20 (heals 60, more
  than Mira's max HP). That works. Expect the economy to need a sim once real
  chapters exist.

## How these were produced
Scripts drove `tools/emu/drive.py` with save states. These are the useful RAM
addresses for repros: `party` `$1088` (4 bytes), `gold` `$1080`, `chars`
`$1194` (64 bytes each, `CHR_XP` +2), battle `b_hp` `$1820`, and `cursor_on`,
`cursor_x`, `cursor_y` from `build/lantern.sym`.
