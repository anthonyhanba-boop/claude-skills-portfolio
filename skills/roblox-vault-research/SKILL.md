---
name: roblox-vault-research
description: Look things up in the Top G Vault (my local Roblox knowledge base, ~4,000 notes plus an offline mirror of the official Roblox docs) before writing, reviewing or debugging Roblox code or answering a Roblox question. Use it automatically on any Roblox task (Luau, Studio, remotes, DataStores, UI, physics, animation, VFX, monetization, publishing, performance, anti-exploit, Blender assets for Roblox, game design), and whenever the user says "check the vault", "look it up" or asks for an exact API member, limit or rule.
---
# Roblox Vault Research (Top G Vault)

Adapted on 2026-11-10 from Goldenyan0/roblox-claude-skills (MIT) to the layout of the Top G Vault. Research is read-only: never write notes into this vault (project notes go in my notes vault).

## Where things are

- `VAULT` = `~\Downloads\tgv-staging\top-g-vault-main`
- `00 START HERE - Top G Vault.md`: the home map of sections.
- Topic sections `02`–`15` (Game Design and Economy, Scripting and Systems, Networking Data and Servers, Performance and Optimization, Characters and Animation, AI and Combat, Vehicles, Maps and Worlds, 3D Art and Materials, VFX Lighting and Weather, UI Audio and Camera, Growth and Monetization, Testing and QA, AI Tools and Workflow). These have no hub notes: list the folder, the titles are descriptive.
- `16 Fast Game Kit/Fast Game Kit - Hub.md`: genre recipes and starter code.
- `30 Official Roblox Docs/` (+ `Official Roblox Docs - Hub.md`, `API Reference/`): the offline docs mirror. This is the authority for API members, limits and engine behaviour.
- `40 Community Resources/`: community knowledge. Some notes are flagged unverified.
- Skip `20 FBX Asset Library/` (10,000 asset files, not prose) and `99 Vault Admin/` when searching for answers.

## Procedure (aim for under a minute before starting the real work)

1. **Grep for exact API names first** (`ProcessReceipt`, `UpdateAsync`, `UnreliableRemoteEvent`, `ScreenInsets`): they are far more reliable search terms than prose. Search `30 Official Roblox Docs` and the matching topic section.
2. **Then search titles** in the relevant topic folder with words from the task.
3. **Read headings first**, then only the sections that answer the question. Look for "Common mistakes" / "Checklist" sections where notes have them.
4. **Rank sources** when they disagree:
   1. `30 Official Roblox Docs` wins for how the engine and platform work.
   2. Topic notes with tested code or measured numbers next.
   3. Rules of thumb: pass them on as advice, not facts.
   4. Anything flagged unverified (common in `40 Community Resources`) stays unverified; never upgrade it to fact.
   Prices, payouts, policies and beta features can be stale: say so.
5. **Answer, then cite.** Give the concrete numbers from the notes. Adapt the vault's code rather than writing from memory, keeping its comments about why.

## Hard rules

- Never present your own memory as what the vault says. If the vault doesn't cover it, say so and label what you add as general knowledge.
- Never invent API members, limits, prices or policies. If neither the vault nor the docs mirror confirms it, call it unverified.
- Quote at most a few lines; summarise the rest.

## End every research answer with

```
Notes used:
- <vault path>
Labels: <which facts came from the docs mirror / vault notes / rule of thumb / unverified>
```
