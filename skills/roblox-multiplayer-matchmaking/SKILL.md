---
name: roblox-multiplayer-matchmaking
description: Multi-place Roblox games and matchmaking - lobby to match flow, TeleportService:TeleportAsync with TeleportOptions (ReservedServerId GUIDs, VIP servers, teleport data and why it is untrusted), retries and TeleportInitFailed, cross-server queues with MemoryStoreService (sorted maps, expirations, request and memory quotas, UpdateAsync claims), parties that travel together, MessagingService for cross-server events and server browsers, round state machines (intermission, round, results, mid-round joins, AFK, disconnect and reconnect windows), data consistency across places, and testing teleports in Studio. Includes a typed MatchmakingService. Use for a lobby, queue, matchmaking, parties or squads, reserved match servers, teleports between places, a server browser, rounds or game modes, or when teleports fail, players get stuck queued, or matches start with the wrong players.
---

# Roblox multiplayer and matchmaking

## Purpose
Move the right players into the right server at the right time, then run a fair match there, without trusting the
client and without losing data on the way. Lobby, queue, teleport and match server are four systems that must agree.
Most bugs live in the seams between them: stale queue entries, double assignment, teleports that silently fail, or a
match server that believes the teleport data.

## Required knowledge
- Server/client split and module layout: **roblox-luau-architecture**. Remote validation and rate limits:
  **roblox-remote-security**. Player data and session locks: **roblox-datastore** (and
  `lihfolk:roblox-datastore-safety`). Request budgets and profiling: **roblox-performance**. Whole-game planning:
  **project-overmind**. A custom round or mode system end to end: `lihfolk:roblox-system-builder`.
- Verified facts (official docs, read 2026-11-10). Re-check these before quoting them to the user.

| Fact | Value | Source |
|---|---|---|
| Teleport API | `TeleportService:TeleportAsync(placeId, players, options?)`, **server only**. Client `Teleport()` is deprecated | create.roblox.com/docs/projects/teleport |
| Reserved server | Set `TeleportOptions.ReservedServerId = HttpService:GenerateGUID(false)`. The first teleport with a new ID creates the server; reusing the ID routes more players there. In production `game.PrivateServerId` equals that ID | same page |
| Deprecated | `TeleportOptions.ShouldReserveServer`, `TeleportOptions.ReservedServerAccessCode` (and the old `ReserveServer` access-code flow) | TeleportOptions reference |
| Teleport data | `TeleportOptions:SetTeleportData(t)`, read with `player:GetJoinData().TeleportData`. **Visible to the client and unencrypted**: never put currency, inventory or authority in it | teleport page |
| Failures | Wrap in `pcall` and retry (especially reserved servers). A call can succeed and still fail later, which fires `TeleportService.TeleportInitFailed(player, teleportResult, errorMessage, placeId, options)`. Retry `Flooded` after about 15 s and `Failure` after about 1 s; don't retry invalid results | teleport page |
| Same game only | You can teleport only between places that share the start place's GameId | teleport page |
| Secure teleports | Access Control for Places → "Secure within universe only" makes non-start places reachable only by server teleports | teleport page |
| MemoryStore request quota | **1000 + 120 × concurrent users** request units per minute, per game (shared by all servers) | /docs/cloud-services/memory-stores |
| MemoryStore memory quota | **64 KB + 1.2 KB × users**, per game. It shrinks only after an 8-day trailing period | same |
| Structure limits | 1,000,000 items; 100 MB per structure; 100,000 RU/min per structure; value ≤ 32 KB; expiration 0–3,888,000 s (45 days, also the default) | same (status-code table) |
| Partition | One sorted map or queue lives on one partition; throttling starts around 30,000 RU/min (an estimate, may change). Shard hot structures | same |
| Read costs | `GetRangeAsync` costs 1 unit per item returned (minimum 1). `Queue:ReadAsync` costs the same plus 1 unit per 2 s of waiting | same |
| Studio | **`TeleportAsync` can be tested in Studio Test and Team Test**: the destination opens as a new test server. In Test mode `PrivateServerId` and `JobId` are empty, VIP teleports fail, and `GetPlayerPlaceInstanceAsync` doesn't work | teleport page |
| MessagingService | `PublishAsync(topic, message)`, `SubscribeAsync(topic, callback) → RBXScriptConnection` | MessagingService reference |
| MessagingService limits | **Unverified on 2026-11-10**: the current pages list no size or rate numbers. Treat delivery as best-effort, keep messages small, check the docs before depending on a number | none |

