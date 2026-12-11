---
name: blender
description: Working in Blender — driving it headlessly with Python (bpy/bmesh) to model, modify, clean up, UV, bake, render and export, and guiding the user through doing things by hand in the Blender UI. Includes tested scripts for a mesh health report, multi-angle preview renders, and FBX export. Use this whenever the user mentions Blender, a .blend/.fbx/.obj/.glb file, or wants a 3D model made, fixed, reduced, unwrapped, textured, rendered or converted — including "make me a low-poly X", "why does my model look wrong", "how do I do X in Blender", and any Blender Python or add-on scripting — even if they don't say "Blender" but the task needs a real mesh rather than Roblox parts.
---

# Blender

You can run Blender without its window and script everything, but you cannot see the result unless you render it. The whole skill is one loop: **script → run headless → report + preview render → look → fix**. Skipping the look is how a model ships inside-out, 100× too big, or lying on its side.

## Finding and running Blender

Find the executable once per session: `blender` on PATH, else `C:\Program Files\Blender Foundation\Blender <version>\blender.exe` (Windows), `/Applications/Blender.app/Contents/MacOS/Blender` (macOS). If it isn't installed, say so and offer to write the script for the user to run, or steps to do by hand.

```
blender --background [file.blend] --python script.py -- [your args]
```

- `--background` (`-b`) runs with no window. Arguments after the bare `--` are yours; read them from `sys.argv[sys.argv.index("--") + 1:]`.
- Add `--factory-startup` when creating from scratch so the user's add-ons and startup file can't change the result.
- A new session contains a default cube, light and camera. Remove them before building.
- A Python error does not always produce a non-zero exit code. Read the output for `Traceback`/`Error`, and print a clear marker line at the end of your script so success is unambiguous.
- Check `bpy.app.version` rather than assuming. The Python API changes between releases (operator names, engine identifiers, removed properties). When a call fails with "no attribute" or an unknown keyword, inspect what exists (`dir(bpy.ops.wm)`, `op.get_rna_type().properties.keys()`) instead of guessing a second time.
- Blender bundles its own Python (`<blender dir>/<version>/python/bin/python`), useful when the machine has no system Python. `pip` packages are not available inside it by default — stick to `bpy`, `bmesh`, `mathutils` and the standard library.
- On Windows, keep working paths short; paths over ~260 characters fail to open.

## Bundled scripts

In `scripts/` next to this file. All take the model as the first argument after `--` (`.blend`, `.fbx`, `.glb/.gltf`, `.obj`, `.stl`) or use the `.blend` opened on the command line. None of them saves over the source file.

| Script | Use |
|---|---|
| `mesh_report.py -- model.fbx [--tri-limit 20000]` | JSON per mesh: triangles after modifiers, dimensions, unapplied transforms, UV maps, vertex colours, materials, n-gons, non-manifold edges, plus plain-language warnings |
| `render_preview.py -- model.blend --out dir [--views front,back,side,top,left,low] [--wire] [--matcap] [--engine workbench\|eevee\|cycles] [--size 768]` | PNG per view with an auto-framed camera. Read the PNGs to actually see the model. `--wire` shows topology, `--matcap` shows form without materials |
| `export_roblox_fbx.py -- --out model.fbx [--objects A,B] [--scale 1] [--anim] [--official] [--custom-props]` | FBX export with modifiers applied, triangulated, transforms applied, vertex colours stripped. **Default = legacy mode** (what existing projects use). **`--official`** = Roblox's documented settings (FBX Unit Scale, forward Z, embedded textures, custom properties); it turns the model 180° compared with legacy, so use it for **new projects only** and record the mode in the project's CLAUDE.md. See roblox-3d-modeling for the Roblox side |

Run the report and a preview after every meaningful change, not only at the end.

## Writing bpy scripts

