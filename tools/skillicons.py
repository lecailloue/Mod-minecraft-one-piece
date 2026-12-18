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


ICONS = {"kari": kari, "raikyu": raikyu, "hoden": hoden, "raiun": raiun, "rairyu": rairyu,
         "raigo": raigo, "mamaragan": mamaragan, "maxim": maxim}


def generate(save):
    for key, make in ICONS.items():
        save(make(), f"gui/skill/{key}")
