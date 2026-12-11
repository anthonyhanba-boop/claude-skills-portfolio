---
name: roblox-rigging-animation
description: Rigging and animating for Roblox — R6/R15 and custom rigs, Motor6D joints and skinned meshes with Bones, building armatures and animations in Blender and exporting them, the Animation Editor, and playing animations from code with Animator, AnimationTracks, priorities, blending, markers/events and replication. Use this whenever the user wants a character, creature, pet, NPC, weapon or object to animate, asks for walk/idle/attack/emote animations, custom rigs, skinning or bones, importing animation from Blender, or says an animation doesn't play, plays for only one player, looks stiff, snaps, slides, is overridden by walking, or the rig falls apart.
---

# Rigging and animation for Roblox

Roblox animates a rig by driving joints. Getting an animation on screen takes three things that must all agree: a **rig** whose joints have the right names and hierarchy, an **animation asset** authored against that same rig, and **code** that loads and plays it through an `Animator`. Most "it doesn't play" problems are a mismatch between two of the three. For making the mesh itself see roblox-3d-modeling and blender.

## Rig types

| Rig | Joints | Use |
|---|---|---|
| R6 | 6 parts, `Motor6D` | Classic blocky characters; simplest to animate |
| R15 | 15 parts, `Motor6D` | Standard avatars; catalogue animations and emotes target this |
| Custom Motor6D rig | Separate rigid parts joined by `Motor6D`s | Robots, vehicles, doors, weapons with moving parts, blocky pets |
| Skinned mesh | One mesh deformed by `Bone` instances | Organic creatures, smooth-bending characters, cloth, tentacles |

Every animated rig needs: a `Model`, a root part (`HumanoidRootPart` for characters) set as `PrimaryPart`, a `Humanoid` or `AnimationController` containing an `Animator`, and all parts connected to the root through joints. Only the root should be anchored — and only if the rig shouldn't move physically; anchored limbs don't animate. Parts joined only by `WeldConstraint`s are rigid and can't be animated.

An animation made for R6 will not play on R15 and vice versa. A custom rig only plays animations authored for its own joint names. Check `Humanoid.RigType` and the joint names before choosing or making animations.

## Rigging in Blender

- One armature, a single root bone at the origin, sensible hierarchy (root → hips → spine → …). Bone names become `Bone` names in Roblox and are what animations key on, so name them clearly and never rename after animating. For a rig meant to behave like an R15 avatar, use the R15 part names (`LowerTorso`, `UpperTorso`, `Head`, `LeftUpperArm`, …) and read the current avatar spec before going further.
- Skin with an Armature modifier and vertex groups. Roblox uses at most 4 bone influences per vertex — limit and normalise weights (Weights → Limit Total 4, Normalize All) or deformation will differ from Blender's.
- Keep the bone count modest (tens, not hundreds); mobile devices pay for every bone.
- Apply scale and rotation on both mesh and armature **before** skinning and animating. Applying them afterwards breaks animations.
- Rest pose: T- or A-pose facing −Y. Put a few loops around elbows, knees and shoulders so they bend cleanly.
- Test deformation by posing extremes and rendering previews (blender skill) before exporting.

## Animate from a reference video

