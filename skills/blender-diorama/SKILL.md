---
name: blender-diorama
description: Build high-quality, richly detailed architecture and environment dioramas in Blender with Python - old-town streets, Victorian/Tudor/Georgian buildings, shops, towers, villages, fantasy towns, lobbies and game-environment showpieces - with real shingle/tile roofs, window surrounds, cornices, quoins, half-timbering, awnings, chimneys, turrets, paved plinth bases, street props, trees, grime-aware PBR materials and a product-shot lighting/camera setup, then a render → critique → fix loop. Use whenever the user wants a detailed building, street, town, house, shop, castle-like tower, diorama, environment piece or "something that looks like this" from an architecture reference, or says their Blender buildings look plain, blocky, generic, AI-made or unfinished.
---

# Blender diorama: detailed architecture that holds up close

Tested on Blender 5.2.2 (headless, Cycles + OptiX on an RTX 4060). Example output:
`examples/img/old_town_corner.png` (full scene) and `old_town_corner_close.png` (street-level close-up).
The example builds 4 buildings, ~340k triangles and 33 objects. It takes ~15 s for a 960×540 preview
and under a minute for 1920×1080 at 160 samples.

Read the `blender` skill too: it covers running Blender headless, mesh reports and FBX export.

## Why references like this look expensive (and AI builds look cheap)

Study the reference before building and name which of these it uses. Then make sure your build has every one:

1. **Every edge has a reason to exist.** Each window has a sash, glazing bars, an architrave, a sill
   with a drip and a head (cornice, keystone or pediment). Each floor change has a string course, each roof a
   cornice or bargeboard, and each corner quoins or a post. Boxes with flat holes are what make a build look AI-made.
2. **Roofs are made of real pieces.** Individual overlapping tiles or scalloped shingles, slightly jittered,
   with the butt edge lifted. They catch light row by row, and that is half of the "detailed" look.
3. **Silhouette variety.** Each building gets a different roof type, height, width and style: a flat parapet
   with a pediment, a cone turret, a front gable, a jettied upper floor. One landmark (tower or turret)
   breaks the skyline. Chimneys and finials add small top accents.
4. **Material variety with restraint.** 3-4 wall materials (plaster, stone, brick, timber), 3 muted paint
   accents (green, rose, navy), 1-2 roof colours. Every material has large-scale variation, per-piece tint,
   AO-darkened crevices, darker ground contact and soot streaks. No pure colours. Albedo stays below 0.65.
5. **Layered depth.** Foreground props (railings, tables, bench, column, lamps, trees) sit in front of the
   facades. Facades step forward and back (jetties, bays, turrets). The paved plinth gives a stage.
6. **Light tells the story.** A raking warm key sun from the side, so trim casts shadows. A weak cool sky.
   Warm amber windows (some dark), and lamps with real point lights. A dark, slightly noisy vignette backdrop
   that the scene isn't lit by. AgX tone mapping, with subtle glow at most.
7. **Camera.** A 3/4 elevated view (about 25-30° down), 50 mm, with the landmark near the upper third and
   the ground plinth fully in frame.

## The kit (`kit/dio.py`)

Import it from a build script (`sys.path.insert(0, <skill>/kit)`; `from dio import *`). Everything is
bmesh/bpy.data, so it works headless with `--factory-startup`.

| Call | What it makes |
|---|---|
| `reset()`, `seed(n)`, `coll(name)` | Clean scene, deterministic randomness, a collection |
| `palette()` → `M` | A coherent material set: plaster, stone, brick (procedural bricks + mortar), timber, paints, slate, glass (lit or unlit per window), iron, copper, paving, awning stripes, leaf, bark, poster, lamp glow. Change colours per project, not the shaders |
| `mat(name, base, base2, …)` | Your own material with the same variation, AO, ground dirt and streak system (`pattern=` brick / wood / stripes / glass / leaf) |
| `Parts(name)` | Builder that merges thousands of pieces into one mesh per element. It has a slot per material, a random `tint` per piece (shaders use it for brick-by-brick and tile-by-tile variation), metre-scale box UVs, and an angle-limited bevel in `finish(coll, bevel)` |
| `P.box / fbox / beam / cyl / sphere / slab / quad` | Primitives. `fbox(F, s0,s1, z0,z1, d0,d1)` places a box in a wall's frame (along the wall, up, outward) |
| `Face(origin, u, n)` | A wall plane. `faces()` in the example builds front/left/right faces for a footprint |
| `window(P, F, s, z, w, h, M, style, head)` | Full window assembly. styles: sash, arch, round (oculus), shop, casement. heads: cornice, keystone, pediment |
| `door(...)` | Recessed panelled door with fanlight, surround, hood and steps |
| `band`, `dentils`, `quoins` | String courses, multi-layer cornices, dentil rows, alternating corner stones |
| `timber_frame(P, F, …)` | Half-timbering: sole/head plates, posts, rail, corner braces. Returns the post positions so windows fit the bays |
| `awning(P, F, …)` | Striped canvas, scalloped valance, side cheeks, iron arms |
| `shingles(P, origin, u, v, Lu, Lv, M, …)` | Real overlapping tiles on any slope (`scallop=True` for fish-scale) |
| `gable_roof(name, C, x0,x1,y0,y1, z, rise, M, ridge='x'|'y')` | Roof underlayer, shingles both sides, ridge cap, gable walls, double bargeboards, gable timbers and a finial |
| `cone_roof(...)` | Turret cone with scalloped shingle rings and a copper finial |
| `chimney(P, …)` | Brick stack with stone cap bands and pots |
| `lamp_post`, `bench`, `railing`, `poster_column`, `tree` | Street props. Lamps include real point lights. Trees are a branching trunk plus thousands of leaf cards |
| `diorama_base(C, x0,x1,y0,y1, M, holes=[footprints])` | Rounded plinth, individual kerb stones, individual jittered paving flags (skipped under buildings) |
| `render_setup`, `world_backdrop`, `sun`, `area`, `camera`, `compositor`, `render`, `stats` | Cycles GPU/OptiX + AgX, vignette backdrop with a light-path split, key/fill/rim, camera, subtle glare, PNG out, triangle count |

