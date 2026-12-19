"""Les icones des techniques dans l'arbre de competences (20 x 20), une par technique."""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 20
OUTLINE = (14, 18, 52, 255)
YELLOW = (255, 226, 70, 255)
WHITE = (255, 255, 228, 255)
BLUE = (96, 168, 255, 255)
LIGHT = (176, 222, 255, 255)
CLOUD = (88, 92, 122, 255)
CLOUD_LIGHT = (130, 136, 168, 255)
GOLD = (236, 188, 52, 255)


def layer():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def finish(img):
    alpha = img.getchannel("A")
    grown = alpha.filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", (S, S), OUTLINE)
    edge.putalpha(grown)
    return Image.alpha_composite(edge, img)


def bolt(d, ox=0, oy=0, k=1.0, fill=YELLOW, core=WHITE):
    pts = [(12, 0), (5, 10), (9, 10), (7, 19), (15, 8), (11, 8), (15, 0)]
    pts = [(ox + x * k, oy + y * k) for x, y in pts]
    d.polygon(pts, fill=fill)
    d.line([pts[0], pts[1]], fill=core)
    d.line([pts[3], pts[4]], fill=core)


def cloud(d, y, wide=True, dark=CLOUD):
    boxes = [(2, y + 2, 9, y + 8), (6, y, 14, y + 7), (11, y + 2, 18, y + 8), (3, y + 4, 17, y + 8)] if wide else \
        [(4, y + 2, 10, y + 7), (7, y, 14, y + 6), (11, y + 2, 16, y + 7), (5, y + 3, 15, y + 7)]
    for b in boxes:
        d.ellipse(b, fill=dark)
    d.line((5, y + 3, 9, y + 1), fill=CLOUD_LIGHT)


def kari():
    img = layer()
    d = ImageDraw.Draw(img)
    for x, y in ((2, 3), (17, 2), (3, 16), (17, 15), (1, 9), (18, 9)):
        d.point((x, y), fill=BLUE)
        d.point((x + 1, y), fill=LIGHT)
    bolt(d)
    return finish(img)


def raikyu():
    img = layer()
    d = ImageDraw.Draw(img)
    for (cx, cy, r) in ((4, 15, 2), (10, 10, 3), (16, 4, 3)):
        d.line((cx - r - 4, cy + 3, cx - 1, cy), fill=BLUE, width=2)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=LIGHT)
        d.ellipse((cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1), fill=BLUE)
        d.point((cx - 1, cy - 1), fill=WHITE)
        d.point((cx, cy), fill=WHITE)
    return finish(img)


def hoden():
    img = layer()
    d = ImageDraw.Draw(img)
    cx = cy = 10
    for k in range(8):
        a = k * math.pi / 4
        pts = [(cx + math.cos(a) * 3, cy + math.sin(a) * 3),
               (cx + math.cos(a + 0.5) * 6, cy + math.sin(a + 0.5) * 6),
               (cx + math.cos(a - 0.3) * 8, cy + math.sin(a - 0.3) * 8),
               (cx + math.cos(a) * 9.5, cy + math.sin(a) * 9.5)]
        d.line(pts, fill=YELLOW, width=1)
    d.ellipse((6, 6, 14, 14), fill=BLUE)
    d.ellipse((7, 7, 13, 13), fill=LIGHT)
    d.ellipse((8, 8, 12, 12), fill=WHITE)
    return finish(img)


def raiun():
    img = layer()
    d = ImageDraw.Draw(img)
    cloud(d, 1, wide=False)
    d.polygon([(11, 8), (6, 14), (10, 14), (8, 19), (14, 12), (10, 12), (13, 8)], fill=YELLOW)
    d.line((11, 8, 6, 14), fill=WHITE)
    return finish(img)


def rairyu():
    img = layer()
    d = ImageDraw.Draw(img)
    body = [(1, 17), (4, 12), (8, 15), (11, 10), (8, 6), (11, 4)]
    d.line(body, fill=BLUE, width=3)
    d.line(body, fill=LIGHT, width=1)
    d.polygon([(10, 2), (18, 3), (19, 7), (14, 8), (10, 6)], fill=BLUE)
    d.line((11, 3, 17, 4), fill=LIGHT)
    d.point((14, 5), fill=YELLOW)
    d.line((10, 1, 9, 0), fill=YELLOW)
    d.line((14, 8, 18, 9), fill=WHITE)
    return finish(img)


def raigo():
    img = layer()
    d = ImageDraw.Draw(img)
    d.ellipse((2, 2, 18, 18), fill=(40, 92, 214, 255))
    d.ellipse((3, 3, 16, 16), fill=BLUE)
    d.ellipse((4, 4, 11, 11), fill=LIGHT)
    d.ellipse((5, 5, 8, 8), fill=WHITE)
    d.arc((2, 5, 18, 15), 0, 180, fill=(40, 92, 214, 255))
    d.line((10, 2, 10, 18), fill=(70, 130, 232, 255))
    for x, y in ((10, 0), (19, 10), (10, 19), (0, 10)):
        d.point((x, y), fill=YELLOW)
    d.line((15, 14, 17, 16), fill=YELLOW)
    d.line((17, 16, 16, 18), fill=YELLOW)
    return finish(img)


def mamaragan():
    img = layer()
    d = ImageDraw.Draw(img)
    cloud(d, 0, wide=True, dark=(58, 60, 84, 255))
    for x in (4, 10, 15):
        d.line([(x, 9), (x - 2, 13), (x + 1, 13), (x - 1, 18)], fill=YELLOW, width=1)
    d.line((10, 9, 8, 13), fill=WHITE)
    d.point((2, 17), fill=BLUE)
    d.point((18, 16), fill=BLUE)
    return finish(img)


def maxim():
    img = layer()
    d = ImageDraw.Draw(img)
    d.line((10, 2, 10, 13), fill=(120, 80, 30, 255), width=1)
    d.polygon([(11, 2), (18, 11), (11, 11)], fill=(255, 240, 176, 255))
    d.polygon([(9, 4), (3, 11), (9, 11)], fill=(250, 214, 110, 255))
    d.polygon([(1, 12), (19, 12), (16, 17), (4, 17)], fill=GOLD)
    d.line((2, 12, 18, 12), fill=(255, 236, 140, 255))
    d.line((5, 16, 15, 16), fill=(176, 126, 24, 255))
    d.point((10, 1), fill=YELLOW)
    d.point((1, 18), fill=BLUE)
    d.point((18, 18), fill=BLUE)
    return finish(img)


GORO = {"kari": kari, "raikyu": raikyu, "hoden": hoden, "raiun": raiun, "rairyu": rairyu,
        "raigo": raigo, "mamaragan": mamaragan, "maxim": maxim}

# ---------------------------------------------------------------- les autres fruits : une bibliotheque de motifs

def C(rgb):
    return tuple(rgb) + (255,)


