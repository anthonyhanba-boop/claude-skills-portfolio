"""
bake_maps.py - bake game texture maps in Cycles, headless (Blender 4.2+ / 5.x).

  blender -b scene.blend --python bake_maps.py -- --low Monster_Low --high Monster_High \
      --out C:/abs/textures --size 1024 --maps color,normal,roughness,ao [--extrusion 0.02] \
      [--ray 0.0] [--ss 2] [--margin 16] [--samples 64]

- --low  : target mesh. MUST already have a UV map (the script stops if not).
- --high : source mesh for selected-to-active baking. Omit it to self-bake the low mesh's own
           (procedural) materials into images.
- maps   : any of color, normal, roughness, metallic, ao, emission.
- normal : tangent space, OpenGL (+Y green up) - what Roblox SurfaceAppearance expects.
- --ss   : supersampling factor; bakes at size*ss then downscales (anti-aliased edges).
Saves <out>/<low>_<map>.png. Non-colour maps are saved as plain greyscale/linear data.
Does not modify or save the .blend.
"""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--low", required=True)
ap.add_argument("--high")
ap.add_argument("--out", required=True)
ap.add_argument("--size", type=int, default=1024)
ap.add_argument("--maps", default="color,normal,roughness,ao")
ap.add_argument("--extrusion", type=float, default=0.02)
ap.add_argument("--ray", type=float, default=0.0)
ap.add_argument("--ss", type=int, default=1)
ap.add_argument("--margin", type=int, default=16)
ap.add_argument("--samples", type=int, default=64)
a = ap.parse_args(argv)

MAPS = {  # name: (bake type, pass_filter, colour data?)
    "color": ("DIFFUSE", {"COLOR"}, True),
    "normal": ("NORMAL", set(), False),
    "roughness": ("ROUGHNESS", set(), False),
    "ao": ("AO", set(), False),
    "emission": ("EMIT", set(), True),
    "metallic": ("EMIT", set(), False),  # metallic is routed to emission temporarily (no native pass)
}


def die(msg):
    print("BAKE ERROR:", msg)
    sys.exit(1)


sc = bpy.context.scene
low = bpy.data.objects.get(a.low)
if not low or low.type != "MESH":
    die(f"low object '{a.low}' not found or not a mesh")
if not low.data.uv_layers:
    die(f"'{a.low}' has no UV map - unwrap it first (seams + Unwrap, or Smart UV Project)")
high = None
if a.high:
    high = bpy.data.objects.get(a.high)
    if not high or high.type != "MESH":
        die(f"high object '{a.high}' not found or not a mesh")
maps = [m.strip() for m in a.maps.split(",") if m.strip()]
for m in maps:
    if m not in MAPS:
        die(f"unknown map '{m}' (use {', '.join(MAPS)})")
os.makedirs(a.out, exist_ok=True)

sc.render.engine = "CYCLES"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = False
try:  # GPU if available
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            pr.compute_device_type = t
            pr.get_devices()
            if any(d.type == t for d in pr.devices):
                for d in pr.devices:
                    d.use = d.type == t
                sc.cycles.device = "GPU"
                break
        except Exception:
            continue
except Exception:
    pass

if not low.data.materials:
    m = bpy.data.materials.new(low.name + "_Bake")
    low.data.materials.append(m)

# one target image per map, shared by every material slot of the low mesh
res = a.size * max(1, a.ss)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
if high:
    high.select_set(True)
low.select_set(True)
bpy.context.view_layer.objects.active = low

bk = sc.render.bake
bk.margin = a.margin * max(1, a.ss)
bk.margin_type = "EXTEND"
bk.use_selected_to_active = bool(high)
bk.cage_extrusion = a.extrusion
bk.max_ray_distance = a.ray
bk.normal_space = "TANGENT"
bk.normal_r, bk.normal_g, bk.normal_b = "POS_X", "POS_Y", "POS_Z"  # OpenGL
bk.use_clear = True


def metallic_swap(objs, on, store={}):
    """Temporarily feed Metallic into Emission so it can be baked as EMIT."""
    for o in objs:
        for slot in o.material_slots:
            mt = slot.material
            if not mt or not mt.node_tree:
                continue
            nt = mt.node_tree
            for n in nt.nodes:
                if n.bl_idname != "ShaderNodeBsdfPrincipled":
                    continue
                key = (mt.name, n.name)
                if on:
                    met = n.inputs["Metallic"]
                    store[key] = (n.inputs["Emission Strength"].default_value,
                                  tuple(n.inputs["Emission Color"].default_value),
                                  [l.from_socket for l in n.inputs["Emission Color"].links])
                    for l in list(n.inputs["Emission Color"].links):
                        nt.links.remove(l)
                    if met.links:
                        nt.links.new(met.links[0].from_socket, n.inputs["Emission Color"])
                    else:
                        v = met.default_value
                        n.inputs["Emission Color"].default_value = (v, v, v, 1)
                    n.inputs["Emission Strength"].default_value = 1.0
                elif key in store:
                    s, c, links = store.pop(key)
                    for l in list(n.inputs["Emission Color"].links):
                        nt.links.remove(l)
                    n.inputs["Emission Strength"].default_value = s
                    n.inputs["Emission Color"].default_value = c
                    for fs in links:
                        nt.links.new(fs, n.inputs["Emission Color"])


results = []
for mname in maps:
    btype, pfilter, is_color = MAPS[mname]
    img = bpy.data.images.new(f"{low.name}_{mname}", res, res, alpha=False, float_buffer=(mname == "normal"))
    img.colorspace_settings.name = "sRGB" if is_color else "Non-Color"
    if mname == "normal":
        img.generated_color = (0.5, 0.5, 1.0, 1.0)
    nodes_added = []
    for slot in low.material_slots:
        mt = slot.material
        if not mt:
            continue
        nt = mt.node_tree
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img
        n.select = True
        nt.nodes.active = n
        nodes_added.append((nt, n))
    src = [high] if high else [low]
    if mname == "metallic":
        metallic_swap(src, True)
    kw = dict(type=btype, use_selected_to_active=bool(high), margin=bk.margin,
              cage_extrusion=a.extrusion, max_ray_distance=a.ray)
    if btype == "NORMAL":
        kw.update(normal_space="TANGENT", normal_r="POS_X", normal_g="POS_Y", normal_b="POS_Z")
    if pfilter:
        kw["pass_filter"] = pfilter
    try:
        bpy.ops.object.bake(**kw)
    except Exception as e:
        die(f"{mname}: {e}")
    finally:
        if mname == "metallic":
            metallic_swap(src, False)
        for nt, n in nodes_added:
            nt.nodes.remove(n)
    if a.ss > 1:
        img.scale(a.size, a.size)
    path = os.path.join(a.out, f"{low.name}_{mname}.png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    results.append(path)
    print(f"BAKED {mname} -> {path}")

print("BAKE DONE", len(results), "maps")
