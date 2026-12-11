"""
anim_audit.py - pre-export animation QA for Roblox (Blender 4.x / 5.x, headless).

    blender -b file.blend --python anim_audit.py -- [--action NAME] [--armature NAME] [--json out.json]

Per action: frame range, fps, bones keyed, key count, share of LINEAR/CONSTANT keys,
loop check (first vs last pose), root-motion check.
Per skinned mesh: vertices with >4 deform influences, unnormalised weights, unweighted vertices.
Prints plain-language WARN lines, then a JSON summary (also written with --json).
Never modifies or saves the file.
"""
import bpy, sys, json, re
from collections import defaultdict

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else d


ONLY_ACTION = arg("--action")
ONLY_ARM = arg("--armature")
JSON_OUT = arg("--json")
LOOP_TOL = 1e-3      # value difference treated as "same pose"
ROOT_TOL = 0.01      # metres / units of root translation treated as root motion
WEIGHT_TOL = 0.01

warnings = []


def warn(msg):
    warnings.append(msg)
    print("WARN:", msg)


def action_fcurves(act):
    """All F-curves of an action: legacy API (<=4.3) or layered actions (4.4+/5.x)."""
    out = []
    if hasattr(act, "layers") and len(getattr(act, "layers", [])):
        for layer in act.layers:
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", []):
                    out.extend(cb.fcurves)
    if not out and hasattr(act, "fcurves"):
        try:
            out.extend(act.fcurves)
        except Exception:
            pass
    return out


BONE_RE = re.compile(r'pose\.bones\["(.+?)"\]\.(\w+)')

sc = bpy.context.scene
fps = sc.render.fps / (sc.render.fps_base or 1.0)
arms = [o for o in bpy.data.objects if o.type == "ARMATURE" and (not ONLY_ARM or o.name == ONLY_ARM)]
root_bones = set()
deform_bones = set()
for a in arms:
    for b in a.data.bones:
        if b.parent is None:
            root_bones.add(b.name)
        if b.use_deform:
            deform_bones.add(b.name)

report = {"file": bpy.data.filepath, "blender": bpy.app.version_string, "fps": fps,
          "armatures": [a.name for a in arms], "root_bones": sorted(root_bones), "actions": [], "meshes": []}

if abs(fps - 30) > 0.01:
    warn(f"scene fps is {fps:g}; Roblox work is normally authored at 30 fps (timing will differ if exported at another rate)")
if len(arms) == 0:
    warn("no armature found")

