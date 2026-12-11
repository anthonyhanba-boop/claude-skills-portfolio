# Studded voxel The Sift assets (original designs), headless Blender.
#   blender -b --factory-startup --python sift_assets.py -- <out_dir> <atlas.png>
# Every voxel face is its own quad: top faces map to the stud cell of the atlas, all other faces to the
# bevelled plain cell, so each block reads as a brick with one square stud per voxel on top.
# Colour = vertex colour (sRGB as-is) x atlas (flat = 0.82, so colours are pre-boosted by 1/0.82).
import bpy, sys, os, math, random, json
import mathutils

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, ATLAS = argv[0], argv[1]
os.makedirs(OUT, exist_ok=True)
BOOST = 1 / 0.82


class G:
    def __init__(s, unit, seed=1):
        s.v, s.u, s.r = {}, unit, random.Random(seed)

    def put(s, x, y, z, c, j=0.05):
        k = 1 + s.r.uniform(-j, j)
        s.v[(x, y, z)] = tuple(min(255, a * k) for a in c)

    def box(s, x0, y0, z0, x1, y1, z1, pal, j=0.05):
        pal = pal if isinstance(pal, list) else [pal]
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    s.put(x, y, z, s.r.choice(pal), j)

    def blob(s, cx, cy, cz, rx, ry, rz, colfn, rough=0.25):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            for y in range(int(cy - ry - 1), int(cy + ry + 2)):
                for z in range(int(cz - rz - 1), int(cz + rz + 2)):
                    d = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 + ((z + .5 - cz) / rz) ** 2
                    if d <= 1 - rough * s.r.random():
                        s.put(x, y, z, colfn(x, y, z, (z + .5 - cz) / rz))

    def drop(s, x, y, z):
        s.v.pop((x, y, z), None)


DIRS = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
        ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
        ((0, 1, 0), [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]),
        ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
        ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
        ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)])]
E = 0.5 / 256                       # half-pixel inset in the 256 px wide atlas
UV_STUD = [(0 + E, E), (.5 - E, E), (.5 - E, 1 - E), (0 + E, 1 - E)]
UV_SIDE = [(.5 + E, E), (1 - E, E), (1 - E, 1 - E), (.5 + E, 1 - E)]

img = bpy.data.images.load(ATLAS)
MAT = bpy.data.materials.new("StudVC"); MAT.use_nodes = True
nt = MAT.node_tree; bsdf = nt.nodes["Principled BSDF"]
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = "Closest"
nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])        # glTF: baseColorTexture (+ COLOR_0 multiplies in Roblox)
bsdf.inputs["Roughness"].default_value = 0.85


