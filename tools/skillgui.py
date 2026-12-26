"""La texture de fond de l'arbre de competences : cadre en bois, carte au tresor, vagues, gouvernail.

Tout est dessine ici, pixel par pixel (400 x 226). Les positions doivent rester identiques a celles de
SkillScreen.java (onglets, panneaux, bouton, plaque de points).
"""
import math
import random

from PIL import Image, ImageDraw

W, H = 400, 226
TABS = [(8, 44 + i * 24, 70, 20) for i in range(5)]
# le sixieme onglet, celui du bateau : une planche qui flotte sur les vagues
SHIP = (8, 164, 70, 20)
CENTER = (84, 36, 392, 210)
TITLE = (14, 6, 222, 32)
POINTS = (244, 8, 344, 28)
ICON = (220, 166, 256, 202)
BUTTON = (274, 184, 384, 204)
WHEEL = (370, 18)


def clamp(v):
    return max(0, min(255, int(v)))


def shade(c, v):
    return (clamp(c[0] + v), clamp(c[1] + v), clamp(c[2] + v * 1.2), 255)


def wood(img, rng):
    px = img.load()
    plank = 12
    tones = [rng.randint(-9, 9) for _ in range(H // plank + 2)]
    joints = [rng.randint(20, W - 20) for _ in range(H // plank + 2)]
    streak = {}
    for y in range(H):
        row = y // plank
        for x in range(W):
            base = (98, 62, 34)
            v = tones[row] + rng.randint(-4, 4)
            if (x // 9 + row * 3) % 7 == 0 and rng.random() < 0.5:
                v -= 7
            if y % plank == 0:
                v = -34
            elif y % plank == 1:
                v += 10
            if abs(x - joints[row]) == 0:
                v = -30
            px[x, y] = shade(base, v)
    for _ in range(260):
        x, y = rng.randrange(W - 12), rng.randrange(H)
        if y % plank in (0, 1):
            continue
        for k in range(rng.randint(4, 12)):
            if x + k < W:
                px[x + k, y] = shade((98, 62, 34), rng.randint(-18, -10))


def parchment(img, box, rng, base=(234, 206, 150), outline=(62, 36, 16)):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0

    def walk(n, hi):
        v = rng.randint(0, hi)
        out = []
        for _ in range(n):
            v = max(0, min(hi, v + rng.choice((-1, 0, 0, 1))))
            out.append(v)
        return out

    off_l, off_r, off_t, off_b = walk(h, 3), walk(h, 3), walk(w, 3), walk(w, 3)
    blots = [(rng.randint(x0, x1), rng.randint(y0, y1), rng.randint(5, 20), rng.randint(-14, -6))
             for _ in range(max(4, w * h // 1400))]
    px = img.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            l, r = x0 + off_l[y - y0], x1 - off_r[y - y0]
            t, b = y0 + off_t[x - x0], y1 - off_b[x - x0]
            if not (l <= x < r and t <= y < b):
                continue
            d = min(x - l, r - 1 - x, y - t, b - 1 - y)
            if d == 0:
                px[x, y] = outline + (255,)
                continue
            v = rng.randint(-4, 4)
            for bx, by, br, bs in blots:
                if (x - bx) ** 2 + (y - by) ** 2 < br * br:
                    v += bs // 2
            if d < 8:
                v -= (8 - d) * 3
            if d == 1:
                v -= 14
            px[x, y] = shade(base, v)


def plate(img, box, inner=(26, 21, 16)):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=(24, 12, 4, 255))
    d.rectangle((x0 + 1, y0 + 1, x1 - 2, y1 - 2), fill=(158, 110, 44, 255))
    d.rectangle((x0 + 2, y0 + 2, x1 - 3, y1 - 3), fill=inner + (255,))
    d.line((x0 + 2, y0 + 2, x1 - 3, y0 + 2), fill=(52, 42, 32, 255))


def rope_border(img):
    px = img.load()
    for y in range(H):
        for x in range(W):
            e = min(x, y, W - 1 - x, H - 1 - y)
            if e < 3:
                k = ((x + y) // 2) % 2
                px[x, y] = (206, 160, 92, 255) if k else (150, 104, 52, 255)
            elif e == 3:
                px[x, y] = (36, 20, 8, 255)


def tab_plate(img, box):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    d.rectangle((x + 1, y, x + w - 2, y + h - 1), fill=(40, 22, 8, 255))
    d.rectangle((x, y + 1, x + w - 1, y + h - 2), fill=(40, 22, 8, 255))
    d.rectangle((x + 1, y + 1, x + w - 2, y + h - 2), fill=(160, 108, 58, 255))
    d.line((x + 2, y + 1, x + w - 3, y + 1), fill=(204, 152, 90, 255))
    d.line((x + 2, y + h - 2, x + w - 3, y + h - 2), fill=(108, 68, 34, 255))
    for i in (4, 5):
        d.point((x + 4, y + 4 + (i - 4) * 10), fill=(60, 36, 16, 255))
        d.point((x + w - 5, y + 4 + (i - 4) * 10), fill=(60, 36, 16, 255))


def frame(img, box):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=(48, 28, 12, 255))
    d.rectangle((x0 + 1, y0 + 1, x1 - 2, y1 - 2), fill=(150, 104, 48, 255))
    d.rectangle((x0 + 3, y0 + 3, x1 - 4, y1 - 4), fill=(206, 174, 122, 255))
    d.rectangle((x0 + 3, y0 + 3, x1 - 4, y0 + 4), fill=(172, 140, 92, 255))
    for cx, cy in ((x0 + 1, y0 + 1), (x1 - 2, y0 + 1), (x0 + 1, y1 - 2), (x1 - 2, y1 - 2)):
        d.point((cx, cy), fill=(240, 206, 110, 255))


def wheel(img, centre):
    d = ImageDraw.Draw(img)
    cx, cy = centre
    for k in range(8):
        a = k * math.pi / 4
        ex, ey = cx + math.cos(a) * 20, cy + math.sin(a) * 20
        d.line((cx, cy, ex, ey), fill=(58, 32, 12, 255), width=4)
        d.line((cx, cy, ex, ey), fill=(150, 98, 46, 255), width=2)
        d.ellipse((ex - 3, ey - 3, ex + 3, ey + 3), fill=(58, 32, 12, 255))
        d.ellipse((ex - 2, ey - 2, ex + 2, ey + 2), fill=(176, 120, 60, 255))
    d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), outline=(52, 28, 10, 255), width=5)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), outline=(160, 106, 50, 255), width=3)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), outline=(206, 150, 80, 255), width=1)
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(58, 32, 12, 255))
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(222, 178, 68, 255))
    d.ellipse((cx - 3, cy - 3, cx + 1, cy + 1), fill=(255, 232, 140, 255))


