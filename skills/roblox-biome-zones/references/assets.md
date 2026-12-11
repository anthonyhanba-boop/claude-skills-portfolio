# Assets: props in Blender, textures in Python, getting both into Studio

## Contents
1. Prop pack (headless Blender, studded voxels)
2. Textures (biome_textures.py)
3. Uploading images and getting image ids
4. Importing the prop pack into Studio
5. Budgets

## 1. Prop pack

**NEEDS BLENDER to work** (4.x or 5.x). If `Blender --version` fails, stop and tell the user to install Blender.

```bash
cp scripts/blender/new_biome_props.py <work>/mesa_props.py     # one script per biome, next to voxel_kit.py or with sys.path set
blender -b --factory-startup --python <work>/mesa_props.py -- <out_dir> <skill>/assets/stud_atlas.png Mesa_Assets
```
Blender on macOS: `/Applications/Blender.app/Contents/MacOS/Blender`. The script imports `voxel_kit` from its own folder,
so copy `voxel_kit.py` next to it (or append the skill's `scripts/blender` to `sys.path`).

Output: `Mesa_Assets.glb` (one mesh per prop, named after the SPECS keys), `mesa_assets_stats.json` (tris and size in
studs), `mesa_assets_preview.png`. **Look at the preview** before importing: silhouettes readable, nothing floating,
colours bright. (The preview renders paler than Roblox does; judge shapes, not saturation.)

How the look works (keep it, every zone uses it):
- 1 voxel = 1 stud (`G(1, seed)`); big scenery uses `G(2, seed)` so a 40-voxel mountain is 80 studs with half the tris.
- Only exposed faces become quads. Top faces use the stud half of `stud_atlas.png` (256 x 128: left = stud, right =
  plain bevelled cell), sides use the plain half, so every block is a brick with a stud on top.
- Colour is vertex colour (pre-boosted by 1/0.82) x atlas. In Studio the MeshPart Color must be white.
- Per-voxel brightness jitter +-5%, 4-tone palettes [under, main, lit, top] via `shade()`, darker undersides.
- Origin bottom-centre, so a prop placed at ground height + Size.Y/2 sits on the ground.
- Design originals: never copy a specific existing character or creature from a reference (The Sift's refs had blue
  cube critters; they were left out).

Helpers in `voxel_kit.py`: `G.put / box / blob / drop`, `shade(pal)`, `trunk(g, h)`, `H("hex")`, `vnoise`,
`heightmap_mountain(seed, n, peak, peaks, bands, cap)`, `finish(specs, out_dir, pack)` (export + stats + preview, raises
on any prop over 20,000 tris). The examples folder has three full packs to copy shapes from: `taiga_props.py` (spruces,
ice spikes, cabin), `sift_assets.py` (fantasy trees, coral spires, arches, ground cover) and `deep_mountains.py`
(noise-heightmap mountains). Those three still take `<out_dir> <atlas.png>` and are standalone.

Names matter: the dress script picks props by name (`Tree`, `Tree_Big`, `Bush`, ...). Keep one name per prop and list
the same names in `dress_zone.lua`.

## 2. Textures

```bash
python3 scripts/textures/biome_textures.py scripts/textures/specs/mesa.json <out_dir>          # add --shade once per game
```
Copy `specs/sift.json` or `specs/meadow.json` and change the colours. Spec keys:
- `cliff.palette`: 4-5 tones dark -> light for the cliff blend. Keep it LIGHT and narrow, only a little dark.
- `cliff.extras`: `[colour, count, size]` pebbles / clumps; `cliff.lip`: two floor colours for the rim's ragged lip.
- `floor.base`: floor colour (8-stud checker tile). `patches`: name -> colour for no-checker patch tiles.
- `specks`: overlay colours, count, clump size (flowers, crystals, embers...).

The rules behind it (all from user feedback):
- Cliffs, dirt, sand, rock: blended mottled noise, **never** checker squares, stripes or bands.
- Floors keep the faint 4-stud checker; patches have none.
- Never one shared tile origin: ZoneKit gives each face a random offset and lays a 56-stud shade overlay on cliffs.
- A texture tiles across one whole part, so long floors are chopped into cells (LayeredFloor) and broken up with
  world-space noise patches. An 8-stud tile with fixed accent studs on a 2000-stud floor was called "repetitive".

`examples/` holds the original generators (`natural_tex.py`, `layered_floor.py`, `snow_tex.py`, `sift_tex.py`). They
write into the game's `Lobby/textures` folder and point at the stud overlay in the user's lihfolk-stud-voxel skill;
`biome_textures.py` does the same work with paths inside this skill.

## 3. Uploading images

Upload each PNG (Studio MCP `upload_image`, or Asset Manager / Creator Hub). An upload usually returns a **decal**
id, and a decal id does not load in a `Texture.Texture`. Turn it into the image id in Studio:
```lua
local IS = game:GetService("InsertService")
local function imageId(decalId) local a = IS:LoadAsset(decalId) local t = a:FindFirstChildWhichIsA("Decal", true).Texture a:Destroy() return t end
```
Put the image ids into `build_zone.lua` CONFIG.tex. One-time per game: upload `shade_overlay.png` and set it as the
`SHADE` attribute on the ZoneKit ModuleScript.

## 4. Importing the prop pack

Import the GLB with Studio's 3D Importer (File > Import 3D), or ask the user to if the tools cannot. It arrives nested:
a model/folder with one `<Prop>_Node` per prop, each holding the MeshPart. Move the `_Node` children directly under
`ServerStorage.<Pack>` (e.g. `ServerStorage.MesaAssets`), because `K.scatterer` and `dress_zone.lua` look for
`<Pack>.<Prop>_Node.<MeshPart>`. Then for each MeshPart: Color white, Anchored, CanCollide off for foliage, Collision
Fidelity Box or Hull (landmarks only).

## 5. Budgets

- Roblox hard limit 20,000 tris per mesh; aim for props 100-2,000, landmarks 2,000-8,000, mountains under 18,000.
- Reuse a few meshes many times (instances are cheap, unique meshes are not). Tiny props: CastShadow off.
- Lights: a few hundred PointLights per zone at most, Shadows off, range ~10-20. Lights inside a mesh are blocked:
  light big pieces from outside or with Neon parts.
- The far zones stream in late; `course_shell.lua` keeps a cheap stand-in of the whole course loaded (re-run it with
  its `Z1` set to the new end).
