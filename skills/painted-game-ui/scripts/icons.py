import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from voxpix import Pix, tone, lite, dark

OUT = os.path.join(os.path.dirname(__file__), "vox")
os.makedirs(OUT, exist_ok=True)

GREEN = (52, 178, 70)
BILL = (112, 216, 96)
CREAM = (244, 246, 220)
GOLD = (255, 200, 40)
COINF = (255, 222, 86)
RED = (236, 46, 52)
STEEL = (132, 146, 170)
WHITE = (250, 250, 255)
BLACK = (34, 32, 46)
YEL = (255, 214, 40)


def bundle(p, x, y, w=12, h=4, edge=2):
    top = p.m_rect(x, y, x + w - 1, y + h - 1)
    p.fill(top, BILL)
    cx = x + w // 2
    for dx in (-3, 2):
        if h >= 4:
            p.paint(p.m_rect(cx + dx, y + 1, cx + dx + 1, y + h - 2), tone(BILL, -0.16, 0.12))
    sides = p.m_rect(x, y + h, x + w - 1, y + h + edge - 1)
    p.fill(sides, CREAM, part=False, shade=False)
    for j in range(edge):
        if j % 2 == 1:
            p.paint(p.m_rect(x, y + h + j, x + w - 1, y + h + j), GREEN)
    band = p.m_rect(cx - 1, y - 1, cx, y + h + edge)
    p.fill(band, GOLD)


def coin(p, cx, cy, r=2.6):
    m = p.m_ell(cx, cy, r, r)
    p.fill(m, GOLD, shade=False)
    ring = m & ~p.m_ell(cx, cy, r - 0.9, r - 0.9)
    p.paint(ring, (222, 140, 20))
    inner = m & ~ring
    p.paint(inner, COINF)
    # glint
    ys, xs = (inner).nonzero()
    if len(xs):
        i = (xs + ys).argmin()
        p.dot(int(xs[i]), int(ys[i]), (255, 250, 210))


def save(p, name, **kw):
    img = p.render(**kw)
    img.save(os.path.join(OUT, name + ".png"))
    print("saved", name)


def cash_s():
    p = Pix(18)
    bundle(p, 2, 5, 13, 5, 2)
    coin(p, 13.5, 13.0, 2.9)
    save(p, "cash_s")


def cash_m():
    p = Pix(20)
    bundle(p, 5, 3, 12, 4, 2)
    bundle(p, 1, 8, 11, 4, 2)
    bundle(p, 9, 10, 11, 4, 2)
    coin(p, 4.0, 16.5, 2.8)
    coin(p, 8.5, 17.0, 2.4)
    save(p, "cash_m")


def cash_l():
    p = Pix(24)
    bundle(p, 6, 2, 12, 4, 2)
    bundle(p, 1, 8, 11, 4, 2)
    bundle(p, 12, 8, 11, 4, 2)
    bundle(p, 6, 14, 12, 4, 2)
    coin(p, 3.5, 19.5, 3.0)
    coin(p, 20.5, 19.5, 3.0)
    coin(p, 12.0, 21.0, 2.6)
    save(p, "cash_l")


