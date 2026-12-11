"""
dio.py - architecture / diorama kit for Blender 5.x (tested on 5.2.2, headless).

Everything is built through bmesh + bpy.data (no operators except the factory reset),
so it runs with `blender -b --factory-startup --python build.py`.

Core idea: a `Parts` builder accumulates many small boxes / slabs / cylinders into ONE mesh
per element (a facade, a roof, a lamp), with a material slot per material and a per-piece
random "tint" attribute the shaders use for brick-by-brick / tile-by-tile colour variation.
Few objects, thousands of real pieces, every edge bevelled.

Coordinates: metres, Z up, building fronts face -Y. The camera usually sits front-left
(-X, -Y, +Z), so the kit details the 'front' and 'left' faces by default.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler

R = random.Random(7)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def seed(s):
    R.seed(s)


def jit(a):
    return R.uniform(-a, a)


# --------------------------------------------------------------------------- scene

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    _MATS.clear()
    return bpy.context.scene


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


# --------------------------------------------------------------------------- materials
_MATS = {}


def _sock(node, name, out=False, kind=None):
    socks = node.outputs if out else node.inputs
    for s in socks:
        if s.name == name and s.enabled and (kind is None or s.type == kind):
            return s
    for s in socks:
        if s.name == name and (kind is None or s.type == kind):
            return s
    raise KeyError(f"{node.bl_idname}.{name}")


def _mixrgb(nt, a, b, fac, blend="MIX"):
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    m.blend_type = blend
    m.clamp_factor = True
    _link(nt, fac, _sock(m, "Factor", kind="VALUE"))
    _link(nt, a, _sock(m, "A", kind="RGBA"))
    _link(nt, b, _sock(m, "B", kind="RGBA"))
    return _sock(m, "Result", out=True, kind="RGBA")


def _link(nt, src, dst):
    """src may be a socket or a constant (float / 3- or 4-tuple)."""
    if isinstance(src, bpy.types.NodeSocket):
        nt.links.new(src, dst)
    elif isinstance(src, (tuple, list)):
        v = tuple(src) + ((1.0,) if len(src) == 3 and len(dst.default_value) == 4 else ())
        dst.default_value = v
    else:
        dst.default_value = src


def _math(nt, op, a, b=0.0, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    _link(nt, a, n.inputs[0])
    _link(nt, b, n.inputs[1])
    return n.outputs[0]


def _maprange(nt, v, a, b, c=0.0, d=1.0):
    n = nt.nodes.new("ShaderNodeMapRange")
    _link(nt, v, n.inputs["Value"])
    n.inputs["From Min"].default_value = a
    n.inputs["From Max"].default_value = b
    n.inputs["To Min"].default_value = c
    n.inputs["To Max"].default_value = d
    return n.outputs["Result"]


def mat(name, base, base2=None, rough=0.75, nscale=3.0, nmix=0.35, tmix=0.0, bump=0.15,
        metal=0.0, pattern=None, ao=0.45, dirt=0.3, emit=None, emit_strength=0.0, p=None, streak=0.0):
    """Procedural PBR material with variation, AO-darkened crevices and ground dirt.

    base/base2: two colours mixed by noise (nmix) and by per-piece tint (tmix).
    pattern: None | 'brick' | 'wood' | 'stripes' | 'glass' | 'leaf'
    p: extra pattern params (dict).
    """
    if name in _MATS:
        return _MATS[name]
    p = p or {}
    base2 = base2 or tuple(c * 0.8 for c in base)
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])

    uv = nt.nodes.new("ShaderNodeTexCoord").outputs["UV"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    tint_n = nt.nodes.new("ShaderNodeAttribute")
    tint_n.attribute_name = "tint"
    tint = tint_n.outputs["Fac"]

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = nscale
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    nfac = noise.outputs["Fac"]

    fac = _math(nt, "ADD", _math(nt, "MULTIPLY", _maprange(nt, nfac, 0.3, 0.7), nmix),
                _math(nt, "MULTIPLY", tint, tmix), clamp=True)
    color = _mixrgb(nt, base, base2, fac)
    height = nfac

    if pattern == "brick":
        br = nt.nodes.new("ShaderNodeTexBrick")
        nt.links.new(uv, br.inputs["Vector"])
        _link(nt, color, br.inputs["Color1"])
        _link(nt, _mixrgb(nt, color, (0.0, 0.0, 0.0, 1.0), 0.25), br.inputs["Color2"])
        br.inputs["Mortar"].default_value = p.get("mortar", (0.55, 0.52, 0.48, 1))
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = p.get("mortar_size", 0.009)
        br.inputs["Brick Width"].default_value = p.get("bw", 0.22)
        br.inputs["Row Height"].default_value = p.get("bh", 0.075)
        br.offset = 0.5
        br.squash = 1.0
        color = br.outputs["Color"]
        height = _math(nt, "SUBTRACT", 1.0, br.outputs["Fac"])
    elif pattern == "wood":
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.inputs["Scale"].default_value = p.get("grain", 6.0)
        wv.inputs["Distortion"].default_value = 6.0
        wv.inputs["Detail"].default_value = 4.0
        nt.links.new(geo.outputs["Position"], wv.inputs["Vector"])
        g = _maprange(nt, wv.outputs["Fac"], 0.0, 1.0, 0.0, 0.35)
        color = _mixrgb(nt, color, (0.0, 0.0, 0.0, 1.0), g)
        height = wv.outputs["Fac"]
    elif pattern == "stripes":
        s = _math(nt, "SINE", _math(nt, "MULTIPLY",
                                    _math(nt, "ADD", sep.outputs["X"], sep.outputs["Y"]),
                                    p.get("freq", 18.0)))
        st = _math(nt, "GREATER_THAN", s, 0.0)
        color = _mixrgb(nt, color, p.get("stripe", (0.85, 0.83, 0.78, 1)), st)
    elif pattern == "leaf":
        color = _mixrgb(nt, color, p.get("sun", (0.55, 0.6, 0.18, 1)),
                        _math(nt, "MULTIPLY", tint, 0.6))

    if pattern == "glass":
        # lit / unlit window chosen per piece by tint
        lit = _math(nt, "GREATER_THAN", tint, p.get("off", 0.35))
        # even glow per window; brightness and warmth vary window-to-window (never blotchy noise)
        flick = _maprange(nt, tint, 0.0, 1.0, 0.7, 1.25)
        lw = nt.nodes.new("ShaderNodeLayerWeight")  # glass dims + reflects at grazing angles
        lw.inputs["Blend"].default_value = 0.35
        facing = _maprange(nt, lw.outputs["Facing"], 0.0, 1.0, 1.0, 0.35)
        strength = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lit, flick), facing),
                         emit_strength or 4.0)
        warm = _mixrgb(nt, emit or (1.0, 0.2, 0.03), p.get("emit2", (1.0, 0.3, 0.06, 1.0)), tint)
        nt.links.new(warm, _sock(bsdf, "Emission Color"))
        nt.links.new(strength, _sock(bsdf, "Emission Strength"))
        _link(nt, base, _sock(bsdf, "Base Color"))
        bsdf.inputs["Roughness"].default_value = 0.08
        bsdf.inputs["Metallic"].default_value = 0.0
        return _MATS.setdefault(name, m)

    # crevice + ground grime
    if ao > 0:
        aon = nt.nodes.new("ShaderNodeAmbientOcclusion")
        aon.inputs["Distance"].default_value = 0.25
        aof = _maprange(nt, aon.outputs["AO"], 0.0, 1.0, 1.0 - ao, 1.0)
        color = _mixrgb(nt, (0.0, 0.0, 0.0, 1.0), color, aof)
    if streak > 0:  # vertical rain/soot streaks: noise stretched along Z
        sc_ = nt.nodes.new("ShaderNodeVectorMath")
        sc_.operation = "MULTIPLY"
        nt.links.new(geo.outputs["Position"], sc_.inputs[0])
        sc_.inputs[1].default_value = (3.0, 3.0, 0.25)
        sn = nt.nodes.new("ShaderNodeTexNoise")
        sn.inputs["Scale"].default_value = 2.5
        sn.inputs["Detail"].default_value = 4.0
        nt.links.new(sc_.outputs[0], sn.inputs["Vector"])
        sf = _maprange(nt, sn.outputs["Fac"], 0.45, 0.75, 1.0, 1.0 - streak)
        color = _mixrgb(nt, (0.0, 0.0, 0.0, 1.0), color, sf)
    if dirt > 0:
        d = _maprange(nt, sep.outputs["Z"], 0.0, 0.9, 1.0 - dirt, 1.0)
        dn = _maprange(nt, nfac, 0.35, 0.65, 0.85, 1.0)
        color = _mixrgb(nt, (0.06, 0.05, 0.04, 1.0), color, _math(nt, "MULTIPLY", d, dn))

    nt.links.new(color, _sock(bsdf, "Base Color"))
    nt.links.new(_maprange(nt, nfac, 0.3, 0.7, max(0.0, rough - 0.12), min(1.0, rough + 0.12)),
                 bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        _link(nt, emit, _sock(bsdf, "Emission Color"))
        _sock(bsdf, "Emission Strength").default_value = emit_strength
    if pattern == "leaf":
        _sock(bsdf, "Subsurface Weight").default_value = 0.0
        tw = _sock(bsdf, "Transmission Weight")
        tw.default_value = 0.0
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(height, bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return _MATS.setdefault(name, m)


def palette(style="victorian"):
    """A coherent material set. Colours are linear-ish albedo; keep them muted (real paint is
    rarely above 0.6). Change the palette, not the shaders, per project."""
    M = {}
    M["plaster"] = mat("Plaster", (0.36, 0.37, 0.33), (0.24, 0.25, 0.22), rough=0.9, nscale=1.6, nmix=0.8, bump=0.3, streak=0.3, ao=0.6)
    M["plaster_warm"] = mat("PlasterWarm", (0.48, 0.44, 0.37), (0.33, 0.30, 0.25), rough=0.9, nscale=1.6, nmix=0.8, bump=0.3, streak=0.3, ao=0.6)
    M["stone"] = mat("Stone", (0.56, 0.55, 0.51), (0.40, 0.39, 0.36), rough=0.85, nscale=4, nmix=0.5, tmix=0.3, bump=0.3, streak=0.25, ao=0.6)
    M["stone_dark"] = mat("StoneDark", (0.30, 0.31, 0.30), (0.22, 0.23, 0.22), rough=0.85, nscale=3, nmix=0.5, tmix=0.3, bump=0.3)
    M["brick"] = mat("Brick", (0.30, 0.13, 0.08), (0.20, 0.09, 0.06), rough=0.9, nscale=8, nmix=0.5, bump=0.5, pattern="brick")
    M["brick_dark"] = mat("BrickDark", (0.17, 0.10, 0.08), (0.11, 0.07, 0.05), rough=0.9, nscale=8, nmix=0.5, bump=0.5, pattern="brick",
                          p={"mortar": (0.32, 0.30, 0.28, 1)})
    M["timber"] = mat("Timber", (0.12, 0.08, 0.06), (0.07, 0.05, 0.04), rough=0.7, nscale=5, nmix=0.4, tmix=0.4, bump=0.3, pattern="wood")
    M["paint_green"] = mat("PaintGreen", (0.13, 0.20, 0.15), (0.09, 0.14, 0.11), rough=0.55, nscale=6, nmix=0.3, tmix=0.2, bump=0.08)
    M["paint_rose"] = mat("PaintRose", (0.40, 0.20, 0.17), (0.30, 0.15, 0.13), rough=0.6, nscale=6, nmix=0.3, tmix=0.2, bump=0.08)
    M["paint_cream"] = mat("PaintCream", (0.62, 0.58, 0.48), (0.50, 0.47, 0.39), rough=0.6, nscale=6, nmix=0.3, tmix=0.2, bump=0.08)
    M["paint_navy"] = mat("PaintNavy", (0.06, 0.08, 0.12), (0.04, 0.05, 0.08), rough=0.55, nscale=6, nmix=0.3, tmix=0.2, bump=0.08)
    M["slate"] = mat("Slate", (0.30, 0.32, 0.36), (0.18, 0.19, 0.22), rough=0.6, nscale=10, nmix=0.25, tmix=0.75, bump=0.2)
    M["slate_warm"] = mat("SlateWarm", (0.44, 0.38, 0.35), (0.30, 0.26, 0.25), rough=0.65, nscale=10, nmix=0.25, tmix=0.75, bump=0.2)
    M["roof_under"] = mat("RoofUnder", (0.05, 0.05, 0.05), rough=0.9, ao=0, dirt=0, bump=0)
    M["glass"] = mat("WindowLit", (0.015, 0.02, 0.03), pattern="glass", emit=(1.0, 0.16, 0.02), emit_strength=1.1, p={"off": 0.55})
    M["glass_shop"] = mat("WindowShop", (0.015, 0.02, 0.03), pattern="glass", emit=(1.0, 0.16, 0.02), emit_strength=1.1, p={"off": -1})
    M["iron"] = mat("Iron", (0.05, 0.06, 0.055), (0.03, 0.035, 0.03), rough=0.45, metal=0.8, nscale=12, bump=0.1, dirt=0.1)
    M["iron_green"] = mat("IronGreen", (0.10, 0.17, 0.13), (0.07, 0.11, 0.09), rough=0.45, metal=0.5, nscale=12, bump=0.1, dirt=0.15)
    M["copper"] = mat("Copper", (0.45, 0.25, 0.16), (0.30, 0.18, 0.12), rough=0.4, metal=0.9, nscale=10, dirt=0.1)
    M["paving"] = mat("Paving", (0.55, 0.50, 0.46), (0.40, 0.37, 0.34), rough=0.85, nscale=5, nmix=0.4, tmix=0.5, bump=0.35, dirt=0.0)
    M["kerb"] = mat("Kerb", (0.62, 0.58, 0.54), (0.46, 0.44, 0.41), rough=0.85, nscale=5, nmix=0.4, tmix=0.4, bump=0.3, dirt=0.0)
    M["plinth"] = mat("Plinth", (0.10, 0.09, 0.09), (0.07, 0.065, 0.06), rough=0.7, nscale=3, bump=0.1, dirt=0, ao=0.2)
    M["awning_blue"] = mat("AwningBlue", (0.10, 0.17, 0.32), rough=0.9, pattern="stripes", bump=0.1, p={"stripe": (0.72, 0.70, 0.64, 1)})
    M["awning_red"] = mat("AwningRed", (0.38, 0.09, 0.07), rough=0.9, pattern="stripes", bump=0.1, p={"stripe": (0.72, 0.70, 0.64, 1)})
    M["wood_light"] = mat("WoodLight", (0.33, 0.21, 0.12), (0.22, 0.14, 0.08), rough=0.7, nscale=5, tmix=0.4, bump=0.2, pattern="wood")
    M["bark"] = mat("Bark", (0.12, 0.10, 0.08), (0.06, 0.05, 0.04), rough=0.95, nscale=12, bump=0.6, dirt=0)
    M["leaf"] = mat("Leaf", (0.13, 0.20, 0.05), (0.06, 0.11, 0.03), rough=0.6, nscale=4, nmix=0.4, tmix=0.5, pattern="leaf", ao=0.6, dirt=0, bump=0.0)
    M["lamp_glow"] = mat("LampGlow", (0.9, 0.7, 0.4), emit=(1.0, 0.62, 0.3), emit_strength=6.0, ao=0, dirt=0, bump=0)
    # posters: the brick node doubles as "lines of print" (ink blocks on paper-coloured mortar)
    M["poster"] = mat("Poster", (0.30, 0.06, 0.05), (0.06, 0.09, 0.16), rough=0.8, nscale=14, nmix=0.1, tmix=1.0, bump=0.02,
                      pattern="brick", p={"mortar": (0.66, 0.6, 0.47, 1), "bw": 0.07, "bh": 0.035, "mortar_size": 0.014}, streak=0.2)
    M["sign"] = mat("SignBoard", (0.55, 0.50, 0.40), (0.40, 0.36, 0.28), rough=0.7, tmix=0.3, bump=0.1)
    return M


# --------------------------------------------------------------------------- builder

class Face:
    """A wall plane: origin at its bottom-left (seen from outside), u = rightward along the
    wall, n = outward normal. Points: O + u*s + Z*z + n*d."""

    def __init__(self, origin, u, n):
        self.O, self.u, self.n = Vector(origin), Vector(u).normalized(), Vector(n).normalized()

    def p(self, s, z, d=0.0):
        return self.O + self.u * s + Z * z + self.n * d

    def rot(self):
        return Matrix((self.u, self.n, Z)).transposed().to_4x4()


class Parts:
    """Accumulates geometry for one object. Each add_* call is one 'piece' with its own tint."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.tint = self.bm.verts.layers.float.new("tint")
        self.mats = []

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _finish_piece(self, verts, m, tint=None, smooth=False):
        t = R.random() if tint is None else tint
        mi = self._mi(m)
        faces = set()
        for v in verts:
            v[self.tint] = t
            faces.update(v.link_faces)
        for f in faces:
            f.material_index = mi
            f.smooth = smooth
        return faces

    def box(self, center, size, m, rot=None, tint=None):
        """Box of size (sx,sy,sz) in its local frame; rot: 3x3/4x4 Matrix or Euler or None."""
        if rot is None:
            R4 = Matrix.Identity(4)
        elif isinstance(rot, Euler):
            R4 = rot.to_matrix().to_4x4()
        else:
            R4 = rot.to_4x4() if len(rot) == 3 else rot
        M = Matrix.Translation(Vector(center)) @ R4 @ Matrix.Diagonal((*size, 1.0))
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        return self._finish_piece(r["verts"], m, tint)

    def fbox(self, F, s0, s1, z0, z1, d0, d1, m, tint=None):
        """Axis-aligned box in a Face's frame (s along wall, z up, d outward)."""
        c = F.p((s0 + s1) / 2, (z0 + z1) / 2, (d0 + d1) / 2)
        return self.box(c, (abs(s1 - s0), abs(d1 - d0), abs(z1 - z0)), m, F.rot(), tint)

    def beam(self, a, b, w, d, m, n=None, tint=None):
        """Box from point a to b, width w (in-plane), depth d along n."""
        a, b = Vector(a), Vector(b)
        x = (b - a).normalized()
        n = Vector(n) if n is not None else (Z if abs(x.z) < 0.9 else Y)
        y = n.cross(x).normalized()
        zz = x.cross(y).normalized()
        R3 = Matrix((x, y, zz)).transposed()
        return self.box((a + b) / 2, ((b - a).length, w, d), m, R3, tint)

    def cyl(self, center, r, h, m, r2=None, segs=16, rot=None, tint=None, smooth=True, caps=True):
        R4 = Matrix.Identity(4) if rot is None else (rot.to_matrix().to_4x4() if isinstance(rot, Euler) else rot.to_4x4())
        M = Matrix.Translation(Vector(center)) @ R4
        res = bmesh.ops.create_cone(self.bm, cap_ends=caps, cap_tris=False, segments=segs,
                                    radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=M)
        return self._finish_piece(res["verts"], m, tint, smooth)

    def sphere(self, center, r, m, subd=2, tint=None):
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=subd, radius=r,
                                         matrix=Matrix.Translation(Vector(center)))
        return self._finish_piece(res["verts"], m, tint, True)

    def slab(self, pts, off, m, tint=None):
        """Extrude a planar polygon (list of points, CCW seen from +off side) by vector off."""
        off = Vector(off)
        bot = [self.bm.verts.new(Vector(q)) for q in pts]
        top = [self.bm.verts.new(Vector(q) + off) for q in pts]
        self.bm.faces.new(top)
        self.bm.faces.new(list(reversed(bot)))
        k = len(pts)
        for i in range(k):
            j = (i + 1) % k
            self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
        return self._finish_piece(bot + top, m, tint)

    def quad(self, pts, m, tint=None):
        vs = [self.bm.verts.new(Vector(q)) for q in pts]
        self.bm.faces.new(vs)
        return self._finish_piece(vs, m, tint)

    def finish(self, collection, bevel=0.012, segments=2, uv_scale=1.0, angle=35):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        uvl = bm.loops.layers.uv.verify()
        for f in bm.faces:  # box-project UVs in metres -> textures are world-scaled
            nx, ny, nz = (abs(c) for c in f.normal)
            for l in f.loops:
                co = l.vert.co
                if nz >= nx and nz >= ny:
                    l[uvl].uv = (co.x * uv_scale, co.y * uv_scale)
                elif nx >= ny:
                    l[uvl].uv = (co.y * uv_scale, co.z * uv_scale)
                else:
                    l[uvl].uv = (co.x * uv_scale, co.z * uv_scale)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        collection.objects.link(ob)
        if bevel:
            bv = ob.modifiers.new("Bevel", "BEVEL")
            bv.width = bevel
            bv.segments = segments
            bv.limit_method = "ANGLE"
            bv.angle_limit = math.radians(angle)
            bv.use_clamp_overlap = True
        return ob


