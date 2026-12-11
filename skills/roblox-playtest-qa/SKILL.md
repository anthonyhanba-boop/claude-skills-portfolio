---
name: roblox-playtest-qa
description: Full gameplay QA pass on a Roblox game through the Studio MCP - actually plays the game like a new player (spawn, first 60 seconds, core loop, shop, progression, rejoin/save), watches the console, server stats and screen, and produces a ranked bug report where every bug has expected / actual / repro / evidence (screenshot or console line) / likely cause, then fixes and re-verifies. Use whenever the user asks to playtest, QA, test the game, "find bugs", "does everything work", "check before I publish", "play my game and tell me what's broken", after finishing a feature or update, or before any release - even if they don't say QA. Desktop gameplay focus; hand mobile layout checks to roblox-mobile-playtest and remote abuse to roblox-exploit-fuzzer.
---

# Roblox Playtest QA

Goal: find what a real player would hit, prove each problem with evidence, fix the top ones, and prove the fixes. "It ran without errors" is not a pass.

Read `roblox-studio-workflow` first if it is not already loaded this session (target the right Studio window by place name via `list_roblox_studios`; never touch another project's window).

## 0. Scope (1 minute)
- Read the project's status/design docs (CLAUDE.md, STATUS, roadmap) for: core loop, currencies, shop, progression gates, what changed recently.
- Write a short test plan: the 5-10 player journeys to walk, ordered by how many players hit them. Recent changes first.

## 1. Static sweep before playing (cheap, catches a lot)
Run `scripts/static_probe.luau` with `execute_luau` (edit mode). It reports:
- scripts with obvious faults (deprecated `wait()`/`spawn()`, `Instance.new(...).Parent` in loops, missing `:WaitForChild` on client refs to server-made objects)
- unanchored parts in the map, parts below FallenPartsDestroyHeight, missing SpawnLocation
- RemoteEvents/Functions with no server handler found by name search
- huge part / instance counts, lights and particle emitters totals
Treat its output as leads, not verdicts; confirm by reading the script.

## 2. Play it - journeys
Start play (`start_stop_play`), then for each journey:
1. Inject `scripts/runtime_probe.luau` on the server once per session (it logs errors, warnings, leaderstats deltas, player falls/deaths, and samples heartbeat/memory every 5 s into `_G.QAProbe`).
2. Drive the player: `character_navigation` to walk to targets, `user_keyboard_input` / `user_mouse_input` for UI and abilities. Take a `screen_capture` at every meaningful moment (spawn, first prompt, purchase, reward, error).
3. After each step read `get_console_output` and pull `_G.QAProbe.report()` via `execute_luau`.
4. Note anything a player would notice: no guidance in first 10 s, stuck geometry, UI covering the action, reward not granted, currency negative, double grants, sounds missing, softlocks, long silent waits.

Mandatory journeys (add game-specific ones):
- **First 60 seconds** as a brand-new player: is the first action obvious, does it pay off fast?
- **Core loop x3**: do it three times; values should stay consistent and progress.
- **Economy**: earn -> spend -> confirm both sides changed exactly once. Try buying with insufficient funds.
- **Edge movement**: jump on every major edge, walk off the map, reset character mid-action.
- **Save/rejoin**: stop and restart play; check data persisted (if DataStores are enabled in Studio) or report that saving could not be verified.
- **Multi-client** (when multiplayer matters): run a 2-player local server test, check replication of the key state.

## 3. Bug report (write to the project, e.g. `QA/playtest-YYYY-MM-DD.md`)
One entry per bug, ranked Blocker > Major > Minor > Polish:
```
### [Major] Coins granted twice when buying Speed Coil
Expected: 100 coins removed, coil given once
Actual: 100 removed, coil given twice (Backpack has 2)
Repro: spawn -> walk to Shop -> click Speed Coil -> Buy
Evidence: screenshot qa_shop_02.png ; console "ShopService: granted SpeedCoil" x2
Likely cause: ShopService.lua:88 connects Buy handler inside CharacterAdded (re-connects per respawn)
Fix: (filled after fixing)  Verified: (filled after re-test)
```
Also include: what was tested, what could not be tested (and why), perf numbers from the probe.

## 4. Fix and re-verify
- Fix Blockers and Majors (server-authoritative fixes, no client trust). Small, targeted edits; read the script first.
- Replay the exact repro and attach new evidence. Mark Verified only with evidence.
- Re-run the static probe and the first-60-seconds journey to catch regressions.

## Rules
- Never publish. Never fire remotes with hostile payloads here (that is roblox-exploit-fuzzer's job).
- Always stop play mode when done.
- Screens and console lines are the evidence; a bug without evidence is a lead, label it so.
- Final summary to the user: counts by severity, what was fixed and verified, top remaining risks, report path.
