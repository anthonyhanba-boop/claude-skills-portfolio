---
name: roblox-publishing
description: Getting a Roblox game ready to release and keeping it healthy afterwards — pre-release testing, publishing settings, shipping updates without wiping data or breaking live servers, soft shutdowns, version rollback, analytics and retention, onboarding, and store-page basics. Use this whenever the user talks about releasing, publishing, launching, or updating their game, asks whether it's ready, wants a pre-launch checklist, asks why players leave quickly or how to grow, or wants analytics/funnel tracking added.
---

# Publishing and live operations

Publishing itself is the user's action in Studio (File → Publish to Roblox) and settings on the Creator Dashboard; don't claim to have published or changed dashboard settings. The job here is making sure what gets published works, and that updates don't hurt a live game.

## Field notes from real projects

From Pell Hollow and Velocity (October 2026):

- **No publish API.** The Studio MCP can't publish, and `StudioPublishService` is nil at the identity `execute_luau` runs at. Publish only after the user says so in the current session; a go-ahead doesn't carry over to later sessions. With it: bring the Studio window forward, check its title matches `*<place name>*Roblox Studio*`, send Esc, then Alt+P (`[System.Windows.Forms.SendKeys]::SendWait("%p")`), and wait about 20 s. Never send keys if any other window is in front. In the File menu, "Save to Roblox" sits directly above "Publish to Roblox": zoom in before clicking, because one misclick published a game.
- **Confirm on the Creator Hub, not in Studio** (`game.PlaceVersion` doesn't change in the open session). From a Creator Hub tab, `fetch('https://develop.roblox.com/v1/assets/<placeId>/published-versions', {credentials:'include'})` lists published versions with exact times. Owners also publish without saying, so compare the newest published time with your last edit before you say what is live.
- **Restart servers** after a confirmed publish: Creator Hub → the experience → Server management → tick the place → Restart Servers.
- **Before publishing,** ServerScriptService holds only the intended scripts (a stray enabled test script once went live), and a test console is clean.
- **The Creator Hub works only in the user's signed-in browser** (Claude in Chrome); the built-in browser lands on the login page. A tab left behind a fullscreen game gets frozen, so open a fresh tab. If uploads stall, shim `document.visibilityState`/`hidden` to visible and dispatch `visibilitychange`.
- **Thumbnails:** to stop native file dialogs popping up, override `HTMLInputElement.prototype.click` for `type=file`, click "Upload thumbnail", then `file_upload`. New uploads go to the top of the list (10 at most), so upload in reverse order. Permanently deleting a thumbnail is the user's click. Swapping the icon needs their explicit say-so.
- **Age and fees:** a game rated for under-16s needs 250 engaged players or a 1,000 R$ fee. Never pay it; that's the user's call. Keep real trademarks (car brands, other games) out of names and store pages.

## Pre-release checklist

Go through this before a first release or a large update, and report each item as checked, failed, or not verifiable.

**Works**
- Clean playtest: no errors in server or client console from join through the core loop.
- New-player path: join with fresh data and play the first five minutes. Is it obvious what to do?
- Multiplayer: Studio's local server test with 2+ players for anything interactive (trading, combat, shared objects, leaderboards). Many bugs only appear with a second player.
- Respawn: die and confirm UI, tools, and state come back correctly.
- Leave and rejoin: data saves and loads; then the same after stopping the server with players in it.
- Mobile: check UI and controls in the device emulator at phone size. Most players are on phones.

**Safe**
- Every `OnServerEvent`/`OnServerInvoke` validated (roblox-remote-security).
- Data saving handles load failure, has session locking and `BindToClose` (roblox-datastore).
- Purchases go through `ProcessReceipt` and are saved before being acknowledged (roblox-monetization).
- Player-entered text is filtered. No leftover free-model scripts (`require` with numeric ids, `loadstring`, `getfenv`).
- Debug prints, test commands, and "give me 1M coins" shortcuts removed or locked to the owner's UserId on the server.

**Performs**
- Server and client stay smooth with a realistic number of players and objects; memory steady over a longer session (roblox-performance).
- `StreamingEnabled` on for larger maps.

**Settings the user must set** (remind them; these live in Game Settings / Creator Dashboard)
- Experience set to Public, max players and server fill chosen, supported devices selected.
- Maturity/content questionnaire completed — unrated experiences are restricted.
- API services enabled if DataStores are used; third-party sales/teleports only if needed.
- Icon, thumbnails, name and description (see below).

## Updating a live game

When a new version is published, **existing servers keep running the old version** until they empty or are restarted. New servers get the new version. So for a while both versions run at once against the same DataStores.

- **Data must be compatible both ways.** A new version may add fields (old servers ignore them); it must not rename, remove, or change the type of existing fields without a migration that also tolerates old servers still writing the old shape. Reconcile against a template on load and bump a data version for shape changes (roblox-datastore).
- **Don't change DataStore names or key formats** — that silently gives every player fresh data, which looks exactly like a wipe.
- **Remotes**: if a remote's arguments change, old clients can't be talking to new servers (a server and its clients are always the same version), so that's safe — but anything cross-server (MessagingService, MemoryStore, shared DataStore formats) must tolerate both versions.
- **Restarting servers**: the dashboard's restart-servers-for-updates option moves everyone to the new version. It kicks players, so use it for important fixes and prefer low-traffic times.
- **Soft shutdown**: for a friendlier restart, in `BindToClose` teleport players to a reserved server and back so they land in a new-version server instead of being kicked to the home page. Save data before teleporting.
- **Test on a copy first.** Keep a separate test place (or a private copy of the experience) with its own DataStores for risky changes; never try a data migration first on live data.
- **Small, frequent updates** beat rare giant ones: easier to test, easier to find what broke.
- **Rollback**: every publish is kept in version history on the dashboard; a bad update can be reverted there. A rollback restores code, not player data — another reason data changes must be backward compatible.
- Use a server-side feature flag in Config (or a value read from a DataStore/MemoryStore) for risky features so they can be switched off without republishing.

Keep a short changelog and tell players what's new in-game (an update panel or a version label) — visible updates bring players back.

## Analytics: knowing why players leave

The numbers that matter, all on the Creator Dashboard:

- **Day-1 / Day-7 retention**: the share of new players who return. Low D1 means the first session isn't hooking people.
- **Average session length**: short sessions mean the core loop runs out or frustrates quickly.
- **Conversion and revenue per user**, once the above are healthy. Monetizing a game that doesn't retain is wasted effort.

Add event tracking with `AnalyticsService` on the server so the dashboard can show where players drop off:

- **Onboarding funnel**: log each step of the first-time experience (spawned → first action → first reward → first upgrade → first shop open) with `LogOnboardingFunnelStepEvent`. The step with the biggest drop is the thing to fix.
- **Economy events**: log currency sources and sinks with `LogEconomyEvent` to see whether players are starved or flooded.
- **Custom events** for key actions (rebirths, boss kills, level completes) with `LogCustomEvent`.

Wrap calls in pcall, log from the server only, and check current parameter shapes in the Roblox docs when writing the calls rather than relying on memory.

## The first five minutes

Most players who leave do so almost immediately. Common causes and fixes:

- **Don't know what to do** → a visible goal within seconds: an arrow, a highlighted object, a single short prompt. Not a wall of tutorial text.
- **Nothing rewarding happens** → make the first reward arrive within 30 seconds and the first upgrade within a couple of minutes.
- **Slow load** → streaming, lighter spawn area, a loading screen that ends as soon as the player can act.
- **Interrupted** → no purchase prompts, pop-ups, or long cutscenes before the first fun moment.
- **Broken on their device** → test on phone size and with touch controls.

Give players a reason to return: daily rewards, a goal just out of reach when they're likely to stop, progress that visibly persists.

## Store page

The icon and thumbnails decide whether anyone clicks. Advise the user:

- Icon: one clear subject, bright and high contrast, readable at tiny size, little or no text.
- Thumbnails: real gameplay moments showing what the player does, not a logo on a background.
- Name: short, says what the game is; avoid keyword stuffing.
- Description: first two lines say what you do and why it's fun; then updates and controls.
- Don't copy another game's name, art, or assets — that risks takedown.

## Honest reporting

When asked "is it ready?", answer with the checklist results: what was tested and passed, what failed, and what couldn't be tested from Studio (real purchases, live DataStores with many servers, real devices). Don't say it's ready on the strength of a single clean solo playtest.
