---
name: roblox-biome-zones
description: Generate new studded biome zones for a long Roblox distance course, the way the throw game's Meadow, Desert, Jungle, Cherry Grove, Snowy Taiga and later zones were made - a canyon stretch with stepped walls, layered non-repeating floors, noise-terraced plateaus, a studded voxel prop pack made in headless Blender, blended cliff textures, scattered groves and landmarks, its own lighting, HUD colours and distance lines. Use this whenever the user wants another zone, biome, area or stretch added to the throw course or map, asks for "the next zone", "a new biome like the plains/desert/taiga", props, trees or textures for a biome, to landscape or dress a zone, or to extend a throw, launch, distance or "how far" course, even if they don't say "skill" or name the tools.
compatibility: NEEDS BLENDER to work (4.x or 5.x, run headless). Also needs Python 3 with numpy and Pillow, and Roblox Studio connected through the Roblox Studio MCP with the game place open.
---

# Roblox biome zones

Builds one new biome zone at the end of a straight canyon course, matching the ten zones already shipped in the throw
game (Meadow ~420 studs, Desert 520, Jungle 660, Cherry Grove 820, Snowy Taiga 1000, Deep Dark 1180, Nether Wastes
1360, Warped Forest 1540, The End 1720, The Sift 1900). Every piece of a zone comes from a script in this skill, so a
new zone is: pick the biome, make its textures and props, run two Studio scripts, look, tune, save.

## Requirements

**NEEDS BLENDER to work.** Every zone's props are built in Blender, so without it no zone can be made.

| Requirement | Used for | Check |
|---|---|---|
| **Blender 4.x or 5.x: NEEDS BLENDER to work** | Building the prop pack (`scripts/blender/`), run headless with no window | `/Applications/Blender.app/Contents/MacOS/Blender --version` on macOS, `blender --version` elsewhere |
| Python 3 with numpy and Pillow | Making the textures (`scripts/textures/biome_textures.py`) | `python3 -c "import numpy, PIL"` |
| Roblox Studio with the Roblox Studio MCP connection | Running the build and dress scripts, importing props, uploading images, saving | `list_roblox_studios` shows the game's place |
| The game place open in Studio | The scripts extend `workspace.Areas` and the game's modules | the right place is listed |

Check all four before step 1. If Blender is missing, stop and tell the user: "This skill NEEDS BLENDER to work.
Install Blender (blender.org), then ask again." Don't build a zone without its props, and don't swap in downloaded or
Toolbox models instead.

## Files

| File | What it is |
|---|---|
| `references/zones.md` | Course coordinates, the zone table, the length rule and next z ranges, recipe cards for the 10 built biomes, new biome ideas. Read first. |
| `references/studio-build.md` | Step-by-step Studio build, verification and the traps table. Read before running anything in Studio. |
| `references/assets.md` | Blender prop packs, the texture generator, uploading images, importing the GLB, budgets. |
| `scripts/luau/ZoneKit.lua` | Canyon builder: `K.segment`, `K.openEnd`, `K.scatterer`, `K.addTheme`. |
| `scripts/luau/TerraceKit.lua` | Noise-terraced plateaus: `T.build(zone, cfg)`, `T.seat(part, filter, sink)`. |
| `scripts/luau/LayeredFloor.lua` | Non-repeating floors: `M.floors(zone)`, `M.patches(zone)`. |
| `scripts/luau/build_zone.lua` | Template: the zone's shape (theme, shell, shelves, floors, terraces). Fill CONFIG. |
| `scripts/luau/dress_zone.lua` | Template: props, groves, landmarks, lights, particles, lighting, zone list, distance lines. |
| `scripts/luau/course_shell.lua` | Cheap always-loaded stand-in of the course so long throws never show void. Re-run with the new end. |
| `scripts/blender/voxel_kit.py` + `new_biome_props.py` | Studded voxel prop builder and a starter pack (trees, bushes, rocks, ground cover, a landmark). Tested on Blender 5.2. |
| `scripts/blender/examples/` | Full packs from the game: taiga props, The Sift assets, noise mountains. |
| `scripts/textures/biome_textures.py` + `specs/*.json` | Every texture a zone needs from one palette file. |
| `assets/` | `stud_atlas.png` (prop atlas), `roblox_square_studs.png` (stud overlay), `previews/` of built packs. |

## Workflow

