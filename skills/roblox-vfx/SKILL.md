---
name: roblox-vfx
description: Designing and building visual effects in Roblox — ParticleEmitters (including flipbooks), Beams, Trails, mesh-based effects, lights, Highlights and screen effects — layered and timed into complete effects such as slashes, impacts, explosions, auras, magic and ability casts, projectiles, pickups and environmental ambience, with a client-side effect module, replication and cleanup. Use this whenever the user asks for an effect, VFX, particles, a spell or ability look, an aura, explosion, slash, trail, beam, glow, smoke, fire, lightning, or says an effect looks flat, cheap, fake, too busy, or lags — and when modelling effect meshes in Blender for Roblox.
---

# Roblox VFX

roblox-game-feel covers *when* an action deserves feedback. This skill covers *building the effect itself*. A good effect is rarely one emitter: it is several simple layers, each doing one job, fired at slightly different times.

## Anatomy of an effect

Think in three beats, and in layers within each.

| Beat | Length | Purpose | Typical layers |
|---|---|---|---|
| Anticipation | 0.1–0.5 s | Tell players something is coming | Gathering particles moving inward, growing glow, ground ring |
| Impact | 0.05–0.15 s | The hit itself; brightest and fastest | Flash, burst, shockwave ring, light pop |
| Dissipation | 0.3–1.5 s | Let it settle | Smoke, embers, fading glow, lingering sparks |

Layers to pick from for the impact: a **core** (bright, small, short), a **burst** (directional sparks/shards), a **body** (the fire/energy/smoke mass), a **ring or shockwave**, **debris** affected by gravity, a **light**, and **residue** on the ground. Three or four layers is usually enough. Each should differ in size, speed and lifetime — if they all move alike they read as one blob.

Work out the layers and timings in a short list before creating instances.