for act in bpy.data.actions:
    if ONLY_ACTION and act.name != ONLY_ACTION:
        continue
    fcs = action_fcurves(act)
    f0, f1 = act.frame_range
    keys = 0
    interp = defaultdict(int)
    bones = set()
    loop_bad = []
    root_motion = {}
    obj_motion = False
    for fc in fcs:
        kps = fc.keyframe_points
        keys += len(kps)
        for kp in kps:
            interp[kp.interpolation] += 1
        m = BONE_RE.match(fc.data_path)
        if m:
            bones.add(m.group(1))
        elif fc.data_path in ("location", "rotation_euler", "rotation_quaternion"):
            obj_motion = True
        a, b = fc.evaluate(f0), fc.evaluate(f1)
        if abs(a - b) > LOOP_TOL:
            loop_bad.append(f"{fc.data_path}[{fc.array_index}] {a:.3f}->{b:.3f}")
        if m and m.group(1) in root_bones and m.group(2) == "location" and len(kps):
            vals = [fc.evaluate(f) for f in range(int(f0), int(f1) + 1)]
            span = max(vals) - min(vals)
            if span > ROOT_TOL:
                root_motion[f"{m.group(1)}.loc[{fc.array_index}]"] = round(span, 4)
    total = max(1, sum(interp.values()))
    lin = interp.get("LINEAR", 0) / total
    const = interp.get("CONSTANT", 0) / total
    loops = len(loop_bad) == 0
    is_cycle_name = bool(re.search(r"idle|walk|run|sprint|jog|stalk|chase|loop|cycle|breath", act.name, re.I))
    entry = {"action": act.name, "frame_start": f0, "frame_end": f1,
             "length_s": round((f1 - f0) / fps, 3), "fcurves": len(fcs), "keys": keys,
             "bones_keyed": sorted(bones), "interpolation": dict(interp),
             "linear_share": round(lin, 3), "constant_share": round(const, 3),
             "loops_cleanly": loops, "loop_mismatches": loop_bad[:12],
             "root_motion": root_motion, "object_level_motion": obj_motion,
             # root bones are legitimately non-deform (Roblox: no skin influence on Root)
             "non_deform_bones_keyed": sorted(b for b in bones if deform_bones and b not in deform_bones
                                              and b not in root_bones)}
    report["actions"].append(entry)
    n = act.name
    if keys == 0:
        warn(f"[{n}] has no keyframes")
    if lin > 0.2:
        warn(f"[{n}] {lin:.0%} of keys are LINEAR - reads mechanical unless intentional (use Bezier + easing)")
    if const > 0.2:
        warn(f"[{n}] {const:.0%} of keys are CONSTANT (stepped) - still in blocking?")
    if is_cycle_name and not loops:
        warn(f"[{n}] looks like a cycle but first and last poses differ on {len(loop_bad)} channel(s), e.g. {loop_bad[0]}")
    if is_cycle_name and root_motion:
        warn(f"[{n}] cycle has root translation {root_motion} - in-place cycles should keep the root still (engine moves the character)")
    elif root_motion:
        print(f"INFO: [{n}] root translates {root_motion} - fine for one-shots only if the game code accounts for it")
    if obj_motion:
        warn(f"[{n}] animates the object itself, not bones - Roblox imports bone animation; key the root bone instead")
    if entry["non_deform_bones_keyed"]:
        print(f"INFO: [{n}] keys non-deform (control) bones {entry['non_deform_bones_keyed'][:6]} - bake to deform bones before export")
    if f1 - f0 < 2:
        warn(f"[{n}] is shorter than 2 frames")

for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    mods = [m for m in ob.modifiers if m.type == "ARMATURE" and m.object is not None]
    if not mods:
        continue
    arm = mods[0].object
    dnames = {b.name for b in arm.data.bones if b.use_deform}
    gidx = {g.index: g.name for g in ob.vertex_groups}
    over4 = unnorm = unweighted = root_infl = 0
    worst = 0
    for v in ob.data.vertices:
        ws = [(gidx.get(g.group), g.weight) for g in v.groups]
        ws = [(nm, w) for nm, w in ws if nm in dnames and w > 1e-4]
        c = len(ws)
        worst = max(worst, c)
        if c > 4:
            over4 += 1
        if c == 0:
            unweighted += 1
        elif abs(sum(w for _, w in ws) - 1.0) > WEIGHT_TOL:
            unnorm += 1
        if any(nm in root_bones for nm, _ in ws):
            root_infl += 1
    me = {"mesh": ob.name, "armature": arm.name, "vertices": len(ob.data.vertices),
          "max_influences": worst, "verts_over_4": over4, "verts_unnormalised": unnorm,
          "verts_unweighted": unweighted, "verts_weighted_to_root": root_infl}
    report["meshes"].append(me)
    if over4:
        warn(f"[{ob.name}] {over4} vertices have >4 bone influences (Roblox max 4) - Weights > Limit Total 4, then Normalize All")
    if unnorm:
        warn(f"[{ob.name}] {unnorm} vertices have weights not summing to 1 - Normalize All")
    if unweighted:
        warn(f"[{ob.name}] {unweighted} vertices have no deform weight - they will stay behind when animated")
    if root_infl:
        warn(f"[{ob.name}] {root_infl} vertices are weighted to the root bone - Roblox expects no influence on Root")

report["warnings"] = warnings
report["ok"] = not warnings
print("ANIM_AUDIT_JSON " + json.dumps(report, indent=1))
if JSON_OUT:
    with open(JSON_OUT, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
print(f"ANIM_AUDIT_DONE warnings={len(warnings)}")