## When to use
Lobby/hub plus match places; queue buttons; ranked or casual modes; parties; "play with friends"; reserved arenas;
round-based games in a single place; server browsers; cross-server announcements; teleport failures; players stuck
in a queue; wrong rosters in a match.

## Workflow
1. **Decide the topology.** Single place with rounds (simplest, no teleports) → hub + match places (scales, isolates
   matches) → hub + persistent reserved servers (raids, private lobbies). Write it in the project's architecture doc.
2. **Define modes in config:** `MatchSize`, `MinToStart`, `MaxPartySize`, `PlaceId`, queue timeout, and backfill
   allowed or not. Never hard-code these in services.
3. **Queue (lobby side).** The server validates the request (mode exists, rate limit, not already queued, leader of
   their party, party members all in this server), then writes **one entry per party** to a MemoryStore sorted map
   with a short expiration. The owning server refreshes its entries on a heartbeat so crashed servers' entries
   expire on their own.
4. **Matchmaker.** Exactly one server per mode forms matches. Elect it with a lock held by `UpdateAsync` on a hash
   map, using an expiration slightly longer than the tick. It reads the oldest entries, packs parties into full
   matches (never splitting a party), **claims each entry atomically with `UpdateAsync`** (abort if it is already
   claimed), writes the authoritative roster to a hash map under the match ID, then marks the entries as assigned.
5. **Teleport.** Each owning lobby server sees its entry is assigned and teleports its own members together with
   `TeleportOptions.ReservedServerId = matchId`. Use pcall, retries and a `TeleportInitFailed` handler. On final
   failure, put the party back in the queue at the front.
6. **Match server.** On start, read the roster from the hash map using `game.PrivateServerId`. **Kick anyone not on
   the roster** (unless backfill is allowed). Run the round state machine. Hold a reconnect window for missing
   players. Save results through the data service, then return everyone to the hub.
7. **Test** (see Testing requirements), measure the request rate on the MemoryStore observability dashboard, and
   then document the flow in the project docs.

## Implementation standards (code)

Placement (exact):
```
ReplicatedStorage
  Shared
    MatchmakingConfig        (ModuleScript)  modes and tunables
  Remotes
    Matchmaking              (Folder)
      JoinQueue              (RemoteFunction)  client -> server: (mode: string) -> (ok, reason)
      LeaveQueue             (RemoteEvent)
      QueueStatus            (RemoteEvent)     server -> client: (state, info)
ServerScriptService
  Systems
    Matchmaking
      SafeTeleport           (ModuleScript)
      MatchmakingService     (ModuleScript)  lobby place only
      MatchBootstrap         (Script)        match place only: roster check + round loop
    Bootstrap                (Script)        require(MatchmakingService).start() in the lobby place
```

`MatchmakingConfig`:
```lua
--!strict
export type Mode = { PlaceId: number, MatchSize: number, MinToStart: number, MaxPartySize: number }
return {
	QueueTtl = 60,          -- s; entries expire if their lobby server stops refreshing
	HeartbeatEvery = 20,    -- s; lobby refreshes its own entries (well under QueueTtl)
	MatchmakerTick = 3,     -- s
	PollAssignedEvery = 3,  -- s
	RosterTtl = 1800,       -- s; match roster lifetime
	JoinCooldown = 2,       -- s per player
	Modes = {
		Duo = { PlaceId = 0, MatchSize = 2, MinToStart = 2, MaxPartySize = 2 },
		Squad = { PlaceId = 0, MatchSize = 8, MinToStart = 8, MaxPartySize = 4 },
	} :: { [string]: Mode },
}
```

