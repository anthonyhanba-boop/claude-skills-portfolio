---
name: game-prompt-upgrader
description: Turns a rough game prompt or idea (often one written by ChatGPT, or a few lines from the user) into a far stronger, fully defined, build-ready game prompt. It sharpens the hook, defines the core loop, systems, numbers, content, world, art direction, UI, onboarding, monetization, tech architecture and MVP scope, then outputs one copy-paste prompt Claude can build the whole game from. Use whenever the user pastes a game prompt or game idea and asks to improve, expand, upgrade, flesh out, detail, polish, "make it 100x better", "make this prompt better" or "make this game more detailed", or says a prompt came from ChatGPT/GPT/another AI and is for a game, even if they don't say "prompt". Not for building the game itself (that is project-overmind / roblox-master-developer, which can take this skill's output as input).
---

# Game Prompt Upgrader

The user brings a game prompt that is usually thin: a theme, a list of features, a lot of words like "fun", "engaging", "unique", "immersive". A builder (Claude or a person) handed that prompt has to invent every real decision, and invented-on-the-fly decisions are why games come out generic. Your job is to make those decisions **up front, deliberately, with numbers**, so the prompt becomes a design a builder can execute without guessing.

"Better" means **more defined, not just longer.** Every sentence you add should remove a guess for the builder. A 3,000-word prompt of adjectives is worse than an 800-word prompt of decisions.

## Defaults for this user

- Platform: **Roblox** unless the prompt says otherwise (the user is a Roblox developer; Luau, server-authoritative, DataStores, mobile-first players). If the prompt names Unity, web, Godot, etc., use that.
- Builder: a solo developer working with Claude, building in one long session from one full prompt. Scope must be shippable by that team; mark what is MVP.
- Keep the user's idea. Upgrade it; don't swap it for a different game. If you think a bigger change would help, offer it separately as an optional twist.

## Workflow

### 1. Read and diagnose (internal, brief)
Pull out what the prompt actually decides: genre, fantasy, platform, core mechanic, audience, features. Then list what is missing or weak. Typical gaps in AI-written game prompts:
- No **defining mechanic**: the theme is described, not the verb the player repeats.
- Feature lists with no **loop** connecting them (why does doing X make me want to do Y?).
- Adjectives with no mechanics behind them ("satisfying combat", "deep progression").
- No numbers: no timings, costs, rates, caps, sizes, player counts.
- No named content: "various enemies", "many pets", "different zones".
- No first-session plan, no art direction, no UI states, no definition of done.
- Generic AI-slop look: neon, holograms, glowing everything, random sci-fi greebles.