def build(name, g, origin="bottom"):
    vox = g.v
    xs = [k[0] for k in vox]; ys = [k[1] for k in vox]; zs = [k[2] for k in vox]
    ox = (min(xs) + max(xs) + 1) / 2; oy = (min(ys) + max(ys) + 1) / 2; oz = min(zs)
    verts, faces, cols, uvs = [], [], [], []
    for (x, y, z), c in vox.items():
        for (dx, dy, dz), quad in DIRS:
            if (x + dx, y + dy, z + dz) in vox:
                continue
            base = len(verts)
            for qx, qy, qz in quad:
                verts.append(((x + qx - ox) * g.u, (y + qy - oy) * g.u, (z + qz - oz) * g.u))
            faces.append([base, base + 1, base + 2, base + 3])
            cols.append(c)
            uvs.append(UV_STUD if dz == 1 else UV_SIDE)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    uvl = me.uv_layers.new(name="UVMap")
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for poly, c, uv in zip(me.polygons, cols, uvs):
        cc = [min(1.0, v / 255 * BOOST) for v in c] + [1.0]
        for i, li in enumerate(poly.loop_indices):
            ca.data[li].color = cc
            uvl.data[li].uv = uv[i]
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find("Col")
    me.materials.append(MAT)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def H(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------- palette (bright, like a stud plate) ----------------
LEAF = [H("3e9a32"), H("4cb23a"), H("62c946"), H("86dc5a")]          # under / main / lit / top
LEAF_P = [H("2f7f3c"), H("3a9446"), H("4caa52"), H("68c262")]       # pine
LEAF_B = [H("6cbf3e"), H("82d04c"), H("9ce05e"), H("b6ec74")]       # birch
BARK, BARKD = H("8a5a32"), H("6a4224")
WOOD, WOODD, WOODL = H("b07a44"), H("845628"), H("c99258")
STONE, STONED, STONEL = H("8d939c"), H("6c7179"), H("aab0b8")
MOSS = H("6cbf3e")
IRON = H("3c3f47")
GLOWC = H("ffd36e")


def shade(pal):
    def f(x, y, z, t):                     # t = -1 underside .. 1 top
        i = 0 if t < -0.35 else 1 if t < 0.25 else 2 if t < 0.7 else 3
        return pal[i]
    return f


def trunk(g, h, w=2, pal=(BARK, BARKD), base_flare=True):
    for z in range(h):
        for x in range(w):
            for y in range(w):
                g.put(x, y, z, pal[1] if z % 3 == 0 else pal[0])
    if base_flare:
        for (x, y) in ((-1, 0), (w, w - 1), (0, w), (w - 1, -1)):
            g.put(x, y, 0, pal[1])






import numpy as np
NR = [H("5e1c1c"), H("6e2222"), H("7e2a28"), H("8e322e"), H("9c3a34")]     # netherrack
PAL = NR
TOPC = [H("8c1e24"), H("a2242a"), H("b02e30")]                              # crimson nylium on flat tops
GLOWC2 = H("ffcf5a")                                                        # glowstone / magma glints
GLOW = [H("ffd66e"), H("ffe9a0"), H("f2b24a")]
MAG = [H("e85a14"), H("ff8a2a"), H("a83410")]
QZ = [H("efe6dc"), H("d8cec4")]
OBS, OBSL = H("1c1428"), H("2e2240")
PORT = [H("a24cff"), H("7a24e0"), H("c88cff")]
NB = [H("2e1416"), H("3a1a1c"), H("461f22")]                                # nether bricks
BS = [H("231f24"), H("2e2a30"), H("3a353c")]                                # blackstone
GOLD = H("ffc83a")
SOUL = [H("5c463a"), H("4c3a30")]
CRF, WRF = [H("b0242c"), H("d03a34")], [H("1a8a7c"), H("26b09c")]
STEM_C, STEM_W = H("7a2a40"), H("3a4a66")
def vnoise(rng, n, per):
    g = rng.random((per + 1, per + 1)); g[-1, :] = g[0, :]; g[:, -1] = g[:, 0]
    y, x = np.mgrid[0:n, 0:n] / n * per
    i, j = x.astype(int), y.astype(int); fx, fy = x - i, y - j
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    a = g[j, i] * (1 - fx) + g[j, i + 1] * fx; b = g[j + 1, i] * (1 - fx) + g[j + 1, i + 1] * fx
    return a * (1 - fy) + b * fy


def mountain(seed, n=44, peak=52, peaks=3):
    """Heightmap mountain at 2 studs per voxel: a few gaussian peaks + ridged noise, eroded edges, terraced a little."""
    rng = np.random.default_rng(seed); r = random.Random(seed)
    g = G(2, seed)
    y, x = np.mgrid[0:n, 0:n].astype(float)
    h = np.zeros((n, n))
    for k in range(peaks):
        cx, cy = r.uniform(n * .25, n * .75), r.uniform(n * .25, n * .75)
        rad = r.uniform(n * .18, n * .34); amp = r.uniform(.55, 1.0) if k else 1.0
        h = np.maximum(h, amp * np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * rad ** 2))))
    ridge = 1 - np.abs(vnoise(rng, n, 4) * 2 - 1)
    detail = vnoise(rng, n, 8) * .6 + vnoise(rng, n, 16) * .4
    h = h * (0.72 + 0.28 * ridge) + (detail - .5) * .12 * h
    ang = np.arctan2(y - n / 2, x - n / 2)
    wob = 1 + 0.18 * np.sin(ang * 3 + r.uniform(0, 6)) + 0.1 * np.sin(ang * 5 + r.uniform(0, 6)) + (vnoise(rng, n, 5) - .5) * .25
    d = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2 * 0.95 * wob)
    h *= np.clip((1 - d) / 0.55, 0, 1) ** 0.9                         # irregular round falloff into the ground
    H_ = np.round(np.clip(h, 0, 1) * peak).astype(int)
    sk = vnoise(rng, n, 6)
    for i in range(n):
        for j in range(n):
            top = H_[j, i]
            if top < 1: continue
            nb = [H_[jj, ii] for ii, jj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if 0 <= ii < n and 0 <= jj < n]
            steep = top - min(nb) if nb else top
            for z in range(top):
                band = PAL[min(4, max(0, int(z / max(peak, 1) * 4.6 + r.uniform(-.6, .6))))]
                c = band
                if z == top - 1:
                    if steep <= 2 and sk[j, i] > .45: c = r.choice(TOPC)            # sculk on flatter ledges
                    elif r.random() < .03: c = GLOWC2
                elif steep > 2 and r.random() < .012: c = GLOWC2                       # glowing veins in the rock
                g.put(i, j, z, c, 0.04)
    return g