`SafeTeleport` (pattern from the official teleport guide, typed, with a give-up callback):
```lua
--!strict
local TeleportService = game:GetService("TeleportService")
local ATTEMPTS, RETRY_DELAY, FLOOD_DELAY = 5, 1, 15

local SafeTeleport = {}
SafeTeleport.onGaveUp = nil :: ((players: { Player }, err: string) -> ())?

function SafeTeleport.teleport(placeId: number, players: { Player }, options: TeleportOptions?): boolean
	for attempt = 1, ATTEMPTS do
		local ok, err = pcall(TeleportService.TeleportAsync, TeleportService, placeId, players, options)
		if ok then return true end
		warn(("[SafeTeleport] attempt %d failed: %s"):format(attempt, tostring(err)))
		task.wait(RETRY_DELAY * attempt)
	end
	if SafeTeleport.onGaveUp then SafeTeleport.onGaveUp(players, "teleport failed") end
	return false
end

TeleportService.TeleportInitFailed:Connect(function(player: Player, result: Enum.TeleportResult, msg: string, placeId: number, options: TeleportOptions)
	if result == Enum.TeleportResult.Flooded then task.wait(FLOOD_DELAY)
	elseif result == Enum.TeleportResult.Failure then task.wait(RETRY_DELAY)
	else
		warn(("[SafeTeleport] invalid teleport %s: %s"):format(result.Name, msg))
		if SafeTeleport.onGaveUp then SafeTeleport.onGaveUp({ player }, msg) end
		return
	end
	if player.Parent then SafeTeleport.teleport(placeId, { player }, options) end
end)

return SafeTeleport
```

