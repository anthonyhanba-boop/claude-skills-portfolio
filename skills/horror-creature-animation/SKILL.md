---
name: horror-creature-animation
description: Designing and animating horror monsters and heavy creatures that feel massive, predatory and alive - locomotion with real weight, predatory stalk, sprint and chase, searching, suspicious freeze and head tilt, turn-and-look, telegraphed attacks, grabs, breaking through walls and emerging from debris, stagger and recovery, breathing idles, jaw/mouth open-close and roars - with key poses and frame timings per move, plus the Roblox side (AI state to animation table, priorities, fades, markers for hits/footsteps/roars, anti-repetition, NPC playback). Use whenever the user wants a monster, creature, boss, stalker, chaser or horror enemy animated, its move set planned, or says a creature looks floaty, weightless, puppet-like, robotic or repetitive.
---

# Horror creature animation

A monster is scary when it obeys physics *and* intent: it has mass you can feel and it is clearly thinking about the player. Every move below serves one of two jobs — **sell weight** or **sell intent**. Original designs only; use real animals (big cats, gorillas, bears, spiders, crocodiles, wolves) and human performance as reference, never another game's monster.

Read **animation-principles** first (timing, overlap, cycles). Rigging: blender-rigging-weights, facial-jaw-rigging. Export: roblox-animation-pipeline. AI and pathfinding: roblox-npc-ai. Damage and hitboxes: roblox-combat. Effects and sound: roblox-vfx, roblox-audio.

## When to use

- Planning a creature's move set before animating.
- Animating any move listed below, in Blender or the Roblox Animation Editor.
- Reviewing a monster that "doesn't feel scary" — usually it is weightless or has no intent.

## Workflow

1. **Design brief (1 page).** Body plan (biped, quadruped, crawler, multi-limb), size and mass (estimate kg; a 3 m creature ≈ 400–900 kg), gait source animal, personality (patient stalker, frenzied runner, lumbering brute), what the player must read before each attack.
2. **Move set list** from the gameplay states (table in "Roblox implementation"). Each move gets: purpose, length, loop or one-shot, markers.
3. **Reference per move.** Animal footage for locomotion, human acting for the "thinking" beats (tilt, sniff, listen).
4. **Animate in priority order**: idle → walk → run/chase → attack → turn/search → special set pieces (wall break, emerge) → reactions. The idle and walk are seen 80% of the time; polish them most.
5. **Test in game at the player's camera** with the AI driving it, in the dark lighting it will live in. Fix, then polish secondary motion.

## What sells mass (applies to every move)

| Cue | How |
|---|---|
| Long anticipation and settle | Starting, stopping and turning take 1.5–3× longer than for a human |
| Spine lag | Hips lead, chest follows 2–4 f later, head 2–4 f after that; on stops the upper body keeps travelling then settles over 8–15 f |
| Foot plant | Feet hit flat and lock; body drops 3–6 cm (scaled) on each plant; recover over 4–8 f |
| Weight transfer | Body visibly shifts over the supporting limb before the next lifts |
| Secondary jiggle | Belly, jaw, loose skin, tendrils settle after impacts (damped, 2–3 oscillations) |
| Ground contact | Footstep markers fire dust, a camera shake proportional to distance, and a low thud |
| Restraint | Big creatures rarely move fast in small motions — slow, deliberate head moves are scarier than twitching |

Twitchy, insect-like speed bursts are a deliberate exception (a crawler that snaps between poses): contrast long stillness with 2–4 f snaps — still, never weightless.

## Move library

Timings in frames at 30 fps for a large biped (~2.5–3.5 m). Scale up 20–40% for bigger, down for smaller.

### Breathing idle (loop, 90–150 f)
- **Purpose**: alive while waiting; tells the player it is a living thing.
- **Keys**: inhale (chest/shoulders rise, ribs expand, slight head lift) → hold 6–10 f → exhale (longer than inhale, shoulders drop, jaw slackens slightly).
- **Variation**: 2–3 idle variants: a head twitch, a shoulder roll, a sniff, a jaw click. Pick randomly every 1–3 loops.
- **Pitfalls**: a perfectly regular sine breath (reads as machine); whole body bobbing in sync.

### Heavy walk (loop, 40–60 f per cycle)
- **Keys per step**: contact (foot plants flat, slight knee bend) → down (body drops, spine compresses, head dips 2–3 f later) → passing (body rises, free foot drags low) → up.
- **Sells weight**: big down, low foot clearance, wide stance, shoulders rolling against the hips (10–20°), arms swinging late.
- **Pitfalls**: human-light bounce; feet slipping because stride length doesn't match the AI WalkSpeed.

### Predatory stalk (loop, 50–80 f)
- **Purpose**: hunting slowly; the player should feel watched.
- **Keys**: low crouch, head stable and level (locks on target while the body moves under it), slow deliberate steps with a pause on each plant (4–8 f), shoulder blades rising.
- **Sells intent**: the head barely moves while the body flows — the classic predator "head lock".
- **Pitfalls**: bobbing head; constant speed with no hesitation.