# --------------------------------------------------------------------------- architecture parts

def window(P, F, s, z, w, h, M, style="sash", frame="paint_cream", surround="stone",
           glass="glass", cols=2, rows=3, sill=True, head="cornice", tint=None):
    """A complete window on face F with its bottom-left corner at (s, z).
    style: 'sash' | 'arch' | 'round' | 'shop' | 'casement'
    head : 'cornice' | 'keystone' | 'pediment' | None
    """
    fr, su, gl = M[frame], (M[surround] if surround else None), M[glass]
    gt = R.random() if tint is None else tint
    if style == "round":
        cx, cz, r = s + w / 2, z + h / 2, w / 2
        n = 20
        pts = [F.p(cx + math.cos(a) * r, cz + math.sin(a) * r, 0.01) for a in
               [i / n * 2 * math.pi for i in range(n)]]
        P.slab(pts, F.n * 0.02, gl, gt)
        for i in range(n):  # ring of voussoirs
            a0, a1 = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi
            ro = r + 0.11
            q = [F.p(cx + math.cos(a0) * r, cz + math.sin(a0) * r, 0), F.p(cx + math.cos(a1) * r, cz + math.sin(a1) * r, 0),
                 F.p(cx + math.cos(a1) * ro, cz + math.sin(a1) * ro, 0), F.p(cx + math.cos(a0) * ro, cz + math.sin(a0) * ro, 0)]
            P.slab(q, F.n * 0.07, su or fr)
        P.fbox(F, cx - 0.02, cx + 0.02, cz - r, cz + r, 0, 0.045, fr)
        P.fbox(F, cx - r, cx + r, cz - 0.02, cz + 0.02, 0, 0.045, fr)
        return
    arch_h = w / 2 if style == "arch" else 0.0
    body_h = h - arch_h
    # glass
    P.fbox(F, s, s + w, z, z + body_h, 0.0, 0.02, gl, gt)
    if arch_h:
        n = 12
        pts = [F.p(s + w / 2 + math.cos(math.pi * i / n) * w / 2, z + body_h + math.sin(math.pi * i / n) * arch_h, 0.0)
               for i in range(n + 1)]
        P.slab(pts, F.n * 0.02, gl, gt)
    # sash frame
    t, fd = 0.055, 0.06
    P.fbox(F, s, s + t, z, z + body_h, 0, fd, fr)
    P.fbox(F, s + w - t, s + w, z, z + body_h, 0, fd, fr)
    P.fbox(F, s, s + w, z, z + t, 0, fd, fr)
    if not arch_h:
        P.fbox(F, s, s + w, z + body_h - t, z + body_h, 0, fd, fr)
    # glazing bars
    mb, md = 0.03, 0.045
    if style == "shop":
        cols, rows = max(cols, 3), 1
        P.fbox(F, s, s + w, z + body_h * 0.72, z + body_h * 0.72 + mb, 0, md, fr)  # transom
        for i in range(1, cols * 2):  # small transom lights
            x = s + w * i / (cols * 2)
            P.fbox(F, x - mb / 2, x + mb / 2, z + body_h * 0.72, z + body_h, 0, md, fr)
    for i in range(1, cols):
        x = s + w * i / cols
        P.fbox(F, x - mb / 2, x + mb / 2, z, z + body_h, 0, md, fr)
    for j in range(1, rows):
        y = z + body_h * j / rows
        P.fbox(F, s, s + w, y - mb / 2, y + mb / 2, 0, md, fr)
    if arch_h:
        n = 12
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            cx, cz = s + w / 2, z + body_h
            for (ri, ro, dd, mm) in ((w / 2 - t, w / 2, fd, fr), (w / 2, w / 2 + 0.11, 0.08, su or fr)):
                q = [F.p(cx + math.cos(a0) * ri, cz + math.sin(a0) * ri * arch_h / (w / 2), 0),
                     F.p(cx + math.cos(a1) * ri, cz + math.sin(a1) * ri * arch_h / (w / 2), 0),
                     F.p(cx + math.cos(a1) * ro, cz + math.sin(a1) * ro * arch_h / (w / 2), 0),
                     F.p(cx + math.cos(a0) * ro, cz + math.sin(a0) * ro * arch_h / (w / 2), 0)]
                P.slab(q, F.n * dd, mm)
        P.fbox(F, s + w / 2 - mb / 2, s + w / 2 + mb / 2, z + body_h, z + h, 0, md, fr)
    # surround (architrave)
    if su:
        a = 0.11
        top = z + body_h if arch_h else z + h
        P.fbox(F, s - a, s, z, top, 0, 0.08, su)
        P.fbox(F, s + w, s + w + a, z, top, 0, 0.08, su)
        if not arch_h:
            P.fbox(F, s - a, s + w + a, top, top + a, 0, 0.08, su)
    if sill:
        P.fbox(F, s - 0.17, s + w + 0.17, z - 0.09, z, 0, 0.16, su or fr)
        P.fbox(F, s - 0.12, s + w + 0.12, z - 0.16, z - 0.09, 0, 0.1, su or fr)
    top = z + h + (0.0 if arch_h else 0.11)
    if head == "cornice" and not arch_h and su:
        P.fbox(F, s - 0.2, s + w + 0.2, top, top + 0.06, 0, 0.13, su)
        P.fbox(F, s - 0.25, s + w + 0.25, top + 0.06, top + 0.12, 0, 0.17, su)
    elif head == "pediment" and su:
        P.fbox(F, s - 0.2, s + w + 0.2, top, top + 0.07, 0, 0.14, su)
        c, hw = s + w / 2, w / 2 + 0.25
        tri = [F.p(c - hw, top + 0.07, 0), F.p(c + hw, top + 0.07, 0), F.p(c, top + 0.07 + hw * 0.38, 0)]
        P.slab(tri, F.n * 0.15, su)
    elif head == "keystone" and su:
        hk = top if not arch_h else z + h + 0.11
        P.fbox(F, s + w / 2 - 0.09, s + w / 2 + 0.09, hk - 0.16, hk + 0.08, 0, 0.12, su)


