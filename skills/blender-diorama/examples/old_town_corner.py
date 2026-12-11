"""
Example: an old-town street-corner diorama built entirely with the kit.

  blender -b --factory-startup --python old_town_corner.py -- --out C:/path/render.png [--preview] [--blend file.blend]

--preview renders 960x540 at 48 samples (~15-40 s on a mid GPU); without it 1920x1080 / 160 samples.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
import importlib, dio
importlib.reload(dio)
from dio import *  # noqa
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = arg("--out", os.path.join(os.path.dirname(__file__), "render.png"))
PREVIEW = "--preview" in argv
BLEND = arg("--blend")
CAM = arg("--cam", "main")

reset()
seed(11)
M = palette()
C = coll("Diorama")


def faces(x0, x1, y0, y1):
    return {"front": (Face((x0, y0, 0), X, -Y), x1 - x0),
            "left": (Face((x0, y1, 0), -Y, -X), y1 - y0),
            "right": (Face((x1, y0, 0), Y, X), y1 - y0)}


# ============================================================ A: stone townhouse with cafe
def house_a():
    x0, x1, y0, y1 = -6.0, -2.0, -1.5, 3.0
    P = Parts("A_house")
    H = 9.4
    P.box(((x0 + x1) / 2, (y0 + y1) / 2, H / 2), (x1 - x0, y1 - y0, H), M["plaster"])
    fs = faces(x0, x1, y0, y1)
    F, W = fs["front"]
    L, D = fs["left"]
    spans = [(F, 0, W), (L, 0, D)]
    band(P, spans, 0.0, M, "stone_dark", h=0.55, d=0.07)          # plinth
    band(P, spans, 3.35, M, "stone", h=0.12, d=0.1, layers=2)       # ground-floor cornice
    band(P, spans, 6.45, M, "stone", h=0.1, d=0.08)
    band(P, spans, 9.0, M, "stone", h=0.14, d=0.1, layers=3)        # main cornice
    dentils(P, F, 0.05, W, 8.82, M)
    dentils(P, L, 0.05, D, 8.82, M)
    for face, w in ((F, W), (L, D)):
        quoins(P, face, 0.0, 0.55, 8.8, M, left=True)
        quoins(P, face, w, 0.55, 8.8, M, left=False)
        # pilasters between bays on the upper floors
        for s in (w / 2,):
            P.fbox(face, s - 0.16, s + 0.16, 3.6, 8.8, 0, 0.05, M["stone"])
    # parapet + pediment
    P.fbox(F, -0.05, W + 0.05, 9.42, 9.95, 0, 0.04, M["plaster"])
    P.fbox(F, -0.1, W + 0.1, 9.95, 10.05, -0.1, 0.12, M["stone"])
    P.fbox(L, -0.05, D + 0.05, 9.42, 9.95, 0, 0.04, M["plaster"])
    P.fbox(L, -0.1, D + 0.1, 9.95, 10.05, -0.1, 0.12, M["stone"])
    c, hw = W / 2, 1.55
    P.slab([F.p(c - hw, 10.05), F.p(c + hw, 10.05), F.p(c + hw * 0.55, 10.85), F.p(c, 11.25), F.p(c - hw * 0.55, 10.85)],
           F.n * 0.06, M["plaster"])
    for a, b in ((F.p(c - hw - 0.08, 10.05, 0.1), F.p(c - hw * 0.55, 10.88, 0.1)),
                 (F.p(c - hw * 0.55, 10.88, 0.1), F.p(c, 11.3, 0.1)), (F.p(c, 11.3, 0.1), F.p(c + hw * 0.55, 10.88, 0.1)),
                 (F.p(c + hw * 0.55, 10.88, 0.1), F.p(c + hw + 0.08, 10.05, 0.1))):
        P.beam(a, b, 0.16, 0.16, M["stone"], n=F.n)
    P.box(F.p(c, 11.42, 0.05), (0.3, 0.3, 0.3), M["stone"])
    window(P, F, c - 0.32, 10.25, 0.64, 0.64, M, style="round")
    # ground floor: cafe
    window(P, F, 0.35, 0.65, 1.3, 2.35, M, style="shop", glass="glass_shop", frame="paint_green", cols=3, head=None, sill=False)
    door(P, F, 1.85, 0.55, 0.85, 2.45, M, paint="paint_green")
    window(P, F, 2.95, 0.65, 0.75, 2.35, M, style="shop", glass="glass_shop", frame="paint_green", cols=2, head=None, sill=False)
    for s in (0.35, 2.4):
        window(P, L, s, 0.65, 1.55, 2.35, M, style="shop", glass="glass_shop", frame="paint_green", cols=3, head=None, sill=False)
    # stall risers under shop windows
    for face, s, w in ((F, 0.35, 1.3), (F, 2.95, 0.75), (L, 0.35, 1.55), (L, 2.4, 1.55)):
        P.fbox(face, s, s + w, 0.55, 0.65, 0, 0.1, M["paint_green"])
    # upper floors
    for face, xs in ((F, (0.5, 2.65)), (L, (0.45, 2.85))):
        for s in xs:
            window(P, face, s, 3.95, 0.85, 1.75, M, head="cornice", rows=3)
            window(P, face, s, 6.95, 0.85, 1.55, M, style="arch", head="keystone", rows=2)
    ob = P.finish(C, 0.012)
    S = Parts("A_awnings")
    awning(S, F, 0.25, 3.15, 1.5, 0.95, 0.55, M, "awning_blue")
    awning(S, F, 2.85, 3.15, 0.95, 0.95, 0.55, M, "awning_blue")
    awning(S, L, 0.25, 3.15, 1.75, 0.95, 0.55, M, "awning_blue")
    awning(S, L, 2.3, 3.15, 1.75, 0.95, 0.55, M, "awning_blue")
    # hanging cafe sign on the corner
    S.beam(F.p(-0.05, 4.2, 0.05), L.p(D + 0.0, 4.2, 0.9), 0.05, 0.05, M["iron"], n=Z)
    S.cyl(L.p(D, 3.75, 0.75), 0.36, 0.06, M["sign"], rot=Euler((math.pi / 2, 0, 0)), segs=24)
    S.cyl(L.p(D, 3.75, 0.75), 0.4, 0.04, M["iron"], rot=Euler((math.pi / 2, 0, 0)), segs=24)
    S.finish(C, 0.006)
    gable_roof("A", C, x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, 9.42, 1.4, M, m="slate_warm", ridge="x",
               overhang=0.0, barge="stone", gable_timber=False, finial=False)
    return (x0, x1, y0, y1)


# ============================================================ B: turret house
def house_b():
    x0, x1, y0, y1 = -2.0, 1.4, -0.6, 3.4
    P = Parts("B_house")
    P.box(((x0 + x1) / 2, (y0 + y1) / 2, 1.6), (x1 - x0, y1 - y0, 3.2), M["brick_dark"])
    P.box(((x0 + x1) / 2, (y0 + y1) / 2, 5.9), (x1 - x0, y1 - y0, 5.4), M["plaster_warm"])
    F, W = faces(x0, x1, y0, y1)["front"]
    band(P, [(F, 0, W)], 3.2, M, "paint_rose", h=0.14, d=0.08)
    timber_frame(P, F, 1.15, W, 3.34, 8.6, M, m="paint_rose", posts=2, rails=1)
    window(P, F, 1.7, 4.0, 0.8, 1.5, M, frame="paint_cream", surround=None, head=None, rows=3)
    window(P, F, 1.7, 0.7, 1.2, 2.0, M, style="shop", glass="glass_shop", frame="paint_rose", head=None, sill=False, surround=None)
    P.fbox(F, 1.6, 3.05, 2.8, 3.15, 0, 0.12, M["paint_rose"])  # fascia
    P.finish(C, 0.01)
    # turret on the front-left corner
    T = Parts("B_turret")
    cx, cy, r, th = -1.75, -0.75, 1.05, 8.9
    T.cyl((cx, cy, 1.6), r, 3.2, M["brick_dark"], segs=32)
    T.cyl((cx, cy, 3.2 + (th - 3.2) / 2), r, th - 3.2, M["plaster"], segs=32)
    for zz, hh in ((3.2, 0.16), (6.1, 0.12), (th - 0.1, 0.2)):
        T.cyl((cx, cy, zz), r + 0.07, hh, M["paint_rose"], segs=32)
    T.cyl((cx, cy, 0.25), r + 0.06, 0.5, M["stone_dark"], segs=32)
    n = 16
    for i in range(n):  # vertical battens = timber cladding read
        a = math.pi * 0.35 + 2 * math.pi * i / n
        p = Vector((cx + math.cos(a) * (r + 0.025), cy + math.sin(a) * (r + 0.025), 0))
        T.box(p + Z * 4.65, (0.09, 0.06, 2.75), M["paint_rose"], Euler((0, 0, a)))
    for k, zz in enumerate((3.75, 6.6)):
        for a in (math.radians(-150), math.radians(-105), math.radians(-60)):
            u = Vector((-math.sin(a), math.cos(a), 0)) * -1
            nrm = Vector((math.cos(a), math.sin(a), 0))
            o = Vector((cx, cy, 0)) + nrm * (r - 0.02) - u * 0.32
            Ft = Face(o, u, nrm)
            window(T, Ft, 0.0, zz, 0.64, 1.6 if k == 0 else 1.45, M, frame="paint_cream", surround="paint_rose",
                   head=None, rows=3)
    # ground-floor shop window in the turret base, facing the corner
    a = math.radians(-105)
    u = -Vector((-math.sin(a), math.cos(a), 0))
    nrm = Vector((math.cos(a), math.sin(a), 0))
    Ft = Face(Vector((cx, cy, 0)) + nrm * (r - 0.05) - u * 0.55, u, nrm)
    window(T, Ft, 0, 0.75, 1.1, 2.0, M, style="arch", glass="glass_shop", frame="paint_rose", surround="stone", head="keystone", cols=2, rows=2)
    T.finish(C, 0.01)
    cone_roof("B", C, cx, cy, th, r + 0.3, 3.4, M, m="slate", scallop=True)
    gable_roof("B", C, x0, x1, y0, y1, 8.6, 2.6, M, m="slate", ridge="y", overhang=0.3, barge="paint_rose",
               gable_timber=True)
    Ch = Parts("B_chimney")
    chimney(Ch, 0.75, 2.6, 9.6, 12.4, M, pots=2)
    Ch.finish(C, 0.01)
    return (x0, x1, y0, y1)


# ============================================================ C: jettied Tudor shop
def house_c():
    x0, x1, y0, y1 = 1.4, 4.7, -1.9, 2.8
    jet = 0.4
    P = Parts("C_house")
    P.box(((x0 + x1) / 2, (y0 + y1) / 2, 1.6), (x1 - x0, y1 - y0, 3.2), M["brick"])
    P.box(((x0 + x1) / 2, (y0 - jet + y1) / 2, 4.8), (x1 - x0 + 0.1, y1 - y0 + jet, 3.2), M["plaster"])
    F0, W = faces(x0, x1, y0, y1)["front"]
    F1 = Face((x0 - 0.05, y0 - jet, 0), X, -Y)
    W1 = W + 0.1
    band(P, [(F0, 0, W)], 0.0, M, "stone_dark", h=0.35, d=0.05)
    # jetty beam + corbels
    P.fbox(F1, -0.05, W1 + 0.05, 3.08, 3.32, 0, 0.12, M["paint_green"])
    for s in (0.15, W / 2, W - 0.15):
        P.beam(F0.p(s, 2.35, 0.0), F0.p(s, 3.08, jet + 0.05), 0.14, 0.12, M["paint_green"], n=X)
    xs = timber_frame(P, F1, 0, W1, 3.32, 6.4, M, m="paint_green", posts=3, rails=1, braces=False)
    for s0, s1 in zip(xs[:-1], xs[1:]):
        window(P, F1, s0 + 0.2, 3.85, s1 - s0 - 0.4, 1.35, M, frame="paint_cream", surround=None, head=None,
               cols=2, rows=2, sill=True)
    # ground floor: bow-ish shopfront + door
    window(P, F0, 0.25, 0.65, 1.9, 2.15, M, style="shop", glass="glass_shop", frame="paint_green", surround=None,
           head=None, sill=False, cols=4)
    P.fbox(F0, 0.25, 2.15, 0.35, 0.65, 0, 0.12, M["paint_green"])
    P.fbox(F0, 0.1, 2.3, 2.8, 3.08, 0, 0.16, M["paint_green"])  # fascia
    P.fbox(F0, 0.3, 2.1, 2.84, 3.04, 0.16, 0.18, M["sign"])
    door(P, F0, 2.45, 0.35, 0.8, 2.3, M, paint="paint_navy", surround="paint_green", steps=0)
    # visible left flank
    Lf, D = faces(x0, x1, y0, y1)["left"]
    window(P, Lf, D - 1.3, 3.9, 0.7, 1.3, M, frame="paint_cream", surround="paint_green", head=None)
    P.finish(C, 0.01)
    gable_roof("C", C, x0 - 0.05, x1 + 0.05, y0 - jet, y1, 6.4, 3.0, M, m="slate", ridge="y", overhang=0.3,
               barge="paint_green", gable_timber=True)
    # dormer-ish hanging lantern + bracket sign
    S = Parts("C_sign")
    S.beam(F0.p(W + 0.05, 3.6, 0.0), F0.p(W + 0.05, 3.6, 0.9), 0.04, 0.04, M["iron"], n=Z)
    S.box(F0.p(W + 0.05, 3.2, 0.6), (0.04, 0.55, 0.65), M["sign"], F0.rot())
    S.finish(C, 0.005)
    return (x0, x1, y0 - jet, y1)


# ============================================================ D: small gabled shop
def house_d():
    x0, x1, y0, y1 = 4.7, 6.7, -1.1, 3.0
    P = Parts("D_house")
    P.box(((x0 + x1) / 2, (y0 + y1) / 2, 3.0), (x1 - x0, y1 - y0, 6.0), M["plaster_warm"])
    F, W = faces(x0, x1, y0, y1)["front"]
    Rf, D = faces(x0, x1, y0, y1)["right"]
    band(P, [(F, 0, W), (Rf, 0, D)], 0.0, M, "stone_dark", h=0.4, d=0.05)
    timber_frame(P, F, 0, W, 2.9, 6.0, M, m="paint_navy", posts=2, rails=1)
    window(P, F, 0.25, 3.6, 0.6, 1.3, M, frame="paint_cream", surround=None, head=None)
    window(P, F, 1.15, 3.6, 0.6, 1.3, M, frame="paint_cream", surround=None, head=None)
    window(P, F, 0.2, 0.6, 1.6, 2.0, M, style="shop", glass="glass_shop", frame="paint_navy", surround=None, head=None, sill=False)
    P.fbox(F, 0.1, 1.9, 2.6, 2.9, 0, 0.14, M["paint_navy"])
    P.fbox(F, 0.2, 1.8, 0.4, 0.6, 0, 0.1, M["paint_navy"])
    window(P, Rf, 1.4, 3.6, 0.6, 1.3, M, frame="paint_cream", surround=None, head=None)
    P.finish(C, 0.01)
    S = Parts("D_awning")
    awning(S, F, 0.1, 2.55, 1.8, 0.9, 0.5, M, "awning_red")
    S.finish(C, 0.005)
    gable_roof("D", C, x0, x1, y0, y1, 6.0, 2.2, M, m="slate_warm", ridge="y", overhang=0.25, barge="paint_navy",
               gable_timber=True)
    Ch = Parts("D_chimney")
    chimney(Ch, 6.1, 2.2, 6.5, 9.0, M, w=0.6, d=0.45, pots=3)
    Ch.finish(C, 0.01)
    return (x0, x1, y0, y1)


fp = [house_a(), house_b(), house_c(), house_d()]
fp.append((-2.8, -0.7, -1.8, -0.6))  # turret footprint
diorama_base(C, -7.6, 7.6, -5.4, 3.9, M, r=1.3, holes=fp)

# street furniture
lamp_post(C, -1.0, -3.2, M, h=3.5, heads=2, name="LampA")
lamp_post(C, 4.6, -3.7, M, h=3.3, heads=1, name="LampB")
bench(C, 1.0, -4.3, 0.0, M, name="Bench")
poster_column(C, 3.0, -3.3, M)
tree(C, -6.6, -2.6, M, h=5.0, crown=1.5, name="TreeA", seed_=4)
tree(C, 6.6, -4.0, M, h=3.4, crown=1.0, clusters=5, leaves_per=2500, name="TreeB", seed_=9)
Rl = Parts("Terrace_rail")
railing(Rl, (-6.95, -1.75, 0.08), (-6.95, -3.9, 0.08), 0.9, M)
railing(Rl, (-6.95, -3.9, 0.08), (-3.9, -3.9, 0.08), 0.9, M)
Rl.finish(C, 0.004)
# cafe tables
Tb = Parts("Tables")
for (tx, ty) in ((-5.6, -2.6), (-4.5, -3.2), (-6.1, -3.4)):
    Tb.cyl((tx, ty, 0.36), 0.03, 0.7, M["iron"], segs=8)
    Tb.cyl((tx, ty, 0.05), 0.22, 0.03, M["iron"], segs=12)
    Tb.cyl((tx, ty, 0.73), 0.33, 0.03, M["stone"], segs=20)
    for a in (0.4, 3.0):
        cx, cy = tx + math.cos(a) * 0.55, ty + math.sin(a) * 0.55
        Tb.cyl((cx, cy, 0.23), 0.02, 0.46, M["iron"], segs=6)
        Tb.cyl((cx, cy, 0.46), 0.2, 0.03, M["wood_light"], segs=14)
Tb.finish(C, 0.004)
# barrels + crates by the small shop
Bx = Parts("Barrels")
for (bx_, by_) in ((6.95, -1.6), (6.55, -1.85)):
    Bx.cyl((bx_, by_, 0.38), 0.27, 0.76, M["wood_light"], r2=0.27, segs=16)
    for zz in (0.12, 0.64):
        Bx.cyl((bx_, by_, zz), 0.285, 0.05, M["iron"], segs=16)
Bx.box((5.2, -1.75, 0.22), (0.5, 0.45, 0.44), M["wood_light"], Euler((0, 0, 0.2)))
Bx.finish(C, 0.008)

# ---------------------------------------------------------------- look-dev
render_setup(res=(960, 540) if PREVIEW else (1920, 1080), samples=48 if PREVIEW else 160)
world_backdrop()
sun(rot_deg=(58, 0, -68), energy=4.0, angle=2.0)
area((12, -6, 9), (0, 0, 3), energy=350, size=8, color=(0.6, 0.72, 1.0), name="Fill")
area((-4, 10, 12), (0, 0, 5), energy=700, size=6, color=(1.0, 0.85, 0.7), name="Rim")
cams = {
    "main": ((-12.5, -33.0, 16.0), (0.6, 0.0, 4.4), 50),
    "close": ((-6.5, -11.5, 2.6), (-1.0, -1.0, 2.4), 35),
    "right": ((16.0, -20.0, 10.0), (1.0, 0.5, 3.6), 50),
}
loc, tgt, lens = cams[CAM]
camera(loc, tgt, lens=lens)
compositor(0.2)
stats()
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
render(OUT)
print("DONE")
