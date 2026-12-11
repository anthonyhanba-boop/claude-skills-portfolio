"""
facs_scaffold.py - lay out (or check) a FACS pose timeline for a Roblox dynamic head.

Roblox (Creator Docs, checked 2026-11-08): every face pose is a keyframe on the timeline, and the pose
names are mapped in the Custom Properties of Head_Geo; Studio builds FaceControls from that on import.
The docs don't print the exact property key format, so the format below is a MARKED CONSTANT.
Confirm it against https://create.roblox.com/docs/avatar/dynamic-heads (or Roblox's sample head file)
before you rely on an import, and change the constants if they differ.

Create (frame 0 = neutral, frames 1..N = one pose each, every pose starts as a copy of neutral):
  blender -b head.blend --python facs_scaffold.py -- --head Head_Geo [--armature Rig] [--root-bone DynamicHead]
          [--extra Name1,Name2] --out C:/abs/head_facs.blend
Check an existing setup (works even if your property format differs: it reports what it finds):
  blender -b head_facs.blend --python facs_scaffold.py -- --check --head Head_Geo

The check reports: missing required poses, duplicate pose names, frames mapped twice, mapped frames with no
key on the face bones, keys on unmapped frames, a frame 0 that is not neutral, and poses still identical
to neutral (not authored yet). It prints "FACS_REPORT {json}" plus WARNING lines.
"""
import bpy, sys, json, os

# ---------------------------------------------------------------- VERIFY THESE AGAINST THE ROBLOX DOCS
PROP_FMT = "Frame{}"            # String custom property on Head_Geo per posed frame: Frame1 = "JawDrop" (verified 2026-11-08,
                                # create.roblox.com/docs/art/characters/facial-animation/create-basic-heads). Combination
                                # poses join base names with "_", e.g. Funneler_JawDrop_Pucker.
NEUTRAL = None                  # frame 0 is the neutral pose and is NOT mapped (mapping it / empty strings fail import)
ROOT_PROP = "RootFaceJoint"     # value = name of the face root joint that parents all face joints, e.g. "DynamicHead" (verified)
# ----------------------------------------------------------------------------------------------------

REQUIRED = ["EyesLookDown", "LeftEyeClosed", "RightEyeClosed", "JawDrop", "Pucker",
            "LeftLipCornerPuller", "RightLipCornerPuller", "ChinRaiser", "ChinRaiserUpperLip",
            "LeftCheekRaiser", "RightCheekRaiser", "LeftInnerBrowRaiser", "RightInnerBrowRaiser",
            "LeftLipCornerDown", "RightLipCornerDown", "LeftLowerLipDepressor", "RightLowerLipDepressor"]
# Validation combos from the dynamic-heads spec (use them as test frames after authoring)
COMBOS = {
    "blink_left": {"LeftEyeClosed": 1, "EyesLookDown": 1},
    "blink_right": {"RightEyeClosed": 1, "EyesLookDown": 1},
    "mouth_open": {"JawDrop": 1},
    "happy": {"Pucker": 1, "LeftLipCornerPuller": 1, "RightLipCornerPuller": 1},
    "sad": {"ChinRaiser": 1, "ChinRaiserUpperLip": 1, "LeftCheekRaiser": 0.85, "RightCheekRaiser": 0.85,
            "LeftInnerBrowRaiser": 1, "RightInnerBrowRaiser": 1, "LeftLipCornerDown": 1,
            "RightLipCornerDown": 1, "LeftLowerLipDepressor": 1, "RightLowerLipDepressor": 1},
}

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d


HEAD = opt("--head", "Head_Geo")
CHECK = "--check" in argv
OUT = opt("--out")
EXTRA = [s for s in (opt("--extra", "") or "").split(",") if s]
EPS = 1e-4

head = bpy.data.objects.get(HEAD)
if not head:
    raise SystemExit(f"no object named {HEAD}")
arm = bpy.data.objects.get(opt("--armature", "")) if opt("--armature") else None
if arm is None:
    for m in head.modifiers:
        if m.type == "ARMATURE" and m.object:
            arm = m.object
            break
if arm is None and head.parent and head.parent.type == "ARMATURE":
    arm = head.parent
if arm is None:
    raise SystemExit("no armature found (use --armature)")


def fcurves(action):
    """Blender 4.4+ slotted actions and the legacy API."""
    if hasattr(action, "layers") and len(action.layers):
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", []):
                    out.extend(cb.fcurves)
        return out
    return list(getattr(action, "fcurves", []))


def pose_snapshot():
    return {pb.name: [round(x, 5) for row in pb.matrix_basis for x in row] for pb in arm.pose.bones}


def is_rest(snap):
    ident = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    return all(all(abs(a - b) < EPS for a, b in zip(v, ident)) for v in snap.values())


def read_mapping():
    m, raw = {}, {}
    for k in head.keys():
        v = head[k]
        if isinstance(v, str):
            raw[k] = v
            digits = "".join(ch for ch in k if ch.isdigit())
            if digits and k.replace(digits, "{}") == PROP_FMT:
                m.setdefault(int(digits), []).append(v)
    return m, raw


report, warns = {"head": head.name, "armature": arm.name}, []