### Sprint / chase (loop, 18–26 f)
- **Keys**: strong forward lean (20–40°), long reach, full extension, short flight phase; quadrupeds and crawlers use a gallop (both fore/hind pairs offset).
- **Sells weight**: hard plants with compression, arms pumping or clawing the ground, jaw open and loose, head driving forward.
- **Transitions**: a 10–20 f burst-start (push-off, stumble-forward lean) and a 15–25 f skid-stop with overshoot. Never blend straight from idle to full sprint.
- **Pitfalls**: running in place feeling (stride mismatch); upright posture; floaty flight.

### Search / sniff (one-shot or loop, 60–120 f)
- **Keys**: stop, head lifts and sweeps in 2–3 slow arcs (each 15–25 f), pauses to listen (head tilt 15–25°), sniff (2–3 quick chest pulses, 3–4 f each), shift weight foot to foot.
- **Sells intent**: eyes and head lead, body follows; stillness between sweeps.
- **Pitfalls**: sweeping at constant speed like a security camera.

### Suspicious freeze + head tilt (one-shot, 30–60 f)
- **Purpose**: the AI heard something — the player's warning beat.
- **Keys**: everything stops mid-motion (moving hold, not a dead freeze), 4–8 f later the head snaps toward the sound (6–10 f), slow tilt (15–30 f), ears/tendrils/jaw twitch.
- **Pitfalls**: the full body turning immediately; no beat of stillness.

### Turn and look (one-shot, 20–45 f for 90°; 35–70 f for 180°)
- **Order**: eyes (or sensing organ) → head 2–4 f later → neck/chest 3–5 f later → hips and feet last, stepping around in 2–4 steps.
- **Sells weight**: feet reposition in steps rather than spinning on the spot; body overshoots the turn by 5–10° and settles.
- **Roblox**: the AI usually rotates the root; author turn animations in place and drive the root rotation from code to match, or use procedural head look (neck `Motor6D` / `Bone.Transform`) for small turns.

