---
name: roblox-combat
description: Building combat and tool systems in Roblox — melee and ranged weapons, hitboxes, raycasts and shapecasts, projectiles, damage, cooldowns, combos, knockback, stuns, blocking, abilities, and attack animations — so they feel responsive but stay server-authoritative. Use this whenever the user wants a sword, gun, punch, ability, skill, magic attack, Tool, damage system, health/death handling, or PvP/PvE fighting of any kind, or says hits don't register, feel delayed, or can be exploited.
---

# Combat and tools

The tension in every Roblox combat system: the attacker wants instant feedback, but only the server can be trusted with damage. The standard answer is **client shows, server decides**. Read the roblox-remote-security skill alongside this one.

## The flow

1. **Client input** → play the animation, sound and effects immediately on the attacker's own screen, and fire a remote with the minimum needed (which attack, aim direction or target).
2. **Server validates** → attacker alive, weapon equipped and owned, cooldown elapsed by the server clock, not stunned, target plausible. Then the server computes the damage and applies it.
3. **Server tells other clients** → they play the attack's effects locally. The attacker skips what it already played.

Never let the client send damage numbers, and never let "I hit X" pass without a server-side range check.

## Choosing a hit detection method

| Method | Good for | Notes |
|---|---|---|
| `workspace:Raycast` | Hitscan guns, lasers, line-of-sight checks | Cheap and exact. Use `RaycastParams` to exclude the attacker. |
| `workspace:Blockcast` / `Spherecast` | Thick beams, sword sweeps, dashes | A moving shape; catches what a thin ray misses. |
| `workspace:GetPartBoundsInBox` / `GetPartBoundsInRadius` | Melee swings, explosions, AoE | Query a box in front of the attacker at the moment of impact. Use `OverlapParams`. |
| `Touched` on a hitbox part | Rarely | Unreliable for fast or anchored parts and fires per limb; avoid for weapons. |

For any query result, resolve each part to a character once:

```lua
local function charactersFrom(parts: { BasePart }, exclude: Model?): { Model }
	local seen, out = {}, {}
	for _, part in parts do
		local model = part:FindFirstAncestorOfClass("Model")
		local hum = model and model:FindFirstChildOfClass("Humanoid")
		if model and hum and hum.Health > 0 and model ~= exclude and not seen[model] then
			seen[model] = true
			table.insert(out, model)
		end
	end
	return out
end
```

### Where to run detection

- **Melee**: run the box query on the server at the hit moment, positioned from the server's view of the attacker. Simple and secure; slightly generous box size hides latency.
- **Hitscan guns**: the client raycasts for instant feedback and sends origin + direction; the server checks the origin is near the character's real position, re-raycasts, and applies damage from its own result.
- **Projectiles**: don't use physical parts flying under server physics for fast bullets — they tunnel and stutter. Simulate on the server with stepped raycasts each frame (position += velocity × dt, raycast between old and new position), and have each client render its own visual bullet. Slow, dodgeable projectiles can be real parts.

Allow a latency tolerance in distance checks (roughly the target's speed × 0.2–0.3 s) so legitimate hits on moving targets aren't rejected.

## Damage, state and cooldowns

- Keep weapon stats (damage, range, cooldown, knockback) in a server-side config table keyed by weapon id.
- Apply damage with `Humanoid:TakeDamage(n)` — it respects ForceFields (spawn protection). Setting `Health` directly ignores them.
- Track per-character combat state on the server: last attack time per weapon, stunned-until, blocking, invulnerable-until. Attributes on the character work well and replicate for UI.
- Record the last attacker on the victim (attribute or table with a timestamp) so kills can be credited when `Humanoid.Died` fires; expire it after several seconds.
- Team checks and safe zones belong in the one server function that applies damage, so no attack can bypass them.
- Clean per-character state on death and on `PlayerRemoving`.

## Animations

- Load through the `Animator`: `humanoid:FindFirstChildOfClass("Animator"):LoadAnimation(anim)`. Load once per character and reuse the track; loading per swing leaks tracks.
- Play attack animations on the attacker's client — character animations played by the owning client replicate to everyone automatically.
- Time the hit to the animation with a marker (`track:GetMarkerReachedSignal("Hit")`) on the client for effects; on the server use a fixed windup delay from config, since the server shouldn't depend on client animation timing.
- Animations only load if they are owned by the game's owner (user or group). If an animation silently doesn't play, ownership is the first thing to check — tell the user rather than debugging code.
- Set animation priority to `Action` so attacks override walking.

## Knockback and movement effects

A player's character is physically simulated by that player's client, so forces applied by the server to a player character are unreliable. Options:

- Server fires the victim's client, which applies `HumanoidRootPart:ApplyImpulse(direction * power * rootPart.AssemblyMass)` or a short-lived `LinearVelocity`. An exploiter can ignore their own knockback; accept that, or pair with server position checks.
- NPCs are server-owned, so apply impulses to them directly on the server.
- Stuns: set `WalkSpeed`/`JumpPower` to 0 on the server and restore after; store the original values instead of assuming 16.
- Ragdolls and dashes follow the same ownership rule.

## Tools

- A `Tool` in `StarterPack` or cloned into `Backpack` from `ServerStorage` on the server. Never clone tools from a client request without checking ownership.
- `Tool.Activated` on the client for input; `Equipped`/`Unequipped` to set up and tear down animations, UI and connections — disconnect everything on unequip.
- `RequiresHandle = false` for abilities with no held object.
- On the server, confirm the tool is actually in the player's character (`tool.Parent == player.Character`) before honouring its remote.
- One shared weapon module driven by config beats a copied script inside every tool.

## Making it feel good

Feedback sells the hit more than numbers do: hit sound, a flash or `Highlight` on the victim, damage numbers, slight camera shake, and a brief pause in the attacker's animation on contact. Do all of it on clients. See the roblox-game-feel skill.

## Testing

Use Studio's local server test with two players to check that hits register for both sides, that effects show for the non-attacker, and that cooldowns can't be bypassed by spamming. With only a single playtest available, test against an NPC dummy and tell the user that PvP needs a two-player test.
