"""Pixel-voxel sticker renderer (Crash Works shop art).
Cells are flat blocks with a small bevel, regions get a light top-left / dark bottom-right
tone, different parts get a thin dark seam, and the silhouette gets a thick ink outline
plus a hard drop shadow."""
import colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK = (24, 22, 38)


def tone(c, dv, ds=0.0, dh=0.0):
    r, g, b = [v / 255 for v in c[:3]]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h + dh) % 1
    s = min(1, max(0, s + ds))
    v = min(1, max(0, v + dv))
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))


def _toward(c, target, amt):
    h = colorsys.rgb_to_hsv(*[v / 255 for v in c[:3]])[0]
    d = ((target - h + 0.5) % 1) - 0.5
    return max(-amt, min(amt, d))


def lite(c, k=0.16):
    """Highlight: brighter, less saturated, hue pulled toward yellow (60 deg)."""
    return tone(c, k, -0.14, _toward(c, 1 / 6, 0.035))


def dark(c, k=0.2):
    """Shadow: darker, richer, hue pulled toward blue/violet (240 deg)."""
    return tone(c, -k, 0.1, _toward(c, 2 / 3, 0.04))


class Pix:
    def __init__(self, w, h=None):
        self.w, self.h = w, (h or w)
        self.col = np.zeros((self.h, self.w, 3), np.uint8)
        self.part = np.zeros((self.h, self.w), np.int32)
        self.flat = np.zeros((self.h, self.w), bool)
        self.np = 0

    # ---- masks (sub-cell coordinates, rasterised at cell centres)
    def m_poly(self, pts):
        im = Image.new("L", (self.w * 8, self.h * 8))
        ImageDraw.Draw(im).polygon([(x * 8, y * 8) for x, y in pts], fill=255)
        return self._down(im)

    def m_ell(self, cx, cy, rx, ry=None):
        ry = rx if ry is None else ry
        im = Image.new("L", (self.w * 8, self.h * 8))
        ImageDraw.Draw(im).ellipse([(cx - rx) * 8, (cy - ry) * 8, (cx + rx) * 8, (cy + ry) * 8], fill=255)
        return self._down(im)

    def m_rect(self, x0, y0, x1, y1):
        m = np.zeros((self.h, self.w), bool)
        m[max(0, y0):min(self.h, y1 + 1), max(0, x0):min(self.w, x1 + 1)] = True
        return m

    def m_rows(self, rows, x0, y0, ch="#"):
        m = np.zeros((self.h, self.w), bool)
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c == ch and 0 <= y0 + j < self.h and 0 <= x0 + i < self.w:
                    m[y0 + j, x0 + i] = True
        return m

    def _down(self, im):
        a = np.array(im.resize((self.w, self.h), Image.BOX)) > 110
        return a

    # ---- painting
    def fill(self, m, base, shade=True, part=True, flat=False, depth=1, gloss=False):
        """Paint a region. New part id unless part=False (continues current)."""
        if part:
            self.np += 1
        pid = self.np
        base = tuple(base)
        lt, dk = lite(base), dark(base)
        up = np.zeros_like(m); up[1:] = m[:-1]
        lf = np.zeros_like(m); lf[:, 1:] = m[:, :-1]
        dn = np.zeros_like(m); dn[:-1] = m[1:]
        rt = np.zeros_like(m); rt[:, :-1] = m[:, 1:]
        self.col[m] = base
        if shade:
            if depth >= 2:
                up2 = np.zeros_like(m); up2[2:] = m[:-2]
                dn2 = np.zeros_like(m); dn2[:-2] = m[2:]
                self.col[m & ~dn2] = tone(base, -0.08, 0.04)
            self.col[m & ~dn] = dk
            self.col[m & ~rt & dn] = tone(base, -0.1, 0.04)
            self.col[m & ~up] = lt
            self.col[m & ~lf & up] = tone(base, 0.07, -0.05)
        self.part[m] = pid
        self.flat[m] = flat
        if gloss and m.any():
            ys, xs = m.nonzero()
            y0 = ys.min()
            for k, yy in enumerate((y0 + 1, y0 + 2)):
                row = xs[ys == yy]
                if len(row):
                    x0 = row.min() + 1
                    n = 2 if k == 0 else 1
                    for xx in range(x0, x0 + n):
                        if m[yy, xx]:
                            self.col[yy, xx] = tone(base, 0.35, -0.45)
        return pid

    def paint(self, m, base):
        """Recolour inside current parts without a new part (details)."""
        self.col[m & (self.part > 0)] = base

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and self.part[y, x] > 0:
            self.col[y, x] = c

    # ---- render
    def render(self, out=512, B=24, outline=0.5, seam=0.14, pad=None, shadow=0.32, ink=INK):
        H, W = self.h, self.w
        pad = pad or int(B * 1.2)
        cw, ch = W * B + pad * 2, H * B + pad * 2
        img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        bev = max(2, int(B * 0.16))
        sw = max(2, int(B * seam))
        for y in range(H):
            for x in range(W):
                p = self.part[y, x]
                if not p:
                    continue
                c = tuple(int(v) for v in self.col[y, x])
                x0, y0 = pad + x * B, pad + y * B
                x1, y1 = x0 + B - 1, y0 + B - 1
                d.rectangle([x0, y0, x1, y1], fill=c)
                if not self.flat[y, x]:
                    d.rectangle([x0, y0, x1, y0 + bev - 1], fill=tone(c, 0.06, -0.04))
                    d.rectangle([x0, y1 - bev + 1, x1, y1], fill=tone(c, -0.06, 0.03))
                # seams against other parts
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H:
                        q = self.part[ny, nx]
                        if q and q != p:
                            if dx == 1: d.rectangle([x1 - sw + 1, y0, x1, y1], fill=ink)
                            if dx == -1: d.rectangle([x0, y0, x0 + sw - 1, y1], fill=ink)
                            if dy == 1: d.rectangle([x0, y1 - sw + 1, x1, y1], fill=ink)
                            if dy == -1: d.rectangle([x0, y0, x1, y0 + sw - 1], fill=ink)
        alpha = img.split()[3].point(lambda v: 255 if v > 0 else 0)
        r = int(B * outline)
        k = 2 * r + 1
        ol = alpha.filter(ImageFilter.MaxFilter(k if k % 2 else k + 1))
        # round the outline a touch so it reads as a sticker, not a stair
        ol = ol.filter(ImageFilter.GaussianBlur(B * 0.08)).point(lambda v: 255 if v > 100 else 0)
        base = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        if shadow:
            sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            shm = Image.new("L", (cw, ch), 0)
            shm.paste(ol, (0, int(B * shadow)))
            sh.paste((10, 8, 20, 120), (0, 0), shm)
            base = Image.alpha_composite(base, sh)
        inkl = Image.new("RGBA", (cw, ch), ink + (255,))
        base.paste(inkl, (0, 0), ol)
        base = Image.alpha_composite(base, img)
        # fit into a square canvas
        bb = base.getbbox()
        base = base.crop(bb)
        s = out / max(base.size) * 0.98
        base = base.resize((max(1, int(base.size[0] * s)), max(1, int(base.size[1] * s))), Image.LANCZOS)
        canvas = Image.new("RGBA", (out, out), (0, 0, 0, 0))
        canvas.paste(base, ((out - base.size[0]) // 2, (out - base.size[1]) // 2), base)
        return canvas

    def render_wide(self, w_out, B=24, **kw):
        """Non-square output (strips like the garland). Keeps aspect."""
        img = self.render(out=max(w_out, 64) * 2, B=B, **kw)
        bb = img.getbbox()
        img = img.crop(bb)
        s = w_out / img.size[0]
        return img.resize((w_out, max(1, int(img.size[1] * s))), Image.LANCZOS)
