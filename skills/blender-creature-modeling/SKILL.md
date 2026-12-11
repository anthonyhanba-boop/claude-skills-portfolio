---
name: blender-creature-modeling
description: Professional character, creature and horror-monster modeling in Blender for real-time games - design first (silhouette, believable anatomy, horror shape language, reading at Roblox camera distance), blockout, sculpting (voxel remesh, Dyntopo, Multires, brush choice), retopology for deformation (edge loops around eyes, mouth, jaw and joints), mesh optimisation, LODs and polycount planning against Roblox limits, then hand-off to UV/bake and rigging. Use whenever the user wants a monster, creature, boss, enemy, NPC, character body or horror entity modeled or sculpted, asks for retopology, a game-ready or low-poly version of a sculpt, a creature that "looks scary", or says a character model looks blobby, generic, lumpy or AI-made.
---

# Creature and character modeling (Blender → game)

The goal is a creature that reads instantly at the player's camera distance, deforms cleanly when rigged, and
fits the engine budget. Modeling skill alone produces lumpy sculpts; **design, then form, then topology** is what
makes it professional.

Related skills: `blender` (headless loop, `mesh_report.py`, `render_preview.py`, FBX export) ·
`make-model` (picture → model kit) · `design-model` (three.js hero route) · `blender-texturing-baking`
(UV + bake) · `blender-rigging-weights` · `facial-jaw-rigging` · `blender-lookdev-render` (turntables) ·
`roblox-3d-modeling` (import side). Roblox numbers: `~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`.

## When to use
Any organic model that must deform or carry personality: monsters, bosses, NPCs, character bodies, pets with
anatomy, horror entities. For props and architecture use `blender` / `blender-diorama`. For blocky or voxel
pets use `voxel-pet-design-prompts`.

## Workflow

### 1. Design brief (before any geometry)
Write down 8 lines and keep them beside the reference:
- **Role in the game**: stalker, brute, swarm, boss. That sets its size, speed and how often it is on screen.
- **Size in studs** next to a 5-stud player. Height alone changes the emotion: 7–9 studs feels oppressive,
  a 2-stud crawler feels wrong in a different way.
- **Silhouette idea in one sentence** ("too-long arms that drag, hunched spine, small head").
- **Skeleton logic**: where the joints are and how it walks (biped, quadruped, crawler, arms-as-legs).
  Even impossible creatures need a believable skeleton, or animation will expose them.
- **Primary, secondary and tertiary forms.** Primary = the 3–5 big masses. Secondary = muscle groups, ribs,
  jaw, folds. Tertiary = wrinkles, pores and scars, which go into the normal map, not the mesh.
- **Horror shape language**: fear comes from *wrongness in proportion and placement*. A human almost-shape
  that is subtly wrong, joints bending too far, a jaw too wide, eyes too few or too still, an elongated
  neck, emaciation, asymmetry. **Not** from spikes, tentacles and greebles stacked on top.
- **Material story**: wet, dry, rotten, chitin, pale skin. It decides roughness and the sculpted detail type.
- **Originality check**: name its defining trait, list the 2–3 closest existing game monsters, and state what
  differs. Never reproduce an existing game's creature, its proportions plus signature features, or its name.

**Silhouette test:** render the blockout as a flat black shape (Workbench, flat lighting, black object colour)
from the front, side and 3/4 at 256 px. If it isn't recognisable and readable as threatening at that size,
fix the forms before sculpting.

### 2. Blockout (30–60 min of work, not detail)
- Spheres, capsules and cylinders per mass, or a skin-modifier skeleton (Skin modifier on a vertex-edge
  armature sketch gives a quick base mesh in the right pose).
- Model in an **A-pose or T-pose**, facing −Y, at real scale (1 BU = 1 stud is the project convention;
  confirm with roblox-3d-modeling). Wide-stance quadrupeds stand neutral, mouth closed but not clenched.
- Joint gaps: leave 10–20% extra length at elbows, knees and the neck. Bent poses compress.

### 3. Sculpt (forms before detail)
- Merge the blockout: **Voxel Remesh** (Ctrl+R in Sculpt mode) at a size around 1/100 of the creature height,
  then raise the resolution only as needed. Use **Dyntopo** for additive features (horns, spikes, long fingers),
  **Multires** for the final detail pass once the shape is locked (it keeps a clean base for baking).
- Brush intent: Clay Strips = build muscle masses; Grab/Elastic Deform/Snake Hook = proportion changes and
  pulled forms; Draw Sharp/Crease = folds, wrinkles and lips; Inflate/Blob = swelling and pustules; Smooth only
  to unify, not to "fix". Pinch = hard edges on chitin and claws. Use symmetry X on, then break it at the end.
- Order: gesture and proportions → primary masses → secondary anatomy (muscle insertion, bone landmarks:
  clavicles, ribs, pelvis crest, knuckles, zygomatic arch) → tertiary in Multires.
- Check at the game camera distance every 20–30 minutes (render at 512 px). Detail that disappears at
  that size goes in the normal map, or nowhere.
- Asymmetry pass last: different horn lengths, a scar, one drooping eye. 5–10% breaks the CG look.

### 4. Retopology (the deformation mesh)
- Tools: **Snapping to Face (Project onto Self off, Snap Individual Elements to Face)** with Poly Build or
  plain extrude, or a low-res cage with a **Shrinkwrap** modifier (Target = sculpt, wrap method Project or
  Nearest Surface Point, offset 0.002–0.01). **QuadriFlow / Voxel Remesh** give a starting point for rigid
  pieces only, because their loops don't follow deformation.
