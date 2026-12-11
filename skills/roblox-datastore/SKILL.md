---
name: roblox-datastore
description: Saving and loading player data in Roblox safely — DataStoreService, UpdateAsync, session locking, retries, autosave, BindToClose, data templates and migrations, leaderboards with OrderedDataStore, and using ProfileStore. Use this whenever a Roblox task involves persistence of any kind (coins, inventory, levels, settings, leaderstats that should save, global leaderboards), or the user reports data loss, rollbacks, duplicated items, or "data didn't save" — even if they just say "make it save".
---

# Player data that doesn't get lost

Data loss is the fastest way to kill a Roblox game: players forgive bugs, not wiped progress. DataStore calls are network requests that fail, throttle, and race with each other, so saving code has to be written for failure from the start.

## First decision: library or hand-rolled

If the project already uses a data library (ProfileStore, ProfileService, DataStore2, Suphi's DataStore), keep using it and follow its conventions.

For a new game, recommend **ProfileStore** (the successor to ProfileService). It handles session locking, autosave, retries, and shutdown correctly, which is hard to get right by hand. Hand-roll only when the user wants no dependencies; then follow every rule below.

## The rules

### 1. Load once, keep in memory, save occasionally

Load a player's data when they join into a server-side table. Game code reads and writes that table. Save on a timer and on leave. Never call the DataStore on every coin pickup — the per-server budget is roughly `60 + 10 × players` requests per minute for gets and the same for sets, and writes to the same key are throttled to about one every 6 seconds.

### 2. Never save data that failed to load

This is the classic wipe bug: `GetAsync` errors, code falls back to default data, then the leave-save overwrites the real data with defaults.

Track a `loaded` flag per player. If loading fails after retries, kick the player with a friendly message ("Couldn't load your data, please rejoin") and never write for that session.

### 3. pcall and retry everything

```lua
local function retry<T>(attempts: number, fn: () -> T): (boolean, T | string)
	local result
	for i = 1, attempts do
		local ok
		ok, result = pcall(fn)
		if ok then return true, result end
		task.wait(2 ^ i) -- backoff: 2s, 4s, 8s
	end
	return false, result
end
```

### 4. Write with UpdateAsync, not SetAsync

`UpdateAsync` reads the current value and writes the new one in one step, so you can compare before overwriting (session lock, version counter) and refuse a stale write by returning `nil`. `SetAsync` blindly overwrites.

### 5. Session-lock the key

Without a lock, a player who hops servers quickly can load on server B before server A has saved, then A's late save or B's stale load rolls back or duplicates items (this is how trade dupes work).

Store lock metadata with the data: `{ data = ..., lock = { jobId = game.JobId, time = os.time() } }`. On load, use `UpdateAsync`: if another server's lock is present and recent (under ~30 minutes), don't take the data — wait and retry, then kick if it persists. On final save, write the data and clear the lock in the same `UpdateAsync`. Refresh the lock timestamp with each autosave.

### 6. Save on every exit path

- `Players.PlayerRemoving` — final save and release lock, then drop the in-memory table.
- Autosave loop — every 60–120 seconds, staggered across players so they don't all hit the budget together.
- `game:BindToClose` — on shutdown, save all remaining players in parallel (`task.spawn` each) and wait until they finish; the server gives about 30 seconds. In Studio, BindToClose can stall stopping the playtest, so keep the wait short when `RunService:IsStudio()`.

### 7. Template + reconcile + version

```lua
local TEMPLATE = {
	version = 1,
	coins = 0,
	inventory = {},
	settings = { music = true },
}
```

After loading, fill in any keys missing from the saved data from the template (deep copy; don't share table references between players). This lets you add fields without breaking old saves. For changes to the *shape* of existing data, bump `version` and write an explicit migration step from each old version.

### 8. Only store what DataStores accept

Values must be JSON-like: numbers, strings, booleans, and tables with either all-string keys or sequential integer keys. No Instances, Vector3, Color3, CFrame, functions, mixed-key tables, or NaN. Serialise those to plain numbers/strings. Store item **ids**, not item instances. Limit is 4 MB per key — plenty, unless logs or histories grow unbounded, so cap arrays.

### 9. Keys

Use `"Player_" .. player.UserId` — never the player's name, which can change. One key per player holding one table is better than a key per stat (fewer requests, saves are consistent with each other).

## leaderstats

`leaderstats` is display only. Create the folder and values on the server, set them from the in-memory data, and update them when data changes. Don't treat the IntValue as the source of truth and don't save by reading it back.

## Global leaderboards

Use an `OrderedDataStore` keyed by UserId with an integer value. Write each player's score at most on autosave/leave, and refresh the displayed board on a timer (every 60 s or so) with `GetSortedAsync(false, 50)`. Resolve names with `Players:GetNameFromUserIdAsync` in a pcall and cache them.

## Testing

- DataStores in Studio need **Game Settings → Security → Enable Studio Access to API Services**, and the place must be published. If calls fail in Studio with an access error, tell the user to turn this on rather than working around it.
- Use a separate DataStore name in Studio (`"PlayerData_Dev"`, chosen with `RunService:IsStudio()`) so test sessions can't corrupt live data. Without one, Studio Play writes the real store: in one of the user's games a solo test night changed the owner's live save, and a Studio Play session took the save lock while the owner was in the live game. If a project has no Studio store, say so whenever a test touched real data.
- Test the unhappy paths: join/leave quickly, stop the server with players in it, simulate a load failure and confirm nothing is written.

## Diagnosing "my data didn't save"

Check in this order: API access off in Studio → no `BindToClose` (last player leaving shuts the server before the save finishes) → saving unsupported types (error in console) → default data overwriting after a failed load → client changing values the server never saw (a LocalScript editing leaderstats only changes it locally) → request throttling warnings in the console.