If something essential is genuinely unknowable (e.g. the user said "for my existing game" and you don't know which), make a sensible assumption, state it in the assumptions list, and keep going. Don't stop to ask unless the prompt is so empty that any answer would be a coin flip; then ask one multiple-choice question with your recommendation first.

### 2. Find and sharpen the hook
- Name the **defining mechanic** in one sentence as something the player *does* (not a theme).
- Name the 2–3 **closest existing games** (from your own knowledge; search the web only if it's easy and available) and say what is shared and what is genuinely different. If nothing is different, sharpen the mechanic until something is. Don't claim originality you can't back up.
- Write the **one-line pitch** and the **player fantasy** (what the player gets to feel/be).

### 3. Expand into the full design
Fill every section of the template below. Rules while filling it:
- **Decide, don't offer menus.** "Dash: 0.25 s, 18 studs, 1.2 s cooldown" not "a dash ability with a cooldown".
- **Numbers on everything that has a number**: durations, damage, HP, costs, earn rates, multipliers, unlock levels, map sizes in studs, server size, session length targets.
- **Name the content**: zones, enemies, items, upgrades, pets, bosses get names, a one-line role, and key stats. 4–8 of each for MVP is usually right; more in later phases.
- **Connect systems**: for each system, state what feeds it and what it feeds (currency in → upgrade → faster loop → new zone...).
- **Show the economy math once**: expected minutes to first upgrade, to zone 2, to first rebirth/prestige. Sanity-check that early rewards come fast (first win under 60 s, first upgrade under 3 min) and that the curve doesn't wall players.
- **Art direction with intent**: palette (named colours with hex), materials, silhouettes, lighting identity per area, what to avoid. Each area gets its own look and a reason to exist.
- **Game feel**: hit-stop, camera shake, sounds, particle beats tied to specific actions. Anticipation → action → feedback for the key verbs.
- **Ethical monetization**: game passes / dev products that add convenience, cosmetics or speed, no pay-to-win in PvP, no manipulative scarcity. Prices in Robux.
- **Tech architecture** (Roblox): server-authoritative actions, remote list with server validation, DataStore schema with session locking/retries, module layout, performance budgets (part count, instances, mobile FPS target).
- **Scope**: MVP (what ships first and must be fun on its own) vs v1.1 vs later. The MVP must prove the core loop is fun before adding meta-systems.
- **Definition of done**: concrete, testable checks the builder must pass (playtest steps, multiplayer test, data save/load, mobile UI check, no console errors).

### 4. Self-check before outputting
Ask: could a builder start building from this without inventing a single core decision? Would an experienced game designer call it intentional and specific, or AI-padded? Cut any line that a builder could delete without losing information. Check that numbers are internally consistent: recompute the onboarding payouts and the time-to-milestone table from your own formulas (e.g. if a probe pays 50 × mult × proximity, the tutorial pop-up must show that number), and check costs vs earn rates and timers vs session length. Builders copy these numbers literally, so a mismatch becomes a bug. In "closest games", only name games you are confident exist; if unsure, describe the genre ("Roblox storm-sim games") instead of inventing a title.

### 5. Output
Reply with, in this order:
1. **The upgraded prompt** in one fenced ```markdown block so it can be copied in one go. It is written *to the builder* in second person ("Build...", "The player..."), starts with a one-paragraph brief, then follows the template. It ends with the quality bar and definition of done.
2. **What I changed**: 5–8 bullets naming the biggest upgrades (e.g. "Defined the core loop: mine → sell → upgrade drill → deeper layer, with timings").
3. **Assumptions** I made (platform, audience, etc.), short.
4. **Optional bolder twists**: 2–3 one-line ideas that would push the concept further but change it more than the user asked. Not merged into the prompt.

If the user is working in a project folder or asks to save it, also write the prompt to a `.md` file there (e.g. `GAME_PROMPT.md`). Length guide: a full game prompt usually lands around 2,000–5,000 words; stat tables are worth their space, filler prose is not. If the user asks for a short version, keep the same decisions but compress (pitch, loop, systems with numbers, MVP, done-checks).

## Template for the upgraded prompt

Use these headings. Drop a section only if it truly doesn't apply (e.g. no monetization for a jam game), and say so in one line.

```
# <Game title> — Build Prompt

## Brief
One paragraph: what the game is, platform, who it's for, the defining mechanic, the session it should create, and what "done" means for this build.

## Pitch, fantasy and hook
- Pitch (one line)
- Player fantasy
- Defining mechanic (a verb the player repeats)
- Closest games and what's different

## Core loop
- Moment-to-moment (5–30 s): ...
- Session loop (5–15 min): ...
- Long-term loop (days): ...
- Why each loop feeds the next

## Controls and game feel
Inputs for PC / mobile / console; each key action with timings and its feedback (sound, VFX, camera, UI).

## Systems (with numbers)
For each: purpose, rules, numbers, what feeds it, what it feeds.

## Progression and economy
Currencies (earn/spend), upgrade curves (formula + example values), unlock order, prestige/rebirth if any, the time-to-milestone table.

## Content (named)
Zones / levels, enemies or obstacles, items / tools / pets, bosses / events — names, roles, key stats.

## World and map
Layout, hub/lobby, zones with landmarks and routes, sizes in studs, spawn and flow, what each area is for.

## Art direction
Palette (hex), materials, silhouette rules, lighting identity per area, character/prop style, explicit avoid-list.

## UI / HUD
Screens (HUD, shop, inventory, settings, etc.), what each shows, states (hover / selected / loading / success / error / disabled), mobile layout.

## Audio and VFX
Music per area/state, key SFX list, VFX per key action; readability in multiplayer.

## First session (onboarding)
Second-by-second for the first 60 s, then minutes 1–5 and 5–15; the first "wow" moment and when it hits.

## Multiplayer and social
Server size, how players affect each other, co-op/PvP rules, friends, leaderboards, trading (if any) with safety rules.

## Monetization (ethical)
Game passes and dev products with Robux prices and exactly what they grant; what is never sold.

## Retention
Daily/weekly hooks, events, reasons to come back tomorrow that respect the player.

## Technical architecture
Server/client split, remotes and their server-side validation, DataStore schema and save strategy, module layout, anti-exploit rules, performance budgets.

## Scope
MVP (must be fun alone) / v1.1 / later.

## Quality bar
What polished means for this game; things that must not look AI-made or placeholder.

## Definition of done
Numbered, testable checks the builder runs before calling it finished.
```

## Example of the level of specificity wanted

Weak (typical input): "Players collect pets that help them mine faster. There are many zones and pets have different rarities. Add a rebirth system for replayability."

Upgraded (excerpt): "Pets orbit the player and auto-strike the nearest ore every 1.5 s for (pet power × zone multiplier) damage. Rarities: Common 60 %, Rare 28 %, Epic 10 %, Legendary 1.9 %, Mythic 0.1 %; power 1 / 2.5 / 6 / 15 / 40. Eggs cost 150 / 1,200 / 9,000 Gems in zones 1–3. A new player hatches their first egg within 45 s (tutorial grants 150 Gems) and reaches zone 2 (gate cost 2,500) in about 6 minutes. Rebirth unlocks at 1 M lifetime Gems, resets Gems and zones, keeps pets, and grants +25 % Gem gain per rebirth (additive, cap 20)."

Notice: every claim has a rule and a number, and the first-session timing is stated.
