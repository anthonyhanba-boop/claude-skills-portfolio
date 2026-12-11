# Studded voxel Deep Dark mountains (noise heightmaps) (original designs), headless Blender.
#   blender -b --factory-startup --python deep_mountains.py -- <out_dir> <atlas.png>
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
DS = [H("3a3c44"), H("44464f"), H("4e505a"), H("5a5c66"), H("666872")]
SK = [H("0e3a46"), H("14505e"), H("1a6474")]
CY = H("46e2f0")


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
                band = DS[min(4, max(0, int(z / max(peak, 1) * 4.6 + r.uniform(-.6, .6))))]
                c = band
                if z == top - 1:
                    if steep <= 2 and sk[j, i] > .45: c = r.choice(SK)            # sculk on flatter ledges
                    elif r.random() < .03: c = CY
                elif steep > 2 and r.random() < .012: c = CY                       # glowing veins in the rock
                g.put(i, j, z, c, 0.04)
    return g


specs = {}
for k, (n, pk, pc) in enumerate([(44, 52, 3), (40, 44, 2), (46, 56, 4), (36, 34, 2), (46, 48, 3), (30, 26, 2), (42, 40, 3), (34, 30, 2)]):
    specs["DeepMountain_%d" % (k + 1)] = mountain(700 + k * 13, n, pk, pc)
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
glb = os.path.join(OUT, "Deep_Mountains.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_normals=True, export_draco_mesh_compression_enable=False, export_vertex_color="ACTIVE")
json.dump(stats, open(os.path.join(OUT, "deep_mountains_stats.json"), "w"), indent=1)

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
    o.location = ((i % COLS) * 110.0, (i // COLS) * 110.0, 0)
scn = bpy.context.scene
scn.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scn.view_settings.view_transform = "Standard"
scn.render.resolution_x, scn.render.resolution_y = 2000, 1300
w = bpy.data.worlds.new("W"); scn.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .7, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(30)); scn.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 420
cx, cy = 165, 55
cam.location = (cx - 160, cy - 300, 260)
cam.rotation_euler = (mathutils.Vector((cx, cy, 2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scn.render.filepath = os.path.join(OUT, "deep_mountains_preview.png")
bpy.ops.render.render(write_still=True)
print("STATS", json.dumps(stats))
