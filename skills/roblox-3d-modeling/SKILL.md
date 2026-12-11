---
name: roblox-3d-modeling
description: Making custom 3D meshes for Roblox and getting them from Blender into Studio correctly — triangle and texture budgets, scale and orientation, pivots, UVs and SurfaceAppearance/PBR textures, FBX export settings, the 3D Importer, collision and render fidelity, tools/accessories/props, and fixing import problems. Use this whenever the user wants a custom model, mesh, MeshPart, weapon, pet, prop, vehicle, building piece or accessory that parts alone can't do well, mentions importing/exporting between Blender and Roblox, or reports a mesh that is invisible, black, inside-out, the wrong size, rotated, too dark, missing textures, or has broken collisions.
---

# 3D modelling for Roblox

Parts are fast to build with and cheap, but anything curved, organic or detailed needs a mesh. The mesh itself is made in Blender — read the **blender** skill for the scripting loop and its bundled scripts — and this skill covers what Roblox needs from it. For building with parts and scene layout, see roblox-building; for rigs and animation, roblox-rigging-animation.

## Choose the route first

| Need | Route |
|---|---|
| Blocky structure, map layout | Parts (roblox-building) |
| Quick prop that only has to look plausible | Studio's generation tools or a marketplace asset, when available |
| A specific shape, a consistent art style, a hero asset (weapon, pet, vehicle, character) | Model it in Blender |
| Geometry that changes at runtime | `EditableMesh` (advanced; check current API and publishing limits) |

Parts or Studio generation only suit blocky or cute props (simple pets, crates). Anything with organic shape or detail (creatures, hero props, characters) goes through Blender with the reference-match loop below; it also scales to batches (40 models from 40 reference images in about half an hour has been reported this way).

## Reference-match loop (default for any model from a picture)

