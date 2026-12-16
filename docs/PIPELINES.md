# Content pipelines: how to add things

Every pipeline ends the same way: build, look at the preview or render, then run the
playthrough script, then update STATUS.md (and CONTENT.md if the plan changed).

## A map
1. Author it in Python in the chapter's file (`tools/maps/ch1.py` .. `ch4.py`; a new chapter file is called from `tools/build.py` after the others). `ch2.py` has `shape()` (organic coastlines from a field function plus noise) and `tidy()` (removes one-cell spurs so cliff faces stay two rows tall).
   `m = Map('name', 'tileset', w, h, fill, music='SONG_X', encounters='group', title='Shown Name', flags='dark save')`.
   Draw with `rect/hline/path/block/pic/room`, then add `npc/warp/sign/chest/trigger`, `m.init = 'script'`, and `m.reach_open` for puzzle cells. Finish with `m.write()`.
2. Metatile names come from the tileset json (`build/gfx/ts_<tileset>.json`); pictures are `name_cx_cy`. A `'a|b'` cell picks a variant.
3. Warps land on the destination cell. An interior's exit should point one tile below the door (see `door_of`, `DOORS`, `out()` in ch1.py).
4. Build, then check `build/maps_png/<name>.png`. reach.py tells you about anything cut off.
5. Limits: at most 512 distinct metatiles per map, w*h at most `$4000`, 16 actors (player + NPCs + chests).

## An event or dialogue
1. Write it in `assets/scripts/<chapter>.evt` (commands in TOOLCHAIN.md). Name scripts `<area>_<thing>`.
2. Attach it to the map: an NPC's script, a sign, a trigger (stepped on) or the map's init (it runs before the fade-in; an init can `fadein` itself and play a scene, see `p_prologue` and `go_init`). `warp` ends the script, so a scene that continues on another map goes in that map's init.
3. Flags are created on first use. The build warns about a flag that's tested but never set. List a chapter's flags in the header comment of its .evt.
4. Write for the box: about 3 short lines. Use `Name: ` to give a box a speaker header, and break pages with `\p`. The build rejects stranded fragments.
5. Puzzle state that changes tiles (`copytile`) must be re-applied by the map's init script when the player comes back.
6. Stage it: whoever speaks should be on screen. `cast osk pell` puts members beside Mira in one line; `party osk 10 9 20 up` + `move 10 up3` walks a member in; `emote`,
   `pose`, `pan`, `fadewhite`/`whitein` and `boxtop on` (when the speakers stand low on the screen) do the rest
   (TOOLCHAIN.md). Hide spawned party actors before the scene ends. Look at it with tools/emu/stage_test.py.

## A portrait
1. Paint the face as a 48x48 PNG: opaque (draw the background and frame in the picture; the window navy is
   `#203058`), at most 15 colours, the face turned right toward the text, light from the upper left
   (milestones/style-r1/STYLE_GUIDE.md). Save it as `assets/portraits/<key>.png`; an expression is
   `<key>_<expr>.png`.
2. Add `<key>: Speaker Name, Other Name` to `assets/portraits/faces.txt`. The names must match the dialogue's
   `Name:` headers exactly.
3. Build. portraits.py packs bank `$F7` and fails on a wrong size, a transparent pixel or more than 15 colours;
   scriptc then gives every page of that speaker the face byte and wraps it narrower.
4. Check it in the game: `FACE_SHOTS_MAX=2 python3 tools/emu/face_shots.py play_ch2.py` saves a 2x shot of every
   face that appears (build/face_shots/).

