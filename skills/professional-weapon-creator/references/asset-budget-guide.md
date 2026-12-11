# Asset budget guide
Set budgets from the target device and scene complexity; do not apply one universal polygon number.
- Establish target camera distance and screen-space size.
- Prefer silhouette-critical geometry; use textures/materials for small surface detail.
- Reuse materials and texture atlases where appropriate.
- Use collision proxies simpler than render meshes.
- Consider LODs for large or repeated assets.
- Test actual import size, memory, draw calls and frame time in Roblox Studio.
- Record measured results; never invent performance numbers.
