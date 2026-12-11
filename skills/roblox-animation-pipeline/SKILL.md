---
name: roblox-animation-pipeline
description: Getting animation out of Blender and into Roblox without losing quality - setting up custom skinned creature rigs Roblox accepts (root bone, 4 influences, bone budget, AnimationController/Animator, root part and collision proxy), control rigs vs deform bones and baking IK/constraints, one action per FBX at 30 fps, seamless loops, in-place cycles vs root motion, keeping key density, exact FBX export settings, Studio import, publishing and ownership, and a frame-by-frame Blender-vs-Studio check. Includes a tested anim_audit.py that flags linear keys, broken loops, root motion and bad skin weights. Use whenever exporting a rig or animation from Blender to Roblox, importing a creature/monster/NPC rig, or when an imported animation looks different, snaps, slides, deforms wrongly or won't play.
---

# Blender → Roblox animation pipeline

The goal: what you approved in Blender is what plays in Roblox. Every step below exists because one of them silently changes the motion. Playback code, priorities, markers and replication live in **roblox-rigging-animation** (don't duplicate it); character moves from reference clips in **make-anim**; craft in **animation-principles**; monsters in **horror-creature-animation**. All Roblox numbers: `~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`.

## When to use

- Setting up a creature/NPC rig that must animate in Roblox.
- Exporting any animation from Blender for Roblox.
- An imported animation looks different from Blender (timing, pops, sliding, deformation), or won't play.

## Workflow

### 1. Build a rig Roblox accepts

| Rule | Why |
|---|---|
| One armature; one root bone at **0,0,0**, rotation 0, scale 1, **no skin weights on Root** | Roblox spec; root influence breaks deformation |
| Root → hips/pelvis → spine chain → neck/head; limbs off the chest/hips | Clean hierarchy = predictable blending |
| **≤ 4 deform influences per vertex**, normalised | Roblox caps at 4; extra weights are dropped and the mesh deforms differently from Blender |
| Bone count: humanoid 16–30, creature 25–60, hero boss ≤ ~80 deform bones | No published cap, but every bone costs CPU per frame, most on mobile |
| Transforms applied on mesh and armature **before** skinning | Applying later changes the rest pose and breaks every action |
| Names final before animating (`Hips`, `Spine1`, `Jaw`, `Tail_01`…) | Animations key bones by name; renames orphan the keys |
| Rest pose facing −Y in Blender (exports as Roblox front) | Correct facing in Studio |

For avatar-compatible R15 characters the names and hierarchy are fixed (specs file: `Root > HumanoidRootNode > LowerTorso…`, 15 `_Geo` parts, 19 `_Att`). Custom monsters are free-form but follow the rules above.

### 2. Control rig vs deform bones

- Animate with a **control rig** (IK legs, foot roll, look-at, spline spine, Rigify) whose controller bones have **Deform OFF**; the deform skeleton follows through constraints.
- Roblox gets only the deform skeleton and its keys. Before export, **bake** the deform bones: Pose mode, select deform bones → Pose → Animation → Bake Action, *Visual Keying* ON, *Clear Constraints* ON (on a copy of the file), every frame (step 1), *Only Selected Bones* ON. Then export with **Only Deform Bones** ON.
- Never export IK targets, poles or mechanism bones — they become stray Bones in Studio.

### 3. Prepare each action

- **30 fps** scene rate (Render → Format → Frame Rate 30, base 1). Author or re-time to 30, never export at 24 by accident.
- **One action per FBX** (Roblox imports a single animation track per file). Name files `Creature_Walk.fbx`, etc.
- Frame range = the action's range exactly (Scene start/end or the action's Manual Frame Range).
- **Loops**: first and last frames identical *and* tangents continuous (Graph Editor: F-Curve modifier Cycles while authoring, then bake; or key the last frame as a copy of the first with matching handles). The importer won't fix a seam.
- **In-place cycles**: walks, runs, idles keep the root's translation at zero; the game moves the model. **Root motion** only for one-shots whose displacement your code reproduces (lunge, wall-break step-through) — move the model by the same distance when the animation ends or the creature snaps back.
- **Keep key density**: bake every frame, don't decimate or use "Simplify" aggressively. Easing and overlap live in the in-betweens; reducing keys flattens them. File size is not the constraint here, quality is.
- Run the audit (below) and fix every WARN before exporting.