- Loop rules:
  - Concentric loops around eyes and mouth (at least 2–3 rings). The mouth loops must run into the jaw/cheek so `JawDrop` can open cleanly.
  - 3 loops minimum across each bending joint (elbow, knee, finger knuckles), with the middle loop on the pivot.
    Shoulders and hips need extra loops and a "triangle fan" area that can stretch.
  - Spines and tails: evenly spaced rings, 1 per vertebra group.
  - Quads everywhere that deforms. Triangles and poles (5-edge stars) go in flat, rigid, hidden areas.
  - Hard parts (claws, teeth, armour plates, horns) can be **separate, rigid objects** parented or
    weighted 100% to one bone. That's cheaper and cleaner.
- Mouth interior if it opens: gums, teeth, tongue and a dark throat cavity (a sleeve of faces with
  near-black material). A horror mouth that opens onto nothing kills the moment.
- Eyes: separate spheres (or flat cards with a parallax-free iris texture) so they can be animated or glow.

### 5. Optimise and plan the polycount
- Budget **by screen size and count**, not by ambition:

| Creature | Typical target (tris) | Notes |
|---|---|---|
| Swarm / small enemy (many on screen) | 1,500–4,000 | rigid parts where possible |
| Standard monster / NPC | 5,000–12,000 | one skinned mesh + rigid extras |
| Boss / hero monster, seen up close | 12,000–19,000 per mesh | split into 2–3 meshes only if it truly needs more |

- Roblox: **20,000 triangles per mesh** is a hard import limit (see specs). A creature over budget can be
  split into body + head + rigid accessories, but each extra mesh costs a draw call and a skinning pass. Prefer
  moving detail into the normal map first.
- Spend triangles on the **silhouette and deforming areas** (outline curves, joints, mouth). Save them on flat
  backs, inner surfaces, the soles of feet and anything hidden by the camera.
- LODs: duplicate and add a **Decimate** modifier. Use **Collapse** at 0.5 and 0.25 for organic shapes, and **Planar**
  (5–10°) for hard surfaces. Decimate wrecks UV seams and deformation loops when pushed, so check the
  silhouette at LOD distance and stop when it changes. Roblox does its own distance LOD with
  `RenderFidelity = Automatic`, so ship one good mesh unless you swap models in code.
- Cleanup before handing off: Merge by Distance (0.0001), recalculate normals outside, delete loose and
  interior faces, apply scale/rotation, origin at the feet centre (or the root bone position), no n-gons, then
  run `mesh_report.py`.

### 6. Hand-offs
- UV + bake high→low (normal, AO, curvature, colour): `blender-texturing-baking`.
- Armature, weights, deformation tests: `blender-rigging-weights`. Jaw, tongue and face: `facial-jaw-rigging`.
- Presentation and review: `blender-lookdev-render` (`turntable.py --mood horror`).

## Best practices
- Keep the sculpt (`_High`) and game mesh (`_Low`) in the same file, in separate collections, same transform.
- Save versions (`creature_v003.blend`) before every destructive step (remesh, apply Multires, decimate).
- Model the mouth slightly open (lips parted 2–4 mm in real scale) if it will talk or roar: easier skinning.
- Fingers and claws slightly bent in the bind pose, never fully straight or fully curled.
- Compare with the reference side by side at the same angle every pass (make-model's compare loop).

## Common mistakes
- Detail before proportions: a beautifully wrinkled creature with a wrong silhouette is still wrong.
- "Scary" by adding spikes. It reads as a toy. Fear comes from proportion, posture and restraint.
- Uniform density from QuadriFlow shipped as the final mesh: it collapses at joints and wastes tris.
- Mouth with no interior, eyes merged into the head mesh, teeth fused to the gums when they need to move.
- Forgetting the camera. A 1-pixel ear tuft at gameplay distance cost 300 tris.
- Non-applied scale before rigging (rig and animation break later). Negative scale (flipped normals).

## Quality standard (checklist)
- [ ] Silhouette readable as a black shape at 256 px from 3 angles; identity and threat clear
- [ ] Anatomy is believable: a joint at every bend, masses attach logically, the weight sits over the feet
- [ ] Topology: loops around eyes/mouth, 3+ loops per joint, quads in deforming areas, no n-gons
- [ ] Mesh under the budget row above, and under 20k tris per mesh; `mesh_report.py` shows no warnings
- [ ] Mouth interior, eyes and teeth separable where animation needs them
- [ ] Asymmetry and imperfection pass done; materials planned
- [ ] Turntable rendered and compared with the reference; originality check written down

## Roblox compatibility
- Skinned creatures import as MeshParts with Bones. Max 4 influences per vertex, so plan the topology so no vertex
  needs more (dense mixing areas like shoulders are where this bites).
- A custom monster is **not** bound by avatar body rules (15 parts, 10,742 tris), only by the general mesh
  rules. If it must use player animations or be an avatar body, follow the R15 spec in roblox-specs.md exactly.
- Collision: the visible skinned mesh should have `CanCollide = false`. Collide with a simple invisible
  `HumanoidRootPart` box or capsule parts (roblox-3d-modeling, roblox-physics).
- Double-sided thin parts (wings, ragged cloth) need real thickness or `DoubleSided`.
- Test at 5-stud player scale in Studio: screen capture beside a dummy.

## Trusted docs
- Sculpting: https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/index.html
- Remesh / Dyntopo: https://docs.blender.org/manual/en/latest/modeling/meshes/retopology.html
- Multiresolution: https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/multiresolution.html
- Shrinkwrap: https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/shrinkwrap.html
- Decimate: https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/decimate.html
- Roblox mesh specs: https://create.roblox.com/docs/art/modeling/specifications
- Roblox character bodies: https://create.roblox.com/docs/avatar/character-bodies/specifications