def door(P, F, s, z, w, h, M, paint="paint_green", surround="stone", glass="glass", steps=1):
    pm = M[paint]
    P.fbox(F, s, s + w, z, z + h, -0.08, 0.0, pm)  # recessed leaf
    P.fbox(F, s, s + w, z + h * 0.78, z + h, -0.07, 0.005, M[glass])  # fanlight
    for (z0, z1) in ((0.12, 0.42), (0.5, 0.72)):
        for k in (0, 1):
            x0 = s + 0.08 + k * (w - 0.08) / 2
            P.fbox(F, x0, x0 + (w - 0.24) / 2, z + h * z0, z + h * z1, -0.08, -0.05, pm)
    P.fbox(F, s - 0.14, s, z, z + h, 0, 0.1, M[surround])
    P.fbox(F, s + w, s + w + 0.14, z, z + h, 0, 0.1, M[surround])
    P.fbox(F, s - 0.22, s + w + 0.22, z + h, z + h + 0.18, 0, 0.16, M[surround])
    for i in range(steps):
        P.fbox(F, s - 0.15, s + w + 0.15, z - 0.15 * (i + 1), z - 0.15 * i, 0, 0.3 * (i + 1), M["stone"])


def band(P, faces_spans, z, M, m="stone", h=0.12, d=0.09, layers=1):
    """String course / cornice across faces. faces_spans: [(Face, s0, s1)]."""
    for F, s0, s1 in faces_spans:
        for k in range(layers):
            ex = 0.06 * k
            P.fbox(F, s0 - ex - d * (s0 <= 0.001), s1 + ex, z + k * h, z + (k + 1) * h, 0, d + ex, M[m])


