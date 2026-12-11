---
name: blender-texturing-baking
description: UV mapping, PBR texturing and texture baking in Blender for game assets - seam placement, texel density, padding, mirrored UVs; PBR material authoring; Cycles high-to-low baking of colour, normal (OpenGL), roughness, metallic and AO with cage/extrusion and supersampling; self-baking procedural materials; and getting the maps into Roblox SurfaceAppearance correctly. Includes a tested headless bake script. Use whenever the user wants a model unwrapped, textured, baked, given PBR materials or normal maps, asks to turn a sculpt or procedural material into game textures, or reports seams, black or blotchy bakes, inverted normal maps, blurry or stretched textures, or textures that look wrong in Roblox.
---

# UVs, PBR and baking (Blender → Roblox)

Procedural Blender materials do not export: everything a game shows must end as image textures on a UV map.
This skill is the path from "looks good in Blender" to "looks the same in Studio".

Related: `blender` (headless basics, palette-texture route for stylised props) · `blender-creature-modeling`
(the high/low meshes) · `roblox-3d-modeling` (import, SurfaceAppearance properties) · specs (sizes, map
formats, the texture-size conflict): `~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`.

## When to use
After retopology, before rigging export: whenever a mesh needs image textures, a normal map from a sculpt,
or a procedural/node material converted to maps. Simple flat-colour props: skip textures and use
`MeshPart.Color` + Material (cheaper).

## Workflow

### 1. UV unwrap
- **Seams where nobody looks**: inside the arms and legs, under the jaw, behind the ears, along the spine
  underside, at hard material borders, around the feet's soles. A seam on the face, a hero chest or a forearm
  top will show as a lighting break.
- Mark seams (Edge → Mark Seam) → **Unwrap (Angle Based / Minimum Stretch)**. Use Smart UV Project only for hard-surface
  props and debris. Check stretching (Overlays → Display Stretch, Angle): blue/green is fine, yellow/red needs another seam.
- **Texel density consistent**: equal pixels per stud across the asset (Average Islands Scale, then pack).
  Exceptions on purpose: face/head +25–50%, soles and hidden insides −50%.
- **Pack** with margin: 8 px at 1024², 16 px at 2048² (UV → Pack Islands, margin ≈ 0.008–0.01 at 1024).
  Rotate islands for fit. Keep everything inside 0–1. **One UV map only** (Roblox reads one set).
- **Mirrored/overlapping UVs** halve texture cost for symmetric creatures but: baked normals and AO on
  overlapping islands must be baked with one side offset by +1 U (move it out of 0–1 for the bake, back after),
  and any asymmetric detail (scars, writing) becomes impossible. Prefer unique UVs for hero creatures.

### 2. Author PBR (if not baking from a sculpt)
- Principled BSDF, metal/rough. Albedo has no lighting or AO baked in (AO goes in its own map or is
  multiplied subtly, ≤ 30%). Real-world albedo range: 0.04–0.8. Charcoal is about 0.04, fresh snow 0.8. Skin and flesh are 0.2–0.5.
- Metallic is binary in nature: 0 for skin/cloth/bone, 1 for bare metal. Grey values only for dirty or
  transition areas.
- Roughness carries most of the realism: wet mouths 0.15–0.3, skin 0.45–0.6, dry bone and chitin 0.3–0.5 with
  variation, rust 0.7–0.9. Never a flat value across a whole creature.
- For a horror creature: subsurface feel comes from colour (reds in thin areas: ears, fingers, lips)
  because Roblox has no SSS. Bake that into albedo.

### 3. Bake (Cycles)
Tested script: `scripts/bake_maps.py` (Blender 5.2, GPU).

```
blender -b creature.blend --python scripts/bake_maps.py -- --low Creature_Low --high Creature_High \
  --out C:/abs/textures --size 1024 --maps color,normal,roughness,ao [--extrusion 0.02] [--ss 2] [--margin 16]
```

- Selected-to-active when `--high` is given. Omit `--high` to **self-bake** a mesh's procedural materials into images.
- Outputs `<low>_<map>.png`. Normal = tangent space **OpenGL** (R+X, G+Y, B+Z), as Roblox requires.
  Colour maps are sRGB; normal, roughness and AO are Non-Color. Metallic is baked by routing Metallic through Emission
  temporarily (Blender has no metallic pass); materials are restored afterwards.
