from PIL import Image, ImageDraw, ImageChops
import math, sys

U = 16            # Pixel pro Einheit im Supersample (Zelle = 16 Einheiten = 256 px, final 32 px)
OFF = 8           # Rand in Einheiten (Canvas = 32 Einheiten, damit Drehen nicht abschneidet)
CELL = 32
OUTLINE = (28, 27, 23, 255)

def col(c, a=255):
    return (c[0], c[1], c[2], a) if len(c) == 3 else c

class Cv:
    def __init__(self):
        self.im = Image.new("RGBA", (32 * U, 32 * U), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
    def p(self, x, y):
        return ((x + OFF) * U, (y + OFF) * U)
    def poly(self, pts, fill):
        self.d.polygon([self.p(*q) for q in pts], fill=col(fill))
    def circle(self, x, y, r, fill):
        a = self.p(x - r, y - r); b = self.p(x + r, y + r)
        self.d.ellipse([a, b], fill=col(fill))
    def ellipse(self, x, y, rx, ry, fill):
        a = self.p(x - rx, y - ry); b = self.p(x + rx, y + ry)
        self.d.ellipse([a, b], fill=col(fill))
    def rect(self, x1, y1, x2, y2, fill):
        a = self.p(x1, y1); b = self.p(x2, y2)
        self.d.rectangle([a, b], fill=col(fill))
    def line(self, pts, w, fill, round_ends=True):
        q = [self.p(*t) for t in pts]
        self.d.line(q, fill=col(fill), width=int(w * U), joint="curve")
        if round_ends:
            r = w * U / 2
            for (x, y) in (q[0], q[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col(fill))
    def finish(self, rot=0, scale=1.0, dx=0, dy=0):
        im = self.im
        if rot:
            im = im.rotate(rot, resample=Image.BICUBIC, center=(16 * U, 16 * U))
        if scale != 1.0:
            n = int(im.width * scale)
            s = im.resize((n, n), Image.LANCZOS)
            canvas = Image.new("RGBA", im.size, (0, 0, 0, 0))
            canvas.paste(s, ((im.width - n) // 2, (im.height - n) // 2))
            im = canvas
        box = (OFF * U - int(dx * U), OFF * U - int(dy * U), (OFF + 16) * U - int(dx * U), (OFF + 16) * U - int(dy * U))
        im = im.crop(box)
        return outline(im)

def outline(im, r=9, n=28):
    pad = r + 2
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im, (pad, pad))
    a = big.split()[3]
    acc = a.copy()
    for i in range(n):
        ang = 2 * math.pi * i / n
        ox, oy = round(math.cos(ang) * r), round(math.sin(ang) * r)
        sh = Image.new("L", a.size, 0)
        sh.paste(a, (ox, oy))
        acc = ImageChops.lighter(acc, sh)
    ol = Image.new("RGBA", big.size, OUTLINE)
    ol.putalpha(acc)
    out = Image.alpha_composite(ol, big)
    out = out.crop((pad, pad, pad + im.width, pad + im.height))
    return out

def mirror(pts):
    return [(16 - x, y) for x, y in pts]

# ---------- Farben ----------
STEEL = (206, 217, 226); STEEL_L = (244, 248, 252); STEEL_D = (132, 150, 166)
GOLD = (255, 196, 0); GOLD_L = (255, 232, 130); GOLD_D = (196, 134, 0)
WOOD = (156, 100, 48); WOOD_D = (112, 70, 30)

def handle(c, x1=7.2, y1=10, x2=8.8, y2=15):
    c.rect(x1, y1, x2, y2, WOOD); c.rect(x1, y1, x1 + 0.5, y2, WOOD_D)

# ---------- Icons ----------
def sword():
    c = Cv()
    c.poly([(8, -1), (9.4, 1.5), (9.4, 10.4), (6.6, 10.4), (6.6, 1.5)], STEEL)
    c.poly([(8, -1), (8, 10.4), (6.6, 10.4), (6.6, 1.5)], STEEL_D)
    c.rect(7.7, 1, 8.3, 10, STEEL_L)
    c.rect(4, 10.4, 12, 12, GOLD); c.rect(4, 11.2, 12, 12, GOLD_D)
    c.rect(7.2, 12, 8.8, 15.5, WOOD); c.rect(7.2, 12, 7.7, 15.5, WOOD_D)
    c.circle(8, 16.1, 1.3, GOLD)
    return c.finish(rot=-45, scale=0.95)

def axe():
    c = Cv()
    handle(c, 7.1, 4, 8.9, 17)
    c.poly([(7.1, 2.4), (3.8, 1.6), (1.4, 3.2), (0.8, 6.4), (2.2, 9.2), (7.1, 8.6)], STEEL)
    c.poly([(7.1, 2.4), (3.8, 1.6), (1.4, 3.2), (0.8, 6.4), (2.2, 9.2), (3.2, 8.4), (3, 5), (4.3, 3.2)], STEEL_D)
    c.poly([(7.1, 2.4), (5.5, 3.2), (5, 7.8), (7.1, 8.6)], STEEL_L)
    c.rect(6.9, 3, 9.1, 3.9, GOLD_D)
    return c.finish(rot=-45, scale=0.95)

def pickaxe():
    c = Cv()
    handle(c, 7.1, 4, 8.9, 17)
    up, lo = [], []
    N = 16
    for i in range(N + 1):
        t = -1 + 2 * i / N
        x = 8 + 7.8 * t
        yu = 0.6 + 6.4 * t * t
        th = 0.5 + 2.6 * (1 - abs(t) ** 1.4)
        up.append((x, yu)); lo.append((x, yu + th))
    c.poly(up + lo[::-1], (92, 200, 226))
    half = [p for p in up if p[0] <= 8] + [p for p in lo if p[0] <= 8][::-1]
    c.poly(half, (170, 236, 250))
    c.rect(6.6, 3.2, 9.4, 4.6, GOLD_D)
    return c.finish(rot=-45, scale=0.95)

def shovel():
    c = Cv()
    c.rect(7.2, 5, 8.8, 15, WOOD); c.rect(7.2, 5, 7.7, 15, WOOD_D)
    c.rect(5.6, 14.2, 10.4, 15.8, WOOD)
    c.poly([(6.1, 6.2), (5.2, 3), (6.5, 0.6), (8, -0.5), (9.5, 0.6), (10.8, 3), (9.9, 6.2)], STEEL)
    c.poly([(6.1, 6.2), (5.2, 3), (6.5, 0.6), (8, -0.5), (8, 6.2)], STEEL_L)
    c.rect(6.4, 5.4, 9.6, 6.8, GOLD_D)
    return c.finish(rot=-45, scale=0.95)

def armor():
    c = Cv()
    body = [(1.2, 3.6), (4.8, 1.8), (6.6, 3.2), (9.4, 3.2), (11.2, 1.8), (14.8, 3.6), (15.2, 8), (12.2, 8.6),
            (12.2, 14.6), (3.8, 14.6), (3.8, 8.6), (0.8, 8)]
    c.poly(body, (86, 190, 222))
    c.poly([(1.2, 3.6), (4.8, 1.8), (6.6, 3.2), (6.6, 14.6), (3.8, 14.6), (3.8, 8.6), (0.8, 8)], (150, 225, 244))
    c.poly([(9.4, 3.2), (11.2, 1.8), (14.8, 3.6), (15.2, 8), (12.2, 8.6), (12.2, 14.6), (9.4, 14.6)], (52, 140, 180))
    c.poly([(6.6, 3.2), (9.4, 3.2), (8, 5.6)], OUTLINE)
    c.rect(3.8, 11.6, 12.2, 12.6, GOLD)
    return c.finish()

def cube(c, top, left, right, cx=8):
    c.poly([(8, 1.6), (14.4, 5), (8, 8.4), (1.6, 5)], top)
    c.poly([(1.6, 5), (8, 8.4), (8, 15.4), (1.6, 12)], left)
    c.poly([(14.4, 5), (8, 8.4), (8, 15.4), (14.4, 12)], right)

def obsidian():
    c = Cv()
    cube(c, (104, 74, 156), (62, 42, 104), (42, 26, 74))
    for (x, y) in [(6.2, 4.6), (9.4, 5.6), (7.6, 6.6)]:
        c.rect(x, y, x + 1, y + 0.7, (170, 130, 240))
    for (x, y) in [(3.2, 9.6), (5.6, 12.4), (4.2, 7.6)]:
        c.rect(x, y, x + 0.9, y + 0.9, (120, 84, 190))
    for (x, y) in [(10.2, 11), (12.4, 8.6), (9.6, 13.4)]:
        c.rect(x, y, x + 0.9, y + 0.9, (84, 54, 140))
    return c.finish()

def crying_obsidian():
    c = Cv()
    cube(c, (112, 72, 176), (68, 40, 118), (46, 24, 86))
    for (x, y) in [(6.4, 4.4), (9.2, 5.8)]:
        c.rect(x, y, x + 1, y + 0.7, (190, 140, 255))
    def tear(x, y, s=1.0):
        c.poly([(x, y), (x + 1.2 * s, y + 2.2 * s), (x - 1.2 * s, y + 2.2 * s)], (214, 120, 255))
        c.circle(x, y + 2.4 * s, 1.35 * s, (214, 120, 255))
        c.circle(x - 0.4 * s, y + 2.1 * s, 0.4 * s, (255, 230, 255))
    tear(4.8, 8.4)
    tear(11.2, 9.6, 0.85)
    return c.finish()

def end_crystal():
    c = Cv()
    gem = [(8, 0.8), (13.8, 5.4), (8, 15.2), (2.2, 5.4)]
    c.poly(gem, (196, 70, 232))
    c.poly([(8, 0.8), (2.2, 5.4), (8, 15.2)], (232, 128, 255))
    c.poly([(8, 5.4), (13.8, 5.4), (8, 15.2)], (140, 40, 190))
    c.poly([(8, 0.8), (13.8, 5.4), (8, 5.4)], (214, 98, 246))
    c.poly([(2.2, 5.4), (8, 5.4), (8, 15.2)], (176, 58, 214))
    c.circle(8, 6.4, 1.7, (255, 190, 255))
    c.circle(7.5, 5.9, 0.7, (255, 255, 255))
    return c.finish()

def fire():
    c = Cv()
    c.poly([(8.3, 0.4), (10.2, 3.6), (12.4, 5.8), (13.7, 9.2), (12.6, 13), (8, 15.6), (3.4, 13), (2.3, 9.4), (3.5, 6.4),
            (5.4, 7.8), (6.2, 4.2)], (240, 96, 20))
    c.poly([(8.2, 4.4), (10.2, 7.4), (11.4, 10.2), (10.6, 13), (8, 14.6), (5.4, 13), (4.8, 10.6), (6, 8.6), (7, 9.6)], (255, 168, 30))
    c.poly([(8, 8.4), (9.5, 10.6), (9.2, 12.8), (8, 13.8), (6.8, 12.8), (6.5, 10.6)], (255, 236, 120))
    return c.finish()

def shield():
    c = Cv()
    outer = [(2, 1.8), (8, 0.8), (14, 1.8), (13.6, 9), (8, 15.4), (2.4, 9)]
    c.poly(outer, GOLD)
    inner = [(3.4, 3.1), (8, 2.3), (12.6, 3.1), (12.3, 8.4), (8, 13.4), (3.7, 8.4)]
    c.poly(inner, (52, 104, 214))
    c.poly([(3.4, 3.1), (8, 2.3), (8, 13.4), (3.7, 8.4)], (84, 138, 238))
    c.rect(7.2, 3.4, 8.8, 11.6, (250, 250, 250)); c.rect(4.8, 6, 11.2, 7.4, (250, 250, 250))
    return c.finish()

def cobweb():
    c = Cv()
    W = (238, 240, 244)
    cx, cy = 8, 8
    R = 7.4
    for i in range(8):
        a = math.pi / 4 * i
        c.line([(cx, cy), (cx + math.cos(a) * R, cy + math.sin(a) * R)], 0.7, W)
    for rr in (2.4, 4.6, 6.8):
        pts = [(cx + math.cos(math.pi / 4 * i) * rr * 1.0, cy + math.sin(math.pi / 4 * i) * rr * 1.0) for i in range(9)]
        # leicht durchhängende Fäden zwischen den Speichen
        sag = []
        for i in range(8):
            a1, a2 = math.pi / 4 * i, math.pi / 4 * (i + 1)
            am = (a1 + a2) / 2
            p1 = (cx + math.cos(a1) * rr, cy + math.sin(a1) * rr)
            p2 = (cx + math.cos(a2) * rr, cy + math.sin(a2) * rr)
            pm = (cx + math.cos(am) * rr * 0.86, cy + math.sin(am) * rr * 0.86)
            sag += [p1, pm]
        sag.append((cx + rr, cy))
        c.line(sag, 0.65, W)
    return c.finish()

def mace():
    c = Cv()
    c.rect(7.3, 6, 8.7, 15, WOOD); c.rect(7.3, 6, 7.8, 15, WOOD_D)
    for y in (9.4, 11.4, 13.4):
        c.rect(7.3, y, 8.7, y + 0.7, (90, 56, 24))
    c.circle(8, 16.1, 1.2, STEEL_D)
    for i in range(8):
        a = math.pi / 4 * i + math.pi / 8
        bx, by = 8 + math.cos(a) * 3.2, 3.6 + math.sin(a) * 3.2
        tx, ty = 8 + math.cos(a) * 6.2, 3.6 + math.sin(a) * 6.2
        px, py = -math.sin(a) * 1.4, math.cos(a) * 1.4
        c.poly([(bx + px, by + py), (tx, ty), (bx - px, by - py)], STEEL_D)
    c.circle(8, 3.6, 4.2, (96, 112, 128))
    c.circle(7, 2.6, 1.5, (190, 205, 220))
    c.rect(6.4, 6.9, 9.6, 8, GOLD_D)
    return c.finish(rot=-45, scale=0.95)

def trident():
    c = Cv()
    T = (46, 206, 190); TD = (20, 140, 130); TL = (150, 245, 232)
    c.rect(7.3, 4, 8.7, 16.4, WOOD); c.rect(7.3, 4, 7.8, 16.4, WOOD_D)
    c.poly([(8, -1.2), (9.3, 2.2), (9.3, 6), (6.7, 6), (6.7, 2.2)], T)
    c.poly([(8, -1.2), (8, 6), (6.7, 6), (6.7, 2.2)], TL)
    for sx in (-1, 1):
        x0 = 8 + sx * 4.6
        c.poly([(x0, 0.8), (x0 + 1.3, 3.2), (x0 + 1.3, 6.4), (x0 - 1.3, 6.4), (x0 - 1.3, 3.2)], T)
    c.poly([(2, 5.2), (14, 5.2), (14, 7.4), (10.4, 7.4), (10.4, 6.4), (5.6, 6.4), (5.6, 7.4), (2, 7.4)], TD)
    c.rect(5.6, 5.2, 10.4, 7, T)
    c.rect(6.8, 7, 9.2, 8.2, GOLD_D)
    return c.finish(rot=-30, scale=0.88)

def elytra():
    c = Cv()
    wing = [(7.6, 1.6), (4.6, 0.6), (1.4, 2.8), (0.2, 7), (0.6, 11.4), (1.6, 13.4), (2.6, 11.6), (3.4, 15.4), (4.8, 12.6),
            (5.8, 15), (6.8, 12), (7.6, 10.6)]
    c.poly(wing, (150, 162, 182))
    c.poly(mirror(wing), (150, 162, 182))
    for sx in (1, -1):
        def X(x): return x if sx == 1 else 16 - x
        c.poly([(X(7.6), 1.6), (X(4.6), 0.6), (X(1.4), 2.8), (X(0.2), 7), (X(7.6), 6.4)], (210, 218, 232))
        c.poly([(X(7.6), 6.4), (X(0.2), 7), (X(0.6), 11.4), (X(1.6), 13.4), (X(2.6), 11.6), (X(3.4), 15.4),
                (X(4.8), 12.6), (X(5.8), 15), (X(6.8), 12), (X(7.6), 10.6)], (112, 126, 150))
        for tx, ty in [(1.4, 2.8), (0.4, 8), (1.6, 12.4), (3.6, 13)]:
            c.line([(X(7.6), 5.2), (X(tx + 0.4), ty)], 0.45, (70, 80, 104), round_ends=False)
    c.rect(7.4, 1.2, 8.6, 11.6, (60, 68, 86))
    return c.finish()

def bow():
    c = Cv()
    limb = []
    for i in range(0, 25):
        t = i / 24
        limb.append((3.0 + 6.0 * (2 * t - 1) ** 2, 0.6 + 14.8 * t))
    c.line(limb, 1.8, WOOD)
    c.line([(x - 0.4, y) for x, y in limb], 0.55, WOOD_D)
    c.line([limb[0], (7.4, 8), limb[-1]], 0.5, (240, 240, 240), round_ends=False)
    c.rect(2, 7.45, 14.6, 8.55, WOOD_D)
    c.rect(2, 7.45, 14.6, 7.8, WOOD)
    c.poly([(17, 8), (14, 6.2), (14, 9.8)], STEEL)
    c.poly([(2, 8), (0.2, 6.2), (1.4, 8), (0.2, 9.8)], (230, 70, 70))
    return c.finish(rot=45, scale=0.82)

def crossbow():
    c = Cv()
    c.rect(7.2, 3.4, 8.8, 14.8, WOOD); c.rect(7.2, 3.4, 7.7, 14.8, WOOD_D)
    c.rect(6.2, 12.8, 9.8, 15.4, WOOD)
    arm = [(0.8, 6.6), (3, 3.4), (5.6, 2.4), (8, 2.2), (10.4, 2.4), (13, 3.4), (15.2, 6.6)]
    c.line(arm, 1.7, STEEL_D)
    c.line([(x, y - 0.3) for x, y in arm], 0.5, STEEL_L)
    c.line([(0.8, 6.6), (8, 9.4), (15.2, 6.6)], 0.5, (236, 236, 236), round_ends=False)
    c.rect(7.65, 1.2, 8.35, 9.2, STEEL_L)
    c.poly([(8, -0.4), (9.2, 2), (6.8, 2)], STEEL)
    return c.finish()

def totem():
    c = Cv()
    body = [(3, 1.2), (13, 1.2), (14.2, 5), (12.6, 10.4), (8, 15.4), (3.4, 10.4), (1.8, 5)]
    c.poly(body, GOLD)
    c.poly([(3, 1.2), (8, 1.2), (8, 15.4), (3.4, 10.4), (1.8, 5)], GOLD_L)
    c.poly([(8, 1.2), (13, 1.2), (14.2, 5), (12.6, 10.4), (8, 15.4)], (232, 160, 0))
    for sx in (5.2, 10.8):
        c.circle(sx, 6.2, 1.55, (30, 160, 70)); c.circle(sx - 0.4, 5.8, 0.5, (190, 255, 200))
    c.circle(8, 10, 1.3, (30, 160, 70))
    return c.finish()

def ender_pearl():
    c = Cv()
    c.circle(8, 8, 6.7, (12, 92, 90))
    c.circle(8.3, 8.3, 5.2, (22, 148, 130))
    c.circle(8.6, 8.6, 3.3, (46, 204, 170))
    c.line([(5.4, 8.4), (6.4, 6), (9, 5.4), (10.8, 7), (10.4, 9.6), (8, 10.8)], 0.8, (160, 255, 230))
    c.circle(5.6, 5.2, 1.3, (255, 255, 255))
    return c.finish()

def golden_apple():
    c = Cv()
    c.circle(5.9, 8.6, 4.6, GOLD); c.circle(10.1, 8.6, 4.6, GOLD)
    c.poly([(2.2, 9.6), (13.8, 9.6), (11.4, 13.8), (8, 14.8), (4.6, 13.8)], GOLD)
    c.circle(10.6, 10.6, 3.2, (232, 164, 0))
    c.circle(10.6, 10.6, 2.4, GOLD) if False else None
    c.ellipse(5, 6.6, 1.5, 2.2, GOLD_L)
    c.line([(8, 5), (8.4, 2.4), (9.6, 1)], 0.9, WOOD_D)
    c.poly([(9, 3.2), (12.4, 1.2), (13.2, 3.4), (10.2, 4.4)], (86, 180, 60))
    return c.finish()

def wind_charge():
    c = Cv()
    pts = []
    n = 120
    for i in range(n + 1):
        t = i / n
        ang = t * 2.15 * 2 * math.pi
        r = 0.8 + t * 6.4
        pts.append((8 + math.cos(ang) * r, 8 + math.sin(ang) * r))
    c.line(pts, 2.0, (126, 206, 236))
    c.line(pts, 0.9, (224, 248, 255))
    return c.finish()

def xp_bottle():
    c = Cv()
    c.rect(6.4, 2.6, 9.6, 6, (214, 236, 244))
    c.circle(8, 10.6, 5.2, (214, 236, 244))
    c.circle(8, 11, 4.0, (96, 220, 40))
    c.rect(5, 9.4, 11, 9.6, (96, 220, 40)) if False else None
    c.circle(6.8, 10, 1.0, (200, 255, 150))
    c.rect(6.1, 1.2, 9.9, 2.8, WOOD)
    c.poly([(11.6, 0.4), (12.1, 1.5), (13.2, 2), (12.1, 2.5), (11.6, 3.6), (11.1, 2.5), (10, 2), (11.1, 1.5)], (255, 240, 120))
    c.circle(5.2, 8.2, 0.9, (255, 255, 255))
    return c.finish()

def firework_rocket():
    c = Cv()
    c.poly([(6.4, 12), (3.6, 15.2), (6.4, 14.6)], (60, 80, 200))
    c.poly([(9.6, 12), (12.4, 15.2), (9.6, 14.6)], (60, 80, 200))
    c.poly([(6.8, 12), (9.2, 12), (8, 17)], (255, 150, 30))
    c.poly([(7.4, 12), (8.6, 12), (8, 15)], (255, 232, 110))
    c.rect(6.2, 4, 9.8, 12.2, (230, 64, 64))
    c.rect(6.2, 4, 7.1, 12.2, (255, 120, 120))
    c.rect(6.2, 7.2, 9.8, 8.6, (250, 250, 250))
    c.poly([(6.2, 4), (8, -1.2), (9.8, 4)], (250, 250, 250))
    c.poly([(8, -1.2), (9.8, 4), (8, 4)], (220, 224, 230))
    return c.finish(rot=-45, scale=0.82)

def potions():
    c = Cv()
    c.circle(8, 10.2, 5.4, (210, 236, 246))
    c.rect(6.6, 3.4, 9.4, 7, (210, 236, 246))
    c.circle(8, 10.8, 4.2, (176, 72, 226))
    c.rect(5.6, 9.4, 10.4, 10.5, (176, 72, 226))
    c.circle(8, 10.8, 4.2, (176, 72, 226))
    c.rect(6.2, 1.6, 9.8, 3.6, WOOD)
    c.circle(6.4, 11.2, 0.8, (236, 180, 255)); c.circle(9.4, 12.4, 0.6, (236, 180, 255)); c.circle(8.6, 10, 0.5, (236, 180, 255))
    c.circle(5.4, 8, 0.9, (255, 255, 255))
    return c.finish()

def blocks():
    c = Cv()
    cube(c, (110, 196, 60), (140, 92, 46), (104, 66, 30))
    c.poly([(1.6, 5), (8, 8.4), (8, 10.4), (1.6, 7)], (84, 160, 44))
    c.poly([(14.4, 5), (8, 8.4), (8, 10.4), (14.4, 7)], (70, 140, 36))
    c.rect(3, 11.2, 4, 12.2, (176, 124, 70)); c.rect(5.4, 13, 6.4, 14, (176, 124, 70))
    c.rect(10, 12, 11, 13, (140, 98, 52))
    return c.finish()

def kill_fx():
    c = Cv()
    c.circle(8, 6.8, 6.0, (244, 244, 240))
    c.rect(4.6, 9.4, 11.4, 14.6, (244, 244, 240))
    c.poly([(10, 1.4), (13.6, 4.4), (13.9, 8), (11.5, 9.4)], (206, 206, 200))
    c.circle(5.6, 7.4, 1.7, OUTLINE); c.circle(10.4, 7.4, 1.7, OUTLINE)
    c.poly([(8, 9), (6.9, 10.8), (9.1, 10.8)], OUTLINE)
    for x in (6.6, 8, 9.4):
        c.rect(x - 0.2, 12.2, x + 0.2, 14.6, OUTLINE)
    c.circle(5.6, 7.4, 0.55, (230, 40, 40)); c.circle(10.4, 7.4, 0.55, (230, 40, 40))
    return c.finish()

def custom_sky():
    c = Cv()
    c.circle(10.6, 5.2, 3.2, (255, 206, 40))
    for i in range(8):
        a = math.pi / 4 * i
        c.line([(10.6 + math.cos(a) * 4.4, 5.2 + math.sin(a) * 4.4), (10.6 + math.cos(a) * 5.8, 5.2 + math.sin(a) * 5.8)], 0.9, (255, 206, 40))
    W = (250, 252, 255); S = (200, 214, 232)
    c.circle(5.2, 11.4, 3.0, W); c.circle(8.6, 9.8, 3.8, W); c.circle(12, 11.8, 2.8, W)
    c.rect(5.2, 11.4, 12, 14.6, W)
    c.circle(5.2, 11.6, 3.0, W)
    c.rect(2.6, 12.6, 14.6, 14.6, S) if False else None
    c.rect(5.2, 13.6, 12, 14.6, S)
    return c.finish()

ICONS = [
    ("sword", sword), ("axe", axe), ("pickaxe", pickaxe), ("shovel", shovel),
    ("armor", armor), ("obsidian", obsidian), ("crying_obsidian", crying_obsidian), ("end_crystal", end_crystal),
    ("fire", fire), ("shield", shield), ("cobweb", cobweb), ("mace", mace),
    ("trident", trident), ("elytra", elytra), ("bow", bow), ("crossbow", crossbow),
    ("totem", totem), ("ender_pearl", ender_pearl), ("golden_apple", golden_apple), ("wind_charge", wind_charge),
    ("xp_bottle", xp_bottle), ("firework_rocket", firework_rocket), ("potions", potions), ("blocks", blocks),
    ("kill_fx", kill_fx), ("custom_sky", custom_sky),
]
COLS = 8

def build(path):
    rows = (len(ICONS) + COLS - 1) // COLS
    atlas = Image.new("RGBA", (COLS * CELL, rows * CELL), (0, 0, 0, 0))
    for i, (name, fn) in enumerate(ICONS):
        hi = fn()
        lo = hi.resize((CELL, CELL), Image.LANCZOS)
        atlas.paste(lo, ((i % COLS) * CELL, (i // COLS) * CELL))
    atlas.save(path)
    return atlas

def preview(atlas, path):
    s = 5
    big = atlas.resize((atlas.width * s, atlas.height * s), Image.NEAREST)
    half = big.width
    out = Image.new("RGBA", (half, big.height * 2), (0, 0, 0, 255))
    light = Image.new("RGBA", big.size, (236, 233, 220, 255)); light.alpha_composite(big)
    dark = Image.new("RGBA", big.size, (40, 40, 44, 255)); dark.alpha_composite(big)
    out.paste(light, (0, 0)); out.paste(dark, (0, big.height))
    out.save(path)

if __name__ == "__main__":
    a = build("../src/main/resources/assets/texturemixer/textures/gui/tab_icons.png")
    preview(a, "preview.png")
    print([n for n, _ in ICONS], a.size)