Never model a non-trivial asset from a text description alone. Get or make a reference image first (the user's image, a screenshot, or one the user generates; Claude cannot generate images itself).

1. Save the reference into the project (`refs/<asset>.png`) and study it: silhouette, proportions (measure in pixels: head-to-body ratio, limb length), and sample its real colours from pixels (Pillow) instead of guessing hex values.
2. Write the build as a Python `bpy` script in the project (`build_<asset>.py`), not as one-off console commands, so it can be rerun after each fix.
3. Render from the same angle as the reference (orthographic front/side plus the reference's view) and put the render beside the reference in one image.
4. List concrete differences (wrong ratio, missing part, colour off) and fix the script; repeat until a side-by-side shows no obvious mismatch. Then do micro details.
5. Bake/apply materials, run the mesh health check (blender skill), export, import, and compare again in Studio at the player's real camera distance.

Show the final side-by-side to the user, not just the Studio screenshot.

When the user gives a picture, run this loop through the `make-model` skill (fwjelaa's kit: `kit/run.py` build, compare, bake, export, auto-upload), which automates every step above.

## Budgets

- **Triangles**: a single mesh must be under 20,000 triangles to import. That is a ceiling, not a target. Typical stylised targets: small prop 100–500, weapon/tool 500–2,000, pet 1,000–3,000, vehicle or hero prop 3,000–8,000. Anything that appears many times at once should sit at the low end.
- **Textures**: 1024×1024 per map is the safe working size; use 256–512 for small props. Power-of-two sizes.
- **One texture set per MeshPart.** A MeshPart shows one colour texture (or one SurfaceAppearance). A Blender object with several materials imports as several MeshParts, each with its own draw call. For a game asset, bake to one material or use a palette texture (see blender skill) unless parts of it need separate colours or materials set from scripts.
- Fewer, larger meshes render cheaper than many tiny ones, but anything that must move, be recoloured or be hidden independently must be its own mesh.

## Scale, facing, pivot

- 1 stud ≈ 0.28 m, and a character is about 5 studs tall. Simplest convention: **model so 1 Blender unit means 1 stud**, and confirm on import. Compare the report's `dimensions` with the sizes in roblox-building's scale table.
- Import scale is where most size surprises come from, because the FBX unit and the importer's unit setting both apply. Don't trust a rule of thumb: after the first import, read the MeshPart's `Size` and compare it with what you expected. If it's off by a clean factor (100×, 0.01×, ~3.57×), correct it with the importer's scale/unit setting or the export script's `--scale`, then reuse that setting for every asset in the project.
- Roblox is Y-up with −Z as a part's front (`CFrame.LookVector`). Build in Blender facing −Y, Z up; the FBX exporter converts. Check the facing after import — tools, vehicles and anything using LookVector depend on it.
- The Blender object origin becomes the MeshPart's pivot. Base centre for props that sit on the ground, the grip point for held items, the hinge for doors.

## Mesh requirements

- Outward-facing normals. Roblox culls backfaces, so flipped faces are invisible from outside. Thin things seen from both sides (leaves, cloth, capes) need real two-sided geometry or the MeshPart's `DoubleSided` property.
- Scale and rotation applied; no stray vertices; doubles merged.
- Remove vertex colours unless you want them: Roblox multiplies vertex colour into the surface, and stray colour data is the usual reason a mesh imports dark or oddly tinted.
- Triangulate on export so shading matches the preview.
- Flat-shaded low-poly or properly smoothed with sharp edges — check with a preview render, because Roblox uses the normals you export.
- One UV map, islands inside 0–1.

## Textures and SurfaceAppearance

- Simple: one colour image on `MeshPart.TextureID`. `MeshPart.Color` tints it, which makes palette swaps free.
- PBR: a `SurfaceAppearance` child with `ColorMap`, `NormalMap`, `RoughnessMap`, `MetalnessMap`. Normal maps must be tangent-space in **OpenGL (Y+)** format — Blender bakes this by default. Roughness and metalness are separate greyscale images.
- Transparency comes from the colour map's alpha and the `AlphaMode` setting; use it sparingly, transparent surfaces sort poorly and cost more.
- Procedural Blender materials don't transfer. Bake them.
- For a plain single-colour mesh, skip textures entirely: set `Color` and `Material` on the MeshPart.

## Export

Use the bundled exporter in the blender skill — it applies modifiers, triangulates, applies transforms, strips vertex colours and skips leaf bones:

```
blender --background model.blend --python <blender skill>/scripts/export_roblox_fbx.py -- --out model.fbx
```

Before exporting, run `mesh_report.py` (triangle count, warnings) and `render_preview.py` and look at the images. Fix what the report flags; most import problems are visible there first.

Naming carries through: object names become instance names. Empties parented to a mesh export too — the importer turns objects whose names end in `_Att` into Attachments, which is the clean way to mark grip points, muzzle positions and effect anchors from Blender.

## Getting it into Studio

Importing a local file is a step in Studio's own UI — **File → Import 3D** (the 3D Importer), which accepts `.fbx`, `.gltf/.glb` and `.obj` — and uploads the mesh as an asset owned by the user or group. The Studio tools available to you can insert existing assets and generate meshes, but may not be able to upload a local file; check the tool list, and if there's no upload route, give the user the file path and the importer settings to use, then continue once it's in the place. Importer settings worth stating explicitly:

- Import as a single model or separate meshes, depending on whether pieces must move independently.
- Scale unit, per the check above.
- Whether to anchor, and whether to insert into Workspace or just upload.

After import, set these on each MeshPart (through script or the Properties panel):

- `CollisionFidelity`: `Box` for small props and decoration, `Hull` for most solid objects, `PreciseConvexDecomposition` only for things players walk inside or on with concave shapes (it is the expensive one). For large walkable models, invisible simple parts as colliders with the mesh set `CanCollide = false` is cheaper and more predictable.
- `RenderFidelity`: `Automatic` so distant meshes drop detail; `Precise` only for hero assets seen up close.
- `Anchored`, `CanCollide`, `CanTouch`, `CanQuery`, `CastShadow` as for parts — decoration shouldn't collide, be queried or cast shadows.
- Group into a `Model` with a `PrimaryPart`, name it, and store reusable assets in `ReplicatedStorage` or `ServerStorage` rather than leaving copies in Workspace.

## Tools and accessories

- **Tool**: the held part must be named `Handle`. The character grips at the Handle's pivot adjusted by the Tool's `Grip` properties, so put the Blender origin at the grip and model the item pointing along the correct axis; fine-tune `Grip` after a playtest rather than re-exporting. Weld extra parts to the Handle with `WeldConstraint`s and leave them unanchored and massless.
- **Accessory**: a `Handle` MeshPart containing an Attachment whose name matches a character attachment (`HatAttachment`, `HairAttachment`, `FaceFrontAttachment`, `BodyBackAttachment`, `WaistCenterAttachment`, …). Position comes from lining those two attachments up.
- Layered clothing and avatar bodies have strict cage and naming requirements; read the current Roblox avatar documentation before attempting them.

## When the import looks wrong

| Symptom | Likely cause |
|---|---|
| Invisible, or visible only from inside | Flipped normals, or negative scale applied late |
| Black or very dark | Vertex colours, or inverted normals |
| Huge / tiny | Unit mismatch — fix once with scale setting |
| Lying on its side or backwards | Unapplied rotation, or built facing the wrong axis |
| Faceted where it should be smooth (or the reverse) | Shading/normals not as intended at export |
| Texture missing or scrambled | No UV map, multiple UV maps, or texture not uploaded/assigned |
| Texture seams or bleeding | UV islands too close together; add margin |
| Comes in as many pieces | Multiple objects or multiple materials in the file |
| Players fall through or float | `CollisionFidelity` unsuitable; check with collision geometry shown in Studio |
| Import refused | Over the triangle limit, or mesh too large in extent |

## Field notes from real projects

From Pell Hollow and MECH//RISE (October 2026):

- **There is no script route for uploading a local mesh.** `AssetService:CreateAssetAsync` is not available from the Studio MCP. Meshes go in through Home → Import 3D by computer use (request `robloxstudiobeta.exe` plus File Explorer). Do it yourself rather than handing it to the user, unless they need the mouse.
- **Axes:** the importer maps Blender (x, y, z) to Roblox (-x, z, y). Check facing on the first import and bake any yaw fix into the export script, not into hand rotation in Studio.
- **Scale:** one project's pipeline imports at 0.01 with target sizes kept in a `sizes.txt`. Settle the scale once per project and write it in that project's CLAUDE.md.
- **Skinned meshes** come in without vertex colours. Set `SurfaceAppearance.AlphaMode` back to `Overlay`. A script can't set `ColorMap`, so clone a template SurfaceAppearance that already has it.
- **Images:** the MCP `upload_image` takes http URLs only. Serve the folder with `python -m http.server` bound to 127.0.0.1 and pass that URL.
- New uploads can take a minute or two before they render. Wait before judging an import broken.

## Verify

In Studio: `inspect_instance` the MeshPart for `Size`, pivot and fidelity settings; take a `screen_capture` next to a character for scale; playtest collisions and, for tools, the grip. If you could not see the imported result yourself, say so and list what the user should check.
