# The Sift: layered floor textures (coral base, light pink + teal moss patches, specks) + natural wall tiles.
import sys, os, random, numpy as np
from PIL import Image
L = os.path.expanduser("~/Documents/Unstable Kit Models/Lobby/textures")
HERE = os.path.dirname(os.path.abspath(__file__))
lf = open(os.path.join(HERE, "layered_floor.py")).read()
exec(lf[:lf.index("# deep dark")])
nt = open(os.path.join(HERE, "natural_tex.py")).read()
exec(nt[nt.index("def field("):nt.index("DIRT=[")])
base("lf_sift_base", (230, 110, 112), 91)
base("lf_sift_pink", (246, 152, 150), 92, .06, False)
base("lf_sift_moss", (58, 150, 136), 93, .07, False)
specks("lf_sift_specks", [(255, 196, 196), (250, 250, 250), (120, 220, 200), (200, 70, 80)], 80, 94, 3)
ROCK = [(150, 50, 52), (168, 60, 60), (184, 70, 68), (198, 82, 78), (212, 96, 90)]
tile("sift_nat", ROCK, 95, extras=[((130, 42, 46), 12, 4), ((226, 120, 112), 8, 3), ((70, 150, 136), 4, 2)])
tile("sift_natrim", ROCK, 96, ((232, 116, 116), (246, 150, 148)), [((130, 42, 46), 12, 4)])
print("ok")