PALETTES = {
    "bara": ((226, 70, 84), (255, 170, 176), (104, 20, 40), (255, 226, 110)),
    "mochi": ((244, 236, 216), (255, 252, 240), (168, 146, 124), (255, 150, 172)),
    "hana": ((206, 106, 196), (248, 190, 238), (96, 40, 108), (250, 226, 120)),
    "jiki": ((150, 160, 182), (222, 232, 246), (58, 62, 84), (224, 64, 64)),
    "yami": ((82, 36, 116), (166, 104, 224), (18, 8, 32), (214, 140, 255)),
    "supa": ((188, 200, 216), (244, 248, 255), (78, 88, 110), (255, 220, 90)),
    "zushi": ((132, 72, 204), (196, 156, 252), (48, 22, 90), (255, 255, 255)),
    "soru": ((240, 158, 58), (255, 222, 150), (110, 58, 20), (255, 255, 204)),
    "gura": ((168, 224, 246), (240, 250, 255), (40, 100, 140), (255, 255, 255)),
    "ito": ((236, 120, 170), (255, 202, 226), (108, 38, 78), (255, 255, 255)),
    "yomi": ((172, 152, 232), (226, 216, 255), (58, 40, 110), (120, 255, 230)),
    "bisu": ((214, 160, 90), (242, 208, 146), (108, 68, 28), (255, 140, 170)),
    "mera": ((255, 132, 30), (255, 222, 92), (150, 40, 10), (255, 255, 204)),
    "hie": ((150, 214, 255), (236, 250, 255), (50, 110, 170), (255, 255, 255)),
    "magu": ((232, 72, 20), (255, 172, 52), (84, 20, 10), (255, 230, 90)),
    "pika": ((255, 230, 112), (255, 255, 232), (170, 120, 20), (255, 255, 255)),
    "ope": ((92, 182, 232), (192, 236, 255), (30, 80, 132), (255, 255, 255)),
    "suna": ((226, 190, 110), (250, 230, 172), (132, 96, 40), (255, 200, 80)),
    "yuki": ((204, 230, 250), (250, 254, 255), (84, 130, 188), (150, 220, 255)),
    "lune": ((170, 190, 245), (240, 246, 255), (48, 52, 120), (255, 240, 170)),
    "luneblood": ((196, 24, 40), (255, 120, 120), (72, 4, 16), (255, 210, 120)),
}


class Pal:
    def __init__(self, fruit):
        m, l, k, a = PALETTES[fruit]
        self.m, self.l, self.k, self.a = C(m), C(l), C(k), C(a)
        self.out = C(tuple(int(c * 0.28) for c in k))


def mix(a, b, t=0.5):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)


def poly(d, pts, fill, ox=0, oy=0, sx=1, sy=None):
    sy = sx if sy is None else sy
    d.polygon([(ox + x * sx, oy + y * sy) for x, y in pts], fill=fill)


def ellipse(d, cx, cy, rx, ry, fill):
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=fill)


def arrow(d, x0, y0, x1, y1, color, w=1):
    d.line((x0, y0, x1, y1), fill=color, width=w)
    a = math.atan2(y1 - y0, x1 - x0)
    for da in (2.5, -2.5):
        d.line((x1, y1, x1 + math.cos(a + da) * 3, y1 + math.sin(a + da) * 3), fill=color, width=1)


