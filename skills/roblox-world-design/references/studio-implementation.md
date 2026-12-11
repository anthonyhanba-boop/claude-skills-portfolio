# Roblox Studio implementation

Facts marked **[measured]** come from make-map's `research/00-measured.md` (tested on the user's Studio,
2026-10-24). Everything else is from the official docs (Top G Vault `30 Official Roblox Docs`) or the
official environmental-art curriculum. Re-check numbers in the vault before relying on them; engine
defaults change.

## Workspace hierarchy

```
Workspace
  Map/
    Terrain is engine-level; keep a TerrainNotes attribute/README on Map describing regions
    Regions/<RegionName>/        Landmarks, Architecture, Nature, Props, Lighting(local lights), FX, Audio
    Shared/                      roads, water parts, far-backdrop meshes
    Gameplay/                    spawns, portals, triggers, zones (CanCollide/Transparency set intentionally)
    Collision/                   invisible blockers, kill planes (Transparency 1, Anchored, named)
ReplicatedStorage/Assets/        source kits/packages, not rendered
ServerStorage/                   dev-only references, greybox archive
```
- Name everything meaningfully (`Lighthouse_Tower`, not `Part`). Models with PrimaryPart/pivot set.
- Use Packages for repeated kits (AutoUpdate on) so fixes propagate; reuse one asset ID per mesh.
- Never delete or rename objects that scripts reference - grep scripts first (`script_grep`) on existing projects.

## Greybox
- Snap 5 studs / 90° for blockout (curriculum); placeholder colours by role (floors, walls, elevation, routes).
- Avatar metrics: check StarterPlayer values (default WalkSpeed 16, JumpHeight 7.2). Doors/corridors ≥10 studs
  wide, walls ≥10 tall so they can't be jumped. Test jumps with the real character, not math alone.
- Playtest the greybox (F5 / Test Here / F8 Run) before any art pass. Delete greybox and the baseplate when done.

## Terrain
- Voxel resolution is 4 studs. Script with `Terrain:FillBlock`, `FillBall`, `FillCylinder`, `FillWedge`,
  `WriteVoxels`/`ReadVoxels` (grid-aligned regions; see `roblox-procedural-generation` for limits).
  `Terrain:ImportHeightmap` is not available to scripts **[measured]**; `WriteVoxelChannels` is.
- Workflow: boundary (water/cliff) → macro landforms → water bodies → carve caves with Air → paint materials by
  slope/height/wetness → smooth/erode → path painting.
- Carve the map from below and remove hidden fill: unseen terrain still costs memory/streaming.
- Materials: blend 2-3 materials per biome (rock + grass + ground), not one flat material. Recolour terrain
  materials (`Terrain:SetMaterialColor`) to the palette.
- Terrain decoration grass and GrassLength are not script-controllable from MCP **[measured]** - set them by hand
  in Properties if needed and say so.
- Water: modest terrain-water area near play, flat large part for the far sea - a 2000×2000 terrain sea cost
  ~350 draw calls per view **[measured]**. Terrain water written this frame may be invisible to raycasts until
  later frames **[measured]**.
- Invisible containment blockers must be tall enough not to jump and have no gaps; playtest for leaks.
- **Changing terrain/water during play** (tides, floods, destruction): avoid rewriting big voxel regions at
  runtime (expensive, replicates). Prefer a moving water *part/mesh* surface plus server-driven hazard zones
  (`GetPartBoundsInBox`/region checks) for tides; small `FillBlock`/`FillBall` edits for local destruction;
  pre-built "before/after" models swapped in streaming-friendly chunks for big set-piece changes. Design both
  states as finished art and test pathfinding in each.

## Materials and textures
- **MaterialVariant** (MaterialService): custom ColorMap/NormalMap/RoughnessMap/MetalnessMap on a base material;
  StudsPerTile per material; TilingPattern Organic for natural materials; "Set as Override"/
  `MaterialService:SetBaseMaterialOverride` to retexture terrain. Variants instance well (no extra draw call
  per part, unlike Decals/Textures) **[measured]**. Writable from execute_luau **[measured]**.
- **SurfaceAppearance**: PBR on UV-mapped MeshParts only (no UVs = no effect); package it and share it.
- Max texture 1024×1024 (curriculum); tileables seamless with sparse, evenly distributed features; trim sheets
  square, without contextual details.
- Avoid SmoothPlastic as a final surface unless the style is deliberately toy-like; vary roughness between
  materials so light reads differently on stone, wood, metal, cloth.
