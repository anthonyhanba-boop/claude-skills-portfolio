---
name: dropship-ads-creatives
description: Getting traffic and sales for a dropshipping store — TikTok, Meta (Facebook/Instagram), Google/Pinterest ads, organic TikTok and UGC, influencer seeding, ad creatives and hooks, video scripts, AI-generated images/video/voiceover for ads, ad copy, campaign structure, testing budgets, reading metrics (CTR, CPC, CPM, CPA, ROAS), and kill/scale rules. Use this whenever the user wants ads, ad scripts, hooks, TikToks, UGC, a marketing plan, asks why ads aren't converting, how much to spend, when to kill or scale, or how to get their first sales.
---

# Ads and creatives

In dropshipping the creative *is* the targeting: platforms find buyers based on who engages with the video. Spend most effort on hooks and videos, keep campaign structure simple, and make decisions from numbers with a pre-agreed budget.

## Channel choice

| Channel | Best for | Notes |
|---|---|---|
| TikTok organic | $0 testing, finding angles | Post 1–3 videos/day per product; a viral organic video validates the product |
| TikTok ads | Impulse products, under-35 audiences | Cheap CPMs, creative fatigue is fast |
| Meta ads | Broadest reach, best for scaling, 25+ audiences | Needs pixel + Conversions API set up |
| Google Shopping / Search | Products people already search for | Lower volume, higher intent |
| Pinterest | Home, decor, women-led niches | Slower, longer-lived |
| Influencer seeding / UGC creators | Authentic content to use as ads | Get written usage rights; creators must disclose (#ad) |

Beginners with little money: start organic TikTok to find the winning angle, then put money behind the videos that already performed.

## Creative formula

Every video: **Hook (0–3s) → Problem → Product as solution / demo → Proof → Offer + CTA.** 15–30 seconds, vertical 9:16, captions on (most watch muted), product visible in the first 2 seconds.

Hook patterns to rotate:
- Problem callout: "If your dog pulls on every walk, watch this."
- Pattern interrupt: unexpected visual, a satisfying demo, a before/after.
- Curiosity: "I didn't believe this would work until…"
- Negative: "Stop buying [old solution]."
- Social: "This is why everyone's [doing X] right now."
- Unboxing/reaction from a real person.

When writing a script for the user, give it as a table: time | visual/shot | on-screen text | voiceover. Give 3–5 different hooks for the same body so they can test hooks cheaply.

## AI in creatives

- Use AI for scripts, hook variants, captions, voiceovers (ElevenLabs etc.), background/lifestyle images, and editing (CapCut).
- Use the **real product** in footage — film the sample. AI-generated video that shows a product doing something it can't is false advertising and gets refunds and account bans.
- Platforms now require labelling realistic AI-generated content (TikTok AIGC label, Meta "AI info"). Tell the user to turn it on where it applies.
- Don't use AI clones of real people, celebrities or creators without permission, or copyrighted music/footage from other stores' ads; use the platform's commercial music library.

## Campaign structure (simple, current-era)

**Meta**: one Advantage+ Sales / CBO campaign, broad targeting (country, age 18–65 or a sensible range), conversion event = Purchase. Ad sets hold 3–5 creatives each. Let the algorithm target; test creatives, not interests.

**TikTok**: Smart+ or a manual campaign with broad targeting, optimise for Complete Payment, 3–5 creatives per ad group. Spark Ads (boosting organic posts) usually beat plain ads.

Both need the pixel and server-side events (Conversions API / Events API) installed via the Shopify sales channel app before spending.

## Metrics and decisions

Calculate the break-even CPA first with the dropship-product-research calculator. Then:

| Metric | Healthy rough range | If bad, suspect |
|---|---|---|
| Hook rate (3s views ÷ impressions) | 25–35%+ | First 3 seconds |
| CTR (link) | 1–2%+ (Meta), 0.8%+ (TikTok) | Hook/offer/creative |
| CPC | Low enough that CPC ÷ conversion rate < break-even CPA | Creative or audience |
| ATC rate on site | 5–10% | Product page / price |
| CPA | Below break-even CPA | Everything above |
| ROAS | Above break-even ROAS | Margin or funnel |

Kill/scale rules to agree with the user **before** spending:
- Spent 1x break-even CPA with no add-to-carts → kill that creative.
- Spent 2–3x break-even CPA with no purchases → kill the product (or try one new angle).
- Profitable for 2–3 days → scale budget 20–30% every 2–3 days, or duplicate into a new campaign; keep feeding new creatives (3–5 new per week) since fatigue is the main reason winners die.
- Judge on a few days of data, not hours; platforms' learning phase is noisy.

Remind the user that ad spend is money they can lose; recommend a fixed test budget they can afford to lose completely, and that results are not guaranteed. Don't give financing or investment advice.

## Platform policy traps (cause ad account bans)

- Before/after for weight loss or body image, health/medical claims, "guaranteed results".
- Personal attributes in copy ("Are you overweight?", "Struggling with debt?").
- Brand names/logos of others, fake news-style layouts, fake celebrity endorsements.
- Landing page mismatching the ad, or very long hidden shipping times.
- Cloaking or showing reviewers a different page — never suggest it.
- Too many disputes/negative feedback (Meta's customer feedback score; TikTok Shop's ratings): fix shipping and support first.
