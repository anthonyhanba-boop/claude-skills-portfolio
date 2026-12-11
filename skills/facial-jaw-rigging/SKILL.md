---
name: facial-jaw-rigging
description: Faces and mouths for Blender characters and creatures going to Roblox - jaw hinge placement and open/close arcs, tongue chains (stretch and curl), lips and cheeks following the jaw, eyelids and eyes with baked aim, shape keys vs bones, Roblox Dynamic Heads/FaceControls with the 17 required FACS poses, landmarks, cage and validation combos, the bone-only route for monster NPCs, horror mouths (unhinged jaw, lip curl, teeth, drool, roars, breathing), and lip-sync limits. Includes a tested facs_scaffold.py that lays out and checks a FACS pose timeline. Use for any face rig, mouth open/close animation, jaw or tongue rig, facial expressions, a dynamic head, or a monster roar or bite.
---

# Facial, jaw and tongue rigging

The face is where audiences detect fake motion first. This skill covers building it. Body rigging and weights
are in **blender-rigging-weights**, playback in Roblox is in **roblox-rigging-animation**, and performing
expressions and roars well is in **animation-principles** and **horror-creature-animation**. Roblox numbers
and FACS names are in `~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`.

## When to use
- A character or creature needs a mouth that opens and closes, blinks, expressions, or speech.
- Building a Roblox **dynamic head** (FaceControls) for an avatar-style character.
- A monster needs a bite, roar, hiss, tongue lash, drool or breathing face.
- A face looks dead, rubbery or "puppet-mouthed".

## First decision: which face system

| Target | Use | Why |
|---|---|---|
| Avatar-style head that players wear, or that must react to Roblox face tracking or emotes | **Dynamic Head (FACS + FaceControls)** | Roblox's standard; animation can drive FaceControls properties |
| Monster, boss, animal or NPC with its own animations | **Jaw and tongue BONES in the body rig**, keyed in normal animations | Simplest and robust: plays with the body animation, blends by priority, no FACS authoring |
| Stylised blocky NPC | Decal or texture swaps for eyes and mouth (Roblox Decal) plus a simple jaw part | Cheapest, reads well at distance |
| Cinematic-only close-ups | Bones + Blender corrective shape keys | Shape-key drivers don't transfer; Blender render only |

For horror creatures the default is **bones**. Use FACS only when the creature also needs to emote like an avatar.

## Workflow: bone-based face (monsters and NPCs)

### Jaw
- **Hinge at the ear**: place the jaw bone's head at the temporomandibular joint, just in front of and below the ear
  canal, roughly level with the bottom of the cheekbone. The tail runs to the chin. A hinge at the chin makes the
  mouth slide open like a drawer, which is the classic fake look.
- Real jaws also **translate forward 0.5–1 cm (scaled)** as they open past ~20°. For realism add a small
  forward Location key at full open, or a 2-bone jaw (hinge + slide). Creatures with unhinged jaws can drop
  the slide and over-rotate instead.
- Open ranges: speech 5–15°, yawn or scream 25–35°, monster roar 40–60°, "unhinged" horror 70–110° (needs
  the topology and inner-mouth geometry for it).
- Weight: lower teeth and gums 100% jaw; chin and lower lip 100%; cheeks blend 30–60% down to the
  jaw line; corners of the mouth ~50/50 head/jaw; nothing above the upper lip.

### Lips and cheeks following the jaw
- Add **4 lip bones** (upper, lower, left corner, right corner), plus optionally 2 more per lip for curl. Parent the
  lower lip to the jaw and the upper lip to the head. Each corner bone follows the jaw at ~50% (Copy Rotation from the jaw,
  influence 0.5 on an MCH, baked), which keeps corners from tearing on wide opens.
- **Cheek bones** (one each side) follow the jaw at 20–30% and lift for snarls. They sell weight in the face.
- **Lip curl / snarl**: rotate the upper-lip side bones up and out 15–30°, with the nose wrinkling via a small nose
  bone. This is the main "threat" signal on a monster.

### Tongue
- Chain of 3–5 bones from root (behind the lower teeth) to tip, parented to the jaw. Weight smoothly with
  overlaps of about one bone length.
- **Curl:** rotate each bone 10–25° progressively (more at the tip). **Stretch / lash:** scale Y on the chain or
  use translation keys; Roblox plays bone scale and translation, but test it in Studio. Keep the tongue inside the
  mouth at rest, never clipping the teeth (check with a full-open pose).
- A spline IK on a curve is fine for authoring; bake it to the bones at export.

### Eyes and eyelids
- One bone per eye at the eyeball centre, rotating only (eyes never translate). Rigid weight 100%.
- Lids: one bone per lid (upper and lower), hinged at the eyeball centre so lids slide over the eyeball's
  surface. A lid hinged at its own edge cuts through the eye.
