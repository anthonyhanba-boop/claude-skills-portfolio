# Roblox asset specs: single source of truth

Checked against the official Creator Docs on **2026-11-08**. Every skill in this library links here instead
of restating numbers, so update this file (and its date) when Roblox changes something. If a number matters
for a release, re-open the source page: Roblox revises these pages without notice.

## Meshes (all MeshParts)
Source: https://create.roblox.com/docs/art/modeling/specifications

- **20,000 triangles maximum per mesh.** This is a ceiling, not a target (budgets: roblox-3d-modeling).
- Watertight, no zero-thickness surfaces, quads where possible (no n-gons). Triangulate on export.
- **One material per mesh object and one UV set**, with UVs inside 0–1. Overlapping UVs are allowed.
- Rigging: bones frozen (scale 1,1,1 and rotation 0,0,0), root bone at 0,0,0 with **no skin influence on Root**,
  and **at most 4 bone influences per vertex**.
- **Only one animation track per exported file.** Export each animation separately.
- Not published: a maximum bone count or vertex count for skinned meshes. Keep bones in the tens (mobile cost).

## FBX export from Blender
Sources: https://create.roblox.com/docs/art/modeling/export-requirements, https://create.roblox.com/docs/art/blender

- Scene units: Unit System = None, rotation in degrees.
- Export: **Path Mode = Copy + Embed Textures**; **Transform → Apply Scalings = "FBX Unit Scale"** (all other
  scale values 1.0); Forward = Z, Up = Y (generic recommendation on the Blender page). Alternative if scale is
  off: export Scale 0.01, or scene Unit Scale 0.01.
- **Armature → Add Leaf Bones: OFF.**
- **Bake Animation: OFF** unless the file carries keyframes (a walk cycle, facial animation data).
- Studio import of a Blender file: Scale Unit = Stud, World Forward = Front, World Up = Top.
- **Two export modes** in `~/.claude/skills/blender/scripts/export_roblox_fbx.py`. Both were tested 2026-11-08.
  - **Default (legacy):** FBX_SCALE_ALL, forward −Z, textures not embedded. Existing projects (MECH//RISE,
    Pell Hollow…) use this.
  - **`--official`:** the settings above, with custom properties on.
  - Official faces 180° the other way compared with legacy, at the same size. Use one mode per project and write
    it in that project's CLAUDE.md. Use `--official` for new projects.
- Not specified by Roblox (our convention, see roblox-animation-pipeline): 30 fps, "Only Deform Bones" ON for
  animation exports with control rigs, NLA strips off with one action per file.

## Importer auto-conversions (name suffixes)
Source: https://create.roblox.com/docs/art/modeling

| In Blender | Becomes in Studio |
|---|---|
| object name ends `_Att` | Attachment |
| `<Mesh>_OuterCage` | WrapTarget (outer cage) |
| `<Mesh>_InnerCage` + `_OuterCage` | WrapLayer (layered clothing) |
| head with facial animation data | FaceControls |

## Character bodies (R15 avatar spec)
Source: https://create.roblox.com/docs/avatar/character-bodies/specifications

- 15 body-part meshes: `Head_Geo, UpperTorso_Geo, LowerTorso_Geo, {Left,Right}{UpperArm,LowerArm,Hand}_Geo,
  {Left,Right}{UpperLeg,LowerLeg,Foot}_Geo`. Limbs are capped and watertight; each has an `<Part>_OuterCage`.
- Faces **+Z, up +Y** (in the exported file); I-, A- or T-pose; transforms frozen; pivots at 0,0,0.
- Hierarchy: `Root > HumanoidRootNode > LowerTorso > UpperTorso > Head / arms`, legs under LowerTorso.
  LowerTorso and Root at 0,0,0. At least 16 bones (15 parts + root). "Advanced R15" adds up to 37 optional
  joints (Spine, Chest, HeadBase, clavicles, digits…), which need a HumanoidRigDescription after import.
