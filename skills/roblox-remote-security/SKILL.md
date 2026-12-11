---
name: roblox-remote-security
description: Server-authoritative design and exploit-proofing for Roblox client-server code — RemoteEvent/RemoteFunction handlers, argument validation, rate limiting, purchases and developer products, and anti-cheat sanity checks. Use this whenever writing or reviewing anything that crosses the client-server boundary in a Roblox game (shops, combat, currency, inventory, trading, tools, admin commands, ProcessReceipt), or when the user mentions exploiters, hackers, cheating, or duped items — even if they only ask for "a remote that gives coins".
---

# Remote security: the server decides

On Roblox the client is fully under the player's control. An exploiter can read every LocalScript and replicated module, fire any RemoteEvent with any arguments at any rate, and move their own character anywhere. The only code that can be trusted is code running on the server. Everything below follows from that.

## The core rule

A remote carries a **request**, never a **result**. The client says what it wants to do; the server works out whether that is allowed and what the outcome is.

```lua
-- Exploitable: the client states the outcome
GiveCoins.OnServerEvent:Connect(function(player, amount)
	addCoins(player, amount)
end)

-- Safe: the client states intent, the server derives everything else
CollectCoin.OnServerEvent:Connect(function(player, coin)
	if typeof(coin) ~= "Instance" or not coin:IsA("BasePart") then return end
	if not CollectionService:HasTag(coin, "Coin") then return end
	if coin:GetAttribute("Collected") then return end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root or (root.Position - coin.Position).Magnitude > 15 then return end

	coin:SetAttribute("Collected", true)
	addCoins(player, Config.CoinValue) -- value comes from the server
	coin:Destroy()
end)
```

Never accept from the client: prices, amounts, damage, rewards, cooldown state, another player's identity as "who did it", or "I own this". The first argument `player` is supplied by Roblox and is the only argument that can be trusted.

## Checklist for every server handler

Go through these for each `OnServerEvent` / `OnServerInvoke`:

1. **Type-check every argument** with `typeof`. Clients can send nil, tables, wrong types, or instances of the wrong class.
2. **Sanity-check numbers**: reject NaN (`x ~= x`), infinities, negatives, non-integers where an integer is expected, and out-of-range values. `-math.huge` quantity in a buy handler is a classic way to gain money.
3. **Bound strings and tables**: cap string length; don't iterate a client-sent table without a size cap.
4. **Look up, don't trust**: take an item id from the client, then read the price/stats from a server-side table. Unknown id → return.
5. **Check ownership and state on the server**: does the player actually have the item, enough currency, the tool equipped, is alive?
6. **Check plausibility**: distance to the target, line of sight where it matters, cooldown elapsed according to the *server's* clock.
7. **Rate-limit**: track last-call time per player per remote; drop excess calls.
8. **Make the state change atomic**: check then deduct then grant with no yield in between, so two rapid calls can't both pass the check (the usual cause of duplication bugs). If a yield is unavoidable, set a per-player "busy" flag first.
9. **Fail silently**: just `return`. Don't error (stack traces in the console help nobody) and don't tell the client why.

A small per-player rate limiter:

```lua
local lastCall: { [Player]: { [string]: number } } = {}

local function allowed(player: Player, key: string, interval: number): boolean
	local now = os.clock()
	local calls = lastCall[player]
	if not calls then
		calls = {}
		lastCall[player] = calls
	end
	if now - (calls[key] or 0) < interval then return false end
	calls[key] = now
	return true
end

Players.PlayerRemoving:Connect(function(player) lastCall[player] = nil end)
```

## RemoteFunctions

- Client → server `InvokeServer` is fine; validate exactly like an event.
- Avoid server → client `InvokeClient`. The client can never return, hanging the server thread forever, or return garbage. Use a RemoteEvent out and another back if a reply is needed.

## Combat and movement

The client owns its character's physics, so speed, fly, and teleport hacks can't be prevented outright — only detected and made unprofitable.

- Hit detection: let the client report a hit for responsiveness, then verify on the server — attacker alive, weapon equipped, cooldown elapsed, target within the weapon's range plus a latency allowance. Compute damage on the server.
- Movement checks: compare position deltas over time against the maximum plausible speed with generous tolerance; on violation move the character back rather than kicking, since lag produces false positives.
- Keep anything valuable (reward triggers, checkpoint logic, win conditions) in server-side checks, not client `Touched` handlers.
- Set network ownership of important unanchored parts (NPCs, vehicles others rely on, physics puzzle pieces) to the server with `SetNetworkOwner(nil)` when players shouldn't be able to fling them.

## Purchases

- Handle developer products only in `MarketplaceService.ProcessReceipt` on the server. Grant the item, **save it successfully**, then return `Enum.ProductPurchaseDecision.PurchaseGranted`. If anything fails, return `NotProcessedYet` so Roblox retries.
- Make granting idempotent: record `receiptInfo.PurchaseId` in the player's saved data and skip receipts already recorded, because ProcessReceipt can be called again for the same purchase.
- Check game passes with `UserOwnsGamePassAsync` on the server (pcall, cache the result); never from a client flag.
- The client only *prompts* a purchase. A remote saying "I bought it" must never grant anything.

## What does not help

- Hiding or obfuscating remotes, random remote names, "keys" passed from the client — the client code that knows the secret is readable by the exploiter.
- Client-side anti-cheat as the only defence — it can be deleted. Fine as a cheap extra layer, never as the thing that protects currency or progress.

## When reviewing existing code

Grep for `OnServerEvent` and `OnServerInvoke` and list every handler. For each, ask: "If a player fired this a thousand times a second with the worst possible arguments, what would they gain?" Report handlers that trust amounts, skip type checks, or have check-then-yield-then-grant patterns, ordered by how much damage they allow.
