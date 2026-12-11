# The zones so far, and recipes for new ones

## Contents
1. Course layout (coordinates every zone shares)
2. Zone table (what exists, lengths, colours)
3. Length rule and the next zone
4. Recipe cards for the built biomes
5. Ideas for new biomes
6. Previews

## 1. Course layout

One straight canyon running +Z from the lobby. Every zone uses the same cross-section, so zones join seamlessly.

| Thing | Value |
|---|---|
| Start line / canyon start | z 50 / z 62 |
| Canyon floor (the throw path) | x -60..60, top y -24 |
| Wall tier 1 (ledge) | top y 16, x ~60..130 each side |
| Wall tier 2 | top y 28, x ~88..130 each side |
| Plateau tops (Shelves.Top) | x 130..280 each side, top y 28 |
| Terraces (TerraceKit) | x 94..278 each side, stepping up from y 28 in 3-stud steps |
| Invisible bounds | x +-130..132, up to y 120 |
| Zone model | `workspace.Areas.<ZoneName>` with Ground, Walls, Bounds, Shelves, Terraces, Nature, Landmarks, Sparkles |

The throw path is everything over x -60..60. Nothing may span it (no bridges, arches or rifts across the canyon).

## 2. Zone table

| # | Zone | z range | Length | Theme | HUD colours c1 / c2 | Built with |
|---|---|---|---|---|---|---|
| 1 | Meadow (plains, at the start line) | 62-480 | ~420 | lobby grass | (120,230,70) / (40,170,60) | map_props.py |
| 2 | Desert | 480-1000 | 520 | desert | (255,214,90) / (240,150,40) | desert_props |
| 3 | Jungle | 1000-1660 | 660 | jungle | (80,220,90) / (20,130,70) | jungle_props |
| 4 | Cherry Grove | 1660-2480 | 820 | cherry | (255,160,210) / (230,80,160) | cherry_props |
| 5 | Snowy Taiga | 2480-3480 | 1000 | taiga | (200,240,255) / (90,170,240) | taiga_props.py, snow_tex.py |
| 6 | Deep Dark | 3480-4660 | 1180 | deep | (70,220,240) / (20,70,110) | deep_props, deep_mountains, deep_structures |
| 7 | Nether Wastes | 4660-6020 | 1360 | nether | (255,120,60) / (170,30,30) | nether_assets, nether_tex |
| 8 | Warped Forest | 6020-7560 | 1540 | warped | (60,240,210) / (30,110,120) | warped_assets, warped_tex |
| 9 | The End | 7560-9280 | 1720 | theend | (230,200,255) / (120,60,190) | end_assets, end_tex |
| 10 | The Sift | 9280-11180 | 1900 | sift | (255,150,160) / (60,190,170) | sift_assets.py, sift_tex.py |

`ReplicatedStorage.ThrowEvents.ThrowZones` holds this list (name in CAPS, z0, z1, c1, c2) plus `START_Z = 50`,
`MAX_Z = 11150` (end of the course minus 30), `luckAt` (999e9 ^ share of the course) and the Strength curve.

## 3. Length rule and the next zone

User rule: **every next biome is longer than the last, so it gets harder and harder.** Lengths went 420, 520, 660,
820, 1000, then +180 each time (1180 ... 1900). Keep adding about +180, rounded to 20:

| Next zones | z range | Length |
|---|---|---|
| 11 | 11180-13260 | 2080 (~2100) |
| 12 | 13260-15520 | 2260 |
| 13 | 15520-17960 | 2440 |

A new zone moves the end of the course. Before changing `MAX_Z`, `ZoneStrength` or the luck cap, ask the user: either
the new zone extends the curves (luck and Strength keep growing into it) or the old end stays the cap. Then re-run the
balance sim (`Map/balance/sim.py`) and report the new pacing.

## 4. Recipe cards (what each built biome has)

Every zone: the canyon shell, layered floor, ground cover on the floor and ledges, 3 tree sizes, 2 bush sizes, rocks,
1-3 landmark types on the plateaus, a few glowing props, a particle mood and its own lighting look.

