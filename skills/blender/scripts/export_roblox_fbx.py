"""Export meshes (and optionally a rig and its animation) to an FBX set up for Roblox's 3D Importer.

    blender --background scene.blend --python export_roblox_fbx.py -- --out model.fbx
        [--objects Name1,Name2] [--scale 1.0] [--anim] [--keep-quads] [--keep-vertex-colors]
        [--no-apply-transforms] [--official] [--custom-props]

Modes:
- default (legacy): the settings existing projects were built with (scale "FBX_SCALE_ALL", forward -Z,
  textures not embedded). Keep using it in a project that already uses it; changing mode mid-project
  can change imported size and facing.
- --official: Roblox's documented Blender settings (create.roblox.com/docs/art/modeling/export-requirements
  and /docs/art/blender, checked 2026-11-08): Apply Scalings = FBX Unit Scale, Forward Z / Up Y, Path Mode
  Copy + Embed Textures, custom properties on (needed for FACS dynamic heads). Use for new projects and
  record the choice in the project's CLAUDE.md.
- --custom-props: include custom properties in legacy mode too.

What it does, and why:
- applies modifiers and triangulates, so Roblox shades exactly what was previewed
- applies rotation/scale on unrigged meshes, so the part arrives with the size and facing you built
- drops vertex colours unless asked, because Roblox multiplies them into the surface colour
- exports armatures without leaf bones; animation only with --anim
The source .blend is never saved.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from _common import load_input, mesh_objects, script_args


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?")
    parser.add_argument("--out", required=True)
    parser.add_argument("--objects", default="", help="comma-separated mesh names; default is all meshes")
    parser.add_argument("--scale", type=float, default=1.0, help="extra uniform scale applied on export")
    parser.add_argument("--anim", action="store_true", help="bake and include animation")
    parser.add_argument("--keep-quads", action="store_true")
    parser.add_argument("--keep-vertex-colors", action="store_true")
    parser.add_argument("--no-apply-transforms", action="store_true")
    parser.add_argument("--official", action="store_true", help="Roblox's documented export settings (new projects)")
    parser.add_argument("--custom-props", action="store_true", help="export custom properties (always on with --official)")
    args = parser.parse_args(script_args())

    load_input(args.input)
    names = [n.strip() for n in args.objects.split(",") if n.strip()]
    meshes = mesh_objects(names)
    if not meshes:
        raise SystemExit("No mesh objects to export")

    bpy.ops.object.select_all(action="DESELECT")
    export_set = set(meshes)
    for obj in meshes:
        rigged = any(m.type == "ARMATURE" for m in obj.modifiers)
        # Armatures driving the meshes, and empties parented to them (attachment points), go along.
        for mod in obj.modifiers:
            if mod.type == "ARMATURE" and mod.object:
                export_set.add(mod.object)
        export_set.update(c for c in obj.children if c.type == "EMPTY")

        if not args.keep_vertex_colors:
            while obj.data.color_attributes:
                obj.data.color_attributes.remove(obj.data.color_attributes[0])

        if not args.no_apply_transforms and not rigged:
            # Applying transforms needs single-user mesh data.
            if obj.data.users > 1:
                obj.data = obj.data.copy()
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
            obj.select_set(False)

    for obj in export_set:
        obj.hide_set(False)
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]

    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=out,
        use_selection=True,
        object_types={"MESH", "ARMATURE", "EMPTY"},
        global_scale=args.scale,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS" if args.official else "FBX_SCALE_ALL",
        axis_forward="Z" if args.official else "-Z",
        axis_up="Y",
        use_custom_props=args.official or args.custom_props,
        use_mesh_modifiers=True,
        use_triangles=not args.keep_quads,
        mesh_smooth_type="OFF",
        use_tspace=False,
        add_leaf_bones=False,
        use_armature_deform_only=True,
        bake_anim=args.anim,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        path_mode="COPY",
        embed_textures=args.official,
    )

    print("EXPORT_BEGIN")
    print(out)
    print(f"  mode: {'official' if args.official else 'legacy'}")
    for obj in sorted(export_set, key=lambda o: o.name):
        print(f"  {obj.type:9} {obj.name}")
    print("EXPORT_END")


main()
