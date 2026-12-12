# Graphics review, round 1 (art direction)

Reviewer: independent art-direction pass (not the builder). Scope: **graphics only**.
Build reviewed: `dev` at `cd95c47` (Chapter 1, Brindle Isle). Benchmark: the best
16-bit JRPGs (FF6, Chrono Trigger, Secret of Mana, Seiken Densetsu 3, Terranigma,
Lufia II, Tales of Phantasia). No game code was changed.

How this was checked:
- Every Chapter 1 map rendered in full from the real map data and tileset CHR/palettes
  with `scripts/rendermap.py` (it reuses `tools/mapc.py`'s own auto-tiling, so the
  output matches what the ROM draws; spot-checked against snes9x screenshots).
- snes9x screenshots of title, prologue, village, interiors, lighthouse, Gull Cave,
  the boss den, random battles, the Hermit King fight, field menu, save screen and
  game over (test builds via `LS_START` / `LS_LEVEL`).
- Source art read in `tools/art/*` (tilesets, sculpt renderer, enemy designs,
  backdrops, sprites, font) plus palettes and tile counts from `build/gfx`.
- Mockups (images 02, 03, 12, 16) were made with the scripts in
  `docs/reviews/graphics-r1/scripts/` from the game's own assets.

Images are in `docs/reviews/graphics-r1/`.

---

## Summary

The game has a clean, consistent outline style and readable characters. The title
screen is the best piece of art in the game, and the 10-pose battle party sheet is
solid. Almost everything else is still far below the 16-bit benchmark. In order:

1. **Visible auto-tiling bugs** cut boxes into the harbour, the lighthouse
   plateau and the beach (P0, cheap to fix, mock in 02/03).
2. **No sense of height or depth anywhere.** Cliffs, cave walls and interior walls
   are all one tile tall, with no shadows and no light.
3. **Maps are composed as grids of copies.** Six identical houses, identical trees in
   columns, box rooms, caves made of staircase-stepped blobs.
4. **Nothing moves.** No water, flame, smoke, wave, palette-cycle or backdrop
   animation exists in field or battle code.
5. **The SNES's signature tools are barely used.** Color math and HDMA appear
   only for flashes and the window gradient. There is no lighting, no parallax and
   no sky gradients in field or battle.
6. **Text and UI read like a debug terminal.** A monospaced 5-px font in 8-px
   cells, thin 1-px frames and cramped 8-px rows (mock in 12/16).
7. **Enemy art looks procedural**, like shaded clay primitives. 35 of the 62 enemies
   are recolours of 10 bodies, and the first boss doesn't show what the script says
   it is.
8. **The tile and palette budget is mostly unused.** Village 368/1024 tiles,
   interior 195 tiles with 4 of 7 palettes, cave 143 tiles with 3 of 7 palettes.
   There is room for 3 to 5 times more variety at no hardware cost.

Rough scores against the benchmark (10 = FF6/CT level): Title 6, Village 3,
Interiors 3, Caves 2, Battle scene 4, Enemies 4, Party sprites 6, Field
sprites 5, UI/Text 3, Effects 2.

---

## P0: bugs and must-fix

### P0-1. Auto-tile seams: boxes around every object on mud, cliff top and sand
![Brindle full map](graphics-r1/01_brindle_full.png)

- **What's wrong:** in `tools/mapc.py` a terrain only joins itself, plus the
  `JOINS` table, which covers water/sea/path only. So every `mud2`, `mud3`,
  `mud_debris`, `mud_fish`, `puddle`, `anchor`, `rowboat`, `boat_*` and
  `pier_post` cell cuts a dark-outlined hole in the `mud` terrain. Every bush, rock,
  `stone_marker` and lighthouse cell on the plateau gets its own little cliff box and
  face. On the beach, `crate`, `barrel` and `bell` have *grass* bases, so they sit on
  green squares in the sand (image 02, top).