## Workflow

1. **Reference first.** Get an image from the user (or their description) and write 6-10 lines: the
   building styles, roof types, the landmark, palette families, the light direction and time of day, the
   camera angle and the props. Name the 7 points above that it relies on.
2. **Plan the block.** Draw footprints on a grid (metres; storey 3-3.4 m; door 2.3-2.5 m; window
   0.8-1.0 × 1.5-1.8 m; sill about 0.9 m above the floor). Fronts face −Y and the camera sits front-left.
   Give each building its own style row: walls, trim, accent paint, roof type, roof colour.
3. **Copy `examples/old_town_corner.py`** to the project folder and replace the `house_*` functions. Keep the
   look-dev block. Build one building at a time, then run a `--preview` render and **look at the PNG**
   (Read it) after each one.
4. **Critique against the reference, in this order:** silhouette and composition → light and shadow → materials
   (value and saturation) → detail density → small defects (floating, clipping, z-fighting, gaps, edges with
   no bevel). Write down the 3 biggest problems, fix them, and re-render. Use `--cam close` to check detail
   at street level. A real pass usually takes 3-5 iterations.
5. **Final.** Render 1920×1080 at 128-200 samples, save the `.blend`, and report the triangle count.

`blender -b --factory-startup --python build.py -- --out C:/abs/path/render.png [--preview] [--cam close] [--blend C:/abs/file.blend]`
(Always use absolute output paths, because relative paths in `-b` resolve unexpectedly.)

## Lessons from building the example (each one cost a render)

- **AgX desaturates bright emission into peach.** Lit windows need a very saturated input (≈ (1, 0.16, 0.02))
  at a low strength (≈ 1), plus a Layer Weight falloff so the glass dims and reflects at grazing angles.
  Never drive window emission with noise: it reads as orange marble. Vary brightness per window with `tint`.
- **Sun behind the camera = flat image.** Rake the key from the side (example: `sun(rot_deg=(58,0,-68))`),
  keep the sky at ≈ 0.2 and the fill at ≈ 350 W. Shadows under cornices and sills are what show the detail.
- **Hide nothing important behind the biggest building.** Move the camera's azimuth until the landmark
  silhouette is clear against the backdrop.
- **Leaf cards must be small.** 3.5-6 cm cards at about 3,500 per cluster; 6-11 cm cards read as paper squares.
- **Plain plaster looks like CG.** Large-scale variation (nmix about 0.8) plus vertical streaks (`streak=0.3`) and
  AO crevices are the minimum.
- **Posters and signs:** the Brick Texture node at small size doubles as "lines of print". A cheap trick
  that reads correctly at diorama distance.
- Booleans aren't needed: windows are assemblies that stand proud of the wall (glass at the wall plane, frames
  and surrounds stacked outward). This is robust, fast, and AO plus shadows make it read as depth.
- Blender 5 API: the compositor is `scene.compositing_node_group` (a node group with a Group Output, not
  `scene.node_tree`). Mix nodes need sockets found by name *and* type (`_sock()` does this).

## Quality gate before showing anyone

- [ ] Silhouette: 3+ different roof types, one landmark, chimneys and finials on the skyline
- [ ] No bare wall: every opening fully trimmed, floor bands, corners finished
- [ ] Roofs: real tile geometry, ridge caps, bargeboards, no gaps showing the sky
- [ ] Materials: per-piece variation visible, grime at the base and under sills, no pure colours, no blown whites
- [ ] Light: shadows under trim, warm/cool contrast, some windows dark, lamps lit
- [ ] Depth: foreground props in front of the facades, plinth fully in frame
- [ ] Close-up render checked: no floating, no clipping, no z-fighting, bevels catching light
- [ ] State it honestly: "diorama render" ≠ "game-ready asset" (see below)

## Taking it into a game (Roblox etc.)

The example is a render scene (~340k triangles, procedural materials). For a game asset: build one building
per file and use fewer tiles (bigger `expo`) or bake the roof to a normal map on a plane. Bake the procedural
materials to textures (`blender` skill), keep each mesh under the engine's budget (roblox-3d-modeling: 20k
triangles per MeshPart), and export with `blender/scripts/export_roblox_fbx.py`. Kerb and paving stones
should become a texture on a simple plane.
