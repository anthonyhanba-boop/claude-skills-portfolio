"""
weights_check.py - skin-weight health report (and optional safe fix) for Roblox-bound rigs.

Usage (headless):
  blender -b rig.blend --python weights_check.py -- [--max 4] [--min 0.01]
  blender -b --python weights_check.py -- model.fbx            # imports .fbx/.glb/.gltf into an empty scene
  blender -b rig.blend --python weights_check.py -- --fix --out C:/abs/rig_fixed.blend

Per skinned mesh (a mesh with an Armature modifier) it reports:
  - vertices with no deform weight          (they won't move: they tear off the body)
  - vertices with more than --max influences (Roblox uses 4; the extras are dropped differently)
  - vertices whose weights don't sum to 1    (Roblox renormalises; the result differs from Blender)
  - vertex groups that match no bone          (harmless in Blender, noise in the FBX)
  - deform bones that weight no vertex        (often a missed limb, or a bone that should be non-deform)
  - a root bone that DOES carry weight        (Roblox spec: no influences on Root)
  - unapplied transforms on the mesh or armature (scale != 1, rotation != 0, negative scale)
Prints one JSON line prefixed "WEIGHTS_REPORT " and then plain-language warnings.

--fix: per vertex, drops deform weights below --min, drops root-bone weight when another bone holds the
vertex, keeps the --max strongest and normalises them to 1.0. Non-bone groups are left alone. Saves a COPY to --out (required, and must differ from the source).
Unweighted vertices are only reported: they need a human decision (paint them or delete them).
"""
import bpy, sys, json, os

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default=None, cast=str):
    if name in argv:
        return cast(argv[argv.index(name) + 1])
    return default


MAXI = opt("--max", 4, int)
MINW = opt("--min", 0.01, float)
FIX = "--fix" in argv
OUT = opt("--out")
ROOT_NAMES = {"root", "humanoidrootnode", "humanoidrootpart"}

flag_vals = {opt("--max"), opt("--min"), opt("--out")}
pos = [a for a in argv if not a.startswith("--") and a not in flag_vals]
if pos:
    src = os.path.abspath(pos[0])
    ext = os.path.splitext(src)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=src)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if ext == ".fbx":
            bpy.ops.import_scene.fbx(filepath=src)
        elif ext in (".glb", ".gltf"):
            bpy.ops.import_scene.gltf(filepath=src)
        else:
            raise SystemExit(f"unsupported file: {src}")


def xform_issues(ob):
    out = []
    s = ob.scale
    if any(abs(c - 1.0) > 1e-4 for c in s):
        out.append(f"scale {tuple(round(c, 4) for c in s)} not applied")
    if any(c < 0 for c in s):
        out.append("NEGATIVE scale (flips normals and bone axes)")
    r = ob.rotation_euler if ob.rotation_mode not in ("QUATERNION", "AXIS_ANGLE") else None
    if r is not None and any(abs(c) > 1e-4 for c in r):
        out.append(f"rotation {tuple(round(c, 4) for c in r)} not applied")
    if ob.rotation_mode == "QUATERNION":
        q = ob.rotation_quaternion
        if abs(q.w - 1) > 1e-4:
            out.append("quaternion rotation not applied")
    return out


report = {"meshes": [], "armatures": {}, "fixed": False}
warnings = []

