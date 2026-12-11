"""Crash Works painted UI kit: window frame, card faces, 9-slice buttons, ribbon, glow.
Everything is drawn at 2x and downsampled for clean antialiasing."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = os.path.join(os.path.dirname(__file__), "kit")
os.makedirs(OUT, exist_ok=True)
INK = (24, 22, 38, 255)
rng = random.Random(7)


def rr_mask(size, box, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255)
    return m


def vgrad(size, top, bot, box=None):
    w, h = size
    a = np.linspace(0, 1, h)[:, None, None]
    t, b = np.array(top, float), np.array(bot, float)
    img = (t * (1 - a) + b * a).repeat(w, 1)
    return Image.fromarray(img.astype(np.uint8), "RGB").convert("RGBA")


def radial(size, inner, outer, cx=0.5, cy=0.45, power=1.2):
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt(((x - cx * w) / (w * 0.75)) ** 2 + ((y - cy * h) / (h * 0.75)) ** 2)
    d = np.clip(d, 0, 1) ** power
    i, o = np.array(inner, float), np.array(outer, float)
    img = i * (1 - d[..., None]) + o * d[..., None]
    return Image.fromarray(img.astype(np.uint8), "RGB").convert("RGBA")


def noise(size, amt=10, seed=1):
    r = np.random.default_rng(seed)
    n = r.normal(0, amt, (size[1], size[0])).astype(np.int16)
    return n


def add_noise(img, amt=8, seed=1, mask=None):
    a = np.array(img).astype(np.int16)
    n = noise(img.size, amt, seed)
    for c in range(3):
        a[..., c] = np.clip(a[..., c] + n, 0, 255)
    out = Image.fromarray(a.astype(np.uint8), "RGBA")
    if mask is not None:
        img = img.copy(); img.paste(out, (0, 0), mask); return img
    return out


def paste_masked(dst, src, mask):
    dst.paste(src, (0, 0), mask)


def shrink(m, px):
    return m.filter(ImageFilter.MinFilter(px * 2 + 1)) if px > 0 else m


def inner_bevel(img, mask, light=70, dark=70, width=6, blur=3):
    """Lighten top-left inside edge, darken bottom-right inside edge."""
    inner = shrink(mask, width)
    edge = ImageChops.subtract(mask, inner).filter(ImageFilter.GaussianBlur(blur))
    w, h = img.size
    off_hi = ImageChops.offset(mask, width, width)
    hi = ImageChops.subtract(mask, off_hi).filter(ImageFilter.GaussianBlur(blur))
    off_lo = ImageChops.offset(mask, -width, -width)
    lo = ImageChops.subtract(mask, off_lo).filter(ImageFilter.GaussianBlur(blur))
    hi = ImageChops.multiply(hi, mask)
    lo = ImageChops.multiply(lo, mask)
    white = Image.new("RGBA", img.size, (255, 255, 240, 255))
    black = Image.new("RGBA", img.size, (10, 8, 24, 255))
    img.paste(white, (0, 0), hi.point(lambda v: v * light // 255))
    img.paste(black, (0, 0), lo.point(lambda v: v * dark // 255))


def outline(img, mask, px, color=INK):
    big = mask.filter(ImageFilter.MaxFilter(px * 2 + 1))
    layer = Image.new("RGBA", img.size, color)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(layer, (0, 0), big)
    return Image.alpha_composite(out, img)


def drop_shadow(img, mask, dy, alpha=120, blur=0):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    m = ImageChops.offset(mask, 0, dy)
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    sh.paste((8, 6, 18, alpha), (0, 0), m)
    return Image.alpha_composite(sh, img)


def rivet(d_img, cx, cy, r):
    S = int(r * 2 + 8)
    t = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse([4, 4, S - 4, S - 4], fill=255)
    body = radial((S, S), (226, 232, 244), (96, 104, 124), 0.38, 0.34, 1.0)
    t.paste(body, (0, 0), m)
    ImageDraw.Draw(t).ellipse([4, 4, S - 4, S - 4], outline=INK, width=max(2, int(r * 0.28)))
    ImageDraw.Draw(t).ellipse([S * 0.33, S * 0.27, S * 0.47, S * 0.41], fill=(255, 255, 255, 230))
    d_img.alpha_composite(t, (int(cx - S / 2), int(cy - S / 2)))


def hazard(size, stripe=56, yellow=(255, 200, 30), black=(34, 30, 42)):
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    band = (((x + y) // stripe) % 2 == 0)
    img = np.zeros((h, w, 3), np.uint8)
    img[band] = yellow
    img[~band] = black
    im = Image.fromarray(img, "RGB").convert("RGBA")
    # vertical shading: light top, dark bottom
    sh = vgrad(size, (255, 255, 255), (0, 0, 0))
    a = np.array(im).astype(float)
    s = np.array(sh)[..., 0].astype(float) / 255
    k = (s - 0.5) * 0.35
    for c in range(3):
        a[..., c] = np.clip(a[..., c] * (1 + k), 0, 255)
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    # chipped paint flecks
    d = ImageDraw.Draw(im)
    for _ in range(int(w * h / 2600)):
        px, py = rng.randrange(w), rng.randrange(h)
        rr = rng.choice([2, 3, 3, 4, 5])
        d.ellipse([px, py, px + rr * 2, py + rr], fill=(70, 64, 70, 255) if rng.random() < .5 else (255, 230, 120, 255))
    return im


def diamond_plate(size, base=(44, 50, 64), step=76):
    w, h = size
    img = vgrad(size, tuple(min(255, c + 10) for c in base), tuple(max(0, c - 14) for c in base))
    d = ImageDraw.Draw(img)
    for j, yy in enumerate(range(-step, h + step, step // 2)):
        off = (step // 2) if j % 2 else 0
        for xx in range(-step + off, w + step, step):
            cx, cy = xx, yy
            L, Wd = step * 0.34, step * 0.1
            # diagonal raised tread: highlight upper-left, shadow lower-right
            ang = math.radians(45 if j % 2 else -45)
            dx, dy = math.cos(ang) * L, math.sin(ang) * L
            nx, ny = -math.sin(ang) * Wd, math.cos(ang) * Wd
            poly = [(cx - dx - nx, cy - dy - ny), (cx + dx - nx, cy + dy - ny), (cx + dx + nx, cy + dy + ny), (cx - dx + nx, cy - dy + ny)]
            d.polygon([(p[0] + 2, p[1] + 3) for p in poly], fill=tuple(max(0, c - 12) for c in base) + (255,))
            d.polygon(poly, fill=tuple(min(255, c + 13) for c in base) + (255,))
    return add_noise(img, 5, 3)


# ------------------------------------------------------------------ window frame
def frame():
    W, H = 2048, 1472  # 2x of 1024x736
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    outer_box = (40, 96, W - 40, H - 40)
    om = rr_mask((W, H), outer_box, 70)
    steel = vgrad((W, H), (112, 124, 146), (62, 70, 90))
    steel = add_noise(steel, 7, 11)
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    body.paste(steel, (0, 0), om)
    inner_bevel(body, om, light=120, dark=140, width=12, blur=5)
    # inner well
    well_box = (96, 236, W - 96, H - 96)
    wm = rr_mask((W, H), well_box, 40)
    plate = diamond_plate((W, H))
    body.paste(Image.new("RGBA", (W, H), INK), (0, 0), wm.filter(ImageFilter.MaxFilter(13)))
    body.paste(plate, (0, 0), wm)
    # inner shadow at top of the well
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rectangle([0, 0, W, well_box[1] + 34], fill=200)
    sh = ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(18)), wm)
    body.paste((6, 6, 16, 255), (0, 0), sh.point(lambda v: v * 150 // 255))
    # rivets on the rim
    for x in list(range(150, W - 100, 230)):
        rivet(body, x, H - 68, 16)
    for y in range(330, H - 120, 220):
        rivet(body, 68, y, 16); rivet(body, W - 68, y, 16)
    body = outline(body, om, 9)
    body = drop_shadow(body, om.filter(ImageFilter.MaxFilter(19)), 22, 150)
    img = Image.alpha_composite(img, body)
    # hazard ledge across the top, overhanging the sides
    lb = (8, 92, W - 8, 236)
    lm = rr_mask((W, H), lb, 34)
    hz = hazard((W, H), 64)
    ledge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ledge.paste(hz, (0, 0), lm)
    inner_bevel(ledge, lm, light=150, dark=150, width=10, blur=4)
    # steel caps on the ledge ends
    for cx in (8, W - 8 - 150):
        cm = rr_mask((W, H), (cx, 86, cx + 150, 242), 30)
        cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cap.paste(vgrad((W, H), (150, 162, 184), (72, 80, 100)), (0, 0), cm)
        inner_bevel(cap, cm, 150, 150, 9, 4)
        cap = outline(cap, cm, 8)
        ledge = Image.alpha_composite(ledge, cap)
        rivet(ledge, cx + 48, 164, 15); rivet(ledge, cx + 102, 164, 15)
    ledge = outline(ledge, lm.filter(ImageFilter.MaxFilter(13)), 8)
    ledge = drop_shadow(ledge, lm, 18, 140)
    img = Image.alpha_composite(img, ledge)
    # title plate (dark, left) – text goes on it in Roblox
    tb = (200, 30, 1010, 214)
    tm = rr_mask((W, H), tb, 40)
    tp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tp.paste(vgrad((W, H), (52, 58, 84), (24, 26, 42)), (0, 0), tm)
    inner_bevel(tp, tm, 90, 120, 9, 4)
    tp = outline(tp, tm, 9)
    tp = drop_shadow(tp, tm, 14, 150)
    img = Image.alpha_composite(img, tp)
    img = img.resize((1024, 736), Image.LANCZOS)
    img.save(os.path.join(OUT, "frame.png"))
    print("frame", img.size)


# ------------------------------------------------------------------ card faces
CARD = {
    "orange": ((255, 196, 72), (226, 70, 30)),
    "magenta": ((255, 120, 210), (186, 26, 120)),
    "blue": ((110, 210, 255), (30, 88, 210)),
    "green": ((170, 245, 110), (32, 150, 60)),
    "purple": ((200, 140, 255), (96, 40, 190)),
    "gold": ((255, 236, 120), (232, 140, 20)),
}


def card(name, inner, outer):
    W, H = 1024, 768
    img = radial((W, H), inner, outer, 0.5, 0.42, 1.25)
    # soft rays
    rays = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(rays)
    cx, cy = W * 0.5, H * 0.42
    for k in range(14):
        a0 = k * (2 * math.pi / 14)
        a1 = a0 + math.pi / 28
        R = 1400
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=40)
    rays = rays.filter(ImageFilter.GaussianBlur(6))
    img.paste((255, 255, 230, 255), (0, 0), rays)
    # sparkles
    d2 = ImageDraw.Draw(img)
    for _ in range(16):
        x, y, s = rng.randrange(40, W - 40), rng.randrange(40, H - 40), rng.choice([8, 10, 14, 18])
        col = (255, 255, 235, rng.randrange(70, 150))
        d2.polygon([(x, y - s), (x + s * .28, y - s * .28), (x + s, y), (x + s * .28, y + s * .28), (x, y + s), (x - s * .28, y + s * .28), (x - s, y), (x - s * .28, y - s * .28)], fill=col)
    # floor band
    fl = Image.new("L", (W, H), 0)
    ImageDraw.Draw(fl).rectangle([0, int(H * 0.8), W, H], fill=255)
    fl = fl.filter(ImageFilter.GaussianBlur(30))
    img.paste((0, 0, 0, 255), (0, 0), fl.point(lambda v: v * 70 // 255))
    # vignette
    y, x = np.mgrid[0:H, 0:W]
    v = np.clip(((x / W - .5) ** 2 + (y / H - .45) ** 2) * 2.2, 0, 1) ** 1.6
    vm = Image.fromarray((v * 120).astype(np.uint8), "L")
    img.paste((20, 8, 30, 255), (0, 0), vm)
    img = add_noise(img, 3, 5)
    img = img.resize((512, 384), Image.LANCZOS)
    img.save(os.path.join(OUT, f"card_{name}.png"))
    print("card", name)


# ------------------------------------------------------------------ buttons (9-slice)
BTN = {
    "green": ((150, 238, 70), (38, 168, 46), (22, 112, 34)),
    "yellow": ((255, 228, 80), (246, 160, 20), (170, 96, 10)),
    "red": ((255, 110, 96), (214, 36, 44), (140, 16, 30)),
    "blue": ((110, 200, 255), (34, 118, 232), (20, 66, 150)),
    "steel": ((170, 182, 204), (92, 102, 124), (52, 58, 76)),
}


def button(name, top, bot, lip):
    W, H = 512, 240  # 2x of 256x120
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    face_box = (18, 14, W - 18, H - 40)
    lip_box = (18, 34, W - 18, H - 18)
    lm = rr_mask((W, H), lip_box, 60)
    fm = rr_mask((W, H), face_box, 60)
    allm = ImageChops.lighter(lm, fm)
    lipl = Image.new("RGBA", (W, H), lip + (255,))
    img.paste(lipl, (0, 0), lm)
    face = vgrad((W, H), top, bot)
    img.paste(face, (0, 0), fm)
    # glossy band
    gm = rr_mask((W, H), (44, 26, W - 44, 88), 34).filter(ImageFilter.GaussianBlur(3))
    img.paste((255, 255, 255, 255), (0, 0), gm.point(lambda v: v * 95 // 255))
    inner_bevel(img, fm, 60, 50, 6, 3)
    img = outline(img, allm, 9)
    img = img.resize((256, 120), Image.LANCZOS)
    img.save(os.path.join(OUT, f"btn_{name}.png"))
    print("btn", name)


def ribbon():
    W, H = 1024, 160  # 2x of 512x80
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    box = (20, 20, W - 20, H - 26)
    m = rr_mask((W, H), box, 40)
    img.paste(vgrad((W, H), (58, 64, 92), (26, 28, 46)), (0, 0), m)
    gl = rr_mask((W, H), (box[0] + 70, box[3] - 20, box[2] - 70, box[3] - 12), 4)
    img.paste((255, 200, 40, 255), (0, 0), gl)
    inner_bevel(img, m, 90, 110, 8, 3)
    for cx in (box[0] + 40, box[2] - 40):
        rivet(img, cx, (box[1] + box[3]) // 2, 14)
    img = outline(img, m, 8)
    img = drop_shadow(img, m, 10, 140)
    img = img.resize((512, 80), Image.LANCZOS)
    img.save(os.path.join(OUT, "ribbon.png"))
    print("ribbon")


def glow():
    W = 256
    y, x = np.mgrid[0:W, 0:W]
    d = np.sqrt((x - W / 2) ** 2 + (y - W / 2) ** 2) / (W / 2)
    a = np.clip(1 - d, 0, 1) ** 2.2
    img = np.zeros((W, W, 4), np.uint8)
    img[..., :3] = 255
    img[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(os.path.join(OUT, "glow.png"))
    print("glow")


def rbx_glyph():
    """Our own price glyph: chunky hex nut, cream with ink outline."""
    W = 256
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    m = Image.new("L", (W, W), 0)
    pts = [(W / 2 + 104 * math.cos(math.radians(60 * k + 30)), W / 2 + 104 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    ImageDraw.Draw(m).polygon(pts, fill=255)
    hole = Image.new("L", (W, W), 0)
    ImageDraw.Draw(hole).rounded_rectangle([W / 2 - 34, W / 2 - 34, W / 2 + 34, W / 2 + 34], 8, fill=255)
    m = ImageChops.subtract(m, hole)
    img.paste(vgrad((W, W), (255, 255, 245), (214, 224, 210)), (0, 0), m)
    img = outline(img, m, 14)
    img.save(os.path.join(OUT, "glyph.png"))
    print("glyph")


if __name__ == "__main__":
    frame()
    for k, (a, b) in CARD.items():
        card(k, a, b)
    for k, v in BTN.items():
        button(k, *v)
    ribbon(); glow(); rbx_glyph()
