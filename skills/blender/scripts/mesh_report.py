"""Print a JSON health report for every mesh in a file.

    blender --background --python mesh_report.py -- <model.blend|.fbx|.glb|.obj> [--tri-limit 20000]
    blender --background scene.blend --python mesh_report.py --

Counts are taken after modifiers, i.e. what an export would actually contain.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh
import bpy
from _common import load_input, mesh_objects, script_args


def report_object(obj, depsgraph, tri_limit):
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    try:
        mesh.calc_loop_triangles()
        tris = len(mesh.loop_triangles)
        ngons = sum(1 for p in mesh.polygons if p.loop_total > 4)

        bm = bmesh.new()
        bm.from_mesh(mesh)
        non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
        loose_verts = sum(1 for v in bm.verts if not v.link_edges)
        zero_area = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
        bm.free()

        info = {
            "name": obj.name,
            "vertices": len(mesh.vertices),
            "triangles": tris,
            "ngons": ngons,
            "dimensions_m": [round(d, 4) for d in obj.dimensions],
            "location": [round(v, 4) for v in obj.location],
            "scale": [round(v, 4) for v in obj.scale],
            "rotation_deg": [round(v * 57.29578, 2) for v in obj.rotation_euler],
            "uv_layers": [uv.name for uv in mesh.uv_layers],
            "color_attributes": [c.name for c in mesh.color_attributes],
            "materials": [s.material.name if s.material else None for s in obj.material_slots],
            "modifiers": [m.type for m in obj.modifiers],
            "parent": obj.parent.name if obj.parent else None,
            "vertex_groups": len(obj.vertex_groups),
            "non_manifold_edges": non_manifold,
            "loose_vertices": loose_verts,
            "zero_area_faces": zero_area,
        }
    finally:
        eval_obj.to_mesh_clear()

    warnings = []
    if tris > tri_limit:
        warnings.append(f"{tris} triangles exceeds the limit of {tri_limit}")
    if any(abs(s - 1.0) > 1e-4 for s in obj.scale):
        warnings.append("scale is not applied (not 1,1,1)")
    if any(s < 0 for s in obj.scale):
        warnings.append("negative scale flips normals on export")
    if any(abs(r) > 1e-4 for r in obj.rotation_euler):
        warnings.append("rotation is not applied")
    if not info["uv_layers"]:
        warnings.append("no UV map: textures cannot be applied")
    if len(info["uv_layers"]) > 1:
        warnings.append("more than one UV map: only the active one is normally used")
    if info["color_attributes"]:
        warnings.append("has vertex colours: these tint the mesh in Roblox unless removed")
    if len(info["materials"]) > 1:
        warnings.append("multiple materials: a Roblox MeshPart shows one texture set, so this splits or needs baking")
    if ngons:
        warnings.append(f"{ngons} n-gons: triangulation on export may shade unpredictably")
    if non_manifold:
        warnings.append(f"{non_manifold} non-manifold edges (fine for open/flat shapes, a problem for solids)")
    if loose_verts:
        warnings.append(f"{loose_verts} loose vertices")
    if zero_area:
        warnings.append(f"{zero_area} zero-area faces")
    info["warnings"] = warnings
    return info


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", help="model file; omit to use the .blend opened on the command line")
    parser.add_argument("--tri-limit", type=int, default=20000)
    args = parser.parse_args(script_args())

    load_input(args.input)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    objects = [report_object(o, depsgraph, args.tri_limit) for o in mesh_objects()]
    report = {
        "blender_version": bpy.app.version_string,
        "unit_scale": bpy.context.scene.unit_settings.scale_length,
        "mesh_count": len(objects),
        "total_triangles": sum(o["triangles"] for o in objects),
        "armatures": [o.name for o in bpy.context.scene.objects if o.type == "ARMATURE"],
        "empties": [o.name for o in bpy.context.scene.objects if o.type == "EMPTY"],
        "objects": objects,
    }
    print("MESH_REPORT_BEGIN")
    print(json.dumps(report, indent=2))
    print("MESH_REPORT_END")


main()