def g_orb(d, P, cx=10, cy=10, r=7):
    ellipse(d, cx, cy, r, r, P.k)
    ellipse(d, cx, cy, r - 1, r - 1, P.m)
    ellipse(d, cx - 1, cy - 1, max(1, r - 3), max(1, r - 3), P.l)
    d.point((cx - r // 2, cy - r // 2), fill=P.a)


def g_burst(d, P, r=9, n=10):
    for k in range(n):
        a = k * 2 * math.pi / n
        d.line((10 + math.cos(a) * 3, 10 + math.sin(a) * 3, 10 + math.cos(a) * (r if k % 2 else r - 3), 10 + math.sin(a) * (r if k % 2 else r - 3)), fill=P.l if k % 2 else P.m, width=2 if k % 2 else 1)
    g_orb(d, P, 10, 10, 3)


def g_fist(d, P, ox=0, oy=0):
    d.rectangle((5 + ox, 9 + oy, 15 + ox, 17 + oy), fill=P.m)
    for i in range(4):
        d.rectangle((5 + ox + i * 3, 5 + oy, 7 + ox + i * 3, 10 + oy), fill=P.m)
        d.point((6 + ox + i * 3, 6 + oy), fill=P.l)
        if i < 3:
            d.line((7 + ox + i * 3 + 1, 6 + oy, 7 + ox + i * 3 + 1, 10 + oy), fill=P.k)
    d.rectangle((3 + ox, 10 + oy, 5 + ox, 14 + oy), fill=P.l)
    d.line((6 + ox, 12 + oy, 14 + ox, 12 + oy), fill=P.k)
    d.line((6 + ox, 16 + oy, 14 + ox, 16 + oy), fill=P.k)


def g_palm(d, P, ox=0, oy=0):
    d.rectangle((5 + ox, 10 + oy, 15 + ox, 17 + oy), fill=P.m)
    for i, h in enumerate((4, 2, 1, 2)):
        d.rectangle((5 + ox + i * 3, h + oy, 7 + ox + i * 3, 10 + oy), fill=P.m)
        d.line((6 + ox + i * 3, h + 1 + oy, 6 + ox + i * 3, 9 + oy), fill=P.l)
    d.polygon([(ox + 1, oy + 9), (ox + 5, oy + 12), (ox + 5, oy + 15), (ox + 1, oy + 12)], fill=P.m)
    d.line((8 + ox, 14 + oy, 12 + ox, 14 + oy), fill=P.k)


def g_flame(d, P, ox=0, oy=0, s=1.0, core=True):
    poly(d, [(10, 1), (13, 7), (16, 12), (14, 17), (10, 19), (6, 17), (4, 12), (7, 7)], P.m, ox, oy, s)
    poly(d, [(10, 7), (13, 12), (12, 16), (10, 17), (8, 16), (7, 12)], P.l, ox, oy, s)
    if core:
        poly(d, [(10, 12), (11, 15), (9, 15)], P.a, ox, oy, s)


def g_flame_fist(d, P):
    g_fist(d, P, 0, 2)
    g_flame(d, P, 4, -7, 0.55)


def g_multi_fist(d, P):
    for ox, oy in ((-3, 2), (1, -1), (4, 4)):
        d.rectangle((6 + ox, 8 + oy, 13 + ox, 14 + oy), fill=P.m)
        for i in range(3):
            d.rectangle((6 + ox + i * 3, 6 + oy, 8 + ox + i * 3, 9 + oy), fill=P.l)
        d.line((6 + ox, 11 + oy, 13 + ox, 11 + oy), fill=P.k)
    d.line((1, 4, 5, 4), fill=P.a)
    d.line((1, 9, 4, 9), fill=P.a)


def g_cloud(d, P, y=2, wide=True):
    for b in ([(2, y + 3, 9, y + 9), (6, y, 14, y + 8), (11, y + 3, 18, y + 9), (3, y + 5, 17, y + 9)] if wide else
              [(4, y + 2, 10, y + 7), (7, y, 14, y + 6), (11, y + 2, 16, y + 7), (5, y + 3, 15, y + 7)]):
        d.ellipse(b, fill=P.m)
    d.line((5, y + 4, 9, y + 2), fill=P.l)


def g_bolt(d, P, ox=0, oy=0, s=1.0):
    poly(d, [(12, 0), (5, 10), (9, 10), (7, 19), (15, 8), (11, 8), (15, 0)], P.a, ox, oy, s)


def g_crescent(d, P, flip=False):
    ellipse(d, 9, 10, 8, 8, P.m)
    ellipse(d, 13, 10, 8, 8, (0, 0, 0, 0))
    d.arc((1, 2, 17, 18), 110, 250, fill=P.l)
    for x, y in ((14, 3), (16, 10), (14, 17)):
        d.point((x, y), fill=P.a)


def g_blade(d, P, ox=0, oy=0, flip=False, big=1.0):
    pts = [(17, 1), (19, 3), (8, 14), (6, 12)]
    guard = [(4, 12), (6, 10), (10, 14), (8, 16)]
    if flip:
        pts = [(19 - x, y) for x, y in pts]
        guard = [(19 - x, y) for x, y in guard]
    poly(d, pts, P.l, ox, oy, big)
    poly(d, guard, P.k, ox, oy, big)
    hx = 3 if not flip else 16
    d.line((7 if not flip else 12, 15, hx, 19), fill=P.m, width=2)
    d.line(((17 if not flip else 2) + ox, 1 + oy, (7 if not flip else 12) + ox, 12 + oy), fill=P.a)


def g_moon(d, P, cx=10, cy=10, r=8, fill=1.0):
    """Une lune dont la part "fill" (0 a 1) est eclairee."""
    ellipse(d, cx, cy, r, r, P.k)
    for dy in range(-r, r + 1):
        half = math.sqrt(max(0, r * r - dy * dy))
        edge = half * math.cos(math.pi * fill)
        d.line((cx + edge, cy + dy, cx + half, cy + dy), fill=P.l)
    d.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, fill=P.m)


def g_moon_slash(d, P):
    g_crescent(d, P)
    for y in (5, 10, 15):
        d.line((1, y, 5, y), fill=P.a)


def g_moon_rift(d, P):
    d.line((1, 4, 6, 7, 4, 10, 11, 12, 9, 16, 19, 19), fill=P.a, width=1)
    d.line((0, 3, 5, 6, 3, 9, 10, 11, 8, 15, 18, 18), fill=P.l, width=1)
    ellipse(d, 15, 5, 3, 3, P.l)
    ellipse(d, 16, 4, 3, 3, (0, 0, 0, 0))


def g_moon_grow(d, P):
    g_blade(d, P, big=1.0)
    arrow(d, 3, 3, 8, 8, P.a)
    arrow(d, 17, 17, 13, 13, P.a)


def g_moon_pierce(d, P):
    arrow(d, 1, 17, 18, 2, P.l, 2)
    d.arc((8, 3, 20, 15), 100, 260, fill=P.m, width=2)


def g_moon_blades(d, P):
    for i in range(8):
        t = i * math.pi / 4
        x, y = 10 + math.cos(t) * 7, 10 + math.sin(t) * 7
        ellipse(d, x, y, 2, 2, P.l)
    ellipse(d, 10, 10, 2, 2, P.a)


def g_moon_dash(d, P):
    for i in range(3):
        o = i * 5
        d.line((2 + o, 3, 6 + o, 10, 2 + o, 17), fill=P.l, width=2)
        d.point((6 + o, 10), fill=P.a)


def g_moon_fall(d, P):
    g_moon(d, P, 10, 6, 5, 1.0)
    arrow(d, 10, 11, 10, 16, P.a, 1)
    d.arc((2, 14, 18, 24), 190, 350, fill=P.m, width=2)


def g_xslash(d, P):
    g_blade(d, P, flip=False)
    g_blade(d, P, flip=True)


def g_claw(d, P):
    for i in range(3):
        poly(d, [(2 + i * 5, 1), (6 + i * 5, 1), (10 + i * 5, 18), (8 + i * 5, 18)], P.l)
        d.line((4 + i * 5, 2, 9 + i * 5, 17), fill=P.m)
    d.point((2, 1), fill=P.a)


def g_snow(d, P):
    for a in (0, 60, 120):
        t = math.radians(a)
        x, y = math.cos(t) * 9, math.sin(t) * 9
        d.line((10 - x, 10 - y, 10 + x, 10 + y), fill=P.l, width=2)
        for sgn in (1, -1):
            bx, by = 10 + x * 0.6 * sgn, 10 + y * 0.6 * sgn
            for da in (0.6, -0.6):
                d.line((bx, by, bx + math.cos(t + da + (math.pi if sgn < 0 else 0)) * 3, by + math.sin(t + da + (math.pi if sgn < 0 else 0)) * 3), fill=P.m)
    ellipse(d, 10, 10, 2, 2, P.a)


def g_spears(d, P):
    for x, top in ((4, 5), (10, 1), (16, 6)):
        d.line((x, 18, x, top + 6), fill=P.m, width=2)
        poly(d, [(x - 2, top + 7), (x, top), (x + 2, top + 7)], P.l)
        d.point((x, top + 3), fill=P.a)


def g_cube(d, P):
    poly(d, [(10, 2), (18, 6), (10, 10), (2, 6)], P.l)
    poly(d, [(2, 6), (10, 10), (10, 18), (2, 14)], P.m)
    poly(d, [(18, 6), (10, 10), (10, 18), (18, 14)], mix(P.m[:3], P.k[:3], 0.45))
    d.line((6, 5, 9, 7), fill=P.a)
    d.point((4, 9), fill=P.a)


def g_bird(d, P):
    ellipse(d, 9, 11, 6, 4, P.m)
    ellipse(d, 14, 6, 3, 3, P.m)
    poly(d, [(16, 5), (19, 6), (16, 8)], P.a)
    poly(d, [(3, 9), (10, 1), (12, 10)], P.l)
    poly(d, [(5, 13), (1, 18), (9, 15)], P.l)
    d.point((14, 5), fill=P.k)
    d.line((8, 15, 8, 18), fill=P.k)
    d.line((11, 15, 11, 18), fill=P.k)


def g_spiral(d, P):
    pts = []
    for t in range(0, 46):
        a = t * 0.42
        r = 0.7 + t * 0.19
        pts.append((10 + math.cos(a) * r, 10 + math.sin(a) * r))
    d.line(pts, fill=P.m, width=3)
    d.line(pts, fill=P.l, width=1)
    d.point(pts[-1], fill=P.a)


def g_hole(d, P):
    d.ellipse((1, 6, 19, 14), outline=P.l, width=2)
    d.ellipse((3, 3, 17, 17), outline=P.m, width=2)
    ellipse(d, 10, 10, 5, 5, P.k)
    ellipse(d, 10, 10, 3, 3, (6, 2, 12, 255))
    d.point((15, 5), fill=P.a)
    d.point((4, 15), fill=P.a)


def g_arrows(d, P, out=True):
    for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        a = (10 + dx * 3, 10 + dy * 3)
        b = (10 + dx * 9, 10 + dy * 9)
        arrow(d, *(a + b), P.l, 2) if out else arrow(d, *(b + a), P.l, 2)
    ellipse(d, 10, 10, 2, 2, P.a)


def g_arrow(d, P, up=False):
    pts = [(10, 1), (17, 9), (12, 9), (12, 16), (8, 16), (8, 9), (3, 9)]
    if not up:
        pts = [(x, 19 - y) for x, y in pts]
    poly(d, pts, P.m)
    d.line((10, 4 if up else 15, 10, 13 if up else 6), fill=P.l)


def g_rock(d, P, ox=0, oy=0, s=1.0):
    poly(d, [(4, 8), (8, 3), (14, 4), (17, 9), (15, 16), (8, 17), (3, 13)], P.m, ox, oy, s)
    poly(d, [(8, 3), (14, 4), (13, 8), (8, 8)], P.l, ox, oy, s)
    d.line((ox + 9 * s, oy + 10 * s, ox + 12 * s, oy + 14 * s), fill=P.k)
    d.line((ox + 6 * s, oy + 11 * s, ox + 8 * s, oy + 14 * s), fill=P.k)


def g_meteor(d, P):
    poly(d, [(17, 2), (3, 14), (6, 17), (19, 5)], P.a)
    poly(d, [(15, 3), (2, 16), (5, 17)], mix(P.m[:3], P.a[:3], 0.3))
    g_rock(d, P, 7, -1, 0.65)


def g_donut(d, P):
    ellipse(d, 10, 10, 8, 8, P.m)
    ellipse(d, 10, 10, 3, 3, (0, 0, 0, 0))
    d.arc((3, 3, 17, 17), 200, 290, fill=P.l, width=2)
    for x, y in ((5, 7), (14, 5), (15, 13), (6, 14)):
        d.point((x, y), fill=P.a)


def g_wave(d, P):
    for row, (color, dy) in enumerate(((P.l, 0), (P.m, 5))):
        for x in range(1, 19):
            y = 6 + dy + 3 * math.sin(x / 2.3 + row)
            d.line((x, y - 2, x, y + 2), fill=color)
    for x, y in ((4, 4), (9, 3), (14, 4)):
        d.point((x, y), fill=P.a)


def g_shield(d, P, mark=None):
    poly(d, [(3, 2), (17, 2), (17, 11), (10, 18), (3, 11)], P.m)
    poly(d, [(5, 4), (15, 4), (15, 10), (10, 15), (5, 10)], P.l)
    if mark == "heart":
        g_heart(d, P, 10, 9, 0.5)
    elif mark == "rivets":
        for x, y in ((6, 5), (14, 5), (6, 9), (14, 9)):
            d.point((x, y), fill=P.k)
    else:
        d.line((10, 4, 10, 15), fill=P.k)
        d.line((5, 8, 15, 8), fill=P.k)


def g_heart(d, P, cx=10, cy=10, s=1.0, fill=None):
    fill = fill or P.a
    ellipse(d, cx - 3 * s * 1.2, cy - 2 * s * 1.2, 3.2 * s * 1.2, 3.2 * s * 1.2, fill)
    ellipse(d, cx + 3 * s * 1.2, cy - 2 * s * 1.2, 3.2 * s * 1.2, 3.2 * s * 1.2, fill)
    poly(d, [(cx - 7 * s * 1.2, cy - 0.5 * s), (cx + 7 * s * 1.2, cy - 0.5 * s), (cx, cy + 8 * s * 1.2)], fill)


def g_wing(d, P):
    poly(d, [(2, 17), (3, 7), (9, 2), (18, 3), (14, 7), (18, 10), (12, 12), (14, 16)], P.l)
    for a, b in (((4, 15), (14, 4)), ((6, 15), (15, 8)), ((8, 16), (14, 12))):
        d.line(a + b, fill=P.m)


def g_eye(d, P, cy=10):
    poly(d, [(1, cy), (6, cy - 5), (14, cy - 5), (19, cy), (14, cy + 5), (6, cy + 5)], C((250, 246, 240)))
    ellipse(d, 10, cy, 4, 4, P.m)
    ellipse(d, 10, cy, 2, 2, P.k)
    d.point((9, cy - 1), fill=P.a)


def g_ghost(d, P, ox=0, outline_only=False):
    pts = [(5, 8), (5, 18), (7, 15), (10, 18), (13, 15), (15, 18), (15, 8)]
    ellipse(d, 10 + ox, 8, 5, 6, P.l)
    poly(d, pts, P.l, ox)
    d.point((8 + ox, 8), fill=P.k)
    d.point((12 + ox, 8), fill=P.k)
    d.line((9 + ox, 11, 11 + ox, 11), fill=P.k)


def g_wisps(d, P):
    g_flame(d, P, 0, 3, 0.55)
    g_flame(d, P, 7, -1, 0.5)
    g_flame(d, P, 11, 7, 0.5)


def g_skull(d, P):
    ellipse(d, 10, 8, 7, 6, P.l)
    d.rectangle((6, 12, 14, 17), fill=P.l)
    ellipse(d, 7, 8, 2, 2, P.k)
    ellipse(d, 13, 8, 2, 2, P.k)
    d.point((10, 11), fill=P.k)
    for x in (8, 10, 12):
        d.line((x, 14, x, 17), fill=P.k)


def g_notes(d, P):
    for cx, top in ((6, 4), (14, 2)):
        ellipse(d, cx, 15, 3, 2, P.m)
        d.line((cx + 2, 15, cx + 2, top), fill=P.m, width=1)
        d.line((cx + 2, top, cx + 5, top + 2), fill=P.l, width=2)
    d.line((8, 4, 16, 2), fill=P.l, width=2)


def g_magnet(d, P, arcs=None):
    d.rectangle((3, 5, 17, 16), fill=P.a)
    d.rectangle((7, 5, 13, 11), fill=(0, 0, 0, 0))
    d.rectangle((3, 2, 7, 6), fill=P.l)
    d.rectangle((13, 2, 17, 6), fill=P.l)
    if arcs == "out":
        for r in (3, 5):
            d.arc((10 - r - 1, 3 - r, 10 + r + 1, 3 + r), 200, 340, fill=P.m)
    elif arcs == "in":
        arrow(d, 10, 0, 10, 4, P.m)


def g_drill(d, P, ox=0, s=1.0):
    poly(d, [(10, 1), (15, 12), (5, 12)], P.m, ox, 0, s)
    for y in (4, 7, 10):
        d.line((ox + (10 - (y - 1) * 0.45) * s, y, ox + (10 + (y - 1) * 0.45) * s, y + 1), fill=P.k)
    d.rectangle((ox + 6 * s, 12, ox + 14 * s, 17), fill=P.k)


def g_wheel(d, P):
    ellipse(d, 10, 12, 6, 6, P.k)
    ellipse(d, 10, 12, 5, 5, P.l)
    ellipse(d, 10, 12, 2, 2, P.k)
    for a in range(0, 360, 60):
        t = math.radians(a)
        d.line((10, 12, 10 + math.cos(t) * 5, 12 + math.sin(t) * 5), fill=P.m)
    for x, y in ((2, 8), (17, 5), (3, 17), (16, 18)):
        d.line((x, y, x + 2, y - 2), fill=P.a)


def g_spider(d, P):
    ellipse(d, 10, 12, 4, 4, P.k)
    ellipse(d, 10, 7, 3, 3, P.m)
    for i, y in enumerate((5, 8, 11, 14)):
        d.line((7, y + 1, 1, y - 2 + i), fill=P.l)
        d.line((13, y + 1, 19, y - 2 + i), fill=P.l)
    d.point((9, 6), fill=P.a)
    d.point((11, 6), fill=P.a)


def g_web(d, P):
    for a in range(0, 360, 45):
        t = math.radians(a)
        d.line((10, 10, 10 + math.cos(t) * 9, 10 + math.sin(t) * 9), fill=P.l)
    for r in (3, 6, 9):
        pts = [(10 + math.cos(math.radians(a)) * r, 10 + math.sin(math.radians(a)) * r) for a in range(0, 361, 45)]
        d.line(pts, fill=P.m)


def g_cage(d, P):
    d.arc((2, 2, 18, 18), 180, 360, fill=P.m, width=2)
    for x in (4, 7, 10, 13, 16):
        d.line((x, 4 + abs(10 - x) // 3, x, 16), fill=P.m)
    d.line((2, 16, 18, 16), fill=P.l, width=2)
    d.line((10, 1, 10, 3), fill=P.a)


def g_needle(d, P):
    d.line((3, 17, 16, 3), fill=P.l, width=2)
    ellipse(d, 16, 3, 1, 1, P.k)
    pts = [(16, 3), (18, 7), (12, 9), (14, 13), (8, 14), (4, 17)]
    d.line(pts, fill=P.a, width=1)
    for x, y in ((9, 8), (7, 12)):
        d.point((x, y), fill=P.m)


def g_swing(d, P):
    d.line((3, 2, 16, 14), fill=P.l, width=1)
    ellipse(d, 3, 2, 2, 2, P.m)
    g_orb(d, P, 16, 14, 3)
    d.arc((1, -4, 21, 16), 70, 110, fill=P.a)
    d.line((6, 18, 10, 18), fill=P.a)


def g_puppet(d, P):
    d.line((4, 2, 16, 2), fill=P.m, width=2)
    d.line((10, 1, 10, 4), fill=P.m)
    for x, y in ((5, 8), (15, 8), (7, 14), (13, 14), (10, 5)):
        d.line((x if x != 10 else 10, 2, x, y), fill=P.a)
    ellipse(d, 10, 6, 2, 2, P.l)
    d.rectangle((8, 8, 12, 13), fill=P.m)
    d.line((8, 13, 7, 17), fill=P.k, width=2)
    d.line((12, 13, 13, 17), fill=P.k, width=2)


def g_fan(d, P, n=5):
    for i in range(n):
        x = 2 + i * 16 / (n - 1)
        d.line((10, 18, x, 2), fill=P.m if i % 2 == 0 else P.l, width=2)
    d.point((10, 18), fill=P.a)


def g_beads(d, P):
    d.line((2, 17, 17, 3), fill=P.a)
    for t in (0.1, 0.4, 0.7, 0.95):
        x, y = 2 + 15 * t, 17 - 14 * t
        ellipse(d, x, y, 2, 2, P.m)
        d.point((x - 1, y - 1), fill=P.l)


def g_lance(d, P):
    d.line((3, 17, 14, 6), fill=P.k, width=2)
    poly(d, [(12, 3), (19, 1), (17, 8), (14, 7)], P.l)
    g_flame(d, P, -2, 4, 0.5, core=False)


def g_room(d, P):
    d.ellipse((1, 1, 19, 19), outline=P.m, width=2)
    d.arc((4, 1, 16, 19), 90, 270, fill=P.l)
    d.arc((4, 1, 16, 19), 270, 90, fill=P.l)
    d.line((1, 10, 19, 10), fill=P.l)
    poly(d, [(10, 6), (14, 10), (10, 14), (6, 10)], P.a)


def g_swap(d, P):
    ellipse(d, 4, 5, 3, 3, P.m)
    ellipse(d, 16, 15, 3, 3, P.l)
    arrow(d, 6, 4, 16, 4, P.l, 2)
    arrow(d, 14, 16, 4, 16, P.m, 2)
    d.arc((3, 4, 17, 16), 300, 60, fill=P.a)


def g_takt(d, P):
    g_blade(d, P, 0, 3, False, 0.85)
    g_arrow(d, P, up=True)


def g_knife(d, P):
    g_blade(d, P, 1, 1, False, 0.85)
    for a in range(0, 360, 90):
        t = math.radians(a + 45)
        d.line((5 + math.cos(t) * 2, 15 + math.sin(t) * 2, 5 + math.cos(t) * 5, 15 + math.sin(t) * 5), fill=P.a)


def g_laser(d, P):
    d.rectangle((3, 7, 19, 13), fill=P.m)
    d.rectangle((3, 8, 19, 12), fill=P.l)
    d.rectangle((3, 9, 19, 11), fill=P.a)
    g_orb(d, P, 4, 10, 4)
    for x, y in ((12, 4), (16, 16), (8, 16)):
        d.point((x, y), fill=P.a)


def g_mirror(d, P):
    ellipse(d, 10, 8, 8, 8, P.k)
    ellipse(d, 10, 8, 6, 6, P.l)
    poly(d, [(6, 12), (11, 4), (13, 5), (8, 13)], P.a)
    d.rectangle((8, 15, 12, 19), fill=P.k)


def g_magatama(d, P):
    ellipse(d, 10, 8, 7, 7, P.m)
    poly(d, [(5, 12), (3, 18), (10, 15)], P.m)
    ellipse(d, 12, 6, 2, 2, P.k)
    d.arc((4, 2, 14, 12), 190, 260, fill=P.a, width=2)


def g_kick(d, P):
    poly(d, [(8, 3), (13, 3), (13, 10), (19, 12), (19, 16), (6, 16), (6, 9)], P.m)
    d.line((8, 14, 18, 14), fill=P.k)
    for y in (5, 9, 13):
        d.line((0, y, 5, y), fill=P.a)


def g_dune(d, P):
    poly(d, [(0, 18), (6, 9), (11, 14), (15, 7), (20, 18)], P.m)
    poly(d, [(15, 7), (20, 18), (14, 18)], mix(P.m[:3], P.k[:3], 0.4))
    d.arc((2, 1, 14, 9), 200, 340, fill=P.l, width=2)
    d.arc((8, 3, 18, 8), 200, 330, fill=P.a)


def g_flower(d, P, blades=False):
    for a in range(0, 360, 45):
        t = math.radians(a)
        cx, cy = 10 + math.cos(t) * 6, 10 + math.sin(t) * 6
        if blades:
            poly(d, [(10 + math.cos(t) * 3, 10 + math.sin(t) * 3), (10 + math.cos(t + 0.3) * 8, 10 + math.sin(t + 0.3) * 8),
                     (10 + math.cos(t) * 9.5, 10 + math.sin(t) * 9.5), (10 + math.cos(t - 0.3) * 8, 10 + math.sin(t - 0.3) * 8)], P.l)
        else:
            ellipse(d, cx, cy, 3, 3, P.m if a % 90 else P.l)
    ellipse(d, 10, 10, 3, 3, P.k)
    d.point((9, 9), fill=P.a)


def g_crack(d, P):
    d.rectangle((0, 11, 19, 19), fill=P.m)
    d.line((0, 11, 19, 11), fill=P.l)
    pts = [(10, 1), (8, 5), (12, 8), (9, 12), (11, 15), (10, 19)]
    d.line(pts, fill=P.k, width=3)
    d.line(pts, fill=P.a, width=1)


def g_quake(d, P):
    for r, y in ((9, 13), (6, 13), (3, 13)):
        d.ellipse((10 - r - 1, y - r // 2 - 1, 10 + r + 1, y + r // 2 + 1), outline=P.m if r > 3 else P.l, width=2)
    for x in (3, 10, 17):
        d.line((x, 3, x + 1, 7), fill=P.k)
        d.line((x + 1, 7, x - 1, 10), fill=P.k)
    d.point((10, 13), fill=P.a)


def g_tilt(d, P):
    poly(d, [(1, 13), (13, 4), (19, 8), (7, 18)], P.m)
    poly(d, [(7, 18), (19, 8), (19, 11), (7, 20)], P.k)
    d.arc((2, 0, 18, 12), 190, 260, fill=P.a, width=2)
    arrow(d, 4, 3, 2, 6, P.a)


def g_bubble(d, P):
    ellipse(d, 10, 10, 8, 8, P.l)
    ellipse(d, 10, 10, 7, 7, P.m)
    ellipse(d, 10, 10, 5, 5, mix(P.l[:3], P.m[:3], 0.4))
    d.arc((4, 4, 14, 14), 190, 260, fill=P.a, width=2)
    d.line((12, 10, 15, 13), fill=P.k)
    d.line((15, 13, 13, 16), fill=P.k)


def g_cookie(d, P, bite=False):
    ellipse(d, 10, 10, 8, 8, P.m)
    ellipse(d, 10, 10, 6, 6, P.l)
    for x, y in ((7, 7), (12, 6), (13, 11), (8, 12), (10, 9)):
        d.rectangle((x, y, x + 1, y + 1), fill=P.k)
    d.arc((2, 2, 18, 18), 20, 80, fill=P.a, width=2)
    if bite:
        for cx, cy in ((16, 4), (18, 8), (13, 2)):
            ellipse(d, cx, cy, 3, 3, (0, 0, 0, 0))


def g_pretzel(d, P):
    d.ellipse((2, 5, 18, 18), outline=P.m, width=3)
    d.line((5, 7, 15, 16), fill=P.m, width=3)
    d.line((15, 7, 5, 16), fill=P.m, width=3)
    ellipse(d, 10, 11, 1, 1, P.l)
    for x, y in ((4, 9), (15, 9), (9, 17), (10, 4)):
        d.point((x, y), fill=P.l)


def g_soldier(d, P, cx=10, top=2, s=1.0):
    ellipse(d, cx, top + 3 * s, 3 * s, 3 * s, P.l)
    d.rectangle((cx - 3 * s, top + 6 * s, cx + 3 * s, top + 8 * s), fill=P.m)
    d.rectangle((cx - 3 * s, top + 8 * s, cx + 3 * s, top + 13 * s), fill=P.l)
    d.line((cx - 2 * s, top + 13 * s, cx - 2 * s, top + 16 * s), fill=P.k, width=2)
    d.line((cx + 2 * s, top + 13 * s, cx + 2 * s, top + 16 * s), fill=P.k, width=2)
    d.line((cx + 4 * s, top + 8 * s, cx + 6 * s, top + 2 * s), fill=P.k)


def g_army(d, P):
    g_soldier(d, P, 5, 5, 0.75)
    g_soldier(d, P, 15, 5, 0.75)
    g_soldier(d, P, 10, 1, 0.85)


def g_discs(d, P):
    for box in ((3, 2, 14, 7), (7, 8, 18, 13), (2, 13, 13, 18)):
        d.ellipse(box, fill=P.m)
        d.ellipse((box[0] + 2, box[1] + 1, box[2] - 2, box[3] - 2), fill=P.l)
        d.point((box[0] + 4, box[1] + 2), fill=P.k)


def g_blob(d, P, figure=False):
    ellipse(d, 10, 12, 8, 6, P.m)
    ellipse(d, 10, 7, 5, 5, P.m)
    d.line((5, 17, 5, 19), fill=P.m, width=2)
    d.line((14, 17, 15, 19), fill=P.m, width=2)
    ellipse(d, 8, 6, 2, 1, P.l)
    d.arc((4, 8, 14, 16), 190, 250, fill=P.l, width=2)
    if figure:
        d.point((8, 8), fill=P.k)
        d.point((12, 8), fill=P.k)


def g_trident(d, P):
    d.line((10, 18, 10, 6), fill=P.k, width=2)
    d.line((5, 7, 15, 7), fill=P.l, width=2)
    for x in (5, 10, 15):
        poly(d, [(x - 2, 5), (x, 0), (x + 2, 5)], P.m)
    d.arc((3, 2, 17, 14), 40, 140, fill=P.l)


def g_car(d, P):
    d.rectangle((1, 10, 19, 15), fill=P.m)
    poly(d, [(4, 10), (7, 5), (13, 5), (16, 10)], P.l)
    d.rectangle((8, 6, 12, 9), fill=P.a)
    for x in (5, 15):
        ellipse(d, x, 15, 3, 3, P.k)
        ellipse(d, x, 15, 1, 1, P.l)


def g_split(d, P):
    for ox, oy, c in ((-1, -3, P.m), (2, 3, P.l)):
        ellipse(d, 10 + ox, 5 + oy, 3, 3, c)
        d.rectangle((6 + ox, 8 + oy, 13 + ox, 15 + oy), fill=c)
    d.line((2, 10, 5, 10), fill=P.a)
    d.line((15, 12, 18, 12), fill=P.a)


def g_balloon(d, P):
    ellipse(d, 10, 8, 6, 7, P.m)
    ellipse(d, 8, 5, 2, 3, P.l)
    poly(d, [(9, 14), (11, 14), (10, 16)], P.m)
    d.line((10, 16, 10, 19), fill=P.k)
    arrow(d, 17, 14, 17, 5, P.a)


def g_confetti(d, P):
    cols = (P.m, P.l, P.a, P.k)
    spots = [(3, 3), (9, 2), (15, 4), (5, 8), (12, 8), (17, 10), (3, 13), (8, 12), (14, 14), (6, 17), (11, 17), (17, 17)]
    for i, (x, y) in enumerate(spots):
        d.rectangle((x, y, x + 2, y + 1), fill=cols[i % 4])
    g_orb(d, P, 10, 10, 2)


def g_blades_ring(d, P):
    for k in range(8):
        t = k * math.pi / 4
        cx, cy = 10 + math.cos(t) * 6.5, 10 + math.sin(t) * 6.5
        poly(d, [(cx + math.cos(t) * 3, cy + math.sin(t) * 3), (cx + math.cos(t + 2.3) * 2.5, cy + math.sin(t + 2.3) * 2.5),
                 (cx + math.cos(t - 2.3) * 2.5, cy + math.sin(t - 2.3) * 2.5)], P.l)
    ellipse(d, 10, 10, 3, 3, P.m)


def g_senbei(d, P):
    for cx, cy in ((6, 6), (13, 14)):
        ellipse(d, cx, cy, 5, 5, P.m)
        ellipse(d, cx, cy, 3, 3, P.l)
        d.point((cx - 1, cy - 1), fill=P.k)
    d.line((14, 3, 18, 3), fill=P.a)
    d.line((15, 6, 19, 6), fill=P.a)


def g_arms_x(d, P):
    d.line((3, 3, 17, 17), fill=P.m, width=3)
    d.line((17, 3, 3, 17), fill=P.l, width=3)
    for x, y in ((3, 3), (17, 3), (3, 17), (17, 17)):
        ellipse(d, x, y, 2, 2, P.a)


def g_arms_ring(d, P):
    for k in range(8):
        t = k * math.pi / 4
        d.line((10 + math.cos(t) * 3, 10 + math.sin(t) * 3, 10 + math.cos(t) * 7, 10 + math.sin(t) * 7), fill=P.m, width=2)
        ellipse(d, 10 + math.cos(t) * 8, 10 + math.sin(t) * 8, 2, 2, P.l)
    g_orb(d, P, 10, 10, 3)


def g_slap(d, P):
    g_palm(d, P, 2, 1)
    for y in (4, 8, 12):
        d.line((0, y, 3, y), fill=P.a)
    d.arc((8, 0, 20, 12), 300, 70, fill=P.a, width=2)


def g_giant_hand(d, P):
    g_palm(d, P, 0, 0)
    poly(d, [(1, 9), (5, 12), (5, 15), (1, 12)], P.m)
    for x, y in ((16, 3), (18, 8), (1, 3)):
        d.point((x, y), fill=P.a)


def g_eye_arm(d, P):
    g_eye(d, P, 7)
    d.line((10, 13, 10, 19), fill=P.m, width=3)
    ellipse(d, 10, 18, 2, 1, P.l)


def g_horns(d, P):
    ellipse(d, 10, 12, 5, 6, P.m)
    poly(d, [(5, 9), (1, 8), (1, 3), (4, 5), (6, 7)], P.l)
    poly(d, [(15, 9), (19, 8), (19, 3), (16, 5), (14, 7)], P.l)
    d.point((8, 11), fill=P.k)
    d.point((12, 11), fill=P.k)
    ellipse(d, 10, 16, 2, 1, P.k)
    d.point((10, 4), fill=P.a)


def g_cannon(d, P):
    poly(d, [(2, 9), (14, 5), (17, 10), (5, 14)], P.m)
    poly(d, [(2, 9), (5, 14), (3, 15), (0, 11)], P.k)
    ellipse(d, 6, 16, 3, 3, P.k)
    ellipse(d, 6, 16, 1, 1, P.l)
    g_orb(d, P, 17, 7, 3)


def g_bullets(d, P):
    for y, x in ((4, 6), (10, 3), (16, 7)):
        d.rectangle((x, y, x + 8, y + 2), fill=P.m)
        poly(d, [(x + 9, y), (x + 12, y + 1), (x + 9, y + 3)], P.l)
        d.line((x - 2, y + 1, x, y + 1), fill=P.a)


def g_dog(d, P):
    ellipse(d, 9, 10, 6, 6, P.m)
    poly(d, [(4, 7), (2, 1), (8, 4)], P.m)
    poly(d, [(14, 4), (18, 1), (16, 8)], P.m)
    poly(d, [(11, 9), (19, 12), (11, 16)], P.l)
    d.point((8, 8), fill=P.a)
    d.point((8, 9), fill=P.a)
    ellipse(d, 18, 12, 1, 1, P.k)
    g_flame(d, P, 0, 0, 0.0)


def g_meteors(d, P):
    for ox, oy, s in ((0, 0, 0.55), (7, 5, 0.55), (-1, 9, 0.5)):
        poly(d, [(17, 2), (6, 12), (8, 14), (19, 4)], P.a, ox - 1, oy - 1, s)
        g_rock(d, P, 5 + ox, 3 + oy + 6 * s, s * 0.8)


def g_sun(d, P):
    g_burst(d, P, 9, 12)
    ellipse(d, 10, 10, 5, 5, P.m)
    ellipse(d, 10, 10, 4, 4, P.l)
    ellipse(d, 9, 9, 2, 2, P.a)


def g_pillar(d, P):
    poly(d, [(6, 19), (6, 5), (8, 1), (10, 5), (12, 1), (14, 5), (14, 19)], P.m)
    poly(d, [(8, 19), (8, 8), (10, 3), (12, 8), (12, 19)], P.l)
    d.line((10, 8, 10, 19), fill=P.a)
    d.ellipse((3, 16, 17, 19), outline=P.k)


def g_fireflies(d, P):
    for x, y in ((4, 5), (12, 3), (16, 9), (7, 12), (13, 16), (3, 16)):
        d.point((x, y), fill=P.a)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.point((x + dx, y + dy), fill=P.m)


def g_fireballs(d, P):
    for ox, oy in ((-4, 6), (1, 1), (6, -3)):
        g_flame(d, P, ox, oy, 0.55, core=False)
        d.line((ox + 1, oy + 12, ox - 2, oy + 16), fill=P.m)


def g_cracked_fist(d, P):
    g_fist(d, P)
    d.line((13, 3, 16, 1), fill=P.a)
    d.line((16, 1, 18, 5), fill=P.a)
    d.line((2, 6, 0, 3), fill=P.a)
    d.line((8, 5, 10, 2), fill=P.a)


def g_lava_fist(d, P):
    g_fist(d, P)
    for a, b in (((8, 9), (9, 14)), ((12, 10), (13, 16)), ((6, 13), (10, 12))):
        d.line(a + b, fill=P.a)


def g_ground_hand(d, P):
    d.rectangle((0, 14, 19, 19), fill=P.m)
    d.line((0, 14, 19, 14), fill=P.l)
    for a, b in (((3, 14), (5, 18)), ((9, 14), (7, 19)), ((15, 14), (13, 18))):
        d.line(a + b, fill=P.k)
    g_palm(d, P, 2, -8)
    for x, y in ((4, 11), (16, 11)):
        d.point((x, y), fill=P.a)


def g_stomp(d, P):
    poly(d, [(5, 2), (11, 2), (11, 9), (18, 11), (18, 14), (3, 14), (3, 8)], P.m)
    d.line((5, 12, 17, 12), fill=P.k)
    d.ellipse((0, 15, 19, 19), outline=P.l)
    d.ellipse((4, 16, 15, 19), outline=P.a)


def g_gravity(d, P):
    d.ellipse((1, 12, 19, 19), outline=P.m, width=2)
    d.ellipse((5, 14, 15, 18), outline=P.l)
    g_arrow(d, P, up=False)


def g_lift(d, P):
    d.ellipse((1, 14, 19, 19), outline=P.m, width=1)
    g_rock(d, P, 5, -2, 0.6)
    g_arrow(d, P, up=True)


def g_flying_rock(d, P):
    g_rock(d, P, 2, 0, 0.9)
    g_cloud(d, P, 11, wide=False)


def g_giant_meteor(d, P):
    g_meteor(d, P)
    for x, y in ((3, 3), (7, 1), (1, 8)):
        d.rectangle((x, y, x + 2, y + 2), fill=P.l)


def g_ho(d, P):
    g_fist(d, P, 3, 0)
    for y in (6, 10, 14):
        d.line((0, y, 3, y), fill=P.a)
    d.line((2, 3, 6, 4), fill=P.l)


def g_crawl(d, P):
    d.rectangle((4, 3, 12, 9), fill=P.m)
    for x in (4, 7, 10, 13):
        d.line((x, 9, x - 1, 15), fill=P.m, width=2)
        d.point((x - 1, 16), fill=P.l)
    d.line((12, 5, 18, 3), fill=P.l, width=2)
    d.line((0, 12, 3, 12), fill=P.a)
    d.line((14, 18, 19, 18), fill=P.a)


def g_zeus(d, P):
    g_cloud(d, P, 0, wide=True)
    g_bolt(d, P, 3, 4, 0.75)
    ellipse(d, 15, 12, 2, 2, P.a)


def g_hat(d, P):
    poly(d, [(1, 13), (4, 5), (10, 3), (16, 5), (19, 13), (10, 10)], P.k)
    poly(d, [(4, 5), (10, 3), (16, 5), (10, 7)], P.m)
    d.line((3, 12, 17, 12), fill=P.a)
    ellipse(d, 10, 6, 1, 1, P.a)


def g_recall(d, P):
    g_ghost(d, P, 2)
    arrow(d, 1, 4, 5, 8, P.a)
    arrow(d, 1, 12, 5, 11, P.a)


def g_prometheus(d, P):
    g_orb(d, P, 10, 11, 6)
    g_flame(d, P, 0, -9, 1.0, core=False)


def g_soul_out(d, P):
    d.rectangle((3, 12, 9, 18), fill=P.k)
    ellipse(d, 6, 10, 3, 3, P.k)
    g_ghost(d, P, 4)


def g_parade(d, P):
    g_ghost(d, P, 0)
    g_wisps(d, P)


def g_ice_slash(d, P):
    g_crescent(d, P)
    g_snow(d, P) if False else None
    d.point((16, 6), fill=P.a)


def g_dust_swirl(d, P):
    g_dune(d, P)


def g_sandblade(d, P, big=False):
    g_blade(d, P, 0, 0, False, 1.0)
    for x, y in ((3, 4), (8, 2), (14, 9), (5, 16), (12, 17)):
        d.point((x, y), fill=P.a)
    if big:
        d.arc((0, 6, 14, 20), 180, 300, fill=P.l)


def g_amputate(d, P):
    g_blade(d, P, 0, 0, False, 1.0)
    d.rectangle((9, 14, 18, 17), fill=P.l)
    d.line((8, 13, 19, 18), fill=P.a, width=2)


def g_mes(d, P):
    g_heart(d, P, 10, 9, 1.0, P.m)
    d.arc((3, 3, 17, 15), 200, 250, fill=P.l, width=2)
    d.ellipse((7, 5, 13, 11), outline=P.l)


def g_goshiki(d, P):
    g_fan(d, P, 5)


def g_dark_fist(d, P):
    g_fist(d, P)
    g_orb(d, P, 15, 4, 2)


MOTIFS = {
    # bara
    "ho": ("bara", g_ho), "crawl": ("bara", g_crawl), "senbei": ("bara", g_senbei), "festival": ("bara", g_confetti),
    "circus": ("bara", g_blades_ring), "car": ("bara", g_car), "dodge": ("bara", g_split), "disarm": ("bara", g_blade),
    "float": ("bara", g_balloon),
    # mochi
    "tsuki": ("mochi", g_trident), "yaki": ("mochi", g_flame_fist), "kaku": ("mochi", g_multi_fist), "yanagi": ("mochi", g_stomp),
    "nagare": ("mochi", g_wave), "donuts": ("mochi", g_donut), "zangiri": ("mochi", g_spiral), "body": ("mochi", lambda d, P: g_blob(d, P, True)),
    # hana
    "dos": ("hana", g_palm), "clutch": ("hana", g_arms_x), "slap": ("hana", g_slap), "cien": ("hana", g_arms_ring),
    "gigante": ("hana", g_giant_hand), "wing": ("hana", g_wing), "ojos": ("hana", g_eye_arm),
    # jiki
    "repel": ("jiki", lambda d, P: g_magnet(d, P, "out")), "attract": ("jiki", lambda d, P: g_magnet(d, P, "in")),
    "pistols": ("jiki", g_bullets), "gibson": ("jiki", g_fist), "corna": ("jiki", g_horns),
    "rotten": ("jiki", lambda d, P: g_shield(d, P, "rivets")), "damned": ("jiki", g_cannon),
    # yami
    "kurouzu": ("yami", g_spiral), "blackhole": ("yami", g_hole), "liberation": ("yami", lambda d, P: g_arrows(d, P, True)),
    "absorb": ("yami", lambda d, P: g_arrows(d, P, False)), "darkfist": ("yami", g_dark_fist),
    # supa
    "sparclaw": ("supa", g_claw), "atomicspar": ("supa", g_xslash), "spiralhollow": ("supa", lambda d, P: (g_drill(d, P, -3, 0.8), g_drill(d, P, 4, 0.8))),
    "atomicspurt": ("supa", g_wheel), "daisy": ("supa", lambda d, P: g_flower(d, P, True)), "spider": ("supa", g_spider),
    # zushi
    "jigoku": ("zushi", g_gravity), "moko": ("zushi", g_crescent), "lift": ("zushi", g_lift), "meteor": ("zushi", g_meteor),
    "rock": ("zushi", g_flying_rock), "giant": ("zushi", g_giant_meteor),
    # soru
    "prometheus": ("soru", g_prometheus), "zeus": ("soru", g_zeus), "napoleon": ("soru", g_hat),
    "guardian": ("soru", lambda d, P: g_shield(d, P, "heart")), "recall": ("soru", g_recall),
    # gura
    "kaishin": ("gura", g_cracked_fist), "fissure": ("gura", g_crack), "quake": ("gura", g_quake), "tilt": ("gura", g_tilt),
    "bubble": ("gura", g_bubble),
    # ito
    "tamaito": ("ito", g_beads), "goshiki": ("ito", g_goshiki), "overheat": ("ito", g_lance), "parasite": ("ito", g_puppet),
    "birdcage": ("ito", g_cage), "sew": ("ito", g_needle), "swing": ("ito", g_swing),
    # yomi
    "hitodama": ("yomi", g_wisps), "slash": ("yomi", g_ice_slash), "lullaby": ("yomi", g_notes), "parade": ("yomi", g_parade),
    "soul": ("yomi", g_soul_out),
    # bisu
    "soldier": ("bisu", g_soldier), "army": ("bisu", g_army), "armor": ("bisu", lambda d, P: g_shield(d, P, "rivets")),
    "pretzel": ("bisu", g_pretzel), "discs": ("bisu", g_discs), "snack": ("bisu", lambda d, P: g_cookie(d, P, True)),
    # mera
    "higan": ("mera", g_fireballs), "hiken": ("mera", g_flame_fist), "hotarubi": ("mera", g_fireflies), "hibashira": ("mera", g_pillar),
    "entei": ("mera", g_sun),
    # hie
    "partisan": ("hie", g_spears), "pheasant": ("hie", g_bird), "ice_time": ("hie", g_cube), "ice_age": ("hie", g_snow),
    # magu
    "daifunka": ("magu", g_lava_fist), "meigo": ("magu", g_burst), "inugami": ("magu", g_dog), "ryusei": ("magu", g_meteors),
    # pika
    "laser": ("pika", g_laser), "yata": ("pika", g_mirror), "light_kick": ("pika", g_kick), "yasakani": ("pika", g_magatama),
    "murakumo": ("pika", g_blade),
    # ope
    "room": ("ope", g_room), "shambles": ("ope", g_swap), "takt": ("ope", g_takt), "amputate": ("ope", g_amputate),
    "mes": ("ope", g_mes), "gamma_knife": ("ope", g_knife),
    # suna
    "spada": ("suna", g_sandblade), "sables": ("suna", g_dune), "girasole": ("suna", g_flower),
    "grande_espada": ("suna", lambda d, P: g_sandblade(d, P, True)), "ground_death": ("suna", g_ground_hand),
    # yuki
    "snowballs": ("yuki", g_fireballs), "snowstep": ("yuki", g_swap), "snowquake": ("yuki", g_quake), "snowmen": ("yuki", g_soldier),
    "snowgear": ("yuki", lambda d, P: g_shield(d, P, None)), "blizzard": ("yuki", g_spiral), "snowfield": ("yuki", g_snow),
    "whiteout": ("yuki", lambda d, P: (g_cloud(d, P), g_snow(d, P))),
    # lune
    "moonrift": ("lune", g_moon_rift), "moonslash": ("lune", g_moon_slash), "moongrow": ("lune", g_moon_grow),
    "moonpierce": ("lune", g_moon_pierce), "moonblades": ("lune", g_moon_blades), "moondash": ("lune", g_moon_dash),
    "moonfall": ("lune", g_moon_fall), "bloodmoon": ("luneblood", lambda d, P: g_moon(d, P, 10, 10, 8, 1.0)),
}


def make(fruit, draw):
    img = layer()
    d = ImageDraw.Draw(img)
    P = Pal(fruit)
    draw(d, P)
    alpha = img.getchannel("A")
    grown = alpha.filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", (S, S), P.out)
    edge.putalpha(grown)
    return Image.alpha_composite(edge, img)


def generate(save):
    for key, make_icon in GORO.items():
        save(make_icon(), f"gui/skill/{key}")
    for key, (fruit, draw) in MOTIFS.items():
        save(make(fruit, draw), f"gui/skill/{key}")
