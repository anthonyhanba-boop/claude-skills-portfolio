---
name: roblox-studio-workflow
description: The working loop for building and changing a Roblox game through the Roblox Studio MCP tools (inspect the game tree, read and edit scripts, run Luau, playtest, read the console, take screenshots). Use this whenever a task touches a live Roblox Studio session — adding a feature, fixing a bug, "why isn't this working", building a map or UI, inserting assets — even if the user doesn't mention Studio or MCP by name. Read it before the first Studio tool call of a session.
---

# Roblox Studio workflow

Working in Studio through MCP is different from editing files on disk: there is no git, no diff, and the game tree is the source of truth. Mistakes are cheap to make and expensive to notice. This loop exists so that every change is grounded in what is actually in the place, and proven by actually running it.

The Studio tools are usually deferred. Load the ones you need in one ToolSearch call, and read each tool's schema rather than assuming its parameters.

## The loop

### 1. Orient before touching anything

- `get_studio_state` / `list_roblox_studios` — confirm which place is open and whether it is in Edit or Play mode. Edits made while playtesting are thrown away when play stops, so stop play before editing.
- `search_game_tree` and `inspect_instance` — look at how the game is laid out: where scripts live, which modules exist, naming conventions, existing remotes, tags and attributes.
- `script_grep` / `script_search` — find existing code that already does something similar. Roblox projects grow duplicate systems fast (two currency handlers, three remote folders); extend what's there instead of adding a parallel one.