`MatchmakingService` (lobby). One queue entry per party. The matchmaker is elected by a lock. Entries are claimed
atomically, the roster is written to a hash map, and each owning server teleports its own players.
```lua
--!strict
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")
local MemoryStoreService = game:GetService("MemoryStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.MatchmakingConfig)
local SafeTeleport = require(script.Parent.SafeTeleport)
local Remotes = ReplicatedStorage.Remotes.Matchmaking

type Entry = { members: { number }, jobId: string, mode: string, t: number, matchId: string? }

-- Party lookup is injected by the party system; default = solo.
local MatchmakingService = {}
MatchmakingService.getParty = function(player: Player): (number, { number })
	return player.UserId, { player.UserId } -- (partyKey, member userIds); leader's UserId is the key
end

local locks = MemoryStoreService:GetHashMap("MM_Locks")
local rosters = MemoryStoreService:GetHashMap("MM_Rosters")
local maps: { [string]: MemoryStoreSortedMap } = {}
for mode in Config.Modes do maps[mode] = MemoryStoreService:GetSortedMap("MM_Q_" .. mode) end

local mine: { [string]: string } = {}    -- entryKey -> mode, entries this server owns
local lastJoin: { [number]: number } = {}

local function retry<T>(fn: () -> T, tries: number?): (boolean, T | string)
	local n = tries or 3
	for i = 1, n do
		local ok, res = pcall(fn)
		if ok then return true, res end
		if i < n then task.wait(2 ^ i) end -- 2, 4 s: exponential backoff per the docs
	end
	return false, "MemoryStore request failed"
end

local function status(userIds: { number }, state: string, info: any?)
	for _, id in userIds do
		local p = Players:GetPlayerByUserId(id)
		if p then Remotes.QueueStatus:FireClient(p, state, info) end
	end
end

local function join(player: Player, mode: unknown): (boolean, string?)
	if typeof(mode) ~= "string" or not Config.Modes[mode] then return false, "bad mode" end
	local now = os.clock()
	if now - (lastJoin[player.UserId] or 0) < Config.JoinCooldown then return false, "slow down" end
	lastJoin[player.UserId] = now
	local partyKey, members = MatchmakingService.getParty(player)
	if partyKey ~= player.UserId then return false, "only the party leader can queue" end
	if #members > Config.Modes[mode].MaxPartySize then return false, "party too big" end
	for _, id in members do if not Players:GetPlayerByUserId(id) then return false, "party not all here" end end
	local key = tostring(partyKey)
	if mine[key] then return false, "already queued" end
	local entry: Entry = { members = members, jobId = game.JobId, mode = mode, t = os.time() }
	local ok = retry(function() maps[mode]:SetAsync(key, entry, Config.QueueTtl, os.time()) end)
	if not ok then return false, "queue unavailable" end
	mine[key] = mode
	status(members, "Queued", { mode = mode })
	return true
end

local function leave(player: Player)
	local key = tostring(player.UserId)
	local mode = mine[key]
	if not mode then return end
	mine[key] = nil
	retry(function() maps[mode]:RemoveAsync(key) end)
	status({ player.UserId }, "Left")
end

-- Matchmaker: runs only on the server holding the per-mode lock.
local function holdLock(mode: string): boolean
	local ok, got = retry(function()
		return locks:UpdateAsync("mm_" .. mode, function(cur)
			if cur == nil or cur == game.JobId then return game.JobId end
			return nil -- someone else holds it; abort without writing
		end, Config.MatchmakerTick * 3)
	end, 1)
	return ok and got == game.JobId
end

local function claim(mode: string, key: string, matchId: string): boolean
	local ok, res = retry(function()
		return maps[mode]:UpdateAsync(key, function(e: Entry?, sortKey)
			if e == nil or e.matchId ~= nil then return nil end -- gone or already claimed
			e.matchId = matchId
			return e, sortKey
		end, Config.QueueTtl)
	end, 2)
	return ok and res ~= nil
end

local function formMatches(mode: string)
	local m = Config.Modes[mode]
	local ok, items = retry(function()
		return maps[mode]:GetRangeAsync(Enum.SortDirection.Ascending, 100)
	end, 1)
	if not ok or typeof(items) ~= "table" then return end
	local open: { { key: string, value: Entry, taken: boolean? } } = {}
	for _, it in items :: { any } do
		if it.value and it.value.matchId == nil then table.insert(open, it) end
	end
	while true do -- greedy oldest-first packing; parties never split
		local picked, count = {}, 0
		for _, it in open do
			if not it.taken and count + #it.value.members <= m.MatchSize then
				table.insert(picked, it); count += #it.value.members
			end
			if count == m.MatchSize then break end
		end
		if count < m.MinToStart then return end
		local matchId = HttpService:GenerateGUID(false)
		local roster, claimed = {}, {}
		for _, it in picked do
			if claim(mode, it.key, matchId) then
				table.insert(claimed, it)
				for _, id in it.value.members do table.insert(roster, id) end
			end
			it.taken = true
		end
		if #roster >= m.MinToStart then
			retry(function() rosters:SetAsync(matchId, { mode = mode, members = roster, t = os.time() }, Config.RosterTtl) end)
		else -- lost a race; release what we claimed
			for _, it in claimed do
				retry(function() maps[mode]:UpdateAsync(it.key, function(e: Entry?, sk) if e and e.matchId == matchId then e.matchId = nil; return e, sk end return nil end, Config.QueueTtl) end, 1)
			end
		end
	end
end

-- Owning servers: refresh entries, notice assignments, teleport own members.
local function pollMine()
	for key, mode in table.clone(mine) do
		local ok, e = retry(function() return maps[mode]:GetAsync(key) end, 1)
		if ok and e == nil then mine[key] = nil -- expired; tell members
			status({ tonumber(key) :: number }, "Expired")
		elseif ok and typeof(e) == "table" and e.matchId then
			mine[key] = nil
			local players = {}
			for _, id in e.members do local p = Players:GetPlayerByUserId(id); if p then table.insert(players, p) end end
			local opts = Instance.new("TeleportOptions")
			opts.ReservedServerId = e.matchId
			opts:SetTeleportData({ mode = mode }) -- cosmetic only; the roster comes from MM_Rosters
			status(e.members, "Teleporting")
			task.spawn(SafeTeleport.teleport, Config.Modes[mode].PlaceId, players, opts)
			retry(function() maps[mode]:RemoveAsync(key) end, 1)
		end
	end
end

local function heartbeat()
	for key, mode in table.clone(mine) do
		retry(function()
			maps[mode]:UpdateAsync(key, function(e: Entry?, sk) if e and e.matchId == nil then return e, sk end return nil end, Config.QueueTtl)
		end, 1)
	end
end

function MatchmakingService.start()
	Remotes.JoinQueue.OnServerInvoke = join
	Remotes.LeaveQueue.OnServerEvent:Connect(leave)
	Players.PlayerRemoving:Connect(function(p) leave(p); lastJoin[p.UserId] = nil end)
	SafeTeleport.onGaveUp = function(players) -- put them back to the menu, not silently stuck
		for _, p in players do Remotes.QueueStatus:FireClient(p, "TeleportFailed") end
	end
	task.spawn(function() while true do task.wait(Config.HeartbeatEvery); heartbeat() end end)
	task.spawn(function() while true do task.wait(Config.PollAssignedEvery); if next(mine) then pollMine() end end end)
	task.spawn(function()
		while true do
			task.wait(Config.MatchmakerTick)
			for mode in Config.Modes do if holdLock(mode) then formMatches(mode) end end
		end
	end)
end

return MatchmakingService
```