### Attack / swipe / bite (one-shot, 25–60 f)
- **Phases**: anticipation 10–25 f (wind-up, the player's dodge window — exaggerate it) → strike 3–6 f (fastest frames) → impact hold 2–4 f → recovery 12–30 f (vulnerable window).
- **Markers**: `HitStart` / `HitEnd` bracketing the active frames; `Swoosh` at strike start; `Roar` if vocal.
- **Pitfalls**: short anticipation (unfair); recovery so fast the player can't punish; the hitbox not matching the visible limb.

### Grab (one-shot, 30–60 f + optional hold loop)
- **Phases**: reach (anticipation + fast lunge, arms and head extend) → catch (hand closes 2–3 f, body jolts on the "weight" of the victim) → pull back (heavy, slower, 12–20 f, body leans back) → hold loop (struggle shakes).
- **Markers**: `GrabCheck` at the catch frame (server decides success); `GrabMiss` branch animation if it fails (overreach stumble, 15–25 f).
- **Pitfalls**: a grab that connects visually but whose server check misses (or the reverse) — align marker and hitbox.

### Wall break / emerge through debris (one-shot, 45–90 f)
- **Phases**: build-up behind the wall (thuds, bulge — sound and VFX first, 30–60 f before) → impact (shoulder or both arms drive through; body compresses on contact 2–3 f) → push-through (debris falls *around* and *off* the body; the creature shakes it off) → recovery/roar (head lifts, finds the player).
- **Markers**: `WallImpact` (swap the intact wall for the broken pieces, spawn debris, camera shake), `DebrisSettle`, `Roar`.
- **Sync**: the destruction must happen on the impact frame, not when the animation starts; drive it from the marker on the server (roblox-physics for debris, roblox-vfx for dust).
- **Pitfalls**: limbs clipping through solid wall before the break; debris appearing before contact; an instant return to the chase.

### Stagger / interruption and recovery (one-shot, 20–50 f)
- **Purpose**: the player stunned or blocked it (flashlight, door slam, trap).
- **Keys**: hit reaction from the direction of the force (head/chest snap back 3–5 f), step back to catch balance (1–3 heavy steps), shake head, re-acquire target, rise into an aggressive pose.
- **Pitfalls**: an instant reset; the same reaction regardless of the hit direction (author front/left/right variants for important enemies).

### Mouth: open/close, jaw roar (one-shot, 30–70 f)
- **Roar keys**: inhale with jaw closed (chest expands, head pulls back 8–15 f) → jaw drops fast (4–8 f) past its rest open pose → hold with vibration (jaw and head shaking at 2–3 f intervals, low amplitude) → close slowly or snap shut.
- **Jaw rules**: the jaw rotates on its hinge (not translating), lips and cheeks stretch with it, the tongue lags and settles. See facial-jaw-rigging.
- **Breathing mouth**: subtle jaw open on exhale (2–5°) in idles.
- **Markers**: `Roar` at jaw-drop (audio + subtle screen shake).

## Roblox implementation

### AI state → animation

| AI state (roblox-npc-ai) | Animation(s) | Loop | Priority | Fade in/out |
|---|---|---|---|---|
| Idle / guard | Idle A/B/C (random) | yes | Idle | 0.3 / 0.3 |
| Patrol | HeavyWalk | yes | Movement | 0.2 / 0.2 |
| Stalk | Stalk | yes | Movement | 0.3 / 0.3 |
| Alert | SuspiciousFreeze → Search | no → yes | Action | 0.1 / 0.2 |
| Chase | ChaseStart → Sprint; SkidStop on lose | no / yes | Movement (cycle), Action (start/stop) | 0.1 / 0.15 |
| Attack | Swipe / Bite variants | no | Action2 | 0.05 / 0.15 |
| Grab | Grab → GrabHold or GrabMiss | no / yes | Action3 | 0.05 / 0.1 |
| Breach | WallBreak / Emerge | no | Action4 | 0.05 / 0.2 |
| Stunned | Stagger (directional) → Recover | no | Action4 | 0.05 / 0.2 |
| Taunt | Roar | no | Action | 0.1 / 0.2 |

### Rules
- **Sync speed to movement**: set Humanoid/agent speed so the cycle's stride matches it (stride length per cycle ÷ cycle seconds = studs/s). For speed changes, `track:AdjustSpeed(actual / authored)` within **0.8–1.25**; outside that, switch clips (walk → run) instead of stretching.
- **Markers drive gameplay**: `Footstep`, `HitStart`, `HitEnd`, `GrabCheck`, `WallImpact`, `Roar`. Connect with `GetMarkerReachedSignal`; the server validates hits (roblox-combat). Never use `task.wait` guesses for timing.
- **Anti-repetition**: random idle variant picks, ±5% `AdjustSpeed` on idles, two attack variants alternated with a no-repeat rule, randomised pause lengths in search.
- **Playback location**: play NPC animations on the server's Animator for a few monsters (simple, replicated). For hordes, play on each client from replicated state attributes to save server and bandwidth cost (roblox-performance).
- **Load once**: load every track when the creature spawns, keep the references, stop rather than reload.
- **Collision**: a skinned monster's mesh is visual; movement and hits use simple invisible parts (see roblox-animation-pipeline: collision proxy).
- **Sound and VFX**: footsteps scale volume and shake with mass and distance; roars duck the music briefly (roblox-audio); dust on plants and impacts (roblox-vfx).

## Best practices

- Contrast is the scare: long stillness, then sudden committed motion.
- Telegraphs are a fairness contract — exaggerate wind-ups, then deliver fast.
- Give it habits (a head twitch, a sniff) that repeat irregularly — personality without spamming.
- Keep the head readable at gameplay distance: the head and its direction tell the player what it is about to do.
- Animate in the final lighting; silhouette against fog/darkness matters more than detail.

## Common mistakes

- Humanoid-light timing on a huge body (floaty).
- Body, head and limbs all moving together (puppet).
- Spinning in place to turn.
- Foot sliding because the AI speed and stride disagree.
- Attacks without a readable wind-up; hitboxes not matching the limb.
- One idle loop on repeat — players notice within seconds.
- Wall breaks where destruction isn't tied to the impact frame.
- Copying a famous game's monster pose set or design.

## Quality standard / review checklist

- [ ] Each move has a purpose (weight or intent) and a reference.
- [ ] Spine lag and settle visible on starts, stops and turns.
- [ ] Feet plant and lock at the in-game movement speed.
- [ ] Attack wind-ups ≥ 10 f and readable from the player camera; recovery leaves a punish window.
- [ ] Markers placed and fired once per play; server-side checks line up with the visible contact.
- [ ] Idle has ≥ 2 variants; nothing visibly loops within 10 s of watching.
- [ ] Turns step around; head leads, body follows.
- [ ] Wall break: sound/VFX build-up, destruction on impact frame, recovery beat.
- [ ] Tested in game, in final lighting, with the AI driving, more than once.
- [ ] `anim_audit.py` (roblox-animation-pipeline) passes: no unintended linear keys, loops seamless, no root motion in cycles.

## Roblox compatibility

- Custom monster rigs: skinned mesh with Bones or Motor6D parts, `AnimationController` + `Animator` (or a Humanoid if you want Humanoid movement). Details and export: roblox-animation-pipeline.
- One animation per FBX export; each published animation has an ID owned by the experience owner (user or group).
- Specs (bones, influences, triangles): `~/.claude/skills/gamedev-skill-library/references/roblox-specs.md`.

## Trusted docs

- Roblox animation overview: https://create.roblox.com/docs/animation
- Roblox Animator / AnimationTrack API: https://create.roblox.com/docs/reference/engine/classes/AnimationTrack
- Blender Graph Editor: https://docs.blender.org/manual/en/latest/editors/graph_editor/index.html
- Blender armature posing: https://docs.blender.org/manual/en/latest/animation/armatures/posing/index.html
