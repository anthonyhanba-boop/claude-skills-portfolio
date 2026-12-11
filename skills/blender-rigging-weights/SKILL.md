---
name: blender-rigging-weights
description: Rigging for deformation quality in Blender for characters and creatures headed to Roblox - armature planning for bipeds, quadrupeds and horror creatures (spines, tails, extra limbs), bone roll, deform vs control vs mechanism bones, Rigify vs custom rigs, IK/FK and pole targets, joint topology, weight painting (auto weights, clean-up, smoothing, mirroring, 4-influence limit, normalising), extreme-pose testing, corrective shapes and helper bones, and fixing candy-wrapper twists, collapsing shoulders and volume loss. Includes a tested weights_check.py (report + safe fix). Use when building or fixing a rig or skin weights, or when a mesh tears, pinches, collapses, twists or explodes when posed or after Roblox import.
---

# Rigging and skin weights that deform well

A rig is judged by its worst pose, not its rest pose. This skill covers the Blender side of making a skinned
mesh bend cleanly. Related skills: the Roblox side of rigs (joint names, Animator, playback) is in
**roblox-rigging-animation**; headless Blender, mesh reports and FBX export are in **blender**; character move
authoring is in **make-anim**; faces, jaws and tongues are in **facial-jaw-rigging**. Roblox numbers live in
`~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`. Read it before relying on a limit.

## When to use
- Planning a skeleton for a new character, creature, monster or animal.
- Skinning a mesh (first weights), or fixing weights that pinch, tear, collapse or twist.
- A mesh "explodes", stretches or has vertices left behind after Roblox import.
- Deciding between Rigify and a custom rig, or how to get IK and controls out to Roblox (which only
  sees baked deform bones).

## Workflow

### 1. Plan the skeleton on paper first
Write the bone list with parents before touching Blender. Three bone roles:

| Role | Exported? | Purpose |
|---|---|---|
| **Deform (DEF)** | yes: these become Roblox `Bone`s | skin the mesh; the only bones Roblox animates |
| **Control (CTRL)** | no | what the animator grabs: IK targets, poles, foot rolls, spine controls |
| **Mechanism (MCH)** | no | intermediate math: twist distribution, stretch, constraint helpers |

Roblox has no constraints or IK at runtime for imported animation. Everything that drives DEF bones must be
**baked to keyframes on the DEF bones** at export (roblox-animation-pipeline). Keep DEF bones a clean,
single hierarchy under one root at 0,0,0 that carries **no skin weight**.

Bone budgets (deform bones; keep them in the tens for mobile):

| Body type | Typical deform chain | Count |
|---|---|---|
| Biped NPC | root, hips, 2–3 spine, neck, head, clavicles, 2+1 per arm, 2+1(+toe) per leg | 20–24 |
| + Advanced R15 / fingers | 3 per finger (consider only thumb + mitten) | +6–30 |
| Quadruped | root, hips, 3–4 spine, 2–3 neck, head, jaw, 4 legs × 3–4, tail 4–6 | 30–45 |
| Horror creature | biped/quadruped base + jaw + tongue 3–5 + extra limbs + 1–2 per spine plate | 35–70 |
| Tentacle / tail | one bone per 1–1.5 curve segments, 6–10 per tentacle | 6–10 each |

For avatar-compatible bipeds the R15 names and hierarchy are fixed (specs file). Monsters and NPCs that only
play your own animations can use any names. Pick names once and never rename after animating.

### 2. Build the armature
- Model in rest pose: A-pose (arms ~45° down) deforms shoulders better than T-pose. Creatures go in a neutral
  mid-stride crouch with joints slightly bent (5–15°) so the IK knows the bend direction.
- Place joints at the **pivot inside the volume**, not on the surface. Elbow and knee sit about 55–60% of the depth
  toward the back of the limb. The hip sits inside the pelvis bowl, well below the waistline. The shoulder sits at the top of the arm, not at the collar.
- **Bone roll:** pick one convention per rig (for example +X = the bend axis for every limb, +Z forward on the
  spine) and set it with Recalculate Roll (Ctrl+N) → Global +Z or by aligning to the bend plane. Mixed rolls
  make mirrored poses and Roblox-side `Bone.Transform` code behave differently left vs right.
- Name with `.L` / `.R` suffixes during work so X-mirror and Paste Flipped work. Rename to the final
  convention (e.g. `LeftUpperArm`) before the first animation if the target needs it.
- **Apply scale and rotation on the mesh and armature before skinning** (Ctrl+A). Doing it afterwards breaks
  binds and animations.

### 3. Rigify or custom?

