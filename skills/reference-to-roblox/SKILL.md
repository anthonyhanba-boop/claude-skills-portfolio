---
name: reference-to-roblox
description: Study a reference game or app with Craft Anything (local reverse-engineering engine, MCP server `craft-anything`, CLI `craft-anything-cli`) and turn the findings into an ORIGINAL Roblox game or feature - REFERENCE → INSPECTION → TECHNICAL ANALYSIS → DESIGN PLAN → ROBLOX IMPLEMENTATION → TESTING → REFINEMENT. Covers the authorization gate (Clean room vs Deep), the 15-dimension analysis template with confirmed/inferred/assumed labels, translating mechanics into Roblox services and Luau architecture, and saving reusable research to the vault. Use whenever the user says "study / analyse / break down / reverse-engineer / figure out how X works", names a game to learn from or "make something like", gives a game folder, executable, website or gameplay video as a reference for a Roblox build, or mentions Craft Anything - even if they only say "use this game as reference".
---

# Reference → Roblox (with Craft Anything)

Craft Anything finds out how software is built and what it does, with evidence. Claude turns that into an
original Roblox game using the user's Roblox skills. Craft Anything's own `rebuild` targets Unity/Unreal/Godot,
web and native stacks, **not Roblox**, and spawns a separate Opus run per round - don't use `rebuild` for Roblox
work; use its study tools and do the Roblox build here.

