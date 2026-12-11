---
name: blender-geometry-nodes
description: Geometry Nodes for game assets and set dressing in Blender 4.x/5.x - scattering rocks, debris, grass and props with density masks, instancing, procedural modular pieces (fences, railings, shingles, rubble, chains, cables), randomisation with seeds, realizing instances and applying for export so engines like Roblox get real meshes within triangle budgets, and building or editing node trees from Python (interface sockets, enabled-socket lookup, version-safe linking). Includes a tested gn_scatter.py. Use whenever the user mentions Geometry Nodes, procedural modeling, scattering or instancing objects, set dressing, debris or rubble fields, procedural fences or modular kits, or wants a node tree built by script.
---

# Geometry Nodes for game assets

GN is the fastest way to produce *variety with control*: hundreds of rocks placed believably, a railing
that adapts to any length, debris after a wall breaks. But engines don't run Blender's node trees. Everything
you ship must be **realized and applied** into a normal mesh within budget.

Related: `blender` (headless loop, mesh report, export) · `blender-diorama` (its kit builds shingles, railings
and paving with bmesh; GN is the alternative when you want live, tweakable variation) · specs
(`~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`).

## When to use
- Scatter and set dressing: rocks, rubble, grass clumps, bones and debris on a floor, ivy on walls.
- Parametric pieces: fences, railings, chains, cables, stairs, roof tiles, wall-damage chunks.
- Variation from one asset: 10 rock variants from one rock with random deformation and scale.
Don't use GN for one-off unique sculpted assets or for anything that must stay a live system in-engine.

## Workflow

### 1. Design the system on paper
Inputs (surface, instance collection, density, seed), controls (min distance, scale range, tilt, masks) and the
output you'll export (one merged mesh per chunk, or per-instance objects).

### 2. Scatter recipe (the core pattern)
`Group Input (surface)` → **Distribute Points on Faces** (Random for speed and density control; Poisson Disk
with *Distance Min* for no-overlap placement) → **Instance on Points** (Instance = Object/Collection Info,
"As Instance"/"Pick Instance" for variants) → **Rotate Instances** with **Random Value (vector)** for tilt and spin →
**Scale** from **Random Value (float)** → **Join Geometry** with the surface → Group Output.
- **Density mask**: Named Attribute (a vertex group or painted attribute) × density → Density input. Paint
  weight where debris gathers: wall bases, corners, under broken areas. Uniform scatter looks fake.
- **Align**: link Distribute's *Rotation* to Instance on Points for slope-aligned rocks. Leave it unlinked for upright trees and posts.
- **Clumping**: distribute a few "parent" points, then a second distribute around them (or use Geometry Proximity / Sample Nearest) for natural clusters.
- **Avoid zones**: delete points by a mask or by proximity to paths and doors (Geometry Proximity → Compare → Delete Geometry).

### 3. Parametric pieces
- **Curve-based kits** (fence, railing, cable): Curve → Resample Curve (by length = post spacing) → Instance
  posts on points; rails = Curve to Mesh with a profile curve; Set Curve Tilt / Radius for sag and twist.
- **Rows** (shingles, planks, bricks): Grid or Mesh Line → Instance on Points with an offset on every other row
  (Index → Modulo → Switch) → Random Value for small rotation and height jitter. Real overlap sells shingles.
- **Destruction debris**: a wall mesh → Mesh to Points (faces) or a Voronoi-based fracture (pre-fractured
  with Cell Fracture-style chunks made offline) → scatter chunks at the wall base with a density mask.
  For in-game destruction in Roblox, export the chunks as separate meshes and animate or simulate them there.

