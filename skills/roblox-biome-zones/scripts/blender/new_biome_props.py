# new_biome_props.py - starter prop pack for a new biome zone (studded voxel, original designs), headless Blender.
#   blender -b --factory-startup --python new_biome_props.py -- <out_dir> <atlas.png> [PackName]
# Copy this file per biome (e.g. mesa_props.py), change PALETTE and the prop functions, keep the SPECS names stable
# (the Studio scatter scripts refer to them). Every zone so far shipped roughly this set:
#   3 tree sizes (+ a variant), 2 bush sizes, 2 rocks, ground cover (grass / flowers / patches), 1-3 landmarks
#   for the plateaus, and optionally noise mountains or tall spires for far scenery.
# Output: <PackName>.glb (one mesh per prop), <packname>_stats.json, <packname>_preview.png (LOOK at it).
import sys, os, math
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import voxel_kit as vk
from voxel_kit import G, H, shade, trunk

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, ATLAS = argv[0], argv[1]
PACK = argv[2] if len(argv) > 2 else "Biome_Props"
vk.setup(ATLAS)

# ---------------- palette: bright, saturated, 4 tones per material (under / main / lit / top) ----------------
LEAF = [H("3e9a32"), H("4cb23a"), H("62c946"), H("86dc5a")]
LEAF2 = [H("6cbf3e"), H("82d04c"), H("9ce05e"), H("b6ec74")]      # lighter variant tree
BARK = (H("8a5a32"), H("6a4224"))
STONE = [H("6c7179"), H("8d939c"), H("aab0b8"), H("c2c7ce")]
GRASS = [H("4cb23a"), H("62c946"), H("86dc5a")]
FLOWERS = [H("ff5a5a"), H("ffd84a"), H("ffffff"), H("8a7bff")]
ACCENT = H("ffd36e")                                                # glow / gold accent for landmarks


def tree(seed, s=1.0, leaf=LEAF):
    """Round-canopy tree: trunk + 2-3 overlapping rough blobs, darker underneath."""
    g = G(1, seed)
    h = int(5 * s) + 2
    trunk(g, h, pal=BARK)
    r = 3.4 * s
    g.blob(1, 1, h + r * .55, r, r, r * .8, shade(leaf), .25)
    for _ in range(2):
        a = g.r.uniform(0, math.tau)
        g.blob(1 + math.cos(a) * r * .6, 1 + math.sin(a) * r * .6, h + r * .35, r * .7, r * .7, r * .6, shade(leaf), .3)
    return g


def bush(seed, s=1.0, leaf=LEAF):
    g = G(1, seed)
    g.blob(0, 0, 1.3 * s, 2.4 * s, 2.0 * s, 1.6 * s, shade(leaf), .3)
    return g


def rock(seed, s=1.0):
    g = G(1, seed)
    g.blob(0, 0, 1.0 * s, 2.6 * s, 2.1 * s, 1.7 * s, shade(STONE), .3)
    g.blob(2.0 * s, 1, .8 * s, 1.4 * s, 1.3 * s, 1.1 * s, shade(STONE), .3)
    return g


def grass(seed):
    """Tuft: a few 1x1 blades of 1-3 voxels."""
    g = G(1, seed)
    for _ in range(9):
        x, y = g.r.randint(-2, 2), g.r.randint(-2, 2)
        for z in range(g.r.randint(1, 3)):
            g.put(x, y, z, GRASS[min(2, z)])
    return g


def flowers(seed):
    g = G(1, seed)
    for _ in range(7):
        x, y = g.r.randint(-3, 3), g.r.randint(-3, 3)
        h = g.r.randint(1, 2)
        for z in range(h):
            g.put(x, y, z, GRASS[0])
        g.put(x, y, h, g.r.choice(FLOWERS), 0.02)
    return g


def ruin():
    """Landmark for a plateau: two stone pillars and a broken lintel with moss. Never place one across the canyon."""
    g = G(1, 77)
    for px in (0, 8):
        for z in range(10 - (3 if px else 0)):
            for x in range(px, px + 3):
                for y in range(3):
                    if g.r.random() > .06:
                        g.put(x, y, z, g.r.choice(STONE[:3]))
    for x in range(0, 8):
        for y in range(3):
            g.put(x, y, 10, STONE[1])
            if g.r.random() < .5:
                g.put(x, y, 11, LEAF[2], 0.03)
    g.put(1, 1, 11, ACCENT, 0.0)
    return g


SPECS = {
    "Tree": tree(11, 1.1), "Tree_Big": tree(12, 1.6), "Tree_Small": tree(13, .8), "Tree_B": tree(14, 1.2, LEAF2),
    "Bush": bush(21, 1.0), "Bush_Big": bush(22, 1.5),
    "Rock": rock(31, 1.0), "Rock_Big": rock(32, 1.7),
    "Grass": grass(41), "Flowers": flowers(42),
    "Ruin": ruin(),
    # far scenery: only if the biome's references call for mountains (the user prefers landscaped terraces)
    # "Mountain_1": vk.heightmap_mountain(51, n=40, peak=40, cap=LEAF[3]),
}
vk.finish(SPECS, OUT, PACK)