if not CHECK:
    if not OUT:
        raise SystemExit("--out <new .blend> is required (the source file is never overwritten)")
    if bpy.data.filepath and os.path.normcase(os.path.abspath(OUT)) == os.path.normcase(bpy.data.filepath):
        raise SystemExit("--out must differ from the source file")
    poses = REQUIRED + [e for e in EXTRA if e not in REQUIRED]
    sc = bpy.context.scene
    arm.animation_data_create()
    act = bpy.data.actions.new("FACS_Poses")
    arm.animation_data.action = act
    for pb in arm.pose.bones:  # neutral = rest pose
        pb.matrix_basis.identity()
    for f in range(0, len(poses) + 1):
        for pb in arm.pose.bones:
            pb.rotation_mode = "QUATERNION"
            for path in ("location", "rotation_quaternion", "scale"):
                pb.keyframe_insert(path, frame=f, group=pb.name)
    for fc in fcurves(act):  # constant interpolation: each frame is a separate pose, never a blend
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    for k in [k for k in head.keys() if isinstance(head[k], str)]:
        del head[k]
    for i, p in enumerate(poses, 1):
        head[PROP_FMT.format(i)] = p
    root = opt("--root-bone") or next((b.name for b in arm.data.bones if b.parent is None), arm.data.bones[0].name)
    head[ROOT_PROP] = root
    sc.frame_start, sc.frame_end = 0, len(poses)
    sc.render.fps = 30
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), copy=True)
    report.update({"created": len(poses), "frames": f"0-{len(poses)}", "root_face_joint": root,
                   "saved": os.path.abspath(OUT), "next": "pose each frame 1..N on the face bones; frame 0 stays neutral"})
    print("FACS_REPORT " + json.dumps(report))
    print("FACS_SCAFFOLD_DONE")
    raise SystemExit(0)

# ---------------------------------------------------------------- check mode
mapping, raw = read_mapping()
report["property_keys_found"] = sorted(raw)[:40]
if not mapping:
    warns.append(f"no '{PROP_FMT}' properties on {HEAD}. Found string properties: {sorted(raw)[:15]}. "
                 "Either the head is not set up yet or your format differs (edit PROP_FMT)")
names = [n for v in mapping.values() for n in v]
dup_frames = sorted(f for f, v in mapping.items() if len(v) > 1)
dup_names = sorted({n for n in names if names.count(n) > 1})
missing = [r for r in REQUIRED if r not in names]
if dup_frames:
    warns.append(f"frames mapped more than once: {dup_frames}")
if dup_names:
    warns.append(f"pose names used on more than one frame: {dup_names}")
if mapping and missing:
    warns.append(f"missing required FACS poses ({len(missing)}): {', '.join(missing)}")
if 0 in mapping:
    warns.append(f"frame 0 is mapped to {mapping.get(0)} - frame 0 must be the unmapped neutral pose; delete {PROP_FMT.format(0)}")
empty = sorted(f for f, v in mapping.items() if any(not str(x).strip() for x in v))
if empty:
    warns.append(f"empty pose-name strings on frames {empty} - the head will fail import")
if ROOT_PROP not in head.keys():
    warns.append(f"{ROOT_PROP} property not set on {HEAD}")

act = arm.animation_data.action if arm.animation_data else None
keyed = set()
if act is None:
    warns.append(f"armature {arm.name} has no action: poses are not keyframed")
else:
    for fc in fcurves(act):
        keyed.update(int(round(k.co.x)) for k in fc.keyframe_points)
    unkeyed = sorted(f for f in mapping if f not in keyed)
    stray = sorted(f for f in keyed if mapping and f != 0 and f not in mapping)  # frame 0 = neutral, keyed but unmapped
    if unkeyed:
        warns.append(f"mapped frames with no keyframe: {unkeyed}")
    if stray:
        warns.append(f"keyframes on frames with no pose name: {stray}")
    sc = bpy.context.scene
    sc.frame_set(0)
    neutral = pose_snapshot()
    if not is_rest(neutral):
        warns.append("frame 0 is not the rest pose (neutral must match the bind pose)")
    todo = []
    for f in sorted(mapping):
        if f == 0:
            continue
        sc.frame_set(f)
        if is_rest(pose_snapshot()):  # judged against the bind pose, so a broken frame 0 can't hide it
            todo.append(f"{f}:{mapping[f][0]}")
    sc.frame_set(0)
    report["poses_not_authored"] = todo
    if todo:
        warns.append(f"{len(todo)} poses are still identical to neutral (not authored): {', '.join(todo[:8])}"
                     + (" ..." if len(todo) > 8 else "") + ". Validate with these combos after authoring: "
                     + "; ".join(f"{k}={'+'.join(v)}" for k, v in COMBOS.items() if k != "sad") + "; sad=10-pose mix")
report.update({"mapped_frames": len(mapping), "missing_required": missing, "keyed_frames": len(keyed),
               "validation_combos": list(COMBOS)})
print("FACS_REPORT " + json.dumps(report))
for w in warns:
    print("WARNING:", w)
print("FACS_CHECK_DONE", "clean" if not warns else f"{len(warns)} warning(s)")