- Triangle budget: DynamicHead 4,000 · torso 1,750 · each limb 1,248 · **total 10,742**.
- Bounding box per body (studs): min 1 × 4 × 0.5, max 8 × 10 × 4.
- **19 attachments** (`_Att`): FaceCenter, FaceFront, Hat, Hair (head); LeftCollar, RightCollar, Neck, BodyBack,
  BodyFront (upper torso); Root (0,0,0), WaistFront, WaistBack, WaistCenter (lower torso); Left/RightShoulder;
  Left/RightGrip (rotated 90,0,0 in I-pose); Left/RightFoot.
- Marketplace bodies: textures ≤ 2048², Material Plastic, Transparency 0, VertexColor 1,1,1.
- These rules are for **avatar bodies**. Custom NPC/monster rigs are not bound by the avatar budgets or names,
  but they still must meet the general mesh rules above.

## Dynamic heads / facial animation (FACS)
Sources: https://create.roblox.com/docs/avatar/dynamic-heads/specifications, character-bodies page

- Each face pose is a **keyframe on the timeline**, mapped to a FACS pose name in the **Custom Properties of
  `Head_Geo`**. Studio creates **FaceControls** on import.
- **17 required poses** (exact names): LeftEyeClosed, RightEyeClosed, EyesLookDown, JawDrop, Pucker,
  LeftLipCornerPuller, RightLipCornerPuller, ChinRaiser, ChinRaiserUpperLip, LeftCheekRaiser,
  RightCheekRaiser, LeftInnerBrowRaiser, RightInnerBrowRaiser, LeftLipCornerDown, RightLipCornerDown,
  LeftLowerLipDepressor, RightLowerLipDepressor. More are recommended (full list: facs-poses-reference).
- Head needs an outer cage and 3 landmarks (left eye, right eye, mouth; mouth on the 2nd vertex loop from the opening).
- Validation combos: blink = EyeClosed 1 + EyesLookDown 1; mouth open = JawDrop 1; happy = Pucker +
  both LipCornerPullers; sad = ChinRaiser, ChinRaiserUpperLip, CheekRaisers 0.85, InnerBrowRaisers,
  LipCornerDowns, LowerLipDepressors.
- Avatar Setup in Studio can auto-generate a head cage and facial animation.

## Textures and SurfaceAppearance
Sources: https://create.roblox.com/docs/art/modeling/texture-specifications, …/surface-appearance

- Formats .png .jpg .tga .bmp. Maps: Color (albedo), Normal, Roughness, Metalness, Emissive mask.
- **Normal maps: OpenGL (Y+) tangent space only.** DirectX is not supported. Flat normal = (127,127,255).
  Roughness, metalness and emissive mask are 8-bit greyscale.
- Size: **the docs conflict.** 4096² is listed as supported, 1024² appears as the UV/texture-map maximum in
  another section, and 2048² is the Marketplace body limit. Work at **1024²** by default and go to 2048² only for
  hero assets after testing. Rough guide: 5-stud object 256², 10-stud 512², 20-stud 1024².
- SurfaceAppearance overrides TextureID. `AlphaMode`: Overlay (default), Transparency, TintMask, Opaque (beta).
  `SurfaceAppearance.Color` multiplies the ColorMap, so author near-white greyscale for tinting.
  EmissiveStrength 0–40 for Marketplace.

## Animation in Roblox (behaviour, from roblox-rigging-animation and field experience)
- Ownership: an animation only plays in experiences owned by the same user or group as the asset.
- Priorities: Core < Idle < Movement < Action < Action2–4. Fades of 0.1–0.2 s.
- `Animator:LoadAnimation`, loaded once per rig life. Markers drive hit, footstep and VFX timing.
- The animation-import pages returned 404 on 2026-11-08 (docs reorganised). Re-check
  https://create.roblox.com/docs/animation before quoting import UI steps.