### 4. Build from Python (Blender 5.x API)
```python
ng = bpy.data.node_groups.new("Scatter", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT",  socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
dist = ng.nodes.new("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
mod = obj.modifiers.new("GN", "NODES"); mod.node_group = ng
```
- Many nodes have **same-named sockets that are enabled only for one mode/data type** (Random Value's Min/Max
  for FLOAT vs FLOAT_VECTOR, Distribute's Density vs Density Max). Look sockets up by name **and** `enabled`
  **and** `type`. `gn_scatter.py`'s `sock()` does this and prints the available sockets when a name is wrong.
- API drift: check with `dir(node)`, `[s.name for s in node.inputs]`, and
  `bpy.types.GeometryNodeX.bl_rna.properties.keys()` before guessing. Group interfaces moved from
  `ng.inputs.new` (≤3.x) to `ng.interface.new_socket` (4.0+). Modifier inputs are set by identifier:
  `mod["Socket_2"] = value` (read `ng.interface.items_tree` for the identifiers).
- Node names: `GeometryNodeInstanceOnPoints`, `GeometryNodeRotateInstances`, `GeometryNodeRealizeInstances`,
  `GeometryNodeObjectInfo`, `GeometryNodeInputNamedAttribute`, `FunctionNodeRandomValue`, `ShaderNodeMath`
  (works in GN), `GeometryNodeJoinGeometry`, `GeometryNodeCurveToMesh`, `GeometryNodeResampleCurve`.

### 5. Tested script
```
blender -b scene.blend --python scripts/gn_scatter.py -- --target Ground --instance Rock \
   --density 6 --mask Path --align --tilt 15 [--apply] [--only-instances] [--save C:/abs/out.blend]
```
Prints `SCATTER STATS` with live instances or realized triangles, and warns above 20,000 triangles. Verified 2026-11-08
(Blender 5.2.2): 196 rocks via a gradient mask; applied mesh 4,720 tris (800 surface + 196×20); density 40
produced 51,180 tris and the over-limit warning; the render showed density rising along the mask.

### 6. Realize, apply, export
- Add **Realize Instances** at the end, then convert: `bpy.data.meshes.new_from_object(obj.evaluated_get(dg))`
  (what the script does) or Object → Apply → Visual Geometry to Mesh in the UI.
- Split big scatters into **chunks** (grid cells of 32–64 studs) so each stays under 20k tris and streams and culls well.
- Materials carry through realize (instance materials are kept). Then UV and bake if they're procedural
  (`blender-texturing-baking`), and export with the blender skill's `export_roblox_fbx.py`.

## Best practices
- Expose the key controls (density, seed, scale range) as group inputs so variants are one value change.
- Fix the seed per placement you like and write it down. Random every run = unreproducible.
- Use low-poly instance meshes: the instance's tris × count is your cost. A 20-tri rock ×500 = 10k.
- Preview with instances (fast) and realize only for export.
- Keep scattered decoration `CanCollide = false` in Roblox and give walkable areas simple collision parts.

## Common mistakes
- Exporting without Realize Instances: instances vanish or export as empties.
- Uniform density with no mask: reads as procedural noise, not a place.
- Instances intersecting walls and each other: add a proximity delete and Poisson min distance.
- Silent mis-links from same-named disabled sockets when scripting. Always check `enabled`.
- One giant merged mesh over the triangle limit, or so big it never culls.

## Quality standard (checklist)
- [ ] Placement is motivated (masks follow where things would gather), with no floating or deep intersections
- [ ] Scale and rotation variation subtle enough to stay believable (scale ±30%, tilt ≤15° for rocks)
- [ ] Seed recorded; controls exposed
- [ ] Realized output chunked, each chunk under 20k tris, materials correct
- [ ] Render or Studio capture checked at the gameplay camera

## Roblox compatibility
- Roblox imports meshes only: realize and apply first. Each chunk = one MeshPart, one material.
- Many identical small props are often better as **separate copies of one uploaded mesh** (Roblox instances
  them efficiently) than as one huge merged mesh. Merge only when they never move and are always seen together.
- Decoration: `CanCollide/CanQuery/CanTouch = false`, `CastShadow` off for tiny pieces, `RenderFidelity Automatic`.

## Trusted docs
- Geometry Nodes: https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html
- Distribute Points on Faces: https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/point/distribute_points_on_faces.html
- Instances: https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/instances.html
- Python API (node groups): https://docs.blender.org/api/current/bpy.types.GeometryNodeTree.html
- Roblox mesh specs: https://create.roblox.com/docs/art/modeling/specifications