| Choose | When |
|---|---|
| **Rigify** (bundled; enable the add-on only with the user's OK, since it changes their Blender preferences) | Biped or simple quadruped, a human animator will pose it in Blender, and you want IK/FK switching, foot roll and a finger rig for free. Export the `DEF-` bones only ("Only Deform Bones"). The DEF hierarchy needs a sanity check because Rigify parents some DEF bones through MCH bones; bake before export. **Bone count warning:** the full Human metarig generated 706 bones with **160 deform** on Blender 5.2 (tested 2026-11-08), far too many for a Roblox game character. Delete the face and finger metarig bones (or use the Basic Human metarig) before generating, and aim for the bone budget in roblox-animation-pipeline. Rigify is enabled in this machine's Blender preferences (user-approved 2026-11-08). |
| **Custom rig** | Creatures with extra limbs, tentacles or segmented spines; anything driven mostly by script; rigs built headless from Python; R15-named rigs where the DEF names must match exactly. |

Custom IK essentials: an IK constraint on the lower bone (chain length 2 for arm/leg, 3 for a digitigrade leg),
a **pole target** in the bend plane about one limb-length away, and the pole angle tuned so the rest pose doesn't
twist (usually −90° or 0°; check by toggling the constraint). Use a stretch MCH only if Roblox doesn't need to
see the stretch, because Roblox bones can scale, but avoid it on avatar rigs.

### 4. Topology the rig can actually bend
- Elbows and knees: 3 edge loops around the joint (one at the pivot, one either side ≈ 10% of the limb length away).
  Add a wedge or extra loop on the inside of the bend to stop pinching.
- Shoulders, hips and the neck: loops that follow the ball joint (radial), with no long thin triangles crossing the crease.
- Wrists and forearms: enough length loops for twist distribution (4–6 over the forearm).
- Jaw and mouth: see facial-jaw-rigging. A creature mouth needs loops around the lips and down the cheek.
- Keep within budget (specs file): add loops where things bend, not everywhere.

### 5. Weight painting workflow
1. **Bind:** Parent mesh to armature → **With Automatic Weights** (heat diffusion). If it fails ("bone heat
   weighting failed") the mesh has disconnected or overlapping pieces: merge by distance, weight each loose part
   separately, or use **Envelope** weights as a starting point.
2. **Clean the obvious:** remove weights from non-deform bones, zero the root, and delete stray groups
   (`weights_check.py` lists them).
3. **Block in by region, then smooth:** paint hard 1.0 / 0.0 regions per bone first, then Smooth (Weights →
   Smooth, factor 0.5, 2–4 iterations) across the joint only. Over-smoothing everything gives rubber limbs.
4. **Mirror:** paint one side with X-Mirror (Vertex Groups) or use Weights → Mirror with **Topology
   Mirror** if the mesh is only near-symmetric. Check a mirrored pose afterwards.
5. **Limit and normalise:** Weights → Limit Total (limit 4) → Normalize All (Lock Active off). Roblox
   keeps at most 4 influences per vertex and renormalises: do it yourself so Blender previews what Roblox shows.
6. **Run the check** (below) and fix what it reports.
7. **Pose-test (step 6) and repeat.** Expect 3–5 passes on a creature.

Weight-paint tricks that save time: Gradient tool (Alt+LMB drag) for clean falloffs along limbs; select
faces with Face Selection Masking to paint only one region; Ctrl+click a bone in weight paint to switch groups;
"Sample Weight" (Shift+X) to copy an existing value.

### 6. Extreme-pose test library
Build a test action with one extreme pose per 5 frames and leave it in the file (named `ZZ_PoseTest`, never
exported). Minimum set:

| Joint | Test poses |
|---|---|
| Shoulder | arm up 170°, forward 90°, back 60°, across chest |
| Elbow / knee | 140° bend |
| Wrist | ±70° bend, ±90° twist |
| Hip | leg forward 100°, side 60°, back 40°, deep crouch |
| Spine / neck | 45° side bend, 60° twist, 40° forward |
| Creature | full jaw open, tail coil, every extra limb at extremes, a crouch-to-leap pose |

Render the contact sheet (blender skill's `render_preview.py` per frame, or a viewport capture) and look at
each crease. Judge silhouette and volume, not just the absence of tearing.

### 7. Correctives: what reaches Roblox
- **Corrective shape keys driven by bone rotation don't transfer.** Roblox imports bones and weights, and
  drivers and shape-key drivers are dropped. Use correctives only for Blender renders.
- For the game, fix volume with **helper deform bones**:
  - **Twist bones:** forearm and upper-arm twist bones get 50% of the hand or upper-arm roll via a Copy
    Rotation (Y only, influence 0.5) on an MCH, baked at export.
  - **Volume-preserve bones** at the knee, elbow and buttock: a small DEF bone parented to the upper bone
    that follows the lower bone at 50% (Copy Rotation, influence 0.5) and is weighted to the crease.
  - **Shoulder/clavicle compensation:** raise the clavicle 10–20° automatically when the arm goes above 90°
    (bake it in).
  All of these are ordinary bones with keys after baking, so Roblox plays them.

## Common deformation failures and fixes

| Symptom | Cause | Fix |
|---|---|---|
| Candy-wrapper twist at the wrist or forearm | All roll is on one bone | Add 1–2 twist bones and distribute roll 33/66; more length loops |
| Elbow or knee collapses to a thin crease | Linear blend skinning loses volume | Helper volume bone; extra loop on the inside of the bend; tighter weight falloff at the pivot |
| Shoulder caves in when the arm is raised | Torso weights too far up the deltoid; no clavicle motion | Shift deltoid weight to the arm, add clavicle raise, use the A-pose rest |
| Hip/buttock flattens in a crouch | Pelvis weight bleeds onto the thigh | Paint a crisp boundary at the crease; add a glute helper bone |
| Vertices left floating when the rig moves | Unweighted vertices | `weights_check.py`; paint them; check loose parts (eyes, teeth, spikes) |
| Mesh explodes or stretches in Roblox but not Blender | >4 influences, unnormalised weights, or transforms applied after skinning | Limit 4 + normalise; re-bind after applying transforms |
| Left side bends differently from right | Asymmetric weights or mismatched roll | Mirror weights (topology mirror); Recalculate Roll on both sides |
| Teeth, horns or armour bend like rubber | Rigid parts weighted to several bones | Weight rigid pieces 100% to one bone |
| Jitter on a joint in Roblox | Tiny weights (<0.01) spread far | `--fix` cleans weights below 0.01 |

## Tested script: `scripts/weights_check.py`

```
blender -b rig.blend --python scripts/weights_check.py -- [--max 4] [--min 0.01]
blender -b --python scripts/weights_check.py -- model.fbx          # also .glb/.gltf
blender -b rig.blend --python scripts/weights_check.py -- --fix --out C:/abs/rig_fixed.blend
```

It reports per skinned mesh: unweighted vertices, vertices over the influence limit, unnormalised sums, groups
with no bone, deform bones that weight nothing, root-bone weights, and unapplied or negative transforms on mesh and
armature, as one `WEIGHTS_REPORT {json}` line plus `WARNING:` lines. `--fix` drops weights below `--min`,
removes root weight where another bone holds the vertex, keeps the strongest `--max` and normalises, then
saves a **copy** to `--out` (it refuses to overwrite the source). It deliberately doesn't touch unweighted
vertices, stray groups or transforms, because those need a decision. Tested on Blender 5.2.2 with a deliberately broken
rig: all 6 problem types were detected, and after `--fix` the influence, normalisation and root warnings were gone.

## Best practices
- Build rigs from a Python script when you can (the blender skill loop): re-running beats hand repair.
- Keep DEF bones a clean chain. Put CTRL/MCH bones on other bone collections, hidden from export.
- One rest pose forever. Never apply a pose as rest after animations exist.
- Rigid accessories (weapons, helmets) go on their own bone with 100% weight, or as separate MeshParts
  attached in Roblox, which is cheaper and swappable.
- Save the pose-test action in the file and re-run it after every weight change.

## Common mistakes
- Skinning before applying scale or rotation (the bind "works" until export).
- Weighting to IK or control bones. They aren't exported, so the vertices go dead in Roblox.
- Letting auto weights decide teeth, eyes and claws. Assign them manually.
- Trusting the rest pose. Bad weights only show at 90°+.
- Leaving the root bone weighted (Roblox spec: no influences on Root).
- Bone counts in the hundreds for an NPC that appears ten times at once.

## Quality standard / checklist
- [ ] `weights_check.py` reports 0 unweighted, 0 over-limit, 0 unnormalised, no root weight
- [ ] Mesh and armature transforms applied; root at 0,0,0
- [ ] Deform bone count fits the budget table; names final and matching the target (R15 or custom)
- [ ] Pose-test library rendered and inspected: no collapse, twist or tearing at any extreme
- [ ] Mirror test: left and right pose identically
- [ ] Rigid parts move rigidly
- [ ] Constraints and IK bake cleanly onto DEF bones (roblox-animation-pipeline)
- [ ] Imported into Studio and posed: deformation matches the Blender preview

## Roblox compatibility
- 4 influences per vertex, normalised, with no root influence and transforms frozen (specs file).
- Only deform bones matter. Constraints, drivers, shape-key correctives and bendy bones (B-Bones) are not
  imported: B-Bone curvature in Blender won't appear. Bake or replace them with real bones.
- Avatar rigs must follow the R15 hierarchy and names (`Root > HumanoidRootNode > LowerTorso …`). NPC and monster
  rigs only need consistency with their own animations.
- Bones can be driven at runtime from Luau via `Bone.Transform` (tails, breathing, look-at). Name such bones
  clearly so code can find them.

## Trusted docs
- Blender armatures: https://docs.blender.org/manual/en/latest/animation/armatures/index.html
- Weight painting: https://docs.blender.org/manual/en/latest/sculpt_paint/weight_paint/index.html
- Bone constraints (IK): https://docs.blender.org/manual/en/latest/animation/constraints/tracking/ik_solver.html
- Rigify: https://docs.blender.org/manual/en/4.1/addons/rigging/rigify/index.html (last manual version with a Rigify page; Rigify still ships in 5.2)
- Roblox mesh and rig specifications: https://create.roblox.com/docs/art/modeling/specifications
- Roblox character body spec (R15 hierarchy): https://create.roblox.com/docs/avatar/character-bodies/specifications