Setup facts (installed and tested 2026-11-12 on my PC): `~\Tools\craft-anything\craft-anything-0.6.1-windows-x64-portable\`
(signed, checksum- and GPG-verified). MCP server `craft-anything` registered in Claude Code user config with
`mcp --clean-room`; its tools appear as `mcp__craft-anything__*` in sessions started after that (find them with
ToolSearch "craft-anything"). Full notes: vault `Roblox Development/Craft Anything Integration (2026-11-12).md`.

## 1. Authorization gate (decide before any tool call)

| Target | Mode | Allowed |
|---|---|---|
| The user's own files, projects, exported places, their own builds, open-source software whose licence allows it | **Deep** | read files, code, assets; findings may be reused for their own work |
| Software the user licenses AND says they're authorised to inspect, offline/single-player, no anti-cheat | **Deep**, one run, user must name it | study structure and mechanics; never put its assets, code, text or branding into the new game |
| Any **Roblox experience** (other people's games), online/competitive games, anything with anti-cheat (Roblox client, Fortnite, VRChat, Gorilla Tag, GTA Online, Rocket League, Valorant...) | **Clean room only** | public pages, the user's screenshots/videos, window pictures, visible behaviour |
| Unknown or unclear permission | **Clean room**, ask the user one question | |

Never: bypass DRM, encryption, logins or anti-cheat; attach debuggers/Frida to protected or online games; read
Roblox client memory or cache; claim source code was recovered unless it was actually present (Deep shows
decompiled or disassembled code - say "decompiled", not "source"). Roblox experiences' server code never reaches
the player's PC at all, so nothing about it can be "recovered"; infer server behaviour from what you see.

Deep runs are per-run and explicit: CLI `--deep` (or ask the user to restart the MCP server with `--deep`).
Tools that run code or open sites (web_site_open, walkthroughs) need approval: in the CLI pass `--allow-run`
only for a target you've cleared; through MCP the request becomes an approval.

## 2. Inspection (what to run)

**Clean-room online games:** ask the user up front for gameplay video or screenshots - without them camera,
animation, VFX, sound and performance can only be [assumed]. Also load `roblox-master-developer` and
`project-overmind` at the start, as the user's rules require.

Tool ids below use underscores (MCP names); the CLI form uses dashes (`core_target_triage` →
`core-target-triage`). Use MCP tools if loaded, else the CLI (`craft-anything-cli <tool-id-with-dashes> --help` shows parameters; add
`--project <folder>.cany` so evidence persists across calls; `--format text|md|json`).

- **What is it:** `core_target_triage` (engine + version, how code ships, libraries, scenes, size) - Deep.
- **Games (Deep):** `game_archives_list`, `game_unity_list`, `game_unity_bundle_list`, `game_pak_list`,
  `game_iostore_list`, `game_unity_code_names_show` (IL2CPP names), `core_packed_files_list` (Godot packs).
  Export tools (`game_unity_asset_export`, `game_unreal_texture_export`, `game_pak_extract`) only for the user's
  own projects - for licensed games, study in place, don't extract into project folders.
- **Running behaviour (Clean room ok):** `native_window_capture`, `runtime_ui_read`, `runtime_walkthrough_record`,
  `runtime_captures_compare` - only on single-player programs with no anti-cheat.
- **Websites/store pages (Clean room):** `web_site_open` gives only observed facts (title, size, counts);
  `web_page_show` (page text/source) is refused in Clean room, and each CLI call is a new process so later
  browser tools can't reach the page. For clean-room text use WebFetch on public pages and wikis; for captures
  use the built-in browser tools (or `--cdp-endpoint` to a browser left running).
- **Bookkeeping:** `core_hypothesis_record`, `core_finding_record`, `core_unknown_add`, `core_evidence_export`,
  `core_report_write`. Findings must cite Craft Anything evidence ids, so outside sources (wikis, videos) go in
  the analysis note, not the ledger - in Clean room the ledger adds little; keep it for Deep work. Results come back with confidence (`observed`, `inferred`...). Trust `observed`; verify
  `inferred` (in testing, triage wrongly called an unpacked Rust exe "packed").
- **Video references:** Claude can't watch video directly; extract frames (ffmpeg if available) and read them as images.

## 3. Technical analysis template

Write one note per reference. Every line is tagged **[confirmed]** (seen in evidence/frames), **[inferred]**
(reasoned from evidence) or **[assumed]** (no evidence yet). Skip dimensions that don't apply.

```
# <Reference> - analysis (<date>)   Mode: Clean room|Deep   Authorization: <why allowed>
Sources: <evidence ids, frames, pages>
1 Core loop (30 s / 5 min / session)      9 Map layout & level design
2 Movement (speeds, jumps, dash, air)    10 Environmental art direction
3 Controls (PC / mobile / gamepad)       11 Animation behaviour (timing, blends, cancels)
4 Camera (mode, distance, FOV, shake)    12 VFX (readability, timing, layering)
5 Combat / interaction                   13 Sound (feedback, ambience, mix)
6 Progression & economy                  14 Multiplayer (authority, sync, matchmaking)
7 Inventory                              15 Performance characteristics
8 UI & menus (hierarchy, states, flow)
What makes it feel good (the 3-5 things that matter most):
What we will NOT take (branding, characters, art, text, exact layouts):
Open unknowns:
```

## 4. Design plan (before any building)

Turn principles into an original concept (Overmind rule): name the defining mechanic, list the closest
existing games, say what's shared and what's genuinely different. Then map each kept principle to Roblox:

| Reference aspect | Roblox implementation | Skill |
|---|---|---|
| Movement feel | Humanoid tuning or custom controller, client prediction + server validation | roblox-physics, roblox-game-feel |
| Camera | Camera module, shake/FOV kicks | camera-systems |
| Combat | Server-authoritative hit validation, remotes | roblox-combat, roblox-remote-security |
| Progression/economy | DataStore profiles, sinks/sources | roblox-datastore, roblox-economy-balancing |
| Inventory | Server-owned inventory, replicated view | roblox-luau-architecture |
| UI | Original style, mobile-first scaling | roblox-ui, roblox-ui-design |
| World/map | Art brief → layout → build | roblox-world-design, make-map |
| Models | Blender originals | blender-*, roblox-3d-modeling, make-model |
| Animation | Original keyed anims | make-anim, animation-principles |
| VFX/SFX | Client effect modules | roblox-vfx, roblox-audio |
| Multiplayer | Server authority, matchmaking | roblox-multiplayer-matchmaking |
| Performance | Budgets, streaming | roblox-performance, roblox-mobile-playtest |

Write the plan into the project's docs with milestones; prototype the central mechanic first.

## 5. Implementation, testing, refinement

Build with `roblox-master-developer` + `project-overmind` + the area skills (read `roblox-studio-workflow` before
the first Studio call). Test in Studio: play mode, console, screenshots, mobile emulation, multi-client where
networking matters. Compare against the reference side by side - feel, timing, readability - not by copying
its look. Fix highest-impact gaps first; record three statuses per feature and the 1-10 scores.

## 6. Keep the research

Save analyses to the vault: `Roblox Development/Reference Library/<Reference> - Analysis (<date>).md` (reusable
across games) and link it from the game's own folder; add each new note to `Index.md`. Export Craft Anything
evidence (`core_evidence_export`) next to the project, not into the Top G Vault. Before analysing a reference,
check the Reference Library - don't redo research that exists.