1. **Plan the zone.** Read `references/zones.md`. Find the current end of the course in Studio and set z0 to it; set
   the length to the previous length + ~180 (next: 11180-13260, 2080 long). Agree the biome with the user: its
   references, palette, 3-tree/2-bush/rocks/ground-cover set, 1-3 landmarks, mood and lighting. If they gave reference
   images, list what you will take from them and what you will leave out (specific characters).
2. **Textures.** Copy a spec in `scripts/textures/specs/`, set the palette, run `biome_textures.py`. Look at the PNGs.
   Upload them and get image ids (`references/assets.md` section 3).
3. **Props.** Copy `new_biome_props.py`, design the biome's props with `voxel_kit`, run it headless, look at the
   preview, fix, then import the GLB into `ServerStorage.<Zone>Assets` and flatten the `_Node` children.
4. **Shape.** Fill `build_zone.lua` CONFIG and run it in Edit mode. Capture and check the joins, floors and terraces.
5. **Dress.** Fill `dress_zone.lua` CONFIG with the pack and prop names and run it. Capture, tune counts, re-run.
6. **Course-wide.** ZoneLighting entry, ThrowZones list entry, distance lines (the dress script does these),
   `course_shell.lua` with the new `Z1`. Ask the user before touching `MAX_Z`, Strength thresholds or the luck cap.
7. **Verify and save.** Fly or throw through the zone, read the Output, `save_place` until it returns Saved, reset the
   camera to Fixed, and report what was built and what was not checked.

Do steps 2 and 3 before 4 and 5: the shape needs the texture ids and the dressing needs the props.

## The rules, and why

All of these came from the user correcting earlier zones.

| Rule | Why |
|---|---|
| Each zone is longer than the last (~+180 studs) | The user wants it to get harder and harder the farther you throw. |
| Landscape the plateaus with terraces and groves; don't wall the canyon in with mountains | "get rid of most of the mountains and landscape the zone a lot" (Warped Forest). Mountains only when the biome's references call for them, and then far out (|x| >= 225). |
| No streams or rivers unless asked | "why is there always a stream, we don't need that". Call `K.segment` without the river option. |
| Nothing spans the canyon (x -60..60) | Bridges, arches or rifts over the path block throws. Landmarks stay at |x| > 100. |
| No stepped rectangular cave walls | Rejected as "way too blocky, unnatural, repeating". Use terraces or noise mountains. |
| Cliffs, dirt, sand, rock are blended mottled noise, never checker, stripes or bands; keep it light | "make it blend around everywhere", "less dark gradients, much lighter but still a bit of dark". Floors keep their faint checker. |
| Floors must not visibly repeat | A texture tiles across a whole part; LayeredFloor chops floors into cells and adds noise patches. "Don't be sloppy." |
| Everything is studded | The whole game is a stud world: props via the stud atlas, textures via the stud overlay. |
| Follow the user's references, but design originals | Take palette, shapes and mood; never rebuild a specific existing character or creature. |
| Light big meshes from outside, or with Neon | Lights inside a mesh are blocked. |
| Don't use models or VFX from downloaded or Toolbox packs (including the LihFolk Asset Pack) without asking | The user's standing rule. Build props with voxel_kit instead. |

## Good practice from the LihFolk vault

From `Foliage Props and Scatter`, `Procedural World Generation`, `Art Budgets - Triangles Draw Calls Memory` and
`Level Design for Roblox`:
- Scatter with a minimum spacing (no overlaps), a long tail of sizes (many small, few big) and a ground-only raycast;
  cluster with noise so there are dense groves and open clearings, not an even sprinkle.
- One `Random.new(seed)` per purpose, so re-running one step does not reshuffle the others; sample `math.noise` at
  non-integer coordinates with a per-purpose offset; keep the gameplay area (the canyon floor) flat and clear.
- Cut unique meshes and materials before cutting instance counts; reuse a few props many times; no shadows on tiny
  props; foliage non-colliding.
- Give each zone one readable landmark silhouette so players know where their throw landed.

## Output checklist

Before telling the user it's done: textures uploaded and in CONFIG; prop preview looked at; zone joins the last one
cleanly; floors don't repeat; groves clump; nothing over the canyon; lighting, zone list and distance lines updated;
course shell re-run; `save_place` returned Saved; a capture or two shown to the user; what was not verified stated.
