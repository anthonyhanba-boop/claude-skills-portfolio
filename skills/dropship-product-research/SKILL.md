---
name: dropship-product-research
description: Finding and validating products for a dropshipping store — winning-product criteria, where to find trends (TikTok, Amazon movers, AliExpress, Google Trends), competition and saturation checks, supplier vetting (AliExpress, CJ, Zendrop, Spocket, US/EU warehouses), unit economics and break-even ROAS, and a go/no-go scorecard. Includes a PowerShell profit calculator. Use this whenever the user asks what to sell, wants product ideas or a niche, asks if a product is a "winner", compares suppliers, asks about margins, pricing, break-even, or wants AI to help pick products — even if they just say "find me something to dropship".
---

# Product research

Most dropshipping stores fail on the product, not the store. The job here is to kill bad ideas fast and cheaply, and only move a product forward when the numbers and the demand both hold up. Be honest with the user: most products tested will not work, and that is normal. Never promise income.

## What a good dropshipping product looks like

Score each candidate 0–2 on each line; 14+ out of 20 is worth testing.

| Criterion | 2 = strong |
|---|---|
| Problem or desire | Solves a clear pain, or is an instant "I want that" (pets, kids, home, beauty, fitness, car, hobbies) |
| Wow / demo-ability | Shows its value in 3 seconds of video, no explaining needed |
| Not in local stores | Can't grab it at Walmart/Target/Tesco today |
| Price point | Sells for $25–$80 (impulse range, room for margin) |
| Markup | Retail ≥ 3x landed cost (product + shipping) |
| Light, small, unbreakable | Cheap to ship, few damage claims |
| No sizing / low returns | Not clothing/shoes with fit issues, unless that's the niche |
| Not regulated or IP-risky | No brand knockoffs, no medical claims, no batteries/liquids/weapons/supplements unless the user knows the rules |
| Upsell / AOV potential | Natural bundles, multipacks, accessories |
| Evidence of demand | Recent ads/videos with real engagement, rising search interest |

Hard **no**: counterfeits or anything using a brand's name/logo, products making health or medical claims, items banned by Meta/TikTok/Google ad policies, kids' products without safety certs (CPSIA/CE), and anything the supplier can't ship in under ~12 days to the target country.

## Where to look

Have the user (or use the browser tools if they want you to) check:

- **TikTok**: search `#tiktokmademebuyit`, `#amazonfinds`, niche hashtags; TikTok Creative Center → Top Ads and Trending products. Look for videos <60 days old with high comments ("where do I get this?").
- **Meta Ad Library** (facebook.com/ads/library): search a product keyword; ads running 2+ weeks with multiple variations = someone is profitable.
- **Amazon**: Movers & Shakers, Best Sellers by category, and reviews (1–3 star reviews tell you what to improve and what objections to answer on the product page).
- **AliExpress / CJ Dropshipping**: order counts and recent reviews; CJ's product list shows trending items with US warehouse stock.
- **Google Trends**: 12-month and 5-year view. Rising or stable = good; a spike then crash = fad you're late to; strong seasonality = time it.
- **Paid spy tools** (Minea, Sell The Trend, PiPiADS, Kalodata for TikTok Shop) — mention as options, never required.

When using AI to brainstorm, generate ideas by *niche + problem* ("dog owners whose dog pulls on the leash") rather than "trending products" — it produces less saturated angles.

## Saturation check

A product being sold by others is fine (it proves demand). It's saturated when:
- Dozens of near-identical stores run the same video creatives, and
- Retail price has been driven down near cost, and
- It's been viral for 6+ months.

The escape routes are a **new angle** (different audience or problem), a **better offer** (bundle, gift, warranty), or **better creative**, not a different product every time.

## Supplier vetting

| Option | Ship time to US/EU | Notes |
|---|---|---|
| AliExpress (standard) | 10–25 days | Easy to start; slow; inconsistent packaging |
| AliExpress Choice / local warehouse | 5–10 days | Check the "ships from" country |
| CJ Dropshipping | 6–12 days, 3–7 from US warehouse | Sourcing requests, custom packaging, good for scaling |
| Zendrop / AutoDS / DSers | Varies | Automation layers around the above |
| Spocket / Syncee | 2–7 days (US/EU suppliers) | Higher cost, faster, better for premium brands |
| Private agent | Negotiated | Once doing 30+ orders/day: better price, branding, QC |

Before launching, always: order a sample to the user's own address (check quality, packaging, real ship time), check supplier rating ≥ 95% and recent reviews with photos, confirm they don't insert their own invoices/marketing, and line up a backup supplier.

## Unit economics

Work these out before any ad money is spent. Use the calculator:

```powershell
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\dropship-product-research\scripts\profit-calc.ps1" -Price 39.99 -ProductCost 8.50 -ShippingCost 4.20
```

Optional flags: `-PaymentFeePct 2.9 -PaymentFeeFixed 0.30 -RefundRatePct 5 -AppCostPerOrder 0.50 -TargetCPA 0`. It prints the gross margin per order, break-even CPA (the most you can pay in ads per sale and not lose money), and break-even ROAS.

Rules of thumb to share:
- Break-even ROAS = price ÷ (profit per order before ads). Under ~2.0 is comfortable; above ~3.0 means the margin is too thin for paid ads — raise the price, bundle, or drop the product.
- Raise AOV before cutting price: "buy 2, get 15% off", quantity breaks, add-on at checkout.
- Charm pricing ($29.99, $39.95) and a crossed-out compare-at price are standard, but the compare-at price must be a real former/reference price — fake ones break consumer law in the EU/UK and FTC guidance in the US.

## Testing plan to hand the user

1. Shortlist 5–10 products with the scorecard.
2. Run numbers; drop anything with break-even ROAS > 3.
3. Order samples of the top 2–3.
4. Build one product page per product (see dropship-store-building) and 3–5 creatives each (see dropship-ads-creatives).
5. Test each for a fixed budget (commonly 2–3x the break-even CPA, or about $50–$150), then kill or scale on data, not feelings.

Remind the user that ad spend is real money at risk; suggest a test budget they can afford to lose entirely. Don't tell them how to invest or finance it.