def dentils(P, F, s0, s1, z, M, m="stone", size=0.07, gap=0.07, d=0.12):
    x = s0 + gap
    while x + size < s1:
        P.fbox(F, x, x + size, z, z + size * 1.4, 0, d, M[m])
        x += size + gap


def quoins(P, F, s, z0, z1, M, m="stone", left=True):
    z, k = z0, 0
    while z < z1 - 0.05:
        hh = min(0.3, z1 - z)
        wq = 0.42 if k % 2 == 0 else 0.26
        if left:
            P.fbox(F, s - 0.04, s + wq, z + 0.01, z + hh - 0.01, 0, 0.05, M[m])
        else:
            P.fbox(F, s - wq, s + 0.04, z + 0.01, z + hh - 0.01, 0, 0.05, M[m])
        z += hh
        k += 1


def awning(P, F, s, z, w, depth, drop, M, m="awning_blue", scallops=True):
    a = F.p(s, z, 0.02)
    b = F.p(s + w, z, 0.02)
    c = F.p(s + w, z - drop, depth)
    d = F.p(s, z - drop, depth)
    P.slab([a, b, c, d], Z * 0.025, M[m])
    # side cheeks
    for x in (s, s + w):
        P.slab([F.p(x, z, 0.02), F.p(x, z - drop, depth), F.p(x, z - drop - 0.12, depth)], F.u * 0.02, M[m])
    if scallops:
        n = max(3, int(w / 0.3))
        for i in range(n):
            x0 = s + w * i / n
            x1 = s + w * (i + 1) / n
            P.slab([F.p(x0, z - drop, depth), F.p(x1, z - drop, depth),
                    F.p((x0 + x1) / 2, z - drop - 0.16, depth)], F.n * 0.02, M[m])
    # iron arms
    for x in (s + 0.05, s + w - 0.05):
        P.beam(F.p(x, z - drop - 0.25, 0.03), F.p(x, z - drop + 0.02, depth - 0.02), 0.025, 0.025, M["iron"], n=F.u)


