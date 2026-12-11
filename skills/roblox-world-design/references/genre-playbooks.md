# Genre playbooks

Direction, not presets. Each entry: **layout** · **landmarks** · **shapes/materials** · **lighting** ·
**traps**. Combine entries for hybrids (e.g. anime RPG open world = RPG + anime + open world), then write
the art brief with deliberate choices. Never copy a named game's map, landmarks or art - learn the structure.

## Contents
Open worlds & continents · Island chains · RPG/adventure · Anime · Sci-fi · Robot/mech · Horror ·
Realistic city/town · Forest · Mountains · Caves & underground · Simulator lobby & zone ladder ·
Dungeon · Arena & boss room · Interiors · Competitive multiplayer maps · Creature/survival worlds

---

## Open worlds and continents
- **Layout:** 4-8 regions on a difficulty gradient radiating from a safe start; a spine route (road/river) plus
  loops; each region 60-180 s to cross on foot; fast travel unlocked by discovery.
- **Landmarks:** one world-scale weenie (mountain, tree, tower, crater) visible from everywhere; one per region.
- **Shapes/materials:** master palette with region accents; materials change with climate logic.
- **Lighting:** one global sun; per-region atmosphere/color tweened client-side at region borders.
- **Traps:** huge flat fields between points of interest; every region the same density; terrain cell bloat
  (Creatures of Sonaria hit ~99M terrain cells and had to carve the map from below to ~25M).

## Island chains / archipelagos
- **Layout:** central hub island; islands spaced so the next is always visible on the horizon; travel by boat/
  glide with things to see on the water (rocks, wrecks, buoys, weather).
- **Landmarks:** each island one distinct silhouette type (atoll, cliff mesa, volcanic cone, sea stacks, forested
  ridge, sandbar town, ice shelf).
- **Shapes/materials:** coastline variety - beaches on sheltered sides, cliffs on exposed sides, reefs in shallows
  (lighter water value), docks where boats land.