- **Fix (mapc, no art needed):** add terrain families to `JOINS`, e.g.
  `'mud': {mud, mud2, mud3, mud_debris, mud_fish, puddle, anchor, rowboat, pier, pier_post, boat_*}`
  and `'cliff': {cliff, bush, rock, stone_marker, lamppost, lh_*}`. Images 02 and 03
  show this exact change rendered.
- **Better fix:** object metatiles should be *overlays*. Store only the object
  pixels (upper or lower with colour 0 transparent), and let mapc compose them over
  the auto-tiled terrain of the cell, taken from the object's neighbours or from a
  `base:` field in the legend. Then a crate works on sand, grass or planks, and the
  bug class goes away. Add a mapc warning when a terrain cell borders a
  non-joined object cell of the same base colour.

![Mudflat before/after](graphics-r1/02_mock_mudflat_joins.png)
![Plateau before/after](graphics-r1/03_mock_plateau_joins.png)

### P0-2. Elevation is unreadable
![Lighthouse plateau in game](graphics-r1/04_lighthouse_field.png)

- **What's wrong:** the cliff is a 16-px stone strip with the *same* grass on top as
  below, outlined by a 1-px dark line. Players read it as a low wall, not a raised
  plateau. The lighthouse appears to stand on a lawn.
- **Fix:**
  - Make cliff faces **2 tiles (32 px) tall** for a one-level rise, with three rows
    of pieces: a lit lip/edge row (grass overhang with a 1-px highlight), a
    rock-strata body with vertical cracks, and a base row with a dark contact shadow
    on the ground below.
  - Give the plateau top a slightly lighter, yellower grass ramp (sun-facing).
  - Add diagonal cliff corner pieces so edges aren't all right angles.
  - Cut the stairs *into* the face, with side walls.
  - Use the same 2-tile rule for cave walls (P1-4) and interior back walls (P1-3).

### P0-3. Battle staging: hero on the horizon line, tiny enemies in one row, no shadows
![Cave battle](graphics-r1/14_battle_cave.png)

- **What's wrong:** Mira's feet sit on the backdrop's horizon (y≈115) while the
  enemies stand 25 px lower on the floor, so she seems to float behind them. Enemies
  are 32–48 px wide in a single row on one baseline, and two of them overlap the
  target cursor. Nobody casts a shadow, and the floor below y≈150 is hidden by
  windows.
- **Fix (mock in 16):**
  - Put the party on the floor in a staggered diagonal: slots about (186,104),
    (204,128), (176,140) and (214,152), front to back. Do the same for enemy
    slots, mirrored, with 2–3 depth rows.
  - Add a 50% dark ellipse shadow sprite under every battler, using sprite colour
    math half-subtract or a dithered dark sprite. Flying enemies get a smaller shadow
    on the floor, offset below them (mock: bat).
  - Raise normal enemies to **48–64 px** and bosses to **96–128 px** (see P1-7).
  - Make the battle backdrop floor extend to the bottom of the screen so the gap
    under the windows isn't a flat band.

![Battle layout mock](graphics-r1/16_mock_battle_layout.png)

### P0-4. Font and text windows
![Dialogue before/after](graphics-r1/12_mock_dialogue.png)

- **What's wrong:** glyphs in `tools/art/font.py` are 4–5 px wide but drawn in fixed
  8-px cells, so every letter has a 3-px gap. "Mira: Mm... the storm's" spreads over
  the whole box. The 1-px dark-navy shadow vanishes on the blue gradient. The frame
  is a 1-px white rectangle. This is the single most-seen graphic in an RPG.
