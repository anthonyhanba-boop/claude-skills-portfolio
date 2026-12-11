---
name: blender-hard-surface-props
description: Hard-surface and prop modeling in Blender 5.x for Roblox games - crates, barrels, lockers, consoles, terminals, machines, generators, doors, vending machines, furniture, the mechanical parts of weapons and modular wall/floor kits - designed function-first with panel layouts that follow how the object is built, clean bevels (angle-limited Bevel + Weighted Normal), clean booleans, support loops vs bevels vs baked detail, mirror/array/screw modifiers, stud-grid modular kits, trim sheets and atlases, triangle budgets, collision proxies, LODs and export. Includes a tested prop_kit.py that builds and renders four reference props. Use whenever the user wants a prop, machine, container, furniture, door, terminal or modular kit modeled, or says a model looks blocky, primitive, greebled, faceted, smudgy-shaded or AI-made.
---

# Hard-surface props for Roblox

## Purpose
Make man-made objects that read as **built**, not assembled from primitives: every edge, seam, panel and fastener
exists because of how the real thing is manufactured, opened or maintained. Results should hold up at the player's
camera distance, with smooth shading, crisp edges and a triangle count that fits the Roblox budget.

## Required knowledge
- The headless bpy/bmesh loop and the mesh report and preview scripts in the **blender** skill.
- Roblox limits and FBX settings in `~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`. The
  key ones: 20,000 triangles per mesh, one material per MeshPart, and one UV set.
- Budgets, scale (1 stud ≈ 0.28 m), pivots, collision fidelity and import in **roblox-3d-modeling**.
- UVs, trim sheets and baking in **blender-texturing-baking**. Buildings and streets are in **blender-diorama**.

## When to use
Any non-organic asset: containers, furniture, machines, consoles, lockers, doors, vents, pipes **with a job**,
lamps, vending machines, generators, vehicle body parts, the receiver and stock of a weapon (see also
professional-weapon-creator), and modular wall, floor and trim kits.

## Workflow
1. **Function brief (5 lines):** what it is, how it is made (sheet steel, cast, moulded plastic, planks), how it
   opens or is serviced, how big it is (metres and studs), and how close the player gets.
2. **Silhouette first.** Block it from 3–6 primitive volumes at the true size, and check from the gameplay camera
   that it is recognisable as a flat silhouette. Fix proportions now; detail never rescues a bad silhouette.
3. **Panel layout from construction.** Draw the seams where parts really join: the door gap, the removable service
   panel, the weld line, the plank joints, the lid chime. Fasteners go only where two parts meet. Vents go where
   heat leaves. A label plate goes where a person reads it.
4. **Model the detail into the mesh** (in order of preference):
   - **Inset + push** (`bmesh.ops.inset_region` with negative depth) for recessed panels, bezels, trays and plates.
   - **Bisect-cut grids + recess** for slot vents and grilles. This keeps clean quad loops.
   - **Separate part** only when it is a separate real part: door, handle, hinge knuckles, keys, bolts, corner
     angles, caps. Seat it on the surface it attaches to; nothing floats.
   - **Normal-baked detail** for tiny repeats (rivet rows, knurling, small text) on budget-critical assets.
5. **Edges:**
   - Add a Bevel modifier with limit **Angle 30°**, width 2–8 mm (scale to object size), segments 2–3, profile
     ~0.6, **Harden Normals on**, clamp overlap on.
   - Add a **Weighted Normal** modifier after it (Face Area, Keep Sharp).
   - Use smooth shading on all faces. In Blender 4.1+ auto-smooth is the "Smooth by Angle" modifier; this
     Bevel + Weighted Normal stack replaces it for props.
6. **Materials:** 1–3 per object, named for what they are (`Locker_Paint`, `Locker_Dark`). Prop families share one
   trim sheet or atlas so a whole kit is one texture set.
7. **Check:** run `mesh_report.py` and the 3-view render (prop_kit.py's renderer, or blender-lookdev-render's
   turntable). Read the PNGs and fix the worst problem. Repeat.
