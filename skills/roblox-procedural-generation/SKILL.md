---
name: roblox-procedural-generation
description: Procedural generation for Roblox that looks designed, not random - seeded Random and math.noise (octaves, domain warp, its 256 period and integer-zero gotcha), chunked worlds that stream well (StreamingEnabled, Model.ModelStreamingMode), smooth terrain with Terrain:WriteVoxels (resolution 4, grid-aligned, 4,194,304-voxel limit), room-and-corridor and BSP dungeons, WFC-style tiles, modular kits with attachment connectors, GetPartBoundsInBox overlap checks, reachability by flood fill or pathfinding, weighted loot and spawn tables, server-vs-client generation, frame and part budgets. Includes a typed, seeded ChunkGenerator with a test script. Use for random or infinite maps, dungeons, roguelike runs, generated terrain, biomes, scattered props, loot tables, seeds, or when generation lags, repeats, looks samey or produces unreachable areas.
---

# Procedural generation for Roblox

Procedural content is only worth it when the rules produce places a player can read: a landmark to
steer by, routes that go somewhere, and composition (foreground/mid/background). Pure noise produces
the "AI-random" look the user's global rules forbid. The job is **authored rules + curated pieces +
seeded variation + validation**, never "random parts in a box".

Related skills (don't duplicate them): **make-map** (hand-built, finished maps), **roblox-building**
(scale, lighting, materials), **lihfolk:lihfolk-worldbuilding** (layout critique, landmarks),
**roblox-performance** (budgets, MicroProfiler), **blender-geometry-nodes** (procedural meshes in Blender,
baked before import).

## Purpose
Generate worlds, dungeons, props, loot and spawns that are reproducible from a seed, cheap to run,
streaming-friendly, always playable (reachable, no overlaps), and that read as designed.

## Required knowledge
Verified on create.roblox.com on **2026-11-10** (in-app browser; curl is bot-blocked with 502):

| API | Fact that matters | Source |
|---|---|---|
| `math.noise(x, y?, z?)` | Perlin. Usually in [-1, 1] but **can exceed it**, so clamp. Returns **0 at integer coordinates**. **Repeats every 256** on each axis. Missing args = 0 | /docs/reference/engine/libraries/math |
| `Random.new(seed?)` | Seed is truncated toward zero, so 0, 0.99 and `math.random()` all give the same generator. Valid range ±9,007,199,254,740,991. `NextInteger(min,max)` is inclusive; `NextNumber()` gives [0,1]; `Shuffle` is Fisher-Yates and errors on arrays with holes; also has `Clone()` | /docs/reference/engine/datatypes/Random |
| `Terrain:WriteVoxels(region, 4, materials, occupancy)` | Resolution **must be 4**. Region must be **grid-aligned** (`Region3:ExpandToGrid(4)`). At most **4,194,304 voxels** per call. Arrays are `[x][y][z]` and must exactly match the region size in voxels. Occupancy is 0..1 | /docs/reference/engine/classes/Terrain |
| `Terrain:FillRegion(region, 4, material)` | Grid-aligned, resolution 4 (used here to clear chunks with Air). `FillBlock`, `FillBall` and `FillCylinder` exist. `TerrainRegion` from `CopyRegion` **does not replicate** | same |
| `WorldRoot:GetPartBoundsInBox(cframe, size, overlapParams)` | Tests **bounding boxes**, not exact shapes. Use `GetPartsInPart` when shape accuracy matters. `OverlapParams` sets include/exclude, MaxParts and collision group | /docs/reference/engine/classes/WorldRoot |
| `Enum.ModelStreamingMode` | Default, **Atomic** (streams as one unit), **Persistent** (never streamed out, sent before `PersistentLoaded`), PersistentPerPlayer (`Model:AddPersistentPlayer`), Nonatomic | /docs/reference/engine/enums/ModelStreamingMode |
| Workspace streaming | `StreamingEnabled`, `StreamingMinRadius`, `StreamingTargetRadius`, `StreamOutBehavior`, `StreamingIntegrityMode` and `ApplyRecommendedStreamingSettings()` exist. `Workspace.ModelStreamingBehavior` is **not scriptable** (set it in Studio) | /docs/reference/engine/classes/Workspace |

**Unverified:**
- Whether `Model.ModelStreamingMode` can be set from a script at runtime. The kit wraps it in `pcall` and warns if it fails.
- Exact default streaming radii.
- Per-call performance numbers.

Measure them in the target place.

## When to use
- Infinite or large worlds, biomes, generated terrain, rerollable arenas.
- Roguelike runs, dungeons, procedural rooms, daily-seed challenges.
- Scattering props, loot and enemy spawns by rule instead of by hand.
- A generator that lags, repeats, looks samey, places things inside each other, or makes unreachable areas.

Don't use it for a hub, lobby or showcase area. Hand-build those (make-map); players judge the game there.

## Workflow
1. **Design the rules before code.** Write 5-10 lines:
   - what the player does in this space;
   - the landmark(s) every layout must have;
   - which routes must exist (spawn → objective → exit);
   - the hand-authored pieces (rooms, set-pieces, props);
   - what varies (layout, rotation, dressing, loot).
   Draw 2-3 target layouts by hand. The generator must be able to produce them.
2. **Pick the method** (table below). The cheapest method that meets the rules wins.
3. **Seed everything.** One world seed, and per-chunk or per-room seeds derived from it with
   `ChunkGenerator.chunkSeed`. Use `Random` objects, **never `math.random`** for anything that must be
   reproducible: its sequence is shared global state and changes with call order.
4. **Generate in budgeted steps:** layout → validate → geometry → dressing → spawns/loot. Yield on a
   time budget (2-4 ms per frame) instead of every N iterations.
5. **Validate every result:**
   - no overlaps (GetPartBoundsInBox against what this generator placed);
   - reachability (flood fill on the layout grid, or `PathfindingService` for key routes);
   - the landmark is visible from spawn;
   - part, triangle and voxel counts are inside budget.

   Reject and reroll with the next seed, or patch (carve a ramp, remove a blocker).
6. **Review it like a level designer.** Generate 10 seeds, screenshot each from the player camera and top-down,
   and fix the rules that produce dull or broken results. Keep a list of "golden seeds" for regression tests.
7. **Ship:**
   - Log the seed with every bug report.
   - Store the seed, not the world, if it must persist.
   - Version the generator (`GEN_VERSION`): a rule change alters every seed's output.

### Choosing a method
| Need | Method |
|---|---|
| Rolling landscape, biomes | Layered `math.noise` (octaves) + domain warp → `WriteVoxels` per chunk (the kit) |
| Biome map | Second, very low-frequency noise (or Voronoi on seeded points) picks biome; blend heights near borders |
| Dungeon of rooms | Room-and-corridor: place non-overlapping rooms, connect by minimum spanning tree plus 10-20% extra edges for loops, then carve corridors |
| Evenly split building/level | BSP: split a rectangle recursively (stop at min size), a room per leaf, connect siblings |
| Tile-based layouts that must fit together | WFC-style: each cell keeps a set of allowed tiles. Collapse the lowest-entropy cell (seeded weighted pick), propagate the adjacency rules, backtrack or restart on contradiction (cap the retries) |
| Modular buildings, corridors | Kit assembly: prefabs with `Attachment` connectors named by type (`Door_2x3`). Snap a new piece's connector onto an open one (`CFrame` = open * flip * inverse(newConnector)), overlap-check, else try the next piece |
| Scatter (rocks, trees, loot spots) | Rejection sampling with spacing (or Poisson disk), filtered by slope and height, weighted table per biome |

## Implementation standards (code)

Kit files (typed Luau, `--!strict`):
- `kit/ChunkGenerator.luau`: the seeded chunk generator (terrain + props).
- `kit/WorldGenTest.server.luau`: the determinism, overlap, budget and reachability test.

Explorer placement:
```
ServerScriptService
  Systems
    WorldGen
      ChunkGenerator      (ModuleScript)  <- kit/ChunkGenerator.luau
      WorldGenTest        (Script, Disabled by default) <- kit/WorldGenTest.server.luau
ServerStorage
  WorldGenProps           (Folder of curated prop Models; templates live here, never in Workspace)
Workspace
  GeneratedWorld          (Folder, created by the generator; one Model per chunk, streamed Atomic)
```

Usage (server):
```lua
local ChunkGenerator = require(game.ServerScriptService.Systems.WorldGen.ChunkGenerator)
local Props = game.ServerStorage.WorldGenProps
local gen = ChunkGenerator.new({
	seed = 48213, chunkSize = 64, maxHeight = 96, baseHeight = 32, amplitude = 18,
	scale = 220, octaves = 4, persistence = 0.5, lacunarity = 2, warpStrength = 24,
	propsPerChunk = 14, frameBudgetMs = 3,
	props = {
		{ name = "Boulder", weight = 5, template = Props.Boulder, radius = 3 },
		{ name = "Pine", weight = 3, template = Props.Pine, radius = 4, maxSlope = 1.5 },
	},
})
gen:generateAround(Vector3.zero, 2) -- 5x5 chunks, nearest first
```

What the kit guarantees, and how:
- **Order-independent determinism.**
  - Per-chunk `Random` from `chunkSeed(worldSeed, cx, cz)`.
  - Every attempt draws all its random values whether or not it's accepted.
  - The overlap check only looks at the chunk's own props, and props keep a `radius` margin from the chunk edge.
- **Noise sampled off the integer lattice:** offsets are `NextNumber(0,255)+0.5`, and the output is clamped.
- **WriteVoxels limits:** chunk size and max height are multiples of 4, and the voxel count is asserted ≤ 4,194,304.
  64×96×64 studs = 16×24×16 = 6,144 voxels.
- **Readable surface materials:** slope > 3 studs per voxel → Rock (cliffs), high → Basalt, low → Sand, else Grass.
- **Frame budget:** `newBudget(ms)` yields with `task.wait()` once a frame's work passes the budget.
- **Streaming:** one Model per chunk with `ModelStreamingMode.Atomic`, so a chunk's props never half-stream.

Weighted table (loot, spawns, props). Keep it data, keep it seeded:
```lua
--!strict
export type Entry<T> = { item: T, weight: number }
local function pickWeighted<T>(entries: { Entry<T> }, rng: Random): T
	local total = 0
	for _, e in entries do total += e.weight end
	local roll = rng:NextNumber() * total
	for _, e in entries do
		roll -= e.weight
		if roll <= 0 then return e.item end
	end
	return entries[#entries].item
end
```
Rules for tables:
- Weights live in a config ModuleScript, not inline.
- Rare drops get a pity counter if players grind for them.
- Anything players pay for, or that is sold as random, must follow Roblox's paid-random-item rules (roblox-monetization).

## Best practices
- **Curate, then vary.** Hand-build 10-30 high-quality pieces (rooms, rock clusters, building modules) in
  one visual language, and let the generator choose, rotate and combine them. Variation comes from
  combination, not from random primitives.
- **Landmark first:** place the landmark (tower, giant tree, ruin) by rule before anything else, then route
  toward it. Each region or room set gets one memorable feature.
- **Fixed anchors:** spawn area, objectives and the exit are authored, and the generator fills between them.
- **Low-frequency first:** broad shapes from 1-2 octaves; detail octaves at low amplitude. Domain warp
  (20-40 studs) removes grid-aligned ridges.
- **Biome edges:** blend heights and materials over 1-2 chunks; hard borders look procedural.
- **Server-authoritative layout:** the server generates anything that affects gameplay (collision, loot,
  spawns, objectives). The client may generate **decoration only** (grass tufts, pebbles, distant
  scenery) from a replicated seed. That saves replication, but anything client-generated must not
  matter to gameplay, because exploiters control their client.
- **Budgets**, checked with roblox-performance:
  - parts per chunk (aim < 300 visible);
  - total instances;
  - voxels per write;
  - generation time per chunk (target < 50 ms of total work, spread across frames).
  - Reuse templates; never `Clone()` huge models per tile.
- **Streaming:** turn on `StreamingEnabled` for big worlds and use Atomic chunk models. Make landmarks
  Persistent only when they must be visible from anywhere (they never stream out, so they cost memory).
- **Determinism hygiene:**
  - no `os.time()`, `tick()`, `math.random` or table iteration order (`pairs` on hash tables) inside generation;
  - iterate arrays or sorted keys.

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| `math.random` in generation | Same seed, different world | Seeded `Random` per chunk or room |
| Sampling noise at integer coords | Flat ground (noise = 0) | Fractional offsets / scale division |
| Huge noise coordinates | Visible repetition every 256 noise units | Keep `scale` large (studs per unit), offset per octave |
| Not clamping noise | Spikes past max height, WriteVoxels sizes off | `math.clamp` |
| One giant WriteVoxels | Error past 4,194,304 voxels, or a long hitch | Per-chunk writes, yield between |
| Region not grid-aligned | WriteVoxels throws | `ExpandToGrid(4)`, sizes multiple of 4 |
| Overlap check against everything | Layout depends on neighbour generation order | Check against own chunk/room, keep edge margins |
| Rerolling an attempt consumes a different number of random values | Non-reproducible layouts | Draw all values per attempt up front |
| Trusting a client-generated layout | Exploiters move walls, spawn loot | Server owns gameplay geometry |
| No validation | Unreachable exits, props in walls | Flood fill/pathfinding + overlap checks, reroll |
| Random primitives as "detail" | AI-random look | Curated prefabs, rules, landmarks |

## Quality requirements
- 10 consecutive seeds produce playable, readable layouts. Show screenshots of at least 3, from the player camera.
- Every layout has a landmark visible from spawn and a valid route spawn → objective → exit.
- No overlaps, nothing floating or buried (props sit on the computed height), and no materials that fight the art direction.
- Same seed gives the same result (verified by test), across generation order and server restarts.
- Generation stays under the frame budget (no frame > 2× normal while generating) and inside part/voxel budgets on mobile.

## Testing requirements
- Run `WorldGenTest` in a Studio playtest. All lines must read PASS:
  - determinism;
  - seed sensitivity;
  - 9 chunks generated, with timing;
  - props inside their chunk;
  - no overlaps;
  - identical layout after regenerating in a different order;
  - ≥ 60% walkable.
- MicroProfiler during `generateAround`: no long frames. Record ms per chunk and part count.
- Pathfinding check for key routes (`PathfindingService:CreatePath():ComputeAsync`) on golden seeds.
- Two-player test with StreamingEnabled: walk to the edge of loaded chunks, and check that props stream in as whole chunks.
- Report what ran where (Studio playtest vs reviewed only).

**Status of this kit:**
- Written against APIs verified 2026-11-10.
- **Not syntax-checked** with a Luau tool: none is installed on this PC (no rokit/aftman bin). The first use must run WorldGenTest.
- **Not yet run in Studio.**

## Integration with other systems
- **Saving:** store the seed and `GEN_VERSION` in player or server data (roblox-datastore), not the generated instances.
- **NPCs:** spawn tables per biome, and spawn points validated by pathfinding (roblox-npc-ai). Regenerate nav-dependent data after carving.
- **Combat/loot:** loot rolls happen on the server with the run's `Random` (roblox-combat, roblox-remote-security).
- **Lighting and mood:** per-biome lighting presets follow the global lighting standard (roblox-building). Don't randomise lighting.
- **Assets:** prefab kits and props come from Blender (blender-diorama, blender-geometry-nodes, roblox-3d-modeling) within triangle budgets.
- **Multiplayer:** for per-match worlds, generate on the match server from a seed chosen by the lobby (roblox-multiplayer-matchmaking).

## Trusted docs (checked 2026-11-10)
- https://create.roblox.com/docs/reference/engine/libraries/math
- https://create.roblox.com/docs/reference/engine/datatypes/Random
- https://create.roblox.com/docs/reference/engine/classes/Terrain
- https://create.roblox.com/docs/reference/engine/classes/WorldRoot
- https://create.roblox.com/docs/reference/engine/classes/Workspace
- https://create.roblox.com/docs/reference/engine/enums/ModelStreamingMode
