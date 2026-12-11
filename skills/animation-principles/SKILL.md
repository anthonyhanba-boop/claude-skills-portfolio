---
name: animation-principles
description: Animation craft that makes motion feel alive instead of robotic - the 12 principles turned into concrete frame counts at 30 fps, spacing and easing, Blender F-curve shapes, weight and momentum, body mechanics (balance, weight shift, hip/shoulder counter-rotation), anticipation, follow-through, overlap, secondary motion, contact and impact, walk/run/sprint cycle key poses, transitions and blending, and facial-expression basics, plus a strict anti-robotic review checklist. Use whenever authoring, fixing or reviewing any character, creature, prop or camera animation (Blender, Roblox Animation Editor, Moon Animator), or when the user says an animation looks stiff, floaty, weightless, robotic, linear, repetitive or AI-made.
---

# Animation principles: motion that has weight

Engine-agnostic craft. For Roblox mechanics (rigs, priorities, playback code) see **roblox-rigging-animation**; for making a move from a reference clip see **make-anim**; for exporting see **roblox-animation-pipeline**; for monsters see **horror-creature-animation**.

All timings below are frames at **30 fps** (Roblox's working rate). 1 s = 30 f.

## When to use

- Before keying anything non-trivial: plan poses and timing here first.
- When reviewing an animation (yours or the user's) — run the checklist at the end.
- When something "feels wrong" but nothing is technically broken.

## Workflow

1. **Reference.** Video of the real action (filmed, found, or acted out). Step through it and write a timing chart: frame numbers of each key event (anticipation start, launch, contact, settle). Never invent timing from imagination for realistic motion.
2. **Thumbnail the story poses.** 3–6 keys that read as silhouettes with no motion: anticipation, extreme, contact, recoil, settle. Check each from the game camera — if the silhouette doesn't read, the animation won't.
3. **Block in stepped (CONSTANT) interpolation.** Poses only, timing only. Play it: does the timing feel right with nothing in between? Fix timing here; it is 10× cheaper than later.
4. **Breakdowns.** Add the in-between pose that defines the arc and the spacing (where the limb passes, which part leads). Breakdowns carry most of the personality.
5. **Spline (Bezier) and clean curves.** Switch to Bezier, open the Graph Editor, fix overshoots, flat spots and accidental hitches. Ease where mass slows; do NOT ease everything.
6. **Offset and overlap.** Shift child parts 1–4 f later than their parents (spine → neck → head; shoulder → elbow → hand; tail base → tip). This single pass removes most "robotic" feel.
7. **Secondary motion and polish.** Breath, fingers, eye darts, cloth/tail settle, micro-holds that never fully freeze (a "moving hold" drifts 1–3%).
8. **Review in context**: in the engine, at game speed, from the player's camera, with other animations blending in and out. Fix, repeat.

## The principles as numbers

| Principle | Concrete rule |
|---|---|
| Timing | Light/fast things: few frames; heavy things: more frames *for the same distance*. A human jab 6–9 f total; a heavy overhead smash 25–40 f. |
| Spacing / easing | Close keys = slow, wide = fast. Ease-out of rest (slow start), ease-in to rest (slow stop). Impacts get **no** ease-in: fastest frame is the one before contact. |
| Anticipation | Opposite direction first. Size scales with the action: 3–6 f for quick moves, 10–20 f for heavy ones, up to 30+ f for a telegraphed boss attack. Gameplay attacks need readable anticipation (≥ 8 f for an enemy hit the player should dodge). |
| Follow-through | After the main action stops, loose parts continue: arms overshoot 2–6 f then settle, tails/hair/cloth settle over 8–20 f. |
| Overlapping action | Parts don't start or stop together. Offset 1–2 f per joint down a chain; more for heavier/looser parts. |
| Slow in / slow out | Bezier handles flat at rest poses; steep in the middle. Avoid long flat "auto-clamped" plateaus mid-motion (they read as hitches). |
| Arcs | Hands, heads, feet, tail tips travel on arcs. Check with motion paths (Blender: Pose → Motion Paths). Straight-line paths = robot. |
| Secondary action | Supports the main action without competing: breath rise, a head shake on a stumble, fingers curling on a grab. |
| Squash & stretch | Realistic: tiny (spine compression on landing, cheek squash on jaw close). Stylised: volume-preserving, stronger. Never change perceived volume. |
| Exaggeration | Push key poses 10–30% past real reference for game readability at distance. Push poses, not timing. |
| Solid drawing → solid posing | Weight on a clear support; no twinning (left and right limbs mirrored); asymmetry in every pose. |
| Appeal | Clear silhouette per key pose, a line of action through the spine. |

## Weight, momentum and body mechanics

- **Centre of gravity (COG) over the support base** in every static or slow pose. If the COG leaves the base, the body must be falling or stepping to catch itself.
- **Weight shift before a step**: hips move over the standing foot *before* the other foot lifts (2–6 f lead).
- **Counter-rotation**: hips and shoulders rotate opposite ways in walks, runs and throws (typical 5–15° each in a walk, more in a run/throw). Arms swing opposite to legs.
- **Momentum carries**: a stopping body overshoots its stop pose (torso tips forward 3–8°, settles over 6–12 f). A starting body leans into the direction first.
- **Heavier = slower to start and stop, not slower to move.** Big mass gets longer ease-outs/ease-ins and larger settles; its peak speed can still be high.
- **Ground reaction**: on landing, the hips drop past the rest height (compression, 2–4 f), then recover (4–8 f). Feet plant flat and **lock** — sliding feet are the most visible error in games.
- **Push-offs**: power comes from the ground — knee and ankle extend, then hip, then spine (a wave up the chain, ~1 f per joint).

## Contact and impact

- The frame before contact is the fastest; the contact frame is the extreme.
- Hold 2–4 f on impact (a "hit-stop") for readable gameplay hits; heavy hits up to 6 f with a camera/VFX cue (roblox-game-feel).
- Recoil: bounce back 15–40% of the travel distance over 3–6 f, then settle.
- Smears and multi-limbs only in stylised work, and only for 1–2 f.

## Cycles

Frame counts at 30 fps for an average adult human; scale up for big creatures, down for small ones.

| Cycle | Cycle length | Key poses per step (half-cycle) |
|---|---|---|
| Walk | 30–36 f per full cycle (15–18 f per step) | **Contact** (heel strikes, legs widest) → **Down** (weight absorbed, hips lowest, 3–4 f after) → **Passing** (free leg passes standing leg, hips rising) → **Up** (pushing off, hips highest) → next Contact |
| Jog | 20–24 f | Contact → Down → Passing → Up, flight phase short |
| Run | 16–20 f | Contact → Down (deep) → Push-off → **Flight** (both feet off, 2–4 f) |
| Sprint | 12–16 f | Strong forward lean (10–20°), high knees, long flight, arms pumping in a straight front-back line |

- Hips trace a figure-8: up/down (≈ 2–5 cm walk, more in a run) and side-to-side over the standing foot.
- The head stabilises: it bobs less than the hips; eyes stay level.
- Loops: first and last frame identical, **including curve tangents** (Blender: make the curves cyclic, F-Curve modifier Cycles, then check the seam in the Graph Editor).
- In-place cycles for game characters (root stays put; the engine moves the character).
- Vary cycles you'll see side by side: two idle variants, slightly different gait speeds.

## Transitions and blending

- Engine blends interpolate poses linearly between clips — a 0.1–0.2 s fade hides small pose differences, not large ones.
- Design **shared hub poses**: idle, walk and run all pass through a compatible neutral so blends don't twist limbs.
- Start/stop transitions (idle → walk start, run → stop with a skid) sell momentum far more than a raw blend.
- Avoid big rotations (> 90°) between blended clips on the same joint: linear blends shortcut through the body.
- Upper-body-only actions (attacks while walking) must key only upper-body joints, so the locomotion keeps the legs.

## Facial expression basics

- Eyes lead everything: an eye dart happens 2–4 f before the head turns; blinks take 4–6 f (close fast ~2 f, open slower ~3 f) and often accompany head turns.
- Brows carry emotion; mouth corners carry the mood; the jaw carries effort and volume.
- Asymmetry in every expression (one brow higher, one corner pulled more) — symmetric faces look like masks.
- Mouth shapes (lip-sync): hit the open vowels, close for M/B/P, don't key every letter; lead the audio by 1–2 f.
- For Roblox dynamic heads, expressions are built from FACS poses — see facial-jaw-rigging.

## Best practices

- Block in **stepped** (constant) keys first, golden poses only. Judge the poses and timing before splining, then
  switch to Bezier and add breakdowns.
- Work from reference every time: filmed yourself, animal footage, or the user's clip (make-anim's timing sheet).
  Write the timing chart (key frame numbers) before keying.
- Polish in layers: hips/COG → spine and head → limbs → overlap (tails, jaw, cloth) → face and eyes.
  Never polish fingers while the body pass is still wrong.
- Polish in the Graph Editor, not the Dope Sheet. Curves show easing problems the viewport hides.
- Judge silhouettes at game-camera distance and FOV, not in close-up.
- Watch at real speed with footstep markers or sound, then review again on the next pass with fresh eyes.

## Common mistakes

| Mistake | What it looks like | Fix |
|---|---|---|
| Everything keyed on the same frames | Robot, puppet | Offset chains 1–4 f |
| Linear interpolation left in | Mechanical constant speed, pops at keys | Bezier + intentional easing |
| Ease on every key (auto-clamped everywhere) | Floaty, mushy, no impact | Remove ease-in into impacts; sharpen tangents |
| Perfect symmetry / twinning | Mannequin poses | Offset left/right in time and angle |
| Full freezes (held poses with zero motion) | Character "dies" | Moving holds, breathing |
| Foot sliding | Ice-skating | Lock planted feet; match cycle stride to game walk speed |
| Same timing for light and heavy | No mass | Re-time: heavy = longer anticipation and settle |
| No anticipation on gameplay attacks | Unfair, unreadable hits | ≥ 8 f readable wind-up for enemy attacks |
| Root motion baked into an in-place cycle | Rubber-banding in engine | Zero root translation in loops |
| Over-simplified keys (decimated on export) | Lost overlap and texture | Keep keys; see roblox-animation-pipeline |

## Quality standard — anti-robotic checklist

Pass all before calling an animation done:

- [ ] Timing matches a reference (or a written timing chart) — not guessed.
- [ ] Every key pose reads as a silhouette from the game camera.
- [ ] Clear line of action; no twinning; COG over support in grounded poses.
- [ ] Anticipation sized to the mass and the gameplay need.
- [ ] Follow-through and overlap: no two connected parts start and stop on the same frame.
- [ ] Arcs checked with motion paths on hands, head, feet, tail tip.
- [ ] No linear interpolation unless deliberate (mechanical parts).
- [ ] Contacts: fastest frame before impact, readable hold, recoil and settle.
- [ ] Feet lock on plants; no sliding at game movement speed.
- [ ] Loops are seamless (pose *and* tangent) — scrub the seam.
- [ ] Moving holds; breathing; eyes alive.
- [ ] Blends into and out of its neighbours (idle, walk, hit react) without popping or limb twisting.
- [ ] Watched at full speed in the engine, several times, from the gameplay camera — not judged from stills.

Report honestly: if you could only check curves and stills, say the motion itself still needs to be watched.

## Roblox compatibility

- Author at 30 fps; Roblox plays keyframes at their times, so fps mismatches change timing.
- Roblox blends linearly between tracks with the fade you pass to `Play()`; design hub poses accordingly.
- Bezier easing survives FBX import as baked keys — keep enough keys (don't decimate), see roblox-animation-pipeline.
- Priorities decide which clip owns a joint; key only the joints a clip should control (roblox-rigging-animation).
- Run `roblox-animation-pipeline/scripts/anim_audit.py` to catch linear keys, broken loops and root motion before export.
- Specs: `~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`.

## Trusted docs

- Blender Graph Editor (F-curves, interpolation, handles): https://docs.blender.org/manual/en/latest/editors/graph_editor/index.html
- Blender F-Curve modifiers (Cycles): https://docs.blender.org/manual/en/latest/editors/graph_editor/fcurves/modifiers.html
- Blender motion paths: https://docs.blender.org/manual/en/latest/animation/motion_paths.html
- Roblox animation overview: https://create.roblox.com/docs/animation
