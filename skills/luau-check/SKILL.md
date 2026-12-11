---
name: luau-check
description: Static checker for Roblox Luau code - syntax errors, type errors, unknown globals, wrong require paths and Roblox lint (luau-lsp + Selene, optional StyLua) on a Rojo folder, a .rbxl/.rbxlx place file, or a Studio place via its auto-recovery file, with a ranked report that separates probable bugs from strict-mode typing noise. Use it after every Luau edit and before calling any Roblox script work done, when auditing a game's code, when the user asks to lint, type-check, "check my scripts", "find bugs", or says Luau "wasn't syntax-checked", and whenever a script errors in a way a static check would have caught (nil global, misspelled require, wrong argument type).
---

# Luau check

Playtesting proves the paths you walked; a static check covers every line, including the ones a solo playtest never reaches (a player leaving mid-load, a rare UI branch). Run it before saying Roblox code is done. It costs seconds.

## Tools (installed 2026-11-10, no PATH change, call by absolute path)
`~/.luau-tools/bin/` holds `luau-lsp.exe` 1.70.1, `selene.exe` 0.32.0, `stylua.exe` 2.6.0, `rojo.exe` 7.7.1 and `lune.exe` 0.11.1, all official GitHub release binaries. Also:
- `~/.luau-tools/globalTypes.d.luau`: Roblox API types for luau-lsp. Refresh every month or two: `curl -sSL -o ~/.luau-tools/globalTypes.d.luau https://luau-lsp.pages.dev/type-definitions/globalTypes.None.d.luau`.
- `~/.luau-tools/selene/` (`selene.toml` + `roblox.yml`): the default Selene config, Roblox std, with `multiple_statements` allowed. Regenerate the std with `selene generate-roblox-std` run in that folder.

If a tool is missing (new PC), reinstall from these GitHub repos' latest releases into that folder: rojo-rbx/rojo, Kampfkarren/selene, JohnnyMorganz/StyLua, JohnnyMorganz/luau-lsp, lune-org/lune.

## Step 1: get the code onto disk
Pick the route by where the code lives:

| Code lives in | Do this |
|---|---|
| A Rojo project (`default.project.json` + `src/`) | Nothing to export. Pass `--project`. |
| A place file (`.rbxl` / `.rbxlx`) | `lune run ~/.claude/skills/luau-check/scripts/export_place.luau <place> <out_dir>` |
| Studio only (cloud / Team Create place) | Export the newest auto-recovery file, then overlay what changed since (below). |

`export_place.luau` writes Rojo-style files (`X.server.luau`, `X.client.luau`, `X.luau`, `init.*` for scripts with children) plus a `sourcemap.json` built from the real instance tree, so `require(script.Parent.X)` and `ReplicatedStorage.Shared.Y` resolve exactly. It skips subtrees named `^Backup_` by default. Add `--skip <lua pattern>` for other junk (old copies, generated data), and note that any `--skip` replaces the default, so pass `^Backup_` again too. It takes well under a second for a 200-script game.

**Studio route in detail.** Studio's MCP blocks HTTP to localhost, so scripts can't be streamed out, and a whole game's source is far too big to pass through tool output (Pell Hollow: 791 scripts, 40 MB with backups, 6.6 MB without).
1. Find the base: `ls -t "$LOCALAPPDATA/Roblox/RobloxStudio/AutoSaves/<placeId>_AutoRecovery_*.rbxl" | head -1`. Note its age. Studio doesn't refresh it reliably for Team Create places (Pell Hollow's was 31 hours old with Studio open).
2. Export it with `export_place.luau`. `studio_index.json` in the output maps each file to its Studio path.
3. Overlay the scripts edited in this session: read each one's current source with `execute_luau` (`return game.ServerScriptService.X.Source`) and Write it over the matching file. Only the scripts you touched pass through context.
4. Say in the report how old the base is. Findings in files you didn't overlay describe that older copy, so confirm one against live source (an `execute_luau` line search) before reporting it as current.

