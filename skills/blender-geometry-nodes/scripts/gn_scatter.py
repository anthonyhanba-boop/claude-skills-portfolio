"""
gn_scatter.py - build a Geometry Nodes scatter from Python (Blender 4.2+ / 5.x), optionally realize it into a
real mesh for export (Roblox and other engines need real geometry, not GN instances).

  blender -b scene.blend --python gn_scatter.py -- --target Ground --instance Rock \
      [--density 4] [--seed 0] [--scale-min 0.6] [--scale-max 1.4] [--tilt 8] [--align] \
      [--mask VertexGroupName] [--apply] [--only-instances] [--save C:/abs/out.blend]

- density   : points per square metre (Random mode), multiplied by --mask vertex-group weight if given.
- tilt      : random X/Y tilt in degrees (full random Z spin is always on).
- align     : instances follow the surface normal (rocks on slopes); off = upright (trees, posts).
- apply     : adds Realize Instances, evaluates, and writes a NEW object "<target>_Scatter" with real geometry.
              The original keeps its live modifier unless --apply is given; with --apply the modifier is removed.
- only-instances: the realized result excludes the target surface (export debris separately).
Prints SCATTER STATS with point/instance and triangle counts. Saves only when --save is given.
"""
import bpy, sys, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--target", required=True)
ap.add_argument("--instance", required=True)
ap.add_argument("--density", type=float, default=4.0)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--scale-min", type=float, default=0.7)
ap.add_argument("--scale-max", type=float, default=1.3)
ap.add_argument("--tilt", type=float, default=6.0)
ap.add_argument("--align", action="store_true")
ap.add_argument("--mask")
ap.add_argument("--apply", action="store_true")
ap.add_argument("--only-instances", action="store_true")
ap.add_argument("--save")
a = ap.parse_args(argv)

tgt = bpy.data.objects.get(a.target)
inst = bpy.data.objects.get(a.instance)
if not tgt or tgt.type != "MESH" or not inst:
    print("SCATTER ERROR: target must be a mesh object and instance must exist")
    sys.exit(1)
if a.mask and a.mask not in tgt.vertex_groups:
    print(f"SCATTER ERROR: vertex group '{a.mask}' not on {tgt.name}")
    sys.exit(1)


def sock(node, name, out=False, kind=None):
    """Find a socket by name (and type) among ENABLED sockets - several GN nodes have
    same-named sockets that are only enabled for one mode/data type."""
    socks = node.outputs if out else node.inputs
    for s in socks:
        if s.name == name and s.enabled and (kind is None or s.type == kind):
            return s
    raise KeyError(f"{node.bl_idname}: no enabled socket '{name}' ({kind}); have "
                   f"{[(s.name, s.type, s.enabled) for s in socks]}")


ng = bpy.data.node_groups.new(f"Scatter_{inst.name}", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
N, L = ng.nodes, ng.links
gi = N.new("NodeGroupInput")
go = N.new("NodeGroupOutput")

dist = N.new("GeometryNodeDistributePointsOnFaces")
dist.distribute_method = "RANDOM"
L.new(gi.outputs[0], sock(dist, "Mesh"))
sock(dist, "Seed").default_value = a.seed
if a.mask:
    na = N.new("GeometryNodeInputNamedAttribute")
    na.data_type = "FLOAT"
    sock(na, "Name").default_value = a.mask
    mul = N.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[0].default_value = a.density
    L.new(sock(na, "Attribute", out=True, kind="VALUE"), mul.inputs[1])
    L.new(mul.outputs[0], sock(dist, "Density"))
else:
    sock(dist, "Density").default_value = a.density

oi = N.new("GeometryNodeObjectInfo")
oi.transform_space = "ORIGINAL"
sock(oi, "Object").default_value = inst
try:
    sock(oi, "As Instance").default_value = True
except KeyError:
    pass

iop = N.new("GeometryNodeInstanceOnPoints")
L.new(sock(dist, "Points", out=True), sock(iop, "Points"))
L.new(sock(oi, "Geometry", out=True), sock(iop, "Instance"))
if a.align:
    L.new(sock(dist, "Rotation", out=True), sock(iop, "Rotation"))

rs = N.new("FunctionNodeRandomValue")
rs.data_type = "FLOAT"
sock(rs, "Min", kind="VALUE").default_value = a.scale_min
sock(rs, "Max", kind="VALUE").default_value = a.scale_max
sock(rs, "Seed", kind="INT").default_value = a.seed + 1
L.new(sock(rs, "Value", out=True, kind="VALUE"), sock(iop, "Scale"))

rr = N.new("FunctionNodeRandomValue")
rr.data_type = "FLOAT_VECTOR"
t = math.radians(a.tilt)
sock(rr, "Min", kind="VECTOR").default_value = (-t, -t, 0.0)
sock(rr, "Max", kind="VECTOR").default_value = (t, t, 2 * math.pi)
sock(rr, "Seed", kind="INT").default_value = a.seed + 2
rot = N.new("GeometryNodeRotateInstances")
L.new(sock(iop, "Instances", out=True), sock(rot, "Instances"))
L.new(sock(rr, "Value", out=True, kind="VECTOR"), sock(rot, "Rotation"))
try:
    sock(rot, "Local Space").default_value = True
except KeyError:
    pass

join = N.new("GeometryNodeJoinGeometry")
if not (a.apply and a.only_instances):
    L.new(gi.outputs[0], sock(join, "Geometry"))
L.new(sock(rot, "Instances", out=True), sock(join, "Geometry"))
last = sock(join, "Geometry", out=True)
if a.apply:
    real = N.new("GeometryNodeRealizeInstances")
    L.new(last, sock(real, "Geometry"))
    last = sock(real, "Geometry", out=True)
L.new(last, go.inputs[0])

mod = tgt.modifiers.new("GN_Scatter", "NODES")
mod.node_group = ng

dg = bpy.context.evaluated_depsgraph_get()
ev = tgt.evaluated_get(dg)
pts = 0
for i in dg.object_instances:
    if i.is_instance and i.parent and i.parent.original == tgt:
        pts += 1
result = tgt
if a.apply:
    me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    me.name = f"{tgt.name}_Scatter"
    result = bpy.data.objects.new(me.name, me)
    result.matrix_world = tgt.matrix_world
    (tgt.users_collection[0] if tgt.users_collection else bpy.context.scene.collection).objects.link(result)
    tgt.modifiers.remove(mod)
    dg = bpy.context.evaluated_depsgraph_get()
me_eval = result.evaluated_get(dg).to_mesh()
me_eval.calc_loop_triangles()
tris = len(me_eval.loop_triangles)
result.evaluated_get(dg).to_mesh_clear()
inst_tris = 0
if inst.type == "MESH":
    m2 = inst.evaluated_get(dg).to_mesh()
    m2.calc_loop_triangles()
    inst_tris = len(m2.loop_triangles)
    inst.evaluated_get(dg).to_mesh_clear()
print(f"SCATTER STATS object={result.name} instances_live={pts} triangles={tris:,} "
      f"(instance mesh {inst_tris} tris) applied={a.apply}")
if tris > 20000 and a.apply:
    print("SCATTER WARNING: over Roblox's 20,000-triangle per-mesh limit - lower density, use a lighter "
          "instance, or split into chunks (see roblox-specs.md)")
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=a.save)
    print("SAVED", a.save)