8. **Game prep:** apply the modifiers on a copy, make LODs if needed, add a collision proxy, then export with the
   blender skill's exporter (`--official` for new projects, legacy mode for existing ones).

## Implementation standards
| Item | Standard |
|---|---|
| Origin | Base centre for floor props; hinge axis for doors and lids; grip for held items |
| Transforms | Location of every part at the prop origin, rotation 0, scale 1 (prop_kit asserts this) |
| Naming | `Prop_Part` for objects (`Locker_Door`), `Prop_Material` for materials |
| Grid | Modular kits on whole-stud sizes (2/4/8 studs = 0.56/1.12/2.24 m), pivots on kit corners, snapping on |
| Triangles (after bevel) | Small prop 300–1,500 · furniture or container 1,500–5,000 · hero machine 5,000–10,000 · always < 20,000 per mesh |
| Repeats | Anything placed 20+ times sits at the low end; use one mesh with shared materials so Roblox can instance it |
| Collision | Box or Hull proxy, never the bevelled visual mesh (CanCollide off on visuals for complex props) |

### Bevels vs support loops vs baked normals
- **Bevel modifier:** the default. It gives real highlights on edges and is cheap with 2 segments. Use it on
  everything the player sees from 0–30 studs.
- **Support loops (subdivision workflow):** only for curvy high-poly sources you will bake. They're too dense for
  Roblox meshes directly.
- **Baked normals:** small details (rivets, screws, embossing, grilles at distance) when the triangle budget is
  tight. Bake high-to-low with blender-texturing-baking (OpenGL normal maps for Roblox).

### Booleans done cleanly
Keep cutters as named, hidden objects. Prefer the Exact solver. After applying:
- dissolve degenerate edges and merge by distance;
- check n-gons on curved surfaces, which give shading artefacts; triangulate those regions or add a loop;
- re-run the bevel.

For non-destructive kits, keep the booleans live and bake. Often an inset or bisect does the same job with
cleaner topology than a boolean (see the locker vents in prop_kit.py).

