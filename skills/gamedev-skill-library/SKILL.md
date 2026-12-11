---
name: gamedev-skill-library
description: Index and router for the Blender + Roblox game-asset skill library - which skill to load for modeling, creature and horror monsters, retopology, rigging, weight painting, facial/jaw/tongue rigging, animation quality, creature animation, texturing and baking, lighting and rendering, Geometry Nodes, Blender Python, Roblox import/export, animation pipeline, optimisation and security - plus the shared, dated Roblox specs file. Use at the start of any Blender, 3D asset, character, creature, animation or Roblox asset-production task to pick every relevant skill, and whenever a Roblox mesh, rig, texture or animation limit is needed.
---

# Game-asset skill library (Blender + Roblox)

Load this first on asset work, then load **every** skill in the rows the task touches. Most tasks touch 3-5
(for example a monster = creature-modeling + texturing-baking + rigging-weights + facial-jaw-rigging +
horror-creature-animation + roblox-animation-pipeline). Roblox numbers live in one place:
`references/roblox-specs.md` (dated; re-check the source when it matters).

## Map

| Category | Skill | Use it for |
|---|---|---|
| **Security & verification** | `asset-security-vetting` | Before any download, add-on, plugin, `.blend`, free model or repo |
| **Blender core / Python** | `blender` | Headless bpy loop, mesh report, previews, FBX export script |
| | `blender-geometry-nodes` | Procedural scatter, modular pieces, GN built from Python, realize for export |
| **Modeling** | `blender-creature-modeling` | Characters, creatures, horror monsters: design, sculpt, retopology, LODs, polycount |
| | `make-model` | Picture → finished Roblox model (fwjelaa kit) |
| | `design-model` | Hero asset as three.js → GLB |
| | `blender-diorama` | Buildings, streets and environments with real detail |
| | `roblox-3d-modeling` | Roblox budgets, scale, pivots, import, collision fidelity |
| | `professional-weapon-creator` | Weapons |
| | `blender-hard-surface-props` | Crates, machines, lockers, consoles, doors, modular kits: clean bevels, trim sheets, tested prop_kit.py |
| **Texturing & materials** | `blender-texturing-baking` | UVs, PBR, high→low bakes, SurfaceAppearance maps |
| **Rendering & lighting** | `blender-lookdev-render` | Turntables, thumbnails, icons, mood stills, composition |
| | `blender-film` / `blender-forest` / `blender-car-film` | Cinematic shots and short films |
| **Rigging & facial** | `blender-rigging-weights` | Armatures, deform quality, weight painting, 4-influence limit |
| | `facial-jaw-rigging` | Jaw, tongue, eyelids, shape keys vs bones, FACS dynamic heads |
| | `roblox-rigging-animation` | Roblox rig types, Motor6D vs Bones, playback code, priorities, markers |
| **Animation** | `animation-principles` | Weight, timing, mechanics, cycles, transitions, anti-robotic review |
| | `horror-creature-animation` | Monster move sets: stalk, chase, search, grab, wall-break, roar, recover |
| | `make-anim` | Reference clip → finished R6/R15 animation (fwjelaa kit) |
| | `weapon-animation-specialist` | FPS and third-person weapon animation |
| | `cinematic-animation-director` | Intro and boss-reveal camera sequences |
| **Roblox asset importing** | `roblox-animation-pipeline` | Blender → Roblox animation: control rig bake, FBX, import, publish, verify |
| | `lihfolk:roblox-asset-import`, `lihfolk:roblox-blender-modeling` | LihFolk plugin routes for importing and modeling |
| **Roblox development** | `roblox-master-developer` + `project-overmind` | Always on Roblox requests (CLAUDE.md) |
| | `roblox-world-design` | Art direction + level design for any map/world/lobby/dungeon; plans, then hands building to `make-map` / `roblox-building` |
| | `roblox-characters`, `roblox-npc-ai`, `roblox-combat`, `roblox-physics`, `roblox-vfx`, `roblox-audio`, `roblox-studio-workflow` | Systems around the asset |
| | `roblox-multiplayer-matchmaking` | Lobbies, queues, parties, reserved match servers, teleports, rounds |
| | `roblox-procedural-generation` | Seeded worlds, chunks, terrain, dungeons, loot tables that look designed |
| **Optimisation & performance** | `roblox-performance`, `lihfolk:roblox-performance-audit` | Triangles, draw calls, bones, streaming, mobile |