How Osk's face was made (the method for the rest of the cast): build the view from anatomy, then clean pixels by
hand. `tools/art/wolfhead.py` is a landmark armature measured from a real grey wolf (muzzle a little under half the
head length, short wide-set ears, oblique eyes at the stop, a neck as wide as the cheeks). `osk_construct.py OUTDIR`
turns it to candidate views (yaw/pitch/roll), paints flat planes between the landmarks at 8x, and writes a
construction sheet, the hi-res painting and a 48x48 reduction as a character map. The shipped face is the
hand-edited map in `osk_portrait.py` (candidate H, yaw 33); run that file to rewrite `assets/portraits/osk.png`.
The rest of the cast uses the same method: `humanhead.py` (landmarks from adult head proportions, per-person
`Face` knobs: jaw, chin, nose, face length, width) and `cast_construct.py` (`CAST`: palette, face knobs, hair or
headwear style, body, view; `EDITS`: per-face hand edits in `EDIT_CHARS`). Running it rewrites every human
`assets/portraits/<key>.png`; Elder Maro is Osk's map with `osk_portrait.MARO` colours and `MARO_EDITS`; Elders Senn and Ash likewise
(`SENN`/`SENN_EDITS`, `ASH`/`ASH_EDITS`). Generic speakers get a face too when they speak a lot (`tidewife`).
**Hand finishing (Dec 14).** Tuning the generator plateaued at 6/10 with blind readers; hand-finished faces read
7. `tools/art/hand_faces.py` holds a full 48x48 map per finished face (EDIT_CHARS), which `cast_construct.main`
writes in place of the generated face. Expression variants take the generated expression and keep the hand pixels
wherever that expression left the generated face unchanged, so brows, eyes and mouths still move. To finish a face:
run `cast_construct.py OUTDIR`, copy `OUTDIR/<key>.txt` into `MAPS`, then redraw hair silhouette and clusters by
hand (light upper-left: `c` lit clusters, `b` mid, `a` partings and the shadow edge, `k` on the bottom/right
silhouette). Finished: mira, pell, tamsin, orla, solenne, sallow, corvane, hob, ilse, ambry, wick, teo, rhee, wren, ama, tobiah, vash, durrow, brannock, hannah,
fenwick, orme, tidewife (every human speaker). Eyes on finished faces are three rows: a `k` lid, white-iris-white
(`WDW`, `WyW`...) and a lower row with the pupil. Wick follows Interlude B ("broad and grey-bearded"); Tamsin's
coat is the darker naval navy of docs/ART_STYLE.md section 2, so she separates from Mira's sea blue.
r9: every finished face has its own eye style and mouth (applied once to the maps: almond, round, level,
hooded, narrow, old, spectacles); the portrait backdrop is slate `#424c66` (`NAVY` in cast_construct, the wolves'
palettes too), not the box navy, so navy coats stand off it; `rims()` lifts the shoulder line under the outline one
cloth tone, the back edge of the face one skin tone, and shades the underside of the jaw.
r10: look-alike pairs split by structure and colour: per-face interior noses (straight, snub, broken, long, hook,
button), brow weight, jutting chin (Brannock), freckles and chestnut hair (Hannah), hollow cheek (Tobiah), darker
pepper hair (Wick); Ash has a torn ear, a scar through the eye and an oxblood coat (osk_portrait ASH/ASH_EDITS).
Pushing the nose past the far cheek silhouette at this yaw reads as a growth, not a nose: keep noses interior.
r11: Maro and Ash are no longer recolours of Osk's map: `osk_construct.py` CANDIDATES 'MARO' and 'ASH' pass
`head=` knobs to `wolfhead.shape` (muzzle length/width/depth, skull width, ear height/spread), and the reductions
live in `osk_portrait.py` MARO_MAP / ASH_MAP. Heroes (mira, pell, tamsin, orla, corvane) get larger hand eyes per
expression from `hand_faces.BIG_EYES` / `EYE_SHAPES` (`stamp_eyes`, applied to the neutral face and to every
expression variant) plus a lit cheekbone plane. A diagonal line of shadow pixels reads as a scar: use clusters.
r12: BIG_EYES also covers rhee, sallow, ilse, brannock, hannah, tidewife; grins have a tooth split and an upper-lip
shadow (a solid white bar reads as a sticker); Ilse's wimple is one clean white band each side; the Tidewife's veil
has a lit front rim; Sallow's hood ramp is wider.
r13 (per-face repaint): `tools/art/repaint.py` paints one face from scratch in screen-space polygons at 8x (own skull,
planes, hair masses), reduces it with the shared `reduce()`/`outline()`, then stamps its own feature set per
expression (`MIRA_EXPR`, `TAMSIN_EXPR`: eyes, brows, mouth; the region is cleared first). Body and extras still come
from the CAST spec (it monkeypatches `head`/`stamp_features`/`backhair` around `build_face`). Run
`python3 tools/art/repaint.py KEY /tmp/rp`, hand-finish the `.txt`, paste it into `hand_faces.MAPS`, and add KEY to
`repaint.DONE`: `cast_construct.main` then takes expressions from `repaint.express` instead of merging generated
ones, and the face leaves BIG_EYES. Done: mira, pell, tamsin, corvane, orla, hob, solenne, sallow, rhee, ilse, tidewife, hannah, brannock, fenwick (each won its A/B, medians 6-7 vs 4-5).
`repaint.OVERRIDES` drops CAST extras a repaint replaces (Hannah's shawl).
Also done: teo, wren, ama, vash, wick, and on a second pass with heads scaled up about 15% (`Scaled` 1.15-1.17;
the losing first tries were small heads on long necks) ambry 3-0, durrow 2-1, orme 3-0. Painted but not shipped:
tobiah (lost three times, the old face's clean crown and crisp white beard keep winning); his painter stays in
`PAINTERS`. Expressions are checked with a blind ID sheet (each row: neutral, then the four shuffled; readers name
them): 86/96 at first, 96/96 after Osk's angry got a dark snarl with fangs (white teeth vanish on a cream muzzle),
Tamsin's happy got a toothed grin and closed-arc eyes, and Tamsin/Sallow's sad got a 3-row frown. A 1-pixel mouth
change does not carry an emotion at 1x.

**Lit skulls (`tools/art/skull.py`, r15).** The humanhead landmarks (Face knobs) place a solid of ellipsoids
(braincase, upper face, maxilla, lower face, jaw line, masseters, cheekbones, brow ridge, chin, ears, neck; nose
as a separate detail pass so the blur does not erase it), unioned softly in depth (log-sum-exp), with eye
sockets and sunken cheeks pressed in. Normals come from the depth slope; Lambert light from the upper left plus a
cavity term, averaged per 48-px pixel and quantised to the skin ramp, then lone pixels join their neighbours.
`lit_head(p, face, **view)` paints it under a tag (clip with `limit`), `project` gives landmark screen positions
for features, `fit` makes a view that lands the skull's eyes on painted eyes, `relight`/`relight_map` re-shade
an existing head. Results (3-reader blind A/B): Sallow's skull repaint (`repaint.sallow3d`, a hood shadow over
the forehead, a hand hooked nose, 3 tones on the face with S0 only in the nose) won 2-1 after two 0-3 losses
(the first tries were blotchy, broad-jawed and lit too hard). Relighting the shipped Rhee, Fenwick, Brannock,
Orme, Tobiah, Vash and Solenne maps lost 21-0: a strong side light splits a 48-px face into a lit half and a
flat dark half ("half a mask"), and the skull's near ear pops out as a lump. At this size readers want even,
mostly frontal light with one shadow plane; use the skull for structure and placement, not as the final shading.
The follow-up pass (`repaint.skull_over`, r15b) does exactly that: a face's own painter runs, then its skin inside
the `face` tag is re-shaded from the skull fitted to its painted eyes (`SKULL_EYES`, `skull.fit`), lit by
`skull.FRONT` with levels mapped to S1, S2, S2, S3 (no S0 plane on the face), plus a hand nose (lit bridge stroke,
shaded underside, dark nostril). Won: Rhee 3-0, Fenwick 3-0, Orme 3-0, Solenne 3-0, Brannock 2-1 (shipped;
`PAINTERS` wraps their painters). Lost: Tobiah 0-3 (readers keep preferring the old map's beard and furrowed brow)
and Vash 1-2 (forehead creases and a heavy brow carry his anger); both keep their old faces. The same pass over every other human face at 6 or below
(Ama, Ambry, Corvane, Durrow, Hannah, Hob, Orla, Pell, Tamsin, Teo, Tidewife, Wick, Wren) won only the Tidewife
(3-0); the hand-cleaned maps beat it 3-0 or 2-1 everywhere else (readers: "hard split lighting, blotchy pale
patches"). Full-cast blind read after r15 (same strict prompt as r14): OVERALL 6 from all three readers, mean of
per-face medians 6.2 (r14: 5.85); readers still name one shared human template and flat value range. Costume pass (r16, `tools/art/costume.py`): accents drawn over the coat pixels of a finished map (`python3 tools/art/costume.py KEY` prints the edited map to paste into `MAPS`; run it once, the map is the source) and a wider coat ramp (C0 about 25% darker, C2 about 25% lighter, set in `CAST` pal). Won 3-0 each: Brannock red sash, Durrow gold piping and brass buttons, Wick gold piping, Vash gold commodore's sash, Fenwick's grey coat to plum (readers: the grey-blue coat sank into the slate background). Widening alone on Tamsin and Corvane read as no change (tie-break votes), so they were left as they were. Backdrop tint (r17, `cast_construct.BACKDROP`, and the MARO/SENN/ASH lists in osk_portrait.py): palette slot 1 per face, chosen to stand off the costume (warm behind navy/grey coats, complementary elsewhere); 24 of 27 won their blind A/B (navy coats had sunk into the shared slate). Osk, Brannock and Teo lost and keep the slate `NAVY`. A rim light (hair and coat one or two steps lighter inside an outline with backdrop beyond, top and back edges) lost or tied on nearly every face and was not shipped. Sallow (r17) is now a hand map (an oval, frontal-lit face, grey fringe, hollow cheeks, one-line mouth) that beat the skull face 3-0; its expressions stamp from `repaint.SALLOW_HAND`. Head redraws (r18) to break the one shared template: whole heads drawn as hand maps from polygons and hand-placed features (scratch scripts on a small canvas helper; the map in `MAPS` is the source), each with its own angle, skull and resting look. Won: Vash frontal and stern, chin up, boxed beard (3-0); Ama three-quarter in a soft draped cowl, looking up, eager (2-1); Tamsin frontal with a side-swept lock and high bun, wry half-smile, hair light #8e8ab0 to match the battle party (3-0). A near-profile Sallow lost 0-3 (the face vanished into the hood). Redrawn faces that have expressions stamp them from their own tables (`repaint.TAMSIN_HAND`, set after the skull-pass loop); blind ID 8/8 for Tamsin. A Solenne tipped down over low spectacles won its A/B 2-1 but scored 4 from all three full-cast readers (eyes unreadable behind the lenses), so it was reverted: an A/B win is not enough when the cast read drops. Round 2 (r19): Ambry frontal, smug, cap pushed back (3-0); Orme three-quarter, cap low, scar (3-0); Durrow frontal, weary, full beard (2-1); Wick laughing, eyes creased (3-0); Sallow with the hood back and a weary frown (3-0); Solenne looking up with clear eyes inside the lenses (3-0); Pell three-quarter, chin up, windswept hair (3-0). Lost: Fenwick peering over his spectacles (0-3), Hob turned near profile (0-3: protruding profile noses read as a lump at 48 px). Mira's frontal redraw won only 2-1 as a 'passport photo' and was not shipped (she reads 7 already and carries ~700 expression lines). Expression tables `SALLOW_HAND`, `SOLENNE_HAND`, `PELL_HAND` (Pell clears his grin first): blind ID 32/32 over Pell, Tamsin, Sallow and Solenne. Imogen Corvane (epilogue roof) got a portrait the same way (hand map, colours from her field palette 47, no expression set). Mira (r21, after an outside player called her portrait strange): the shipped face read as a woman in her late twenties to a fresh eye (long jaw, a brown band over mouth and chin that read as stubble, half-lidded eyes), so she was redrawn younger: a rounder face with a short lower face and small chin, big open eyes at the middle of the head, side-parted fringe, slim neck, her mother's lantern pin. Won 3-0 (one reader saw it with the sides swapped); expressions stamp from `repaint.MIRA_HAND`, blind ID 4/4. Check a lead's age read with readers who are told the character's age. A second pass (r21b, after the player's screenshot: they had called the old face ugly) shortened the lower face to a tapered, pointed chin, moved the mouth up to a soft 3-pixel line with a lit lower lip, and cleared the far-cheek shadow column and nose strokes (readers kept seeing them as bruises or dirt at 48 px). It won 3-0 over the first redraw. Lesson: on young faces keep skin shading to the fewest clusters. Teeth on light skin read as a grimace, so Tamsin's happy is a U curve, and a closed-eye sad reads as happy. `Scaled(p, k)` enlarges a head about
(25, 20) without retyping its points (repaints came out smaller than the generator's heads). A painter
with a hat, hood or spectacles paints them itself (`build` passes `spectacles=False`). Mouths read as open on every face
until r13 because `rims()` darkened the skin pixel above any ink as if it were the jaw line; it now skips ink with
skin under it. Even so, a `k` line with a lit lip row under it reads open: closed mouths are one line, no lip light. A repaint merges only if it beats the old face on a 3-reader
blind A/B median (Pell's first try lost 2-1: cheek dither and freckles read as dirt; the redo with a fringe, one cheekbone plane, a
straight far shadow and a curved 3-row grin won 3-0, 6 vs 4).
`cloth_folds` then adds coat creases to every face, hand-finished or not: two broad dark wedges (`FOLD_WEDGES`,
one ramp step down below y 36) instead of the old scattered `FOLDS` pixels, which readers called dither noise; `.txt` dumps are pre-fold. A hand map does not follow later
generator changes for that face (palette changes do apply).
Vary the skull, not just the hair: `Face` also takes `crown` (skull height), `cheek` (cheekbone width), `brow` (brow
ridge), `nose_w`, `jaw_drop` (the jaw angle's height) and `square` (0 tapered, 1 broad square jaw, negative pointed).
Readers called every face "one template" until the jaws differed. Uniforms are told apart by extras (`buttons2`,
`chevrons`, `aiguillette`, `high_collar`, `white_collar`) and coat colour. The wolves differ by
`osk_portrait.shift_rows` (Senn's muzzle 4 px shorter, Ash's 3 px longer) as well as edits and colour.
Each face has its own resting look: `CAST` keys `mood` (brows and eyes: neutral, happy, sad, angry, surprised)
and `mouth` (smile, grin, smirk, stern, sad, pursed, grimace, neutral, plus the expression shapes), drawn by
`stamp_features` from the `BROW_N`/`BROW_F` tables and `_eye_n`/`_eye_f`/`_mouth`. Faces in `EXPR_CAST` (the party)
also get `<key>_<expr>.png` for every name in `EXPRESSIONS`, for `Name[expr]:` headers. Osk's variants are hand
edits on his map (`osk_portrait.OSK_EXPR`: eyes, brows, mouth, and ears folded back for sad and angry).
Vary `view` yaw/pitch/roll per face so the set is not one template, but a roll squashes tall hats (keep the
bicorne untilted). The neck leans forward 1.5 px and `View.cx` is 25.5 so heads sit ahead of the shoulders;
centred heads looked pulled back. Sad needs the inner brow raised as well as the mouth, or readers call it neutral.
Eyes are a lid line, one white pixel and a 2x2 iris with a white catchlight over an ink pupil; without the
catchlight readers called every face sleepy. Hair gets strand lines (`p.line(..., clip='hair')`, width 0.8 or the
8x8 majority reduction drops them): lit locks in H2, partings in H0, following the skull.
Judge candidates with blind readers given only the image (no intent, no earlier feedback), at 5x and at game size;
ask for species, facing, build and anything odd. Ramp steps closer than about 40 in luma merge at 1x, so keep the
cheek a step darker than the muzzle or the face's direction gets lost.

## A tileset
1. Write `tools/art/ts_<name>.py` with a `build` function, using `tileset.Tileset`. Use up to 7 BG sub-palettes, one key-light direction, and the palette plan in the docstring.
   Use `add` for metatiles, `add_picture` for multi-cell art, `add_terrain` for auto-tiling, and `add_anim`/`cycle` for animation.
   To animate cells of a picture (on BG1, over the auto-tiled ground), draw the whole picture once per frame and call `anim_cells(ts, name, frames, period, cells)` after `add_picture` (ts_port.py: the launch's rope team, its lit lamp and pennant, the puddles). It gives those cells unique consecutive tiles and one tile animation; each 8x8 tile keeps its frame-0 palette. Pass frame 0 through `blank_cells(canvas, cells)` before `add_picture`, or the frame-0 tiles of those cells stay in the bank unused. The engine runs at most 4 tile animations and 8 colour cycles per tileset (field/anim.asm). `legalise(canvas)` (ts_port.py) is another majority-palette fixer for mixed 8x8 blocks.
2. Register it in `tools/art/build_tilesets.py` `TILESETS`. It gets a `TS_<NAME>` id and the next bank in `TS_BANKS` ($99-$9F, then $AC-$AF, $8A-$8F; abbey is the first in $AC, the Archive's three tilesets take $8A-$8C).
   A wall feature that lives in a face (window, arch, niche, plaque) is a `<name>2`/`<name>` pair placed on the face rows (`face()` in ch3.py); add both to the wall terrain's `JOINS`.
   Glass or another palette inside a stone face: draw it, then `pal_fix(canvas, pal)` (ts_abbey.py; `force_pal` in ts_veil.py) moves every 8x8 block that uses `pal` wholly into it. `one_pal(canvas, prefer)` (ts_veil.py) gives each mixed block its majority palette: run it after `outline()`/`drop_shadow()`, which add colours of their own.
   Veil's buildings: `building()` in ch4.py draws roofs (ridge, dormers, chimneys), an eave and two rows of `stone` that become the face; features go in with `face()`. Free-standing bookcases are `shelf2`/`shelf` cells (`shelves()`), not terrain.
   Terrains whose faces or features are placed by hand (stairs, ladders, a cave mouth) need a `JOINS` entry in `tools/mapc.py` so the cell above them is not given a face.
   If maps that use the tileset can be `dark`, set `ts.void` to the (up to 4) colours that only the out-of-map
   mass uses, and draw the mass only in them (no lighter speck): they turn black on dark maps so the lantern
   doesn't light the void (abbey/veil `MASS`, cave `CEIL`/`CEIL2`/`VOID`). Any other art using them goes black there too.
3. Every 8x8 tile must use a single sub-palette, and the tile pool (1024 BG tiles, shared with nothing else in the field) is the budget.
4. Painted rooms (ts_archive.py, ts_fort.py): paint a whole room at pixel level from a spec (floor shape and texture,
   `zones` of other floors, `inlays`, 3/4-view wall faces `fh` px tall with a rim and mass above, `features` such as
   doors, slits, cells, banners and portraits placed on a face's bottom 32 px, `mirror`), then cut it into cells: a cell
   that is plain floor or mass becomes a shared metatile (`f`/`g`/`m` in the room layout JSON), the rest are unique
   (`<room>_<x>_<y>`). `ROOM_SETS` groups one to three rooms per tileset (a tileset per map is free streaming).
   ts_fort.py adds `doors` (cells with the DOOR attribute) and `alts`: alternate paintings of some cells (an open
   cell door, the raised portcullis) named `<room>_<alt>_<x>_<y>`; a map puts them on hidden cells and a script
   `copytile`s them in. Hidden cells must be where the camera never looks: the camera top is `actor_y - 104`, so
   rows 0-1 show whenever the player stands above row 9 (fort_cells_1 keeps its sources at the top right).
   Preview: `python3 tools/art/ts_fort.py [rooms]` writes build/room_<room>.png.
   Fort furniture is painted into the room too (`dress`: `(x, y, piece)` with pieces from tools/art/fort_dress.py:
   tables, chairs in four facings and knocked over, bunks with stories, desks, stove, cot, cannon, racks, rugs,
   straw...). `_dress` pastes rugs (`flat`) first, then one union of every piece's shadow (two steps dark next to
   it, one further out: overlaps never stack), then the pieces lowest first; it blocks each piece's `block` rect
   (default: the lower 55 %) and folds each 8x8 tile's piece pixels to one palette, so a tile mixes at most the
   floor and one palette (unify then builds palette 7 per tileset, which is why dressed rooms have a tileset each).
   `glow` inlays lighten the floor round a fire. Big wall features: `portrait_*` (32 px), `starchart_big/_wide`,
   `fireplace_big` (48 px). Keep script objects (signs, chests, NPC spots, triggers) on free or matching cells.
   Roofs: `ts_fort.gable_roof(w, h, 'slate'|'thatch', ridge=px or fraction, chimneys, ox)` is a decal laid over a
   building's mass (short lit north slope, ridge, coursed south slope, barge boards, eave over the face); it is
   x-periodic at 16 px of absolute x (`ox` = the decal's x), so give every roof in a room the same top phase and
   ridge in px and they share tiles. `ts_tower.cone_roof` thatches a round house. Wall kind `hull` (`hull_strip`)
   is a ship's side from inside (frames, strakes); feature `porthole`; spec `rim='wood'` swaps the granite kerb for
   planking. `quay_kerb(w, gap)` is a quay edge with steps down. More fort_dress pieces: `handcart`, `dummy`,
   `sandbags`, `bollard`, `rope_coil`, `net_heap`, `nest`.
   Outdoor props that repeat (cheap: one set of tiles however many times a map places them) go in
   `add_props`; the Varrin shore's (`SHORE_PROPS`: fishrack, netpoles, boat_up, reefhead, pots, baskets) are made
   only for sets whose PROP_SETS / ts_tower.PROPS name them (also `boulder`, `boulder2`). Maps place them on plain
   floor cells only (ch6.py `place_props` skips and reports any other cell). `style='ember'|'rime'` gives the Skerry/Rime shafts their own masonry. `ts_fort.NIGHT_FNS[name]` bakes a set's own night colour function (as NIGHT_SETS does with grey_night_colour). Floor kind `worn` (ts_fort) is a quiet, flattened cobble for the middle of roads and yards. `ts_tower.tower_shaft(cx, cy, rx, ry, fh, top, bands, windows)` paints a round tower rising off a map's top edge (y-periodic at 16 px, so the shaft shares tiles). `ts_tower.spire_roof` is a turret's
   conical slate roof. Edge pieces may have cell variants `<piece>@1..`: mapc's pick_piece uses them for terrain
   cases, mapkit.slope_run for slope pieces.
   Outdoor keys (Gale Rock): `mass='sea'` (storm sea, surf foam painted near any rock or wall), `void_mass` (the
   texture of the map's shared `void` metatile; a cell becomes `m` only if it matches it, so roofs over a sea map
   stay painted), `face_in` (faces only inside these shapes: a building on an islet; the coast gets none),
   `coast` (rim = rock lip and spray instead of a granite kerb), `drop=(px, kind)` (the outer face falling away
   below a floor edge: 'rock' cliff or a wall strip, darkening to the sea: a ledge over the sea).
   Chapter 6's towers and Hask reuse the kit through tools/art/ts_tower.py: `DRESS[...]` swaps the six palettes
   (one dressing per tower people), and it adds floors (`sand`, `basalt`), hazard decals (lava with wavy banks,
   steam, wind streaks: periodic so they cost few tiles), props (valve, lever, vane, dais, name steps, telescope)
   and `alts` with a mode (`walk`: blocks inside come off; `solid`: the cells block).
   Chapter 8's Deep Clock is tools/art/ts_clock.py on the same kit, with its own look (art fix r1, Dec 14):
   dressings `brass` (escapement, gears), `conduit` (pendulum, Hall, wells) and `ember` (crown, heart), each six
   palettes that get darker and less saturated the deeper the room (`DRESS`); palette cycles (`CYCLES`, installed
   over `Tileset.cycle` in build_clock): the conduit pipe pulse, turning gear teeth, plinth and lamp flames. A
   `_post` pass (the `paint_room` wrapper) repaints the floor after the kit: 32x32 riveted plates (`plate_floor`,
   spec `wear`), tread strips (`treads`), a carpet runner (`runner`), cast shadows (`cast`) and the 128-px periodic
   machinery seen down the pit (mass `pit_deep`, only where the cell is OUT). Walls `machine`, `pipes`, `works`;
   features gearwall/conduit/alcove/dialwall. Decals: gear discs with depth (rim, spokes, bridge, cycling teeth),
   winders, pawls, levers, 14 keeper statues (`STATUE_KINDS`: orla, edda, gale, tobiah, varrin, liss, veil, mire,
   ilse, hob, k1-k4; 28x58, big ones 40x84), the dark well (Mira's), the dial, the lift, the chair, the face.
   Art fix r2: the Hall's wall is `niche` (ashlar with lit niches, flames cycle), the escapement and Hall show
   the `pit_deep` machinery in the void above their walls, the crown uses `ember_low` (`_desat(ember, 0.4)`),
   and `keep_cycles` (end of `_post`) pulls every 8x8 tile holding cycled slots into that palette, so
   Tileset.unify can't move it to palette 7 (where the gear teeth never turned).
   `_grey_plates` pulls the ground palette's plate/seam/shadow/wear slots of `brass`, `ember` and `ember_low`
   45% toward grey so floors stay under the 0.35 ground saturation budget; brass and glow slots keep their colour.
   Art fix r3: the great floor wheels' teeth (`gear_disc`) take the TEETH cycle, so the wheels turn; an iron
   girder (`beam_decal`) carries the top pendulum's bracket; the wells' wall is `shaft` (the Hall's ashlar with
   leaded lancets of pale glass, `niche_strip(glass=True)`); `cast` shadows of strength >= 0.4 are solid on
   plain-floor tiles and stay dithered only on tiles a statue shares (solid there, Tileset.unify's palette 7
   is outvoted by the shadow's colours and the stone turns gold). bdscenes_ch8 `clock` floor uses `GREY_PLATE`.
   Hall/wells dressing (play r2): statue kinds follow the plaques in ch8.evt (`maren`, `pip`, `sisters` back to
   back, `bran` with the baby; Edda `lamp2`, the Varrin keeper's `neck` lamp); `relic_decal` draws one 16x16
   relic per plinth (`RELICS_TOP`/`RELICS_BOT`, post_decals, blocking one cell) in the floor palette only, except
   Liss's mitten and Maren's buoy, which fill a whole 16x16 cloth-palette block so no tile mixes palettes.
   `well_decal(kind=)` is 48 px: `flood` (Osk), `rings` (Pell), `grate` (Tamsin), dark (Mira); `puddle_decal`,
   and `well_prop` (`rope_lamp`, `notice`, `hook`, `plaque`: Pell's engraved key plate; art r5 dropped the
   chalk digits, they read as debug text) dress the four arms.
   Art r4: `gear_disc` has 21 teeth (84 even cycle stripes). Art r6: its spokes are four sets of six, 15
   degrees apart, set k in TEETH slot k on a dark (M_INK) web, so each cycle step one set is bright and one
   mid and the spokes turn (the r4 band across each spoke strobed dark). `brass` TEETH slot 14 is near ink.
   Art r6 also: kept lamps' `pools` (88x44, two steps of LIGHT, drawn in `_post` on the finished plates);
   floor dressing `grate_decal` (teal conduit light between bars), `hatch_decal`, `sweep_decal` (the groove
   under each bob's shadow path), all floor palette only. clockfx_art: the bob is lit as metal (hard bands, a
   reflected lower edge, white streak) and the rod is 2 px of gold + a brown side.
   Art r6 P2: `niche_strip` (the Hall, not the wells' glass) has a riveted bronze band under the cap and over
   the plinth course and a toothed bronze wheel between each two niches; `statue_decal` plinths are bronze-bound
   with a bronze name plate; each relic sits on a `relic_slab` (iron, brass rim); `spindle_decal` (the
   Regulator at rest in the shaft) is a 64x80 flyball governor.
   Art r7: `brass` TEETH slots are bright, dark, ink, dim trail (anim.asm rotates right, so the trail follows the
   bright set), the TEETH cycle steps every 7 frames; `crown_pit_decal` (a crown wheel turning in a floor pit,
   machine palette, blocks its cells) twice in the escapement; `bands` (spec key, `_post`): slanted bands of
   LIGHT across the plates. m7_clock.py `wall()`/`compose()`: the works' wall round the Warden's face.
   Art r7 P2: the heart's `face_decal` inner field is a sunburst band, a gold track, a 60-tick minute track and a
   warm dithered halo round the chair (was even 6 px rings: "a vinyl record"), heavier hands with a dark spine;
   the six o'clock lamp stand sits 16 px right so the VI shows. Cast shadows on tiles a statue shares are solid
   `ST[0]` (the stone's own darkest, no checker). `gear_disc` has an iron axle housing bolted over the hub.
   Art r8 (each fix blind A/B'd against the review build by three readers; only clear winners kept):
   keepers redrawn by `keeper_figure` (`POSES`: elbow/hand per arm in units from the shoulder, what each holds,
   matching the plinth relics; each form gets its own 4-step ramp across its row runs, a face, a teal rim
   `VERD` = conduit stone slot 15, verdigris at the hem and under the bronze; `LEAN` shear dropped). The
   "checker-dithered statues" of r6-r8 were the cast shadow's DK applied to the stone standing in it: `_post`
   now darkens only floor-palette pixels. `pit_lift` (spec key): the Hall's far works a step brighter (wells too, art r11). `pit_stagger`: shift each 128 px band of the pit and mirror every other (wells only).
   Heart: `lampstand_decal` 20x48 at `STAND_FEET` (twelve under the XII, three right, six right of the VI,
   nine under the minute hand), numerals in `GLYPH9` (2 px strokes, 9 px tall), a faint guilloche in the
   inner field. Crown: `radial` (spec key) inlay rings and spokes plus the hanging crown ring's shadow.
   `heart` backdrop: the arms' housing (brass collar open onto the works, a ribbed shoulder ring, two
   pistons, three chains). m7_clock: wall 7 tiles above the face (MU 7, MH 23; no black band), odd panel
   rows staggered, a gear pair over the face. Art r9: m7_clock MU 10 / MH 26, and Mode 7 battles keep lines
   0-39 in Mode 7 while no top message is up (`m7_top`, set by bt_draw MsgShow/MsgHide; `M7ModeFull`), so the
   face phase has no black band. Heart: stands on the XII/III/VI/IX axes (`STAND_FEET`, `STAND_CELLS`), the
   minute hand at X (ten to twelve), alternate states `lit_iii`, `lit_vi`, `lit_ix`, `lit4` (twelve) and `turned` (minute hand at XII, art r11) with lit
   heads and warm pools (`stand_pool`: the face's own pixels lifted in palette 6) for the ending
   (ending.evt e8_after calls tw_clock_heart_lit_iii/_vi/_ix/lit4, e8_chair tw_clock_heart_turned); the heart map has 64 spare cells for alternate
   states, so only the lamp heads' and pools' cells are listed. Hall: `contact` (spec key) ellipse shadows at
   the plinths' feet replace the `cast` rectangles. Escapement: `escape_pit_decal` (escape wheel with hooked
   teeth on TEETH, the anchor and its pallets) in the west pit; oil stains are ragged and rarer (clock_esc
   was at 1025/1024 tiles with more). Pendulum: `beat_plate_decal` (a fan of brass graduations over the swing,
   +-42 degrees, floor palette) behind each ledge's groove. Tried and dropped (lost the A/B): a graded 4-step wheel band,
   tread lanes and deep brass-capped crown pits in the escapement, a 4 px pendulum rod.
   Art r4 P2: `plate_floor` adds plate variants (tread lozenges, brass inlay band, oil stain, crack) on one
   plate in five and fewer dark plates (r5 dropped the brass inlay: an orphan gold dash); `_post` darkens 3 px of floor along each wall's foot; the shaft uses
   dressing `conduit_q` (pipe light a step lower); the Hall's back row are `big` statues; the crown has a
   `medallion_decal`; bdscenes_ch8 `clock_well` is the `clock_solo` backdrop (art r6: the wells room from
   inside, a great brass dial rim round teal water behind the fight line, a curved stone wall bound with brass
   bands and teal conduits, gears in the dark above), and `clock`'s wall band uses `PANEL_G` (greyed).
   Wall features `governor` (flyball governor) and `gauge` (pressure gauge) break the escapement's works
   wall (now a 384 px train); the heart's face decal carries all twelve numerals (`HOURS`, `_roman`).
   Each room writes `<room>:top` (its first floor row) to clock_rooms.json, which ch8.py uses to place alts. One
   room per tileset (seven sets). Its own `paint_alts` mode `set`: a state replaces the decals at the same place, and every state lists the
   same cells, so a script can go from any state to any other (`tw_<room>_<alt>`, written by tools/maps/ch8.py).
   Preview: `python3 tools/art/ts_clock.py [rooms]` writes build/room_<room>.png.
   **Outdoor kit** (ts_tower, Hask and the Skerry isle): `wall_zones=[(shape, kind)]` paints the faces inside a
   shape with another wall kind (the room is painted once per kind and composited by the `paint_room` wrapper
   that build_tower installs); wall kinds `columns` (basalt crags), `stilts` (plank fronts over stilts), `reef`
   (coral bank); masses `hexbasalt`, `thatch`, `coralhead`; floor `coral` (the kit's `void_mass` makes full cells of
   the room's own mass the 'void' metatile; other full mass cells, a roof, stay painted); `smooth_outline(pts, seed)` turns cell points into a wobbly Catmull-Rom coast for a
   `('poly', ...)` floor; `vent_decal` is a steam vent. Tower furniture (Dec 14): floor `basaltflags` (big voronoi
   flags on 4 jittered fixed points: random points cluster into spikes), dress Pieces `fire_coral`, `slag_heap`,
   `pipe_run(pts)` -> (x0, y0, Piece), and `great_lamp(kind)` / `lamp_decal(kind)` = the lamp itself, 64x76 px
   (Fresnel lens in a brass cage on a pedestal; kind 'coral' Skerry, 'clear' Gale, 'reed'/'mire' Mire); place it
   as dress `(C(cx)-32, C(cy+0.6)-76, great_lamp(...))` with a glow inlay under it. `lava_decal` has a broken
   crust bank and cooled floes; `names_decal` draws real treads (nosing, riser, cheek stones). Organic edges and zones cost tiles fast: Skerry isle
   964, Hask 1011 of 1024 (noise zones, curved boardwalks and inlays were what had to go). tools/maps/ch6.py
   `room_map()` puts each alternate's cells in hidden rows and writes `tw_<room>_<alt>` scripts
   (build/scripts/gen_ch6.evt) that copy them in; the floor's init calls them to re-apply puzzle state.
   Toggles (puzzle redesign, Dec 15): `room_map(pad=PAD[room], undo=(alts...))` adds void rows on top (map y =
   room y + pad) and, per alternate in `undo`, `tw_<room>_<alt>_undo` copying the base cells back. An `alts` entry's
   mode is `'walk'` (blocks in its cells come off), `'solid'` (its cells blocked) or `'same'` (look only). Each
   toggled floor has one `<x>_draw` script (k6_f2_draw, k6_f3_draw, q6_f1_draw) that redraws every state from the
   flags; the init and every wheel/lever call it. The puzzles' logic is modelled in tools/data/tower_puzzles.py
   (tests/test_tower_puzzles.py: solvable, no dead ends): change both together.
   The Rime Light has its own layer too, tools/art/ts_tower_rime.py (`rime` dressing; json build/gfx/rime_rooms.json;
   maps in tools/maps/ch6.py `rime()`/`shelf()`). A room may list `ice` cells: `lay_ice` lays the 64-px `ice_sheet`
   over their plain-floor pixels; cells that come out as pure sheet share 16 metatiles (layout letters `A`-`P`,
   `<room>_ice_<letter>`), edge cells stay `<room>_x_y`; every ice cell gets attribute `ICE` (sliding, unless the room
   sets `slick=False`). `glass` cells (the mirror floor) are painted by `glass_cell` in the cloth palette: the runner
   reflected under the ice.
   Tower identities (towers r1, Dec 14): wall kinds are dispatched through `ts_tower.WALLS` (`_wall_strip_z`); a
   tower file adds its own kind there and installs the dispatcher in its build function (and preview):
   `columns` (basalt columns: Skerry isle and tower rooms), `glass` (ts_tower_lantern: night panes in brass
   mullions over a marble plinth), `reedbound` (ts_tower_mire: lashed reed bundles over a drowned stone foot),
   `icewall` (ts_tower_rime: snow cap, icicles, glazed ashlar, rime feathers), `seapane` (ts_tower_gate: ashlar piers
   with verdigris-barred sea-glass panes, Ch7 stair/causeway/sluice) and `tiderock` (ts_tower_gate: wet rock ledges
   lit from above, a pale old tide line, weed; gull_4). Gate rooms take Mire `drowned=[...]` too. Gate wall feature `clock_gate`
   (48 px arch, wall palette); Meridian pieces `wheel`, hatch (`grating`), `fire` (campfire, palette 5), `bedroll` (palette 6). A wall strip may use only the
   wall palette (2): a rope or glass colour from another palette splits the 8x8 tiles. Floors `emberflags`
   (basalt with ember joints: zone it round lava), `rimeflags` and `glaze` (Rime), feature `ember_window`
   (a forge-lit arched window), Mire `drowned=[(x, y)]` (a drowned column, ground palette only). Smooth
   ellipse zones cost ~40-90 tiles; noise-edged zones cost 3-4x that (skerry_mid hit 1005 of 1024).
   The Mire Light has its own layer, tools/art/ts_tower_mire.py (`mire` dressing; json build/gfx/mire_rooms.json;
   maps tools/maps/ch6_mire.py with its own `room_map()`): floor kind `bog` is the room's plain floor (open water
   costs no tiles), `land` shapes become `peat` zones and, with `boards`, the only walkable part (paint_mire
   wraps ts_fort.paint_room and ANDs walk with them); `boards` are polylines painted with planks across the walk
   (4-px planks in a 16-px tone cycle, so straight runs dedupe: keep runs straight, bends short); `risen` groups
   are sunken boards (a dithered ghost in the base room, painted up in the alternate, `tw_<room>_<g>`); `posts`
   are marker posts (solid; ch6_mire adds a sign and an `if` lantern NPC). Tile budget: rounded-rectangle rooms
   cost about half the wall tiles of ellipses (mire_1: 292 vs 581), and diagonal board runs are the main cost.
   The Seabed Gate (Ch7) re-dresses that kit: tools/art/ts_tower_gate.py (`gate`/`gate_cave` dressing, json
   build/gfx/gate_rooms.json, maps tools/maps/ch7.py). Its islands are `clockstone` (swapped in for `peat`) with a
   verdigris clock-face ring on each big ellipse (`clock=False` for gull_4's wet rock); `sluice` groups are two-way
   (`<g>1` risen, `<g>0` sunk; no ghost of the sunk slabs: that cost 250 tiles) and ch7.py writes one
   `tw_<room>_sync` that copies each group's state from its flag; `levers` and `hull` are decals. Budget: a
   36x32 room with five islands came to 1,348 tiles; four smaller islands with no scum or wall slits fit under 1,024.

   Interior floors (ts_interior): `board_field` paints a 64x32 board field cut into cells `fw<x%4><y%2>`
   (dark boards `fd..`, top-row shade `fws..`/`fds..`, window light `fwl..`) with every floor prop as a combo
   `fw..+<prop>`. mapkit.floor_field (called by Map.write) swaps plain `floor`/`floor_sh`/`floor_lit`/
   `floord` cells and props on boards for them, so map code keeps writing `floor`. Dither: STYLE_GUIDE
   allows only a one-step checker band; use `artkit.cheq` where older code used `bayer`.

## A painted town (tools/art/vc_kit.py; Veil city, Dec 14)
For a town that must not look tiled, paint it whole and let the cutter find the tiles:
- `vc_kit.Scene` holds three RGB layers the size of the map: `base` (ground, BG lower), `mid` (props,
  windows, chimneys, prop shadows: BG upper without priority) and `over` (canopies, awnings, lamp heads:
  BG upper with priority), plus cell attributes. `to_tileset` packs the colours into 7 palettes
  (`pack_palettes`, greedy + refinement; flame colours pinned to palette 7 for the lamp cycle), cuts 16x16
  cells, dedupes them and returns the grid; `add_anim` frames get their own tiles.
- Tile budget rules that made it fit (1024 tiles, 512 metatiles a map): textures periodic in world
  coordinates (16 or 32 px) so plain ground dedupes; props, windows and doors on `mid`, snapped to the 8 px
  grid (windows to y = 6 mod 16), so every instance shares tiles whatever is under it; building shadows
  darken only the ground (`apply_shadow` skips solid pixels); prop shadows are a flat checker on `mid`.
- Too big for one tileset: paint the whole town once (`painted()` caches it) and cut windows
  (`ts_veil_city.WINDOWS`, `vc_kit.sub_scene`) into separate maps with their own tilesets, joined by warps.
- Plan in `veil_layout.py` (districts, buildings with `roof`/`face`/`building`, props, animations); map
  code `ch4.city()` reads `build/gfx/<map>_city.json`. Previews: `build/room_<map>_snes.png` (what the PPU
  shows), `python3 tools/art/ts_veil_city.py` writes `build/room_veil_city.png` and `_dbg.png`.
- Second user: Port Gallow (Dec 15). `tools/art/ts_gallow_town.py` subclasses the Veil scene with granite
  ramps (`gran`, `lime`, `tar`, `hmud`), its own textures (cobble street, sett square, wrapped random
  ashlar quay flags, earth yards) and wall faces (`lime` with a tar plinth, `brick`, `tar` boards, `ashlar`
  with quoins); `quantize` snaps every pixel to the allowed ramps and merges rare colours to 48 so the 7
  palettes hold the town (grass pinned to palette 6, flames to 7). Plan in `tools/art/gallow_layout.py`
  (anchors in its docstring); map code `ch2.gallow_town()`. About 1006 tiles: little to spare. Prop shadows
  are one flat colour per ground kind (not shade of the pixel under them), so a repeated prop costs nothing.
  The harbour below the wall is its own scene (`tools/art/ts_gallow_harbour.py`, 48x16, ~850 tiles): a Gallow
  scene resized, rows 0-3 the wall face from below, the rest the harbour floor; the launch's three tile
  animations go in with `add_anim` and lose their priority bit after `to_tileset` (it sits under the actors).
- Painted rooms from kit plans (Gallow's rooms, `tools/art/ts_gallow_rooms.py`, Dec 15): the plan is an
  ordinary kit-built interior (`ch2.gallow_room_maps`, interior_port names, never written as is); the painter
  paints walls, floors, light and rugs per room style, stamps the kit's furniture canvases on the upper
  layer, takes attributes from the kit metatiles of the same names, and writes `<room>_rooms.json` (grid +
  tileset; two tilesets, `SETS`). `ch2.gallow_interiors` lays the grid over the plan's people and warps.
- Several small maps on one tileset (the Halvard, ts_halvard.py, Dec 15): paint each map's plan into one
  tall scene (maps stacked, a void row between) so they share cells and palettes, then slice the grid back
  per map (`build/gfx/<map>_halvard.json`, read by `ch2.halvard()`). Plans live in `halvard_plan.py`
  (cell names: deck/sand/bilge/gap/shaft/boom/ladder/hatch/props/'hull'); faces, rims, sand drifts and
  pools are worked out from the plan; attributes and prop pictures come from the old `ts_wreck` tileset
  of the same names. Register extra ramps with `vc_kit.add_ramps`; pick colours that stay distinct at
  5 bits per channel (see GOTCHAS).

Brindle (tools/art/ts_brindle.py, Dec 15) reuses the kit for a rural village: `Brindle(Veil)` adds ramps
(sand, thatch, tar, leaf, silt, sky, thrift) to `vc_kit.RGB` at import, `woods()` (canopy masses + edge clumps),
`headland()` (rock face in two block courses), `seg_mask` lanes, `cottage()` (deep roof over a low face),
`chapel()`, `inn()`, `lighthouse()`, and the bay (`sea_front`, `jetty`, `seabed`). `WINDOWS` cuts it into
`brindle` and `brindle_bay`; `python3 tools/art/ts_brindle.py` writes `build/room_brindle_city.png` and `_dbg.png`.

## Organic shapes (don't let anything follow the 16-px grid)
The grid is storage, not a drawing constraint (graphics review round 2). Four tools, cheapest first:
1. **45-degree auto-tiling.** `mapc.auto_cases` turns a one-cell staircase of a terrain into a slanted boundary
   (`dh`/`dv`/`dout`/`dinner` pieces, from `artkit.soft_quadrants` or `tileset.terrain_quadrants`). Author shapes as
   runs of straight and one-cell-per-row steps (the Mawline's `runs` table in ch2.py) and they render as clean diagonals.
   Steps of two or more rows still render as rounded 16-px corners, so avoid them on long edges.
2. **Edge variants.** `soft_quadrants(..., variants=3)` adds `hedge@1`/`@2` (a bulge, a notch) etc.; mapc picks one per
   cell by position. A face metatile may also have `<face>@1`, `@2` variants (ts_seabed `isle_face`), picked per column.
   Each variant costs tiles: use `variants=1` on a tight tileset.
   **Slanted cliff faces:** a faced terrain with `<t>_dl1..3` metatiles (ts_seabed `isle_diag`: three pieces that
   repeat along a 45-degree wall, the straight face's texture sampled by column/depth, so cracks stay upright) gets them on staircases of two or
   more steps (`mapc.diagonal_faces`); `dl` = wall running down-left (open to the right), `dr` = its mirror (flips
   cost no tiles). `artkit.diag_faces(face32, top, ground)` makes the three pieces from any two-cell face (used for
   cave rock, where ground=None leaves the floor showing through an overlay). The auto-tiler treats `<t>_dl*`/`<t>_dr*`
   cells as the plateau itself, so the plateau beside a slanted wall stays interior (no rim staircase). For a long
   coast, zigzag down-left runs (faces show) with down-right runs (lip only) and short bays (ch2.py west isle).
   **2:1 and 1:2 cliff faces** (Flats): `ts_seabed.isle_slope` makes 7 pieces per angle (`isle_s2f0-6`,
   `isle_s1f0-6`, piece = offset from the row's edge; mirrored with `~h`), each pixel picked by its depth below a
   straight sloped lip, so the face is as tall as the straight one. A map authors the coast with `ch2.coast_rows`
   (runs `dl`/`dr`, `dl2`/`dr2`, `dl12`/`dr12`, `v`, `bay`) and places the pieces with `ch2.slope_faces(m, rows,
   mirror)`. The lip sits inside the row's edge (2.5 cells at 2:1, about 1 at 1:2), so: coast_rows pulls the coast
   back under the lip after a slanted run; slope_faces carries a run's face up onto the plateau (or drops a wider row
   above by one so its straight face meets the slant) and down onto the floor below its last row. Plateau over a
   piece becomes `isle_b` (apply_faces would hang a face on `isle`; it does not know the pieces). A run's face
   tapers up into the plateau only through rows at least as wide, so author 3 straight rows above each slanted run
   (else a shelf corner is drawn). Runs widening down-right (lip only) take `('dr12', n)` / `('dr2', n)` and
   `ch2.rim_slopes` puts the isle's slope_pieces rim cells (`isle_s1c/d`, `isle_s2a/b`) on them.
   **Props on a painted stamp:** an overlay prop can't sit on a picture cell (mapc would swap its ground for a
   neighbour's), so ts_seabed adds metatiles `<islet>_<cx>_<cy>+<prop>` (the cell's lower entries, the prop's
   upper ones: no tiles) for every all-turf islet cell; a map sets them (`~h` for a mirrored islet).
   **Placing stamps on the Flats:** `ch2.stamp(m, name, x, y, hf, vf)` lays a painted stamp (mirrored with `~h`,
   upside down with `~v`, both = `name~v~h`; ts_seabed makes the `~v` metatiles for the stamps listed there),
   skipping its plain-mud cells, and refuses (returns False) if a painted cell would land off mud;
   `stamp_near` tries nearby spots. Shape variants cost nothing: `ch2.SPLICE[stamp][variant] = (cols, rows)` re-lays the
   stamp's own cells (a column listed twice widens it, one left out narrows it; None keeps all), named
   `'stamp:variant'`. Cut through the middle where the outline runs straight. Don't splice stamps whose inside is the
   crack network (damp): the repeated columns show as a comb of parallel cracks.
   **Painted cliff ends:** `ts_seabed.hollow_caps` repaints a few cells of a slanted run pixel by pixel from the
   run's lip line (`CAP_LIP`, `CAP_TCOL`): a plateau mask (rounded or filleted), the face extruded below it with its
   height tapering (the face texture squeezed into the lower wall), the rim/ledge style redrawn on the new edges.
   Spec 'v' wobbles a straight terrain side (the strip below the corner). A mirrored wall reuses the caps with
   '~h' (ch2.hollow_caps does both walls; x -> 77 - x, y -> y + WEST_DY). Each spec lists the cells it was painted over; `ch2.hollow_caps` asserts them, so moving the ring fails the build
   until the spec is updated. Island cells use palette 2: ground in a tile that also holds cliff must be the
   stone-tinted mud (`imud`/`imud32`), and a tile left with only ground goes back to the palette-1 mud. Each new orientation of a stamp costs its cells in metatiles (a map holds 512),
   further copies in an orientation already used are free: ration orientations, don't give every stamp four.
   `patch_stamp(halo=tex, halo_w=px)` lays a fading ring of another ground round a patch (the salt pans' bleach).
   **Shallow and steep paths:** `mapkit.slope_run(m, x, y, n, sx, sy)` draws n periods of a 2:1 (sy=+-1) or 1:2
   (sy=2, sx=+-1) run of a 2-cell trail with its own edge cells (`ts_seabed.slope_pieces`: `trail_s2a-d`,
   `trail_s1a-d`); it takes and returns the 2x2 brush position `Map.runs` uses, so straight, 45-degree and slope
   runs chain. mapc counts `<t>_s1*`/`<t>_s2*` cells as the terrain itself.
   `t='causeway'` (seabed_shoals only: `causeway_s1/s2a-d`) draws the Shoals' road the same way.
   **Rivers:** `mapkit.river(m, t, left, right)` fills a terrain between two banks given as `bank_cols` polylines
   (straight runs and 1:2 drifts) and draws each drift with the terrain's `<t>_s1a-d` cells (slope_pieces with the
   terrain's depth, edge colours and rim; the Mawline uses `trench_s1*`), so banks never notch at 45 degrees.
   **Optional corner cases:** `mapc.auto_cases` also marks `s2out` (outer corner of a 2:1 stair), `s1out` (1:2) and
   `dhout_a`/`dhout_b` (a 45-degree run meeting a straight edge); a terrain that supplies those keys in its quadrant
   dict gets them, others draw `outer` as before. When it supplies one, the edge quadrants beside that corner become
   `<case>_h` / `<case>_v` (fallback hedge/vedge) and the neighbours' matching inner steps `dinner`.
   **Ground patterns:** a tileset may set `ts.patterns = {key: {'w', 'h', 'names', 'members'}}` (saved in its json);
   mapc then swaps every ground cell whose name is in `members`, including the ground it resolves under an overlay,
   for `names[(y % h) * w + x % w]`, so a big seamless texture (ts_abbey `flag64_tex`, 64 px) runs on under props
   and maps keep writing the old names. Stamps on such ground go on the pattern grid (ch3 `place`).
   **Mirroring for free:** a cell named `<metatile>~h` is that metatile mirrored left-right (mapc `add_mirrored`:
   new metatile entries, no tiles); `mapkit.pic(..., flip=True)` stamps a mirrored picture. Mirrored stamps don't
   continue a non-symmetric ground texture, so use them where the ground is plain.
   **Second ground tone:** `damp_a`/`damp_b` (ts_seabed `DAMP_STAMPS`, Flats only) are patch stamps whose inner
   texture is the 64-px mud block remapped a shade darker, so the cracks run on through the wet patch; place them
   with `ch2.damp_patches` (nearest 4-cell grid spot on open mud). Changing a stamp in `BOTH_SET` changes the
   pilgrim road too: give the Flats its own name instead.
   **Stamps on the Flats** snap to the 64-px mud grid (`ch2.al4`, mud_pattern seed 0) so their painted ground continues
   the crack network. `soft_quadrants(rim_e=, rim_e_tex=)` widens the ledge on east-facing edges into a shaded side wall.
3. **Rims.** `soft_quadrants(rim=tex, rim_w=, rim_out=)` draws a band just outside the terrain (a wet band, a rock ledge)
   that follows the boundary instead of filling the square cell corner. When the rim or the water is in another palette than
   the ground, build the pieces with the real ground outside and call `ts.unify(canvases, 7)`: every 8x8 tile that mixes
   palettes is redrawn in palette 7, built from the colours those tiles use. Call it once per tileset with every such canvas.
4. **Terrain stamps** (`tools/art/stamps.py`): whole shapes painted at pixel level and sliced with `add_picture(name,
   empty, attrs, ground=canvas)`. `water_stamp` (ponds with a wet rim and a shallow band), `plateau_stamp` (a scrub top
   whose south outline drops as a cliff of varying height with a lip, tide line, ragged foot and contact shadow) and
   `patch_stamp` (soft dithered wet sand or salt). Textures are sampled at pixel position mod 16, so only boundary tiles
   are new (a 6x4 pond costs about 50 tiles, a 7x6 islet about 100). Cell attributes come from how much of the cell the
   shape covers. Place them with `pic()`; the shapes are defined in the tileset (`POND_STAMPS`, `ISLE_STAMPS`,
   `PATCH_STAMPS` in ts_seabed.py) because tilesets are built before maps.
5. **Painted rooms** (`tools/art/ts_archive.py`, the Archive Tower): a whole interior painted at pixel level and cut
   into cells, for rooms that must not look built from 16-px pieces. A `rooms()` entry gives the floor shape (`rrect`,
   `ell`, `rect` corridors, in pixels), a wall strip (`book_strip`, `gear_strip`, or your own 32-px-tall canvas;
   `features` blit 16x32 faces such as windows or charts into it), free-standing `cases` on arcs of circles
   `(cx, cy, r, a0, a1)` (angles in degrees, 90 = south), the floor: terrazzo `panels` (rings and radial spokes of
   2-px brass strip round a centre, each panel band its own tone; `spokes_from`/`spokes_to` limit the spokes to some
   bands; spoke counts must be 2 mod 4 for mirror symmetry) plus a `border` (an inner rrect; outside it, a darker
   tone behind a brass line) or `kind='parquet'` (45-degree herringbone from `herring_field`, repeating every 32x16 px
   so two plain cells `parquet`/`parquet_b` cover it; a longer repeat multiplies the tiles), floor `inlays` (`ring`, `rose`, `dais`, `rug`,
   `spill`, `runner` = a slanted rectangular rug), `decals`, then `mirror` (side kept, rects painted unmirrored) and `post` decals/`post_cases` drawn after
   the mirror (the asymmetric props: a fallen case, ladders, a vat, spilled books; a decal pixel `SHADOW` darkens
   what is under it, a trailing True makes it block). `paint_room()` projects it like the game's 3/4 view: any wall
   pixel with floor less than 32 px below it is north face, west/east walls get a 14-px low shelving face (plinth,
   spines end-on, cap rail; its pattern repeats every 48 px so straight runs share tiles), the wall top is a 9-px
   moulded dark-wood rim, and the floor gets an occlusion band along every wall and contact shadows under cases.
   Mirroring the room about its middle lets dedup share every mirrored 8x8 tile but NOT metatiles (a flipped cell
   is a different metatile): keep straight runs (north wall, south wall) as unmirrored keep rects so their cells
   repeat. Cells equal to a plain floor metatile (`marble`, `marble_t1`, `marble_t2`, `parquet`, each also `~h`) are
   laid as that; the rest become `<room>_<x>_<y>`. The layout goes to `build/gfx/archive_rooms.json` (rows: 'm' mass,
   'p' painted, letters = plain floor via `<room>:names`) and `ch4.shell(m, room)` lays it. Props, stairs, doors and
   signs go on top as usual. Since art r5 a room costs 260-960 tiles, so each room has its own tileset (`ROOM_SETS`);
   watch the map's 512-metatile limit too (the Stacks sits at it). Free-standing furniture goes in `FURNITURE` (room -> (x, y, prop)): it is laid as `<cell>+<prop>` combo
   metatiles with a shadow painted into the floor (`SHADOWS`; all shadows of a room are unioned into one mask first, so overlaps do not stack); ch4.shell places it.
   `PROPS_FOR` lists the props each room's tileset carries (add a prop there before using it in ch4.py);
   `_furniture` adds the big fixtures (orrery,
   ledger, catalogue cabinets, arch) only to the upstairs tilesets that use them. Preview: `python3 tools/art/ts_archive.py`
   writes `build/room_<room>.png` and `_dbg.png` (cell grid, solid cells red).
6. **Light shafts** (`tools/art/shafts.py`, field/light.asm): warm colour-math shafts falling from windows, for lit
   maps. `SHAFTS` maps a map id to up to four shapes (top centre in map px, window 0/2, rows from `beam()`); at most
   two may share screen lines (one per window). Put a lit window feature in the wall where a shaft starts.
   Beam maps: `beam_maps()` imports `tools/maps/ch6_lantern.beam_sets()`, which traces the light beam for every
   mirror state on the cell grid (mirrors `/` and `\`, prisms split both ways, blocks stop it), turns the 3 px
   half-width segments into (l, r) rows (at most two spans per 2-px row: window 1 then 2) and emits `BeamMaps`.
   A puzzle state that needs three spans on one row is a build error: move a block or a mirror.
   `check_puzzle` also fails the build unless exactly one mirror state lights every receiver and (from three mirrors)
   the answer leaves some mirror as found: set a decoy's default to its right setting.
Paths: `Map.curve(pts, t, width)` paints a Catmull-Rom curve instead of `path()`'s right angles.
When one tileset runs out of tiles, give a map its own tileset from the same builder (one more `TILESETS` entry) rather
than cutting the art: that is per-map tile streaming at no engine cost.

## A field character
Field cast r1 (Dec 14): the people are drawn by `tools/art/fieldcast.py` to the style guide (docs/ART_STYLE.md):
about 2.4 heads (a 10-row head, shoulders to belt rows 10-15, legs 16-22, shadow 22-23), a full ink outline, one
light from the upper left. `chars.py` is the old kit, kept only for the old battle-party code and `ts_port`.
1. Add a palette to `PALETTES` in `tools/art/sprites.py` if needed: `P(skin, hair, clothes, pants, accent, boots=,
   eyes=)` (`fieldcast.palette`). The shade and light steps are hue-shifted (shadows toward blue-violet and a little
   more saturated, lights toward warm yellow); pass `skin_d=`, `hair_d=`, `hair_l=`, `clothes_d=`, `pants_d=`,
   `accent_d=` to pin them. Heroes 0-3 take their steps from the battle party ramps (battle_party.py BATTLE_PAL:
   mid + dark for skin and cloth, all three for hair); named NPCs take theirs from their portraits
   (assets/portraits, tools/art/cast_construct.py). Only 8 OBJ palettes can be live on one map; a 9th shares slot 7
   and shows the wrong colours (count scene spawns too). Palettes 0, 1, 7 and 12 also colour props in
   `extra_sheets` (chest, crates, lamps, crab): check them when you change those.
2. Add a sheet to `SHEETS`: `(name, palette, dict(hair=, body=, lower=, extras=, head=))`.
   - hair: short crop long mane bun topknot spiky bald cap knit shako bicorne hood veil wimple
   - body: adult broad child stooped; lower: trousers dress robe coat tails (an open coat over trousers)
   - extras: beard moustache apron shawl cane epaulettes buttons facings crossbelt xbelts sash satchel collar
     goggles tail-wolf; head: human or wolf
   Use `SPR_<NAME>` in maps and `spawn`.
3. Templates are flat letters (`fieldcast.SLOT`: o s S h H g c C p P e b w a A); symmetric rows are written as
   left halves (`M`, `MR`) so the two sides can't drift. `fieldcast.lightpass` then puts the shade step on the right
   rim and lower-right underside of every form and the light step on the upper-left of the hair, so new parts
   stay lit the same way. Hair fringes must stop at row 4 and hoods must keep x5-x10 clear on rows 5-6 (the eyes).
4. Check it with a quick render of `sprites.sheet_frames(name, spec)` (scaled 3-6x) and in-game. Right-facing
   frames come free: `fieldcast.make_frame('right', ...)` draws the profile facing left, mirrors it, turns the
   drawn shade/light letters back to base and runs the lighting pass, so the light stays upper left (sprites.py
   appends them after the poses and writes `RightFrame`). Extras: `lamp` puts a lit hand lamp in the near hand.
5. Walk frames: steps 1 and 2 must differ (the engine plays 1,0,2,0): `LEGS` lifts one leg (`_lift`), skirts get
   `_hem_step`, coats `_coat_swing`; `sprites.sheet_frames` adds `fieldcast.bob` (everything above the hips 1 px
   lower on the step frames). Always build frames through `sheet_frames` when you want what ships.
6. No two named people share a sheet (sprite review r1): change the hair, extras or palette. The Hask Varrin use
   palettes 22-25, never Osk's palette 1. Palette 26 is Ambry's crimson coat (canon, the portrait matches), 32 Novice
   Ama, 33 Captain Durrow, 34 Wick Aldous (sheets `durrow`, `wick`; both were `officer`), 35 Lieutenant Brask (`brask`, Ch7 deck). 36-41: Elder Senn, Elder Ash, Tobiah, Sergeant Brannock, Captain Orme, Hannah (own sheets, from their portraits). 42 Nell, 43 village women, 44 Proctor Fenwick (`fenwick`). A diagonal belt or sash next to epaulettes and a belt can read as a letter ('Z', '12') at 16 px: check the down frame at 1x. A speaker in faces.txt should have a sheet that matches its portrait: render both side by side before a palette change. `hound_frames` is the only
   custom sheet left (`CUSTOM_FRAMES`).
7. Cutscene poses: list the sheet in `POSE_SHEETS` (tools/art/emotes.py) and it gets 8 more frames (9-16: kneel,
   sit, lie, armsup, lookup, hurt, bow, surprise), derived from its own down, up and side frames. `PoseFrame`
   (sprites.asm) maps sheet*8 + pose to the frame ($FF none) for the script's `pose` op; ids are `POSE_*` in
   build/gfx/poses.inc. Each posed sheet costs 1536 more bytes of the sprite banks.
   NPCs that cutscenes pose go in `NPC_POSE_SHEETS` instead, with only the poses their scenes use (192 bytes a
   pose): sprites.py packs sheets first-fit, biggest first, into `SPRITE_BANKS` (about 7 KB left, Dec 15). A pose a sheet lacks is `$FF`: the actor stands.

Heroes from the rig (`tools/art/field_rig.py`): the same tool as the battle frames (PIPELINES "Rig tool") draws the
four heroes in 3 views at 8x with flat base colours (fieldcast's `lightpass` does the shading), majority reduction,
full outline, 1 px stamps, hand edits in `assets/art/rig/field_party.edits`; Osk's head is the wolf armature turned to
each view. `field_rig.SHIP` picks, per hero and facing, rig or hand letters by a fresh-eyes compare: now the rig for
Osk's back and profile and Pell's front and profile, hand letters for the rest (at 16x24 the letters still win on
Mira and Tamsin). `python3 tools/art/field_rig.py OUT.png` draws rig rows above the fieldcast rows. Rig frames keep the
emotes.py contract: eyes slot 10 in the head rows, arms in `ARM_X`, upright profile on the rows `lie` reads.

## A playable hero's battle look
Battle frames are built with the rig tool (below) in `tools/art/battle_rig.py`; `tools/art/battle_party.py` keeps the
pose table, palettes, tint, masks and bank layout. Each pose is a set of joint points (`POSES`, `IDLE` per hero,
`POSE_EXTRA` per-hero tweaks, `skeleton_points`) that battle_rig converts to bone rotations and IK targets on one
skeleton per hero (`PROP`: fixed bone lengths, so a limb never changes length between frames). The body is drawn at 8x in
cel tones, reduced, cleaned, then 1 px details are stamped (eyes, brows, buttons, weapons). Osk's head is the
portraits' wolf armature (`rig/armature/wolfhead.py`) turned three-quarters left (`OSK_VIEW`, ears 1.3x for 1x
readability). About 40 px tall in a 48x48 frame. Palettes are `BATTLE_PAL` (hue-shifted ramps, same slot layout for
all four so `PAL_HURT` works). Per backdrop the game loads `scene_palette` (tint toward the scene's key colour; on
backdrops darker than luma 70 the outline lifts to a dark tone of the scene's hue, `INK_LIFT`, and the body colours lift on a gamma curve, `DARK_GAMMA`). Check the party over
every backdrop with `python3 tools/art/party_backdrop_check.py OUTDIR [pose]` (full screens, 3x crops, contrast per
hero). Check `build/battle_party_preview.png` (all 4 x 14 frames), or
`python3 tools/art/battle_rig.py OUTDIR` for process sheets (8x render, raw reduction, cleaned, stamped, final).
Keep raised hands and weapons off the face: a wind-up goes behind the head, a cast stays at chest height (rig review r1).
Pose flags read by battle_rig: `glow` (a light in the front hand), `wb` (the weapon drawn from the back hand at angle
`w`), `flash` (pistol muzzle flash), `trail` (wand arc, old), and the r3 motion accents `smear=W` (a crescent swept
from weapon angle `W` to the weapon's angle now; r11: a filled sweep 0.6 x weapon length wide at the blade, light
leading body, won a blind A/B 3-0; r6b: a solid unlined crescent swept by the tip, joined to
the blade, 5 px there with a light outer edge, tapering to 1 px; a filled 9 px wedge read as an axe head and a 1 px
dashed arc as a mistake)., `streak=N` (r7: one tapered wake round the shaft
behind the head; two speed lines read as a fork), `smoke` (powder puff off the muzzle). Victory beat 2 (pose 13) is lifted 3 px off its shadow in
`battle_rig.frames()` (`HOP`), a hop; any frame reaching past centre+15 (`SAFE_R`: hurt/KO lean-backs) slides left so
the x 238 slot plus the hurt shake stays on screen. Cloth folds: `folds(f, belt_point, ramp, pleats, lit)` stamps dark pleat lines
and one lit fold edge below the belt, only onto that cloth's own pixels; `hand_post` adds a knuckle highlight. Acting pass (r4): `brow=` angry / pain / happy (the near brow's two
pixels carry it), `mouth=` grit / shout / open / smile, set per pose; `drop=(dx, dy)` lays the weapon on the ground
away from the hand (KO). 14 poses: 0-10 as before, 11 smear (mid-swing), 12
follow-through, 13 victory pump (built from 7 in `pose_for`). Poses 0-10 live in `$A5`/`$AB` (`BattlePartyPtr`), 11-13
of all four in `$F1` (`BattlePartyPtr2`; `PARTY_BANKS`). The attack (`BtAttackAnim`) runs wind-up (pull back 3 px, hold
7 frames), a dash out of the line in the ready pose (8 px a frame until the hero's centre is 16 px short of the strike
mark `BT_STRIKE_X` = 116, 30 px in front of Mira's slot; the hero out of the line is drawn first in OAM so it passes over the others), smear (3 frames, 12 px), strike (2 frames, 4 px, hit), hold 10,
follow-through (8 frames easing back), then back to the slot at 8 px a frame (sprite review r4: strikes read as 1-2 px
shifts, and Tamsin's shot from her slot crossed the hero beside her). Hero FX at `OR_CASTER` follow `b_offx` (`FxCentre`);
victory alternates 7 and 13 every 16 frames (`BtMemberPose`). Each hero's victory is their own (Osk plants the
harpoon, Tamsin holds a smoking pistol by the shoulder; r14: Osk punches from a crouch then leaps with the harpoon up, Tamsin
holds the pistol down smoking then raises it in a jump). Tamsin's pistol is `battle_rig.PISTOL_LEN()` px (8 since r15; 10 read as a sword). Idle overrides in R11 use key 0 and carry into the breath frame 10.
Tamsin and Mira get `rim_light(back2=True)`: the back edge two ramp steps up so they hold on dark stages. Pose overrides that
won blind A/Bs live in `battle_party.R11` by ask (`R11_ON`); `R11_OFF=ask,...` (and `rim`, `pistol`) builds without one, for A/B sheets. Give every pose its own silhouette: reviewers judge
idle/ready, guard/weak and cast/wind-up at 1x, and the red hurt flash alone doesn't sell a hit.
`battle_party.draw(name, pose)` is the older direct 1x painter, kept for before/after sheets.
Slots: `PartyPosX`/`PartyPosFeet` (battle.asm) put the four in one staggered line, x 160/186/212/238 = Mira, Pell,
Osk, Tamsin, feet 134/138 for the back pair (Mira, Osk) and 150/152 for the front pair (r6, Dec 15). The band is fixed
by the windows: heads must stay below y ~95 (the Arts/Item list and its help strip end at y 96, the victory panel at
y 88) and feet at or above y 152 (the status window's top edge, `BTS_WROW`). 40-px figures can't take two rows in that
56-px band, so they stagger sideways instead of stacking (the old 182/228 columns put feet on heads). Check over all
backdrops with `FEET=a,b,c,d POSX=a,b,c,d python3 tools/art/party_backdrop_check.py OUTDIR [pose]`: feet on the
floor (rows 106 and up are floor everywhere except gate_cave) and no figure crossing another's head.
Scale: the heroes are the yardstick. People and person-sized enemies stand about 1.2x a hero (48 px; knights 50),
named human bosses 1.35x (54 px) and only Corvane 1.5x (60 px; sprite review r3: 52-54 px foes read as 1.4-2x). `painted.WIDE_MAX` caps the width of wide beasts so formations fit left of the party, `painted.CLARIFY` lifts the dark steps of a dark-on-dark picture (with a lone-pixel despeckle), and `painted.DETAILS` stamps one changed detail (spots, spines, crest) on a late recolour so families differ by more than colour. `painted.HUMAN_HEIGHT` sets the target height per art key and `painted.scaled` re-paints the
picture smaller through `painted_ch1.PAINT_SCALE` (positions and radii scale, eyes and 1 px details stay 1 px), so
compose a new human at any size and add its key there. Weapons are 2 px wide (a shaded edge).

## Rig tool: rigged characters reduced to pixels (tools/art/rig/)
For any character drawn in many poses (battle frames, emotes, cutscene poses, portrait expressions). Shapes are
built at 8x on a skeleton and reduced, so proportions stay the same in every frame; the hand-cleanup step stays.
1. `rig.skeleton`: `Skeleton.bone(name, parent, length, rest_angle, at=offset)`; `Pose(root, rot={bone: deg},
   abs={bone: world deg}, ik={end_bone: ((x, y), bend)}, **misc)`; `sk.solve(pose)` gives joint points
   (`J[bone]` end, `J.start[bone]`, `J.angle(bone)`, `J.local(bone, along, side)`). Angles: 0 right, 90 down.
   `rig.humanoid.build(prop)` is a three-quarter biped facing left (pelvis, spine, neck, head, shoulders, arms, hips,
   legs, ankle and foot, weapon, tail); `stand()` plants the feet with IK; `ankle_a` < 90 makes a digitigrade leg.
2. `rig.render.Hi(w, h)`: draw in output-pixel floats: `tube` (tapered limb, cylinder shading), `ellipse` (dome),
   `plane` (flat facet toned by its normal), `poly`, `line`, `dot`. Ramps are lists of palette slots, dark first;
   `LIGHT` is upper left and toward the viewer. Draw back to front.
3. `rig.reduce.average(hi, pal, groups, keep)`: each 8x8 block snaps its mean to the nearest colour of the materials
   present (`groups` = the ramps), `keep` slots (ink, highlights) win at a quarter of a block; `majority` is the
   crisp alternative.
4. `rig.cleanup`: `orphans`, `outline` (selective: ink outside, the material's dark tone on the lit edge), `lit_edge`,
   `jaggies`, `stamp`/`put` for 1 px features. Thin things (weapons, eyes, mouths) are stamped at 1x at their joints,
   not drawn at 8x: they would blur or vanish in the reduction. Stamp weapons before the outline so they get one.
5. Hand edits: `assets/art/rig/<set>.edits` (format in `rig/edits.py`), applied last. `python3 tools/art/rig/edit.py
   dump MODULE KEY` prints a frame as a hex grid; edit it, then `edit.py diff MODULE KEY FILE >> <set>.edits`.
   An art module joins in by defining `rig_keys()`, `rig_auto(key)` and `RIG_EDITS`.
6. `rig.head3d.View(landmarks, yaw, pitch, roll, scale, at, angle)` projects the portraits' 3D head armatures
   (`rig/armature/wolfhead.py`, `humanhead.py`, copies of the portraits thread's) onto a rigged head; `View.normal`
   tones a plane through three landmarks. `rig.sheet` makes process sheets and grids.

## An enemy, formation or encounter group (tools/data/enemies.py)
1. Add `E(name, level, 'archetype:variant', mult=(hp, atk, def, mag, res, agi), weak=, resist=, ai=[(weight, 'attack'|art)], drop=(item, %))`.
   Stats come from the level curve times the multipliers.
2. The picture: hand-compose it with the `Paint` kit in `tools/art/painted_ch1.py` (one file per chapter, merged into `painted.PAINTED` by its `'archetype:variant'` key). A recolour reuses a drawing with a new palette (`recolour()` in painted_ch2.py). Chapter 3's are in painted_ch3.py, Chapter 4's in painted_ch4.py, Chapter 5's in painted_ch5.py, Chapter 6's in painted_ch6.py, and the Ch6 tower trash, the Rime frost trio and the redrawn Proctor-General and Captain Orme in painted_ch6b.py (run one to write a preview sheet; painted_ch5's sheet also shows the 1x play size under each picture). A drawing can exist before its enemy: only arts used in enemies.py are converted and packed.
   Pictures pack into `BANKS` in enemy_gfx.py ($91-93, then $A6-A7, then $FE-FF); the build stops with 'enemy graphics overflow' when they're full.
   Follow the style rules in that file's docstring: clean bands, selective outline, 48-64 px normals, readable eyes, facing right.
   Preview with `python3 tools/art/painted_ch1.py out.png`. The sculpt archetypes in `enemy_art.py` are placeholders for chapters not yet built.
   A new battle backdrop is a painted function in `tools/art/bdscenes.py` returning a `bdkit.Scene` (256x224, true colour; register it in `SCENES`), and its name goes at the end of `ORDER` in backdrops.py and `BACKDROPS` in datac.py. Paint with numpy masks and the helpers (`ramp`, `vnoise`, `ridge`, `relief`, `rock`, `cumulus`, `clouds`, `flagstones`, `rubble`, `light_cone`, `town_skyline`...). Leave sky/void pixels transparent and set `s.sky` (colour 0 per line; below the horizon it is what puddles reflect). Set parallax with `s.band(y0, y1, depth, drift, wob)` for layers above line 100 only, set `s.floor` (the first floor line), `s.outdoor = True` for scenes whose far layers may sway, and optionally `s.calm_k` (how much floor detail `calm()` keeps, default 0.55). Compose everything in lines 0-159 (`bdkit.STAGE`). In dark scenes call `stage_light(s, a, col)` for a soft pool of light where the battlers stand. `backdrops.scene()` runs `bdkit.finish()` on every painted scene (floor calming, sway rules, the free filler below 160). Check `python3 tools/art/backdrops.py <name>` (writes build/backdrops_preview.png) and `python3 tools/emu/bd_shots.py <name>` (in-emulator shots). To match a backdrop to the field areas that fight on it without repainting, add `GRADE[name] = (luma x, saturation x, warmth)` in backdrops.py: it is applied to the scene's pixels and sky table before `finish()` (and to a DAWN variant if you wrap it in `grade()`). Raising saturation costs tiles.
   Chapter 7's seabed enemies, Admiral Corvane and the Meridian's deck crew (`captain:marine`, `sailor:bosun`) are in `tools/art/painted_ch7b.py`; Chapter 8's clock enemies, the
   light-well strays (`wisp:stray`, `golem:cog`, `robed:lost`), the Regulator (`engine_boss:governor`), the Warden and her
   four phase-1 arms (`warden_arm:brass|frost|iron|glass`; a shared dark mantle, each limb its own build and material (`_ARM_LIMB`: copper, steel, gunmetal, glass), brass tools, a double ink outline, canvas `_ARM_W` x `_ARM_H` (32 x 112) on 4-tile columns; each picture paints its stretch of a shared mantle arc in screen coordinates, so `painted_ch8.WARDEN_ARM_TX` and the `warden_arms` pos in enemies.py must agree, every picture ends on screen row 17, and moving the mantle means checking both) in `tools/art/painted_ch8.py`. No sculpt placeholder is left
   in a built formation. Humans stay within 1.35x hero height (style guide). Human and humanoid bosses listed in `painted.SWAY` (art -> hip pivot as a fraction of the height) sway above the hips instead of breathing and lean back in the wind-up and forward in the lunge (`bt_motion` mode 3; `enemy_gfx` writes pivot, `$80 | k` into the pendulum bytes 14-15; sprite review r4 P1-4). `warden_boss:song` (Orla) ships 4 more palettes after its own (`enemy_gfx.VERSE_PALS`, robe ramp warmed by verse/4); `datac` exports its index as `EGFX_ORLA_SONG` and `BtEnemyPalPtr` picks palette `bt_verse` for it.
   Chapter 6's scenes are in `tools/art/bdscenes_ch6.py` (it registers into `bdscenes.SCENES`; backdrops.py imports it). Its kit: `tower_room()` (round-tower interior: curved irregular courses, helix stair, transparent lancets that show the HDMA sky; returns the window mask), `ring_floor()` (curved flagstone rings), `only(s, mask, painter, ...)` (keep a painter's result inside a mask, e.g. clouds inside windows), `fire_coral`, `steam`, `plume` (solid smoke column), `lava_ribbon`, `reeds`, `frost_fern`, `icicles`, `far_tower`, `sand_floor`. Chapter 7's scenes are in `tools/art/bdscenes_ch7.py` (same registration): `seabed` is the sluice hall under
   the sea (tower_room with sea-teal windows, kelp, verdigris bars, held water, caustic dapples via `caustics()`),
   matched to the gate field rooms (in game L 0.36/S 0.46 vs field 0.28-0.34/0.49-0.55). Heat shimmer and aurora ripple are `s.band(y0, y1, wob=1, wobf=n)` above line 100; interiors keep their wobble (finish() only zeroes their sway).
3. Add the formation `F(name, [enemies], boss=, song=)` and add it to an `ENCOUNTER_GROUPS` entry `(backdrop, [formations])`. Maps refer to the group by name.
   `pos=[(x, y), ...]` places the pictures by hand (top-left tile) instead of `datac.layout`. `m7=True` makes it a
   Mode 7 battle (battle/bt_mode7.asm): its enemies use `m7:` arts, empty placeholders whose palettes are colour
   segments of the Mode 7 picture (tools/art/m7_argus.py: the Argus lens is slot 0 = colours 17-31, the three
   shutters colours 33-79), so place them with `pos` over the parts of the picture they stand for. The picture has
   at most 255 unique 8x8 tiles (Mode 7 has 256 chars) and must not use colours 0-15 (the text layer's).
   `m7='clock'` (formation flag 4) shows the Warden's clock face instead of the Argus (build/gfx/m7_clock.asm, bank
   $EB: tools/art/m7_clock.py, the Deep Clock art thread's painted face; the
   same colour segments, enemy art `m7:face`, and no turret: `M7NoTurretHdma`).
   Enemies move by themselves (battle/bt_motion.asm, ARCHITECTURE "HDMA channels"): pictures breathe from the feet; a picture with a swinging part draws it on its own strip of scanlines at the bottom and registers (pivot line, k) in `painted_ch8.PENDULUM` (enemy_gfx writes EnemyGfxTable bytes 14-15);
   `b_fly` ones bob, attackers lunge 10 px and the hit one shakes. Nothing to add per enemy; the band is the
   picture's rows, so keep two enemies' pictures from sharing many rows where you can (the first slot owns a shared line).
   A boss fight in stages (the Warden) is several formations fought back to back by the script, each with a rule:
   `win=N` (won when N enemies are down), `stop=True` (won at a quarter of the first enemy's HP), `sing=True`
   (Mira sings four verses; needs Mira alive, so `heal` before it), `quiet=True` (no victory screen between stages).
   `E(..., last='line one\nline two')` gives a boss a last line, shown when it dies.
4. Check with `tools/data/balance.py --group <g> --level <n> --party mira,...`, then in the emulator.

## Items, arts, shops, characters (tools/data/gamedata.py)
`CONSUMABLES`, `KEY_ITEMS`, `WEAPONS`, `ARMOUR`, `CHARMS` (names give ids), `ITEM_DESC`, `ARTS` + `ART_DESC`, `CHARACTERS`, `SHOPS`.
Scripts refer to items, arts, shops and formations by name. The compiler normalises case and spaces.
Append new items and shops at the end of their lists (ids are positions; saves and `shop` ops use them). Where each shop and gear tier sits, and the drop/heal policy: [ECONOMY.md](ECONOMY.md).

## A song
1. Write `assets/audio/songs/<name>.mml` (syntax in mml.py's docstring; instruments are listed in TOOLCHAIN.md).
   Use `#def` macros for repeated figures and `L` for the loop point. Every channel must loop at the same length.
2. It becomes `SONG_<NAME>` automatically. Add its name at the end of `assets/audio/songs/order.txt` (append only: never reorder or remove lines, or saved ids shift; an unlisted song is appended after the list in name order). Set it as a map's `music=`, or play it with `music <name>` in a script. `music none` stops it at once; `music fade` fades it out over about 1.3 s (put `wait 30` or more after
   it before the next scene's song). A Sing-style song that adds layers: `#mute` the later layers and unmute them with
   SpcMute (FORMATS.md "Songs").
3. Measure it: `python3 tools/audio/song_report.py --spec build/spec <name>`. Aim for field songs near -19 dBFS and
   fights 2-4 dB louder with peaks under -1.5 dBFS (SFX need room); no `dips`; width 0.25+; give field songs an
   intro and B/C sections (loops of 1-2 min). WAVs: `--wav DIR`.
   Battle-type songs (fights, victory, game over) need `#slot battle`. Sustained parts (pads, strings, choir,
   organ, drones) use `q8`, or they go silent for the last eighth of every note. Vibrato is `V depth,rate,delay`
   in 5 ms ticks: about `V40,7,32` (5.5 Hz, +-17 cents, after 160 ms).
   Name the channels SFX may borrow with `#sfxvoices` when the song uses more than six: never the melody.
   Before it goes in, compare its melody against famous game themes (review C1 found a copied fanfare) and
   folk tunes (r3 m1: the port tune followed Korobeiniki for 8 intervals).
   Give it shape with `#dyn` (swells into cadences, B sections about -5 dB; aim for `lra` 3+ dB) and a bright
   layer (fiddle, glockenspiel, shaker, a high double from `double_lead.py`) so it passes song_report's DARK gate.
   A field song with a spare channel can carry an ambience bed (`ambience.py`: surf, wind, fire).
   After changing any instrument, run `python3 tools/audio/song_report.py --tune` (must print 0 notes off).
   For a new song, run `python3 tools/audio/notecheck.py SONG` too (every note it plays within 4 cents).
4. A boss can have its own song: `F('name', [...], boss=True, song='<name>')` in enemies.py.
5. Songs must fit their slot: 2 KB for field songs and for `#slot battle` (mml.py checks).

## A sound effect
Add a `#sfx name` section to `assets/audio/sfx.mml`. SFX play at a fixed tempo (160 = 156 bpm) on a voice the song lends, and can't loop. They can glide (`s len,semis`) and use the noise generator (`n clock`). Use them with `sfx name` or `SFX_NAME`; check with `song_report.py --sfx`. Ids are by order, so add new effects at the end. Battle code picks: `slash`/`thud` (party/enemy hits; `claw` for beast enemies), `crit`, `dissolve`, `ElemSfx` per element, `weak`/`tink` over a hit that meets a weakness/resistance (BtElemSfx), `sizzle` when a heal burns an undead foe (FX_BURN); scripts should use `keyitem` for key items and `puzzle` for solved puzzles, `chest` for ordinary finds.

## Text and font
The font is drawn in `tools/art/font.py`: an 8x8 fixed font for menus, plus variable-width glyphs for dialogue (9 bytes per char: advance + 8 rows).
Only ASCII `$20-$7F` exists, so keep text to plain ASCII (no smart quotes or dashes).
The VWF font also has codes `$80-$85` (`VWF_ICONS`: poison, sleep, swallowed, KO from the UI tiles; blind and
silence from `VWF_ONLY`) for
the battle status canvas; strings never contain them.

- Tileset ground `patterns` may set `'mirror': True`: mapc lays hash-chosen block columns mirrored left-right
  ('<cell>~h', no new tiles). Seamless because a mirrored block meets its neighbours edge to matching edge, and the
  choice is the same down a column so the vertical joins match (abbey paving, art-r7).

## The world map (tools/art/m7world.py)
1. Geography is code: `BASINS` (centre, radii, depth, region), `PLACES`, sailing lanes, the lava zone and the rime
   edge, all on fbm noise; `classify` turns height into terrain classes (sand, mud, salt, wet, water, rock,
   lane, lava, ice...). The plane is a designed tile kit, not a painting (early-art r1): `RAMPS` gives each
   class a 4-step ramp; `kit_cells` reads the class at every cell corner and keys each 8x8 cell as a base
   char (class, tone from hill shade, one of 4 micro-textures) or a corner transition (two classes, 4-bit
   corner mask, edge bent inside the cell, foam on water, a dark lip on the higher ground, haze by checker);
   `build` keeps every base key and the most used transitions up to 256 chars (rare ones fall back to the
   majority class's base char) and places them by key, so nothing is averaged. The rim (26 px) is deep
   sea and char 0 is its commonest tile, so M7SEL `$C0` repeats open sea past the edge; the fog table
   (COLDATA, from HORIZON) brings deep sea up to `HAZE`, the sky's last line (early-art r2). `paint`/`paint_px` are the old painters,
   kept for reference. KS 136 / YACHT_BACK 256: 1:1 at the yacht (world.asm's camera uses BACK = 256).
2. Docks: add a row to `DOCKS` (world x, y, map, arrival cell and dir, condition, launch cell). The build
   checks the launch cell is sailable and writes the `w6_sail_<place>` script; a map's landing row is a row of
   triggers running it (ch6.py `sail_row`). Landmarks: `MARKS` (towers light up when their flag is set).
3. Tides: `TIDE_FLAGS` maps each basin to its tower's flag; each lit tower floods its basin one state.
4. Previews: build/gfx/world_plane*.png (the plane per tide state), world_obj.png (sprites).

- Pattern `alts` (name -> alternate cell): an alternate fill of the block. ts_abbey's flag128_tex(alt=True) keeps
  every stone that touches the block's edge and re-lays the interior, so main and alternate blocks join seamlessly
  in any mix; mapc picks the alternate per block (hash of block x, y). Costs only the cells that differ.
- Abbey tilesets: `abbey` (court), `abbey_cl` (cloister; COURT_ONLY / CL_ONLY skip sets), `abbey_in` (chapter, refectory, nave), `abbey_up` (scriptorium,
  belfry), `abbey_dk` (crypt, ossuary, vault); skip sets OUT_ONLY / IN_ONLY / UP_ONLY / LOW_ONLY / DK_ONLY /
  LIT_ONLY in ts_abbey.py decide which props each one builds.

## The credits (assets/scripts/credits.txt)
Edit credits.txt (its header lists the format): `; comment`, a blank line between pages, `# heading` (gold) then up
to 4 lines (5 with no heading; longer blocks continue on another page), `@ text` a title page (`@ The End` waits for a
button), `~ N` hold N frames. tools/credits.py
(run by build.py) checks widths and writes build/data/credits.asm; src/menu/credits.asm rolls it. The credits name
no human, credit Claude (Anthropic) first and say plainly the game is AI-made (DESIGN.md 6b).

## Ending stage maps (tools/maps/ch8_end.py)
The epilogue plays on copies of real maps (`ep_*`): ch8_end.py copies a map's tiles with no NPCs, warps, triggers,
signs, chests or encounters and gives it its own `init:` script in ending.evt. Add a scene by adding a COPIES row
and a script; the copy follows its source when the source map changes. `DROP_FLAGS` strips map flags from a copy
(ep_roof = gale_gallery without `storm`, so the roof is a clear night). ep_night is a copy of `brindle_bay`.