def bricksN(g, x0, y0, z0, x1, y1, z1, pal=None):
    pal = pal or NB
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                g.put(x, y, z, pal[(x * 3 + y * 5 + z * 7 + (z // 2) * 3) % len(pal)], .05)


def glowstone(seed, s=1.0):
    g = G(1, seed)
    g.blob(0, 0, 2 * s, 2.6 * s, 2.3 * s, 2.1 * s, lambda x, y, z, t: g.r.choice(GLOW), .35)
    return g


def magma_patch(seed):
    g = G(1, seed)
    for x in range(-4, 5):
        for y in range(-4, 5):
            if math.hypot(x, y) <= 4.2 - g.r.random() * 1.3: g.put(x, y, 0, g.r.choice(MAG), .03)
    return g


def soul_patch(seed):
    g = G(1, seed)
    for x in range(-5, 6):
        for y in range(-5, 6):
            if math.hypot(x, y) <= 5.2 - g.r.random() * 1.5: g.put(x, y, 0, g.r.choice(SOUL), .04)
    for _ in range(4):                                                    # soul fire flickers
        x, y = g.r.randint(-3, 3), g.r.randint(-3, 3); g.put(x, y, 1, H("5ce6ff")); g.put(x, y, 2, H("b0f6ff"))
    return g


def fire(seed):
    g = G(1, seed)
    for (x, y) in ((0, 0), (1, 0), (0, 1), (1, 1)):
        for z in range(g.r.randint(2, 4)): g.put(x, y, z, MAG[1] if z < 2 else GLOW[0], .03)
    return g


def quartz_rock(seed):
    g = G(1, seed)
    g.blob(0, 0, 1.2, 2.6, 2.2, 1.8, lambda x, y, z, t: g.r.choice(QZ) if g.r.random() < .3 else NR[2], .3)
    return g


def fungus(seed, warped=False):
    g = G(1, seed)
    stem = STEM_W if warped else STEM_C
    cap = WRF if warped else CRF
    h = g.r.randint(7, 10)
    for z in range(h): g.put(0, 0, z, stem); g.put(1, 0, z, stem); g.put(0, 1, z, stem); g.put(1, 1, z, stem)
    g.blob(1, 1, h + 1.5, 4.2, 4.2, 2.4, lambda x, y, z, t: g.r.choice(cap) if t > -.3 else H("ffb03a") if g.r.random() < .15 else cap[0], .3)
    return g


def portal():
    g = G(1, 401)
    W, Hh = 6, 8
    for x in range(W):
        for z in range(Hh):
            edge = x in (0, W - 1) or z in (0, Hh - 1)
            g.put(x, 0, z, (OBS if (x + z) % 3 else OBSL) if edge else g.r.choice(PORT), .03)
    g.box(-1, -1, -1, W, 1, -1, [OBS, OBSL])
    return g


def fortress_bridge():
    """Nether fortress bridge section: deck on arches, railings, a gate tower at one end."""
    g = G(1, 402)
    L, Wd = 48, 7
    bricksN(g, 0, 0, 14, L, Wd, 15)                                       # deck
    for x in range(0, L + 1, 2):
        g.put(x, 0, 16, NB[2]); g.put(x, Wd, 16, NB[2])                     # railing posts
    for x in range(L + 1): g.put(x, 0, 17, NB[1]); g.put(x, Wd, 17, NB[1])
    for px in range(0, L + 1, 12):                                        # arch piers
        bricksN(g, px, 1, 0, px + 3, Wd - 1, 13)
    for k in range(4):                                                    # arch curves between piers
        x0 = k * 12 + 4
        for x in range(x0, x0 + 8):
            t = (x - x0 + .5) / 8
            zc = int(13 - 6 * math.sin(math.pi * t))
            for z in range(zc, 14): g.put(x, 1, z, NB[0]); g.put(x, Wd - 1, z, NB[0])
    bricksN(g, L - 9, -2, 14, L, Wd + 2, 28)                              # gate tower
    for z in range(16, 26, 4):
        for y in (1, 5): g.put(L - 9, y, z, GLOW[0]); g.put(L - 9, y, z + 1, GLOW[0])
    for x in range(L - 9, L + 1, 2): g.put(x, -2, 29, NB[2]); g.put(x, Wd + 2, 29, NB[2])
    return g


def fortress_tower():
    g = G(1, 403)
    W = 10
    for x in range(W + 1):
        for y in range(W + 1):
            if x in (0, W) or y in (0, W): bricksN(g, x, y, 0, x, y, 30)
    for z in range(6, 28, 6):
        for p in (3, 7):
            for (x, y) in ((p, -1), (p, W + 1), (-1, p), (W + 1, p)): g.put(x, y, z, GLOW[1]); g.put(x, y, z + 1, GLOW[1])
    bricksN(g, -1, -1, 31, W + 1, W + 1, 32)
    for x in range(-1, W + 2, 2):
        for y in (-1, W + 1): g.put(x, y, 33, NB[2])
    for y in range(-1, W + 2, 2):
        for x in (-1, W + 1): g.put(x, y, 33, NB[2])
    g.box(4, 4, 33, 6, 6, 35, MAG, .02)
    return g


def bastion():
    """Ruined blackstone bastion: stepped walls with gold trim and a broken top."""
    g = G(1, 404)
    W, D = 30, 24
    for k in range(4):
        bricksN(g, k * 2, k * 2, k * 6, W - k * 2, D - k * 2, k * 6 + 5, BS)
        for x in range(k * 2, W - k * 2 + 1, 3): g.put(x, k * 2 - 1, k * 6 + 3, GOLD)
    for x in range(10, 21):                                               # big front opening
        for z in range(0, 9): g.v.pop((x, 0, z), None); g.v.pop((x, 1, z), None)
    r = random.Random(17)
    for k in list(g.v):
        if k[2] > 14 and r.random() < .35 * (k[2] - 14) / 10: g.v.pop(k, None)
    for _ in range(30):
        x, y = r.randint(2, W - 2), r.randint(2, D - 2)
        top = max((kz for (kx, ky, kz) in g.v if kx == x and ky == y), default=None)
        if top is not None: g.put(x, y, top + 1, MAG[0])
    return g





ROCK = [H("963234"), H("a83c3c"), H("b84644"), H("c6524e"), H("d4605a")]     # coral rock bands
CAPP = [H("e87474"), H("f09694"), H("f6aaa8")]                               # pink rock tops
MOSS = [H("3a9688"), H("4cae9e"), H("68c6b4")]
TRUNK = [H("1e4a4c"), H("285a5c"), H("336a6a")]
FROST = [H("dcf2f0"), H("c4eae8"), H("a8dcd8"), H("86c8c4"), H("5eaaa8")]   # top -> under
GRASS = [H("fab0b0"), H("f49498"), H("ffc8c6"), H("ee8288")]
BLUE, BLUEL = H("5aaaff"), H("9ad0ff")
YEL, YELL = H("ffcc50"), H("ffe896")
STEM = [H("4e9a5a"), H("62b06a")]


def frosted_tree(seed, s=1.0):
    g = G(1, seed); r = g.r
    h = int(9 * s) + r.randint(0, 4); w = 2 if s < 1.3 else 3
    for z in range(h):
        for x in range(w):
            for y in range(w):
                g.put(x, y, z, r.choice(TRUNK), .04)
    tiers = 2 if s < 1.2 else 3
    z = h
    for t in range(tiers):
        rad = (5.5 - t * 1.4) * s
        cx = w / 2 + r.uniform(-.8, .8); cy = w / 2 + r.uniform(-.8, .8)
        for x in range(-int(rad) - 2, int(rad) + w + 2):
            for y in range(-int(rad) - 2, int(rad) + w + 2):
                d = math.hypot(x + .5 - cx, y + .5 - cy) / rad
                if d > 1 - r.random() * .12: continue
                for dz in range(3):
                    c = FROST[0] if dz == 2 else FROST[1] if dz == 1 else FROST[3]
                    if d > .8 and dz == 0: c = FROST[2]
                    g.put(x, y, z + dz, c, .03)
                if d > .72 and r.random() < .45:                               # frosty fringe hanging off the rim
                    for k in range(1, r.randint(2, int(4 * s) + 2)):
                        g.put(x, y, z - k, FROST[min(4, 1 + k)], .03)
        if t < tiers - 1:
            for zz in range(z + 3, z + 6):
                for x in range(w):
                    for y in range(w): g.put(x, y, zz, r.choice(TRUNK), .04)
            z += 6
    return g


def coral_spire(seed, h=34, rad=5.0, flare=2.2):
    """Red rock tower: noisy column that pinches in the middle and flares into a mushroom top with pink moss."""
    g = G(1, seed); r = g.r
    ph = [r.uniform(0, 6) for _ in range(4)]
    for z in range(h):
        t = z / h
        rr = rad * (1.05 - .35 * math.sin(math.pi * min(1, t / .8)) ** 1.5)
        if t > .78: rr = rad * (0.75 + flare * (t - .78) / .22 * .55)
        for x in range(-int(rr) - 3, int(rr) + 4):
            for y in range(-int(rr) - 3, int(rr) + 4):
                a_ = math.atan2(y, x)
                wob = 1 + .14 * math.sin(a_ * 3 + ph[0] + z * .15) + .08 * math.sin(a_ * 5 + ph[1])
                if math.hypot(x, y) <= rr * wob:
                    band = ROCK[min(4, max(0, int(t * 4.6 + r.uniform(-.6, .6))))]
                    g.put(x, y, z, band, .04)
    top = h
    rt = rad * (0.75 + flare * .55)
    for x in range(-int(rt) - 3, int(rt) + 4):
        for y in range(-int(rt) - 3, int(rt) + 4):
            if math.hypot(x, y) <= rt * (1 + .1 * math.sin(math.atan2(y, x) * 4 + ph[2])):
                g.put(x, y, top, r.choice(MOSS) if (x * 7 + y * 13 + seed) % 9 == 0 else r.choice(CAPP), .03)
    for _ in range(int(rt)):                                                  # pink moss drips under the cap
        a_ = r.uniform(0, math.tau); x, y = int(math.cos(a_) * rt * .9), int(math.sin(a_) * rt * .9)
        for k in range(1, r.randint(2, 6)): g.put(x, y, top - k, r.choice(CAPP), .03)
    return g


def coral_arch(seed):
    g = G(1, seed); r = g.r
    W, Hh = 26, 22
    for x in range(-W // 2 - 4, W // 2 + 5):
        for z in range(Hh + 5):
            for y in range(-3, 4):
                inner = abs(x) < W // 2 - 2 and z < Hh - 2 - (abs(x) / (W / 2)) ** 2 * 6
                outer = abs(x) <= W // 2 + 3 - (z / (Hh + 5)) * 3 and abs(y) <= 3 - (1 if r.random() < .15 else 0)
                if outer and not inner:
                    t = z / (Hh + 5)
                    g.put(x, y, z, ROCK[min(4, max(0, int(t * 4.6 + r.uniform(-.6, .6))))], .04)
    for x in range(-W // 2 - 3, W // 2 + 4):
        for y in range(-3, 4):
            if r.random() < .8: g.put(x, y, Hh + 5, r.choice(CAPP), .03)
    return g


def pink_grass(seed, n=9):
    g = G(1, seed); r = g.r
    for _ in range(n):
        x, y = r.randint(-2, 2), r.randint(-2, 2)
        for z in range(r.randint(2, 5)):
            g.put(x, y, z, GRASS[min(3, z)] if r.random() > .2 else r.choice(GRASS), .05)
            if r.random() < .25: x += r.choice([-1, 1])
    return g


def flower(seed, blue=True):
    g = G(1, seed); r = g.r
    c, cl = (BLUE, BLUEL) if blue else (YEL, YELL)
    for k in range(r.randint(2, 4)):
        x, y = r.randint(-2, 2), r.randint(-2, 2)
        h = r.randint(3, 6)
        for z in range(h): g.put(x, y, z, r.choice(STEM), .04)
        g.put(x - 1, y, h // 2, STEM[1]); g.put(x + 1, y, h // 2 + 1, STEM[0])
        for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): g.put(x + dx, y + dy, h, c if (dx + dy) % 2 else cl)
        g.put(x, y, h + 1, cl)
    return g


def bush(seed, s=1.0):
    g = G(1, seed)
    g.blob(0, 0, 1.8 * s, 3.0 * s, 2.6 * s, 2.2 * s, lambda x, y, z, t: g.r.choice(FROST[2:]) if t > .2 else g.r.choice(MOSS), .3)
    return g


def rock(seed, s=1.0):
    g = G(1, seed)
    g.blob(0, 0, 1.3 * s, 2.8 * s, 2.3 * s, 2.0 * s, lambda x, y, z, t: g.r.choice(ROCK[1:]) if t < .45 else g.r.choice(CAPP), .3)
    return g


specs = {
    "SiftTree": frosted_tree(901, 1.0), "SiftTree_Big": frosted_tree(902, 1.5), "SiftTree_Small": frosted_tree(903, .75), "SiftTree_B": frosted_tree(904, 1.2),
    "CoralSpire": coral_spire(905, 34, 5.0, 2.2), "CoralSpire_Tall": coral_spire(906, 48, 5.5, 2.6), "CoralSpire_Wide": coral_spire(907, 28, 7.0, 1.8),
    "CoralArch": coral_arch(908), "PinkGrass": pink_grass(909), "PinkGrass_B": pink_grass(910, 14),
    "BlueFlower": flower(911, True), "YellowFlower": flower(912, False), "TealBush": bush(913), "TealBush_Big": bush(914, 1.6),
    "CoralRock": rock(915), "CoralRock_Big": rock(916, 1.7),
}
specs = {k: v for k, v in specs.items() if 'Mountain' not in k}   # NO_MOUNTAINS: user wants no mountains in the End
objs, stats = [], {}
for name, g in specs.items():
    if False:
        pass
    else:
        ob = build(name, g)
    objs.append(ob)
    d = ob.dimensions
    stats[name] = {"tris": len(ob.data.polygons) * 2, "size": [round(d.x, 2), round(d.y, 2), round(d.z, 2)]}

bpy.ops.object.select_all(action="DESELECT")
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
glb = os.path.join(OUT, "Sift_Assets.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_normals=True, export_draco_mesh_compression_enable=False, export_vertex_color="ACTIVE")
json.dump(stats, open(os.path.join(OUT, "sift_assets_stats.json"), "w"), indent=1)

# preview: EEVEE with texture x vertex colour
pm = bpy.data.materials.new("Prev"); pm.use_nodes = True
pn = pm.node_tree; pb = pn.nodes["Principled BSDF"]
t2 = pn.nodes.new("ShaderNodeTexImage"); t2.image = img; t2.interpolation = "Closest"
vc = pn.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
mx = pn.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
pn.links.new(t2.outputs["Color"], mx.inputs[6]); pn.links.new(vc.outputs["Color"], mx.inputs[7]); pn.links.new(mx.outputs[2], pb.inputs["Base Color"])
pb.inputs["Roughness"].default_value = .8
COLS = 4
for i, o in enumerate(objs):
    o.data.materials[0] = pm
    o.location = ((i % 5) * 60.0, (i // 5) * 60.0, 0)
scn = bpy.context.scene
scn.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scn.view_settings.view_transform = "Standard"
scn.render.resolution_x, scn.render.resolution_y = 2000, 1300
w = bpy.data.worlds.new("W"); scn.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .7, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(30)); scn.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 300
cx, cy = 120, 60
cam.location = (cx - 160, cy - 300, 260)
cam.rotation_euler = (mathutils.Vector((cx, cy, 2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scn.render.filepath = os.path.join(OUT, "sift_assets_preview.png")
bpy.ops.render.render(write_still=True)
print("STATS", json.dumps(stats))
