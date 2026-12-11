---
name: roblox-monetization
description: Designing and implementing Robux monetization in a Roblox game — game passes, developer products, shops, premium benefits, paid random items, and pricing/placement choices that earn without driving players away. Use this whenever the user wants to add anything players pay Robux for, build a shop or store UI, sell currency, boosts, pets, crates or VIP, asks how to make money from their game, or reports purchases not being granted.
---

# Monetization

Two halves: the code has to grant purchases reliably (a paid-for item that never arrives means refunds and bad reviews), and the design has to make buying feel worthwhile rather than forced. For the security side of purchase handlers, also read the roblox-remote-security skill; for saving what was bought, roblox-datastore.

## Pick the right product type

| Type | Bought | Use for |
|---|---|---|
| Game pass | Once, permanent | VIP, 2x coins forever, extra slots, permanent abilities |
| Developer product | Any number of times | Currency packs, temporary boosts, crates, revives, skips |
| Subscription | Recurring real-money | Ongoing VIP tiers in established games |
| Premium benefits | Player has Roblox Premium | Small perks; the game also earns Premium payouts from playtime |

A consumable sold as a game pass can only ever be bought once — a common mistake.

## Implementation

Passes and products are created by the user on the Creator Dashboard; you need their ids. Ask for them, keep them in one Config module, and never invent ids.

**Prompting** happens on the client (or server) with `MarketplaceService:PromptGamePassPurchase` / `PromptProductPurchase`. Prompting grants nothing.

**Developer products** are granted only in `MarketplaceService.ProcessReceipt`, set once on the server:

```lua
MarketplaceService.ProcessReceipt = function(receipt)
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	if not player then
		return Enum.ProductPurchaseDecision.NotProcessedYet -- retried when they rejoin
	end
	local handler = productHandlers[receipt.ProductId]
	if not handler then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local data = DataService.get(player)
	if not data then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	if data.purchaseIds[receipt.PurchaseId] then
		return Enum.ProductPurchaseDecision.PurchaseGranted -- already handled
	end
	local ok = pcall(handler, player, data)
	if not ok then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	data.purchaseIds[receipt.PurchaseId] = true
	if not DataService.save(player) then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	return Enum.ProductPurchaseDecision.PurchaseGranted
end
```

The order matters: grant, record the PurchaseId, save, and only then report granted. Returning `PurchaseGranted` before a successful save means a crash loses a paid item for good. Cap the stored purchase-id list (keep the most recent few hundred).

**Game passes**: check `UserOwnsGamePassAsync` on the server in a pcall when the player joins and cache the result. Listen to `PromptGamePassPurchaseFinished` on the server to apply the benefit immediately when bought mid-session, so players don't have to rejoin. Apply pass effects on the server (multipliers, access); the client only shows them.

**Prices**: read them with `MarketplaceService:GetProductInfo` (pcall, cache) and display the returned `PriceInRobux` instead of hardcoding, so the shop never shows a stale price after the user changes it.

**Testing**: purchases in Studio are simulated and free; say so, and test the full grant path plus the "player leaves mid-purchase" path.

## Rules that get games moderated

- Paid random items (crates, eggs, spins bought with Robux, or with currency that Robux buys): show the odds before purchase, and check `PolicyService:GetPolicyInfoForPlayerAsync(player).ArePaidRandomItemsRestricted` — where true, hide or disable those purchases for that player.
- Don't sell anything through off-platform payment, and don't trade Robux between players outside official systems.
- Describe products honestly; no fake discounts or countdown timers that reset.
- Don't lock paid content behind requirements that aren't stated before purchase.

## Design that sells without annoying

- **Sell at the moment of need.** Offer the revive on death, the inventory expansion when the bag is full, the 2x boost on the reward screen. A contextual offer converts far better than a shop button alone.
- **Never prompt on join** or in the first minutes. Players who haven't had fun yet leave; let them reach the first satisfying moment first.
- **Free players must be able to progress.** Purchases speed things up, add convenience or cosmetics. Hard paywalls and pay-to-win PvP advantages shrink the playerbase that paying players want to show off to.
- **Good first purchases**: a cheap, obviously valuable starter pack or permanent 2x pass. A low first price gets players over the first-purchase hump.
- **Price ladder**: three to five currency tiers with better value per Robux as they rise; mark one "Best value". Keep passes few and clearly distinct rather than a dozen overlapping ones.
- **Show what they get**: preview the pet, list the exact amounts, show the multiplier applied. After purchase, celebrate it visibly (animation, sound, the number ticking up).
- **Shop UI**: reachable from the HUD in one tap, readable on a phone, owned passes marked "Owned" rather than still showing a buy button. See the roblox-ui skill.
- **Premium**: a small perk (daily bonus, chat tag) for `player.MembershipType == Enum.MembershipType.Premium` encourages Premium players to stay, which increases payouts.

When the user asks "how should I monetize this", ask what the core loop is and what players run short of (time, space, currency, luck, lives) — that shortage is what to sell.
