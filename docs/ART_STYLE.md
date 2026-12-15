# Lantern Sea art style guide (proposal from style review r1, Dec 14)

For every art thread: field tiles, field sprites, battle backdrops, enemies, battle heroes, portraits,
world map, UI. It writes down what the best-rated art already does (Archive, Flats, abbey, painted
enemies) so new and redrawn art lands in the same game. Suggested home in the repo: docs/ART_STYLE.md,
linked from docs/PIPELINES.md.

## 1. One light

- **Key light from the upper left** in every field map, prop, sprite, enemy, hero and portrait.
  Highlights on upper-left planes, core shadow lower right, cast shadows fall **down-right**.
- Interior shafts (shafts.py) and painted light pools must agree: drift positive (to the right).
  Exception only where a visible window or fire on the map says otherwise, and then the props in that
  room shade from that source too.
- A reflected rim (one tone above the core shadow) on the lower right of round forms: enemies, heroes,
  portraits, big props. Not on field sprites (too small).
- Backdrops may have a local light (fire, lamp, window) but the battlers are still lit from the upper left
  so they read the same in every fight.

## 2. Colour

- **Ramps**: build every material as a 4-6 step ramp. Shadows shift hue toward blue-violet and get a little
  more saturated; lights shift toward warm yellow and lose saturation. Never darken by mixing in grey or
  black. Starting ramps: sheets/11_proposed_master_ramps.png (snapped to 15-bit):
  - ink `#181018`
  - skin `#d04828 #e09060 #f0c8a0 #f0d0b8 #f0d8c8 #f0e8d8`
  - lantern gold `#904820 #c87820 #e0b040 #e0c070 #e0d098 #e8e0c0`
  - sea navy `#202040 #203058 #283878 #4068a8 #78a0c0 #b8d0d8`
  - cool stone `#485050 #606868 #788888 #98a0a0 #b0b8b8 #d0d0d0`
  - warm wood `#482820 #603828 #785030 #a87848 #c0a080 #d0c8b8`
  - mud / seabed `#684838 #886848 #a89060 #b8a880 #c8c0a8 #d8d8c8`
  - foliage / mire `#284828 #406030 #587838 #80a058 #a8b888 #c8d0b8`
  - ember `#702020 #a03828 #c85828 #d08060 #d8a890 #e0c8c0`
  - ice `#4870a0 #7098c0 #a0c0d8 #b8d0e0 #c8e0e0 #d8e8e8`
- **Ink**: the darkest colour anywhere is from the ink family: `#181018` (outline, OBJ), `#100c18` (BG void,
  deepest shadow). No pure `#000000` except the lantern-dark void that must turn black on purpose.