| Biome | Floor / cliffs | Props | Landmarks / far scenery | Mood |
|---|---|---|---|---|
| Meadow | bright checker grass; brown dirt cliffs, grass lip | oaks, birch, pine, bushes, tulips, sunflowers, mushrooms, rocks, tufts | fences, lanterns, well | sunny noon |
| Desert | checker sand; sandstone cliffs, sand lip | cactus (3), palms (2), dead bush, sand rocks, tufts, gold trees | 3 mesas, a temple | hot, bright |
| Jungle | green checker; orange clay cliffs | jungle trees (3), ferns, bushes, lily pads | a giant tree | humid green haze |
| Cherry Grove | grass; dirt cliffs | cherry trees (3), petals, pink bushes | 2 snow peaks, a cottage | soft pink |
| Snowy Taiga | snow checker; light frost-dirt cliffs, snow lip | snowy spruces (3), ice spikes (2), snow rocks/bushes/patches | a cabin | cold blue, frozen river (no water) |
| Deep Dark | dark teal sculk floor, glowing studs; deepslate | pillars, soul lanterns, sculk sensors/shriekers, stalactites, candles | noise mountains, fortress, ruin halls, watchtowers, altar + portal | night, cyan glow |
| Nether Wastes | netherrack reds, magma, soul sand patches | glowstone, magma/soul patches, fire, quartz, fungi | noise mountains, fortress bridges/towers, bastion, portals | red haze, embers |
| Warped Forest | teal nylium with crimson patches | warped trees (4), roots, wart clumps, shroomlights, vines | 9 far mountains only, ruined portals, TERRACES + groves | teal/purple, spores |
| The End | pale end stone, darker patches | chorus plants (4), end rocks | obsidian pillars + crystals, end towers, floating islands, exit portal, TERRACES | violet void |
| The Sift | coral pink, teal moss patches; coral rock cliffs | frosted teal trees (4), pink grass, flowers, teal bushes, coral rocks | coral spires (3), coral arches on terraces | teal sky, pink haze, sparkles |

From Warped Forest on, the plateaus are **landscaped with TerraceKit + groves**, not walled in with mountains. That is
the current standard; only add mountains when the biome's references call for them.

## 5. Ideas for new biomes

Original designs only; follow the user's references when they give some.

| Idea | Floor / cliffs | Signature props | Landmarks | Mood |
|---|---|---|---|---|
| Badlands Mesa | terracotta checker; banded-colour cliffs as a *blend*, not stripes | dead bushes, cacti, orange rocks | layered buttes on terraces, an old mine frame | dusty orange |
| Mushroom Isles | lilac mycelium; grey-pink cliffs | giant red/brown mushrooms (3), small shrooms, spores | huge mushroom on a terrace | soft violet |
| Crystal Caverns | dark slate with glowing crystal specks | crystal clusters (3), geode rocks, glow moss | crystal spires on terraces (Neon cores) | dark, coloured glow |
| Volcanic Ridge | black basalt, ember specks | basalt columns, ash bushes, magma rocks | smoking cones far out on the plateaus | red sunset, embers |
| Sky Gardens | white-blue cloud checker | puff trees, cloud bushes, floating flowers | floating islands high above the plateaus | bright pastel sky |
| Lush Swamp | dark green with moss patches | mangroves (3), lily pads, reeds, mud rocks | a stilt hut | foggy green |
| Autumn Woods | orange-red leaf floor | autumn trees (3 colours), pumpkins, fallen logs | a windmill | golden hour |
| Coral Reef (dry) | sand with coral patches | coral fans, kelp-like stalks, shells | coral arches on the plateaus | aqua haze, bubbles |

## 6. Previews

`assets/previews/` has the prop sheets of six built packs (desert, jungle, cherry, taiga, sift, deep mountains). Look
at them for scale and density before designing a new pack: trees 9-17 studs tall, bushes 4-6, rocks 5-10, landmarks
11-40, mountains 40-90.