## Typical pipelines

**Horror monster for a Roblox game**
1. `asset-security-vetting` for any reference assets or add-ons.
2. `blender-creature-modeling`: design sheet, silhouette tests, sculpt, retopology to budget.
3. `blender-texturing-baking`: UVs, bake, SurfaceAppearance maps.
4. `blender-rigging-weights` + `facial-jaw-rigging`: deform rig, jaw, tongue, weights checked.
5. `animation-principles` + `horror-creature-animation`: move set, each move reviewed.
6. `roblox-animation-pipeline`: bake, export, import, publish, frame-compare in Studio.
7. `roblox-npc-ai` + `roblox-rigging-animation`: AI states drive the tracks, with markers for hits and roars.
8. `blender-lookdev-render`: a turntable and thumbnail for review.

**Avatar-compatible character:** the same steps, but follow the R15 body spec in `references/roblox-specs.md`
(names, 19 attachments, cages, triangle budgets) from the blockout onwards.

## When to use
At the start of any Blender, 3D asset, character, creature, animation or Roblox asset task, and whenever a
Roblox limit (triangles, bones, influences, textures, FACS names, FBX settings) is needed.

## Workflow
1. Read the task and tick every category in the map it touches. Load those skills before working.
2. If anything is downloaded or installed, run `asset-security-vetting` first.
3. Take Roblox numbers from `references/roblox-specs.md`. If a number decides something important, re-open its
   linked source page, because Roblox revises them.
4. Follow each skill's own loop (build → render or test → compare with the reference → fix), and finish with its
   quality checklist.
5. In the report, name the skills used and what was verified versus assumed.

## Best practices
- One fact, one place: Roblox numbers stay in the specs file. Skills link to it rather than restating it, and
  the file gets a new date when a fact changes.
- Prefer the most specific skill (make-anim over generic animation advice for a reference clip), but still load
  the craft skills (animation-principles) for quality.
- Use the scripts shipped with skills (anim_audit, weights_check, facs_scaffold, bake_maps, turntable,
  gn_scatter, mesh_report) as automatic checks before showing work.

## Common mistakes
- Loading only one skill for a multi-stage task (for example, modeling a monster but skipping the rigging and
  topology needs that animation brings later).
- Quoting Roblox limits from memory instead of the specs file.
- Installing a tutorial's add-on without vetting it.
- Assuming these skills exist in claude.ai chats (they don't, unless uploaded there).

## Quality standard
Every deliverable passes the checklist of each skill used, plus the global quality bar in CLAUDE.md. Rate it
honestly: prototype or finished, and what was tested where.

## Roblox compatibility
Covered by `references/roblox-specs.md` (dated 2026-11-08) and the per-skill "Roblox compatibility" sections.

## Where these skills live and who can use them
- All are **personal Claude Code skills** in `~\.claude\skills\<name>\` on my PC, available in
  every Claude Code session on this PC (terminal, desktop Code tab, IDE extensions, scheduled tasks).
- Plugin skills (`lihfolk:*`, `anthropic-skills:*`, `design:*`) come from installed plugins, also machine-wide.
- **Not automatic elsewhere:** claude.ai chats, the Claude mobile and Mac apps, Cowork and cloud sessions don't
  read this folder. They load skills uploaded to the claude.ai account, so upload a skill's zip there
  (frontmatter in this library uses only `name` and `description`, which uploads accept).
- Project-specific skills belong in `<project>/.claude/skills/`.

## Official sources (check these first)
- Blender manual: https://docs.blender.org/manual/en/latest/ · Python API: https://docs.blender.org/api/current/
  (offline copies ship with the Blender MCP server's `data/manual` and `data/api` folders)
- Roblox Blender guide: https://create.roblox.com/docs/art/blender
- Roblox export requirements: https://create.roblox.com/docs/art/modeling/export-requirements
- Mesh specs: https://create.roblox.com/docs/art/modeling/specifications
- Character bodies: https://create.roblox.com/docs/avatar/character-bodies/specifications
- Dynamic heads (FACS): https://create.roblox.com/docs/avatar/dynamic-heads/specifications
- Textures / SurfaceAppearance: https://create.roblox.com/docs/art/modeling/texture-specifications ·
  https://create.roblox.com/docs/art/modeling/surface-appearance
- Claude Code skills: https://code.claude.com/docs/en/skills
