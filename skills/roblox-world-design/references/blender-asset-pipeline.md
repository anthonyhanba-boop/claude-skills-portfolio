# Blender asset pipeline for Roblox environments

Use `blender-diorama` (kit `~/.claude/skills/blender-diorama/kit/dio.py`) for architecture, `blender-forest` for
trees, `blender-hard-surface-props` for props, `blender-texturing-baking` for maps, then `roblox-3d-modeling`
for import specifics (triangle limits, scale, pivots, SurfaceAppearance). This file is the environment-specific
layer on top.

## What to make in Blender vs Studio
- **Blender:** hero landmarks, architecture kits, rock/cliff hero meshes, trees and foliage clumps, organic or
  curved shapes, anything that would be dozens of parts.
- **Studio:** composition and set dressing, terrain, simple blocky shapes in stylized maps, lighting, effects.
  Top showcase builders model in Blender but compose and dress in Studio.

## Modular kit rules
- Pick one grid and keep it: e.g. 5 studs (curriculum) or 7.5 (Modern City kit). Every piece's size is a
  multiple of the smallest piece. Snap rotations to 90° (or 45° where the kit says).
- Consistent pivot per piece: where it attaches (bottom-front corner for walls, bottom for floor props, back for
  wall-mounted props). Move one piece at a time when assembling (multi-select averages pivots).
- Split big pieces into children (Wall, UpperTrim, LowerTrim) under one Model for material breakup.
- Kit list for a building language: wall plain/window/door, corner in/out, floor, stairs, roof pieces (ridge,
  edge, corner, dormer), trims, supports/columns, railings, 2-3 hero variants. Design so permutations hide repetition.

## Textures
- **Trim sheets** (square, ≤1024): rows of simple tileable details (moldings, planks, panels) shared by kit
  pieces and props; no contextual details that reveal repetition.
- **Tileables** (≤1024, seamless): natural materials; sparse, evenly distributed distinctive features.
- Maps: albedo/color, normal, roughness, metalness. Consistent texel density across the kit.
- Prefer MaterialVariants for large surfaces (cheap, instance well) and SurfaceAppearance for unique hero meshes.
- Bake detail (AO, edge wear, normal from high-poly) into maps rather than geometry where the camera won't see
  silhouettes.

## Geometry and topology
- Silhouette-relevant bevels only; flat-shaded/hard edges where the style wants it, weighted normals for
  chamfered hard surfaces.
- Triangle budget by camera distance: hero landmarks can be richer, repeated props lean. Stay within Roblox
  per-mesh limits (see `gamedev-skill-library` specs file).
- Rocks: a family of 5-8 hero rocks plus small fillers, sculpted with consistent strata direction; reuse with
  rotation/scale; embed bases into terrain.
- Separate collision thinking: design simple shapes the Box/Hull collision will match, or supply a simple
  collision mesh.

## Export and import
- Scale: confirm Blender→Roblox unit mapping in `roblox-3d-modeling` before exporting; check against a 5-stud
  avatar after import.
- Apply transforms, set origins to the kit pivot, name meshes like the Studio hierarchy.
- FBX/OBJ/glTF via the 3D Importer (`File > Import 3D` - a computer-use step; MCP cannot set MeshId directly
  **[measured in make-map]**). Upload once and reuse the asset IDs.
- After import: check normals (no black/inside-out faces), materials, collision fidelity, render fidelity,
  shadows, and pivot.

## Review loop
Render the asset in Blender (product shot + play-camera distance), import, capture in Studio under the map's
real lighting, compare against the reference and against neighbouring assets for style/texel match, fix.
