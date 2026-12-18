"""Les blocs des fonds marins : forets de kelp, recifs de corail, roche, sable et vase.
Les formes sont posees par world/SeaFlora.java ; les blocs-plantes (kind "seaplant") vivent dans l'eau."""
import math
import random

from PIL import Image

CORALS = [
    ("rose", "rose", "Rose", (240, 118, 160), "brain"),
    ("orange", "orange", "Orange", (246, 138, 48), "honey"),
    ("violet", "violet", "Violet", (150, 80, 204), "brain"),
    ("cyan", "turquoise", "Turquoise", (56, 202, 214), "bubble"),
    ("jaune", "jaune", "Jaune", (240, 208, 66), "honey"),
    ("rouge", "rouge", "Rouge", (226, 58, 60), "fire"),
]


def entries():
    """La forme attendue par details.py. Chaque bloc a un nom francais et anglais."""
    out = []
    for key, fr, en, _, _ in CORALS:
        out.append(dict(name=f"mer_corail_{key}", kind="coral", light=0, fr=f"Corail {fr}", en=f"{en} coral block"))
    for key, fr, en, _, _ in CORALS:
        out.append(dict(name=f"mer_branche_{key}", kind="seaplant", light=0, fr=f"Corail branchu {fr}", en=f"Branching {en.lower()} coral"))
    out += [
        dict(name="mer_sable_corail", kind="seasoil", light=0, fr="Sable de corail", en="Coral sand"),
        dict(name="mer_vase", kind="seasoil", light=0, fr="Vase des forêts de kelp", en="Kelp forest silt"),
        dict(name="mer_roche_recif", kind="reefrock", light=0, fr="Roche de récif", en="Reef rock"),
        dict(name="mer_kelp_dore", kind="seaplant", light=0, fr="Kelp doré", en="Golden kelp"),
        dict(name="mer_kelp_dore_cime", kind="seaplant", light=0, fr="Cime de kelp doré", en="Golden kelp crown"),
        dict(name="mer_kelp_dore_baies", kind="seaplant", light=0, fr="Kelp doré à baies", en="Berried golden kelp"),
        dict(name="mer_kelp_sombre", kind="seaplant", light=0, fr="Kelp sombre", en="Dark kelp"),
        dict(name="mer_kelp_sombre_cime", kind="seaplant", light=0, fr="Cime de kelp sombre", en="Dark kelp crown"),
        dict(name="mer_bulbe", kind="seaplant", light=12, fr="Bulbe lumineux", en="Glow bulb"),
        dict(name="mer_herbe", kind="seaplant", light=0, fr="Herbe de récif", en="Reef grass"),
        dict(name="mer_fougere", kind="seaplant", light=0, fr="Fougère des profondeurs", en="Deep fern"),
        dict(name="mer_anemone", kind="seaplant", light=8, fr="Anémone de mer", en="Sea anemone"),
        dict(name="mer_eponge_tube", kind="seaplant", light=0, fr="Éponge tubulaire", en="Tube sponge"),
    ]
    return out


# --------------------------------------------------------------------------- aides

def clamp(v):
    return max(0, min(255, int(v)))


def tint(c, k):
    return tuple(clamp(v * k) for v in c[:3])


def lerp(a, b, k):
    return tuple(clamp(x + (y - x) * k) for x, y in zip(a, b))


def blank():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def put(img, x, y, colour, alpha=255):
    if 0 <= x < 16 and 0 <= y < 16:
        img.putpixel((x, y), tuple(colour[:3]) + (alpha,))


def periodic(rng, cells):
    """Un bruit qui se raccorde d'un bord a l'autre : le bloc se repete sans coupure."""
    grid = [[rng.random() for _ in range(cells)] for _ in range(cells)]

    def value(x, y):
        fx, fy = x / 16 * cells, y / 16 * cells
        x0, y0 = int(fx) % cells, int(fy) % cells
        x1, y1 = (x0 + 1) % cells, (y0 + 1) % cells
        u, v = fx - int(fx), fy - int(fy)
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (grid[y0][x0] * (1 - u) + grid[y0][x1] * u) * (1 - v) + (grid[y1][x0] * (1 - u) + grid[y1][x1] * u) * v

    return value


# --------------------------------------------------------------------------- les cubes

