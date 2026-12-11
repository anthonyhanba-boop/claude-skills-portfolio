# Analysing references and staying original

The user supplies images (Claude can't generate them) or names games/sites. A reference is a source of
*principles*, never a template. Shared images show look and texture the user likes, not exact colours.

## Read a reference in this order
1. **Purpose:** what is this place for, and what does the player do here?
2. **Silhouette and big shapes:** squint (or blur) - what are the 3-5 masses? What makes the skyline?
3. **Value structure:** where are the darkest and lightest areas; where is the focal point; how does the eye
   travel?
4. **Palette:** dominant neutral, secondary, accent; saturation level; warm/cool split between light and shadow.
5. **Materials:** which 3-5 materials carry it; roughness contrast; how much texture noise vs flat color.
6. **Shape grammar:** rounded vs angular, straight vs leaning, chunky vs thin; repeated motifs.
7. **Density rhythm:** where detail clusters, where it rests.
8. **Lighting:** time of day, sun direction, sources, atmosphere depth, fog color.
9. **Scale cues:** doors, railings, steps, people - what makes size readable?
10. **Storytelling:** what history or inhabitants do the details imply?
11. **Roblox feasibility:** what is terrain, what is mesh, what is parts; what would it cost on a phone?

Write the findings as transferable principles ("cool shadows with warm lit windows; three-tier skyline; moss
only on north faces") and put them in the art brief.

## Originality protocol
- Take principles from at least 3 different references so no single source dominates.
- Change the world's premise, culture/technology logic, landmark types and layout - never reproduce a game's
  named locations, landmark silhouettes, map layout, characters, logos or textures.
- Transform real-world inspiration (a region's architecture, a geological feature) through the game's own
  fiction instead of copying a real building.
- Before calling the design original: name the closest existing Roblox games, say what is shared (usually
  genre conventions) and what is genuinely different.

## Compare-and-fix loop
Place the reference and the capture side by side (same framing where possible). Compare in the order above,
big shapes first. List gaps by impact, fix the top 3, recapture, repeat. Stop when the remaining gaps are
deliberate differences, not quality shortfalls.

## Learned from professional Roblox environment work (see sources.md)
- Fidelity is the sum of small details nobody notices individually (Maximillian, Frontlines).
- Research-driven believability: real geology/plant knowledge (Ecos: La Brea).
- Compose and dress in Studio even when assets come from Blender; emissive maps for fire/lava; custom terrain
  material variants (Fluorlite).
- Keep built-in Color/Material workflows so PBR can be layered later; hull collision for big creatures;
  carve terrain and stream instances to fit mobile memory (Twin Atlas, Creatures of Sonaria).
- Portfolio builders sell the same standards: player flow and sightlines checked in greybox, clean precise
  collision with no invisible walls, organised hierarchy, StreamingEnabled-safe builds, and a 60 FPS mid-phone
  target ("looks expensive, runs cheap").