**Start from a reference image.** For an aura, ability or hit effect, get a reference picture first (the user's, or one they generate); a prompt alone gives generic "Minecraft particle" results. State the style it implies (watery ribbon, crystal, flame, stylised vs realistic) because the effect will not guess it.

**Use the user's VFX plugins when installed.** Check for installed VFX tooling (e.g. VFX Studio, a VFX editor plugin, flipbook textures in the project) and build with it instead of bare default emitters; ask the user which tools they have if unsure. Blender is fine for effect meshes (rings, slashes, crystals).

**Persistent effects must keep moving.** Auras and idle effects need constant motion (rotation, drifting particles, pulsing light). A static aura reads as broken. Attach it to the test character during development so every playtest shows it live.

**Decompose, then pick tech per part (fwjelaa method).** Break the request into components (e.g. a dragon aura = custom mesh + orbit motion + fire + trails + glowing eyes + ground ring + equip script) and choose the right tool for each: emitters, beams, trails, Blender meshes, custom flipbook textures, tweens or RunService motion. Don't force everything into particles. Agree the complexity tier first: 1 minimal, 2 standard simulator, 3 advanced (custom textures, moving geometry), 4 elite combat/collectible, 5 cinematic multi-stage. Every tier still needs polish. Timelines: combat = anticipation → charge → release → impact → residue → cleanup; auras = activation → formation → idle loop → movement response → deactivation.

**References on disk:** `C:\Vaults\fwjelaa\fwjelaa vault\80 Reference Library\vfx` (47) and `visual-refs` (425), plus his finished example `70 fwjelaa Packs\VFX\BlueSpiralPillar`. His full VFX prompt (written for the paid VFX Forge plugin, which the user doesn't have) is `70 fwjelaa Packs\VFX\fwjelaa vfx method.md`.

## Readability and style

- **Value first, then colour.** The core is near-white; colour lives in the mid and outer layers. Use two or three hues per effect, and give each element/team/rarity a consistent palette across the game.
- **Shape tells the story**: sharp streaks for fast and dangerous, round soft puffs for gentle, rings for area of effect. Gameplay-relevant shapes (hitbox area, direction) must be the clearest part.
- **Fast in, slow out**: effects that expand quickly then ease to a stop and fade feel powerful. Linear motion looks cheap. In particles that means high initial `Speed` plus `Drag`, and size curves that jump up then settle.
- Match the game's style — soft and chunky for cartoon games, thin and detailed for realistic ones. Inspect existing effects in the place first.
- Don't hide gameplay. Players must still see enemies and themselves through the effect.

## ParticleEmitter

Parent emitters to an `Attachment` (precise point, can be oriented) rather than directly to a part unless you want emission across the part's surface.

| Property | What to do with it |
|---|---|
| `Texture` | The biggest quality lever. Soft dot, spark streak, smoke puff, ring, shard. Use `search_asset` for particle textures, or draw one. White/greyscale textures tint cleanly with `Color` |
| `Color` (ColorSequence) | Hot → cool over life, e.g. white-yellow → orange → dark red |
| `Size` (NumberSequence) | Rarely constant. Pop: 0 → big fast → slowly shrink. Smoke: small → large |
| `Transparency` (NumberSequence) | Always fade out at the end; fade in too for soft things. Hard pops at spawn or death are the most common flaw |
| `Lifetime`, `Speed` (NumberRange) | Give ranges, not single values, for natural variation |
| `Drag` | Makes bursts decelerate — the fast-in/slow-out feel |
| `Acceleration` | Gravity on debris (negative Y), rising on fire/smoke (positive Y) |
| `SpreadAngle`, `EmissionDirection`, `Shape`/`ShapeStyle`/`ShapeInOut` | Cone, sphere, ring, inward-moving for charge-ups |
| `Rotation`, `RotSpeed` | Random start rotation stops textures looking stamped |
| `Orientation` | `FacingCamera` default; `VelocityParallel` for streaks and sparks that should stretch along travel; `VelocityPerpendicular` for ground rings |
| `Squash` | Stretch streaks without a new texture |
| `LightEmission` | 1 = additive glow (energy, fire, sparks); 0 = normal blend (smoke, dust, debris) |
| `LightInfluence` | 0 so glowing effects stay bright in dark scenes; 1 for smoke that should be lit by the world |
| `Brightness` | Push above 1 for a core that blooms |
| `ZOffset` | Pull the core in front of the body to fix sorting |
| `LockedToPart` | True for auras that must follow the character; false for trails of smoke left behind |
| `FlipbookLayout`, `FlipbookMode`, `FlipbookFramerate` | Animated sprite sheets (2×2, 4×4, 8×8 grids) for fire, smoke and explosions — far richer than a static puff |
| `Rate`, `Enabled` | Continuous effects only |

**One-shot effects use `emitter:Emit(n)`** with `Enabled = false`, not toggling `Enabled` with waits — emit counts are exact and timing is frame-accurate. A convention worth following: store `EmitCount` and `EmitDelay` attributes on each emitter so an effect template describes its own timing and one generic function can play any effect.

## Beams and Trails

- **Trail**: two attachments on a moving object; draws a ribbon behind it. Weapon swings (attachments at blade base and tip, enable only during the swing), projectiles, dashes. Tune `Lifetime` (0.1–0.4 s), fade `Transparency` to 1, taper with `WidthScale`.
- **Beam**: a textured ribbon between two attachments. Lasers, lightning, tethers, and — bent with `CurveSize0/1` — arcs. `TextureSpeed` scrolls the texture, which makes energy look alive; `Segments` controls curve smoothness; several thin beams with different speeds beat one thick one. Beams set flat on the ground make cheap rings and area markers.
- Lightning: a chain of short beams between jittered attachment positions, re-randomised a few times over 0.1–0.2 s.

## Mesh effects

Particles can't make large clean shapes; meshes can. Slash arcs, shockwave rings, domes, tornadoes, pillars, ground cracks and spikes are MeshParts animated with `TweenService`:

- Tween `Size` outward and `Transparency` to 1 with `Quad`/`Exponential` `Out` easing; spin with `CFrame`.
- `Material = Neon` or `ForceField` with a bright `Color` for energy; bloom does the rest.
- Parts for an effect are `Anchored`, `CanCollide/CanTouch/CanQuery = false`, `CastShadow = false`, `Massless`.
- Model these in Blender (blender and roblox-3d-modeling skills). Keep them low-poly — a slash arc is 20–60 triangles, a ring 32–64. Lay UVs out as a straight strip, with U running along the direction the effect should flow, so a gradient or streak texture maps cleanly along the shape. Model the shape at its full size and pivot it at the origin of expansion.
- Spheres, cylinders and wedges cover many cases (domes, pillars, rings via thin cylinders) without a custom mesh.

## Light, highlights, screen

- A `PointLight` that pops to high `Brightness` and fades in 0.1–0.3 s sells any explosion or flash more than extra particles. Keep `Shadows` off and `Range` modest.
- `Highlight` for flashes, charge-up glows and target marking. Only a limited number render at once (about 31), so reuse and remove them promptly.
- Screen-space: brief `ColorCorrectionEffect` tint/brightness flash, `BlurEffect` for heavy hits, `Bloom` to make neon glow. Tween in and always tween back to the stored original values. Offer a reduced-effects setting.
- Camera shake and FOV kicks: see roblox-game-feel.

## Structure, replication, cleanup

- **Effects are client-side.** The server decides what happened and tells clients (a remote with effect name, position/CFrame, and small parameters — never instances built on the server). Each client plays it. The acting player plays their own effect immediately on input and ignores the echo. `UnreliableRemoteEvent` suits purely cosmetic, high-frequency effects.
- Skip effects far from the camera or offscreen; nobody sees them.
- Keep templates in `ReplicatedStorage.Effects` as Models/Parts containing attachments with emitters, beams, lights and sounds. A single client module plays them:

```lua
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local templates = ReplicatedStorage:WaitForChild("Effects")
local Effects = {}

function Effects.play(name: string, cframe: CFrame)
	local template = templates:FindFirstChild(name)
	if not template then
		warn(`No effect named {name}`)
		return
	end

	local effect = template:Clone()
	effect:PivotTo(cframe)
	effect.Parent = workspace.Effects

	local longest = 0
	for _, item in effect:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			local delayTime = item:GetAttribute("EmitDelay") or 0
			task.delay(delayTime, function()
				item:Emit(item:GetAttribute("EmitCount") or 10)
			end)
			longest = math.max(longest, delayTime + item.Lifetime.Max)
		end
	end
	Debris:AddItem(effect, longest + 0.1)
	return effect
end

return Effects
```

- Every effect cleans itself up. For continuous emitters, set `Enabled = false`, wait the longest lifetime so existing particles finish, then destroy — destroying immediately makes particles vanish mid-air.
- Effects attached to a character (auras, weapon trails) must be removed on death and when the ability ends; tie them to a Maid/trove or the character's `Destroying`.
- For effects fired many times per second, pool the instances instead of cloning.

## Cost

Mobile pays for overdraw: large, overlapping, semi-transparent particles are the expensive ones, not small sparks. Prefer fewer, bigger, better-textured particles over many; keep bursts around 5–30 per emitter; keep lifetimes short; avoid screen-filling smoke; limit lights. See roblox-performance.

## Recipes

- **Sword slash**: trail on the blade during the swing + slash-arc mesh that scales up and fades in 0.15 s + a few `VelocityParallel` sparks along the arc.
- **Hit impact**: 1 bright core flash (large, 0.08 s) + 8–12 fast sparks with drag + small ring + light pop.
- **Explosion**: core flash → fire flipbook burst (additive) → dark smoke (normal blend, rising, long life) → debris with gravity → shockwave ring mesh → light pop. Smoke starts ~0.05 s after the flash.
- **Charge-up**: particles with `ShapeInOut = Inward` on a sphere, growing glow sphere, rising pitch sound, then release into the impact.
- **Aura**: slow rising particles `LockedToPart`, low rate, plus a soft ground ring beam; subtle, since it is always on.
- **Projectile**: neon core part + trail + low-rate particles left behind; impact effect on hit; the projectile's visual lives on the client.
- **Pickup / reward**: upward sparkle burst + ring pop + light; colour and intensity by rarity.
- **Heal / buff**: rising plus-signs or soft dots, green/gold, gentle upward beam column.
- **Ambient**: dust motes, falling leaves, fireflies, steam — very low rate, large emission volume, long lifetime, parented near the camera or to zones.

## Verify

Play the effect in a playtest and capture it mid-effect (`screen_capture`; several captures, since effects are brief), at normal gameplay camera distance and against both bright and dark backgrounds. Check: fires once per trigger, layers are timed rather than simultaneous, nothing pops in or out abruptly, it cleans up (count instances in `workspace.Effects` afterwards), and other players see it. Timing and feel are hard to judge from stills, so say what you verified and ask the user to watch it in motion.
