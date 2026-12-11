# Claude Code Skills — Roblox, Blender & Game Dev

A library of **71 [Claude Code](https://claude.com/claude-code) skills** I designed and use to build Roblox games end to end:
server-authoritative Luau systems, DataStore safety, exploit testing, UI, VFX, world building, Blender asset
pipelines and animation. Each skill is a `SKILL.md` playbook (plus scripts where needed) that an AI agent loads
before doing that kind of work, so the output follows tested rules instead of guesses.

**Built and battle-tested on my own Roblox games**, including *throw a ragdoll!* (a physics ragdoll-throwing game
with a server-owned ragdoll simulation, session-locked saves, daily streaks/quests and a painted UI).

## Highlights
- [`roblox-exploit-fuzzer`](skills/roblox-exploit-fuzzer/SKILL.md): fuzzes every RemoteEvent with bad types, NaN/inf and spam, then reports which handlers break.
- [`roblox-remote-security`](skills/roblox-remote-security/SKILL.md) + [`roblox-datastore`](skills/roblox-datastore/SKILL.md): zero-client-trust networking and session-locked, migration-safe saves.
- [`luau-check`](skills/luau-check/SKILL.md): static checking (luau-lsp + Selene) for Studio places and Rojo projects.
- [`painted-game-ui`](skills/painted-game-ui/SKILL.md): a pipeline for "painted" premium Roblox menus, procedural icon art included.
- [`roblox-biome-zones`](skills/roblox-biome-zones/SKILL.md): Blender-built prop packs + Studio scripts for whole themed zones.
- [`project-overmind`](skills/project-overmind/SKILL.md): a full "AI game studio" operating system with honest status tracking.

## Skills

### Roblox: engineering & systems

| Skill | What it does |
|---|---|
| [`camera-systems`](skills/camera-systems/SKILL.md) | Build game cameras that feel good — 2D follow with a deadzone, look-ahead, smoothing, and level-bounds clamping; 3D third-person orbit with collision and… |
| [`dialogue-systems`](skills/dialogue-systems/SKILL.md) | Build branching dialogue and narrative — a node/choice graph with conditions, variables, and localization hooks — and choose between authoring tools Ink and… |
| [`game-prompt-upgrader`](skills/game-prompt-upgrader/SKILL.md) | Turns a rough game prompt or idea (often one written by ChatGPT, or a few lines from the user) into a far stronger, fully defined, build-ready game prompt. |
| [`game-prompter`](skills/game-prompter/SKILL.md) | Turns a rough game-dev request into a short brief, then builds it to a finished, reference-beating result. |
| [`gamedev-skill-library`](skills/gamedev-skill-library/SKILL.md) | Index and router for the Blender + Roblox game-asset skill library - which skill to load for modeling, creature and horror monsters, retopology, rigging,… |
| [`luau-check`](skills/luau-check/SKILL.md) | Static checker for Roblox Luau code - syntax errors, type errors, unknown globals, wrong require paths and Roblox lint (luau-lsp + Selene, optional StyLua)… |
| [`painted-game-ui`](skills/painted-game-ui/SKILL.md) | Build front-page-quality Roblox menus (shops, rebirth, daily rewards, settings, reward reveals) the way top games do them - painted bitmap chrome (frame,… |
| [`professional-weapon-creator`](skills/professional-weapon-creator/SKILL.md) | Design production-ready Roblox weapons including firearms, melee weapons, pistols and tactical equipment. |
| [`project-overmind`](skills/project-overmind/SKILL.md) | Project Overmind, the master Roblox game development skill. |
| [`prototype-fast`](skills/prototype-fast/SKILL.md) | Build a playable prototype in about an hour to answer one question — is it fun? — with greybox primitives, a hard timebox, and explicit keep/kill criteria. |
| [`reference-to-roblox`](skills/reference-to-roblox/SKILL.md) | Study a reference game or app with Craft Anything (local reverse-engineering engine, MCP server `craft-anything`, CLI `craft-anything-cli`) and turn the… |
| [`roblox-3d-modeling`](skills/roblox-3d-modeling/SKILL.md) | Making custom 3D meshes for Roblox and getting them from Blender into Studio correctly — triangle and texture budgets, scale and orientation, pivots, UVs… |
| [`roblox-animation-pipeline`](skills/roblox-animation-pipeline/SKILL.md) | Getting animation out of Blender and into Roblox without losing quality - setting up custom skinned creature rigs Roblox accepts (root bone, 4 influences,… |
| [`roblox-audio`](skills/roblox-audio/SKILL.md) | Sound design and audio systems for Roblox — choosing, sourcing, synthesising and layering sound effects, music and ambience; Sound and SoundGroup setup, 3D… |
| [`roblox-biome-zones`](skills/roblox-biome-zones/SKILL.md) | Generate new studded biome zones for a long Roblox distance course, the way the throw game's Meadow, Desert, Jungle, Cherry Grove, Snowy Taiga and later… |
| [`roblox-building`](skills/roblox-building/SKILL.md) | Building maps, models and environments in Roblox Studio through scripts and Studio tools — scale and proportions, part organisation, lighting and… |
| [`roblox-characters`](skills/roblox-characters/SKILL.md) | Build respawn-safe Roblox character systems around Players, CharacterAdded/CharacterRemoving, Humanoid, HumanoidRootPart, Animator, R6/R15 rigs, movement,… |
| [`roblox-combat`](skills/roblox-combat/SKILL.md) | Building combat and tool systems in Roblox — melee and ranged weapons, hitboxes, raycasts and shapecasts, projectiles, damage, cooldowns, combos, knockback,… |
| [`roblox-datastore`](skills/roblox-datastore/SKILL.md) | Saving and loading player data in Roblox safely — DataStoreService, UpdateAsync, session locking, retries, autosave, BindToClose, data templates and… |
| [`roblox-exploit-fuzzer`](skills/roblox-exploit-fuzzer/SKILL.md) | Red-team your own Roblox game like a real exploiter would, automatically. |
| [`roblox-game-feel`](skills/roblox-game-feel/SKILL.md) | Adding polish and "juice" to a Roblox game — sound effects and music, particles, camera shake and FOV kicks, hit feedback, tweens, pop-ups and reward… |
| [`roblox-luau-architecture`](skills/roblox-luau-architecture/SKILL.md) | How to write and organise Luau code for a Roblox game — where scripts and modules go, module structure, typing, modern APIs versus deprecated ones,… |
| [`roblox-master-developer`](skills/roblox-master-developer/SKILL.md) | my Ultimate Roblox Developer 100-skill master system (added 7 November 2026). |
| [`roblox-monetization`](skills/roblox-monetization/SKILL.md) | Designing and implementing Robux monetization in a Roblox game — game passes, developer products, shops, premium benefits, paid random items, and… |
| [`roblox-multiplayer-matchmaking`](skills/roblox-multiplayer-matchmaking/SKILL.md) | Multi-place Roblox games and matchmaking - lobby to match flow, TeleportService:TeleportAsync with TeleportOptions (ReservedServerId GUIDs, VIP servers,… |
| [`roblox-npc-ai`](skills/roblox-npc-ai/SKILL.md) | Creating NPCs and enemy AI in Roblox — PathfindingService, chasing and patrolling, state machines, target selection, attacks, spawners and wave systems, and… |
| [`roblox-performance`](skills/roblox-performance/SKILL.md) | Finding and fixing lag in Roblox games — server script load, memory leaks, physics and part count, rendering cost, network/replication traffic, streaming,… |
| [`roblox-physics`](skills/roblox-physics/SKILL.md) | Implement Roblox physical simulation and queries with assemblies, anchoring, constraints, collision groups, CanCollide/CanTouch/CanQuery, raycasts and… |
| [`roblox-playtest-qa`](skills/roblox-playtest-qa/SKILL.md) | Full gameplay QA pass on a Roblox game through the Studio MCP - actually plays the game like a new player (spawn, first 60 seconds, core loop, shop,… |
| [`roblox-procedural-generation`](skills/roblox-procedural-generation/SKILL.md) | Procedural generation for Roblox that looks designed, not random - seeded Random and math.noise (octaves, domain warp, its 256 period and integer-zero… |
| [`roblox-publishing`](skills/roblox-publishing/SKILL.md) | Getting a Roblox game ready to release and keeping it healthy afterwards — pre-release testing, publishing settings, shipping updates without wiping data or… |
| [`roblox-quality-and-monetization-director`](skills/roblox-quality-and-monetization-director/SKILL.md) | Researches Roblox game references, distinguishes low-effort copycat presentation from polished commercial-quality experiences, and applies proven design… |
| [`roblox-remote-security`](skills/roblox-remote-security/SKILL.md) | Server-authoritative design and exploit-proofing for Roblox client-server code — RemoteEvent/RemoteFunction handlers, argument validation, rate limiting,… |
| [`roblox-rigging-animation`](skills/roblox-rigging-animation/SKILL.md) | Rigging and animating for Roblox — R6/R15 and custom rigs, Motor6D joints and skinned meshes with Bones, building armatures and animations in Blender and… |
| [`roblox-studio-workflow`](skills/roblox-studio-workflow/SKILL.md) | The working loop for building and changing a Roblox game through the Roblox Studio MCP tools (inspect the game tree, read and edit scripts, run Luau,… |
| [`roblox-ui`](skills/roblox-ui/SKILL.md) | Building Roblox GUIs that look right on every device — ScreenGui setup, Scale vs Offset sizing, layout objects and constraints, mobile/console/PC input,… |
| [`roblox-ui-design`](skills/roblox-ui-design/SKILL.md) | Visual design for Roblox interfaces — picking a style, colour palette, typography, spacing and hierarchy; styling panels, buttons, cards, bars and icons… |
| [`roblox-vault-research`](skills/roblox-vault-research/SKILL.md) | Look things up in the Top G Vault (my local Roblox knowledge base, ~4,000 notes plus an offline mirror of the official Roblox docs) before writing,… |
| [`roblox-vfx`](skills/roblox-vfx/SKILL.md) | Designing and building visual effects in Roblox — ParticleEmitters (including flipbooks), Beams, Trails, mesh-based effects, lights, Highlights and screen… |
| [`roblox-world-design`](skills/roblox-world-design/SKILL.md) | Art direction and level design for Roblox worlds - turns a game idea into a planned, original, gameplay-ready environment (region map, landmarks, routes,… |
| [`rpg`](skills/rpg/SKILL.md) | Build an RPG: stats and leveling, inventory and equipment, quests, branching dialogue, save/load, and combat. |
| [`survival-crafting`](skills/survival-crafting/SKILL.md) | Build a survival-crafting game: resource gathering, inventory, crafting and a tech tree, needs (hunger/thirst/temperature), and base building. |
| [`tower-defense`](skills/tower-defense/SKILL.md) | Build a tower defense: enemies pathing along lanes, wave spawning, towers that auto-target and fire, an economy, and lives. |

### Blender & 3D

| Skill | What it does |
|---|---|
| [`blender`](skills/blender/SKILL.md) | Working in Blender — driving it headlessly with Python (bpy/bmesh) to model, modify, clean up, UV, bake, render and export, and guiding the user through… |
| [`blender-creature-modeling`](skills/blender-creature-modeling/SKILL.md) | Professional character, creature and horror-monster modeling in Blender for real-time games - design first (silhouette, believable anatomy, horror shape… |
| [`blender-cutscene-production`](skills/blender-cutscene-production/SKILL.md) | Use for Blender cutscenes. |
| [`blender-diorama`](skills/blender-diorama/SKILL.md) | Build high-quality, richly detailed architecture and environment dioramas in Blender with Python - old-town streets, Victorian/Tudor/Georgian buildings,… |
| [`blender-geometry-nodes`](skills/blender-geometry-nodes/SKILL.md) | Geometry Nodes for game assets and set dressing in Blender 4.x/5.x - scattering rocks, debris, grass and props with density masks, instancing, procedural… |
| [`blender-hard-surface-props`](skills/blender-hard-surface-props/SKILL.md) | Hard-surface and prop modeling in Blender 5.x for Roblox games - crates, barrels, lockers, consoles, terminals, machines, generators, doors, vending… |
| [`blender-lookdev-render`](skills/blender-lookdev-render/SKILL.md) | Lighting, camera composition and rendering in Blender for presenting assets - character and monster turntables, Roblox game icons and thumbnails, horror… |
| [`blender-rigging-weights`](skills/blender-rigging-weights/SKILL.md) | Rigging for deformation quality in Blender for characters and creatures headed to Roblox - armature planning for bipeds, quadrupeds and horror creatures… |
| [`blender-texturing-baking`](skills/blender-texturing-baking/SKILL.md) | UV mapping, PBR texturing and texture baking in Blender for game assets - seam placement, texel density, padding, mirrored UVs; PBR material authoring;… |
| [`facial-jaw-rigging`](skills/facial-jaw-rigging/SKILL.md) | Faces and mouths for Blender characters and creatures going to Roblox - jaw hinge placement and open/close arcs, tongue chains (stretch and curl), lips and… |
| [`voxel-pet-design-prompts`](skills/voxel-pet-design-prompts/SKILL.md) | Prompt maker for blocky voxel game creatures in Claude Design: writes first prompts, reviews screenshots, writes fix rounds, plans rosters, and locks… |

### Animation & cinematics

| Skill | What it does |
|---|---|
| [`animation`](skills/animation/SKILL.md) | Animation principles, keyframing, curves and blending. |
| [`animation-principles`](skills/animation-principles/SKILL.md) | Animation craft that makes motion feel alive instead of robotic - the 12 principles turned into concrete frame counts at 30 fps, spacing and easing, Blender… |
| [`cinematic-animation-director`](skills/cinematic-animation-director/SKILL.md) | Create Roblox intro sequences, boss reveals, camera sequences, transitions and gameplay trailers. |
| [`cinematic-performance-editing`](skills/cinematic-performance-editing/SKILL.md) | Use for scene edits. |
| [`cinematic-scene-direction`](skills/cinematic-scene-direction/SKILL.md) | Use for movie-style scenes. |
| [`horror-creature-animation`](skills/horror-creature-animation/SKILL.md) | Designing and animating horror monsters and heavy creatures that feel massive, predatory and alive - locomotion with real weight, predatory stalk, sprint… |
| [`universal-r15-animation-director`](skills/universal-r15-animation-director/SKILL.md) | 'R15 Roblox animation: measure rig, IK, verify, export.'. |
| [`universal-r6-blender-animation-director`](skills/universal-r6-blender-animation-director/SKILL.md) | 'R6 Roblox animation in Blender: calibrate, pose, export.'. |
| [`weapon-animation-specialist`](skills/weapon-animation-specialist/SKILL.md) | Create first-person and third-person weapon animations including equip, fire, reload, inspect, aim and melee actions. |

### Three.js

| Skill | What it does |
|---|---|
| [`threejs-gltf-loading`](skills/threejs-gltf-loading/SKILL.md) | Load glTF/GLB models in three.js with GLTFLoader and play their skinned animations with AnimationMixer, including DRACO/Meshopt-compressed meshes and KTX2… |
| [`threejs-materials-lighting`](skills/threejs-materials-lighting/SKILL.md) | Light and shade a three.js scene: choose materials (MeshStandardMaterial PBR vs unlit MeshBasicMaterial), add ambient/hemisphere/directional/point/spot… |
| [`threejs-scene-setup`](skills/threejs-scene-setup/SKILL.md) | Stand up a three.js scene: import maps and the three/addons path, the Scene/PerspectiveCamera/WebGLRenderer trio, the setAnimationLoop render loop,… |

### E-commerce

| Skill | What it does |
|---|---|
| [`dropship-ads-creatives`](skills/dropship-ads-creatives/SKILL.md) | Getting traffic and sales for a dropshipping store — TikTok, Meta (Facebook/Instagram), Google/Pinterest ads, organic TikTok and UGC, influencer seeding, ad… |
| [`dropship-operations`](skills/dropship-operations/SKILL.md) | Running the back end of a dropshipping business — order fulfilment and automation, shipping times and tracking, customer service (email/chat templates, AI… |
| [`dropship-product-research`](skills/dropship-product-research/SKILL.md) | Finding and validating products for a dropshipping store — winning-product criteria, where to find trends (TikTok, Amazon movers, AliExpress, Google… |
| [`dropship-store-building`](skills/dropship-store-building/SKILL.md) | Building and optimising a dropshipping store — Shopify (or WooCommerce/Wix) setup, one-product vs niche vs general stores, branding and store names, themes,… |

### Other

| Skill | What it does |
|---|---|
| [`asset-security-vetting`](skills/asset-security-vetting/SKILL.md) | Vet anything before it is downloaded, installed or run - Blender add-ons and extensions, .blend files, Python scripts, asset packs (models, textures,… |

## Using them
Copy any folder from `skills/` into `~/.claude/skills/` and Claude Code picks it up automatically.

## Credits
Some skills cite techniques I learned from other creators' courses and videos (noted inline where used).
`roblox-vault-research` is adapted from [Goldenyan0/roblox-claude-skills](https://github.com/Goldenyan0/roblox-claude-skills) (MIT).
Skills written by other people are not included in this repo.