### Modifiers worth using
- **Mirror:** symmetric housings. Apply it before asymmetric details.
- **Array:** slats, rungs, kit runs. Realize the array for export.
- **Screw / spin (lathe):** drums, cans, knobs, lamps. Spin a profile and fill the caps (prop_kit's barrel).

## Best practices
- Make values contrast, not detail count: a dark recess in a painted panel reads further than ten greebles.
- Vary panel sizes on purpose (big/medium/small). Equal grids look procedural.
- Leave a 2–4 mm gap around doors and lids so they read as separate even without textures.
- Keep a consistent bevel width per kit so a family of props looks made by one factory.
- Model the back and underside to the level the camera sees; a slab back is fine against a wall, not in a room centre.

## Common mistakes
- Random greebles (pipes, vents, bolts with no function), which reads as AI-made instantly.
- Floating detail: a part not touching what it attaches to, or z-fighting coplanar decals.
- Unbevelled 90° edges (CG-plastic look), or huge bevels that make metal look like soap.
- Smudgy shading from n-gons on curves, or from smooth shading without Weighted Normal.
- Every bolt as a 24-segment cylinder: bevelled hardware multiplies triangles fast. The crate's first pass spent
  6.5k triangles on bolts; 8-segment, 1-segment-bevel bolts cut that to 2.5k.
- Wood grain as wavy noise (looks like sand). Stretch noise along the board so the streaks run with it.
- Over-bright test lighting hiding the panel depth. Light like blender-lookdev-render, not flat.

## Quality requirements (gate before export)
- [ ] Recognisable silhouette from the gameplay camera
- [ ] Every seam, fastener, vent and plate explained by function
- [ ] Clean shading: no pinching, no n-gon smears, highlights on the bevelled edges
- [ ] Nothing floating or intersecting by accident; gaps around moving parts
- [ ] Triangles within the class budget (evaluated after modifiers); materials ≤ 3 per mesh
- [ ] Origin, transforms, naming and scale per the table; checked against a 5-stud character for scale
- [ ] 3-view render reviewed (Read the PNG) and the biggest flaw fixed at least once

## Testing requirements
- `prop_kit.py` regression: all four props build with no traceback, print `PROP_DONE`, and assert identity
  transforms.
- For your own props: run `mesh_report.py` (no non-manifold, no flipped normals, no unapplied transforms) and a
  3-view sheet.
- In Studio: import, check size next to a character, check the collision proxy in collision view, and look at it
  from the real gameplay camera in the game's lighting.

## Tested script: `scripts/prop_kit.py`
```
blender -b --factory-startup --python scripts/prop_kit.py -- --out C:/abs/dir --prop crate|barrel|locker|console [--seed N] [--no-render]
```
It builds a reference prop with the techniques above: inset recesses, bisect-cut vent grids, a lathe with filled
caps, real separate parts, the Bevel + Weighted Normal stack, and named materials. It prints `TRIS`, `SIZE` (m and
studs) and `PROP_DONE {json}`, renders `<prop>_view0-2.png` plus `<prop>_sheet.png` (Cycles, GPU when available),
and saves `<prop>.blend`.

Results on Blender 5.2.2 / RTX 4060 (2026-11-10, evaluated triangles):

| Prop | Size | Triangles | Parts |
|---|---|---|---|
| crate | 3.7 × 3.0 × 2.5 studs | 4,720 | body 2,148, corner angles + bolts 2,572 |
| barrel (steel drum) | 2.1 × 2.1 × 3.1 studs | 4,388 | shell 3,836, bungs 552 |
| locker | 1.6 × 1.9 × 6.4 studs | 7,532 | body 504, door 5,876 (vent grids), handle 660, hinges 492 |
| console | 3.2 × 2.2 × 4.8 studs | 4,768 | body 1,852, keys 2,916 |

The locker door and console keys are the expensive parts. For props placed many times, bake the vents and keys
to a normal map on a flat door or tray, or drop key bevels to 1 segment.

**Known issues found in review (2026-11-10):**
- **Console:** the keyboard deck is open (hollow) when seen from behind and the side, and the back is a plain
  slab. Close the deck volume and give the back a real service panel before using it as a reference.
- **Console screen:** a flat emissive colour with no content texture.
- **`--seed`:** accepted but unused by all four props.
- **Export:** none of the props has been exported to or checked in Roblox Studio yet.
- **Overall:** treat the crate, drum and locker as good examples, and the console as a starting point.

## Integration with other systems
- **Textures:** blender-texturing-baking (trim sheet, atlas, bakes, SurfaceAppearance).
- **Placement in scenes:** blender-diorama (Blender renders), roblox-building or make-map (Studio).
- **Import and collision:** roblox-3d-modeling, lihfolk:roblox-blender-modeling (its quality gate),
  lihfolk:roblox-asset-import.
- **Interactive props** (doors that open, terminals players use): Roblox code via roblox-luau-architecture and
  roblox-remote-security. Hinge pivots must be set in Blender as described above.
- **Showcase renders and thumbnails:** blender-lookdev-render.

## Trusted docs
- Bevel modifier: https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/bevel.html
- Weighted Normal modifier: https://docs.blender.org/manual/en/latest/modeling/modifiers/normals/weighted_normal.html
- Smooth by Angle (4.1+): https://docs.blender.org/manual/en/latest/modeling/meshes/editing/mesh/normals.html
- Boolean modifier: https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/booleans.html
- Array / Mirror / Screw: https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/array.html ·
  https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/mirror.html ·
  https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/screw.html
- bmesh ops: https://docs.blender.org/api/current/bmesh.ops.html
- Roblox mesh specifications: https://create.roblox.com/docs/art/modeling/specifications
- Roblox Blender settings: https://create.roblox.com/docs/art/blender