for ob in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    mods = [m for m in ob.modifiers if m.type == "ARMATURE" and m.object]
    if not mods:
        continue
    arm = mods[0].object
    bones = {b.name: b for b in arm.data.bones}
    deform = {n for n, b in bones.items() if b.use_deform}
    idx_name = {g.index: g.name for g in ob.vertex_groups}
    deform_idx = {i for i, n in idx_name.items() if n in deform}
    stray = sorted(n for n in idx_name.values() if n not in bones)

    me = ob.data
    unweighted, over, unnorm = [], [], []
    bone_hits = {n: 0 for n in deform}
    root_weighted = 0
    for v in me.vertices:
        ws = [(g.group, g.weight) for g in v.groups if g.group in deform_idx and g.weight > 0.0]
        if not ws:
            unweighted.append(v.index)
            continue
        if len(ws) > MAXI:
            over.append(v.index)
        if abs(sum(w for _, w in ws) - 1.0) > 0.01:
            unnorm.append(v.index)
        for gi, w in ws:
            if w >= MINW:
                bone_hits[idx_name[gi]] += 1
                if idx_name[gi].lower() in ROOT_NAMES:
                    root_weighted += 1
    empty_bones = sorted(n for n, c in bone_hits.items() if c == 0 and n.lower() not in ROOT_NAMES)

    info = {
        "mesh": ob.name, "armature": arm.name, "verts": len(me.vertices),
        "deform_bones": len(deform), "unweighted": len(unweighted), "over_influence": len(over),
        "unnormalised": len(unnorm), "stray_groups": stray, "bones_without_weights": empty_bones,
        "root_weighted_verts": root_weighted, "transform_issues": xform_issues(ob),
        "examples": {"unweighted": unweighted[:10], "over_influence": over[:10], "unnormalised": unnorm[:10]},
    }
    report["meshes"].append(info)
    if arm.name not in report["armatures"]:
        report["armatures"][arm.name] = {"bones": len(bones), "deform": len(deform),
                                         "transform_issues": xform_issues(arm)}

    n = ob.name
    if unweighted:
        warnings.append(f"{n}: {len(unweighted)} vertices have NO deform weight (they will stay behind when the rig moves)")
    if over:
        warnings.append(f"{n}: {len(over)} vertices have more than {MAXI} influences (Roblox keeps 4) -> limit + normalise")
    if unnorm:
        warnings.append(f"{n}: {len(unnorm)} vertices' weights don't sum to 1 -> normalise")
    if stray:
        warnings.append(f"{n}: vertex groups with no matching bone: {', '.join(stray[:12])}")
    if empty_bones:
        warnings.append(f"{n}: deform bones that weight nothing: {', '.join(empty_bones[:12])} (paint them or untick Deform)")
    if root_weighted:
        warnings.append(f"{n}: {root_weighted} vertices weighted to the root bone (Roblox: no influences on Root)")
    for t in info["transform_issues"]:
        warnings.append(f"{n}: mesh {t}")

for a, d in report["armatures"].items():
    for t in d["transform_issues"]:
        warnings.append(f"{a}: armature {t}")
    if d["deform"] > 80:
        warnings.append(f"{a}: {d['deform']} deform bones; keep creature rigs in the tens for mobile")

if not report["meshes"]:
    warnings.append("no mesh with an Armature modifier found")

if FIX:
    if not OUT:
        raise SystemExit("--fix needs --out <new .blend path> (the source is never overwritten)")
    out = os.path.abspath(OUT)
    if bpy.data.filepath and os.path.normcase(out) == os.path.normcase(os.path.abspath(bpy.data.filepath)):
        raise SystemExit("--out must differ from the source file")
    for ob in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        mods = [m for m in ob.modifiers if m.type == "ARMATURE" and m.object]
        if not mods:
            continue
        deform = {b.name for b in mods[0].object.data.bones if b.use_deform}
        groups = {g.index: g for g in ob.vertex_groups if g.name in deform}
        for v in ob.data.vertices:
            ws = sorted(((g.group, g.weight) for g in v.groups if g.group in groups), key=lambda t: -t[1])
            if not ws:
                continue
            # Roblox wants no influence on the root: drop it when any other bone holds the vertex
            non_root = [(gi, w) for gi, w in ws if groups[gi].name.lower() not in ROOT_NAMES]
            if non_root:
                ws_keep = non_root
            else:
                ws_keep = ws
            keep = [(gi, w) for gi, w in ws_keep if w >= MINW][:MAXI] or ws_keep[:1]
            total = sum(w for _, w in keep) or 1.0
            keep_ids = {gi for gi, _ in keep}
            for gi, _ in ws:
                if gi not in keep_ids:
                    groups[gi].remove([v.index])
            for gi, w in keep:
                groups[gi].add([v.index], w / total, "REPLACE")
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
    report["fixed"] = True
    report["saved"] = out

print("WEIGHTS_REPORT " + json.dumps(report))
for w in warnings:
    print("WARNING:", w)
print("WEIGHTS_CHECK_DONE", "clean" if not warnings else f"{len(warnings)} warning(s)")
