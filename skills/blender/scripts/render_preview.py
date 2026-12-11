"""Render quick preview images of a model from several angles so the result can be looked at.

    blender --background --python render_preview.py -- <model.blend|.fbx|.glb|.obj> --out <dir>
        [--views front,side,back,top] [--size 768] [--engine workbench|eevee|cycles]
        [--wire] [--matcap] [--name preview]

Writes <dir>/<name>_<view>.png for each view and prints the paths.
A temporary camera and lights are added; nothing is saved back to the source file.
"""

import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from mathutils import Vector
from _common import load_input, mesh_objects, script_args

# Direction from the model centre to the camera. Blender: -Y is front, +Z is up.
VIEWS = {
    "front": Vector((0.55, -1.0, 0.45)),
    "back": Vector((-0.55, 1.0, 0.45)),
    "side": Vector((1.0, 0.0, 0.15)),
    "left": Vector((-1.0, 0.0, 0.15)),
    "top": Vector((0.0, -0.001, 1.0)),
    "low": Vector((0.6, -1.0, -0.25)),
}


def scene_bounds(objects):
    lo = Vector((math.inf,) * 3)
    hi = Vector((-math.inf,) * 3)
    for obj in objects:
        for corner in obj.bound_box:
            world = obj.matrix_world @ Vector(corner)
            lo = Vector(map(min, lo, world))
            hi = Vector(map(max, hi, world))
    return lo, hi


def set_engine(scene, name):
    ids = {item.identifier for item in type(scene.render).bl_rna.properties["engine"].enum_items}
    if name == "eevee":
        # The identifier has changed between releases; take whichever this build has.
        for candidate in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            if candidate in ids:
                scene.render.engine = candidate
                return
    elif name == "cycles" and "CYCLES" in ids:
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 24
        scene.cycles.device = "CPU"
        return
    scene.render.engine = "BLENDER_WORKBENCH"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?")
    parser.add_argument("--out", required=True)
    parser.add_argument("--views", default="front,back,side,top")
    parser.add_argument("--size", type=int, default=768)
    parser.add_argument("--engine", default="workbench", choices=["workbench", "eevee", "cycles"])
    parser.add_argument("--wire", action="store_true", help="overlay wireframe to judge topology")
    parser.add_argument("--matcap", action="store_true", help="ignore materials, show form only")
    parser.add_argument("--name", default="preview")
    args = parser.parse_args(script_args())

    load_input(args.input)
    scene = bpy.context.scene
    objects = mesh_objects()
    if not objects:
        raise SystemExit("No mesh objects to render")

    lo, hi = scene_bounds(objects)
    centre = (lo + hi) / 2
    radius = max((hi - lo).length / 2, 1e-4)

    set_engine(scene, args.engine)
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    if scene.render.engine == "BLENDER_WORKBENCH":
        shading = scene.display.shading
        shading.light = "MATCAP" if args.matcap else "STUDIO"
        shading.color_type = "SINGLE" if args.matcap else "TEXTURE"
        shading.show_cavity = True
        shading.show_object_outline = True
    else:
        sun = bpy.data.objects.new("PreviewSun", bpy.data.lights.new("PreviewSun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(50), 0, math.radians(30))
        scene.collection.objects.link(sun)
        if scene.world is None:
            scene.world = bpy.data.worlds.new("PreviewWorld")
        scene.world.color = (0.25, 0.25, 0.27)

    if args.wire:
        for obj in objects:
            mod = obj.modifiers.new("PreviewWire", "WIREFRAME")
            mod.use_replace = False
            mod.thickness = radius * 0.004
            mod.use_even_offset = False

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # Distance at which a sphere of `radius` just fits the frame, plus a margin.
    half_fov = min(cam_data.angle_x, cam_data.angle_y) / 2
    distance = radius / math.sin(half_fov) * 1.08
    cam_data.clip_start = distance * 0.01
    cam_data.clip_end = distance * 10

    os.makedirs(args.out, exist_ok=True)
    written = []
    for view in [v.strip() for v in args.views.split(",") if v.strip()]:
        if view not in VIEWS:
            raise SystemExit(f"Unknown view '{view}'. Choose from: {', '.join(VIEWS)}")
        direction = VIEWS[view].normalized()
        cam.location = centre + direction * distance
        cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        path = os.path.join(os.path.abspath(args.out), f"{args.name}_{view}.png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        written.append(path)

    print("PREVIEW_FILES_BEGIN")
    for path in written:
        print(path)
    print("PREVIEW_FILES_END")


main()