- Color variation: slightly vary Color across duplicates (±3-6% value/hue) to break repetition.

## Lighting
- `Lighting.Technology` cannot be set from scripts (MCP) **[measured]** - ask the user to set it in Properties
  when needed (Future for sourced local light and quality interiors). `Lighting.LightingStyle` (Soft/Realistic)
  and `PrioritizeLightingQuality` are writable **[measured]**. Realistic style gives precise local shadows and
  interior/exterior detection (curriculum).
- Tune per place, never copy numbers: ClockTime and GeographicLatitude for sun direction, Brightness,
  Ambient/OutdoorAmbient (keep shadows colored and readable, not black), EnvironmentDiffuseScale/
  EnvironmentSpecularScale, ShadowSoftness, ExposureCompensation.
- Atmosphere (Density, Offset, Haze, Glare, Color/Decay) for depth separation; Clouds under Terrain (Cover,
  Density) moved by global wind; Sky for skybox/sun/moon.
- Post: Bloom subtle or off, ColorCorrection careful, SunRays light, DepthOfField only for specific moments.
- Local lights: every light needs a visible source. Limit shadow-casting lights; use Range tightly.
  `screen_capture` can show local lights unlit when far from the editor camera **[measured]** - verify in play.
- Region moods: tween Lighting/Atmosphere on the **client** at region borders; never switch shared Lighting
  per player from the server.

## Environmental effects
- ParticleEmitters for dust, fireflies, embers, mist, falling leaves; slow, sparse, LockedToPart where needed;
  low Rate and LightEmission. The curriculum's foreground-cloud emitter: Size ~100, Lifetime 30, Rate 0.25,
  slight negative Acceleration, LightInfluence 0.2.
- Water motion: terrain water settings plus flowing texture/beam strips for rivers and waterfalls (mesh
  sheet + particles for spray at the base).
- Ambient audio zones per region (see `roblox-audio`); reverb by room size.

## Collision and physics
- Anchor everything static. CanCollide off for foliage and non-touchable props; CanTouch only on parts with
  Touched handlers; CanQuery off unless raycasts must hit it (walls for weapons, floors for placement).
- MeshPart CollisionFidelity: Box/Hull for most; PreciseConvexDecomposition only where edges matter
  (doorways). Don't Box-collide protruding trim (players snag). Large creatures/vehicles: hull collision.
- CastShadow off for small/hidden props and dense foliage the player won't notice; keep it on prominent pieces.
- DoubleSided only for planar foliage (doubles cost).

## Streaming and LOD
- StreamingEnabled is on by default in new places **[measured]**. Tune `StreamingMinRadius` (highest priority)
  and `StreamingTargetRadius` (max; must be > Min). Choose `StreamOutBehavior` deliberately.
- `Model.ModelStreamingMode`: Atomic for things that must arrive whole (buildings with interiors), Persistent
  only for things scripts need at all times (sparingly), Nonatomic for big containers.
- `Model.LevelOfDetail`: `SLIM` renders progressively simplified composites of a model beyond the radius
  (place must be saved to Roblox and Team Create on); `StreamingMesh` = untextured imposter. Use SLIM for
  landmarks and skyline so the world stays visible at distance. Composite meshes have no collision/raycast.
- Client scripts must use `WaitForChild` / handle streamed-out instances.

## Budgets
- Reference target (Roblox scene-analysis guidance via make-map **[measured]**): ~800k triangles and ~600 draw
  calls per view holds 60 FPS on most devices; one draw call ≈ 20k triangles of GPU cost. Measure with
  SceneAnalysisService in play mode, Microprofiler, and Scene Analysis.
- Each Decal/Texture adds a draw call; part instancing makes many same-material parts cheap
  (5,816 parts → 11 opaque draw calls **[measured]**).
- Merge meshes late (cuts draw calls, costs editability). Avoid stacked transparency (glass + foliage overdraw).
- RenderFidelity Performance for dense foliage; Precise for hero geometry.
- Phones: test with device emulation and `roblox-mobile-playtest`; target 60 FPS on mid-range mobile unless the
  game agrees otherwise.

## Capture plan (for the critique loop)
`screen_capture` one at a time (parallel calls collide) **[measured]**; Studio window must be in the foreground.
Standard set: spawn view, critical path every ~150 studs at player eye height, each landmark far/mid/close,
top-down, densest view, each region border, interiors. Re-shoot the same camera after each fix.
