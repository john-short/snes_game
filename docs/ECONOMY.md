# Economy, gear and the level curve

How gold, shops, gear, items and XP are meant to fit together, and how to check
them. The numbers live in `tools/data/gamedata.py` (items, shops) and
`tools/data/enemies.py` (enemy levels, drops). This file says what they are for.
Set by the economy review r1 (project files `milestones/economy-r1/`) and its fix
pass (Dec 14).

## XP and the level gap
- Enemy XP grows with level squared (`enemies.curve`); `gamedata.xp_for_level` grows
  as (L-1)^2.35. Fighting on level, a level takes 4-6 fights all game. Every living
  member gets the whole formation's XP (no split).
- **Gap scale** (`BtGainXp`, battle/battle.asm): at victory the formation's average
  enemy level goes to `bt_avg_lv` (an enemy's `b_luck` holds its level). Each member
  gets full XP up to 2 levels over that, then 80% at +3, 55% at +4, 35% at +5, 20% at
  +6 and 10% at +7 or more (the review's "full to +3" let the Mire's 29 fights carry
  the party from 31 to 37) (`XpGapScale`, shares of 256; never below 1 XP). Being under-levelled
  gives no bonus. The victory text still shows the unscaled total.
- So the levels follow the zones, not the number of fights, and the Mire / Veil
  Lantern order stops mattering. Replay a log with a different table:
  `milestones/economy-r1/scripts/xpscale.py`.

## Level bands (enemy levels; bosses keep their own)
| Zone | Enemies | Boss |
|---|---|---|
| Ch1 Brindle, Gull Cave | 1-4 | Hermit King 5 |
| Ch2 Flats, the Halvard | 4-8 | Bilge Queen 9 |
| Ch3 abbey, crypt | 9-11 | Bellwraith 12 |
| Ch4 road / Archive | 15-16 / 16-18 | Proctor-General 16, Index Engine 18 |
| Ch5 Shoals / fort | 21-23 / 22-25 | Vash 23 (the Ch5 peak), Argus 26 with shutters 23 |
| Ch6 tier 1 (world, Ember, Gale) | 24-29 | Matron 28, Roc 30 |
| Ch6 Mire / Veil Lantern | 31-33 / 33-35 | Mire Mother 33, Prime Lens 36, Orme 35 |
| Ch6 Rime | 36-39 | Hoarfrost 40 (Mira alone) |
| Ch7 Seabed Gate | 38-40 | (main builder) |
| Ch8 Deep Clock | plan 43-47 (rows still placeholders) | Warden |

The Archive, the fort and the Veil Lantern were raised 2 levels, the Shoals 1, in the fix pass and the abbey 1 except the Bell Imp, kept at 9 (its pair wiped the never-shops run at 10; at +2 the never-shops pair
wiped in the refectory at L12; the Lantern at +3 cost 30-50% HP a fight). The pilgrim road stayed at 15-16: with the gap
scale the pair leaves the abbey at L14, and +2 cost 23% HP a fight; the bosses of Ch3-5
were left where they were (raising them with the party ~1 level lower made Vash and
the Index Engine far too hard). Chain party levels at chapter ends (final build): Ch2 10, Ch3 15,
Ch4 22, Ch5 27, Ch6 tier 1 + Mire 36, Lantern 38, Rime 40 (the bots grind Ch4 to 22 and the
fort yard to 25). STATUS.md ("Economy fix pass") has the rest of the numbers.

## Shops
| Shop (`SHOPS` key) | Where, when | What it is for |
|---|---|---|
| `brindle` | Bram's store, Ch1 | Cutlass, Oilskin, tonics |
| `gallow` | Gallow shop, Ch2 | Padded Vest, Gull Feather, Anchor Pin, Oilskin (no Harpoon: three chests hold it) |
| `abbey` | Tidewife trader, Ch3 | tier 3: Reef Sabre, Whaler Spear, Scale Jerkin |
| `veil`, `veil_arms` | Veil, Ch4 | tier 4: Leviathan Tine, Coral Mail. No Keeper Blade / Prism Staff: the Archive's chests give both |
| `kestrel` | Tamsin's sea chest, fort barracks (sign 28,8, from the east; after TAMSIN_JOINED), Ch5 | Deep Tonic, Tide Draught, Storm Jar, salts |
| `hask` | the Hask smith (net-house sign 33,22), Ch6 from the start | tier 5 weapons, Deep Tonic, Sea Salve |
| `veil_late` | Veil outfitter after IA_DONE, Ch6 tier 2 | tier 5 armour, Gale Charm, Steady Hand |
| `gate_camp` | Ch7 gate camp sutler, after Corvane's duel | tier 6 gear (no Tamsin weapon: she already has Corvane Arms 60), Gunner Coat, Starwater |

Append new shops at the end of `SHOPS` (scripts compile `shop NAME` to its index).
Item names must be 14 characters or fewer (the shop list prints the price at column 22).

## Gear tiers
| Tier | Mira | Osk | Pell | Tamsin | Armour |
|---|---|---|---|---|---|
| 3 (Ch3) | Reef Sabre 26 | Whaler Spear 31 | Prism Staff 15 (chest) | - | Scale Jerkin 23 |
| 4 (Ch4) | Keeper Blade 40 (chest) | Leviathan Tine 46 | Archivist Rod 24 (chest) | Naval Pistol 28 (chest) | Coral Mail 32, Lumen Robe 20/30 |
| Ch6 Gale | | | | Rifled Pistol 42 (Roc) | |
| 5 (Ch6) | Squall Sabre 48 | Narwhal Pike 52 | Lamplight Rod 28 | Long Musket 48 | Reefplate 36/18, Tidesilk Robe 24/36, Signal Coat 30/22 |
| 6 (Ch7) | Lantern Edge 54 | Deepwater Fork 58 | Aurora Staff 31 (Prime Lens) | Corvane Arms 60 (gift; Sea Carbine 55 is in the table but unsold) | Abyssal Mail 41/22, Gunner Coat 37/26 (Tamsin) |
| end | Dawnsteel 58 | Abyss Trident 64 | Starglass 34 | Corvane Arms 60 | Tidewarden 46/40 |

Boss drops are unique: Matron Cinder Scale (def +10), Mire Mother Reed Ring (str +10),
Prime Lens Aurora Staff, Hoarfrost Rime Heart (all +4). Gold check: Ch4-6 pay about
25k; the tier 5 set costs about 31k, so a player chooses who to upgrade first.

## Items
- Heals: Tonic 60, Strong Tonic 240, Deep Tonic 600 (Ch5+), Kelp Wrap 120 to all,
  Sea Salve 300 to all (Ch5+), Tide Draught full (900 g, Ch5+), Starwater (3,000 g, Ch7).
- Drops: Remedy at most 16/256 and Lamp Oil 20/256 (they used to pile up: 38
  Remedies unused at the Rime). From L23 Strong Tonic drops became Deep Tonic, and
  from L26 Kelp Wrap became Sea Salve. Append new consumables at the end of
  `CONSUMABLES` so saved ids stay put.
- Damage items carry an element in the ItemTable p2 byte (`gamedata.DAMAGE_ELEM`):
  Storm Jar storm (400), Firecracker fire. `bt_action.asm @damage` reads it.

## Checking it
The chain bots model a player who shops: `Play.buy(...)` in tools/emu/playkit.py pays
shop prices straight into WRAM at the shop points in each `play_chN.py` (it models
the purchase, not the shop screen), then equips the best gear and hands out charms
(`auto_charms`). `PLAY_NOBUY=1` runs the chain as a player who never shops.
Log a run with `milestones/economy-r1/scripts/runner.py` around each play script
(`chain.sh`), then `an.py` for per-area gold, levels and HP loss. Targets: every
tower boss costs 30-50% party HP, Vash stays the Ch5 peak, gold left at the Rime
under ~5k for a buyer, no wipes in normal order.

## Boss tuning (Dec 14-15, gate PASS on 209717b, full chain 0 retries; `tools/emu/boss_balance.py -n 20`, chain bot party)
Second pass after the re-level: boss HP up where fights were short, attack/magic only where it kept 100% wins.
Win rate first (≥95%, ideally 100%), then HP left. What we learned: with the chain bot (it heals whenever
someone drops below ~40%) the median HP left barely moves when a boss gets stronger; raising attack mostly adds
random wipes (Vash at +25% attack/magic fell to 85% wins, the Prime Lens at +25% HP to 85-95%). So the lever
is boss HP (longer fights, more resources spent), not burst damage.

| Boss | Change (HP, atk, mag mult) | win% | HP left med/p10 |
|---|---|---|---|
| Bellwraith (L14 pair) | none | 100 | 77/60 |
| Ambry | none | 100 | 86/70 |
| Index Engine | HP 3.9 -> 5.07 | 100 | 80/39 |
| Commodore Vash | HP 4.4 -> 5.06 | 100 | 74/67 |
| The Argus | HP 2.9 -> 3.33 | 100 | 68/56 |
| Cinder Matron | none (HP +15% gave 95%) | 100 | 74/51 |
| Tempest Roc | 4.5/1.2/0.85 -> 5.85/1.44/1.02 | 100 | 66/55 |
| Mire Mother | 5.5/1.38/1.15 -> 6.88/1.66/1.38 | 100 | 67/41 |
| The Prime Lens | HP 3.5 -> 3.92 | 100 | 73/26 |
| Captain Orme (frigate) | 2.2/1.1/1.0 -> 2.75/1.32/1.2 | 100 | 71/49 |
| The Hoarfrost (solo) | HP 900 | 100 | 56/53 |
| Corvane, Meridian guns (Ch7) | none | 100 | 67/43, 89/64 |
| Regulator, Warden (Ch8) | none (Ch8 builder handed them over) | 100 | 63/56, 55/22 |

### Round 2: the human-like policy (Dec 15, `boss_balance.py --human -n 20`, chain party, dev 9cf071b + this pass)
`--human` heals at 30% HP (not 50%), uses a tonic only on someone under 20%, and at most two a fight. Bosses are
tuned against it: target 30-60% party HP left, 100% wins over 20 seeds. Buffed this round: Bilge Queen (2.3/0.95/0.9
-> 2.99/1.38/1.3), Proctor-General (2.9/1.0/1.1 -> 4.2/1.4/1.54; the Proctor is Archive trash too, so left alone),
the Argus (3.33/1.0/1.1 -> 4.0/1.15/1.26), the Warden's face HP 2.2 -> 2.4 (2.64 lost 2 of 40 seeds at L43 once the
script revived KO'd heroes between arms and face; 2.4 lost 1 of 40).

| Boss (party level) | win% | HP left med/p10 (human) |
|---|---|---|
| Hermit King (7) | 100 | 50/31 |
| Bilge Queen (10) | 100 | 56/21 |
| Bellwraith (14) | 100 | 58/12 |
| Ambry (16) | 100 | 66/34 |
| Index Engine (22) | 100 | 73/25 (burst fight: more attack only adds near-wipes) |
| Commodore Vash (25) | 100 | 48/17 |
| The Argus (26) | 100 | 50/13 |
| Cinder Matron (28) | 100 | 55/35 |
| Tempest Roc (31) | 100 | 60/25 |
| Mire Mother (36) | 100 | 47/0 |
| The Prime Lens (38) | 100 | 52/0 |
| Frigate (38) | 100 | 53/26 |
| The Hoarfrost (40, solo) | 100 | 53/36 |
| Meridian battery (42) | 100 | 54/33 |
| Corvane (43) | 100 | 38/0 |
| Regulator (43-44) | 100 | 55-60/44-46 |
| Warden arms, face (43-45) | 100 / 98 (n=40) | lowest HP 73-78% / ~80% (no jingle between phases, so read `low`) |

The Warden is bimodal: at +33% attack, 6 of 20 seeds dropped the party under 11% while the rest stayed near 80%, so
it got HP, not damage; the arms keep the Ch8 builder's softening (Frost Breath to all with three arms acting wiped
the party at L44). The chain reaches the Clock at L43 and the Warden at L45 after the Ch7 encounter fix.

