# Studded voxel snowy taiga props (original designs), headless Blender.
#   blender -b --factory-startup --python taiga_props.py -- <out_dir> <atlas.png>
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



# ---------------- snowy taiga palette ----------------
SNOW = [H("dfe9f2"), H("f2f7fb"), H("ffffff"), H("ffffff")]
SNOWS = H("c9d8e6")                                   # snow in shade
SPR = [H("174a2c"), H("1f5c35"), H("2a6e3f"), H("37824b")]   # spruce needles, darker and bluer than pine
SBARK, SBARKD = H("5a3d26"), H("432c1b")
ICE = [H("8ec6ff"), H("a9d6ff"), H("c6e6ff"), H("e4f4ff")]
PLANK, PLANKD, PLANKL = H("7a5232"), H("5c3c22"), H("94663e")
COBB, COBBD = H("8d939c"), H("6c7179")


def spruce(seed, s=1.0, snow=0.5):
    """Tall pointed spruce: narrow stacked tiers, each with snow on its top face, a snowy tip."""
    g = G(1, seed)
    th = int(4 * s) + 2
    trunk(g, th, pal=(SBARK, SBARKD))
    z = int(3 * s)
    r = 3.9 * s
    needles = set()
    tiers = []
    while r > 0.9:
        tiers.append((z, r))
        z += 3
        r -= 0.55 * s
    for (z0, rr) in tiers:
        for dz in range(3):
            rad = rr - dz * 0.9
            if rad < 0.6: continue
            for x in range(-int(rad) - 1, int(rad) + 3):
                for y in range(-int(rad) - 1, int(rad) + 3):
                    dx, dy = x + .5 - 1, y + .5 - 1
                    d = max(abs(dx), abs(dy)) * 0.55 + math.hypot(dx, dy) * 0.5
                    if d <= rad + g.r.uniform(-.3, .3):
                        g.put(x, y, z0 + dz, SPR[min(3, dz + (0 if d > rad - 1 else 1))]); needles.add((x, y, z0 + dz))
    tz = tiers[-1][0] + 2
    for (x, y) in ((0, 0), (1, 1), (0, 1), (1, 0)):
        for k in range(1, 3):
            g.put(x, y, tz + k, SPR[2]); needles.add((x, y, tz + k))
    g.put(0, 0, tz + 3, SPR[3]); needles.add((0, 0, tz + 3))
    # snow: on top of every exposed needle voxel (most of them), so each tier wears a white cap
    for (x, y, zz) in sorted(needles, key=lambda k: -k[2]):
        if (x, y, zz + 1) not in g.v and g.r.random() < snow:
            g.put(x, y, zz + 1, g.r.choice(SNOW[1:]), 0.02)
    return g


def ice_spike(seed, h=28, w=3):
    """Tall icy column with a pointed tip and a few side spikes."""
    g = G(1, seed)
    for z in range(h):
        k = 1.0 - z / h
        rr = max(0.6, w * (0.35 + 0.65 * k ** 0.6))
        for x in range(-w - 1, w + 2):
            for y in range(-w - 1, w + 2):
                if math.hypot(x + .5, y + .5) <= rr:
                    edge = math.hypot(x + .5, y + .5) > rr - 1
                    g.put(x, y, z, ICE[3] if (x + y + z) % 5 == 0 else ICE[1 if edge else 2], 0.03)
    for i in range(3):
        a = g.r.uniform(0, math.tau); bx, by = int(round(math.cos(a) * (w + 1))), int(round(math.sin(a) * (w + 1)))
        sh = g.r.randint(int(h * .2), int(h * .4))
        for z in range(sh):
            rr = max(0.5, 1.6 * (1 - z / sh))
            for x in range(-2, 3):
                for y in range(-2, 3):
                    if math.hypot(x + .5, y + .5) <= rr:
                        g.put(bx + x, by + y, z, ICE[0] if z < 2 else ICE[2], 0.03)
    return g


def snow_rock(seed, s=1.0):
    g = G(1, seed)
    g.blob(0, 0, 1.0 * s, 2.8 * s, 2.3 * s, 1.9 * s, lambda x, y, z, t: SNOW[2] if t > .45 else COBB if t > -.2 else COBBD, .3)
    g.blob(2.2 * s, 1, .8 * s, 1.5 * s, 1.4 * s, 1.2 * s, lambda x, y, z, t: SNOW[1] if t > .5 else COBBD, .3)
    return g


