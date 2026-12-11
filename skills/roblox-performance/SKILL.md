---
name: roblox-performance
description: Finding and fixing lag in Roblox games — server script load, memory leaks, physics and part count, rendering cost, network/replication traffic, streaming, and mobile performance. Use this whenever the user mentions lag, low FPS, high ping, stuttering, slow loading, crashes on mobile, memory climbing, or a server "getting slower over time", and also when building anything that scales with player or object count (NPC swarms, projectiles, tycoons with many parts, large maps, per-frame loops).
---

# Roblox performance

"Lag" means several different things with different fixes. Work out which one before changing anything, otherwise it's easy to spend an hour optimising a script when the problem is 40,000 unanchored parts.

## Step 1: Identify the kind of lag

| Symptom | Likely area | Where to look |
|---|---|---|
| Low FPS for one player, others fine | Client rendering or client scripts | F9 console → client stats, MicroProfiler (Ctrl+F6), Shift+F5 FPS |
| Everyone rubber-bands, actions delayed | Server overloaded | F9 → Server tab: heartbeat below 60, Script Performance panel |
| High ping, delayed remotes, fine FPS | Network traffic | Shift+F3 network stats: KB/s in and out |
| Gets worse the longer the server runs | Memory leak | F9 → Memory, watch LuaHeap and instance counts over time |
| Long join / pop-in | Asset and instance loading | Instance count, texture sizes, StreamingEnabled |
| Fine on PC, crashes on phone | Client memory | Memory total; phones die around 1–1.5 GB |

Ask the user what they see and on which device, or measure during a playtest. Measure again after the fix — report the before and after rather than "should be faster now".

## Scripts

- **Don't poll what you can listen for.** `while task.wait() do if x.Value ~= old ...` becomes `x.Changed:Connect(...)`. Attribute, property, and tag changes all have signals.
- **Budget per-frame work.** `Heartbeat`/`RenderStepped` handlers run 60+ times a second; anything in them multiplied by object count is the first suspect. Spread work across frames (process N items per frame), or run at a lower rate (10 Hz is plenty for AI decisions, regen, zone checks).
- **One loop for many objects**, not one script per object. 500 coins each with their own spinning script is 500 threads; one client loop over tagged coins is one.
- **Put cosmetics on the client.** Spinning pickups, tweens, particles, damage numbers, sounds: the server fires one event (or sets one attribute) and each client animates locally. Tweening on the server replicates every step to every player.
- **Cache lookups in hot paths**: don't call `FindFirstChild`/`GetChildren`/`GetDescendants` every frame; keep references and update them with `ChildAdded`/tags.
- **Spatial queries are not free**: prefer `GetPartBoundsInBox/Radius` with `OverlapParams` filters at a modest rate over `Touched` on huge parts or per-frame `GetPartsInPart`. For distance checks on many objects, compare squared magnitudes or grid-bucket them.
- **Yield inside long loops** building or processing thousands of things (`if i % 200 == 0 then task.wait() end`) to avoid a frozen frame and script timeout.
- Heavy pure computation (pathfinding grids, terrain generation) can move to Parallel Luau with Actors; only worth it when profiling shows a script, not the engine, is the bottleneck.

## Memory leaks

A server that degrades over hours is almost always leaking.

- Connections never disconnected: per-player or per-character `:Connect` calls on long-lived objects (`RunService.Heartbeat`, a global signal) without a matching `:Disconnect` on leave/death.
- Tables keyed by player or character that are never cleared in `PlayerRemoving`.
- Instances removed with `Parent = nil` instead of `:Destroy()`, or still referenced from a table.
- Unbounded growth: logs, history arrays, projectile lists that only ever insert.
- Cloned UI templates not destroyed on refresh.

To confirm, note memory, have players join/leave or repeat the suspected action many times, and see whether it returns to baseline.

## Physics

- **Anchor everything that doesn't need to move.** Unanchored decorative parts are simulated forever.
- On decoration, turn off `CanCollide`, `CanTouch`, and `CanQuery`; this removes them from collision and raycast work. `Touched` connections on many parts are expensive — `CanTouch = false` wherever touch isn't used.
- Set `CollisionFidelity` to `Box` or `Hull` on meshes and unions unless precise collision matters; `PreciseConvexDecomposition` on detailed meshes is a major hidden cost.
- Weld assemblies that move together instead of leaving many jointed loose parts.
- Moving many anchored parts from script: `workspace:BulkMoveTo` beats setting CFrame one by one.
- Network ownership: physics for a part is simulated by its owner. Player-driven vehicles are smoother owned by the driver; NPCs and anything security-relevant stay server-owned. Ownership flipping back and forth causes stutter.
- Clean up debris: projectiles, dropped items, ragdolls and broken pieces need a lifetime (`Debris:AddItem` or a pooled reuse).

## Rendering (client FPS)

- Part and triangle count: merge repeated detail into MeshParts; keep `RenderFidelity = Automatic` so distant meshes drop detail. Many identical MeshParts batch well — reuse the same mesh and material.
- Avoid huge numbers of unions; export complex ones as meshes.
- Transparency between 0 and 1 is costly when layered (overdraw) — glass panes behind glass panes, big stacked particle sheets.
- Lights: limit shadow-casting lights (`Shadows = true`), especially moving ones. `CastShadow = false` on small or interior parts.
- Particles, beams, trails: cap `Rate` and lifetime; disable emitters that are off-screen/far away.
- Textures: 1024² is the ceiling and usually more than needed; many unique large textures is what exhausts phone memory.
- Humanoids are expensive. For crowds of NPCs, disable unneeded `HumanoidStateType`s, animate on the client, lower update rates for distant ones, or use non-Humanoid rigs with an AnimationController.
- UI: many BillboardGuis, constantly re-laid-out lists, and large `ClipsDescendants` scrolling frames with hundreds of children cost frame time — virtualise long lists.

## Network

- Don't fire remotes every frame. Send state changes, not continuous streams; batch several small updates into one; send at 10–20 Hz when a stream is unavoidable and interpolate on the client.
- Use `UnreliableRemoteEvent` for high-frequency data where a dropped packet doesn't matter (aim direction, cosmetic positions).
- Send small payloads: ids and numbers rather than whole tables or instances' full state; `FireClient` to those who need it rather than `FireAllClients`.
- Property changes on replicated instances are network traffic too — a server script changing a property on 1,000 parts each frame floods every client.
- Keep things clients never need in `ServerStorage`, not `ReplicatedStorage` or Workspace, so they aren't sent at join.

## Streaming and loading

- Turn on `Workspace.StreamingEnabled` for anything beyond a small map; it is the single largest win for join time and mobile memory. Consequence: on the client, parts outside the streamed radius don't exist, so client code must use `WaitForChild`, tag-added signals, or `ModelStreamingMode = Atomic/Persistent` on models that must arrive whole or always be present — never assume a workspace instance is there.
- Tune `StreamingTargetRadius`/`StreamingMinRadius` instead of leaving maps fully loaded.
- Use `ContentProvider:PreloadAsync` only for the handful of assets needed on the first screen, not the whole game.

## Order of attack

1. Measure and classify (table above).
2. Fix the largest single offender shown by the profiler/Script Performance — usually one loop, one leak, or one category of parts.
3. Re-measure. Stop when the target device runs acceptably; don't micro-optimise Luau (`local` caching of globals, avoiding `ipairs`) while a structural problem remains — modern Luau makes those gains negligible.
