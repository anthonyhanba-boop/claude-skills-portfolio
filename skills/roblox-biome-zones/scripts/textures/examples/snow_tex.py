# Snowy taiga textures: checkered snow floor (recoloured from the jungle grass stud tile, same stud shape),
# and light blended stone / snow-rim cliff tiles from natural_tex.tile().
import sys, os, numpy as np
from PIL import Image
L = os.path.expanduser("~/Documents/Unstable Kit Models/Lobby/textures")
src = np.asarray(Image.open(os.path.join(L, "jgrass_studs.png")).convert("RGB"), float)
lum = src.mean(axis=2); k = lum / np.median(lum)
k = 1 + (k - 1) * 0.55                                   # keep the stud shading, a bit softer
base = np.array([232, 240, 249], float)
img = np.clip(base[None, None, :] * k[..., None], 0, 255)
img[..., 2] = np.clip(img[..., 2] + (1 - k) * 18, 0, 255)  # shadows lean blue
Image.fromarray(img.astype(np.uint8)).save(os.path.join(L, "snow_studs.png"))
sys.argv = ["x", L]
code = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "natural_tex.py")).read()
code = code[:code.index('DIRT=[')]                     # just the helpers
exec(code)
FDIRT = [(122, 86, 58), (138, 98, 66), (152, 110, 74), (166, 122, 84), (178, 134, 96)]   # light, cool dirt
SNOWLIP = ((242, 247, 252), (226, 236, 248))
EX = [((150, 154, 162), 12, 3), ((112, 78, 52), 8, 2), ((226, 236, 248), 10, 2)]
tile("frost_nat", FDIRT, 61, extras=EX)
tile("frost_natrim", FDIRT, 62, SNOWLIP, EX)
print("ok")
