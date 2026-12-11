---
name: roblox-game-feel
description: Adding polish and "juice" to a Roblox game — sound effects and music, particles, camera shake and FOV kicks, hit feedback, tweens, pop-ups and reward celebrations, haptics — implemented client-side and cheaply. Use this whenever the user says the game feels boring, flat, stiff, cheap, or unsatisfying, asks to make something feel better/juicier/more polished, wants effects, VFX, SFX, screen shake, damage numbers, or reward animations, and whenever you finish a core mechanic that currently gives no feedback.
---

# Game feel

Players judge a Roblox game in the first minute, mostly on how actions feel. A coin that vanishes silently and a coin that pops, chimes, and flies to the counter are the same mechanic; only one is satisfying. Every player action should answer back through at least two channels: something seen and something heard.

This skill decides which feedback an action needs. For building the pieces in depth, see roblox-vfx (effects), roblox-audio (sound) and roblox-rigging-animation (animation).

## Principles

- **Feedback runs on the client.** The server decides what happened and tells clients; each client plays the effects. Effects driven from the server arrive late, replicate every step to everyone, and cost server time. For the player's own actions, play feedback immediately on input without waiting for the server.
- **Scale feedback to importance.** A footstep is subtle; a level-up takes over the screen for a second. If everything shakes the camera, nothing feels big.
- **Short and snappy.** Most feedback lasts 0.1–0.4 s. Long animations that block input feel sluggish.
- **Reuse.** Build a small client effects module (`Effects.play("CoinCollect", position)`) so every system triggers effects by name, and effects can be tuned in one place.

## Feedback checklist per action

For any action, ask which of these it has, and add the cheap missing ones:

| Channel | Examples |
|---|---|
| Sound | Click, whoosh, impact, chime; pitch varied slightly each time |
| Motion on the object | Squash/pop scale, recoil, bounce, spin |
| Particles | Burst on impact/collect, trail on fast things |
| Light/colour | Flash white on hit, `Highlight` pulse, brief glow |
| Camera | Small shake, FOV kick, slight zoom |
| UI | Number pops and ticks up, icon bounces, floating "+10" |
| Haptics | Short controller/phone rumble on impacts |

## Sound

- Play UI and personal feedback sounds on the client with `SoundService:PlayLocalSound(sound)` or a Sound under `SoundService`/the UI.
- 3D sounds: parent the Sound to a part or attachment at the source; set `RollOffMinDistance`/`RollOffMaxDistance` so it fades sensibly.
- Vary repetitive sounds: `sound.PlaybackSpeed = 0.95 + math.random() * 0.1`. Identical repeats are what make audio grating.
- Route sounds through `SoundGroup`s (Music, SFX, UI) so a settings menu can offer volume sliders.
- Music should sit well under effects (volume around 0.2–0.4) and crossfade between tracks with tweens on `Volume`.
- For frequent sounds, clone from a template and `Destroy` on `Ended`, or reuse a small pool, to avoid cutting off the previous play.
- Use `search_asset` for audio when Studio tools are available, and check the sound actually plays — some marketplace audio isn't permitted for the experience.

## Particles, beams, trails

- For one-shot bursts, keep a disabled `ParticleEmitter` and call `emitter:Emit(count)`; don't toggle `Enabled` on and off with waits.
- Put effect templates in `ReplicatedStorage`, clone to an Attachment at the position, emit, and clean up with `Debris:AddItem` after the longest particle lifetime.
- `Trail` between two attachments for swings and fast projectiles; `Beam` for lasers and tethers.
- Keep counts modest (5–30 per burst) — mobile devices pay for every particle. See roblox-performance.

## Camera

Camera effects are strong, so keep them small.

- **Shake**: offset the camera for a brief time with decaying random or noise-based motion. Simplest safe approach is tweening `Humanoid.CameraOffset` from a small random offset back to zero; for richer shake, apply a CFrame offset each frame in a `RenderStepped` binding after the default camera update and let it decay. Magnitude under a stud, duration 0.15–0.4 s.
- **FOV kick**: tween `Camera.FieldOfView` up a few degrees on sprint/dash/big hits and back. Always restore to the stored base value so repeated kicks don't drift.
- Offer a setting to reduce or disable shake; some players get motion sick.
- Never take control away (`CameraType = Scriptable`) for feedback effects; that's for cutscenes only, and must always be restored.

## Hits and impacts

A satisfying hit stacks several small effects in the same instant:

1. Impact sound with pitch variation.
2. Victim flashes — a `Highlight` with white fill fading out over ~0.15 s (reuse one Highlight per character; only a limited number render at once).
3. Particle burst at the contact point.
4. Floating damage number: a `BillboardGui` that rises and fades over ~0.6 s, bigger and differently coloured for crits.
5. Small camera shake for the attacker and a stronger one for the victim.
6. Hit-stop: pause the attacker's animation for 0.05–0.1 s by setting the track speed to 0 and back (`track:AdjustSpeed`). Tiny, but it's what makes hits feel heavy.

## Rewards and progression

Collecting and earning is the heart of most Roblox games; make it visible.

- Pickup: object scales up and fades (or flies toward the player), chime, particles.
- Currency counter: tick the number up over ~0.4 s rather than snapping; pop the icon with a `UIScale` tween (1 → 1.2 → 1).
- Floating "+25" near the pickup or the counter.
- Big moments (level up, rare drop, rebirth): a banner or full-screen flash, a distinct fanfare, particles around the character, a brief pause on gameplay UI. Rarity should be obvious from colour and intensity.
- Progress bars tween to their new value instead of jumping.

## UI feel

- Buttons: scale to ~1.05 on hover (PC), ~0.95 on press, back on release, each with a short tween and a click sound. Animate a `UIScale`, not Size.
- Menus open with a quick scale/fade-in and close slightly faster than they open.
- Notifications slide in, hold, slide out; queue them rather than stacking overlaps.

See the roblox-ui skill for layout and tween details.

## Haptics

On gamepad and supported phones, a short rumble on impacts and big rewards adds a lot for little work. Check support first and keep pulses brief (under 0.3 s); always stop the motor afterwards.

## Movement feel

If moving around feels stiff: a slight FOV increase when sprinting, footstep sounds matched to material, a small landing puff and camera dip after falls, and a brief acceleration ramp instead of instant speed changes. Tilt or lean effects should be subtle.

## Doing it in practice

When asked to make something "feel better", play it first (playtest, screenshot) and list which channels in the checklist are missing. Add sound and one visual effect first — they give the most improvement per minute — then camera and UI. Verify by playtesting that effects fire once per action (not once per limb or per frame) and that they clean themselves up.
