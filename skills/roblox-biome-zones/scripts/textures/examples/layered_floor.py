# Non-repeating floors, layered: (1) a plain base stud tile (8 studs) with nothing distinctive to repeat,
# (2) patch-material stud tiles (8 studs) used on world-space noise patch parts, (3) a sparse RGBA speck overlay
# (64 studs, 16 px/stud) applied with a random offset per floor section.
import sys, os, random, numpy as np
from PIL import Image
L = os.path.expanduser("~/Documents/Unstable Kit Models/Lobby/textures")
sys.argv = ["x", L]
code = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "natural_tex.py")).read()
exec(code[:code.index('def field(')])
M8 = MUL[:256, :256]                                   # stud shading for 8 studs at 32 px/stud

def base(name, col, seed, jitter=.04, checker=True):
    r = random.Random(seed)
    img = np.zeros((256, 256, 3))
    for y in range(8):
        for x in range(8):
            k = ((1.035 if ((x // 4) + (y // 4)) % 2 == 0 else .965) if checker else 1) * r.uniform(1 - jitter, 1 + jitter)
            img[y * 32:(y + 1) * 32, x * 32:(x + 1) * 32] = np.array(col, float) * k
    Image.fromarray(np.clip(img * M8[..., None], 0, 255).astype(np.uint8)).save(os.path.join(L, name + ".png"))

M16 = np.asarray(Image.fromarray((M8 / M8.max() * 255).astype(np.uint8)).resize((128, 128), Image.BILINEAR), float) / 255 * M8.max()
def specks(name, cols, count, seed, clump=3):
    r = random.Random(seed)
    rgb = np.zeros((1024, 1024, 3)); a = np.zeros((1024, 1024))
    sh = np.tile(M16, (8, 8))
    for _ in range(count):
        cx, cy = r.randrange(64), r.randrange(64); col = r.choice(cols)
        for _ in range(r.randint(1, clump)):
            x, y = (cx + r.randint(-1, 1)) % 64, (cy + r.randint(-1, 1)) % 64
            c = np.array(col, float) * r.uniform(.9, 1.1)
            rgb[y * 16:(y + 1) * 16, x * 16:(x + 1) * 16] = c
            a[y * 16:(y + 1) * 16, x * 16:(x + 1) * 16] = 255
    out = np.dstack([np.clip(rgb * sh[..., None], 0, 255), a]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(os.path.join(L, name + ".png"))

# deep dark
base("lf_deep_base", (22, 64, 78), 1); base("lf_deep_pool", (12, 38, 48), 2, .06, False)
specks("lf_deep_specks", [(60, 214, 232), (110, 236, 248)], 70, 3, 3)
# nether
base("lf_nether_base", (124, 40, 36), 4); base("lf_nether_soul", (92, 70, 54), 5, .07, False); base("lf_nether_dark", (90, 26, 26), 6, .06, False)
specks("lf_nether_specks", [(255, 150, 40), (240, 110, 30), (232, 222, 214)], 60, 7, 2)
# warped
base("lf_warped_base", (24, 104, 100), 8); base("lf_warped_red", (112, 36, 34), 9, .06, False)
specks("lf_warped_specks", [(70, 230, 210), (150, 255, 236), (70, 230, 210), (230, 60, 70)], 90, 10, 3)
print("ok")
