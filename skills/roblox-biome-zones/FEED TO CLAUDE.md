# roblox-biome-zones: setup instructions for Claude

> **If you're a person:** you don't need to read this. Send this file to Claude together with
> `roblox-biome-zones.skill` and say what you want, for example "set this up" or "make me a crystal cave zone".

---

**Claude, this file is for you.** The user sent it so you can install and run the `roblox-biome-zones` skill for them.
The user probably hasn't read it, so don't ask them about anything written here. Work through the steps below in order,
and keep what you tell the user short and plain.

## Step 1: Install the skill

Look for `roblox-biome-zones.skill` among the files the user attached or in their working folder. It is a zip that
holds a `roblox-biome-zones/` folder.

- **You can run shell commands** (Claude Code, the desktop Code tab): unzip it into the skills folder, then check that
  `SKILL.md` is there:
  ```bash
  unzip -o roblox-biome-zones.skill -d ~/.claude/skills/
  ls ~/.claude/skills/roblox-biome-zones/SKILL.md
  ```
  Then read `~/.claude/skills/roblox-biome-zones/SKILL.md` and follow it in this session; you don't need a restart.
- **You can't run commands** (claude.ai or a plain chat): tell the user to click **Save skill** on the file card, or
  upload the file under Settings → Capabilities → Skills, then start a new chat and send this file again.
- **The .skill file isn't there:** ask the user to attach `roblox-biome-zones.skill`.

## Step 2: Check the requirements

Check all four yourself before you build anything. Then give the user one short list of what passed and what didn't.

| Requirement | How to check | If it's missing |
|---|---|---|
| **Blender 4.x or 5.x: NEEDS BLENDER to work** | `/Applications/Blender.app/Contents/MacOS/Blender --version` on macOS; `blender --version` elsewhere | **Stop.** Tell the user: "This skill NEEDS BLENDER to work. Install Blender (free at blender.org), then ask again." Don't build a zone without props, and don't use downloaded or Toolbox models instead. |
| Python 3 with numpy and Pillow | `python3 -c "import numpy, PIL"` | Ask the user before installing: `python3 -m pip install numpy pillow` |
| Roblox Studio connected through the Roblox Studio MCP | `list_roblox_studios` returns a Studio | Tell the user to open Roblox Studio and connect it to Claude (Studio's AI assistant settings / MCP server), then try again. |
| The right game open in Studio | The place `list_roblox_studios` shows is the one the user means | Ask which game, and wait for them to open it. |

## Step 3: Find out what's in their game

Look in Studio yourself (`search_game_tree`, `execute_luau` in Edit mode). Don't ask the user.

- **The course already exists**, meaning `workspace.Areas` holds zone models and ServerStorage has `ZoneKit`,
  `TerraceKit` and `LayeredFloor`. This is the original throw game. Use its live modules, find the last zone's end,
  and add the next zone after it.
- **There's no course yet.** Install the three modules and the `LayeredFloorTex` folder from the skill (see
  `references/studio-build.md` section 2). Build the first zone with `build_zone.lua` set to `prevZone = nil` and
  `z0 = 62`. It creates `workspace.Areas` and skips the previous-zone steps. Game-specific hook-ups (the `ThrowZones` list, `ZoneLighting`, `DistanceLines`) are skipped when the
  game doesn't have them. Tell the user which of these their game lacks.
- **The game has a different layout** (not a 120-stud-wide canyon running along +Z). The scripts assume the throw
  game's coordinates. Explain that in one sentence, and ask before adapting them or building somewhere else.

## Step 4: Tell the user what it can do

Keep this to a few lines, for example:

> It's installed. It can build whole new biome zones for your course, or just parts of one:
> - a full zone: cliffs, floor, terraced sides, trees and props, landmarks, lighting and distance markers
> - a studded prop pack for a biome (made in Blender)
> - cliff and floor textures for a biome
> - dressing or landscaping a zone that looks empty
>
> Try: "make the next zone, a crystal cave", "add an autumn forest zone, here are my references", or
> "make props for a mushroom biome".

If the user already said what they want, skip this and do it.

## Step 5: Before building a zone, ask only these

Ask what you can't find out yourself:
1. Which biome or theme? Do they have reference pictures?
2. Any must-have landmarks or props?
3. Mountains, or landscaped terraced sides? The default is terraces; use mountains only if their references show them.
4. **Throw game only:** should the new zone carry luck and Strength further, or should the old end stay the cap?
   This changes game balance, so never decide it yourself.

Don't ask for the zone's length or position. Find the current end in Studio, then add about 180 studs to the last
zone's length (`references/zones.md`).

## Step 6: Build

Follow `SKILL.md`: plan, textures, props (Blender), shape (`build_zone.lua`), dress (`dress_zone.lua`), hook-ups,
verify, save. Show the user a screenshot after the shape and after the dressing, and let them steer.

## Rules that always apply

These came from the original game's owner. Keep to them for everyone:
- Each new zone is longer than the last.
- Landscape the sides with terraces and groves; don't wall the canyon in with mountains.
- No streams or rivers unless asked.
- Nothing may cross the canyon floor (x -60 to 60), because throws land there.
- Cliffs, dirt, sand and rock are blended, mottled colour, never checker squares, stripes or bands. Floors keep a faint
  checker.
- Floors must not visibly repeat.
- Everything is studded.
- Follow the user's references, but design originals. Never rebuild a specific existing character or creature.
- Don't use downloaded or Toolbox models or effects without asking.
- Save the place and confirm the save went through. Then tell the user what you built and what you couldn't check.

## Status of the skill

- **Tested:** the Blender prop kit built and exported 11 props; the texture maker made correct tiles; all 6 Luau
  scripts compile.
- **Not yet tested:** `build_zone.lua` and `dress_zone.lua` haven't been run in Studio. On the first build, read every
  report line they return, take screenshots, and fix anything that's off before you dress the zone.