def waves(img, rng):
    px = img.load()
    layers = [((120, 190, 226), 0.0, 0), ((58, 142, 204), 1.3, 7), ((28, 96, 168), 2.6, 15)]
    for color, phase, drop in layers:
        for x in range(0, 82):
            crest = 158 + drop + x * 0.42 + 3.2 * math.sin(x / 5.5 + phase)
            for y in range(int(crest), H):
                if 0 <= y < H:
                    v = int((y - crest) * -0.4)
                    px[x, y] = (clamp(color[0] + v), clamp(color[1] + v), clamp(color[2] + v), 255)
            for y in range(int(crest) - 1, int(crest) + 2):
                if 0 <= y < H:
                    px[x, y] = (244, 250, 255, 255)
            # ecume sous la crete
            if rng.random() < 0.18:
                yy = int(crest) + rng.randint(2, 5)
                if yy < H:
                    px[x, yy] = (226, 242, 252, 255)
    d = ImageDraw.Draw(img)
    for _ in range(46):
        x = rng.randint(0, 44)
        y = max(166, int(150 + x * 0.42) + rng.randint(-14, 0))
        r = rng.choice((0, 0, 1))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(236, 246, 255, 255))


def afloat(img, box):
    """L'ecume autour de la planche du bateau : sa ligne de flottaison, et deux rides dessous."""
    px = img.load()
    x, y, w, h = box
    for k in range(-4, w + 4):
        crest = y + h - 2 + round(1.3 * math.sin(k / 3.7))
        for j, c in ((0, (244, 250, 255)), (1, (186, 224, 244)), (2, (120, 190, 226))):
            px[x + k, crest + j] = c + (255,)
        for drop, on, c in ((6, (k // 9) % 3 == 1, (120, 190, 226)), (10, (k // 7) % 4 == 2, (90, 166, 214))):
            if on and px[x + k, crest + drop][2] > px[x + k, crest + drop][0] + 30:
                px[x + k, crest + drop] = c + (255,)


def map_details(img, rng, box):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    for _ in range(9):
        cx, cy = rng.randint(x0 + 18, x1 - 18), rng.randint(y0 + 18, y1 - 18)
        r = rng.randint(8, 22)
        pts = []
        for k in range(14):
            a = k * 2 * math.pi / 14
            rr = r * rng.uniform(0.55, 1.15)
            pts.append((cx + math.cos(a) * rr * 1.3, cy + math.sin(a) * rr))
        d.polygon(pts, fill=(124, 84, 40, 38), outline=(110, 70, 30, 70))
    # la rose des vents, en bas a droite
    cx, cy = 366, 72
    d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), outline=(110, 70, 30, 90))
    d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), outline=(110, 70, 30, 60))
    for a, r in ((0, 17), (90, 17), (180, 17), (270, 17), (45, 10), (135, 10), (225, 10), (315, 10)):
        t = math.radians(a - 90)
        p = [(cx + math.cos(t) * r, cy + math.sin(t) * r),
             (cx + math.cos(t + 1.7) * 3, cy + math.sin(t + 1.7) * 3),
             (cx + math.cos(t - 1.7) * 3, cy + math.sin(t - 1.7) * 3)]
        d.polygon(p, fill=(110, 70, 30, 110))
    return Image.alpha_composite(img, layer)


def generate(save):
    rng = random.Random(77)
    img = Image.new("RGBA", (W, H))
    wood(img, rng)
    bg = img.copy()
    rope_border(img)
    # le bandeau du titre, avec la queue du ruban
    parchment(img, (TITLE[0] + 190, TITLE[1] + 8, TITLE[2] + 22, TITLE[3] + 4), rng, base=(196, 160, 104))
    parchment(img, TITLE, rng)
    parchment(img, CENTER, rng)
    img = map_details(img, rng, CENTER)
    for tab in TABS:
        tab_plate(img, tab)
    plate(img, POINTS)
    plate(img, BUTTON)
    frame(img, ICON)
    waves(img, rng)
    tab_plate(img, SHIP)
    afloat(img, SHIP)
    wheel(img, WHEEL)
    save(img, "gui/skills")