def timber_frame(P, F, s0, s1, z0, z1, M, m="timber", posts=4, braces=True, rails=1, w=0.12, d=0.05):
    """Half-timbering on a plaster wall: posts, rails, and diagonal braces. Leaves openings
    between posts free; call before placing windows inside bays."""
    tm = M[m]
    P.fbox(F, s0, s1, z0, z0 + w, 0, d, tm)
    P.fbox(F, s0, s1, z1 - w, z1, 0, d, tm)
    xs = [s0 + (s1 - s0) * i / posts for i in range(posts + 1)]
    for x in xs:
        P.fbox(F, max(s0, x - w / 2), min(s1, x + w / 2), z0, z1, 0, d, tm)
    for r in range(1, rails + 1):
        zz = z0 + (z1 - z0) * r / (rails + 1) * 0.65
        P.fbox(F, s0, s1, zz - w / 2, zz + w / 2, 0, d * 0.9, tm)
    if braces:
        for i, (xa, xb) in enumerate(zip(xs[:-1], xs[1:])):
            if i in (0, len(xs) - 2):
                if i == 0:
                    P.beam(F.p(xa + w / 2, z0 + w, d / 2), F.p(xb - w / 2, z1 - w, d / 2), w * 0.9, d * 0.9, tm, n=F.n)
                else:
                    P.beam(F.p(xb - w / 2, z0 + w, d / 2), F.p(xa + w / 2, z1 - w, d / 2), w * 0.9, d * 0.9, tm, n=F.n)
    return xs


def shingles(P, origin, u, v, Lu, Lv, M, m="slate", tw=0.22, th=0.3, expo=0.13, thick=0.022,
             scallop=False, tilt=0.6, jitter=1.0, trim_fn=None):
    """Real overlapping tile geometry on a slope. origin = eave corner, u along the eave,
    v up the slope (unit vectors), Lu/Lv lengths. trim_fn(su, sv)->bool skips tiles (for gables)."""
    u, v = Vector(u).normalized(), Vector(v).normalized()
    nrm = u.cross(v).normalized()
    if nrm.z < 0:
        nrm = -nrm
    rows = int(Lv / expo) + 1
    mm = M[m]
    for r in range(rows):
        sv = r * expo
        off = (tw / 2) * (r % 2)
        sx = -off
        while sx < Lu:
            a, b = max(0.0, sx), min(Lu, sx + tw * 0.94)
            if b - a > tw * 0.25 and (trim_fn is None or not trim_fn((a + b) / 2, sv)):
                hgt = min(th, Lv - sv + 0.02)
                lift = thick * tilt
                j = jitter
                zv = sv + jit(0.012 * j)
                base = Vector(origin) + nrm * (thick * 0.6 + jit(0.004 * j))
                rot = jit(0.035 * j)
                cu, cv = math.cos(rot), math.sin(rot)
                uu = u * cu + v * cv
                vv = v * cu - u * cv
                mid = (a + b) / 2
                wv = (b - a) / 2
                if scallop:
                    prof = [(-wv, 0.07), (-wv * 0.7, 0.015), (0, 0), (wv * 0.7, 0.015), (wv, 0.07), (wv, hgt), (-wv, hgt)]
                else:
                    prof = [(-wv, 0), (wv, 0), (wv, hgt), (-wv, hgt)]
                pts = []
                for (pu, pv) in prof:
                    q = base + u * mid + v * zv + uu * pu + vv * pv
                    q += nrm * (lift * (1 - pv / hgt))  # butt lifted, head tucked under
                    pts.append(q)
                P.slab(pts, nrm * thick, mm)
            sx += tw


def gable_roof(name, C, x0, x1, y0, y1, z, rise, M, m="slate", ridge="y", overhang=0.25,
               barge="paint_green", tile=(0.24, 0.32, 0.14), scallop=False, gable_wall="plaster",
               gable_timber=True, finial=True):
    """Pitched roof over a rectangle. ridge='y' -> gable faces the front (-Y)."""
    P = Parts(name + "_roof")
    S = Parts(name + "_shingles")
    o = overhang
    if ridge == "y":
        xm = (x0 + x1) / 2
        half = (x1 - x0) / 2 + o
        slope_len = math.hypot(half, rise * half / ((x1 - x0) / 2))
        rs = rise * half / ((x1 - x0) / 2)  # rise including overhang
        ze = z + rise - rs
        for side in (-1, 1):
            eave = Vector((xm + side * half, y0 - o, ze))
            top = Vector((xm, y0 - o, z + rise))
            vdir = (top - eave).normalized()
            L = (top - eave).length
            P.slab([eave, eave + Y * (y1 - y0 + 2 * o), top + Y * (y1 - y0 + 2 * o), top][::side], Vector((0, 0, -0.06)), M["roof_under"])
            origin = eave if side == -1 else eave + Y * (y1 - y0 + 2 * o)
            uu = Y if side == -1 else -Y
            shingles(S, origin, uu, vdir, y1 - y0 + 2 * o, L - 0.02, M, m, *tile, scallop=scallop)
        # ridge cap
        S.beam((xm, y0 - o - 0.04, z + rise + 0.03), (xm, y1 + o + 0.04, z + rise + 0.03), 0.12, 0.08, M[m], n=Z)
        # gable walls (front + back)
        for yy, nn in ((y0, -Y), (y1, Y)):
            tri = [Vector((x0, yy, z)), Vector((x1, yy, z)), Vector((xm, yy, z + rise))]
            P.slab(tri if nn.y > 0 else tri[::-1], nn * 0.001 - nn * 0.25, M[gable_wall])
        F = Face((x0, y0, 0), X, -Y)
        bm = M[barge]
        for side in (-1, 1):
            a = Vector((xm + side * half, y0 - o - 0.02, ze))
            b = Vector((xm, y0 - o - 0.02, z + rise))
            P.beam(a, b, 0.24, 0.06, bm, n=-Y)
            P.beam(a + Y * 0.08, b + Y * 0.08, 0.1, 0.12, bm, n=-Y)
        if gable_timber:
            tm = M["timber"]
            P.fbox(F, 0, x1 - x0, z, z + 0.13, 0, 0.07, tm)
            P.beam((xm, y0 - 0.05, z), (xm, y0 - 0.05, z + rise - 0.15), 0.13, 0.06, tm, n=-Y)
            for sgn in (-1, 1):
                P.beam((xm + sgn * (x1 - x0) * 0.33, y0 - 0.04, z + 0.1),
                       (xm + sgn * 0.08, y0 - 0.04, z + rise * 0.62), 0.11, 0.05, tm, n=-Y)
        if finial:
            P.cyl((xm, y0 - o, z + rise + 0.25), 0.03, 0.5, M["iron"], segs=8)
            P.sphere((xm, y0 - o, z + rise + 0.52), 0.05, M["iron"], 1)
    else:  # ridge along x: eaves front/back
        ym = (y0 + y1) / 2
        half = (y1 - y0) / 2 + o
        rs = rise * half / ((y1 - y0) / 2)
        ze = z + rise - rs
        for side in (-1, 1):
            eave = Vector((x0 - o, ym + side * half, ze))
            top = Vector((x0 - o, ym, z + rise))
            vdir = (top - eave).normalized()
            L = (top - eave).length
            P.slab([eave, eave + X * (x1 - x0 + 2 * o), top + X * (x1 - x0 + 2 * o), top][::-side], Vector((0, 0, -0.06)), M["roof_under"])
            origin = eave if side == 1 else eave + X * (x1 - x0 + 2 * o)
            uu = X if side == -1 else -X
            if side == -1:
                origin = eave
            else:
                origin = eave + X * (x1 - x0 + 2 * o)
            shingles(S, origin, uu, vdir, x1 - x0 + 2 * o, L - 0.02, M, m, *tile, scallop=scallop)
        S.beam((x0 - o - 0.04, ym, z + rise + 0.03), (x1 + o + 0.04, ym, z + rise + 0.03), 0.12, 0.08, M[m], n=Z)
        for xx, nn in ((x0, -X), (x1, X)):
            tri = [Vector((xx, y0, z)), Vector((xx, y1, z)), Vector((xx, ym, z + rise))]
            P.slab(tri, -nn * 0.25, M[gable_wall])
        for xx in (x0 - o - 0.02, x1 + o + 0.02):
            for side in (-1, 1):
                P.beam((xx, ym + side * half, ze), (xx, ym, z + rise), 0.2, 0.06, M[barge], n=X)
    return P.finish(C, 0.01), S.finish(C, 0.0)