### Playtest p04 (Dec 17)
The Bilge Queen is weak to fire and light now and has HP 5.6 (was 3.59); the Hermit King HP 2.3 (was 2.0). Glimmer
went 22 -> 30 (p04 room thread), so her light weakness made her a 100% 68/62 walkover at 4.13. At 5.6, `--human -n 40`
on fresh Ch1-2 chain states: Queen 100% wins, 53/16 HP left (dev before p04: 90%, 50/18), ~3400 frames; Hermit King
100%, 56/39. A Fight-only player faces ~55% more Queen HP than before: Arts and the Firecrackers (180 each) are the
way through, by design. Firecrackers do 180 to her.

### Round 3: economy review r2 fixes (Dec 15)
- `--human` now plays like a player (playkit `Play._human_turn`): raises a KO'd ally (Mira's Restore, else Smelling
  Salts), frees a swallowed ally with fire (Pell's Blaze, else a Firecracker), uses Sea Salve / Kelp Wrap when two or
  more are under 30%, cures poison/blind with a Remedy, and buffs on its first turn (Tamsin's Rally, Mira's Beacon
  before Lighthouse). Measure from fresh states of one ROM: win rates move with the party state, not only the seed,
  so the round 2 table above (one state per boss) didn't reproduce on other parties.
- Shops: the Kestrel sells Coral Mail, Lumen Robe and Officer Coat (tier 4 armour: the Veil comes before the Archive's
  income). `clock_cache` (shop 9, the keepers' honesty box in clock_crown, Ch8): Deep Tonic, Sea Salve, Tide Draught,
  Starwater, Oil Cask, Smelling Salts, Remedy, Gale Charm, Steady Hand (late gold's sink). Dawnsteel, Abyss Trident
  and Starglass are Ch8 chests (clock_gears, clock_pendulum).
- Drops: Tide Draught 8/256 on every L31+ enemy, Starwater 4/256, Firecracker drops at L24-26 are Storm Jars, the
  Stray Cog drops Deep Tonic. Chests: Ch6 tonic/Strong Tonic chests hold Deep Tonic or Sea Salve, the Lantern's
  Remedy chest 2 Sea Salve, the Ch8 Strong Tonic chest Deep Tonic; the Scale Jerkin (Ch3) and Whaler Spear (Ch4)
  chests, both also sold, hold 3 Strong Tonic and 2 Oil Cask.
- Arts past L33: Grapeshot (Tamsin L36, fire, all foes), Leviathan (Osk L37, water, one foe), Tidesong (Mira L38,
  party heal 220), Tempest (Pell L39, storm, all foes).
- Bot: play_ch7 buys at the sutler; play_ch3 buys two Scale Jerkins.
- Boss numbers this round: +20-25% HP for the Bilge Queen, Vash, Cinder Matron, Captain Orme, the Long Gun, the Gun
  Captain and Corvane; the Mire Mother's attack and magic -7%; the Warden's arms back to the Ch8 builder's HP 0.6
  (three of four arms must break now, and +30% on top dragged the phase); the face's magic 0.75 -> 0.7 and Abyss Gaze
  weight 2 -> 1 below half HP (two Gazes in a row, ~230 to all each, wiped a party that heals at 30%).

| Boss (`--human -n 20`, fresh states, dev f9928fa + this pass) | win% | HP left med/p10 |
|---|---|---|
| Hermit King | 100 | 50/31 |
| Bilge Queen | 100 | 65/22 |
| Bellwraith | 100 | 50/38 |
| Ambry | 100 | 63/35 |
| Index Engine | 95 | 58/30 |
| Commodore Vash | 100 | 62/47 |
| The Argus | 100 | 64/55 |
| Cinder Matron | 100 | 63/47 |
| Tempest Roc | 100 | 52/34 |
| The Prime Lens | 90 | 62/22 |
| Frigate | 100 | 59/41 |
| The Hoarfrost (solo) | 100 | 53/36 |
| Meridian battery | 100 | 67/52 |
| Corvane | 100 | 47/30 |
| Regulator | 100 | 62-71/58-64 |
| Warden (arms then face, one run; L45) | 95 | - (no jingle between phases) |

Why most bosses still leave 50-65% HP: a party that heals at 30% stays high until a boss lands a burst, so pushing
damage up turns fights into coin flips (see round 2). HP is the lever, and it lengthens fights rather than lowering
the median much. A player who heals less carefully than the bot will feel more pressure than these numbers say.
- Follow-ups from the Ch6/Ch7 play reviews r2: the Mire's trash (Bog Toad, Mire Leech, Peat Shambler) gives 0.7x XP
  (one tower took the party L32 to 37); the Prime Lens attack 1.2 -> 1.1 (85% under `--human`); the Kestrel crew
  (Interlude B fight route, entered with Pell down) hits ~10% softer. Corvane waits for the main builder's half-HP
  lamp phase.
- Corvane's lamp phase (main builder, formation `lamp`): at half HP he lights the stern lamp, takes double light
  damage and +25% attack. Measured on dev 5d09fde: `--human` 95% (55/14 HP left), chain bot 70-75%; trimming his HP or
  attack 10% didn't move the bot. Broadside (150, all, fire) is 1 in 5 of his lamp-phase turns now (was 2 in 5).
- The chain bot (`Play._battle_once`) now also raises KO'd allies, frees a swallowed ally with fire and uses party
  heal items (`_human_turn` with human=False); `--human` adds Remedy cures and first-turn buffs on top.
- play_ch6 no longer grinds gale_2 before the Roc (`PLAY_GRIND=1` brings it back): Ch6 ends at L33-34 instead of
  36-37. Without it (`--human -n 20`): Tempest Roc L29-30 100% (47/32), Mire Mother L33 100% (63/46), Matron 100%.
- World fights now come every 250-760 px on the sea lanes (Ch5/6 thread, PR 121). `rime1` (the Rime Shelf crossing and
  the Rime Light) is two Frost Hares, not three: three agi-1.6 hares with Frost Breath KO'd two of four at L38 before
  the party could buy heals.
