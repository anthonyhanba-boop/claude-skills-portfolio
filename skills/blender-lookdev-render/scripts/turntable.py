"""
turntable.py - presentation turntable / review stills for one asset, headless (Blender 4.2+ / 5.x).

  blender -b asset.blend --python turntable.py -- --out C:/abs/dir [--object Monster] [--frames 8]
        [--size 768] [--engine cycles|eevee] [--samples 64] [--elev 12] [--lens 70]
        [--mood studio|horror|clean] [--transparent] [--contact] [--mp4]

- Frames the object (or every visible mesh when --object is omitted) from its world bounding box.
- Adds its own lights and camera in a temporary collection; the .blend is never saved.
  studio = warm key + cool fill + rim; horror = low cold key, hard rim, near-black ambient;
  clean = soft even light for Roblox icons/thumbnails (use with --transparent).
- Writes <out>/tt_000.png ... ; --contact makes contact.png (numpy grid, no Pillow needed);
  --mp4 encodes turntable.mp4 if ffmpeg is on PATH (else says so and keeps the PNGs).
"""
import bpy, sys, os, math, argparse, shutil, subprocess
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--object")
ap.add_argument("--frames", type=int, default=8)
ap.add_argument("--size", type=int, default=768)
ap.add_argument("--engine", default="cycles", choices=["cycles", "eevee"])
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--elev", type=float, default=12.0)
ap.add_argument("--lens", type=float, default=70.0)
ap.add_argument("--mood", default="studio", choices=["studio", "horror", "clean"])
ap.add_argument("--transparent", action="store_true")
ap.add_argument("--contact", action="store_true")
ap.add_argument("--mp4", action="store_true")
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()

# ---------------------------------------------------------------- bounds
if a.object:
    ob = bpy.data.objects.get(a.object)
    if not ob:
        print("TURNTABLE ERROR: object not found:", a.object)
        sys.exit(1)
    targets = [ob] + [c for c in ob.children_recursive if c.type == "MESH"]
else:
    targets = [o for o in sc.objects if o.type == "MESH" and o.visible_get()]
pts = []
for o in targets:
    if o.type != "MESH":
        continue
    pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
if not pts:
    print("TURNTABLE ERROR: nothing to frame")
    sys.exit(1)
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
center = (lo + hi) / 2
radius = max((p - center).length for p in pts)
size = hi - lo

# ---------------------------------------------------------------- rig (temporary collection)
col = bpy.data.collections.new("_Turntable")
sc.collection.children.link(col)