`MatchBootstrap` (match place). The roster is authoritative and teleport data is ignored for authority:
```lua
--!strict
local Players = game:GetService("Players")
local MemoryStoreService = game:GetService("MemoryStoreService")
local rosters = MemoryStoreService:GetHashMap("MM_Rosters")
local allowed: { [number]: boolean } = {}
local ok, roster = pcall(function() return rosters:GetAsync(game.PrivateServerId) end)
if ok and typeof(roster) == "table" then for _, id in roster.members do allowed[id] = true end end
local function gate(p: Player)
	if game.PrivateServerId == "" then return end -- Studio Test mode: PrivateServerId is empty
	if not allowed[p.UserId] then p:Kick("This match is full or has ended.") end
end
Players.PlayerAdded:Connect(gate)
for _, p in Players:GetPlayers() do gate(p) end
-- then: RoundService:start(roster) (state machine below)
```

Round state machine (inside a match or a single-place game): `Waiting → Intermission → Round → Results → (Return | Intermission)`.
- One server-owned state value (an attribute on a `MatchState` folder) that clients only read. Each state has an
  entry function, an exit function and a deadline. Clients render from the attribute and never decide transitions.
- Mid-round joins: spectate until the next intermission, unless the mode supports backfill.
- AFK: no input for N seconds (the server sees no movement or actions) → warn, then move them to spectate.
- Disconnect: keep the slot and stats for a reconnect window (60–120 s). A returning player rejoins via `TeleportAsync` with
  the same `ReservedServerId` (store matchId in their DataStore profile while the match runs).
- End: save results through the data service with `UpdateAsync`, then `SafeTeleport` everyone to the hub place.

## Best practices
- **The hash-map roster is authority; teleport data is a hint.** Validate everything the client sends (mode
  string, cooldown, party leadership, presence) on the server.
- One sorted map per mode (sharded per region or bracket if one gets hot). Short expirations plus explicit removes.
  A heartbeat refresh means crashed lobbies clean themselves up.
- Never split parties. Pack oldest-first so wait times stay fair. Relax MMR or bracket rules as wait time grows,
  and expose that in config.
- Teleport parties in **one** `TeleportAsync` call so they land together. Set a custom teleport GUI on the client
  for a polished hand-off.
- Budget: each queued party costs about 1 `GetAsync` per poll plus 1 refresh per heartbeat (about 23 RU/min at the
  defaults). The matchmaker costs about 1 + items read per tick. Check the observability dashboard against
  `1000 + 120 × CCU`.