- First session in a place: check it is published (unpublished places can't use API services or upload assets) and that **Game Settings → Security → Allow HTTP Requests** and **Enable Studio Access to API Services** are on. Read `game:GetService("HttpService").HttpEnabled` to check the first; the second can't be read from Luau, so if uploads or DataStores fail, ask the user to tick it. With HTTP on, imports from local files (GLB/FBX) can be automated instead of done by hand.
- Asset uploads (images, meshes, audio, animations) go through the Open Cloud API with a key the user creates in the Creator Dashboard (All tools → API Keys). Read it only from the `ROBLOX_OPEN_CLOUD_KEY` environment variable (if the session started before it was set, read the user-level value with `[Environment]::GetEnvironmentVariable('ROBLOX_OPEN_CLOUD_KEY','User')`; no restart needed); never write it into files, notes or chat. If it is missing, finish everything else and name it as the one blocker.

- Clicking Studio's own UI (Toolbox, plugin installs, Game Settings) needs computer use: request access with the exact name `robloxstudiobeta.exe` ("Roblox" grants the player, not Studio). On Hannaba, floating panels like the Toolbox open on the second monitor ("LG FHD"). VFX Studio (asset 135581141962270) is installed as of 2026-11-04.

Never guess an instance path. A script that references `ReplicatedStorage.Remotes.BuyItem` when the real folder is `ReplicatedStorage.Events` fails silently on the client with an infinite `WaitForChild` yield.

### 2. Read the script you are about to change

Use `script_read` on the full script first. Match its style: typed or untyped, how it requires modules, whether it uses a framework (Knit, a custom loader, single-script architecture). Then edit with `multi_edit` using small targeted replacements rather than rewriting whole scripts — a rewrite silently drops the user's unrelated tweaks.

### 3. Make structural changes with `execute_luau`

Creating instances, setting properties in bulk, tagging, and reorganising the tree are best done with a short Luau snippet. Guidelines:

- Make snippets idempotent: check `FindFirstChild` before creating, so re-running doesn't duplicate things.
- Wrap batches in `ChangeHistoryService` recordings (`TryBeginRecording` / `FinishRecording`) so the user can Ctrl+Z your change as one step.
- Set `Parent` last when building instances.
- Print a short summary of what was created/changed so the result is verifiable from the tool output.
- Before deleting or overwriting anything the user made, inspect it and say what will be removed.

### 4. Prove it by playtesting

A change is not done until it has run.

1. `start_stop_play` to start a playtest.
2. `get_console_output` — read errors and warnings from both server and client. Fix every new error you introduced; mention pre-existing ones rather than silently ignoring them.
3. Exercise the feature: `character_navigation` to walk somewhere, `user_keyboard_input` / `user_mouse_input` to press keys and click UI.
4. `screen_capture` to check anything visual — UI layout, a built model, lighting. Don't claim a UI "looks good" without looking at it.
5. Stop the playtest before making further edits.

If something can't be verified this way (multi-player interaction, real purchases, DataStores with API access off), say so plainly and tell the user what to test by hand.

Also run the **luau-check** skill (luau-lsp + Selene) on the scripts you changed. It catches what a playtest misses on branches you never walked, like a local used above its declaration or a misspelled require. For a Studio-only place it exports the newest auto-recovery file and overlays your edited scripts.

### 5. Report

Say what changed and where (full instance paths like `ServerScriptService.Systems.ShopService`), what you tested, and what you could not test.

## Debugging through Studio

- Start from the console output, not from theory. The stack trace gives script path and line.
- "Nothing happens" on the client is usually an infinite yield (`WaitForChild` on a wrong name), a LocalScript in a container where LocalScripts don't run (e.g. Workspace outside a character, ServerScriptService), or a remote that fires but the server handler rejects.
- Add temporary `print` statements with a unique prefix (`[DBG shop]`), reproduce, read the console, then remove them.
- Use `execute_luau` to query live state (an attribute value, how many instances carry a tag) instead of guessing.

## Field notes from real projects

Learned on Pell Hollow, MECH//RISE, Protect Your Tower, Velocity and Reality Has No Rules (October 2026). Each one cost a session time before it was understood.

- **Several Studio windows can be open**, some belonging to another Claude or a friend. Pick the studio by place name from `list_roblox_studios` before every batch of calls; its id changes each time Studio restarts. Never send calls to another project's window.
- **`require` from `execute_luau` gives you a fresh copy of the module, not the running game's.** Live state you read or change that way is not the game's state. Drive and read live state through a Studio-only debug hook instead: a `BindableFunction` in ServerStorage, created only when `RunService:IsStudio()`, that calls debug helpers (`ServerStorage.DebugBridge:Invoke("give", ...)`). If a project has none, add one before testing complex flows.
- **Edit-mode `require` caches by instance**, so a re-run build or test script runs old code. Clone the module (or the whole Shared folder) beside its dependencies, require the clone, then destroy it.
- **Studio only draws while its window is in front.** When it is covered, minimised or the monitor sleeps: `screen_capture` times out, `RenderStepped` never fires, and tweens and synthetic input don't arrive. Studio also throttles to about 15 fps when unfocused, so measure performance with Studio focused. Client loops that drive physics belong on `PreSimulation`/`Heartbeat`, not `RenderStepped`.
- **Mode limits.** The `Server` datamodel exists only in Play and `Edit` only in Edit. During Play, `script_read` can't see server scripts: read `.Source` through `execute_luau`. `execute_luau` times out after about a minute, so split long waits.
- **Studio Play uses the real DataStore** unless the game switches to a Studio-only store name. A solo test night can change the owner's own save; say so when it does (roblox-datastore).
- **Two-player test from code:** `StudioTestService:ExecuteMultiplayerTestAsync(2, {})` from Edit; the server is the datamodel that answers `execute_luau` on Server; finish with `StudioTestService:EndTest("done")`. Client-script edits need a new test.
- **Phone layout:** `StudioDeviceSimulatorService:SetDeviceAsync("iphone_17_pro")`, then clear it. If the view looks small or letterboxed, the device emulator dropdown is on a fixed device: set it to "Current device".
- **Back up before a big edit:** clone the scripts you will touch into `ServerStorage.Backup_<YYYY-MM-DD>_before_<change>`. In Team Create others may edit the same scripts, so re-read right before patching and undo line by line rather than restoring a whole backup.
- **Team Create** saves script edits to the cloud as you make them; they go live only on publish (roblox-publishing).
- **Computer use on Studio:** the process is `robloxstudiobeta.exe`. Don't call `open_application` on it (that opens a second Studio). Switch to the monitor Studio is on before clicking. If the user says they need the mouse, stop computer use and continue with MCP tools only.

## Assets

Use `search_asset` then `insert_asset` for marketplace models/audio. Inserted free models can contain scripts: after inserting, grep the inserted model for scripts and for `require(` with a numeric id, `getfenv`, `loadstring`, or `HttpService`, and remove anything that isn't needed. Tell the user what you removed.
