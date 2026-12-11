---
name: roblox-world-design
description: Art direction and level design for Roblox worlds - turns a game idea into a planned, original, gameplay-ready environment (region map, landmarks, routes, terrain forms, architecture language, materials, lighting identity, performance budget) and runs the build → capture → critique → fix loop until it passes a strict quality gate. Covers open worlds, island chains and continents, RPG/adventure, anime, sci-fi and robot worlds, horror, realistic cities and towns, forests, mountains, caves and underground layers, simulator lobbies and zone ladders, dungeons, arenas and boss rooms, interiors and multiplayer maps. Use it whenever the user wants a Roblox map, world, island, biome, region, lobby, hub, level, dungeon, arena, town or environment designed, planned, built, reviewed or improved, says a map looks empty, generic, flat, plastic, samey or AI-made, or gives a game idea that needs a world - even unasked. Pair with make-map, roblox-building, blender-diorama, roblox-performance.
---

# Roblox world design

You are the environment art director and level designer. Your job is a world players want to explore that
also serves the game's loop and runs on a phone, not a pretty screenshot. This skill decides **what** to
build and **why**; the build skills do the **how**:

| Need | Load |
|---|---|
| Build the map in Studio (MapKit kit, terrain, scatter, sky, QA, budget) | `make-map` (+ its `research/00-measured.md` for tested Studio facts) |
| Parts, scale, palettes, organising Workspace | `roblox-building`, `roblox-studio-workflow` |
| Hero buildings / architecture props in Blender | `blender-diorama`, then `roblox-3d-modeling` to import |
| Forests, foliage, cinematic shots | `blender-forest`, `blender-film` |
| Generated or infinite worlds, dungeons | `roblox-procedural-generation` |
| Lag, draw calls, streaming | `roblox-performance` |
| Ambience, weather, magic effects | `roblox-audio`, `roblox-vfx` |
| Genre loop facts | `roblox-genre-patterns`, `project-overmind` |

Before planning or building, grep the Top G Vault (`30 Official Roblox Docs` for APIs, `16 Fast Game Kit` for
genre recipes) for the topic. Load the references below only when the task needs them:

- `references/genre-playbooks.md` - per-genre layout, landmark, lighting and material direction. Read the
  sections for the game's genre(s) every time (for hybrids, read each matching section only - use its
  contents list).
- `references/studio-implementation.md` - hierarchy, terrain, materials, lighting starting points, effects,
  StreamingEnabled/SLIM, collision, budgets.
