---
name: roblox-building
description: Building maps, models and environments in Roblox Studio through scripts and Studio tools — scale and proportions, part organisation, lighting and atmosphere, terrain, materials and colour palettes, spawn and gameplay layout, and using generated or marketplace assets consistently. Use this whenever the user asks to build, model, or decorate anything in the 3D world (a map, lobby, house, obby stage, tycoon plot, arena, shop building, props), improve how the game looks, fix lighting, or organise a messy Workspace.
---

# Building and maps

When building through code you can't see what you make unless you look. The two things that separate a good generated build from a bad one are getting scale right and checking the result with a screenshot. Read the roblox-studio-workflow skill for the tool loop.

## Before building

- Inspect the Workspace: existing style (low-poly, realistic, classic studs), palette, materials, how things are grouped, how big existing structures are. Match it. A realistic brick house dropped into a pastel low-poly map looks wrong however well made.
- Find or ask where the build should go and how large the available area is.
- For anything sizable, state a short plan (footprint, main pieces, palette) and build in stages, checking each.
- For a whole map, use the `make-map` skill (fwjelaa's MapKit: styles, CC0 material/model/sky fetch and upload, walk test, perf budget). Use this skill's rules for edits, single buildings and polish. Style references: `C:\Vaults\fwjelaa\fwjelaa vault\80 Reference Library\style-refs` and `visual-refs`.
- Never build from slabs alone. The gap between a "slabs thrown together" map and a convincing one is: real PBR textures, custom props, sound design, and gameplay beats. For realistic or semi-realistic maps:
  - Textures: the local CC0 Poly Haven library at a local CC0 Poly Haven texture library (869 PBR sets, 997 HDRIs; its note explains the map-to-SurfaceAppearance mapping). Upload through Open Cloud when a key is available, otherwise ask the user to import.
  - Props: hero props from Blender (roblox-3d-modeling reference-match loop), not stacked parts.
  - Dress every room for its purpose (an office has a printer room, server room, signage, smoke alarms, vents) and add views out of windows.
  - Sound: ambience per area plus one-shot sounds tied to events (roblox-audio).
  - For horror/atmosphere: write a list of scripted scare beats and implement them; first-person and a flashlight where the genre wants them.
- Playtest walk-through with screenshots of every room before reporting; list untextured or unfinished props as defects.

## Scale reference

A default character is about 5 studs tall and 2 wide, jumps about 7 studs high and clears a gap of roughly 12–14 studs at default speed.

| Thing | Size in studs |
|---|---|
| Doorway | 4–5 wide, 7–8 tall |
| Ceiling height | 10–14 |
| Corridor | 6–8 wide minimum; wider for multiplayer traffic |
| Stair step | 1 high, 1.5–2 deep |
| Table height / chair seat | 3 / 1.5–2 |
| Wall thickness | 0.5–1 |
| Obby jump gap | 6–10 comfortable, 12+ hard |
| Road lane | 12–16 wide |

Roblox spaces need to be larger than real-world proportions because the camera sits behind the character; rooms built to realistic scale feel cramped and the camera clips through walls.

## Building with code

- Build inside a `Model` with a clear name, set its `PrimaryPart`, and parent it once at the end. Group sub-assemblies (Walls, Roof, Props) in sub-models or folders.
- Position parts relative to a single origin CFrame so the whole build can be moved by changing one value, and place with `Model:PivotTo`.
- `Anchored = true` on everything static — the most common mistake is an unanchored build collapsing when play starts.
- Keep sizes and positions on a grid (multiples of 0.5 or 1) so pieces meet cleanly.
- Avoid z-fighting: never leave two faces coplanar. Offset overlapping surfaces by 0.05 or resize so they butt up instead of overlapping.
- For decoration, set `CanCollide`, `CanTouch` and `CanQuery` false and `CastShadow` false on small details.
- Reuse: build one window, lamp, or tree, then clone it. Repeated identical pieces are cheaper to render and easier to restyle.
- Add variation to natural things — random rotation, slight scale and colour differences for trees and rocks — so they don't look stamped.
- Wrap the work in a `ChangeHistoryService` recording so the user can undo it in one step, and make scripts safe to re-run (remove or reuse the previous model of the same name rather than stacking duplicates — and say so before deleting anything the user made).

## Making it look good

- **Limited palette**: three or four main colours plus one accent, reused across the build. Slightly desaturated colours look better than pure primaries. Keep the palette in one table in the build script.
- **Few materials**: two or three per build. `SmoothPlastic` for stylised looks; mix in Wood, Brick, Concrete, Metal, Glass for more grounded ones. Avoid default `Plastic` studs unless that's the intended classic style.
- **Break up big flat surfaces**: trims, baseboards, window frames, pillars, a roof overhang, a different colour band. Large unbroken walls are what make a build look amateur.
- **Depth**: inset windows and doors, let roofs overhang, add steps up to entrances.
- **Shape language**: `WedgePart` for roofs and ramps, cylinders for pillars. Parts have no rounded-corner option, so use cylinders, spheres or meshes for curves. For custom meshes made in Blender, see roblox-3d-modeling.
- **Detail where players look**: entrances, spawn area, shop fronts. Distant backdrop can be very simple.

## Lighting and atmosphere

Lighting changes the look of a map more than any amount of extra parts, and costs almost nothing to adjust. Read the current `Lighting` settings and note them before changing, so the user can go back.

- `ClockTime` and `GeographicLatitude` set sun angle; low sun (around 7–8 or 16–17.5) gives long shadows and warmth; noon is flat.
- `Ambient` / `OutdoorAmbient` lift shadow darkness; tint them slightly rather than leaving grey. `Brightness` and `ExposureCompensation` set overall level.
- `Atmosphere`: `Density` and `Haze` for depth and distance fade, `Color`/`Decay` for mood. A little haze makes maps feel larger.
- A `Sky` object with a fitting skybox; `Clouds` under Terrain for dynamic clouds.
- Post effects: light `Bloom`, a `ColorCorrection` with small contrast and saturation boosts and a slight tint, optional `SunRays`. Keep them subtle; heavy bloom and blur hurt readability and cost frames on mobile.
- Interior and night scenes: `PointLight`/`SpotLight`/`SurfaceLight` with warm colours, limited range, and shadows on only a few important lights. Neon parts add glow with bloom.
- Mood presets: bright cartoon (high ambient, saturated, soft shadows), horror (very low ambient, fog-like atmosphere, few warm point lights), sunset (orange sun, purple ambient).

## Terrain

- Use `workspace.Terrain` (`FillBlock`, `FillBall`, `FillWedge`, `WriteVoxels`) for natural ground, hills, water. Terrain cells are 4 studs, so fine detail is not possible; use parts or meshes for sharp shapes.
- Blend built structures into terrain with foundations that extend below ground level so no gaps show on slopes.
- Set terrain material colours and water properties (`WaterColor`, `WaterTransparency`, `WaterWaveSize`) to fit the palette.
- For stylised/low-poly games, part- or mesh-based ground often fits better than smooth terrain; match what the game already uses.

## Gameplay layout

- `SpawnLocation`s on flat clear ground, facing the direction players should go first; several spread out for busy games. The first thing a new player sees should show what to do.
- Keep important things (shop, quest giver, main activity) visible from spawn or marked by a landmark, path, or light.
- Add invisible walls or natural barriers at the edges and a kill/teleport plane beneath the map.
- Leave space: paths wide enough for groups, no tight spots where the camera jams.
- Use tags and attributes on gameplay parts (checkpoints, kill bricks, doors, plot markers) so scripts find them, per roblox-luau-architecture.

## Assets

- `search_asset` / `insert_asset` for marketplace props, and the generation tools (mesh, material, texture, procedural model) when available. Check each tool's schema first.
- After inserting anything from the marketplace, check it for scripts and remove ones that aren't needed (see roblox-studio-workflow), anchor it, and scale/recolour it to match the scene.
- Prefer a consistent set of assets from one style over a mix of many creators' styles.

## Workspace organisation

Top-level folders by purpose — `Map` (with sub-folders per area), `Gameplay` (interactive parts), `Spawns`, `Effects`, `NPCs`. Name everything meaningfully; "Part" ×400 makes later work, by anyone, much slower. When asked to tidy a messy Workspace, propose the structure first and move things only after checking scripts don't reference the old paths (`script_grep` for the names).

## Verify

After each stage, take a `screen_capture` from a couple of angles, including player eye level, and look for: floating or sunken pieces, gaps, z-fighting, wrong scale next to a character, unanchored parts, and overly dark or blown-out lighting. Then run a short playtest to confirm nothing falls apart and the character can walk through doors and up stairs. If you can't view the result, say so.