def crate():
    p = Pix(20)
    lid = p.m_rect(2, 7, 17, 9)
    p.fill(lid, (255, 176, 44))
    body = p.m_rect(3, 10, 16, 18)
    p.fill(body, (255, 146, 28))
    for x in range(3, 17):
        for y in range(12, 15):
            p.dot(x, y, BLACK if ((x + y) // 2) % 2 == 0 else YEL)
    for (x, y) in ((3, 10), (16, 10), (3, 18), (16, 18)):
        p.fill(p.m_rect(x, y, x, y), STEEL, shade=False)
    p.fill(p.m_rect(9, 7, 10, 18), RED)
    lo = p.m_ell(6.3, 4.6, 3.2, 2.3) | p.m_ell(13.7, 4.6, 3.2, 2.3)
    p.fill(lo, RED)
    p.paint(p.m_ell(6.6, 4.6, 1.3, 0.9) | p.m_ell(13.4, 4.6, 1.3, 0.9), (150, 20, 36))
    p.fill(p.m_rect(9, 5, 10, 7), (210, 30, 44))
    save(p, "starter")



import math as _m

def rot(pts, cx, cy, deg):
    a = _m.radians(deg)
    return [(cx + (x - cx) * _m.cos(a) - (y - cy) * _m.sin(a), cy + (x - cx) * _m.sin(a) + (y - cy) * _m.cos(a)) for x, y in pts]


def x2cash():
    p = Pix(28, 20)
    for sgn in (-1, 1):
        cx = 14
        def X(x): return cx + sgn * x
        wing = [(X(5), 6), (X(9), 3.5), (X(13.5), 3), (X(13.8), 5.6), (X(12.2), 6.4), (X(13.8), 8.6), (X(11.8), 9.4), (X(13.0), 11.6), (X(10.4), 12.2), (X(6), 12)]
        p.fill(p.m_poly(wing), (244, 248, 255), gloss=True)
        for fy in (6.2, 9.0):
            p.paint(p.m_poly([(X(8), fy), (X(12), fy), (X(12), fy + 0.9), (X(8), fy + 0.9)]), (196, 208, 236))
    c = p.m_ell(14, 10, 6.6, 6.6)
    p.fill(c, GOLD, shade=False)
    ring = c & ~p.m_ell(14, 10, 5.4, 5.4)
    p.paint(ring, (222, 136, 18))
    inner = c & ~ring
    p.paint(inner, COINF)
    p.paint(p.m_rows(["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."], 12, 7), (226, 146, 22))
    p.dot(10, 6, (255, 252, 214)); p.dot(11, 5, (255, 252, 214))
    save(p, "x2cash")


def x2str():
    p = Pix(26, 14)
    p.fill(p.m_rect(3, 6, 22, 7), (176, 188, 210))
    for side in (-1, 1):
        for (off, hw, hh, col, g) in ((7.6, 1.6, 6.0, RED, True), (10.4, 1.2, 4.6, (204, 30, 46), False), (5.0, 0.8, 3.0, (110, 120, 142), False)):
            x = 12.5 + side * off
            p.fill(p.m_rect(int(round(x - hw)), int(round(6.5 - hh)), int(round(x + hw)) - 1, int(round(6.5 + hh)) - 1), col, gloss=g)
    save(p, "x2str")


def dummy():
    p = Pix(20, 21)
    head = p.m_ell(10, 8.5, 7.4, 7.6)
    p.fill(head, (255, 206, 56), gloss=True, depth=2)
    for y in range(1, 9):
        for x in range(11, 19):
            if (x + .5 - 14.6) ** 2 + (y + .5 - 4.6) ** 2 <= 9.5 and head[y, x]:
                p.dot(x, y, BLACK if ((x + .5 < 14.6) == (y + .5 < 4.6)) else (255, 244, 170))
    for ex in (5, 10):
        p.paint(p.m_rect(ex, 8, ex + 1, 10), BLACK)
        p.dot(ex, 8, (255, 255, 255))
    p.paint(p.m_rect(7, 12, 9, 12), (150, 96, 20))
    for hx in (1, 14):
        mit = p.m_rect(hx, 15, hx + 4, 19)
        p.fill(mit, (255, 196, 46))
        for fx in (hx + 1, hx + 3):
            p.paint(p.m_rect(fx, 15, fx, 16), (196, 128, 20))
    save(p, "dummy")


def cone():
    p = Pix(18, 20)
    body = p.m_poly([(8, 0.5), (10, 0.5), (14.8, 16.5), (3.2, 16.5)])
    p.fill(body, (255, 118, 26), gloss=True)
    for y0 in (5, 10):
        p.paint(p.m_rect(0, y0, 17, y0 + 1), (248, 248, 252))
    base = p.m_rect(1, 16, 16, 18)
    p.fill(base, (52, 50, 64))
    save(p, "cone")


def tires():
    p = Pix(22, 16)
    for (cy, cx) in ((10.5, 11), (5.5, 11)):
        t = p.m_ell(cx, cy, 10, 4.6)
        p.fill(t, (60, 58, 72))
        p.paint(p.m_ell(cx, cy - 0.6, 5.2, 2.0), (30, 28, 40))
        p.paint(t & ~p.m_ell(cx, cy, 9, 3.8), (84, 82, 98))
    save(p, "tires")


def beacon():
    p = Pix(14, 24)
    for y in range(0, 7):
        p.fill(p.m_rect(6, y, 7, y), (150, 160, 182) if y % 2 == 0 else (110, 118, 140), shade=False)
    p.fill(p.m_rect(3, 7, 10, 8), (64, 66, 86))
    dome = (p.m_ell(6.9, 15.0, 5.6, 6.4) & p.m_rect(0, 9, 13, 15)) | p.m_rect(1, 15, 12, 17)
    p.fill(dome, (255, 176, 30), gloss=True)
    p.paint(p.m_rect(1, 14, 12, 14), (214, 110, 14))
    p.fill(p.m_rect(0, 18, 13, 20), (64, 66, 86))
    save(p, "beacon")


def warn():
    p = Pix(20, 18)
    tri = p.m_poly([(10, 0.5), (19.5, 17.5), (0.5, 17.5)])
    p.fill(tri, (255, 206, 40), gloss=True)
    inner = p.m_poly([(10, 3.6), (16.6, 15.6), (3.4, 15.6)])
    p.paint(tri & ~inner, BLACK)
    p.paint(p.m_rect(9, 6, 10, 11), BLACK)
    p.paint(p.m_rect(9, 13, 10, 14), BLACK)
    save(p, "warn")


if __name__ == "__main__":
    for w in sys.argv[1:] or ["cash_s", "cash_m", "cash_l", "crate", "x2cash", "x2str", "dummy", "cone", "beacon", "warn"]:
        globals()[w]()