def coral_cube(name, colour, pattern):
    rng = random.Random(name)
    n1, n2 = periodic(rng, 4), periodic(rng, 8)
    img = Image.new("RGBA", (16, 16))
    dark, light = tint(colour, 0.55), lerp(colour, (255, 255, 255), 0.35)
    for y in range(16):
        for x in range(16):
            if pattern == "brain":
                # des sillons ondules, comme un corail cerveau
                phase = x * 0.25 + 0.9 * math.sin(math.tau * y / 16) + 0.3 * n1(x, y) + 0.45 * math.sin(math.tau * (x + 2 * y) / 16)
                ridge = abs(math.sin(math.pi * phase))
                k = 0.22 + 0.78 * ridge ** 0.55
            elif pattern == "honey":
                # des alveoles : un anneau sombre autour de chaque creux
                best = 9
                for row in range(-1, 5):
                    for col in range(-1, 5):
                        cx = col * 4 + (2 if row % 2 else 0) + 1
                        cy = row * 3.4 + 1.5
                        best = min(best, math.hypot(x - cx, (y - cy) * 1.1))
                k = 0.25 + 0.75 * min(1, best / 1.9) ** 0.7 if best < 2.4 else 0.95
                k = max(0.3, min(1, 0.35 + best * 0.38))
            elif pattern == "bubble":
                # des bulles rondes, claires au centre
                best, second = 9, 9
                for cell in range(10):
                    r2 = random.Random(f"{name}{cell}")
                    cx, cy, rad = r2.uniform(0, 16), r2.uniform(0, 16), r2.uniform(1.6, 3.2)
                    for ox in (-16, 0, 16):
                        for oy in (-16, 0, 16):
                            d = math.hypot(x - cx - ox, y - cy - oy) / rad
                            if d < best:
                                best, second = d, best
                k = 0.45 + 0.5 * (1 - min(1, best)) ** 0.6 if best < 1 else 0.4 + 0.12 * n2(x, y)
            else:
                # le corail de feu : des flammes verticales
                k = 0.35 + 0.65 * abs(math.sin(math.pi * (x / 16 * 4 + 0.9 * n1(x, y + 6 * math.sin(x * 0.6)))))
                k *= 0.82 + 0.28 * n2(x, y)
            colour_here = lerp(dark, light, k)
            jitter = (rng.random() - 0.5) * 14
            img.putpixel((x, y), tuple(clamp(c + jitter) for c in colour_here) + (255,))
    return img


def silt(name, base, spots):
    rng = random.Random(name)
    n1, n2 = periodic(rng, 4), periodic(rng, 8)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            k = 0.78 + 0.34 * n1(x, y) + 0.2 * (n2(x, y) - 0.5) + (rng.random() - 0.5) * 0.08
            img.putpixel((x, y), tint(base, k) + (255,))
    for _ in range(spots):
        x, y = rng.randrange(16), rng.randrange(16)
        img.putpixel((x, y), tint(base, rng.choice((0.55, 1.35))) + (255,))
    return img


def coral_sand():
    rng = random.Random("sable")
    n1, n2 = periodic(rng, 4), periodic(rng, 8)
    base = (236, 214, 188)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            k = 0.9 + 0.14 * n1(x, y) + 0.08 * (n2(x, y) - 0.5) + (rng.random() - 0.5) * 0.06
            c = lerp(base, (240, 190, 190), 0.35 * n1(x + 7, y + 3))
            img.putpixel((x, y), tint(c, k) + (255,))
    # des debris de coquillages
    for _ in range(7):
        x, y = rng.randrange(1, 15), rng.randrange(1, 15)
        for dx, dy in ((0, 0), (1, 0)):
            img.putpixel((x + dx, y + dy), rng.choice([(252, 240, 232), (214, 150, 150), (178, 136, 120)]) + (255,))
    return img


def reef_rock():
    rng = random.Random("roche")
    n1, n2, n3 = periodic(rng, 4), periodic(rng, 8), periodic(rng, 2)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            v = n1(x, y) * 0.6 + n2(x, y) * 0.4
            c = lerp((52, 72, 86), (122, 148, 150), v)
            # des algues vertes par taches
            if n3(x + 4, y + 9) * 0.55 + n2(x + 2, y) * 0.45 > 0.62:
                c = lerp(c, (60, 140, 96), 0.7)
            c = tint(c, 0.9 + (rng.random() - 0.5) * 0.2)
            img.putpixel((x, y), c + (255,))
    for _ in range(6):
        x, y = rng.randrange(16), rng.randrange(16)
        img.putpixel((x, y), (30, 42, 52, 255))
    return img


# --------------------------------------------------------------------------- les plantes