def cone_roof(name, C, cx, cy, z, r, h, M, m="slate", tile=(0.2, 0.26, 0.11), scallop=True, finial=True):
    P = Parts(name + "_cone")
    S = Parts(name + "_coneshingles")
    P.cyl((cx, cy, z + h / 2), r, h, M["roof_under"], r2=0.02, segs=32, smooth=True)
    tw, th, expo = tile
    slant = math.hypot(r, h)
    rows = int(slant / expo)
    mm = M[m]
    for k in range(rows):
        t = k * expo / slant
        rr = r * (1 - t) + 0.01
        zz = z + h * t
        if rr < 0.05:
            break
        n = max(5, int(2 * math.pi * rr / tw))
        a_off = (math.pi / n) * (k % 2)
        for i in range(n):
            a = a_off + 2 * math.pi * i / n
            radial = Vector((math.cos(a), math.sin(a), 0))
            tang = Vector((-math.sin(a), math.cos(a), 0))
            up = (Vector((cx, cy, z + h)) - Vector((cx + radial.x * r, cy + radial.y * r, z))).normalized()
            nrm = tang.cross(up).normalized()
            if nrm.dot(radial) < 0:
                nrm = -nrm
            wv = math.pi * rr / n * 1.02
            hh = min(th, (slant - k * expo))
            base = Vector((cx, cy, zz)) + radial * rr + nrm * (0.012 + jit(0.003))
            prof = [(-wv, 0.06), (-wv * 0.6, 0.012), (0, 0), (wv * 0.6, 0.012), (wv, 0.06), (wv * 0.8, hh), (-wv * 0.8, hh)] if scallop \
                else [(-wv, 0), (wv, 0), (wv * 0.8, hh), (-wv * 0.8, hh)]
            pts = [base + tang * pu + up * (pv + jit(0.004)) + nrm * (0.018 * (1 - pv / hh)) for pu, pv in prof]
            S.slab(pts, nrm * 0.018, mm)
    if finial:
        P.cyl((cx, cy, z + h + 0.1), 0.06, 0.2, M["copper"], segs=12)
        P.sphere((cx, cy, z + h + 0.25), 0.07, M["copper"], 2)
        P.cyl((cx, cy, z + h + 0.65), 0.025, 0.8, M["copper"], r2=0.004, segs=8)
    return P.finish(C, 0.008), S.finish(C, 0.0)


def chimney(P, x, y, z0, z1, M, w=0.7, d=0.5, pots=2, m="brick"):
    P.box((x, y, (z0 + z1) / 2), (w, d, z1 - z0), M[m])
    P.box((x, y, z1 - 0.25), (w + 0.12, d + 0.12, 0.08), M["stone"])
    P.box((x, y, z1 + 0.04), (w + 0.08, d + 0.08, 0.08), M["stone"])
    for i in range(pots):
        px = x + (i - (pots - 1) / 2) * (w / pots)
        P.cyl((px, y, z1 + 0.28), 0.1, 0.4, M["copper" if m == "brick_x" else "paint_rose"], r2=0.085, segs=14)
        P.cyl((px, y, z1 + 0.5), 0.12, 0.06, M["paint_rose"], segs=14)


# --------------------------------------------------------------------------- props

def lamp_post(C, x, y, M, h=3.4, heads=1, name="Lamp"):
    P = Parts(name)
    im = M["iron_green"]
    P.cyl((x, y, 0.15), 0.16, 0.3, im, r2=0.12, segs=16)
    P.cyl((x, y, 0.36), 0.12, 0.12, im, segs=16)
    P.cyl((x, y, h / 2 + 0.3), 0.06, h - 0.6, im, r2=0.045, segs=12)
    for zz in (0.9, h * 0.62, h - 0.32):
        P.cyl((x, y, zz), 0.08, 0.05, im, segs=12)
    offs = [(0, 0)] if heads == 1 else [(-0.45, 0), (0.45, 0)]
    for ox, oy in offs:
        if ox:
            P.beam((x, y, h - 0.25), (x + ox, y + oy, h - 0.1), 0.04, 0.04, im, n=Y)
        lx, ly, lz = x + ox, y + oy, h + 0.05
        P.cyl((lx, ly, lz - 0.2), 0.07, 0.08, im, segs=8)
        P.cyl((lx, ly, lz), 0.14, 0.34, M["lamp_glow"], r2=0.17, segs=6, smooth=False)
        for i in range(6):
            a = i / 6 * 2 * math.pi + math.pi / 6
            P.beam((lx + math.cos(a) * 0.145, ly + math.sin(a) * 0.145, lz - 0.17),
                   (lx + math.cos(a) * 0.175, ly + math.sin(a) * 0.175, lz + 0.17), 0.018, 0.018, im)
        P.cyl((lx, ly, lz + 0.24), 0.22, 0.14, im, r2=0.04, segs=6, smooth=False)
        P.sphere((lx, ly, lz + 0.34), 0.035, im, 1)
        L = bpy.data.lights.new(name + "_light", "POINT")
        L.energy = 25
        L.color = (1.0, 0.68, 0.38)
        L.shadow_soft_size = 0.12
        lo = bpy.data.objects.new(name + "_light", L)
        lo.location = (lx, ly, lz)
        C.objects.link(lo)
    return P.finish(C, 0.006)