- **Fix:**
  - **Variable-width font** (VWF): render text into a 2bpp tile buffer per window
    line at glyph width + 1 px. The glyph bitmaps already exist, so this is engine
    work, not art. Mock 12 uses the game's own glyphs.
  - Make the shadow near-black (#101030) and draw it right *and* down.
  - Put the speaker name on its own line in gold, not "Mira:".
  - Draw a framed window: an outer dark line, a 1-px cream highlight, a 1-px warm
    grey mid and an inner dark line, with 4×4 brass corner studs to match the
    lantern motif.
  - Use a gold continue-arrow that bobs 1 px, not a hollow white triangle.
  - Use 13-px line pitch so 3 lines fit.

### P0-5. Hermit King (first boss) misreads
![Boss battle](graphics-r1/15_battle_boss.png)

- **What's wrong:** the script calls it "a crab the size of a rowboat, its shell
  crusted with bottles, bells and broken lanterns". The sprite is a smooth grey
  sphere with orange dots next to a lumpy orange "clay" body. The legs merge into one
  mass and there are no eyes or claws that read. It fights on the same generic cave
  backdrop as the bats. The field "shell heap" sprite is 16×24, the size of a pot.
- **Fix:**
  - Hand-pixel this boss (don't use sculpt). About 112×88: a whelk/conch shell (a
    spiral read from the aperture, not a ball) encrusted with 3–4 recognisable props:
    a green bottle with specular, a brass bell, and a cracked lantern that glows via
    a palette-cycled colour. Make the claws big and asymmetric (one huge crusher),
    give it eyestalks with highlights, and give it 4 legs with clear
    segment/joint lines.
  - Make a unique den backdrop: a hoard pile of glinting junk on the back wall, a
    dim shaft of daylight from the cave mouth (HDMA-shaped additive window), and
    puddles on the floor.
  - In the field, the heap should be a 32×32 or 48×32 multi-tile object in the
    tileset (lower and upper layer), with a palette-cycled glint.

---

## P1: major quality gaps

### P1-1. Brindle village composition
(image 01)
- **Grid layout:** two rows of houses on two parallel 1-tile paths.
  - Bend the main road.
  - Give it a 2-tile width with worn edges and a cobble square around the well
    and bell.
  - Leave buildings offset and at slight angles to each other (in the tile
    sense: staggered rows, different setbacks).
- **Six identical houses** (same red roof, same wall, same window layout).
  - Make at least 3 building kits: a stone fisher cottage with slate-blue roof,
    a timber net-shed with thatch, and an inn/shop with signboards.
  - Vary widths (3–6 tiles), chimneys (smoke sprite), window boxes and doors.
  - Add awnings, stacked lobster pots, nets on frames, and drying fish on lines.
- **The harbour mud is 40% of the map** and reads as a brown carpet with boxes.
  - Repaint the tidal flat as *wet sand*: a sand ramp that goes darker and bluer
    toward the sea, ripple lines, tide pools that reflect the sky (light-blue
    centre), stranded kelp, mussel beds, and a beached hull lying tilted with a rope
    to a post.
  - Animate the shoreline foam (P1-6).
- **Trees are one lollipop sprite stacked in columns.**
  - Use 2–3 tree types: a wind-bent pine, a round oak, and a scrub bush.
  - Let canopies overlap via the upper layer so the forest edge is a mass, not
    a fence of identical trees.
  - Break the edge with bushes and rocks.
- **Lamp posts** float on open grass. Put them at path junctions and give them a
  warm glow (palette cycle, or a small additive sprite at dusk).
- **Grass texture repeats visibly:** a strong dark chevron in every 16-px tile
  makes a wallpaper pattern (image 04, image 23).
  - Cut the internal contrast to 2 adjacent shades.
  - Make 4 grass variants plus 2 tufts.
  - Scatter them with a 32×32 macro pattern, not per-cell hashing alone.
  - Add soft darker patches near walls and under trees.

### P1-2. Lighthouse
- **Outside:** the tower is good, but it's 2 tiles wide and sits flush on the
  lawn.
  - Add a base plinth and a keeper's annex.
  - Add a 2-px shadow cast to the right.
  - Light the lantern room via palette cycle (it's dead in Chapter 1 until relit,
    which is a great before/after moment).
- **Inside (image 05, middle row):** the three floors are square stone boxes.
  - Make them round or octagonal, using diagonal wall pieces.
  - Put a spiral stair against the wall, and draw window slits as light shafts
    (additive color math on a BG3 or sprite shape).
- **Lamp Room (image 07):** this is the climax room of the chapter, and it's a
  grey square with a flat disc on the floor and two floating yellow rails.
  - Make it round with tall glass panes all the way around.
  - Show the night sea and stars beyond them on BG2, scrolled with parallax.
  - Raise the great Fresnel lens on a pedestal at centre, with stepped glass
    rings, catching the colour of the sea.
  - Add a brass railing ring.
  - When the lamp lights: an additive radial glow, and the beam sweeping across
    BG3 via HDMA.

![Lamp room](graphics-r1/07_lamp_room.png)

### P1-3. Interiors (image 05, image 06)
![Tolle house](graphics-r1/06_tolle_house.png)
- **Back walls are about 1.5 tiles tall**, side walls are 1-px lines, and there
  is no wall thickness or ceiling edge. The SNES norm is a 2–3 tile back wall
  (plaster or panelling, a skirting board, a top beam) with 1-tile-thick side
  walls seen from above.
- **No contact shadows.** Furniture floats on the floor. Bake a 2–3 px darker
  floor band under the right and bottom edges of furniture and below the back
  wall.
- **Rooms are sparse and centred**, with 50–70% bare floor.
  - Add clutter clusters: tables with bowls, coats on pegs, a hanging lantern,
    floor rugs under seating, crates in corners, a kitchen corner (pots, hanging
    herbs), and fishing gear (it's a fishing village).
  - Every home should say who lives there.
- **All 7 houses use one kit and the same palette.**
  - Give the chapel a cool palette, high arched windows that throw coloured
    light patches (additive), and pews with ends.
  - Make the inn warm and busy, with a bar counter, barrels and a hearth glow.
  - Give the weaver house looms and yarn.
- **Floor planks** are mid-saturation noise. Use longer boards with staggered
  seams and less per-pixel noise.
- **The interior palette uses 4 of 7 palettes and 195 tiles**, so there's plenty
  of room.

### P1-4. Gull Cave and the den (images 08, 09)
![Gull cave 2](graphics-r1/08_gull_cave_2.png)
- **Walls are a 1-tile purple strip** and diagonals are staircase steps. The void
  is a busy purple texture, and the floor is flat khaki (mud-olive) with pink
  specks.
  - Use 2–3 tile wall faces with a lit top lip and vertical rock folds.
  - Add proper diagonal wall pieces (45°), and a dark *ceiling mass* (near-black
    with sparse highlights) instead of a textured fill.
- **This is a sea cave.** Shift the palette to wet teal and blue-grey rock, with
  sand floors, barnacle and mussel clusters, kelp, driftwood, shell litter,
  stranded bottles and lantern junk that foreshadows the Hermit King.
- **Water is rectangles with white outlines.**
  - Use soft-edged tide pools: a wet dark rim, then a lighter shallow band, then
    a deep centre, with an animated shimmer via palette cycle.
  - Show the bridge's support posts and its shadow in the water.
- **Lighting:**
  - Darken the map with subtractive colour math (fixed colour about 6/31) or a
    darker palette set.
  - Add additive light shafts where daylight leaks in, and a warm pool around
    the lantern shrine.
- **Boss den:** a diamond blob with pink dots. Give it a shape (a back alcove for
  the hoard), a hoard pile of junk glinting with palette cycling, and the cave mouth
  daylight at the exit.
- **Tile budget:** 143 tiles and 27 metatiles used, out of 1024 tiles.

### P1-5. Battle backdrops (image 18)
![Backdrops](graphics-r1/18_backdrops.png)
- **Every backdrop is three flat horizontal bands** (sky/wall, horizon, floor)
  with motifs copied every 64 or 128 px: four identical abbey windows, four
  identical bookcases, two banners, gears and crystal spikes.
- **The cave backdrop is the weakest** (image 14). It is mostly empty, and a row
  of cyan dashes repeats every 64 px, which reads like rain or a glitch.
- **Fix:**
  - Compose each backdrop as a picture with a focal point: an off-centre arch,
    a waterfall, a shaft of light.
  - Give the floor perspective: lines that converge toward the horizon, and
    tiles that get bigger toward the bottom (bake it, or use HDMA BG
    scroll/scale per line).
  - Break repeats by using 256 px of unique art, then mirroring.
  - Add slow animation: drips, kelp sway, crystal twinkle by palette cycle, and
    HDMA horizontal wave on underwater and heat backdrops.
  - Add an HDMA sky gradient on outdoor ones.
  - Give each boss its own backdrop.

### P1-6. Nothing animates
- **Field and battle code have no tile animation, palette cycling or
  backdrop animation** (checked `src/field`, `src/battle`; screenshots 37 frames
  apart are identical).
- **Add a per-frame palette-cycle and tile-swap service in NMI** (a DMA of 1–4
  tiles per frame is cheap) for:
  - sea and pond shimmer
  - shoreline foam (3 frames)
  - flowers swaying
  - torch and hearth flicker
  - chimney smoke (a sprite)
  - lighthouse lamp
  - cave drips
  - glints on the hoard
- **The title already does an animated palette.** Reuse that code.

### P1-7. Enemy roster (image 17)
![Enemies](graphics-r1/17_enemy_roster.png)
- **The sculpt renderer** (`tools/art/sculpt.py`) gives every enemy the same look:
  smooth ellipsoids with Bayer-dithered lighting. It reads as 3D clay, not
  hand-drawn pixel art. The worst cases are the golems, the box "engine" boss and
  the capsule humanoids. Soldiers, robed figures and officers have peg heads with
  no faces.
- **35 of 62 enemies are recolours of 10 bodies:** golem ×5, crab ×4, slime ×4,
  eel ×4, gull/jelly/robed/knight/soldier/wisp ×3. A recolour every area is
  fine as filler. But each area also needs at least 2 unique silhouettes, and
  late-game swaps should add parts such as horns, armour plates or extra limbs.
- **Fix, in order of value:**
  1. Hand-paint all bosses (P0-5 spec).
  2. Hand-cleanup pass on sculpt output:
     - remove the dither noise on small enemies
     - add selective outlines (lighter outline on the lit side)
     - make eyes and faces at least 2×2 with a highlight
     - add 1–2 sharp accent details per enemy (teeth, fins, rivets)
  3. Scale: 48–64 px normals, 96–128 px bosses.
  4. Humanoids: draw faces, hands and weapons at readable size; give officers
     distinct hats and coats.

### P1-8. Field sprites: one body for everyone (image 19)
![Field sprites](graphics-r1/19_field_sprites.png)
- **All 20 characters share the same 16×24 body** (`chars.character_frames`);
  only the hair and palette change. As a result:
  - The **child is adult-sized**, and the elder stands as straight as the
    heroes.
  - **Hob (Mira's father) uses villager_m's body**, and **Corvane (the villain)
    is the officer with different hair**.
  - NPCs share palettes 4/5/6/7, so villager_m, villager_f, child and Hob are
    the same colours, and so are Rhee, elder and sailor.
- **Fix:**
  - Draw 3 bodies: child (16×16 or 16×20), adult, and heavy/stooped (the elder
    with a cane, a broad sailor).
  - Give named characters unique silhouettes: Hob's keeper coat and beard,
    Corvane's long coat, epaulettes and bicorne, Rhee's apron and shawl, the
    tidewife's hooded robe.
  - Give each named character their own palette (8 OBJ palettes: share among
    extras only).
  - Add a 1-row dark oval shadow under every field sprite.
  - Add an idle blink or breath for still NPCs.

### P1-9. Field menu (image 13)
![Menu](graphics-r1/13_menu.png)
- **Problems:**
  - The "portrait" is the 16-px field sprite.
  - The HP and LP rows touch, with 0 px leading.
  - The cursor touches the label ("▷Status").
  - The left panel is 85% empty with one member.
  - The panel's bottom frame shows broken corner pieces where it meets the
    location bar.
- **Fix:**
  - Use 32×32 face portraits (4 heroes; they can double as dialogue portraits)
    or the battle idle frame.
  - Lay out 4 fixed 44-px party slots, each with name/Lv on line 1, an HP bar
    with numbers on line 2, and an LP bar on line 3, with a 2-px gap.
  - Leave a 4-px gap between the cursor and the text.
  - Fix the frame join.

---

## P2: polish

- **Title (image 10):**
  - The logo crowds the top edge (12 px). Move it down 8 px, or shrink the
    "SEA" line.
  - The lamp beam starts away from the lamp and is very faint. Anchor it at the
    lens, and make it a wedge of additive color math (an HDMA window) that sweeps
    slowly.
  - The cliff is a flat dithered slab. Add 3 rock planes with moonlit top edges.
  - The moon reflection is wider than the moon. Taper it and break it into
    rippling dashes (HDMA line shift).
  - "Press Start" is thin and low-contrast. Use the VWF with a dark outline, and
    make it pulse.
- **Prologue (image 11):** 8 pages of text on black. Show pictures:
  - The title scene in a storm palette (the same art with a darker, desaturated
    palette).
  - Rain via scrolling BG3 or HDMA.
  - Lightning as an additive full-screen flash.
  - The lamp going out (palette fade on the lens only).
  - A 4-panel "every light went dark" sequence of distant lighthouses blinking
    out.
- **Game over (image 22):** it works, but the lantern is a tiny 16-px icon in a
  black void. Make it a 32–48 px lantern with a guttering flame (palette cycle),
  and dim the last battle frame behind it instead of black.
- **Status shown as letters** ("P", "X" after LP in battle). Use 8×8 icons.
- **Battle party (image 20):** good poses and consistent. All four share one
  body template. Vary build (Osk broader, Pell shorter), and draw weapons at 2-px
  thickness so they read.
- **Village palette:** stock-saturated greens and RGB blues, with no unifying
  light. Pick a key light (warm late-afternoon) and hue-shift every ramp toward
  it: warm yellow-green highlights, blue-violet shadows. The sculpt code already
  does this for enemies. The cave floor ramp (khaki) should go teal-grey
  (image 21).
- **Map edges:** small interiors float in black with a stray 1-px frame line
  (image 05). Fill the outside with a dark wall-top colour and centre the room
  behind a vignette.

![Palettes](graphics-r1/21_tileset_palettes.png)

---

## Effects checklist (what the SNES can do that the game doesn't yet use)

| Effect | Where to use it |
|---|---|
| Color math add (fixed colour or sub-screen) | lantern and window light pools, light shafts, lightning, magic flashes |
| Color math subtract | cave darkness, night, the den |
| HDMA gradients (COLDATA per line) | battle skies, title sky, sea horizon fade |
| HDMA scroll per line | heat and underwater waves, reflection ripples, parallax bands in backdrops |
| Windows (masking) | lighthouse beam wedge, spotlight on the boss reveal, iris transitions |
| Palette cycling | water, lamp, foam, hoard glints, crystal twinkle |
| Tile animation (DMA) | foam, flowers, flames, drips |
| BG2 or BG3 overlay | clouds and shadows over the village, fog in the cave, rain |
| Mosaic | already used for battle entry. Also use it for warp and teleport |

---

## Suggested order of work

1. P0-1 (mapc joins and overlays) and P0-3 (battle positions and shadows): small
   code changes, big visible win.
2. P0-4 VWF and window frame (every screen benefits).
3. An animation and palette-cycle service (P1-6), then water, foam, lamps and
   flames.
4. Tileset rework in this order: cliffs (2-tile), village kit and harbour, grass
   variants, interiors (walls, shadows, clutter), cave (walls, palette, pools).
5. Hand-painted Hermit King, den backdrop, cave backdrop.
6. Field sprite bodies and palettes, menu portraits.
7. Then carry the same standard into Chapter 2+ assets *before* making more of
   them. Every new area should ship with unique backdrop, tileset palette,
   animation and at least 2 unique enemy silhouettes.

Tooling suggestion: move `scripts/rendermap.py` into `tools/maps/` and have the
build write a full-map PNG per map. Reviewing whole maps at once is how the seam
bug was found.