def stem_x(y, sway=1.5, phase=0.0):
    """Le fut ondule et se raccorde en haut et en bas : les blocs empiles forment un seul brin."""
    return 8 + sway * math.sin(math.tau * y / 16 + phase)


def blade(img, x0, y0, length, side, colours, curl=0.35, thick=1):
    """Une feuille qui part de (x0, y0), vers le haut et le cote, puis retombe un peu."""
    for i in range(length):
        t = i / max(1, length - 1)
        x = x0 + side * (i * 0.9)
        y = y0 - i * 0.55 + curl * i * i * 0.07
        col = lerp(colours[0], colours[1], t)
        w = thick if t < 0.8 else 1
        for k in range(w):
            put(img, round(x), round(y) + k, col)


def kelp_stalk(name, stem, leaf_a, leaf_b, berries=False, bulb=False, ribbon=False):
    rng = random.Random(name)
    img = blank()
    for y in range(16):
        cx = round(stem_x(y))
        put(img, cx, y, stem)
        put(img, cx + 1, y, tint(stem, 0.78))
    if ribbon:
        # des rubans larges qui s'enroulent des deux cotes
        for y in range(0, 16, 3):
            side = 1 if (y // 3) % 2 == 0 else -1
            blade(img, round(stem_x(y)) + (1 if side > 0 else 0), y, 6, side, (leaf_a, leaf_b), thick=2)
            blade(img, round(stem_x(y + 1)), min(15, y + 1), 4, -side, (leaf_a, leaf_b))
    else:
        for y in (1, 5, 9, 13):
            side = 1 if (y // 4) % 2 == 0 else -1
            blade(img, round(stem_x(y)) + (1 if side > 0 else 0), y, 7, side, (leaf_a, leaf_b), thick=2)
        for y in (3, 7, 11, 15):
            side = -1 if (y // 4) % 2 == 0 else 1
            blade(img, round(stem_x(y)), y, 5, side, (leaf_b, lerp(leaf_b, (255, 240, 160), 0.4)))
    if berries:
        for y, off in ((2, 4), (7, -4), (12, 5), (14, -3)):
            cx = round(stem_x(y)) + off
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                put(img, cx + dx, y + dy, (206, 38, 52) if (dx + dy) % 2 == 0 else (240, 90, 80))
            put(img, cx, y, (255, 160, 150))
    if bulb:
        for y, off in ((3, 3), (9, -4), (13, 4)):
            cx = round(stem_x(y)) + off
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    d = math.hypot(dx, dy)
                    if d <= 2.2:
                        put(img, cx + dx, y + dy, lerp((255, 250, 150), (120, 220, 90), min(1, d / 2.2)))
                    elif d <= 3.0:
                        put(img, cx + dx, y + dy, (190, 255, 130), 110)
    return img


def kelp_crown(name, stem, leaf_a, leaf_b, blades=9):
    """La cime : un eventail de longues feuilles qui s'ouvre vers le haut."""
    rng = random.Random(name)
    img = blank()
    for y in range(10, 16):
        cx = round(stem_x(y))
        put(img, cx, y, stem)
        put(img, cx + 1, y, tint(stem, 0.78))
    for i in range(blades):
        angle = (i / (blades - 1) - 0.5) * 2.5
        length = rng.randint(9, 14)
        x, y = stem_x(10) + 0.5, 11.0
        for s in range(length):
            t = s / length
            x += math.sin(angle) * 0.9
            y -= math.cos(angle) * 0.85
            angle += math.sin(angle) * 0.03
            col = lerp(leaf_a, leaf_b, t)
            put(img, round(x), round(y), col)
            if s % 2 == 0 and s < length - 2:
                put(img, round(x) + (1 if angle > 0 else -1), round(y), tint(col, 0.85))
    return img


def reef_grass():
    rng = random.Random("herbe")
    img = blank()
    for x in range(1, 16, 2):
        h = rng.randint(5, 11)
        lean = rng.uniform(-0.25, 0.25)
        for i in range(h):
            xx = x + round(lean * i)
            put(img, xx, 15 - i, lerp((40, 150, 70), (170, 235, 96), i / h))
            if i < h - 3 and rng.random() < 0.5:
                put(img, xx + 1, 15 - i, (30, 120, 66))
    return img


def deep_fern():
    img = blank()
    rng = random.Random("fougere")
    for stem_base, lean in ((5, -0.18), (11, 0.15)):
        for i in range(13):
            x = stem_base + lean * i * 1.4
            y = 15 - i
            put(img, round(x), y, (36, 132, 130))
            width = max(0, 4 - i // 3)
            for k in range(1, width + 1):
                col = lerp((40, 160, 150), (150, 240, 220), i / 13)
                put(img, round(x) - k, y + (k // 2), col)
                put(img, round(x) + k, y + (k // 2), tint(col, 0.9))
    return img


def coral_branch(name, colour):
    rng = random.Random(name)
    img = blank()
    dark, light = tint(colour, 0.62), lerp(colour, (255, 255, 255), 0.4)

    def grow(x, y, angle, length, width, depth):
        for s in range(length):
            x += math.sin(angle) * 0.9
            y -= math.cos(angle) * 0.9
            t = (s / length)
            col = lerp(colour, light, t) if depth >= 2 else lerp(dark, colour, 1 - t * 0.4)
            for k in range(width):
                put(img, round(x) + k, round(y), col)
            if s == int(length * 0.45) and depth < 3:
                grow(x, y, angle + rng.uniform(0.45, 0.8), int(length * 0.75), max(1, width - 1), depth + 1)
                grow(x, y, angle - rng.uniform(0.45, 0.8), int(length * 0.75), max(1, width - 1), depth + 1)
        if depth >= 2:
            put(img, round(x), round(y) - 1, light)
            put(img, round(x) + 1, round(y) - 1, light)

    grow(7, 15, rng.uniform(-0.12, 0.12), 13, 3, 0)
    return img


def anemone():
    img = blank()
    rng = random.Random("anemone")
    for dx in range(-2, 4):
        for dy in range(0, 3):
            put(img, 7 + dx, 13 + dy, lerp((90, 30, 120), (140, 60, 170), rng.random()))
    for i in range(13):
        angle = (i / 12 - 0.5) * 2.6
        x, y = 8.0 + angle * 0.5, 13.0
        for s in range(9):
            t = s / 9
            x += math.sin(angle) * 0.8
            y -= math.cos(angle) * 0.75
            angle *= 1.02
            col = lerp((200, 60, 170), (110, 240, 250), t ** 1.5)
            put(img, round(x), round(y), col)
    return img


def tube_sponge():
    img = blank()
    for cx, top, w, colour in ((4, 5, 3, (236, 168, 56)), (8, 2, 4, (246, 196, 72)), (12, 7, 3, (222, 128, 48))):
        for y in range(top, 16):
            for x in range(cx - w // 2, cx - w // 2 + w):
                shade = 0.72 if x == cx - w // 2 else (1.08 if x == cx - w // 2 + w - 1 else 0.92)
                put(img, x, y, tint(colour, shade))
        for x in range(cx - w // 2 + 1, cx - w // 2 + w - 1):
            put(img, x, top, (70, 36, 20))
        put(img, cx - w // 2, top, lerp(colour, (255, 240, 190), 0.4))
    return img


def textures(save):
    for key, _, _, colour, pattern in CORALS:
        save(coral_cube(f"corail_{key}", colour, pattern), f"block/mer_corail_{key}")
        save(coral_branch(f"branche_{key}", colour), f"block/mer_branche_{key}")
    save(coral_sand(), "block/mer_sable_corail")
    save(silt("vase", (70, 76, 58), 10), "block/mer_vase")
    save(reef_rock(), "block/mer_roche_recif")
    gold_stem, gold_a, gold_b = (176, 108, 28), (232, 150, 28), (255, 214, 70)
    save(kelp_stalk("or", gold_stem, gold_a, gold_b), "block/mer_kelp_dore")
    save(kelp_stalk("or2", gold_stem, gold_a, gold_b, berries=True), "block/mer_kelp_dore_baies")
    save(kelp_crown("orc", gold_stem, gold_a, gold_b), "block/mer_kelp_dore_cime")
    dark_stem, dark_a, dark_b = (24, 74, 44), (28, 104, 60), (70, 170, 92)
    save(kelp_stalk("sombre", dark_stem, dark_a, dark_b, ribbon=True), "block/mer_kelp_sombre")
    save(kelp_crown("sombrec", dark_stem, dark_a, dark_b, blades=11), "block/mer_kelp_sombre_cime")
    save(kelp_stalk("bulbe", (40, 110, 70), (40, 130, 74), (90, 190, 100), bulb=True, ribbon=True), "block/mer_bulbe")
    save(reef_grass(), "block/mer_herbe")
    save(deep_fern(), "block/mer_fougere")
    save(anemone(), "block/mer_anemone")
    save(tube_sponge(), "block/mer_eponge_tube")