- **Prefer data over operators.** `bpy.ops.*` depends on context (active object, mode, selection, sometimes a 3D viewport that doesn't exist in background mode) and fails with "context is incorrect". Building through `bpy.data` and `bmesh` works everywhere and is faster:

```python
import bpy, bmesh

mesh = bpy.data.meshes.new("Crate")
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.04, segments=1, affect="EDGES")
bm.to_mesh(mesh)
bm.free()

obj = bpy.data.objects.new("Crate", mesh)
bpy.context.scene.collection.objects.link(obj)
```

- When an operator is the only way (join, apply transforms, some unwraps, exporters), set it up explicitly: deselect all, select the targets, set `view_layer.objects.active`, be in the right mode. If it still complains about context, use `with bpy.context.temp_override(...)`.
- After changing transforms through data, call `bpy.context.view_layer.update()` before reading `matrix_world` or `dimensions`.
- Modifiers are the cheap way to get quality: Bevel (rounded edges catch light), Mirror (model half), Array, Solidify, Decimate (reduce triangles), Subdivision (then check the count), Weighted Normal (clean shading on hard-surface models). Read final geometry through the evaluated object: `obj.evaluated_get(depsgraph).to_mesh()`.
- Smooth vs flat shading is per face (`polygon.use_smooth`). Low-poly stylised models are usually flat-shaded; smooth models need enough geometry or sharp edges marked, otherwise shading looks smeared.
- Name everything — objects, meshes, materials. Names survive export and become instance names in the game engine.
- Save your working file with `bpy.ops.wm.save_as_mainfile(filepath=...)` to a new path; don't overwrite a user's `.blend` without asking. Keep the generating script too: re-running an edited script is more reliable than patching a mesh.

## Conventions that cause most mistakes

- **Axes**: Blender is Z-up, with −Y as "front". Most game engines are Y-up; exporters convert, but a model built facing the wrong way still arrives facing the wrong way. Build characters and props facing −Y.
- **Units**: 1 Blender unit is 1 metre by default. Decide the real size first and check `dimensions` in the report.
- **Origin**: the object origin becomes the pivot in the engine. Put it where the thing should rotate or sit — base centre for props and buildings, grip for a held tool.
- **Applied transforms**: object scale and rotation should be (1,1,1) and (0,0,0) before export, or sizes, bevels, and normals come out wrong. The report flags this.
- **Normals**: faces must point outward. Inside-out faces render black or invisible in engines that cull backfaces. Fix with `bmesh.ops.recalc_face_normals(bm, faces=bm.faces)`; negative object scale flips them again.
- **Triangle budget**: decide it up front for game assets (see roblox-3d-modeling). Count triangles, not faces.

## UVs, materials, textures

- A mesh needs a UV map before any image texture can apply. Quick automatic options: Smart UV Project for hard-surface props, cube/cylinder projection for simple shapes; marked seams + Unwrap gives the best result for organic shapes. Leave a margin between islands so texture filtering doesn't bleed.
- For stylised game assets, a **palette texture** is the cheapest route: a small image of colour swatches, with each face's UVs collapsed onto the swatch it should take. One material, one tiny texture, any number of colours.
- Blender's procedural shader nodes do not export. Anything procedural must be **baked** to image textures (Cycles, Bake panel or `bpy.ops.object.bake`) — base colour, normal, roughness, metallic — onto a UV-unwrapped mesh with an image node selected as the bake target.
- Several materials on one object usually become several draw calls or several separate meshes in an engine. Bake down to one material when the target wants a single texture set.

## Rendering

- Workbench is instant and good enough to check shape; EEVEE for a nicer look; Cycles (CPU works anywhere, slowly) for final stills and for baking.
- A render needs a camera and, outside Workbench, light. The preview script adds both; for a deliberate beauty shot, set up a three-point light or an HDRI world and a camera with a 50–85 mm lens.
- Thumbnails/icons: transparent background via `scene.render.film_transparent = True`, PNG RGBA, square resolution.
- Animation renders go out as image sequences, then are encoded; a crash mid-render then loses nothing.

## Helping the user work in the UI

When the user is doing it by hand, give steps for their Blender version with the exact menu path and the shortcut, one action per step, and say what they should see afterwards. Ask which version they have if a step differs between versions. The essentials people get stuck on:

- Tab switches Object/Edit mode; 1/2/3 select vertex/edge/face. G/R/S move/rotate/scale, then X/Y/Z to lock an axis, then a number.
- Ctrl+A → apply transforms. Shift+N → recalculate normals outside (Edit mode, all selected). M → merge (by distance removes doubled vertices). Ctrl+R → loop cut. E → extrude. I → inset. Ctrl+B → bevel.
- Overlays → Face Orientation shows flipped faces in red. Overlays → Statistics shows triangle counts.
- Most "it looks wrong" problems are one of: unapplied scale, flipped normals, doubled vertices, a missing UV map, or a modifier that hasn't been applied.

If they send a file, run the report and a preview on it before advising; diagnose from what's in the file, not from the description.
