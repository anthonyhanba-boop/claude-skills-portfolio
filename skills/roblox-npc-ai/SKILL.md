---
name: roblox-npc-ai
description: Creating NPCs and enemy AI in Roblox — PathfindingService, chasing and patrolling, state machines, target selection, attacks, spawners and wave systems, and keeping many NPCs cheap. Use this whenever the user wants enemies, zombies, mobs, bosses, guards, pets that follow, shopkeepers, companions, or anything that moves on its own, or says an NPC is stuck, jittery, walks into walls, won't chase, or lags the server.
---

# NPCs and AI

Good NPCs come from three things: a clear state machine, pathfinding used only when it's needed, and a budget for how often each NPC thinks.

## Setting up an NPC

- A rigged Model with a `Humanoid`, `HumanoidRootPart` as `PrimaryPart`, nothing anchored. Keep the template in `ServerStorage` and clone it to spawn.
- After parenting to Workspace, set network ownership to the server: `npc.PrimaryPart:SetNetworkOwner(nil)`. Otherwise ownership passes to whichever player is nearest, causing stutter when it switches and letting exploiters fling or freeze the NPC.
- Tag NPCs with CollectionService (`"Enemy"`) and put stats in attributes or a config table keyed by type (health, speed, damage, aggro range, attack range, attack cooldown).
- Run all NPCs from one server module that loops over them, not a script inside each model.
- Put NPCs in their own collision group if they shouldn't push players or each other.

## State machine

Keep behaviour as explicit states with clear transitions. A typical enemy:

```
Idle/Patrol --(target within aggro range and visible)--> Chase
Chase --(within attack range)--> Attack
Attack --(cooldown done, target moved away)--> Chase
Chase --(target lost or too far for N seconds)--> Return --> Idle/Patrol
any --(health <= 0)--> Dead
```

Each think tick: pick the target, decide the state, act. Storing the state as an attribute makes debugging easy — you can see it in the Properties panel during a playtest.

## Target selection

- Iterate `Players:GetPlayers()`, take living characters, and choose the nearest within aggro range. Don't scan Workspace descendants.
- Add stickiness: keep the current target unless another is clearly closer, or NPCs flip-flop between two players.
- Optional line-of-sight raycast from the NPC's head to the target's root, excluding both characters.
- Leash: give up and return home beyond a maximum distance from the spawn point, so players can't drag enemies across the map.

## Movement: path only when needed

`PathfindingService` is asynchronous and expensive; calling it every frame per NPC is the usual cause of NPC lag and jitter.

- **Clear straight line to the target** (raycast or short distance): just `humanoid:MoveTo(targetPosition)` and refresh a few times a second. Cheap and smooth.
- **Obstructed**: compute a path and follow its waypoints.

```lua
local path = PathfindingService:CreatePath({
	AgentRadius = 2,
	AgentHeight = 5,
	AgentCanJump = true,
	WaypointSpacing = 4,
	Costs = { Water = 20 },
})

local ok = pcall(function()
	path:ComputeAsync(root.Position, targetPosition)
end)
if ok and path.Status == Enum.PathStatus.Success then
	for _, waypoint in path:GetWaypoints() do
		if waypoint.Action == Enum.PathWaypointAction.Jump then
			humanoid.Jump = true
		end
		humanoid:MoveTo(waypoint.Position)
		-- wait for arrival, but bail out if the target moved far or a newer path was requested
	end
end
```

Rules that prevent the classic bugs:

- **Recompute on a timer, not constantly**: every 0.3–1 s while chasing, sooner only if the target has moved several studs from where the path ended. Skip the first waypoint (it's the NPC's own position) to avoid a backwards hitch.
- **Cancel stale paths**: give each NPC a path id that increments on every new request; the follower loop exits when its id is no longer current. Without this, two follow loops fight and the NPC jitters.
- **`MoveTo` times out after 8 seconds**; for long legs, re-issue it or rely on closely spaced waypoints. Don't block forever on `MoveToFinished` — use a timeout.
- **Handle failure**: if the status isn't Success, fall back to direct `MoveTo` or idle and retry later, instead of erroring or freezing.
- **Stuck detection**: if the NPC has moved less than a stud in about a second while it should be moving, jump and recompute.
- Use `path.Blocked` to recompute when something moves into the route.
- `PathfindingModifier` marks regions as costly or impassable (lava, spawn rooms); `PathfindingLink` connects places a path can't otherwise cross (ladders, jump gaps, teleporters).
- Match `AgentRadius`/`AgentHeight` to the rig, or NPCs path through gaps they can't fit.

## Attacking

- Attack when within range and the cooldown has passed; apply damage on the server with `Humanoid:TakeDamage`. Re-check range at the moment of impact after the windup so players can dodge.
- Stop moving during the windup (`humanoid:MoveTo(root.Position)`) for melee, which reads better and gives players a tell.
- Play NPC animations on the server Animator for a handful of NPCs; for large numbers, have clients animate based on a replicated state attribute.
- Bosses: phases keyed to health thresholds, telegraphed attacks with a visible warning (a ground marker) before damage lands, and attacks chosen from a weighted list with per-attack cooldowns.

## Spawners and waves

- Cap the live count per spawner and globally; spawn only when below the cap.
- Only spawn near players — no point simulating enemies in an empty zone. Despawn or sleep NPCs when no player is within a large radius.
- Spawn at marked points (tagged parts or attachments), checking the spot is clear, never inside a player's view at point-blank range.
- On death: stop the NPC's AI, grant rewards on the server to the credited attacker, then remove the body after a delay (`Debris:AddItem`) or return it to a pool.
- Waves: a table describing each wave's enemy types and counts; next wave starts when the tagged-enemy count reaches zero.

## Keeping many NPCs cheap

- **Think rate by distance**: NPCs near a player think 5–10 times a second; far ones once a second or less; very far ones not at all. Stagger ticks so they don't all run in the same frame.
- Disable Humanoid states the NPC never uses (`SetStateEnabled` for Climbing, Swimming, Seated, Ragdoll, FallingDown…), which noticeably cuts Humanoid cost.
- Turn off `CanTouch` and `CanQuery` on NPC accessory parts; keep collision on the root/torso only if possible.
- Past a few dozen simultaneous humanoid NPCs, consider simpler rigs with `AnimationController`, or server-side logic on a single invisible part with the visible model rendered on clients.
- Pool and reuse models instead of cloning and destroying constantly.

See the roblox-performance skill when NPC count is the source of lag.

## Friendly NPCs

- Followers and pets: follow a point offset behind the owner; teleport to the owner when too far or stuck. Cosmetic pets are best simulated entirely on clients from an owner-has-pet attribute — no server physics at all.
- Shopkeepers and quest givers: anchored rigs with a `ProximityPrompt`; the prompt's `Triggered` on the server opens UI via a remote. No AI loop needed.

## Debugging a misbehaving NPC

Check in order: any part anchored → network owner not set to server → path status not Success (print it) → multiple follow loops running → agent size too large for the map's gaps → the map has no walkable surface connection between the points → `WalkSpeed` zero from a leftover stun.
