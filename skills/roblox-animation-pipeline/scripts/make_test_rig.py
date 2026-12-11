# Builds a small test rig with deliberate faults to regression-test anim_audit.py:
#   blender -b --factory-startup --python make_test_rig.py -- C:/abs/anim_test.blend
# Expected: Walk -> LINEAR, loop mismatch and root-motion warnings; Body -> 1 vertex >4 influences, 2 unnormalised.
import bpy, bmesh, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30
ad = bpy.data.armatures.new("Rig"); arm = bpy.data.objects.new("Rig", ad); sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
r = ad.edit_bones.new("Root"); r.head=(0,0,0); r.tail=(0,0,0.3)
s = ad.edit_bones.new("Spine"); s.head=(0,0,0.3); s.tail=(0,0,1.2); s.parent=r
h = ad.edit_bones.new("Head"); h.head=(0,0,1.2); h.tail=(0,0,1.8); h.parent=s
bpy.ops.object.mode_set(mode='OBJECT')
ad.bones["Root"].use_deform = False
me = bpy.data.meshes.new("Body"); bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.3, radius2=0.3, depth=1.8,
                      matrix=__import__("mathutils").Matrix.Translation((0,0,0.9)))
bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new("Body", me); sc.collection.objects.link(ob)
for n in ("Spine","Head","Root","X1","X2","X3"): ob.vertex_groups.new(name=n)
for v in me.vertices:
    t = v.co.z/1.8
    ob.vertex_groups["Spine"].add([v.index], 1-t, 'REPLACE')
    ob.vertex_groups["Head"].add([v.index], t, 'REPLACE')
m = ob.modifiers.new("Armature","ARMATURE"); m.object = arm; ob.parent = arm
# deliberate faults: one vertex with 5 deform influences, one unnormalised
for n in ("X1","X2","X3"):
    eb = None
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for n in ("X1","X2","X3"):
    b = ad.edit_bones.new(n); b.head=(0.5,0,1); b.tail=(0.5,0,1.2); b.parent = ad.edit_bones["Spine"]
bpy.ops.object.mode_set(mode='OBJECT')
for n in ("X1","X2","X3"): ob.vertex_groups[n].add([0, 1], 0.1, "REPLACE")
ob.vertex_groups["Spine"].add([1], 0.3, 'REPLACE'); ob.vertex_groups["Head"].add([1], 0.3, 'REPLACE')
arm.animation_data_create()
pb = arm.pose.bones
# Idle loop: bezier, matching ends
a1 = bpy.data.actions.new("Idle_Loop"); arm.animation_data.action = a1
for f, ang in ((1,0.0),(16,0.12),(31,0.0)):
    pb["Spine"].rotation_mode='XYZ'; pb["Spine"].rotation_euler=(ang,0,0)
    pb["Spine"].keyframe_insert("rotation_euler", frame=f)
    pb["Head"].rotation_mode='XYZ'; pb["Head"].rotation_euler=(-ang*0.5,0,0)
    pb["Head"].keyframe_insert("rotation_euler", frame=f+2 if f<31 else f)
a1.use_fake_user = True
# Walk cycle with errors: root motion + mismatched ends + linear keys
a2 = bpy.data.actions.new("Walk"); arm.animation_data.action = a2
for f, y, ang in ((1,0.0,0.0),(11,0.5,0.3),(21,1.0,0.1)):
    pb["Root"].location=(0,y,0); pb["Root"].keyframe_insert("location", frame=f)
    pb["Spine"].rotation_euler=(ang,0,0); pb["Spine"].keyframe_insert("rotation_euler", frame=f)
def iter_fc(act):
    for L in act.layers:
        for st in L.strips:
            for cb in st.channelbags:
                yield from cb.fcurves
for fc in iter_fc(a2):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
a2.use_fake_user = True
# Attack one-shot (non-looping, fine)
a3 = bpy.data.actions.new("Attack"); arm.animation_data.action = a3
for f, ang in ((1,0.0),(10,-0.4),(14,0.6),(30,0.2)):
    pb["Spine"].rotation_euler=(ang,0,0); pb["Spine"].keyframe_insert("rotation_euler", frame=f)
a3.use_fake_user = True
arm.animation_data.action = a1
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out)
