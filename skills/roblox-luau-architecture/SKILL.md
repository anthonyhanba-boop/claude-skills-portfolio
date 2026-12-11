---
name: roblox-luau-architecture
description: How to write and organise Luau code for a Roblox game — where scripts and modules go, module structure, typing, modern APIs versus deprecated ones, connection cleanup, and common patterns (CollectionService tags, attributes, signals). Use this whenever writing or reviewing any Roblox script or ModuleScript, setting up a new game's code structure, or refactoring messy Roblox code, even for a "quick" script.
---

# Luau code and game architecture

## Where things go

| Container | What belongs there | Visible to clients? |
|---|---|---|
| `ServerScriptService` | Server Scripts and server-only modules | No |
| `ServerStorage` | Server-only assets (maps, tools to clone, NPC templates) | No |
| `ReplicatedStorage` | Shared modules, remotes, assets both sides need | Yes |
| `ReplicatedFirst` | Loading screen code only | Yes |
| `StarterPlayer.StarterPlayerScripts` | Client code that runs once per player | Yes |
| `StarterPlayer.StarterCharacterScripts` | Client code that must restart on each respawn | Yes |
| `StarterGui` | ScreenGuis | Yes |

Anything in a replicated container can be read by exploiters, so secrets, admin lists, and reward tables that must stay hidden go on the server side.

If the game already has a structure, follow it. For a new game, prefer few entry points: one server `Script` and one client `LocalScript` that require and start ModuleScripts. This gives a deterministic start order and avoids dozens of scripts racing each other.

```
ServerScriptService/
  Main.server            -- requires and starts services
  Services/              -- DataService, ShopService, CombatService ...
ReplicatedStorage/
  Shared/                -- Config, Types, util modules
  Remotes/               -- RemoteEvents / RemoteFunctions
StarterPlayerScripts/
  Main.client
  Controllers/           -- UIController, InputController ...
```

## Module shape

```lua
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local CoinService = {}

local coinsByPlayer: { [Player]: number } = {}

function CoinService.add(player: Player, amount: number)
	coinsByPlayer[player] = (coinsByPlayer[player] or 0) + amount
end

function CoinService.start()
	Players.PlayerRemoving:Connect(function(player)
		coinsByPlayer[player] = nil
	end)
end

return CoinService
```

- Get services with `game:GetService` at the top, once.
- Keep `require` calls at the top; avoid circular requires (A requires B requires A returns a half-built table). If two services need each other, have a `start()` phase after all modules are loaded, or pass dependencies in.
- Use `--!strict` and type annotations in new code when the project uses them; export shared types from a `Types` module.
- Keep tunable numbers (prices, cooldowns, speeds) in a Config module rather than scattered through code, so balancing doesn't mean hunting through scripts.

## Use modern APIs

Old tutorials and free models are full of deprecated calls. Write the current ones:

| Don't | Do |
|---|---|
| `wait()`, `spawn()`, `delay()` | `task.wait()`, `task.spawn()`, `task.delay()`, `task.defer()` |
| `:connect()` | `:Connect()` |
| `Humanoid:LoadAnimation()` | `Humanoid.Animator:LoadAnimation()` |
| `Model:SetPrimaryPartCFrame()` | `Model:PivotTo()` |
| `workspace:FindPartOnRay()` | `workspace:Raycast()` with `RaycastParams` |
| `BodyVelocity`, `BodyGyro`, `BodyPosition` | `LinearVelocity`, `AlignOrientation`, `AlignPosition` |
| `Instance.new("Part", parent)` | create, set properties, then set `.Parent` last |
| `game.Workspace`, `game.Players` | `workspace`, `game:GetService("Players")` |
| `while true do wait() ... end` polling | an event (`Changed`, `GetPropertyChangedSignal`, `GetAttributeChangedSignal`) |
| `table.getn`, `string.len(s)` loops | `#t`, `#s` |

## Waiting for instances

- On the client, things replicated from the server may not exist yet: use `WaitForChild` (with a timeout when a missing instance should be reported rather than hang forever).
- On the server, things placed in Studio already exist: index directly. `WaitForChild` everywhere on the server just hides typos behind infinite yields.
- Handle players who joined before your `PlayerAdded` connection ran:

```lua
local function onPlayerAdded(player: Player) ... end
Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
```

Same idea for `CharacterAdded`: connect, then handle `player.Character` if it already exists.

## Clean up after yourself

Every `:Connect` returns a connection that holds its callback (and everything the callback references) alive. Leaks here are the most common cause of server memory creeping up over hours.

- Per-player state: clear tables in `PlayerRemoving`.
- Per-character state: connections on character instances die when the character is destroyed, but connections on *other* objects made per-character must be disconnected on death/removal.
- For objects with several connections/instances, collect them in a cleanup object (Trove/Janitor/Maid if the project has one, or a plain table of connections) and clean it in one place.
- `:Destroy()` instances you're done with; setting `Parent = nil` alone leaves connections alive.

## Patterns worth reaching for

- **CollectionService tags** for "all things of a kind" (kill bricks, coins, doors): one script handles `GetTagged` + `GetInstanceAddedSignal` + `GetInstanceRemovedSignal`, instead of a copy of the same script inside each part. This also works with streaming.
- **Attributes** for per-instance config and simple replicated state (`part:SetAttribute("Damage", 25)`); they show in the Properties panel so the user can tune without code.
- **RemoteEvents in one folder** with clear verb names (`RequestPurchase`, `InventoryChanged`). See the roblox-remote-security skill before writing any server handler.
- **pcall** around anything that calls Roblox web services (DataStores, MarketplaceService, HttpService, TeleportService, TextService filtering) — they fail in production as a matter of course.

## Things that bite

- `task.wait()` and any yielding call inside an event handler means state may have changed when you resume — re-check that the player/character still exists after yielding.
- Text typed by players and shown to other players must go through `TextService:FilterStringAsync` (or TextChatService); unfiltered text gets games moderated.
- `Touched` fires many times and for every limb: debounce per player, and resolve the player with `Players:GetPlayerFromCharacter(hit:FindFirstAncestorOfClass("Model"))`.
- Numbers from attributes/values can be NaN or huge; clamp before using in physics or loops.