- Use MessagingService only for nice-to-have events (announcements, a server browser refreshed about every minute).
  Never use it for anything that must arrive.
- Keep data consistent: one DataStore across places with session locking. Release the lock on `PlayerRemoving` in
  the hub and acquire it in the match (see roblox-datastore). Never carry progress in teleport data.

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| Trusting `GetJoinData().TeleportData` for team or roster | Exploiters join any match or pick a team | Roster from MemoryStore keyed by `PrivateServerId` |
| Reading the queue with `GetRangeAsync`, then `RemoveAsync`, with no claim | Two matchmakers put one player in two matches | Single elected matchmaker plus `UpdateAsync` claim |
| No expiration or heartbeat | Ghost players from crashed servers block matches | Short TTL, refreshed by the owning server |
| `ShouldReserveServer` / `ReserveServer` access codes in new work | Deprecated path | `ReservedServerId = GenerateGUID(false)` |
| Teleport without pcall or `TeleportInitFailed` | Players stuck in the lobby, "queued" forever | SafeTeleport plus give-up → requeue or notify |
| Polling MemoryStore every frame or per player per second | `TotalRequestsOverLimit`, the whole game's queues throttle | Poll every 3 s, cache, back off on errors |
| Client-side round timer decides the end | Desync, and exploitable | Server state machine; clients only display |
| Per-player `SubscribeAsync` topics in a busy lobby | Subscription limits and request load | One topic per server or feature |

## Quality requirements
- No player can be in two matches or none after a successful match form (verified by the double-claim test).
- Queue → teleport takes under 10 s once enough players are queued. Failure paths always tell the player and return
  them to the menu.
- Match servers reject non-roster players. Results save exactly once.
- MemoryStore usage stays under 50 % of quota at the expected peak CCU (dashboard screenshot or estimate written down).

## Testing requirements
1. **Studio Test** (published place, so teleports work): start 2–4 players in Team Test or local server+clients.
   Queue, match, teleport into the destination test server, and check the roster gate kicks a non-roster account.
   Note that `PrivateServerId` is empty in Test mode (the gate skips) and VIP teleports fail.
2. **Race test:** run two lobby servers (two Team Test sessions) and queue simultaneously. Exactly one match forms
   per full group.
3. **Failure tests:** set an invalid `PlaceId` and check the give-up path. Kill a lobby server mid-queue and check its
   entries expire within `QueueTtl`. Disconnect in a match and check the reconnect window.
4. **Security:** fire `JoinQueue` with a wrong type, an unknown mode, spam (rate limit), and as a non-leader. Use
   **roblox-exploit-fuzzer** for remotes.
5. **Load:** estimate RU/min for the target CCU from the budget line above. After launch, compare with the dashboard.
6. Record what was actually run (Tested / Verified in Studio / Untested) in the project's status file.

## Integration with other systems
- **Party:** inject `getParty`, so the party system owns membership and leadership.
- **Data:** the session lock moves hub → match → hub. Match results go through the data service only.
- **UI:** `QueueStatus` drives queue, teleporting, failed and expired states (roblox-ui / roblox-ui-design: every
  state visible, a cancel button that really leaves).
- **Analytics:** log queue time, match fill and teleport failure counts (roblox-publishing).
- **Monetization:** never sell queue priority that breaks fairness in ranked modes (roblox-monetization).

## Trusted docs
- Teleport between places: https://create.roblox.com/docs/projects/teleport
- TeleportService: https://create.roblox.com/docs/reference/engine/classes/TeleportService
- TeleportOptions: https://create.roblox.com/docs/reference/engine/classes/TeleportOptions
- Memory stores (limits, best practices, observability): https://create.roblox.com/docs/cloud-services/memory-stores
- MemoryStoreQueue: https://create.roblox.com/docs/reference/engine/classes/MemoryStoreQueue
- Cross-server messaging: https://create.roblox.com/docs/cloud-services/cross-server-messaging
- MessagingService: https://create.roblox.com/docs/reference/engine/classes/MessagingService