def snow_bush(seed, s=1.0):
    g = G(1, seed)
    g.blob(0, 0, 1.6 * s, 2.8 * s, 2.4 * s, 1.9 * s, lambda x, y, z, t: SNOW[2] if t > .55 else SPR[2] if t > 0 else SPR[1] if t > -.4 else SPR[0], .3)
    return g


def snow_patch(seed):
    g = G(1, seed)
    for x in range(-3, 4):
        for y in range(-3, 4):
            if math.hypot(x, y) <= 3.2 - g.r.random() * 0.8:
                g.put(x, y, 0, g.r.choice(SNOW[1:]), 0.02)
    return g


def cabin():
    """Small spruce-plank cabin with a stone base, door, windows, chimney and a snowy roof (unit 1 stud)."""
    g = G(1, 77)
    W_, D_, Hw = 11, 9, 6
    g.box(0, 0, 0, W_ - 1, D_ - 1, 0, [COBB, COBBD])
    for z in range(1, Hw):
        for x in range(W_):
            for y in range(D_):
                if x in (0, W_ - 1) or y in (0, D_ - 1):
                    corner = x in (0, W_ - 1) and y in (0, D_ - 1)
                    g.put(x, y, z, SBARK if corner else (PLANKD if z % 2 else PLANK))
    for z in (1, 2, 3):                    # door on -y face
        g.drop(5, 0, z)
    for x in (2, 8):                       # windows
        for z in (2, 3):
            g.put(x, 0, z, ICE[2], 0.0); g.put(x, D_ - 1, z, ICE[2], 0.0)
    for k in range(6):                     # gable roof along x, snow on top
        z = Hw + k
        y0, y1 = -1 + k, D_ - k
        if y0 > y1: break
        for x in range(-1, W_ + 1):
            g.put(x, y0, z, PLANKD); g.put(x, y1, z, PLANKD)
            g.put(x, y0, z + 1, SNOW[2], 0.0); g.put(x, y1, z + 1, SNOW[2], 0.0)
            if 0 <= x < W_ and k > 0:
                for y in range(y0 + 1, y1):
                    if x in (0, W_ - 1): g.put(x, y, z, PLANK)
    for z in range(Hw, Hw + 6):            # chimney
        g.put(8, 2, z, COBB); g.put(9, 2, z, COBBD)
    g.put(8, 2, Hw + 6, SNOW[2], 0.0)
    return g


specs = {
    "SnowSpruce": spruce(31, 1.15), "SnowSpruce_Big": spruce(32, 1.6), "SnowSpruce_Small": spruce(33, 0.8),
    "IceSpike_A": ice_spike(41, 28, 3), "IceSpike_B": ice_spike(42, 18, 2),
    "SnowRock": snow_rock(51, 1.6), "SnowBush": snow_bush(52, 1.4), "SnowPatch": snow_patch(53),
    "Cabin": cabin(),
}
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
glb = os.path.join(OUT, "Taiga_Props.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_normals=True, export_draco_mesh_compression_enable=False, export_vertex_color="ACTIVE")
json.dump(stats, open(os.path.join(OUT, "taiga_props_stats.json"), "w"), indent=1)

# preview: EEVEE with texture x vertex colour
pm = bpy.data.materials.new("Prev"); pm.use_nodes = True
pn = pm.node_tree; pb = pn.nodes["Principled BSDF"]
t2 = pn.nodes.new("ShaderNodeTexImage"); t2.image = img; t2.interpolation = "Closest"
vc = pn.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
mx = pn.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
pn.links.new(t2.outputs["Color"], mx.inputs[6]); pn.links.new(vc.outputs["Color"], mx.inputs[7]); pn.links.new(mx.outputs[2], pb.inputs["Base Color"])
pb.inputs["Roughness"].default_value = .8
COLS = 5
for i, o in enumerate(objs):
    o.data.materials[0] = pm
    o.location = ((i % COLS) * 26.0, (i // COLS) * 26.0, 0)
scn = bpy.context.scene
scn.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scn.view_settings.view_transform = "Standard"
scn.render.resolution_x, scn.render.resolution_y = 2000, 1300
w = bpy.data.worlds.new("W"); scn.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .7, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(30)); scn.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 160
cx, cy = 52, 26
cam.location = (cx - 70, cy - 120, 110)
cam.rotation_euler = (mathutils.Vector((cx, cy, 2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scn.render.filepath = os.path.join(OUT, "taiga_props_preview.png")
bpy.ops.render.render(write_still=True)
print("STATS", json.dumps(stats))