def bench(C, x, y, rot, M, name="Bench", L=1.6):
    P = Parts(name)
    Rz = Matrix.Rotation(rot, 4, "Z")
    o = Vector((x, y, 0))

    def bx(c, s, m):
        P.box(o + Rz @ Vector(c), s, m, Rz)
    for sx in (-L / 2 + 0.15, L / 2 - 0.15):
        bx((sx, 0, 0.22), (0.06, 0.45, 0.06), M["iron_green"])
        bx((sx, 0.18, 0.21), (0.05, 0.05, 0.42), M["iron_green"])
        bx((sx, -0.18, 0.21), (0.05, 0.05, 0.42), M["iron_green"])
        bx((sx, 0.22, 0.65), (0.05, 0.05, 0.5), M["iron_green"])
        bx((sx, 0.0, 0.62), (0.05, 0.4, 0.05), M["iron_green"])
    for i in range(4):
        bx((0, -0.17 + i * 0.11, 0.45), (L, 0.09, 0.035), M["wood_light"])
    for i in range(3):
        bx((0, 0.24, 0.6 + i * 0.12), (L, 0.03, 0.085), M["wood_light"])
    return P.finish(C, 0.006)


def poster_column(C, x, y, M, h=2.6, r=0.42, name="PosterColumn"):
    """Advertising column: plinth, poster sheets (each its own tint), cornice, dome, finial."""
    P = Parts(name)
    P.cyl((x, y, 0.12), r + 0.1, 0.24, M["iron_green"], segs=28)
    P.cyl((x, y, h / 2), r, h, M["paint_green"], segs=28)
    n = 7
    for i in range(n):
        a0 = 2 * math.pi * i / n + 0.06
        a1 = 2 * math.pi * (i + 1) / n - 0.06
        z0 = 0.45 + R.uniform(0, 0.15)
        z1 = h - 0.3 - R.uniform(0, 0.25)
        seg = 4
        for k in range(seg):
            b0 = a0 + (a1 - a0) * k / seg
            b1 = a0 + (a1 - a0) * (k + 1) / seg
            q = [Vector((x + math.cos(b0) * r, y + math.sin(b0) * r, z0)), Vector((x + math.cos(b1) * r, y + math.sin(b1) * r, z0)),
                 Vector((x + math.cos(b1) * r, y + math.sin(b1) * r, z1)), Vector((x + math.cos(b0) * r, y + math.sin(b0) * r, z1))]
            P.slab(q, Vector((math.cos((b0 + b1) / 2), math.sin((b0 + b1) / 2), 0)) * 0.008, M["poster"], tint=i / n)
    P.cyl((x, y, h + 0.06), r + 0.08, 0.12, M["iron_green"], segs=28)
    P.cyl((x, y, h + 0.17), r + 0.14, 0.1, M["iron_green"], r2=r + 0.05, segs=28)
    P.cyl((x, y, h + 0.45), r + 0.02, 0.5, M["iron_green"], r2=0.06, segs=28)
    P.sphere((x, y, h + 0.75), 0.07, M["copper"], 2)
    return P.finish(C, 0.006)


def railing(P, a, b, h, M, spacing=0.12, m="iron", posts_every=1.5):
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    d = (b - a).normalized()
    n = int(L / spacing)
    for i in range(n + 1):
        q = a + d * (L * i / max(n, 1))
        P.box(q + Z * h / 2, (0.018, 0.018, h), M[m])
        P.cyl(q + Z * (h + 0.04), 0.012, 0.08, M[m], r2=0.0, segs=6)
    for zz in (0.08, h - 0.05):
        P.beam(a + Z * zz, b + Z * zz, 0.03, 0.025, M[m])
    k = max(1, int(L / posts_every))
    for i in range(k + 1):
        q = a + d * (L * i / k)
        P.box(q + Z * (h + 0.05) / 2, (0.05, 0.05, h + 0.05), M[m])
        P.sphere(q + Z * (h + 0.08), 0.04, M[m], 1)


def tree(C, x, y, M, h=4.5, crown=1.6, clusters=7, leaves_per=3500, name="Tree", seed_=3):
    """Branching trunk + leaf-card clusters. ~10k leaf quads - reads as a real tree in a
    diorama shot at a fraction of a particle system's setup cost."""
    rs = random.Random(seed_)
    P = Parts(name + "_wood")
    Lf = Parts(name + "_leaves")
    base = Vector((x, y, 0))
    top = base + Vector((rs.uniform(-0.2, 0.2), rs.uniform(-0.2, 0.2), h * 0.55))
    P.cyl((base + top) / 2, 0.13, (top - base).length, M["bark"], r2=0.09, segs=10)
    tips = []
    for i in range(clusters):
        a = 2 * math.pi * i / clusters + rs.uniform(-0.3, 0.3)
        el = rs.uniform(0.35, 1.0)
        tip = top + Vector((math.cos(a) * crown * 0.75 * el, math.sin(a) * crown * 0.75 * el,
                            rs.uniform(0.6, 1.0) * h * 0.4))
        P.beam(top - Z * 0.2, tip, 0.06, 0.06, M["bark"])
        tips.append(tip)
    tips.append(top + Z * h * 0.42)
    leaf_m = M["leaf"]
    for c in tips:
        rad = crown * rs.uniform(0.5, 0.75)
        for k in range(leaves_per):
            dv = Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, 1))).normalized()
            q = c + dv * rad * (rs.random() ** 0.35) * Vector((1, 1, 0.8))
            s = rs.uniform(0.035, 0.06)
            e = Euler((rs.uniform(0, 6.3), rs.uniform(0, 6.3), rs.uniform(0, 6.3))).to_matrix()
            ax, ay = e.col[0] * s, e.col[1] * s * 0.6
            sun = max(0.0, dv.dot(Vector((-0.5, -0.5, 0.7)).normalized()))
            Lf.quad([q - ax - ay, q + ax - ay, q + ax + ay, q - ax + ay], leaf_m,
                    tint=min(1.0, 0.25 * rs.random() + 0.75 * sun))
    return P.finish(C, 0.0), Lf.finish(C, 0.0)