- Blinks: upper lid closes in **2–3 frames**, holds 1, opens in **3–5 frames**. Lids follow eye direction
  20–30% (looking down lowers the upper lid), which is the detail that makes eyes look alive.
- Aim: a Damped Track or Track To on each eye to a target CTRL is fine for authoring. **Bake it** to the eye bones
  before export (constraints don't import).

### Breathing in the face
- Nostril flare bones (scale 1.0 → 1.08) on inhale. Jaw opens 1–3° on exhale for heavy creatures. A throat
  or neck bulge bone pushes out 2–4% on inhale.
- Loop length 2.5–4 s for a resting creature, 0.8–1.5 s when agitated. Offset the face 3–6 frames after the
  chest so the breath travels upward.

## Workflow: Roblox Dynamic Head (FACS)
Facts below are from the specs file and Roblox's "Create basic heads" tutorial
(https://create.roblox.com/docs/art/characters/facial-animation/create-basic-heads), both checked 2026-11-08.

1. Head mesh named **`Head_Geo`**, with an outer cage (`Head_OuterCage`) and three landmarks: left eye, right eye,
   and mouth (the mouth landmark on the 2nd vertex loop out from the mouth opening). Avatar setup in Studio can
   auto-generate the cage and a facial animation if you don't have one.
2. A face rig of bones under a root face joint inside the head, skinned (4 influences per vertex max).
3. **Pose timeline:** frame 0 = neutral (bind pose), then one keyframe per FACS pose. **17 required poses**:
   EyesLookDown, LeftEyeClosed, RightEyeClosed, JawDrop, Pucker, LeftLipCornerPuller, RightLipCornerPuller,
   ChinRaiser, ChinRaiserUpperLip, LeftCheekRaiser, RightCheekRaiser, LeftInnerBrowRaiser,
   RightInnerBrowRaiser, LeftLipCornerDown, RightLipCornerDown, LeftLowerLipDepressor,
   RightLowerLipDepressor. Add more FACS poses (the full reference list) for richer expressions.
4. Map frame → pose name in **Custom Properties on `Head_Geo`** (String type): `Frame1` = `JawDrop`, `Frame2` = …
   Combination poses join base names with underscores (`Funneler_JawDrop_Pucker`). Add `RootFaceJoint` =
   `DynamicHead` (the root joint that parents every face joint). **Frame 0 stays unmapped as the neutral pose.**
   Empty strings, or two frames with the same name, make the import fail. Keep under 50 face joints. Studio
   creates **FaceControls** on import.
5. Author each pose at **100% intensity** (FaceControls values 0–1 scale them). Poses must combine cleanly:
   test with the spec's validation combos: blink (EyeClosed + EyesLookDown), mouth open (JawDrop), happy
   (Pucker + both LipCornerPullers), and sad (ChinRaiser, ChinRaiserUpperLip, CheekRaisers at 0.85,
   InnerBrowRaisers, LipCornerDowns, LowerLipDepressors).
6. Export the FBX with Limit To Selected Objects, **Custom Properties ON**, Add Leaf Bones OFF, and Animation ON
   with NLA Strips, All Actions and Force Start/End Keying OFF. Import with the 3D Importer using
   **Animation Offset 0** (keeps frame 0), then check FaceControls by dragging each slider.

### Tested script: `scripts/facs_scaffold.py`
```
# lay out the timeline: frame 0 neutral + 17 required (+ extras), constant keys, properties on Head_Geo
blender -b head.blend --python scripts/facs_scaffold.py -- --head Head_Geo [--armature Rig] [--root-bone DynamicHead] [--extra MouthLeft,MouthRight] --out C:/abs/head_facs.blend
# check any head (yours or a downloaded one)
blender -b head_facs.blend --python scripts/facs_scaffold.py -- --check --head Head_Geo
```
The check reports missing required poses, duplicate names or frames, mapped frames without keys, keys on unmapped
frames, a frame 0 that isn't the bind pose, and poses still identical to rest (not authored yet). It prints
`FACS_REPORT {json}` plus warnings. The property format follows the verified tutorial format above. The check
also flags a mapped frame 0 and empty pose strings. Tested on Blender 5.2.2 (2026-11-08, test head with jaw and
eyelid bones):
- The scaffold built frames 0–17, and the check passed it apart from the expected "not authored yet" note.
- A broken copy (Frame0 mapped, an empty string, a pose missing) was flagged on all three.

## Horror mouth specifics
- **Unhinged jaw:** a 2-stage open. Stage 1: normal hinge to ~35°. Stage 2: a second "dislocate" bone drops the
  whole jaw down and back another 20–40° with a 1–2 frame hitch between the stages. The hitch is what reads as
  wrong-in-a-good-way.
- **Teeth exposure:** pull the upper lip up (snarl) *before* the jaw opens. Teeth showing first reads as threat;
  jaw first reads as surprise or yawn.
- **Drool and saliva strands:** 2–4 bone chains hanging from the upper and lower lip corners, animated with
  overlap (they lag the jaw by 2–4 frames and settle with 1–2 small bounces), or driven at runtime via
  `Bone.Transform` on the client for cheap secondary motion. Use a thin mesh strip with a glossy material.
- **Roar timing at 30 fps:** anticipation inhale with the head back and chest up, jaw nearly closed (8–14
  frames) → snap open to full in **3–4 frames** with the head thrust forward → **hold 15–30 frames** with
  vibration (±1–2° jaw and head noise every 2 frames) → close in 6–10 frames with a **2–4° overshoot** past
  closed and a settle. Sync the audio peak to the snap-open frame (an animation marker; see horror-creature-animation).
- **Bite:** open 25–40° over 4–6 frames, snap closed in **2 frames**, head pushes forward 2 frames before the jaw closes,
  then a 1-frame impact hold and a small recoil.
- **Hiss:** jaw 10–15°, lips pulled back, tongue raised, plus a fast 1.5–2 Hz throat flutter.

## Lip-sync on Roblox
- There is no automatic audio-driven lip-sync for custom rigs. Options: hand-keyed visemes inside the voice-line animation; a
  coarse jaw open/close driven from code by the Sound's `PlaybackLoudness` (client-side, smoothed, ±10° range),
  which is the cheapest believable option for monsters; or FaceControls properties animated from script for
  dynamic heads (Roblox avatar face tracking drives FaceControls on supported heads). Verify the current
  FaceControls API before scripting it.
- Creatures don't need precise visemes: jaw amplitude following loudness plus a lip curl reads correctly.

## Best practices
- Build the face rig after the body weights are final. Re-skinning the head wipes face work.
- Keep face bones few: a monster face of jaw, 4–6 lip bones, 2 cheeks, a 3–5 bone tongue, 2 eyes and 4 lids = 16–20 bones.
- Every face bone gets a clear name (`Jaw`, `Tongue1`…`Tongue4`, `LipCorner.L`) because code may drive them.
- Mouth interior: model the gums, palate, inner cheeks and throat darkness (a dark cavity material). An open
  mouth showing the back of the head mesh is the most common amateur tell.
- Test every pose at the player's real camera distance as well as close up.

## Common mistakes
- Jaw hinge at the chin or mid-cheek (drawer mouth).
- Lips that don't follow the jaw, so the corners tear or stretch into spikes on wide opens.
- Eyelids hinged at the lid edge, so they cut through the eyeball.
- Linear 1-frame blinks; symmetrical, perfectly simultaneous blinks every 2 s like a metronome (vary by 0.5–3 s).
- Relying on shape-key drivers or constraints that never reach Roblox.
- Frame 0 of a FACS timeline not matching the bind pose.

## Quality standard / checklist
- [ ] Jaw hinges near the ear; the full-open pose shows modelled gums, teeth, tongue and a dark throat
- [ ] Mouth corners intact at maximum open; lips follow the jaw; cheeks move
- [ ] Tongue never clips teeth at rest or full open; curl and stretch tested
- [ ] Eyes rotate only, lids slide over the eyeball, blink timing per spec above
- [ ] All authoring constraints baked; only deform bones exported
- [ ] FACS heads: `facs_scaffold.py --check` clean, all 17 poses authored, validation combos look right
- [ ] Imported to Studio: face poses play (bones) or FaceControls sliders work (dynamic head)

## Roblox compatibility
- Bones and keyframes import. Shape keys, drivers and constraints don't (dynamic heads use timeline poses
  mapped by name, per the spec).
- 4 influences per vertex, transforms frozen, and the head inside the body budget (DynamicHead ≤ 4,000 tris for avatar
  bodies; NPC monsters use the general 20,000-per-mesh limit). See the specs file.
- Face-bone animations on an NPC play with priorities like any track: give roars Action priority so the
  idle doesn't flatten the jaw, and key only face bones in face-only overlays so they layer over the locomotion.

## Trusted docs
- Roblox dynamic heads: https://create.roblox.com/docs/avatar/dynamic-heads
- Dynamic head specifications (FACS poses, landmarks): https://create.roblox.com/docs/avatar/dynamic-heads/specifications
- Roblox mesh and rig specifications: https://create.roblox.com/docs/art/modeling/specifications
- Blender shape keys: https://docs.blender.org/manual/en/latest/animation/shape_keys/index.html
- Blender bone constraints: https://docs.blender.org/manual/en/latest/animation/constraints/index.html