A reference video beats images and beats a text prompt: ask for one (or find the user's) before authoring any non-trivial move (combat, emotes, cutscenes).

1. Split it into frames: `ffmpeg -i ref.mp4 -vf fps=10 frames/%04d.png` (ffmpeg is installed per-user via winget), and make a contact sheet: `ffmpeg -i ref.mp4 -vf "fps=4,scale=320:-1,tile=6x4" sheet.png`.
2. Pick the key poses from the frames (anticipation, contact/impact, recovery) and note their timing in frames at 30 fps.
3. Pose those keys on the R15/R6 rig (Blender preferred), fill in breakdowns, then render a matching contact sheet of the animation and compare it to the reference sheet; fix poses that don't match.
4. Check every move separately (each kick/attack passes on its own), then test in Studio with a dummy that plays a hit reaction.
5. When replacing existing animations, park the old ones in a folder; never delete them unasked.

Report progress per move (what is matched, what still differs) so the user can follow along.

For character moves, use the `make-anim` skill (fwjelaa's kit: `kit/run.py ref` timing sheet, `compare` against the clip, R6/R15 library in `anims/`, Open Cloud upload). Use this skill for rigs, playback code and anything make-anim doesn't cover.

## Animating in Blender

- Match the frame rate you'll export at (30 fps is the Roblox norm) and keep it constant.
- One action per animation, named for what it is (`Idle`, `Walk`, `Attack1`). Looping actions must have identical first and last poses.
- Don't animate the root's position for in-place cycles (walk, run): Roblox moves the character itself, and root motion in the animation makes it slide or rubber-band.
- Constraints and IK must be baked to plain keyframes on export; the bundled exporter's `--anim` flag bakes the active action:

  ```
  blender --background rig.blend --python <blender skill>/scripts/export_roblox_fbx.py -- --out rig_walk.fbx --anim
  ```

- Animation principles that make the difference between stiff and alive: anticipation before a big move, follow-through and overlap after it (tail, hair, arms settle late), ease in and out rather than linear keys, arcs rather than straight paths, strong clear poses on the key frames, and hold on impact frames. Attack animations for gameplay need a short wind-up, a fast strike, and a longer recovery.

## Into Roblox

1. **Rig**: import the FBX with **File → Import 3D**. A skinned mesh arrives as MeshPart(s) containing `Bone` instances; add an `AnimationController` + `Animator` (or a Humanoid) if the importer didn't.
2. **Animation**: open the rig in the **Animation Editor**, import the FBX animation onto it (the rig in the place and the one in the FBX must match), check it, set looping and priority, and publish. Publishing creates an Animation asset and returns its ID.
3. Animations are also commonly authored directly in the Animation Editor, or in Moon Animator — fine for Motor6D rigs and simple motions; no Blender needed.

These steps run in Studio's UI under the user's account; you may not be able to perform them through tools. Prepare the files, tell the user exactly what to click, and ask for the resulting animation IDs. Animations created in the Animation Editor can also be saved as `KeyframeSequence` instances in the place, which lets them be inspected or generated by script before publishing.

**Ownership matters**: an animation only plays in experiences owned by the same user or group that owns the animation asset (Roblox-made ones excepted). A group game needs animations uploaded to the group. This is the most common reason an animation works in one place and not another, and it fails without an obvious error.

## Playing animations

```lua
local animator = humanoid:FindFirstChildOfClass("Animator")
	or Instance.new("Animator", humanoid)

local animation = Instance.new("Animation")
animation.AnimationId = "rbxassetid://0000000"

local track = animator:LoadAnimation(animation) -- load once, keep the track
track.Priority = Enum.AnimationPriority.Action
track.Looped = false
track:Play(0.1) -- fade-in time
```

- Use `Animator:LoadAnimation`. The same method on Humanoid/AnimationController is deprecated.
- **Load once, reuse the track.** Loading on every swing leaks tracks and eventually hits the track limit, after which nothing plays. Load a character's animations when it spawns and reload on respawn (the Animator is new each time).
- **Priority** decides what wins when two tracks move the same joint: `Core` < `Idle` < `Movement` < `Action` < `Action2`–`Action4`. An attack at Idle priority gets overridden by the walk animation; set it to Action. Higher priority only overrides the joints the animation actually keys, so an upper-body-only attack keyed on arms and torso blends with the legs still walking — design animations that way on purpose.
- `track:Play(fadeTime, weight, speed)`, `track:Stop(fadeTime)`, `track:AdjustSpeed(s)`, `track:AdjustWeight(w)`. Short fades (0.1–0.2 s) hide snapping between animations.
- **Markers** tie gameplay to animation: add named markers (animation events) in the editor at the hit frame, footstep frames, the moment a projectile releases, then `track:GetMarkerReachedSignal("Hit"):Connect(...)`. Hit detection, sounds and VFX fire on the marker, not on a guessed `task.wait`. The server must still validate damage itself (roblox-combat, roblox-remote-security).
- `track.Stopped` / `track.Ended` for sequencing; `track.Length` is 0 until the animation has loaded.

## Replication

- Animations played on the **player's own character** from a LocalScript, through the character's Animator, replicate to everyone automatically. That is the right place for player animations: instant for the player, visible to all.
- **NPC** animations are played on the server (visible to everyone), or on each client for large crowds to save server work.
- An `Animator` must exist on the server for client-played animations to replicate — create it on the server or use the default one, not one made in a LocalScript.

## Replacing default character animations

The character's `Animate` LocalScript holds the idle/walk/run/jump/fall/climb animation IDs. Change the IDs inside it when the character spawns (server-side, so it applies before the script reads them), or apply a `HumanoidDescription` with the animation fields set. For a fully custom character, provide your own Animate script in `StarterCharacterScripts` named `Animate` to replace the default.

## Procedural motion

Not everything needs an authored animation. Spinning coins, bobbing pickups, doors, platforms: `TweenService` or a per-frame CFrame on the client. Looking at a target: adjust the neck/waist `Motor6D.Transform` or `C0` each frame. Skinned `Bone`s can be driven from code via `Bone.Transform` for tails, wobble and wind. `IKControl` handles feet on slopes and hands on targets.

## When it goes wrong

| Symptom | Likely cause |
|---|---|
| Nothing plays, no error | Animation not owned by the experience's owner; wrong rig type; joint/bone names don't match |
| Plays in Studio, not in the live game | Ownership (user vs group) |
| Only the local player sees it | Played on a client-created Animator, or on a rig the client doesn't own |
| Walk overrides it | Priority too low |
| Snaps between animations | No fade time; first/last frames of a loop differ |
| Character slides or jerks back | Root motion baked into the animation |
| Rig collapses into a pile | Parts not joined to the root, or everything unanchored without joints |
| Rig frozen | Limbs anchored; only the root may be |
| Mesh explodes or stretches when animated | Transforms applied after skinning, more than 4 influences, or unweighted vertices |
| Stops working after a while | Tracks loaded repeatedly until the limit |
| Stiff, robotic | Linear keys, no anticipation/overlap, everything moving in sync |

## Verify

Inspect the rig's hierarchy (joints, names, Animator present, nothing but the root anchored). Play the animation in a playtest and take several captures across its length; check console output for load failures; confirm markers fire once per play. Motion quality can't be judged from stills — say what you checked and ask the user to watch it.