def diorama_base(C, x0, x1, y0, y1, M, r=1.2, depth=0.45, kerb=0.28, stone=0.42, holes=(), name="Base"):
    """Rounded-rectangle plinth with individual kerb stones and individual paving flags.
    holes: [(x0,x1,y0,y1)] footprints to skip paving under buildings."""
    P = Parts(name)
    K = Parts(name + "_stones")

    def rr_pts(xa, xb, ya, yb, rad, n=8):
        pts = []
        for (cx, cy, a0) in ((xb - rad, ya + rad, -90), (xb - rad, yb - rad, 0), (xa + rad, yb - rad, 90), (xa + rad, ya + rad, 180)):
            for i in range(n + 1):
                a = math.radians(a0 + 90 * i / n)
                pts.append(Vector((cx + math.cos(a) * rad, cy + math.sin(a) * rad, 0)))
        return pts
    outer = rr_pts(x0, x1, y0, y1, r)
    P.slab([q - Z * depth for q in outer], Z * (depth - 0.02), M["plinth"])
    # kerb stones along the perimeter
    per = rr_pts(x0 + kerb / 2, x1 - kerb / 2, y0 + kerb / 2, y1 - kerb / 2, r - kerb / 2, 6)
    per.append(per[0])
    for a, b in zip(per[:-1], per[1:]):
        L = (b - a).length
        n = max(1, int(L / 0.55))
        for i in range(n):
            p0 = a + (b - a) * (i / n)
            p1 = a + (b - a) * ((i + 1) / n)
            dd = (p1 - p0)
            if dd.length < 0.05:
                continue
            gap = dd.normalized() * 0.012
            K.beam(p0 + gap + Z * (0.06 + jit(0.006)), p1 - gap + Z * (0.06 + jit(0.006)), kerb, 0.14, M["kerb"], n=Z)
    # paving flags
    xa, xb, ya, yb = x0 + kerb + 0.02, x1 - kerb - 0.02, y0 + kerb + 0.02, y1 - kerb - 0.02
    y = ya
    row = 0
    while y < yb - 0.05:
        sh = stone * (0.5 if row % 2 else 0.0)
        x = xa - sh
        hgt = stone * R.uniform(0.8, 1.0)
        while x < xb - 0.05:
            w = stone * R.choice((1.0, 1.0, 1.4, 0.8))
            cx0, cx1 = max(xa, x), min(xb, x + w)
            cy0, cy1 = y, min(yb, y + hgt)
            mx, my = (cx0 + cx1) / 2, (cy0 + cy1) / 2
            inside = any(h[0] < mx < h[1] and h[2] < my < h[3] for h in holes)
            # trim rounded corners
            corner_ok = True
            for (ccx, ccy) in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
                if ((mx < x0 + r and my < y0 + r) or (mx > x1 - r and my < y0 + r) or (mx < x0 + r and my > y1 - r)
                        or (mx > x1 - r and my > y1 - r)):
                    if math.hypot(mx - ccx, my - ccy) > r - kerb - stone * 0.5 and \
                            abs(mx - ccx) < r and abs(my - ccy) < r:
                        corner_ok = False
            if cx1 - cx0 > 0.08 and cy1 - cy0 > 0.08 and not inside and corner_ok:
                e = Euler((jit(0.012), jit(0.012), jit(0.01)))
                K.box((mx, my, 0.02 + jit(0.006)), (cx1 - cx0 - 0.018, cy1 - cy0 - 0.018, 0.06), M["paving"], e)
            x += w
        y += hgt
        row += 1
    # grout bed
    inner = rr_pts(x0 + kerb, x1 - kerb, y0 + kerb, y1 - kerb, max(0.05, r - kerb))
    P.slab([q - Z * 0.03 for q in inner], Z * 0.03, M["stone_dark"])
    return P.finish(C, 0.0), K.finish(C, 0.012, segments=2)


# --------------------------------------------------------------------------- look-dev

def render_setup(res=(1920, 1080), samples=128, gpu=True, exposure=0.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cy = sc.cycles
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.use_denoising = True
    cy.max_bounces = 8
    cy.glossy_bounces = 3
    cy.transmission_bounces = 4
    cy.transparent_max_bounces = 8
    if gpu:
        try:
            pr = bpy.context.preferences.addons["cycles"].preferences
            for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
                try:
                    pr.compute_device_type = t
                    pr.get_devices()
                    devs = [d for d in pr.devices if d.type == t]
                    if devs:
                        for d in pr.devices:
                            d.use = d.type == t
                        cy.device = "GPU"
                        if t == "OPTIX":
                            cy.denoiser = "OPTIX"
                        break
                except Exception:
                    continue
        except Exception as e:
            print("GPU setup failed, CPU:", e)
    vs = sc.view_settings
    vs.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast", "AgX - Base Contrast"):
        try:
            vs.look = look
            break
        except TypeError:
            continue
    vs.exposure = exposure
    return sc


def world_backdrop(top=(0.035, 0.06, 0.1), edge=(0.005, 0.01, 0.018), light=(0.42, 0.5, 0.62), light_strength=0.2):
    """Camera sees a dark blue vignette backdrop (like a product shot); the scene is lit by a
    soft cool sky of a different colour/strength (light-path split)."""
    w = bpy.data.worlds.new("Backdrop")
    bpy.context.scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    nt.links.new(tc.outputs["Window"], sub.inputs[0])
    sub.inputs[1].default_value = (0.5, 0.55, 0)
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(sub.outputs[0], ln.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.1
    ramp.color_ramp.elements[0].color = (*top, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*edge, 1)
    nt.links.new(ln.outputs["Value"], ramp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["Window"], nz.inputs["Vector"])
    mixn = nt.nodes.new("ShaderNodeMix")
    mixn.data_type = "RGBA"
    mixn.blend_type = "MULTIPLY"
    _sock(mixn, "Factor", kind="VALUE").default_value = 0.35
    nt.links.new(ramp.outputs["Color"], _sock(mixn, "A", kind="RGBA"))
    nt.links.new(nz.outputs["Color"], _sock(mixn, "B", kind="RGBA"))
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(_sock(mixn, "Result", out=True, kind="RGBA"), bg_cam.inputs["Color"])
    bg_light = nt.nodes.new("ShaderNodeBackground")
    bg_light.inputs["Color"].default_value = (*light, 1)
    bg_light.inputs["Strength"].default_value = light_strength
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg_light.outputs[0], mix.inputs[1])
    nt.links.new(bg_cam.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return w


def sun(rot_deg=(48, 0, -35), energy=3.2, color=(1.0, 0.9, 0.76), angle=2.5, name="Sun"):
    L = bpy.data.lights.new(name, "SUN")
    L.energy = energy
    L.color = color
    L.angle = math.radians(angle)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = Euler([math.radians(a) for a in rot_deg])
    bpy.context.scene.collection.objects.link(o)
    return o


def area(loc, target, energy=300, size=6, color=(0.65, 0.75, 1.0), name="Fill"):
    L = bpy.data.lights.new(name, "AREA")
    L.energy = energy
    L.size = size
    L.color = color
    o = bpy.data.objects.new(name, L)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def camera(loc, target, lens=50, name="Cam", dof=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 500
    o = bpy.data.objects.new(name, cd)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cd.dof.aperture_fstop = dof
    return o


def compositor(glare=0.25):
    """Subtle bloom around lamps/windows. Blender 5 compositor = node group on the scene."""
    sc = bpy.context.scene
    try:
        ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
        sc.compositing_node_group = ng
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        for prop, val in (("glare_type", "FOG_GLOW"), ("quality", "HIGH")):
            try:
                setattr(gl, prop, val)
            except Exception:
                pass
        for nm, val in (("Type", "Fog Glow"), ("Quality", "High"), ("Threshold", 1.2), ("Strength", glare), ("Size", 0.6)):
            try:
                s = gl.inputs[nm]
                s.default_value = val
            except Exception:
                pass
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        go = ng.nodes.new("NodeGroupOutput")
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], go.inputs[0])
        return True
    except Exception as e:
        print("compositor skipped:", e)
        return False


def render(path, res=None, samples=None):
    sc = bpy.context.scene
    if res:
        sc.render.resolution_x, sc.render.resolution_y = res
    if samples:
        sc.cycles.samples = samples
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path)


def stats():
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            me = o.evaluated_get(dg).to_mesh()
            me.calc_loop_triangles()
            tris += len(me.loop_triangles)
            o.evaluated_get(dg).to_mesh_clear()
    n = sum(1 for o in bpy.context.scene.objects if o.type == "MESH")
    print(f"STATS objects={n} tris={tris:,}")
    return n, tris