A fresher base would be an Open Cloud download of the latest saved version: `GET https://apis.roblox.com/asset-delivery-api/v1/assetId/<placeId>` with `x-api-key`, which needs the `legacy-asset:manage` scope. On 2026-11-10 the user's `ROBLOX_OPEN_CLOUD_KEY` returned 401 "Invalid API Key", so that route is unavailable until they create a valid key.

## Step 2: run the check
```bash
python -I ~/.claude/skills/luau-check/scripts/luau_check.py <src_dir> [--project default.project.json | --sourcemap <export>/sourcemap.json] [--ignore 'GLOB' ...] [--format] [--out DIR]
```
- With no `--project` and no `--sourcemap`, it builds a sourcemap from the folder layout: first-level folders are services, plus Rojo file naming.
- It uses the project's own `selene.toml` if one sits in or next to `src`, otherwise the default.
- `--ignore` globs are relative to src, for generated data modules (animation clips, baked mesh data) that only add noise.
- The report goes to `<out>/report.txt` (summary, then every finding) and `report.json`. Default out is `<src>/../.luau-check`. For a project folder you don't own, pass `--out` to the scratchpad so nothing is written into the project.
- Exit code: 1 if any `syntax` or `type` finding, 0 if clean, 2 for a setup problem.

## Step 3: read the result
Severity, worst first:
- **syntax**: the script won't load. Always fix.
- **type**: errors that survive nonstrict mode, so they are likely to fail at runtime. Unknown globals (often a local used above its declaration, which is nil at that point), unknown requires, wrong argument types, keys missing from a module table. Treat each as a probable bug and look at the code.
- **lint-error**: Selene errors (wrong argument count to a Roblox API, `if` branches that do the same thing, misused standard library). Usually real.
- **strict**: type errors that appear only because the file is `--!strict` (mixed-type tables such as `{ "Pet", 45 }`, reward tables with optional fields). Typing debt, not crashes. Report the count, don't chase it.
- **lint**: shadowing, unused locals, deprecated `wait`/`spawn`, `UDim2.new` where `fromScale`/`fromOffset` fits. Fix it in code you touch; otherwise just mention the count.

Known false positives:
- `Cannot call a value of type {X} in union: {X} | {||}` comes from `for _, v in t or {} do`, which works at runtime. A type-checker limitation; ignore it.
- Map instances (`workspace.Part`) aren't in the sourcemap, so property misuse on them isn't caught. Only script instances and their ancestors are typed.
- `Unknown require` for a module that is created at runtime or lives outside the exported services.
- The same module error is printed once per requiring file by luau-lsp; the checker removes those repeats (Rush Hour Hop: 755 raw lines became 132 unique).

## Reporting
Give the summary line, then each syntax/type/lint-error finding you judge real, with file:line and one sentence on what breaks at runtime. Give counts only for strict and lint. Never fix game code the user didn't ask you to change: list the findings and ask. For shared projects (MECH//RISE, Pell Hollow), follow the project's team protocol first.

## Verified results (2026-11-10)
- Built-in tests: `tests/good` reports zero findings and exits 0. `tests/bad` catches the syntax error, the unknown require, both type mismatches, the unknown global and deprecated `wait`, and exits 1.
- Rush Hour Hop (Rojo, 36 files, 35 strict): 6 type, 126 strict, 45 lint, in about 3 seconds. The 6 type findings are all the `or {}` iteration false positive or a minor one.
- Pell Hollow (autosave export, 222 scripts): 113 type and 18 lint-error findings, in about 12 seconds. Two were confirmed against live Studio as real bugs: `Server/Profile` line 559 calls `save` (declared at line 652) when a player leaves during load, and `Client/Binder` line 682 uses `top` (declared at line 910).

## Project-specific setups
MECH//RISE has its own `tools/lint/check.ps1` (Rokit-based, cleans up its backup export). The binaries here satisfy it: run it with `$env:Path = "$HOME\.luau-tools\bin;$env:Path"` set first. It writes into the project (`.lint/`, `tools/lint/`), so claim the work on its team board before running it.
