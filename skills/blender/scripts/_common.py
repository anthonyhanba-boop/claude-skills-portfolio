"""Shared helpers for the headless Blender scripts in this folder.

Each script is run as:
    blender --background [file.blend] --python <script>.py -- [script args]
Everything after the bare "--" belongs to the script, not to Blender.
"""

import os
import sys

import bpy


def script_args():
    argv = sys.argv
    return argv[argv.index("--") + 1:] if "--" in argv else []


def _has_op(module, name):
    return hasattr(getattr(bpy.ops, module), name)


def import_file(path):
    """Import a model file into the current scene, picking the operator by extension."""
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise SystemExit(f"Input file not found: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
    elif ext == ".fbx":
        # Newer Blender has a faster native importer; older ones only the add-on.
        if _has_op("wm", "fbx_import"):
            bpy.ops.wm.fbx_import(filepath=path)
        else:
            bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".stl":
        if _has_op("wm", "stl_import"):
            bpy.ops.wm.stl_import(filepath=path)
        else:
            bpy.ops.import_mesh.stl(filepath=path)
    else:
        raise SystemExit(f"Unsupported input format: {ext}")


def empty_scene():
    """Remove every object so an import starts from nothing (no default cube/light/camera)."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def load_input(path):
    """Load `path` if given. A .blend replaces the session; other formats import into an empty scene."""
    if not path:
        return
    if os.path.splitext(path)[1].lower() != ".blend":
        empty_scene()
    import_file(path)


def mesh_objects(names=None):
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if names:
        wanted = set(names)
        missing = wanted - {o.name for o in objs}
        if missing:
            raise SystemExit(f"No mesh object named: {', '.join(sorted(missing))}")
        objs = [o for o in objs if o.name in wanted]
    return objs