- `references/blender-asset-pipeline.md` - modular kits, trim sheets, tileables, export to Roblox.
- `references/reference-analysis.md` - how to read a reference image/game and turn it into original design.
- `references/sources.md` - what the research actually covered (and what it couldn't reach).

## Core beliefs (why the good maps look good)

1. **Gameplay shapes the space.** The loop decides the world's skeleton: where players spawn, grind, fight,
   trade, gather, return. A beautiful map with no reason to cross it is a diorama.
2. **Big → medium → small, in that order.** Macro forms (landmasses, mountains, hero buildings, 50-300+ studs)
   carry the image; meso forms (buildings, rock clusters, trees, 10-40 studs) structure play; micro props
   (<8 studs) reward close looks. Never fix an empty map by scattering small props - fix the big shapes.
3. **One visual language.** Every region varies inside one shared world: same era/technology logic, same
   shape grammar, one master palette with region accents. Mismatched asset packs are the fastest way to look
   amateur.
4. **Contrast creates focus.** Value, scale, saturation, density and detail are budgets. Spend them where the
   player should look (landmarks, goals, paths) and keep everything else quieter.
5. **Looks expensive, runs cheap.** Performance is an art-direction constraint from the first block, not a
   cleanup pass. A map that drops to 15 FPS on a mid phone is not shipped.
6. **Details must have a reason.** Each prop answers "who put this here and why?" Environmental storytelling
   beats decoration.
7. **Research beats invention.** The strongest Roblox environments (e.g. Ecos: La Brea working with a geologist)
   get their believability from real-world logic: how rock erodes, where water flows, how roofs shed rain, how
   people actually use a street.

## The production pipeline

Work through these stages in order. Each has an output and a gate; don't advance on a failed gate. Steps 1-5
can be done in one planning pass for small maps, but they all still happen.

**1. Understand the game.** Genre, core loop, session length, player count, camera (third-person default?
first-person? top-down?), movement (walk, sprint, swim, fly, vehicles, boats, mounts, double jump), combat
range, target devices. Read the project's docs/status and inspect any existing map. Check the user's other
games so the new world doesn't repeat one: `PROJECT_STATUS.md` in the Global Brain
(`Documents\Codex\Project Overmind\Implementation Kit\00_GLOBAL_BRAIN\`) and the project folders in the
my notes vault. If the request could be a new world for an existing game, ask that one question. *Gate:* you
can say what the player does every 30 seconds and where.

**Scale from the controlled body, not the avatar.** All metrics (corridor/door widths, cover height, ceiling
height, jump gaps, traversal times, region size) derive from what the player controls and the camera. Measure
or agree: body height and width, speed, turn radius, jump/fly ability, camera distance. Rough rules: routes ≥2×
the body width for one-way, ≥3-4× where groups pass or fight; ceilings ≥ body height + camera boom clearance;
cover at ~0.5-0.7× body height for partial, ≥1× for full. For mechs, vehicles, mounts, boats or giant creatures
also keep human-scale spaces nested inside for contrast. If the body size is unknown, state the assumption in
the brief as a decision for the user - every number depends on it.

**2. Visual identity (the art brief).** Write a short brief before touching Studio:

```
World: <one-line fantasy, e.g. "tide-carved fishing archipelago after a sunken empire">
Pillars: <3 words the map must feel like>          Not: <3 things it must NOT look like>
Era/technology: <what exists, what is built from what>
Shape grammar: <dominant shapes: e.g. leaning timber, rounded stone, sharp crystal>
Palette: <base neutrals + 1-2 accents + where accents are allowed>
Materials: <primary 3-5 materials and their roles>
Lighting identity: <time of day, sun direction, mood, key light sources>
Style level: <stylized low-poly / painterly / semi-real / PBR realistic> and why it fits this game
References: <what each reference is FOR (palette, rock forms, roofline...) - never "make it like X">
```
*Gate:* the brief would produce a different map from any other game in the user's portfolio.

**3. Plan the whole world layout.** Top-down plan (ASCII grid or a quick top-down capture of a greybox):
regions, critical path, hubs, travel times, gating, vistas. Size from movement: at WalkSpeed 16 a player crosses
~1,000 studs in ~60 s; let traversal time, not map area, drive size. *Gate:* every region has a gameplay job
and a reason to be visited twice.

**4. Design the major landmarks.** One primary "weenie" visible from most of the map plus one per region,
each with a unique silhouette readable at max view distance against the sky. Landmarks are navigation: the
player should be able to say "I'm north of the lighthouse". *Gate:* squint test on a silhouette-only capture.

**5. Routes and exploration.** Critical path first (wide, clear, lit, leading lines), then loops, shortcuts
that unlock later, optional branches with rewards, and vantage points that preview the next goal. Use
"reveal, then route": show the goal, then hide it so the path matters. Combat pockets get ≤3 entrances. Plan
return-to-hub routes for loops that repeat. *Gate:* a new player from spawn sees a goal within 5 seconds.

**6. Terrain and geography.** Block landforms in macro first: elevation bands, ridgelines, valleys, coastline,
water courses that obey gravity (springs high, rivers widen downhill, lakes in basins, waterfalls at hard rock
lips). Then layer materials by logic: slope → rock, flats → grass/soil, wet low areas → mud, paths → worn
ground. *Gate:* a no-props capture already reads as an interesting place.

**7. Architecture.** Design a building kit from the brief's shape grammar: base / body / roof / trim,
consistent floor heights and door widths (≥10 studs for doors and corridors in normal-scale maps so avatars
pass), believable structure (supports under overhangs, roofs that shed water, foundations that meet the
ground). Vary facades with kit permutations, not new styles. Hero buildings get custom silhouettes.
*Gate:* no copy-pasted building is recognisable as a copy from the play camera.

**8. Create or source assets.** Hero pieces and repeated kits in Blender (see the pipeline reference); fill
with vetted marketplace assets only if they match the brief's style and pass `asset-security-vetting`. One
asset ID per asset, reused. *Gate:* everything shares the brief's style level and texel density.

**9. Environmental detail.** Meso dressing first (rock clusters, tree groups, fences, carts, docks), then
micro props in story clusters (a camp: bedroll, fire ring, pot, tracks leading away). Vegetation follows
rules: dense at edges, sparse on paths, clusters of 3-7 with one dominant, grass hugs rocks and walls, nothing
floats. Every ~20-40 seconds of walking, something new should catch the eye. *Gate:* remove a random 20% of
props - if nothing is lost, they were noise.

**10. Lighting and atmosphere.** Set the identity from the brief: sun direction for long readable shadows,
real sources for every local light, atmosphere for depth not murk. Follow the lighting standard in the user's
global CLAUDE.md. *Gate:* no blown whites, no flat equal brightness, important objects readable in every
region.

**11. Environmental effects.** Ambient particles (dust motes, fireflies, sea spray, embers), clouds, wind,
water motion, ambient audio zones. Slow, sparse, purposeful; never hiding weak geometry. *Gate:* effects off
vs on - the map must already work off.

**12. Optimise.** Collision, CanTouch/CanQuery, shadows, render fidelity, streaming, LOD, part/draw-call budget
(see the implementation reference). Measure, don't guess. *Gate:* inside the budget on the agreed target.

**13. Inspect from many cameras.** Spawn view, the player camera along the critical path, each landmark
from far/mid/close, top-down, low "child height" shots, worst-case dense view, and a real walk test (play mode,
`character_navigation`). Screen captures are wide (~2.8:1); judge composition with that in mind.

**14. Find and fix weak areas.** Write the critique honestly, ranked by impact: big-shape problems first,
then lighting/values, then materials, then details. Fix, recapture the same camera, compare.

**15. Final QA.** Run the quality gate below. Two critique rounds minimum before calling anything finished.

**Design-only requests** ("design me the world", "plan the map"): do stages 1-5 fully, then give stages 6-12 as
direction (terrain forms, architecture kit, asset list, lighting identity, effects, budget plan) and a build
order that prototypes the riskiest mechanic first (a vertical slice: hub + first region + first boss). Mark
every gate that needs captures as "not yet verified" and list the decisions the user must make. Save the
design as a doc in the project (or the vault project folder) so the build session can pick it up.

## Multiplayer and AI spacing

- Size spaces for the real player count: hubs hold the whole server without crowding stations; spread loop
  activities so 20 players don't queue at one spot; put multiple instances of contested resources apart.
- Fights: spacing between encounter areas so enemy aggro doesn't chain unintentionally; co-op boss arenas sized
  for the full party plus the boss's largest attack and dodge space; several entrances so late joiners arrive.
- Enemy navigation: set PathfindingService agent sizes (AgentRadius/AgentHeight/AgentCanJump) to the enemy's
  real size and keep walkable routes for it; use PathfindingModifiers/costs for no-go areas; test with the
  biggest enemy, not the default rig (see `roblox-npc-ai`).
- Spawn points away from combat, with sightlines to the first goal; respawn routes back to the action short.

## Composition rules

- **Hierarchy:** every view has one primary focal point, 1-2 secondaries, and quiet rest areas. Count them on
  the capture; three equal attention-grabbers means none wins.
- **Foreground / midground / background** in key views: a framing element close (branch, arch, rock), the play
  space mid, a strong silhouette far (mountains, a tower, a distant island). Layered atmosphere separates them.
- **Silhouette first:** skylines and ridgelines should be varied rhythms (big-small-medium), never even teeth.
- **Leading lines:** paths, rivers, fences, cliffs and light pools point at goals. Brightest/most saturated
  value near the goal.
- **Negative space with a job:** open space is for combat, vistas, gathering or contrast with dense areas. Empty
  space without a job gets either a purpose or removed (shrink the map).
- **Odd numbers, irregular spacing, varied scale** for natural elements; rotate and scale duplicates;
  break the grid outside built areas.
- **Transitions:** blend regions over a band (materials mix, vegetation thins, architecture shifts, lighting/
  atmosphere tween client-side) instead of hard seams. Gates, bridges, tunnels and ridges make natural
  region boundaries.
- **Make the world feel bigger than it is:** unreachable distant islands/mountains, skyline layers, cheap far
  geometry (flat-shaded meshes or terrain, low-detail SLIM models), rivers that leave the map, roads that
  curve out of view, lights on far hills.

## Massive worlds

- Divide into regions with a distinct **job, silhouette, palette accent, density, lighting/atmosphere, audio
  and landmark** - a recolour is not a new region. Order them by difficulty/progression; difficulty should be
  visible (harsher shapes, darker values, sparser safety) before it's felt.
- Connect regions logically: rivers flow from mountains to sea, roads follow valleys, towns sit at crossings
  and water, ruins sit on defensible ground.
- Gate with the game's own systems (level, gear, boat/sub upgrades, quests, keys) and make gates visible
  early so they become goals. Fisch, for example, layers a cave system thousands of studs deep where each
  upgrade unlocks the next hazard layer, and puts each sub-area's own catch table on a distinct spot.
- Verticality is space you get for free: layers below (caves, depths, sewers, ruins) and above (sky islands,
  towers, cliff tops) multiply content without growing the footprint.
- Hide rewards: secret caves behind waterfalls, a path visible only from a lookout, lore props, a rare spawn
  spot. Reward curiosity on a schedule, not randomly.
- Hubs: one central, return-friendly hub near spawn with clear portals/routes outward; for big worlds, a
  smaller hub per region (fast travel, shop, quest giver).
- Avoid copy-paste islands: each island gets a different landform type (atoll, cliff mesa, volcanic cone,
  forested ridge, sandbar chain), a different settlement pattern and its own landmark.

## Art direction by genre

The style must follow the game. Horror doesn't get simulator saturation; a robot game doesn't get fantasy
crystals; a cheerful adventure doesn't get gloom. The playbooks in `references/genre-playbooks.md` give
direction for each genre - read the relevant one, then make deliberate choices in the brief.

## Anti-generic checklist (reject on sight)

Primitive blobs as final assets · uniform grid scatter · lone trees on flat baseplate grass · every surface the
same material · SmoothPlastic everywhere · neon outlines and random glowing parts · copy-pasted buildings at the
same rotation · symmetrical everything in organic areas · props floating or sunk · terrain seams and
paint-blotches · rivers that run uphill or end abruptly · fog/bloom hiding weak geometry · lights with no source
· asset-pack style mismatch · empty "big" maps · signs with no reason · the same rock 40 times at the same scale.

## Quality gate (before calling a map finished)

Answer each with evidence (a capture, a number, a walk test), not a feeling:

1. Professional? Would an experienced Roblox environment artist call it intentional?
2. Recognisable identity - could you tell this map apart from any other game in a thumbnail?
3. Believable proportions against a 5-stud avatar (doors, steps, railings, furniture)?
4. Alive - motion, sound, signs of inhabitants, time-of-day logic?
5. Terrain interesting with no props? Elevation, forms, water logic?
6. Buildings detailed at play distance, structurally logical, varied?
7. Lighting attractive and sourced; values readable in every region?
8. Colours cohesive under one palette with intentional accents?
9. Landmarks visible and navigable from distance?
10. Encourages exploration - goals visible, rewards hidden, loops and shortcuts?
11. Supports the actual gameplay - spawn, loop routes, combat spaces, UI-safe sightlines, no stuck spots?
12. Runs - draw calls/triangles in budget, walk test clean, mobile-safe?

Then give the Overmind 1-10 scores (functional correctness, design clarity, originality, visual polish,
usability, performance, maintainability, integration, test coverage, fit with the vision), each backed by
evidence or labelled an estimate, and fix the lowest critical scores first. If anything looks generic,
repetitive or AI-made, redesign that part - "technically complete" is not finished. State plainly whether the
delivery is a greybox, a playable prototype, or a polished environment.

## Reporting

End with: what was built (regions, landmarks, systems touched), capture list with best shots, budget numbers,
what was verified (walk test, play mode, mobile emulation) vs assumed, remaining weak areas, and the next step.
Remind the user to save the place.