- **Cage / extrusion**: start with extrusion ≈ 1–2% of the object size. Too small → black or missing patches
  where the high pokes outside the low. Too large → projection errors (detail from the wrong surface,
  smeared fingers). For complex areas use a real cage object (duplicate low, push out with the Displace or
  Push tool) with `use_cage`. Set `--ray` (max ray distance) when nearby parts steal each other's detail.
- Separate fingers, teeth and tongue: bake them **exploded** (move high+low pairs apart, bake, move back) or
  give each its own pair, so rays don't hit neighbours.
- `--ss 2` bakes at double resolution and downsizes. That's cheap anti-aliasing for normal-map edges.
- Margin ≥ the UV padding (16 px default, "Extend" type) so mip-maps don't pull in black.
- Curvature (for edge wear masks): bake from the high with a material that outputs Geometry → Pointiness
  through an emission shader (self-bake), or compute it in Geometry Nodes (Edge Angle → stored attribute).
  Use it to drive worn edges in albedo and roughness, then bake the final albedo again.

Verified 2026-11-08: a displaced 64×32 sphere baked onto a 24×12 smart-UV sphere at 512² (×2 supersampling)
gave correct colour, blue-dominant tangent normal, roughness, AO and metallic maps in seconds on an RTX 4060.

### 4. Check the bake
- Apply the maps to the low mesh in a fresh material and render it beside the high (`blender-lookdev-render`).
  Look for seams, swapped green channel (bumps look inverted under a side light), waviness, and black patches.
- Look at each PNG: the normal map should be mostly (128,128,255) blue. Strong purple or green casts mean a
  wrong space or swizzle.

## Best practices
- Name images and files by asset and map: `Ghoul_color.png`, `Ghoul_normal.png`. One texture set per mesh.
- Work at 2× the target resolution and downsize once, at the end.
- Keep a `textures/source/` folder with the high-res bakes and the `.blend` that made them.
- For tinting variants in Roblox (enemy variants), author the albedo near-white greyscale with colour only where it must stay,
  and tint with `SurfaceAppearance.Color`.
- Hand-paint corrections in Texture Paint mode on the baked albedo (dirt in crevices, blood, wetness around the mouth).

## Common mistakes
- No UV map, or two UV maps (the script stops. Roblox uses only the first).
- DirectX normal maps from another tool → invert the green channel before import.
- Baking colour with lighting included (use DIFFUSE with Color only, which the script does).
- Normal map saved as sRGB → wrong shading. It must be Non-Color / linear data.
- Packed channels (ORM in R/G/B): Roblox wants **separate greyscale images** for roughness and metalness.
  Unpack them before upload.
- Vertex colours left on the mesh: Roblox multiplies them into the surface (dark or tinted import). Remove them
  or let the bundled `export_roblox_fbx.py` strip them.
- Texture larger than the mesh's screen size deserves: a 2048² map on a crawler wastes memory on mobile.

## Quality standard (checklist)
- [ ] Seams hidden, no visible stretching, consistent texel density, 8–16 px padding, one UV map in 0–1
- [ ] Bake has no black patches, no skewing, no seam lines in lighting, and the normal map is OpenGL and Non-Color
- [ ] Albedo has no baked lighting; roughness varies; metallic is near-binary
- [ ] Sizes match the asset's screen size (default 1024², hero 2048² after testing)
- [ ] Rendered low+maps side by side with the high, with differences fixed

## Roblox compatibility
- SurfaceAppearance: ColorMap, NormalMap (OpenGL tangent), RoughnessMap, MetalnessMap (+ emissive mask).
  Overrides `TextureID`. `AlphaMode`: Overlay by default; use Transparency for cut-out leaves and cloth.
- Size: the docs conflict (4096 supported, 1024 UV max, 2048 for Marketplace bodies). See specs; default to 1024².
- A script can't set ColorMap at runtime: clone a template SurfaceAppearance (field note in roblox-3d-modeling).
- One material per mesh in Roblox: bake multi-material creatures into one texture set or split meshes deliberately.

## Trusted docs
- UV editing: https://docs.blender.org/manual/en/latest/modeling/meshes/uv/index.html
- Baking (Cycles): https://docs.blender.org/manual/en/latest/render/cycles/baking.html
- Principled BSDF: https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html
- Roblox SurfaceAppearance: https://create.roblox.com/docs/art/modeling/surface-appearance
- Roblox texture specs: https://create.roblox.com/docs/art/modeling/texture-specifications