def light(name, kind, energy, color, loc, size_=1.0, spot=None):
    L = bpy.data.lights.new(name, kind)
    L.energy = energy
    L.color = color
    if kind == "AREA":
        L.size = size_
    o = bpy.data.objects.new(name, L)
    o.location = loc
    o.rotation_euler = (center - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(o)
    return o


r = radius
E = r * r  # scale light power with subject size (inverse-square)
if a.mood == "studio":
    light("Key", "AREA", 100 * E, (1.0, 0.92, 0.82), center + Vector((-1.6 * r, -2.0 * r, 1.6 * r)), 1.2 * r)
    light("Fill", "AREA", 28 * E, (0.75, 0.85, 1.0), center + Vector((2.2 * r, -1.4 * r, 0.3 * r)), 2.0 * r)
    light("Rim", "AREA", 150 * E, (1.0, 0.97, 0.92), center + Vector((0.8 * r, 2.4 * r, 1.4 * r)), 0.8 * r)
    world_col, world_str = (0.18, 0.19, 0.21), 0.6
elif a.mood == "horror":
    light("Key", "AREA", 90 * E, (0.62, 0.74, 1.0), center + Vector((-2.2 * r, -0.8 * r, -0.4 * r)), 0.5 * r)  # low, under-lit
    light("Rim", "AREA", 420 * E, (0.7, 0.85, 1.0), center + Vector((1.2 * r, 2.2 * r, 1.2 * r)), 0.4 * r)
    light("Bounce", "AREA", 12 * E, (1.0, 0.45, 0.2), center + Vector((1.5 * r, -1.8 * r, -0.8 * r)), 1.5 * r)
    world_col, world_str = (0.02, 0.025, 0.035), 0.25
else:
    light("Key", "AREA", 110 * E, (1, 1, 1), center + Vector((-1.5 * r, -2.2 * r, 1.8 * r)), 2.5 * r)
    light("Fill", "AREA", 70 * E, (1, 1, 1), center + Vector((2.0 * r, -1.6 * r, 0.6 * r)), 2.5 * r)
    light("Top", "AREA", 60 * E, (1, 1, 1), center + Vector((0, 0.5 * r, 2.6 * r)), 2.5 * r)
    world_col, world_str = (0.5, 0.5, 0.52), 0.8

w = bpy.data.worlds.new("_TurntableWorld")
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*world_col, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = world_str
old_world = sc.world
sc.world = w

pivot = bpy.data.objects.new("_TT_Pivot", None)
pivot.location = center
col.objects.link(pivot)
cd = bpy.data.cameras.new("_TT_Cam")
cd.lens = a.lens
cam = bpy.data.objects.new("_TT_Cam", cd)
col.objects.link(cam)
fov = 2 * math.atan(cd.sensor_width / (2 * a.lens))
dist = radius / math.sin(fov / 2) * 1.08
el = math.radians(a.elev)
cam.parent = pivot
cam.location = Vector((0, -dist * math.cos(el), dist * math.sin(el)))
cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.clip_start = max(0.01, dist - radius * 2)
cd.clip_end = dist + radius * 4
sc.camera = cam

# ---------------------------------------------------------------- render settings
R = sc.render
R.resolution_x = R.resolution_y = a.size
R.resolution_percentage = 100
R.film_transparent = a.transparent
R.image_settings.file_format = "PNG"
R.image_settings.color_mode = "RGBA" if a.transparent else "RGB"
if a.engine == "cycles":
    R.engine = "CYCLES"
    sc.cycles.samples = a.samples
    sc.cycles.use_denoising = True
    try:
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
else:
    R.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in R.bl_rna.properties["engine"].enum_items] \
        else "BLENDER_EEVEE_NEXT"
try:
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast" if a.mood != "horror" else "AgX - Medium High Contrast"
except Exception:
    pass

# ---------------------------------------------------------------- render
paths = []
for i in range(a.frames):
    pivot.rotation_euler = (0, 0, 2 * math.pi * i / a.frames)
    p = os.path.join(a.out, f"tt_{i:03d}.png")
    R.filepath = p
    bpy.ops.render.render(write_still=True)
    paths.append(p)
    print("TT FRAME", p)

if a.contact:
    import numpy as np
    cols = min(4, a.frames)
    rows = math.ceil(a.frames / cols)
    S = a.size
    sheet = np.zeros((rows * S, cols * S, 4), dtype=np.float32)
    for i, p in enumerate(paths):
        im = bpy.data.images.load(p)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        rr, cc = divmod(i, cols)
        y0 = (rows - 1 - rr) * S  # Blender pixel rows start at the bottom
        sheet[y0:y0 + S, cc * S:cc * S + S] = px
        bpy.data.images.remove(im)
    out = bpy.data.images.new("contact", cols * S, rows * S, alpha=True)
    out.pixels.foreach_set(sheet.ravel())
    cp = os.path.join(a.out, "contact.png")
    out.filepath_raw = cp
    out.file_format = "PNG"
    out.save()
    print("TT CONTACT", cp)

if a.mp4:
    ff = shutil.which("ffmpeg")
    if ff:
        mp4 = os.path.join(a.out, "turntable.mp4")
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "12", "-i", os.path.join(a.out, "tt_%03d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", mp4], check=False)
        print("TT MP4", mp4 if os.path.exists(mp4) else "failed")
    else:
        print("TT MP4 skipped: ffmpeg not on PATH (PNG frames kept)")

sc.world = old_world
print(f"TT DONE frames={len(paths)} radius={radius:.3f} size=({size.x:.2f},{size.y:.2f},{size.z:.2f})")