### 4. Export FBX (exact settings)

From the specs file (official), plus our pipeline conventions:

| Setting | Value |
|---|---|
| Scene units | Unit System None, rotation degrees |
| Selected objects | Armature + skinned mesh (rig export) or armature only (animation export) |
| Object types | Armature, Mesh |
| Transform → Apply Scalings | **FBX Unit Scale** (other scale values 1.0) |
| Forward / Up | **Z Forward / Y Up** (Roblox's Blender page). If facing comes out wrong on the first import, fix it once in the export script, not by hand in Studio |
| Path Mode / Embed Textures | **Copy / ON** (rig exports with textures) |
| Armature → Add Leaf Bones | **OFF** |
| Armature → Only Deform Bones | **ON** (our convention with control rigs) |
| Bake Animation | **ON for animation files**, OFF for a static rig/mesh |
| Bake Animation → NLA Strips | OFF; All Actions OFF (one action per file); Key All Bones ON; Force Start/End Keying ON |
| Simplify | **0** (no key reduction) |

The `blender` skill's `scripts/export_roblox_fbx.py -- --out x.fbx --anim --official` bakes the active action with the table's official settings (tested 2026-11-08). Without `--official` it uses the legacy settings that existing projects were built with, so stick to one mode per project.

### 5. Into Studio

1. **Rig**: File → Import 3D (Scale Unit = Stud, World Forward = Front, World Up = Top). A skinned mesh arrives as a MeshPart with `Bone` children.
2. Set up the model: a **root part** (an invisible, `CanCollide`-appropriate Part named `HumanoidRootPart` or `Root`) as `PrimaryPart`, welded or constrained to the skinned MeshPart; an **`AnimationController` + `Animator`** (or a `Humanoid` if you want Humanoid locomotion). Only the root part may be anchored, and only for static creatures.
3. **Collision proxy**: skinned meshes collide with their bind-pose shape, not the animated one. Set the visual MeshPart `CanCollide/CanQuery/CanTouch = false` and give the creature simple invisible parts (capsule-like body part, separate hitbox parts welded to bones or updated from attachments) for movement and combat.
4. **Animation**: select the rig, open the Animation Editor, import the FBX animation onto it (rig bone names must match), check it, set Looping and Priority, add markers (Hit, Footstep, Roar…), then **publish** to get an ID.
5. **Ownership**: publish to the same user or group that owns the experience, or it silently won't play there.
6. These steps happen in Studio's UI under the user's account; you may do them with computer use if granted, otherwise give exact click steps and ask for the IDs.

### 6. Verify (Blender vs Studio)

- Render a contact sheet of the action in Blender at frames 1, ¼, ½, ¾, end (blender skill `render_preview.py` or viewport renders) from a fixed camera.
- In Studio, play the track, pause at the same normalised times (`track.TimePosition = t`) and screen-capture from a matching camera.
- Compare side by side: limb angles, foot plants, jaw/tail positions, deformation at elbows/knees/neck. Also play at full speed and watch the loop seam and the fades into idle/walk.
- Check the console for load errors; confirm markers fire once per play.

## anim_audit.py (tested)

```
blender -b file.blend --python <this skill>/scripts/anim_audit.py -- [--action Walk] [--armature Rig] [--json out.json]
```

Reports per action: frame range and length, fps, bones keyed, key count, LINEAR/CONSTANT share, loop check (first vs last value per channel), root translation, object-level animation, non-deform bones keyed; per skinned mesh: max influences, vertices over 4, unnormalised, unweighted, weighted to root. Plain `WARN:` lines, then `ANIM_AUDIT_JSON {...}` and `ANIM_AUDIT_DONE warnings=N`. Read-only.

Regression test: `scripts/make_test_rig.py` builds a rig with known faults; the audit must report LINEAR, loop mismatch and root motion on `Walk`, plus 1 vertex over 4 influences and 2 unnormalised on `Body` (verified on Blender 5.2.2, 2026-11-08). Loop detection only triggers for cycle-like action names (idle, walk, run, sprint, jog, stalk, chase, loop, cycle, breath) — name actions accordingly.

## Best practices

- Keep a `rig.blend` (rig only) and one `.blend` per action set; export from copies after baking.
- Version exports (`Creature_Walk_v03.fbx`) and record the published IDs in the project's docs.
- Re-run the audit after every bake: baking can introduce flips (quaternion sign) and changed tangents.
- Use quaternion rotation for spines, necks and tails to avoid gimbal flips; Euler is fine for hinge joints (jaw, knee).
- Test the heaviest animation on the lowest target device (mobile) with several creatures on screen.

## Common mistakes

| Symptom in Studio | Cause | Fix |
|---|---|---|
| Animation won't play, no error | Ownership mismatch; bone names differ from the rig in the place | Publish to the experience owner; re-import rig and animation from the same skeleton |
| Mesh spikes / wrong bends | > 4 influences dropped; unnormalised weights | Limit Total 4 + Normalize All; re-audit |
| Extra Bones like `IK_Foot.L`, `Pole` | Exported control bones | Only Deform Bones ON; deform flags correct |
| Pops at the loop | Last frame ≠ first or tangents differ | Cycles modifier, bake, compare seam |
| Creature slides or snaps back | Root motion in a cycle, or one-shot displacement not reproduced in code | In-place cycles; move the model in code for root-motion one-shots |
| Motion stiffer than in Blender | Keys simplified on export; IK not baked | Simplify 0, bake visual keys every frame |
| Timing faster/slower | Scene fps ≠ 30 | Set 30 fps and re-time |
| Rig 100× size or lying down | Scale/axis settings | Apply Scalings FBX Unit Scale; Forward Z / Up Y; Studio import units Stud |
| Collisions wrong while animating | Collision from the skinned mesh | Collision proxy parts |

## Quality standard / checklist

- [ ] Rig: root at origin with no influence, ≤ 4 influences, transforms applied, names final.
- [ ] Each action baked to deform bones, 30 fps, one per file, exact range.
- [ ] Loops seamless; cycles in place; root-motion one-shots handled in code.
- [ ] `anim_audit.py` shows no unexplained WARN.
- [ ] Export settings match the table.
- [ ] Studio: rig parts correct, Animator present, collision proxy, only root anchored.
- [ ] Published under the experience owner; ID recorded.
- [ ] Side-by-side Blender vs Studio frames match; watched at full speed with blends.

## Roblox compatibility

All limits and import naming (`_Att`, `_OuterCage`, FACS heads) are in the specs file. The official animation-import pages were reorganised (404 on 2026-11-08); re-check https://create.roblox.com/docs/animation before quoting UI paths to the user.

## Trusted docs

- Roblox export requirements: https://create.roblox.com/docs/art/modeling/export-requirements
- Roblox + Blender settings: https://create.roblox.com/docs/art/blender
- Roblox mesh specifications (rigging rules): https://create.roblox.com/docs/art/modeling/specifications
- Roblox animation: https://create.roblox.com/docs/animation
- Blender FBX exporter: https://docs.blender.org/manual/en/latest/files/import_export/fbx.html
- Blender Bake Action: https://docs.blender.org/manual/en/latest/animation/actions.html
- Blender weight tools (Limit Total, Normalize): https://docs.blender.org/manual/en/latest/sculpt_paint/weight_paint/editing.html