- **Lighting:** strong sun, specular water, sea haze to separate far islands.
- **Traps:** circular blob islands; one shoreline profile everywhere; terrain water seas that cost hundreds of
  draw calls (use a modest terrain-water area plus a flat far-sea part - see make-map's measured notes).

## RPG / adventure
- **Layout:** town hub (shops, quest givers, plaza) → wilderness with camps and points of interest → dungeons;
  loops back to town; shortcuts unlock as the player progresses.
- **Landmarks:** castle/keep, ruined tower, giant tree, colossal statue, gate in a mountain pass.
- **Shapes/materials:** culture-specific architecture (pick a region of inspiration and transform it), wear and
  history (repairs, moss, abandoned layers).
- **Lighting:** warm inhabited areas, cooler and darker dangerous ones; torches/lanterns as both sources and
  route markers.
- **Traps:** generic "medieval asset pack" towns; every NPC area a flat plaza.

## Anime-inspired
- **Layout:** strong readable hub, dramatic set-pieces (shrine stairs, cliffside academy, giant torii-like gate
  reinterpreted, floating rocks), arenas for flashy combat with room for big VFX.
- **Shapes/materials:** bold simplified forms, clean edges, painterly or flat-color materials, large color fields,
  stylized foliage clumps with readable silhouettes, exaggerated scale on hero pieces.
- **Lighting:** clear key light, saturated-but-controlled sky gradients, rim-lit silhouettes at golden hour,
  colored ambient shadows rather than black.
- **Traps:** copying a specific anime's locations; noise/grime that fights the clean style; too much bloom.

## Sci-fi / futuristic
- **Layout:** districts by function (docks, habitat, industry, core); verticality via lifts, catwalks, mag rails.
- **Shapes/materials:** a believable technology story: what powers it, what maintains it. Panel lines with
  logic (seams where parts join), metals of different roughness, painted surfaces with wear at touch points.
- **Lighting:** emissive used as functional signage and wayfinding (color-coded by district), not decoration;
  cool base with one warm human accent.
- **Traps:** random greebles, neon everywhere, glowing outlines, holograms with no purpose.

## Robot / mech worlds
- **Layout:** scale for big machines - wide streets/corridors, hangars, gantries, docking bays; clear lanes for
  mech movement and combat; human-scale spaces nested inside (catwalks, control rooms) for contrast.
- **Shapes/materials:** industrial logic - heavy frames, bolted plates, hydraulics, cable runs that connect
  things, hazard striping only at actual hazards, oil stains and scrapes where machines move.
- **Lighting:** work lights, floodlights, sodium/LED contrast; sparks/steam only at plausible points.
- **Traps:** fantasy or organic decoration; mechs and environment at mismatched scale.

## Horror
- **Layout:** controlled sightlines, narrow routes with occasional overwhelming openings, loops for chase
  escape, dead ends used deliberately, hiding spots; rhythm of tension and release (safe rooms).
- **Shapes/materials:** realistic, familiar places made wrong; wear, damp, decay; repeated but subtly changing
  spaces for liminal horror.
- **Lighting:** darkness with readable shapes - small sourced pools of light, flashlight-friendly materials,
  silhouettes against brighter backgrounds; never pitch black with no detail.
- **Audio:** ambience zones and reverb per room size matter more than visuals.
- **Traps:** gloom everywhere = no fear (fear needs contrast); random blood decals; simulator brightness.

## Realistic cities and towns
- **Layout:** street hierarchy (arterials, local streets, alleys), blocks 60-150 studs, plazas at intersections,
  a district with a different era/function; a skyline with a few towers dominating.
- **Shapes/materials:** facade kits with base/middle/top, window rhythm, storefronts at ground level,
  sidewalks, curbs, street furniture where people need it; grime under windowsills and at ground contact.
- **Lighting:** time-of-day driven; streetlights light pavement only; lit windows randomized but sparse.
- **Traps:** identical blocks; roads with no curbs/markings; empty sidewalks; uniform building heights.

## Forests
- **Layout:** trails as leading lines; clearings as rooms; density gradient from edge to interior; a few giant
  trees as landmarks; streams/fallen logs as natural barriers.
- **Shapes/materials:** canopy, mid-story and ground layers; tree species mix by moisture/altitude; rocks with
  moss on the shaded/wet side; leaf litter on paths' edges.
- **Lighting:** dappled sun through canopy, light shafts in clearings, cooler shade.
- **Traps:** one tree mesh at one scale; even spacing; no understory. Use `blender-forest` for tree assets.

## Mountains
- **Layout:** switchback routes, passes between peaks, lookouts that preview the next region, cliffs as walls.
- **Shapes/materials:** strata and erosion direction consistent; rock on steep slopes, scree at cliff bases,
  snow on gentle high slopes and lee sides, tree line by altitude.
- **Lighting:** crisp high-altitude sun, strong atmosphere to separate ranges.
- **Traps:** smooth cone mountains; unclimbable walls with no visual reason.

## Caves and underground layers
- **Layout:** chambers connected by passages with varied widths; a landmark per chamber (underground lake, giant
  crystal, ruin, fallen statue); vertical shafts; layers that each add a hazard and visual identity (Fisch's
  deep cave layers each switch heat/cold/pressure and atmosphere).
- **Shapes/materials:** formations by cause - stalactites where water drips, flowstone, collapsed boulders,
  water-carved tubes; terrain carved with `Terrain:FillBall`/`FillBlock` with `Air` plus mesh rock hero pieces.
- **Lighting:** sourced light only (crystals, lava, fungus, openings to the sky, player light); keep ambient low
  but not zero so geometry reads; cheap local lights (few shadow-casting).
- **Traps:** uniform tunnels; pitch black; underground lighting leaking through terrain (check from inside).

## Simulator lobbies and zone ladders
- **Layout:** compact spawn hub with all core stations visible from spawn (sell, shop, upgrades, eggs/pets,
  rebirth), portals to zones in progression order, clear return point; zones as a ladder of themed areas each
  gated by a cost/stat. See make-map's `research/04-stylized-and-level-design.md` for measured genre data.
- **Shapes/materials:** chunky readable shapes, bright clean palette with one accent per zone, big signage,
  stylized materials (avoid realism noise).
- **Lighting:** bright, soft shadows, minimal fog, clean sky.
- **Traps:** stations hidden behind each other; walking distances that waste session time; every zone the same
  island with a recolour.

## Dungeons
- **Layout:** sequence of rooms with varied shapes and sizes; rest rooms between fights; secret rooms; a boss
  approach that builds anticipation (long hall, rising scale, foreshadowing); exit shortcut back to start.
- **Shapes/materials:** a culture who built it and a story of what went wrong; modular kit with hero variants.
- **Lighting:** sourced torches/crystals marking the critical path; darker optional branches.
- **Traps:** identical corridors; procedural noise layouts without authored landmarks (see
  `roblox-procedural-generation`).

## Arenas and boss rooms
- **Layout:** readable boundaries, cover/elevation where the combat design needs it, room for the boss's
  biggest attack plus dodge space, no collision snags, camera space above the fight (no low ceilings that
  clip the camera).
- **Shapes/materials:** a set dressing that tells who the boss is; the boss is the brightest/highest-contrast
  element; arena floor low-noise so telegraphs/VFX read.
- **Lighting:** clear key on the arena, dramatic but readable; phase changes can shift lighting client-side.
- **Traps:** detail that hides attack telegraphs; ledges players can cheese.

## Interiors and detailed buildings
- **Layout:** rooms with real functions, furniture placed by use (desk near window, kitchen triangle), doors
  ≥10 studs wide in normal-scale maps, ceilings tall enough for the third-person camera.
- **Shapes/materials:** trims (baseboards, frames, crown), material breakups between floor/wall/ceiling,
  clutter in clusters with story (an interrupted meal).
- **Lighting:** sources in fixtures and windows; ShadowSoftness and local light ranges tuned per room.
- **Traps:** furniture lined along walls; empty rooms; giant doll-house scale.

## Competitive multiplayer maps
- **Layout:** symmetric or balanced asymmetric; three-lane structure with cross lanes (the official curriculum
  uses 3 primary lanes + 5 cross lanes); spawns protected; sightline lengths matched to weapon ranges; combat
  pockets with ≤3 entrances; no unreachable camping spots.
- **Shapes/materials:** color-coded team sides and zones for callouts; low-noise surfaces where players fight.
- **Lighting:** even enough that no team side is disadvantaged; no blinding sun angle down a lane.
- **Traps:** pretty but unbalanced; dressing that blocks movement unexpectedly.

## Creature / survival worlds
- **Layout:** biomes sized for the largest creature; distributed water, food and shelter so players must
  travel; nesting spots and safe zones; open plains for chases, dense areas for hiding.
- **Shapes/materials:** ecology logic - vegetation follows water, predators' terrain vs prey's terrain.
- **Lighting:** day/night cycle as a gameplay system; weather variants per biome.
- **Traps:** terrain cell bloat at huge scale; creature collisions on detailed meshes (use hull collision).
