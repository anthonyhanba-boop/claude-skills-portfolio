"""
prop_kit.py - clean hard-surface example props for Roblox, built headless in Blender 4.2+/5.x.

    blender -b --factory-startup --python prop_kit.py -- --out C:/abs/dir --prop crate|barrel|locker|console [--seed N] [--no-render]

What it demonstrates (see SKILL.md):
- panel detail made from the mesh itself (inset_region recesses, extrusions, bisect-cut slot grids), no floating greebles
- separate named parts only where real parts exist (door, handle, hinges, brackets, caps, keys)
- Bevel modifier (angle limit, harden normals) + Weighted Normal on smooth-shaded faces -> crisp, clean shading
- every part's origin at the prop's base centre, identity transforms, one material slot per material
- triangle count (evaluated, after modifiers) printed, 3-view preview sheet rendered, .blend saved

Prints PROP_DONE {json} at the end.
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = os.path.abspath(arg("--out", "."))
PROP = arg("--prop", "crate")
SEED = int(arg("--seed", "1"))
RENDER = "--no-render" not in argv
R = random.Random(SEED)
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
COLL = bpy.data.collections.new(f"Prop_{PROP.capitalize()}")
SC.collection.children.link(COLL)


# ------------------------------------------------------------------ materials
def mat(name, color, rough=0.5, metal=0.0, emit=None, emit_str=0.0, wood=False, noise=0.08):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal
    # subtle large-scale value variation + roughness breakup so surfaces don't read as plastic
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    c1 = tuple(color) + (1,)
    c2 = tuple(max(0, c * (1 - noise * 2)) for c in color) + (1,)
    mix.inputs[6].default_value = c1
    mix.inputs[7].default_value = c2
    fac = nz.outputs["Fac"]
    if wood:  # plank grain: stretched bands
        st = nt.nodes.new("ShaderNodeVectorMath")      # stretch noise along the board -> grain streaks
        st.operation = "MULTIPLY"
        st.inputs[1].default_value = (1.5, 1.5, 40.0) if wood == "z" else (1.5, 40.0, 1.5) if wood == "y" else (40.0, 1.5, 1.5)
        nt.links.new(tc.outputs["Object"], st.inputs[0])
        gn = nt.nodes.new("ShaderNodeTexNoise")
        gn.inputs["Scale"].default_value = 9.0
        gn.inputs["Detail"].default_value = 10.0
        gn.inputs["Roughness"].default_value = 0.65
        nt.links.new(st.outputs[0], gn.inputs["Vector"])
        fac = gn.outputs["Fac"]
        mix.inputs[7].default_value = tuple(c * 0.55 for c in color) + (1,)
    nt.links.new(fac, mix.inputs[0])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0, rough - 0.12)
    mr.inputs["To Max"].default_value = min(1, rough + 0.12)
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    if emit:
        b.inputs["Emission Color"].default_value = tuple(emit) + (1,)
        b.inputs["Emission Strength"].default_value = emit_str
    return m


# ------------------------------------------------------------------ mesh helpers
def box(bm, x0, x1, y0, y1, z0, z1):
    M = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1))
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    return list({f for v in r["verts"] for f in v.link_faces})


def faces_facing(faces, n, tol=0.99):
    n = Vector(n).normalized()
    for f in faces:
        f.normal_update()
    return [f for f in faces if f.is_valid and f.normal.dot(n) > tol]


def recess(bm, faces, inset, depth):
    """Inset a face region and push it in (depth>0) or out (depth<0). Returns the moved faces."""
    bmesh.ops.inset_region(bm, faces=faces, thickness=inset, depth=-depth, use_even_offset=True)
    return faces


def cyl(bm, center, r, h, segs=24, axis="Z", r2=None):
    rot = {"Z": Matrix.Identity(4), "X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(math.pi / 2, 4, "X")}[axis]
    M = Matrix.Translation(center) @ rot
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r,
                                radius2=r if r2 is None else r2, depth=h, matrix=M)
    return list({f for v in res["verts"] for f in v.link_faces})


def finish(name, bm, mats, face_mats=None, bevel=0.006, segs=3, angle=30, smooth=True):
    """face_mats: list of (faces, material_index). Origin stays at world origin = prop base centre."""
    if face_mats:
        for fs, mi in face_mats:
            for f in fs:
                if f.is_valid:
                    f.material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    if bevel:
        bv = ob.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = segs
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(angle)
        bv.profile = 0.6
        bv.harden_normals = True
        bv.use_clamp_overlap = True
        bv.miter_outer = "MITER_ARC"
    wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.mode = "FACE_AREA"
    wn.keep_sharp = True
    wn.weight = 50
    return ob


# ------------------------------------------------------------------ props
def build_crate():
    """Wooden shipping crate (~1.0 x 0.8 x 0.7 m, about 3.6 x 2.9 x 2.5 studs): framed panels + steel corner angles."""
    wood = mat("Wood_Panel", (0.30, 0.18, 0.09), rough=0.75, wood="z")
    frame = mat("Wood_Frame", (0.20, 0.12, 0.065), rough=0.7, wood="z")
    steel = mat("Steel_Painted", (0.12, 0.13, 0.13), rough=0.45, metal=0.7)
    W, D, H = 1.0, 0.8, 0.7
    bm = bmesh.new()
    allf = box(bm, -W / 2, W / 2, -D / 2, D / 2, 0, H)
    panels = []
    for n in ((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1)):
        f = faces_facing(bm.faces, n)
        recess(bm, f, 0.075, 0.022)            # frame border 7.5 cm, panel 2.2 cm deep
        panels += f
    frame_faces = [f for f in bm.faces if f not in panels]
    # board joints: the recessed panels are 3 horizontal boards; cut two thin grooves through them
    zs = [0.075 + (H - 0.15) * k / 3 for k in (1, 2)]
    for z in zs:
        for dz in (-0.004, 0.004):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z + dz), plane_no=(0, 0, 1))
    panels = [f for f in bm.faces if f.is_valid and abs(f.normal.z) < 0.1 and
              (abs(abs(f.calc_center_median().x) - (W / 2 - 0.022)) < 1e-3 or abs(abs(f.calc_center_median().y) - (D / 2 - 0.022)) < 1e-3)]
    panels += faces_facing([f for f in bm.faces if f.is_valid], (0, 0, 1))
    panels = [f for f in panels if f.calc_center_median().z < H - 0.01 or abs(f.calc_center_median().x) < W / 2 - 0.07]
    grooves = [f for f in panels if abs(f.normal.z) < 0.1 and any(abs(f.calc_center_median().z - z) < 0.004 for z in zs)]
    for f in grooves:
        recess(bm, [f], 0.0, 0.006)
    frame_faces = [f for f in bm.faces if f.is_valid and f not in panels]
    body = finish("Crate_Body", bm, [frame, wood], [(frame_faces, 0), (panels, 1)], bevel=0.006)
    # steel corner angles on the 4 vertical edges + 4 top corners (where the frame joints need holding)
    bm = bmesh.new()
    t, a = 0.006, 0.09
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * W / 2, sy * D / 2
            # L angle: two thin plates hugging the corner, slightly proud of the frame
            box(bm, min(x, x - sx * a), max(x, x - sx * a), min(y, y + sy * t), max(y, y + sy * t), 0.02, H - 0.02)
            box(bm, min(x, x + sx * t), max(x, x + sx * t), min(y, y - sy * a), max(y, y - sy * a), 0.02, H - 0.02)
            for z in (0.12, H / 2, H - 0.12):   # carriage bolts through the angle into the frame
                cyl(bm, Vector((x - sx * a * 0.55, y + sy * (t + 0.004), z)), 0.011, 0.008, 8, "Y", r2=0.008)
                cyl(bm, Vector((x + sx * (t + 0.004), y - sy * a * 0.55, z)), 0.011, 0.008, 8, "X", r2=0.008)
    angles = finish("Crate_CornerAngles", bm, [steel], bevel=0.0015, segs=1)
    return [body, angles]


def lathe(bm, profile, segs):
    """Spin an (r, z) profile around Z. Open ends are filled and returned as cap faces."""
    verts = [bm.verts.new((r, 0, z)) for r, z in profile]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=segs,
                   use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    boundary = [e for e in bm.edges if e.is_boundary]
    res = bmesh.ops.holes_fill(bm, edges=boundary, sides=0)
    return res["faces"]


def build_barrel():
    """Steel drum (0.58 m dia x 0.88 m, ~2 x 3.1 studs): rolled chimes, two rolling hoops, recessed lid, bung caps."""
    paint = mat("Drum_Paint", (0.36, 0.09, 0.05), rough=0.42, metal=0.55)
    dark = mat("Drum_Fittings", (0.14, 0.14, 0.13), rough=0.4, metal=0.85)
    R0 = 0.287
    hoop = lambda z: [(R0, z - 0.016), (R0 + 0.007, z - 0.008), (R0 + 0.010, z), (R0 + 0.007, z + 0.008), (R0, z + 0.016)]
    prof = ([(0.262, 0.0), (0.291, 0.0), (0.296, 0.012), (0.291, 0.026), (R0, 0.034)] + hoop(0.30) + hoop(0.58)
            + [(R0, 0.846), (0.291, 0.854), (0.296, 0.868), (0.291, 0.88), (0.276, 0.88), (0.271, 0.871), (0.268, 0.86)])
    bm = bmesh.new()
    caps = lathe(bm, prof, 40)
    top = [f for f in caps if f.calc_center_median().z > 0.5]
    # lid: two embossed rings stamped into the steel (real drum lids have them for stiffness)
    recess(bm, top, 0.035, -0.004)
    recess(bm, top, 0.02, 0.006)
    body = finish("Drum_Shell", bm, [paint], bevel=0.003, segs=2, angle=40)
    bm = bmesh.new()
    for (x, y, r) in ((0.15, 0.0, 0.032), (-0.17, 0.05, 0.022)):     # 2" and 3/4" bungs
        fs = cyl(bm, Vector((x, y, 0.858 + 0.009)), r, 0.018, 20)
        tf = faces_facing(fs, (0, 0, 1))
        recess(bm, tf, r * 0.35, 0.004)                                  # wrench recess
    caps_ob = finish("Drum_Bungs", bm, [dark], bevel=0.002, segs=2)
    return [body, caps_ob]


def build_locker():
    """Steel locker (0.45 x 0.5 x 1.8 m, ~1.6 x 1.8 x 6.4 studs): recessed door in a frame, stamped vents, handle, hinges, plinth."""
    paint = mat("Locker_Paint", (0.20, 0.30, 0.30), rough=0.38, metal=0.6)
    dark = mat("Locker_Dark", (0.06, 0.065, 0.07), rough=0.5, metal=0.4)
    chrome = mat("Locker_Handle", (0.55, 0.55, 0.55), rough=0.25, metal=1.0)
    label = mat("Locker_Label", (0.78, 0.76, 0.68), rough=0.6)
    W, D, H, PL = 0.45, 0.50, 1.80, 0.07
    bm = bmesh.new()
    box(bm, -W / 2, W / 2, -D / 2, D / 2, PL, H)
    front = faces_facing(bm.faces, (0, -1, 0))
    recess(bm, front, 0.022, 0.03)                      # door opening: 2.2 cm frame, 3 cm deep
    opening = front
    plinth = box(bm, -W / 2 + 0.025, W / 2 - 0.025, -D / 2 + 0.03, D / 2 - 0.02, 0, PL + 0.001)
    body = finish("Locker_Body", bm, [paint, dark], [(opening, 1), (plinth, 1)], bevel=0.004)
    # door: separate part (it really is one), 3 mm gap all round
    g = 0.003
    dx0, dx1 = -W / 2 + 0.022 + g, W / 2 - 0.022 - g
    dz0, dz1 = PL + 0.022 + g, H - 0.022 - g
    dy1 = -D / 2 + 0.03 - 0.002
    bm = bmesh.new()
    box(bm, dx0, dx1, dy1 - 0.02, dy1, dz0, dz1)
    # cut slot grids with clean loop cuts, then stamp the slots inward
    zs_top = [dz1 - 0.10 - i * 0.03 for i in range(4)]
    zs_bot = [dz0 + 0.10 + i * 0.03 for i in range(4)]
    cuts_z = sorted({z + s for z in zs_top + zs_bot for s in (-0.006, 0.006)} | {1.30, 1.36})
    cuts_x = [dx0 + 0.06, dx1 - 0.06, -0.08, 0.08]
    for z in cuts_z:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for x in cuts_x:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    fr = faces_facing(bm.faces, (0, -1, 0))
    slots, labelf = [], []
    for f in fr:
        c = f.calc_center_median()
        if dx0 + 0.06 < c.x < dx1 - 0.06 and any(abs(c.z - z) < 0.006 for z in zs_top + zs_bot):
            slots.append(f)
        elif -0.08 < c.x < 0.08 and 1.30 < c.z < 1.36:
            labelf.append(f)
    for f in slots:
        recess(bm, [f], 0.002, 0.008)
    recess(bm, labelf, 0.004, 0.003)
    door = finish("Locker_Door", bm, [paint, dark, label], [(slots, 1), (labelf, 2)], bevel=0.0025, angle=35)
    # handle with two standoffs, and three hinge knuckles on the left edge
    bm = bmesh.new()
    hx, hy = dx1 - 0.05, dy1 - 0.02
    for z in (0.92, 1.10):
        cyl(bm, Vector((hx, hy - 0.016, z)), 0.009, 0.032, 12, "Y")
    cyl(bm, Vector((hx, hy - 0.036, 1.01)), 0.011, 0.24, 16, "Z")
    handle = finish("Locker_Handle", bm, [chrome], bevel=0.0015, segs=2)
    bm = bmesh.new()
    for z in (dz0 + 0.18, (dz0 + dz1) / 2, dz1 - 0.18):
        cyl(bm, Vector((-W / 2 + 0.022, dy1 - 0.006, z)), 0.009, 0.07, 14, "Z")
    hinges = finish("Locker_Hinges", bm, [dark], bevel=0.0015, segs=2)
    return [body, door, handle, hinges]


def build_console():
    """Control console (0.9 W x 0.6 D x 1.35 H m): lectern profile, recessed screen in a bezel, key tray, kick recess, side service panel."""
    paint = mat("Console_Paint", (0.23, 0.27, 0.29), rough=0.45, metal=0.35)
    dark = mat("Console_Dark", (0.05, 0.055, 0.06), rough=0.55, metal=0.3)
    screen = mat("Console_Screen", (0.005, 0.01, 0.01), rough=0.08, emit=(0.15, 0.6, 0.42), emit_str=0.45)
    keyc = mat("Console_Keys", (0.42, 0.41, 0.37), rough=0.55)
    keya = mat("Console_KeyAccent", (0.55, 0.12, 0.06), rough=0.5, emit=(1.0, 0.3, 0.1), emit_str=0.6)
    Wd = 0.9
    prof = [(-0.25, 0.0), (0.28, 0.0), (0.28, 1.35), (0.06, 1.35), (0.0, 0.88),
            (-0.33, 0.80), (-0.33, 0.10), (-0.25, 0.08)]   # (y, z) side profile
    bm = bmesh.new()
    vs = [bm.verts.new((-Wd / 2, y, z)) for y, z in prof]
    f0 = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f0])
    bmesh.ops.translate(bm, vec=(Wd, 0, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.normal_update()

    def face_near(y, z):
        return min(bm.faces, key=lambda f: (f.calc_center_median() - Vector((0, y, z))).length)
    scr = [face_near(0.03, 1.115)]
    deck = [face_near(-0.165, 0.84)]
    kick = [face_near(-0.29, 0.04)]
    sides = faces_facing(bm.faces, (1, 0, 0)) + faces_facing(bm.faces, (-1, 0, 0))
    recess(bm, scr, 0.05, 0.004)           # bezel lip
    recess(bm, scr, 0.012, 0.018)          # glass sits 1.8 cm behind the bezel
    recess(bm, deck, 0.045, 0.014)         # key tray
    for f in sides:                        # removable service panel on each side
        recess(bm, [f], 0.06, 0.008)
    # back: service panel with a stamped vent grille over the electronics (heat leaves at the top)
    back = faces_facing(bm.faces, (0, 1, 0))
    recess(bm, back, 0.05, 0.006)
    rows = [1.00 + i * 0.045 for i in range(5)]
    g = back + [e for f in back for e in f.edges] + list({v for f in back for v in f.verts})
    for z in rows:
        for dz in (-0.009, 0.009):
            r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, z + dz), plane_no=(0, 0, 1))
            g = list({*g, *r["geom"]})
            g = [e for e in g if e.is_valid]
    for x in (-0.30, 0.30):
        r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
        g = [e for e in {*g, *r["geom"]} if e.is_valid]
    vents = [f for f in faces_facing([f for f in bm.faces if f.is_valid], (0, 1, 0))
             if abs(f.calc_center_median().x) < 0.30 and any(abs(f.calc_center_median().z - z) < 0.009 for z in rows)]
    for f in vents:
        recess(bm, [f], 0.003, 0.012)
    body = finish("Console_Body", bm, [paint, dark, screen], [(scr, 2), (deck, 1), (kick, 1), (vents, 1)], bevel=0.005)
    # keys seated in the tray: 3 rows x 8, plus a row of 3 accent buttons
    bm = bmesh.new()
    a = Vector((0, -0.33, 0.80)); b = Vector((0, 0.0, 0.88))
    u = (b - a).normalized(); n = Vector((0, -u.z, u.y))     # deck tangent and normal
    tray_depth = 0.014
    acc_faces = []
    for row in range(4):
        cols = 8 if row < 3 else 3
        for c in range(cols):
            x = -0.30 + c * (0.6 / 7) if row < 3 else -0.12 + c * 0.12
            t = 0.09 + row * 0.055
            p = a + u * t + n * (-tray_depth)
            M = Matrix((Vector((1, 0, 0)), u, n)).transposed().to_4x4()
            sz = (0.055, 0.04, 0.016) if row < 3 else (0.07, 0.04, 0.02)
            T = Matrix.Translation(p + n * sz[2] / 2 + Vector((x, 0, 0))) @ M @ Matrix.Diagonal((*sz, 1))
            r = bmesh.ops.create_cube(bm, size=1.0, matrix=T)
            fs = list({f for v in r["verts"] for f in v.link_faces})
            if row == 3:
                acc_faces += fs
    keys = finish("Console_Keys", bm, [keyc, keya], [(acc_faces, 1)], bevel=0.003, segs=2)
    return [body, keys]


BUILD = {"crate": build_crate, "barrel": build_barrel, "locker": build_locker, "console": build_console}
parts = BUILD[PROP]()

# ------------------------------------------------------------------ checks
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
tris, per = 0, {}
for ob in parts:
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    per[ob.name] = len(me.loop_triangles)
    tris += per[ob.name]
    ob.evaluated_get(dg).to_mesh_clear()
    assert tuple(ob.location) == (0, 0, 0) and tuple(ob.scale) == (1, 1, 1), ob.name
mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
for ob in parts:
    for c in ob.bound_box:
        w = ob.matrix_world @ Vector(c)
        mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
size = maxs - mins
print(f"TRIS {PROP}: total={tris:,} per_part={per}")
print(f"SIZE {PROP}: {size.x:.3f} x {size.y:.3f} x {size.z:.3f} m  = {size.x/0.28:.1f} x {size.y/0.28:.1f} x {size.z/0.28:.1f} studs (1 stud = 0.28 m)")

# ------------------------------------------------------------------ preview render (3 views -> one sheet)
sheet = None
if RENDER:
    SC.render.engine = "CYCLES"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA", "HIP", "METAL"):
            try:
                pr.compute_device_type = t; pr.get_devices()
                if any(d.type == t for d in pr.devices):
                    for d in pr.devices: d.use = d.type == t
                    SC.cycles.device = "GPU"; break
            except Exception:
                continue
    except Exception:
        pass
    SC.cycles.samples = 64
    SC.cycles.use_denoising = True
    SC.render.resolution_x = SC.render.resolution_y = 640
    SC.view_settings.view_transform = "AgX"
    try:
        SC.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    w = bpy.data.worlds.new("W"); SC.world = w
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.33, 0.35, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.2
    fl = bpy.data.meshes.new("Floor"); fb = bmesh.new()
    bmesh.ops.create_grid(fb, x_segments=1, y_segments=1, size=6); fb.to_mesh(fl); fb.free()
    fo = bpy.data.objects.new("Floor", fl); SC.collection.objects.link(fo)
    fo.data.materials.append(mat("Floor", (0.18, 0.18, 0.19), rough=0.8, noise=0.02))
    ctr = (mins + maxs) / 2
    rad = size.length / 2
    for nm, loc, e, s in (("Key", (-2.5, -3.0, 3.2), 420, 3), ("Fill", (3.0, -1.5, 1.2), 90, 3), ("Rim", (1.0, 3.5, 2.8), 380, 2)):
        L = bpy.data.lights.new(nm, "AREA"); L.energy = e * rad ** 2; L.size = s * rad
        o = bpy.data.objects.new(nm, L); o.location = ctr + Vector(loc) * rad
        o.rotation_euler = (ctr - o.location).to_track_quat("-Z", "Y").to_euler(); SC.collection.objects.link(o)
    cd = bpy.data.cameras.new("Cam"); cd.lens = 60
    cam = bpy.data.objects.new("Cam", cd); SC.collection.objects.link(cam); SC.camera = cam
    files = []
    for i, (az, el) in enumerate(((-35, 18), (35, 12), (150, 30))):
        d = rad / math.tan(math.atan(18 / 60)) * 1.05
        v = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        cam.location = ctr + v * d
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        fp = os.path.join(OUT, f"{PROP}_view{i}.png")
        SC.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        files.append(fp)
    # stitch the three views side by side (Blender's numpy, no Pillow needed)
    import numpy as np
    imgs = [bpy.data.images.load(f) for f in files]
    arr = [np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4) for im in imgs]
    big = np.concatenate(arr, axis=1)
    out = bpy.data.images.new("sheet", big.shape[1], big.shape[0], alpha=True)
    out.pixels = big.ravel()
    sheet = os.path.join(OUT, f"{PROP}_sheet.png")
    out.filepath_raw = sheet; out.file_format = "PNG"; out.save()

blend = os.path.join(OUT, f"{PROP}.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("PROP_DONE " + json.dumps({"prop": PROP, "tris": tris, "parts": per, "sheet": sheet, "blend": blend}))