- **Saturation budget**: ground and walls stay below about 0.35 mean saturation; saturated colour is kept
  for things the player should look at (heroes, chests, lamps, enemies, story props). An area's mean
  saturation should not jump more than 0.15 between rooms of the same place (the abbey's wood rooms do).
- **Area key colours** (one per area, used in field, backdrop and enemy palettes alike):
  Brindle sea-green and white; Gull Cave teal-black; Flats ochre mud; Gallow granite grey; wreck tar brown;
  abbey grey-green stone; Veil/Archive warm parchment and brass; fort night navy and lamp orange;
  Shoals cold blue-grey; Skerry ember orange on basalt; Gale storm slate and signal flags; Hask straw and
  hide; Mire moss green and bog black; Veil Lantern glass indigo and white light; Rime ice blue and snow.
- **Hero colour identities** (the same in battle, field sprite, portrait and menu bust): Mira sea-blue coat
  (battle `#1c2850 #3464ac #78a8d8`); Tamsin a darker, greyer naval navy (battle `#121626 #364268
  #66738f`; r7 lifted the mid from `#2c3550` and added a 1 px rim on both edges so she reads on dark stages); r8 adds her one
  saturated accent, a small crimson sash `#b8283c` (a 2 px band on the belt line, knotted with a short tail at the
  back hip): field sprite and portrait should carry the same sash with her white collar and brass buttons, so the two blues separate in value as well as hue (put
  them side by side in greyscale: Tamsin's mid must sit at least a ramp step below Mira's); Tamsin's black hair is a
  cool lavender-black ramp (`#221e34 #4a4566 #8e8ab0`) and her skin `#bc735a #eab894 #fadfc4`, a step lighter than
  the coat so her head never merges with it (Dec 15, coordinator; battle, field and portrait match); Pell green robe;
  Osk ochre oilskin over grey fur. Decided Dec 15; a new hero palette checks against these four.
- **Field and battle are the same place**: a backdrop is a view inside its own field room or area: same
  floor material, same key colour, same time of day. Mean luma and saturation within 0.12 of the field.

## 3. Outlines

| layer | rule |
|---|---|
| Field actors (OBJ, 16x24) | full 1 px outline, ink `#181018`. Keeps them readable on busy floors. |
| Field props on BG (furniture, rubble, barrels) | outline only on the silhouette, in the darkest step of the prop's own ramp, not ink. |
| Ground textures (floors, mud, grass, paving) | no outlines. Joints and seams are one step darker than the material, never ink. |
| Walls, cliffs, building faces | the top lip gets the lightest step, the foot a contact shadow; no ink lines. |
| Painted enemies, battle heroes, portraits | selective outline: ink on the shadow side and the bottom, lit edges drop to the darkest local tone or nothing. |
| UI | 1 px border in lantern gold on navy; text has a 1 px ink drop shadow, no outline. |

## 4. Scale and proportion

- Field: 16 px grid; actors 16x24 drawn about 2.5 heads; a door is 16x24-32, a table top 24-32 px,
  a bed 16x32, a tree at least 32-48 px tall, a house at least 4 cells wide and 3 high. Nothing a person
  can walk past is shorter than a person unless it really is (a barrel, a chair).
- Battle heroes: one height for the four heroes (proposed 36-40 px, 3 heads), each with its own silhouette.
- Battle enemies: humans and human-sized foes at most 1.35x hero height (about 50 px) and in the same
  head-to-body ratio as the heroes, so a soldier is a soldier next to Tamsin. Beasts and bosses are free,
  but a boss that is big is drawn big, not drawn at another pixel density.
- Portraits: one frame size for everyone; the head fills the same share of the frame for every character.
- One pixel size: everything at 1x. Mode 7 may scale, but its source art must be clean pixel clusters at
  the scale the player sees most (world map near zoom), never an airbrushed picture.

## 5. Texture scale and density

- Floor features (paving stones, planks, cracks, terrazzo chips) 8-16 px; never a uniform 8x4 wallpaper
  across a whole room. Break repeats with alternates, wear and props (the abbey's random ashlar and the
  Archive's herringbone are the reference).
- Pixel noise: busy texture only near walls, doors and props; the middle of a floor is the quietest part
  of the screen (actors stand there).
- Grass and ground have 3 visible values at least (base, shadow cluster, light tufts), as on the Flats mud.

## 6. Dithering

- Checker dither only for a 2-step transition in a band 1-4 px wide: soft shadows, light pools, the
  edge of fog or a shaft. Never as a fill over an area and never a Bayer pattern.
- Battle ground shadows (battle_obj.py tiles 192-194) are a solid dark ellipse: the checker read as noise on
  textured floors (battle party r7 reviews).
- Shadows of props and actors: dithered oval of the darkest local tone, offset down-right (field actors'
  shadow is ink today and centred; move it 1 px right and use the floor's darkest step where the palette
  allows).
- No 30 Hz flicker for transparency; use colour math.

## 7. Scene light on sprites

- Battle: each backdrop names a key colour; hero palettes (and enemies that are not light sources) are
  blended 15-25% toward it at load time. Night and dark scenes also lower value one step.
- Field: keep colour math tint at night; in lamp-lit rooms the actors keep their palette.

## 8. Portraits

- Painted rules (section 3 selective outline, 4-6 step ramps, light upper left, rim lower right).
- Same colours as the hero's sprite palette for hair, skin, clothes and accent (sprites.PALETTES, built by fieldcast.palette),
  stepped into ramps with section 2.
- Three-quarter view facing right (toward the text), shoulders in frame, same head size for all.
- Background: none or a flat navy matching the window, never a gradient.

## 9. UI

- Windows: deep sea navy body (`#202040` to `#283878`, no rainbow gradient), 1 px lantern-gold border
  `#e0b040` with a `#904820` inner shadow line, square corners rounded by one pixel.
- One font family: the VWF everywhere (dialogue, menus, battle, title); numbers may use a fixed-width
  digit set in the same face.
- Names and headings in gold `#e0c070`, body text warm white `#f0e8d8`, disabled `#7098c0`.
- Windows stay inside the safe area (8 px from every edge).

## 10. Checklist before an art commit

1. Light from the upper left, shadows down-right?
2. Ramps hue-shifted, darkest colour from the ink family?
3. Outline rule for the layer (table in 3)?
4. Scale against a hero standing next to it (field) or the party (battle)?
5. Field room and its backdrop side by side: same place, same time of day, luma/saturation within 0.12?
6. Dither only in transitions?
7. Seen in the emulator next to the rooms before and after it in play order, not only alone.
