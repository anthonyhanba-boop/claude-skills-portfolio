# Research sources (read 2026-11-12)

Honest record of what was actually inspected. Fetches returned text only; no images were viewed.

| Source | Status | Used for |
|---|---|---|
| Roblox Creator Docs - Environmental art: construct your world (+ greybox, asset library, optimize subpages, Modular environments tutorial) | Read in full | Pipeline, greybox metrics, kit snapping/pivots, terrain order, lighting/effects settings, collision and render optimisation |
| Roblox Creator Docs - Develop polished assets | Read | Tileables, trim sheets, texture limits, prop pivots |
| Roblox newsroom 2026-07 fidelity creator interviews (Twin Atlas, Fluorlite, Maximillian, Ecos) | Read | Creator principles; Sonaria terrain-cell numbers |
| github benigeci/roblox-world-builder SKILL.md | Read in full | Macro/meso/micro scale system, three viewing distances, region identity, client-side region lighting, micro-prop collision defaults. It contains no terrain API code; its jump/scale numbers are unsourced heuristics |
| f34r.dev | Text only | "Looks expensive. Runs cheap." performance-first standard |
| vantrex.work | Text only | 4-stage pipeline (refs → greybox flow/sightlines → Blender assets + Future lighting → collision cleanup/organisation) |
| bydemir06.com | Text only | Genre map types; horror shaped by light/sound/sightlines; lobbies with portals and return points |
| kalisadiah.com | Text only | Props/UGC portfolio - little environment-level content |
| codartt.com building-map gallery | Text only | Genre/theme inventory only; no quality signal |
| Fisch (roblox.com page + fischipedia Locations, Mariana's Veil, Moosewood) | Read | Hub-centred island map, deep layered caves gated by upgrades, per-spot fish tables, hidden areas |
| Deepwoken (roblox.com page) | Description only | Fandom wiki HTTP 402, wiki.gg 401, deepwoken.co location list empty - **no verified world-structure data** |
| Creatures of Sonaria (roblox.com page) | Description only | Fandom HTTP 402, wiki.gg 404; world data limited to the newsroom interview |

Local corroboration: make-map `research/00-measured.md` (tested Studio facts) and Top G Vault official docs
mirror (ModelStreamingMode, ModelLevelOfDetail, SLIM, instance streaming).

To refresh: re-run fetches, try other Deepwoken/Sonaria sources (DevForum posts, dev blogs), and ask the user
for screenshots of games to analyse visually.
